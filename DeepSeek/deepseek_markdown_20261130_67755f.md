# INVICTUS-CORE — COMPETITIVE ANALYSIS & CONTINUITY BRIEF v1.3
**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data
**Prepared by:** AEGIS (AI Chief of Staff) · **For:** Manohar MN (ELITE-MANU), Node 0
**Date:** 30 November 2026
**Supersedes:** Continuity Brief v1.2
**Purpose:** Full-stack agri-trade competitive research + updated working brief.

---

# PART I — COMPETITIVE ANALYSIS: FULL-STACK AGRI EXPORT AUTOMATION

## 1. Executive finding

**Direct answer:** No single company does the exact full-stack you describe — supplier discovery (Spices Board scraping) + buyer discovery (CBI/Dollar Business) + CHA/shipping integration + deterministic compliance adjudication + importer-conversion SaaS — in one integrated product. But the component slices are being built by several funded players, and **Agrify.AI is closer to your full-stack vision than your research suggests.**

**Your real uniqueness is not "end-to-end automation."** It is the combination of:
1. **Deterministic, rule-hash-cited adjudication** with an offline-verifiable bundle.
2. **Lot-bound evidence** (seal, sampler, timestamp in hash).
3. **The importer-conversion flywheel** (export one lot → importer experiences the bundle → importer becomes a CaaS tenant).

The scraping, CHA lists, shipping-line data, embassy data are **inputs**, not moats.

---

## 2. Player-by-player competitive map

### 2.1 The full-stack agri-trade platforms

| Company | Base | What they cover | What they miss vs. you | Stage / Funding |
|---|---|---|---|---|
| **Wikifarmer** | Greece | "Operating system for agricultural trade" — AI price discovery, buyer-supplier matching, negotiation, logistics, payments, financing. Explicitly building full lifecycle | **No compliance adjudication.** No signed rule packs. No lot-bound evidence. No offline-verifiable verdict. | ~$18M total raised |
| **Agrify.AI** | Mumbai / Dubai | **Closest full-stack vision.** AI platform: market intelligence, buyer discovery, logistics coordination, trade finance. Integrates freight forwarders, customs agents, quality inspection. TradeGPT engine for pricing/demand. Invoice financing up to 80% | **No deterministic compliance adjudication.** No rule-hash-cited verdict. No fail-closed HOLD with replayable bundle. | Private, no disclosed funding |
| **NiteonHQ** | Nigeria | Marketplace + logistics + financing + settlement via in-house AI OS (Kunte). Covers full transaction chain for emerging-market commodities | **No compliance layer.** No evidence custody. No adjudication. | ~$700k revenue 2025 |
| **Agridex** | London | Blockchain-based agri trading — direct trade, traceability, smart settlements, trade finance. USDC stablecoin settlement | **Blockchain-first positioning** (the thing that reads as 2018). No MRL adjudication. | $5M raised, Seed VC-III |
| **OBAOL** | Kerala (founded 2026) | **Workflow orchestration for agro-trade execution** — sourcing, counterparty verification, procurement, documentation, quality coordination, logistics, fulfilment. Structures roles and milestones across independent participants | Very early. No compliance adjudication. No rule packs. No offline bundle. | Very early, Kerala Startup Mission |

### 2.2 The slice players

| Company | Base | What they cover | What they miss |
|---|---|---|---|
| **ExportPilot AI** | India | AI buyer finder + CRM for spice exporters. Autonomous agent scans public B2B listings, trade registries, open-source directories. Live buyer sourcing into CRM | **Discovery only.** No compliance. No logistics. No execution. |
| **ShipScout** | — | AI buyer/supplier discovery + trade index scores + CRM. 20M+ verified buyers/suppliers | Discovery only |
| **Aerosea Logistics** | India | CHA/shipping automation — real-time ocean/air quoting, customs documentation, multimodal tracking. Replaces fragmented broker chains | Logistics only. No sourcing, no compliance, no buyer discovery. |
| **NiryatSetu** | India | Export documentation for MSMEs — helps with ICEGATE, CHA finding, freight forwarders | Documentation only |

