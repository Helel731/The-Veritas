#!/usr/bin/env python3
## The Veritas - the Stone Wand, The Darkness's magical weapon, generated from code.
##
## It follows the user's design sheet, reference/stone_wand_design_sheet.png: a long,
## hand-hewn wand of grey stone. From the top down:
##   the star     a five-pointed star, carved to a raised point in the middle of each face
##                (a ridge runs from the middle out to every tip), front and back alike; seen
##                from the side it is a thin diamond
##   the stem     a short four-sided block where the star sits
##   the collar   a wide eight-sided band with chamfered edges
##   the neck     flares out under the collar and narrows into the shaft
##   the shaft    long and eight-sided, slimmest in the upper half, thickening towards the grip
##   the ring     a flat band just above the pommel
##   the pommel   an eight-sided bulb that tapers to a blunt, faceted point
##
## Every measurement was read off the sheet's large front view (in its pixels, the star's tip
## at the top is pixel row 28 and the pommel's point row 1142) and scaled so the whole wand
## is LENGTH Quake units long (32 units = 1 metre). The surface is cut into many small facets,
## each nudged a little at random, so it looks hammered and chipped like the painting.
##
## make_model() writes the game's files: models/darkness/stone_wand.iqm (its origin is the
## middle of the grip, where the fist closes; animation 0 "held" lies along +Z, star up;
## animation 1 "flight" points it along +X, star first, spinning about its length as it
## flies) and textures/darkness/stone_wand.png (the stone, painted onto the model).
## preview() draws the presentation sheet.
import math
import os

import numpy as np

LENGTH = 20.0                      # the whole wand, pommel to star tip: 62 cm, so it hangs from
                                   # his hip like a gun without reaching below the knee
SHEET_TOP, SHEET_BOTTOM = 28, 1142 # the same, in the design sheet's pixels
SCALE = LENGTH / (SHEET_BOTTOM - SHEET_TOP)
STAR_CENTRE = 156                  # sheet row of the star's middle
STAR_R = 128                       # from the middle to a tip (sheet pixels)
STAR_INNER = 0.45                  # the notches between the points, as a share of STAR_R
STAR_RISE = 33                     # how far the middle of each face stands out
STAR_RIM = 6                       # half the thickness at the star's edge
SIDES = 8                          # the shaft, collar, ring and pommel are eight-sided

# The outline below the star, top to bottom: (sheet row, half the width in sheet pixels).
PROFILE = [
    (210, 0.0),                    # the stem's low pointed top, at the star's lower notch
    (216, 17.0), (222, 21.0), (250, 25.0),   # the stem
    (252, 28.0), (257, 35.0), (264, 35.0), (270, 27.0),     # the collar, chamfered
    (272, 24.0), (300, 21.0), (330, 19.0), (360, 16.5), (380, 15.2),   # the neck
    (480, 15.0), (600, 15.0), (720, 15.2), (800, 15.8), (850, 17.8),   # the shaft
    (900, 20.6), (940, 23.0), (975, 25.5),
    (979, 26.5), (982, 31.5), (996, 31.5), (999, 26.5),     # the ring
    (1002, 24.5), (1040, 30.0), (1070, 37.0), (1096, 40.5),  # the pommel
    (1110, 33.0), (1122, 22.0), (1135, 9.0), (1142, 0.0),
]
STEM_ROWS = (210, 250)             # the stem is four-sided, not eight


def z_of(row):
    """Sheet row -> height along the wand (0 at the pommel's point, LENGTH at the star's tip)."""
    return (SHEET_BOTTOM - row) * SCALE


def _rng(seed):
    return np.random.default_rng(seed)


class Mesh:
    def __init__(self):
        self.v = []
        self.f = []

    def add(self, p):
        self.v.append(np.asarray(p, dtype=np.float64))
        return len(self.v) - 1

    def tri(self, a, b, c):
        self.f.append((a, b, c))

    def arrays(self):
        return np.array(self.v), np.array(self.f, dtype=np.int64)


