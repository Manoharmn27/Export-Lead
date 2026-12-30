"""One illustrative lot, walked through all nine stages.

The fixture is the worked example used by the demo and by the tests. Values are
invented. Analyte names are neutral on purpose, so no unsourced limit appears in
code: every limit lives in a signed pack.
"""

from __future__ import annotations

from datetime import datetime, timezone

from .canon import canon_json, sha256_hex
from .engine import Adjudication
from .keys import Registry, Signer

KEY_IDS = {
    "vault": "KEY-VAULT-01",
    "rule": "KEY-RULE-01",
    "release": "KEY-REL-01",
    "deputy": "KEY-DEP-01",
    "device": "KEY-DEV-8812",
    "timestamp": "KEY-TSA-01",
}
CLASS_OF = {
    "KEY-VAULT-01": "vault",
    "KEY-RULE-01": "rule",
    "KEY-REL-01": "release",
    "KEY-DEP-01": "deputy",
    "KEY-DEV-8812": "device",
    "KEY-TSA-01": "timestamp",
}
HOLDER_OF = {
    "KEY-VAULT-01": "Node 0",
    "KEY-RULE-01": "Node 2",
    "KEY-REL-01": "Node 0",
    "KEY-DEP-01": "Named Deputy",
    "KEY-DEV-8812": "sampler phone",
    "KEY-TSA-01": "timestamp stand-in",
}

T0 = "2026-12-11T08:14:07Z"
RECEIVED = "2026-12-11T08:14:38Z"
SEALS = ("SL-9F3C-A71D", "SL-9F3C-B208", "SL-9F3C-C55E")
SUB = ("BUYER", "LAB", "REFERENCE")


def demo_plan() -> dict:
    return {
        "plan_id": "sample_plan_v3",
        "lot_id": "LOT-4471",
        "author": "SMP-IN-014",
        "basis": "three jars from one lot, spear draw, one jar per sub-sample",
        "mode": "composite",
        "jars": 3,
        "jar_mass_kg": "1.000",
        "increments": [
            {"n": i, "bag": f"BAG-{i:03d}", "position": ("front", "middle", "rear")[i % 3]}
            for i in range(1, 16)
        ],
    }


def demo_pack(version: int = 3) -> dict:
    return {
        "pack_id": "PK-FIX-ANNEX",
        "version": version,
        "regime": "EU",
        "valid_from": "2026-01-01T00:00:00Z",
        "valid_to": "2027-12-31T00:00:00Z",
        "analytes": {
            "analyte_a": {
                "limit": "0.500",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "fixture value, not a legal limit",
            },
            "analyte_b": {
                "limit": "0.100",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "fixture value, not a legal limit",
            },
        },
    }


def signed_pack(pack: dict, rule_signer: Signer) -> dict:
    from .canon import PACK_HEADER

    message = PACK_HEADER + b"\x00" + canon_json(pack)
    return {**pack, "key_id": rule_signer.key_id, "sig": rule_signer.sign(message)}


