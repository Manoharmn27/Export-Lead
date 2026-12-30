# INVICTUS-CORE — 2D ADJUDICATION ARCHITECTURE v8.1

**Status:** `PROPOSAL` — requires Node 0 signature. Supersedes v8.0 as a specification; v8.0 remains the reference narrative.
**Owner:** Manohar MN (ELITE-MANU), Node 0 · **Drafted by:** AEGIS · **Date:** 5 December 2026
**Circulate with:** `governance/OD_REGISTER.md`. A set that cites OD ids without the register is defective (`OD-46`).
**Companion:** `docs/INVICTUS_2D_ARCH_v8.1.html` (interactive; nine stages, topology, corrections ledger, build sequence).

---

## 0. The answer

v8.1 is v8.0 with twelve named defects corrected and five stages expanded to nine, so that every stage has one owner, one output and one condition that stops it. The architecture does not change shape: physical sample, signed envelope, custody chain, locked certificate, resolved pack, verdict, dual release, bundle. What changes is **where the root hash is minted** (server, not device), **how the address is computed** (canonical struct, not concatenation), **how the clearance date is authenticated**, **how two extractors are reconciled** (per field, not per document), and **who holds which key** (three classes, not one human). Nothing here is a new feature. Each item is a condition the current design states but does not enforce.

---

## 1. Corrections carried into v8.1

| # | v8.0 said | v8.1 condition | Severity | Where |
|---|---|---|---|---|
| C-1 | Sampler mints the origin root hash | Intake Gate mints H0 from a signed envelope; the device holds no minting key | P0 | Stage 03 |
| C-2 | `H0 = SHA-256(lot · GPS · UTC · photo)` | Canonical length-prefixed struct over five attestations, both timestamps inside | P0 | Stage 03 |
| C-3 | Clearance date is an engine input | Authenticated, digest-backed assertion with a recorded tolerance | P0 | Stage 06 |
| C-4 | Two parsers must agree on the whole document | Per-field agreement on value, unit and comparator; residual difference escalates | P0 | Stage 05 |
| C-5 | Node 0 holds vault, rule-signing and release keys | Three key classes, three holders, hardware-backed (`OD-01`) | P0 | Stage 08 |
| C-6 | Bundle carries verdict and manifest | Bundle also carries extracted values, extraction method and version (`OD-43b`) | P1 | Stage 09 |
| C-7 | Limits read from Regulation (EU) 2019/1793 | Limits are set in Regulation (EC) 396/2005; 2019/1793 is an increased-checks list | P1 | Stage 06 |
| C-8 | No measurement-uncertainty rule | Compared as reported; uncertainty recorded and never netted, per ILAC G8 framing | P1 | Stage 07 |
| C-9 | Eight nodes, seven numbered | Roster of seven, stable number each, no implied eighth | P1 | §3 |
| C-10 | Stage 01 owner list contradicts the swimlane | One owner per stage: the party who can stop the lot | P2 | Stage 01 |
| C-11 | Canary quarantine with no appeal | Scope, duration and appeal path published; each hit logged as an incident | P2 | Topology |
| C-12 | PDF names live counterparties | Names redacted before circulation; identity stays in Zone L | P0 | Document control |

C-12 is not a missing feature. It is a partition breach inside a document written for reviewers.

---

## 2. The nine stages

Each row is a stage, its zone, its owner, the artefact it must produce, and the single condition that halts it. "Halts" means `HOLD`, `CONFLICT_ESCALATE`, `REEVALUATION_REQUIRED` or `BLOCKED`; never `PASS`.

