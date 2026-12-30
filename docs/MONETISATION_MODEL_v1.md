# Invictus-Core — Market Intelligence & Monetisation Model

**Status:** `PROPOSAL` — requires Node 0 signature. Not in force.
**Prepared by:** AEGIS (AI Co-Founder) · **For:** Manohar MN (ELITE-MANU), Node 0
**Date:** 29 November 2026 · **Corridor:** Turmeric HS 0910 30 00, India → UK / EU / NI
**Companion files:** `governance/OD_REGISTER.md`, `INVICTUS_Cross_Document_Analysis_v1.md`

> Every figure below is either sourced (see §18) or explicitly tagged `ASSUMPTION`. No number is presented as fact when it is a model input.

---

## 1. Thesis in one page

**You are not selling testing, and you are not selling traceability.**

Every consignment of Indian turmeric into the EU and UK *already* requires an accredited laboratory report, and turmeric sits in the EU's special-conditions list at a 20% border-check frequency. The document exists. The testing happens. The certificate is issued. **The gap is authentication and lot-binding** — nobody downstream can prove the document they hold is genuine, current, un-recycled, and describes *this* cargo.

> **The product is an evidence-integrity layer for regulated trade**: it proves that a compliance claim is authentic, effective-dated, tied to a specific lot, and evaluated deterministically — and it converts that proof into a due-diligence file for the party who carries the legal liability.

Three consequences follow, and they drive everything in this document:

1. **The buyer is defined by liability, not by budget.** Under Reg. (EC) 178/2002 the importer of record is legally responsible for the food they place on the market. That is the enduring demand.
2. **The wedge is defined by pain, not by liability.** Exporters feel a border hold within 48 hours and lose the buyer. Importers feel it in a filing months later. Sell to the party who feels it first.
3. **Turmeric is a proof-of-concept, not a market.** The arithmetic in §3 is the single most important paragraph in this document.

---

## 2. The regulated fact pattern (why demand exists and will not go away)

| Regime | Requirement | Check frequency |
|---|---|---|
| **EU** — Implementing Reg. (EU) 2019/1793, Annex II (consolidated 30 Jun 2026) | Turmeric (0910 30 00) from India: **official certificate + analytical report from an accredited laboratory accompanying every consignment** | **20%** identity & physical checks, pesticide residues |
| **EU** — Reg. (EU) 2026/1206 (Jun 2026) | Combined dried-spice entry split by commodity and CN code; cinnamon moved Annex II → Annex I; chilli aflatoxin entry deleted | Turmeric unchanged: Annex II, 20% |
| **UK** — Official Controls (High-Risk NANOO) Regs 2025, in force 1 Jan 2026 | Turmeric moved to Schedule 2: **analytical report for pesticide residues + ethylene oxide**, 20% checks at BCPs; Official Certificate issued only on a cleared report | **20%** |
| **UK — India CETA** (section 42 advice, Jun 2026) | Tariffs fall; **official controls remain** in a dynamic risk-based regime | Unchanged |

**Commercial reading of this table:** the certificate is mandatory and produced in India by the Spices Board. Therefore:

- You cannot sell "certification" — the state already does it.
- You **can** sell proof that the certificate is real, current, and about this lot.
- Rule changes ship every six months (cinnamon, chilli, spice-entry split all moved in 2026). Whoever maintains rule packs fastest owns the corridor. That is your recurring value, and it is a subscription, not a transaction.

---

## 3. Market sizing and the brutal arithmetic

### 3.1 Volume and value

| Metric | Value | Source |
|---|---|---|
| EU spice imports (2023) | 339,800 t — turmeric 16,000 t, **79% from India** | Eurostat |
| Europe (EU+UK+CH+NO) spices & herbs (2024) | 676,000 t; 399,000 t from developing countries | CBI |
| UK spice imports (2024) | 77,000 t; India 23,500 t | CBI |
| UK turmeric imports (2025) | $16.64M / 5,606 t; India 84%; ~$2,984/t | GTAIC |
| Netherlands turmeric imports (2025) | $18.22M / 7,306 t | GTAIC |
| Global turmeric exports (2024) | $502.74M; India $333.25M (**66%**) | Spices Board / PIB |

