!!permu FOG
!!samps diffuse normalmap
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - surfaces with real relief: the red-orange sand and the tree bark.
// Each texture has a partner "_norm" image holding the shape of every crumb, plate and
// furrow (normals) and its height (made by tools/make_sand.py and tools/make_bark.py).
// Here the surface is:
//   - lit in 3D: every bump catches the starlight on one side and shades on the other,
//     and the hollows sink into shadow
//   - kept from repeating: a second, larger copy is blended in by slow noise, so the
//     pattern never lines up (turned for the sand; kept upright with UPRIGHT, for bark)
//   - stained: damp, darker patches wander across it (GRIME=0..1)
//   - MOSS: moss creeping up from the ground on the lowest metres
// Then the baked night light (lamps, torches, the shade of the forest) is applied.

#ifndef GRIME
#define GRIME 0.45
#endif

varying vec2 tc;
varying vec4 vc;
varying vec3 wpos;
varying vec3 wnorm;

#ifdef VERTEX_SHADER
void main()
{
	tc = v_texcoord;
	vc = v_colour * e_lmscale;
	wpos = v_position.xyz;
	wnorm = v_normal;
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

// the surface's own 2D position: walls use their upright axes, floors their flat ones
vec2 planar(vec3 p, vec3 n)
{
	vec3 a = abs(n);
	if (a.z >= a.x && a.z >= a.y)
		return p.xy;
	if (a.x >= a.y)
		return p.yz;
	return p.xz;
}

void main()
{
	vec2 q = planar(wpos, wnorm);
#ifdef UPRIGHT
	// the second copy: twice as large, shifted, but still upright (bark plates run up the trunk)
	vec2 tc2 = tc * 0.5 + vec2(0.37, 0.21);
#else
	// the second copy: 2.7 times larger, turned by about 37 degrees
	vec2 tc2 = vec2(0.8 * tc.x - 0.6 * tc.y, 0.6 * tc.x + 0.8 * tc.y) * 0.37 + vec2(0.31, 0.17);
#endif
	float mixer = smoothstep(0.3, 0.7, vnoise(q / 700.0)) * 0.6;

	vec3 col = mix(texture2D(s_diffuse, tc).rgb, texture2D(s_diffuse, tc2).rgb, mixer);
	vec4 n1 = texture2D(s_normalmap, tc);
	vec4 n2 = texture2D(s_normalmap, tc2);
	vec3 n = normalize(mix(n1.xyz, n2.xyz, mixer) * 2.0 - 1.0);
	float height = mix(n1.a, n2.a, mixer);

	// 3D relief: starlight from high up and to one side, hollows in shadow
	vec3 light = normalize(vec3(-0.45, -0.35, 0.82));
	float relief = 0.62 + 0.55 * max(dot(n, light), 0.0);
	relief *= mix(0.72, 1.06, height);
	col *= relief;

	// damp stains wandering across the surface
	float g = vnoise(q / 512.0) * 0.55 + vnoise(q / 160.0) * 0.3 + vnoise(q / 48.0) * 0.15;
	col = mix(col, col * vec3(0.55, 0.48, 0.44), smoothstep(0.38, 0.78, g) * GRIME);

#ifdef MOSS
	// moss settles in the hollows first, low down
	float low = 1.0 - smoothstep(170.0, 420.0, wpos.z);
	float mossy = smoothstep(0.42, 0.72, vnoise(q / 96.0 + vec2(7.0, 3.0))) * (1.2 - height);
	col = mix(col, vec3(0.08, 0.11, 0.045) * relief, clamp(mossy * low * 0.7, 0.0, 1.0));
#endif

	col *= vc.rgb;
	gl_FragColor = fog4(vec4(col, vc.a));
}
#endif
