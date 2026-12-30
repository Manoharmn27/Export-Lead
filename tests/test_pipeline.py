"""Fail-closed tests for the nine stages. Run: python -m unittest discover -s tests -v"""

from __future__ import annotations

import copy
import unittest

from app.errors import FailClosed
from app.fixture import run_all
from app.verify import verify_bundle


class HappyPath(unittest.TestCase):
    def test_bundle_verifies_offline(self):
        report = verify_bundle(run_all()["bundle"])
        self.assertTrue(report["ok"], report["failed"])
        self.assertEqual(report["verdict"], "PASS")

    def test_root_hash_is_reproducible_from_envelopes(self):
        run_a = run_all()["engine"].root["h0"]
        run_b = run_all()["engine"].root["h0"]
        self.assertEqual(run_a, run_b)

    def test_clock_outside_soft_window_is_flagged_not_refused(self):
        envs = run_all()["engine"].envelopes
        self.assertTrue(all("CLOCK_FLAGGED" in e["flags"] for e in envs))


class Tamper(unittest.TestCase):
    def test_one_second_in_chain_breaks_bundle(self):
        bundle = copy.deepcopy(run_all()["bundle"])
        bundle["manifest"]["chain"][0]["fields"][2][1] = "2026-12-11T08:40:13Z"
        report = verify_bundle(bundle)
        self.assertFalse(report["ok"])
        self.assertIn("chain_recomputed", report["failed"])

    def test_changed_verdict_is_caught(self):
        bundle = copy.deepcopy(run_all()["bundle"])
        bundle["manifest"]["verdict"]["outcome"] = "BLOCKED"
        report = verify_bundle(bundle)
        self.assertFalse(report["ok"])
        self.assertIn("verdict_replays", report["failed"])

    def test_changed_seal_photo_breaks_root(self):
        bundle = copy.deepcopy(run_all()["bundle"])
        bundle["manifest"]["envelopes"][0]["seal_photo_sha256"] = "0" * 64
        report = verify_bundle(bundle)
        self.assertFalse(report["ok"])
        self.assertIn("photo_set_matches_envelopes", report["failed"])


class FailClosedStages(unittest.TestCase):
    def test_duplicate_seal_refused_at_stage_three(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(seals=("SL-9F3C-A71D", "SL-9F3C-A71D", "SL-9F3C-C55E"))
        self.assertEqual(ctx.exception.code, "DUPLICATE_SEAL_ID")
        self.assertEqual(ctx.exception.stage, 3)

    def test_lab_seal_mismatch_refused_at_stage_five(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(lab_seal="SL-9F3C-FFFF")
        self.assertIn(ctx.exception.code, ("LAB_SEAL_MISMATCH", "SEAL_CHANGED_IN_TRANSIT"))

    def test_certificate_without_seal_id_refused(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(coa_seal="SL-9F3C-0000")
        self.assertEqual(ctx.exception.code, "COA_SEAL_MISSING")

    def test_no_pack_for_clearance_date(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(clearance="2029-01-01T00:00:00Z")
        self.assertEqual(ctx.exception.code, "NO_PACK_FOR_DATE")

    def test_residue_above_limit_blocks_and_never_releases(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(analyte_a="0.900")
        self.assertEqual(ctx.exception.code, "RELEASE_REQUIRES_PASS")

    def test_single_signature_refused_at_stage_nine(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(single_signer=True)
        self.assertEqual(ctx.exception.code, "TWO_SIGNATURES_REQUIRED")

    def test_kill_switch_closes_release(self):
        with self.assertRaises(FailClosed) as ctx:
            run_all(kill_switch=True)
        self.assertEqual(ctx.exception.code, "KILL_SWITCH_PULLED")


class Verdict(unittest.TestCase):
    def test_value_inside_limit_passes(self):
        engine = run_all(analyte_a="0.120")["engine"]
        self.assertEqual(engine.verdict["outcome"], "PASS")

    def test_value_above_limit_is_blocked(self):
        from app.engine import evaluate

        pack = run_all()["engine"].pack["analytes"]
        outcome, reasons, rows = evaluate(
            {"analyte_a": {"value": "0.900", "unit": "mg/kg", "state": "present"}}, pack
        )
        self.assertEqual(outcome, "BLOCKED")
        self.assertIn("RESIDUE_ABOVE_LIMIT", reasons)
        self.assertEqual(rows[0]["result"], "ABOVE_LIMIT")

    def test_analyte_without_comparator_holds(self):
        from app.engine import evaluate

        pack = run_all()["engine"].pack["analytes"]
        outcome, reasons, _ = evaluate(
            {"analyte_z": {"value": "0.000", "unit": "mg/kg", "state": "not_detected"}}, pack
        )
        self.assertEqual(outcome, "HOLD")
        self.assertIn("ANALYTE_WITHOUT_COMPARATOR", reasons)


if __name__ == "__main__":
    unittest.main()
