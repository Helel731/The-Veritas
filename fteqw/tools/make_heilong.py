## The Veritas - builds Heilong, the black celestial lóng: The Darkness in the form of a long, wingless
## Chinese dragon, as a retro 3D model with hand-painted pixel textures.
##
## Run: python3 make_heilong.py
##
## He is about 9.7 m from nose to tail: a broad-browed head with a long, narrow muzzle, a powerful lower jaw
## (slightly open), small sharp teeth and two prominent upper fangs, two large glowing dark-crimson eyes,
## two branching black antlers, long black whiskers and a few chin tendrils, a flowing black mane along the
## neck, a long serpentine body of obsidian scales over a slightly lighter belly of graphite plates, a low
## crest of dark fins down the back, four clawed legs (four toes each, long curved claws) and a long tapering
## tail ending in a tuft of black hair.
##
## How he is made:
##  - Low-poly, flat-faceted shapes (about 8,000 triangles), every surface coloured from one 512 x 512 texture
##    painted texel by texel from a small dark palette, the light painted in from above, read without
##    smoothing so each texel stays a hard square.
##  - He is skinned to a real skeleton: a chain of 30 spine bones every 0.3 m from the neck to the tail's tip,
##    the head and its jaw, and three bones in each leg, so a page or an engine can bend him into S-curves and
##    coils by rules. At rest he lies straight, the head towards +Z, the body running back along -Z.
##  - The eyes are patches of their own that glow.
##
## It writes:
##   godot/darkness/lung/heilong.glb                 the model with its texture and skeleton, for the new engine
##   fteqw/tools/heilong_model.json                  the same file wrapped as text, for the preview page
##   fteqw/reference/heilong/heilong_texture.png     the painted texture sheet (and a x4 copy)
##
## Units are metres; Y is up.

import os, math, json, base64, io, struct, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_GLB = os.path.join(REPO, "godot", "darkness", "lung", "heilong.glb")
OUT_JSON = os.path.join(HERE, "heilong_model.json")
OUT_TEX = os.path.join(REPO, "fteqw", "reference", "heilong")

# ---------------------------------------------------------------------------------------------
# The palette
# ---------------------------------------------------------------------------------------------

def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

SCALE = [rgb(c) for c in ("#060609", "#0B0B0F", "#0F121A", "#1A1A20", "#2C2C33", "#5A5E66")]   # near-black, blue-black, charcoal, graphite, silver-grey
BELLY = [rgb(c) for c in ("#141418", "#1F1F25", "#2A2A30", "#34343B", "#44444C")]
HORN = [rgb(c) for c in ("#0C0B0E", "#17151A", "#24222A", "#34323B", "#45434C")]
MANE = [rgb(c) for c in ("#050506", "#0B0B0D", "#14151B", "#1E2433", "#2C3448")]                 # with blue-black lights
WHISK = [rgb(c) for c in ("#0B0B0D", "#18181C", "#2A2A30", "#55585F")]
CLAW = [rgb(c) for c in ("#0E0E11", "#1B1B1F", "#2C2C33", "#3A3A42", "#6A6A72")]
TOOTH = [rgb(c) for c in ("#6E685E", "#9E978A", "#BDB9B0", "#CFC7B4")]
MOUTH = [rgb(c) for c in ("#0C0708", "#1A1012", "#2A1418")]
EYE = [rgb(c) for c in ("#1A0204", "#2A0306", "#5A050A", "#8B0A12", "#B3121B", "#E0303A")]

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

def tone(ramp, l, x, y, spread=0.6):
    f = max(0.0, min(1.0, l)) * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.45 * spread
    return ramp[int(max(0, min(len(ramp) - 1, round(f))))]

# ---------------------------------------------------------------------------------------------
# The texture sheet
# ---------------------------------------------------------------------------------------------

W = H = 512
SHEET = Image.new("RGB", (W, H), (12, 12, 15))
PX = SHEET.load()
R = {"body": (0, 0, 96, 448), "head": (96, 0, 96, 96), "jaw": (192, 0, 64, 64), "mouth": (256, 0, 32, 32),
     "tooth": (288, 0, 16, 16), "eye": (304, 0, 32, 16), "horn": (336, 0, 32, 64), "mane": (368, 0, 32, 128),
     "whisker": (400, 0, 16, 64), "leg": (96, 96, 64, 64), "foot": (160, 96, 32, 32), "claw": (192, 96, 16, 32),
     "fin": (208, 96, 32, 32), "tongue": (240, 96, 16, 16)}

