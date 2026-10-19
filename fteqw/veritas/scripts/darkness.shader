// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Standard engine shading only (no custom programs): the body wears its painted skin (lit, with
// a faint inner glow added), the eyes glow by being added on top, and the throne uses its stone texture
// (textures/darkness/throne_stone.png, made by tools/make_darkness.py).

// ---- the body: its painted skin, lit by the scene, with a faint inner light added on top ----
// (both textures are painted by tools/make_darkness.py onto the base mesh's own layout)
darkness/body
{
	cull none
	{
		map textures/darkness/darkness_body.png
		rgbGen lightingDiffuse
	}
	{
		map textures/darkness/darkness_body_glow.png
		blendFunc GL_ONE GL_ONE
		rgbGen identity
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