def build_keys() -> tuple[Registry, dict[str, Signer]]:
    """Fixture keys from a fixed seed, so the worked example reproduces.

    Production keys are hardware-held and never sit in a repository.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    def fixed(key_id: str) -> Signer:
        seed = sha256_hex(f"invictus-fixture-seed:{key_id}")
        return Signer(key_id, CLASS_OF[key_id], HOLDER_OF[key_id],
                      Ed25519PrivateKey.from_private_bytes(bytes.fromhex(seed)))

    signers = {role: fixed(key_id) for role, key_id in KEY_IDS.items()}
    registry = Registry()
    for signer in signers.values():
        registry.add_signer(signer)
    return registry, signers


def envelope(device: Signer, sub_sample: str, seal: str, *, captured_at: str = T0,
             photo: str | None = None) -> dict:
    from .canon import ENVELOPE_HEADER

    content = {
        "envelope_id": f"env-{sub_sample.lower()}",
        "lot_id": "LOT-4471",
        "plan_hash": sha256_hex(canon_json(demo_plan())),
        "sub_sample": sub_sample,
        "sampler_id": "SMP-IN-014",
        "accred_ref": "ACCR-2291",
        "device_id": "DEV-KEY-8812",
        "seal_id": seal,
        "seal_photo_sha256": photo or sha256_hex(f"photo-of-{seal}-closed"),
        "increments": [[i, ("front", "middle", "rear")[i % 3]] for i in range(1, 6)],
        "mass_kg": "1.000",
        "gps": {"lat": 13.08241, "lon": 80.27054, "accuracy_m": 4},
        "captured_at": captured_at,
    }
    message = ENVELOPE_HEADER + b"\x00" + canon_json(content)
    return {**content, "key_id": device.key_id, "sig": device.sign(message)}


def run_all(
    *,
    seals=SEALS,
    clearance: str = "2027-02-14T00:00:00Z",
    lab_seal: str | None = None,
    coa_seal: str | None = None,
    analyte_a: str = "0.120",
    single_signer: bool = False,
    kill_switch: bool = False,
    now: datetime | None = None,
) -> dict:
    """Walk one lot from stage 1 to stage 9. Returns the bundle and the parts."""
    registry, signers = build_keys()
    eng = Adjudication(
        registry,
        vault_salt="vault-salt-illustrative",
        now=now or datetime(2026, 12, 11, 9, 10, tzinfo=timezone.utc),
    )

    eng.stage1_identity(
        lot_id="LOT-4471",
        supplier_id="SUP-IN-014",
        supplier_name="Example Exports (stays in Zone L)",
        origin="IN",
        production_date="2026-11-28",
        lot_qty_mt="18.000",
        order_qty_mt="18.000",
        production_record={
            "document": "production-record-4471",
            "quantity_mt": "18.000",
            "bags": 500,
            "packed_at": "2026-11-30",
        },
        buyer_ref="BUYER-ORDER-88",
    )

    eng.stage2_screen_and_plan(
        sampler_id="SMP-IN-014",
        accred_ref="ACCR-2291",
        allow_list={"SMP-IN-014": {"active": True, "accred_ref": "ACCR-2291"}},
        sampler_is_supplier_contact=False,
        sampler_works_at_testing_lab=False,
        device_id="DEV-KEY-8812",
        device_enrolled=True,
        screen_assertion={"not_after": "2026-12-31T00:00:00Z", "signed_by": "NODE-4"},
        plan=demo_plan(),
    )

    eng.stage3_capture(
        [envelope(signers["device"], sub, seal) for sub, seal in zip(SUB, seals)],
        received_at=RECEIVED,
    )

    eng.stage4_mint_root(tsa_signer=signers["timestamp"])

    engine_seal = seals[2]  # the reference jar travels to the lab
    eng.stage5_custody(
        [
            {"actor": "COURIER-11", "at": "2026-12-11T08:40:12Z", "seal_id": engine_seal, "ref": "WB-77120"},
            {"actor": "HUB-CHE", "at": "2026-12-11T09:21:44Z", "seal_id": engine_seal, "ref": "SCAN-9912"},
            {"actor": "LAB-DESK", "at": "2026-12-11T11:40:10Z", "seal_id": engine_seal, "ref": "RECEIPT-3381"},
        ],
        lab_receipt={
            "seal_id": lab_seal or engine_seal,
            "seal_intact_photo_sha256": sha256_hex("photo-of-seal-at-lab-desk"),
            "received_at": "2026-12-11T11:40:10Z",
            "coa": {
                "seal_id": coa_seal or engine_seal,
                "lab_ref": "LAB-0031",
                "lab_accred": "ACCR-LAB-0031",
                "scope": "LOT",
                "analytes": ["analyte_a", "analyte_b"],
                "issued_at": "2026-12-11T16:20:00Z",
            },
        },
    )

    pdf = b"%PDF-1.4 illustrative certificate for LOT-4471, seal " + engine_seal.encode()
    common = {"seal_id": engine_seal}
    eng.stage6_lock_and_extract(
        pdf_bytes=pdf,
        worm={
            "object_lock_id": "worm/2026/LOT-4471/coa.pdf",
            "retained_until": "2033-12-11T00:00:00Z",
            "mode": "COMPLIANCE",
        },
        parsers=[
            {
                "name": "pdfplumber",
                "version": "0.11.4",
                "analytes": {
                    **common,
                    "analyte_a": {"value": analyte_a, "unit": "mg/kg", "state": "present", "uncertainty": "0.020"},
                    "analyte_b": {"value": "0.000", "unit": "mg/kg", "state": "not_detected", "uncertainty": "0.000"},
                },
            },
            {
                "name": "pypdf",
                "version": "5.1.0",
                "analytes": {
                    **common,
                    "analyte_a": {"value": analyte_a, "unit": "mg/kg", "state": "present", "uncertainty": "0.020"},
                    "analyte_b": {"value": "0.000", "unit": "mg/kg", "state": "not_detected", "uncertainty": "0.000"},
                },
            },
        ],
        authenticity_grade="A",
    )

    eng.stage7_resolve_pack(
        packs=[
            signed_pack({**demo_pack(2), "valid_to": "2025-12-31T00:00:00Z"}, signers["rule"]),
            signed_pack(demo_pack(3), signers["rule"]),
        ],
        assertion={
            "value_utc": clearance,
            "source_doc_sha256": sha256_hex("booking-doc-LOT-4471"),
            "signed_by": "BOOKING-ENGINE",
            "tolerance_hours": 12,
        },
    )

    eng.stage8_verdict(evaluated_at="2026-12-11T17:05:00Z")

    release_signers = [signers["release"]] if single_signer else [signers["release"], signers["deputy"]]
    bundle = eng.stage9_release(
        signers=release_signers,
        related_party_disclosure="No related party holds an interest in this lot.",
        kill_switch_pulled=kill_switch,
    )
    return {"engine": eng, "bundle": bundle, "signers": signers, "registry": registry}
