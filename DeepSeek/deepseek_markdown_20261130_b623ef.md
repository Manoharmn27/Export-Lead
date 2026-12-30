# INVICTUS-CORE — ADJUDICATION BLUEPRINT v1.0
**How to build a defensible adjudication layer without depending on SGS or Eurofins**

**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data
**Prepared by:** AEGIS (AI Chief of Staff) · **For:** Manohar MN (ELITE-MANU), Node 0
**Date:** 30 November 2026
**Status:** PROPOSAL — advisory. Requires Node 0 signature before execution.

---

## 0. What this document answers

You asked: *"How do we actually achieve adjudication? I know people at SGS/Eurofins in India. Apart from them, how do we build what we are building?"*

**Direct answer:** Adjudication is achievable without SGS or Eurofins — but it requires four pillars, none of which may depend on a single lab:

1. **A diversified accredited-lab network** (not one vendor)
2. **A deterministic rule engine** a machine can audit
3. **An evidence custody chain** a stranger can replay offline
4. **A defensible authority layer** that converts "startup opinion" into "institutionally credible attestation"

SGS and Eurofins are **useful as a first reference lab**, not as the foundation. The foundation is a network of NABL-accredited labs, a pure evaluator, a WORM-bound bundle, and a published methodology.

---

## 1. The Four Pillars of Adjudication

Adjudication = **Lab Evidence** → **Deterministic Evaluation** → **Immutable Custody** → **Defensible Authority**.

| Pillar | Function | Where you are today | What must be built |
|---|---|---|---|
| **1. Lab Network** | Produces raw analytical evidence | SGS/Eurofins contacts in India | Network of 5–8 accredited labs. Diversification = independence. |
| **2. Rule Engine** | Evaluates evidence against signed rule packs | Codex v6.2 defines logic; Packet 4 code is broken | Pure evaluator: (subject, claims, evidence, rule pack) → exactly one verdict. No LLM. No clock. Decimal only. |
| **3. Evidence Custody** | Proves report unaltered and bound to physical lot | Architecture v1.0 defines WORM + hash + seal binding; not built | Hash → WORM → tokenized derivative → diff test. Raw bytes never touched by an LLM. |
| **4. Defensible Authority** | Converts verdict into something a court/buyer accepts | No accreditation, no published methodology, no insurance | ISO/IEC 17029 scoping (year 2), published methodology (year 1), E&O insurance (year 1), independent legal entity (before first CaaS tenant). |

**Rule:** If any pillar depends on a single vendor, the adjudication is not independent. Independence is the product.

---

## 2. Pillar 1 — The Lab Network: Beyond SGS and Eurofins

### 2.1 Why SGS/Eurofins are not the foundation

Your existing relationships at SGS and Eurofins in India are a **relationship asset**, not a moat. A moat requires:

- **Coverage** — labs in turmeric-growing regions (Erode, Nizamabad, Guntur) and port cities (Chennai, Nhava Sheva, Mundra)
- **Redundancy** — if one lab is slow or unavailable, another takes the sample
- **Independence** — a sampler allow-list not owned by any single lab
- **Price competition** — negotiate per-test rates across labs

SGS and Eurofins are the **reference labs** for the first cross-validation. They are not the network.

### 2.2 The Spices Board empanelled lab list — your starting point

The Spices Board has empanelled **19 laboratories** holding NABL accreditation (ISO/IEC 17025:2017) for aflatoxin, allergen, EtO, heavy metals, pesticide residue, and Sudan dyes in spices. This is a **curated, government-recognized list** — exactly what you need.

| Region | Labs on the Spices Board empanelled list |
|---|---|
| **Andhra Pradesh** (Guntur — turmeric hub) | Yontus Life Sciences · National Commodities Management Services (Visakhapatnam) |
| **Tamil Nadu** (Chennai — port) | NAWaL Analytical Laboratories (Hosur) · SGS India (Chennai) |
| **Karnataka** (Bangalore) | TUV India · Eureka Analytical Services |
| **Kerala** (Kochi) | Interfield Laboratories · Geo-Chem Laboratories |
| **Maharashtra** (Mumbai / Navi Mumbai — port) | Geo-Chem · Envirocare Labs · TUV India (Pune) · Microchem Siliker · Doctors' Analytical Labs · NCMSL |
| **Telangana** (Hyderabad) | Vimta Labs · NCMSL |

