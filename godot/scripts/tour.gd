## The Veritas - automatic self-test and screenshot tour.
## Run:  godot --path . -- --tour=/some/folder
## It checks walking, the canopy cloak, the phase effects, the Key's zap and climbing
## (printing PASS/FAIL lines), then saves screenshots in each look and quits.
extends Node

var main
var results := []


func run(m, dir: String) -> void:
	main = m
	DirAccess.make_dir_recursive_absolute(dir)
	await _frames(30)
	await _tests()
	await _shots(dir)
	print("TOUR SUMMARY: ", ", ".join(results))
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(name: String, ok: bool, detail: String) -> void:
	results.append(("PASS " if ok else "FAIL ") + name)
	print("TEST %s: %s  (%s)" % [name, "PASS" if ok else "FAIL", detail])


func _put(p: Pugil, at: Vector3) -> void:
	p.global_position = at
	p.velocity = Vector3.ZERO


func _ground(x: float, z: float) -> Vector3:
	var hit: Dictionary = main._ray(Vector3(x, 120, z), Vector3(x, -50, z), 1)
	return hit.position if not hit.is_empty() else Vector3(x, 5, z)


func _tests() -> void:
	var p: Pugil = main.player
	var pm: PhaseManager = main.phases

	# 1. The Pugil stands on the spawn platform.
	await _frames(60)
	_check("spawn", p.is_on_floor() and p.global_position.y > 3.0 and p.global_position.y < 8.0,
			"y=%.2f on_floor=%s" % [p.global_position.y, p.is_on_floor()])

	# 2. Walking forward moves it.
	var start := p.global_position
	p.input_override = Vector2(0, 1)
	await _frames(90)
	p.input_override = null
	var moved := Vector2(p.global_position.x - start.x, p.global_position.z - start.z).length()
	_check("walk", moved > 4.0, "moved %.1f m in 1.5 s" % moved)

	# 3. Phase effects per faction.
	var tuning := pm.tuning
	pm.force_phase(PhaseTuning.Phase.SOLIS)
	var A := PhaseTuning.Faction.ANGEL
	var D := PhaseTuning.Faction.DEMON
	var V := PhaseTuning.Faction.VAMPIRE
	var S := PhaseTuning.Phase.SOLIS
	var L := PhaseTuning.Phase.LUNA
	var solis := [tuning.multiplier(A, S, 0.0), tuning.multiplier(D, S, 0.0), tuning.multiplier(V, S, 0.0), tuning.multiplier(V, S, 1.0)]
	pm.force_phase(PhaseTuning.Phase.LUNA)
	var luna := [tuning.multiplier(A, L, 0.0), tuning.multiplier(D, L, 0.0), tuning.multiplier(V, L, 0.0)]
	_check("phase rules", is_equal_approx(solis[0], 1.10) and is_equal_approx(solis[1], 0.94) and is_equal_approx(solis[2], 0.94)
			and is_equal_approx(solis[3], 1.0) and is_equal_approx(luna[0], 0.94) and is_equal_approx(luna[1], 1.10) and is_equal_approx(luna[2], 1.04),
			"Solis A/D/V(lv1)/V(lv20) %s, Luna A/D/V %s" % [str(solis), str(luna)])
	await _frames(2)
	_check("live multiplier", is_equal_approx(p.phase_multiplier, 1.04), "player (Vampire) under Luna: %.2f" % p.phase_multiplier)

	# 4. The enemy dummy under the trees is concealed; in the open it is not.
	var d: Pugil = main.dummy
	if d == null:
		_check("cloak", false, "no dummy placed")
	else:
		var dc: Concealment = d.get_node("Concealment")
		await _frames(90)
		var hidden := dc.concealment
		var luna_light := dc.light_level
		pm.force_phase(PhaseTuning.Phase.SOLIS)
		await _frames(90)
		var solis_hidden := dc.concealment
		var pc: Concealment = p.get_node("Concealment")
		pc.sample()
		_check("cloak", dc.under_canopy and hidden > 0.6 and solis_hidden < hidden and not pc.under_canopy,
				"dummy under canopy=%s, concealment Luna %.2f (light %.2f) / Solis %.2f; player at spawn under canopy=%s"
				% [dc.under_canopy, hidden, luna_light, solis_hidden, pc.under_canopy])

	# 5. The Key zaps a Pugil within 18 m.
	var g := p.gravity
	p.gravity = 0.0
	_put(p, main.shield.global_position + Vector3(0, -12, 4))
	var hp := p.health
	await _frames(70)
	_check("zap", p.health < hp, "health %d -> %d at %.1f m from the Key" % [hp, p.health, (p.global_position + Vector3.UP * 1.2).distance_to(main.shield.global_position)])
	p.gravity = g
	p.health = p.max_health

	# 6. Climbing the obelisk.
	if main.climb:
		var half: float = (main.climb.size.x - 3.0) * 0.5
		var base := _ground(0.0, -(half + 0.7))
		_put(p, base + Vector3.UP * 0.1)
		main.rig.face(Vector3(0, 0, 1), -5.0)
		await _frames(20)
		var y0 := p.global_position.y
		p.input_override = Vector2(0, 1)
		await _frames(150)
		p.input_override = null
		_check("climb", p.global_position.y - y0 > 4.0, "rose %.1f m in 2.5 s (from y=%.1f)" % [p.global_position.y - y0, y0])
	else:
		_check("climb", false, "no obelisk found")

	_put(p, p.spawn_point)
	await _frames(30)


