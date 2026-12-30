# Architecture Review, Global Landscape & Investability Assessment

**Status:** `PROPOSAL` — advisory. Requires Node 0 signature.
**Prepared by:** AEGIS (AI Co-Founder) · **For:** Manohar MN (ELITE-MANU), Node 0
**Date:** 29 November 2026
**Question asked:** What do you think of the architecture? Is anyone in the world building this? What makes us unique? Could we pitch this to investors?

---

## 1. Verdict before the detail

**Is anyone building this?** Yes. Not one company, but four overlapping groups — and two of the comparables are close enough that you must read their websites this week before you speak to any investor.

| Your claim | Reality |
|---|---|
| "Nobody verifies COAs" | **COA Verification Registry**, **HealthLOQ** (used by Alkemist and CAL Labs), **Lab-Authenticity.org**, **UpBrains CoA Intelligence** — all live, all solving document authenticity |
| "Nobody does pre-shipment import compliance checking" | **VeriPura** (Estonia/Thailand, 6 people, patent-pending): HS-code + corridor mapping, 70+ AI agents, document cross-checking, tamper-evident record, QR for border staff. This is your intake gate, already built |
| "Nobody builds the importer's due-diligence file" | **Atlas Verified** (US, launched Mar 2026): "You're legally responsible. We give you the evidence trail to prove due diligence." Their homepage is your value proposition |
| "Nobody has a rule engine for border rules" | **osapiens** ($120M Series B, $100M Series C → unicorn), **Trustwell** (TPG majority, 2,200 companies), **Traydstream** (250,000 trade rules, $350bn processed) |

**So the honest answer to "are we unique" is: no, not as a category — but yes, in one specific, defensible place.** §5 isolates it. It is narrower than what you have been pitching, and it is the only claim I would let you make to an investor.

**Is it fundable?** Not in its current form, and not from venture capital. It is fundable as a pre-seed/angel round **after** three specific proofs (§12). Roughly 60% of what blocks it is positioning, not engineering.

---

## 2. Architecture review — asset by asset

Scoring: **Novel** (nobody has it) · **Parity** (exists elsewhere, you must match it) · **Liability** (actively dangerous to own).

| # | Asset | Score | Reasoning |
|---|---|---|---|
| 1 | Deterministic rule engine, Method D ⇒ HOLD | **Novel** | Both direct comparables explicitly refuse to decide. VeriPura: *"Information, not decisions."* Atlas: *"risk score."* Failing closed is a real gap |
| 2 | Rule-hash citation + effective-dated rule packs | **Novel** | Neither VeriPura nor Atlas advertises versioned, hash-cited rule packs. This is audit-grade and nobody is selling it |
| 3 | Lot-binding of the physical sample (seal, sampler, timestamp in hash) | **Novel** | COA Registry proves *document* integrity; HealthLOQ proves *lab signature*. Neither binds the sample to the lot. This is the sharpest real gap |
| 4 | WORM-locked evidence custody | **Parity** | S3 Object Lock; COA Registry anchors to Bitcoin. Commodity. Sell the *exportable bundle*, not the WORM |
| 5 | AI document extraction & cross-checking | **Parity** | VeriPura, Atlas, Traydstream, FoodLogiQ all ship this today |
| 6 | Multi-jurisdiction regulation library | **Parity** | osapiens, Trustwell, VeriPura. A content treadmill, not a moat |
| 7 | Verify page / QR for border staff | **Parity** | VeriPura already publishes this |
| 8 | Document chasing (missing/expiring certs) | **Parity** | FoodLogiQ, VeriPura Concierge (WhatsApp/LINE/email agents) |
| 9 | Your own trading book as proof | **Liability** | The independence objection. Necessary for cashflow, fatal to credibility if sold as CaaS revenue |
| 10 | Blockchain / distributed ledger | **Liability** | IBM Food Trust retrenched 2021–23; TradeLens killed; academic literature calls blockchain adoption in agri-food "not as widespread as anticipated." Investors in 2026 read this as a 2018 idea |

