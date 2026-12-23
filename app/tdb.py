"""Upload a TDB export (CSV / TSV / Excel), store it locally and analyse it.

The app does not log in to The Dollar Business or scrape it. The user exports a
file from their own paid account and uploads it here. Data is saved in a local
SQLite file (data/tdb.db). Nothing leaves this computer unless the user runs the
optional AI analyst.

Core jobs:
  - read CSV, TSV and XLSX files with flexible column mapping
  - store shipment rows in SQLite
  - find potential buyers and rank them with a transparent score
  - show monthly trends, top products, countries and suppliers
  - export the ranked buyers to CSV
"""

from __future__ import annotations

import base64
import csv
import io
import json
import math
import os
import re
import sqlite3
import threading
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB_PATH = DATA / "tdb.db"
UPLOAD_DIR = DATA / "tdb_uploads"
MAX_UPLOAD_BYTES = 35 * 1024 * 1024
PREVIEW_ROWS = 8
HEADER_SCAN_ROWS = 30

try:  # openpyxl is already installed for the Excel pack; keep XLSX optional.
    from openpyxl import load_workbook
except Exception:  # pragma: no cover
    load_workbook = None

FIELDS = [
    ("buyer", "Buyer / importer", True),
    ("supplier", "Supplier / exporter", False),
    ("hs_code", "HS / HSN code", False),
    ("product", "Product description", False),
    ("date", "Shipment date", False),
    ("value", "Value (USD)", False),
    ("quantity", "Quantity / weight", False),
    ("buyer_country", "Buyer country", False),
    ("supplier_country", "Supplier country", False),
    ("port", "Port", False),
    ("email", "Email", False),
    ("phone", "Phone", False),
    ("website", "Website", False),
    ("address", "Address", False),
]

FIELD_SYNONYMS = {
    "buyer": [
        "importer name", "importer", "consignee name", "consignee", "buyer name", "buyer",
        "foreign buyer", "purchaser", "customer name", "customer", "importing company",
        "company name", "company", "notifying party", "notify party",
    ],
    "supplier": [
        "exporter name", "exporter", "supplier name", "supplier", "shipper name", "shipper",
        "seller", "manufacturer", "indian exporter", "exporter supplier", "vendor",
    ],
    "hs_code": [
        "hs code", "hsn code", "hs code 6 digit", "hs code 8 digit", "hs6", "hscode", "hsn",
        "hs", "harmonized code", "harmonized system", "hs code hsn code", "itc hs code",
    ],
    "product": [
        "product description", "product", "description", "commodity", "goods description",
        "item description", "product name", "item", "hs description", "commodity description",
    ],
    "date": [
        "shipment date", "date of shipment", "bill of lading date", "bl date", "import date",
        "export date", "invoice date", "date", "period", "month", "shipment date yyyy mm dd",
    ],
    "value": [
        "value usd", "value in usd", "usd value", "fob value", "cif value", "invoice value",
        "amount usd", "amount in usd", "total value", "value", "amount", "price", "dollar value",
    ],
    "quantity": [
        "quantity", "qty", "net weight", "weight", "weight kg", "quantity unit", "qty unit",
        "total quantity", "quantity kg", "gross weight", "net weight kg",
    ],
    "buyer_country": [
        "destination country", "importer country", "buyer country", "consignee country",
        "country of destination", "country of import", "import country", "country",
    ],
    "supplier_country": [
        "origin country", "exporter country", "supplier country", "country of origin",
        "origin", "country of export", "export country",
    ],
    "port": [
        "port of discharge", "destination port", "port", "port of loading", "loading port",
        "discharge port", "port name",
    ],
    "email": ["email", "e mail", "email address", "contact email", "mail id", "email id"],
    "phone": ["phone", "mobile", "telephone", "phone number", "contact number", "whatsapp", "tel"],
    "website": ["website", "web", "url", "web address", "domain", "company website"],
    "address": ["address", "street address", "full address", "office address", "registered address"],
}


class TdbError(ValueError):
    """A user-facing error for upload or import."""


_db_lock = threading.Lock()


