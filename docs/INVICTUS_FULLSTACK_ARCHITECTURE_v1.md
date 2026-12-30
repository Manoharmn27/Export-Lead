# INVICTUS-CORE — FULL-STACK ARCHITECTURE

**The whole path: from a named buyer in Erode to an importer replaying the verdict two years later.**
Version 1.0 · 30 November 2026 · Prepared by AEGIS for Manohar MN (ELITE-MANU), Node 0
**Status:** internal architecture baseline. Self-contained; carries no decision codes; requires no other file.

**A note on the title.** Internally we say *full-stack path*. The phrase "end-to-end" stays banned in every outbound artefact, because it is the word the traceability vendors use and it would place us in their category. This document is the architecture that phrase would have described.

**Tags:** `CODEX` decided · `PROPOSAL` designed, not yet ratified · `ASSUMPTION` model input · `UNVERIFIED-REGULATORY` reasoned, not fetched.

---

## 0. Scope of "the architecture"

The architecture covers the entire operating path, not only the software:

| # | Segment | Start | End |
|---|---|---|---|
| 1 | Demand | A buyer exists in the target list | A screened counterparty with a token |
| 2 | Physical | A lot is produced | A sealed sample with a custody chain |
| 3 | Evidence | Issuer documents arrive | Hashed, locked, extracted |
| 4 | Decision | Claims and rule pack are known | An append-only verdict |
| 5 | Proof | Verdict exists | A bundle a stranger can verify offline |
| 6 | Commerce | Order agreed | Payment realised, e-BRC issued |
| 7 | Replay | Bundle shipped with cargo | Importer re-derives the verdict without us |

**Deliberately outside scope:** certification, product safety assurance, customs brokerage execution, title transfer, fund custody, freight booking, insurance underwriting. Each is named in §13 with the reason.

**The single architectural sentence:** *six planes, five objects, one evaluator, one bundle format, zero trust in our own servers at verification time.*

---

## 1. The stack in one picture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ P6  HUMAN & AUTHORITY PLANE          who may do what, and what nobody may do │
│     Node 0 · Deputy · AEGIS · contracts maintainer · squad · kill switch     │
└──────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────────────────┐
│ P5  TRUST & DATA PLANE               zones, tokens, ledger, retention        │
│     Zone R (root) │ Zone L (identity) │ Zone C (commerce) │ shared contracts │
└──────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────────────────┐
│ P4  PROOF & DISTRIBUTION PLANE       the artefact that leaves the building    │
│     bundle (pdf+json+manifest+sig+tst) → verify page → offline verifier      │
└──────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────────────────┐
│ P3  DECISION PLANE                   the only place a judgement happens      │
│     claim vocabulary · rule packs · pure evaluator · verdict append-only     │
└──────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────────────────┐
│ P2  EVIDENCE PLANE                   bytes become checkable facts            │
│     intake gate → WORM lock → tokenised derivative → extraction + method     │
└──────────────────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────────────────┐
│ P1  PHYSICAL & CUSTODY PLANE         the part software cannot fake           │
│     lot → sampler → seal → lab → certificate → CHA → port → vessel           │
└──────────────────────────────────────────────────────────────────────────────┘
        ▲                                                          │
        │  facts flow up (each plane may only read the one below)  │
        └──────────── release decisions flow down (P6 → P1) ───────┘
