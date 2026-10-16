# The Veritas: FTEQW edition, Checkpoint 3.8.1 (The Darkness and his throne)

Checkpoint 3 adds **The Darkness**, your own alter ego, watching the arena from a throne in space (see below). Checkpoint 2 brought the Gloomwood look, red sand, old glass, bark, water, the nebula sky and the marble obelisk.

This is the Lux Arena as a two-team multiplayer map in the **FTEQW** engine, built on the free **LibreQuake** assets.

## What's in it

- **The stable Lux Arena** (520 m across, 32 Quake units = 1 m). Solis and Luna come later.
  - Seven historical castles with villages.
  - A forest of pines, cypresses, cedars, crimson oaks and willows, about 2,000 trees.
  - Rivers and the lake.
  - The plaza and the Dark Obelisk with the Key and its shield.
  - The glass dome over the island, floating in space.
- **Textures from LibreQuake**, each matched to what it covers:
  - Grey castle-stone blocks for the castles.
  - Large ashlar for the rim wall, rough stone for the houses, flagstones for the plaza.
  - Red brick, white plaster, slate and shingle roofs.
  - Cobbled lanes, gravel trails, **orange sand** ground, bark and leaves, water.
  - The obelisk's black stone, the glass, and the glows are made from or alongside them.
- **A starry night sky written in FTE's GLSL shader language** (`veritas/glsl/veritas_stars.glsl`):
  - Three layers of twinkling stars.
  - The Milky Way with dust lanes, and violet, blue and crimson nebulae.
  - Three planets (one ringed) and two spiral galaxies.
- **Night lighting baked into the map by the generator**, the way Gothic 1 lit its world:
  - Dim violet ambient light and faint starlight.
  - Deep shade under the tree crowns, where Vampires will hide.
  - Warm pools of light from 62 gas lamps and the torches and braziers.
- **The Veritas game code** (QuakeC, `veritas/qcsrc/veritas.qc`):
  - Two teams, filled alternately as players join.
  - Five spawn points per team on each base's platform, facing the centre.
  - 600 health; walking and jumping.
  - Anyone who falls off the island is put back at their base.
  - Third-person camera.
- **Tested here:**
  - The map compiles and runs in FTEQW.
  - A Pugil walks from the west spawn through the castle gate, over the moat bridge and along the mid lane up onto the plaza.
  - Players connect to a dedicated server over the network and are put on opposite teams.

## The look (Checkpoint 2)

The whole game is restyled in the spirit of Gloomwood, with our own shaders only (nothing of theirs):

- **The screen:** the world is drawn at about a third of the screen resolution with crisp, square pixels, then graded:
  - drained colours and deep shadows, so light falls in hard pools;
  - cold blue-green shadows and warm amber lamplight;
  - a few shades per colour, blended with a dither pattern;
  - dark corners and a faint film grain.
- **Stone, sand, roofs and wood:** dirt and damp stains wander across every surface, so no wall looks like one texture repeated. Moss creeps up the lowest few metres of castles, houses, the rim wall, rocks and trunks.
- **Fire:** torches, braziers, lit windows and doorways flicker like real flames, never in step. Gas lamps sputter faintly. The ember lines along the paths breathe slowly.
- **The forest:** the tree crowns rustle and sway in the wind. The willow strands swing the most.
- **Tree bark:** old, deeply furrowed bark, made from code (`tools/make_bark.py`) and lit in 3D. It has thick plates broken into blocks, dark furrows with pale stringy wood showing in them, olive lichen, knots, and moss low down on the trunks.
- **Water:** dark teal. Its surface breaks into soft rounded cells rimmed with thin lines of cold blue light, in two layers that drift and change shape; where the rims cross, the light gathers into bright knots. The waterfalls off the rim rush down in strands.
- **Mist:** low mist creeps between the trunks. Dark haze turns slowly in the shadow groves.
- **The Key's shield:** gold-white light and violet-black dark matter swirl in opposite directions, pulsing in turn, with crackling arcs.
- **The sand:** red-orange powdery earth full of crumbs and clods, made from code (`tools/make_sand.py`). It's lit in 3D: each crumb catches the light on one side and shades on the other, and the hollows between them sink into shadow. A second, larger copy blends in across the arena, so the pattern never visibly repeats.
- **The dome:** pure old glass. Almost invisible straight on, with a cold blue-grey sheen where you look along its curve. Dust, smudges and old rain streaks show on it. A warm flickering shimmer low down reflects the arena's fires, and specks of starlight caught in the glass twinkle, most of all toward its edges.
- **The Dark Obelisk:** polished black marble, made from code (`tools/make_marble.py`): deep blue-black stone with long branching silver veins and a web of fine cracks. A slow shadow climbs it, the veins hold a faint cold light that pulses slowly upward (so it stands out against the night), and its faces catch a cold polished sheen and violet glints.
- **The sky:** a violet-black night with violet nebulae (folded clouds of gas with fine filaments, blue fringes and glowing pink-white hearts). Stars come in many colours, the brightest with four-pointed crosses of light, and faint dark wisps drift across them.

