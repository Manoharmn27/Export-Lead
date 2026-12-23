"""Build one Excel workbook (.xlsx) with all findings, buyer lists and sources.

Inputs are the CSV/MD files already made by `python -m agent.run buyers` and
`python -m agent.run opportunities`. Output: reports/India_Export_Opportunities_Pack.xlsx
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "India_Export_Opportunities_Pack.xlsx"

HEADER_FILL = "1F4E78"
THIN_COLOR = "D9D9D9"


def _read_csv(name: str) -> list[dict]:
    path = REPORTS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _musd(value) -> str:
    try:
        return f"{float(value) / 1e6:,.1f}"
    except (TypeError, ValueError):
        return "-"


def _pct(value) -> str:
    return "-" if value in ("", None) else f"{value}%"


OPPORTUNITY_COLS = [
    ("#", "rank", "int", 6),
    ("HS", "hs_code", "text", 8),
    ("Product", "product", "text", 34),
    ("Category", "category", "text", 18),
    ("Importing country", "country", "text", 24),
    ("Data year", "latest_year", "int", 10),
    ("Market ($M)", "market_imports_usd", "usd_m", 13),
    ("From India ($M)", "imports_from_india_usd", "usd_m", 14),
    ("Gap, other suppliers ($M)", "imports_from_others_usd", "usd_m", 17),
    ("India share (%)", "india_share_pct", "pct", 13),
    ("Import growth (%/yr)", "import_cagr_pct", "pct", 17),
    ("Score ($M)", "priority_score", "usd_m", 12),
]


def _write_table(wb, title: str, specs: list[tuple], rows: list[dict], summary_mode: bool = False):
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    ws = wb.create_sheet(title)
    headers = [s[0] for s in specs]
    ws.append(headers)

    header_fill = PatternFill("solid", fgColor=HEADER_FILL)
    thin = Side(style="thin", color=THIN_COLOR)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    number_formats = {"usd_m": "#,##0.0", "pct": "0.0", "int": "0"}

    for col, (header, _key, _kind, width) in enumerate(specs, 1):
        cell = ws.cell(row=1, column=col)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = border
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[1].height = 30

    for row_index, row in enumerate(rows, 2):
        for col, (_header, key, kind, width) in enumerate(specs, 1):
            raw = row.get(key, "")
            cell = ws.cell(row=row_index, column=col)
            if kind in ("usd_m", "pct", "int"):
                if raw in ("", None):
                    cell.value = None
                else:
                    try:
                        number = float(raw)
                        cell.value = number / 1e6 if kind == "usd_m" else (int(number) if kind == "int" else number)
                        cell.number_format = number_formats[kind]
                    except (TypeError, ValueError):
                        cell.value = str(raw)
            elif kind == "url":
                cell.value = str(raw)
                if str(raw).startswith("http"):
                    cell.hyperlink = str(raw)
                    cell.font = Font(color="0563C1", underline="single")
            else:
                cell.value = "" if raw is None else str(raw)
            cell.border = border
            is_long = (kind == "text" and width >= 30) or (kind == "url")
            cell.alignment = Alignment(wrap_text=is_long, vertical="top")

    if rows:
        last_col = ws.cell(row=1, column=len(specs)).column_letter
        ws.auto_filter.ref = f"A1:{last_col}{len(rows) + 1}"
    ws.freeze_panes = "A2"
    return ws


def build_pack() -> Path:
    from openpyxl import Workbook

    opportunities = _read_csv("opportunities.csv")
    product_summary = _read_csv("product_summary.csv")
    us_importers = _read_csv("us_importers.csv")
    us_pairs = _read_csv("us_buyer_supplier_pairs.csv")
    leads = _read_csv("spices_board_leads.csv")
    sources_path = REPORTS / "buyer_sources.md"
    source_lines = sources_path.read_text(encoding="utf-8").splitlines() if sources_path.exists() else []

    targets = [r for r in opportunities if r.get("target_market") == "yes"]
    spice_targets = [r for r in targets if r.get("category") == "Spices"]
    other_targets = [r for r in targets if r.get("category") != "Spices"]

    today = date.today().isoformat()
    summary_rows: list[dict] = []
    summary_rows.append({"section": "What this is", "detail":
        f"India export opportunity and buyer pack. Generated {today} from UN Comtrade (official trade data, "
        f"2023-2025, latest year per country) and public buyer sources."})
    summary_rows.append({"section": "How to read 'gap'", "detail":
        "Gap = a country's imports from all countries minus its imports from India. It is money the country "
        "currently spends on suppliers other than India. Big gap + low India share = room to try."})
    summary_rows.append({"section": "Scale", "detail":
        f"{len(opportunities):,} product-country rows checked across {len(product_summary)} products. "
        f"{len(targets):,} rows are flagged as target markets (recent data, market at least $2M, India share 25% or less). "
        f"{len(spice_targets):,} of the targets are spices."})

    for n, r in enumerate(spice_targets[:12], 1):
        summary_rows.append({"section": f"Spice target #{n}", "detail":
            f"{r['product']} -> {r['country']} ({r['latest_year']}): market ${_musd(r['market_imports_usd'])}M, "
            f"gap ${_musd(r['imports_from_others_usd'])}M, India share {r['india_share_pct']}%, "
            f"import growth {_pct(r['import_cagr_pct'])} per year."})

    for n, r in enumerate(other_targets[:10], 1):
        summary_rows.append({"section": f"Other target #{n}", "detail":
            f"{r['product']} -> {r['country']} ({r['latest_year']}): market ${_musd(r['market_imports_usd'])}M, "
            f"gap ${_musd(r['imports_from_others_usd'])}M, India share {r['india_share_pct']}%, "
            f"import growth {_pct(r['import_cagr_pct'])} per year."})

    us_products = len({r.get("hs_code") for r in us_importers})
    lead_companies = len({r.get("company", "").lower() for r in leads if r.get("company")})
    summary_rows.append({"section": "Buyers: USA", "detail":
        f"{len(us_importers)} importer rows for {us_products} products, plus {len(us_pairs)} supplier-to-buyer "
        f"shipment links. See sheets 'US importers' and 'US buyer links'."})
    summary_rows.append({"section": "Buyers: Malaysia", "detail":
        f"{lead_companies} spice importers with {len(leads)} email addresses from the official Spices Board "
        f"brochure. See sheet 'Malaysia buyers'."})
    summary_rows.append({"section": "Buyers: UAE and China", "detail":
        "The official Spices Board brochures for UAE and China are scanned images. The agent could not read them. "
        "Open the links in the 'Buyer sources' sheet, or OCR them."})

    limits = [
        "Gap size does not prove that buyers will switch to India. Check tariffs, quality rules, prices and export policy first.",
        "Low India share can be caused by policy. Example: India restricted non-basmati rice exports. Vanilla and saffron show almost no Indian supply because India is not a major producer.",
        "ImportDoor assigns HS codes to cargo descriptions automatically, so a few names in a buyer list can be unrelated. Check each company before contact.",
        "Verify every email and phone before outreach. Follow anti-spam laws (CAN-SPAM in the US, GDPR in the EU).",
        "Data source limits: UN Comtrade public preview API (country-reported imports; reporting gaps and re-exports exist).",
    ]
    for n, line in enumerate(limits, 1):
        summary_rows.append({"section": f"Limit {n}", "detail": line})

    summary_rows.append({"section": "Files", "detail":
        "The reports folder also has report.html (browser view), REPORT.md, opportunities.csv, product_summary.csv, "
        "us_importers.csv, us_buyer_supplier_pairs.csv, spices_board_leads.csv and buyer_sources.md."})

    wb = Workbook()
    wb.remove(wb.active)

    # Summary sheet with wrapped text and row heights.
    summary_specs = [("Section", "section", "text", 22), ("Detail", "detail", "text", 135)]
    ws = _write_table(wb, "Summary", summary_specs, summary_rows)
    for row_index, row in enumerate(summary_rows, 2):
        detail_len = len(row["detail"])
        lines_needed = max(1, -(-detail_len // 125))
        ws.row_dimensions[row_index].height = 15 * lines_needed + 3

    _write_table(wb, "Spice gaps", OPPORTUNITY_COLS, spice_targets)
    _write_table(wb, "All target gaps", OPPORTUNITY_COLS, targets)
    _write_table(wb, "All pairs", OPPORTUNITY_COLS, opportunities)

    summary_cols = [
        ("#", "rank", "int", 6),
        ("HS", "hs_code", "text", 8),
        ("Product", "product", "text", 34),
        ("Category", "category", "text", 18),
        ("World imports ($M)", "world_market_usd", "usd_m", 15),
        ("India supply ($M)", "india_supply_usd", "usd_m", 15),
        ("India share (%)", "india_global_share_pct", "pct", 13),
        ("Total gap ($M)", "gap_usd", "usd_m", 13),
        ("Target gap ($M)", "target_gap_usd", "usd_m", 14),
        ("Target markets", "target_markets", "int", 12),
        ("Top 3 target markets", "top_targets", "text", 80),
    ]
    _write_table(wb, "Product summary", summary_cols, product_summary)

    importer_cols = [
        ("HS", "hs_code", "text", 8),
        ("Product", "product", "text", 30),
        ("Importer", "importer", "text", 40),
        ("Rank", "rank", "int", 7),
        ("Shipments seen", "shipments_seen", "int", 12),
        ("Suppliers seen", "suppliers_seen", "text", 45),
        ("US shipment records", "us_shipment_records", "int", 14),
        ("US importers total", "us_importers_total", "int", 14),
        ("Period", "period", "text", 24),
        ("HS description", "hs_description", "text", 40),
        ("Source", "source_url", "url", 46),
    ]
    _write_table(wb, "US importers", importer_cols, us_importers)

    pair_cols = [
        ("HS", "hs_code", "text", 8),
        ("Product", "product", "text", 30),
        ("Supplier (exporter)", "supplier", "text", 42),
        ("Buyer (US importer)", "importer", "text", 42),
        ("Shipments", "shipments", "int", 10),
        ("Source", "source_url", "url", 46),
    ]
    _write_table(wb, "US buyer links", pair_cols, us_pairs)

    lead_cols = [
        ("Country", "country", "text", 12),
        ("Company", "company", "text", 40),
        ("Email", "email", "text", 32),
        ("Phone", "phone", "text", 24),
        ("Source PDF", "source_pdf", "text", 30),
        ("Source URL", "source_url", "url", 46),
    ]
    _write_table(wb, "Malaysia buyers", lead_cols, leads)

    _write_table(wb, "Buyer sources", [("Text (from buyer_sources.md)", "line", "text", 150)],
                 [{"line": line} for line in source_lines])

    REPORTS.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    return OUT


def run_pack() -> Path:
    try:
        import openpyxl  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("openpyxl is needed to build the Excel pack. Run: pip install openpyxl") from exc
    path = build_pack()
    print(f"Wrote {path.relative_to(ROOT)}")
    return path