### 3.2 The calculation you must not skip

**Basis correction (2026-11-30).** The regime applies to **India-origin** goods, so India-origin is the denominator. The earlier version of this section paired the all-origin tonnage with the India-origin container count; both figures are shown below and only the second is used.

| Basis | Tonnage | Containers @ 18 t | At €20/t |
|---|---|---|---|
| EU + UK, all origins | 21,606 t | ~1,200 | €432,120 |
| **EU + UK, India-origin** (12,640 + 4,710) | **17,350 t** | **~964** | **€347,000** |

> **Total turmeric verification market at 100% share: ~€347,000/year.**

Nine hundred and sixty-four containers. All of them. That is the ceiling.

`ASSUMPTION` — €20/t is Tracebud's published **EUDR first-mile** price, imported as an anchor. It is not measured willingness-to-pay for MRL adjudication, which is a different product; treat the ceiling as an analogue.

*Import value, demoted to a note because the fee is per consignment and the ceiling is per tonne:* the **$35M** figure is UK ($16.64M) + Netherlands ($18.22M) only. At the quoted $2,984/t, EU + UK is ≈ **$64M**. Value is not an input to any calculation here.

### 3.3 What that means

| Conclusion | Implication |
|---|---|
| Turmeric CaaS ≠ a business | It is a beachhead with a ~€350k ceiling (India-origin basis) |
| Your trading margin dwarfs the fee | ~$3,200–5,400 per 18 MT container vs €360 of CaaS on the same container |
| Scope must expand or the model must change | Two routes: **more commodities** (rule-packs only, near-zero engineering) or **more of the value chain** (finance, insurance, retail assurance) |

**Sizing the real software market (bottom-up, `ASSUMPTION`):**

| Layer | Basis | Estimate |
|---|---|---|
| SAM — Indian high-risk foods into EU+UK (Annex I/II universe: turmeric, chilli, pepper, cumin, coriander, fennel, ginger, nutmeg, cardamom, sesame, moringa, betel, groundnut, supplements) | 100k–250k t × €20/t `ASSUMPTION` | **€2–5M / yr** |
| TAM — all regulated agri-food evidence verification, EU+UK+US | 10–20× SAM `ASSUMPTION` | **€25–60M / yr** |
| SOM — 24 months, realistic | §7 | **€400–600k ARR** |

**Strategic consequence, stated plainly:** the software TAM in spices is single-digit millions. Either you expand categories/geographies aggressively (§9), or you accept that this is a profitable niche attached to a trading business — which is a perfectly good outcome, provided you decide it deliberately rather than discover it in year three.

---

## 4. Who pays: the exporter-first inversion

The current plan is "convert every importer into a CaaS client." Directionally correct on liability, wrong on sequence. Three reasons:

1. **Trust asymmetry.** An importer's core problem is that they cannot verify a supplier they have used for nine years. They will not outsource that judgement to an unaccredited startup in month one. An exporter will pay immediately for anything that prevents a hold, because a hold costs them the buyer.
2. **Sales cost.** 700+ European spice importers × €300/mo requires an inside-sales team. Six part-time students cannot cover it. Exporters are concentrated in three towns — Erode, Salem, Nizamabad — and reachable in person.
3. **Procurement cycle.** €300/mo at an importer goes through PO, supplier approval and often security review: 60–120 days. An exporter decides in one call, because the alternative is a €4,000 hold.

**The compounding mechanism — and this is the real strategic argument:** every consignment an exporter verifies ships with a `/verify/<token>` link **to their buyer**. The importer does not get sold to; the importer receives proof attached to cargo they have already bought. Importer acquisition cost trends to zero because the exporter pays for distribution.

