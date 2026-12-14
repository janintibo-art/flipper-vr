extends Node

const POLICE := preload("res://scripts/police_dmd.gd")
const SHADER_DMD := preload("res://shaders/dmd.gdshader")
const L := 128
const H := 32
const AMBRE := Color(1.0, 0.45, 0.08)
const AMBRE_CLAIR := Color(1.0, 0.72, 0.3)
const DUREES := {
	"multibille": 3.2, "jackpot": 2.4, "lock": 2.2, "rampe": 1.5, "extra": 2.2, "save": 1.6,
	"bonus": 2.6, "balle": 1.6, "game_over": 3.5, "cibles": 1.6, "texte": 1.6,
}

var image: Image
var texture: ImageTexture
var materiau: ShaderMaterial
var jeu
var anim := {}
var file := []
var temps := 0.0
var dernier_rendu := -1.0
var etoiles := []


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
	for i in 40:
		etoiles.append(Vector3(randf() * L, randf() * H, randf_range(0.3, 1.0)))
	jeu.evenement.connect(_sur_evenement)


func _durees_table() -> Dictionary:
	return {}


func _anim_table(_t: float, _type: String, _texte: String, _c: Color, _valeur: int) -> bool:
	return false


func _fond_jeu() -> void:
	_champ_etoiles(6.0, 0.18)


func _sur_evenement(type: String, texte: String, couleur: Color, valeur: int) -> void:
	var a := {"type": type, "texte": texte, "couleur": couleur, "valeur": valeur, "duree": _durees_table().get(type, DUREES.get(type, 1.6))}
	var prioritaire := type in ["multibille", "jackpot", "game_over", "mode"]
	if anim.is_empty() or prioritaire:
		_lancer(a)
	elif file.size() < 3:
		file.append(a)


func _lancer(a: Dictionary) -> void:
	anim = a
	anim["debut"] = temps


func _process(delta: float) -> void:
	if image == null:
		return
	temps += delta
	if temps - dernier_rendu < 1.0 / 30.0:
		return
	dernier_rendu = temps
	image.fill(Color.BLACK)
	if not anim.is_empty() and temps - float(anim["debut"]) > float(anim["duree"]):
		anim = {}
		if not file.is_empty():
			_lancer(file.pop_front())
	if not anim.is_empty():
		_dessiner_animation(temps - float(anim["debut"]))
	elif jeu.en_jeu:
		_dessiner_jeu()
	else:
		_dessiner_attente()
	texture.update(image)


func _px(x: int, y: int, c: Color) -> void:
	if x >= 0 and x < L and y >= 0 and y < H:
		image.set_pixel(x, y, c)


func _largeur(t: String, e: int = 1) -> int:
	return maxi(0, t.length() * 6 - 1) * e


func _texte(t: String, x: int, y: int, c: Color, e: int = 1, degrade: Callable = Callable(), visibles: int = -1) -> void:
	var glyphes: Dictionary = POLICE.GLYPHES
	var vide: Array = glyphes[" "]
	var i := 0
	for car in t.to_upper():
		if visibles >= 0 and i >= visibles:
			break
		var g: Array = glyphes.get(car, vide)
		for r in g.size():
			var ligne: String = g[r]
			for col in ligne.length():
				if ligne[col] == "#":
					var px := x + (i * 6 + col) * e
					var py := y + r * e
					var cc: Color = degrade.call(px, py) if degrade.is_valid() else c
					image.fill_rect(Rect2i(px, py, e, e), cc)
		i += 1


func _centre(t: String, y: int, c: Color, e: int = 1, degrade: Callable = Callable(), visibles: int = -1) -> void:
	_texte(t, int((L - _largeur(t, e)) / 2.0), y, c, e, degrade, visibles)


func _gros_ou_petit(t: String) -> int:
	return 2 if _largeur(t, 2) <= L - 2 else 1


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


