"""Local HTTP server for ExportLead.

Run from the project folder:
    python -m app
    python -m app --port 8765
    python -m app --open

The server listens on 127.0.0.1 only. It serves the static UI and these API routes:
    GET  /api/data                  merged catalog (base + live lists) + saved pipeline
    POST /api/pipeline/<lead_id>    update status, notes, follow-up date
    GET  /api/export.csv            download every lead with pipeline fields
    POST /api/generate              start a background lead-generation job
    GET  /api/jobs/<job_id>         job status, live logs and result
"""

from __future__ import annotations

import argparse
import json
import re
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import ai, tdb
from .generator import GenerationManager, JobBusyError
from .leads import DATA, export_csv
from .store import PipelineStore

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BODY_BYTES = 32_000
MAX_UPLOAD_BODY_BYTES = 48_000_000
PIPELINE_RE = re.compile(r"^/api/pipeline/([A-Za-z0-9_-]+)$")
JOB_RE = re.compile(r"^/api/jobs/([a-f0-9]+)$")
TDB_ANALYSIS_RE = re.compile(r"^/api/tdb/([a-f0-9]+)/analysis$")
TDB_CSV_RE = re.compile(r"^/api/tdb/([a-f0-9]+)/buyers\.csv$")
TDB_ITEM_RE = re.compile(r"^/api/tdb/([a-f0-9]+)$")


class AppServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, handler, manager, store):
        super().__init__(address, handler)
        self.manager = manager
        self.store = store