| # | Customer | What they buy | Why they pay first | Price point |
|---|---|---|---|---|
| 1 | **Your own T0 book** | Dogfooding + case study | No sales cost | — |
| 2 | **Indian exporter** | Per-consignment verification + verify link for their buyer | A hold = lost buyer | €150–400 / consignment |
| 3 | **EU/UK importer or processor** | Due-diligence file per supplier/category | Retailer QA + legal liability | €300–1,200 / month |
| 4 | **Retailer / brand QA** | Supplier assurance + provenance | Reputational risk | €3k–10k / month |
| 5 | **Bank / insurer** | L/C document integrity, cargo risk | Money, not compliance | Highest ARPU, longest cycle |

---

## 5. Unit economics per container

Basis: 18 MT turmeric, $2,985/t, FOB $53,730. `ASSUMPTION` for margins and fees.

| Line | Amount | Notes |
|---|---|---|
| FOB value | $53,730 | 18 t × $2,985 |
| Trading gross margin @ 7% | **$3,761** | Range 6–10% → $3,200–5,400 |
| CaaS fee @ €300/consignment | **≈$325** | 0.6% of cargo value; 8.6% of trade margin |
| Cost to serve (lab coordination, review time) | ≈$90 | `ASSUMPTION` — 3 hrs at loaded cost. **Excludes independent sampling, sample courier and lab fees** (see `EXTERNAL_REVIEW_RESPONSE_v1` §6). Under `PROPOSAL OD-42` sampling is mandatory, contribution falls to 0–31% unless sampling is passed through at cost. The 72% margin below is an upper bound, not a plan |
| **Contribution per consignment (CaaS)** | **≈$235** | ~72% gross margin at scale |
| Expected border-hold cost avoided | $1,500–4,000 per sampled container; 20% sampling frequency `ASSUMPTION` | The actual value proposition |
| Catastrophic-loss avoided | A rejected container = cargo value + freight + buyer relationship | The number that closes the deal |

**Reading:** at €300/consignment the fee is small enough to approve in one call and large enough to be a real business at volume. Do not price at €20/t for exporters — per-consignment is the unit they already think in, and it anchors against the hold cost rather than against the cargo value.

---

## 6. Pricing sheet (`PROPOSAL`)

| Product | Unit | Price | Notes |
|---|---|---|---|
| **Verify — single consignment** | Per consignment | **€300** | First 3 free (pilot exporters) |
| **Verify — volume** | Per consignment | €199 at 50+/yr · €149 at 200+/yr | Annual commitment |
| **Pre-shipment sample check** | Per sample | €120 | The pilot-sample product; SAMPLE token class only |
| **Importer assurance** | Per month | €400 per supplier-category · €1,200 up to 5 suppliers | Includes due-diligence file export |
| **Brand / retailer** | Per month | €3,000–10,000 | Includes custom rule packs + SLA |
| **Bank / insurer check** | Per check | €15–40 | Year 2+; requires track record |
| **Onboarding** | One-off | €500 | Lab + process setup |
| **Verify page view** | — | **Free, forever** | Deliberate: the page is the distribution channel |

**Rules that must not be broken:** no price appears in prose anywhere (rule pack only); no claim outside the approved sentence; the verify page is always free to view.

---

## 7. 24-month revenue build (`ASSUMPTION` — model, not forecast)

| Quarter | T0 containers | Trading gross | Exporter CaaS | Importer assurance | Total |
|---|---|---|---|---|---|
| Q1 (M1–3) | 3 | $11,300 | €0 | €0 | **≈$11k** |
| Q2 (M4–6) | 4 | $15,000 | €3,600 (12 × €300) | €1,200 | **≈$21k** |
| Q3 (M7–9) | 5 | $18,800 | €10,800 | €4,000 | **≈$35k** |
| Q4 (M10–12) | 5 | $18,800 | €18,000 | €8,000 | **≈$47k** |
| **Year 1** | **17** | **$63,900** | **€32,400** | **€13,200** | **≈$113k** |
| Year 2 (4 qtrs) | 55 | $207,000 | €150,000 (500 consignments) | €150,000 (avg 25 × €500) | **≈$535k** |

