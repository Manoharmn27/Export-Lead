"""Build the lead catalog for ExportLead from the reports already in reports/.

The app joins four existing data files:
  - reports/us_importers.csv            top U.S. importers per HS6 product
  - reports/us_buyer_supplier_pairs.csv supplier -> importer shipment links
  - reports/spices_board_leads.csv      Malaysia spice importers (official PDFs)
  - reports/opportunities.csv           product-country market gaps

It also reuses the hand-checked contacts, notes and offer templates in
agent/shortlist.py so the app and the Excel shortlist tell the same story.
No network access is needed at app start.
"""

from __future__ import annotations

import copy
import csv
import io
import re
from datetime import date
from pathlib import Path

from agent.products import PRODUCT_BY_HS
from .product_score import build_product_scores
from agent.shortlist import (
    ACTION_PLAN,
    BUYERS,
    CANON_IMPORTER,
    CHILLI_EMAIL,
    FORM,
    MARKET,
    PEPPER_EMAIL,
    SUPPLIER_LABEL,
    TIERS,
    _load_buyers_090412,
)

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
DATA = ROOT / "data"

STATUSES = ["New", "Contacted", "Replied", "Sample sent", "Quotation sent", "Won", "Lost"]
PRIORITY_ORDER = {"A": 0, "B": 1, "C": 2, "Not a buyer": 3}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+?[\d][\d\s\-/()]{7,}\d")

DEFAULT_ANGLE = (
    "Importer listed in customs data. Verify product fit and find the buying contact "
    "before outreach."
)
MALAYSIA_ANGLE = (
    "Malaysian spice importer from the official Spices Board Buyer-Seller Meet list. "
    "Verify the contact, ask which products they buy, and request their quality spec."
)

GENERAL_EMAIL = [
    ("Subject 1", "Indian spices - [Product] with COA per lot"),
    ("Subject 2", "[Buyer name] - spice supply from India (sample and price list)"),
    (
        "Body",
        """Dear [Name / Purchasing team],

I am [Your name] from [Your company], an Indian exporter of spices. I saw that [Buyer] imports [Product].

What we can offer:
- Products: [Product], in the grade and cut you need (we also supply dried chilli, black pepper and turmeric)
- Quality: moisture, pesticide residue and microbiology tested per lot; COA with every shipment
- Packing: 25 kg bags or cartons; private label on request
- Volume: [X] MT per month; MOQ [X] MT; lead time [X] days
- Price: USD [X] per kg FOB [Port] / CIF [destination port], valid [30] days
- Samples: available in [X] days by courier

Would you be open to a 15-minute call this week? I can send samples, the price list and the latest lab report.

Best regards,
[Name] | [Company] | [Phone / WhatsApp] | [Email] | [Website] | [Full company address]""",
    ),
    (
        "Follow-up 1 (Day 4)",
        """Subject: Re: Indian spices - [Product] with COA per lot

Hello [Name],

Just checking that you received our offer for [Product]. I can send a sample with a COA. Which products do you buy most, and when do you review suppliers?""",
    ),
    (
        "Follow-up 2 (Day 10)",
        """Subject: Re: Indian spices - [Product] with COA per lot

Hello [Name],

We are planning production for [month]. If [Product] is on your list for the next quarter, I can hold [X] MT at USD [X]/kg. Should I send the sample and spec sheet?""",
    ),
]

