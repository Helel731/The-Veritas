#!/usr/bin/env python3
"""The Veritas - The Darkness as built from the user's design sheet (kept for reference; the game
now uses the first design again, tools/make_darkness.py). make_darkness_godot.py builds the
Godot model from this version.

The Darkness is a humanoid apparition of living shadow with glowing yellow eyes: no mouth,
no ears. Its shape follows the user's official design sheet (reference/darkness_design_sheet.png):
tall and lean, broad shoulders, narrow waist, a small head with a pointed chin and a crown of
flame-like wisps, very long arms with long clawed fingers, legs fusing below the knees into
one column of mist that trails away, and wisps of shadow curling off it everywhere. It
watches the Lux Arena from a throne of dark stone, floating in space outside the dome. This
tool builds everything the game needs for it:

  models/darkness/darkness_seated.iqm   The Darkness sitting on its throne (one model, so the
                                        throne moves with it)
                                          anims: 0 sit        sitting still, watching
                                                 1 sit_float  levitating with the throne
  models/darkness/darkness.iqm          The Darkness alone
                                          anims: 0 hover      standing upright in the air
                                                 1 fly        flying, superman pose
                                                 2 stand_up   rising from the throne
                                                 3 sit_down   settling back onto it
  models/darkness/throne.iqm            the empty throne, left floating while The Darkness
                                        is up and about
                                          anims: 0 float
  textures/darkness/throne_stone.png    dark stone for the throne (a placeholder: the throne
                                        will be rebuilt from the user's own design)
  textures/darkness/mist_puff.png       one soft puff of mist, for the particles

How it is built:
  - a skeleton of 19 joints (the throne, the body's root, pelvis, spine, chest, neck, head,
    and three joints in each arm and each leg);
  - the body is one smooth surface: rounded limbs, chest, hips and an egg-shaped head are
    melted together (a "signed distance field") and turned into triangles (marching cubes);
    every point of the surface follows the joints closest to it, with soft blending where
    limbs meet, so elbows and knees bend smoothly;
  - the clawed fingers are tubes that curl towards the palm and end in sharp points;
  - the wisps are crossed ribbons along curling paths, rooted on the body's surface;
  - the eyes are two small curved patches lying on the face; the shader draws the glowing
    slanted eyes and their halo on them;
  - each animation is a list of poses (joint rotations), blended smoothly in time.
The storm itself - the churning shadow, the flowing strands, the lightning flickering inside,
the writhing wisps - is drawn by the shaders (glsl/darkness_mist.glsl, darkness_wisps.glsl)
and the particles (particles/darkness.cfg).

Units: Quake units, 32 = 1 metre. The Darkness stands 2.4 m tall (77 units); the throne is
3.3 m tall. X is forwards, Y is to the left, Z is up. The model's origin is the player's.

Needs: numpy, Pillow, scikit-image (pip install numpy pillow scikit-image).
usage: make_darkness.py <veritas game folder>
"""
import math
import os
import struct
import sys

import numpy as np
from PIL import Image
from skimage.measure import marching_cubes

# ------------------------------------------------------------------ the skeleton
# (name, parent, position in the bind pose). The bind pose is upright with the arms
# hanging a little away from the body. Parents always come before their children.
JOINTS = [
    ("throne", -1, (0.0, 0.0, 0.0)),     # the throne (and everything on it)
    ("root", 0, (0.0, 0.0, 0.0)),        # the whole body: where it floats, how it leans
    ("pelvis", 1, (0.0, 0.0, 2.0)),
    ("spine", 2, (0.0, 0.0, 9.0)),
    ("chest", 3, (0.0, 0.0, 17.0)),
    ("neck", 4, (0.0, 0.0, 25.5)),
    ("head", 5, (0.0, 0.0, 29.0)),
    ("l_arm", 4, (0.0, 7.8, 24.0)),      # shoulder
    ("l_fore", 7, (-0.4, 11.2, 11.0)),   # elbow
    ("l_hand", 8, (0.2, 12.4, -1.5)),    # wrist
    ("r_arm", 4, (0.0, -7.8, 24.0)),
    ("r_fore", 10, (-0.4, -11.2, 11.0)),
    ("r_hand", 11, (0.2, -12.4, -1.5)),
    ("l_thigh", 2, (0.0, 3.6, 0.5)),     # hip
    ("l_shin", 13, (0.3, 3.0, -14.0)),   # knee
    ("l_foot", 14, (0.0, 1.8, -30.0)),   # where the legs dissolve into the trailing mist
    ("r_thigh", 2, (0.0, -3.6, 0.5)),
    ("r_shin", 16, (0.3, -3.0, -14.0)),
    ("r_foot", 17, (0.0, -1.8, -30.0)),
]
J = {name: i for i, (name, _, _) in enumerate(JOINTS)}
NJ = len(JOINTS)
BIND = np.array([p for _, _, p in JOINTS], dtype=np.float64)
PARENT = [p for _, p, _ in JOINTS]
LOCAL_OFS = np.array([BIND[i] - (BIND[PARENT[i]] if PARENT[i] >= 0 else 0) for i in range(NJ)])


# ------------------------------------------------------------------ quaternions (x, y, z, w)
def q_axis(axis, deg):
    a = np.radians(deg) * 0.5
    ax = np.asarray(axis, dtype=np.float64)
    ax = ax / np.linalg.norm(ax)
    return np.array([*(ax * math.sin(a)), math.cos(a)])


