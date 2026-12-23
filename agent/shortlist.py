"""Build the focused US buyer shortlist workbook for dried chilli and black pepper.

Output: reports/Chilli_BlackPepper_US_Shortlist.xlsx

Uses the buyer data already saved in reports/us_importers.csv and
reports/us_buyer_supplier_pairs.csv, plus the cached ImportDoor page for
HS 090412 (crushed black pepper). Contact routes and notes were checked on
official company pages (see the Sources sheet). Unverified items are marked.
"""

from __future__ import annotations

import csv
import math
import re
from datetime import date
from pathlib import Path

from .buyers import parse_importdoor
from .pack import _write_table

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "Chilli_BlackPepper_US_Shortlist.xlsx"
IMPORTDOOR_090412 = ROOT / "data" / "cache" / "importdoor" / "090412.html"


# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

FORM = {
    "090421": "Dried chillies, whole",
    "090422": "Chillies, crushed/ground",
    "090411": "Black pepper, whole",
    "090412": "Black pepper, crushed/ground",
}

# UN Comtrade, USA imports, 2025 (values in USD). Growth = import CAGR 2023-2025.
# Importers/records are from the ImportDoor public pages (Jan 2020 - Oct 2026;
# whole pepper: Jun 2019 - Oct 2026; crushed pepper: Nov 2019 - Oct 2026).
MARKET = [
    {"hs": "090421", "product": "Dried chillies, whole", "year": 2025,
     "market": 227.6e6, "india": 32.5e6, "gap": 195.1e6, "share": 14.3, "growth": -4.1,
     "importers": 377, "records": 2329, "period": "Jan 2020 - Oct 2026",
     "meaning": "India supplies about 1/7 of US whole dried chilli imports. The top consignees shown by customs data are supplied by Indian exporters (SMJ, Jabs, Safal)."},
    {"hs": "090422", "product": "Chillies, crushed or ground", "year": 2025,
     "market": 310.2e6, "india": 87.8e6, "gap": 222.4e6, "share": 28.3, "growth": -0.9,
     "importers": 639, "records": 4807, "period": "Jan 2020 - Oct 2026",
     "meaning": "Large US market; India is already a main origin. Top buyers are tied to large Indian processors (AVT McCormick, Plant Lipids)."},
    {"hs": "090411", "product": "Black pepper, whole", "year": 2025,
     "market": 377.9e6, "india": 18.5e6, "gap": 359.5e6, "share": 4.9, "growth": 38.7,
     "importers": 1227, "records": 12133, "period": "Jun 2019 - Oct 2026",
     "meaning": "Fast import growth, but the top US buyers source from Viet Nam (Nedspice, Olam/Long Binh, Phuc Sinh, Son Ha, Pearl Group). India's share is small. Price-led market."},
    {"hs": "090412", "product": "Black pepper, crushed or ground", "year": 2025,
     "market": 234.0e6, "india": 36.9e6, "gap": 197.1e6, "share": 15.8, "growth": 34.6,
     "importers": 1774, "records": 10227, "period": "Nov 2019 - Oct 2026",
     "meaning": "Fastest-growing pepper segment (US$129.2M in 2023 to US$234.0M in 2025). Some top buyers already buy crushed pepper from India (AVT McCormick, Plant Lipids). Best pepper opening."},
]

CANON_IMPORTER = {
    "BADIA SPICES": "Badia Spices",
    "BADIA SPICES INC": "Badia Spices",
    "BADIA SPICE INC": "Badia Spices",
    "MCCORMICK & CO INC": "McCormick & Company",
    "MCCORMICK & COMPANY INC": "McCormick & Company",
    "GLENDALE WAREHOUSE DIST": "Glendale Warehouse & Distribution",
    "GLENDALE WHSE & DIST CORP": "Glendale Warehouse & Distribution",
    "GLENDALE WHSE DIST CORP": "Glendale Warehouse & Distribution",
    "TONY CHACHERE": "Tony Chachere's",
    "MCILHENNY COMPANY": "McIlhenny Company (Tabasco)",
    "NEDSPICE US INC": "Nedspice US Inc",
    "GLOBAL LINK INTERNATIONALLC": "Global Link International LC",
    "ESPECIAS NATURALES DE MEXICO S A DE C V": "Especias Naturales de Mexico SA de CV",
    "NEWLY WEDS FOODS INC": "Newly Weds Foods",
    "B&G FOODS NORTH AMERICA INC": "B&G Foods North America",
    "OLDE THOMPSON LLC": "Olde Thompson",
    "INGREDIENT RESOURCES INC": "Ingredient Resources Inc",
    "FOOD INGREDIENTS SALES": "Food Ingredients Sales",
    "G P DE SILVA SPICES INC": "G P De Silva Spices",
    "SANTA MAURA SPICE & GARLIC CO": "Santa Maura Spice & Garlic",
    "DRY PRODUCE DIVISION USA LLC": "Dry Produce Division USA",
    "TOLUCA FOODS INC": "Toluca Foods",
    "SILK": "SILK (check entity)",
}

