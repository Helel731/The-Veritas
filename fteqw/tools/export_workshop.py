#!/usr/bin/env python3
## The Veritas - exports The Darkness for the Workshop (the web page where the Author watches
## and adjusts his moves).
##
## Writes one glTF binary model (darkness.glb) holding everything the Workshop shows:
##   his body and eyes on the full skeleton (the same skeleton and skin as the game's model)
##   every animation the game has for him, by name
##   the Stone Wand (not attached: the page carries it at his hip or in his hand)
##   the throne (not attached: the page shows it for sitting, standing up and sitting down)
## and workshop_moves.json: each animation's plain name, length, and where the wand is through
## it, for the page.
##
## glTF counts in metres with Y up; the game counts in Quake units (32 = 1 metre) with Z up.
## Everything is written in game units, and one top node turns and scales the lot.
##
## Run from fteqw/tools:  python3 export_workshop.py <output folder>
import json
import math
import os
import struct
import sys

import numpy as np

import darkness_body as db
import darkness_wand as dw
import make_darkness as md
import make_stone_wand as sw
import retarget

# the moves in the order the Workshop lists them, with plain names
NAMES = {
    "hover": "Standing still (wand at hip)", "glide": "Walking", "fly": "Flying",
    "take_off": "Tipping into flight", "settle": "Coming out of flight",
    "stand_up": "Rising from the throne", "sit_down": "Sitting on the throne",
    "sit": "Seated on the throne",
    "draw": "Drawing the wand", "hover_w": "Holding the wand ready", "glide_w": "Walking, wand ready",
    "aim_up": "Raising to aim", "aim": "Aiming", "aim_down": "Lowering the aim",
    "strike": "Strike", "raise": "Raising the wand high", "lower": "Lowering the wand",
    "throw": "Throwing the wand", "snap": "Snap (recall)", "catch": "Catching the wand",
    "holster": "Putting the wand away", "fly_w": "Flying, wand in hand",
    "take_off_w": "Tipping into flight, wand in hand", "settle_w": "Coming out of flight, wand in hand",
}
ORDER = ["hover", "glide", "sit", "stand_up", "sit_down", "fly", "take_off", "settle",
         "draw", "hover_w", "glide_w", "aim_up", "aim", "aim_down", "strike", "raise", "lower",
         "throw", "snap", "catch", "holster", "fly_w", "take_off_w", "settle_w"]


def wand_track(name, dur):
    """Where the wand is through a move: [[from, to, "hip" | "hand" | "away"], ...]."""
    if name in ("hover", "glide", "fly", "take_off", "settle", "stand_up", "sit_down", "sit"):
        return [[0, dur, "hip"]]
    if name == "draw":
        return [[0, dw.DRAW_GRAB, "hip"], [dw.DRAW_GRAB, dur, "hand"]]
    if name == "holster":
        return [[0, dw.HOLSTER_LET_GO, "hand"], [dw.HOLSTER_LET_GO, dur, "hip"]]
    if name == "throw":
        return [[0, dw.THROW_RELEASE, "hand"], [dw.THROW_RELEASE, dur, "away"]]
    if name == "snap":
        return [[0, dur, "away"]]
    return [[0, dur, "hand"]]


def all_moves():
    real = retarget.build_all()
    fly = md.frames_of(md.fly, 40)
    turn = [(0.0, real["idle"][0]), (1.0, md.fly(0.0))]
    take_off = [md.keyed(turn, i / 11) for i in range(12)]
    settle = list(reversed(take_off))
    moves = {"hover": real["idle"], "glide": real["glide"], "fly": fly,
             "take_off": take_off, "settle": settle,
             "stand_up": real["stand_up"], "sit_down": real["sit_down"]}

    def sit(t):
        return md.seated(head_twist=12 * math.sin(t * 2 * math.pi), breathe=math.sin(t * 4 * math.pi))
    moves["sit"] = md.frames_of(sit, 80)
    for n, frames, _, _ in dw.build(real, fly, take_off, settle):
        moves[n] = frames
    return {n: [md.natural_hands(p) for p in f] for n, f in moves.items()}