**Switch the look** from the console (~) at any time:

| Command | Look |
|---|---|
| `look_gloomwood` | The default: square pixels, dithered colours, cold shadows, warm light |
| `look_gothic` | Full resolution, murky warm sepia-brown, like Gothic 1 |
| `look_plain` | No filter |

To fine-tune the Gloomwood look, type a setting and a value, then `vid_reload`:
- `r_gloom_levels` (9): shades per colour.
- `r_gloom_dither` (1): dither strength.
- `r_gloom_contrast` (1.3): how deep the shadows sink.
- `r_gloom_saturation` (0.6): colour strength.
- `r_gloom_vignette` (0.6): dark corners.
- `r_gloom_grain` (0.03): film grain.
- `r_renderscale` (-0.36): pixel size. Smaller means chunkier; the minus sign keeps pixels square.

**Where it lives:**
- Programs: `veritas/glsl/` (`veritas_wall`, `veritas_relief`, `veritas_water`, `veritas_glass`, `veritas_shield`, `veritas_gloom`, `veritas_stars`).
- The sand and bark textures: `veritas/textures/veritas/sand_orange.png`, `bark.png` and their `_norm.png` partners, made by `tools/make_sand.py` and `tools/make_bark.py`.
- Every surface's entry: `veritas/scripts/veritas.shader`.
- Effect textures: `veritas/textures/veritas/fx_noise.png` and `fx_streaks.png`, made by `tools/make_fx_textures.py`.
- The look switches: `veritas/autoexec.cfg`.

## The Darkness (only the Author)

The Darkness is a humanoid apparition of dark mist with glowing yellow eyes: the first design, the one you chose to perfect. A storm lives in him: inside, dark clouds churn and roll in different directions, and every couple of seconds lightning flickers deep within; outside, the storm spills out of him, torn bands of storm cloud swirl around his body, gusts tear scraps of shadow off his edges, and his outline is never still. It sits on a throne of dark stone floating in space outside the dome and watches the Pugiles fight. Everyone in the session can see it. For now it only watches: no powers, and it can't be hurt.

- **Join as The Darkness:** in the main menu choose **The Darkness**, then **Join a session as The Darkness** and pick a server, or **Host a session as The Darkness**. **Play as a Pugil instead** switches back.
- **Controls:**
  - Mouse: look. The throne turns with you while you sit.
  - W A S D: move. Seated, the throne levitates along with you.
  - Space or E: rise. C or Ctrl: sink.
  - **R**: stand up from the throne, or sit back down. Away from the throne, R calls it: it dissolves into dark shadow mist where it stood and rises out of the shadows 78 cm beside you. Press R again to sit.
  - Standing, The Darkness hovers upright. Moving fast, it flies in the superman pose.
- **Animations:** sitting, levitating with the throne, standing up, hovering, flying, and sitting back down.
- **The throne** follows your official design (`reference/throne_design_sheet.png`): a ruined gothic throne of cracked, slightly dark grey stone, its tall back broken into jagged peaks, a pointed arch carved in it holding the emblem (a ring crossed by a blade), broken spires either side, heavy armrests with lancet arches, a stepped dais, and rubble heaped against its foot. Broken pieces of it float all around, rising and sinking, turning slowly and swaying round the throne, as if the stone obeys The Darkness. It catches the golden glow of his eyes and flickers with the lightning inside him.
- **Only you can be The Darkness.** Your key lives in a private file, `veritas/darkness_key.cfg`, which only your copy of the game has. It is not in the repository or in the game zips; you get it separately. Copies of the game without it have no Darkness menu option.
  - **How the check works:** when you ask to be The Darkness, the server sends your game a fresh random question. Only a game holding the key can work out the right answer, a fingerprint of the key and the question, and only that answer makes you The Darkness. The key itself is never sent, never stored where other players or servers can see it, and never saved in the game's settings.
  - **Where it works:** in sessions you host, and on a dedicated server that has `darkness_key.cfg` and `exec darkness_key.cfg` in its `server.cfg`. Anywhere else you join as a normal Pugil.
  - **One caution:** a server built on purpose to steal it could still read it from your game's memory. So only join as The Darkness in sessions you host or trust.
