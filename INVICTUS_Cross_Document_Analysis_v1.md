# Invictus-Core — Cross-Document Analysis

**Scope:** all five supplied documents (INVICTUS_MASTER_CODEX_v5_1.md, Invictus_Core_v5_1_Sovereign_Field_Manual.pdf, Invictus_Core_v5_2_Squad_and_Export_Architecture_Map.pdf, Invictus_Complete_Package_v5_2.docx, INVICTUS_MASTER_CODEX_v6_2.pdf / Invictus_CoFounder_Field_Manual_v6_2.pdf)
**Date:** 29 November 2026
**Verdict up front:** the *architecture* is improving fast — v6.2 fixes two of the most serious defects in v5.1. The *document set* is now the biggest risk in the project: it contains 14 material contradictions, two files that each claim to be "CANONICAL", and cross-references to sections and decision IDs that do not exist. A squad following these files will build three different systems depending on which file they open.

---

## 1. Bottom line

1. **The trajectory is good.** v6.2 correctly removed every hardcoded numeric limit, replaced the raw-COA-in-Zone-C design with a Zone R Intake Gate plus tokenised derivative, added multi-tenancy, added a single Verdict Table, and replaced "23+" with "count live tests". Those were the exact P0 defects flagged against v5.1. Credit where due.
2. **You now have two canonical specifications.** `Invictus_Complete_Package_v5_2.docx` Part 2 is titled "MASTER CODEX v5.2 (CANONICAL OPERATIONAL & TECHNICAL SPEC)" while `INVICTUS_MASTER_CODEX_v6_2.pdf` is titled "UNIFIED CANONICAL SPECIFICATION". Ten people will resolve that ambiguity ten different ways.
3. **The version history is non-monotonic.** The v5.1 Field Manual states it "corrects the previous v6 draft". v6.2 then reappears as the newest file. Nobody reading the corpus in date order can tell which direction is newer.
4. **Decision IDs are inconsistent — the single most dangerous item.** "OD" means 3 gates in v5.1, 10 in v6.2, and "18 boss-level rules" in the Co-Founder manual, which also instructs Manohar to ratify **OD-12, OD-13, OD-14 and OD-17**, none of which exist anywhere. OD-01 is defined two different ways in two different files.
5. **A simplified verdict formula is circulating as canon.** The v5.2 docx publishes a five-line verdict rule that omits the missing-analyte, Method-D, expired-accreditation, LT-with-LOQ>limit and rule-hash-mismatch traps — precisely the cases the v6.2 Verdict Table exists to catch. Implementing that formula would produce silent PASSes: the exact failure mode the architecture was built to prevent, sitting inside the specification.
6. **The 30-day clock is not gated by software.** The critical path is IEC, AD Code, GST LUT, Spices Board RCMC, FSSAI, lab turnaround (5–7 working days) and buyer decision time — none of which five engineers control.

---

## 2. Document inventory and lineage

| # | File | Claims to be | Role in practice | Status |
|---|---|---|---|---|
| 1 | `INVICTUS_MASTER_CODEX_v5_1.md` | Master spec, 7 planes, 7-member squad | The intellectual foundation. Best-written document in the set. | **Superseded** — but §1 (operator/cognitive OS) is still unique to it |
| 2 | `Invictus_Core_v5_1_Sovereign_Field_Manual.pdf` | "Aligned 100% to v5.1", "corrects previous v6 draft" | Squad-facing translation of ODs + tool audit + $0 AI stack | **Partially superseded**; tool audit remains the best content in the corpus |
| 3 | `Invictus_Core_v5_2_Squad_and_Export_Architecture_Map.pdf` | v5.2, 8-member squad | Export-process → node mapping; the 5 "Fixes" | **Superseded** by v6.2 except the process map, which v6.2 never replaced |
| 4 | `Invictus_Complete_Package_v5_2.docx` | "Codex v5.2 (CANONICAL)" | Bhavana onboarding + a short manifesto | **Retire the Part 2 spec.** Keep Part 1 as training material after correcting it |
| 5 | `INVICTUS_MASTER_CODEX_v6_2.pdf` | "Unified canonical specification (v6.0+v5.2+v6.2 reconciled)" | The real current spec | **Canonical — declare it so, in writing, today** |
| 6 | `Invictus_CoFounder_Field_Manual_v6_2.pdf` | Aligned to v6.2 | GTM audit, tool grading, 30-day matrix, decision sheet | **Useful, but contains the OD-12/13/14/17 error and the "Section 12" error** |