def q_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz])


def q_rot(q, v):
    u = q[:3]
    w = q[3]
    v = np.asarray(v, dtype=np.float64)
    return v + 2.0 * np.cross(u, np.cross(u, v) + w * v)


def q_slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0:
        b = -b
        d = -d
    if d > 0.9995:
        r = a + (b - a) * t
        return r / np.linalg.norm(r)
    th = math.acos(d)
    return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)


IDQ = np.array([0.0, 0.0, 0.0, 1.0])


def rot(fwd=0.0, out=0.0, twist=0.0, side=1):
    """A joint's turn, in plain terms (degrees):
      fwd   swings a hanging limb forwards (for the spine and head: leans/nods forwards)
      out   swings it out to the side, away from the body (side = 1 left, -1 right)
      twist turns it about the vertical (for the head: looks to its left)"""
    q = q_axis((0, 0, 1), twist)
    q = q_mul(q_axis((1, 0, 0), out * side), q)
    q = q_mul(q_axis((0, 1, 0), fwd), q)
    return q


def limb(fwd=0.0, out=0.0, twist=0.0, side=1):
    # a limb hangs down, so swinging it forwards is a turn about Y the other way
    return rot(-fwd, out, twist, side)


# ------------------------------------------------------------------ poses
# A pose is {joint: quaternion} plus "T_root" / "T_throne" (translations of those joints).
def pose(**kw):
    p = {"T_root": np.zeros(3), "T_throne": np.zeros(3)}
    for k, v in kw.items():
        p[k] = np.asarray(v, dtype=np.float64)
    return p


SEAT_T = np.array([-4.5, 0.0, -7.0])     # where the body sits on the throne
STAND_FROM_SEAT = np.array([22.0, 0.0, 16.0])   # standing up moves the player this far


def seated(head_twist=0.0, breathe=0.0):
    return pose(
        T_root=SEAT_T,
        pelvis=rot(-2),
        spine=rot(-3 + breathe * 0.6),
        chest=rot(-1 - breathe),
        neck=rot(8),
        head=rot(7, twist=head_twist),
        l_arm=limb(30, 4, side=1), l_fore=limb(58, -2, side=1), l_hand=limb(-30, side=1),
        r_arm=limb(30, 4, side=-1), r_fore=limb(58, -2, side=-1), r_hand=limb(-30, side=-1),
        l_thigh=limb(88, 4, side=1), l_shin=limb(-86, side=1), l_foot=limb(62, side=1),
        r_thigh=limb(88, 4, side=-1), r_shin=limb(-86, side=-1), r_foot=limb(62, side=-1),
    )


def hover(t=0.0):
    s = math.sin(t * 2 * math.pi)
    c = math.cos(t * 2 * math.pi)
    return pose(
        T_root=[0, 0, 1.6 * s],
        pelvis=rot(2 * c),
        spine=rot(1.5 * s),
        chest=rot(2 - 1.5 * s),
        neck=rot(4),
        head=rot(6 + 1.5 * c),
        l_arm=limb(6 + 3 * s, 2 + 1.5 * c, side=1), l_fore=limb(18 + 4 * s, side=1), l_hand=limb(10, side=1),
        r_arm=limb(6 - 3 * s, 2 + 1.5 * c, side=-1), r_fore=limb(18 - 4 * s, side=-1), r_hand=limb(10, side=-1),
        l_thigh=limb(6 + 2 * s, 1, side=1), l_shin=limb(-8 - 2 * s, side=1), l_foot=rot(-4 + 3 * c),
        r_thigh=limb(6 + 2 * s, 1, side=-1), r_shin=limb(-8 - 2 * s, side=-1), r_foot=rot(-4 + 3 * c),
    )


def fly(t=0.0):
    s = math.sin(t * 2 * math.pi)
    s2 = math.sin(t * 4 * math.pi)
    return pose(
        T_root=[0, 0, 1.2 * s],
        root=q_mul(q_axis((1, 0, 0), 2.5 * s), rot(82)),     # lying forwards, along the flight
        spine=rot(-6),
        chest=rot(-4),
        neck=rot(-28),                                        # head up, looking ahead
        head=rot(-14),
        r_arm=limb(172, -6, side=-1), r_fore=limb(4, side=-1), r_hand=limb(-6, side=-1),   # fist ahead
        l_arm=limb(-12, 6 + 2 * s, side=1), l_fore=limb(10, side=1), l_hand=limb(8, side=1),  # along the side
        l_thigh=limb(-6 + 2 * s2, 1, side=1), l_shin=limb(-6, side=1), l_foot=rot(-6 + 6 * s2),
        r_thigh=limb(-6 + 2 * s2, 1, side=-1), r_shin=limb(-6, side=-1), r_foot=rot(-6 + 6 * s2),
    )


def seated_throne(t):
    """The throne's own drift while levitating: a slow bob and roll."""
    s = math.sin(t * 2 * math.pi)
    c = math.cos(t * 2 * math.pi)
    return np.array([0, 0, 3.0 * s]), q_mul(q_axis((1, 0, 0), 1.6 * c), q_axis((0, 1, 0), 1.0 * s))


def mix(a, b, t):
    out = {}
    for k in set(a) | set(b):
        if k.startswith("T_"):
            out[k] = a.get(k, np.zeros(3)) * (1 - t) + b.get(k, np.zeros(3)) * t
        else:
            out[k] = q_slerp(a.get(k, IDQ), b.get(k, IDQ), t)
    return out


