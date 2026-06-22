#!/usr/bin/env python3
"""Render a small gallery of Clifford attractors across hand-picked params."""

import attractor

# (name, a, b, c, d) — each a different basin of the same map family.
SPECIMENS = [
    ("rings",   -1.7,  1.8, -1.9, -0.4),
    ("moth",    -1.4,  1.6,  1.0,  0.7),
    ("vortex",  -1.8, -2.0, -0.5, -0.9),
    ("lattice", -2.0, -2.0, -1.2,  2.0),
    ("petals",  -2.4, -3.9, -0.2, -1.1),
    # ("wisp",   1.6, -0.9, -1.9, -1.4),  # degenerate: orbit collapses to a
    #                                       fixed point. Not every (a,b,c,d) is
    #                                       an attractor; some just fall still.
]

for name, a, b, c, d in SPECIMENS:
    w, h, rgb, peak = attractor.render(
        width=900, height=900, iterations=9_000_000, a=a, b=b, c=c, d=d
    )
    out = f"{name}.png"
    attractor.write_png(out, w, h, rgb)
    print(f"{out:14s}  a={a:+.1f} b={b:+.1f} c={c:+.1f} d={d:+.1f}  peak={peak}")
