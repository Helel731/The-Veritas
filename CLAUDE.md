# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## The project

The Veritas is a third-person 5v5 MOBA in the style of Smite and Nosgoth. Its champions are called **Pugiles** (singular **Pugil**). Angels, Demons and Vampires fight in the **Lux Arena** for the **Key of Veritas** on the **Dark Obelisk**. Two spheres, **Solis** and **Luna**, drive a phase cycle that buffs or debuffs each faction.

The same arena is implemented three times, and the implementations must stay consistent with one another:

| Folder | Role |
|---|---|
| `generator/lux_arena.cpp` | The original procedural generator (C++). It writes `lux_arena.obj`/`.mtl` for Blender (`setup_blender.py`). This is the reference design for the layout. |
| `fteqw/` | **The current playable game** (Checkpoint 2.x, "the Gloomwood look"): FTEQW engine, LibreQuake textures plus our own generated ones, our own GLSL shaders, QuakeC game code. `fteqw/tools/lux_arena_q.cpp` is a later version of the C++ generator, with a `--quake` export (`quake_export.inc`). The user's focus is now this version. |
| `godot/` | A Godot 4.7 test project in pure GDScript. `godot/arena/arena_generator.gd` is a port of the C++ generator. The gameplay prototypes (phases, Key shield, Vampire cloak, climbing) live here. |
| `archive/unity/` | The abandoned Unity starter kit. Kept for reference only; don't develop here. |

Shared conventions across the generators: units are metres, Y is up, and the island has radius `R = 260` (520 m across). The default seed is 1337. Detail levels are `low`, `medium` and `high`. In FTEQW, 32 Quake units = 1 m. Solis and Luna, the dome's floating lanterns, the constellation web and the dome's ribs/frame/rings are deliberately left out of the current maps (the dome is pure glass).

## Commands

C++ generators (no build system; compile them directly):
```sh
g++ -O2 -std=c++17 generator/lux_arena.cpp -o lux_arena      # ./lux_arena [--seed N] [--detail low|medium|high] [out_basename]
cd fteqw/tools && g++ -O2 -std=c++17 lux_arena_q.cpp -o lux_arena_q
./lux_arena_q --detail low --quake <game>/veritas            # writes luxarena.map + bakes vertex lighting
```

FTEQW pipeline (run from `fteqw/`, in this order after changing the generator):
```sh
tools/make_textures.py <LibreQuake>/texture-wads <game>/veritas   # texture set from LibreQuake
tools/compile_map.sh bsp                                          # q3map2 (netradiant-custom), ~3 min; paths via Q3MAP2 / GAMEBASE env vars
fteqcc -srcfile veritas/qcsrc/progs.src                           # QuakeC -> veritas/progs.dat
```
`compile_map.sh light` exists but is very slow and normally not needed, because the generator bakes the lighting itself.

Godot:
- Build the arena: run `tools/build_arena.gd` as an EditorScript (Script editor → File → Run). It saves `res://art/lux_arena.scn`. Its `SEED`, `DETAIL` and `WITH_SOLIS_LUNA` constants are at the top. Rebuild after changing anything in `arena/`, the textures, or those constants. If the scene is missing, `main.gd` builds the arena at startup instead, which takes a minute or two.
- **Self-test:** `godot --path godot -- --tour=<output_dir>`. `scripts/tour.gd` checks walking, the canopy cloak, the phase effects, the Key's zap and climbing. It prints `PASS`/`FAIL` lines and a `TOUR SUMMARY:` line, saves screenshots in each look, and then quits. This is the only automated test. There is no linter or unit-test framework.

Neither Godot nor FTEQW is installed in the cloud container by default. The FTEQW tools can be built from source:
- **fteqcc:** clone `fte-team/fteqw`, then run `make qcc` in `engine/qclib`. This gives `fteqcc.bin`.
- **q3map2:** clone `Garux/netradiant-custom`, then run `make BUILD=release DOWNLOAD_GAMEPACKS=no DEPENDENCIES_CHECK=off ASSIMP_INTERNAL=yes binaries-q3map2`. This gives `install/q3map2.x86_64`.
  - It needs `libxml2-dev` and `libjpeg-dev`.
  - Under GCC 13, change `.xyz{ 0 }`, `.st{ 0 }` and `.normal{ 0 }` in `c_bspDrawVert_t0` (`tools/quake3/q3map2/q3map2.h`) to `= Vector3( 0 )` / `= Vector2( 0 )`.
