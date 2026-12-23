"""Buyer (importer) finder.

Two public sources:

1. ImportDoor (importdoor.com/products/<HS6>) - public product pages that name the
   largest U.S. importers of an HS6 product and the supplier -> importer links.
   One page per product, cached in data/cache/importdoor/.
   Output: reports/us_importers.csv and reports/us_buyer_supplier_pairs.csv

2. Spices Board of India "Buyer Seller Meet" brochures - official government PDFs
   that list foreign spice importers with contacts. Text-based brochures are parsed;
   scanned brochures are listed for manual reading.
   Output: reports/spices_board_leads.csv and reports/buyer_sources.md
"""

from __future__ import annotations

import csv
import html
import re
import urllib.parse
from pathlib import Path

from .comtrade import http_get_bytes, http_get_text
from .products import PRODUCTS

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
IMPORTDOOR_DIR = ROOT / "data" / "cache" / "importdoor"
SPICESBOARD_DIR = ROOT / "data" / "cache" / "spicesboard"

IMPORTDOOR_URL = "https://importdoor.com/products/{hs}"
BSM_PAGE = "https://indianspices.com/trade/bsm"

# Known official Spices Board brochures that have named importer lists.
# They are added to the links found on the BSM page (the page changes over time).
EXTRA_BSM_PDFS = [
    "https://www.indianspices.com/sites/default/files/BSM-UAE.pdf",
    "https://www.indianspices.com/sites/default/files/BSM%20MALAYSIA-BROCHURE.pdf",
    "https://www.indianspices.com/sites/default/files/BSM%20CHINA%202024.pdf",
    "https://www.indianspices.com/sites/default/files/BSM%20CHINA-NEW.pdf",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-/()]{7,}\d)")

COUNTRY_HINTS = {
    "malaysia": "Malaysia", "uae": "United Arab Emirates", "united arab": "United Arab Emirates",
    "china": "China", "chinese": "China", "usa": "United States", "u.s.a": "United States",
    "united states": "United States", "uk": "United Kingdom", "united kingdom": "United Kingdom",
    "vietnam": "Vietnam", "singapore": "Singapore", "japan": "Japan", "korea": "South Korea",
    "australia": "Australia", "canada": "Canada", "germany": "Germany", "saudi": "Saudi Arabia",
    "oman": "Oman", "qatar": "Qatar", "kuwait": "Kuwait", "bahrain": "Bahrain", "egypt": "Egypt",
    "bangladesh": "Bangladesh", "sri lanka": "Sri Lanka", "nepal": "Nepal",
    "south africa": "South Africa", "brazil": "Brazil", "mexico": "Mexico", "turkey": "Turkey",
    "russia": "Russia", "netherlands": "Netherlands", "spain": "Spain", "italy": "Italy",
    "france": "France", "europe": "Europe", "mumbai": "India (domestic BSM)", "guna": "India (domestic BSM)",
    "nizamabad": "India (domestic BSM)", "madikeri": "India (domestic BSM)",
}


def _clean(text: str) -> str:
    return " ".join((text or "").replace("\xa0", " ").split())


def _strip_html(raw: str) -> list[str]:
    raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    raw = re.sub(r"<[^>]+>", "\n", raw)
    lines = [_clean(html.unescape(line)) for line in raw.split("\n")]
    return [line for line in lines if line]


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


# ---------------------------------------------------------------------------
# Source 1: ImportDoor - named U.S. importers per HS6 product
# ---------------------------------------------------------------------------

def parse_importdoor(hs: str, raw_html: str, url: str) -> dict:
    lines = _strip_html(raw_html)
    blob = " ".join(lines)
    result = {
        "hs_code": hs, "url": url, "product": "", "shipment_records": "",
        "importer_count": "", "supplier_count": "", "period": "",
        "importers": {},   # name -> {shipments: int|None, suppliers: set}
        "pairs": [],       # (supplier, importer, shipments)
    }

    m = re.search(r"HS Code \d{6}:\s*(.+?)(?:\s+US Duty|$)", blob)
    if m:
        result["product"] = m.group(1).strip(" -:;,.")

    m = re.search(r"has ([\d,]+) U\.S\. import bill-of-lading shipment records between (.+?)\.", blob)
    if m:
        result["shipment_records"] = m.group(1)
        result["period"] = m.group(2)

    m = re.search(r"([\d,]+) companies have imported goods under HS \d{6} into the U\.S\., buying from ([\d,]+) suppliers\.", blob)
    if m:
        result["importer_count"] = m.group(1)
        result["supplier_count"] = m.group(2)

    m = re.search(
        r"The largest U\.S\. importer of .+? is (.+?), with ([\d,]+) shipments, followed by (.+?)\. The leading supplier",
        blob,
    )
    if m:
        names = [m.group(1).strip()] + [n.strip() for n in re.split(r"\s+and\s+|,\s+", m.group(3)) if n.strip()]
        for index, name in enumerate(names):
            entry = result["importers"].setdefault(name, {"shipments": None, "suppliers": set()})
            if index == 0:
                entry["shipments"] = int(m.group(2).replace(",", ""))

    for line in lines:
        m = re.match(r"^(.+?)\s+\u2192\s+(.+?):\s+([\d,]+) shipments$", line)
        if not m:
            continue
        supplier, importer, shipments = m.group(1).strip(), m.group(2).strip(), int(m.group(3).replace(",", ""))
        result["pairs"].append((supplier, importer, shipments))
        entry = result["importers"].setdefault(importer, {"shipments": None, "suppliers": set()})
        entry["suppliers"].add(supplier)
        if entry["shipments"] is None or shipments > entry["shipments"]:
            entry["shipments"] = shipments

    return result


def run_us_importers(refresh: bool = False, log=print) -> tuple[list[dict], list[dict]]:
    IMPORTDOOR_DIR.mkdir(parents=True, exist_ok=True)
    importer_rows: list[dict] = []
    pair_rows: list[dict] = []

    for index, product in enumerate(PRODUCTS, 1):
        hs = product["hs"]
        url = IMPORTDOOR_URL.format(hs=hs)
        cache = IMPORTDOOR_DIR / f"{hs}.html"
        try:
            if cache.exists() and not refresh:
                raw = cache.read_text(encoding="utf-8")
            else:
                raw = http_get_text(url)
                cache.write_text(raw, encoding="utf-8")
        except Exception as exc:
            log(f"[importdoor {index}/{len(PRODUCTS)}] {hs}: failed ({exc})")
            continue

        try:
            parsed = parse_importdoor(hs, raw, url)
        except Exception as exc:
            log(f"[importdoor {index}/{len(PRODUCTS)}] {hs}: parse failed ({exc})")
            continue

        product_name = product["name"] or parsed["product"]
        importers = parsed["importers"]
        ranked = sorted(
            importers.items(),
            key=lambda kv: (kv[1]["shipments"] is not None, kv[1]["shipments"] or 0),
            reverse=True,
        )
        for rank, (name, info) in enumerate(ranked, 1):
            importer_rows.append({
                "hs_code": hs, "product": product_name, "hs_description": parsed["product"],
                "rank": rank, "importer": name,
                "shipments_seen": "" if info["shipments"] is None else info["shipments"],
                "suppliers_seen": "; ".join(sorted(info["suppliers"])),
                "us_shipment_records": parsed["shipment_records"],
                "us_importers_total": parsed["importer_count"],
                "period": parsed["period"], "source_url": url,
            })
        for supplier, importer, shipments in parsed["pairs"]:
            pair_rows.append({
                "hs_code": hs, "product": product_name, "supplier": supplier,
                "importer": importer, "shipments": shipments, "source_url": url,
            })
        log(f"[importdoor {index}/{len(PRODUCTS)}] {hs} {product['name']}: "
            f"{len(importers)} importers, {len(parsed['pairs'])} pairs")

    pair_rows.sort(key=lambda r: (r["hs_code"], -r["shipments"]))
    importer_rows.sort(key=lambda r: (r["hs_code"], r["rank"]))
    _write_csv(REPORTS / "us_importers.csv", [
        "hs_code", "product", "hs_description", "rank", "importer", "shipments_seen",
        "suppliers_seen", "us_shipment_records", "us_importers_total", "period", "source_url",
    ], importer_rows)
    _write_csv(REPORTS / "us_buyer_supplier_pairs.csv", [
        "hs_code", "product", "supplier", "importer", "shipments", "source_url",
    ], pair_rows)
    return importer_rows, pair_rows


