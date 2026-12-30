# -*- coding: utf-8 -*-
# Invictus-Core - 2D cartoon walkthrough of stage 01 to the lab handoff.
# Flat vector characters, drawn frame by frame with Pillow. 1920x1080, 30 fps, 74 s.
#   python gen_cartoon_v1.py preview 3 10 20 33 43 50 60 70
#   python gen_cartoon_v1.py
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1920, 1080, 30, 2
PW, PH = W * S, H * S
ROOT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(ROOT, "frames_cartoon2")
PREV = os.path.join(ROOT, "preview_cartoon")

SKY_T = (176, 208, 230)
SKY_B = (223, 236, 244)
ROAD  = (122, 132, 142)
ROAD_D= (100, 110, 121)
BENCH = (226, 234, 241)
BENCH_D=(196, 208, 219)
WALL  = (238, 243, 248)
INK   = (22, 32, 46)
INK2  = (58, 74, 92)
TEAL  = (18, 150, 134)
TEALD = (12, 112, 100)
NAVY  = (32, 58, 86)
RED   = (176, 68, 52)
SACK  = (208, 188, 152)
SKIN  = (231, 178, 133)
GLOVE = (238, 242, 246)
BOOT  = (52, 60, 70)
HAIR  = (56, 40, 34)
VEST  = (236, 130, 48)
VESTD = (188, 98, 32)
STRIP = (232, 238, 244)
GLASS = (206, 224, 234)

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

def q(v): return int(round(v * S))

def clamp(x, lo=0.0, hi=1.0): return lo if x < lo else hi if x > hi else x
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

def mix(c1, c2, x):
    x = clamp(x)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * x)) for i in range(3))

# ---------------------------------------------------------------- canvas
D = None
ALPHA = 1.0
BACK = (255, 255, 255)

def C(rgb, a=1.0):
    a = clamp(a * ALPHA)
    return mix(BACK, rgb, a)

def box(x, y, w, h, r=10, fill=None, a=1.0, line=None, lw=2):
    xy = [q(x), q(y), q(x + w), q(y + h)]
    if fill is not None:
        D.rounded_rectangle(xy, radius=q(r), fill=C(fill, a))
    if line is not None:
        D.rounded_rectangle(xy, radius=q(r), outline=C(line, a), width=max(1, q(lw)))

def rect(x, y, w, h, fill, a=1.0):
    D.rectangle([q(x), q(y), q(x + w), q(y + h)], fill=C(fill, a))

def poly(pts, fill, a=1.0, line=None, lw=2):
    p = [(q(x), q(y)) for x, y in pts]
    D.polygon(p, fill=C(fill, a))
    if line is not None:
        D.line(p + [p[0]], fill=C(line, a), width=max(1, q(lw)), joint="curve")

def ell(cx, cy, rx, ry=None, fill=None, a=1.0, line=None, lw=2):
    ry = rx if ry is None else ry
    xy = [q(cx - rx), q(cy - ry), q(cx + rx), q(cy + ry)]
    if fill is not None:
        D.ellipse(xy, fill=C(fill, a))
    if line is not None:
        D.ellipse(xy, outline=C(line, a), width=max(1, q(lw)))

def txt(x, y, s, f, fill, a=1.0, anchor="la"):
    D.text((q(x), q(y)), s, font=f, fill=C(fill, a), anchor=anchor)

def tracked(x, y, s, f, fill, a=1.0, anchor="la"):
    txt(x, y, "\u2009".join(s), f, fill, a, anchor)

def ln(x1, y1, x2, y2, fill, a=1.0, w=2):
    D.line([q(x1), q(y1), q(x2), q(y2)], fill=C(fill, a), width=max(1, q(w)))

def arrow(x1, y, x2, fill, a=1.0, w=2, head=10):
    ln(x1, y, x2 - head, y, fill, a, w)
    poly([(x2, y), (x2 - head * 1.7, y - head * 0.8), (x2 - head * 1.7, y + head * 0.8)], fill, a)

def tick(cx, cy, s_, color, a=1.0, w=2.6):
    ln(cx - s_ * 0.5, cy, cx - s_ * 0.08, cy + s_ * 0.42, color, a, w)
    ln(cx - s_ * 0.08, cy + s_ * 0.42, cx + s_ * 0.62, cy - s_ * 0.5, color, a, w)

