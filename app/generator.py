"""On-demand lead generator for ExportLead.

Flow for any product name or 6-digit HS code:
  1. Match the product to an HS code with the official UN Comtrade reference.
  2. Read the public ImportDoor page for that HS code (top 10 U.S. importers).
  3. Find public websites, emails and phones for those companies in parallel,
     using a persistent cache first.
  4. Score the leads, save them in data/generated_leads.json and merge them
     with the built-in catalog.

Jobs run in one background thread at a time. The UI polls for progress.
"""

from __future__ import annotations

import copy
import json
import os
import re
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from agent.buyers import parse_importdoor

from .hs_lookup import get_hs_index
from .leads import (
    BUYERS,
    DEFAULT_ANGLE,
    _buyer_canon,
    _contact_quality,
    _display_company,
    _norm,
    _slug,
    _smart_title,
    _split_contact,
    build_catalog,
    merge_generated_leads,
)
from .web_scrape import (
    IMPORTDOOR_URL,
    ContactCache,
    discover_company_contact,
    fetch_page,
    parse_importdoor_origins,
    strip_html,
)

ROOT = Path(__file__).resolve().parent.parent
GENERATED_PATH = ROOT / "data" / "generated_leads.json"
IMPORTDOOR_CACHE_DIR = ROOT / "data" / "cache" / "importdoor"
IMPORTDOOR_CACHE_HOURS = 168.0
MAX_BUYERS = 10
CONTACT_WORKERS = 8

RISK_RE = re.compile(
    r"\b(LOGISTICS|WAREHOUSE|WAREHOUSING|FREIGHT|SHIPPING|TRANSPORT|TRUCKING|"
    r"CUSTOMS BROKER|DISTRIBUTION CENTER|CARTAGE|FORWARDING|3PL)\b",
    re.I,
)
PRODUCT_NOISE_RE = re.compile(
    r"\b(?:cheap|best|buy|wholesale|export|exports|import|imports|supplier|suppliers|"
    r"manufacturer|manufacturers|price|prices|for sale)\b",
    re.I,
)
SMALL_TITLE_WORDS = {"and", "or", "of", "the", "for", "with", "in", "on", "to", "from", "by"}
ACRONYMS = {
    "led": "LED", "pvc": "PVC", "cng": "CNG", "lpg": "LPG", "ac": "AC", "usb": "USB",
    "gps": "GPS", "cctv": "CCTV", "tvs": "TVs", "t-shirt": "T-shirt", "tshirt": "T-shirt",
}


def _int(value) -> int:
    try:
        return int(float(str(value).replace(",", "").strip()))
    except (TypeError, ValueError):
        return 0


def _fmt_int(value: int) -> str:
    return f"{int(value):,}"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _clock() -> str:
    return datetime.now().strftime("%H:%M:%S")


# ---------------------------------------------------------------------------
# ImportDoor parsing (tables + summary)
# ---------------------------------------------------------------------------

def parse_importdoor_tables(raw_html: str) -> dict:
    """Read the ranked tables on an ImportDoor product page.

    Returns importers, suppliers, countries, U.S. ports and sub-product HS rows.
    Every row is {"name": str, "shipments": int, ...}. Importer rows also get
    the company page slug when the page links to one.
    """
    out: dict[str, list[dict]] = {
        "importers": [], "suppliers": [], "countries": [], "ports": [], "products": [],
    }
    for table in re.findall(r"<table[^>]*>(.*?)</table>", raw_html or "", flags=re.S | re.I):
        head = strip_html(table)[:140].lower()
        if head.startswith("importer"):
            kind = "importers"
        elif head.startswith("supplier"):
            kind = "suppliers"
        elif head.startswith("country"):
            kind = "countries"
        elif head.startswith(("u.s. port", "us port", "port")):
            kind = "ports"
        elif head.startswith("product"):
            kind = "products"
        else:
            continue
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, flags=re.S | re.I):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S | re.I)
            if len(cells) < 2:
                continue
            name = strip_html(cells[0]).strip(" -:;,")
            number = strip_html(cells[1]).strip().replace(",", "")
            if not name or len(name) > 140 or not number.isdigit() or int(number) <= 0:
                continue
            shipments = int(number)
            if kind == "importers":
                slug_match = re.search(r'href=["\']/company/([^"\']+)', cells[0])
                out["importers"].append({
                    "name": name,
                    "shipments": shipments,
                    "slug": slug_match.group(1) if slug_match else "",
                })
            elif kind == "products":
                hs_match = re.search(r"\((\d{6})\)", name)
                out["products"].append({
                    "name": name, "shipments": shipments,
                    "hs": hs_match.group(1) if hs_match else "",
                })
            else:
                out[kind].append({"name": name, "shipments": shipments})
    return out


