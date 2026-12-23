"""Product score for ExportLead.

Joins three public data sets with the product notes the user supplied:

  - Your notes: average profit margin (APM), average invoice value (AIV) in
    lakh INR, product type and the repeat/one-time product-buyer matrix.
  - ImportDoor public pages (cached): U.S. importer count, supplier count and
    shipment records for each HS code.
  - UN Comtrade public preview data (cached): import value and net weight by
    reporter country. This gives value per kg and the Europe market totals.

The score is a guide, not a promise. Margin and invoice figures come from the
notes and are not verified. Supplier counts are the distinct suppliers seen on
the ImportDoor page, not a full market count.
"""

from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

from agent.buyers import parse_importdoor
from agent.products import PRODUCTS

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
CACHE = ROOT / "data" / "cache"
IMPORTDOOR_DIR = CACHE / "importdoor"
COMTRADE_DIR = CACHE / "comtrade"
WEIGHTS_PATH = CACHE / "comtrade_weights.json"
REPORTERS_PATH = CACHE / "reporters.json"

# EU27 + United Kingdom + Switzerland + Norway + Iceland + Türkiye.
EUROPE_CODES = {
    "40", "56", "100", "191", "196", "203", "208", "233", "246", "251",
    "276", "300", "348", "352", "372", "380", "428", "440", "442", "470",
    "528", "579", "616", "620", "642", "703", "705", "724", "752", "757",
    "792", "826",
}
US_CODE = "842"