def _connect() -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def _init_db() -> None:
    with _db_lock:
        conn = _connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS datasets (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    filename TEXT NOT NULL DEFAULT '',
                    uploaded_at TEXT NOT NULL,
                    row_count INTEGER NOT NULL DEFAULT 0,
                    buyers_count INTEGER NOT NULL DEFAULT 0,
                    suppliers_count INTEGER NOT NULL DEFAULT 0,
                    hs_count INTEGER NOT NULL DEFAULT 0,
                    total_value REAL NOT NULL DEFAULT 0,
                    date_min TEXT NOT NULL DEFAULT '',
                    date_max TEXT NOT NULL DEFAULT '',
                    columns TEXT NOT NULL DEFAULT '[]',
                    mapping TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS shipments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dataset_id TEXT NOT NULL,
                    buyer TEXT NOT NULL DEFAULT '',
                    buyer_key TEXT NOT NULL DEFAULT '',
                    supplier TEXT NOT NULL DEFAULT '',
                    supplier_key TEXT NOT NULL DEFAULT '',
                    hs_code TEXT NOT NULL DEFAULT '',
                    hs6 TEXT NOT NULL DEFAULT '',
                    product TEXT NOT NULL DEFAULT '',
                    shipment_date TEXT NOT NULL DEFAULT '',
                    year INTEGER,
                    month TEXT NOT NULL DEFAULT '',
                    value_usd REAL,
                    quantity REAL,
                    quantity_unit TEXT NOT NULL DEFAULT '',
                    buyer_country TEXT NOT NULL DEFAULT '',
                    supplier_country TEXT NOT NULL DEFAULT '',
                    port TEXT NOT NULL DEFAULT '',
                    email TEXT NOT NULL DEFAULT '',
                    phone TEXT NOT NULL DEFAULT '',
                    website TEXT NOT NULL DEFAULT '',
                    address TEXT NOT NULL DEFAULT ''
                );
                CREATE INDEX IF NOT EXISTS idx_shipments_dataset ON shipments(dataset_id);
                CREATE INDEX IF NOT EXISTS idx_shipments_buyer ON shipments(dataset_id, buyer_key);
                CREATE INDEX IF NOT EXISTS idx_shipments_hs ON shipments(dataset_id, hs6);
                CREATE INDEX IF NOT EXISTS idx_shipments_date ON shipments(dataset_id, shipment_date);
                CREATE INDEX IF NOT EXISTS idx_shipments_country ON shipments(dataset_id, buyer_country);
                """
            )
            conn.commit()
        finally:
            conn.close()


_init_db()

# ---------------------------------------------------------------------------
# File reading and column detection
# ---------------------------------------------------------------------------


def _clean_cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return re.sub(r"\s+", " ", str(value)).strip()


def _decode_text(data: bytes) -> str:
    for enc in ("utf-8-sig", "utf-16", "utf-8", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _detect_delimiter(text: str) -> str:
    sample = text[:30000]
    counts = {d: sample.count(d) for d in (",", "\t", ";", "|")}
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else ","


def _norm_header(value: str) -> str:
    text = _clean_cell(value).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text).strip()
    return re.sub(r"\s+", " ", text)


def _sheet_rows(data: bytes, ext: str, sheet: str | None = None) -> tuple[list[str], str, list[list[str]], list[str]]:
    """Return (sheet_names, chosen_sheet, all_rows_as_strings, raw rows)."""
    if ext in ("xlsx", "xlsm"):
        if load_workbook is None:
            raise TdbError("Excel upload needs the openpyxl package. Install it with: pip install openpyxl")
        try:
            wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        except Exception as exc:
            raise TdbError(f"Could not read the Excel file ({exc}).") from exc
        names = list(wb.sheetnames)
        chosen = sheet if sheet in names else names[0]
        ws = wb[chosen]
        rows: list[list[str]] = []
        for row in ws.iter_rows(values_only=True):
            rows.append([_clean_cell(cell) for cell in row])
        wb.close()
        return names, chosen, rows, rows

    text = _decode_text(data)
    delimiter = _detect_delimiter(text)
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    rows = [[_clean_cell(cell) for cell in row] for row in reader]
    return ["Sheet1"], "Sheet1", rows, rows


def _find_header_row(rows: list[list[str]]) -> int:
    best_idx = -1
    best_score = -1.0
    keywords = set()
    for words in FIELD_SYNONYMS.values():
        keywords.update(_norm_header(w) for w in words)
    keyword_tokens = {token for word in keywords for token in word.split() if len(token) >= 3}
    for idx, row in enumerate(rows[:HEADER_SCAN_ROWS]):
        cells = [c for c in row if c]
        if len(cells) < 2:
            continue
        norms = [_norm_header(c) for c in cells]
        hits = 0
        for norm in norms:
            tokens = set(norm.split())
            if norm in keywords or (tokens & keyword_tokens):
                hits += 1
        score = hits * 4.0 + min(len(set(norms)), 12) + min(len(cells), 25) * 0.15
        if score > best_score:
            best_score = score
            best_idx = idx
    if best_idx < 0:
        raise TdbError("Could not find a header row. Check that the file has column names in the first rows.")
    return best_idx


def _make_headers(row: list[str]) -> list[str]:
    headers: list[str] = []
    seen: dict[str, int] = {}
    for idx, cell in enumerate(row):
        name = _clean_cell(cell) or f"Column {idx + 1}"
        base = name
        count = seen.get(base, 0) + 1
        seen[base] = count
        if count > 1:
            name = f"{base} ({count})"
        headers.append(name)
    return headers


def _score_header(field: str, header_norm: str) -> float:
    if not header_norm:
        return 0.0
    synonyms = [_norm_header(s) for s in FIELD_SYNONYMS.get(field, [])]
    best = 0.0
    for syn in synonyms:
        if header_norm == syn:
            best = max(best, 100.0 + len(syn))
        elif syn in header_norm or header_norm in syn:
            best = max(best, 60.0 + min(len(syn), len(header_norm)))
        else:
            syn_tokens = set(syn.split())
            head_tokens = set(header_norm.split())
            overlap = len(syn_tokens & head_tokens)
            if overlap and syn_tokens:
                best = max(best, 25.0 * overlap / len(syn_tokens))
    return best


def suggest_mapping(headers: list[str]) -> dict[str, str]:
    """Return {field: header} using header synonyms. Each header is used once."""
    norms = {h: _norm_header(h) for h in headers}
    candidates: list[tuple[float, str, str]] = []
    for field, _label, _required in FIELDS:
        for header in headers:
            score = _score_header(field, norms[header])
            if score >= 30.0:
                candidates.append((score, field, header))
    # Prefer exact matches first, then assign greedily.
    candidates.sort(key=lambda item: (-item[0], item[1], item[2]))
    mapping: dict[str, str] = {}
    used_headers: set[str] = set()
    for _score, field, header in candidates:
        if field in mapping or header in used_headers:
            continue
        mapping[field] = header
        used_headers.add(header)
    return mapping


def _read_upload(upload_id: str) -> tuple[bytes, str, dict]:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    meta_path = UPLOAD_DIR / f"{upload_id}.json"
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TdbError("Upload expired or not found. Choose the file again.") from exc
    file_path = UPLOAD_DIR / meta.get("stored", "")
    try:
        data = file_path.read_bytes()
    except OSError as exc:
        raise TdbError("Upload file not found. Choose the file again.") from exc
    return data, meta.get("ext", ""), meta


def _parse_preview(data: bytes, ext: str, sheet: str | None = None) -> dict:
    sheets, chosen, rows, _raw = _sheet_rows(data, ext, sheet)
    if not rows:
        raise TdbError("The file is empty.")
    header_idx = _find_header_row(rows)
    headers = _make_headers(rows[header_idx])
    data_rows = []
    for row in rows[header_idx + 1:]:
        if not any(cell for cell in row):
            continue
        padded = list(row) + [""] * (len(headers) - len(row))
        data_rows.append(padded[:len(headers)])
    preview = [dict(zip(headers, row)) for row in data_rows[:PREVIEW_ROWS]]
    return {
        "sheets": sheets,
        "sheet": chosen,
        "header_row": header_idx + 1,
        "headers": headers,
        "preview": preview,
        "sample_rows": data_rows[:PREVIEW_ROWS],
        "total_rows": len(data_rows),
        "suggested_mapping": suggest_mapping(headers),
    }


def save_upload(filename: str, content_base64: str) -> dict:
    filename = os.path.basename(str(filename or "upload.csv")).strip() or "upload.csv"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("csv", "tsv", "txt", "xlsx", "xlsm"):
        raise TdbError("Use a CSV, TSV or Excel (.xlsx) file.")
    try:
        raw = base64.b64decode(content_base64 or "", validate=False)
    except Exception as exc:
        raise TdbError("Could not decode the uploaded file.") from exc
    if not raw:
        raise TdbError("The file is empty.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise TdbError(f"The file is too large (limit {MAX_UPLOAD_BYTES // (1024 * 1024)} MB). Split it into smaller files.")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    upload_id = uuid.uuid4().hex[:12]
    stored = f"{upload_id}.{ext}"
    (UPLOAD_DIR / stored).write_bytes(raw)
    meta = {"upload_id": upload_id, "filename": filename, "ext": ext, "stored": stored, "size": len(raw)}
    (UPLOAD_DIR / f"{upload_id}.json").write_text(json.dumps(meta), encoding="utf-8")
    info = _parse_preview(raw, ext)
    meta.update({"sheets": info["sheets"], "sheet": info["sheet"]})
    (UPLOAD_DIR / f"{upload_id}.json").write_text(json.dumps(meta), encoding="utf-8")
    info.update({"upload_id": upload_id, "filename": filename, "size": len(raw)})
    return info


def preview_upload(upload_id: str, sheet: str | None = None) -> dict:
    data, ext, meta = _read_upload(upload_id)
    info = _parse_preview(data, ext, sheet)
    info.update({"upload_id": upload_id, "filename": meta.get("filename", ""), "size": meta.get("size", 0)})
    return info


# ---------------------------------------------------------------------------
# Normalisation helpers
# ---------------------------------------------------------------------------


def _company_key(value: str) -> str:
    text = re.sub(r"[^A-Za-z0-9]+", " ", str(value or "").upper())
    return re.sub(r"\s+", " ", text).strip()


def _clean_company(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip(" -:;,.")


def _parse_number(value) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    negative = text.startswith("(") and text.endswith(")")
    text = text.strip("()")
    text = re.sub(r"(?i)\b(usd|inr|rs\.?|rupees|dollars?)\b", "", text)
    text = text.replace("$", "").replace(",", "").replace(" ", "")
    mult = 1.0
    lower = text.lower()
    if lower.endswith(("million", "mn", "m")):
        mult = 1_000_000.0
        lower = re.sub(r"(million|mn|m)$", "", lower)
    elif lower.endswith(("crore", "cr")):
        mult = 10_000_000.0
        lower = re.sub(r"(crore|cr)$", "", lower)
    elif lower.endswith(("lakh", "lac")):
        mult = 100_000.0
        lower = re.sub(r"(lakh|lac)$", "", lower)
    elif lower.endswith("k"):
        mult = 1_000.0
        lower = lower[:-1]
    try:
        number = float(lower) * mult
    except ValueError:
        match = re.search(r"[-+]?\d+(?:\.\d+)?", lower)
        if not match:
            return None
        try:
            number = float(match.group(0)) * mult
        except ValueError:
            return None
    return -number if negative else number


def _parse_quantity(value) -> tuple[float | None, str]:
    if value is None:
        return None, ""
    if isinstance(value, (int, float)):
        return float(value), ""
    text = str(value).strip()
    if not text:
        return None, ""
    number = _parse_number(text)
    unit_match = re.search(r"(?i)(kgs?|kilograms?|gms?|mt|tonnes?|tons?|pcs?|pieces?|units?|litres?|ltrs?|l|m3|sqm)\b", text)
    unit = unit_match.group(1).upper() if unit_match else ""
    return number, unit


_DATE_FORMATS = (
    "%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y",
    "%m/%d/%Y", "%d-%b-%Y", "%d %b %Y", "%d-%B-%Y", "%d %B %Y",
    "%b %d, %Y", "%b %d %Y", "%B %d, %Y", "%B %d %Y", "%Y-%m", "%m/%Y", "%b-%Y", "%b %Y",
    "%d-%m-%y", "%d/%m/%y", "%m/%d/%y",
)


def _parse_date(value) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, (int, float)):
        if 20000 <= float(value) <= 60000:
            return (date(1899, 12, 30) + timedelta(days=int(value))).isoformat()
        return ""
    text = str(value).strip()
    if not text:
        return ""
    text = re.sub(r"T\d{2}:\d{2}.*$", "", text)
    text = re.sub(r"\s+\d{1,2}:\d{2}(:\d{2})?$", "", text)
    text = text.replace("Sept", "Sep")
    for fmt in _DATE_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt).date()
            return parsed.isoformat()
        except ValueError:
            continue
    # Try to pull "Oct 2026" or "2026-10" style months.
    for pattern, fmt in (
        (r"^([A-Za-z]{3,9})\s+(\d{4})$", "%b %Y"),
        (r"^(\d{4})[-/](\d{1,2})$", "%Y-%m"),
        (r"^(\d{1,2})[-/](\d{4})$", "%m/%Y"),
    ):
        match = re.match(pattern, text)
        if match:
            try:
                return datetime.strptime(text, fmt).date().replace(day=1).isoformat()
            except ValueError:
                continue
    return ""


def _clean_hs(value) -> tuple[str, str]:
    if value is None:
        return "", ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    digits = re.sub(r"\D", "", str(value))
    if not digits:
        return "", ""
    hs_code = digits[:8]
    hs6 = digits[:6] if len(digits) >= 6 else digits
    return hs_code, hs6


def _pick(row: dict[str, str], mapping: dict[str, str], field: str) -> str:
    header = mapping.get(field)
    if not header:
        return ""
    value = row.get(header, "")
    if isinstance(value, str):
        return value.strip()
    return _clean_cell(value)


# ---------------------------------------------------------------------------
# Import into SQLite
# ---------------------------------------------------------------------------


def import_dataset(upload_id: str, sheet: str | None, dataset_name: str, mapping: dict) -> dict:
    if not isinstance(mapping, dict) or not mapping.get("buyer"):
        raise TdbError("Choose the buyer / importer column before import.")
    data, ext, meta = _read_upload(upload_id)
    sheets, chosen, rows, _raw = _sheet_rows(data, ext, sheet or meta.get("sheet"))
    if not rows:
        raise TdbError("The file is empty.")
    header_idx = _find_header_row(rows)
    headers = _make_headers(rows[header_idx])
    # Accept mapping by header name; drop unknown headers.
    clean_mapping: dict[str, str] = {}
    for field, _label, _required in FIELDS:
        header = str(mapping.get(field) or "").strip()
        if header in headers:
            clean_mapping[field] = header
    if not clean_mapping.get("buyer"):
        raise TdbError("The buyer / importer column was not found in this sheet.")

    name = re.sub(r"\s+", " ", str(dataset_name or "").strip()) or meta.get("filename", "TDB data")
    name = name[:120]
    dataset_id = uuid.uuid4().hex[:12]
    uploaded_at = datetime.now().isoformat(timespec="seconds")

    db = _connect()
    try:
        with _db_lock:
            db.execute(
                "INSERT INTO datasets (id, name, filename, uploaded_at, columns, mapping) VALUES (?, ?, ?, ?, ?, ?)",
                (dataset_id, name, meta.get("filename", ""), uploaded_at, json.dumps(headers), json.dumps(clean_mapping)),
            )
            db.commit()

        batch: list[tuple] = []
        inserted = 0
        buyers: set[str] = set()
        suppliers: set[str] = set()
        hs_set: set[str] = set()
        total_value = 0.0
        date_min = ""
        date_max = ""

        def flush() -> None:
            nonlocal inserted
            if not batch:
                return
            db.executemany(
                """INSERT INTO shipments (
                    dataset_id, buyer, buyer_key, supplier, supplier_key, hs_code, hs6, product,
                    shipment_date, year, month, value_usd, quantity, quantity_unit,
                    buyer_country, supplier_country, port, email, phone, website, address
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                batch,
            )
            db.commit()
            inserted += len(batch)
            batch.clear()

        for raw_row in rows[header_idx + 1:]:
            if not any(cell for cell in raw_row):
                continue
            padded = list(raw_row) + [""] * (len(headers) - len(raw_row))
            row = dict(zip(headers, padded[:len(headers)]))
            buyer = _clean_company(_pick(row, clean_mapping, "buyer"))
            if not buyer:
                continue
            supplier = _clean_company(_pick(row, clean_mapping, "supplier"))
            hs_raw = _pick(row, clean_mapping, "hs_code")
            hs_code, hs6 = _clean_hs(hs_raw)
            product = _pick(row, clean_mapping, "product")
            shipment_date = _parse_date(_pick(row, clean_mapping, "date"))
            year = int(shipment_date[:4]) if len(shipment_date) >= 4 and shipment_date[:4].isdigit() else None
            month = shipment_date[:7] if shipment_date else ""
            value = _parse_number(_pick(row, clean_mapping, "value"))
            quantity, unit = _parse_quantity(_pick(row, clean_mapping, "quantity"))
            buyer_country = _pick(row, clean_mapping, "buyer_country")
            supplier_country = _pick(row, clean_mapping, "supplier_country")
            port = _pick(row, clean_mapping, "port")
            email = _pick(row, clean_mapping, "email")
            phone = _pick(row, clean_mapping, "phone")
            website = _pick(row, clean_mapping, "website")
            address = _pick(row, clean_mapping, "address")
            buyer_key = _company_key(buyer)
            supplier_key = _company_key(supplier)
            buyers.add(buyer_key)
            if supplier_key:
                suppliers.add(supplier_key)
            if hs6:
                hs_set.add(hs6)
            if value:
                total_value += value
            if shipment_date:
                if not date_min or shipment_date < date_min:
                    date_min = shipment_date
                if not date_max or shipment_date > date_max:
                    date_max = shipment_date
            batch.append((
                dataset_id, buyer[:240], buyer_key[:240], supplier[:240], supplier_key[:240],
                hs_code, hs6, product[:400], shipment_date, year, month,
                value, quantity, unit, buyer_country[:120], supplier_country[:120], port[:160],
                email[:200], phone[:80], website[:300], address[:400],
            ))
            if len(batch) >= 2000:
                flush()
        flush()

        db.execute(
            """UPDATE datasets SET row_count=?, buyers_count=?, suppliers_count=?, hs_count=?,
               total_value=?, date_min=?, date_max=? WHERE id=?""",
            (inserted, len(buyers), len(suppliers), len(hs_set), total_value, date_min, date_max, dataset_id),
        )
        db.commit()
    except sqlite3.Error as exc:
        raise TdbError(f"Could not save the data ({exc}).") from exc
    finally:
        db.close()

    if inserted == 0:
        delete_dataset(dataset_id)
        raise TdbError("No rows had a buyer name. Check the column mapping and the file.")

    # Remove the temporary upload after a successful import.
    try:
        (UPLOAD_DIR / meta.get("stored", "")).unlink(missing_ok=True)
        (UPLOAD_DIR / f"{upload_id}.json").unlink(missing_ok=True)
    except OSError:
        pass

    return get_dataset(dataset_id) or {"id": dataset_id, "name": name, "row_count": inserted}


