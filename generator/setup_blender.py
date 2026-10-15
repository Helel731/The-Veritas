"""
setup_blender.py - one-click scene setup for The Lux Arena (lux_arena.obj)

Usage (Blender 3.x / 4.x):
  1. Put lux_arena.obj and lux_arena.mtl next to your .blend file
     (or edit OBJ_PATH below to an absolute path).
  2. Open the Scripting tab, open this file, press "Run Script".

What it does:
  - imports the model (one object per material: terrain, dome, stone, tree, ...)
  - wires the terrain's vertex colours into its material
  - groups everything into a "The Lux Arena" collection
  - makes the dome real glass (clear, refractive), clouds/mist/waterfalls/nebulae translucent
  - sets emission strength on the glowing materials (windows, roads, ribs, stars, galaxies...)
  - animates the Key's shield so light and dark matter pulse in turn
  - gives the obelisk, castle stone and brick a carved masonry relief
  - makes the iron (lamp posts, torch brackets, culvert grates) metallic
  - sets Solis and Luna circling the dome: both dim until frame 72 (the minute-3
    reveal), then Solis shines; at frame 288 Luna takes over
  - black space world, a camera framed like the reference picture, and mood lights

Tip: the glass looks best in Cycles. In Eevee the script turns on screen-space
refraction (Blender 3.x / 4.0-4.1) or ray tracing (Blender 4.2+) where it can.
"""
import math
import bpy
from mathutils import Vector

OBJ_PATH = bpy.path.abspath("//lux_arena.obj")

# material name -> emission strength
EMISSION = {
    "glow": 8.0, "path": 5.0, "gold": 3.0, "domerib": 3.0, "domeweb": 4.0,
    "waterfall": 3.0, "star": 6.0, "starwarm": 6.0, "galaxyA": 3.0, "galaxyB": 3.0,
    "galaxycore": 8.0, "nebula": 1.5, "atmo": 1.0, "moon": 0.4, "lake": 0.3,
    "cloud": 0.15, "mist": 0.2, "crystal": 5.0, "banner": 0.3, "shieldlight": 6.0, "shielddark": 2.5,
    "glassframe": 0.8, "shadowmist": 0.3,
    "gaslight": 6.0,
    "solis": 12.0, "solisrays": 10.0, "luna": 6.0, "lunadark": 1.0, "lunahalo": 4.0, "orbit": 0.8,
}
# metal materials -> roughness (they are made fully metallic)
METAL = {"iron": 0.5}
SOLIS = ("solis", "solisrays")
LUNA = ("luna", "lunadark", "lunahalo")
# material name -> alpha
ALPHA = {"orbit": 0.6, "shieldlight": 0.25, "shielddark": 0.45, "planetring": 0.8, "shadowmist": 0.35, "mist": 0.18, "waterfall": 0.7, "nebula": 0.12, "atmo": 0.12, "cloud": 0.9}


def import_obj(path):
    if hasattr(bpy.ops.wm, "obj_import"):          # Blender 3.2+
        bpy.ops.wm.obj_import(filepath=path)
    else:                                          # older versions
        bpy.ops.import_scene.obj(filepath=path)


def set_input(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def fix_material(mat):
    name = mat.name.split(".")[0]
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        return
    base = tuple(bsdf.inputs["Base Color"].default_value)

    if name in EMISSION:
        set_input(bsdf, ("Emission Color", "Emission"), base)
        set_input(bsdf, ("Emission Strength",), EMISSION[name])
    if name in ALPHA:
        set_input(bsdf, ("Alpha",), ALPHA[name])
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED"),
                          ("show_transparent_back", False)):
            try:
                setattr(mat, attr, val)
            except (AttributeError, TypeError):
                pass
    if name == "dome":  # clear glass: fully transmissive, a whisper of blue
        set_input(bsdf, ("Base Color",), (0.92, 0.96, 1.0, 1.0))
        set_input(bsdf, ("Transmission Weight", "Transmission"), 1.0)
        set_input(bsdf, ("Roughness",), 0.0)
        set_input(bsdf, ("IOR",), 1.45)
        set_input(bsdf, ("Alpha",), 1.0)
        set_input(bsdf, ("Emission Strength",), 0.0)
        for attr, val in (("use_screen_refraction", True), ("blend_method", "HASHED"),
                          ("shadow_method", "NONE"), ("use_raytrace_refraction", True)):
            try:
                setattr(mat, attr, val)
            except (AttributeError, TypeError):
                pass
    if name in METAL:
        set_input(bsdf, ("Metallic",), 1.0)
        set_input(bsdf, ("Roughness",), METAL[name])
    if name in ("terrain", "rock", "stone", "obelisk", "tree"):
        set_input(bsdf, ("Roughness",), 0.85)
        set_input(bsdf, ("Specular IOR Level", "Specular"), 0.15)


def use_vertex_colors(mat):
    """Feed the terrain's imported vertex colours into Base Color."""
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        return
    try:
        node = nt.nodes.new("ShaderNodeVertexColor")       # Color Attribute node
    except RuntimeError:
        return
    node.location = (bsdf.location.x - 300, bsdf.location.y)
    nt.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])


def collect_objects(objs):
    coll = bpy.data.collections.new("The Lux Arena")
    bpy.context.scene.collection.children.link(coll)
    for ob in objs:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)


