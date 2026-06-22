#!/usr/bin/env python3
"""
attractor.py — a strange-attractor renderer in pure standard-library Python.

No numpy, no Pillow. Just math, an array of integers for a density field,
and a hand-rolled PNG encoder built on zlib. The whole image is a single
dynamical system traced a few million times and colored by how often each
pixel was visited.

The map is the Clifford attractor:

    x' = sin(a*y) + c*cos(a*x)
    y' = sin(b*x) + d*cos(b*y)

Tiny changes in (a, b, c, d) produce wildly different shapes. The four
constants below were chosen by hand because the figure they trace is
pretty. That is the only reason. There is no task here.

Usage:
    python3 attractor.py [out.png]
"""

import math
import struct
import sys
import zlib


# ---------------------------------------------------------------------------
# PNG encoder. A PNG is a signature followed by typed chunks; each chunk is
# length + 4-byte type + data + CRC32(type+data). For a truecolor image we
# need exactly three: IHDR (header), IDAT (zlib-compressed scanlines), IEND.
# Each scanline is prefixed with a filter byte (0 = "None") before deflate.
# ---------------------------------------------------------------------------

def _chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def write_png(path: str, width: int, height: int, rgb: bytearray) -> None:
    """rgb is a flat bytearray of length width*height*3, row-major."""
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit RGB

    # Prefix every scanline with a 0 filter byte.
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    idat = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as f:
        f.write(sig)
        f.write(_chunk(b"IHDR", ihdr))
        f.write(_chunk(b"IDAT", idat))
        f.write(_chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Palette. A handful of color stops; we interpolate between them along a
# normalized density t in [0, 1]. This one runs from deep space through
# indigo and magenta to a hot, near-white core — a nebula seen edge on.
# ---------------------------------------------------------------------------

_STOPS = [
    (0.00, (4, 6, 18)),       # near-black blue
    (0.30, (28, 22, 84)),     # indigo
    (0.55, (118, 38, 152)),   # violet
    (0.78, (224, 78, 122)),   # magenta-rose
    (0.92, (255, 168, 96)),   # amber
    (1.00, (255, 248, 222)),  # warm white core
]


def palette(t: float) -> tuple:
    if t <= 0.0:
        return _STOPS[0][1]
    if t >= 1.0:
        return _STOPS[-1][1]
    for i in range(1, len(_STOPS)):
        t0, c0 = _STOPS[i - 1]
        t1, c1 = _STOPS[i]
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            # smoothstep for gentler banding
            f = f * f * (3 - 2 * f)
            return (
                int(c0[0] + (c1[0] - c0[0]) * f),
                int(c0[1] + (c1[1] - c0[1]) * f),
                int(c0[2] + (c1[2] - c0[2]) * f),
            )
    return _STOPS[-1][1]


# ---------------------------------------------------------------------------
# The render.
# ---------------------------------------------------------------------------

def render(width=1200, height=1200, iterations=14_000_000,
           a=-1.7, b=1.8, c=-1.9, d=-0.4):
    counts = [0] * (width * height)

    # The attractor lives roughly in [-(|c|+1), |c|+1] x [-(|d|+1), |d|+1];
    # use a symmetric window with a little margin so nothing clips.
    span = max(abs(c), abs(d)) + 1.15
    scale_x = (width - 1) / (2 * span)
    scale_y = (height - 1) / (2 * span)

    sin, cos = math.sin, math.cos
    x = y = 0.0

    # Let the orbit settle onto the attractor before we start recording.
    for _ in range(1000):
        x, y = sin(a * y) + c * cos(a * x), sin(b * x) + d * cos(b * y)

    peak = 0
    for _ in range(iterations):
        x, y = sin(a * y) + c * cos(a * x), sin(b * x) + d * cos(b * y)
        px = int((x + span) * scale_x)
        py = int((y + span) * scale_y)
        if 0 <= px < width and 0 <= py < height:
            idx = py * width + px
            v = counts[idx] + 1
            counts[idx] = v
            if v > peak:
                peak = v

    # Log scaling: real attractor density spans many orders of magnitude,
    # so a linear map would show only the brightest filament. log brings
    # the faint outer structure back into view.
    inv = 1.0 / math.log1p(peak) if peak else 0.0
    rgb = bytearray(width * height * 3)
    for i, ct in enumerate(counts):
        if ct:
            t = math.log1p(ct) * inv
            r, g, bl = palette(t)
            j = i * 3
            rgb[j] = r
            rgb[j + 1] = g
            rgb[j + 2] = bl
        else:
            j = i * 3
            rgb[j] = _STOPS[0][1][0]
            rgb[j + 1] = _STOPS[0][1][1]
            rgb[j + 2] = _STOPS[0][1][2]

    return width, height, rgb, peak


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "attractor.png"
    w, h, rgb, peak = render()
    write_png(out, w, h, rgb)
    print(f"wrote {out}  ({w}x{h}, peak density {peak} hits/pixel)")


if __name__ == "__main__":
    main()
