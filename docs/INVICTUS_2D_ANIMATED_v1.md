# INVICTUS-CORE — 2D animation film, v1

**File:** `docs/INVICTUS_2D_ANIMATED_v1.mp4` — 1920×1080, 30 fps, 45 s, silent, no photographs.
**Built by:** `docs/video_build/gen_2d_video.py` (Pillow, vector shapes only).
**Frames:** `docs/video_build/frames2d/` — 1350 PNG at 3840×2160, downsampled at encode.
**Status:** `PROPOSAL` · draft cut. Node 0 approves the words before release.

---

## 1. What this cut is

Real 2D motion graphics. Every frame is drawn in code: lines, panels, ticks, glyphs. Nothing moves by camera on a still picture. Each claim fades in, then the diagram draws itself under it.

It is silent. It has no voice and no music. A presenter reads over it, or it goes out silent with the on-screen lines carrying the story.

## 2. Scene sheet

| In | Scene | On screen | Diagram |
|---|---|---|---|
| 0:00 | Title | INVICTUS-CORE · 2D adjudication architecture | Ring draws on, words fade in |
| 0:04.5 | The map | Three zones. Nine stages. | Spine, nine stage marks, L / C / R brackets |
| 0:10.0 | Stage 01 · L | A person draws the sample. | Plan → sampler → clock, arrows draw |
| 0:13.4 | Stage 02 · L | The counterparty is screened. | Screen panel and enrol panel, ticks land |
| 0:16.8 | Stage 03 · R | The origin hash is minted at the gate. | Five attestation bars → one hash chip |
| 0:20.4 | Stage 04 · L | Every handoff is chained. | Five links build left to right |
| 0:23.8 | Stage 05 · C | Two extractors read the number. | Field table, one row fails, HOLD chip |
| 0:27.4 | Stage 06 · C | The date decides which limit applies. | Date card → the limit that applies |
| 0:30.6 | Stage 07 · C | Four states, not two. | Four state chips, statutory and policy apart |
| 0:34.0 | Stage 08 · R | Release needs two people and three key classes. | Three key classes, two people, release gate |
| 0:37.2 | Stage 09 · C | The bundle verifies without our servers. | Bundle card, three checks land |
| 0:40.8 | The limit | What this does not show | Closing label: `RULE PACK UNSIGNED` |

The closing card carries `PROPOSAL · RULE PACK UNSIGNED · REGULATORY STATUS UNVERIFIED`. Keep it.

## 3. Honesty notes

- The hash value and the date on screen are **illustrative form**, not a real record. They show the shape of the field, not a value.
- The film shows the design of stage 08. The key split is ratified and not implemented. The closing label says so.
- No sentence claims a regulatory finding. The label says the status is unverified.

## 4. Rebuild

```
python docs/video_build/gen_2d_video.py                 # 1350 frames, 3840x2160
ffmpeg -y -framerate 30 -i docs/video_build/frames2d/f%04d.png \
  -vf "scale=1920:1080:flags=lanczos,noise=alls=4:allf=t,\
fade=t=in:st=0:d=0.6,fade=t=out:st=44.2:d=0.8,format=yuv420p" \
  -c:v libx264 -preset slow -crf 19 -r 30 -movflags +faststart \
  docs/INVICTUS_2D_ANIMATED_v1.mp4
```

A slower still check: `python gen_2d_video.py preview 11.4 19.6 35.8` writes stills and a contact sheet to `docs/video_build/preview/`.

To change a scene, edit its table or its scene function in the same file. The scene list at the bottom holds the start time and the length in seconds.

## 5. Word sweep

The on-screen text follows `AEGIS.md` §5 and OD-38: no banned outbound words. A reworded line is a new claim. Sweep the scene table again before release.
