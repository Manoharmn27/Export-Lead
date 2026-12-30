# Invictus-Core v5.1 — Architecture Audit

**Auditor:** AEGIS · **Date:** 2026-11-29
**Inputs:** `Invictus_Core_v5_1_Visual_Architecture_Overview.pdf` (7,895 B) · `Invictus_6Phase_Analytics_Marketing_Map.pdf` (2,877 B)
**Status of the inputs:** v5.1 is a **superseded version line**. Canonical is `INVICTUS_MASTER_CODEX_v6_2`. These two files are audited as **artefacts in circulation**, not as spec — which is the harsher test, because they will be read by buyers, CHAs, bankers and eventually an investor, and they are the first thing a stranger will believe about us.

---

## 1. Verdict, first sentence

**The strategy in these documents is right and the language will get you sued or laughed at, and one legal problem — "automated digital escrow" — is a hard stop that must be deleted this week.**

Everything structural in v5.1 (two-wing partition, token codes, deterministic math, human release, analytics-before-marketing) is consistent with v6.2 and should be kept. But v5.1 also re-introduces three claims that v6.2 and the register already killed, and it is missing the one thing that makes the whole idea defensible — the evidence-scope distinction. It is a strong internal explainer wearing a guarantee's clothing.

| Dimension | v5.1 as written | v6.2 target | Gap |
|---|---|---|---|
| Internal clarity for a 6-person team | 7.5/10 | — | Best of any document produced so far |
| Claims safety (regulatory + commercial) | 3/10 | 9/10 | Three banned claims, one licence issue |
| Technical defensibility | 4/10 | 9/10 | No evidence scope, no rule versioning, no verdict model |
| Independence | 2/10 | 7/10 | Verifies containers it also sells |
| Data feasibility | 3/10 | — | Phase 1 needs a dataset nobody has named or licensed |
| Investor readiness | 3.5/10 | 7/10 | Reads as a pitch, not an operating plan |
| **Overall as a document to show an outsider** | **3.8/10** | — | Do not send these two files to anyone yet |

`ASSUMPTION` — the 3.8 is my judgement, not a measurement. The substance behind it is in §4–§9.

---

## 2. What these documents actually are

They are not architecture. The first is a **narrative for a non-technical reader** with a hand-drawn block diagram; the second is a **tooling sheet** for six internal agents. Neither contains a schema, a state machine, a verdict definition, a rule-pack format, a data contract or a single date or cost. That is fine for their genre — but it means nothing in them can be built from, and anything built from them will be a re-guess.

Critical version fact: the files are labelled **v5.1** while the canonical spec is **v6.2**. A stranger reading both will find that the *older* version makes *stronger* claims. That is the worst possible reading order. Fix the label or retire the files.

---

## 3. Scorecard by section

| v5.1 section | Keep / change / cut | Reason |
|---|---|---|
| Golden rule (AI assists… humans release) | **Keep verbatim** | It is v6.2 Invariant 1. It is the best sentence in either document |
| Two-wing zero-trust map | **Keep, repoint** | Correct shape; Node 6 exception breaks it (§8 V-10) |
| Node roles A1–A3 / M1–M3 | **Keep as internal roles** | Fine as an operating rhythm, never as an org chart for outsiders |
| 5-stage deal lifecycle | **Keep, extend to 6** | Missing the evidence-scope gate, which is the whole product |
| 6-phase commercial engine | **Keep the *sequence*, cut 40% of the machinery** | Analytics→marketing→analytics is right; the specific stack is fantasy |
| "Zero-Rejection" | **Cut today** | Guarantee claim (§6 V-02) |
| "tamper-proof digital escrow" | **Cut today** | Licence issue + banned word (§7) |
| Three pillars | **Rewrite pillar 1 and 3** | "Zero-Trust Privacy" is unprovable as stated; pillar 3 double-counts revenue |
| 5 launch commodities | **Cut to 1** | Contradicts OD-35 (§5) |

---

## 4. P0 findings — stop the line

