shader_type spatial;
render_mode cull_disabled;
// Blades that bend in the wind. COLOR.r is 0 at the root and 1 at the tip.

uniform float now = 0.0;
varying float tip;
varying float shade;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	tip = COLOR.r;
	shade = fract(sin(dot(root.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float gust = sin(now * 1.6 + root.x * 0.35 + root.z * 0.22) * 0.6 + sin(now * 3.7 + root.x * 1.3) * 0.25;
	vec3 bend = vec3(gust, 0.0, gust * 0.4) * 0.09 * tip * tip;
	VERTEX += (inverse(MODEL_MATRIX) * vec4(bend, 0.0)).xyz;
	// Lit like the ground it stands on, or every blade would flicker as it turns.
	NORMAL = normalize((inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}

void fragment() {
	vec3 low = vec3(0.06, 0.125, 0.025);
	vec3 high = mix(vec3(0.27, 0.4, 0.085), vec3(0.47, 0.44, 0.14), shade * shade);
	ALBEDO = mix(low, high, tip);
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
