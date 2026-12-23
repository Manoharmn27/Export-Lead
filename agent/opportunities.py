"""Rank product-country export opportunities from UN Comtrade import data.

A "gap market" is a country that imports a product in large and growing value,
but buys little of it from India. Demand exists; India's share is low.

Outputs (in reports/):
  opportunities.csv      every product-country pair, ranked
  product_summary.csv    one row per product
  REPORT.md              short readable summary
  report.html            same summary as a table page you can open in a browser
"""

from __future__ import annotations

import csv
import html
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from .comtrade import get_reporters, imports_from
from .products import INDIA, PRODUCTS, WORLD, YEARS

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"

MIN_MARKET_USD = 2_000_000          # ignore tiny markets when flagging targets
TARGET_MAX_INDIA_SHARE = 0.25       # target market = India supplies 25% or less
LOW_SHARE = 0.10                    # "very low India share" flag

OPPORTUNITY_FIELDS = [
    "rank", "hs_code", "product", "category", "country_code", "country",
    "latest_year", "market_imports_usd", "imports_from_india_usd",
    "imports_from_others_usd", "india_share_pct", "import_cagr_pct",
    "priority_score", "target_market", "india_share_very_low", "data_is_recent",
]
SUMMARY_FIELDS = [
    "rank", "hs_code", "product", "category", "world_market_usd",
    "india_supply_usd", "india_global_share_pct", "gap_usd",
    "target_gap_usd", "target_markets", "top_targets",
]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _fmt_musd(value: float) -> str:
    return f"{value / 1e6:,.1f}"


def _fetch_all(products, years, refresh, log, workers: int = 2) -> dict[tuple[str, int, int], dict]:
    """Fetch all needed Comtrade tables, a few requests in flight at a time."""
    tasks = [(p["hs"], y, partner) for p in products for y in years for partner in (WORLD, INDIA)]
    data: dict[tuple[str, int, int], dict] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(imports_from, hs, year, partner, refresh): (hs, year, partner)
            for hs, year, partner in tasks
        }
        for done, future in enumerate(as_completed(futures), 1):
            key = futures[future]
            try:
                data[key] = future.result()
            except Exception as exc:
                raise RuntimeError(f"Comtrade fetch failed for {key}: {exc}") from exc
            if done % 12 == 0 or done == len(tasks):
                log(f"  fetched {done}/{len(tasks)} Comtrade tables")
    return data


def build_rows(refresh: bool = False, products=None, years=None, log=print, workers: int = 2) -> list[dict]:
    """Fetch trade data and return one opportunity row per product-country pair."""
    products = products or PRODUCTS
    years = years or YEARS
    reporters = get_reporters(refresh=refresh)
    names = {int(code): info["name"] for code, info in reporters.items()}
    rows: list[dict] = []
    data = _fetch_all(products, years, refresh, log, workers=workers)

    for index, product in enumerate(products, 1):
        hs = product["hs"]
        world = {y: data[(hs, y, WORLD)] for y in years}
        india = {y: data[(hs, y, INDIA)] for y in years}
        log(f"[{index}/{len(products)}] {hs} {product['name']}: "
            f"{sum(len(v) for v in world.values())} world rows, "
            f"{sum(len(v) for v in india.values())} India rows")

        codes = set()
        for year in years:
            codes.update(int(c) for c in world[year])
            codes.update(int(c) for c in india[year])
        codes.discard(INDIA)

        for code in sorted(codes):
            if code not in names:
                continue  # skip groups and non-country codes
            w = {y: float(world[y].get(str(code)) or 0.0) for y in years}
            i = {y: float(india[y].get(str(code)) or 0.0) for y in years}
            available = [y for y in years if w[y] > 0]
            if not available:
                continue

            latest = max(available)
            market = w[latest]
            india_value = max(0.0, min(i[latest], market))
            share = india_value / market
            gap = market - india_value

            first = min(available)
            cagr = None
            if latest > first and w[first] > 0:
                cagr = (market / w[first]) ** (1.0 / (latest - first)) - 1.0

            # Old data (for example a country that last reported in 2023) is not a current target.
            fresh = latest >= max(years) - 1
            target = fresh and market >= MIN_MARKET_USD and share <= TARGET_MAX_INDIA_SHARE
            growth_factor = 1.0 if cagr is None else 1.0 + _clamp(cagr, -0.25, 0.60)
            score = gap * growth_factor * (1.0 - 0.5 * min(max(share, 0.0), 1.0))

            rows.append({
                "rank": 0,
                "hs_code": hs,
                "product": product["name"],
                "category": product["category"],
                "country_code": code,
                "country": names[code],
                "latest_year": latest,
                "market_imports_usd": market,
                "imports_from_india_usd": india_value,
                "imports_from_others_usd": gap,
                "india_share_pct": share * 100.0,
                "import_cagr_pct": "" if cagr is None else round(cagr * 100.0, 1),
                "priority_score": score,
                "target_market": "yes" if target else "no",
                "india_share_very_low": "yes" if target and share <= LOW_SHARE else "no",
                "data_is_recent": "yes" if fresh else "no",
            })

    rows.sort(key=lambda r: r["priority_score"], reverse=True)
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
    return rows


