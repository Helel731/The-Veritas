# The Veritas: Godot test project (pure Godot)

This project is the Lux Arena as a playable test scene in **Godot 4.7**, written entirely in Godot's own language (GDScript). The arena itself is built by Godot code, from the same design as the original C++ generator, and wears the old-style LibreQuake textures: castle stone, orange sand, cobbles, slate, bark. It has three switchable looks: Gothic, Gloomwood, and a blend of the two.

The lanterns that floated inside the dome are gone. Solis and Luna are left out of the map for now, as in the stable Quake version.

## Open it

1. **Install Godot 4.7** (standard version, not .NET) from [godotengine.org](https://godotengine.org/download). It's a single download with no installer and no account.
2. **Open the project.** Unzip this folder, start Godot, click **Import**, pick `project.godot` in this folder, then click **Import & Edit**. Godot imports the textures the first time, which takes a few seconds.
3. **Build the arena (once).** In the editor:
   - Click **Script** at the top of the window.
   - Choose **File → Open**, then pick `tools/build_arena.gd`.
   - Choose **File → Run** (or press **Ctrl+Shift+X**).

   The editor freezes for a minute or two while it builds. The **Output** panel at the bottom shows the progress and ends with "Saved res://art/lux_arena.scn".
4. **Press F5**, or the ▶ Play button at the top right.

If you skip step 3, the game builds the arena itself every time it starts, which takes a minute or two. Build it once and it starts quickly.

**When to build again:** after changing a texture, the arena code (`arena/`) or the settings at the top of `tools/build_arena.gd`, which are the forest seed, the detail level, and whether Solis and Luna are included.

The whole scene is put together when the game starts, by `scripts/main.gd`: the arena, colliders, lights, the Key, the Pugil and the dummy. The editor's 3D view of `main.tscn` therefore looks empty, and that's expected. To look at the arena in the editor, open `art/lux_arena.scn` after building it.

## Your own textures

Textures live in `textures/`. Each file covers one kind of surface:

| File | Surface |
|---|---|
| `sand_orange.png` | The ground |
| `cobble.png`, `gravel.png` | Lanes, jungle trails |
| `castle_stone.png` | Castle walls and towers |
| `rim_stone.png` | The outer rim wall |
| `house_stone.png` | Village houses |
| `plaza_stone.png` | The plaza, spawn platforms, bridges |
| `obelisk_black.png` | The Dark Obelisk |
| `red_brick.png`, `plaster_white.png` | The Kremlin-style fort, the Japanese castle |
| `slate.png`, `green_shingle.png`, `terracotta.png` | Roofs |
| `bark.png`, `leaves_*.png` | Trees |
| `rock.png`, `earth.png`, `scorch.png`, `iron.png`, `gold.png` | Rocks, the Norman motte, soot, lamp posts, gilding |

To change one:
1. Replace the file with your own PNG of the same name. It should be square, seamless, and 128 or 256 pixels for the old look.
2. Build the arena again (step 3 above).

Two settings at the top of `arena/arena_materials.gd` change every texture at once:
- **`TEXTURE_SHADE`** sets how bright the textures look (0.6 now, up to 1.0).
- **`RETRO_PIXELS`** gives crisp blocky pixels up close when on, smooth textures when off.

## Controls

| Key | What it does |
|---|---|
| WASD, mouse | Move and look |
| Shift | Sprint |
| Space | Jump |
| Walk into the obelisk and hold W | Climb |
| F1 | Change your faction (Angel, Demon or Vampire) |
| F2 | Skip to the next phase change (otherwise the reveal comes at 3:00) |
| F3 | Switch the look: Gothic → Gloomwood → Blend |
| F4 | See your own Vampire the way an enemy would |
| [ and ] | Level down and up (a Vampire's Solis debuff shrinks as it levels) |
| F12 | Save a screenshot |
| Esc | Free the mouse; click to capture it again |

## What's in it

- **The phase clock.** The clock and the phase effects run even though the spheres aren't in the map yet. Both spheres stay dim until 3:00. Then Solis or Luna, chosen at random, starts to shine, the light changes with it, and the two alternate every 3 minutes.
- **Faction effects** (placeholder numbers, set in `scripts/phase_tuning.gd`):
  - Angels: +10% under Solis, −6% under Luna.
  - Demons: the reverse.
  - Vampires: +4% under Luna, and −6% under Solis that shrinks as they level up.
- **The Key.** Its shield pulses between light and dark and zaps every Pugil within 18 m.
- **Climbing.** The Dark Obelisk can be climbed.
- **The Vampire cloak.** A Thief-style light check:
  - Under the trees a Vampire darkens for enemies.
  - Gas lamps, torches and lit windows expose it.
  - Luna deepens the shadows and Solis thins them.
  - A training dummy, an enemy Vampire, hides in the forest near your base so you can test it.
- **Three looks** (`shaders/retro.gdshader`, plus the style table in `scripts/main.gd`):
  - **Gothic:** full resolution, warm and murky, thick fog, dull earthy colours.
  - **Gloomwood:** one game pixel per 3×3 screen pixels, about 18 shades per colour with dithering, very dark.
  - **Blend:** half resolution, about 40 shades, light dithering, warm fog.

## Files

| File | Purpose |
|---|---|
| `scripts/main.gd` | Builds the scene; looks; HUD; keys |
| `scripts/phase_manager.gd`, `phase_tuning.gd` | Match clock, Solis/Luna, faction effects |
| `scripts/solis_luna.gd` | Moves the spheres around the dome and sets their glow |
| `scripts/key_shield.gd` | Shield pulse and the 18 m zap |
| `scripts/pugil.gd`, `camera_rig.gd`, `climb_volume.gd` | Pugil movement, health, shoulder camera, climbing |
| `scripts/concealment.gd`, `conceal_light.gd` | The Vampire light check |
| `scripts/tour.gd` | A self-test and screenshot tour (`godot --path . -- --tour=screenshots`) |
| `arena/arena_generator.gd` | Builds the whole Lux Arena: layout, ground, water, lanes, rim wall, dome, plaza, obelisk, Key, seven castles, villages, lamps, forest, underside, sky |
| `arena/arena_mesh.gd` | The shapes the generator uses (boxes, towers, rings, spheres...) and the conversion to Godot meshes with texture coordinates |
| `arena/arena_materials.gd` | Colour, glow, transparency and texture of every surface |
| `tools/build_arena.gd` | Builds the arena in the editor and saves it as `art/lux_arena.scn` |
| `textures/` | The LibreQuake textures (BSD licence; see `textures/LIBREQUAKE_LICENSE.txt`) |

This is a test build only: one player, placeholder capsule bodies, and no online play yet. Godot's built-in multiplayer comes next.
