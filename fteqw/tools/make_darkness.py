#!/usr/bin/env python3
"""The Veritas - The Darkness, the watcher in space, generated from code (no model or photo used).

The Darkness is a humanoid apparition of dark mist with glowing yellow eyes: no mouth, no
ears, no other features. It watches from a throne of dark stone, floating in empty
space. This tool builds everything the game needs for it:

  models/darkness/darkness_seated.iqm   The Darkness sitting on its throne (one model, so the
                                        throne moves with it)
                                          anims: 0 sit        sitting still, watching
                                                 1 sit_float  levitating with the throne
  models/darkness/darkness.iqm          The Darkness alone
                                          anims: 0 hover      still in the air, breathing and
                                                              shifting his weight (motion capture)
                                                 1 fly        flying, arms by his sides
                                                 2 stand_up   rising from the throne (motion capture)
                                                 3 sit_down   settling back onto it (motion capture)
                                                 4 take_off   tipping forwards into flight
                                                 5 settle     tipping back upright
                                                 6 glide      a real walk, for moving slowly
                                                              (motion capture)
                                                 7-20         the same with the Stone Wand in his
                                                              left fist, and everything he does with
                                                              it (see darkness_wand.py)
  models/darkness/throne.iqm            the empty throne, left floating while The Darkness
                                        is up and about
                                          anims: 0 float
  textures/darkness/throne_stone.png    the throne's cracked dark stone (the throne follows the
                                        user's official design: reference/throne_design_sheet.png)
  textures/darkness/mist_puff.png       one soft puff of mist, for the particles

How it is built:
  - a skeleton of 19 joints (the throne, the body's root, pelvis, spine, chest, neck, head,
    and three joints in each arm and each leg);
  - the body is a real human base mesh, "Human Base Mesh Male" by WillHenniker94 (CC-BY-4.0:
    the credit in reference/base_mesh/CREDITS.txt must ship with the game). darkness_body.py
    fits it to the skeleton: it scales it to his height, works out which joints each point of
    the skin follows, and brings its arms and legs into the skeleton's resting pose;
  - the eyes are two small filled almonds lying in the face's eye sockets, glowing golden;
  - the skin is a texture painted onto the mesh's own layout (textures/darkness/darkness_body.png),
    with a faint inner violet light added on top (darkness_body_glow.png);
  (build_body() and build_eyes() below are the earlier smooth mist figure, kept for reference.)
  - the storm around it is a set of torn bands of cloud circling the body;
  - each animation is a list of poses (joint rotations), blended smoothly in time.
The storm itself - churning inside the body, spilling out of it, swirling around it, with
lightning flickering deep inside - is drawn by the shaders (glsl/darkness_mist.glsl and
darkness_storm.glsl) and the particles (particles/darkness.cfg).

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
# A full human skeleton: (name, parent's name, position in the bind pose). The bind pose is
# upright with the arms hanging a little away from the body, palms towards the thighs, thumbs
# forwards. Parents always come before their children. Every joint can turn freely; the
# finger joints were measured off the base mesh's own hands, the toes off its feet.
_SKELETON = [
    ("throne", None, (0.0, 0.0, 0.0)),       # the throne (and everything on it)
    ("root", "throne", (0.0, 0.0, 0.0)),     # the whole body: where it floats, how it leans
    ("pelvis", "root", (0.0, 0.0, -4.0)),
    ("spine", "pelvis", (0.0, 0.0, 5.0)),    # the small of the back
    ("spine2", "spine", (0.0, 0.0, 9.5)),    # the middle of the back
    ("chest", "spine2", (0.0, 0.0, 14.0)),
    ("neck", "chest", (0.0, 0.0, 24.0)),
    ("head", "neck", (0.0, 0.0, 28.0)),
]
for _s, _k in (("l", 1), ("r", -1)):
    _SKELETON += [
        (_s + "_clav", "chest", (0.6, 1.6 * _k, 21.6)),     # the collarbone: shrugs the shoulder
        (_s + "_arm", _s + "_clav", (0.0, 8.6 * _k, 22.0)),  # shoulder
        (_s + "_fore", _s + "_arm", (0.0, 11.6 * _k, 9.6)),  # elbow (arms sized to the mesh)
        (_s + "_hand", _s + "_fore", (0.4, 13.4 * _k, -1.5)),  # wrist
    ]
for _s, _k in (("l", 1), ("r", -1)):
    _SKELETON += [
        (_s + "_thigh", "pelvis", (0.0, 4.4 * _k, -7.0)),    # hip
        (_s + "_shin", _s + "_thigh", (0.4, 4.8 * _k, -23.5)),  # knee
        (_s + "_foot", _s + "_shin", (0.0, 5.0 * _k, -37.5)),   # ankle
        (_s + "_toe", _s + "_foot", (5.5, 5.6 * _k, -41.5)),    # the ball of the foot
    ]
# The fingers: three joints each (knuckle, middle, end), the thumb three from its root.
FINGERS = {
    "thumb": [(3.9, 12.7, -3.0), (5.3, 12.3, -4.2), (6.4, 12.0, -4.9)],
    "index": [(4.2, 12.9, -6.4), (4.4, 12.5, -8.1), (4.55, 12.1, -9.3)],
    "middle": [(2.9, 13.2, -6.5), (2.7, 12.4, -8.4), (2.85, 11.8, -9.5)],
    "ring": [(1.5, 13.2, -6.5), (1.25, 12.3, -8.1), (1.35, 11.6, -9.2)],
    "pinky": [(-0.3, 12.6, -6.6), (-0.45, 11.8, -7.8), (-0.5, 11.4, -8.5)],
}
FINGER_TIPS = {"thumb": (7.4, 11.8, -5.4), "index": (4.65, 11.7, -10.3),
               "middle": (2.9, 11.3, -10.7), "ring": (1.35, 11.0, -10.1),
               "pinky": (-0.55, 11.1, -9.0)}
for _s, _k in (("l", 1), ("r", -1)):
    for _f, _pts in FINGERS.items():
        for _i, (_x, _y, _z) in enumerate(_pts):
            _SKELETON.append(("%s_%s%d" % (_s, _f, _i + 1),
                              _s + "_hand" if _i == 0 else "%s_%s%d" % (_s, _f, _i), (_x, _y * _k, _z)))
# two places for the Stone Wand (no skin, just positions the game attaches it to):
_SKELETON += [
    ("wand_hip", "l_thigh", (0.6, 8.7, -7.6)),     # in its holster on the left hip, star down
    ("wand_hand", "l_hand", (2.0, 10.7, -5.4)),    # in the left fist
]
_NAMES = [n for n, _, _ in _SKELETON]
JOINTS = [(n, _NAMES.index(p) if p else -1, pos) for n, p, pos in _SKELETON]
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


SEAT_T = np.array([-4.5, 0.0, -3.0])     # where the body sits on the throne
STAND_FROM_SEAT = np.array([22.0, 0.0, 16.0])   # standing up moves the player this far


def seated(head_twist=0.0, breathe=0.0):
    return pose(
        T_root=SEAT_T,
        pelvis=rot(-2),
        spine=rot(-3 + breathe * 0.6),
        chest=rot(-1 - breathe),
        neck=rot(8),
        head=rot(7, twist=head_twist),
        # arms re-aimed for the base-mesh arm lengths, so the hands still rest on the armrests
        l_arm=limb(24.8, 7.8, side=1), l_fore=limb(47.3, -2.4, side=1), l_hand=limb(-25, side=1),
        r_arm=limb(24.8, 7.8, side=-1), r_fore=limb(47.3, -2.4, side=-1), r_hand=limb(-25, side=-1),
        l_thigh=limb(88, 4, side=1), l_shin=limb(-86, side=1), l_foot=rot(10),
        r_thigh=limb(88, 4, side=-1), r_shin=limb(-86, side=-1), r_foot=rot(10),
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
        l_arm=limb(8 + 3 * s, 14 + 2 * c, side=1), l_fore=limb(18 + 4 * s, side=1), l_hand=limb(10, side=1),
        r_arm=limb(8 - 3 * s, 14 + 2 * c, side=-1), r_fore=limb(18 - 4 * s, side=-1), r_hand=limb(10, side=-1),
        l_thigh=limb(10 + 4 * s, 3, side=1), l_shin=limb(-14 - 3 * s, side=1), l_foot=rot(55),
        r_thigh=limb(-4 - 3 * s, 3, side=-1), r_shin=limb(-8 + 3 * s, side=-1), r_foot=rot(62),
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
        # both arms trail back by his sides (no raised superman fist)
        l_arm=limb(-12, 6 + 2 * s, side=1), l_fore=limb(10, side=1), l_hand=limb(8, side=1),
        r_arm=limb(-12, 6 - 2 * s, side=-1), r_fore=limb(10, side=-1), r_hand=limb(8, side=-1),
        l_thigh=limb(-6 + 4 * s2, 2, side=1), l_shin=limb(-6, side=1), l_foot=rot(70),
        r_thigh=limb(-6 - 4 * s2, 2, side=-1), r_shin=limb(-10, side=-1), r_foot=rot(72),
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
def _q_from_cols(x, y, z):
    """The rotation (as a quaternion) whose columns are x, y, z."""
    m = np.stack([x, y, z], 1).astype(np.float64)
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


_X, _Y, _Z = np.eye(3)
# How the Stone Wand lies at its two places (the wand's own axes: Z along it towards the star,
# X the way the star's face looks). In the hand (hand hanging, palm to the thigh, thumb
# forwards): held like a pointer, lying along the fingers and tilted 25 degrees towards the
# thumb, star beyond the fingertips, its face to the palm. On the hip: star straight down,
# its face flat against the thigh.
_TILT = math.radians(25)
_WZ = np.array([math.sin(_TILT), 0.0, -math.cos(_TILT)])
_WX = np.array([0.0, -1.0, 0.0])
TAG_ROT = {"wand_hand": _q_from_cols(_WX, np.cross(_WZ, _WX), _WZ),
           "wand_hip": _q_from_cols(-_Y, -_X, -_Z)}


def solve(p):
    """World rotation and position of every joint for pose p."""
    wr = [None] * NJ
    wp = np.zeros((NJ, 3))
    loc_r = []
    loc_t = []
    for i, (name, par, _) in enumerate(JOINTS):
        lr = p.get(name, TAG_ROT.get(name, IDQ))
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
    """(distance function, joint) for every part of the body, in the bind pose."""
    P = BIND
    parts = [
        (lambda p: sd_ellipsoid(p, (0.0, 0, -5.0), (5.0, 6.6, 5.0)), "pelvis"),
        (lambda p: sd_round_cone(p, (0, 0, -3.0), (0.2, 0, 10.5), 4.6, 5.4), "spine"),
        (lambda p: sd_ellipsoid(p, (0.5, 0, 16.5), (5.3, 7.4, 7.6)), "chest"),
        (lambda p: sd_round_cone(p, (-0.4, -8.0, 21.0), (-0.4, 8.0, 21.0), 3.3, 3.3), "chest"),
        (lambda p: sd_round_cone(p, (0, 0, 21.5), (0.3, 0, 28.5), 2.6, 2.2), "neck"),
        (lambda p: sd_ellipsoid(p, (0.6, 0, 32.0), (4.4, 3.7, 5.4)), "head"),
    ]
    for s, side in ((1, "l"), (-1, "r")):
        sh, el, wr = P[J[side + "_arm"]], P[J[side + "_fore"]], P[J[side + "_hand"]]
        hip, kn, an = P[J[side + "_thigh"]], P[J[side + "_shin"]], P[J[side + "_foot"]]
        tip = wr + np.array([0.9, 0.5 * s, -6.8])
        toe = an + np.array([6.8, 0.3 * s, -2.6])
        parts += [
            (lambda p, a=sh, b=el: sd_round_cone(p, a, b, 3.1, 2.3), side + "_arm"),
            (lambda p, a=el, b=wr: sd_round_cone(p, a, b, 2.3, 1.7), side + "_fore"),
            (lambda p, a=wr, b=tip: sd_round_cone(p, a, b, 1.75, 0.8), side + "_hand"),
            (lambda p, a=hip, b=kn: sd_round_cone(p, a, b, 4.1, 2.9), side + "_thigh"),
            (lambda p, a=kn, b=an: sd_round_cone(p, a, b, 2.9, 1.7), side + "_shin"),
            (lambda p, a=an, b=toe: sd_round_cone(p, a, b, 1.7, 0.45), side + "_foot"),
        ]
    return parts


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def build_body(step=0.75):
    parts = body_parts()
    lo = np.array([-9.0, -21.0, -43.0])
    hi = np.array([12.0, 21.0, 39.0])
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
    idx = np.where(ww > 0, idx, 0)                    # unused slots point at joint 0
    ww = ww / ww.sum(axis=1, keepdims=True)
    wb = np.round(ww * 255).astype(int)
    wb[:, 0] += 255 - wb.sum(axis=1)                  # the weights must add up to 255
    return idx.astype(np.uint8), np.clip(wb, 0, 255).astype(np.uint8)


def build_eyes():
    """The two eyes: small curved patches lying on the face (a grid wrapped onto the head's
    egg shape, a quarter of a unit above its surface), so they follow the face and disappear behind it when
    seen from the side or behind. The shader draws the glowing almonds and their halo."""
    head_c = np.array([0.6, 0.0, 32.0])
    head_r = np.array([4.4, 3.7, 5.4])
    verts, faces, nrm, uv = [], [], [], []
    nu, nv = 12, 6
    for s in (1, -1):
        cx, cy, cz = 4.75, 1.75 * s, 32.4
        hw, hh = 2.0, 1.1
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
                verts.append(head_c + q * head_r + n * 0.25)
                nrm.append(n)
                uv.append((u, 1 - v))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i
                faces += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
    verts = np.array(verts)
    wj = np.zeros((len(verts), NJ))
    wj[:, J["head"]] = 1.0
    return verts, np.array(faces), np.array(nrm), np.array(uv, dtype=np.float64), wj


def build_storm(seed=77):
    """The storm swirling around The Darkness: torn bands of cloud circling its body at
    different heights, each tilted its own way and broken off somewhere (never a full ring).
    They follow the body's root, so they go wherever it goes. The shader (darkness_storm)
    makes the clouds stream round them, boil and flicker with the lightning.
    Texture coordinates: u = which band (its whole number) + how far along it (the fraction),
    v = across the band (0 = bottom edge, 1 = top edge)."""
    rng = np.random.default_rng(seed)
    bands = [  # (height, radius, band height, tilt in degrees)
        (-36.0, 12.0, 14.0, 8.0), (-24.0, 14.0, 15.0, 14.0), (-11.0, 16.5, 16.0, 10.0),
        (1.0, 18.0, 17.0, 16.0), (12.0, 19.5, 16.0, 9.0), (22.0, 20.0, 14.0, 18.0),
        (-18.0, 21.0, 11.0, 22.0), (7.0, 23.5, 11.0, 25.0),
    ]
    V, F, N, U = [], [], [], []
    for b, (z, r, h, tilt) in enumerate(bands):
        segs = 48
        arc = rng.uniform(1.25, 1.75) * math.pi           # 225..315 degrees: torn somewhere
        a0 = rng.uniform(0, 2 * math.pi)
        tq = q_mul(q_axis((0, 0, 1), rng.uniform(0, 360)), q_axis((1, 0, 0), tilt))
        rows = 4
        base = len(V)
        for i in range(segs + 1):
            fr = i / segs
            a = a0 + arc * fr
            for j in range(rows):
                v = j / (rows - 1)
                bulge = 1.0 + 0.12 * math.sin(v * math.pi)  # a little rounder in the middle
                p = np.array([math.cos(a) * r * bulge, math.sin(a) * r * bulge, (v - 0.5) * h])
                n = np.array([math.cos(a), math.sin(a), 0.0])
                V.append(q_rot(tq, p) + np.array([0.0, 0.0, z]))
                N.append(q_rot(tq, n))
                U.append((b + min(fr, 0.999), v))
        for i in range(segs):
            for j in range(rows - 1):
                k = base + i * rows + j
                F += [(k, k + rows, k + rows + 1), (k, k + rows + 1, k + 1)]
    V = np.array(V)
    wj = np.zeros((len(V), NJ))
    wj[:, J["root"]] = 1.0
    return V, np.array(F), np.array(N), np.array(U), wj


# ------------------------------------------------------------------ the throne (the user's design)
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


def _face(m, pts, want=None):
    """A flat face through a list of 3 or 4 corner points, its normal from their winding
    (turned to face the direction `want`, when given)."""
    pts = [np.asarray(p, dtype=np.float64) for p in pts]
    nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    if np.linalg.norm(nrm) < 1e-9:
        return
    if want is not None and np.dot(nrm, want) < 0:
        pts = pts[::-1]
        nrm = -nrm
    if len(pts) == 3:
        m.quad(pts[0], pts[1], pts[2], pts[2], nrm)
    else:
        m.quad(pts[0], pts[1], pts[2], pts[3], nrm)


def slab(m, x0, x1, z0, profile):
    """A block running across Y whose top edge is broken: profile = [(y, top), ...] from the
    left edge to the right. Thick in X from x0 (back) to x1 (front), standing on z0."""
    for (ya, za), (yb, zb) in zip(profile, profile[1:]):
        _face(m, [(x1, ya, z0), (x1, yb, z0), (x1, yb, zb), (x1, ya, za)])     # front
        _face(m, [(x0, yb, z0), (x0, ya, z0), (x0, ya, za), (x0, yb, zb)])     # back
        _face(m, [(x1, ya, za), (x1, yb, zb), (x0, yb, zb), (x0, ya, za)])     # the broken top
        _face(m, [(x0, ya, z0), (x0, yb, z0), (x1, yb, z0), (x1, ya, z0)])     # bottom
    (yl, zl), (yr, zr) = profile[0], profile[-1]
    _face(m, [(x0, yl, z0), (x1, yl, z0), (x1, yl, zl), (x0, yl, zl)])         # left end
    _face(m, [(x1, yr, z0), (x0, yr, z0), (x0, yr, zr), (x1, yr, zr)])         # right end


def ridge(m, pts2, to3d, out, depth=0.7, width=1.1):
    """A raised carved line along a path of 2D points on a flat face: to3d maps a 2D point onto
    the face, out is the face's outward direction. Used for the arches and the emblem."""
    out = np.asarray(out, dtype=np.float64)
    for p, q in zip(pts2, pts2[1:]):
        p, q = np.asarray(p, dtype=np.float64), np.asarray(q, dtype=np.float64)
        d = q - p
        ln = np.linalg.norm(d)
        if ln < 1e-6:
            continue
        nn = np.array([-d[1], d[0]]) / ln * width * 0.5
        c = [to3d(p - nn), to3d(q - nn), to3d(q + nn), to3d(p + nn)]
        t = [x + out * depth for x in c]
        mid = (c[0] + c[1] + c[2] + c[3]) / 4
        _face(m, t, out)                                           # the raised face
        for i in range(4):
            j = (i + 1) % 4
            _face(m, [c[i], c[j], t[j], t[i]], (c[i] + c[j]) / 2 - mid)   # its sides


