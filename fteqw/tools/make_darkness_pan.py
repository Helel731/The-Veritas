#!/usr/bin/env python3
## The Veritas - The Darkness in the form of Pan, generated from code.
##
## One of the forms The Darkness can take (the user's decision, 25 October 2026): the old god
## of the wild, as the Greeks drew him, but made his: a tall, lean man with pale skin from the
## waist up, and from the waist down the black, shaggy legs of a goat on cloven hooves. Small
## black goat horns curve back from his brow, ridged like a wild goat's; black goat ears stand
## out from the sides of his head; a small black goatee on his chin (no beard on the jaw);
## a short black tail flicks at the small of his back. He has two faces, one shown at a time:
## the long goat's face and the harder, handsome man's face (nodes face_goat and face_man), both
## cut sharp. His eyes are fully red. A thick, short moustache sits over his lip.
## A sprig of dark pine (for Pitys) rings the roots of his horns. In his right hand he carries
## the syrinx, seven reeds of dark wood bound in a row; long black hair falls to his shoulders; the Stone Wand, his core, rides at his
## left hip through a cord of braided black hair, and beats faintly gold.
##
## The model is built from simple shapes (tubes, swept curves, egg shapes and many small cones
## for the fur) in metres, standing on the ground (y = 0), facing +Z, his left at +X, the way
## glTF and Godot expect. Its parts hang on a small tree of joints (hips, legs, chest, head,
## ears, eyes, arms, hands, tail, the pipes) so his motion can come from rules, not hand
## animation. It writes:
##   godot/darkness/pan/darkness_pan.glb   the model, for the new engine
##   fteqw/tools/pan_model.json            the same model wrapped as text, for the preview page
## The preview page is fteqw/tools/pan_preview.html.
import base64
import json
import math
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCALE = 1.08                    # the whole figure is built at a man's size, then made a little taller
RNG = np.random.default_rng(731)

# ---- his colours (all in the Codex's Look of the Realm and the palette)
MATERIALS = {
    "skin":        ("#E6DFD8", 0.75),   # pale skin, lit
    "skin_shade":  ("#BDB2B4", 0.8),    # pale skin's cooler tone (knuckles, lips' edge)
    "lips":        ("#7A6268", 0.6),
    "nail":        ("#161417", 0.4),
    "fur":         ("#0D0C0E", 1.0),    # the black goat's coat
    "fur_sheen":   ("#1F1C22", 0.9),    # where the coat catches light
    "hair":        ("#0B0A0C", 1.0),    # beard, brows, the curls on his head
    "hoof":        ("#060506", 0.35),   # glossy black hooves
    "horn":        ("#141215", 0.55),   # black ridged horn
    "horn_tip":    ("#050405", 0.4),
    "ear_inner":   ("#3B2B30", 0.9),    # the dark inside of the goat's ear
    "eye":         ("#C3141D", 0.3),    # red eyes
    "pine":        ("#1E2A1E", 1.0),    # the pine sprig
    "pine_light":  ("#2D3B2A", 1.0),
    "ivy":         ("#24331F", 0.8),
    "stem":        ("#1A1410", 1.0),
    "reed":        ("#3B2416", 0.7),    # the syrinx: dark wood
    "reed_dark":   ("#2A180E", 0.7),
    "reed_band":   ("#22150C", 0.8),
    "reed_hole":   ("#0E0805", 1.0),
    "cord":        ("#1A1714", 1.0),    # braided black hair
    "wand":        ("#8C877E", 0.9),    # the Stone Wand
    "wand_shadow": ("#4A4640", 0.9),
    "wand_star":   ("#B9B3A8", 0.9),
}

# ---- the joints: name, parent, pivot (in metres, before SCALE)
JOINTS = [
    ("pan", None, (0, 0, 0)),
    ("hips", "pan", (0, 1.02, 0)),
    ("thigh_L", "hips", (0.12, 1.0, 0.0)), ("shin_L", "thigh_L", (0.14, 0.76, 0.09)),
    ("cannon_L", "shin_L", (0.145, 0.44, -0.11)), ("hoof_L", "cannon_L", (0.145, 0.12, -0.01)),
    ("thigh_R", "hips", (-0.12, 1.0, 0.0)), ("shin_R", "thigh_R", (-0.14, 0.76, 0.09)),
    ("cannon_R", "shin_R", (-0.145, 0.44, -0.11)), ("hoof_R", "cannon_R", (-0.145, 0.12, -0.01)),
    ("tail", "hips", (0, 1.07, -0.115)),
    ("chest", "hips", (0, 1.12, 0)),
    ("head", "chest", (0, 1.63, 0.0)),
    ("ear_L", "head", (0.08, 1.775, -0.012)), ("ear_R", "head", (-0.08, 1.775, -0.012)),
    ("face_goat", "head", (0, 1.63, 0.0)), ("face_man", "head", (0, 1.63, 0.0)),   # his two faces; one shows at a time
    ("eye_L", "head", (0.034, 1.786, 0.088)), ("eye_R", "head", (-0.034, 1.786, 0.088)),
    ("arm_L", "chest", (0.205, 1.50, -0.01)), ("fore_L", "arm_L", (0.255, 1.235, -0.04)),
    ("hand_L", "fore_L", (0.262, 0.99, 0.035)),
    ("arm_R", "chest", (-0.205, 1.50, -0.01)), ("fore_R", "arm_R", (-0.255, 1.235, -0.04)),
    ("hand_R", "fore_R", (-0.262, 0.99, 0.035)),
    ("pipes", "pan", (0, 0, 0)),          # placed below, in his right hand
]
PIVOT = {n: np.array(p, float) for n, _, p in JOINTS}
PARENT = {n: par for n, par, _ in JOINTS}

