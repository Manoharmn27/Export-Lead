# ADJUDICATION THESIS v1.0 — nine stages, one claim

**Status:** `PROPOSAL` · `UNVERIFIED-REGULATORY` · internal, Node 0 and squad.
**Owner:** Manohar MN (ELITE-MANU), Node 0. **Drafted by:** AEGIS.
**Rule source:** `docs/INVICTUS_2D_ARCH_v8.1.md`, `docs/ADJUDICATION_RUNBOOK_v1.md`, `Adjudication/INVICTUS_LOT_BINDING_SPEC_v1.md`.
**Film:** `docs/INVICTUS_CARTOON_WALKTHROUGH_v2.mp4`.
**Runnable spine:** `app/` (this repository). One command reproduces every value in §10.
**Circulate with:** `governance/OD_REGISTER.md` (`OD-46`).

---

## 0. The claim

> A lot is adjudicated when nine records exist in a fixed order, each one hashed
> into the next, and a stranger can recompute all nine from one file without
> asking us anything. Follow the nine stages below, refuse to continue when any
> check fails, and the output is an adjudication: a signed statement that the
> evidence for one sealed object is consistent with one signed rule set,
> effective on one authenticated date, for the analytes that were tested.

That is the whole thesis. The rest of this document says what each stage must
contain, gives the formula for every digest, and shows the value the formula
produced on a worked example.

Three things make the claim true, and each is testable:

1. **Order.** Stage *n* hashes a field of stage *n-1*. A later record commits to
   every earlier one. Move a value and the whole tail changes.
2. **Refusal.** Each stage has one condition that stops it. A stage never
   guesses. The default answer is `HOLD`.
3. **Replay.** Everything needed to recompute the digests sits inside the
   bundle. A reader needs the bundle and a published key, and nothing else.

Adjudication is therefore not a service we run. It is a file we can defend.

---

## 1. Definitions

| Term | Meaning here |
|---|---|
| **Lot** | One quantity of one commodity, produced at one origin, named once and never renamed. |
| **Sub-sample** | One jar drawn from the lot for one purpose: `LAB`, `REFERENCE`, `BUYER`. |
| **Seal** | A numbered, single-use strap through the jar lid. Its number exists before the draw. |
| **Capture envelope** | The signed record a field device sends for one jar. The device mints nothing. |
| **Root hash `H0`** | The one digest the gate mints from a lot's envelopes. It names the lot's evidence. |
| **Custody chain `H1..Hn`** | One digest per handoff. Each link carries the hash before it. |
| **Rule pack** | A signed table of limits, effective from one date to one date, for one destination. |
| **Clearance date** | The date the lot is expected to clear customs. It decides which pack applies. |
| **Verdict** | One of `PASS`, `HOLD`, `CONFLICT_ESCALATE`, `BLOCKED`. It answers a single question. |
| **Bundle** | The file that holds the nine records, the digests and two release signatures. |
| **Adjudication** | The verdict, the bundle and the replay that reproduces it. |

The question a verdict answers:

> Are the analytes in the submitted evidence within the limits of the rule set in
> force for this destination on this date, for the analytes tested?

Nothing else. Not the counterparty, not the price, not the buyer's appetite for
risk.

---

## 2. The failure this method removes

**The golden sample switch.** A supplier holds a lot that fails a residue test.
The supplier scoops clean material from a neighbour, posts that pouch to an
accredited laboratory, receives a genuine clean report, and ships the failing lot
with the clean report attached.

The report is real. The laboratory is real. The signature is real. The break is
in the link between the report and the physical goods.

Three links can break, and each needs its own defence:

| Break | The question it leaves open | Defence in this thesis |
|---|---|---|
| **Identity** | Is this report about this lot? | Stages 1 and 2: one lot name, one plan, one sampler. |
| **Integrity** | Is this the same sealed object that was drawn? | Stages 3, 4, 5, 6: seal, root hash, chain, locked original. |
| **Applicability** | Is this limit the right limit for this date and destination? | Stages 7, 8, 9: signed pack on an authenticated date, one table, dual release. |

A method that closes two of the three is not a weaker method. It is a method that
fails, because a reader cannot tell which part to trust.

---

## 3. The nine stages

| # | Stage | Zone | Actor | Record produced | Digest | Stops when |
|---|---|---|---|---|---|---|
| 1 | Lot identity | C mints | Node 3 + Node 4 | Lot record | `production_record_hash` | Quantity has no production basis; the name is reused |
| 2 | Screen, enrolment, plan | L | Node 4 | Screen assertion, device key, plan | `plan_hash` | Sampler off the list; device not enrolled; plan has no author or basis |
| 3 | Draw, seal, capture | L | Sampler | One envelope per jar | Signed envelope | Bad device signature; two jars on one seal; clock far from the gate |
| 4 | Gate mints `H0` | R | Node 5 | Root record + anchor | `H0` | A device offers a root hash; a seal set is not a set |
| 5 | Custody to lab receipt | L then C | Node 4 + courier + lab | Chain links + receipt | `H1..H3` | Seal changes in transit; time goes backwards; certificate lacks the seal |
| 6 | Lock and read the certificate | C | Node 5 | WORM lock + extraction record | `artifact_digest`, `extraction_hash` | Two parsers disagree on a value, unit or state |
| 7 | Resolve the pack | C | Node 2 | Pack hash + date assertion | `pack_hash` | No pack covers the date; the date has no source digest |
| 8 | Evaluate | C | Node 2 + Node 5 | Verdict + reason codes | `verdict_hash` | An analyte has no comparator; a unit cannot be converted |
| 9 | Release and bundle | R then C | Node 0 + Deputy | Bundle + two signatures | `bundle_hash` | One signature; one key class; kill switch pulled; verdict is not `PASS` |

Stage numbers in this thesis fix the order used by the code in `app/engine.py`.
The mapping to the two source documents:

| Thesis | v8.1 architecture | Runbook |
|---|---|---|
| 1 | Stage 01 (part) | S1 |
| 2 | Stage 02 + plan | S2 |
| 3 | Stage 01 | S3 |
| 4 | Stage 03 | S4 |
| 5 | Stage 04 | S5 + S6 |
| 6 | Stage 05 | S7 |
| 7 | Stage 06 | S8 (selection) |
| 8 | Stage 07 | S8 (comparison) |
| 9 | Stage 08 + 09 | S9 |

Runbook S8 carries two decisions, and this thesis splits them, because a wrong
pack and a wrong comparison need different remedies. A wrong pack needs a new
date assertion. A wrong comparison needs a new test.

---

## 4. Foundations: five formulas and what each one does

Every digest in this document comes from four small ideas. Read this section
once, and the stage sections become short.

