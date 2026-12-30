# INVICTUS-CORE — LOT-SCOPE EVIDENCE ADJUDICATION BLUEPRINT v1.1

**Corridor:** India (origin facility) → Rotterdam, Netherlands
**Commodity:** Turmeric, HS 0910 30 00
**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data
**Counterparty reference:** `BUY-XXX` (real identity held in Zone R token map)
**Status:** PROPOSAL — requires Node 0 signature
**Prepared by:** AEGIS (AI Chief of Staff & Systems Architect)
**For:** Manohar MN (ELITE-MANU), Founder & Node 0 Lead
**Date:** 2 December 2026
**Supersedes:** LOT-Scope Evidence Adjudication Blueprint v1.0
**Serves:** Lot-Binding Specification v1.0 · v6.2 §4.3 · v7.0 §3 · Master v1.0 §4.4

---

## 0. Purpose and operating principle

Invictus-Core is an evidence adjudication engine. It is not a trading
intermediary, not a testing laboratory, and not a certifier.

This document specifies how a `scope: LOT` adjudication is produced for one
turmeric shipment, end to end, from origin facility to the buyer's
verification interface. It is the execution companion to the Lot-Binding
Specification v1.0, which defines the five attestations in detail.

**The claim this document produces, verbatim, on every bundle:**

> *Submitted evidence is consistent with rule set `<hash>` effective
> `<date>` for destination `<regime>` as evaluated on `<UTC timestamp>`,
> for the analytes tested.*

No other claim is printed on the `/verify/` page. No other claim is made
in outreach, in the pitch, or in any certificate.

---

## 1. The six-step execution

Each step maps to one or more of the five attestations defined in the
Lot-Binding Specification. If any attestation is missing, the bundle
automatically downgrades from `scope: LOT` to `scope: SAMPLE`, and the
downgrade reason is printed on the bundle.

### Step 1 — Lock corridor, SKU and signed rule pack

**Owner:** Node 0 (Manohar MN)
**Attestation produced:** none (precondition)

Freeze the following before any physical action:

- Commodity: turmeric, HS 0910 30 00
- Form: finger or powder
- Net lot tonnage (MT)
- Origin facility and city (see §10, open item 1)
- Destination: Netherlands / EU
- Rule pack: **EU Turmeric Rule Pack v1.0**, signed by Node 0, with
  `valid_from` and `valid_to` dates, and content hash published

The rule pack encodes the analyte families in scope for Corridor 01:
ethylene oxide (summed with 2-chloroethanol), illegal dyes (lead
chromate, Sudan I–IV: zero tolerance), curcuminoid %, moisture,
aflatoxins (B1 and total), ochratoxin A, heavy metals (lead, cadmium,
arsenic), and Salmonella.

**Numeric thresholds do not appear in this document.** They live only in
the signed rule pack. `CODEX` — v6.2 Invariant 6.

Evaluation selects the rule version effective on the **expected EU
customs clearance date**, not the COA issuance date. `CODEX` — v6.2 §6.1.

### Step 2 — Mint physical lot identity (Attestation #1)

**Owner:** Node 0
**Attestation produced:** **#1 — Lot identity**

Before sampling starts, ingest from the supplier:

- Batch / production log
- Bag count and net weight (MT)
- Facility identifier and address
- Production date

Mint a unique, non-reusable `lot_id` and compute the SHA-256 hash of the
production record (`production_record_hash`). Store both in the Evidence
object under `subject`.

**Rule:** `lot_id` is never reused. A re-issued lot is a new `lot_id` with
a new ledger record. Prior records are never mutated. `CODEX` — Master
v1.0 Invariant 7.

### Step 3 — Independent composite sampling and forensic sealing (Attestations #2 and #3)

**Owner:** Node 0 + allow-listed sampler
**Attestations produced:** **#2 — Sampling plan**, **#3 — Seal record**

Dispatch an **allow-listed independent field sampler** to draw multi-bag
increments on site. The sampler must be:

- Independent of the supplier
- Independent of the testing laboratory used for this lot
- Recorded on the sampler allow-list with accreditation reference

Candidate samplers include accredited surveyors and inspection companies
such as SGS or Cotecna. **The testing lab for the lot may not serve as
the sampler for that same lot.** If it does, `scope: SAMPLE` is set and
the bundle prints the reason. `CODEX` — Master v1.0 §12.

**The sampling plan** is written, dated, hashed, and tagged `POLICY`.
It defines:

- Number of increments
- Positions within the lot
- Mass per increment
- Composite or split methodology
- Reference sample retention
- Seal count and numbering scheme

**The sampling plan is our policy, not a statute.** The bundle page says
so explicitly. `CODEX` — Master v1.0 §12.

**Sealing:** divide the composite into three sub-samples — **LAB**,
**REFERENCE**, **BUYER** — and lock each with a single-use, numbered
tamper-evident seal.

**Capture, on site:**

- GPS coordinates
- UTC timestamps
- Photographs of: open bags, composite mix, each closed and sealed
  container with the seal number visible
- All photographs hashed (SHA-256) at the Node 5 Intake Gate

**On seal tampering:** tamper-evident seals are good, not perfect. The
bundle states that tampering would be **detectable against the published
manifest with high probability**. It does not claim impossibility.

### Step 4 — Hash-chained custody handover (Attestation #4)

**Owner:** Sampler → courier → lab receiving desk
**Attestation produced:** **#4 — Custody chain**

Dispatch the LAB sub-sample via tracked courier to an ISO/IEC 17025
accredited laboratory. Hold the REFERENCE sub-sample in secure custody
(sampler or neutral party) for the freshness window defined by the rule
pack.

Record every physical handover as an append-only hash chain:
