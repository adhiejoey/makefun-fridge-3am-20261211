#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one joke, no words.

A chocolate cake with a huge bite missing sits in the fridge bulb's
spotlight, crumbs everywhere, pretending it was never touched. A big
milk bottle in sunglasses leans in and points at it like a security
guard; three eggs in their carton stare like a jury, a carrot jabs
its tip at the suspect, and the little clock says 3:00.

Pure Python 3 standard library: hand-written rasterizer (rects,
ellipses, polygons, thick lines) into a bytearray framebuffer and a
hand-written PNG encoder (zlib + struct). Deterministic output.
"""
import math
import os
import struct
import zlib

W = H = 1024

# palette
INK = (7, 20, 38)          # outlines / darkest navy
WALL_TOP = (16, 52, 92)
WALL_BOT = (8, 30, 58)
WALL_SIDE = (10, 38, 70)
SHELF = (120, 190, 225)
SHELF_DARK = (40, 95, 140)
BULB = (255, 236, 170)
CONE = (255, 224, 140)
MILK = (248, 250, 252)
MILK_SHADE = (205, 225, 240)
LABEL = (30, 110, 200)
CAP = (220, 45, 55)
CHOC = (94, 48, 28)
CHOC_DARK = (66, 32, 18)
FROST = (176, 104, 58)
SPONGE = (245, 214, 160)
CHERRY = (225, 35, 60)
EGG = (252, 244, 224)
CARTON = (168, 124, 82)
CARTON_D = (128, 90, 56)
CARROT = (245, 128, 32)
CARROT_D = (205, 92, 18)
LEAF = (52, 175, 80)
WHITE = (255, 255, 255)
BLACK = (10, 12, 18)
PINK = (250, 160, 170)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def px(self, x, y, color, alpha=255):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            if alpha >= 255:
                self.buf[i:i + 3] = bytes(color)
            elif alpha > 0:
                a = alpha / 255.0
                b = self.buf
                b[i] = int(b[i] * (1 - a) + color[0] * a)
                b[i + 1] = int(b[i + 1] * (1 - a) + color[1] * a)
                b[i + 2] = int(b[i + 2] * (1 - a) + color[2] * a)

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
        if alpha >= 255:
            row = bytes(color) * (x1 - x0 + 1)
            for y in range(y0, y1 + 1):
                i = (y * W + x0) * 3
                self.buf[i:i + len(row)] = row
        else:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.px(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def rrect(self, x0, y0, x1, y1, r, color, alpha=255):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color, alpha)

    def poly(self, pts, color, alpha=255):
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y, color, alpha)

    def line(self, x1, y1, x2, y2, width, color, alpha=255):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist * 2))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color, alpha)

    def arc(self, cx, cy, r, a0, a1, width, color):
        # angles in degrees, 0 = east, growing clockwise (screen y down)
        steps = max(8, int(abs(a1 - a0) * r / 40))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def star(self, cx, cy, r, color):
        pts = []
        for i in range(10):
            rad = r if i % 2 == 0 else r * 0.45
            a = math.radians(-90 + i * 36)
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.poly(pts, color)


def outlined_ellipse(c, cx, cy, rx, ry, color, ow=7):
    c.ellipse(cx, cy, rx + ow, ry + ow, INK)
    c.ellipse(cx, cy, rx, ry, color)


def outlined_rrect(c, x0, y0, x1, y1, r, color, ow=7):
    c.rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    c.rrect(x0, y0, x1, y1, r, color)


def eye(c, cx, cy, r, look_x=0, look_y=0, lid=0.0):
    outlined_ellipse(c, cx, cy, r, r * 1.15, WHITE, 5)
    c.circle(cx + look_x, cy + look_y, r * 0.45, BLACK)
    c.circle(cx + look_x - r * 0.15, cy + look_y - r * 0.18, r * 0.14, WHITE)
    if lid > 0:  # heavy judgmental eyelid
        c.ellipse(cx, cy - r * 1.15 + lid * r, r + 4, r * 0.75, INK)


def draw():
    c = Canvas()

    # ---- fridge interior: dark blue walls, vignette corners ----
    for y in range(H):
        t = y / H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.rect(0, y, W - 1, y, col)
    # side walls (perspective)
    c.poly([(0, 0), (120, 90), (120, 900), (0, 1024)], WALL_SIDE)
    c.poly([(1024, 0), (904, 90), (904, 900), (1024, 1024)], WALL_SIDE)
    c.poly([(0, 0), (1024, 0), (904, 90), (120, 90)], (13, 44, 80))
    # back-wall panel lines
    for x in (300, 512, 724):
        c.rect(x, 100, x + 4, 890, (13, 44, 80))
    # dim jars silhouettes on a high shelf (background, low contrast)
    c.rect(120, 300, 904, 312, SHELF_DARK)
    for jx, jw, jh in ((150, 62, 95), (232, 48, 70), (760, 56, 88)):
        c.rrect(jx, 300 - jh, jx + jw, 300, 10, (22, 68, 112))
        c.rect(jx + 6, 300 - jh - 14, jx + jw - 6, 300 - jh, (30, 84, 132))

    # ---- clock: 3:00 sharp (top right) ----
    outlined_ellipse(c, 852, 168, 66, 66, WHITE, 8)
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 48 if k % 3 else 42
        c.line(852 + r1 * math.cos(a), 168 + r1 * math.sin(a),
               852 + 56 * math.cos(a), 168 + 56 * math.sin(a), 6, INK)
    c.line(852, 168, 852, 122, 11, INK)          # minute hand up
    c.line(852, 168, 892, 168, 13, CAP)          # hour hand on 3
    c.circle(852, 168, 9, INK)

    # ---- main shelf the suspects stand on ----
    c.rect(70, 806, 954, 826, SHELF)
    c.rect(70, 826, 954, 900, SHELF_DARK)
    c.rect(70, 900, 954, 1024, (7, 26, 50))
    for x in range(150, 920, 110):               # vent slots
        c.rrect(x, 940, x + 64, 958, 9, (16, 48, 84))

    # ---- spotlight cone from the fridge bulb onto the cake ----
    c.poly([(512, 96), (296, 812), (748, 812)], CONE, alpha=48)
    c.poly([(512, 96), (400, 812), (648, 812)], CONE, alpha=46)
    c.ellipse(523, 812, 205, 30, CONE, alpha=90)   # pool of light

    # ================= MILK: the security guard (left, huge) =========
    # body leaning toward the cake: slanted shoulders, tilted cap
    c.poly([(128, 806), (128, 430), (168, 330), (196, 268), (292, 252),
            (318, 322), (352, 420), (352, 806)], INK)
    c.poly([(140, 806), (140, 436), (178, 340), (204, 280), (286, 265),
            (308, 330), (340, 424), (340, 806)], MILK)
    c.poly([(300, 806), (300, 400), (340, 424), (340, 806)], MILK_SHADE)
    # cap, tipped like a guard's hat
    c.poly([(192, 282), (300, 262), (306, 214), (200, 232)], INK)
    c.poly([(202, 272), (292, 254), (297, 222), (208, 238)], CAP)
    c.line(196, 286, 318, 264, 12, INK)          # cap brim
    # label with sheriff star
    c.rect(140, 560, 340, 700, LABEL)
    c.rect(140, 560, 340, 576, WHITE)
    c.rect(140, 684, 340, 700, WHITE)
    c.star(240, 630, 44, (255, 205, 60))
    c.circle(240, 630, 13, LABEL)
    # sunglasses, dead serious
    c.rrect(158, 372, 238, 440, 26, BLACK)
    c.rrect(252, 366, 332, 434, 26, BLACK)
    c.line(238, 392, 252, 390, 14, BLACK)
    c.line(158, 388, 140, 380, 12, BLACK)
    c.line(332, 382, 344, 374, 12, BLACK)
    c.line(176, 386, 214, 424, 10, (120, 170, 210))   # lens glint
    c.line(270, 380, 306, 416, 10, (120, 170, 210))
    # stern flat mouth
    c.line(205, 508, 282, 500, 11, INK)
    # other arm on hip
    c.line(142, 610, 92, 700, 38, INK)
    c.line(142, 610, 92, 700, 24, MILK)
    c.line(92, 700, 150, 726, 38, INK)
    c.line(92, 700, 150, 726, 24, MILK)
    outlined_ellipse(c, 156, 728, 24, 21, MILK, 6)
    # boots
    c.rrect(150, 786, 232, 822, 14, INK)
    c.rrect(252, 786, 334, 822, 14, INK)

    # ================= EGGS: the jury (right, in carton) =============
    egg_xs = (742, 822, 902)
    for i, ex in enumerate(egg_xs):
        outlined_ellipse(c, ex, 572, 52, 68, EGG, 7)
        # judgmental half-lidded eyes, all staring left at the cake
        eye(c, ex - 20, 560, 13, look_x=-6, lid=0.55)
        eye(c, ex + 20, 560, 13, look_x=-6, lid=0.55)
        c.line(ex - 34, 534, ex - 8, 544, 8, INK)    # angled brows
        c.line(ex + 34, 534, ex + 8, 544, 8, INK)
        c.line(ex - 12, 604, ex + 12, 604, 7, INK)   # flat unimpressed mouth
    # carton front
    c.poly([(676, 806), (688, 636), (956, 636), (968, 806)], INK)
    c.poly([(688, 800), (698, 648), (946, 648), (956, 800)], CARTON)
    for ex in egg_xs:
        c.poly([(ex - 46, 648), (ex + 46, 648), (ex + 30, 806),
                (ex - 30, 806)], CARTON_D)
        c.poly([(ex - 38, 660), (ex + 38, 660), (ex + 24, 800),
                (ex - 24, 800)], CARTON)
    c.rect(688, 648, 956, 664, CARTON_D)

    # ================= CAKE: the suspect (center, spotlight) =========
    # plate + shadow
    c.ellipse(528, 806, 196, 34, INK)
    c.ellipse(528, 798, 188, 32, (225, 238, 248))
    c.ellipse(528, 794, 150, 24, (190, 215, 235))
    # body
    outlined_rrect(c, 392, 592, 664, 786, 26, CHOC, 8)
    c.rect(392, 700, 664, 716, CHOC_DARK)        # layer line
    c.rect(392, 742, 664, 752, CHOC_DARK)
    # frosting top with drips
    c.ellipse(528, 596, 144, 52, INK)
    c.ellipse(528, 592, 136, 46, FROST)
    for dx, dl in ((-118, 34), (-72, 52), (-24, 36), (28, 56), (80, 38),
                   (122, 30)):
        c.rrect(528 + dx - 15, 596, 528 + dx + 15, 596 + dl, 15, FROST)
    # cherries (one survivor, far from the bite)
    outlined_ellipse(c, 446, 556, 24, 24, CHERRY, 6)
    c.arc(446, 540, 20, 250, 330, 6, LEAF)
    c.circle(438, 548, 6, WHITE)
    # THE BITE: scalloped notches cut INTO the top-right silhouette.
    # Each notch leaves a pale sponge crescent inside the cake; the
    # rest is repainted pixel-by-pixel with the true background there
    # (wall gradient + whichever spotlight-cone layers cover the
    # pixel), so the cake's outline itself is missing chunks.
    def bg_at(x, y):
        t = y / H
        col = [WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t for i in range(3)]
        f = (y - 96) / 716                       # cone widening factor
        if 0 <= f <= 1:
            if abs(x - 512) <= 216 * f:          # outer cone layer
                col = [col[i] * (1 - 48 / 255) + CONE[i] * 48 / 255
                       for i in range(3)]
            if abs(x - 512) <= 136 * f:          # inner cone layer
                col = [col[i] * (1 - 46 / 255) + CONE[i] * 46 / 255
                       for i in range(3)]
        return tuple(int(v) for v in col)
    for bx, by, br in ((550, 554, 41), (614, 566, 48), (656, 608, 41)):
        for yy in range(int(by - br), int(by + br) + 1):
            for xx in range(int(bx - br), int(bx + br) + 1):
                if (xx - bx) ** 2 + (yy - by) ** 2 > br * br:
                    continue
                in_body = 392 <= xx <= 664 and 592 <= yy <= 786
                in_frost = ((xx - 528) / 144) ** 2 + ((yy - 596) / 52) ** 2 <= 1
                if in_body or in_frost:      # sponge never leaves the cake
                    c.px(xx, yy, SPONGE)
        kx, ky, kr = bx + br * 0.40, by - br * 0.44, br * 0.94
        for yy in range(int(ky - kr), int(ky + kr) + 1):
            dx = math.sqrt(max(0.0, kr * kr - (yy - ky) ** 2))
            for xx in range(int(kx - dx), int(kx + dx) + 1):
                c.px(xx, yy, bg_at(xx, yy))
    for bx, by in ((538, 580), (594, 598), (634, 632)):
        c.circle(bx, by, 6, CHOC)                # choc chips in the sponge
    # guilty face: wide eyes darting at the milk, wavy mouth, sweat
    eye(c, 478, 656, 27, look_x=-13, look_y=-4)
    eye(c, 548, 656, 27, look_x=-13, look_y=-4)
    c.arc(478, 622, 30, 200, 320, 9, INK)        # raised worried brows
    c.arc(548, 622, 30, 220, 340, 9, INK)
    pts = [(486 + i * 9, 716 + (8 if i % 2 else -8)) for i in range(7)]
    for p, q in zip(pts, pts[1:]):
        c.line(p[0], p[1], q[0], q[1], 9, INK)
    c.ellipse(430, 700, 22, 13, PINK, alpha=150)  # blush
    c.ellipse(592, 700, 22, 13, PINK, alpha=150)
    # sweat drop flying off
    c.poly([(392, 512), (374, 562), (410, 562)], (140, 210, 250))
    c.circle(392, 560, 19, (140, 210, 250))
    c.circle(385, 553, 6, WHITE)
    # little arms raised in surrender
    c.line(398, 712, 356, 756, 30, INK)
    c.line(398, 712, 356, 756, 18, CHOC)
    outlined_ellipse(c, 350, 762, 20, 18, CHOC, 6)
    c.line(650, 736, 700, 692, 30, INK)
    c.line(650, 736, 700, 692, 18, CHOC)
    outlined_ellipse(c, 706, 686, 20, 18, CHOC, 6)
    # crumb trail: the evidence, from the bite across the shelf
    crumbs = ((688, 792, 11), (726, 806, 9), (612, 822, 10), (556, 830, 8),
              (492, 824, 11), (428, 834, 8), (366, 826, 10), (700, 762, 8),
              (650, 806, 7), (318, 838, 7))
    for cx, cy, cr in crumbs:
        c.circle(cx, cy, cr, CHOC)
        c.circle(cx - cr // 3, cy - cr // 3, max(2, cr // 3), FROST)

    # milk's pointing arm, in front of the cake, finger at its face
    c.line(332, 624, 368, 690, 42, INK)
    c.line(332, 624, 368, 690, 28, MILK)
    outlined_ellipse(c, 376, 698, 27, 24, MILK, 6)
    c.line(394, 688, 432, 672, 18, INK)
    c.line(394, 688, 430, 673, 11, MILK)

    # ================= CARROT: pointing its whole body ===============
    # leaves
    for lx, ly in ((946, 716), (992, 752), (986, 806)):
        c.poly([(920, 806), (lx, ly), (948, 830)], INK)
        c.poly([(926, 806), (lx - 6, ly + 8), (946, 824)], LEAF)
    # body: fat end right, tip jabbing left at the cake
    c.poly([(716, 838), (922, 764), (946, 806), (936, 862), (760, 880)],
           INK)
    c.poly([(730, 838), (918, 776), (936, 808), (928, 852), (764, 868)],
           CARROT)
    for sx, sy1, sy2 in ((820, 806, 852), (866, 792, 856), (902, 784, 852)):
        c.line(sx, sy1, sx - 8, sy2, 8, CARROT_D)
    # furious face near the fat end, glaring left
    eye(c, 886, 810, 16, look_x=-8)
    c.line(862, 788, 900, 798, 9, INK)
    outlined_ellipse(c, 882, 846, 13, 10, (120, 40, 20), 5)  # shouting mouth

    # ---- bulb + glow on top of everything ----
    for r, a in ((120, 26), (84, 40), (52, 60)):
        c.circle(512, 104, r, BULB, alpha=a)
    c.rrect(492, 40, 532, 78, 8, INK)            # socket
    outlined_ellipse(c, 512, 108, 34, 40, BULB, 7)
    c.circle(500, 94, 9, WHITE)

    # fridge door frame
    c.rect(0, 0, W - 1, 26, INK)
    c.rect(0, H - 26, W - 1, H - 1, INK)
    c.rect(0, 0, 26, H - 1, INK)
    c.rect(W - 26, 0, W - 1, H - 1, INK)
    c.rect(26, 26, W - 27, 34, (60, 120, 170))
    c.rect(26, 26, 34, H - 27, (60, 120, 170))

    # vignette: darken corners in coarse blocks
    for by in range(0, H, 16):
        for bx in range(0, W, 16):
            d = math.hypot(bx + 8 - 512, by + 8 - 470) / 720
            if d > 0.72:
                a = min(120, int((d - 0.72) * 260))
                c.rect(bx, by, bx + 15, by + 15, (2, 8, 20), alpha=a)
    return c


def encode_png(c):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)                            # filter: none
        raw += c.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {W}x{H} PNG, {len(data)} bytes")


if __name__ == "__main__":
    main()