### 4.1 Canonical bytes

A hash answers one question: *are these two byte strings the same?* So the
opening job of every stage is to turn a record into **one** byte string, the same
on every machine.

Rules used by `app/canon.py`:

- UTF-8, no byte-order mark.
- Keys sorted, no spaces, no line breaks: `separators=(",", ":")`.
- Numbers as strings at a fixed scale: `18.000`, never `18` or `18.0`.
- Times as `2026-12-11T08:14:07Z`: UTC, seconds, no offset, no microseconds.
- Coordinates as `13.08241,80.27054`: five decimals.

Two sites that hold the same record must produce the same bytes. If one writes
`18` and the other writes `18.000`, the digests differ and the gate reports a
conflict. That is the intended behaviour.

### 4.2 Length prefixing, and the collision it prevents

Plain concatenation is ambiguous:

```
"lot" + "AB" + "seal" + "C"   ->  lotABsealC
"lot" + "A"  + "seal" + "BC"  ->  lotABsealC      same bytes, different record
```

So each field is written with its name and its length:

```
field name + 0x00 + 4-byte big-endian length + value bytes
```

```python
def lp(name: str, value: str) -> bytes:
    raw = value.encode("utf-8")
    return name.encode("utf-8") + b"\x00" + struct.pack(">I", len(raw)) + raw
```

A reader now knows where each value stops, so two different records cannot
produce the same bytes by accident.

Every record type also carries a header, for example `INVICTUS_LOT_ROOT_v1`.
The header is hashed with the record, so a version 2 record can never collide
with a version 1 record on the same fields.

### 4.3 SHA-256

`sha256` takes any bytes and returns 32 bytes, shown as 64 hexadecimal
characters. Four properties carry the whole design:

- **Fixed size.** A 480-byte record and a 40-byte record both give 32 bytes.
- **One way.** The 32 bytes do not lead back to the record.
- **Any change shows.** One changed byte gives a different 32 bytes, with no
  visible pattern.
- **Same input, same output.** Two parties that hash the same bytes get the same
  digest.

We use `sha256` to prove that a record did not change. We do **not** use it to
hide the record. Nothing in this design is encrypted. The record stays readable
in the audit trail; the digest is the check on it.

### 4.4 Ed25519 signatures

A digest proves that bytes did not change. A signature proves **who** wrote
them. Each signer holds a private key and publishes the public key. Six key
classes are kept apart:

| Class | Holder | Signs |
|---|---|---|
| `vault` | Node 0 | Key material and secrets |
| `rule` | Node 2 | Rule packs |
| `release` | Node 0 | The release half of a bundle |
| `deputy` | Named Deputy | The second half of a bundle |
| `device` | One enrolled phone | Capture envelopes |
| `timestamp` | Timestamp service | The root hash anchor |

One person never holds two control classes. A bundle needs one `release`
signature and one `deputy` signature, and the verifier checks the class, not the
name.

```python
signature = ed25519_sign(private_key, message)     # 64 bytes, hex in the file
ok        = ed25519_verify(public_key, message, signature)
```

### 4.5 Set digests and the chain

Two digests cover a *list*, not a record:

```python
seal_set  = sha256("".join(sorted(seal_ids)).encode("utf-8"))
photo_set = sha256("".join(sorted(photo_sha256s)).encode("utf-8"))
```

Sort the list before hashing, so the arrival order of the jars does not change
the digest. The `photo_set` hashes the *digests* of the photos, not the image
bytes, so the photos stay outside the hash and their digests stay inside.

Then each handoff links to the one before:

```python
Hn = sha256(HANDOFF_HEADER + 0x00 + lp("link", n) + lp("actor", a) + lp("at", t)
            + lp("seal", seal_id) + lp("ref", document) + lp("prev", H(n-1)))
```

Three properties come out of the shape of that formula alone:

- **Order.** `H3` contains `H2`, which contains `H1`, which contains `H0`. The
  links cannot be reordered without changing every later digest.
- **Completeness.** A link cannot be dropped. A gap breaks the recomputation at
  the next link.
- **Seal binding.** The seal number sits inside every link. A number that
  changes between links breaks the chain at that link.

### 4.6 What these formulas cannot do

- A hash chain proves **order and completeness, not honesty**. A dishonest
  sampler who seals an honest-looking jar produces a perfect chain.
- `H0` is minted by us. A reader trusts that one act. Every digest after `H0`
  can be recomputed by a stranger.
- A signature proves which key signed. It does not prove that the key holder was
  careful, sober or alone.
- A sample does not prove that every bag of the lot is the same. The bundle
  prints that limit in plain words, in `non_claims`.

Say all four on the methodology page. A reader who finds one of them unstated
stops trusting the other three.

---

## 5. The nine stages in detail

Each stage below gives: the purpose, the actor, the physical procedure, the
software procedure, the record, the formulas, the worked value, the refusal
codes, and the test that proves the refusal works.

Every worked value comes from `python -m app.demo`. Run it and compare.

### Stage 1 — Lot identity

**Purpose.** Give the lot one name, one quantity and one production basis, so
every later record points at the same object.

**Actor.** Node 3 locks the buyer order. Node 4 holds the exporter registry and
the identity vault.

**Physical procedure.**
1. The buyer places an order. The order states a quantity, a commodity and a
   destination.
2. The exporter presents the production record: what was produced, where, when,
   how many bags.
3. The surveyor confirms the bags exist at the stated place.

**Software procedure.**
1. Read the order and the production record.
2. Check that the lot quantity comes from the production record, not from the
   order. Order quantity and lot quantity differ by wastage, and that difference
   is exactly what a buyer disputes.
3. Build the supplier token from the supplier id and the vault salt.
4. Hash the production record.
5. Refuse the lot id if it was used before. A minted id is never reused.

**Record.**

| Field | Rule |
|---|---|
| `lot_id` | Minted once. Never reused. Never renamed. |
| `supplier_token` | Keyed digest. The name stays in Zone L. |
| `supplier_name` | Stays in Zone L. Redacted before any export (`C-12`). |
| `origin`, `production_date` | From the production record. |
| `quantity_mt` | Decimal, three places, from the production record. |
| `order_qty_mt` | Stored next to it, marked as not the lot quantity. |
| `production_record_hash` | Digest of the production record bytes. |
| `buyer_ref` | Zone C reference. Carries no price. |

**Formulas.**

```python
supplier_token        = "SUP-" + sha256(f"{vault_salt}:{supplier_id}")[:16].upper()
production_record_hash = sha256(canonical_json(production_record))
```

