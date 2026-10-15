!!permu FOG
!!samps diffuse normalmap
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the red-orange sand of the Lux Arena.
// The texture (made by tools/make_sand.py) is powdery earth full of crumbs and clods; its
// partner sand_orange_norm.png holds the shape of every crumb (normals) and its height.
// Here the sand is:
//   - lit in 3D: each crumb catches the starlight on one side and shades on the other,
//     and the hollows between them sink into shadow
//   - kept from repeating: a second, larger and turned copy of the sand is blended in by
//     slow noise across the arena, so the pattern never lines up
//   - stained: damp, darker patches wander across it (GRIME), as on every other surface
// Then the baked night light (lamps, torches, the shade of the forest) is applied.

#ifndef GRIME
#define GRIME 0.45
#endif

varying vec2 tc;
varying vec4 vc;
varying vec3 wpos;

#ifdef VERTEX_SHADER
void main()
{
	tc = v_texcoord;
	vc = v_colour * e_lmscale;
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
	// the second copy: 2.7 times larger, turned by about 37 degrees
	vec2 tc2 = vec2(0.8 * tc.x - 0.6 * tc.y, 0.6 * tc.x + 0.8 * tc.y) * 0.37 + vec2(0.31, 0.17);
	float mixer = smoothstep(0.3, 0.7, vnoise(wpos.xy / 700.0)) * 0.6;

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

	// damp stains wandering across the ground
	float g = vnoise(wpos.xy / 512.0) * 0.55 + vnoise(wpos.xy / 160.0) * 0.3 + vnoise(wpos.xy / 48.0) * 0.15;
	col = mix(col, col * vec3(0.55, 0.48, 0.44), smoothstep(0.38, 0.78, g) * GRIME);

	col *= vc.rgb;
	gl_FragColor = fog4(vec4(col, vc.a));
}
#endif
