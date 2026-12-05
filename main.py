"""Draw the Cutest Puppy.

Draws ONE image of a cute puppy, entirely in code (shapes, pixels,
procedural drawing), and writes it to /output/entry.png.

Pure standard library: the grader runs stock python:3.13-slim with
no Pillow, so this file carries its own tiny rasterizer (ellipses,
polygons, thick lines, soft-edge blending) and its own PNG writer
(zlib + struct, filter 0). No network, no extra files, deterministic:
running it twice produces byte-identical output.
"""

import math
import os
import struct
import zlib
from hashlib import sha256

WIDTH = 640
HEIGHT = 480

# Palette.
CREAM = (255, 247, 236)      # background, bottom
PEACH = (255, 227, 200)      # background, top
RUG = (246, 207, 168)        # rug ellipse
FUR = (243, 192, 120)        # golden puppy fur
FUR_DARK = (217, 154, 78)    # floppy ears
FUR_LIGHT = (251, 231, 190)  # muzzle, paws
OUTLINE = (201, 138, 75)     # soft outline
NOSE = (91, 58, 41)          # nose, mouth
EYE = (46, 29, 18)           # eyes
WHITE = (255, 255, 255)
BLUSH = (246, 168, 160)
BOW = (242, 99, 155)
BOW_DARK = (225, 78, 138)
TONGUE = (244, 146, 176)