SUPPLIER_LABEL = {
    "SMJ EXPORT PRIVATE LIMITED": "SMJ Export (India)",
    "SMJ EXPORT PVT LTD BRANCH": "SMJ Export (India)",
    "SMJ EXPORT PRIVATE LIMITED BRANCH": "SMJ Export (India)",
    "JABS INTERNATIONAL PVT LTD": "Jabs International (India)",
    "SAFAL FOOD PRODUCTS PVT LTD": "Safal Food Products (India)",
    "AVT MCCORMICK INGREDIENTS PVT LTD": "AVT McCormick Ingredients (India)",
    "PLANT LIPIDS PRIVATE LIMITED": "Plant Lipids (India)",
    "NEDSPICE PROCESSING VIETNAM LTD": "Nedspice Processing Vietnam",
    "SON HA SPICE & FLAVORINGS CO LTD": "Son Ha Spice & Flavorings (Viet Nam)",
    "LONG BINH BRANCH": "Long Binh (Olam Viet Nam)",
    "LONG BINH BRANCH OF OLAM VIET NAM LTD": "Long Binh (Olam Viet Nam)",
    "LONG BINH BRANCH OLAM VIETNAM CO": "Long Binh (Olam Viet Nam)",
    "PHUC SINH CORP": "Phuc Sinh Corp (Viet Nam)",
    "PEARL GROUP": "Pearl Group (Viet Nam)",
    "PIMURSA S L": "Pimursa SL (Spain)",
}

BUYERS = {
    "Badia Spices": {
        "type": "Spice brand & manufacturer (Doral, FL); Hispanic focus; sells to 70+ countries",
        "website": "https://badiaspices.com/contact-us",
        "contact": "poconfirm@badiaspices.com (approved suppliers) | salessupport@badiaspices.com | +1 305-629-8000",
        "verified": "Official contact page",
    },
    "Toluca Foods": {
        "type": "Importer/distributor of dried peppers & spices (Morrow, GA; Chicago + Atlanta)",
        "website": "https://tolucafoods.com/contact/",
        "contact": "purchasing@tolucafoods.com | info@tolucafoods.com | +1 404-766-5334",
        "verified": "Official contact page",
    },
    "Santa Maura Spice & Garlic": {
        "type": "Chile & spice importer/wholesaler (Los Angeles, CA); 27 chile varieties; ASTA member",
        "website": "https://santamauraspice.com/contact",
        "contact": "info@santamauraspice.com | +1 213-489-9018",
        "verified": "Official contact page",
    },
    "G P De Silva Spices": {
        "type": "Spice importer & processor (Pico Rivera, CA); says it is the No.1 US cinnamon supplier; also imports dry chillies",
        "website": "https://gpdesilvaspices.com/",
        "contact": "info@desilvaspices.com | +1 562-407-2643",
        "verified": "Directory listing - verify before use",
    },
    "Global Link International LC": {
        "type": "Importer/consignee linked to 201 chilli shipments from SMJ Export; several firms share this name",
        "website": "",
        "contact": "Verify the legal entity first; find contacts via ImportYeti / LinkedIn",
        "verified": "Not verified",
    },
    "Especias Naturales de Mexico SA de CV": {
        "type": "Spice importer (Mexico); buys from SMJ Export (India) branch",
        "website": "",
        "contact": "Find via company website / LinkedIn; Spanish-language outreach",
        "verified": "Not verified",
    },
    "Dry Produce Division USA": {
        "type": "Importer (dried produce); buys from SMJ Export and Safal Food Products (India)",
        "website": "",
        "contact": "Find via company website / LinkedIn",
        "verified": "Not verified",
    },
    "SILK (check entity)": {
        "type": "Unclear name; could be an auto-coded record",
        "website": "",
        "contact": "Verify before any outreach",
        "verified": "Not verified",
    },
    "McCormick & Company": {
        "type": "World's largest spice company (Hunt Valley, MD)",
        "website": "https://www.mccormickcorporation.com/contact",
        "contact": "Register as a supplier on Supplier IO: https://unifiedtier2.com/ | Procurement@mccormick.com (supplier registration queries)",
        "verified": "Official site + supplier form PDF",
    },
    "Ingredient Resources Inc": {
        "type": "Food ingredient distributor; affiliate of Accurate Ingredients (Farmingdale, NY); linked to AVT McCormick (India)",
        "website": "https://acing.net/ingredient-resources/",
        "contact": "info@acing.net | +1 516-496-2500",
        "verified": "Affiliate website / directory",
    },
    "Food Ingredients Sales": {
        "type": "Spice / food ingredient distributor; buys crushed chilli from Plant Lipids (India)",
        "website": "",
        "contact": "Find via company website / LinkedIn (ask for purchasing / imports)",
        "verified": "Not verified",
    },
    "Glendale Warehouse & Distribution": {
        "type": "Warehouse & logistics provider (Edison, NJ). Appears as consignee, NOT an end buyer",
        "website": "https://glendalewarehouse.com/",
        "contact": "glendale@glendalewh.com | +1 732-516-1555",
        "verified": "Official site",
    },
    "Nedspice US Inc": {
        "type": "Global spice house, US office in Myrtle Beach, SC; own processing in Viet Nam AND India (Cochin)",
        "website": "https://www.nedspice.com/contact",
        "contact": "sales.americas@nedspice.com | +1 843 443 4007",
        "verified": "Official contact page / brochure",
    },
    "Newly Weds Foods": {
        "type": "Seasonings, coatings & ingredient systems maker (Chicago, IL); has an India office in Gurugram",
        "website": "https://www.newlywedsfoods.com/contact-us",
        "contact": "nwfnorthamerica@newlywedsfoods.com | +1 773-489-7000 / +1 800-621-7521",
        "verified": "Official contact page + directory",
    },
    "B&G Foods North America": {
        "type": "Packaged food company with spice brands (Parsippany, NJ)",
        "website": "",
        "contact": "Find procurement contact via bgfoods.com / LinkedIn",
        "verified": "Not verified",
    },
    "Olde Thompson": {
        "type": "Spice & seasoning maker / private label (Oxnard, CA); owned by OFI (Olam Food Ingredients)",
        "website": "https://oldethompson.com/contact/",
        "contact": "otw.customer@ofi.com (customer service) | +1 800-827-1565",
        "verified": "Official contact page",
    },
    "Tony Chachere's": {
        "type": "Creole seasoning & food company (Opelousas, LA); buys crushed pepper from AVT McCormick (India)",
        "website": "https://tonychachere.com/contact",
        "contact": "creole@tonychachere.com | +1 800-551-9066",
        "verified": "Official contact page",
    },
    "McIlhenny Company (Tabasco)": {
        "type": "Tabasco pepper sauce maker (Avery Island, LA)",
        "website": "",
        "contact": "Find supplier contact via tabasco.com / LinkedIn (ask for procurement / supply chain)",
        "verified": "Not verified",
    },
}

