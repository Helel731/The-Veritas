## The Veritas - builds the solid things of The Darkness in shadow form, in the realm's look (low-poly,
## faceted shapes with hand-painted pixel textures): his throne, after the user's throne design sheet, and the
## Stone Wand, his core, after the user's Stone Wand design sheet. His smoke and eyes are drawn by the page.
##
## Run: python3 make_darkness_shadow.py
##
## The throne: a broad platform of jagged black stone with three steps in front, a seat block, two heavy
## armrests carved with pointed arches, a tall back slab broken off in a jagged crown and carved with a pointed
## arch round a ringed four-pointed star with a long blade below it, tall broken shards of stone flanking it,
## rubble heaped round its foot, and broken pieces floating about it (each its own part, so a page can turn,
## bob and sway them by rules). Its stone is one tiling texture painted at 32 texels to the metre: dark slab
## faces with a network of cracks, chipped edges catching the light.
##
## The Stone Wand: 0.35 m of hammered pale stone: a faceted pommel, a narrow band, a long six-sided shaft
## swelling a little towards the top, a faceted collar and a five-pointed faceted star.
##
## It writes:
##   godot/darkness/shadow/darkness_shadow.glb        the throne, its floating pieces and the wand
##   fteqw/tools/darkness_shadow_model.json           the same file wrapped as text, for the preview page
##   fteqw/reference/darkness_shadow/                 the painted textures (and enlarged copies)
##
## Units are metres; Y is up; the throne faces +Z.

import os, math, json, base64, io, struct, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_GLB = os.path.join(REPO, "godot", "darkness", "shadow", "darkness_shadow.glb")
OUT_JSON = os.path.join(HERE, "darkness_shadow_model.json")
OUT_TEX = os.path.join(REPO, "fteqw", "reference", "darkness_shadow")

def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

STONE = [rgb(c) for c in ("#09080B", "#111014", "#18171C", "#211F26", "#2C2A32", "#3B3942", "#4E4C56")]   # the throne's black stone
WAND = [rgb(c) for c in ("#2E2B27", "#4A4640", "#6A665E", "#8C877E", "#A8A398", "#B9B3A8", "#CEC9BE")]    # pale hammered stone
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

def tone(ramp, l, x, y, spread=0.6):
    f = max(0.0, min(1.0, l)) * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.45 * spread
    return ramp[int(max(0, min(len(ramp) - 1, round(f))))]

# ---------------------------------------------------------------------------------------------
# Textures: the tiling stone (128 x 128, 4 m square), and a sheet for the carvings and the wand
# ---------------------------------------------------------------------------------------------

TILE = 128
TPM = 32.0                                     # texels to the metre on the throne

def paint_stone():
    """Dark stone in slabs: a network of cracks between plates, chips catching the light, faint grain."""
    rng = np.random.default_rng(11)
    pts = rng.random((40, 2)) * TILE
    img = Image.new("RGB", (TILE, TILE)); px = img.load()
    for y in range(TILE):
        for x in range(TILE):
            d = []
            for p in pts:
                dx = min(abs(x - p[0]), TILE - abs(x - p[0])); dy = min(abs(y - p[1]), TILE - abs(y - p[1]))
                d.append(math.hypot(dx, dy))
            d.sort()
            edge = d[1] - d[0]                        # near zero along the cracks between plates
            plate = int(np.argmin([min(abs(x - p[0]), TILE - abs(x - p[0])) ** 2 + min(abs(y - p[1]), TILE - abs(y - p[1])) ** 2 for p in pts]))
            l = 0.36 + 0.10 * ((plate * 37) % 7) / 6 + 0.06 * math.sin(x * 0.7 + y * 0.3) * math.sin(y * 0.9)
            if edge < 1.2: l = 0.02
            elif edge < 2.2: l -= 0.12
            elif edge < 3.2: l += 0.10                # the lip of each plate catches the light
            h = (x * 73856093 ^ y * 19349663) & 1023
            if h < 14: l += 0.28                      # chips
            elif h < 30: l -= 0.12
            px[x, y] = tone(STONE, l, x, y, 0.5)
    return img

