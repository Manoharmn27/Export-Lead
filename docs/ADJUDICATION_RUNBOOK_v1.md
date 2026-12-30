# INVICTUS-CORE — ADJUDICATION RUNBOOK v1.0

**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data

**Status:** `PROPOSAL` — requires Node 0 signature

**Prepared by:** AEGIS (AI Chief of Staff & Systems Architect)

**For:** Manohar MN (ELITE-MANU), Founder & Node 0 Lead

**Date:** 5 December 2026

**Serves:** the v8.0 2D architecture artefact (analysed 4 Dec 2026) · `Adjudication/INVICTUS_LOT_BINDING_SPEC_v1.md` · `governance/OD_REGISTER.md` OD-01 to OD-46

**Supersedes:** nothing (first runbook)

---

## 0. The answer in one paragraph

Adjudication is not a pipeline that runs; it is **nine signed artefacts** in a fixed
order, where each one is either present and hashed or the only permitted answer is
`HOLD`. The v8.0 architecture draws the nine steps correctly and gets five things
wrong in a way that a reviewer will find in the first hour: the root hash is minted
in the wrong place, the clearance date is not authenticated, the dual-parser
"byte-identical" requirement cannot be implemented as written, the rule pack's
extraction record is missing from the bundle, and the release keys sit on one
person. This runbook keeps the sequence, corrects those five, and states the
failure condition of every step so that no step can be skipped quietly.

---

## 1. What adjudication means here

A verdict answers exactly one question: *are the analytes in this submitted
evidence within the limits of the rule set in force for this destination on the
date this lot is expected to clear customs?* Nothing else. Not the counterparty's
character, not the price, not the buyer's appetite for risk.

Every step below exists to make one of four things true. Remove the step and the
thing is false.

| Gate | Question it settles | Who holds it | Fail-closed default |
|---|---|---|---|
| **Evidence** | Is this a lab report *for this sealed object*? | Node 5 (Intake Gate) | `HOLD` if any of the five attestations is absent |
| **Rule** | Which signed pack applies, effective when? | Node 0 (Zone R) | `HOLD` if no pack covers the date |
| **Verdict** | Do the numbers pass under that pack? | Node 2 (`verdict.py`, one table) | `BLOCKED` or `HOLD`, never `PASS` by default |
| **Release** | May the physical lot move? | Node 0 + Named Deputy | Timer armed, lot not released |

Invariant 1 governs all four: *AI assists, rule code verifies, evidence proves,
humans release.* No step in this runbook lets a model, a dashboard or an app
produce any of these four answers.

---

## 2. Preconditions — no step may start before these are true

The single most common failure mode in this programme is running the sequence
before the inputs exist. Check all eight before S1.

| # | Precondition | Where it lives | Status on 5 Dec 2026 |
|---|---|---|---|
| 1 | Commodity decision `D-1` minted | `governance/OD_REGISTER.md` | **Blocked** — no commodity, so no pack, so no comparator |
| 2 | Destination decision `D-2` minted | same | **Blocked** |
| 3 | Rule-source decision `D-3` minted | same | **Blocked** |
| 4 | Canonical spec `INVICTUS_MASTER_CODEX_v6_2` present as a file | `docs/` | **Blocked** — 81 citations across 11 documents defer to it; it does not exist |
| 5 | Sampling allow-list published (OD-42) | Node 4 | **Proposed**, not signed |
| 6 | Lab LOI: seal photographed on receipt, seal ID printed on the COA | Node 4 | **Not started** |
| 7 | Durable store for `snapshot_verified` and `/audit/{result_id}` | Node 3 | **Defect** — Node 3 runs on an ephemeral disk; audit durability claims do not survive redeploy |
| 8 | Signing keys split across vault, rule signing and release (OD-01) | Node 0 | **`RATIFIED-PHASE1` but unimplemented** — all three currently resolve to one human |

Items 1 to 3 are the hard gate. Nothing in this runbook can produce a verdict in
the `PASS` direction while the commodity, destination and rule source are unminted,
because there is no signed pack to evaluate against, and Invariant 5 forbids the
limit appearing anywhere else.

---

## 3. The nine steps

One row per artefact. `Zone` and `Node` are the v8.0 assignments; `Corrected`
marks a departure from the v8.0 document, with its reason.

### S1 — Lot identity minted

