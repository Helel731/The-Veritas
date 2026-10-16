!!permu SKELETAL
!!permu FOG
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - Huginn, the Dark Crow: his feathers. Near-black, glossy, with a faint cold
// sheen rolling over them and a cool rim so he reads against the night sky. He lights himself,
// so he stays visible out in space (models/darkness/huginn.iqm).

varying vec3 mnorm;
varying vec3 mpos;
varying vec3 bind;

#ifdef VERTEX_SHADER
#include "sys/skeletal.h"
void main()
{
	vec3 w, n, s, t;
	gl_Position = skeletaltransform_wnst(w, n, s, t);
	mnorm = normalize(n);
	mpos = w;
	bind = v_position.xyz;
}
#endif

#ifdef FRAGMENT_SHADER
float hash13(vec3 p)
{
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void main()
{
	vec3 nn = normalize(mnorm);
	vec3 vdir = normalize(e_eyepos - mpos);
	float ndv = max(dot(nn, vdir), 0.0);
	float edge = 1.0 - ndv;                               // 1 at the outline

	// a soft key light from above-front, so the form reads
	vec3 ldir = normalize(vec3(0.5, 0.2, 1.0));
	float lit = 0.35 + 0.65 * max(dot(nn, ldir), 0.0);

	// the feather grain: fine speckle that breaks up the black
	float grain = hash13(floor(bind * 3.0));

	vec3 feather = vec3(0.020, 0.020, 0.028);             // near-black base
	vec3 col = feather * (0.5 + 0.9 * lit) + vec3(0.012) * grain;
	// a cold sheen along the feathers (gloss), and a cool rim at the silhouette
	float sheen = pow(max(dot(nn, normalize(ldir + vdir)), 0.0), 18.0);
	col += vec3(0.16, 0.18, 0.28) * sheen;
	col += vec3(0.10, 0.11, 0.20) * pow(edge, 3.0);
	gl_FragColor = fog4(vec4(col, 1.0));
}
#endif
