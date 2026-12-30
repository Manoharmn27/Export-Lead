"""v8.1 architecture integration tests: zones, canary firewall, SQLite+WORM, HTTP, and lifecycle."""

from __future__ import annotations

import json
import pathlib
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from app.api import Handler, build
from app.canon import sha256_hex
from app.errors import FailClosed
from app.fixture import run_all
from app.keyring import generate, save
from app.zones import (
    can_transition,
    check_key_separation,
    redact_for_zone_c,
    redact_for_zone_l,
    scan_payload,
)


def _req(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        base + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")


class ZoneFirewallTests(unittest.TestCase):
    def test_zone_l_blocks_and_redacts_pricing_and_canary(self):
        payload = {"supplier_name": "Kaveri Spices", "price": "USD 2450", "note": "CANARY-99"}
        res = scan_payload("L", payload, canaries=("CANARY-99",))
        self.assertFalse(res["clean"])
        types = {v["type"] for v in res["violations"]}
        self.assertIn("FORBIDDEN_KEY_IN_ZONE_L", types)
        self.assertIn("CURRENCY_PATTERN_IN_ZONE_L", types)
        self.assertIn("CANARY_TOKEN_LEAK", types)
        self.assertEqual(res["quarantine"]["status"], "QUARANTINED")

        redacted = redact_for_zone_l(payload)
        self.assertEqual(redacted["price"], "[REDACTED-ZONE-L]")
        self.assertEqual(redacted["supplier_name"], "Kaveri Spices")

    def test_zone_c_blocks_pii_but_allows_own_entity_od25(self):
        payload = {"supplier_name": "Kaveri Spices", "gstin": "29ABCDE1234F1Z5", "lot_qty_mt": "18.000"}
        res = scan_payload("C", payload)
        self.assertFalse(res["clean"])
        redacted = redact_for_zone_c(payload, supplier_token="SUP-1234")
        self.assertEqual(redacted["supplier_name"], "SUP-1234")
        self.assertEqual(redacted["gstin"], "[REDACTED-ZONE-C]")

        own = scan_payload("C", {"supplier_name": "Invictus-Core", "lot_qty_mt": "18.000"})
        self.assertTrue(own["clean"])

    def test_lifecycle_blocked_is_terminal(self):
        self.assertFalse(can_transition("BLOCKED", "RELEASED"))
        self.assertFalse(can_transition("BLOCKED", "SETTLED"))
        self.assertTrue(can_transition("RELEASED", "SETTLEMENT_READY"))
        self.assertTrue(can_transition("SETTLEMENT_READY", "SETTLED"))

    def test_key_separation_enforcement(self):
        res = run_all()
        sep = check_key_separation(res["engine"].registry)
        self.assertFalse(sep["separated"])  # fixture keys share "Node 0" holder
        with self.assertRaises(FailClosed) as ctx:
            res["engine"].stage9_release(
                signers=[
                    [s for s in res["engine"].registry.keys.values()][0]
                ],
                related_party_disclosure="none",
                enforce_key_separation=True,
            )
        # Verify exact separation error triggers before signature count check
        self.assertEqual(ctx.exception.code, "RELEASE_KEY_SEPARATION_FAILED")


class HttpPersistenceAndWorkbenchTests(unittest.TestCase):
    def test_full_http_workflow_persistence_worm_and_kill_switch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            kr = root / "keyring.json"
            db = root / "gate.db"
            worm = root / "worm"
            bundles = root / "bundles"
            save(generate(), kr)

            api = build(str(kr), db_path=db, worm_dir=worm, out_dir=bundles)
            handler = type("BoundTest", (Handler,), {"api": api})
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            port = httpd.server_address[1]
            t = threading.Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            base = f"http://127.0.0.1:{port}"

            try:
                # Web assets served
                with urllib.request.urlopen(base + "/app/gate.html", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertIn(b"Invictus Gate", r.read())

                st, arch = _req(base, "GET", "/v1/architecture")
                self.assertEqual(st, 200)
                self.assertTrue(arch["key_separation"]["separated"])
                self.assertTrue(any("Bhavana" in m["owner"] for m in arch["squad"]))

                # Walk 9 stages on a Turmeric lot
                lot = "LOT-TEST-V81"
                now = "2026-12-28T12:00:00Z"
                st, _ = _req(base, "POST", "/v1/lots", {
                    "lot_id": lot,
                    "supplier_id": "SUP-IN-77",
                    "supplier_name": "Kaveri Spices Pvt Ltd",
                    "origin": "IN",
                    "production_date": "2026-12-20",
                    "lot_qty_mt": "18.000",
                    "order_qty_mt": "18.000",
                    "production_record": {"quantity_mt": "18.000", "bags": 500},
                    "now": now,
                })
                self.assertEqual(st, 200)

                st, _ = _req(base, "POST", f"/v1/lots/{lot}/plans", {
                    "sampler_id": "SMP-IN-014",
                    "accred_ref": "ACCR-2291",
                    "device_id": "DEV-KEY-8812",
                    "screen_assertion": {"not_after": "2027-01-28T00:00:00Z", "signed_by": "NODE-4"},
                    "plan": {
                        "plan_id": "plan-1",
                        "lot_id": lot,
                        "author": "SMP-IN-014",
                        "basis": "composite",
                        "mode": "composite",
                        "jars": 3,
                        "jar_mass_kg": "1.000",
                        "increments": [{"n": 1, "position": "front"}],
                    },
                })
                self.assertEqual(st, 200)

                st, _ = _req(base, "POST", f"/v1/lots/{lot}/capture/envelopes", {
                    "received_at": now,
                    "gps": {"lat": "13.08241", "lon": "80.27054", "accuracy_m": "4"},
                    "envelopes": [
                        {"sub_sample": "BUYER", "seal_id": "SL-1", "captured_at": now},
                        {"sub_sample": "LAB", "seal_id": "SL-2", "captured_at": now},
                        {"sub_sample": "REFERENCE", "seal_id": "SL-3", "captured_at": now},
                    ],
                })
                self.assertEqual(st, 200)

                st, h0 = _req(base, "POST", f"/v1/lots/{lot}/intake/mint-h0", {})
                self.assertEqual(st, 200)
                self.assertEqual(len(h0["h0"]), 64)

                st, _ = _req(base, "POST", f"/v1/lots/{lot}/custody/handoffs", {
                    "handoffs": [{"actor": "COURIER", "at": "2026-12-28T12:05:00Z", "seal_id": "SL-3", "ref": "WB-1"}],
                    "lab_receipt": {
                        "seal_id": "SL-3",
                        "seal_intact_photo_sha256": sha256_hex("ok"),
                        "received_at": "2026-12-28T12:05:00Z",
                        "coa": {"seal_id": "SL-3", "lab_accred": "ISO17025", "scope": "LOT"},
                    },
                })
                self.assertEqual(st, 200)

                st, coa = _req(base, "POST", f"/v1/lots/{lot}/coa", {
                    "coa_pdf_text": "%PDF-1.4 turmeric test",
                    "worm": {"object_lock_id": f"worm/{lot}/coa.pdf", "retained_until": "2033-01-01T00:00:00Z", "mode": "COMPLIANCE"},
                    "parsers": [
                        {"name": "docling", "version": "2.1", "analytes": {"seal_id": "SL-3", "chlorpyrifos": {"value": "0.005", "unit": "mg/kg", "state": "below_loq"}}},
                        {"name": "pdfplumber", "version": "0.11", "analytes": {"seal_id": "SL-3", "chlorpyrifos": {"value": "0.005", "unit": "mg/kg", "state": "below_loq"}}},
                    ],
                    "authenticity_grade": "A",
                })
                self.assertEqual(st, 200)
                self.assertTrue(pathlib.Path(coa["worm_disk_path"]).exists())

                st, _ = _req(base, "POST", f"/v1/lots/{lot}/packs/resolve", {
                    "packs": [arch["pilot_pack"]],
                    "assertion": {"value_utc": "2027-02-14T00:00:00Z", "source_doc_sha256": sha256_hex("bl"), "signed_by": "Node 2"},
                })
                self.assertEqual(st, 200)

                st, verd = _req(base, "POST", f"/v1/lots/{lot}/verdicts", {})
                self.assertEqual(st, 200)
                self.assertEqual(verd["outcome"], "PASS")

                # Pull kill switch -> blocks release
                st, _ = _req(base, "POST", "/v1/kill-switch/pull", {"actor": "Trisha JM", "reason": "drill"})
                self.assertEqual(st, 200)
                st, blocked_rel = _req(base, "POST", f"/v1/lots/{lot}/release", {
                    "related_party_disclosure": "none",
                    "enforce_key_separation": True,
                })
                self.assertEqual(st, 409)
                self.assertEqual(blocked_rel["code"], "KILL_SWITCH_PULLED")

                # Single-holder clear fails; two-holder clear succeeds
                st, _ = _req(base, "POST", "/v1/kill-switch/clear", {"holder_1": "Manohar MN", "holder_2": "Manohar MN", "root_cause": "test"})
                self.assertEqual(st, 409)
                st, _ = _req(base, "POST", "/v1/kill-switch/clear", {"holder_1": "Manohar MN", "holder_2": "Sayed Abdul Rahman", "root_cause": "drill verified"})
                self.assertEqual(st, 200)

                # Release now succeeds with 3-key separation enforced
                st, rel = _req(base, "POST", f"/v1/lots/{lot}/release", {
                    "related_party_disclosure": "none",
                    "enforce_key_separation": True,
                })
                self.assertEqual(st, 200)
                st, ver = _req(base, "GET", rel["verify_url"])
                self.assertEqual(st, 200)
                self.assertTrue(ver["ok"], ver["failed"])

                # Lifecycle transitions
                st, lc1 = _req(base, "POST", f"/v1/lots/{lot}/lifecycle", {"target": "SETTLEMENT_READY"})
                self.assertEqual(st, 200)
                self.assertEqual(lc1["lifecycle"], "SETTLEMENT_READY")
                st, lc2 = _req(base, "POST", f"/v1/lots/{lot}/lifecycle", {"target": "SETTLED"})
                self.assertEqual(st, 200)
                self.assertEqual(lc2["lifecycle"], "SETTLED")

                # Zone detail redaction check
                st, det = _req(base, "GET", f"/v1/lots/{lot}/detail")
                self.assertEqual(st, 200)
                self.assertNotIn("Kaveri Spices", json.dumps(det["zones"]["C"]))

                # Firewall scan + appeal
                st, fw = _req(base, "POST", "/v1/firewall/scan", {
                    "zone": "C",
                    "payload": {"supplier_name": "Kaveri Spices", "canary": "CANARY-X"},
                    "canaries": ["CANARY-X"],
                })
                self.assertEqual(st, 200)
                self.assertFalse(fw["clean"])
                inc_id = fw["quarantine"]["incident_id"]
                st, app_res = _req(base, "POST", f"/v1/firewall/incidents/{inc_id}/appeal", {"note": "resolved"})
                self.assertEqual(st, 200)
                self.assertEqual(app_res["status"], "APPEAL_CLEARED")
            finally:
                httpd.shutdown()
                httpd.server_close()
                if api.storage is not None:
                    api.storage.close()

            # Restart simulation: reload from SQLite DB
            api2 = build(str(kr), db_path=db, worm_dir=worm, out_dir=bundles)
            try:
                lots = api2.list_lots({}, {})["lots"]
                self.assertEqual(len(lots), 1)
                self.assertEqual(lots[0]["lot_id"], "LOT-TEST-V81")
                self.assertEqual(lots[0]["lifecycle"], "SETTLED")
            finally:
                if api2.storage is not None:
                    api2.storage.close()


if __name__ == "__main__":
    unittest.main()
