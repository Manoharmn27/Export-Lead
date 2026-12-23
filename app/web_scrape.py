"""Live web scraping helpers for ExportLead.

Only public pages are read: ImportDoor product pages and company websites.
The code identifies itself as a normal browser, uses short timeouts, caps page
size, caches results and never tries to bypass logins or CAPTCHAs.
"""

from __future__ import annotations

import gzip
import hashlib
import html
import json
import os
import re
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
WEB_CACHE_DIR = CACHE_DIR / "web_pages"
CONTACT_CACHE_PATH = CACHE_DIR / "contacts.json"

IMPORTDOOR_URL = "https://importdoor.com/products/{hs}"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(
    r"(?:\+?1[\s.\-]?)?(?:\(?\d{3}\)?[\s.\-]\d{3}[\s.\-]\d{4}\b|\+\d{1,3}[\s.\-]?\d{2,4}[\s.\-]?\d{2,4}[\s.\-]?\d{2,4})"
)

LEGAL_TOKENS = {
    "llc", "inc", "incorporated", "corp", "corporation", "ltd", "limited", "co",
    "company", "lp", "llp", "plc", "pvt", "gmbh", "ag", "sa", "sas", "sl", "bv",
    "nv", "pte", "group",
}
GENERIC_TOKENS = {
    "the", "of", "and", "for", "usa", "us", "america", "americas", "american",
    "international", "intl", "global", "holdings", "imports", "import", "trading",
    "enterprises", "enterprise", "industries", "industrial", "supply", "supplies",
    "distribution", "distributors", "wholesale", "products", "brands", "company",
}
# Very common words are too weak to identify a company from a domain alone.
WEAK_TOKENS = {
    "studio", "tile", "tiles", "shop", "store", "stores", "food", "foods", "spice",
    "spices", "home", "house", "mart", "market", "world", "direct", "express",
    "line", "lines", "center", "centre", "works", "tech", "technology", "solutions",
    "solution", "systems", "services", "service", "materials", "stone", "granite",
    "marble", "warehouse", "warehousing", "logistics", "shipping", "freight",
    "trade", "trades", "sales", "online", "digital", "media", "design", "designs",
    "natural", "organics", "organic", "fresh", "best", "quality", "premium",
    "united", "national", "pacific", "atlantic", "eastern", "western", "northern",
    "southern", "central", "first", "prime", "royal", "star", "sun", "ocean",
}

JUNK_EMAIL_DOMAINS = (
    "example.com", "example.org", "sentry.io", "sentry-next.wixpress.com", "wixpress.com",
    "domain.com", "squarespace.com", "cloudflare.com", "google.com", "w3.org", "schema.org",
    "yourdomain.com", "email.com", "test.com", "sentry.wixpress.com",
)
JUNK_EMAIL_WORDS = (
    "noreply", "no-reply", "donotreply", "postmaster", "webmaster@", "abuse@",
    "@2x", "u003", "yourname", "youremail", "name@", "email@", "user@", "test@",
)
# Mailboxes that are public but not useful for a supplier offer.
JUNK_EMAIL_PREFIXES = (
    "careers", "career", "jobs", "job", "recruiting", "recruitment", "hr", "humanresources",
    "investor", "investors", "ir", "pr", "press", "media", "privacy", "legal", "dmca",
    "copyright", "unsubscribe", "bounce", "mailer-daemon",
)
PARKING_SIGNALS = (
    "domain is for sale", "buy this domain", "this domain is for sale", "domain for sale",
    "godaddy.com/domainsearch", "sedo.com", "afternic", "hugedomains", "parkingcrew",
    "namecheap parking", "wix.com/website-template", "website coming soon",
    "this site is under construction", "default web site page", "index of /",
)

_last_fetch_lock = threading.Lock()
_last_fetch_at: dict[str, float] = {}


class FetchResult(dict):
    """Small dict with .ok helper. Keys: final_url, status, text, cached."""

    @property
    def ok(self) -> bool:
        return bool(self.get("text")) and 200 <= int(self.get("status") or 0) < 400


def _wait_for_host(host: str) -> None:
    """Very light per-host spacing so a job stays polite."""
    with _last_fetch_lock:
        last = _last_fetch_at.get(host, 0.0)
        wait = 0.25 - (time.time() - last)
        if wait > 0:
            time.sleep(wait)
        _last_fetch_at[host] = time.time()


