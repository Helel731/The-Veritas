#!/usr/bin/env python3
## The Veritas - a vampire of the realm, and the great bat a vampire becomes, generated from code.
##
## A preview model for the Codex's look of the Blood (The Look of the Realm, "Vampires, age and
## rebirth"): one of the Kindled, 1.8 m tall, dressed as a player might dress for the night (a
## long dark coat with a high collar, a crimson shirt, dark trousers and boots), built so the
## preview page can show every stage the Codex describes by switching colours and parts on and
## off. The skin and eye colours are set by the page (mortal, vampire, the Beast's stages).
## Extra parts, hidden until their stage: fangs, claws, the shadow that sinks the eyes, and a
## second, gaunt face for Ravening. A second model, the great bat of bat form, stands beside
## him in the same file: a 1.2 m wingspan, near-black fur, dark red-grey wings with the finger
## bones showing, small red eyes; each wing hangs on two joints so it can beat.
##
## Metres, Y up, facing +Z, his left at +X. Every part hangs on a joint so all motion comes
## from rules. It writes:
##   godot/vampire/vampire.glb          the model, for the new engine
##   fteqw/tools/vampire_model.json     the same model wrapped as text, for the preview page
## The preview page is fteqw/tools/vampire_preview.html.
import base64
import json
import math
import os
import struct

import numpy as np

from make_darkness_pan import cone, egg, hex_rgb, loft, normals, quat, rot_axis, rot_to, tube, unit

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RNG = np.random.default_rng(1897)

MATERIALS = {
    "skin":       ("#D2A98A", 0.7),    # set by the page: mortal, vampire pale, or the Beast's grey
    "lips":       ("#9A6A62", 0.6),
    "eye_white":  ("#E8E4DC", 0.4),    # set by the page (red at Ravening)
    "iris":       ("#4A3324", 0.4),    # set by the page (red once the Blood is in them)
    "hair":       ("#0B0A0C", 0.9),
    "coat":       ("#1C1A20", 0.8),    # a long coat of dark wool
    "coat_edge":  ("#2C2832", 0.7),
    "shirt":      ("#5C0F1A", 0.7),    # crimson
    "trousers":   ("#141218", 0.8),
    "boots":      ("#0E0C10", 0.35),
    "buckle":     ("#6A5A3A", 0.4),    # dull bronze
    "fang":       ("#F2EEE6", 0.3),
    "claw":       ("#2A1A1C", 0.4),    # Hungering: the fingers lengthen into claws
    "socket":     ("#3A2028", 1.0),    # Hungering: the shadow that sinks the eyes
    "bat_fur":    ("#1A1418", 1.0),
    "membrane":   ("#3A2A30", 0.8),
    "wing_bone":  ("#241A1E", 0.8),
    "bat_eye":    ("#B0141E", 0.3),
}

JOINTS = [
    ("vampire", None, (0, 0, 0)),
    ("hips", "vampire", (0, 0.95, 0)),
    ("thigh_L", "hips", (0.1, 0.93, 0.0)), ("shin_L", "thigh_L", (0.105, 0.5, 0.02)), ("foot_L", "shin_L", (0.11, 0.09, -0.01)),
    ("thigh_R", "hips", (-0.1, 0.93, 0.0)), ("shin_R", "thigh_R", (-0.105, 0.5, 0.02)), ("foot_R", "shin_R", (-0.11, 0.09, -0.01)),
    ("chest", "hips", (0, 1.05, 0)),
    ("head", "chest", (0, 1.55, 0.0)),
    ("face_human", "head", (0, 1.55, 0)), ("face_beast", "head", (0, 1.55, 0)),
    ("eye_L", "head", (0.033, 1.687, 0.079)), ("eye_R", "head", (-0.033, 1.687, 0.079)),
    ("arm_L", "chest", (0.19, 1.43, -0.01)), ("fore_L", "arm_L", (0.225, 1.16, -0.035)), ("hand_L", "fore_L", (0.235, 0.9, 0.02)),
    ("arm_R", "chest", (-0.19, 1.43, -0.01)), ("fore_R", "arm_R", (-0.225, 1.16, -0.035)), ("hand_R", "fore_R", (-0.235, 0.9, 0.02)),
    ("bat", None, (0, 0, 0)),
    ("wing_L", "bat", (0.035, 0.0, 0.03)), ("wingtip_L", "wing_L", (0.27, 0.01, 0.0)),
    ("wing_R", "bat", (-0.035, 0.0, 0.03)), ("wingtip_R", "wing_R", (-0.27, 0.01, 0.0)),
]
PIVOT = {n: np.array(p, float) for n, _, p in JOINTS}
PARTS = {}