PRODUCT_EMAIL = [
    ("Subject 1", "[Product] from India - supplier offer, specs and samples"),
    ("Subject 2", "[Buyer name] - [Product] supply from India (price list and sample)"),
    (
        "Body",
        """Dear [Name / Purchasing team],

I am [Your name] from [Your company], an exporter of [Product] based in India. I saw that [Buyer] imports [Product].

What we can offer:
- Product: [Product], in the grade, size and specification you need
- Quality: tested to your standard and the rules of the destination market; test report or COA with every lot
- Packing: [packing details]; private label and custom packing on request
- Volume: [X] [unit: kg / pieces / sets] per month; MOQ [X]; lead time [X] days
- Price: USD [X] per [unit] FOB [Port] / CIF [destination port], valid [30] days
- Samples: available in [X] days by courier

Would you be open to a short call this week? I can send samples, the price list and the latest test report.

Best regards,
[Name] | [Company] | [Phone / WhatsApp] | [Email] | [Website] | [Full company address]""",
    ),
    (
        "Follow-up 1 (Day 4)",
        """Subject: Re: [Product] from India - supplier offer, specs and samples

Hello [Name],

Just checking that you received our offer for [Product]. I can send a sample and test report. Which specifications do you buy most, and when do you review new suppliers?""",
    ),
    (
        "Follow-up 2 (Day 10)",
        """Subject: Re: [Product] from India - supplier offer, specs and samples

Hello [Name],

We are planning production for [month]. If [Product] is on your list for the next quarter, I can hold [X] units at USD [X]/[unit]. Should I send the sample and spec sheet?""",
    ),
]

BEFORE_YOU_EMAIL = [
    "Prepare a one-page spec sheet: variety, purity, moisture, mesh or cut, and packing.",
    "Get an accredited lab report (aflatoxin, pesticide residue, microbiology, moisture).",
    "Fix your FOB or CIF price, MOQ, lead time and sample cost. Never guess these on a call.",
    "Add your full company address and an opt-out line ('Reply STOP to opt out') for US email.",
    "Check the buyer's website and current suppliers so the first line is specific to them.",
    "Write 120-180 words. One ask. One attachment under 1 MB, or a link.",
    "For EU buyers, check the EU import rules for your product (tariff, labelling, pesticide limits, due-diligence rules) before you quote.",
]

EUROPE_PLAYBOOK = [
    {"step": "1", "title": "Pick the market", "text": "Use Product score to compare Europe imports, India share and growth for your HS code. Start with the top 2 or 3 countries."},
    {"step": "2", "title": "Find the buyer", "text": "EU customs records do not name importers publicly. Use trade show exhibitor lists (Anuga, SIAL, Biofach), Europages, national importers associations and the Indian embassy commercial wing."},
    {"step": "3", "title": "Check the rules", "text": "Check the EU tariff, labelling, pesticide residue limits and due-diligence rules for your product on EU Access2Markets before you quote."},
    {"step": "4", "title": "Offer a small trial", "text": "Offer a small trial order (LCL or courier) with a lab report. EU buyers often ask for a sample and a food safety questionnaire first."},
    {"step": "5", "title": "Use the same email", "text": "Use the product template in Buyer leads. Add the EU country, the buyer's current range and one clear next step."},
]

EUROPE_LINKS = [
    {"label": "EU Access2Markets - tariffs, rules and procedures", "url": "https://trade.ec.europa.eu/access-to-markets/en/home"},
    {"label": "Anuga - food and beverage trade fair, Cologne", "url": "https://www.anuga.com/"},
    {"label": "SIAL Paris - food trade fair", "url": "https://www.sialparis.com/"},
    {"label": "Biofach - organic food trade fair", "url": "https://www.biofach.de/"},
    {"label": "Europages - European company directory", "url": "https://www.europages.co.uk/"},
    {"label": "ITC Trade Map - import statistics by country", "url": "https://www.trademap.org/"},
]

LIMITS = [
    "A lead is a company that looks like a buyer in public data. It is not a confirmed buyer. Verify product fit, size and contact before you write.",
    "ImportDoor assigns HS codes from cargo descriptions automatically. A few names can be mis-coded or misspelled.",
    "Contacts and job roles change. Re-check every email, phone and website before use.",
    "Shipment links seen are an activity signal, not a buyer's total imports. Some links cover one product form only.",
    "This app never sends email or messages. It prepares the text; you send it from your own mailbox.",
    "Follow anti-spam rules (CAN-SPAM in the US, GDPR in the EU). Keep messages relevant and include a way to opt out.",
]


def _read_csv(name: str) -> list[dict]:
    path = REPORTS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _int(value) -> int:
    try:
        return int(float(str(value).replace(",", "")))
    except (TypeError, ValueError):
        return 0


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip().upper())


def _clean(value: str) -> str:
    return " ".join((value or "").replace("\xa0", " ").split())


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return slug[:64] or "lead"