def ease(t):
    return t * t * (3 - 2 * t)


def stand_keys():
    """Rising from the throne, in the standing model's frame (the player has moved up and
    forwards by STAND_FROM_SEAT, so the seated body starts behind and below the origin)."""
    k0 = seated()
    k0["T_root"] = SEAT_T - STAND_FROM_SEAT
    k1 = seated()                                     # leaning forwards, hands pushing down
    k1["T_root"] = SEAT_T - STAND_FROM_SEAT + np.array([3.0, 0, 1.0])
    k1["spine"] = rot(18)
    k1["chest"] = rot(12)
    k1["neck"] = rot(0)
    k1["head"] = rot(-6)
    k1["l_fore"] = limb(55, side=1)
    k1["r_fore"] = limb(55, side=-1)
    k2 = hover(0.0)                                   # rising, knees still bent
    k2["T_root"] = np.array([-6.0, 0, -5.0])
    k2["spine"] = rot(8)
    k2["chest"] = rot(4)
    k2["l_thigh"] = limb(45, 4, side=1)
    k2["r_thigh"] = limb(40, 4, side=-1)
    k2["l_shin"] = limb(-50, side=1)
    k2["r_shin"] = limb(-46, side=-1)
    k2["l_arm"] = limb(-10, 16, side=1)
    k2["r_arm"] = limb(-10, 16, side=-1)
    k3 = hover(0.0)
    return [(0.0, k0), (0.35, k1), (0.72, k2), (1.0, k3)]


