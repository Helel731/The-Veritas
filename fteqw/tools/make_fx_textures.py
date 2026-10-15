#!/usr/bin/env python3
"""The Veritas - make the effect textures the shaders use (our own, generated here).

  fx_noise.png    128 x 128, seamless soft cloud noise; brightness and alpha alike.
                  Mist, the shadow-grove haze, cloud banks and the ripples on water.
  fx_streaks.png  64 x 256, seamless vertical streaks: falling water.

usage: make_fx_textures.py <gamedir>     (writes <gamedir>/textures/veritas/)
"""
import os
import sys

import numpy as np
from PIL import Image


def tileable_noise(w, h, octaves, seed, freq=4):
    """Fractal value noise that wraps around at the edges (so it tiles seamlessly)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        fx, fy = freq * 2 ** o, freq * 2 ** o
        grid = rng.random((fy, fx))
        ys = np.linspace(0, fy, h, endpoint=False)
        xs = np.linspace(0, fx, w, endpoint=False)
        y0 = np.floor(ys).astype(int)
        x0 = np.floor(xs).astype(int)
        ty = ys - y0
        tx = xs - x0
        ty = ty * ty * (3 - 2 * ty)
        tx = tx * tx * (3 - 2 * tx)
        y1 = (y0 + 1) % fy
        x1 = (x0 + 1) % fx
        a = grid[np.ix_(y0, x0)]
        b = grid[np.ix_(y0, x1)]
        c = grid[np.ix_(y1, x0)]
        d = grid[np.ix_(y1, x1)]
        top = a + (b - a) * tx[None, :]
        bot = c + (d - c) * tx[None, :]
        out += amp * (top + (bot - top) * ty[:, None])
        total += amp
        amp *= 0.5
    out /= total
    out = (out - out.min()) / (out.max() - out.min())
    return out


def main(gamedir):
    dst = os.path.join(gamedir, "textures", "veritas")
    os.makedirs(dst, exist_ok=True)

    n = tileable_noise(128, 128, 5, seed=7)
    n = np.clip((n - 0.25) / 0.6, 0, 1) ** 1.3          # soft wisps with clear gaps
    v = (n * 255).astype(np.uint8)
    Image.fromarray(np.dstack([v, v, v, v]), "RGBA").save(os.path.join(dst, "fx_noise.png"))

    # streaks: noise stretched along the fall, so the water runs in strands
    s = tileable_noise(64, 256, 4, seed=11, freq=2)
    cols = tileable_noise(64, 1, 4, seed=12, freq=8)[0]
    s = 0.6 * s + 0.4 * np.tile(cols, (256, 1))
    s = np.clip((s - 0.3) / 0.6, 0, 1)
    v = (s * 255).astype(np.uint8)
    Image.fromarray(np.dstack([v, v, v, v]), "RGBA").save(os.path.join(dst, "fx_streaks.png"))
    print("wrote fx_noise.png and fx_streaks.png into", dst)


if __name__ == "__main__":
    main(sys.argv[1])