def _row_to_dataset(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "filename": row["filename"],
        "uploaded_at": row["uploaded_at"],
        "row_count": row["row_count"],
        "buyers_count": row["buyers_count"],
        "suppliers_count": row["suppliers_count"],
        "hs_count": row["hs_count"],
        "total_value": row["total_value"],
        "date_min": row["date_min"],
        "date_max": row["date_max"],
        "columns": json.loads(row["columns"] or "[]"),
        "mapping": json.loads(row["mapping"] or "{}"),
    }


def list_datasets() -> list[dict]:
    conn = _connect()
    try:
        rows = conn.execute("SELECT * FROM datasets ORDER BY uploaded_at DESC").fetchall()
        return [_row_to_dataset(row) for row in rows]
    finally:
        conn.close()


def get_dataset(dataset_id: str) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM datasets WHERE id=?", (str(dataset_id),)).fetchone()
        return _row_to_dataset(row) if row else None
    finally:
        conn.close()


def delete_dataset(dataset_id: str) -> bool:
    conn = _connect()
    try:
        with _db_lock:
            conn.execute("DELETE FROM shipments WHERE dataset_id=?", (str(dataset_id),))
            cur = conn.execute("DELETE FROM datasets WHERE id=?", (str(dataset_id),))
            conn.commit()
            return cur.rowcount > 0
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------


