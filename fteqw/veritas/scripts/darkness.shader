// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Standard engine shading only (no custom programs): the body is a dark, lit surface, the eyes
// glow by being added on top, and the throne uses its stone texture
// (textures/darkness/throne_stone.png, made by tools/make_darkness.py).

// ---- the body: lit by the scene, then darkened to a deep grey-violet ----
darkness/body
{
	cull none
	{
		map $whiteimage
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.16 0.15 0.20 )
	}
}

// ---- the eyes: added on top, so they glow golden-yellow ----
darkness/eyes
{
	cull none
	sort additive
	{
		map $whiteimage
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 1.0 0.82 0.15 )
	}
}

// ---- the throne: dark stone, lit by the scene ----
darkness/throne
{
	cull none
	{
		map textures/darkness/throne_stone.png
		rgbGen lightingDiffuse
	}
}

// the same throne standing empty while The Darkness is up and about
darkness/throne_empty
{
	cull none
	{
		map textures/darkness/throne_stone.png
		rgbGen lightingDiffuse
	}
}

// the broken pieces of the throne around it (they now hold still)
darkness/debris
{
	cull none
	{
		map textures/darkness/throne_stone.png
		rgbGen lightingDiffuse
	}
}

darkness/debris_empty
{
	cull none
	{
		map textures/darkness/throne_stone.png
		rgbGen lightingDiffuse
	}
}
