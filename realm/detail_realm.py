#!/usr/bin/env python3
## The Veritas - fills the grown realm with its details: every named place, cave, ore, ruin and road.
##
## grow_realm.py makes the land itself: coast, height, biomes, rivers, lakes and the Hearts of the Veritas.
## This file lays everything else on top, all of it worked out from the same seed, so the same
## seed always gives the same realm down to the last cave:
##
##   - heights in metres, slopes and cliffs, and a climate (warmth, rain, wind)
##   - woods and plant cover for every biome
##   - all 24 landmarks the Codex names, each placed where the land suits it
##   - names for the rivers, lakes, peaks and islands, in each land's own tongue
##   - cave mouths with their depth (shallows, the deep, the abyss), their ores and their tombs,
##     and the lair of each biome's Lord of the Abyss
##   - surface riches: quarries, clay, salt, sulphur, blackmarrow, groves, herbs, reefs, wrecks
##   - ruins of the Forgotten, and the broken Old Ways that once joined them
##   - beast dens, and the places where monsters walk
##   - good places to settle (the realm has no built towns: every person is a player, so players
##     found every town; these are only the spots where the land invites one)
##
## It writes three maps (the surface, the underground and riches, and the climate) and a
## gazetteer listing every place with its position and details.
##
## Run:  python3 detail_realm.py --seed 40
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

import grow_realm as G
from grow_realm import B, N, CELL_M, hexrgb

LANDS = ["forest", "frost", "dark", "desert", "demonic", "jungle", "heavenly"]
KM = CELL_M / 1000.0


def km(pt):
    return [round(pt[0] * KM, 2), round(pt[1] * KM, 2)]


# ---------------------------------------------------------------- names, in each land's tongue
TONGUE = {
    "forest": (["Ash", "Elder", "Oak", "Bram", "Hazel", "Thorn", "Wil", "Ald", "Briar", "Fern", "Hol",
                "Lin", "Rush", "Sedge", "Wren", "Moss", "Black", "Green", "Hart", "Bryn"],
               ["ford", "wick", "ley", "brook", "hollow", "stead", "combe", "dale", "hurst", "mere",
                "ton", "den", "field", "well"]),
    "frost": (["Rime", "Hvit", "Skar", "Is", "Frey", "Kald", "Snae", "Vint", "Jor", "Brim", "Ulf",
               "Hjal", "Storm", "Grim", "Sigr", "Kol"],
              ["fell", "heim", "gard", "vik", "strand", "by", "holt", "nes", "dal", "fjord"]),
    "dark": (["Mourn", "Grave", "Wan", "Sorrow", "Dusk", "Hollow", "Murk", "Ebon", "Crow", "Lorn",
              "Pale", "Weep", "Ruin", "Night"],
             ["mere", "moor", "fen", "barrow", "reach", "gate", "end", "wold", "hythe", "stone"]),
    "desert": (["Qar", "Zah", "Sab", "Mir", "Kha", "Tam", "Riz", "Dal", "Sur", "Ham", "Jaz", "Nab",
                "Ark", "Bel"],
               ["ad", "um", "ar", "esh", "ira", "oun", "at", "ah", "id", "ul"]),
    "demonic": (["Cin", "Brand", "Scor", "Sul", "Char", "Ember", "Slag", "Ire", "Smoul", "Gehen",
                 "Moloch", "Pyre", "Ash"],
                ["maw", "pit", "forge", "reach", "scar", "rift", "crag", "brand", "fall", "deep"]),
    "jungle": (["Tla", "Xo", "Ixi", "Coa", "Yax", "Itz", "Mal", "Teo", "Quet", "Ochi", "Huit",
                "Na", "Tzu"],
               ["tan", "co", "pan", "lan", "tli", "hua", "mal", "quen", "lotl", "ca"]),
    "heavenly": (["Aur", "Sol", "Cael", "Lum", "Alb", "Seren", "Ciel", "Elys", "Hal", "Vel", "Ari",
                  "Clar", "Lucen"],
                 ["is", "on", "ara", "ine", "el", "ium", "ora", "ence", "ith", "ae"]),
    "water": (["Mar", "Thal", "Cor", "Sal", "Pel", "Nere", "Brine", "Wave", "Skerry", "Tide",
               "Gull", "Kelp", "Shell"],
              ["ey", "holm", "sey", "wick", "mouth", "haven", "rock", "sound", "ness", "ay"]),
}
FEATURE = {
    "lake": {"forest": "{} Mere", "frost": "{} Tarn", "dark": "{} Black Mere", "jungle": "Lake {}",
             "heavenly": "the Mirror of {}", "desert": "{} Pan", "demonic": "{} Pool", "water": "{} Lagoon"},
    "river": {"forest": "the {} Water", "frost": "the {} Run", "dark": "the {} Weeping", "jungle": "the {} River",
              "heavenly": "the {} Fall", "desert": "the {} Wadi", "demonic": "the {} Bleed", "water": "the {}"},
    "peak": {"forest": "{} Tor", "frost": "{} Fell", "dark": "{} Barrow Hill", "jungle": "Mount {}",
             "heavenly": "{} Spire", "desert": "{} Mesa", "demonic": "{} Crag", "water": "{} Head"},
    "island": {k: "{} Isle" for k in TONGUE},
}


class Namer:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed * 7919 + 11)
        self.used = set()

    def word(self, land):
        a, b = TONGUE.get(land, TONGUE["forest"])
        for _ in range(200):
            head, tail = a[self.rng.integers(len(a))], b[self.rng.integers(len(b))]
            w = head + tail
            vowels = "aeiouy"
            clumsy = (tail in head.lower() or head[-1].lower() == tail[0]
                      or (head[-1].lower() in vowels and tail[0] in vowels))
            if not clumsy and w not in self.used:
                self.used.add(w)
                return w
        return w

    def place(self, kind, land):
        return FEATURE[kind].get(land, FEATURE[kind]["forest"]).format(self.word(land))


# ---------------------------------------------------------------- helpers
def scatter(rng, weight, count, spacing, taken=()):
    """Choose up to `count` spots, more often where `weight` is high, at least `spacing` cells apart."""
    ys, xs = np.nonzero(weight > 0)
    if not len(xs):
        return []
    w = weight[ys, xs]
    keys = rng.random(len(w)) ** (1.0 / w)            # weighted random order
    order = np.argsort(-keys)
    out, pts = [], [tuple(p) for p in taken]
    s2 = spacing * spacing
    for i in order:
        x, y = int(xs[i]), int(ys[i])
        if all((x - px) ** 2 + (y - py) ** 2 >= s2 for px, py in pts):
            out.append((x, y))
            pts.append((x, y))
            if len(out) >= count:
                break
    return out


def best(score, mask=None):
    s = np.where(mask, score, -np.inf) if mask is not None else score
    y, x = np.unravel_index(np.argmax(s), s.shape)
    return (int(x), int(y))