def put(joint, mat, V, F):
    lst = PARTS.setdefault((joint, mat), [[], [], 0])
    lst[0].append(np.asarray(V, float))
    lst[1].append(np.asarray(F, int) + lst[2])
    lst[2] += len(V)


# ---- legs: trousers to the knee-high boots
def leg(side):
    s = 1 if side == "L" else -1
    hip, knee, ank = PIVOT["thigh_" + side], PIVOT["shin_" + side], PIVOT["foot_" + side]
    put("thigh_" + side, "trousers", *tube([hip + [0, 0.05, 0], hip, (hip + knee) / 2 + [0, 0, 0.01], knee], [0.08, 0.085, 0.07, 0.055], seg=12))
    put("shin_" + side, "trousers", *tube([knee, knee + (ank - knee) * 0.4], [0.055, 0.05], seg=12))
    put("shin_" + side, "boots", *tube([knee + (ank - knee) * 0.38, knee + (ank - knee) * 0.42, ank], [0.057, 0.055, 0.045], seg=12))
    put("shin_" + side, "boots", *egg(knee + (ank - knee) * 0.38, (0.06, 0.012, 0.06), 12, 4))   # the boot's top
    put("foot_" + side, "boots", *egg(ank + [0, -0.035, 0.05], (0.048, 0.05, 0.13), 12, 8))
    put("foot_" + side, "boots", *egg(ank + [0, -0.075, 0.05], (0.05, 0.012, 0.135), 12, 4))     # the sole
    put("foot_" + side, "buckle", *egg(ank + [s * 0.045, 0.0, 0.03], (0.006, 0.014, 0.018), 6, 4))


# ---- body: shirt, belt, the long coat with its high collar
def body():
    secs = [(0.9, 0.15, 0.1, 0.0), (0.98, 0.145, 0.095, 0.0), (1.08, 0.13, 0.088, 0.005), (1.2, 0.14, 0.095, 0.01),
            (1.3, 0.16, 0.1, 0.012), (1.38, 0.175, 0.1, 0.008), (1.43, 0.19, 0.092, 0.0), (1.465, 0.16, 0.078, -0.006),
            (1.49, 0.1, 0.062, -0.006), (1.51, 0.055, 0.05, 0.0)]
    put("chest", "shirt", *loft(secs, seg=28, caps=(True, False)))
    put("hips", "trousers", *loft([(0.86, 0.13, 0.09, -0.005), (0.92, 0.152, 0.102, 0.0), (0.98, 0.148, 0.098, 0.0)], seg=24))
    ring = [(0.152 * math.cos(a), 0.965, 0.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)]
    put("hips", "coat_edge", *tube(ring, [0.012] * len(ring), seg=6, caps=(False, False)))
    put("hips", "buckle", *egg((0, 0.965, 0.106), (0.022, 0.016, 0.006), 8, 4))
    # the coat: open down the front, to the knee, flaring a little below the waist
    coat = [(0.5, 0.22, 0.17, -0.02), (0.7, 0.2, 0.15, -0.015), (0.9, 0.175, 0.125, -0.005), (1.0, 0.165, 0.118, 0.0), (1.1, 0.155, 0.112, 0.005),
            (1.22, 0.163, 0.118, 0.01), (1.32, 0.182, 0.122, 0.012), (1.4, 0.198, 0.12, 0.008), (1.44, 0.212, 0.112, 0.0), (1.47, 0.18, 0.096, -0.006),
            (1.5, 0.12, 0.08, -0.006)]
    seg = 30
    V, F = [], []
    # the opening narrows towards the chest, so the shirt shows down the middle
    for y, rx, rz, cz in coat:
        gap = 0.32 if y < 1.0 else 0.32 - (y - 1.0) * 0.5
        a0, a1 = math.pi / 2 + gap, math.pi / 2 + 2 * math.pi - gap
        for k in range(seg + 1):
            a = a0 + (a1 - a0) * k / seg
            V.append((rx * math.cos(a), y, cz + rz * math.sin(a)))
    for i in range(len(coat) - 1):
        for k in range(seg):
            a, b = i * (seg + 1) + k, i * (seg + 1) + k + 1
            F += [(a, a + seg + 1, b), (b, a + seg + 1, b + seg + 1)]
    put("chest", "coat", np.array(V), np.array(F))
    # the coat's edges and hem
    for y0 in (0.5,):
        hem = [(0.222 * math.cos(a), y0, -0.02 + 0.172 * math.sin(a)) for a in np.linspace(math.pi / 2 + 0.32, math.pi / 2 + 2 * math.pi - 0.32, 31)]
        put("chest", "coat_edge", *tube(hem, [0.008] * len(hem), seg=5, caps=(False, False)))
    # the high, stiff collar standing up behind the neck
    col = []
    for k in range(17):
        a = math.pi / 2 + 0.9 + (2 * math.pi - 1.8) * k / 16
        col.append((a, k))
    V, F = [], []
    for a, k in col:
        V.append((0.075 * math.cos(a), 1.48, -0.008 + 0.068 * math.sin(a)))
        V.append((0.098 * math.cos(a), 1.64, -0.02 + 0.09 * math.sin(a)))
    for k in range(len(col) - 1):
        a, b = 2 * k, 2 * k + 2
        F += [(a, b, a + 1), (b, b + 1, a + 1), (a, a + 1, b), (b, a + 1, b + 1)]
    put("chest", "coat_edge", np.array(V), np.array(F))