def keyed(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return mix(a, b, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]


# ------------------------------------------------------------------ forward kinematics
def solve(p):
    """World rotation and position of every joint for pose p."""
    wr = [None] * NJ
    wp = np.zeros((NJ, 3))
    loc_r = []
    loc_t = []
    for i, (name, par, _) in enumerate(JOINTS):
        lr = p.get(name, IDQ)
        lt = LOCAL_OFS[i].copy()
        if name == "root":
            lt = lt + p["T_root"]
        if name == "throne":
            lt = lt + p["T_throne"]
        loc_r.append(lr)
        loc_t.append(lt)
        if par < 0:
            wr[i] = lr
            wp[i] = lt
        else:
            wr[i] = q_mul(wr[par], lr)
            wp[i] = wp[par] + q_rot(wr[par], lt)
    return wr, wp, loc_r, loc_t


# ------------------------------------------------------------------ the body's shape
def sd_round_cone(p, a, b, ra, rb):
    """Distance to a cone with rounded ends between points a and b (radii ra, rb)."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    ba = b - a
    l2 = float(np.dot(ba, ba))
    pa = p - a
    h = np.clip((pa @ ba) / l2, 0.0, 1.0)
    d = np.linalg.norm(pa - h[..., None] * ba, axis=-1)
    return d - (ra + (rb - ra) * h)


def sd_ellipsoid(p, c, r):
    q = (p - np.asarray(c)) / np.asarray(r)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / np.asarray(r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def body_parts():
    """(distance function, joint) for every part of the body, in the bind pose. The shape
    follows the user's design sheet: a tall, lean figure with broad shoulders, a narrow waist,
    a small head with a pointed chin and a frowning brow, very long arms, and legs that fuse
    below the knees into one column of mist, flaring at the bottom."""
    P = BIND
    parts = [
        (lambda p: sd_ellipsoid(p, (0.0, 0, 1.5), (4.3, 5.4, 4.5)), "pelvis"),
        (lambda p: sd_round_cone(p, (0, 0, 3.0), (0.2, 0, 13.0), 4.0, 4.8), "spine"),
        (lambda p: sd_ellipsoid(p, (0.3, 0, 18.5), (4.6, 7.0, 6.5)), "chest"),
        (lambda p: sd_round_cone(p, (-0.3, -7.6, 23.3), (-0.3, 7.6, 23.3), 2.6, 2.6), "chest"),
        (lambda p: sd_round_cone(p, (0, 0, 24.0), (0.3, 0, 29.0), 1.8, 1.6), "neck"),
        (lambda p: sd_ellipsoid(p, (0.5, 0, 32.6), (3.5, 2.9, 4.3)), "head"),
        (lambda p: sd_round_cone(p, (0.8, 0, 31.0), (2.3, 0, 28.3), 2.2, 0.7), "head"),   # chin
        (lambda p: sd_round_cone(p, (3.5, 0, 33.0), (2.9, 2.1, 34.0), 0.75, 0.55), "head"),   # brow
        (lambda p: sd_round_cone(p, (3.5, 0, 33.0), (2.9, -2.1, 34.0), 0.75, 0.55), "head"),
    ]
    for s, side in ((1, "l"), (-1, "r")):
        sh, el, wr = P[J[side + "_arm"]], P[J[side + "_fore"]], P[J[side + "_hand"]]
        hip, kn, an = P[J[side + "_thigh"]], P[J[side + "_shin"]], P[J[side + "_foot"]]
        palm = wr + np.array([0.3, 0.4 * s, -3.3])
        base = np.array([0.0, 1.4 * s, -38.5])
        parts += [
            (lambda p, a=sh, b=el: sd_round_cone(p, a, b, 2.4, 1.9), side + "_arm"),
            (lambda p, a=el, b=wr: sd_round_cone(p, a, b, 1.9, 1.35), side + "_fore"),
            (lambda p, a=wr, b=palm: sd_round_cone(p, a, b, 1.3, 1.05), side + "_hand"),
            (lambda p, a=hip, b=kn: sd_round_cone(p, a, b, 3.8, 2.8), side + "_thigh"),
            (lambda p, a=kn, b=an: sd_round_cone(p, a, b, 2.8, 3.1), side + "_shin"),
            (lambda p, a=an, b=base: sd_round_cone(p, a, b, 3.1, 4.6), side + "_foot"),
        ]
    return parts


def body_field(p):
    """The body's signed distance at points p (negative inside), as used to build it."""
    out = None
    for f, _ in body_parts():
        d = f(p)
        out = d if out is None else smin(out, d, 2.0)
    return out


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def build_body(step=0.6):
    parts = body_parts()
    lo = np.array([-9.0, -19.0, -45.0])
    hi = np.array([10.0, 19.0, 39.0])
    n = np.ceil((hi - lo) / step).astype(int) + 1
    gx, gy, gz = [lo[i] + np.arange(n[i]) * step for i in range(3)]
    pts = np.stack(np.meshgrid(gx, gy, gz, indexing="ij"), axis=-1)
    field = None
    for f, _ in parts:
        d = f(pts)
        field = d if field is None else smin(field, d, 2.0)
    verts, faces, _, _ = marching_cubes(field, level=0.0, spacing=(step, step, step))
    verts = verts + lo

    # normals: the direction the field grows in (outwards), measured at each vertex
    def fld(p):
        out = None
        for f, _ in parts:
            d = f(p)
            out = d if out is None else smin(out, d, 2.0)
        return out
    e = 0.05
    nrm = np.stack([fld(verts + np.array(o)) - fld(verts - np.array(o))
                    for o in ((e, 0, 0), (0, e, 0), (0, 0, e))], axis=-1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-9)

    # which joints each vertex follows: the parts nearest to it, softly
    dists = np.stack([f(verts) for f, _ in parts], axis=-1)
    joint_of_part = np.array([J[j] for _, j in parts])
    w = np.exp(-(dists - dists.min(axis=-1, keepdims=True)) * 1.4)
    wj = np.zeros((len(verts), NJ))
    for k in range(len(parts)):
        wj[:, joint_of_part[k]] += w[:, k]
    return verts, faces, nrm, wj


def top4(wj):
    if wj.shape[1] < 4:                               # fewer than four joints: pad
        wj = np.concatenate([wj, np.zeros((len(wj), 4 - wj.shape[1]))], axis=1)
    idx = np.argsort(-wj, axis=1, kind="stable")[:, :4]
    ww = np.take_along_axis(wj, idx, axis=1)
    ww = ww / ww.sum(axis=1, keepdims=True)
    wb = np.round(ww * 255).astype(int)
    wb[:, 0] += 255 - wb.sum(axis=1)                  # the weights must add up to 255
    return idx.astype(np.uint8), np.clip(wb, 0, 255).astype(np.uint8)


def build_eyes():
    """The two eyes: small curved patches lying on the face (a grid wrapped onto the head's
    egg shape, a quarter of a unit above its surface), so they follow the face and disappear
    behind it when seen from the side or behind. The shader draws the glowing, slanted eyes
    and their halo on them."""
    head_c = np.array([0.5, 0.0, 32.6])
    head_r = np.array([3.5, 2.9, 4.3])
    verts, faces, nrm, uv = [], [], [], []
    nu, nv = 12, 6
    for s in (1, -1):
        cx, cy, cz = 3.9, 1.3 * s, 32.9
        hw, hh = 1.6, 0.9
        base = len(verts)
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                p = np.array([cx, cy + s * (u - 0.5) * 2 * hw, cz + (v - 0.5) * 2 * hh])
                # wrap onto the head: move along the line from the head's centre
                q = (p - head_c) / head_r
                q = q / np.linalg.norm(q)
                n = q / head_r
                n = n / np.linalg.norm(n)
                verts.append(head_c + q * head_r)
                nrm.append(n)
                uv.append((u, 1 - v))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i
                faces += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
    verts = np.array(verts)
    nrm = np.array(nrm)
    # the brow and the soft blending of the head's parts push the face out a little: move
    # every point of the eyes out until it sits just above the real surface of the body
    for _ in range(80):
        inside = body_field(verts) < 0.3
        if not inside.any():
            break
        verts[inside] += nrm[inside] * 0.05
    wj = np.zeros((len(verts), NJ))
    wj[:, J["head"]] = 1.0
    return verts, np.array(faces), nrm, np.array(uv, dtype=np.float64), wj


def tube(path, radii, sides=6):
    """A tube along a list of points, its radius changing along the way (0 = a sharp point)."""
    path = np.asarray(path, dtype=np.float64)
    n = len(path)
    verts, nrms, faces, uv = [], [], [], []
    ref = np.array([0.0, 0.0, 1.0])
    for i in range(n):
        t = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        if abs(np.dot(t, ref)) > 0.9:
            ref = np.array([1.0, 0.0, 0.0])
        a = np.cross(t, ref)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            d = a * math.cos(ang) + b * math.sin(ang)
            verts.append(path[i] + d * radii[i])
            nrms.append(d)
            uv.append((k / sides, i / (n - 1)))
    for i in range(n - 1):
        for k in range(sides):
            a0 = i * sides + k
            a1 = i * sides + (k + 1) % sides
            faces += [(a0, a1, a1 + sides), (a0, a1 + sides, a0 + sides)]
    return np.array(verts), np.array(faces), np.array(nrms), np.array(uv)


def build_claws(sides=6, steps=8):
    """Long clawed fingers: four fingers and a thumb on each hand, curling towards the palm and
    ending in sharp points (the hands hang with the palms facing the thighs)."""
    pieces = []
    for s, side in ((1, "l"), (-1, "r")):
        wr = BIND[J[side + "_hand"]]
        palm = wr + np.array([0.3, 0.4 * s, -3.3])
        inward = np.array([0.0, -s, 0.0])
        fingers = [(-0.95, 0.85), (-0.32, 1.0), (0.32, 1.05), (0.95, 0.9)]
        for dx, ln in fingers:
            p0 = palm + np.array([dx * 0.9, 0.0, 0.4])
            pts, rad = [], []
            for i in range(steps + 1):
                t = i / steps
                curl = t ** 2 * 1.9                       # bending towards the palm
                p = p0 + np.array([dx * 0.7 * t, 0, 0]) + np.array([0, 0, -1]) * 7.2 * ln * t + inward * curl
                pts.append(p)
                rad.append(0.42 * (1 - t) ** 0.6 + 0.02)
            pieces.append((pts, rad, J[side + "_hand"]))
        t0 = wr + np.array([1.2, -0.1 * s, -1.6])            # the thumb, forwards and down
        pts = [t0 + np.array([0.9 * t, -0.5 * s * t * t, -3.6 * t]) for t in np.linspace(0, 1, steps - 1)]
        rad = [0.45 * (1 - t) ** 0.6 + 0.02 for t in np.linspace(0, 1, steps - 1)]
        pieces.append((pts, rad, J[side + "_hand"]))
    V, F, N, U, W = [], [], [], [], []
    base = 0
    for pts, rad, j in pieces:
        v, f, n, u = tube(pts, rad, sides)
        w = np.zeros((len(v), NJ))
        w[:, j] = 1.0
        V.append(v); F.append(f + base); N.append(n); U.append(u); W.append(w)
        base += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(U), np.concatenate(W)


def build_tendrils(bv, bn, bw, seed=31, density=1.0, segs=10):
    """Wisps of shadow curling off the body like smoke or dark flame, as on the design sheet:
    a crown of flame-like wisps on the head, wisps off the shoulders, arms and sides, and a
    skirt of long trailing wisps where the legs dissolve. Each wisp is two crossed ribbons
    along a curling path; the shader frays them and makes them writhe in the storm."""
    rng = np.random.default_rng(seed)
    up = np.array([0.0, 0.0, 1.0])
    dom = np.argmax(bw, axis=1)
    y, z = bv[:, 1], bv[:, 2]
    regions = [
        # (which vertices, how many, lift, length range, curl range, width)
        ((z > 34.0), 16, 2.2, (4.0, 9.0), (0.25, 0.7), 1.0),                    # the crown
        ((np.abs(y) > 5.5) & (z > 19.0) & (z < 27.0), 16, 0.9, (3.5, 8.0), (0.5, 1.1), 0.9),   # shoulders
        (np.isin(dom, [J["l_arm"], J["r_arm"], J["l_fore"], J["r_fore"]]) & (np.abs(y) > 9.0), 16, 0.4, (2.5, 6.0), (0.6, 1.3), 0.7),
        ((np.abs(y) > 3.0) & (z > 0.0) & (z < 17.0), 10, 0.5, (2.5, 6.0), (0.5, 1.2), 0.7),  # sides
        ((z > -28.0) & (z < -8.0), 14, 0.2, (3.0, 7.0), (0.6, 1.4), 0.8),       # legs
        ((z < -32.0), 22, -0.5, (5.0, 11.0), (0.6, 1.5), 1.2),                  # the trailing base
    ]
    V, F, N, U, W = [], [], [], [], []
    base = 0
    for mask, count, lift, (l0, l1), (c0, c1), width in regions:
        idx = np.nonzero(mask)[0]
        if len(idx) == 0:
            continue
        count = int(round(count * density))
        for r in rng.choice(idx, size=min(count, len(idx)), replace=False):
            root = bv[r] - bn[r] * 0.3
            d = bn[r] + up * lift + rng.normal(0, 0.25, 3)
            d /= np.linalg.norm(d)
            e = np.cross(d, rng.normal(0, 1, 3))
            e /= np.linalg.norm(e)
            f = np.cross(d, e)
            L = rng.uniform(l0, l1)
            curl = rng.uniform(c0, c1) * rng.choice([-1, 1])
            pts = []
            for i in range(segs + 1):
                t = i / segs
                ph = curl * 2 * math.pi * t * t
                rad = L * 0.22 * t
                pts.append(root + d * L * t + (e * (math.cos(ph) - 1) + f * math.sin(ph)) * rad)
            pts = np.array(pts)
            for k in range(2):                            # two crossed ribbons
                verts, uvs, nrms = [], [], []
                for i in range(segs + 1):
                    t = i / segs
                    tg = pts[min(i + 1, segs)] - pts[max(i - 1, 0)]
                    tg /= np.linalg.norm(tg)
                    side = np.cross(tg, e if k == 0 else f)
                    side /= max(np.linalg.norm(side), 1e-6)
                    w = width * (0.25 + 0.75 * math.sin(math.pi * min(t * 1.6, 1.0) * 0.5 + 0.4)) * (1 - t) ** 0.8 + 0.05
                    for sgn, u in ((-1, 0.0), (1, 1.0)):
                        verts.append(pts[i] + side * w * sgn)
                        uvs.append((u, t))
                        nrms.append(np.cross(tg, side))
                faces = []
                for i in range(segs):
                    a0 = 2 * i
                    faces += [(a0, a0 + 1, a0 + 3), (a0, a0 + 3, a0 + 2)]
                wt = np.tile(bw[r], (len(verts), 1))
                V.append(np.array(verts)); F.append(np.array(faces) + base); N.append(np.array(nrms))
                U.append(np.array(uvs)); W.append(wt)
                base += len(verts)
    return np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(U), np.concatenate(W)


# ------------------------------------------------------------------ the throne (placeholder)
class Mesh:
    def __init__(self):
        self.v, self.n, self.uv, self.f = [], [], [], []

    def quad(self, a, b, c, d, nrm, tile=48.0):
        """A flat four-sided face a-b-c-d; texture coordinates follow the face's own plane."""
        nrm = np.asarray(nrm, dtype=np.float64)
        nrm = nrm / np.linalg.norm(nrm)
        ax = np.abs(nrm)
        base = len(self.v)
        for p in (a, b, c, d):
            p = np.asarray(p, dtype=np.float64)
            if ax[2] >= ax[0] and ax[2] >= ax[1]:
                u, v = p[0], p[1]
            elif ax[0] >= ax[1]:
                u, v = p[1], p[2]
            else:
                u, v = p[0], p[2]
            self.v.append(p)
            self.n.append(nrm)
            self.uv.append((u / tile, -v / tile))
        self.f += [(base, base + 1, base + 2), (base, base + 2, base + 3)]

    def tri(self, a, b, c):
        a, b, c = (np.asarray(x, dtype=np.float64) for x in (a, b, c))
        nrm = np.cross(b - a, c - a)
        self.quad(a, b, c, c, nrm)

    def box(self, x0, x1, y0, y1, z0, z1):
        P = lambda x, y, z: (x, y, z)
        self.quad(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1), (1, 0, 0))
        self.quad(P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), (-1, 0, 0))
        self.quad(P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), (0, 1, 0))
        self.quad(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1), (0, -1, 0))
        self.quad(P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1), (0, 0, 1))
        self.quad(P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0), (0, 0, -1))

    def pyramid(self, x0, x1, y0, y1, z0, top):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        apex = (cx, cy, top)
        c = [(x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z0)]
        for i in range(4):
            self.tri(c[i], c[(i + 1) % 4], apex)

    def gable(self, x0, x1, y0, y1, z0, top):
        """A pointed (gothic) top on a slab running across Y."""
        cy = (y0 + y1) / 2
        for x, sgn in ((x1, 1), (x0, -1)):
            a, b, c = (x, y0, z0), (x, y1, z0), (x, cy, top)
            if sgn > 0:
                self.tri(a, b, c)
            else:
                self.tri(b, a, c)
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, cy, top), (x0, cy, top), (0, -(top - z0), (cy - y0)))
        self.quad((x1, y1, z0), (x0, y1, z0), (x0, cy, top), (x1, cy, top), (0, (top - z0), (cy - y0)))


