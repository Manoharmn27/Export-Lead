# INVICTUS-CORE — cinematic explainer, cut v1

**File:** `docs/INVICTUS_CINEMATIC_CUT_v1.mp4` — 1920×1080, 30 fps, 64.5 s, silent.
**Source of truth:** `docs/INVICTUS_2D_ARCH_v8.1.md` (the architecture Manohar circulated). Nothing in this film states a claim the document does not make.
**Status:** `PROPOSAL` · draft cut. Node 0 approves the words before a voice is recorded.

---

## 1. What this cut is, and what it is not

This is a picture-locked animatic: eleven graded stills with slow camera moves, dissolves, film grain and on-screen lines. It has no voice and no music yet.

It is **not** a filmed or lip-synced presenter. No rendering tool in this workspace makes a talking human. The words below are the record script; a presenter or an avatar service reads them over this cut, or the cut goes out silent with the on-screen lines carrying the story.

## 2. Scene sheet

| # | In | Picture | On-screen | Voice line (to record) |
|---|---|---|---|---|
| 1 | 0:00 | Sample jar sealed in a gloved hand | The sample and the record | A hand draws a sample. The rest of this film is about what happens to the record of that hand. |
| 2 | 0:05.8 | Sampler probes a sack, dust in the light | STAGE 01 · ZONE L — A person draws the sample. | Stage one. A person draws the sample under a plan that was recorded before the draw. |
| 3 | 0:11.6 | Warehouse office, laptop and ID card | STAGE 02 · ZONE L — The counterparty is screened. | Stage two. The counterparty is screened, and the device that will capture the sample is enrolled. |
| 4 | 0:17.4 | Sealed bag in front of a server rack | STAGE 03 · ZONE R — The origin hash is minted at the gate. | Stage three. The origin hash is minted at the intake gate, not on the app. The five attestations go in as one fixed form. |
| 5 | 0:23.2 | Case handed over at a lab door at night | STAGE 04 · ZONE L — Every handoff is chained. | Stage four. Every handoff is chained. Each link carries the last hash, and the seal id has to match the certificate. |
| 6 | 0:29.0 | Technician at a bench instrument | STAGE 05 · ZONE C — The number is locked and read field by field. | Stage five. The certificate is locked, and two extractors read it field by field. Where they differ, the lot stops. |
| 7 | 0:34.8 | Stamped page under a lamp | STAGE 06 · ZONE C — The date decides which limit applies. | Stage six. The clearance date decides which limit applies. It enters as an assertion with a digest, not as a typed field. |
| 8 | 0:40.6 | Data rows reflected in an eye | STAGE 07 · ZONE C — Four states, not two. | Stage seven. Four states, not two: non-detect, below quantification, equal, present. Statutory reasons and policy reasons stay apart. |
| 9 | 0:46.4 | Two hands on two hardware keys | STAGE 08 · ZONE R — Release needs two people and three key classes. | Stage eight. Release needs two people and three key classes. One signature cannot release a lot. |
| 10 | 0:52.2 | Laptop on a port jetty at dusk | STAGE 09 · ZONE C — The bundle verifies without our servers. | Stage nine. The bundle verifies without our servers: published key, timestamp anchor, replay from the record. |
| 11 | 0:58.0 | One jar under one light, port behind | WHAT THIS DOES NOT SHOW — That the sample stood for the whole lot. | What the bundle does not show is that the sample stood for the whole lot. That limit is printed on the bundle. |

Footer on the last card: `PROPOSAL · RULE PACK UNSIGNED · REGULATORY STATUS UNVERIFIED`. Keep it. It is the honest label.

## 3. Voice direction

- Calm, low, unhurried. About 2.2 words a second fits the 6.5 s beats.
- No rise at the end of a line. Do not sell.
- Say the stage numbers plainly: "stage one", not "one".
- Do not add a sentence during the record. The cut will drift.
- Music: one low sustained bed, ducked under the voice. No percussion on the closing card.

## 4. Words to keep out

The list lives in `AEGIS.md` §5 and `OD-38`. This script passes a word-boundary sweep. A reworded line is a new claim: sweep it again before the record.

## 5. Rebuild

- Cards and source stills: `docs/video_frames/cinematic/`.
- Card generator: `docs/video_build/gen_cards.py`. Edit the scene table, run it, then screenshot each card at 1920×1080 in Chrome headless.
- Cut: eleven 6.5 s segments, 0.7 s dissolves, grain and vignette on the master. The exact ffmpeg calls are in the chat log for this session.