| Field | Value |
|---|---|
| Actor | Node 3 (buyer order locked, Bhavana) + Node 4 (exporter registry, KYB) |
| Zone / repo | C (`invictus-right`) mints the token; L (`invictus-left`) holds the names |
| Input | Buyer order; production record; quantity; origin; production date |
| Output | `lot_id` + `supplier_token` + `production_record_hash` |
| Fail closed if | The production record cannot be hashed from a supplier-issued document, or `lot_id` collides with an existing one — a minted id is never reused |
| Corrected | v8.0 lists "Buyer Order (NRG 8MT)" as a stage input. Order quantity must not be used as lot quantity; they differ by wastage and the difference is exactly what a buyer disputes |

### S2 — Sampling plan issued

| Field | Value |
|---|---|
| Actor | Node 4 |
| Zone / repo | L |
| Input | Lot identity, commodity, destination regime |
| Output | Written plan, hashed: increments, positions, mass, composite or split |
| Fail closed if | The plan has no named author or no basis line (OD-45) |
| Tag | `POLICY` — not statute. The verdict reason code must print which |

A three-bag sample holding an eighteen-tonne lot is our rule, not a regulation.
The plan is where that rule is written down, so the reviewer reads the policy
instead of discovering it in the verdict.

### S3 — Independent draw, seal, and signed capture

| Field | Value |
|---|---|
| Actor | Allow-listed sampler or accredited surveyor (never the exporter, never the testing lab for the same lot) |
| Zone / repo | L client; envelope schema in `invictus-contracts` |
| Input | `lot_id`, plan hash, printed numbered seals, sampler identity and accreditation reference |
| Output | One signed **capture envelope** per sub-sample (LAB / REFERENCE / BUYER), each carrying its own seal id and seal photograph digest |
| Fail closed if | The sampler is not on the allow-list; the sampler is a contact of the supplier or an operator at the testing lab; fewer sub-samples than the plan requires; the same photograph digest appears against two seals |
| Corrected | v8.0 says the sampler "mints origin root hash H0". The sampler must not. The device produces evidence; the gate mints the root. See S4 |

### S4 — H0 minted at the Intake Gate

| Field | Value |
|---|---|
| Actor | Node 5, Intake Gate, inside Zone R |
| Zone / repo | R (`invictus-node0`) |
| Input | Capture envelope, verified device signature, allow-list check, sampler attestation |
| Output | **Origin root hash H0** + RFC 3161 timestamp anchor |
| Fail closed if | Device signature fails; envelope `received_at` precedes a prior envelope for the same seal; declared GPS is a mock fix; the envelope names a sampler not on the allow-list as of the capture date |
| Corrected | H0 is minted server-side. A hash produced on a field phone makes that phone the trust root, which contradicts OD-42 (Invictus and the exporter never seal their own sample) and OD-43 (the bundle is anchored to a published key and a timestamp authority) |

H0 covers five attestations, not four fields. Canonical, length-prefixed,
fixed-scale, both timestamps inside so neither the device clock nor the upload
time can be claimed as authoritative:

```python
canon = b"INVICTUS_LOT_ROOT_v1" + b"\x00" + b"".join(
    lp(field, value) for field, value in [
        ("supplier_token", token),                    # token, never the name
        ("lot_id",         lot_id),
        ("plan_hash",      sha256(sampling_plan)),
        ("sampler_id",     sampler_id),
        ("accred_ref",     sampler_accreditation_ref),
        ("quantity_mt",    quantize(mt, "1.000")),    # Decimal, fixed scale
        ("gps",            f"{lat:.5f},{lon:.5f}"),   # accuracy_m stored, not hashed
        ("captured_at",    iso8601_utc_seconds(captured_at_device)),
        ("received_at",    iso8601_utc_seconds(received_at_gate)),
        ("seal_set",       sha256(canonical_sorted_seal_ids)),
        ("photo_set",      sha256(concat(sorted(photo_sha256s)))),
    ]
)
H0 = sha256(canon)
```

A bare `SHA-256(lot_id || GPS || UTC || seal_photo)` cannot be used: it is
delimiter-ambiguous, unpinned on GPS rounding, and hashes a JPEG rather than a
digest of one.

### S5 — Custody chain to the laboratory

| Field | Value |
|---|---|
| Actor | Node 4 records; courier and lab counter-sign the handover |
| Zone / repo | L |
| Input | `H0`, waybill, handover time, receiving party |
| Output | `Hn = SHA-256(handoff_event · Hn-1)` for each link, ending at `H3` for a three-link route |
| Fail closed if | A link is missing; a timestamp goes backwards; the seal id at handover differs from the seal id at application |
| Note | The chain is a hash chain. It proves order and non-omission, not honesty — say so in the methodology page |