def _cache_file(url: str) -> Path:
    key = hashlib.sha256(url.encode("utf-8", "ignore")).hexdigest()
    return WEB_CACHE_DIR / f"{key}.json.gz"


def _read_page_cache(url: str, ttl_hours: float) -> FetchResult | None:
    path = _cache_file(url)
    if not path.exists():
        return None
    age_hours = (time.time() - path.stat().st_mtime) / 3600.0
    if age_hours > ttl_hours:
        return None
    try:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            payload = json.load(fh)
        payload["cached"] = True
        return FetchResult(payload)
    except (OSError, ValueError, EOFError):
        return None


def _write_page_cache(url: str, result: FetchResult) -> None:
    try:
        WEB_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path = _cache_file(url)
        temp = path.with_name(path.name + ".tmp")
        with gzip.open(temp, "wt", encoding="utf-8") as fh:
            json.dump({
                "final_url": result.get("final_url", url),
                "status": result.get("status", 200),
                "text": result.get("text", ""),
            }, fh, ensure_ascii=False)
        os.replace(temp, path)
    except OSError:
        pass


def fetch_page(
    url: str,
    *,
    timeout: float = 7.0,
    max_bytes: int = 320_000,
    cache_ttl_hours: float = 168.0,
    use_cache: bool = True,
) -> FetchResult:
    """Download one public HTML page with a size cap, cache and short timeout."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return FetchResult({"final_url": url, "status": 0, "text": "", "cached": False})

    if use_cache:
        cached = _read_page_cache(url, cache_ttl_hours)
        if cached is not None:
            return cached

    _wait_for_host(parsed.netloc.lower())
    last_error = ""
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            context = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=timeout, context=context) as response:
                status = response.status
                final_url = response.geturl()
                ctype = (response.headers.get("Content-Type") or "").lower()
                if status >= 400 or ("html" not in ctype and "text" not in ctype and "xml" not in ctype):
                    return FetchResult({"final_url": final_url, "status": status, "text": "", "cached": False})
                raw = response.read(max_bytes + 1)
                if len(raw) > max_bytes:
                    raw = raw[:max_bytes]
                text = raw.decode("utf-8", "replace")
                result = FetchResult({"final_url": final_url, "status": status, "text": text, "cached": False})
                if use_cache:
                    _write_page_cache(url, result)
                return result
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            if exc.code in (404, 410, 401, 403):
                break
        except (urllib.error.URLError, TimeoutError, ssl.SSLError, OSError) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            timed_out = isinstance(exc, TimeoutError) or isinstance(getattr(exc, "reason", None), TimeoutError)
            if timed_out:
                break  # A slow host rarely gets faster on a second try.
        if attempt == 0:
            time.sleep(0.25)
    return FetchResult({"final_url": url, "status": 0, "text": "", "cached": False, "error": last_error})


def strip_html(raw: str) -> str:
    text = re.sub(r"<(script|style|noscript|svg|template)[^>]*>.*?</\1>", " ", raw or "", flags=re.S | re.I)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return " ".join(html.unescape(text).split())


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def _tokens_for_company(name: str) -> list[str]:
    cleaned = (name or "").lower().replace("&", " and ")
    words = re.findall(r"[a-z0-9]+", cleaned)
    return [w for w in words if w not in LEGAL_TOKENS]


def domain_candidates(company: str) -> list[str]:
    tokens = _tokens_for_company(company)
    if not tokens:
        return []
    sig = [t for t in tokens if t not in GENERIC_TOKENS and len(t) > 1] or tokens
    labels: list[str] = []

    def add(parts: list[str]) -> None:
        label = "".join(parts)
        if 3 <= len(label) <= 45 and label not in labels and label.isalnum():
            labels.append(label)

    if tokens and tokens[0] == "the":
        add([t for t in tokens if t != "the"])
        add(tokens)
    else:
        add(tokens)
        add(sig)
    if len(sig) >= 2:
        add(sig[:2])
        add(sig[-2:])
    return [f"https://{label}.com" for label in labels[:4]]


def _host_flat(url: str) -> str:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return re.sub(r"[^a-z0-9]", "", host)


def _verify_website(company: str, final_url: str, raw_html: str) -> bool:
    """Accept a guessed domain only if the domain or page clearly belongs to the company."""
    tokens = _tokens_for_company(company)
    if not tokens:
        return False
    sig = [t for t in tokens if t not in GENERIC_TOKENS] or tokens
    host = _host_flat(final_url)
    if not host:
        return False
    joined_all = "".join(tokens)
    joined_sig = "".join(sig)
    strong_tokens = [t for t in sig if t not in WEAK_TOKENS and len(t) >= 4]
    sig_is_whole = len(sig) == len(tokens)
    # A joined significant-token match counts as a full match only when at least two
    # meaningful words remain, or when no word was dropped (for single-word brands).
    host_full = (
        (len(joined_all) >= 4 and joined_all in host)
        or ((sig_is_whole or len(sig) >= 2) and len(joined_sig) >= 4 and joined_sig in host)
    )
    host_token = any(t in host for t in strong_tokens)
    if not (host_full or host_token):
        return False

    text = strip_html(raw_html)[:25000]
    low = text.lower()
    if len(text) < 60:
        return False
    if any(signal in low[:6000] for signal in PARKING_SIGNALS) and len(text) < 1500:
        return False
    if host_full:
        # The domain is the full company name, so accept a normal page with any name word.
        return any(t in low for t in tokens if len(t) >= 3) or any(ch.isalpha() for ch in text)
    # A shorter or parent domain needs the full company phrase on the page. A single
    # significant word is not enough: "Monarch Brands" must not match monarch.com.
    full_phrase = " ".join(tokens)
    if full_phrase in low or joined_all in low:
        return True
    if len(sig) >= 2:
        phrase_sig = " ".join(sig)
        if phrase_sig in low or joined_sig in low:
            return True
    return False


def _safe_email(email: str) -> str:
    email = (email or "").strip().strip(".,;:()[]<>\"'").lower()
    if not email or len(email) > 120 or email.count("@") != 1:
        return ""
    local, domain = email.split("@", 1)
    if not local or "." not in domain:
        return ""
    if re.search(r"\.(png|jpe?g|gif|webp|svg|css|js|woff2?|ico)$", domain, re.I):
        return ""
    if domain in JUNK_EMAIL_DOMAINS or any(domain.endswith("." + d) for d in JUNK_EMAIL_DOMAINS):
        return ""
    if any(word in email for word in JUNK_EMAIL_WORDS):
        return ""
    if local in JUNK_EMAIL_PREFIXES or local.startswith(tuple(p + "." for p in JUNK_EMAIL_PREFIXES)):
        return ""
    if len(local) > 64 or ".." in email or domain.startswith("-"):
        return ""
    return email


def _rank_email(email: str) -> tuple:
    local = email.split("@", 1)[0]
    priority = 9
    for keyword, rank in (
        ("purchas", 0), ("procure", 0), ("buyer", 1), ("import", 1), ("sales", 2),
        ("business", 3), ("export", 4), ("info", 5), ("contact", 6), ("office", 7),
        ("admin", 8), ("customerservice", 8), ("custserv", 8), ("support", 9),
    ):
        if keyword in local:
            priority = rank
            break
    return (priority, len(email), email)


def extract_emails(raw_html: str) -> list[str]:
    decoded = html.unescape(raw_html or "")
    candidates = EMAIL_RE.findall(decoded)
    # Also catch common "name [at] domain [dot] com" patterns.
    obfuscated = re.findall(
        r"([A-Za-z0-9._%+\-]+)\s*(?:\[at\]|\(at\)|\s+at\s+)\s*([A-Za-z0-9.\-]+)\s*(?:\[dot\]|\(dot\)|\s+dot\s+)\s*([A-Za-z]{2,})",
        decoded, flags=re.I,
    )
    for local, domain, tld in obfuscated:
        candidates.append(f"{local}@{domain}.{tld}")
    clean: list[str] = []
    for item in candidates:
        email = _safe_email(item)
        if email and email not in clean:
            clean.append(email)
    return sorted(clean, key=_rank_email)


def extract_phones(text: str) -> list[str]:
    phones: list[str] = []
    seen_digits: set[str] = set()
    for match in PHONE_RE.findall(text or ""):
        phone = " ".join(match.split()).strip(".,;:-")
        digits = re.sub(r"\D", "", phone)
        # Keep US/Canada numbers only: 10 digits, or 11 digits that start with 1.
        if not (len(digits) == 10 or (len(digits) == 11 and digits.startswith("1"))):
            continue
        national = digits[1:] if len(digits) == 11 else digits
        area, exchange = national[:3], national[3:6]
        if area[0] in "01" or exchange[0] in "01":
            continue
        if area in {"000", "111", "123", "999"} or exchange == "555":
            continue
        # Ignore obvious dates and years.
        if re.match(r"^(?:19|20)\d{2}[\s.\-]\d{1,2}[\s.\-]\d{1,2}$", phone):
            continue
        if digits in seen_digits:
            continue
        seen_digits.add(digits)
        phones.append(phone)
    return phones[:3]


def _contact_page_candidates(home_url: str, raw_home: str, max_pages: int = 2) -> list[str]:
    base = urllib.parse.urlsplit(home_url)
    base_host = (base.hostname or "").lower().removeprefix("www.")
    try:
        anchors = re.findall(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", raw_home or "", flags=re.S | re.I)
    except re.error:
        anchors = []
    scored: list[tuple[int, str]] = []
    seen: set[str] = set()
    for href, inner in anchors:
        href_clean = html.unescape(href).strip()
        label = strip_html(inner).lower()[:80]
        probe = f"{href_clean} {label}".lower()
        score = 0
        if any(k in probe for k in ("contact", "kontakt", "impressum", "contactez", "contacto")):
            score += 10
        if any(k in probe for k in ("about", "company", "who-we-are", "who we are")):
            score += 5
        if any(k in probe for k in ("team", "management", "leadership")):
            score += 4
        if any(k in probe for k in ("purchas", "procure", "wholesale", "distributor", "supplier", "vendor")):
            score += 3
        if score <= 0:
            continue
        if any(bad in probe for bad in ("privacy", "terms", "cookie", "login", "signin", "sign-in", "career", "job")):
            continue
        if href_clean.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        url = urllib.parse.urljoin(home_url, href_clean)
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower().removeprefix("www.")
        if parsed.scheme not in ("http", "https") or not (host == base_host or host.endswith("." + base_host) or base_host.endswith("." + host)):
            continue
        if re.search(r"\.(pdf|jpg|jpeg|png|gif|webp|zip|docx?|xlsx?)$", parsed.path, re.I):
            continue
        clean_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
        if clean_url in seen:
            continue
        seen.add(clean_url)
        scored.append((score, clean_url))
    scored.sort(key=lambda item: (-item[0], len(item[1])))
    return [url for _score, url in scored[:max_pages]]


def scrape_company_website(home_url: str, home_html: str, *, use_cache: bool = True) -> dict:
    """Collect public emails and phones from a company's home and contact pages."""
    emails: list[str] = []
    phones: list[str] = []
    contact_pages: list[str] = []
    site_host = (urllib.parse.urlsplit(home_url).hostname or "").lower().removeprefix("www.")
    root_word = site_host.split(".")[0].replace("-", "") if site_host else ""

    def own_domain(email: str) -> bool:
        mail_domain = email.split("@", 1)[1].lower().replace("-", "")
        return (
            mail_domain == site_host.replace("-", "")
            or mail_domain.endswith("." + site_host.replace("-", ""))
            or site_host.replace("-", "").endswith("." + mail_domain)
            or (len(root_word) >= 4 and root_word in mail_domain)
        )

    def collect(raw: str) -> None:
        for email in extract_emails(raw):
            # Drop emails from other domains (they are usually template or third-party noise).
            if own_domain(email) and email not in emails:
                emails.append(email)
        for phone in extract_phones(strip_html(raw)):
            if phone not in phones:
                phones.append(phone)

    collect(home_html)
    pages = _contact_page_candidates(home_url, home_html, max_pages=2)
    if not pages and not emails:
        # Common fallback paths for sites whose navigation is built with scripts.
        base = urllib.parse.urlsplit(home_url)
        root = f"{base.scheme}://{base.netloc}"
        pages = [root + "/contact", root + "/contact-us"]
    for url in pages[:2]:
        result = fetch_page(url, timeout=5.0, max_bytes=260_000, use_cache=use_cache)
        if result.ok:
            contact_pages.append(result["final_url"])
            collect(result["text"])

    # Prefer role-based mailboxes (purchasing, sales, info) before personal ones.
    emails = sorted(emails, key=_rank_email)[:4]
    phones = phones[:2]
    return {"emails": emails, "phones": phones, "contact_pages": contact_pages[:3]}