**Action:** Contact **three labs** from this list — one in Guntur (Yontus or NCMSL), one in Chennai (NAWaL or SGS), one in Mumbai (Geo-Chem or Microchem). Start with smaller NABL labs for speed and pilot pricing. Use SGS/Eurofins for the reference test on the first lot to validate the smaller labs' results.

### 2.3 FSSAI referral laboratories — for statutory weight

FSSAI has notified **22 referral food laboratories** across India, including the National Food Laboratory (Kolkata), and labs in Kochi, Guntur, Chennai, and Navi Mumbai. These are authorized under the Food Safety and Standards Act, 2006.

| Claim type | Lab type needed |
|---|---|
| **Commercial** (buyer-facing) | NABL-accredited private lab is sufficient |
| **Statutory** (regulatory/court-facing) | FSSAI referral lab carries more weight |

For a **buyer-facing verdict**, NABL is sufficient. For a **regulatory or dispute claim**, an FSSAI referral lab is stronger. Your network should include both.

### 2.4 The three questions to ask every lab

Before onboarding any lab, ask:

1. **"Do you expose results via API, or only PDF?"**
   - API → Method A authenticity (highest grade)
   - PDF only → Method B/C, with cryptographic signature or independent directory contact

2. **"Do you provide a digital signature on the COA?"**
   - Yes → Method B authenticity
   - No → Method C (verify via contact sourced from NABL/UKAS/ILAC directory, with DKIM/SPF/DMARC alignment)

3. **"Can you confirm your accreditation scope covers the specific analyte and matrix (e.g., chlorpyrifos in turmeric) on the test date?"**
   - Yes → Method A/B/C as above
   - No → **Method D → mandatory HOLD** (Codex §6.4)

Without scope confirmation, the lab report is Method D → HOLD. The lab must confirm scope in writing, not just have an accreditation number.

### 2.5 Lab API landscape

| Lab | API / portal | Notes |
|---|---|---|
| **Eurofins** | EOL (Eurofins OnLine) | 24-hour access to results + data archive |
| **SGS** | SGS portal | Available for clients |
| **Smaller NABL labs** | Mostly PDF only | Method C verification needed |

Your architecture must ingest lab results via API where available, and via PDF + OCR where not. The dual-parser (Docling + pdfplumber) is the fallback for PDF-only labs.

---

## 3. Pillar 2 — The Rule Engine: Deterministic, Not Probabilistic

The rule engine is the **adjudicator**. It must be:

- **Pure** — no network, no clock, no database for limits. Given (subject, claims, evidence, rule pack), it returns exactly one verdict.
- **Decimal-only** — no floats. `0.010` and `0.01` must compare identically.
- **ND-first** — `ND`/`Absent` tested before `Detected`/`Present`. `<LOQ` is **not** `ND`; it is `LT` and must be evaluated at the LOQ upper bound. If LOQ > limit, the outcome is **HOLD** (insufficient lab sensitivity).
- **Rule-pack-driven** — limits, borderline floors, processing factors, validity windows live **only** in signed, effective-dated rule packs. Never in Python constants. Codex Invariant #6 is absolute.

### 3.1 What must be built

| Component | Status today | What to build |
|---|---|---|
| `RulePackLoader` | Not built | Load signed JSON/YAML rule pack by `(product_class, regime, doc_class, effective_date)`. Pin hash in verdict. |
| `Verdict` enum | Three conflicting vocabularies | Ratify: **PASS · HOLD · BLOCKED · CONFLICT_ESCALATE · EXPIRED**. `BORDERLINE → HOLD`; `HARD_FAIL → BLOCKED`. |
| Dual-parser | Packet 4 uses "pdfplumber + regex" only | Add **Docling** as second parser. Numeric/unit mismatch → HOLD. |
| Graded lab authenticity | Packet 4 checks expiry only | Implement Methods A–D (see §2.4). |
| Three uniqueness indices | Not in Architecture v1.0 | Enforce `(lab_id, lab_report_id)`, sorted seal set, `SHA256(supplier_token\|lab_report_id\|sorted_seals)`. Recycled COA under second supplier → CONFLICT_ESCALATE. |

### 3.2 Action for Rakshith (Node 5)