| ID | Finding | Evidence | Fix | Owner |
|---|---|---|---|---|
| **V-01** | "Automated, tamper-proof **digital escrow**" and "final payment **release**" describe holding and disbursing counterparty funds. That is payment aggregation, and in India it needs an RBI authorisation under the PSS Act 2007. | `UNVERIFIED-REGULATORY` — RBI Master Direction on Regulation of Payment Aggregators (15 Sep 2025): a non-bank PA must hold merchant funds in a **separate escrow account with a Scheduled Commercial Bank**, may use it **only for authorised PA business**, and files quarterly auditor certificates. Cross-border PA additionally needs separate InCA/OCA accounts and is reported to carry a **₹25 lakh per-transaction cap**. Critically, **delivery-versus-payment is no longer exempt** from the PA regime under the current framework; only cash-on-delivery is. | Delete "escrow", "automated", and any sentence implying we hold or move client money. Replace with **"milestone tracking against the L/C and the verdict"** — we record that condition X was met at time T; the bank moves the money. Funds never touch us. | Node 0 + legal |
| **V-02** | "Building Zero-Rejection Global Trade" and the "**Zero-Rejection** Compliance Scorecard". | A guarantee. One rejected container in year one falsifies it publicly, and RASFF is searchable. Also banned by `AEGIS.md` §5 (guaranteed / approved / certified). | "**Pre-shipment adjudication**". The scorecard becomes a **replayable evidence bundle**, not a badge: *"Submitted evidence is consistent with rule set `<hash>` effective `<date>` for destination `<regime>` as evaluated on `<UTC>`."* | Node 0 |
| **V-03** | "tamper-proof", "unbreakable audit log", "banks and customs auditors can trust **100%**". | Banned vocabulary; and factually wrong — hash-chained append-only logs are **tamper-evident**, not tamper-proof. Claiming otherwise invites the one test you lose. | "**append-only, hash-chained, independently replayable**". Never a percentage. | Node 2 |
| **V-04** | **Evidence scope does not exist in v5.1.** The document says Rakshith "locks the lab PDF & verifies UK/EU safety limits". It never asks *what the certificate covers*. | This is kill risk #1 from the architecture review, still unaddressed. A COA for a 500 g sample and a COA for 18 MT are the same PDF. A system that cannot tell them apart produces a verdict that is technically true and commercially worthless — and that is exactly what a buyer's technical diligence will find. | `Evidence.scope ∈ {SAMPLE, LOT, PROCESS, SYSTEM}` **mandatory, non-nullable** (OD-34). A `SAMPLE`-scoped COA can never satisfy a `LOT`-scoped claim; the verdict must return `HOLD` with reason code `INSUFFICIENT_SCOPE`. This is a five-line schema change and the single highest-value edit in this entire audit. | Shared Core |
| **V-05** | **Independence conflict, now worse.** v5.1 has Invictus (a) buying and selling the container, (b) issuing the verdict on it, then (c) selling Phase-6 CaaS to that same buyer to police *their other vendors*. | A buyer's first question is "you sold me this lot and you certified it?" Phase 6 makes it explicit: we monetise the verdict on our own shipment. | Three options, decision needed: (i) T0 arbitrage stays but **CaaS never adjudicates a T0 lot**; (ii) CaaS lives in a separate entity from day one and the trading book is disclosed on every bundle (OD-29 already says this — v5.1 ignores it); (iii) drop arbitrage entirely. **Recommend (ii) with the disclosure string printed on the bundle.** | Node 0 |
| **V-06** | **Phase 1 has no data.** "Ranks EU/ASEAN buyers by Tonnage × CIF-FOB Spread", "billion-dollar **Whale** buyers". | Buyer-level tonnage and per-buyer CIF/FOB spreads are not in public customs statistics — DGFT/Comtrade/ Eurostat publish aggregates only. Buyer-level volume exists only in commercial bill-of-lading datasets (ImportGenius/Panjiva class), which are licensed, expensive and India-outbound coverage is patchy. `ASSUMPTION` — but the burden is on us to name the source, and v5.1 names none. | Do not build A1/A3 until a **named, licensed, priced data source** is on the page. Until then Phase 1 = published aggregates + the buyer list we already have. Anything else is a demo that dies at diligence. | Node 1 |
| **V-07** | Launch set is **Turmeric, Malabar Pepper, Bulk Gherkins, Egg Powder, Guntur Chilli** — five commodities. | Contradicts **OD-35** (turmeric → chilli → sesame + one non-food design partner, frozen 2026-11-29). Egg powder is a *high-hazard* category (Salmonella) needing a different rule family; gherkins are a price-competitive processed segment where India is already the dominant exporter and the compliance pain is *not* the sale blocker. Neither was scored in the vertical matrix. | Launch set = **turmeric only**. Chilli is V2, sesame V3, per OD-35. Pepper and egg powder are named in no ratified decision and must not appear in a deck. | Node 0 |

