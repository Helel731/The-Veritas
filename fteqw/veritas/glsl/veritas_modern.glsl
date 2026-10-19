!!cvardf r_modern_exposure=1.0
!!cvardf r_modern_ao=0.85
!!cvardf r_modern_bloom=0.55
!!cvardf r_modern_haze=0.55
!!cvardf r_modern_sharpen=0.45
!!cvardf r_modern_saturation=1.08
!!cvardf r_modern_vignette=0.35
!!samps screen=0 depth=1
#include "sys/defs.h"

// The Veritas - the modern look (our own code). A whole-screen pass that gives the old
// engine a present-day finish while keeping the hand-made textures:
//   - ambient occlusion: corners, creases and the places where things meet are darkened,
//     worked out from the depth of each pixel
//   - bloom: bright lights and glowing eyes bleed softly into their surroundings
//   - atmospheric haze: far things fade into a cool violet-blue air
//   - a gentle sharpen, so texture detail stays crisp
//   - filmic tone mapping (bright areas roll off smoothly instead of clipping) and a light
//     colour grade: cool shadows, warm light
// With #PIXEL (shader "veritas_modern_pixel"): the same finish on a low-resolution picture
// with crisp square pixels and a fine dither, for the retro pixel style.
// Tune live from the console (then type vid_reload): r_modern_exposure, r_modern_ao,
// r_modern_bloom, r_modern_haze, r_modern_sharpen, r_modern_saturation, r_modern_vignette.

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

// distance from the camera, in Quake units, from the depth buffer (near clip about 4 units)
float lindepth(vec2 uv)
{
	float d = texture2D(s_depth, uv).r;
	return 4.0 / max(1.0 - d, 0.00002);
}

vec3 aces(vec3 x)
{
	return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

float bayer2(vec2 a) { a = floor(a); return fract(a.x / 2.0 + a.y * a.y * 0.75); }
float bayer4(vec2 a) { return bayer2(0.5 * a) * 0.25 + bayer2(a); }

void main()
{
	vec2 px = 1.0 / e_sourcesize;
	vec3 c = texture2D(s_screen, texcoord).rgb;
	float z = lindepth(texcoord);
	float sky = step(30000.0, z);                    // the sky / space: no haze or occlusion

	// --- sharpen (unsharp mask against the four neighbours)
	vec3 nb = texture2D(s_screen, texcoord + vec2(px.x, 0.0)).rgb
	        + texture2D(s_screen, texcoord - vec2(px.x, 0.0)).rgb
	        + texture2D(s_screen, texcoord + vec2(0.0, px.y)).rgb
	        + texture2D(s_screen, texcoord - vec2(0.0, px.y)).rgb;
	c += (c - nb * 0.25) * float(r_modern_sharpen);

	// --- ambient occlusion from the depth buffer: nearby pixels that are closer to the
	// camera than this one (within a sensible range) shade it
	float ao = 0.0;
	float rad = clamp(900.0 / z, 1.5, 14.0);          // a fixed size in the world
	for (int i = 0; i < 8; i++)
	{
		float a = float(i) * 0.785398 + 0.39;
		for (int j = 1; j <= 2; j++)
		{
			vec2 o = vec2(cos(a), sin(a)) * rad * float(j) * px;
			float zs = lindepth(texcoord + o);
			float diff = z - zs;                      // positive: the sample is in front
			ao += smoothstep(2.0, 18.0, diff) * (1.0 - smoothstep(60.0, 160.0, diff));
		}
	}
	ao = 1.0 - (ao / 16.0) * float(r_modern_ao);
	c *= mix(ao, 1.0, sky);

	// --- bloom: a soft ring of samples, keeping only what is bright
	vec3 bl = vec3(0.0);
	for (int i = 0; i < 12; i++)
	{
		float a = float(i) * 0.523599;
		vec2 d = vec2(cos(a), sin(a));
		vec3 s1 = texture2D(s_screen, texcoord + d * 5.0 * px).rgb;
		vec3 s2 = texture2D(s_screen, texcoord + d * 12.0 * px).rgb;
		vec3 s3 = texture2D(s_screen, texcoord + d * 24.0 * px).rgb;
		bl += max(s1 - 0.55, 0.0) * 0.5 + max(s2 - 0.55, 0.0) * 0.32 + max(s3 - 0.55, 0.0) * 0.18;
	}
	c += bl / 12.0 * float(r_modern_bloom) * 2.5;

	// --- atmospheric haze: far things sink into a cool violet-blue air
	float h = (1.0 - exp(-z / 9000.0)) * float(r_modern_haze) * (1.0 - sky);
	c = mix(c, vec3(0.16, 0.15, 0.24), h);

	// --- exposure, filmic tone mapping, colour grade
	c *= float(r_modern_exposure);
	c = aces(c);
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	c = mix(vec3(l), c, float(r_modern_saturation));
	c *= mix(vec3(0.92, 0.97, 1.08), vec3(1.06, 1.0, 0.92), smoothstep(0.05, 0.6, l));
	c = pow(max(c, vec3(0.0)), vec3(0.95));

	// --- soft vignette
	vec2 v = texcoord - 0.5;
	c *= 1.0 - float(r_modern_vignette) * dot(v, v) * 1.6;

#ifdef PIXEL
	// fine ordered dither to 32 shades: keeps the gradients smooth on the big pixels
	vec2 gp = floor(texcoord * e_sourcesize);
	c = floor(c * 32.0 + bayer4(gp)) / 32.0;
#endif

	gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
#endif