**Lineage problem in one line:** `v5.1 → (a "v6 draft" now lost) → v5.1 manual correcting it → v5.2 → v6.0 → v6.2`. One permanent, monotonically increasing version series is required; the current series is unreconstructible without this conversation.

---

## 3. Contradiction register

### C1 — Two "canonical" specs (CRITICAL)
- **A:** `Complete_Package_v5_2.docx` Part 2 heading — "MASTER CODEX v5.2 (CANONICAL…)".
- **B:** `MASTER_CODEX_v6_2.pdf` §0 — "UNIFIED CANONICAL SPECIFICATION".
- **Damage:** every PR, every schema decision, every "the codex says" argument forks.
- **Fix:** a one-line status banner on files 1–4: *"SUPERSEDED by INVICTUS_MASTER_CODEX_v6_2 — reference only, do not implement."* Physically move them to `archive/`.

### C2 — OD-01 means two different things (CRITICAL)
- **A** (v5.1 Sovereign Manual, v6.2 Co-Founder Manual): OD-01 = Named Deputy + hardware release keys + kill switch.
- **B** (Complete_Package_v5_2.docx §3): OD-01 = "Hosting & Air-Gap Enforcement".
- **Damage:** the Co-Founder manual says "copy these three ratified resolutions straight into Codex v6.2 Section 12". Following it would overwrite a governance gate with a different governance gate.
- **Fix:** OD IDs are immutable once issued. New meaning ⇒ new ID.

### C3 — Unfreezing a HOLD: "never overridden" vs "Manohar may clear" (CRITICAL)
- **A** (v6.2 Codex §6.3, OD-03; v5.1 manual): borderline MRL HOLD is *never* human-overridden; only a fresh accredited re-test on a newly sealed sample clears it.
- **B** (v5.2 docx §3, OD-03 row): "Only Manohar (with second-reviewer sign-off & WORM re-test evidence) may clear HOLD or CONFLICT_ESCALATE."
- **Damage:** B reads as a human override of a lab result — the exact behaviour the product claim rests on not having. B is also the version handed to Bhavana.
- **Fix:** delete B. Codify A in `verdict.py` with the exit reason as an enum, and assert in CI that no path exists from `BLOCKED` to any other state.

### C4 — Verdict algorithm: two different formulas (CRITICAL, technical)
- **A** (v6.2 Codex §6.3): a 15-row Verdict Table — missing analyte → HOLD, LT with LOQ > limit → HOLD, Method D → HOLD, accrual expiry → HOLD, parser mismatch → HOLD, unsigned rule pack → refuse to evaluate, canary hit → quarantine + HOLD.
- **B** (v5.2 docx §4, "Deterministic Verdict Precedence"): MISSING/unsigned/mismatch → HOLD; duplicate → CONFLICT_ESCALATE; PRESENT **or** `effective_value − uncertainty > max_limit` → BLOCKED; `effective_value ≥ borderline_floor` → HOLD; ND/ABSENT/within limits → PASS.
- **Damage:** B is lossy compression. No LOQ-sensitivity branch (a lab whose LOQ exceeds the legal limit looks identical to a clean result), no Method-D branch, no accreditation-scope branch, and one global uncertainty subtraction. B also violates v6.2 Invariant #3 (one verdict per condition) — **the spec set fails its own invariant.**
- **Fix:** delete B. One function, one table, generated from the signed rule pack, machine-readable.

### C5 — Payment terms: three different ladders (HIGH, commercial)

| Source | Trial terms (<$15k) |
|---|---|
| v5.2 Architecture Map §3 Fix #3 | 50% Advance + 50% against scanned BL |
| v5.2 Complete Package §2 | 50% Advance + 50% vs BL & live /verify/ |
| v6.2 Co-Founder Manual §3 | 30% Advance + 70% against scanned BL |
| v6.2 Codex §7.1 | "30%–50% Advance + balance against scanned on-board BL" |

