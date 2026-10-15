// The Veritas - materials of the Lux Arena (Quake 3 shader script, read by q3map2 and FTEQW).
// Stone, wood, roofs, ground and leaves need no entry: they use their texture with
// baked lighting automatically. These are the special ones.

// ---- the sky: stars, Milky Way, nebulae, planets and galaxies, drawn by glsl/veritas_stars.glsl ----
textures/veritas/sky_stars
{
	qer_editorimage textures/veritas/sky_editor.png
	surfaceparm sky
	surfaceparm noimpact
	surfaceparm nolightmap
	surfaceparm nomarks
	// faint silver starlight from high above (one soft sun; the rest is ambient light set in the map)
	q3map_sun 0.55 0.62 0.95 60 215 62
	skyParms - 512 -
	program veritas_stars
}

// ---- water ----
textures/veritas/water
{
	qer_editorimage textures/veritas/water.png
	qer_trans 0.6
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	surfaceparm nomarks
	cull none
	{
		map textures/veritas/water.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.72
		rgbGen const ( 0.55 0.62 0.8 )
		tcMod turb 0 0.04 0 0.15
		tcMod scroll 0.015 0.008
	}
}

textures/veritas/waterfall
{
	qer_editorimage textures/veritas/waterfall.png
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/waterfall.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.6
		rgbGen const ( 0.7 0.75 1.0 )
		tcMod scroll 0 0.8
	}
}

// ---- the glass dome: nearly invisible, a faint sheen ----
textures/veritas/glass_dome
{
	qer_editorimage textures/veritas/glass_dome.png
	qer_trans 0.15
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	surfaceparm nomarks
	cull none
	{
		map textures/veritas/glass_dome.png
		blendFunc GL_ONE GL_ONE
		rgbGen identity
	}
}

textures/veritas/dome_frame
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/dome_frame.png
		rgbGen identity
	}
}

// ---- things that glow: drawn at full brightness, never darkened by lighting ----
textures/veritas/glow_fire
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_fire.png
		rgbGen wave sin 0.92 0.08 0 2.3
	}
}

textures/veritas/glow_gas
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_gas.png
		rgbGen identity
	}
}

textures/veritas/glow_ember
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	{
		map textures/veritas/glow_ember.png
		rgbGen wave sin 0.45 0.1 0 0.3
	}
}

textures/veritas/glow_crystal
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	{
		map textures/veritas/glow_crystal.png
		rgbGen identity
	}
}

textures/veritas/glow_dome_rib
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_dome_rib.png
		rgbGen identity
	}
}

textures/veritas/glow_dome_web
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_dome_web.png
		rgbGen identity
	}
}

// ---- the Key's shield: light and dark matter pulsing in turn ----
textures/veritas/shield_light
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/shield_light.png
		blendFunc GL_ONE GL_ONE
		rgbGen wave sin 0.5 0.4 0 0.42
	}
}

textures/veritas/shield_dark
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/shield_dark.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen wave sin 0.5 0.35 0.5 0.42
		rgbGen identity
	}
}

// ---- haze ----
textures/veritas/mist
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/mist.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.18
		rgbGen identity
	}
}

textures/veritas/cloud
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/cloud.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.55
		rgbGen identity
	}
}

textures/veritas/shadow_mist
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/shadow_mist.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.35
		rgbGen identity
	}
}

// ---- invisible collision: the solid columns under the ground (written by the generator) ----
textures/veritas/collision
{
	qer_trans 0.3
	surfaceparm nodraw
	surfaceparm nolightmap
	surfaceparm nomarks
	surfaceparm trans
}
