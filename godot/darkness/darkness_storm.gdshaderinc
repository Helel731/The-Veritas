// The Veritas - shared by The Darkness's shaders: noise, and the storm's settings.
// The storm is measured in the same units as the FTEQW version (32 = 1 metre), on the body
// itself, so it moves with The Darkness. darkness.gd sets these every frame:
uniform float storm_time = 0.0;      // the storm's own clock (speeds up with storm_speed)
uniform float flash = 0.0;           // lightning: how bright the flash is right now (0..1.7)
uniform float strike_z = 0.0;        // where on the body it strikes (height, in 1/32 m)
uniform float strike_seed = 0.0;     // different for every strike (the shape of the bolt)

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(hash13(i), hash13(i + vec3(1.0, 0.0, 0.0)), f.x);
	float b = mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x);
	float c = mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x);
	float d = mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x);
	return mix(mix(a, b, f.y), mix(c, d, f.y), f.z);
}

float fbm(vec3 p) {
	return vnoise3(p) * 0.5 + vnoise3(p * 2.03 + 7.1) * 0.27 + vnoise3(p * 4.1 + 3.3) * 0.15
		+ vnoise3(p * 8.3 + 1.7) * 0.08;
}

// Godot's model space (metres, Y up) -> the FTEQW version's (1/32 m, Z up, X forwards)
vec3 qspace(vec3 v) {
	return vec3(-v.z, -v.x, v.y) * 32.0;
}

// How much of the lightning's light reaches this height of the body.
float strike_light(float z) {
	return flash * (0.25 + 0.75 * exp(-pow((z - strike_z) / 15.0, 2.0)));
}

const vec3 LIGHTNING = vec3(0.62, 0.62, 0.85);
