## The Veritas - the match clock and the Solis/Luna phases.
##
## Minutes 0-3: neutral. A spell keeps Solis and Luna dim; no Pugil gets a phase effect.
## Minute 3:    the reveal. Solis or Luna (random each match) begins to shine.
## After that:  they alternate every `phase_length` seconds.
## It also drives the light: dim starlight while neutral, warm gold from Solis,
## cold silver-blue from Luna, cross-fading at each change.
class_name PhaseManager
extends Node

signal phase_changed(phase: int)

@export var tuning: PhaseTuning
@export var reveal_time := 180.0
## Seconds each phase lasts after the reveal (still open in the design doc).
@export var phase_length := 180.0
@export var transition_time := 6.0
@export var random_start := true
@export var forced_start: PhaseTuning.Phase = PhaseTuning.Phase.SOLIS

@export var sky_light: DirectionalLight3D
@export var environment: Environment
@export var orbit: Node   # SolisLuna

@export var neutral_light := Color(0.55, 0.60, 0.85)
@export var neutral_energy := 0.25
@export var solis_light := Color(1.0, 0.80, 0.52)
@export var solis_energy := 1.1
@export var luna_light := Color(0.60, 0.70, 1.0)
@export var luna_energy := 0.55
@export var neutral_ambient := Color(0.07, 0.06, 0.11)
@export var solis_ambient := Color(0.20, 0.15, 0.10)
@export var luna_ambient := Color(0.08, 0.10, 0.17)

var match_time := 0.0
var current_phase: PhaseTuning.Phase = PhaseTuning.Phase.NEUTRAL
var starting_phase: PhaseTuning.Phase
## 0..1, how brightly each sphere shines right now (smoothed for visuals).
var solis_weight := 0.0
var luna_weight := 0.0
## Multiplies the ambient/fog brightness; set by the style preset.
var ambient_scale := 1.0


func _ready() -> void:
	add_to_group("phase_manager")
	if tuning == null:
		tuning = PhaseTuning.new()
	if random_start:
		starting_phase = PhaseTuning.Phase.SOLIS if randf() < 0.5 else PhaseTuning.Phase.LUNA
	else:
		starting_phase = forced_start if forced_start != PhaseTuning.Phase.NEUTRAL else PhaseTuning.Phase.SOLIS
	_apply_light()


static func other(p: PhaseTuning.Phase) -> PhaseTuning.Phase:
	return PhaseTuning.Phase.LUNA if p == PhaseTuning.Phase.SOLIS else PhaseTuning.Phase.SOLIS


func evaluate(t: float) -> PhaseTuning.Phase:
	if t < reveal_time:
		return PhaseTuning.Phase.NEUTRAL
	var n := int(floor((t - reveal_time) / maxf(1.0, phase_length)))
	return starting_phase if n % 2 == 0 else other(starting_phase)


func multiplier_for(faction: PhaseTuning.Faction, strength01: float) -> float:
	return tuning.multiplier(faction, current_phase, strength01)


## Seconds until the reveal or the next swap.
func time_to_next_change() -> float:
	if match_time < reveal_time:
		return reveal_time - match_time
	return phase_length - fmod(match_time - reveal_time, maxf(1.0, phase_length))


## Test helper: jump to just past the next change.
func skip_to_next_change() -> void:
	match_time += time_to_next_change() + 0.01


## Test helper: show a phase immediately (no cross-fade).
func force_phase(p: PhaseTuning.Phase) -> void:
	if p == PhaseTuning.Phase.NEUTRAL:
		match_time = 0.0
	else:
		starting_phase = p
		match_time = reveal_time + 0.01
	current_phase = evaluate(match_time)
	solis_weight = 1.0 if current_phase == PhaseTuning.Phase.SOLIS else 0.0
	luna_weight = 1.0 if current_phase == PhaseTuning.Phase.LUNA else 0.0
	phase_changed.emit(current_phase)
	_apply_light()


func _process(delta: float) -> void:
	match_time += delta
	var p := evaluate(match_time)
	if p != current_phase:
		current_phase = p
		phase_changed.emit(p)
	var step := delta / transition_time if transition_time > 0.0 else 1.0
	solis_weight = move_toward(solis_weight, 1.0 if current_phase == PhaseTuning.Phase.SOLIS else 0.0, step)
	luna_weight = move_toward(luna_weight, 1.0 if current_phase == PhaseTuning.Phase.LUNA else 0.0, step)
	_apply_light()


func _apply_light() -> void:
	var s := solis_weight
	var l := luna_weight
	var n := clampf(1.0 - s - l, 0.0, 1.0)
	if environment:
		environment.ambient_light_color = (neutral_ambient * n + solis_ambient * s + luna_ambient * l) * ambient_scale
	if sky_light == null:
		return
	sky_light.light_color = neutral_light * n + solis_light * s + luna_light * l
	sky_light.light_energy = neutral_energy * n + solis_energy * s + luna_energy * l
	# Light falls from the shining sphere; while neutral it is high, soft starlight.
	var neutral_basis := Basis.from_euler(Vector3(deg_to_rad(-70.0), deg_to_rad(30.0), 0.0))
	var b := neutral_basis
	if orbit and s + l > 0.001:
		var from_solis := Basis.looking_at(-orbit.solis_position().normalized(), Vector3.UP)
		var from_luna := Basis.looking_at(-orbit.luna_position().normalized(), Vector3.UP)
		var lit := from_solis.slerp(from_luna, l / (s + l))
		b = neutral_basis.slerp(lit, clampf(s + l, 0.0, 1.0))
	sky_light.global_basis = b.orthonormalized()