def limb(p1, p2, w, color, a=1.0):
    ln(p1[0], p1[1], p2[0], p2[1], color, a, w)
    ell(p1[0], p1[1], w / 2, None, color, a)

# ---------------------------------------------------------------- day plate
def sky(y0=0, y1=H):
    for yy in range(int(y0), int(y1), 4):
        f = clamp((yy - y0) / max(1, (y1 - y0)))
        rect(0, yy, W, 5, mix(SKY_T, SKY_B, f))

def cloud(cx, cy, s_, a=1.0):
    for dx, dy, r in [(-34, 6, 26), (0, -6, 34), (34, 4, 24), (0, 12, 30)]:
        ell(cx + dx * s_, cy + dy * s_, r * s_, None, (250, 252, 254), a)

# ---------------------------------------------------------------- character
def person(x, y, s=1.7, ph=0.0, crouch=0.0, lean=0.0, aR=(100, 8), aL=(-104, 12),
           shirt=NAVY, vest=VEST, hair=HAIR, a=1.0, badge="SGS"):
    """Flat side-view figure, facing right. y = ground line. aR/aL = shoulder, elbow degrees.

    v2 figure: a sampler in an SGS-marked vest, hair tied back, no hard hat.
    """
    hipy = y - (150 - 26 * crouch) * s
    hip = (x, hipy)
    sh = (hip[0] + math.sin(math.radians(lean)) * 95 * s, hipy - 95 * s)
    hx0, hy0 = sh[0] + 6 * s, sh[1] - 54 * s
    edge = mix(shirt, (0, 0, 0), 0.34)
    skin_edge = mix(SKIN, (0, 0, 0), 0.22)
    vedge = mix(vest, (0, 0, 0), 0.28)
    hair_edge = mix(hair, (0, 0, 0), 0.3)

    ell(x + 4 * s, y + 4 * s, 62 * s, 9 * s, fill=(0, 0, 0), a=0.14 * a)

    def leg(ang, knee, col, ol):
        kx = hip[0] + math.sin(math.radians(ang)) * 76 * s
        ky = hip[1] + math.cos(math.radians(ang)) * 76 * s
        fx = kx + math.sin(math.radians(ang + knee)) * 72 * s
        fy = ky + math.cos(math.radians(ang + knee)) * 72 * s
        limb((hip[0], hip[1]), (kx, ky), 28 * s, ol, a)
        limb((hip[0], hip[1]), (kx, ky), 22 * s, col, a)
        limb((kx, ky), (fx, fy), 23 * s, ol, a)
        limb((kx, ky), (fx, fy), 17 * s, col, a)
        box(fx - 12 * s, fy - 9 * s, 40 * s, 19 * s, 6 * s, BOOT, a)
        box(fx - 12 * s, fy - 9 * s, 26 * s, 8 * s, 4 * s, mix(BOOT, (255, 255, 255), 0.16), a)
        return (fx, fy)

    def arm(sx, sy, a1, a2, col, ol):
        ex = sx + math.cos(math.radians(a1)) * 54 * s
        ey = sy + math.sin(math.radians(a1)) * 54 * s
        hx = ex + math.cos(math.radians(a1 + a2)) * 50 * s
        hy = ey + math.sin(math.radians(a1 + a2)) * 50 * s
        limb((sx, sy), (ex, ey), 22 * s, ol, a)
        limb((sx, sy), (ex, ey), 16 * s, col, a)
        limb((ex, ey), (hx, hy), 19 * s, ol, a)
        limb((ex, ey), (hx, hy), 13 * s, col, a)
        ell(hx, hy, 10.5 * s, fill=GLOVE, a=a)
        ell(hx, hy, 10.5 * s, line=mix(GLOVE, (0, 0, 0), 0.3), lw=1.4, a=a)
        return (hx, hy)

    # hair tie and tail, behind the head
    ell(hx0 - 30 * s, hy0 - 2 * s, 12 * s, 14 * s, hair, a, hair_edge, 1.4 * s)
    ell(hx0 - 34 * s, hy0 + 20 * s, 11 * s, 15 * s, hair, a, hair_edge, 1.4 * s)
    ell(hx0 - 30 * s, hy0 + 36 * s, 8 * s, 11 * s, hair, a, hair_edge, 1.4 * s)
    box(hx0 - 36 * s, hy0 - 12 * s, 12 * s, 9 * s, 3 * s, (206, 74, 92), a)

    sa = math.sin(ph)
    leg(-15 * sa, 24 * max(0, -sa) + 4, mix(shirt, (0, 0, 0), 0.16), edge)
    arm(sh[0] - 3 * s, sh[1] + 4 * s, aL[0], aL[1], mix(shirt, (255, 255, 255), 0.10), edge)

    # shirt torso
    poly([(hip[0] - 26 * s, hip[1] + 4 * s), (hip[0] + 29 * s, hip[1] + 4 * s),
          (sh[0] + 31 * s, sh[1]), (sh[0] - 31 * s, sh[1])], shirt, a, edge, 2 * s)
    ell(hip[0], hip[1] + 2 * s, 27 * s, 12 * s, shirt, a)
    ell(sh[0], sh[1], 31 * s, 13 * s, shirt, a)

    # hi-vis vest, open at the front
    poly([(hip[0] - 21 * s, hip[1] + 6 * s), (hip[0] + 23 * s, hip[1] + 6 * s),
          (sh[0] + 26 * s, sh[1] + 3 * s), (sh[0] - 26 * s, sh[1] + 3 * s)],
         vest, a, vedge, 1.8 * s)
    ln(sh[0] - 22 * s, sh[1] + 22 * s, hip[0] - 17 * s, hip[1] - 4 * s, STRIP, 0.92 * a, 5 * s)
    ln(sh[0] - 20 * s, sh[1] + 44 * s, hip[0] - 15 * s, hip[1] + 20 * s, STRIP, 0.92 * a, 5 * s)
    ln(sh[0] - 21 * s, sh[1] + 4 * s, hip[0] - 19 * s, hip[1] + 4 * s, vedge, a * 0.8, 1.8 * s)

    leg(15 * sa, 24 * max(0, sa) + 4, shirt, edge)

    # neck and head
    limb((sh[0], sh[1] - 4 * s), (hx0, hy0 + 26 * s), 20 * s, SKIN, a)
    ell(hx0, hy0, 35 * s, 37 * s, SKIN, a, skin_edge, 1.6 * s)
    ell(hx0 - 24 * s, hy0 + 7 * s, 7.5 * s, 9.5 * s, mix(SKIN, (0, 0, 0), 0.08), a, skin_edge, 1.2 * s)

    # hair: cap over the skull, side sweep, fringe over the brow
    D.pieslice([q(hx0 - 37 * s), q(hy0 - 42 * s), q(hx0 + 36 * s), q(hy0 + 30 * s)],
               176, 364, fill=C(hair, a))
    poly([(hx0 - 36 * s, hy0 - 4 * s), (hx0 - 40 * s, hy0 + 22 * s),
          (hx0 - 26 * s, hy0 + 20 * s), (hx0 - 22 * s, hy0 - 8 * s)], hair, a)
    poly([(hx0 + 2 * s, hy0 - 30 * s), (hx0 + 33 * s, hy0 - 20 * s),
          (hx0 + 30 * s, hy0 - 8 * s), (hx0 + 6 * s, hy0 - 12 * s)], hair, a, hair_edge, 1.2 * s)
    ell(hx0 + 2 * s, hy0 - 34 * s, 10 * s, 7 * s, hair, a)

    # face
    ell(hx0 + 17 * s, hy0 + 2 * s, 4.0 * s, 4.8 * s, INK, a)
    ell(hx0 + 18.4 * s, hy0 + 0.2 * s, 1.5 * s, 1.6 * s, (255, 255, 255), 0.9 * a)
    ln(hx0 + 10 * s, hy0 - 8 * s, hx0 + 24 * s, hy0 - 9 * s, hair_edge, 0.85 * a, 2.4 * s)
    ln(hx0 + 4 * s, hy0 + 20 * s, hx0 + 16 * s, hy0 + 21 * s, (150, 74, 66), 0.85 * a, 2.0 * s)
    ell(hx0 + 30 * s, hy0 + 12 * s, 3.0 * s, 3.0 * s, (232, 146, 134), 0.5 * a)

    # badge
    bx, by = sh[0] + 4 * s, sh[1] + 24 * s
    box(bx, by, 30 * s, 19 * s, 3 * s, (250, 252, 254), a, (204, 214, 226), 1)
    if s >= 1.3:
        txt(bx + 15 * s, by + 9.5 * s, badge, F("monob", 8), TEALD, a, anchor="mm")

    hand = arm(sh[0] + 9 * s, sh[1] + 6 * s, aR[0], aR[1], mix(shirt, (255, 255, 255), 0.06), edge)
    return hand

