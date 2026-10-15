## The Veritas - builds the Lux Arena test scene when the game starts.
##
## The arena (built by arena/arena_generator.gd and saved as art/lux_arena.scn by
## tools/build_arena.gd; built on the spot if that file is missing) gets colliders: ground, lanes, castles and
## trunks are solid; the tree crowns go on the "canopy" layer (2) for the Vampire
## cloak. Then: the sky light, the match clock (Solis/Luna), the Key's 18 m zap zone,
## the climbable obelisk, gas lamps, the test Pugil with its camera, an enemy
## Vampire training dummy in the forest, the HUD and the look (three styles).
##
## Keys: WASD move, mouse look, Shift sprint, Space jump, push into the obelisk to climb,
## F1 faction, F2 next phase, F3 style (Gothic / Gloomwood / blend), F4 see yourself as
## an enemy, [ ] level, F12 screenshot, Esc free the mouse.
extends Node

const ARENA_SCENE := "res://art/lux_arena.scn"
const SOLID := ["terrain", "lane", "trail", "stone", "rimstone", "housestone", "plazastone", "rock", "brick",
		"plaster", "earth", "obelisk", "trunk", "roof", "rooftile", "tile", "iron", "scorch"]
const CANOPY := ["tree", "shadowtree", "leafred", "leafcedar", "willow"]
const SPACE := ["planet", "moon", "atmo", "asteroid", "star", "starwarm", "galaxyA", "galaxyB",
		"galaxycore", "nebula", "planetring"]
const SPAWN_X := 187.2
const SPAWN_TOP := 5.25
const STYLE_ORDER := ["gothic", "gloomwood", "blend"]

## The three looks. shrink = how many screen pixels make one game pixel.
const STYLES := {
	"gothic": {"title": "Gothic", "shrink": 1, "quantise": false, "levels": 256.0, "dither": 0.0,
		"brightness": 1.12, "contrast": 1.05, "saturation": 0.78, "tint": Vector3(1.08, 1.0, 0.86),
		"vignette": 0.35, "fog": 0.009, "fog_colour": Color(0.30, 0.24, 0.17), "fog_energy": 0.55,
		"ambient": 2.0, "glow": 0.45},
	"gloomwood": {"title": "Gloomwood", "shrink": 3, "quantise": true, "levels": 16.0, "dither": 0.8,
		"brightness": 1.15, "contrast": 1.2, "saturation": 0.65, "tint": Vector3(0.92, 1.0, 1.08),
		"vignette": 0.55, "fog": 0.012, "fog_colour": Color(0.04, 0.045, 0.07), "fog_energy": 1.0,
		"ambient": 0.9, "glow": 0.35},
	"blend": {"title": "Blend", "shrink": 2, "quantise": true, "levels": 36.0, "dither": 0.45,
		"brightness": 1.12, "contrast": 1.1, "saturation": 0.75, "tint": Vector3(1.05, 1.0, 0.92),
		"vignette": 0.45, "fog": 0.009, "fog_colour": Color(0.16, 0.12, 0.11), "fog_energy": 0.7,
		"ambient": 1.4, "glow": 0.4},
}

var container: SubViewportContainer
var viewport: SubViewport
var world: Node3D
var env: Environment
var sky_light: DirectionalLight3D
var phases: PhaseManager
var orbit: SolisLuna
var shield: KeyShield
var climb: ClimbVolume
var player: Pugil
var dummy: Pugil
var rig: CameraRig
var hud_top: Label
var hud_info: Label
var style_name := "blend"
var parts := {}   # material name -> Array of MeshInstance3D
var retro: ShaderMaterial
var spawns: Array[Vector3] = []
var ready_done := false


func _ready() -> void:
	randomize()
	_build_view()
	_build_world()
	# Colliders need a physics step before rays can hit them.
	await get_tree().physics_frame
	await get_tree().physics_frame
	_place_pugils()
	_build_hud()
	apply_style(style_name)
	ready_done = true
	var tour_dir := _arg("tour")
	if tour_dir != "":
		var tour: Node = load("res://scripts/tour.gd").new()
		add_child(tour)
		tour.run(self, tour_dir)


func _arg(key: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + key + "="):
			return a.substr(key.length() + 3)
	return ""


# ---------- view: low-resolution game picture + the look shader ----------

func _build_view() -> void:
	container = SubViewportContainer.new()
	container.stretch = true
	container.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	container.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(container)
	container.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	viewport = SubViewport.new()
	viewport.audio_listener_enable_3d = true
	viewport.handle_input_locally = false
	container.add_child(viewport)
	retro = ShaderMaterial.new()
	retro.shader = load("res://shaders/retro.gdshader")
	container.material = retro
	world = Node3D.new()
	world.name = "World"
	viewport.add_child(world)


