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
## THE SHAPE (the user's latest direction): the cloud keeps the silhouette of the engine's own
## base player model, LibreQuake's progs/player.mdl (BSD; a copy is in
## reference/librequake_player/), standing, without its gun, scaled to The Darkness's height.
## The model's inside is filled, softened and roughened with small billows, and the shells are
## cut through that, so the cloud stands in the player's outline. Its churning joints sit at the
## head, chest, hips, hands, knees and feet, so the outline holds while the cloud boils, and the
## settled form bends the knees to sit.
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



# ------------------------------------------------------------------ the player's silhouette
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYER_MDL = os.path.join(HERE, "..", "reference", "librequake_player", "player.mdl")
PLAYER_FRAME = 12                 # "stand1", the player standing
PLAYER_SCALE = 1.5                # the player is 51 units tall; The Darkness about 77
PLAYER_SHELLS = (0.80, 0.55, 0.36, 0.22, 0.12)


def load_mdl(path, frame):
    """One frame of a Quake MDL model: (vertices, triangles)."""
    import struct
    d = open(path, "rb").read()
    h = struct.unpack("<4si3f3ff3f8if", d[:84])
    scale, trans = np.array(h[2:5]), np.array(h[5:8])
    nskins, sw_, sh_, nv, nt, nf = h[12:18]
    o = 84
    for _ in range(nskins):
        t = struct.unpack("<i", d[o:o + 4])[0]
        o += 4
        if t == 0:
            o += sw_ * sh_
        else:
            n = struct.unpack("<i", d[o:o + 4])[0]
            o += 4 + 4 * n + n * sw_ * sh_
    o += nv * 12
    tris = np.array(struct.unpack("<%di" % (nt * 4), d[o:o + nt * 16])).reshape(nt, 4)[:, 1:]
    o += nt * 16
    frames = []
    for _ in range(nf):
        t = struct.unpack("<i", d[o:o + 4])[0]
        o += 4
        groups = 1
        if t != 0:
            groups = struct.unpack("<i", d[o:o + 4])[0]
            o += 4 + 8 + 4 * groups
        for _ in range(groups):
            o += 24
            v = np.frombuffer(d[o:o + nv * 4], dtype=np.uint8).reshape(nv, 4)[:, :3].astype(float)
            o += nv * 4
            frames.append(v * scale + trans)
    return frames[frame], tris


