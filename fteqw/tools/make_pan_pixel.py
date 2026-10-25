## The Veritas - builds Pan, the dark god of the wild, as a retro 3D pixel-art model.
##
## Run: python3 make_pan_pixel.py
##
## He is a slender, pale-skinned woodland god: porcelain skin shaded with grey and lavender, glowing crimson
## eyes, long near-black hair to the middle of his back, a wreath of laurel and ivy, two curved goat horns,
## a short dark goatee, pointed faun's ears, a dark forest-green tunic with a weathered leather belt, and
## below the hem the furred shins and small cloven hooves of a faun.
##
## How he is made:
##  - The shapes are low-poly and faceted on purpose (every face flat-shaded), as in the dark 3D RPGs of old.
##  - Every surface is coloured by one small texture sheet (256 x 256), painted here pixel by pixel from a
##    limited palette. Each part's patch is painted from the 3D shape it wraps, so the light and shade in the
##    pixels (lit from the upper left, as a pixel artist would) fall where the shape turns.
##  - The texture is read without smoothing, so each texel stays a hard square.
##  - The eyes are two tiny patches of their own that glow.
##  - Parts hang on a tree of joints (hips, chest, neck, head, arms, legs) so a page can move him by rules.
##
## It writes:
##   godot/darkness/pan/pan_pixel.glb          the model with its texture, for the new engine
##   fteqw/tools/pan_pixel_model.json           the same file wrapped as text, for the preview page
##   fteqw/reference/pan_pixel/pan_pixel_texture.png   the painted texture sheet, enlarged copy beside it
##
## Units are metres; Y is up and he faces +Z.

import os, math, json, base64, io, struct, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_GLB = os.path.join(REPO, "godot", "darkness", "pan", "pan_pixel.glb")
OUT_JSON = os.path.join(HERE, "pan_pixel_model.json")
OUT_TEX = os.path.join(REPO, "fteqw", "reference", "pan_pixel")

# ---------------------------------------------------------------------------------------------
# The palette: every colour he is painted with
# ---------------------------------------------------------------------------------------------

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# The original Pan's colours (the user's choice, 25 October 2026): every ramp is built from them, with only
# darker and lighter steps blended from the same colours so the shading has room to work.
ORIG = {"skin": "#E6DFD8", "skin_shade": "#BDB2B4", "lips": "#7A6268", "coat": "#0D0C0E", "sheen": "#1F1C22",
        "hair": "#0B0A0C", "hoof": "#060506", "horn": "#141215", "horn_tip": "#050405", "eye": "#C3141D",
        "pine": "#1E2A1E", "pine_lit": "#2D3B2A", "ivy": "#24331F", "stem": "#1A1410", "reed": "#3B2416",
        "reed_dark": "#2A180E", "band": "#22150C", "reed_mouth": "#0E0805", "cord": "#1A1714"}

def mix(a, b, t):
    a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))

def dim(c, k):
    c = rgb(c) if isinstance(c, str) else c
    return tuple(int(round(min(255, v * k))) for v in c)

O = {k: rgb(v) for k, v in ORIG.items()}
SKIN = [dim(O["skin_shade"], 0.62), dim(O["skin_shade"], 0.8), O["skin_shade"], mix(O["skin_shade"], O["skin"], 0.5), O["skin"], mix(O["skin"], (255, 255, 255), 0.35)]
HAIR = [O["horn_tip"], O["hair"], mix(O["hair"], O["sheen"], 0.45), O["sheen"], dim(O["sheen"], 1.4)]
TUNIC = [dim(O["pine"], 0.55), O["pine"], O["ivy"], O["pine_lit"], dim(O["pine_lit"], 1.3)]
TRIM = [O["stem"], O["reed_dark"], O["reed"]]
LEATHER = [O["reed_mouth"], O["band"], O["reed_dark"], O["reed"], dim(O["reed"], 1.3)]
BONE = [O["skin_shade"], O["skin"]]
HORN = [O["horn_tip"], mix(O["horn_tip"], O["horn"], 0.5), O["horn"], O["sheen"], dim(O["sheen"], 1.35)]
LEAF = [dim(O["pine"], 0.6), O["pine"], O["ivy"], O["pine_lit"], dim(O["pine_lit"], 1.35), dim(O["pine_lit"], 1.65)]
BRANCH = [dim(O["stem"], 0.55), O["stem"], dim(O["stem"], 1.6)]
FUR = [O["hoof"], O["coat"], mix(O["coat"], O["sheen"], 0.5), O["sheen"], dim(O["sheen"], 1.35)]
HOOF = [dim(O["hoof"], 0.5), O["hoof"], mix(O["hoof"], O["coat"], 1.0), dim(O["coat"], 1.9)]
EYE = [O["horn_tip"], dim(O["eye"], 0.32), dim(O["eye"], 0.62), O["eye"], dim(O["eye"], 1.2), mix(O["eye"], (255, 255, 255), 0.3)]
LIP = [dim(O["lips"], 0.85), O["lips"]]
BERRY = [O["coat"], O["sheen"]]

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
LIGHT = np.array([-0.45, 0.55, 0.70]); LIGHT = LIGHT / np.linalg.norm(LIGHT)

def tone(ramp, l, x, y, spread=1.0):
    """Picks a colour from a ramp for light level l (0..1), dithering between steps on a 4 x 4 grid."""
    f = max(0.0, min(1.0, l)) * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.45 * spread
    return ramp[int(max(0, min(len(ramp) - 1, round(f))))]

def lam(n, ambient=0.28):
    n = np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-9)
    return ambient + (1 - ambient) * max(0.0, float(np.dot(n, LIGHT)))

# ---------------------------------------------------------------------------------------------
# The texture sheet and where each part's patch lies on it (x, y, width, height in texels)
# ---------------------------------------------------------------------------------------------