# ---------------------------------------------------------------------------
# Contact cache (one entry per company)
# ---------------------------------------------------------------------------

def normalize_company(company: str) -> str:
    return " ".join(_words(company))


class ContactCache:
    def __init__(self, path: Path | str = CONTACT_CACHE_PATH, ttl_days: float = 14.0):
        self.path = Path(path)
        self.ttl_days = ttl_days
        self._lock = threading.Lock()
        self._entries: dict[str, dict] | None = None
        self._dirty = False

    def _load_unlocked(self) -> dict[str, dict]:
        if self._entries is not None:
            return self._entries
        entries: dict[str, dict] = {}
        if self.path.exists():
            try:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                raw = payload.get("companies", payload) if isinstance(payload, dict) else {}
                if isinstance(raw, dict):
                    entries = {str(k): v for k, v in raw.items() if isinstance(v, dict)}
            except (OSError, ValueError):
                entries = {}
        self._entries = entries
        return entries

    def get(self, company: str, *, allow_expired: bool = False) -> dict | None:
        key = normalize_company(company)
        with self._lock:
            entry = self._load_unlocked().get(key)
            if not entry:
                return None
            try:
                checked = datetime.fromisoformat(entry.get("checked_at", ""))
                age_days = (datetime.now() - checked).total_seconds() / 86400
            except (ValueError, TypeError):
                age_days = self.ttl_days + 1
            if age_days > self.ttl_days and not allow_expired:
                return None
            return dict(entry)

    def set(self, company: str, entry: dict) -> None:
        key = normalize_company(company)
        with self._lock:
            self._load_unlocked()[key] = dict(entry)
            self._dirty = True

    def save(self) -> None:
        with self._lock:
            if not self._dirty or self._entries is None:
                return
            # Keep the cache bounded to the 4000 most recently checked companies.
            entries = self._entries
            if len(entries) > 4000:
                ordered = sorted(entries.items(), key=lambda kv: kv[1].get("checked_at", ""), reverse=True)[:4000]
                entries = dict(ordered)
                self._entries = entries
            payload = {"updated_at": datetime.now().isoformat(timespec="seconds"), "companies": entries}
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                temp = self.path.with_name(self.path.name + ".tmp")
                temp.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
                os.replace(temp, self.path)
                self._dirty = False
            except OSError:
                pass