func _cercle(cx: float, cy: float, r: float, c: Color, plein: bool = false, aplati: float = 1.0) -> void:
	if plein:
		for y in range(int(cy - r * aplati) - 1, int(cy + r * aplati) + 2):
			for x in range(int(cx - r) - 1, int(cx + r) + 2):
				var dx := (x - cx) / r
				var dy := (y - cy) / (r * aplati)
				if dx * dx + dy * dy <= 1.0:
					_px(x, y, c)
	else:
		var n := int(maxf(16.0, r * 7.0))
		for k in n:
			var a := TAU * k / n
			_px(int(round(cx + cos(a) * r)), int(round(cy + sin(a) * r * aplati)), c)


func _ligne(x0: float, y0: float, x1: float, y1: float, c: Color) -> void:
	var n := int(maxf(absf(x1 - x0), absf(y1 - y0))) + 1
	for k in n + 1:
		var t := float(k) / n
		_px(int(round(lerpf(x0, x1, t))), int(round(lerpf(y0, y1, t))), c)


func _bille(cx: float, cy: float, r: float = 3.0) -> void:
	_cercle(cx, cy, r, Color(0.55, 0.55, 0.6), true)
	_px(int(cx - r * 0.4), int(cy - r * 0.4), Color(1, 1, 1))
	_px(int(cx - r * 0.4) + 1, int(cy - r * 0.4), Color(0.9, 0.9, 0.95))


