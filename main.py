#!/usr/bin/env python3
"""Sleepy owl barista pouring a hilariously crooked latte-art heart.
Standard library only: RGB bytearray canvas, bbox shape helpers, tiny PNG encoder."""
import math
import os
import struct
import zlib

W = H = 1024
OUT = (59, 35, 24)  # dark cocoa outline colour

# ---------------------------------------------------------------- PNG writer
def write_png(path, buf, w=W, h=H):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    stride = w * 3
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter type 0 (None)
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)  # 8-bit truecolour
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def canvas(colour):
    return bytearray(bytes(colour) * (W * H))

def px(buf, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c

# ---------------------------------------------------------------- shapes
def ellipse(buf, cx, cy, rx, ry, c, rot=0.0):
    """Filled ellipse, optional rotation in degrees, scanned in its bbox."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    e = int(max(rx, ry)) if rot else 0
    x0, x1 = max(0, int(cx - rx - e)), min(W - 1, int(cx + rx + e) + 1)
    y0, y1 = max(0, int(cy - ry - e)), min(H - 1, int(cy + ry + e) + 1)
    irx, iry = 1.0 / (rx * rx), 1.0 / (ry * ry)
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            u, v = (dx * ca + dy * sa, -dx * sa + dy * ca) if rot else (dx, dy)
            if u * u * irx + v * v * iry <= 1.0:
                px(buf, x, y, c)

def rrect(buf, x0, y0, x1, y1, r, c):
    """Filled rounded rectangle."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    for y in range(max(0, int(y0)), min(H - 1, int(y1)) + 1):
        dy = max(y0 + r - y, 0, y - (y1 - r))
        for x in range(max(0, int(x0)), min(W - 1, int(x1)) + 1):
            dx = max(x0 + r - x, 0, x - (x1 - r))
            if dx * dx + dy * dy <= r * r:
                px(buf, x, y, c)

def poly(buf, pts, c, clip=None):
    """Filled polygon via even-odd scanline crossings (optional ellipse clip)."""
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)) + 1)
    for y in range(y0, y1 + 1):
        sy, xs = y + 0.5, []
        for i, (ax, ay) in enumerate(pts):
            bx, by = pts[(i + 1) % len(pts)]
            if (ay <= sy < by) or (by <= sy < ay):
                xs.append(ax + (sy - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i] + 0.5)), min(W - 1, int(xs[i + 1] + 0.5)) + 1):
                if clip:
                    ccx, ccy, crx, cry = clip
                    if ((x - ccx) / crx) ** 2 + ((y - ccy) / cry) ** 2 > 1.0:
                        continue
                px(buf, x, y, c)

def line(buf, x0, y0, x1, y1, w, c):
    """Thick line segment with round caps."""
    r, dx, dy = w / 2.0, x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1.0
    for y in range(max(0, int(min(y0, y1) - r)), min(H - 1, int(max(y0, y1) + r)) + 1):
        for x in range(max(0, int(min(x0, x1) - r)), min(W - 1, int(max(x0, x1) + r)) + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2))
            if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= r * r:
                px(buf, x, y, c)