def summarize_products(rows: list[dict], products=None) -> list[dict]:
    """Aggregate opportunity rows into one summary row per product."""
    products = products or PRODUCTS
    by_hs: dict[str, list[dict]] = {}
    for row in rows:
        by_hs.setdefault(row["hs_code"], []).append(row)

    summary = []
    for product in products:
        rs = by_hs.get(product["hs"])
        if not rs:
            continue
        market = sum(r["market_imports_usd"] for r in rs)
        india = sum(r["imports_from_india_usd"] for r in rs)
        gap = sum(r["imports_from_others_usd"] for r in rs)
        targets = [r for r in rs if r["target_market"] == "yes"]
        top = sorted(targets, key=lambda r: r["priority_score"], reverse=True)[:3]
        summary.append({
            "rank": 0,
            "hs_code": product["hs"],
            "product": product["name"],
            "category": product["category"],
            "world_market_usd": market,
            "india_supply_usd": india,
            "india_global_share_pct": (india / market * 100.0) if market else 0.0,
            "gap_usd": gap,
            "target_gap_usd": sum(r["imports_from_others_usd"] for r in targets),
            "target_markets": len(targets),
            "top_targets": "; ".join(
                f"{r['country']} (gap ${_fmt_musd(r['imports_from_others_usd'])}M, "
                f"India {r['india_share_pct']:.1f}%)" for r in top
            ),
        })

    summary.sort(key=lambda s: s["target_gap_usd"], reverse=True)
    for rank, row in enumerate(summary, 1):
        row["rank"] = rank
    return summary


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out = dict(row)
            for key in ("market_imports_usd", "imports_from_india_usd", "imports_from_others_usd",
                        "world_market_usd", "india_supply_usd", "gap_usd", "target_gap_usd", "priority_score"):
                if key in out and isinstance(out[key], float):
                    out[key] = round(out[key], 0)
            for key in ("india_share_pct", "import_cagr_pct", "india_global_share_pct"):
                if key in out and isinstance(out[key], float):
                    out[key] = round(out[key], 1)
            writer.writerow(out)


