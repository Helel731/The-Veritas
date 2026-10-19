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
##   5. Give him two small almond eyes lying in the face's own eye sockets; they glow by the
##      standard engine shading (an added golden colour).
##   6. Paint his skin texture onto the mesh's own layout (bake_skin), for the standard
##      Quake-style model rendering: a lit, partly see-through skin.
##   7. Make the darkness that moves inside him (make_within): two seamless textures built
##      from LibreQuake's sky_galx and sky5_dismal, which the shader scrolls beneath the skin.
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
EYE_W, EYE_H = 1.4, 0.55      # almond width and height (units; 32 = 1 m)
EYE_Y, EYE_Z = 1.75, 32.05     # the centre of each eye socket (read off the mesh's face)
EYE_PROUD = 0.12               # how far the almond stands out of the socket
# the corners of the left eye socket on the mesh (y, z, x): inner, outer, below, above
SOCKET = [(0.80, 32.65, 2.64), (2.89, 32.47, 1.38), (2.54, 31.08, 1.86), (2.38, 33.39, 2.12)]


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
         (J["spine"], P[J["spine"]], P[J["spine2"]]),
         (J["spine2"], P[J["spine2"]], P[J["chest"]]),
         (J["chest"], P[J["chest"]], P[J["neck"]]),
         (J["neck"], P[J["neck"]], P[J["head"]]),
         (J["head"], P[J["head"]], P[J["head"]] + up * 8)]
    for s in "lr":
        sh, el, wr = P[J[s + "_arm"]], P[J[s + "_fore"]], P[J[s + "_hand"]]
        hip, kn, an = P[J[s + "_thigh"]], P[J[s + "_shin"]], P[J[s + "_foot"]]
        hand_dir = (wr - el) / np.linalg.norm(wr - el)
        cl, toe = P[J[s + "_clav"]], P[J[s + "_toe"]]
        b += [(J[s + "_clav"], cl, sh), (J[s + "_arm"], sh, el), (J[s + "_fore"], el, wr),
              (J[s + "_hand"], wr, wr + hand_dir * 7),
              (J[s + "_thigh"], hip, kn), (J[s + "_shin"], kn, an),
              (J[s + "_foot"], an, toe), (J[s + "_toe"], toe, toe + np.array([3.2, 0, -0.6]))]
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
        if name[2:] in ("thigh", "shin", "foot", "toe"):
            allow[:, k] &= z < -1.0
        if name[2:] == "clav":
            allow[:, k] &= (np.abs(y) > 2.0) & (z > 16.0)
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
        for end, par in ((s + "_hand", s + "_fore"), (s + "_foot", s + "_shin"), (s + "_toe", s + "_shin")):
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


def _ramp(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)