def uv(region, u, v):
    x, y, w, h = R[region]
    u = min(max(u, 0.0), 1.0); v = min(max(v, 0.0), 1.0)
    return ((x + 0.25 + u * (w - 0.5)) / W, (y + 0.25 + v * (h - 0.5)) / H)

def paint(region, fn):
    x0, y0, w, h = R[region]
    for y in range(h):
        for x in range(w):
            PX[x0 + x, y0 + y] = fn(x, y, w, h)

# ---------------------------------------------------------------------------------------------
# The skeleton
# ---------------------------------------------------------------------------------------------

BODY_Y = 0.95             # the spine's height at rest, so the feet stand on the ground
SEG, NSPINE = 0.30, 30
BONES = []                # name, parent, world position at rest
def bone(name, parent, pos):
    BONES.append((name, parent, np.array(pos, float)))
for i in range(NSPINE):
    bone("spine_%02d" % i, "spine_%02d" % (i - 1) if i else None, (0, BODY_Y, -i * SEG))
bone("head", "spine_00", (0, BODY_Y, 0.02))
bone("jaw", "head", (0, BODY_Y - 0.05, 0.32))
LEGS = {"FL": (5, 1), "FR": (5, -1), "RL": (17, 1), "RR": (17, -1)}
LEGPTS = {}
for k, (si, s) in LEGS.items():
    z = -si * SEG
    sh = (s * 0.22, BODY_Y - 0.10, z)
    el = (s * 0.34, BODY_Y - 0.38, z + 0.10)
    wr = (s * 0.32, BODY_Y - 0.64, z + 0.02)
    LEGPTS[k] = [np.array(p) for p in (sh, el, wr)]
    bone("leg_%s_1" % k, "spine_%02d" % si, sh); bone("leg_%s_2" % k, "leg_%s_1" % k, el); bone("leg_%s_3" % k, "leg_%s_2" % k, wr)
BI = {n: i for i, (n, _, _) in enumerate(BONES)}
BPOS = {n: p for n, _, p in BONES}

def spine_weights(z):
    """The two spine bones nearest a point along the body, and how much each moves it."""
    f = min(max(-z / SEG, 0.0), NSPINE - 1.0001)
    i = int(f); t = f - i
    return [("spine_%02d" % i, 1 - t), ("spine_%02d" % (i + 1), t)]

# ---------------------------------------------------------------------------------------------
# Geometry: flat triangles, each corner with its texture place and its bones
# ---------------------------------------------------------------------------------------------

TRIS = {"main": [], "eyes": []}

def tri(a, b, c, ta, tb, tc, wa, wb=None, wc=None, mat="main"):
    TRIS[mat].append(((np.array(a, float), ta, wa), (np.array(b, float), tb, wb or wa), (np.array(c, float), tc, wc or wa)))

def quad(a, b, c, d, ta, tb, tc, td, wa, wb=None, wc=None, wd=None, mat="main"):
    tri(a, b, c, ta, tb, tc, wa, wb, wc, mat); tri(a, c, d, ta, tc, td, wa, wc, wd, mat)

def band(rings, region, weights, closed=True, u_span=(0, 1), outward=True):
    """Joins rings of points into a band. weights: one bone list per ring. u runs round each ring, v along the band."""
    n, m = len(rings), len(rings[0])
    cols = m if closed else m - 1
    for i in range(n - 1):
        mid = (np.mean(rings[i], 0) + np.mean(rings[i + 1], 0)) / 2
        for k in range(cols):
            k2 = (k + 1) % m
            u0 = u_span[0] + (u_span[1] - u_span[0]) * k / cols
            u1 = u_span[0] + (u_span[1] - u_span[0]) * (k + 1) / cols
            v0, v1 = i / (n - 1), (i + 1) / (n - 1)
            a, b, c, d = rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]
            ta, tb, tc, td = uv(region, u0, v0), uv(region, u1, v0), uv(region, u1, v1), uv(region, u0, v1)
            wa = wb = weights[i]; wc = wd = weights[i + 1]
            nrm = np.cross(b - a, d - a)
            if outward and np.dot(nrm, (a + c) / 2 - mid) < 0:
                a, b, c, d, ta, tb, tc, td, wa, wb, wc, wd = a, d, c, b, ta, td, tc, tb, wa, wd, wc, wb
            quad(a, b, c, d, ta, tb, tc, td, wa, wb, wc, wd)

def cap(ring, centre, region, w, uvc=(0.5, 0.5)):
    t = uv(region, *uvc)
    away = centre - np.mean(ring, 0)
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        if np.dot(np.cross(b - a, centre - a), away) < 0: a, b = b, a
        tri(a, b, centre, t, t, t, w)