def _buyer_canon(raw: str) -> str:
    return CANON_IMPORTER.get(_norm(raw), (raw or "").strip())


def _supplier_label(raw: str) -> str:
    return SUPPLIER_LABEL.get(_norm(raw), (raw or "").strip())


_TITLE_KEEP_UPPER = {
    "USA", "LLC", "LLP", "INC", "LTD", "CORP", "LP", "PLC", "AG", "SA", "SAS", "GMBH",
    "BV", "NV", "PVT", "CO", "CV", "SL", "DE", "MBH",
}
_TITLE_SMALL = {"of", "and", "the", "de", "del", "la", "y", "for"}


def _smart_title(name: str) -> str:
    """Turn 'TERRA NOVA TRADE INC' into 'Terra Nova Trade Inc' for display."""
    raw = _clean(name)
    if not raw or any(ch.islower() for ch in raw):
        return raw
    words = []
    for index, token in enumerate(raw.split(" ")):
        core = token.strip(".,")
        if core.upper() in _TITLE_KEEP_UPPER:
            words.append(token.upper())
        elif index > 0 and core.lower() in _TITLE_SMALL:
            words.append(token.lower())
        elif "&" in token:
            words.append(token)
        else:
            words.append(token.capitalize())
    return " ".join(words)


def _display_company(canon: str) -> str:
    if canon in BUYERS:
        return canon
    return _smart_title(canon)


def _segment_for(hs: str, product: str, category: str) -> str:
    if hs in ("090421", "090422"):
        return "Dried chilli"
    if hs in ("090411", "090412"):
        return "Black pepper"
    if "turmeric" in (product or "").lower():
        return "Turmeric"
    if category == "Spices":
        return "Other spices"
    return category or "Other"


def _split_contact(contact: str) -> tuple[list[str], list[str]]:
    contact = _clean(contact)
    emails: list[str] = []
    for found in EMAIL_RE.findall(contact):
        if found.lower() not in {e.lower() for e in emails}:
            emails.append(found)
    phones: list[str] = []
    for part in contact.split("|"):
        part = part.strip()
        if not part or EMAIL_RE.search(part) or part.lower().startswith("http"):
            continue
        found = PHONE_RE.findall(part)
        if found:
            phone = _clean(found[-1])
            if phone not in phones:
                phones.append(phone)
    return emails, phones


def _contact_quality(verified: str, has_contact: bool) -> str:
    if not has_contact:
        return "none"
    low = (verified or "").lower()
    if low.startswith("official contact") or low.startswith("official site") or low.startswith("affiliate"):
        return "official"
    return "verify"


def _template_items(items: list[tuple[str, str]], key: str, label: str) -> dict:
    data = dict(items)
    return {
        "key": key,
        "label": label,
        "subjects": [data.get("Subject 1", ""), data.get("Subject 2", "")],
        "body": data.get("Body", ""),
        "followups": [
            data.get("Follow-up 1 (Day 4)", ""),
            data.get("Follow-up 2 (Day 10)", ""),
        ],
    }


def _templates() -> dict:
    return {
        "chilli": _template_items(CHILLI_EMAIL, "chilli", "Dried chilli"),
        "pepper": _template_items(PEPPER_EMAIL, "pepper", "Black pepper"),
        "general": _template_items(GENERAL_EMAIL, "general", "Spices (general)"),
        "product": _template_items(PRODUCT_EMAIL, "product", "Product (any industry)"),
    }


# ---------------------------------------------------------------------------
# U.S. importers
# ---------------------------------------------------------------------------

