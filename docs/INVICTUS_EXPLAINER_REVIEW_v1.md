# INVICTUS-CORE — REVIEW OF THE NEWCOMER EXPLAINER

**Subject:** `Invictus-Core — Explained for Someone New` (12 pp, based on Master v1.0 and the Response to the External Review, 30 Nov 2026)
**Reviewer:** AEGIS · **Date:** 30 November 2026 · **Status:** internal review, not for outbound use
**Method:** every figure recomputed from the document's own inputs; every regulatory sentence checked against the consolidated text of Implementing Regulation (EU) 2019/1793 (as at 30 June 2026) and the Spices Board advisory of 18 Dec 2025 for Great Britain; cross-checked against `docs/INVICTUS_FULLSTACK_ARCHITECTURE_v1.md` and `AEGIS.md`.

**No currency amounts.** Every monetary value in the subject document is an `ASSUMPTION`: no measured cost, no invoice and no willingness-to-pay test stands behind any of them. None is therefore repeated here. Each is referred to by name — *anchor price*, *cargo value*, *fee*, *cost to serve*, *sampling cost*, *hold cost*, *rejection loss* — and the audit is stated as relations and ratios. A ratio computed from an assumption is still a hypothesis: the percentages below tell you **which way** a claim fails, not how much money is at stake.

**Tags:** `CODEX` decided · `PROPOSAL` designed, not ratified · `ASSUMPTION` model input · `UNVERIFIED-REGULATORY` reasoned, not fetched · **`CONFIRMED`** checked against primary source this session.

---

## 0. Verdict in one page