W = H = 256
SHEET = Image.new("RGB", (W, H), (20, 18, 22))
PX = SHEET.load()
R = {
    "head": (0, 0, 64, 48), "neck": (0, 48, 32, 16), "torso": (32, 48, 32, 32), "arm": (0, 64, 32, 32),
    "hand": (0, 96, 32, 16), "finger": (32, 80, 16, 16), "ear": (48, 80, 16, 16), "nose": (32, 96, 16, 16),
    "thigh": (0, 112, 32, 16), "tunic": (64, 0, 64, 64), "belt": (64, 64, 64, 8), "toggle": (64, 72, 8, 8),
    "hair_cap": (128, 0, 64, 32), "hair_long": (128, 32, 64, 64), "lock": (192, 64, 16, 64),
    "horn": (192, 0, 16, 32), "laurel": (208, 0, 16, 16), "ivy": (224, 0, 16, 16), "branch": (240, 0, 16, 16),
    "berry": (240, 16, 8, 8), "fur": (192, 32, 32, 32), "hoof": (224, 32, 16, 16), "eye": (240, 32, 16, 8),
    "goatee": (240, 48, 16, 16), "strap": (64, 80, 32, 8),
}

def uv(region, u, v):
    """A point in a part's patch (u, v from 0 to 1) as texture coordinates on the sheet."""
    x, y, w, h = R[region]
    u = min(max(u, 0.0), 1.0); v = min(max(v, 0.0), 1.0)
    return ((x + 0.25 + u * (w - 0.5)) / W, (y + 0.25 + v * (h - 0.5)) / H)

def paint(region, fn):
    x0, y0, w, h = R[region]
    for y in range(h):
        for x in range(w):
            PX[x0 + x, y0 + y] = fn(x, y, w, h)

# ---------------------------------------------------------------------------------------------
# Geometry: flat-shaded triangles, gathered per joint and material
# ---------------------------------------------------------------------------------------------

JOINTS = [  # name, parent, pivot (metres)
    ("hips", None, (0.0, 0.97, 0.0)),
    ("chest", "hips", (0.0, 1.22, 0.0)),
    ("neck", "chest", (0.0, 1.50, 0.0)),
    ("head", "neck", (0.0, 1.585, 0.008)),
    ("arm_L", "chest", (0.172, 1.448, -0.005)), ("fore_L", "arm_L", (0.212, 1.168, -0.02)), ("hand_L", "fore_L", (0.236, 0.912, 0.022)),
    ("arm_R", "chest", (-0.172, 1.448, -0.005)), ("fore_R", "arm_R", (-0.212, 1.168, -0.02)), ("hand_R", "fore_R", (-0.236, 0.912, 0.022)),
    ("thigh_L", "hips", (0.085, 0.95, 0.0)), ("shin_L", "thigh_L", (0.092, 0.52, 0.012)),
    ("thigh_R", "hips", (-0.085, 0.95, 0.0)), ("shin_R", "thigh_R", (-0.092, 0.52, 0.012)),
]
PIVOT = {n: np.array(p) for n, _, p in JOINTS}
PARTS = {}   # (joint, material) -> list of (pos, uv) triangles

def tri(joint, a, b, c, ta, tb, tc, mat="pan"):
    PARTS.setdefault((joint, mat), []).append((np.array(a, float), np.array(b, float), np.array(c, float), ta, tb, tc))

def quad(joint, a, b, c, d, ta, tb, tc, td, mat="pan"):
    tri(joint, a, b, c, ta, tb, tc, mat); tri(joint, a, c, d, ta, tc, td, mat)

def frame(d):
    d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, a); u /= np.linalg.norm(u)
    return u, np.cross(u, d)

def loft(joint, rings, region, sides, caps=(False, True), mat="pan", u0=0.5):
    """Rings of points (each a list of `sides` points, going round from the front) joined into a band.
    The patch's u runs round (the front at u0) and v runs from the first ring (v=0, the top row) to the last.
    Every face is turned to look outwards, away from the band's middle."""
    n = len(rings)
    centres = [np.mean(r, 0) for r in rings]
    def q(a, b, c, d, ta, tb, tc, td, mid):
        nrm = np.cross(b - a, d - a)
        if np.dot(nrm, (a + b + c + d) / 4 - mid) < 0:
            a, b, c, d, ta, tb, tc, td = a, d, c, b, ta, td, tc, tb
        quad(joint, a, b, c, d, ta, tb, tc, td, mat)
    for i in range(n - 1):
        for k in range(sides):
            k2 = k + 1
            ua, ub = (k / sides + u0) , (k2 / sides + u0)
            if ua >= 1: ua -= 1; ub -= 1
            va, vb = i / (n - 1), (i + 1) / (n - 1)
            a, b = rings[i][k % sides], rings[i][k2 % sides]
            c, d = rings[i + 1][k2 % sides], rings[i + 1][k % sides]
            q(a, b, c, d, uv(region, ua, va), uv(region, ub, va), uv(region, ub, vb), uv(region, ua, vb), (centres[i] + centres[i + 1]) / 2)
    for end, idx, v, other in ((caps[0], 0, 0.02, 1), (caps[1], n - 1, 0.98, n - 2)):
        if not end: continue
        ring = rings[idx]; c = np.mean(ring, 0); away = c - centres[other]
        for k in range(sides):
            a, b = ring[k], ring[(k + 1) % sides]
            if np.dot(np.cross(b - a, c - a), away) < 0: a, b = b, a
            t = uv(region, (k + 0.5) / sides, v)
            tri(joint, a, b, c, t, t, t, mat)

def ellipse_rings(spec, sides, shape=None):
    """spec: list of (y, rx, rz, cz) -> rings round the Y axis, the first point at the front (+Z)."""
    rings = []
    for y, rx, rz, cz in spec:
        ring = []
        for k in range(sides):
            th = 2 * math.pi * k / sides
            x, z = math.sin(th) * rx, math.cos(th) * rz + cz
            p = np.array([x, y, z])
            if shape: p = shape(p, th, y)
            ring.append(p)
        rings.append(ring)
    return rings

