#!/usr/bin/env python3
"""The Veritas - the bark of the forest's trees, generated from code (no photo used).

Old, deeply furrowed bark: thick vertical plates broken into blocks, deep dark fissures
between them, pale stringy wood showing in the furrows, olive lichen on the plates, pits,
and the odd knot. Seamless in both directions; the plates run along the image's height,
which is the height of the trunk in the game.
Writes:
  bark.png        the colour (with baked relief: lit edges, shaded furrows)
  bark_norm.png   the surface normals (RGB) and height (alpha), for the relief shader

usage: make_bark.py <out dir> [size]
"""
import os
import sys

import numpy as np
from PIL import Image


def tileable_noise(n, fx, fy, octaves, rng, persistence=0.5):
    out = np.zeros((n, n))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        gx, gy = fx * 2 ** o, fy * 2 ** o
        grid = rng.random((gy, gx))
        cy = np.linspace(0, gy, n, endpoint=False)
        cx = np.linspace(0, gx, n, endpoint=False)
        y0 = np.floor(cy).astype(int)
        x0 = np.floor(cx).astype(int)
        ty = cy - y0
        tx = cx - x0
        ty = ty * ty * (3 - 2 * ty)
        tx = tx * tx * (3 - 2 * tx)
        y1 = (y0 + 1) % gy
        x1 = (x0 + 1) % gx
        a = grid[np.ix_(y0, x0)]
        b = grid[np.ix_(y0, x1)]
        c = grid[np.ix_(y1, x0)]
        d = grid[np.ix_(y1, x1)]
        top = a + (b - a) * tx[None, :]
        bot = c + (d - c) * tx[None, :]
        out += amp * (top + (bot - top) * ty[:, None])
        total += amp
        amp *= persistence
    return out / total


