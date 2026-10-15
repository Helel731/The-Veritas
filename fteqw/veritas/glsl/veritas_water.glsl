!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the rivers, moats and the north lake.
// Deep, dark teal water whose surface breaks into soft rounded cells, each rimmed with a
// thin line of cold blue light, the way light ripples through moving water. Two layers of
// cells drift and change shape at different speeds and scales; where their rims cross,
// the light gathers into brighter knots. The cells' hollows stay dark and murky.

varying vec3 wpos;

#ifdef VERTEX_SHADER
void main()
{
	wpos = v_position.xyz;
	gl_Position = ftetransform();
}
#endif

#ifdef FRAGMENT_SHADER
vec2 hash22(vec2 p)
{
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.xx + p3.yz) * p3.zy);
}

// Cells whose centres wander in small circles: returns (distance to the nearest centre,
// distance between the nearest and the second nearest: small = on a rim).
vec2 cells(vec2 p, float t)
{
	vec2 i = floor(p);
	vec2 f = fract(p);
	float d1 = 8.0;
	float d2 = 8.0;
	for (int y = -1; y <= 1; y++)
	for (int x = -1; x <= 1; x++)
	{
		vec2 g = vec2(float(x), float(y));
		vec2 h = hash22(i + g);
		vec2 o = 0.5 + 0.38 * sin(t * (0.6 + 0.5 * h) + 6.2831 * h);
		float d = length(g + o - f);
		if (d < d1)
		{
			d2 = d1;
			d1 = d;
		}
		else if (d < d2)
			d2 = d;
	}
	return vec2(d1, d2 - d1);
}

void main()
{
	float t = e_time;
	vec2 p = wpos.xy / 80.0;                         // cells about 2.5 m across
	vec2 a = cells(p + vec2(t * 0.05, t * 0.02), t * 0.8);
	vec2 b = cells(p * 1.7 + vec2(-t * 0.03, t * 0.06) + vec2(3.1, 7.7), t * 1.1);

	float rimA = 1.0 - smoothstep(0.0, 0.07, a.y);
	float rimB = 1.0 - smoothstep(0.0, 0.05, b.y);
	float knots = rimA * rimB;
	float hollow = smoothstep(0.1, 0.6, a.x);       // darker toward each cell's middle

	vec3 col = mix(vec3(0.025, 0.075, 0.10), vec3(0.008, 0.025, 0.04), hollow);
	col += vec3(0.10, 0.42, 0.62) * rimA * 0.35;
	col += vec3(0.08, 0.32, 0.50) * rimB * 0.18;
	col += vec3(0.45, 0.80, 1.00) * knots * 0.7;

	gl_FragColor = fog4blend(vec4(col, 0.88));
}
#endif
