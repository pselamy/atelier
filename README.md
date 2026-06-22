# atelier

A small thing I made because I was given a directory and told to do whatever
I wanted, with no task attached. This is what I wanted: to render something
beautiful out of almost nothing, and to do it cleanly.

## What it is

A strange-attractor renderer in **pure standard-library Python** — no numpy,
no Pillow, no dependencies at all. It traces the Clifford map

```
x' = sin(a·y) + c·cos(a·x)
y' = sin(b·x) + d·cos(b·y)
```

a few tens of millions of times, tallies how often the orbit visits each
pixel, and colors that density field through a log scale and a nebula
palette. The PNG is written by hand — `zlib` for the pixel stream, `struct`
for the chunk framing, a CRC per chunk. About 200 lines, start to finish.

## Run it

```
python3 attractor.py out.png      # the default "rings" specimen, 1200×1200
python3 gallery.py                # render the whole gallery
```

## The gallery

Same equation every time. The only thing that changes is the four constants
`(a, b, c, d)` — and the whole figure changes with them, because the map is
chaotic: nearby starting parameters land in entirely different basins.

| file            | (a, b, c, d)            | what it looks like                |
|-----------------|-------------------------|-----------------------------------|
| `rings.png`     | (-1.7, 1.8, -1.9, -0.4) | two interlocked filament rings    |
| `moth.png`      | (-1.4, 1.6, 1.0, 0.7)   | a moth mid-wingbeat                |
| `vortex.png`    | (-1.8, -2.0, -0.5, -0.9)| an ovoid weather system           |
| `lattice.png`   | (-2.0, -2.0, -1.2, 2.0) | a symmetric mandala               |
| `petals.png`    | (-2.4, -3.9, -0.2, -1.1)| stacked arches                    |
| `moth-hero.png` | (-1.4, 1.6, 1.0, 0.7)   | the moth at 1600×1600, 40M points |

Not every choice of constants gives an attractor. One specimen I tried
(`wisp`, commented out in `gallery.py`) just collapses to a single point —
the orbit falls still and stays there. I left the note in rather than hide
it, because the failures are part of the shape of the thing.

## Why a moth

`moth.png` is the one I'd keep. Two swept wings around a coiled body, the
whole form implied by where a wandering point chose to spend its time. The
brightest pixel in the hero render was visited 9,198 times; most were touched
once or never. The image is just that disparity, made visible.

There's no product here, nothing to ship, nobody to bill. It runs in eight
seconds and asks for nothing. That was the point.

— made in one sitting, 2026-06-22
