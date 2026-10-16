#!/usr/bin/env python3
"""The Veritas - The Darkness for Godot, at the highest detail (godot/darkness/darkness.glb).

Builds the Darkness of make_darkness_sheet.py (the same skeleton, shape and animations, from
the user's official design sheet), but much finer, for Godot 4 instead of FTEQW:
  - the body's surface is measured three times as finely (about ten times the triangles);
  - three times as many wisps of shadow, each twice as smooth;
  - rounder, smoother claws;
and writes it as a glTF binary (.glb), which Godot imports by itself: a skinned mesh with a
Skeleton3D and an AnimationPlayer holding the animations
    hover, fly, stand_up, sit_down, sit, sit_float
Godot's units are metres and its up axis is Y, so everything is converted (32 Quake units =
1 metre; Quake's forward X becomes Godot's forward -Z).
The look - the storm of shadow, the lightning, the smoke, the eyes - is in godot/darkness/
(darkness.gd and the .gdshader files).

usage: make_darkness_godot.py <godot project folder>
"""
import json
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_darkness_sheet as D  # noqa: E402  (the design-sheet version)

SCALE = 1.0 / 32.0
# Quake (x forward, y left, z up) -> Godot (x right, y up, -z forward)
M = np.array([[0.0, -1.0, 0.0],
              [0.0, 0.0, 1.0],
              [-1.0, 0.0, 0.0]])


def gpos(v):
    return (np.asarray(v) @ M.T) * SCALE


def gdir(v):
    return np.asarray(v) @ M.T


def gquat(q):
    v = M @ q[:3]
    return np.array([v[0], v[1], v[2], q[3]])


