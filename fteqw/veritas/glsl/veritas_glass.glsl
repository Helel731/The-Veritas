!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the glass dome over the Lux Arena: pure glass, no frame, but old.
//   - edge sheen: almost invisible straight on; where you look along the curve of the
//     glass (toward the horizon) it turns into a clear cold blue-grey sheen, so you
//     sense the huge bowl around you
//   - reflections of the arena's light: a faint, flickering warm shimmer low on the
//     inside of the glass, where the torches and lamps of the rim and castles reflect
//   - dust and age: smudges, grime patches, and streaks where old rain once ran down
//   - starlight refraction: specks of starlight caught in the glass, bending and
//     twinkling, most of all toward the edges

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
		p = p * 2.03 + vec3(1.7, 9.2, 4.1);
		a *= 0.5;
	}
	return v;
}

void main()
{
	// The dome is 264 m wide and 150 m high, its base 6 m up (32 units = 1 m).
	vec3 rel = wpos - vec3(0.0, 0.0, 192.0);
	vec3 sph = rel / vec3(8448.0, 8448.0, 4800.0);        // a point on the unit sphere
	vec3 n = normalize(rel / vec3(8448.0 * 8448.0, 8448.0 * 8448.0, 4800.0 * 4800.0));
	vec3 v = normalize(e_eyepos - wpos);
	float facing = abs(dot(n, v));
	float fres = pow(1.0 - facing, 2.5);
	float t = e_time;
	float low = 1.0 - smoothstep(0.0, 0.35, sph.z);       // the lowest part of the dome

	// 1. edge sheen
	vec3 col = mix(vec3(0.04, 0.06, 0.09), vec3(0.36, 0.44, 0.58), fres);
	float alpha = 0.015 + 0.42 * fres;

	// 3. dust and age: smudges and grime patches, and rain streaks running down
	float smudge = smoothstep(0.45, 0.8, fbm(sph * 9.0));
	float grime = smoothstep(0.5, 0.75, fbm(sph * 3.0 + vec3(4.0)));
	float streak = smoothstep(0.62, 0.9, noise3(vec3(sph.x * 160.0, sph.y * 160.0, sph.z * 6.0)));
	streak *= smoothstep(0.35, 0.7, noise3(vec3(sph.xy * 12.0, 3.0)));   // only in some places
	float dust = clamp(smudge * 0.6 + grime * 0.5 + streak * 0.45, 0.0, 1.0);
	col = mix(col, vec3(0.20, 0.19, 0.17), dust * 0.6);
	alpha += dust * (0.035 + 0.10 * fres);

	// 2. the arena's fire and lamplight reflected low on the inside of the glass
	float flicker = 0.75 + 0.25 * noise3(vec3(sph.xy * 6.0, t * 1.7));
	float glow = low * smoothstep(0.35, 0.75, fbm(sph * 5.0 + vec3(0.0, 0.0, t * 0.05))) * flicker;
	col += vec3(0.55, 0.30, 0.10) * glow * 0.35;
	alpha += glow * 0.06;

	// 4. starlight bent in the glass: sparse specks that twinkle, more at the edges
	vec3 cell = floor(sph * 220.0);
	float h = hash13(cell);
	float speck = step(0.985, h) * (0.5 + 0.5 * sin(t * (2.0 + 4.0 * fract(h * 37.0)) + h * 80.0));
	speck *= 0.25 + 0.75 * fres;
	col += vec3(0.75, 0.80, 1.0) * speck * 0.6;
	alpha += speck * 0.35;

	gl_FragColor = fog4blend(vec4(col, clamp(alpha, 0.0, 0.65)));
}
#endif
