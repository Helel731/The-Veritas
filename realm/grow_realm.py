#!/usr/bin/env python3
## The Veritas - grows the one realm from a seed and draws its map.
##
## This follows the Codex's "shape of the realm": one continent ringed by sea, the forest at
## its heart around the Threshold, frost to the north with the dark biome beyond it at the far
## northern edge, the desert to the east, the demonic lands in the volcanic south, the jungle in
## the hot, wet south-west, and the heavenly plateaus rising over the western highlands. Every
## biome is one great region grown around its Heart of the Veritas (the desert, where the Veritas
## struck in the Fall, has none).
##
## The map is 512 by 512 cells, each 32 metres across: 16 by 16 kilometres in all, the size the
## realm opens at. It is drawn as pixel art in the realm's own palette.
##
## Run:  python3 grow_realm.py                 grow many seeds, keep the best, draw it
##       python3 grow_realm.py --seed 1234     grow and draw one chosen seed
import argparse
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

N = 512                    # cells across
CELL_M = 32                # metres per cell
HERE = os.path.dirname(os.path.abspath(__file__))

BIOMES = ["water", "forest", "frost", "dark", "desert", "demonic", "jungle", "heavenly"]
B = {name: i for i, name in enumerate(BIOMES)}

# Colours from the realm's palette (reference/palette/palette.py)
GROUND = {
    "forest": ("#4E6B32", "#2F5D34"), "jungle": ("#2E6B2F", "#1F7A3A"),
    "frost": ("#F5F8FA", "#6FA8C9"), "dark": ("#17151A", "#3A3530"),
    "desert": ("#D9A85B", "#B9783C"), "demonic": ("#5A0F0F", "#141012"),
    "heavenly": ("#E8E4DA", "#F6D58E"),
}
SEA, DEEP_SEA, FOAM, SAND = "#1D6F8C", "#0B2E4A", "#F1F7F9", "#E3C88E"
LAVA, RIVER = "#FF9F1C", "#4FD1C5"
HEART = {"forest": "#3FA34D", "jungle": "#2E8B57", "frost": "#4A90E2", "dark": "#0D0B10",
           "demonic": "#D7263D", "heavenly": "#F4E9C1", "water": "#4FD1C5"}
GOLD = "#DBA83D"


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


def value_noise(rng, size, cells):
    """Smooth noise: a coarse grid of random values, smoothly enlarged."""
    g = rng.random((cells + 3, cells + 3))
    x = np.linspace(0, cells, size, endpoint=False)
    xi = x.astype(int)
    xf = x - xi
    xf = xf * xf * (3 - 2 * xf)
    a = g[np.ix_(xi, xi)]
    b = g[np.ix_(xi, xi + 1)]
    c = g[np.ix_(xi + 1, xi)]
    d = g[np.ix_(xi + 1, xi + 1)]
    fx = xf[None, :]
    fy = xf[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, size, base=4, octaves=6):
    s, amp, tot = np.zeros((size, size)), 1.0, 0.0
    for o in range(octaves):
        s += amp * value_noise(rng, size, base * 2 ** o)
        tot += amp
        amp *= 0.5
    return s / tot


