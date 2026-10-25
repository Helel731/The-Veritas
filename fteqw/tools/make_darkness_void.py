## The Veritas - builds The Darkness in void form (the user's prompt of 25 October 2026): a tall, unnaturally
## slender humanoid made of living darkness, in the realm's look (low-poly faceted shapes coloured by one small
## texture painted texel by texel, read without smoothing).
##
## Run: python3 make_darkness_void.py            (the void form, 2.3 m tall)
##      python3 make_darkness_void.py --shadow   (the same figure at the shadow form's size, 2 m tall:
##                                                 godot/darkness/shadow/darkness_shadow_figure.glb and
##                                                 fteqw/tools/darkness_shadow_figure.json)
##
## What he is: 2.3 m tall, almost wholly black (near-black, charcoal and graphite, with a few deep-violet
## pixels drifting through him like a far nebula), with no crown, horns, hair or ornament of any kind. A smooth,
## long, swept-back head with no nose, mouth or ears; two narrow golden eyes set deep in shallow sockets, a
## separate part so their glow can be turned up or down. A narrow torso with a small hollow at the centre of the
## chest, as if a piece of the world were missing; long thin arms; hands with five long fingers that taper to
## points; long legs tapering to narrow pointed feet. His outline is a little uneven, with small black flicks
## at the shoulders, forearms and calves; his lower legs fray into holes as they near the ground. Small black
## (and a few violet) cubes drift from his shoulders, hands and shins and gather round his feet as a low cloud:
## each cube is its own part (all sharing one shape) so a page or a game can move them by rules.
##
## The rig: a tree of joints (root, hips, spine, chest, neck, head; per side shoulder, elbow, wrist and a joint
## for each of the five fingers; hip, knee and ankle), every part hung on its joint, so he can be posed and moved.
##
## It writes:
##   godot/darkness/void/darkness_void.glb       the model
##   fteqw/tools/darkness_void_model.json        the same file wrapped as text, for the preview page
##   fteqw/reference/darkness_void/              the painted texture (and a x4 copy)
##
## Units are metres; Y is up; he faces +Z.

import os, sys, math, json, base64, io, struct, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_GLB = os.path.join(REPO, "godot", "darkness", "void", "darkness_void.glb")
OUT_JSON = os.path.join(HERE, "darkness_void_model.json")
OUT_TEX = os.path.join(REPO, "fteqw", "reference", "darkness_void")
SCALE = 1.0          # the void form at full height; --shadow draws the same figure 2 m tall

def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

VOID = [rgb(c) for c in ("#020203", "#060608", "#0B0A0D", "#111014", "#18171C", "#211F26", "#2B2931")]   # black to graphite
VIOLET = [rgb(c) for c in ("#1A1026", "#2A1B3D", "#3B2656")]                                           # the faint deep violet
GOLD = [rgb(c) for c in ("#4A3005", "#8C5E0A", "#C98E14", "#F2BE2C", "#FFD95C", "#FFF0A8")]              # the eyes
CORE = rgb("#000000")                                                                                   # the hollow in his chest

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
LIGHT = np.array([-0.45, 0.55, 0.70]); LIGHT = LIGHT / np.linalg.norm(LIGHT)

def tone(ramp, l, x, y, spread=1.0):
    f = max(0.0, min(1.0, l)) * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.45 * spread
    return ramp[int(max(0, min(len(ramp) - 1, round(f))))]

def lam(n, ambient=0.22):
    n = np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-9)
    return ambient + (1 - ambient) * max(0.0, float(np.dot(n, LIGHT)))

def nebula(x, y, seed=0):
    """A sparse drift of violet through him: True on a few texels in slow, curling bands."""
    a = math.sin(x * 0.61 + seed) * math.sin(y * 0.37 - x * 0.17 + seed * 2.1) + 0.5 * math.sin((x + y) * 0.23 + seed)
    h = ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) & 255
    return a > 1.12 and h < 110, a > 1.3

# ---------------------------------------------------------------------------------------------
# The texture sheet (RGBA: the frayed lower legs have holes)
# ---------------------------------------------------------------------------------------------

W = H = 256
SHEET = Image.new("RGBA", (W, H), VOID[1] + (255,))
PX = SHEET.load()
R = {"head": (0, 0, 80, 64), "torso": (80, 0, 64, 48), "hips": (144, 0, 64, 32), "neck": (208, 0, 32, 16),
     "arm": (0, 64, 32, 32), "fore": (32, 64, 32, 32), "hand": (64, 64, 16, 16), "finger": (80, 64, 16, 16),
     "thigh": (96, 64, 32, 32), "shin": (128, 64, 32, 48), "foot": (160, 64, 16, 16), "flick": (176, 64, 16, 16),
     "eye": (192, 64, 16, 8), "core": (208, 64, 8, 8), "mote": (216, 64, 8, 8), "mote_v": (224, 64, 8, 8)}