# Products from the handwritten notes. APM is percent. AIV is lakh INR.
# "hs" is the 6-digit code used for the public data. Some notes products use
# several HS codes; the note says so.
NOTES_PRODUCTS = [
    # --- Food & agri ---
    {"name": "Rice (milled, incl. basmati)", "hs": "100630", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 25], "aiv": [10, 25],
     "note": "HS 100630 covers milled rice. Your notes: basmati 5-25% / 20-25 lakh; non-basmati 5-10% / 10-25 lakh."},
    {"name": "Turmeric", "hs": "091030", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 35], "aiv": [12, 18]},
    {"name": "Red chilli, whole", "hs": "090421", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 30], "aiv": [15, 20]},
    {"name": "Red chilli, crushed or ground", "hs": "090422", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 30], "aiv": [15, 20]},
    {"name": "Cumin seeds", "hs": "090931", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 17], "aiv": [30, 35]},
    {"name": "Coriander seeds", "hs": "090921", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [7, 14], "aiv": [15, 25]},
    {"name": "Sesame seeds", "hs": "120740", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 18], "aiv": [20, 30]},
    {"name": "Groundnuts", "hs": "120242", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 15], "aiv": [30, 35]},
    {"name": "Black pepper, whole", "hs": "090411", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 12], "aiv": [30, 35]},
    {"name": "Black pepper, crushed or ground", "hs": "090412", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 12], "aiv": [30, 35]},
    {"name": "Fennel seeds", "hs": "090961", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 17], "aiv": [20, 28]},
    {"name": "Psyllium husk", "hs": "121190", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [25, 30]},
    {"name": "Dehydrated onion", "hs": "071220", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 12], "aiv": [20, 40]},
    {"name": "Dehydrated garlic", "hs": "071290", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 20], "aiv": [25, 35]},
    {"name": "Spice blends (masala / curry)", "hs": "091091", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 20], "aiv": [40, 45]},
    {"name": "Spice oleoresins", "hs": "330190", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [18, 25], "aiv": [20, 25]},
    {"name": "Mango pulp / fruit pulp", "hs": "200799", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 20], "aiv": [15, 25],
     "note": "Your notes: mango pulp 10-20% / 20-25 lakh; fruit pulp 10-15% / 15-25 lakh."},
    {"name": "Tomato paste", "hs": "200290", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [20, 30], "aiv": [25, 30]},
    {"name": "Food flavours", "hs": "330210", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [15, 18]},
    {"name": "Food colours", "hs": "320419", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [15, 20], "aiv": [15, 20],
     "note": "HS 3204 covers synthetic colouring matter. Check the exact code for your colour."},
    {"name": "Food preservatives", "hs": "291631", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 15], "aiv": [15, 20],
     "note": "Mixed HS codes (e.g. benzoic acid 291631, sorbic acid 291619). Check your product."},
    {"name": "Food emulsifiers / speciality chemicals", "hs": "382499", "category": "Food & agri / Chemicals",
     "type": "Consumable / Applicable", "quadrant": "Repeat product + repeat buyer", "apm": [10, 20], "aiv": [20, 40],
     "note": "Your notes: food emulsifiers 10-20% / 20-25 lakh; speciality chemicals 12-18% / 25-40 lakh. HS 382499 covers chemical products n.e.c. Emulsifiers also use other HS codes (e.g. lecithin 292320)."},
    {"name": "Bakery ingredients", "hs": "190120", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 25], "aiv": [15, 20]},
    {"name": "Natural food extracts", "hs": "130219", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 15], "aiv": [15, 20]},
    {"name": "Essential oils (other)", "hs": "330129", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 30], "aiv": [20, 25],
     "note": "HS 330129 covers essential oils other than citrus and mint. Check your oil."},
    {"name": "Tea, retail packs", "hs": "090230", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 40], "aiv": [25, 30]},
    {"name": "Tea, bulk", "hs": "090240", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 40], "aiv": [25, 30]},
    {"name": "Coffee, not roasted", "hs": "090111", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [40, 70]},
    {"name": "Coffee, roasted", "hs": "090121", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [40, 70]},
    {"name": "Instant tea premix", "hs": "210120", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [15, 20], "aiv": [80, 100]},
    {"name": "Instant coffee", "hs": "210111", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [40, 70]},
    {"name": "Frozen foods (frozen vegetables)", "hs": "071080", "category": "Food & agri", "type": "Consumable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 18], "aiv": [20, 30],
     "note": "HS 071080 covers frozen vegetables. Frozen foods use several HS codes."},
    # --- Chemicals & industrial consumables ---
    {"name": "Textile chemicals", "hs": "380991", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 30], "aiv": [25, 30]},
    {"name": "Water treatment chemicals (activated carbon example)", "hs": "380210",
     "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 20], "aiv": [20, 25],
     "note": "Example code: activated carbon 380210. Water treatment chemicals use many HS codes."},
    {"name": "Construction chemicals", "hs": "382440", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 20], "aiv": [18, 35]},
    {"name": "Industrial cleaning chemicals", "hs": "340290", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 15], "aiv": [25, 35]},
    {"name": "Industrial adhesives", "hs": "350691", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 12], "aiv": [30, 50]},
    {"name": "Printing inks", "hs": "321519", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [10, 15], "aiv": [20, 40]},
    {"name": "Dyes", "hs": "320411", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [15, 25], "aiv": [25, 35],
     "note": "Example code: disperse dyes 320411. Dyes use several HS codes in 3204."},
    {"name": "Pigments", "hs": "320417", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [5, 15], "aiv": [20, 35]},
    {"name": "Plastic additives", "hs": "381239", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [7, 13], "aiv": [20, 40]},
    {"name": "Rubber additives", "hs": "381210", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 20], "aiv": [19, 25],
     "note": "Example code: prepared rubber accelerators 381210. Other additives are in 3812."},
    {"name": "Caustic soda (industrial chemical)", "hs": "281511", "category": "Chemicals & industrial",
     "type": "Applicable", "quadrant": "Repeat product + repeat buyer", "apm": [5, 10], "aiv": [12, 16],
     "note": "Your notes give industrial chemicals 8-20% / 20-35 lakh as a group; caustic soda 5-10% / 12-16 lakh."},
    {"name": "Soda ash", "hs": "283620", "category": "Chemicals & industrial", "type": "Applicable",
     "quadrant": "Repeat product + repeat buyer", "apm": [8, 15], "aiv": [12, 18]},
]

CATEGORY_MAP = {
    "Spices": "Food & agri",
    "Tea & plantation": "Food & agri",
    "Nuts & seeds": "Food & agri",
    "Herbs": "Food & agri",
    "Essential oils": "Food & agri",
    "Rice": "Food & agri",
    "Crafts & textiles": "Other",
}