def _clean_importers(base_parse: dict, tables: dict) -> list[dict]:
    """Return ranked importers from the page table, with a summary fallback."""
    rows = tables.get("importers") or []
    if not rows:
        fallback: dict[str, dict] = {}
        for name, info in (base_parse.get("importers") or {}).items():
            fallback[name] = {"name": name, "shipments": _int(info.get("shipments")), "slug": ""}
        for _supplier, importer, shipments in base_parse.get("pairs") or []:
            entry = fallback.setdefault(importer, {"name": importer, "shipments": 0, "slug": ""})
            entry["shipments"] = max(entry["shipments"], _int(shipments))
        rows = sorted(fallback.values(), key=lambda item: -item["shipments"])
    clean: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        name = " ".join(str(row.get("name", "")).split())
        key = _norm(name)
        if not name or key in seen:
            continue
        seen.add(key)
        clean.append({
            "name": name,
            "shipments": _int(row.get("shipments")),
            "slug": row.get("slug", ""),
        })
    return clean


# ---------------------------------------------------------------------------
# Product naming helpers
# ---------------------------------------------------------------------------

def _product_title(query: str) -> str:
    cleaned = re.sub(r"\b\d{6}\b", " ", query or "")
    cleaned = re.sub(PRODUCT_NOISE_RE, " ", cleaned)
    cleaned = " ".join(cleaned.replace(",", " ").split()).strip(" -:;/")
    if not cleaned:
        cleaned = " ".join((query or "").split())
    if not cleaned:
        return ""
    words = cleaned.split()
    out: list[str] = []
    for index, word in enumerate(words):
        low = word.lower()
        if low in ACRONYMS:
            out.append(ACRONYMS[low])
        elif "-" in word and len(word) <= 24:
            out.append("-".join(part[:1].upper() + part[1:].lower() for part in word.split("-") if part))
        elif index > 0 and low in SMALL_TITLE_WORDS:
            out.append(low)
        else:
            out.append(word[:1].upper() + word[1:].lower() if word.isupper() else word[:1].upper() + word[1:])
    title = " ".join(out)
    if len(title) > 70:
        title = title[:67].rsplit(" ", 1)[0] + "..."
    return title


def _sentence_case(text: str) -> str:
    text = " ".join((text or "").split())
    return text[:1].upper() + text[1:] if text else text


def _short_desc(desc: str, limit: int = 95) -> str:
    first = (desc or "").split(";")[0].strip(" .;:,-")
    if len(first) <= limit:
        return first
    return first[: limit - 3].rsplit(" ", 1)[0] + "..."


def _place_title(text: str) -> str:
    """Turn 'NEW YORK/NEWARK AREA, NEWARK, NJ' into 'New York/Newark Area, Newark, NJ'."""
    parts = [part.strip() for part in str(text or "").split(",") if part.strip()]
    out: list[str] = []
    for index, part in enumerate(parts):
        if index == len(parts) - 1 and len(part) <= 3 and part.isalpha():
            out.append(part.upper())
        else:
            words = []
            for word in part.split():
                pieces = []
                for piece in word.split("/"):
                    if piece:
                        pieces.append(piece[:1].upper() + piece[1:].lower())
                words.append("/".join(pieces) if pieces else word)
            out.append(" ".join(words))
    return ", ".join(out)