1. Delete `SIGNED_MRL_RULES` from Packet 4.
2. Wire `RulePackLoader` to load signed packs.
3. Fix the `<LOQ` branch (currently classified as ND → PASS — **dangerous**).
4. Add Docling as second parser.
5. Implement Methods A–D for lab authenticity.
6. Add the three uniqueness indices.

The engine is not an adjudicator until it can be pointed at a signed rule pack and produce the same verdict twice.

---

## 4. Pillar 3 — Evidence Custody: A Stranger Must Be Able to Replay It

Adjudication without replay is just an opinion. The custody chain must prove five things:

1. **The lab report is the lab's original** — hash raw PDF bytes before any parser touches it.
2. **The report is bound to the physical lot** — seal ID, sampler identity, draw timestamp, and sample mass hashed **together** with the report hash.
3. **The report has not been altered** — WORM (S3 Object Lock, Compliance Mode). Overwrite and delete fail with AccessDenied.
4. **The derivative is byte-identical to the source on numerics** — automated diff test. A redaction that changed a number is falsification.
5. **The verdict can be re-derived offline** — the bundle contains evidence hashes, rule pack hash, and evaluator version. A third party with the bundle and the verifier binary can re-run the evaluation without your servers.

### 4.1 Bundle contents

| Component | Content | Verifies |
|---|---|---|
| `bundle.json` | Verdict, subject, claims, evidence summaries, rule pack reference, extraction method, reason codes | The conclusion |
| `bundle.pdf` | Human-readable rendering of the same facts | A person with no tooling |
| `manifest.json` | SHA-256 of every attached artefact and of the two files above | The inputs |
| `signature` | Detached Ed25519 signature over the manifest | Authorship |
| `timestamp.tsr` | RFC 3161 token over the manifest digest | Existence at a time |
| `artefacts/` | Raw lab report, seal record, photographs, custody transitions | The physical link |
| `README` | How to verify without you, in plain steps | That verification is possible |

### 4.2 The `/verify/<token>` page

This is the **public face** of the bundle. Requirements:

- Works without login
- Works without JavaScript for core facts
- Degrades to plain HTML if fonts/images/scripts fail
- Printed hash and key fingerprint on the page so a paper copy remains checkable
- Rate-limited, high-entropy token, anti-enumeration

**This is not a post-pilot feature.** It is the flywheel's ignition point — the page a buyer replays offline and then asks their other suppliers to match.

### 4.3 Action for Sayed (Node 6)

- Move `/verify` ownership from Node 5 to Node 6 (Codex §5.1 assigns it to Sayed).
- Emit the exact §3.3 permitted claim: *"Submitted evidence is consistent with rule set `<hash>` effective `<date>` for destination `<regime>` as evaluated on `<UTC timestamp>`."*
- Add `rule_set_hash`, `effective_date`, `regime`, UTC timestamp to the payload.

---

## 5. Pillar 4 — Defensible Authority: From "Opinion" to "Attestation"

A deterministic verdict is still an **opinion** unless backed by institutional mechanisms.

| Mechanism | What it does | Timeline | Cost / effort |
|---|---|---|---|
| **Published methodology page** | Lists every rule pack with content hash and effective date. Shows evaluator version. | Year 1, before first CaaS tenant | Low — static page, updated on every pack publication |
| **E&O insurance** | Covers liability of issuing a wrong verdict. | Year 1, before first paying CaaS client | Medium — requires a broker who understands compliance-tech risk |
| **ISO/IEC 17029 scoping** | Converts "opinion" into "attestation" — international standard for bodies issuing statements of conformity. | Year 2 | High — requires QMS, competence records, accreditation audit |
| **Independent legal entity** | Separates compliance entity from trading book. Without this, every TØ verdict is structurally suspect. | Before first paying CaaS tenant | Legal + accounting cost |
| **Refusal history** | Public record of HOLD and BLOCKED verdicts. A verifier who never says HOLD is a rubber stamp. | Built over time | Zero cost, but requires discipline to publish failures |

### 5.1 The cheapest high-leverage step

**Published methodology page.** Costs almost nothing. Answers the investor's first question ("why should I trust your verdict?"). Should be live before the first CaaS tenant, not after.

### 5.2 The P0 non-technical decision

**Legal-entity separation.** If the compliance entity and the trading book are the same entity, every TØ verdict is compromised before the first tenant signs. This is OD-29 and must be resolved before the first paying CaaS client.

---

## 6. The 30-Day Practical Sequence

