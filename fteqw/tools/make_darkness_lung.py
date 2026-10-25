#!/usr/bin/env python3
## The Veritas - The Darkness as a lung, a dragon of the East, generated from code.
##
## Another of the forms The Darkness can take (the user's decision, 25 October 2026): a long,
## wingless dragon of the old Eastern kind, all black but for his eyes (the user's call). Eight
## metres from the base of the skull to the tip of the tail, he swims through the air like a
## serpent through water. Black scales; a line of charcoal spines down his back; black plates
## under his belly; a long head with a raised, upturned nose, heavy brows and his own eyes (two
## level bars of warm gold, the only gold on him); branching black antlers; two long black
## whiskers trailing from his lip; a black mane down his neck, tufts at his elbows, and a flame
## of black hair at the end of his tail. Four short legs end in four black claws each, and in
## his right forefoot he carries the Stone Wand, his core, black in this form, as such dragons
## carry a pearl. The model is kept light (about half the triangles of the first version).
##
## The body is one skinned mesh on a chain of 33 spine bones (one every 0.25 m), so his motion
## can come from rules: in the preview every bone follows the path his head has flown. The head,
## jaw and each leg have bones of their own. Metres, Y up, the head facing +Z, the body lying
## along -Z. It writes:
##   godot/darkness/lung/darkness_lung.glb   the model, for the new engine
##   fteqw/tools/lung_model.json             the same model wrapped as text, for the preview page
## The preview page is fteqw/tools/lung_preview.html.
import base64
import json
import math
import os
import struct

import numpy as np

from make_darkness_pan import cone, egg, hex_rgb, normals, perp, rot_axis, tube, unit

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RNG = np.random.default_rng(1731)

SEG = 0.25                      # one spine bone every quarter metre
NSPINE = 33                     # 8 m of body
LENGTH = SEG * (NSPINE - 1)

MATERIALS = {                           # all black but his eyes (the user's call); the blacks differ a little so his shape reads
    "scale":       ("#141219", 0.55),   # black scales
    "scale_sheen": ("#25222E", 0.45),   # where they catch the light
    "belly":       ("#1B1920", 0.7),    # black belly plates
    "spine":       ("#2B2733", 0.4),    # the charcoal spines down his back
    "claw":        ("#0C0B0E", 0.25),   # glossy black claws
    "horn":        ("#1C1A20", 0.6),    # black horn of the antlers
    "horn_tip":    ("#0A090C", 0.4),
    "mane":        ("#0B0A0C", 1.0),    # black hair
    "mane_light":  ("#26232D", 0.9),    # hair catching the light
    "fang":        ("#2E2B33", 0.5),
    "mouth":       ("#120A0C", 1.0),
    "nostril":     ("#050505", 1.0),
    "eye":         ("#DBA83D", 0.3),    # his own warm gold eyes: the only gold on him
    "wand":        ("#1E1C22", 0.9),    # the Stone Wand, black in this form
    "wand_shadow": ("#0E0D10", 0.9),
    "wand_star":   ("#2A2730", 0.9),
}

# ---- the bones: name, parent, pivot
BONES = [("spine_%d" % i, "spine_%d" % (i - 1) if i else None, (0.0, 0.0, -SEG * i)) for i in range(NSPINE)]
BONES += [("head", "spine_0", (0.0, 0.0, 0.0)), ("jaw", "head", (0.0, -0.045, 0.12)),
          ("leg_FL", "spine_4", (0.15, -0.07, -1.0)), ("leg_FR", "spine_4", (-0.15, -0.07, -1.0)),
          ("leg_RL", "spine_15", (0.16, -0.07, -3.75)), ("leg_RR", "spine_15", (-0.16, -0.07, -3.75))]
BI = {n: i for i, (n, _, _) in enumerate(BONES)}
PIV = {n: np.array(p, float) for n, _, p in BONES}

PARTS = {}      # material -> [vertex arrays, face arrays, joint arrays, weight arrays, count]