def tube(joint, pts, radii, region, sides=6, flat=1.0, caps=(True, True), mat="pan", up=None):
    rings = []
    pts = [np.array(p, float) for p in pts]
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        u, w = frame(d) if up is None else (np.cross(d / np.linalg.norm(d), up) / np.linalg.norm(np.cross(d / np.linalg.norm(d), up)), None)
        if w is None: w = np.cross(u, d / np.linalg.norm(d))
        r = radii(i / (len(pts) - 1)) if callable(radii) else radii
        rings.append([p + (w * math.cos(2 * math.pi * k / sides) * flat + u * math.sin(2 * math.pi * k / sides)) * r for k in range(sides)])
    loft(joint, rings, region, sides, caps, mat)

# ---------------------------------------------------------------------------------------------
# The head: an elegant, narrow-jawed face with high cheekbones
# ---------------------------------------------------------------------------------------------

HB = PIVOT["head"]                       # the head's base (under the chin's line)
HEAD = [  # y above the head's base, half-width, half-depth, forward shift
    (0.000, 0.020, 0.018, 0.058), (0.016, 0.036, 0.030, 0.052), (0.040, 0.049, 0.048, 0.033), (0.066, 0.057, 0.060, 0.019),
    (0.094, 0.064, 0.070, 0.010), (0.116, 0.068, 0.076, 0.006), (0.134, 0.069, 0.080, 0.004), (0.152, 0.070, 0.082, 0.002),
    (0.180, 0.068, 0.083, -0.002), (0.208, 0.060, 0.077, -0.005), (0.230, 0.040, 0.054, -0.007), (0.243, 0.010, 0.014, -0.007),
]
HEAD_SIDES = 12
EYE_Y, EYE_X = 0.122, 0.030
FACE = {}

def head_shape(p, th, y):
    # cheekbones stand out a touch; the jaw is narrow, a soft plane runs down each cheek
    q = p.copy()
    if 0.09 < y < 0.13 and abs(math.sin(th)) > 0.5 and math.cos(th) > 0:
        q[0] *= 1.06
    return q

def head_point(th, yy):
    """The head's surface at angle th and height yy (above the base), for painting the face."""
    ys = [s[0] for s in HEAD]
    yy = min(max(yy, ys[0]), ys[-1])
    i = max(0, min(len(ys) - 2, np.searchsorted(ys, yy) - 1))
    f = (yy - ys[i]) / (ys[i + 1] - ys[i])
    a, b = HEAD[i], HEAD[i + 1]
    rx, rz, cz = [a[j] + (b[j] - a[j]) * f for j in (1, 2, 3)]
    return np.array([math.sin(th) * rx, yy, math.cos(th) * rz + cz]), np.array([math.sin(th) / rx, 0.0, math.cos(th) / rz])

def build_head():
    rings = ellipse_rings([(HB[1] + y, rx, rz, HB[2] + cz) for y, rx, rz, cz in HEAD], HEAD_SIDES, head_shape)
    rings = rings[::-1]                   # from the crown down, so the top row of the patch is the crown
    loft("head", rings, "head", HEAD_SIDES, caps=(True, True))
    # the nose: a straight, slightly angular wedge
    fz = HB[2] + 0.002 + 0.082
    top, tip = HB + [0, 0.140, 0.082], HB + [0, 0.098, 0.103]
    bl, br, under = HB + [0.012, 0.096, 0.080], HB + [-0.012, 0.096, 0.080], HB + [0, 0.090, 0.086]
    n = lambda u, v: uv("nose", u, v)
    tri("head", top, br, tip, n(.5, 0), n(0, 1), n(.5, .9))
    tri("head", top, tip, bl, n(.5, 0), n(.5, .9), n(1, 1))
    tri("head", tip, br, under, n(.5, .9), n(.1, 1), n(.5, 1))
    tri("head", tip, under, bl, n(.5, .9), n(.5, 1), n(.9, 1))
    # pointed faun's ears, swept up and back
    for s in (1, -1):
        root_t, root_b, root_back = HB + [s * 0.064, 0.136, 0.008], HB + [s * 0.063, 0.104, 0.014], HB + [s * 0.061, 0.122, -0.012]
        tip = HB + [s * 0.086, 0.166, -0.030]
        e = lambda u, v: uv("ear", u, v)
        for a, b in ((root_t, root_b), (root_b, root_back), (root_back, root_t)):
            if s < 0: a, b = b, a
            tri("head", a, b, tip, e(0.2, 1), e(0.8, 1), e(0.5, 0))
    # the goatee: short and dark, a pointed tuft under the chin
    g = lambda u, v: uv("goatee", u, v)
    c0 = HB + [0, 0.012, 0.076]
    l, r, back, tip = HB + [0.010, 0.020, 0.062], HB + [-0.010, 0.020, 0.062], HB + [0, 0.016, 0.050], HB + [0, 0.002, 0.063]
    for a, b in ((r, c0), (c0, l), (l, back), (back, r)):
        tri("head", a, b, tip, g(0, 0), g(1, 0), g(0.5, 1))
    # the eyes: two small glowing patches set into the sockets
    for s in (1, -1):
        cx = s * EYE_X
        p, nrm = head_point(math.asin(cx / 0.069), EYE_Y)
        c = HB + p + nrm / np.linalg.norm(nrm) * 0.0012
        w, h = 0.011, 0.0045
        side = np.array([1.0, 0, -0.35 * s * 1.0]); side /= np.linalg.norm(side)
        up = np.array([0, 1.0, 0])
        u0 = 0 if s > 0 else 0.5
        quad("head", c - side * w - up * h, c + side * w - up * h, c + side * w + up * h, c - side * w + up * h,
             uv("eye", u0, 1), uv("eye", u0 + 0.5, 1), uv("eye", u0 + 0.5, 0), uv("eye", u0, 0), mat="eyes")
        FACE["eye_" + ("L" if s > 0 else "R")] = c

