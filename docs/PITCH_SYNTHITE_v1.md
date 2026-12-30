# Synthite — first email (v5, final paste-ready)

Your v4 draft is close to send-ready. Four small edits, marked below. The word "blockchain" is on your own banned list. Here it names Synthite's own system, not ours. That use is fair. Keep it out of any sentence about Invictus-Core.

## Edits to your draft

1. "SynTerra proves farm origin on its blockchain record" → "SynTerra records farm origin". SynTerra makes the claim; do not state it as proof for them.
2. "blockchain" appears 3 times → 2 times. Cut the first one in the opening line.
3. "with cryptography" appears twice → once.
4. Add your phone and email to the signature block.

## Email to `innovation@synthite.com`

**Subject:** SynTerra proves farm origin. Who ties the sealed jar to the lab report?

Dear Synthite Innovation and Quality Team,

I am Manohar MN. I am an Indian spice exporter and the founder of Invictus-Core in Bengaluru. I have followed Synthite's work on farm-to-shelf traceability through SynTerra.

SynTerra records the harvest on a blockchain. At the other end, exporters of Indian spices and extracts face one gap at the EU port. An ISO 17025 / NABL Certificate of Analysis proves what was in the laboratory vial. It does not show a buyer or a border inspector in Rotterdam or Hamburg that the sample came from the bags in the lot. It also does not show that the report stayed unchanged after the lab released it.

We built Invictus-Core using cryptography for that step. The route in scope today is turmeric from India to Rotterdam (HS 0910 30 00).

What the record does:

- Sealing at the draw: the sampler closes the jar with a numbered tamper-evident seal. The paired phone takes a photo, makes a SHA-256 fingerprint and signs the record with an Ed25519 key. The key stays on the phone.
- Handovers: each later handover signs the step before it. The record runs from the sealed jar to the lab desk to the report. We ask the lab to print the seal number on the report.
- Rule check: the file carries a check on the analytes tested against the EU residue limits in force on the release date, such as Regulation (EC) No 396/2005. Regulation (EU) 2019/1793 sets the EU border checks for turmeric from India.
- Offline check: the buyer gets one file. The checker runs on a laptop with no internet and no account. It recomputes each fingerprint, checks each signature, repeats the rule check and lists each failed step. Change one value and the check shows it.

Where it sits with SynTerra: SynTerra records farm origin on its blockchain. Invictus-Core covers the sample-to-border end. The proof travels inside the file. No network and no account.

What is true today: Invictus-Core is a working copy. We ran it on our own sample, on one laptop and one phone, and a demo file checks in under a second. The keys today are test keys, and it is not in a live supply chain yet. One open question decides the rest: will an accredited lab print our seal number on the report?

Would your Innovation or Quality team give 15 minutes to see a working-copy file and talk about a pilot on an EU consignment?

Warm regards,
Manohar MN
Founder, Invictus-Core
Invictus Global Exports (IEC, APEDA, Spices Board)
Bengaluru, India
+91 90085 67827 | manohar.mn@invictus-global.in

## Pre-send checks

- Send to `innovation@synthite.com`.
- The checker needs Python 3 on the laptop today. Do not offer "any laptop with a browser" until the one-file HTML checker is built.
- Confirm the IEC, APEDA, Spices Board line.
- Never use "blockchain" for Invictus-Core. Only for SynTerra.
