"""Zero-Trust B-Tree Zone isolation, canary firewall, and deal lifecycle state machine.

Implements the Invictus-Core v8.1 partition boundaries:
- Zone R (invictus-node0): Root control, KMS vault, rule signing, release gate.
- Zone L (invictus-left):  Legal names, UBOs, tax/customs IDs. ZERO pricing/quotes.
- Zone C (invictus-right): Tokens (SUP-...), COAs, quotes, verdicts. ZERO legal PII.
- OD-25 exceptions: own entity allowed in Zone C; public customs totals allowed in Zone L.
- C-11 quarantine records: scope, duration, and appeal path logged on every canary/leak hit.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

LIFECYCLE_STATES = (
    "DISCOVERED",
    "SCREENED",
    "SAMPLED",
    "EVIDENCE_LOCKED",
    "ADJUDICATED",
    "RELEASED",
    "SETTLEMENT_READY",
    "SETTLED",
    "HOLD",
    "CONFLICT_ESCALATE",
    "BLOCKED",
    "REEVALUATION_REQUIRED",
    "WITHDRAWN",
    "CANCELLED",
    "DISPUTED",
    "PARTIALLY_SHIPPED",
    "RECALL",
    "REFUND",
)

TERMINAL_STATES = frozenset({"BLOCKED"})

ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    "DISCOVERED": frozenset({"SCREENED", "HOLD", "BLOCKED", "WITHDRAWN", "CANCELLED"}),
    "SCREENED": frozenset({"SAMPLED", "HOLD", "BLOCKED", "REEVALUATION_REQUIRED", "WITHDRAWN", "CANCELLED"}),
    "SAMPLED": frozenset({"EVIDENCE_LOCKED", "HOLD", "CONFLICT_ESCALATE", "BLOCKED", "REEVALUATION_REQUIRED"}),
    "EVIDENCE_LOCKED": frozenset({"ADJUDICATED", "HOLD", "CONFLICT_ESCALATE", "BLOCKED", "REEVALUATION_REQUIRED"}),
    "ADJUDICATED": frozenset({"RELEASED", "HOLD", "CONFLICT_ESCALATE", "BLOCKED", "REEVALUATION_REQUIRED"}),
    "RELEASED": frozenset({"SETTLEMENT_READY", "DISPUTED", "RECALL", "REEVALUATION_REQUIRED"}),
    "SETTLEMENT_READY": frozenset({"SETTLED", "PARTIALLY_SHIPPED", "HOLD", "DISPUTED", "RECALL"}),
    "PARTIALLY_SHIPPED": frozenset({"SETTLED", "DISPUTED", "RECALL", "REFUND"}),
    "SETTLED": frozenset({"DISPUTED", "RECALL", "REFUND"}),
    "HOLD": frozenset({"SCREENED", "SAMPLED", "EVIDENCE_LOCKED", "ADJUDICATED", "BLOCKED", "REEVALUATION_REQUIRED", "WITHDRAWN", "CANCELLED"}),
    "CONFLICT_ESCALATE": frozenset({"EVIDENCE_LOCKED", "ADJUDICATED", "HOLD", "BLOCKED"}),
    "REEVALUATION_REQUIRED": frozenset({"ADJUDICATED", "HOLD", "BLOCKED"}),
    "DISPUTED": frozenset({"SETTLED", "RECALL", "REFUND"}),
    "WITHDRAWN": frozenset(),
    "CANCELLED": frozenset(),
    "RECALL": frozenset({"REFUND"}),
    "REFUND": frozenset(),
    "BLOCKED": frozenset(),
}

SQUAD_ROSTER = (
    {"id": "Node 0", "zone": "R", "owner": "Manohar MN (ELITE-MANU)", "role": "Root control, Identity Vault, 3 key classes, release verifier"},
    {"id": "Aegis", "zone": "R", "owner": "AEGIS (Read-Only MCP)", "role": "AI Chief of Staff: drafts, audits, writes tests (zero verdict authority)"},
    {"id": "Node 1", "zone": "L", "owner": "Pareekshith", "role": "Ingest Vault & recursive price-leak inbound firewall"},
    {"id": "Node 3", "zone": "L", "owner": "Thanushree M N", "role": "Directory & RASFF extractor, durable SHA-256 DOM snapshots"},
    {"id": "Node 4", "zone": "L", "owner": "Pareekshith", "role": "Counterparty memory, sanctions screening & device enrolment"},
    {"id": "Bhavana", "zone": "L+C", "owner": "Bhavana S Yadgir", "role": "Two-browser isolation: Blue (buyers/sample) & Green (LAB/CHA quotes)"},
    {"id": "Node 5", "zone": "C", "owner": "Rakshith Sindhe E", "role": "WORM Object-Lock custody, dual-extractor consensus & MRL engine"},
    {"id": "Node 2", "zone": "C", "owner": "Trisha JM", "role": "Governance gate, seal uniqueness, pack date resolution & Ed25519 ledger"},
    {"id": "Node 6", "zone": "C", "owner": "Sayed Abdul Rahman", "role": "UTC deadline timers, MT700 summary & offline /verify/<token>"},
)

ZONE_L_FORBIDDEN_KEYS = frozenset({
    "price", "unit_price", "quote", "quotes", "quote_usd", "quote_eur",
    "invoice_value", "lc_amount", "margin", "margin_pct", "currency",
    "freight_cost", "cha_quote", "lab_quote",
})
ZONE_C_FORBIDDEN_KEYS = frozenset({
    "supplier_name", "buyer_name", "ubo", "ubos", "gstin", "pan", "iec",
    "lei", "eori", "email", "phone", "street_address", "contact_name",
})

PRICE_RE = re.compile(r"(?:[\$\€\₹\£]\s*\d|\b(?:USD|EUR|INR|GBP)\s*[:=]?\s*\d)", re.IGNORECASE)
GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

OWN_ENTITY_ALLOW = ("invictus", "invictus-core", "invictus gate")


def can_transition(current: str, target: str) -> bool:
    if current == target:
        return True
    if current in TERMINAL_STATES:
        return False
    return target in ALLOWED_TRANSITIONS.get(current, frozenset())


def _is_own_entity(val: str) -> bool:
    low = val.strip().lower()
    return any(tok in low for tok in OWN_ENTITY_ALLOW)


def scan_payload(zone: str, payload: Any, canaries: tuple[str, ...] = ()) -> dict:
    """Scan a payload destined for Zone L or Zone C for forbidden data or canary tokens.

    Returns {clean: bool, violations: list[dict], quarantine: dict | None}.
    """
    violations: list[dict] = []
    target = zone.upper()

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                kl = str(k).lower()
                sub = f"{path}.{k}" if path else str(k)
                if target == "L" and kl in ZONE_L_FORBIDDEN_KEYS:
                    violations.append({"type": "FORBIDDEN_KEY_IN_ZONE_L", "path": sub, "key": k})
                elif target == "C" and kl in ZONE_C_FORBIDDEN_KEYS:
                    if isinstance(v, str) and _is_own_entity(v):
                        pass  # OD-25: own entity allowed in Zone C
                    else:
                        violations.append({"type": "FORBIDDEN_PII_IN_ZONE_C", "path": sub, "key": k})
                walk(v, sub)
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                walk(item, f"{path}[{idx}]")
        elif isinstance(node, str):
            for c in canaries:
                if c and c in node:
                    violations.append({"type": "CANARY_TOKEN_LEAK", "path": path, "canary": c})
            if target == "L" and PRICE_RE.search(node):
                violations.append({"type": "CURRENCY_PATTERN_IN_ZONE_L", "path": path, "sample": node[:48]})
            if target == "C" and not _is_own_entity(node):
                if GSTIN_RE.search(node):
                    violations.append({"type": "GSTIN_IN_ZONE_C", "path": path})
                if PAN_RE.search(node):
                    violations.append({"type": "PAN_IN_ZONE_C", "path": path})
                if EMAIL_RE.search(node):
                    violations.append({"type": "EMAIL_IN_ZONE_C", "path": path})

    walk(payload, "")
    if not violations:
        return {"clean": True, "violations": [], "quarantine": None}

    now = datetime.now(timezone.utc)
    incident_id = "INC-" + uuid.uuid4().hex[:10].upper()
    quarantine = {
        "incident_id": incident_id,
        "zone": target,
        "scope": f"payload_ingress:Zone_{target}",
        "duration_hours": 24,
        "expires_utc": (now + timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "created_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "appeal_path": "Submit incident_id + root-cause memo to Node 0 + Trisha JM (Node 2) for dual review",
        "status": "QUARANTINED",
        "violations": violations,
    }
    return {"clean": False, "violations": violations, "quarantine": quarantine}


def redact_for_zone_l(payload: Any) -> Any:
    """Strip all pricing, quotes, margins, and currency figures before entering Zone L."""
    if isinstance(payload, dict):
        out = {}
        for k, v in payload.items():
            if str(k).lower() in ZONE_L_FORBIDDEN_KEYS:
                out[k] = "[REDACTED-ZONE-L]"
            else:
                out[k] = redact_for_zone_l(v)
        return out
    if isinstance(payload, list):
        return [redact_for_zone_l(i) for i in payload]
    if isinstance(payload, str) and PRICE_RE.search(payload):
        return PRICE_RE.sub("[REDACTED-PRICE]", payload)
    return payload


def redact_for_zone_c(payload: Any, supplier_token: str = "SUP-TOKEN") -> Any:
    """Strip real legal identities, UBOs, and tax/customs IDs before entering Zone C."""
    if isinstance(payload, dict):
        out = {}
        for k, v in payload.items():
            kl = str(k).lower()
            if kl in ZONE_C_FORBIDDEN_KEYS:
                if isinstance(v, str) and _is_own_entity(v):
                    out[k] = v  # OD-25 exception
                elif kl == "supplier_name":
                    out[k] = supplier_token
                else:
                    out[k] = "[REDACTED-ZONE-C]"
            else:
                out[k] = redact_for_zone_c(v, supplier_token=supplier_token)
        return out
    if isinstance(payload, list):
        return [redact_for_zone_c(i, supplier_token=supplier_token) for i in payload]
    if isinstance(payload, str) and not _is_own_entity(payload):
        text = GSTIN_RE.sub("[REDACTED-GSTIN]", payload)
        text = PAN_RE.sub("[REDACTED-PAN]", text)
        text = EMAIL_RE.sub("[REDACTED-EMAIL]", text)
        return text
    return payload


def check_key_separation(registry) -> dict:
    """Check C-5 / OD-01: vault, rule, and release are three distinct keys and holders."""
    by_class: dict[str, list[dict]] = {"vault": [], "rule": [], "release": []}
    for entry in registry.keys.values():
        kcls = entry.get("class")
        if kcls in by_class:
            by_class[kcls].append(entry)

    missing = [c for c, items in by_class.items() if not items]
    if missing:
        return {
            "separated": False,
            "reason": "MISSING_KEY_CLASS",
            "missing": missing,
            "holders": {},
        }

    chosen = {c: items[0] for c, items in by_class.items()}
    key_ids = {chosen[c]["key_id"] for c in by_class}
    holders = {c: (chosen[c].get("holder") or "").strip() for c in by_class}
    distinct_holders = {h.lower() for h in holders.values() if h}

    separated = len(key_ids) == 3 and len(distinct_holders) == 3
    return {
        "separated": separated,
        "reason": "SEPARATED_3_CLASSES" if separated else "KEY_HOLDER_COLLAPSE",
        "key_ids": {c: chosen[c]["key_id"] for c in by_class},
        "holders": holders,
    }