**Reading: you have three genuinely novel assets (1, 2, 3) sitting on top of seven commodity ones, with two that a sophisticated investor will use to disqualify you (9, 10).** Everything in §3 and §5 follows from that.

### 2.1 Nine architectural findings

| # | Finding | Severity | Fix |
|---|---|---|---|
| A1 | **Verdicts are not reproducible from stored inputs.** If you cannot re-run the exact engine against the exact inputs and get the same HOLD, you cannot defend a HOLD in a dispute — which is the entire product | **Critical** | Hash the *inputs* (report bytes, rule-pack hash, destination, lot id), store the rule evaluation trace, expose `replay(verdict_id)` |
| A2 | **"AI decides" framing.** Any pitch that says the model judges safety invites a liability question you cannot answer | **Critical** | AI extracts; rules decide; a named human signs. Three separable steps, three separable audit records |
| A3 | **No offline-verifiable evidence bundle.** Right now a verifier must trust your servers | **Critical (and your best demo)** | Signed PDF + JSON + hash manifest + public-key verification instructions. Anyone can validate without you. See §3.1 |
| A4 | **Sample→lot binding is software-deep, not physical-deep** | High | Seal number photographed at sealing, sampler identity, chain-of-custody event log. Software cannot rescue a bad sample |
| A5 | **Tenant isolation assumed, not enforced** | High | `tenant_id` on every row from day one (OD-25) + per-tenant encryption keys |
| A6 | **Rule packs are code, not signed artefacts** | High | Rule pack = versioned, signed, effective-dated file with jurisdiction scope and deprecation date. Verdict cites `rule_id@version#hash` |
| A7 | **No accreditation path** | Medium | ISO/IEC 17029 scoped for year 2. Converts "opinion" into "attestation" — the one moat money cannot buy quickly |
| A8 | **Human-in-the-loop is undocumented** | Medium | Dual-control for HOLD release, named signer, reason codes (OD-23/26) |
| A9 | **API is an afterthought** | Medium | The future buyer is an ERP, a CHA, a bank. Design the API before the UI |

---

## 3. The three changes that make this investable

### 3.1 The offline-verifiable evidence bundle — build this first

A single downloadable artefact per consignment containing: the verdict, the rule citations with hashes, the lab report bytes' hash, the sample seal record, the signer identity, and a signature chain. **Anyone — an importer, a border officer, an insurer, a court — can verify it without contacting you.**

Why this is the highest-leverage thing in the whole document:

- It is the only feature that is *simultaneously* novel, demonstrable in 90 seconds, and legally meaningful.
- It survives your company dying. That is what "evidence" means, and it is what makes an importer's compliance officer comfortable.
- No comparable ships it. COA Registry proves one document is unaltered; you prove a *decision* is defensible.
- It is a sales artefact, not just a technical one: attach it to an email and the importer sees the product without a demo.

### 3.2 Narrow the claim to adjudication

Stop saying "we verify compliance." Say: **"we adjudicate, under a published rule set, whether a specific consignment's evidence supports its compliance claim — and we can prove the adjudication later."**

Adjudication carries liability, which is why funded competitors avoid it. You accept liability as the product. That is a defensible strategic choice *only* with §3.1 plus published methodology plus OD-29 independence. Without those three, adjudication is just an uninsured opinion.

### 3.3 Rule packs as the product, software as the delivery

VeriPura sells agents. Atlas sells checks. You should sell **the published rule set** — because in a corridor that changed three times in 2026 (cinnamon, chilli, spice-entry split), whoever publishes the authoritative, citable rule pack becomes the reference. Software gets copied in 18 months; a cited rule corpus with historical versions does not.

---

## 4. The global landscape — four rings

### Ring A — Direct comparables (read these before any investor call)