def _us_product_maps() -> tuple[dict[str, dict[str, dict]], dict[str, str]]:
    """Return {hs: {canonical buyer: {shipments, suppliers, url, ...}}} and product names."""
    imp_rows = _read_csv("us_importers.csv")
    pair_rows = _read_csv("us_buyer_supplier_pairs.csv")
    maps: dict[str, dict[str, dict]] = {}
    product_names: dict[str, str] = {}

    for row in imp_rows:
        hs = row.get("hs_code", "")
        if not hs:
            continue
        product_names.setdefault(hs, row.get("product", ""))
        canon = _buyer_canon(row.get("importer", ""))
        if not canon:
            continue
        entry = maps.setdefault(hs, {}).setdefault(canon, {
            "shipments": 0, "suppliers": {}, "url": row.get("source_url", ""),
            "total_importers": _int(row.get("us_importers_total")),
            "period": row.get("period", ""),
        })
        entry["shipments"] += _int(row.get("shipments_seen", ""))
        for key, target in (("us_importers_total", "total_importers"),):
            if not entry.get(target):
                entry[target] = _int(row.get(key, ""))

    for row in pair_rows:
        hs = row.get("hs_code", "")
        if not hs:
            continue
        product_names.setdefault(hs, row.get("product", ""))
        canon = _buyer_canon(row.get("importer", ""))
        label = _supplier_label(row.get("supplier", ""))
        if not canon or not label:
            continue
        entry = maps.setdefault(hs, {}).setdefault(canon, {
            "shipments": 0, "suppliers": {}, "url": row.get("source_url", ""),
            "total_importers": 0, "period": "",
        })
        entry["suppliers"][label] = entry["suppliers"].get(label, 0) + _int(row.get("shipments", ""))

    # Crushed black pepper: use the same cached ImportDoor parse as the shortlist.
    cached = _load_buyers_090412()
    if cached:
        maps["090412"] = {}
        product_names["090412"] = FORM["090412"]
        focus = next((m for m in MARKET if m["hs"] == "090412"), {})
        for canon, info in cached.items():
            maps["090412"][canon] = {
                "shipments": _int(info.get("shipments", 0)),
                "suppliers": {k: _int(v) for k, v in (info.get("suppliers") or {}).items()},
                "url": "https://importdoor.com/products/090412",
                "total_importers": _int(focus.get("importers", 0)),
                "period": focus.get("period", ""),
            }

    return maps, product_names


def _build_us_leads() -> tuple[list[dict], set[str]]:
    maps, product_names = _us_product_maps()
    companies: dict[str, dict] = {}
    excluded: set[str] = set()

    for hs in sorted(maps):
        for canon, info in maps[hs].items():
            tier, angle = TIERS.get((hs, canon), ("C", DEFAULT_ANGLE))
            if tier == "Not a buyer":
                excluded.add(canon)
                continue

            display = _display_company(canon)
            company = companies.setdefault(display, {"products": []})
            product_name = FORM.get(hs) or product_names.get(hs) or hs
            category = PRODUCT_BY_HS.get(hs, {}).get("category", "")
            suppliers = [
                {"supplier": label, "shipments": count}
                for label, count in sorted(info["suppliers"].items(), key=lambda kv: (-kv[1], kv[0]))
            ]
            new_product = {
                "hs": hs,
                "product": product_name,
                "segment": _segment_for(hs, product_name, category),
                "tier": tier,
                "angle": angle,
                "shipments": _int(info.get("shipments", 0)),
                "incumbents": suppliers,
                "total_importers": _int(info.get("total_importers", 0)),
                "period": info.get("period", ""),
                "url": info.get("url", f"https://importdoor.com/products/{hs}"),
            }

            existing = next((p for p in company["products"] if p["hs"] == hs), None)
            if existing:
                existing["shipments"] = max(existing["shipments"], new_product["shipments"])
                if PRIORITY_ORDER.get(tier, 2) < PRIORITY_ORDER.get(existing["tier"], 2):
                    existing["tier"] = tier
                    existing["angle"] = angle
                merged = {s["supplier"]: s["shipments"] for s in existing["incumbents"]}
                for item in suppliers:
                    merged[item["supplier"]] = max(merged.get(item["supplier"], 0), item["shipments"])
                existing["incumbents"] = [
                    {"supplier": k, "shipments": v}
                    for k, v in sorted(merged.items(), key=lambda kv: (-kv[1], kv[0]))
                ]
            else:
                company["products"].append(new_product)

    leads: list[dict] = []
    for display, company in companies.items():
        products = company["products"]
        if not products:
            continue
        products.sort(key=lambda p: (PRIORITY_ORDER.get(p["tier"], 2), -p["shipments"], p["hs"]))
        primary = products[0]
        profile = BUYERS.get(display, {})
        contact = profile.get("contact", "")
        emails, phones = _split_contact(contact)
        verified = profile.get("verified", "Not verified")
        quality = _contact_quality(verified, bool(emails or phones))
        website = profile.get("website", "")
        hs_codes = sorted({p["hs"] for p in products})
        segments = sorted({p["segment"] for p in products})

        sources: list[dict] = []
        seen_urls: set[str] = set()
        for product in products:
            url = product.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                sources.append({"label": f"ImportDoor: HS {product['hs']}", "url": url})
        if website and website not in seen_urls:
            sources.append({"label": "Company website", "url": website})

        leads.append({
            "id": f"{_slug(display)}-us",
            "company": display,
            "country": "United States",
            "country_code": "US",
            "source": "ImportDoor public summary + company website",
            "priority": primary["tier"],
            "buyer_type": profile.get("type", "U.S. importer listed in customs data - verify product fit"),
            "products": products,
            "hs_codes": hs_codes,
            "segments": segments,
            "shipments": sum(p["shipments"] for p in products),
            "website": website,
            "emails": emails,
            "phones": phones,
            "contact": contact or "No public contact found yet. Use the search links to find a buying contact.",
            "contact_source": verified,
            "contact_quality": quality,
            "angle": primary["angle"],
            "sources": sources,
        })

    return leads, excluded


