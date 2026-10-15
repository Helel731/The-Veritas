# The Veritas

A third-person 5v5 MOBA in the style of Smite and Nosgoth. The champions are called Pugiles. Angels, Demons and Vampires fight in the Lux Arena for the Key of Veritas on the Dark Obelisk.

## What's in this repository

| Folder | What it holds |
|---|---|
| `fteqw/` | **The current game**: the Lux Arena in the FTEQW engine with LibreQuake textures (Checkpoint 1). The setup steps are in `fteqw/README.md`. |
| `generator/` | The original arena generator (`lux_arena.cpp`, C++), which builds the whole Lux Arena as a 3D model, with Blender setup (`setup_blender.py`) and materials. |
| `godot/` | The Godot 4.7 test project (GDScript), kept for engine testing. |
| `archive/unity/` | The Unity starter kit (C#). Set aside; kept for reference. |
| `screenshots/` | Pictures of the arena: `original/` from the generator, `fteqw/` from the engine. |

## Large files that are not stored here

These are produced by the code, so they're left out to keep the repository small:
- **`luxarena.map`** (the FTEQW map source, 55 MB). Run `lux_arena_q --detail low --quake <game>/veritas` from `fteqw/tools/` to make it.
- **`lux_arena.obj`** (the arena model, 46 MB). Run the generator in `generator/` to make it.

The compiled FTEQW map (`fteqw/veritas/maps/luxarena.bsp`) and the Godot arena model (`godot/art/lux_arena.glb`) **are** stored here, so both can be played straight away.

## Licences

The textures come from LibreQuake (BSD 3-clause). The QuakeC game code is GPL-2. The details are in `fteqw/veritas/LIBREQUAKE_LICENSE.txt` and `fteqw/veritas/TEXTURE_CREDITS.txt`. The world, story and design of The Veritas are the author's own.
