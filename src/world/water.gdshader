shader_type spatial;
render_mode cull_back, depth_draw_always, shadows_disabled;
// The surface of the pond: waves, rings where something fell in, foam at the shore, and holes where buckets float,
// so that no water shows inside them.

uniform vec2 centre;
uniform vec2 radii;
// Advanced by Water, so that the waves stand still while the game is paused.
uniform float now = 0.0;
// x, z, second it began, strength
uniform vec4 rings[16];
// x, z, radius
uniform vec4 holes[12];

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 wave(vec2 p, vec2 way, float length_of, float speed, float height) {
	float k = TAU / length_of;
	return way * k * height * cos(dot(p, way) * k + now * speed);
}

void fragment() {
	vec2 p = place.xz;
	float crest = 0.0;
	for (int i = 0; i < 12; i++) {
		float away = distance(p, holes[i].xy);
		if (away < holes[i].z) {
			discard;
		}
		// A thin line of foam where the water meets a floating thing.
		if (holes[i].z > 0.0) {
			crest = max(crest, (1.0 - smoothstep(0.0, 0.13, away - holes[i].z)) * 0.55);
		}
	}
	vec2 slope = wave(p, normalize(vec2(0.8, 0.6)), 2.9, 1.5, 0.020);
	slope += wave(p, normalize(vec2(-0.5, 0.85)), 1.7, 1.9, 0.011);
	slope += wave(p + slope * 2.0, normalize(vec2(0.95, -0.3)), 0.83, 2.7, 0.0042);
	slope += wave(p + slope * 3.0, normalize(vec2(-0.7, -0.7)), 0.47, 3.4, 0.0018);
	for (int i = 0; i < 16; i++) {
		float age = now - rings[i].z;
		if (rings[i].w <= 0.0 || age < 0.0 || age > 3.5) {
			continue;
		}
		vec2 out_of = p - rings[i].xy;
		float away = max(length(out_of), 0.001);
		float front = age * 1.7;
		float band = exp(-pow((away - front) * 1.7, 2.0)) * rings[i].w * exp(-age * 1.25);
		slope += out_of / away * cos((away - front) * 9.0) * band * 0.55;
		crest = max(crest, smoothstep(0.35, 1.0, band * (0.5 + 0.5 * cos((away - front) * 9.0))) * 0.7);
	}
	float reach = length((p - centre) / radii);
	float depth = (1.0 - reach) * min(radii.x, radii.y) * 0.42;
	float shore = 1.0 - smoothstep(0.0, 0.05, depth + 0.018 * sin(now * 1.3 + p.x * 2.1 + p.y * 1.7));
	crest = max(crest, shore * 0.3);
	vec3 deep = vec3(0.012, 0.085, 0.092);
	vec3 shallow = vec3(0.085, 0.215, 0.15);
	vec3 color = mix(shallow, deep, smoothstep(0.1, 1.9, depth));
	ALBEDO = mix(color, vec3(0.86, 0.92, 0.9), crest);
	ALPHA = mix(mix(0.5, 0.95, smoothstep(0.0, 1.0, depth)), 0.9, crest);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-slope.x, 1.0, -slope.y)), 0.0)).xyz);
	ROUGHNESS = mix(0.07, 0.7, crest);
	SPECULAR = 0.5;
}
