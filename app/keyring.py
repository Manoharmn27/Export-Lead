"""Signature keys on disk.

A keyring file holds the private seeds for the six key classes. It stays on one
machine, outside the repository. A bundle never contains it: a bundle ships only
the public half, in `published_keys`.

    python -m app.keyring init --dir keys
    python -m app.keyring show --dir keys

The tool refuses to overwrite an existing keyring. Losing the file loses the
ability to sign, so back it up on offline media.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import secrets
import sys
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .keys import Registry, Signer

SCHEMA = "invictus.keyring.v1"

# One key per class. The release and deputy keys are separate on purpose: no one
# person holds both, and stage 9 refuses a single signer.
DEFAULT_KEYS = (
    ("KEY-VAULT-01", "vault", "Vault Custodian (Node 0)"),
    ("KEY-RULE-01", "rule", "Trisha JM (Node 2)"),
    ("KEY-REL-01", "release", "Manohar MN (Node 0)"),
    ("KEY-DEP-01", "deputy", "Sayed Abdul Rahman (Deputy)"),
    ("KEY-DEV-8812", "device", "sampler phone"),
    ("KEY-TSA-01", "timestamp", "timestamp stand-in"),
)


def generate(keys=DEFAULT_KEYS) -> dict:
    """A fresh keyring. Seeds come from the operating system random source."""
    return {
        "schema": SCHEMA,
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "keys": [
            {
                "key_id": key_id,
                "class": key_class,
                "holder": holder,
                "seed_hex": secrets.token_bytes(32).hex(),
            }
            for key_id, key_class, holder in keys
        ],
    }


def signers_from(document: dict) -> tuple[Registry, dict[str, Signer]]:
    """Rebuild the registry and one signer per class from a keyring document."""
    registry = Registry()
    by_class: dict[str, Signer] = {}
    for entry in document["keys"]:
        seed = bytes.fromhex(entry["seed_hex"])
        signer = Signer(entry["key_id"], entry["class"], entry.get("holder", ""),
                        Ed25519PrivateKey.from_private_bytes(seed))
        registry.add_signer(signer)
        if signer.key_class in by_class:
            raise ValueError(f"two keys of class {signer.key_class}")
        by_class[signer.key_class] = signer
    return registry, by_class


def fingerprint(document: dict) -> str:
    """One short line that names this keyring, for the log and for /v1/keys."""
    from .canon import sha256_hex

    _, signers = signers_from(document)
    public = {s.key_id: s.public_hex for s in signers.values()}
    return sha256_hex(json.dumps(public, sort_keys=True))[:16]


def save(document: dict, path: pathlib.Path) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"{path} exists; move it away first")
    path.write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
    return path


def load(path: pathlib.Path) -> dict:
    document = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if document.get("schema") != SCHEMA:
        raise ValueError(f"not a keyring file: {path}")
    return document


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.keyring")
    parser.add_argument("command", choices=("init", "show"))
    parser.add_argument("--dir", default="keys")
    args = parser.parse_args(argv)

    target = pathlib.Path(args.dir) / "keyring.json"
    if args.command == "init":
        try:
            save(generate(), target)
        except FileExistsError as exc:
            print(f"refused: {exc}", file=sys.stderr)
            return 2
        document = load(target)
        print(f"wrote {target}  fingerprint {fingerprint(document)}")
        print("keep this file offline. it is not in the bundle and it is not in git.")
        return 0

    document = load(target)
    print(f"{target}  fingerprint {fingerprint(document)}  created {document['created_utc']}")
    for entry in document["keys"]:
        print(f"  {entry['class']:<9} {entry['key_id']:<14} {entry.get('holder','')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
