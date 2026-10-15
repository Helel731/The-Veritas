#!/usr/bin/env python3
"""The Veritas - the black marble of the Dark Obelisk, generated from code (no photo used).

Deep blue-black stone, cloudy in its depths, crossed by veins:
  - a few long main veins, bright silver-white, wandering and forking
  - a web of fine hairline cracks between them, fainter and blue-grey
  - pale, cloudy blooms where the main veins thicken
Seamless in both directions.
Writes:
  obelisk_black.png        the colour
  obelisk_black_norm.png   the surface (veins sit a hair lower than the polished stone)

usage: make_marble.py <out dir> [size]
"""
import os
import sys

import numpy as np
from PIL import Image


class Periodic:
    """Value noise that repeats every `period` grid cells, readable at any point."""

    def __init__(self, px, py, rng):
        self.px, self.py = px, py
        self.g = rng.random((py, px))

    def __call__(self, x, y):
        xi = np.floor(x).astype(int)
        yi = np.floor(y).astype(int)
        tx = x - xi
        ty = y - yi
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        x0, x1 = xi % self.px, (xi + 1) % self.px
        y0, y1 = yi % self.py, (yi + 1) % self.py
        g = self.g
        a = g[y0, x0] + (g[y0, x1] - g[y0, x0]) * tx
        b = g[y1, x0] + (g[y1, x1] - g[y1, x0]) * tx
        return a + (b - a) * ty


def fbm(u, v, fx, fy, octaves, rng):
    """Fractal noise over the unit square (u, v in 0..1), seamless; fx, fy = grid cells."""
    total, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        gx, gy = fx * 2 ** o, fy * 2 ** o
        n = Periodic(gx, gy, rng)
        total = total + amp * n(u * gx, v * gy)
        norm += amp
        amp *= 0.5
    return total / norm


def cracks(u, v, cells, warp, width_px, rng, warp_f=4, stretch=1):
    """Marble veins as a network of cracks: the borders between irregular cells (Voronoi),
    bent by noise. Seamless, an even thickness in pixels, branching where cells meet."""
    size = u.shape[0]
    wu = fbm(u, v, warp_f, warp_f, 4, rng) - 0.5
    wv = fbm(u + 0.5, v, warp_f, warp_f, 4, rng) - 0.5
    # stretch > 1: cells long in one direction, sheared by a whole tile so they lie
    # diagonally (still seamless) - long cracks instead of a honeycomb
    cy_n = cells * stretch
    x = ((u + v + wu * warp) % 1.0) * cells
    y = ((v + wv * warp) % 1.0) * cy_n
    pts = rng.random((cy_n, cells, 2))
    xi = np.floor(x).astype(int)
    yi = np.floor(y).astype(int)
    f1 = np.full(x.shape, 9.0)
    f2 = np.full(x.shape, 9.0)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx = xi + dx
            cy = yi + dy
            p = pts[cy % cy_n, cx % cells]
            d = np.sqrt((cx + p[..., 0] - x) ** 2 + (cy + p[..., 1] - y) ** 2)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    edge = (f2 - f1) * 0.5 * size / (cells * stretch)   # distance to the crack, in pixels
    return np.exp(-(edge / width_px) ** 2)


STONE = 0.368  # brightness of the black stone (shows 55% darker than the first version)
VEINS = 1.55   # strength of the white veins (1.55 = 55% whiter than the first version)


def main(out_dir, size=512):
    rng = np.random.default_rng(6661)
    yy, xx = np.mgrid[0:size, 0:size]
    u = xx / size
    v = yy / size

    def mask(f, lo):   # only some stretches of each crack network show
        return np.clip((fbm(u, v, f, f, 3, rng) - lo) * 3.0, 0, 1)
    main_v = cracks(u, v, 2, 0.12, 0.9, rng, warp_f=8, stretch=3) * mask(2, 0.52)   # long main veins
    branch = cracks(u, v, 4, 0.09, 0.7, rng, warp_f=10, stretch=2) * mask(3, 0.50) * 0.7
    hair1 = cracks(u, v, 9, 0.06, 0.5, rng, warp_f=12, stretch=2) * mask(4, 0.48) * 0.8  # fine cracks
    hair2 = cracks(u, v, 17, 0.05, 0.45, rng, warp_f=12) * mask(6, 0.55) * 0.6
    bloom_mask = fbm(u, v, 6, 6, 4, rng)

    # the stone itself: blue-black, cloudy in its depths
    depth = fbm(u, v, 3, 3, 5, rng)
    base = np.dstack([0.020 + 0.03 * depth, 0.024 + 0.035 * depth, 0.040 + 0.06 * depth]) * STONE

    # pale cloudy blooms along the main veins
    near = np.clip(main_v * 2.0, 0, 1)
    kernel = 6
    blur = np.zeros_like(near)
    for dy in range(-kernel, kernel + 1, 2):
        for dx in range(-kernel, kernel + 1, 2):
            blur += np.roll(np.roll(near, dy, 0), dx, 1)
    blur /= blur.max()
    bloom = np.clip(blur * 1.6 - 0.2, 0, 1) * np.clip((bloom_mask - 0.55) * 3.0, 0, 1)

    silver = np.array([0.80, 0.84, 0.92]) * (1 - (VEINS - 1)) + np.array([1.0, 1.0, 1.0]) * (VEINS - 1)   # whiter
    bluegrey = np.array([0.30, 0.38, 0.52])
    col = base
    col = col + bluegrey * (bloom * 0.25)[..., None]
    col = col + bluegrey * (np.maximum(hair1, hair2 * 0.8) * 0.55)[..., None]
    col = col + silver * (branch * 0.6 * VEINS)[..., None]
    col = col + silver * (main_v * 0.95 * VEINS)[..., None]
    col = np.clip(col, 0, 1)

    # the veins are cracks filled with softer mineral: a hair lower than the polished face
    vein_all = np.clip(main_v + branch * 0.7 + hair1 * 0.5 + hair2 * 0.4, 0, 1)
    h = 1.0 - vein_all * 0.6
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * 2.0
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * 2.0
    nrm = np.dstack([-gx, -gy, np.ones_like(h)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)

    os.makedirs(out_dir, exist_ok=True)
    rgb = (col ** (1 / 1.25) * 255).astype(np.uint8)    # keep the black deep
    Image.fromarray(rgb, "RGB").save(os.path.join(out_dir, "obelisk_black.png"))
    nm = ((nrm * 0.5 + 0.5) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([nm, (h * 255).astype(np.uint8)]), "RGBA").save(
        os.path.join(out_dir, "obelisk_black_norm.png"))
    print("wrote obelisk_black.png and obelisk_black_norm.png into", out_dir)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 512)
