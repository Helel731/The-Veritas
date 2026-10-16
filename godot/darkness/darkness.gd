@tool
extends Node3D
## The Veritas - The Darkness, the user's alter ego, at the highest detail (Godot 4).
##
## The model itself (darkness.glb: the body of living shadow, its clawed hands, the wisps of
## shadow curling off it, the eyes, the skeleton and the animations) is made by
## fteqw/tools/make_darkness_godot.py from the user's official design sheet
## (fteqw/reference/darkness_design_sheet.png). This script brings it to life:
##   - puts the shaders on it: the storm of shadow (darkness_body + two soft layers of
##     darkness_shell), the writhing wisps, the glowing eyes;
##   - runs the thunderstorm at medium speed: every couple of seconds lightning flickers
##     inside The Darkness, lighting its shadow, wisps and smoke from within, and a real
##     light flashes on whatever is near it;
##   - adds puffs of shadow-smoke boiling off its body and trailing behind it as it moves;
##   - a faint golden light from its eyes;
##   - plays an animation (loops it when it is a looping one).
## It runs in the editor too, so opening darkness.tscn shows The Darkness alive.

const ANIMATIONS := ["hover", "fly", "stand_up", "sit_down", "sit", "sit_float"]
const LOOPING := ["hover", "fly", "sit", "sit_float"]

## Which animation plays.
@export_enum("hover", "fly", "stand_up", "sit_down", "sit", "sit_float") var animation: String = "hover":
	set(v):
		animation = v
		_play()
## How fast the storm runs (1 = medium, as asked).
@export_range(0.25, 3.0, 0.05) var storm_speed: float = 1.0
## Lightning flickering inside The Darkness.
@export var lightning: bool = true
## Puffs of shadow-smoke boiling off the body.
@export var smoke: bool = true:
	set(v):
		smoke = v
		for e in _emitters:
			e.emitting = v

var _player: AnimationPlayer
var _mats: Array[ShaderMaterial] = []
var _flash_light: OmniLight3D
var _emitters: Array[GPUParticles3D] = []
var _t := 0.0

const BODY := preload("res://darkness/darkness_body.gdshader")
const SHELL := preload("res://darkness/darkness_shell.gdshader")
const WISPS := preload("res://darkness/darkness_wisps.gdshader")
const EYES := preload("res://darkness/darkness_eyes.gdshader")
const SMOKE := preload("res://darkness/darkness_smoke.gdshader")


func _ready() -> void:
	var mesh_inst := _find(self, "MeshInstance3D") as MeshInstance3D
	var skel := _find(self, "Skeleton3D") as Skeleton3D
	_player = _find(self, "AnimationPlayer") as AnimationPlayer
	if mesh_inst == null or skel == null:
		push_warning("The Darkness: darkness.glb is missing or not imported yet.")
		return
	_dress(mesh_inst)
	_add_smoke(skel)
	_add_lights(skel)
	if _player:
		for a in LOOPING:
			if _player.has_animation(a):
				_player.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	_play()


func _find(node: Node, type_name: String) -> Node:
	for c in node.get_children():
		if c.is_class(type_name):
			return c
		var f := _find(c, type_name)
		if f:
			return f
	return null


func _play() -> void:
	if _player and _player.has_animation(animation):
		_player.play(animation)


# ---- the shaders on the model's three parts (body, wisps, eyes)
func _dress(mi: MeshInstance3D) -> void:
	_mats.clear()
	for i in mi.mesh.get_surface_count():
		var src := mi.mesh.surface_get_material(i)
		var part := src.resource_name if src else ""
		if part == "":
			part = ["darkness_body", "darkness_wisps", "darkness_eyes"][mini(i, 2)]
		var m := ShaderMaterial.new()
		if part.ends_with("body"):
			m.shader = BODY
			var near_layer := ShaderMaterial.new()
			near_layer.shader = SHELL
			near_layer.set_shader_parameter("shell", 1.6)
			near_layer.set_shader_parameter("thickness", 0.45)
			var far_layer := ShaderMaterial.new()
			far_layer.shader = SHELL
			far_layer.set_shader_parameter("shell", 3.8)
			far_layer.set_shader_parameter("thickness", 0.22)
			near_layer.next_pass = far_layer
			m.next_pass = near_layer
			_mats.append(m)
			_mats.append(near_layer)
			_mats.append(far_layer)
		elif part.ends_with("wisps"):
			m.shader = WISPS
			_mats.append(m)
		else:
			m.shader = EYES
			m.render_priority = 100                  # drawn after the shadow's soft layers
		mi.set_surface_override_material(i, m)


