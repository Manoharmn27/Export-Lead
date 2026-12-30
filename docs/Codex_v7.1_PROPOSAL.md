# INVICTUS-CORE MASTER CODEX v7.1 — PROPOSAL
**The Adjudication Layer for Global Trade**
**Status:** `PROPOSAL` — **unsigned, not effective, not binding.**
**Supersedes:** `Codex V7.0.md` (to be archived on ratification, not before).
**Does not supersede:** `INVICTUS_MASTER_CODEX_v6_2` until Node 0 names the binding text (§0.1).
**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets · **zero live data**.
**Prepared by:** AEGIS (AI Chief of Staff & Systems Architect) — drafts and audits. Holds no authority.
**For:** Manohar MN (ELITE-MANU), Founder & Node 0 Lead — the sole party who may ratify this.
**Companion required:** `governance/OD_REGISTER.md` (`OD-46`). This document cites decision ids; it is defective and must not be circulated without it.

---

## How to read this diff

Every change from v7.0 carries a marker and a citation to the authority it restores.

| Marker | Meaning |
|---|---|
| `[+ Cn]` | Added in v7.1 |
| `[~ Cn]` | Modified from v7.0 |
| `[− Cn]` | Removed from v7.0 |
| ↳ | The canonical clause or defect this change answers |

Section numbering is **identical to v7.0** so the two can be read side by side.

---

## 0. CHANGE REGISTER

| # | § | Change | Restores / answers | Severity |
|---|---|---|---|---|
| C-01 | 0.1 | Binding-text status made an explicit, unresolved Node 0 decision | `AEGIS.md` §1 (canonical = v6.2; all else archive) · Invariant 3 | **P0** |
| C-02 | 1 | Invariants expanded 5 → 8 | `AEGIS.md` §1.1, 1.6, 1.7, 1.8 | **P0** |
| C-03 | 1 | Zero-LLM retained as Invariant 8 | `Aegis_Boot_V2.md` §5.5 | P1 |
| C-04 | 2 | Zone L carve-out for published aggregate customs statistics restored verbatim | `AEGIS.md` §2 | **P0** |
| C-05 | 2 | Zone C carve-out for own-entity identity restored verbatim | `AEGIS.md` §2 | **P0** |
| C-06 | 3.2 | Verdict record gains `rule_pack_valid_to` and `evaluated_at_utc` | Invariant 5 · enables `EXPIRED` | P1 |
| C-07 | 3.3, 5 | "proving the bundle was not altered" downgraded to its actual scope; `DETERMINISTIC` removed from the §5 heading | overclaim · §3.3.4 limit note · verifier absent | P1 |
| C-08 | 3.3 | Verifier marked `PROPOSAL` — no verifier exists in any repo | v7.0 claimed a delivered artefact | P1 |
| C-09 | 4 | Deputy gap marked **blocking**; AEGIS zone corrected to Zone R (RO) | `Aegis_Boot_V2.md` §4, §6 | P1 |
| C-10 | 4 | Bhavana's price access conflict resolved as a `PROPOSAL` requiring Node 0 signature | v7.0 §4 vs Boot v2.0 §4 contradiction | **P0** |
| C-11 | 5 | Five-verdict enum `D-3` restored (v7.0 had three) | `Aegis_Boot_V2.md` §5.3 | **P0** |
| C-12 | 5 | Destination / regime dimension added to the decision plane | `AEGIS.md` §5 claim string · Boot v2.0 §8.3 | **P0** |
| C-13 | 5 | `CUSTOMER_SPEC` row added | `AEGIS.md` §4 (five rule types) | P1 |
| C-14 | 5 | `EXPIRED` rows added | `D-3` · Invariant 5 effective dates | P1 |
| C-15 | 5 | `CONFLICT_ESCALATE` rows added | `D-3` · Invariant 3 | P1 |
| C-16 | 6 | `BLOCKED` and `EXPIRED` states added to the lifecycle | Invariant 7 · `D-3` | **P0** |
| C-17 | 6 | `SETTLED` made conditional on `OD-01` closure | Deputy unnamed in both source docs | **P0** |
| C-18 | 6 | "no price leaks" moved from deal gate to incident trigger | category error in v7.0 §6.1 | P1 |
| C-19 | 7 | Live counterparty payload removed to Zone L; §7 de-identified | `AEGIS.md` §3 (no live Zone L payloads) | **P0** |
| C-20 | 7 | Commodity conflict declared an open decision blocking rule-pack signature | v7.0 §7 vs Boot v2.0 §2 | **P0** |
| C-21 | 8 | Banned list restored to the full set; `"deterministic adjudication"` removed as a suggested replacement | `AEGIS.md` §5 · `OD-38` | **P0** |
| C-22 | 8 | Liability rules extended: no exclusivity claims, no forecasts about third-party conduct | v7.0 §7 line 103 breached its own §8 | P1 |
| C-23 | 0 | `OD-46` companion requirement stated | `OD-46` | P1 |
| C-24 | 9 | Change control: who may ratify, how supersession works | Invariant 3 · no-self-merge | P1 |

