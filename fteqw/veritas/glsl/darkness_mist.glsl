!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - The Darkness: a humanoid apparition of dark mist.
// One program, drawn in layers by scripts/darkness.shader:
//   (no SHELL)  the core: a near-black body full of slow violet swirls rising upwards,
//               a thin cold rim so its outline reads against the night sky, a faint
//               yellow glow around the eyes, and feet that fray away into nothing
//   SHELL=x     a layer of mist puffed x units out from the body, wobbling as it drifts;
//               it only shows near the outline, so the edges look soft and smoky
// The mist is anchored to the body (it uses the body's resting shape, not the world), so
// it moves with The Darkness while still flowing upwards through it.

varying vec3 bind;    // the point on the body in its resting pose
varying vec3 mnorm;   // the surface direction (in the model's own space)
varying vec3 mpos;    // the point in the model's own space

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
	// puff the layer outwards, more in some places than others, and let it wobble
	float wob = vnoise3(bind * 0.16 + vec3(0.0, 0.0, -e_time * 0.9));
	w += n * float(SHELL) * (0.45 + 1.1 * wob);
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

void main()
{
	float t = e_time;
	vec3 nn = normalize(mnorm);
	vec3 vdir = normalize(e_eyepos - mpos);
	float edge = 1.0 - abs(dot(nn, vdir));          // 0 facing you, 1 at the outline

	// mist rising through the body, twisted on itself
	vec3 q = bind * 0.11 + vec3(0.0, 0.0, -t * 0.35);
	float m = fbm(q + vec3(fbm(q * 1.7 + vec3(t * 0.1)), 0.0, 0.0) * 1.4);
	float low = smoothstep(-44.0, -22.0, bind.z);    // 0 at the feet, 1 above the knees

#ifndef SHELL
	// the feet fray away
	if (m * 0.8 + low * 0.9 < 0.55)
		discard;
	vec3 col = vec3(0.010, 0.008, 0.016);
	col += vec3(0.040, 0.030, 0.070) * smoothstep(0.45, 0.85, m);   // slow violet swirls
	col += vec3(0.09, 0.07, 0.15) * pow(edge, 3.0);                   // a thin cold rim
	// the eyes' light caught in the mist of the face
	float eyes = exp(-length(vec3(bind.x - 4.6, abs(bind.y) - 1.75, bind.z - 32.4)) / 1.7);
	col += vec3(0.22, 0.14, 0.01) * eyes;
	gl_FragColor = fog4(vec4(col, 1.0));
#else
	float a = smoothstep(0.35, 0.8, m) * pow(edge, 1.3);
	a *= (float(SHELL) > 2.0) ? 0.35 : 0.6;          // the outer layer is thinner
	a *= mix(0.55, 1.0, low);
	vec3 col = vec3(0.020, 0.016, 0.030) + vec3(0.05, 0.04, 0.08) * m * edge;
	gl_FragColor = fog4blend(vec4(col, a));
#endif
}
#endif
