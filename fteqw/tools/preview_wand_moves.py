#!/usr/bin/env python3
## The Veritas - preview pictures of The Darkness's moves with the Stone Wand.
##
## Draws The Darkness (his real body, posed by the same skeleton the game uses) with the
## Stone Wand, so the moves can be judged and refined before they go into the game:
##   a contact sheet: every move as a row of still moments, seen from his front-left
##   an animated GIF: every move played in turn, with its name
## The skin is drawn as plain dark shadow-grey (in the game it is the moving nebula), the
## eyes gold and the wand in its stone. Nothing here is used by the game itself.
##
## Run from fteqw/tools:  python3 preview_wand_moves.py <output folder>
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import darkness_body as db
import darkness_wand as dw
import make_darkness as md
import make_stone_wand as sw
import retarget

BODY_GREY = np.array([0.20, 0.18, 0.24])
EYE_GOLD = np.array([1.0, 0.82, 0.15])
J = md.J


def _mats(p):
    wr, wp, _, _ = md.solve(p)
    return [dw.q_to_m(q) for q in wr], wp


def skin(v, w, p):
    """Bend the body's points into pose p (each point follows its joints by their weights)."""
    R, P = _mats(p)
    out = np.zeros_like(v)
    for j in np.nonzero(w.sum(0) > 0)[0]:
        wj = w[:, j]
        sel = wj > 0
        out[sel] += wj[sel, None] * ((v[sel] - md.BIND[j]) @ R[j].T + P[j])
    return out


class Scene:
    def __init__(self):
        bv, bf, bn, buv, bw = db.build_body()
        ev, ef, en, euv, ew = db.build_eyes(bv)
        self.body = (bv, bf, bw)
        self.eyes = (ev, ef, ew)
        wv, wf = sw.build()
        self.wand = (wv - np.array([0, 0, sw.GRIP]), wf)
        real = retarget.build_all()
        fly = md.frames_of(md.fly, 40)
        turn = [(0.0, real["idle"][0]), (1.0, md.fly(0.0))]
        take_off = [md.keyed(turn, i / 11) for i in range(12)]
        settle = list(reversed(take_off))
        self.anims = {n: f for n, f, _, _ in dw.build(real, fly, take_off, settle)}
        self.anims["hover"] = real["idle"]
        self.anims["glide"] = real["glide"]
        self.anims["stand_up"] = real["stand_up"]
        self.anims["sit_down"] = real["sit_down"]
        self.anims = {n: [md.natural_hands(p) for p in f] for n, f in self.anims.items()}

    def mesh(self, p, wand=None, wand_place=None):
        """All triangles for pose p: (verts, faces, colour per face). wand: None, 'hip' or
        'hand' (or give wand_place = (position, rotation) for a wand in flight)."""
        parts = []
        bv, bf, bw = self.body
        parts.append((skin(bv, bw, p), bf, "body"))
        ev, ef, ew = self.eyes
        parts.append((skin(ev, ew, p), ef, "eyes"))
        if wand or wand_place is not None:
            if wand_place is None:
                R, P = _mats(p)
                j = J["wand_hip" if wand == "hip" else "wand_hand"]
                wand_place = (P[j], R[j])
            pos, rot = wand_place
            wv, wf = self.wand
            parts.append((wv @ np.asarray(rot).T + pos, wf, "wand"))
        V, F, M = [], [], []
        n = 0
        for v, f, kind in parts:
            V.append(v)
            F.append(f + n)
            M += [kind] * len(f)
            n += len(v)
        return np.concatenate(V), np.concatenate(F), np.array(M)


def colours(P, mat):
    out = np.zeros((len(P), 3))
    s = mat == "wand"
    if s.any():
        out[s] = sw.stone_colour(P[s] * 2.1)          # the wand was drawn for a 42-unit wand
    out[mat == "body"] = BODY_GREY
    out[mat == "throne"] = 0.24
    out[mat == "eyes"] = EYE_GOLD * 2.2               # glowing: lit far past the lighting
    return out


def render(V, F, M, size=(360, 460), yaw=70, pitch=8, centre=(0, 0, 0), span=80):
    """sw.render() with materials: the scene seen from in front of him, turned `yaw` degrees
    towards his left."""
    a, b = math.radians(yaw), math.radians(pitch)
    f = (-math.cos(a) * math.cos(b), -math.sin(a) * math.cos(b), -math.sin(b))
    return sw.render(V, F, f, (0, 0, 1), size, centre, span, colour=lambda P, t: colours(P, M[t]))


# which way each move is drawn, and where the wand is through it
def wand_where(name, t):
    if name in ("hover", "glide", "sit"):
        return "hip"
    if name == "draw":
        return "hip" if t < dw.DRAW_GRAB else "hand"
    if name == "holster":
        return "hand" if t < dw.HOLSTER_LET_GO else "hip"
    if name == "throw":
        return "hand" if t < dw.THROW_RELEASE else "flying"
    if name == "snap":
        return None
    return "hand"


