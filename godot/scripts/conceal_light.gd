## The Veritas - a light that exposes hiding Vampires (gas lamps, torches, braziers).
class_name ConcealLight
extends Node3D

## Metres this light reaches for stealth purposes.
@export var radius := 10.0
@export_range(0.0, 1.0) var strength := 1.0


func _ready() -> void:
	add_to_group("conceal_lights")


## 0..1 light this source puts on a point.
func light_at(p: Vector3) -> float:
	var d := p.distance_to(global_position)
	if d >= radius:
		return 0.0
	var f := 1.0 - d / radius
	return strength * f * f
