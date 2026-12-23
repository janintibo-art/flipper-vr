shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform float decalage = 0.0;

float hasard(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float bruit(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hasard(i), hasard(i + vec2(1.0, 0.0)), f.x), mix(hasard(i + vec2(0.0, 1.0)), hasard(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float t = 1.0 - UV.y;
	float x = (UV.x - 0.5) * 2.0;
	vec2 p = vec2(x * 2.4 + decalage, t * 4.0 - TIME * 9.0);
	float n = bruit(p) * 0.6 + bruit(p * 2.3 + 7.0) * 0.4;
	float largeur = mix(0.16, 0.95, pow(t, 0.75));
	float forme = 1.0 - abs(x + (n - 0.5) * 0.7 * t) / largeur;
	float feu = clamp(forme * 1.5 - (1.0 - n) * (0.35 + t * 1.25), 0.0, 1.0);
	feu *= smoothstep(0.0, 0.05, t) * smoothstep(1.0, 0.7, t);
	vec3 c = mix(vec3(0.55, 0.03, 0.0), vec3(1.0, 0.26, 0.01), smoothstep(0.05, 0.40, feu));
	c = mix(c, vec3(1.0, 0.72, 0.22), smoothstep(0.45, 0.95, feu));
	ALBEDO = c * feu * 1.1;
}