ORDER = [("hover", "standing still, wand at the hip"), ("glide", "moving slowly"),
         ("draw", "F: draw"), ("hover_w", "holding it ready, low"), ("glide_w", "moving, wand ready"),
         ("aim_up", "right mouse: up to the face"), ("aim", "holding the aim"),
         ("strike", "left mouse: strike"), ("raise", "Q: raise"), ("lower", "Q again: lower"),
         ("aim_down", "right mouse released"), ("throw", "aiming + left mouse: throw"), ("snap", "X: snap"), ("catch", "the wand returns"),
         ("holster", "F: put it away"), ("fly_w", "flying, wand in hand")]


def frame_at(scene, name, t):
    frames = scene.anims[name]
    i = min(int(round(t * dw.FPS)), len(frames) - 1)
    p = frames[i]
    where = wand_where(name, t)
    if where == "flying":                       # the wand speeds away, star first
        R, P = _mats(frames[min(int(round(dw.THROW_RELEASE * dw.FPS)), len(frames) - 1)])
        start = P[J["wand_hand"]]
        dt = t - dw.THROW_RELEASE
        rot = dw.frame((1, 0, 0), (0, 0, 1))
        spin = md.q_axis((0, 0, 1), dt * 720)
        return scene.mesh(p, wand_place=(start + np.array([1, 0, 0]) * dt * 260, rot @ dw.q_to_m(spin)))
    if name == "catch" and t < 0.06:            # just arriving
        R, P = _mats(p)
        j = J["wand_hand"]
        back = (0.06 - t) / 0.06
        return scene.mesh(p, wand_place=(P[j] + np.array([30, 0, 6]) * back, R[j]))
    return scene.mesh(p, wand=where)


def seated_frame(scene):
    """Seated on the throne, the wand still at his hip (the throne drawn in too)."""
    p = md.natural_hands(md.seated())
    V, F, M = scene.mesh(p, wand="hip")
    tv, tf, tn, tuv, tw = md.build_throne()
    T = tv
    V2 = np.concatenate([V, T])
    F2 = np.concatenate([F, tf + len(V)])
    M2 = np.concatenate([M, np.array(["throne"] * len(tf))])
    return V2, F2, M2


def main(out):
    os.makedirs(out, exist_ok=True)
    scene = Scene()
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 15)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 12)
    # the contact sheet
    cols, cw, ch = 6, 260, 340
    rows = ORDER + [("sit", "seated: the wand stays at his hip")]
    sheet = Image.new("RGB", (cols * cw + 230, len(rows) * ch + 30), (20, 20, 22))
    d = ImageDraw.Draw(sheet)
    for r, (name, what) in enumerate(rows):
        d.text((14, r * ch + ch // 2 - 20), name.upper(), fill=(200, 200, 200), font=font)
        d.text((14, r * ch + ch // 2 + 2), what, fill=(140, 140, 140), font=small)
        if name == "sit":
            V, F, M = seated_frame(scene)
            pic = render(V, F, M, size=(cw * 2, ch), yaw=40, pitch=10, centre=(0, 0, 4), span=150)
            sheet.paste(pic, (230, r * ch + 15), pic)
            continue
        n = len(scene.anims[name])
        dur = (n - 1) / dw.FPS
        for c in range(cols):
            t = dur * c / (cols - 1)
            V, F, M = frame_at(scene, name, t)
            pic = render(V, F, M, size=(cw, ch))
            sheet.paste(pic, (230 + c * cw, r * ch + 15), pic)
            d.text((230 + c * cw + 8, r * ch + 18), "%.2f s" % t, fill=(110, 110, 110), font=small)
        print("sheet:", name)
    sheet.save(os.path.join(out, "wand_moves_sheet.png"))
    # the animated GIF, at 10 pictures a second
    pics = []
    for name, what in ORDER:
        n = len(scene.anims[name])
        dur = (n - 1) / dw.FPS
        if name in ("hover", "glide", "hover_w", "glide_w", "aim", "fly_w"):
            dur = min(dur, 2.0)                 # the loops: two seconds is enough to see them
        steps = max(int(dur * 10), 1)
        for k in range(steps + 1):
            t = dur * k / steps
            V, F, M = frame_at(scene, name, t)
            pic = render(V, F, M, size=(420, 520), centre=(8, 0, 0), span=110)
            bg = Image.new("RGB", pic.size, (20, 20, 22))
            bg.paste(pic, (0, 0), pic)
            dd = ImageDraw.Draw(bg)
            dd.text((14, 12), name.upper(), fill=(210, 210, 210), font=font)
            dd.text((14, 32), what, fill=(140, 140, 140), font=small)
            pics.append(bg)
        pics += [pics[-1]] * 4                  # a short pause between moves
        print("gif:", name)
    pics[0].save(os.path.join(out, "wand_moves.gif"), save_all=True, append_images=pics[1:],
                 duration=100, loop=0)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
