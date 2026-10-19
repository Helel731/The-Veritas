#!/usr/bin/env python3
## The Veritas - a test port of The Darkness, his throne, Huginn and the Stone Wand to the
## Luanti engine (an experiment; nothing here touches the FTEQW game).
##
## Writes a small Luanti mod, "veritas_port", into the folder given:
##   models/veritas_darkness.glb   his body and eyes on the full skeleton, with all his moves
##                                 laid end to end on one timeline (Luanti plays one animation
##                                 and picks moves out of it by frame range)
##   models/veritas_throne.glb     the throne and the broken stones round it
##   models/veritas_huginn.glb     Huginn, the Dark Crow, with his perch and wing-beat
##   models/veritas_wand.glb       the Stone Wand
##   textures/veritas_*.png        their textures (Luanti takes textures from the mod, not
##                                 from inside the models)
##   moves.lua                     where each move starts and ends on the timeline
##   init.lua                      places them by the player in a test world
##
## Sizes: Luanti counts 10 glTF units to a block (1 metre); the game counts 32 units to a
## metre, so the models are scaled by 10/32.
##
## Run from fteqw/tools:  python3 export_luanti.py <output folder>
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

import darkness_body as db
import darkness_wand as dw
import export_workshop as ew
import make_darkness as md
import make_stone_wand as sw

SCALE = 10 / 32
GAP = 2                      # empty frames between moves, so one never blends into the next


class Writer(ew.GLB):
    """The Workshop's glTF writer, with textures that name a slot but carry no image."""

    def write(self, path):
        if not self.g["scenes"]:
            self.g["scenes"].append({"nodes": [0]})      # node 0 is the top node that turns everything
        super().write(path)

    def slot(self):
        self.g["textures"].append({})
        return len(self.g["textures"]) - 1

    def material(self, name, slot):
        self.g["materials"].append({"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": slot}}})
        return len(self.g["materials"]) - 1


def skeleton_nodes(g, top):
    jn = []
    for i, (name, par, _) in enumerate(md.JOINTS):
        rot = md.TAG_ROT.get(name, md.IDQ) if hasattr(md, "TAG_ROT") else md.IDQ
        jn.append(g.node(name=name, translation=md.LOCAL_OFS[i].tolist(), rotation=[float(x) for x in rot]))
    for i, (name, par, _) in enumerate(md.JOINTS):
        if par < 0:
            g.g["nodes"][top]["children"].append(jn[i])
        else:
            g.g["nodes"][jn[par]].setdefault("children", []).append(jn[i])
    wr, wp, _, _ = md.solve(md.pose())
    ibm = []
    for i in range(md.NJ):
        M = np.eye(4)
        M[:3, :3] = dw.q_to_m(wr[i])
        M[:3, 3] = wp[i]
        ibm.append(np.linalg.inv(M).T.reshape(-1))
    g.g["skins"].append({"joints": jn, "inverseBindMatrices": g.acc(np.array(ibm, dtype=np.float32), "MAT4", 5126),
                         "skeleton": jn[0]})
    return jn


def new_model():
    g = Writer()
    # glTF counts Y up; the game counts Z up. One top node turns and scales everything.
    top = g.node(name="root_turn", rotation=[-math.sqrt(0.5), 0, 0, math.sqrt(0.5)], scale=[SCALE] * 3, children=[])
    return g, top


def add_mesh(g, top, name, v, f, n, uv, slot, w=None):
    mat = g.material(name, slot)
    if w is not None:
        idx, ww = md.top4(w)
        mesh = g.mesh(name, v, f, n, mat, uv=uv, joints=idx, weights=ww / 255.0)
        g.g["nodes"][top]["children"].append(g.node(name=name, mesh=mesh, skin=0))
    else:
        mesh = g.mesh(name, v, f, n, mat, uv=uv)
        g.g["nodes"][top]["children"].append(g.node(name=name, mesh=mesh))


def timeline(g, jn, moves):
    """All the moves end to end in one animation; returns {name: (first, last frame)}."""
    times, rots, trans = [], {j: [] for j in range(md.NJ)}, {j: [] for j in range(md.NJ)}
    ranges = {}
    t = 0
    for name, frames in moves:
        start = t
        for p in frames:
            _, _, lr, lt = md.solve(p)
            times.append(float(t))
            for j in range(md.NJ):
                q = np.asarray(lr[j], dtype=np.float32)
                if rots[j] and float(np.dot(q, rots[j][-1])) < 0:
                    q = -q
                rots[j].append(q)
                trans[j].append(np.asarray(lt[j], dtype=np.float32))
            t += 1
        ranges[name] = (start, t - 1)
        t += GAP
    tacc = g.acc(np.array(times, dtype=np.float32), "SCALAR", 5126, minmax=True)
    chans, samps = [], []
    for j in range(md.NJ):
        samps.append({"input": tacc, "output": g.acc(np.array(rots[j]), "VEC4", 5126), "interpolation": "LINEAR"})
        chans.append({"sampler": len(samps) - 1, "target": {"node": jn[j], "path": "rotation"}})
        samps.append({"input": tacc, "output": g.acc(np.array(trans[j]), "VEC3", 5126), "interpolation": "LINEAR"})
        chans.append({"sampler": len(samps) - 1, "target": {"node": jn[j], "path": "translation"}})
    g.g["animations"].append({"name": "all", "channels": chans, "samplers": samps})
    return ranges