# ---------------------------------------------------------------------------
# Source 2: Spices Board of India - Buyer Seller Meet brochures
# ---------------------------------------------------------------------------

def _country_from(text: str) -> str:
    low = text.lower()
    best = ("", -1)
    for hint, country in COUNTRY_HINTS.items():
        pos = low.find(hint)
        if pos > best[1]:
            best = (country, pos)
    return best[0] or "Unknown"


def _extract_company(window_lines: list[str]) -> str:
    joined = " ".join(window_lines)
    patterns = [
        r"M/s\.?\s*([A-Z][^@]{2,90}?(?:Sdn\.?\s*Bhd|Bhd|Ltd\.?|Limited|LLC|Inc\.?|Pvt\.?|GmbH|Co\.))",
        r"([A-Z][A-Za-z0-9&.,'()\- ]{2,80}?(?:Sdn\.?\s*Bhd|Bhd|Ltd\.?|Limited|LLC|Inc\.?|Pvt\.?|GmbH|Holdings|Trading|Enterprises?|Impex))",
    ]
    for pattern in patterns:
        found = re.findall(pattern, joined)
        if found:
            name = _clean(found[-1]).strip(" ,;:-")
            # Drop a stray previous-entry fragment such as "Spices 6 Mr. ..."
            name = re.sub(r"^.*?\b\d{1,2}\s+(?=(?:Mr|Ms|Mrs|Dr|M/s)\b)", "", name).strip()
            if name.lower() in {"private limited", "limited", "pvt ltd", "pvt. ltd.", "ltd", "llc", "inc"}:
                for line in reversed(window_lines):
                    if line.lower().startswith(("m/s", "messrs")):
                        return _clean(re.sub(r"^(?:M/s\.?|Messrs\.?)\s*", "", line, flags=re.I)).strip(" ,;:-")
            return name
    for line in reversed(window_lines):
        low = line.lower()
        if low.startswith(("m/s", "messrs")):
            return _clean(re.sub(r"^(?:M/s\.?|Messrs\.?)\s*", "", line, flags=re.I)).strip(" ,;:-")
    return ""


def parse_spices_board_text(text: str, pdf_name: str, pdf_url: str) -> list[dict]:
    """Best-effort extraction of email/company/phone leads from an importer list."""
    match = re.search(r"List of .{0,40}?Importers", text, re.I)
    if not match:
        return []  # not a foreign-importer list (for example an Indian exporter list)
    # The importer list ends where the next list (usually Indian exporters) starts.
    rest = text[match.end():]
    boundary = re.search(r"(?im)^\s*(?:list of\s+)?[A-Za-z &/()-]{0,40}?\bexporters\b", rest)
    end = match.end() + boundary.start() if boundary else len(text)
    section = text[match.start():end]
    header = match.group(0)
    country = _country_from(header + " " + pdf_name)

    seen = set()
    leads = []
    for email_match in EMAIL_RE.finditer(section):
        email = email_match.group(0).strip(".,;:")
        before = section[max(0, email_match.start() - 900):email_match.start()]
        lines = [ln.strip() for ln in before.split("\n") if ln.strip()]
        window = lines[-14:]
        company = _extract_company(window)
        if len(company) > 110:
            company = company[:110].rstrip()
        if not company:
            continue
        tail = " ".join(window[-5:])
        phones = PHONE_RE.findall(tail)
        phone = phones[-1].strip() if phones else ""
        key = (company.lower(), email.lower())
        if key in seen:
            continue
        seen.add(key)
        leads.append({
            "country": country, "company": company, "email": email, "phone": phone,
            "source_pdf": pdf_name, "source_url": pdf_url,
        })
    return leads


