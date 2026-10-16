// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Programs (GLSL) in ../glsl/:
//   darkness_mist   the body of dark mist with a storm living in it: a churning core with
//                   lightning flickering deep inside, and layers of storm spilling out of it
//   darkness_storm  the torn bands of storm cloud swirling around the body
//   darkness_eyes   the glowing yellow eyes
//   darkness_throne the throne, ruined dark stone after the user's design (its texture
//                   textures/darkness/throne_stone.png is made by tools/make_darkness.py)

// ---- the body: a churning core, then three layers of storm spilling out of it ----
darkness/body
{
	cull none
	{
		program darkness_mist
		map $whiteimage
		depthWrite
	}
	{
		program darkness_mist#SHELL=1.6
		map $whiteimage
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
	{
		program darkness_mist#SHELL=3.8
		map $whiteimage
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
	{
		program darkness_mist#SHELL=7.0
		map $whiteimage
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

// ---- the storm swirling around the body ----
darkness/storm
{
	cull none
	{
		program darkness_storm
		map $whiteimage
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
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
