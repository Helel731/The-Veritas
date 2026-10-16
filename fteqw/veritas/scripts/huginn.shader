// The Veritas - Huginn, the Dark Crow (models/darkness/huginn.iqm).
// Programs (GLSL) in ../glsl/:
//   huginn       the near-black glossy feathers, lit so they read against the night
//   huginn_eyes  the glowing crimson eyes

// ---- the feathers ----
huginn/body
{
	cull none
	{
		program huginn
		map $whiteimage
	}
}

// ---- the eyes: added on top, so they glow ----
huginn/eyes
{
	cull none
	sort additive
	{
		program huginn_eyes
		map $whiteimage
		blendFunc GL_ONE GL_ONE
	}
}