---

## 0.1 BINDING-TEXT STATUS — `[+ C-01]` — **UNRESOLVED, BLOCKS RATIFICATION**

↳ **Restores:** `AEGIS.md` §1 — *"Canonical spec: `INVICTUS_MASTER_CODEX_v6_2` only. Every other specification is archive."* · **Invariant 3** — if two documents disagree that is a P0 defect, and the disagreement is logged, never resolved silently.

**Fact as audited on 2 Dec 2026:** `INVICTUS_MASTER_CODEX_v6_2` exists as a **reference, not as a file**, anywhere in the workspace. 81 citations across 11 documents defer to it. `Codex V7.0.md` sits at repository root, where a canonical specification would live.

**Consequence:** until Node 0 names the binding text, every audit is unauditable and this document is a draft among drafts.

**Node 0 must choose exactly one:**

| Option | Effect |
|---|---|
| **A.** Land v6.2 as a file | v7.1 becomes a proposal against a present authority. Cleanest. |
| **B.** Ratify v7.1 as canonical | v6.2 is archived as narrative; 81 citations must be re-pointed. |
| **C.** Neither | Status quo continues; no merge may be approved on a specification conflict. |

`ASSUMPTION` — Option A is the cheaper route and is what this document presumes.

---

## 1. SYSTEM INVARIANTS `[~ C-02]` `[+ C-03]`

↳ **Restores:** `AEGIS.md` §1 in full (eight invariants). v7.0 held five and had dropped Invariants 1, 6, 7 and 8 — including `BLOCKED is terminal`, without which the outcome enum has no meaning.

1. **Governing law.** *AI assists, deterministic code verifies, evidence proves, humans release.* `[+ C-02]`
2. **Fail closed.** Missing, unverified, expired, conflicting, unsigned or ambiguous input resolves to `HOLD` or `BLOCKED`. Never `PASS`.
3. **One verdict per condition.** If two services, documents or schemas produce different outcomes for the same condition, that is a **P0 defect — halt the merge.**
4. **Partition integrity.** Counterparty identity never enters Zone C. Price, margin or freight rate never enters Zone L. A leak is a quarantine **and** a security incident.
5. **Single source of limits.** Every threshold, fee, percentage and borderline floor lives in a signed, effective-dated rule pack. Never in prose, prompts, documents or constants.
6. **No bypass.** T0 proprietary trades and `TN-*` CaaS tenants execute the same Intake Gate, engine, rule packs and verdict table. `[+ C-02]`
7. **`BLOCKED` is terminal.** No exit, no override, no re-sign. A new sample or new rule version creates a new append-only record; prior verdicts are never mutated. `[+ C-02]`
8. **Borderline results are never human-overridden.** Only a fresh accredited re-test on a newly sealed sample clears a `HOLD`. `[+ C-02]`
9. **Zero LLM authority.** LLMs hold zero authority over MRL verdicts, unit conversions, rule arithmetic, sanctions clearance or the assignment of any value in §5. `[+ C-03]`

