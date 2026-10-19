#!/usr/bin/env python3
## The Veritas - real motion for The Darkness, from motion capture.
##
## Turns CMU motion-capture clips (read by mocap.py) into poses for The Darkness's
## skeleton (make_darkness.py), so he moves like a real person:
##   stand_up   rising from a chair       (CMU clip 113_15, "sit in chair and get up")
##   sit_down   settling back into it     (the same clip, the sitting-down part)
##   idle       breathing and shifting weight while still, looping seamlessly
##              (CMU 139_02, "shifting weight"), with a slow float added because he hovers
##   glide      a real walk, one stride looping seamlessly (CMU 35_01, "walk"), for moving slowly
##
## How a frame is carried over: every recorded joint's turn is measured from the recording's
## own resting pose (a T-pose). Each of his bones (thigh to thigh, forearm to forearm...) is
## first lined up with the recorded bone in that resting pose, then given exactly the same
## turn - twist included - so his arms, back and hands move as the person's did, without the
## leaning back and bent wrists that copying directions alone gave. The recorded hips' path moves his body; for standing up and sitting down it is
## stretched to start and end exactly where his seat and his standing place are, and the first
## and last moments blend into his own seated pose and the idle, so nothing jumps.
import math
import os

import numpy as np

import make_darkness as md
import mocap

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(HERE, "..", "reference", "mocap")
OUT_FPS = 20

# his bones, and the recorded body parts they follow: (bone, from point, to point)
MAP = [
    ("pelvis", "Hips", "Spine"),
    ("spine", "Spine", "Spine1"),
    ("chest", "Spine1", "Neck1"),
    ("neck", "Neck1", "Head"),
    ("head", "Head", "Head:end"),
]
for _s, _S in (("l", "Left"), ("r", "Right")):
    MAP += [(_s + "_clav", _S + "Shoulder", _S + "Arm"),
            (_s + "_arm", _S + "Arm", _S + "ForeArm"),
            (_s + "_fore", _S + "ForeArm", _S + "Hand"),
            (_s + "_hand", _S + "Hand", _S + "HandIndex1"),
            (_s + "_thigh", _S + "UpLeg", _S + "Leg"),
            (_s + "_shin", _S + "Leg", _S + "Foot"),
            (_s + "_foot", _S + "Foot", _S + "ToeBase"),
            (_s + "_toe", _S + "ToeBase", _S + "ToeBase:end")]

J, B = md.J, md.BIND


def _bind_dir(name):
    """Which way each of his bones points in his resting pose."""
    j = J[name]
    kids = [k for k, (_, p, _) in enumerate(md.JOINTS) if p == j]
    if name == "head":
        return np.array([0, 0, 1.0])
    if name.endswith("_toe"):
        return np.array([1.0, 0, -0.2]) / np.linalg.norm([1.0, 0, -0.2])
    if name.endswith("_foot"):
        return np.array([6.5, 0, -3.0]) / np.linalg.norm([6.5, 0, -3.0])
    if name.endswith("_hand"):
        d = B[j] - B[J[name[:2] + "fore"]]
        return d / np.linalg.norm(d)
    if name == "chest":
        d = B[J["neck"]] - B[j]
    else:
        d = B[kids[0]] - B[j]
    return d / np.linalg.norm(d)


BIND_DIR = {n: _bind_dir(n) for n, _, _ in MAP}


def _frame(d, l):
    """A rotation whose first axis is d and second lies towards l."""
    d = d / np.linalg.norm(d)
    l = l - d * (l @ d)
    l = l / np.linalg.norm(l)
    return np.stack([d, l, np.cross(d, l)], 1)


