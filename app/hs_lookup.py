"""Match a free-text product name to HS 6-digit codes.

Uses the official UN Comtrade HS reference list (downloaded once and cached in
data/cache/hs_codes.json) plus a curated alias list for common export products.
No API key is needed.
"""

from __future__ import annotations

import json
import math
import re
import threading
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
HS_CACHE = CACHE_DIR / "hs_codes.json"
HS_URL = "https://comtradeapi.un.org/files/v1/app/reference/HS.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ExportLead/1.0; HS lookup)"}

CACHE_MAX_AGE_DAYS = 365

# Product -> HS codes. Longer phrases win over shorter ones (for example
# "leather handbags" over "handbags"). Codes are checked against the official
# HS list at load time, so an obsolete code is dropped instead of shown.
ALIASES: dict[str, list[str]] = {
    # Spices, tea, coffee
    "turmeric": ["091030"], "haldi": ["091030"],
    "dried chilli": ["090421", "090422"], "red chilli": ["090421", "090422"],
    "chilli": ["090421", "090422"], "chili": ["090421", "090422"],
    "chilli powder": ["090422"], "red pepper": ["090421", "090422"],
    "black pepper": ["090411", "090412"], "pepper": ["090411", "090412"],
    "pepper powder": ["090412"], "cumin": ["090931"], "jeera": ["090931"],
    "coriander": ["090921", "090922"], "dhania": ["090921", "090922"],
    "fennel": ["090961"], "fenugreek": ["091099"], "methi": ["091099"],
    "cardamom": ["090831"], "cinnamon": ["090611", "090620"], "cloves": ["090710"],
    "nutmeg": ["090811"], "ginger": ["091011", "091012"], "garlic": ["070320"],
    "saffron": ["091020"], "vanilla": ["090510"], "spice mixture": ["091091"],
    "masala": ["091091"], "curry powder": ["091091"], "spices": ["091099", "091091", "091030"],
    "black tea": ["090230", "090240"], "tea": ["090230", "090240"],
    "green tea": ["090210", "090220"], "coffee": ["090121", "090111"],
    "instant coffee": ["210111"],
    # Food and agriculture
    "basmati rice": ["100630"], "rice": ["100630"], "wheat": ["100199"], "sugar": ["170199"],
    "honey": ["040900"], "cashew": ["080132", "080131"], "almond": ["080212"],
    "sesame": ["120740"], "sesame seeds": ["120740"], "peanut": ["120242"],
    "groundnut": ["120242"], "mango": ["080450"], "banana": ["080390"],
    "onion": ["070310"], "potato": ["070190"], "tomato": ["070200"],
    "grapes": ["080610"], "apple": ["080810"], "orange": ["080510"],
    "pomegranate": ["081090"], "lemon": ["080550"], "coconut": ["080119"],
    "lentils": ["071340"], "chickpea": ["071320"], "pulses": ["071390"],
    "soybean": ["120190"], "maize": ["100590"], "corn": ["100590"],
    "flour": ["110100"], "biscuits": ["190531"], "snacks": ["190590"],
    "chocolate": ["180690"], "pickle": ["200599"], "sauce": ["210390"],
    "milk powder": ["040221"], "cheese": ["040690"], "butter": ["040510"],
    "ghee": ["040590"], "egg": ["040721"], "fish": ["030289"],
    "shrimp": ["030617"], "prawn": ["030617"], "chicken": ["020714"],
    "buffalo meat": ["020230"], "meat": ["020230"], "pet food": ["230910"],
    "animal feed": ["230990"], "psyllium": ["121190"], "herbs": ["121190"],
    # Textiles, garments, leather
    "cotton towels": ["630260"], "terry towels": ["630260"], "towels": ["630260"],
    "bedsheets": ["630221"], "bed linen": ["630221"], "curtains": ["630312"],
    "carpets": ["570110"], "rugs": ["570110"], "t-shirts": ["610910"],
    "tshirt": ["610910"], "shirts": ["620520"], "trousers": ["620342"],
    "dresses": ["620443"], "jackets": ["620193"], "sweaters": ["611011"],
    "socks": ["611595"], "underwear": ["610821"], "saree": ["540710"],
    "sari": ["540710"], "scarves": ["621410"], "gloves": ["420329"],
    "garments": ["610910", "620342", "620520"], "apparel": ["610910", "620342"],
    "clothing": ["610910", "620342"], "cotton yarn": ["520512"], "yarn": ["520512"],
    "cotton": ["520100"], "fabric": ["520811"], "textile": ["630790"],
    "silk": ["500720"], "wool": ["510111"], "leather": ["410411"],
    "leather handbags": ["420221"], "handbags": ["420221", "420222"],
    "leather bags": ["420221"], "backpacks": ["420292"], "suitcases": ["420212"],
    "wallets": ["420231"], "belts": ["420330"], "shoes": ["640399"],
    "footwear": ["640399"], "leather gloves": ["420329"], "safety gloves": ["420329"],
    # Home, construction, crafts
    "ceramic tiles": ["690721", "690722", "690723", "690740"], "tiles": ["690721", "690722", "690723"],
    "sanitaryware": ["691010"], "ceramic sinks": ["691010"], "glass": ["700510"],
    "mirrors": ["700991"], "granite": ["251611"], "marble": ["251512"],
    "cement": ["252329"], "wooden furniture": ["940360"], "furniture": ["940360"],
    "chairs": ["940161"], "seats": ["940161"], "mattresses": ["940421"],
    "handicrafts": ["970300", "442199"], "brass articles": ["741810"], "copper articles": ["741810"],
    "candles": ["340600"], "incense": ["330741"], "brooms": ["960310"],
    "umbrellas": ["660199"], "toys": ["950300"], "sports goods": ["950699"],
    "musical instruments": ["920290"], "pens": ["960810"], "stationery": ["960810"],
    # Chemicals, plastics, paper
    "cosmetics": ["330499"], "skincare": ["330499"], "shampoo": ["330510"],
    "soap": ["340111"], "detergent": ["340250"], "toothpaste": ["330610"],
    "perfume": ["330300"], "paints": ["320910"], "varnish": ["320990"],
    "dyes": ["320416"], "pigments": ["320417"], "fertilizers": ["310520"],
    "pesticides": ["380891"], "citric acid": ["291814"], "polyethylene": ["390110"],
    "polypropylene": ["390210"], "pvc": ["390410"], "plastic articles": ["392690"],
    "plastic bags": ["392329"], "packaging bags": ["392329"], "paper": ["481019"],
    "cardboard boxes": ["481910"], "books": ["490199"], "rubber": ["400110"],
    "tyres": ["401110"], "tires": ["401110"],
    # Engineering and auto
    "solar panels": ["854143"], "solar panel": ["854143"], "solar": ["854143", "854142"],
    "solar cells": ["854142"], "photovoltaic": ["854143", "854142"],
    "lithium batteries": ["850760"], "batteries": ["850760", "850710"],
    "transformers": ["850440"], "electric motors": ["850152"], "motors": ["850152"],
    "cables": ["854449"], "switchgear": ["853650"], "led lights": ["940542"],
    "led": ["940542"], "fans": ["841451"], "air conditioners": ["841510"],
    "refrigerators": ["841810"], "fridge": ["841810"], "washing machines": ["845011"],
    "pumps": ["841370"], "compressors": ["841480"], "valves": ["848180"],
    "copper valves": ["848180"], "pipes": ["730630"], "steel pipes": ["730630"],
    "steel": ["721420", "720851"], "aluminium": ["760110"], "copper": ["740811"],
    "iron": ["732690"], "hand tools": ["820559"], "tools": ["820559"],
    "cutlery": ["821599"], "locks": ["830110"], "nails": ["731700"],
    "screws": ["731815"], "bolts": ["731815"], "chains": ["731511"],
    "springs": ["732020"], "ball bearings": ["848210"], "bearings": ["848210"],
    "engines": ["840820"], "tractors": ["870193"], "cars": ["870323"],
    "motorcycles": ["871120"], "bicycles": ["871200"], "auto parts": ["870899"],
    # Pharma, jewellery
    "medicines": ["300490"], "pharmaceuticals": ["300490"], "bandages": ["300590"],
    "surgical instruments": ["901890"], "jewellery": ["711319", "711790"],
    "jewelry": ["711319", "711790"], "gold jewellery": ["711319"],
    "silver jewellery": ["711311"], "imitation jewellery": ["711790"],
    "diamonds": ["710231"],
}