def put(mat, V, F, bind):
    """bind is a bone name (the part moves with that bone alone) or 'body' (each vertex is shared
    between the two spine bones nearest it along the body)."""
    V = np.asarray(V, float)
    J = np.zeros((len(V), 4), np.uint16)
    W = np.zeros((len(V), 4), np.float32)
    if bind == "body":
        s = np.clip(-V[:, 2], 0, LENGTH - 1e-6) / SEG
        j0 = np.floor(s).astype(int)
        t = s - j0
        J[:, 0], J[:, 1] = j0, np.minimum(j0 + 1, NSPINE - 1)
        W[:, 0], W[:, 1] = 1 - t, t
    else:
        J[:, 0] = BI[bind]
        W[:, 0] = 1
    p = PARTS.setdefault(mat, [[], [], [], [], 0])
    p[0].append(V)
    p[1].append(np.asarray(F, int) + p[4])
    p[2].append(J)
    p[3].append(W)
    p[4] += len(V)


def radius(s):
    """The body's thickness along its length: a slim neck, a deep chest, a long taper to the tail."""
    pts = [(0.0, 0.125), (0.6, 0.14), (1.2, 0.18), (2.0, 0.23), (3.0, 0.245), (4.2, 0.23),
           (5.4, 0.18), (6.6, 0.11), (7.5, 0.05), (LENGTH, 0.02)]
    return float(np.interp(s, [a for a, _ in pts], [b for _, b in pts]))


# ---- the body
def body():
    n, seg = 110, 14
    V, F = [], []
    for i in range(n):
        s = -0.05 + (LENGTH + 0.05) * i / (n - 1)
        r = radius(s)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, y = math.cos(a), math.sin(a)
            yy = r * 0.92 * y if y > 0 else r * 0.8 * y      # a little flatter beneath
            V.append((r * x, yy, -s))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F += [(a, a + seg, b), (b, a + seg, b + seg)]
    V.append((0, 0, -LENGTH - 0.02))
    c = len(V) - 1
    o = (n - 1) * seg
    F += [(c, o + (k + 1) % seg, o + k) for k in range(seg)]
    put("scale", V, F, "body")
    # rows of slightly raised scales catching the light along the flanks
    for s in np.arange(0.35, LENGTH - 0.6, 0.12):
        r = radius(s)
        for side in (1, -1):
            for h in (0.15, 0.55):
                ang = h if side > 0 else math.pi - h
                p = np.array([r * math.cos(ang) * 1.01, r * 0.92 * math.sin(ang) * 1.01, -s - (0.05 if h > 0.3 else 0)])
                put("scale_sheen", *egg(p, (0.006 + 0.05 * r, 0.004 + 0.03 * r, 0.065), 5, 3), "body")
    # the gold spines down his back, tallest over the shoulders
    for s in np.arange(0.25, LENGTH - 0.35, 0.17):
        r = radius(s)
        h = 0.03 + 0.28 * r
        base = np.array([0, r * 0.9, -s])
        put("spine", *cone(base, base + np.array([0, h, -h * 0.55]), 0.012 + 0.07 * r, 4), "body")
    # dull gold plates under the belly
    for s in np.arange(0.35, LENGTH - 0.5, 0.13):
        r = radius(s)
        put("belly", *egg((0, -r * 0.78, -s), (r * 0.62, 0.018, 0.068), 8, 3), "body")
    # the black mane down the back of the neck
    for _ in range(110):
        s = RNG.uniform(-0.02, 1.9)
        r = radius(s)
        ang = RNG.uniform(0.15, math.pi - 0.15)
        root = np.array([r * math.cos(ang), r * 0.9 * math.sin(ang), -s])
        out = np.array([math.cos(ang) * 0.8, math.sin(ang), 0])
        L = RNG.uniform(0.12, 0.3) * (1 - s / 2.6)
        tip = root + unit(out * 0.6 + np.array([0, 0.25, -1.0])) * L
        mat = "mane_light" if RNG.uniform() < 0.18 else "mane"
        put(mat, *cone(root, tip, RNG.uniform(0.018, 0.03), 4), "body")
    # the flame of hair at the end of the tail
    end = np.array([0, 0, -LENGTH])
    for _ in range(34):
        s = RNG.uniform(LENGTH - 0.75, LENGTH)
        r = radius(s)
        ang = RNG.uniform(0, 2 * math.pi)
        root = np.array([r * math.cos(ang), r * math.sin(ang), -s])
        tip = root + unit(np.array([math.cos(ang) * 0.5, math.sin(ang) * 0.5 + 0.15, -1.0])) * RNG.uniform(0.2, 0.45)
        put("mane_light" if RNG.uniform() < 0.35 else "mane", *cone(root, tip, RNG.uniform(0.02, 0.035), 4), "body")