def _bsm_pdf_links(refresh: bool = False, log=print) -> list[str]:
    links: list[str] = []
    try:
        page = http_get_text(BSM_PAGE)
        for href in re.findall(r'href="([^"]+)"', page):
            low = href.lower()
            if ".pdf" in low and ("bsm" in low or "brochure" in low or "buyer" in low):
                if href.startswith("http"):
                    url = href
                else:
                    url = urllib.parse.urljoin(BSM_PAGE, href)
                parts = urllib.parse.urlsplit(url)
                url = urllib.parse.urlunsplit((
                    parts.scheme, parts.netloc, urllib.parse.quote(urllib.parse.unquote(parts.path)), parts.query, ""
                ))
                if url not in links:
                    links.append(url)
    except Exception as exc:
        log(f"Spices Board BSM page failed ({exc}); using known brochure list.")

    for url in EXTRA_BSM_PDFS:
        if url not in links:
            links.append(url)
    return links


def _pdf_text(pdf_path: Path, text_path: Path) -> str:
    if text_path.exists():
        return text_path.read_text(encoding="utf-8", errors="ignore")
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is needed to read Spices Board PDFs. Run: pip install pypdf") from exc
    reader = PdfReader(str(pdf_path))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    text_path.write_text(text, encoding="utf-8")
    return text


def run_spices_board(refresh: bool = False, log=print) -> list[dict]:
    SPICESBOARD_DIR.mkdir(parents=True, exist_ok=True)
    links = _bsm_pdf_links(refresh=refresh, log=log)
    all_leads: list[dict] = []
    source_rows: list[dict] = []

    for index, url in enumerate(links, 1):
        name = urllib.parse.unquote(Path(urllib.parse.urlsplit(url).path).name)
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
        pdf_path = SPICESBOARD_DIR / safe
        text_path = SPICESBOARD_DIR / (safe + ".txt")

        try:
            if not pdf_path.exists() or refresh:
                pdf_path.write_bytes(http_get_bytes(url))
            text = _pdf_text(pdf_path, text_path)
        except Exception as exc:
            log(f"[spicesboard {index}/{len(links)}] {name}: skipped ({exc})")
            source_rows.append({"pdf": name, "url": url, "status": f"error: {exc}", "leads": 0})
            continue

        if len(text.strip()) < 300:
            log(f"[spicesboard {index}/{len(links)}] {name}: scanned PDF (no text layer) - open manually")
            source_rows.append({"pdf": name, "url": url, "status": "scanned PDF - needs manual reading", "leads": 0})
            continue

        leads = parse_spices_board_text(text, name, url)
        all_leads.extend(leads)
        log(f"[spicesboard {index}/{len(links)}] {name}: {len(leads)} leads")
        source_rows.append({"pdf": name, "url": url, "status": "parsed" if leads else "text found, no importer list matched", "leads": len(leads)})

    all_leads.sort(key=lambda r: (r["country"], r["company"].lower()))
    _write_csv(REPORTS / "spices_board_leads.csv",
               ["country", "company", "email", "phone", "source_pdf", "source_url"], all_leads)
    _write_buyer_sources(source_rows, len(all_leads))
    return all_leads


