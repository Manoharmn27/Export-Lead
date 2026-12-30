# INVICTUS-CORE — LOT-BINDING SPECIFICATION v1.0

**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data
**Status:** PROPOSAL — requires Node 0 signature
**Prepared by:** AEGIS (AI Chief of Staff & Systems Architect)
**For:** Manohar MN (ELITE-MANU), Founder & Node 0 Lead
**Date:** 2 December 2026
**Supersedes:** nothing (first specification)
**Serves:** v1.0 Master §4.4 bundle component · v6.2 §4.3 Intake Gate · v7.0 §3 Pillar 1

---

## 0. Purpose

This document specifies **lot-binding** — the mechanism that cryptographically
ties a lab report to a sealed, independently drawn physical sample with a
recorded custody chain, rather than to a PDF alone.

It is the difference between Evidence of scope `SAMPLE` and Evidence of
scope `LOT`. It is also the single differentiator that competitors do not
produce.

**This specification is `PROPOSAL` until signed by Node 0.**

---

## 1. What lot-binding is — and what it is not

### 1.1 What it proves

- These specific numbers describe **this sealed sample**
- The sample was drawn under **this recorded plan**, at this time and place
- The sample passed through **these recorded custody steps**, in this order
- The lab received a sample with **this seal intact**
- The COA carries **these numbers**, extracted by two independent parsers

### 1.2 What it does not prove

| Limit | Reason | How the document handles it |
|---|---|---|
| **Representativeness** | A sample drawn under a plan may still not represent a heterogeneous lot. Sampling design is `POLICY`, not cryptography. | The sampling plan is published and tagged `POLICY`. The claim string says "for the analytes tested." |
| **Pre-sampling adulteration** | If the lot was adulterated before sampling, a clean sample produces an honest bundle. Cryptography binds evidence, not truth. | Stated plainly in the methodology page. |
| **Seal tampering** | Tamper-evident seals are good, not perfect. | Claim is "tampering would be detected with high probability," never "impossible." |
| **Lab dishonesty** | Mitigated partially by graded authenticity A/B/C/D. Method A (direct portal/API) is strongest. | Graded authenticity is a required field in the Evidence object. |

**Pitch line that survives diligence:**
> "Evidence bound to a sealed sample, drawn under a recorded plan, with a
> recorded custody chain — and the bundle says which scope it is."

**Pitch line that does not:** "proves the sample represents the lot."

---

## 2. The five attestations

Lot-binding is not one cryptographic trick. It is five attestations chained
together, each a separate artefact in the bundle. Every one is required for
`scope: LOT`. Absence of any one downgrades the evidence to `scope: SAMPLE`.

| # | Attestation | What it proves | What breaks without it |
|---|---|---|---|
| 1 | **Lot identity** — `lot_id` minted from a production record, never reused | This physical lot exists, with this quantity, origin, production date | The sample is bound to nothing |
| 2 | **Sampling plan** — written, dated, hashed, tagged `POLICY` | How the sample was drawn: increments, positions, mass, composite vs split | The sample may be unrepresentative; no one can argue about it later |
| 3 | **Seal record** — numbered tamper-evident seals, photographed at application | This specific physical object was sealed at this time, by this sampler | The sample can be swapped between site and lab |
| 4 | **Custody chain** — every handover hash-chained (from, to, UTC, evidence) | The sealed object went through these hands, in this order | The sample can be swapped in transit |
| 5 | **Lab receipt attestation** — seal intact photographed before opening; seal ID on the COA | The lab tested *this* sealed sample, not another | The COA is bound to a different sample than the one drawn |

**All five enter the bundle. The verdict cites the hash of the chain.**

**Verification replay:** hashes match → custody chain unbroken → seal numbers
match at every step → COA numbers match extracted values → rule pack hash
matches the dated pack. Any failure → `HOLD`.

---

## 3. Physical equipment required

None of this is exotic. All of it is available.

| Item | Cost scale | Purpose |
|---|---|---|
| Numbered tamper-evident seals (single-use, forensic-style bags or security seals) | Low | The physical anchor. Without these, nothing downstream is meaningful |
| Camera (phone acceptable) | Already have | Photographs at sampling, sealing, and lab receipt — each hashed |
| Sampling tool (auger or cone sampler for spices) | Low | Composite increment drawing per plan |
| GPS + UTC timestamp (phone) | Already have | Location and time of sampling, recorded in custody record |
| Allow-listed independent sampler | Per-sample fee | **The cost item.** See §7. |
| Courier with tracking | Per-shipment | Custody handover evidence |
| Lab willing to photograph the seal on receipt and reference the seal ID on the COA | Part of existing lab relationship | Most labs will do this if asked. Some will not. This is the reason for the lab LOI. |

**The first LOT-scope verdict can be produced with paper, photographs,
numbered seals, and hashing at the Intake Gate. No app is required.**

---

## 4. The Evidence object schema

This is what Nodes 2 and 5 build against. It is the `scope` field working
as designed.

```python
Evidence {
  scope: Literal["SAMPLE", "LOT", "PROCESS", "SYSTEM"]

  subject: {
    lot_id: str                    # minted from production record, never reused
    production_record_hash: str    # supplier's batch record, SHA-256
    quantity_mt: Decimal
    origin: str
    production_date: date
  }

  sampling: {
    plan_id: str
    plan_hash: str                 # the written plan, SHA-256
    sampler_id: str                # allow-listed, independent
    sampler_accreditation_ref: str
    timestamp_utc: datetime
    gps: {lat: Decimal, lon: Decimal}
    photographs: list[str]         # each SHA-256 hashed into manifest
  }

  seals: list[{
    seal_id: str
    sub_sample: Literal["LAB", "REFERENCE", "BUYER"]
    applied_at_utc: datetime
    applied_by: str
    photograph_hash: str
  }]

  custody_chain: list[{
    from: str
    to: str
    timestamp_utc: datetime
    evidence_hash: str             # links to prior entry
  }]

  lab_receipt: {
    seal_intact: bool
    photograph_hash: str
    timestamp_utc: datetime
  }

  lab_report: {
    lab_id: str
    lab_report_id: str
    coa_hash: str
    authenticity_grade: Literal["A", "B", "C", "D"]
  }

  uniqueness_indices: list[str]    # from v6.2 §6.4
    # (lab_id, lab_report_id)
    # canonical_sorted_seal_set
    # SHA256(supplier_token | lab_report_id | sorted_seals)
}