def pointed_arch(a, z_spring, z_bottom, steps=8):
    """The outline of a gothic (pointed) arch, half-width a, as 2D points (across, up)."""
    pts = [(-a, z_bottom), (-a, z_spring)]
    for i in range(1, steps + 1):
        ang = math.pi - (math.pi / 3) * i / steps                  # 180 -> 120 degrees
        pts.append((a + 2 * a * math.cos(ang), z_spring + 2 * a * math.sin(ang)))
    for i in range(steps - 1, -1, -1):
        ang = (math.pi / 3) * i / steps                            # 60 -> 0 degrees
        pts.append((-a + 2 * a * math.cos(ang), z_spring + 2 * a * math.sin(ang)))
    pts.append((a, z_bottom))
    return pts


def rock(m, centre, size, rng):
    """A broken chunk of stone: a lumpy, many-faced boulder with flat facets."""
    from scipy.spatial import ConvexHull
    k = rng.integers(9, 15)
    d = rng.normal(0, 1, (k, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    scale = np.array(size) * rng.uniform(0.75, 1.15, 3)
    pts = d * scale * rng.uniform(0.7, 1.0, (k, 1)) + np.asarray(centre)
    hull = ConvexHull(pts)
    c0 = pts.mean(axis=0)
    for simplex in hull.simplices:
        a, b, c = pts[simplex]
        if np.dot(np.cross(b - a, c - a), a - c0) < 0:
            b, c = c, b
        _face(m, [a, b, c])


def build_throne(seed=1313):
    """The Darkness's throne, after the user's official design: a ruined gothic throne of dark,
    cracked stone. A tall back with a broken, jagged top and a pointed arch carved into it,
    holding an emblem (a ring crossed by a long blade); broken spires on either side; heavy
    stone armrests with lancet arches carved in their sides; a stepped dais in front; and
    rubble heaped round its foot. The seat, armrests and steps keep the placeholder's sizes,
    so The Darkness still sits on it exactly."""
    rng = np.random.default_rng(seed)
    m = Mesh()
    # ---- the dais and the steps (feet rest on the top step at -26)
    m.box(-22, 14, -23, 23, -36, -26)                 # the dais under the seat and back
    m.box(12, 19, -9, 9, -30, -26)                    # top step
    m.box(19, 25, -9.5, 9.5, -33, -30)                # middle step
    m.box(25, 31, -10, 10, -36, -33)                  # bottom step
    for s in (1, -1):
        y0, y1 = (9.0, 18.0) if s > 0 else (-18.0, -9.0)
        prof = [(y0, -28.0), ((y0 + y1) / 2, -26.5), (y1, -28.5)]
        slab(m, 12, 27, -36, prof)                    # the blocks flanking the steps
        ridge(m, pointed_arch(2.2, -31.5, -35.5, 5),
              lambda p, s=s: np.array([27.0, s * 13.5 + p[0], p[1]]), (1, 0, 0), 0.5, 0.8)

    # ---- the seat
    m.box(-13, 12, -13, 13, -26, -16)
    slab(m, -13, 13.5, -16, [(-14, -12.8), (-9, -12.5), (-3, -12.3), (4, -12.6), (10, -12.4), (14, -13.0)])

    # ---- the back: tall, cracked, its top broken into jagged peaks
    back = [(-13, 52), (-11, 57), (-9, 55), (-7, 63), (-5.5, 61), (-3.5, 80), (-1.5, 86),
            (0.5, 79), (2, 72), (3.5, 74), (5, 66), (7, 68), (9, 60), (11, 62), (13, 55)]
    slab(m, -18, -12, -26, back)
    # the pointed arch carved on its front, and the emblem in it: a ring crossed by a blade
    front = lambda p: np.array([-12.0, p[0], p[1]])
    ridge(m, pointed_arch(8.0, 40.0, -12.5), front, (1, 0, 0), 0.8, 1.3)
    ring = [(4.2 * math.cos(a), 39.0 + 4.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    ridge(m, ring, front, (1, 0, 0), 0.9, 1.1)
    ridge(m, [(0.0, 8.0), (0.0, 54.0)], front, (1, 0, 0), 1.0, 1.0)     # the blade
    ridge(m, [(-6.5, 39.0), (6.5, 39.0)], front, (1, 0, 0), 1.0, 0.9)   # the cross-guard
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):                        # the star's points
        tip = (d[0] * 2.6, 39.0 + d[1] * 2.6)
        ridge(m, [(0.0, 39.0), tip], front, (1, 0, 0), 1.2, 1.6)
    # ribs down its back
    for y in (-6.5, 7.0):
        m.box(-19.3, -18, y - 1.1, y + 1.1, -26, 50 + rng.uniform(-4, 8))

    # ---- broken spires either side of the back, the outer ones lower
    for s in (1, -1):
        sgn = lambda y: s * y
        inner = [(13.0, 66), (14.5, 72 if s > 0 else 64), (16, 69), (17.5, 74 if s > 0 else 61), (19, 63)]
        prof = sorted([(sgn(y), z) for y, z in inner])
        slab(m, -19.5, -11.5, -30, prof)
        outer = [(19.5, 40), (20.5, 46 if s > 0 else 41), (21.5, 44), (22.5, 50 if s > 0 else 47), (23.5, 42)]
        prof = sorted([(sgn(y), z) for y, z in outer])
        slab(m, -18, -12, -30, prof)

    # ---- the armrests: heavy stone with lancet arches in their sides
    for s in (1, -1):
        a0, a1 = (11.5, 19.0) if s > 0 else (-19.0, -11.5)
        m.box(-12, 12, a0, a1, -26, 1.0)
        top = [(a0 - 0.5, 3.6), ((a0 + a1) / 2, 4.6), (a1 + 0.5, 3.4)]
        slab(m, -12, 14.5, 1.0, top)                                     # the capstone
        m.box(9, 14, a0 - 0.6, a1 + 0.6, -26, -18)                       # a heavy foot
        yo = a1 if s > 0 else a0
        side = lambda p, yo=yo: np.array([p[0], yo, p[1]])
        ridge(m, pointed_arch(3.0, -6.0, -24.0, 6), lambda p, yo=yo, s=s: np.array([0.0 + p[0], yo, p[1]]),
              (0, s, 0), 0.6, 0.9)
        ridge(m, pointed_arch(2.0, -10.0, -24.0, 5), lambda p, yo=yo, s=s: np.array([-8.0 + p[0], yo, p[1]]),
              (0, s, 0), 0.6, 0.8)
        ridge(m, pointed_arch(1.8, -9.0, -24.0, 5), lambda p, a0=a0, a1=a1: np.array([12.0, (a0 + a1) / 2 + p[0], p[1]]),
              (1, 0, 0), 0.5, 0.7)
        rock(m, (2.0 + rng.uniform(-4, 6), (a0 + a1) / 2, 5.5), (2.2, 2.0, 1.6), rng)   # broken pieces on top

    # ---- rubble heaped against its foot: every chunk rests on the dais or leans on the throne
    spots = []
    for _ in range(34):
        side = rng.integers(0, 4)
        if side == 0:      # against the back
            spots.append((rng.uniform(-24, -20), rng.uniform(-22, 22)))
        elif side == 1:    # along the left
            spots.append((rng.uniform(-20, 12), rng.uniform(21, 24)))
        elif side == 2:    # along the right
            spots.append((rng.uniform(-20, 12), rng.uniform(-24, -21)))
        else:              # beside the steps
            spots.append((rng.uniform(24, 28), rng.choice([-1, 1]) * rng.uniform(11, 17)))
    for x, y in spots:
        big = rng.uniform(1.6, 3.8)
        corner = 1.0 + 0.7 * (x < -18 and abs(y) > 15)
        rock(m, (x, y, -36 + big * 0.6), (big * corner, big * corner * rng.uniform(0.7, 1.2), big * rng.uniform(0.6, 1.3) * corner), rng)
    for s in (1, -1):      # tall shards leaning against the back corners
        rock(m, (-20, s * 20.5, -24), (3.5, 3.0, 9.0), rng)
        rock(m, (-21.5, s * 15, -27), (3.0, 3.0, 6.0), rng)

    v = np.array(m.v)
    wj = np.zeros((len(v), NJ))
    wj[:, J["throne"]] = 1.0
    return v, np.array(m.f), np.array(m.n), np.array(m.uv), wj


def build_debris(seed=4242, count=34):
    """Broken pieces of the throne floating around it: chunks of the same dark stone, from
    pebbles to slabs, hanging in space at every height around it, a few beneath it. The shader
    (darkness_throne #DEBRIS) makes each one drift: rising and sinking, turning slowly, and
    swaying a little round the throne, each on its own rhythm.
    Each chunk's centre and its rhythm are packed into its texture coordinates, so the shader
    can turn it about itself: s = whole number (x + 64) * 8, plus (z + 64) / 128 as its
    fraction; t = whole number (y + 64) * 8, plus the rhythm (0..1) as its fraction. The
    shader works out the stone texture's coordinates itself."""
    rng = np.random.default_rng(seed)
    V, F, N, UV, C = [], [], [], [], []
    placed = []
    tries = 0
    while len(placed) < count and tries < 2000:
        tries += 1
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(31, 48)
        cx, cy = -4 + math.cos(ang) * rad, math.sin(ang) * rad * 0.95
        cz = rng.choice([rng.uniform(-52, -20), rng.uniform(-20, 20), rng.uniform(20, 44)], p=[0.4, 0.4, 0.2])
        if cx > 18 and abs(cy) < 22 and cz < -20:
            continue                                  # keep clear of the steps
        big = rng.uniform(2.0, 5.0) if rng.random() > 0.18 else rng.uniform(6.0, 9.0)
        c = np.array([cx, cy, cz])
        if any(np.linalg.norm(c - q) < (big + r) * 1.3 for q, r in placed):
            continue
        placed.append((c, big))
    for c, big in placed:
        m = Mesh()
        rock(m, c, (big, big * rng.uniform(0.6, 1.1), big * rng.uniform(0.5, 1.0)), rng)
        base = sum(len(v) for v in V)
        V.append(np.array(m.v)); F.append(np.array(m.f) + base); N.append(np.array(m.n))
        packed = (np.floor((c[0] + 64.0) * 8.0) + min((c[2] + 64.0) / 128.0, 0.999),
                  np.floor((c[1] + 64.0) * 8.0) + rng.uniform(0.0, 0.999))
        UV.append(np.tile(packed, (len(m.v), 1)))
        C.append(np.ones((len(m.v), 4)))
    V, F, N, UV, C = (np.concatenate(x) for x in (V, F, N, UV, C))
    wj = np.zeros((len(V), NJ))
    wj[:, J["throne"]] = 1.0
    return V, F, N, UV, wj, C


# ------------------------------------------------------------------ IQM writer
def natural_hands(p):
    """A hand that no animation shapes rests gently curled, as a real hand does (never stiff
    and flat)."""
    import darkness_wand
    for side in "lr":
        if side + "_index1" not in p:
            p = darkness_wand.fingers(p, "relaxed", side)
    return p


def write_iqm(path, meshes, anims, joints_used=NJ):
    """meshes: [(name, material, verts, faces, normals, uvs, weights)]
    anims: [(name, [pose, ...], fps, loop)]"""
    if joints_used == NJ:
        import workshop_tweaks               # the Author's changes saved in the Workshop
        anims = [(n, [natural_hands(p) for p in poses], fps, loop) for n, poses, fps, loop in anims]
        anims = workshop_tweaks.apply(anims)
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
    cols = []
    for mesh in meshes:
        name, mat, v, f, n, t, wj = mesh[:7]
        cols.append(mesh[7] if len(mesh) > 7 else np.ones((len(v), 4)))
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
    ofs_va = off; off += 20 * 6
    ofs_pos = off; off += nv * 12
    ofs_uv = off; off += nv * 8
    ofs_nrm = off; off += nv * 12
    ofs_bi = off; off += nv * 4
    ofs_bw = off; off += nv * 4
    ofs_col = off; off += nv * 4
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
                     6, nv, ofs_va,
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
          (4, 0, 1, 4, ofs_bi), (5, 0, 1, 4, ofs_bw), (6, 0, 1, 4, ofs_col)]
    for i, r in enumerate(va):
        struct.pack_into("<5I", b, ofs_va + 20 * i, *r)
    b[ofs_pos:ofs_pos + nv * 12] = pos.astype("<f4").tobytes()
    b[ofs_uv:ofs_uv + nv * 8] = uv.astype("<f4").tobytes()
    b[ofs_nrm:ofs_nrm + nv * 12] = nrm.astype("<f4").tobytes()
    b[ofs_bi:ofs_bi + nv * 4] = bi.astype(np.uint8).tobytes()
    b[ofs_bw:ofs_bw + nv * 4] = bw.astype(np.uint8).tobytes()
    b[ofs_col:ofs_col + nv * 4] = np.clip(np.round(np.concatenate(cols) * 255), 0, 255).astype(np.uint8).tobytes()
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

    # the throne's stone, after the user's design: dark charcoal rock, mottled, broken by a
    # network of cracks (dark in the crack, a pale chipped lip along one side), with pale specks
    n = 256
    base = periodic_noise(n, 4, 5, rng)
    fine = periodic_noise(n, 32, 2, rng)
    yy, xx = np.mgrid[0:n, 0:n] / n
    cells = 6
    pts = rng.random((cells, cells, 2))
    f1 = np.full((n, n), 9.0)
    f2 = np.full((n, n), 9.0)
    wx = (periodic_noise(n, 8, 3, rng) - 0.5) * 0.25          # bend the cracks
    wy = (periodic_noise(n, 8, 3, rng) - 0.5) * 0.25
    gx = ((xx + wx) % 1.0) * cells
    gy = ((yy + wy) % 1.0) * cells
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            p_ = pts[cy % cells, cx % cells]
            d = np.sqrt((cx + p_[..., 0] - gx) ** 2 + (cy + p_[..., 1] - gy) ** 2)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    edge = (f2 - f1) * n / cells                                  # distance to a crack, in pixels
    crack = np.exp(-(edge / 1.3) ** 2)
    lip = np.exp(-((edge - 2.5) / 1.6) ** 2) * (periodic_noise(n, 16, 2, rng) > 0.45)
    speck = (rng.random((n, n)) > 0.992) * rng.random((n, n))
    v = 0.15 + 0.07 * base + 0.035 * fine - 0.11 * crack + 0.07 * lip + 0.14 * speck
    col = np.dstack([v * 0.97, v * 0.98, v * 1.05])
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), "RGB").save(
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
SHADOW_VEILS = (0.35, 0.8, 1.4, 2.1, 2.9)   # how far each veil of misty shadow stands out (units)


def make_shadow_wisps(tdir, n=512):
    """The living shadow's mist, as tiling textures:
      shadow_wisps.png  wisps of shadow (white = darkest), with gaps between them, for the
                        veils to darken what lies behind them
      mist_body.png     thick, rolling mist: dark grey-violet billows (paler on their crests),
                        nearly solid, for the body itself
      mist_wisps.png    the same mist torn into ragged wisps, for the veils round him"""
    rng = np.random.default_rng(1666)
    a = periodic_noise(n, 4, 5, rng)
    b = periodic_noise(n, 9, 3, rng)
    c = periodic_noise(n, 3, 4, rng)
    w = np.clip((a * 0.7 + b * 0.3 - 0.42) / 0.3, 0, 1) ** 1.4
    os.makedirs(tdir, exist_ok=True)
    Image.fromarray((np.repeat(w[:, :, None], 3, 2) * 255).astype(np.uint8), "RGB").save(
        os.path.join(tdir, "shadow_wisps.png"))
    # the mist's colour: deep grey with a cold violet cast, paler where the billows crest
    shade = 0.08 + 0.52 * np.clip((c * 0.55 + a * 0.3 + b * 0.15 - 0.33) / 0.42, 0, 1) ** 1.5
    rgb = np.stack([shade * 0.92, shade * 0.88, shade * 1.08], -1)
    dense = np.clip(0.55 + (a * 0.6 + c * 0.4 - 0.5) * 1.6, 0.35, 0.97)
    torn = np.clip((a * 0.55 + b * 0.25 + c * 0.2 - 0.47) / 0.25, 0, 1) ** 1.2
    for name, alpha in (("mist_body.png", dense), ("mist_wisps.png", torn)):
        img = np.dstack([rgb, alpha])
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(tdir, name))