def build_throne():
    m = Mesh()
    m.box(-22, 22, -24, 24, -36, -30)        # lower plinth
    m.box(-18, 20, -20, 20, -30, -26)        # upper step (the feet rest on it)
    m.box(-13, 12, -14.5, 14.5, -26, -16)    # the seat's block
    m.box(-13, 14, -15, 15, -16, -12.5)      # the seat slab (the front lip overhangs)
    m.box(-17, -12, -15.5, 15.5, -12.5, 46)  # the back
    m.gable(-17, -12, -15.5, 15.5, 46, 62)   # its pointed top
    m.box(-16, -13, -2, 2, 58, 74)           # a spike rising from the point
    m.pyramid(-16, -13, -2, 2, 74, 82)
    for s in (1, -1):
        y0, y1 = (15.5, 20.5) if s > 0 else (-20.5, -15.5)
        m.box(-18.5, -10.5, y0, y1, -26, 54)          # side pillars of the back
        m.pyramid(-18.5, -10.5, y0, y1, 54, 66)
        a0, a1 = (11.5, 18.0) if s > 0 else (-18.0, -11.5)
        m.box(-12, 14, a0, a1, 1.0, 4.0)              # armrests
        m.box(8.5, 13.5, a0 + 0.5, a1 - 0.5, -16, 1.0)  # their front posts
        m.box(12.5, 16.5, a0 - 0.5, a1 + 0.5, -1.5, 6.5)  # knuckle-like end blocks
    v = np.array(m.v)
    wj = np.zeros((len(v), NJ))
    wj[:, J["throne"]] = 1.0
    return v, np.array(m.f), np.array(m.n), np.array(m.uv), wj


