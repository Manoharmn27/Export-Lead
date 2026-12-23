"""Small UN Comtrade client for the free public preview API.

- No API key is needed.
- One request returns imports of one HS6 product for one year from one partner,
  reported by all reporting countries (the reporterCode filter is omitted).
- Responses are cached in data/cache/comtrade so reruns are fast.
- Requests are spaced to respect the public rate limit (about 1 per second).
"""

from __future__ import annotations

import json
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache" / "comtrade"
REPORTERS_CACHE = ROOT / "data" / "cache" / "reporters.json"

BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
REPORTERS_URL = "https://comtradeapi.un.org/files/v1/app/reference/Reporters.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; trade-opportunity-agent/1.0)"}
MIN_INTERVAL_SECONDS = 2.0

_last_request = 0.0
_request_lock = threading.Lock()


def _sleep_to_rate():
    """Space out request starts, even when several threads call this function."""
    global _last_request
    with _request_lock:
        wait = MIN_INTERVAL_SECONDS - (time.time() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.time()


def http_get_bytes(url: str, timeout: int = 60, tries: int = 8) -> bytes:
    """GET a URL as raw bytes with simple retries for rate limits and server errors."""
    last_error = None
    for attempt in range(tries):
        _sleep_to_rate()
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:300]
            last_error = f"HTTP {exc.code}: {body}"
            if exc.code == 429 or 500 <= exc.code < 600:
                time.sleep(min(5 * (attempt + 1), 30))
                continue
            if exc.code == 403 and "quota" in body.lower():
                # The free API says when its quota refills, for example
                # "Quota will be replenished in 00:04:22". Wait for it, then retry.
                wait = 300
                match = re.search(r"(\d{2}):(\d{2}):(\d{2})", body)
                if match:
                    wait = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + int(match.group(3)) + 5
                if attempt < tries - 1:
                    time.sleep(min(wait, 1800))
                    continue
            raise RuntimeError(f"{last_error} ({url})") from exc
        except Exception as exc:  # timeouts, connection resets
            last_error = f"{type(exc).__name__}: {exc}"
            time.sleep(min(5 * (attempt + 1), 30))
    raise RuntimeError(f"Request failed after {tries} tries: {last_error} ({url})")


def http_get_text(url: str, timeout: int = 45, tries: int = 5) -> str:
    """GET a URL as text with simple retries for rate limits and server errors."""
    return http_get_bytes(url, timeout=timeout, tries=tries).decode("utf-8", "replace")


def get_reporters(refresh: bool = False) -> dict[str, dict]:
    """Return {reporterCode: {name, iso3}} for reporting countries (no groups)."""
    REPORTERS_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if REPORTERS_CACHE.exists() and not refresh:
        raw = json.loads(REPORTERS_CACHE.read_text(encoding="utf-8"))
    else:
        raw = json.loads(http_get_text(REPORTERS_URL))
        REPORTERS_CACHE.write_text(json.dumps(raw), encoding="utf-8")
    out = {}
    for row in raw.get("results", []):
        if row.get("isGroup"):
            continue
        code = row.get("reporterCode")
        name = row.get("reporterDesc") or row.get("text")
        if code is None or not name:
            continue
        out[str(code)] = {
            "name": name,
            "iso3": row.get("reporterCodeIsoAlpha3") or "",
        }
    return out


def imports_from(hs: str, year: int, partner: int, refresh: bool = False) -> dict[str, float]:
    """Return {reporterCode: import value in USD} for one HS6 product and year.

    partner=0 returns imports from the world; partner=699 returns imports from India.
    """
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{hs}_{year}_p{partner}.json"
    if cache_file.exists() and not refresh:
        return json.loads(cache_file.read_text(encoding="utf-8"))

    url = f"{BASE}?period={year}&flowCode=M&partnerCode={partner}&cmdCode={hs}"
    text = http_get_text(url)
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Bad JSON from Comtrade for {hs} {year} p{partner}: {text[:200]}") from exc

    if "data" not in payload:
        message = payload.get("error") or payload.get("message") or payload
        raise RuntimeError(f"Comtrade error for {hs} {year} p{partner}: {str(message)[:300]}")

    if payload.get("count", 0) >= 500:
        print(f"WARNING: {hs} {year} p{partner} hit the 500-row preview limit; data may be truncated.", file=sys.stderr)

    values: dict[str, float] = {}
    for row in payload.get("data") or []:
        code = row.get("reporterCode")
        if code in (None, 0):
            continue
        value = row.get("primaryValue")
        if value is None:
            continue
        key = str(code)
        values[key] = values.get(key, 0.0) + float(value)

    cache_file.write_text(json.dumps(values), encoding="utf-8")
    return values