def frame(d):
    d = d / np.linalg.norm(d)
    a = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(a, d); u /= np.linalg.norm(u)
    return u, np.cross(d, u)

def tube(pts, radius, region, w, sides=6, flat=1.0, caps=(True, True), up=None):
    """A tube along points. w: one bone list for all, or a function of the point's index."""
    pts = [np.array(p, float) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        u, v = frame(d)
        r = radius(i / (len(pts) - 1)) if callable(radius) else radius
        rings.append([p + (u * math.cos(2 * math.pi * k / sides) * flat + v * math.sin(2 * math.pi * k / sides)) * r for k in range(sides)])
    ws = [w(i) if callable(w) else w for i in range(len(pts))]
    band(rings, region, ws)
    if caps[0]: cap(rings[0], pts[0] - (pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0]) * 0.002, region, ws[0])
    if caps[1]: cap(rings[-1], pts[-1] + (pts[-1] - pts[-2]) / np.linalg.norm(pts[-1] - pts[-2]) * 0.004, region, ws[-1], (0.5, 0.98))

def ribbon(pts, width, region, w, thick=0.01, up_hint=np.array([0, 1.0, 0])):
    """A flat strand (mane, tuft): four edges round, so it shows from every side."""
    pts = [np.array(p, float) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d)
        side = np.cross(up_hint, d); side /= (np.linalg.norm(side) + 1e-9)
        nrm = np.cross(d, side)
        t = i / (len(pts) - 1)
        ww, th = width(t), thick * (1 - 0.7 * t)
        rings.append([p + side * ww, p + nrm * th, p - side * ww, p - nrm * th])
    ws = [w(i) if callable(w) else w for i in range(len(pts))]
    band(rings, region, ws)

# ---------------------------------------------------------------------------------------------
# The body: from the neck to the tip of the tail
# ---------------------------------------------------------------------------------------------

BODY_SIDES = 12
LENGTH = (NSPINE - 1) * SEG

def body_radius(z):
    """Half-width and half-height of the body at distance -z behind the neck."""
    t = -z / LENGTH
    if t < 0.08: r = 0.20 + 0.10 * (t / 0.08)          # the neck swelling into the chest
    elif t < 0.45: r = 0.30 - 0.02 * ((t - 0.08) / 0.37)
    else: r = 0.28 * (1 - (t - 0.45) / 0.55) ** 1.25 + 0.025
    return r * 1.0, r * 0.92

def build_body():
    rings, ws = [], []
    steps = 64
    for i in range(steps + 1):
        z = -LENGTH * i / steps
        rx, ry = body_radius(z)
        ring = []
        for k in range(BODY_SIDES):
            th = 2 * math.pi * k / BODY_SIDES               # 0 = the top of the back, pi = the belly
            x, y = math.sin(th) * rx, math.cos(th) * ry
            if math.cos(th) < -0.5: y *= 0.92                # a flatter belly
            ring.append(np.array([x, BODY_Y + y, z]))
        rings.append(ring); ws.append(spine_weights(z))
    band(rings, "body", ws)
    cap(rings[-1], np.array([0, BODY_Y, -LENGTH - 0.03]), "body", ws[-1], (0.5, 0.99))

# ---------------------------------------------------------------------------------------------
# The head and jaw
# ---------------------------------------------------------------------------------------------

HB = BPOS["head"]
HEAD = [  # z ahead of the neck, half-width, height above the centre line, depth below it, centre lift
    (0.00, 0.20, 0.18, 0.16, 0.00), (0.14, 0.25, 0.23, 0.12, 0.02), (0.28, 0.28, 0.25, 0.07, 0.03),
    (0.40, 0.27, 0.24, 0.07, 0.03), (0.50, 0.21, 0.16, 0.07, 0.02), (0.60, 0.16, 0.11, 0.065, 0.0),
    (0.70, 0.15, 0.11, 0.06, 0.005), (0.80, 0.16, 0.13, 0.06, 0.02), (0.87, 0.14, 0.11, 0.055, 0.02)]
HEAD_SIDES = 14
EYE_Z, EYE_Y, EYE_X = 0.46, 0.085, 0.225
FACE = {}

def head_ring(z, rx, top, bot, lift):
    ring = []
    for k in range(HEAD_SIDES):
        th = 2 * math.pi * k / HEAD_SIDES                   # 0 = the crown, pi = under the head
        c, s = math.cos(th), math.sin(th)
        y = (top if c > 0 else bot) * c
        x = rx * s
        if c < -0.2: x *= 0.92                              # the head narrows towards the mouth
        ring.append(HB + np.array([x, y + lift, z]))
    return ring