def _md_table(headers: list[str], body: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for cells in body:
        lines.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    return "\n".join(lines)


def write_reports(rows: list[dict], summary: list[dict], top_n: int = 30) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    _write_csv(REPORTS / "opportunities.csv", OPPORTUNITY_FIELDS, rows)
    _write_csv(REPORTS / "product_summary.csv", SUMMARY_FIELDS, summary)

    targets = [r for r in rows if r["target_market"] == "yes"][:top_n]
    today = date.today().isoformat()
    years_used = ", ".join(str(y) for y in YEARS)

    product_table = [[
        s["rank"], s["hs_code"], s["product"], s["category"],
        _fmt_musd(s["world_market_usd"]), f"{s['india_global_share_pct']:.1f}%",
        _fmt_musd(s["gap_usd"]), _fmt_musd(s["target_gap_usd"]),
        s["target_markets"], s["top_targets"],
    ] for s in summary]
    product_headers = ["#", "HS", "Product", "Category", "World imports $M",
                       "India share", "Gap $M", "Target gap $M", "Target markets", "Top 3 target markets"]

    pair_table = [[
        r["rank"], r["hs_code"], r["product"], r["country"], r["latest_year"],
        _fmt_musd(r["market_imports_usd"]), _fmt_musd(r["imports_from_india_usd"]),
        _fmt_musd(r["imports_from_others_usd"]), f"{r['india_share_pct']:.1f}%",
        "-" if r["import_cagr_pct"] == "" else f"{r['import_cagr_pct']:.1f}%",
        _fmt_musd(r["priority_score"]),
    ] for r in targets]
    pair_headers = ["#", "HS", "Product", "Importing country", "Data year", "Market $M",
                    "From India $M", "Gap (others) $M", "India share", "Import CAGR", "Score"]

    notes = [
        f"Generated {today} from UN Comtrade public preview API (imports reported by partner countries, HS6, annual, USD). Years compared: {years_used}; each row uses the latest year with data.",
        "Gap = imports from all countries minus imports from India. It is money currently spent on other suppliers, not money India lost.",
        "India share = imports from India divided by total imports, as reported by the importing country. Check a row before you act on it; reporting gaps and re-exports exist.",
        f"Target market = recent data (2024 or 2025), latest imports of at least ${MIN_MARKET_USD/1e6:.0f}M and India share of {TARGET_MAX_INDIA_SHARE*100:.0f}% or less. Rows with older data stay in the CSV but are not flagged.",
        "Score = Gap x (1 + import growth, clamped -25% to +60%) x (1 - 0.5 x India share). It is a ranking heuristic, not a forecast.",
        "Buyer names are in reports/us_importers.csv, reports/us_buyer_supplier_pairs.csv and reports/spices_board_leads.csv. See reports/buyer_sources.md for more places to find buyers.",
    ]

    md = [
        "# India export opportunity report",
        "",
        *[f"- {line}" for line in notes],
        "",
        "## Top products to target",
        "",
        _md_table(product_headers, product_table),
        "",
        f"## Top {len(targets)} product-country opportunities",
        "",
        _md_table(pair_headers, pair_table),
        "",
    ]
    (REPORTS / "REPORT.md").write_text("\n".join(md), encoding="utf-8")

    def html_table(headers, body):
        head = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
        rows_html = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in cells) + "</tr>"
            for cells in body
        )
        return f"<table><thead><tr>{head}</tr></thead><tbody>{rows_html}</tbody></table>"

    html_doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>India export opportunity report</title>
<style>
 body{{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;color:#1b1f23;line-height:1.45}}
 h1{{font-size:22px}} h2{{font-size:18px;margin-top:28px}}
 table{{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0 22px}}
 th,td{{border:1px solid #d7dde3;padding:6px 8px;text-align:left;vertical-align:top}}
 th{{background:#f2f5f8}} tr:nth-child(even) td{{background:#fafbfc}}
 .note{{font-size:13px;color:#444}} code{{background:#f2f5f8;padding:1px 4px;border-radius:3px}}
</style></head><body>
<h1>India export opportunity report</h1>
<p class="note">Generated {today}. Source: UN Comtrade public preview API. Open <code>reports/REPORT.md</code> or the CSV files for the same data.</p>
<ul class="note">{''.join(f'<li>{html.escape(n)}</li>' for n in notes)}</ul>
<h2>Top products to target</h2>
{html_table(product_headers, product_table)}
<h2>Top {len(targets)} product-country opportunities</h2>
{html_table(pair_headers, pair_table)}
</body></html>"""
    (REPORTS / "report.html").write_text(html_doc, encoding="utf-8")


def run_opportunities(refresh: bool = False, top_n: int = 30) -> tuple[list[dict], list[dict]]:
    rows = build_rows(refresh=refresh)
    summary = summarize_products(rows)
    write_reports(rows, summary, top_n=top_n)
    print(f"Wrote reports/opportunities.csv ({len(rows)} rows), reports/product_summary.csv "
          f"({len(summary)} products), reports/REPORT.md, reports/report.html")
    return rows, summary