### 2.3 The government layer (substitute, not competitor)

| Entity | What it is | Threat | Opportunity |
|---|---|---|---|
| **Spices Board e-Spice Bazaar** | Pilot platform for online spice sale, integrated with traceability interventions and pre-shipment sampling modules | **High for the word "traceability."** Free, state-backed. Occupies the "digitize the spice trade" narrative. | **Position as the layer that makes its output export-defensible.** Do not compete on provenance. |
| **SPICED scheme** | 50% of digital traceability cost, up to ₹10 lakh/exporter; applications open 1 Jul 2026 | Not a threat | **Use as sales channel.** Reduces exporter net cost to near zero in year 1. |
| **APEDA, Spices Board RCMC** | Registries / certification bodies | Not threats | **Prerequisite inputs** for export. |

---

## 3. What is a moat and what is not

| Layer | What you have | Competitive status | Moat? |
|---|---|---|---|
| Supplier discovery (Spices Board scraping) | Input | Multiple players (ExportPilot, ShipScout) | **No** |
| Buyer discovery (CBI, Dollar Business, ESA) | Input | ExportPilot, ShipScout, Wikifarmer | **No** |
| CHA / shipping-line / embassy data | Input | Aerosea, NiryatSetu, Agrify.AI | **No** |
| Trade execution workflow | Partial | OBAOL, NiteonHQ, Agrify.AI | **Weak** |
| Deterministic adjudication (rule-hash-cited, fail-closed) | Core | **No visible competitor** | **Yes** |
| Lot-bound evidence (seal, sampler, hash) | Core | **No visible competitor** | **Yes** |
| Offline-verifiable bundle | Core | **No visible competitor for food-safety adjudication** | **Yes (as sales artefact)** |
| Importer-conversion flywheel | GTM | **No visible competitor** | **Yes (as strategy)** |

**Reading:** you have three genuinely novel assets (adjudication, lot binding, offline bundle) sitting on top of four commodity layers (discovery, scraping, CHA integration, workflow). The moat is the top three, not the bottom four.

---

## 4. The honest verdict on "no one is doing it"

| Claim | Reality |
|---|---|
| "No one does end-to-end agri export automation" | **Partially true as a single integrated product.** No single company combines all slices in one stack. |
| "No one does the components" | **False.** Wikifarmer, Agrify.AI, NiteonHQ, OBAOL, ExportPilot, ShipScout, Aerosea each cover one or more slices. Agrify.AI covers the most. |
| "No one does the importer-conversion flywheel" | **Likely true.** No visible player uses an exporter-first transaction to convert the importer into a paying SaaS tenant. This is your genuinely novel GTM move. |

---

## 5. The importer-conversion flywheel — the strategic insight no competitor has copied

This is the part of the idea that is worth more than the export margin.

### 5.1 The sequence

1. You export one turmeric lot to a UK/EU importer.
2. You send the importer the `/verify/<token>` bundle with the shipment.
3. The importer's compliance officer sees that their **other** Indian suppliers cannot produce this.
4. The importer asks their other suppliers to use your platform.
5. The importer becomes a **CaaS tenant** (Tier 2/3), and their suppliers become inbound leads.

### 5.2 Why this is a distribution engine, not a feature

- **Exporter pays first** — you sell the export service, not the SaaS.
- **Importer discovers the value** — they receive a bundle they can replay offline. That is a demo that sells itself.
- **Importer becomes the CaaS customer** — they now require all their Indian suppliers to produce the same artifact.
- **Suppliers become inbound leads** — you do not chase them; the importer's procurement demands it.

### 5.3 Architecture implication

The `/verify` page is not a "nice to have" (OD-31). It is the **flywheel's ignition point**. It must be live before the first shipment, not after.

**Sayed's Packet 5 (Node 6, `/verify/<token>`) is now on the critical path for the first export order.** It is not a track-A-only concern.