# ---- the head
def head():
    secs = [(-0.04, 0.125, 0.12, 0.0), (0.06, 0.16, 0.15, 0.01), (0.16, 0.175, 0.16, 0.015), (0.28, 0.16, 0.15, 0.02),
            (0.38, 0.125, 0.12, 0.01), (0.5, 0.105, 0.1, 0.0), (0.62, 0.095, 0.09, 0.0), (0.72, 0.105, 0.095, 0.012),
            (0.8, 0.09, 0.075, 0.01), (0.86, 0.055, 0.045, 0.004)]
    seg = 16
    V, F = [], []
    for z, w, h, dy in secs:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, y = math.cos(a), math.sin(a)
            yy = h * y if y > 0 else h * 0.55 * y      # a flat underside where the jaw sits
            # a raised ridge down the middle of the brow and nose
            yy += 0.012 * max(0.0, y) ** 6
            V.append((w * x, yy + dy, z))
    n = len(secs)
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F += [(a, b, a + seg), (b, b + seg, a + seg)]
    V.append((0, 0.005, 0.885))
    c = len(V) - 1
    o = (n - 1) * seg
    F += [(c, o + k, o + (k + 1) % seg) for k in range(seg)]
    put("scale", V, F, "head")
    for s in (1, -1):
        # heavy brows over the eyes, and the eyes themselves: level bars of warm gold
        put("scale_sheen", *egg((s * 0.1, 0.11, 0.33), (0.05, 0.03, 0.085), 10, 6, M=rot_axis([0, 1, 0], s * 0.25)), "head")
        put("eye", *egg((s * 0.118, 0.075, 0.335), (0.012, 0.011, 0.04), 10, 6, M=rot_axis([0, 1, 0], s * 0.35)), "head")
        # the raised, upturned nose, with dark nostrils
        put("scale", *egg((s * 0.04, 0.075, 0.775), (0.04, 0.035, 0.05), 10, 6), "head")
        put("nostril", *egg((s * 0.043, 0.088, 0.81), (0.016, 0.012, 0.012), 8, 4), "head")
        # cheek frills
        for k in range(4):
            root = np.array([s * 0.165, 0.02 - 0.035 * k, 0.14 - 0.02 * k])
            put("mane", *cone(root, root + np.array([s * 0.12, -0.04, -0.12]), 0.022, 4), "head")
        antler(s)
        whisker(s)
        # fangs at the corners of the mouth
        put("fang", *cone((s * 0.08, -0.03, 0.66), (s * 0.085, -0.085, 0.66), 0.011, 4), "head")
        put("fang", *cone((s * 0.09, -0.03, 0.48), (s * 0.095, -0.07, 0.48), 0.009, 4), "head")
    # the lower jaw, its lining, and a beard of black and gold flame beneath
    jsec = [(0.08, 0.13, 0.05), (0.3, 0.11, 0.045), (0.55, 0.085, 0.035), (0.72, 0.07, 0.03), (0.8, 0.05, 0.02)]
    V, F = [], []
    for z, w, h in jsec:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((w * math.cos(a), -0.06 + h * math.sin(a), z))
    for i in range(len(jsec) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F += [(a, b, a + seg), (b, b + seg, a + seg)]
    V.append((0, -0.06, 0.83))
    c = len(V) - 1
    o = (len(jsec) - 1) * seg
    F += [(c, o + k, o + (k + 1) % seg) for k in range(seg)]
    put("scale", V, F, "jaw")
    put("mouth", *egg((0, -0.035, 0.45), (0.085, 0.02, 0.33), 12, 6), "jaw")
    for _ in range(26):
        z = RNG.uniform(0.15, 0.62)
        x = RNG.uniform(-0.05, 0.05)
        root = np.array([x, -0.1, z])
        tip = root + unit(np.array([x * 2, -1, -0.6])) * RNG.uniform(0.1, 0.22) * (1.2 - z)
        put("mane_light" if RNG.uniform() < 0.3 else "mane", *cone(root, tip, 0.02, 4), "jaw")


def antler(s):
    base = np.array([s * 0.07, 0.13, 0.12])
    pts = [base, base + [s * 0.04, 0.1, -0.1], base + [s * 0.09, 0.19, -0.27], base + [s * 0.12, 0.25, -0.46], base + [s * 0.13, 0.28, -0.6]]
    put("horn", *tube(pts[:4], [0.032, 0.026, 0.02, 0.013], seg=8), "head")
    put("horn_tip", *tube(pts[3:], [0.013, 0.004], seg=8, caps=(False, True)), "head")
    for k, (at, d, L) in enumerate(((1, [s * 0.02, 1, 0.5], 0.13), (2, [s * 0.3, 1, 0.2], 0.12))):
        p = pts[at]
        q = p + unit(np.array(d)) * L
        put("horn", *tube([p, (p + q) / 2], [0.016, 0.011], seg=6), "head")
        put("horn_tip", *tube([(p + q) / 2, q], [0.011, 0.003], seg=6, caps=(False, True)), "head")


def whisker(s):
    pts = [np.array([s * 0.07, 0.01, 0.72])]
    for d in ([s * 0.14, -0.02, -0.05], [s * 0.33, -0.07, -0.22], [s * 0.48, -0.14, -0.52], [s * 0.57, -0.18, -0.88], [s * 0.6, -0.17, -1.2]):
        pts.append(pts[0] + np.array(d))
    put("mane", *tube(pts[:5], [0.014, 0.012, 0.009, 0.007, 0.005], seg=6), "head")
    put("mane_light", *tube(pts[4:], [0.005, 0.002], seg=6, caps=(False, True)), "head")


# ---- the legs: short and strong, each ending in four gold claws
def leg(name, front, holds_wand=False):
    S = PIV[name]
    s = 1 if S[0] > 0 else -1
    if front:
        E = S + np.array([s * 0.12, -0.19, 0.09])
        Wr = E + np.array([s * 0.02, -0.17, 0.13])
    else:
        E = S + np.array([s * 0.13, -0.17, -0.11])
        Wr = E + np.array([s * 0.02, -0.2, 0.07])
    put("scale", *egg(S + [s * 0.02, 0, 0], (0.075, 0.08, 0.09), 10, 8), name)
    put("scale", *tube([S, E], [0.065, 0.048], seg=10), name)
    put("scale", *egg(E, (0.05, 0.05, 0.05), 8, 6), name)
    put("scale", *tube([E, Wr], [0.046, 0.036], seg=10), name)
    put("scale_sheen", *egg(Wr + [0, -0.01, 0.03], (0.05, 0.03, 0.06), 8, 6), name)
    # a tuft of hair at the elbow, streaming back
    for k in range(7):
        root = E + np.array([s * 0.03, 0.01 * k - 0.02, -0.03])
        put("mane_light" if k == 3 else "mane", *cone(root, root + np.array([s * 0.06, 0.03 * (k - 3), -0.22]), 0.018, 4), name)
    # four toes, three forward and one behind, each with a gold claw
    curl = 1.0 if holds_wand else 0.3
    for k, ang in enumerate((-0.45, 0.0, 0.45, math.pi)):
        d = np.array([math.sin(ang) * s, -0.25, math.cos(ang)])
        a = Wr + np.array([0, -0.02, 0.03])
        b = a + unit(d) * 0.07
        c = b + unit(d + np.array([0, -curl, 0])) * 0.045
        put("scale", *tube([a, b], [0.017, 0.014], seg=6), name)
        put("claw", *cone(b, c, 0.012, 5), name)
    if holds_wand:
        wand(Wr + np.array([0, -0.06, 0.04]), name)


def wand(c, bone):
    """The Stone Wand, his core, held across the foot like a pearl, star forward."""
    d = unit(np.array([0.0, 0.25, 1.0]))
    L = 0.5
    a, b = c - d * L * 0.45, c + d * L * 0.55
    P = lambda t: a + (b - a) * t
    put("wand", *tube([P(0.0), P(0.05), P(0.12), P(0.7), P(0.82)], [0.006, 0.017, 0.0135, 0.01, 0.0105], seg=8), bone)
    put("wand_shadow", *tube([P(0.15), P(0.17)], [0.016, 0.016], seg=8), bone)
    put("wand_shadow", *tube([P(0.82), P(0.86)], [0.018, 0.018], seg=8), bone)
    put("wand", *tube([P(0.86), P(0.9)], [0.008, 0.007], seg=4), bone)
    cc = P(0.955)
    u = d
    w = np.array([1.0, 0, 0])
    face = unit(np.cross(u, w))
    V, F = [cc + face * 0.009, cc - face * 0.009], []
    for k in range(10):
        ang = math.pi * k / 5
        r = 0.045 if k % 2 == 0 else 0.018
        V.append(cc + r * (math.cos(ang) * u + math.sin(ang) * w))
    for k in range(10):
        i, j = 2 + k, 2 + (k + 1) % 10
        F += [(0, i, j), (1, j, i)]
    put("wand_star", np.array(V), np.array(F), bone)


# ---- writing the glTF, with the body skinned to its bones
def write_glb(path):
    mats = list(MATERIALS)
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_darkness_lung.py"},
          "scene": 0, "scenes": [{"nodes": [0, 1]}], "nodes": [], "meshes": [], "materials": [],
          "accessors": [], "bufferViews": [], "buffers": [], "skins": []}
    for m in mats:
        col, rough = MATERIALS[m]
        mat = {"name": m, "pbrMetallicRoughness": {"baseColorFactor": hex_rgb(col) + [1.0], "metallicFactor": 0.0, "roughnessFactor": rough}}
        if m == "eye":
            mat["emissiveFactor"] = [c * 0.6 for c in hex_rgb(col)]
        gl["materials"].append(mat)
    blob = bytearray()

    def view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        gl["bufferViews"].append(v)
        return len(gl["bufferViews"]) - 1

    def acc(arr, ctype, typ, target=34962, minmax=False):
        a = np.ascontiguousarray(arr)
        v = view(a.tobytes(), target)
        count = len(a) if a.ndim > 1 else a.size
        d = {"bufferView": v, "componentType": ctype, "count": int(count), "type": typ}
        if minmax:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        gl["accessors"].append(d)
        return len(gl["accessors"]) - 1

    # node 0: the skinned body; node 1: the root of the bones (nodes 2 onward follow BONES)
    prims = []
    for m, (Vs, Fs, Js, Ws, _) in PARTS.items():
        V = np.concatenate(Vs)
        F = np.concatenate(Fs)
        J = np.concatenate(Js)
        W = np.concatenate(Ws)
        prims.append({"attributes": {"POSITION": acc(V.astype(np.float32), 5126, "VEC3", minmax=True),
                                     "NORMAL": acc(normals(V, F).astype(np.float32), 5126, "VEC3"),
                                     "JOINTS_0": acc(J.astype(np.uint16), 5123, "VEC4"),
                                     "WEIGHTS_0": acc(W.astype(np.float32), 5126, "VEC4")},
                      "indices": acc(F.astype(np.uint32).ravel(), 5125, "SCALAR", 34963), "material": mats.index(m)})
    gl["meshes"].append({"name": "lung", "primitives": prims})
    gl["nodes"].append({"name": "lung_body", "mesh": 0, "skin": 0})
    gl["nodes"].append({"name": "lung", "children": [2]})
    for name, par, _ in BONES:
        node = {"name": name, "translation": (PIV[name] - (PIV[par] if par else 0)).tolist()}
        kids = [2 + BI[n] for n, p, _ in BONES if p == name]
        if kids:
            node["children"] = kids
        gl["nodes"].append(node)
    ibm = np.zeros((len(BONES), 16), np.float32)
    for i, (name, _, _) in enumerate(BONES):
        m = np.eye(4, dtype=np.float32)
        m[:3, 3] = -PIV[name]
        ibm[i] = m.T.ravel()            # glTF keeps matrices column by column
    gl["skins"].append({"joints": [2 + i for i in range(len(BONES))], "skeleton": 2,
                        "inverseBindMatrices": acc(ibm, 5126, "MAT4", target=None)})
    gl["nodes"][1]["extras"] = {"segment": SEG, "spine": NSPINE,
                                "eyes": [[0.118, 0.075, 0.335], [-0.118, 0.075, 0.335]]}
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
    body()
    head()
    leg("leg_FL", True)
    leg("leg_FR", True, holds_wand=True)
    leg("leg_RL", False)
    leg("leg_RR", False)
    data = write_glb(os.path.join(REPO, "godot", "darkness", "lung", "darkness_lung.glb"))
    with open(os.path.join(HERE, "lung_model.json"), "w") as f:
        json.dump({"data": base64.b64encode(data).decode()}, f)
    tris = sum(len(np.concatenate(p[1])) for p in PARTS.values())
    print(f"Lung: {tris} triangles, {len(data) // 1024} KB")


if __name__ == "__main__":
    main()