def paint_head():
    """The face, painted from the head's own shape: light and shade by the surface's turn, sockets, brows,
    the narrow mouth, a red glow round the eyes, the goatee on the chin."""
    x0, y0, w, h = R["head"]
    ys = [s[0] for s in HEAD][::-1]      # v=0 at the crown
    for py in range(h):
        fi = py / (h - 1) * (len(ys) - 1)
        i = min(int(fi), len(ys) - 2); f = fi - i
        yy = ys[i] + (ys[i + 1] - ys[i]) * f
        for px in range(w):
            th = ((px + 0.5) / w - 0.5) * 2 * math.pi
            p, nrm = head_point(th, yy)
            l = lam(nrm)
            fx, fy = p[0], p[1]
            front = math.cos(th) > 0.2
            col = None
            # eye sockets: a soft shadow round each eye, warmed by the eyes' red light
            for s in (1, -1):
                dx, dy = (fx - s * EYE_X) / 0.016, (fy - EYE_Y) / 0.010
                d2 = dx * dx + dy * dy
                if front and d2 < 1.0:
                    l -= 0.20 * (1 - d2)
                    if d2 < 0.45: col = tone([SKIN[1], (150, 90, 110), (170, 70, 80)], 0.4 + 0.6 * (0.45 - d2) / 0.45, px, py)
            # brows: dark, low and straight, angled down at the inner end (quiet menace)
            if front and abs(fy - (0.138 + 0.005 * (abs(fx) - 0.01) / 0.03)) < 0.0028 and 0.009 < abs(fx) < 0.042:
                col = HAIR[3] if abs(fx) > 0.016 else HAIR[2]
            # beneath the cheekbones, a hollow
            if front and 0.07 < fy < 0.095 and 0.03 < abs(fx) < 0.06:
                l -= 0.12
            # the mouth: a thin, closed line, the lips barely coloured
            if front and abs(fy - 0.050) < 0.0016 and abs(fx) < 0.015:
                col = SKIN[0]
            elif front and 0.0516 <= fy < 0.055 and abs(fx) < 0.013:
                col = LIP[0]
            elif front and 0.0425 <= fy < 0.0484 and abs(fx) < 0.011:
                col = LIP[1]
            # the moustache: full over the upper lip, the ends drooping to the corners of the mouth
            mx = abs(fx)
            if front and mx < 0.022 and 0.0545 + 0.10 * max(0, mx - 0.014) <= fy < 0.0655 - 0.25 * max(0, mx - 0.014):
                col = tone(HAIR[1:], 0.35 + 0.4 * lam(nrm) + 0.15 * ((px * 2 + py) % 4 == 0) - 0.2 * (fy < 0.057), px, py)
            # the goatee: chin and below the lower lip, short and dark
            if math.cos(th) > 0.6 and 0.012 < fy < 0.0425 and abs(fx) < (0.006 + 0.32 * (fy - 0.012) if fy < 0.032 else 0.0124 - 0.55 * (fy - 0.032)):
                col = tone(HAIR[1:], 0.3 + 0.45 * lam(nrm) + 0.15 * ((px + py) % 3 == 0), px, py)
            # under the jaw and round the neck: the deepest shade
            if fy < 0.02 and not front:
                l -= 0.15
            if col is None:
                col = tone(SKIN, 0.08 + 0.80 * l, px, py, 0.6)
            PX[x0 + px, y0 + py] = col

# ---------------------------------------------------------------------------------------------
# Hair, horns and the wreath
# ---------------------------------------------------------------------------------------------

def build_hair():
    # the cap over the crown and back of the head, its hairline high on the forehead
    spec = [(HB[1] + y, rx * 1.09 + 0.004, rz * 1.08 + 0.004, HB[2] + cz - 0.003) for y, rx, rz, cz in HEAD[4:]]
    def hairline(p, th, y):
        c = math.cos(th)
        line = HB[1] + 0.178 - 0.075 * max(0, -c) - 0.03 * max(0, 1 - abs(c) * 1.6)
        q = p.copy()
        if y < line and c > -0.3:
            q[1] = line
            pp, nn = head_point(th, line - HB[1])
            q[0], q[2] = pp[0] * 1.09, HB[2] + pp[2] * 1.08 - 0.003
        return q
    rings = ellipse_rings(spec, 16, hairline)[::-1]
    loft("head", rings, "hair_cap", 16, caps=(True, False))
    # the long fall down the back: a thick, wavy half-curtain from the back of the head to mid back
    rings, n = [], 10
    for i in range(n + 1):
        t = i / n
        y = HB[1] + 0.13 - 0.64 * t
        half = 0.074 + 0.10 * math.sin(min(t * 2.2, 1.0) * math.pi / 2) - 0.03 * max(0, t - 0.7)
        depth = 0.085 - 0.02 * t
        z0 = HB[2] - 0.018 - 0.07 * min(1, t * 2.4) + 0.012 * math.sin(t * 7)
        ring = []
        for k in range(9):
            a = math.pi * (0.5 + k / 8)     # from one side round the back to the other
            wave = 0.008 * math.sin(k * 1.9 + t * 9)
            x = math.sin(a) * -half * 1.0
            z = z0 + math.cos(a) * depth - wave
            yy = y - (0.035 * ((k * 37) % 5) / 4 if i == n else 0)   # a ragged end
            ring.append(np.array([x, yy, z]))
        rings.append(ring)
    # outer surface, then the inner one, so the curtain has thickness
    for i in range(n):
        for k in range(8):
            v0, v1 = i / n, (i + 1) / n
            a, b, c, d = rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]
            ta, tb, tc, td = uv("hair_long", k / 8, v0), uv("hair_long", (k + 1) / 8, v0), uv("hair_long", (k + 1) / 8, v1), uv("hair_long", k / 8, v1)
            quad("head", a, d, c, b, ta, td, tc, tb)
            inset = lambda p: p + np.array([0, 0, 0.022]) * (1 if p[2] < HB[2] else 0.5)
            quad("head", inset(a), inset(b), inset(c), inset(d), ta, tb, tc, td)
    # loose locks falling behind the ears and over the shoulders, for volume and a wild edge
    rng = random.Random(7)
    for s in (1, -1):
        for j in range(3):
            root = HB + [s * (0.058 + 0.008 * j), 0.15 - 0.012 * j, -0.02 - 0.02 * j]
            pts = [root]
            for q in range(5):
                t = (q + 1) / 5
                pts.append(root + [s * (0.03 + 0.06 * t + 0.01 * math.sin(t * 6 + j)), -0.11 * (q + 1) - 0.01 * j, -0.03 * t - 0.015 * j + 0.012 * math.sin(t * 5 + j)])
            tube("head", pts, lambda t: 0.020 * (1 - 0.7 * t) + 0.004, "lock", 4, flat=0.45)

