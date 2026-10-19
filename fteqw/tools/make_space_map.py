#!/usr/bin/env python3
## The Veritas - writes the empty-space map (veritas/maps/darkspace.map).
##
## The world is now empty space: stars on every side, The Darkness's throne floating at the
## centre (its place is DK_SEAT in qcsrc/darkness.qc, the origin), and one floating slab of dark
## stone in front of it where ordinary players arrive and stand. Nothing else.
##
## The map is a hollow box of sky (the stars are the sky shader, drawn at infinity, so the box's
## size only sets how far anyone can fly), the slab, the players' arrival points (two per team
## and one general one), and a few lights so the slab, the throne and the figure are visible.
## Compile it with tools/compile_map.sh (q3map2): it is tiny, so lighting takes seconds.
## Units: Quake units, 32 = 1 metre. The throne faces north (+y), towards the slab.
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "veritas", "maps", "darkspace.map")

SKY = "veritas/sky_stars"
SLAB = "veritas/platform"
R = 4096            # half the size of the sky box
WALL = 64           # thickness of the sky box's walls

# the slab where players arrive: in front of the throne, a little below its seat
SLAB_X = (-320, 320)
SLAB_Y = (480, 960)
SLAB_TOP = -64
SLAB_THICK = 48


def brush(x0, y0, z0, x1, y1, z1, shader):
    """An axis-aligned box brush in Quake 3 map format (faces wound to point outwards)."""
    def face(p1, p2, p3):
        return "( %d %d %d ) ( %d %d %d ) ( %d %d %d ) %s 0 0 0 0.5 0.5 0 0 0" % (*p1, *p2, *p3, shader)
    faces = [
        face((x0, y0, z0), (x0, y1, z0), (x0, y0, z1)),   # west
        face((x1, y0, z0), (x1, y0, z1), (x1, y1, z0)),   # east
        face((x0, y0, z0), (x0, y0, z1), (x1, y0, z0)),   # south
        face((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)),   # north
        face((x0, y0, z0), (x1, y0, z0), (x0, y1, z0)),   # bottom
        face((x0, y0, z1), (x0, y1, z1), (x1, y0, z1)),   # top
    ]
    return "{\n" + "\n".join(faces) + "\n}\n"


def entity(classname, origin, **keys):
    s = '{\n"classname" "%s"\n"origin" "%d %d %d"\n' % ((classname,) + tuple(origin))
    for k, v in keys.items():
        s += '"%s" "%s"\n' % (k, v)
    return s + "}\n"


def main():
    out = ['{\n"classname" "worldspawn"\n"message" "The Veritas"\n'
           '"_ambient" "18"\n"_color" "0.55 0.55 0.8"\n"gridsize" "256 256 256"\n']
    # the hollow box of sky
    out.append(brush(-R - WALL, -R - WALL, -R - WALL, R + WALL, R + WALL, -R, SKY))   # floor
    out.append(brush(-R - WALL, -R - WALL, R, R + WALL, R + WALL, R + WALL, SKY))     # ceiling
    out.append(brush(-R - WALL, -R - WALL, -R, -R, R + WALL, R, SKY))                 # west
    out.append(brush(R, -R - WALL, -R, R + WALL, R + WALL, R, SKY))                   # east
    out.append(brush(-R, -R - WALL, -R, R, -R, R, SKY))                               # south
    out.append(brush(-R, R, -R, R, R + WALL, R, SKY))                                 # north
    # the slab
    out.append(brush(SLAB_X[0], SLAB_Y[0], SLAB_TOP - SLAB_THICK, SLAB_X[1], SLAB_Y[1], SLAB_TOP, SLAB))
    out.append("}\n")

    # where players arrive, facing the throne (south)
    z = SLAB_TOP + 25
    out.append(entity("info_player_start", (0, 820, z), angle="270"))
    for team, xs in ((1, (-220, -120)), (2, (120, 220))):
        for x in xs:
            out.append(entity("info_player_deathmatch", (x, 760, z), angle="270", team=str(team)))

    # a few soft lights: cold light on the slab, a dim glow behind and above the throne
    out.append(entity("light", (0, 720, 220), light="420", _color="0.65 0.65 0.95"))
    out.append(entity("light", (0, 260, 260), light="360", _color="0.7 0.6 0.9"))
    out.append(entity("light", (0, -220, 200), light="240", _color="0.5 0.45 0.8"))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write("// The Veritas - empty space with The Darkness's throne (written by tools/make_space_map.py)\n")
        f.write("".join(out))
    print("wrote", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
