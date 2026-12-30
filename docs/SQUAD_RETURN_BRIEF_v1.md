# Squad return brief — week of 23 December 2026

**For:** Node 0 (Manohar) and the squad: Bhavana, Thanushree, Pareekshith, Trisha, Rakshith, Sayed
**Date:** 22 December 2026
**Read with:** `docs/ADJUDICATION_RUNBOOK_v1.md`, `docs/ADJUDICATION_THESIS_v1.0.md`, `docs/BUFFALO_MEAT_EXPORT_ANALYSIS_v1.md`, `docs/CIS_MEAT_MARKETS_AND_ARCHITECTURE_v1.md`

## 1. Where we stopped, in five lines

1. Spice pilot: Lot 1 turmeric is with the Dutch importer; Lot 2 is in preparation with a lab.
2. Verifier: `python -m app.demo` passes 16 of 16. It uses **test keys** and a **fixture bundle**. No signed rule pack. `D-1`, `D-2`, `D-3` are open.
3. **Lot 1 status is contradictory in our own files.** One note says the Dutch importer holds Lot 1 with quality findings. An earlier note says Lot 1 is not in a supply chain yet. Both cannot be true.
4. New work: buffalo meat analysis and the six-market brief are written. The recommended first move is a service to APEDA meat plants, not trading. First market to test: Oman.
5. GIBA form is not filed. `docs/REPLY_GIBA_v3.md` is a draft. The profile copy is ready in `docs/PROFILE_COPY_v1.md`.

## 2. Node 0 decisions due before the squad starts (Day 1)

| # | Decision | Why it blocks |
|---|---|---|
| 1 | **Lot 1: which statement is true?** Write one sentence that the whole company uses, and delete the other version from every file | Bhavana cannot write to a buyer or a programme with two versions. The GIBA reply in `REPLY_GIBA_v3.md` depends on it |
| 2 | **Course track: free or premium?** | Decides whether the Wageningen line says "in progress" or "completed, certificate held". The profile copy is ready for both |
| 3 | **This week's priority: spices or meat?** | One destination, one commodity. Two tracks with six part-time people will finish neither |
| 4 | **Name the Deputy.** The seat is open since OD-01 | Two-key release does not exist until a second person holds a key. No outside buyer record can be issued without it |
| 5 | **Sign or reject the three open decisions.** For spices: turmeric, EU, FSSAI/EU rule source. For meat: buffalo (0202 30 00), Oman, FSSAI + MAFWR + i-CAS | No pack, no check. The engine refuses to evaluate without a pack, and that is correct |

## 3. Week 1 tasks by owner

"Done when" is the test. If the test fails, the task is not done.

### Bhavana — buyers and documents (Zone L, then C for figures)

1. **Write the Lot 1 sentence** with Node 0, put it in `docs/LOT1_STATUS_v1.md`, and remove the other version.
2. **Chase the GIBA form.** List exactly what is missing: partner details, financial note, commitment letter. Put it in `docs/GIBA_CHECKLIST_v1.md`. Do not send. Give the list to Node 0.
3. **Buyer one-pager for spices.** One page, plain text: the lot, the file, the check. No claim outside the approved sentence. Use the buyer-trust order: lot documents first, credentials last.
4. **Buffalo plant list.** Call 3 plants: Fair Exports Kalaburagi (APEDA/244), Taj Cold Storage Kalaburagi (APEDA/243), Al Kabeer (Sangareddy, APEDA/16). Ask the quality head one question: "For your Russia or Egypt shipments, who checks the sample-to-container link before the container leaves?" Log name, role, answer. Do not sell on the first call.

**Done when:** Lot 1 has one sentence; the GIBA checklist has every open item with an owner; three plants are logged with a named person and an answer.

### Thanushree — Node 3, directory and storage

1. **Move snapshots and audit records to persistent storage.** Today Node 3 runs on an ephemeral disk. Done when a redeploy keeps a snapshot and an audit row.
2. **Build the Oman input sheet**: MAFWR permit, halal by i-CAS, product registration with FSQC, Arabic label, CEPA certificate of origin. Add the Oman halal rule date of 1 July 2027 to the watch list.
3. **Build the Russia watch list**: the 15 approved plants, the 2 restricted, the suspensions from Rosselkhoznadzor letters. Check the list weekly and log the date of each check.

**Done when:** storage survives redeploy; the Oman sheet has a source URL and a date for every row; the Russia list has a "last checked" date.

### Pareekshith — Node 1/4, screening and custody

1. **Device enrolment test on a real phone.** Enrol one sampler device, capture one envelope, and show the gate refuses a second envelope on the same seal number.
2. **Fix the custody chain check**: the lab report must carry the seal number, or the chain stops. Write the fail case as a test.
3. **Sanctions and identity screen** for one sample plant (KYB) as a run-through. No real buyer data in Zone L.

**Done when:** three tests pass and one of them is a refusal (the system says HOLD, not PASS).

### Trisha — Node 2, governance

1. **Rule pack skeleton for the chosen destination.** Signed fields: commodity, HS code, destination, effective from, effective to, analyte list, limit, unit, source citation. Unsigned draft is fine for this week.
2. **CI gate check**: confirm that no path exists from BLOCKED to any other state.
3. **Publish the claim string** for the `/verify/` page: "Manual review — ledger anchoring and signed rule packs not yet active." One sentence, used everywhere.

**Done when:** the pack skeleton has a date and a source for every limit; the CI refusal test is in the repo; the claim string is in one file.

### Rakshith — Node 5, intake and lab read

1. **Lab letter of intent (draft for Node 0 to send):** seal number printed on the report; photo of the sealed sample on receipt; ISO/IEC 17025 scope stated on the report.
2. **Dual-parser refusal test**: two parsers disagree on a value or unit → HOLD. Include a lab result whose detection limit is above the legal limit → HOLD, not PASS.
3. **Species test plan for meat:** DNA species check recorded against the same lot name, if the destination or buyer asks.

**Done when:** the refusal tests pass; the lab letter is ready for signature.

### Sayed — Node 6, timers and the verify page

1. **MT700 / document pack parser dry run** with a sample set (invoice, packing list, BL, health certificate). No real names in Zone C.
2. **Timer check**: a release timer starts only on a PASS. It never starts on HOLD.
3. **Verify page stub**: one page per lot, with the approved claim string and the bundle link.

**Done when:** the timer test passes; the page opens from a local URL and shows the claim string.

## 4. Rules that stay in force

- AI assists, rule code verifies, evidence proves, humans release.
- No stage guesses. Missing record → HOLD.
- Zone L: no prices. Zone C: no counterparty names. Own-entity details allowed in Zone C.
- Agents and I never send mail or messages. Every outbound message is written and sent by a person.
- No claim of "live", "certified", "guaranteed" or "tamper-proof" anywhere a buyer or a programme can read it.
- One status document per fact. If two files disagree, the older one is deleted, not kept.

## 5. Friday check (26 December 2026)

Each owner reports one line per task: done, blocked, or not done. Node 0 answers the five decisions in §2. If the priority is meat, the week 2 target is one free lot record offered to one plant for one Oman-approved container. If the priority is spices, the week 2 target is Lot 2 with a lab letter signed and one rule pack signed.
