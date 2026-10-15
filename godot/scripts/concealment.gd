## The Veritas - Vampires merging with the forest's shadows (a Thief-style light gem).
##
## Ten times a second the Vampire measures the light on it:
##  - under the tree canopy it starts in shadow; in the open it is exposed;
##  - Solis brightens the forest a little, Luna deepens its shadows;
##  - gas lamps, torches and braziers (group "conceal_lights") expose it nearby.
## The result, `concealment` (0..1), darkens the Vampire as enemies see it.
## "Harder to see" rather than invisible (capped at max_concealment); the design
## doc still lists full invisibility vs. harder-to-see as open.
## Vampires are never hidden from other Vampires: they sense each other's shadow selves.
class_name Concealment
extends Node

@export var pugil: Pugil
@export var body: MeshInstance3D
@export var canopy_mask := 2
@export var canopy_check_height := 60.0
@export var sample_interval := 0.1
@export_range(0.0, 1.0) var max_concealment := 0.85
@export var fade_speed := 3.0
## At or below this light level: fully concealed. At or above exposed_level: fully seen.
@export_range(0.0, 1.0) var dark_level := 0.12
@export_range(0.0, 1.0) var exposed_level := 0.5
## Show the effect on your own Vampire too (for testing).
@export var preview_as_enemy := false
@export_range(0.0, 1.0) var max_darken := 0.92

var concealment := 0.0
var light_level := 0.0
var under_canopy := false
var _target := 0.0
var _next := 0.0


func _physics_process(delta: float) -> void:
	if pugil == null:
		return
	if pugil.faction != PhaseTuning.Faction.VAMPIRE:
		_target = 0.0
		under_canopy = false
		light_level = 0.0
	elif Time.get_ticks_msec() / 1000.0 >= _next:
		_next = Time.get_ticks_msec() / 1000.0 + sample_interval
		sample()
	concealment = move_toward(concealment, _target, fade_speed * delta)
	_apply_look()


## Measures the light now (also used by tests).
func sample() -> void:
	var head := pugil.global_position + Vector3.UP * 1.6
	var space := pugil.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(head, head + Vector3.UP * canopy_check_height, canopy_mask)
	under_canopy = not space.intersect_ray(q).is_empty()

	var pm: PhaseManager = get_tree().get_first_node_in_group("phase_manager")
	var s := pm.solis_weight if pm else 0.0
	var l := pm.luna_weight if pm else 0.0
	var sky := (0.08 + 0.17 * s - 0.05 * l) if under_canopy else (0.6 + 0.3 * s)

	var lamps := 0.0
	for c in get_tree().get_nodes_in_group("conceal_lights"):
		lamps = maxf(lamps, c.light_at(head))
	light_level = clampf(1.0 - (1.0 - clampf(sky, 0.0, 1.0)) * (1.0 - lamps), 0.0, 1.0)
	_target = max_concealment * clampf(inverse_lerp(exposed_level, dark_level, light_level), 0.0, 1.0)


func _apply_look() -> void:
	if body == null or pugil.body_material == null:
		return
	# The cloak hides a Vampire from enemy Angels and Demons. Another Vampire senses its
	# shadow self in the forest shade (the Vampiric law forbids them to fight their own kind,
	# so a Vampire against Vampire fight is a true challenge: they cannot hide from each other).
	var viewer_is_vampire := Pugil.local_faction == PhaseTuning.Faction.VAMPIRE
	var seen_by_enemy := (pugil.is_enemy_of_local() and not viewer_is_vampire) or preview_as_enemy
	var k := 1.0 - (concealment * max_darken if seen_by_enemy else 0.0)
	var c := pugil.faction_colour()
	pugil.body_material.albedo_color = Color(c.r * k, c.g * k, c.b * k)
	pugil.body_material.emission_energy_multiplier = 0.4 * k
