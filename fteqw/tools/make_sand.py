#!/usr/bin/env python3
"""The Veritas - the red-orange sand of the Lux Arena, generated from code (no photo used).

Builds a seamless 256 x 256 patch of powdery, clumpy red-orange earth:
  - a height field: fine powder grain, soft drifts, and hundreds of small crumbs and
    clods (rounded lumps, 1-12 pixels across), some sitting on top of others
  - colour from a red-orange palette (measured from a reference photo of the sand the
    look is based on), lighter on the tops of the clods, darker in the hollows
  - baked relief: every clod is lit from one side and shaded on the other, and the
    hollows between them hold shadow, so the ground reads as 3D even without the shader
Writes:
  sand_orange.png        the colour (with the baked relief)
  sand_orange_norm.png   the surface normals (RGB) and height (alpha), used by the
                         veritas_wall shader (#SAND) for lighting that shifts with the light

usage: make_sand.py <out dir> [size]
"""
import os
import sys

import numpy as np
from PIL import Image

# palette: dark hollows -> mid -> light crumb tops (sRGB 0..1, measured from the reference)
PALETTE = [
    (0.00, (0.30, 0.07, 0.025)),
    (0.25, (0.53, 0.19, 0.090)),
    (0.50, (0.67, 0.28, 0.145)),
    (0.75, (0.78, 0.37, 0.205)),
    (1.00, (0.88, 0.47, 0.275)),
]


def tileable_noise(n, freq, octaves, rng, persistence=0.5):
    out = np.zeros((n, n))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        f = freq * 2 ** o
        grid = rng.random((f, f))
        c = np.linspace(0, f, n, endpoint=False)
        i0 = np.floor(c).astype(int)
        t = c - i0
        t = t * t * (3 - 2 * t)
        i1 = (i0 + 1) % f
        a = grid[np.ix_(i0, i0)]
        b = grid[np.ix_(i0, i1)]
        cc = grid[np.ix_(i1, i0)]
        d = grid[np.ix_(i1, i1)]
        top = a + (b - a) * t[None, :]
        bot = cc + (d - cc) * t[None, :]
        out += amp * (top + (bot - top) * t[:, None])
        total += amp
        amp *= persistence
    return out / total


def clods(h, base, count, rmin, rmax, rng, lumpiness, ragged):
    """Rounded lumps on the height field h, wrapping around the edges so the patch tiles."""
    n = h.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(count):
        r = rmin + (rmax - rmin) * rng.random() ** 2.2    # many small, few big
        cx, cy = rng.random() * n, rng.random() * n
        lift = r * (0.5 + 0.45 * rng.random())
        squash = 0.7 + 0.6 * rng.random()
        ang = rng.random() * np.pi
        dx = (xx - cx + n / 2) % n - n / 2
        dy = (yy - cy + n / 2) % n - n / 2
        u = dx * np.cos(ang) + dy * np.sin(ang)
        v = (-dx * np.sin(ang) + dy * np.cos(ang)) * squash
        d2 = (u * u + v * v) / (r * r)
        # ragged outlines: crumbs are broken bits of earth, not beads
        d2 = d2 * (0.8 + 0.45 * ragged)
        inside = d2 < 1
        lump = np.sqrt(np.clip(1 - d2, 0, 1)) * lift * (1 + 0.25 * (lumpiness - 0.5))
        # a clod rests on whatever is already there
        rest = h[inside].mean() if inside.any() else 0.0
        h = np.where(inside, np.maximum(h, rest + lump - lift * 0.15), h)
    return h


def main(out_dir, n=256):
    rng = np.random.default_rng(1337)
    grain = tileable_noise(n, 64, 2, rng)            # powder grain, 1-2 px
    soft = tileable_noise(n, 4, 4, rng)              # gentle drifts across the patch
    bumps = tileable_noise(n, 16, 3, rng)            # small uneven patches

    base = soft * 3.0 + bumps * 1.6 + grain * 0.5
    lumpiness = tileable_noise(n, 32, 2, rng)
    ragged = tileable_noise(n, 48, 2, rng)
    h = base.copy()
    h = clods(h, base, 14, 7.0, 13.0, rng, lumpiness, ragged)    # a few big lumps
    h = clods(h, base, 120, 3.0, 8.0, rng, lumpiness, ragged)    # clods
    h = clods(h, base, 1100, 0.9, 3.5, rng, lumpiness, ragged)   # crumbs
    h = clods(h, base, 2600, 0.7, 2.0, rng, lumpiness, ragged)   # powdery clumps everywhere
    h = h + grain * 0.35

    # normals from the height (wrapping)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nrm = np.dstack([-gx, -gy, np.ones_like(h) * 1.2])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)

    # ambient occlusion: how far a point sits below its surroundings
    def blur(a, r):
        k = np.zeros_like(a)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                k += np.roll(np.roll(a, dy, 0), dx, 1)
        return k / (2 * r + 1) ** 2
    ao = np.clip(1.0 - (blur(h, 3) - h) * 0.22, 0.45, 1.0)

    # colour: palette by height and grain, lit from the upper left, shaded in the hollows
    hn = (h - h.min()) / (h.max() - h.min())
    tone = np.clip(0.3 + 0.55 * hn + 0.22 * (grain - 0.5) + 0.2 * (bumps - 0.5), 0, 1)
    col = np.zeros((n, n, 3))
    pal = [(t, tuple(v ** 2.2 for v in c)) for t, c in PALETTE]   # sRGB -> linear
    for (t0, c0), (t1, c1) in zip(pal, pal[1:]):
        m = (tone >= t0) & (tone <= t1)
        f = ((tone - t0) / (t1 - t0))[..., None]
        col[m] = (np.array(c0) * (1 - f) + np.array(c1) * f)[m]
    light = np.array([-0.55, -0.55, 0.63])
    light /= np.linalg.norm(light)
    diffuse = np.clip(nrm @ light, 0, 1)
    col *= (0.62 + 0.55 * diffuse)[..., None] * ao[..., None] ** 1.2
    col *= 0.96 + 0.08 * grain[..., None]            # fine speckle
    col *= np.array([1.22, 1.30, 1.25])              # sunlit-powder brightness, a touch more orange

    os.makedirs(out_dir, exist_ok=True)
    rgb = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    Image.fromarray(rgb, "RGB").save(os.path.join(out_dir, "sand_orange.png"))
    nm = ((nrm * 0.5 + 0.5) * 255).astype(np.uint8)
    ha = (hn * 255).astype(np.uint8)
    Image.fromarray(np.dstack([nm, ha]), "RGBA").save(os.path.join(out_dir, "sand_orange_norm.png"))
    print("wrote sand_orange.png and sand_orange_norm.png into", out_dir)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 256)