| Company | Where | What it is | Stage | Overlap |
|---|---|---|---|---|
| **VeriPura** | Tallinn / Bangkok, founded 2023–24, 2–10 staff | Pre-shipment import compliance: HS+corridor mapping, 70+ agents, doc cross-check, tamper-evident record, QR verification, artwork validator, WhatsApp document chasing, IOTA Rebased anchoring. **Patent-pending** | Pre-seed / grant-backed (Solar Impulse member, SPACE-F) | **~80%** of your intake + verify product |
| **Atlas Verified** | Columbia, SC. Beta 2025, launched Mar 2026 | AI verification for ag trade: 176 tools, 30+ checks against USDA OID, OFAC, FDA Import Alerts, EU TRACES. Sells FSMA importer liability directly | Early, $200–500/mo | **~70%** of your importer file + registry checks |
| **COA Verification Registry** | — | Lab signing keys bound to verified accreditation; byte-integrity; existence-by-time anchored to Bitcoin; free to verify | Early | **~60%** of your lab-attestation layer |
| **HealthLOQ** | US | ZKP + blockchain COA authentication, licensed to labs (Alkemist, CAL Labs, others) | Commercial, lab-side | **~50%**, lab-side not cargo-side |
| **UpBrains CoA Intelligence** | — | AI reads COA, checks against published spec, exceptions only to QA | Early | **~40%** of your verdict comparison |
| **Tracifier** | Hamburg, 2019 | Blockchain traceability + certificate verification | Early | Low |

### Ring B — Incumbent platforms (they will bundle, not innovate)

| Company | Scale | Note |
|---|---|---|
| **osapiens** | $27M A (2023) → $120M B (Goldman) → $100M C (BlackRock/Temasek) → **unicorn** | EUDR/ESG compliance; ftrace; 850+ customers. Most likely bundler of a food-evidence module |
| **Trustwell** (FoodLogiQ + Genesis) | TPG Rise **majority investment, Jan 2026**; 2,200 companies; 27,000+ suppliers | Supplier compliance, FSMA 204, recall. Owns the US retail channel |
| **Ideagen F&B** | Acquired **Authenticate** + **Safefood 360°** (Jul 2025) | Explicitly building "farm-to-fork". Consolidator, not builder |
| **Traydstream** | Series B 2023 + $11M interim (Aug 2025); 250,000 rules; $350bn processed; 70+ countries | The benchmark for "AI reads trade documents against rules" at bank scale |
| **WaveBL / ICE essDOCS** | $37M raised / 70,000 companies, 60 banking groups | Own the document rails (eBL). Distribution partner, not rival |
| **Simvia, TraceX, Tracebud** | 700+ / ~30 enterprise / EUDR first-mile | TraceX's ₹18–20 lakh minimum leaves the small-exporter segment open |

### Ring C — The authenticity layer (closest to your "integrity" thesis)

HealthLOQ, COA Registry, Lab-Authenticity.org. Their existence proves two things: **document fraud is real and quantified in at least one tested sector** (30–40% of publicly posted COAs reported altered, per CeBioLabs — a **cannabis/CBD** study, *not* a spice statistic and not to be used in a turmeric pitch), and **the technical solution is already commoditised** (ZKP + anchor + signing keys). Your differentiation cannot be the anchoring. It must be the *adjudication and the lot binding*.

### Ring D — Substitutes that could erase your market

| Substitute | Status | Threat |
|---|---|---|
| **Spices Board + UNDP + GS1 India blockchain traceability for spices** | MoU Apr 2021; piloted 3,000+ chilli/turmeric farmers in Andhra Pradesh; integrated with e-Spice Bazaar; still in Board programmes | **High.** If the state ships a free traceability interface, "traceability" is gone as a paid product |
| **SPICED scheme** | Pays **50% of digital traceability implementation cost, up to ₹10 lakh per exporter**, via EOI to registered exporters | **Opportunity, not threat.** A subsidy that buys your product |
| **IBM Food Trust / TradeLens** | Retrenched 2021–23; TradeLens discontinued | Proof ledger-first positioning fails commercially |
| **NABL labs adding verification portals** | Alkemist and CAL already did, via HealthLOQ | Labs may own the COA layer by default |

