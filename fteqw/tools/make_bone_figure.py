#!/usr/bin/env python3
## The Veritas - The Darkness's skeleton made visible: a figure of real bones (a PREVIEW tool;
## nothing here is part of the game).
##
## Inside the engine a skeleton is invisible: it is only a list of joints (a name, a parent and
## a resting place each), and every frame of an animation says how each joint is turned. The
## skin follows the joints it is tied to. This tool gives that skeleton a body of bones, so
## you can see it: a skull with eye sockets and a jaw, 24 vertebrae, twelve pairs of ribs and
## a breastbone, collarbones and shoulder blades, the pelvis, and the long bones of the arms
## and legs down to every knuckle of every finger and the bones of the feet.
##
## Every bone is written in code here (no downloaded model): each is a few simple solid shapes
## (rounded cones, ellipsoids, small spheres cut away for the eye sockets) blended together and
## turned into a surface. Each bone is tied to the joint that carries it in The Darkness's
## 56-joint skeleton (make_darkness.py), so it moves with every one of his animations: the
## motion-capture walk and idle, rising from and sitting on the throne, flying and all the
## Stone Wand moves.
##
## Writes models/darkness/bones.iqm (with all of his animations, in the Workshop's order) and
## textures/darkness/bone.png (old ivory).
import math
import os
import sys

import numpy as np
from PIL import Image
from skimage.measure import marching_cubes

import darkness_wand  # noqa: F401  (the model writer shapes the hands with it)
import export_workshop
import make_darkness as md

S = md.smin
STEP_SCALE = 1.7                 # coarser or finer bones (1 = finest); 1.7 keeps the model light