def grow(seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N]
    cx = cy = (N - 1) / 2
    dx, dy = (x - cx) / (N / 2), (y - cy) / (N / 2)        # -1..1, north is up (y small)
    r = np.hypot(dx, dy)
    # compass angle: 0 = north, 90 = east, 180 = south, 270 = west
    ang = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360

    # --- the continent: a rounded land with a ragged coast, the sea all round
    coast = fbm(rng, N, 2, 7)
    coast = (coast - coast.mean()) / coast.std()
    bays = fbm(rng, N, 5, 4)
    bays = (bays - bays.mean()) / bays.std()
    landness = 1 - r * 1.25 + coast * 0.13 + bays * 0.05
    land = landness > 0
    # islands scattered in the sea ring
    isl = fbm(rng, N, 12, 4)
    islands = (~land) & (isl > 0.72) & (r < 0.98)
    land = land | islands
    land = ndimage.binary_opening(land, iterations=1)

    # --- height: rolling land, a mountain spine in the west highlands, a volcano in the south
    h = fbm(rng, N, 4, 6)
    ridge = 1 - np.abs(fbm(rng, N, 6, 5) * 2 - 1)
    west = np.exp(-((ang - 270 + 180) % 360 - 180) ** 2 / (2 * 38 ** 2))   # weight towards west
    h = h * 0.6 + ridge ** 3 * 0.55 * (0.35 + west) * np.clip((r - 0.12) / 0.3, 0, 1)
    south = np.exp(-((ang - 180 + 180) % 360 - 180) ** 2 / (2 * 30 ** 2))
    volcano_r = np.hypot(dx - 0.0, dy - 0.55)
    h += np.exp(-volcano_r ** 2 / 0.006) * 0.6
    h = h + np.clip(landness, 0, None) * 0.35
    h = np.where(land, h, -1)

    # --- biomes, by direction and distance from the heart, their borders warped by noise
    def unit(n):                                   # noise rescaled to a mean of 0 and a spread of 1
        return (n - n.mean()) / n.std()
    warp = unit(fbm(rng, N, 3, 5)) * 16             # borders wander by about 16 degrees

    a = (ang + warp) % 360
    rr = r + unit(fbm(rng, N, 4, 5)) * 0.075
    biome = np.full((N, N), B["water"], dtype=np.uint8)
    sector = np.select(
        [(a >= 300) | (a < 60), (a >= 60) & (a < 140), (a >= 140) & (a < 215), (a >= 215) & (a < 270)],
        [B["frost"], B["desert"], B["demonic"], B["jungle"]], default=B["heavenly"])
    biome[land] = sector[land]
    # the dark biome lies at the far northern rim, beyond the frost
    far_north = ((a >= 320) | (a < 40)) & (rr > 0.66)
    biome[land & far_north] = B["dark"]
    # the forest holds the heart
    biome[land & (rr < 0.36)] = B["forest"]
    # the heavenly plateaus: the western highlands, and the high ground above the mountains
    high = land & (h > np.quantile(h[land], 0.93)) & (rr > 0.3) & (biome != B["demonic"])
    biome[high & (west > 0.35)] = B["heavenly"]

    # keep each biome to its single largest region; lone scraps join their neighbours
    for name in ["forest", "frost", "dark", "desert", "demonic", "jungle", "heavenly"]:
        m = biome == B[name]
        lab, n = ndimage.label(m)
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            keep = 1 + int(np.argmax(sizes))
            scraps = m & (lab != keep)
            biome[scraps] = 255
    # fill scraps from the nearest kept biome
    holes = biome == 255
    if holes.any():
        # scraps on the mainland join the nearest land biome; scraps on islands belong to the water
        lab_all, _ = ndimage.label(land)
        main_id = 1 + int(np.argmax(np.bincount(lab_all[land])[1:]))
        on_main = holes & (lab_all == main_id)
        biome[~land] = B["water"]
        if on_main.any():
            _, (iy, ix) = ndimage.distance_transform_edt(holes | ~land, return_indices=True)
            biome[on_main] = biome[iy[on_main], ix[on_main]]
        biome[holes & ~on_main] = B["water"]
    biome[~land] = B["water"]

    # Rimehold Peak is the realm's highest mountain (the Codex): raise the frost's highest inner
    # point into a great summit, above every other height in the realm
    fm = biome == B["frost"]
    if fm.any():
        inner = ndimage.distance_transform_edt(fm) > 12
        hh = np.where(inner if inner.any() else fm, h, -9)
        py, px = np.unravel_index(np.argmax(hh), hh.shape)
        bump = np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * 14.0 ** 2))
        bump = bump * ndimage.gaussian_filter(fm.astype(float), 3)      # only the frost's own ground rises
        need = h[land].max() * 1.08 - h[py, px]
        h = np.where(land, h + bump * max(need, 0), h)

    # --- the Hearts of the Veritas: one per biome (none in the desert), at the point deepest inside its region
    hearts = {}
    for name in ["forest", "frost", "dark", "demonic", "jungle", "heavenly"]:
        m = biome == B[name]
        if not m.any():
            continue
        dist = ndimage.distance_transform_edt(m)
        if name == "forest":                          # the Root Heart sits off the Threshold
            dist = dist * (np.hypot(x - cx, y - cy) > 40)
        if name == "demonic":                         # the Ember Heart stands apart from the volcano
            dist = dist * (np.hypot(x - cx, y - (cy + 0.55 * N / 2)) > 55)
        py, px = np.unravel_index(np.argmax(dist), dist.shape)
        hearts[name] = (int(px), int(py))
    # the Tide Heart lies on the largest true island (land not joined to the mainland)
    lab, n = ndimage.label(land)
    if n > 1:
        sizes = ndimage.sum(land, lab, range(1, n + 1))
        main = 1 + int(np.argmax(sizes))
        sizes[main - 1] = 0
        k = 1 + int(np.argmax(sizes))
        if sizes[k - 1] > 20:
            m = lab == k
            d = ndimage.distance_transform_edt(m)
            py, px = np.unravel_index(np.argmax(d), d.shape)
            hearts["water"] = (int(px), int(py))
    return dict(seed=seed, land=land, h=h, biome=biome, hearts=hearts, r=r, ang=ang)