def jar(cx, cy, s=1.0, fill_level=0.0, seal=False, a=1.0, label=False):
    w, h = 34 * s, 52 * s
    box(cx - w / 2, cy - h / 2, w, h, 7 * s, (238, 246, 248), a, (150, 170, 180), 2 * s / 2)
    if fill_level > 0:
        fh = (h - 12 * s) * clamp(fill_level)
        box(cx - w / 2 + 4 * s, cy + h / 2 - 6 * s - fh, w - 8 * s, fh, 4 * s, SACK, a)
    box(cx - w / 2 - 3 * s, cy - h / 2 - 8 * s, w + 6 * s, 12 * s, 4 * s, (70, 96, 120), a)
    if seal:
        ell(cx, cy - h / 2 - 2 * s, 5 * s, None, (200, 70, 60), a)
        ln(cx, cy - h / 2 - 2 * s, cx - 12 * s, cy + 4 * s, (200, 70, 60), a * 0.8, 2 * s)
    if label:
        box(cx - 11 * s, cy + 4 * s, 22 * s, 14 * s, 2 * s, (250, 250, 250), a, (120, 130, 140), 1)

def spike(x1, y1, x2, y2, s=1.0, a=1.0):
    ln(x1, y1, x2, y2, (176, 186, 196), a, 5 * s)
    ell(x2, y2, 9 * s, 6 * s, (198, 208, 218), a, (150, 162, 176), 1.5)
    ell(x1, y1, 10 * s, fill=(60, 70, 84), a=a)

