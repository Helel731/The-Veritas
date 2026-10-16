// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Programs (GLSL) in ../glsl/:
//   darkness_mist   the body of dark mist with a storm living in it: a churning core with
//                   lightning flickering deep inside, and layers of storm spilling out of it
//   darkness_storm  the torn bands of storm cloud swirling around the body
//   darkness_eyes   the glowing yellow eyes
// The throne is a placeholder of dark stone (textures/darkness/throne_stone.png, made by
// tools/make_darkness.py); it will be replaced by the user's own design.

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

// ---- the throne (placeholder): dark stone, lit like any other model ----
darkness/throne
{
	cull none
	diffusemap textures/darkness/throne_stone.png
	program defaultskin
	{
		map $diffuse
	}
}
