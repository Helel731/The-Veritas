// The Veritas - the surfaces of the world (Quake 3 shader script, read by FTEQW and q3map2).
// The world is empty space: the sky all round, and the slab where players arrive
// (veritas/maps/darkspace.map, written by tools/make_space_map.py). Standard engine shading
// only. Lines starting with "surfaceparm" or "q3map_" are baked into the map when it is
// compiled: change them, then recompile the map.

// ---- the sky: a field of stars on every side ----
textures/veritas/sky_stars
{
	qer_editorimage textures/veritas/sky_editor.png
	surfaceparm sky
	surfaceparm noimpact
	surfaceparm nolightmap
	surfaceparm nomarks
	// faint silver starlight from high above
	q3map_sun 0.55 0.62 0.95 60 215 62
	skyParms - 512 -
	{
		map textures/veritas/sky_space.png
		tcMod scale 3 3
	}
}

// ---- the slab of dark stone where players arrive, in front of the throne ----
textures/veritas/platform
{
	qer_editorimage textures/darkness/throne_stone.png
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/darkness/throne_stone.png
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

// ==== the whole-screen looks (picked with look_gloomwood / look_gothic / look_plain) ====
veritas_gloom
{
	program veritas_gloom
	affine
	{
		map $sourcecolour
		nodepthtest
	}
}

veritas_gothic
{
	program veritas_gloom#GOTHIC
	affine
	{
		map $sourcecolour
		nodepthtest
	}
}

veritas_plain
{
	program veritas_gloom#PLAIN
	affine
	{
		map $sourcecolour
		nodepthtest
	}
}

// the modern finish (look_modern / look_modern_pixel): reads the depth too, for ambient
// occlusion and haze
veritas_modern
{
	program veritas_modern
	affine
	{
		map $sourcecolour
		nodepthtest
	}
	{
		map $sourcedepth
	}
}

veritas_modern_pixel
{
	program veritas_modern#PIXEL
	affine
	{
		map $sourcecolour
		nodepthtest
	}
	{
		map $sourcedepth
	}
}