### S6 — Laboratory receipt

| Field | Value |
|---|---|
| Actor | Accredited lab (ISO/IEC 17025 scope for the analyte class) |
| Zone / repo | L, held at Node 4 |
| Input | Physical sealed sample |
| Output | Seal-intact photograph digest before opening; **seal id printed on the COA**; scope-statement copy |
| Fail closed if | The COA does not carry the seal id; the seal was recorded broken; the lab's scope does not cover the analytes tested |
| Corrected | v8.0's stage 02 lists "Seal ID Printed on CoA" as an *input*. It is an **output condition**. If it is treated as an input, its absence silently degrades the evidence from `LOT` scope to `SAMPLE` scope without changing the verdict |

### S7 — WORM lock, authenticity grade, extraction record

| Field | Value |
|---|---|
| Actor | Node 5 (Rakshith Sindhe E) |
| Zone / repo | R for the raw artefact; C for the tokenised derivative |
| Input | Raw COA PDF; graded lab authenticity Method A to D |
| Output | Object-locked original; canonical analyte JSON; **extraction record** (parser names, versions, ordering, normalisation rules) |
| Fail closed if | The two parsers agree on any value but disagree on any *unit*, sign, or `<` qualifier and the disagreement is not resolved by a third read; Method D (unsigned email attachment) is claimed at `LOT` scope |
| Corrected | v8.0 requires the two parsers to match "100%", which is unimplementable across independent extraction libraries — they differ on whitespace, ordering and NaN encoding. The enforceable rule is: **agreement is required on the value set, the unit set and the comparator set, per field, and any residual difference is a `CONFLICT_ESCALATE`, not a numeric tolerance**. This is the only version of the requirement that can pass its own test |

The bundle must carry the extracted values, the extraction method and its version
(OD-43b), or replay covers evaluation only and says nothing about extraction.

### S8 — Rule pack selection and evaluation

| Field | Value |
|---|---|
| Actor | Node 2 (Trisha JM) — one implementation, `invictus-contracts/verdict.py` |
| Zone / repo | C |
| Input | Canonical analyte JSON; signed importers' packs for EU, GB and XI; **authenticated** expected clearance date |
| Output | Verdict + reason code + the pack hash actually used |
| Fail closed if | No pack covers the clearance date; the date is not derived from a signed source; the analyte is present but the pack carries no comparator for it; the residue is at the limit of quantification and the limit exceeds the maximum residue level |
| Corrected | v8.0's invariant `valid_from ≤ expected_clearance_utc ≤ valid_to` is correct arithmetic over an unauthenticated input. See §4 |

Residue handling, in order: not detected → below limit of quantification →
equal to the limit → present. Each maps to one comparator in the signed pack.
There is no fifth case and no rounding of a reported value to make a comparison
pass.

### S9 — Verdict issued, bundle sealed, lot released

| Field | Value |
|---|---|
| Actor | Node 0 (Manohar MN) + Named Deputy co-sign; Node 6 arms the timer |
| Zone / repo | R for signing keys; C for the bundle and `/verify/<token>` |
| Input | Verdict, evidence manifest, rule pack hash, extraction record, H0 and custody chain |
| Output | Offline proof bundle: Ed25519 signature over verdict and manifest, RFC 3161 anchor, published verification key |
| Fail closed if | Either signature is missing; the bundle omits the related-party disclosure (OD-41); the verdict is a re-issue of one already issued — `BLOCKED` is terminal and a verdict is immutable once issued (Invariant 7, OD-44) |
| Claim string | *Submitted evidence is consistent with rule set `<hash>` effective `<date>` for destination `<regime>` as evaluated on `<UTC_timestamp>`, for the analytes tested.* Nothing stronger, ever |

---

## 4. The clearance date — the highest-value fix

`expected_clearance_utc` decides which pack applies, and therefore decides the
verdict. In v8.0 it arrives at the engine as an unauthenticated field. Two
consequences: whoever supplies it chooses the rule set, and a date that drifts
after issuance never triggers re-evaluation.

Required handling:

1. The date is derived from a signed booking or declaration document, and the
   document digest enters the bundle next to the date it produced.
