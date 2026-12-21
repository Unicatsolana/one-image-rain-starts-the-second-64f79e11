#!/usr/bin/env python3
"""One frame: the sky waited for the last clothespin.

Flat vector-style scene rendered with a tiny stdlib rasterizer at 2x,
downscaled to a 1024x1024 PNG written to /output/entry.png.
"""
import math
import os
import struct
import zlib

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * SS), int(y1 * SS)):
        base = y * CW * 3
        row = bytes(c) * (int(x1 * SS) - int(x0 * SS))
        px[base + int(x0 * SS) * 3: base + int(x1 * SS) * 3] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((y / SS - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        for x in range(int((cx - dx) * SS), int((cx + dx) * SS) + 1):
            put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        fy = y / SS
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                nodes.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a * SS), int(b * SS) + 1):
                put(x, y, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def drop(cx, cy, s, c):
    poly([(cx, cy - s * 1.7), (cx - s * 0.62, cy + s * 0.35),
          (cx + s * 0.62, cy + s * 0.35)], c)
    ellipse(cx, cy + s * 0.38, s * 0.62, s * 0.58, c)
    ellipse(cx - s * 0.2, cy + s * 0.3, s * 0.16, s * 0.3, (210, 240, 255))


# palette
SKY = (126, 205, 245)
SKY2 = (84, 160, 220)
SUN = (255, 205, 55)
CLOUD = (62, 72, 96)
CLOUD2 = (84, 96, 124)
GRASS = (92, 184, 96)
GRASS2 = (70, 158, 80)
INK = (38, 40, 58)
WHITE = (252, 252, 248)
RAIN = (52, 130, 230)
SKIN = (255, 196, 150)
HAIR = (70, 44, 34)

# sky: sunny left, storm creeping from the right
rect(0, 0, W, 760, SKY)
poly([(430, 0), (W, 0), (W, 760), (700, 760)], SKY2)
# sun, still shining on the dry half
for a in range(0, 360, 30):
    r = math.radians(a)
    line(150 + 78 * math.cos(r), 150 + 78 * math.sin(r),
         150 + 112 * math.cos(r), 150 + 112 * math.sin(r), 14, SUN)
circle(150, 150, 74, SUN)
circle(126, 138, 9, INK)
circle(174, 138, 9, INK)
for a in range(200, 341, 10):
    r = math.radians(a)
    circle(150 + 36 * math.cos(r), 158 - 26 * math.sin(r), 6, INK)

# the storm cloud: parked exactly over the laundry, grinning
for cx, cy, r in [(560, 150, 105), (680, 110, 130), (810, 130, 125),
                  (920, 170, 105), (640, 190, 110), (780, 195, 115),
                  (900, 215, 90)]:
    circle(cx, cy, r, CLOUD)
ellipse(740, 215, 300, 78, CLOUD)
for cx, cy, r in [(620, 120, 70), (760, 95, 80), (880, 135, 65)]:
    circle(cx, cy, r, CLOUD2)
# cloud's smug face, aimed down at the line
ellipse(700, 185, 20, 13, WHITE)
ellipse(800, 185, 20, 13, WHITE)
circle(704, 193, 8, INK)
circle(804, 193, 8, INK)
for a in range(190, 331, 8):  # smirk
    r = math.radians(a)
    circle(752 + 52 * math.cos(r), 208 - 30 * math.sin(r), 7, (20, 24, 40))

# ground
rect(0, 740, W, H, GRASS)
poly([(0, 740), (W, 740), (W, 800), (0, 860)], GRASS2)
for gx in range(40, W, 90):  # grass tufts
    line(gx, 1010, gx - 14, 965, 7, GRASS2)
    line(gx, 1010, gx + 14, 960, 7, GRASS2)

# fence posts + clothesline sagging across the frame
rect(58, 330, 92, 830, (146, 102, 66))
rect(932, 300, 966, 830, (146, 102, 66))
line(75, 350, 949, 322, 7, INK)


def pin(x, y):
    rect(x - 8, y - 6, x + 8, y + 34, (255, 170, 40))
    rect(x - 8, y + 8, x + 8, y + 14, (220, 130, 20))


def shirt(cx, top, w, h, body, trim):
    poly([(cx - w * 0.32, top), (cx + w * 0.32, top),
          (cx + w * 0.62, top + h * 0.22), (cx + w * 0.40, top + h * 0.38),
          (cx + w * 0.40, top + h), (cx - w * 0.40, top + h),
          (cx - w * 0.40, top + h * 0.38), (cx - w * 0.62, top + h * 0.22)],
         body)
    ellipse(cx, top + 4, w * 0.17, 14, trim)
    pin(cx - w * 0.26, top - 16)
    pin(cx + w * 0.26, top - 16)


def towel(cx, top, w, h, body, stripe):
    rect(cx - w / 2, top, cx + w / 2, top + h, body)
    rect(cx - w / 2, top + h - 34, cx + w / 2, top + h - 14, stripe)
    pin(cx - w * 0.34, top - 16)
    pin(cx + w * 0.34, top - 16)


# laundry: bright and dry on the sunny side...
shirt(215, 352, 190, 235, (255, 92, 92), (200, 55, 55))
towel(385, 348, 140, 250, (255, 196, 64), (240, 130, 40))
# ...the white shirt in the middle, already spotted
shirt(560, 342, 205, 255, WHITE, (205, 215, 228))
for sx, sy, sr in [(520, 450, 30), (600, 520, 38), (545, 565, 24),
                   (620, 425, 20)]:
    ellipse(sx, sy, sr, sr * 0.72, (150, 190, 230))
# last item being pinned: striped sock pair, still in her hand zone
towel(712, 336, 110, 205, (64, 190, 190), (255, 255, 255))

# first fat raindrops: only over the laundry, none on the sunny half
for dx, dy, s in [(470, 300, 26), (560, 275, 34), (650, 305, 24),
                  (735, 285, 30), (830, 320, 22), (520, 640, 20),
                  (680, 620, 24), (790, 590, 18), (905, 430, 20),
                  (430, 480, 16), (880, 640, 16)]:
    drop(dx, dy, s, RAIN)

# owner: right foreground, one hand still on the last pin, face up at cloud
# legs / dress
poly([(812, 700), (918, 700), (952, 985), (778, 985)], (150, 84, 200))
rect(820, 975, 862, 1018, SKIN)
rect(884, 975, 926, 1018, SKIN)
ellipse(838, 1020, 34, 12, INK)
ellipse(908, 1020, 34, 12, INK)
# torso
poly([(800, 545), (930, 545), (918, 715), (812, 715)], (172, 104, 222))
# raised arm to the last clothespin on the towel
line(818, 575, 722, 385, 34, SKIN)
circle(718, 372, 24, SKIN)
pin(712, 322)
# other arm clutching the empty basket
line(922, 580, 968, 720, 34, SKIN)
poly([(905, 715), (1015, 715), (995, 830), (925, 830)], (196, 140, 84))
for bx in range(922, 1005, 18):
    line(bx, 722, bx - 6, 824, 6, (150, 100, 55))
rect(900, 705, 1020, 728, (170, 118, 66))
# head: big, tilted up, betrayal in two seconds
circle(865, 450, 92, SKIN)
# hair bun + sweep
circle(948, 392, 40, HAIR)
ellipse(868, 382, 96, 52, HAIR)
ellipse(790, 445, 26, 70, HAIR)
# eyes rolled up at the cloud
ellipse(828, 448, 22, 26, WHITE)
ellipse(892, 448, 22, 26, WHITE)
circle(824, 430, 10, INK)
circle(888, 430, 10, INK)
line(802, 416, 850, 406, 9, HAIR)   # raised brows
line(870, 406, 916, 418, 9, HAIR)
ellipse(862, 528, 20, 27, (120, 50, 50))  # open O mouth
ellipse(862, 540, 12, 12, (220, 110, 110))
circle(792, 505, 17, (255, 150, 140))  # cheeks
circle(932, 505, 17, (255, 150, 140))
# one drop lands square on her forehead
drop(772, 470, 24, RAIN)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes(v // (SS * SS) for v in acc)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    n = write_png(os.path.join(out, "entry.png"))
    print(f"entry.png {W}x{H} {n} bytes")
