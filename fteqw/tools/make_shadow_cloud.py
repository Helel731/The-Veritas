## The Veritas - builds The Darkness as a compact living cloud of shadow (the user's prompt of 25 October 2026,
## "Create a 3D Pixel-Art Model of The Darkness", with the Stone Wand kept inside at the user's word), in the
## realm's look: low-poly faceted shapes coloured by small textures painted texel by texel, read without smoothing.
##
## Run: python3 make_shadow_cloud.py
##
## What he is: a small floating cloud 1.0 m wide and 1.2 m tall, wider in the middle and tapering below, made of
## several irregular faceted masses of shadow merged into one: a dense core round the Stone Wand, a middle
## layer, and outer lumps that give the uneven, slightly lopsided outline. Almost wholly black, with charcoal
## and graphite showing the contours and a very little dark violet deep inside. The masses are painted with
## fine square gaps (a single texel, about 1.5 cm, on a 512 x 512 texture) that grow more frequent outward, so the outer shadow is thin
## and the layers show through one another; the page also thins every surface towards its edges, so the
## middle reads dense and the outline dissolves. Six short wisps curl from the outline; 140 fine blocky
## fragments (0.6 to 1.7 cm) stream off it. Two narrow, angular crimson eyes float in the front, their outer tips sunk into the
## shadow. At his heart, upright, turns the Stone Wand (made by make_darkness_shadow.py), glimpsed through the
## gaps, its star able to beat gold.
##
## Every lump, wisp and fragment is its own part (with its own pivot) so it can move on its own; the eyes and
## the wand are their own parts too. Materials: cloud_body (with gaps), cloud_eyes (glowing), wand_stone and
## wand_star.
##
## It writes:
##   godot/darkness/cloud/darkness_cloud.glb      the model
##   fteqw/tools/darkness_cloud_model.json        the same file wrapped as text, for the preview page
##   fteqw/reference/darkness_cloud/              the painted texture (and a x4 copy)
##
## Units are metres; Y is up; he faces +Z. The model's origin is on the ground beneath him; the cloud's middle
## floats 1.1 m up.

import os, math, json, base64, io, struct, random
import numpy as np
from PIL import Image
import make_darkness_shadow as wandkit

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_GLB = os.path.join(REPO, "godot", "darkness", "cloud", "darkness_cloud.glb")
OUT_JSON = os.path.join(HERE, "darkness_cloud_model.json")
OUT_TEX = os.path.join(REPO, "fteqw", "reference", "darkness_cloud")

def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

SHADOW = [rgb(c) for c in ("#010102", "#050507", "#09090C", "#0F0E13", "#16141B", "#1F1B26")]   # black to graphite
VIOLET = [rgb(c) for c in ("#1C1228", "#2A1A3B")]                                             # the faint dark violet
EYE = [rgb(c) for c in ("#5C0710", "#9B0E1A", "#C8102E", "#E3242F", "#F24A52")]                # deep crimson to bright red

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
LIGHT = np.array([-0.45, 0.6, 0.66]); LIGHT /= np.linalg.norm(LIGHT)
CENTRE = np.array([0.0, 1.10, 0.0])           # the cloud's middle, above the ground

def tone(ramp, l, x, y, spread=0.8):
    f = max(0.0, min(1.0, l)) * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.45 * spread
    return ramp[int(max(0, min(len(ramp) - 1, round(f))))]

# ---------------------------------------------------------------------------------------------
# The texture (RGBA): one patch per layer of shadow, each with its share of gaps
# ---------------------------------------------------------------------------------------------

W = H = 512
TEX = Image.new("RGBA", (W, H), SHADOW[1] + (255,))
PX = TEX.load()
R = {"core": (0, 0, 128, 128), "middle": (128, 0, 128, 128), "outer": (256, 0, 128, 128), "wisp": (384, 0, 64, 128),
     "frag": (448, 0, 32, 32), "frag_v": (480, 0, 32, 32), "eye": (448, 32, 64, 32)}
GAPS = {"core": 0.45, "middle": 0.18, "outer": 0.2, "wisp": 0.18}      # the share of each patch left open

def uv(region, u, v):
    x, y, w, h = R[region]
    u = min(max(u, 0.0), 1.0); v = min(max(v, 0.0), 1.0)
    return ((x + 0.25 + u * (w - 0.5)) / W, (y + 0.25 + v * (h - 0.5)) / H)