def build_head():
    rings = [head_ring(*h) for h in HEAD]
    band(rings, "head", [[("head", 1.0)]] * len(rings))
    tip = HB + np.array([0, 0.01, 0.91])
    cap(rings[-1], tip, "head", [("head", 1.0)], (0.5, 0.97))
    # the brow ridge: a hard shelf over each eye, a few short ridges running back from it
    for s in (1, -1):
        a, b = HB + [s * 0.17, 0.20, 0.50], HB + [s * 0.27, 0.15, 0.34]
        c = HB + [s * 0.24, 0.25, 0.40]
        for p, q in ((a, b),):
            tri(p, q, c, uv("horn", .2, .2), uv("horn", .8, .2), uv("horn", .5, .8), [("head", 1.0)])
            tri(q, p, c, uv("horn", .8, .2), uv("horn", .2, .2), uv("horn", .5, .8), [("head", 1.0)])
        for j in range(3):                                  # cheek ridges, swept back
            r0 = HB + [s * (0.26 - 0.01 * j), -0.02 - 0.05 * j, 0.24 - 0.03 * j]
            tube([r0, r0 + [s * 0.05, 0.02, -0.16 - 0.04 * j]], lambda t: 0.025 * (1 - t) + 0.002, "horn", [("head", 1.0)], 4)
    # the eyes: large, glowing, under the brow
    for s in (1, -1):
        c = HB + np.array([s * EYE_X, EYE_Y, EYE_Z])
        n = np.array([s * 0.85, 0.12, 0.5]); n /= np.linalg.norm(n)
        side = np.cross(np.array([0, 1.0, 0]), n); side /= np.linalg.norm(side)
        up = np.cross(n, side)
        w, h = 0.055, 0.03
        c = c + n * 0.012
        u0 = 0 if s > 0 else 0.5
        quad(c - side * w - up * h, c + side * w - up * h, c + side * w * 0.8 + up * h, c - side * w * 1.1 + up * h,
             uv("eye", u0, 1), uv("eye", u0 + 0.5, 1), uv("eye", u0 + 0.5, 0), uv("eye", u0, 0), [("head", 1.0)], mat="eyes")
        FACE["eye_" + ("L" if s > 0 else "R")] = c
    # the mouth's dark roof
    roof = [HB + [s * rx * 0.8, -bot + lift + 0.004, z] for z, rx, top, bot, lift in HEAD[2:] for s in (1, -1)]
    for i in range(0, len(roof) - 2, 2):
        quad(roof[i], roof[i + 1], roof[i + 3], roof[i + 2], uv("mouth", 0, 0), uv("mouth", 1, 0), uv("mouth", 1, 1), uv("mouth", 0, 1), [("head", 1.0)])
    # upper teeth along the jaw's edge, and two great fangs
    for s in (1, -1):
        for j in range(7):
            z = 0.52 + 0.05 * j
            hz = [h for h in HEAD if h[0] <= z][-1]
            x = s * hz[1] * 0.8; y = -hz[3] + hz[4]
            fang = j == 4
            L = 0.09 if fang else 0.022 + 0.005 * (j % 2)
            base = HB + [x, y + 0.004, z]
            tube([base, base + [s * 0.004, -L * 0.6, 0.004], base + [-s * 0.004 * fang, -L, -0.01 * fang]],
                 lambda t, f=fang: (0.018 if f else 0.009) * (1 - t) + 0.0015, "tooth", [("head", 1.0)], 4)
    # whiskers: two long ones from the sides of the muzzle, a few short tendrils under the chin
    for s in (1, -1):
        root = HB + [s * 0.12, 0.02, 0.80]
        pts = [root]
        for i in range(1, 15):
            t = i / 14
            pts.append(root + [s * (0.12 * t + 0.35 * t * t), -0.08 * t - 0.18 * t * t + 0.06 * math.sin(t * 5), -1.2 * t + 0.15 * math.sin(t * 3)])
        tube(pts, lambda t: 0.022 * (1 - t) + 0.005, "whisker", [("head", 1.0)], 5, caps=(False, True))
    # antlers: long, curving back, with smaller tines; the two not quite alike
    rng = random.Random(9)
    for s in (1, -1):
        root = HB + [s * 0.13, 0.22, 0.20]
        main = []
        for i in range(12):
            t = i / 11
            main.append(root + [s * (0.06 * t + 0.10 * t * t), 0.32 * math.sin(t * 1.9) + 0.05 * t, -0.95 * t])
        tube(main, lambda t: 0.042 * (1 - t) ** 0.8 + 0.006, "horn", [("head", 1.0)], 6, caps=(True, True))
        for j, (t, L, up) in enumerate(((0.28, 0.30, 0.9), (0.52, 0.26, 0.7), (0.74, 0.22, 0.5))):
            i = int(t * 11)
            b = main[i]
            d = np.array([s * (0.25 + 0.1 * j), up, 0.15 - 0.15 * j]) + (np.array([s * 0.05, 0.05, 0.02]) if s < 0 else 0)
            d /= np.linalg.norm(d)
            tine = [b + d * L * q + [0, 0, -0.04 * q * q] for q in np.linspace(0, 1, 5)]
            tube(tine, lambda q: 0.022 * (1 - q) + 0.004, "horn", [("head", 1.0)], 5, caps=(False, True))