# ---- arms in the coat's sleeves, crimson cuffs, long hands with claws hidden until Hungering
def arm(side):
    s = 1 if side == "L" else -1
    S, E, W = PIVOT["arm_" + side], PIVOT["fore_" + side], PIVOT["hand_" + side]
    put("arm_" + side, "coat", *egg(S + [-s * 0.012, -0.005, 0], (0.05, 0.055, 0.05), 12, 8))
    put("arm_" + side, "coat", *tube([S + (S - E) * 0.08, (S + E) / 2, E], [0.052, 0.048, 0.042], seg=12))
    put("fore_" + side, "coat", *egg(E, (0.042, 0.044, 0.042), 10, 8))
    put("fore_" + side, "coat", *tube([E, W + (E - W) * 0.12], [0.042, 0.04], seg=12))
    put("fore_" + side, "shirt", *tube([W + (E - W) * 0.14, W + (E - W) * 0.02], [0.034, 0.032], seg=10))
    d = unit(W - E)
    M = rot_to(np.array([0, -1, 0]), d)

    def P(p):
        return W + M @ np.array([s * p[0], p[1], p[2]])
    V, F = egg(np.zeros(3), (0.016, 0.048, 0.04), 10, 8)
    put("hand_" + side, "skin", np.array([P(v + [0, -0.045, 0]) for v in V]), F)
    for z, ln in ((0.028, 0.046), (0.01, 0.05), (-0.008, 0.047), (-0.025, 0.038)):
        pts = [np.array([0.0, -0.085, z])]
        for th in (0.25, 0.5, 0.75):
            pts.append(pts[-1] + ln * 0.62 * np.array([-math.sin(th), -math.cos(th), 0]))
        put("hand_" + side, "skin", *tube([P(p) for p in pts], [0.0082, 0.0077, 0.007, 0.0062], seg=6))
        tipd = unit(pts[-1] - pts[-2])
        put("hand_" + side, "claw", *cone(P(pts[-1] - tipd * 0.004), P(pts[-1] + tipd * 0.03 + np.array([-0.01, 0, 0])), 0.006, 4))
    t0 = np.array([-0.008, -0.03, 0.034])
    t1 = t0 + 0.034 * np.array([-0.2, -0.95, 0.4])
    t2 = t1 + 0.028 * np.array([-0.5, -0.85, 0.1])
    put("hand_" + side, "skin", *tube([P(t0), P(t1), P(t2)], [0.011, 0.009, 0.0075], seg=6))
    put("hand_" + side, "claw", *cone(P(t2), P(t2 + np.array([-0.012, -0.025, 0.004])), 0.006, 4))