# ------------------------------------------------------------------ IQM writer
def write_iqm(path, meshes, anims, joints_used=NJ):
    """meshes: [(name, material, verts, faces, normals, uvs, weights)]
    anims: [(name, [pose, ...], fps, loop)]"""
    text = b"\0"
    tofs = {}

    def s(x):
        nonlocal text
        if x not in tofs:
            tofs[x] = len(text)
            text += x.encode() + b"\0"
        return tofs[x]

    pos, nrm, uv, bi, bw, tris, mesh_rec = [], [], [], [], [], [], []
    vbase = 0
    tbase = 0
    for name, mat, v, f, n, t, wj in meshes:
        idx, ww = top4(wj[:, :joints_used])
        pos.append(v.astype(np.float32))
        nrm.append(n.astype(np.float32))
        uv.append(t.astype(np.float32))
        bi.append(idx)
        bw.append(ww)
        tris.append((f + vbase).astype(np.uint32))
        mesh_rec.append((s(name), s(mat), vbase, len(v), tbase, len(f)))
        vbase += len(v)
        tbase += len(f)
    pos = np.concatenate(pos)
    nrm = np.concatenate(nrm)
    uv = np.concatenate(uv)
    bi = np.concatenate(bi)
    bw = np.concatenate(bw)
    tris = np.concatenate(tris)
    nv, nt = len(pos), len(tris)

    # every frame of every animation, as local joint transforms
    frames = []
    anim_rec = []
    for name, poses, fps, loop in anims:
        anim_rec.append((s(name), len(frames), len(poses), float(fps), 1 if loop else 0))
        for p in poses:
            _, _, lr, lt = solve(p)
            frames.append([(lt[j], lr[j]) for j in range(joints_used)])
    for j in range(joints_used):
        s(JOINTS[j][0])
    nf = len(frames)

    # each channel (10 per joint: position xyz, rotation xyzw, scale xyz) as 16-bit steps
    chan = np.zeros((nf, joints_used, 10))
    for fi, fr in enumerate(frames):
        for j, (t, q) in enumerate(fr):
            if q[3] < 0:
                q = -q
            chan[fi, j] = [*t, *q, 1, 1, 1]
    cmin = chan.min(axis=0)
    cmax = chan.max(axis=0)
    cscale = np.where(cmax - cmin > 1e-7, (cmax - cmin) / 65535.0, 0.0)
    q16 = np.where(cscale > 0, np.round((chan - cmin) / np.where(cscale > 0, cscale, 1)), 0)
    q16 = np.clip(q16, 0, 65535).astype(np.uint16)

    if len(text) % 4:
        text += b"\0" * (4 - len(text) % 4)

    # lay out the file
    hdr_size = 124
    off = hdr_size
    ofs_text = off; off += len(text)
    ofs_meshes = off; off += 24 * len(mesh_rec)
    ofs_va = off; off += 20 * 5
    ofs_pos = off; off += nv * 12
    ofs_uv = off; off += nv * 8
    ofs_nrm = off; off += nv * 12
    ofs_bi = off; off += nv * 4
    ofs_bw = off; off += nv * 4
    ofs_tri = off; off += nt * 12
    ofs_joints = off; off += 48 * joints_used
    ofs_poses = off; off += 88 * joints_used
    ofs_anims = off; off += 20 * len(anim_rec)
    ofs_frames = off; off += nf * joints_used * 10 * 2
    if off % 4:
        off += 4 - off % 4
    ofs_bounds = off; off += nf * 32
    size = off

    b = bytearray(size)
    struct.pack_into("<16s27I", b, 0, b"INTERQUAKEMODEL\0", 2, size, 0,
                     len(text), ofs_text,
                     len(mesh_rec), ofs_meshes,
                     5, nv, ofs_va,
                     nt, ofs_tri, 0,
                     joints_used, ofs_joints,
                     joints_used, ofs_poses,
                     len(anim_rec), ofs_anims,
                     nf, joints_used * 10, ofs_frames, ofs_bounds,
                     0, 0, 0, 0)
    b[ofs_text:ofs_text + len(text)] = text
    for i, m in enumerate(mesh_rec):
        struct.pack_into("<6I", b, ofs_meshes + 24 * i, *m)
    va = [(0, 0, 7, 3, ofs_pos), (1, 0, 7, 2, ofs_uv), (2, 0, 7, 3, ofs_nrm),
          (4, 0, 1, 4, ofs_bi), (5, 0, 1, 4, ofs_bw)]
    for i, r in enumerate(va):
        struct.pack_into("<5I", b, ofs_va + 20 * i, *r)
    b[ofs_pos:ofs_pos + nv * 12] = pos.astype("<f4").tobytes()
    b[ofs_uv:ofs_uv + nv * 8] = uv.astype("<f4").tobytes()
    b[ofs_nrm:ofs_nrm + nv * 12] = nrm.astype("<f4").tobytes()
    b[ofs_bi:ofs_bi + nv * 4] = bi.astype(np.uint8).tobytes()
    b[ofs_bw:ofs_bw + nv * 4] = bw.astype(np.uint8).tobytes()
    b[ofs_tri:ofs_tri + nt * 12] = tris.astype("<u4").tobytes()
    for j in range(joints_used):
        name, par, _ = JOINTS[j]
        struct.pack_into("<Ii10f", b, ofs_joints + 48 * j, tofs[name], par,
                         *LOCAL_OFS[j], 0, 0, 0, 1, 1, 1, 1)
        struct.pack_into("<iI20f", b, ofs_poses + 88 * j, par, 0x3FF, *cmin[j], *cscale[j])
    for i, a in enumerate(anim_rec):
        struct.pack_into("<3IfI", b, ofs_anims + 20 * i, *a)
    b[ofs_frames:ofs_frames + q16.size * 2] = q16.astype("<u2").tobytes()
    for fi in range(nf):
        struct.pack_into("<8f", b, ofs_bounds + 32 * fi, -64, -64, -64, 64, 64, 96, 90, 120)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(bytes(b))
    print("wrote %s  (%d vertices, %d triangles, %d frames)" % (path, nv, nt, nf))