def paint_shadow(region, seed, lift):
    """Shadow lit from the upper left by the patch's place round the lump (u round, v from top to bottom),
    a few violet texels deep in it, and fine gaps a single texel across (about 1.5 cm)."""
    x0, y0, w, h = R[region]
    rnd = random.Random(seed)
    gaps = set()
    for bx in range(0, w):
        for by in range(0, h):
            if rnd.random() < GAPS[region]: gaps.add((bx, by))
    for y in range(h):
        for x in range(w):
            th = (x + 0.5) / w * 2 * math.pi - math.pi
            ph = (y + 0.5) / h * math.pi
            n = np.array([math.sin(ph) * math.sin(th), math.cos(ph), math.sin(ph) * math.cos(th)])
            l = lift + 0.75 * max(0.0, float(n @ LIGHT)) ** 1.3 - 0.15 * (y / h)
            # layered bands, as if several masses had merged
            l += 0.08 * math.sin(th * 3 + ph * 5 + seed) * math.sin(ph * 4 - seed)
            c = tone(SHADOW, l, x, y)
            hsh = (x * 73856093 ^ y * 19349663 ^ seed * 83492791) & 1023
            if hsh < 4 and l > 0.25: c = VIOLET[1 if hsh < 3 else 0]
            a = 0 if (x, y) in gaps else 255
            PX[x0 + x, y0 + y] = c + (a,)