# ---- the head, its two faces, eyes, fangs, the sinking shadows, hair
def head():
    c = np.array([0, 1.67, 0.004])
    g = lambda v, m, w: math.exp(-((v - m) / w) ** 2)

    def human(dn, p):
        x, y, z = dn
        q = p.copy()
        if y < 0:
            q[0] *= 1 - 0.22 * (-y) ** 1.8
            q[2] += 0.008 * max(0, z) * (-y) ** 2
        if y > 0 and z < 0:
            q *= 1 + 0.04 * y * (-z)
        if z > 0:
            q[2] += 0.008 * g(y, 0.26, 0.07) * (1 - 0.3 * abs(x)) * z          # brow
            q[2] -= 0.008 * g(abs(x), 0.36, 0.12) * g(y, 0.13, 0.07) * z       # eye sockets
            q[2] += 0.019 * g(x, 0, 0.07) * g(y, -0.06, 0.13) * z              # nose
            q[2] += 0.004 * g(x, 0, 0.08) * g(y, -0.2, 0.04) * z
            q[0] += 0.008 * np.sign(x) * g(abs(x), 0.62, 0.1) * g(y, 0.02, 0.08)  # cheekbones
            q[2] -= 0.003 * g(abs(x), 0.0, 0.3) * g(y, -0.43, 0.03) * z        # mouth
            q[2] += 0.006 * g(x, 0, 0.2) * g(y, -0.8, 0.12) * z                # chin
        return q

    def beast(dn, p):
        """Ravening: the skin drawn tight over the bones, the cheeks fallen in, the brow jutting."""
        x, y, z = dn
        q = human(dn, p) * 0.985
        if z > 0:
            q[2] += 0.008 * g(y, 0.27, 0.05) * z                              # a jutting brow
            q[2] -= 0.01 * g(abs(x), 0.36, 0.1) * g(y, 0.12, 0.06) * z        # sockets sunk deep
            q[0] += 0.009 * np.sign(x) * g(abs(x), 0.62, 0.08) * g(y, 0.02, 0.06)
            q[2] -= 0.016 * g(abs(x), 0.58, 0.12) * g(y, -0.24, 0.1) * z       # fallen cheeks
            q[0] -= 0.008 * np.sign(x) * g(y, -0.3, 0.12) * g(abs(x), 0.8, 0.2)
        return q
    r = np.array([0.077, 0.1, 0.092])
    put("face_human", "skin", *egg(c, r, 28, 22, human))
    put("face_human", "lips", *egg((0, 1.627, 0.088), (0.019, 0.0035, 0.005), 10, 6))
    put("face_beast", "skin", *egg(c, r, 28, 22, beast))
    put("face_beast", "lips", *egg((0, 1.627, 0.084), (0.022, 0.003, 0.004), 10, 6))
    put("head", "skin", *tube([(0, 1.47, -0.01), (0, 1.53, 0.0), (0, 1.6, 0.003)], [0.047, 0.043, 0.04], seg=12))
    for s, side in ((1, "L"), (-1, "R")):
        e = PIVOT["eye_" + side]
        put("eye_" + side, "eye_white", *egg(e, (0.0125, 0.0062, 0.005), 10, 6))
        put("eye_" + side, "iris", *egg(e + [0, 0, 0.0042], (0.006, 0.0055, 0.002), 8, 5))
        put("head", "socket", *egg(e + [0, 0.002, -0.004], (0.02, 0.013, 0.006), 10, 6))
        put("head", "hair", *tube([e + [-s * 0.012, 0.015, 0.006], e + [s * 0.004, 0.017, 0.005], e + [s * 0.018, 0.016, -0.002]], [0.0035, 0.0035, 0.0025], seg=5))
        put("head", "skin", *egg((s * 0.078, 1.67, -0.005), (0.012, 0.024, 0.016), 8, 6))       # ears
        put("head", "fang", *cone((s * 0.009, 1.632, 0.084), (s * 0.009, 1.612, 0.085), 0.0035, 4))
    # black hair swept back from the brow, falling to the collar
    hc = c + np.array([0, 0.012, -0.01])
    V, F = egg(hc, np.array([0.083, 0.098, 0.1]), 22, 14)
    keep = np.array([(v - hc)[1] > -0.02 - 0.06 * max(0.0, -(v - hc)[2] / 0.1) and (v - hc)[2] < 0.07 for v in V])
    tri = [f for f in F if keep[f].all()]
    put("head", "hair", V, np.array(tri))
    for _ in range(26):
        a = RNG.uniform(math.pi * 0.15, math.pi * 0.85)
        root = c + np.array([0.08 * math.cos(a), 0.02, -0.08 * math.sin(a)])
        put("head", "hair", *cone(root, root + np.array([0.02 * math.cos(a), -0.11, -0.03]), 0.02, 4))


