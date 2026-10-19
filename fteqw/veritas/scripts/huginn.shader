// The Veritas - Huginn, the Dark Crow (models/darkness/huginn.iqm).
// Standard engine shading only (no custom programs).

// ---- the feathers: lit by the scene, then darkened to near-black ----
huginn/body
{
	cull none
	{
		map $whiteimage
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.09 0.09 0.11 )
	}
}

// ---- the eyes: added on top, so they glow crimson ----
huginn/eyes
{
	cull none
	sort additive
	{
		map $whiteimage
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.95 0.08 0.06 )
	}
}