def _reference_product(catalog: dict, hs: str) -> dict | None:
    for lead in catalog.get("leads", []):
        for product in lead.get("products", []):
            if product.get("hs") == hs:
                return {"product": product.get("product", ""), "segment": product.get("segment", "")}
    return None


def _naming(query: str, hs: str, desc: str, catalog: dict) -> tuple[str, str]:
    ref = _reference_product(catalog, hs)
    if ref and ref.get("product"):
        return ref["product"], ref.get("segment") or _sentence_case(ref["product"])
    query_name = _product_title(query)
    if query_name and any(ch.isalpha() for ch in query_name):
        return query_name, _sentence_case(query_name.lower())[:60]
    fallback = _short_desc(desc, 85) or f"HS {hs} product"
    return _sentence_case(fallback.lower()), _sentence_case(_short_desc(desc, 50).lower() or f"HS {hs}")


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

class GeneratedStore:
    """Save generated product lists keyed by HS code in data/generated_leads.json."""

    def __init__(self, path: Path | str = GENERATED_PATH):
        self.path = Path(path)
        self._lock = threading.Lock()

    def load(self) -> dict[str, dict]:
        with self._lock:
            return self._load_unlocked()

    def _load_unlocked(self) -> dict[str, dict]:
        if not self.path.exists():
            return {}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        raw = payload.get("products", {}) if isinstance(payload, dict) else {}
        if not isinstance(raw, dict):
            return {}
        return {
            str(key): value for key, value in raw.items()
            if isinstance(value, dict) and isinstance(value.get("leads"), list)
        }

    def save(self, products: dict[str, dict]) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_name(self.path.name + ".tmp")
            temp.write_text(
                json.dumps(
                    {"version": 1, "updated_at": _now(), "products": products},
                    ensure_ascii=False, indent=1,
                ),
                encoding="utf-8",
            )
            os.replace(temp, self.path)


# ---------------------------------------------------------------------------
# Job manager
# ---------------------------------------------------------------------------

class JobBusyError(RuntimeError):
    pass


