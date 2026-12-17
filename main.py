"""Sofa Fluff Denial: a golden retriever, sitting proudly in the wreckage.

One original 1024x1024 editorial-cartoon picture drawn entirely in code
with the Python standard library: a golden retriever sits chest-out and
chin-up amid exploded sofa-cushion fluff, whistling, halo tilted, eyes
glancing sideways -- pretending it never touched the sofa cushion, while
fluff clings to its ear and nose.  Every shape is an ellipse, polygon,
thick line or Bezier stroke on an RGB canvas; the PNG is written by a
hand-rolled encoder (zlib + struct).  No photo, no Pillow.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
P = bytearray(W * H * 3)

# palette
WALL_T = (250, 231, 199)
WALL_B = (243, 205, 163)
FLOOR = (176, 118, 72)
FLOOR_D = (146, 94, 55)
RUG = (38, 110, 116)
RUG_IN = (196, 96, 70)
RUG_CR = (246, 220, 178)
SOFA = (43, 126, 134)
SOFA_D = (27, 92, 102)
SOFA_L = (74, 158, 160)
SOFA_XD = (19, 66, 76)
MUSTARD = (233, 176, 66)
RUST = (204, 96, 64)
FUR = (233, 171, 84)
FUR_D = (188, 113, 47)
FUR_XD = (150, 84, 36)
CREAM = (255, 239, 207)
OUT = (96, 56, 33)
NOSE = (52, 36, 34)
FLUFF = (255, 253, 245)
FLUFF_S = (216, 226, 222)
FLUFF_O = (188, 204, 200)
RED = (205, 62, 58)
GOLD = (246, 199, 72)
WHITE = (255, 255, 255)
INK = (43, 36, 34)


def hline(y, x1, x2, k):
    if 0 <= y < H:
        x1 = max(0, x1)
        x2 = min(W - 1, x2)
        if x2 >= x1:
            i = (y * W + x1) * 3
            P[i:i + (x2 - x1 + 1) * 3] = bytes(k) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, k):
    for y in range(max(0, y1), min(H - 1, y2) + 1):
        hline(y, x1, x2, k)


def ell(cx, cy, rx, ry, k):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            hline(y, cx - dx, cx + dx, k)


def circ(cx, cy, r, k):
    ell(cx, cy, r, r, k)


def rrect(x1, y1, x2, y2, r, k):
    rect(x1 + r, y1, x2 - r, y2, k)
    rect(x1, y1 + r, x2, y2 - r, k)
    for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r),
                   (x1 + r, y2 - r), (x2 - r, y2 - r)):
        circ(cx, cy, r, k)


def rell(cx, cy, rx, ry, deg, k):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    q = max(rx, ry) + 2
    for y in range(cy - q, cy + q + 1):
        for x in range(cx - q, cx + q + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1 and 0 <= x < W and 0 <= y < H:
                i = (y * W + x) * 3
                P[i:i + 3] = bytes(k)


def poly(pts, k):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(y, int(xs[i]), int(xs[i + 1]), k)


def line(x1, y1, x2, y2, w, k):
    n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(n + 1):
        circ(round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n),
             max(1, w // 2), k)


def bez(a, b, d, w, k):
    prev = None
    for i in range(61):
        t = i / 60
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * d[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * d[1]
        z = (round(x), round(y))
        if prev:
            line(prev[0], prev[1], z[0], z[1], w, k)
        prev = z


def arc(cx, cy, rx, ry, a1, a2, w, k):
    prev = None
    for i in range(61):
        a = math.radians(a1 + (a2 - a1) * i / 60)
        z = (round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)))
        if prev:
            line(prev[0], prev[1], z[0], z[1], w, k)
        prev = z


def oell(cx, cy, rx, ry, k, o=OUT, ow=7):
    ell(cx, cy, rx + ow, ry + ow, o)
    ell(cx, cy, rx, ry, k)


def fluff(cx, cy, s=1.0, seed=0):
    """A puffy cluster of cushion stuffing."""
    rng = random.Random(seed)
    blobs = [(0, 0, 46), (-42, 12, 34), (42, 12, 36), (-20, -24, 32),
             (24, -22, 30), (0, 22, 38), (-58, 26, 24), (60, 28, 25)]
    ell(cx, cy + int(34 * s), int(88 * s), int(20 * s), FLUFF_S)
    for dx, dy, r in blobs:
        circ(cx + int(dx * s), cy + int(dy * s), int(r * s) + 4, FLUFF_O)
    for dx, dy, r in blobs:
        circ(cx + int(dx * s), cy + int(dy * s) - 3, int(r * s), FLUFF)
    for _ in range(4):
        x = cx + rng.randint(-52, 52)
        y = cy + rng.randint(-22, 26)
        arc(x, y, int(16 * s), int(9 * s), 200, 340, 4, FLUFF_S)


def note(x, y, s=1.0):
    """A whistled musical note."""
    rell(x, y, int(17 * s), int(12 * s), -20, SOFA_XD)
    line(x + int(15 * s), y - int(4 * s), x + int(15 * s),
         y - int(58 * s), 6, SOFA_XD)
    bez((x + int(15 * s), y - int(58 * s)), (x + int(44 * s), y - int(50 * s)),
        (x + int(34 * s), y - int(24 * s)), 7, SOFA_XD)


# ---------- room ----------
for y in range(H):
    if y < 748:
        t = y / 748
        k = tuple(round(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                  for i in range(3))
    else:
        k = FLOOR
    P[y * W * 3:(y + 1) * W * 3] = bytes(k) * W
for gy in range(60, 720, 92):                      # subtle wallpaper dots
    for gx in range(46 + (gy // 92 % 2) * 46, W, 92):
        circ(gx, gy, 5, (248, 220, 182))
rect(0, 724, W - 1, 750, (255, 244, 222))         # baseboard
for y in (792, 848, 910, 972):                    # floor planks
    rect(0, y, W - 1, y + 5, FLOOR_D)
for x, y in ((180, 750), (560, 750), (880, 750), (330, 798), (720, 798),
             (120, 854), (500, 854), (900, 854), (260, 916), (640, 916)):
    rect(x, y, x + 5, y + 52, FLOOR_D)

# crooked picture frames (the explosion knocked them askew)
poly([(84, 96), (296, 72), (312, 244), (100, 268)], OUT)
poly([(104, 112), (280, 92), (294, 228), (118, 248)], (255, 246, 226))
circ(168, 150, 30, GOLD)
poly([(118, 248), (294, 228), (288, 196), (220, 214), (160, 200),
      (122, 220)], (150, 196, 128))
poly([(118, 248), (220, 240), (170, 222), (124, 232)], (118, 176, 108))
poly([(726, 78), (934, 100), (918, 252), (712, 230)], OUT)
poly([(744, 96), (916, 114), (904, 234), (730, 214)], (255, 246, 226))
ell(820, 186, 34, 27, FUR_D)                      # paw print portrait
for dx, dy in ((-44, -34), (-15, -46), (15, -46), (44, -34)):
    ell(820 + dx, 186 + dy, 13, 17, FUR_D)

# rug
ell(512, 918, 478, 112, OUT)
ell(512, 914, 472, 108, RUG)
ell(512, 914, 408, 84, RUG_IN)
ell(512, 914, 336, 62, RUG_CR)
for i in range(18):
    a = i / 18 * 2 * math.pi
    circ(round(512 + 440 * math.cos(a)), round(914 + 96 * math.sin(a)),
         8, GOLD)

# ---------- sofa ----------
ell(512, 806, 452, 52, (140, 88, 50))             # shadow
rrect(96, 306, 928, 716, 64, SOFA_XD)             # back, outlined
rrect(108, 318, 916, 704, 56, SOFA)
rrect(138, 348, 492, 632, 44, SOFA_D)             # left back cushion
rrect(150, 360, 480, 620, 38, SOFA_L)
rrect(532, 348, 886, 632, 44, SOFA_D)             # right back cushion
rrect(544, 360, 874, 620, 38, SOFA_L)
for x in (315, 709):                              # cushion buttons
    for y in (440, 540):
        circ(x, y, 9, SOFA_D)
# small tear, left cushion: fluff poking out
poly([(196, 470), (246, 452), (262, 500), (226, 534), (188, 516)], SOFA_XD)
fluff(228, 492, 0.62, seed=11)
# the exploded cushion, right: jagged hole, flaps, stuffing bursting out
hole = [(792, 392), (828, 430), (876, 424), (862, 476), (896, 512),
        (844, 538), (850, 588), (798, 562), (762, 600), (744, 544),
        (700, 528), (736, 486), (706, 440), (756, 438)]
poly(hole, SOFA_XD)
poly([(792, 392), (828, 430), (796, 452)], SOFA_D)       # fabric flaps
poly([(896, 512), (844, 538), (862, 496)], SOFA_D)
poly([(762, 600), (798, 562), (806, 606)], SOFA_D)
fluff(812, 516, 1.02, seed=23)
fluff(742, 430, 0.62, seed=24)
fluff(872, 580, 0.6, seed=25)
for x1, y1, x2, y2 in ((700, 392, 662, 356), (806, 352, 800, 306),
                       (908, 420, 950, 392), (924, 540, 968, 552),
                       (726, 606, 694, 640)):            # burst lines
    line(x1, y1, x2, y2, 9, RUST)
# seat + arms
rrect(120, 618, 904, 792, 40, SOFA_XD)
rrect(132, 630, 892, 780, 34, SOFA)
line(512, 640, 512, 772, 8, SOFA_D)
for x1, x2 in ((58, 216), (808, 966)):
    rrect(x1, 512, x2, 812, 52, SOFA_XD)
    rrect(x1 + 10, 522, x2 - 10, 802, 44, SOFA)
    ell((x1 + x2) // 2, 528, (x2 - x1) // 2 - 6, 42, SOFA_L)
    ell((x1 + x2) // 2, 520, (x2 - x1) // 2 - 22, 30, (96, 176, 176))
for x in (150, 874):                              # stubby legs
    rect(x, 792, x + 34, 836, OUT)
# throw pillows, one gutted
poly([(186, 588), (306, 566), (330, 686), (210, 712)], OUT)
poly([(196, 598), (298, 578), (320, 678), (218, 700)], MUSTARD)
poly([(282, 584), (326, 610), (312, 664), (272, 636)], (176, 124, 34))
fluff(306, 626, 0.5, seed=31)
poly([(716, 592), (828, 614), (806, 726), (696, 702)], OUT)
poly([(726, 604), (816, 622), (798, 714), (708, 692)], RUST)
circ(762, 658, 10, (170, 74, 48))
fluff(150, 700, 0.7, seed=32)
fluff(884, 712, 0.62, seed=33)

# ---------- the dog: proud, innocent, covered in evidence ----------
bez((648, 856), (818, 876), (852, 772), 54, OUT)          # tail
bez((648, 856), (818, 876), (852, 772), 40, FUR)
circ(852, 766, 30, OUT)
circ(852, 766, 23, CREAM)
oell(340, 856, 96, 74, FUR)                               # haunches
oell(684, 856, 96, 74, FUR)
oell(512, 752, 196, 198, FUR)                             # body, chest out
ell(512, 772, 118, 148, CREAM)                            # cream chest
for i in range(7):                                        # chest fluff edge
    a = math.radians(140 - i * 16)
    circ(round(512 + 118 * math.cos(a)), round(772 + 148 * math.sin(a)),
         26, CREAM)
for x in (424, 600):                                      # front legs, ramrod
    rrect(x - 44, 742, x + 44, 924, 40, OUT)
    rrect(x - 36, 750, x + 36, 916, 34, FUR)
    rect(x - 36, 742, x + 36, 806, FUR)                   # merge into chest
    line(x - 40, 786, x - 40, 900, 7, OUT)
    line(x + 40, 786, x + 40, 900, 7, OUT)
    oell(x, 928, 58, 34, FUR)                             # front paws
    for dx in (-20, 0, 20):
        line(x + dx, 908, x + dx, 940, 6, FUR_XD)
for x in (302, 722):                                      # hind paws splayed
    oell(x, 934, 72, 36, FUR)
    for dx in (-26, 0, 26):
        line(x + dx, 914, x + dx, 948, 6, FUR_XD)
bez((392, 640), (512, 716), (632, 640), 40, RED)          # collar
circ(512, 700, 30, OUT)
circ(512, 700, 24, GOLD)                                  # tag
ell(512, 704, 11, 9, OUT)
for dx, dy in ((-13, -10), (-4, -15), (5, -15), (13, -10)):
    ell(512 + dx, 704 + dy, 4, 6, OUT)

rell(348, 478, 62, 148, 16, OUT)                          # ears
rell(676, 478, 62, 148, -16, OUT)
rell(348, 478, 52, 136, 16, FUR_D)
rell(676, 478, 52, 136, -16, FUR_D)
rell(356, 500, 28, 92, 16, FUR_XD)
rell(668, 500, 28, 92, -16, FUR_XD)
oell(512, 452, 178, 162, FUR)                             # head, chin up
circ(392, 528, 62, FUR)
circ(632, 528, 62, FUR)
for dx, dy, r in ((-52, -148, 34), (0, -162, 40), (52, -148, 34)):
    circ(512 + dx, 452 + dy, r, FUR)                      # forehead tuft
ell(512, 548, 104, 76, CREAM)                             # muzzle
ell(512, 512, 46, 34, NOSE)                               # nose
ell(496, 500, 14, 9, (140, 118, 112))
line(512, 544, 512, 572, 7, OUT)
arc(478, 566, 34, 24, 20, 150, 7, OUT)                    # smug little smile
circ(566, 578, 17, OUT)                                   # whistling lips
circ(566, 578, 11, (150, 70, 66))
note(648, 560, 0.9)                                       # innocent whistle
note(706, 492, 0.65)
for cx in (436, 588):                                     # side-eye glance
    oell(cx, 452, 40, 46, WHITE, o=OUT, ow=6)
    circ(cx - 17, 438, 19, INK)                           # pupils look away
    circ(cx - 23, 431, 6, WHITE)
    arc(cx, 392, 44, 26, 195, 330, 10, FUR_XD)            # raised brows
ell(404, 548, 30, 19, (246, 172, 150))                    # blush
ell(620, 548, 30, 19, (246, 172, 150))
for i in range(49):                                       # tilted halo
    a = i / 48 * 2 * math.pi
    x = 512 + 104 * math.cos(a) * math.cos(-0.16) \
        - 30 * math.sin(a) * math.sin(-0.16)
    y = 238 + 104 * math.cos(a) * math.sin(-0.16) \
        + 30 * math.sin(a) * math.cos(-0.16)
    circ(round(x), round(y), 9, GOLD)

# ---------- evidence: fluff absolutely everywhere ----------
fluff(196, 886, 1.15, seed=41)
fluff(830, 892, 1.2, seed=42)
fluff(512, 966, 0.95, seed=43)
fluff(330, 962, 0.7, seed=44)
fluff(700, 962, 0.72, seed=45)
fluff(120, 792, 0.66, seed=46)
fluff(916, 800, 0.7, seed=47)
fluff(452, 884, 0.5, seed=48)                             # burying one paw
fluff(352, 388, 0.42, seed=49)                            # stuck to the ear
fluff(556, 492, 0.3, seed=50)                             # stuck to the nose
poly([(150, 918), (196, 902), (214, 930), (244, 922), (238, 956),
      (196, 946), (172, 966), (158, 940)], SOFA_D)        # fabric scrap
poly([(796, 936), (838, 920), (852, 948), (884, 940), (876, 972),
      (834, 960), (812, 980), (800, 956)], SOFA)
for x, y, s in ((238, 852, 0.8), (786, 850, 0.8)):        # paw-print trail
    ell(x, y, int(20 * s), int(16 * s), FLUFF_S)
    for dx, dy in ((-26, -20), (-9, -28), (9, -28), (26, -20)):
        ell(x + int(dx * s), y + int(dy * s), int(8 * s), int(11 * s),
            FLUFF_S)
for x, y in ((300, 300), (724, 300), (176, 620), (864, 640)):
    poly([(x, y - 26), (x + 7, y - 7), (x + 26, y), (x + 7, y + 7),
          (x, y + 26), (x - 7, y + 7), (x - 26, y), (x - 7, y - 7)],
         GOLD)                                            # proud sparkles
rng = random.Random(7)
for _ in range(90):                                       # airborne bits
    x = rng.randint(36, 988)
    y = rng.randint(40, 980)
    if (x - 512) ** 2 / 210 ** 2 + (y - 560) ** 2 / 360 ** 2 < 1:
        continue                                          # keep the dog clear
    s = rng.uniform(0.5, 1.3)
    rell(x, y, int(17 * s), int(9 * s), rng.randint(0, 179), FLUFF_O)
    rell(x, y - 2, int(15 * s), int(8 * s), rng.randint(0, 179), FLUFF)

# ---------- write PNG (stdlib only) ----------
out = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") \
    or "/output"
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "entry.png")
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += P[y * W * 3:(y + 1) * W * 3]


def chunk(name, data):
    body = name + data
    return struct.pack(">I", len(data)) + body + \
        struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


png = b"\x89PNG\r\n\x1a\n" + \
    chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + \
    chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + \
    chunk(b"IEND", b"")
with open(path, "wb") as f:
    f.write(png)
print("wrote", path, len(png), "bytes", f"{W}x{H}")
