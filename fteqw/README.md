# The Veritas: FTEQW edition, Checkpoint 1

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

**Controls:** the usual Quake keys (WASD, mouse, Space to jump).

**The camera:** this build uses FTEQW's built-in third-person camera (`chase_active 1`). FTEQW only allows that camera when the server permits cheats, so `default.cfg` sets `sv_cheats 1` for now. The Veritas's own third-person camera, written in client-side QuakeC, comes in the next milestone and removes the need for it.

## Rebuild the map from the generator

The generator and the tools are in `tools/`:

1. **Generate:** `lux_arena_q --detail low --quake <game>/veritas`
   - Writes the map and the models in the engine's formats.
   - Bakes the night lighting into them.
   - Writes the collision columns under the ground, lanes and trails.
2. **Textures:** `make_textures.py <LibreQuake>/texture-wads <game>/veritas` builds the texture set from LibreQuake.
3. **Compile:** `compile_map.sh bsp` compiles it with q3map2 (from netradiant-custom), in about 3 minutes.
4. **Game code:** `fteqcc -srcfile veritas/qcsrc/progs.src` compiles it.

## Licences

- **Textures and models:** LibreQuake, BSD 3-clause; see `veritas/LIBREQUAKE_LICENSE.txt` and `veritas/TEXTURE_CREDITS.txt`. Keep these with the game.
- **Game code:** the QuakeC in `veritas/qcsrc` is GPL-2, because it builds on LibreQuake's `defs.qc`. FTEQW itself is GPL-2. Your own map, art, story and design remain yours.