```

**The one rule that makes the stack safe:** information flows up, authority flows down. No plane may write into a plane below it. The evaluator cannot sample. The sampler cannot sign a rule pack. The bundle cannot rewrite a verdict. A human release cannot rewrite evidence.

---

## 2. The path, numbered — one consignment

Every row is a real transition with an input, an output, an owning plane and a store.

| # | Step | Input | Output | Plane · store | Owner |
|---|---|---|---|---|---|
| 1 | Buyer discovery | Trade-board and association data | Named buyer: company, port, shipment count | P5 (L) · lead table | Sales |
| 2 | Screen | Legal name | Registry, VAT/EORI, sanctions result, signed note | P5 (L) · screening record | Screening |
| 3 | Tokenise | Clearing screening note | `BUY-…` token in Zone C; name never leaves L | P5 · token map (R) | Screening |
| 4 | Pre-check sample | Lot candidate | Indicative panel result, `SAMPLE` scope | P1→P2 · artefact store | Lab liaison |
| 5 | Quote and PI | Token, volume, destination | Price, PI, contract, payment-ladder position | P5 (C) · deal record | Node 0 |
| 6 | Produce lot | Order | Physical lot with `lot_id` | P1 · lot register | Processor |
| 7 | Intimate and sample | Lot ready | ESS intimation, independent sampler, seal record | P1 · custody record | Node 0 + sampler |
| 8 | Test | Sealed sample | Analytical report from the accredited lab | P1 · artefact store | Lab |
| 9 | Certificate | Cleared report | Official Certificate | P1 · artefact store | Authority |
| 10 | Intake | Report + certificate bytes | Hash, WORM object, tokenised derivative | P2 · WORM + derivative | Intake gate |
| 11 | Extract | Derivative | Values + analyte + method + method version | P2 · extraction record | Extractor |
| 12 | Evaluate | Subject + Claim + Evidence + RulePack | `PASS` / `HOLD` / `FAIL` / `BLOCKED` + reason codes | P3 · verdict table (append-only) | Evaluator |
| 13 | Bundle | Verdict + artefacts | PDF + JSON + manifest + signature + timestamp | P4 · bundle store | Bundler |
| 14 | Ship | Bundle + cargo | Shipping bill, LEO, on-board BL, CHED by importer | P1 · customs record | CHA |
| 15 | Publish | Bundle | `/verify/<token>` reachable without login | P4 · static verify store | Bundler |
| 16 | Present and release | Document set | Bank presentation, dual release R1/R2 | P6 · release ledger | Node 0 + Deputy |
| 17 | Realise | Bank credit | e-BRC, ledger entry | P5 (C) · ledger | Finance |
| 18 | Replay | Bundle alone | Re-derived verdict, offline | P4 · none (verifier) | Importer |

**Where it breaks today, in order of likelihood:** step 7 (sampler not independent, or seal not bound to the lot) · step 11 (extraction method unrecorded, so replay is impossible) · step 12 (reason code is policy but printed as if statutory) · step 16 (single signer, no deputy). These four are the architecture's real risk surface, not the code.

---

## 3. Plane by plane

### 3.1 P1 — Physical and custody plane

Software's job here is narrow: **make the physical chain representable, then refuse anything that is not represented.**

| Component | Responsibility | Interface | Failure if absent |
|---|---|---|---|
| Lot register | One never-reused `lot_id` per physical lot; declared quantity, origin, processor, production window | Written by producer, read by every plane | Claims attach to an unnamed pile; replay is meaningless |
| Sampler allow-list | Named, accredited, independent of the testing lab | Read by intake gate | A lab-sampled, lab-tested sample — circular evidence |
| Sealing record | Seal id, sample mass, number of increments, photographs, draw timestamp, sampler identity | Attached to the evidence object | A clean sample with no physical provenance |
| Sampling plan | Increments, mass, tool, container, per product class | Lives in the rule pack | Sampling adequacy becomes an opinion |
| Custody chain | Every hand: sampler → courier → lab → archive | Signed transitions | Chain of custody is asserted, not shown |
| Lab and certificate issuers | Accreditation id, scope, validity window | Matched against the issuer allow-list | An unaccredited or out-of-scope report passes |
| Movement record | ESS intimation, shipping bill, AD code, LEO, on-board BL, CHED reference | Read-only into P2/P4 | The verdict cannot be tied to the consignment that moved |

**Design constraint that must survive contact:** the pipeline never *creates* a physical fact. It records one that a named party asserted, with the evidence for the assertion. A missing sampler identity is a `HOLD`, never a prompt to type one in.

### 3.2 P2 — Evidence plane

```
issuer artefact (pdf / xml / image)
        │
        ▼
[ INTAKE GATE ]  1. classify document type
        │        2. compute SHA-256 over raw bytes
        │        3. write raw to WORM bucket (object lock, compliance mode)
        │        4. refuse if hash already exists under a different lot
        │        5. produce tokenised derivative: identity stripped, numerics byte-identical
        ▼
[ DIFF TEST ]    automated: every numeric token in derivative == numeric source
        │        (a failure is a P0; the lot cannot proceed)
        ▼
[ EXTRACTION ]   analyte · value · unit · comparator · method · method version · lab id · report date
        │        method and version are part of the bundle, not metadata
        ▼
[ EVIDENCE OBJ ] hash · issuer · accreditation ref · scope ∈ {SAMPLE, LOT, PROCESS, SYSTEM}
                 validity window · custody chain ref · lot ref
