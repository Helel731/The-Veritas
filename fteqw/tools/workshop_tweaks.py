#!/usr/bin/env python3
## The Veritas - builds the Author's Workshop changes into The Darkness's moves.
##
## In the Workshop (the web page for watching and adjusting his moves) the Author turns joints
## and saves each change. Claude copies those saved changes into
## reference/workshop_tweaks.json, and this file applies them when the game's model is built,
## exactly as the Workshop showed them:
##   forwards/back   a turn about the joint's own left-right axis (forwards is positive)
##   side            about its front-back axis (towards his left is positive)
##   twist           about its up axis (turning to his left is positive)
## A change for "the whole move" applies to every frame; one for "just this moment" applies
## fully at its moment and fades out over a quarter of a second either side.
import json
import os

import make_darkness as md

HERE = os.path.dirname(os.path.abspath(__file__))
TWEAKS = os.path.join(HERE, "..", "reference", "workshop_tweaks.json")


def load(path=TWEAKS):
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return json.load(fh)


def _weight(tw, t):
    if tw.get("scope") != "moment":
        return 1.0
    k = max(0.0, 1 - abs(t - float(tw.get("at", 0))) / 0.25)
    return k * k * (3 - 2 * k)


def offset(tw, w):
    q = md.q_axis((0, 0, 1), float(tw.get("twist", 0)) * w)
    q = md.q_mul(q, md.q_axis((1, 0, 0), float(tw.get("side", 0)) * w))
    return md.q_mul(q, md.q_axis((0, 1, 0), -float(tw.get("fwd", 0)) * w))


def apply(anims, tweaks=None):
    """anims: [(name, [pose, ...], fps, loop)] -> the same with the saved changes applied."""
    tweaks = load() if tweaks is None else tweaks
    out = []
    for name, poses, fps, loop in anims:
        mine = [t for t in tweaks if t.get("move") == name and t.get("joint") in md.J]
        if mine:
            new = []
            for i, p in enumerate(poses):
                p = dict(p)
                for tw in mine:
                    w = _weight(tw, i / fps)
                    if w > 0:
                        j = tw["joint"]
                        p[j] = md.q_mul(p.get(j, md.TAG_ROT.get(j, md.IDQ)), offset(tw, w))
                new.append(p)
            poses = new
            print("workshop: %d change(s) applied to %s" % (len(mine), name))
        out.append((name, poses, fps, loop))
    return out
