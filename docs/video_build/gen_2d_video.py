# -*- coding: utf-8 -*-
# Renders the Invictus 2D motion-graphics film, frame by frame, with Pillow.
# Vector only: no photographs, no stock footage. 1920x1080, 30 fps, 45 s.
#   python gen_2d_video.py preview 2.2 7.5 11.8     -> stills + sheet
#   python gen_2d_video.py                          -> all frames to frames2d/
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, S = 1920, 1080, 30, 2
PW, PH = W * S, H * S
ROOT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(ROOT, "frames2d")
PREV = os.path.join(ROOT, "preview")

INK  = (246, 249, 253)
MUT  = (150, 166, 187)
DIM  = (101, 117, 138)
TEAL = (94, 234, 212)
AMBER= (251, 191, 36)
RED  = (248, 113, 113)
CARD = (11, 17, 29)
EDGE = (46, 60, 80)

TOTAL = 45.0
G = 1.0  # scene fade multiplier, set per frame

# ---------------------------------------------------------------- helpers
_fc = {}
_FP = {"bold": "C:/Windows/Fonts/segoeuib.ttf",
       "semi": "C:/Windows/Fonts/seguisb.ttf",
       "reg":  "C:/Windows/Fonts/segoeui.ttf",
       "mono": "C:/Windows/Fonts/consola.ttf",
       "monob":"C:/Windows/Fonts/consolab.ttf"}