```

| Rule | Statement | Consequence of violation |
|---|---|---|
| E1 | Raw bytes are written once, never edited, never deleted before retention expiry | Custody is not provable |
| E2 | Every downstream object references a hash, never a filename | Documents get renamed; hashes do not |
| E3 | Numerics in the derivative are byte-identical to source | Redaction becomes falsification |
| E4 | Extraction records the method and its version | Replay covers evaluation only, which is not replay |
| E5 | Re-submission of the same bytes under a different lot is refused and flagged | Recycled certificates enter the system |
| E6 | An artefact outside its validity window cannot be promoted to `LOT` scope | An expired report releases a fresh lot |
| E7 | Identity redaction is allow-list based, not pattern based | A regex misses a name and leaks a counterparty into Zone C |

**What the evidence plane is not:** a document management system, an OCR product, or a filing cabinet an operator can browse. It has one write path (the gate) and one read path (the evaluator and the bundler).

### 3.3 P3 — Decision plane

**The evaluator is pure.** Given `(subject, claims, evidence, rule pack, evaluation config)` it returns exactly one verdict. It performs no I/O, reads no clock, opens no network socket, consults no database for limits, and uses `Decimal` exclusively. If it cannot decide from its inputs, it returns `BLOCKED` — never a default `PASS`.

```
evaluate(subject, claims[], evidence[], rulepack, config) -> Verdict
```

| Stage | Question | Refusal |
|---|---|---|
| 1 Subject integrity | Is the lot id valid, unused for another lot, and is its declared quantity consistent with the evidence scope? | `BLOCKED` — subject defect |
| 2 Claim coverage | Is every claim in the vocabulary for this product class, and does each have evidence? | `HOLD` — missing evidence |
| 3 Evidence admissibility | Issuer allow-listed, accreditation in scope and valid, artefact unexpired, custody chain unbroken, hash present? | `HOLD` — inadmissible evidence |
| 4 Scope sufficiency | Is `SAMPLE` evidence being used for a `LOT` claim? | `HOLD` — scope-insufficient, reason code `POLICY` |
| 5 Rule resolution | Exactly one rule pack matches (product class × destination regime × document class) and is effective on the evaluation date? | `BLOCKED` — no unambiguous rule |
| 6 Comparison | Per rule: measured value vs limit, comparator applied, unit normalised | `FAIL` if out of limit |
| 7 Conflict | Do two admissible artefacts disagree on the same claim? | `HOLD` — conflict; never pick "the better one" |
| 8 Verdict assembly | Outcome, reason codes tagged `STATUTORY` (cited) or `POLICY` (author + basis), rule hash, effective date, bundle hash, UTC timestamp | — |

**Reason-code discipline.** Every code carries: a stable identifier, a class (`STATUTORY` / `POLICY`), a human sentence, a citation or a named policy author, and the field it refers to. A verdict page that prints a policy reason without saying it is policy is a defect, not a wording issue.

**Rule packs.** Signed, hashed, effective-dated, never mutated. Publication is a ceremony, not a commit:

```
draft → peer review (technical + regulatory) → Node 0 signature → content hash →
effective-from set → published → old pack retained, never deleted → both listed on the
public methodology page with their hashes
```

A pack that has not been signed cannot be selected by the evaluator. A pack whose effective window has closed cannot be selected either. There is no "latest pack" lookup at evaluation time — the pack is resolved from the effective date and pinned by hash in the verdict.

### 3.4 P4 — Proof and distribution plane

**The bundle is the product.** The platform is a way to produce it.

| Component | Content | Verifies what |
|---|---|---|
| `bundle.json` | Verdict, subject, claims, evidence summaries, rule pack reference, extraction method, reason codes, disclosure string | The conclusion |
| `bundle.pdf` | Human-readable rendering of the same facts, no extra claims | A person with no tooling |
| `manifest.json` | SHA-256 of every attached artefact and of the two files above | The inputs |
| `signature` | Detached signature over the manifest | Authorship |
| `verification-key` | Published public key + fingerprint + revocation note | Independence from our servers |
| `timestamp.tsr` | RFC 3161 token over the manifest digest | Existence at a time |
| `artefacts/` | Raw report, seal record, photographs, custody transitions | The physical link |
| `README` | How to verify without us, in plain steps | That verification is possible at all |

**Verification has three levels, and each must be stated honestly:**

| Level | Who can do it | What it proves | Limitation |
|---|---|---|---|
| 1 | Anyone, browser only | Manifest integrity and signature against the published key | Depends on our key not being compromised |
| 2 | Anyone, small local verifier, offline | Same, plus rule pack hash, plus re-evaluation if the pack is embedded | Requires the verifier binary and the pack |
| 3 | Anyone, with the archive | Byte-for-byte replay of extraction and evaluation | The archive is ours; we say so |

**Claim discipline in the artefact itself:** "verified without our servers", never "without trusting us". The key is ours, the timestamp authority is not, and the sentence on the page says both.

**The verify page** is static output keyed by token: no login, no account, no database query at render time, no JavaScript requirement for the core facts, and a printed fallback containing the hash and the fingerprint so a paper copy remains checkable. It must degrade to plain HTML when fonts, images or scripts fail.

### 3.5 P5 — Trust and data plane

| Zone | Store | Contents | Hard boundary | Enforcement |
|---|---|---|---|---|
| **R — Root** | Isolated account, separate credentials, no shared network path | Identity vault (token map), signed packs, keys, kill switch, WORM raw custody, bank enclave | No bulk export; every read logged | Hardware-backed keys, break-glass procedure, two-person rule |
| **L — Identity** | Separate account | Legal names, UBOs, tax/customs ids, registry and sanctions results, `CounterpartyAssertion` | No price, quote, margin, L/C amount — published aggregate customs statistics excepted | Column-level classification, CI lint, export allow-list |
| **C — Commerce** | Separate account | Tokens only, prices, redacted COA derivatives, verdicts, deal state, AD code, LEO, timers | No counterparty names, UBOs, emails, phones, tax ids — own-entity identity excepted | Same |
| **Shared** | Package registry | Pydantic schemas, rule engine, redaction, CI golden and canary suites | No secrets, no live data | Reviewed merges only |

**Cross-zone rule.** The only sanctioned joins are: token → deal, token → screening verdict, token → bundle. A join that reconstructs a name beside a price is not a feature request; it is a security incident, and the response is quarantine, not a ticket.

**Named exceptions, written down so they are not silent breaches:** (a) an MT700 carries operative legal names and is parsed only inside Zone R, emitting five fields into C; (b) own-entity identity (Invictus, its CHA, its bank) is legal in C; (c) published aggregate customs statistics are legal in L.

**Retention and deletion.** Evidence retention is set per regime in the rule pack, not in code. Deletion of raw evidence before expiry is refused by the storage layer itself (object lock). Personal data in Zone L carries a lawful basis, an opt-out path and a suppression list that survives re-import.

### 3.6 P6 — Human and authority plane

| Control | Mechanism | Why it is architectural, not procedural |
|---|---|---|
| Dual release | Money-out and title-document release each need two distinct signers with distinct hardware keys | A single compromised session cannot move cargo or cash |
| Rule signature | Only Node 0 signs; AEGIS drafts | The entity that writes limits never authorises them |
| Verdict authority | No human, including Node 0, may edit a verdict | Editing is what makes a verdict an opinion |
| Kill switch | Any squad member pulls with zero friction; clearing needs Node 0 + Deputy after root cause | Consent cannot be a bottleneck in one direction and a formality in the other |
| AI boundary | AEGIS drafts, audits, tests, refuses; never signs, issues, clears, releases, or merges its own change | The system's most capable actor holds no authority |
| Related-party gate | No verdict on a lot the trading book owns while the compliance entity is the same entity | Prevents issuer-pays capture at the structural level |

**Escalation ladder, in one line each:** ambiguity ⇒ `HOLD` (evaluator) → disputed evidence ⇒ re-sample, never re-read (Node 5) → rule conflict ⇒ pack recall and re-issue (Node 0) → boundary breach ⇒ quarantine and incident (Node 0 + Deputy) → kill switch ⇒ freeze releases, keep verification live (anyone, then Node 0 + Deputy).

---

## 4. Runtime topology

```
                       ┌─────────────────────────────┐
  exporter / importer  │  edge: verify page + API     │  static verify, no auth
                       │  TLS, rate limit, WAF        │  auth only for tenant actions
                       └──────────────┬──────────────┘
                                      │
        ┌─────────────────────────────┼──────────────────────────────┐
        ▼                             ▼                              ▼