func apply_style(n: String) -> void:
	style_name = n
	var s: Dictionary = STYLES[n]
	container.stretch_shrink = s.shrink
	for k in ["quantise", "levels", "dither", "brightness", "contrast", "saturation", "tint", "vignette"]:
		retro.set_shader_parameter(k, s[k])
	env.fog_density = s.fog
	env.fog_light_color = s.fog_colour
	env.fog_light_energy = s.fog_energy
	env.glow_intensity = s.glow
	phases.ambient_scale = s.ambient


# ---------- the world ----------

func _build_world() -> void:
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.012, 0.008, 0.022)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_energy = 1.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.1
	env.glow_enabled = true
	env.glow_bloom = 0.02
	env.glow_hdr_threshold = 1.3
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	world.add_child(we)

	sky_light = DirectionalLight3D.new()
	sky_light.name = "SkyLight"
	sky_light.shadow_enabled = true
	sky_light.directional_shadow_max_distance = 160.0
	world.add_child(sky_light)

	var arena: Node3D
	if ResourceLoader.exists(ARENA_SCENE):
		arena = (load(ARENA_SCENE) as PackedScene).instantiate()
	else:
		# Not built yet: build it now (this takes a minute or two). Run tools/build_arena.gd
		# once in the editor to save it, and the game starts quickly from then on.
		push_warning("art/lux_arena.scn not found: building the arena now. Run tools/build_arena.gd to save it.")
		arena = ArenaGenerator.new().build()
	arena.name = "LuxArena"
	world.add_child(arena)
	for mi in arena.find_children("*", "MeshInstance3D", true, false):
		var key := String(mi.name)
		if not parts.has(key):
			parts[key] = []
		parts[key].append(mi)
		var mat := mi.get_active_material(0) as BaseMaterial3D
		if mat and (mat.emission_enabled or mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if key in SPACE and mat:
			mat.disable_fog = true   # the starry sky stays clear through the fog
		if key in SOLID or key in CANOPY:
			mi.create_trimesh_collision()
			if key in CANOPY:
				for c in mi.get_children():
					if c is StaticBody3D:
						c.collision_layer = 2
						c.collision_mask = 0

	# Match clock and the spheres.
	phases = PhaseManager.new()
	phases.name = "Phases"
	phases.sky_light = sky_light
	phases.environment = env
	orbit = SolisLuna.new()
	orbit.name = "SolisLuna"
	orbit.solis_parts.assign(_parts(["solis", "solisrays"]))
	orbit.luna_parts.assign(_parts(["luna", "lunadark", "lunahalo"]))
	orbit.phases = phases
	world.add_child(orbit)
	phases.orbit = orbit
	world.add_child(phases)

	# The Key's shield and 18 m zap zone.
	shield = KeyShield.new()
	shield.name = "KeyOfVeritas"
	shield.light_matter.assign(_parts(["shieldlight"]))
	shield.dark_matter.assign(_parts(["shielddark"]))
	world.add_child(shield)
	var key_box := _bounds(_parts(["shieldlight"]))
	shield.global_position = key_box.get_center() if key_box.size != Vector3.ZERO else Vector3(0, 140, 0)

	# The climbable Dark Obelisk.
	var ob := _bounds(_parts(["obelisk"]))
	if ob.size != Vector3.ZERO:
		climb = ClimbVolume.new()
		climb.name = "ObeliskClimb"
		climb.size = ob.size + Vector3(3, 0, 3)
		world.add_child(climb)
		climb.global_position = ob.get_center()

	_add_lights()


func _parts(names: Array) -> Array:
	var out := []
	for n in names:
		out.append_array(parts.get(n, []))
	return out


func _bounds(meshes: Array) -> AABB:
	var box := AABB()
	var first := true
	for mi in meshes:
		var b: AABB = mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


# ---------- gas lamps and torches ----------

func _add_lights() -> void:
	var lamps := Node3D.new()
	lamps.name = "GasLamps"
	world.add_child(lamps)
	for c in _clusters(_parts(["gaslight"]), 1.5):
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.72, 0.4)
		l.light_energy = 2.5
		l.omni_range = 14.0
		l.shadow_enabled = false
		lamps.add_child(l)
		l.global_position = c
		var cl := ConcealLight.new()
		cl.radius = 10.0
		l.add_child(cl)
	# Torches, braziers and lit windows: no light of their own (for speed), but they expose Vampires.
	var glows := Node3D.new()
	glows.name = "TorchAndWindowGlow"
	world.add_child(glows)
	for c in _clusters(_parts(["glow"]), 1.0):
		if c.y > 40.0:
			continue   # nothing to hide from up there
		var cl := ConcealLight.new()
		cl.radius = 6.0
		cl.strength = 0.8
		glows.add_child(cl)
		cl.global_position = c