def _seg_t(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / float(ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


def finger_weights(v, wj):
    """Share each hand's skin out to its fingers and thumb (three joints each), so the hands
    can grip, point, spread and snap like real hands. Measured on the mesh in the skeleton's
    resting pose: the hands hang down, palms towards the thighs, thumbs forwards; the
    knuckles are at about height -6.4. Each point of a finger follows the finger whose bones
    it lies closest to, blended softly across each joint."""
    J = md.J
    wj = wj.copy()
    for s, k in (("l", 1), ("r", -1)):
        hand = wj[:, J[s + "_hand"]].copy()
        on = hand > 0
        p = v[on]
        best = np.full(len(p), 1e9)
        share = np.zeros((len(p), 15))           # 5 fingers x 3 joints
        names = []
        dists = []
        for fi, (f, pts) in enumerate(md.FINGERS.items()):
            chain = [np.array([x, y * k, z]) for x, y, z in pts]
            tip = np.array(md.FINGER_TIPS[f]) * np.array([1, k, 1])
            ends = chain[1:] + [tip]
            segs = [_seg_t(p, a, b) for a, b in zip(chain, ends)]
            d = np.min([sd for sd, _ in segs], axis=0)
            dists.append(d)
            # soft blending between the finger's own three joints
            w = np.stack([np.exp(-(sd - d) * 5.0) for sd, _ in segs], 1)
            share[:, fi * 3:fi * 3 + 3] = w / w.sum(1, keepdims=True)
            names += ["%s_%s%d" % (s, f, i + 1) for i in range(3)]
        dists = np.stack(dists, 1)
        pick = np.argmin(dists, 1)
        # how much the point belongs to the fingers rather than the palm: below the
        # knuckles for the four fingers, out along the thumb for the thumb
        x, z = p[:, 0], p[:, 2]
        out_f = _ramp(-z, 5.9, 6.7)
        out_t = _ramp(x, 4.3, 5.1) * _ramp(z, -6.9, -6.2)
        amount = np.where(pick == 0, out_t, out_f) * (dists[np.arange(len(p)), pick] < 1.6)
        sel = np.zeros_like(share)
        for fi in range(5):
            m = pick == fi
            sel[m, fi * 3:fi * 3 + 3] = share[m, fi * 3:fi * 3 + 3]
        idx = np.nonzero(on)[0]
        for c, n in enumerate(names):
            wj[idx, J[n]] += hand[on] * amount * sel[:, c]
        wj[idx, J[s + "_hand"]] = hand[on] * (1 - amount)
    return wj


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


def atlas_layout(nt, res=1024, margin=2.0):
    """Our own texture layout: the mesh's built-in ones are squashed almost flat, so every
    triangle gets its own small patch of the texture, two triangles to a square. (The skin is
    painted from each point's place on the body, so neighbouring triangles still match.)"""
    cells = int(math.ceil(math.sqrt((nt + 1) // 2)))
    size = res / cells
    m = margin / size                         # the gap kept around each triangle, in cell units
    uv = np.zeros((nt, 3, 2))
    for t in range(nt):
        c = t // 2
        cx, cy = c % cells, c // cells
        if t % 2 == 0:
            corners = ((m, m), (1 - 2 * m, m), (m, 1 - 2 * m))
        else:
            corners = ((1 - m, 1 - m), (2 * m, 1 - m), (1 - m, 2 * m))
        for k, (u, w) in enumerate(corners):
            uv[t, k] = ((cx + u) * size / res, (cy + w) * size / res)
    return uv.reshape(-1, 2)


def build_body():
    """The Darkness's body: (verts, faces, normals, uvs, weights) in the skeleton's bind pose.
    Each triangle has its own three corners here, so it can have its own patch of texture."""
    v, f, _ = load_mesh()
    src = md.BIND.copy()
    for name, p in _mirror(SRC).items():
        src[md.J[name]] = p
    for s in "lr":                             # the toes sit where the mesh's feet put them
        src[md.J[s + "_toe"]] = src[md.J[s + "_foot"]] + md.BIND[md.J[s + "_toe"]] - md.BIND[md.J[s + "_foot"]]
    wj = skin_weights(v, src)
    v = repose(v, wj, src, md.BIND)
    wj = finger_weights(v, wj)                # the fingers and thumbs can bend
    n = smooth_normals(v, f)                  # smooth shading, worked out before the split
    flat = f.reshape(-1)
    faces = np.arange(len(flat)).reshape(-1, 3)
    return v[flat], faces, n[flat], atlas_layout(len(f)), wj[flat]


def build_eyes(body_v=None):
    """Two small filled almonds lying in the eye sockets, following the socket's slope, and
    following the head. They glow golden (darkness.shader adds the colour on top)."""
    # the socket's surface, as a plane: x = a + b*|y| + c*z, fitted to its four corners
    A = np.array([[1, y, z] for y, z, _ in SOCKET])
    a, b, c = np.linalg.lstsq(A, np.array([x for _, _, x in SOCKET]), rcond=None)[0]

    def surface(y, z):
        return a + b * abs(y) + c * z

    verts, faces, nrm, uvs = [], [], [], []
    cols = 16
    tilt = math.radians(6)                   # the outer corner lifted a little
    for side in (1, -1):
        y0, z0 = side * EYE_Y, EYE_Z
        base = len(verts)
        verts.append((surface(y0, z0) + EYE_PROUD + 0.1, y0, z0))     # the domed middle
        nrm.append((1, 0, 0))
        uvs.append((0.5, 0.5))
        for i in range(cols):
            u = 2 * math.pi * i / cols
            ex = math.cos(u)
            ey = math.sin(u) * (0.5 + 0.5 * (1 - ex * ex))
            oy, oz = ex * EYE_W / 2, ey * EYE_H / 2
            ry = oy * math.cos(tilt) - oz * math.sin(tilt)
            rz = oy * math.sin(tilt) + oz * math.cos(tilt)
            y, z = y0 + side * ry, z0 + rz
            verts.append((surface(y, z) + EYE_PROUD, y, z))
            nrm.append((1, 0, 0))
            uvs.append((0.5 + ex * 0.5, 0.5 + ey * 0.5))
        for i in range(cols):
            faces.append((base, base + 1 + i, base + 1 + (i + 1) % cols))
    verts = np.array(verts, dtype=np.float64)
    wj = np.zeros((len(verts), md.NJ))
    wj[:, md.J["head"]] = 1.0
    return verts, np.array(faces), np.array(nrm, dtype=np.float64), np.array(uvs, dtype=np.float64), wj


# ------------------------------------------------------------------ the skin texture
def _noise3(p, scale, seed):
    """Smooth 3D value noise (0..1) at points p, with features about 1/scale units apart."""
    rng = np.random.default_rng(seed)
    lat = rng.random((64, 64, 64))
    q = p * scale
    i0 = np.floor(q).astype(int)
    t = q - i0
    t = t * t * (3 - 2 * t)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + w * lat[(i0[:, 0] + dx) % 64, (i0[:, 1] + dy) % 64, (i0[:, 2] + dz) % 64]
    return out


def _fbm(p, scale, octaves, seed):
    tot, amp, out = 0.0, 1.0, 0.0
    for o in range(octaves):
        out = out + amp * _noise3(p, scale * 2 ** o, seed + o)
        tot += amp
        amp *= 0.5
    return out / tot


def texel_positions(v, f, uv, res):
    """For each texel of a per-triangle texture layout, the point on the model it covers
    (and which texels are covered), spread out a few texels so no seams show."""
    pos = np.zeros((res, res, 3))
    have = np.zeros((res, res), dtype=bool)
    for tri in f:
        a, b, c = uv[tri] * res
        lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        lo = np.clip(lo, 0, res - 1)
        hi = np.clip(hi, 0, res - 1)
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1) + 0.5, np.arange(lo[1], hi[1] + 1) + 0.5)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        l3 = 1 - l1 - l2
        inside = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not inside.any():
            continue
        px = (xs[inside] - 0.5).astype(int)
        py = (ys[inside] - 0.5).astype(int)
        p3 = l1[inside, None] * v[tri[0]] + l2[inside, None] * v[tri[1]] + l3[inside, None] * v[tri[2]]
        pos[py, px] = p3
        have[py, px] = True
    # spread the painted islands out a few texels, so no dark seams show at their edges
    for _ in range(3):
        grow = np.zeros_like(have)
        acc = np.zeros_like(pos)
        cnt = np.zeros((res, res))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(have, dy, 0), dx, 1)
            acc += np.roll(np.roll(pos, dy, 0), dx, 1) * sh[..., None]
            cnt += sh
        new = (~have) & (cnt > 0)
        pos[new] = acc[new] / cnt[new, None]
        have |= new
    return pos, have


def bake_skin(v, f, uv, folder, res=1024):
    """Paint The Darkness's skin onto the mesh's own texture layout, working from each
    point's place on the body (so the pattern flows across the layout's seams):
      darkness_body.png       the skin: deep grey-violet shadow, mottled like slow smoke,
                              darker in thin cracks
    """
    pos, have = texel_positions(v, f, uv, res)
    pts = pos[have] + 100.0                       # (positive, for the noise lattice)
    smoke = _fbm(pts, 0.09, 4, 11)                # broad, slow billows
    grain = _fbm(pts, 0.6, 2, 31)                 # fine grain
    vein = np.abs(_fbm(pts, 0.16, 3, 51) - 0.5)   # thin wandering cracks (where this is near 0)
    crack = np.clip(1 - vein / 0.045, 0, 1) ** 2
    shade = 0.13 + 0.10 * (smoke - 0.5) * 2 + 0.03 * (grain - 0.5) * 2 - 0.05 * crack
    skin = np.stack([shade * 0.92, shade * 0.88, shade * 1.15], -1)
    # how solid the skin is: mostly solid, thinner along the cracks and where the mist is
    # densest, so the moving darkness inside him (make_within) shows through there
    solid = np.clip(0.85 - 0.6 * crack - 0.35 * np.clip((smoke - 0.55) / 0.25, 0, 1), 0.2, 0.9)
    skin = np.concatenate([skin, solid[:, None]], axis=1)
    from PIL import Image
    os.makedirs(folder, exist_ok=True)
    for name, data, fill, mode in (("darkness_body.png", skin, (0.1, 0.09, 0.12, 0.85), "RGBA"),):
        img = np.zeros((res, res, len(fill)))
        img[:] = fill
        img[have] = data
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), mode).save(os.path.join(folder, name))
    print("wrote darkness_body.png into", folder)


