# STAGE 01 — deep dive: draw, seal, and the root hash

**Status:** `PROPOSAL` · `UNVERIFIED-REGULATORY` · sample stage of the v8.1 walkthrough.
**Companion film:** `docs/INVICTUS_CARTOON_WALKTHROUGH_v2.mp4` (silent or voiced, see §10).
**Runnable example:** `docs/video_build/stage1_worked_example.py` — prints every value in §6.
**Rule source:** `docs/INVICTUS_2D_ARCH_v8.1.md` (S3, S4), `ADJUDICATION_RUNBOOK_v1.md` (S3, S4, S5).
**Who signs off:** Node 0. Nothing here is a regulatory finding.

---

## 0. The stage in six lines

1. A sampler from the sampling lab arrives at the container with a written plan.
2. The plan, the sampler, the device and the clock go on record **before** the draw.
3. The sampler draws grain with a spear, fills a numbered jar, and closes a numbered seal.
4. The sampler photographs the seal and scans the seal number with the phone.
5. The phone sends one signed envelope per jar to the intake gate. The phone builds no hash.
6. The gate builds one root hash `H0` from five attestations and anchors it to a timestamp.

Why the order matters: if the record is written after the draw, the sampler can choose
the record to match the result. The record must exist before the draw, so the result has to match it.

---

## 1. Where stage 01 sits

| Field | Value |
|---|---|
| Stage | 01 — independent draw, seal and signed capture |
| Zone / repo | L (site work); envelope schema in `invictus-contracts` |
| Actor | Allow-listed sampler or accredited surveyor. Never the exporter. Never the testing lab for the same lot. |
| Input | `lot_id`, plan hash, printed numbered seals, sampler identity, accreditation reference |
| Output | One signed **capture envelope** per sub-sample (LAB / REFERENCE / BUYER), each with its own seal number and seal photo digest |
| Next stage | 02/03 — Intake Gate mints `H0`, then the custody chain starts |

Fail-closed conditions at this stage:

- The sampler is not on the allow-list, or is a contact of the supplier.
- The sampler works at the testing lab of the same lot.
- Fewer sub-samples than the plan requires.
- The same photo digest appears against two seals.
- The seal number on the jar differs from the seal number on the envelope.

Source note on the phone: v8.0 said the sampler "mints the origin root hash".
That is corrected. The sampler produces evidence. The gate mints the root (§4.7).

---

## 2. What happens at the site, in order

| # | Step | Who | What is written | What can go wrong |
|---|---|---|---|---|
| 1 | Arrive, check the door seal | Sampler | Arrival time from the server, door seal number | Door seal number differs from the plan |
| 2 | Open the plan in the app | Sampler | Plan hash, sampler id, device id | No plan, or no author on the plan |
| 3 | Open the container, count the sacks | Sampler | Sack count against the plan | Fewer sacks than the plan |
| 4 | Drive the spear into a sack | Sampler | Increment number, position (front / middle / rear) | One sack sampled twice, another not at all |
| 5 | Fill the jar from the spear | Sampler | Jar number, mass | Jar taken from a bag that was already opened |
| 6 | Close the seal on the jar | Sampler | Seal number, time of sealing | Seal closed out of view, or two tags on one jar |
| 7 | Photograph the closed seal | Sampler | Photo digest, taken at the moment of sealing | Photo of the seal before it was closed, or a photo from another jar |
| 8 | Scan the seal number | Sampler | Scan result, matches the printed number | Hand-typed number, no scan |
| 9 | Sign the envelope, send it | Sampler | Device signature, `captured_at` | Phone clock moved off the server window |
| 10 | Gate receives the envelope | Node 5 | `received_at`, allow-list check, `H0` | Envelope arrives before an earlier envelope on the same seal |

Note on step 7: the film shows the seal and the scan. The photo digest is what the
gate hashes. A photo proves that a seal was closed; the digest proves the photo did not
change after it left the phone.

---

## 3. The capture envelope: one per jar

