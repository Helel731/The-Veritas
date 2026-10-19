# The Veritas: FTEQW edition

The Veritas in the **FTEQW** engine, built on the free **LibreQuake** base game. The old Lux Arena has been removed; for now the world is empty space.

## What's in it

- **Empty space** (`veritas/maps/darkspace.map`, written by `tools/make_space_map.py`): stars on every side, a throne of dark stone floating at the centre, and a floating slab of dark stone in front of it where players arrive. 32 Quake units = 1 m.
- **The Darkness**: a dark humanoid figure with glowing golden almond eyes who sits on the throne and watches. His body is built on a human base mesh (see Licences). He cannot be fought and cannot be hurt. Broken pieces of the throne float around it.
- **Huginn**, a dark raven with crimson eyes, perched on the throne.
- **The engine's own standard graphics.** Every surface uses plain engine shading; there is no whole-screen filter.
- **The game code** (QuakeC, `veritas/qcsrc/`):
  - Two teams, filled alternately as players join, each arriving at its own points on the slab.
  - 600 health; walking and jumping.
  - Anyone who falls off the slab is put back on it.
  - Our own free-orbit third-person camera (client-side, `veritas/qcsrc/csqc/camera_cs.qc`).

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
       veritas\         <- The Veritas: the map, models, shaders, game code
   ```
4. **Start `fteqw64.exe`.** Press the **~** key to open the console, type `map darkspace` and press Enter.

**Multiplayer:**
- **To host:** type `map darkspace`. Friends on your network type `connect <your IP address>` in their console. Open UDP port 27500 for players over the internet.
- **For a dedicated server:** run `fteqw64.exe -dedicated +map darkspace`.

**Controls:** the usual Quake keys (WASD, mouse, Space to jump; the console opens with ~, F1 or Shift+Esc). They are set at every start by `veritas/binds.cfg`; edit that file to change a key.

## Rebuild

The tools are in `tools/`:

1. **The map:** `make_space_map.py` writes `veritas/maps/darkspace.map`; `compile_map.sh` compiles and lights it with q3map2 (from netradiant-custom) in seconds.
2. **Game code:** `fteqcc -srcfile veritas/qcsrc/progs.src`, and `fteqcc -srcfile veritas/qcsrc/csqc/csprogs.src` for the client-side part.
3. **The Darkness and the throne:** `make_darkness.py <game>/veritas` builds the models, animations and the throne's texture (the body comes from `reference/base_mesh/`, fitted by `darkness_body.py`); `make_huginn.py` builds Huginn (Python with numpy, Pillow and scikit-image).

## Licences

- **LibreQuake** (the base game in `lq1`): BSD 3-clause; see `veritas/LIBREQUAKE_LICENSE.txt`. Keep it with the game.
- **The Darkness's body** is based on "Human Base Mesh Male" by WillHenniker94, CC-BY-4.0: commercial use is allowed, but the credit in `veritas/CREDITS.txt` must ship with the game (and belongs in any in-game credits).
- **Game code:** the QuakeC in `veritas/qcsrc` is the author's own (© 2026 The Veritas, all rights reserved); it builds on the engine's own generated definitions, not on LibreQuake's GPL `defs.qc`. The FTEQW engine itself is GPL-2 (its source is public). The models, textures, story and design of The Veritas are the author's own.