def stroke(buf, pts, w, c):
    """Thick polyline with round joins."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        line(buf, x0, y0, x1, y1, w, c)

# palette
WALL, WOOD, WOOD_LT, WOOD_DK = (243, 201, 143), (160, 96, 58), (198, 129, 82), (121, 70, 44)
GLOW, GLOW_HOT, CREAM, FOAM = (252, 204, 118), (255, 245, 196), (255, 244, 220), (255, 250, 238)
COFFEE, COFFEE_LT = (104, 58, 33), (150, 92, 54)
OWL, OWL_LT, OWL_DK = (154, 100, 62), (191, 138, 92), (106, 63, 38)
BEAK, BEAK_DK = (240, 150, 52), (203, 112, 34)
APRON, APRON_DK, APRON_LT = (52, 120, 110), (36, 88, 82), (94, 160, 146)
PITCHER, PITCHER_LT, PITCHER_DK = (196, 214, 220), (228, 240, 242), (140, 166, 178)

def opoly(buf, pts, c, ow=6, clip=None):
    """Polygon with a bold dark outline."""
    stroke(buf, pts + pts[:1], ow * 2, OUT)
    poly(buf, pts, c, clip)

def draw_bg(buf):
    buf[:] = bytes(WALL) * (W * H)
    ellipse(buf, 262, 250, 300, 300, (249, 214, 154))  # warm halo
    # window with morning glow
    rrect(buf, 44, 40, 474, 430, 34, OUT)
    rrect(buf, 52, 48, 466, 422, 28, WOOD_DK)
    rrect(buf, 68, 64, 450, 406, 18, GLOW)
    ellipse(buf, 366, 150, 104, 104, (255, 226, 154))
    ellipse(buf, 366, 150, 70, 70, (255, 244, 190))
    ellipse(buf, 160, 150, 62, 22, (255, 245, 216))
    ellipse(buf, 204, 162, 46, 16, (255, 245, 216))
    stroke(buf, [(170, 214), (184, 206), (198, 214)], 5, (196, 128, 80))
    stroke(buf, [(214, 196), (226, 188), (238, 196)], 5, (196, 128, 80))
    rrect(buf, 256, 60, 274, 410, 5, WOOD_DK)
    rrect(buf, 64, 228, 454, 244, 5, WOOD_DK)
    rrect(buf, 34, 414, 484, 446, 12, OUT)
    rrect(buf, 40, 418, 478, 438, 8, WOOD_LT)
    # hanging lamps
    for x, by in ((620, 185), (790, 135), (950, 190)):
        line(buf, x, 0, x, by - 50, 6, OUT)
        ellipse(buf, x, by, 94, 94, (250, 216, 146))
        ellipse(buf, x, by, 66, 66, (255, 230, 164))
        ellipse(buf, x, by, 25, 27, OUT)
        ellipse(buf, x, by, 20, 22, GLOW_HOT)
        opoly(buf, [(x - 80, by - 12), (x - 46, by - 78), (x + 46, by - 78), (x + 80, by - 12),
                    (x + 58, by - 2), (x - 58, by - 2)], (200, 104, 66), 6)
        poly(buf, [(x - 50, by - 68), (x - 30, by - 68), (x - 46, by - 14), (x - 60, by - 18)], (230, 136, 88))
    # counter
    rrect(buf, 0, 842, W, 912, 0, WOOD_LT)
    rrect(buf, 0, 842, W, 850, 0, (224, 166, 116))
    rrect(buf, 0, 904, W, 918, 0, WOOD_DK)
    rrect(buf, 0, 912, W, H, 0, WOOD)
    for x0, y0, x1 in ((70, 956, 330), (430, 986, 760), (846, 958, 1006), (60, 1002, 240)):
        line(buf, x0, y0, x1, y0, 7, WOOD_DK)
    # cinnamon bun on a plate, far left
    ellipse(buf, 118, 892, 96, 22, OUT)
    ellipse(buf, 118, 890, 90, 18, CREAM)
    ellipse(buf, 118, 891, 78, 13, (238, 218, 188))
    ellipse(buf, 118, 868, 56, 42, OUT)
    ellipse(buf, 118, 866, 50, 36, (222, 156, 92))
    stroke(buf, [(118, 866), (134, 856), (148, 868), (140, 884), (118, 888), (100, 874), (106, 858), (124, 854)], 7, (150, 88, 46))

def draw_owl(buf):
    # ruffled feather tufts poking out behind the body
    for t in ([(190, 470), (118, 452), (172, 512)], [(176, 520), (104, 536), (160, 562)],
              [(178, 590), (112, 618), (188, 630)], [(470, 470), (546, 442), (492, 512)],
              [(486, 520), (562, 540), (500, 572)], [(482, 592), (552, 622), (470, 636)],
              [(292, 392), (296, 336), (326, 384)], [(344, 384), (378, 330), (388, 392)]):
        opoly(buf, t, OWL_LT, 5)    # body + belly
    ellipse(buf, 330, 612, 189, 244, OUT)
    ellipse(buf, 330, 612, 178, 234, OWL)
    ellipse(buf, 330, 688, 128, 158, OWL_LT)
    # facial discs
    for cx in (256, 404):
        ellipse(buf, cx, 545, 101, 94, OUT)
        ellipse(buf, cx, 545, 93, 86, (247, 226, 188))
    # left eye: open, sleepy
    ellipse(buf, 258, 548, 44, 44, OUT)
    ellipse(buf, 258, 548, 39, 39, BEAK)
    ellipse(buf, 258, 551, 26, 26, OUT)
    ellipse(buf, 270, 537, 10, 10, CREAM)
    ellipse(buf, 256, 502, 61, 30, OUT)
    ellipse(buf, 256, 500, 56, 25, OWL_LT)
    stroke(buf, [(200, 519), (256, 526), (310, 515)], 8, OUT)
    # right eye: half-shut under a heavy droopy lid
    ellipse(buf, 402, 550, 44, 44, OUT)
    ellipse(buf, 402, 550, 39, 39, BEAK)
    ellipse(buf, 398, 556, 25, 25, OUT)
    ellipse(buf, 410, 562, 8, 8, CREAM)
    ellipse(buf, 404, 503, 68, 47, OUT, rot=8)
    ellipse(buf, 404, 501, 62, 41, OWL_LT, rot=8)
    stroke(buf, [(350, 534), (404, 552), (462, 546)], 9, OUT)
    line(buf, 458, 546, 480, 557, 8, OUT)
    line(buf, 448, 556, 464, 574, 8, OUT)
    # beak
    opoly(buf, [(330, 550), (372, 592), (330, 636), (288, 592)], BEAK, 7)
    poly(buf, [(330, 558), (352, 584), (330, 592), (308, 584)], (255, 188, 96))
    poly(buf, [(330, 596), (366, 596), (330, 632)], BEAK_DK)
    # apron: neck straps, bib, waistband
    for (a, b) in (((272, 662), (214, 618)), ((388, 662), (446, 618))):
        line(buf, *a, *b, 24, OUT)
        line(buf, *a, *b, 13, APRON_DK)
    opoly(buf, [(270, 656), (390, 656), (438, 742), (468, 846), (192, 846), (222, 742)], APRON, 6)
    poly(buf, [(222, 742), (252, 742), (218, 846), (192, 846)], APRON_DK)
    poly(buf, [(408, 742), (438, 742), (468, 846), (440, 846)], APRON_DK)
    rrect(buf, 214, 734, 446, 766, 14, OUT)
    rrect(buf, 220, 740, 440, 760, 10, APRON_DK)
    stroke(buf, [(200, 836), (330, 844), (460, 836)], 6, APRON_DK)
    # pocket with a tiny steaming cup emblem
    rrect(buf, 278, 776, 382, 830, 14, OUT)
    rrect(buf, 284, 782, 376, 824, 10, APRON_LT)
    rrect(buf, 313, 792, 345, 814, 5, CREAM)
    ellipse(buf, 349, 803, 11, 11, CREAM)
    ellipse(buf, 349, 803, 5, 5, APRON_LT)
    line(buf, 320, 787, 320, 780, 4, CREAM)
    line(buf, 332, 787, 332, 780, 4, CREAM)
    # left wing resting on the hip
    ellipse(buf, 172, 694, 50, 112, OUT, rot=14)
    ellipse(buf, 172, 694, 42, 104, OWL_DK, rot=14)
    stroke(buf, [(146, 700), (154, 740), (168, 774)], 7, OWL)
    stroke(buf, [(162, 686), (172, 730), (184, 760)], 7, OWL)
    # right wing reaching up to hold the pitcher
    segs = (((462, 664), (486, 590), 70), ((486, 590), (508, 512), 60), ((508, 512), (530, 446), 50))
    for p, q, w in segs:
        line(buf, *p, *q, w, OUT)
    for p, q, w in segs:
        line(buf, *p, *q, w - 14, OWL)

PIT = (625, 462, 55.0)  # pitcher rim centre + tilt

def tp(x, y):
    cx, cy, deg = PIT
    a = math.radians(deg)
    return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))

def draw_pitcher(buf):
    hpts = [tp(x, y) for x, y in ((-48, 22), (-78, 20), (-102, 36), (-104, 58), (-86, 76), (-50, 84))]
    stroke(buf, hpts, 28, OUT)
    stroke(buf, hpts, 15, PITCHER_DK)
    body = [tp(x, y) for x, y in ((-50, 0), (50, 0), (58, 52), (54, 96), (40, 112), (-40, 112), (-54, 96), (-58, 52))]
    opoly(buf, body, PITCHER, 7)
    poly(buf, [tp(x, y) for x, y in ((14, 8), (36, 8), (38, 50), (28, 96), (12, 102), (18, 50))], PITCHER_LT)
    poly(buf, [tp(x, y) for x, y in ((-50, 4), (-36, 4), (-46, 52), (-34, 106), (-48, 100), (-56, 52))], PITCHER_DK)
    stroke(buf, [tp(-58, 76), tp(58, 76)], 6, PITCHER_DK)
    opoly(buf, [tp(x, y) for x, y in ((44, -2), (72, -4), (58, 14), (42, 12))], PITCHER, 5)
    # open rim with milk inside
    ellipse(buf, 625, 462, 55, 26, OUT, rot=55)
    ellipse(buf, 625, 462, 49, 21, PITCHER_LT, rot=55)
    ellipse(buf, 624, 463, 40, 15, FOAM, rot=55)
    # wing tip gripping the handle
    ellipse(buf, 534, 448, 40, 30, OUT, rot=-30)
    ellipse(buf, 534, 448, 33, 23, OWL, rot=-30)
    ellipse(buf, 536, 440, 20, 10, OWL_LT, rot=-30)
    stroke(buf, [(512, 432), (534, 446), (548, 470)], 6, OUT)
    stroke(buf, [(504, 444), (524, 458), (538, 480)], 6, OUT)

def draw_mug(buf):
    # steam wisps
    for pts in ([(745, 640), (732, 606), (748, 572), (736, 538)], [(888, 642), (902, 608), (886, 574), (898, 540)]):
        stroke(buf, pts, 11, (255, 232, 192))
    # handle
    arc = [(962 + 38 * math.cos(math.radians(a)), 795 + 72 * math.sin(math.radians(a))) for a in range(-100, 101, 20)]
    stroke(buf, arc, 46, OUT)
    stroke(buf, arc, 32, CREAM)
    # body
    body = [(645, 738), (668, 864), (694, 906), (746, 934), (805, 946), (864, 934), (916, 906), (942, 864), (965, 738)]
    opoly(buf, body, CREAM, 8)
    # tiny terracotta heart on the mug front
    ellipse(buf, 792, 884, 12, 12, (214, 106, 72))
    ellipse(buf, 818, 884, 12, 12, (214, 106, 72))
    poly(buf, [(780, 889), (830, 889), (805, 916)], (214, 106, 72))
    # rim and coffee surface, seen from a slight top-down angle
    ellipse(buf, 805, 738, 173, 93, OUT)
    ellipse(buf, 805, 738, 163, 84, CREAM)
    ellipse(buf, 805, 738, 152, 75, (235, 211, 180))
    ellipse(buf, 805, 744, 142, 68, COFFEE_LT)
    ellipse(buf, 805, 750, 136, 63, COFFEE)
    stroke(buf, [(846, 662), (888, 674), (922, 694)], 9, FOAM)

def crooked_heart():
    """A lopsided latte-art heart: fat left lobe, puny drooping right lobe."""
    pts, n, a = [], 160, math.radians(-15)
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        x, y = (x * 1.22, y * 1.10) if x < 0 else (x * 0.76, y * 0.84)
        y += 0.34 * x + 0.20 * max(x, 0.0)
        X, Y = x * 5.25, y * 4.0
        pts.append((832 + X * math.cos(a) - Y * math.sin(a), 739 + X * math.sin(a) + Y * math.cos(a)))
    return pts

def draw_heart(buf):
    pts = crooked_heart()
    clip = (805, 750, 138, 65)
    poly(buf, [(x + 6, y + 7) for x, y in pts], (78, 41, 24), clip)  # soft crema shadow
    poly(buf, pts, FOAM, clip)

def draw_pour(buf):
    # ripple ring where the stream lands
    ellipse(buf, 718, 722, 38, 14, FOAM)
    ellipse(buf, 718, 722, 30, 10, COFFEE)
    segs = ((670, 518, 679, 560, 13), (679, 560, 690, 606, 14), (690, 606, 702, 650, 16),
            (702, 650, 713, 692, 17), (713, 692, 717, 720, 19))
    for x0, y0, x1, y1, w in segs:
        line(buf, x0, y0, x1, y1, w + 7, OUT)
    for x0, y0, x1, y1, w in segs:
        line(buf, x0, y0, x1, y1, w, FOAM)
    ellipse(buf, 718, 722, 25, 9, FOAM)

def draw_scene(buf):
    for draw in (draw_bg, draw_owl, draw_mug, draw_heart, draw_pitcher, draw_pour):
        draw(buf)

def main():
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    buf = canvas(WALL)
    draw_scene(buf)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, buf)
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"bad dimensions {w}x{h}"
    assert len(data) <= 1024 * 1024, f"file too large: {len(data)}"
    print(f"wrote {path}: {w}x{h}, {len(data)} bytes, {len(data)/1024:.1f} KiB")

if __name__ == "__main__":
    main()
