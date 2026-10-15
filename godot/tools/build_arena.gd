@tool
## The Veritas - builds the Lux Arena and saves it as res://art/lux_arena.scn.
##
## How to run: open this file in Godot's Script editor, then File > Run (Ctrl+Shift+X).
## The editor freezes for a minute or two while it builds; the Output panel at the
## bottom shows the progress. Run it again whenever the arena generator, the
## textures or the settings below change.
extends EditorScript

## Different numbers give different forests, rocks, clouds and galaxies.
const SEED := 1337
## "low", "medium" or "high": how many trees, rocks and segments.
const DETAIL := "medium"
## Solis and Luna are left out for now; set true to put them back on their orbit.
const WITH_SOLIS_LUNA := false
const OUT := "res://art/lux_arena.scn"


func _run() -> void:
	var gen := ArenaGenerator.new()
	gen.world_seed = SEED
	gen.detail = 0.6 if DETAIL == "low" else (1.6 if DETAIL == "high" else 1.0)
	gen.with_solis_luna = WITH_SOLIS_LUNA
	gen.progress = func(line: String) -> void: print(line)
	print("Building the Lux Arena (%s detail)..." % DETAIL)
	var root := gen.build()
	for child in root.get_children():
		child.owner = root
	var scene := PackedScene.new()
	var err := scene.pack(root)
	if err == OK:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://art"))
		err = ResourceSaver.save(scene, OUT, ResourceSaver.FLAG_COMPRESS)
	root.free()
	if err == OK:
		print("Saved %s. Press F5 to play." % OUT)
	else:
		push_error("Could not save the arena (error %d)." % err)