| Field | Type | Rule |
|---|---|---|
| `envelope_id` | uuid v4 | One per sub-sample |
| `lot_id` | string | Matches the plan |
| `plan_hash` | hex-64 | `sha256` of the canonical plan (§4.5) |
| `sub_sample` | enum | `LAB` / `REFERENCE` / `BUYER` |
| `sampler_id` | string | On the allow-list as of `captured_at` |
| `accred_ref` | string | Accreditation number, printed on the seal bag |
| `device_id` | string | Enrolled key. The device signs the envelope. |
| `seal_id` | string | Printed on the physical seal. Used one time. |
| `seal_photo_sha256` | hex-64 | Digest of the seal photo. The photo itself stays outside the hash. |
| `increments` | list | Number and position of each increment in this jar |
| `mass_kg` | decimal | Fixed scale, three places |
| `gps` | string | Five decimals, plus `accuracy_m` stored and not hashed |
| `captured_at` | ISO 8601 UTC | Device clock, seconds, `Z` |
| `received_at` | ISO 8601 UTC | Gate clock, set by the gate, never by the phone |
| `sig` | bytes | Device signature over the canonical bytes of the envelope |

The envelope is stored as bytes, and its canonical form is recomputed at the gate.
A field that arrives out of order, or with a different scale, changes the canonical
bytes, and the hash check fails.

---

## 4. The formulas, in detail

### 4.1 What `sha256` is

`sha256` takes any bytes and returns 32 bytes. Four properties we rely on:

- **Fixed size.** A 472-byte record and a 40-byte record both give 32 bytes.
- **One way.** You cannot go from the 32 bytes back to the record.
- **Any change shows.** One changed byte gives a different 32 bytes, with no visible pattern.
- **Same input, same output.** Two sites that hash the same bytes get the same result.

We use `sha256` to **prove that a record did not change**. We do not use it to hide the
record. Nothing at this stage is encrypted. The record is readable in the audit trail;
the hash is the check on it.

The hex form you see on screen is the 32 bytes written as 64 characters.

### 4.2 Canonical bytes

Before hashing, the record becomes one fixed byte string:

- UTF-8, no byte-order mark.
- Keys sorted, no spaces, no line breaks (`separators=(",", ":")`).
- Numbers as strings with a fixed scale: `18.000`, not `18` or `18.0`.
- Times as `2026-12-11T08:14:07Z`, seconds, UTC, no offset, no milliseconds.
- Coordinates as `13.08241,80.27054`, five decimals, always positive sign form.

Two parties that build the same record must produce the same bytes. If one party writes
`18` and the other writes `18.000`, the hashes differ and the gate raises a conflict.

### 4.3 Length-prefixed fields, and why

The record is a list of pairs. Each pair is written as:

```
field name  +  0x00  +  length as 4-byte big-endian  +  value bytes
```

```python
def lp(field, value):
    v = value.encode("utf-8")
    return field.encode("utf-8") + b"\x00" + struct.pack(">I", len(v)) + v
```

Why not plain concatenation? Because plain concatenation is ambiguous:

```
"lot" + "AB" + "seal" + "C"    ->  lotABsealC
"lot" + "A"  + "seal" + "BC"   ->  lotABsealC   # same bytes, different record
```

The length prefix ends the ambiguity. The reader knows where each value stops, so two
different records cannot produce the same bytes by accident.

The header `INVICTUS_LOT_ROOT_v1` does the same job for the version. A future
`INVICTUS_LOT_ROOT_v2` cannot collide with a v1 record, even on the same fields.

### 4.4 The five attestations

The gate hashes five things, not four fields:

| Attestation | What it is | Why it is in the hash |
|---|---|---|
| Sampler | `sampler_id` + `accred_ref` | The person is on the allow-list at the time of the draw |
| Device | verified device signature, `device_id` | The envelope came from an enrolled key |
| Clock | `captured_at` (device) and `received_at` (gate) | Neither clock alone is authoritative, so both go in |
| Plan | `plan_hash` | The draw matches a plan that existed before the draw |
| Seal | `seal_set` + `photo_set` | The jar is closed, numbered and photographed |

### 4.5 `plan_hash`

```python
plan_hash = sha256(canonical_json(plan))
```

The plan holds the author, the basis line, the increment count, the positions, the mass
and the mode (composite or split). Hashing the plan means the plan cannot be edited after
the draw without breaking `H0`. The plan stays readable; its digest alone enters `H0`.

### 4.6 `seal_set` and `photo_set`

```python
seal_set  = sha256("".join(sorted(seal_ids)).encode("utf-8"))
photo_set = sha256("".join(sorted(photo_sha256s)).encode("utf-8"))
```

The set digest binds **all** jars of the sub-sample into one value. Sort the list, so the
order of arrival does not change the hash. Use one digest per photo, so the hash covers
the photo list, not the image bytes.

Two rules ride on the set digests:

- The same photo digest against two seals is a fail-closed event. One photo, one seal.
- A seal number that appears in two envelopes is a fail-closed event. One seal, one jar.

### 4.7 `H0`, the origin root hash