# ------------------------------------------------------------------ textures
def periodic_noise(n, f, octaves, rng):
    out = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = f * 2 ** o
        grid = rng.random((g, g))
        c = np.linspace(0, g, n, endpoint=False)
        i0 = np.floor(c).astype(int)
        t = c - i0
        t = t * t * (3 - 2 * t)
        i1 = (i0 + 1) % g
        a = grid[np.ix_(i0, i0)]
        b_ = grid[np.ix_(i0, i1)]
        cc = grid[np.ix_(i1, i0)]
        d = grid[np.ix_(i1, i1)]
        top = a + (b_ - a) * t[None, :]
        bot = cc + (d - cc) * t[None, :]
        out += amp * (top + (bot - top) * t[:, None])
        tot += amp
        amp *= 0.5
    return out / tot


def make_textures(game):
    rng = np.random.default_rng(4040)
    tdir = os.path.join(game, "textures", "darkness")
    os.makedirs(tdir, exist_ok=True)

    # dark basalt: near-black blue-grey, mottled, with fine pale specks and a few cracks
    n = 256
    base = periodic_noise(n, 4, 5, rng)
    fine = periodic_noise(n, 32, 2, rng)
    crack = np.abs(periodic_noise(n, 6, 4, rng) - 0.5)
    crack = np.clip(1 - crack / 0.018, 0, 1) * (periodic_noise(n, 3, 2, rng) > 0.5)
    speck = (rng.random((n, n)) > 0.993) * rng.random((n, n))
    v = 0.055 + 0.06 * base + 0.02 * fine - 0.035 * crack + 0.12 * speck
    col = np.dstack([v * 0.92, v * 0.95, v * 1.12])
    Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), "RGB").save(
        os.path.join(tdir, "throne_stone.png"))

    # a puff of mist: a soft, ragged round blob in white (the particles tint it)
    n = 64
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    rag = periodic_noise(n, 4, 3, rng)
    a = np.clip(1 - r / (0.6 + 0.4 * rag), 0, 1) ** 1.6 * (0.6 + 0.4 * periodic_noise(n, 8, 2, rng))
    rgba = np.dstack([np.full((n, n), 255), np.full((n, n), 255), np.full((n, n), 255),
                      (np.clip(a, 0, 1) * 255)]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(tdir, "mist_puff.png"))
    print("wrote throne_stone.png and mist_puff.png into", tdir)