def spoon(cx, cy, s=1.0, ang=-40, a=1.0):
    L = 96 * s
    x2 = cx + math.cos(math.radians(ang)) * L
    y2 = cy + math.sin(math.radians(ang)) * L
    ln(cx, cy, x2, y2, (176, 186, 196), a, 5 * s)
    ell(x2, y2, 10 * s, 7 * s, (198, 208, 218), a, (150, 162, 176), 1.5)

def phone(cx, cy, s=1.0, screen=None, a=1.0, glow=False):
    box(cx - 26 * s, cy - 48 * s, 52 * s, 96 * s, 8 * s, (28, 34, 44), a)
    box(cx - 21 * s, cy - 42 * s, 42 * s, 84 * s, 4 * s, screen or (236, 244, 246), a)

# ---------------------------------------------------------------- ui bits
def caption(label, line, a=1.0):
    box(0, H - 150, W, 150, 0, (9, 14, 22), 0.86 * a)
    tracked(140, H - 118, label, F("mono", 16), (128, 248, 228), a)
    txt(140, H - 84, line, F("semi", 30), (246, 249, 253), a)
    ln(140, H - 120, W - 140, H - 120, (255, 255, 255), 0.12 * a, 1)

def tag(x, y, s_, color=TEAL, a=1.0):
    tw = D.textlength("\u2009".join(s_), font=F("mono", 14)) / S
    box(x, y, tw + 26, 26, 13, color, 0.14 * a, color, 1.1)
    tracked(x + 13, y + 6, s_, F("mono", 14), color, a)

def card(x, y, w, h, lbl, a=1.0, edge=(46, 60, 80), fill=(13, 20, 32)):
    box(x, y, w, h, 12, fill, 0.94 * a, edge, 1.3)
    tracked(x + 24, y + 20, lbl, F("mono", 13), (94, 234, 212), 0.9 * a)

