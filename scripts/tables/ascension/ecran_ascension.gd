extends "res://scripts/ecran_dmd.gd"

const OR := Color(1.0, 0.75, 0.22)
const OR_CLAIR := Color(1.0, 0.9, 0.55)
const PIERRE := Color(0.42, 0.4, 0.38)
const PIERRE_CLAIRE := Color(0.62, 0.6, 0.56)
const FEU := Color(1.0, 0.35, 0.08)
const EAU := Color(0.25, 0.6, 1.0)
const RUNE := Color(0.4, 0.85, 1.0)
const ROUGE := Color(0.85, 0.12, 0.1)


func _durees_table() -> Dictionary:
	return {"etage": 2.0, "banniere": 2.6, "plouf": 1.4, "rune": 0.8, "victoire": 6.5, "objectif": 1.2, "ouvert": 2.2, "montee": 1.8}


func _chateau(cx: float, base: float, c: Color) -> void:
	var tours := [[-22.0, 14.0, 5.0], [-9.0, 20.0, 6.0], [9.0, 20.0, 6.0], [22.0, 14.0, 5.0]]
	image.fill_rect(Rect2i(int(cx - 22), int(base - 9), 44, 9), c.darkened(0.25))
	for k in 11:
		if k % 2 == 0:
			image.fill_rect(Rect2i(int(cx - 22 + k * 4), int(base - 11), 3, 2), c.darkened(0.25))
	for t in tours:
		var x: float = cx + float(t[0])
		var h: float = t[1]
		var l: float = t[2]
		image.fill_rect(Rect2i(int(x - l / 2), int(base - h), int(l), int(h)), c)
		for y in range(int(l / 2.0 + 1)):
			_ligne(x - l / 2 + y, base - h - y, x + l / 2 - y, base - h - y, ROUGE.darkened(0.2))
		_px(int(x), int(base - h * 0.6), OR_CLAIR if int(temps * 3.0 + x) % 4 != 0 else OR)
	image.fill_rect(Rect2i(int(cx - 3), int(base - 6), 6, 6), Color(0.08, 0.05, 0.03))
	var drapeau := sin(temps * 6.0)
	_ligne(cx - 9, base - 24, cx - 9, base - 29, PIERRE_CLAIRE)
	for k in 4:
		_px(int(cx - 8 + k), int(base - 29 + drapeau * k * 0.3), OR)
		_px(int(cx - 8 + k), int(base - 28 + drapeau * k * 0.3), OR)


func _flammes(x0: int, base: int, largeur: int, hauteur: float) -> void:
	for x in range(x0, x0 + largeur):
		var h := hauteur * (0.6 + 0.4 * sin(x * 1.7 + temps * 13.0) * sin(x * 0.6 - temps * 7.0))
		for y in int(maxf(0.0, h)):
			var t := float(y) / maxf(1.0, h)
			_px(x, base - y, FEU.lerp(Color(1.0, 0.9, 0.3), 1.0 - t).darkened(t * 0.5))


func _barre_progression(y: int) -> void:
	var n: int = jeu.N_ST
	var x0 := 22
	var l := 5
	for s in n:
		var x := x0 + s * (l + 1)
		var c := PIERRE.darkened(0.4)
		if s <= jeu.station_max:
			c = PIERRE_CLAIRE
		if s in jeu.BANNIERES:
			c = OR if s <= jeu.reprise else OR.darkened(0.6)
		if s == jeu.station_vue:
			c = OR_CLAIR if int(temps * 4.0) % 2 == 0 else Color.WHITE
		image.fill_rect(Rect2i(x, y, l, 3), c)
	var xc := x0 + n * (l + 1)
	for p in [[1, 2], [2, 0], [2, 1], [2, 2], [3, 2], [4, 0], [4, 1], [4, 2], [5, 2]]:
		_px(xc + p[0], y + p[1], OR)


func _fond_jeu() -> void:
	for x in range(0, L, 16):
		var o := (x / 16) % 2 * 4
		for y in range(o, H, 8):
			_px(x, y, PIERRE.darkened(0.82))