def receivers(filled, land):
    """For each land cell, the neighbour its water runs to (as a flat index), or -1."""
    pad = np.pad(filled, 1, constant_values=np.inf)
    best_v = filled.copy()
    rec = np.full((N, N), -1, dtype=np.int64)
    yy, xx = np.mgrid[0:N, 0:N]
    for oy, ox in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        v = pad[1 + oy:1 + oy + N, 1 + ox:1 + ox + N]
        better = v < best_v
        best_v = np.where(better, v, best_v)
        rec = np.where(better, (yy + oy) * N + (xx + ox), rec)
    rec[~land] = -1
    return rec


# ---------------------------------------------------------------- the detail itself
def detail(w):
    seed = w["seed"]
    rng = np.random.default_rng(seed * 104729 + 3)
    namer = Namer(seed)
    land, h, biome = w["land"], w["h"], w["biome"]
    y, x = np.mgrid[0:N, 0:N]
    c = N // 2
    lakes, rivers, flow = w["lakes"], w["rivers"], w["flow"]
    fresh = lakes | rivers
    sea = ~land
    dist_sea = ndimage.distance_transform_edt(land)
    dist_land = ndimage.distance_transform_edt(sea)
    dist_fresh = ndimage.distance_transform_edt(~fresh)

    def land_of(pt):
        return BIOMES_BY_ID[int(biome[pt[1], pt[0]])]

    # --- height in metres: the coast at 0 m, the highest summit at 1,800 m
    lo = np.quantile(h[land], 0.01)
    hi = h[land].max()
    elev = np.where(land, np.clip((h - lo) / (hi - lo), 0, 1) ** 1.35 * 1800, 0)
    elev[land] = np.maximum(elev[land], 2)
    gy, gx = np.gradient(ndimage.gaussian_filter(elev, 0.8))
    slope = np.degrees(np.arctan(np.hypot(gx, gy) / CELL_M))       # degrees
    cliffs = land & (slope > 32)

    # --- climate: warmth falls northwards and with height; rain comes on the west wind
    lat = (y - c) / (N / 2)                                         # -1 north .. +1 south
    warmth = 14 + lat * 9 - elev / 1000 * 6.5
    for name, add in {"desert": 9, "demonic": 14, "jungle": 8, "frost": -14, "dark": -6, "heavenly": -2}.items():
        warmth = np.where(biome == B[name], warmth + add, warmth)
    warmth = ndimage.gaussian_filter(warmth, 3)
    rain = np.zeros((N, N))
    moist = np.full(N, 1.0)
    for col in range(N):                                            # west to east, row by row
        up = elev[:, col] / 1800
        fall = moist * (0.012 + up * 0.08) * land[:, col]
        rain[:, col] = fall
        moist = np.where(sea[:, col], np.minimum(1.0, moist + 0.02), moist - fall * 0.6)
        moist = np.clip(moist, 0.05, 1)
    rain = ndimage.gaussian_filter(rain, 4)
    for name, mul in {"jungle": 2.2, "desert": 0.5, "demonic": 0.12, "forest": 2.6, "dark": 0.55, "heavenly": 0.8}.items():
        rain = np.where(biome == B[name], rain * mul, rain)
    ref = np.quantile(rain[bm_jungle], 0.6) if (bm_jungle := biome == B["jungle"]).any() else rain[land].max()
    rain_mm = np.where(land, np.clip(rain / max(ref, 1e-9) * 2600, 0, 4000), 0)

    # --- plant cover: how thickly each cell is grown, 0 to 1
    nz = G.fbm(np.random.default_rng(seed + 501), N, 10, 4)
    nz = (nz - nz.min()) / (nz.max() - nz.min())
    base = {"forest": 0.75, "jungle": 0.95, "frost": 0.25, "dark": 0.35, "desert": 0.04,
            "demonic": 0.02, "heavenly": 0.3}
    cover = np.zeros((N, N))
    for name, v in base.items():
        cover = np.where(biome == B[name], v, cover)
    wet = np.clip(1.2 - dist_fresh / 40, 0.6, 1.2)
    cover = cover * wet * (0.45 + nz * 0.9) * np.clip(1 - (elev - 1100) / 500, 0, 1)
    cover = np.where(land & ~fresh & ~cliffs, np.clip(cover, 0, 1), 0)
    WOOD = {"forest": "oak, ash and pine", "jungle": "jungle hardwoods, vine-oil palms and rubber trees",
            "frost": "dark pines and birch", "dark": "dead black trees", "desert": "thorn scrub and date palms at the oases",
            "demonic": "ash-trees of grey bark", "heavenly": "wind-bent white cedars and cloudberry",
            "water": "salt-pines and driftwood"}

    places = {}                  # every named place: name -> record
    def add(name, kind, pt, **more):
        rec = {"kind": kind, "km": km(pt), "cell": [int(pt[0]), int(pt[1])], "land": land_of(pt),
               "height_m": int(elev[pt[1], pt[0]])}
        rec.update(more)
        places[name] = rec
        return rec

    # ------------------------------------------------ the 24 landmarks of the Codex
    marks = G.landmarks(w)
    bm = {n: biome == B[n] for n in BIOMES_BY_ID if n != "water"}
    inner = {n: ndimage.distance_transform_edt(m) for n, m in bm.items()}
    flat = ndimage.uniform_filter((slope < 6).astype(float), 25)
    cr = w["hearts"]

    L = {}
    L["The Threshold"] = (c, c)
    # forest
    old = ndimage.uniform_filter(cover, 31) * (np.hypot(x - c, y - c) > 70) * (inner["forest"] > 15)
    L["The Old Wood"] = best(old, bm["forest"])
    fx, fy = cr["forest"]
    rec = receivers(w["filled"], land)
    drop = np.where(rivers & (rec >= 0), w["filled"] - w["filled"].ravel()[np.clip(rec, 0, None)], 0)
    near_fc = np.hypot(x - fx, y - fy) < 60
    L["The Glimmerfall"] = w.get("glimmerfall", (fx, fy))           # set by grow_realm.finish, over the Root Heart
    # jungle
    big_river = rivers & (flow > 1500)
    L["The Drowned Temple"] = best(inner["jungle"] * 1.0, big_river & bm["jungle"]) if (big_river & bm["jungle"]).any() \
        else best(inner["jungle"])
    gorge = ndimage.maximum_filter(slope, 7) * rivers
    L["The Green Throat"] = best(gorge, bm["jungle"] & rivers) if (bm["jungle"] & rivers).any() else best(inner["jungle"])
    dt = L["The Drowned Temple"]
    canopy = ndimage.uniform_filter(cover, 21) * bm["jungle"] * (np.hypot(x - dt[0], y - dt[1]) > 35)
    ca = best(canopy, bm["jungle"])
    L["The Canopy Road"] = ca
    # water
    isl_lab, nisl = ndimage.label(land)
    sizes = ndimage.sum(land, isl_lab, range(1, nisl + 1))
    mainland = 1 + int(np.argmax(sizes))
    islands = land & (isl_lab != mainland)
    cluster = ndimage.uniform_filter(islands.astype(float), 81)
    L["The Shattered Isles"] = best(cluster, sea | islands)
    L["The Maw"] = marks["The Maw"]
    shallow = sea & (dist_land >= 2) & (dist_land <= 9)
    warm_sea = ndimage.uniform_filter((shallow & (y > c)).astype(float) * (warmth + 5).clip(0), 41)
    L["The Pearl Shallows"] = best(warm_sea, shallow)
    # frost
    L["Rimehold Peak"] = marks["Rimehold Peak"]
    L["The White Silence"] = best(flat * inner["frost"].clip(0, 30), bm["frost"] & (dist_sea > 10))
    fleet = bm["frost"] & (dist_sea <= 6) & (elev > 15) & (elev < 250)       # where a glacier meets the sea
    L["The Frozen Fleet"] = best(slope, fleet) if fleet.any() else best(-elev, bm["frost"])
    # desert
    L["The Sunken City"] = marks["The Sunken City"]
    gf = flat * inner["desert"].clip(0, 20) * (np.hypot(x - L["The Sunken City"][0], y - L["The Sunken City"][1]) > 40)
    L["The Glass Flats"] = best(gf, bm["desert"] & (dist_sea > 10))
    near_dem = ndimage.distance_transform_edt(~bm["demonic"])
    bw = bm["desert"] & (near_dem < 40) & (inner["desert"] > 4) & (dist_sea > 8)
    L["The Black Wells"] = best(-elev, bw) if bw.any() else best(inner["desert"])
    # demonic
    L["The Cinder Throat"] = marks["The Cinder Throat"]
    ct = L["The Cinder Throat"]
    ash = flat * (elev < np.quantile(elev[bm["demonic"]], 0.5)) * (np.hypot(x - ct[0], y - ct[1]) > 50)
    L["The Ash Sea"] = best(ash, bm["demonic"])
    teeth = ndimage.uniform_filter(slope, 15) * (np.hypot(x - ct[0], y - ct[1]) > 45)
    L["The Iron Teeth"] = best(teeth, bm["demonic"] & (inner["demonic"] > 6))
    # heavenly
    L["The Spires of Morning"] = marks["The Spires of Morning"]
    sp = L["The Spires of Morning"]
    dsp = np.hypot(x - sp[0], y - sp[1])
    second = best(elev * (dsp > 30) * (dsp < 90), bm["heavenly"] & (inner["heavenly"] > 4))
    # the stair is the point of the ridge between the two plateaus nearest their middle
    ts = np.linspace(0, 1, 60)
    line = [(int(sp[0] + (second[0] - sp[0]) * t), int(sp[1] + (second[1] - sp[1]) * t)) for t in ts]
    on = [p_ for p_ in line if bm["heavenly"][p_[1], p_[0]]]
    mid = ((sp[0] + second[0]) / 2, (sp[1] + second[1]) / 2)
    L["The Wind Stair"] = min(on, key=lambda p_: (p_[0] - mid[0]) ** 2 + (p_[1] - mid[1]) ** 2) if on else sp
    cg = flat * (elev > np.quantile(elev[bm["heavenly"]], 0.6)) * (np.hypot(x - sp[0], y - sp[1]) > 25)
    L["The Cloud Gardens"] = best(cg, bm["heavenly"])
    # dark
    L["The Hollow Crown"] = cr["dark"]
    hc = L["The Hollow Crown"]
    L["The Weeping Fields"] = best(flat * inner["dark"].clip(0, 20) * (np.hypot(x - hc[0], y - hc[1]) > 35), bm["dark"] & (dist_sea > 6))
    L["The Last Lamp"] = marks["The Last Lamp"]

    LANDMARK_NOTES = {
        "The Threshold": "the ring of standing stones where all arrive; The Darkness's tower floats high above",
        "The Old Wood": "the thickest, oldest stand of trees in the realm; ancient wolves den here",
        "The Glimmerfall": "the steepest fall of a river in the inner forest; the Root Heart stands in the cavern behind it",
        "The Drowned Temple": "a Forgotten ruin half sunk in the jungle's greatest river",
        "The Green Throat": "the deepest-cut river gorge of the jungle, dark at noon",
        "The Canopy Road": "linked branches high above the jungle's thickest canopy, from here running ~1.5 km",
        "The Shattered Isles": "the densest cluster of islands; the pirate havens",
        "The Maw": "the great whirlpool over the deepest sea",
        "The Pearl Shallows": "the warmest shallows, richest in reefs and pearls",
        "Rimehold Peak": "the realm's highest mountain, crowning the frost",
        "The White Silence": "the frost's widest flat ice plain, where no sound carries",
        "The Frozen Fleet": "ships of the Forgotten locked in a glacier at the frost's shore",
        "The Sunken City": "Forgotten towers, half buried, deep in the desert",
        "The Glass Flats": "the desert's widest flat, fused to glass",
        "The Black Wells": "the low desert by the demonic border, where blackmarrow seeps up",
        "The Cinder Throat": "the volcano that never sleeps",
        "The Ash Sea": "a low flat plain of drifting ash",
        "The Iron Teeth": "the most broken, spired ground of the demonic lands, full of ore",
        "The Spires of Morning": "the highest plateau, where the sun rises first",
        "The Wind Stair": "a ridge of Forgotten-cut steps between the two highest plateaus",
        "The Cloud Gardens": "a high, level plateau where cloudberries grow wild",
        "The Hollow Crown": "dead stone spires ringing the Hollow Heart",
        "The Weeping Fields": "the dark's widest flat, a battlefield of the Forgotten where shades walk",
        "The Last Lamp": "a Forgotten lighthouse on the dark shore that still burns",
    }
    for name, pt in L.items():
        add(name, "landmark", pt, note=LANDMARK_NOTES[name])
    places["The Wind Stair"]["from_to_km"] = [km(sp), km(second)]
    for land_name, pt in cr.items():
        add({"demonic": "The Ember Heart", "water": "The Tide Heart", "frost": "The Rime Heart", "forest": "The Root Heart",
             "jungle": "The Vine Heart", "heavenly": "The Dawn Heart", "dark": "The Hollow Heart"}[land_name], "heart", pt, element={
            "forest": "earth and nature", "jungle": "earth and nature", "frost": "water (life and healing)",
            "water": "water", "demonic": "fire", "heavenly": "light and air (life and healing)",
            "dark": "death and decay"}[land_name])

    # ------------------------------------------------ named waters, peaks and islands
    named = []
    lab, n = ndimage.label(lakes)
    if n:
        sz = ndimage.sum(lakes, lab, range(1, n + 1))
        for k in np.argsort(-sz)[:14]:
            if sz[k] < 120:
                break
            ys_, xs_ = np.nonzero(lab == k + 1)
            pt = (int(xs_.mean()), int(ys_.mean()))
            if not lakes[pt[1], pt[0]]:
                j = len(xs_) // 2
                pt = (int(xs_[j]), int(ys_[j]))
            nm = namer.place("lake", land_of(pt))
            add(nm, "lake", pt, area_km2=round(float(sz[k]) * KM * KM, 2),
                frozen=bool(land_of(pt) == "frost"))
            named.append((nm, pt))
    lab_l, n = ndimage.label(w["lava_lakes"])
    for k in range(n):
        ys_, xs_ = np.nonzero(lab_l == k + 1)
        pt = (int(xs_.mean()), int(ys_.mean()))
        nm = namer.word("demonic") + " Lava Lake"
        add(nm, "lava lake", pt, area_km2=round(len(xs_) * KM * KM, 2))
        named.append((nm, pt))

    # rivers: each system named by its mouth
    flat_rec = rec.ravel()
    mouth = np.arange(N * N)
    mouth[flat_rec >= 0] = flat_rec[flat_rec >= 0]
    for _ in range(12):                                   # follow the water down, doubling each step
        mouth = mouth[mouth]
    mouth = mouth.reshape(N, N)
    trunk = rivers & (flow > 900)
    sys_ids, counts = np.unique(mouth[trunk], return_counts=True)
    for k in np.argsort(-counts)[:12]:
        if counts[k] < 40:
            break
        m = trunk & (mouth == sys_ids[k])
        ys_, xs_ = np.nonzero(m)
        order = np.argsort(flow[ys_, xs_])
        j = order[len(order) // 2]
        pt = (int(xs_[j]), int(ys_[j]))
        nm = namer.place("river", land_of(pt))
        src = order[0]
        add(nm, "river", pt, length_km=round(len(xs_) * KM * 1.2, 1),
            rises_km=km((int(xs_[src]), int(ys_[src]))), mouth_km=km(divmod_rev(int(sys_ids[k]))))
        named.append((nm, pt))

    # peaks: the highest point within 1.3 km on every side
    peakmask = land & (elev == ndimage.maximum_filter(elev, 41)) & (elev > 500)
    ys_, xs_ = np.nonzero(peakmask)
    taken = [L["Rimehold Peak"], L["The Spires of Morning"], L["The Cinder Throat"]]
    for j in np.argsort(-elev[ys_, xs_])[:18]:
        pt = (int(xs_[j]), int(ys_[j]))
        if min((pt[0] - a) ** 2 + (pt[1] - b) ** 2 for a, b in taken) < 25 ** 2:
            continue
        taken.append(pt)
        nm = namer.place("peak", land_of(pt))
        add(nm, "peak", pt)
        named.append((nm, pt))

    # islands
    for k in np.argsort(-sizes):
        if k + 1 == mainland or sizes[k] < 25:
            continue
        ys_, xs_ = np.nonzero(isl_lab == k + 1)
        pt = (int(xs_[len(xs_) // 2]), int(ys_[len(ys_) // 2]))
        nm = namer.place("island", "water")
        add(nm, "island", pt, area_km2=round(float(sizes[k]) * KM * KM, 2),
            in_shattered_isles=bool(np.hypot(pt[0] - L["The Shattered Isles"][0], pt[1] - L["The Shattered Isles"][1]) < 70))
        named.append((nm, pt))

    # ------------------------------------------------ caves, their depths, ores and tombs
    ORES = {    # common (shallows), uncommon (the deep), rare (the abyss): the Codex's one table of cave metals
        "forest": (["iron", "copper"], ["tin", "silver"], ["forest shards", "heartshards"]),
        "jungle": (["copper"], ["gold"], ["jungle shards", "heartshards"]),
        "frost": (["silver", "tin"], ["iron", "graphite"], ["frost shards", "heartshards"]),
        "dark": (["silver"], ["iron", "silver (rich veins)", "graphite"], ["cinnabar (quicksilver)", "sunderstone (pitchblende)", "dark shards", "heartshards"]),
        "desert": (["iron", "gold"], ["copper", "lead"], ["blackmarrow (deepest)", "sunderstone (pitchblende)"]),
        "demonic": (["iron", "sulphur"], ["gold"], ["blackmarrow", "cinnabar (quicksilver)", "demonic shards", "heartshards"]),
        "heavenly": (["silver", "cloudstone"], ["gold"], ["heavenly shards", "heartshards"]),
        "water": (["copper", "salt"], ["iron", "lead"], ["water shards", "pearls of the deep", "heartshards"]),
    }
    LORDS = {"demonic": "the Cinder King", "heavenly": "the Fallen Seraph", "water": "the Deep Mother",
             "frost": "the Rime Wyrm", "jungle": "the Bloom", "desert": "the Sandmaw",
             "forest": "the Hollow Stag", "dark": "the Grave Herald"}
    hills = ndimage.uniform_filter(slope, 5)
    cave_w = np.where(land & ~fresh & (dist_sea > 1), 0.2 + np.clip(hills / 25, 0, 2), 0)
    cave_w = np.where(biome == B["dark"], cave_w * 1.6, cave_w)
    caves = []
    cave_pts = scatter(rng, cave_w, 190, 13)
    # each land's Lord lies under the cave mouth nearest its heart
    heart = dict(cr)
    heart["desert"] = L["The Sunken City"]
    lord_cave = {}
    for nm_land, hp in heart.items():
        cands = [p for p in cave_pts if land_of(p) == nm_land] or \
                ([p for p in cave_pts if islands[p[1], p[0]]] if nm_land == "water" else [])
        if nm_land == "water" and not cands:
            cands = cave_pts
        if cands:
            lord_cave[min(cands, key=lambda p: (p[0] - hp[0]) ** 2 + (p[1] - hp[1]) ** 2)] = nm_land
    # sea caves along the island cliffs, for the water land
    sea_cave_w = np.where(islands & (dist_sea <= 2), 1.0, 0) + np.where(land & (dist_sea <= 1) & (slope > 15), 0.5, 0)
    sea_pts = scatter(rng, sea_cave_w, 14, 20, taken=cave_pts)
    if sea_pts:
        wp = cr.get("water", sea_pts[0])
        sp_ = min(sea_pts, key=lambda p: (p[0] - wp[0]) ** 2 + (p[1] - wp[1]) ** 2)
        lord_cave = {k: v for k, v in lord_cave.items() if v != "water"}
        lord_cave[sp_] = "water"
    for i, pt in enumerate(cave_pts + sea_pts):
        is_sea = i >= len(cave_pts)
        cl = "water" if is_sea else land_of(pt)
        hp = heart.get(cl, (c, c))
        close = 1 - min(1, np.hypot(pt[0] - hp[0], pt[1] - hp[1]) / 160)
        roll = rng.random()
        if pt in lord_cave:
            tier = "the abyss"
        elif roll < 0.05 + 0.22 * close:
            tier = "the abyss"
        elif roll < 0.42 + 0.22 * close:
            tier = "the deep"
        else:
            tier = "the shallows"
        depth_m = {"the shallows": int(rng.integers(15, 50)), "the deep": int(rng.integers(60, 200)),
                   "the abyss": int(rng.integers(210, 500))}[tier]
        if pt in lord_cave:
            depth_m = int(rng.integers(560, 800))          # a Lord's lair is the deepest place of its land
        com, unc, rare = ORES[cl]
        ores = list(com) + (list(unc) if tier != "the shallows" else []) + (list(rare) if tier == "the abyss" else [])
        tomb = None
        if pt in lord_cave:
            tomb = "a great tomb of the Forgotten, guarded by its Lord"
        elif tier == "the deep" and rng.random() < 0.3:
            tomb = "a first tomb of the Forgotten"
        elif tier == "the abyss" and rng.random() < 0.7:
            tomb = "a great tomb of the Forgotten"
        nm = namer.word(cl) + (" Sea Cave" if is_sea else
                               {"the shallows": " Hole", "the deep": " Delve", "the abyss": " Abyss"}[tier])
        rec_ = add(nm, "sea cave" if is_sea else "cave", pt, reaches=tier, depth_m=depth_m, ores=ores,
                   tomb=tomb, lord=LORDS[lord_cave[pt]] if pt in lord_cave else None,
                   monsters={"the shallows": "weak, in ones and twos", "the deep": "strong, in groups",
                             "the abyss": "the worst, and their lairs"}[tier])
        rec_["land"] = cl
        caves.append((nm, pt, tier, pt in lord_cave))

    # ------------------------------------------------ riches on the surface
    riches = []
    def rich(kind, weight, count, spacing, note):
        for pt in scatter(rng, weight, count, spacing):
            riches.append({"kind": kind, "km": km(pt), "cell": list(pt), "land": land_of(pt), "note": note})
    STONE = {"forest": "grey stone", "frost": "grey granite", "dark": "black stone", "desert": "red sandstone",
             "demonic": "basalt", "jungle": "green-veined limestone", "heavenly": "marble", "water": "pale coral rock"}
    for nm_land in LANDS:
        rich("quarry", np.where(bm[nm_land] & cliffs, 1.0, 0), 4, 25, STONE[nm_land])
    rich("clay bank", np.where(land & (dist_fresh <= 2) & ~fresh & np.isin(biome, [B["forest"], B["jungle"]]), 1.0, 0),
         14, 25, "clay for brick and pottery")
    rich("salt pan", np.where(bm["desert"] & (flat > 0.6) & (elev < 300), 1.0, 0)
         + np.where(land & (dist_sea <= 2) & (slope < 4) & (warmth > 12), 0.3, 0), 10, 30, "salt")
    lava = bm["demonic"] & (elev > np.quantile(elev[bm["demonic"]], 0.8))
    rich("sulphur vent", np.where(bm["demonic"] & (ndimage.distance_transform_edt(~lava) < 25) & ~lava, 1.0, 0),
         12, 18, "yellow sulphur crusts")
    bwp = L["The Black Wells"]
    rich("blackmarrow seep", np.where(land & (np.hypot(x - bwp[0], y - bwp[1]) < 30), 1.0, 0)
         + np.where(bm["demonic"] & (elev < 200), 0.15, 0), 8, 8, "blackmarrow welling to the surface")
    rich("vine-oil and rubber grove", np.where(bm["jungle"] & (cover > 0.6), cover, 0), 12, 25, "vine-oil palms and rubber trees")
    rich("herb meadow", np.where(bm["forest"] & (cover < 0.55) & (flat > 0.3), 1.0, 0), 14, 30, "healing herbs, honey")
    rich("nightshade patch", np.where(bm["dark"], 1.0, 0), 10, 25, "nightshade")
    rich("cloudberry slope", np.where(bm["heavenly"] & (elev > 900), 1.0, 0), 8, 25, "cloudberries")
    rich("ash-pepper field", np.where(bm["demonic"] & ~lava & (slope < 10), 1.0, 0), 6, 30, "ash peppers")
    rich("frost lichen", np.where(bm["frost"] & (elev > 400), 1.0, 0), 8, 30, "frost lichen")
    reef = shallow & (warmth > 12)
    rich("reef", np.where(reef, 1.0, 0), 16, 18, "coral, pearls, fish")
    rich("kelp bed", np.where(shallow & (warmth <= 12), 1.0, 0), 10, 25, "sea kelp")
    rich("shipwreck", np.where(sea & (dist_land > 3) & (dist_land < 30), 1.0, 0), 12, 40, "a wreck of the Forgotten, with what it carried")
    rich("oasis", np.where(bm["desert"] & (dist_fresh < 2), 1.0, 0) + np.where(bm["desert"] & (elev < 150) & (flat > 0.7), 0.4, 0),
         5, 40, "fresh water, date palms")
    rich("hot spring", np.where(bm["frost"] & (slope > 8) & (slope < 25), 1.0, 0), 4, 50, "warm water in the snow; healing is stronger here")

    # ------------------------------------------------ ruins of the Forgotten and the Old Ways
    RUIN_KINDS = {
        "forest": ["a toppled watchtower", "a mossy shrine", "a broken bridge", "a ring of stones"],
        "jungle": ["a stepped pyramid", "a vine-choked palace", "a carved stone head", "a sunken plaza"],
        "frost": ["an ice-locked hall", "a rune-stone", "a frozen longship", "a collapsed beacon"],
        "dark": ["a field of grave markers", "a roofless chapel", "a black obelisk", "a burned keep"],
        "desert": ["a buried tower top", "a dry aqueduct", "a carved cliff tomb", "a sand-filled temple"],
        "demonic": ["a slag-buried forge", "a melted gate", "a chained pillar", "a cracked altar"],
        "heavenly": ["a white colonnade", "a fallen statue", "an open-air observatory", "a stair to nowhere"],
    }
    rmul = {"jungle": 3, "desert": 3, "dark": 2.5, "frost": 1.2, "forest": 1, "heavenly": 1.5, "demonic": 1}
    rw = np.zeros((N, N))
    for nm_land, m in rmul.items():
        rw = np.where(bm[nm_land], m, rw)
    rw = np.where(land & ~fresh & ~cliffs, rw, 0)
    ruins = []
    for pt in scatter(rng, rw, 70, 16, taken=[L[k] for k in L]):
        ln = land_of(pt)
        kind = RUIN_KINDS[ln][rng.integers(4)]
        ruins.append({"kind": kind, "km": km(pt), "cell": list(pt), "land": ln,
                      "loot": ["old coins", "a rune fragment", "a broken tool", "nothing left", "a sealed stair down"][rng.integers(5)]})

    # least-cost paths over a half-size grid: steep ground, rivers and lava cost more; open water is closed
    S = 2
    n2 = N // S
    cost = 1 + (slope[::S, ::S] / 8) ** 2
    cost = np.where(fresh[::S, ::S], 9, cost)
    cost = np.where(lava[::S, ::S] | sea[::S, ::S] | lakes[::S, ::S], np.inf, cost)
    idx = np.arange(n2 * n2).reshape(n2, n2)
    rows, cols, vals = [], [], []
    for oy, ox, d in ((0, 1, 1), (1, 0, 1), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[max(0, -oy):n2 - max(0, oy), max(0, -ox):n2 - max(0, ox)]
        b = idx[max(0, -oy) + oy:n2 - max(0, oy) + oy, max(0, -ox) + ox:n2 - max(0, ox) + ox]
        ca_, cb_ = cost.ravel()[a.ravel()], cost.ravel()[b.ravel()]
        v = (ca_ + cb_) / 2 * d
        ok = np.isfinite(v)
        rows += [a.ravel()[ok], b.ravel()[ok]]
        cols += [b.ravel()[ok], a.ravel()[ok]]
        vals += [v[ok], v[ok]]
    graph = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                       shape=(n2 * n2, n2 * n2)).tocsr()
    hubs = ["The Threshold", "The Old Wood", "The Drowned Temple", "The White Silence", "The Sunken City",
            "The Ash Sea", "The Wind Stair", "The Weeping Fields", "The Glass Flats", "The Frozen Fleet",
            "The Cloud Gardens", "The Glimmerfall", "The Black Wells", "The Last Lamp"]
    hub_pts = [L[k] for k in hubs]
    src = [idx[p[1] // S, p[0] // S] for p in hub_pts]
    dist_m, pred = dijkstra(graph, indices=src, return_predecessors=True)
    # join the hubs by the cheapest tree (each new hub joins the nearest one already joined)
    joined, edges = {0}, []
    while len(joined) < len(hub_pts):
        bestc = None
        for i in joined:
            for j in range(len(hub_pts)):
                if j in joined:
                    continue
                cst = dist_m[i, src[j]]
                if np.isfinite(cst) and (bestc is None or cst < bestc[0]):
                    bestc = (cst, i, j)
        if bestc is None:
            break
        joined.add(bestc[2])
        edges.append((bestc[1], bestc[2]))
    roads = np.zeros((N, N), bool)
    old_ways = []
    for i, j in edges:
        k = src[j]
        path = []
        while k != src[i] and k >= 0:
            path.append(k)
            k = pred[i, k]
        for k in path:
            ry, rx = divmod(int(k), n2)
            roads[ry * S:(ry + 1) * S, rx * S:(rx + 1) * S] = True
        old_ways.append({"from": hubs[i], "to": hubs[j], "length_km": round(len(path) * S * KM * 1.1, 1),
                         "state": ["worn but whole", "broken in places", "mostly lost under the land"][rng.integers(3)]})
    bridges = roads & rivers
    roads &= land & ~fresh

    # ------------------------------------------------ beasts and monsters
    BEASTS = {"forest": ["deer", "boar", "wolves", "bears", "hares"], "jungle": ["great cats", "monkeys", "serpents", "bright birds"],
              "frost": ["elk", "white bears", "foxes"], "desert": ["camels", "sand foxes", "vultures", "scorpions"],
              "demonic": ["ash lizards", "fire beetles", "cinder bulls"], "heavenly": ["mountain goats", "great eagles", "sky rays"],
              "dark": ["bats", "ravens", "grave hounds"]}
    dens = []
    for nm_land in LANDS:
        for pt in scatter(rng, np.where(bm[nm_land] & ~fresh, 1.0, 0), 7, 22):
            beast = BEASTS[nm_land][rng.integers(len(BEASTS[nm_land]))]
            if nm_land == "forest" and np.hypot(pt[0] - L["The Old Wood"][0], pt[1] - L["The Old Wood"][1]) < 40:
                beast = "ancient wolves"
            dens.append({"beast": beast, "km": km(pt), "cell": list(pt), "land": nm_land})
    dens.append({"beast": "ancient wolves", "km": km(L["The Old Wood"]), "cell": list(L["The Old Wood"]), "land": "forest"})

    # ------------------------------------------------ good places to settle
    comfort = {"forest": 1.0, "jungle": 0.55, "frost": 0.5, "heavenly": 0.6, "desert": 0.35, "demonic": 0.2, "dark": 0.1}
    hab = np.zeros((N, N))
    for nm_land, v in comfort.items():
        hab = np.where(bm[nm_land], v, hab)
    hab *= np.clip(1.3 - dist_fresh / 25, 0, 1.3) * np.clip(1 - slope / 18, 0, 1) * flat
    hab *= np.clip(1 - elev / 1500, 0.1, 1)
    hab += np.where(land & (dist_sea <= 4) & (slope < 8), 0.25, 0)            # harbours
    hab = np.where(land & ~fresh & ~cliffs & (np.hypot(x - c, y - c) > 12), hab, 0)
    site_pts = scatter(rng, hab ** 2, 34, 34, taken=[(c, c)] + [L[k_] for k_ in L])
    sites = []
    for pt in site_pts:
        ln = land_of(pt)
        nearest_cave = min(caves, key=lambda cv: (cv[1][0] - pt[0]) ** 2 + (cv[1][1] - pt[1]) ** 2)
        deep_caves = [cv for cv in caves if cv[2] != "the shallows"]
        nd = min(deep_caves, key=lambda cv: (cv[1][0] - pt[0]) ** 2 + (cv[1][1] - pt[1]) ** 2)
        dcave = np.hypot(nearest_cave[1][0] - pt[0], nearest_cave[1][1] - pt[1]) * KM
        ddeep = np.hypot(nd[1][0] - pt[0], nd[1][1] - pt[1]) * KM
        wsrc = "a river" if rivers[max(0, pt[1] - 6):pt[1] + 7, max(0, pt[0] - 6):pt[0] + 7].any() else \
               ("a lake" if lakes[max(0, pt[1] - 8):pt[1] + 9, max(0, pt[0] - 8):pt[0] + 9].any() else "wells")
        nm = namer.word(ln)
        rec_ = add(nm, "place to settle", pt, water=wsrc, harbour=bool(dist_sea[pt[1], pt[0]] <= 4),
                   wood=WOOD[ln], stone=STONE[ln], nearest_cave_km=round(float(dcave), 2),
                   nearest_cave=nearest_cave[0], nearest_deep_cave=nd[0], nearest_deep_cave_km=round(float(ddeep), 2),
                   danger=("high" if ln in ("dark", "demonic") or ddeep < 0.35 else
                           "moderate" if ddeep < 0.9 or ln in ("desert", "frost") else "low"))
        sites.append((nm, pt))

    w.update(elev=elev, slope=slope, cliffs=cliffs, warmth=warmth, rain_mm=rain_mm, cover=cover, roads=roads,
             bridges=bridges, islands=islands, shallow=shallow, reef=reef, lava=lava)
    gaz = {"seed": seed, "places": places, "riches": riches, "ruins": ruins, "old_ways": old_ways, "dens": dens,
           "climate_by_land": {nm_land: {"warmth_c": round(float(warmth[bm[nm_land]].mean()), 1),
                                         "rain_mm_year": int(rain_mm[bm[nm_land]].mean()),
                                         "plant_cover": round(float(cover[bm[nm_land]].mean()), 2),
                                         "highest_m": int(elev[bm[nm_land]].max()),
                                         "area_km2": round(float(bm[nm_land].sum()) * KM * KM, 1)}
                               for nm_land in LANDS},
           "counts": {}}
    kinds = {}
    for rec_ in places.values():
        kinds[rec_["kind"]] = kinds.get(rec_["kind"], 0) + 1
    for r_ in riches:
        kinds[r_["kind"]] = kinds.get(r_["kind"], 0) + 1
    kinds["ruin"] = len(ruins)
    kinds["beast den"] = len(dens)
    kinds["old way"] = len(old_ways)
    tiers = {}
    for _, _, t, _ in caves:
        tiers[t] = tiers.get(t, 0) + 1
    gaz["counts"] = {"by_kind": kinds, "caves_by_depth": tiers,
                     "trees_estimate": int((cover * (CELL_M * CELL_M) / 40).sum()),
                     "old_way_km": round(sum(o["length_km"] for o in old_ways), 1),
                     "bridges_needed": int(ndimage.label(bridges)[1])}
    return w, gaz, L, named, caves, sites


def divmod_rev(flat_index):
    yy, xx = divmod(flat_index, N)
    return (xx, yy)


BIOMES_BY_ID = G.BIOMES


# ---------------------------------------------------------------- drawing
TXT, QUIET, INK = "#E8E2D4", "#8C8578", "#0E0D10"
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def base_image(w):
    """The grown map's colours, with plant cover dithered in and the Old Ways drawn."""
    img = G.terrain_image(w).astype(float)
    th = np.tile(BAYER, (N // 4, N // 4))
    trees = w["cover"] > (th * 0.9 + 0.1)
    img[trees] = img[trees] * 0.72
    img[w["cliffs"] & (np.indices((N, N)).sum(0) % 2 == 0)] *= 0.6
    road = w["roads"] & (np.indices((N, N)).sum(0) % 3 != 0)
    img[road] = hexrgb("#C9B68A")
    img[w["bridges"]] = hexrgb("#7A5230")
    return img.clip(0, 255).astype(np.uint8)


PLACED = []


def label(d, x, y, text, colour=TXT, avoid=False):
    """Write a label with a dark shadow. With avoid, try spots round the point so labels never overlap."""
    if avoid:
        l, t, r, b = d.textbbox((0, 0), text)
        wdt, hgt = r - l, b - t
        for ox, oy in ((0, 0), (0, -14), (0, 12), (-wdt - 16, 0), (-wdt - 16, -14), (-wdt - 16, 12),
                       (0, -26), (0, 24), (-wdt // 2, -20), (-wdt // 2, 20)):
            box = (x + ox - 1, y + oy - 1, x + ox + wdt + 1, y + oy + hgt + 3)
            if all(box[2] < p[0] or box[0] > p[2] or box[3] < p[1] or box[1] > p[3] for p in PLACED):
                PLACED.append(box)
                x, y = x + ox, y + oy
                break
        else:
            return
    d.text((x + 1, y + 1), text, fill=INK)
    d.text((x, y), text, fill=colour)


def draw_surface(w, gaz, L, named, sites, path, scale=2):
    img = base_image(w)
    PW = 200
    can = Image.new("RGB", ((N + PW) * scale, N * scale), INK)
    can.paste(Image.fromarray(img).resize((N * scale, N * scale), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(can)
    s = scale
    PLACED.clear()
    site_labels = []
    a, b = gaz["places"]["The Wind Stair"]["from_to_km"]
    d.line([(a[0] / KM * s, a[1] / KM * s), (b[0] / KM * s, b[1] / KM * s)], fill="#F6D58E", width=2)
    for r in gaz["ruins"]:
        X, Y = r["cell"][0] * s, r["cell"][1] * s
        d.rectangle([X - 2, Y - 2, X + 2, Y + 2], fill="#9A948A", outline=INK)
    for nm, pt in sites:
        X, Y = pt[0] * s, pt[1] * s
        d.polygon([(X, Y - 5), (X + 4, Y - 1), (X + 4, Y + 4), (X - 4, Y + 4), (X - 4, Y - 1)], fill="#F2C14E", outline=INK)
        site_labels.append((X + 6, Y - 6, nm, "#F2C14E"))
    for land_name, pt in w["hearts"].items():
        X, Y = pt[0] * s, pt[1] * s
        d.polygon([(X, Y - 7), (X + 5, Y), (X, Y + 7), (X - 5, Y)], fill=G.HEART[land_name], outline="#FFFFFF")
    other_labels = []
    for nm, pt in named:
        rec = gaz["places"][nm]
        X, Y = pt[0] * s, pt[1] * s
        if rec["kind"] == "peak":
            d.polygon([(X, Y - 5), (X + 5, Y + 4), (X - 5, Y + 4)], fill="#E8E2D4", outline=INK)
            other_labels.append((X + 6, Y - 4, nm, "#E8E2D4"))
        elif rec["kind"] in ("lake", "lava lake"):
            other_labels.append((X - len(nm) * 3, Y - 5, nm, "#BDE0FE" if rec["kind"] == "lake" else "#FFD166"))
        elif rec["kind"] == "river":
            other_labels.append((X + 3, Y - 3, nm, "#A7F3EC"))
        elif rec["kind"] == "island":
            other_labels.append((X + 4, Y + 2, nm, "#CFE3F7"))
    lm_labels = []
    for nm, pt in L.items():
        X, Y = pt[0] * s, pt[1] * s
        if nm == "The Threshold":
            d.ellipse([X - 9, Y - 9, X + 9, Y + 9], outline=G.GOLD, width=2)
            d.ellipse([X - 2, Y - 2, X + 2, Y + 2], fill=G.GOLD)
        else:
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=G.GOLD, outline=INK)
        lm_labels.append((X + 7, Y + 2, nm, G.GOLD))
    for X_, Y_, t_, c_ in lm_labels + site_labels + other_labels:
        label(d, X_, Y_, t_, c_, avoid=True)
    # panel
    X0, yy = N * s + 16, 16
    label(d, X0, yy, "THE VERITAS  -  THE SURFACE", G.GOLD); yy += 20
    label(d, X0, yy, "seed %d, 16 x 16 km, north is up" % w["seed"], QUIET); yy += 28
    rows = [("landmark (the Codex's 24)", "dot", G.GOLD), ("Heart of the Veritas", "dia", "#FFFFFF"), ("peak", "tri", TXT),
            ("place to settle", "house", "#F2C14E"), ("ruin of the Forgotten", "sq", "#9A948A"),
            ("the Old Ways", "road", "#C9B68A"), ("bridge", "sq", "#7A5230"), ("woods (darker dither)", "sq", "#2F5D34"),
            ("cliffs (dark stipple)", "sq", "#3A3530")]
    for text, kind, col in rows:
        if kind == "dot":
            d.ellipse([X0, yy + 2, X0 + 9, yy + 11], fill=col, outline=INK)
        elif kind == "dia":
            d.polygon([(X0 + 5, yy), (X0 + 10, yy + 7), (X0 + 5, yy + 14), (X0, yy + 7)], fill="#4A90E2", outline=col)
        elif kind == "tri":
            d.polygon([(X0 + 5, yy + 1), (X0 + 10, yy + 11), (X0, yy + 11)], fill=col, outline=INK)
        elif kind == "house":
            d.polygon([(X0 + 5, yy), (X0 + 10, yy + 5), (X0 + 10, yy + 11), (X0, yy + 11), (X0, yy + 5)], fill=col, outline=INK)
        elif kind == "road":
            d.line([(X0, yy + 7), (X0 + 10, yy + 7)], fill=col, width=3)
        else:
            d.rectangle([X0, yy + 2, X0 + 10, yy + 11], fill=col, outline=INK)
        label(d, X0 + 18, yy, text); yy += 20
    yy += 10
    label(d, X0, yy, "Names in blue: lakes", "#BDE0FE"); yy += 18
    label(d, X0, yy, "in teal: rivers", "#A7F3EC"); yy += 18
    label(d, X0, yy, "in pale blue: islands", "#CFE3F7"); yy += 18
    label(d, X0, yy, "in gold: lava lakes", "#FFD166"); yy += 28
    cnt = gaz["counts"]
    for line in ["%d places to settle" % cnt["by_kind"].get("place to settle", 0),
                 "%d ruins" % cnt["by_kind"]["ruin"],
                 "%d km of Old Ways" % cnt["old_way_km"],
                 "about %s trees" % format(cnt["trees_estimate"], ",")]:
        label(d, X0, yy, line, QUIET); yy += 18
    can.save(path)


def draw_underground(w, gaz, caves, path, scale=2):
    PLACED.clear()
    img = base_image(w).astype(float)
    grey = img.mean(axis=2, keepdims=True)
    img = (img * 0.35 + grey * 0.35).clip(0, 255).astype(np.uint8)       # the land faded, so the marks stand out
    PW = 200
    can = Image.new("RGB", ((N + PW) * scale, N * scale), INK)
    can.paste(Image.fromarray(img).resize((N * scale, N * scale), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(can)
    s = scale
    RCOL = {"quarry": "#B8B2A6", "clay bank": "#A0522D", "salt pan": "#F2F0EA", "sulphur vent": "#E9D23A",
            "blackmarrow seep": "#0B0A0A", "vine-oil and rubber grove": "#7FD8A6", "herb meadow": "#B8F2C9",
            "nightshade patch": "#7B2D8B", "cloudberry slope": "#F6D58E", "ash-pepper field": "#E4572E",
            "frost lichen": "#BDE0FE", "reef": "#E07A5F", "kelp bed": "#3E5C5A", "shipwreck": "#7A5230",
            "oasis": "#4FD1C5", "hot spring": "#FF9A3C"}
    for r in gaz["riches"]:
        X, Y = r["cell"][0] * s, r["cell"][1] * s
        d.rectangle([X - 3, Y - 3, X + 3, Y + 3], fill=RCOL[r["kind"]], outline="#E8E2D4")
    for dn in gaz["dens"]:
        X, Y = dn["cell"][0] * s, dn["cell"][1] * s
        d.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill="#7A5C43", outline=INK)
    TC = {"the shallows": "#8C8578", "the deep": "#4A90E2", "the abyss": "#D7263D"}
    for nm, pt, tier, lord in caves:
        X, Y = pt[0] * s, pt[1] * s
        sz = 7 if lord else 5
        d.polygon([(X, Y - sz), (X + sz, Y + sz - 1), (X - sz, Y + sz - 1)], fill=TC[tier], outline="#FFFFFF" if lord else INK)
        rec = gaz["places"][nm]
        if rec.get("tomb"):
            d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=G.GOLD)
        if lord:
            label(d, X + 9, Y - 6, rec["lord"].replace("the ", "The ", 1), "#FF6B6B", avoid=True)
    X0, yy = N * s + 16, 16
    label(d, X0, yy, "THE VERITAS  -  BELOW AND RICHES", G.GOLD); yy += 20
    label(d, X0, yy, "seed %d" % w["seed"], QUIET); yy += 26
    for tier, col in TC.items():
        d.polygon([(X0 + 5, yy), (X0 + 10, yy + 10), (X0, yy + 10)], fill=col, outline=INK)
        label(d, X0 + 18, yy - 1, "cave to %s (%d)" % (tier, gaz["counts"]["caves_by_depth"].get(tier, 0))); yy += 18
    d.polygon([(X0 + 5, yy), (X0 + 11, yy + 11), (X0 - 1, yy + 11)], fill=TC["the abyss"], outline="#FFFFFF")
    label(d, X0 + 18, yy - 1, "a Lord of the Abyss's lair"); yy += 18
    d.rectangle([X0 + 4, yy + 4, X0 + 6, yy + 6], fill=G.GOLD)
    label(d, X0 + 18, yy - 1, "gold dot: a tomb inside"); yy += 18
    d.ellipse([X0 + 1, yy + 1, X0 + 9, yy + 9], fill="#7A5C43")
    label(d, X0 + 18, yy - 1, "beast den"); yy += 26
    for k, col in RCOL.items():
        d.rectangle([X0 + 1, yy + 2, X0 + 9, yy + 10], fill=col, outline="#E8E2D4")
        label(d, X0 + 18, yy, k); yy += 17
    can.save(path)


def draw_climate(w, gaz, path):
    """Three small panels: height, warmth and rain."""
    land = w["land"]
    panels = []
    def ramp(v, cols, steps=6):
        t = np.floor(np.clip(v, 0, 0.999) * steps) / (steps - 1)
        cs = [hexrgb(c_) for c_ in cols]
        seg = np.clip(t * (len(cs) - 1), 0, len(cs) - 1 - 1e-6)
        i = seg.astype(int)
        f = (seg - i)[..., None]
        out = np.zeros(v.shape + (3,))
        for k in range(len(cs) - 1):
            m = i == k
            out[m] = (cs[k] * (1 - f) + cs[k + 1] * f)[m]
        return out
    e = ramp(w["elev"] / 1800, ["#3B5A2A", "#B9783C", "#E8E4DA", "#FFFFFF"])
    t = ramp((w["warmth"] + 20) / 60, ["#4A90E2", "#BDE0FE", "#F6D58E", "#F77F00", "#D62828"])
    r = ramp(w["rain_mm"] / 3200, ["#D9A85B", "#6A994E", "#1D6F8C", "#0B2E4A"])
    for im in (e, t, r):
        im[~land] = hexrgb("#16141A")
        panels.append(Image.fromarray(im.astype(np.uint8)))
    can = Image.new("RGB", (N * 3 + 40, N + 60), INK)
    d = ImageDraw.Draw(can)
    for i, (im, title) in enumerate(zip(panels, ["Height: green low, white 1,800 m",
                                                 "Warmth: blue cold, red hot",
                                                 "Rain: tan dry, deep blue wettest"])):
        can.paste(im, (10 + i * (N + 10), 40))
        label(d, 10 + i * (N + 10), 14, title)
    can.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=40)
    ap.add_argument("--out", default=os.path.join(G.HERE, "out"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    w = G.finish(G.grow(a.seed))
    marks = G.landmarks(w)
    w["_map_path"] = os.path.join(a.out, "realm_map.png")
    G.draw(w, marks, w["_map_path"])
    w, gaz, L, named, caves, sites = detail(w)
    draw_surface(w, gaz, L, named, sites, os.path.join(a.out, "realm_surface.png"))
    draw_underground(w, gaz, caves, os.path.join(a.out, "realm_below.png"))
    draw_climate(w, gaz, os.path.join(a.out, "realm_climate.png"))
    with open(os.path.join(a.out, "gazetteer.json"), "w") as f:
        json.dump(gaz, f, indent=1)
    print(json.dumps(gaz["counts"], indent=1))
    print(json.dumps(gaz["climate_by_land"], indent=1))
