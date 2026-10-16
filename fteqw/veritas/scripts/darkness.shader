// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Programs (GLSL) in ../glsl/:
//   darkness_mist   the body of living shadow, churning like a thunderstorm: a core and
//                   two soft layers around it, lit from inside by flickers of lightning
//   darkness_wisps  the wisps of shadow curling off it, writhing in the storm
//   darkness_eyes   the glowing yellow eyes
// The throne is a placeholder of dark stone (textures/darkness/throne_stone.png, made by
// tools/make_darkness.py); it will be replaced by the user's own design.

// ---- the body: a dark core, then two layers of mist puffed out around it ----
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
}

// ---- the wisps: tattered ribbons of shadow, whipping about ----
darkness/wisps
{
	cull none
	{
		program darkness_wisps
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
