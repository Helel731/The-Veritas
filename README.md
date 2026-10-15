# The Veritas

A third-person 5v5 MOBA in the style of Smite and Nosgoth. The champions are called Pugiles. Angels, Demons and Vampires fight in the Lux Arena for the Key of Veritas on the Dark Obelisk.

## What's in this repository

| Folder | What it holds |
|---|---|
| `fteqw/` | **The current game**: the Lux Arena in the FTEQW engine with LibreQuake textures, our own shaders, and The Darkness (Checkpoint 3). The setup steps are in `fteqw/README.md`. |
| `generator/` | The original arena generator (`lux_arena.cpp`, C++), which builds the whole Lux Arena as a 3D model, with Blender setup (`setup_blender.py`) and materials. |
| `godot/` | The Godot 4.7 project, pure Godot: the arena generator rewritten in GDScript, with LibreQuake textures. Setup steps are in `godot/README.md`. |
| `archive/unity/` | The Unity starter kit (C#). Set aside; kept for reference. |
| `backups/` | Zipped copies of the two large generated files (see below). |
| `screenshots/` | Pictures of the arena: `original/` from the generator, `fteqw/` from the engine. |

## The two large generated files

These are stored **zipped** in `backups/`, because unzipped they are too big to keep in the repository's history:
- **`backups/luxarena_map_source.zip`** contains `luxarena.map`, the FTEQW map source (55 MB unzipped). It goes in `fteqw/veritas/maps/`. It is needed only to recompile the map.
- **`backups/lux_arena_model.zip`** contains `lux_arena.obj` and `lux_arena.mtl`, the full arena model with Solis and Luna (46 MB unzipped), along with the generator and the Blender setup that made it.

Both files can also be remade from the code: run `lux_arena_q --detail low --quake <game>/veritas` (in `fteqw/tools/`) for the map, or the generator in `generator/` for the model.

The compiled FTEQW map (`fteqw/veritas/maps/luxarena.bsp`) **is** stored here, so the Quake version can be played straight away. The Godot version builds its arena itself, in the editor, with one click (see `godot/README.md`).

## Licences

The textures come from LibreQuake (BSD 3-clause). The QuakeC game code is GPL-2. The details are in `fteqw/veritas/LIBREQUAKE_LICENSE.txt` and `fteqw/veritas/TEXTURE_CREDITS.txt`. The world, story and design of The Veritas are the author's own.