def build_jaw():
    """The lower jaw, hinged behind the eyes, with its own row of teeth and a dark tongue."""
    J = BPOS["jaw"]
    rings = []
    for z, rx, depth in ((0.30, 0.19, 0.11), (0.44, 0.17, 0.10), (0.58, 0.14, 0.09), (0.71, 0.13, 0.08), (0.84, 0.12, 0.065)):
        hz = [h for h in HEAD if h[0] <= z][-1]
        top = HB[1] - hz[3] + hz[4] - 0.006
        ring = []
        for k in range(10):
            th = 2 * math.pi * k / 10
            c, s = math.cos(th), math.sin(th)
            y = top - depth * (1 - c) / 2 - (0.01 if c < 0 else 0)
            ring.append(np.array([rx * s * (0.85 + 0.15 * (1 - c) / 2), y, HB[2] + z]))
        rings.append(ring)
    band(rings, "jaw", [[("jaw", 1.0)]] * len(rings))
    cap(rings[-1], np.array([0, rings[-1][5][1] + 0.02, HB[2] + 0.89]), "jaw", [("jaw", 1.0)])
    cap(rings[0], np.array([0, rings[0][5][1] + 0.03, HB[2] + 0.27]), "jaw", [("jaw", 1.0)])
    # the floor of the mouth and the tongue
    t0 = np.array([0, rings[1][0][1] - 0.01, HB[2] + 0.42])
    tube([t0, t0 + [0, 0.004, 0.16], t0 + [0, -0.004, 0.3]], lambda t: 0.04 * (1 - 0.6 * t), "tongue", [("jaw", 1.0)], 5, flat=0.35)
    for s in (1, -1):
        for j in range(6):
            z = 0.52 + 0.05 * j
            ring = rings[min(4, int((z - 0.30) / 0.16))]
            x = s * abs(ring[3][0]) * 0.82; y = ring[0][1]
            base = np.array([x, y - 0.004, HB[2] + z])
            L = 0.02 + 0.006 * (j % 2)
            tube([base, base + [0, L * 0.6, 0.004], base + [0, L, -0.006]], lambda t: 0.008 * (1 - t) + 0.0015, "tooth", [("jaw", 1.0)], 4)

# ---------------------------------------------------------------------------------------------
# Mane, crest and tail tuft
# ---------------------------------------------------------------------------------------------

