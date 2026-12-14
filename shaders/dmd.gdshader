shader_type spatial;
render_mode unshaded, cull_back;

uniform sampler2D dmd : source_color, filter_nearest;
uniform vec2 taille = vec2(128.0, 32.0);
uniform float intensite = 2.6;
uniform vec3 couleur_eteint = vec3(0.045, 0.018, 0.006);

void fragment() {
	vec2 cellule = UV * taille;
	vec2 f = fract(cellule) - 0.5;
	float d = length(f);
	float point = smoothstep(0.47, 0.30, d);
	vec3 c = texture(dmd, (floor(cellule) + 0.5) / taille).rgb;
	vec3 couleur = max(c * intensite, couleur_eteint) * point;
	ALBEDO = couleur;
}
