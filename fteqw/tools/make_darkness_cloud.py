#!/usr/bin/env python3
## The Veritas - The Darkness as a living cloud of darkness (a PROPOSAL; not used by the game yet).
##
## The user's direction: no body at all. The Darkness is a cloud of darkness, a boiling mass of
## it, with his two golden eyes burning inside, and the Stone Wand held floating within it.
## When he takes the throne, the cloud settles over the seat and spills down it.
##
## How the cloud is made: a few dozen soft round "puffs" are piled into a tall, uneven column
## (denser in the middle, ragged at the edges) and their combined density is sampled on a grid.
## Surfaces are cut through that density at several levels, giving shells nested inside each
## other like the layers of a real cloud: the innermost is the dense dark heart, the outer ones
## are thinner mist. Each shell is drawn see-through by the shader, so you look into the cloud
## rather than at a surface. A small skeleton of "billow" joints sits among the puffs; the
## shells follow them, and as the joints drift the cloud swells, rolls and churns.
##
## Writes models/darkness/darkness_cloud.iqm:
##   anims 0 drift    floating free, slowly boiling (loops)
##         1 settled  sunk onto the throne's seat, spread and spilling down it (loops)
## and textures for the shader (see reference/proposals/darkness_cloud.shader).
import math
import os
import sys

import numpy as np
from skimage.measure import marching_cubes

import darkness_wand  # noqa: F401  (loaded before the skeleton is swapped; the model writer uses it)
import make_darkness as md
import make_stone_wand as sw

RNG_SEED = 2026
SHELLS = (1.1, 0.8, 0.58, 0.4, 0.27, 0.17)    # density levels, dense heart to thin edge
BILLOWS = 9                                      # joints that make the cloud churn
EYE_Y, EYE_Z, EYE_X = 2.2, 20.0, 9.5            # the eyes, at the front of the dark heart
WAND_AT = np.array([12.5, 0.0, 2.0])            # the wand, floating in the front of the cloud


def puffs(rng):
    """The puffs that make up the cloud: (centre, radius). Many small, lumpy puffs, so the
    surface billows like a real cloud's cauliflower edge rather than a smooth shape."""
    out = []
    for i in range(70):                                             # the body of the cloud
        z = rng.uniform(-32, 30)
        spread = 8 + 6 * math.cos((z - 2) / 40 * math.pi / 1.6)     # widest around the middle
        a = rng.uniform(0, 2 * math.pi)
        r = abs(rng.normal(0, spread * 0.6))
        c = np.array([r * math.cos(a) * 0.8, r * math.sin(a), z])
        out.append((c, rng.uniform(5.0, 9.0)))
    for i in range(60):                                             # billows round the outside
        z = rng.uniform(-34, 32)
        spread = 13 + 6 * math.cos((z - 2) / 40 * math.pi / 1.6)
        a = rng.uniform(0, 2 * math.pi)
        c = np.array([spread * math.cos(a) * 0.8, spread * math.sin(a), z])
        out.append((c, rng.uniform(3.0, 6.0)))
    for i in range(10):                                             # a few wisps torn free
        a = rng.uniform(0, 2 * math.pi)
        z = rng.uniform(-20, 36)
        c = np.array([20 * math.cos(a) * 0.8, 20 * math.sin(a), z])
        out.append((c, rng.uniform(2.5, 4.0)))
    return out


def density(p, ps):
    d = np.zeros(p.shape[:-1])
    for c, r in ps:
        d += np.exp(-np.sum((p - c) ** 2, -1) / (r * r))
    return d


def noise(p, rng_seed=7):
    """A little lumpy noise, so every shell has its own billows."""
    out = np.zeros(p.shape[:-1])
    rng = np.random.default_rng(rng_seed)
    for k in range(6):
        f = rng.normal(0, 0.16 * (k + 1), 3)
        out += np.sin(p @ f + rng.uniform(0, 6.3)) / (k + 1)
    return out


def build_shells():
    rng = np.random.default_rng(RNG_SEED)
    ps = puffs(rng)
    step = 2.4
    xs = np.arange(-34, 34, step)
    zs = np.arange(-50, 46, step)
    g = np.stack(np.meshgrid(xs, xs, zs, indexing="ij"), -1)
    dens = density(g, ps) * (1 + 0.32 * noise(g))
    shells = []
    for lvl in SHELLS:
        v, f, n, _ = marching_cubes(dens, level=lvl, spacing=(step, step, step))
        v = v + np.array([xs[0], xs[0], zs[0]])
        f = f[:, ::-1]                        # outward-facing triangles
        n = -n
        shells.append((v, f, n))
        print("cloud shell at %.2f: %d triangles" % (lvl, len(f)))
    return shells, ps


def billow_joints(rng):
    """The joints that churn the cloud: placed through its height."""
    out = []
    for i in range(BILLOWS):
        z = -30 + 60 * i / (BILLOWS - 1)
        a = rng.uniform(0, 2 * math.pi)
        out.append(np.array([5 * math.cos(a), 5 * math.sin(a), z]))
    return out


def use_cloud_skeleton(points):
    """A skeleton of its own: throne, root, the billow joints, the eyes and the wand."""
    joints = [("throne", -1, (0.0, 0.0, 0.0)), ("root", 0, (0.0, 0.0, 0.0))]
    for i, p in enumerate(points):
        joints.append(("billow%d" % i, 1, tuple(p)))
    joints.append(("eyes", 1, (EYE_X, 0.0, EYE_Z)))
    joints.append(("wand", 1, tuple(WAND_AT)))
    md.JOINTS = joints
    md.J = {n: i for i, (n, _, _) in enumerate(joints)}
    md.NJ = len(joints)
    md.BIND = np.array([p for _, _, p in joints], dtype=np.float64)
    md.PARENT = [p for _, p, _ in joints]
    md.LOCAL_OFS = np.array([md.BIND[i] - (md.BIND[md.PARENT[i]] if md.PARENT[i] >= 0 else 0)
                             for i in range(md.NJ)])
    md.TAG_ROT = {}