def F(kind, size):
    k = (kind, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(_FP[kind], int(size * S))
    return _fc[k]

def q(v):
    return int(round(v * S))

def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x

def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def lerp(a, b, x):
    return a + (b - a) * x

def bg(y):
    f = clamp(y / H)
    return tuple(int(round(lerp(8, 4, f)) if i == 0 else
                 (lerp(12, 7, f) if i == 1 else lerp(21, 13, f))) for i in range(3))

def C(rgb, a=1.0, y=540):
    a = clamp(a * G)
    b = bg(y)
    return tuple(int(round(rgb[i] * a + b[i] * (1 - a))) for i in range(3))

def box(d, x, y, w, h, r=14, fill=None, a=1.0, line=None, lw=2, la=None):
    xy = [q(x), q(y), q(x + w), q(y + h)]
    if fill is not None:
        d.rounded_rectangle(xy, radius=q(r), fill=C(fill, a, y))
    if line is not None:
        d.rounded_rectangle(xy, radius=q(r), outline=C(line, a if la is None else la, y),
                            width=max(1, q(lw)))

def txt(d, x, y, s, f, fill, a=1.0, anchor="la"):
    d.text((q(x), q(y)), s, font=f, fill=C(fill, a, y), anchor=anchor)

def tracked(d, x, y, s, f, fill, a=1.0, anchor="la"):
    """Letter-spaced label. Join with thin spaces."""
    txt(d, x, y, "\u2009".join(s), f, fill, a, anchor)

def line(d, x1, y1, x2, y2, fill, a=1.0, lw=2):
    d.line([q(x1), q(y1), q(x2), q(y2)], fill=C(fill, a, (y1 + y2) / 2), width=max(1, q(lw)))

def arrow(d, x1, y, x2, fill, a=1.0, lw=2, head=9):
    line(d, x1, y, x2 - head, y, fill, a, lw)
    d.polygon([(q(x2), q(y)), (q(x2 - head * 1.6), q(y - head * 0.75)),
               (q(x2 - head * 1.6), q(y + head * 0.75))], fill=C(fill, a, y))

def circle(d, cx, cy, r, fill=None, a=1.0, line=None, lw=2):
    xy = [q(cx - r), q(cy - r), q(cx + r), q(cy + r)]
    if fill is not None:
        d.ellipse(xy, fill=C(fill, a, cy))
    if line is not None:
        d.ellipse(xy, outline=C(line, a, cy), width=max(1, q(lw)))

def tick(d, cx, cy, s, color, a=1.0, lw=2.4):
    line(d, cx - s * 0.5, cy, cx - s * 0.1, cy + s * 0.4, color, a, lw)
    line(d, cx - s * 0.1, cy + s * 0.4, cx + s * 0.6, cy - s * 0.5, color, a, lw)

# ---------------------------------------------------------------- base plate
def build_base():
    base = Image.new("RGB", (PW, PH))
    d = ImageDraw.Draw(base)
    for yy in range(PH):
        f = yy / PH
        d.line([(0, yy), (PW, yy)],
               fill=(int(lerp(9, 4, f)), int(lerp(13, 7, f)), int(lerp(23, 13, f))))
    for x in range(80, W, 80):
        d.line([(q(x), 0), (q(x), PH)], fill=(16, 22, 34))
    for y in range(80, H, 80):
        d.line([(0, q(y)), (PW, q(y))], fill=(16, 22, 34))
    # vignette from a small mask, resized up
    m = Image.new("L", (120, 68))
    md = ImageDraw.Draw(m)
    for yy in range(68):
        for xx in range(120):
            dx, dy = (xx / 119 - 0.5) * 1.9, (yy / 67 - 0.5) * 1.9
            r = math.hypot(dx, dy)
            md.point((xx, yy), int(clamp((r - 0.55) / 0.75) ** 1.4 * 210))
    m = m.resize((PW, PH), Image.BICUBIC)
    base = Image.composite(Image.new("RGB", (PW, PH), (2, 4, 9)), base, m)
    return base

# ---------------------------------------------------------------- chrome
def chrome(d, t):
    tracked(d, W - 140, 58, "PROPOSAL  V8.1", F("mono", 14), DIM, 0.85, anchor="ra")
    tracked(d, 140, 58, "INVICTUS-CORE  2D ADJUDICATION", F("mono", 14), DIM, 0.7)
    y = 1032
    line(d, 140, y, W - 140, y, (36, 47, 64), 1.0, 1.2)
    line(d, 140, y, 140 + (W - 280) * clamp(t / TOTAL), y, TEAL, 0.55, 1.2)
    for i in range(9):
        x = 140 + (W - 280) * i / 8
        line(d, x, y - 4, x, y + 4, (60, 74, 94), 0.8, 1)

def head(d, label, claim, a):
    tracked(d, 140, 128, label, F("mono", 16), TEAL, 0.9 * a)
    txt(d, 140, 162, claim, F("bold", 42), INK, a)
    line(d, 140, 236, 250, 236, TEAL, 0.5 * a, 2)

def cap(d, s, a):
    txt(d, 140, 900, s, F("reg", 21), MUT, a)

def label_panel(d, x, y, lbl, title, a, w=400, h=170):
    box(d, x, y, w, h, 12, CARD, 0.92 * a, EDGE, 1.4, 0.85 * a)
    tracked(d, x + 26, y + 26, lbl, F("mono", 13), TEAL, 0.85 * a)
    txt(d, x + 26, y + 58, title, F("semi", 24), INK, a)
    return (x, y, w, h)

# ---------------------------------------------------------------- scenes
def s_title(t, p):
    a = ease((t - 0.25) / 0.9)
    a2 = ease((t - 0.85) / 0.9)
    a3 = ease((t - 1.5) / 0.9)
    cx = W / 2
    # slow ring
    r = 334
    pts = []
    for i in range(121):
        ang = math.radians(-90 + 360 * (i / 120) * ease(t / 3.2))
        pts.append((q(cx + r * math.cos(ang)), q(560 + r * math.sin(ang))))
    if len(pts) > 1:
        d_poly = pts
        for i in range(len(d_poly) - 1):
            line(DRW, d_poly[i][0] / S, d_poly[i][1] / S, d_poly[i + 1][0] / S, d_poly[i + 1][1] / S, (52, 82, 82), 0.55 * a)
    tracked(d, cx, 396, "PROPOSAL", F("mono", 15), TEAL, a, anchor="ma")
    txt(d, cx, 424, "INVICTUS-CORE", F("bold", 72), INK, a, anchor="ma")
    line(d, cx - 130 * ease((t - 0.6) / 0.7), 542, cx + 130 * ease((t - 0.6) / 0.7), 542, TEAL, 0.7 * a2, 2)
    txt(d, cx, 578, "2D adjudication architecture", F("reg", 30), MUT, a2, anchor="ma")
    txt(d, cx, 648, "Nine stages. Three zones. One record.", F("mono", 17), DIM, 0.9 * a3, anchor="ma")

def s_map(t, p):
    a = ease(t / 0.5)
    head(d, "THE MAP", "Three zones. Nine stages.", a)
    x0, x1, y = 180, 1740, 500
    span = (x1 - x0) * ease((t - 0.25) / 1.1)
    line(d, x0, y, x0 + span, y, (58, 74, 96), a, 2)
    for i in range(9):
        ax = x0 + (x1 - x0) * i / 8
        aa = ease((t - 0.5 - i * 0.09) / 0.45)
        if aa <= 0:
            continue
        circle(d, ax, y, 7, TEAL, 0.95 * aa, TEAL, 0.0)
        circle(d, ax, y, 15, line=TEAL, a=0.35 * aa, lw=1.2)
    zones = [("ZONE L", "sample side", 180, 660), ("ZONE C", "the check", 660, 1180), ("ZONE R", "gate and release", 1180, 1740)]
    for i, (z, sub, za, zb) in enumerate(zones):
        aa = ease((t - 1.1 - i * 0.2) / 0.6)
        if aa <= 0:
            continue
        yy = 588
        line(d, za + 6, yy, zb - 6, yy, TEAL, 0.35 * aa, 1.4)
        line(d, za + 6, yy - 8, za + 6, yy + 8, TEAL, 0.5 * aa, 1.4)
        line(d, zb - 6, yy - 8, zb - 6, yy + 8, TEAL, 0.5 * aa, 1.4)
        tracked(d, za + 6, yy + 24, z, F("monob", 18), INK, aa)
        txt(d, za + 6, yy + 56, sub, F("reg", 21), MUT, aa)
    cap(d, "The record moves between them. The sequence is fixed.", ease((t - 1.8) / 0.7))

def s_stage01(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 01  ZONE L", "A person draws the sample.", a)
    xs = [230, 760, 1290]
    w, h, y = 400, 190, 400
    items = [("PLAN", "Recorded", "before the draw"),
             ("SAMPLER", "A named person", "on the allow-list"),
             ("CLOCK", "A device clock", "inside the window")]
    for i, (lbl, l1, l2) in enumerate(items):
        aa = ease((t - 0.25 - i * 0.35) / 0.6)
        if aa <= 0:
            continue
        box(d, xs[i], y, w, h, 12, CARD, 0.92 * aa, EDGE, 1.4, 0.85 * aa)
        tracked(d, xs[i] + 28, y + 28, lbl, F("mono", 14), TEAL, 0.9 * aa)
        txt(d, xs[i] + 28, y + 66, l1, F("semi", 26), INK, aa)
        txt(d, xs[i] + 28, y + 108, l2, F("reg", 20), MUT, aa)
    for i in range(2):
        aa = ease((t - 0.85 - i * 0.35) / 0.5)
        if aa > 0:
            arrow(d, xs[i] + w + 15, y + h / 2, xs[i] + w + 105, TEAL, 0.8 * aa, 1.8)
    cap(d, "The plan is recorded before the hand moves.", ease((t - 1.6) / 0.7))

def s_stage02(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 02  ZONE L", "The counterparty is screened.", a)
    y, h = 400, 250
    for i, (lbl, ttl, sub) in enumerate([("SCREEN", "An assertion", "with a time limit"),
                                         ("ENROL", "A device key", "on the allow-list")]):
        x = 340 + i * 640
        aa = ease((t - 0.3 - i * 0.45) / 0.7)
        if aa <= 0:
            continue
        box(d, x, y, 600, h, 14, CARD, 0.92 * aa, EDGE, 1.4, 0.85 * aa)
        tracked(d, x + 32, y + 34, lbl, F("mono", 14), TEAL, 0.85 * aa)
        txt(d, x + 32, y + 74, ttl, F("bold", 32), INK, aa)
        txt(d, x + 32, y + 128, sub, F("reg", 21), MUT, aa)
        tick(d, x + 520, y + 62, 26, TEAL, 0.9 * ease((t - 0.9 - i * 0.45) / 0.4), 3)
    line(d, 960, 470, 960, 640, (46, 60, 80), 0.5 * a, 1.4)
    cap(d, "A screened counterparty. An enrolled device.", ease((t - 1.6) / 0.7))

def s_stage03(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 03  ZONE R", "The origin hash is minted at the gate.", a)
    names = ["SAMPLER", "DEVICE", "CLOCK", "PLAN", "SEAL"]
    bx, bw, bh, gap = 230, 560, 36, 14
    by = 356
    for i, n in enumerate(names):
        aa = ease((t - 0.2 - i * 0.14) / 0.45)
        if aa <= 0:
            continue
        yy = by + i * (bh + gap)
        box(d, bx, yy, bw, bh, 6, (16, 26, 40), 0.95 * aa, (44, 60, 82), 1.0, aa)
        line(d, bx + 10, yy + bh / 2, bx + 10 + (bw - 190) * 0.62, yy + bh / 2, TEAL, 0.38 * aa, 1.4)
        tracked(d, bx + bw - 168, yy + 11, n, F("mono", 13), MUT, 0.95 * aa)
    aa = ease((t - 1.0) / 0.5)
    if aa > 0:
        arrow(d, bx + bw + 24, by + 120, bx + bw + 132, TEAL, 0.75 * aa, 1.8)
        box(d, bx + bw + 155, by + 46, 660, 138, 14, (13, 34, 38), 0.95 * aa, TEAL, 1.5, 0.75 * aa)
        tracked(d, bx + bw + 190, by + 78, "ORIGIN HASH", F("mono", 14), TEAL, 0.9 * aa)
        txt(d, bx + bw + 190, by + 108, "sha-256  \u00b7  9f3c \u2026 a71d", F("mono", 30), INK, aa)
        txt(d, bx + bw + 190, by + 210, "Minted at the intake gate, not on the app.", F("reg", 21), MUT, ease((t - 1.5) / 0.5))
    cap(d, "Five attestations in one fixed, length-prefixed form.", ease((t - 1.9) / 0.7))

def s_stage04(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 04  ZONE L", "Every handoff is chained.", a)
    n, lw_, lh, gap = 5, 176, 110, 84
    total = n * lw_ + (n - 1) * gap
    x0 = (W - total) / 2
    y = 450
    for i in range(n):
        x = x0 + i * (lw_ + gap)
        aa = ease((t - 0.25 - i * 0.3) / 0.5)
        if aa <= 0:
            continue
        box(d, x, y, lw_, lh, 12, CARD, 0.94 * aa, EDGE, 1.4, 0.9 * aa)
        tracked(d, x + 18, y + 22, "LINK %d" % (i + 1), F("mono", 12), TEAL, 0.85 * aa)
        txt(d, x + 18, y + 52, "h%d \u2026" % i, F("mono", 21), INK, aa)
        circle(d, x + lw_ - 22, y + 30, 4, TEAL, (0.70 if i else 0.30) * aa)
        if i > 0:
            la_ = ease((t - 0.4 - i * 0.3) / 0.4)
            if la_ > 0:
                line(d, x - gap, y + lh / 2, x, y + lh / 2, TEAL, 0.45 * la_, 1.4)
    cap(d, "Each link carries the last hash. The seal id must match the certificate.", ease((t - 2.0) / 0.7))

def s_stage05(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 05  ZONE C", "Two extractors read the number.", a)
    rows = [("moisture", "8.4", "8.4", True), ("protein", "21.1", "21.1", True),
            ("ash", "1.9", "1.9", True), ("fibre", "3.2", "3.6", False), ("fat", "0.6", "0.6", True)]
    x = 300
    yy = 360
    rh = 74
    tracked(d, x, yy - 34, "FIELD", F("mono", 12), DIM, 0.8 * a)
    tracked(d, x + 470, yy - 34, "EXTRACTOR A", F("mono", 12), DIM, 0.8 * a)
    tracked(d, x + 700, yy - 34, "EXTRACTOR B", F("mono", 12), DIM, 0.8 * a)
    line(d, x, yy - 8, x + 1050, yy - 8, (44, 58, 78), 0.7 * a, 1.2)
    for i, (name, va, vb, ok) in enumerate(rows):
        aa = ease((t - 0.2 - i * 0.2) / 0.4)
        if aa <= 0:
            continue
        ry = yy + i * rh
        txt(d, x, ry, name, F("reg", 22), INK, aa)
        txt(d, x + 470, ry, va, F("mono", 22), MUT, aa)
        txt(d, x + 700, ry, vb, F("mono", 22), (MUT if ok else AMBER), aa)
        if ok:
            tick(d, x + 940, ry + 8, 20, TEAL, 0.85 * aa, 2.2)
        else:
            line(d, x + 928, ry - 2, x + 952, ry + 20, AMBER, 0.95 * aa, 2.6)
            line(d, x + 952, ry - 2, x + 928, ry + 20, AMBER, 0.95 * aa, 2.6)
    aa = ease((t - 1.6) / 0.55)
    if aa > 0:
        box(d, 1380, 500, 300, 76, 10, (38, 28, 8), 0.95 * aa, AMBER, 1.4, 0.85 * aa)
        tracked(d, 1410, 526, "HOLD", F("monob", 20), AMBER, aa)
        txt(d, 1380, 600, "The lot stops.", F("reg", 19), MUT, ease((t - 1.9) / 0.5))
    cap(d, "Agreement per field. A difference escalates.", ease((t - 2.2) / 0.7))

def s_stage06(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 06  ZONE C", "The date decides which limit applies.", a)
    x, y = 260, 400
    box(d, x, y, 480, 210, 14, CARD, 0.94 * a, EDGE, 1.4, 0.85 * a)
    tracked(d, x + 30, y + 30, "CLEARANCE DATE", F("mono", 13), TEAL, 0.85 * a)
    txt(d, x + 30, y + 64, "12 MAR", F("bold", 46), INK, a)
    aa = ease((t - 0.8) / 0.6)
    if aa > 0:
        arrow(d, x + 500, y + 105, x + 590, TEAL, 0.7 * aa, 1.6)
    for i, (lbl, val, hit) in enumerate([("LIMIT A", "applies to this date", True), ("LIMIT B", "applies to a later date", False)]):
        aa = ease((t - 0.6 - i * 0.3) / 0.6)
        if aa <= 0:
            continue
        yy = y + i * 120
        box(d, 880, yy, 660, 96, 10, (14, 22, 34) if not hit else (13, 34, 36), 0.95 * aa,
            TEAL if hit else EDGE, 1.4, (0.7 if hit else 0.7) * aa)
        tracked(d, 910, yy + 22, lbl, F("mono", 13), TEAL if hit else DIM, 0.9 * aa)
        txt(d, 910, yy + 46, val, F("reg", 21), INK if hit else MUT, aa)
        if hit:
            tick(d, 1470, yy + 48, 24, TEAL, 0.95 * ease((t - 1.3) / 0.4), 2.8)
    txt(d, 260, 680, "It enters as an assertion with a digest.", F("reg", 21), MUT, ease((t - 1.7) / 0.6))
    txt(d, 260, 718, "Drift starts a new evaluation.", F("reg", 21), MUT, ease((t - 2.0) / 0.6))
    cap(d, "The date, not the matrix, selects the limit.", ease((t - 2.2) / 0.7))

def s_stage07(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 07  ZONE C", "Four states, not two.", a)
    states = ["NON-DETECT", "BELOW QUANTIFICATION", "EQUAL", "PRESENT"]
    w, h, gap = 320, 116, 40
    total = len(states) * w + (len(states) - 1) * gap
    x0 = (W - total) / 2
    for i, s in enumerate(states):
        aa = ease((t - 0.2 - i * 0.2) / 0.45)
        if aa <= 0:
            continue
        x = x0 + i * (w + gap)
        box(d, x, 400, w, h, 12, CARD, 0.94 * aa, TEAL, 1.3, 0.45 * aa)
        n = s.split()
        if len(n) == 2:
            tracked(d, x + 22, 432, n[0], F("mono", 13), INK, 0.95 * aa)
            tracked(d, x + 22, 460, n[1], F("mono", 13), INK, 0.95 * aa)
        else:
            tracked(d, x + 22, 448, s, F("mono", 14), INK, 0.95 * aa)
    aa = ease((t - 1.2) / 0.6)
    if aa > 0:
        line(d, 820, 590, 820, 730, (44, 58, 78), 0.7 * aa, 1.4)
        for i, (lbl, sub, x) in enumerate([("STATUTORY", "a limit or a duty", 400), ("POLICY", "a choice of the buyer", 1000)]):
            ab = ease((t - 1.35 - i * 0.25) / 0.6)
            if ab <= 0:
                continue
            tracked(d, x, 592, lbl, F("mono", 14), TEAL, 0.9 * ab)
            txt(d, x, 622, sub, F("reg", 20), MUT, ab)
    cap(d, "Statutory and policy reasons stay apart.", ease((t - 2.1) / 0.7))

def s_stage08(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 08  ZONE R", "Release needs two people and three key classes.", a)
    for i in range(3):
        aa = ease((t - 0.2 - i * 0.18) / 0.45)
        if aa <= 0:
            continue
        yy = 356 + i * 86
        box(d, 230, yy, 520, 68, 10, (14, 22, 34), 0.95 * aa, (44, 60, 82), 1.2, aa)
        tracked(d, 262, yy + 25, "KEY CLASS %d" % (i + 1), F("mono", 14), MUT, 0.95 * aa)
        circle(d, 690, yy + 34, 5, TEAL, 0.7 * aa)
    for i in range(2):
        aa = ease((t - 0.9 - i * 0.3) / 0.5)
        if aa <= 0:
            continue
        cx = 930
        cy = 440 + i * 150
        circle(d, cx, cy, 34, (16, 30, 38), 0.95 * aa, line=TEAL, lw=1.4)
        txt(d, cx, cy + 50, "PERSON %s" % ("A" if i == 0 else "B"), F("mono", 13), MUT, 0.9 * aa, anchor="ma")
    aa = ease((t - 1.6) / 0.6)
    if aa > 0:
        arrow(d, 800, 390, 1120, TEAL, 0.5 * aa, 1.8)
        arrow(d, 1000, 500, 1120, TEAL, 0.5 * aa, 1.8)
        box(d, 1120, 330, 500, 240, 16, (13, 34, 36), 0.95 * aa, TEAL, 1.6, 0.75 * aa)
        tracked(d, 1156, 378, "RELEASE", F("mono", 16), TEAL, 0.95 * aa)
        txt(d, 1156, 416, "two signatures", F("semi", 30), INK, aa)
        txt(d, 1156, 464, "across three key classes", F("reg", 21), MUT, aa)
    cap(d, "One signature cannot release a lot.", ease((t - 2.0) / 0.7))

def s_stage09(t, p):
    a = ease(t / 0.45)
    head(d, "STAGE 09  ZONE C", "The bundle verifies without our servers.", a)
    x, y, w, h = 300, 360, 1320, 380
    box(d, x, y, w, h, 16, CARD, 0.95 * a, EDGE, 1.4, 0.9 * a)
    tracked(d, x + 40, y + 34, "BUNDLE", F("mono", 13), TEAL, 0.85 * a)
    rows = ["Published key", "Timestamp anchor", "Replay from the record"]
    for i, r in enumerate(rows):
        aa = ease((t - 0.4 - i * 0.3) / 0.5)
        if aa <= 0:
            continue
        yy = y + 88 + i * 78
        txt(d, x + 40, yy, r, F("reg", 24), INK, aa)
        tick(d, x + w - 60, yy + 14, 24, TEAL, 0.95 * aa, 2.6)
        line(d, x + 40, yy + 44, x + w - 40, yy + 44, (34, 44, 60), 0.55 * aa, 1)
    txt(d, W / 2, y + h + 40, "A reader replays the record and reaches the same hash.", F("reg", 20), MUT, ease((t - 1.9) / 0.6), anchor="ma")
    cap(d, "Published key. Timestamp anchor. Replay from the record.", ease((t - 2.2) / 0.7))

def s_close(t, p):
    a = ease(t / 0.6)
    cx = W / 2
    tracked(d, cx, 400, "THE LIMIT", F("mono", 15), TEAL, 0.9 * a, anchor="ma")
    txt(d, cx, 430, "What this does not show", F("bold", 54), INK, a, anchor="ma")
    txt(d, cx, 520, "That the sample stood for the whole lot.", F("reg", 30), MUT, ease((t - 0.6) / 0.7), anchor="ma")
    line(d, cx - 120, 606, cx + 120, 606, TEAL, 0.55 * ease((t - 0.9) / 0.6), 2)
    txt(d, cx, 650, "That limit is printed on the bundle.", F("reg", 24), INK, ease((t - 1.3) / 0.7), anchor="ma")
    tracked(d, cx, 880, "PROPOSAL  \u00b7  RULE PACK UNSIGNED  \u00b7  REGULATORY STATUS UNVERIFIED",
            F("mono", 15), TEAL, 0.9 * ease((t - 1.7) / 0.8), anchor="ma")

SCENES = [
    (0.0, 4.5, s_title),
    (4.5, 5.5, s_map),
    (10.0, 3.4, s_stage01),
    (13.4, 3.4, s_stage02),
    (16.8, 3.6, s_stage03),
    (20.4, 3.4, s_stage04),
    (23.8, 3.6, s_stage05),
    (27.4, 3.2, s_stage06),
    (30.6, 3.4, s_stage07),
    (34.0, 3.2, s_stage08),
    (37.2, 3.6, s_stage09),
    (40.8, 4.2, s_close),
]

DRW = None
d = None

def render(t):
    global G, DRW, d
    img = BASE.copy()
    DRW = ImageDraw.Draw(img)
    d = DRW
    for start, dur, fn in SCENES:
        if t < start - 0.5 or t > start + dur + 0.5:
            continue
        head_a = min(ease((t - start) / 0.38), ease((start + dur - t) / 0.32))
        if head_a <= 0.002:
            continue
        G = head_a
        fn(t - start, clamp((t - start) / dur))
    G = 1.0
    chrome(DRW, t)
    G = 1.0
    return img

BASE = None

def main():
    global BASE
    BASE = build_base()
    args = sys.argv[1:]
    if args and args[0] == "preview":
        os.makedirs(PREV, exist_ok=True)
        times = [float(a) for a in args[1:]]
        shots = []
        for t in times:
            p = os.path.join(PREV, "t%05.1f.png" % t)
            im = render(t)
            im.save(p)
            shots.append(im.resize((640, 360), Image.LANCZOS))
            print("wrote", p)
        cols = 3
        rows = (len(shots) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 640, rows * 360), (0, 0, 0))
        for i, s in enumerate(shots):
            sheet.paste(s, ((i % cols) * 640, (i // cols) * 360))
        sheet.save(os.path.join(PREV, "sheet.png"))
        print("sheet", os.path.join(PREV, "sheet.png"))
        return
    os.makedirs(FRAMES, exist_ok=True)
    n = int(TOTAL * FPS)
    for i in range(n):
        render(i / FPS).save(os.path.join(FRAMES, "f%04d.png" % i))
        if i % 90 == 0:
            print("frame", i, "of", n, flush=True)
    print("done", n, "frames")

if __name__ == "__main__":
    main()
