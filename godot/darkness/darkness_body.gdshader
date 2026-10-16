// The Veritas - The Darkness's body: living shadow behaving like a thunderstorm.
// Near-black shadow that churns and billows like a storm cloud, threaded with long grey
// strands flowing along the body (as on the design sheet), a thin cold rim so the outline
// reads against the night, and lightning: a region of the body lights up from within, the
// strands catch the light, and a forked bolt flashes across the shadow.
// The soft, boiling edge of the shadow is darkness_shell.gdshader (the next layers).
shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://darkness/darkness_storm.gdshaderinc"

varying vec3 qp;

void vertex() {
	qp = qspace(VERTEX);
}

void fragment() {
	float t = storm_time;
	float edge = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));   // 1 at the outline

	// the storm cloud: billows rolling over each other in different directions
	vec3 q = qp * 0.09;
	vec3 warp = vec3(fbm(q + vec3(0.0, t * 0.22, 0.0)),
	                 fbm(q + vec3(5.2, -t * 0.18, 1.3)),
	                 fbm(q + vec3(2.1, 3.3, t * 0.26)));
	float cloud = fbm(q * 1.6 + warp * 2.2 + vec3(0.0, 0.0, -t * 0.3));

	// long grey strands flowing along the body, twisting with the billows (two sizes)
	float s1 = vnoise3(vec3(qp.x * 0.45, qp.y * 0.45, qp.z * 0.08 - t * 0.45) + warp * 1.6);
	float s2 = vnoise3(vec3(qp.x * 1.1, qp.y * 1.1, qp.z * 0.2 - t * 0.7) + warp * 2.4 + 9.0);
	float strand = pow(1.0 - abs(s1 * 2.0 - 1.0), 7.0) + 0.5 * pow(1.0 - abs(s2 * 2.0 - 1.0), 10.0);

	// the bolt: a thin forked line, only while the lightning flashes
	float bn = vnoise3(qp * 0.22 + vec3(strike_seed * 40.0));
	float bolt = pow(1.0 - abs(bn * 2.0 - 1.0), 26.0);
	bolt *= smoothstep(0.5, 0.7, vnoise3(qp * 0.06 + vec3(strike_seed * 23.0)));   // one forked bolt, not a web
	float lit = strike_light(qp.z);
	float region = exp(-pow((qp.z - strike_z) / 15.0, 2.0));

	// the bottom of the trailing mist frays away
	float low = smoothstep(-46.0, -30.0, qp.z);
	if (cloud * 0.8 + low * 0.9 < 0.55) {
		discard;
	}

	vec3 col = vec3(0.008, 0.007, 0.012);
	col += vec3(0.035, 0.032, 0.045) * smoothstep(0.4, 0.85, cloud);
	col += vec3(0.085, 0.085, 0.10) * strand * (0.5 + cloud);
	col += vec3(0.06, 0.06, 0.09) * pow(edge, 3.0);
	col += LIGHTNING * lit * (0.10 + 0.35 * strand + 0.25 * cloud);
	col += LIGHTNING * 2.2 * bolt * flash * region;
	// the eyes' light caught in the shadow of the face
	float eyes = exp(-length(vec3(qp.x - 3.8, abs(qp.y) - 1.3, qp.z - 32.9)) / 1.4);
	col += vec3(0.22, 0.14, 0.01) * eyes;
	ALBEDO = col;
}
