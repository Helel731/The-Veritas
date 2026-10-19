#!/usr/bin/env python3
## The Veritas - reading real motion capture (BVH files from the CMU database).
##
## The CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu) records real people moving.
## The clips used here are its "Motionbuilder-friendly" BVH conversion by Bruce Hahne
## (cgspeed.com), kept in reference/mocap/. This file reads a clip and works out, for every
## frame, where each joint of the recorded person is - turned into the game's directions
## (X forwards, Y left, Z up). retarget.py then moves The Darkness's skeleton to match.
import math

import numpy as np


class Clip:
    """One BVH recording: its joints, and every frame's joint angles."""

    def __init__(self, path):
        self.names, self.parent, self.offset, self.chans = [], [], [], []
        self.ends = {}                            # joint -> its end point offset (End Site)
        tok = open(path).read().split()
        i = 0
        stack = []
        last = -1
        while tok[i] != "MOTION":
            t = tok[i]
            if t in ("ROOT", "JOINT"):
                self.names.append(tok[i + 1])
                self.parent.append(stack[-1] if stack else -1)
                last = len(self.names) - 1
                i += 2
            elif t == "End":
                # End Site { OFFSET x y z }
                self.ends[last] = np.array([float(x) for x in tok[i + 4:i + 7]])
                i += 8
                continue
            elif t == "{":
                stack.append(last)
                i += 1
            elif t == "}":
                stack.pop()
                if stack:
                    last = stack[-1]
                i += 1
            elif t == "OFFSET":
                self.offset.append(np.array([float(x) for x in tok[i + 1:i + 4]]))
                i += 4
            elif t == "CHANNELS":
                n = int(tok[i + 1])
                self.chans.append(tok[i + 2:i + 2 + n])
                i += 2 + n
            else:
                i += 1
        nframes = int(tok[i + 2])
        self.frame_time = float(tok[i + 5])
        data = np.array([float(x) for x in tok[i + 6:]])
        self.frames = data.reshape(nframes, -1)
        self.index = {n: k for k, n in enumerate(self.names)}

    @property
    def fps(self):
        return 1.0 / self.frame_time

    def world(self, f, rotations=False):
        """The world position of every joint in frame f (BVH axes), plus end points (and,
        with rotations=True, every joint's world turn as well). f=None gives the resting pose
        the recording is measured from (every joint unturned: a T-pose, facing forwards)."""
        row = self.frames[f] if f is not None else np.zeros(self.frames.shape[1])
        c = 0
        rot = [None] * len(self.names)
        pos = [None] * len(self.names)
        for j, ch in enumerate(self.chans):
            r = np.eye(3)
            t = np.zeros(3)
            for name in ch:
                v = row[c]
                c += 1
                if name.endswith("position"):
                    t["XYZ".index(name[0])] = v
                else:
                    a = math.radians(v)
                    ca, sa = math.cos(a), math.sin(a)
                    if name[0] == "X":
                        m = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
                    elif name[0] == "Y":
                        m = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
                    else:
                        m = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
                    r = r @ m
            p = self.parent[j]
            local_t = self.offset[j] + t
            if p < 0:
                rot[j] = r
                pos[j] = local_t
            else:
                rot[j] = rot[p] @ r
                pos[j] = pos[p] + rot[p] @ local_t
        ends = {j: pos[j] + rot[j] @ e for j, e in self.ends.items()}
        if rotations:
            return np.array(pos), ends, rot
        return np.array(pos), ends

    # CMU's X is the person's left, Y up, Z forwards; the game's X is forwards, Y left, Z up
    AXES = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], dtype=np.float64)

    def game(self, f, rotations=False):
        """Like world(), but in the game's directions."""
        pos, ends, rot = self.world(f, rotations=True)
        g = lambda p: np.stack([p[..., 2], p[..., 0], p[..., 1]], -1)
        out = (g(pos), {j: g(e) for j, e in ends.items()})
        if rotations:
            C = self.AXES
            out += ([C @ r @ C.T for r in rot],)
        return out