def _int(value) -> int:
    try:
        return int(float(str(value).replace(",", "").strip()))
    except (TypeError, ValueError):
        return 0


def _float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _reporter_names() -> dict[str, str]:
    raw = _load_json(REPORTERS_PATH, {})
    out: dict[str, str] = {}
    for row in raw.get("results", []) if isinstance(raw, dict) else []:
        code = row.get("reporterCode")
        name = row.get("reporterDesc") or row.get("text")
        if code is not None and name:
            out[str(code)] = name
    return out


def _importdoor_stats(hs: str) -> dict:
    """Read the cached ImportDoor page for one HS code."""
    path = IMPORTDOOR_DIR / f"{hs}.html"
    if not path.exists():
        return {}
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    if len(raw) < 500:
        return {}
    base = parse_importdoor(hs, raw, f"https://importdoor.com/products/{hs}")
    importers = base.get("importers") or {}
    top = sorted(
        ((name, _int(info.get("shipments"))) for name, info in importers.items()),
        key=lambda item: (-item[1], item[0]),
    )[:5]
    return {
        "importers_total": _int(base.get("importer_count")),
        "suppliers_total": _int(base.get("supplier_count")),
        "shipment_records": _int(base.get("shipment_records")),
        "period": base.get("period", "") or "",
        "top_importers": [{"name": name, "shipments": count} for name, count in top],
    }


def _comtrade_values(hs: str, year: int, partner: int) -> dict[str, float]:
    path = COMTRADE_DIR / f"{hs}_{year}_p{partner}.json"
    raw = _load_json(path, {})
    if not isinstance(raw, dict):
        return {}
    return {str(k): _float(v) for k, v in raw.items()}


def _latest_year(hs: str, weights: dict) -> int | None:
    entry = weights.get(hs)
    if isinstance(entry, dict) and entry.get("year"):
        return int(entry["year"])
    for year in (2025, 2024, 2023):
        if (COMTRADE_DIR / f"{hs}_{year}_p0.json").exists():
            return year
    return None


def _value_per_kg(reporters: dict, codes: set[str] | None = None) -> float | None:
    value = 0.0
    weight = 0.0
    for code, item in reporters.items():
        if codes is not None and code not in codes:
            continue
        if not isinstance(item, dict):
            continue
        value += _float(item.get("value"))
        weight += _float(item.get("netWgt"))
    if weight <= 0 or value <= 0:
        return None
    return round(value / weight, 2)


def _growth(old: dict[str, float], new: dict[str, float], codes: set[str] | None = None) -> float | None:
    old_total = sum(v for c, v in old.items() if codes is None or c in codes)
    new_total = sum(v for c, v in new.items() if codes is None or c in codes)
    if old_total <= 0 or new_total <= 0:
        return None
    years = 2.0
    return round(((new_total / old_total) ** (1.0 / years) - 1.0) * 100.0, 1)


def _check_buyers(us: dict) -> dict | None:
    total = _int(us.get("importers_total"))
    if not total:
        return None
    if total >= 5000:
        score = 5
    elif total >= 2000:
        score = 4
    elif total >= 800:
        score = 3
    elif total >= 300:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "U.S. buyers", "detail": f"{total:,} importers"}


def _check_europe(europe: dict) -> dict | None:
    market = _float(europe.get("market_usd"))
    if market <= 0:
        return None
    if market >= 200_000_000:
        score = 5
    elif market >= 50_000_000:
        score = 4
    elif market >= 20_000_000:
        score = 3
    elif market >= 5_000_000:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "Europe market", "detail": f"${market / 1e6:,.1f}M imports"}


def _check_suppliers(us: dict) -> dict | None:
    importers = _int(us.get("importers_total"))
    suppliers = _int(us.get("suppliers_total"))
    if not importers or not suppliers:
        return None
    ratio = suppliers / importers
    if ratio <= 0.5:
        score = 5
    elif ratio <= 0.8:
        score = 4
    elif ratio <= 1.0:
        score = 3
    elif ratio <= 1.5:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "Supplier competition", "detail": f"{ratio:.2f} suppliers per importer"}