class GenerationManager:
    def __init__(self, data_path: Path | str = GENERATED_PATH):
        self.store = GeneratedStore(data_path)
        self.contact_cache = ContactCache()
        self._lock = threading.Lock()
        self._jobs: dict[str, dict] = {}
        self._active_id: str | None = None
        self._catalog: dict | None = None
        self._lead_ids: set[str] = set()
        self._base_catalog: dict | None = None

    # -- catalog ----------------------------------------------------------

    def _get_base_catalog(self) -> dict:
        with self._lock:
            if self._base_catalog is None:
                self._base_catalog = build_catalog()
            return self._base_catalog

    def catalog(self) -> dict:
        base = self._get_base_catalog()
        with self._lock:
            if self._catalog is None:
                self._catalog = merge_generated_leads(base, self.store.load())
                self._lead_ids = {lead["id"] for lead in self._catalog["leads"]}
            return self._catalog

    def lead_ids(self) -> set[str]:
        self.catalog()
        with self._lock:
            return set(self._lead_ids)

    def _invalidate_catalog(self) -> None:
        with self._lock:
            self._catalog = None
            self._lead_ids = set()

    # -- job state --------------------------------------------------------

    def _log(self, job_id: str, text: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job["logs"].append({"time": _clock(), "text": text})
                if len(job["logs"]) > 90:
                    job["logs"] = job["logs"][-90:]

    def _progress(self, job_id: str, progress: int, stage: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job["progress"] = max(0, min(100, int(progress)))
                job["stage"] = stage

    def _finish(self, job_id: str, *, status: str, result: dict | None = None, error: str = "") -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            job["status"] = status
            job["result"] = result
            job["error"] = error
            job["finished_at"] = _now()
            if status == "done":
                job["progress"] = 100
                job["stage"] = "Done"
            else:
                job["stage"] = "Failed"
            if self._active_id == job_id:
                self._active_id = None

    def get_job(self, job_id: str) -> dict | None:
        with self._lock:
            job = self._jobs.get(str(job_id))
            return copy.deepcopy(job) if job is not None else None

    # -- start ------------------------------------------------------------

    def start_job(self, query: str, hs: str | None = None, limit: int = MAX_BUYERS, refresh: bool = False) -> str:
        query = " ".join(str(query or "").split())
        if not query:
            raise ValueError("Type a product name or a 6-digit HS code.")
        if len(query) > 120:
            raise ValueError("Product name is too long (120 characters max).")
        hs_clean = ""
        if hs not in (None, ""):
            hs_clean = str(hs).strip()
            if not re.fullmatch(r"\d{6}", hs_clean):
                raise ValueError("HS code must have 6 digits.")
        try:
            limit_int = int(limit)
        except (TypeError, ValueError) as exc:
            raise ValueError("Buyer limit must be a number.") from exc
        limit_int = max(1, min(MAX_BUYERS, limit_int))
        refresh_bool = bool(refresh)

        with self._lock:
            if self._active_id:
                active = self._jobs.get(self._active_id)
                if active and active.get("status") in ("queued", "running"):
                    raise JobBusyError("A lead search is already running. Wait for it to finish.")
            if len(self._jobs) > 24:
                for old_id in sorted(
                    self._jobs,
                    key=lambda key: self._jobs[key].get("created_at", ""),
                )[: len(self._jobs) - 20]:
                    if old_id != self._active_id:
                        self._jobs.pop(old_id, None)
            job_id = uuid.uuid4().hex[:12]
            self._jobs[job_id] = {
                "id": job_id,
                "status": "queued",
                "query": query,
                "hs": hs_clean,
                "limit": limit_int,
                "refresh": refresh_bool,
                "progress": 0,
                "stage": "Queued",
                "logs": [],
                "created_at": _now(),
                "started_at": "",
                "finished_at": "",
                "result": None,
                "error": "",
            }
            self._active_id = job_id

        worker = threading.Thread(
            target=self._run_job, args=(job_id, query, hs_clean or None, limit_int, refresh_bool),
            name=f"leadgen-{job_id[:6]}", daemon=True,
        )
        worker.start()
        return job_id

    # -- job body ---------------------------------------------------------

    def _resolve_hs(self, index, query: str, hs: str | None) -> list[dict]:
        if hs:
            desc = index.describe(hs)
            if not desc:
                raise ValueError(f"HS code {hs} was not found in the HS reference list. Check the 6 digits.")
            results = [{"hs": hs, "desc": desc, "score": 1000.0, "reason": "HS code entered"}]
            if not re.fullmatch(r"\d{6}", query.strip()):
                for item in index.search(query, limit=5):
                    if item["hs"] != hs:
                        results.append(item)
            return results
        return index.search(query, limit=5)

    def _enrich_company(self, name: str, display: str, canon: str, refresh: bool) -> dict:
        profile = BUYERS.get(display) or BUYERS.get(canon)
        if profile:
            contact = profile.get("contact", "")
            emails, phones = _split_contact(contact)
            website = profile.get("website", "")
            verified = profile.get("verified", "Not verified")
            return {
                "display": display,
                "website": website,
                "emails": emails,
                "phones": phones,
                "contact": contact,
                "contact_source": verified,
                "contact_quality": _contact_quality(verified, bool(emails or phones)),
                "contact_pages": [],
                "source_kind": "curated",
                "type": profile.get("type", ""),
                "error": "",
            }

        old = self.contact_cache.get(name, allow_expired=True)
        entry = discover_company_contact(name, self.contact_cache, refresh=refresh)
        if (
            refresh and old and not entry.get("emails") and not entry.get("phones")
            and (old.get("emails") or old.get("phones"))
        ):
            entry = dict(old)
            entry["cached"] = True
        emails = list(entry.get("emails", []))
        phones = list(entry.get("phones", []))
        website = entry.get("website", "")
        if entry.get("cached"):
            source_kind = "cache"
        elif entry.get("lookup_seconds") is not None:
            source_kind = "live"
        else:
            source_kind = "live"
        has_contact = bool(emails or phones)
        contact = " | ".join(emails[:2] + phones[:1])
        if has_contact:
            contact_source = "Company website (live lookup" + (", cached)" if entry.get("cached") else ")")
        elif website:
            contact_source = "Company website found; no public email or phone"
        elif entry.get("error"):
            contact_source = "No matching public website found"
        else:
            contact_source = "No public contact found in live lookup"
        return {
            "display": display,
            "website": website,
            "emails": emails[:3],
            "phones": phones[:2],
            "contact": contact,
            "contact_source": contact_source,
            "contact_quality": "verify" if has_contact else "none",
            "contact_pages": list(entry.get("contact_pages", []))[:2],
            "source_kind": source_kind,
            "type": "",
            "error": entry.get("error", ""),
        }

    def _run_job(self, job_id: str, query: str, hs: str | None, limit: int, refresh: bool) -> None:
        started = time.time()
        try:
            with self._lock:
                job = self._jobs.get(job_id)
                if job is not None:
                    job["status"] = "running"
                    job["started_at"] = _now()
                    job["stage"] = "Matching HS code"
                    job["progress"] = 4
            self._log(job_id, f'Search: "{query}"' + (f" · HS {hs}" if hs else ""))
            t_hs = time.time()
            index = get_hs_index()
            candidates = self._resolve_hs(index, query, hs)
            if not candidates:
                raise ValueError(
                    f'No HS code matched "{query}". Use a simpler product name '
                    '(for example "ceramic tiles") or enter a 6-digit HS code.'
                )
            chosen = candidates[0]
            chosen_hs = str(chosen["hs"])
            desc = str(chosen.get("desc", ""))
            min_alt_score = max(8.0, float(chosen.get("score", 0)) * 0.45)
            alternatives = [
                c for c in candidates[1:]
                if c["hs"] != chosen_hs and float(c.get("score", 0)) >= min_alt_score
            ][:4]
            self._log(job_id, f"Matched HS {chosen_hs}: {desc[:110]} ({time.time() - t_hs:.2f}s)")

            # 1. ImportDoor page
            self._progress(job_id, 12, "Fetching ImportDoor page")
            url = IMPORTDOOR_URL.format(hs=chosen_hs)
            cache_path = IMPORTDOOR_CACHE_DIR / f"{chosen_hs}.html"
            raw = ""
            if not refresh and cache_path.exists():
                age_hours = (time.time() - cache_path.stat().st_mtime) / 3600.0
                if age_hours <= IMPORTDOOR_CACHE_HOURS:
                    try:
                        raw = cache_path.read_text(encoding="utf-8", errors="replace")
                        self._log(job_id, f"Used cached ImportDoor page for HS {chosen_hs} ({age_hours:.1f}h old)")
                    except OSError:
                        raw = ""
            if not raw:
                t_fetch = time.time()
                page = fetch_page(url, timeout=15.0, max_bytes=1_400_000, use_cache=False)
                if page.ok and len(page.get("text", "")) > 500:
                    raw = page["text"]
                    try:
                        IMPORTDOOR_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                        cache_path.write_text(raw, encoding="utf-8")
                    except OSError:
                        pass
                    self._log(job_id, f"Downloaded ImportDoor page for HS {chosen_hs} ({time.time() - t_fetch:.1f}s)")
                else:
                    fetch_error = page.get("error") or f"HTTP {page.get('status')}"
                    if cache_path.exists():
                        try:
                            raw = cache_path.read_text(encoding="utf-8", errors="replace")
                        except OSError:
                            raw = ""
                    if raw:
                        self._log(job_id, f"Live fetch failed ({fetch_error}); used older cached ImportDoor page")
                    elif page.get("status") == 404:
                        raise RuntimeError(
                            f"ImportDoor has no public buyer page for HS {chosen_hs}. "
                            "Check the 6-digit code or try a related HS code from the product search."
                        )
                    else:
                        raise RuntimeError(
                            f"Could not load importer data from ImportDoor for HS {chosen_hs} ({fetch_error}). "
                            "Check the internet connection and try again."
                        )

            base_parse = parse_importdoor(chosen_hs, raw, url)
            tables = parse_importdoor_tables(raw)
            importers = _clean_importers(base_parse, tables)
            if not importers:
                raise RuntimeError(
                    f"ImportDoor has no named importers on its public page for HS {chosen_hs}. "
                    "Try another HS code for the same product."
                )
            total_importers = _int(base_parse.get("importer_count"))
            total_suppliers = _int(base_parse.get("supplier_count"))
            shipment_records = _int(base_parse.get("shipment_records"))
            period = base_parse.get("period", "") or ""
            selected = importers[:limit]
            self._log(
                job_id,
                f"Found {len(importers)} named importers on the page"
                + (f" (of {_fmt_int(total_importers)} total)" if total_importers else "")
                + (f" · {_fmt_int(shipment_records)} shipment records" if shipment_records else "")
                + f" · fetching {len(selected)}",
            )

            # 2. Contacts in parallel, cache first.
            self._progress(job_id, 26, "Finding public contacts")
            self._log(job_id, f"Checking {len(selected)} company websites in parallel (cache first)")
            t_contacts = time.time()
            enriched: dict[int, dict] = {}

            def task(index_: int, importer_name: str) -> dict:
                canon = _buyer_canon(importer_name)
                display = _display_company(canon)
                try:
                    return self._enrich_company(importer_name, display, canon, refresh)
                except Exception as exc:  # A failed lookup must not stop the job.
                    return {
                        "display": display, "website": "", "emails": [], "phones": [],
                        "contact": "", "contact_source": "No public contact found in live lookup",
                        "contact_quality": "none", "contact_pages": [], "source_kind": "live",
                        "type": "", "error": f"{type(exc).__name__}: {exc}",
                    }

            workers = min(CONTACT_WORKERS, max(1, len(selected)))
            with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="contact") as pool:
                futures = {
                    pool.submit(task, idx, importer["name"]): idx
                    for idx, importer in enumerate(selected)
                }
                done = 0
                for future in as_completed(futures):
                    idx = futures[future]
                    info = future.result()
                    enriched[idx] = info
                    done += 1
                    kind = info.get("source_kind", "live")
                    if info["emails"]:
                        detail = info["emails"][0] + (f" +{len(info['emails']) - 1}" if len(info["emails"]) > 1 else "")
                    elif info["phones"]:
                        detail = info["phones"][0]
                    elif info.get("website"):
                        detail = "website found, no public email or phone"
                    else:
                        detail = "no public contact found"
                    suffix = " (curated)" if kind == "curated" else (" (cached)" if kind == "cache" else "")
                    self._log(job_id, f"{info['display']}: {detail}{suffix}")
                    self._progress(job_id, 28 + int(56 * done / len(selected)), f"Finding public contacts ({done}/{len(selected)})")
            self.contact_cache.save()
            contacts_done = time.time() - t_contacts
            with_contact_now = sum(
                1 for info in enriched.values() if info.get("emails") or info.get("phones")
            )
            self._log(job_id, f"Contact lookup finished in {contacts_done:.1f}s: {with_contact_now} of {len(selected)} have a public contact")

            # 3. Build and score leads.
            self._progress(job_id, 88, "Scoring and saving leads")
            product_name, segment = _naming(query, chosen_hs, desc, self._get_base_catalog())

            origin_parsed = parse_importdoor_origins(raw)
            origins = [
                _place_title(row["name"]) for row in (tables.get("countries") or [])[:5] if row.get("name")
            ] or list(origin_parsed.get("origins") or [])
            ports = [
                _place_title(row["name"]) for row in (tables.get("ports") or [])[:4] if row.get("name")
            ] or list(origin_parsed.get("ports") or [])
            trend = origin_parsed.get("trend", "")

            pair_map: dict[str, dict[str, int]] = {}
            for supplier, importer, shipments in base_parse.get("pairs") or []:
                bucket = pair_map.setdefault(importer, {})
                bucket[supplier] = bucket.get(supplier, 0) + _int(shipments)
            for name, info in (base_parse.get("importers") or {}).items():
                for supplier in info.get("suppliers") or set():
                    pair_map.setdefault(name, {}).setdefault(supplier, 0)

            origins_text = ""
            if origins:
                shown = origins[:3]
                origins_text = ", ".join(shown[:-1]) + (" and " if len(shown) > 1 else "") + shown[-1]

            leads: list[dict] = []
            used_ids: dict[str, str] = {}
            for idx, importer in enumerate(selected):
                info = enriched[idx]
                company = info["display"]
                name_key = _norm(company)
                base_id = f"{_slug(company)}-us"
                lead_id = base_id
                if lead_id in used_ids and used_ids[lead_id] != name_key:
                    counter = 2
                    while f"{base_id}-{counter}" in used_ids:
                        counter += 1
                    lead_id = f"{base_id}-{counter}"
                used_ids[lead_id] = name_key

                shipments = _int(importer.get("shipments"))
                supplier_counts = pair_map.get(importer["name"], {})
                incumbents = [
                    {"supplier": supplier[:70].strip(), "shipments": count}
                    for supplier, count in sorted(supplier_counts.items(), key=lambda kv: (-kv[1], kv[0]))
                    if count > 0
                ]
                # Also try case-insensitive pair match for slightly different spacing.
                if not incumbents:
                    for pair_importer, bucket in pair_map.items():
                        if _norm(pair_importer) == _norm(importer["name"]):
                            incumbents = [
                                {"supplier": supplier[:70].strip(), "shipments": count}
                                for supplier, count in sorted(bucket.items(), key=lambda kv: (-kv[1], kv[0]))
                                if count > 0
                            ]
                            break

                has_contact = bool(info["emails"] or info["phones"])
                risk = bool(RISK_RE.search(company))
                if risk:
                    tier = "C"
                elif has_contact and shipments >= 25:
                    tier = "A"
                elif has_contact or shipments >= 100:
                    tier = "B"
                else:
                    tier = "C"

                if risk:
                    angle = (
                        f"Listed under HS {chosen_hs}, but the name looks like a logistics or warehouse company. "
                        "Confirm that it buys this product before outreach."
                    )
                else:
                    bits = [f"Importer in ImportDoor customs data for HS {chosen_hs} ({_fmt_int(shipments)} shipment links seen)."]
                    if origins_text:
                        bits.append(f"Goods arrive mainly from {origins_text}.")
                    if incumbents:
                        top_inc = ", ".join(f"{item['supplier']} ({_fmt_int(item['shipments'])})" for item in incumbents[:2])
                        bits.append(f"Suppliers seen: {top_inc}.")
                    if info["source_kind"] == "curated":
                        bits.append("Use the listed contact route and ask for purchasing.")
                    elif has_contact:
                        bits.append("Public contact found on the company website; verify product fit before you write.")
                    else:
                        bits.append("Find the buying contact with the search links before outreach.")
                    angle = " ".join(bits)

                if info.get("type"):
                    buyer_type = info["type"]
                elif risk:
                    buyer_type = f"Listed as a U.S. importer (HS {chosen_hs}); name suggests logistics or warehouse - verify before outreach"
                else:
                    buyer_type = f"U.S. importer named in ImportDoor customs summary (HS {chosen_hs}) - verify product fit"

                sources = [{"label": f"ImportDoor: HS {chosen_hs}", "url": url}]
                website = info.get("website", "")
                if website:
                    sources.append({"label": "Company website", "url": website})
                for page_url in info.get("contact_pages", [])[:1]:
                    if page_url and page_url != website:
                        sources.append({"label": "Company contact page", "url": page_url})

                contact_text = info.get("contact") or "No public contact found yet. Use the search links to find a buying contact."
                product = {
                    "hs": chosen_hs,
                    "product": product_name,
                    "segment": segment,
                    "tier": tier,
                    "angle": angle or DEFAULT_ANGLE,
                    "shipments": shipments,
                    "incumbents": incumbents,
                    "total_importers": total_importers,
                    "period": period,
                    "url": url,
                }
                lead = {
                    "id": lead_id,
                    "company": company,
                    "country": "United States",
                    "country_code": "US",
                    "source": "Live scrape: ImportDoor + company website" if website else "Live scrape: ImportDoor customs summary",
                    "priority": tier,
                    "buyer_type": buyer_type,
                    "products": [product],
                    "hs_codes": [chosen_hs],
                    "segments": [segment],
                    "shipments": shipments,
                    "website": website,
                    "emails": info["emails"],
                    "phones": info["phones"],
                    "contact": contact_text,
                    "contact_source": info["contact_source"],
                    "contact_quality": info["contact_quality"],
                    "angle": angle or DEFAULT_ANGLE,
                    "sources": sources,
                    "generated": True,
                    "risk": risk,
                }
                leads.append(lead)

            leads.sort(key=lambda item: (
                {"A": 0, "B": 1, "C": 2}.get(item["priority"], 2),
                -int(item["shipments"]),
                item["company"].lower(),
            ))

            duration = round(time.time() - started, 1)
            stats = {
                "leads": len(leads),
                "with_contact": sum(1 for lead in leads if lead["emails"] or lead["phones"]),
                "with_email": sum(1 for lead in leads if lead["emails"]),
                "with_phone": sum(1 for lead in leads if lead["phones"]),
                "websites_found": sum(1 for lead in leads if lead["website"]),
                "priority_a": sum(1 for lead in leads if lead["priority"] == "A"),
                "priority_b": sum(1 for lead in leads if lead["priority"] == "B"),
                "priority_c": sum(1 for lead in leads if lead["priority"] == "C"),
                "importers_found": len(importers),
                "importers_total": total_importers,
                "suppliers_total": total_suppliers,
                "shipment_records": shipment_records,
                "duration_seconds": duration,
                "curated_contacts": sum(1 for row in enriched.values() if row.get("source_kind") == "curated"),
                "cached_contacts": sum(1 for row in enriched.values() if row.get("source_kind") == "cache"),
                "risk_names": sum(1 for lead in leads if lead.get("risk")),
            }
            record = {
                "hs": chosen_hs,
                "query": query,
                "product": product_name,
                "hs_desc": desc,
                "segment": segment,
                "updated_at": _now(),
                "duration_seconds": duration,
                "url": url,
                "origins": origins,
                "ports": ports,
                "trend": trend,
                "stats": stats,
                "leads": leads,
            }
            products = self.store.load()
            products[chosen_hs] = record
            self.store.save(products)
            self._invalidate_catalog()

            result = {
                "hs": chosen_hs,
                "query": query,
                "product": product_name,
                "hs_desc": desc,
                "segment": segment,
                "updated_at": record["updated_at"],
                "duration_seconds": duration,
                "origins": origins,
                "ports": ports,
                "trend": trend,
                "stats": stats,
                "alternatives": alternatives,
                "preview": [
                    {
                        "id": lead["id"],
                        "company": lead["company"],
                        "priority": lead["priority"],
                        "emails": lead["emails"][:2],
                        "phones": lead["phones"][:1],
                        "website": lead["website"],
                        "shipments": lead["shipments"],
                        "contact_quality": lead["contact_quality"],
                        "risk": bool(lead.get("risk")),
                    }
                    for lead in leads
                ],
            }
            self._progress(job_id, 99, "Saving leads")
            self._log(
                job_id,
                f"Saved {len(leads)} leads for HS {chosen_hs} in {duration:.1f}s "
                f"({stats['with_email']} with email, {stats['with_phone']} with phone, {stats['priority_a']} priority A)",
            )
            self._finish(job_id, status="done", result=result)
        except Exception as exc:
            message = str(exc).strip() or type(exc).__name__
            self._log(job_id, f"Failed: {message}")
            self._finish(job_id, status="error", error=message)
