# INVICTUS-CORE — cartoon walkthrough, v1

**File:** `docs/INVICTUS_CARTOON_WALKTHROUGH_v1.mp4` — 1920×1080, 30 fps, 74 s, silent.
**Built by:** `docs/video_build/gen_cartoon_v1.py` (Pillow, flat vector shapes, 2220 frames).
**Frames:** `docs/video_build/frames_cartoon/`.
**Status:** `PROPOSAL` · draft. Node 0 approves the words and the steps before release.

---

## 1. What this cut is

A person-shaped walkthrough, not a diagram. A cartoon sampler walks to the container, draws from a sack with a sampling spear, fills a jar, seals it, scans the seal id, and hands it to the lab. Each step shows the record that the architecture adds at that point.

It is silent. It has no voice and no music. A presenter reads over it, or it goes out silent with the captions.

It is **not** filmed training footage. The figure is a drawing that moves; it does not show real hands, real tools or a real lab.

## 2. Scene sheet

| In | Scene | What the person does | What the record shows |
|---|---|---|---|
| 0:00 | Yard | A sampler walks to the container | `STAGE 01 · ZONE L` |
| 0:07 | Plan | Opens the app on the phone | Plan, sampler, device, clock, all on record before the draw |
| 0:15 | Draw | Puts the spear into the sack, then fills the jar | — |
| 0:28 | Seal | Applies the seal, scans it with the phone | `SL-9F3C-A71D`, the seal id must match the certificate |
| 0:39 | Gate | Hands the jar over at the intake gate | Origin hash `sha-256`, five attestations |
| 0:47 | Handoff | Passes the jar to the receiver | Chain links, each carries the last hash |
| 0:55 | Lab | Analyst scans the seal at the analyser | Certificate seal and bundle seal match |
| 1:05 | The limit | One jar beside three sacks | `WHAT THIS DOES NOT SHOW`, `RULE PACK UNSIGNED` |

## 3. What a real site needs at each beat

Use this list as the implementation checklist.

1. **Plan on record.** Write the sampling plan, the sampler name, the device and the server clock window before the draw. Do not type them at the gate.
2. **Draw.** The sampler uses an allow-listed device. The device clock must sit inside the server window.
3. **Seal.** The seal carries an id. The id goes into the record at the moment of sealing, not later.
4. **Gate.** The gate mints the hash from five attestations: sampler, device, clock, plan, seal. One fixed field order, length-prefixed.
5. **Handoff.** Each handoff carries the previous hash. A broken seal breaks the chain.
6. **Lab.** The lab scans the seal and compares it with the certificate. A mismatch stops the lot.

## 4. Honesty notes

- The seal id, the hash and the date are **illustrative values**. They show the shape of the field.
- The film shows the design of the record. It does not claim that the key split is running. The closing card says `RULE PACK UNSIGNED`.
- No line claims a regulatory finding.

## 5. Rebuild

```
python docs/video_build/gen_cartoon_v1.py            # 2220 frames at 3840x2160
ffmpeg -y -framerate 30 -i docs/video_build/frames_cartoon/f%04d.png \
  -vf "scale=1920:1080:flags=lanczos,fade=t=in:st=0:d=0.5,\
fade=t=out:st=73:d=1,format=yuv420p" \
  -c:v libx264 -preset slow -crf 19 -r 30 -movflags +faststart \
  docs/INVICTUS_CARTOON_WALKTHROUGH_v1.mp4
```

Still check: `python gen_cartoon_v1.py preview 3.5 11 21 34 44 51 61 70` writes stills and a sheet to `docs/video_build/preview_cartoon/`.

Each scene is one function. The figure is one function (`person`), with shoulder and elbow angles, a walk phase and a crouch value. To change a step, edit the scene, then re-render.

## 6. Word sweep

The captions follow `AEGIS.md` §5 and OD-38: no banned outbound words. A reworded caption is a new claim. Sweep again before release.
