# INVICTUS-CORE — MASTER DOCUMENT

**One file. Everything that is decided, built, measured and still open.**
Version 1.0 · 30 November 2026 · Prepared by AEGIS (AI Co-Founder) for Manohar MN (ELITE-MANU), Node 0
**Status:** internal master. This document is self-contained: it carries **no decision codes** and requires no other file to be read. Every commitment below is stated in plain language with its owner.

**Tags used on non-obvious claims:** `CODEX` decided · `ASSUMPTION` model input, not observed · `UNVERIFIED-REGULATORY` reasoned, not fetched.

---

## 0. The answer in six lines

1. **We are not a traceability platform and we do not sell testing.** The laboratory report, the Spices Board certificate and the 20% border check already exist and are mandatory.
2. **We sell the one thing that is missing: a decision that the evidence offered is sufficient for the claim made about a specific lot — and a bundle a third party can check years later.**
3. **The corridor is a beachhead, not a market.** The entire India-origin EU+UK turmeric market at 100% share is **~964 containers a year**. We print the container count and withhold a revenue total, because the only per-tonne price we hold is an unmeasured assumption. We say this before anyone else does.
4. **The payer is the exporter, because a hold costs them the buyer.** Importers arrive inbound through the verify link attached to cargo they already bought; importer acquisition cost tends to zero.
5. **The engine generalises through five objects, not through code.** Adding a product adds a claim vocabulary, rule packs and an issuer allow-list. The verdict table, bundle format and replay path never fork.
6. **The binding constraint is not engineering. It is the measured cost of a rejection.** Until that number materially exceeds the price of a verdict, the product has no economic engine.

---

## 1. The venture in one page

**Regime:** turmeric, HS 0910 30 00, India → UK / EU / Northern Ireland. Exporter of record is the Indian entity (IEC, AD Code, RCMC, GST LUT, FSSAI in hand).

**The gap.** Every consignment already carries an accredited analytical report and an official certificate. What cannot be proved downstream is that the document in hand is genuine, current, un-recycled, and describes *this* cargo — because the sample was never bound to the lot, and the decision was never bound to a rule version.

**Three consequences that drive everything:**

| # | Consequence | What it forces |
|---|---|---|
| 1 | **The buyer is defined by liability, not by budget.** The importer of record carries the legal responsibility for the food placed on the market. | The importer is the beneficiary and the distribution channel. |
| 2 | **The payer is defined by pain, not by liability.** An exporter feels a border hold in 48 hours; an importer feels it in a filing months later. | Sell to the exporter. Invert the obvious GTM. |
| 3 | **Turmeric is a proof, not a business.** ~964 containers exist per year on this corridor at 100% share. | The vertical list is frozen and short; the value is the reusable engine and the rule corpus. |

**Approved external positioning (one sentence, verbatim):**

> *We do not tell you whether your product is compliant. We tell you whether your evidence is sufficient for the claim you are making, against the rule version in force on that date — and we give the buyer a bundle they can check without trusting our key.*

**Approved verdict string (the only sentence a verdict page may print as its claim):**

> *Submitted evidence is consistent with rule set `<hash>` effective `<date>` for destination `<regime>` as evaluated on `<UTC timestamp>`, for the analytes tested.*

---

## 2. The regulated fact pattern

| Regime | Requirement | Frequency | Tag |
|---|---|---|---|
| **EU** — Implementing Reg. (EU) 2019/1793, Annex II (consolidated 30 Jun 2026) | Turmeric (0910 30 00) from India: official certificate **plus** accredited analytical report with every consignment | **20%** identity & physical checks, pesticide residues | `CODEX` |
| **EU** — Implementing Reg. (EU) 2026/1206 (Jun 2026) | Combined dried-spice entry split by commodity and CN code; cinnamon moved Annex II → Annex I; the chilli aflatoxin entry was deleted | Turmeric unchanged: Annex II, 20% | `UNVERIFIED-REGULATORY` — re-read before each contract |
| **UK** — Official Controls (High-Risk NANOO) Regs 2025, in force 1 Jan 2026 | Turmeric on Schedule 2: analytical report for pesticide residues **and** ethylene oxide; Official Certificate issued only on a cleared report | **20%** at BCPs | `CODEX` |
| **UK — India CETA** (section 42 advice, Jun 2026) | Tariffs fall; official controls remain, risk-based and dynamic | Unchanged | `CODEX` |
| **US — FSVP** (21 CFR Part 1, Subpart L) | The importer must hold and document its own hazard analysis and verification records | Every entry | `UNVERIFIED-REGULATORY` — confirm with counsel |

**Commercial reading.** The certificate is produced by the state, in India. Therefore: we cannot sell certification; we can sell proof that the certificate is real, current and about *this* lot; and because the rules moved three times in 2026, whoever maintains authoritative rule packs fastest owns the corridor. That is recurring value, not a transaction.

---

## 3. What we sell, precisely

