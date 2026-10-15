!!cvardf r_gloom_levels=9.0
!!cvardf r_gloom_dither=1.0
!!cvardf r_gloom_contrast=1.3
!!cvardf r_gloom_saturation=0.6
!!cvardf r_gloom_vignette=0.6
!!cvardf r_gloom_grain=0.03
!!samps screen=0
#include "sys/defs.h"

// The Veritas - the whole-screen look, in the spirit of Gloomwood (our own code, no assets
// of theirs). FTEQW renders the world at a low resolution with crisp, square pixels
// (r_renderscale, set in autoexec.cfg); this shader then grades the picture:
//   - colours are drained and the shadows crushed, so light falls in hard pools
//   - shadows go cold (blue-green), lamplight stays warm (amber)
//   - every colour is cut to a few shades and blended with an ordered dither pattern
//   - dark corners and a faint film grain
// With #PLAIN (shader "veritas_plain"): the picture untouched.
// With #GOTHIC (shader "veritas_gothic"): no dithering or colour cut, a warmer, murkier,
// sepia-brown grade - closer to Gothic 1.
// Tune live from the console (then type vid_reload): r_gloom_levels, r_gloom_dither,
// r_gloom_contrast, r_gloom_saturation, r_gloom_vignette, r_gloom_grain.

varying vec2 texcoord;

#ifdef VERTEX_SHADER
void main()
{
	texcoord = v_texcoord.xy;
	texcoord.y = 1.0 - texcoord.y;
	gl_Position = ftetransform();
}
#endif

#ifdef FRAGMENT_SHADER
uniform vec2 e_sourcesize;

float hash12(vec2 p)
{
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// 4x4 ordered (Bayer) dither threshold, 0..1
float bayer2(vec2 a)
{
	a = floor(a);
	return fract(a.x / 2.0 + a.y * a.y * 0.75);
}
float bayer4(vec2 a)
{
	return bayer2(0.5 * a) * 0.25 + bayer2(a);
}

void main()
{
	vec2 px = floor(texcoord * e_sourcesize);   // the game pixel we are in
	vec3 c = texture2D(s_screen, texcoord).rgb;
	float l = dot(c, vec3(0.299, 0.587, 0.114));

#ifdef PLAIN
	gl_FragColor = vec4(c, 1.0);   // the plain picture, untouched
	return;
#endif

#ifdef GOTHIC
	c = mix(vec3(l), c, 0.7);
	c = pow(max(c, vec3(0.0)), vec3(1.1));
	c *= mix(vec3(0.85, 0.78, 0.66), vec3(1.12, 1.0, 0.82), smoothstep(0.0, 0.5, l));
	c *= 1.2;
#else
	c = mix(vec3(l), c, float(r_gloom_saturation));
	c = pow(max(c, vec3(0.0)), vec3(float(r_gloom_contrast)));
	c *= mix(vec3(0.62, 0.80, 0.86), vec3(1.18, 0.98, 0.72), smoothstep(0.04, 0.45, l));
	c *= 1.4;
#endif

	// dark corners
	vec2 v = texcoord - 0.5;
	c *= 1.0 - float(r_gloom_vignette) * dot(v, v) * 2.0;

	// film grain, changing 15 times a second
	c += (hash12(px + floor(e_time * 15.0) * 37.0) - 0.5) * float(r_gloom_grain);

#ifndef GOTHIC
	// cut each colour to a few shades (finer in the dark, where the eye is most sensitive),
	// blending between them with the dither pattern
	float levels = float(r_gloom_levels);
	float d = (bayer4(px) - 0.5) * float(r_gloom_dither);
	c = sqrt(max(c, vec3(0.0)));
	c = floor(c * levels + 0.5 + d) / levels;
	c = c * c;
#endif

	gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
#endif
