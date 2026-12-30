"""The nine adjudication stages, in one place, in order.

Each stage takes the record of the stage before it, checks it, and writes one
new record. Every stage raises FailClosed and nothing else. A stage that cannot
check its input does not guess: it stops.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from .canon import (
    BUNDLE_HEADER,
    ENVELOPE_HEADER,
    EXTRACTION_HEADER,
    HANDOFF_HEADER,
    PACK_HEADER,
    ROOT_HEADER,
    VERDICT_HEADER,
    canon_json,
    gps_str,
    iso,
    parse_iso,
    q,
    set_digest,
    sha256_hex,
    struct_digest,
)
from .errors import FailClosed
from .keys import Registry, Signer
from .zones import check_key_separation

# Clock window, in seconds. Inside the soft window the two times travel in the
# bundle. Outside the hard window the envelope is refused.
WINDOW_SOFT_S = 30
WINDOW_HARD_S = 300

SUB_SAMPLES = ("BUYER", "LAB", "REFERENCE")

ROOT_FIELDS = (
    "supplier_token",
    "lot_id",
    "plan_hash",
    "sampler_id",
    "accred_ref",
    "quantity_mt",
    "gps",
    "captured_at",
    "received_at",
    "seal_set",
    "photo_set",
)


def supplier_token(vault_salt: str, supplier_id: str) -> str:
    """Keyed digest of the supplier id. The name stays in the vault.

    A keyed digest is one way. Without the salt it cannot be reversed, and the
    same supplier gives the same token, so lots can be grouped without names.
    """
    return "SUP-" + sha256_hex(f"{vault_salt}:{supplier_id}")[:16].upper()


def evaluate(analytes: dict, pack_analytes: dict) -> tuple[str, list[str], list[dict]]:
    """Compare extracted values against one signed pack. Four states, no fifth.

    Returns (outcome, reason codes, per-analyte rows). BLOCKED wins over HOLD,
    HOLD wins over PASS. A value is never rounded to make a comparison pass.
    """
    rows: list[dict] = []
    blocked = False
    hold = False
    reasons: list[str] = []

    for name in sorted(analytes):
        ev = analytes[name]
        rule = pack_analytes.get(name)
        row = {"analyte": name, "state": ev.get("state"), "unit": ev.get("unit")}

        if rule is None:
            hold = True
            reasons.append("ANALYTE_WITHOUT_COMPARATOR")
            row["result"] = "NO_COMPARATOR"
            rows.append(row)
            continue

        if ev.get("unit") != rule.get("unit"):
            hold = True
            reasons.append("UNIT_NOT_CONVERTIBLE")
            row["result"] = "UNIT_MISMATCH"
            rows.append(row)
            continue

        state = ev.get("state")
        if state in ("not_detected", "below_loq"):
            row["result"] = "WITHIN_LIMIT"
        elif state in ("equal", "present"):
            try:
                value = Decimal(str(ev.get("value")))
                limit = Decimal(str(rule.get("limit")))
            except (InvalidOperation, TypeError):
                hold = True
                reasons.append("VALUE_NOT_COMPARABLE")
                row["result"] = "NOT_COMPARABLE"
                rows.append(row)
                continue
            comparator = rule.get("comparator", "<=")
            passed = value <= limit if comparator == "<=" else value < limit
            row["result"] = "WITHIN_LIMIT" if passed else "ABOVE_LIMIT"
            if not passed:
                blocked = True
                reasons.append("RESIDUE_ABOVE_LIMIT")
        else:
            hold = True
            reasons.append("STATE_UNKNOWN")
            row["result"] = "UNKNOWN_STATE"

        rows.append(row)

    if not analytes:
        hold = True
        reasons.append("NO_ANALYTES")

    outcome = "BLOCKED" if blocked else ("HOLD" if hold else "PASS")
    return outcome, sorted(set(reasons)), rows


class Adjudication:
    """One lot, nine stages, one bundle. Nothing here holds a secret but a salt."""

    def __init__(self, registry: Registry, vault_salt: str, now: datetime | None = None):
        self.registry = registry
        self.vault_salt = vault_salt
        self.now = now or datetime.now(timezone.utc)
        self.lot: dict = {}
        self.plan: dict = {}
        self.envelopes: list[dict] = []
        self.root: dict = {}
        self.chain: list[dict] = []
        self.lab: dict = {}
        self.extraction: dict = {}
        self.pack: dict = {}
        self.clearance: dict = {}
        self.verdict: dict = {}
        self.verdict_history: list[dict] = []

    def to_dict(self) -> dict:
        return {
            "vault_salt": self.vault_salt,
            "now": iso(self.now),
            "lot": self.lot,
            "plan": self.plan,
            "envelopes": self.envelopes,
            "root": self.root,
            "chain": self.chain,
            "lab": self.lab,
            "extraction": self.extraction,
            "pack": self.pack,
            "clearance": self.clearance,
            "verdict": self.verdict,
            "verdict_history": self.verdict_history,
        }

    @classmethod
    def from_dict(cls, data: dict, registry: Registry) -> "Adjudication":
        eng = cls(registry, vault_salt=data.get("vault_salt", "vault-salt-local"),
                  now=parse_iso(data["now"]) if data.get("now") else None)
        eng.lot = data.get("lot", {})
        eng.plan = data.get("plan", {})
        eng.envelopes = data.get("envelopes", [])
        eng.root = data.get("root", {})
        eng.chain = data.get("chain", [])
        eng.lab = data.get("lab", {})
        eng.extraction = data.get("extraction", {})
        eng.pack = data.get("pack", {})
        eng.clearance = data.get("clearance", {})
        eng.verdict = data.get("verdict", {})
        eng.verdict_history = data.get("verdict_history", [])
        return eng

    # ------------------------------------------------------------------ S1
    def stage1_identity(
        self,
        *,
        lot_id: str,
        supplier_id: str,
        supplier_name: str,
        origin: str,
        production_date: str,
        lot_qty_mt,
        order_qty_mt,
        production_record: dict,
        buyer_ref: str,
        known_lot_ids=(),
    ) -> dict:
        """Lot identity. The quantity comes from the production record."""
        if lot_id in known_lot_ids:
            raise FailClosed("LOT_ID_REUSED", 1, "a minted lot id is never reused")
        try:
            qty = Decimal(str(lot_qty_mt))
        except InvalidOperation:
            raise FailClosed("LOT_QTY_INVALID", 1, "quantity is not a decimal")
        if qty <= 0:
            raise FailClosed("LOT_QTY_INVALID", 1, "quantity must be positive")
        if "quantity_mt" not in production_record:
            raise FailClosed("NO_PRODUCTION_BASIS", 1, "record carries no quantity")
        if q(production_record["quantity_mt"]) != q(qty):
            raise FailClosed(
                "LOT_QTY_NO_BASIS", 1, "lot quantity differs from production record"
            )

        self.lot = {
            "lot_id": lot_id,
            "supplier_token": supplier_token(self.vault_salt, supplier_id),
            "supplier_name_zone": "L",  # the name never leaves Zone L
            "supplier_name": supplier_name,
            "origin": origin,
            "production_date": production_date,
            "quantity_mt": q(qty),
            "order_qty_mt": q(order_qty_mt),
            "order_qty_note": "order quantity is not lot quantity",
            "production_record_hash": sha256_hex(canon_json(production_record)),
            "buyer_ref": buyer_ref,
        }
        return self.lot

    # ------------------------------------------------------------------ S2
    def stage2_screen_and_plan(
        self,
        *,
        sampler_id: str,
        accred_ref: str,
        allow_list: dict,
        sampler_is_supplier_contact: bool,
        sampler_works_at_testing_lab: bool,
        device_id: str,
        device_enrolled: bool,
        screen_assertion: dict,
        plan: dict,
    ) -> dict:
        """Screen the sampler, enrol the device, issue the written plan."""
        if sampler_is_supplier_contact:
            raise FailClosed("SAMPLER_NOT_INDEPENDENT", 2, "sampler is a supplier contact")
        if sampler_works_at_testing_lab:
            raise FailClosed("SAMPLER_AT_TESTING_LAB", 2, "sampler works at the lab")
        entry = allow_list.get(sampler_id)
        if entry is None or not entry.get("active"):
            raise FailClosed("SAMPLER_NOT_ALLOW_LISTED", 2, "no active allow-list entry")
        if entry.get("accred_ref") != accred_ref:
            raise FailClosed("ACCRED_REF_MISMATCH", 2, "accreditation does not match list")
        if not device_enrolled:
            raise FailClosed("DEVICE_NOT_ENROLLED", 2, "device key is not enrolled")

        asserted = screen_assertion.get("not_after")
        signed_by = screen_assertion.get("signed_by")
        if not asserted or not signed_by:
            raise FailClosed("SCREEN_ASSERTION_INCOMPLETE", 2, "assertion needs TTL and signer")
        if parse_iso(asserted) < self.now:
            raise FailClosed("SCREEN_ASSERTION_EXPIRED", 2, "assertion expired")

        for key in ("plan_id", "author", "basis", "increments", "jars", "mode", "jar_mass_kg"):
            if key not in plan:
                raise FailClosed("PLAN_INCOMPLETE", 2, f"plan has no {key}")
        if plan["author"] != sampler_id:
            raise FailClosed("PLAN_AUTHOR_MISMATCH", 2, "plan author is not the sampler")
        if plan.get("lot_id") != self.lot.get("lot_id"):
            raise FailClosed("PLAN_FOR_OTHER_LOT", 2, "plan names another lot")
        if len(plan["increments"]) < 1:
            raise FailClosed("PLAN_NO_INCREMENTS", 2, "plan has no increment")
        if plan["jars"] != len(SUB_SAMPLES):
            raise FailClosed("PLAN_JAR_COUNT", 2, "one jar per sub-sample")
        if Decimal(str(plan["jar_mass_kg"])) <= 0:
            raise FailClosed("PLAN_MASS_INVALID", 2, "jar mass must be positive")

        self.plan = {
            "document": plan,
            "plan_hash": sha256_hex(canon_json(plan)),
            "sampler_id": sampler_id,
            "accred_ref": accred_ref,
            "device_id": device_id,
            "screen_assertion": screen_assertion,
        }
        return self.plan

    # ------------------------------------------------------------------ S3
    def stage3_capture(self, envelopes: list[dict], *, received_at: str) -> list[dict]:
        """Verify the device signatures and accept one envelope per jar."""
        if len(envelopes) != len(SUB_SAMPLES):
            raise FailClosed("SUB_SAMPLE_COUNT", 3, "one envelope per sub-sample")
        seen_seals: set[str] = set()
        seen_photos: set[str] = set()
        gps_seen: set[str] = set()
        accepted: list[dict] = []

        for env in envelopes:
            content = {k: v for k, v in env.items() if k not in ("sig", "key_id", "h0")}
            message = ENVELOPE_HEADER + b"\x00" + canon_json(content)
            if not self.registry.verify(env.get("key_id", ""), message, env.get("sig", "")):
                raise FailClosed("DEVICE_SIGNATURE_INVALID", 3, "envelope signature fails")
            if self.registry.class_of(env["key_id"]) != "device":
                raise FailClosed("SIGNER_NOT_DEVICE", 3, "envelope signed by a non-device key")

            if env.get("lot_id") != self.lot.get("lot_id"):
                raise FailClosed("ENVELOPE_FOR_OTHER_LOT", 3, "lot id differs")
            if env.get("plan_hash") != self.plan.get("plan_hash"):
                raise FailClosed("PLAN_HASH_MISMATCH", 3, "plan changed after issue")
            if env.get("sampler_id") != self.plan.get("sampler_id"):
                raise FailClosed("SAMPLER_MISMATCH", 3, "envelope names another sampler")
            if env.get("device_id") != self.plan.get("device_id"):
                raise FailClosed("DEVICE_MISMATCH", 3, "envelope from another device")
            if env.get("sub_sample") not in SUB_SAMPLES:
                raise FailClosed("SUB_SAMPLE_UNKNOWN", 3, "not a planned sub-sample")
            if Decimal(str(env.get("mass_kg"))) != Decimal(str(self.plan["document"]["jar_mass_kg"])):
                raise FailClosed("JAR_MASS_MISMATCH", 3, "jar mass differs from the plan")

            seal = env.get("seal_id", "")
            if seal in seen_seals:
                raise FailClosed("DUPLICATE_SEAL_ID", 3, "one seal, one jar")
            seen_seals.add(seal)
            photo = env.get("seal_photo_sha256", "")
            if len(photo) != 64:
                raise FailClosed("PHOTO_DIGEST_MISSING", 3, "seal photo digest must be hex-64")
            if photo in seen_photos:
                raise FailClosed("DUPLICATE_PHOTO_DIGEST", 3, "one photo, one seal")
            seen_photos.add(photo)

            captured = parse_iso(env["captured_at"])
            skew = abs((parse_iso(received_at) - captured).total_seconds())
            flags = []
            if skew > WINDOW_HARD_S:
                raise FailClosed("CLOCK_OUTSIDE_WINDOW", 3, "device clock far from gate clock")
            if skew > WINDOW_SOFT_S:
                flags.append("CLOCK_FLAGGED")

            gps = gps_str(env["gps"]["lat"], env["gps"]["lon"])
            gps_seen.add(gps)

            accepted.append(
                {
                    **content,
                    "key_id": env["key_id"],
                    "sig": env["sig"],
                    "gps": gps,
                    "received_at": received_at,
                    "flags": flags,
                    "skew_s": int(skew),
                }
            )

        if len({env["sub_sample"] for env in accepted}) != len(SUB_SAMPLES):
            raise FailClosed("SUB_SAMPLE_SET", 3, "LAB, REFERENCE and BUYER are all needed")
        if len(gps_seen) != 1:
            raise FailClosed("GPS_SPLIT", 3, "jars of one lot were sealed at two places")

        self.envelopes = sorted(accepted, key=lambda e: e["sub_sample"])
        return self.envelopes

    # ------------------------------------------------------------------ S4
    def stage4_mint_root(self, *, tsa_signer: Signer) -> dict:
        """The gate mints H0. The phone never does."""
        if not self.envelopes:
            raise FailClosed("NO_ENVELOPE", 4, "no envelope to mint from")
        for env in self.envelopes:
            if env.get("h0"):
                raise FailClosed("H0_NOT_MINTED_AT_INTAKE", 4, "device offered a root hash")

        seals = [env["seal_id"] for env in self.envelopes]
        photos = [env["seal_photo_sha256"] for env in self.envelopes]
        if len(set(seals)) != len(seals):
            raise FailClosed("DUPLICATE_SEAL_ID", 4, "seal set is not a set")

        captured_at = min(env["captured_at"] for env in self.envelopes)
        received_at = max(env["received_at"] for env in self.envelopes)

        values = {
            "supplier_token": self.lot["supplier_token"],
            "lot_id": self.lot["lot_id"],
            "plan_hash": self.plan["plan_hash"],
            "sampler_id": self.plan["sampler_id"],
            "accred_ref": self.plan["accred_ref"],
            "quantity_mt": self.lot["quantity_mt"],
            "gps": self.envelopes[0]["gps"],
            "captured_at": captured_at,
            "received_at": received_at,
            "seal_set": set_digest(seals),
            "photo_set": set_digest(photos),
        }
        fields = [[name, values[name]] for name in ROOT_FIELDS]
        canon, h0 = struct_digest(ROOT_HEADER, [(f, v) for f, v in fields])

        anchor = tsa_signer.sign(h0.encode("ascii"))
        self.root = {
            "fields": fields,
            "canonical_bytes": len(canon),
            "h0": h0,
            "h0_anchor": {"key_id": tsa_signer.key_id, "token": anchor, "note": "local stand-in; RFC 3161 not contracted"},
            "captured_at": captured_at,
            "received_at": received_at,
        }
        return self.root

    # ------------------------------------------------------------------ S5
    def stage5_custody(self, handoffs: list[dict], *, lab_receipt: dict) -> dict:
        """Hash-chain every handoff, ending at the lab desk receipt."""
        if not handoffs:
            raise FailClosed("NO_HANDOFF", 5, "chain needs at least one link")
        seal_set = {env["seal_id"] for env in self.envelopes}
        prev_hash = self.root["h0"]
        prev_time = parse_iso(self.root["received_at"])
        chain = []

        for index, item in enumerate(handoffs, start=1):
            for key in ("actor", "at", "seal_id", "ref"):
                if key not in item:
                    raise FailClosed("HANDOFF_INCOMPLETE", 5, f"link {index} has no {key}")
            if item["seal_id"] not in seal_set:
                raise FailClosed("SEAL_NOT_IN_SET", 5, f"link {index} names an unknown seal")
            at = parse_iso(item["at"])
            if at < prev_time:
                raise FailClosed("TIME_GOES_BACKWARDS", 5, f"link {index} predates the last")
            if item.get("seal_broken"):
                raise FailClosed("SEAL_BROKEN", 5, f"link {index} reports a broken seal")

            fields = [
                ["link", str(index)],
                ["actor", item["actor"]],
                ["at", iso(at)],
                ["seal", item["seal_id"]],
                ["ref", item["ref"]],
                ["prev", prev_hash],
            ]
            _, link_hash = struct_digest(HANDOFF_HEADER, [(f, v) for f, v in fields])
            chain.append({"n": index, "fields": fields, "hash": link_hash})
            prev_hash = link_hash
            prev_time = at

        for key in ("seal_id", "seal_intact_photo_sha256", "received_at"):
            if key not in lab_receipt:
                raise FailClosed("LAB_RECEIPT_INCOMPLETE", 5, f"receipt has no {key}")
        if lab_receipt["seal_id"] not in seal_set:
            raise FailClosed("LAB_SEAL_MISMATCH", 5, "lab seal is not in the seal set")
        if lab_receipt["seal_id"] != handoffs[-1]["seal_id"]:
            raise FailClosed("SEAL_CHANGED_IN_TRANSIT", 5, "seal at desk differs from seal in transit")
        if lab_receipt.get("seal_broken"):
            raise FailClosed("SEAL_BROKEN_AT_LAB", 5, "lab reports a broken seal")

        coa = lab_receipt.get("coa", {})
        if coa.get("seal_id") != lab_receipt["seal_id"]:
            raise FailClosed("COA_SEAL_MISSING", 5, "certificate does not carry the seal id")
        if not coa.get("lab_accred") or not coa.get("scope"):
            raise FailClosed("LAB_SCOPE_MISSING", 5, "scope statement not supplied")
        if self.lot["origin"] and coa.get("scope") not in ("LOT", "SAMPLE"):
            raise FailClosed("LAB_SCOPE_UNKNOWN", 5, "scope must be LOT or SAMPLE")

        self.chain = chain
        self.lab = {
            "receipt": {k: lab_receipt[k] for k in ("seal_id", "seal_intact_photo_sha256", "received_at")},
            "coa": {
                "seal_id": coa["seal_id"],
                "lab_ref": coa.get("lab_ref", "LAB-REF"),
                "lab_accred": coa["lab_accred"],
                "scope": coa["scope"],
                "analytes": sorted(coa.get("analytes", [])),
                "issued_at": coa.get("issued_at", ""),
            },
        }
        return {"chain": self.chain, "lab": self.lab}

    # ------------------------------------------------------------------ S6
    def stage6_lock_and_extract(
        self,
        *,
        pdf_bytes: bytes,
        worm: dict,
        parsers: list[dict],
        authenticity_grade: str,
    ) -> dict:
        """Lock the original, then read it with two parsers, field by field."""
        if len(parsers) != 2:
            raise FailClosed("PARSER_COUNT", 6, "two independent parsers are required")
        if worm.get("mode") != "COMPLIANCE":
            raise FailClosed("WORM_NOT_LOCKED", 6, "object lock is not in compliance mode")
        if parse_iso(worm["retained_until"]) <= self.now:
            raise FailClosed("WORM_RETENTION_LAPSED", 6, "retention window has passed")
        if authenticity_grade not in ("A", "B", "C", "D"):
            raise FailClosed("AUTH_GRADE_UNKNOWN", 6, "grade must be A to D")

        artifact_digest = sha256_hex(pdf_bytes)
        merged: dict[str, dict] = {}
        names = {p["analytes"].get("seal_id") for p in parsers}
        if len(names) != 1 or None in names:
            raise FailClosed("EXTRACTION_CONFLICT", 6, "parsers read different seal ids")
        if names.pop() != self.lab["receipt"]["seal_id"]:
            raise FailClosed("COA_SEAL_MISMATCH", 6, "certificate seal is not the chain seal")

        left, right = parsers
        keys = set(left["analytes"]) | set(right["analytes"])
        keys.discard("seal_id")
        for name in sorted(keys):
            a = left["analytes"].get(name)
            b = right["analytes"].get(name)
            if a is None or b is None:
                raise FailClosed("EXTRACTION_CONFLICT", 6, f"{name} read by one parser")
            if q(a.get("value", "0")) != q(b.get("value", "0")):
                raise FailClosed("EXTRACTION_CONFLICT", 6, f"{name} value differs")
            if str(a.get("unit", "")).lower() != str(b.get("unit", "")).lower():
                raise FailClosed("EXTRACTION_CONFLICT", 6, f"{name} unit differs")
            if a.get("state") != b.get("state"):
                raise FailClosed("EXTRACTION_CONFLICT", 6, f"{name} state differs")
            merged[name] = {
                "value": q(a.get("value", "0")),
                "unit": str(a["unit"]).lower(),
                "state": a["state"],
                "uncertainty": q(a.get("uncertainty", "0")),
                "uncertainty_note": "reported, stored, never netted",
            }

        if not merged:
            raise FailClosed("NO_ANALYTE_EXTRACTED", 6, "no analyte in the certificate")
        if authenticity_grade == "D" and self.lab["coa"]["scope"] == "LOT":
            raise FailClosed("GRADE_D_AT_LOT_SCOPE", 6, "unsigned attachment cannot carry lot scope")

        record = {
            "parsers": [{"name": p["name"], "version": p["version"]} for p in parsers],
            "ordering": "canonical_sorted",
            "normalisation": "value:3dp,unit:lower,state:enum",
            "agreement": "per_field:value,unit,state",
            "authenticity_grade": authenticity_grade,
            "artifact_digest": artifact_digest,
            "analytes": merged,
        }
        fields = [
            ["artifact", artifact_digest],
            ["parsers", canon_json(record["parsers"]).decode()],
            ["analytes", canon_json(merged).decode()],
            ["grade", authenticity_grade],
            ["scope", self.lab["coa"]["scope"]],
        ]
        _, extraction_hash = struct_digest(EXTRACTION_HEADER, [(f, v) for f, v in fields])

        self.extraction = {
            "record": record,
            "fields": fields,
            "hash": extraction_hash,
            "worm": {
                "object_lock_id": worm["object_lock_id"],
                "retained_until": worm["retained_until"],
                "mode": worm["mode"],
            },
        }
        return self.extraction

    # ------------------------------------------------------------------ S7
    def stage7_resolve_pack(self, *, packs: list[dict], assertion: dict) -> dict:
        """Choose one signed pack for one authenticated clearance date."""
        digest = assertion.get("source_doc_sha256", "")
        if len(digest) != 64:
            raise FailClosed("ASSERTION_WITHOUT_DIGEST", 7, "date has no source digest")
        if not assertion.get("value_utc"):
            raise FailClosed("ASSERTION_WITHOUT_DATE", 7, "no clearance date")
        date = parse_iso(assertion["value_utc"])

        candidates = []
        for pack in packs:
            content = {k: v for k, v in pack.items() if k not in ("sig", "key_id")}
            message = PACK_HEADER + b"\x00" + canon_json(content)
            key_id = pack.get("key_id", "")
            if not self.registry.verify(key_id, message, pack.get("sig", "")):
                raise FailClosed("PACK_SIGNATURE_INVALID", 7, f"pack {pack.get('pack_id')} unsigned")
            if self.registry.class_of(key_id) != "rule":
                raise FailClosed("PACK_NOT_RULE_CLASS", 7, "pack signed by a non-rule key")
            try:
                starts = parse_iso(pack["valid_from"])
                ends = parse_iso(pack["valid_to"])
            except (KeyError, ValueError):
                raise FailClosed("PACK_WINDOW_INVALID", 7, "pack window is not readable")
            if starts <= date <= ends:
                candidates.append((starts, pack["version"], pack, sha256_hex(message)))

        if not candidates:
            raise FailClosed("NO_PACK_FOR_DATE", 7, "no pack is effective on that date")
        candidates.sort(key=lambda c: (c[0], c[1]))
        starts, version, pack, pack_hash = candidates[-1]

        self.clearance = {
            "value_utc": assertion["value_utc"],
            "source_doc_sha256": digest,
            "signed_by": assertion.get("signed_by", ""),
            "tolerance_hours": assertion.get("tolerance_hours", 0),
        }
        self.pack = {
            "pack_id": pack["pack_id"],
            "version": version,
            "regime": pack["regime"],
            "hash": pack_hash,
            "valid_from": pack["valid_from"],
            "valid_to": pack["valid_to"],
            "analytes": pack["analytes"],
        }
        return {"clearance": self.clearance, "pack": self.pack}

    def reevaluation_required(self, new_date_utc: str) -> bool:
        """True when the date moved across a pack boundary."""
        if not self.pack:
            raise FailClosed("NO_PACK_RESOLVED", 7, "resolve a pack before this call")
        inside = self.pack["valid_from"] <= new_date_utc <= self.pack["valid_to"]
        return not inside

    # ------------------------------------------------------------------ S8
    def stage8_verdict(self, *, evaluated_at: str) -> dict:
        """One table, one comparison, one outcome."""
        if not self.pack or not self.extraction:
            raise FailClosed("VERDICT_INPUTS_MISSING", 8, "pack or extraction absent")
        analytes = self.extraction["record"]["analytes"]
        outcome, reasons, rows = evaluate(analytes, self.pack["analytes"])
        fields = [
            ["pack_hash", self.pack["hash"]],
            ["extraction_hash", self.extraction["hash"]],
            ["clearance", self.clearance["value_utc"]],
            ["evaluated_at", evaluated_at],
            ["outcome", outcome],
            ["reasons", ",".join(reasons)],
            ["rows", canon_json(rows).decode()],
        ]
        _, verdict_hash = struct_digest(VERDICT_HEADER, [(f, v) for f, v in fields])
        self.verdict = {
            "outcome": outcome,
            "reason_codes": reasons,
            "rows": rows,
            "fields": fields,
            "hash": verdict_hash,
            "evaluated_at": evaluated_at,
            "pack_hash": self.pack["hash"],
            "clearance_utc": self.clearance["value_utc"],
            "claim": (
                f"Submitted evidence is consistent with rule set {self.pack['hash'][:16]} "
                f"effective {self.clearance['value_utc'][:10]} for destination "
                f"{self.pack['regime']} as evaluated on {evaluated_at}, for the analytes tested."
            ),
        }
        self.verdict_history.append(dict(self.verdict))
        return self.verdict

    # ------------------------------------------------------------------ S9
    def stage9_release(
        self,
        *,
        signers: list[Signer],
        related_party_disclosure: str,
        kill_switch_pulled: bool = False,
        enforce_key_separation: bool = False,
    ) -> dict:
        """Two signatures from two classes, then one offline bundle."""
        if kill_switch_pulled:
            raise FailClosed("KILL_SWITCH_PULLED", 9, "release path is closed")
        if enforce_key_separation:
            sep = check_key_separation(self.registry)
            if not sep["separated"]:
                raise FailClosed(
                    "RELEASE_KEY_SEPARATION_FAILED",
                    9,
                    "vault, rule and release keys must belong to three distinct holders",
                )
        if self.verdict.get("outcome") != "PASS":
            raise FailClosed("RELEASE_REQUIRES_PASS", 9, "a non-pass verdict never releases")
        classes = sorted(s.key_class for s in signers)
        if classes != ["deputy", "release"]:
            raise FailClosed("TWO_SIGNATURES_REQUIRED", 9, "release plus deputy, nothing else")
        if len({s.key_id for s in signers}) != 2:
            raise FailClosed("KEY_CLASSES_NOT_SEPARATED", 9, "one key signed twice")

        manifest = {
            "schema": "invictus.bundle.v1",
            "lot": {
                "lot_id": self.lot["lot_id"],
                "supplier_token": self.lot["supplier_token"],
                "origin": self.lot["origin"],
                "production_date": self.lot["production_date"],
                "quantity_mt": self.lot["quantity_mt"],
                "production_record_hash": self.lot["production_record_hash"],
                "buyer_ref": self.lot["buyer_ref"],
            },
            "plan": {"document": self.plan["document"], "plan_hash": self.plan["plan_hash"]},
            "envelopes": [
                {
                    "sub_sample": env["sub_sample"],
                    "seal_id": env["seal_id"],
                    "seal_photo_sha256": env["seal_photo_sha256"],
                    "captured_at": env["captured_at"],
                    "received_at": env["received_at"],
                    "flags": env["flags"],
                    "key_id": env["key_id"],
                }
                for env in self.envelopes
            ],
            "root": self.root,
            "chain": self.chain,
            "lab": self.lab,
            "extraction": self.extraction,
            "clearance": self.clearance,
            "pack": self.pack,
            "verdict": {
                "outcome": self.verdict["outcome"],
                "reason_codes": self.verdict["reason_codes"],
                "rows": self.verdict["rows"],
                "fields": self.verdict["fields"],
                "hash": self.verdict["hash"],
            },
            "claim": self.verdict["claim"],
            "non_claims": [
                "The sample does not prove that every bag of the lot is the same.",
                "A hash chain proves order and completeness, not honesty.",
                "The root hash is minted by this gate; a reader trusts that one act.",
            ],
            "related_party_disclosure": related_party_disclosure,
            "extraction_record_version": "1",
        }
        bundle_hash = sha256_hex(BUNDLE_HEADER + b"\x00" + canon_json(manifest))
        release = {
            "bundle_hash": bundle_hash,
            "signatures": [
                {
                    "key_id": s.key_id,
                    "class": s.key_class,
                    "holder": s.holder,
                    "sig": s.sign(bundle_hash.encode("ascii")),
                }
                for s in signers
            ],
        }
        return {
            "manifest": manifest,
            "release": release,
            "published_keys": self.registry.published(),
        }