The token is a keyed digest. Without the salt it does not lead back to the name.
The same supplier gives the same token, so lots can be grouped across a year
without moving a single name across a zone boundary. This is pseudonymisation,
not encryption: there is no way to recover the name from the token, by design.

**Worked value.**

```
supplier_token         SUP-9279CE561785F18F
production_record_hash f47b396fe529500d3b8f41db7a02e96acd85d79068f231913c7dd0f104918bc2
quantity_mt            18.000
```

**Refusal codes.** `LOT_ID_REUSED` · `LOT_QTY_INVALID` · `NO_PRODUCTION_BASIS` ·
`LOT_QTY_NO_BASIS`.

**Test.** A lot id already in the register is refused, and no record is written.
A quantity that does not match the production record is refused.

**What it proves.** This lot is one object with one quantity and one production
document. **What it does not prove.** That the bags hold what the record says.

---

### Stage 2 — Screen, enrolment and the written plan

**Purpose.** Put the sampler, the device and the plan on record **before** the
draw, so the result has to match the record instead of the record matching the
result.

**Actor.** Node 4.

**Physical procedure.**
1. Name the sampler. The sampler comes from the allow-list, or from an
   accredited surveyor under contract.
2. Confirm the sampler is not a contact of the supplier and does not work at the
   laboratory that will test this lot.
3. Enrol the phone: one device key, one holder, one screen.
4. Write the plan: how many increments, from which bags, at which positions,
   what mass, composite or split, who authored it, and on what basis.

**Software procedure.**
1. Look up the sampler on the allow-list as of today.
2. Check the independence flags. A supplier contact stops the stage.
3. Check the accreditation reference against the list entry.
4. Check the device key is enrolled and signed a screen assertion with a stated
   expiry.
5. Check the plan: author, basis, increments, one jar per sub-sample, positive
   mass, and this lot's id.
6. Hash the plan.

**Formulas.**

```python
plan_hash = sha256(canonical_json(plan_document))
screen_assertion = {"not_after": ISO_8601, "signed_by": "NODE-4"}
device_key       = Ed25519 public key, enrolled to one sampler
```

The plan hash enters `H0` at stage 4. So the plan cannot change after the draw
without breaking the root hash, and the plan itself stays readable in the bundle.

The plan is `POLICY`, not statute. A three-jar sample does not hold an
eighteen-tonne lot by law. It holds it by our written rule, with a named author.
The verdict must print which basis it used (`OD-45`).

**Worked value.**

```
plan_id     sample_plan_v3
increments  15
jars        3
plan_hash   c21fec1b482e63beeaa0dac332a5f957f735495aef2d7d2a12eca6b4011df5dc
```

**Refusal codes.** `SAMPLER_NOT_INDEPENDENT` · `SAMPLER_AT_TESTING_LAB` ·
`SAMPLER_NOT_ALLOW_LISTED` · `ACCRED_REF_MISMATCH` · `DEVICE_NOT_ENROLLED` ·
`SCREEN_ASSERTION_INCOMPLETE` · `SCREEN_ASSERTION_EXPIRED` · `PLAN_INCOMPLETE` ·
`PLAN_AUTHOR_MISMATCH` · `PLAN_FOR_OTHER_LOT` · `PLAN_NO_INCREMENTS` ·
`PLAN_JAR_COUNT` · `PLAN_MASS_INVALID`.

**Test.** A plan with no basis line is refused. A sampler marked as a supplier
contact is refused before the phone opens the camera.

**What it proves.** The draw followed a plan that existed before the draw, made
by a named person who was allowed to make it. **What it does not prove.** That
the person followed the plan at every bag.

---

### Stage 3 — Draw, seal and signed capture

**Purpose.** Bind one physical jar to one number, one photograph, one time and
one device, in a record the device signs but cannot mint.

**Actor.** The allow-listed sampler, at the container.

**Physical procedure.**
1. Check the door seal against the plan.
2. Count the sacks against the plan.
3. Drive the spear into each planned bag. Note the increment number and the
   position.
4. Fill the jar. Write the jar number on the jar.
5. Close a numbered seal through the lid, in view of a second person or the
   camera.
6. Photograph the jar, the seal and the number in one frame.
7. Scan the seal number. Do not type it.
8. Sign and send the envelope.

**Software procedure.**
1. Take the camera frame. Gallery upload is disabled.
2. Compute the photo digest in memory. The photo itself never leaves the phone
   raw; the digest and the upload are paired.
3. Build the envelope. Add `captured_at` from the device clock.
4. Sign the canonical bytes of the envelope with the device key.
5. Send. The gate stamps `received_at` with its own clock.
6. The gate checks the signature, the allow-list, the seal set, the photo set,
   the plan hash and the clock window.

**Formulas.**

```python
message       = ENVELOPE_HEADER + 0x00 + canonical_json(envelope_without_signature)
signature     = ed25519_sign(device_private_key, message)
seal_photo_sha256 = sha256(photo_bytes)
skew_s        = abs(received_at - captured_at)        # gate clock minus device clock
```

Clock rule. Both clocks go into the record. Neither is authoritative alone.

| Skew | Action |
|---|---|
| Up to the soft window | Accept, no flag |
| Above the soft window, inside the hard window | Accept, set `CLOCK_FLAGGED`, keep both times |
| Above the hard window | Refuse, `CLOCK_OUTSIDE_WINDOW` |

Two set rules ride on this stage:

- **One seal, one jar.** A seal number that appears twice is refused.
- **One photo, one seal.** A photo digest that appears twice is refused.

**Worked value.**

```
BUYER      seal SL-9F3C-A71D   skew 31 s   flags ['CLOCK_FLAGGED']
LAB        seal SL-9F3C-B208   skew 31 s   flags ['CLOCK_FLAGGED']
REFERENCE  seal SL-9F3C-C55E   skew 31 s   flags ['CLOCK_FLAGGED']
captured_at 2026-12-11T08:14:07Z
received_at 2026-12-11T08:14:38Z
```

The 31-second skew is above the soft window and inside the hard window. The
gate accepts the envelopes and marks them. Both times travel in the bundle, so a
reader sees the drift and decides what it means.

**Refusal codes.** `DEVICE_SIGNATURE_INVALID` · `SIGNER_NOT_DEVICE` ·
`ENVELOPE_FOR_OTHER_LOT` · `PLAN_HASH_MISMATCH` · `SAMPLER_MISMATCH` ·
`DEVICE_MISMATCH` · `SUB_SAMPLE_UNKNOWN` · `SUB_SAMPLE_COUNT` ·
`SUB_SAMPLE_SET` · `JAR_MASS_MISMATCH` · `DUPLICATE_SEAL_ID` ·
`PHOTO_DIGEST_MISSING` · `DUPLICATE_PHOTO_DIGEST` · `CLOCK_OUTSIDE_WINDOW` ·
`GPS_SPLIT`.