class Bone:
    """One bone: solid shapes blended together, tied to one joint."""

    def __init__(self, joint, step=0.22, k=0.35):
        self.joint, self.step, self.k = joint, step * STEP_SCALE, k
        self.adds, self.cuts = [], []

    def cone(self, a, b, ra, rb=None):
        self.adds.append(("cone", np.array(a, float), np.array(b, float), ra, ra if rb is None else rb))
        return self

    def ell(self, c, r):
        self.adds.append(("ell", np.array(c, float), np.array(r, float)))
        return self

    def cut(self, c, r):
        self.cuts.append((np.array(c, float), np.array(r, float)))
        return self

    def long(self, a, b, r, end=1.6):
        """A long bone: a slim shaft with knobbly ends."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        self.cone(a + d * r * 0.6, b - d * r * 0.6, r * 0.62, r * 0.55)
        self.ell(a + d * r * 0.5, [r * end * 0.75] * 3)
        self.ell(b - d * r * 0.5, [r * end * 0.7] * 3)
        return self

    def _sd(self, p):
        d = None
        for s in self.adds:
            if s[0] == "cone":
                e = md.sd_round_cone(p, s[1], s[2], s[3], s[4])
            else:
                e = md.sd_ellipsoid(p, s[1], s[2])
            d = e if d is None else S(d, e, self.k)
        for c, r in self.cuts:
            d = np.maximum(d, -md.sd_ellipsoid(p, c, r))
        return d

    def bounds(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for s in self.adds:
            if s[0] == "cone":
                r = max(s[3], s[4]) + 0.5
                for q in (s[1], s[2]):
                    lo, hi = np.minimum(lo, q - r), np.maximum(hi, q + r)
            else:
                lo, hi = np.minimum(lo, s[1] - s[2] - 0.5), np.maximum(hi, s[1] + s[2] + 0.5)
        return lo, hi

    def mesh(self):
        lo, hi = self.bounds()
        n = np.ceil((hi - lo) / self.step).astype(int) + 1
        g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * self.step for i in range(3)], indexing="ij"), -1)
        d = self._sd(g.reshape(-1, 3)).reshape(g.shape[:3])
        if d.min() >= 0:
            return None
        v, f, nrm, _ = marching_cubes(d, level=0.0, spacing=(self.step,) * 3)
        return v + lo, f, nrm             # (outside is positive, so these already face outwards)


def skeleton_bones():
    B = md.BIND
    J = md.J
    bones = []

    # ---- the skull: the dome of the cranium, the face, eye sockets, nose and the jaw
    skull = Bone("head", step=0.16, k=0.6)
    skull.ell([-0.4, 0, 33.0], [3.9, 3.2, 3.9]).ell([1.5, 0, 30.9], [2.0, 2.5, 2.7])
    skull.ell([1.6, 2.1, 31.0], [1.2, 0.9, 0.7]).ell([1.6, -2.1, 31.0], [1.2, 0.9, 0.7])   # cheekbones
    skull.cut([3.1, 1.3, 31.8], [1.15, 0.95, 0.9]).cut([3.1, -1.3, 31.8], [1.15, 0.95, 0.9])  # eye sockets
    skull.cut([3.4, 0, 30.3], [0.7, 0.45, 0.9])                                              # the nose
    bones.append(skull)
    jaw = Bone("head", step=0.15, k=0.4)
    for s in (1, -1):
        jaw.cone([2.7, 0, 27.9], [0.1, 2.15 * s, 28.9], 0.45, 0.4)      # the jawbone's curve
        jaw.cone([0.1, 2.15 * s, 28.9], [-0.3, 2.3 * s, 30.7], 0.4, 0.3)  # up to the ear
    jaw.ell([2.8, 0, 28.3], [0.7, 0.9, 0.7])                              # the chin
    for i in range(8):                                                    # teeth
        a = -1.1 + 2.2 * i / 7
        jaw.ell([2.9 - 0.5 * a * a, a, 29.05], [0.18, 0.15, 0.3])
        skull.ell([2.95 - 0.5 * a * a, a, 29.55], [0.18, 0.15, 0.3])
    bones.append(jaw)

    # ---- the spine: 5 lumbar, 12 thoracic and 7 neck vertebrae
    def spine_x(z):
        return -1.7 - 0.6 * math.sin((z + 1) / 30 * math.pi)
    levels = [(-1 + 1.45 * i, 1.25, "spine") for i in range(5)]
    levels += [(6.3 + 1.42 * i, 0.95, "spine2" if i < 6 else "chest") for i in range(12)]
    levels += [(23.4 + 0.8 * i, 0.6, "neck") for i in range(7)]
    for z, r, joint in levels:
        x = spine_x(z)
        v = Bone(joint, step=0.14, k=0.25)
        v.ell([x, 0, z], [r, r * 1.15, r * 0.42])                         # the body of the vertebra
        v.cone([x - r * 0.6, 0, z], [x - r * 2.0, 0, z - r * 0.4], r * 0.28, r * 0.18)   # spine at the back
        v.cone([x - r * 0.4, -r * 1.5, z], [x - r * 0.4, r * 1.5, z], r * 0.2)           # the side wings
        bones.append(v)

    # ---- the ribs and the breastbone
    for i in range(12):
        z = 21.8 - 1.42 * i
        width = [3.6, 4.6, 5.2, 5.6, 5.8, 5.9, 5.8, 5.6, 5.3, 4.9, 4.3, 3.6][i]
        reach = 1.0 if i < 7 else (0.75 if i < 10 else 0.45)              # how far round to the front
        joint = "chest" if i < 6 else "spine2"
        for s in (1, -1):
            rib = Bone(joint, step=0.14, k=0.15)
            pts = []
            for k in range(9):
                u = math.pi * reach * k / 8
                x = spine_x(z) + 0.4 + (5.2 - 0.2 * i) * (1 - math.cos(u)) / 2 * (1 if reach > 0.9 else 1)
                y = s * width * math.sin(u * 0.95 + 0.15)
                pts.append([x, y * (1 - 0.65 * (k / 8) ** 3 if reach > 0.9 else 1), z - 2.6 * (k / 8)])
            for a, b in zip(pts, pts[1:]):
                rib.cone(a, b, 0.26)
            bones.append(rib)
    sternum = Bone("chest", step=0.14).ell([3.4, 0, 17.6], [0.32, 0.9, 3.9]).ell([3.3, 0, 21.4], [0.4, 1.2, 0.8])
    bones.append(sternum)

    for s, side in ((1, "l"), (-1, "r")):
        sh = B[J[side + "_arm"]]
        # collarbone and shoulder blade (both move with the shoulder girdle)
        clav = Bone(side + "_clav", step=0.14)
        clav.cone([3.2, 1.1 * s, 21.9], [1.6, 4.5 * s, 22.6], 0.34).cone([1.6, 4.5 * s, 22.6], [sh[0] + 0.3, sh[1] - 0.6 * s, sh[2] + 0.6], 0.34)
        bones.append(clav)
        scap = Bone(side + "_clav", step=0.16, k=0.5)
        scap.ell([-3.2, 5.2 * s, 19.0], [0.3, 1.9, 3.0]).cone([-3.2, 3.6 * s, 21.6], [-3.4, 7.4 * s, 21.8], 0.3)
        scap.cone([-3.4, 7.4 * s, 21.8], [sh[0] - 0.6, sh[1] - 0.4 * s, sh[2]], 0.45)
        bones.append(scap)
        # the arm
        el, wr = B[J[side + "_fore"]], B[J[side + "_hand"]]
        hum = Bone(side + "_arm", step=0.16).long(sh, el, 0.62, end=1.7)
        bones.append(hum)
        fwd = np.array([0.5, 0, 0])
        bones.append(Bone(side + "_fore", step=0.14).long(el - fwd, wr - fwd * 0.8, 0.36, end=1.6))   # ulna
        bones.append(Bone(side + "_fore", step=0.14).long(el + fwd * 0.6, wr + fwd, 0.4, end=1.7))    # radius
        # the hand: wrist bones, the long bones of the palm, then every finger joint
        hand = Bone(side + "_hand", step=0.12, k=0.3)
        hand.ell([1.7, 13.1 * s, -2.9], [1.5, 0.55, 0.9])
        tips = md.FINGER_TIPS
        for f, pts in md.FINGERS.items():
            p = [np.array([x, y * s, z]) for x, y, z in pts] + [np.array(tips[f]) * np.array([1, s, 1])]
            if f != "thumb":
                hand.cone([p[0][0] - 0.3, p[0][1] + 0.1 * s, -3.4], p[0], 0.24, 0.2)
            for i in range(3):
                ph = Bone("%s_%s%d" % (side, f, i + 1), step=0.1, k=0.15)
                ph.cone(p[i], p[i + 1], 0.2 - 0.025 * i, 0.17 - 0.025 * i)
                bones.append(ph)
        bones.append(hand)
        # the leg
        hip, kn, an, toe = (B[J[side + n]] for n in ("_thigh", "_shin", "_foot", "_toe"))
        fem = Bone(side + "_thigh", step=0.17)
        fem.ell(hip, [1.0, 1.0, 1.0]).cone(hip, hip + np.array([0, 1.3 * s, -0.9]), 0.55)   # head and neck
        fem.long(hip + np.array([0, 1.1 * s, -1.4]), kn + np.array([0, 0, 0.6]), 0.75, end=1.75)
        bones.append(fem)
        bones.append(Bone(side + "_shin", step=0.14).ell(kn + np.array([1.5, 0, 0.6]), [0.45, 0.8, 1.0]))  # kneecap
        bones.append(Bone(side + "_shin", step=0.16).long(kn + np.array([0, 0, -0.6]), an + np.array([0, 0, 0.6]), 0.66, end=1.7))  # shin bone
        bones.append(Bone(side + "_shin", step=0.14).long(kn + np.array([-0.7, 1.0 * s, -1.2]), an + np.array([-0.5, 0.9 * s, 0.2]), 0.3, end=1.6))  # fibula
        foot = Bone(side + "_foot", step=0.14, k=0.4)
        foot.ell(an + np.array([-0.6, 0, -0.9]), [1.1, 0.8, 0.8]).ell(an + np.array([-1.8, 0, -2.3]), [1.0, 0.7, 0.8])
        for i in range(5):
            dy = (i - 2) * 0.55 * s
            foot.cone(an + np.array([0.8, dy * 0.4, -1.4]), toe + np.array([0, dy, 0.2]), 0.24, 0.2)
        bones.append(foot)
        toes = Bone(side + "_toe", step=0.1, k=0.1)
        for i in range(5):
            dy = (i - 2) * 0.55 * s
            toes.cone(toe + np.array([0.2, dy, 0.2]), toe + np.array([2.0 - abs(i - 1) * 0.25, dy * 1.05, -0.2]), 0.18, 0.14)
        bones.append(toes)

    # ---- the pelvis: the two wings of the hip bones, the sacrum and the ring at the front
    pel = Bone("pelvis", step=0.17, k=0.7)
    for s in (1, -1):
        pel.ell([-0.4, 3.6 * s, -2.8], [2.3, 0.6, 2.3])                   # the wing of the hip bone
        pel.cone([-2.0, 1.1 * s, -4.4], [-0.8, 3.2 * s, -3.2], 0.75)       # joined to the sacrum
        pel.cone([0.2, 3.9 * s, -4.6], [0.0, 4.3 * s, -6.6], 0.8)          # down to the hip socket
        pel.ell([0.0, 4.3 * s, -7.0], [1.1, 0.8, 1.1])                      # round the hip socket
        pel.cone([0.3, 3.9 * s, -7.4], [2.5, 0.9 * s, -8.5], 0.45)          # the front of the ring
        pel.cone([-0.5, 3.7 * s, -7.6], [-0.4, 2.6 * s, -9.3], 0.55)        # the sitting bones
        pel.cone([-0.4, 2.6 * s, -9.3], [2.5, 0.9 * s, -8.5], 0.34)
    pel.ell([-2.2, 0, -4.8], [0.9, 1.6, 2.4])                               # the sacrum
    bones.append(pel)
    return bones


def bone_texture(path, n=256):
    rng = np.random.default_rng(7)
    a = md.periodic_noise(n, 6, 4, rng)
    b = md.periodic_noise(n, 24, 2, rng)
    g = 0.78 + 0.12 * (a - 0.5) + 0.06 * (b - 0.5)
    rgb = np.stack([g * 0.98, g * 0.93, g * 0.80], -1)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB").save(path)


def main(game):
    meshes_v, meshes_f, meshes_n, meshes_w = [], [], [], []
    count = 0
    for bone in skeleton_bones():
        m = bone.mesh()
        if m is None:
            continue
        v, f, n = m
        w = np.zeros((len(v), md.NJ))
        w[:, md.J[bone.joint]] = 1.0
        meshes_f.append(f + count)
        meshes_v.append(v)
        meshes_n.append(n)
        meshes_w.append(w)
        count += len(v)
    v = np.concatenate(meshes_v)
    f = np.concatenate(meshes_f)
    n = np.concatenate(meshes_n)
    w = np.concatenate(meshes_w)
    uv = np.stack([v[:, 1] / 10.0, v[:, 2] / 10.0 + v[:, 0] / 10.0], 1)
    print("bones: %d vertices, %d triangles" % (len(v), len(f)))
    tdir = os.path.join(game, "textures", "darkness")
    os.makedirs(tdir, exist_ok=True)
    bone_texture(os.path.join(tdir, "bone.png"))
    moves = export_workshop.all_moves()
    anims = [(name, moves[name], 20, True) for name in export_workshop.ORDER]
    for i, (name, *_rest) in enumerate(anims):
        print("  anim %d %s" % (i, name))
    os.makedirs(os.path.join(game, "models", "darkness"), exist_ok=True)
    md.write_iqm(os.path.join(game, "models", "darkness", "bones.iqm"),
                 [("bones", "darkness/bone", v, f, n, uv, w)], anims)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
