# INVICTUS-CORE · Squad Work Package v1

**Plain-English list of the technical work for each squad member.** What I can build now without the team, what the team adds later, and which decisions are needed.

Prepared for Manohar MN (Node 0) and the squad · 23 December 2026 · from the Squad Handbook (26 Nov 2026), section 4, section 11 and the Monday checklist. Decision status: see `governance/OD_REGISTER.md`.

## 1 · Short answer

**Yes. Most of the technical work can be built now, without the team.**

About 80% of the work is code, record formats and checks. I can build those here and run them on sample data with test keys.

The team adds four things later:

1. Their own node key (the private key that signs their records).
2. Real data: buyer rows, lab reports, L/C dates, sanctions list file.
3. Their review of each result (a person reads it and signs).
4. Manohar's decisions on the open questions.

A dry run on sample data shows the whole path works before any real buyer, lab or money is involved. Swapping sample data for real data is a file or form change, not a rebuild.

| # | Work item | Who | Build now? | What the team adds later |
|---|---|---|---|---|
| 1 | Buyer tracker and daily score | Bhavana | Yes | Real buyer rows |
| 2 | Lead intake with source record | Thanushree | Yes | Daily lead file |
| 3 | Buyer screen record, duplicate check, sanctions loader, do-not-contact list | Pareekshith | Yes | His node key, his review per buyer, real sanctions list |
| 4 | New deal states and the recycled lab report test | Trisha | Yes | Manohar's yes on the state list (OD-26 and a new row) |
| 5 | Pesticide panel and Spices Board report and certificate in the checker | Rakshith | Partly: code and formats yes. Real limit numbers need the circular and a signed limits table | Current circular, real limits, his review (OD-49, OD-47, OD-48) |
| 6 | Timer list (L/C expiry, 21-day document deadline, cut-offs, LEO) and proof page wording | Sayed | Yes | Real dates from the L/C and bill of lading, his node key |
| 7 | Claims check, funnel dashboard, daily task list | Aegis | Yes | None |
| 8 | Spices Board call, intros, open decisions | Manohar | No | Manohar only |

## 2 · What "without the team" means

- **Keys.** The test keyring in `keys/keyring.json` signs every record in a dry run. Each member's real node key is made later with `python -m app.keyring init --dir keys` on their own machine. Only the public part is shared, so one member can check another member's record.
- **Data.** The repo fixture (LOT-4471) and new sample rows stand in: 10 sample buyers, 1 sample lab report, 1 sample L/C timeline. All are marked DEMO.
- **Checks.** Every new record goes through the 9-stage fail-closed engine and the offline checker (16 checks today). A bad record stops at the stage that catches it.
- **Later swap.** Real rows, real reports and real keys use the same formats. No code change is needed to switch.

## 3 · Details per person

### 3.1 · Bhavana (Zone L, L1 and L2): buyer tracker and daily score

**Task in handbook:** build the first 50-buyer list from the TDB demo and the SSA and ESA member pages. Names, ports and shipment counts only. No prices. Run Lane A and Lane B. Track samples and documents.

**Status:** to build.

**Build now:**
- Buyer sheet format: buyer code (BUY-xxx), company, country, port, HS line, shipments in 12 months, lane (A or B), stage, next step date, owner.
- Stages in order: found, screened, contacted, replied, qualified, sample, quote, order.
- No price fields. The sheet refuses a file with a price or unit-value column (zone rule: her room keeps names, not prices).
- Daily score line: contacts, replies, positive replies, samples, quotes. Targets by Day 7, Day 14, Day 21 from handbook section 10.
- Stage rule: a row cannot jump to quote or order. A written quote comes only from Node 0.
- An opt-out on a row blocks every message to that buyer in the claims check.
- Sample data: 10 example rows for the dry run.

**Team step later:** Bhavana fills real rows from the TDB demo and the member pages. Manohar checks the first 10.

**Decisions:** outreach rules and opt-out wording, and Bhavana's access and NDA, have no live row in the register (the handbook's OD-12 and OD-14 were never issued). Manohar states the answer in writing. Also OD-24 (sample and lot claim strings) and OD-25 (zone boundary).

### 3.2 · Thanushree (Node 3): lead intake and source record

**Task in handbook:** ingest the daily lead sheet and keep a record of where each fact came from.

**Status:** to build.

**Build now:**
- Intake file format: one row per buyer fact. Fields: buyer code, field name, value, source name, source link or reference, date seen, who collected, customer label.
- Import check: refuses a row with no source. Refuses a row with a price field in Zone L. Stores the source for each field, not one source for the whole row.
- Each import writes a signed import record: time, node 3, row count, file fingerprint.
- Output: lead records with a per-field source, ready for the screen step.

