!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - Huginn's eyes: two small round eyes burning bright crimson, each with a soft
// red halo and a hot white centre, with a slow pulse and a faint flicker. Drawn on two small
// patches on the sides of the head (models/darkness/huginn.iqm), added on top.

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
	vec2 p = (tc - 0.5) * 2.0;                        // -1..1 across the patch
	float r = length(p);

	float t = e_time;
	float pulse = 0.86 + 0.14 * sin(t * 1.6) + 0.05 * sin(t * 9.3 + p.x * 4.0);
	float core = 1.0 - smoothstep(0.0, 0.34, r);     // the round eye
	float hot = 1.0 - smoothstep(0.0, 0.16, r);      // a hot centre
	float glow = exp(-max(r - 0.3, 0.0) * 3.0) * 0.6;
	glow *= 1.0 - smoothstep(0.7, 1.0, r);           // fade before the patch's edge

	vec3 col = vec3(0.95, 0.06, 0.10) * core * 1.6
	         + vec3(1.0, 0.55, 0.45) * hot * 1.2
	         + vec3(0.85, 0.05, 0.08) * glow;
	gl_FragColor = fog4additive(vec4(col * pulse, 1.0));
}
#endif