class Canvas:
    """An RGB framebuffer with feathered shape fills."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)

    def _blend(self, x, y, color, alpha):
        if alpha <= 0.0 or not (0 <= x < self.w and 0 <= y < self.h):
            return
        i = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]
            return
        inv = 1.0 - alpha
        self.px[i] = int(self.px[i] * inv + color[0] * alpha + 0.5)
        self.px[i + 1] = int(self.px[i + 1] * inv + color[1] * alpha + 0.5)
        self.px[i + 2] = int(self.px[i + 2] * inv + color[2] * alpha + 0.5)

    def fill_rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self._blend(x, y, color, alpha)

    def fill_ellipse(self, cx, cy, rx, ry, color, rot_deg=0.0, alpha=1.0):
        """Feathered ellipse; rot_deg rotates it clockwise."""
        rot = math.radians(rot_deg)
        cosr, sinr = math.cos(rot), math.sin(rot)
        # Edge feather of ~1.5 px in normalized units.
        edge = 1.5 / max(rx, ry)
        x0 = int(cx - rx - 3)
        x1 = int(cx + rx + 3)
        y0 = int(cy - ry - 3)
        y1 = int(cy + ry + 3)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            dy = y - cy
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                dx = x - cx
                u = (dx * cosr + dy * sinr) / rx
                v = (-dx * sinr + dy * cosr) / ry
                d = math.sqrt(u * u + v * v)
                if d >= 1.0:
                    continue
                a = alpha if d <= 1.0 - edge else alpha * (1.0 - d) / edge
                self._blend(x, y, color, a)

    def fill_circle(self, cx, cy, r, color, alpha=1.0):
        self.fill_ellipse(cx, cy, r, r, color, alpha=alpha)

    def fill_poly(self, points, color, alpha=1.0):
        """Scanline polygon fill (no feather; small flat shapes)."""
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[j])), min(self.w, int(xs[j + 1]) + 1)):
                    self._blend(x, y, color, alpha)

    def thick_line(self, x0, y0, x1, y1, width, color):
        """A thick line drawn as stamped circles along the segment."""
        length = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(length / max(1.0, width / 2.0)))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.fill_circle(
                x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color
            )

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        """Thick arc; angles in degrees, 0 = east, clockwise (y down)."""
        steps = max(8, int(abs(a1 - a0) / 4))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.thick_line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def _png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    return chunk + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + _png_chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)
    return png


def draw_puppy(c):
    # Background: warm vertical gradient, peach to cream.
    for y in range(c.h):
        t = y / (c.h - 1)
        col = tuple(int(PEACH[i] + (CREAM[i] - PEACH[i]) * t) for i in range(3))
        c.fill_rect(0, y, c.w, y + 1, col)
    # A few soft dots, fixed positions (deterministic).
    for (x, y, r) in [(70, 70, 7), (560, 55, 6), (90, 390, 6), (575, 380, 7),
                      (520, 90, 4), (120, 110, 4), (40, 220, 5), (605, 220, 5)]:
        c.fill_circle(x, y, r, (255, 255, 255), alpha=0.35)
    # Rug under the puppy.
    c.fill_ellipse(320, 472, 305, 92, RUG)

    # Paws, peeking at the bottom.
    c.fill_ellipse(232, 448, 58, 30, FUR_LIGHT)
    c.fill_ellipse(408, 448, 58, 30, FUR_LIGHT)
    for px in (232, 408):
        for dx in (-18, 0, 18):
            c.thick_line(px + dx, 438, px + dx, 462, 3, (217, 167, 95))

    # Floppy ears first, so the head overlaps their inner edge.
    c.fill_ellipse(178, 195, 54, 92, FUR_DARK, rot_deg=26)
    c.fill_ellipse(462, 195, 54, 92, FUR_DARK, rot_deg=-26)
    c.fill_ellipse(192, 205, 30, 58, (232, 184, 120), rot_deg=26)
    c.fill_ellipse(448, 205, 30, 58, (232, 184, 120), rot_deg=-26)

    # Head: soft outline, then fur.
    c.fill_ellipse(320, 238, 158, 138, OUTLINE)
    c.fill_ellipse(320, 238, 150, 130, FUR)
    # Forehead tuft.
    c.fill_circle(300, 112, 15, FUR)
    c.fill_circle(320, 104, 16, FUR)
    c.fill_circle(340, 112, 15, FUR)

    # Pink bow on the right ear.
    c.fill_poly([(438, 96), (470, 78), (470, 118)], BOW)
    c.fill_poly([(482, 96), (450, 78), (450, 118)], BOW)
    c.fill_circle(460, 97, 11, BOW_DARK)
    c.fill_poly([(452, 104), (444, 128), (458, 126)], BOW_DARK)

    # Muzzle.
    c.fill_ellipse(320, 306, 98, 62, FUR_LIGHT)

    # Big round eyes with highlights.
    for ex in (252, 388):
        c.fill_circle(ex, 214, 27, EYE)
        c.fill_circle(ex - 9, 205, 9, WHITE, alpha=0.95)
        c.fill_circle(ex + 8, 223, 4, WHITE, alpha=0.9)
    # Eyebrows.
    c.arc(252, 214, 34, 26, 200, 340, 4, (201, 138, 75))
    c.arc(388, 214, 34, 26, 200, 340, 4, (201, 138, 75))

    # Blush cheeks.
    c.fill_ellipse(206, 296, 26, 15, BLUSH, alpha=0.55)
    c.fill_ellipse(434, 296, 26, 15, BLUSH, alpha=0.55)

    # Nose with a shine.
    c.fill_ellipse(320, 272, 30, 20, NOSE)
    c.fill_ellipse(311, 266, 9, 6, WHITE, alpha=0.85)
    # Philtrum + mouth curves.
    c.thick_line(320, 290, 320, 308, 3, NOSE)
    c.arc(298, 306, 24, 18, 20, 160, 3, NOSE)
    c.arc(342, 306, 24, 18, 20, 160, 3, NOSE)
    # Tongue peeking out.
    c.fill_ellipse(320, 340, 25, 28, TONGUE)
    c.thick_line(320, 326, 320, 358, 2, (214, 110, 140))


def main() -> None:
    canvas = Canvas(WIDTH, HEIGHT)
    draw_puppy(canvas)
    os.makedirs("/output", exist_ok=True)
    png = write_png(canvas, "/output/entry.png")
    # Verify: the file round-trips as the PNG just written.
    with open("/output/entry.png", "rb") as f:
        data = f.read()
    assert data == png, "written PNG differs from the encoded bytes"
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (WIDTH, HEIGHT), f"size {(w, h)} != {(WIDTH, HEIGHT)}"
    assert len(data) > 10000, "PNG suspiciously small for a puppy"
    print(f"entry.png: {len(data)} bytes sha256={sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