def uv(region, u, v):
    x, y, w, h = R[region]
    u = min(max(u, 0.0), 1.0); v = min(max(v, 0.0), 1.0)
    return ((x + 0.25 + u * (w - 0.5)) / W, (y + 0.25 + v * (h - 0.5)) / H)

def paint(region, fn):
    x0, y0, w, h = R[region]
    for y in range(h):
        for x in range(w):
            c = fn(x, y, w, h)
            PX[x0 + x, y0 + y] = c if len(c) == 4 else c + (255,)

# ---------------------------------------------------------------------------------------------
# The rig and the geometry
# ---------------------------------------------------------------------------------------------

JOINTS = [  # name, parent, pivot (metres)
    ("root", None, (0.0, 0.0, 0.0)),
    ("hips", "root", (0.0, 1.12, 0.0)),
    ("spine", "hips", (0.0, 1.32, 0.0)),
    ("chest", "spine", (0.0, 1.58, 0.004)),
    ("neck", "chest", (0.0, 1.88, 0.004)),
    ("head", "neck", (0.0, 2.00, 0.012)),
    ("arm_L", "chest", (0.165, 1.775, -0.004)), ("fore_L", "arm_L", (0.198, 1.335, -0.022)), ("hand_L", "fore_L", (0.214, 0.935, 0.018)),
    ("arm_R", "chest", (-0.165, 1.775, -0.004)), ("fore_R", "arm_R", (-0.198, 1.335, -0.022)), ("hand_R", "fore_R", (-0.214, 0.935, 0.018)),
    ("thigh_L", "hips", (0.072, 1.10, 0.0)), ("shin_L", "thigh_L", (0.082, 0.60, 0.010)), ("foot_L", "shin_L", (0.086, 0.095, -0.006)),
    ("thigh_R", "hips", (-0.072, 1.10, 0.0)), ("shin_R", "thigh_R", (-0.082, 0.60, 0.010)), ("foot_R", "shin_R", (-0.086, 0.095, -0.006)),
]
FINGERS = ("thumb", "index", "middle", "ring", "little")
PIVOT = {n: np.array(p, float) for n, _, p in JOINTS}
PARTS = {}            # (joint, material) -> triangles
MOTES = []            # (name, joint, local position, size, kind, group, phase)
rng = random.Random(1731)

def tri(joint, a, b, c, ta, tb, tc, mat="void"):
    PARTS.setdefault((joint, mat), []).append((np.array(a, float), np.array(b, float), np.array(c, float), ta, tb, tc))

def quad(joint, a, b, c, d, ta, tb, tc, td, mat="void"):
    tri(joint, a, b, c, ta, tb, tc, mat); tri(joint, a, c, d, ta, tc, td, mat)

def frame(d):
    d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, a); u /= np.linalg.norm(u)
    return u, np.cross(u, d)

def loft(joint, rings, region, sides, caps=(False, True), mat="void", u0=0.5):
    """Rings joined into a band; u runs round (the front at u0), v from the first ring (top row) to the last.
    Every face is turned to look outwards."""
    n = len(rings)
    centres = [np.mean(r, 0) for r in rings]
    for i in range(n - 1):
        for k in range(sides):
            k2 = k + 1
            ua, ub = k / sides + u0, k2 / sides + u0
            if ua >= 1: ua -= 1; ub -= 1
            va, vb = i / (n - 1), (i + 1) / (n - 1)
            a, b = rings[i][k % sides], rings[i][k2 % sides]
            c, d = rings[i + 1][k2 % sides], rings[i + 1][k % sides]
            ta, tb, tc, td = uv(region, ua, va), uv(region, ub, va), uv(region, ub, vb), uv(region, ua, vb)
            mid = (centres[i] + centres[i + 1]) / 2
            if np.dot(np.cross(b - a, d - a), (a + b + c + d) / 4 - mid) < 0:
                a, b, c, d, ta, tb, tc, td = a, d, c, b, ta, td, tc, tb
            quad(joint, a, b, c, d, ta, tb, tc, td, mat)
    for end, idx, v, other in ((caps[0], 0, 0.02, 1), (caps[1], n - 1, 0.98, n - 2)):
        if not end: continue
        ring = rings[idx]; c = np.mean(ring, 0); away = c - centres[other]
        for k in range(sides):
            a, b = ring[k], ring[(k + 1) % sides]
            if np.dot(np.cross(b - a, c - a), away) < 0: a, b = b, a
            t = uv(region, (k + 0.5) / sides, v)
            tri(joint, a, b, c, t, t, t, mat)