def weights(v, points):
    d = np.stack([np.linalg.norm(v - p, axis=1) for p in points], 1)
    w = np.exp(-(d / 14.0) ** 2)
    w /= w.sum(1, keepdims=True) + 1e-9
    full = np.zeros((len(v), md.NJ))
    for i in range(len(points)):
        full[:, md.J["billow%d" % i]] = w[:, i]
    return full


def planar_uv(v):
    return np.stack([v[:, 1] / 48.0 + 0.5, v[:, 2] / 48.0 + 0.5], 1)


def eyes_mesh():
    verts, faces = [], []
    for side in (1, -1):
        base = len(verts)
        verts.append((EYE_X + 0.15, side * EYE_Y, EYE_Z))
        for i in range(14):
            u = 2 * math.pi * i / 14
            ex = math.cos(u)
            ey = math.sin(u) * (0.5 + 0.5 * (1 - ex * ex))
            verts.append((EYE_X, side * EYE_Y + side * ex * 0.85, EYE_Z + ey * 0.33 + 0.12 * ex * side * 0))
        for i in range(14):
            faces.append((base, base + 1 + i, base + 1 + (i + 1) % 14))
    v = np.array(verts, dtype=np.float64)
    w = np.zeros((len(v), md.NJ))
    w[:, md.J["eyes"]] = 1
    n = np.tile([1.0, 0, 0], (len(v), 1))
    return v, np.array(faces), n, np.zeros((len(v), 2)), w


def wand_mesh():
    v, f = sw.build()
    v = v - np.array([0, 0, sw.LENGTH / 2])          # turning about its middle
    flat = f.reshape(-1)
    vv = v[flat] + WAND_AT
    ff = np.arange(len(flat)).reshape(-1, 3)
    fn = np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    import darkness_body as db
    uv = db.atlas_layout(len(f), 1024)
    w = np.zeros((len(vv), md.NJ))
    w[:, md.J["wand"]] = 1
    return vv, ff, np.repeat(fn, 3, axis=0), uv, w


def drift(t, points, settled=False):
    """One moment of the cloud's churning (t from 0 to 1 round the loop)."""
    p = md.pose()
    tau = 2 * math.pi
    for i, b in enumerate(points):
        ph = i * 1.7
        off = np.array([2.2 * math.sin(tau * t + ph), 2.2 * math.cos(tau * t * 2 + ph * 0.7),
                        1.8 * math.sin(tau * t * 1 + ph * 1.3)])
        if settled:
            # sink towards the seat, the lower part spreading forwards and down the steps
            h = (b[2] + 30) / 60
            off += np.array([6 + 10 * (1 - h), 0, -14 - 10 * (1 - h)])
        p["T_billow%d" % i] = off
        p["billow%d" % i] = md.q_axis((math.sin(ph), math.cos(ph), 0.3), 8 * math.sin(tau * t + ph))
    p["T_root"] = np.array([0, 0, (0 if settled else 1.5) * math.sin(tau * t)])
    if settled:
        p["T_eyes"] = np.array([0, 0, -12.0])
        p["T_wand"] = np.array([2.0, 0, -10.0])
    p["eyes"] = md.q_axis((0, 0, 1), 4 * math.sin(tau * t))
    # the wand turns slowly upright inside him, star down, swaying
    p["wand"] = md.q_mul(md.q_axis((0, 0, 1), 360 * t), md.q_axis((1, 0, 0), 180 + 12 * math.sin(tau * t * 2)))
    return p


def _solve_with_offsets():
    """md.solve only moves the root and throne; the cloud's joints move too."""
    orig = md.solve

    def solve(p):
        wr = [None] * md.NJ
        wp = np.zeros((md.NJ, 3))
        loc_r, loc_t = [], []
        for i, (name, par, _) in enumerate(md.JOINTS):
            lr = p.get(name, md.IDQ)
            lt = md.LOCAL_OFS[i].copy() + np.asarray(p.get("T_" + name, np.zeros(3)))
            loc_r.append(lr)
            loc_t.append(lt)
            if par < 0:
                wr[i], wp[i] = lr, lt
            else:
                wr[i] = md.q_mul(wr[par], lr)
                wp[i] = wp[par] + md.q_rot(wr[par], lt)
        return wr, wp, loc_r, loc_t
    md.solve = solve
    return orig


def main(game):
    shells, ps = build_shells()
    rng = np.random.default_rng(RNG_SEED + 1)
    points = billow_joints(rng)
    use_cloud_skeleton(points)
    _solve_with_offsets()
    meshes = []
    for k, (v, f, n) in enumerate(shells):
        meshes.append(("cloud%d" % (k + 1), "darkness/cloud%d" % (k + 1), v, f, n, planar_uv(v), weights(v, points)))
    meshes.append(("wand", "darkness/wand", *wand_mesh()))
    meshes.append(("eyes", "darkness/eyes", *eyes_mesh()))
    frames = [drift(i / 80, points) for i in range(80)]
    settled = [drift(i / 80, points, settled=True) for i in range(80)]
    md.write_iqm(os.path.join(game, "models", "darkness", "darkness_cloud.iqm"), meshes,
                 [("drift", frames, 20, True), ("settled", settled, 20, True)], joints_used=md.NJ)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "veritas")