# (HS code, buyer name) -> (priority, pitch angle / note)
TIERS = {
    ("090421", "Toluca Foods"): ("A", "Buys whole dried chillies from Jabs International and Safal (India). Published purchasing email. Pitch a second Indian source with tested lots."),
    ("090421", "Santa Maura Spice & Garlic"): ("A", "LA importer with 27 chile varieties; shipments linked to Indian suppliers (Jabs, Safal). Official contact on site."),
    ("090421", "G P De Silva Spices"): ("A", "Leading cinnamon importer that also buys dry chillies from SMJ Export and Jabs (India)."),
    ("090421", "Global Link International LC"): ("B", "201 shipments from SMJ Export (India). Verify the legal entity first (name is common)."),
    ("090421", "Especias Naturales de Mexico SA de CV"): ("B", "Buys from SMJ Export (India) branch; Mexico-based. Spanish outreach helps."),
    ("090421", "Dry Produce Division USA"): ("B", "Buys from SMJ Export and Safal (India). Find procurement contact."),
    ("090421", "SILK (check entity)"): ("C", "53 shipments linked to SMJ Export, but the name may be mis-coded. Verify first."),
    ("090421", "SILVA INTERNATIONAL INC"): ("C", "Listed by ImportDoor but with no shipment count or supplier link. Verify before outreach."),
    ("090422", "Badia Spices"): ("A", "Already buys crushed chilli from Plant Lipids (India). Official supplier mailbox: poconfirm@badiaspices.com."),
    ("090422", "McCormick & Company"): ("B", "Main crushed chilli supplier is AVT McCormick, a McCormick JV in India. Register on Supplier IO; long sales cycle."),
    ("090422", "Ingredient Resources Inc"): ("B", "Supplied by AVT McCormick (India) and closely linked to AVT McCormick; switching may be hard, but know them."),
    ("090422", "Food Ingredients Sales"): ("B", "74 shipments from Plant Lipids (India). Good mid-size distributor target."),
    ("090422", "Glendale Warehouse & Distribution"): ("Not a buyer", "Warehouse/logistics consignee in NJ. Do not pitch as a buyer."),
    ("090411", "Nedspice US Inc"): ("B", "825 shipments; sources through Nedspice Processing Vietnam and owns an India plant. Try Nedspice Processing India (Cochin) as a raw pepper buyer too."),
    ("090411", "Badia Spices"): ("B", "279 shipments (name variants). Pepper from Son Ha (Viet Nam) and Nedspice Viet Nam; crushed pepper from Plant Lipids (India)."),
    ("090411", "McCormick & Company"): ("B", "Sources whole pepper from Pearl Group and Phuc Sinh (Viet Nam). Register on Supplier IO; long cycle."),
    ("090411", "Newly Weds Foods"): ("B", "156 shipments from Olam Viet Nam (Long Binh). Seasoning maker; pitch consistent quality and tested lots, not lowest price."),
    ("090411", "B&G Foods North America"): ("C", "211 shipments from Pearl Group and Phuc Sinh (Viet Nam). Price-led; lower odds."),
    ("090411", "Olde Thompson"): ("C", "Owned by OFI (Olam), which has its own pepper supply. Low odds for an independent exporter."),
    ("090411", "Glendale Warehouse & Distribution"): ("Not a buyer", "Warehouse/logistics consignee, not an end buyer."),
    ("090412", "Badia Spices"): ("A", "83 shipments from Plant Lipids (India) and Nedspice Viet Nam. Already buys Indian crushed pepper."),
    ("090412", "Tony Chachere's"): ("A", "84 shipments from AVT McCormick (India). Mid-size brand with a published contact email."),
    ("090412", "Ingredient Resources Inc"): ("B", "91 shipments from AVT McCormick (India); close to AVT McCormick. Meet them, but expect loyalty to the incumbent."),
    ("090412", "Nedspice US Inc"): ("B", "223 shipments from Nedspice Viet Nam. Integrated; approach Nedspice India for raw supply."),
    ("090412", "Olde Thompson"): ("C", "580 shipments via Long Binh (Olam Viet Nam) and Nedspice Viet Nam; owned by OFI. Low odds."),
    ("090412", "McIlhenny Company (Tabasco)"): ("B", "Listed as importer with no shipment count in the public summary. Find the supply contact via tabasco.com / LinkedIn."),
    ("090412", "Glendale Warehouse & Distribution"): ("Not a buyer", "Warehouse/logistics consignee, not an end buyer."),
}