> **Presentation rule:** the Total column mixes trading gross margin ($207k in Year 2) with recurring verification revenue (≈€300k). It must never be shown as ARR. Present two tables: trading margin, and recurring CaaS. The SOM of €400–600k ARR in §3.3 is not reconciled to the ≈€300k recurring figure here — flagged, not resolved.

**Cross-check on volume:** 500 consignments × 18 t = 9,000 t. Against the 340,000 t EU+UK spice import volume that is **2.6%** — credible **only if you are multi-commodity by month 12**. If you stay turmeric-only, 9,000 t would be 42% of the entire corridor and the model is fiction.

**Threshold test:** if lines 2–3 cannot clear **€150k ARR by month 18 across spices alone**, the engine is the asset and the commodity is the demo — pivot to FSVP (§9) rather than push harder on spices.

---

## 8. Six monetisation lines, and when to switch each on

| # | Line | Model | 24-month potential | Turn on when |
|---|---|---|---|---|
| 1 | Trading margin (T0) | Per container | $60–200k | **Now** — runway |
| 2 | Exporter CaaS | Per consignment | €32k → €150k | Month 1 |
| 3 | Importer assurance | Monthly per category | €13k → €150k | Month 4, inbound only |
| 4 | Brand / retailer | Enterprise | €18–60k | Month 12+ |
| 5 | Bank / insurer data | Per check, rev-share | €100k+ ceiling | Month 18+, post-accreditation |
| 6 | Accreditation-backed certification | Per certificate | Unlocks 4 & 5 | Year 2 |

**Sequencing rule:** never run two new lines in the same quarter. Each line needs a different sales motion; six students cannot run six motions.

---

## 9. International expansion sequence

| Phase | Market | Wedge | Why this order |
|---|---|---|---|
| 1 | **UK** | 20% BCP checks, Schedule 2 certificate regime, English, single regulator | Pilot corridor; CETA cuts tariffs while SPS controls remain → volumes up, compliance unchanged |
| 2 | **EU — NL/Rotterdam** | Annex II special conditions | Largest turmeric entry point ($18.2M) and your gateway hub |
| 3 | **US — FSVP** | **Legally mandated importer verification records** (21 CFR Part 1, Subpart L, Foreign Supplier Verification Program). *Corrected 2026-11-30: Part 117 is preventive controls for human food, not FSVP* | The real prize: US importers *must* maintain hazard analysis and verification records. Higher willingness to pay than the EU. `UNVERIFIED-REGULATORY` — confirm current text with counsel |
| 4 | **Gulf (SFDA/GSO), Japan (positive list)** | Same engine, new rule packs | Rule-pack-only expansion; near-zero engineering cost |

**Why FSVP matters more than the EU:** in the EU the *state* certifies and the importer verifies; in the US the importer must *document its own verification programme*. That converts your product from "nice assurance" to "required record" — a different buying conversation entirely.

---

## 10. Competitive map

| Player | What they sell | Price anchor | How you differ |
|---|---|---|---|
| **Simvia** (ex-Agriplace) | Supplier-document compliance, 700+ companies, 250k suppliers | Quote-based | They collect documents; they do not adjudicate a lab result |
| **osapiens ftrace** | EUDR / ESG traceability, 850+ customers | Enterprise | Built for deforestation, not MRL verdicts |
| **TraceX** (India) | Verifiable supply chains, ~30 enterprise clients, FY26 ARR target ₹4.5 Cr | ₹18–20 lakh minimum | Minimum too large for a 5 MT exporter — you sell down-market |
| **Tracebud** | First-mile EUDR traceability | **€5/t co-op, €20/t importer** | Your price anchor and proof that per-tonne works |
| **Agridence** | EUDR filing | $300/mo (50 statements) | Different regulation |
| **Atlas Verified** | AI trade-document verification, US importers | $200–500/mo | Closest positioning; no WORM custody, no deterministic engine, no rule packs |
| **SGS / BV / Eurofins / Intertek** | Inspection, testing, certification | Per inspection, premium | Long-term threat **and** best channel partner — they own labs, not software |
| **Oritain / Haelixa** | Forensic origin testing (isotopes, DNA) | Per sample, premium | Adjacent integration, not a competitor |