**The question we answer:** *is the evidence offered adequate to support the claim being made about this lot, given the evidence class, the sampling plan and the custody chain?*

Every competitor answers a different question — "does this product pass?" or "how risky is this supplier?". The difference is one field: **evidence scope**.

| Our object | What it asserts | The failure it prevents |
|---|---|---|
| Evidence of scope `SAMPLE` | These numbers describe a sample, drawn under a recorded plan, sealed, with custody | A clean 500 g sample presented as lot proof |
| Evidence of scope `LOT` | These numbers describe this lot, under a sampler independent of the testing lab | The circularity that voids a release |
| Evidence of scope `PROCESS` / `SYSTEM` | These numbers describe a process or a management system | A plant audit quoted as a cargo result |
| Verdict | Outcome + reason codes + rule hash + bundle hash, append-only | An opinion that cannot be re-derived later |

**What we do not sell, in any language:** certification, testing, safety, traceability, blockchain, risk scores, document extraction, "end-to-end".

**Banned vocabulary** (a `grep` over every outbound artefact must return zero): safe · certified · certified compliant · approved · guaranteed · zero-ETO · tamper-proof · Zero-Rejection · escrow · 100% · bank-grade · Trojan Horse · Whale · first · only · unique · nobody · no one in India · unoccupied · white space · end-to-end · blockchain (as a headline) · deterministic (external, until replay is byte-for-byte).

---

## 4. Architecture

*A one-page interactive 2D model of this section ships as `visual/INVICTUS_2D_OPERATING_MODEL.html` — it is a picture of this text, not a separate source.*

### 4.1 Zones and repositories

| Zone | Repo | Holds | Forbids |
|---|---|---|---|
| **R — Root Control** | `invictus-node0` | Identity vault (SUP-/BUY-/CHA- tokens), signed rule packs, kill switch, hardware release policy, WORM raw custody, Node 6 bank enclave | Unredacted cross-zone export |
| **L — Discovery & KYB** | `invictus-left` | Real legal names, UBOs, tax/customs IDs, registry and sanctions screening, `CounterpartyAssertion` | Any price, quote, margin, L/C amount — **except published aggregate customs statistics (HMRC/Eurostat), which are permitted** |
| **C — Compliance & Deal Graph** | `invictus-right` | Tokens only, prices, redacted COA derivatives, verdicts, deal state, AD Code, LEO, timers | Counterparty names, UBOs, emails, phones, tax/customs IDs — **own-entity identity (Invictus, its CHA, its bank) is permitted** |
| **Shared Core** | `invictus-contracts` | Pydantic v2 schemas with mandatory `tenant_id`, rules engine, allow-list redaction, CI golden + canary suite | Secrets, keys, live deal data |

**Named partition exception.** A SWIFT MT700 carries operative legal names and cannot be tokenised. It is parsed only in the Node 0 enclave; only `{amount, currency, expiry, terms, discrepancies}` enters Zone C. One exception, written down, not an unstated breach of the boundary.

### 4.2 The five objects (the generalisation spine)

| Object | Invariant fields | Why it may never fork |
|---|---|---|
| **Subject** | `lot_id` never reused, declared custody chain, quantity, origin | Every downstream claim attaches to a lot; a vertical-local subject breaks replay |
| **Claim** | controlled vocabulary id, asserted value, unit, comparator, subject ref | "Lead ≤ x" and "Salmonella absent in 25 g" are the same shape |
| **Evidence** | artefact hash, issuer id, accreditation ref, **scope** ∈ {SAMPLE, LOT, PROCESS, SYSTEM}, validity window, custody chain | Scope is why one engine serves spices, excipients and textiles |
| **RulePack** | keyed by (product class × destination regime × document class), semantic version, content hash, effective-from/to, signer, statutory-or-policy marker | The evaluator's only input of limits |
| **Verdict** | outcome (PASS / HOLD / FAIL / BLOCKED), reason codes, rule hash + effective date, bundle hash, UTC timestamp, append-only | The output; replayable only if the other four are immutable |

**The compiler statement, for technical audiences:** adding a product category touches no engine code. It adds three data artefacts — a claim vocabulary, rule packs, and an issuer allow-list. The engine, verdict table, bundle format and replay path are unchanged. If a second vertical needs a change to any of those four, that is a P0 architecture defect, declared in the room rather than discovered in month nine.

### 4.3 The pipeline

```
issuers (lab · sampler · Spices Board · processor · CHA)
   │  artefact bytes
   ▼
INTAKE GATE ── hash → WORM Object Lock (compliance mode) → tokenised derivative (byte-identical numerics, automated diff test)
   │
   ▼
EXTRACTION ── values + method + method version recorded in the bundle
   │
   ▼
EVALUATOR ── rule pack (version, hash, effective dates, signer) over Subject + Claim + Evidence; Decimal only; no wall clock, no locale, no live rule lookup
   │
   ▼
VERDICT ── outcome + reason codes (STATUTORY vs POLICY) + rule hash + bundle hash; append-only
   │
   ├──► BUNDLE  pdf + json + hash manifest + signature + RFC 3161 timestamp anchor + published verification key
   └──► /verify/<token>  no login, no account, no dependency on our servers
```