def body_without_gun(v, tris):
    """The player's own body: the gun (its parts reach out in front of the chest) is left out."""
    parent = list(range(len(v)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tris:
        parent[root(t[0])] = root(t[1])
        parent[root(t[1])] = root(t[2])
    seen = {}
    for i, p in enumerate(np.round(v, 2)):
        k = tuple(p)
        if k in seen:
            parent[root(i)] = root(seen[k])
        else:
            seen[k] = i
    comp = np.array([root(i) for i in range(len(v))])
    keep = set()
    for c in set(comp):
        pts = v[comp == c]
        if pts[:, 0].max() < 12.0:                    # the gun's parts reach x > 12
            keep.add(c)
    return tris[[comp[t[0]] in keep for t in tris]]


def winding(points, v, tris, chunk=4000):
    """How many times the surface wraps round each point (about 1 inside, 0 outside)."""
    a, b, c = v[tris[:, 0]], v[tris[:, 1]], v[tris[:, 2]]
    out = np.zeros(len(points))
    for s0 in range(0, len(points), chunk):
        p = points[s0:s0 + chunk, None, :]
        A, B, C = a[None] - p, b[None] - p, c[None] - p
        la, lb, lc = (np.linalg.norm(X, axis=2) for X in (A, B, C))
        det = np.einsum("ijk,ijk->ij", A, np.cross(B, C))
        den = la * lb * lc + np.einsum("ijk,ijk->ij", A, B) * lc + \
            np.einsum("ijk,ijk->ij", B, C) * la + np.einsum("ijk,ijk->ij", C, A) * lb
        out[s0:s0 + chunk] = np.arctan2(det, den).sum(1) / (2 * math.pi)
    return np.abs(out)


def build_player_shells():
    from scipy.ndimage import gaussian_filter
    v, tris = load_mdl(PLAYER_MDL, PLAYER_FRAME)
    tris = body_without_gun(v, tris)
    v = v * PLAYER_SCALE
    step = 2.1
    xs = np.arange(-34, 30, step)
    ys = np.arange(-30, 24, step)
    zs = np.arange(-44, 46, step)
    g = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1)
    inside = (winding(g.reshape(-1, 3), v, tris) > 0.5).reshape(g.shape[:3]).astype(float)
    dens = gaussian_filter(inside, 1.0)
    # small billows all over the surface, so the outline boils like cloud
    rng = np.random.default_rng(RNG_SEED)
    used = np.unique(tris)
    for _ in range(260):
        c = v[rng.choice(used)] + rng.normal(0, 1.0, 3)
        r = rng.uniform(2.0, 4.5)
        dens += 0.55 * np.exp(-np.sum((g - c) ** 2, -1) / (r * r))
    dens *= 1 + 0.22 * noise(g)
    shells = []
    for lvl in PLAYER_SHELLS:
        sv, sf, sn, _ = marching_cubes(dens, level=lvl, spacing=(step, step, step))
        sv = sv + np.array([xs[0], ys[0], zs[0]])
        shells.append((sv, sf[:, ::-1], -sn))
        print("player-shaped cloud shell at %.2f: %d triangles" % (lvl, len(sf)))
    # where the body's parts are, for the churning joints, the eyes and the wand
    used_v = v[used]
    x, y, z = used_v.T

    def centre(m):
        return used_v[m].mean(0)
    parts = {"head": centre(z > 26), "chest": centre((z > 8) & (z < 26) & (x < 5)),
             "hips": centre((z > -9) & (z < 8)), "hands": centre((z > 0) & (z < 22) & (x > 5)),
             "l_knee": centre((z < -9) & (z > -26) & (y > -3)), "r_knee": centre((z < -9) & (z > -26) & (y <= -3)),
             "l_foot": centre((z <= -26) & (y > -3)), "r_foot": centre((z <= -26) & (y <= -3))}
    head = used_v[z > 26]
    eye = np.array([head[:, 0].max() - 0.4, parts["head"][1], parts["head"][2] + 1.0])
    return shells, parts, eye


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


def weights(v, points, reach=14.0):
    d = np.stack([np.linalg.norm(v - p, axis=1) for p in points], 1)
    w = np.exp(-(d / reach) ** 2)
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


def drift(t, points, settled=False, sit=None, churn=2.2):
    """One moment of the cloud's churning (t from 0 to 1 round the loop). sit: for the
    player-shaped cloud, how far each churning joint moves to sit on the throne."""
    p = md.pose()
    tau = 2 * math.pi
    for i, b in enumerate(points):
        ph = i * 1.7
        off = np.array([churn * math.sin(tau * t + ph), churn * math.cos(tau * t * 2 + ph * 0.7),
                        churn * 0.8 * math.sin(tau * t * 1 + ph * 1.3)])
        if settled and sit is not None:
            off += sit[i]
        elif settled:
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


SHAPE = "player"        # "player": the base player model's outline; "free": a formless cloud

# sitting on the throne: how far each part of the player-shaped cloud moves (units)
SIT = {"head": (-2, 0, -14), "chest": (-2, 0, -14), "hips": (-3, 0, -16), "hands": (4, 0, -14),
       "l_knee": (10, 0, -4), "r_knee": (10, 0, -4), "l_foot": (12, 0, -6), "r_foot": (12, 0, -6)}


def main_player(game):
    global EYE_X, EYE_Y, EYE_Z, WAND_AT
    shells, parts, eye = build_player_shells()
    names = list(parts)
    points = [parts[n] for n in names]
    EYE_X, EYE_Y, EYE_Z = eye[0], 2.0, eye[2]
    WAND_AT = parts["hands"] + np.array([1.5, 0, 0])
    use_cloud_skeleton(points)
    _solve_with_offsets()
    meshes = []
    for k, (v, f, n) in enumerate(shells):
        meshes.append(("cloud%d" % (k + 1), "darkness/cloud%d" % (k + 1), v, f, n, planar_uv(v),
                       weights(v, points, reach=9.0)))
    meshes.append(("wand", "darkness/wand", *wand_mesh()))
    meshes.append(("eyes", "darkness/eyes", *eyes_mesh()))
    sit = [np.array(SIT[n], dtype=float) for n in names]
    frames = [drift(i / 80, points, churn=1.0) for i in range(80)]
    settled = [drift(i / 80, points, settled=True, sit=sit, churn=1.0) for i in range(80)]
    for p in settled:
        p["T_eyes"] = np.array(SIT["head"], dtype=float)
        p["T_wand"] = np.array(SIT["hands"], dtype=float)
    md.write_iqm(os.path.join(game, "models", "darkness", "darkness_cloud.iqm"), meshes,
                 [("drift", frames, 20, True), ("settled", settled, 20, True)], joints_used=md.NJ)


def main(game):
    if SHAPE == "player":
        return main_player(game)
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
