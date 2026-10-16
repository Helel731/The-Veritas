#!/usr/bin/env python3
## The Veritas - Huginn, the Dark Crow: the official companion of The Darkness.
#
# A medium raven of dark feathers with glowing crimson eyes. He perches on the left upper edge
# of the throne and watches: the game code (veritas/qcsrc/darkness.qc) sets him there while The
# Darkness is seated, makes him vanish in a puff of mist when The Darkness stands, flies or
# levitates, and brings him back when The Darkness sits again. Every minute and a half he beats
# his wings once.
#
# Writes models/darkness/huginn.iqm:
#   anims: 0 perch   sitting still, turning his head: watching The Darkness, then out into
#                    space, looking around
#          1 flap    one slow beat of the wings, then folded again
#
# This tool reuses the model pipeline of make_darkness.py (the shape maths, the skeleton
# solver and the IQM writer), with Huginn's own skeleton. Units: Quake units, 32 = 1 metre.
# He is built facing +X (his beak points the way the throne faces), Z up, +Y his left.
#
# usage: make_huginn.py <veritas game folder>

import os
import sys
import math
import numpy as np
from skimage.measure import marching_cubes

import make_darkness as md


# ------------------------------------------------------------------ the skeleton
# (name, parent, position in the bind pose). Parents come before their children. The root is
# named "root" so the solver adds the body's drift (T_root) to it, as it does for The Darkness.
HJOINTS = [
    ("root",   -1, (0.0,  0.0,  8.0)),     # the body's centre: where he sits and bobs
    ("tail",    0, (-8.0, 0.0,  8.2)),     # the fan of tail feathers behind him
    ("chest",   0, (3.2,  0.0,  9.2)),     # the breast
    ("neck",    2, (5.2,  0.0, 10.8)),
    ("head",    3, (7.0,  0.0, 12.8)),     # the head turns to look about
    ("beak",    4, (8.6,  0.0, 12.6)),     # the heavy beak
    ("l_wing",  2, (1.0,  3.2, 10.0)),     # the folded left wing (+Y is his left)
    ("r_wing",  2, (1.0, -3.2, 10.0)),
    ("l_leg",   0, (1.0,  1.8,  4.0)),     # the legs gripping the stone
    ("r_leg",   0, (1.0, -1.8,  4.0)),
]
HNAMES = [j[0] for j in HJOINTS]
HJ = {n: i for i, n in enumerate(HNAMES)}
HNJ = len(HJOINTS)
HBIND = np.array([j[2] for j in HJOINTS], dtype=np.float64)
HPARENT = [j[1] for j in HJOINTS]
HLOCAL = np.array([HBIND[i] - (HBIND[HPARENT[i]] if HPARENT[i] >= 0 else 0) for i in range(HNJ)])


def use_huginn_skeleton():
    """Point make_darkness's solver and IQM writer at Huginn's skeleton."""
    md.JOINTS = HJOINTS
    md.LOCAL_OFS = HLOCAL
    md.PARENT = HPARENT
    md.BIND = HBIND
    md.J = HJ
    md.NJ = HNJ


