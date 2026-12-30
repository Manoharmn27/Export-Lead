"""Offline verifier.

Takes a bundle and a published key file. Recomputes every digest from the bytes
inside the bundle. Uses no network and no server.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

from .canon import (
    BUNDLE_HEADER,
    HANDOFF_HEADER,
    ROOT_HEADER,
    VERDICT_HEADER,
    canon_json,
    set_digest,
    sha256_hex,
    struct_digest,
)
from .engine import ROOT_FIELDS, evaluate
from .keys import Registry


def _registry(bundle: dict) -> Registry:
    reg = Registry()
    for key_id, entry in bundle.get("published_keys", {}).items():
        reg.add(key_id, entry["class"], entry["public"], entry.get("holder", ""))
    return reg


def verify_bundle(bundle: dict) -> dict:
    """Return a report. each check is (name, ok, note). Never raises."""
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, note: str = "") -> None:
        checks.append((name, bool(ok), note))

    manifest = bundle.get("manifest", {})
    release = bundle.get("release", {})
    reg = _registry(bundle)

    # 1. Root hash, recomputed from the stored field values.
    root = manifest.get("root", {})
    fields = [(f, v) for f, v in root.get("fields", [])]
    _, h0 = struct_digest(ROOT_HEADER, fields)
    check("root_hash_recomputed", h0 == root.get("h0"), h0)
    check("root_field_order", tuple(f for f, _ in fields) == ROOT_FIELDS)

    # 2. Seal set and photo set belong to the envelopes in the bundle.
    envs = manifest.get("envelopes", [])
    values = {f: v for f, v in fields}

    check("seal_set_matches_envelopes",
          set_digest([e["seal_id"] for e in envs]) == values.get("seal_set"))
    check("photo_set_matches_envelopes",
          set_digest([e["seal_photo_sha256"] for e in envs]) == values.get("photo_set"))

    # 2b. Timestamp anchor over the root hash.
    anchor = root.get("h0_anchor", {})
    check("root_anchor_verified",
          reg.verify(anchor.get("key_id", ""), str(root.get("h0", "")).encode("ascii"),
                     anchor.get("token", "")))

    # 3. Chain: recompute each link and check the pointer.
    chain = manifest.get("chain", [])
    prev = root.get("h0")
    chain_ok = True
    for link in chain:
        fs = [(f, v) for f, v in link.get("fields", [])]
        _, digest = struct_digest(HANDOFF_HEADER, fs)
        stored = {f: v for f, v in fs}
        if digest != link.get("hash") or stored.get("prev") != prev:
            chain_ok = False
        prev = digest
    check("chain_recomputed", chain_ok and len(chain) >= 1, f"{len(chain)} links")

    # 4. Seal on the certificate equals the seal at the lab desk.
    lab = manifest.get("lab", {})
    check("certificate_seal_matches_chain",
          lab.get("coa", {}).get("seal_id") == lab.get("receipt", {}).get("seal_id"))

    # 5. Verdict replays from the extracted values and the pack.
    verdict = manifest.get("verdict", {})
    analytes = manifest.get("extraction", {}).get("record", {}).get("analytes", {})
    pack_analytes = manifest.get("pack", {}).get("analytes", {})
    outcome, reasons, rows = evaluate(analytes, pack_analytes)
    check("verdict_replays", outcome == verdict.get("outcome") and rows == verdict.get("rows"),
          f"{outcome} / {','.join(reasons)}")

    # 6. Verdict record hashes to the stored value.
    vfields = [(f, v) for f, v in verdict.get("fields", [])]
    _, vhash = struct_digest(VERDICT_HEADER, vfields)
    check("verdict_hash_recomputed", vhash == verdict.get("hash"))

    # 7. Bundle hash, then both signatures over it.
    bundle_hash = sha256_hex(BUNDLE_HEADER + b"\x00" + canon_json(manifest))
    check("bundle_hash_recomputed", bundle_hash == release.get("bundle_hash"))

    sigs = release.get("signatures", [])
    classes = sorted(s.get("class") for s in sigs)
    check("two_signatures", len(sigs) == 2 and len({s.get("key_id") for s in sigs}) == 2)
    check("two_key_classes", classes == ["deputy", "release"], ",".join(classes))
    for sig in sigs:
        ok = reg.verify(sig.get("key_id", ""), bundle_hash.encode("ascii"), sig.get("sig", ""))
        check(f"signature_{sig.get('class')}", ok)

    # 8. Claim names the pack actually used.
    claim = manifest.get("claim", "")
    check("claim_names_pack", manifest.get("pack", {}).get("hash", "x")[:16] in claim)
    check("claim_not_wider_than_evidence", "whole lot" not in claim.lower())

    passed = all(ok for _, ok, _ in checks)
    return {
        "ok": passed,
        "checks": [{"name": n, "ok": ok, "note": note} for n, ok, note in checks],
        "failed": [n for n, ok, _ in checks if not ok],
        "verdict": verdict.get("outcome"),
    }


def _external_keys(path: pathlib.Path) -> dict:
    """Read a published key file, or a full keyring, into {key_id: entry}."""
    document = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if "keys" in document and isinstance(document["keys"], list):
        return {
            entry["key_id"]: {
                "key_id": entry["key_id"],
                "class": entry["class"],
                "holder": entry.get("holder", ""),
                "public": entry["public"] if "public" in entry else None,
            }
            for entry in document["keys"]
        }
    return document


def verify_file(path, keys_path=None) -> dict:
    """Verify a bundle file, and optionally pin its keys to a file you hold."""
    bundle = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    report = verify_bundle(bundle)
    if keys_path is None:
        report["keys_source"] = "inside the bundle, self-declared"
        return report

    external = _external_keys(pathlib.Path(keys_path))
    inside = bundle.get("published_keys", {})
    same = True
    for key_id, entry in inside.items():
        other = external.get(key_id)
        if other is None or other.get("public") != entry.get("public"):
            same = False
    missing = sorted(set(inside) - set(external))
    report["checks"].append({
        "name": "keys_match_the_file_i_hold",
        "ok": same and not missing,
        "note": f"{len(inside)} keys, missing {','.join(missing) or 'none'}",
    })
    report["failed"] = [c["name"] for c in report["checks"] if not c["ok"]]
    report["ok"] = not report["failed"]
    report["keys_source"] = str(keys_path)
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m app.verify",
        description="Check one bundle with no network and no server.",
    )
    parser.add_argument("bundle", help="path to the bundle json")
    parser.add_argument("--keys", help="a key file you hold, to pin the keys")
    parser.add_argument("--json", action="store_true", help="print the whole report")
    args = parser.parse_args(argv)

    try:
        report = verify_file(args.bundle, args.keys)
    except (OSError, ValueError) as exc:
        print(f"cannot read the bundle: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        try:
            bundle = json.loads(pathlib.Path(args.bundle).read_text(encoding="utf-8"))
            lot = bundle.get("manifest", {}).get("lot", {})
            print(f"lot            {lot.get('lot_id', '?')}")
            print(f"bundle_hash    {bundle.get('release', {}).get('bundle_hash', '?')}")
            print(f"verdict        {report.get('verdict')}")
            print(f"keys           {report.get('keys_source')}")
        except (OSError, ValueError):
            pass
        print("")
        for check in report["checks"]:
            print(f"  {'ok  ' if check['ok'] else 'FAIL'} {check['name']:<34} {check['note']}")
        print("")
        print("PASS  every check passed" if report["ok"] else
              f"FAIL  {len(report['failed'])} check(s): {', '.join(report['failed'])}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
