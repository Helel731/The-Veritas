!!permu FOG
!!cvardf r_skyfog=0.0
#include "sys/defs.h"
#include "sys/fog.h"

// The Veritas - the starry night sky above (and below) the Lux Arena.
// Drawn entirely in code, so it stays sharp at any resolution:
//   - three layers of stars (many faint, fewer bright, a few big ones) that twinkle
//   - a faint Milky Way band with dark dust lanes
//   - violet nebulae with blue fringes and glowing pink-white hearts
//   - stars in colours, the brightest with four-pointed crosses of light
//   - three planets with lit and dark sides, one with a ring
//   - two small spiral galaxies
//   - slow, dark cloud wisps drifting across it all (the Gloomwood night)
// Solis and Luna are not drawn here yet; they come later.

varying vec3 dir;

#ifdef VERTEX_SHADER
void main()
{
	dir = v_position.xyz - e_eyepos;
	gl_Position = ftetransform();
}
#endif

#ifdef FRAGMENT_SHADER
float hash13(vec3 p)
{
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

vec3 hash33(vec3 p)
{
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

float noise3(vec3 p)
{
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x),
	               mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
	           mix(mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x),
	               mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
}

float fbm(vec3 p)
{
	float v = 0.0, a = 0.5;
	for (int i = 0; i < 5; i++)
	{
		v += a * noise3(p);
		p = p * 2.03 + vec3(1.7, 9.2, 4.1);
		a *= 0.5;
	}
	return v;
}

// One layer of stars: each cell of a grid on the sky may hold one star. Stars come in
// colours (mostly white and blue-white, some gold, orange and red); with flare > 0 the
// bright ones also throw a four-pointed cross of light.
vec3 stars(vec3 d, float scale, float density, float size, float t, float flare)
{
	vec3 p = d * scale;
	vec3 cell = floor(p);
	vec3 col = vec3(0.0);
	for (int x = -1; x <= 1; x++)
	for (int y = -1; y <= 1; y++)
	for (int z = -1; z <= 1; z++)
	{
		vec3 c = cell + vec3(float(x), float(y), float(z));
		vec3 h = hash33(c);
		if (h.x > density)
			continue;
		vec3 dir = normalize(c + h);
		vec3 starpos = dir * scale;
		vec3 o = p - starpos;
		float dist = length(o);
		float glow = exp(-dist * dist / (size * size));
		float twinkle = 0.7 + 0.3 * sin(t * (1.5 + 3.0 * h.y) + h.z * 40.0);
		vec3 tint = vec3(1.0, 1.0, 1.0);
		if (h.y < 0.30) tint = vec3(0.55, 0.75, 1.0);
		else if (h.y < 0.40) tint = vec3(1.0, 0.85, 0.55);
		else if (h.y < 0.48) tint = vec3(1.0, 0.60, 0.35);
		else if (h.y < 0.53) tint = vec3(1.0, 0.42, 0.40);
		float bright = 0.6 + 1.4 * h.z;
		vec3 light = tint * glow * bright;
		if (flare > 0.0 && h.z > 0.6)
		{
			// a four-pointed cross: two thin arms along the sky's own up and side
			vec3 ref = abs(dir.z) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0);
			vec3 side = normalize(cross(dir, ref));
			vec3 up = cross(side, dir);
			float ax = abs(dot(o, side)) / size;
			float ay = abs(dot(o, up)) / size;
			float arms = exp(-ax * 1.6 - ay * ay * 40.0) + exp(-ay * 1.6 - ax * ax * 40.0);
			light += mix(tint, vec3(1.0), 0.6) * arms * flare * (h.z - 0.6) * 2.5;
		}
		col += light * twinkle;
	}
	return col;
}

vec3 planet(vec3 d, vec3 at, float radius, vec3 colour, vec3 lightdir, bool ringed)
{
	at = normalize(at);
	float c = dot(d, at);
	float ang = acos(clamp(c, -1.0, 1.0));
	vec3 col = vec3(0.0);
	if (ang < radius)
	{
		// point on the disc -> a fake sphere normal, lit from one side
		vec3 side = normalize(cross(at, vec3(0.0, 0.0, 1.0)));
		vec3 up = cross(side, at);
		vec2 q = vec2(dot(d, side), dot(d, up)) / sin(radius);
		float z = sqrt(max(0.0, 1.0 - dot(q, q)));
		vec3 n = normalize(q.x * side + q.y * up - z * at);
		float lit = max(0.0, dot(n, -normalize(lightdir)));
		float bands = 0.85 + 0.15 * sin(q.y * 18.0 + noise3(vec3(q * 6.0, 1.0)) * 3.0);
		col = colour * (0.05 + 0.95 * lit) * bands;
	}
	if (ringed && c > 0.0)
	{
		// a thin tilted ring around the planet (only on its side of the sky: without
		// the check, a ghost ring showed up on the opposite side too)
		vec3 side = normalize(cross(at, vec3(0.2, 0.0, 1.0)));
		vec3 rel = d - at * c;
		float r = length(rel) / sin(radius);
		float flatness = abs(dot(normalize(rel + 1e-6), side));
		float ring = smoothstep(1.35, 1.45, r) * (1.0 - smoothstep(2.05, 2.2, r)) * smoothstep(0.82, 0.98, flatness);
		if (ang > radius || dot(rel, cross(side, at)) > 0.0)
			col += vec3(0.55, 0.47, 0.38) * ring * 0.6;
	}
	return col;
}