# ------------------------------------------------------------------ the body's shape
def body_parts():
    """(distance function, joint) for every part of Huginn, in the bind pose."""
    e = md.sd_ellipsoid
    c = md.sd_round_cone
    parts = [
        (lambda p: e(p, (-0.5, 0.0, 8.0), (8.5, 5.2, 5.4)), "root"),     # the body
        (lambda p: e(p, (4.0, 0.0, 9.4), (4.6, 4.6, 5.0)), "chest"),      # the breast
        (lambda p: c(p, (4.8, 0.0, 10.6), (6.9, 0.0, 12.7), 2.3, 1.9), "neck"),
        (lambda p: e(p, (7.1, 0.0, 12.9), (2.9, 2.6, 2.9)), "head"),      # the head
        (lambda p: c(p, (8.2, 0.0, 12.9), (12.2, 0.0, 12.2), 1.35, 0.18), "beak"),   # upper beak
        (lambda p: c(p, (8.2, 0.0, 12.1), (11.6, 0.0, 12.0), 0.95, 0.16), "beak"),   # lower beak
        (lambda p: e(p, (-10.0, 0.0, 8.3), (7.5, 3.6, 1.3)), "tail"),     # the flat tail fan
        # the folded wings: a flattened blade lying along each side, swept back
        (lambda p: e(p, (-1.5, 3.7, 9.6), (7.4, 1.35, 4.2)), "l_wing"),
        (lambda p: e(p, (-1.5, -3.7, 9.6), (7.4, 1.35, 4.2)), "r_wing"),
        # the legs
        (lambda p: c(p, (1.2, 1.8, 5.2), (1.2, 1.8, 0.4), 0.9, 0.55), "l_leg"),
        (lambda p: c(p, (1.2, -1.8, 5.2), (1.2, -1.8, 0.4), 0.9, 0.55), "r_leg"),
    ]
    return parts


def build_body(step=0.6):
    parts = body_parts()
    lo = np.array([-18.0, -8.0, -1.0])
    hi = np.array([13.0, 8.0, 18.0])
    n = np.ceil((hi - lo) / step).astype(int) + 1
    gx, gy, gz = [lo[i] + np.arange(n[i]) * step for i in range(3)]
    pts = np.stack(np.meshgrid(gx, gy, gz, indexing="ij"), axis=-1)
    field = None
    for f, _ in parts:
        d = f(pts)
        field = d if field is None else md.smin(field, d, 1.4)
    verts, faces, nrm, _ = marching_cubes(field, level=0.0, spacing=(step, step, step))
    verts = verts + lo
    nrm = -nrm                                   # marching_cubes points inward; we want outward

    # skin each vertex to the nearest part's joint
    dists = np.stack([f(verts) for f, _ in parts], axis=-1)
    joint_of_part = np.array([HJ[j] for _, j in parts])
    nearest = joint_of_part[np.argmin(dists, axis=-1)]
    wj = np.zeros((len(verts), HNJ))
    wj[np.arange(len(verts)), nearest] = 1.0

    uv = np.stack([verts[:, 0] / 32.0 + 0.5, -verts[:, 2] / 32.0], axis=-1)
    return verts, faces.astype(np.int64), nrm, uv, wj


def build_eyes():
    """Two small round patches on the sides of the head; the shader draws the crimson glow."""
    head_c = np.array([7.1, 0.0, 12.9])
    head_r = np.array([2.9, 2.6, 2.9])
    verts, faces, nrm, uv = [], [], [], []
    nu, nv = 8, 8
    for s in (1, -1):
        cx, cy, cz = 8.1, 1.9 * s, 13.6           # forward and to the side of the head
        hw = 1.15
        base = len(verts)
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                p = np.array([cx + (u - 0.5) * 2 * hw, cy + s * (v - 0.5) * 0.4, cz + (v - 0.5) * 2 * hw])
                q = (p - head_c) / head_r
                q = q / np.linalg.norm(q)
                nml = q / head_r
                nml = nml / np.linalg.norm(nml)
                verts.append(head_c + q * head_r + nml * 0.2)
                nrm.append(nml)
                uv.append((u, 1 - v))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i
                faces += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
    verts = np.array(verts)
    wj = np.zeros((len(verts), HNJ))
    wj[:, HJ["head"]] = 1.0
    return verts, np.array(faces), np.array(nrm), np.array(uv, dtype=np.float64), wj


# ------------------------------------------------------------------ poses
def hrot(yaw=0.0, pitch=0.0, roll=0.0):
    """A joint's turn in degrees: yaw about up (Z), pitch about side (Y), roll about forward (X)."""
    q = md.q_mul(md.q_axis((0, 0, 1), yaw), md.q_mul(md.q_axis((0, 1, 0), pitch), md.q_axis((1, 0, 0), roll)))
    return q