def ellipse_rings(spec, sides, shape=None, jitter=0.0, seed=0):
    """spec: (y, rx, rz, cz) -> rings round the Y axis, the first point at the front (+Z). jitter makes the
    outline a little uneven, the same way every time."""
    r = random.Random(seed)
    rings = []
    for y, rx, rz, cz in spec:
        ring = []
        for k in range(sides):
            th = 2 * math.pi * k / sides
            j = 1 + r.uniform(-jitter, jitter)
            p = np.array([math.sin(th) * rx * j, y, math.cos(th) * rz * j + cz])
            if shape: p = shape(p, th, y)
            ring.append(p)
        rings.append(ring)
    return rings

def tube(joint, pts, radii, region, sides=6, flat=1.0, caps=(True, True), mat="void", jitter=0.0, seed=0):
    r_ = random.Random(seed)
    rings = []
    pts = [np.array(p, float) for p in pts]
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        u, w = frame(d)
        r = radii(i / (len(pts) - 1)) if callable(radii) else radii
        rings.append([p + (w * math.cos(2 * math.pi * k / sides) * flat + u * math.sin(2 * math.pi * k / sides)) * r * (1 + r_.uniform(-jitter, jitter)) for k in range(sides)])
    loft(joint, rings, region, sides, caps, mat)

def flick(joint, base, out, length, width, seed):
    """A small black flick at the edge of his outline: a thin two-sided shard leaning away from him."""
    r = random.Random(seed)
    out = np.array(out, float); out /= np.linalg.norm(out)
    side = np.cross(out, [0, 1, 0]);
    if np.linalg.norm(side) < 1e-6: side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    tip = np.array(base) + out * length + np.array([0, r.uniform(0.0, 0.4), 0]) * length
    a, b = np.array(base) + side * width, np.array(base) - side * width
    for p, q in ((a, b), (b, a)):
        tri(joint, p, q, tip, uv("flick", 0.1, 0.9), uv("flick", 0.9, 0.9), uv("flick", 0.5, 0.05))

# ---- the head: smooth, long and swept back, no nose, mouth, ears or hair; two shallow sockets

HB = PIVOT["head"]
HEAD = [  # y above the head's base (the chin), half-width, half-depth, forward shift
    (0.000, 0.012, 0.012, 0.046), (0.022, 0.032, 0.034, 0.038), (0.052, 0.045, 0.052, 0.024), (0.082, 0.050, 0.061, 0.014),
    (0.102, 0.053, 0.066, 0.010), (0.114, 0.054, 0.069, 0.008), (0.126, 0.055, 0.071, 0.006), (0.140, 0.056, 0.073, 0.003),
    (0.162, 0.056, 0.076, -0.002), (0.192, 0.055, 0.080, -0.010), (0.222, 0.051, 0.081, -0.018), (0.250, 0.044, 0.077, -0.027),
    (0.274, 0.033, 0.063, -0.034), (0.292, 0.018, 0.039, -0.038), (0.302, 0.004, 0.008, -0.039),
]
HEAD_SIDES = 20
EYE_Y, EYE_X = 0.118, 0.029           # eye centres above the chin, and out from the middle
EYES = {}

def socket(x, y):
    """How deep the socket is at a point of the face (0..1), and the brow's lift above it."""
    d = 0.0
    for s in (1, -1):
        dx, dy = (x - s * EYE_X) / 0.021, (y - EYE_Y) / 0.012
        d = max(d, math.exp(-(dx * dx + dy * dy)))
    brow = 0.0
    for s in (1, -1):
        dx, dy = (x - s * EYE_X) / 0.026, (y - EYE_Y - 0.017) / 0.008
        brow = max(brow, math.exp(-(dx * dx + dy * dy)))
    return d, brow

def head_shape(p, th, y):
    q = p.copy()
    if math.cos(th) > 0.3:
        d, brow = socket(q[0], y - HB[1])
        k = math.cos(th)
        q[2] -= (0.0085 * d - 0.003 * brow) * k
    return q