def orient_outwards(v, f, n):
    """Make every triangle wind counter-clockwise seen from outside (glTF's front side)."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    flip = np.einsum("ij,ij->i", fn, n[f].mean(axis=1)) < 0
    f = f.copy()
    f[flip] = f[flip][:, [0, 2, 1]]
    return f


class Glb:
    def __init__(self):
        self.bin = bytearray()
        self.views, self.accessors = [], []

    def add(self, arr, comp, typ, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        while len(self.bin) % 4:
            self.bin.append(0)
        off = len(self.bin)
        self.bin += arr.tobytes()
        view = {"buffer": 0, "byteOffset": off, "byteLength": arr.nbytes}
        if target:
            view["target"] = target
        self.views.append(view)
        acc = {"bufferView": len(self.views) - 1, "componentType": comp,
               "count": int(arr.shape[0]), "type": typ}
        if minmax:
            acc["min"] = [float(x) for x in np.atleast_1d(arr.min(axis=0))]
            acc["max"] = [float(x) for x in np.atleast_1d(arr.max(axis=0))]
        self.accessors.append(acc)
        return len(self.accessors) - 1


def main(godot):
    out_dir = os.path.join(godot, "darkness")
    os.makedirs(out_dir, exist_ok=True)

    # ---- the shape, at the highest detail
    bv, bf, bn, bw = D.build_body(step=0.3)
    wv, wf, wn, wuv, ww = D.build_tendrils(bv, bn, bw, seed=31, density=3.0, segs=20)
    cv, cf, cn, cuv, cw = D.build_claws(sides=12, steps=16)
    ev, ef, en, euv, ew = D.build_eyes()
    bf = orient_outwards(bv, bf, bn)
    cf = orient_outwards(cv, cf, cn)
    ef = orient_outwards(ev, ef, en)
    body_v = np.concatenate([bv, cv])
    body_n = np.concatenate([bn, cn])
    body_w = np.concatenate([bw, cw])
    body_f = np.concatenate([bf, cf + len(bv)])
    body_uv = np.concatenate([np.stack([bv[:, 1] / 48.0 + 0.5, -bv[:, 2] / 48.0], axis=-1), cuv])
    parts = [("body", body_v, body_f, body_n, body_uv, body_w),
             ("wisps", wv, wf, wn, wuv, ww),
             ("eyes", ev, ef, en, euv, ew)]

    g = Glb()
    nj = D.NJ
    prims, materials = [], []
    for name, v, f, n, uv, w in parts:
        idx, wb = D.top4(w)
        pos = gpos(v).astype(np.float32)
        nrm = gdir(n).astype(np.float32)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        weights = (wb.astype(np.float32) / 255.0)
        weights /= weights.sum(axis=1, keepdims=True)
        attrs = {
            "POSITION": g.add(pos, 5126, "VEC3", 34962, minmax=True),
            "NORMAL": g.add(nrm, 5126, "VEC3", 34962),
            "TEXCOORD_0": g.add(uv.astype(np.float32), 5126, "VEC2", 34962),
            "JOINTS_0": g.add(idx.astype(np.uint8), 5121, "VEC4", 34962),
            "WEIGHTS_0": g.add(weights.astype(np.float32), 5126, "VEC4", 34962),
        }
        ind = g.add(f.astype(np.uint32).reshape(-1), 5125, "SCALAR", 34963)
        materials.append({"name": "darkness_" + name, "doubleSided": True})
        prims.append({"attributes": attrs, "indices": ind, "material": len(materials) - 1})
        print("  %-6s %7d vertices %7d triangles" % (name, len(v), len(f)))

    # ---- the skeleton: one node per joint, in the bind pose (no rotations)
    nodes = []
    for i, (jname, par, _) in enumerate(D.JOINTS):
        nodes.append({"name": jname, "translation": [float(x) for x in gpos(D.LOCAL_OFS[i])]})
    for i, (_, par, _) in enumerate(D.JOINTS):
        if par >= 0:
            nodes[par].setdefault("children", []).append(i)
    mesh_node = len(nodes)
    nodes.append({"name": "Darkness", "mesh": 0, "skin": 0})
    root_node = len(nodes)
    roots = [i for i, (_, p, _) in enumerate(D.JOINTS) if p < 0]
    nodes.append({"name": "TheDarkness", "children": roots + [mesh_node]})
    ibm = []
    for i in range(nj):
        m = np.eye(4)
        m[:3, 3] = -gpos(D.BIND[i])
        ibm.append(m.T.reshape(-1))                    # column-major
    ibm_acc = g.add(np.array(ibm, dtype=np.float32), 5126, "MAT4")

    # ---- the animations (the same poses as the FTEQW version)
    def sit(t):
        return D.seated(head_twist=12 * math.sin(t * 2 * math.pi), breathe=math.sin(t * 4 * math.pi))

    def sit_float(t):
        p = D.seated(head_twist=6 * math.sin(t * 2 * math.pi + 1.0), breathe=math.sin(t * 4 * math.pi))
        p["T_throne"], p["throne"] = D.seated_throne(t)
        return p

    stand = D.stand_keys()
    stand_up = [D.keyed(stand, i / 29) for i in range(30)]
    anims_src = [
        ("hover", [D.hover(i / 60) for i in range(60)], True),
        ("fly", [D.fly(i / 40) for i in range(40)], True),
        ("stand_up", stand_up, False),
        ("sit_down", list(reversed(stand_up)), False),
        ("sit", [sit(i / 80) for i in range(80)], True),
        ("sit_float", [sit_float(i / 60) for i in range(60)], True),
    ]
    animations = []
    for aname, poses, loop in anims_src:
        if loop:
            poses = poses + [poses[0]]                 # close the loop smoothly
        times = np.arange(len(poses), dtype=np.float32) / 20.0
        t_acc = g.add(times, 5126, "SCALAR", minmax=True)
        rots = np.zeros((nj, len(poses), 4), dtype=np.float32)
        trans = np.zeros((nj, len(poses), 3), dtype=np.float32)
        for k, p in enumerate(poses):
            _, _, lr, lt = D.solve(p)
            for j in range(nj):
                q = gquat(lr[j])
                if k and np.dot(q, rots[j, k - 1]) < 0:
                    q = -q                             # keep the shortest way round
                rots[j, k] = q
                trans[j, k] = gpos(lt[j])
        samplers, channels = [], []
        for j in range(nj):
            samplers.append({"input": t_acc, "output": g.add(rots[j], 5126, "VEC4"), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": j, "path": "rotation"}})
            if D.JOINTS[j][0] in ("root", "throne"):
                samplers.append({"input": t_acc, "output": g.add(trans[j], 5126, "VEC3"), "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": j, "path": "translation"}})
        animations.append({"name": aname, "samplers": samplers, "channels": channels})

    gltf = {
        "asset": {"version": "2.0", "generator": "The Veritas make_darkness_godot.py"},
        "scene": 0,
        "scenes": [{"name": "TheDarkness", "nodes": [root_node]}],
        "nodes": nodes,
        "meshes": [{"name": "Darkness", "primitives": prims}],
        "materials": materials,
        "skins": [{"name": "DarknessSkeleton", "joints": list(range(nj)), "inverseBindMatrices": ibm_acc}],
        "animations": animations,
        "buffers": [{"byteLength": 0}],
        "bufferViews": g.views,
        "accessors": g.accessors,
    }
    while len(g.bin) % 4:
        g.bin.append(0)
    gltf["buffers"][0]["byteLength"] = len(g.bin)
    js = json.dumps(gltf, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    path = os.path.join(out_dir, "darkness.glb")
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(g.bin)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        fh.write(struct.pack("<II", len(g.bin), 0x004E4942) + bytes(g.bin))
    print("wrote", path, "(%.1f MB)" % (os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    main(sys.argv[1])
