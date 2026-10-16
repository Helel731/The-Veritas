// The Veritas - the eyes of The Darkness: two narrow, sharply slanted glowing yellow eyes
// with a soft golden halo, burning with a slow pulse and the faintest flicker. Drawn on two
// small curved patches lying on the face; added on top, bright enough to bloom when the
// scene has glow switched on (WorldEnvironment > Glow).
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;

uniform float brightness = 2.2;

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	p.y = -p.y;
	float ex = p.x / 0.62;
	float y = p.y - 0.42 * p.x;
	float half_h = 0.17 * sqrt(max(1.0 - ex * ex, 0.0)) * (1.0 - 0.45 * ex);
	float d = max(abs(ex) - 1.0, abs(y) / max(half_h, 0.02) - 1.0);
	float r = length(vec2(ex, y / 0.22));
	float pulse = 0.88 + 0.12 * sin(TIME * 1.3) + 0.04 * sin(TIME * 7.7 + p.x * 3.0);
	float core = 1.0 - smoothstep(-0.25, 0.1, d);
	float glow = exp(-max(r - 0.8, 0.0) * 2.2) * 0.55;
	glow *= 1.0 - smoothstep(0.65, 1.0, max(abs(p.x), abs(p.y)));
	vec3 col = vec3(1.0, 0.93, 0.6) * core * 1.4 + vec3(1.0, 0.62, 0.06) * glow;
	ALBEDO = col * pulse * brightness;
	ALPHA = 1.0;
}