def _where(dataset_id: str, hs: str = "", country: str = "", q: str = "") -> tuple[str, list]:
    clauses = ["dataset_id = ?"]
    params: list = [dataset_id]
    hs_digits = re.sub(r"\D", "", str(hs or ""))
    if hs_digits:
        clauses.append("hs6 LIKE ?")
        params.append(hs_digits[:6] + "%")
    if country:
        clauses.append("UPPER(buyer_country) = UPPER(?)")
        params.append(country.strip())
    query = str(q or "").strip()
    if query:
        like = f"%{query}%"
        clauses.append("(buyer LIKE ? OR supplier LIKE ? OR product LIKE ? OR hs_code LIKE ? OR buyer_country LIKE ?)")
        params.extend([like, like, like, like, like])
    return " AND ".join(clauses), params


def _in_clause(keys: list[str]) -> str:
    return ",".join("?" for _ in keys)


def _buyer_score(row: dotdict_like, date_max: str) -> tuple[int, list[str]]:
    shipments = int(row["shipments"] or 0)
    value = float(row["value"] or 0)
    suppliers = int(row["suppliers_count"] or 0)
    last = row["last_date"] or ""
    recent_value = float(row["recent_value"] or 0)
    previous_value = float(row["previous_value"] or 0)
    score = 0.0
    reasons: list[str] = []

    score += min(30.0, math.log10(shipments + 1) * 14.0)
    if shipments:
        reasons.append(f"{shipments:,} shipment{'s' if shipments != 1 else ''}")
    if last and date_max:
        try:
            days = (date.fromisoformat(date_max) - date.fromisoformat(last)).days
        except ValueError:
            days = 9999
        if days <= 365:
            score += 20
            reasons.append(f"last shipment {last}")
        elif days <= 730:
            score += 10
            reasons.append(f"last shipment {last}")
    if suppliers >= 3:
        score += 15
        reasons.append(f"{suppliers} suppliers")
    elif suppliers == 2:
        score += 10
        reasons.append("2 suppliers")
    elif suppliers == 1:
        score += 5
    if value > 0:
        score += min(20.0, math.log10(value + 1) * 3.5)
        reasons.append(f"${value:,.0f} value")
    if recent_value > 0 and previous_value > 0:
        if recent_value > previous_value * 1.1:
            score += 15
            reasons.append("value up vs previous year")
        elif recent_value < previous_value * 0.9:
            score -= 5
    elif recent_value > 0 and previous_value == 0:
        score += 10
        reasons.append("new in the last 12 months")
    return max(0, min(100, int(round(score)))), reasons[:5]


