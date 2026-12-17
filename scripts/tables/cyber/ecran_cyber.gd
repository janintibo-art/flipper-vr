extends "res://scripts/ecran_dmd.gd"

const CYAN := Color(0.1, 0.9, 1.0)
const MAGENTA := Color(1.0, 0.15, 0.75)
const JAUNE := Color(1.0, 0.85, 0.15)
const VERT := Color(0.3, 1.0, 0.45)
const VIOLET := Color(0.55, 0.3, 1.0)

var colonnes := []
var immeubles := []


func preparer(table: Node3D, j) -> void:
	super.preparer(table, j)
	for x in range(0, L, 3):
		colonnes.append(Vector3(x, randf() * H, randf_range(8.0, 22.0)))
	var x := 0
	while x < L:
		var w := randi_range(5, 11)
		immeubles.append(Vector3i(x, w, randi_range(4, 12)))
		x += w + randi_range(0, 2)


func _durees_table() -> Dictionary:
	return {"surcharge": 3.8, "overdrive": 3.6, "lettre": 1.6, "parefeu": 2.0, "verrou": 2.2, "hack": 2.8, "ice": 1.8,
		"noyau": 1.8, "fusion": 2.6, "boucle": 1.8, "reinjection": 1.6, "rampe_cyber": 1.5, "sentinelle": 1.8, "intrusion": 2.6}


func _pluie(intensite: float, vitesse: float = 1.0) -> void:
	for c in colonnes:
		var y := fposmod(c.y + temps * c.z * vitesse, H + 8.0) - 8.0
		for k in 6:
			var v := intensite * (1.0 - k / 6.0)
			_px(int(c.x), int(y) - k, Color(0.05, 0.9, 0.4) * v)


func _ville(base: int, intensite: float) -> void:
	for im in immeubles:
		var x0: int = im.x
		var w: int = im.y
		var h: int = im.z
		image.fill_rect(Rect2i(x0, base - h, w, h), VIOLET * 0.15 * intensite)
		for yy in range(base - h + 1, base, 2):
			for xx in range(x0 + 1, x0 + w - 1, 2):
				if (xx * 7 + yy * 13 + x0) % 5 == 0:
					_px(xx, yy, (CYAN if (xx + yy) % 3 else MAGENTA) * intensite * (0.5 + 0.5 * sin(temps * 2.0 + xx)))


func _glitch(force: float) -> void:
	if randf() > force:
		return
	var y := randi() % H
	var h := randi_range(1, 3)
	var dx := randi_range(-6, 6)
	var bande := image.get_region(Rect2i(0, y, L, mini(h, H - y)))
	image.blit_rect(bande, Rect2i(0, 0, L, bande.get_height()), Vector2i(dx, y))


func _degrade_neon(decalage: float = 0.0) -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.08 + temps * 3.0 + decalage)
		return CYAN.lerp(MAGENTA, t)