**Superseded by `OD-30` and `OD-33`.** The earlier "unoccupied space" sentence — a deterministic, rule-hash-cited MRL verdict with graded lab authenticity, bound to a WORM-locked lot — overstated novelty and used banned vocabulary. Use the four-ring competitor map in `ARCHITECTURE_AND_COMPETITIVE_REVIEW_v1.md` §7 and the single positioning sentence, not this paragraph.

---

## 11. Moats, ranked honestly

1. **Method D ⇒ HOLD.** Competitors' economics require passing; yours requires failing closed. Structurally hard to copy without breaking their own sales promise.
2. **NABL lab relationships + Spices Board certificate workflow.** Six months of relationship, not a sprint.
3. **Verdict corpus.** After 2,000 lots, the rejected/quarantined/discrepancy dataset is worth more than the software.
4. **Rule-pack velocity.** 2026 alone moved cinnamon, chilli and the spice entries. Being fastest to the new pack is a durable edge.
5. **Software: not a moat.** Assume it is copied within 18 months. Plan accordingly.

---

## 12. The independence problem — solve it structurally, now

You trade turmeric and you verify turmeric. Every sophisticated importer will ask, in the second meeting, why your verdict on a competitor's lot should be believed.

| Control | Action |
|---|---|
| Published methodology | Rule packs, verdict table and claim string public; version history public |
| Separate entity | CaaS operated by a distinct legal entity from the trading book by the time you sign a paying tenant |
| Never self-certify for third parties | T0 lots are a showcase of the standard, not a revenue line for CaaS |
| Rule signing separation | Manohar signs rule packs; he does not issue verdicts |
| Accreditation path | ISO/IEC 17029 (validation & verification) scoped for year 2 |

---

## 13. Risk register

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| R1 | Sample COA sold as lot proof | Loss of credibility with the only buyers who matter | Sealed sampling, photographic record, seal numbers in the hash, SAMPLE vs LOT token classes (OD-24) |
| R2 | Turmeric ceiling reached (~€347k, India-origin basis) | Growth stalls at month 18 | Multi-commodity by month 12; FSVP by month 18 |
| R3 | Independence objection | Enterprise deals blocked | §12 controls, before the first paying tenant |
| R4 | Border holds persist despite paperwork | Product blamed for regulatory randomness | Publish hold-rate deltas against a baseline, not absolute outcomes |
| R5 | Unsecured 70%-on-BL terms | Bad debt on first order | OD-22: 100% advance on order #1; ECGC cover thereafter |
| R6 | Exam-season capacity loss | Plane freezes mid-shipment | OD-21 Deputy; buddy pairs; no deployments during exam weeks |
| R7 | Regulatory mis-statement in outreach | Legal exposure under your own §3.3 | Approved claim string only; CI check on outreach copy |
| R8 | Competitor bundles labs + software | Price compression | Own the corpus and the rule-pack velocity, not the lab |

---

## 14. KPIs that actually decide the business

| KPI | Definition | Target @ M12 |
|---|---|---|
| Consignments verified | Count, by commodity | 120 |
| Exporter logos signed | Paying | 5 |
| Importer attach rate | Importers who view a verify link and convert | ≥ 10% |
| Verify-page → inbound enquiries | Tracked per token | ≥ 40 |
| Hold rate vs baseline | Your consignments vs corridor average | Below corridor |
| Days to verdict | Intake → PASS/HOLD | < 3 |
| Revenue per consignment | Blended | ≥ €280 |
| CAC per exporter | Sales cost / logos | < €400 |

**The one metric:** **consignments verified per month**. Everything else is derived. If that number is flat, nothing else matters.

---

## 15. Next 30 days — commercial, not technical

