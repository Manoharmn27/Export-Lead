# INVICTUS-CORE · Physical Seal Verification v1

**How to prove that a sealed sample jar was not opened between the draw and the lab.**

Prepared for Manohar MN (Node 0) and the squad · 30 December 2026 · internal working note. Status of decisions: see `governance/OD_REGISTER.md`.

## 1 · Short answer

Use a **two-layer seal** on each jar:

1. **Induction foil liner** bonded to the jar rim. Opening breaks the foil.
2. **Serialized VOID label** bridging the cap and the jar. Removal leaves "VOID" marks.

Both layers are cheap and fast. Add a numbered mechanical seal only when the buyer or the lab asks for it.

The seals prove nothing by themselves. They work only with three records:

- a **central seal register** with one entry per serial,
- a **signed photo** of each sealed jar, taken on the paired phone,
- a **lab receipt check** before the jar is opened.

## 2 · Seal stack

| Layer | What it is | What opening does | Rough cost per jar |
|---|---|---|---|
| 1 | Induction foil liner on the rim | Foil is cut or lifted; no seal left | INR 2-5 |
| 2 | Serialized VOID label over cap and jar | Label tears and shows "VOID" | INR 3-12 |
| 3 (optional) | Numbered mechanical seal | Seal body or wire breaks | INR 25-60 plus a cap and jar made for it |

Packaging (jar, cap, carton) is about INR 15-40. Total per sealed jar is about **INR 30-90**.

Layer 3 needs a purpose-made cap and jar. Do not force a mechanical seal onto an ordinary jar: it can crack the glass and cause a leak.

## 3 · How the check runs, stage by stage

### Step 1 · Seal register

One record per serial:

| Field | Meaning |
|---|---|
| Serial | Number printed on the VOID label (and on the mechanical seal, if used) |
| Lot and sample | The lot and sample the serial is issued for |
| Jar role | LAB, BUYER or REFERENCE |
| Status | Issued, applied, damaged, voided or returned |
| Photo record | Fingerprint of the signed capture record |

Rules:
- A serial is issued to one jar only.
- A second scan of the same serial is flagged.
- A revoked or unknown serial is refused.
- Unused serials stay in the register as "issued, not applied".

### Step 2 · Draw and capture (stage 3)

1. Draw increments under one written sampling plan.
2. Homogenize the composite, then split it into three jars: LAB, BUYER and REFERENCE.
3. Apply the foil liner. Check the seal is tight and flat.
4. Apply the VOID label, signed across the cap and jar by hand.
5. Photograph each sealed jar on the paired phone. The photo must show:
   - the whole jar,
   - the VOID serial, readable,
   - the foil under the cap edge,
   - the jar weight on the scale.
6. The phone makes a fingerprint of the photo and signs a record with its device key. The record holds: serial, lot, jar role, weight, UTC time, GPS, phone code.
7. Write LAB, BUYER and REFERENCE on the jar label before the photo.

### Step 3 · First record (stage 4)

The server checks the three signed records from the phone.

- Three jars present, one per role.
- All serials known and in status "applied".
- Photo and weight present for each jar.
- Times in order and GPS close to the draw point.

The phone never creates the record on its own. The server does. A missing or mismatched record stops the lot.

### Step 4 · Custody chain (stages 4 to 5)

Every handover adds one entry: who, when, where, seal condition (intact or damaged), and the scan result. Each entry is linked to the one before it, so a changed old entry breaks the chain.

A damaged seal, a broken serial or a scan mismatch stops the chain and raises CONFLICT_ESCALATE.

### Step 5 · Lab receipt (stage 5)

Before the jar is opened, the lab must:

1. Photograph the intact seal. The serial must be readable.
2. Compare the serial with the signed record.
3. Record an accession number and the date and time of receipt.
4. Open the jar only after the check passes.
5. Print the exact serial on the Certificate of Analysis (CoA) and the analytical report.

If the seal is broken on arrival, the serial does not match, or the CoA has no serial: stop and raise CONFLICT_ESCALATE. Do not test the sample.

### Step 6 · Buyer check

The buyer runs the offline checker. It repeats the chain checks: root fingerprint, seal set, photo set, custody chain and the serial on the CoA. The buyer needs no network and no account.

## 4 · What the lab agrees to in writing

The lab letter must say:

- it will photograph the intact seal before opening,
- it will record the serial and accession number,
- it will print the exact serial on the CoA and report,
- it will stop and notify us if the seal is damaged or the serial does not match.

No letter, no lab. This is the weakest point today.

## 5 · Equipment for one pilot station

| Item | Purpose | Rough cost (INR) |
|---|---|---|
| Jar, cap, induction foil liner | Layers 1 and 2 base | 2,000 |
| Serialized VOID labels (roll of 500) | Layer 2 | 1,500-3,000 |
| Induction sealer (hand-held or bench) | Bonds the foil | 8,000-20,000 |
| Label printer (thermal) | Prints serials and labels | 6,000-12,000 |
| Scale (0.1 g) | Jar weight in the photo | 1,200-2,500 |
| Scanner or paired phone | Reads serials and signs records | 0-8,000 |
| Hand tools (crimper, cutter, gloves) | Safe draw and sealing | 1,000 |
| **Total** | | **17,950-39,400** |

## 6 · Failure cases and what happens

| Case | What is seen | Result |
|---|---|---|
| Foil lifted or cut | Lab sees no intact foil | Stop, CONFLICT_ESCALATE |
| VOID label peeled | "VOID" marks show | Stop, CONFLICT_ESCALATE |
| Serial on jar does not match record | Lab finds a different number | Stop, CONFLICT_ESCALATE |
| Serial scanned twice | Register shows a second use | Flag, hold the lot |
| Unknown serial | No register entry | Refuse the jar |
| CoA has no serial | Buyer sees a missing field | Check fails |
| Photo missing or blurred | Record has no usable photo | Lot does not start |
| Seal damaged in transit | Courier or lab notes damage | Stop, new sample or new draw |

## 7 · Open items before real use

- **Lab letter.** No lab has agreed in writing yet.
- **First record owner.** The thesis says Zone R Node 5 and the architecture note v8.1 says Zone C Node 5. Fix one owner map before live release.
- **Trusted time.** A signed time source (RFC 3161) is not set up.
- **Phone keys.** Check that the chosen phone protects the signing key in hardware.
- **Rule pack.** Still unsigned. D-1, D-2 and D-3 stay open.
- **Serials.** The register format exists in the app. A real serial range and supplier are not chosen.

## 8 · What to do next

1. Manohar signs the lab letter and sends it to two NABL labs.
2. Pick the serial label supplier and order one roll of 500.
3. Buy the pilot station kit (about INR 18,000-39,400).
4. Run one dry draw with water or sand. Seal, photograph, hand to a lab contact, and check the CoA serial line.
5. Record the result in `inputs/` and update this note.