# ---------------------------------------------------------------- scenes
def scene_yard(open_door=0.0):
    sky(0, 800)
    cloud(300 + 8 * math.sin(open_door), 170, 1.7)
    cloud(1450, 130, 1.2)
    for x, w, c in [(-60, 340, (150, 118, 96)), (280, 300, (126, 138, 126)),
                    (1560, 420, (152, 120, 102))]:
        box(x, 470, w, 330, 6, c)
        for i in range(5):
            ln(x + 34 + i * (w - 68) / 4, 486, x + 34 + i * (w - 68) / 4, 786, mix(c, (0, 0, 0), 0.14), 0.8, 3)
    rect(0, 800, W, 280, ROAD)
    rect(0, 800, W, 10, ROAD_D)
    for i in range(8):
        box(90 + i * 230, 930, 120, 9, 3, (176, 184, 192), 0.7)
    # hero container
    cx, cy, cw, ch = 880, 420, 640, 380
    box(cx, cy, cw, ch, 8, (54, 100, 146))
    for i in range(9):
        ln(cx + 30 + i * (cw - 60) / 8, cy + 14, cx + 30 + i * (cw - 60) / 8, cy + ch - 14, (42, 82, 122), 0.9, 4)
    box(cx + 150, cy + 60, cw - 230, ch - 130, 4, (24, 30, 38))
    box(cx + 34, cy + 26, 108, 46, 5, (250, 252, 254), 0.95)
    txt(cx + 88, cy + 49, "SGS", F("monob", 20), (18, 120, 106), 0.95, anchor="mm")
    dx = cx - 30 - 130 * open_door
    poly([(dx, cy + 20), (dx + 66, cy + 40), (dx + 66, cy + ch - 10), (dx, cy + ch - 26)],
         (46, 88, 128), 1.0, (32, 66, 100), 2)

def s1(t, p):
    a = ease(t / 0.5)
    scene_yard(0.0)
    walk = clamp((t - 0.3) / 4.4)
    x = lerp(120, 620, ease(walk))
    moving = walk < 1.0
    ph = x / 36.0
    person(x, 900, 1.7, ph=ph if moving else 0.0, aR=(96, 4), aL=(84, 8), a=a)
    if moving:
        for i in range(2):
            k = (t * 1.7 + i * 0.5) % 1.0
            ell(x - 55 - k * 34, 898 - k * 6, 10 + k * 16, fill=(186, 194, 202), a=0.4 * (1 - k) * a)
    caption("STAGE 01  \u00b7  ZONE L", "A sampler from SGS arrives at the container.", ease((t - 3.6) / 0.7))
    tracked(140, 60, "INVICTUS-CORE  \u00b7  WALKTHROUGH", F("mono", 14), INK, 0.5 * a)
    tracked(W - 140, 60, "PROPOSAL  V8.1", F("mono", 14), INK, 0.5 * a, anchor="ra")

def s2(t, p):
    a = ease(t / 0.5)
    scene_yard(0.0)
    hand = person(380, 900, 1.7, ph=0.0, aR=(-30, -16), aL=(96, 8), a=a)
    phone(hand[0] + 30, hand[1] - 16, 1.5, screen=(236, 244, 246), a=a)
    aa = ease((t - 0.4) / 0.8)
    x, y, w, h = 860, 170, 820, 500
    box(x, y, w, h, 16, (250, 252, 254), 0.97 * aa, (204, 214, 226), 2)
    tracked(x + 38, y + 34, "RECORDED BEFORE THE DRAW", F("mono", 15), TEALD, aa)
    rows = [("Plan", "sample plan v3"), ("Sampler", "named on the allow-list"),
            ("Device", "an enrolled key"), ("Clock", "inside the server window")]
    for i, (k_, v_) in enumerate(rows):
        rb = ease((t - 0.8 - i * 0.26) / 0.5)
        if rb <= 0:
            continue
        ry = y + 104 + i * 92
        txt(x + 38, ry, k_, F("reg", 23), INK2, rb)
        txt(x + 250, ry, v_, F("semi", 23), INK, rb)
        ln(x + 38, ry + 48, x + w - 38, ry + 48, (220, 228, 238), rb, 1.4)
        tick(x + w - 62, ry + 18, 22, TEAL, 0.9 * rb, 2.6)
    caption("STAGE 01  \u00b7  ZONE L", "The plan is on record before the hand moves.", ease((t - 2.6) / 0.7))

