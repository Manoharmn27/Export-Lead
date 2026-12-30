# INVICTUS-CORE — cartoon walkthrough, v2

**File:** `docs/INVICTUS_CARTOON_WALKTHROUGH_v2.mp4` — 1920×1080, 30 fps, 74 s, voice.
**Built by:** `docs/video_build/gen_cartoon_v2.py` (Pillow, flat vector shapes, 2220 frames).
**Voice:** `docs/video_build/voice_v2/` — Windows speech engine, one file per scene.
**Frames:** `docs/video_build/frames_cartoon2/`.
**Deep dive:** `docs/STAGE_01_DEEP_DIVE_v1.md` — formulas, worked hash values, site checklist.
**Status:** `PROPOSAL` · draft. Node 0 approves the words and the steps before release.

---

## 1. What changed from v1

| Point | v1 | v2 |
|---|---|---|
| Person | figure in a hard hat | sampler in an orange hi-vis vest with a lab badge, hair tied back |
| Lab marks | none | SGS plate on the container, SGS on the seal, SGS on the analyser |
| Sound | silent | narrator reads one line per scene |
| Detail | captions alone | captions plus `STAGE_01_DEEP_DIVE_v1.md` |

The film is still a drawing that moves. It is not filmed training footage. It does not
show real hands, real tools or a real lab.

## 2. Scene sheet

| In | Narration starts | Scene | What the person does | What the record shows |
|---|---|---|---|---|
| 0:00 | 0:01 | Yard | A sampler from SGS walks to the container | `STAGE 01 · ZONE L`, SGS plate |
| 0:07 | 0:08 | Plan | Opens the plan on the phone | Plan, sampler, device, clock on record before the draw |
| 0:15 | 0:15.8 | Draw | Drives the spear into the sack, fills the jar | — |
| 0:28 | 0:29 | Seal | Closes the seal, scans the seal number | `SL-9F3C-A71D`, the number must match the certificate |
| 0:39 | 0:39.2 | Gate | Hands the jar in at the intake gate | Origin hash `sha-256`, five attestations |
| 0:47 | 0:47.8 | Handoff | Passes the jar to the receiver | Chain links, each carries the last hash |
| 0:55 | 0:55.8 | Lab | Analyst scans the seal at the analyser | Certificate seal and bundle seal match |
| 1:05 | 1:06.2 | The limit | One jar beside three sacks | `WHAT THIS DOES NOT SHOW`, `RULE PACK UNSIGNED` |

## 3. Voice lines

The narrator is `Microsoft Zira Desktop`, rate 0. Each line is one scene.

1. Stage one. A sampler from SGS arrives at the container.
2. The plan goes on record before the draw. The sampler, the device and the clock are written down.
3. The sampler drives the spear into the sack. Then the sampler fills the jar from the spear.
4. The sampler closes the seal and scans the seal id. The id enters the record at that moment.
5. At the intake gate, the server builds the origin hash from five attestations. The phone builds nothing.
6. Each handoff carries the last hash. A broken seal breaks the chain.
7. In the lab, the analyst scans the seal. The seal id must match the certificate.
8. One jar stands for many sacks. Say so on the bundle. The rule pack is unsigned.

Edit `voice_lines_v2.txt` to change a line, then rebuild the voice and the encode.

## 4. What a real site needs at each beat

1. **Plan on record.** Write the plan, the sampler name, the device and the server clock window before the draw.
2. **Draw.** Use an allow-listed device. The device clock must sit inside the server window.
3. **Seal.** The seal carries a printed number. The number enters the record at the moment of sealing.
4. **Gate.** The gate builds the hash from five attestations: sampler, device, clock, plan, seal.
5. **Handoff.** Each handoff carries the previous hash. A broken seal breaks the chain.
6. **Lab.** The lab scans the seal and compares it with the certificate. A mismatch stops the lot.

Formulas for steps 1 to 6 are in `STAGE_01_DEEP_DIVE_v1.md` §4.

## 5. Honesty notes

- The seal number and the hash shown are **illustrative values**. They are not the values in the deep-dive example.
- **SGS marks are shown as an example.** Written permission from the mark owner is needed before public release. To remove them, set `badge=""` in the person calls and drop the plate in `scene_yard`.
- The film shows the design of the record. It does not claim that the key split is running, and the closing card says `RULE PACK UNSIGNED`.
- No line claims a regulatory finding.
- The voice is a desktop speech engine. It is clear, but it is not a studio read.

## 6. Rebuild

```
python docs/video_build/gen_cartoon_v2.py                  # 2220 frames at 3840x2160
powershell.exe -NoProfile -ExecutionPolicy Bypass -File docs/video_build/make_voice.ps1
bash docs/video_build/assemble_v2.sh                       # encode + voice
```

For a silent cut, drop the audio inputs in `assemble_v2.sh` and add `-an`.

Still check: `python gen_cartoon_v2.py preview 3.5 11 21 34 44 51 61 70` writes stills
and a sheet to `docs/video_build/preview_cartoon/`.

Each scene is one function. The figure is one function (`person`), with shoulder and
elbow angles, a walk phase and a crouch value. To change a step, edit the scene, then
re-render.

## 7. Word sweep

The captions and the voice lines follow `AEGIS.md` §5 and OD-38: no banned outbound words.
A reworded line is a new claim. Sweep again before release.