---

## 5. The uniqueness test

| Claim you might make | Who already does it | Verdict |
|---|---|---|
| "We digitise and cross-check trade documents" | VeriPura, Atlas, Traydstream | **Drop it** |
| "We put certificates on a blockchain" | HealthLOQ, COA Registry, VeriPura, TE-FOOD | **Drop it** |
| "We detect altered lab reports" | COA Registry, HealthLOQ, UpBrains | **Drop as headline** |
| "We score supplier risk" | Atlas, Simvia, osapiens | **Drop it** |
| "We build the importer's due-diligence file" | Atlas Verified, literally their homepage | **Reframe it** |
| **"We issue a deterministic, rule-hash-cited verdict on whether this consignment's evidence supports its claim — and we bind that evidence to the physical sample, so the verdict is defensible years later without trusting us"** | **Nobody** | **This is yours** |

**The wedge, in one sentence, for slide 3:**

> Everyone else tells you what the documents say, or how risky the supplier looks. We are the only ones who will say **HOLD**, cite the exact rule version that required it, and hand you a file a third party can verify offline — because we bound the laboratory evidence to the sealed sample, not just to a PDF.

**Why the funded players structurally will not follow you into this:**

1. **Liability.** VeriPura writes "information, not decisions" and "your team decides" on its own site — deliberately. Atlas sells a "risk score". Both chose to be advisory because adjudication transfers liability to them. You are choosing to absorb it. That is a strategy, not a feature, and it is why they will not copy you quickly.
2. **Their unit economics require passing.** A platform charging per document set has no incentive to fail 3% of submissions and trigger support escalations.
3. **Their customers are importers.** Yours are exporters + importers + eventually banks. Different motion.

**And why you might still lose:** adjudication without accreditation, insurance, published methodology and independence is just an opinion with a hash. §3 and OD-29 are not optional extras — they are what makes the wedge real.

---

## 6. The TAM objection, and how to answer it honestly

From the monetisation model: the entire India-origin EU+UK turmeric verification market at **100% share** is ~**€347,000/year** (≈964 containers). The all-origin basis is €432k; India-origin is the one the regime applies to. An investor will find this in ten minutes. Do not hide it — reframe it before they raise it.

| Layer | Number | How to present it |
|---|---|---|
| Turmeric EU+UK India-origin, 100% share | ~€347k/yr | "This is why turmeric is a demo, not a market — and we know it" |
| Indian high-risk foods into EU+UK (Annex I/II universe) | €2–5M/yr `ASSUMPTION` | "The corridor we actually address" |
| Regulated agri-food evidence verification, EU+UK+US | €25–60M/yr `ASSUMPTION` | "The category" |
| Adjacent value pools (trade-finance doc checking; insurer data; retail assurance) | Not sized | "Why to own the adjudication layer rather than a feature" |

**The reframe that works:** you are not selling a per-tonne tax on turmeric. You are selling **the reference verdict layer** for regulated food trade, starting with the corridor where the rules are hardest and the state already mandates documentation. Volume comes from commodities and corridors; pricing power comes from being citable.

**The reframe that does not work:** any pitch implying a large turmeric software market. It invites the arithmetic that kills the story.

---

## 7. Investor reality, 2026