def main(out_dir, n=256):
    rng = np.random.default_rng(2024)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)

    # wobble the plate edges so nothing is ruler-straight
    wob = (tileable_noise(n, 4, 8, 3, rng) - 0.5) * 9.0
    xw = (xx + wob) % n

    ragged = tileable_noise(n, 24, 24, 2, rng)
    h = np.zeros((n, n))
    plate_id = np.zeros((n, n))
    # split the width into vertical plates (they wrap around the edge)
    widths = []
    while sum(widths) < n - 12:
        widths.append(int(rng.integers(9, 24)))
    widths.append(n - sum(widths))
    x0 = rng.random() * n
    pid = 0
    for w in widths:
        # each plate column is broken into blocks along its length
        lengths = []
        while sum(lengths) < n - 16:
            lengths.append(int(rng.integers(14, 56)))
        lengths.append(n - sum(lengths))
        y0 = rng.random() * n
        u = (xw - x0) % n
        in_col = u < w
        for ln in lengths:
            v = (yy - y0) % n
            in_blk = in_col & (v < ln)
            if in_blk.any():
                height = 0.35 + 0.65 * rng.random()
                tilt = (rng.random() - 0.5) * 0.5           # some plates lean out
                gap = 1.5 + 2.5 * rng.random()              # the furrow on each side
                eu = np.minimum(u, w - u) - gap             # distance to the plate's sides
                ev = np.minimum(v, ln - v) - 1.0 - 3.0 * ragged   # ... and to its broken ends
                across = np.clip(1 - ((2 * u / w) - 1) ** 2, 0, 1) ** 0.35    # rounded, not flat
                shape = np.clip(eu / 3.0, 0, 1) ** 0.7 * np.clip(ev / 5.0, 0, 1) ** 0.6 * across
                hb = height * shape * (1 + tilt * (v / ln - 0.5))
                h = np.where(in_blk, hb, h)
                plate_id = np.where(in_blk, pid, plate_id)
                pid += 1
            y0 += ln
        x0 += w

    # surface roughness, pits and long vertical fibres
    rough = tileable_noise(n, 16, 16, 3, rng)
    fibres = tileable_noise(n, 64, 4, 2, rng)
    pits = tileable_noise(n, 48, 48, 1, rng)
    lumps = tileable_noise(n, 10, 6, 3, rng)
    h = h * (0.7 + 0.45 * rough) * (0.75 + 0.5 * lumps) + 0.05 * fibres
    h -= np.clip(0.75 - pits, 0, 1) * 0.35 * (h > 0.2)      # little holes in the plates

    # two knots: round swellings with rings
    for _ in range(2):
        cx, cy, r = rng.random() * n, rng.random() * n, 14 + rng.random() * 8
        dx = (xx - cx + n / 2) % n - n / 2
        dy = ((yy - cy + n / 2) % n - n / 2) * 0.8
        d = np.sqrt(dx * dx + dy * dy) / r
        knot = np.clip(1 - d, 0, 1) ** 0.7 * (0.85 + 0.15 * np.cos(d * 18))
        h = np.maximum(h, knot * 0.95)

    # normals and ambient occlusion
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * 6.0
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * 6.0
    nrm = np.dstack([-gx, -gy, np.ones_like(h)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)

    def blur(a, r):
        k = np.zeros_like(a)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                k += np.roll(np.roll(a, dy, 0), dx, 1)
        return k / (2 * r + 1) ** 2
    ao = np.clip(1.0 - (blur(h, 4) - h) * 2.2, 0.15, 1.0)

    # colour (sRGB values, converted to linear for shading)
    lin = lambda c: np.array(c) ** 2.2
    plate_col = lin((0.36, 0.33, 0.27))     # weathered grey-brown plates
    dark_col = lin((0.10, 0.075, 0.06))     # the furrows
    wood_col = lin((0.62, 0.52, 0.34))      # pale stringy wood showing in the furrows
    lichen_col = lin((0.33, 0.35, 0.22))    # olive lichen
    rust_col = lin((0.40, 0.29, 0.24))      # reddish, freshly bared bark

    per_plate = np.random.default_rng(7).random(int(plate_id.max()) + 1)
    pv = per_plate[plate_id.astype(int)]
    col = plate_col * (0.8 + 0.4 * rough[..., None])
    col = np.where((pv > 0.86)[..., None], rust_col * (0.85 + 0.3 * rough[..., None]), col)
    lichen = np.clip((tileable_noise(n, 6, 6, 3, rng) - 0.55) * 4, 0, 1) * (h > 0.35)
    col = col * (1 - lichen[..., None] * 0.7) + lichen_col * lichen[..., None] * 0.7
    furrow = np.clip((0.32 - h) / 0.3, 0, 1)
    wood = np.clip(furrow * 1.6, 0, 1) * np.clip((fibres - 0.4) * 3, 0, 1) * np.clip((rough - 0.35) * 3, 0, 1)
    wood = np.maximum(wood, (pv > 0.93) * np.clip((fibres - 0.35) * 2.5, 0, 1) * 0.9)   # a few torn plates
    col = col * (1 - furrow[..., None]) + dark_col * furrow[..., None]
    col = col * (1 - wood[..., None] * 0.6) + wood_col * wood[..., None] * 0.6

    light = np.array([-0.5, -0.6, 0.62])
    light /= np.linalg.norm(light)
    diffuse = np.clip(nrm @ light, 0, 1)
    col *= (0.5 + 0.7 * diffuse)[..., None] * ao[..., None]
    col *= 1.25

    os.makedirs(out_dir, exist_ok=True)
    rgb = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    Image.fromarray(rgb, "RGB").save(os.path.join(out_dir, "bark.png"))
    hn = (h - h.min()) / (h.max() - h.min())
    nm = ((nrm * 0.5 + 0.5) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([nm, (hn * 255).astype(np.uint8)]), "RGBA").save(os.path.join(out_dir, "bark_norm.png"))
    print("wrote bark.png and bark_norm.png into", out_dir)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 256)
