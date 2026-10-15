!!permu FOG
!!samps diffuse
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - every solid surface of the Lux Arena: stone, sand, roofs, wood, leaves.
// The texture is lit by the night light baked into the map (as FTEQW's own wall shader
// does), then aged the Gloomwood way:
//   GRIME=x  dark, dirty patches that wander across the surface (0 = clean, 1 = filthy),
//            so no wall looks like the same texture repeated
//   MOSS     green-black moss creeping up from the ground on the lowest 8-13 m
//   VOID     the Dark Obelisk, black marble: a slow shadow climbing the stone, veins
//            holding a faint cold light, a polished sheen, and violet glints
// Set them in veritas.shader, for example:  program veritas_wall#GRIME=0.45#MOSS

#ifndef GRIME
#define GRIME 0.35
#endif

varying vec2 tc;
varying vec4 vc;
varying vec3 wpos;
varying vec3 wnorm;

#ifdef VERTEX_SHADER
void main()
{
	tc = v_texcoord;
	vc = v_colour * e_lmscale;   // the baked night light, as in FTEQW's defaultwall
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

// The surface's own 2D position: walls use their two upright axes, floors their flat ones.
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
	vec4 tex = texture2D(s_diffuse, tc);
	vec3 col = tex.rgb;
	vec2 q = planar(wpos, wnorm);

	// grime: big stains (16 m), smaller blotches (5 m), and fine dirt (1.5 m)
	float g = vnoise(q / 512.0) * 0.55 + vnoise(q / 160.0) * 0.3 + vnoise(q / 48.0) * 0.15;
	float dirt = smoothstep(0.38, 0.78, g) * GRIME;
	col = mix(col, col * vec3(0.50, 0.47, 0.42), dirt);

#ifdef MOSS
	float low = 1.0 - smoothstep(170.0, 420.0, wpos.z);
	float mossy = smoothstep(0.42, 0.72, vnoise(q / 96.0 + vec2(7.0, 3.0)));
	float shade = 0.5 + dot(tex.rgb, vec3(0.6, 0.3, 0.1));
	col = mix(col, vec3(0.09, 0.12, 0.05) * shade, mossy * low * 0.65);
#endif

	col *= vc.rgb;

#ifdef VOID
	// the Dark Obelisk, polished black marble:
	//  - a slow shadow climbs the stone (it swallows light)
	//  - the silver veins hold a faint cold light of their own, pulsing slowly upward,
	//    so the obelisk stands out against the night
	//  - a cold polished sheen where you look along its faces, and violet glints
	float t = e_time;
	vec2 o = vec2(wpos.x + wpos.y, wpos.z);
	float s = vnoise(o / 90.0 + vec2(0.0, -t * 0.12));
	col *= 0.7 + 0.3 * smoothstep(0.25, 0.85, s);
	float vein = smoothstep(0.22, 0.6, dot(tex.rgb, vec3(0.3, 0.35, 0.35)));
	float pulse = 0.65 + 0.35 * sin(t * 0.7 - wpos.z / 260.0);
	col += vec3(0.50, 0.58, 0.80) * vein * 0.07 * pulse;
	vec3 nn = dot(wnorm, wnorm) > 1e-6 ? normalize(wnorm) : vec3(0.0, 0.0, 1.0);
	float fres = pow(1.0 - abs(dot(nn, normalize(e_eyepos - wpos))), 3.0);
	col += vec3(0.08, 0.10, 0.16) * fres;
	float glint = pow(vnoise(o / 12.0 + vec2(t * 0.05, -t * 0.35)), 14.0);
	col += vec3(0.22, 0.10, 0.40) * glint;
#endif

	gl_FragColor = fog4(vec4(col, tex.a * vc.a));
}
#endif