| Fact | Number | Implication |
|---|---|---|
| Global agrifoodtech funding 2025 | $16.2B, −3% YoY; deal count −12% | Fewer, bigger cheques |
| Upstream share | $9B, +7% | "Real technology" favoured over marketplaces |
| Europe 2025 | €3.5B across 526 deals, −61.6% from 2021 peak; median deal **€2.0M** | A €300–500k pre-seed is realistic; €3M seed is not, pre-revenue |
| India agfoodtech 2025 | $701M across 185 deals; **new funding only 12% of deals** | Indian VC will want revenue before the first cheque |
| Q2 2026 agtech | 107 deals — weakest in 8 years | Timing is bad; lead with traction, not vision |
| Debt share of agrifood funding | 18.2%, decade high | Non-dilutive options are real |

**Conclusion:** the market is not hostile to you, it is indifferent. Indifference is beaten by evidence, not narrative. This is the most important sentence for your fundraising plan.

---

## 8. Fundability scorecard

| Dimension | Score /10 | Why |
|---|---|---|
| Problem reality | **9** | Documented, regulated, recurring, legally anchored |
| Wedge clarity | **4 → 8** | 4 while the pitch says "traceability"; 8 once narrowed per §5 |
| Defensibility | **5** | Three novel assets, but soft; accreditation would make it 8 |
| Market size | **3** | €347k corridor; €2–5M SAM. Cannot be argued away, only reframed |
| Team | **3** | Six students, exam-season gaps, no commercial hire, no accreditation credential |
| Traction | **2** | No paying tenant, no shipped verified lot yet |
| Timing | **7** | Annex II retained, UK Schedule 2 new, FSVP in force, 2026 rule churn |
| **Composite** | **4.7 / 10** | **Angel-fundable with proof; not VC-fundable** |

### Which capital fits

| Source | Fit | Why |
|---|---|---|
| **Pre-seed / angel (€150–400k)** | **Best** | Enough for one corridor + one commercial hire; no TAM interrogation at this size |
| **Strategic (lab, CHA, exporter association, spice house)** | **Strong** | They bring customers and credibility; they discount the TAM problem |
| **Government / grant (SPICED 50% up to ₹10 lakh per exporter; STDF; GIZ/IDH)** | **Strong, underused** | Non-dilutive, and the Spices Board subsidy literally pays exporters to adopt |
| **Venture seed (€2–4M)** | **Not yet** | Requires €300k+ ARR, multi-commodity, and an answer to TAM |
| **Debt / revenue-based** | Later | Only after recurring revenue exists |

---

## 9. If you pitch: the deck

**Positioning line:** *"The adjudication layer for regulated food trade. We are the only ones who will say HOLD, cite the rule, and prove it later — offline."*

| # | Slide | Content | Rule |
|---|---|---|---|
| 1 | The 48-hour problem | A container held at Rotterdam; €38,400 detention; documents complete but unverifiable | One story, real numbers |
| 2 | Why this exists now | Annex II retained, UK Schedule 2 from Jan 2026, three rule changes in 2026 | Cite, don't assert |
| 3 | What we do | The §5 sentence, verbatim | One sentence |
| 4 | The proof you can hold | The offline-verifiable evidence bundle, demoed live | **Demo beats deck** |
| 5 | Why not them | VeriPura, Atlas, COA Registry — named, credited, differentiated | Naming competitors *builds* credibility |
| 6 | The wedge | Exporters pay first; importers arrive through verify links | The GTM insight |
| 7 | Unit economics | €300/consignment, ~72% gross margin (excl. sampling), $3,761 trade margin per container | Numbers, not adjectives |
| 8 | Traction | Consignments verified, exporters signed, hold rate vs corridor | Whatever is true. Never inflate |
| 9 | Corridor → category | Turmeric → Annex I/II commodities → FSVP/US → rule-pack licensing | Shows you know the ceiling |
| 10 | Moat | Method D, rule corpus, accreditation path, liability others avoid | Ranked honestly |
| 11 | Team + the gap | Name the gap: "we need a commercial lead and an accreditation advisor" | Honesty converts |
| 12 | Ask | €300k for 18 months: commercial hire, accreditation scoping, corridor #2 | Use of funds in months, not percentages |