### 4.4 What the bundle must contain

| Component | Why it exists |
|---|---|
| Extracted values **and** the extraction method + version | Replay must cover extraction, not only evaluation |
| Rule pack hash, version, effective date, signer | A verdict is meaningful only against a dated rule |
| Hash manifest over every artefact (report bytes, seal record, photographs) | Proves the inputs, not just the conclusion |
| Signature over the manifest, with the verification key published | A stranger can verify without our servers; the key is still ours — say so |
| RFC 3161 timestamp anchor | Proves existence at a time, independent of us |
| Sampler identity + sealing record + custody chain | The physical link that makes the verdict about the lot |
| Related-party disclosure string | Names the trading entity when a lot touches it |

**Claim discipline:** "without our servers", never "without trusting us". The verifier trusts the published key; that is unavoidable and must be stated.

### 4.5 The eight invariants

1. **AI assists, code verifies, evidence proves, humans release.**
2. **Fail closed.** Missing, unverified, expired, conflicting, unsigned or ambiguous ⇒ `HOLD` or `BLOCKED`. Never `PASS`.
3. **One verdict per condition.** Any disagreement between two documents, schemas or services is a P0 defect that halts the merge.
4. **Partition integrity.** Counterparty identity never enters Zone C; price never enters Zone L. A leak is a quarantine and a security incident.
5. **Single source of limits.** Every threshold, fee, percentage and borderline floor lives in a signed, effective-dated rule pack — never in prose, prompts, docs or constants.
6. **No bypass.** Own-book trades and paying tenants execute the same gate, engine, packs and verdict table.
7. **`BLOCKED` is terminal.** No override, no re-sign. A new sample or new rule version creates a new append-only record; prior verdicts are never mutated.
8. **Borderline lab results are never human-overridden.** Only a fresh accredited re-test on a newly sealed sample clears them.

---

## 5. Authority and separation

| Role | Holder | May | May never |
|---|---|---|---|
| **Node 0** | Manohar MN | Sign rule packs, name the Deputy, issue releases, hold the token map, pull the kill switch | Move money or release title documents alone |
| **Deputy** | Sayed Abdul Rahman | Co-sign releases (money out R1, title documents R2), clear a kill switch with Node 0 after root-cause sign-off | Hold the identity vault or ledger signing keys |
| **AEGIS** (AI) | this agent | Draft, audit, specify, write tests, refuse a non-compliant instruction, challenge by default | Sign a rule pack, issue or alter a verdict, clear a sanctions hit or a HOLD, release funds or documents, touch the vault, pull the kill switch, merge its own PR |
| **Contracts maintainer** | Trisha JM | Maintain `invictus-contracts`, schemas, ledger chain, CI golden suite | Final release signature |
| **Any squad member** | — | **Pull** the kill switch with zero friction | Clear it |

**Two structural consequences, stated as rules:**

- **Related-party rule.** Once a paying tenant exists, the compliance entity never adjudicates a lot the trading book owns. During the pilot, verdicts are issued on third-party lots only; every bundle prints the disclosure.
- **Rule signing separation.** Manohar signs rule packs; he does not issue verdicts. AEGIS drafts packs; it never signs them.

---

## 6. The squad

| Person | Node | Zone | Owns | Boundary |
|---|---|---|---|---|
| **Manohar MN** | 0 | R | Commercial close, exporter of record, rule-pack signature, releases, token map | Only person who sees both real names and prices; nothing moves on his signature alone |
| **AEGIS** | — | R (read-only) | Drafts, audits, claim wording, decision log, daily operating list | No signatures, no verdicts, no live payloads |
| **Sayed Abdul Rahman** | 6 | C | Timers (L/C expiry, 21-day presentation, cut-offs), LEO tracking, `/verify/` page | Cannot move money or title documents |
| **Trisha JM** | 2 | C | Append-only ledger, COA trap tests, `invictus-contracts` | Never sees real buyer names |
| **Rakshith Sindhe E** | 5 | C | NABL pre-check reading, 117-pesticide panel, ETO, aflatoxin, Sudan dyes, rule checks | A failed check is a HOLD; tests are never edited to pass |
| **Bhavana S Yadgir** | L1/L2 | L | Buyer discovery, outreach, samples and document tracker | Names and ports only — no prices beside names, no PI/CI |
| **Thanushree M N** | 3 | L | Lead intake, provenance record per fact | Zero prices in Zone L |
| **Pareekshith** | 1/4 | L | Dedupe, Companies House, VIES/EORI, sanctions, signed screening note, suppression list | Blind to unit pricing and lab COAs |

---

## 7. The operating relay — eight stages, five gates

