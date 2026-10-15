# The Veritas: Godot test project

This project is the Lux Arena as a playable test scene in **Godot 4.7**. It has three switchable looks: Gothic, Gloomwood, and a blend of the two.

## Open it

1. **Install Godot 4.7** (standard version, not .NET) from [godotengine.org](https://godotengine.org/download). It's a single download with no installer and no account.
2. **Open the project.** Unzip this folder, start Godot, click **Import**, pick `project.godot` in this folder, then click **Import & Edit**.
3. **Wait for the first import.** Godot imports the arena model the first time, which takes a minute or so.
4. **Press F5**, or the ▶ Play button at the top right.

The whole scene is built when the game starts, by `scripts/main.gd`: the arena, colliders, lights, the Key, the Pugil and the dummy. The editor's 3D view of `main.tscn` therefore looks empty, and that's expected.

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

- **The phase clock.** Both spheres stay dim until 3:00. Then Solis or Luna, chosen at random, starts to shine, the light changes with it, and the two alternate every 3 minutes.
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

## Self-test

Run this from a terminal in the project folder:

```
godot --path . -- --tour=screenshots
```

It checks spawning, walking, the phase rules, the cloak, the Key's zap and climbing, and prints PASS or FAIL for each. Then it saves screenshots of every look into `screenshots/` and quits.

## Files

| File | Purpose |
|---|---|
| `scripts/main.gd` | Builds the scene; looks; HUD; keys |
| `scripts/phase_manager.gd`, `phase_tuning.gd` | Match clock, Solis/Luna, faction effects |
| `scripts/solis_luna.gd` | Moves the spheres around the dome and sets their glow |
| `scripts/key_shield.gd` | Shield pulse and the 18 m zap |
| `scripts/pugil.gd`, `camera_rig.gd`, `climb_volume.gd` | Pugil movement, health, shoulder camera, climbing |
| `scripts/concealment.gd`, `conceal_light.gd` | The Vampire light check |
| `scripts/tour.gd` | The self-test and screenshots |
| `art/lux_arena.glb` | The arena (from `lux_arena.cpp`) |

This is a test build only: one player, placeholder capsule bodies, and no online play yet. Godot's built-in multiplayer comes next.
