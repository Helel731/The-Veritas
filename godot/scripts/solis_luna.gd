## The Veritas - Solis and Luna circling the outside of the glass dome.
## The arena model already has both spheres on their shared orbit; this turns them
## around the centre and sets how brightly each glows from the PhaseManager:
## both dim while the spell holds, then the active one shines.
class_name SolisLuna
extends Node

@export var solis_parts: Array[MeshInstance3D] = []
@export var luna_parts: Array[MeshInstance3D] = []
## Seconds for one full orbit.
@export var orbit_seconds := 300.0
@export var dim_glow := 0.06
@export var lit_glow := 1.6
@export var phases: PhaseManager

var angle := 0.0
var _solis_centre := Vector3(270, 105, 0)
var _luna_centre := Vector3(-270, 105, 0)
var _parts: Array[MeshInstance3D] = []
var _start: Array[Transform3D] = []
var _mats: Array[StandardMaterial3D] = []
var _base_energy: Array[float] = []
var _base_albedo: Array[Color] = []


func _ready() -> void:
	_solis_centre = _centre(solis_parts, _solis_centre)
	_luna_centre = _centre(luna_parts, _luna_centre)
	_parts.append_array(solis_parts)
	_parts.append_array(luna_parts)
	for mi in _parts:
		_start.append(mi.global_transform)
		# A private copy of the material so its glow can change.
		var src := mi.get_active_material(0) as StandardMaterial3D
		var m: StandardMaterial3D = src.duplicate() if src else StandardMaterial3D.new()
		mi.material_override = m
		_mats.append(m)
		_base_energy.append(m.emission_energy_multiplier)
		_base_albedo.append(m.albedo_color)


static func _centre(parts: Array[MeshInstance3D], fallback: Vector3) -> Vector3:
	if parts.is_empty():
		return fallback
	var box := parts[0].global_transform * parts[0].get_aabb()
	for mi in parts:
		box = box.merge(mi.global_transform * mi.get_aabb())
	return box.get_center()


func solis_position() -> Vector3:
	return _solis_centre.rotated(Vector3.UP, angle)


func luna_position() -> Vector3:
	return _luna_centre.rotated(Vector3.UP, angle)


func _process(delta: float) -> void:
	angle = fmod(angle + TAU / maxf(1.0, orbit_seconds) * delta, TAU)
	var turn := Transform3D(Basis(Vector3.UP, angle), Vector3.ZERO)
	var s := phases.solis_weight if phases else 0.0
	var l := phases.luna_weight if phases else 0.0
	for i in _parts.size():
		# The meshes are modelled in arena space, so turning about the centre moves them along the orbit.
		_parts[i].global_transform = turn * _start[i]
		var w := s if i < solis_parts.size() else l
		_mats[i].emission_energy_multiplier = _base_energy[i] * lerpf(dim_glow, lit_glow, w)
		var a := _base_albedo[i]
		var k := lerpf(0.25, 1.0, w)
		_mats[i].albedo_color = Color(a.r * k, a.g * k, a.b * k, a.a)