class dotdict_like(dict):
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc


def analyze_dataset(dataset_id: str, hs: str = "", country: str = "", q: str = "", limit: int = 50) -> dict:
    dataset = get_dataset(dataset_id)
    if not dataset:
        raise TdbError("Dataset not found.")
    limit = max(1, min(500, int(limit or 50)))
    where, params = _where(dataset_id, hs, country, q)

    conn = _connect()
    try:
        summary_row = conn.execute(
            f"""SELECT COUNT(*) AS rows,
                       COUNT(DISTINCT buyer_key) AS buyers,
                       COUNT(DISTINCT supplier_key) AS suppliers,
                       COALESCE(SUM(value_usd), 0) AS value,
                       COALESCE(SUM(quantity), 0) AS quantity,
                       MIN(NULLIF(shipment_date, '')) AS date_min,
                       MAX(NULLIF(shipment_date, '')) AS date_max,
                       AVG(value_usd) AS avg_value
                FROM shipments WHERE {where}""",
            params,
        ).fetchone()
        date_min = summary_row["date_min"] or dataset["date_max"] or ""
        date_max = summary_row["date_max"] or dataset["date_max"] or ""
        recent_start = ""
        previous_start = ""
        if date_max:
            try:
                end = date.fromisoformat(date_max)
                recent_start = (end - timedelta(days=365)).isoformat()
                previous_start = (end - timedelta(days=730)).isoformat()
            except ValueError:
                recent_start = previous_start = ""

        monthly = [
            {"period": row["month"], "shipments": row["shipments"], "value_usd": row["value"] or 0}
            for row in conn.execute(
                f"""SELECT month, COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value
                    FROM shipments WHERE {where} AND month != ''
                    GROUP BY month ORDER BY month""",
                params,
            ).fetchall()
        ]
        yearly = [
            {"period": str(row["year"]), "shipments": row["shipments"], "value_usd": row["value"] or 0}
            for row in conn.execute(
                f"""SELECT year, COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value
                    FROM shipments WHERE {where} AND year IS NOT NULL
                    GROUP BY year ORDER BY year""",
                params,
            ).fetchall()
        ]
        recent_summary = conn.execute(
            f"""SELECT
                  COALESCE(SUM(CASE WHEN shipment_date >= ? AND shipment_date <= ? THEN value_usd ELSE 0 END), 0) AS recent_value,
                  COALESCE(SUM(CASE WHEN shipment_date >= ? AND shipment_date < ? THEN value_usd ELSE 0 END), 0) AS previous_value,
                  SUM(CASE WHEN shipment_date >= ? AND shipment_date <= ? THEN 1 ELSE 0 END) AS recent_shipments,
                  SUM(CASE WHEN shipment_date >= ? AND shipment_date < ? THEN 1 ELSE 0 END) AS previous_shipments
                FROM shipments WHERE {where}""",
            [recent_start, date_max, previous_start, recent_start, recent_start, date_max, previous_start, recent_start] + params,
        ).fetchone() if recent_start else None

        top_products = [
            {"hs6": row["hs6"], "hs_code": row["hs_code"] or row["hs6"], "product": row["product"],
             "shipments": row["shipments"], "value_usd": row["value"] or 0, "buyers": row["buyers"]}
            for row in conn.execute(
                f"""SELECT hs6, MAX(hs_code) AS hs_code, MAX(product) AS product,
                           COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value,
                           COUNT(DISTINCT buyer_key) AS buyers
                    FROM shipments WHERE {where} AND (hs6 != '' OR product != '')
                    GROUP BY hs6, CASE WHEN hs6 = '' THEN product ELSE '' END
                    ORDER BY value DESC, shipments DESC LIMIT 15""",
                params,
            ).fetchall()
        ]
        top_countries = [
            {"country": row["buyer_country"], "shipments": row["shipments"],
             "value_usd": row["value"] or 0, "buyers": row["buyers"]}
            for row in conn.execute(
                f"""SELECT buyer_country, COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value,
                           COUNT(DISTINCT buyer_key) AS buyers
                    FROM shipments WHERE {where} AND buyer_country != ''
                    GROUP BY UPPER(buyer_country) ORDER BY value DESC, shipments DESC LIMIT 15""",
                params,
            ).fetchall()
        ]
        top_suppliers = [
            {"supplier": row["supplier"], "shipments": row["shipments"],
             "value_usd": row["value"] or 0, "buyers": row["buyers"]}
            for row in conn.execute(
                f"""SELECT supplier_key, MAX(supplier) AS supplier, COUNT(*) AS shipments,
                           COALESCE(SUM(value_usd), 0) AS value, COUNT(DISTINCT buyer_key) AS buyers
                    FROM shipments WHERE {where} AND supplier_key != ''
                    GROUP BY supplier_key ORDER BY value DESC, shipments DESC LIMIT 15""",
                params,
            ).fetchall()
        ]
        hs_options = [
            {"hs6": row["hs6"], "product": row["product"], "shipments": row["shipments"]}
            for row in conn.execute(
                f"""SELECT hs6, MAX(product) AS product, COUNT(*) AS shipments
                    FROM shipments WHERE dataset_id = ? AND hs6 != ''
                    GROUP BY hs6 ORDER BY shipments DESC, hs6 LIMIT 200""",
                (dataset_id,),
            ).fetchall()
        ]
        country_options = [
            row["buyer_country"] for row in conn.execute(
                "SELECT DISTINCT buyer_country FROM shipments WHERE dataset_id = ? AND buyer_country != '' ORDER BY UPPER(buyer_country)",
                (dataset_id,),
            ).fetchall()
        ]

        # Fetch candidate buyers by value and by shipment count; merge both lists.
        base_sql = f"""SELECT buyer_key, MAX(buyer) AS buyer, MAX(buyer_country) AS country, MAX(buyer_country) AS buyer_country,
                              COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value,
                              COALESCE(SUM(quantity), 0) AS quantity, MAX(quantity_unit) AS unit,
                              MIN(NULLIF(shipment_date, '')) AS first_date, MAX(NULLIF(shipment_date, '')) AS last_date,
                              COUNT(DISTINCT supplier_key) AS suppliers_count,
                              MAX(email) AS email, MAX(phone) AS phone, MAX(website) AS website, MAX(address) AS address,
                              COALESCE(SUM(CASE WHEN shipment_date >= ? AND shipment_date <= ? THEN value_usd ELSE 0 END), 0) AS recent_value,
                              COALESCE(SUM(CASE WHEN shipment_date >= ? AND shipment_date < ? THEN value_usd ELSE 0 END), 0) AS previous_value,
                              SUM(CASE WHEN shipment_date >= ? AND shipment_date <= ? THEN 1 ELSE 0 END) AS recent_count
                       FROM shipments WHERE {where} AND buyer_key != ''
                       GROUP BY buyer_key"""
        window_params = [recent_start, date_max, previous_start, recent_start, recent_start, date_max]
        by_value = conn.execute(base_sql + " ORDER BY value DESC, shipments DESC LIMIT 400", window_params + params).fetchall()
        by_count = conn.execute(base_sql + " ORDER BY shipments DESC, value DESC LIMIT 400", window_params + params).fetchall()
        candidate_map: dict[str, sqlite3.Row] = {}
        for row in list(by_value) + list(by_count):
            candidate_map.setdefault(row["buyer_key"], row)
        top_candidates = list(candidate_map.values())

        # Supplier and product breakdowns for the candidate buyers.
        supplier_map: dict[str, list[dict]] = {}
        product_map: dict[str, list[dict]] = {}
        keys = [row["buyer_key"] for row in top_candidates]
        for start in range(0, len(keys), 300):
            chunk = keys[start:start + 300]
            marks = _in_clause(chunk)
            for row in conn.execute(
                f"""SELECT buyer_key, supplier_key, MAX(supplier) AS supplier, COUNT(*) AS shipments,
                           COALESCE(SUM(value_usd), 0) AS value
                    FROM shipments WHERE {where} AND buyer_key IN ({marks}) AND supplier_key != ''
                    GROUP BY buyer_key, supplier_key ORDER BY shipments DESC, value DESC""",
                params + chunk,
            ).fetchall():
                supplier_map.setdefault(row["buyer_key"], []).append(
                    {"supplier": row["supplier"], "shipments": row["shipments"], "value_usd": row["value"] or 0}
                )
            for row in conn.execute(
                f"""SELECT buyer_key, hs6, MAX(hs_code) AS hs_code, MAX(product) AS product,
                           COUNT(*) AS shipments, COALESCE(SUM(value_usd), 0) AS value
                    FROM shipments WHERE {where} AND buyer_key IN ({marks}) AND (hs6 != '' OR product != '')
                    GROUP BY buyer_key, hs6, CASE WHEN hs6 = '' THEN product ELSE '' END
                    ORDER BY shipments DESC, value DESC""",
                params + chunk,
            ).fetchall():
                product_map.setdefault(row["buyer_key"], []).append(
                    {"hs6": row["hs6"], "hs_code": row["hs_code"] or row["hs6"], "product": row["product"],
                     "shipments": row["shipments"], "value_usd": row["value"] or 0}
                )
    finally:
        conn.close()

    buyers: list[dict] = []
    for row in top_candidates:
        score, reasons = _buyer_score(dotdict_like(dict(row)), date_max)
        suppliers_list = supplier_map.get(row["buyer_key"], [])[:5]
        products_list = product_map.get(row["buyer_key"], [])[:3]
        buyers.append({
            "buyer": row["buyer"],
            "country": row["country"] or "",
            "shipments": row["shipments"],
            "value_usd": round(row["value"] or 0, 2),
            "quantity": round(row["quantity"] or 0, 2),
            "quantity_unit": row["unit"] or "",
            "first_date": row["first_date"] or "",
            "last_date": row["last_date"] or "",
            "suppliers_count": row["suppliers_count"] or 0,
            "top_suppliers": suppliers_list,
            "products": products_list,
            "email": row["email"] or "",
            "phone": row["phone"] or "",
            "website": row["website"] or "",
            "address": row["address"] or "",
            "recent_count": row["recent_count"] or 0,
            "recent_value": round(row["recent_value"] or 0, 2),
            "previous_value": round(row["previous_value"] or 0, 2),
            "score": score,
            "reasons": reasons,
        })
    buyers.sort(key=lambda b: (-b["score"], -b["value_usd"], -b["shipments"], b["buyer"].lower()))

    recent_value = float((recent_summary or {})["recent_value"] or 0) if recent_summary else 0.0
    previous_value = float((recent_summary or {})["previous_value"] or 0) if recent_summary else 0.0
    growth = None
    if previous_value > 0:
        growth = round((recent_value - previous_value) / previous_value * 100.0, 1)
    elif recent_value > 0:
        growth = None

    return {
        "dataset": {
            "id": dataset["id"], "name": dataset["name"], "filename": dataset["filename"],
            "uploaded_at": dataset["uploaded_at"], "date_min": dataset["date_min"], "date_max": dataset["date_max"],
        },
        "filters": {"hs": hs, "country": country, "q": q},
        "summary": {
            "rows": summary_row["rows"],
            "buyers": summary_row["buyers"],
            "suppliers": summary_row["suppliers"],
            "value_usd": round(summary_row["value"] or 0, 2),
            "quantity": round(summary_row["quantity"] or 0, 2),
            "date_min": date_min,
            "date_max": date_max,
            "avg_value": round(summary_row["avg_value"] or 0, 2),
            "recent_value_usd": round(recent_value, 2),
            "previous_value_usd": round(previous_value, 2),
            "growth_pct": growth,
        },
        "monthly": monthly,
        "yearly": yearly,
        "top_buyers": buyers[:limit],
        "top_products": top_products,
        "top_countries": top_countries,
        "top_suppliers": top_suppliers,
        "hs_options": hs_options,
        "country_options": country_options,
        "notes": [
            "Buyer score is a guide from this file only: shipments, recency, supplier count, value and recent growth.",
            "Growth compares the last 12 months with the 12 months before, using the latest shipment date in the data.",
            "A company can be a buyer, a trader or a forwarder. Verify product fit and contact before outreach.",
        ],
    }