---

## 5. P1 findings — fix before any external use

| ID | Finding | Why it matters | Fix |
|---|---|---|---|
| **V-08** | "**15%+ net arbitrage**" and "72 hours early" written into prose. | Violates Invariant 5 — every threshold lives in a signed, effective-dated rule pack. It also contradicts the market model, where a 7% trade margin on an 18 MT turmeric lot (≈ $3,761) was the working number. 15% and 7% in the same company is a diligence failure. | Move both to `ops/policy.yaml` under a signed pack. Decks show no numbers. |
| **V-09** | Node 6 reads the **L/C (SWIFT MT700)**. | An MT700 carries applicant and beneficiary legal names, bank identifiers and amounts. You cannot tokenise a bank document — the names are legally operative. So "neither wing ever sees real client bank details" is **false by construction** for Node 6, and Invariant 4 (partition integrity) is silently broken. | Record a **sanctioned exception**: identity-bearing bank documents are parsed only in a Node-0-adjacent enclave; only `{amount, currency, expiry, terms, discrepancies}` crosses into Zone C. Write it down (OD-40). |
| **V-10** | "**Air-gapped**" Node 0 that runs ChromaDB RAG, Flux.1, Kling, CapCut and automated LinkedIn publishing. | Those need the internet and third-party model APIs. Either it is air-gapped — then none of that exists — or it is connected — then real identities are leaving the building to a model provider. Using a word that a security reviewer will test in five minutes is expensive. | "**Isolated control plane**". Commercial data never leaves; content generation runs in a separate, identity-blind job. |
| **V-11** | Trisha "**flags borderline cases**". | Invariant 8: borderline lab results are **never** human-overridden; only a fresh accredited re-test on a newly sealed sample clears them. "Flags" implies a queue somebody can clear by judgement. | "Returns `HOLD` with reason code `BORDERLINE`; no override path exists." |
| **V-12** | No verdict vocabulary anywhere. "all green proofs", "5 checkpoints". | v6.2 has three outcomes and reason codes; OD-31 requires a bundle a third party can verify offline; OD-34 requires a rule hash and effective dates on every verdict. v5.1 has "green". A green light is not a verdict you can defend in a dispute. | Adopt `PASS | HOLD | BLOCKED`, `rule_pack_hash`, `effective_from`, `bundle_hash`, `reason_codes[]` verbatim. |
| **V-13** | "turns live EU RASFF/NVWA alerts into LinkedIn briefs" + "**faceless media channels**" + Flux/Kling video, framed as "**Authority Pull**". | The authority you are manufacturing is the only asset you have, and it is the one asset that dies instantly if the audience learns it is automated. A buyer who discovers the "compliance expert" LinkedIn account is AI-generated stops reading the verdict. Also: platform ToS on synthetic personas, and EU AI Act transparency for synthetic media. | Publish **the artefact**, not content: rule-pack version history, the published methodology, anonymised worked examples. Two posts a month written by a named human beat a faceless channel. Kill "Trojan Horse" as a name in any file that can be forwarded. |
| **V-14** | Supplier geography is **Nizamabad / Erode**, CHAs are **JNPT / Rotterdam**. | Those are turmeric and cotton geographies and Nhava Sheva. The commodity list spans Kerala pepper (Kochi), Guntur chilli (Chennai/Krishnapatnam), gherkins (Bengaluru/Chennai), egg powder (Namakkal). The document contradicts itself on where it operates. | One vertical, one origin cluster, one port pair: turmeric → Nizamabad/Erode → JNPT → Rotterdam. Correct already for V1; delete the rest. |
| **V-15** | **"NRG Imports B.V."** named as a target buyer; "first **20 pilot containers**". | If real, a Zone L identity is sitting in a file meant to circulate. If invented, it is a fabricated diligence artefact. Separately, 20 containers of turmeric is on the order of $1M of working capital — a number no plan in this workspace has ever carried, and an investor will ask where it comes from. | Remove the name. Replace with the exposure figure and how it is funded, or delete the claim. |
| **V-16** | "billions of dollars are lost every year to border rejections". | Unsourced and the first number a technical reader will check. `UNVERIFIED`. | Use the number you can defend: **cost per rejected container** = goods value + freight both ways + demurrage + the buyer relationship. That is a real, checkable figure and it is the number the verdict is priced against. |
| **V-17** | Node 0 = one human with identities, prices, rules and release, and **no deputy** in v5.1. | OD-21 assigns the deputy role to Sayed for separation of duties; v5.1 silently removes it, which is the exact single-point-of-failure an investor prices at zero, and the exact reason a bank will not rely on the verdict. | Restore the deputy line. Two named humans on the release path, or the "zero-trust" claim is about the team too. |
| **V-18** | No dates, no costs, no owners-with-deadlines, no definition of "done". | Every plan in this workspace so far has this gap. It is the difference between an operating plan and a narrative. | Add the four-week build order in §13. |

