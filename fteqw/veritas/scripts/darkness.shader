// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Programs (GLSL) in ../glsl/:
//   darkness_mist   the skin that is mist: cold grey-violet gloom drifting within the body
//   darkness_eyes   the glowing yellow eyes
//   darkness_throne the throne, ruined dark stone after the user's design (its texture
//                   textures/darkness/throne_stone.png is made by tools/make_darkness.py)

// ---- the body: one pass, the skin that is mist (no storm aura, no spilling shells) ----
darkness/body
{
	cull none
	{
		program darkness_mist
		map $whiteimage
		depthWrite
	}
}

// ---- the eyes: added on top, so they glow ----
darkness/eyes
{
	cull none
	sort additive
	{
		program darkness_eyes
		map $whiteimage
		blendFunc GL_ONE GL_ONE
	}
}

// ---- the throne: ruined dark stone, after the user's design (darkness_throne lights it) ----
darkness/throne
{
	cull none
	{
		program darkness_throne
		map textures/darkness/throne_stone.png
	}
}

// the same throne standing empty while The Darkness is up and about
darkness/throne_empty
{
	cull none
	{
		program darkness_throne#EMPTY
		map textures/darkness/throne_stone.png
	}
}

// the broken pieces of the throne floating around it (they drift, turn and sway)
darkness/debris
{
	cull none
	{
		program darkness_throne#DEBRIS
		map textures/darkness/throne_stone.png
	}
}

darkness/debris_empty
{
	cull none
	{
		program darkness_throne#DEBRIS#EMPTY
		map textures/darkness/throne_stone.png
	}
}