**Test.** Three envelopes with one seal number between them are refused with
`DUPLICATE_SEAL_ID` at stage 3. A clock far from the gate clock is refused.

**What it proves.** This number was sealed to this jar, at this time, by this
person, on this device, and the record has not changed since. **What it does not
prove.** That the material inside the jar came from the planned bags.

---

### Stage 4 — The gate mints the root hash

**Purpose.** Turn three envelopes into one root hash, on the server, so the lot
has one name for its evidence and the phone is not the trust root.

**Actor.** Node 5, inside Zone R.

**Physical procedure.** None. This stage is server work. The jar is already
sealed and on its way.

**Software procedure.**
1. Refuse any envelope that arrives with a root hash attached. A device has no
   minting key.
2. Check the seal set is a set: no repeats.
3. Take the earliest `captured_at` and the latest `received_at` across the jars.
   State that rule in the schema, so two readers agree on which times enter.
4. Build the field list in the fixed order.
5. Hash with the header and the length prefixes.
6. Send `H0` to the timestamp service. Store the token.

**The fixed field order.** This is part of the specification, not a runtime
choice:

```
supplier_token, lot_id, plan_hash, sampler_id, accred_ref, quantity_mt,
gps, captured_at, received_at, seal_set, photo_set
```

**Formulas.**

```python
canon = b"INVICTUS_LOT_ROOT_v1" + 0x00 + b"".join(lp(f, v) for f, v in fields)
H0    = sha256(canon)
anchor = ed25519_sign(timestamp_key, H0)
```

Notes on the fields:

- `supplier_token`, never the supplier name. The digest must not spread personal
  data across a zone boundary.
- `quantity_mt` at three places. A float rounds differently on two machines.
- `gps` at five decimals. `accuracy_m` is stored beside it and not hashed:
  accuracy is a claim by the device, the position is the evidence.
- `captured_at` and `received_at` both sit inside the hash, so neither clock can
  be presented later as the authoritative one.

**Worked value.**

```
canonical_bytes        480
H0                     32da7ce10afebf8ea45d9405cd5efa9a2869fb10ad085077238bebdcefbe2646
seal_set               519105ccc4b7bb6a0a48c71e2968b655f13f3e39e3f859caed7b40023189e2cb
photo_set              af1d91a596319280878d22481d5fe90dc856c04b64d771cbe608136b9c851919
anchor, 32 hex shown   7aa26640052a057952a60241636fde1d
```

**Refusal codes.** `NO_ENVELOPE` · `H0_NOT_MINTED_AT_INTAKE` ·
`DUPLICATE_SEAL_ID`.

**Test.** An envelope that carries a pre-computed root hash is refused, and no
root is written. Re-running the same envelopes twice gives the same `H0` to the
last character.

**What it proves.** This evidence set existed in this exact form at the anchor
time, and the five attestations belong together: this sampler, this device, this
plan, these seals, these clocks. **What it does not prove.** That the sampler was
honest, or that the grain is good.

---

### Stage 5 — Custody chain to the laboratory desk

**Purpose.** Record every handoff in order, and tie the laboratory certificate to
the seal number that left the site.

**Actor.** Node 4 records. The courier and the lab counter-sign each handover.

**Physical procedure.**
1. The sampler hands the parcel to a tracked courier. The waybill number is
   written down.
2. The courier hub scans the parcel.
3. The laboratory receiving clerk inspects the seal for cuts or glue, photographs
   the unbroken seal, and enters the seal number into the laboratory system.
4. The clerk cuts the seal and tests the material.
5. The certificate of analysis carries the seal number in its header.
6. A scope statement travels with the certificate.

**Software procedure.**
1. For each handoff, check the fields, the seal number and the time.
2. Refuse a time earlier than the link before it. Time never goes backwards.
3. Refuse a seal number that is not in the seal set.
4. Refuse a link that reports a broken seal.
5. Hash the link with the previous hash inside it.
6. At the desk, check the receipt seal against the last link and the seal set.
7. Check the certificate carries the seal number and the scope statement.

**Formulas.**

```python
fields = [("link", n), ("actor", actor), ("at", ISO_8601), ("seal", seal_id),
          ("ref", document_ref), ("prev", H(n-1))]
Hn     = sha256(b"INVICTUS_HANDOFF_v1" + 0x00 + b"".join(lp(f, v) for f, v in fields))
```

The `prev` field is what makes this a chain and not a list of hashes. The
verifier checks two things for every link: the digest recomputes, **and** the
`prev` value equals the digest of the link before it.

**Worked value.**

```
H1  135355796acf1a8e6a58611ee7454654a8b0f9113637b55d5394d761f535c4cd   courier, waybill WB-77120
H2  1711044f6e5258708a6cdaa6130c6291469d2aff7aa3ea05948f405398dc681d   hub scan
H3  01102a5a73da21c170bd176384a5080d6fb9b7a781c20460af54747888b346a1   lab desk receipt
certificate seal  SL-9F3C-C55E   scope LOT
```

**Refusal codes.** `NO_HANDOFF` · `HANDOFF_INCOMPLETE` · `SEAL_NOT_IN_SET` ·
`TIME_GOES_BACKWARDS` · `SEAL_BROKEN` · `LAB_RECEIPT_INCOMPLETE` ·
`LAB_SEAL_MISMATCH` · `SEAL_CHANGED_IN_TRANSIT` · `SEAL_BROKEN_AT_LAB` ·
`COA_SEAL_MISSING` · `LAB_SCOPE_MISSING` · `LAB_SCOPE_UNKNOWN`.

**Test.** A certificate that does not carry the seal number is refused at stage
5, before anything is parsed. A lab seal that differs from the seal in transit is
refused.

**What it proves.** The route is complete and in order, and the certificate is
for this sealed object. **What it does not prove.** That the courier drove
straight to the laboratory.

---

### Stage 6 — Lock the original, then read it twice

**Purpose.** Freeze the certificate bytes, then read them with two independent
parsers and compare field by field. This is where the number enters the system.

**Actor.** Node 5.

**Physical procedure.**
1. The certificate arrives as a PDF from the laboratory, over a channel the
   laboratory can name.
2. The file is stored as it arrived. No editing, no cleaning, no OCR pass that
   replaces the original.

**Software procedure.**
1. Compute the digest of the file bytes.
2. Write the file to object storage with a compliance lock and a retention date.
3. Read the file with parser A and parser B. Record both names and versions.
4. Compare per field: value, unit and state.
5. Refuse any disagreement. Do not average, do not pick the nicer read, do not
   apply a tolerance.