# ---------------------------------------------------------------------------
# Malaysia spice importers (Spices Board brochure)
# ---------------------------------------------------------------------------

def _build_malaysia_leads() -> list[dict]:
    rows = _read_csv("spices_board_leads.csv")
    groups: dict[str, dict] = {}
    for row in rows:
        company = _clean(row.get("company", ""))
        if not company:
            continue
        key = company.casefold()
        group = groups.setdefault(key, {
            "company": company,
            "country": _clean(row.get("country", "")) or "Malaysia",
            "emails": [],
            "phones": [],
            "pdfs": [],
            "urls": [],
        })
        email = _clean(row.get("email", ""))
        if email and email.lower() not in {e.lower() for e in group["emails"]}:
            group["emails"].append(email)
        phone = _clean(row.get("phone", ""))
        if phone and phone not in group["phones"]:
            group["phones"].append(phone)
        pdf = _clean(row.get("source_pdf", ""))
        if pdf and pdf not in group["pdfs"]:
            group["pdfs"].append(pdf)
        url = _clean(row.get("source_url", ""))
        if url and url not in group["urls"]:
            group["urls"].append(url)

    leads: list[dict] = []
    for group in groups.values():
        contact_bits = list(group["emails"]) + list(group["phones"])
        contact = " | ".join(contact_bits)
        sources = [
            {"label": f"Spices Board buyer list: {pdf}", "url": url}
            for pdf, url in zip(group["pdfs"], group["urls"]) if url
        ]
        if not sources:
            sources = [{"label": "Spices Board BSM buyer lists", "url": "https://indianspices.com/trade/bsm"}]
        leads.append({
            "id": f"{_slug(group['company'])}-my",
            "company": group["company"],
            "country": group["country"],
            "country_code": "MY",
            "source": "Spices Board of India buyer list",
            "priority": "B",
            "buyer_type": "Spice importer (Spices Board buyer-seller meet list)",
            "products": [{
                "hs": "",
                "product": "Spices and spice products",
                "segment": "Spices - general",
                "tier": "B",
                "angle": MALAYSIA_ANGLE,
                "shipments": 0,
                "incumbents": [],
                "total_importers": 0,
                "period": "",
                "url": group["urls"][0] if group["urls"] else "",
            }],
            "hs_codes": [],
            "segments": ["Spices - general"],
            "shipments": 0,
            "website": "",
            "emails": group["emails"],
            "phones": group["phones"],
            "contact": contact,
            "contact_source": "Official Spices Board buyer list - verify before use",
            "contact_quality": "verify",
            "angle": MALAYSIA_ANGLE,
            "sources": sources,
        })
    return leads


# ---------------------------------------------------------------------------
# Public catalog
# ---------------------------------------------------------------------------