| Judgement | Finding |
|---|---|
| As a description of what we sell | **Holds.** The best-written version of the position to date. §3's "we do not tell you whether your product is compliant" is the sentence to keep. |
| As arithmetic | **Three defects.** The published ceiling is the borrowed anchor multiplied out, and it disagrees with our own price list by about a fifth; the contribution floor is negative once sampling is counted, not positive; and the volume tiers cannot coexist with absorbed sampling. |
| As regulatory statement | **One material error** ("independent sampling is now mandatory"), **one narrow miss** (the consignment-identification-code requirement already closes part of the gap we claim to close), **one operational omission** (in the UK lane the certificate is issued on the Spices Board's own cleared report). |
| As an economic argument | **Unproven and, as written, unfavourable.** Against the hold cost the document quotes, at the rejection rate it states, the fee is 2.7–7.2× the expected loss it prevents. |
| As an outbound artefact | **Not shippable.** Banned vocabulary present, one soft first-claim, one absolute that a reader can falsify with a telephone call, and no liability, insurance or entity facts — which is the first thing a serious reader asks. |
| What it does best | §9. Publishing the unknowns is the strongest credibility asset in the document, and it is the part a competitor will never copy. |

---

## 1. Arithmetic audit

Recomputed from the document's own inputs: an 18 t container, a per-tonne anchor, a per-consignment fee, a cost to serve, and a sampling-plus-courier range. All five are `ASSUMPTION`. What can be checked without knowing their values is the **structure** of the arithmetic, and that is what this table does.

| # | What the document claims | Check | Result |
|---|---|---|---|
| 1 | Cargo value = 18 × per-tonne price | unit multiplication | ✅ |
| 2 | Fee ≈ 0.6% of cargo | fee ÷ (18 × per-tonne price) | ✅ at container size only |
| 3 | A 5 t consignment pays 2.2% | same fee ÷ (5 × per-tonne price) | ✅ |
| 4 | 17,350 t ≈ 964 containers | 964 × 18 | ✅ |
| 5 | Published ceiling = the full turmeric share | ceiling ÷ tonnage | ⚠️ returns the anchor **to the unit** — see 1.1 |
| 6 | Contribution "about −5 to +100" across the sampling range | fee − cost to serve − sampling | ❌ floor ignores the top of the range; contribution is negative at the low end |
| 7 | Contribution "0–31%" | as above, as a share of the fee | ❌ should read **−9% to +31%** |
| 8 | Ceiling corrected from the earlier figure | ratio of the two | ✅ "about 20%" is right |
| 9 | Review: 21 findings | 11 + 5 + 2 + 3 | ✅ |
| 10 | 46 decisions in the register | matches the 46 decisions in the governance register | ✅ |
| 11 | Two-year SOM at list price | SOM ÷ fee = **~1,333 verdicts** against **964 containers** in the entire market | ❌ needs extension revenue stated as arithmetic, not narrative |

### 1.1 The ceiling is the anchor restated, not a market measurement

Divide the published ceiling by the tonnage and the answer is the borrowed per-tonne figure **exactly** — the same figure the document itself flags as unmeasured. Per container that anchor yields a fee about **20% above** the one on our own price list.

So the ceiling is not an independent estimate that happens to be large. It is the anchor multiplied out, and it disagrees with the price list by the same order of error the external review already forced us to correct once.

**Fix:** state both bases and never one — *"at list price, 100% of the turmeric market is the entire container universe; on the per-tonne anchor it is about a fifth more, and the anchor is unmeasured."* Keeping one number hides a 20% disagreement between two of our own figures, which is exactly the criticism §9 invites.

### 1.2 The volume tiers cannot live with absorbed sampling

| Tier | Fee, indexed to the standard tier | Left after cost to serve | After sampling |
|---|---|---|---|
| Standard | 1.00 | ~72% of the fee | negative at the low end, positive at the high end |
| 50+/yr | ~0.66 | ~58% | **negative across the whole range** |
| 200+/yr | ~0.50 | ~44% | **negative across the whole range** |

The document presents pass-through versus absorbed as an open choice. It is not open at the volume tiers: **at both discount tiers the absorbed sampling range exceeds everything left of the fee.** Say so, and the choice collapses to pass-through with one exception (pilot consignments), which is a decision, not a debate.

### 1.3 The economic engine — the number the sales argument avoids

The document uses a per-container hold cost in one section and a 3% rejection rate in another, and never multiplies them.

| Loss per event | Expected loss at 3% | Price as a share of it |
|---|---|---|
| hold only, low end | a fraction of the fee | price is **7.2×** the risk |
| hold only, high end | a small multiple of the fee | price is **2.7×** the risk |
| cargo rejected | many times the fee | price is **~20%** of the risk |

Break-even probability at list price is about **22%** against the low-end hold and about **0.6%** against a rejected container.

**Conclusion:** the product is only rational for the exporter if the thing being avoided is a **rejected or destroyed consignment**, not a delayed one. Every sentence that sells against the hold cost undermines the price by an order of magnitude. The explainer should sell against the loss of the cargo and the buyer, and should stop quoting the hold cost as the headline pain.

**Also note:** 20% of consignments are physically checked and the rejection rate is 3% of *submissions* — so among checked consignments the rejection rate is **15%**. If that is the real conditional figure, the numbers change materially and the document should say which denominator it is using.

---

## 2. Regulatory audit

| Claim in the explainer | Status | Evidence | What must change |
|---|---|---|---|
| Turmeric from India into the EU needs an official certificate plus an accredited analytical report per consignment | `CONFIRMED` | 2019/1793 Art. 10–11: Annex II goods require an official certificate (Annex IV model) and sampling/analysis results from an ISO/IEC 17025 laboratory | Keep; add the article reference |
| 20% of consignments get identity and physical checks | `CONFIRMED` | Turmeric, Annex II, 20%, hazards: pesticide residues **and** ethylene oxide | Keep; name both hazards |
| UK regime in force 1 Jan 2026 covering pesticide residues and ethylene oxide | `CONFIRMED` (directionally) | Spices Board advisory, 18 Dec 2025: 0910 spices moved from GB Schedule 1 to Schedule 2; analytical report for PRs and EtO; GB check frequency raised to 20% | Keep; cite the advisory, not "a similar regime" |
| Rules changed three times in 2026 | `UNVERIFIED-REGULATORY` | At least one confirmed: Implementing Regulation (EU) 2026/1206 split the single Indian dried-spices entry by commodity and CN code | Either count them with citations or write "changed again in 2026" |
| **"Independent sampling is now mandatory"** | ❌ **NOT SUPPORTED** | The Regulation requires *results of sampling and analysis by an accredited laboratory*. It does not require a third-party sampler appointed separately from the lab. Sampling adequacy is governed by the sampling method (Directive 2002/63 practice), not by the sampler's corporate independence | **Rewrite.** See 2.1 — this is the load-bearing sentence for the margin argument |
| "Nobody can prove the report was not recycled from another shipment" | ⚠️ **OVERSTATED** | Art. 10(4) requires the sampling and analysis results to **bear the consignment identification code**; Art. 11(2)(b) requires the certificate to bear the same code | **Narrow the claim.** See 2.2 |

### 2.1 The sentence to delete

> "Independent sampling is now mandatory, which changes the margin."

Two things are true and one is not. True: sampling and analysis by an accredited lab is required, and the certificate is issued against a cleared report. Not true: that *we* must appoint an independent sampler, or that a sampler separate from the testing lab is a legal condition.

This matters commercially, not pedantically. The whole margin story is "sampling is now compulsory, so it must be priced". If a reader who knows the file checks that sentence — and the reader who matters does — the rest of the document loses authority, and the sampling line looks like a cost we invented to justify a price.

**Replacement:** *"Sampling and analysis by an accredited laboratory is a condition of entry. An independent sampler, appointed by us and not by the exporter, is our own rule, not a statutory one — and the page says so."*

That version is stronger. It shows we know the difference between the law and our policy, which is the exact discipline the verdict pages claim.

### 2.2 The UK lane makes the certificate issuer and the lab the same body

Under the Spices Board's own process the Official Certificate for Great Britain is issued **on the basis of a cleared analytical report issued by the Spices Board**. In that lane, the "circular evidence" the explainer is built on — a lab sampling what the same lab tests — is created by the state, and is not fixable by adding a sampler to our bundle.

Consequences the document must absorb:

- The issuer allow-list must contain a state body, not only private labs, and the "independent of the testing lab" rule in the architecture's sampler allow-list cannot be applied literally in the UK lane.
- What our sampler adds there is **a record the state does not produce** — increments, mass, seal, custody — not an independence the regime lacks. That is a real, saleable, narrower thing.
- The EU lane differs: the certificate is issued by the Indian competent authority against an accredited lab report, so separate sampling is meaningful.

### 2.3 What the regulation already does for us, and what it leaves

`CONFIRMED`: the consignment identification code must appear on both the analytical results and the certificate. So "the report was issued for some consignment" is already enforced on paper.

The residual, defensible gap is narrower and better:

1. The code is an **assertion on a form**, checkable only by contacting the issuer.
2. Nothing records **how the sample was drawn** — increments, mass, container, seal — so a compliant-looking report can rest on an unrepresentative sample.
3. Nothing binds the **rule version in force on that date** to the decision, so a clean result cannot be shown to have been judged against the limits that applied.

Selling (2) and (3) is credible. Selling "nobody can prove these documents are genuine" is not, because the regulation has already moved partway and the reader can check.

---

## 3. Positioning audit

### 3.1 PASS and FAIL undo the sentence the document is built on

§3 says we do not tell you whether your product is compliant. §3.1 then sells a verdict of **PASS** or **FAIL** against statutory limits. A pass/fail against a legal limit *is* a compliance statement, whatever the disclosure string says; the string is read after the label, and the label is what travels in an email.

The document already admits the same problem for the word *adjudicate* ("may read as an accredited conformity-assessment activity"). The label is a bigger exposure than the word, because PASS/FAIL is what a bank, an insurer and a buyer will quote.

`PROPOSAL`, cheapest fix that keeps the product intact:

| Today | Proposed | What it says |
|---|---|---|
| `PASS` | `SUFFICIENT` | The evidence supports the claim, for the analytes tested |
| `HOLD` | `INSUFFICIENT` | Evidence is missing, inadmissible or out of scope — a remedy exists |
| `FAIL` | keep `FAIL` **only** as a computed comparison field, not as a verdict label | `limit_exceeded: {analyte, limit, measured, margin}` |
| `BLOCKED` | `CLOSED` | No verdict is possible and none will be issued |

Do this before counsel reviews "adjudicate", because it is the same question and one review should answer both.

### 3.2 The free-importer funnel is adversely selected

§5: the exporter pays, the bundle carries a free link, therefore "acquiring importers costs us close to nothing".

The exporter decides whether the link is shared. An exporter holding a HOLD does not share it. So the importer only ever sees favourable bundles — and a buyer who learns that every bundle he receives is favourable learns **nothing from the bundle**. The free channel is a distribution mechanism, not an assurance mechanism, and at zero cost it also produces zero signal.

**Fix, and it is a product change, not a copy change:** make the token resolve to the **lot's verdict history** (count and dates of verdicts, with the unfavourable ones shown as "insufficient evidence, remedied on <date>"), not only the bundle that was shared. Otherwise the buyer's rational inference is that we are a marketing channel for the exporter, which is the exact capture risk §7 exists to answer.

### 3.3 "Compliance as a service" in the glossary

`CaaS — Compliance as a service`. The one product we say we do not sell is named as the product, in the glossary, in the document's own words. Replace with *per-verdict evidence review* and let the acronym die.

### 3.4 The public verify page publishes the processor's identity

The explainer promises a page "free to anyone, with no login". The architecture requires `Subject` to carry **origin and processor**. A processor is a legal name. So the token — printed on shipping documents and shared with buyers — resolves to an unauthenticated page that names a party, in a system whose fourth invariant is that counterparty identity never leaves Zone L.

This is a `P0`-class conflict between P4 and the partition, and it is in the document as a selling point.

**Fix:** the public page shows origin **region**, CN code, quantity band, rule hash and effective date, verdict, evidence count, timestamp. Processor and exporter identity appear only inside an authenticated scope the exporter authorises. Nothing else changes.

### 3.5 Absolute that a reader can falsify in one call

> "Nobody downstream can easily prove that those documents are genuine."

A buyer can telephone the lab. Say instead: *"cannot be checked cheaply, at distance, and years later, without contacting the issuer."* Same point, survives a sceptic.

---

## 4. Consistency with the architecture baseline

| Explainer says | Architecture v1.0 says | Resolution |
|---|---|---|
| "Independent sampling: an approved third-party sampler draws and seals every lot sample. We never seal our own." | §14: *does the sampler sit inside our bundle or beside it* is **the one open question**, and it changes the claim string | The explainer has silently decided it. Either ratify "inside" now, or write "an independent sampler is named for each lot and the seal matches" — the weaker, true version |
| "Independent sampling is now mandatory" | P1 treats sampling as our policy, enforced by the sampling plan in the rule pack | Explain elsewhere in the same document; never call a policy a statute |
| "A public verification page attached to the cargo, free to anyone" | `Subject.processor` is a required field; Zone L holds legal names | See 3.4 — the page needs a field allow-list |
| "No refund if the result is a HOLD" | Neutrality rests on the fee not depending on the outcome | Right principle, wrong absolute: refund the fee when the HOLD is attributable to our own error, and say so. Otherwise the neutrality claim and the refund clause read as one-sided |
| "Published hold rates by exporter group, with denominators shown" | Zone C has no counterparty names | With pilot volumes a per-group rate identifies one exporter. Add a minimum denominator and publish the threshold |
| "The report is real and was issued by an accredited lab" is one of four unprovable things | P2 checks accreditation ref and scope, and the issuer allow-list | Consistent — but the explainer should say *we* check it, not that it is unprovable |

---

## 5. Vocabulary and copy

| Occurrence | Location | Problem | Replacement |
|---|---|---|---|
| "end-to-end" | §3, inside a negation | The ban applies to outbound artefacts including negations — it puts the word in full-text search and in the reader's head | "traceability" |
| "numbers guaranteed identical" | §4 step 2 | `guaranteed` is forbidden; the guarantee is also untrue as written — the diff test is what makes it true | "numerics preserved byte-identical, enforced by a diff that blocks the lot if any token changes" |
| "We state the small number before anyone else does" | §5 | A first-claim wearing a humility costume | "We publish the small number next to the large one." |
| "approved third-party sampler" | §7 | `approved` reads as accreditation | "allow-listed sampler" |
| "Compliance as a service (CaaS)" | Glossary | Names the product we disclaim | "per-verdict evidence review" |
| "per consignment per consignment" | Price table, unit column | Duplicated | "per consignment" |
| "12 Indian competitors" surveyed | §8 | Seven Indian firms are named plus "and others"; the 12 is uncheckable | "seven Indian firms named below, and others reviewed but not named" |
| `safe`, `certified`, `blockchain` | various | All inside negations, acceptable — but a scanner will count them | Keep, and add a scanner allow-list so the ban check stays at zero for real hits |

**Layout:** the scope table in §3 breaks across pages 3–4 with the header row orphaned from two of its three rows. A three-row table with no header above two rows reads as a different table.

---

## 6. What a serious reader will ask and the document does not answer

| Question | Why it decides the purchase | Where it belongs |
|---|---|---|
| **Who is the legal person, in which jurisdiction, with what registration?** | An exporter is being asked to buy a judgement from a company he cannot identify | §1 or §8 |
| **What is the liability cap, and who insures a wrong PASS?** | A per-verdict fee set against the value of a full container, plus consequential loss, is an uninsurable asymmetry until it is capped. The document calls insurance "a condition of credibility" and then never mentions it again | §5 or §7 — the premium is a cost of sale and belongs in the unit economics |
| **What happens if a PASS is later shown wrong?** | The recall path (DISPUTED → RECALL) exists in the architecture and is absent here | §7 |
| **What is the ISO/IEC 17029 scope, and what changes at year 2?** | The accreditation is the difference between a decision and an opinion, by the document's own words | §7 — one column: now / after accreditation |
| **If we close, who holds the archive?** | Level 3 replay needs the archive; the bundle alone gives Levels 1–2 | §7 or §9 |
| **Data protection, retention, deletion** | The importer is a data subject in an EU-facing process | §7 |
| **Currency and FX, and which figure is a price and which is a cost** | Fee quoted in one currency, cargo in another, costs in a third — and none of the three is measured | price table footnote |

Two of these — the liability cap and the entity — are not documentation gaps. They are prerequisites for the first invoice.

---

## 7. Ranked fix list

| # | Fix | Effort | Consequence of skipping |
|---|---|---|---|
| 1 | Delete "independent sampling is now mandatory"; restate it as our policy | 2 lines | The document's most checkable claim is wrong, and it is the sentence the margin rests on |
| 2 | Rebase the value argument on cargo rejection, not on the hold cost | 1 paragraph | The price looks 3–7× the risk it prevents, to any reader who multiplies |
| 3 | Publish both ceiling bases (list-price extraction and the unmeasured anchor) | 2 lines | Repeats the 20% overstatement the external review already corrected |
| 4 | Correct the contribution range to −9% to +31% of fee | 1 line | A wrong floor in the only honest table in the document |
| 5 | Close the sampling-choice question at the volume tiers (pass-through) | 1 line | Volume customers are sold at a loss |
| 6 | Field allow-list on the public verify page | design | A `P0` partition breach sold as a feature |
| 7 | Narrow the four unprovable things to the three the regulation leaves open | 1 paragraph | Overclaim in the opening that a buyer can check |
| 8 | Add entity, liability cap, wrong-PASS path, insurance | 1 page | The reader concludes the company has not thought about being wrong |
| 9 | Publish the verdict history behind the token, not just the shared bundle | product | The free channel carries no signal |
| 10 | Vocabulary pass: end-to-end, guaranteed, "before anyone else", CaaS, approved sampler | 10 minutes | Outbound artefact breaches its own ban list |

---

## 8. What to keep, without editing

- §3's claim sentence, and the "we do not test, certify or trace" paragraph. This is the clearest articulation of the position in any document we hold.
- The scope table (SAMPLE / LOT / PROCESS·SYSTEM) with the failure each prevents. Three rows, total clarity, no adjectives.
- The statutory-versus-policy split on every reason code, including the worked example ("a three-bag sample cannot release an eighteen-tonne lot" is our policy, not a law). This is the single most credible thing in the document.
- §9 in full. Publishing the unknowns before anyone asks is worth more than any claim in §6.
- The refusal to blend trading margin and recurring revenue into one ARR figure.
- "The importer arrives for free" as a distribution idea — it needs §9's defect fixed, not deletion.

---

## 9. The one thing to change before this goes to any stranger

**The problem statement.**

Today: *"Nobody downstream can easily prove that those documents are genuine, current, not recycled from another shipment, and actually describe this specific cargo."*

That sentence is checkable, and the regulation has already answered two of its four clauses: the certificate and the analysis must both bear the consignment identification code, and both are issued against an accredited report. A reader who knows Article 10 will read the opening paragraph as a company that has not read the file — and will then discount the four things that are genuinely hard.

**Replacement:**

> When a consignment crosses a border it carries a certificate and a laboratory report. Both must be issued against a consignment code, and both are. What none of them records is how the sample was drawn, which rule version was in force on the date of the decision, and whether the evidence offered is sufficient for the claim being made about *this* lot rather than a clean sample of it. That record is what we sell, and we make it checkable years later, offline, without our servers.

Same product, defensible line by line, and it makes the sampling record — the part we actually own — the centre of the argument rather than a cost line looking for a justification.

---

## 10. One-page summary

- The position is right, the arithmetic has three structural defects, and one regulatory claim is false as written.
- "Independent sampling is now mandatory" — delete. Sampling and accredited analysis is the requirement; an independent sampler is our rule.
- The published ceiling is the borrowed anchor multiplied out. At list price the entire market is smaller than the ceiling implies, by about a fifth. Print both bases.
- Contribution is negative at the low end of the sampling range, not −5; absorbed sampling makes every volume tier a loss.
- Against the hold cost the document itself quotes, the fee is 2.7–7.2× the expected loss. Sell against the cargo, not the delay.
- None of these amounts is measured. The document should say so once, plainly, and stop printing them as though they were prices.
- PASS/FAIL reintroduces the compliance judgement the document disclaims. Rename before counsel sees "adjudicate".
- The public verify page currently names the processor. Add a field allow-list.
- The free-importer channel is adversely selected while the exporter controls sharing. Publish verdict history behind the token.
- Missing and prerequisite to invoicing: the entity, the liability cap, the wrong-PASS path, the insurance premium.
- Keep §9 exactly as written. It is the reason a serious reader keeps reading.
