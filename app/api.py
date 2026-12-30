"""Invictus Gate p3.0: nine-stage adjudication server, persistence, and zone firewall.

    python -m app.api --port 8088

Every endpoint calls one method of `Adjudication`. No rule lives in this file:
the digest, the limits and the fail-closed codes stay in the engine, so a bundle
made over HTTP and a bundle made in process are the same bytes.
"""

from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import threading
import traceback
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .canon import ENVELOPE_HEADER, PACK_HEADER, canon_json, sha256_hex
from .engine import Adjudication
from .errors import FailClosed
from .keyring import fingerprint, generate, signers_from
from .keys import Signer
from .storage import GateStorage
from .verify import verify_bundle
from .zones import (
    LIFECYCLE_STATES,
    SQUAD_ROSTER,
    can_transition,
    check_key_separation,
    redact_for_zone_c,
    redact_for_zone_l,
    scan_payload,
)

VERSION = "p3.0"
WEB = pathlib.Path(__file__).resolve().parent / "web"
MEDIA = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".webmanifest": "application/manifest+json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}
OUT = pathlib.Path("out/api")
DEFAULT_DB = pathlib.Path("out/invictus_gate.db")
DEFAULT_WORM = pathlib.Path("out/worm")
MAX_BODY = 8 * 1024 * 1024


class Refused(Exception):
    """An answer with a status and nothing else. The engine decides the rest."""

    def __init__(self, status: int, payload: dict) -> None:
        self.status = status
        self.payload = payload


class Session:
    def __init__(
        self,
        engine: Adjudication,
        signers: dict,
        *,
        stage: int = 0,
        lifecycle: str = "DISCOVERED",
        bundle: dict | None = None,
        token: str | None = None,
        updated_utc: str | None = None,
        settlement: dict | None = None,
    ) -> None:
        self.engine = engine
        self.signers = signers
        self.stage = stage
        self.lifecycle = lifecycle
        self.bundle = bundle
        self.token = token
        self.updated_utc = updated_utc or _utc_now()
        self.settlement = settlement or {}


class Store:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}
        self.lock = threading.Lock()

    def add(self, session: Session) -> None:
        with self.lock:
            self.sessions[session.engine.lot["lot_id"]] = session

    def get(self, lot_id: str) -> Session:
        session = self.sessions.get(lot_id)
        if session is None:
            raise Refused(404, {"error": "LOT_NOT_FOUND", "lot_id": lot_id})
        return session


def _need(body: dict, *names: str) -> None:
    missing = [n for n in names if n not in body]
    if missing:
        raise Refused(400, {"error": "FIELD_MISSING", "fields": missing})


def _required(body: dict, *names: str) -> None:
    missing = [n for n in names if not body.get(n) and body.get(n) != 0]
    if missing:
        raise Refused(400, {"error": "FIELD_EMPTY", "fields": missing})


def _after(session: Session, stage: int) -> None:
    """Refuse a stage that runs before the stage it depends on."""
    if session.stage < stage:
        raise Refused(409, {"error": "STAGE_OUT_OF_ORDER", "stage": session.stage,
                            "needs": stage,
                            "note": "call the earlier stage first"})


def _envelope_content(session: Session, spec: dict) -> dict:
    """The exact fields the gate will hash. Strings only, so any language agrees."""
    engine = session.engine
    plan = engine.plan
    document = plan["document"]
    _required(spec, "sub_sample", "seal_id", "captured_at", "gps")
    increments = [[str(inc["n"]), str(inc["position"])]
                  for inc in document.get("increments", [])][:5]
    return {
        "envelope_id": f"env-{spec['sub_sample'].lower()}",
        "lot_id": engine.lot["lot_id"],
        "plan_hash": plan["plan_hash"],
        "sub_sample": spec["sub_sample"],
        "sampler_id": plan["sampler_id"],
        "accred_ref": plan["accred_ref"],
        "device_id": plan["device_id"],
        "seal_id": spec["seal_id"],
        "seal_photo_sha256": spec.get("seal_photo_sha256")
        or sha256_hex(f"photo-of-{spec['seal_id']}-closed"),
        "increments": increments,
        "mass_kg": spec.get("mass_kg", document.get("jar_mass_kg", "1.000")),
        "gps": {key: str(value) for key, value in spec["gps"].items()},
        "captured_at": spec["captured_at"],
    }


def _envelope(session: Session, spec: dict) -> dict:
    """Build one envelope at the gate, signed by a key the gate holds."""
    content = _envelope_content(session, spec)
    device = session.signers["device"]
    message = ENVELOPE_HEADER + b"\x00" + canon_json(content)
    return {**content, "key_id": device.key_id, "sig": device.sign(message)}


def _signed_pack(signers: dict, pack: dict) -> dict:
    rule = signers["rule"]
    return {**pack, "key_id": rule.key_id,
            "sig": rule.sign(PACK_HEADER + b"\x00" + canon_json(pack))}