---

## 6. The competitor you should actually worry about

**Not Wikifarmer. Not Agrify.AI. Not NiteonHQ.**

The competitor to worry about is **Agrify.AI adding a compliance module.** They already integrate freight forwarders, customs agents, and quality inspection companies. Adding a "compliance check" to TradeGPT is a six-month engineering project for them.

**If they do it before you have published methodology and a refusal history, your wedge narrows.**

### 6.1 Mitigation

Move fast on:
1. **Published methodology + rule pack v1 with hashes.**
2. **First real bundle from a real lot.**
3. **First importer replay.**

Those are the things Agrify.AI cannot copy in six months. They require time, refusal history, and a real lot — not code.

---

## 7. The reframed pitch — replacing "end-to-end automation"

### 7.1 What not to say

> "We are building end-to-end automation for agri-commodity exports."

**Why it fails:** it invites the investor to say *"Agrify.AI already does this with TradeGPT, and Wikifarmer has $18M."* You lose that comparison because they have more capital and more coverage.

### 7.2 What to say

> **"Everyone else is automating the trade. We are the only ones who will adjudicate it — say HOLD, cite the exact rule version, bind the lab evidence to the sealed sample, and hand you a file a border officer can verify offline. Then we convert the importer who received that file into a paying compliance tenant."**

**Why it wins:**
- It names the gap honestly.
- It leads with the adjudication layer, not the input layers.
- It states the flywheel as the strategy, not the upsell.
- It survives contact with an investor who knows Agrify.AI.

### 7.3 The one-sentence version (for the deck slide 3)

> **"We are the adjudication layer for regulated food trade — the only ones who say HOLD, cite the rule, and prove it later, offline."**

---

## 8. What to change in the architecture roadmap

| Current roadmap element | Change | Reason |
|---|---|---|
| `/verify` page as "post-pilot" | Move to **pre-first-shipment critical path** | It is the flywheel's ignition point |
| Scraping infrastructure as architecture | Treat as **Bhavana's daylight operational tool**, not as architecture | It is input, not moat. Fragile, replaceable, expensive in attention. |
| Full six-plane architecture before first lot | Ship **minimum sellable slice** first | Sample → lab report → hash → WORM → parse → evaluate → bundle → `/verify` link → buyer |
| 5 commodities in rule pack v1 | **Turmeric only** | Moat is per-corridor evidence graph, not per-corridor code |
| "End-to-end automation" as pitch | **"Adjudication layer + importer flywheel"** | Defensible; survives contact with funded competitors |

---

## 9. What I need from Node 0 to finalize this analysis

1. **Is the importer-conversion flywheel the actual core of the strategy, or a hoped-for upside?**
   - If core → `/verify` page and bundle format become P0 for first shipment.
   - If upside → they remain track-A priorities, and first export is a pure trading transaction.
2. **Do you want the full-stack competitive map added to the continuity brief?**
   - Recommendation: **Yes** — as §12.4, directly updating the earlier VeriPura/Atlas/COA Registry analysis, which did not cover the full-stack players.
3. **Do you want me to draft the reframed one-liner for the Utham / Lokesh / Ankur conversations?**
   - Recommendation: **Yes** — replace "end-to-end automation" with the adjudication-plus-flywheel framing.

---

# PART II — UPDATED CONTINUITY BRIEF v1.3

## 10. What Invictus-Core is (revised positioning)

**Old internal framing:** "End-to-end automation for agri-commodity exports."

**New approved framing (PROPOSAL OD-33):**
> "We are the adjudication layer for regulated food trade — the only ones who say HOLD, cite the exact rule version, and hand you a file a border officer can verify offline. Then we convert the importer who received that file into a paying compliance tenant."

**Pilot corridor:** India → UK / EU / NI. Commodity: Turmeric (HS 0910 30 00).
**Two revenue lines on one engine:**
- T: Trading (tenant_id = T0) — proprietary export deals, dual-human release.
- V: CaaS (tenant_id = TN-<opaque>) — third-party evidence → ledger-anchored verdict + `/verify/<token>` proof page.