# ---------------------------------------------------------------------------
# CSV export and compact AI summary
# ---------------------------------------------------------------------------


def buyers_csv(dataset_id: str, hs: str = "", country: str = "", q: str = "") -> str:
    analysis = analyze_dataset(dataset_id, hs=hs, country=country, q=q, limit=500)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "buyer", "country", "score", "shipments", "value_usd", "quantity", "quantity_unit",
        "first_date", "last_date", "suppliers_count", "top_suppliers", "top_products",
        "email", "phone", "website", "address", "reasons",
    ])
    for buyer in analysis["top_buyers"]:
        writer.writerow([
            buyer["buyer"], buyer["country"], buyer["score"], buyer["shipments"], buyer["value_usd"],
            buyer["quantity"], buyer["quantity_unit"], buyer["first_date"], buyer["last_date"],
            buyer["suppliers_count"],
            "; ".join(f"{s['supplier']} ({s['shipments']})" for s in buyer["top_suppliers"]),
            "; ".join(f"{p['product'] or p['hs6']} ({p['shipments']})" for p in buyer["products"]),
            buyer["email"], buyer["phone"], buyer["website"], buyer["address"],
            "; ".join(buyer["reasons"]),
        ])
    return output.getvalue()


def ai_summary(dataset_id: str, hs: str = "", country: str = "", q: str = "") -> dict:
    """Build a compact, anonymous-safe summary for the optional AI analyst."""
    analysis = analyze_dataset(dataset_id, hs=hs, country=country, q=q, limit=40)
    summary = analysis["summary"]
    monthly = analysis["monthly"][-24:]
    return {
        "dataset": analysis["dataset"],
        "filters": analysis["filters"],
        "summary": summary,
        "monthly_last_24": monthly,
        "top_products": analysis["top_products"][:10],
        "top_countries": analysis["top_countries"][:10],
        "top_suppliers": analysis["top_suppliers"][:10],
        "top_buyers": [
            {
                "buyer": b["buyer"],
                "country": b["country"],
                "score": b["score"],
                "shipments": b["shipments"],
                "value_usd": b["value_usd"],
                "first_date": b["first_date"],
                "last_date": b["last_date"],
                "suppliers_count": b["suppliers_count"],
                "recent_count": b["recent_count"],
                "top_suppliers": [s["supplier"] for s in b["top_suppliers"][:3]],
                "top_products": [p["product"] or p["hs6"] for p in b["products"][:3]],
                "email": b["email"],
                "website": b["website"],
                "reasons": b["reasons"],
            }
            for b in analysis["top_buyers"][:40]
        ],
        "notes": analysis["notes"],
    }
