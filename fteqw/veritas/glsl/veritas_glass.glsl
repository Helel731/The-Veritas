!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the glass dome over the Lux Arena: pure glass, no frame.
// Seen straight on it is almost invisible; toward its edges, where you look along the
// glass, it turns into a cold, faint sheen (as real glass does). Slow, pale glints of
// starlight drift across it, so you can tell it is there.

varying vec3 wpos;

#ifdef VERTEX_SHADER
void main()
{
	wpos = v_position.xyz;
	gl_Position = ftetransform();
}
#endif

#ifdef FRAGMENT_SHADER
float hash12(vec2 p)
{
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float vnoise(vec2 p)
{
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
	           mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

void main()
{
	// The dome is 264 m wide and 150 m high, its base 6 m up (32 units = 1 m):
	// its surface normal, worked out from the position, as on an ellipsoid.
	vec3 rel = wpos - vec3(0.0, 0.0, 192.0);
	vec3 n = normalize(rel / vec3(8448.0 * 8448.0, 8448.0 * 8448.0, 4800.0 * 4800.0));
	vec3 v = normalize(e_eyepos - wpos);
	float facing = abs(dot(n, v));
	float fres = pow(1.0 - facing, 3.0);

	// drifting glints of starlight
	float t = e_time;
	vec2 q = vec2(atan(rel.y, rel.x) * 400.0, rel.z * 0.2);
	float glint = pow(vnoise(q / 9.0 + vec2(t * 0.15, t * 0.05)), 18.0);

	vec3 col = mix(vec3(0.05, 0.07, 0.10), vec3(0.32, 0.38, 0.50), fres) + vec3(0.6, 0.65, 0.8) * glint;
	float alpha = clamp(0.012 + 0.32 * fres + 0.5 * glint, 0.0, 0.6);
	gl_FragColor = fog4blend(vec4(col, alpha));
}
#endif
