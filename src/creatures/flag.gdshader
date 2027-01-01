shader_type spatial;
render_mode cull_disabled;
// Cloth in a storm that always blows from the same side. The edge at UV.x = 0 is tied to something. Without wind it hangs down from there.

uniform vec3 color : source_color = vec3(0.8, 0.3, 0.3);
uniform vec3 stripe : source_color = vec3(0.95, 0.9, 0.75);
uniform float stripes = 3.0;
uniform float speed = 13.0;
uniform float swing = 0.14;
uniform float wide = 1.5;
uniform float calm : hint_range(0.0, 1.0) = 0.0;

void vertex() {
	float loose = UV.x * (0.4 + 0.6 * UV.x);
	float wave = sin(UV.x * 7.0 - TIME * speed + UV.y * 1.6) + 0.5 * sin(UV.x * 15.0 - TIME * speed * 1.7);
	float along = UV.x * wide;
	vec3 hangs = vec3(-0.5 * wide + along * 0.16 + 0.05 * sin(UV.y * 11.0) * UV.x, VERTEX.y * (1.0 - 0.35 * UV.x) - along * 0.85, 0.06 * sin(UV.y * 9.0 + UV.x * 4.0) * UV.x);
	VERTEX.z += wave * loose * swing;
	VERTEX.y += sin(UV.x * 5.0 - TIME * speed * 0.8) * loose * swing * 0.5;
	VERTEX = mix(VERTEX, hangs, calm);
	NORMAL = normalize(vec3(-cos(UV.x * 7.0 - TIME * speed + UV.y * 1.6) * loose * swing * 5.0, 0.0, 1.0));
}

void fragment() {
	ALBEDO = mix(color, stripe, step(0.5, fract(UV.x * stripes))) * (0.82 + 0.18 * NORMAL.y);
	ROUGHNESS = 0.9;
}