| Week | Action | Owner | Output |
|---|---|---|---|
| **Week 1** | Contact **three labs** from the Spices Board empanelled list (Guntur, Chennai, Mumbai). Ask the three questions in §2.4. | Bhavana | Three LOIs or three declines |
| **Week 1** | Send sample to **two labs** — one SGS/Eurofins (reference) and one smaller NABL lab (pilot). Compare results. | Manohar + Bhavana | Two COAs, same lot, cross-validated |
| **Week 2** | Rakshith: delete `SIGNED_MRL_RULES`, wire `RulePackLoader`, fix `<LOQ`, add Docling. Sayed: build `/verify` page skeleton. | Rakshith + Sayed | Working evaluator + verify page |
| **Week 2** | Manohar: sign turmeric rule pack v1 (UK + EU) with `rule_set_hash`. Publish methodology page stub. | Manohar | Signed pack + methodology URL |
| **Week 3** | Build **one bundle** from the pilot lot's lab report. Hash → WORM → dual-parse → evaluate → bundle. | Rakshith + Sayed | First replayable bundle |
| **Week 3** | Bhavana: send bundle to one warm buyer. Ask them to replay it offline. | Bhavana | First third-party replay |
| **Week 4** | Manohar: name Deputy (OD-01). Begin legal-entity separation memo. | Manohar | Deputy named; separation decision |
| **Week 4** | Publish first **refusal history** entry (even if verdict is PASS, publish methodology and pack hash). | Manohar | Public proof of methodology |

---

## 7. The One Thing to Remember

**SGS and Eurofins are lab partners, not the foundation.**

The foundation is:

1. A **network** of accredited labs (Spices Board list + FSSAI referral labs).
2. A **deterministic engine** a stranger can re-run.
3. A **WORM-bound bundle** proving the lot-to-lab binding.
4. A **published methodology** that makes the verdict defensible.

Your existing SGS/Eurofins relationships are the **fastest way to get the first reference COA**. They are not the way to build an adjudication business. The Spices Board empanelled list gives you 19 NABL-accredited labs — that is your network. Start there.

---

## 8. Lab Outreach Email — Draft for Bhavana

**Subject:** Pilot lab partnership enquiry — NABL-accredited spice testing (turmeric, HS 0910 30 00)

Dear [Lab Contact Name],

I am Bhavana from Invictus-Core. We are building a pre-shipment verification layer for Indian spice exporters shipping to the UK and EU. We are onboarding a small network of NABL-accredited labs for pilot testing on turmeric (HS 0910 30 00).

We would like to explore a pilot partnership with [Lab Name]. Specifically:

1. **API availability:** Do you expose test results via API, or only PDF? If PDF only, do you provide a digital signature on the COA?
2. **Accreditation scope confirmation:** Can you confirm in writing that your NABL/ISO/IEC 17025 scope covers the specific analytes and matrix we need — chlorpyrifos, ethylene oxide, aflatoxin B1, total aflatoxins, ochratoxin A, lead, and Salmonella in turmeric — on the test date?
3. **Pilot pricing:** What is your per-sample rate for a full multi-residue panel + mycotoxins + heavy metals on turmeric, and what is your typical turnaround time?

We expect to send 5–10 pilot samples in the first 60 days. If the pilot succeeds, we would like to discuss a standing partnership.

Could we schedule a 20-minute call this week or next?

Warm regards,
Bhavana S Yadgir
Commercial Operations, Invictus-Core
[phone] · [email]

---

## 9. Open items for Node 0

| # | Item | Decision needed |
|---|---|---|
| 1 | **Approve the lab network approach** — three labs from Spices Board list + FSSAI referral labs, with SGS/Eurofins as reference | Sign off |
| 2 | **Approve Rakshith's priority** — `RulePackLoader`, `<LOQ` fix, Docling, Methods A–D before any other feature | Sign off |
| 3 | **Approve Sayed's priority** — `/verify` page on critical path, not post-pilot | Sign off |
| 4 | **Approve published methodology page** — year 1, before first CaaS tenant | Sign off |
| 5 | **Decide legal-entity separation** (OD-29) — before first paying CaaS client | Decision |
| 6 | **Name Deputy (OD-01)** — blocks dual-release key ceremony | Decision |

---

*End of Adjudication Blueprint v1.0. Regenerate as v1.1 after the first lab LOI is signed,
the first reference COA is received, and the first bundle is built.*