#!/usr/bin/env python3
## The Veritas - The Darkness's movements with the Stone Wand.
##
## The wand hangs in a holster on his left hip, star down, and he uses it with his left hand.
## This file makes every animation that involves it, on The Darkness's skeleton
## (make_darkness.py), for the model darkness.iqm:
##   hover_w, fly_w, take_off_w, settle_w, glide_w
##                the usual movements with the wand in hand: held ready, the arm straight and
##                reaching down and a little forwards, the hand at hip height, the wand pointing
##                down at the ground (held like a pointer, along the fingers)
##   draw         reaching down to the hip, taking the wand and bringing it up
##   holster      putting it back (draw backwards)
##   aim_up       the hand comes up in front of his face (as in Hogwarts Legacy)
##   aim          held there, the wand pointing straight ahead (loops; breathing)
##   aim_down     back down to the ready hold
##   strike       raised behind the left shoulder, then a hard downward blow across his front
##   raise        lifting the wand high above his head, star to the sky (and lower: back down)
##   throw        from the aim: drawn back by the ear and hurled forwards like a javelin; the hand ends empty
##   snap         the empty left hand comes up, the fingers snap, then the hand opens, waiting
##                for the wand to fly back into it
##   catch        the wand smacks into the open hand, which closes and swings down with it
##
## How a pose is made: we say where the wand should be and which way it points (and whether
## the fingers are open, curled or snapping), and the arm is worked out to reach it: the
## upper arm and forearm bend like a real arm (with the elbow kept out and down), and the hand
## turns so the wand lies exactly so. The rest of the body comes from his idle (motion capture),
## so he keeps breathing.
##
## The game picks the moment things happen by time, so the times below must match the
## WD_* constants in qcsrc/darkness.qc (the grab in draw, the blow in strike, the release in
## throw, the snap).
import math

import numpy as np

import make_darkness as md

J, B = md.J, md.BIND
FPS = 20

# When things happen (seconds into each animation): the game uses the same numbers.
DRAW_TIME, DRAW_GRAB = 0.8, 0.35        # the hand closes on the wand at the hip
HOLSTER_TIME, HOLSTER_LET_GO = 0.8, 0.45
STRIKE_TIME, STRIKE_HIT = 0.65, 0.32
RAISE_TIME = 0.5
AIM_TIME = 0.3                          # bringing the wand up to the face (and back down)
THROW_TIME, THROW_RELEASE = 0.6, 0.32
SNAP_TIME, SNAP_CLICK = 0.75, 0.38
CATCH_TIME = 0.5


# ------------------------------------------------------------------ small maths
def q_to_m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def m_to_q(m):
    return md._q_from_cols(m[:, 0], m[:, 1], m[:, 2])


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


