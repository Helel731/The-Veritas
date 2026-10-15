#include "sys/defs.h"

// The Veritas - the shield around the Key of Veritas: light and dark matter.
// Two spheres share this shader. The outer one (light) swirls with gold-white wisps and
// crackles with thin arcs; the inner one (DARK) churns with violet-black smoke. The two
// swirl in opposite directions and pulse in turn: as the light swells, the dark ebbs.
//   program veritas_shield         the light outer shell (drawn additively)
//   program veritas_shield#DARK    the dark inner shell (drawn see-through)

varying vec3 wpos;

#ifdef VERTEX_SHADER
void main()
{
	wpos = v_position.xyz;
	gl_Position = ftetransform();
}
#endif

#ifdef FRAGMENT_SHADER
float hash13(vec3 p)
{
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p)
{
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x),
	               mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
	           mix(mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x),
	               mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
}

float fbm(vec3 p)
{
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++)
	{
		v += a * noise3(p);
		p = p * 2.07 + vec3(3.1, 1.7, 5.3);
		a *= 0.5;
	}
	return v;
}

void main()
{
	// direction from the shield's centre: the Key floats 145 m up (32 units = 1 m)
	vec3 d = normalize(wpos - vec3(0.0, 0.0, 4646.4));
	float t = e_time;
	float pulse = 0.5 + 0.5 * sin(t * 2.6);

#ifdef DARK
	float a = -t * 0.25;
#else
	float a = t * 0.35;
#endif
	vec3 q = vec3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z);
	float swirl = fbm(q * 3.0 + vec3(0.0, 0.0, t * 0.3));

#ifdef DARK
	float smoke = smoothstep(0.40, 0.75, swirl);
	vec3 col = vec3(0.07, 0.01, 0.13) + vec3(0.18, 0.04, 0.30) * smoke * smoke;
	float alpha = (0.25 + 0.6 * smoke) * mix(1.0, 0.45, pulse);
	gl_FragColor = vec4(col, alpha);
#else
	float wisp = smoothstep(0.50, 0.82, 1.0 - swirl);
	float arc = 1.0 - smoothstep(0.0, 0.03, abs(fbm(q * 5.0 - vec3(t * 0.6)) - 0.5));
	float crackle = step(0.35, fract(sin(floor(t * 14.0) * 12.9898) * 43758.5453));
	vec3 col = vec3(1.0, 0.82, 0.50) * wisp * 0.65 + vec3(0.9, 0.88, 1.0) * arc * crackle * 0.8;
	gl_FragColor = vec4(col * mix(0.35, 1.0, pulse), 1.0);
#endif
}
#endif
