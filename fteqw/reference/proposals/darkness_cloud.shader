// The Veritas - PROPOSAL (not used by the game yet): The Darkness as a cloud of darkness.
// The shaders for models/darkness/darkness_cloud.iqm (tools/make_darkness_cloud.py): the dark
// heart (cloud1), five thinner layers of shadow and mist round it (cloud2-6) and the Stone
// Wand floating inside. The eyes use darkness/eyes with 'sort nearest' so they burn through.

// ---- PROPOSAL: The Darkness as a cloud of darkness (models/darkness/darkness_cloud.iqm) ----
darkness/cloud1
{
	{
		map $whiteimage
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.93 0.93 0.93 )
		depthWrite
	}
	{
		map textures/darkness/mist_body.png
		tcGen vector ( 0 0.04 0 ) ( 0 0 -0.04 )
		tcMod turb 0 0.03 0 0.05
		tcMod scroll 0.006 0.03
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.85
	}
}

darkness/wand
{
	{
		map textures/darkness/stone_wand.png
		rgbGen lightingDiffuse
	}
}

darkness/cloud2
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0.02 0.03 0 ) ( 0 0.01 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.045
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.60 0.60 0.60 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.03 0.02 0 ) ( 0 0 -0.035 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.058
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.80
	}
}

darkness/cloud3
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0.02 0.03 0 ) ( 0 0.01 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll -0.010 0.055
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.48 0.48 0.48 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.03 0.02 0 ) ( 0 0 -0.035 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll 0.012 0.072
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.70
	}
}

darkness/cloud4
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0.02 0.03 0 ) ( 0 0.01 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.065
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.36 0.36 0.36 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.03 0.02 0 ) ( 0 0 -0.035 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.085
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.58
	}
}

darkness/cloud5
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0.02 0.03 0 ) ( 0 0.01 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll -0.010 0.075
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.24 0.24 0.24 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.03 0.02 0 ) ( 0 0 -0.035 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll 0.012 0.098
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.45
	}
}

darkness/cloud6
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0.02 0.03 0 ) ( 0 0.01 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.085
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.14 0.14 0.14 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.03 0.02 0 ) ( 0 0 -0.035 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.110
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.32
	}
}