def s3(t, p):
    a = ease(t / 0.5)
    rect(0, 0, W, 700, (206, 218, 228))
    for i in range(10):
        ln(0, 60 + i * 70, W, 60 + i * 70, (196, 208, 220), 0.8, 2)
    rect(0, 700, W, 380, (154, 164, 174))
    rect(0, 700, W, 8, (134, 144, 154))
    # container mouth with sacks inside
    box(700, 300, 900, 400, 8, (54, 100, 146))
    box(760, 360, 790, 340, 6, (58, 52, 46))
    for i in range(4):
        ln(780 + i * 190, 380, 780 + i * 190, 680, (74, 66, 58), 0.6, 3)
    for sx, sy, sw in [(820, 520, 200), (1030, 530, 190), (1230, 520, 180)]:
        box(sx, sy, sw, 150, 22, SACK, 1.0, (176, 156, 118), 2)
        ln(sx + 28, sy + 34, sx + sw - 28, sy + 34, (188, 168, 132), 0.8, 3)
        ell(sx + sw / 2, sy - 4, 18, 9, (176, 156, 118), 1.0)
    # jar on the table
    box(340, 660, 34, 220, 4, (168, 180, 192), 1.0)
    box(470, 660, 34, 220, 4, (168, 180, 192), 1.0)
    box(316, 630, 216, 32, 6, (206, 214, 222), 1.0, (176, 186, 198), 2)
    jar(424, 586, 1.7, fill_level=clamp((t - 6.6) / 2.2) * 0.72, a=a, label=True)
    dip = smooth(clamp((t - 1.2) / 3.4))
    ret = smooth(clamp((t - 6.2) / 2.4))
    d2 = dip * (1 - ret)
    hand = person(760, 900, 1.9, ph=0.0, crouch=0.20 * d2, lean=8 * d2,
                  aR=(lerp(-40, -6, d2), 18), aL=(96, 10), a=a)
    if t > 1.5:
        tipx = lerp(hand[0] + 80, 980, d2)
        tipy = lerp(hand[1] - 30, 618, d2)
        spike(hand[0], hand[1], tipx, tipy, 2.2, a=a)
    caption("STAGE 01  \u00b7  ZONE L", "The sampler draws from the sack, then fills the jar.", ease((t - 2.2) / 0.7))

def s4(t, p):
    a = ease(t / 0.5)
    rect(0, 0, W, H, (236, 242, 247))
    rect(0, 780, W, 300, BENCH)
    rect(0, 780, W, 10, BENCH_D)
    box(1180, 590, 300, 190, 10, (208, 218, 228), 1.0, (180, 192, 204), 2)
    txt(1216, 632, "SGS SEAL", F("mono", 22), (112, 124, 138), a)
    box(1216, 674, 90, 60, 6, (240, 96, 76), 1.0, (200, 78, 60), 2)
    box(1520, 640, 220, 140, 10, (214, 224, 232), 1.0, (184, 196, 208), 2)
    txt(1560, 684, "LABEL", F("mono", 20), (112, 124, 138), a)
    ap = smooth(clamp((t - 1.2) / 1.8))
    hand = person(470, 900, 1.8, aR=(lerp(70, 26, ap), 8), aL=(100, 6), a=a)
    jar(880, 700, 2.3, fill_level=0.72, seal=t > 3.2, a=a, label=True)
    aa = ease((t - 3.8) / 0.6)
    if aa > 0:
        phone(1090, 690, 1.7, screen=(32, 40, 52), a=aa)
        ln(1090, 640, 930, 690, (250, 92, 80), 0.85 * aa, 3)
        ln(1062, 610, 1118, 780, (120, 246, 226), 0.7 * aa, 2)
    ab = ease((t - 4.6) / 0.9)
    if ab > 0:
        card(1000, 120, 780, 240, "SEAL ID", ab, (18, 150, 134))
        txt(1026, 160, "SL-9F3C-A71D", F("monob", 38), (246, 249, 253), ab)
        txt(1026, 232, "A numbered SGS seal. The id must match the certificate.", F("reg", 20), (150, 166, 187), ab)
        txt(1026, 268, "A broken seal is a broken chain.", F("reg", 20), (150, 166, 187), ab)
    caption("STAGE 01  \u00b7  ZONE L", "The sampler seals the jar and scans the seal id.", ease((t - 1.2) / 0.7))