def score(w):
    """How well a grown realm fits the Codex: every biome strong, the heart forest, Hearts placed."""
    land = w["land"]
    total = land.sum()
    shares = {n: (w["biome"] == B[n]).sum() / total for n in BIOMES if n != "water"}
    s = 0.0
    s -= sum(abs(v - 1 / 7) for v in shares.values())          # balanced regions
    s -= 2.0 * max(0, 0.05 - min(shares.values()))              # none too small
    c = N // 2
    s += 0.5 if w["biome"][c, c] == B["forest"] else -5         # the Threshold in the forest
    s += 0.1 * len(w["hearts"])
    s -= abs(total / (N * N) - 0.45)                            # a good amount of land
    # each biome's middle should lie in the direction the Codex gives it
    want = {"frost": 0, "dark": 0, "desert": 90, "demonic": 180, "jungle": 235, "heavenly": 285}
    for name, deg in want.items():
        m = w["biome"] == B[name]
        if m.any():
            mean = (np.degrees(np.arctan2(np.sin(np.radians(w["ang"][m])).mean(),
                                          np.cos(np.radians(w["ang"][m])).mean())) + 360) % 360
            err = abs((mean - deg + 180) % 360 - 180)
            s -= err / 180 * (1.5 if name == "dark" else 0.6)
    # the dark biome must lie beyond the frost, at the rim
    m = w["biome"] == B["dark"]
    if m.any():
        s -= max(0, 0.72 - w["r"][m].mean()) * 3
    s += 0.15 * min(len(w["hearts"]), 7)
    return s, shares