class Handler(SimpleHTTPRequestHandler):
    server_version = "ExportLead/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    # -- helpers ----------------------------------------------------------

    def _send_bytes(self, body: bytes, content_type: str, status: int = 200, extra: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(body, "application/json; charset=utf-8", status)

    def _error(self, message: str, status: int) -> None:
        self._json({"error": message}, status)

    def _read_json_body(self, max_bytes: int = MAX_BODY_BYTES) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0:
            self._error("Empty request body.", 400)
            return None
        if length > max_bytes:
            self._error("Request body is too large.", 413)
            return None
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            self._error("Invalid JSON.", 400)
            return None
        if not isinstance(payload, dict):
            self._error("Request body must be a JSON object.", 400)
            return None
        return payload

    # -- routes -----------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/health":
            self._json({"ok": True})
            return
        if path == "/api/data":
            catalog = self.server.manager.catalog()
            self._json({"catalog": catalog, "pipeline": self.server.store.load()})
            return
        if path == "/api/export.csv":
            catalog = self.server.manager.catalog()
            pipeline = self.server.store.load()
            text = export_csv(catalog, pipeline)
            body = ("\ufeff" + text).encode("utf-8")
            self._send_bytes(
                body, "text/csv; charset=utf-8",
                extra={"Content-Disposition": 'attachment; filename="exportlead-buyers.csv"'},
            )
            return
        if path == "/api/tdb":
            self._json({"datasets": tdb.list_datasets(), "ai": ai.public_settings()})
            return
        if path == "/api/ai/settings":
            self._json(ai.public_settings())
            return
        tdb_csv = TDB_CSV_RE.fullmatch(path)
        if tdb_csv:
            query = parse_qs(urlparse(self.path).query)
            try:
                text = tdb.buyers_csv(
                    tdb_csv.group(1),
                    hs=(query.get("hs") or [""])[0],
                    country=(query.get("country") or [""])[0],
                    q=(query.get("q") or [""])[0],
                )
            except tdb.TdbError as exc:
                self._error(str(exc), 404)
                return
            body = ("\ufeff" + text).encode("utf-8")
            self._send_bytes(
                body, "text/csv; charset=utf-8",
                extra={"Content-Disposition": 'attachment; filename="tdb-potential-buyers.csv"'},
            )
            return
        tdb_analysis = TDB_ANALYSIS_RE.fullmatch(path)
        if tdb_analysis:
            query = parse_qs(urlparse(self.path).query)
            try:
                result = tdb.analyze_dataset(
                    tdb_analysis.group(1),
                    hs=(query.get("hs") or [""])[0],
                    country=(query.get("country") or [""])[0],
                    q=(query.get("q") or [""])[0],
                    limit=int((query.get("limit") or ["50"])[0] or 50),
                )
            except tdb.TdbError as exc:
                self._error(str(exc), 404)
                return
            except ValueError:
                self._error("Limit must be a number.", 400)
                return
            self._json(result)
            return
        job_match = JOB_RE.fullmatch(path)
        if job_match:
            job = self.server.manager.get_job(job_match.group(1))
            if job is None:
                self._error("Unknown job.", 404)
                return
            self._json(job)
            return
        if path.startswith("/api/"):
            self._error("Not found.", 404)
            return
        super().do_GET()

    def do_HEAD(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            if path == "/api/health":
                self._json({"ok": True})
            elif path == "/api/data":
                self._send_bytes(b"", "application/json; charset=utf-8")
            elif path == "/api/export.csv":
                self._send_bytes(b"", "text/csv; charset=utf-8")
            else:
                self._error("Not found.", 404)
            return
        super().do_HEAD()

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path == "/api/tdb/upload":
            payload = self._read_json_body(max_bytes=MAX_UPLOAD_BODY_BYTES)
            if payload is None:
                return
            try:
                info = tdb.save_upload(payload.get("filename", ""), payload.get("content_base64", ""))
            except tdb.TdbError as exc:
                self._error(str(exc), 400)
                return
            self._json(info)
            return

        if path == "/api/tdb/preview":
            payload = self._read_json_body()
            if payload is None:
                return
            try:
                info = tdb.preview_upload(str(payload.get("upload_id") or ""), payload.get("sheet"))
            except tdb.TdbError as exc:
                self._error(str(exc), 400)
                return
            self._json(info)
            return

        if path == "/api/tdb/import":
            payload = self._read_json_body()
            if payload is None:
                return
            try:
                dataset = tdb.import_dataset(
                    str(payload.get("upload_id") or ""),
                    payload.get("sheet"),
                    str(payload.get("dataset_name") or ""),
                    payload.get("mapping") or {},
                )
            except tdb.TdbError as exc:
                self._error(str(exc), 400)
                return
            self._json({"ok": True, "dataset": dataset})
            return

        if path == "/api/ai/settings":
            payload = self._read_json_body()
            if payload is None:
                return
            try:
                settings = ai.save_settings(payload)
            except ai.AIError as exc:
                self._error(str(exc), 400)
                return
            self._json({"ok": True, "ai": settings})
            return

        if path == "/api/ai/test":
            try:
                result = ai.test_connection()
            except ai.AIError as exc:
                self._error(str(exc), 400)
                return
            self._json({"ok": True, **result})
            return

        if path == "/api/ai/analyze":
            payload = self._read_json_body()
            if payload is None:
                return
            dataset_id = str(payload.get("dataset_id") or "")
            try:
                summary = tdb.ai_summary(
                    dataset_id,
                    hs=str(payload.get("hs") or ""),
                    country=str(payload.get("country") or ""),
                    q=str(payload.get("q") or ""),
                )
                result = ai.analyze_tdb(summary, str(payload.get("question") or ""))
            except tdb.TdbError as exc:
                self._error(str(exc), 404)
                return
            except ai.AIError as exc:
                self._error(str(exc), 400)
                return
            self._json({"ok": True, **result})
            return

        if path == "/api/generate":
            payload = self._read_json_body()
            if payload is None:
                return
            try:
                job_id = self.server.manager.start_job(
                    payload.get("query", ""),
                    hs=payload.get("hs"),
                    limit=payload.get("limit", 10),
                    refresh=bool(payload.get("refresh", False)),
                )
            except JobBusyError as exc:
                self._error(str(exc), 409)
                return
            except ValueError as exc:
                self._error(str(exc), 400)
                return
            self._json({"job_id": job_id, "job": self.server.manager.get_job(job_id)}, 202)
            return

        match = PIPELINE_RE.fullmatch(path)
        if not match:
            self._error("Not found.", 404)
            return

        lead_id = unquote(match.group(1))
        if lead_id not in self.server.manager.lead_ids():
            self._error("Unknown lead.", 404)
            return

        payload = self._read_json_body()
        if payload is None:
            return

        try:
            entry = self.server.store.update(lead_id, payload)
        except ValueError as exc:
            self._error(str(exc), 400)
            return
        except OSError as exc:
            self._error(f"Could not save pipeline data: {exc}", 500)
            return

        self._json({"ok": True, "entry": entry})

    def do_DELETE(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        match = TDB_ITEM_RE.fullmatch(path)
        if match:
            if tdb.delete_dataset(match.group(1)):
                self._json({"ok": True})
            else:
                self._error("Dataset not found.", 404)
            return
        self._error("Not found.", 404)

    def end_headers(self) -> None:
        # Static files should refresh while the user edits the UI.
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:
        # Keep console output short; static asset hits are not useful.
        if not self.path.startswith("/api/"):
            return
        super().log_message(fmt, *args)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="ExportLead - local buyer lead app for exporters")
    parser.add_argument("--port", type=int, default=8765, help="port on 127.0.0.1 (default: 8765)")
    parser.add_argument("--state", default=str(DATA / "pipeline.json"),
                        help="where to save pipeline status and notes")
    parser.add_argument("--open", action="store_true", help="open the app in your default browser")
    args = parser.parse_args(argv)

    if not (STATIC_DIR / "index.html").exists():
        raise SystemExit(f"Missing UI files in {STATIC_DIR}")

    manager = GenerationManager()
    catalog = manager.catalog()
    store = PipelineStore(args.state)
    try:
        server = AppServer(("127.0.0.1", args.port), Handler, manager, store)
    except OSError as exc:
        raise SystemExit(
            f"Could not start on 127.0.0.1:{args.port} ({exc}). Try another port: python -m app --port 8766"
        ) from exc

    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print("")
    print("  ExportLead is running")
    print(f"  Open: {url}")
    print(f"  {catalog['meta']['lead_count']} buyer leads | {catalog['meta']['priority_a']} priority A | "
          f"{catalog['meta']['market_gap_count']} target markets")
    print(f"  Pipeline file: {store.path}")
    print("  Press Ctrl+C to stop.")
    print("")

    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped ExportLead.")
    finally:
        server.server_close()