---

## 6. The three contradictions with canonical spec

| # | v5.1 says | v6.2 / register says | Ruling |
|---|---|---|---|
| C-1 | Five launch commodities incl. pepper, gherkins, egg powder | **OD-35**: turmeric → chilli → sesame + one non-food design partner, frozen | OD-35 wins. v5.1 is wrong and must not be quoted. |
| C-2 | "Automated digital escrow", fund release | Invariant 1 (humans release), Invariant 2 (fail closed), and the RBI position in V-01 | v6.2 wins, and the RBI wins over both. Delete |
| C-3 | "Zero-Rejection", "tamper-proof", "100%" | `AEGIS.md` §5 banned vocabulary; OD-30 (adjudication layer, not a guarantee); OD-33 (claims discipline) | v6.2 wins. Three phrases deleted this week |

Per `AEGIS.md` §1.3, a disagreement between documents is a defect, not something to be resolved silently. These three are logged here and in the register as **OD-36**.

---

## 7. Deep dive A — why "escrow" is the most dangerous word in the file

`UNVERIFIED-REGULATORY` — the following is my reading of the RBI's consolidated Payment Aggregator framework (Master Direction issued 15 September 2025, consolidating PA-Online, PA-Physical and PA-Cross Border), not legal advice; counsel must confirm before any external use.

The framework treats as a payment aggregator **any non-bank entity that collects payments from customers and settles them to merchants**. Consequences for the sentence "automated, tamper-proof digital escrow":

1. **Authorisation.** Non-bank PA activity requires RBI authorisation under the Payment and Settlement Systems Act 2007. We have none. A sentence describing us as holding and releasing funds describes an unlicensed activity.
2. **Account structure.** A PA must hold such funds in a **separate escrow account with a Scheduled Commercial Bank**, use it **only** for authorised PA business, appoint an auditor, and file **quarterly auditor's certificates** and monthly transaction statistics. That is an operating burden nobody in this plan has budgeted.
3. **Cross-border.** Cross-border aggregation needs separate **InCA/OCA** accounts and, as reported, a **₹25 lakh per-transaction cap** — an 18 MT container is far above it.
4. **The old exemption is gone.** Delivery-versus-payment was previously treated as outside the PA regime. Under the current framework **only cash-on-delivery is exempt**; DvP is in scope. Trade finance is exactly DvP. This is the clause that closes the door.

**But there is a second, more basic problem: the escrow does not apply to our own trade at all.** When Invictus buys a lot and sells it on, the money is *our* money moving through *our* bank against *our* L/C. That is a principal trading business, not escrow. The escrow language was imported from the CaaS story and got attached to the wrong business.

**Correct model, in three sentences:** the buyer's payment executes through the normal L/C or bank channel. Invictus's software records that each condition in the L/C was satisfied at a timestamped moment against a named rule version, and produces a bundle the bank and the buyer can replay. We never hold, net, route or disburse counterparty money — and we say so out loud, because saying it is what makes us credible to a bank.

---

## 8. Deep dive B — what v5.1 structurally cannot do

