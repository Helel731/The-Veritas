// The Veritas - the soft edge of The Darkness's shadow: a layer puffed out from the body,
// boiling like the edge of a storm cloud. It only shows near the outline, so the edges look
// smoky; it lights up with the same lightning as the body. Used twice (darkness.gd): a
// close layer and a thinner, wider one.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

#include "res://darkness/darkness_storm.gdshaderinc"

uniform float shell = 1.6;           // how far out the layer sits (1/32 m)
uniform float thickness = 0.6;

varying vec3 qp;

void vertex() {
	qp = qspace(VERTEX);
	float t = storm_time;
	float boil = vnoise3(qp * 0.15 + vec3(t * 0.45, -t * 0.3, -t * 0.8));
	VERTEX += NORMAL * (shell / 32.0) * (0.35 + 1.3 * boil);
}

void fragment() {
	float t = storm_time;
	float edge = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	vec3 q = qp * 0.09;
	vec3 warp = vec3(fbm(q + vec3(0.0, t * 0.22, 0.0)),
	                 fbm(q + vec3(5.2, -t * 0.18, 1.3)),
	                 fbm(q + vec3(2.1, 3.3, t * 0.26)));
	float cloud = fbm(q * 1.6 + warp * 2.2 + vec3(0.0, 0.0, -t * 0.3));
	float low = smoothstep(-46.0, -30.0, qp.z);
	float a = smoothstep(0.35, 0.8, cloud) * pow(edge, 1.3) * thickness * mix(0.55, 1.0, low);
	vec3 col = vec3(0.016, 0.015, 0.022) + vec3(0.05, 0.05, 0.065) * cloud * edge;
	col += LIGHTNING * strike_light(qp.z) * (0.18 + 0.3 * cloud);
	ALBEDO = col;
	ALPHA = a;
}
