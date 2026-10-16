!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - The Darkness: a humanoid apparition of dark mist with a storm living in it.
// One program, drawn in layers by scripts/darkness.shader:
//   (no SHELL)  the core: dark storm clouds churning inside the body, rolling over each
//               other and pulled in different directions; every couple of seconds light
//               flickers deep inside them, as lightning lights a thundercloud from within;
//               a thin cold rim so the outline reads against the night; the eyes' glow on
//               the face; feet that fray away into nothing
//   SHELL=x     a layer of the storm spilling out of the body, x units out: it boils and is
//               shoved about by gusts, so the outline is never still, and the outer layers
//               are torn into ragged scraps; it lights up with the same flickers
// The storm is anchored to the body (it uses the body's resting shape), so it moves with
// The Darkness. The storm clouds swirling around it are glsl/darkness_storm.glsl, with the
// same lightning timing.

varying vec3 bind;    // the point on the body in its resting pose
varying vec3 mnorm;   // the surface direction (in the model's own space)
varying vec3 mpos;    // the point in the model's own space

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
	n = normalize(n);
	bind = v_position.xyz;
#ifdef SHELL
	// the storm spilling out: it boils outwards, and gusts shove it sideways
	float tm = e_time;
	float boil = vnoise3(bind * 0.15 + vec3(tm * 0.5, -tm * 0.35, -tm * 0.9));
	vec3 g = bind * 0.06;
	vec3 gust = vec3(vnoise3(g + vec3(tm * 0.6, 0.0, 0.0)),
	                 vnoise3(g + vec3(4.3, tm * 0.55, 0.0)),
	                 vnoise3(g + vec3(0.0, 9.1, tm * 0.7))) - 0.5;
	float out_ = float(SHELL);
	w += n * out_ * (0.25 + 1.6 * boil) + gust * out_ * 1.1;
	gl_Position = m_modelviewprojection * vec4(w, 1.0);
#endif
	mnorm = n;
	mpos = w;
}
#endif

#ifdef FRAGMENT_SHADER
float fbm(vec3 p)
{
	return vnoise3(p) * 0.55 + vnoise3(p * 2.03 + 7.1) * 0.3 + vnoise3(p * 4.1 + 3.3) * 0.15;
}

// Lightning, the same everywhere on The Darkness: x = how bright the flicker is now (a quick
// double flicker, sometimes a third), y = a number that is different for every strike.
// About one strike every two seconds, some slots stay quiet: a storm at medium pace.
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
	vec3 nn = normalize(mnorm);
	vec3 vdir = normalize(e_eyepos - mpos);
	float edge = 1.0 - abs(dot(nn, vdir));          // 0 facing you, 1 at the outline

	// the storm clouds: billows rolling over each other, pulled in different directions
	vec3 q = bind * 0.14;
	vec3 warp = vec3(fbm(q + vec3(0.0, t * 0.30, 0.0)),
	                 fbm(q + vec3(5.2, -t * 0.26, 1.3)),
	                 fbm(q + vec3(2.1, 3.3, t * 0.34)));
	float cloud = fbm(q * 1.7 + warp * 2.6 + vec3(t * 0.12, 0.0, -t * 0.4));
	float cloud2 = fbm(q * 3.1 - warp * 1.8 + vec3(0.0, -t * 0.5, t * 0.2));
	float billow = smoothstep(0.35, 0.85, cloud) * (0.6 + 0.6 * cloud2);
	float low = smoothstep(-44.0, -22.0, bind.z);    // 0 at the feet, 1 above the knees

	// the flicker deep inside: a patch of the storm lit from within, brightest where the
	// clouds are thin, and now and then a faint vein of the bolt itself
	vec2 L = lightning(t);
	vec3 hit = vec3(0.0, 0.0, mix(-30.0, 34.0, hash11(L.y * 91.7)));
	hit.xy = (vec2(hash11(L.y * 13.1), hash11(L.y * 29.3)) - 0.5) * 12.0;
	float near = exp(-pow(length(bind - hit) / 16.0, 2.0));
	float glow = L.x * (0.15 + 0.85 * near) * (0.35 + 0.65 * (1.0 - cloud));
	float bn = vnoise3(bind * 0.2 + vec3(L.y * 40.0));
	float vein = pow(1.0 - abs(bn * 2.0 - 1.0), 24.0) * L.x * near;
	vec3 lit = vec3(0.58, 0.58, 0.85);

#ifndef SHELL
	// the feet fray away
	if (cloud * 0.8 + low * 0.9 < 0.55)
		discard;
	vec3 col = vec3(0.010, 0.009, 0.016);
	col += vec3(0.17, 0.145, 0.25) * billow;                               // the churning clouds
	col += vec3(0.34, 0.31, 0.48) * pow(smoothstep(0.5, 0.9, cloud2) * billow, 1.5); // pale crests
	col += vec3(0.16, 0.13, 0.26) * pow(edge, 2.5);                        // a cold rim
	col += lit * glow * 1.4;                                               // the flicker inside
	col += lit * vein * 2.5;
	// the eyes' light caught in the mist of the face
	float eyes = exp(-length(vec3(bind.x - 4.6, abs(bind.y) - 1.75, bind.z - 32.4)) / 1.7);
	col += vec3(0.22, 0.14, 0.01) * eyes;
	gl_FragColor = fog4(vec4(col, 1.0));
#else
	// ragged scraps of storm: the further out, the more torn
	float out_ = float(SHELL);
	float rag = fbm(bind * 0.16 + warp * 1.5 + vec3(0.0, 0.0, -t * 0.7));
	float tear = smoothstep(0.32 + out_ * 0.035, 0.75, rag);
	float a = tear * pow(edge, 1.1 - min(out_ * 0.08, 0.6));
	a *= 0.95 / (1.0 + out_ * 0.12);
	a *= mix(0.5, 1.0, low);
	vec3 col = vec3(0.045, 0.04, 0.07) + vec3(0.18, 0.15, 0.27) * billow * (0.4 + 0.6 * edge);
	col += lit * glow * 1.1;
	gl_FragColor = fog4blend(vec4(col, a));
#endif
}
#endif