┌───────────────┐            ┌────────────────┐            ┌────────────────┐
│ intake-worker │            │ decision-svc   │            │ bundle-svc     │
│ hash, WORM,   │            │ pure evaluator │            │ render, sign,  │
│ derivative,   │            │ + rule resolver│            │ timestamp,     │
│ diff test     │            │ Decimal only   │            │ publish        │
└───────┬───────┘            └───────┬────────┘            └───────┬────────┘
        │                            │                             │
        ▼                            ▼                             ▼
  WORM object store          verdict table (append-only)     bundle store + CDN
  derivative store           rule pack store (signed)        published key
        │                            │
        └──────────► event bus (lot.created, evidence.locked, verdict.issued,
                                 bundle.published, release.requested) ◄──────┐
                                                                           │
        ┌──────────────────────────────────────────────────────────────────┘
        ▼
  ops console (Zone C): timers, HOLD queue, release requests, kill-switch state
  Zone L console: discovery, screening, suppression — separate login, separate data
```

| Service | Synchronous or queued | Idempotency | Owns | Must never |
|---|---|---|---|---|
| Intake | Queued, at-least-once | Content hash as key | Raw bytes, derivative, diff result | Interpret the document |
| Decision | Synchronous, deterministic | `(lot, rulepack, evidence-set)` key | Verdict row | Read the clock, the network, or a mutable table of limits |
| Bundle | Queued after verdict | Verdict id as key | Bundle, signature, timestamp | Alter a verdict field |
| Verify | Read-only | — | Nothing | Require login or JavaScript for core facts |
| Timers | Scheduled | Timer id | Deadlines (L/C expiry, presentation window, cut-off, pack expiry) | Act without human confirmation |
| Ops console | — | — | Workflow state | Edit evidence or verdicts |

**Why the evaluator is a separate service and not a library call inside the API:** it can be run offline against an archived bundle by a third party. That property is the product. A library that needs a database connection to run is not the same object.

---

## 5. Data contracts

### 5.1 The five objects, at field level

| Object | Identity | Required fields | Immutability |
|---|---|---|---|
| **Subject** | `lot_id` | origin, processor, production window, declared quantity, custody chain ref | Created once; only state transitions append |
| **Claim** | `(lot_id, claim_id)` | vocabulary id, asserted value, unit, comparator, subject ref | Values fixed at evaluation time |
| **Evidence** | `hash` | issuer id, accreditation ref + scope, scope enum, issue date, validity window, custody ref, extraction record id | Immutable once locked |
| **RulePack** | `(product_class, regime, doc_class, semver)` | content hash, effective-from, effective-to, signer, `statutory|policy` marker, rule rows | Immutable; superseded, never edited |
| **Verdict** | `verdict_id` | outcome, reason codes, rule hash + effective date, bundle hash, UTC timestamp, evaluator version | Append-only; no update path exists in the schema |

`tenant_id` is mandatory on every model, including internal ones. A schema change that omits it fails CI, not review.

### 5.2 State machine

```
DRAFT ─► LOT_OPEN ─► SAMPLED ─► EVIDENCE_LOCKED ─► EVALUATED ─► BUNDLED ─► SHIPPED ─► PRESENTED ─► REALISED
             │           │              │               │
             │           │              │               └─► HOLD ──► (re-sample | new evidence | new pack) ─► EVALUATED
             │           │              └─► BLOCKED  (terminal)
             │           └─► WITHDRAWN
             └─► CANCELLED

