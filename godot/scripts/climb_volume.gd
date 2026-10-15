## The Veritas - a climbable surface, such as the Dark Obelisk.
## Inside this box, a Pugil who pushes forward toward the centre, with stone within
## reach, climbs upward.
class_name ClimbVolume
extends Node3D

@export var size := Vector3(14, 140, 14)


func _ready() -> void:
	add_to_group("climb")


func contains(p: Vector3) -> bool:
	var d := (p - global_position).abs()
	return d.x <= size.x * 0.5 and d.y <= size.y * 0.5 and d.z <= size.z * 0.5