def _check_load(value_per_kg: float | None) -> dict | None:
    if not value_per_kg:
        return None
    if value_per_kg >= 10:
        score = 5
    elif value_per_kg >= 5:
        score = 4
    elif value_per_kg >= 2.5:
        score = 3
    elif value_per_kg >= 1:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "Value per kg", "detail": f"${value_per_kg:,.2f}/kg (world)"}


def _check_movement(us: dict) -> dict | None:
    importers = _int(us.get("importers_total"))
    records = _int(us.get("shipment_records"))
    if not importers or not records:
        return None
    per = records / importers
    if per >= 10:
        score = 5
    elif per >= 5:
        score = 4
    elif per >= 2:
        score = 3
    elif per >= 1:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "Repeat movement", "detail": f"{per:.1f} shipment records per importer"}


def _check_margin(apm: list[int] | None) -> dict | None:
    if not apm:
        return None
    mid = (apm[0] + apm[1]) / 2.0
    if mid >= 20:
        score = 5
    elif mid >= 15:
        score = 4
    elif mid >= 10:
        score = 3
    elif mid >= 7:
        score = 2
    else:
        score = 1
    return {"score": score, "label": "Margin (notes)", "detail": f"{apm[0]}-{apm[1]}% (not verified)"}


def _verdict(score: float | None) -> str:
    if score is None:
        return "No data"
    if score >= 4.0:
        return "Strong fit"
    if score >= 3.0:
        return "Good fit"
    if score >= 2.0:
        return "Check first"
    return "Weak fit"


def _build_entry(notes: dict | None, base: dict | None, weights: dict, names: dict[str, str]) -> dict:
    hs = (notes or base or {}).get("hs", "")
    year = _latest_year(hs, weights)
    weight_entry = weights.get(hs) if isinstance(weights.get(hs), dict) else {}
    reporters = weight_entry.get("reporters") if isinstance(weight_entry.get("reporters"), dict) else {}
    p0 = _comtrade_values(hs, year, 0) if year else {}
    p699 = _comtrade_values(hs, year, 699) if year else {}
    old = _comtrade_values(hs, year - 2, 0) if year else {}
    current = {code: _float(item.get("value")) for code, item in reporters.items() if isinstance(item, dict)}

    # World totals.
    world_value = sum(_float(item.get("value")) for item in reporters.values() if isinstance(item, dict))
    world_weight = sum(_float(item.get("netWgt")) for item in reporters.values() if isinstance(item, dict))
    world_vpk = _value_per_kg(reporters)
    world_india = sum(p699.values())
    world_share = round(world_india / world_value * 100.0, 1) if world_value > 0 and world_india > 0 else None

    # U.S. totals.
    us_reporters = {US_CODE: reporters.get(US_CODE)} if US_CODE in reporters else {}
    us_vpk = _value_per_kg(us_reporters)
    us_stats = _importdoor_stats(hs)
    us = {
        "importers_total": _int(us_stats.get("importers_total")),
        "suppliers_total": _int(us_stats.get("suppliers_total")),
        "shipment_records": _int(us_stats.get("shipment_records")),
        "value_per_kg": us_vpk,
        "period": us_stats.get("period", ""),
        "top_importers": us_stats.get("top_importers", []),
        "market_usd": round(current.get(US_CODE, _float(p0.get(US_CODE))), 2),
        "india_share_pct": (
            round(_float(p699.get(US_CODE)) / (current.get(US_CODE) or _float(p0.get(US_CODE))) * 100.0, 1)
            if (current.get(US_CODE) or _float(p0.get(US_CODE))) > 0 and _float(p699.get(US_CODE)) > 0 else None
        ),
    }

    # Europe totals.
    eu_reporters = {code: item for code, item in reporters.items() if code in EUROPE_CODES}
    eu_value = sum(_float(item.get("value")) for item in eu_reporters.values() if isinstance(item, dict))
    eu_india = sum(v for code, v in p699.items() if code in EUROPE_CODES)
    eu_share = round(eu_india / eu_value * 100.0, 1) if eu_value > 0 and eu_india > 0 else None
    eu_vpk = _value_per_kg(eu_reporters)
    eu_growth = _growth(old, current, EUROPE_CODES) if old else None
    top_countries = []
    for code, item in sorted(
        eu_reporters.items(),
        key=lambda kv: -_float((kv[1] or {}).get("value")),
    )[:5]:
        value = _float((item or {}).get("value"))
        india = _float(p699.get(code))
        top_countries.append({
            "country": names.get(code, code),
            "market_usd": round(value, 2),
            "india_share_pct": round(india / value * 100.0, 1) if value > 0 and india > 0 else None,
            "growth_pct": _growth(old, current, {code}) if old else None,
        })
    europe = {
        "market_usd": round(eu_value, 2),
        "india_usd": round(eu_india, 2),
        "india_share_pct": eu_share,
        "growth_pct": eu_growth,
        "value_per_kg": eu_vpk,
        "top_countries": top_countries,
    }

    world = {
        "market_usd": round(world_value, 2),
        "india_share_pct": world_share,
        "value_per_kg": world_vpk,
        "year": year,
    }

    apm = notes.get("apm") if notes else None
    aiv = notes.get("aiv") if notes else None
    checks = {
        "buyers": _check_buyers(us),
        "europe": _check_europe(europe),
        "suppliers": _check_suppliers(us),
        "load": _check_load(world_vpk),
        "movement": _check_movement(us),
        "margin": _check_margin(apm),
    }
    scored = [c["score"] for c in checks.values() if c]
    # A single check (for example margin only) is not enough to rank a product.
    score = round(sum(scored) / len(scored), 1) if len(scored) >= 2 else None

    name = (notes or {}).get("name") or (base or {}).get("name") or hs
    category = (notes or {}).get("category") or CATEGORY_MAP.get((base or {}).get("category", ""), "Other")
    return {
        "hs": hs,
        "name": name,
        "category": category,
        "type": (notes or {}).get("type", ""),
        "quadrant": (notes or {}).get("quadrant", ""),
        "apm": apm,
        "aiv": aiv,
        "note": (notes or {}).get("note", ""),
        "in_notes": bool(notes),
        "us": us,
        "europe": europe,
        "world": world,
        "checks": checks,
        "score": score,
        "verdict": _verdict(score),
    }