# ---- the great bat
def bat():
    put("bat", "bat_fur", *egg((0, 0, -0.02), (0.055, 0.06, 0.12), 12, 8))
    put("bat", "bat_fur", *egg((0, 0.025, 0.11), (0.042, 0.04, 0.045), 12, 8))
    put("bat", "bat_fur", *cone((0, 0.02, 0.145), (0, 0.012, 0.18), 0.02, 6))          # snout
    for s in (1, -1):
        put("bat", "bat_fur", *cone((s * 0.022, 0.055, 0.11), (s * 0.04, 0.12, 0.095), 0.016, 5))   # ears
        put("bat", "bat_eye", *egg((s * 0.022, 0.035, 0.145), (0.006, 0.006, 0.004), 6, 4))
        put("bat", "fang", *cone((s * 0.006, 0.004, 0.165), (s * 0.006, -0.008, 0.166), 0.003, 3))
        put("bat", "bat_fur", *tube([(s * 0.03, -0.03, -0.1), (s * 0.06, -0.04, -0.17)], [0.012, 0.006], seg=5))   # legs
    for side, s in (("L", 1), ("R", -1)):
        sh = PIVOT["wing_" + side]
        wr = PIVOT["wingtip_" + side]
        tips = [wr + np.array([s * 0.33, 0.0, 0.04]), wr + np.array([s * 0.3, 0.0, -0.13]), wr + np.array([s * 0.18, 0.0, -0.24])]
        leg = np.array([s * 0.06, -0.04, -0.17])
        put("wing_" + side, "wing_bone", *tube([sh, (sh + wr) / 2 + [0, 0.02, 0.02], wr], [0.012, 0.01, 0.008], seg=5))
        put("wing_" + side, "membrane", np.array([sh, wr, wr + np.array([s * 0.0, 0, -0.12]), leg]), np.array([(0, 1, 2), (0, 2, 3)]))
        for t in tips:
            put("wingtip_" + side, "wing_bone", *tube([wr, t], [0.007, 0.003], seg=4))
        put("wingtip_" + side, "wing_bone", *cone(wr, wr + np.array([s * 0.01, 0.0, 0.04]), 0.008, 4))   # the thumb's hook
        poly = [wr, tips[0], wr + (tips[0] + tips[1] - 2 * wr) * 0.42, tips[1], wr + (tips[1] + tips[2] - 2 * wr) * 0.4, tips[2], wr + np.array([0, 0, -0.12])]
        F = [(0, k, k + 1) for k in range(1, len(poly) - 1)]
        put("wingtip_" + side, "membrane", np.array(poly), np.array(F))


def write_glb(path):
    mats = list(MATERIALS)
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_vampire.py"},
          "scene": 0, "scenes": [{"nodes": [i for i, (n, p, _) in enumerate(JOINTS) if p is None]}],
          "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": []}
    for m in mats:
        col, rough = MATERIALS[m]
        mat = {"name": m, "pbrMetallicRoughness": {"baseColorFactor": hex_rgb(col) + [1.0], "metallicFactor": 0.0, "roughnessFactor": rough}}
        if m == "membrane":
            mat["doubleSided"] = True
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
            gl["accessors"].append({"bufferView": view(a.tobytes(), 34963), "componentType": 5125, "count": int(a.size), "type": "SCALAR"})
        else:
            a = np.asarray(arr, np.float32)
            d = {"bufferView": view(a.tobytes(), 34962), "componentType": 5126, "count": int(len(a)), "type": "VEC3"}
            if kind == "pos":
                d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
            gl["accessors"].append(d)
        return len(gl["accessors"]) - 1
    index = {n: i for i, (n, _, _) in enumerate(JOINTS)}
    for name, par, _ in JOINTS:
        here = PIVOT[name]
        node = {"name": name, "translation": (here - (PIVOT[par] if par else 0)).tolist()}
        kids = [index[n] for n, p, _ in JOINTS if p == name]
        if kids:
            node["children"] = kids
        prims = []
        for (j, m), (Vs, Fs, _) in PARTS.items():
            if j != name:
                continue
            V, F = np.concatenate(Vs), np.concatenate(Fs)
            prims.append({"attributes": {"POSITION": acc(V - here, "pos"), "NORMAL": acc(normals(V, F), "nrm")},
                          "indices": acc(F, "idx"), "material": mats.index(m)})
        if prims:
            gl["meshes"].append({"name": name, "primitives": prims})
            node["mesh"] = len(gl["meshes"]) - 1
        gl["nodes"].append(node)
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


def main():
    leg("L")
    leg("R")
    body()
    arm("L")
    arm("R")
    head()
    bat()
    data = write_glb(os.path.join(REPO, "godot", "vampire", "vampire.glb"))
    with open(os.path.join(HERE, "vampire_model.json"), "w") as f:
        json.dump({"data": base64.b64encode(data).decode()}, f)
    tris = sum(len(np.concatenate(v[1])) for v in PARTS.values())
    print(f"Vampire and bat: {tris} triangles, {len(data) // 1024} KB")


if __name__ == "__main__":
    main()
