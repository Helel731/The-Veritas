#!/usr/bin/env python3
## The Veritas - The Darkness's body, made from a real human base mesh.
##
## The body is "Human Base Mesh Male" by WillHenniker94 (CC-BY-4.0; see
## reference/base_mesh/CREDITS.txt - the credit must ship with the game). It stands in an
## "A" pose with its own proportions, so this file fits it to The Darkness's skeleton
## (make_darkness.py), keeping every animation he already has:
##
##   1. Load the mesh, turn it into the game's directions (X forwards, Y left, Z up) and scale
##      it to his height (2.4 m), centred on the skeleton.
##   2. Measure where the mesh's own joints are (its shoulders, elbows, wrists, hips, knees,
##      ankles - the numbers below were read off the mesh).
##   3. Work out which joints each point of the skin follows ("skin weights"): the nearest
##      bones, blended softly so elbows and knees bend smoothly; left and right never mix.
##   4. Move the arms and legs from the mesh's pose onto the skeleton's resting pose (the arms
##      come down from the "A", the shins straighten under the knees), stretching each limb a
##      little along its length where the bones differ. The torso and head are left as they are.
##   5. Give him two almond eyes, set into the face's own eye sockets; they glow by the
##      standard engine shading (an added golden colour).
import json
import math
import os
import struct

import numpy as np

import make_darkness as md

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "reference", "base_mesh")

# ---- the mesh's own joints after loading (step 2), left side; the right mirrors it ----
SRC = {
    "l_arm":   (-0.9, 8.6, 22.0),    # shoulder
    "l_fore":  (-0.4, 14.4, 13.5),   # elbow
    "l_hand":  (0.7, 20.6, 5.0),     # wrist
    "l_thigh": (0.0, 4.2, -7.0),     # hip
    "l_shin":  (-3.4, 6.0, -23.0),   # knee
    "l_foot":  (-2.3, 6.1, -35.5),   # ankle
}
X_SHIFT = 0.6        # nudge forwards so the torso sits on the skeleton's spine
EYE_W, EYE_H = 2.2, 1.0       # almond width and height (units; 32 = 1 m)
EYE_SEP = 2.7                 # centre to centre
EYE_RAISE = 1.1               # how far above the nose tip the eyes sit
EYE_PROUD = 0.35              # how far they stand out of the sockets