## Groups a mesh's vertices into separate blobs (one per lamp) and returns their centres.
func _clusters(meshes: Array, cell: float) -> Array[Vector3]:
	var sum := {}
	var cnt := {}
	for mi in meshes:
		var verts: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var xf: Transform3D = mi.global_transform
		for v in verts:
			var p := xf * v
			var k := Vector3i(floori(p.x / cell), floori(p.y / cell), floori(p.z / cell))
			sum[k] = sum.get(k, Vector3.ZERO) + p
			cnt[k] = cnt.get(k, 0) + 1
	var out: Array[Vector3] = []
	var seen := {}
	for start in sum.keys():
		if seen.has(start):
			continue
		seen[start] = true
		var total := Vector3.ZERO
		var n := 0
		var queue := [start]
		while not queue.is_empty():
			var k: Vector3i = queue.pop_back()
			total += sum[k]
			n += cnt[k]
			for dx in [-1, 0, 1]:
				for dy in [-1, 0, 1]:
					for dz in [-1, 0, 1]:
						var nk := Vector3i(k.x + dx, k.y + dy, k.z + dz)
						if sum.has(nk) and not seen.has(nk):
							seen[nk] = true
							queue.append(nk)
		if n > 0:
			out.append(total / n)
	return out


# ---------- Pugiles ----------

func _ray(from: Vector3, to: Vector3, mask: int) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, mask)
	return world.get_world_3d().direct_space_state.intersect_ray(q)


func _find_spawn(x: float) -> Vector3:
	var hit := _ray(Vector3(x, 30, 0), Vector3(x, -30, 0), 1)
	if not hit.is_empty() and hit.position.y > 3.0 and hit.position.y < 8.0:
		return hit.position + Vector3.UP * 0.05
	return Vector3(x, SPAWN_TOP, 0)


func _place_pugils() -> void:
	spawns = [_find_spawn(-SPAWN_X), _find_spawn(SPAWN_X)]
	player = make_pugil("Pugil (You)", "Test Pugil", PhaseTuning.Faction.VAMPIRE, 0, spawns[0], true)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	rig.target = player
	world.add_child(rig)
	player.camera_rig = rig
	var spot = find_forest_spot(spawns[0])
	if spot != null:
		dummy = make_pugil("Training Dummy (enemy Vampire)", "Training Dummy", PhaseTuning.Faction.VAMPIRE, 1, spot, false)
		dummy.look_at(Vector3(spawns[0].x, spot.y, spawns[0].z), Vector3.UP)
	else:
		push_warning("No forest spot found for the training dummy.")


func make_pugil(node_name: String, pugil_name: String, faction: PhaseTuning.Faction, team: int, at: Vector3, local: bool) -> Pugil:
	var p := Pugil.new()
	p.name = node_name
	p.pugil_name = pugil_name
	p.faction = faction
	p.team = team
	p.is_local_player = local
	var shape := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.45
	cap.height = 2.0
	shape.shape = cap
	shape.position = Vector3(0, 1, 0)
	p.add_child(shape)

	# Placeholder body: a capsule with a glowing visor so you can see which way it faces.
	var body := MeshInstance3D.new()
	body.name = "Body"
	var cm := CapsuleMesh.new()
	cm.radius = 0.45
	cm.height = 2.0
	body.mesh = cm
	body.position = Vector3(0, 1, 0)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = p.faction_colour()
	mat.emission_enabled = true
	mat.emission = p.faction_colour()
	mat.emission_energy_multiplier = 0.4
	mat.roughness = 0.8
	body.material_override = mat
	p.body_material = mat
	p.add_child(body)
	var visor := MeshInstance3D.new()
	visor.name = "Visor"
	var bm := BoxMesh.new()
	bm.size = Vector3(0.5, 0.12, 0.15)
	visor.mesh = bm
	visor.position = Vector3(0, 1.55, -0.38)
	var vm := StandardMaterial3D.new()
	vm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	vm.albedo_color = Color(0.95, 0.95, 1.0)
	visor.material_override = vm
	p.add_child(visor)

	var conceal := Concealment.new()
	conceal.name = "Concealment"
	conceal.pugil = p
	conceal.body = body
	p.add_child(conceal)

	world.add_child(p)
	p.global_position = at
	p.spawn_point = at
	p.look_at(Vector3(0, at.y, 0), Vector3.UP)   # face the centre
	return p