SW, SH = 256, 256
SHEET = Image.new("RGB", (SW, SH), (12, 11, 14)); SP = SHEET.load()
R = {"emblem": (0, 0, 96, 160), "arch": (96, 0, 48, 80), "shaft": (144, 0, 16, 64), "star": (160, 0, 32, 32),
     "pommel": (192, 0, 16, 32), "band": (208, 0, 16, 8), "rock": (96, 80, 64, 64)}

def uv(region, u, v):
    x, y, w, h = R[region]
    u = min(max(u, 0.0), 1.0); v = min(max(v, 0.0), 1.0)
    return ((x + 0.25 + u * (w - 0.5)) / SW, (y + 0.25 + v * (h - 0.5)) / SH)

def paint(region, fn):
    x0, y0, w, h = R[region]
    for y in range(h):
        for x in range(w):
            SP[x0 + x, y0 + y] = fn(x, y, w, h)

def paint_sheet(stone):
    S = stone.load()
    def base(x, y): return S[x % TILE, y % TILE]
    def arch_dist(X, Y, hs, ys):
        """Distance (metres) to the outline of a pointed arch: straight sides at +-hs below the springing line ys
        (Y grows downwards), two arcs of radius 2 hs meeting in a point above it."""
        if Y >= ys: return abs(abs(X) - hs)
        d = abs(math.hypot(abs(X) + hs, Y - ys) - 2 * hs)
        return d if abs(X) <= hs else 9.0
    def inside_arch(X, Y, hs, ys, bottom):
        if Y > bottom: return False
        if Y >= ys: return abs(X) < hs
        return math.hypot(abs(X) + hs, Y - ys) < 2 * hs
    def carve(X, Y, d, x, y):
        if d < 0.012: return STONE[0]                  # the groove
        if 0.012 <= d < 0.022 and (X > 0 or Y > 0): return STONE[5]   # its lip, catching the light from the upper left
        return None
    def emblem(x, y, w, h):
        # a pointed arch carved into the back slab; inside it a ring crossed by a four-pointed star, a long blade below
        X, Y = ((x + 0.5) / w - 0.5) * 0.84, (y + 0.5) / h * 1.6
        c = carve(X, Y, arch_dist(X, Y, 0.36, 0.70) if Y > 0.05 else 9, x, y)
        if c: return c
        ry = 0.55
        d = math.hypot(X, Y - ry)
        c = carve(X, Y, abs(d - 0.14), x, y)
        if c: return c
        ax, ay = abs(X), abs(Y - ry)
        if ax < 0.20 and ay < 0.20 and (ay < 0.022 * (1 - ax / 0.2) + 0.004 or ax < 0.022 * (1 - ay / 0.2) + 0.004): return STONE[0]   # the star's four arms
        if ax < 0.012 and ry + 0.2 < Y < 1.5: return STONE[0]                         # the long blade
        if ax < 0.022 and ry + 0.2 < Y < 1.5 and X > 0: return STONE[5]
        if inside_arch(X, Y, 0.36, 0.70, 1.6): return tone(STONE, 0.22, x, y)   # the arch's sunken field
        return base(x, y)
    paint("emblem", emblem)
    def arch(x, y, w, h):
        X, Y = ((x + 0.5) / w - 0.5) * 0.24, (y + 0.5) / h * 0.67
        c = carve(X, Y, arch_dist(X, Y, 0.085, 0.2) if Y > 0.03 else 9, x, y)
        if c: return c
        if inside_arch(X, Y, 0.085, 0.2, 0.62): return tone(STONE, 0.12, x, y)
        if abs(Y - 0.63) < 0.01 and abs(X) < 0.1: return STONE[0]
        return base(x, y)
    paint("arch", arch)
    def hammered(ramp_lo):
        def f(x, y, w, h):
            l = 0.35 + 0.45 * math.sin((x + 0.5) / w * math.pi) - 0.15 * (y / h)
            hsh = (x * 2654435761 ^ y * 40503) & 255
            if hsh < 30: l -= 0.22                     # hammer marks
            elif hsh < 50: l += 0.15
            return tone(WAND[ramp_lo:], l, x, y)
        return f
    paint("shaft", hammered(1)); paint("pommel", hammered(1)); paint("band", hammered(0))
    paint("star", lambda x, y, w, h: tone(WAND[2:], 0.35 + 0.55 * (1 - abs((x + 0.5) / w - 0.5) * 2) - (0.25 if ((x * 7 ^ y * 13) & 15) < 3 else 0), x, y))
    paint("rock", lambda x, y, w, h: base(x * 2 + 17, y * 2 + 5))

