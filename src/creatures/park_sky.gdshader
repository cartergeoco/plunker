shader_type sky;
// A night on no world in particular: dark bruised colours with a sick glow along the horizon, a few stars, two planets that are far too
// close, and below it all a sea of clouds. What stands in front of it is lit by a warmer sky than the one you see, so that it stands out.

uniform vec3 glow : source_color = vec3(0.98, 0.56, 0.40);
uniform vec3 shine : source_color = vec3(0.40, 0.20, 0.47);
uniform vec3 low : source_color = vec3(0.180, 0.102, 0.200);
uniform vec3 line : source_color = vec3(0.725, 0.761, 0.353);
uniform vec3 middle : source_color = vec3(0.165, 0.102, 0.243);
uniform vec3 top : source_color = vec3(0.055, 0.05, 0.16);
uniform vec3 under : source_color = vec3(0.10, 0.07, 0.15);
uniform vec3 cloud : source_color = vec3(0.247, 0.165, 0.259);
uniform vec3 gap : source_color = vec3(0.082, 0.055, 0.122);
uniform vec3 planet_light : source_color = vec3(0.99, 0.80, 0.55);
uniform vec3 planet_dark : source_color = vec3(0.62, 0.24, 0.36);
uniform vec3 moon_light : source_color = vec3(0.62, 0.90, 0.80);
uniform vec3 moon_dark : source_color = vec3(0.14, 0.30, 0.36);

float hash(vec3 p) {
	p = fract(p * vec3(443.897, 441.423, 437.195));
	p += dot(p, p.yzx + 19.19);
	return fract((p.x + p.y) * p.z);
}

// Soft hills between 0 and 1.
float hills(vec2 p) {
	vec2 cell = floor(p);
	vec2 part = smoothstep(0.0, 1.0, p - cell);
	vec4 corners = vec4(hash(vec3(cell, 1.0)), hash(vec3(cell + vec2(1.0, 0.0), 1.0)), hash(vec3(cell + vec2(0.0, 1.0), 1.0)), hash(vec3(cell + 1.0, 1.0)));
	return mix(mix(corners.x, corners.y, part.x), mix(corners.z, corners.w, part.x), part.y);
}

// The clouds far below, as on a flat floor. Towards the horizon they melt into the colour of the sky there.
vec3 sea(vec3 way, vec3 horizon) {
	vec2 at = way.xz / max(-way.y, 0.01) * 1.6;
	float thick = hills(at) * 0.6 + hills(at * 2.3 + 7.0) * 0.4;
	return mix(horizon, mix(gap, cloud, smoothstep(0.25, 0.8, thick)), smoothstep(0.0, 0.34, -way.y));
}

// Where a direction hits a ball in the sky: x and y from -1 to 1 on its disc.
vec2 on_disc(vec3 way, vec3 towards, float size) {
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), towards));
	vec3 up = cross(towards, right);
	return dot(way, towards) > 0.0 ? vec2(dot(way, right), dot(way, up)) / size : vec2(9.0);
}

void sky() {
	float height = EYEDIR.y;
	vec3 color = mix(AT_CUBEMAP_PASS ? glow : low, AT_CUBEMAP_PASS ? shine : middle, smoothstep(-0.02, 0.30, height));
	color = mix(color, top, smoothstep(0.18, 0.85, height));
	if (AT_CUBEMAP_PASS) {
		// The light from below stays dark, that gives the bodies their weight.
		color = mix(color, under, smoothstep(0.0, -0.12, height));
	} else {
		color = height < 0.0 ? sea(EYEDIR, color) : color;
		color = mix(color, line, 0.2 * exp(-abs(height) * 45.0));
		vec3 cell = floor(EYEDIR * 90.0);
		float star = step(0.9965, hash(cell)) * smoothstep(0.42, 0.0, length(fract(EYEDIR * 90.0) - 0.5));
		color += star * smoothstep(0.12, 0.6, height) * 0.9;
		vec3 sun = normalize(vec3(0.55, 0.45, 0.55));
		vec2 q = on_disc(EYEDIR, normalize(vec3(-0.50, 0.44, -0.80)), 0.20);
		float far = length(q);
		float soft = min(fwidth(far), 0.05) + 0.004;
		vec3 n = vec3(q, sqrt(max(0.0, 1.0 - far * far)));
		float band = sin(q.y * 15.0 + q.x * 2.0 + sin(q.x * 3.0 + q.y * 7.0) * 1.3) * 0.5 + 0.5;
		vec3 ball = mix(planet_dark, planet_light, 0.25 + 0.75 * band) * (0.18 + 0.95 * smoothstep(-0.35, 0.9, dot(n, sun)));
		vec2 tilted = vec2(q.x * 0.94 + q.y * 0.34, (q.y * 0.94 - q.x * 0.34) * 4.2);
		float ring = length(tilted);
		float dust = smoothstep(1.38, 1.44, ring) * smoothstep(2.25, 2.15, ring) * (0.45 + 0.4 * sin(ring * 34.0) * sin(ring * 13.0));
		color = mix(color, planet_light, dust * 0.75 * (tilted.y < 0.0 ? 1.0 : smoothstep(0.98, 1.0, far)));
		float body = smoothstep(1.0 + soft, 1.0 - soft, far);
		color = mix(color, ball, body * (1.0 - dust * 0.75 * (tilted.y < 0.0 ? 1.0 : 0.0)));
		vec2 p = on_disc(EYEDIR, normalize(vec3(0.72, 0.36, 0.30)), 0.085);
		float away = length(p);
		vec3 m = vec3(p, sqrt(max(0.0, 1.0 - away * away)));
		vec2 warped = p * 1.25 + 0.22 * sin(p.yx * 4.3 + vec2(1.0, 2.6));
		float spots = smoothstep(0.34, 0.27, length(fract(warped + 0.3) - 0.5) * (1.1 + 0.9 * sin(warped.x * 5.0) * cos(warped.y * 4.0)));
		vec3 moon = mix(moon_light, moon_dark, spots * 0.5) * (0.15 + 0.95 * smoothstep(-0.3, 0.9, dot(m, normalize(vec3(-0.5, 0.5, 0.6)))));
		color = mix(color, moon, smoothstep(1.03, 0.97, away));
	}
	COLOR = color;
}
