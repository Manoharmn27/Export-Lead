# Stage 01 worked example: canonical origin root hash H0 and the seal set.
# Illustrative inputs only. Run:  python stage1_worked_example.py
import hashlib, json, struct
from decimal import Decimal

def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def lp(field: str, value: str) -> bytes:
    """Length-prefixed field: name, 0x00, 4-byte big-endian length, value."""
    v = value.encode("utf-8")
    return field.encode("utf-8") + b"\x00" + struct.pack(">I", len(v)) + v

def canonical_json(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")

def iso8601_utc(dt: str) -> str:
    return dt  # stored as 2026-12-11T08:14:07Z, seconds, UTC, no offset

# ---------------------------------------------------------------- inputs
plan = {
    "plan_id": "SP-2026-0417",
    "author": "sampler-0417",
    "basis": "three-bag composite, eighteen tonne lot",
    "increments_per_bag": 5,
    "positions": ["front", "middle", "rear"],
    "mass_kg": 3,
    "mode": "composite",
}
plan_hash = sha256(canonical_json(plan))

seals = ["SL-9F3C-A71D", "SL-9F3C-B208", "SL-9F3C-C55E"]
seal_set = sha256("".join(sorted(seals)).encode("utf-8"))

# one photo digest per seal, taken at the moment of sealing
photos = {
    "SL-9F3C-A71D": sha256(b"jpeg-bytes-of-seal-SL-9F3C-A71D"),
    "SL-9F3C-B208": sha256(b"jpeg-bytes-of-seal-SL-9F3C-B208"),
    "SL-9F3C-C55E": sha256(b"jpeg-bytes-of-seal-SL-9F3C-C55E"),
}
photo_set = sha256("".join(sorted(photos.values())).encode("utf-8"))

fields = [
    ("supplier_token", "sup_7c31"),
    ("lot_id",         "LOT-4471"),
    ("plan_hash",      plan_hash),
    ("sampler_id",     "sampler-0417"),
    ("accred_ref",     "SGS-AC-2291"),
    ("quantity_mt",    str(Decimal("18.000"))),
    ("gps",            "13.08241,80.27054"),
    ("captured_at",    iso8601_utc("2026-12-11T08:14:07Z")),
    ("received_at",    iso8601_utc("2026-12-11T09:02:51Z")),
    ("seal_set",       seal_set),
    ("photo_set",      photo_set),
]

canon = b"INVICTUS_LOT_ROOT_v1" + b"\x00" + b"".join(lp(f, v) for f, v in fields)
H0 = sha256(canon)

print("plan_hash  ", plan_hash)
print("seal_set   ", seal_set)
print("photo_set  ", photo_set)
print("H0         ", H0)
print("canon bytes", len(canon))
print("canon len-prefixed field order:")
for f, v in fields:
    print("  %-14s %s … %s" % (f, v[:16], v[-4:]))

# one byte changes, the whole hash changes
bad = fields[:-1] + [("photo_set", sha256(b"another-photo"))]
canon2 = b"INVICTUS_LOT_ROOT_v1" + b"\x00" + b"".join(lp(f, v) for f, v in bad)
print("H0 (one field changed)", sha256(canon2))

# ---------------------------------------------------------------- handoff chain
def handoff_event(link, actor, at, seal, prev):
    body = (
        b"INVICTUS_HANDOFF_v1" + b"\x00" +
        lp("link", str(link)) + lp("actor", actor) + lp("at", at) +
        lp("seal", seal) + lp("prev", prev)
    )
    return sha256(body)

h = H0
for i, (actor, at) in enumerate([
    ("courier-11", "2026-12-11T10:20:00Z"),
    ("gate-02",    "2026-12-11T11:05:00Z"),
    ("lab-04",     "2026-12-11T16:40:00Z"),
], start=1):
    h = handoff_event(i, actor, at, "SL-9F3C-A71D", h)
    print("H%d         " % i, h)