def build_mane():
    rng = random.Random(4)
    # from the back of the skull and down the top of the neck, trailing back, drooping a little to each side
    for i in range(72):
        t = i / 71
        z0 = 0.22 - 1.9 * t
        side = (1 if i % 2 else -1) * rng.uniform(0.2, 1.0)
        if z0 > 0:
            root = HB + [side * 0.12, 0.20 - 0.1 * (0.22 - z0), z0]
            w = [("head", 1.0)]
        else:
            rx, ry = body_radius(z0)
            th = side * 0.6
            root = np.array([math.sin(th) * rx * 0.9, BODY_Y + math.cos(th) * ry * 0.95, z0])
            w = spine_weights(z0)
        L = rng.uniform(0.7, 1.25) * (1.0 - 0.35 * t)
        pts = [root]
        for q in range(1, 7):
            u = q / 6
            pts.append(root + [side * (0.16 * u + 0.16 * u * u), 0.16 * u - 0.18 * u * u, -L * u] + [0, 0.04 * math.sin(u * 5 + i), 0])
        wfun = (lambda j, w=w, z0=z0, pts=pts: w if z0 > 0 else spine_weights(pts[j][2]))
        ribbon(pts, lambda u: 0.08 * (1 - 0.75 * u) + 0.01, "mane", wfun, 0.02)
    # a low crest of dark fins from behind the mane to the tail
    for i in range(40):
        z = -2.2 - i * 0.16
        if z < -LENGTH + 0.4: break
        rx, ry = body_radius(z)
        h = 0.10 * (1 - i / 45) + 0.02
        a, b, c = np.array([0, BODY_Y + ry - 0.01, z + 0.07]), np.array([0, BODY_Y + ry - 0.01, z - 0.07]), np.array([0, BODY_Y + ry + h, z - 0.09])
        w = spine_weights(z)
        tri(a, b, c, uv("fin", 0, 1), uv("fin", 1, 1), uv("fin", .9, 0), w)
        tri(b, a, c, uv("fin", 1, 1), uv("fin", 0, 1), uv("fin", .9, 0), w)
    # the tail's tuft of black hair
    for i in range(16):
        z0 = -LENGTH + 0.35 - 0.04 * (i % 4)
        th = 2 * math.pi * i / 16
        rx, ry = body_radius(z0)
        root = np.array([math.sin(th) * rx, BODY_Y + math.cos(th) * ry, z0])
        L = 0.5 + 0.3 * ((i * 7) % 5) / 4
        pts = [root + [math.sin(th) * 0.12 * u, math.cos(th) * 0.08 * u - 0.05 * u * u, -L * u] for u in np.linspace(0, 1, 6)]
        ribbon(pts, lambda u: 0.04 * (1 - 0.8 * u) + 0.006, "mane", lambda j, pts=pts: spine_weights(max(pts[j][2], -LENGTH)), 0.01)

# ---------------------------------------------------------------------------------------------
# Legs and feet
# ---------------------------------------------------------------------------------------------

def build_legs():
    for k, (si, s) in LEGS.items():
        sh, el, wr = LEGPTS[k]
        b1, b2, b3 = "leg_%s_1" % k, "leg_%s_2" % k, "leg_%s_3" % k
        root = sh + [-s * 0.06, 0.06, 0]
        tube([root, sh, (sh + el) / 2 + [s * 0.02, 0, 0], el], lambda t: 0.13 - 0.035 * t, "leg", lambda i: [(b1, 1.0)] if i < 3 else [(b1, 0.5), (b2, 0.5)], 7, caps=(False, False))
        tube([el, (el + wr) / 2, wr], lambda t: 0.09 - 0.03 * t, "leg", lambda i: [(b2, 1.0)] if i < 2 else [(b2, 0.4), (b3, 0.6)], 7, caps=(False, False))
        # a scaled pad of a foot, four toes reaching forward and a fifth behind, each with a long curved claw
        palm = wr + [0, -0.06, 0.05]
        tube([wr, palm], lambda t: 0.05, "foot", [(b3, 1.0)], 6, caps=(False, True))
        for j, a in enumerate((-0.55, -0.18, 0.18, 0.55, math.pi)):
            d = np.array([math.sin(a), 0, math.cos(a)])
            back = j == 4
            t0 = palm + d * 0.03 + [0, -0.02, 0]
            t1 = t0 + d * (0.08 if not back else 0.05) + [0, -0.03, 0]
            tube([t0, t1], 0.02, "foot", [(b3, 1.0)], 5, caps=(True, False))
            claw = [t1 + d * 0.11 * q + [0, 0.02 * q - 0.07 * q * q, 0] for q in np.linspace(0, 1, 5)]
            tube(claw, lambda q: 0.017 * (1 - q) + 0.002, "claw", [(b3, 1.0)], 5, caps=(False, True))

# ---------------------------------------------------------------------------------------------
# Painting
# ---------------------------------------------------------------------------------------------