PARTS = {}      # (joint, material) -> [vertex arrays, face arrays]


def put(joint, mat, V, F):
    lst = PARTS.setdefault((joint, mat), [[], [], 0])
    lst[0].append(np.asarray(V, float))
    lst[1].append(np.asarray(F, int) + lst[2])
    lst[2] += len(V)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def perp(d):
    a = np.array([0, 1, 0]) if abs(d[1]) < 0.9 else np.array([1, 0, 0])
    n = unit(np.cross(d, a))
    return n, unit(np.cross(d, n))


def rot_to(a, b):
    """The turn that carries direction a onto direction b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(np.dot(a, b))
    if c < -0.9999:
        n, _ = perp(a)
        return 2 * np.outer(n, n) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def rot_axis(axis, ang):
    x, y, z = unit(axis)
    c, s = math.cos(ang), math.sin(ang)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


# ---- shapes
def tube(points, radii, seg=10, caps=(True, True), squash=None, up=None):
    """A tube swept along a path, its radius changing along the way. squash gives each ring an
    oval cross-section (width, depth); up fixes which way the oval's depth faces."""
    P = np.asarray(points, float)
    n = len(P)
    T = np.array([unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)])
    if up is not None:
        N0 = unit(np.cross(T[0], up))
    else:
        N0, _ = perp(T[0])
    Ns = [N0]
    for i in range(1, n):
        m = Ns[-1] - T[i] * np.dot(Ns[-1], T[i])
        Ns.append(unit(m))
    V, F = [], []
    for i in range(n):
        N, B = Ns[i], unit(np.cross(T[i], Ns[i]))
        sx, sy = (1.0, 1.0) if squash is None else squash[i]
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append(P[i] + radii[i] * (math.cos(a) * sx * N + math.sin(a) * sy * B))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            c, d = a + seg, b + seg
            F += [(a, c, b), (b, c, d)]
    if caps[0]:
        V.append(P[0] - T[0] * radii[0] * 0.3)
        ci = len(V) - 1
        F += [(ci, k, (k + 1) % seg) for k in range(seg)]
    if caps[1]:
        V.append(P[-1] + T[-1] * radii[-1] * 0.3)
        ci = len(V) - 1
        o = (n - 1) * seg
        F += [(ci, o + (k + 1) % seg, o + k) for k in range(seg)]
    return np.array(V), np.array(F)


def egg(c, r, nu=14, nv=10, deform=None, M=None):
    """An egg or ball shape, radii r along its own axes, turned by M, bent by deform."""
    V, F = [], []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            d = np.array([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)])
            p = d * r
            if deform is not None:
                p = deform(d, p)
            if M is not None:
                p = M @ p
            V.append(np.asarray(c) + p)
    for j in range(nv):
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            F += [(a, b, a + nu), (b, b + nu, a + nu)]
    return np.array(V), np.array(F)


def cone(base, tip, r, seg=5):
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    d = unit(tip - base)
    N, B = perp(d)
    V = [base + r * (math.cos(2 * math.pi * k / seg) * N + math.sin(2 * math.pi * k / seg) * B) for k in range(seg)]
    V += [tip, base - d * r * 0.2]
    F = [(k, seg, (k + 1) % seg) for k in range(seg)] + [((k + 1) % seg, seg + 1, k) for k in range(seg)]
    return np.array(V), np.array(F)


def loft(sections, seg=24, shape=None, caps=(True, True)):
    """A body lofted through level oval sections (y, half-width, half-depth, depth offset)."""
    V, F = [], []
    for y, rx, rz, cz in sections:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, z = rx * math.cos(a), cz + rz * math.sin(a)
            if shape is not None:
                x, z = shape(a, y, x, z, rx, rz, cz)
            V.append((x, y, z))
    n = len(sections)
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F += [(a, b, a + seg), (b, b + seg, a + seg)]
    if caps[0]:
        V.append((0, sections[0][0] - 0.01, sections[0][3]))
        ci = len(V) - 1
        F += [(ci, (k + 1) % seg, k) for k in range(seg)]
    if caps[1]:
        V.append((0, sections[-1][0] + 0.005, sections[-1][3]))
        ci = len(V) - 1
        o = (n - 1) * seg
        F += [(ci, o + k, o + (k + 1) % seg) for k in range(seg)]
    return np.array(V, float), np.array(F)