# ---------------------------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------------------------

PARTS = {}          # node name -> {material: [triangles]}; a triangle is ((p, uv), (p, uv), (p, uv))
rng = random.Random(731)

def add(node, mat, a, b, c, ta, tb, tc):
    PARTS.setdefault(node, {}).setdefault(mat, []).append(((np.array(a, float), ta), (np.array(b, float), tb), (np.array(c, float), tc)))

def box_uv(p, n):
    """Stone texture laid on by the face's direction, 32 texels to the metre; the texture tiles."""
    ax = int(np.argmax(np.abs(n)))
    if ax == 0: u, v = p[2], p[1]
    elif ax == 1: u, v = p[0], p[2]
    else: u, v = p[0], p[1]
    return (u * TPM / TILE, -v * TPM / TILE)

def stone_tri(node, a, b, c, centre=None):
    a, b, c = (np.array(x, float) for x in (a, b, c))
    n = np.cross(b - a, c - a)
    if np.linalg.norm(n) < 1e-12: return
    if centre is not None and np.dot(n, (a + b + c) / 3 - centre) < 0:
        b, c = c, b; n = -n
    add(node, "stone", a, b, c, box_uv(a, n), box_uv(b, n), box_uv(c, n))

def jag(p, s, rnd):
    return np.array(p) + np.array([rnd.uniform(-s, s), rnd.uniform(-s, s), rnd.uniform(-s, s)])

def prism(node, outline, z0, z1, axis="z", jitter=0.0, rnd=None):
    """A slab: a flat outline (in x, y) pushed out between z0 and z1 (or along another axis)."""
    rnd = rnd or rng
    def P(x, y, z):
        if axis == "z": return np.array([x, y, z])
        if axis == "x": return np.array([z, y, x])
        return np.array([x, z, y])
    front = [jag(P(x, y, z1), jitter, rnd) for x, y in outline]
    back = [jag(P(x, y, z0), jitter, rnd) for x, y in outline]
    c = (np.mean(front, 0) + np.mean(back, 0)) / 2
    n = len(outline)
    fc, bc = np.mean(front, 0), np.mean(back, 0)
    for i in range(n):
        j = (i + 1) % n
        stone_tri(node, front[i], front[j], fc, c); stone_tri(node, back[j], back[i], bc, c)
        stone_tri(node, front[i], back[i], back[j], c); stone_tri(node, front[i], back[j], front[j], c)

def block(node, x0, x1, y0, y1, z0, z1, jitter=0.02, rnd=None):
    prism(node, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, "z", jitter, rnd)

def rock(node, c, r, flat=0.7, rnd=None, mat="stone"):
    """A broken stone: a jittered low-poly ball."""
    rnd = rnd or rng
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    P = []
    for v in V:
        v = np.array(v, float); v /= np.linalg.norm(v)
        k = r * rnd.uniform(0.75, 1.2)
        P.append(np.array(c) + v * k * np.array([1, flat, 1]))
    for a, b, cc in F:
        if mat == "stone": stone_tri(node, P[a], P[b], P[cc], np.array(c))
        else:
            add(node, mat, P[a], P[b], P[cc], uv("rock", 0.2, 0.2), uv("rock", 0.8, 0.3), uv("rock", 0.5, 0.9))