def frames_of(fn, count):
    return [fn(i / count) for i in range(count)]


def main(game):
    import darkness_body                     # the base-mesh body (it imports this file)
    mdir = os.path.join(game, "models", "darkness")
    bv, bf, bn, buv, bw = darkness_body.build_body()
    ev, ef, en, euv, ew = darkness_body.build_eyes(bv)
    darkness_body.bake_skin(bv, bf, buv, os.path.join(game, "textures", "darkness"))
    darkness_body.make_within(os.path.join(game, "textures", "darkness"))
    tv, tf, tn, tuv, tw = build_throne()
    body = ("body", "darkness/body", bv, bf, bn, buv, bw)
    eyes = ("eyes", "darkness/eyes", ev, ef, en, euv, ew)
    # The living shadow made of thick mist: five thin veils just outside his skin, each a
    # little further out and fainter, carrying shadow and rolling mist, so his outline billows
    # and frays softly instead of ending in a hard edge.
    shells = [("shadow%d" % (i + 1), "darkness/shadow%d" % (i + 1), bv + bn * off, bf, bn, buv, bw)
              for i, off in enumerate(SHADOW_VEILS)]
    make_shadow_wisps(os.path.join(game, "textures", "darkness"))
    throne = ("throne", "darkness/throne", tv, tf, tn, tuv, tw)
    # The storm bands that used to swirl around him are gone: the mist now lives within the
    # skin (glsl/darkness_mist.glsl). build_storm() is kept for reference but no longer used.
    dv, df, dn, duv, dw, dc = build_debris()
    debris = ("debris", "darkness/debris", dv, df, dn, duv, dw, dc)
    debris_empty = ("debris", "darkness/debris_empty", dv, df, dn, duv, dw, dc)

    def sit(t):
        return seated(head_twist=12 * math.sin(t * 2 * math.pi), breathe=math.sin(t * 4 * math.pi))

    def sit_float(t):
        p = seated(head_twist=6 * math.sin(t * 2 * math.pi + 1.0), breathe=math.sin(t * 4 * math.pi))
        p["T_throne"], p["throne"] = seated_throne(t)
        return p

    # real human motion, carried over from motion capture (retarget.py, CMU clips): rising
    # from the throne, sitting back down, breathing and shifting weight while still (this
    # replaces the hand-made hover) and a walking glide for moving slowly. stand_keys() and
    # hover() are kept for reference.
    import retarget
    real = retarget.build_all()
    idle = real["idle"]

    # short transitions between floating upright and flying, so crossing into and out of
    # flight tips forward (and back) smoothly instead of snapping. ~0.6 s at 20 fps.
    turn = [(0.0, idle[0]), (1.0, fly(0.0))]
    take_off = [keyed(turn, i / 11) for i in range(12)]
    settle = list(reversed(take_off))

    import darkness_wand                     # everything he does with the Stone Wand
    fly_frames = frames_of(fly, 40)
    write_iqm(os.path.join(mdir, "darkness_seated.iqm"), [throne, debris, body] + shells + [eyes],
              [("sit", frames_of(sit, 80), 20, True),
               ("sit_float", frames_of(sit_float, 60), 20, True)])
    write_iqm(os.path.join(mdir, "darkness.iqm"), [body] + shells + [eyes],
              [("hover", idle, 20, True),
               ("fly", fly_frames, 20, True),
               ("stand_up", real["stand_up"], 20, False),
               ("sit_down", real["sit_down"], 20, False),
               ("take_off", take_off, 20, False),
               ("settle", settle, 20, False),
               ("glide", real["glide"], 20, True)]
              + darkness_wand.build(real, fly_frames, take_off, settle))

    def throne_float(t):
        p = pose()
        p["T_throne"], p["throne"] = seated_throne(t)
        return p
    empty = ("throne", "darkness/throne_empty", tv, tf, tn, tuv, tw)
    write_iqm(os.path.join(mdir, "throne.iqm"), [empty, debris_empty],
              [("float", frames_of(throne_float, 60), 20, True)], joints_used=1)
    make_textures(game)
    import make_stone_wand                   # the Stone Wand itself
    make_stone_wand.make_model(game)

    # a few joint positions, to check the seated pose against the throne
    _, wp, _, _ = solve(seated())
    for name in ("pelvis", "l_shin", "l_foot", "l_fore", "l_hand", "head"):
        print("  seated %-8s %s" % (name, np.round(wp[J[name]], 1)))


if __name__ == "__main__":
    main(sys.argv[1])