def build_horns():
    for s in (1, -1):
        root = HB + [s * 0.034, 0.196, 0.050]
        pts = []
        for i in range(10):
            t = i / 9
            a = t * 2.2
            pts.append(root + [s * (0.006 + 0.062 * t * t), 0.090 * math.sin(min(a, 1.65)) - 0.03 * t ** 3, -0.105 * math.sin(a * 0.9) - 0.035 * t])
        tube("head", pts, lambda t: 0.0175 * (1 - t) ** 0.85 + 0.0025, "horn", 6, flat=0.85, caps=(False, True))

def build_wreath():
    rng = random.Random(3)
    ring = []
    for k in range(20):
        th = 2 * math.pi * k / 20
        y = 0.172 + 0.026 * (1 - math.cos(th)) / 2           # low at the brow, higher behind
        p, nrm = head_point(th, y)
        out = np.array([math.sin(th), 0, math.cos(th)])
        ring.append(HB + p + out * 0.016 + [0, 0, -0.003])
    ring.append(ring[0])
    tube("head", ring, 0.004, "branch", 4, caps=(False, False))
    # leaves: laurel all round, ivy among them, a few dark berries
    for k in range(20):
        p, q = ring[k], ring[k + 1]
        th = 2 * math.pi * k / 20
        out = np.array([math.sin(th), 0, math.cos(th)])
        tang = (q - p) / np.linalg.norm(q - p)
        for j, side in enumerate((1, -1)):
            kind = "ivy" if (k + j) % 4 == 0 else "laurel"
            ang = rng.uniform(0.45, 0.85) * side
            along = tang * math.cos(ang) + np.array([0, 1.0, 0]) * math.sin(abs(ang)) * 0.9 * (1 if side > 0 else 0.4) + out * 0.25
            along /= np.linalg.norm(along)
            L = (0.034 if kind == "laurel" else 0.026) * rng.uniform(0.9, 1.15)
            wide = (0.30 if kind == "laurel" else 0.55) * L
            sidev = np.cross(along, out); sidev /= np.linalg.norm(sidev)
            base = p + out * 0.002 + (q - p) * (0.25 + 0.5 * j)
            mid = base + along * L * 0.45
            a, b, c, d = base, mid + sidev * wide / 2 + out * 0.003, base + along * L, mid - sidev * wide / 2 + out * 0.003
            fold = mid + out * 0.006
            for (x, y_, z) in ((a, b, fold), (b, c, fold), (c, d, fold), (d, a, fold)):
                pass
            t = lambda u, v: uv(kind, u, v)
            # two faces each way so a leaf shows from both sides
            for (p1, p2, t1, t2) in ((a, b, t(.5, 1), t(1, .5)), (b, c, t(1, .5), t(.5, 0)), (c, d, t(.5, 0), t(0, .5)), (d, a, t(0, .5), t(.5, 1))):
                tri("head", p1, p2, fold, t1, t2, t(.5, .5), "leaf"); tri("head", p2, p1, fold, t2, t1, t(.5, .5), "leaf")
        if k % 5 == 2:
            for b in range(3):
                c = p + out * 0.008 + np.array([rng.uniform(-.005, .005), rng.uniform(-.004, .004), 0])
                r = 0.0035
                pts = [c + [0, r, 0], c + [r, 0, 0], c + [0, 0, r], c + [-r, 0, 0], c + [0, 0, -r], c + [0, -r, 0]]
                bb = lambda u: uv("berry", u, u)
                for (i1, i2, i3) in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)):
                    tri("head", pts[i1], pts[i2], pts[i3], bb(.3), bb(.5), bb(.7))

# ---------------------------------------------------------------------------------------------
# The body: slender, narrow-shouldered, long-limbed
# ---------------------------------------------------------------------------------------------