6. Record the measurement uncertainty as reported. Never subtract it from a
   value to make a comparison pass.
7. Check the seal number the parsers read against the chain seal.

**Formulas.**

```python
artifact_digest = sha256(pdf_bytes)
extraction_hash = sha256(EXTRACTION_HEADER + 0x00
                         + lp("artifact", artifact_digest)
                         + lp("parsers", canonical_json(parser_list))
                         + lp("analytes", canonical_json(analyte_table))
                         + lp("grade", authenticity_grade)
                         + lp("scope", coa_scope))
```

Why two parsers, and why per field? Two independent libraries reading the same
PDF will always differ somewhere: whitespace, row order, how they write a
missing value. "Byte-identical documents" cannot be implemented, and a rule that
cannot pass its own test is not a rule. The enforceable rule is narrower and it
holds: **agreement on value, unit and state, per field, with any residual
difference escalated to a person.**

**Worked value.**

```
PDF                    65-byte stub, illustrative
artifact_digest        1b943d85bf58015e9ea408f92021e355a66d2c73b1a52c462ddc59d034db812a
parsers                pdfplumber 0.11.4 / pypdf 5.1.0
analyte_a              present, mg/kg
analyte_b              not detected, mg/kg
extraction_hash        b5941f94d18329540f41def887763e3d9a50d1631dbcc4a74c74db8feb9d3b01
```

**Refusal codes.** `PARSER_COUNT` · `WORM_NOT_LOCKED` · `WORM_RETENTION_LAPSED` ·
`AUTH_GRADE_UNKNOWN` · `EXTRACTION_CONFLICT` · `COA_SEAL_MISMATCH` ·
`NO_ANALYTE_EXTRACTED` · `GRADE_D_AT_LOT_SCOPE`.

**Test.** Two parsers that read one different unit produce `CONFLICT_ESCALATE`
and no averaged value. A certificate whose parsed seal number differs from the
chain seal is refused.

**What it proves.** These bytes existed at the lock time, and two independent
readers agree on what they say. **What it does not prove.** That the laboratory
measured correctly.

---

### Stage 7 — Resolve the pack on an authenticated date

**Purpose.** Choose one signed table of limits for one date, and prove which date
chose it.

**Actor.** Node 2.

**Physical procedure.**
1. Read the expected clearance date from a signed booking or declaration.
2. Keep the document. Its digest enters the record.

**Software procedure.**
1. Refuse a date that has no source document digest.
2. Load the signed packs for the destination.
3. Verify every signature. Refuse an unsigned pack outright, not silently.
4. Keep the packs whose window covers the date.
5. Take the pack with the latest start date, then the highest version.
6. Store the date and the pack hash together, so a replay does not repeat the
   selection.
7. Fire re-evaluation when a new pack publishes, or when the date moves across a
   boundary. A re-evaluation writes a new record and never edits the old verdict.

**Formulas.**

```python
pack_message = PACK_HEADER + 0x00 + canonical_json(pack_without_signature)
pack_hash    = sha256(pack_message)
selected     = argmax over packs where valid_from <= clearance_date <= valid_to

reevaluation_required = not (pack.valid_from <= new_date <= pack.valid_to)
```

The date decides the pack. The pack decides the verdict. So the date is not an
input; it is an assertion with a digest, a signer and a tolerance.

**Worked value.**

```
clearance_date         2027-02-14T00:00:00Z  (from booking digest)
pack                   PK-FIX-ANNEX v3
pack_hash              759775ddc45b2a35be596a60a7d85125f0171c5d824bc63ecef07a2f0b1a3f1d
rejected candidate     PK-FIX-ANNEX v2, window ended 2025-12-31
```

**Refusal codes.** `ASSERTION_WITHOUT_DIGEST` · `ASSERTION_WITHOUT_DATE` ·
`PACK_SIGNATURE_INVALID` · `PACK_NOT_RULE_CLASS` · `PACK_WINDOW_INVALID` ·
`NO_PACK_FOR_DATE`.

**Test.** A date with no source digest is refused. A date outside every pack
window is refused with `NO_PACK_FOR_DATE`.

**What it proves.** One signed pack applies, and this dated document chose it.
**What it does not prove.** That the limit in the pack is the correct reading of
the law. That is a regulatory question, and it stays `UNVERIFIED-REGULATORY`
until counsel signs it.

---

### Stage 8 — Evaluate

**Purpose.** Compare each extracted state against one comparator in one table.
Produce one outcome and a reason code for each finding.

**Actor.** Node 2 owns the table. Node 5 owns the extraction. One implementation.

**Software procedure.**
1. For each analyte in the extraction, find its comparator in the pack.
2. Refuse an analyte that has no comparator. Absence of a rule is not a pass.
3. Refuse a unit that does not match the pack unit. Do not convert silently.
4. Compare with `Decimal`. Never a float.
5. Write one row per analyte.
6. Write the outcome: `BLOCKED` if any row is above, else `HOLD` if any row is
   unresolved, else `PASS`.
7. Hash the verdict with the pack hash and the extraction hash inside it.

**Four states, no fifth.**

| State | Meaning | Comparison |
|---|---|---|
| `not_detected` | Below the detection limit | Within the limit |
| `below_loq` | Detected, below the quantification limit | Within the limit, note attached |
| `equal` | At the limit | Handled by the comparator in the pack |
| `present` | A measured value | Compared as reported |

There is no rounding of a reported value to make a comparison pass. There is no
human override of a borderline result. The exit from a borderline result is a
fresh test on a newly sealed sample, which makes a new lot lineage.

**Formulas.**

```python
within  = (state in ("not_detected", "below_loq")) or (value <= limit)   # comparator "<="
above   = state in ("equal", "present") and not within
outcome = "BLOCKED" if any_above else ("HOLD" if any_unresolved else "PASS")

verdict_hash = sha256(VERDICT_HEADER + 0x00 + lp("pack_hash", pack_hash)
                      + lp("extraction_hash", extraction_hash)
                      + lp("clearance", date) + lp("evaluated_at", ts)
                      + lp("outcome", outcome) + lp("reasons", codes)
                      + lp("rows", canonical_json(rows)))
```

**Worked value.**

```
analyte_a   present      within the pack limit
analyte_b   not detected within the pack limit
outcome     PASS
reasons     []
verdict_hash 9503c28e132bcf1caa8823291ae0f0597aeacd08ff99ec62f040e201be822605
```

The limits live in the signed pack, not in this document, so no number here can
be mistaken for a legal limit. The fixture pack holds invented numbers and says
so in every citation field.