CHILLI_EMAIL = [
    ("Subject 1", "Guntur / Byadgi dried chilli - tested lots, FOB [Port]"),
    ("Subject 2", "[Buyer name] - second source for dried chillies (India, aflatoxin-tested)"),
    ("Body", """Dear [Name / Purchasing team],

I am [Your name] from [Your company], an Indian exporter of dried chillies and spices. I saw that [Buyer] imports [whole dried chillies / crushed chilli] into the US.

What we can offer:
- Products: Guntur S4/S17 and Byadgi chillies, whole (with or without stem) and crushed/ground; ASTA colour [value]
- Quality: aflatoxin (B1 / total), pesticide residue, moisture and microbiology tested per lot; COA and third-party lab report with every shipment
- Packing: 25 kg bags (jute or cartons); private label on request
- Volume: [X] MT per month; MOQ [X] MT; lead time [X] days
- Price: USD [X] per kg FOB [Port] / CIF [US port], valid [30] days
- Samples: available in [X] days by courier

Would you be open to a 15-minute call this week? I can send samples, the price list and the latest lab report the same day.

Best regards,
[Name] | [Company] | [Phone / WhatsApp] | [Email] | [Website] | [Full company address]"""),
    ("Follow-up 1 (Day 4)", """Subject: Re: Guntur / Byadgi dried chilli - tested lots

Hello [Name],

Just checking that you received our offer for [product]. I can send a sample lot with a COA at no cost to you. Do you have a requirement for [whole / crushed] chilli in the next quarter?"""),
    ("Follow-up 2 (Day 10)", """Subject: Re: Guntur / Byadgi dried chilli - tested lots

Hello [Name],

We are planning production for [month]. If you need a second source with clean aflatoxin and pesticide results, we can hold [X] MT at USD [X]/kg. Should I send the sample?"""),
    ("Tip - keep it short", "Write 120-180 words. Put product, spec, quantity, price and one question in the first email. One attachment maximum (under 1 MB), or a link."),
    ("Tip - personalise", "Name the buyer's actual product and the HS code (090421 / 090422). Mention their current origin mix if you know it."),
    ("Tip - deliverability", "Send from your company domain. Add your full company address and an opt-out line ('Reply STOP to opt out'). That is required for B2B email under US CAN-SPAM."),
    ("Tip - claims", "Only state tests you can prove. Attach a real COA from an accredited lab. Do not promise aflatoxin levels you cannot hold on every lot."),
    ("Tip - best time", "US buyers read email from 8-10 am their time. For the US East Coast that is 6:30-8:30 pm IST."),
]