disputes: DISPUTED (from any post-EVALUATED state) ─► RECALL ─► REFUND
```

Rules the schema enforces: `BLOCKED` has no outgoing edge. A `HOLD` cannot clear by editing evidence; it clears only by a new evidence object or a new rule pack. `REALISED` requires a release ledger entry with two distinct signers.

### 5.3 Event taxonomy

`lot.created` · `lot.sampled` · `evidence.locked` · `extraction.completed` · `extraction.diff_failed` · `verdict.issued` · `verdict.held` · `verdict.blocked` · `bundle.published` · `release.requested` · `release.signed` · `release.blocked` · `timer.due` · `timer.breached` · `pack.published` · `pack.superseded` · `screening.hit` · `boundary.violation` · `killswitch.pulled`.

Every event carries the tenant, the actor, the object hash and a UTC timestamp. Events are the audit trail; the console is a view of them, not a source of truth.

---

## 6. Six sequences

### 6.1 Normal lot — evidence sufficient

```
P1  sampler draws + seals, record signed            → custody ref
P2  lab report arrives → hash → WORM → derivative → diff OK → extraction
P2  certificate arrives → hash → WORM → issuer + accreditation matched
P3  rule resolver: one pack, effective, signed       → pack hash pinned
P3  evaluator: coverage, admissibility, scope, compare, conflict → PASS
P3  verdict row appended (never updated)
P4  bundle built → manifest → signature → RFC 3161 → stored
P4  verify page rendered → token printed on documents
P6  release: R1 money-out (2 signers), R2 documents (2 signers)
```

### 6.2 HOLD path — the one that must be boring

```
evaluator returns HOLD with reason code + class
   ├─ STATUTORY  → citation displayed; the exporter can read the exact rule that failed
   └─ POLICY     → author + published basis displayed; "this is our policy, not a statute"