def build_head():
    rings = ellipse_rings([(HB[1] + y, rx, rz, HB[2] + cz) for y, rx, rz, cz in HEAD], HEAD_SIDES, head_shape)
    rings = rings[::-1]
    loft("head", rings, "head", HEAD_SIDES, caps=(True, True))
    # the eyes: narrow almonds lying in the sockets, a separate part, their outer corners a touch higher
    for s, name in ((1, "eye_L"), (-1, "eye_R")):
        th = math.asin(min(0.95, s * EYE_X / 0.054))
        y = EYE_Y
        # the socket's floor at the eye's centre, found on the ring at that height
        rx, rz, cz = 0.054, 0.069, 0.008
        c = np.array([s * EYE_X, HB[1] + y, HB[2] + cz + math.cos(th) * rz])
        d, brow = socket(c[0], y)
        c[2] -= 0.0085 * d * math.cos(th) - 0.0015
        n = np.array([math.sin(th) / rx, 0, math.cos(th) / rz]); n /= np.linalg.norm(n)
        across = np.cross([0, 1, 0], n); across /= np.linalg.norm(across)
        up = np.cross(n, across)
        tilt = 0.18 * s                    # the outer corner lifts: narrow, cold
        a2 = across * math.cos(tilt) + up * math.sin(tilt)
        u2 = np.cross(n, a2)
        EYES[name] = c.tolist()
        pts = []
        for k in range(10):
            a = 2 * math.pi * k / 10
            pts.append(c + a2 * math.cos(a) * 0.0165 + u2 * math.sin(a) * 0.0042 * (1 - 0.35 * math.cos(a) * s))
        mid = c + n * 0.0016
        for k in range(10):
            p, q = pts[k], pts[(k + 1) % 10]
            if np.dot(np.cross(q - p, mid - p), n) < 0: p, q = q, p
            tri("head", p, q, mid, uv("eye", 0.5 + 0.5 * math.cos(2 * math.pi * k / 10), 0.5), uv("eye", 0.5 + 0.5 * math.cos(2 * math.pi * (k + 1) / 10), 0.5), uv("eye", 0.5, 0.5), "eyes")

# ---- the body

def chest_shape(p, th, y):
    q = p.copy()
    # the hollow: a small, shallow depression at the centre of the chest
    if math.cos(th) > 0.8:
        d = math.exp(-((y - 1.60) / 0.035) ** 2) * math.exp(-(q[0] / 0.03) ** 2)
        q[2] -= 0.022 * d
    return q