1. **Ship one container.** Margin is runway and the case study. CaaS without a shipped lot is a theory.
2. **Fix the sampling chain.** Sealed sampling, photo record, seal numbers in the hash. This *is* the product.
3. **Price per consignment to exporters** (€300), not per tonne to importers.
4. **Sign 3 exporters** in Erode/Salem/Nizamabad. Their buyers become inbound importer pipeline for free.
5. **Recruit one channel partner** — a NABL lab or a Nhava Sheva CHA — before building any sales motion.
6. **Do not build multi-tenant CaaS yet.** Build the single-corridor pipeline and the verify page, and let the first 10 real consignments dictate the schema.
7. **Publish the claim string and methodology** so the independence argument has an answer before it is asked.

---

## 16. Exporter one-page pitch (approved language only)

> **Subject: Your next UK/EU turmeric consignment — verified before it sails**
>
> Namaste [Name],
>
> Turmeric (0910 30 00) from India now sits under the EU's special-conditions regime: an official certificate and accredited analytical report with every consignment, plus 20% border checks on pesticide residues. Cinnamon came off that list in June; turmeric did not.
>
> We take your existing lab report and attach it to a verifiable record: the report's hash, the rule set version and effective date, the destination regime, and the date of evaluation. Your buyer receives one link and can see exactly what was tested, against which limits, on what date — for the analytes tested.
>
> What this changes for you: your buyer stops asking you for documents you have already sent, and you have an answer if a consignment is sampled.
>
> First three consignments are free. Shall I run your next lot?
>
> — [Name], Invictus-Core

**Never say:** safe · certified · approved · guaranteed · zero-ETO · tamper-proof.
**Always scope:** "for the analytes tested".

---

## 17. Decisions required (added to `governance/OD_REGISTER.md`)

| ID | Decision | Proposed | Blocks |
|---|---|---|---|
| **OD-27** | Customer sequencing: exporter-first inversion vs importer-first | Exporter-first, importers inbound via verify links | All GTM |
| **OD-28** | Pricing architecture | Per-consignment €300 to exporters; €400/mo per category to importers; verify page free forever | First invoice |
| **OD-29** | CaaS independence structure | Separate legal entity + published methodology before first paying tenant | Enterprise deals, bank/insurer line |

---

## 18. Sources

1. Eurostat — *Flavours of 2023: EU spice imports* (2 Dec 2024): 339,800 t; turmeric 16,000 t, 79% India. https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20241202-1
2. CBI — *What is the demand for spices and herbs on the European market?* (2026): 676,000 t total 2024; UK 77,000 t, India 23,500 t. https://www.cbi.eu/market-information/spices-herbs/what-demand
3. Spices Board India / PIB (22 Aug 2025): global turmeric exports $502.74M 2024; India $333.25M (66%); India export volume 176,325 MT 2024-25. https://www.commerce.gov.in/files/d-m-y/PIB2155505.pdf
4. GTAIC — UK turmeric imports 2025: $16.64M / 5,605.71 t; India 84%; ~$2,984/t. Netherlands: $18.22M / 7,306 t.
5. EUR-Lex — Reg. (EU) 2019/1793 consolidated 30 Jun 2026, Annex II: turmeric 0910 30 00, pesticide residues, 20%. https://eur-lex.europa.eu/eli/reg_impl/2019/1793/2026-06-30/eng
6. EUR-Lex — Implementing Reg. (EU) 2026/1206 (Jun 2026): spice entries split by commodity; cinnamon II → I.
7. Spices Board trade advisory (Dec 2025) and Circular 5/2025-26: GB Schedule 2, analytical report for pesticides + ETO, 20% BCP checks, Official Certificate on cleared report.
8. GOV.UK — UK–India CETA section 42 advice (Jun 2026): official controls remain, dynamic risk-based.
9. Tracebud published pricing (€5/t co-op, €20/t exporter/importer); Agridence ($300/mo); Atlas Verified ($200–500/mo); TraceX (₹18–20 lakh minimum, FY26 ARR target ₹4.5 Cr).

**Regulatory caution:** points 5–8 must be re-read against the current consolidated text before each contract. Rules moved three times in 2026 alone. `UNVERIFIED-REGULATORY` where marked.