| # | Stage | Zone | Owner | Output | Fails closed when |
|---|---|---|---|---|---|
| 01 | Sealed sampling under a recorded plan | L | Sampler (allow-list) | Signed capture envelope | No allow-listed sampler, no signed plan, or device clock outside the server window |
| 02 | Counterparty screen and device enrolment | L | Pareekshith | Assertion with TTL, enrolled device key | Expired assertion, unresolved identity, unenrolled device |
| 03 | Intake Gate mints H0 | R | Manohar MN | H0 + attestation record | Any attestation missing, duplicated or out of order; H0 re-mint attempted |
| 04 | Hash-chained custody handoffs | L | Pareekshith | Chain Hn to lab receipt | Seal id on the certificate differs from the chain; link missing |
| 05 | WORM lock and per-field extraction | C | Rakshith Sindhe E | ExtractionRecord | Value, unit or comparator disagreement; authenticity grade D |
| 06 | Pack resolution and authenticated clearance date | C | Trisha JM | Pack hash + effective window | No pack effective on that date; unsigned pack; assertion without digest |
| 07 | Verdict evaluation | C | Rakshith Sindhe E + Trisha JM | Verdict + reason codes + rule hash | Required analyte absent; unit not convertible; pack expired |
| 08 | Dual-human release under three key classes | R | Manohar MN + Named Deputy | Released verdict record | One signature, one key class, kill switch pulled, amendment attempted |
| 09 | Offline-verifiable bundle and verifier | C | Sayed Abdul Rahman | PDF + JSON + manifest, `/verify` | Unpublished key, missing extraction record, PDF and JSON disagree |

### 2.1 What each stage is really defending

**01 to 04 defend the sample.** The verdict is about a sealed physical object, not a PDF. If the seal cannot be tied to the certificate, stages 05 onward are adjudicating a document of unknown provenance. This is why C-1 matters more than it looks: a device-minted H0 makes a falsified certificate indistinguishable from an honest one, and the whole rest of the chain inherits the lie.

**05 defends the number.** Two extractors reading the same locked PDF will diverge on units, comparators and decimal separators. Whole-document equality is unimplementable, so the check has to be per field, and the residual difference has to escalate rather than resolve itself. The ExtractionRecord is what lets a replay cover extraction and not just comparison.

**06 defends the date.** A limit is a function of the pack effective on the clearance date. If the date is a free input, the pack is chosen by whoever types it. It must be an assertion with a digest and a tolerance, and drift must produce a re-evaluation rather than silence.

**07 defends the comparison.** One table, Python `Decimal`, generated from the signed pack, with statutory and policy reason codes separated (`OD-45`). Four states, not two: non-detect, below limit of quantification, equal, present.

**08 defends the release.** Separation of vault, rule signing and release is the control. A single human holding all three is a ratings agency with one employee.

**09 defends the claim.** The bundle is signed with our key, so a verifier still trusts the key; the honest claim is verification without our servers, with the key published and a timestamp anchor. The claim string names what is not proven: that the sample represented the whole lot.

---

## 3. Zone topology and the seven-node roster

| Zone | Repo | Holds | Forbids |
|---|---|---|---|
| R | `invictus-node0` | Identity vault, signed packs, kill switch, release policy, WORM raw custody, MT700 enclave | Unredacted cross-zone export |
| L | `invictus-left` | Legal names, UBOs, tax and customs ids, snapshots, screening, capture envelopes | Price, quote, margin, L/C amount, currency digit (published aggregates excepted, `OD-25b`) |
| C | `invictus-right` | Tokens, prices, redacted derivatives, verdicts, deal state, timers | Counterparty identity; own-entity identity permitted (`OD-25a`) |
| Core | `invictus-contracts` | Five schemas, one verdict table, redaction middleware, replay harness | Secrets, keys, live deal data |

| Node | Function | Owner | v8.1 change |
|---|---|---|---|
| 0 | Root control: vault, pack signing, release | Manohar MN | Three key classes separated in the design; `OD-01` still unimplemented |
| — | Aegis, read-only chief of staff | AEGIS | No write credential, no verdict authority, no vault access |
| 1 | Ingest vault and inbound firewall | Pareekshith | Commercial-figure quarantine applied recursively, at the boundary |
| 3 | Directory and regulatory extractor | Thanushree M N | Snapshots move to persistent storage; ephemeral disk voided the citation claim |
| 4 | Counterparty memory, sanctions, device ingress | Pareekshith | Enrols sampler devices; accepts envelopes, mints nothing |
| 5 | Evidence custody and rule evaluation | Rakshith Sindhe E | ExtractionRecord with method, version and per-field comparators |
| 2 | Governance gate and signed ledger | Trisha JM | Pack resolved on an authenticated assertion, digest stored |
| 6 | Timers, port telemetry, public verifier | Sayed Abdul Rahman | MT700 parsed in the Node-0 enclave; summary only enters Zone C (`OD-40`) |