class GLB:
    """A small glTF 2.0 binary writer."""

    def __init__(self):
        self.bin = bytearray()
        self.g = {"asset": {"version": "2.0", "generator": "The Veritas export_workshop.py"},
                  "buffers": [], "bufferViews": [], "accessors": [], "meshes": [], "nodes": [],
                  "materials": [], "skins": [], "animations": [], "scenes": [], "scene": 0,
                  "images": [], "textures": [], "samplers": []}

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        off = len(self.bin)
        self.bin += data
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        self.g["bufferViews"].append(v)
        return len(self.g["bufferViews"]) - 1

    def acc(self, arr, kind, ctype, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        a = {"bufferView": self.view(arr.tobytes(), target), "componentType": ctype,
             "count": int(arr.shape[0]), "type": kind}
        if minmax:
            a["min"] = arr.min(0).tolist() if arr.ndim > 1 else [float(arr.min())]
            a["max"] = arr.max(0).tolist() if arr.ndim > 1 else [float(arr.max())]
        self.g["accessors"].append(a)
        return len(self.g["accessors"]) - 1

    def image(self, path):
        with open(path, "rb") as fh:
            bv = self.view(fh.read())
        self.g["images"].append({"bufferView": bv, "mimeType": "image/png"})
        if not self.g["samplers"]:
            self.g["samplers"].append({"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497})
        self.g["textures"].append({"sampler": 0, "source": len(self.g["images"]) - 1})
        return len(self.g["textures"]) - 1

    def material(self, name, colour, rough=0.9, metal=0.0, emissive=None, texture=None):
        m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": list(colour) + [1.0],
                                                     "roughnessFactor": rough, "metallicFactor": metal},
             "doubleSided": True}
        if texture is not None:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": texture}
        if emissive:
            m["emissiveFactor"] = list(emissive)
        self.g["materials"].append(m)
        return len(self.g["materials"]) - 1

    def mesh(self, name, v, f, n, mat, uv=None, joints=None, weights=None):
        attrs = {"POSITION": self.acc(v.astype(np.float32), "VEC3", 5126, 34962, True),
                 "NORMAL": self.acc(n.astype(np.float32), "VEC3", 5126, 34962)}
        if uv is not None:
            attrs["TEXCOORD_0"] = self.acc(uv.astype(np.float32), "VEC2", 5126, 34962)
        if joints is not None:
            attrs["JOINTS_0"] = self.acc(joints.astype(np.uint16), "VEC4", 5123, 34962)
            attrs["WEIGHTS_0"] = self.acc(weights.astype(np.float32), "VEC4", 5126, 34962)
        prim = {"attributes": attrs, "indices": self.acc(f.reshape(-1).astype(np.uint32), "SCALAR", 5125, 34963),
                "material": mat}
        self.g["meshes"].append({"name": name, "primitives": [prim]})
        return len(self.g["meshes"]) - 1

    def node(self, **kw):
        self.g["nodes"].append(kw)
        return len(self.g["nodes"]) - 1

    def write(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.g["buffers"] = [{"byteLength": len(self.bin)}]
        for k in [k for k, v in self.g.items() if isinstance(v, list) and not v]:
            del self.g[k]                     # glTF forbids empty lists
        js = json.dumps(self.g, separators=(",", ":")).encode()
        while len(js) % 4:
            js += b" "
        out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin))
        out += struct.pack("<II", len(js), 0x4E4F534A) + js
        out += struct.pack("<II", len(self.bin), 0x004E4942) + bytes(self.bin)
        with open(path, "wb") as fh:
            fh.write(out)


def flat_normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    vv = v[f.reshape(-1)]
    return vv, np.arange(len(vv)).reshape(-1, 3), np.repeat(fn, 3, axis=0)