```python
canon = b"INVICTUS_LOT_ROOT_v1" + b"\x00" + b"".join(lp(f, v) for f, v in fields)
H0    = sha256(canon)
```

Field order is fixed. It is part of the specification, not a choice at runtime:

```
supplier_token, lot_id, plan_hash, sampler_id, accred_ref, quantity_mt,
gps, captured_at, received_at, seal_set, photo_set
```

Notes on the individual fields:

- `supplier_token`, not the supplier name. The name stays in the identity store; the hash
  carries a token, so the hash does not spread personal data.
- `quantity_mt` is a decimal at three places. A float would round differently on two
  machines.
- `gps` holds five decimals, and `accuracy_m` is stored next to it, not hashed. Accuracy
  is a claim by the device; the position is the evidence.
- `captured_at` and `received_at` both sit inside the hash, so neither the phone clock nor
  the upload time can be presented later as the authoritative one.

`H0` is minted at the gate, on the server. A hash built on the field phone would make the
phone the trust root. That contradicts OD-42 (Invictus and the exporter never seal their
own sample) and OD-43 (the bundle is anchored to a published key and a timestamp authority).

The gate sends `H0` to a timestamp authority (RFC 3161) and stores the token. The token
shows that `H0` existed at that moment. It does not show that the grain was good.

### 4.8 What `H0` proves, and what it does not

Proves:

- This record existed, in this exact form, at the time of the timestamp.
- The five attestations belong together: this sampler, this device, this plan, this seal.
- A later edit to any hashed field changes `H0`, and the change is visible.

Does not prove:

- That the jar holds grain from the sacks named in the plan.
- That the sampler was honest.
- That the sample stands for the whole lot.
- That the lab result is correct.

Say this on the methodology page. A hash chain proves order and non-omission. It does not
prove honesty.

### 4.9 The custody chain

Each handoff links to the last hash:

```python
Hn = sha256(b"INVICTUS_HANDOFF_v1" + b"\x00" + lp("link", n) + lp("actor", actor)
            + lp("at", at) + lp("seal", seal_id) + lp("prev", H(n-1)))
```

| Link | Actor | What the link adds |
|---|---|---|
| `H1` | Courier | Pickup time, waybill, seal number as it left the site |
| `H2` | Gate | Arrival time, seal number as it arrived |
| `H3` | Lab | Receipt time, seal number as the lab saw it |

Three properties come out of the shape of the formula:

- **Order.** `H3` contains `H2`, which contains `H1`, which contains `H0`. You cannot
  reorder the links without changing every later hash.
- **Non-omission.** You cannot drop a link. A gap breaks the recomputation at the next link.
- **Seal binding.** The seal number is inside every link. A seal number that changes
  between links breaks the chain at that link.

The chain does not prove that the courier drove the parcel straight to the lab. It proves
that the record of the route is complete and in order.

---

## 5. How we seal the sample

| Step | Detail | Reason |
|---|---|---|
| Take a printed seal | Numbered, from a book of seals, logged to the plan | The number exists before the draw |
| Fill the jar | Jar number written on the jar and in the envelope | The jar and the record carry the same number |
| Close the seal in view | Sampler closes it in front of a second person or the camera | A seal closed out of view can be opened and reclosed |
| Photograph the closed seal | Photo shows the jar, the seal and the number in one frame | One frame binds the three |
| Scan the number | Phone reads the printed number | The number enters the record by scan, not by typing |
| Write the time | Device time at the moment of closing | The seal has a time, not just a number |
| Send the envelope | Device signature over the canonical bytes | The gate can check who sent what |

Seal rules:

1. One seal, one jar, one time.
2. A broken or cut seal stops the lot at the next handoff. The gate raises `HOLD`.
3. The seal number on the jar, on the envelope and on the lab certificate must match. A
   mismatch stops the lot.
4. A lost seal number is a recorded event, not a reprint.

---

## 6. Worked example (illustrative values)

Run `python docs/video_build/stage1_worked_example.py` to reproduce each line.

Inputs: `LOT-4471`, three jars `SL-9F3C-A71D`, `SL-9F3C-B208`, `SL-9F3C-C55E`,
`18.000` t, `13.08241,80.27054`, captured `08:14:07Z`, received `09:02:51Z`.