# ---- smoke boiling off the body, from several joints; it stays behind in the air
func _add_smoke(skel: Skeleton3D) -> void:
	var smoke_mat := ShaderMaterial.new()
	smoke_mat.shader = SMOKE
	_mats.append(smoke_mat)
	var quad := QuadMesh.new()
	quad.size = Vector2(0.4, 0.4)
	quad.material = smoke_mat

	var proc := ParticleProcessMaterial.new()
	proc.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	proc.emission_sphere_radius = 0.14
	proc.direction = Vector3(0, 1, 0)
	proc.spread = 180.0
	proc.initial_velocity_min = 0.05
	proc.initial_velocity_max = 0.3
	proc.gravity = Vector3(0, 0.12, 0)              # shadow-smoke rises slowly
	proc.damping_min = 0.2
	proc.damping_max = 0.5
	proc.turbulence_enabled = true                  # the storm's churn
	proc.turbulence_noise_strength = 1.2
	proc.turbulence_noise_scale = 2.5
	proc.turbulence_noise_speed = Vector3(0.15, 0.25, 0.15)
	proc.turbulence_influence_min = 0.08
	proc.turbulence_influence_max = 0.18
	proc.angle_min = 0.0
	proc.angle_max = 360.0
	proc.angular_velocity_min = -60.0
	proc.angular_velocity_max = 60.0
	proc.scale_min = 0.5
	proc.scale_max = 1.2
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.35))
	grow.add_point(Vector2(1.0, 1.0))
	var grow_tex := CurveTexture.new()
	grow_tex.curve = grow
	proc.scale_curve = grow_tex
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.set_color(1, Color(1, 1, 1, 0))
	fade.add_point(0.2, Color(1, 1, 1, 0.85))
	fade.add_point(0.6, Color(1, 1, 1, 0.5))
	var fade_tex := GradientTexture1D.new()
	fade_tex.gradient = fade
	proc.color_ramp = fade_tex

	# (joint, puffs alive at once)
	var sources := [["chest", 40], ["pelvis", 30], ["head", 24], ["l_arm", 18], ["r_arm", 18],
		["l_fore", 16], ["r_fore", 16], ["l_shin", 28], ["r_shin", 28], ["l_foot", 40], ["r_foot", 40]]
	for src in sources:
		if skel.find_bone(src[0]) < 0:
			continue
		var at := BoneAttachment3D.new()
		at.bone_name = src[0]
		skel.add_child(at)
		var e := GPUParticles3D.new()
		e.amount = src[1]
		e.lifetime = 2.6
		e.local_coords = false                       # puffs stay where they were made
		e.process_material = proc
		e.draw_pass_1 = quad
		e.visibility_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
		e.emitting = smoke
		at.add_child(e)
		_emitters.append(e)


# ---- the light of the eyes, and the lightning's flash
func _add_lights(skel: Skeleton3D) -> void:
	if skel.find_bone("head") >= 0:
		var at := BoneAttachment3D.new()
		at.bone_name = "head"
		skel.add_child(at)
		var eye := OmniLight3D.new()
		eye.light_color = Color(1.0, 0.72, 0.2)
		eye.light_energy = 0.6
		eye.omni_range = 1.6
		eye.position = Vector3(0, 0.12, -0.14)       # in front of the face
		at.add_child(eye)
	if skel.find_bone("chest") >= 0:
		var at2 := BoneAttachment3D.new()
		at2.bone_name = "chest"
		skel.add_child(at2)
		_flash_light = OmniLight3D.new()
		_flash_light.light_color = Color(0.7, 0.72, 1.0)
		_flash_light.light_energy = 0.0
		_flash_light.omni_range = 6.0
		_flash_light.shadow_enabled = true
		at2.add_child(_flash_light)


# ---- the thunderstorm: one strike about every two seconds, a quick double flicker
func _hash(n: float) -> float:
	var x := sin(n * 127.1) * 43758.5453
	return x - floorf(x)


func _process(delta: float) -> void:
	_t += delta * storm_speed
	var rate := 0.55
	var slot := floorf(_t * rate)
	var since := fmod(_t * rate, 1.0) / rate
	var seed := _hash(slot + 0.37)
	var dt := since - _hash(slot + 7.3) * 0.9
	var f := 0.0
	if lightning and seed >= 0.3 and dt >= 0.0:
		f = exp(-dt * 13.0)
		if dt >= 0.13:
			f += 0.7 * exp(-(dt - 0.13) * 9.0)
	var strike_z := lerpf(-32.0, 36.0, _hash(seed * 91.7))
	for m in _mats:
		m.set_shader_parameter("storm_time", _t)
		m.set_shader_parameter("flash", f)
		m.set_shader_parameter("strike_z", strike_z)
		m.set_shader_parameter("strike_seed", seed)
	if _flash_light:
		_flash_light.light_energy = f * 4.0
