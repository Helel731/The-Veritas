// The Veritas - PROPOSAL (not used by the game yet): The Darkness as a living shadow made of
// thick mist. To try it, this replaces the darkness/body block in veritas/scripts/darkness.shader
// and adds darkness/shadow1-5 (the veils make_darkness.py builds round his body).
// Its mist particles were also made thicker for the preview: in particles/darkness.cfg,
// r_part mist: count 50, alpha 0.6, rgbf 0.1 0.09 0.13.

darkness/body
{
	{
		map $whiteimage
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.9 0.9 0.9 )
		depthWrite
	}
	{
		map textures/darkness/mist_body.png
		tcGen vector ( 0 0.06 0 ) ( 0 0 -0.06 )
		tcMod turb 0 0.03 0 0.05
		tcMod scroll 0.006 0.028
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.95
	}
	{
		map textures/darkness/mist_body.png
		tcGen vector ( 0.07 0 0 ) ( 0 0 -0.07 )
		tcMod turb 0 0.04 0 0.04
		tcMod scroll -0.009 0.041
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.7
	}
}

darkness/shadow1
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0 0.03 0.01 ) ( 0.01 0 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.030
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.55 0.55 0.55 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.025 0.025 0 ) ( 0 0 -0.03 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.039
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.95
	}
}

darkness/shadow2
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0 0.03 0.01 ) ( 0.01 0 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll -0.010 0.042
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.45 0.45 0.45 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.025 0.025 0 ) ( 0 0 -0.03 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll 0.012 0.055
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.85
	}
}

darkness/shadow3
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0 0.03 0.01 ) ( 0.01 0 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.054
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.35 0.35 0.35 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.025 0.025 0 ) ( 0 0 -0.03 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.070
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.7
	}
}

darkness/shadow4
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0 0.03 0.01 ) ( 0.01 0 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll -0.010 0.066
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.25 0.25 0.25 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.025 0.025 0 ) ( 0 0 -0.03 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll 0.012 0.086
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.5
	}
}

darkness/shadow5
{
	cull back
	{
		map textures/darkness/shadow_wisps.png
		tcGen vector ( 0 0.03 0.01 ) ( 0.01 0 -0.03 )
		tcMod turb 0 0.04 0 0.05
		tcMod scroll 0.010 0.078
		blendFunc GL_ZERO GL_ONE_MINUS_SRC_COLOR
		rgbGen const ( 0.15 0.15 0.15 )
	}
	{
		map textures/darkness/mist_wisps.png
		tcGen vector ( 0.025 0.025 0 ) ( 0 0 -0.03 )
		tcMod turb 0 0.05 0 0.04
		tcMod scroll -0.012 0.101
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
		alphaGen const 0.32
	}
}


