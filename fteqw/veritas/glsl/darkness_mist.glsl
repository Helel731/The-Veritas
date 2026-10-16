!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - The Darkness: his skin IS mist. Not a storm around him and not a hard surface;
// the body itself looks like gloom given a shape - cold grey-violet mist that drifts and rolls
// WITHIN the skin, thicker and thinner in slow billows, with a faint light breathing deep
// inside the densest mist and the eyes' glow caught on the face. The outline is soft and
// frays like the edge of fog; the feet trail away into nothing. One quiet, gloomy pass (no
// stormy aura, no lightning, no swirling bands) - drawn once by scripts/darkness.shader.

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

float fbm(vec3 p)
{
	return vnoise3(p) * 0.55 + vnoise3(p * 2.03 + 7.1) * 0.3 + vnoise3(p * 4.1 + 3.3) * 0.15;
}

#ifdef VERTEX_SHADER
#include "sys/skeletal.h"
void main()
{
	vec3 w, n, s, t;
	gl_Position = skeletaltransform_wnst(w, n, s, t);
	n = normalize(n);
	bind = v_position.xyz;

	// the skin drifts very gently, like mist breathing - small, so the figure stays whole
	float tm = e_time;
	vec3 g = bind * 0.07;
	vec3 drift = vec3(vnoise3(g + vec3(tm * 0.33, 0.0, 0.0)),
	                  vnoise3(g + vec3(3.1, tm * 0.29, 0.0)),
	                  vnoise3(g + vec3(0.0, 5.7, tm * 0.37))) - 0.5;
	w += n * (vnoise3(bind * 0.12 + vec3(0.0, tm * 0.4, 0.0)) - 0.5) * 1.2 + drift * 0.8;
	gl_Position = m_modelviewprojection * vec4(w, 1.0);

	mnorm = n;
	mpos = w;
}
#endif

#ifdef FRAGMENT_SHADER
void main()
{
	float t = e_time;
	vec3 nn = normalize(mnorm);
	vec3 vdir = normalize(e_eyepos - mpos);
	float edge = 1.0 - abs(dot(nn, vdir));          // 0 facing you, 1 at the outline

	// mist rolling within the skin: slow billows pulled through the body, thick and thin
	vec3 q = bind * 0.13;
	vec3 warp = vec3(fbm(q + vec3(0.0, t * 0.16, 0.0)),
	                 fbm(q + vec3(4.4, -t * 0.13, 1.1)),
	                 fbm(q + vec3(1.7, 2.6, t * 0.18)));
	float mist  = fbm(q * 1.5 + warp * 2.2 + vec3(t * 0.06, 0.0, -t * 0.12));
	float mist2 = fbm(q * 2.8 - warp * 1.4 + vec3(0.0, -t * 0.2, t * 0.1));
	float dense = smoothstep(0.30, 0.82, mist) * (0.55 + 0.6 * mist2);   // where the mist gathers
	float low = smoothstep(-44.0, -22.0, bind.z);    // 0 at the feet, 1 above the knees

	// the soft, fraying outline: thin mist near the silhouette and at the feet breaks away
	float body = mist * 0.7 + 0.3 - edge * 0.35 + low * 0.3;
	if (body < 0.28)
		discard;
	float skin = smoothstep(0.28, 0.52, body);       // a soft torn edge, not a hard cut

	// gloomy, cold grey-violet: a dark base, a little light where the mist thickens, and a
	// faint luminosity breathing deep inside the densest mist (gloom, not lightning)
	float breath = 0.5 + 0.5 * sin(t * 0.5 + mist * 6.0);
	vec3 col = vec3(0.012, 0.011, 0.018);                                  // the gloom's depth
	col += vec3(0.14, 0.135, 0.19) * dense;                                // the mist, catching cold light
	col += vec3(0.24, 0.23, 0.33) * pow(smoothstep(0.55, 0.95, mist2) * dense, 1.5); // pale wisps
	col += vec3(0.10, 0.10, 0.17) * pow(edge, 2.2);                        // a cold rim
	col += vec3(0.07, 0.075, 0.12) * dense * breath * (1.0 - edge);        // the glow breathing inside

	// the eyes' golden light caught in the mist of the face
	float eyes = exp(-length(vec3(bind.x - 4.6, abs(bind.y) - 1.75, bind.z - 32.4)) / 1.9);
	col += vec3(0.30, 0.20, 0.02) * eyes;

	gl_FragColor = fog4(vec4(col * skin, 1.0));
}
#endif