Everything in the document is about **documents arriving**. Nothing is about **what a document proves**. The five-stage lifecycle is: discovered → tokenised → lab verified → port/bank OK → human releases. At no stage does the system record the *extent* of the evidence.

Concretely, the sentence "Rakshith locks the lab PDF & verifies UK/EU safety limits" is satisfied by a COA that covers a 500 g sample drawn in Nizamabad. Feed that into the engine and every pesticide check returns `PASS`. The lot ships. The residue in the container is not the residue in the sample, because sampling, sub-sampling and lab error are three separate sources of variance the document never mentions.

That is why the five-object spine matters and why it is not bureaucracy:

| Object | Field v5.1 has no place for | What breaks without it |
|---|---|---|
| `Subject` | `lot_id` distinct from `sample_id`, custody chain, quantity | Cannot say *which* physical goods a verdict describes |
| `Claim` | `analyte`, `value`, `unit`, `comparator`, vocabulary id | "safe limits" is not a claim; it is an adjective |
| `Evidence` | **`scope ∈ {SAMPLE, LOT, PROCESS, SYSTEM}`**, issuer, accreditation, validity window | Sample COA silently promoted to lot proof — the kill risk |
| `RulePack` | `key` = product_class × destination_regime × document_class, `hash`, `effective_from/to`, `signer` | "UK/EU pesticide limits" changes; without a version you cannot replay last March's verdict |
| `Verdict` | `outcome`, `reason_codes[]`, `rule_pack_hash`, `bundle_hash`, append-only | The "scorecard" is a PDF someone can edit; there is nothing to verify |

The fix is small and it is the only change in this audit that changes what the product *is*: make `scope` mandatory and make a `SAMPLE`-scoped evidence object structurally unable to satisfy a `LOT`-scoped claim. Five lines of Pydantic, one reason code, one test. After that, the sentence you can say to a buyer is no longer "we checked the lab report" — it is "**we checked whether the lab report was allowed to answer the question you asked.**" That sentence is the company.

---

## 9. Deep dive C — the independence problem, priced

v5.1 has us on both sides of the same transaction and then selling the referee's whistle afterwards. Three ways this is discovered:

1. **Buyer's technical diligence.** First question: "who wrote this verdict?" Second: "you sold us the lot." There is no good answer while Phase 6 exists.
2. **A dispute.** If a container is rejected after a `PASS`, the buyer's counsel reads our marketing, finds we were the seller, and the verdict becomes evidence *against* us rather than for us.
3. **The CaaS sale itself.** Phase 6 sells compliance policing to the same buyer for *their other vendors* — which means our first CaaS customer is the counterparty we just sold to. That is a customer-acquisition story that reads, to anyone technical, as paying for a favour.

The compliant structure already exists in the register as **OD-29** (CaaS in a distinct entity from the trading book; T0 never a CaaS revenue line). v5.1 ignores it. Two additions make it credible without a lawyer's retainer:

- **On the bundle, printed, not implied:** `Prepared by <CaaS entity>. The subject lot was traded by <trading entity>, a related party.` Disclosure is cheap and buys the entire argument.
- **Never adjudicate a lot you own** once a paying tenant exists. During T0 pilots, adjudicate only for the *buyer's* counterparties, not your own. The first ten verdicts should all be about somebody else's container.

---

## 10. Deep dive D — the six-phase engine, re-cut

The *sequence* is the good idea: analytics → marketing → analytics, so outreach is aimed at ranked targets rather than sprayed. The *machinery* is a wish list. My cut:

| Phase | v5.1 | Verdict | Re-cut |
|---|---|---|---|
| 1 Market discovery | DuckDB + Polars, max-heap, tonnage × spread, 15% floor | **Keep the discipline, block the data** | Published aggregates + named licensed B/L source when funded. Ranking metric in a rule pack, not prose |
| 2 Partner stress-test | NetworkX property graph scoring "historical SGS pass rates and dwell time" | **Cut the scoring, keep the checks** | You do not have per-CHA historical pass-rate data and cannot get it. Keep only verifiable facts: APEDA/IEC status, FSSAI licence class, accreditation of the lab, RASFF history by product/origin |
| 3 Authority pull | n8n + ChromaDB + Flux.1 + Kling, faceless channels | **Cut** | Replace with artefact publishing: rule-pack changelog, methodology page, anonymised worked example. One named human, twice a month |
| 4 Trojan horse pitch | HNSW + SHA-256 Bloom filter | **Rename and simplify** | A DB unique constraint solves dedupe. Attach a real, verifiable bundle to the first email — that *is* the pitch |
| 5 Live transit control | Webhooks + graph anomaly detection, 72 h warning | **Keep as service, not software** | Milestone tracking against L/C terms and port events. It is founder attention in year one, and that is fine |
| 6 SaaS lock-in | Automated PDF scorecard → annual CaaS | **Keep — this is the actual business** | The artefact is a **replayable bundle**, not a PDF, and it is sold by a separate entity with the disclosure string |

Net: four of six phases survive in reduced form, and the two that die (the fraud-shaped one and the data you do not have) are the two that would have consumed the most engineering months.

---

## 11. Phrase remediation — say this, never that

| Never | Say | Why |
|---|---|---|
| Zero-Rejection | Pre-shipment adjudication | A guarantee one container can falsify |
| tamper-proof | append-only, hash-chained, independently verifiable | Technically accurate, survives audit |
| digital escrow / we release funds | milestone verification against the L/C; the bank moves the money | Licence boundary (V-01) |
| trust 100% | replayable by a third party | No percentage survives contact with a lawyer |
| verifies UK/EU safety limits | adjudicates whether submitted evidence is sufficient for rule set `<hash>` | Precise, and it is the differentiator |
| AI compliance brain | deterministic rule engine with AI-assisted extraction | "AI decides" is the thing buyers fear |
| Trojan Horse | first-contact bundle | It will be forwarded |
| Whale buyers | ranked targets | It was in a file that could be emailed |
| bank-grade security | isolated control plane, append-only audit | One is a claim, one is a design |
| billions lost to rejections | cost per rejected container: goods + freight both ways + demurrage + relationship | Checkable |

---

## 12. What v5.1 gets genuinely right — keep these, unchanged

1. **The golden rule.** AI assists, deterministic code verifies, evidence proves, humans release. Unchanged in v6.2, and the single most defensible sentence the company owns.
2. **Two wings, one vault.** The partition idea is correct and it is a real differentiator against every Indian competitor reviewed — they sell software that sits beside the data; this design makes leakage structural rather than policy.
3. **Token-only counterparties in Zone C.** Correct, and cheaper to build than it sounds.
4. **No LLM in the numeric path.** Already an invariant; v5.1 says it plainly, which is worth keeping in the plain-English version.
5. **Analytics before marketing.** Real operational insight, and it is why outreach will land better than a competitor's.
6. **Dual revenue.** Correct instinct — arbitrage funds the build, CaaS is the valuation. Only the independence ordering needs fixing.
7. **The five-stage lifecycle as a *narrative*.** It is the right story for a non-technical reader. It needs a sixth gate (evidence scope) and then it can go in a deck.

---

## 13. Four-week build order (replaces all prior sequencing)

| Week | Deliverable | Definition of done | Owner |
|---|---|---|---|
| 1 | **Claims sweep.** Delete escrow, Zero-Rejection, tamper-proof, 100%, "Trojan Horse", "Whale", the buyer name, three commodities | `grep` over `docs/` and any outgoing file returns zero hits for the banned list | Node 0 |
| 1 | **`invictus-contracts` v1.** Five objects, `scope` mandatory, `tenant_id` everywhere, `Decimal` comparisons only | `pytest` green; a `SAMPLE`-scoped evidence object **cannot** produce a `LOT`-scoped `PASS` | Shared Core |
| 2 | **`verdict.py`** — exactly the v6.2 §6.3 table, single implementation | Golden test: sample COA on a lot claim ⇒ `HOLD / INSUFFICIENT_SCOPE`; borderline ⇒ `HOLD / BORDERLINE`, no override path | Shared Core |
| 2 | **Turmeric rule pack V1**, signed, hashed, effective-dated | Hash printed; `effective_from` set; one worked example replayed end to end | Node 5 |
| 3 | **Offline bundle** (OD-31): signed JSON + hash manifest + public-key verification, no login needed | A person who does not trust us can verify a verdict from a zip file | Node 2 |
| 3 | **One real turmeric lot**, its documents, one verdict, one bundle | The `SAMPLE`-vs-`LOT` gap is demonstrated on real paper, not asserted | Node 5 |
| 4 | **Cost-of-rejection measurement** — one CHA, one lab, one buyer asked what a rejection actually costs them, in rupees and in weeks | A number with a source and a date, or an honest "they would not tell us" | Node 0 |
| 4 | **Disclosure structure** (OD-29): entity names, the printed disclosure string | Written into the bundle template | Node 0 |

