extends Node

const POLICE := preload("res://scripts/police_dmd.gd")
const SHADER_DMD := preload("res://shaders/dmd.gdshader")
const L := 128
const H := 32
const AMBRE := Color(1.0, 0.45, 0.08)
const AMBRE_CLAIR := Color(1.0, 0.72, 0.3)

var image: Image
var texture: ImageTexture
var materiau: ShaderMaterial
var jeu
var message := ""
var couleur_message := Color.WHITE
var debut_message := -10.0
var temps := 0.0
var dernier_rendu := -1.0


func preparer(table: Node3D, j) -> void:
	jeu = j
	image = Image.create_empty(L, H, false, Image.FORMAT_RGBA8)
	image.fill(Color.BLACK)
	texture = ImageTexture.create_from_image(image)
	materiau = ShaderMaterial.new()
	materiau.shader = SHADER_DMD
	materiau.set_shader_parameter("dmd", texture)
	var ecran := table.find_child("ECRAN", true, false) as MeshInstance3D
	if ecran:
		ecran.material_override = materiau
	else:
		push_warning("Ecran introuvable dans le modele")
	jeu.evenement.connect(_sur_evenement)


func _sur_evenement(texte: String, couleur: Color) -> void:
	message = texte
	couleur_message = couleur
	debut_message = temps


func _process(delta: float) -> void:
	if image == null:
		return
	temps += delta
	if temps - dernier_rendu < 1.0 / 30.0:
		return
	dernier_rendu = temps
	image.fill(Color.BLACK)
	if temps - debut_message < 1.8:
		_dessiner_message()
	elif jeu.en_jeu:
		_dessiner_jeu()
	else:
		_dessiner_attente()
	texture.update(image)


func _largeur(t: String, e: int = 1) -> int:
	return maxi(0, t.length() * 6 - 1) * e


func _texte(t: String, x: int, y: int, c: Color, e: int = 1) -> void:
	var glyphes: Dictionary = POLICE.GLYPHES
	var vide: Array = glyphes[" "]
	var i := 0
	for car in t.to_upper():
		var g: Array = glyphes.get(car, vide)
		for r in g.size():
			var ligne: String = g[r]
			for col in ligne.length():
				if ligne[col] == "#":
					image.fill_rect(Rect2i(x + (i * 6 + col) * e, y + r * e, e, e), c)
		i += 1


func _centre(t: String, y: int, c: Color, e: int = 1) -> void:
	_texte(t, int((L - _largeur(t, e)) / 2.0), y, c, e)


func _format(n: int) -> String:
	var s := str(n)
	var r := ""
	var k := 0
	for i in range(s.length() - 1, -1, -1):
		r = s[i] + r
		k += 1
		if k % 3 == 0 and i > 0:
			r = "," + r
	return r


func _dessiner_jeu() -> void:
	_texte("JOUEUR 1", 2, 1, AMBRE_CLAIR)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, AMBRE_CLAIR)
	_centre(_format(jeu.score), 12, AMBRE, 2)
	if jeu.bonus_mult > 1:
		_texte("X%d" % jeu.bonus_mult, L - 2 - _largeur("X%d" % jeu.bonus_mult), 25, Color(0.3, 0.7, 1.0))


func _dessiner_attente() -> void:
	var phase := int(temps / 3.5) % 3
	if phase == 0:
		var c := Color.from_hsv(fmod(temps * 0.15, 1.0), 0.75, 1.0)
		_centre("STELLAR", 1, c, 2)
		_centre("FORGE", 17, c.lerp(AMBRE, 0.5), 2)
	elif phase == 1:
		_centre("APPUIE SUR START", 3, AMBRE_CLAIR)
		_centre("MEILLEUR SCORE", 13, AMBRE)
		_centre(_format(jeu.meilleur_score), 23, AMBRE_CLAIR)
	else:
		_centre("ESPACE : LANCER", 5, AMBRE)
		_centre("SHIFT : BATTES", 18, AMBRE)


func _dessiner_message() -> void:
	var t := temps - debut_message
	var c := couleur_message if int(t * 8.0) % 2 == 0 else couleur_message.lightened(0.4)
	var e := 2 if _largeur(message, 2) <= L - 4 else 1
	var y := 9 if e == 2 else 12
	_centre(message, y, c, e)
	var cadre := int(t * 40.0) % 8
	for x in range(cadre, L, 8):
		image.fill_rect(Rect2i(x, 0, 4, 1), c.darkened(0.3))
		image.fill_rect(Rect2i(L - 1 - x, H - 1, 4, 1), c.darkened(0.3))
