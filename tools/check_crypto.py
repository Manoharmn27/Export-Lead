"""Compare the phone crypto with the gate crypto.

    node tools/checksum.mjs > /tmp/phone.json
    python tools/check_crypto.py /tmp/phone.json

Checks three things:
  1. the phone SHA-256 equals hashlib.sha256, byte for byte
  2. the phone canonical JSON equals app.canon.canon_json
  3. a signature made on the phone verifies with the gate's Registry
"""

from __future__ import annotations

import hashlib
import json
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from app.canon import ENVELOPE_HEADER, canon_json
from app.keys import Registry, Signer


def main(path: str) -> int:
    phone = json.load(open(path, encoding="utf-8"))
    failures = []

    texts = ["", "abc", "turmeric", "SL-9F3C-A71D", "x" * 1000]
    for text in texts:
        key = text[:12] + ":" + str(len(text))
        mine = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if phone["sha256"][key] != mine:
            failures.append(f"sha256 differs for {key}")

    canonical = canon_json(phone["content"]).decode("utf-8")
    if canonical != phone["canonical"]:
        failures.append("canonical json differs")

    message = ENVELOPE_HEADER + b"\x00" + canon_json(phone["content"])
    if phone["message_hex"] != message.hex():
        failures.append("signed message bytes differ")

    seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f")
    signer = Signer("KEY-DEV-TEST", "device", "test phone", Ed25519PrivateKey.from_private_bytes(seed))
    if phone["public_hex"] != signer.public_hex:
        failures.append("public key differs")

    registry = Registry()
    registry.add_signer(signer)
    if not registry.verify("KEY-DEV-TEST", message, phone["signature_hex"]):
        failures.append("phone signature does not verify at the gate")

    Ed25519PublicKey.from_public_bytes(bytes.fromhex(phone["public_hex"]))
    if failures:
        print("FAIL")
        for line in failures:
            print("  " + line)
        return 1

    print("PASS  sha256 x5, canonical json, message bytes, public key, signature")
    print(f"      signature {phone['signature_hex'][:32]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