def swing(a, b):
    a, b = unit(a), unit(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        if c > 0:
            return np.eye(3)
        p = unit(np.cross(a, [0.3, 0.5, 0.8]))
        return 2 * np.outer(p, p) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def frame(axis, face):
    """A wand placement: its Z along `axis` (towards the star), its X towards `face`."""
    z = unit(axis)
    x = unit(np.asarray(face, float) - z * (np.asarray(face, float) @ z))
    return np.stack([x, np.cross(z, x), z], 1)


def world(p):
    """World rotations (3x3) and positions of every joint in pose p."""
    wr, wp, _, _ = md.solve(p)
    return [q_to_m(q) for q in wr], wp


def tag(p, name):
    R, P = world(p)
    return P[J[name]], R[J[name]]


# ------------------------------------------------------------------ the fingers
# How far each finger joint bends (degrees; minus curls it into the palm) for each hand shape:
# (knuckle, middle, end) for the four fingers, and the thumb's three joints (turned across the
# palm, then bent).
HAND_SHAPES = {
    "open":    {"index": (6, 3, 2), "middle": (6, 3, 2), "ring": (6, 3, 2), "pinky": (8, 3, 2),
                "thumb": (18, 5, 5)},
    "relaxed": {"index": (-12, -18, -10), "middle": (-16, -22, -12), "ring": (-20, -24, -14),
                "pinky": (-24, -26, -16), "thumb": (-8, -10, -10)},
    "fist":    {"index": (-82, -100, -60), "middle": (-86, -100, -62), "ring": (-88, -100, -62),
                "pinky": (-90, -100, -60), "thumb": (-48, -35, -40)},
    "ready":   {"index": (-25, -20, -12), "middle": (-30, -22, -10), "ring": (-85, -100, -60),
                "pinky": (-88, -100, -60), "thumb": (-45, -10, -5)},    # middle finger on the thumb
    "snapped": {"index": (-30, -25, -15), "middle": (-95, -100, -60), "ring": (-88, -100, -60),
                "pinky": (-90, -100, -60), "thumb": (-20, 10, 15)},     # middle finger struck the palm
    "grip":    {"index": (-22, -18, -8), "middle": (-80, -95, -55), "ring": (-84, -95, -55),
                "pinky": (-86, -95, -55), "thumb": (-45, -30, -30)},   # the pointer grip
    "point":   {"index": (2, 0, 0), "middle": (-86, -100, -62), "ring": (-88, -100, -62),
                "pinky": (-90, -100, -60), "thumb": (-40, -30, -30)},
}


def fingers(p, kind, side="l"):
    """Shape a hand (side "l" or "r"): open, relaxed, fist, ready (pressed for a snap),
    snapped or point."""
    k = -1 if side == "r" else 1                 # the right hand is the mirror image
    p = dict(p)
    for f, angles in HAND_SHAPES[kind].items():
        for i, a in enumerate(angles):
            name = "%s_%s%d" % (side, f, i + 1)
            if f == "thumb":
                q = md.q_axis((0, 0, 1), a * k) if i == 0 else md.q_axis((0.3, 0.2 * k, 1), a * k)
                if i == 0:
                    q = md.q_mul(q, md.q_axis((1, 0, 0), a * 0.4 * k))
            else:
                q = md.q_axis((1, 0, 0), a * k)
            p[name] = q
    return p


def armed(p):
    return fingers(p, "grip")


# ------------------------------------------------------------------ reaching (the arm works itself out)
L_UP = np.linalg.norm(B[J["l_fore"]] - B[J["l_arm"]])
L_FORE = np.linalg.norm(B[J["l_hand"]] - B[J["l_fore"]])
GRIP_OFS = B[J["wand_hand"]] - B[J["l_hand"]]          # from the wrist to the middle of the fist
TAG_HAND = q_to_m(md.TAG_ROT["wand_hand"])


def reach(p, wrist, hand_R, pole=(-0.3, 0.8, -0.6)):
    """Bend the left arm so the wrist is at `wrist` and the hand turned to `hand_R` (world)."""
    p = dict(p)
    R, P = world(p)
    sh = P[J["l_arm"]]
    chest = R[md.JOINTS[J["l_arm"]][1]]       # the arm's parent (the collarbone)
    d = np.asarray(wrist, float) - sh
    dist = min(np.linalg.norm(d), (L_UP + L_FORE) * 0.999)
    d = unit(d)
    # the elbow: on the circle where the two bones meet, on the side the pole points to
    a = (L_UP ** 2 - L_FORE ** 2 + dist ** 2) / (2 * dist)
    h = math.sqrt(max(L_UP ** 2 - a * a, 0))
    pole = np.asarray(pole, float)
    pv = unit(pole - d * (pole @ d)) if np.linalg.norm(pole - d * (pole @ d)) > 1e-6 else unit(np.cross(d, [0, 0, 1]))
    elbow = sh + d * a + pv * h
    wr = sh + d * dist
    up_bind = B[J["l_fore"]] - B[J["l_arm"]]
    fore_bind = B[J["l_hand"]] - B[J["l_fore"]]
    W_arm = swing(up_bind, elbow - sh)
    W_fore = swing(W_arm @ fore_bind, wr - elbow) @ W_arm
    p["l_arm"] = m_to_q(chest.T @ W_arm)
    p["l_fore"] = m_to_q(W_arm.T @ W_fore)
    p["l_hand"] = m_to_q(W_fore.T @ hand_R)
    return p


def hold(p, grip, wand_R, pole=(-0.3, 0.8, -0.6)):
    """Put the wand's grip at `grip` lying as `wand_R`; the hand and arm follow."""
    hand_R = wand_R @ TAG_HAND.T
    return reach(p, np.asarray(grip, float) - hand_R @ GRIP_OFS, hand_R, pole)


def hand_at(p, wrist, finger_dir, thumb_dir, pole=(-0.3, 0.8, -0.6)):
    """An empty hand: wrist at `wrist`, fingers pointing `finger_dir`, thumb towards `thumb_dir`."""
    f = unit(finger_dir)
    t = unit(np.asarray(thumb_dir, float) - f * (np.asarray(thumb_dir, float) @ f))
    # the hand's own axes at rest: thumb X, fingers -Z
    z = -f
    x = t
    hand_R = np.stack([x, np.cross(z, x), z], 1)
    return reach(p, wrist, hand_R, pole)


def twist(p, deg):
    """Turn the chest (and so the shoulders) about the spine."""
    p = dict(p)
    p["chest"] = md.q_mul(p.get("chest", md.IDQ), md.q_axis((0, 0, 1), deg))
    return p


def keys_to_frames(keys, seconds):
    n = int(round(seconds * FPS)) + 1
    return [md.keyed(keys, i / (n - 1) * seconds) for i in range(n)]


def grip_at(p, wrist, wand_dir, thumb_dir, pole=(-0.3, 0.8, -0.6)):
    """The left hand at `wrist` holding the wand pointing `wand_dir`, the thumb towards
    `thumb_dir` (the wand lies along the fingers, tilted towards the thumb)."""
    w = unit(wand_dir)
    t = unit(np.asarray(thumb_dir, float) - w * (np.asarray(thumb_dir, float) @ w))
    tilt = md._TILT
    f = w * math.cos(tilt) - t * math.sin(tilt)        # the fingers, a little off the wand
    t2 = unit(t - f * (t @ f))
    return armed(hand_at(p, wrist, f, t2, pole))


REACH = 0.985                                          # a straight arm, just short of locked


# ------------------------------------------------------------------ the animations
def build(real, fly, take_off, settle):
    """All the wand animations, in the order the game uses (after the first seven).
    real: the motion-capture animations from retarget.build_all()."""
    idle = real["idle"]
    base = idle[0]
    fwd, left, up = np.eye(3)
    L = (L_UP + L_FORE) * REACH
    shoulder = tag(base, "l_arm")[0]
    hip_grip, hip_R = tag(base, "wand_hip")

    # Held, ready: the arm straight, reaching down and a little forwards, the hand at hip
    # height, the wand pointing down and forwards at the ground (the body keeps breathing).
    def ready(p):
        sh = tag(p, "l_arm")[0]
        return grip_at(p, sh + unit(fwd * 0.42 + left * 0.18 - up) * L,
                       fwd * 0.55 - up * 0.8 + left * 0.1, fwd + up * 0.3, pole=(-0.4, 0.8, 0.2))

    # Aiming (as in Hogwarts Legacy): the hand comes up in front of his face, the elbow bent
    # and down, the wand pointing straight ahead from just below his eyes.
    def aiming(p):
        sh = tag(p, "l_arm")[0]
        return grip_at(p, sh + fwd * 16.0 - left * 2.0 + up * 2.5, fwd + up * 0.15, up - left * 0.2,
                       pole=(0.1, 0.5, -0.9))

    carry = ready(base)
    anims = [("hover_w", [ready(p) for p in idle], True),
             ("fly_w", [armed(p) for p in fly], True),
             ("take_off_w", [armed(p) for p in take_off], False),
             ("settle_w", [armed(p) for p in settle], False),
             ("glide_w", [ready(p) for p in real["glide"]], True)]

    # draw: reach down to the hip, close the hand on the grip, lift it out and forwards
    at_hip = fingers(hold(base, hip_grip, hip_R, pole=(-0.6, 0.7, 0.1)), "open")
    grab = armed(hold(base, hip_grip, hip_R, pole=(-0.6, 0.7, 0.1)))
    out = armed(hold(base, hip_grip + up * 5 + left * 1.5 + fwd * 2, frame(-up + fwd * 0.3, -left),
                     pole=(-0.5, 0.8, 0.0)))
    draw_keys = [(0.0, fingers(base, "relaxed")), (0.27, at_hip), (DRAW_GRAB, grab),
                 (0.55, out), (DRAW_TIME, carry)]
    draw = keys_to_frames(draw_keys, DRAW_TIME)
    anims.append(("draw", draw, False))
    hol_keys = [(DRAW_TIME - t, p) for t, p in reversed(draw_keys)]
    hol_keys[-1] = (DRAW_TIME, fingers(base, "relaxed"))
    anims.append(("holster", keys_to_frames(hol_keys, HOLSTER_TIME), False))

    # aim: from the low ready hold up to the face, held there (breathing) while aiming
    anims.append(("aim", [aiming(p) for p in idle], True))
    anims.append(("aim_up", keys_to_frames([(0.0, carry), (AIM_TIME, aiming(base))], AIM_TIME), False))
    anims.append(("aim_down", keys_to_frames([(0.0, aiming(base)), (AIM_TIME, carry)], AIM_TIME), False))

    # strike: back up over the left shoulder, then down hard across his front
    wind = grip_at(twist(base, 22), shoulder + up * 9 - fwd * 2 + left * 3,
                   up * 0.6 - fwd * 0.8, up * 0.8 + fwd * 0.6, pole=(-0.2, 0.9, 0.1))
    blow = grip_at(twist(base, -18), shoulder + unit(fwd * 0.75 - left * 0.3 - up * 0.45) * L,
                   fwd * 0.6 - left * 0.3 - up * 0.7, fwd * 0.6 + up * 0.8, pole=(0, 0.8, -0.6))
    follow = grip_at(twist(base, -24), shoulder + unit(fwd * 0.35 - left * 0.45 - up * 0.82) * L,
                     -up * 0.8 - left * 0.4 + fwd * 0.2, fwd, pole=(0.2, 0.9, -0.4))
    strike_keys = [(0.0, carry), (0.2, wind), (STRIKE_HIT, blow), (0.45, follow), (STRIKE_TIME, carry)]
    anims.append(("strike", keys_to_frames(strike_keys, STRIKE_TIME), False))

    # raise: the arm straight up, the wand to the sky
    high = grip_at(base, shoulder + unit(up + fwd * 0.12 - left * 0.08) * L, up, -left + fwd * 0.3,
                   pole=(-0.2, 0.9, 0.0))
    mid = grip_at(base, shoulder + fwd * 14 + up * 6, up + fwd * 0.6, -left + up * 0.2,
                  pole=(-0.2, 0.9, -0.3))
    anims.append(("raise", keys_to_frames([(0.0, carry), (0.22, mid), (RAISE_TIME, high)], RAISE_TIME), False))
    anims.append(("lower", keys_to_frames([(0.0, high), (0.28, mid), (RAISE_TIME, carry)], RAISE_TIME), False))

    # throw (from the aim): drawn back past the ear, then hurled straight ahead; the hand
    # ends empty
    back = grip_at(twist(base, 28), shoulder - fwd * 5 + up * 6 + left * 1.0, fwd + up * 0.15, up,
                   pole=(-0.4, 0.6, -0.6))
    loose = grip_at(twist(base, -20), shoulder + unit(fwd - left * 0.15 + up * 0.05) * L, fwd, up,
                    pole=(0, 0.6, -0.8))
    after = fingers(hand_at(twist(base, -26), shoulder + unit(fwd * 0.6 - left * 0.35 - up * 0.7) * L,
                            fwd * 0.6 - up * 0.8, -left, pole=(0.1, 0.8, -0.6)), "open")
    throw_keys = [(0.0, aiming(base)), (0.22, back), (THROW_RELEASE, loose), (0.45, after),
                  (THROW_TIME, fingers(base, "relaxed"))]
    anims.append(("throw", keys_to_frames(throw_keys, THROW_TIME), False))

    # snap: the hand comes up beside him, middle finger pressed to the thumb, a sharp snap,
    # then the hand opens, held out, waiting
    raised = hand_at(base, shoulder + fwd * 9 + left * 5 + up * 3, up + fwd * 0.2, -left + fwd * 0.3,
                     pole=(-0.2, 0.9, -0.5))
    snap_keys = [(0.0, fingers(base, "relaxed")), (0.3, fingers(raised, "ready")),
                 (SNAP_CLICK - 0.04, fingers(raised, "ready")),
                 (SNAP_CLICK + 0.04, fingers(raised, "snapped")),
                 (0.52, fingers(raised, "snapped"))]
    wait = fingers(hand_at(base, shoulder + unit(fwd * 0.8 + left * 0.25 - up * 0.2) * L, fwd * 0.9 + up * 0.3,
                           up, pole=(-0.2, 0.9, -0.5)), "open")
    snap_keys.append((SNAP_TIME, wait))
    anims.append(("snap", keys_to_frames(snap_keys, SNAP_TIME), False))

    # catch: the wand smacks into the waiting hand, which closes on it and swings down
    wpos = tag(wait, "l_hand")[0]
    caught = grip_at(base, wpos, fwd * 0.9 + up * 0.3, up, pole=(-0.2, 0.9, -0.5))
    jolt = grip_at(base, wpos - fwd * 3 - up * 1.5, fwd * 0.8 + up * 0.2, up, pole=(-0.2, 0.9, -0.5))
    catch_keys = [(0.0, fingers(wait, "open")), (0.06, caught), (0.16, jolt), (CATCH_TIME, carry)]
    anims.append(("catch", keys_to_frames(catch_keys, CATCH_TIME), False))
    return [(n, f, FPS, loop) for n, f, loop in anims]