def build_body():
    rings = ellipse_rings([(1.90, 0.042, 0.038, 0.004), (1.95, 0.036, 0.034, 0.006), (2.015, 0.033, 0.032, 0.010)], 8)
    loft("neck", rings, "neck", 8, caps=(False, False))
    spec = [(1.905, 0.038, 0.034, 0.004), (1.850, 0.118, 0.058, 0.0), (1.800, 0.160, 0.066, -0.002), (1.735, 0.150, 0.070, 0.002),
            (1.660, 0.128, 0.071, 0.006), (1.600, 0.116, 0.070, 0.008), (1.540, 0.104, 0.066, 0.006), (1.440, 0.086, 0.058, 0.004),
            (1.340, 0.074, 0.052, 0.0)]
    rings = ellipse_rings(spec, 12, chest_shape, jitter=0.02, seed=3)
    loft("chest", rings, "torso", 12, caps=(True, False))
    spec = [(1.340, 0.074, 0.052, 0.0), (1.250, 0.090, 0.058, 0.0), (1.160, 0.106, 0.062, -0.002), (1.090, 0.104, 0.060, -0.004),
            (1.030, 0.060, 0.044, 0.0)]
    loft("hips", ellipse_rings(spec, 12, jitter=0.02, seed=4), "hips", 12, caps=(False, True))
    # the hollow itself: a shallow black cone in the depression
    c = np.array([0.0, 1.60, 0.078 - 0.022 + 0.006])
    ring = [c + [0.022 * math.sin(a), 0.026 * math.cos(a), 0.0] for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    apex = c + [0, 0, -0.016]
    for k in range(8):
        p, q = ring[k], ring[(k + 1) % 8]
        if np.dot(np.cross(q - p, apex - p), [0, 0, 1]) < 0: p, q = q, p
        tri("chest", p, q, apex, uv("core", 0.5, 0.5), uv("core", 0.5, 0.5), uv("core", 0.5, 0.5), "core")
    # arms: long and thin, the elbows a touch bent, hanging a little away from the body
    for s, sg in (("L", 1), ("R", -1)):
        sh, el, wr = PIVOT["arm_" + s], PIVOT["fore_" + s], PIVOT["hand_" + s]
        tube("arm_" + s, [sh + [-sg * 0.018, 0.0, 0], sh + [sg * 0.006, -0.06, 0], sh + (el - sh) * 0.55, el], lambda t: 0.034 - 0.012 * t, "arm", 7, jitter=0.06, seed=10 + sg)
        tube("fore_" + s, [el, el + (wr - el) * 0.5 + [sg * 0.002, 0, 0.006], wr], lambda t: 0.022 - 0.008 * t, "fore", 7, jitter=0.07, seed=20 + sg)
        hand(s, sg, wr)
        # flicks: at the shoulder's top and back, and down the back of the forearm
        for i in range(4):
            flick("arm_" + s, sh + [sg * (0.0 + 0.012 * i), 0.012 - 0.01 * i, -0.02 + 0.012 * i], [sg * 0.5, 0.7, -0.4 + 0.2 * i], 0.032 + 0.01 * (i % 2), 0.012, 30 + i + sg * 7)
        for i in range(3):
            p = el + (wr - el) * (0.2 + 0.25 * i) + [sg * 0.012, 0, -0.016]
            flick("fore_" + s, p, [sg * 0.6, 0.35, -0.8], 0.03, 0.008, 50 + i + sg * 7)
    # legs: long and slender, tapering to narrow pointed feet
    for s, sg in (("L", 1), ("R", -1)):
        hp, kn, an = PIVOT["thigh_" + s], PIVOT["shin_" + s], PIVOT["foot_" + s]
        tube("thigh_" + s, [hp + [-sg * 0.008, 0.0, 0], hp + (kn - hp) * 0.5 + [sg * 0.004, 0, 0.006], kn + [0, 0.02, 0]], lambda t: 0.040 + 0.006 * math.sin(t * math.pi) - 0.012 * t, "thigh", 8, jitter=0.05, seed=60 + sg)
        calf = kn + (an - kn) * 0.3 + [0, 0, -0.012]
        tube("shin_" + s, [kn + [0, 0.02, 0], calf, an + [0, 0.05, 0], an], lambda t: 0.034 - 0.022 * t, "shin", 8, caps=(False, False), mat="fray", jitter=0.08, seed=70 + sg)
        for i in range(3):
            p = kn + (an - kn) * (0.15 + 0.2 * i) + [sg * 0.01, 0, -0.022]
            flick("shin_" + s, p, [sg * 0.4, 0.3, -0.9], 0.032, 0.008, 80 + i + sg * 7)
        # the foot: a narrow pointed wedge, the heel short, the toe long
        j = "foot_" + s
        heel, toe = an + [0, -0.075, -0.035], an + [sg * 0.006, -0.093, 0.175]
        top = an + [0, 0.0, 0.0]
        rings = []
        for t in (0.0, 0.25, 0.55, 0.85, 1.0):
            c = heel + (toe - heel) * t
            ht = (0.07 * (1 - t) + 0.008) if t < 1 else 0.002
            wd = (0.022 * (1 - abs(t - 0.4) * 1.1) + 0.004) if t < 1 else 0.002
            rings.append([c + [0, ht * (0.5 + 0.5 * math.cos(a)) * 1.0, 0] + [wd * math.sin(a), 0, 0] for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
        loft(j, rings, "foot", 6, caps=(True, True), mat="fray")

def hand(s, sg, wr):
    """A long narrow hand, five long fingers tapering to points, hanging relaxed and gently curled."""
    j = "hand_" + s
    down = np.array([sg * 0.05, -1.0, 0.10]); down /= np.linalg.norm(down)
    across = np.array([0.0, 0.0, 1.0])
    out = np.array([sg * 1.0, 0, 0])
    knuckle = wr + down * 0.095
    pw, pt = 0.022, 0.008
    corners = lambda c, wdt: [c + across * wdt + out * pt, c - across * wdt + out * pt, c - across * wdt - out * pt, c + across * wdt - out * pt]
    top, bot = corners(wr + down * 0.006, pw * 0.7), corners(knuckle, pw)
    hv = lambda u, v: uv("hand", u, v)
    for k in range(4):
        quad(j, top[k], bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], hv(k / 4, 0), hv(k / 4, 1), hv((k + 1) / 4, 1), hv((k + 1) / 4, 0))
    quad(j, top[0], top[3], top[2], top[1], hv(.5, .1), hv(.5, .1), hv(.5, .1), hv(.5, .1))
    # the four fingers, each on its own joint: long, the middle longest, bending a little more at each knuckle
    for f, (off, L) in zip(FINGERS[1:], ((0.016, 0.150), (0.005, 0.168), (-0.006, 0.158), (-0.016, 0.130))):
        base = knuckle + across * off
        fj = "%s_%s" % (f, s)
        PIVOT[fj] = base
        d1 = down; d2 = down * 0.93 - out * 0.37; d2 /= np.linalg.norm(d2); d3 = down * 0.7 - out * 0.7; d3 /= np.linalg.norm(d3)
        p1 = base + d1 * L * 0.42; p2 = p1 + d2 * L * 0.33; p3 = p2 + d3 * L * 0.25
        tube(fj, [base, p1, p2, p3], lambda t: 0.0072 * (1 - t) ** 0.8 + 0.0002, "finger", 5, caps=(False, False))
    # the thumb, from the front of the palm
    tb = wr + down * 0.028 + across * 0.020 - out * 0.004
    fj = "thumb_" + s
    PIVOT[fj] = tb
    tube(fj, [tb, tb + down * 0.04 + across * 0.016, tb + down * 0.08 + across * 0.016 - out * 0.012, tb + down * 0.105 + across * 0.01 - out * 0.026], lambda t: 0.0075 * (1 - t) ** 0.8 + 0.0002, "finger", 5, caps=(False, False))

for s in ("L", "R"):
    for f in FINGERS:
        JOINTS.append(("%s_%s" % (f, s), "hand_" + s, (0, 0, 0)))

# ---- the drifting motes: small cubes, each its own part

def motes():
    def add(joint, centre, spread, n, group, size=(0.010, 0.024), violet=0.12, up=0.0, seed=0):
        r = random.Random(seed)
        for i in range(n):
            p = np.array(centre, float) + np.array([r.uniform(-spread[0], spread[0]), r.uniform(-spread[1], spread[1]) + up, r.uniform(-spread[2], spread[2])])
            kind = "mote_v" if r.random() < violet else "mote"
            MOTES.append(("mote_%s_%02d" % (group, i), joint, p - PIVOT[joint], r.uniform(*size), kind, group, r.random()))
    for s, sg in (("L", 1), ("R", -1)):
        sh = PIVOT["arm_" + s]
        add("arm_" + s, sh + [sg * 0.01, 0.04, -0.01], (0.05, 0.04, 0.05), 9, "shoulder_" + s, seed=100 + sg)
        add("hand_" + s, PIVOT["hand_" + s] + [sg * 0.01, -0.16, 0.0], (0.04, 0.09, 0.05), 9, "hand_" + s, seed=110 + sg)
        add("shin_" + s, PIVOT["foot_" + s] + [0, 0.14, 0.0], (0.05, 0.12, 0.05), 10, "shin_" + s, seed=120 + sg)
    add("root", (0.0, 0.07, 0.03), (0.32, 0.07, 0.26), 36, "cloud", size=(0.014, 0.036), violet=0.08, seed=130)

# ---------------------------------------------------------------------------------------------
# Painting
# ---------------------------------------------------------------------------------------------

def around(px, w):
    th = ((px + 0.5) / w - 0.5) * 2 * math.pi
    return np.array([math.sin(th), 0.0, math.cos(th)])

def voidpix(l, x, y, seed, spread=0.8):
    v, strong = nebula(x, y, seed)
    if v: return VIOLET[2] if strong and l > 0.5 else VIOLET[1] if l > 0.35 else VIOLET[0]
    return tone(VOID, l, x, y, spread)

def paint_all():
    # the head: texel by texel from the surface's own shape, so the light falls true; the sockets darkest
    x0, y0, w, h = R["head"]
    ys = [HB[1] + s[0] for s in HEAD][::-1]                     # rows run from the crown (top) to the chin
    for y in range(h):
        f = (y + 0.5) / h * (len(ys) - 1)
        i = min(int(f), len(ys) - 2); t = f - i
        yy = ys[i] + (ys[i + 1] - ys[i]) * t - HB[1]
        spec = HEAD[::-1]
        rx = spec[i][1] + (spec[i + 1][1] - spec[i][1]) * t; rz = spec[i][2] + (spec[i + 1][2] - spec[i][2]) * t
        for x in range(w):
            th = ((x + 0.5) / w - 0.5) * 2 * math.pi
            n = np.array([math.sin(th) / max(rx, 1e-3), 0.25 if yy > 0.2 else 0.0, math.cos(th) / max(rz, 1e-3)])
            if yy > 0.24: n[1] += (yy - 0.24) * 30
            l = lam(n) * 0.95
            sx = math.sin(th) * rx
            d, brow = socket(sx, yy) if math.cos(th) > 0.3 else (0.0, 0.0)
            l = l * (1 - 0.85 * d) + 0.08 * brow
            if yy < 0.05: l *= 0.7                               # under the chin
            c = voidpix(l, x, y, 3) if d < 0.3 else tone(VOID, l, x, y, 0.6)
            PX[x0 + x, y0 + y] = c + (255,)
    paint("neck", lambda x, y, w, h: voidpix(lam(around(x, w)) * 0.8, x, y, 5))
    # the torso: shaded round, faint ribs of shadow, the violet drifting; the hollow's rim one violet ring
    def torsopix(x, y, w, h):
        n = around(x, w) + [0, 0.35 - y / h * 0.4, 0]
        l = lam(n) * 0.95
        cx = abs((x + 0.5) / w - 0.5) * 2 * math.pi
        if 22 <= y <= 30 and cx < 0.5: l -= 0.12
        return voidpix(l, x, y, 7)
    paint("torso", torsopix)
    paint("hips", lambda x, y, w, h: voidpix(lam(around(x, w)) * 0.85 - 0.1 * (y / h), x, y, 9))
    paint("arm", lambda x, y, w, h: voidpix(lam(around(x, w) + [0, 0.3, 0]) * 0.9, x, y, 11))
    paint("fore", lambda x, y, w, h: voidpix(lam(around(x, w)) * 0.85, x, y, 13))
    paint("hand", lambda x, y, w, h: voidpix(0.25 + 0.35 * math.sin((x + 0.5) / w * math.pi), x, y, 15))
    paint("finger", lambda x, y, w, h: tone(VOID, 0.2 + 0.4 * math.sin((x + 0.5) / w * math.pi) - 0.15 * (y / h), x, y))
    paint("thigh", lambda x, y, w, h: voidpix(lam(around(x, w)) * 0.85, x, y, 17))
    # the shins fray as they near the ground: holes open on a fixed 4 x 4 dither, fewer than half kept at the ankle
    def shinpix(x, y, w, h):
        v = (y + 0.5) / h
        keep = 1.0 - 0.6 * max(0.0, (v - 0.3) / 0.7) ** 1.3
        a = 255 if BAYER[y % 4, x % 4] < keep else 0
        return voidpix(lam(around(x, w)) * 0.8 - 0.2 * v, x, y, 19) + (a,)
    paint("shin", shinpix)
    paint("foot", lambda x, y, w, h: tone(VOID, 0.25 + 0.25 * math.sin((x + 0.5) / w * math.pi), x, y) + ((255 if BAYER[y % 4, x % 4] < 0.55 else 0),))
    paint("flick", lambda x, y, w, h: tone(VOID, 0.12 + 0.2 * (1 - y / h), x, y))
    # the eyes: a bright core, gold, darker gold at the corners
    def eyepix(x, y, w, h):
        dx, dy = abs((x + 0.5) / w - 0.5) * 2, abs((y + 0.5) / h - 0.5) * 2
        d = dx * 0.8 + dy * 0.5
        return GOLD[5] if d < 0.25 else GOLD[4] if d < 0.5 else GOLD[3] if d < 0.75 else GOLD[2]
    paint("eye", eyepix)
    paint("core", lambda x, y, w, h: CORE)
    paint("mote", lambda x, y, w, h: VOID[2] if (x + y) % 3 else VOID[3])
    paint("mote_v", lambda x, y, w, h: VIOLET[1] if (x + y) % 3 else VIOLET[2])

# ---------------------------------------------------------------------------------------------
# Writing the model
# ---------------------------------------------------------------------------------------------

MATS = {"void": {"name": "void_body"}, "fray": {"name": "void_fray", "mask": True},
        "eyes": {"name": "void_eyes", "emissive": 1.0}, "core": {"name": "void_core"}, "mote": {"name": "void_mote"}}

def cube(region):
    """One shared unit cube for the motes."""
    P, N, T = [], [], []
    for ax in range(3):
        for sgn in (1, -1):
            n = np.zeros(3); n[ax] = sgn
            u_ = np.zeros(3); u_[(ax + 1) % 3] = 1; v_ = np.cross(n, u_)
            c = n * 0.5
            corners = [c + (u_ * a + v_ * b) * 0.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for i0, i1, i2 in ((0, 1, 2), (0, 2, 3)):
                for i in (i0, i1, i2):
                    P.append(corners[i]); N.append(n); T.append(uv(region, (corners[i] @ u_) + 0.5, (corners[i] @ v_) + 0.5))
    return P, N, T

def write_glb(path, png):
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_darkness_void.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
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
    gl["images"].append({"bufferView": view(png), "mimeType": "image/png", "name": "darkness_void_texture"})
    mi = {}
    for m, o in MATS.items():
        d = {"name": o["name"], "doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.95}}
        if o.get("mask"): d["alphaMode"] = "MASK"; d["alphaCutoff"] = 0.5
        if o.get("emissive"): d["emissiveTexture"] = {"index": 0}; d["emissiveFactor"] = [o["emissive"]] * 3
        gl["materials"].append(d); mi[m] = len(gl["materials"]) - 1
    gl["nodes"].append({"name": "darkness_void", "children": []})
    index = {}
    for name, par, _ in JOINTS:
        index[name] = len(gl["nodes"])
        gl["nodes"].append({"name": name, "translation": ((PIVOT[name] - (PIVOT[par] if par else 0)) * SCALE).tolist()})
    for name, par, _ in JOINTS:
        node = gl["nodes"][index[name]]
        if par: gl["nodes"][index[par]].setdefault("children", []).append(index[name])
        else: gl["nodes"][0]["children"].append(index[name])
        prims = []
        for (j, m), tris in PARTS.items():
            if j != name: continue
            P, N, T = [], [], []
            for a, b, c, ta, tb, tc in tris:
                n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
                if ln < 1e-12: continue
                n /= ln
                for p, t in ((a, ta), (b, tb), (c, tc)):
                    P.append((p - PIVOT[name]) * SCALE); N.append(n); T.append(t)
            prims.append({"attributes": {"POSITION": acc(P, "VEC3"), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi[m]})
        if prims:
            gl["meshes"].append({"name": name, "primitives": prims}); node["mesh"] = len(gl["meshes"]) - 1
    # the motes: two shared cube shapes, one node per mote, hung on its joint
    shared = {}
    for kind in ("mote", "mote_v"):
        P, N, T = cube(kind)
        gl["meshes"].append({"name": kind, "primitives": [{"attributes": {"POSITION": acc(P, "VEC3"), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi["mote"]}]})
        shared[kind] = len(gl["meshes"]) - 1
    for name, joint, local, size, kind, group, phase in MOTES:
        gl["nodes"].append({"name": name, "mesh": shared[kind], "translation": (np.asarray(local) * SCALE).tolist(), "scale": [size * SCALE] * 3,
                            "extras": {"group": group, "phase": round(phase, 3)}})
        gl["nodes"][index[joint]].setdefault("children", []).append(len(gl["nodes"]) - 1)
    gl["nodes"][0]["extras"] = {"eye_L": (np.array(EYES["eye_L"]) * SCALE).tolist(), "eye_R": (np.array(EYES["eye_R"]) * SCALE).tolist(), "height": round(2.30 * SCALE, 3)}
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    while len(blob) % 4: blob.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    with open(path, "wb") as f: f.write(out)
    return out

def main():
    global SCALE, OUT_GLB, OUT_JSON
    if "--shadow" in sys.argv:
        # The Darkness in shadow form takes this same figure at the shadow form's own size: 2 m tall
        # (the user's word, 25 October 2026), so everything is drawn 2.0 / 2.3 as large.
        SCALE = 2.0 / 2.30
        OUT_GLB = os.path.join(REPO, "godot", "darkness", "shadow", "darkness_shadow_figure.glb")
        OUT_JSON = os.path.join(HERE, "darkness_shadow_figure.json")
    build_head(); build_body(); motes()
    paint_all()
    os.makedirs(OUT_TEX, exist_ok=True)
    SHEET.save(os.path.join(OUT_TEX, "darkness_void_texture.png"))
    SHEET.resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(OUT_TEX, "darkness_void_texture_x4.png"))
    buf = io.BytesIO(); SHEET.save(buf, "PNG")
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    data = write_glb(OUT_GLB, buf.getvalue())
    with open(OUT_JSON, "w") as f: json.dump({"data": base64.b64encode(data).decode()}, f)
    print("triangles", sum(len(t) for t in PARTS.values()), "motes", len(MOTES), "joints", len(JOINTS), "bytes", len(data))

if __name__ == "__main__":
    main()