2. The engine stores the date with the pack hash it selected, so the pair can be
   replayed without recomputing the selection.
3. Re-evaluation fires on **both** triggers: publication of a superseding pack,
   and drift of the clearance date across a pack boundary.
4. A re-evaluation never mutates the prior verdict. It creates a new append-only
   record (Invariant 7).

| Trigger | Action | Who signs |
|---|---|---|
| New pack published | `REEVALUATION_REQUIRED` for open lots | Node 2, notified to Node 0 |
| Clearance date moves across a boundary | `REEVALUATION_REQUIRED` | Node 6 timer |
| Date source unavailable or unsigned | `HOLD` | Node 5 |
| Lot already `BLOCKED` | No action — terminal | — |

---

## 5. Verdicts and exits

| Verdict | Meaning | Exit path | May it be cleared by |
|---|---|---|---|
| `PASS` | Evidence consistent with the selected pack | Release | Node 0 + Named Deputy co-sign |
| `HOLD` | Missing, unverified, expired or ambiguous input | Fresh evidence for the missing attestation | Node 0 + Node 5, documented root cause (OD-03) |
| `CONFLICT_ESCALATE` | Parsers, duplicate COA or seal collision | Joint forensic audit | Node 0 + Node 2 (OD-03) |
| `BLOCKED` | Analyte exceeds the limit | None — terminal | Nobody (Invariant 7) |

Borderline results are never human-overridden. The only exit is a fresh
accredited re-test on a newly sealed sample, which produces a new `lot_id`
lineage and a new append-only record (Invariant 8).

---

## 6. Corrections to the v8.0 artefact

Ten deltas. Each is a one-line change to the document and a testable condition in
the runbook.

| # | v8.0 says | Correction | Severity |
|---|---|---|---|
| C-1 | Sampler mints H0 | Intake Gate mints H0; the device signs a capture envelope | P0 |
| C-2 | `SHA-256(lot_id · GPS · UTC · seal_photo)`, a flat concatenation | Canonical struct hash over five attestations, both timestamps inside | P0 |
| C-3 | Clearance date is an engine input | Authenticated, digest-backed, re-evaluated on drift | P0 |
| C-4 | Parsers must match 100% | Per-field agreement on values, units and comparators; residual difference escalates | P0 |
| C-5 | Node 0 holds vault, rule-signing and release keys | Three key classes, three holders, hardware-backed (OD-01) | P0 |
| C-6 | Bundle carries verdict and manifest | Bundle also carries extracted values, extraction method and version (OD-43b) | P1 |
| C-7 | Extraction from Regulation (EU) 2019/1793 | Maximum residue levels come from Regulation (EC) 396/2005; 2019/1793 is an increased-checks list | P1 |
| C-8 | No measurement uncertainty rule | State the treatment: reported value compared as reported, uncertainty noted not netted, per ILAC G8 framing | P1 |
| C-9 | "8 Nodes", seven numbered | Publish a roster with a stable number per node and no implied eighth | P1 |
| C-10 | Stage 01 owner list: Nodes 1, 3 and 4 | Swimlane and text must agree; the stage owner is the one who can stop the lot | P2 |
| C-11 | Canary quarantine with no appeal | Publish scope, duration and appeal path for the quarantine state | P2 |
| C-12 | PDF names live counterparties | Redact before any external circulation; the names belong in Zone L only | P0 |

C-12 is not a missing feature. It is a partition breach in a document heading for
reviewers.

---

## 7. What a reviewer will ask, and what answers it

| Question | Answer | Artefact |
|---|---|---|
| Who chose the rule set? | The signed pack effective on an authenticated clearance date | S8 + bundle pack hash |
| Who drew the sample? | An allow-listed sampler independent of exporter and testing lab | S3 + allow-list version |
| Was the seal intact at the lab? | Photograph digest plus seal id printed on the COA | S6 |
| Can I check this without your servers? | Published Ed25519 key, RFC 3161 anchor, offline bundle | S9 |
| Does the verdict replay? | Verdict and extraction both replay from stored inputs and stated versions | S7 + S8 |
| What if the numbers are borderline? | Fresh re-test on a newly sealed sample; no human override | §5 |
| Is the sample representative of the lot? | Unknown and stated as such; sampling design is `POLICY` with a named author | S2 |
| Who pays, and does the fee depend on the outcome? | The judged party pays; no refund on `HOLD`; hold rates published by cohort | OD-44 |
| Do you adjudicate lots you own? | Not while a paying tenant exists; related-party disclosure printed on every bundle | OD-41 |
| Why should I trust the human sign-off? | You should not have to — the signature is a release control, not an evidence claim | S9 |

