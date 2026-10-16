!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the storm swirling around The Darkness: torn bands of dark cloud circling
// its body (models/darkness/*.iqm, mesh "storm"). The clouds stream round each band, each
// band at its own speed (most one way, some against), boil and swell in and out, fray at the
// edges and break off at the ends, and light up when lightning flickers inside The Darkness
// (the same timing as glsl/darkness_mist.glsl).
// Texture coordinates: s = band number + how far along it, t = across the band.

varying vec2 tc;
varying vec3 bind;
varying vec3 mnorm;
varying vec3 mpos;

float hash11(float n)
{
	return fract(sin(n * 127.1) * 43758.5453);
}

float hash13(vec3 p)
{
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise3(vec3 p)
{
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x);
	float b = mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x);
	float c = mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x);
	float d = mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x);
	return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

#ifdef VERTEX_SHADER
#include "sys/skeletal.h"
void main()
{
	vec3 w, n, s, t;
	gl_Position = skeletaltransform_wnst(w, n, s, t);
	tc = v_texcoord;
	bind = v_position.xyz;
	// the bands swell in and out and heave up and down as the storm boils
	float tm = e_time;
	float swell = vnoise3(bind * 0.08 + vec3(tm * 0.4, -tm * 0.3, tm * 0.25)) - 0.5;
	float heave = vnoise3(bind * 0.05 + vec3(-tm * 0.3, tm * 0.35, 3.0)) - 0.5;
	w += normalize(n) * swell * 9.0 + vec3(0.0, 0.0, heave * 6.0);
	gl_Position = m_modelviewprojection * vec4(w, 1.0);
	mnorm = n;
	mpos = w;
}
#endif

#ifdef FRAGMENT_SHADER
float fbm(vec3 p)
{
	return vnoise3(p) * 0.55 + vnoise3(p * 2.03 + 7.1) * 0.3 + vnoise3(p * 4.1 + 3.3) * 0.15;
}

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
	float t = e_time;
	float band = floor(tc.x);
	float along = fract(tc.x);
	float across = tc.y;

	// stream round the band: each band its own speed, a few turning the other way
	float spd = (0.25 + 0.3 * hash11(band + 1.7)) * (hash11(band + 4.2) < 0.25 ? -1.0 : 1.0);
	float ang = atan(bind.y, bind.x) - t * spd;
	vec3 p = vec3(cos(ang) * 3.0, sin(ang) * 3.0, across * 1.6 + band * 5.3);
	vec3 warp = vec3(fbm(p * 0.7 + vec3(0.0, 0.0, t * 0.2)), fbm(p * 0.7 + vec3(3.1, 1.7, -t * 0.2)), 0.0);
	float cloud = fbm(p * 1.3 + warp * 1.8 + vec3(0.0, 0.0, -t * 0.25));

	// ragged edges, broken-off ends, thick in the middle
	float edges = smoothstep(0.0, 0.45, across) * smoothstep(1.0, 0.55, across);
	float ends = smoothstep(0.0, 0.18, along) * smoothstep(1.0, 0.82, along);
	float a = smoothstep(0.34, 0.66, cloud + edges * 0.25 - 0.1) * edges * ends;
	// seen edge-on a band is thick, face-on it is thin
	vec3 nn = normalize(mnorm);
	float graze = 1.0 - abs(dot(nn, normalize(e_eyepos - mpos)));
	a *= 0.6 + 0.35 * graze;

	// lit by the lightning inside The Darkness
	vec2 L = lightning(t);
	float hz = mix(-30.0, 34.0, hash11(L.y * 91.7));
	float near = exp(-pow((bind.z - hz) / 20.0, 2.0));
	// dark storm cloud with pale, moonlit crests, so the swirl shows against the night
	vec3 col = vec3(0.06, 0.055, 0.09) + vec3(0.36, 0.32, 0.5) * pow(smoothstep(0.45, 0.9, cloud), 1.3);
	col += vec3(0.58, 0.58, 0.85) * L.x * (0.2 + 1.0 * near) * (0.4 + 0.6 * (1.0 - cloud));
	gl_FragColor = fog4blend(vec4(col, a));
}
#endif
