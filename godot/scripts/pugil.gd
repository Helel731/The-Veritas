## The Veritas - a Pugil: identity, health, phase effect and Smite-style movement.
## The Pugil faces where the camera looks (so aimed abilities go where you aim),
## walks and sprints relative to the camera, jumps, and climbs ClimbVolumes.
## Only the local player reads the keyboard; others (the training dummy) stand still.
class_name Pugil
extends CharacterBody3D

const MAX_LEVEL := 20

@export var pugil_name := "Test Pugil"
@export var faction: PhaseTuning.Faction = PhaseTuning.Faction.VAMPIRE
@export var team := 0
@export_range(1, 20) var level := 1
@export var max_health := 600.0
@export var is_local_player := false
@export var camera_rig: Node3D

@export var walk_speed := 6.0
@export var sprint_speed := 9.0
@export var jump_height := 1.4
@export var gravity := 22.0
@export var climb_speed := 3.5
@export var respawn_seconds := 4.0

## The team of the player at this computer; other teams are enemies.
static var local_team := 0
## The faction of the player at this computer. Vampires sense other Vampires'
## shadow selves, so the forest cloak never hides a Vampire from a Vampire.
static var local_faction: PhaseTuning.Faction = PhaseTuning.Faction.VAMPIRE

var health := 600.0
var spawn_point := Vector3.ZERO
var phase_multiplier := 1.0
var climbing := false
var body_material: StandardMaterial3D
## Tests can drive the Pugil without a keyboard: x = strafe, y = forward.
var input_override = null   # Vector2 or null

var _respawn_timer := 0.0


func _ready() -> void:
	add_to_group("pugils")
	health = max_health
	floor_max_angle = deg_to_rad(46.0)
	floor_snap_length = 0.6
	collision_layer = 4      # "pugil"
	collision_mask = 1       # walks on the world, passes under the canopy


func strength01() -> float:
	return (level - 1.0) / (MAX_LEVEL - 1.0)


## Movement gets half the phase effect, so phases never make anyone feel stuck.
func move_multiplier() -> float:
	return 1.0 + (phase_multiplier - 1.0) * 0.5


func is_enemy_of_local() -> bool:
	return team != local_team


func is_dead() -> bool:
	return health <= 0.0


func damage(amount: float) -> void:
	if is_dead() or amount <= 0.0:
		return
	health = maxf(0.0, health - amount)
	if is_dead():
		_respawn_timer = respawn_seconds


func faction_colour() -> Color:
	match faction:
		PhaseTuning.Faction.ANGEL: return Color(1.0, 0.9, 0.62)
		PhaseTuning.Faction.DEMON: return Color(0.75, 0.08, 0.06)
	return Color(0.42, 0.2, 0.7)


func _physics_process(delta: float) -> void:
	var pm: PhaseManager = get_tree().get_first_node_in_group("phase_manager")
	phase_multiplier = pm.multiplier_for(faction, strength01()) if pm else 1.0
	if is_local_player:
		local_faction = faction

	if is_dead():
		_respawn_timer -= delta
		if _respawn_timer <= 0.0:
			global_position = spawn_point
			velocity = Vector3.ZERO
			health = max_health
		return

	var input := Vector2.ZERO
	if input_override != null:
		input = input_override
	elif is_local_player:
		input = Vector2(
			float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
			float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S))).limit_length(1.0)

	var forward := -global_basis.z
	if camera_rig:
		forward = camera_rig.flat_forward()
		global_basis = Basis.looking_at(forward, Vector3.UP)   # face where the camera looks
	forward.y = 0.0
	forward = forward.normalized()
	var right := forward.cross(Vector3.UP)
	var wish := forward * input.y + right * input.x
	var sprint := is_local_player and input_override == null and Input.is_physical_key_pressed(KEY_SHIFT)
	var speed := (sprint_speed if sprint else walk_speed) * move_multiplier()

	# Climbing: inside a ClimbVolume, pushing toward its centre, with stone within reach.
	climbing = false
	if input.y > 0.1:
		for v in get_tree().get_nodes_in_group("climb"):
			if v.contains(global_position + Vector3.UP):
				var to_centre: Vector3 = v.global_position - global_position
				to_centre.y = 0.0
				if to_centre.length() > 0.1 and forward.dot(to_centre.normalized()) > 0.3 and _wall_ahead(to_centre.normalized()):
					climbing = true
				break
	if climbing:
		velocity = Vector3.UP * climb_speed * move_multiplier() + right * input.x * climb_speed * 0.5 + forward * 0.5
		move_and_slide()
		return

	if is_on_floor():
		velocity.y = -1.0
		if is_local_player and input_override == null and Input.is_physical_key_pressed(KEY_SPACE):
			velocity.y = sqrt(2.0 * gravity * jump_height)
	else:
		velocity.y -= gravity * delta
	velocity.x = wish.x * speed
	velocity.z = wish.z * speed
	move_and_slide()


func _wall_ahead(dir: Vector3) -> bool:
	var space := get_world_3d().direct_space_state
	var from := global_position + Vector3.UP
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * 1.3, 1, [get_rid()])
	return not space.intersect_ray(q).is_empty()
