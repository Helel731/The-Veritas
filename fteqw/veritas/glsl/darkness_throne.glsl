!!permu SKELETAL
!!permu FOG
!!samps diffuse
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the throne of The Darkness: ruined, slightly dark grey stone (models/darkness/*.iqm).
// Lit here, not by the map, so it looks the same wherever it floats in space:
//   - a cold, dim light from above and in front, and a faint violet light from behind (the
//     nebulae), so its broken edges and carvings read against the night;
//   - while The Darkness sits on it: the golden glow of its eyes on the stone nearby, and
//     the flicker of the lightning inside it (the same timing as glsl/darkness_mist.glsl)
//     lighting the faces turned towards it.
//   EMPTY   the throne left standing on its own (no eyes, no lightning).
//   DEBRIS  the broken pieces floating around the throne: each one rises and sinks, turns
//           slowly about itself and sways a little round the throne, on its own rhythm
//           (its centre and rhythm are packed into its texture coordinates by
//           tools/make_darkness.py; the stone texture is then laid on by its own position).

varying vec2 tc;
varying vec3 bind;
varying vec3 mnorm;

float hash11(float n)
{
	return fract(sin(n * 127.1) * 43758.5453);
}

#ifdef VERTEX_SHADER
#include "sys/skeletal.h"
vec3 turn(vec3 v, vec3 ax, float a)
{
	return v * cos(a) + cross(ax, v) * sin(a) + ax * dot(ax, v) * (1.0 - cos(a));
}

void main()
{
	vec3 w, n, s, t;
	gl_Position = skeletaltransform_wnst(w, n, s, t);
	tc = v_texcoord;
	bind = v_position.xyz;
#ifdef DEBRIS
	float tm = e_time;
	vec3 c = vec3(floor(v_texcoord.x) / 8.0 - 64.0, floor(v_texcoord.y) / 8.0 - 64.0,
	              fract(v_texcoord.x) * 128.0 - 64.0);
	c += w - v_position.xyz;                                      // its centre, moving with the throne
	float ph = fract(v_texcoord.y) * 6.2831;
	// the stone texture, laid on by the chunk's own faces (as on the throne)
	vec3 an = abs(v_normal);
	vec3 p0 = v_position.xyz - c + (w - v_position.xyz);
	if (an.z >= an.x && an.z >= an.y)
		tc = vec2(p0.x, -p0.y) / 48.0;
	else if (an.x >= an.y)
		tc = vec2(p0.y, -p0.z) / 48.0;
	else
		tc = vec2(p0.x, -p0.z) / 48.0;
	tc += fract(v_texcoord) * 3.0;
	// turning slowly about itself
	vec3 ax = normalize(vec3(sin(ph * 3.1), cos(ph * 1.7), sin(ph * 2.3) + 0.3));
	float a = tm * (0.12 + 0.25 * fract(ph * 7.0)) + ph;
	w = c + turn(w - c, ax, a);
	n = turn(n, ax, a);
	// rising and sinking
	w.z += sin(tm * 0.45 + ph) * 3.5 + sin(tm * 0.21 + ph * 2.0) * 2.0;
	// swaying a little round the throne
	float sway = sin(tm * 0.12 + ph * 2.0) * 0.12;
	vec2 r = w.xy - vec2(-4.0, 0.0);
	w.xy = vec2(-4.0, 0.0) + vec2(r.x * cos(sway) - r.y * sin(sway), r.x * sin(sway) + r.y * cos(sway));
	n.xy = vec2(n.x * cos(sway) - n.y * sin(sway), n.x * sin(sway) + n.y * cos(sway));
	gl_Position = m_modelviewprojection * vec4(w, 1.0);
	bind = w;
#endif
	mnorm = n;
}
#endif

#ifdef FRAGMENT_SHADER
vec2 lightning(float t)
{
	float rate = 0.55;
	float slot = floor(t * rate);
	float since = fract(t * rate) / rate;
	float seed = hash11(slot + 0.37);
	float strikes = step(0.3, seed);
	float dt = since - hash11(slot + 7.3) * 0.9;
	float f = step(0.0, dt) * exp(-max(dt, 0.0) * 13.0)
	        + 0.7 * step(0.13, dt) * exp(-max(dt - 0.13, 0.0) * 9.0)
	        + 0.4 * step(0.6, seed) * step(0.34, dt) * exp(-max(dt - 0.34, 0.0) * 11.0);
	return vec2(f * strikes, seed);
}

void main()
{
	vec3 stone = texture2D(s_diffuse, tc).rgb;
	vec3 n = normalize(mnorm);
	vec3 key = normalize(vec3(0.55, 0.35, 0.75));
	vec3 back = normalize(vec3(-0.8, -0.2, 0.3));
	vec3 light = vec3(0.24, 0.245, 0.27)                                  // the night
	           + vec3(0.80, 0.81, 0.84) * max(dot(n, key), 0.0)          // cold light above
	           + vec3(0.22, 0.14, 0.32) * max(dot(n, back), 0.0);        // violet from behind
#ifndef EMPTY
	// the eyes' golden glow
	vec3 eyes = vec3(-2.5, 0.0, 28.5);
	vec3 te = eyes - bind;
	float de = length(te);
	light += vec3(0.85, 0.55, 0.12) * max(dot(n, te / de), 0.0) * exp(-de / 12.0) * 1.1;
	// the lightning inside The Darkness
	vec2 L = lightning(e_time);
	vec3 body = vec3(-3.0, 0.0, 4.0);
	vec3 tb = body - bind;
	float db = length(tb);
	light += vec3(0.58, 0.58, 0.85) * L.x * (0.35 + max(dot(n, tb / db), 0.0)) * exp(-db / 30.0) * 1.4;
#endif
	gl_FragColor = fog4(vec4(stone * light * 1.85, 1.0));
}
#endif