def _write_buyer_sources(source_rows: list[dict], lead_count: int) -> None:
    lines = [
        "# Where to find buyers (importers and brokers)",
        "",
        "Use these together: the CSVs give you named companies, and the directories below give you contacts, shipment history and more names.",
        "",
        "## 1. Official Spices Board of India buyer lists (free)",
        "",
        f"Leads extracted by the agent: **{lead_count}** (see `reports/spices_board_leads.csv`). "
        "These come from public Spices Board 'Buyer Seller Meet' brochures. Always verify an email/phone before you write to a buyer.",
        "",
        "| Brochure | Status | Leads | Link |",
        "|---|---|---|---|",
    ]
    for row in source_rows:
        lines.append(f"| {row['pdf']} | {row['status']} | {row['leads']} | [open]({row['url']}) |")
    lines += [
        "",
        "Scanned brochures (UAE, China) contain importer names and contacts as images. Open them in a PDF viewer and read the importer list pages, or run OCR on them.",
        "More Spices Board trade meets and market reports: https://indianspices.com/trade/bsm",
        "",
        "## 2. Named U.S. importers by product (free summaries)",
        "",
        "- ImportDoor: product pages list top U.S. importers and supplier links for each HS6 code. The agent saved these in `reports/us_importers.csv` and `reports/us_buyer_supplier_pairs.csv`.",
        "  Example: https://importdoor.com/products/090422",
        "  Note: ImportDoor assigns HS codes to customs cargo descriptions automatically. A few names in a list can belong to another product (for example unrelated firms under HS 091091). Check that an importer fits your product before you contact it.",
        "- ImportYeti (free): search U.S. importers and suppliers from customs bills of lading. https://www.importyeti.com",
        "- ImportInfo (free search, paid details): https://www.importinfo.com",
        "",
        "## 3. Commercial trade-data tools (paid; good for contacts and volumes)",
        "",
        "- Volza - buyers, suppliers and shipment counts by product and country. https://www.volza.com",
        "- TradeAtlas - importer/exporter search with API. https://www.tradeatlas.com",
        "- Descartes Datamyne - U.S. and other customs bill-of-lading data. https://www.datamyne.com",
        "- ImportGenius - U.S. and global customs data. https://www.importgenius.com",
        "",
        "## 4. Directories and events where buyers look for suppliers",
        "",
        "- Spice exporters/importers directory: https://spiceexportersdirectory.com",
        "- Gulfood (Dubai, food trade show, huge spice buyer base): https://www.gulfood.com",
        "- SIAL (Paris) and Anuga (Cologne) - EU food buyers: https://www.sialparis.com , https://www.anuga.com",
        "- American Spice Trade Association (U.S. spice importers/processors): https://www.astaspice.org",
        "- European Spice Association: https://www.esa-spices.org",
        "- Indian embassy commercial wings and Spices Board overseas offices can introduce verified buyers.",
        "",
        "## 5. How to use this list",
        "",
        "1. Pick a product-country pair from `reports/opportunities.csv` where the gap is large and India's share is low.",
        "2. Open the matching rows in `reports/us_importers.csv` / `reports/spices_board_leads.csv`.",
        "3. Find the buying or procurement contact on the company website or LinkedIn.",
        "4. Send a short offer: product, grade, packing, price basis (FOB/CIF), MOQ and sample availability.",
        "5. Track replies in a simple sheet. A lead is only a lead until the buyer answers.",
        "",
    ]
    (REPORTS / "buyer_sources.md").write_text("\n".join(lines), encoding="utf-8")


def run_buyers(refresh: bool = False, log=print) -> None:
    importer_rows, pair_rows = run_us_importers(refresh=refresh, log=log)
    leads = run_spices_board(refresh=refresh, log=log)
    print(f"Wrote reports/us_importers.csv ({len(importer_rows)} rows), "
          f"reports/us_buyer_supplier_pairs.csv ({len(pair_rows)} rows), "
          f"reports/spices_board_leads.csv ({len(leads)} rows), reports/buyer_sources.md")
