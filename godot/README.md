# The Veritas: Godot reference project

A small **Godot 4.7** project kept for reference. The arena that used to be here has been removed. What remains:

- **The Darkness** (`darkness/`): the design-sheet version of the model (`darkness.glb`, written by `fteqw/tools/make_darkness_godot.py`) with its shaders. `darkness.tscn` is the project's starting scene, so pressing **F5** shows him.
- **Gameplay prototypes** (`scripts/`), as code to draw on later. They no longer have a scene that runs them:

| File | What it is |
|---|---|
| `pugil.gd` | A Pugil (champion): movement, jumping, climbing |
| `camera_rig.gd` | The third-person camera |
| `phase_manager.gd`, `phase_tuning.gd` | The Solis/Luna phase cycle and its faction strengths and weaknesses |
| `solis_luna.gd` | The two spheres themselves |
| `concealment.gd`, `conceal_light.gd` | How hidden a Vampire is, from cover and nearby lights |
| `key_shield.gd` | The Key of Veritas's shield |
| `climb_volume.gd` | A surface a Pugil can climb |
| `shaders/retro.gdshader` | The old whole-screen retro look |

## Open it

1. Install **Godot 4.7** (standard version, not .NET) from [godotengine.org](https://godotengine.org/download).
2. Start Godot, click **Import**, pick `project.godot` in this folder, then **Import & Edit**.
3. Press **F5** to see The Darkness.

The project treats GDScript warnings as errors, so keep everything typed.