def build_throne():
    T = "throne"
    r = random.Random(5)
    # the platform, its edges broken
    outline = [(-1.5, 0), (1.5, 0), (1.55, 0.25), (1.45, 0.45), (-1.45, 0.45), (-1.55, 0.25)]
    prism(T, [(x, y) for x, y in outline], -1.15, 0.95, "z", 0.03, r)
    # three steps in front
    block(T, -0.95, 0.95, 0.0, 0.15, 0.95, 1.55, 0.02, r)
    block(T, -0.85, 0.85, 0.0, 0.30, 0.95, 1.25, 0.02, r)
    # the seat
    block(T, -0.55, 0.55, 0.45, 0.92, -0.38, 0.34, 0.015, r)
    block(T, -0.6, 0.6, 0.92, 1.0, -0.40, 0.40, 0.02, r)
    # the armrests: heavy carved blocks, their tops broken and overhanging
    for s in (1, -1):
        block(T, s * 0.6 if s > 0 else -0.92, 0.92 if s > 0 else -0.6, 0.45, 1.32, -0.42, 0.38, 0.02, r)
        block(T, s * 0.56 if s > 0 else -0.98, 0.98 if s > 0 else -0.56, 1.32, 1.46, -0.45, 0.46, 0.035, r)
    # the back slab, broken off in a jagged crown
    top = [(-0.62, 2.95), (-0.48, 3.35), (-0.36, 3.05), (-0.22, 3.62), (-0.05, 3.48), (0.04, 3.95), (0.16, 3.7),
           (0.27, 3.82), (0.36, 3.3), (0.47, 3.48), (0.62, 3.0)]
    outline = [(-0.62, 0.92), (0.62, 0.92)] + list(reversed(top))[::1]
    outline = [(-0.62, 0.92), (0.62, 0.92)] + [p for p in reversed(top)]
    prism(T, outline, -0.62, -0.40, "z", 0.012, r)
    # the flanking shards: two tall pillars beside the slab, two lower ones further out
    for x, h, w, z, lean in ((-0.76, 3.5, 0.2, -0.5, 0.0), (0.76, 3.15, 0.2, -0.5, 0.0), (-1.06, 2.35, 0.17, -0.32, -0.04), (1.07, 2.6, 0.17, -0.32, 0.05),
                             (-0.9, 1.9, 0.12, -0.75, -0.02), (0.92, 1.7, 0.12, -0.78, 0.03)):
        tip = [(x - w / 2, 0.45), (x + w / 2, 0.45), (x + w / 2 + lean, h - 0.25), (x + w * 0.1 + lean, h), (x - w / 2 + lean, h - 0.12)]
        prism(T, tip, z - w / 2, z + w / 2, "z", 0.012, r)
    # carvings: the arch and star on the back slab's face, pointed arches on the armrests' fronts and sides
    z = -0.40 + 0.006
    a, b, c, d = (-0.42, 1.55, z), (0.42, 1.55, z), (0.42, 3.15, z), (-0.42, 3.15, z)
    add(T, "sheet", a, b, c, uv("emblem", 0, 1), uv("emblem", 1, 1), uv("emblem", 1, 0))
    add(T, "sheet", a, c, d, uv("emblem", 0, 1), uv("emblem", 1, 0), uv("emblem", 0, 0))
    for s in (1, -1):
        x0, x1 = (0.64, 0.88) if s > 0 else (-0.88, -0.64)
        z = 0.38 + 0.006
        a, b, c, d = (x0, 0.55, z), (x1, 0.55, z), (x1, 1.22, z), (x0, 1.22, z)
        add(T, "sheet", a, b, c, uv("arch", 0, 1), uv("arch", 1, 1), uv("arch", 1, 0)); add(T, "sheet", a, c, d, uv("arch", 0, 1), uv("arch", 1, 0), uv("arch", 0, 0))
        xs = 0.92 * s + 0.006 * s
        a, b, c, d = (xs, 0.55, 0.22), (xs, 0.55, -0.26), (xs, 1.22, -0.26), (xs, 1.22, 0.22)
        if s < 0: a, b, c, d = b, a, d, c
        add(T, "sheet", a, b, c, uv("arch", 0, 1), uv("arch", 1, 1), uv("arch", 1, 0)); add(T, "sheet", a, c, d, uv("arch", 0, 1), uv("arch", 1, 0), uv("arch", 0, 0))
    # rubble heaped round its foot
    for i in range(46):
        ang = r.uniform(0, 2 * math.pi)
        rad = r.uniform(1.25, 1.85)
        cx, cz = math.sin(ang) * rad * 1.05, math.cos(ang) * rad * 0.85 - 0.1
        if cz > 0.9 and abs(cx) < 1.0: continue                        # keep the steps clear
        s = r.uniform(0.07, 0.3)
        rock(T, (cx, s * 0.45, cz), s, 0.65, r)
    for i in range(10):                                                # broken pieces lying against the shards
        x = r.choice((-1, 1)) * r.uniform(0.7, 1.2); s = r.uniform(0.1, 0.22)
        rock(T, (x, 0.45 + s * 0.4, r.uniform(-0.9, -0.3)), s, 0.8, r)