**Banned external words:** "end-to-end", "safe", "certified", "approved", "guaranteed",
"zero-ETO", "blockchain" as a headline, "AI-powered compliance", "traceability" as
headline, "compliance-as-a-service" as headline, **"end-to-end automation" as headline.**

---

## 11. Canonical squad — unchanged

| # | Member | Node / Zone | Core mandate |
|---|---|---|---|
| 1 | Manohar MN (ELITE-MANU) | Node 0 (Zone R) | Architect; Identity Vault; rule-pack signing; kill-switch release; Dual-Human Release |
| 2 | Bhavana S Yadgir | Node 0-L / Ops | Buyer discovery, outreach, CHA quotes, **first export order track** |
| 3 | AEGIS | Orchestration (read-only) | Drafts, audits, tracks. No authority. |
| 4 | Pareekshith | Nodes 1 & 4 (Zone L) | Ingest Vault, price-leak quarantine, Counterparty Memory, sanctions, CounterpartyAssertion |
| 5 | Thanushree M N | Node 3 (Zone L) | Directory & RASFF extractor, SHA-256 DOM snapshots, verbatim quotes, prompt-injection sanitization |
| 6 | Trisha JM | Node 2 + Contracts (Zone C/Shared) | Governance Gate, Ed25519 ledger, RFC 3161 anchoring, uniqueness indices, CONFLICT_ESCALATE |
| 7 | Rakshith Sindhe E | Node 5 (Zone C) | WORM intake, dual-parser COA extraction, graded lab authenticity, deterministic MRL engine |
| 8 | Sayed Abdul Rahman | Node 6 (Zone C) | UTC timers, MT700/707 parser, ICEGATE AD Code / Shipping Bill / LEO / BL, `/verify/<token>` |

**Named Deputy (OD-01):** not named. OPEN. Blocks dual-release key ceremony.

---

## 12. Two parallel tracks

### Track A — Architecture (long)
Full six-plane compliance stack. Governed by Codex v6.2 and Architecture v1.0.

### Track B — First Export Order (30 days) — CRITICAL PATH
Manohar + Bhavana. Goal: first real turmeric order in 30 days.

**Strategic insight (NEW):** Track B pulls Track A. The bundle is the **sales tool**.
Every buyer conversation carries a `/verify/<token>` link showing the exact rule pack,
exact lab evidence, exact verdict. This answers "why should I trust a new Indian
exporter?" with a file, not a promise.

**30-day realistic definition:**
| Interpretation | Achievable? | Conditions |
|---|---|---|
| PO + payment | Only with warm buyer already in conversation | Trial order 1–5 MT, 100% advance or 50/50 |
| Sample shipped + buyer evaluating | Yes | Sample out week 1 |
| Delivered at UK/EU port | No (18–25 day transit) | Not achievable |

**Pre-requisites (verify status now):** IEC, AD Code, APEDA RCMC, Spices Board RCMC,
FSSAI, GST LUT, foreign remittance account + eBRC, CHA, freight forwarder, sample
material, lab COA.

**Minimum sellable architecture slice (2–3 weeks):**
- Signed turmeric rule pack (UK + EU) — Node 0 signs this week
- `/verify/<token>` page — Sayed, urgent
- One bundle from real sample lab report — Rakshith
- Docling + pdfplumber dual-parse — Rakshith

**Channel research (findings):**
| Channel | Status |
|---|---|
| IPD Germany | **DROP — India not on partner list** |
| CBI.eu | **VERIFY spices eligibility for India** |
| ESA member directory | **PURSUE** |
| UK Seasoning & Spice Association | Low effort, pursue |
| UK DIT trade advisers | **HIGHEST yield** |
| Chambers of commerce (Indo-German, Indo-British, Netherlands-India) | Medium |
| Specialty food distributors (UK) | Medium |
| LinkedIn procurement/QA outreach | Ongoing |
| Dollar Business subscription | Background filter, not primary |