def build_body():
    # neck
    rings = ellipse_rings([(1.62, 0.034, 0.036, 0.012), (1.56, 0.036, 0.038, 0.006), (1.50, 0.044, 0.042, 0.0)], 8)
    loft("neck", rings, "neck", 8, caps=(False, False))
    # the chest and shoulders above the tunic's neckline
    rings = ellipse_rings([(1.505, 0.050, 0.045, 0.0), (1.470, 0.150, 0.075, 0.0), (1.430, 0.172, 0.085, 0.0), (1.33, 0.150, 0.092, 0.006), (1.20, 0.125, 0.082, 0.004)], 10)
    loft("chest", rings, "torso", 10, caps=(False, False))
    # arms: long and slim, the elbows a little bent, the hands loose
    for s, sg in (("L", 1), ("R", -1)):
        sh, el, wr = PIVOT["arm_" + s], PIVOT["fore_" + s], PIVOT["hand_" + s]
        tube("arm_" + s, [sh + [-sg * 0.012, -0.034, 0], sh + (el - sh) * 0.5 + [sg * 0.006, 0, 0], el], lambda t: 0.038 - 0.009 * t, "arm", 7)
        tube("fore_" + s, [el, el + (wr - el) * 0.45 + [sg * 0.003, 0, 0.004], wr], lambda t: 0.031 - 0.010 * t, "arm", 7)
        hand(s, sg, wr)
    # thighs (under the tunic) and the faun's shins: furred, the calf curving back, cloven hooves
    for s, sg in (("L", 1), ("R", -1)):
        hp, kn = PIVOT["thigh_" + s], PIVOT["shin_" + s]
        tube("thigh_" + s, [hp, kn + [0, 0.06, 0]], lambda t: 0.066 - 0.012 * t, "fur", 7)
        ankle = np.array([sg * 0.095, 0.085, -0.012])
        calf = kn + [sg * 0.003, -0.17, -0.028]
        tube("shin_" + s, [kn + [0, 0.05, 0], kn + [0, -0.04, -0.01], calf, ankle + [0, 0.06, -0.006], ankle], lambda t: (0.062 - 0.03 * t) if t < 0.75 else 0.038, "fur", 7)
        # a ragged fringe of fur at the top, hanging over the knee
        for q in range(9):
            a = 2 * math.pi * q / 9
            d = np.array([math.sin(a), 0, math.cos(a)])
            top = kn + [0, 0.07, 0] + d * 0.05
            l1, l2 = top + np.cross(d, [0, 1, 0]) * 0.022, top - np.cross(d, [0, 1, 0]) * 0.022
            tipf = kn + [0, -0.01 - 0.02 * (q % 2), 0] + d * 0.072
            for x1, x2 in ((l1, l2), (l2, l1)):
                tri("shin_" + s, x1, x2, tipf, uv("fur", .2, .1), uv("fur", .8, .1), uv("fur", .5, .9))
        # tufts of fur at the backs of the fetlocks
        for q in range(3):
            a = ankle + [sg * (0.012 * (q - 1)), 0.01, -0.022]
            tri("shin_" + s, a + [-0.01, 0.02, 0], a + [0.01, 0.02, 0], a + [0.004 * (q - 1), -0.045, -0.02], uv("fur", .2, .2), uv("fur", .8, .2), uv("fur", .5, 1))
            tri("shin_" + s, a + [0.01, 0.02, 0], a + [-0.01, 0.02, 0], a + [0.004 * (q - 1), -0.045, -0.02], uv("fur", .8, .2), uv("fur", .2, .2), uv("fur", .5, 1))
        # two small hoof halves, toes forward, a split between them
        for c in (1, -1):
            x0 = ankle[0] + c * 0.014
            top = [np.array([x0 + c * 0.015 * m, 0.085, ankle[2] + 0.008 + 0.02 * z]) for m, z in ((-0.9, -1), (0.9, -1), (0.9, 0.9), (-0.9, 0.9))]
            bot = [np.array([x0 + c * 0.021 * m, 0.0, ankle[2] + 0.022 + 0.036 * z]) for m, z in ((-0.9, -1), (0.9, -1), (0.9, 1.5), (-0.9, 1.5))]
            bot[3][0] = x0 + c * -0.006 ; bot[2][2] += 0.004
            hv = lambda u, v: uv("hoof", u, v)
            for k in range(4):
                a, b = top[k], top[(k + 1) % 4]; cc, d = bot[(k + 1) % 4], bot[k]
                if c * sg < 0 or True:
                    quad("shin_" + s, a, d, cc, b, hv(k / 4, 0), hv(k / 4, 1), hv((k + 1) / 4, 1), hv((k + 1) / 4, 0))
            tri("shin_" + s, top[0], top[1], top[2], hv(.5, .1), hv(.5, .1), hv(.5, .1)); tri("shin_" + s, top[0], top[2], top[3], hv(.5, .1), hv(.5, .1), hv(.5, .1))
            tri("shin_" + s, bot[0], bot[2], bot[1], hv(.5, .9), hv(.5, .9), hv(.5, .9)); tri("shin_" + s, bot[0], bot[3], bot[2], hv(.5, .9), hv(.5, .9), hv(.5, .9))

def hand(s, sg, wr):
    """A slim hand with long fingers, hanging relaxed, the fingers gently curled."""
    j = "hand_" + s
    down = np.array([sg * 0.06, -1.0, 0.12]); down /= np.linalg.norm(down)
    across = np.array([0.0, 0.0, 1.0])            # knuckles run front to back
    out = np.array([sg * 1.0, 0, 0])
    knuckle = wr + down * 0.085
    # the palm: a flat, tapered block
    pw, pt = 0.024, 0.011
    corners = lambda c, wdt: [c + across * wdt + out * pt, c - across * wdt + out * pt, c - across * wdt - out * pt, c + across * wdt - out * pt]
    top, bot = corners(wr + down * 0.008, pw * 0.85), corners(knuckle, pw)
    hv = lambda u, v: uv("hand", u, v)
    for k in range(4):
        quad(j, top[k], bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], hv(k / 4, 0), hv(k / 4, 1), hv((k + 1) / 4, 1), hv((k + 1) / 4, 0))
    # four long fingers, the middle longest
    for f, (off, L) in enumerate(((0.017, 0.072), (0.006, 0.085), (-0.006, 0.080), (-0.017, 0.064))):
        base = knuckle + across * off
        mid = base + down * L * 0.55 - out * 0.004
        tip = mid + (down * 0.8 - out * 0.35) / np.linalg.norm(down * 0.8 - out * 0.35) * L * 0.45
        tube(j, [base, mid, tip], lambda t: 0.0072 - 0.0025 * t, "finger", 4)
    # the thumb, from the front of the palm
    tb = wr + down * 0.03 + across * 0.022 - out * 0.004
    tube(j, [tb, tb + down * 0.035 + across * 0.014, tb + down * 0.065 + across * 0.012 - out * 0.008], lambda t: 0.008 - 0.002 * t, "finger", 4)

def build_clothes():
    # the tunic: from the shoulders to just above the knee, sleeveless, flaring a little below the belt
    spec = [(1.47, 0.158, 0.082, 0.0), (1.44, 0.180, 0.094, 0.0), (1.36, 0.160, 0.100, 0.006), (1.24, 0.136, 0.092, 0.004),
            (1.10, 0.128, 0.088, 0.006), (1.00, 0.146, 0.100, 0.006), (0.84, 0.172, 0.118, 0.004), (0.66, 0.196, 0.132, 0.0)]
    def hem(p, th, y):
        q = p.copy()
        if y < 0.67: q[1] += 0.022 * math.sin(th * 3) - 0.01 * math.cos(th)
        return q
    rings = ellipse_rings(spec, 12, hem)
    # the upper tunic moves with the chest, the skirt with the hips; the skirt's patch continues the one above
    x, y, w, h = R["tunic"]
    R["tunic_up"] = (x, y, w, 32); R["tunic_low"] = (x, y + 32, w, 32)
    loft("chest", rings[:5], "tunic_up", 12, caps=(False, False))
    loft("hips", rings[4:], "tunic_low", 12, caps=(False, False))
    # shoulder straps: the tunic's edge over each shoulder
    # the belt: weathered leather, a bone toggle at the front
    b = ellipse_rings([(1.045, 0.136, 0.096, 0.007), (1.015, 0.138, 0.098, 0.007)], 12)
    loft("hips", b, "belt", 12, caps=(False, False))
    t = np.array([0.02, 1.03, 0.108])
    loft("hips", [[t + [0.018 * math.sin(a), 0.008 * math.cos(a), 0] for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)],
                  [t + [0.018 * math.sin(a), 0.008 * math.cos(a), 0.008] for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]], "toggle", 6, caps=(False, True))
    # the belt's tail, hanging from the toggle
    tail = [t + [0.004, -0.004, 0.006], t + [0.012, -0.06, 0.012], t + [0.008, -0.13, 0.010]]
    tube("hips", tail, 0.007, "strap", 4, flat=0.35)

