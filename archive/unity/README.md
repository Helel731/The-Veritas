# The Veritas: Unity starter kit

> **Note:** the arena model (`lux_arena.obj`) is not stored in this repository because of its size. Make it with the generator in `generator/` and place it in `Assets/Veritas/Art/Arena/`.

This kit turns the Lux Arena into a playable test scene in Unity, with a Gloomwood-style retro look.

## Before you start

You need **Unity 6** (any 6000.x LTS version) and a project made from the **Universal 3D** template, which uses the URP renderer.

## Install

1. Close Unity, or leave it open; either works.
2. Copy the **`Assets/Veritas`** folder from this kit into your project's **`Assets`** folder.
3. Go back to Unity and wait for it to import. The arena model is large, so the first import takes a minute or two.
4. From the menu bar, choose **Veritas → Set Up Lux Arena Test Scene**.
   - The tool builds the materials, imports the arena and adds colliders.
   - It lights the scene and places the Key's zap zone, the climbable obelisk, a test Pugil and an enemy Vampire training dummy.
   - It saves the result as `Assets/Veritas/Scenes/LuxArena_Test.unity`.
5. Press **Play**.

## Controls

| Key | What it does |
|---|---|
| WASD, mouse | Move and look |
| Shift | Sprint |
| Space | Jump |
| Walk into the obelisk and hold W | Climb |
| F1 | Change your faction (Angel, Demon or Vampire) |
| F2 | Skip to the next phase change (otherwise the reveal comes at 3:00) |
| F3 | Turn the retro look on or off |
| F4 | See your own Vampire the way an enemy would |
| [ and ] | Level down and up (a Vampire's Solis debuff shrinks as it levels) |
| Esc | Free the mouse; click to capture it again |

## What to test

- **The phase clock.** Both spheres stay dim until 3:00. Then Solis or Luna starts to shine, chosen at random, and the light over the arena changes with it.
- **Faction effects.** The HUD shows each faction's phase effect:
  - Angels: +10% under Solis, −6% under Luna.
  - Demons: the reverse.
  - Vampires: +4% under Luna, and −6% under Solis that fades as they level.

  These numbers are placeholders. You can change them in `Assets/Veritas/Settings/PhaseTuning`.
- **The Vampire cloak.**
  - Walk into the forest as a Vampire and watch the Concealment meter.
  - Find the enemy dummy under the trees near your base and see how well it hides.
  - Step under a gas lamp and you're exposed.
  - Luna deepens the shadows and Solis thins them.
- **The Key.** Climb the obelisk. Within 18 m of the Key the shield zaps you, whatever your faction.
- **The look.** Select the Main Camera and tune **Retro Screen**:
  - Vertical Resolution (default 360)
  - Colour Levels
  - Dither

## Tips

- **If shadows only appear close to you:** open your URP asset (Project Settings → Graphics) and raise **Shadows → Max Distance** to about 150.
- **If only a few lamps light the ground:** check that your URP Renderer's **Rendering Path** is **Forward+**. The default Forward path lights each object with at most 8 lamps.
- **For pixel textures:** put them in `Assets/Veritas/Art/Textures`. They import with sharp pixels automatically. The arena model doesn't have texture coordinates yet; that comes with the art pass.

## What's inside

| File | Purpose |
|---|---|
| `Scripts/PhaseManager.cs` | Match clock, the minute-3 reveal, Solis/Luna alternation and the scene light |
| `Scripts/PhaseTuning.cs` | Buff and debuff numbers per faction and phase |
| `Scripts/SolisLunaOrbit.cs` | Moves the spheres around the dome and sets their glow (dim or shining) |
| `Scripts/KeyShieldZone.cs` | The pulsing light/dark shield and the 18 m zap |
| `Scripts/VampireConcealment.cs`, `ConcealLight.cs` | The Thief-style light check behind the Vampire cloak |
| `Scripts/ThirdPersonController.cs`, `OverShoulderCamera.cs`, `ClimbVolume.cs` | Smite-style movement, the shoulder camera and climbing |
| `Scripts/PugilStats.cs`, `Health.cs` | Faction, team, level, health and respawn |
| `Scripts/RetroScreen.cs`, `Shaders/RetroScreen.shader` | Low-resolution, reduced-colour, dithered picture |
| `Scripts/DebugHUD.cs`, `InputShim.cs` | Test HUD and keys; works with both Unity input systems |
| `Editor/ArenaSetup.cs` | The one-click scene builder |
| `Editor/RetroTextureImporter.cs` | Sharp-pixel texture import |

This is a test build only: one player, placeholder capsule bodies and no networking yet.
