// The Veritas - The Darkness: the watcher in space (models/darkness/*.iqm).
// Standard engine shading only (no custom programs): the body wears its painted skin (lit, with
// a faint inner glow added), the eyes glow by being added on top, and the throne uses its stone texture
// (textures/darkness/throne_stone.png, made by tools/make_darkness.py).

// ---- the body: his skin is the moving darkness itself ----
// 1. the skin: nebula and stars (from LibreQuake's sky_galx and sky5_dismal), lit by the
//    scene, mapped from the angle you see him at so it shifts like depth as he or the camera
//    moves, and drifting slowly on its own
// 2. dark violet smoke drifting the other way over it, rolling as it goes
// 3. his earlier painted skin laid in lightly: its mottling and thin cracks, slowly breathing
// 4. a faint violet light along the cracks
// The layers tile, so all of this loops forever without a seam. (Textures painted by
// tools/make_darkness.py.)
darkness/body
{
	cull none
	{
		map textures/darkness/darkness_within.png
		tcGen environment
		tcMod scroll 0.013 0.007
		rgbGen lightingDiffuse
	}
	{
		map textures/darkness/darkness_smoke.png
		tcGen environment
		tcMod turb 0 0.04 0 0.06
		tcMod scroll -0.021 0.011
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map textures/darkness/darkness_body.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen wave sin 0.4 0.1 0 0.08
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
