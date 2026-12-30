# INVICTUS-CORE — PRE-SHIPMENT VERIFICATION PRICING
### One page. No jargon. No guarantee language. Just what you pay and what you get.

**Prepared for:** [Exporter / Importer Name]
**Corridor:** India → United Kingdom / European Union / Northern Ireland
**Commodity:** Turmeric (HS 0910 30 00) — other spices available on request
**Date:** [DD Month YYYY]

---

## The problem in one sentence

A single rejected spice container at a UK/EU port costs the exporter or importer
**€5,000 – €38,400** in destroyed stock, demurrage, lab re-testing, and lost
buyer trust — and most of that cost is discovered *after* the container has already
sailed.

---

## What we do

We produce a **Pre-Shipment Verification Scorecard** for your lot *before* it leaves
India. The scorecard contains:

1. **The verdict** — PASS, HOLD, or BLOCKED — evaluated against the exact rule
   version in force on your expected clearance date.
2. **The exact rule cited** — EU Regulation 396/2005 or the GB MRL Register,
   with the rule-set hash and effective date printed on the page.
3. **The lab evidence** — the SHA-256 hash of the raw lab report, bound to the
   sealed sample ID drawn at your factory.
4. **An offline-verifiable bundle** — a PDF + JSON file that your buyer, your
   bank, a border officer, or a court can re-verify **without contacting us**.

The scorecard is not a safety certificate. It is an evidence record. The
permitted statement on every scorecard is:

> *"Submitted evidence is consistent with rule set `<hash>` effective `<date>` for
> destination `<regime>` as evaluated on `<UTC timestamp>`."*

---

## What you pay

### For Exporters (per lot)

| Tier | What you get | Price |
|---|---|---|
| **Tier 0 — Trial Audit** | One lot, one COA, verdict + reason code. No bundle, no `/verify` page. | **Free** (first lot only) |
| **Tier 1 — Standard Verdict** | One lot, full dual-parser COA extraction, deterministic verdict, reason code with rule citation, PDF scorecard. | **€300 per lot** |
| **Tier 2 — Verified Bundle** | Tier 1 + offline-verifiable bundle (PDF + JSON + manifest + signature + RFC 3161 timestamp) + public `/verify/<token>` page your buyer can replay without us. | **€500 per lot** |
| **Tier 3 — Continuous** | Up to 20 lots per month, priority intake, dedicated CHA coordination, quarterly rule-change briefing. | **€6,500 per month** |

### For Importers (subscription)

| Tier | What you get | Price |
|---|---|---|
| **Importer Basic** | Verify up to 50 supplier lots per month through `/verify/<token>`. Read-only. No new bundles generated. | **€500 per month** |
| **Importer Standard** | Up to 200 lots per month + ability to request a fresh verdict on any inbound supplier lot + monthly rule-change digest for your sourcing regions. | **€1,500 per month** |
| **Importer Enterprise** | Unlimited lots + API access into your ERP / procurement system + custom rule packs for your private specifications. | **€3,500 per month + €149 per lot** |

### For Customs House Agents and Freight Forwarders

| Tier | What you get | Price |
|---|---|---|
| **CHA Partnership** | White-label `/verify` page for your clients, priority intake queue, per-client dashboard. | **€2,000 per month** + €200 per adjudicated lot |

**Payment terms:** 100% on scorecard delivery for Tier 1–2. Monthly in advance
for subscription tiers. No long-term commitment in year one.

---

## The economics in one comparison

| | Without Invictus-Core | With Invictus-Core (Tier 2) |
|---|---|---|
| Cost of one rejected container | €5,000 – €38,400 | €5,000 – €38,400 *(only if the lot genuinely fails)* |
| Cost of the verification | €0 | **€500** |
| Cost of a HOLD discovered at your factory vs. at Rotterdam | Full rejection + demurrage | Re-test before shipment, usually €340 |
| Cost of proving to your buyer that the lot passed | Email, PDF, buyer's own lab re-test | One `/verify/<token>` link, replayed offline |
| Cost of a dispute 2 years later | Lost case, no evidence trail | Bundle replay shows the exact rule and evidence |

**In plain numbers:** a €500 verification against a €5,000 downside is a **10:1
risk reduction**. Against a €38,400 downside it is **77:1**. The fee is less than
one day of demurrage at most EU ports.

---

## What you can do with the bundle (and what you cannot)

### You can:
- Send the `/verify/<token>` link to your buyer, your bank, your insurer, or a
  customs broker.
- Print the PDF scorecard and attach it to the shipping documents.
- Replay the bundle offline, years later, and get the same verdict.
- Show the exact rule version that was applied on the date of evaluation.

### You cannot:
- Use the scorecard as a customs clearance guarantee.
- Present it as a safety certificate, an organic certificate, or an
  ISO accreditation.
- Use it for any lot other than the one whose sample seal is recorded in the
  bundle.

If the verdict is **HOLD** or **BLOCKED**, the scorecard says so plainly and cites
the rule. If the verdict is **PASS**, the scorecard says the evidence is consistent
with the rule set — not that the product is "safe."

---

## What we need from you to start

1. **Lot details** — origin, processor, production window, quantity.
2. **Sample seal record** — seal ID, sampler name, draw date. (Our allow-list of
   independent samplers is available on request.)
3. **Lab report** — from a NABL or ISO/IEC 17025 accredited laboratory.
4. **Destination regime** — UK, EU member state, or Northern Ireland.
5. **Expected import/customs clearance date** — this determines which rule version
   is applied.

Turnaround: **24–48 hours** from receipt of complete documents.

---

## Contact and next step

**To request a free Tier 0 trial audit on your next lot:**

- Email: [contact@invictus-core.com]
- Or reply to this sheet with your lot details.

We will send back a sample scorecard on a real lot within 48 hours. No contract.
No subscription. No obligation.

---

## Scope and legal notice

Invictus-Core provides **pre-shipment evidence evaluation** against published,
effective-dated rule sets. The scorecard is a record of that evaluation. It is
**not** a customs clearance decision, a safety certificate, an organic certificate,
or an accreditation. Destination customs authorities remain the sole authority for
border clearance.

Rule sets are published on our methodology page at `/methodology` with their
content hashes and effective dates. Every scorecard cites the exact rule-set hash
applied.

---

*Invictus-Core · Zero-Trust Agri-Food Trade Infrastructure · India → UK / EU / NI*
*Permitted claim: "Submitted evidence is consistent with rule set `<hash>` effective
`<date>` for destination `<regime>` as evaluated on `<UTC timestamp>`."*