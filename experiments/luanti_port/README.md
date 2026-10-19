# The Veritas in Luanti: a test port

An experiment, separate from the game (the game stays in `fteqw/`). It checks how The
Darkness, his throne, Huginn the Dark Crow and the Stone Wand look and move in
[Luanti](https://www.luanti.org), the open-source sandbox engine, before deciding whether The
Veritas moves there.

`veritas_port/` is a Luanti mod. `fteqw/tools/export_luanti.py` writes its models, textures and
`moves.lua` (where each of The Darkness's moves sits on the single animation timeline Luanti
plays). The mod's `init.lua` builds a small stone floor in an empty world and places:

- the throne, with The Darkness seated on it, the wand at his hip and Huginn perched on its back
- a second Darkness beside it, wand in hand, playing one move (set `veritas_show_move` in
  `minetest.conf` to any move named in `moves.lua`; the default is `aim`)

## Trying it

1. Install Luanti 5.10 or newer (it needs glTF model support).
2. Create a world with the **Development Test** game and the `singlenode` map generator, or any
   world, and copy `veritas_port` into the world's `worldmods` folder.
3. Start the world. The scene appears beside the spawn point after a second.

What is not ported: The Darkness's moving-mist skin (Luanti has no per-model surface effects;
here he wears his painted skin), and his game logic (the throne, flying, the wand's powers).