| # | Stage | Gate | Owner | Paper produced |
|---|---|---|---|---|
| 1 | **Get ready** — exporter of record, IEC, AD code, GST LUT, FSSAI, Spices Board CRES; lock 2 processors + 1 accredited lab | G0/G1 | Manohar, AEGIS | IEC, AD Code, LUT, CRES, FSSAI |
| 2 | **Find buyers** — TDB (3+ shipments/12 mo, HS 0910 30 30/20), SSA (UK), ESA (EU), CBI, RASFF; 60–150 repeat buyers | G0 | Bhavana, Thanushree | Lead sheet: names, ports, counts — no prices |
| 3 | **Screen them** — dedupe, registry, VAT, EORI, sanctions; redaction emits `BUY-014` into Zone C | pre-sample | Pareekshith, Trisha | Signed screening note, opt-out list, token |
| 4 | **Sample** — accredited pre-check panel (117 pesticides, ETO, aflatoxin, Sudan I–IV) then courier sample | G2 | Rakshith, Manohar | Pre-check report, courier and customs receipt |
| 5 | **Agree the deal** — quote, PI, contract on the payment ladder; L/C terms reviewed *before* production | G3 (D18) | Manohar, Sayed | PI, contract, L/C review |
| 6 | **Make and test** — produce the lot, intimate Spices Board (ESS), independent officer samples and seals, mandatory panel runs | legal | Rakshith, Spices Board | Analytical report, Official Certificate |
| 7 | **Clear and ship** — pack, shipping bill (AD code), LEO, on-board BL; importer files CHED in TRACES | G4 pre | Sayed, CHA, Manohar | Shipping bill, LEO, on-board BL, CHED |
| 8 | **Get paid** — present a clean set inside 21 days; dual release signs R1 and R2; publish `/verify/` | G4 sign | Manohar + Deputy | Bank set, e-BRC, verify page |

**Payment ladder (values live in the rule pack, never in prose):** order #1 100% advance · orders #2–3 under the threshold 50% advance + 50% against scanned on-board BL with ECGC cover · standard container irrevocable L/C at sight.

**Gate conditions, one line each:**

| Gate | When | Condition |
|---|---|---|
| **G0** | Day 1 outreach | Access, NDA, MFA, opt-out policy and suppression list live; copy passes the banned-word check |
| **G1** | Day 7 | Lab accreditation valid for the panel; turmeric rule pack drafted; `tenant_id` enforced; CRES registered |
| **G2** | Before samples | Destination sample/courier rules checked; sample tied to batch and proof record |
| **G3** | Order lock | Signed rules live; checker passes on the lab report; intake gate and WORM vault working; CI green |
| **G4** | Before release | Deputy named with hardware keys; kill switch tested; L/C, 21-day and LEO timers set; zero open HOLD/BLOCKED |

**Definition of done for the first order:** *shipped* — LEO + on-board BL + documents presented. Ocean transit is outside the 30 days.

---

## 8. Market arithmetic

### 8.1 The ceiling (the paragraph that must never be skipped)

| Basis | Tonnage | Containers @ 18 t |
|---|---|---|
| EU + UK, all origins | 21,606 t | ~1,200 |
| **EU + UK, India-origin** (12,640 + 4,710) | **17,350 t** | **~964** |

The regime applies to India-origin goods, so India-origin is the denominator. **The whole corridor at 100% share is ~964 containers a year, and that is the only number in this section we can defend.**

No revenue total is printed anywhere in this document. The only per-tonne price we hold is a published first-mile EUDR figure borrowed as an anchor; it is not measured willingness-to-pay for MRL adjudication, and at this container size it implies a fee about **20% above our own list price**. A ceiling built on it would overstate what the price list can extract from the entire market, by the same order of error already corrected once. The ceiling therefore stays a formula — tonnage × anchor — until the anchor is measured or the rule pack fixes a price.

### 8.2 Volume and value inputs

| Metric | Value | Source |
|---|---|---|
| EU spice imports (2023) | 339,800 t; turmeric 16,000 t, **79% India** | Eurostat |
| Europe spices & herbs (2024) | 676,000 t; 399,000 t from developing countries | CBI |
| UK spice imports (2024) | 77,000 t; India 23,500 t | CBI |
| UK turmeric imports (2025) | 5,606 t; India 84% | GTAIC |
| Netherlands turmeric imports (2025) | 7,306 t | GTAIC |
| Global turmeric exports (2024) | India holds 66% of world export value | Spices Board / PIB |

Import *value* is not an input to any calculation, and the monetary columns of the source tables are withheld here on purpose: quantities and shares are the evidence, while the money in them is other people's prices. The fee is per consignment; the ceiling is per tonne.

### 8.3 Layers

