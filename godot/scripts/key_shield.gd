## The Veritas - the light-and-dark shield around the Key of Veritas.
## The visible shield is a small sphere just larger than the Key; light and dark
## matter pulse in turn. Every Pugil within `zap_radius` (18 m) of the Key is
## zapped, whatever their faction. Place this node at the Key.
class_name KeyShield
extends Node3D

@export var zap_radius := 18.0
@export var zap_interval := 0.75
@export var zap_damage := 45.0
@export var light_matter: Array[MeshInstance3D] = []
@export var dark_matter: Array[MeshInstance3D] = []
@export var pulse_seconds := 2.4

var _timer := 0.0
var _light_mats: Array[StandardMaterial3D] = []
var _dark_mats: Array[StandardMaterial3D] = []
var _light_base := 1.0
var _dark_base := 1.0
var _bolt_mat: StandardMaterial3D
var _bolts: Array = []   # [MeshInstance3D, seconds left]


func _ready() -> void:
	_light_mats = _private_materials(light_matter)
	_dark_mats = _private_materials(dark_matter)
	if not _light_mats.is_empty():
		_light_base = _light_mats[0].emission_energy_multiplier
	if not _dark_mats.is_empty():
		_dark_base = _dark_mats[0].emission_energy_multiplier
	_bolt_mat = StandardMaterial3D.new()
	_bolt_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_bolt_mat.albedo_color = Color(0.92, 0.86, 1.0)
	_bolt_mat.emission_enabled = true
	_bolt_mat.emission = Color(0.85, 0.8, 1.0)
	_bolt_mat.emission_energy_multiplier = 4.0


static func _private_materials(parts: Array[MeshInstance3D]) -> Array[StandardMaterial3D]:
	var out: Array[StandardMaterial3D] = []
	for mi in parts:
		var src := mi.get_active_material(0) as StandardMaterial3D
		if src == null:
			continue
		var m: StandardMaterial3D = src.duplicate()
		mi.material_override = m
		out.append(m)
	return out


func _process(delta: float) -> void:
	var t := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * TAU / maxf(0.1, pulse_seconds))
	for m in _light_mats:
		m.emission_energy_multiplier = _light_base * lerpf(0.4, 1.8, t)
	for m in _dark_mats:
		m.emission_energy_multiplier = _dark_base * lerpf(1.8, 0.4, t)

	_timer += delta
	if _timer >= zap_interval:
		_timer = 0.0
		for p in get_tree().get_nodes_in_group("pugils"):
			if p.is_dead():
				continue
			var chest: Vector3 = p.global_position + Vector3.UP * 1.2
			if chest.distance_to(global_position) <= zap_radius:
				p.damage(zap_damage)
				_show_bolt(global_position, chest)

	for i in range(_bolts.size() - 1, -1, -1):
		_bolts[i][1] -= delta
		if _bolts[i][1] <= 0.0:
			_bolts[i][0].queue_free()
			_bolts.remove_at(i)


## A jagged bolt from the Key to the Pugil, gone in a fraction of a second.
func _show_bolt(from: Vector3, to: Vector3) -> void:
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP, _bolt_mat)
	var n := 10
	for i in n:
		var p := from.lerp(to, i / float(n - 1))
		if i > 0 and i < n - 1:
			p += Vector3(randf_range(-0.8, 0.8), randf_range(-0.8, 0.8), randf_range(-0.8, 0.8))
		im.surface_add_vertex(p)
	im.surface_end()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	get_parent().add_child(mi)   # the 3D world
	_bolts.append([mi, 0.18])