func _snap(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(dir.path_join(name + ".png"))
	print("SHOT ", name)


func _shots(dir: String) -> void:
	var p: Pugil = main.player
	var pm: PhaseManager = main.phases
	var home := signf(p.spawn_point.x)
	var views := []
	# Castle: on the mid lane outside your base, looking back at its walls.
	var lane := _ground(home * 120.0, 0.0)
	views.append(["castle", lane, Vector3(home, 0, 0), 8.0, PhaseTuning.Phase.SOLIS])
	# Forest: beside the hidden enemy dummy, under Luna (it sits left of centre).
	if main.dummy:
		var dpos: Vector3 = main.dummy.global_position
		var back := (p.spawn_point - dpos)
		back.y = 0
		back = back.normalized()
		var side := back.cross(Vector3.UP)
		var stand := _ground(dpos.x + back.x * 7.0 + side.x * 3.0, dpos.z + back.z * 7.0 + side.z * 3.0)
		var look := (dpos - stand)
		look.y = 0
		views.append(["forest", stand, look.normalized().rotated(Vector3.UP, deg_to_rad(-12.0)), -4.0, PhaseTuning.Phase.LUNA])
	# Obelisk: on the mid lane, looking up at the obelisk and the Key.
	var mid := _ground(-home * 105.0, 0.0)
	views.append(["obelisk", mid, Vector3(home, 0, 0), 26.0, PhaseTuning.Phase.SOLIS])

	for style in main.STYLE_ORDER:
		main.apply_style(style)
		for v in views:
			pm.force_phase(v[4])
			_put(p, v[1] + Vector3.UP * 0.1)
			main.rig.face(v[2], v[3])
			await _frames(25)
			await _snap(dir, "%s_%s" % [style, v[0]])

	# The phases side by side on the castle view, in the blended look.
	main.apply_style("blend")
	for ph in [PhaseTuning.Phase.NEUTRAL, PhaseTuning.Phase.LUNA]:
		pm.force_phase(ph)
		_put(p, views[0][1] + Vector3.UP * 0.1)
		main.rig.face(views[0][2], views[0][3])
		await _frames(25)
		await _snap(dir, "phase_%s" % PhaseTuning.Phase.keys()[ph].to_lower())

	# The whole arena from above, through the glass dome.
	var cam := Camera3D.new()
	cam.far = 8000.0
	cam.fov = 60.0
	main.world.add_child(cam)
	cam.global_position = Vector3(0, 260, 430)
	cam.look_at(Vector3(0, 0, 20), Vector3.UP)
	cam.current = true
	for style in ["gothic", "blend"]:
		main.apply_style(style)
		pm.force_phase(PhaseTuning.Phase.SOLIS)
		await _frames(25)
		await _snap(dir, "%s_aerial" % style)
	main.rig.camera.current = true
	cam.queue_free()