| Layer | Basis | Status |
|---|---|---|
| Turmeric EU+UK, India-origin, 100% share | 17,350 t; ~964 containers | **Counted, not priced** — price basis unmeasured |
| SAM — Indian high-risk foods into EU+UK (Annex I/II universe) | 100k–250k t `ASSUMPTION` | A multiple of the above; no amount printed |
| TAM — regulated agri-food evidence verification, EU+UK+US | 10–20× SAM `ASSUMPTION` | A multiple of SAM; no amount printed |
| SOM — 24 months, realistic | verdict count, not a currency figure | **Open** — depends on the measured cost of a rejection |

**Presentation rule:** never show a total that mixes trading gross margin with recurring verification revenue as "ARR". Two tables, always. And never show a currency total whose only input is an assumption: state the multiplier and the unit, and let the rule pack hold the price.

---

## 9. Unit economics and price

Basis: one 18 t container. Every monetary input below is an `ASSUMPTION`: none is measured, so none is printed. They are named so they can be argued about, and replaced by invoices when invoices exist.

| Line | Basis | Status |
|---|---|---|
| Cargo value | 18 t × per-tonne export price | `ASSUMPTION` — published unit value, not our contract price |
| Trading gross margin | 6–10% of cargo value | `ASSUMPTION` for margin |
| Verification fee at list price | fixed per consignment in the rule pack | `ASSUMPTION` — no willingness-to-pay test exists |
| Fee as a share of cargo | ≈0.6% at 18 t, ≈2.2% at 5 t | Derived; a ratio, so it holds at any price |
| Cost to serve (coordination + review) | ~3 hours at loaded cost | `ASSUMPTION` |
| Contribution **before** sampling | roughly 70% of the fee | An upper bound, not a plan |
| Independent sampling (allow-listed sampler + courier) | fixed range per lot | `ASSUMPTION` — no quote held; now a v1 requirement |
| **Contribution after sampling** | **negative at the low end of the range, positive at the high end** | **The honest single line** |
| Border-hold cost avoided | per sampled container, at 20% frequency | `ASSUMPTION` — **the open number, unmeasured** |

**Small-exporter reality:** the fee is fixed and the cargo is not. At 5 t the same fee is **2.2% of cargo**; at a full 18 t container it is 0.6%. Quote the percentage only at container size, and quote it as a ratio, never as an amount.

**A single unresolved trade-off:** sampling is either **passed through at cost** (preserves the margin and the one-call approval property) or **absorbed in the fee** (negative contribution at both volume tiers and a two-call sale). This must be chosen before the first invoice.

**Price architecture.** Amounts live in the signed rule pack only — Invariant 5 forbids them in prose, and this page is prose.

| Product | Unit | Price basis |
|---|---|---|
| Verify — single consignment | per consignment | list price; first 3 free for pilot exporters |
| Verify — volume | per consignment | two discount tiers at 50+/yr and 200+/yr |
| Pre-shipment sample check | per sample | list price — `SAMPLE` scope only |
| Importer assurance | per month | per supplier-category, with a tiered band up to 5 |
| Brand / retailer | per month | custom packs + SLA |
| Bank / insurer check | per check | year 2+ |
| Onboarding | one-off | list price |
| Verify page view | — | **Free forever** — it is the distribution channel |

**To restore any amount:** read it from the signed rule pack, or from a measured invoice. Nothing on this page may be quoted as a price.

---

## 10. Go-to-market

**Inversion:** sell to the exporter, acquire the importer for free.

| Reason | Evidence |
|---|---|
| Trust asymmetry | An importer will not outsource a judgement about a nine-year supplier to an unaccredited startup in month one |
| Sales cost | 700+ European importers need inside sales; six part-time people cannot cover it. Exporters cluster in Erode, Salem, Nizamabad and are reachable in person |
| Cycle length | A monthly importer subscription passes PO, supplier approval and security review: 60–120 days. An exporter decides in one call because the alternative is a border hold he can price himself |
| Compounding | Every verified consignment ships with `/verify/<token>` to the buyer. The importer is not sold to; the importer receives proof attached to cargo already bought |

**Three lanes, ranked by odds:**

| Lane | Motion | Odds (30 days) |
|---|---|---|
| A — targeted cold | 60–150 named repeat buyers from TDB/SSA/ESA, company addresses only | with B: **~42%** |
| B — warm | SSA/ESA member intros, Spices Board meets, lab and CHA referrals | as above |
| C — supplier CaaS | two processors as design partners; they must pass the same Annex II panel | fastest revenue |

**Never:** cold bulk WhatsApp (policy, and it invites the ban), personal mobiles, prices beside names in Zone L.

---

## 11. Competitive ground

### 11.1 Four rings