def landmarks(w):
    """Place the Codex's great landmarks by the shape of the land."""
    h, biome, land = w["h"], w["biome"], w["land"]
    out = {}
    c = N // 2
    out["The Threshold"] = (c, c)

    def highest(name):
        m = biome == B[name]
        if not m.any():
            return None
        hh = np.where(m, h, -9)                            # the true highest point of that land
        py, px = np.unravel_index(np.argmax(hh), hh.shape)
        return (int(px), int(py))

    out["Rimehold Peak"] = highest("frost")
    out["The Cinder Throat"] = highest("demonic")
    out["The Spires of Morning"] = highest("heavenly")
    # the Maw: the deepest sea far from land
    dist_land = ndimage.distance_transform_edt(~land)
    dist_land[w["r"] > 0.99] = 0
    py, px = np.unravel_index(np.argmax(dist_land), dist_land.shape)
    out["The Maw"] = (int(px), int(py))
    # the Sunken City: deep in the desert
    m = biome == B["desert"]
    if m.any():
        d = ndimage.distance_transform_edt(m)
        py, px = np.unravel_index(np.argmax(d), d.shape)
        out["The Sunken City"] = (int(px), int(py))
    # the Last Lamp: on the dark biome's coast
    m = (biome == B["dark"]) & ndimage.binary_dilation(~land, iterations=2)
    ys, xs = np.nonzero(m)
    if len(xs):
        out["The Last Lamp"] = (int(xs[len(xs) // 2]), int(ys[len(ys) // 2]))
    return out


def finish(w, river_cells=420):
    """Let rain fall on the chosen realm: fill the hollows (lakes), then trace the rivers."""
    import heapq
    land, h = w["land"], w["h"]
    # priority flood from the sea: every land cell gets the lowest level its water can drain at
    filled = np.full((N, N), np.inf)
    done = np.zeros((N, N), bool)
    heap = []
    sea = ~land
    for y_, x_ in np.argwhere(sea & ndimage.binary_dilation(land)):
        filled[y_, x_] = -1
        done[y_, x_] = True
        heapq.heappush(heap, (-1.0, int(y_), int(x_)))
    done[sea] = True
    nbr = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
    while heap:
        v, y_, x_ = heapq.heappop(heap)
        for oy, ox in nbr:
            ny, nx = y_ + oy, x_ + ox
            if 0 <= ny < N and 0 <= nx < N and not done[ny, nx]:
                done[ny, nx] = True
                nv = max(h[ny, nx], v + 1e-6)
                filled[ny, nx] = nv
                heapq.heappush(heap, (nv, ny, nx))
    filled[sea] = -1
    # lakes: hollows the water fills deeply enough to stand in
    depth = np.where(land, filled - h, 0)
    lakes = land & (depth > 0.02)
    lakes = ndimage.binary_opening(lakes, iterations=1)
    lab, n = ndimage.label(lakes)
    if n:
        sizes = ndimage.sum(lakes, lab, range(1, n + 1))
        lakes = np.isin(lab, 1 + np.nonzero(sizes >= 60)[0])
    # each cell sends its water to its lowest neighbour; count how much passes through each
    order = np.argsort(-filled, axis=None)
    acc = np.where(land, 1.0, 0.0).ravel()
    fl = filled.ravel()
    for i in order:
        y_, x_ = divmod(int(i), N)
        if not land[y_, x_]:
            continue
        best, bi = fl[i], -1
        for oy, ox in nbr:
            ny, nx = y_ + oy, x_ + ox
            if 0 <= ny < N and 0 <= nx < N:
                j = ny * N + nx
                if fl[j] < best:
                    best, bi = fl[j], j
        if bi >= 0:
            acc[bi] += acc[i]
    acc = acc.reshape(N, N)
    # the desert and the demonic lands are dry: only great rivers cross them
    dry = (w["biome"] == B["desert"]) | (w["biome"] == B["demonic"])
    rivers = land & ~lakes & (acc > np.where(dry, river_cells * 4, river_cells))
    # the desert's hollows stay dry; the demonic lands' hollows hold lava instead of water
    lava_lakes = lakes & (w["biome"] == B["demonic"])
    lakes = lakes & ~dry
    w.update(filled=filled, lakes=lakes, lava_lakes=lava_lakes, rivers=rivers, flow=acc)

    # The Glimmerfall is "a waterfall over the Root Heart's cavern" (the Codex): find the
    # steepest fall of a sizeable river in the inner forest, and set the Root Heart in the
    # cavern behind it
    yy, xx = np.mgrid[0:N, 0:N]
    c = N // 2
    dc = np.hypot(xx - c, yy - c)
    pad = np.pad(filled, 1, constant_values=np.inf)
    lowest = np.min([pad[1 + oy:1 + oy + N, 1 + ox:1 + ox + N] for oy, ox in
                     ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))], axis=0)
    drop = np.where(rivers, filled - np.minimum(lowest, filled), 0)
    ok = rivers & (w["biome"] == B["forest"]) & (dc > 25) & (dc < 100) & (acc > 600)
    if ok.any():
        score_ = np.where(ok, drop * np.sqrt(acc), -1)
        py, px = np.unravel_index(np.argmax(score_), score_.shape)
        w["hearts"]["forest"] = (int(px), int(py))
        w["glimmerfall"] = (int(px), int(py))
    return w


LANDMARK_ORDER = ["The Threshold", "Rimehold Peak", "The Last Lamp", "The Sunken City",
                  "The Cinder Throat", "The Spires of Morning", "The Maw"]


def terrain_image(w):
    """The bare land and sea as pixel art, one pixel per cell, with no marks on it."""
    land, h, biome, rivers, lakes = w["land"], w["h"], w["biome"], w["rivers"], w["lakes"]
    img = np.zeros((N, N, 3))
    # the sea: shallows near the shore, the deep beyond
    dist = ndimage.distance_transform_edt(~land)
    img[:] = hexrgb(DEEP_SEA)
    img[dist <= 10] = hexrgb(SEA)
    by = np.indices((N, N)).sum(0) % 2 == 0
    img[(dist > 10) & (dist <= 14) & by] = hexrgb(SEA)
    # land, coloured by height in hard steps
    lo, hi = np.quantile(h[land], [0.02, 0.98])
    t = np.clip((np.where(land, h, lo) - lo) / (hi - lo), 0, 1)
    band = np.floor(t * 4) / 4
    for name, (base, alt) in GROUND.items():
        m = land & (biome == B[name])
        col = hexrgb(base) * (1 - band[..., None] * 0.5) + hexrgb(alt) * (band[..., None] * 0.5)
        img[m] = col[m]
    # hill shading, the light from the north-west, in three hard steps
    gy, gx = np.gradient(ndimage.gaussian_filter(np.where(land, h, lo), 1.2))
    shade = -(gx + gy) * 140
    step = np.select([shade > 0.6, shade < -0.6], [1.12, 0.78], 1.0)
    img[land] = img[land] * step[land][:, None]
    # ordered dither along the borders between biomes
    edge = land & (ndimage.maximum_filter(biome, 3) != ndimage.minimum_filter(biome, 3))
    img[edge & by] = img[edge & by] * 0.82
    # beaches and foam
    coast = land & ndimage.binary_dilation(~land, iterations=1)
    img[coast & ~np.isin(biome, [B["frost"], B["dark"], B["demonic"]])] = hexrgb(SAND)
    img[(~land) & ndimage.binary_dilation(land, iterations=1)] = hexrgb(FOAM)
    # lakes and rivers (frozen in the frost, black in the dark biome)
    water = lakes | ndimage.binary_dilation(rivers & (w["flow"] > 2500))  | rivers
    wc = np.where(biome == B["frost"], 0, np.where(biome == B["dark"], 1, 2))
    for k, col in enumerate(["#6FA8C9", "#2A2D33", "#1D6F8C"]):
        img[water & (wc == k)] = hexrgb(col)
    # lava in the demonic high ground
    lava = land & (biome == B["demonic"]) & ((t > 0.78) | w["lava_lakes"])
    img[lava] = hexrgb("#F26B1D")
    img[lava & by] = hexrgb(LAVA)
    return img.clip(0, 255).astype(np.uint8)


def draw(w, marks, path, scale=2):
    img = terrain_image(w)

    # the map, enlarged without smoothing, with a pixel-art panel beside it
    PW = 190                                      # panel width before enlarging
    canvas = Image.new("RGB", (N + PW, N), "#0E0D10")
    canvas.paste(Image.fromarray(img), (0, 0))
    d = ImageDraw.Draw(canvas)

    def diamond(x, y, colour, size=4, outline="#FFFFFF"):
        d.polygon([(x, y - size), (x + size - 1, y), (x, y + size), (x - size + 1, y)], fill=colour, outline=outline)

    for name, pt in w["hearts"].items():
        diamond(pt[0], pt[1], HEART[name])
    for i, name in enumerate(LANDMARK_ORDER):
        pt = marks.get(name)
        if pt is None:
            continue
        x, y = pt
        if name == "The Threshold":
            d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=GOLD)
            d.point((x, y), fill=GOLD)
            continue
        d.rectangle([x - 4, y - 4, x + 4, y + 4], fill="#0E0D10", outline="#E8E2D4")
        d.text((x - 2, y - 5), str(i), fill="#E8E2D4")

    # the panel
    px0, yy = N + 10, 10
    TXT, QUIET = "#E8E2D4", "#8C8578"
    d.text((px0, yy), "THE VERITAS", fill=GOLD); yy += 13
    d.text((px0, yy), "the one realm, seed %d" % w["seed"], fill=QUIET); yy += 11
    d.text((px0, yy), "16 x 16 km, north is up", fill=QUIET); yy += 18
    d.text((px0, yy), "Biomes", fill=TXT); yy += 12
    for name in ["forest", "frost", "dark", "desert", "demonic", "jungle", "heavenly"]:
        d.rectangle([px0, yy + 1, px0 + 8, yy + 8], fill=GROUND[name][0], outline="#3A3A3A")
        d.text((px0 + 14, yy), name.capitalize(), fill=TXT); yy += 12
    d.rectangle([px0, yy + 1, px0 + 8, yy + 8], fill=SEA, outline="#3A3A3A")
    d.text((px0 + 14, yy), "Water (the sea)", fill=TXT); yy += 18
    d.text((px0, yy), "Hearts", fill=TXT); yy += 12
    for name in ["forest", "frost", "dark", "demonic", "jungle", "heavenly", "water"]:
        if name in w["hearts"]:
            diamond(px0 + 4, yy + 5, HEART[name])
            d.text((px0 + 14, yy), name.capitalize(), fill=TXT); yy += 12
    yy += 6
    d.text((px0, yy), "Landmarks", fill=TXT); yy += 12
    d.ellipse([px0, yy + 1, px0 + 8, yy + 9], outline=GOLD)
    d.text((px0 + 14, yy), "The Threshold", fill=TXT); yy += 10
    d.text((px0 + 14, yy), "(his tower above)", fill=QUIET); yy += 13
    for i, name in enumerate(LANDMARK_ORDER[1:], 1):
        if marks.get(name) is not None:
            d.text((px0, yy), "%d" % i, fill=GOLD)
            d.text((px0 + 14, yy), name, fill=TXT); yy += 12
    yy += 6
    d.rectangle([px0, yy + 3, px0 + 8, yy + 5], fill="#1D6F8C")
    d.text((px0 + 14, yy), "Rivers and lakes", fill=TXT); yy += 12
    d.rectangle([px0, yy + 1, px0 + 8, yy + 8], fill=LAVA)
    d.text((px0 + 14, yy), "Lava", fill=TXT)
    canvas.resize(((N + PW) * scale, N * scale), Image.NEAREST).save(path)


def summary(w, marks, shares, path):
    km = lambda p: None if p is None else [round(p[0] * CELL_M / 1000, 2), round(p[1] * CELL_M / 1000, 2)]
    data = {
        "seed": w["seed"],
        "size_km": N * CELL_M / 1000,
        "land_share": round(float(w["land"].mean()), 3),
        "biome_shares_of_land": {k: round(float(v), 3) for k, v in shares.items()},
        "hearts_km": {k: km(v) for k, v in w["hearts"].items()},
        "landmarks_km": {k: km(v) for k, v in marks.items()},
    }
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int)
    ap.add_argument("--tries", type=int, default=40)
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    seeds = [a.seed] if a.seed is not None else list(range(1, a.tries + 1))
    best = None
    for s in seeds:
        w = grow(s)
        sc, shares = score(w)
        print("seed %4d  score %.3f" % (s, sc), file=__import__("sys").stderr)
        if best is None or sc > best[0]:
            best = (sc, w, shares)
    sc, w, shares = best
    w = finish(w)
    marks = landmarks(w)
    draw(w, marks, os.path.join(a.out, "realm_map.png"))
    print(json.dumps(summary(w, marks, shares, os.path.join(a.out, "realm.json")), indent=2))
