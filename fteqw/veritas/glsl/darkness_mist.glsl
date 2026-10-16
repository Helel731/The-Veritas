!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - The Darkness: a humanoid apparition of living shadow, behaving like a
// thunderstorm at medium speed.
// One program, drawn in layers by scripts/darkness.shader:
//   (no SHELL)  the core: near-black shadow that churns and billows like a storm cloud,
//               threaded with long grey strands flowing along the body (as on the design
//               sheet); every couple of seconds lightning flickers inside it - a region of
//               the body lights up from within, the strands catch the light, and a forked
//               bolt flashes across the shadow
//   SHELL=x     a layer of shadow puffed x units out from the body, boiling as it drifts; it
//               only shows near the outline, so the edges look soft and smoky, and it lights
//               up with the same flashes
// The storm is anchored to the body (it uses the body's resting shape, not the world), so
// it moves with The Darkness. The same lightning timing is used in darkness_wisps.glsl.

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
	// puff the layer outwards, more in some places than others, boiling like a cloud's edge
	float boil = vnoise3(bind * 0.15 + vec3(e_time * 0.45, -e_time * 0.3, -e_time * 0.8));
	w += n * float(SHELL) * (0.35 + 1.3 * boil);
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

// Lightning, the same everywhere on The Darkness: x = how bright the flash is now (a quick
// double flicker), y = a number that is different for every strike (where it strikes).
// About one strike every two seconds, a few slots stay quiet: a storm at medium pace.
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
	vec3 nn = normalize(mnorm);
	vec3 vdir = normalize(e_eyepos - mpos);
	float edge = 1.0 - abs(dot(nn, vdir));          // 0 facing you, 1 at the outline

	// the storm cloud: billows that roll over each other in different directions
	vec3 q = bind * 0.09;
	vec3 warp = vec3(fbm(q + vec3(0.0, t * 0.22, 0.0)),
	                 fbm(q + vec3(5.2, -t * 0.18, 1.3)),
	                 fbm(q + vec3(2.1, 3.3, t * 0.26)));
	float cloud = fbm(q * 1.6 + warp * 2.2 + vec3(0.0, 0.0, -t * 0.3));

	// long grey strands flowing along the body, twisting with the billows
	float sn = vnoise3(vec3(bind.x * 0.45, bind.y * 0.45, bind.z * 0.08 - t * 0.45) + warp * 1.6);
	float strand = pow(1.0 - abs(sn * 2.0 - 1.0), 7.0);

	// the lightning: where it strikes, a forked bolt, and the glow it leaves inside
	vec2 L = lightning(t);
	float hz = mix(-32.0, 36.0, hash11(L.y * 91.7));
	float region = exp(-pow((bind.z - hz) / 15.0, 2.0));
	float bn = vnoise3(bind * 0.22 + vec3(L.y * 40.0));
	float bolt = pow(1.0 - abs(bn * 2.0 - 1.0), 22.0);
	bolt *= smoothstep(0.5, 0.7, vnoise3(bind * 0.06 + vec3(L.y * 23.0)));   // one forked bolt, not a web
	float flash = L.x * (0.25 + 0.75 * region);
	vec3 litcol = vec3(0.62, 0.62, 0.85);

	float low = smoothstep(-46.0, -30.0, bind.z);    // 0 at the very bottom of the mist

#ifndef SHELL
	// the bottom of the mist frays away
	if (cloud * 0.8 + low * 0.9 < 0.55)
		discard;
	vec3 col = vec3(0.008, 0.007, 0.012);
	col += vec3(0.035, 0.032, 0.045) * smoothstep(0.4, 0.85, cloud);     // the billows
	col += vec3(0.085, 0.085, 0.10) * strand * (0.5 + cloud);              // grey strands
	col += vec3(0.06, 0.06, 0.09) * pow(edge, 3.0);                        // a thin rim
	col += litcol * flash * (0.10 + 0.35 * strand + 0.25 * cloud);         // lit from inside
	col += litcol * 1.6 * bolt * L.x * region;                             // the bolt itself
	// the eyes' light caught in the shadow of the face
	float eyes = exp(-length(vec3(bind.x - 3.8, abs(bind.y) - 1.3, bind.z - 32.9)) / 1.4);
	col += vec3(0.22, 0.14, 0.01) * eyes;
	gl_FragColor = fog4(vec4(col, 1.0));
#else
	float a = smoothstep(0.35, 0.8, cloud) * pow(edge, 1.3);
	a *= (float(SHELL) > 2.0) ? 0.35 : 0.6;          // the outer layer is thinner
	a *= mix(0.55, 1.0, low);
	vec3 col = vec3(0.016, 0.015, 0.022) + vec3(0.05, 0.05, 0.065) * (cloud * edge + strand * 0.5);
	col += litcol * flash * (0.18 + 0.3 * cloud);
	gl_FragColor = fog4blend(vec4(col, a));
#endif
}
#endif