def _swing(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def _quat(m):
    """A 3x3 rotation as a quaternion (x, y, z, w)."""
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


class Source:
    """A clip, turned so the person faces forwards (+X) at a chosen moment."""

    def __init__(self, name, face_at):
        self.clip = mocap.Clip(os.path.join(CLIPS, name + ".bvh"))
        p, _ = self.raw(int(face_at * self.clip.fps))
        left = p[self.i("LeftUpLeg")] - p[self.i("RightUpLeg")]
        self.yaw = math.atan2(left[1], left[0]) - math.pi / 2     # where "left" points, less 90°
        c, s = math.cos(-self.yaw), math.sin(-self.yaw)
        self.turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def i(self, name):
        return self.clip.index[name]

    def raw(self, f):
        return self.clip.game(f)

    def rest_points(self):
        """Every named point in the recording's resting pose (game directions)."""
        if getattr(self, "_rest", None) is not None:
            return self._rest
        p, ends = self.clip.game(None)
        pts = {n: p[k] for n, k in self.clip.index.items()}
        for j, e in ends.items():
            pts[self.clip.names[j] + ":end"] = e
        self._rest = pts
        return pts

    def frame_at(self, t):
        """Points and joint turns at time t, turned to face +X."""
        f = min(int(round(t * self.clip.fps)), len(self.clip.frames) - 1)
        p, ends, rot = self.clip.game(f, rotations=True)
        pts = {n: self.turn @ p[k] for n, k in self.clip.index.items()}
        for j, e in ends.items():
            pts[self.clip.names[j] + ":end"] = self.turn @ e
        rots = {n: self.turn @ rot[k] for n, k in self.clip.index.items()}
        return pts, rots

    def points(self, t):
        """Every named point at time t (seconds), turned to face +X."""
        f = min(int(round(t * self.clip.fps)), len(self.clip.frames) - 1)
        p, ends = self.raw(f)
        pts = {n: self.turn @ p[k] for n, k in self.clip.index.items()}
        for j, e in ends.items():
            pts[self.clip.names[j] + ":end"] = self.turn @ e
        return pts


def pose_from(src, pts, rots):
    """His pose (joint turns, no body move yet) matching one recorded frame."""
    rest = src.rest_points()
    W = {"throne": np.eye(3), "root": np.eye(3)}

    def parent_world(name):
        # joints the recording has no part for (the middle of the back) simply follow
        # their parent, so look up the chain to the nearest one that was set
        par = md.JOINTS[J[name]][1]
        while md.JOINTS[par][0] not in W:
            par = md.JOINTS[par][1]
        return W[md.JOINTS[par][0]]

    for name, a, b in MAP:
        line_up = _swing(BIND_DIR[name], rest[b] - rest[a])   # his bone onto the resting one
        W[name] = rots[a] @ line_up
    p = md.pose()
    for name, _, _ in MAP:
        p[name] = _quat(parent_world(name).T @ W[name])
    # the recordings' hands are barely tracked (they flop and bend back), so the hands simply
    # carry on from the forearms, eased a little towards the palm as a relaxed hand is
    p["l_hand"] = md.q_axis((1, 0, 0), -8)
    p["r_hand"] = md.q_axis((1, 0, 0), 8)
    return p


def sample(src, t0, t1, n):
    """n frames' worth of (pose, hip position) between t0 and t1 seconds."""
    out = []
    for k in range(n):
        t = t0 + (t1 - t0) * k / max(n - 1, 1)
        pts, rots = src.frame_at(t)
        out.append((pose_from(src, pts, rots), pts["Hips"]))
    return out


def _hip_scale(src, t):
    """Recorded units to his: his hip stands 36 units above his soles."""
    pts = src.points(t)
    floor = min(pts["LeftToeBase"][2], pts["RightToeBase"][2])
    return 36.0 / (pts["Hips"][2] - floor)


PELVIS = B[J["pelvis"]] - B[J["root"]]        # where his hips hang below the body's centre


def _loop_blend(poses, lead_in, m):
    """Make a loop seamless: the last m frames fade into the motion that leads into frame 0."""
    n = len(poses)
    for i in range(m):
        w = md.ease((i + 1) / (m + 1))
        poses[n - m + i] = md.mix(poses[n - m + i], lead_in[i], w)
    return poses


def make_idle():
    """Still, breathing and shifting weight: the best-matching loop within 139_02."""
    src = Source("139_02", 2.0)
    k = _hip_scale(src, 2.0)
    dur = len(src.clip.frames) / src.clip.fps
    # find the stretch of 5-7 s whose end pose best matches its start, so the loop is seamless
    step = 0.1
    times = np.arange(1.5, dur - 0.3, step)
    sig = []
    for t in times:
        pts = src.points(t)
        h = pts["Hips"]
        sig.append(np.concatenate([pts[n] - h for n in
                                   ("Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot", "Spine1")]))
    sig = np.array(sig)
    best = None
    for a in range(len(times)):
        for b in range(a + int(5 / step), min(a + int(7 / step), len(times))):
            dist = np.linalg.norm(sig[a] - sig[b])
            if best is None or dist < best[0]:
                best = (dist, times[a], times[b])
    _, t0, t1 = best
    n = int(round((t1 - t0) * OUT_FPS))
    m = int(0.8 * OUT_FPS)
    frames = sample(src, t0, t1, n + 1)[:-1]          # the last frame would be the first again
    lead = sample(src, t0 - m / OUT_FPS, t0 - 1 / OUT_FPS, m)
    ref = np.mean([h for _, h in frames], axis=0)

    def placed(p, h, i):
        d = (h - ref) * k
        d[:2] *= 0.6                                   # keep him over his spot
        d[2] += 1.2 * math.sin(2 * math.pi * 2 * i / n)   # the hover's slow float, twice a loop
        p["T_root"] = d
        return p
    poses = [placed(p, h, i) for i, (p, h) in enumerate(frames)]
    lead = [placed(p, h, n - m + i) for i, (p, h) in enumerate(lead)]
    print("idle: %.1f-%.1f s of 139_02 (%d frames)" % (t0, t1, n))
    return _loop_blend(poses, lead, m)


WALK_CLIP = "35_01"                 # CMU subject 35, a natural, even walk


def _m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def arms_at_sides(poses, elbow=0.2):
    """Let the arms hang at his sides through a walk: each upper arm still swings forwards
    and back as the recording's did, but around straight down rather than around the
    actor's slightly raised arms, and the elbows keep only a little of their bend."""
    for s in "lr":
        arm, fore = s + "_arm", s + "_fore"
        par = md.JOINTS[J[arm]][1]
        dirs = []
        for p in poses:
            wr, _, _, _ = md.solve(p)
            dirs.append(_m(wr[J[arm]]) @ BIND_DIR[arm])
        mean = np.mean(dirs, axis=0)
        k = 1 if s == "l" else -1
        hang = np.array([0.0, 0.1 * k, -1.0])           # hanging close by his side
        fix = _swing(mean, hang / np.linalg.norm(hang))  # the average arm, back to hanging
        for p in poses:
            wr, _, _, _ = md.solve(p)
            Wp = _m(wr[par])
            p[arm] = _quat(Wp.T @ fix @ Wp @ _m(p[arm]))
            p[fore] = md.q_slerp(md.IDQ, p[fore], elbow)
    return poses


def make_glide(clip=None):
    """A real walk, one full stride (a left and a right step) looping in place."""
    clip = clip or WALK_CLIP
    src = Source(clip, 1.0)
    k = _hip_scale(src, 1.0)
    dur = len(src.clip.frames) / src.clip.fps
    ts = np.arange(0.3, dur - 0.3, 1 / 120)
    lead = np.array([(lambda p: p["LeftFoot"][0] - p["RightFoot"][0])(src.points(t)) for t in ts])
    win = 30                                           # a quarter of a second either side
    peaks = [i for i in range(win, len(lead) - win)
             if lead[i] == lead[i - win:i + win + 1].max() and lead[i] > 0.6 * lead.max()]
    t0, t1 = ts[peaks[0]], ts[peaks[1]]
    n = max(int(round((t1 - t0) * OUT_FPS)), 8)
    frames = sample(src, t0, t1, n + 1)
    h0, h1 = frames[0][1], frames[-1][1]
    zmean = np.mean([h[2] for _, h in frames])
    poses = []
    for i, (p, h) in enumerate(frames[:-1]):
        d = (h - (h0 + (h1 - h0) * i / n)) * k         # take out the walking forwards
        d[2] = (h[2] - zmean) * k
        p["T_root"] = d
        poses.append(p)
    print("glide: %.2f-%.2f s of %s (%d frames)" % (t0, t1, clip, n))
    return arms_at_sides(poses)


def make_rise(idle0, down=False, n=30):
    """Standing up from the throne (or, with down=True, sitting back onto it): 113_15.
    In the standing model's frame the seat is at SEAT_T - STAND_FROM_SEAT."""
    src = Source("113_15", 3.5)
    t0, t1 = (1.0, 2.75) if down else (4.3, 5.9)
    frames = sample(src, t0, t1, n)
    seat = md.SEAT_T - md.STAND_FROM_SEAT
    a_root, b_root = (idle0["T_root"], seat) if down else (seat, idle0["T_root"])
    ha, hb = frames[0][1], frames[-1][1]
    span = hb - ha
    poses = []
    for i, (p, h) in enumerate(frames):
        u = np.array([(h[c] - ha[c]) / span[c] if abs(span[c]) > 0.5 else i / (n - 1) for c in range(3)])
        p["T_root"] = a_root + (b_root - a_root) * u
        poses.append(p)
    # the first and last moments blend into his own seated pose and the idle
    sit = md.seated()
    sit["T_root"] = seat
    first, last = (idle0, sit) if down else (sit, idle0)
    m = int(n * 0.2)
    for i in range(n):
        if i < m:
            poses[i] = md.mix(first, poses[i], md.ease(i / m))
        elif i >= n - m:
            poses[i] = md.mix(poses[i], last, md.ease((i - (n - m) + 1) / m))
    print("%s: %.2f-%.2f s of 113_15 (%d frames)" % ("sit_down" if down else "stand_up", t0, t1, n))
    return poses


def build_all():
    """Everything make_darkness.main() needs: {name: [pose, ...]}."""
    idle = make_idle()
    return {"idle": idle, "glide": make_glide(),
            "stand_up": make_rise(idle[0]), "sit_down": make_rise(idle[0], down=True)}
