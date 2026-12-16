extends "res://scripts/ecran_dmd.gd"

const OR := Color(1.0, 0.75, 0.15)
const OR_PALE := Color(1.0, 0.88, 0.55)
const JADE := Color(0.3, 0.9, 0.8)
const TERRE := Color(0.85, 0.35, 0.12)
const ROUGE := Color(1.0, 0.2, 0.1)
const BLANC := Color(1.0, 0.95, 0.88)
const VERT := Color(0.35, 0.8, 0.3)
const PIERRE := Color(0.45, 0.42, 0.36)

var nuages := []
var maisons := []


func preparer(table: Node3D, j) -> void:
	super.preparer(table, j)
	for k in 8:
		nuages.append(Vector3(randf() * L, randf_range(2.0, 12.0), randf_range(1.5, 4.0)))
	var x := 6
	while x < 70:
		var w := randi_range(5, 8)
		maisons.append(Vector2i(x, w))
		x += w + randi_range(1, 4)


func _durees_table() -> Dictionary:
	return {"cite_or": 3.8, "condor": 3.6, "lettre": 1.6, "idoles": 2.0, "verrou": 2.2, "offrande": 2.8, "oro": 1.8,
		"inti": 1.8, "eclipse": 2.6, "boucle": 1.8, "reinjection": 1.6, "rampe_inca": 1.5, "combo": 1.2, "chemin": 2.4}


func _degrade_or(decalage: float = 0.0) -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.08 + temps * 3.0 + decalage)
		return OR.lerp(TERRE, t * 0.6)


func _soleil(cx: float, cy: float, r: float, c: Color, rayons: bool = true) -> void:
	if rayons:
		for k in 12:
			var a := k * TAU / 12.0 + temps * 0.6
			var l := r + 3.0 + (2.0 if k % 2 == 0 else 0.0)
			_ligne(cx + cos(a) * (r + 1.0), cy + sin(a) * (r + 1.0), cx + cos(a) * l, cy + sin(a) * l, c.darkened(0.2))
	_cercle(cx, cy, r, c, true)
	_px(int(cx - r * 0.4), int(cy - r * 0.2), Color.BLACK)
	_px(int(cx + r * 0.4), int(cy - r * 0.2), Color.BLACK)
	_ligne(cx - r * 0.35, cy + r * 0.45, cx + r * 0.35, cy + r * 0.45, Color.BLACK)


func _montagne(base: int, intensite: float) -> void:
	for k in nuages:
		var x := fposmod(k.x - temps * k.z, L + 20.0) - 10.0
		image.fill_rect(Rect2i(int(x), int(k.y), 8, 2), BLANC * 0.35 * intensite)
	var pic := [[60, 6], [70, 3], [76, 4], [86, 14], [100, base]]
	var prev := Vector2(44, base)
	for p in pic:
		_ligne(prev.x, prev.y, p[0], p[1], VERT * intensite)
		prev = Vector2(p[0], p[1])
	for x in range(46, 100):
		var y0 := _hauteur_pic(x)
		for y in range(y0 + 1, base):
			_px(x, y, VERT.darkened(0.6) * intensite)
	for k in 5:
		var y := base - 2 - k * 3
		_ligne(4 + k * 4, y, 56, y, Color(0.5, 0.65, 0.35) * intensite)
	for m in maisons:
		image.fill_rect(Rect2i(m.x, base - 17, m.y - 1, 3), PIERRE * intensite)
		_px(m.x + m.y / 2, base - 18, TERRE * intensite)
	image.fill_rect(Rect2i(0, base, L, H - base), Color(0.08, 0.05, 0.02) * intensite)


func _hauteur_pic(x: int) -> int:
	if x < 60:
		return int(lerpf(28.0, 6.0, (x - 44) / 16.0))
	if x < 70:
		return int(lerpf(6.0, 3.0, (x - 60) / 10.0))
	if x < 76:
		return int(lerpf(3.0, 4.0, (x - 70) / 6.0))
	if x < 86:
		return int(lerpf(4.0, 14.0, (x - 76) / 10.0))
	return int(lerpf(14.0, 28.0, (x - 86) / 14.0))


func _condor(cx: float, cy: float, battement: float, c: Color) -> void:
	var b := battement * 4.0
	_ligne(cx, cy, cx - 6, cy - b, c)
	_ligne(cx - 6, cy - b, cx - 13, cy - b * 0.4 + 1, c)
	_ligne(cx, cy, cx + 6, cy - b, c)
	_ligne(cx + 6, cy - b, cx + 13, cy - b * 0.4 + 1, c)
	_px(int(cx), int(cy) - 1, BLANC)
	_px(int(cx), int(cy) + 1, c)


