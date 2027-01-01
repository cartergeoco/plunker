shader_type spatial;
// A measuring grid for the test course: a line every metre and a fine one every quarter, in the metres of the box
// itself, so that it stays put on things that move.

instance uniform vec3 tint : source_color = vec3(0.6);
instance uniform vec3 box_size = vec3(1.0);

varying vec3 at;
varying vec3 side;

void vertex() {
	at = VERTEX + box_size * 0.5;
	side = abs(NORMAL);
}

float lines(vec2 uv, float width) {
	vec2 wide = fwidth(uv);
	vec2 away = abs(fract(uv - 0.5) - 0.5);
	vec2 line = 1.0 - smoothstep(vec2(width) - wide, vec2(width) + wide, away);
	// Far away the lines are thinner than a pixel. They fade out there instead of flickering.
	line *= 1.0 - smoothstep(0.25, 0.6, wide);
	return max(line.x, line.y);
}

void fragment() {
	vec2 uv = side.y > 0.5 ? at.xz : (side.x > 0.5 ? at.zy : at.xy);
	float whole = lines(uv, 0.018);
	float fine = lines(uv * 4.0, 0.03);
	ALBEDO = mix(tint, tint * 0.8, fine * 0.5);
	ALBEDO = mix(ALBEDO, mix(tint, vec3(1.0), 0.5), whole);
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
}