SYNONYMS = {
    "solar": ["photovoltaic"],
    "panel": ["module", "cell", "photovoltaic"],
    "handbag": ["bag", "case"],
    "towel": ["terry"],
    "tile": ["ceramic"],
    "valve": ["tap", "cock"],
    "tyre": ["tire"],
    "tire": ["tyre"],
    "screw": ["bolt"],
    "bolt": ["screw"],
    "tv": ["television"],
    "laptop": ["portable", "computer"],
    "phone": ["telephone", "smartphone"],
    "fridge": ["refrigerator"],
    "bike": ["bicycle", "motorcycle"],
    "fan": ["ventilator"],
    "pump": ["compressor"],
    "shirt": ["t-shirt", "garment"],
    "pickle": ["preserved", "vegetable"],
}

STOP_WORDS = {
    "a", "an", "and", "or", "of", "the", "for", "with", "without", "in", "on", "to",
    "from", "by", "raw", "dried", "fresh", "other", "others", "etc", "product",
    "products", "item", "items", "export", "exporting", "import", "importing",
}


def _stem(word: str) -> str:
    word = word.lower().strip()
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("ses"):
        return word[:-2]
    if len(word) > 3 and word.endswith("es"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s"):
        return word[:-1]
    return word


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def _clean_desc(text: str, hs: str) -> str:
    desc = str(text or "").strip()
    desc = re.sub(r"^\s*\d{6}\s*[-:]?\s*", "", desc)
    desc = re.sub(r"^[-\s]+", "", desc)
    desc = re.sub(r"\s+", " ", desc).strip(" .;:-")
    if not desc:
        desc = hs
    return desc[:1].upper() + desc[1:]


class HSIndex:
    """Lazy-loaded HS code index with cached official descriptions."""

    def __init__(self, cache_path: Path | str = HS_CACHE):
        self.cache_path = Path(cache_path)
        self._lock = threading.Lock()
        self._rows: list[dict] = []
        self._by_hs: dict[str, dict] = {}
        self._df: dict[str, int] = {}
        self._alias_stems = [
            (key, _words(key), codes)
            for key, codes in ALIASES.items()
        ]
        self._loaded = False

    # -- loading ----------------------------------------------------------

    def _read_cache(self) -> list[dict] | None:
        if not self.cache_path.exists():
            return None
        try:
            payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
            updated = datetime.fromisoformat(payload.get("updated_at", ""))
            age_days = (datetime.now() - updated).total_seconds() / 86400
            if age_days > CACHE_MAX_AGE_DAYS:
                return None
            rows = payload.get("rows") or []
            if len(rows) < 1000:
                return None
            return rows
        except (OSError, ValueError, TypeError):
            return None

    def _download(self) -> list[dict]:
        req = urllib.request.Request(HS_URL, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8", "replace"))
        rows: list[dict] = []
        seen: set[str] = set()
        for item in payload.get("results", []):
            code = str(item.get("id", "")).strip()
            if len(code) != 6 or not code.isdigit() or code in seen:
                continue
            if str(item.get("isLeaf", "1")) == "0":
                continue
            desc = _clean_desc(item.get("text", ""), code)
            if not desc or desc == code:
                continue
            seen.add(code)
            rows.append({"hs": code, "desc": desc})
        if len(rows) < 1000:
            raise RuntimeError("The HS reference list from UN Comtrade was empty or incomplete.")
        rows.sort(key=lambda r: r["hs"])
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.cache_path.with_name(self.cache_path.name + ".tmp")
        temp.write_text(
            json.dumps({
                "source": HS_URL,
                "updated_at": datetime.now().isoformat(timespec="seconds"),
                "rows": rows,
            }, ensure_ascii=False),
            encoding="utf-8",
        )
        temp.replace(self.cache_path)
        return rows

    def _ensure(self) -> None:
        if self._loaded:
            return
        with self._lock:
            if self._loaded:
                return
            rows = self._read_cache()
            if rows is None:
                try:
                    rows = self._download()
                except Exception:
                    # Fall back to an old cache if the download fails.
                    if self.cache_path.exists():
                        try:
                            rows = json.loads(self.cache_path.read_text(encoding="utf-8")).get("rows") or []
                        except (OSError, ValueError):
                            rows = []
                    if not rows:
                        raise
            # Keep real product chapters only (HS 01-97); drop the special 999999 row.
            rows = [
                row for row in rows
                if isinstance(row.get("hs"), str) and len(row["hs"]) == 6 and row["hs"].isdigit()
                and row["hs"][:2] not in ("98", "99")
            ]
            self._rows = rows
            self._by_hs = {row["hs"]: row for row in rows}
            df: dict[str, int] = {}
            for row in rows:
                row["_stems"] = {_stem(w) for w in _words(row["desc"])}
                row["_text"] = row["desc"].lower()
                for stem in row["_stems"]:
                    df[stem] = df.get(stem, 0) + 1
            self._df = df
            self._loaded = True

    # -- public API -------------------------------------------------------

    def describe(self, hs: str) -> str:
        self._ensure()
        row = self._by_hs.get(str(hs))
        return row["desc"] if row else ""

    def search(self, query: str, limit: int = 5) -> list[dict]:
        self._ensure()
        q = " ".join(_words(query))
        if not q:
            return []

        scores: dict[str, dict] = {}

        def add(hs: str, score: float, reason: str) -> None:
            if hs not in self._by_hs:
                return
            current = scores.get(hs)
            if current is None or score > current["score"]:
                scores[hs] = {
                    "hs": hs,
                    "desc": self._by_hs[hs]["desc"],
                    "score": round(float(score), 2),
                    "reason": reason,
                }

        # An explicit 6-digit code in the text wins.
        explicit = re.search(r"\b(\d{6})\b", query or "")
        if explicit and explicit.group(1) in self._by_hs:
            add(explicit.group(1), 1000.0, "HS code entered")

        q_words = _words(q)
        q_stems = {_stem(w) for w in q_words}
        # Curated aliases: all words of an alias must appear in the query.
        alias_hits = []
        for key, key_words, codes in self._alias_stems:
            if not key_words:
                continue
            key_stems = {_stem(w) for w in key_words}
            if not key_stems.issubset(q_stems):
                continue
            coverage = len(key_stems) / max(1, len(q_stems))
            exact = 1.0 if key == q else 0.0
            rank = (len(key_stems) * 10.0) + coverage * 8.0 + exact * 30.0 + len(key) * 0.05
            alias_hits.append((rank, key, codes))
        alias_hits.sort(key=lambda item: -item[0])
        for rank, _key, codes in alias_hits[:6]:
            for position, code in enumerate(codes):
                add(code, 60.0 + rank - position * 2.0, "Common product match")

        # Lexical search over official HS descriptions.
        meaningful = [w for w in q_words if w not in STOP_WORDS and len(w) >= 2]
        if not meaningful:
            meaningful = [w for w in q_words if len(w) >= 2]
        total = len(self._rows) + 1
        max_idf = math.log(total) + 1.0
        weights: dict[str, float] = {}
        phrase = " ".join(q_words)
        for row in self._rows:
            text = row["_text"]
            stems = row["_stems"]
            score = 0.0
            weight_total = 0.0
            for word in meaningful:
                variants = {_stem(word), word}
                variants.update(_stem(v) for v in SYNONYMS.get(_stem(word), []))
                variants.update(_stem(v) for v in SYNONYMS.get(word, []))
                # Weight rare words more than generic words like "parts".
                base_idf = self._df.get(_stem(word), 0)
                word_weight = math.log(total / (base_idf + 1)) + 1.0
                weight_total += word_weight
                best = 0.0
                for variant in variants:
                    if len(variant) < 2:
                        continue
                    if variant in stems:
                        best = max(best, 1.0)
                    elif len(variant) >= 5 and variant in text:
                        best = max(best, 0.78)
                    elif len(variant) >= 4 and any(w.startswith(variant) for w in stems):
                        best = max(best, 0.65)
                score += word_weight * best
            if weight_total <= 0 or score <= 0:
                continue
            lexical = 6.0 * (score / weight_total)
            # A multi-word query that appears as a phrase gets a bonus.
            if len(q_words) >= 2 and phrase in text:
                lexical += 2.5
            if lexical > 0.6:
                add(row["hs"], lexical, "HS description match")

        return sorted(scores.values(), key=lambda c: (-c["score"], c["hs"]))[:limit]


_DEFAULT_INDEX: HSIndex | None = None


def get_hs_index() -> HSIndex:
    global _DEFAULT_INDEX
    if _DEFAULT_INDEX is None:
        _DEFAULT_INDEX = HSIndex()
    return _DEFAULT_INDEX