def load_mesh():
    """The base mesh in the game's frame: verts, faces, uvs."""
    g = json.load(open(os.path.join(BASE, "scene.gltf")))
    buf = open(os.path.join(BASE, g["buffers"][0]["uri"]), "rb").read()
    ct = {5126: "f", 5123: "H", 5125: "I"}
    nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}

    def read(ai):
        a = g["accessors"][ai]
        bv = g["bufferViews"][a["bufferView"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = a["count"] * nc[a["type"]]
        return np.array(struct.unpack_from("<%d%s" % (n, ct[a["componentType"]]), buf, off),
                        dtype=np.float64).reshape(a["count"], nc[a["type"]])

    def mat(n):
        return np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T if "matrix" in n else np.eye(4)

    def chain(i, acc):
        n = g["nodes"][i]
        m = acc @ mat(n)
        if "mesh" in n:
            return m
        for c in n.get("children", []):
            r = chain(c, m)
            if r is not None:
                return r
        return None

    M = chain(g["scenes"][g.get("scene", 0)]["nodes"][0], np.eye(4))
    p = g["meshes"][0]["primitives"][0]
    v = read(p["attributes"]["POSITION"])
    v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]          # glTF: x left, y up, z forwards
    q = np.c_[v[:, 2], v[:, 0], v[:, 1]]                   # game: x forwards, y left, z up
    q -= [(q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2, 0]
    lo, hi = -40.1, 37.3                                   # his height, sole to crown
    q *= (hi - lo) / (q[:, 2].max() - q[:, 2].min())
    q[:, 2] += lo - q[:, 2].min()
    q[:, 0] += X_SHIFT
    f = read(p["indices"]).astype(np.int64).reshape(-1, 3)
    uv = read(p["attributes"]["TEXCOORD_0"])
    return q, f, uv


def _mirror(d):
    out = dict(d)
    for k, (x, y, z) in d.items():
        out["r" + k[1:]] = (x, -y, z)
    return out


def _bones(joints):
    """Each bone that carries skin: (joint index, start, end)."""
    J, P = md.J, joints
    up = np.array([0, 0, 1.0])
    b = [(J["pelvis"], P[J["pelvis"]] - up * 3, P[J["spine"]]),
         (J["spine"], P[J["spine"]], P[J["chest"]]),
         (J["chest"], P[J["chest"]], P[J["neck"]]),
         (J["neck"], P[J["neck"]], P[J["head"]]),
         (J["head"], P[J["head"]], P[J["head"]] + up * 8)]
    for s in "lr":
        sh, el, wr = P[J[s + "_arm"]], P[J[s + "_fore"]], P[J[s + "_hand"]]
        hip, kn, an = P[J[s + "_thigh"]], P[J[s + "_shin"]], P[J[s + "_foot"]]
        hand_dir = (wr - el) / np.linalg.norm(wr - el)
        b += [(J[s + "_arm"], sh, el), (J[s + "_fore"], el, wr), (J[s + "_hand"], wr, wr + hand_dir * 7),
              (J[s + "_thigh"], hip, kn), (J[s + "_shin"], kn, an),
              (J[s + "_foot"], an, an + np.array([6.5, 0, -3.0]))]
    return b


def _seg_dist(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / float(ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


def skin_weights(v, joints):
    """How much each vertex follows each joint (step 3), measured in the mesh's own pose."""
    J = md.J
    bones = _bones(joints)
    d = np.stack([_seg_dist(v, a, b) for _, a, b in bones], axis=1)
    y, z = v[:, 1], v[:, 2]
    arm_zone = (np.abs(y) > 9.4) & (z > -6) | (np.abs(y) > 7.0) & (z > 15)
    allow = np.ones_like(d, dtype=bool)
    for k, (j, _, _) in enumerate(bones):
        name = md.JOINTS[j][0]
        if name.startswith("l_"):
            allow[:, k] &= y > -0.6
        if name.startswith("r_"):
            allow[:, k] &= y < 0.6
        if name[2:] in ("arm", "fore", "hand"):
            allow[:, k] &= arm_zone
        if name[2:] in ("thigh", "shin", "foot"):
            allow[:, k] &= z < -1.0
    d = np.where(allow, d, 1e6)
    w = np.exp(-(d - d.min(axis=1, keepdims=True)) * 0.9)
    wj = np.zeros((len(v), md.NJ))
    for k, (j, _, _) in enumerate(bones):
        wj[:, j] += w[:, k]
    wj /= wj.sum(axis=1, keepdims=True)
    return wj


def _turn(a, b):
    """The smallest rotation (3x3) taking direction a onto direction b."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def repose(v, wj, src, dst):
    """Move each vertex from the mesh's pose to the skeleton's (step 4)."""
    J = md.J
    out = np.zeros_like(v)
    moves = {}
    for s in "lr":
        for bone, child in ((s + "_arm", s + "_fore"), (s + "_fore", s + "_hand"),
                            (s + "_thigh", s + "_shin"), (s + "_shin", s + "_foot")):
            a0, b0 = src[J[bone]], src[J[child]]
            a1, b1 = dst[J[bone]], dst[J[child]]
            R = _turn(b0 - a0, b1 - a1)
            ax = (b0 - a0) / np.linalg.norm(b0 - a0)
            k = np.linalg.norm(b1 - a1) / np.linalg.norm(b0 - a0)
            moves[J[bone]] = (a0, a1, R, ax, k)
        # hands and feet: turned like the bone above them, not stretched
        for end, par in ((s + "_hand", s + "_fore"), (s + "_foot", s + "_shin")):
            _, _, R, ax, _ = moves[J[par]]
            moves[J[end]] = (src[J[end]], dst[J[end]], R, ax, 1.0)
    for j in range(md.NJ):
        if j in moves:
            a0, a1, R, ax, k = moves[j]
            rel = v - a0
            along = (rel @ ax)[:, None] * ax
            moved = a1 + (along * k + (rel - along)) @ R.T
        else:
            moved = v                        # the torso and head stay where they are
        out += wj[:, j:j + 1] * moved
    return out


def smooth_normals(v, f):
    """Vertex normals, shared across the mesh's seams (points in the same place)."""
    key = np.round(v * 1000).astype(np.int64)
    _, grp = np.unique(key, axis=0, return_inverse=True)
    grp = grp.ravel()
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    acc = np.zeros((grp.max() + 1, 3))
    for k in range(3):
        np.add.at(acc, grp[f[:, k]], fn)
    n = acc[grp]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def build_body():
    """The Darkness's body: (verts, faces, normals, uvs, weights) in the skeleton's bind pose."""
    v, f, uv = load_mesh()
    src = md.BIND.copy()
    for name, p in _mirror(SRC).items():
        src[md.J[name]] = p
    wj = skin_weights(v, src)
    v = repose(v, wj, src, md.BIND)
    return v, f, smooth_normals(v, f), uv, wj


def build_eyes(body_v):
    """Two filled almonds standing just proud of the eye sockets, following the head."""
    head = body_v[body_v[:, 2] > 24]
    centre = head[np.abs(head[:, 1]) < 0.8]
    nose = centre[np.argmax(centre[:, 0])]
    z = nose[2] + EYE_RAISE
    verts, faces, nrm, uvs = [], [], [], []
    cols = 16
    for side in (1, -1):
        y = side * EYE_SEP / 2
        near = head[(np.abs(head[:, 1] - y) < 1.4) & (np.abs(head[:, 2] - z) < 1.4) & (head[:, 0] > 0)]
        x = (near[:, 0].max() if len(near) else nose[0] - 1.0) + EYE_PROUD
        base = len(verts)
        verts.append((x + 0.25, y, z))
        nrm.append((1, 0, 0))
        uvs.append((0.5, 0.5))
        tilt = math.radians(8)               # the outer corner lifted a little
        for i in range(cols):
            u = 2 * math.pi * i / cols
            ex = math.cos(u)
            ey = math.sin(u) * (0.5 + 0.5 * (1 - ex * ex))
            oy, oz = ex * EYE_W / 2, ey * EYE_H / 2
            ry = oy * math.cos(tilt) - oz * math.sin(tilt)
            rz = oy * math.sin(tilt) + oz * math.cos(tilt)
            verts.append((x, y + side * ry, z + rz))
            nrm.append((1, 0, 0))
            uvs.append((0.5 + ex * 0.5, 0.5 + ey * 0.5))
        for i in range(cols):
            faces.append((base, base + 1 + i, base + 1 + (i + 1) % cols))
    verts = np.array(verts, dtype=np.float64)
    wj = np.zeros((len(verts), md.NJ))
    wj[:, md.J["head"]] = 1.0
    return verts, np.array(faces), np.array(nrm, dtype=np.float64), np.array(uvs, dtype=np.float64), wj
