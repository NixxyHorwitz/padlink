"""Render the Pad Link icon to assets/padlink.ico (pure Python, no Pillow).

Shapes are signed-distance functions sampled per pixel, so edges are anti-aliased
at every size. Run:  python tools/make_icon.py
"""

import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "padlink.ico"
SIZES = (256, 64, 48, 32, 16)

BG = (13, 13, 24)
BODY = (28, 26, 48)
ACCENT = (139, 108, 255)
WHITE = (236, 235, 255)
FACE = {"Y": (255, 197, 61), "B": (255, 78, 100), "A": (46, 230, 138), "X": (59, 140, 255)}


def sd_round_rect(px, py, x0, y0, x1, y1, r):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = abs(px - cx) - hx, abs(py - cy) - hy
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r


def sd_circle(px, py, cx, cy, r):
    return math.hypot(px - cx, py - cy) - r


def body(px, py):
    return min(
        sd_round_rect(px, py, 36, 80, 220, 160, 40),
        sd_circle(px, py, 76, 162, 38),
        sd_circle(px, py, 180, 162, 38),
    )


def cover(d, px_size):
    """Coverage of a pixel by the shape d<0, with a 1-pixel AA ramp."""
    return min(1.0, max(0.0, 0.5 - d / px_size))


def blend(dst, src, a):
    return tuple(dst[i] * (1 - a) + src[i] * a for i in range(3))


def render(size):
    s = 256 / size                      # design units per pixel
    rows = []
    for y in range(size):
        row = bytearray([0])            # PNG filter: none
        for x in range(size):
            px, py = (x + 0.5) * s, (y + 0.5) * s
            a_bg = cover(sd_round_rect(px, py, 0, 0, 256, 256, 56), s)
            col = BG
            d = body(px, py)
            col = blend(col, BODY, cover(d, s))
            col = blend(col, ACCENT, cover(abs(d) - max(5, 1.2 * s), s))   # outline
            # d-pad
            plus = min(
                sd_round_rect(px, py, 64, 110, 112, 126, 3),
                sd_round_rect(px, py, 80, 94, 96, 142, 3),
            )
            col = blend(col, WHITE, cover(plus, s))
            # face buttons
            for name, (ox, oy) in {"Y": (0, -19), "B": (19, 0), "A": (0, 19), "X": (-19, 0)}.items():
                col = blend(col, FACE[name], cover(sd_circle(px, py, 172 + ox, 118 + oy, 10), s))
            row += bytes((round(col[0]), round(col[1]), round(col[2]), round(255 * a_bg)))
        rows.append(bytes(row))
    return png(size, b"".join(rows))


def png(size, raw):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main():
    images = [render(n) for n in SIZES]
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for n, data in zip(SIZES, images):
        dim = 0 if n >= 256 else n
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(header + entries + b"".join(images))
    (OUT.parent / "padlink.png").write_bytes(images[0])
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