# ---------------------------------------------------------------------------------------------
# Painting every other patch
# ---------------------------------------------------------------------------------------------

def around(px, w):
    th = ((px + 0.5) / w - 0.5) * 2 * math.pi
    return np.array([math.sin(th), 0.0, math.cos(th)])

def paint_all():
    paint_head()
    def skin_band(lift=0.0, spread=0.4):
        return lambda x, y, w, h: tone(SKIN, 0.12 + 0.85 * lam(around(x, w) + [0, lift, 0]) - 0.06 * (y / h), x, y, spread)
    paint("neck", lambda x, y, w, h: tone(SKIN, lam(around(x, w)) * (0.78 + 0.22 * (1 - y / h)), x, y))   # shaded under the jaw
    paint("torso", lambda x, y, w, h: tone(SKIN, lam(around(x, w) + [0, 0.5, 0]) - (0.1 if 10 < y < 13 and abs(x - w / 2) > 3 else 0), x, y))  # collarbones
    paint("arm", skin_band(0.2))
    paint("thigh", skin_band())
    paint("hand", lambda x, y, w, h: tone(SKIN, 0.55 + 0.35 * math.sin(x / w * math.pi), x, y))
    paint("finger", lambda x, y, w, h: tone(SKIN, 0.5 + 0.4 * math.sin(x / w * math.pi) - (0.15 if y in (7, 8) else 0), x, y))
    paint("ear", lambda x, y, w, h: tone(SKIN, 0.75 - 0.35 * (abs(x - w / 2) < 3) * (y > 4), x, y))
    paint("nose", lambda x, y, w, h: tone(SKIN, 0.85 - 0.45 * (x > w * 0.55) - 0.25 * (y > h * 0.8), x, y))
    # hair: strands in clusters, darkest underneath, charcoal catching the light along the locks
    def strands(x, y, w, h, base=0.3):
        c = (x * 7 + (x // 3) * 13) % 11 / 11
        wave = math.sin(y * 0.35 + x * 0.9) * 0.15
        l = base + 0.35 * c + wave + 0.25 * lam(around(x, w)) - 0.3 * (y / h) * 0.3
        if (x % 4 == 0) and (y + x) % 7 < 2: l -= 0.35       # dark partings between the locks
        return tone(HAIR, l, x, y)
    paint("hair_cap", lambda x, y, w, h: strands(x, y, w, h, 0.25 + 0.2 * (1 - y / h)))
    paint("hair_long", lambda x, y, w, h: strands(x, y, w, h, 0.25))
    paint("lock", lambda x, y, w, h: tone(HAIR, 0.2 + 0.45 * math.sin(x / w * math.pi) + 0.12 * math.sin(y * 0.5), x, y))
    # horns: dark, ringed with ridges, a highlight along each ridge, the tips darkest
    paint("horn", lambda x, y, w, h: tone(HORN, (0.25 + 0.4 * math.sin(x / w * math.pi)) * (0.6 + 0.4 * (y / h)) + (0.3 if y % 4 == 0 and y > 4 else 0) - (0.15 if y % 4 == 1 else 0), x, y))
    # leaves: a pale midrib, darker edges, light on the upper half
    def leafpix(x, y, w, h, ramp_lo):
        u, v = (x + 0.5) / w - 0.5, (y + 0.5) / h
        if abs(u) < 0.07: return LEAF[4]
        l = 0.55 - 0.9 * abs(u) + (0.25 if u < 0 else 0) - 0.15 * v
        return tone(LEAF[ramp_lo:], l, x, y)
    paint("laurel", lambda x, y, w, h: leafpix(x, y, w, h, 1))
    paint("ivy", lambda x, y, w, h: leafpix(x, y, w, h, 0))
    paint("branch", lambda x, y, w, h: tone(BRANCH, 0.3 + 0.5 * math.sin(x / w * math.pi) - (0.3 if (y * 3 + x) % 9 == 0 else 0), x, y))
    paint("berry", lambda x, y, w, h: BERRY[1] if (x, y) in ((2, 2), (3, 2), (2, 3)) else BERRY[0])
    # fur: short, dense clumps pointing down
    def furpix(x, y, w, h):
        clump = ((x // 3) * 5 + (y // 4) * 3) % 7 / 7
        l = 0.25 + 0.35 * clump + 0.3 * lam(around(x, w)) - (0.25 if (y % 4 == 3) else 0)
        return tone(FUR, l, x, y)
    paint("fur", furpix)
    paint("hoof", lambda x, y, w, h: tone(HOOF, 0.25 + 0.5 * math.sin(x / w * math.pi * 4) ** 2 * (1 - y / h) + (0.2 if y < 2 else 0), x, y))
    # the tunic: forest green, fold lines down it, a V of pale skin at the neck, a dark trim at the hem
    def tunicpix(x, y, w, h):
        n = around(x, w)
        cx = abs(x + 0.5 - w / 2)
        if y < 14 and cx < (14 - y) * 0.55 + 0.5:                     # the V neckline shows his chest
            return tone(SKIN, lam(n + [0, 0.4, 0]) * 1.02, x, y)
        if y < 15 and abs(cx - (14 - y) * 0.55) < 1.0:                # the neckline's edge
            return TRIM[1]
        if y >= h - 3: return TRIM[(x + y) % 2]                       # the hem
        fold = 0.18 * math.sin(x * 0.9 + (y > 33) * 0.6 * y * 0.15) * (1 if y > 33 else 0.4)
        l = lam(n) * 0.85 + fold + 0.08 * ((x * 3 + y) % 5 == 0)
        if x in (w // 4, 3 * w // 4) and y % 2 == 0: l -= 0.25        # side seams, stitched
        return tone(TUNIC, l, x, y)
    paint("tunic", tunicpix)
    def beltpix(x, y, w, h):
        l = lam(around(x, w)) * 0.8 + (0.25 if y == 1 else 0) - (0.3 if y in (0, h - 1) else 0)
        if (x * 7 + y * 3) % 13 == 0: l -= 0.35                       # scuffs and cracks
        if y in (2, h - 3) and x % 2 == 0: l -= 0.2                   # stitching
        return tone(LEATHER, l, x, y)
    paint("belt", beltpix)
    paint("strap", lambda x, y, w, h: tone(LEATHER, 0.45 + 0.2 * math.sin(y) - (0.3 if (x * 5) % 7 == 0 else 0), x, y))
    paint("toggle", lambda x, y, w, h: BONE[1] if (x + y) % 3 else BONE[0])
    paint("goatee", lambda x, y, w, h: tone(HAIR, 0.2 + 0.3 * math.sin(x / w * math.pi) + (0.2 if x % 3 == 0 else 0) - 0.2 * (y / h), x, y))
    # the eyes: 8 x 8 each, a crimson iris, a bright red heart, a dark pupil, a red glow at the edges
    def eyepix(x, y, w, h):
        ex = x % 8
        dx, dy = (ex - 3.5) / 3.5, (y - 3.5) / 3.5
        d = math.sqrt(dx * dx + dy * dy * 0.8)
        if d < 0.45: return EYE[5] if (ex + y) % 2 else EYE[4]        # the bright centre
        if d < 0.8: return EYE[3]
        if d < 1.0: return EYE[2]
        return EYE[1]
    paint("eye", eyepix)

# ---------------------------------------------------------------------------------------------
# Writing the model: a glTF with one embedded texture, read without smoothing
# ---------------------------------------------------------------------------------------------

MATS = {"pan": {"doubleSided": True}, "leaf": {"doubleSided": True}, "eyes": {"emissive": 0.9, "doubleSided": True}}

FACE_SQUASH, FACE_WIDEN = 0.87, 1.035

def shorter_face(p):
    q = np.array(p, float)
    if q[1] > HB[1] - 0.005 and abs(q[0]) < 0.2 and q[2] > HB[2] - 0.2:
        q[1] = HB[1] + (q[1] - HB[1]) * FACE_SQUASH
        if q[1] < HB[1] + 0.2 * FACE_SQUASH: q[0] *= FACE_WIDEN
    return q

def write_glb(path, png):
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_pan_pixel.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
          "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [],
          "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
          "textures": [{"source": 0, "sampler": 0}], "images": []}
    blob = bytearray()
    def view(data, target=None):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target: v["target"] = target
        gl["bufferViews"].append(v); return len(gl["bufferViews"]) - 1
    def acc(a, typ):
        a = np.asarray(a, np.float32)
        d = {"bufferView": view(a.tobytes(), 34962), "componentType": 5126, "count": len(a), "type": typ}
        if typ == "VEC3": d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        gl["accessors"].append(d); return len(gl["accessors"]) - 1
    gl["images"].append({"bufferView": view(png), "mimeType": "image/png", "name": "pan_pixel_texture"})
    mi = {}
    for m, o in MATS.items():
        d = {"name": "pan_" + m if m != "pan" else "pan_pixel", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.9}}
        if o.get("doubleSided"): d["doubleSided"] = True
        if o.get("emissive"): d["emissiveTexture"] = {"index": 0}; d["emissiveFactor"] = [o["emissive"]] * 3
        gl["materials"].append(d); mi[m] = len(gl["materials"]) - 1
    gl["nodes"].append({"name": "pan_pixel", "children": []})
    index = {}
    for name, par, _ in JOINTS:
        index[name] = len(gl["nodes"])
        gl["nodes"].append({"name": name, "translation": (PIVOT[name] - (PIVOT[par] if par else 0)).tolist()})
    for name, par, _ in JOINTS:
        node = gl["nodes"][index[name]]
        if par: gl["nodes"][index[par]].setdefault("children", []).append(index[name])
        else: gl["nodes"][0]["children"].append(index[name])
        prims = []
        for (j, m), tris in PARTS.items():
            if j != name: continue
            P, N, T = [], [], []
            for a, b, c, ta, tb, tc in tris:
                if name == "head": a, b, c = shorter_face(a), shorter_face(b), shorter_face(c)
                n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
                if ln < 1e-12: continue
                n /= ln
                for p, t in ((a, ta), (b, tb), (c, tc)):
                    P.append(p - PIVOT[name]); N.append(n); T.append(t)
            prims.append({"attributes": {"POSITION": acc(P, "VEC3"), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi[m]})
        if prims:
            gl["meshes"].append({"name": name, "primitives": prims}); node["mesh"] = len(gl["meshes"]) - 1
    gl["nodes"][0]["extras"] = {"eye_L": shorter_face(FACE["eye_L"]).tolist(), "eye_R": shorter_face(FACE["eye_R"]).tolist(), "height": 1.92}
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    while len(blob) % 4: blob.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    with open(path, "wb") as f:
        f.write(out)
    return out

def main():
    build_head(); build_hair(); build_horns(); build_wreath(); build_body(); build_clothes()
    paint_all()
    os.makedirs(OUT_TEX, exist_ok=True)
    SHEET.save(os.path.join(OUT_TEX, "pan_pixel_texture.png"))
    SHEET.resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(OUT_TEX, "pan_pixel_texture_x4.png"))
    buf = io.BytesIO(); SHEET.save(buf, "PNG")
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    data = write_glb(OUT_GLB, buf.getvalue())
    with open(OUT_JSON, "w") as f:
        json.dump({"data": base64.b64encode(data).decode()}, f)
    tris = sum(len(t) for t in PARTS.values())
    print("triangles", tris, "bytes", len(data))

if __name__ == "__main__":
    main()