def _load_market_gaps() -> list[dict]:
    rows = _read_csv("opportunities.csv")
    gaps: list[dict] = []
    for row in rows:
        if row.get("target_market") != "yes":
            continue
        growth_raw = row.get("import_cagr_pct", "")
        gaps.append({
            "hs": row.get("hs_code", ""),
            "product": row.get("product", ""),
            "category": row.get("category", ""),
            "country": row.get("country", ""),
            "year": _int(row.get("latest_year", "")),
            "market": _int(row.get("market_imports_usd", "")),
            "india": _int(row.get("imports_from_india_usd", "")),
            "gap": _int(row.get("imports_from_others_usd", "")),
            "share": float(row.get("india_share_pct") or 0),
            "growth": None if growth_raw in ("", None) else float(growth_raw),
            "score": _int(row.get("priority_score", "")),
        })
    gaps.sort(key=lambda g: g["score"], reverse=True)
    return gaps


def build_leads() -> tuple[list[dict], set[str]]:
    us_leads, excluded = _build_us_leads()
    leads = us_leads + _build_malaysia_leads()
    leads.sort(key=lambda l: (PRIORITY_ORDER.get(l["priority"], 2), -l["shipments"], l["company"].lower()))

    # Make ids unique even if two names produce the same slug.
    seen: dict[str, int] = {}
    for lead in leads:
        base = lead["id"]
        count = seen.get(base, 0) + 1
        seen[base] = count
        if count > 1:
            lead["id"] = f"{base}-{count}"
    return leads, excluded


def build_catalog() -> dict:
    leads, excluded = build_leads()
    market_gaps = _load_market_gaps()
    product_scores = build_product_scores()

    segment_order = ["Dried chilli", "Black pepper", "Turmeric", "Other spices", "Spices - general"]
    segments = sorted(
        {seg for lead in leads for seg in lead["segments"]},
        key=lambda seg: (segment_order.index(seg) if seg in segment_order else len(segment_order), seg),
    )
    categories = sorted({gap["category"] for gap in market_gaps if gap["category"]})

    focus = [{
        "hs": m["hs"], "product": m["product"], "year": m["year"],
        "market": m["market"], "india": m["india"], "gap": m["gap"],
        "share": m["share"], "growth": m["growth"], "importers": m["importers"],
        "meaning": m["meaning"],
    } for m in MARKET]

    meta = {
        "generated": date.today().isoformat(),
        "lead_count": len(leads),
        "priority_a": sum(1 for lead in leads if lead["priority"] == "A"),
        "with_contact": sum(1 for lead in leads if lead["emails"] or lead["phones"]),
        "with_email": sum(1 for lead in leads if lead["emails"]),
        "excluded_nonbuyers": len(excluded),
        "market_gap_count": len(market_gaps),
        "product_count": len({hs for lead in leads for hs in lead["hs_codes"]}),
        "segments": segments,
        "categories": categories,
        "statuses": STATUSES,
        "product_score_count": len(product_scores.get("products", [])),
        "data_note": (
            "Built from public UN Comtrade data (world and Europe import values), "
            "ImportDoor public product pages (U.S. importers), official Spices Board "
            "buyer lists and company contact pages."
        ),
    }

    return {
        "meta": meta,
        "leads": leads,
        "market_gaps": market_gaps,
        "focus_markets": focus,
        "templates": _templates(),
        "playbook": [
            {"step": step, "when": when, "action": action, "output": output}
            for step, when, action, output in ACTION_PLAN
        ],
        "before_you_email": BEFORE_YOU_EMAIL,
        "limits": LIMITS,
        "product_scores": product_scores,
        "europe_playbook": EUROPE_PLAYBOOK,
        "europe_links": EUROPE_LINKS,
    }


# ---------------------------------------------------------------------------
# Merge live-generated product lists into the catalog
# ---------------------------------------------------------------------------

def _merge_incumbents(old: list[dict] | None, new: list[dict] | None) -> list[dict]:
    merged: dict[str, int] = {}
    for item in (old or []) + (new or []):
        name = str(item.get("supplier", "")).strip()
        if name:
            merged[name] = max(merged.get(name, 0), _int(item.get("shipments", 0)))
    return [
        {"supplier": name, "shipments": count}
        for name, count in sorted(merged.items(), key=lambda kv: (-kv[1], kv[0]))
    ]


