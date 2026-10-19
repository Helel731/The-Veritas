// The Veritas - every surface of the Lux Arena (Quake 3 shader script, read by FTEQW and q3map2).
//
// The look is our own take on Gloomwood (no assets of theirs): low-resolution crisp pixels,
// dirt and moss on every stone, living fire, wind in the trees, murky flowing water,
// creeping mist, and a whole-screen grade with a limited, dithered palette.
//
// Programs (GLSL) in ../glsl/:
//   veritas_wall    every solid surface: texture + baked night light + grime / moss
//   veritas_relief  surfaces in 3D: the red-orange sand and the tree bark, never repeating
//   veritas_water   rivers, moats and the lake: drifting cells rimmed with cold light
//   veritas_glass   the pure glass dome
//   veritas_shield  the Key's shield of light and dark matter
//   veritas_stars   the night sky: violet nebulae, coloured stars with crosses of light
//   veritas_gloom   the whole-screen look (chosen in autoexec.cfg)
// Effect textures (our own, made by tools/make_fx_textures.py): fx_noise.png, fx_streaks.png
//
// Safe to tweak by hand: the numbers after GRIME= (0 clean .. 1 filthy), the wave numbers
// (base, amplitude, phase, speed), colours in ( r g b ). Lines starting with "surfaceparm"
// are baked into the map when it is compiled: leave those to the map build.

// ---- the sky: stars, Milky Way, nebulae, planets, galaxies, drifting clouds ----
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