**Bhavana's five calls this week:**
1. UK DIT adviser — UK spice importers sourcing from India
2. ESA member directory — 20 named importers, verify each
3. Two UK specialty food distributors
4. NABL/UKAS lab — LOI + sample COA pricing
5. CHA at Nhava Sheva — rates, timeline, documentation

**Five questions for Manohar:**
1. Warm buyer status — in conversation or cold start?
2. 30-day definition — PO+payment, sample shipped, or delivered?
3. Pre-requisite status — which are active/pending?
4. Sample material status — physical turmeric in hand?
5. Lab relationship — any NABL/UKAS lab contacted yet?

---

## 13. Competitive landscape — expanded (NEW §12.4 in full brief)

### 13.1 Direct / adjacent (compliance-specific)
| Company | Overlap | Key point |
|---|---|---|
| **VeriPura** | ~80% intake + verify | Advisory — "information, not decisions" |
| **Atlas Verified** | ~70% importer file | Supplier-risk, not lot-level MRL |
| **COA Verification Registry** | ~60% lab attestation | Document authenticity only |
| **HealthLOQ** | ~50% lab-side | Lab-side integrity; complementary |
| **UpBrains** | ~40% verdict comparison | Lab-side CoA generation |
| **Traydstream** | benchmark | Trade-finance doc checking at bank scale |

### 13.2 Full-stack agri-trade platforms (NEW)
| Company | Overlap with you | Key gap they have |
|---|---|---|
| **Wikifarmer** | Discovery + trade execution + finance | No adjudication |
| **Agrify.AI** | **Closest full-stack competitor** — buyer discovery, logistics, trade finance, TradeGPT | **No deterministic compliance adjudication** |
| **NiteonHQ** | Marketplace + logistics + finance + settlement | No compliance layer |
| **Agridex** | Blockchain trading + traceability + settlement | Blockchain-first positioning, no MRL adjudication |
| **OBAOL** | Workflow orchestration for agro-trade execution | Early stage, no adjudication |

### 13.3 Slice players (NEW)
| Company | Coverage |
|---|---|
| **ExportPilot AI** | AI buyer finder + CRM for spice exporters (discovery only) |
| **ShipScout** | AI buyer/supplier discovery + trade index + CRM (discovery only) |
| **Aerosea Logistics** | CHA/shipping automation (logistics only) |
| **NiryatSetu** | Export documentation for MSMEs (documentation only) |

### 13.4 Government substitute
| Entity | Threat | Response |
|---|---|---|
| **Spices Board e-Spice Bazaar** | High for "traceability" — free, state-backed | Position as layer that makes its output export-defensible. Do not compete on provenance. |
| **SPICED scheme** | Not a threat | Use as sales channel |
| **IBM Food Trust / TradeLens** | Proof ledger-first fails commercially | Do not lead with blockchain |

### 13.5 Three novel assets (honest ranking)
| Asset | Defensibility | Framing |
|---|---|---|
| Deterministic adjudication | Medium-high | "Only ones who say HOLD and defend it" |
| Lot binding | Medium | "Bound to sealed sample, not just PDF" |
| Offline-verifiable bundle | High as sales artefact; medium technical moat | "A file a border officer or court can verify without trusting us" |
| **Importer-conversion flywheel** | **High as GTM** | **"Export one lot → importer becomes CaaS tenant"** |

### 13.6 Why funded players will not follow you quickly
1. **Liability** — VeriPura and Atlas deliberately chose advisory.
2. **Unit economics** — per-document platforms have no incentive to fail 3%.
3. **Buyer** — theirs are importers; yours are exporters + importers.
4. **Wedge** — adjudication requires published methodology + accreditation + insurance.

### 13.7 The competitor to worry about
**Agrify.AI adding a compliance module.** Six-month engineering project for them.
Mitigation: published methodology + first real bundle + first importer replay —
all things that require time, refusal history, and a real lot, not code.

---