ops console opens a HOLD case with an owner and a clock
resolution options, in order of preference:
   1. new admissible evidence (fresh accredited re-test on a newly sealed sample)
   2. new rule pack (if the pack, not the product, was wrong) → new verdict record
   3. withdraw the lot
forbidden: editing values, promoting scope, re-using an old seal, overriding a borderline result
```

### 6.3 Importer replay, offline

```
importer opens the PDF, reads hash + key fingerprint
importer runs the published verifier with no network
  → manifest digest matches
  → signature verifies against the published key
  → RFC 3161 token verifies against the timestamp authority
  → rule pack hash matches the pack embedded in the bundle
  → optional: re-evaluate → identical outcome, identical reason codes
importer sees the disclosure string and the scope of the evidence (SAMPLE vs LOT)
```

If any step fails, the bundle says *why* in one line. A bundle that fails ambiguously is worse than no bundle.

### 6.4 Rule pack publication

```
draft → technical review → regulatory review (citation per rule) →
Node 0 signature (hardware key) → content hash → effective-from date set →
published + listed on the methodology page → evaluator may now select it
prior pack: retained, still selectable for lots evaluated inside its window
```

### 6.5 Screening hit

```
Zone L: registry / VAT / EORI / sanctions check
  clean      → signed note → token issued → deal may proceed
  hit        → HOLD before any token exists; Node 0 + Deputy review; AEGIS may never clear it
  inconclusive → no token; the counterparty cannot enter Zone C by any path