def fur_on(joint, a, b, ra, rb, count, length, base_r=(0.011, 0.018), down=1.0, skip_front=False):
    """Shaggy black fur: many small cones on a limb from a to b, hanging outwards and down."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    N, B = perp(d)
    for _ in range(count):
        t = RNG.uniform(0, 1)
        ang = RNG.uniform(0, 2 * math.pi)
        out = math.cos(ang) * N + math.sin(ang) * B
        if skip_front and out[2] > 0.75:
            continue
        p = a + (b - a) * t
        r = ra + (rb - ra) * t
        root = p + out * r * 0.8
        L = RNG.uniform(*length)
        tip = root + unit(out * 0.75 + np.array([0, -down, 0]) + np.array([0, 0, -0.15])) * L
        mat = "fur_sheen" if RNG.uniform() < 0.3 else "fur"
        put(joint, mat, *cone(root, tip, RNG.uniform(*base_r), seg=4))


# ---- the goat legs
def leg(side):
    s = 1 if side == "L" else -1
    J = lambda n: PIVOT[n + "_" + side]
    hip, knee, hock, fet = J("thigh"), J("shin"), J("cannon"), J("hoof")
    mid = np.array([s * 0.152, 0.88, 0.065])
    put("thigh_" + side, "fur", *tube([hip + [0, 0.04, -0.01], hip, mid, knee], [0.085, 0.095, 0.083, 0.055], seg=14))
    put("shin_" + side, "fur", *egg(knee, (0.055, 0.06, 0.058), 10, 8))
    sm = knee + (hock - knee) * 0.3 + np.array([0, 0, -0.015])
    put("shin_" + side, "fur", *tube([knee, sm, hock], [0.056, 0.05, 0.034], seg=12))
    put("cannon_" + side, "fur", *egg(hock + [0, 0.005, -0.012], (0.036, 0.045, 0.04), 10, 8))
    put("cannon_" + side, "fur", *tube([hock, fet], [0.032, 0.026], seg=10))
    put("hoof_" + side, "fur", *egg(fet, (0.03, 0.032, 0.032), 10, 8))
    top = np.array([s * 0.145, 0.062, 0.03])
    put("hoof_" + side, "fur", *tube([fet, top], [0.027, 0.03], seg=10, caps=(False, False)))
    # the cloven hoof: two toes, rounded in front, flat beneath, with a split between them
    for t in (-1, 1):
        def hoofshape(dn, p):
            q = p.copy()
            if q[1] < 0:
                q[1] *= 0.25
            if dn[2] > 0:
                q[0] *= 1 - 0.35 * dn[2]
            return q
        V, F = egg(np.array([s * 0.145 + t * 0.0205, 0.034, 0.042]), (0.02, 0.034, 0.058), 12, 8, hoofshape)
        V[:, 1] = np.maximum(V[:, 1], 0.0)
        put("hoof_" + side, "hoof", V, F)
        # dewclaws at the back of the fetlock
        put("hoof_" + side, "hoof", *cone(fet + [t * 0.014, -0.02, -0.03], fet + [t * 0.016, -0.05, -0.05], 0.008, 5))
    # fur: long on the haunch, shorter down the leg, a tuft over each hoof
    fur_on("thigh_" + side, hip + [0, 0.02, 0], knee, 0.092, 0.06, 95, (0.045, 0.095), (0.012, 0.02))
    fur_on("shin_" + side, knee, hock, 0.055, 0.035, 55, (0.03, 0.06))
    fur_on("cannon_" + side, hock, fet, 0.032, 0.026, 30, (0.02, 0.035), (0.008, 0.012))
    for k in range(12):
        ang = 2 * math.pi * k / 12 + RNG.uniform(-0.2, 0.2)
        out = np.array([math.cos(ang), 0, math.sin(ang)])
        root = fet + out * 0.026 + [0, 0.012, 0]
        tip = root + unit(out * 0.5 + [0, -1, 0.1]) * RNG.uniform(0.04, 0.06)
        put("hoof_" + side, "fur" if k % 3 else "fur_sheen", *cone(root, tip, 0.011, 4))


# ---- the body
def body():
    # the haunches: black fur from the waist down
    put("hips", "fur", *loft([(0.92, 0.085, 0.07, -0.01), (0.97, 0.14, 0.105, -0.01), (1.02, 0.155, 0.112, -0.01),
                               (1.07, 0.145, 0.105, -0.005), (1.10, 0.132, 0.098, 0.0)], seg=22))
    # the ragged edge of the coat at the waist, lower in front
    for k in range(46):
        a = 2 * math.pi * k / 46 + RNG.uniform(-0.05, 0.05)
        front = max(0.0, math.sin(a))
        y = 1.105 - 0.03 * front + RNG.uniform(-0.008, 0.008)
        root = np.array([0.136 * math.cos(a), y, 0.1 * math.sin(a)])
        out = np.array([math.cos(a), 0, math.sin(a)])
        tip = root + unit(out * 0.45 + [0, -1, 0]) * RNG.uniform(0.05, 0.1)
        put("hips", "fur" if k % 4 else "fur_sheen", *cone(root, tip, RNG.uniform(0.012, 0.02), 4))
    # long fur over the seat and haunches
    for _ in range(70):
        a = RNG.uniform(0, 2 * math.pi)
        y = RNG.uniform(0.94, 1.08)
        rx, rz = 0.15, 0.108
        root = np.array([rx * math.cos(a), y, -0.01 + rz * math.sin(a)])
        out = np.array([math.cos(a), 0, math.sin(a)])
        tip = root + unit(out * 0.5 + [0, -1, -0.1]) * RNG.uniform(0.05, 0.1)
        put("hips", "fur" if RNG.uniform() > 0.3 else "fur_sheen", *cone(root, tip, RNG.uniform(0.013, 0.02), 4))

    # the pale torso, lean and long, the ribs showing a little
    def torso_shape(a, y, x, z, rx, rz, cz):
        fr, bk = math.sin(a), -math.sin(a)
        side = abs(math.cos(a))
        push = 0.0
        push += 0.013 * max(0, fr) ** 2 * math.exp(-((y - 1.42) / 0.045) ** 2) * (1 - 0.6 * max(0, 1 - abs(math.cos(a)) * 3))
        push -= 0.006 * max(0, fr) ** 3 * math.exp(-((y - 1.24) / 0.05) ** 2)                 # a lean belly
        push -= 0.008 * max(0, bk) ** 8 * (1 if 1.15 < y < 1.5 else 0)                       # the spine's groove
        push += 0.0035 * side * math.sin((y - 1.26) / 0.026 * math.pi) * (1 if 1.26 < y < 1.42 else 0)   # ribs
        push -= 0.004 * math.exp(-((y - 1.15) / 0.008) ** 2) * math.exp(-(a - math.pi / 2) ** 2 / 0.01)  # navel
        m = math.hypot(x, z - cz) + 1e-9
        return x + x / m * push, z + (z - cz) / m * push
    put("chest", "skin", *loft([(1.05, 0.128, 0.095, 0.0), (1.12, 0.12, 0.086, 0.005), (1.20, 0.128, 0.09, 0.01),
                                (1.28, 0.145, 0.098, 0.012), (1.36, 0.162, 0.105, 0.012), (1.43, 0.178, 0.106, 0.008),
                                (1.48, 0.198, 0.1, 0.0), (1.515, 0.204, 0.086, -0.005), (1.545, 0.17, 0.071, -0.012),
                                (1.565, 0.12, 0.062, -0.012), (1.585, 0.075, 0.055, -0.008), (1.61, 0.052, 0.05, 0.0)],
                               seg=32, shape=torso_shape, caps=(True, False)))
    # the cord of braided black hair about his waist, knotted at the left hip
    ring = [(0.14 * math.cos(a), 1.094 - 0.02 * max(0, math.sin(a)), 0.104 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 41)]
    put("hips", "cord", *tube(ring, [0.006] * len(ring), seg=6, caps=(False, False)))
    put("hips", "cord", *egg((0.138, 1.09, 0.03), (0.014, 0.012, 0.012), 8, 6))
    put("hips", "cord", *tube([(0.138, 1.085, 0.035), (0.145, 1.04, 0.05), (0.142, 0.99, 0.055)], [0.005, 0.005, 0.004], seg=5))
    # the Stone Wand, his core, tucked through the cord at his left hip, star up and back
    wand(np.array([0.142, 0.95, 0.075]), np.array([0.16, 1.285, -0.035]))
    # the tail: short, upturned, tufted
    tp = PIVOT["tail"]
    put("tail", "fur", *tube([tp, tp + [0, 0.05, -0.03], tp + [0, 0.09, -0.04]], [0.024, 0.018, 0.01], seg=8))
    for _ in range(14):
        t = RNG.uniform(0.2, 1)
        root = tp + np.array([0, 0.09 * t, -0.04 * t]) + RNG.normal(0, 0.006, 3)
        tip = root + unit(np.array([RNG.uniform(-0.6, 0.6), RNG.uniform(0.2, 1), -0.8])) * RNG.uniform(0.03, 0.055)
        put("tail", "fur" if RNG.uniform() > 0.3 else "fur_sheen", *cone(root, tip, 0.01, 4))


def wand(a, b):
    d = unit(b - a)
    L = np.linalg.norm(b - a)
    P = lambda t: a + d * L * t
    put("hips", "wand", *tube([P(0.0), P(0.05), P(0.12), P(0.7), P(0.82)], [0.004, 0.012, 0.0095, 0.007, 0.0075], seg=8))
    put("hips", "wand_shadow", *tube([P(0.15), P(0.17)], [0.0115, 0.0115], seg=8))        # the ring above the pommel
    put("hips", "wand_shadow", *tube([P(0.82), P(0.86)], [0.013, 0.013], seg=8))          # the collar
    put("hips", "wand", *tube([P(0.86), P(0.9)], [0.006, 0.005], seg=4))                  # the stem
    # the five-pointed star, facing out from his hip
    c = P(0.955)
    face = unit(np.cross(d, [0, 0, 1])) * (1 if a[0] > 0 else -1)
    if face[0] < 0:
        face = -face
    u = d
    w = unit(np.cross(face, u))
    V, F = [c + face * 0.006, c - face * 0.006], []
    for k in range(10):
        ang = math.pi * k / 5
        r = 0.032 if k % 2 == 0 else 0.013
        V.append(c + r * (math.cos(ang) * u + math.sin(ang) * w))
    for k in range(10):
        i, j = 2 + k, 2 + (k + 1) % 10
        F += [(0, i, j), (1, j, i)]
    put("hips", "wand_star", np.array(V), np.array(F))


# ---- the arms and hands
def arm(side):
    s = 1 if side == "L" else -1
    S, E, W = PIVOT["arm_" + side], PIVOT["fore_" + side], PIVOT["hand_" + side]
    m = S + (E - S) * 0.45 + np.array([0, 0, 0.012])
    put("arm_" + side, "skin", *tube([S + (S - E) * 0.1, m, E], [0.05, 0.046, 0.036], seg=12))
    put("fore_" + side, "skin", *egg(E, (0.036, 0.04, 0.036), 10, 8))
    fm = E + (W - E) * 0.3 + np.array([s * 0.004, 0, 0.006])
    put("fore_" + side, "skin", *tube([E, fm, W], [0.037, 0.034, 0.025], seg=12))
    hand(side, W, unit(W - E))


def hand(side, W, d):
    """A long, bony hand. Built pointing down with the palm towards the body, then turned to
    follow the forearm. The right hand closes about the syrinx; the left hangs loose."""
    s = 1 if side == "L" else -1
    grip = side == "R"
    M = rot_to(np.array([0, -1, 0]), d)
    j = "hand_" + side

    def P(p):
        return W + M @ (np.array([s * p[0], p[1], p[2]]))
    V, F = egg(np.zeros(3), (0.017, 0.05, 0.043), 10, 8)
    V = np.array([P(v + [0, -0.045, 0]) for v in V])
    put(j, "skin", V, F)
    curls = [(0.5, 1.4, 2.1), (0.25, 0.55, 0.85)][0 if grip else 1]
    lens = {0.03: (0.046, 0.03, 0.022), 0.011: (0.05, 0.033, 0.024), -0.009: (0.047, 0.031, 0.022), -0.027: (0.037, 0.025, 0.019)}
    for z, seglen in lens.items():
        pts = [np.array([0.0, -0.088, z])]
        th = 0.0
        for k in range(3):
            th = curls[k]
            pts.append(pts[-1] + seglen[k] * np.array([-math.sin(th), -math.cos(th), 0]))
        put(j, "skin", *tube([P(p) for p in pts], [0.0088, 0.0082, 0.0076, 0.0068], seg=6))
        tipd = pts[-1] - pts[-2]
        put(j, "nail", *egg(P(pts[-1] - unit(tipd) * 0.005 + [0.004, 0, 0]), (0.005, 0.004, 0.006), 6, 4))
        put(j, "skin_shade", *egg(P(pts[0] + [0.002, 0.004, 0]), (0.009, 0.007, 0.009), 6, 4))   # knuckle
    th1, th2 = (0.6, 1.2) if grip else (0.35, 0.6)
    t0 = np.array([-0.008, -0.03, 0.035])
    t1 = t0 + 0.035 * np.array([-math.sin(th1) * 0.6, -math.cos(th1), 0.5])
    t2 = t1 + 0.03 * np.array([-math.sin(th2), -math.cos(th2), 0.2])
    put(j, "skin", *tube([P(t0), P(t1), P(t2)], [0.012, 0.0095, 0.008], seg=6))
    put(j, "nail", *egg(P(t2), (0.005, 0.004, 0.005), 6, 4))


# ---- the head
def head():
    c = np.array([0, 1.765, 0.005])

    def face(dn, p):
        x, y, z = dn
        q = p.copy()
        if y < 0:                                   # a long, narrow jaw ending in a pointed chin
            q[0] *= 1 - 0.42 * (-y) ** 1.3
            q[2] += 0.012 * max(0, z) * (-y) ** 2
            q[1] *= 1.08
        if y > 0 and z < 0:                         # a deep skull behind
            q *= 1 + 0.05 * y * (-z)
        g = lambda v, m, w: math.exp(-((v - m) / w) ** 2)
        if z > 0:
            q[2] += 0.014 * g(y, 0.27, 0.06) * (1 - 0.3 * abs(x)) * z          # the brow ridge, sharp-edged
            q[2] -= 0.013 * g(abs(x), 0.36, 0.11) * g(y, 0.12, 0.07) * z       # deep eye sockets
            q[2] += 0.03 * g(x, 0, 0.065) * g(y, -0.08, 0.17) * z              # the long, narrow nose
            q[2] += 0.008 * g(x, 0, 0.08) * g(y, -0.24, 0.04) * z              # its pointed tip
            q[0] += 0.013 * np.sign(x) * g(abs(x), 0.6, 0.1) * g(y, 0.0, 0.08)  # high, sharp cheekbones
            q[2] -= 0.005 * g(abs(x), 0.0, 0.3) * g(y, -0.47, 0.035) * z       # the line of the mouth
            q[2] -= 0.012 * g(abs(x), 0.55, 0.13) * g(y, -0.22, 0.12) * z       # hollow cheeks beneath them
            q[0] += 0.007 * np.sign(x) * g(y, -0.5, 0.07) * g(abs(x), 0.55, 0.15)  # a clean edge to the jaw
        return q
    put("face_goat", "skin", *egg(c, np.array([0.083, 0.112, 0.098]), 30, 24, face))
    put("face_goat", "lips", *egg((0, 1.707, 0.097), (0.019, 0.004, 0.005), 10, 6))

    def man(dn, p):
        """The man's face: shorter and harder, a squared jaw, high sharp cheekbones, a hooked nose
        and a thin, straight mouth; handsome and cold rather than goatish."""
        x, y, z = dn
        q = p.copy()
        g = lambda v, m, w: math.exp(-((v - m) / w) ** 2)
        if y < 0:
            q[0] *= 1 - 0.1 * (-y) ** 2.5                                        # the jaw stays wide, then turns hard
            q[0] += 0.016 * np.sign(x) * g(y, -0.55, 0.09) * g(abs(x), 0.6, 0.15)  # the hard angle of the jaw
            q[1] *= 0.97
        if y > 0 and z < 0:
            q *= 1 + 0.05 * y * (-z)
        if z > 0:
            q[2] += 0.009 * g(y, 0.26, 0.07) * (1 - 0.3 * abs(x)) * z          # a straight, heavy brow
            q[2] -= 0.013 * g(abs(x), 0.36, 0.11) * g(y, 0.13, 0.06) * z       # deep sockets
            q[2] += 0.025 * g(x, 0, 0.06) * g(y, -0.06, 0.13) * z               # the narrow nose
            q[2] += 0.009 * g(x, 0, 0.07) * g(y, 0.04, 0.04) * z               # the hook at its bridge
            q[2] += 0.004 * g(x, 0, 0.1) * g(y, -0.19, 0.04) * z               # its point
            q[0] += 0.018 * np.sign(x) * g(abs(x), 0.62, 0.09) * g(y, 0.02, 0.07)  # high, sharp cheekbones
            q[2] -= 0.013 * g(abs(x), 0.6, 0.12) * g(y, -0.22, 0.1) * z        # hollows beneath them
            q[2] -= 0.004 * g(abs(x), 0.0, 0.32) * g(y, -0.42, 0.03) * z       # a thin, straight mouth
            q[2] += 0.01 * g(x, 0, 0.2) * g(y, -0.8, 0.12) * z                 # a firm, square chin
        return q
    put("face_man", "skin", *egg(c, np.array([0.084, 0.102, 0.097]), 30, 24, man))
    put("face_man", "lips", *egg((0, 1.712, 0.094), (0.021, 0.0028, 0.004), 10, 6))
    # the neck, rising from the shoulders
    put("head", "skin", *tube([(0, 1.555, -0.012), (0, 1.62, 0.0), (0, 1.69, 0.004)], [0.053, 0.047, 0.044], seg=14))
    for s, side in ((1, "L"), (-1, "R")):
        e = PIVOT["eye_" + side]
        tilt = rot_axis([0, 0, 1], s * 0.25)
        put("eye_" + side, "eye", *egg(e, (0.0145, 0.0072, 0.006), 12, 8, M=tilt))
        # brows: black, slanting up at the outer ends
        put("head", "hair", *tube([e + [-s * 0.012, 0.016, 0.006], e + [s * 0.006, 0.019, 0.004], e + [s * 0.022, 0.026, -0.004]],
                                  [0.0045, 0.0042, 0.003], seg=5))
        ears(side)
        horn(side)
    hair(c)
    beard()
    wreath(c)


def ears(side):
    s = 1 if side == "L" else -1
    p = PIVOT["ear_" + side]
    # a goat's ear: a long leaf, standing out sideways and drooping a little, tipped back
    M = rot_axis([0, 1, 0], -s * 0.35) @ rot_axis([0, 0, 1], -s * 0.32)
    c = p + M @ np.array([s * 0.06, 0, 0])

    def leaf(dn, q):
        q = q.copy()
        q[1] *= 1 - 0.5 * abs(dn[0]) ** 2       # narrow towards the tip and the root
        return q
    put("ear_" + side, "fur", *egg(c, (0.064, 0.026, 0.008), 14, 8, leaf, M))
    put("ear_" + side, "ear_inner", *egg(c + M @ np.array([s * 0.004, 0, 0.0055]), (0.05, 0.016, 0.004), 12, 6, leaf, M))


def horn(side):
    s = 1 if side == "L" else -1
    base = np.array([s * 0.044, 1.858, 0.04])
    pts, rad, sq = [], [], []
    p = base.copy()
    n, L = 20, 0.15                                     # small horns (the user's call, made smaller twice)
    for i in range(n + 1):
        t = i / n
        pts.append(p.copy())
        ridge = 1 + (0.09 * max(0.0, math.sin(2 * math.pi * 5 * t)) if t < 0.8 else 0)
        rad.append((0.019 * (1 - t) ** 0.85 + 0.002) * ridge)
        sq.append((1.0, 0.78))
        pitch = math.radians(22 + 95 * t ** 1.1)            # up, then curving back over the skull
        yaw = math.radians(16 + 22 * t)                    # flaring a little outwards
        dirv = np.array([s * math.sin(yaw) * 0.9, math.cos(pitch), -math.sin(pitch)])
        p = p + unit(dirv) * (L / n)
    k = int(n * 0.84)
    put("head", "horn", *tube(pts[:k + 1], rad[:k + 1], seg=10, caps=(True, False), squash=sq[:k + 1], up=[s, 0, 0]))
    put("head", "horn_tip", *tube(pts[k:], rad[k:], seg=10, caps=(False, True), squash=sq[k:], up=[s, 0, 0]))
    HORN_TIPS[side] = (pts[-1] * SCALE - PIVOT["head"] * SCALE).tolist()


def hair(c):
    r = np.array([0.083, 0.112, 0.098])
    for _ in range(140):
        d = unit(RNG.normal(0, 1, 3))
        if d[1] < -0.35 or (d[2] > 0.45 and d[1] < 0.75):
            continue
        if d[1] < 0.2 and d[2] > -0.1:
            continue
        if d[2] > 0.15 and d[1] < 0.85:
            continue
        p = c + d * r * 0.96
        put("head", "hair", *egg(p, np.full(3, RNG.uniform(0.016, 0.026)), 7, 5))
    # long black hair (the user's call): locks from the back and sides of the skull, falling behind
    # the ears, over the nape and down onto the shoulders and upper back, each lying just clear of the body
    sections = [(1.44, 0.175, 0.108, 0.008), (1.48, 0.198, 0.1, 0.0), (1.515, 0.204, 0.086, -0.005),
                (1.545, 0.17, 0.071, -0.012), (1.565, 0.12, 0.062, -0.012), (1.585, 0.075, 0.055, -0.008),
                (1.61, 0.052, 0.05, 0.0), (1.70, 0.05, 0.05, 0.0)]

    def clear(y, dx, dz, gap):
        """A point at height y, in the direction (dx, dz), just outside the shoulders and neck."""
        ys = [t[0] for t in sections]
        rx = np.interp(y, ys, [t[1] for t in sections])
        rz = np.interp(y, ys, [t[2] for t in sections])
        cz = np.interp(y, ys, [t[3] for t in sections])
        return np.array([dx * (rx + gap), y, cz + dz * (rz + gap)])
    for k in range(64):
        az = math.radians(RNG.uniform(-96, 96))            # 0 is straight behind him
        dx, dz = math.sin(az), -math.cos(az)
        el = math.radians(RNG.uniform(15, 55))
        root = c + np.array([dx * r[0] * math.cos(el), r[1] * math.sin(el), dz * r[2] * math.cos(el)]) * 0.97
        side = c + np.array([dx * 0.096, -0.02, dz * 0.108])
        end_y = RNG.uniform(1.46, 1.53)
        # lower down, every lock swings behind the shoulders, so none lies on top of them
        bx, bz = dx * 0.5, dz - 0.6
        n = math.hypot(bx, bz)
        bx, bz = bx / n, bz / n
        mx, mz = (dx + bx) / 2, (dz + bz) / 2
        pts = [root, side, clear(1.64, dx, dz, 0.03), clear(1.575, mx, mz, 0.024), clear(end_y, bx, bz, 0.03)]
        pts[-1] = pts[-1] + np.array([RNG.uniform(-0.01, 0.01), 0, 0])
        put("head", "hair" if RNG.uniform() > 0.25 else "fur_sheen",
            *tube(pts, [0.013, 0.016, 0.014, 0.011, 0.004], seg=5))


def beard():
    """A small goatee on the chin and a thick, short moustache over the lip; no beard on the jaw."""
    pts = [(0, 1.676, 0.088), (0, 1.656, 0.091), (0, 1.632, 0.088), (0, 1.61, 0.084)]
    put("head", "hair", *tube(pts, [0.015, 0.013, 0.008, 0.002], seg=10, squash=[(1, 0.7)] * 4, up=[1, 0, 0]))
    for _ in range(18):
        t = RNG.uniform(0, 0.7)
        y = 1.672 - 0.06 * t
        w = 0.013 * (1 - t)
        root = np.array([RNG.uniform(-w, w), y, 0.087 + RNG.uniform(-0.006, 0.006)])
        put("head", "hair", *cone(root, root + [root[0] * 0.2, -RNG.uniform(0.015, 0.03), 0.003], 0.005, 4))
    # the moustache: thick and short, a dense black bar over the upper lip, ending at the corners of the mouth
    m = [(-0.029, 1.71, 0.092), (-0.016, 1.718, 0.101), (0, 1.721, 0.105), (0.016, 1.718, 0.101), (0.029, 1.71, 0.092)]
    put("head", "hair", *tube(m, [0.004, 0.008, 0.0085, 0.008, 0.004], seg=8, squash=[(1, 0.75)] * 5, up=[0, 0, 1]))
    for k in range(14):
        x = -0.024 + 0.048 * k / 13
        root = np.array([x, 1.719 - 220 * x * x * 0.04, 0.103 - 9 * x * x])
        put("head", "hair", *cone(root, root + [x * 0.15, -0.011, 0.002], 0.0045, 4))


def wreath(c):
    """A sprig of dark pine and a few ivy leaves, ringing the roots of his horns."""
    ring = []
    for a in np.linspace(0, 2 * math.pi, 49):
        ring.append(c + np.array([0.088 * math.cos(a), 0.072 + 0.018 * math.sin(a), 0.098 * math.sin(a) - 0.002]))
    put("head", "stem", *tube(ring, [0.0055] * len(ring), seg=5, caps=(False, False)))
    for p in ring[:-1]:
        for _ in range(4):
            dn = unit(RNG.normal(0, 1, 3) + (p - c) * 4)
            put("head", "pine" if RNG.uniform() > 0.35 else "pine_light", *cone(p, p + dn * RNG.uniform(0.018, 0.03), 0.0035, 3))
    for k in range(7):
        a = 2 * math.pi * (k + 0.5) / 7
        p = ring[int(a / (2 * math.pi) * 48)]
        out = unit(p - c)
        M = rot_to([0, 0, 1], out)
        put("head", "ivy", *egg(p + out * 0.008, (0.014, 0.012, 0.003), 8, 5, M=M))


# ---- the syrinx: seven reeds of dark wood, bound in a row, tops level
REEDS = [0.215, 0.19, 0.166, 0.146, 0.128, 0.112, 0.097]


def syrinx():
    for i, L in enumerate(REEDS):
        x = -0.057 + i * 0.019
        mat = "reed" if i % 2 == 0 else "reed_dark"
        put("pipes", mat, *tube([(x, 0, 0), (x, -L * 0.55, 0), (x, -L * 0.56, 0), (x, -L, 0)],
                                [0.0085, 0.0085, 0.0092, 0.0085], seg=8, caps=(False, True)))
        V, F = egg((x, -0.004, 0), (0.0062, 0.001, 0.0062), 8, 4)
        put("pipes", "reed_hole", V, F)
    for y in (-0.028, -0.07):
        for z in (0.0095, -0.0095):
            put("pipes", "reed_band", *tube([(-0.068, y, z), (0.068, y, z)], [0.004, 0.004], seg=5))
        for x in (-0.068, 0.068):
            put("pipes", "cord", *egg((x, y, 0), (0.005, 0.007, 0.012), 6, 4))


HORN_TIPS = {}
# where his hands close on the pipes (in the pipes' own frame), and how the pipes sit at his lips
GRIP_R = np.array([-0.072, -0.058, 0.0])
GRIP_L = np.array([0.072, -0.04, 0.0])
PLAY_AT = np.array([0.0, 1.706, 0.117])         # the reeds' tops, just before his lips (before SCALE)


def place_pipes():
    """In his right hand, hanging at his side: the row points forwards, the long reed behind."""
    R = rot_axis([0, 1, 0], -math.pi / 2)
    W, E = PIVOT["hand_R"], PIVOT["fore_R"]
    palm = W + unit(W - E) * 0.07 + np.array([0.012, 0, 0.0])
    T = palm - R @ GRIP_R
    return R, T


# ---- writing the glTF
def normals(V, F):
    N = np.zeros_like(V)
    tri = V[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def hex_rgb(h):
    h = h.lstrip("#")
    return [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]


def write_glb(path):
    mats = list(MATERIALS)
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_darkness_pan.py"},
          "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [], "meshes": [], "materials": [],
          "accessors": [], "bufferViews": [], "buffers": []}
    for m in mats:
        col, rough = MATERIALS[m]
        mat = {"name": m, "pbrMetallicRoughness": {"baseColorFactor": hex_rgb(col) + [1.0], "metallicFactor": 0.0, "roughnessFactor": rough}}
        if m == "eye":
            mat["emissiveFactor"] = [c * 0.5 for c in hex_rgb(col)]
        gl["materials"].append(mat)
    blob = bytearray()

    def view(data, target):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        gl["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        return len(gl["bufferViews"]) - 1

    def acc(arr, kind):
        if kind == "idx":
            a = np.asarray(arr, np.uint32).ravel()
            v = view(a.tobytes(), 34963)
            gl["accessors"].append({"bufferView": v, "componentType": 5125, "count": int(a.size), "type": "SCALAR"})
        else:
            a = np.asarray(arr, np.float32)
            v = view(a.tobytes(), 34962)
            d = {"bufferView": v, "componentType": 5126, "count": int(len(a)), "type": "VEC3"}
            if kind == "pos":
                d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
            gl["accessors"].append(d)
        return len(gl["accessors"]) - 1

    index = {n: i for i, (n, _, _) in enumerate(JOINTS)}
    pipesR, pipesT = place_pipes()
    for name, par, _ in JOINTS:
        node = {"name": name}
        here = PIVOT[name]
        if name == "pipes":
            q = quat(pipesR)
            node["rotation"] = q
            node["translation"] = (pipesT * SCALE).tolist()
        else:
            node["translation"] = ((here - (PIVOT[par] if par else 0)) * SCALE).tolist()
        kids = [index[n] for n, p, _ in JOINTS if p == name]
        if kids:
            node["children"] = kids
        prims = []
        for (j, m), (Vs, Fs, _) in PARTS.items():
            if j != name:
                continue
            V = np.concatenate(Vs)
            F = np.concatenate(Fs)
            Nn = normals(V, F)
            if name == "pipes":
                local = V * SCALE
            else:
                local = (V - here) * SCALE
            prims.append({"attributes": {"POSITION": acc(local, "pos"), "NORMAL": acc(Nn, "nrm")},
                          "indices": acc(F, "idx"), "material": mats.index(m)})
        if prims:
            gl["meshes"].append({"name": name, "primitives": prims})
            node["mesh"] = len(gl["meshes"]) - 1
        gl["nodes"].append(node)
    # what the preview's rules need: where the horns end, how the pipes sit at his lips, the grips
    gl["nodes"][0]["extras"] = {
        "horn_tips": HORN_TIPS,
        "play_at": (PLAY_AT * SCALE).tolist(),
        "grip_R": (GRIP_R * SCALE).tolist(), "grip_L": (GRIP_L * SCALE).tolist(),
        "height": float(max(np.concatenate(v[0]).max(0)[1] for k, v in PARTS.items() if k[0] != "pipes") * SCALE),
    }
    while len(blob) % 4:
        blob.append(0)
    gl["buffers"].append({"byteLength": len(blob)})
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
    out += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out)
    return out


def quat(M):
    t = M.trace()
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [(M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s, 0.25 * s]
    i = int(np.argmax(np.diag(M)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + M[i, i] - M[j, j] - M[k, k]) * 2
    q = [0, 0, 0, 0]
    q[i] = 0.25 * s
    q[j] = (M[j, i] + M[i, j]) / s
    q[k] = (M[k, i] + M[i, k]) / s
    q[3] = (M[k, j] - M[j, k]) / s
    return q


def main():
    leg("L")
    leg("R")
    body()
    arm("L")
    arm("R")
    head()
    syrinx()
    data = write_glb(os.path.join(REPO, "godot", "darkness", "pan", "darkness_pan.glb"))
    with open(os.path.join(HERE, "pan_model.json"), "w") as f:
        json.dump({"data": base64.b64encode(data).decode()}, f)
    tris = sum(len(np.concatenate(v[1])) for v in PARTS.values())
    print(f"Pan: {tris} triangles, {len(data) // 1024} KB")


if __name__ == "__main__":
    main()