func _champ_etoiles(vitesse: float, intensite: float) -> void:
	for e in etoiles:
		var x := fposmod(e.x - temps * vitesse * e.z, L)
		var v: float = e.z * intensite
		_px(int(x), int(e.y), Color(v, v * 0.85, v * 0.7))


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("JOUEUR 1", 2, 1, AMBRE_CLAIR)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, AMBRE_CLAIR)
	_centre(_format(jeu.score), 11, AMBRE, 2)
	if jeu.multibille:
		var c := Color.from_hsv(fmod(temps * 0.5, 1.0), 0.7, 1.0)
		_centre("MULTIBILLE", 26, c)
	else:
		if jeu.bonus_mult > 1:
			_texte("X%d" % jeu.bonus_mult, 2, 26, Color(0.3, 0.7, 1.0))
		for k in jeu.locks:
			_bille(L - 6 - k * 9, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save:
			if int(temps * 4.0) % 2 == 0:
				_centre("BALL SAVE", 26, Color(0.3, 1.0, 0.5))


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 4
	var t := fmod(temps, 4.0)
	if scene == 0:
		_champ_etoiles(14.0, 0.5)
		var brillance := fmod(t * 50.0, L + 60.0) - 30.0
		var degrade := func(px: int, py: int) -> Color:
			var d := absf(px + py * 0.6 - brillance)
			var base := AMBRE.lerp(Color(1.0, 0.2, 0.5), float(py) / H)
			return base.lerp(Color.WHITE, clampf(1.0 - d / 10.0, 0.0, 1.0))
		_centre("STELLAR", 1, AMBRE, 2, degrade)
		_centre("FORGE", 17, AMBRE, 2, degrade)
	elif scene == 1:
		_champ_etoiles(3.0, 0.4)
		var cx := 34.0
		for y in range(4, 29):
			for x in range(int(cx - 12), int(cx + 13)):
				var dx := (x - cx) / 12.0
				var dy := (y - 16.0) / 12.0
				if dx * dx + dy * dy <= 1.0:
					var bande := sin(dy * 9.0 + sin(dx * 3.0 + temps * 1.5) * 0.8)
					var lum := clampf(0.35 - dx * 0.5 - dy * 0.3, 0.1, 1.0)
					_px(x, y, Color(1.0, 0.45 + bande * 0.15, 0.1).darkened(1.0 - lum))
		for k in 90:
			var a := TAU * k / 90.0
			var px := cx + cos(a) * 21.0
			var py := 16.0 + sin(a) * 4.0
			if sin(a) > 0.0 or absf(px - cx) > 12.0:
				_px(int(px), int(py), AMBRE_CLAIR)
		_texte("STELLAR", 66, 6, AMBRE_CLAIR)
		_texte("FORGE", 72, 18, AMBRE)
	elif scene == 2:
		_centre("APPUIE SUR START", 3, AMBRE_CLAIR if int(temps * 2.0) % 2 == 0 else AMBRE)
		_centre("MEILLEUR SCORE", 13, AMBRE)
		_centre(_format(jeu.meilleur_score), 23, AMBRE_CLAIR)
	else:
		var message := "SHIFT : BATTES     ESPACE : LANCER     ENTREE : START     2 TROUS LOCK = MULTIBILLE     "
		var x := L - int(fmod(temps - 12.0, 4.0) * 60.0)
		_texte(message, x, 12, AMBRE, 1)


func _dessiner_animation(t: float) -> void:
	var type: String = anim["type"]
	var texte: String = anim["texte"]
	var c: Color = anim["couleur"]
	var valeur: int = anim["valeur"]
	var duree: float = anim["duree"]
	match type:
		"multibille":
			_anim_multibille(t, c)
		"jackpot":
			_anim_jackpot(t, texte, c, valeur)
		"lock":
			_anim_lock(t, texte, c)
		"rampe":
			_anim_rampe(t, c, valeur)
		"extra":
			_anim_eclat(t, "EXTRA", "BALL", c)
		"save":
			_anim_save(t, c)
		"bonus":
			_anim_bonus(t, c, valeur)
		"balle":
			_anim_balle(t, texte, c)
		"game_over":
			_anim_game_over(t, c, valeur, duree)
		"cibles":
			_anim_cibles(t, texte, c)
		_:
			if not _anim_table(t, type, texte, c, valeur):
				_anim_texte(t, texte, c)


func _anim_texte(t: float, texte: String, c: Color) -> void:
	var cc := c if int(t * 8.0) % 2 == 0 else c.lightened(0.4)
	var e := _gros_ou_petit(texte)
	_centre(texte, 9 if e == 2 else 12, cc, e)
	var cadre := int(t * 40.0) % 8
	for x in range(cadre, L, 8):
		image.fill_rect(Rect2i(x, 0, 4, 1), cc.darkened(0.3))
		image.fill_rect(Rect2i(L - 1 - x, H - 1, 4, 1), cc.darkened(0.3))


func _anim_multibille(t: float, c: Color) -> void:
	if t < 0.9:
		for k in 4:
			var r := fmod(t * 90.0 + k * 22.0, 90.0)
			_cercle(64, 16, r, Color.from_hsv(fmod(k * 0.2 + t, 1.0), 0.8, 1.0 - r / 90.0), false, 0.35)
		return
	var tt := t - 0.9
	var lettres := int(tt * 18.0)
	var degrade := func(px: int, py: int) -> Color:
		return Color.from_hsv(fmod(px / 128.0 + temps * 0.8, 1.0), 0.75, 1.0)
	_centre("MULTIBILLE", 3, c, 2, degrade, lettres)
	if tt > 0.6:
		for k in 3:
			var x := fposmod(tt * 70.0 + k * 42.0, L + 10.0) - 5.0
			var y := 26.0 - absf(sin(tt * 7.0 + k * 1.3)) * 6.0
			_bille(x, y)


func _anim_jackpot(t: float, texte: String, c: Color, valeur: int) -> void:
	if t < 0.25:
		if int(t * 24.0) % 2 == 0:
			image.fill(c.lightened(0.5))
		return
	for k in 25:
		var x := int(hash(k * 7919 + int(t * 12.0)) % L)
		var y := int(hash(k * 104729 + int(t * 12.0)) % H)
		_px(absi(x), absi(y), Color(1, 1, 0.8) * randf_range(0.3, 1.0))
	var e := _gros_ou_petit(texte)
	var cc := c if int(t * 10.0) % 2 == 0 else Color.WHITE
	if t < 0.5:
		_centre(texte, 12, cc, 1)
	else:
		_centre(texte, 2 if e == 2 else 6, cc, e)
		_centre(_format(valeur), 22, AMBRE_CLAIR)


func _anim_lock(t: float, texte: String, c: Color) -> void:
	_centre("BILLE BLOQUEE", 2, AMBRE_CLAIR)
	var trou_x := 104.0
	_cercle(trou_x, 22, 5, c, false, 0.5)
	if t < 1.0:
		var x := lerpf(10.0, trou_x, minf(1.0, t / 0.9))
		_bille(x, 21.0 - sin(t * 18.0) * 2.0 * (1.0 - t))
		_texte("LOCK", 8, 18, c.darkened(0.5))
	else:
		_cercle(trou_x, 22, 5, c.lightened(0.3), true, 0.5)
		if int(t * 6.0) % 2 == 0:
			_texte(texte, 8, 15, c, 2)


func _anim_rampe(t: float, c: Color, valeur: int) -> void:
	for cote in [10, 110]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 40.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre("RAMPE", 4, c, 2)
	if valeur > 0:
		_centre("%d / 4 EXTRA BALL" % valeur, 23, AMBRE_CLAIR)


func _anim_eclat(t: float, l1: String, l2: String, c: Color) -> void:
	for k in 16:
		var a := TAU * k / 16.0 + t * 1.5
		var r0 := 10.0
		var r1 := 80.0
		_ligne(64 + cos(a) * r0, 16 + sin(a) * r0 * 0.5, 64 + cos(a) * r1, 16 + sin(a) * r1 * 0.5, c.darkened(0.7))
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_centre(l1, 1, cc, 2)
	_centre(l2, 17, cc, 2)


func _anim_save(t: float, c: Color) -> void:
	var cc := c if int(t * 6.0) % 2 == 0 else c.darkened(0.5)
	_centre("BALL SAVE", 9, cc, 2)
	for k in 3:
		_cercle(64, 16, 30 + k * 8 + fmod(t * 20.0, 8.0), c.darkened(0.6 + k * 0.1), false, 0.5)


func _anim_bonus(t: float, c: Color, valeur: int) -> void:
	_centre("BONUS", 1, c, 2)
	var compte := int(valeur * clampf(t / 1.6, 0.0, 1.0))
	_centre(_format(compte), 20, AMBRE_CLAIR)
	if jeu.bonus_mult > 1:
		_texte("X%d" % jeu.bonus_mult, L - 14, 20, Color(0.3, 0.7, 1.0))


func _anim_balle(t: float, texte: String, c: Color) -> void:
	var x := int(lerpf(L, (L - _largeur(texte, 2)) / 2.0, clampf(t / 0.4, 0.0, 1.0)))
	_texte(texte, x, 9, c, 2)
	_champ_etoiles(40.0, 0.5)


func _anim_game_over(t: float, c: Color, valeur: int, duree: float) -> void:
	var texte := "GAME OVER"
	var x0 := int((L - _largeur(texte, 2)) / 2.0)
	for i in texte.length():
		var chute := clampf((t - i * 0.08) / 0.4, 0.0, 1.0)
		var y := int(lerpf(-16.0, 2.0, chute))
		_texte(texte[i], x0 + i * 12, y, c, 2)
	if t > 1.2:
		_centre("SCORE " + _format(valeur), 22, AMBRE_CLAIR)


func _anim_cibles(t: float, texte: String, c: Color) -> void:
	for k in 3:
		var x := 20 + k * 44
		var allume := t > 0.15 * (k + 1)
		image.fill_rect(Rect2i(x, 22, 10, 7), c if allume else c.darkened(0.8))
	_centre(texte, 2, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)