---

## 2. ZERO-TRUST TOPOLOGY & REPOSITORIES `[~ C-04]` `[~ C-05]`

↳ **Restores:** `AEGIS.md` §2 — the two carve-outs v7.0 deleted. Both deletions silently outlawed nodes already assigned:

- Without the Zone L carve-out, **Node 3 is non-compliant by charter**: its entire dataset is published aggregate customs statistics.
- Without the Zone C carve-out, **Node 6 cannot hold an MT700**: the message carries our own legal name, our bank and our AD Code.

| Zone | Repo | Authorized access | Permitted | Strictly forbidden |
|---|---|---|---|---|
| **R** Root Control | `invictus-node0` | Elite_Manu + Deputy | Identity vault (`SUP-`/`BUY-`/`CHA-` tokens), signed rule packs, kill switch, hardware release policy, WORM raw custody | Unredacted cross-zone export |
| **L** Discovery & KYB | `invictus-left` | Bhavana, Thanushree, Pareekshith | Real legal names, UBOs, tax/customs IDs, registry scrapes, DOM/WARC snapshots, SHA-256 snapshots, sanctions screening, `CounterpartyAssertion` | Any price, quote, margin, L/C amount, currency digit — **except published aggregate customs statistics (HMRC/Eurostat), which are permitted** `[~ C-04]` |
| **C** Compliance & Deal Graph | `invictus-right` | Trisha, Rakshith, Sayed | Tokens only (`BUY-XXX`), prices, redacted COA derivatives, verdicts, deal state, AD Code, LEO, UTC timers | Counterparty names, UBOs, emails, phone, tax/customs IDs — **own-entity identity (Invictus, its CHA, its bank) is permitted** `[~ C-05]` |
| **Shared Core** | `invictus-contracts` | Read-only for all | Pydantic v2 schemas (`tenant_id` enforced), rules engine, allow-list redaction, CI golden + canary suite | Secrets, keys, live deal data |

`[− C-04/C-05]` The words **"ZERO"** as absolutes, unqualified, are removed from both rows. An absolute rule with no named exception is how a node becomes illegal overnight.

---

## 3. THE CRYPTOGRAPHIC MOAT

### 3.1 Pillar 1 — Binding sample to report *(unchanged)*

1. Immutable sample ID: UUIDv4 minted at the sampling event.
2. Custody chain: every transfer (sampler → courier → lab) logged as a JSON event (`from`, `to`, `timestamp_utc`, `photo_hash`) and hash-chained.
3. Golden thread: the report manifest embeds `sample_id`, physical `seal_id` and `custody_chain_root_hash`. The report is invalid without the matching chain.

### 3.2 Pillar 2 — Exact law evaluation `[~ C-06]`

↳ **Restores:** Invariant 5 (effective-dated limits) and creates the state `EXPIRED` needs.

1. Versioned rule packs: immutable YAML, `valid_from` / `valid_to`.
2. The "as-of" evaluator accepts `evaluation_date` and selects the pack where `valid_from <= evaluation_date <= valid_to`.
3. The verdict record **must** carry all five fields — v7.0 carried three:

```
outcome              # one of the five in §5
rule_pack_id
rule_pack_hash
effective_date
rule_pack_valid_to   # [+] C-06 — without this a bundle cannot detect lapse
evaluated_at_utc     # [+] C-06 — the timestamp the claim string asserts
destination_regime   # [+] C-12 — the claim string asserts this, so the record must hold it
```

### 3.3 Pillar 3 — Offline-verifiable bundle `[~ C-07]` `[~ C-08]`