Week 4's measurement is the stop condition from the last document, still unmet: **if the measured cost of one rejection is not materially larger than the price of a verdict, there is no economic engine and the plan must change.** Nothing in v5.1 measures it.

---

## 14. Proposed decisions

| ID | Decision | Status |
|---|---|---|
| **OD-36** | v5.1 is archived as a **reference narrative**, not spec. Its three conflicts with v6.2 (commodity set, escrow, guarantee claims) are recorded as defects, not silent overrides. | `PROPOSAL` |
| **OD-37** | **Fund custody is out of scope permanently.** No escrow, no holding, no routing, no disbursing of counterparty funds; no sentence implying otherwise leaves the building. Invictus records milestone satisfaction against the L/C; the bank moves money. Revisit only with an RBI authorisation or a licensed partner fronting it. | `PROPOSAL` |
| **OD-38** | The banned-vocabulary list in `AEGIS.md` §5 is extended with **Zero-Rejection, tamper-proof, escrow, 100%, bank-grade, Trojan Horse, Whale**. A claims sweep is a gate on every external artefact. | `PROPOSAL` |
| **OD-39** | **Phase 1 is blocked** until a named, licensed, priced buyer-level data source is on the page. Until then, ranking uses published aggregates and existing relationships only. No agent is built against a dataset nobody has bought. | `PROPOSAL` |
| **OD-40** | Node 6 L/C ingestion is a **sanctioned, documented partition exception**: identity-bearing bank documents are parsed in a Node-0-adjacent enclave, and only `{amount, currency, expiry, terms, discrepancies}` enters Zone C. Invariant 4 is amended to name it rather than being silently broken. | `PROPOSAL` |
| **OD-41** | **No verdict on a lot the trading book owns**, once a paying tenant exists; during T0, verdicts are issued on third-party lots only; the related-party disclosure string is printed on every bundle. Supersedes the unresolved half of OD-29. | `PROPOSAL` |

All six are `PROPOSAL`. None ratifies, alters or retires an existing decision; OD-36 explicitly preserves the ones v5.1 conflicts with.

---

## 15. Epistemic register

| Claim | Tag |
|---|---|
| RBI PA framework requires authorisation, an escrow with a scheduled commercial bank, auditor certificates and reporting | `UNVERIFIED-REGULATORY` — read from the Master Direction (15 Sep 2025) and two law-firm client alerts; **counsel must confirm** |
| Delivery-versus-payment is no longer exempt from the PA regime | `UNVERIFIED-REGULATORY` — same sources; this is the load-bearing point, so verify it first |
| Cross-border PA carries a ₹25 lakh per-transaction cap | `UNVERIFIED-REGULATORY` — reported, confirm before quoting |
| Buyer-level tonnage/CIF-FOB data is unavailable in public statistics | `ASSUMPTION` — high confidence, but the burden is to name a licensed source, not to assert absence |
| v5.1's five-commodity set contradicts a frozen decision | `CODEX` — cross-checked against the register |
| Missing evidence scope is the primary technical kill risk | `CODEX` — architecture review, unchanged |
| 3.8/10, 15%, 7%, $3,761, 20 containers ≈ $1M | `ASSUMPTION` / arithmetic illustration — not measured |
| "Billions lost to rejections" | `UNVERIFIED` — do not repeat |

---

**Bottom line.** Keep the architecture, keep the golden rule, keep the two wings. Delete escrow this week, delete the guarantee language this week, add `scope` to `Evidence` this week. Then the only sentence left standing is the one worth money: *we adjudicate whether the evidence you submitted was allowed to answer the question you asked, against a rule version anyone can replay.*
