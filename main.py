"""Nobody Touched The Cake.

A grey cat sits on the kitchen counter looking pointedly the other
way, whistling. Beside it, a birthday cake has one perfect
pawprint pressed into the frosting, and the cat's nose and
whiskers are covered in pink icing.
"""
import math
import os
import struct
import zlib

W = H = 1024
WALL = (250, 224, 196)
WALL_DARK = (240, 206, 168)
COUNTER = (122, 82, 58)
COUNTER_TOP = (156, 110, 76)
GREY = (138, 146, 160)
GREY_DARK = (104, 112, 128)
GREY_LIGHT = (196, 202, 214)
PINK = (247, 168, 184)
ICING = (250, 120, 168)
ICING_DARK = (224, 84, 138)
SPONGE = (250, 214, 140)
CREAM = (255, 248, 236)
CHERRY = (214, 40, 60)
CANDLE = (80, 170, 230)
FLAME = (255, 176, 32)
INK = (46, 42, 48)
PLATE = (240, 244, 250)
PLATE_RIM = (196, 208, 226)


class Img:
    def __init__(self, bg):
        self.data = bytearray(bytes(bg) * W * H)

    def _row(self, y, x0, x1, rgb):
        if 0 <= y < H:
            x0, x1 = max(0, int(x0)), min(W, int(x1))
            if x1 > x0:
                at = (y * W + x0) * 3
                self.data[at:at + (x1 - x0) * 3] = bytes(rgb) * (x1 - x0)

    def rect(self, x0, y0, x1, y1, rgb):
        for y in range(int(y0), int(y1)):
            self._row(y, x0, x1, rgb)

    def ellipse(self, cx, cy, rx, ry, rgb):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            k = (y - cy) / ry
            if abs(k) <= 1:
                spread = rx * math.sqrt(1 - k * k)
                self._row(y, cx - spread, cx + spread, rgb)

    def disc(self, cx, cy, r, rgb):
        self.ellipse(cx, cy, r, r, rgb)

    def tri(self, a, b, c, rgb):
        self.poly([a, b, c], rgb)

    def poly(self, pts, rgb):
        edges = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        for y in range(int(min(p[1] for p in pts)), int(max(p[1] for p in pts)) + 1):
            xs = []
            for (ax, ay), (bx, by) in edges:
                if (ay - y) * (by - y) < 0 or (ay == y and by != y):
                    if by != ay:
                        xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(y, xs[i], xs[i + 1], rgb)

    def stroke(self, pts, width, rgb):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(bx - ax, by - ay)))
            for i in range(n + 1):
                self.disc(ax + (bx - ax) * i / n, ay + (by - ay) * i / n, width / 2, rgb)

    def save(self, path):
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            raw.extend(self.data[y * W * 3:(y + 1) * W * 3])

        def chunk(tag, payload):
            return (struct.pack(">I", len(payload)) + tag + payload
                    + struct.pack(">I", zlib.crc32(tag + payload)))

        blob = (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(blob)


def icing_paw(img, cx, cy, scale, rgb):
    img.ellipse(cx, cy + 14 * scale, 34 * scale, 27 * scale, rgb)
    for dx, dy in ((-40, -16), (-14, -30), (14, -30), (40, -16)):
        img.ellipse(cx + dx * scale, cy + dy * scale, 13 * scale, 17 * scale, rgb)


def candle(img, x, top):
    img.rect(x - 13, top, x + 13, top + 92, CANDLE)
    img.rect(x - 13, top + 18, x + 13, top + 34, CREAM)
    img.rect(x - 13, top + 52, x + 13, top + 68, CREAM)
    img.ellipse(x, top - 30, 15, 30, FLAME)
    img.ellipse(x, top - 22, 7, 16, (255, 226, 130))


def draw():
    img = Img(WALL)
    # bunting across the top: it is somebody's birthday
    flags = [ICING, CANDLE, FLAME, (110, 200, 120), (170, 120, 230)]
    img.stroke([(0, 40), (256, 110), (512, 128), (768, 110), (1024, 40)], 7, INK)
    for i in range(9):
        x = 70 + i * 112
        y = 66 + 58 * math.sin(math.pi * (i + 0.5) / 9)
        img.tri((x - 44, y), (x + 44, y + 6), (x, y + 92), flags[i % len(flags)])
    # counter
    img.rect(0, 800, W, H, COUNTER)
    img.rect(0, 784, W, 812, COUNTER_TOP)
    for x in range(120, W, 240):
        img.rect(x, 850, x + 8, 990, (100, 66, 44))

    # ---- the cake, left of frame, one pawprint pressed into it ----
    cake_x, cake_base = 330, 788
    img.ellipse(cake_x, cake_base, 286, 46, PLATE_RIM)       # plate
    img.ellipse(cake_x, cake_base - 8, 262, 40, PLATE)
    img.rect(cake_x - 228, 560, cake_x + 228, cake_base - 16, SPONGE)
    img.rect(cake_x - 228, 648, cake_x + 228, 684, ICING)    # filling stripe
    img.ellipse(cake_x, cake_base - 16, 228, 42, SPONGE)
    img.ellipse(cake_x, 560, 228, 52, ICING)                 # frosted top
    # icing drips down the sides
    for dx, length in ((-210, 70), (-150, 44), (-84, 82), (-16, 50),
                       (52, 76), (120, 46), (184, 68), (222, 40)):
        img.rect(cake_x + dx - 17, 566, cake_x + dx + 17, 566 + length, ICING)
        img.disc(cake_x + dx, 566 + length, 17, ICING)
    img.rect(cake_x - 228, 540, cake_x + 228, 572, ICING)
    # THE pawprint, pressed deep into the top, icing squeezed up around it
    icing_paw(img, cake_x + 58, 548, 1.55, ICING_DARK)
    icing_paw(img, cake_x + 58, 540, 1.3, (244, 200, 120))
    # cherries and candles, one candle knocked flat
    for dx in (-176, -104, 168):
        img.disc(cake_x + dx, 532, 26, CHERRY)
        img.disc(cake_x + dx - 8, 522, 8, (255, 170, 180))
        img.stroke([(cake_x + dx, 510), (cake_x + dx + 14, 486)], 6, (90, 60, 40))
    candle(img, cake_x - 140, 428)
    candle(img, cake_x + 150, 428)
    img.rect(cake_x - 196, 520, cake_x - 104, 544, CANDLE)   # fallen candle
    img.rect(cake_x - 164, 520, cake_x - 148, 544, CREAM)
    # icing smears on the counter leading away from the cake
    icing_paw(img, 640, 846, 0.8, ICING)
    icing_paw(img, 726, 892, 0.8, ICING)

    # ---- the suspect: grey cat in profile, facing firmly away ----
    cx, ground = 838, 800
    img.stroke([(cx + 92, ground - 36), (cx + 168, ground - 70),
                (cx + 178, ground - 196), (cx + 128, ground - 268)], 48, GREY)
    img.disc(cx + 128, ground - 268, 25, GREY_DARK)
    img.ellipse(cx + 66, ground - 58, 84, 62, GREY_DARK)     # haunch
    img.ellipse(cx, ground - 196, 112, 168, GREY)            # body
    img.ellipse(cx - 34, ground - 160, 58, 112, GREY_LIGHT)  # chest
    for dy in (-300, -258, -216):                            # back stripes
        img.stroke([(cx + 96, ground + dy), (cx + 58, ground + dy + 18)], 16, GREY_DARK)
    img.rect(cx - 84, ground - 200, cx - 34, ground - 18, GREY)   # front leg
    img.ellipse(cx - 59, ground - 14, 42, 20, GREY_LIGHT)
    img.ellipse(cx - 59, ground - 16, 30, 14, ICING)              # icing on the paw
    # head turned away from the cake, chin up, whistling
    hx, hy = cx - 18, ground - 452
    img.tri((hx - 96, hy - 52), (hx - 78, hy - 168), (hx - 16, hy - 96), GREY)
    img.tri((hx + 96, hy - 52), (hx + 78, hy - 168), (hx + 16, hy - 96), GREY)
    img.tri((hx - 80, hy - 72), (hx - 70, hy - 134), (hx - 38, hy - 94), PINK)
    img.tri((hx + 80, hy - 72), (hx + 70, hy - 134), (hx + 38, hy - 94), PINK)
    img.disc(hx, hy, 118, GREY)
    img.ellipse(hx + 52, hy + 44, 66, 54, GREY_LIGHT)        # muzzle pushed right
    for dx in (-40, 4, 48):
        img.stroke([(hx + dx, hy - 112), (hx + dx, hy - 76)], 13, GREY_DARK)
    # eyes shut, looking nowhere near the cake
    img.stroke([(hx - 78, hy - 6), (hx - 50, hy - 28), (hx - 22, hy - 6)], 11, INK)
    img.stroke([(hx + 34, hy - 10), (hx + 62, hy - 32), (hx + 90, hy - 10)], 11, INK)
    # nose and mouth at the far right edge of the face: whistling an alibi
    img.tri((hx + 104, hy + 26), (hx + 132, hy + 40), (hx + 104, hy + 56), PINK)
    img.disc(hx + 108, hy + 72, 13, INK)                     # pursed whistle mouth
    img.disc(hx + 108, hy + 72, 6, (120, 60, 70))
    # musical notes drifting from the whistle
    for nx, ny, s in ((hx + 152, hy - 34, 0.9), (hx + 118, hy - 116, 0.72)):
        img.ellipse(nx, ny, 17 * s, 13 * s, INK)
        img.rect(nx + 13 * s, ny - 58 * s, nx + 20 * s, ny, INK)
        img.poly([(nx + 13 * s, ny - 58 * s), (nx + 44 * s, ny - 46 * s),
                  (nx + 44 * s, ny - 24 * s), (nx + 13 * s, ny - 36 * s)], INK)
    # whiskers, every one of them frosted pink
    for dy in (34, 56, 78):
        img.stroke([(hx + 62, hy + dy), (hx + 178, hy + dy - 18)], 9, ICING)
        img.stroke([(hx - 52, hy + dy), (hx - 158, hy + dy - 10)], 6, GREY_LIGHT)
    # icing all over the nose bridge and one cheek
    img.ellipse(hx + 92, hy + 24, 20, 13, ICING)
    img.ellipse(hx + 64, hy + 88, 24, 15, ICING)
    img.disc(hx + 44, hy + 92, 13, ICING)
    img.disc(hx - 66, hy + 58, 15, ICING)
    # a cherry sitting on its head like nothing happened
    img.disc(hx - 30, hy - 118, 24, CHERRY)
    img.disc(hx - 38, hy - 128, 7, (255, 170, 180))
    img.stroke([(hx - 30, hy - 140), (hx - 14, hy - 164)], 6, (90, 60, 40))
    return img


def main():
    os.makedirs("/output", exist_ok=True)
    draw().save("/output/entry.png")


if __name__ == "__main__":
    main()