| Ring | Who | What it means for us |
|---|---|---|
| **A — direct** | VeriPura (Estonia/Thailand, ~80% of intake+verify), Atlas Verified (US, ~70% of the importer file), COA Verification Registry (~60% of document integrity), HealthLOQ (lab-side signatures), UpBrains (COA comparison) | Two of these must be read line by line before any investor call. Both explicitly sell "information, not decisions". |
| **B — incumbent platforms** | osapiens (unicorn, EUDR/ESG, 850+ customers), Trustwell/FoodLogiQ (TPG majority, 2,200 companies), Ideagen (Authenticate + Safefood 360°), Traydstream (250k rules, large-book document checking), WaveBL/essDOCS (document rails) | They bundle for enterprise importers, not for a 5 t exporter in Erode. Some are channels, not rivals. |
| **C — authenticity layer** | COA Registry, HealthLOQ, Lab-Authenticity | Document integrity is commoditised. Differentiation cannot be the anchoring; it must be adjudication plus lot binding. |
| **D — substitutes** | Spices Board + UNDP + GS1 India provenance pilot; SPICED subsidy (50% of digital traceability cost, capped per exporter) | The state's build covers provenance, not lab-evidence adjudication. The subsidy is a channel that pays our customer to adopt. |

### 11.2 The Indian field (surveyed directly)

| Company | What it ships | Overlap `ASSUMPTION` |
|---|---|---|
| automaxis / FDP Connect | Export docs, DGFT, HSN-keyed compliance, expiring validity clocks, UCP 600 discrepancy checks, 9 portals | 80–90% |
| Liquidmind AI | Buyer discovery, vetting, TariffIQ, rules for 190+ countries with sources, document audit | 75–85% |
| NADIS Export | Per-batch BLOCKED/REVIEW/READY, QR SPS certificates, APEDA + ICEGATE, 2 patents | 70–80% |
| Cerulea AgroTrace | Turmeric + mango on one engine, MRL scorecard, "crops as data, not code" | 70–80% on turmeric |
| TradeVeriq | Document verification, "2 AI + 1 expert" | 60–70% |
| Vistacrop VistaTrace | Per-shipment MRL status, stuffing-readiness gating | 65–75% |
| TraceX | Enterprise traceability, high minimum licence, modest revenue after five years | 55–65% |
| NIRYAT, Growcoms, LEXI, ExportGenie, Sarvatgc | Post-shipment compliance, spice supply chain, document drafting, freight docs | 35–60% |

**Reading:** the document layer is commoditising fast. The verdict layer is nascent but not empty — three-state outcomes, AI-plus-expert adjudication and pass/fail scorecards all ship today. What none of them publishes is a verdict that can be **re-derived years later against the rule version in force on the decision date**, with the evidence **bound to a sealed sample**. That is the ground we hold; it is narrower and harder than any "first" claim, which is why no first-mover claim is made anywhere.

### 11.3 The four claims that survive contact

| # | Claim | Why it is hard to copy |
|---|---|---|
| 1 | **The verdict is replayable** — byte-identical, years later, offline, from the dated rule pack | Forces immutable hashed packs, a pure evaluator and a versioned decision function; dashboards cannot do it |
| 2 | **Adjudication is of evidence sufficiency, not product compliance** | Requires scope, issuer, accreditation and custody in the evidence object, plus a sampling rule authored by someone with standing |
| 3 | **Verification is counterparty-independent and offline** | Public key, published manifest, bundle that degrades gracefully — not "our platform says fine" |
| 4 | **Structural neutrality** — paid per verdict, not a party to the trade, methodology and pack history public | Costs the easiest early revenue; trader-and-platform competitors cannot make it |

**Why funded players will not follow quickly:** adjudication transfers liability to the adjudicator; per-document pricing has no incentive to fail 3% of submissions; and their customers are importers, ours start with exporters.

**Why we might still lose:** adjudication without accreditation, insurance, published methodology and independence is an opinion with a hash. All four are conditions, not extras.

---

## 12. Independence and trust safeguards

| Safeguard | Content |
|---|---|
| **Sampling independence** | An allow-listed sampler or accredited surveyor draws and seals every lot sample used for a `LOT` verdict, under a recorded plan and custody chain. We never seal our own lot samples. A lab may sample only if it is not the testing lab for that lot |
| **No refund on HOLD** | The fee is never conditional on the outcome |
| **Verdict immutability** | No amendment path; a new sample or a new rule version produces a new record |
| **Published hold rates** | By exporter cohort, denominator included |
| **Free replay for importers** | Any importer may replay any verdict, free, forever |
| **Statutory vs policy split** | Every reason code is either `STATUTORY` (with a citation) or `POLICY` (with a named author and a published basis). "A three-bag sample cannot release an eighteen-tonne lot" is **our policy**, not a statute, and the page says so |
| **Separate entity** | The compliance entity is legally distinct from the trading book before the first paying tenant; ISO/IEC 17029 scoped for year 2 |
| **Published methodology** | Rule packs, verdict table and claim string public, with version history |

Absent these, the first paying tenant makes us an issuer-paid ratings agency and the independence argument fails.

---

## 13. Where the work stands

### Done

