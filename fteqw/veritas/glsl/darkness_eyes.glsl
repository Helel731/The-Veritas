!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the eyes of The Darkness: two slanted almonds burning a strong golden yellow,
// high-contrast (a hot near-white heart, a crisp bright body, then dark), wrapped in a coded
// glow - a bright inner halo and a wider soft bloom that bleeds light into the mist around
// them. A slow pulse and a faint flicker keep them alive. Drawn on two small curved patches
// lying on the face (models/darkness/*.iqm), added on top.

varying vec2 tc;

#ifdef VERTEX_SHADER
#include "sys/skeletal.h"
void main()
{
	tc = v_texcoord;
	gl_Position = skeletaltransform();
}
#endif

#ifdef FRAGMENT_SHADER
void main()
{
	// position on the patch: x across the eye (outwards = +1), y up
	vec2 p = (tc - 0.5) * 2.0;
	p.y = -p.y;
	float ex = p.x / 0.6;                             // the almond spans the patch's middle
	float y = p.y - 0.16 * p.x;                       // the outer corner sits higher: a stern look
	float half_h = 0.36 * sqrt(max(1.0 - ex * ex, 0.0)) * (1.0 - 0.25 * ex);
	float d = max(abs(ex) - 1.0, abs(y) / max(half_h, 0.02) - 1.0);
	float r = length(vec2(ex, y / 0.36));             // a soft oval around the almond, for the halo

	float t = e_time;
	float pulse = 0.9 + 0.1 * sin(t * 1.3) + 0.045 * sin(t * 7.7 + p.x * 3.0);

	// higher contrast: a tight bright body and a hot near-white heart, falling off hard to dark
	float core = 1.0 - smoothstep(-0.14, 0.05, d);    // tighter edge than before (crisper)
	core = pow(core, 0.78);
	float heart = 1.0 - smoothstep(-0.55, -0.12, d);  // the hot centre

	// the coded glow: a bright inner halo, plus a wider soft bloom that spills into the mist
	float halo = exp(-max(r - 0.65, 0.0) * 2.1) * 0.85;
	float bloom = exp(-max(r - 0.35, 0.0) * 1.05) * 0.5;
	float fade = 1.0 - smoothstep(0.62, 1.0, max(abs(p.x), abs(p.y)));  // fade before the patch edge
	halo *= fade; bloom *= fade;

	vec3 yellow = vec3(1.0, 0.84, 0.16);              // stronger, more golden-yellow
	vec3 hot    = vec3(1.0, 0.97, 0.66);
	vec3 col = yellow * core * 2.1                    // ~50% more contrast/brightness in the body
	         + hot    * heart * 1.0
	         + yellow * (halo + bloom);
	gl_FragColor = fog4additive(vec4(col * pulse, 1.0));
}
#endif