def main(out):
    os.makedirs(out, exist_ok=True)
    g = GLB()
    game = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "veritas")

    # the skeleton: one node per joint, in the bind pose, under a top node that turns the
    # game's Z-up units into glTF's Y-up metres
    top = g.node(name="TheDarkness", rotation=[-math.sqrt(0.5), 0, 0, math.sqrt(0.5)],
                 scale=[1 / 32] * 3, children=[])
    jn = []
    for i, (name, par, _) in enumerate(md.JOINTS):
        rot = md.TAG_ROT.get(name, md.IDQ)
        jn.append(g.node(name=name, translation=md.LOCAL_OFS[i].tolist(), rotation=list(map(float, rot))))
    for i, (name, par, _) in enumerate(md.JOINTS):
        if par < 0:
            g.g["nodes"][top]["children"].append(jn[i])
        else:
            g.g["nodes"][jn[par]].setdefault("children", []).append(jn[i])

    # inverse bind matrices (column-major)
    wr, wp, _, _ = md.solve(md.pose())
    ibm = []
    for i in range(md.NJ):
        R = dw.q_to_m(wr[i])
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = wp[i]
        ibm.append(np.linalg.inv(M).T.reshape(-1))
    skin = {"joints": jn, "inverseBindMatrices": g.acc(np.array(ibm, dtype=np.float32), "MAT4", 5126),
            "skeleton": jn[0]}
    g.g["skins"].append(skin)

    # body and eyes, skinned
    bv, bf, bn, buv, bw = db.build_body()
    ev, ef, en, euv, ew = db.build_eyes(bv)
    body_m = g.material("shadow-mist body", (0.11, 0.10, 0.15), rough=1.0)
    eye_m = g.material("eyes", (1.0, 0.82, 0.15), emissive=(1.0, 0.82, 0.15))
    for name, v, f, n, w, mat in (("body", bv, bf, bn, bw, body_m), ("eyes", ev, ef, en, ew, eye_m)):
        idx, ww = md.top4(w)                     # (weights in 255ths, as the game's model has them)
        mesh = g.mesh(name, v, f, n, mat, joints=idx, weights=ww / 255.0)
        g.g["nodes"][top]["children"].append(g.node(name=name, mesh=mesh, skin=0))

    # the Stone Wand: its grip at the node's origin, along +Z with the star up (the page puts
    # it on the hip or hand joint)
    wv, wf = sw.build()
    wv = wv - np.array([0, 0, sw.GRIP])
    vv, ff, nn = flat_normals(wv, wf)
    wtex = os.environ.get("WAND_TEXTURE", os.path.join(game, "textures", "darkness", "stone_wand.png"))
    wuv = None
    tex = None
    if os.path.exists(wtex):
        wuv = db.atlas_layout(len(wf), 1024)
        tex = g.image(wtex)
    wand_m = g.material("stone", (0.62, 0.61, 0.6) if tex is None else (1, 1, 1), rough=0.85, texture=tex)
    wmesh = g.mesh("stone_wand", vv, ff, nn, wand_m, uv=wuv)
    g.g["nodes"][top]["children"].append(g.node(name="StoneWand", mesh=wmesh))

    # the throne, as it stands at his seat
    tv, tf, tn, tuv, tw = md.build_throne()
    tpath = os.path.join(game, "textures", "darkness", "throne_stone.png")
    ttex = g.image(tpath) if os.path.exists(tpath) else None
    throne_m = g.material("throne stone", (1, 1, 1) if ttex is not None else (0.3, 0.3, 0.32), texture=ttex)
    tmesh = g.mesh("throne", tv, tf, tn, throne_m, uv=tuv)
    g.g["nodes"][top]["children"].append(g.node(name="Throne", mesh=tmesh))

    # every move
    moves = all_moves()
    info = []
    for name in ORDER:
        frames = moves[name]
        fps = dw.FPS
        n = len(frames)
        times = np.arange(n, dtype=np.float32) / fps
        tacc = g.acc(times, "SCALAR", 5126, minmax=True)
        chans, samps = [], []
        locs = [md.solve(p) for p in frames]
        for j in range(md.NJ):
            rots = np.array([loc[2][j] for loc in locs], dtype=np.float32)
            for k in range(1, n):                    # keep neighbouring quaternions on one side
                if np.dot(rots[k], rots[k - 1]) < 0:
                    rots[k] = -rots[k]
            samps.append({"input": tacc, "output": g.acc(rots, "VEC4", 5126), "interpolation": "LINEAR"})
            chans.append({"sampler": len(samps) - 1, "target": {"node": jn[j], "path": "rotation"}})
            if md.JOINTS[j][0] in ("root", "throne"):
                tr = np.array([loc[3][j] for loc in locs], dtype=np.float32)
                samps.append({"input": tacc, "output": g.acc(tr, "VEC3", 5126), "interpolation": "LINEAR"})
                chans.append({"sampler": len(samps) - 1, "target": {"node": jn[j], "path": "translation"}})
        g.g["animations"].append({"name": name, "channels": chans, "samplers": samps})
        dur = (n - 1) / fps
        info.append({"id": name, "name": NAMES.get(name, name), "duration": round(dur, 3), "frames": n,
                     "wand": wand_track(name, dur)})
        print("move:", name, n, "frames")

    g.g["scenes"].append({"nodes": [top]})
    g.write(os.path.join(out, "darkness.glb"))
    seat_offset = (md.SEAT_T - md.STAND_FROM_SEAT - md.SEAT_T).tolist()
    meta = {"moves": info, "throne_for": {"sit": [0, 0, 0], "stand_up": (-md.STAND_FROM_SEAT).tolist(),
                                          "sit_down": (-md.STAND_FROM_SEAT).tolist()},
            "joints": [n for n, _, _ in md.JOINTS], "seat_offset": seat_offset}
    with open(os.path.join(out, "workshop_moves.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    print("wrote", out, os.path.getsize(os.path.join(out, "darkness.glb")) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