def hpose(**kw):
    return md.pose(**kw)


def perch(t):
    """Sitting still, turning his head: he watches The Darkness (to his right), then out into
    space (ahead and left), and scans around. A slow breath lifts him a little."""
    keys = [
        (0.00, dict(head=hrot(yaw=0, pitch=-2), neck=hrot(yaw=0))),                 # looking out
        (0.14, dict(head=hrot(yaw=-34, pitch=4), neck=hrot(yaw=-12))),              # toward The Darkness
        (0.34, dict(head=hrot(yaw=-28, pitch=6), neck=hrot(yaw=-10))),              # watching him
        (0.40, dict(head=hrot(yaw=-30, pitch=6, roll=10), neck=hrot(yaw=-10))),     # a quick tilt
        (0.52, dict(head=hrot(yaw=24, pitch=-6), neck=hrot(yaw=10))),               # out into space
        (0.66, dict(head=hrot(yaw=42, pitch=2), neck=hrot(yaw=16))),                # scanning
        (0.80, dict(head=hrot(yaw=-8, pitch=0), neck=hrot(yaw=-4))),                # scanning back
        (1.00, dict(head=hrot(yaw=0, pitch=-2), neck=hrot(yaw=0))),                 # back to the start
    ]
    # build the two keyframes either side of t and blend them
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            f = md.ease((t - t0) / (t1 - t0))
            p = {}
            for k in set(a) | set(b):
                p[k] = md.q_slerp(a.get(k, md.IDQ), b.get(k, md.IDQ), f)
            break
    else:
        p = dict(keys[-1][1])
    s = math.sin(t * 2 * math.pi)
    tail = hrot(pitch=3 * math.sin(t * 4 * math.pi))
    return hpose(T_root=[0, 0, 0.4 * s], tail=tail, **p)


def flap(t):
    """One slow beat of the wings, then folded again. He lifts a little as the wings rise."""
    keys = [
        (0.00, (0.0, 0.0, 0.0)),      # folded (roll of the left wing, lift, crouch)
        (0.22, (74.0, 2.2, -2.0)),    # wings up, body rising
        (0.44, (-10.0, 0.6, 3.0)),    # down-beat
        (0.64, (58.0, 1.6, -1.0)),    # a smaller second lift
        (0.84, (-4.0, 0.2, 1.5)),     # settling
        (1.00, (0.0, 0.0, 0.0)),      # folded again
    ]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            f = md.ease((t - t0) / (t1 - t0))
            roll = a[0] + (b[0] - a[0]) * f
            lift = a[1] + (b[1] - a[1]) * f
            crouch = a[2] + (b[2] - a[2]) * f
            break
    else:
        roll, lift, crouch = keys[-1][1]
    return hpose(
        T_root=[0, 0, lift],
        l_wing=hrot(yaw=-18, roll=roll),
        r_wing=hrot(yaw=18, roll=-roll),
        l_leg=hrot(pitch=crouch), r_leg=hrot(pitch=crouch),
        head=hrot(pitch=-4),
    )


def frames_of(fn, count):
    return [fn(i / count) for i in range(count)]


def main(game):
    use_huginn_skeleton()
    mdir = os.path.join(game, "models", "darkness")
    bv, bf, bn, buv, bw = build_body()
    ev, ef, en, euv, ew = build_eyes()
    body = ("body", "huginn/body", bv, bf, bn, buv, bw)
    eyes = ("eyes", "huginn/eyes", ev, ef, en, euv, ew)
    md.write_iqm(os.path.join(mdir, "huginn.iqm"), [body, eyes],
                 [("perch", frames_of(perch, 160), 20, True),
                  ("flap", frames_of(flap, 26), 20, False)],
                 joints_used=HNJ)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "veritas")