// ==== ground and paths ====
// the red-orange sand: powdery earth with crumbs and clods, lit in 3D (glsl/veritas_relief.glsl)
textures/veritas/sand_orange
{
	qer_editorimage textures/veritas/sand_orange.png
	program veritas_relief#GRIME=0.45
	diffusemap textures/veritas/sand_orange.png
	normalmap textures/veritas/sand_orange_norm.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the paved lanes
textures/veritas/cobble
{
	qer_editorimage textures/veritas/cobble.png
	program veritas_wall#GRIME=0.45#MOSS
	diffusemap textures/veritas/cobble.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the jungle trails
textures/veritas/gravel
{
	qer_editorimage textures/veritas/gravel.png
	program veritas_wall#GRIME=0.35
	diffusemap textures/veritas/gravel.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the Norman motte
textures/veritas/earth
{
	qer_editorimage textures/veritas/earth.png
	program veritas_wall#GRIME=0.40#MOSS
	diffusemap textures/veritas/earth.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// boulders, the underside of the island, rubble
textures/veritas/rock
{
	qer_editorimage textures/veritas/rock.png
	program veritas_wall#GRIME=0.45#MOSS
	diffusemap textures/veritas/rock.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ==== stone of every kind ====
// castle walls and towers
textures/veritas/castle_stone
{
	qer_editorimage textures/veritas/castle_stone.png
	program veritas_wall#GRIME=0.50#MOSS
	diffusemap textures/veritas/castle_stone.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the outer rim wall
textures/veritas/rim_stone
{
	qer_editorimage textures/veritas/rim_stone.png
	program veritas_wall#GRIME=0.55#MOSS
	diffusemap textures/veritas/rim_stone.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// village houses
textures/veritas/house_stone
{
	qer_editorimage textures/veritas/house_stone.png
	program veritas_wall#GRIME=0.50#MOSS
	diffusemap textures/veritas/house_stone.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the plaza, spawn platforms, bridges
textures/veritas/plaza_stone
{
	qer_editorimage textures/veritas/plaza_stone.png
	program veritas_wall#GRIME=0.40#MOSS
	diffusemap textures/veritas/plaza_stone.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the Kremlin-style fort
textures/veritas/red_brick
{
	qer_editorimage textures/veritas/red_brick.png
	program veritas_wall#GRIME=0.45#MOSS
	diffusemap textures/veritas/red_brick.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the Japanese castle's white walls, stained with age
textures/veritas/plaster_white
{
	qer_editorimage textures/veritas/plaster_white.png
	program veritas_wall#GRIME=0.60#MOSS
	diffusemap textures/veritas/plaster_white.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// soot on battered walls
textures/veritas/scorch
{
	qer_editorimage textures/veritas/scorch.png
	program veritas_wall#GRIME=0.20
	diffusemap textures/veritas/scorch.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ==== roofs ====
// slate roofs
textures/veritas/slate
{
	qer_editorimage textures/veritas/slate.png
	program veritas_wall#GRIME=0.35
	diffusemap textures/veritas/slate.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// green tented roofs
textures/veritas/green_shingle
{
	qer_editorimage textures/veritas/green_shingle.png
	program veritas_wall#GRIME=0.40
	diffusemap textures/veritas/green_shingle.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// terracotta roof tiles
textures/veritas/terracotta
{
	qer_editorimage textures/veritas/terracotta.png
	program veritas_wall#GRIME=0.40
	diffusemap textures/veritas/terracotta.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ==== wood, metal, cloth ====
// tree trunks, the timber stair: old, deeply furrowed bark in 3D (glsl/veritas_relief.glsl)
textures/veritas/bark
{
	qer_editorimage textures/veritas/bark.png
	program veritas_relief#GRIME=0.30#MOSS#UPRIGHT
	diffusemap textures/veritas/bark.png
	normalmap textures/veritas/bark_norm.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// lamp posts, torch brackets, culvert grates
textures/veritas/iron
{
	qer_editorimage textures/veritas/iron.png
	program veritas_wall#GRIME=0.30
	diffusemap textures/veritas/iron.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// gilding: finials, the Key, onion domes
textures/veritas/gold
{
	qer_editorimage textures/veritas/gold.png
	program veritas_wall#GRIME=0.20
	diffusemap textures/veritas/gold.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// banners on the Gothic keep
textures/veritas/banner_red
{
	qer_editorimage textures/veritas/banner_red.png
	program veritas_wall#GRIME=0.30
	diffusemap textures/veritas/banner_red.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ---- the Dark Obelisk: polished black marble with silver veins (tools/make_marble.py) ----
textures/veritas/obelisk_black
{
	qer_editorimage textures/veritas/obelisk_black.png
	program veritas_wall#GRIME=0.20#VOID
	diffusemap textures/veritas/obelisk_black.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ==== the forest: crowns rustle and sway in the wind ====
// deformVertexes wave <spread> sin <base> <amplitude> <phase> <speed>: amplitude in units
// (32 = 1 m); the spread makes neighbouring trees move out of step.
// pine and cypress crowns
textures/veritas/leaves_pine
{
	qer_editorimage textures/veritas/leaves_pine.png
	deformVertexes wave 96 sin 0 2.5 0 0.35
	program veritas_wall#GRIME=0.30
	diffusemap textures/veritas/leaves_pine.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// the dark pines of the shadow groves
textures/veritas/leaves_shadow
{
	qer_editorimage textures/veritas/leaves_shadow.png
	deformVertexes wave 96 sin 0 2.0 0 0.35
	program veritas_wall#GRIME=0.20
	diffusemap textures/veritas/leaves_shadow.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// crimson oak crowns
textures/veritas/leaves_red
{
	qer_editorimage textures/veritas/leaves_red.png
	deformVertexes wave 96 sin 0 3.0 0 0.35
	program veritas_wall#GRIME=0.30
	diffusemap textures/veritas/leaves_red.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// flat cedar tiers
textures/veritas/leaves_cedar
{
	qer_editorimage textures/veritas/leaves_cedar.png
	deformVertexes wave 96 sin 0 2.0 0 0.35
	program veritas_wall#GRIME=0.30
	diffusemap textures/veritas/leaves_cedar.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}
// willows: their long strands swing the most
textures/veritas/leaves_willow
{
	qer_editorimage textures/veritas/leaves_willow.png
	deformVertexes wave 96 sin 0 5.0 0 0.35
	program veritas_wall#GRIME=0.25
	diffusemap textures/veritas/leaves_willow.png
	{
		map $diffuse
		rgbGen vertex
		alphaGen vertex
	}
}

// ==== water: dark teal, its surface breaking into drifting cells rimmed with cold light ====
textures/veritas/water
{
	qer_editorimage textures/veritas/water.png
	qer_trans 0.6
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	surfaceparm nomarks
	cull none
	program veritas_water
	{
		map textures/veritas/water.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

// waterfalls off the rim: strands of water rushing down
textures/veritas/waterfall
{
	qer_editorimage textures/veritas/waterfall.png
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/fx_streaks.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.55
		rgbGen const ( 0.35 0.40 0.48 )
		tcMod scroll 0 1.1
	}
	{
		map textures/veritas/fx_streaks.png
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.12 0.14 0.18 )
		tcMod scale 1.7 1
		tcMod scroll 0.05 1.8
	}
}

// ==== the glass dome: pure old glass - edge sheen, dust and rain streaks, reflected
// firelight low down, and specks of starlight caught in it ====
textures/veritas/glass_dome
{
	qer_editorimage textures/veritas/glass_dome.png
	qer_trans 0.15
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	surfaceparm nomarks
	cull none
	program veritas_glass
	{
		map textures/veritas/glass_dome.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

// ==== things that glow: never darkened by the night ====
// torches, braziers, lit windows and doorways: real flame flicker, never in step
textures/veritas/glow_fire
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_fire.png
		rgbGen wave noise 0.78 0.28 0 7
	}
}

// gas lamps: a steadier light with a faint gas sputter
textures/veritas/glow_gas
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	cull none
	{
		map textures/veritas/glow_gas.png
		rgbGen wave noise 0.9 0.1 0 3
	}
}

// the ember lines along lanes and trails: a slow, smouldering breath
textures/veritas/glow_ember
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	{
		map textures/veritas/glow_ember.png
		rgbGen wave sin 0.38 0.12 0 0.18
	}
}

// crystals under the island and on the ridges: a slow, cold pulse
textures/veritas/glow_crystal
{
	surfaceparm nolightmap
	surfaceparm nonsolid
	{
		map textures/veritas/glow_crystal.png
		rgbGen wave sin 0.7 0.3 0.25 0.12
	}
}

// ==== the Key's shield: light and dark matter swirling around each other ====
textures/veritas/shield_light
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	program veritas_shield
	{
		map textures/veritas/shield_light.png
		blendFunc GL_ONE GL_ONE
	}
}

textures/veritas/shield_dark
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	program veritas_shield#DARK
	{
		map textures/veritas/shield_dark.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

// ==== haze ====
// low mist creeping between the trunks
textures/veritas/mist
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/fx_noise.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.20
		rgbGen const ( 0.22 0.25 0.24 )
		tcMod scale 0.5 0.5
		tcMod scroll 0.010 0.004
	}
	{
		map textures/veritas/fx_noise.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.14
		rgbGen const ( 0.18 0.20 0.20 )
		tcMod scale 0.8 0.8
		tcMod scroll -0.006 0.009
	}
}

// cloud banks on the far horizon
textures/veritas/cloud
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/fx_noise.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.7
		rgbGen const ( 0.07 0.08 0.10 )
		tcMod scale 0.3 0.3
		tcMod scroll 0.004 0.001
	}
}

// the shadow groves, where Vampires vanish: dark haze slowly turning
textures/veritas/shadow_mist
{
	surfaceparm trans
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull none
	{
		map textures/veritas/fx_noise.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.55
		rgbGen const ( 0.03 0.015 0.05 )
		tcMod rotate 2
		tcMod scale 0.6 0.6
	}
	{
		map textures/veritas/fx_noise.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.35
		rgbGen const ( 0.05 0.02 0.07 )
		tcMod rotate -1.3
		tcMod scroll 0.008 0.003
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

// ---- invisible collision: the solid columns under the ground (written by the generator) ----
textures/veritas/collision
{
	qer_trans 0.3
	surfaceparm nodraw
	surfaceparm nolightmap
	surfaceparm nomarks
	surfaceparm trans
}
