// The Veritas - the picture's final look, applied to the low-resolution game view.
// Colour grading (brightness, contrast, saturation, tint, vignette) for every style;
// for the retro styles, fewer colours with ordered (Bayer) dithering, like late-90s
// 16-bit-colour games. The game view is rendered smaller and stretched with sharp
// pixels by the SubViewportContainer this material sits on.
shader_type canvas_item;

uniform bool quantise = true;
uniform float levels : hint_range(2.0, 256.0) = 24.0;
uniform float dither : hint_range(0.0, 1.0) = 0.6;
uniform float brightness : hint_range(0.5, 2.0) = 1.0;
uniform float contrast : hint_range(0.5, 2.0) = 1.0;
uniform float saturation : hint_range(0.0, 2.0) = 1.0;
uniform vec3 tint = vec3(1.0);
uniform float vignette : hint_range(0.0, 1.0) = 0.0;

const float BAYER[16] = { 0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0 };

void fragment() {
	// One sample per game pixel, so every screen pixel inside it matches exactly.
	vec2 px = floor(UV / TEXTURE_PIXEL_SIZE);
	vec3 c = texture(TEXTURE, (px + 0.5) * TEXTURE_PIXEL_SIZE).rgb;

	c *= brightness;
	float grey = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(grey), c, saturation);
	c = (c - 0.5) * contrast + 0.5;
	c *= tint;
	vec2 d = UV - 0.5;
	c *= 1.0 - vignette * dot(d, d) * 2.0;

	if (quantise) {
		float steps = levels - 1.0;
		int i = int(mod(px.x, 4.0)) + int(mod(px.y, 4.0)) * 4;
		float threshold = (BAYER[i] + 0.5) / 16.0 - 0.5;
		c = floor(clamp(c, 0.0, 1.0) * steps + 0.5 + threshold * dither) / steps;
	}
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