**Team step later:** daily file from the TDB export and manual research. Thanushree's node key signs the import.

**Decisions:** OD-10 is ratified (customer label on every record). No new decision needed.

### 3.3 · Pareekshith (Nodes 1 and 4): screen record and do-not-contact list

**Task in handbook:** remove duplicates, check sanctions, issue the signed "buyer checked" note, keep the do-not-contact list.

**Status:** to build.

**Build now:**
- Duplicate check: same company name, same domain or same VAT number gives HOLD and shows the matching record.
- Screen checklist record: company register check (Companies House, VAT and EORI), sanctions hit, website and domain check, do-not-contact hit, result (clear, hold or stop), date, signer.
- Signed note: the screen result record is signed by the Node 4 key. The stage engine refuses a sample step without a clear screen result.
- Sanctions check: a loader for a free list (OpenSanctions or an official list download). Offline mode uses a test list of 20 names.
- Do-not-contact list: append-only. An opt-out from any buyer adds the row and blocks later outreach in the claims check.

**Team step later:** real sanctions list file, Pareekshith's node key, his review of each buyer. The record shows his check. It is not a legal clearance.

**Decisions:** OD-03 is ratified (exit paths for HOLD and EXPIRED). The build follows it. No new decision needed.

### 3.4 · Trisha (Node 2): new deal states and the recycled lab report test

**Task in handbook:** keep the signed log of every deal step. Add the new deal states. Test that a recycled lab report is caught.

**Status:** to build. The signed log of deal steps already exists.

**Build now:**
- Five new deal states: sample qualified, order locked, L/C reviewed, shipped, documents presented. Each state has allowed moves and a refusal code. The 9 stages stay as they are.
- Recycled lab report test: a report made for lot A, shown again for lot B, fails closed. The check compares report id, lot id, sample seal id, lab and date window. The test builds two lots and reuses one report.
- Log check: every step writes an append-only signed entry (time, node, stage, record fingerprint). A changed old entry breaks the chain check.

**Team step later:** Trisha's node key and her review of the state list.

**Decisions:** OD-26 is a proposal (adds withdrawn, cancelled, disputed, partially shipped, settled). The five new deal states above need a row of their own, or an extension of OD-26. OD-02 is ratified: Trisha maintains the shared checks.

### 3.5 · Rakshith (Node 5): pesticide panel and Spices Board papers in the checker

**Task in handbook:** add the pesticide panel and the Spices Board analytical report and official certificate to the checker.

**Status:** partly. Build the code and the formats now. The real limit numbers wait.

**Build now:**
- Rule pack fields for the turmeric corridor: pesticide panel (each pesticide with its limit), ETO, aflatoxin, Sudan dyes (powder), each with its source circular number and date.
- Input format for the Spices Board analytical report and the official certificate: report id, lab, sample seal, lot, parameters, results, certificate number, issuing officer, date.
- Checker logic: our NABL lab report is the pre-check. The official papers give the final result. A missing pesticide parameter fails closed.
- Demo limits table, marked DEMO: a short panel (5 pesticides plus ETO and aflatoxin) for the dry run.

**Needs before real use:** the current Spices Board circular, the full pesticide list with limits, and Manohar's signed limits table. I will not invent limits or sign them.

**Team step later:** Rakshith reads the real report and certificate, confirms the parameters, and signs with his node key.

**Decisions:** OD-49 is a proposal (limits from Regulation (EC) 396/2005 on the clearance date; Regulation (EU) 2019/1793 is a checks list, never a limit source; every limit carries its citation). OD-47 (turmeric) and OD-48 (EU, Rotterdam) are proposals. The handbook's OD-19 was never issued. The pesticide list belongs in the signed rule pack under OD-49.

### 3.6 · Sayed (Node 6): timer list and proof page wording

**Task in handbook:** watch the deadlines (L/C, shipping cut-offs). Build the timer list, including the 21-day document deadline. Run the proof page.

**Status:** to build. The proof page exists (`/verify`).

**Build now:**
- Timer list, worked out from dates in the record: L/C expiry, latest shipment date, 21 days after the bill of lading for document presentation, 21 days after the Let Export Order, certificate validity, limits table end date.
- Timer states: OK (more than 7 days), DUE (7 days or less), LATE (passed). A LATE timer turns the deal to HOLD and blocks release.
- Proof page wording: "evidence is consistent with rule set X", and shows the official certificate number and date of issue. Never "certified by us". A word check test enforces this.