1. Canonical bundle: ZIP containing `verdict.json`, `manifest.json` (hashes of all files), original lab PDF, custody chain JSON.
2. Ed25519 signature over the manifest; public key published.
3. RFC 3161 timestamp from an independent third party over the manifest hash.
4. Verification: an open verifier re-calculates hashes, checks signatures and re-runs the evaluation.

`[~ C-07]` **Scope correction.** v7.0 §3.3.4 said the verifier proves *"the bundle was not altered."* It does not, and saying so reintroduces a banned claim in different words.

> The verifier proves the hashed bytes are **unaltered since sealing at `<UTC timestamp>`**, and that the verdict follows from the stated rule pack for the stated destination. It does **not** prove the laboratory told the truth, that the sample was representative of the lot, or that any border authority will act in any particular way.

`[+ C-08]` **Status of the verifier:** `PROPOSAL`. No verifier exists in `invictus-contracts` or any zone repository as at 2 Dec 2026. v7.0 described it in the present tense. Until one is published and tested against a sealed bundle, the phrase "a third party can verify offline" is a design intent, not a capability.

---

## 4. SQUAD ROSTER & RACI `[~ C-09]` `[~ C-10]`

| Member | Node / Zone | Mandate |
|---|---|---|
| **Manohar (Elite_Manu)** | Node 0 · Zone R | Architect; identity vault; rule-pack signing; kill-switch release; dual-human release |
| **AEGIS** | **Zone R (RO)** `[~ C-09]` | Drafts, audits, writes tests, refuses non-compliant instructions. **No authority** |
| **Bhavana S Yadgir** | Zone L `[~ C-10]` | Buyer discovery; outreach; CHA freight quotes **as tokens only** — see §4.1 |
| **Thanushree M N** | Node 3 · Zone L | Directory & RASFF extractor; SHA-256 DOM snapshots; prompt-injection sanitisation |
| **Pareekshith** | Nodes 1 & 4 · Zone L | Ingest vault; price-leak quarantine; counterparty memory; sanctions screening |
| **Trisha JM** | Node 2 · Zone C | Governance gate; Ed25519 ledger; RFC 3161 anchoring; uniqueness indices; CI gate |
| **Rakshith Sindhe E** | Node 5 · Zone C | WORM intake; dual-parser (Docling + pdfplumber); graded lab authenticity; MRL engine |
| **Sayed Abdul Rahman** | Node 6 · Zone C | UTC timers; MT700/707 parser; ICEGATE AD Code / LEO; `/verify/` page |
| **Named Deputy** | Zone R | **`OD-01` OPEN — BLOCKING.** No dual-human release exists until this is signed `[~ C-09]` |

`[~ C-09]` AEGIS's zone is corrected to **Zone R (RO)** per `Aegis_Boot_V2.md` §4. v7.0 said "Orchestration (RO)", which names no zone and therefore no partition to be audited against.

### 4.1 Bhavana's price access — `[~ C-10]` — **CONTRADICTION LOGGED, DECISION REQUIRED**

Two documents dated the same day assign opposite permissions:

| Source | Assignment |
|---|---|
| `Codex V7.0.md` §4 | *"Ops (Zone L + **C Quotes**)"* — buyer discovery, outreach, CHA freight quotes via `BUY-XXX` |
| `Aegis_Boot_V2.md` §4 | *"Zone L … Names/ports only, **no prices**"* |

Both cannot be true, and the roster is what people build against. This is the same question that produced Node 3's unit-price filter.

**`PROPOSAL` — default to the stricter reading:** Bhavana operates in **Zone L only**. She collects CHA quotes and writes them as opaque tokens (`QUOTE-XXX`) with no currency digits; the token resolves to a value in Zone C, where the price is held. She never sees a price. Rationale: fail-closed, least privilege, and it keeps the one person with the widest supplier contact list outside the price partition.

**Node 0 must sign or reverse this.** Until signed, v7.1 is not implementable at the roster.

---

## 5. DECISION PLANE & VERDICT TABLE `[~ C-07]` `[~ C-11]` `[+ C-12]` `[+ C-13]` `[+ C-14]` `[+ C-15]`