**Seven nodes, numbered 0 to 6.** v8.0's "eight nodes" counted Aegis as a node while numbering seven. Aegis is an orchestrator, not a partition.

### 3.1 Control-plane gaps that survive v8.1

These are recorded, not papered over. A revised diagram does not close them.

| Gap | Consequence | Owner action |
|---|---|---|
| `OD-01` key split unimplemented | Vault, pack signing and release resolve to one human; stage 08 cannot refuse a single signature because there is no second holder | Name the Deputy (`OD-21`), provision hardware keys |
| `OD-42` sampler allow-list unsigned | No independent sampler can be named, so no `LOT`-scope verdict can be issued | Sign the allow-list; complete lab LOI with seal id printed on the certificate |
| D-1, D-2, D-3 unminted | No pack can be signed, so stage 06 has nothing to resolve | Mint commodity, destination and rule source |
| Node 3 on ephemeral disk | Snapshots and audit records die at redeploy | Move to persistent storage before any citation is used externally |

---

## 4. What to update — the change list

Eleven edits. Each is a file, an exact change, an owner and the gate it unblocks. This is the answer to "clear steps to be updated": work top to bottom, do not start a phase whose gate is red.

| # | Artefact | The edit | Owner | Unblocks |
|---|---|---|---|---|
| U-1 | `governance/OD_REGISTER.md` | Mint D-1, D-2, D-3, then `OD-47` to `OD-50` | Manohar MN | Every pack |
| U-2 | 2D architecture v8.0 | Replace the stage-01 formula and owner; relabel five stages as nine; drop the eighth-node claim; replace the whole-document parser rule | Manohar MN | External circulation |
| U-3 | `Adjudication/INVICTUS_LOT_BINDING_SPEC_v1.md` | Add the capture-envelope section and the canonical H0 form; state that the app mints nothing | Manohar MN | Stage 01–03 |
| U-4 | `invictus-contracts/models/` | Add `extraction_record`, `clearance_date_assertion`, `key_class` | Trisha JM | Stage 05–08 |
| U-5 | `verdict.py` | Implement four-state evaluation, statutory/policy reason split, uncertainty field | Rakshith Sindhe E | Stage 07 |
| U-6 | Pack registry | Store the citation per rule and a marker where no statute exists (`OD-45`) | Trisha JM | Stage 06 |
| U-7 | Bundle template | Print extraction method and version, pack hash, assertion digest, related-party disclosure | Rakshith Sindhe E | Stage 09 |
| U-8 | `/verify` and methodology page | Publish the verification key, the timestamp anchor, the sampling plan, replay instructions | Sayed Abdul Rahman | Stage 09 |
| U-9 | Quarantine runbook | Publish scope, duration and appeal path; log each hit as an incident | Pareekshith | C-11 |
| U-10 | Node 3 storage | Move snapshots and audit to persistent storage | Thanushree M N | C-9, durability |
| U-11 | Outbound pack checklist | Add a banned-vocabulary sweep and a name-redaction sweep before anything leaves | AEGIS (drafts), Manohar MN (signs) | `OD-38`, `OD-46` |

---

## 5. Build sequence