**Damage:** a PI issued on one variant and a contract on another is a dispute. More seriously, **70% on a scanned BL is unsecured credit** — the buyer holding the original BL controls the cargo.
**Fix:** ratify one ladder (recommend 100% advance for order #1, or 50/50 with ECGC credit cover) as a signed rule-pack value, not prose in four files.

### C6 — Buddy pairs: three incompatible mappings (HIGH, org)

| Source | Pairs |
|---|---|
| v5.1 Sovereign Manual §3 | P↔T (Zone L); Trisha↔Rakshith (Zone C); Sayed↔Manohar |
| v5.2 Complete Package §1 table | Pareekshith: Thanushree · Trisha: Sayed · Sayed: Trisha |
| v6.2 Codex §5.1 | Pareekshith↔Thanushree · Trisha↔Rakshith · Sayed↔Manohar |

**Damage:** six people act on different pairings; both "backup" arrangements look staffed and neither is.
**Fix:** one table in the codex, referenced by ID, never restated.

### C7 — Squad size (MEDIUM)
7 members (v5.1) → 8 (v5.2, v6.2) after adding Bhavana. Legitimate evolution, but the v5.1 manual still asserts "7-Member Squad" and "aligned 100%".

### C8 — OD count: 3 vs 10 vs "18" (HIGH, governance)
- v5.1 docs: OD-01..03.
- v6.2 Codex §11: **OD-01 through OD-10**.
- v6.2 Co-Founder Manual §1: "18 boss-level rules"; Part 4 instructs ratifying **OD-12, OD-13, OD-14, OD-17** — nonexistent.
- **Damage:** "Gate G0 passed: OD-12/13/14/17 ratified" is unachievable, so the gate is faked or ignored. A gate that is routinely bypassed teaches the squad that gates are theatre.
- **Fix:** one register, one file, ten IDs.

### C9 — Dangling section references (MEDIUM)

| Reference | Source | Reality |
|---|---|---|
| "§12 (Open Decisions)" | v6.2 Co-Founder Manual | §12 is Work Queue; ODs are §11 |
| "§12, §13 (#7)" | v5.2 docx OD-01 row | v5.1 has no §13 |
| "§1.5, §1.6, §4.3, §5.1, §14" | v5.2 docx OD-02 row | v5.1 has no §1.5/§1.6/§14 |
| "§6.2/§6.3" verdict refs | v5.2 docx | v6.2 moved these; §6.2 is now Precedence |

**Fix:** stop citing section numbers. Cite stable IDs (`GOV-OD-03`, `DEC-VERDICT`, `PLANE-4`).

### C10 — Zone C and customs documents (HIGH, technical)
v6.2 forbids real legal identities in Zone C, yet Zone C tracks Shipping Bill, AD Code, LEO, BL, MT700/707. Every one carries names, IEC, GSTIN, addresses, bank identifiers; MT700 fields 50/59 are applicant and beneficiary names.
**Fix:** scoped exemption — **own-entity identity (Invictus, its CHA, its bank) is permitted in Zone C; only counterparty identity is forbidden** — and move MT700 to Zone R with a tokenised operational summary (amount, expiry, performance dates, document list) projected to Zone C. A tokenised MT700 cannot be presented to a bank; do not pretend it is the same artefact.

### C11 — Zone L and money: HMRC data contains values (HIGH, practical)
Zone L forbids any price, quote, margin, L/C amount or currency digit. Your flagship Zone L tool, `uktradeinfo.com`, publishes **trade values by HS code and importer**. Bhavana's primary workflow therefore violates the invariant on day one, and the CSV lint will either block her only working source or be disabled — and a control that gets disabled for being wrong stops being a control.
**Fix:** enumerate a permitted class: *published aggregate customs statistics* (HMRC/Eurostat) are permitted in Zone L; *negotiated or offer-level pricing* is not. Encode as a predicate (`P3-AGGREGATE-STAT`), not prose.

### C12 — Sample COA presented as lot proof (HIGH, fraud exposure)
Weeks 1–3 instruct Bhavana to attach `/verify/SAMPLE-001` — the pilot sample's COA — to outreach before any production lot exists. Turmeric is heterogeneous: aflatoxin and ETO distribution vary materially across a lot and analytical sampling error on aflatoxins is large relative to the limit. A 1 kg sample result is **not** evidence about an 18 MT consignment, yet that is what the pitch implies.
**Fix:** two token classes — `SAMPLE` and `LOT` — different vocabularies, headers and claim strings; SAMPLE pages must state *"indicative pre-qualification only — not a lot release"*. Longer term, adopt a documented sampling plan (incremental samples, mass, aggregation, sealing under photographic record) or the core claim is scientifically overstated.

### C13 — "Concierge MVP" ships the claim before the control (MEDIUM-HIGH, legal)
A static `/verify/` page on Day 6 showing a lab hash, with Ed25519 ledger signing arriving in Week 3. A page that says "tamper-proof" before the ledger exists is a misrepresentation and contradicts §3.3's permitted claim string (no rule-set hash exists yet).
**Fix:** concierge page uses the *manual review* claim string and an explicit banner: *"Manual verification — ledger anchoring and signed rule packs not yet active."* Separate namespace `/verify-pilot/`.

### C14 — Tool stack cost: "$0/month" vs "$101/month" (LOW, but it is your budget)
v5.1 manual headline: "$0/Month Free AI & Open-Source Stack". v6.2 manual recommended stack: Apollo Basic $49 + Instantly $37 + Rebtel/WhatsApp $15 ≈ **$101/mo**, plus optional Clay/Volza.
**Fix:** "~$100/month, $0 for infrastructure" is credible; "$0/month" invites a budget argument you lose on the first invoice.

---

## 4. Technical architecture assessment

### 4.1 What v6.2 fixed (do not regress these)

| v5.1 defect | v6.2 resolution | Verdict |
|---|---|---|
| Raw COA with real names inside Zone C | §4.3 Intake Gate in Zone R: hash → WORM lock → tokenised derivative | **Correct.** This was the worst hole. |
| Numeric limits hardcoded in spec prose | Invariant: limits only in signed rule packs | **Correct.** |
| One verdict vocabulary across four legal regimes | Partly fixed via §6.3 + composite analyte groups | **Partial — see 4.3** |
| "23+ tests" as a fixed target | "Track exact live test count" | **Correct.** |
| No tenancy | `tenant_id` T0 / TN-*, per-tenant keys and ledger roots | **Correct, unusually mature for this stage** |
| BLOCKED terminal for sanctions false positives | §6.3 separates confirmed hit (terminal) from unresolved potential match (HOLD + documented false-positive proof) | **Correct.** |
| Parser disagreement via "0.001" | "Any numeric or unit discrepancy → HOLD" | **Correct** — tolerance comparison was a silent-failure generator |

### 4.2 Remaining P0-level technical gaps

1. **"Deterministic" is not yet true — one of your two parsers is a model.** IBM Docling is a layout/table model; output can change with version, weights and config. **Fix:** Docling becomes a *candidate generator*; authoritative extraction is coordinate/rule-based (pdfplumber templates per lab). Pin Docling version + weights into the rule-pack hash.
2. **Both parsers share preprocessing.** If the tokenised derivative mis-encodes units, both agree and agree wrongly. **Fix:** add an independently derived third check (sum of analytes vs reported total; lab text layer vs OCR path).
3. **Comparator semantics underspecified where money is lost.** "After uncertainty rule" is a phrase, not a spec. Define expanded uncertainty source (lab-declared or default k=2), one- vs two-sided, `>` vs `≥` at the limit, and rounding before comparison. Add property-based tests (monotonicity; no `PASS` at limit ± epsilon).
4. **Rule-pack selection by expected clearance date is right but circular in a 30-day pilot.** At COA time the clearance date is unknown. Define two passes: *provisional* at COA (clearly labelled) and *binding* at release, reconciled by `REEVALUATION_REQUIRED`; publish both hashes.
5. **Lifecycle has no exits other than the happy path.** Adds `REEVALUATION_REQUIRED` and OD-03 exits, but no `WITHDRAWN`, `CANCELLED`, `DISPUTED`, `PARTIALLY_SHIPPED`, `SETTLED → REFUND/RECALL`, or `REVOKED` for Lifecycle T (CaaS has REVOKED; trading does not). Buyer cancellation on Day 12 is the *most likely* pilot outcome and the machine cannot represent it.
6. **WORM ownership ambiguity.** §4.3 says the raw artifact is inaccessible to Zone C humans/services, but Node 5 "owns" the custody interface and lives in `invictus-right`. Resolve: the Object-Lock bucket lives in a **Zone R account**; Node 5 holds a write-once presigned PUT and a read capability gated by a dual-signed Node 0 grant.
7. **Crypto-shredding asserted, not designed.** Per-tenant keys are stated; per-*subject* keys are not. Erasing one UBO would otherwise destroy the tenant's whole history. Add `subject_key_id` to every model that can carry personal data and test shredding end-to-end.

### 4.3 Still missing: the rule-type dimension

| Regime | Nature | Correct decision rule | Current handling |
|---|---|---|---|
| Pesticide MRLs (Reg. 396/2005) | numeric limit per analyte/commodity | compare to limit after uncertainty | modelled |
| Contaminant MLs (Reg. 2023/915) | numeric, separate instrument | compare to limit; **sampling plan is part of the law** | not distinguished |
| Unauthorised substances (Sudan I–IV, lead chromate, nitrofurans) | **no MRL** — "not permitted"; operative number is analytical **LOQ** | qualitative: detect ⇒ fail; LOQ declared in rule pack | conflated with MRL |
| Microbiological criteria (Reg. 2073/2005) | legal criteria for specified matrices | `Absent/25 g` semantics + sampling units | dried spices largely fall **outside** EU criteria; "Salmonella absent" is usually a **buyer spec** |

**Fix:** make `rule_type ∈ {PESTICIDE_MRL, CONTAMINANT_ML, UNAUTHORISED_SUBSTANCE, MICRO_CRITERION, CUSTOMER_SPEC}` first-class, each with its own comparator, citation field and claim string. A two-day schema change now; a rewrite later.

### 4.4 Still missing entirely

| Missing capability | Why it matters here |
|---|---|
| **Threat model** | No adversary catalogue. Real ones: forged COA from a colluding lab; Method C email spoofing; compromised Zone L scraper injecting poisoned quotes; insider at Node 0; ransomware on the vault. DKIM/SPF/DMARC authenticates a *domain*, not a person. |
| **Observability / SRE plane** | One mention of "on-call page" in ~90k characters. No SLOs, metrics, tracing, incident severities, postmortems. |
| **Kill-switch semantics** | Blast radius undefined: outbound SWIFT only, or all writes? Tested once (Day 28) and never again? |
| **Backup / DR / RTO-RPO** | Postgres + KMS vault + WORM bucket with no recovery objectives. |
| **Human access plane** | No SSO, hardware MFA on repos, least-privilege roles, break-glass, secrets management, SBOM/pinning. |
| **Retention schedule** | OD-06 defers policy; no category × retention × legal basis × destruction matrix. WORM retention must exceed L/C + customs + tax audit (typically 7–8 years). |
| **Pen test** | Absent. Budget one before the first CaaS tenant. |
| **Sampling integrity** | Largest unaddressed fraud vector: a genuine COA describing a sample that never came from the lot. Surveyor sealing appears once (Day 21–30) with no sampling plan, photographic record, or seal-to-sample binding. |

---

## 5. Compliance, science and claims

1. **Claims discipline is genuinely strong.** §3.3's permitted sentence plus the forbidden-word list beats most compliance vendors. Two leaks: the v5.2 outreach script claims "pre-test every Indian turmeric lot … independently verifiable" (false for the pilot), and "tested against UK/EU limits" still implies completeness when the panel covers only named analytes. Add *"for the analytes tested"*.
2. **Pesticide coverage is a definitional gap.** EU default MRLs apply to hundreds of actives; a 200-analyte panel is not compliance for all. The rule pack must declare the **corridor-required analyte set** and the verdict must be scoped to it.
3. **CaaS accreditation.** Issuing third-party conformity verdicts is conformity assessment; you are not accredited to ISO/IEC 17020 or 17029, and the verdict is documentary, not a product release. OD-07 is a hard gate, not paperwork.
4. **Cold outreach legality is jurisdiction-specific.** UK: corporate subscribers are generally outside PECR consent for B2B email, but GDPR applies and opt-out must work. Germany: unsolicited commercial email requires prior consent (UWG) — your EU pipeline includes DE/NL. Add a per-country outreach permission matrix, a real suppression list, and a records-of-processing note for Apollo/Hunter/Lusha data.
5. **Two Chrome profiles is behavioural, not technical.** A human with both worlds open will eventually paste the wrong cell; the control that holds is the CSV lint. Design a sanctioned path for Bhavana's legitimate need to quote freight to a buyer, or she will invent an unsanctioned one.
6. **India-side registration is the real critical path.** IEC, AD Code (bank-issued), GST LUT, Spices Board RCMC, FSSAI are listed as "lock in Days 1–3". If not already held, that is fiction. Publish a status table with lead times.

---

## 6. Commercial and GTM assessment

**Right instincts:** RASFF-burned importers; CaaS to established Indian exporters; drop Hypestat; HMRC uktradeinfo; secondary sending domain; 15-minute hot-lead rule; pre-testing a master batch.

| Claim in the files | Reality |
|---|---|
| "CaaS deals close in 7 days" | Plausible for a pilot engagement; a paying per-lot contract with a new unaccredited verifier takes 4–8 weeks plus a security questionnaire. |
| "30% advance + 70% on scanned BL" is safe | Unsecured credit; whoever holds the original BL controls the cargo. First order: 100% advance, or 50/50 with ECGC cover, or documentary collection. |
| "L/Cs cost $400–800 and 10–18 days, so avoid them" | True on cost, but an L/C also *protects you*. Replace it with credit insurance, not with trust. |
| "$0/month" | ~$100/month in practice. |
| "20 emails + 20 LinkedIn + 15 WhatsApps daily" | LinkedIn automation breaches their terms; WhatsApp Business restricts unsolicited outreach. Volume targets create ban risk on the accounts you need for the pilot. |
| "100 qualified buyers Week 1" | Achievable as a list; 20–30 will be genuinely qualified. Set the KPI on qualified-and-contacted, not rows scraped. |

**Missing from every commercial document: FX and margin risk.** You quote in USD/EUR/GBP, pay in INR, and receive payment 30–60 days later. On a first order an unhedged 3% move can exceed the entire margin. Add a forward/hedge line or a quote-validity + FX clause.

---

## 7. Organisational assessment

- **Bus factor addressed** by buddy pairs — with three conflicting pairings (C6). One table, one truth.
- **Aegis's autonomy boundary is well-drawn** (draft/audit/PR yes; sign/verdict/release/kill-switch/self-merge no). Enforce in CI as an author check, not just prose.
- **Separation-of-duties soft spot:** Trisha holds contracts maintainer *and* Node 2 ledger signing *and* is proposed Named Deputy — three of five critical capabilities in one student who also sits exams. Recommendation: Deputy = Sayed (timers/release, no vault, no ledger); Trisha stays maintainer + ledger; name a second Zone L reviewer for `invictus-contracts` PRs.
- **RACI is coherent**, but "A/R" for Manohar on nine of eleven rows makes the founder a bottleneck. Delegate accountability for Node 5 and Node 6 artefacts; keep only signature authority.
- **Exam season is a scheduling constraint.** Put the academic calendar into the 90-day plan; freeze deployments during exam weeks and run only the commercial track.

---

## 8. The nine-plane gap

The architecture defines seven planes; production needs nine. Missing:
- **Plane 0 — Observability & Ops** (SLOs, tracing, incident severity, postmortems, kill-switch drills)
- **Plane 8 — Human Access & Secrets** (SSO, hardware MFA, least privilege, break-glass, secret rotation)
- Cross-cutting: **Threat Model**, **Backup/DR**, **Retention**

Name them as planes, or they will never be scheduled.

---

## 9. Prioritised action plan

### Next 7 days — document control (no engineering, prevents the most damage)
1. Declare `INVICTUS_MASTER_CODEX_v6_2` the **sole** canonical spec; banner every other file `SUPERSEDED — reference only`; move to `archive/`.
2. Rebuild the OD register as one file: OD-01…OD-10 with owner, status, resolution, and **the exact code artefact that implements it**. Remove OD-12/13/14/17 references.
3. Delete the five-line verdict formula from the v5.2 docx; replace with "see DEC-VERDICT".
4. Replace all section-number cross-references with stable IDs.
5. Ratify one payment ladder (recommend 100% advance for order #1) and one buddy-pair table.
6. Resolve the OD-01 duplicate and the OD-03 "never overridden" vs "Manohar may clear" conflict.
7. Publish a real 30-day critical-path table: IEC / AD Code / LUT / RCMC / FSSAI status and lead time; lab turnaround; buyer decision window. Move software gates off the critical path.

### Days 8–30 — technical
8. `verdict.py`: implement the v6.2 table exactly, as a pure function, with the rule-type dimension and property-based tests.
9. Intake Gate v1: Zone-R bucket, write-once capability, tokenised derivative, byte-identical numeric diff test.
10. Pin Docling version + weights into the rule-pack hash; demote it to candidate generator.
11. Add `WITHDRAWN`, `CANCELLED`, `DISPUTED`, `PARTIALLY_SHIPPED` transitions with actor + reason + dual-control flags.
12. Split `/verify-pilot/` (manual claim string) from `/verify/` (ledger-backed).
13. One verdict language: Python `Decimal`. TS may display and assert finiteness, never compare.

### Days 31–90 — hardening
14. Threat model, one page per plane; pen test before the first paying CaaS tenant.
15. Per-subject keys + crypto-shredding test; retention matrix.
16. Merkle root hourly, TSA anchor daily, dual TSA providers.
17. Plane 0 and Plane 8 written and staffed.
18. ISO/IEC 17029 readiness assessment before quoting CaaS SLAs.

---

## 10. Document hygiene rules to adopt permanently

1. **One canonical file.** Everything else is derived and marked as such.
2. **Monotonic versioning.** v5.1 → v5.2 → v6.2 only ever increases; a document correcting a v6 draft must be v6.1, never v5.1.
3. **Stable identifiers over section numbers.** Sections renumber every revision; `GOV-OD-03` does not.
4. **Every rule carries its implementation pointer** (`invictus-contracts/verdict.py::exit_rules`) — otherwise it is an intention, not a control.
5. **No numbers in prose.** Every limit, fee, percentage and threshold lives in a signed rule pack or decision record.
6. **A changelog with one line per version and an owner.**
7. **Split the always-on context.** ~90k characters of always-on instruction will cost tokens or be truncated, silently dropping invariants. Keep a ≤5 KB `AEGIS.md`: invariants, zone rules, OD register pointer, verdict pointer, claim string. v6.2 at 33k characters is already in the range where models drop the middle.

---

## 11. Scorecard

| Dimension | v5.1 | v6.2 | Note |
|---|---:|---:|---|
| Architectural coherence | 7 | 8.5 | Intake Gate + verdict table + tenancy are real advances |
| Determinism of the decision plane | 5 | 6.5 | Model-based parser still inside the loop |
| Regulatory modelling | 4 | 5 | Four regimes still modelled as one |
| Security posture | 6 | 7 | Threat model, DR, access plane still absent |
| Governance / decision clarity | 5 | 4 | OD and version conflicts got worse as files multiplied |
| Document integrity | 6 | 3 | Two canonicals, dangling refs, impossible gates |
| Commercial realism | 4 | 5.5 | Good GTM instincts; credit and FX risk unaddressed |
| **Overall** | **5.3** | **5.9** | Architecture ahead; documentation and commercial terms behind |

---

## 12. One paragraph you can paste into the repo

> **Canonical:** `INVICTUS_MASTER_CODEX_v6_2` only. All other specifications are archive. The OD register (OD-01…OD-10) is the single source for governance decisions and every OD cites its implementing code artefact. The Verdict Table (§6.3) is the single source for outcomes and is implemented exactly once, in `invictus-contracts/verdict.py`, using Python `Decimal`, with rule-type as a first-class dimension. No numeric limit, fee or percentage appears in prose. Approved claims are only the §3.3 sentence; the words in the forbidden list may not appear in code, UI, certificates or outreach. Release keys are hardware; the kill switch is pull-anyone, clear-Manohar+Deputy; `BLOCKED` has no exit.
