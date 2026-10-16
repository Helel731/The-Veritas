!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the wisps of shadow curling off The Darkness (the crown of dark flame on its
// head, the wisps off its shoulders, arms and sides, and the trailing skirt where its legs
// dissolve). Each wisp is a pair of crossed ribbons (models/darkness/*.iqm). This program:
//   - makes them writhe like storm clouds in a gusting wind, medium speed: the further along
//     a wisp, the more it whips about, each one on its own rhythm;
//   - frays their edges and tips into tatters that keep changing;
//   - lights them up with the same lightning flashes as the body (darkness_mist.glsl).

varying vec2 tc;
varying vec3 bind;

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
	// the gusts: a slowly turning push, stronger towards the tip
	float tm = e_time;
	vec3 g = bind * 0.07;
	vec3 gust = vec3(vnoise3(g + vec3(tm * 0.7, 0.0, 0.0)),
	                 vnoise3(g + vec3(3.1, tm * 0.6, 0.0)),
	                 vnoise3(g + vec3(0.0, 7.7, tm * 0.8))) - 0.5;
	float whip = pow(v_texcoord.y, 1.5) * 4.0;
	w += gust * whip + vec3(0.0, 0.0, 0.6) * whip * 0.3;
	gl_Position = m_modelviewprojection * vec4(w, 1.0);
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
	        + 0.7 * step(0.13, dt) * exp(-max(dt - 0.13, 0.0) * 9.0);
	return vec2(f * strikes, seed);
}

void main()
{
	float t = e_time;
	float across = 1.0 - abs(tc.x * 2.0 - 1.0);       // 1 along the middle of the ribbon
	float along = tc.y;                               // 0 at the body, 1 at the tip
	// tattered: the edges and the tip are eaten away by changing noise
	float fr = vnoise3(vec3(tc.x * 3.0, along * 7.0 - t * 1.1, bind.x * 0.3 + bind.y * 0.2 + bind.z * 0.1));
	float a = smoothstep(0.0, 0.55, across) * (1.0 - smoothstep(0.55, 1.0, along));
	a *= smoothstep(0.25, 0.6, fr + across * 0.35 - along * 0.25);
	a *= 0.85;

	vec2 L = lightning(t);
	float hz = mix(-32.0, 36.0, hash11(L.y * 91.7));
	float region = exp(-pow((bind.z - hz) / 15.0, 2.0));
	vec3 col = vec3(0.012, 0.011, 0.016) + vec3(0.06, 0.06, 0.075) * fr * across;
	col += vec3(0.62, 0.62, 0.85) * L.x * (0.25 + 0.75 * region) * 0.3;
	gl_FragColor = fog4blend(vec4(col, a));
}
#endif
