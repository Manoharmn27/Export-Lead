"""Signature keys, in classes.

The thesis keeps three control classes apart (vault, rule, release) and adds a
deputy class, a device class and a timestamp class. One person never holds two
control classes.
"""

from __future__ import annotations

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

CLASSES = ("vault", "rule", "release", "deputy", "device", "timestamp")


class Signer:
    """A private key with a name and a class. It never leaves its holder."""

    def __init__(self, key_id: str, key_class: str, holder: str, private_key) -> None:
        if key_class not in CLASSES:
            raise ValueError(f"unknown key class {key_class}")
        self.key_id = key_id
        self.key_class = key_class
        self.holder = holder
        self._key = private_key

    @classmethod
    def generate(cls, key_id: str, key_class: str, holder: str) -> "Signer":
        return cls(key_id, key_class, holder, Ed25519PrivateKey.generate())

    @property
    def public_hex(self) -> str:
        from cryptography.hazmat.primitives import serialization

        raw = self._key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return raw.hex()

    def seed_hex(self) -> str:
        """The 32-byte seed, for pairing one phone. Never written to a bundle."""
        from cryptography.hazmat.primitives import serialization

        raw = self._key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
        return raw.hex()

    def sign(self, message: bytes) -> str:
        return self._key.sign(message).hex()

    def entry(self) -> dict:
        return {
            "key_id": self.key_id,
            "class": self.key_class,
            "holder": self.holder,
            "public": self.public_hex,
        }


class Registry:
    """Public keys, nothing private. This is the file that ships with a bundle."""

    def __init__(self) -> None:
        self.keys: dict[str, dict] = {}

    def add(self, key_id: str, key_class: str, public_hex: str, holder: str = "") -> None:
        if key_class not in CLASSES:
            raise ValueError(f"unknown key class {key_class}")
        self.keys[key_id] = {
            "key_id": key_id,
            "class": key_class,
            "holder": holder,
            "public": public_hex,
        }

    def add_signer(self, signer: Signer) -> None:
        entry = signer.entry()
        self.add(entry["key_id"], entry["class"], entry["public"], entry["holder"])

    def class_of(self, key_id: str) -> str:
        if key_id not in self.keys:
            raise KeyError(f"key not published: {key_id}")
        return self.keys[key_id]["class"]

    def verify(self, key_id: str, message: bytes, signature_hex: str) -> bool:
        entry = self.keys.get(key_id)
        if entry is None:
            return False
        try:
            pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(entry["public"]))
            pub.verify(bytes.fromhex(signature_hex), message)
        except (InvalidSignature, ValueError):
            return False
        return True

    def published(self) -> dict:
        return {kid: dict(entry) for kid, entry in sorted(self.keys.items())}