func _fond_jeu() -> void:
	_pluie(0.12, 0.6)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("JOUEUR 1", 2, 1, CYAN)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, CYAN)
	_centre(_format(jeu.score), 10, MAGENTA, 2, _degrade_neon())
	if jeu.overdrive():
		var reste := int(ceil(jeu.fin_overdrive - jeu.temps))
		_centre("OVERDRIVE X3  %d" % reste, 25, JAUNE if int(temps * 4.0) % 2 == 0 else JAUNE.darkened(0.5))
	elif jeu.multibille:
		_centre("SURCHARGE", 25, Color.from_hsv(fmod(temps * 0.7, 1.0), 0.7, 1.0))
		if jeu.super_pret and int(temps * 3.0) % 2 == 0:
			_texte("SUPER", L - 31, 25, JAUNE)
	else:
		for k in 6:
			var c: Color = VERT if jeu.lettres[k] else VERT.darkened(0.8)
			_texte("HACKER"[k], 2 + k * 7, 25, c)
		for k in jeu.billes_lock.size():
			_bille(L - 6 - k * 8, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_centre("SAVE", 25, VERT)
		elif jeu.chambre_ouverte and int(temps * 3.0) % 2 == 0:
			_centre("LOCK", 25, MAGENTA)
		elif jeu.bonus_mult > 1:
			_centre("X%d" % jeu.bonus_mult, 25, VIOLET)


func _visage(cx: int, cy: int, balayage: float, c: Color) -> void:
	image.fill_rect(Rect2i(cx - 9, cy - 9, 19, 20), Color(0.25, 0.27, 0.32))
	image.fill_rect(Rect2i(cx - 9, cy - 11, 19, 3), Color(0.1, 0.1, 0.14))
	image.fill_rect(Rect2i(cx - 8, cy - 3, 17, 4), Color(0.15, 0.0, 0.08))
	var x := cx - 8 + int((0.5 + 0.5 * sin(balayage)) * 13.0)
	image.fill_rect(Rect2i(x, cy - 3, 4, 4), c)
	for k in 5:
		_px(cx - 4 + k * 2, cy + 6, CYAN)
		_px(cx - 4 + k * 2, cy + 7, CYAN)
	_ligne(cx - 10, cy + 2, cx - 16, cy + 2, CYAN)
	_ligne(cx - 16, cy + 2, cx - 16, cy + 14, CYAN)
	_ligne(cx + 10, cy + 2, cx + 16, cy + 2, CYAN)
	_ligne(cx + 16, cy + 2, cx + 16, cy + 14, CYAN)


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_pluie(0.25)
		_centre("NEON", 1, CYAN, 2, _degrade_neon())
		_centre("CIRCUIT", 17, MAGENTA, 2, _degrade_neon(2.0))
		_glitch(0.25)
	elif scene == 1:
		_ville(31, 1.0)
		for k in 3:
			var x := fposmod(t * (30.0 + k * 12.0) + k * 47.0, L + 20.0) - 10.0
			var y := 6.0 + k * 5.0
			image.fill_rect(Rect2i(int(x), int(y), 6, 2), Color(0.3, 0.3, 0.4))
			_px(int(x) + 6, int(y), JAUNE)
			_px(int(x) - 1, int(y) + 1, MAGENTA)
		_texte("ZONE 7", 2, 1, MAGENTA.darkened(0.2))
	elif scene == 2:
		_pluie(0.15)
		_visage(22, 15, temps * 3.0, MAGENTA)
		_texte("IA GARDIEN", 46, 4, CYAN)
		_texte("CHAMBRE", 46, 14, MAGENTA)
		_texte("FORTE", 46, 23, MAGENTA)
	elif scene == 3:
		_ville(31, 0.5)
		_centre("APPUIE SUR START", 2, CYAN if int(temps * 2.0) % 2 == 0 else MAGENTA)
		_centre("MEILLEUR SCORE", 11, VIOLET.lightened(0.3))
		_centre(_format(jeu.meilleur_score), 20, JAUNE)
	else:
		_pluie(0.12)
		var message := "4 PARE-FEU PUIS LA CHAMBRE FORTE : 3 LOCKS = SURCHARGE 4 BILLES     I-C-E = TERMINAL     PORT = NOYAU MAGNETIQUE     H-A-C-K-E-R = OVERDRIVE X3     "
		var xm := L - int(fmod(temps - 16.0, 4.0) * 130.0)
		_texte(message, xm, 12, CYAN, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"surcharge":
			_anim_surcharge(t, c)
		"overdrive":
			_anim_overdrive(t, c)
		"lettre":
			_anim_lettre(t, c, valeur)
		"parefeu":
			_anim_parefeu(t, texte, c, valeur)
		"verrou":
			_anim_verrou(t, texte, c, valeur)
		"hack":
			_anim_hack(t, texte, c, valeur)
		"ice":
			_anim_ice(t, texte, c)
		"noyau", "fusion":
			_anim_noyau(t, texte, c, valeur, type == "fusion")
		"boucle":
			_anim_boucle(t, texte, c, valeur)
		"reinjection":
			_anim_reinjection(t, texte, c)
		"rampe_cyber":
			_anim_rampe_cyber(t, c, valeur)
		"sentinelle":
			_anim_sentinelle(t, texte, c, valeur)
		"intrusion":
			_anim_intrusion(t, texte, c, valeur)
		_:
			return false
	return true


func _eclairs(n: int, c: Color) -> void:
	for k in n:
		var x := randf() * L
		var y := 0.0
		while y < H:
			var x2 := x + randf_range(-4.0, 4.0)
			var y2 := y + randf_range(2.0, 5.0)
			_ligne(x, y, x2, y2, c)
			x = x2
			y = y2


func _anim_surcharge(t: float, c: Color) -> void:
	if t < 1.0:
		_eclairs(2 + int(t * 6.0), c if randf() > 0.3 else CYAN)
		if int(t * 14.0) % 3 == 0:
			image.fill(c * 0.2)
		return
	var tt := t - 1.0
	_pluie(0.2, 3.0)
	_centre("SURCHARGE", 2, c, 2, _degrade_neon(), int(tt * 16.0))
	if tt > 0.8:
		_centre("4 BILLES", 22, JAUNE)
		for k in 4:
			var x := fposmod(tt * 60.0 + k * 34.0, L + 10.0) - 5.0
			_bille(x, 27.0 - absf(sin(tt * 8.0 + k)) * 4.0, 2.5)
	_glitch(0.3)


func _anim_overdrive(t: float, c: Color) -> void:
	for k in 30:
		var y := (k * 7919) % H
		var x := fposmod(L - t * 300.0 - k * 37.0, L + 40.0) - 20.0
		_ligne(x, y, x + 14.0, y, (JAUNE if k % 3 == 0 else c) * 0.6)
	if t > 0.5:
		var cc := c if int(t * 8.0) % 2 == 0 else JAUNE
		_centre("OVERDRIVE", 2, cc, 2)
		_centre("POINTS X3 - 30 S", 22, JAUNE)
	_glitch(0.2)


func _anim_lettre(t: float, c: Color, valeur: int) -> void:
	var x0 := int((L - _largeur("HACKER", 2)) / 2.0)
	for k in 6:
		var allume: bool = jeu.lettres[k]
		var cc: Color = c if allume else c.darkened(0.8)
		if k == valeur:
			cc = Color.WHITE if int(t * 10.0) % 2 == 0 else c
		_texte("HACKER"[k], x0 + k * 12, 3, cc, 2)
	_centre("+15,000", 23, CYAN)


func _anim_parefeu(t: float, texte: String, c: Color, valeur: int) -> void:
	for r in 4:
		for k in 9:
			var decal := 7 if r % 2 else 0
			var x := k * 14 + decal - 3
			var chute := maxf(0.0, t - 0.2 - (k + r) * 0.04) * 60.0
			var y := 14 + r * 4 + int(chute * chute * 0.05)
			if y < H:
				image.fill_rect(Rect2i(x, y, 12, 3), c.darkened(0.3 + 0.1 * r))
	_centre(texte, 2, c if int(t * 8.0) % 2 == 0 else JAUNE)
	if t > 1.0:
		_centre("LOCK %d ALLUME" % valeur, 12, MAGENTA)


func _anim_verrou(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(70, 18, 54, 10), Color(0.05, 0.08, 0.12))
	_ligne(70, 18, 123, 18, CYAN)
	_ligne(70, 27, 123, 27, CYAN)
	for k in 3:
		var x := 116 - k * 17
		if k < valeur - 1 or (k == valeur - 1 and t > 0.7):
			_bille(x, 22.5, 3.5)
	if t < 0.7:
		var x2 := lerpf(10.0, 116.0 - (valeur - 1) * 17.0, t / 0.7)
		_bille(x2, 22.5, 3.5)
	_texte(texte, 4, 3, c, 2)
	_texte("CHAMBRE", 4, 20, CYAN)


func _anim_hack(t: float, texte: String, c: Color, valeur: int) -> void:
	var lignes := ["ICE BREAK", "ROOT ACCESS", "DECRYPT"]
	for k in 3:
		var visibles := int((t - k * 0.25) * 30.0)
		if visibles > 0:
			_texte(">" + lignes[k], 2, 1 + k * 7, VERT.darkened(0.4), 1, Callable(), visibles)
	if t > 1.0:
		image.fill_rect(Rect2i(0, 21, L, 11), Color.BLACK)
		var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
		_texte(texte, 2, 23, cc)
		var v := _format(valeur)
		_texte(v, L - 2 - _largeur(v), 23, CYAN)
	if int(temps * 4.0) % 2 == 0:
		image.fill_rect(Rect2i(L - 6, 1, 4, 7), VERT)


func _anim_ice(t: float, texte: String, c: Color) -> void:
	for k in 3:
		var x := 18 + k * 40
		var eclat := clampf((t - 0.2 * k) * 3.0, 0.0, 1.0)
		if eclat < 1.0:
			image.fill_rect(Rect2i(x - 8, 18, 16, 12), CYAN.darkened(0.4))
			_texte("ICE"[k], x - 2, 21, Color.WHITE)
		else:
			for j in 8:
				var a := j * 0.8 + k
				var r := (t - 0.2 * k) * 20.0
				_px(int(x + cos(a) * r), int(24 + sin(a) * r * 0.5), CYAN)
	_centre(texte, 2, c, 2 if _largeur(texte, 2) <= L - 2 else 1)
	if t > 1.0:
		image.fill_rect(Rect2i(0, 17, L, 15), Color.BLACK)
		_centre("TERMINAL PRET", 21, VERT)


func _anim_noyau(t: float, texte: String, c: Color, valeur: int, fusion: bool) -> void:
	var cx := 18.0
	var cy := 16.0
	for k in 3:
		var r := 4.0 + k * 4.0 + sin(t * 8.0 + k) * 1.0
		_cercle(cx, cy, r, (c if k % 2 == 0 else CYAN).darkened(0.2 * k), false, 0.85)
	_cercle(cx, cy, 2.5, Color.WHITE, true)
	if fusion and t < 0.6 and int(t * 16.0) % 2 == 0:
		image.fill(c * 0.35)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_texte(texte, 40, 4, cc, 2 if _largeur(texte, 2) <= L - 42 else 1)
	if fusion:
		_texte("+1 BILLE", 40, 22, JAUNE)
	elif valeur > 0:
		_texte("FUSION DANS %d" % valeur, 40, 22, CYAN)
	else:
		_texte("VISE LE NOYAU", 40, 22, CYAN)


func _anim_boucle(t: float, texte: String, c: Color, valeur: int) -> void:
	var n := int(t * 90.0)
	for k in mini(n, 120):
		var a := k * 0.0524 - PI * 0.5
		_px(int(64 + cos(a) * 58.0), int(16 + sin(a) * 13.0), Color.from_hsv(fmod(k / 120.0 + temps, 1.0), 0.7, 1.0))
	_centre(texte, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
	_centre(_format(valeur), 16, JAUNE)


func _anim_reinjection(t: float, texte: String, c: Color) -> void:
	var y := lerpf(28.0, -4.0, clampf(t / 1.0, 0.0, 1.0))
	for k in 6:
		_ligne(112, y + 4 + k * 2, 112, y + 5 + k * 2, c.darkened(k * 0.15))
	_bille(112, y, 3.0)
	_texte(texte, 4, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
	_texte("RETOUR AU LANCEUR", 4, 18, CYAN.darkened(0.2))


func _anim_rampe_cyber(t: float, c: Color, valeur: int) -> void:
	for cote in [10, 117]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 40.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre("RAMPE", 3, c, 2)
	if valeur > 0:
		_centre("%d / 8 EXTRA BALL" % valeur, 23, CYAN)


func _robot(cx: float, cy: float, c: Color, casse: bool) -> void:
	image.fill_rect(Rect2i(int(cx) - 9, int(cy) - 6, 18, 10), Color(0.35, 0.37, 0.42))
	image.fill_rect(Rect2i(int(cx) - 7, int(cy) - 3, 14, 3), c)
	image.fill_rect(Rect2i(int(cx) - 11, int(cy) + 4, 22, 3), Color(0.15, 0.15, 0.18))
	if casse:
		_ligne(cx - 8, cy - 6, cx + 2, cy + 3, Color.BLACK)
		for k in 6:
			_px(int(cx + randf_range(-10, 10)), int(cy - 8 - randf() * 6), JAUNE)
	else:
		_px(int(cx), int(cy) - 8, MAGENTA)
		_px(int(cx), int(cy) - 7, MAGENTA)


func _anim_sentinelle(t: float, texte: String, c: Color, valeur: int) -> void:
	var casse := valeur == 0
	var x := 22.0 + (sin(t * 5.0) * 10.0 if not casse else 0.0)
	_robot(x, 18.0 + (minf(t, 0.6) * 12.0 if casse else 0.0), Color(1.0, 0.1, 0.15) if not casse else Color(0.2, 0.2, 0.2), casse)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_texte(texte, 46, 4, cc)
	if casse:
		_texte("PARE-FEU OUVERT", 46, 20, JAUNE)
	else:
		for k in 3:
			var r := Rect2i(46 + k * 12, 20, 9, 7)
			image.fill_rect(r, c if k < valeur else c.darkened(0.8))


func _anim_intrusion(t: float, texte: String, c: Color, valeur: int) -> void:
	for col in colonnes:
		var y := fmod(col.y + t * col.z * 3.0, float(H))
		_px(int(col.x), int(y), VERT * 0.8)
		_px(int(col.x), int(y) - 1, VERT * 0.4)
	if t > 0.5:
		var cc := c if int(t * 10.0) % 2 == 0 else Color.WHITE
		_centre(texte, 3, cc, 2)
	if t > 1.2:
		_centre(_format(valeur), 22, JAUNE)