DEBRIS = []
def build_debris():
    """Broken pieces floating round the throne; each is its own part, centred on itself."""
    r = random.Random(17)
    for i in range(12):
        ang = 2 * math.pi * i / 12 + r.uniform(-0.2, 0.2)
        rad = r.uniform(2.0, 2.9)
        c = np.array([math.sin(ang) * rad, r.uniform(0.9, 3.6), math.cos(ang) * rad * 0.8 - 0.6])
        name = "debris_%02d" % i
        s = r.uniform(0.09, 0.26)
        if r.random() < 0.4:   # a shard rather than a lump
            rnd = random.Random(i)
            prism(name, [(-s * 0.4, -s), (s * 0.45, -s * 0.8), (s * 0.3, s * 1.4), (-s * 0.2, s * 1.1)], -s * 0.25, s * 0.25, "z", s * 0.08, rnd)
        else:
            rock(name, (0, 0, 0), s, 0.8, random.Random(i))
        DEBRIS.append((name, c))

def build_wand():
    """The Stone Wand, after its sheet: pommel, band, shaft, collar, star. 0.35 m, pommel at y = 0."""
    W_ = "wand"
    L = 0.35
    def ring(y, r, n=6, rot=0.0):
        return [np.array([math.cos(2 * math.pi * k / n + rot) * r, y, math.sin(2 * math.pi * k / n + rot) * r]) for k in range(n)]
    def band(rings, region, n):
        for i in range(len(rings) - 1):
            for k in range(n):
                a, b = rings[i][k], rings[i][(k + 1) % n]; c, d = rings[i + 1][(k + 1) % n], rings[i + 1][k]
                v0, v1 = i / (len(rings) - 1), (i + 1) / (len(rings) - 1)
                ta, tb, tc, td = uv(region, k / n, 1 - v0), uv(region, (k + 1) / n, 1 - v0), uv(region, (k + 1) / n, 1 - v1), uv(region, k / n, 1 - v1)
                mid = np.array([0, (a[1] + c[1]) / 2, 0])
                n_ = np.cross(b - a, d - a)
                if np.dot(n_, (a + c) / 2 - mid) < 0: a, b, c, d, ta, tb, tc, td = a, d, c, b, ta, td, tc, tb
                add(W_, "sheet", a, b, c, ta, tb, tc); add(W_, "sheet", a, c, d, ta, tc, td)
    def capoff(ring_, tip, region, up):
        c = tip
        for k in range(len(ring_)):
            a, b = ring_[k], ring_[(k + 1) % len(ring_)]
            if np.dot(np.cross(b - a, c - a), np.array([0, up, 0])) < 0: a, b = b, a
            t = uv(region, 0.5, 0.5); add(W_, "sheet", a, b, c, t, t, t)
    # the pommel: a faceted drop, widest a third of the way up
    pr = [ring(L * y, L * r) for y, r in ((0.02, 0.018), (0.05, 0.042), (0.09, 0.040), (0.125, 0.026))]
    band(pr, "pommel", 6); capoff(pr[0], np.array([0, 0.0, 0]), "pommel", -1)
    # the band
    br = [ring(L * y, L * 0.037, 8) for y in (0.128, 0.152)]
    band(br, "band", 8); capoff(br[0], np.array([0, L * 0.128, 0]), "band", -1); capoff(br[1], np.array([0, L * 0.152, 0]), "band", 1)
    # the shaft, six-sided, swelling a little towards the top, then narrowing to the collar
    sr = [ring(L * y, L * r) for y, r in ((0.15, 0.022), (0.35, 0.020), (0.55, 0.022), (0.70, 0.027), (0.76, 0.024), (0.785, 0.016))]
    band(sr, "shaft", 6)
    # the collar: a small faceted diamond under the star
    cr = [ring(L * 0.785, L * 0.016), ring(L * 0.81, L * 0.034), ring(L * 0.835, L * 0.014)]
    band(cr, "band", 6)
    # the star: five points, faceted, each point ridged front and back from the raised centre
    cy, R_out, R_in, th = L * 0.905, L * 0.115, L * 0.048, L * 0.03
    front, back = np.array([0, cy, th]), np.array([0, cy, -th])
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = R_out if k % 2 == 0 else R_in
        pts.append(np.array([math.cos(a) * rr, cy + math.sin(a) * rr, 0.0]))
    for k in range(10):
        a, b = pts[k], pts[(k + 1) % 10]
        light = k % 2 == 0
        ta, tb = uv("star", 0.5 if k % 2 == 0 else 0.1, 0.0), uv("star", 0.9 if k % 2 == 0 else 0.5, 0.0)
        tc = uv("star", 0.5, 1.0)
        add(W_, "star", a, b, front, ta, tb, tc)
        add(W_, "star", b, a, back, tb, ta, tc)

