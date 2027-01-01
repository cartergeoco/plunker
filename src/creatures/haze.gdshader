shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Hot air: what is behind it trembles. Strongest in the middle and near the ground.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float strength = 0.006;
uniform vec3 glow : source_color = vec3(1.0, 0.45, 0.12);

void fragment() {
	float here = smoothstep(0.0, 0.25, UV.x) * smoothstep(1.0, 0.75, UV.x) * smoothstep(0.0, 0.5, UV.y);
	float up = UV.y * 26.0 + TIME * 3.2;
	float shift = sin(up + sin(UV.x * 21.0 + TIME) * 1.5) + 0.6 * sin(up * 2.3 + UV.x * 33.0);
	ALBEDO = texture(screen, SCREEN_UV + vec2(shift * strength * here, 0.0)).rgb + glow * 0.035 * here;
	ALPHA = smoothstep(0.0, 0.1, here);
}
