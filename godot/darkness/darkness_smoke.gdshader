// The Veritas - the puffs of shadow-smoke boiling off The Darkness (the particles made in
// darkness.gd): soft dark puffs with torn, ink-like edges, always facing the camera, turning
// slowly, fading in and out, and lit by the lightning.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

#include "res://darkness/darkness_storm.gdshaderinc"

varying float spin;
varying float seed;

void vertex() {
	// face the camera, keep the particle's size
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
	spin = INSTANCE_CUSTOM.x;
	seed = INSTANCE_CUSTOM.w + float(INSTANCE_ID) * 0.137;
}

void fragment() {
	vec2 p = UV - 0.5;
	float c = cos(spin), s = sin(spin);
	p = vec2(c * p.x - s * p.y, s * p.x + c * p.y);
	float r = length(p) * 2.0;
	float n = fbm(vec3(p * 3.5, seed * 13.0 + storm_time * 0.4));
	float n2 = vnoise3(vec3(p * 9.0, seed * 7.0 + storm_time * 0.6));
	// thin torn curls of smoke rather than round puffs
	float curl = 1.0 - abs((n + n2 * 0.4) * 2.0 - 1.1);
	float a = smoothstep(0.55, 0.75, curl) * smoothstep(1.0, 0.3, r);
	vec3 col = vec3(0.014, 0.013, 0.02) + vec3(0.05, 0.05, 0.065) * n * (1.0 - r);
	col += LIGHTNING * flash * 0.22;
	ALBEDO = col;
	ALPHA = a * COLOR.a * 0.6;
}
