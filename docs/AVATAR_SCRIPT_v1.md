# INVICTUS-CORE — avatar video script v1

**Purpose:** presenter script for the corrected 2D adjudication architecture (`INVICTUS_2D_ARCH_v8.1.md`).
**Length:** about 145 words. About 55 seconds at a calm pace.
**Status:** `PROPOSAL` · `DRAFT`. Node 0 approves the wording before it is recorded.
**Companion:** `docs/AVATAR_VIDEO_CUT_v1.mp4` (silent cut, same running order) and the four frames in `docs/video_frames/`.

---

## 1. Read-aloud script

| Time | Frame | Line |
|---|---|---|
| 0:00–0:08 | presenter | This is the adjudication architecture we propose. Nine stages, from a sealed sample to a bundle a stranger can check. |
| 0:08–0:15 | title | Each stage has one owner, and one condition that stops the lot. |
| 0:15–0:23 | nine stages | Stages one to four defend the sample. The origin hash is minted at the intake gate, not on the app. |
| 0:23–0:31 | nine stages | Stage five defends the number. Two extractors agree per field, and a difference escalates. |
| 0:31–0:39 | three zones | Stage six defends the date. The limit comes from the pack that was effective on that clearance date, asserted with a digest. |
| 0:39–0:47 | three zones | Stages seven and eight defend the comparison and the release. Four verdict states. Three key classes, held by different people. |
| 0:47–0:55 | what this does not claim | Stage nine defends the claim. The bundle verifies without our servers, and it states what it does not prove. |
| 0:55–1:00 | what this does not claim | It does not prove the sample stood for the whole lot. That sentence stays in the bundle. |

## 2. Rules for the record

- **One idea per sentence.** Do not add a sentence during the record. The timing breaks.
- **Say no number as a promise.** Stage numbers are safe. Residue limits, fees and dates are not spoken; they live in the signed pack (`Invariant 5`).
- **No claim of status.** The video does not say the system is live, cleared or in force. The rule pack is unsigned (`OD-49`).
- **Say "we propose", not "we built",** for stages 03, 05, 06 and 08.
- **Epistemic tag on screen:** the closing frame prints `REGULATORY STATUS: UNVERIFIED` and `RULE PACK: UNSIGNED`. Keep it.

## 3. Words to keep out

The master banned list lives in `AEGIS.md` §5 and `OD-38`. This script was written to pass a word-boundary sweep, so it does not restate the list. Run the sweep again after any edit to a line: a reworded sentence is a new claim.

## 4. How to turn this into a talking-head video

1. Import `docs/video_frames/avatar_presenter.jpg` as the presenter photo.
2. Paste §1 into the avatar tool as one block, with the timings as scene breaks.
3. Use a calm pace and a neutral studio voice. Do not add music over the closing frame.
4. Import the other four frames as the visuals for their scene.
5. Export 1920×1080. Check the closing two lines are readable at phone size before sending.