### The three numbers to lead with

1. **20%** — border check frequency on Indian turmeric. The pain is mandatory.
2. **$3,761 vs €300** — your own trade margin vs the fee. Proves the fee is trivial against the risk it removes.
3. **€347k** — the whole India-origin turmeric market at 100% share. Say it before the investor does. It buys enormous credibility.

---

## 10. The eight questions you will be asked

| # | Question | Testing | Your answer |
|---|---|---|---|
| 1 | "You trade turmeric and verify it — why trust your verdict?" | Integrity | Published methodology, separate entity before first tenant, T0 never a CaaS revenue line, accreditation scoped. **Answer before they ask** |
| 2 | "VeriPura does this in six people. Why you?" | Differentiation | They explicitly sell "information, not decisions". You sell the decision and its defence |
| 3 | "Why won't osapiens or Trustwell bundle this?" | Moat | They will, for importers, at enterprise price. They will not adjudicate for a 5 MT exporter in Erode |
| 4 | "What is your TAM?" | Fund-return maths | €347k turmeric (India-origin), €2–5M SAM, €25–60M category — then the path. Never pretend it is bigger |
| 5 | "Why hasn't SGS or Eurofins done it?" | Whether it's real | They own labs, not software; they are your channel. Labs already license HealthLOQ — proof they buy rather than build |
| 6 | "What if Spices Board ships the free version?" | Regulatory risk | It already piloted one, but it covers farm-to-fork provenance, not lab-evidence adjudication, and has no verdict. Complementary; pursue SPICED subsidy as a channel |
| 7 | "Who is your best hire and who is missing?" | Team honesty | Say the gap out loud. Six students with exam seasons is real risk — name the mitigation (Deputy, buddy pairs, no deploys in exam weeks) |
| 8 | "What kills you?" | Self-awareness | Sample COA sold as lot proof; independence conflict; selling software to people who don't buy software. Show mitigations, not optimism |

---

## 11. What to cut from the current story

| Cut | Why |
|---|---|
| "Blockchain" as a headline | Reads as 2018. Say "tamper-evident anchoring" and move on |
| "End-to-end traceability" | Owned by osapiens/Trustwell; invites comparison you lose |
| "AI-powered compliance" | Every competitor says it; it also undermines your determinism claim |
| "We will convert every importer into a client" | An investor hears "no focus". Replace with the exporter-first mechanism |
| Big adjacent-scandal market numbers ($40B organic fraud) | Investors discount TAM-by-adjacent-scandal. Use corridor arithmetic |
| The Spices Board blockchain pilot | Mentioning the state's own build unprompted invites the substitute question. Have the answer ready; don't lead with it |

---

## 12. 90 days to become pitchable

| Week | Action | Proof produced |
|---|---|---|
| 1–2 | Read VeriPura, Atlas, COA Registry line by line. Write a one-page honest comparison | Differentiation memo |
| 2–4 | Build the **offline-verifiable evidence bundle** for one real lot | Demo artefact |
| 3–5 | Ship one consignment end to end with a sealed-sample record | First real verdict + hold/clear data |
| 4–8 | Sign one paying exporter at €300/consignment | €300 of revenue — the only number that changes the conversation |
| 6–8 | Publish methodology + rule pack v1 with hashes | Public reference page |
| 8–10 | Open SPICED EOI conversation (50% up to ₹10 lakh) | Non-dilutive funding path |
| 10–12 | Approach one strategic: NABL lab, CHA, or exporter association | Channel partner LOI |
| 12 | Pitch with: 1 paying exporter, 1 evidence bundle, 1 shipped lot, 1 partner | Angel-ready package |

**The gate:** do not pitch before you have a paying exporter and a demo-able bundle. A pitch without those two converts a "not yet" into a "no", and "no" is permanent with most funds.

---

## 13. Risks specific to this thesis