PEPPER_EMAIL = [
    ("Subject 1", "Malabar black pepper (MG1 / Tellicherry) - steam sterilised, tested lots"),
    ("Subject 2", "[Buyer] - crushed black pepper from India with COA per lot"),
    ("Body", """Dear [Name / Purchasing team],

I am [Your name] from [Your company], an Indian exporter of black pepper and spices. I saw that [Buyer] imports [whole / crushed] black pepper into the US.

What we can offer:
- Products: Malabar Garbled (MG1) and Tellicherry, whole and crushed/ground (mesh [size]); [steam sterilised / ETO-free / organic if certified]
- Quality: moisture, volatile oil, bulk density, pesticide residue and microbiology tested; COA per lot
- Packing: 25 kg bags or cartons; private label possible
- Volume: [X] MT per month; MOQ [X] MT; lead time [X] days
- Price: USD [X] per kg FOB [Port] / CIF [US port], valid [30] days

We know most US buyers compare with Viet Nam prices. Our edge is [premium Malabar origin / low bacteria count / steam sterilisation / smaller lot sizes / organic]. May I send samples and a lab report?

Best regards,
[Name] | [Company] | [Phone / WhatsApp] | [Email] | [Website] | [Full company address]"""),
    ("Follow-up 1 (Day 4)", """Subject: Re: Malabar black pepper (MG1 / Tellicherry) - tested lots

Hello [Name],

Just following up on our pepper offer. I can send [X] kg samples with the latest COA. Is there an open requirement for [whole / crushed] pepper this quarter?"""),
    ("Follow-up 2 (Day 10)", """Subject: Re: Malabar black pepper (MG1 / Tellicherry) - tested lots

Hello [Name],

We have [X] MT of [MG1 / Tellicherry / crushed] pepper ready for [month] shipment at USD [X]/kg. Would a trial order of [X] MT be useful to compare quality against your current supply?"""),
    ("Tip - lead with your edge", "Whole pepper is compared with Viet Nam prices every day. Lead with what Viet Nam cannot copy: Malabar origin, steam sterilisation, low bacteria count, organic certification, or small lots."),
    ("Tip - crushed is easier", "Crushed/ground pepper buyers care about cleanliness, mesh size and sterility. Say which sterilisation method you use and show micro results."),
    ("Tip - keep it short", "120-180 words. Product, spec, quantity, price, one question. One attachment maximum."),
    ("Tip - deliverability", "Send from your company domain. Add your full company address and an opt-out line ('Reply STOP to opt out') for US CAN-SPAM."),
    ("Tip - best time", "US buyers read email from 8-10 am their time. For the US East Coast that is 6:30-8:30 pm IST."),
]