# ------------------------------------------------------------------ everything
def frames_of(fn, count):
    return [fn(i / count) for i in range(count)]


def main(game):
    mdir = os.path.join(game, "models", "darkness")
    bv, bf, bn, bw = build_body()
    buv = np.stack([bv[:, 1] / 48.0 + 0.5, -bv[:, 2] / 48.0], axis=-1)
    wv, wf, wn, wuv, ww = build_tendrils(bv, bn, bw)
    cv, cf, cn, cuv, cw = build_claws()
    bf = np.concatenate([bf, cf + len(bv)])
    bv, bn, buv, bw = (np.concatenate(x) for x in ((bv, cv), (bn, cn), (buv, cuv), (bw, cw)))
    ev, ef, en, euv, ew = build_eyes()
    tv, tf, tn, tuv, tw = build_throne()
    body = ("body", "darkness/body", bv, bf, bn, buv, bw)
    eyes = ("eyes", "darkness/eyes", ev, ef, en, euv, ew)
    throne = ("throne", "darkness/throne", tv, tf, tn, tuv, tw)
    wisps = ("wisps", "darkness/wisps", wv, wf, wn, wuv, ww)

    def sit(t):
        return seated(head_twist=12 * math.sin(t * 2 * math.pi), breathe=math.sin(t * 4 * math.pi))

    def sit_float(t):
        p = seated(head_twist=6 * math.sin(t * 2 * math.pi + 1.0), breathe=math.sin(t * 4 * math.pi))
        p["T_throne"], p["throne"] = seated_throne(t)
        return p

    stand = stand_keys()
    stand_up = [keyed(stand, i / 29) for i in range(30)]
    sit_down = list(reversed(stand_up))

    write_iqm(os.path.join(mdir, "darkness_seated.iqm"), [throne, body, wisps, eyes],
              [("sit", frames_of(sit, 80), 20, True),
               ("sit_float", frames_of(sit_float, 60), 20, True)])
    write_iqm(os.path.join(mdir, "darkness.iqm"), [body, wisps, eyes],
              [("hover", frames_of(hover, 60), 20, True),
               ("fly", frames_of(fly, 40), 20, True),
               ("stand_up", stand_up, 20, False),
               ("sit_down", sit_down, 20, False)])

    def throne_float(t):
        p = pose()
        p["T_throne"], p["throne"] = seated_throne(t)
        return p
    write_iqm(os.path.join(mdir, "throne.iqm"), [throne],
              [("float", frames_of(throne_float, 60), 20, True)], joints_used=1)
    make_textures(game)

    # a few joint positions, to check the seated pose against the throne
    _, wp, _, _ = solve(seated())
    for name in ("pelvis", "l_shin", "l_foot", "l_fore", "l_hand", "head"):
        print("  seated %-8s %s" % (name, np.round(wp[J[name]], 1)))


if __name__ == "__main__":
    main(sys.argv[1])