def merge_generated_leads(catalog: dict, generated_products: dict | None) -> dict:
    """Join saved live-scraped product lists with the base catalog.

    Companies are merged by lead id or company name. Existing curated contacts,
    tiers and angles are kept; missing contacts, websites, products, suppliers,
    shipment counts and sources are filled from the live data.
    """
    records = list((generated_products or {}).values())
    leads = [copy.deepcopy(lead) for lead in catalog.get("leads", [])]
    by_id = {lead["id"]: lead for lead in leads}
    by_name = {_norm(lead["company"]): lead for lead in leads}
    live_ids: set[str] = set()

    for record in records:
        for raw_lead in record.get("leads", []):
            new_lead = copy.deepcopy(raw_lead)
            if not new_lead.get("id") or not new_lead.get("company"):
                continue
            name_key = _norm(new_lead["company"])
            existing = by_id.get(new_lead["id"])
            if existing is not None and _norm(existing.get("company", "")) != name_key:
                existing = None
                base_id = new_lead["id"]
                counter = 2
                while f"{base_id}-{counter}" in by_id:
                    counter += 1
                new_lead["id"] = f"{base_id}-{counter}"
            if existing is None:
                existing = by_name.get(name_key)

            if existing is None:
                new_lead["id"] = new_lead.get("id") or f"{_slug(new_lead['company'])}-us"
                leads.append(new_lead)
                by_id[new_lead["id"]] = new_lead
                by_name[name_key] = new_lead
                live_ids.add(new_lead["id"])
                continue

            live_ids.add(existing["id"])
            existing["live"] = True
            existing_products = {p.get("hs"): p for p in existing.get("products", [])}
            for new_product in new_lead.get("products", []):
                old_product = existing_products.get(new_product.get("hs"))
                if old_product is None:
                    existing.setdefault("products", []).append(new_product)
                    existing_products[new_product.get("hs")] = new_product
                    continue
                old_product["shipments"] = max(
                    _int(old_product.get("shipments", 0)), _int(new_product.get("shipments", 0))
                )
                if _int(new_product.get("total_importers", 0)) > _int(old_product.get("total_importers", 0)):
                    old_product["total_importers"] = new_product["total_importers"]
                if not old_product.get("period") and new_product.get("period"):
                    old_product["period"] = new_product["period"]
                if not old_product.get("url") and new_product.get("url"):
                    old_product["url"] = new_product["url"]
                old_product["incumbents"] = _merge_incumbents(
                    old_product.get("incumbents"), new_product.get("incumbents")
                )

            has_old_contact = bool(existing.get("emails") or existing.get("phones"))
            has_new_contact = bool(new_lead.get("emails") or new_lead.get("phones"))
            if not has_old_contact and has_new_contact:
                for key in ("emails", "phones", "contact", "contact_source", "contact_quality"):
                    existing[key] = new_lead.get(key, existing.get(key))
            else:
                existing.setdefault("emails", [])
                existing.setdefault("phones", [])
                known_emails = {e.lower() for e in existing["emails"]}
                for email in new_lead.get("emails", []):
                    if email.lower() not in known_emails and len(existing["emails"]) < 4:
                        existing["emails"].append(email)
                        known_emails.add(email.lower())
                        if existing.get("contact_quality") in ("none", None):
                            existing["contact_quality"] = "verify"
                known_phones = set(existing["phones"])
                for phone in new_lead.get("phones", []):
                    if phone not in known_phones and len(existing["phones"]) < 3:
                        existing["phones"].append(phone)
                        known_phones.add(phone)
                        if existing.get("contact_quality") in ("none", None):
                            existing["contact_quality"] = "verify"
                if not existing.get("contact_source") and has_new_contact:
                    existing["contact_source"] = new_lead.get("contact_source", "")
            if new_lead.get("website") and not existing.get("website"):
                existing["website"] = new_lead["website"]
            if new_lead.get("risk"):
                existing["risk"] = True

            seen_urls = {source.get("url") for source in existing.get("sources", []) if source.get("url")}
            for source in new_lead.get("sources", []):
                url = source.get("url")
                if url and url not in seen_urls:
                    existing.setdefault("sources", []).append(source)
                    seen_urls.add(url)

    segment_order = ["Dried chilli", "Black pepper", "Turmeric", "Other spices", "Spices - general"]
    for lead in leads:
        products = lead.get("products", [])
        if not products:
            continue
        products.sort(key=lambda p: (
            PRIORITY_ORDER.get(p.get("tier", "C"), 2),
            -_int(p.get("shipments", 0)),
            str(p.get("hs", "")),
        ))
        primary = products[0]
        lead["priority"] = primary.get("tier", "C")
        lead["angle"] = primary.get("angle") or lead.get("angle", DEFAULT_ANGLE)
        lead["hs_codes"] = sorted({p.get("hs") for p in products if p.get("hs")})
        lead["segments"] = sorted({p.get("segment") for p in products if p.get("segment")})
        lead["shipments"] = sum(_int(p.get("shipments", 0)) for p in products)
        lead.setdefault("emails", [])
        lead.setdefault("phones", [])
        lead.setdefault("sources", [])

    leads.sort(key=lambda l: (
        PRIORITY_ORDER.get(l.get("priority"), 2), -_int(l.get("shipments", 0)), l.get("company", "").lower()
    ))

    meta = dict(catalog.get("meta", {}))
    meta.update({
        "lead_count": len(leads),
        "priority_a": sum(1 for lead in leads if lead.get("priority") == "A"),
        "with_contact": sum(1 for lead in leads if lead.get("emails") or lead.get("phones")),
        "with_email": sum(1 for lead in leads if lead.get("emails")),
        "product_count": len({hs for lead in leads for hs in lead.get("hs_codes", [])}),
        "live_list_count": len(records),
        "live_lead_count": len(live_ids),
        "segments": sorted(
            {seg for lead in leads for seg in lead.get("segments", [])},
            key=lambda seg: (segment_order.index(seg) if seg in segment_order else len(segment_order), seg),
        ),
    })

    generated_lists = []
    for record in sorted(records, key=lambda r: str(r.get("updated_at", "")), reverse=True):
        item = {key: value for key, value in record.items() if key != "leads"}
        item["lead_count"] = len(record.get("leads", []))
        generated_lists.append(item)

    merged = dict(catalog)
    merged["leads"] = leads
    merged["meta"] = meta
    merged["generated_lists"] = generated_lists
    return merged