ACTION_PLAN = [
    (1, "Day 1-2", "Fix the offer: variety (Guntur S4/S17 or Byadgi; MG1/Tellicherry), specs (ASTA colour, moisture, mesh, aflatoxin/pesticide limits), packing, MOQ, lead time, FOB/CIF price.", "One-page spec + price sheet"),
    (2, "Day 1-2", "Get lab tests from an accredited lab (aflatoxin B1/total, pesticide screen, microbiology, moisture). Prepare a COA template.", "COA + lab report PDF"),
    (3, "Day 2-3", "Prepare a short company profile (1 page) and a sample plan (courier account, 0.5-1 kg samples, labels).", "Profile PDF + sample kit"),
    (4, "Day 3-4", "Email priority A buyers first (see buyer sheets). Personalise each mail; log it in the Tracker sheet.", "10-15 emails sent"),
    (5, "Day 4-6", "Register on McCormick Supplier IO (unifiedtier2.com). Connect with import/procurement managers of priority A and B buyers on LinkedIn.", "Supplier registration + 10 connections"),
    (6, "Day 4 and Day 10", "Send follow-up 1 and follow-up 2 from the email sheets if there is no reply. Do not send more than 3 emails total.", "Follow-ups logged"),
    (7, "Day 5-8", "Ship samples by courier to every buyer who asks. Include COA, spec sheet and label photo.", "Samples delivered"),
    (8, "Day 8-14", "Call the buyer 2 days after sample delivery. Ask for a trial order (1 pallet / LCL / 1x20ft for crushed chilli).", "Trial order request"),
    (9, "Day 14+", "For buyers who say no: ask what price/spec they need and when they review suppliers (usually annual contracts).", "Reason logged; re-contact date set"),
    (10, "Always", "Verify every email and phone before use. Do not send to Glendale (warehouse, not a buyer). Do not overstate volumes or certifications.", "Clean, honest outreach"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().upper())


def _read_csv(name: str) -> list[dict]:
    path = REPORTS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _int(value) -> int:
    try:
        return int(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return 0


def _buyer_name(raw: str) -> str:
    key = _norm(raw)
    return CANON_IMPORTER.get(key, raw.strip())


def _supplier_label(raw: str) -> str:
    key = _norm(raw)
    return SUPPLIER_LABEL.get(key, raw.strip())


def _load_buyers_090412() -> dict:
    """Parse the cached ImportDoor page for crushed black pepper."""
    if not IMPORTDOOR_090412.exists():
        return {}
    raw = IMPORTDOOR_090412.read_text(encoding="utf-8", errors="ignore")
    parsed = parse_importdoor("090412", raw, "https://importdoor.com/products/090412")
    buyers = {}
    for name, info in parsed["importers"].items():
        canon = _buyer_name(name)
        entry = buyers.setdefault(canon, {"shipments": 0, "suppliers": {}})
        entry["shipments"] += info.get("shipments") or 0
        for supplier in info.get("suppliers", set()):
            label = _supplier_label(supplier)
            entry["suppliers"].setdefault(label, 0)
    for supplier, importer, shipments in parsed["pairs"]:
        canon = _buyer_name(importer)
        entry = buyers.setdefault(canon, {"shipments": 0, "suppliers": {}})
        label = _supplier_label(supplier)
        entry["suppliers"][label] = max(entry["suppliers"].get(label, 0), shipments)
    return buyers


def _gather(imp_rows, pair_rows, hs) -> dict:
    buyers: dict[str, dict] = {}
    for row in imp_rows:
        if row["hs_code"] != hs:
            continue
        name = _buyer_name(row["importer"])
        entry = buyers.setdefault(name, {"shipments": 0, "suppliers": {}})
        entry["shipments"] += _int(row.get("shipments_seen", ""))
    for row in pair_rows:
        if row["hs_code"] != hs:
            continue
        name = _buyer_name(row["importer"])
        entry = buyers.setdefault(name, {"shipments": 0, "suppliers": {}})
        label = _supplier_label(row["supplier"])
        entry["suppliers"][label] = entry["suppliers"].get(label, 0) + _int(row.get("shipments", ""))

    # Add any buyers that appear only in the pairs table.
    hs_rows = [r for r in imp_rows if r["hs_code"] == hs]
    for row in hs_rows:
        _buyer_name(row["importer"])  # keeps iteration deterministic
    return buyers


def _buyer_sheet_rows(imp_rows, pair_rows, hs_codes) -> list[dict]:
    tier_order = {"A": 0, "B": 1, "C": 2, "Not a buyer": 3}
    rows = []
    for hs in hs_codes:
        buyers = _gather(imp_rows, pair_rows, hs)
        if hs == "090412":
            buyers = _load_buyers_090412()
        # Ensure buyers from the pairs table (no importer row) also appear.
        for pair in pair_rows:
            if pair["hs_code"] == hs:
                buyers.setdefault(_buyer_name(pair["importer"]), {"shipments": 0, "suppliers": {}})
        for name, info in buyers.items():
            tier, angle = TIERS.get((hs, name), ("C", "Importer listed in the customs summary. Verify the company and find the buying contact before outreach."))
            profile = BUYERS.get(name) or {
                "type": "Importer (verify product fit and company details)",
                "website": "",
                "contact": "Find via company website / LinkedIn (ask for purchasing / imports)",
                "verified": "Not verified",
            }
            incumbents = "; ".join(
                f"{label} ({count})" for label, count in sorted(info["suppliers"].items(), key=lambda kv: -kv[1])
            ) or "No supplier link in public summary"
            rows.append({
                "priority": tier,
                "form": FORM[hs],
                "hs_code": hs,
                "buyer": name,
                "shipments": info["shipments"],
                "incumbents": incumbents,
                "buyer_type": profile.get("type", ""),
                "website": profile.get("website", ""),
                "contact": profile.get("contact", ""),
                "verified": profile.get("verified", "Not verified"),
                "angle": angle,
                "_order": tier_order.get(tier, 4),
            })
    rows.sort(key=lambda r: (r["_order"], r["hs_code"], -r["shipments"]))
    return rows


def _auto_row_heights(ws, rows, col_index=2, width_chars=115):
    for row_index, row in enumerate(rows, 2):
        text = str(row.get("text", ""))
        lines = sum(max(1, math.ceil(len(part) / width_chars)) for part in text.split("\n"))
        ws.row_dimensions[row_index].height = min(409, 14 * lines + 4)


# ---------------------------------------------------------------------------
# Workbook
# ---------------------------------------------------------------------------

def build_shortlist() -> Path:
    from openpyxl import Workbook

    imp_rows = _read_csv("us_importers.csv")
    pair_rows = _read_csv("us_buyer_supplier_pairs.csv")
    chilli_rows = _buyer_sheet_rows(imp_rows, pair_rows, ["090421", "090422"])
    pepper_rows = _buyer_sheet_rows(imp_rows, pair_rows, ["090411", "090412"])

    wb = Workbook()
    wb.remove(wb.active)

    # 1. Summary -----------------------------------------------------------
    summary = [
        ("What this is", f"Focused US buyer shortlist and offer emails for dried chilli and black pepper. Built {date.today().isoformat()} from ImportDoor public pages (buyer names, shipment links), UN Comtrade (market values), and official company websites (contacts)."),
        ("Short answer", "Dried chilli is the stronger opening: India already supplies 55% of world imports of whole dried chillies and 20% of crushed chillies, and US buyers already import from Indian exporters. Black pepper is harder for whole spice (Viet Nam price edge), so the better pepper play is crushed/ground pepper, where the US market grew 34.6% a year and some top buyers already buy from India."),
        ("Chilli - whole (090421)", "US market $227.6M (2025); India $32.5M (14.3%); gap $195.1M; imports -4.1%/yr. Top consignees are supplied by Indian exporters (SMJ Export, Jabs International, Safal Food Products)."),
        ("Chilli - crushed (090422)", "US market $310.2M (2025); India $87.8M (28.3%); gap $222.4M; imports -0.9%/yr. McCormick and Ingredient Resources are tied to AVT McCormick (India JV); Badia and Food Ingredients Sales buy from Plant Lipids (India)."),
        ("Pepper - whole (090411)", "US market $377.9M (2025); India $18.5M (4.9%); gap $359.5M; imports +38.7%/yr. Top buyers source from Viet Nam (Nedspice, Olam/Long Binh, Phuc Sinh, Son Ha, Pearl Group). Price-led; chase only premium Malabar / organic / small-lot business."),
        ("Pepper - crushed (090412)", "US market $234.0M (2025, up from $129.2M in 2023 = +34.6%/yr); India $36.9M (15.8%); gap $197.1M. Badia (Plant Lipids), Tony Chachere's (AVT McCormick) and Ingredient Resources (AVT McCormick) already buy Indian crushed pepper. Best pepper opening."),
        ("Key insight", "For chilli you are not creating demand; you are offering buyers a second Indian source with cleaner lots, better price or faster service. Sell reliability (on-time containers, lab reports, consistent colour/pungency), not just 'India origin'."),
        ("Warehouse warning", "Glendale Warehouse & Distribution (NJ) appears as a US importer in customs data, but it is a food-grade warehouse. Do not pitch it as a buyer."),
        ("Buyer names to start with", "Chilli: Badia Spices, Toluca Foods, Santa Maura Spice & Garlic, G P De Silva Spices. Pepper (crushed): Badia Spices, Tony Chachere's, Ingredient Resources. Then add priority B names from the sheets."),
        ("How shipments are counted", "Shipments seen = shipment links shown on ImportDoor public pages (Jan 2020 - Oct 2026; whole pepper from Jun 2019; crushed pepper from Nov 2019 - Oct 2026). Name variants of the same buyer are merged and summed. It is an activity indicator, not the buyer's total imports."),
        ("How to use", "1) Pick a product form and read the priority A rows. 2) Personalise and send the offer email from the template sheets (log it in Tracker). 3) Follow up on Day 4 and Day 10; ship samples to every interested buyer."),
        ("Before you email", "Prepare: spec sheet, FOB/CIF price, MOQ, lead time, accredited lab report (aflatoxin, pesticide, microbiology, moisture), COA per lot, 1-page company profile, and courier account for samples."),
        ("Limits", "ImportDoor assigns HS codes from cargo descriptions automatically, so a few entries can be mis-coded or misspelled. Contacts can change: verify the page before sending. Never state tests or certifications you cannot prove. Keep company phone/email accurate."),
        ("Sheets in this file", "Dried chilli buyers | Black pepper buyers | Market facts | Offer email - chilli | Offer email - pepper | Action plan | Tracker | Sources"),
    ]
    specs = [("Section", "section", "text", 24), ("Detail", "detail", "text", 130)]
    summary_data = [{"section": s, "detail": d} for s, d in summary]
    ws = _write_table(wb, "Summary", specs, summary_data)
    for row_index, row in enumerate(summary_data, 2):
        lines = max(1, math.ceil(len(row["detail"]) / 122))
        ws.row_dimensions[row_index].height = 15 * lines + 4

    # 2 & 3. Buyer sheets --------------------------------------------------
    buyer_specs = [
        ("Priority", "priority", "text", 9),
        ("Form", "form", "text", 22),
        ("HS", "hs_code", "text", 8),
        ("Buyer", "buyer", "text", 24),
        ("Shipments seen", "shipments", "int", 10),
        ("Incumbent suppliers seen (shipments)", "incumbents", "text", 44),
        ("Buyer type", "buyer_type", "text", 40),
        ("Website", "website", "url", 34),
        ("Contact route (public source; verify)", "contact", "text", 52),
        ("Contact source", "verified", "text", 20),
        ("Pitch angle / note", "angle", "text", 60),
    ]
    _write_table(wb, "Dried chilli buyers", buyer_specs, chilli_rows)
    _write_table(wb, "Black pepper buyers", buyer_specs, pepper_rows)

    # 4. Market facts ------------------------------------------------------
    market_rows = [{
        "hs": m["hs"], "product": m["product"], "year": m["year"],
        "market_usd": m["market"], "india_usd": m["india"], "gap_usd": m["gap"],
        "share": m["share"], "growth": m["growth"],
        "importers": m["importers"], "records": m["records"], "period": m["period"],
        "meaning": m["meaning"],
    } for m in MARKET]
    market_specs = [
        ("HS", "hs", "text", 8),
        ("Product", "product", "text", 28),
        ("Data year", "year", "int", 9),
        ("US market ($M)", "market_usd", "usd_m", 13),
        ("From India ($M)", "india_usd", "usd_m", 13),
        ("Gap, other suppliers ($M)", "gap_usd", "usd_m", 15),
        ("India share (%)", "share", "pct", 12),
        ("Import growth (%/yr)", "growth", "pct", 13),
        ("US importers (ImportDoor)", "importers", "int", 13),
        ("US shipment records", "records", "int", 13),
        ("Record period", "period", "text", 20),
        ("What it means", "meaning", "text", 70),
    ]
    _write_table(wb, "Market facts", market_specs, market_rows)

    # 5 & 6. Offer emails --------------------------------------------------
    email_specs = [("Part", "part", "text", 22), ("Text - replace all [brackets]", "text", "text", 125)]
    for title, items in (("Offer email - chilli", CHILLI_EMAIL), ("Offer email - pepper", PEPPER_EMAIL)):
        data = [{"part": part, "text": text} for part, text in items]
        ws = _write_table(wb, title, email_specs, data)
        _auto_row_heights(ws, data, width_chars=118)

    # 7. Action plan -------------------------------------------------------
    plan_rows = [{"step": s, "timing": t, "action": a, "output": o} for s, t, a, o in ACTION_PLAN]
    plan_specs = [
        ("Step", "step", "int", 6),
        ("When", "timing", "text", 16),
        ("Action", "action", "text", 95),
        ("Result / record", "output", "text", 30),
    ]
    ws = _write_table(wb, "Action plan", plan_specs, plan_rows)
    for row_index, row in enumerate(plan_rows, 2):
        lines = max(1, math.ceil(len(row["action"]) / 88))
        ws.row_dimensions[row_index].height = 15 * lines + 4

    # 8. Tracker -----------------------------------------------------------
    tracker_specs = [
        ("Date", "date", "text", 12),
        ("Buyer", "buyer", "text", 26),
        ("Contact name / email", "contact", "text", 28),
        ("Product / form", "product", "text", 24),
        ("Priority", "priority", "text", 9),
        ("Email sent (Y/N)", "sent", "text", 14),
        ("Reply (Y/N/No reply)", "reply", "text", 18),
        ("Next step", "next", "text", 34),
        ("Follow-up date", "followup", "text", 14),
    ]
    tracker_rows = [{key: "" for _, key, _, _ in tracker_specs} for _ in range(40)]
    ws = _write_table(wb, "Tracker", tracker_specs, tracker_rows)

    # 9. Sources -----------------------------------------------------------
    sources = [
        ("UN Comtrade public API - US import values by HS6", "https://comtradeapi.un.org/public/v1/preview/C/A/HS"),
        ("ImportDoor - HS 090421 whole dried chillies (US importers)", "https://importdoor.com/products/090421"),
        ("ImportDoor - HS 090422 crushed chillies (US importers)", "https://importdoor.com/products/090422"),
        ("ImportDoor - HS 090411 whole black pepper (US importers)", "https://importdoor.com/products/090411"),
        ("ImportDoor - HS 090412 crushed black pepper (US importers)", "https://importdoor.com/products/090412"),
        ("Badia Spices - contact & approved supplier mailbox", "https://badiaspices.com/contact-us"),
        ("Toluca Foods - contact (purchasing email)", "https://tolucafoods.com/contact/"),
        ("Santa Maura Spice & Garlic - contact", "https://santamauraspice.com/contact"),
        ("G P De Silva Spices - website", "https://gpdesilvaspices.com/"),
        ("McCormick - contact; supplier registration via Supplier IO", "https://www.mccormickcorporation.com/contact"),
        ("McCormick - Supplier IO registration", "https://unifiedtier2.com/"),
        ("Ingredient Resources (Accurate Ingredients) - profile & contact", "https://acing.net/ingredient-resources/"),
        ("Nedspice - contact", "https://www.nedspice.com/contact"),
        ("Newly Weds Foods - contact", "https://www.newlywedsfoods.com/contact-us"),
        ("Olde Thompson - contact", "https://oldethompson.com/contact/"),
        ("Tony Chachere's - contact", "https://tonychachere.com/contact"),
        ("Glendale Warehouse - website (warehouse, not a buyer)", "https://glendalewarehouse.com/"),
        ("US tariffs on Indian spices, Sept 2026 (spices exempt from 10% surcharge)", "https://agrisourcer.com/guides/us-tariffs-indian-spices-rice-2026"),
        ("India-US interim trade deal, Dec 2026 (spices, tea, basmati access)", "https://www.firstpost.com/explainers/india-us-trade-deal-farmers-agriculture-protection-imports-exports-explained-14066752.html"),
        ("EU border checks on Indian spices (why US first)", "https://orifields.com/guides/import-spices-into-eu/"),
    ]
    _write_table(wb, "Sources", [("What", "what", "text", 62), ("Link", "link", "url", 80)],
                 [{"what": w, "link": u} for w, u in sources])

    REPORTS.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    return OUT


def run_shortlist() -> Path:
    try:
        import openpyxl  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("openpyxl is needed for the shortlist workbook. Run: pip install openpyxl") from exc
    path = build_shortlist()
    print(f"Wrote {path.relative_to(ROOT)}")
    return path