def s5(t, p):
    a = ease(t / 0.5)
    sky(0, 820)
    cloud(260, 150, 1.4)
    rect(0, 820, W, 260, ROAD)
    rect(0, 820, W, 10, ROAD_D)
    box(1220, 300, 560, 520, 10, (228, 235, 241), 1.0, (198, 208, 220), 2)
    box(1270, 350, 460, 130, 8, (240, 246, 249), 1.0, (204, 214, 226), 2)
    tracked(1292, 376, "INTAKE GATE", F("mono", 16), TEALD, a)
    txt(1292, 412, "server room", F("reg", 26), INK2, a)
    box(1300, 540, 400, 230, 8, (44, 56, 70), 1.0)
    txt(1330, 590, "HASH", F("mono", 18), (120, 246, 226), a)
    person(330, 900, 1.0, ph=t * 6.5, aR=(96, 6), aL=(84, 8), a=a)
    hand = person(510, 900, 1.0, ph=t * 6.5 + 0.5, aR=(-20, 34), aL=(92, 8), a=a)
    jar(hand[0] - 4, hand[1] + 26, 1.3, fill_level=0.72, seal=True, a=a)
    aa = ease((t - 1.6) / 0.8)
    if aa > 0:
        card(180, 170, 800, 340, "ORIGIN HASH", aa, (18, 150, 134))
        txt(206, 218, "sha-256  \u00b7  9f3c \u2026 a71d", F("mono", 28), (246, 249, 253), aa)
        txt(206, 302, "Minted at the gate, not on the app.", F("reg", 22), (150, 166, 187), aa)
        txt(206, 342, "Five attestations in one fixed form.", F("reg", 22), (150, 166, 187), aa)
        for i, n in enumerate(["SAMPLER", "DEVICE", "CLOCK", "PLAN", "SEAL"]):
            ab = ease((t - 2.2 - i * 0.14) / 0.5)
            if ab > 0:
                tag(206 + i * 152, 420, n, TEALD, ab)
    caption("STAGE 03  \u00b7  ZONE R", "The gate mints the origin hash from five attestations.", ease((t - 1.0) / 0.7))

def s6(t, p):
    a = ease(t / 0.5)
    sky(0, 820)
    rect(0, 820, W, 260, ROAD)
    rect(0, 820, W, 10, ROAD_D)
    for i in range(4):
        box(120 + i * 420, 560, 320, 260, 8, mix((150, 170, 186), (255, 255, 255), 0.4), 1.0, (154, 166, 180), 2)
    move = smooth(clamp((t - 1.0) / 2.2))
    hand = person(720, 900, 1.5, aR=(lerp(-10, 20, move), 8), aL=(94, 8), a=a)
    jar(lerp(hand[0] + 26, 900, move), lerp(hand[1] + 34, 706, move), 1.5,
        fill_level=0.72, seal=True, a=a)
    person(1040, 900, 1.5, aR=(lerp(-100, -22, move), 10), aL=(90, 8), a=a)
    aa = ease((t - 2.6) / 0.7)
    if aa > 0:
        for i in range(4):
            lx = 700 + i * 108
            ab = ease((t - 2.7 - i * 0.16) / 0.5)
            if ab <= 0:
                continue
            box(lx, 330, 92, 66, 10, (250, 252, 254), 0.96 * ab, (18, 150, 134), 2)
            txt(lx + 18, 348, "h%d" % i, F("mono", 24), TEALD, ab)
        txt(700, 270, "Each link carries the last hash.", F("reg", 23), INK2, ease((t - 3.2) / 0.5))
    caption("STAGE 04  \u00b7  ZONE L", "Every handoff is chained. The seal id travels with the jar.", ease((t - 1.0) / 0.7))

def s7(t, p):
    a = ease(t / 0.5)
    rect(0, 0, W, H, (240, 245, 249))
    rect(0, 760, W, 320, BENCH)
    rect(0, 760, W, 10, BENCH_D)
    box(1180, 470, 380, 290, 12, (214, 224, 234), 1.0, (184, 196, 208), 2)
    txt(1220, 512, "SGS LAB  \u00b7  ANALYSER", F("mono", 18), (118, 130, 144), a)
    ell(1330, 620, 56, None, (198, 210, 222), a, (158, 172, 186), 4)
    ell(1330, 620, 26, None, (176, 190, 204), a)
    hand = person(500, 900, 1.4, aR=(-10, 22), aL=(98, 8), a=a, shirt=(48, 82, 118),
                  vest=(226, 234, 241), badge="SGS LAB")
    jar(700, 742, 1.6, fill_level=0.72, seal=True, a=a)
    aa = ease((t - 1.2) / 0.7)
    if aa > 0:
        ln(710, 720, 1190, 600, (250, 92, 80), 0.8 * aa, 3)
        card(940, 120, 800, 270, "SEAL MATCH", aa, (18, 150, 134))
        txt(966, 162, "Certificate seal  SL-9F3C-A71D", F("mono", 19), (246, 249, 253), aa)
        txt(966, 200, "Bundle seal       SL-9F3C-A71D", F("mono", 19), (246, 249, 253), aa)
        tick(1680, 262, 30, (94, 234, 212), ease((t - 2.0) / 0.5))
        txt(966, 282, "The two match. The analyst accepts the lot.", F("reg", 20), (150, 166, 187), ease((t - 2.2) / 0.6))
    caption("STAGE 04  \u00b7  ZONE L", "The lab scans the seal. The seal id must match the certificate.", ease((t - 1.0) / 0.7))