func _motif_andin(y: int, c: Color) -> void:
	for x in range(0, L, 8):
		var d := int(fposmod(x + temps * 12.0, 8.0))
		_ligne(x, y + 2, x + 2, y + 2, c)
		_ligne(x + 2, y + 2, x + 2, y, c)
		_ligne(x + 2, y, x + 5, y, c)
		_ligne(x + 5, y, x + 5, y + 2, c)
		_ligne(x + 5, y + 2, x + 8, y + 2, c)
		_px(x + d, y + 4, c.darkened(0.5))


func _fond_jeu() -> void:
	for k in nuages:
		var x := fposmod(k.x - temps * k.z * 0.5, L + 20.0) - 10.0
		image.fill_rect(Rect2i(int(x), int(k.y) + 8, 6, 1), OR * 0.08)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("JOUEUR 1", 2, 1, OR_PALE)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, OR_PALE)
	_centre(_format(jeu.score), 10, OR, 2, _degrade_or())
	if jeu.overdrive():
		var reste := int(ceil(jeu.fin_overdrive - jeu.temps))
		_centre("CONDOR X3  %d" % reste, 25, JADE if int(temps * 4.0) % 2 == 0 else JADE.darkened(0.5))
	elif jeu.multibille:
		_centre("CITE D'OR", 25, Color.from_hsv(0.08 + 0.05 * sin(temps * 3.0), 0.8, 1.0))
		if jeu.super_pret and int(temps * 3.0) % 2 == 0:
			_texte("SUPER", L - 31, 25, OR)
	else:
		for k in 6:
			var c: Color = JADE if jeu.lettres[k] else JADE.darkened(0.8)
			_texte("CONDOR"[k], 2 + k * 7, 25, c)
		for k in jeu.billes_lock.size():
			_bille(L - 6 - k * 8, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_centre("SAVE", 25, VERT)
		elif jeu.combo_actif():
			_centre("CHASQUI %d" % jeu.combo, 25, OR)
		elif jeu.temps < jeu.fin_pont:
			_centre("LE PONT !", 25, OR if int(temps * 6.0) % 2 == 0 else TERRE)
		elif jeu.chambre_ouverte and int(temps * 3.0) % 2 == 0:
			_centre("CITE PERDUE", 25, ROUGE)
		elif jeu.bonus_mult > 1:
			_centre("X%d" % jeu.bonus_mult, 25, OR)


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_motif_andin(27, TERRE * 0.6)
		_centre("MACHU", 1, OR, 2, _degrade_or())
		_centre("PICCHU", 14, OR, 2, _degrade_or(2.0))
	elif scene == 1:
		_montagne(29, 1.0)
		_soleil(112, 8, 4, OR)
		_texte("LA CITE", 2, 1, OR_PALE)
		_texte("PERDUE", 2, 9, OR_PALE)
	elif scene == 2:
		_montagne(29, 0.35)
		_condor(fposmod(temps * 30.0, L + 30.0) - 15.0, 10.0 + sin(temps) * 3.0, sin(temps * 6.0), Color(0.12, 0.1, 0.1).lightened(0.4))
		_centre("LE CHEMIN DE L'INCA", 22, OR)
	elif scene == 3:
		_motif_andin(28, TERRE * 0.5)
		_centre("APPUIE SUR START", 2, OR if int(temps * 2.0) % 2 == 0 else JADE)
		_centre("MEILLEUR SCORE", 11, OR_PALE)
		_centre(_format(jeu.meilleur_score), 19, OR)
	else:
		_motif_andin(2, TERRE * 0.4)
		var message := "LA GRANDE RAMPE A GAUCHE = CHEMIN DE L'INCA     4 IDOLES PUIS LA CITE PERDUE : 3 LOCKS = CITE D'OR 4 BILLES     O-R-O = OFFRANDE AU TEMPLE     PUMA = DISQUE D'INTI     C-O-N-D-O-R = VOL DU CONDOR X3     "
		var xm := L - int(fmod(temps - 16.0, 4.0) * 170.0)
		_texte(message, xm, 14, OR_PALE, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"cite_or":
			_anim_cite_or(t, c)
		"condor":
			_anim_condor(t, c)
		"lettre":
			_anim_lettre(t, c, valeur)
		"idoles":
			_anim_idoles(t, texte, c, valeur)
		"verrou":
			_anim_verrou(t, texte, c, valeur)
		"offrande":
			_anim_offrande(t, texte, c, valeur)
		"oro":
			_anim_oro(t, texte, c)
		"inti", "eclipse":
			_anim_inti(t, texte, c, valeur, type == "eclipse")
		"boucle":
			_anim_boucle(t, texte, c, valeur)
		"reinjection":
			_anim_reinjection(t, texte, c)
		"rampe_inca":
			_anim_rampe_inca(t, c, valeur)
		"combo":
			_anim_combo(t, texte, c, valeur)
		"chemin":
			_anim_chemin(t, texte, c, valeur)
		_:
			return false
	return true


func _anim_cite_or(t: float, c: Color) -> void:
	if t < 1.2:
		_montagne(30, 0.6)
		var ouvre := clampf(t / 1.0, 0.0, 1.0)
		image.fill_rect(Rect2i(48, 10, 32, 20), PIERRE.darkened(0.3))
		image.fill_rect(Rect2i(64 - int(ouvre * 10.0), 14, int(ouvre * 20.0), 16), OR * (0.5 + 0.5 * sin(t * 20.0)))
		return
	var tt := t - 1.2
	_soleil(64, 16, 6.0 + sin(tt * 6.0), OR)
	_centre("CITE D'OR", 1, c, 2, _degrade_or(), int(tt * 16.0))
	if tt > 0.8:
		_centre("4 BILLES", 23, OR_PALE)
		for k in 4:
			var x := fposmod(tt * 60.0 + k * 34.0, L + 10.0) - 5.0
			_bille(x, 29.0 - absf(sin(tt * 8.0 + k)) * 2.0, 2.0)


func _anim_condor(t: float, c: Color) -> void:
	_montagne(31, 0.3)
	var x := lerpf(-15.0, L + 15.0, clampf(t / 1.6, 0.0, 1.0))
	_condor(x, 12.0, sin(t * 10.0), BLANC)
	if t < 1.0:
		return
	var cc := c if int(t * 8.0) % 2 == 0 else OR
	_centre("VOL DU CONDOR", 2, cc)
	_centre("POINTS X3 - 30 S", 22, OR)


func _anim_lettre(t: float, c: Color, valeur: int) -> void:
	_motif_andin(28, TERRE * 0.5)
	var x0 := int((L - _largeur("CONDOR", 2)) / 2.0)
	for k in 6:
		var allume: bool = jeu.lettres[k]
		var cc: Color = c if allume else c.darkened(0.8)
		if k == valeur:
			cc = Color.WHITE if int(t * 10.0) % 2 == 0 else c
		_texte("CONDOR"[k], x0 + k * 12, 3, cc, 2)
	_centre("+15,000", 19, OR)


func _idole(cx: int, cy: int, c: Color) -> void:
	image.fill_rect(Rect2i(cx - 5, cy - 6, 10, 12), c)
	image.fill_rect(Rect2i(cx - 6, cy - 9, 12, 3), JADE)
	_px(cx - 2, cy - 2, Color.BLACK)
	_px(cx + 2, cy - 2, Color.BLACK)
	_ligne(cx - 2, cy + 3, cx + 2, cy + 3, Color.BLACK)


func _anim_idoles(t: float, texte: String, c: Color, valeur: int) -> void:
	for k in 4:
		var chute := maxf(0.0, t - 0.2 - k * 0.12) * 50.0
		var y := 22 + int(chute * chute * 0.05)
		if y < H + 8:
			_idole(16 + k * 32, y, c.darkened(0.2))
	_centre(texte, 2, c if int(t * 8.0) % 2 == 0 else OR_PALE)
	if t > 1.0:
		_centre("CITE OUVERTE  LOCK %d" % valeur, 12, JADE)


func _anim_verrou(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(70, 18, 54, 10), Color(0.12, 0.08, 0.03))
	_ligne(70, 18, 123, 18, OR)
	_ligne(70, 27, 123, 27, OR)
	for k in 3:
		var x := 116 - k * 17
		if k < valeur - 1 or (k == valeur - 1 and t > 0.7):
			_bille(x, 22.5, 3.5)
	if t < 0.7:
		var x2 := lerpf(10.0, 116.0 - (valeur - 1) * 17.0, t / 0.7)
		_bille(x2, 22.5, 3.5)
	_texte(texte, 4, 3, c, 2)
	_texte("CITE PERDUE", 4, 20, OR_PALE)


func _anim_offrande(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(4, 12, 24, 18), PIERRE)
	for k in 3:
		image.fill_rect(Rect2i(7 + k * 7, 19, 4, 11), Color.BLACK)
	_soleil(16, 7, 3.5 + sin(t * 10.0) * 0.6, OR, t > 0.5)
	_texte("OFFRANDE", 34, 2, OR_PALE)
	if t > 0.8:
		var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
		_texte(texte, 34, 13, cc)
		_texte(_format(valeur), 34, 23, OR)


func _anim_oro(t: float, texte: String, c: Color) -> void:
	for k in 3:
		var x := 18 + k * 40
		var eclat := clampf((t - 0.2 * k) * 3.0, 0.0, 1.0)
		image.fill_rect(Rect2i(x - 8, 18, 16, 12), PIERRE.lerp(OR, eclat))
		_texte("ORO"[k], x - 2, 21, Color.BLACK if eclat > 0.5 else Color.WHITE)
	_centre(texte, 2, c, 2)
	if t > 1.0:
		image.fill_rect(Rect2i(0, 17, L, 15), Color.BLACK)
		_centre("TEMPLE PRET", 21, OR)


func _anim_inti(t: float, texte: String, c: Color, valeur: int, eclipse: bool) -> void:
	_soleil(18.0, 16.0, 7.0 + sin(t * 8.0), c)
	if eclipse:
		var x := lerpf(-4.0, 18.0, clampf(t / 0.8, 0.0, 1.0))
		_cercle(x, 16.0, 7.0, Color(0.05, 0.03, 0.02), true)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_texte(texte, 40, 4, cc, 2 if _largeur(texte, 2) <= L - 42 else 1)
	if eclipse:
		_texte("+1 BILLE", 40, 22, OR)
	elif valeur > 0:
		_texte("ECLIPSE DANS %d" % valeur, 40, 22, JADE)
	else:
		_texte("VISE LE DISQUE", 40, 22, JADE)


func _anim_boucle(t: float, texte: String, c: Color, valeur: int) -> void:
	var n := int(t * 90.0)
	for k in mini(n, 120):
		var a := k * 0.0524 - PI * 0.5
		_px(int(64 + cos(a) * 58.0), int(16 + sin(a) * 13.0), JADE.lerp(OR, fmod(k / 120.0 + temps, 1.0)))
	_centre(texte, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
	_centre(_format(valeur), 16, OR)


func _anim_reinjection(t: float, texte: String, c: Color) -> void:
	var y := lerpf(28.0, -4.0, clampf(t / 1.0, 0.0, 1.0))
	for k in 6:
		_ligne(112, y + 4 + k * 2, 112, y + 5 + k * 2, c.darkened(k * 0.15))
	_bille(112, y, 3.0)
	_texte(texte, 4, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)
	_texte("RETOUR AU LANCEUR", 4, 23, OR_PALE)


func _anim_rampe_inca(t: float, c: Color, valeur: int) -> void:
	for cote in [10, 117]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 40.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre("TEMPLE", 3, c, 2)
	if valeur > 0:
		_centre("%d / 8 EXTRA BALL" % valeur, 23, OR)


func _anim_combo(t: float, texte: String, c: Color, valeur: int) -> void:
	_motif_andin(28, TERRE * 0.4)
	var x := fposmod(t * 140.0, L + 10.0) - 5.0
	_bille(x, 24.0, 2.0)
	var e := 2 if t > 0.1 else 1
	var cc := c if int(t * 12.0) % 2 == 0 else Color.WHITE
	_centre(texte, 3, cc, e)
	_centre("+%s" % _format(5000 * valeur), 19, JADE)


func _anim_chemin(t: float, texte: String, c: Color, valeur: int) -> void:
	var p := clampf(t / 1.2, 0.0, 1.0)
	for k in 9:
		var y := 30 - k * 3
		image.fill_rect(Rect2i(4 + k * 4, y, 40 - k * 4, 2), PIERRE.darkened(0.2 + 0.05 * k))
	var n := int(p * 30.0)
	for k in n:
		var a := PI - k * PI / 30.0
		_px(int(64 + cos(a) * 54.0), int(30 - sin(a) * 26.0), OR)
	var a2 := PI - p * PI
	_bille(64 + cos(a2) * 54.0, 30 - sin(a2) * 26.0, 2.5)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_centre(texte, 8, cc, 1 if _largeur(texte, 2) > L - 4 else 2)
	if t > 0.9:
		_centre(_format(valeur), 22, OR)
