!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the eyes of The Darkness: two narrow, sharply slanted glowing yellow eyes, with a soft
// golden halo, burning steadily with a slow pulse and the faintest flicker. Drawn on two
// small curved patches lying on the face (models/darkness/*.iqm), added on top.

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
	float ex = p.x / 0.62;                            // the eye spans the patch's middle
	float y = p.y - 0.42 * p.x;                       // sharply slanted, outer corner high: a glare
	float half_h = 0.17 * sqrt(max(1.0 - ex * ex, 0.0)) * (1.0 - 0.45 * ex);
	float d = max(abs(ex) - 1.0, abs(y) / max(half_h, 0.02) - 1.0);
	float r = length(vec2(ex, y / 0.22));             // a soft oval around the almond, for the halo

	float t = e_time;
	float pulse = 0.88 + 0.12 * sin(t * 1.3) + 0.04 * sin(t * 7.7 + p.x * 3.0);
	float core = 1.0 - smoothstep(-0.25, 0.1, d);
	float glow = exp(-max(r - 0.8, 0.0) * 2.2) * 0.55;
	glow *= 1.0 - smoothstep(0.65, 1.0, max(abs(p.x), abs(p.y)));   // fade before the patch's edge

	vec3 col = vec3(1.0, 0.93, 0.6) * core * 1.4 + vec3(1.0, 0.62, 0.06) * glow;
	gl_FragColor = fog4additive(vec4(col * pulse, 1.0));
}
#endif