def make_within(folder):
    """The darkness moving inside him: two seamless, tiling textures made from LibreQuake's
    skies (BSD licence; the sources are in reference/librequake_skies/):
      darkness_within.png  the deep layer: sky_galx's glowing nebula and stars, with
                           sky5_dismal's soft overcast laid in, tinted dark violet
      darkness_smoke.png   the drifting layer: sky5_dismal's ragged clouds as dark violet
                           smoke, see-through in the gaps between them
    darkness.shader maps both through the body from the viewer's angle and scrolls them
    slowly in different directions; because they tile, the movement loops forever without
    a seam."""
    from PIL import Image
    src = os.path.join(HERE, "..", "reference", "librequake_skies")
    galx = np.asarray(Image.open(os.path.join(src, "sky_galx_fbr.png")).convert("RGB")).astype(float) / 255
    dism = np.asarray(Image.open(os.path.join(src, "sky5_dismal.png")).convert("RGB")).astype(float) / 255
    deep = galx[:, 128:]                          # each Quake sky is two tiling halves:
    over = dism[:, 128:]                          # the right one is the far layer,
    rag = dism[:, :128]                           # the left the near one (black = a gap)
    over_l = over.mean(-1, keepdims=True)
    within = np.clip(deep * 1.45 + over_l * np.array([0.10, 0.07, 0.17]), 0, 1)
    rag_l = rag.mean(-1, keepdims=True)
    gap = rag.max(-1) < 0.02
    smoke_rgb = np.clip(rag_l * np.array([0.22, 0.18, 0.30]), 0, 1)
    smoke_a = np.where(gap, 0.0, np.clip(rag_l[..., 0] * 2.2, 0, 0.85))
    smoke = np.concatenate([smoke_rgb, smoke_a[..., None]], -1)

    def up(a):                                    # twice the size, square pixels (still tiles)
        return np.repeat(np.repeat(a, 2, 0), 2, 1)
    Image.fromarray((up(within) * 255).astype(np.uint8), "RGB").save(os.path.join(folder, "darkness_within.png"))
    Image.fromarray((up(smoke) * 255).astype(np.uint8), "RGBA").save(os.path.join(folder, "darkness_smoke.png"))
    print("wrote darkness_within.png and darkness_smoke.png into", folder)