# ---------------------------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------------------------

def write_glb(path, stone_png, sheet_png):
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_darkness_shadow.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
          "nodes": [{"name": "darkness_shadow", "children": []}], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [],
          "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 10497, "wrapT": 10497},
                       {"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
          "textures": [{"source": 0, "sampler": 0}, {"source": 1, "sampler": 1}], "images": []}
    blob = bytearray()
    def view(data, target=None):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target: v["target"] = target
        gl["bufferViews"].append(v); return len(gl["bufferViews"]) - 1
    def acc(a, typ, minmax=False):
        a = np.asarray(a, np.float32)
        d = {"bufferView": view(a.tobytes(), 34962), "componentType": 5126, "count": len(a), "type": typ}
        if minmax: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        gl["accessors"].append(d); return len(gl["accessors"]) - 1
    gl["images"].append({"bufferView": view(stone_png), "mimeType": "image/png", "name": "throne_stone"})
    gl["images"].append({"bufferView": view(sheet_png), "mimeType": "image/png", "name": "darkness_shadow_sheet"})
    mats = {"stone": {"name": "throne_stone", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 0.85}},
            "sheet": {"name": "throne_carving", "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 0.85}},
            "star": {"name": "wand_star", "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 0.7},
                     "emissiveFactor": [0, 0, 0]}}
    mi = {}
    for k, m in mats.items():
        gl["materials"].append(m); mi[k] = len(gl["materials"]) - 1
    places = {"throne": np.array([0, 0, 0.0]), "wand": np.array([0, 0, 0.0])}
    for name, c in DEBRIS: places[name] = c
    for name, mats_ in PARTS.items():
        prims = []
        for mat, tris in mats_.items():
            P, N, T = [], [], []
            for (a, ta), (b, tb), (c, tc) in tris:
                n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
                if ln < 1e-12: continue
                n /= ln
                for p, t in ((a, ta), (b, tb), (c, tc)):
                    P.append(p); N.append(n); T.append(t)
            prims.append({"attributes": {"POSITION": acc(P, "VEC3", True), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi[mat]})
        gl["meshes"].append({"name": name, "primitives": prims})
        gl["nodes"].append({"name": name, "mesh": len(gl["meshes"]) - 1, "translation": places.get(name, np.zeros(3)).tolist()})
        gl["nodes"][0]["children"].append(len(gl["nodes"]) - 1)
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    while len(blob) % 4: blob.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    with open(path, "wb") as f: f.write(out)
    return out

def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()

def main():
    stone = paint_stone()
    paint_sheet(stone)
    build_throne(); build_debris(); build_wand()
    os.makedirs(OUT_TEX, exist_ok=True)
    stone.save(os.path.join(OUT_TEX, "throne_stone.png")); stone.resize((TILE * 4, TILE * 4), Image.NEAREST).save(os.path.join(OUT_TEX, "throne_stone_x4.png"))
    SHEET.save(os.path.join(OUT_TEX, "darkness_shadow_sheet.png")); SHEET.resize((SW * 3, SH * 3), Image.NEAREST).save(os.path.join(OUT_TEX, "darkness_shadow_sheet_x3.png"))
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    data = write_glb(OUT_GLB, png(stone), png(SHEET))
    with open(OUT_JSON, "w") as f: json.dump({"data": base64.b64encode(data).decode()}, f)
    print("triangles", sum(len(t) for m in PARTS.values() for t in m.values()), "bytes", len(data))

if __name__ == "__main__":
    main()