def flat(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    vv = v[f.reshape(-1)]
    return vv, np.arange(len(vv)).reshape(-1, 3), np.repeat(fn, 3, axis=0)


def solid_png(path, rgb, size=16):
    Image.fromarray(np.full((size, size, 3), rgb, dtype=np.uint8), "RGB").save(path)


def main(out, game_tex=None):
    game_tex = game_tex or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "veritas", "textures", "darkness")
    mods, tex = os.path.join(out, "models"), os.path.join(out, "textures")
    os.makedirs(mods, exist_ok=True)
    os.makedirs(tex, exist_ok=True)
    lua_ranges = {}

    # ---- The Darkness: body (slot 0) and eyes (slot 1), all his moves
    g, top = new_model()
    jn = skeleton_nodes(g, top)
    bv, bf, bn, buv, bw = db.build_body()
    ev, ef, en, euv, ewt = db.build_eyes(bv)
    add_mesh(g, top, "body", bv, bf, bn, buv, g.slot(), bw)
    add_mesh(g, top, "eyes", ev, ef, en, euv, g.slot(), ewt)
    moves = ew.all_moves()
    ranges = timeline(g, jn, [(n, moves[n]) for n in ew.ORDER])
    g.write(os.path.join(mods, "veritas_darkness.glb"))
    lua_ranges["darkness"] = ranges
    shutil.copy(os.path.join(game_tex, "darkness_body.png"), os.path.join(tex, "veritas_darkness_body.png"))
    solid_png(os.path.join(tex, "veritas_darkness_eyes.png"), (255, 214, 60))

    # ---- the Stone Wand (static; its grip at the origin, along +Z towards the star)
    g, top = new_model()
    wv, wf = sw.build()
    vv, ff, nn = flat(wv - np.array([0, 0, sw.GRIP]), wf)
    add_mesh(g, top, "wand", vv, ff, nn, db.atlas_layout(len(wf), 1024), g.slot())
    g.write(os.path.join(mods, "veritas_wand.glb"))
    wtex = os.path.join(game_tex, "stone_wand.png")
    if os.path.exists(wtex):
        shutil.copy(wtex, os.path.join(tex, "veritas_wand.png"))
    else:
        solid_png(os.path.join(tex, "veritas_wand.png"), (150, 148, 145))

    # ---- the throne and its broken stones (static)
    g, top = new_model()
    tv, tf, tn, tuv, tw = md.build_throne()
    add_mesh(g, top, "throne", tv, tf, tn, tuv, g.slot())
    dv, df, dn, duv, dww, dc = md.build_debris()
    add_mesh(g, top, "debris", dv, df, dn, duv, 0)
    g.write(os.path.join(mods, "veritas_throne.glb"))
    shutil.copy(os.path.join(game_tex, "throne_stone.png"), os.path.join(tex, "veritas_throne.png"))

    # ---- Huginn (his own skeleton; swapped in last, as it replaces the shared one)
    import make_huginn as mh
    mh.use_huginn_skeleton()
    g, top = new_model()
    jn = skeleton_nodes(g, top)
    hv, hf, hn, huv, hw = mh.build_body()
    fv, ff_, fn_, fuv, fw = mh.build_feathers()
    hev, hef, hen, heuv, hew = mh.build_eyes()
    feathers = g.slot()
    add_mesh(g, top, "body", hv, hf, hn, huv, feathers, hw)
    add_mesh(g, top, "feathers", fv, ff_, fn_, fuv, feathers, fw)
    add_mesh(g, top, "eyes", hev, hef, hen, heuv, g.slot(), hew)
    hr = timeline(g, jn, [("perch", md.frames_of(mh.perch, 160)), ("flap", md.frames_of(mh.flap, 26))])
    g.write(os.path.join(mods, "veritas_huginn.glb"))
    lua_ranges["huginn"] = hr
    solid_png(os.path.join(tex, "veritas_huginn_feathers.png"), (24, 22, 30))
    solid_png(os.path.join(tex, "veritas_huginn_eyes.png"), (220, 30, 30))

    with open(os.path.join(out, "moves.lua"), "w") as fh:
        fh.write("-- The Veritas - where each move starts and ends on the models' one animation timeline\n")
        fh.write("-- (written by fteqw/tools/export_luanti.py; frames play at 20 a second).\n")
        fh.write("return {\n")
        for model, rr in lua_ranges.items():
            fh.write("  %s = {\n" % model)
            for n, (a, b) in rr.items():
                fh.write("    %s = {x = %d, y = %d},\n" % (n, a, b))
            fh.write("  },\n")
        fh.write("}\n")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "veritas_port")