def s8(t, p):
    a = ease(t / 0.5)
    rect(0, 0, W, 660, (206, 218, 228))
    rect(0, 660, W, 420, (154, 164, 174))
    rect(0, 660, W, 10, (134, 144, 154))
    jar(560, 770, 1.9, fill_level=0.72, seal=True, a=a)
    for i, (sx, sw) in enumerate([(860, 170), (1080, 170), (1300, 170)]):
        box(sx, 690, sw, 160, 18, mix(SACK, (255, 255, 255), 0.3), 0.85 * a, (188, 170, 138), 2)
        txt(sx + 30, 748, "LOT", F("mono", 20), (152, 134, 106), 0.9 * a)
    aa = ease((t - 1.0) / 0.8)
    if aa > 0:
        card(180, 150, 800, 260, "WHAT THIS DOES NOT SHOW", aa, (176, 68, 52))
        txt(206, 196, "That the sample stood for the whole lot.", F("semi", 27), (246, 249, 253), aa)
        txt(206, 254, "The plan, the draw and the chain limit the risk.", F("reg", 21), (150, 166, 187), aa)
        txt(206, 300, "The limit is printed on the bundle.", F("reg", 21), (150, 166, 187), aa)
        txt(206, 348, "SGS marks are shown as an example.", F("reg", 19), (120, 136, 158), aa * 0.9)
    caption("THE LIMIT", "One sample. Many sacks. Say so on the bundle.", ease((t - 1.6) / 0.7))
    tracked(W - 140, 60, "PROPOSAL  \u00b7  RULE PACK UNSIGNED", F("mono", 13), INK, 0.7 * ease((t - 2.0) / 0.7), anchor="ra")

SCENES = [
    (0.0, 7.0, s1),
    (7.0, 8.0, s2),
    (15.0, 13.0, s3),
    (28.0, 11.0, s4),
    (39.0, 8.0, s5),
    (47.0, 8.0, s6),
    (55.0, 10.0, s7),
    (65.0, 9.0, s8),
]
TOTAL = 74.0

def render(t):
    global D, ALPHA, BACK
    img = Image.new("RGB", (PW, PH), (245, 248, 251))
    D = ImageDraw.Draw(img)
    BACK = (245, 248, 251)
    for start, dur, fn in SCENES:
        if t < start - 0.5 or t > start + dur + 0.5:
            continue
        a = min(ease((t - start) / 0.4), ease((start + dur - t) / 0.35))
        if a <= 0.003:
            continue
        ALPHA = a
        fn(t - start, clamp((t - start) / dur))
    ALPHA = 1.0
    return img

def main():
    args = sys.argv[1:]
    if args and args[0] == "preview":
        os.makedirs(PREV, exist_ok=True)
        shots = []
        for s in args[1:]:
            t = float(s)
            im = render(t)
            im.save(os.path.join(PREV, "t%05.1f.png" % t))
            shots.append(im.resize((640, 360), Image.LANCZOS))
        cols, rows = 2, (len(shots) + 1) // 2
        sheet = Image.new("RGB", (cols * 640, rows * 360), (255, 255, 255))
        for i, sh in enumerate(shots):
            sheet.paste(sh, ((i % cols) * 640, (i // cols) * 360))
        sheet.save(os.path.join(PREV, "sheet.png"))
        print("sheet ok", len(shots))
        return
    os.makedirs(FRAMES, exist_ok=True)
    n = int(TOTAL * FPS)
    for i in range(n):
        render(i / FPS).save(os.path.join(FRAMES, "f%04d.png" % i))
        if i % 150 == 0:
            print("frame", i, "of", n, flush=True)
    print("done", n)

if __name__ == "__main__":
    main()
