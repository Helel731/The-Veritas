// The Veritas - the wisps of shadow curling off The Darkness: the crown of dark flame on its
// head, the wisps off its shoulders, arms and sides, and the trailing skirt where its legs
// dissolve. Each is a pair of crossed ribbons. They writhe in gusts like storm clouds (the
// further along a wisp, the more it whips about), their edges are torn like ink spreading
// in water, with crisp edges and soft tips, and they light up with the lightning.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

#include "res://darkness/darkness_storm.gdshaderinc"

varying vec3 qp;

void vertex() {
	qp = qspace(VERTEX);
	float t = storm_time;
	vec3 g = qp * 0.07;
	vec3 gust = vec3(vnoise3(g + vec3(t * 0.7, 0.0, 0.0)),
	                 vnoise3(g + vec3(3.1, t * 0.6, 0.0)),
	                 vnoise3(g + vec3(0.0, 7.7, t * 0.8))) - 0.5;
	float whip = pow(UV.y, 1.5) * 4.0;
	vec3 push = gust * whip + vec3(0.0, 0.0, 0.18) * whip;     // in 1/32 m, FTEQW axes
	VERTEX += vec3(-push.y, push.z, -push.x) / 32.0;
}

void fragment() {
	float t = storm_time;
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);
	float along = UV.y;
	float fr = vnoise3(vec3(UV.x * 3.0, along * 7.0 - t * 1.1, qp.x * 0.3 + qp.y * 0.2 + qp.z * 0.1));
	float fr2 = vnoise3(vec3(UV.x * 9.0, along * 20.0 - t * 1.6, qp.z * 0.3 + 5.0));
	float shape = fr * 0.8 + fr2 * 0.3 + across * 0.35 - along * 0.3;
	// crisp, ink-like edges
	float a = smoothstep(0.42, 0.47, shape) * smoothstep(0.0, 0.25, across);
	a *= 1.0 - smoothstep(0.6, 1.0, along);
	a *= 0.9;
	vec3 col = vec3(0.012, 0.011, 0.016) + vec3(0.07, 0.07, 0.085) * fr2 * across * (1.0 - along);
	col += LIGHTNING * strike_light(qp.z) * 0.3;
	ALBEDO = col;
	ALPHA = a;
}