| Item | State |
|---|---|
| Canonical specification and document audit | v6.2 confirmed as the only spec; the v5.1 line archived as narrative with three recorded defects (five-commodity launch set, fund release, "zero-rejection" claims); neither file may leave the building |
| Decision register | 46 decisions recorded, 8 ratified for the pilot, 32 proposals awaiting signature, 6 open; 10 ids permanently reserved; 4 documents retired; phantom ids recorded as never issued |
| Market model | ceiling restated on the India-origin basis (964 containers; no revenue total printed), unit economics as relations, 24-month build, KPI set, six revenue lines |
| Competitive survey | 12 Indian players measured; four global rings mapped; fundability scored 4.7/10 with the TAM and team gaps named |
| Position statement | adjudication of evidence sufficiency; first-mover claim retired as falsified; 22 banned terms; approved claim string |
| Generalisation spine | five objects, four scopes, frozen vertical sequence (turmeric → chilli → sesame + one non-food design partner) |
| External review adjudication | 21 findings: 11 accepted, 5 accepted-modified, 2 referred back, 3 rejected with evidence; arithmetic cascaded across three documents; FSVP citation corrected; sampling independence, issuer-pays safeguards, statutory/policy split and the bundle trust model written into the register |

### Now (this week)

| # | Action | Owner | Exit test |
|---|---|---|---|
| 1 | Sign the 15 decisions listed in §15 | Node 0 | Register moves from PROPOSAL to RATIFIED |
| 2 | Choose pass-through vs absorbed sampling | Node 0 | One number in the rule pack; one price on the site |
| 3 | Chilli re-check (aflatoxin entry deleted in 2026) before confirming the second vertical | AEGIS | Written answer with citation |
| 4 | Adopt the corrected claim string in `AEGIS.md` and every template | AEGIS | `grep` returns zero banned hits |

### Next (30–90 days)

| # | Action | Owner | Exit test |
|---|---|---|---|
| 5 | `invictus-contracts` v1 scaffold: five objects, four scopes, `tenant_id` on every model, one verdict table in Decimal | Trisha + AEGIS | CI golden + canary green |
| 6 | Intake Gate spec and build: hash → WORM lock → tokenised derivative, with the automated numeric-preservation diff test | Manohar + Node 5 | One real lab report through end to end |
| 7 | Bundle spec: manifest, signature, published key, RFC 3161 anchor, extraction method + version | AEGIS | A stranger verifies one bundle offline |
| 8 | Sampler allow-list + sealing protocol | Node 5 | Two named samplers, one sealed lot |
| 9 | Ship one container with a sealed-sample record | Manohar | LEO + on-board BL + first real verdict |
| 10 | Sign one paying exporter at list price | Manohar | First recurring revenue, invoiced |
| 11 | Publish methodology + rule pack v1 with hashes | AEGIS | Public page live |
| 12 | Open the SPICED subsidy conversation | Manohar | Named contact, EOI mechanics |
| 13 | Dangerous-document sweep: no deck, email or page ships without the banned-word check | AEGIS | Zero hits on the outbound pack |

### Explicitly not yet

Multi-tenant CaaS · a fourth food vertical · a second non-food vertical · blockchain anywhere external · fund custody of any kind · paid SLAs · building against buyer-level tonnage data before a named licensed dataset is bought · any venture-seed conversation before the ARR trigger in the rule pack.

---

## 14. Risk register

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| 1 | Sample report sold as lot proof | Loss of credibility with the only buyers who matter | Independent sampler, seal numbers in the hash, SAMPLE vs LOT vocabulary, claim string |
| 2 | Corridor ceiling reached (~964 containers) | Growth stalls at month 18 | Multi-commodity by month 12; FSVP by month 18 |
| 3 | Independence objection | Enterprise deals blocked | §12 safeguards before the first paying tenant |
| 4 | Holds persist despite paperwork | Product blamed for regulatory randomness | Publish hold-rate deltas against a baseline, never absolute outcomes |
| 5 | Unsecured 50%-on-BL terms | Bad debt on the first order | 100% advance on order #1; ECGC cover thereafter |
| 6 | Exam-season capacity loss | Plane freezes mid-shipment | Deputy named; buddy pairs; no deployments in exam weeks |
| 7 | Regulatory misstatement in outreach | Legal exposure | Approved claim string only; CI check on outbound copy |
| 8 | A lab productises scope-bound verification | Wedge gone, because the lab holds the issuer key | Watch labs, not software companies; own the rule corpus and the verdict artefact |
| 9 | Competitor bundles labs + software | Price compression | Own the corpus and rule-pack velocity, not the lab |
| 10 | Manohar is the only signer and only closer | Single point of failure | Deputy + hardware keys before the first release |

**The stop condition, stated once:** if the measured cost of one destination rejection does not materially exceed the price of a verdict, the product has no economic engine and no architecture work fixes it. Measure it before authoring the second vertical's rule pack.

---

## 15. Open, awaiting signature