---

## 8. The paper-first pilot

Two lots, one corridor, no application code. This is the fastest way to find out
whether the design survives contact with a yard.

| Step | What is done by hand | What it proves |
|---|---|---|
| 1 | Printed sampling plan, signed by the sampler | The plan is usable in the field and the author line is honest |
| 2 | Numbered seals applied, photographed, seal ids written on the waybill | The physical anchor exists and a human will transcribe it correctly |
| 3 | Photographs hashed at the Intake Gate, H0 computed | The canonical form is stable across two independent lots |
| 4 | Lab asked, in writing, to photograph the seal and print the id on the COA | Whether the binding is obtainable at all in this corridor |
| 5 | Verdict computed from the rule pack without any UI | The engine is the product; the interface is decoration |
| 6 | Bundle assembled and checked on a machine that has never seen the system | Replay works from the bundle alone |

The outcome that matters is step 4. If the lab will not print the seal id, no
amount of software produces `LOT` scope, and the architecture needs to say so
before it is sold.

---

## 9. Build sequence

| Phase | Deliverable | Node · Zone · Repo | Acceptance |
|---|---|---|---|
| P0 | Two paper lots, one bundle, replayed offline | Node 0 · R | A third party reaches the same verdict from the bundle alone |
| P1 | `EvidenceEnvelope` schema and `verify_envelope()` recomputing H0 | Node 5 · C/R · `invictus-contracts` | Tampering with any one field changes H0; reordering uploads does not |
| P2 | Rule pack signing, selection by authenticated date, single verdict table | Node 2 · R/C | Golden suite passes; a second implementation fails CI |
| P3 | Capture app, one surveyor, online only | Node 4 · L | Envelope signed on device, verified at gate, mock GPS rejected |
| P4 | Durable audit store, re-evaluation timers, offline verification page | Node 3, Node 6 · C | Survives redeploy with `snapshot_verified` and audit history intact |

P4 exists because Node 3 currently runs on an ephemeral disk. Any claim of audit
durability made before P4 is true only until the next deploy.

---

## 10. Acceptance suite — before the first paying tenant

The OD-07 gate holds until these pass.

1. Signed pack selection returns the same pack for the same authenticated date, twice.
2. A date moving across a pack boundary raises `REEVALUATION_REQUIRED` without mutating the prior verdict.
3. A COA whose seal id does not match the custody chain yields `HOLD`, not `SAMPLE`.
4. Two parsers disagreeing on one unit yield `CONFLICT_ESCALATE`.
5. A missing measurement-uncertainty statement is recorded, not silently ignored.
6. A residue at the quantification limit with that limit above the maximum yields `BLOCKED`.
7. `BLOCKED` cannot be re-signed, amended or exited by any code path.
8. A bundle verifies offline with the published key and no network access.
9. A bundle from a lot the trading book owns is refused while a tenant exists.
10. A capture envelope with a device clock ahead of the gate clock is flagged, not rejected outright, and both times appear in the bundle.
11. The same seal id applied to two sub-samples yields `HOLD`.
12. No external artefact contains a barred term or an unsourced threshold.

---

## 11. Decisions required from Node 0

| Id | Decision | Blocks |
|---|---|---|
| D-1 | Commodity | Every pack and every comparator |
| D-2 | Destination regime for the pilot | Pack selection |
| D-3 | Rule source and its citation discipline | Pack signing |
| new | H0 is minted at the Intake Gate, never on a field device | S4, P1 |
| new | The sampler app is a Zone L client carrying real names and personal data | S3, P3 |
| new | Clearance date must be digest-backed and re-evaluated on drift | S8 |
| new | Extraction record version is a bundle field | S7 |

The four `new` lines should be minted as OD-47 to OD-50 at the next register
revision. Until they are, this document is a proposal and the v8.0 artefact
remains the operative description.

---

## 12. Document control

This document cites OD ids. Per OD-46, `governance/OD_REGISTER.md` must travel
with it in any set sent to a reviewer, investor, buyer or counsel. A set without
the register is defective and is not sent.

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-05 | First runbook. Nine steps, twelve corrections to the v8.0 artefact, paper-first pilot, build sequence, acceptance suite. `PROPOSAL` throughout. |