**Team step later:** real dates from the L/C and bill of lading, Sayed's node key, bank or CHA check of the 21-day rule for the actual L/C.

**Decisions:** OD-22 is a proposal (order 1: full advance; orders 2 and 3: half advance and half against the on-board bill of lading with ECGC cover; 18-20 MT: L/C at sight). OD-21 proposes Sayed as Named Deputy, which adds the second release sign.

### 3.7 · Aegis: claims check, funnel dashboard, daily task list

**Status:** to build.

**Build now:**
- Claims check script: scans a text (email, LinkedIn note, web page) for the banned outbound words and for the lines an email must have (who we are, how to opt out). A hit gives a fail code.
- Funnel dashboard: reads the tracker sheet and shows the daily score, the targets and the gap to each target.
- Daily task list: one page made from the plan and the open items.

**Team step later:** none.

**Decisions:** OD-38 is a proposal (banned words are a release gate: no outside file goes out with a hit).

### 3.8 · Manohar (Node 0): not technical

Call the Spices Board. Sign the Deputy appointment (OD-21). Sign the payment ladder (OD-22). Sign the proposals that unblock the pack (OD-47, OD-48, OD-49). Ask three contacts for introductions. I cannot do these.

## 4 · What exists in the app today

- 9-stage fail-closed engine (`app/engine.py`) with 16 unit tests.
- Gate API (`app/api.py`): lots, plans, sealed samples, official report upload, limits table, results, release, verify.
- 9-stage console at `/app/pipeline.html`, with refusal tests for all 13 fault codes.
- Offline checker with 16 checks (`/verify/{token}`) and sampler page at `/app`.
- Test keyring with one holder per class, and the demo fixture LOT-4471.

## 5 · Proposed build order

**Phase 1 (no team input):** Trisha's new states and recycled report test; Sayed's timers; Rakshith's report and certificate formats with the DEMO panel; the claims check. Check: unit tests and the 9-stage console.

**Phase 2 (sample data):** Bhavana's tracker sheet, Thanushree's intake with the source record, Pareekshith's screen record and do-not-contact list, the funnel dashboard. Check: 10 sample buyers go from intake to screen with no errors.

**Phase 3 (needs the team):** real node keys, real buyer and lab data, the current circular with the full limit list, and the signed limits table.

## 6 · Decisions these builds wait on

**Register note.** The handbook is dated 26 Nov 2026 and uses old OD numbers. `governance/OD_REGISTER.md` (v1.6, 9 Dec 2026) is the single source of truth. It records that OD-12, OD-13, OD-14 and OD-17 were never issued, and that OD-11 to OD-20 are reserved. The table below uses register ids only. Only Node 0 moves a row from proposal to ratified, with a date and an initial in the register.

| Row | Question, in short | Status | Needed for |
|---|---|---|---|
| OD-01 | Deputy control, split of keys, kill switch | Ratified for phase 1. Deputy name pending | Release of the first real order |
| OD-02 | Owner of the shared code | Ratified: Trisha maintains, Manohar is release signer | Trisha's shared checks |
| OD-03 | Exit paths for HOLD and EXPIRED | Ratified | Screen HOLD, timer LATE |
| OD-10 | Customer label on every record | Ratified | Thanushree's intake |
| OD-21 | Name Sayed Abdul Rahman as Named Deputy | Proposal, needs your signature | Gate G4, second release sign |
| OD-22 | Payment ladder | Proposal | Sayed's L/C timer, Bhavana's quote stage |
| OD-24 | Sample and lot claim strings | Proposal | Bhavana's copy, proof page |
| OD-25 | Zone boundary exemptions | Proposal | Tracker, intake |
| OD-26 | Missing lifecycle states | Proposal. The five deal states need a row or an extension | Trisha's states |
| OD-47 | Pilot commodity: turmeric | Proposal | Rule pack, analyte list |
| OD-48 | Pilot destination: EU, Rotterdam | Proposal | Pack selection, proof page |
| OD-49 | Limit source: Regulation (EC) 396/2005, every limit cited | Proposal | Rakshith's limit table, pack signature |
| New row | Outreach rules and opt-out; Bhavana's access and NDA | No row yet. State the answer in writing | Bhavana's tracker and start |

## 7 · Limits of this work

- A dry run uses test keys and DEMO limits.
- A screen result is a check record. It is not a legal clearance.
- No real buyer data, lab report or L/C is in this build.
- Dry-run records stay in memory or in local files.
- This document is not legal advice.
