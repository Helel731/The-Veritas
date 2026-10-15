#!/usr/bin/env python3
"""Build The Veritas texture set from LibreQuake (BSD-3) textures.

Every material of the Lux Arena gets the LibreQuake texture that matches what it
is; a few are recoloured (orange sand, white plaster, terracotta, crimson leaves)
and a handful that no asset set has are made here (black obelisk stone, glass,
glow colours). Output: <gamedir>/textures/veritas/<name>.png

usage: make_textures.py <LibreQuake texture-wads dir> <gamedir>
"""
import glob, os, sys
from PIL import Image, ImageEnhance, ImageOps

SRC = {  # shader name: (LibreQuake texture, how to treat it)
    # ground and paths
    "sand_orange":   ("sand",              ("tint", (1.35, 0.78, 0.42))),
    "cobble":        ("med_cobstn2_1",     None),
    "gravel":        ("gravel1",           None),
    "earth":         ("may_drt1_2",        None),
    "rock":          ("rocks07",           None),
    # stone of every kind
    "castle_stone":  ("med_csl_brk18b",    None),          # grey castle blocks: castle walls and towers
    "rim_stone":     ("med_block_2b",      None),          # large dark ashlar: the rim wall
    "house_stone":   ("med_csl_brk15",     None),          # rough brown stone: village houses
    "plaza_stone":   ("med_tanwall2",      None),          # big pale flagstones: plaza, spawns, bridges
    "obelisk_black": ("med_csl_brk18_f",   ("tint", (0.22, 0.22, 0.27))),
    "red_brick":     ("med_csl_brk17",     None),          # Kremlin-style fort
    "plaster_white": ("med_plaster2",      ("whiten", 0.75)),   # Japanese castle walls
    "scorch":        ("darkrock",          None),
    # roofs
    "slate":         ("med_roof5",         None),
    "green_shingle": ("med_roof4",         None),
    "terracotta":    ("med_roof2",         ("tint", (1.5, 0.75, 0.45))),
    # forest
    "bark":          ("woodbark128",       None),
    "leaves_pine":   ("grk_leaf1_2",       ("tint", (0.75, 0.85, 0.8))),
    "leaves_shadow": ("grk_leaf1_1",       ("tint", (0.35, 0.35, 0.45))),
    "leaves_red":    ("grk_leaf1_3",       ("tint", (1.6, 0.35, 0.3))),
    "leaves_cedar":  ("grk_leaf1_1",       None),
    "leaves_willow": ("grk_leaf1_3",       None),
    # metal and cloth
    "iron":          ("met_gry_block",     ("tint", (0.6, 0.6, 0.65))),
    "gold":          ("met_cop_riv",       ("tint", (1.5, 1.15, 0.45))),
    # water
    "water":         ("star_water2",       None),
    "waterfall":     ("star_water2",       ("tint", (1.2, 1.25, 1.4))),
}
FLAT = {  # made here: flat colours for glow, glass and haze (r, g, b)
    "banner_red":    (110, 10, 18),
    "glow_fire":     (255, 170, 70),
    "glow_gas":      (255, 205, 130),
    "glow_ember":    (255, 90, 20),
    "glow_crystal":  (170, 90, 255),
    "glow_dome_rib": (110, 140, 255),
    "glow_dome_web": (160, 100, 255),
    "dome_frame":    (36, 46, 72),
    "glass_dome":    (14, 18, 30),
    "shield_light":  (255, 230, 170),
    "shield_dark":   (70, 20, 120),
    "mist":          (120, 110, 130),
    "cloud":         (80, 78, 100),
    "shadow_mist":   (30, 10, 50),
    "sky_editor":    (8, 8, 20),
}


def find(src_dir, name):
    hits = glob.glob(os.path.join(src_dir, "**", name + ".png"), recursive=True)
    if not hits:
        raise SystemExit("missing LibreQuake texture: " + name)
    return hits[0]


def treat(img, how):
    img = img.convert("RGB")
    if how is None:
        return img
    kind, arg = how
    if kind == "tint":
        r, g, b = img.split()
        return Image.merge("RGB", [ch.point(lambda v, k=k: min(255, int(v * k))) for ch, k in zip((r, g, b), arg)])
    if kind == "whiten":   # lift towards white, keep the plaster's texture
        grey = ImageOps.grayscale(img).convert("RGB")
        grey = ImageEnhance.Contrast(grey).enhance(0.6)
        return Image.blend(grey, Image.new("RGB", img.size, (235, 230, 220)), arg)
    raise ValueError(kind)


def main(src_dir, gamedir):
    out = os.path.join(gamedir, "textures", "veritas")
    os.makedirs(out, exist_ok=True)
    credits = []
    for name, (src, how) in SRC.items():
        path = find(src_dir, src)
        treat(Image.open(path), how).save(os.path.join(out, name + ".png"))
        credits.append(f"{name}.png  <-  LibreQuake {os.path.relpath(path, src_dir)}" + (f"  ({how[0]})" if how else ""))
    for name, rgb in FLAT.items():
        Image.new("RGB", (32, 32), rgb).save(os.path.join(out, name + ".png"))
    with open(os.path.join(gamedir, "TEXTURE_CREDITS.txt"), "w") as f:
        f.write("The Veritas - texture sources\n\nTextures below come from the LibreQuake project and are used under its\n"
                "BSD 3-clause licence (see LIBREQUAKE_LICENSE.txt). Some are recoloured.\n\n")
        f.write("\n".join(credits) + "\n")
    print(f"{len(SRC)} textures from LibreQuake, {len(FLAT)} made here -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