def _pilot_turmeric_pack(signers: dict) -> dict:
    """Illustrative signed rule pack for HS 0910 30 00 (marked stand-in until D-1/D-2/D-3)."""
    pack = {
        "pack_id": "PK-EU-TURM-v1",
        "version": 1,
        "regime": "EU",
        "hs_code": "0910 30 00",
        "commodity": "Turmeric (Curcuma longa)",
        "valid_from": "2026-01-01T00:00:00Z",
        "valid_to": "2027-12-31T23:59:59Z",
        "analytes": {
            "analyte_a": {
                "limit": "0.500",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "Reg. (EC) 396/2005 stand-in (awaiting counsel sign-off)",
            },
            "analyte_b": {
                "limit": "0.100",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "Reg. (EC) 396/2005 stand-in (awaiting counsel sign-off)",
            },
            "chlorpyrifos": {
                "limit": "0.010",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "Reg. (EC) 396/2005 LOQ 0.010 mg/kg",
            },
            "ethylene_oxide": {
                "limit": "0.020",
                "unit": "mg/kg",
                "comparator": "<=",
                "citation": "Reg. (EC) 396/2005 LOQ 0.020 mg/kg",
            },
        },
    }
    return _signed_pack(signers, pack)


class Api:
    """The endpoints. Each one returns a dict and touches one stage."""

    def __init__(
        self,
        registry,
        signers: dict,
        keyring_source: str,
        storage: GateStorage | None = None,
        out_dir: pathlib.Path = OUT,
    ) -> None:
        self.registry = registry
        self.signers = signers
        self.keyring_source = keyring_source
        self.storage = storage
        self.out_dir = pathlib.Path(out_dir)
        self.store = Store()
        self.paired: dict[str, Signer] = {}
        self.started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.kill_switch: dict = {
            "pulled": False,
            "pulled_by": None,
            "pulled_at": None,
            "reason": None,
            "history": [],
        }
        if self.storage is not None:
            saved_ks = self.storage.get_state("kill_switch")
            if isinstance(saved_ks, dict):
                self.kill_switch = saved_ks
            for row in self.storage.load_all_lots():
                state_dict = dict(row["state"])
                settlement = state_dict.pop("settlement", {})
                eng = Adjudication.from_dict(state_dict, self.registry)
                self.store.add(
                    Session(
                        eng,
                        self.signers,
                        stage=row["stage"],
                        lifecycle=row["lifecycle"],
                        bundle=row["bundle"],
                        token=row["token"],
                        updated_utc=row["updated_utc"],
                        settlement=settlement,
                    )
                )

    def _persist(
        self,
        session: Session,
        event_type: str,
        actor: str,
        payload: dict,
    ) -> None:
        session.updated_utc = _utc_now()
        if self.storage is None:
            return
        state = session.engine.to_dict()
        state["settlement"] = session.settlement
        self.storage.save_lot(
            lot_id=session.engine.lot["lot_id"],
            stage=session.stage,
            lifecycle=session.lifecycle,
            token=session.token,
            state=state,
            bundle=session.bundle,
        )
        self.storage.append_ledger(
            lot_id=session.engine.lot["lot_id"],
            event_type=event_type,
            actor=actor,
            payload=payload,
            signer=self.signers.get("rule"),
        )

    def _record_refusal(self, lot_id: str, exc: FailClosed) -> None:
        session = self.store.sessions.get(lot_id)
        if session is None:
            return
        if exc.code in ("EXTRACTION_CONFLICT",):
            session.lifecycle = "CONFLICT_ESCALATE"
        elif session.lifecycle != "BLOCKED":
            session.lifecycle = "HOLD"
        self._persist(
            session,
            "STAGE_REFUSED",
            f"Stage {exc.stage}",
            {"code": exc.code, "stage": exc.stage, "detail": exc.detail},
        )

    # ---------------------------------------------------------------- basics
    def health(self, match, body) -> dict:
        return {
            "ok": True,
            "service": "invictus-adjudication",
            "version": VERSION,
            "started_utc": self.started,
            "lots": len(self.store.sessions),
            "kill_switch": self.kill_switch,
            "key_separation": check_key_separation(self.registry),
            "keyring": {"source": self.keyring_source,
                        "fingerprint": fingerprint_from(self.signers)},
        }

    def keys(self, match, body) -> dict:
        return {
            "keyring": {"source": self.keyring_source,
                        "fingerprint": fingerprint_from(self.signers)},
            "key_separation": check_key_separation(self.registry),
            "published": self.registry.published(),
            "note": "a bundle carries its own copy of these public keys; pin them to a file you hold",
        }

    def architecture(self, match, body) -> dict:
        return {
            "version": VERSION,
            "governing_law": "AI assists, deterministic code verifies, evidence proves, humans release.",
            "squad": list(SQUAD_ROSTER),
            "lifecycle_states": list(LIFECYCLE_STATES),
            "key_separation": check_key_separation(self.registry),
            "kill_switch": self.kill_switch,
            "pilot_pack": _pilot_turmeric_pack(self.signers),
        }

    # ---------------------------------------------------------------- lots list / detail
    def list_lots(self, match, body) -> dict:
        items = []
        with self.store.lock:
            sessions = list(self.store.sessions.values())
        for s in sorted(sessions, key=lambda x: x.updated_utc, reverse=True):
            eng = s.engine
            items.append({
                "lot_id": eng.lot.get("lot_id"),
                "supplier_token": eng.lot.get("supplier_token"),
                "origin": eng.lot.get("origin"),
                "quantity_mt": eng.lot.get("quantity_mt"),
                "stage": s.stage,
                "lifecycle": s.lifecycle,
                "verdict": eng.verdict.get("outcome"),
                "token": s.token,
                "updated_utc": s.updated_utc,
            })
        return {"lots": items}

    def lot_detail(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        eng = session.engine
        raw_state = eng.to_dict()
        sup_tok = eng.lot.get("supplier_token", "SUP-TOKEN")
        worm_objects = (
            self.storage.list_worm_objects(match["lot"])
            if self.storage is not None
            else []
        )
        return {
            "lot_id": match["lot"],
            "stage": session.stage,
            "lifecycle": session.lifecycle,
            "token": session.token,
            "updated_utc": session.updated_utc,
            "settlement": session.settlement,
            "zones": {
                "R": {
                    "key_separation": check_key_separation(self.registry),
                    "h0": eng.root.get("h0"),
                    "supplier_token": sup_tok,
                    "kill_switch": self.kill_switch,
                },
                "L": redact_for_zone_l({
                    "lot": eng.lot,
                    "plan": eng.plan,
                    "envelopes": eng.envelopes,
                    "chain": eng.chain,
                }),
                "C": redact_for_zone_c({
                    "lot": eng.lot,
                    "lab": eng.lab,
                    "extraction": eng.extraction,
                    "pack": eng.pack,
                    "clearance": eng.clearance,
                    "verdict": eng.verdict,
                    "settlement": session.settlement,
                }, supplier_token=sup_tok),
            },
            "state": raw_state,
            "bundle": session.bundle,
            "worm_objects": worm_objects,
        }

    # ---------------------------------------------------------------- stages
    def create_lot(self, match, body) -> dict:
        _required(body, "lot_id", "supplier_id", "supplier_name", "origin",
                  "production_date", "lot_qty_mt", "order_qty_mt", "production_record")
        with self.store.lock:
            if body["lot_id"] in self.store.sessions:
                raise Refused(409, {"error": "LOT_EXISTS", "lot_id": body["lot_id"]})
        engine = Adjudication(
            self.registry,
            vault_salt=body.get("vault_salt", "vault-salt-local"),
            now=_parse_now(body.get("now")),
        )
        lot = engine.stage1_identity(
            lot_id=body["lot_id"],
            supplier_id=body["supplier_id"],
            supplier_name=body["supplier_name"],
            origin=body["origin"],
            production_date=body["production_date"],
            lot_qty_mt=body["lot_qty_mt"],
            order_qty_mt=body["order_qty_mt"],
            production_record=body["production_record"],
            buyer_ref=body.get("buyer_ref", ""),
        )
        session = Session(engine, self.signers, stage=1, lifecycle="DISCOVERED")
        self.store.add(session)
        self._persist(
            session,
            "LOT_REGISTERED",
            "Node 4 (Pareekshith)",
            {"lot_id": lot["lot_id"], "supplier_token": lot["supplier_token"], "quantity_mt": lot["quantity_mt"]},
        )
        return {"stage": 1, "lifecycle": session.lifecycle, "lot": lot}

    def plan(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _required(body, "sampler_id", "accred_ref", "device_id", "plan")
        try:
            plan = session.engine.stage2_screen_and_plan(
                sampler_id=body["sampler_id"],
                accred_ref=body["accred_ref"],
                allow_list=body.get("allow_list", {body["sampler_id"]: {"active": True,
                                                                       "accred_ref": body["accred_ref"]}}),
                sampler_is_supplier_contact=bool(body.get("sampler_is_supplier_contact", False)),
                sampler_works_at_testing_lab=bool(body.get("sampler_works_at_testing_lab", False)),
                device_id=body["device_id"],
                device_enrolled=bool(body.get("device_enrolled", True)),
                screen_assertion=body.get("screen_assertion", {}),
                plan=body["plan"],
            )
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 2
        session.lifecycle = "SCREENED"
        self._persist(
            session,
            "SCREEN_AND_PLAN",
            "Node 4 (Pareekshith)",
            {"plan_hash": plan["plan_hash"], "sampler_id": plan["sampler_id"]},
        )
        return {"stage": 2, "lifecycle": session.lifecycle, "plan_hash": plan["plan_hash"],
                "increments": len(plan["document"].get("increments", []))}

    def capture(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 2)
        _required(body, "received_at", "gps")
        specs = body.get("envelopes") or [{"sub_sample": s} for s in
                                          ("BUYER", "LAB", "REFERENCE")]
        envelopes = []
        for spec in specs:
            if spec.get("sig") and spec.get("key_id"):
                envelopes.append(spec)
                continue
            merged = {"captured_at": body["received_at"], "gps": body["gps"], **spec}
            envelopes.append(_envelope(session, merged))
        try:
            accepted = session.engine.stage3_capture(envelopes, received_at=body["received_at"])
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 3
        session.lifecycle = "SAMPLED"
        self._persist(
            session,
            "ENVELOPES_CAPTURED",
            "Sampler + Node 1",
            {"seals": [e["seal_id"] for e in accepted]},
        )
        return {"stage": 3, "lifecycle": session.lifecycle, "accepted": [
            {"sub_sample": e["sub_sample"], "seal_id": e["seal_id"],
             "skew_s": e["skew_s"], "flags": e["flags"]} for e in accepted]}

    def prepare(self, match, body) -> dict:
        """Hand the phone the exact bytes it must sign. Nothing is recorded yet."""
        session = self.store.get(match["lot"])
        _after(session, 2)
        _required(body, "received_at", "gps")
        specs = body.get("envelopes") or []
        if len(specs) != 3:
            raise Refused(400, {"error": "THREE_ENVELOPES", "got": len(specs)})
        prepared = []
        for spec in specs:
            merged = {"captured_at": body["received_at"], "gps": body["gps"], **spec}
            _required(merged, "sub_sample", "seal_id", "seal_photo_sha256")
            prepared.append(_envelope_content(session, merged))
        return {"stage": 2, "header": ENVELOPE_HEADER.decode("ascii"),
                "envelopes": prepared,
                "sign_with": "ed25519 over header + 0x00 + canonical json"}

    def pair(self, match, body) -> dict:
        """Give one phone its own device key. The seed leaves once, and only once."""
        token = (body.get("label") or "phone").strip()[:24]
        key_id = f"KEY-DEV-{sha256_hex(str(body.get('label', '')) + str(len(self.paired)))[:8].upper()}"
        signer = Signer.generate(key_id, "device", token)
        self.registry.add_signer(signer)
        self.paired[key_id] = signer
        return {
            "key_id": key_id,
            "seed_hex": signer.seed_hex(),
            "public": signer.public_hex,
            "device_id": "DEV-" + key_id[-8:],
            "note": "pilot pairing: this seed is shown once. A production phone keeps the key in its secure element.",
        }

    def mint(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 3)
        try:
            root = session.engine.stage4_mint_root(tsa_signer=session.signers["timestamp"])
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 4
        self._persist(
            session,
            "H0_MINTED",
            "Node 0 (Manohar MN)",
            {"h0": root["h0"], "canonical_bytes": root["canonical_bytes"]},
        )
        return {"stage": 4, "lifecycle": session.lifecycle, "h0": root["h0"],
                "fields": len(root["fields"]),
                "canonical_bytes": root["canonical_bytes"],
                "anchor_key": root["h0_anchor"]["key_id"]}

    def custody(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 4)
        _required(body, "handoffs", "lab_receipt")
        try:
            lab = session.engine.stage5_custody(body["handoffs"], lab_receipt=body["lab_receipt"])
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 5
        self._persist(
            session,
            "CUSTODY_LOCKED",
            "Node 4 (Pareekshith)",
            {"links": len(lab["chain"]), "seal_id": lab["lab"]["receipt"]["seal_id"]},
        )
        return {"stage": 5, "lifecycle": session.lifecycle,
                "links": len(lab["chain"]), "lab": lab["lab"]}

    def coa(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 5)
        _required(body, "worm", "parsers", "authenticity_grade")
        if body.get("coa_pdf_base64"):
            pdf = base64.b64decode(body["coa_pdf_base64"])
        elif body.get("coa_pdf_text"):
            pdf = body["coa_pdf_text"].encode("utf-8")
        else:
            raise Refused(400, {"error": "COA_BYTES_MISSING",
                                "detail": "send coa_pdf_base64 or coa_pdf_text"})

        worm_record = dict(body["worm"])
        if self.storage is not None and worm_record.get("mode") == "COMPLIANCE":
            try:
                stored_worm = self.storage.lock_worm_object(
                    object_lock_id=worm_record["object_lock_id"],
                    lot_id=match["lot"],
                    data=pdf,
                    mode=worm_record["mode"],
                    retained_until=worm_record["retained_until"],
                )
                worm_record["disk_path"] = stored_worm["disk_path"]
            except ValueError as exc:
                raise FailClosed("WORM_IMMUTABLE_CONFLICT", 6, str(exc))

        try:
            extraction = session.engine.stage6_lock_and_extract(
                pdf_bytes=pdf,
                worm=worm_record,
                parsers=body["parsers"],
                authenticity_grade=body["authenticity_grade"],
            )
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 6
        session.lifecycle = "EVIDENCE_LOCKED"
        self._persist(
            session,
            "COA_WORM_EXTRACTED",
            "Node 5 (Rakshith Sindhe E)",
            {"artifact_digest": extraction["record"]["artifact_digest"],
             "extraction_hash": extraction["hash"]},
        )
        return {"stage": 6, "lifecycle": session.lifecycle,
                "artifact_digest": extraction["record"]["artifact_digest"],
                "extraction_hash": extraction["hash"],
                "worm_disk_path": worm_record.get("disk_path")}

    def packs(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 6)
        _required(body, "packs", "assertion")
        signed = []
        for pack in body["packs"]:
            if pack.get("sig") and pack.get("key_id"):
                signed.append(pack)
            else:
                signed.append(_signed_pack(session.signers, pack))
        try:
            resolved = session.engine.stage7_resolve_pack(packs=signed, assertion=body["assertion"])
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 7
        pack = resolved["pack"]
        self._persist(
            session,
            "PACK_RESOLVED",
            "Node 2 (Trisha JM)",
            {"pack_id": pack["pack_id"], "pack_hash": pack["hash"],
             "clearance": resolved["clearance"]["value_utc"]},
        )
        return {"stage": 7, "lifecycle": session.lifecycle,
                "pack_id": pack["pack_id"], "version": pack["version"],
                "regime": pack["regime"], "hash": pack["hash"],
                "valid_from": pack["valid_from"], "valid_to": pack["valid_to"],
                "clearance": resolved["clearance"]}

    def verdict(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 7)
        try:
            result = session.engine.stage8_verdict(
                evaluated_at=body.get("evaluated_at") or _utc_now())
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        session.stage = 8
        if result["outcome"] == "BLOCKED":
            session.lifecycle = "BLOCKED"
        elif result["outcome"] == "HOLD":
            session.lifecycle = "HOLD"
        else:
            session.lifecycle = "ADJUDICATED"
        self._persist(
            session,
            "VERDICT_EVALUATED",
            "Nodes 5 & 2 (Rakshith & Trisha JM)",
            {"outcome": result["outcome"], "reason_codes": result["reason_codes"], "hash": result["hash"]},
        )
        return {"stage": 8, "lifecycle": session.lifecycle,
                "outcome": result["outcome"],
                "reason_codes": result["reason_codes"],
                "rows": result["rows"], "hash": result["hash"]}

    def reevaluate(self, match, body) -> dict:
        """C-3 / OD-49: Clearance-date drift check and append-only re-evaluation."""
        session = self.store.get(match["lot"])
        _after(session, 7)
        _required(body, "assertion")
        new_date = body["assertion"].get("value_utc", "")
        drifted = session.engine.reevaluation_required(new_date)
        packs = body.get("packs") or [_pilot_turmeric_pack(session.signers)]
        signed = [
            p if (p.get("sig") and p.get("key_id")) else _signed_pack(session.signers, p)
            for p in packs
        ]
        if drifted:
            session.lifecycle = "REEVALUATION_REQUIRED"
        resolved = session.engine.stage7_resolve_pack(packs=signed, assertion=body["assertion"])
        result = session.engine.stage8_verdict(evaluated_at=_utc_now())
        session.stage = 8
        session.lifecycle = "BLOCKED" if result["outcome"] == "BLOCKED" else (
            "HOLD" if result["outcome"] == "HOLD" else "ADJUDICATED"
        )
        self._persist(
            session,
            "VERDICT_REEVALUATED",
            "Node 2 (Trisha JM)",
            {"drifted": drifted, "new_clearance": new_date, "outcome": result["outcome"], "hash": result["hash"]},
        )
        return {
            "drifted": drifted,
            "lifecycle": session.lifecycle,
            "pack": resolved["pack"]["pack_id"],
            "verdict": result["outcome"],
            "verdict_history_count": len(session.engine.verdict_history),
        }

    def release(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _after(session, 8)
        _required(body, "related_party_disclosure")
        signers = [session.signers["release"], session.signers["deputy"]]
        if body.get("single_signer"):
            signers = signers[:1]
        pulled = bool(self.kill_switch.get("pulled")) or bool(body.get("kill_switch_pulled", False))
        enforce_sep = bool(body.get("enforce_key_separation", False))
        try:
            bundle = session.engine.stage9_release(
                signers=signers,
                related_party_disclosure=body["related_party_disclosure"],
                kill_switch_pulled=pulled,
                enforce_key_separation=enforce_sep,
            )
        except FailClosed as exc:
            self._record_refusal(match["lot"], exc)
            raise
        token = bundle["release"]["bundle_hash"][:16]
        session.bundle = bundle
        session.token = token
        session.stage = 9
        session.lifecycle = "RELEASED"
        self.out_dir.mkdir(parents=True, exist_ok=True)
        (self.out_dir / f"{token}.json").write_text(
            json.dumps(bundle, indent=2, sort_keys=True), encoding="utf-8")
        self._persist(
            session,
            "BUNDLE_RELEASED",
            "Node 0 + Deputy",
            {"token": token, "bundle_hash": bundle["release"]["bundle_hash"]},
        )
        return {"stage": 9, "lifecycle": session.lifecycle, "token": token,
                "bundle_hash": bundle["release"]["bundle_hash"],
                "verdict": bundle["manifest"]["verdict"]["outcome"],
                "signatures": [s["class"] for s in bundle["release"]["signatures"]],
                "verify_url": f"/verify/{token}"}

    def transition_lifecycle(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        _required(body, "target")
        target = str(body["target"]).upper()
        if target not in LIFECYCLE_STATES:
            raise Refused(400, {"error": "UNKNOWN_LIFECYCLE_STATE", "target": target})
        if target in ("SETTLEMENT_READY", "SETTLED"):
            if self.kill_switch.get("pulled"):
                raise Refused(409, {"error": "KILL_SWITCH_PULLED", "note": "cannot settle while kill switch active"})
            if session.engine.verdict.get("outcome") != "PASS" or not session.bundle:
                raise Refused(409, {"error": "RELEASE_REQUIRED_FOR_SETTLEMENT"})
        if not can_transition(session.lifecycle, target):
            raise Refused(409, {
                "error": "INVALID_LIFECYCLE_TRANSITION",
                "current": session.lifecycle,
                "target": target,
            })
        prev = session.lifecycle
        session.lifecycle = target
        if body.get("settlement"):
            session.settlement.update(body["settlement"])
        self._persist(
            session,
            "LIFECYCLE_TRANSITION",
            body.get("actor", "Node 6 (Sayed Abdul Rahman)"),
            {"from": prev, "to": target, "note": body.get("note", "")},
        )
        return {"lot_id": match["lot"], "from": prev, "lifecycle": session.lifecycle, "settlement": session.settlement}

    # -------------------------------------------------------- kill switch
    def get_kill_switch(self, match, body) -> dict:
        return self.kill_switch

    def pull_kill_switch(self, match, body) -> dict:
        _required(body, "actor", "reason")
        ts = _utc_now()
        self.kill_switch["pulled"] = True
        self.kill_switch["pulled_by"] = body["actor"]
        self.kill_switch["pulled_at"] = ts
        self.kill_switch["reason"] = body["reason"]
        self.kill_switch.setdefault("history", []).append({
            "action": "PULL",
            "actor": body["actor"],
            "reason": body["reason"],
            "ts_utc": ts,
        })
        if self.storage is not None:
            self.storage.set_state("kill_switch", self.kill_switch)
            self.storage.append_ledger(
                lot_id="GLOBAL",
                event_type="KILL_SWITCH_PULLED",
                actor=body["actor"],
                payload={"reason": body["reason"]},
                signer=self.signers.get("release"),
            )
        return self.kill_switch

    def clear_kill_switch(self, match, body) -> dict:
        _required(body, "holder_1", "holder_2", "root_cause")
        h1 = str(body["holder_1"]).strip()
        h2 = str(body["holder_2"]).strip()
        if not h1 or not h2 or h1.lower() == h2.lower():
            raise Refused(409, {
                "error": "TWO_HOLDERS_REQUIRED",
                "note": "C-5: two separate named holders must clear the kill switch",
            })
        ts = _utc_now()
        self.kill_switch["pulled"] = False
        self.kill_switch["reason"] = None
        self.kill_switch.setdefault("history", []).append({
            "action": "CLEAR",
            "holders": [h1, h2],
            "root_cause": body["root_cause"],
            "ts_utc": ts,
        })
        if self.storage is not None:
            self.storage.set_state("kill_switch", self.kill_switch)
            self.storage.append_ledger(
                lot_id="GLOBAL",
                event_type="KILL_SWITCH_CLEARED",
                actor=f"{h1} + {h2}",
                payload={"root_cause": body["root_cause"]},
                signer=self.signers.get("release"),
            )
        return self.kill_switch

    # ------------------------------------------------- firewall & ledger
    def firewall_scan(self, match, body) -> dict:
        _required(body, "zone", "payload")
        zone = str(body["zone"]).upper()
        if zone not in ("L", "C"):
            raise Refused(400, {"error": "ZONE_MUST_BE_L_OR_C"})
        canaries = tuple(body.get("canaries") or ())
        result = scan_payload(zone, body["payload"], canaries=canaries)
        if not result["clean"] and self.storage is not None:
            self.storage.record_incident(result["quarantine"])
            self.storage.append_ledger(
                lot_id=body.get("lot_id", "FIREWALL"),
                event_type="CANARY_QUARANTINE",
                actor="Allow-List Firewall",
                payload={"incident_id": result["quarantine"]["incident_id"], "zone": zone},
                signer=self.signers.get("rule"),
            )
        redacted = redact_for_zone_l(body["payload"]) if zone == "L" else redact_for_zone_c(body["payload"])
        return {**result, "redacted_payload": redacted}

    def list_incidents(self, match, body) -> dict:
        items = self.storage.list_incidents() if self.storage is not None else []
        return {"incidents": items}

    def appeal_incident(self, match, body) -> dict:
        _required(body, "note")
        if self.storage is None:
            raise Refused(404, {"error": "NO_STORAGE"})
        updated = self.storage.resolve_incident(match["id"], body["note"])
        if updated is None:
            raise Refused(404, {"error": "INCIDENT_NOT_FOUND"})
        self.storage.append_ledger(
            lot_id="FIREWALL",
            event_type="QUARANTINE_APPEAL_CLEARED",
            actor=body.get("actor", "Node 0 + Node 2"),
            payload={"incident_id": match["id"], "note": body["note"]},
            signer=self.signers.get("rule"),
        )
        return updated

    def list_ledger(self, match, body) -> dict:
        if self.storage is None:
            return {"events": [], "worm_objects": []}
        return {
            "events": self.storage.list_ledger(100),
            "worm_objects": self.storage.list_worm_objects(),
        }

    # ---------------------------------------------------------------- verify
    def verify(self, match, body) -> dict:
        token = match["token"]
        bundle = None
        for session in self.store.sessions.values():
            if session.token == token:
                bundle = session.bundle
                break
        if bundle is None:
            path = self.out_dir / f"{token}.json"
            if not path.exists():
                raise Refused(404, {"error": "TOKEN_NOT_FOUND", "token": token})
            bundle = json.loads(path.read_text(encoding="utf-8"))
        report = verify_bundle(bundle)
        return {"token": token, **report,
                "claim": bundle["manifest"]["claim"],
                "bundle_hash": bundle["release"]["bundle_hash"]}

    def verify_uploaded_bundle(self, match, body) -> dict:
        _required(body, "bundle")
        bundle = body["bundle"]
        if not isinstance(bundle, dict):
            raise Refused(400, {"error": "BUNDLE_MUST_BE_OBJECT"})
        report = verify_bundle(bundle)
        return {
            **report,
            "lot_id": bundle.get("manifest", {}).get("lot", {}).get("lot_id"),
            "bundle_hash": bundle.get("release", {}).get("bundle_hash"),
            "claim": bundle.get("manifest", {}).get("claim", ""),
        }

    def lot_state(self, match, body) -> dict:
        session = self.store.get(match["lot"])
        return {"lot_id": match["lot"], "stage": session.stage,
                "lifecycle": session.lifecycle,
                "token": session.token,
                "verdict": (session.bundle or {}).get("manifest", {}).get("verdict", {}).get("outcome")
                           or session.engine.verdict.get("outcome")}


ROUTES = (
    ("GET", r"^/$", "health"),
    ("GET", r"^/health$", "health"),
    ("GET", r"^/v1/keys$", "keys"),
    ("GET", r"^/v1/architecture$", "architecture"),
    ("GET", r"^/v1/lots$", "list_lots"),
    ("POST", r"^/v1/lots$", "create_lot"),
    ("GET", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)$", "lot_state"),
    ("GET", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/detail$", "lot_detail"),
    ("POST", r"^/v1/devices/pair$", "pair"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/plans$", "plan"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/capture/prepare$", "prepare"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/capture/envelopes$", "capture"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/intake/mint-h0$", "mint"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/custody/handoffs$", "custody"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/coa$", "coa"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/packs/resolve$", "packs"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/verdicts$", "verdict"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/reevaluate$", "reevaluate"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/release$", "release"),
    ("POST", r"^/v1/lots/(?P<lot>[A-Za-z0-9._-]+)/lifecycle$", "transition_lifecycle"),
    ("GET", r"^/v1/kill-switch$", "get_kill_switch"),
    ("POST", r"^/v1/kill-switch/pull$", "pull_kill_switch"),
    ("POST", r"^/v1/kill-switch/clear$", "clear_kill_switch"),
    ("POST", r"^/v1/firewall/scan$", "firewall_scan"),
    ("GET", r"^/v1/firewall/incidents$", "list_incidents"),
    ("POST", r"^/v1/firewall/incidents/(?P<id>[A-Za-z0-9._-]+)/appeal$", "appeal_incident"),
    ("GET", r"^/v1/ledger$", "list_ledger"),
    ("POST", r"^/v1/verify/bundle$", "verify_uploaded_bundle"),
    ("GET", r"^/verify/(?P<token>[0-9a-f]{16})$", "verify"),
)
COMPILED = tuple((method, re.compile(pattern), name) for method, pattern, name in ROUTES)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_now(text):
    if not text:
        return None
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def fingerprint_from(signers: dict) -> str:
    public = {s.key_id: s.public_hex for s in signers.values()}
    return sha256_hex(json.dumps(public, sort_keys=True))[:16]


class Handler(BaseHTTPRequestHandler):
    server_version = "InvictusCore/" + VERSION
    api: Api

    def do_GET(self) -> None:
        self._handle("GET")

    def do_POST(self) -> None:
        self._handle("POST")

    def _send(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, path: pathlib.Path) -> None:
        data = path.read_bytes()
        ctype = MEDIA.get(path.suffix, "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _serve_app(self, path: str) -> None:
        if path in ("/gate", "/gate/"):
            name = "gate.html"
        elif path in ("/app", "/app/"):
            name = "index.html"
        else:
            name = path[len("/app/"):]
        if not name or ".." in name or "/" in name or "\\" in name:
            self._send(404, {"error": "NO_ROUTE", "path": path})
            return
        target = WEB / name
        if not target.is_file():
            self._send(404, {"error": "APP_FILE_MISSING", "file": name})
            return
        self._send_file(target)

    def _handle(self, method: str) -> None:
        path = self.path.split("?", 1)[0]
        if method == "GET" and (
            path in ("/gate", "/gate/", "/app", "/app/") or path.startswith("/app/")
        ):
            self._serve_app(path)
            return
        body: dict = {}
        if method == "POST":
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = 0
            if length > MAX_BODY:
                self._send(413, {"error": "BODY_TOO_LARGE", "limit": MAX_BODY})
                return
            raw = self.rfile.read(length) if length else b"{}"
            try:
                body = json.loads(raw or b"{}")
            except json.JSONDecodeError as exc:
                self._send(400, {"error": "BODY_NOT_JSON", "detail": str(exc)})
                return
            if not isinstance(body, dict):
                self._send(400, {"error": "BODY_NOT_OBJECT"})
                return

        for verb, pattern, name in COMPILED:
            if verb != method:
                continue
            match = pattern.match(path)
            if match is None:
                continue
            try:
                payload = getattr(self.api, name)(match.groupdict(), body)
            except Refused as exc:
                self._send(exc.status, exc.payload)
                return
            except FailClosed as exc:
                self._send(409, {**exc.as_json(), "error": exc.code, "closed": True,
                                 "note": "the stage refused; the lot stops here"})
                return
            except (KeyError, TypeError, ValueError) as exc:
                self._send(400, {"error": "BAD_REQUEST", "detail": str(exc)})
                return
            except Exception:  # noqa: BLE001 - fail closed, keep the reason in the log
                traceback.print_exc()
                self._send(500, {"error": "INTERNAL", "note": "failed closed"})
                return
            self._send(200, payload)
            return

        self._send(404, {"error": "NO_ROUTE", "method": method, "path": path})

    def log_message(self, fmt: str, *args) -> None:
        print(f"{self.address_string()} {fmt % args}", flush=True)


def build(
    keyring_path: str | None = None,
    *,
    db_path: pathlib.Path | None = DEFAULT_DB,
    worm_dir: pathlib.Path | None = DEFAULT_WORM,
    out_dir: pathlib.Path = OUT,
) -> Api:
    """Load a keyring from disk, or make a throwaway one for this process."""
    if keyring_path:
        from .keyring import load

        document = load(pathlib.Path(keyring_path))
        registry, signers = signers_from(document)
        source = f"file:{keyring_path}"
    else:
        document = generate()
        registry, signers = signers_from(document)
        source = "ephemeral: not on disk, gone on restart"
    storage = GateStorage(db_path, worm_dir) if (db_path and worm_dir) else None
    return Api(registry, signers, source, storage=storage, out_dir=out_dir)


def serve(
    port: int = 8088,
    host: str = "127.0.0.1",
    keyring_path: str | None = None,
    *,
    db_path: pathlib.Path | None = DEFAULT_DB,
    worm_dir: pathlib.Path | None = DEFAULT_WORM,
) -> None:
    api = build(keyring_path, db_path=db_path, worm_dir=worm_dir)
    handler = type("Bound", (Handler,), {"api": api})
    httpd = ThreadingHTTPServer((host, port), handler)
    print(f"invictus gate {VERSION} on http://{host}:{port}")
    print(f"workbench: http://{host}:{port}/app/gate.html")
    print(f"keyring {api.keyring_source}  fingerprint {fingerprint_from(api.signers)}")
    print("nine stages, fail-closed. ctrl-c to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()
        if api.storage is not None:
            api.storage.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.api")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--keyring", help="path to a keyring json, for signing")
    parser.add_argument("--db", default=str(DEFAULT_DB), help="sqlite path")
    parser.add_argument("--worm", default=str(DEFAULT_WORM), help="local WORM object dir")
    args = parser.parse_args(argv)
    serve(
        args.port,
        args.host,
        args.keyring,
        db_path=pathlib.Path(args.db),
        worm_dir=pathlib.Path(args.worm),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
