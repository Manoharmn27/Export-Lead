"""Run one lot through the nine stages and print every value the thesis quotes.

    python -m app.demo
"""

from __future__ import annotations

import copy
import json
import pathlib

from .fixture import run_all
from .verify import verify_bundle

OUT = pathlib.Path("out")


def main() -> int:
    result = run_all()
    eng = result["engine"]
    bundle = result["bundle"]
    lot = eng.lot

    print("STAGE 1  lot identity")
    print(f"  supplier_token        {lot['supplier_token']}")
    print(f"  production_record_hash {lot['production_record_hash']}")

    print("STAGE 2  screen, enrolment, plan")
    print(f"  plan_hash             {eng.plan['plan_hash']}")
    print(f"  increments            {len(eng.plan['document']['increments'])}")

    print("STAGE 3  capture envelopes")
    for env in eng.envelopes:
        print(f"  {env['sub_sample']:<9} seal {env['seal_id']}  skew {env['skew_s']}s  flags {env['flags']}")

    print("STAGE 4  root hash")
    print(f"  canonical_bytes       {eng.root['canonical_bytes']}")
    print(f"  H0                    {eng.root['h0']}")
    print(f"  anchor                {eng.root['h0_anchor']['token'][:32]}…")

    print("STAGE 5  custody chain")
    for link in eng.chain:
        print(f"  H{link['n']}                    {link['hash']}")
    print(f"  certificate seal      {eng.lab['coa']['seal_id']}  scope {eng.lab['coa']['scope']}")

    print("STAGE 6  WORM lock and extraction")
    print(f"  artifact_digest       {eng.extraction['record']['artifact_digest']}")
    print(f"  extraction_hash       {eng.extraction['hash']}")

    print("STAGE 7  pack resolution")
    print(f"  clearance_date        {eng.clearance['value_utc']}")
    print(f"  pack                  {eng.pack['pack_id']} v{eng.pack['version']}  {eng.pack['hash']}")

    print("STAGE 8  verdict")
    print(f"  outcome               {eng.verdict['outcome']}")
    print(f"  reasons               {eng.verdict['reason_codes']}")
    print(f"  verdict_hash          {eng.verdict['hash']}")

    print("STAGE 9  release and bundle")
    print(f"  bundle_hash           {bundle['release']['bundle_hash']}")
    for sig in bundle["release"]["signatures"]:
        print(f"  signature {sig['class']:<8} {sig['key_id']}  {sig['sig'][:32]}…")

    OUT.mkdir(exist_ok=True)
    path = OUT / "bundle_LOT-4471.json"
    path.write_text(json.dumps(bundle, indent=2, sort_keys=True), encoding="utf-8")
    print(f"\nbundle written to {path}")

    print("\nOFFLINE VERIFY")
    report = verify_bundle(json.loads(path.read_text(encoding="utf-8")))
    for check in report["checks"]:
        print(f"  {'ok ' if check['ok'] else 'FAIL'} {check['name']} {check['note']}")
    print(f"  verdict {report['verdict']}  ok {report['ok']}")

    print("\nTAMPER TEST  one timestamp moved by one second")
    tampered = copy.deepcopy(bundle)
    tampered["manifest"]["chain"][0]["fields"][2][1] = "2026-12-11T08:40:13Z"
    report = verify_bundle(tampered)
    print(f"  ok {report['ok']}  failed {report['failed']}")
    return 0 if report["ok"] is False else 1


if __name__ == "__main__":
    raise SystemExit(main())