def paint_all():
    paint_shadow("core", 1, 0.05)
    paint_shadow("middle", 2, 0.12)
    paint_shadow("outer", 3, 0.18)
    x0, y0, w, h = R["wisp"]
    rnd = random.Random(4)
    for y in range(h):
        for x in range(w):
            l = 0.15 + 0.45 * math.sin((x + 0.5) / w * math.pi) - 0.2 * (y / h)
            keep = 1.0 - 0.55 * (y / h)                         # thinner towards the tip
            a = 255 if BAYER[y % 4, x % 4] < keep and rnd.random() > 0.08 else 0
            PX[x0 + x, y0 + y] = tone(SHADOW, l, x, y) + (a,)
    for name, ramp in (("frag", SHADOW[2:5]), ("frag_v", VIOLET)):
        x0, y0, w, h = R[name]
        for y in range(h):
            for x in range(w):
                PX[x0 + x, y0 + y] = ramp[(x // 4 + y // 4) % len(ramp)] + (255,)
    # the eyes: deep crimson in the middle, brighter red towards the edge (the glow round them)
    x0, y0, w, h = R["eye"]
    for y in range(h):
        for x in range(w):
            dx, dy = abs((x + 0.5) / w - 0.5) * 2, abs((y + 0.5) / h - 0.5) * 2
            d = max(dx, dy * 0.9)
            c = EYE[1] if d < 0.45 else EYE[2] if d < 0.7 else EYE[3] if d < 0.88 else EYE[4]
            PX[x0 + x, y0 + y] = c + (255,)

# ---------------------------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------------------------

PARTS = {}      # node -> {material: [(p, uv) x3]}
NODES = []      # (name, parent, pivot in the cloud's frame, extras)

def tri(node, mat, a, b, c, ta, tb, tc):
    PARTS.setdefault(node, {}).setdefault(mat, []).append(((np.array(a, float), ta), (np.array(b, float), tb), (np.array(c, float), tc)))

def icosphere(sub):
    t = (1 + 5 ** 0.5) / 2
    V = [np.array(v, float) / np.linalg.norm(v) for v in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        cache, F2 = {}, []
        def mid(i, j):
            k = (min(i, j), max(i, j))
            if k not in cache:
                m = V[i] + V[j]; V.append(m / np.linalg.norm(m)); cache[k] = len(V) - 1
            return cache[k]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    return V, F

def lump(node, region, size, seed, sub=2, amp=0.16, taper=0.3):
    """An irregular faceted mass: a ball pushed in and out by a few slow waves, flattened a little,
    narrowing below. Its patch is laid on by angle round it (u) and height (v)."""
    V, F = icosphere(sub)
    r = random.Random(seed)
    waves = [(np.array([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)]) * r.uniform(2.0, 4.5), r.uniform(0, 6.3)) for _ in range(4)]
    P = []
    for v in V:
        k = 1 + amp * sum(math.sin(float(v @ d) + ph) for d, ph in waves) / 2.2
        p = v * k
        if p[1] < 0: p = p * np.array([1 - taper * (-p[1]), 1, 1 - taper * (-p[1])])
        P.append(p * np.array(size))
    for a, b, c in F:
        pa, pb, pc = P[a], P[b], P[c]
        if np.dot(np.cross(pb - pa, pc - pa), (pa + pb + pc) / 3) < 0: pb, pc, b, c = pc, pb, c, b
        ts = []
        for i in (a, b, c):
            v = V[i]
            ts.append([math.atan2(v[0], v[2]) / (2 * math.pi) + 0.5, math.acos(max(-1, min(1, v[1]))) / math.pi])
        us = [t[0] for t in ts]
        if max(us) - min(us) > 0.5:                     # the seam at the back: keep a face's corners together
            for t in ts:
                if t[0] < 0.5: t[0] += 1.0
        ts = [uv(region, (t[0] if t[0] <= 1 else t[0] - 1) if max(us) - min(us) <= 0.5 else min(t[0], 0.999), t[1]) for t in ts]
        tri(node, "body", pa, pb, pc, *ts)

def build():
    rnd = random.Random(731)
    NODES.append(("cloud", None, CENTRE, {}))
    # the dense core round the wand
    NODES.append(("core", "cloud", np.array([0.0, 0.0, 0.0]), {"layer": "core"}))
    lump("core", "core", (0.27, 0.32, 0.25), 11, sub=3, amp=0.12)
    # the middle layer: four masses round the core
    for i, (off, size) in enumerate((((-0.10, 0.08, 0.02), (0.30, 0.30, 0.28)), ((0.11, 0.05, -0.03), (0.30, 0.33, 0.28)),
                                      ((0.02, -0.14, 0.03), (0.30, 0.26, 0.28)), ((0.0, 0.20, -0.04), (0.26, 0.24, 0.25)))):
        name = "middle_%d" % i
        NODES.append((name, "cloud", np.array(off), {"layer": "middle", "phase": round(rnd.random(), 3)}))
        lump(name, "middle", size, 20 + i, sub=3, amp=0.15)
    # the outer lumps: the outline, a little lopsided, wider through the middle, tapering below
    outer = [((-0.30, 0.10, 0.02), (0.22, 0.24, 0.22)), ((0.31, 0.04, 0.0), (0.21, 0.25, 0.21)), ((-0.08, 0.36, 0.0), (0.24, 0.20, 0.22)),
             ((0.16, 0.30, -0.06), (0.21, 0.19, 0.20)), ((0.10, -0.30, 0.04), (0.20, 0.20, 0.20)), ((-0.14, -0.26, -0.02), (0.19, 0.19, 0.19)),
             ((0.0, -0.44, 0.0), (0.12, 0.12, 0.12)), ((0.04, 0.06, -0.26), (0.24, 0.26, 0.18))]
    for i, (off, size) in enumerate(outer):
        name = "outer_%d" % i
        NODES.append((name, "cloud", np.array(off), {"layer": "outer", "phase": round(rnd.random(), 3)}))
        lump(name, "outer", size, 40 + i, sub=2 if size[0] < 0.15 else 3, amp=0.26)
    # the wisps: short curls of shadow leaving the outline, each its own part, pivoting at its root
    wisps = [((-0.46, 0.10, 0.0), (-1, 0.15, 0.1), 1), ((0.46, 0.02, 0.05), (1, -0.1, -0.2), -1), ((0.44, 0.24, -0.10), (1, 0.15, -0.4), 1),
             ((0.20, -0.42, 0.0), (0.5, -0.6, 0.2), 1), ((-0.26, -0.38, 0.08), (-0.6, -0.5, 0.3), -1), ((0.0, 0.10, -0.42), (0.1, 0.2, -1), 1)]
    for i, (base, out, turn) in enumerate(wisps):
        name = "wisp_%d" % i
        base = np.array(base); out = np.array(out, float); out /= np.linalg.norm(out)
        NODES.append((name, "cloud", base, {"phase": round(rnd.random(), 3), "turn": turn}))
        side = np.cross(out, [0, 0, 1.0]);
        if np.linalg.norm(side) < 1e-3: side = np.array([1.0, 0, 0])
        side /= np.linalg.norm(side)
        L = rnd.uniform(0.18, 0.25)
        pts = []
        for k in range(7):
            t = k / 6
            a = turn * t * t * 2.0                        # curling more towards the tip
            d = out * math.cos(a) + side * math.sin(a)
            pts.append((pts[-1] if pts else np.zeros(3) - out * 0.05) + d * (L / 6 if k else 0))
        rings = []
        for k, p in enumerate(pts):
            t = k / 6
            d = pts[min(k + 1, 6)] - pts[max(k - 1, 0)]; d /= np.linalg.norm(d)
            u = np.cross(d, [0, 0, 1.0]);
            if np.linalg.norm(u) < 1e-3: u = np.array([1.0, 0, 0])
            u /= np.linalg.norm(u); w = np.cross(d, u)
            r = 0.07 * (1 - t) ** 0.8 + 0.012
            rings.append([p + (u * math.cos(2 * math.pi * j / 5) + w * math.sin(2 * math.pi * j / 5) * 0.8) * r for j in range(5)])
        for k in range(6):
            for j in range(5):
                a, b, c, d = rings[k][j], rings[k][(j + 1) % 5], rings[k + 1][(j + 1) % 5], rings[k + 1][j]
                ta, tb, tc, td = uv("wisp", j / 5, k / 6), uv("wisp", (j + 1) / 5, k / 6), uv("wisp", (j + 1) / 5, (k + 1) / 6), uv("wisp", j / 5, (k + 1) / 6)
                mid = (pts[k] + pts[k + 1]) / 2
                if np.dot(np.cross(b - a, d - a), (a + c) / 2 - mid) < 0: a, b, c, d, ta, tb, tc, td = a, d, c, b, ta, td, tc, tb
                tri(name, "body", a, b, c, ta, tb, tc); tri(name, "body", a, c, d, ta, tc, td)
    # the fragments: small blocky pieces of shadow drifting off the outline, each its own part
    for i in range(140):
        name = "frag_%03d" % i
        d = np.array([rnd.uniform(-1, 1), rnd.uniform(-0.8, 1), rnd.uniform(-1, 1)]); d /= np.linalg.norm(d)
        p = d * np.array([0.52, 0.62, 0.45]) * rnd.uniform(0.95, 1.12)
        s = rnd.uniform(0.006, 0.017)
        NODES.append((name, "cloud", p, {"phase": round(rnd.random(), 3), "dir": d.round(3).tolist(), "size": round(s, 3),
                                         "shared": "frag_v" if rnd.random() < 0.12 else "frag"}))
    def front_z(x, y):
        """How far forward the shadow reaches at (x, y) in front: the eyes sit just inside it."""
        best = 0.0
        for node, mats in PARTS.items():
            if not (node.startswith("middle") or node.startswith("outer") or node == "core"): continue
            off = dict((n, p) for n, _, p, _ in NODES)[node]
            for (a, _), (b, _), (c, _) in mats["body"]:
                a2, b2, c2 = a + off, b + off, c + off
                # does a ray along -z at (x, y) cross this triangle?
                d = (b2[1] - c2[1]) * (a2[0] - c2[0]) + (c2[0] - b2[0]) * (a2[1] - c2[1])
                if abs(d) < 1e-12: continue
                w1 = ((b2[1] - c2[1]) * (x - c2[0]) + (c2[0] - b2[0]) * (y - c2[1])) / d
                w2 = ((c2[1] - a2[1]) * (x - c2[0]) + (a2[0] - c2[0]) * (y - c2[1])) / d
                w3 = 1 - w1 - w2
                if min(w1, w2, w3) < 0: continue
                best = max(best, w1 * a2[2] + w2 * b2[2] + w3 * c2[2])
        return best
    # the eyes: narrow, slightly angular, close together, floating in the front; the outer tips sink into the shadow
    for s, name in ((1, "eye_L"), (-1, "eye_R")):
        c = np.array([s * 0.068, 0.11, front_z(s * 0.068, 0.11) - 0.012])
        NODES.append((name, "cloud", c, {}))
        tilt = 0.22 * s                                   # the outer ends lift a little
        ax = np.array([math.cos(tilt), math.sin(tilt), -0.32 * s]); ax /= np.linalg.norm(ax)
        up = np.cross([0, 0, 1.0], ax); up /= np.linalg.norm(up)
        L, Hh = 0.085, 0.017
        inner, outer_tip = -ax * L * 0.5 * s, ax * L * 0.5 * s       # inner end blunt, outer end a point
        pts = [inner + up * Hh * 0.6, ax * s * 0.0 + up * Hh, outer_tip, -up * Hh * 0.7, inner - up * Hh * 0.5]
        mid = np.array([0, 0, 0.004])
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            if np.dot(np.cross(b - a, mid - a), [0, 0, 1]) < 0: a, b = b, a
            ta = uv("eye", 0.5 + float(a @ ax) / L * s, 0.5 + float(a @ up) / (2.4 * Hh))
            tb = uv("eye", 0.5 + float(b @ ax) / L * s, 0.5 + float(b @ up) / (2.4 * Hh))
            tri(name, "eyes", a, b, mid, ta, tb, uv("eye", 0.5, 0.5))
    # the Stone Wand at his heart, upright, its middle at the cloud's middle
    wandkit.build_wand()
    NODES.append(("wand", "cloud", np.array([0.0, -0.175, 0.0]), {}))
    for mat, tris in wandkit.PARTS["wand"].items():
        for (a, ta), (b, tb), (c, tc) in tris:
            tri("wand", "wand_star" if mat == "star" else "wand_stone", a, b, c, ta, tb, tc)

# ---------------------------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------------------------

def cube(region):
    P, N, T = [], [], []
    for ax in range(3):
        for sg in (1, -1):
            n = np.zeros(3); n[ax] = sg
            u_ = np.zeros(3); u_[(ax + 1) % 3] = 1; v_ = np.cross(n, u_)
            c = n * 0.5
            cs = [c + (u_ * a + v_ * b) * 0.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for i in (0, 1, 2, 0, 2, 3):
                P.append(cs[i]); N.append(n); T.append(uv(region, cs[i] @ u_ + 0.5, cs[i] @ v_ + 0.5))
    return P, N, T

def write_glb(path, tex_png, wand_png):
    gl = {"asset": {"version": "2.0", "generator": "The Veritas - make_shadow_cloud.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
          "nodes": [{"name": "darkness_cloud", "children": []}], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": [],
          "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
          "textures": [{"source": 0, "sampler": 0}, {"source": 1, "sampler": 0}], "images": []}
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
    gl["images"].append({"bufferView": view(tex_png), "mimeType": "image/png", "name": "darkness_cloud_texture"})
    gl["images"].append({"bufferView": view(wand_png), "mimeType": "image/png", "name": "stone_wand_texture"})
    mats = {"body": {"name": "cloud_body", "doubleSided": True, "alphaMode": "MASK", "alphaCutoff": 0.5,
                     "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}},
            "eyes": {"name": "cloud_eyes", "doubleSided": True, "emissiveTexture": {"index": 0}, "emissiveFactor": [1, 1, 1],
                     "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}},
            "wand_stone": {"name": "wand_stone", "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 0.85}},
            "wand_star": {"name": "wand_star", "emissiveFactor": [0, 0, 0], "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 0.7}}}
    mi = {}
    for k, m in mats.items():
        gl["materials"].append(m); mi[k] = len(gl["materials"]) - 1
    shared = {}
    for kind in ("frag", "frag_v"):
        P, N, T = cube(kind)
        gl["meshes"].append({"name": kind, "primitives": [{"attributes": {"POSITION": acc(P, "VEC3"), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi["body"]}]})
        shared[kind] = len(gl["meshes"]) - 1
    index, pivot = {}, {}
    for name, parent, piv, extras in NODES:
        pivot[name] = np.array(piv, float) if parent is None else pivot[parent] + np.array(piv, float)
    for name, parent, piv, extras in NODES:
        index[name] = len(gl["nodes"])
        local = np.array(piv, float)
        node = {"name": name, "translation": local.tolist()}
        if extras:
            node["extras"] = {k: v for k, v in extras.items() if k not in ("size", "shared")}
        if name.startswith("frag_"):
            node["mesh"] = shared[extras["shared"]]; node["scale"] = [extras["size"]] * 3
        gl["nodes"].append(node)
        if parent is None: gl["nodes"][0]["children"].append(index[name])
        else: gl["nodes"][index[parent]].setdefault("children", []).append(index[name])
        if name in PARTS:
            prims = []
            for mat, tris in PARTS[name].items():
                P, N, T = [], [], []
                for (a, ta), (b, tb), (c, tc) in tris:
                    n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
                    if ln < 1e-12: continue
                    n /= ln
                    for p, t in ((a, ta), (b, tb), (c, tc)):
                        P.append(p); N.append(n); T.append(t)
                prims.append({"attributes": {"POSITION": acc(P, "VEC3"), "NORMAL": acc(N, "VEC3"), "TEXCOORD_0": acc(T, "VEC2")}, "material": mi[mat]})
            gl["meshes"].append({"name": name, "primitives": prims}); node["mesh"] = len(gl["meshes"]) - 1
    gl["nodes"][0]["extras"] = {"width": 1.0, "height": 1.2, "centre": CENTRE.tolist()}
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
    wandkit.paint_sheet(wandkit.paint_stone())
    build(); paint_all()
    os.makedirs(OUT_TEX, exist_ok=True)
    TEX.save(os.path.join(OUT_TEX, "darkness_cloud_texture.png"))
    TEX.resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(OUT_TEX, "darkness_cloud_texture_x4.png"))
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    data = write_glb(OUT_GLB, png(TEX), png(wandkit.SHEET))
    with open(OUT_JSON, "w") as f: json.dump({"data": base64.b64encode(data).decode()}, f)
    print("triangles", sum(len(t) for m in PARTS.values() for t in m.values()), "parts", len(NODES), "bytes", len(data))

if __name__ == "__main__":
    main()