def paint_all():
    # the body: overlapping scales above, horizontal belly plates below, lit from above
    def bodypix(x, y, w, h):
        th = (x + 0.5) / w * 2 * math.pi
        c = math.cos(th)
        belly = c < -0.62
        light = 0.15 + 0.55 * max(0.0, c * 0.75 + 0.25) + 0.25 * max(0.0, -c) * belly   # nearly black on top, charcoal on the sides
        if belly:
            row = y % 7
            l = 0.45 + 0.25 * (row <= 1) - 0.35 * (row == 6) - 0.1 * abs(c + 1)
            return tone(BELLY, l, x, y)
        # scales in offset rows: a dark rim round the bottom of each, a light catch at its upper edge
        sy, sx = y % 5, (x + (y // 5) * 3) % 6
        rim = sy == 4 or (sy >= 3 and sx in (0, 5))
        catch = sy == 0 and 1 <= sx <= 3
        l = light * 0.5 + (0.18 if catch else 0) - (0.22 if rim else 0)
        if abs(c) > 0.85 and c > 0 and catch and (x + y) % 3 == 0: l += 0.25            # silver glints along the ridge of the back
        ramp = SCALE if c > 0.2 else SCALE[1:]
        return tone(ramp, l, x, y, 0.4)
    paint("body", bodypix)
    def headpix(x, y, w, h):
        th = (x + 0.5) / w * 2 * math.pi
        c = math.cos(th)
        v = (y + 0.5) / h
        z = HEAD[0][0] + (HEAD[-1][0] - HEAD[0][0]) * v
        l = 0.2 + 0.5 * max(0, c)
        sy, sx = y % 4, (x + (y // 4) * 2) % 5
        if sy == 3: l -= 0.15
        if sy == 0 and sx in (1, 2): l += 0.12
        # dark-red shadow round the eyes, as if they lit the scales from within
        for s in (1, -1):
            ex = math.atan2(s * EYE_X, EYE_Y) % (2 * math.pi)
            de = abs(((th - ex + math.pi) % (2 * math.pi)) - math.pi)
            if de < 0.35 and abs(z - EYE_Z) < 0.09:
                k = (1 - de / 0.35) * (1 - abs(z - EYE_Z) / 0.09)
                if k > 0.35: return EYE[1] if k < 0.6 else EYE[2]
        # nostrils near the tip
        if z > 0.9 and abs(math.sin(th)) > 0.35 and c > 0.2 and abs(math.sin(th)) < 0.6: return SCALE[0]
        return tone(SCALE, l, x, y, 0.4)
    paint("head", headpix)
    paint("jaw", lambda x, y, w, h: tone(BELLY if abs(((x + 0.5) / w) - 0.5) < 0.2 else SCALE, 0.3 + 0.25 * math.sin((x + 0.5) / w * math.pi) - (0.15 if y % 5 == 4 else 0), x, y))
    paint("mouth", lambda x, y, w, h: tone(MOUTH, 0.3 + 0.2 * ((x * 3 + y) % 5 == 0), x, y))
    paint("tongue", lambda x, y, w, h: tone(MOUTH, 0.6 + 0.3 * math.sin(x / w * math.pi), x, y))
    paint("tooth", lambda x, y, w, h: tone(TOOTH, 0.4 + 0.5 * math.sin(x / w * math.pi) - 0.3 * (y / h), x, y))
    paint("horn", lambda x, y, w, h: tone(HORN, 0.25 + 0.45 * math.sin(x / w * math.pi) + (0.2 if (y % 6 == 0 and x % 3) else 0) - 0.15 * (y / h), x, y))
    def manepix(x, y, w, h):
        c = ((x * 5 + (x // 3) * 11) % 9) / 9
        l = 0.25 + 0.35 * c + 0.25 * math.sin(x / w * math.pi) + 0.12 * math.sin(y * 0.3 + x)
        if x % 5 == 0 and (x + y) % 6 < 2: l -= 0.3
        return tone(MANE, l, x, y)
    paint("mane", manepix)
    paint("whisker", lambda x, y, w, h: tone(WHISK, 0.25 + 0.5 * math.sin(x / w * math.pi) + (0.2 if y % 9 == 0 else 0), x, y))
    def legpix(x, y, w, h):
        th = (x + 0.5) / w * 2 * math.pi
        sy, sx = y % 5, (x + (y // 5) * 3) % 6
        l = 0.25 + 0.35 * max(0, math.cos(th)) + (0.15 if sy == 0 and 1 <= sx <= 3 else 0) - (0.2 if sy == 4 else 0)
        return tone(SCALE[1:], l, x, y)
    paint("leg", legpix)
    paint("foot", lambda x, y, w, h: tone(SCALE[1:], 0.3 + 0.3 * math.sin(x / w * math.pi) - (0.2 if y % 4 == 3 else 0), x, y))
    paint("claw", lambda x, y, w, h: tone(CLAW, 0.2 + 0.55 * math.sin(x / w * math.pi) * (1 - 0.5 * y / h) + (0.25 if x == w // 2 - 2 and y < h * 0.6 else 0), x, y))
    paint("fin", lambda x, y, w, h: tone(HORN, 0.2 + 0.4 * (1 - y / h) + (0.2 if x % 5 == 0 else 0), x, y))
    def eyepix(x, y, w, h):
        ex = x % 16
        dx, dy = (ex - 7.5) / 7.5, (y - 7.5) / 7.5
        d = math.sqrt(dx * dx * 0.9 + dy * dy)
        if abs(dx) < 0.13 and abs(dy) < 0.75: return EYE[2]          # a slit of darker red, the pupil
        if d < 0.3: return EYE[5]
        if d < 0.55: return EYE[4]
        if d < 0.8: return EYE[3]
        if d < 0.95: return EYE[2]
        return EYE[1]
    paint("eye", eyepix)

# ---------------------------------------------------------------------------------------------
# Writing the skinned model
# ---------------------------------------------------------------------------------------------

def write_glb(path, png):
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_heilong.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
          "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [], "skins": [],
          "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
          "textures": [{"source": 0, "sampler": 0}], "images": []}
    blob = bytearray()
    def view(data, target=None):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target: v["target"] = target
        gl["bufferViews"].append(v); return len(gl["bufferViews"]) - 1
    def acc(a, typ, comp=5126, minmax=False):
        a = np.asarray(a, np.float32 if comp == 5126 else np.uint16)
        d = {"bufferView": view(a.tobytes(), 34962 if typ != "MAT4" else None), "componentType": comp, "count": len(a), "type": typ}
        if minmax: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        gl["accessors"].append(d); return len(gl["accessors"]) - 1
    gl["images"].append({"bufferView": view(png), "mimeType": "image/png", "name": "heilong_texture"})
    gl["materials"].append({"name": "heilong", "doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.75}})
    gl["materials"].append({"name": "heilong_eyes", "doubleSided": True, "emissiveTexture": {"index": 0}, "emissiveFactor": [1.0, 1.0, 1.0],
                            "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.5}})
    # nodes: 0 the root, 1 the mesh, then the bones
    gl["nodes"].append({"name": "heilong", "children": [1, 2]})
    gl["nodes"].append({"name": "heilong_mesh", "mesh": 0, "skin": 0})
    first = 2
    for i, (name, par, pos) in enumerate(BONES):
        local = pos - (BPOS[par] if par else 0)
        gl["nodes"].append({"name": name, "translation": local.tolist()})
    for i, (name, par, pos) in enumerate(BONES):
        if par: gl["nodes"][first + BI[par]].setdefault("children", []).append(first + i)
    ibm = []
    for name, par, pos in BONES:
        m = np.eye(4); m[0:3, 3] = -pos
        ibm.append(m.T.reshape(-1))                            # column-major
    gl["skins"].append({"name": "heilong_skeleton", "joints": [first + i for i in range(len(BONES))], "skeleton": first,
                        "inverseBindMatrices": acc(ibm, "MAT4")})
    prims = []
    for mi, mat in enumerate(("main", "eyes")):
        P, N, T, J, Wt = [], [], [], [], []
        for (a, ta, wa), (b, tb, wb), (c, tc, wc) in TRIS[mat]:
            n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
            if ln < 1e-12: continue
            n /= ln
            for p, t, w in ((a, ta, wa), (b, tb, wb), (c, tc, wc)):
                w = [(BI[bn], wt) for bn, wt in w if wt > 1e-4][:4]
                s = sum(wt for _, wt in w)
                j4 = [bi for bi, _ in w] + [0] * (4 - len(w)); w4 = [wt / s for _, wt in w] + [0.0] * (4 - len(w))
                P.append(p); N.append(n); T.append(t); J.append(j4); Wt.append(w4)
        prims.append({"attributes": {"POSITION": acc(P, "VEC3", minmax=True), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2"),
                                     "JOINTS_0": acc(J, "VEC4", 5123), "WEIGHTS_0": acc(Wt, "VEC4")}, "material": mi})
    gl["meshes"].append({"name": "heilong", "primitives": prims})
    gl["nodes"][0]["extras"] = {"eye_L": FACE["eye_L"].tolist(), "eye_R": FACE["eye_R"].tolist(), "length": float(LENGTH + 1.05),
                                "spine": NSPINE, "segment": SEG}
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    while len(blob) % 4: blob.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    with open(path, "wb") as f: f.write(out)
    return out

def main():
    build_body(); build_head(); build_jaw(); build_mane(); build_legs()
    paint_all()
    os.makedirs(OUT_TEX, exist_ok=True)
    SHEET.save(os.path.join(OUT_TEX, "heilong_texture.png"))
    SHEET.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(OUT_TEX, "heilong_texture_x2.png"))
    buf = io.BytesIO(); SHEET.save(buf, "PNG")
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    data = write_glb(OUT_GLB, buf.getvalue())
    with open(OUT_JSON, "w") as f: json.dump({"data": base64.b64encode(data).decode()}, f)
    print("triangles", sum(len(t) for t in TRIS.values()), "bytes", len(data))

if __name__ == "__main__":
    main()