**Refusal codes.** `VERDICT_INPUTS_MISSING` · `ANALYTE_WITHOUT_COMPARATOR` ·
`UNIT_NOT_CONVERTIBLE` · `VALUE_NOT_COMPARABLE` · `STATE_UNKNOWN` ·
`NO_ANALYTES` · and the outcomes `RESIDUE_ABOVE_LIMIT`.

**Test.** A value above the pack limit gives `BLOCKED` and no release path
accepts a signature. An analyte with no comparator gives `HOLD`.

**What it proves.** The reported values are inside, or outside, the pack limits
under one stated comparison. **What it does not prove.** That the laboratory's
method was fit for the matrix, or that the sample stood for the lot.

---

### Stage 9 — Dual release, bundle and offline verifier

**Purpose.** Turn eight records into one file that a stranger can check, signed
by two people from two key classes.

**Actor.** Node 0 holds the release key. The Named Deputy holds the deputy key.
Node 6 arms the timers and serves the verification page.

**Software procedure.**
1. Refuse release when the verdict is not `PASS`. `BLOCKED` is terminal.
2. Refuse when the kill switch is pulled.
3. Refuse one signature. Require one `release` and one `deputy`.
4. Refuse one key signing twice.
5. Assemble the manifest: lot, plan, envelopes, root, chain, lab, extraction,
   clearance, pack, verdict, claim, non-claims, related-party disclosure.
6. Hash the manifest.
7. Sign the hash with both keys.
8. Publish the public keys with the bundle.
9. Serve `/verify/{token}`. The verifier recomputes every digest from the bytes
   in the file and uses no network.

**Formulas.**

```python
bundle_hash   = sha256(b"INVICTUS_BUNDLE_v1" + 0x00 + canonical_json(manifest))
signature_i   = ed25519_sign(release_or_deputy_key_i, bundle_hash)
verify        = all(recompute(d) == stored(d) for every digest d)
                and ed25519_verify(published_key_i, bundle_hash, signature_i) for both i
                and {class_i} == {"release", "deputy"}
```

The claim string names what was checked, and stops there:

> Submitted evidence is consistent with rule set `<hash>` effective `<date>` for
> destination `<regime>` as evaluated on `<UTC>`, for the analytes tested.

**Worked value.**

```
bundle_hash 3634b8a42a38640345ad2f5d180f7e5ee559e4d99e5c0b0edd0309ebecab67df
signature  release  KEY-REL-01  d870606b4aa2bdbacf95418e3092fabc…
signature  deputy   KEY-DEP-01  eb0aac1b28e3b9d3b429c298d385dc4b…
verifier     16 checks, all true
```

**Refusal codes.** `RELEASE_REQUIRES_PASS` · `KILL_SWITCH_PULLED` ·
`TWO_SIGNATURES_REQUIRED` · `KEY_CLASSES_NOT_SEPARATED`.

**Test.** One signer gives `TWO_SIGNATURES_REQUIRED`. A pulled kill switch closes
the path. A `BLOCKED` verdict never reaches a signature.

**What it proves.** Two holders released this verdict under two classes, and the
file carries everything a reader needs. **What it does not prove.** That the
release was wise. It is a control, not an opinion.

---

## 6. Why the sequence adds up to adjudication

An argument in four steps. Each step is short, and each has a test in the code.

**Lemma 1 — every stage removes one class of doubt.**
Stage 1 fixes the object. Stage 2 fixes the authority. Stage 3 fixes the
physical act. Stage 4 fixes the evidence set. Stage 5 fixes the route. Stage 6
fixes the bytes. Stage 7 fixes the rule. Stage 8 fixes the comparison. Stage 9
fixes the claim. Remove one, and one class of doubt returns.

**Lemma 2 — the records are linked, not stacked.**
`H0` carries `plan_hash` and the seal set, so stage 4 commits to stages 2 and 3.
Each `Hn` carries `H(n-1)`, so stage 5 commits to stage 4. `extraction_hash`
carries the artifact digest, so stage 6 commits to the locked bytes.
`verdict_hash` carries the pack hash and the extraction hash, so stage 8 commits
to stages 6 and 7. `bundle_hash` covers all of it, so stage 9 commits to the
whole file. A later record that does not match its predecessor is a failed
replay, not a disagreement of opinion.

**Lemma 3 — the file stands alone.**
The manifest holds the field values, not just the digests. A verifier with no
network recomputes every digest, recomputes the verdict from the extracted values
and the pack comparators, and checks two signatures against published keys. It
needs nothing from us.

**Theorem.** If stages 1 to 9 complete, and the bundle verifies offline, then for
that sealed object, under that pack, for the analytes tested, the verdict is
supported by evidence that is ordered, complete and replayable, and the release
was authorised by two separate holders.

This is the engineering sense of "achieves adjudication", not a proof of truth.
It says: the process can be checked, and its limits are printed on the artefact.

**The four limits, printed on every bundle:**

1. The sample does not prove that every bag of the lot is the same.
2. A hash chain proves order and completeness, not honesty.
3. The root hash is minted by this gate; a reader trusts that one act.
4. A signature proves which key signed, not that the holder was careful.

**The refusals that make it work.** A method is defined by what it will not do:

| Refusal | Stage | Why it matters |
|---|---|---|
| The phone cannot mint a root hash | 4 | A stolen phone must not be able to name evidence |
| The sampler cannot be a supplier contact | 2 | Independence is a property of the person, not the app |
| One seal, one jar | 3 | A reused number breaks the link to the certificate |
| Time never goes backwards | 5 | A backdated handoff would hide a delay |
| Parsers may not be reconciled by tolerance | 6 | A tolerance is a decision with no record |
| No pack, no verdict | 7 | A missing rule must not read as a pass |
| No comparator, no pass | 8 | Silence is not a limit |
| `BLOCKED` is terminal | 8, 9 | An appeal path through code is an override |
| Two signatures, two classes | 9 | One holder is a single point of failure |

---

## 7. The attack matrix

Twelve attempts, each caught at a named stage by a named mechanism.