def build_product_scores() -> dict:
    """Return the product score list for the catalog. Reads only local files."""
    weights = _load_json(WEIGHTS_PATH, {})
    names = _reporter_names()

    notes_by_hs: dict[str, dict] = {}
    for item in NOTES_PRODUCTS:
        notes_by_hs.setdefault(item["hs"], item)

    base_by_hs = {p["hs"]: p for p in PRODUCTS}
    all_hs = list(dict.fromkeys(list(notes_by_hs.keys()) + list(base_by_hs.keys())))

    products = []
    for hs in all_hs:
        notes = notes_by_hs.get(hs)
        base = base_by_hs.get(hs)
        products.append(_build_entry(notes, base, weights, names))

    products.sort(key=lambda p: (
        -(p["score"] if p["score"] is not None else -1),
        -(p["us"].get("importers_total") or 0),
        p["name"].lower(),
    ))

    strong = sum(1 for p in products if p["verdict"] == "Strong fit")
    good = sum(1 for p in products if p["verdict"] == "Good fit")
    check = sum(1 for p in products if p["verdict"] == "Check first")
    weak = sum(1 for p in products if p["verdict"] == "Weak fit")

    return {
        "generated": date.today().isoformat(),
        "source_note": (
            "APM and AIV come from your handwritten notes and are not verified. "
            "U.S. buyer, supplier and shipment counts come from cached ImportDoor public pages. "
            "Europe and world import values and value per kg come from cached UN Comtrade public data. "
            "Supplier counts are the distinct suppliers seen on the ImportDoor page, not a full market count."
        ),
        "summary": {
            "count": len(products),
            "strong": strong,
            "good": good,
            "check": check,
            "weak": weak,
            "notes_count": sum(1 for p in products if p["in_notes"]),
        },
        "products": products,
    }
