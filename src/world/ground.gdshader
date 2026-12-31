shader_type spatial;
render_mode cull_back;
// Grass, a trodden bank and the bed of the pond, drawn from noise so that no texture repeats or stretches.
// The surface of the water is at height 0.

varying vec3 place;

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

float value_noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x), mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x), f.y);
}

float layers(vec2 p) {
	return value_noise(p) * 0.55 + value_noise(p * 2.7 + 7.1) * 0.3 + value_noise(p * 7.3 + 3.7) * 0.15;
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float broad = layers(place.xz * 0.22);
	float fine = layers(place.xz * 2.1);
	vec3 grass = mix(vec3(0.085, 0.17, 0.035), vec3(0.235, 0.32, 0.075), smoothstep(0.25, 0.75, broad * 0.6 + fine * 0.4));
	grass = mix(grass, vec3(0.36, 0.33, 0.11), smoothstep(0.62, 0.85, broad) * 0.5);
	vec3 soil = mix(vec3(0.12, 0.075, 0.04), vec3(0.3, 0.215, 0.13), fine);
	vec3 bed = mix(vec3(0.05, 0.06, 0.035), vec3(0.16, 0.15, 0.085), fine);
	float wet = place.y + (fine - 0.5) * 0.12;
	vec3 color = mix(soil, grass, smoothstep(0.16, 0.34, wet));
	color = mix(soil * 0.5, color, smoothstep(0.0, 0.1, wet));
	color = mix(bed, color, smoothstep(-0.25, 0.0, wet));
	ALBEDO = color;
	ROUGHNESS = mix(0.45, 0.95, smoothstep(0.0, 0.14, wet));
	SPECULAR = 0.3;
}