| # | Attempt | Stage | Mechanism | Outcome |
|---|---|---|---|---|
| 1 | Mail a clean sample to the laboratory | 3, 5 | Seal number, photo digest, certificate seal | `HOLD` |
| 2 | Cut the seal in transit, fake a new one | 5 | `SEAL_CHANGED_IN_TRANSIT` | `HOLD` |
| 3 | Reuse a seal number from an earlier lot | 3, 4 | `DUPLICATE_SEAL_ID` | `HOLD` |
| 4 | Photograph one jar twice | 3 | `DUPLICATE_PHOTO_DIGEST` | `HOLD` |
| 5 | Backdate the phone clock | 3, 4 | Both clocks inside `H0`; window check | Flag or `HOLD` |
| 6 | Mint a root hash on the phone | 4 | `H0_NOT_MINTED_AT_INTAKE` | `HOLD` |
| 7 | Edit a courier timestamp in the database | 5, 9 | Chain recomputation fails at that link | Failed replay |
| 8 | Upload a clean certificate from an earlier month | 5 | Certificate lacks this seal number | `HOLD` |
| 9 | Change a residue figure inside the PDF | 6 | Locked artifact digest and two parsers | `CONFLICT_ESCALATE` |
| 10 | Supply a late date to reach a softer pack | 7 | Date needs a source digest; window check | `HOLD` |
| 11 | Release alone, without the Deputy | 9 | Two classes required in the verifier | Refused |
| 12 | Re-sign a `BLOCKED` verdict | 8, 9 | `BLOCKED` is terminal; verdict is immutable | Refused |

Attempt 9 deserves a note. Editing a PDF changes its bytes, so the locked digest
stops matching. If the editor also rewrites the bundle, the two signatures stop
matching, because the signatures cover the manifest hash. To pass, the attacker
needs both private keys, one of which is hardware-held by a second person.

---

## 8. States, reason codes and exits

| Verdict | Meaning | Exit path | Who may clear it |
|---|---|---|---|
| `PASS` | Evidence is consistent with the selected pack | Release | Node 0 + Named Deputy |
| `HOLD` | An input is missing, unverified, expired or ambiguous | Fresh evidence for the missing item | Node 0 + Node 5, with a written cause |
| `CONFLICT_ESCALATE` | Parsers, a duplicate certificate or a seal collision disagree | Joint review | Node 0 + Node 2 |
| `BLOCKED` | An analyte is above the limit | None | No signature clears it |

Re-evaluation states, which are not verdicts: `REEVALUATION_REQUIRED` when a new
pack publishes or the clearance date moves across a boundary. A re-evaluation
writes a new record. It never edits the old one.

---

## 9. Replay: what the verifier does

The verifier is 16 checks. It reads the file, recomputes, and prints one line per
check. Run it with:

```bash
python -m app.demo                     # prints the checks for the worked example
```

| # | Check | What it proves |
|---|---|---|
| 1 | `root_hash_recomputed` | The root fields hash to the stored root hash |
| 2 | `root_field_order` | The field order is the specified order |
| 3 | `seal_set_matches_envelopes` | The seal set matches the envelopes in the file |
| 4 | `photo_set_matches_envelopes` | The photo set matches the envelopes |
| 5 | `root_anchor_verified` | The timestamp key signed this root hash |
| 6 | `chain_recomputed` | Every link hashes correctly and points at the link before it |
| 7 | `certificate_seal_matches_chain` | The certificate is for the sealed object |
| 8 | `verdict_replays` | The same values and the same pack give the same verdict |
| 9 | `verdict_hash_recomputed` | The verdict record is unchanged |
| 10 | `bundle_hash_recomputed` | The manifest is unchanged |
| 11 | `two_signatures` | Two distinct keys signed |
| 12 | `two_key_classes` | One `release`, one `deputy` |
| 13 | `signature_release` | The release key signed this bundle hash |
| 14 | `signature_deputy` | The deputy key signed this bundle hash |
| 15 | `claim_names_pack` | The claim names the pack that was used |
| 16 | `claim_not_wider_than_evidence` | The claim does not claim the whole lot |

A verifier that prints 16 green lines and one verdict has done the whole job. It
used no server, no database and no network.

---

## 10. Worked example, end to end

Inputs are invented. The digests are real and reproducible.

```
lot              LOT-4471, 18.000 t, origin IN, packing date 2026-11-28
jars             SL-9F3C-A71D (BUYER), SL-9F3C-B208 (LAB), SL-9F3C-C55E (REFERENCE)
plan             sample_plan_v3, 15 increments, 3 jars, composite
sampler          SMP-IN-014, accreditation ACCR-2291, on the allow-list
device           DEV-KEY-8812, enrolled
capture          2026-12-11T08:14:07Z, gate receipt 2026-12-11T08:14:38Z
route            courier WB-77120 → hub scan → lab desk 2026-12-11T11:40:10Z
certificate      LAB-0031, scope LOT, seal SL-9F3C-C55E in the header
lock             worm/2026/LOT-4471/coa.pdf, compliance mode, retained to 2033
clearance        2027-02-14T00:00:00Z, from a booking digest
pack             PK-FIX-ANNEX v3, signed by KEY-RULE-01
evaluated        2026-12-11T17:05:00Z
```

| Stage | Value | Digest |
|---|---|---|
| 1 | supplier token | `SUP-9279CE561785F18F` |
| 1 | production record | `f47b396fe529500d3b8f41db7a02e96acd85d79068f231913c7dd0f104918bc2` |
| 2 | plan | `c21fec1b482e63beeaa0dac332a5f957f735495aef2d7d2a12eca6b4011df5dc` |
| 3 | envelope signature | Ed25519, device key `KEY-DEV-8812`, 3 envelopes |
| 4 | root hash `H0` | `32da7ce10afebf8ea45d9405cd5efa9a2869fb10ad085077238bebdcefbe2646` |
| 4 | canonical length | 480 bytes |
| 5 | `H1` courier | `135355796acf1a8e6a58611ee7454654a8b0f9113637b55d5394d761f535c4cd` |
| 5 | `H2` hub | `1711044f6e5258708a6cdaa6130c6291469d2aff7aa3ea05948f405398dc681d` |
| 5 | `H3` lab desk | `01102a5a73da21c170bd176384a5080d6fb9b7a781c20460af54747888b346a1` |
| 6 | PDF artifact | `1b943d85bf58015e9ea408f92021e355a66d2c73b1a52c462ddc59d034db812a` |
| 6 | extraction record | `b5941f94d18329540f41def887763e3d9a50d1631dbcc4a74c74db8feb9d3b01` |
| 7 | pack | `759775ddc45b2a35be596a60a7d85125f0171c5d824bc63ecef07a2f0b1a3f1d` |
| 8 | verdict | `PASS`, `9503c28e132bcf1caa8823291ae0f0597aeacd08ff99ec62f040e201be822605` |
| 9 | bundle | `3634b8a42a38640345ad2f5d180f7e5ee559e4d99e5c0b0edd0309ebecab67df` |

**The tamper test.** Move one courier timestamp from `08:40:12Z` to `08:40:13Z`
inside the bundle, then verify again:

```
ok False
failed ['chain_recomputed', 'bundle_hash_recomputed',
        'signature_release', 'signature_deputy']
```

One second, one field, four failed checks. That is the property the whole design
buys.

