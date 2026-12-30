"""Canonical bytes.

Every stage in the thesis turns a record into one fixed byte string before it
hashes or signs it. This module holds that one converter, so no stage can invent
its own field order or number format.
"""

from __future__ import annotations

import hashlib
import json
import struct
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

# One header per record type. The header is hashed with the record, so a record
# of one type can never collide with a record of another type.
ROOT_HEADER = b"INVICTUS_LOT_ROOT_v1"
ENVELOPE_HEADER = b"INVICTUS_ENVELOPE_v1"
HANDOFF_HEADER = b"INVICTUS_HANDOFF_v1"
EXTRACTION_HEADER = b"INVICTUS_EXTRACTION_v1"
PACK_HEADER = b"INVICTUS_PACK_v1"
VERDICT_HEADER = b"INVICTUS_VERDICT_v1"
BUNDLE_HEADER = b"INVICTUS_BUNDLE_v1"

UTC_FMT = "%Y-%m-%dT%H:%M:%SZ"


def iso(dt: datetime) -> str:
    """Time as UTC, seconds, trailing Z. No offset, no microseconds."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).replace(microsecond=0).strftime(UTC_FMT)


def parse_iso(text: str) -> datetime:
    return datetime.strptime(text, UTC_FMT).replace(tzinfo=timezone.utc)


def q(value, places: int = 3) -> str:
    """Decimal to a fixed number of places, half-up. Never a float."""
    exp = Decimal(1).scaleb(-places)
    return str(Decimal(str(value)).quantize(exp, rounding=ROUND_HALF_UP))


def gps_str(lat, lon, places: int = 5) -> str:
    """Coordinates as five decimals, comma separated, no spaces."""
    step = Decimal(1).scaleb(-places)
    return f"{Decimal(str(lat)).quantize(step)},{Decimal(str(lon)).quantize(step)}"


def sha256_hex(data) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def lp(field: str, value: str) -> bytes:
    """Length-prefixed field: name, 0x00, 4-byte big-endian length, value."""
    raw = str(value).encode("utf-8")
    return field.encode("utf-8") + b"\x00" + struct.pack(">I", len(raw)) + raw


def canon_json(obj) -> bytes:
    """Compact JSON: keys sorted, no spaces, UTF-8, no byte-order mark."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def struct_digest(header: bytes, fields) -> tuple[bytes, str]:
    """Hash a header and an ordered list of (field, value) pairs.

    Returns the canonical bytes and the hex digest. The canonical bytes are
    stored next to the digest, so a later reader can recompute and compare.
    """
    parts = [header, b"\x00"]
    for field, value in fields:
        parts.append(lp(field, value))
    canon = b"".join(parts)
    return canon, hashlib.sha256(canon).hexdigest()


def set_digest(values) -> str:
    """Digest of a sorted set of strings, so arrival order does not matter."""
    return sha256_hex("".join(sorted(str(v) for v in values)).encode("utf-8"))
