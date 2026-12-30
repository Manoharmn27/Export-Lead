"""Walk one lot through the nine HTTP stages, then verify the token.

    python -m app.api --port 8088 &
    python tools/http_walk.py --port 8088

Prints one line per stage and the digests. Exits 1 if any call refuses.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request

GATE = "2026-12-11T09:10:00Z"
RECEIVED = "2026-12-11T08:14:38Z"
CAPTURED = "2026-12-11T08:14:07Z"
GPS = {"lat": 13.08241, "lon": 80.27054, "accuracy_m": 4}
SEALS = {"BUYER": "SL-9001-A111", "LAB": "SL-9001-B222", "REFERENCE": "SL-9001-C333"}
LAB_SEAL = SEALS["REFERENCE"]


def call(base: str, method: str, path: str, body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        base + path, data=data, method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        payload = json.loads(exc.read() or b"{}")
        print(f"  REFUSED {exc.code} {payload}")
        raise SystemExit(1)


def plan_document(lot_id: str) -> dict:
    return {
        "plan_id": f"plan-{lot_id}",
        "lot_id": lot_id,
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


def pack_body() -> dict:
    return {
        "pack_id": "PK-HTTP-ANNEX",
        "version": 1,
        "regime": "EU",
        "valid_from": "2026-01-01T00:00:00Z",
        "valid_to": "2027-12-31T00:00:00Z",
        "analytes": {
            "analyte_a": {"limit": "0.500", "unit": "mg/kg", "comparator": "<=",
                          "citation": "demo value, not a legal limit"},
            "analyte_b": {"limit": "0.100", "unit": "mg/kg", "comparator": "<=",
                          "citation": "demo value, not a legal limit"},
        },
    }


def parsers(value: str) -> list[dict]:
    analytes = {
        "seal_id": LAB_SEAL,
        "analyte_a": {"value": value, "unit": "mg/kg", "state": "present", "uncertainty": "0.020"},
        "analyte_b": {"value": "0.000", "unit": "mg/kg", "state": "not_detected", "uncertainty": "0.000"},
    }
    return [
        {"name": "pdfplumber", "version": "0.11.4", "analytes": analytes},
        {"name": "pypdf", "version": "5.1.0", "analytes": analytes},
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8088")
    parser.add_argument("--lot", default="LOT-9001")
    parser.add_argument("--value", default="0.120", help="analyte_a value on the certificate")
    parser.add_argument("--keys-out", default="out/api/keys_public.json")
    args = parser.parse_args(argv)
    lot = args.lot
    base = args.base

    health = call(base, "GET", "/health")
    print(f"health          {health['version']} keyring {health['keyring']['source']}")

    step = call(base, "POST", "/v1/lots", {
        "lot_id": lot,
        "supplier_id": "SUP-IN-9001",
        "supplier_name": "Example Exports",
        "origin": "IN",
        "production_date": "2026-11-28",
        "lot_qty_mt": "18.000",
        "order_qty_mt": "18.000",
        "production_record": {"document": "production-record-9001", "quantity_mt": "18.000",
                              "bags": 500, "packed_at": "2026-11-30"},
        "buyer_ref": "BUYER-ORDER-88",
        "now": GATE,
    })
    print(f"1 identity      token {step['lot']['supplier_token'][:16]}…  record {step['lot']['production_record_hash'][:16]}…")

    step = call(base, "POST", f"/v1/lots/{lot}/plans", {
        "sampler_id": "SMP-IN-014",
        "accred_ref": "ACCR-2291",
        "device_id": "DEV-KEY-8812",
        "screen_assertion": {"not_after": "2026-12-31T00:00:00Z", "signed_by": "NODE-4"},
        "plan": plan_document(lot),
    })
    print(f"2 plan          {step['plan_hash'][:16]}…  increments {step['increments']}")

    step = call(base, "POST", f"/v1/lots/{lot}/capture/envelopes", {
        "received_at": RECEIVED,
        "gps": GPS,
        "envelopes": [
            {"sub_sample": name, "seal_id": seal, "captured_at": CAPTURED}
            for name, seal in SEALS.items()
        ],
    })
    print(f"3 capture       {len(step['accepted'])} envelopes  flags {step['accepted'][0]['flags']}")

    step = call(base, "POST", f"/v1/lots/{lot}/intake/mint-h0", {})
    print(f"4 mint H0       {step['h0']}  fields {step['fields']}  anchored by {step['anchor_key']}")

    step = call(base, "POST", f"/v1/lots/{lot}/custody/handoffs", {
        "handoffs": [
            {"actor": "COURIER-11", "at": "2026-12-11T08:40:12Z", "seal_id": LAB_SEAL, "ref": "WB-77120"},
            {"actor": "HUB-CHE", "at": "2026-12-11T09:21:44Z", "seal_id": LAB_SEAL, "ref": "SCAN-9912"},
            {"actor": "LAB-DESK", "at": "2026-12-11T11:40:10Z", "seal_id": LAB_SEAL, "ref": "RECEIPT-3381"},
        ],
        "lab_receipt": {
            "seal_id": LAB_SEAL,
            "seal_intact_photo_sha256": "a" * 64,
            "received_at": "2026-12-11T11:40:10Z",
            "coa": {"seal_id": LAB_SEAL, "lab_ref": "LAB-0031", "lab_accred": "ACCR-LAB-0031",
                    "scope": "LOT", "analytes": ["analyte_a", "analyte_b"],
                    "issued_at": "2026-12-11T16:20:00Z"},
        },
    })
    print(f"5 custody       {step['links']} links  certificate seal {step['lab']['coa']['seal_id']}")

    step = call(base, "POST", f"/v1/lots/{lot}/coa", {
        "coa_pdf_text": f"%PDF-1.4 certificate for {lot}, seal {LAB_SEAL}",
        "worm": {"object_lock_id": f"worm/2026/{lot}/coa.pdf",
                 "retained_until": "2033-12-11T00:00:00Z", "mode": "COMPLIANCE"},
        "parsers": parsers(args.value),
        "authenticity_grade": "A",
    })
    print(f"6 lock+extract  artifact {step['artifact_digest'][:16]}…  hash {step['extraction_hash'][:16]}…")

    step = call(base, "POST", f"/v1/lots/{lot}/packs/resolve", {
        "packs": [pack_body()],
        "assertion": {"value_utc": "2027-02-14T00:00:00Z",
                      "source_doc_sha256": "b" * 64, "signed_by": "BOOKING-ENGINE",
                      "tolerance_hours": 12},
    })
    print(f"7 pack          {step['pack_id']} v{step['version']}  {step['hash'][:16]}…  clearance {step['clearance']['value_utc']}")

    step = call(base, "POST", f"/v1/lots/{lot}/verdicts", {"evaluated_at": "2026-12-11T17:05:00Z"})
    print(f"8 verdict       {step['outcome']}  {step['reason_codes']}  {step['hash'][:16]}…")

    step = call(base, "POST", f"/v1/lots/{lot}/release", {
        "related_party_disclosure": "No related party holds an interest in this lot.",
    })
    token = step["token"]
    print(f"9 release       {step['bundle_hash']}  sigs {step['signatures']}  token {token}")

    report = call(base, "GET", f"/verify/{token}")
    print(f"verify          ok {report['ok']}  verdict {report['verdict']}  checks {len(report['checks'])}")
    if report["failed"]:
        print(f"                failed {report['failed']}")

    keys_path = pathlib.Path(args.keys_out)
    keys_path.parent.mkdir(parents=True, exist_ok=True)
    bundle_path = pathlib.Path("out/api") / f"{token}.json"
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    keys_path.write_text(json.dumps(bundle["published_keys"], indent=2, sort_keys=True),
                         encoding="utf-8")
    print(f"wrote           {keys_path} and {bundle_path}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