↳ **Restores:** `Aegis_Boot_V2.md` §5.3 `D-3` — `PASS`, `HOLD`, `BLOCKED`, `CONFLICT_ESCALATE`, `EXPIRED`. v7.0 defined three and had lost two. A specification with a smaller outcome space than the engine is an Invariant 3 defect.

`[~ C-07]` **Heading narrowed.** v7.0 titled this section *"DETERMINISTIC DECISION PLANE"*. The verdict path is deterministic once a signed rule pack and hash are present, and it is **not** deterministic before that, because §3.3 has no published verifier and §5 row 9 refuses to evaluate an unsigned pack. A heading that asserts the property unconditionally is the same overclaim as §3.3.4.

**Enum `D-3` (five values, exhaustive, no extensions without a signed amendment):**

`PASS` · `HOLD` · `BLOCKED` · `CONFLICT_ESCALATE` · `EXPIRED`

**Engine rules:** pure Python; `Decimal` only; ND-first; `<LOQ` is `LT`, never `ND`; one comparator per rule type; no LLM in the path.

| # | Evaluated condition | Outcome | Notes |
|---|---|---|---|
| 1 | `ND` / absent on a required analyte | `PASS` (analyte) | |
| 2 | `PRESENT` on a zero-tolerance analyte (Sudan dyes, *Salmonella`) | `BLOCKED` | Terminal |
| 3 | Numeric result exceeds the limit after the uncertainty rule | `BLOCKED` | Terminal |
| 4 | Numeric result between borderline floor and limit | `HOLD` | Fresh accredited re-test on a newly sealed sample |
| 5 | `LT` reading where `LOQ > limit` | `HOLD` | Requires a method with `LOQ <= limit` |
| 6 | Dual-parser numeric mismatch | `HOLD` | Human verification against WORM original |
| 7 | Lab authenticity Method D (unverified) | `HOLD` | Upgrade required |
| 8 | Sanctions screening confirmed hit | `BLOCKED` | Terminal |
| 9 | Unsigned rule pack, or `rule_pack_hash` mismatch | `HOLD` | Engine refuses to evaluate |
| 10 | **No rule pack effective for `destination_regime` on `evaluation_date`** | **`EXPIRED`** `[+ C-14]` | |
| 11 | **`evaluation_date` after `rule_pack_valid_to`** | **`EXPIRED`** `[+ C-14]` | |
| 12 | **Two rule packs simultaneously effective for one (`analyte`, `destination_regime`)** | **`CONFLICT_ESCALATE`** `[+ C-15]` | Invariant 3; halt, do not pick |
| 13 | **Cross-parser `destination_regime` mismatch (e.g. NI vs GB)** | **`CONFLICT_ESCALATE`** `[+ C-15]` | |
| 14 | **`CUSTOMER_SPEC` stricter than law, and exceeded** | **`BLOCKED`** (claim-level) `[+ C-13]` | Blocks the claim made, not a statutory breach; reason code `CUSTOMER_SPEC` |

`[+ C-12]` **Destination is a dimension of the decision plane.** The claim string in §8.2 asserts *"for destination `<regime>`"*. v7.0's decision plane had no regime column at all, while `Aegis_Boot_V2.md` §8.3 requires verification of Node 5's destination mapping. Rows 10–13 exist because of that gap. Without them the engine cannot produce the sentence the company publishes.

`[+ C-13]` `CUSTOMER_SPEC` is one of the five rule types in `AEGIS.md` §4 and the only one that makes a commercial promise reproducible rather than aspirational. It was absent from v7.0.

**`HOLD` is not a soft pass.** `HOLD` blocks dispatch. It is cleared only by a fresh accredited re-test on a newly sealed sample, never by a human override (Invariant 8).

---

## 6. DEAL LIFECYCLE `[~ C-16]` `[~ C-17]` `[~ C-18]`

**States:** `DISCOVERED` · `SCREENED` · `EVIDENCE_LOCKED` · `VERIFIED` · `SETTLEMENT_READY` · `SETTLED` · `BLOCKED` (terminal) `[+ C-16]` · `EXPIRED` `[+ C-16]`

| Transition | Gate |
|---|---|
| `DISCOVERED → SCREENED` | Valid KYB assertion + zero sanctions hits `[~ C-18]` |
| `SCREENED → EVIDENCE_LOCKED` | Raw lab PDF hashed and WORM-locked + Method A/B/C verified + seal not previously used |
| `EVIDENCE_LOCKED → VERIFIED` | Dual parsers agree + every analyte below the borderline floor → `PASS` |
| `VERIFIED → SETTLEMENT_READY` | AD Code active, MT700 parsed, UTC timers armed, rule pack effective at dispatch |
| `SETTLEMENT_READY → SETTLED` | Valid Ed25519 signatures from Manohar **and the named Deputy** — **blocked while `OD-01` is open** `[~ C-17]` |
| `ANY_ACTIVE → REEVALUATION_REQUIRED` | Node 0 publishes a new rule pack |
| `ANY_ACTIVE → EXPIRED` | The governing rule pack lapses before settlement `[+ C-16]` |
| `ANY_ACTIVE → BLOCKED` | Any terminal `BLOCKED` verdict in §5 `[+ C-16]` |

`[~ C-17]` **The terminal edge was unreachable.** v7.0 required a Deputy signature while `OD-01` is open in both source documents. As written, the first successful pilot could not be marked `SETTLED`. The transition is now explicitly conditional, so the blocker is visible in the state machine rather than discovered at close.

`[+ C-16]` v7.0's lifecycle had no `BLOCKED` state, although §5 and Invariant 7 both make `BLOCKED` terminal. A lot that blocks had nowhere to go.

`[~ C-18]` **"No price leaks" is removed as a deal gate.** A price leak is a defect in our middleware, not a property of the counterparty. As a gate, our own bug blocks a buyer's progression; the correct response is a **security incident and a quarantine**, which is what now happens. Deal-state transitions describe the counterparty; incidents describe us.

---

## 7. PILOT & EXECUTION STATUS `[− C-19]` `[+ C-20]`

`[− C-19]` **REMOVED — live counterparty payload.**

↳ **Restores:** `AEGIS.md` §3 — *"no live Zone R, L or C payloads — no real counterparty names, UBOs, bank details, tax IDs, COAs or prices."*

v7.0 §7 carried a real trading name, its jurisdiction, the fact that physical samples had shipped, the order quantity and the product mix — inside a document whose line 3 prints `CLOUD-SAFE · … zero live data`. **A master codex is the most-copied artefact in the system and is pasted into third-party models.** All live status is moved to Zone L: `invictus-left` → pilot status record, access-restricted to Bhavana, Thanushree, Pareekshith and Node 0.

This document carries, at most, a pointer and an unresolved decision. It never carries a name.

`[+ C-20]` **OPEN DECISION — blocks rule-pack signature.**

| Source | Statement |
|---|---|
| `Aegis_Boot_V2.md` §2 | Commodity: **turmeric (HS 0910 30 00) only** |
| `Codex V7.0.md` §7 | **8 metric tons, mixed spices** |
| Earlier execution set | **1–5 metric tons** |

Three values for the same pilot. The commodity decides the rule pack, the analyte list, the MRL set and the border regime. Until Node 0 states which, no rule pack can be signed and no verdict is meaningful — a verdict evaluated against the wrong analyte list is worse than no verdict.

**Also unresolved in the same section, and not to be restated as fact:** whether the counterparty has cleared customs, and whether any downstream supplier will adopt the `/verify/` standard. Both are forecasts about third parties, and §8 forbids publishing forecasts.

---

## 8. EXTERNAL COMMUNICATION RULES `[~ C-21]` `[~ C-22]`

### 8.1 The Grep Check `[~ C-21]`

↳ **Restores:** `AEGIS.md` §5 and `OD-38`. v7.0's list held nine terms of twenty-two. A **weaker** grep check is worse than none, because it certifies non-compliant copy as clean.

**Forbidden in code, UI, certificates, outreach and any document leaving the ecosystem:**

> safe · certified · certified compliant · approved · guaranteed · zero-ETO · tamper-proof · escrow · 100% · bank-grade · Trojan Horse · Whale · first · only · unique · nobody · white space · without trusting us · deterministic *(external, until bundle replay is byte-for-byte)* · end-to-end · blockchain · Zero-Rejection

`[− C-21]` **Removed suggestion:** v7.0 §8 offered *"deterministic adjudication"* as the replacement for *"AI-powered compliance"*. That substitutes one banned term for another. Because a reader cannot see which use of *adjudication* is meant, the replacement is the claim string in §8.2, which asserts what happened and nothing more.

### 8.2 Claim string *(unchanged in wording)*

The canonical §5 heading for this string contains a term that §8.1 bans in external copy. This document uses the short name for that reason; the string itself is unchanged, and it is the wording to use for anything leaving the ecosystem.

> "Submitted evidence is consistent with rule set `<hash>` effective `<date>` for destination `<regime>` as evaluated on `<UTC_timestamp>`, for the analytes tested."

### 8.3 Liability rules `[~ C-22]`

- Never state or imply that a border officer will skip, reduce or avoid an inspection.
- Never promise a `Zero-Rejection` outcome, or any rejection rate.
- Never claim exclusivity, primacy or that no comparable service exists.
- Never state a forecast about a third party's future conduct as fact — *"will adopt"*, *"will move"*, *"will require"* are all forbidden.
- Never describe the bundle as unalterable or the sample as representative of the lot.
- Pricing never appears in prose; it lives in signed rate cards.
- State strictly: *"We adjudicate evidence sufficiency against the rule pack prior to dispatch."*

---

## 9. CHANGE CONTROL `[+ C-24]`

1. **Ratification.** Only Node 0 may ratify this or any codex. AEGIS drafts; AEGIS never signs, and never merges its own PR.
2. **Supersession.** A version becomes binding only when Node 0 states so in writing and the prior version is moved to `archive/`. A file placed at repository root is **not** ratification — that is how v7.0 arrived at root while v6.2 was still named canonical.
3. **Contradiction log.** Where two live documents disagree, log the contradiction with both citations. Do not silently pick one (Invariant 3).
4. **Numbering.** One binding codex version at a time. Proposals live in `docs/` with `_PROPOSAL` in the filename.
5. **Companion.** Any circulating copy citing decision ids carries `governance/OD_REGISTER.md` (`OD-46`).

---

## 10. RATIFICATION BLOCK — what is waiting on Node 0

| # | Decision | Blocks |
|---|---|---|
| **D-0** | Name the binding text: land v6.2, or ratify v7.1 (§0.1) | Everything. No merge may be approved on a spec conflict |
| **D-1** | Commodity and quantity of the pilot: turmeric only, or mixed spice, and what tonnage (§7) | Rule pack signing; analyte list; MRL set |
| **D-2** | Bhavana's price access: Zone L restricted, or C-quote access (§4.1) | Roster; Node 3 price-filter design |
| **D-3** | Whether the Zone L carve-out for published aggregate customs statistics stands (§2) | Node 3's lawfulness; its entire dataset |
| **D-4** | Deputy nomination — `OD-01` (§4) | `SETTLED` is unreachable; dual-human release does not exist |
| **D-5** | Whether v7.1 becomes canonical or is returned for amendment | All 24 changes above |

**Signed:** ______________________  **Manohar MN, Node 0**  **Date:** ____________

*— End of Codex v7.1 PROPOSAL. Prepared by AEGIS. Not signed, not effective. AEGIS holds no authority to sign this document, to issue or alter any verdict, to clear a `HOLD`, or to merge it.*