def discover_company_contact(company: str, cache: ContactCache, *, refresh: bool = False) -> dict:
    """Find a company website and public contact details; use the cache when fresh."""
    if not refresh:
        cached = cache.get(company)
        if cached is not None:
            cached["cached"] = True
            return cached

    started = time.time()
    entry = {
        "company": company,
        "website": "",
        "emails": [],
        "phones": [],
        "contact_pages": [],
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "cached": False,
        "error": "",
    }
    try:
        candidates = domain_candidates(company)
        home_url = ""
        home_html = ""
        for candidate in candidates:
            page = fetch_page(candidate, timeout=5.0, max_bytes=300_000, use_cache=not refresh)
            if not page.ok:
                continue
            if _verify_website(company, page["final_url"], page["text"]):
                home_url = page["final_url"]
                home_html = page["text"]
                break
        if home_url:
            parsed = urllib.parse.urlsplit(home_url)
            entry["website"] = f"{parsed.scheme}://{parsed.netloc}"
            contact = scrape_company_website(home_url, home_html, use_cache=not refresh)
            entry["emails"] = contact["emails"]
            entry["phones"] = contact["phones"]
            entry["contact_pages"] = contact["contact_pages"]
        else:
            entry["error"] = "No matching company website found"
    except Exception as exc:  # A failed lookup must not kill the whole job.
        entry["error"] = f"{type(exc).__name__}: {exc}"
    entry["lookup_seconds"] = round(time.time() - started, 1)
    cache.set(company, entry)
    return entry


def parse_importdoor_origins(raw_html: str) -> dict:
    """Read the origin/port/trend sentence from an ImportDoor product page."""
    text = strip_html(raw_html)
    out = {"origins": [], "ports": [], "trend": ""}
    match = re.search(
        r"Goods originate mainly from (.{2,120}?), arriving primarily at (.{2,160}?)\.",
        text, flags=re.I,
    )
    if match:
        origins_raw = match.group(1)
        ports_raw = match.group(2)
        out["origins"] = [
            part.strip().title() for part in re.split(r",|\band\b", origins_raw)
            if part.strip() and len(part.strip()) > 1
        ][:5]
        out["ports"] = [part.strip().title() for part in ports_raw.split(",") if part.strip()][:4]
    trend = re.search(r"(Import volume has (?:risen|fallen|dropped|increased|decreased)[^.]{5,140}\.)", text, flags=re.I)
    if trend:
        out["trend"] = trend.group(1).strip()
    return out