## A spot on open ground under the tree crowns, 30-110 m from `near`.
func find_forest_spot(near: Vector3):
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var best = null
	var best_d := INF
	for i in 800:
		var a := rng.randf() * TAU
		var r := lerpf(30.0, 110.0, rng.randf())
		var p := near + Vector3(cos(a) * r, 0, sin(a) * r)
		var hit := _ray(Vector3(p.x, 200, p.z), Vector3(p.x, -50, p.z), 1)
		if hit.is_empty() or String(hit.collider.get_parent().name) != "terrain":
			continue
		var g: Vector3 = hit.position
		if _ray(g + Vector3.UP * 1.6, g + Vector3.UP * 60.0, 2).is_empty():
			continue
		var d := g.distance_squared_to(near)
		if d < best_d:
			best_d = d
			best = g
	return best


# ---------- HUD ----------

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	hud_top = Label.new()
	hud_top.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	hud_top.offset_top = 10
	hud_top.add_theme_font_size_override("font_size", 22)
	_shadowed(hud_top)
	layer.add_child(hud_top)
	hud_info = Label.new()
	hud_info.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hud_info.grow_vertical = Control.GROW_DIRECTION_BEGIN
	hud_info.offset_left = 14
	hud_info.offset_bottom = -12
	hud_info.add_theme_font_size_override("font_size", 15)
	_shadowed(hud_info)
	layer.add_child(hud_info)


static func _shadowed(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)


static func _clock(t: float) -> String:
	var s := maxi(0, floori(t))
	return "%02d:%02d" % [s / 60, s % 60]


func _process(_delta: float) -> void:
	if not ready_done:
		return
	var phase_text := "Veiled: both spheres dim"
	if phases.current_phase == PhaseTuning.Phase.SOLIS:
		phase_text = "SOLIS shines"
	elif phases.current_phase == PhaseTuning.Phase.LUNA:
		phase_text = "LUNA shines"
	var next := "reveal in " if phases.current_phase == PhaseTuning.Phase.NEUTRAL else "change in "
	hud_top.text = "%s   %s   (%s%s)" % [_clock(phases.match_time), phase_text, next, _clock(phases.time_to_next_change())]

	var c: Concealment = player.get_node("Concealment")
	var faction_name: String = PhaseTuning.Faction.keys()[player.faction].capitalize()
	var effect := roundi((player.phase_multiplier - 1.0) * 100.0)
	var lines := [
		"%s   %s   level %d   look: %s" % [player.pugil_name, faction_name, player.level, STYLES[style_name].title],
		"Health %d / %d" % [ceili(player.health), player.max_health],
		"Phase effect " + ("none" if effect == 0 else ("+" if effect > 0 else "") + str(effect) + "%"),
	]
	if player.faction == PhaseTuning.Faction.VAMPIRE:
		lines.append("Concealment %d%%   light %d%%   %s" % [roundi(c.concealment * 100), roundi(c.light_level * 100),
				"(under canopy)" if c.under_canopy else "(in the open)"])
	if player.climbing:
		lines.append("Climbing")
	if player.is_dead():
		lines.append("Zapped. Respawning...")
	lines.append("WASD move · Shift sprint · Space jump · push into the obelisk to climb")
	lines.append("F1 faction · F2 next phase · F3 look · F4 see yourself as an enemy · [ ] level · F12 screenshot · Esc mouse")
	hud_info.text = "\n".join(lines)


# ---------- keys ----------

func _input(event: InputEvent) -> void:
	if not ready_done:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rig.look(event.relative)
	elif event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE:
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_F1:
				player.faction = ((player.faction + 1) % 3) as PhaseTuning.Faction
			KEY_F2:
				phases.skip_to_next_change()
			KEY_F3:
				apply_style(STYLE_ORDER[(STYLE_ORDER.find(style_name) + 1) % STYLE_ORDER.size()])
			KEY_F4:
				var c: Concealment = player.get_node("Concealment")
				c.preview_as_enemy = not c.preview_as_enemy
			KEY_BRACKETLEFT:
				player.level = maxi(1, player.level - 1)
			KEY_BRACKETRIGHT:
				player.level = mini(Pugil.MAX_LEVEL, player.level + 1)
			KEY_F12:
				var path := "user://veritas_%d.png" % Time.get_unix_time_from_system()
				get_viewport().get_texture().get_image().save_png(path)
				print("Saved ", ProjectSettings.globalize_path(path))