def animate_shield_pulse(period=48, frames=240):
    """Make the Key's shield pulse: light and dark matter swell in turn."""
    for mat in bpy.data.materials:
        name = mat.name.split(".")[0]
        if name not in ("shieldlight", "shielddark") or not mat.use_nodes:
            continue
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is None or "Emission Strength" not in bsdf.inputs:
            continue
        sock = bsdf.inputs["Emission Strength"]
        base = EMISSION[name]
        offset = 0 if name == "shieldlight" else period // 2   # dark peaks when light dims
        for f in range(1, frames + 1, period // 4):
            phase = ((f - 1 + offset) % period) / period
            sock.default_value = base * (0.35 + 0.65 * (0.5 + 0.5 * math.cos(2 * math.pi * phase)))
            sock.keyframe_insert("default_value", frame=f)
    bpy.context.scene.frame_end = max(bpy.context.scene.frame_end, frames)


def add_masonry(mat, scale, strength):
    """Bump the surface with a brick pattern, so walls and the obelisk read as built stone."""
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None or "Normal" not in bsdf.inputs:
        return
    try:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        brick = nt.nodes.new("ShaderNodeTexBrick")
        bump = nt.nodes.new("ShaderNodeBump")
    except RuntimeError:
        return
    brick.inputs["Scale"].default_value = scale
    if "Mortar Size" in brick.inputs:
        brick.inputs["Mortar Size"].default_value = 0.02
    bump.inputs["Strength"].default_value = strength
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    x = bsdf.location.x
    coord.location, brick.location, bump.location = (x - 900, -300), (x - 650, -300), (x - 300, -300)


MASONRY = {"obelisk": (1.6, 0.35), "stone": (0.9, 0.3), "brick": (2.4, 0.3)}


def animate_solis_luna(frames=480, reveal=72, swap=288):
    """Solis and Luna circle the dome together; both stay dim until the reveal
    (frame 72 stands in for minute 3), then Solis shines, and later Luna takes over."""
    orbit = bpy.data.objects.new("Solis-Luna orbit", None)
    bpy.context.scene.collection.objects.link(orbit)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.split(".")[0] in SOLIS + LUNA:
            ob.parent = orbit
    orbit.rotation_euler = (0, 0, 0)
    orbit.keyframe_insert("rotation_euler", index=2, frame=1)
    orbit.rotation_euler = (0, 0, 2 * math.pi)
    orbit.keyframe_insert("rotation_euler", index=2, frame=frames)
    if orbit.animation_data and orbit.animation_data.action:
        for fc in getattr(orbit.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    for mat in bpy.data.materials:
        name = mat.name.split(".")[0]
        if name not in SOLIS + LUNA or not mat.use_nodes:
            continue
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is None or "Emission Strength" not in bsdf.inputs:
            continue
        sock, full = bsdf.inputs["Emission Strength"], EMISSION[name]
        solis = name in SOLIS
        keys = [(1, 0.15), (reveal, 0.15), (reveal + 12, 1.0 if solis else 0.15),
                (swap, 1.0 if solis else 0.15), (swap + 12, 0.15 if solis else 1.0)]
        for f, k in keys:
            sock.default_value = full * k
            sock.keyframe_insert("default_value", frame=f)
    bpy.context.scene.frame_end = max(bpy.context.scene.frame_end, frames)


def setup_world():
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("Space")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.0, 0.0, 0.004, 1.0)
        bg.inputs["Strength"].default_value = 0.2
    # Eevee: bloom, and refraction for the glass dome (attribute names differ by version)
    for attr in ("use_bloom", "use_ssr", "use_ssr_refraction", "use_raytracing"):
        try:
            setattr(scene.eevee, attr, True)
        except AttributeError:
            pass


def add_camera_and_lights():
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 28
    cam_data.clip_end = 16000
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    # The OBJ is Y-up; Blender's importer converts it to Z-up (file Z becomes -Y),
    # so the viewpoint (0, 400, 820) in file space is (0, -820, 400) here.
    cam.location = (0, -820, 400)
    target = Vector((0, 0, 10))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    def light(kind, name, loc, energy, color, size=None):
        data = bpy.data.lights.new(name, kind)
        data.energy = energy
        data.color = color
        if size is not None and hasattr(data, "size"):
            data.size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        scene.collection.objects.link(obj)
        return obj

    light("SUN", "MoonLight", (0, 0, 400), 1.2, (0.55, 0.6, 1.0))
    light("POINT", "CoreGlow", (0, 0, 60), 400000, (1.0, 0.25, 0.08), 50)
    light("POINT", "KeyGlow", (0, 0, 145), 12000, (1.0, 0.8, 0.4), 2)   # the Key, just under the dome


def main():
    before = set(bpy.data.objects)
    import_obj(OBJ_PATH)
    imported = [ob for ob in bpy.data.objects if ob not in before]
    for mat in bpy.data.materials:
        fix_material(mat)
        if mat.name.split(".")[0] == "terrain":
            use_vertex_colors(mat)
        if mat.name.split(".")[0] in MASONRY:
            add_masonry(mat, *MASONRY[mat.name.split(".")[0]])
    collect_objects(imported)
    animate_shield_pulse()
    animate_solis_luna()
    setup_world()
    add_camera_and_lights()
    print("The Lux Arena scene ready - switch the viewport to Material Preview or Rendered view.")


main()