| Value | Result |
|---|---|
| `plan_hash` | `913cc429be94771b8ce75a402f551d2eed1343342f1c242d0f15dad6d8aae48c` |
| `seal_set` | `519105ccc4b7bb6a0a48c71e2968b655f13f3e39e3f859caed7b40023189e2cb` |
| `photo_set` | `55d0d20002fccb4cd68dba759daf2fac6670df8025c2f8077a73289960f7f36f` |
| Canonical length | 472 bytes |
| `H0` | `c59f3f16fc4f9cc40f78893cdf61a0a0f8282e1379b189a8409775800637090c` |
| `H0` after one photo digest changes | `cb6535cb8dcc376177c510621c72a7e6acd76e76debcc14c28c6c02554d3ee85` |
| `H1` courier | `d26950d17313dcb625eeac40788825c01266abf8304bc47b2cb6aaf3505b6b61` |
| `H2` gate | `20e70d91e6ca8e00d2c828dcf894623155ec85f0d381765fe261daf9528b22ce` |
| `H3` lab | `103b4af97a3ace9fd5bffe820b583572fb04a4658a5fbcc16af5e00ddc51916d` |

Read the two `H0` lines together. One changed photo digest changes all 64 characters.
The gate sees the change, and it cannot tell which field moved. All it knows is that the
record does not match. That is why the gate stores the canonical bytes, not just the hash.

---

## 7. Failure table

| Event | What the system does | Who acts |
|---|---|---|
| Sampler not on the allow-list at `captured_at` | Envelope rejected, no `H0` | Node 5 raises `HOLD`, Node 4 asks for a new draw |
| Device signature fails | Envelope rejected | Node 5, `HOLD` |
| `received_at` before an earlier envelope on the same seal | Envelope rejected | Node 5, `HOLD` |
| GPS is a mock fix | Envelope rejected | Node 5, `HOLD` |
| Same photo digest on two seals | Both envelopes rejected | Node 5, `HOLD`, Node 0 informed |
| Seal number at handover differs from the seal number at sealing | Chain breaks at that link | Node 4, `HOLD` |
| Phone clock outside the server window | Envelope flagged, `received_at` used | Node 5, `CONFLICT_ESCALATE` |
| Canonical bytes differ from the stored bytes | Hash mismatch | Node 5, `HOLD` |

---

## 8. Site checklist for stage 01

Print this. One line per step. Write the value at the time, not later.

1. Door seal number and arrival time.
2. Plan number, plan hash shown on the phone.
3. Sack count against the plan.
4. For each increment: bag, position, increment number.
5. Jar number and mass.
6. Seal number and time of closing.
7. Photo of jar, seal and number in one frame.
8. Scan of the seal number.
9. Envelope sent; note the time the phone shows.
10. Any deviation written as a deviation, not corrected in the app.

---

## 9. What the film shows, and what it leaves out

Shows: arrival, the plan on record, the spear, the jar, the seal, the scan, the gate hash,
the chain, the lab seal match, and the lot limit.

Leaves out: the door seal, the sack count, the second person at the seal, the photo digest,
the device signature, the timestamp authority, and the `HOLD` path. Each of those is one
beat that can be added to a short clip.

Values in the film are illustrative: the seal number `SL-9F3C-A71D` and the hash prefix
`9f3c … a71d` are not the values in §6. SGS marks appear as an example. Written permission
from the mark owner is needed before public release.

---

## 10. Open items

- **OD-42 allow-list** is proposed, not signed. Stage 01 cannot fail-closed on a list that
  does not exist. Node 0.
- **Key split (OD-01)** is ratified but not implemented. All three keys still resolve to
  one person.
- **Verifier** does not exist in any repo. `H0` can be built; independent re-check cannot
  be shown yet.
- **Timestamp authority** is not contracted.
- **Lab LOI** (seal photographed on receipt, seal number printed on the COA) is not started.

---

## 11. Next in this series

| Doc | Stage | Core formula |
|---|---|---|
| `STAGE_02_DEEP_DIVE` | Plan and increments | `plan_hash`, mass balance, composite vs split |
| `STAGE_03_DEEP_DIVE` | Intake Gate | `H0`, canonical form, timestamp anchor |
| `STAGE_04_DEEP_DIVE` | Custody chain | `Hn` chain, link events, seal binding |
| `STAGE_05_DEEP_DIVE` | Lab receipt and COA | certificate seal match, parser set comparison |
| `STAGE_06_DEEP_DIVE` | Verdict | rule pack, comparator table, reason codes |
| `STAGE_07_DEEP_DIVE` | Release and audit | release token, audit record, replay |

Each doc follows this shape: physical steps, record fields, formulas, worked example,
failure table, checklist. Stage 01 is the sample. Node 0 approves the shape before the
next six are written.