func _dessiner_jeu() -> void:
	_fond_jeu()
	var etage := "ETAGE %d/%d" % [jeu.station_vue + 1, jeu.N_ST]
	_texte(etage, 2, 1, OR_CLAIR)
	var b := "BALLE %d" % mini(jeu.balle, jeu.NB_BILLES)
	_texte(b, L - 2 - _largeur(b), 1, OR_CLAIR)
	if fmod(temps, 6.0) < 3.6:
		_centre(_format(jeu.score), 9, OR, 2)
	else:
		var obj: String = jeu.objectif()
		var e := 2 if _largeur(obj, 2) <= L - 2 else 1
		_centre(obj, 9 if e == 2 else 13, OR_CLAIR if int(temps * 3.0) % 2 == 0 else OR, e)
	var metres := "%dM" % int(round(jeu.station_max * jeu.PAS))
	if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
		metres = "SAVE"
	_texte(metres, 0, 25, Color(0.3, 1.0, 0.5) if metres == "SAVE" else PIERRE_CLAIRE)
	_barre_progression(27)
	if jeu.chrono_actif:
		var c := int(jeu.chrono)
		var tc := "%d:%02d" % [c / 60, c % 60]
		_texte(tc, L - _largeur(tc), 19, PIERRE_CLAIRE.darkened(0.3))


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_chateau(26.0, 31.0, PIERRE)
		var brillance := fmod(t * 50.0, L + 60.0) - 30.0
		var degrade := func(px: int, py: int) -> Color:
			var d := absf(px + py * 0.6 - brillance)
			var base := OR_CLAIR.lerp(Color(0.85, 0.45, 0.1), float(py) / H)
			return base.lerp(Color.WHITE, clampf(1.0 - d / 10.0, 0.0, 1.0))
		_texte("LA", 84, 2, OR, 1, degrade)
		_texte("CITADELLE", 62, 12, OR, 1, degrade)
		_texte("100 M", 80, 23, PIERRE_CLAIRE)
	elif scene == 1:
		var montee := clampf(t / 3.0, 0.0, 1.0)
		for k in 6:
			var y := int(fposmod(k * 6.0 + temps * 8.0, 36.0)) - 4
			image.fill_rect(Rect2i(4, y, 14, 1), PIERRE.darkened(0.5))
			image.fill_rect(Rect2i(L - 18, y, 14, 1), PIERRE.darkened(0.5))
		_bille(11.0, lerpf(28.0, 4.0, montee), 2.5)
		_centre("GRAVIS", 2, OR, 2)
		_centre("LES 16 ETAGES", 21, OR_CLAIR)
	elif scene == 2:
		_flammes(0, 31, L, 9.0 + 4.0 * sin(t * 2.0))
		_centre("REVEILLE", 1, FEU.lightened(0.3))
		_centre("LE DRAGON", 10, FEU, 2)
	elif scene == 3:
		_centre("APPUIE SUR START", 3, OR_CLAIR if int(temps * 2.0) % 2 == 0 else OR)
		_centre("MEILLEUR SCORE", 13, OR)
		_centre(_format(jeu.meilleur_score), 23, OR_CLAIR)
	else:
		var message := "VISE LA RAMPE POUR MONTER     OUVRE LA RAMPE : TONNEAUX, ECUS, CACHOT, DRAGON...     BANNIERES AUX ETAGES 5, 9 ET 13     LA BILLE SUR LE TRONE : VICTOIRE     "
		var x := L - int(t * 150.0)
		_texte(message, x, 12, OR, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"etage":
			_anim_etage(t, texte, c, valeur)
		"banniere":
			_anim_banniere(t, texte, c, valeur)
		"plouf":
			_anim_plouf(t, c)
		"rune":
			_anim_rune(t)
		"montee":
			_anim_montee(t, texte, c, valeur)
		"victoire":
			_anim_victoire(t, valeur)
		_:
			return false
	return true


func _anim_etage(t: float, texte: String, c: Color, valeur: int) -> void:
	var decal := int(clampf(1.0 - t / 0.35, 0.0, 1.0) * 32.0)
	for k in 5:
		var y := 31 - k * 7 + decal
		image.fill_rect(Rect2i(2 + k * 2, y, 8, 2), PIERRE)
		image.fill_rect(Rect2i(L - 10 - k * 2, y, 8, 2), PIERRE)
	var e := 2 if _largeur(texte, 2) <= L - 30 else 1
	var cc := c if int(t * 6.0) % 2 == 0 else c.lightened(0.4)
	_centre(texte, (3 if e == 2 else 6) - decal, cc, e)
	_centre("%d M" % int(round(valeur * jeu.PAS)), 23, OR_CLAIR)


func _anim_banniere(t: float, texte: String, c: Color, valeur: int) -> void:
	var x := 6
	_ligne(x, 1, x, 31, PIERRE_CLAIRE)
	for y in range(3, 22):
		var l := 18 - maxi(0, y - 15) * 3
		for dx in maxi(0, l):
			var yy := y + int(sin(dx * 0.5 + t * 8.0) * 1.2 * dx / 18.0)
			_px(x + 1 + dx, yy, ROUGE if (dx + y) % 7 != 0 else ROUGE.lightened(0.3))
	_cercle(x + 10, 10 + sin(t * 8.0) * 0.6, 3, OR, true)
	var cc := c if int(t * 6.0) % 2 == 0 else Color.WHITE
	var zone := L - 28
	var e := 2 if _largeur(texte, 2) <= zone else 1
	_texte(texte, 28 + int((zone - _largeur(texte, e)) / 2.0), 3, cc, e)
	var bas := "REPRISE ETAGE %d" % (valeur + 1) if texte == "BANNIERE" else "ETAGE %d" % (valeur + 1)
	_texte(bas, 28 + int((zone - _largeur(bas)) / 2.0), 23, OR_CLAIR)


func _anim_plouf(t: float, c: Color) -> void:
	for x in L:
		var h := 24.0 + sin(x * 0.2 + temps * 3.0)
		for y in range(int(h), H):
			if (x + y) % 2 == 0:
				_px(x, y, EAU.darkened(0.5 + float(y - h) / 16.0))
	for k in 10:
		var a := PI + PI * (k + 0.5) / 10.0
		var r := t * 40.0
		var px := 64.0 + cos(a) * r
		var py := 24.0 + sin(a) * r * 0.8 + t * t * 30.0
		_cercle(px, py, 1.2, EAU.lightened(0.4), true)
	_centre("PLOUF !", 3, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)


func _anim_rune(t: float) -> void:
	for k in 3:
		var r := fmod(t * 60.0 + k * 14.0, 44.0)
		_cercle(64, 16, r, RUNE.darkened(r / 44.0), false, 0.45)
	_ligne(64, 4, 64, 28, RUNE)
	_ligne(64, 4, 58, 10, RUNE)
	_ligne(64, 4, 70, 10, RUNE)
	_texte("ELAN", 8, 12, RUNE)
	_texte("ELAN", L - 31, 12, RUNE)


func _anim_victoire(t: float, valeur: int) -> void:
	if t < 0.3:
		if int(t * 20.0) % 2 == 0:
			image.fill(OR_CLAIR)
		return
	for k in 30:
		var x := absi(hash(k * 7919)) % L
		var v := fmod(t * 25.0 + absi(hash(k * 31)) % 40, 40.0)
		_px(x, int(v) - 4, Color.from_hsv(fmod(k * 0.13, 1.0), 0.6, 1.0))
	var degrade := func(px: int, _py: int) -> Color:
		return OR_CLAIR.lerp(Color.WHITE, 0.5 + 0.5 * sin(px * 0.2 - temps * 8.0))
	if t < 3.2:
		_centre("VICTOIRE", 2, OR, 2, degrade, int((t - 0.3) * 14.0))
		if t > 1.4:
			_centre("LE TRONE EST A TOI", 22, OR_CLAIR)
	else:
		_centre("BONUS", 2, OR, 2)
		var compte := int(valeur * clampf((t - 3.2) / 1.5, 0.0, 1.0))
		_centre(_format(compte), 22, OR_CLAIR)


func _anim_montee(t: float, texte: String, c: Color, valeur: int) -> void:
	for cote in [10, 118]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 45.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre(texte, 3, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)
	if valeur < 16:
		_centre("ETAGE %d" % (valeur + 1), 23, OR_CLAIR)