| # | Risk | Mitigation |
|---|---|---|
| P1 | **VeriPura or Atlas moves into adjudication** | They chose advisory deliberately; move fast on the rule-corpus moat and sign exporters before they notice the segment |
| P2 | **Patent freedom-to-operate** | VeriPura states "patent-pending". Do a basic FTO check before any public claim of novelty |
| P3 | **Spices Board ships the free layer** | Complementary positioning + SPICED subsidy as channel; never compete with the state on provenance |
| P4 | **Adjudication liability without accreditation** | Published methodology + insurance + ISO/IEC 17029 scoping; never phrase a verdict as a safety guarantee |
| P5 | **TAM kills the round** | Lead with the €347k number yourself; reframe to category + corridors |
| P6 | **Independence objection in due diligence** | OD-29 controls completed before the first paying tenant |

---

## 14. Decisions required

| ID | Decision | Proposed |
|---|---|---|
| **OD-30** | Positioning: adjudication layer, not traceability/compliance platform | Adopt the §5 sentence as the only approved external positioning; drop blockchain and "end-to-end traceability" from all material |
| **OD-31** | Offline-verifiable evidence bundle is a **v1 architecture requirement**, not a later feature | Build before any investor conversation; it is the demo and the defensibility argument |
| **OD-32** | Capital strategy | Pre-seed/angel + strategic + SPICED subsidy; no venture seed attempt before €300k ARR |

---

## 15. Sources

1. VeriPura — product, "Information, not decisions", 70+ agents, IOTA Rebased, patent-pending. https://veripura.com · https://veripura.com/core.html
2. Atlas Verified — launch (Sep 2025 organic; Mar 2026 platform), 176 tools, 30+ checks, FSMA importer liability. https://atlasverified.ai
3. COA Verification Registry — lab signing keys, byte integrity, Bitcoin anchoring, free verification. https://coaregistry.io
4. HealthLOQ — ZKP + blockchain COA authentication; deployed at Alkemist Labs and CAL Laboratories. https://www.alkemist.com/cofa-authentication/ · https://cal-laboratories.com/coa-verification/
5. Lab-Authenticity.org (CeBioLabs) — 30–40% of publicly available COAs in CBD reported fake. https://lab-authenticity.org/faq
6. UpBrains CoA Intelligence. https://www.upbrains.ai/solutions/coa-intelligence
7. osapiens — $120M Series B (Goldman Sachs Alternatives), $100M Series C (Decarbonization Partners / BlackRock–Temasek). https://osapiens.com
8. Trustwell — TPG Rise majority investment, Jan 2026; 2,200 companies; 27,000+ suppliers. https://www.tpg.com
9. Ideagen — acquisition of Authenticate + Safefood 360°, Jul 2025. https://www.ideagen.com
10. Traydstream — 250,000+ rules, 800+ document types, $350bn processed, $11M interim raise Aug 2025. https://traydstream.com
11. WaveBL ($37M disclosed); ICE essDOCS (70,000 companies, 60 banking groups).
12. IBM Food Trust retrenchment 2021–23 and TradeLens discontinuation — SSRN case analysis, Aug 2026; blockchain adoption literature.
13. Spices Board India + UNDP Accelerator Lab MoU (Apr 2021), GS1 India, e-Spice Bazaar; SPICED scheme guidelines (50% of digital traceability cost, max ₹10 lakh/exporter). https://www.indianspices.com
14. AgFunder Global AgriFoodTech Investment Report 2026 ($16.2B, upstream $9B); Fi-Compass "Rooted in Europe" (€3.5B, 526 deals, €2.0M median, −61.6% from peak); ThinkAg via BusinessLine (India $701M / 185 deals, 12% new); PitchBook Q2 2026 (107 agtech deals, 8-year low).

**Note:** figures marked `ASSUMPTION` are model inputs, not observations. Competitor capabilities are as published by the companies themselves and were not independently tested.