- **Dedicated server, for testing:** run `make sv-rel FTE_TARGET=linux64` in `engine`. Start it with `-basedir <dir>`, where `<dir>` holds `default.fmf`, an `lq1/` folder (it can be empty) and `veritas/`. Bots can be added from QuakeC with `spawnclient()` (#454).

## Architecture (Godot)

- `scenes/main.tscn` is nearly empty. **`scripts/main.gd` assembles the whole scene at runtime**: it loads or builds the arena, adds colliders, the sky light, the `PhaseManager`, the Key's `KeyShield`, the `ClimbVolume` on the obelisk, gas lamps, the player `Pugil` with its `CameraRig`, an enemy Vampire training dummy, the HUD, and the retro post-process. This is why the editor's 3D view of `main.tscn` looks empty.
- **Material names are the contract between the generator and the game.** `ArenaGenerator` emits meshes grouped by material name. `main.gd` classifies them with its `SOLID`, `CANOPY` and `SPACE` lists:
  - `SOLID` meshes get world colliders.
  - `CANOPY` meshes (the tree crowns) get colliders on physics layer 2, "canopy".
  - `SPACE` meshes are the backdrop and get no colliders.

  If you add or rename a material in `arena_generator.gd` or `arena_materials.gd`, update these lists too.
- Physics layers (`project.godot`): 1 `world`, 2 `canopy`, 3 `pugil`.
- Gameplay flow:
  - `PhaseManager` runs the match clock: neutral until `reveal_time` (180 s), then Solis or Luna at random, alternating every `phase_length`. It cross-fades the light and emits `phase_changed`.
  - `PhaseTuning` (a Resource) holds the faction × phase multipliers. The Vampire's Solis debuff fades with level.
  - `Concealment` raycasts up to the canopy layer and samples nearby lights in the `"conceal_lights"` group (`ConcealLight`) to compute how hidden a Vampire is from enemies.
- The look is chosen from the `STYLES` table in `main.gd` (gothic, gloomwood, blend) and applied through `shaders/retro.gdshader`. `TEXTURE_SHADE` and `RETRO_PIXELS` in `arena/arena_materials.gd` affect every texture at once.
- **The Darkness** (model only, not in the game yet): `godot/darkness/darkness.tscn` instances `darkness.glb` (the design-sheet version, written by `fteqw/tools/make_darkness_godot.py`, which reuses `make_darkness_sheet.py` at high detail and converts to Godot axes and metres). `darkness.gd` is a `@tool` script that assigns the shaders by material name, runs the lightning (the same timing as the FTEQW shaders) through shader parameters, and adds smoke emitters and lights on BoneAttachment3Ds at runtime (unowned, so not saved). The project treats GDScript warnings as errors, so type everything (`floorf`, not `floor`).
- `arena/arena_mesh.gd` is the mesh-building helper used by the generator. The generator itself is one large file (~2,200 lines) of layout constants and builders for each feature (castles, forest, rivers, dome, obelisk and so on).

## Architecture (FTEQW)

- `fteqw/default.fmf` is the game manifest. It sets the base game `lq1` (LibreQuake) and the game directory `veritas`.
- The game code is `veritas/qcsrc/veritas.qc`. It is built via `progs.src` on the engine's own generated definitions (`csqc/fteextensions.qc`, from FTEQW's `pr_dumpplatform`) plus our own `veritas_defs.qc` (the few standard Quake constants, fields and helpers our code uses). It no longer uses LibreQuake's GPL-2 `defs.qc`, so our QuakeC carries no copyleft. It handles teams, spawns and respawning after falling off the island.
- **Shaders: the engine's standard shading (the user's choice).** Every surface in `scripts/veritas.shader`, `darkness.shader` and `huginn.shader` now uses plain engine stages (`map`, `rgbGen vertex` / `lightingDiffuse`, `blendFunc`, `tcMod`), with no `program` lines. The sky is a standard sky layer using `textures/veritas/sky_space.png`. The body and feathers are lit white darkened by a `const` colour; the eyes glow by additive blending; the throne's debris now holds still. The GLSL programs described below remain in `glsl/` for reference but are **not used** (only the unused `look_*` screen looks still reference them). Don't reintroduce custom programs unless the user asks.
- **The former custom shaders (unused, for reference):** `veritas/scripts/veritas.shader` gives every surface an entry, and the GLSL programs are in `veritas/glsl/`:
  - `veritas_wall`: every solid surface, with baked vertex light, `GRIME=x`, `MOSS`, and `VOID` (the obelisk).
  - `veritas_relief`: surfaces with a `_norm` relief map (the sand, and the bark with `UPRIGHT`).
  - `veritas_water`: rivers, moats and the lake.
  - `veritas_glass`: the pure-glass dome (no ribs or frame, by the user's choice).
  - `veritas_shield`: the Key's shield (`#DARK` for the inner shell).
  - `veritas_stars`: the violet nebula sky.
  - `veritas_gloom`: the whole-screen look. `autoexec.cfg` defines `look_gloomwood`, `look_gothic` and `look_plain`, and sets `r_renderscale`.

  Program options are passed in the name: `program veritas_wall#GRIME=0.45#MOSS`. FTEQW defines `!!cvardf` values with `%g`, so wrap them in `float()`. The engine source in the FTEQW repository (`engine/gl/gl_shader.c`, `engine/shaders/glsl/defaultwall.glsl`) is the reference for what shaders can use.
- **Generated textures** (`fteqw/tools/`, our own code, made to match the user's reference pictures):
  - `make_sand.py`: `sand_orange` and its `_norm`.
  - `make_bark.py`: `bark` and its `_norm`.
  - `make_marble.py`: `obelisk_black`. Its `STONE` and `VEINS` constants are set to the user's chosen 55% darker stone and 55% whiter veins.
  - `make_fx_textures.py`: `fx_noise` and `fx_streaks`.

  Copy `sand_orange`, `bark` and `obelisk_black` into `godot/textures/` as well. Don't rerun `make_textures.py` over these three, or it will overwrite them with the old LibreQuake versions.
- **Shader changes don't need a map recompile.** Only the generator, `surfaceparm` lines or `quake_export.inc` do.
- **The Darkness** (the user's alter ego, `veritas/qcsrc/darkness.qc`): **only the Author may be The Darkness.** Challenge-response: a player with userinfo `_darkness 1` is held while the server (cvar `darkness_key`) sends `dk_challenge <nonce>`; the client-side QuakeC (`veritas/qcsrc/csqc/darkness_cs.qc` → `veritas/csprogs.dat`, built on the engine-generated `fteextensions.qc`) answers `cmd dk_answer sha256(key:nonce)` only if it holds the key and `darkness_want` is 1; `SV_ParseClientCommand` verifies it, else a normal Pugil after 6 s. **Nothing public may reveal that the option exists.** The public `autoexec.cfg` only says `exec user.cfg` (a player's own settings). Three private, git-ignored files exist only in the Author's folder `D:\The Veritas_plus The Darkness\veritas\`: `user.cfg` (runs `darkness.cfg`), `darkness.cfg` (the menu, `darkness_on`/`darkness_off`, `darkness_scale`, then `exec darkness_key.cfg`, then `darkness_on`, so the Author enters as The Darkness at every start) and `darkness_key.cfg` (the key and the `mod_menu` option; never read out, never touched). The Author's how-to lives in `The Darkness - private notes.txt` in the root of that folder, not in the README. To change the private files, edit them in the Author's folder only. Keep public READMEs, configs and comments free of how to become The Darkness; the public README describes him only as a figure on a throne. Camera/keys/speeds are switched by `dk_role darkness|pugil` in the CSQC (reset on next connect if left as The Darkness). The Darkness spawns seated on a throne in space (`DK_SEAT`), visible to all, watch-only; away from it, R calls the throne (shadow-mist burst `darkness.vanish`, reappears 78 cm beside him, rising). **The user chose the first design (Checkpoint 3.1: smooth mist figure, egg head, almond eyes, no wisps or claws) as the model to perfect, by their commands only.** It comes from `tools/make_darkness.py` (IQM, 19-joint skeleton, marching-cubes body). The design-sheet version (crown, claws, wisps, thunderstorm shaders) is kept in `tools/make_darkness_sheet.py` and git history (commit c558b37) and is what the Godot model uses; animation indices in the QuakeC must match the order there. The throne follows the user's official design `fteqw/reference/throne_design_sheet.png` (`build_throne()`: jagged `slab`s, carved `ridge`s, `rock` rubble; seat, armrest and step heights must stay as they are so the seated pose fits), lit by its own program `darkness_throne` (`#EMPTY` for throne.iqm). Around it float broken pieces (`build_debris()`, mesh "debris", program `darkness_throne#DEBRIS`): each chunk's centre and rhythm are packed into its texture coordinates (FTEQW doesn't pass IQM vertex colours to these shaders), and the shader turns, bobs and sways them. **The skin is mist (the user's latest direction — the stormy aura is removed).** `darkness_mist` is now one quiet, gloomy pass: cold grey-violet mist drifts and rolls *within* the skin, thicker and thinner in slow billows, a faint light breathing deep inside the densest mist, a soft fraying outline, feet trailing away. No swirling bands, no lightning, no spilling shells. The `darkness_storm` mesh (`build_storm()`) and the three `SHELL` aura passes were removed from `scripts/darkness.shader` and from the models (also a real FPS win); `build_storm()` is kept in `make_darkness.py` for reference but unused. `darkness_eyes` now burns a stronger golden-yellow at ~50% more contrast with a coded glow (a bright inner halo plus a wider soft bloom); the eyes' dynamic light is brighter and more golden (`self.color`/`light_lev` in `DarknessSpawn`). Particles in `veritas/particles/darkness.cfg`. In flight both arms trail by his sides (no raised superman fist). The `darkness.iqm` animation order (indices must match the QuakeC `DK_*` constants) is now: 0 hover, 1 fly, 2 stand_up, 3 sit_down, 4 take_off, 5 settle; `take_off`/`settle` are the short tip-forward/tip-back clips that cross-fade between floating upright and flying (`DK_TURN_TIME`).
- **Huginn, the Dark Crow** (the official companion): a medium raven of near-black glossy feathers with glowing crimson eyes, built by `tools/make_huginn.py` (its own 10-joint skeleton; it reuses make_darkness's shape maths, solver and IQM writer; anims 0 `perch` — turning his head to watch The Darkness, then out into space, looking around — and 1 `flap`). Shaders `veritas/glsl/huginn.glsl` (feathers) and `huginn_eyes.glsl` (crimson eyes), registered in `veritas/scripts/huginn.shader` (added to `scripts/shaderlist.txt`). In `darkness.qc` he is a separate entity (`.dk_crow`, everyone sees him): while The Darkness is seated he is **attached to the throne bone** via `setattachment(c, self, "throne")` with local offset `DK_CROW_OFS`, so the engine carries him with the throne every frame (including its float/bob) with client interpolation — he no longer falls behind. He is smaller than the figure (`c.scale = darkness_scale * HU_SIZE`, 0.6). When The Darkness rises/flies/levitates he bursts into a small puff (`darkness.crowpoof`, much smaller than the throne's `darkness.vanish`) and is removed, reappearing the same way when The Darkness sits. He beats his wings once every `HU_FLAP_GAP` (90 s). The model (`make_huginn.py`) is a leaner raven with a long wedge tail and heavy beak, finer mesh, and layered wing/tail feather geometry (`build_feathers()`, weighted to the wing/tail joints). `huginn.iqm` is a committed build output. Note: because he is attached, his `.origin` is a *local* offset, not a world position — the mist puffs use `HuginnSpot()` (the yaw-rotated world perch) for their location, never `dk_crow.origin`. `DkStandUp` vanishes him before the model swaps away from the seated model.
- `veritas/default.cfg` replaces LibreQuake's default.cfg (where Quake sets its keys), so the keys are set by `veritas/binds.cfg`, run from `autoexec.cfg` at every start.
- **Camera:** our own **free-orbit third-person camera** in the CSQC (`veritas/qcsrc/csqc/camera_cs.qc`, built into `csprogs.dat`) now draws the whole view via `CSQC_UpdateView` — the engine's chase camera is off (`chase_active 0` in `default.cfg`) and `sv_cheats` is no longer needed for it (still on for dev setpos/screenshots). The mouse orbits the camera around the character (`cam_dist`, `cam_height`, `cam_eye` cvars; `dk_role` sets bigger distances for The Darkness); the body faces its **travel**, not the view, so you can orbit round to the front — done both client-side (CSQC rewrites the local player's render yaw from the movement keys, kept in `g_bodyyaw`; skipped for The Darkness, which keeps its seated/standing facing) and server-side (`PugilFacing()` in `veritas.qc` sets a Pugil's networked yaw from its velocity, so other players see it too). Because CSQC owns the screen, `camera_cs.qc` also draws a small HUD (a crosshair, and a Pugil's health). `CSQC_Input_Frame` lives in `camera_cs.qc`.
- `veritas/progs.dat`, `veritas/csprogs.dat` and `veritas/maps/luxarena.bsp` are **committed build outputs**. Rebuild and commit them when you change the QuakeC or the map.

## Large files

These are git-ignored because they are too big for the repository history:
- `luxarena.map` (55 MB) is generated and also stored zipped in `backups/luxarena_map_source.zip`.
- `lux_arena.obj` (46 MB) is generated and also stored zipped in `backups/lux_arena_model.zip`.
- `godot/art/` is built in the editor.

Don't commit them unzipped. Regenerate them, or update the zips.

## Licences

- The textures come from LibreQuake (BSD 3-clause). Keep `LIBREQUAKE_LICENSE.txt` and `TEXTURE_CREDITS.txt` alongside them (in both `fteqw/veritas/` and `godot/textures/`).
- **The QuakeC game code is our own** (`© 2026 The Veritas (Helel731), all rights reserved`), built on the engine's generated definitions and our `veritas_defs.qc`, not on LibreQuake's GPL `defs.qc`. So the game code need not be published.
- Still not ours, and still carrying their own terms for a Steam release (get a person to review before selling): the **FTEQW engine** binary is GPL-2 (its source is public upstream at `fte-team/fteqw`, which satisfies it), LibreQuake **textures** are BSD-3 (keep the credit files), and LibreQuake **assets** the game loads — above all `progs/player.mdl` and anything from the `lq1` base — keep LibreQuake's own licence. `fteextensions.qc` is the engine's generated interface file, not LibreQuake source.

## Working with the user

- **Every change goes to two places, always:** the GitHub repository `Helel731/The-Veritas` (commit and push) **and** the user's own game folder `D:\The Veritas_plus The Darkness` (the Author's copy, reached through the linked computer: copy the changed files into its `veritas\` folder). A downloadable zip plus plain setup steps only when the user asks for one.
- **The Author's key never leaves the Author's copy (the user's standing command):** `darkness_key.cfg`, or any key value, must never be committed, pushed, zipped, printed in chat or written into any other file. Before every commit, check that no key is staged (`git diff --cached` for `darkness_key`). The user's own folder keeps its key untouched: never overwrite, move or delete `veritas\darkness_key.cfg` there. When the user enters their own copy, they enter as The Darkness; people playing the distributed version must not find any sign that the option exists.
- **Steam release (the user's plan):** build the Steam copy from a clean folder of game files, never from the repository with its history or from the Author's folder (it holds the private files). Before release, advise on the remaining traces: the Darkness code and its messages are inside every `progs.dat`/`csprogs.dat` (nobody can use the role without the key, but a careful reader could tell it exists). The QuakeC is now the author's own, so it need not be published; the engine and LibreQuake assets keep their own licences (see Licences).
- **Graphics (the user's standing choice):** the game uses the engine's own base graphics. No whole-screen look by default (the old `look_*` aliases stay available but are not used). Don't build new look variants or send look comparison screenshots; they only use up time.
- **Testing:** don't run or test the game unless the user asks; they test it and report back. When they do ask for screenshots, FTEQW runs headless under `xvfb-run`, and `setpos` must stay inside the sky box (roughly x −17,000..19,000, y −17,500..18,500, z −19,000..13,000 units).
- **Repository:** keep `Helel731/The-Veritas` in sync after every change.

## Style

Code comments and READMEs use plain, British-spelled prose aimed at a non-programmer reader (for example "colour" and "metres"), and source files open with a `## The Veritas - …` doc header that describes what the file does. Follow that style.