| Phase | Work | Owner | Exit gate |
|---|---|---|---|
| P0 | Sign D-1, D-2, D-3. One corridor, one HS code, no code written | Manohar MN | A pack can be named |
| P1 | Stages 01–04 with no verdict: envelope, enrolment, H0 minted at the gate, custody chain | Pareekshith | H0 reproducible from a stored envelope |
| P2 | Stages 05–07: WORM lock, per-field extraction, pack resolution, verdict table | Rakshith Sindhe E | Verdict replays from the bundle alone |
| P3 | Stages 08–09: separate key classes, dual release, bundle, published key, verifier | Manohar MN + Sayed | A stranger verifies without our servers |
| P4 | Durability and adversarial pass: persistent storage, kill-switch drill, quarantine appeal exercised, two-tenant isolation, foreign-origin rejection | Trisha JM | All twelve acceptance tests green |

**The paper-first pilot runs before P1.** Two lots, one corridor, no code: the sampler draws under the plan, the lab prints the seal id on the certificate, the pack is selected on a date both parties accept, and the verdict is computed by hand. The deciding outcome is the seal id on the certificate. If the lab will not print it, stage 04 has no anchor and the build is premature.

---

## 6. Acceptance tests

Twelve conditions. Each is executable, each is fail-closed, and a green build means nothing until all twelve pass on the same commit.

| # | Test | Expected |
|---|---|---|
| T-1 | Submit an envelope claiming a device-minted root | `HOLD`, reason `H0_NOT_MINTED_AT_INTAKE`, no H0 written |
| T-2 | Re-run the canonical hash with one field shifted | Different digest; vector test fails loudly |
| T-3 | Same seal, second certificate | Uniqueness violation, `CONFLICT_ESCALATE` |
| T-4 | Certificate without a seal id | `HOLD` at stage 04, before parsing |
| T-5 | Two extractors, one field differing in unit only | `CONFLICT_ESCALATE`, no averaged value |
| T-6 | Clearance assertion missing its digest | `HOLD` at stage 06 |
| T-7 | Shipment slips past tolerance | `REEVALUATION_REQUIRED`, prior verdict unamended |
| T-8 | Result above the pack limit | `BLOCKED`, terminal, no override path accepts a signature |
| T-9 | Single key holder attempts release | Release refused by the verifier, not by policy text |
| T-10 | Replay from the bundle with the server offline | Same verdict, byte-identical |
| T-11 | Cross-tenant record read | Denied, logged |
| T-12 | Foreign origin on a mutation | 403, logged |

---

## 7. Decisions this document depends on

| ID | Decision | State |
|---|---|---|
| `OD-47` | H0 minted at the Intake Gate; canonical form fixed in the schema | `PROPOSAL` |
| `OD-48` | Surveyor app is a Zone L client entering through Node 4 | `PROPOSAL` |
| `OD-49` | Clearance date is an authenticated assertion with a tolerance; drift triggers re-evaluation | `PROPOSAL` |
| `OD-50` | Extraction record carries method, version, comparator and agreement | `PROPOSAL` |

None is in force. Until all four are signed, stages 03, 05 and 06 are rehearsals: they can run and they cannot release.

---

## 8. Document control

- **Epistemic tags:** `CODEX` (decided) · `RATIFIED-PHASE1` (pilot only) · `PROPOSAL` (needs signature) · `ASSUMPTION` · `UNVERIFIED-REGULATORY`.
- **Regulatory basis.** Maximum residue levels are set in Regulation (EC) 396/2005 and its annexes. Regulation (EU) 2019/1793 establishes increased official controls and emergency measures; it does not set residue limits. Northern Ireland mapping remains `UNVERIFIED-REGULATORY` under `OD-05`.
- **No thresholds.** No limit, fee, percentage or currency figure appears in this document. Every one of them lives in a signed, effective-dated pack (`Invariant 5`).
- **Vocabulary.** The word *deterministic* appears here as part of the governing law and in describing the evaluation path; `OD-43` bars it from external artefacts until a verdict replays byte-for-byte. No term from the banned list in `AEGIS.md` §5 and `OD-38` is used as a claim in this document. The list itself is maintained in the register and is not reproduced here, so a sweep of this file returns nothing to adjudicate.
- **Scope of this document.** It specifies adjudication mechanics. It does not specify pricing, commercial terms, or fund movement, and it asserts no regulatory status.