---

## 11. Acceptance tests in the repository

Sixteen tests, all passing on this commit. They are the executable form of the
refusal table in §6.

```bash
python -m unittest discover -s tests -v
```

| Test | Expected |
|---|---|
| Bundle verifies offline | 16 checks true, verdict `PASS` |
| Root hash reproducible | Same `H0` on a second run |
| Clock above soft window | Flagged, not refused |
| One second in the chain | Failed replay |
| Changed verdict | Failed replay |
| Changed seal photo | Root hash and photo set fail |
| Duplicate seal | `DUPLICATE_SEAL_ID` at stage 3 |
| Lab seal mismatch | `LAB_SEAL_MISMATCH` or `SEAL_CHANGED_IN_TRANSIT` at stage 5 |
| Certificate without seal | `COA_SEAL_MISSING` at stage 5 |
| No pack for the date | `NO_PACK_FOR_DATE` at stage 7 |
| Value above the limit | `BLOCKED`, then `RELEASE_REQUIRES_PASS` |
| Single signature | `TWO_SIGNATURES_REQUIRED` at stage 9 |
| Kill switch | `KILL_SWITCH_PULLED` at stage 9 |
| Value inside the limit | `PASS` |
| Analyte without comparator | `HOLD`, `ANALYTE_WITHOUT_COMPARATOR` |
| Above-limit row | `ABOVE_LIMIT` in the row |

---

## 12. What is built, and what is not

| Component | State |
|---|---|
| Canonical bytes, length prefixing, set digests | Built, tested |
| Nine stages, fail-closed | Built, tested |
| Ed25519 signatures in six classes | Built, tested (fixture keys) |
| Bundle and offline verifier | Built, 16 checks |
| Field capture app | **Built** (`app/web`, P3). Camera photo, seal number, location, SHA-256 and Ed25519 on the phone, then the gate stages. See `docs/P3_SAMPLER_APP_v1.md`. |
| HTTP API | **Built** (`app/api.py`, P2). Nine POST stages, one GET verify, one GET keys. Demo walks it end to end. |
| Verifier command | **Built** (`python -m app.verify bundle.json --keys file`). Exit 0 pass, 1 fail, 2 unreadable. |
| Keyring file | **Built** (`python -m app.keyring init`). Private seeds stay on one machine, outside git. |
| Rule pack registry | Fixture data. Needs `D-1`, `D-2`, `D-3`. |
| Timestamp authority | Local stand-in. RFC 3161 not contracted. |
| WORM storage | Modelled. Needs a real object-lock bucket. |
| Durable audit store | Not built. |
| Key split `OD-01` | Modelled in classes, not in hardware. |

The open decisions that gate a real release, unchanged from the runbook:

- `OD-42` sampler allow-list is proposed, not signed.
- `OD-01` key split is ratified, not implemented. Two keys exist in the code;
  two hardware tokens do not exist in the room.
- `D-1`, `D-2`, `D-3` are unminted, so no real pack can be signed.
- The lab LOI (seal photographed on receipt, seal number printed on the
  certificate) is not started. If the laboratory will not print the number, no
  amount of code produces lot-scope evidence.

Until those four close, this thesis describes a working method and a working
demonstration, not a live service.

---

## 13. Build plan from here

| Phase | Work | Exit gate |
|---|---|---|
| **P1 (done)** | Nine stages, bundle, verifier, tests | A stranger replays the bundle offline |
| **P2 (built)** | HTTP API over the same functions: `POST /v1/lots`, `/v1/lots/{lot}/plans`, `/capture/envelopes`, `/intake/mint-h0`, `/custody/handoffs`, `/coa`, `/packs/resolve`, `/verdicts`, `/release`, `GET /verify/{token}` | One lot walked over HTTP: H0 `b2f12abb…0698`, verdict PASS, 16 verifier checks, token served back |
| **P3 (built, one gap)** | Capture client at `/app`: camera photo, no gallery, on-phone SHA-256, per-phone device key from pairing | Paired key verifies, phone hash equals hashlib, phone signature accepted at stage 3. **Key is in page storage, not the secure element.** A mock GPS fix is flagged only by the typed-location label, not refused. |
| **P4** | Real object-lock storage, durable audit store, re-evaluation timers | Survives a redeploy with history intact |
| **P5** | Rule pack registry with citations and a policy marker | A pack signs, publishes and resolves by date |
| **P6** | Paper pilot: two lots, one corridor, no app | The laboratory prints the seal number on the certificate |

P6 is not last because it is least important. It is last because it is the
cheapest test of the whole thesis, and it decides whether P2 to P5 are worth
building.

Module map:

```
app/canon.py     canonical bytes, length prefix, digests, fixed number formats
app/keys.py      six key classes, registry of public keys
app/engine.py    nine stages, evaluate(), fail-closed codes
app/verify.py    offline verifier, 16 checks, and the command line
app/api.py       P2: the nine stages over HTTP, fail-closed on 409
app/keyring.py   keyring file: generate, save, load, fingerprint
app/web/         P3 sampler app: photo, hash, sign, COA desk, verify
app/fixture.py   one illustrative lot, walkable from stage 1 to stage 9
app/demo.py      prints every value in §10 and runs the tamper test
tests/           sixteen unit tests
out/             generated bundle (not source)
```

To run the API and walk one lot through it:

```bash
python -m app.keyring init --dir keys          # once; keep the file offline
python -m app.api --port 8088 --keyring keys/keyring.json
python tools/http_walk.py --base http://127.0.0.1:8088
python -m app.verify out/api/<token>.json --keys out/api/keys_public.json
```

To rebuild this document as a PDF (uses the local Chrome, no network):

```bash
python tools/md2pdf.py docs/ADJUDICATION_THESIS_v1.0.md \
    docs/ADJUDICATION_THESIS_v1.0.pdf "INVICTUS-CORE — Adjudication Thesis v1.0"
```

---

## 14. Document control

- **Epistemic tags.** `PROPOSAL` for the method. `UNVERIFIED-REGULATORY` for
  every legal reading. Nothing here is a regulatory finding.
- **No thresholds.** No limit, fee, percentage or currency figure appears in this
  document. Every limit lives in a signed pack with a citation field.
- **Worked values.** Produced by `python -m app.demo`. Fixture keys come from a
  fixed seed so the digests reproduce. Production keys are hardware-held and
  never sit in a repository.
- **Vocabulary.** Banned outbound terms are not used as claims. The document was
  swept after the last edit.
- **Copies.** `governance/OD_REGISTER.md` travels with this document (`OD-46`).

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-12 | Nine stages, formulas, worked example, attack matrix, 16 tests, build plan. |
