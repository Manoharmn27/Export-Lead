# Builds the 11 cinematic scene cards for the Invictus explainer film cut.
# Each card is a 1920x1080 HTML page: photo, veil, stage label, headline, subline.
import os, json

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards")
os.makedirs(OUT, exist_ok=True)

scenes = [
    # (image, label, headline, subline, align)
    ("s1.jpg",  "PROPOSAL  ·  V8.1", "The sample and the record",
     "Invictus-Core · 2D adjudication architecture", "left"),
    ("s2.jpg",  "STAGE 01  ·  ZONE L", "A person draws the sample.",
     "A recorded plan. An allow-listed sampler. A device clock inside the server window.", "left"),
    ("s3.jpg",  "STAGE 02  ·  ZONE L", "The counterparty is screened.",
     "An assertion with a time limit. An enrolled device key.", "right"),
    ("s4.jpg",  "STAGE 03  ·  ZONE R", "The origin hash is minted at the gate.",
     "Not on the app. Five attestations in one fixed, length-prefixed form.", "left"),
    ("s5.jpg",  "STAGE 04  ·  ZONE L", "Every handoff is chained.",
     "Each link carries the last hash. The seal id must match the certificate.", "right"),
    ("s6.jpg",  "STAGE 05  ·  ZONE C", "The number is locked and read field by field.",
     "Two extractors. Agreement per field. A difference escalates.", "left"),
    ("s7.jpg",  "STAGE 06  ·  ZONE C", "The date decides which limit applies.",
     "An assertion with a digest. Drift starts a new evaluation.", "right"),
    ("s8.jpg",  "STAGE 07  ·  ZONE C", "Four states, not two.",
     "Non-detect, below quantification, equal, present. Statutory and policy reasons stay apart.", "left"),
    ("s9.jpg",  "STAGE 08  ·  ZONE R", "Release needs two people and three key classes.",
     "One signature cannot release a lot.", "right"),
    ("s10.jpg", "STAGE 09  ·  ZONE C", "The bundle verifies without our servers.",
     "Published key. Timestamp anchor. Replay from the record.", "left"),
    ("s11.jpg", "WHAT THIS DOES NOT SHOW", "That the sample stood for the whole lot.",
     "PROPOSAL  ·  RULE PACK UNSIGNED  ·  REGULATORY STATUS UNVERIFIED", "center"),
]

TPL = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  html,body{{width:1920px;height:1080px;overflow:hidden;background:#05080f}}
  .shot{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:"Segoe UI",ui-sans-serif,system-ui,sans-serif}}
  img{{position:absolute;inset:0;width:1920px;height:1080px;object-fit:cover;filter:saturate(.86) contrast(1.08) brightness(.92)}}
  .grade{{position:absolute;inset:0;background:
     radial-gradient(ellipse at 50% 40%,rgba(0,0,0,0) 35%,rgba(3,7,14,.55) 100%),
     linear-gradient(180deg,rgba(3,7,14,.35) 0%,rgba(3,7,14,0) 30%,rgba(3,7,14,.55) 78%,rgba(3,7,14,.92) 100%)}}
  .side{{position:absolute;inset:0}}
  .side.left{{background:linear-gradient(90deg,rgba(4,8,16,.92) 0%,rgba(4,8,16,.72) 26%,rgba(4,8,16,.15) 48%,rgba(4,8,16,0) 62%)}}
  .side.right{{background:linear-gradient(270deg,rgba(4,8,16,.92) 0%,rgba(4,8,16,.72) 26%,rgba(4,8,16,.15) 48%,rgba(4,8,16,0) 62%)}}
  .txt{{position:absolute;bottom:130px;width:1080px}}
  .txt.left{{left:120px}}
  .txt.right{{right:120px;text-align:left}}
  .txt.center{{left:120px;right:120px;width:auto;text-align:center;bottom:auto;top:50%;transform:translateY(-50%)}}
  .lbl{{font-family:"Consolas",ui-monospace,monospace;font-size:20px;letter-spacing:.22em;color:#5eead4;text-transform:uppercase;opacity:.9}}
  h1{{font-size:62px;line-height:1.08;font-weight:700;letter-spacing:-.02em;color:#f6f9fd;margin-top:22px;text-shadow:0 2px 30px rgba(0,0,0,.7)}}
  .sub{{font-size:27px;line-height:1.45;color:#c3cedd;margin-top:22px;max-width:980px;text-shadow:0 2px 20px rgba(0,0,0,.8)}}
  .rule{{width:150px;height:2px;background:linear-gradient(90deg,#5eead4,rgba(94,234,212,0));margin-top:30px}}
  .bar{{position:absolute;left:0;right:0;bottom:0;height:3px;background:linear-gradient(90deg,rgba(94,234,212,.65),rgba(94,234,212,.05))}}
</style></head><body>
 <div class="shot">
  <img src="../{img}">
  <div class="grade"></div>
  <div class="side {align}"></div>
  <div class="txt {align}">
    <div class="lbl">{label}</div>
    <h1>{head}</h1>
    <div class="rule"></div>
    <div class="sub">{sub}</div>
  </div>
  <div class="bar"></div>
 </div>
</body></html>
"""

for i, (img, label, head, sub, align) in enumerate(scenes, start=1):
    html = TPL.format(img=img, label=label, head=head, sub=sub, align=align)
    with open(os.path.join(OUT, "card%02d.html" % i), "w", encoding="utf-8") as f:
        f.write(html)

with open(os.path.join(OUT, "scenes.json"), "w", encoding="utf-8") as f:
    json.dump([{"n": i, "img": s[0], "label": s[1], "head": s[2], "sub": s[3]} for i, s in enumerate(scenes, 1)], f, indent=1)

print("wrote", len(scenes), "cards to", OUT)