- **Size:** `darkness_scale` in `darkness.cfg` (1 = 2.4 m tall; try 4 for a colossus over the dome).
- **The files:** `veritas/models/darkness/` (the models and animations), `veritas/glsl/darkness_mist.glsl`, `darkness_storm.glsl` and `darkness_eyes.glsl` (the storm in the body, the storm around it, and the eyes), `veritas/scripts/darkness.shader`, `veritas/particles/darkness.cfg` (the drifting mist), `veritas/qcsrc/darkness.qc` (the game code), `veritas/qcsrc/csqc/darkness_cs.qc` (the part that runs on each player's computer and answers the key's question; it builds `veritas/csprogs.dat`). `tools/make_darkness.py` rebuilds the models and the throne's texture. (`tools/make_darkness_sheet.py` is the version built from your design sheet, kept for reference.)
- The sky now reaches 256 m beyond the arena on every side, so there is room to fly around the dome.

## Run it on Windows

1. **Make a folder**, for example `C:\TheVeritas`, and unzip this package into it.
2. **Get the engine.** Download **FTEQW for Windows (64-bit)** from https://fte.triptohell.info/downloads and put `fteqw64.exe` in the same folder.
3. **Get LibreQuake.** Download the latest release from https://github.com/lavenderdotpet/LibreQuake/releases and copy its **`lq1`** folder into the same folder.

   The folder should look like this:
   ```
   C:\TheVeritas\
       fteqw64.exe
       default.fmf      <- tells FTEQW this is "The Veritas" and to use lq1 as the base
       lq1\             <- LibreQuake
       veritas\         <- The Veritas: the map, textures, sky shader, game code
   ```
4. **Start `fteqw64.exe`.** Press the **~** key to open the console, type `map luxarena` and press Enter.

**Multiplayer:**
- **To host:** type `map luxarena`. Friends on your network type `connect <your IP address>` in their console. Open UDP port 27500 for players over the internet.
- **For a dedicated server:** run `fteqw64.exe -dedicated +map luxarena`.

**Controls:** the usual Quake keys (WASD, mouse, Space to jump; the console opens with ~, F1 or Shift+Esc). They are set at every start by `veritas/binds.cfg`; edit that file to change a key.

**The camera:** this build uses FTEQW's built-in third-person camera (`chase_active 1`). FTEQW only allows that camera when the server permits cheats, so `default.cfg` sets `sv_cheats 1` for now. The Veritas's own third-person camera, written in client-side QuakeC, comes in the next milestone and removes the need for it.

## Rebuild the map from the generator

The generator and the tools are in `tools/`:

1. **Generate:** `lux_arena_q --detail low --quake <game>/veritas`
   - Writes the map and the models in the engine's formats.
   - Bakes the night lighting into them.
   - Writes the collision columns under the ground, lanes and trails.
2. **Textures:** `make_textures.py <LibreQuake>/texture-wads <game>/veritas` builds the texture set from LibreQuake.
3. **Compile:** `compile_map.sh bsp` compiles it with q3map2 (from netradiant-custom), in about 3 minutes.
4. **Game code:** `fteqcc -srcfile veritas/qcsrc/progs.src` compiles it, and `fteqcc -srcfile veritas/qcsrc/csqc/csprogs.src` the client-side part.
5. **The Darkness:** `make_darkness.py <game>/veritas` builds its models, animations and the throne's texture (needs Python with numpy, Pillow and scikit-image).

## Licences

- **Textures and models:** LibreQuake, BSD 3-clause; see `veritas/LIBREQUAKE_LICENSE.txt` and `veritas/TEXTURE_CREDITS.txt`. Keep these with the game.
- **Game code:** the QuakeC in `veritas/qcsrc` is GPL-2, because it builds on LibreQuake's `defs.qc`. FTEQW itself is GPL-2. Your own map, art, story and design remain yours.