Fifteen items. Each is a one-signature change now and a rewrite later. Plain language, no codes.

| # | Decision | Proposed | Blocks |
|---|---|---|---|
| 1 | Named Deputy | Sayed Abdul Rahman — already holds timers and release support, holds neither vault nor ledger keys | Gate G4 |
| 2 | Payment ladder | 100% advance on #1; 50/50 with ECGC on #2–3; L/C at sight at standard container | Any PI |
| 3 | Rule-type dimension | Pesticide MRL, contaminant ML, unauthorised substance, microbiological criterion, customer spec — each with comparator, citation and claim string | Engine v1 |
| 4 | Sample vs lot token classes | Two namespaces, two claim strings; sample pages must say "indicative pre-qualification only — not a lot release" | Outreach copy |
| 5 | Zone boundary exemptions | Own-entity identity allowed in Zone C; published aggregate customs statistics allowed in Zone L; MT700 in Zone R with a five-field summary into C | Lint, intake gate |
| 6 | Missing lifecycle states | Withdrawn, cancelled, disputed, partially shipped, settled → recall/refund, with actor and dual-control flags | State machine v1 |
| 7 | Customer sequencing | Exporter-first; importers inbound through the verify link | All GTM |
| 8 | Pricing architecture | Per consignment at list price; two volume tiers; per supplier-category to importers; page view free forever. **Amounts in the rule pack, never in prose** | First invoice |
| 9 | Independence structure | Published methodology + separate entity before the first paying tenant; accreditation scoped for year 2 | Enterprise, bank line |
| 10 | External positioning | Adjudication layer only; drop blockchain and end-to-end traceability | Every artefact |
| 11 | Offline-verifiable bundle | v1 requirement, not a later feature; prerequisite for the first investor conversation | Intake gate scope |
| 12 | Capital strategy | Pre-seed/angel round sized in the raise document, plus strategic and the SPICED subsidy; no venture seed before the ARR trigger | Fundraise |
| 13 | Sampling independence | Allow-listed independent sampler seals every `LOT` sample; we never seal our own | Intake gate v1 |
| 14 | Bundle trust model and claim string | "Without our servers" replaces "without trusting us"; published key; RFC 3161 anchor; extraction method in the bundle; "deterministic" barred externally | Bundle template, all copy |
| 15 | Issuer-pays safeguards | No refund on HOLD; immutable verdict; published hold rates; free importer replay — all four, none optional | CaaS terms, verify page |

**One binary, and it is the most consequential:** sampling **passed through at cost** (margin preserved, one-call sale) or **absorbed in the fee** (0–31% contribution, two-call sale). Choose before the first invoice.

---

## 16. Fact base

| Claim | Status |
|---|---|
| Turmeric (0910 30 00) from India is Annex II, 20% checks, official certificate + analytical report | `CODEX` — re-read the consolidated text before each contract |
| UK Schedule 2 from 1 Jan 2026 requires pesticides + ETO, 20% BCP checks | `CODEX` |
| Chilli aflatoxin entry deleted; cinnamon moved to Annex I in 2026 | `UNVERIFIED-REGULATORY` — re-check before the second vertical |
| FSVP is 21 CFR Part 1, Subpart L (Part 117 is preventive controls) | `UNVERIFIED-REGULATORY` — reasoned from CFR structure |
| 17,350 t India-origin, ~964 containers | `CODEX` from published import statistics. The revenue ceiling is tonnage × an unmeasured anchor, so no total is printed |
| Fee, cargo value and trade margin per container | **Withheld on purpose.** Arithmetic only, on `ASSUMPTION` inputs; any amount lives in the signed rule pack |
| Twelve Indian competitors, overlap percentages | Surveyed from public material; overlap is `ASSUMPTION` |
| VeriPura / Atlas "information, not decisions" positioning | Quoted from their published material |
| Cost of one rejection on this corridor | **Not measured. This is the open number.** |
| False-positive hold rate | **Unknown before the pilot; any figure today is invented.** |

---

## 17. Glossary

| Term | Meaning |
|---|---|
| **Annex II** | EU list of goods requiring an official certificate and analytical results, with a stated border-check frequency |
| **CRES / RCMC** | Spices Board exporter registration, required before ESS sampling |
| **ESS** | Spices Board Export Support System — intimation and sampling |
| **TRACES / CHED** | EU portal and entry document the importer files |
| **AD Code / LEO** | Bank-to-port link; Customs Let Export Order |
| **e-BRC** | Electronic Bank Realisation Certificate |
| **WORM** | Write-once storage with compliance-mode object lock |
| **Bundle** | The offline-verifiable artefact: PDF + JSON + manifest + signature + timestamp anchor |
| **Scope** | What a piece of evidence is evidence *of*: sample, lot, process or system |
| **Rule pack** | Signed, hashed, effective-dated set of limits for a product × regime × document class |
| **CaaS** | Compliance-as-a-service: the per-verdict product sold to exporters and importers |