def export_csv(catalog: dict, pipeline: dict) -> str:
    """Return all leads with their pipeline fields as a CSV string."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow([
        "Company", "Country", "Priority", "Buyer type", "Segments", "Products", "HS codes",
        "Shipment links seen", "Incumbents seen", "Emails", "Phones", "Website",
        "Contact route", "Contact source", "Pitch angle", "Status", "Follow-up date",
        "Notes", "Sources", "Last updated",
    ])
    for lead in catalog["leads"]:
        entry = pipeline.get(lead["id"], {})
        products = " | ".join(
            f"{p['product']}" + (f" ({p['hs']})" if p.get("hs") else "")
            for p in lead.get("products", [])
        )
        incumbents = " | ".join(
            f"{p['product']}: " + ", ".join(
                f"{s['supplier']} ({s['shipments']})" for s in p.get("incumbents", [])[:6]
            )
            for p in lead.get("products", []) if p.get("incumbents")
        )
        sources = " | ".join(f"{s['label']}: {s['url']}" for s in lead.get("sources", []))
        writer.writerow([
            lead["company"], lead["country"], lead["priority"], lead.get("buyer_type", ""),
            ", ".join(lead.get("segments", [])), products, " ".join(lead.get("hs_codes", [])),
            lead.get("shipments", 0) or "", incumbents,
            "; ".join(lead.get("emails", [])), "; ".join(lead.get("phones", [])),
            lead.get("website", ""), lead.get("contact", ""), lead.get("contact_source", ""),
            lead.get("angle", ""), entry.get("status", "New"), entry.get("follow_up", ""),
            entry.get("notes", ""), sources, entry.get("updated_at", ""),
        ])
    return buffer.getvalue()