## 14. Verdict vocabulary — ratification required (P0, unchanged)

| Codex v6.2 | Arch v1.0 | v5.1 Packets | **Canonical (D-3)** |
|---|---|---|---|
| PASS | PASS | PASS | **PASS** |
| HOLD | HOLD | HOLD | **HOLD** |
| BLOCKED | FAIL / BLOCKED | HARD_FAIL | **BLOCKED** |
| — | — | BORDERLINE | **→ HOLD** |
| CONFLICT_ESCALATE | HOLD (conflict) | — | **CONFLICT_ESCALATE** |
| EXPIRED | — | — | **EXPIRED** |

**No code merges until the enum matches the signed Verdict Table.**

---

## 15. P0 findings (unchanged — see v1.2 §11 for full detail)

**13 corpus-level P0s** including:
- Kill-switch PULL contradiction (AEGIS exclusion needed)
- Verdict vocabulary conflict
- `REEVALUATION_REQUIRED` missing from Arch state machine
- Dual-parser absent from Arch §3.2
- Three uniqueness indices absent
- Graded lab A/B/C/D absent
- Zone L/C named exceptions not ratified
- Related-party gate vs T0 same-engine
- `tenant_id` missing on models
- `/verify` owner conflict
- Zone taxonomy drift

**15 Packet 4 defects** including:
- `SIGNED_MRL_RULES` hardcodes limits (breaches Invariant #6)
- `<LOQ` classified as ND → PASS (**dangerous**)
- NI silently treated as GB
- 6 code defects that prevent tests from running

**7 Packet 3 defects** including malformed f-string, `^A-Z{2}$` literal,
currency regex evasions, no prompt-injection sanitization, no `tenant_id`.

---

## 16. Open decisions

| ID | Decision | Status |
|---|---|---|
| OD-01 | Named Deputy identity | OPEN — blocks dual-release |
| OD-05 | NI → EU rule pack or dedicated pack? | OPEN — blocks Corridor 01 |
| OD-07 | Legal wording + E&O + counsel sign-off before first CaaS | OPEN |
| OD-29 | Independence controls before first paying tenant | OPEN — P0 for CaaS |
| OD-30 | Positioning: adjudication layer, not traceability | PROPOSAL |
| OD-31 | Offline bundle is v1 architecture requirement | PROPOSAL |
| OD-32 | Capital strategy: pre-seed/angel + strategic + SPICED | PROPOSAL |
| **OD-33** | **NEW: Positioning = adjudication layer + importer flywheel. Replace "end-to-end automation."** | **PROPOSAL — needs signature** |
| **D-1** | Corridor 01 only — turmeric | PROPOSAL — needs signature |
| **D-2** | First-lot = replayable verdict, not PASS | PROPOSAL — needs signature |
| **D-3** | Verdict enum ratified | PROPOSAL — needs signature |
| **D-4** | Kill-switch PULL = human squad only | PROPOSAL — needs signature |
| **D-5** | Legal-entity separation for CaaS is P0 | OPEN |
| **D-6** | Parking lot: media engine, bug bounty, 4 commodities, Vietnam WFOE, talent pipeline, Tier 2/3 pricing, recycling pillar | PROPOSAL — needs signature |

---

## 17. Next actions — priority order

### Track B (30-day export order) — critical path
1. Answer the five Track B questions (§12) — Manohar
2. Verify 11 pre-requisites — Manohar + Bhavana
3. Bhavana's five calls this week — Bhavana
4. Lab LOI + sample COA — Bhavana
5. CHA + freight forwarder quotes — Bhavana
6. **`/verify` page live — Sayed (now urgent)**

### Track A (architecture) — supporting
7. Sign D-1 through D-4 and OD-33 today — Manohar
8. Name Deputy (OD-01) — Manohar
9. P0 patch set — AEGIS drafts, Manohar signs, Trisha merges
10. Turmeric rule pack v1 signed — Manohar
11. Minimum sellable slice — Rakshith + Sayed

### AEGIS artifacts to produce
- Verdict enum ratification sheet
- P0 patch diffs
- `RulePackLoader` + `Verdict` enum + `tenant_id` CI test
- Squad errata note
- Continuity brief v1.3 (this doc)
- Parking lot doc
- First-lot runbook
- **Lokesh X reply** (for Node 0 review)
- **External one-pager** with new framing
- **30-day export execution plan** — pending five Track B answers
- **Reframed one-liner for Utham/Lokesh/Ankur** — pending OD-33 signature

---

## 18. First-lot runbook — definition of done

1. Supplier agrees to sealed-sample sampling event.
2. Sampler from allow-list draws sample, on camera, seal photographed, seal ID recorded.
3. Sample to NABL/UKAS-accredited lab.
4. Lab report arrives. Hash computed. WORM locked. Derivative emitted. Diff passes.
5. Rule pack v1 (signed by Node 0) selected by effective date. Hash pinned.
6. Evaluator runs. **Any verdict counts — PASS, HOLD, or BLOCKED.**
7. Bundle built: PDF + JSON + manifest + signature + RFC 3161.
8. `/verify/<token>` live.
9. **One third party replays the bundle OFFLINE and confirms the same verdict.**
10. Ledger records the event.

**Step 9 is the milestone.** If a stranger can replay it, you have a product.
If only you can replay it, you have a demo.

**Track B overlay:** the same bundle goes to the buyer as the closing artifact.
"Here is the sample, here is the lab COA, here is the replayable verdict — verify
it yourself without trusting us."

**Flywheel overlay:** the same importer, now trusting the bundle, becomes the first
CaaS tenant. Their other suppliers become inbound leads.

---

## 19. Honest caveats

- Utham Gowda's external angel portfolio is **not publicly documented**.
- CaaS comparables prove the **category** is fundable, not **your wedge**.
- SPICED is a **channel**, not a substitute for revenue.
- v5.1 packets are **starter templates**, not sprint outputs.
- Codex §12/§13 missing — boot cannot fully complete.
- Competitor capabilities as publicly stated; not independently tested.
- **The next 90 days depend more on Bhavana's daylight hours than Node 0's night hours.**
- Architecture creates market impact; scope dilution kills it. Ship one lot first.
- **Lokesh government timelines are months, not weeks. Parallel, not critical path.**
- **IPD Germany is confirmed unavailable to India.** Do not revisit.
- **Track B pulls Track A. The bundle is the sales tool. The `/verify` page is the flywheel's ignition point.**
- **Agrify.AI is the competitor to watch.** Move fast on published methodology + first real bundle + first importer replay.
- **"End-to-end automation" is not the pitch.** "Adjudication layer + importer flywheel" is.

---

## 20. What changed from v1.2

**New in v1.3:**
- Part I: full competitive analysis of full-stack agri-trade platforms (Wikifarmer, Agrify.AI, NiteonHQ, Agridex, OBAOL) and slice players (ExportPilot, ShipScout, Aerosea, NiryatSetu)
- The moat-vs-input table (§3) — what is defensible and what is not
- The importer-conversion flywheel formalized (§5) as the strategic insight
- The competitor to worry about: Agrify.AI adding a compliance module (§6)
- The reframed pitch (§7) replacing "end-to-end automation"
- OD-33: new positioning decision
- §12.4 in full brief: expanded competitive map
- §13.5: importer flywheel added to novel assets table
- §18: flywheel overlay added to first-lot runbook
- §19: three new caveats — IPD, Track B pulls Track A, Agrify.AI

**Unchanged:** squad, invariants, zones, verdict vocabulary, P0 findings, open decisions
(except new OD-33), first-lot runbook core steps, Lokesh analysis.

---

*End of Invictus-Core Competitive Analysis & Continuity Brief v1.3. Supersedes v1.2.
Regenerate as v1.4 after the P0 patch set lands, the first real lot is sampled,
the five Track B questions are answered, and OD-33 is signed or rejected.*