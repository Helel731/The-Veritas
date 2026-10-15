## The Veritas - an over-the-shoulder camera like Smite's.
## Mouse to look. A spring arm pulls the camera in when a wall is behind you, but it
## ignores the tree canopy, so the forest never snaps the view in close.
## Esc frees the mouse; click to capture it again.
class_name CameraRig
extends Node3D

@export var target: Node3D
@export var pivot_height := 1.7
@export var shoulder := 0.8
@export var distance := 4.5
@export var sensitivity := 0.12
@export var min_pitch := -50.0
@export var max_pitch := 70.0

var yaw := 0.0
var pitch := -10.0
var camera: Camera3D
var _arm: SpringArm3D
var _pitch_node: Node3D


func _ready() -> void:
	_pitch_node = Node3D.new()
	add_child(_pitch_node)
	_arm = SpringArm3D.new()
	_arm.spring_length = distance
	_arm.collision_mask = 1          # world only, not the canopy
	_arm.margin = 0.2
	var sphere := SphereShape3D.new()
	sphere.radius = 0.3
	_arm.shape = sphere
	_arm.position = Vector3(shoulder, 0.3, 0.0)
	_pitch_node.add_child(_arm)
	camera = Camera3D.new()
	camera.far = 8000.0
	camera.near = 0.1
	camera.fov = 70.0
	_arm.add_child(camera)
	camera.current = true
	if target:
		yaw = rad_to_deg(target.global_rotation.y)
		if target is CollisionObject3D:
			_arm.add_excluded_object(target.get_rid())
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func flat_forward() -> Vector3:
	return Vector3(-sin(deg_to_rad(yaw)), 0.0, -cos(deg_to_rad(yaw)))


## Called by main.gd with the mouse movement in screen pixels.
func look(relative: Vector2) -> void:
	yaw -= relative.x * sensitivity
	pitch = clampf(pitch - relative.y * sensitivity, min_pitch, max_pitch)


## Face a direction (used when placing the camera for tests and screenshots).
func face(forward: Vector3, new_pitch: float) -> void:
	yaw = rad_to_deg(atan2(-forward.x, -forward.z))
	pitch = new_pitch


func _process(_delta: float) -> void:
	if target == null:
		return
	global_position = target.global_position + Vector3.UP * pivot_height
	global_rotation = Vector3(0.0, deg_to_rad(yaw), 0.0)
	_pitch_node.rotation = Vector3(deg_to_rad(pitch), 0.0, 0.0)