def build_body(m, rng, chip=0.07):
    """Everything below the star: a lathe of rings, cut finely along its length."""
    rows = []
    for (r0, w0), (r1, w1) in zip(PROFILE, PROFILE[1:]):
        steps = max(1, int(round((r1 - r0) / 9.0)))     # a ring every ~9 sheet pixels
        for k in range(steps):
            t = k / steps
            rows.append((r0 + (r1 - r0) * t, w0 + (w1 - w0) * t))
    rows.append(PROFILE[-1])
    rings = []
    for row, w in rows:
        stem = STEM_ROWS[0] <= row <= STEM_ROWS[1]
        z = z_of(row)
        if w <= 0:
            rings.append([m.add((0, 0, z))])
            continue
        r = w * SCALE
        ring = []
        for s in range(SIDES):
            a = 2 * math.pi * s / SIDES + math.pi / SIDES
            d = np.array([math.cos(a), math.sin(a)])
            if stem:                       # pressed out onto a square: a four-sided block
                d = d / np.abs(d).max()    # (its corners slightly cut, as in the painting)
            p = d * r
            # long hewn facets: each side bulges and dips slowly along the length, with a
            # little roughness on top
            j = 1 + chip * (2 * _value_noise(np.array([z * 0.35, s * 7.3, 0.5]), 5) - 1) \
                + 0.25 * chip * rng.uniform(-1, 1)
            ring.append(m.add((p[0] * j, p[1] * j, z + rng.uniform(-0.04, 0.04))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for s in range(SIDES):
                m.tri(a[0], b[(s + 1) % SIDES], b[s])
        elif len(b) == 1:
            for s in range(SIDES):
                m.tri(a[s], a[(s + 1) % SIDES], b[0])
        else:
            for s in range(SIDES):
                s1 = (s + 1) % SIDES
                m.tri(a[s], a[s1], b[s1])
                m.tri(a[s], b[s1], b[s])


def build_star(m, rng, subdiv=3, chip=0.035):
    """The star: front and back faces rise to a point in the middle; a thin rim between them.
    The star faces along X (the front view looks at it), its top point straight up."""
    zc = z_of(STAR_CENTRE)
    R = STAR_R * SCALE
    rise, rim = STAR_RISE * SCALE, STAR_RIM * SCALE
    outline = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = R if i % 2 == 0 else R * STAR_INNER
        outline.append(np.array([0.0, math.cos(a) * r, zc + math.sin(a) * r]))
    for side in (1, -1):
        apex = np.array([side * rise, 0, zc])
        for i in range(10):
            a = outline[i] + np.array([side * rim, 0, 0])
            b = outline[(i + 1) % 10] + np.array([side * rim, 0, 0])
            # cut each big facet into small ones and nudge the inner points (chipped stone)
            pts = {}
            for u in range(subdiv + 1):
                for v in range(subdiv + 1 - u):
                    w = subdiv - u - v
                    p = (apex * w + a * u + b * v) / subdiv
                    if 0 < w < subdiv and u > 0 and v > 0:
                        p = p + np.array([side * rng.uniform(-1, 1) * chip * rise, 0, 0])
                    pts[(u, v)] = m.add(p)
            for u in range(subdiv):
                for v in range(subdiv - u):
                    t = (pts[(u, v)], pts[(u + 1, v)], pts[(u, v + 1)])
                    m.tri(*(t if side > 0 else t[::-1]))
                    if u + v < subdiv - 1:
                        t = (pts[(u + 1, v)], pts[(u + 1, v + 1)], pts[(u, v + 1)])
                        m.tri(*(t if side > 0 else t[::-1]))
    # the rim: a low ridge all round the edge (so it catches the light like a chipped edge
    # instead of showing a flat, dark band)
    ctr = np.array([0.0, 0.0, zc])
    for i in range(10):
        a, b = outline[i], outline[(i + 1) % 10]
        ma = m.add(ctr + (a - ctr) * 1.025); mb = m.add(ctr + (b - ctr) * 1.025)
        fa = m.add(a + [rim, 0, 0]); fb = m.add(b + [rim, 0, 0])
        ba = m.add(a - [rim, 0, 0]); bb = m.add(b - [rim, 0, 0])
        m.tri(fa, ma, mb)
        m.tri(fa, mb, fb)
        m.tri(ma, ba, bb)
        m.tri(ma, bb, mb)


def build(seed=731):
    rng = _rng(seed)
    m = Mesh()
    build_body(m, rng)
    build_star(m, rng)
    return m.arrays()


# ------------------------------------------------------------------ the stone's colour
def _hash3(c, seed):
    h = (c[..., 0] * 73856093) ^ (c[..., 1] * 19349663) ^ (c[..., 2] * 83492791) ^ seed
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def _value_noise(p, seed):
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * _hash3(i + np.array([dx, dy, dz]), seed)
    return out


def _cells(p, seed):
    """Distance to the nearest and second-nearest scattered point: the cracks run where the
    two are nearly equal."""
    i = np.floor(p).astype(np.int64)
    d1 = np.full(p.shape[:-1], 9.0)
    d2 = np.full(p.shape[:-1], 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                jit = np.stack([_hash3(c, seed + k) for k in range(3)], -1)
                d = np.linalg.norm(c + jit - p, axis=-1)
                d2 = np.where(d < d1, d1, np.minimum(d2, d))
                d1 = np.minimum(d1, d)
    return d1, d2


def stone_colour(p):
    """The grey stone at points p (Quake units): mottled grey, a few fine pale cracks with a
    dark hairline down the middle, small dark pits and a faint hammered grain."""
    p = p * (42.0 / LENGTH) ** 0.6       # the pattern was drawn for a 42-unit wand: keep its look
    warp = np.stack([_value_noise(p * 0.7, 40 + k) for k in range(3)], -1) - 0.5
    q = p + warp * 1.2                                # bends the cracks so they wander
    g = 0.40
    g = g + 0.10 * (_value_noise(p * 0.8, 11) - 0.5) + 0.07 * (_value_noise(p * 3.3, 12) - 0.5)
    g = g + 0.05 * (_value_noise(p * 9.0, 13) - 0.5)
    d1, d2 = _cells(q * 0.55, 21)
    edge = d2 - d1
    keep = _value_noise(p * 0.5, 23) > 0.36             # cracks only in some places
    crack = np.clip(1 - edge / 0.05, 0, 1) * keep
    d1b, d2b = _cells(q * 1.6, 22)
    crack2 = np.clip(1 - (d2b - d1b) / 0.035, 0, 1) * (_value_noise(p * 1.1, 24) > 0.55)
    g = g + 0.22 * crack + 0.10 * crack2              # pale, worn edges either side of a crack
    g = g - 0.20 * crack * (edge < 0.012)             # the dark hairline down its middle
    pit = _value_noise(p * 7.0, 31)
    g = g - 0.12 * np.clip((pit - 0.75) / 0.2, 0, 1)
    g = np.clip(g, 0.05, 0.95)
    return np.stack([g * 1.0, g * 0.985, g * 0.97], -1)


GRIP = 5.2                          # the middle of the fist, measured up from the pommel's point


def make_model(game, res=1024):
    """The game model and its texture (see the top of this file)."""
    import darkness_body as db
    import make_darkness as md
    V, F = build()
    V = V - np.array([0, 0, GRIP])
    flat = F.reshape(-1)
    v = V[flat]
    f = np.arange(len(flat)).reshape(-1, 3)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    n = np.repeat(fn, 3, axis=0)                     # flat facets, like hewn stone
    uv = db.atlas_layout(len(F), res)
    pos, have = db.texel_positions(v + np.array([0, 0, GRIP]), f, uv, res)
    img = np.zeros((res, res, 3))
    img[:] = 0.4
    img[have] = stone_colour(pos[have])
    from PIL import Image
    tdir = os.path.join(game, "textures", "darkness")
    os.makedirs(tdir, exist_ok=True)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB").save(os.path.join(tdir, "stone_wand.png"))
    w = np.zeros((len(v), md.NJ))
    w[:, 0] = 1.0
    held = [md.pose()]
    flight = []
    for i in range(10):                              # one full turn in half a second
        p = md.pose()
        p["throne"] = md.q_mul(md.q_axis((1, 0, 0), 36 * i), md.q_axis((0, 1, 0), 90))
        flight.append(p)
    md.write_iqm(os.path.join(game, "models", "darkness", "stone_wand.iqm"),
                 [("wand", "darkness/wand", v, f, n, uv, w)],
                 [("held", held, 20, True), ("flight", flight, 20, True)], joints_used=1)


# ------------------------------------------------------------------ the preview sheet
def _camera(f, up, roll=0.0):
    f = np.asarray(f, float) / np.linalg.norm(f)
    up = np.asarray(up, float)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    return f, r * c + u * s, u * c - r * s


def render(V, F, f, up, size, centre, span, roll=0.0, eye_dist=None, ss=2, colour=None):
    """Draw the mesh into a size (w, h) picture. Orthographic, unless eye_dist is given
    (then a camera that far back from centre, seeing span units across). colour, if given,
    paints each point: colour(points, triangle numbers); otherwise the wand's stone."""
    W, H = size[0] * ss, size[1] * ss
    f, r, u = _camera(f, up, roll)
    centre = np.asarray(centre, float)
    if eye_dist:
        eye = centre - f * eye_dist
        rel = V - eye
        depth = rel @ f
        foc = W / span * eye_dist
        sx = rel @ r / depth * foc + W / 2
        sy = -(rel @ u) / depth * foc + H / 2
    else:
        rel = V - centre
        depth = rel @ f
        k = W / span
        sx = rel @ r * k + W / 2
        sy = -(rel @ u) * k + H / 2
    zbuf = np.full((H, W), np.inf)
    pos = np.zeros((H, W, 3))
    nrm = np.zeros((H, W, 3))
    tid = np.zeros((H, W), dtype=np.int64)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    for t, (a, b, c) in enumerate(F):
        xs = np.array([sx[a], sx[b], sx[c]])
        ys = np.array([sy[a], sy[b], sy[c]])
        x0, x1 = max(int(xs.min()), 0), min(int(xs.max()) + 1, W - 1)
        y0, y1 = max(int(ys.min()), 0), min(int(ys.max()) + 1, H - 1)
        if x0 > x1 or y0 > y1 or (eye_dist and min(depth[a], depth[b], depth[c]) < 0.5):
            continue
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        if eye_dist:                               # true-perspective weights
            iz = np.array([1 / depth[a], 1 / depth[b], 1 / depth[c]])
            q = w0 * iz[0] + w1 * iz[1] + w2 * iz[2]
            w0, w1, w2 = w0 * iz[0] / q, w1 * iz[1] / q, w2 * iz[2] / q
        z = w0 * depth[a] + w1 * depth[b] + w2 * depth[c]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (z < sub)
        if not hit.any():
            continue
        sub[hit] = z[hit]
        P = (w0[..., None] * V[a] + w1[..., None] * V[b] + w2[..., None] * V[c])
        pos[y0:y1 + 1, x0:x1 + 1][hit] = P[hit]
        nrm[y0:y1 + 1, x0:x1 + 1][hit] = fn[t]
        tid[y0:y1 + 1, x0:x1 + 1][hit] = t
    mask = np.isfinite(zbuf)
    img = np.zeros((H, W, 3))
    P = pos[mask]
    N = nrm[mask]
    view = -f if not eye_dist else -(P - eye) / np.linalg.norm(P - eye, axis=1, keepdims=True)
    flip = np.sign(np.sum(N * view, axis=-1, keepdims=True))
    N = N * np.where(flip == 0, 1, flip)
    key = -f * 0.55 - r * 0.55 + u * 0.65
    key /= np.linalg.norm(key)
    fill = -f * 0.8 + r * 0.45 - u * 0.35         # a soft bounce from below, near the viewer
    fill /= np.linalg.norm(fill)
    nk = np.clip(N @ key, 0, 1)
    nf = np.clip(N @ fill, 0, 1)
    vd = np.sum(N * view, axis=-1) if eye_dist else N @ (-f)
    rim = (1 - np.clip(vd, 0, 1)) ** 3
    hv = key + (view if eye_dist else -f)
    hv = hv / np.linalg.norm(hv, axis=-1, keepdims=True)
    spec = np.clip(np.sum(N * hv, axis=-1), 0, 1) ** 24
    alb = stone_colour(P) if colour is None else colour(P, tid[mask])
    light = 0.24 + 0.90 * nk + 0.28 * nf + 0.28 * rim
    img[mask] = alb * light[:, None] + 0.10 * spec[:, None]
    from PIL import Image
    out = (np.clip(img, 0, 1) ** (1 / 1.15) * 255).astype(np.uint8)
    alpha = (mask * 255).astype(np.uint8)
    pic = Image.fromarray(np.dstack([out, alpha]), "RGBA")
    return pic.resize(size, Image.LANCZOS)


def preview(path, V=None, F=None):
    """A presentation sheet like the user's: the large front view, front/side/back, the star
    and the pommel up close, and a perspective view."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    if V is None:
        V, F = build()
    Wd, Ht = 1600, 1250
    yy, xx = np.mgrid[0:Ht, 0:Wd]
    vig = 1 - 0.35 * (((xx - Wd / 2) / Wd) ** 2 + ((yy - Ht / 2) / Ht) ** 2) * 2
    bg = (np.dstack([vig * 24, vig * 24, vig * 25])).astype(np.uint8)
    sheet = Image.fromarray(bg, "RGB").convert("RGBA")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 15)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 22)
    except OSError:
        font = big = ImageFont.load_default()

    def label(text, cx, y, fnt=font):
        t = " ".join(text)                      # spaced capitals, as on the sheet
        w = d.textlength(t, font=fnt)
        d.text((cx - w / 2, y), t, fill=(150, 150, 150, 255), font=fnt)

    def put(pic, x, y):
        shadow = Image.new("RGBA", pic.size, (0, 0, 0, 0))
        shadow.putalpha(pic.getchannel("A").point(lambda a: a * 0.5))
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))
        sheet.alpha_composite(shadow, (x + 6, y + 10))
        sheet.alpha_composite(pic, (x, y))

    mid = (0, 0, LENGTH / 2)
    k = LENGTH / 42.0                    # the close-ups were framed for a 42-unit wand
    # the large front view
    put(render(V, F, (-1, 0, 0), (0, 0, 1), (330, 1120), mid, LENGTH * 330 / 1120 * 1.02), 10, 30)
    label("FRONT VIEW", 175, 1170)
    # front, side, back
    for i, (fv, name) in enumerate((((-1, 0, 0), "FRONT"), ((0, -1, 0), "SIDE"), ((1, 0, 0), "BACK"))):
        put(render(V, F, fv, (0, 0, 1), (190, 760), mid, LENGTH * 190 / 760 * 1.02), 360 + i * 190, 250)
        label(name, 455 + i * 190, 1030)
    # the star up close
    zc = z_of(STAR_CENTRE)
    box = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    box.alpha_composite(render(V, F, (-0.85, -0.35, -0.38), (0, 0, 1), (420, 420), (0, 0, zc - 0.5 * k), 9.5 * k,
                               eye_dist=16 * k))
    put(box, 1120, 35)
    d.rectangle((1118, 33, 1541, 456), outline=(110, 110, 110, 255))
    label("STAR DETAIL", 1220, 468)
    # the ring and pommel up close
    zr = z_of(1045)
    put(render(V, F, (-0.75, -0.45, 0.35), (0, 0, 1), (420, 330), (0, 0, zr), 9.0 * k, roll=-60, eye_dist=18 * k),
        1120, 505)
    d.rectangle((1118, 503, 1541, 836), outline=(110, 110, 110, 255))
    label("BASE DETAIL", 1220, 848)
    # a perspective view
    put(render(V, F, (-0.55, -0.62, -0.56), (0, 0, 1), (440, 330), mid, 46 * k, roll=-38, eye_dist=70 * k),
        1110, 880)
    label("PERSPECTIVE VIEW", 1270, 1200)
    label("THE STONE WAND", 640, 70, big)
    sheet.convert("RGB").save(path)
    print("wrote", path)


if __name__ == "__main__":
    import sys
    preview(sys.argv[1] if len(sys.argv) > 1 else "stone_wand_preview.png")