```

### 6.6 Kill switch

```
any squad member pulls → releases frozen, bundles keep verifying, intake keeps locking evidence
root cause written within the incident record
clear requires Node 0 + Deputy, both hardware keys, after sign-off
post-incident: verdicts issued during the window are listed and re-examined, never edited
```

---

## 7. Trust chain and threat model

| Attack or failure | What it breaks | Control | Residual risk |
|---|---|---|---|
| Recycled certificate from another lot | Lot binding | Hash-keyed uniqueness, lot reference in evidence, seal id in manifest | A genuinely identical report re-issued by a colluding lab — mitigated by issuer allow-list and lab rotation |
| Operator edits a value to clear a limit | Verdict integrity | Append-only table, no update grant, WORM raw, extraction diff test | Database superuser — mitigated by separate accounts and access logging |
| Redaction leaks a name into Zone C | Partition | Allow-list redaction, CI canary, export allow-list, incident quarantine | A new field added without classification — mitigated by schema-level classification requirement |
| Our signing key is compromised | All bundles | Hardware key, published revocation note, timestamp independence | Bundles already issued — revocation list must be public and permanent |
| We sign a pack under commercial pressure | Neutrality | Two-review ceremony, public methodology history, hashes on the page | Reputational, not technical — hence published history |
| Sampler is not independent | Evidence admissibility | Allow-list, attestation, rotation, audit | Collusion — mitigated by rotation and published selection policy |
| Document is a forgery that looks valid | Evidence quality | Issuer verification channel, accreditation scope check, cross-artefact consistency | A forgery inside the issuer's own systems is out of reach and must be said |
| Bundle is altered in transit | Proof | Manifest + signature + timestamp | None for alteration; substitution is detectable, not preventable |
| Evaluator behaves differently after an upgrade | Replay | Evaluator version recorded, archived evaluator per version, golden tests | Bug in both versions — mitigated by golden vectors |
| Clock skew changes the effective rule | Decision | Evaluation date passed in explicitly, never read from the clock | Date chosen by the caller — recorded and visible in the verdict |

**What the architecture can never prove:** that the physical material in the container is the material in the sealed sample. That is a sampling-and-custody property, not a software property. The system's honest position is: *the evidence supports the claim, given the custody chain as recorded.*

---

## 8. Failure matrix — fail closed, always

| Condition | Outcome | Why not the alternative |
|---|---|---|
| Rule pack missing, unsigned, or ambiguous | `BLOCKED` | A guess here is a fabricated legal basis |
| Evidence hash absent | `BLOCKED` | Nothing downstream can be re-derived |
| Issuer not allow-listed | `HOLD` | Onboarding the issuer is a human decision |
| Accreditation expired | `HOLD` | The report's status is the lab's, not ours |
| Two artefacts disagree | `HOLD` | Choosing the convenient one is how verdicts become opinions |
| Scope insufficient (`SAMPLE` for a `LOT` claim) | `HOLD`, reason `POLICY` | The most common real failure; must be named as policy |
| Extraction diff fails | `BLOCKED`, P0 | A redaction that changed a number is falsification |
| Timestamp authority unreachable | Bundle built, marked *unanchored*, not published | A bundle without an anchor is weaker, and says so |
| Verify page unreachable | Bundle still valid; PDF states offline steps | The artefact must not depend on the host |
| Kill switch pulled | Releases frozen; verification continues | Stopping verification would destroy trust in everything already issued |
| Counterparty screening inconclusive | No token; no path into C | Convenience is not a control |

---

## 9. Deployment, keys, and recovery

| Concern | Position |
|---|---|
| **Environments** | Dev (synthetic lots only), staging (replay fixtures, archived packs), production. Staging never touches real counterparty identity |
| **Signing** | Document signing and pack signing are separate keys, both hardware-backed, both under Node 0. Verification keys are public and rotate with an overlap window |
| **Clock** | Evaluation timestamp supplied by the caller and recorded; NTP discipline is operational, not semantic |
| **Backups** | WORM raw is the backup of record; derivative and verdict tables are rebuildable from raw plus extraction records. A restore test is a gate, not a chore |
| **Disaster** | Single-region loss must still allow offline verification of issued bundles — that is why bundles are self-contained and keys are published |
| **Deploy safety** | No deployments during exam weeks; every deploy runs the golden + canary suite; a schema change without `tenant_id` fails CI |
| **Observability** | Every verdict is traceable to `(pack hash, evidence hashes, evaluator version, actor, timestamp)`. An alert that cannot name those five is noise |
| **Rate and cost** | Verification is static and cheap by design; the expensive operation is intake, and it is throttled per tenant |

`PROPOSAL` engineering targets, not contractual: verify page renders without JavaScript; bundle verification completes offline in well under a minute on a laptop; one intake parse returns a diff result before a human sees the document. Compliance thresholds and fees live only in rule packs.

---

## 10. Built, specified, unbuilt

Honest table. An architecture that overstates its own state is the defect the whole discipline exists to prevent.

| Layer | State | What exists | What is missing |
|---|---|---|---|
| P1 custody | **Specified** | Lot register concept, sampling plan shape, seal record fields, sampler allow-list rule | No register, no sealed lot, no named sampler |
| P2 evidence | **Specified** | Intake sequence, hash/WORM/derivative design, diff test definition, extraction method requirement | No working gate, no real report through it |
| P3 decision | **Partly built** | Five-object schema drafted, verdict table shape, reason-code classes, rule-pack lifecycle designed | Rule packs unsigned, evaluator not implemented, no golden vectors |
| P4 proof | **Specified** | Bundle component list, three verification levels, claim fragility ("without our servers") | No bundle produced, no published key, no offline verifier |
| P5 trust | **Partly built** | Zone table, boundary rules, token scheme, `tenant_id` requirement, ledger chain design | No enforced lint, no separate entity yet, `invictus-contracts` v1 not scaffolded |
| P6 authority | **Ratified in principle** | Roles, dual release, kill switch, AI boundary, related-party gate | Deputy not formally named in the register, no hardware keys issued |
| Physical path | **In hand (non-software)** | IEC, AD code, RCMC, GST LUT, FSSAI, Spices Board CRES, processor and lab relationships | First sealed lot; first shipped container with a bundle |

**The shortest path to a working stack, in order:** (1) `invictus-contracts` v1 with the five objects and golden vectors; (2) intake gate with the diff test on one real report; (3) one rule pack signed; (4) one bundle published and verified offline by a stranger; (5) one sealed lot. Anything built out of that order is decoration.

---

## 11. Boundaries that are not negotiable

Restated as software rules, because in software they can be enforced:

1. **One write path per object.** No admin edit endpoint exists for evidence, verdicts or packs.
2. **No mutable limits.** A limit in a constant, a prompt, a doc or a spreadsheet is a P0 defect.
3. **No clock, no locale, no network inside the evaluator.**
4. **No name beside a price, ever, in any query, view or export.**
5. **No verdict without a bundle.** A verdict that cannot leave the building is a draft.
6. **No bundle that requires us to verify.** If it does, P4 has failed.
7. **No scope promotion.** `SAMPLE` never becomes `LOT` by editing; only by new evidence.
8. **No `BLOCKED` override.** A new record, or nothing.
9. **No self-merge, no self-sign, no self-clear** — for AEGIS and for Node 0 in the two cases where separation applies.
10. **No deployment that weakens a gate to make a test pass.** The test is the specification.

**Declared P0 architecture defects, to be called out in the room if they appear:** a second vertical needing engine code changes · a bundle that requires a server · a rule pack edited in place · a price observable in Zone L · a verdict that cannot be re-derived from its own recorded inputs.

---

## 12. What changes when we add a vertical

The whole point of five objects is that this table has one column of real work:

| Adds | Turmeric → chilli | Turmeric → sesame | Turmeric → a non-food vertical |
|---|---|---|---|
| Claim vocabulary | New aflatoxin and colour claims | New pesticide set | New claim family |
| Rule packs | New limits, new regime mapping | New limits | New limits and possibly a new regime authority |
| Issuer allow-list | New labs, new accreditation scopes | Same | New issuers entirely |
| Sampling plan | New increment and mass rules | New | New |
| Engine code | **None** | **None** | **None** |
| Verdict table | **Unchanged** | **Unchanged** | **Unchanged** |
| Bundle format | **Unchanged** | **Unchanged** | **Unchanged** |

If a vertical requires a change in the last three rows, the abstraction was wrong and the fix is in the model, not in the vertical.

---

## 13. Non-goals, named with reasons

| Not built | Reason |
|---|---|
| Certification or accreditation body | Requires state mandate; we adjudicate evidence, we do not certify product |
| Laboratory or sampling company | Conflicts with independent sampling; we allow-list, we do not own |
| Escrow, fund custody, title transfer | Licence-bearing activity; the dual-release ledger records authority, it does not hold value |
| Blockchain anchoring as a headline | Timestamp authority plus published key already gives the property, without the vocabulary |
| Buyer-level tonnage analytics | Requires a licensed dataset we do not have |
| Customs brokerage execution | CHA does it; we read the outputs |
| Generic document AI for third parties | Different product, different buyer, no verdict |
| Multi-tenant CaaS at launch | First tenant must be a design partner under the same gate |

---

## 14. The one open architecture question

Everything above is decided except one thing, and it is not technical:

**Does the sampler sit inside our bundle or beside it?** If the sampler is a contracted step, the bundle can assert independence from first-hand records. If the exporter appoints the sampler, the bundle can only assert that an independent party was named and that the seal matches — a weaker claim, honestly stated. The architecture supports both; the claim string on the verify page does not. This must be chosen before the first bundle is published, because changing it later changes what every issued bundle was claiming.

---

## 15. One-page summary

- Six planes: physical, evidence, decision, proof, trust, authority.
- Five objects: subject, claim, evidence, rule pack, verdict. Immutable except by append.
- One evaluator, pure and offline-runnable. One bundle format, verifiable without us. One verdict table, never updated.
- Four verdicts, fail closed: `PASS`, `HOLD`, `FAIL`, `BLOCKED`, with reason codes split into statutory and policy.
- Three verification levels, each honestly limited: browser, offline re-evaluation, full archive replay.
- Two signers for money and documents, one signer for rule packs, zero signatures for the AI.
- The physical chain is the only thing software cannot fake, and the architecture refuses to pretend otherwise.
- What must be built first: the schemas, the intake gate with its diff test, one signed pack, one bundle verified offline by a stranger, one sealed lot.