vec3 galaxy(vec3 d, vec3 at, float size, vec3 colour, float spin)
{
	at = normalize(at);
	vec3 side = normalize(cross(at, vec3(0.3, 0.1, 1.0)));
	vec3 up = cross(side, at);
	vec2 q = vec2(dot(d, side), dot(d, up) * 2.2) / size;   // tilted, so it reads as a flattened disc
	float r = length(q);
	if (r > 3.0 || dot(d, at) < 0.0)
		return vec3(0.0);
	float a = atan(q.y, q.x);
	float arms = 0.5 + 0.5 * sin(2.0 * a - r * 4.0 + spin);
	float body = exp(-r * 1.6) * (0.35 + 0.65 * arms);
	float core = exp(-r * r * 9.0);
	return colour * body * 0.7 + vec3(1.0, 0.92, 0.8) * core * 0.9;
}

void main()
{
	vec3 d = normalize(dir);
	float t = e_time;

	// deep violet-black night, a little lighter toward the horizon
	vec3 col = mix(vec3(0.012, 0.004, 0.022), vec3(0.030, 0.010, 0.045), 1.0 - abs(d.z));

	// the Milky Way: a faint band around a tilted great circle, broken by dark dust
	vec3 bandAxis = normalize(vec3(0.35, -0.55, 0.76));
	float band = exp(-pow(dot(d, bandAxis) / 0.17, 2.0));
	float dust = smoothstep(0.35, 0.75, fbm(d * 6.0 + vec3(3.0)));
	col += vec3(0.08, 0.06, 0.13) * band * (0.4 + 0.8 * fbm(d * 3.0)) * (1.0 - 0.75 * dust);

	// violet nebulae: clouds of gas folded over themselves (warped noise), with fine
	// filaments, blue fringes and glowing pink-white hearts where the gas is thickest
	vec3 q = d * 2.2;
	vec3 w = vec3(fbm(q + vec3(1.7, 9.2, 0.0)), fbm(q + vec3(8.3, 2.8, 4.1)), fbm(q + vec3(3.1, 5.5, 7.7)));
	float neb = fbm(q * 1.3 + w * 1.9);
	float fil = fbm(d * 16.0 + w * 3.0);
	float body = smoothstep(0.52, 0.82, neb);
	float fringe = smoothstep(0.45, 0.62, neb) * (1.0 - body);
	float heart = smoothstep(0.72, 0.95, neb);
	col += vec3(0.30, 0.17, 0.58) * body * (0.45 + 0.75 * fil);
	col += vec3(0.10, 0.18, 0.45) * fringe * (0.3 + 0.5 * fil);
	col += vec3(0.85, 0.55, 1.00) * heart * heart * (0.5 + 0.5 * fil) * 0.8;
	float rich = 1.0 + 2.0 * band + 2.5 * body;      // more stars inside the gas

	// stars: many faint, fewer bright, a few big ones with crosses of light
	col += stars(d, 170.0, 0.03 * rich, 0.15, t, 0.0) * 0.5;
	col += stars(d, 75.0, 0.022 * rich, 0.11, t * 0.8, 0.0) * 0.85;
	col += stars(d, 30.0, 0.018, 0.07, t * 0.6, 1.0) * 1.7;

	// planets and galaxies
	vec3 sunward = vec3(0.6, -0.3, -0.4);
	col += planet(d, vec3(0.55, 0.62, 0.42), 0.085, vec3(0.42, 0.30, 0.55), sunward, true);
	col += planet(d, vec3(-0.7, 0.2, 0.25), 0.045, vec3(0.62, 0.36, 0.24), sunward, false);
	col += planet(d, vec3(-0.15, -0.8, 0.55), 0.028, vec3(0.30, 0.48, 0.62), sunward, false);
	col += galaxy(d, vec3(-0.45, -0.35, 0.82), 0.035, vec3(0.80, 0.40, 0.75), 0.0);
	col += galaxy(d, vec3(0.75, -0.45, 0.25), 0.025, vec3(0.55, 0.65, 1.0), 1.7);

	// the Gloomwood night: slow, dark cloud wisps drift across the stars, thicker low down
	float cl = fbm(d * 2.6 + vec3(t * 0.006, t * 0.002, 0.0));
	float cover = smoothstep(0.48, 0.78, cl) * (0.55 + 0.45 * (1.0 - abs(d.z)));
	vec3 cloudcol = vec3(0.020, 0.024, 0.034) + vec3(0.03, 0.035, 0.05) * smoothstep(0.7, 0.9, cl);
	col = mix(col, cloudcol, cover * 0.45);

#ifdef FOG
	col = mix(col, w_fogcolour, float(r_skyfog) * w_fogalpha);
#endif
	gl_FragColor = vec4(col, 1.0);
}
#endif
