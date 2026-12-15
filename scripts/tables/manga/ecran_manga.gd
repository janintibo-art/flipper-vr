extends "res://scripts/ecran_dmd.gd"

const ROSE := Color(1.0, 0.4, 0.65)
const ROSE_PALE := Color(1.0, 0.7, 0.82)
const CIEL := Color(0.3, 0.65, 1.0)
const OR := Color(1.0, 0.78, 0.2)
const ROUGE := Color(1.0, 0.15, 0.12)
const BLANC := Color(1.0, 0.95, 0.9)
const VERT := Color(0.3, 0.85, 0.4)

var petales := []
var toits := []


func preparer(table: Node3D, j) -> void:
	super.preparer(table, j)
	for k in 26:
		petales.append(Vector4(randf() * L, randf() * H, randf_range(5.0, 12.0), randf() * TAU))
	var x := 0
	while x < L:
		var w := randi_range(10, 18)
		toits.append(Vector3i(x, w, randi_range(1, 3)))
		x += w + randi_range(2, 8)


func _durees_table() -> Dictionary:
	return {"combat": 3.8, "hissatsu": 3.6, "lettre": 1.6, "oni": 2.0, "verrou": 2.2, "omikuji": 2.8, "ken": 1.8,
		"ki": 1.8, "ultra": 2.6, "boucle": 1.8, "reinjection": 1.6, "rampe_manga": 1.5, "combo": 1.2}


func _petales(intensite: float, vitesse: float = 1.0) -> void:
	for p in petales:
		var y := fposmod(p.y + temps * p.z * vitesse, H + 4.0) - 2.0
		var x := fposmod(p.x + sin(temps * 1.5 + p.w) * 4.0 - temps * 3.0 * vitesse, L)
		_px(int(x), int(y), ROSE * intensite)
		_px(int(x) + 1, int(y), ROSE_PALE * intensite * 0.7)


func _paysage(base: int, intensite: float) -> void:
	_cercle(96.0, base - 14.0, 9.0, ROUGE * 0.8 * intensite, true)
	for t in toits:
		var x0: int = t.x
		var w: int = t.y
		var etages: int = t.z
		var cx := x0 + w / 2
		for e in etages:
			var y := base - 4 - e * 5
			var lw := maxi(3, w - e * 4)
			image.fill_rect(Rect2i(cx - lw / 2 + 1, y, lw - 2, 4), Color(0.15, 0.05, 0.08) * intensite)
			_ligne(cx - lw / 2 - 1, y, cx + lw / 2 + 1, y, Color(0.35, 0.1, 0.2) * intensite)
			_px(cx, y + 2, OR * intensite * (0.5 + 0.5 * sin(temps * 2.0 + x0)))
	image.fill_rect(Rect2i(0, base, L, H - base), Color(0.08, 0.02, 0.05) * intensite)


func _lignes_vitesse(n: int, c: Color, cx: float = 64.0, cy: float = 16.0) -> void:
	for k in n:
		var a := float(k * 7919 % 360) * PI / 180.0 + temps * 0.3
		var r0 := 18.0 + fmod(temps * 80.0 + k * 13.0, 40.0)
		_ligne(cx + cos(a) * r0, cy + sin(a) * r0 * 0.5, cx + cos(a) * (r0 + 10.0), cy + sin(a) * (r0 + 10.0) * 0.5, c)


func _degrade_sakura(decalage: float = 0.0) -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.08 + temps * 3.0 + decalage)
		return ROSE.lerp(OR, t)


func _fond_jeu() -> void:
	_petales(0.12, 0.6)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("JOUEUR 1", 2, 1, ROSE_PALE)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, ROSE_PALE)
	_centre(_format(jeu.score), 10, ROSE, 2, _degrade_sakura())
	if jeu.overdrive():
		var reste := int(ceil(jeu.fin_overdrive - jeu.temps))
		_centre("HISSATSU X3  %d" % reste, 25, OR if int(temps * 4.0) % 2 == 0 else OR.darkened(0.5))
	elif jeu.multibille:
		_centre("COMBAT FINAL", 25, Color.from_hsv(fmod(temps * 0.7, 1.0), 0.6, 1.0))
		if jeu.super_pret and int(temps * 3.0) % 2 == 0:
			_texte("SUPER", L - 31, 25, OR)
	else:
		for k in 6:
			var c: Color = ROSE if jeu.lettres[k] else ROSE.darkened(0.8)
			_texte("SAKURA"[k], 2 + k * 7, 25, c)
		for k in jeu.billes_lock.size():
			_bille(L - 6 - k * 8, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_centre("SAVE", 25, VERT)
		elif jeu.combo_actif():
			_centre("COMBO %d" % jeu.combo, 25, OR)
		elif jeu.chambre_ouverte and int(temps * 3.0) % 2 == 0:
			_centre("DOJO", 25, ROUGE)
		elif jeu.bonus_mult > 1:
			_centre("X%d" % jeu.bonus_mult, 25, OR)


func _dragon(cx: int, cy: int, ouverture: float, c: Color) -> void:
	var vert := Color(0.15, 0.6, 0.25)
	image.fill_rect(Rect2i(cx - 10, cy - 6, 16, 9), vert)
	image.fill_rect(Rect2i(cx + 4, cy - 3, 10, 5), vert)
	var bouche := int(ouverture * 4.0)
	image.fill_rect(Rect2i(cx + 4, cy + 2 + bouche, 10, 3), vert.darkened(0.3))
	for k in 4:
		_px(cx + 6 + k * 2, cy + 2, BLANC)
	_px(cx - 1, cy - 4, c)
	_px(cx, cy - 4, c)
	_ligne(cx - 8, cy - 6, cx - 12, cy - 13, OR)
	_ligne(cx - 4, cy - 6, cx - 6, cy - 14, OR)
	for k in 6:
		_px(cx - 10 - k * 3, cy + 3 + int(sin(temps * 4.0 + k) * 2.0), vert)
		_px(cx - 10 - k * 3, cy + 4 + int(sin(temps * 4.0 + k) * 2.0), vert.darkened(0.3))
	if ouverture > 0.5:
		for k in 5:
			_ligne(cx + 14, cy + 3, cx + 26 + k * 3, cy + randi_range(-3, 8), Color(1.0, 0.5 + randf() * 0.4, 0.1))


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_petales(0.3)
		_centre("SAKURA", 1, ROSE, 2, _degrade_sakura())
		_centre("STRIKE", 17, OR, 2, _degrade_sakura(2.0))
	elif scene == 1:
		_paysage(27, 1.0)
		_petales(0.25)
		_texte("LE TEMPLE", 2, 1, ROSE_PALE)
	elif scene == 2:
		_petales(0.15)
		_dragon(26, 16, 0.5 + 0.5 * sin(temps * 3.0), OR)
		_texte("LE DRAGON", 52, 4, OR)
		_texte("GARDE LE", 52, 14, ROSE)
		_texte("DOJO", 52, 23, ROUGE)
	elif scene == 3:
		_paysage(31, 0.4)
		_centre("APPUIE SUR START", 2, ROSE if int(temps * 2.0) % 2 == 0 else OR)
		_centre("MEILLEUR SCORE", 11, ROSE_PALE)
		_centre(_format(jeu.meilleur_score), 20, OR)
	else:
		_petales(0.12)
		var message := "4 ONI PUIS LE DOJO : 3 LOCKS = COMBAT FINAL 4 BILLES     K-E-N = SANCTUAIRE     TORII = ORBE DE KI     S-A-K-U-R-A = HISSATSU X3     ENCHAINE LES COUPS POUR LE COMBO     "
		var xm := L - int(fmod(temps - 16.0, 4.0) * 160.0)
		_texte(message, xm, 12, ROSE_PALE, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"combat":
			_anim_combat(t, c)
		"hissatsu":
			_anim_hissatsu(t, c)
		"lettre":
			_anim_lettre(t, c, valeur)
		"oni":
			_anim_oni(t, texte, c, valeur)
		"verrou":
			_anim_verrou(t, texte, c, valeur)
		"omikuji":
			_anim_omikuji(t, texte, c, valeur)
		"ken":
			_anim_ken(t, texte, c)
		"ki", "ultra":
			_anim_ki(t, texte, c, valeur, type == "ultra")
		"boucle":
			_anim_boucle(t, texte, c, valeur)
		"reinjection":
			_anim_reinjection(t, texte, c)
		"rampe_manga":
			_anim_rampe_manga(t, c, valeur)
		"combo":
			_anim_combo(t, texte, c, valeur)
		_:
			return false
	return true


func _coup_sabre(t: float, c: Color) -> void:
	var x := lerpf(-20.0, L + 20.0, clampf(t / 0.25, 0.0, 1.0))
	_ligne(x - 30.0, 30.0, x, 2.0, Color.WHITE)
	_ligne(x - 31.0, 30.0, x - 1.0, 2.0, c)


func _anim_combat(t: float, c: Color) -> void:
	if t < 1.2:
		_lignes_vitesse(40, ROUGE.darkened(0.3))
		_dragon(96, 18, 1.0 if int(t * 6.0) % 2 == 0 else 0.0, ROUGE)
		_texte("VS", 52, 8, OR, 2)
		image.fill_rect(Rect2i(10, 8, 14, 16), Color(0.15, 0.15, 0.3))
		image.fill_rect(Rect2i(10, 6, 14, 3), ROUGE)
		_px(14, 14, CIEL)
		_px(19, 14, CIEL)
		return
	var tt := t - 1.2
	_petales(0.3, 3.0)
	_centre("COMBAT", 1, c, 2, _degrade_sakura(), int(tt * 16.0))
	if tt > 0.8:
		_centre("FINAL - 4 BILLES", 20, OR)
		for k in 4:
			var x := fposmod(tt * 60.0 + k * 34.0, L + 10.0) - 5.0
			_bille(x, 29.0 - absf(sin(tt * 8.0 + k)) * 2.0, 2.0)


func _anim_hissatsu(t: float, c: Color) -> void:
	_lignes_vitesse(36, (OR if int(t * 10.0) % 2 == 0 else c) * 0.7)
	if t < 0.5:
		_coup_sabre(t, c)
		return
	if t < 0.7:
		image.fill(Color.WHITE * 0.6)
	var cc := c if int(t * 8.0) % 2 == 0 else OR
	_centre("HISSATSU", 2, cc, 2)
	_centre("POINTS X3 - 30 S", 22, OR)


func _anim_lettre(t: float, c: Color, valeur: int) -> void:
	_petales(0.3, 2.0)
	var x0 := int((L - _largeur("SAKURA", 2)) / 2.0)
	for k in 6:
		var allume: bool = jeu.lettres[k]
		var cc: Color = c if allume else c.darkened(0.8)
		if k == valeur:
			cc = Color.WHITE if int(t * 10.0) % 2 == 0 else c
		_texte("SAKURA"[k], x0 + k * 12, 3, cc, 2)
	_centre("+15,000", 23, OR)


func _oni(cx: int, cy: int, c: Color) -> void:
	image.fill_rect(Rect2i(cx - 6, cy - 5, 12, 11), c)
	_ligne(cx - 5, cy - 5, cx - 7, cy - 9, BLANC)
	_ligne(cx + 5, cy - 5, cx + 7, cy - 9, BLANC)
	_px(cx - 3, cy - 1, OR)
	_px(cx + 3, cy - 1, OR)
	_ligne(cx - 3, cy + 3, cx + 3, cy + 3, Color.BLACK)


func _anim_oni(t: float, texte: String, c: Color, valeur: int) -> void:
	for k in 4:
		var chute := maxf(0.0, t - 0.2 - k * 0.12) * 50.0
		var y := 22 + int(chute * chute * 0.05)
		if y < H + 6:
			_oni(16 + k * 32, y, c.darkened(0.2))
	if t > 0.3:
		_coup_sabre(fmod(t - 0.3, 0.5), OR)
	_centre(texte, 2, c if int(t * 8.0) % 2 == 0 else OR)
	if t > 1.0:
		_centre("DOJO OUVERT  LOCK %d" % valeur, 12, ROSE)


func _anim_verrou(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(70, 18, 54, 10), Color(0.12, 0.05, 0.05))
	_ligne(70, 18, 123, 18, ROUGE)
	_ligne(70, 27, 123, 27, ROUGE)
	for k in 3:
		var x := 116 - k * 17
		if k < valeur - 1 or (k == valeur - 1 and t > 0.7):
			_bille(x, 22.5, 3.5)
	if t < 0.7:
		var x2 := lerpf(10.0, 116.0 - (valeur - 1) * 17.0, t / 0.7)
		_bille(x2, 22.5, 3.5)
	_texte(texte, 4, 3, c, 2)
	_texte("DOJO", 4, 20, OR)


func _anim_omikuji(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(8, 6, 14, 22), BLANC * 0.8)
	_ligne(8, 6, 21, 6, ROUGE)
	var secoue := sin(t * 40.0) * 2.0 if t < 1.0 else 0.0
	for k in 3:
		_ligne(11 + k * 4 + secoue, 2, 11 + k * 4 + secoue, 6, Color(0.8, 0.6, 0.3))
	if t > 1.0:
		var y := lerpf(6.0, -4.0, clampf((t - 1.0) * 3.0, 0.0, 1.0))
		_ligne(15, y, 15, y + 6.0, ROUGE)
	_texte("OMIKUJI", 30, 2, ROSE_PALE)
	if t > 1.0:
		var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
		_texte(texte, 30, 13, cc)
		_texte(_format(valeur), 30, 23, OR)


func _anim_ken(t: float, texte: String, c: Color) -> void:
	for k in 3:
		var x := 18 + k * 40
		var coupe := clampf((t - 0.2 * k) * 3.0, 0.0, 1.0)
		if coupe < 1.0:
			image.fill_rect(Rect2i(x - 8, 18, 16, 12), OR.darkened(0.4))
			_texte("KEN"[k], x - 2, 21, Color.WHITE)
		else:
			var d := (t - 0.2 * k) * 12.0
			image.fill_rect(Rect2i(x - 8 - int(d), 18 - int(d * 0.3), 8, 12), OR.darkened(0.6))
			image.fill_rect(Rect2i(x + int(d), 18 + int(d * 0.3), 8, 12), OR.darkened(0.6))
	_centre(texte, 2, c, 2)
	if t > 1.0:
		image.fill_rect(Rect2i(0, 17, L, 15), Color.BLACK)
		_centre("SANCTUAIRE PRET", 21, ROUGE)


func _anim_ki(t: float, texte: String, c: Color, valeur: int, ultra: bool) -> void:
	var cx := 18.0
	var cy := 16.0
	for k in 3:
		var r := 4.0 + k * 4.0 + sin(t * 8.0 + k) * 1.0
		_cercle(cx, cy, r, (c if k % 2 == 0 else BLANC).darkened(0.2 * k), false, 0.85)
	_cercle(cx, cy, 2.5, Color.WHITE, true)
	if ultra and t < 0.6 and int(t * 16.0) % 2 == 0:
		image.fill(c * 0.35)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_texte(texte, 40, 4, cc, 2 if _largeur(texte, 2) <= L - 42 else 1)
	if ultra:
		_texte("+1 BILLE", 40, 22, OR)
	elif valeur > 0:
		_texte("ULTRA DANS %d" % valeur, 40, 22, CIEL)
	else:
		_texte("VISE L'ORBE", 40, 22, CIEL)


func _anim_boucle(t: float, texte: String, c: Color, valeur: int) -> void:
	var n := int(t * 90.0)
	for k in mini(n, 120):
		var a := k * 0.0524 - PI * 0.5
		_px(int(64 + cos(a) * 58.0), int(16 + sin(a) * 13.0), ROSE.lerp(CIEL, fmod(k / 120.0 + temps, 1.0)))
	_centre(texte, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
	_centre(_format(valeur), 16, OR)


func _anim_reinjection(t: float, texte: String, c: Color) -> void:
	var y := lerpf(28.0, -4.0, clampf(t / 1.0, 0.0, 1.0))
	for k in 6:
		_ligne(112, y + 4 + k * 2, 112, y + 5 + k * 2, c.darkened(k * 0.15))
	_bille(112, y, 3.0)
	_texte(texte, 4, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)
	_texte("RETOUR AU LANCEUR", 4, 23, ROSE_PALE)


func _anim_rampe_manga(t: float, c: Color, valeur: int) -> void:
	for cote in [10, 117]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 40.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre("RAMPE", 3, c, 2)
	if valeur > 0:
		_centre("%d / 8 EXTRA BALL" % valeur, 23, OR)


func _anim_combo(t: float, texte: String, c: Color, valeur: int) -> void:
	_lignes_vitesse(30, ROUGE.darkened(0.4))
	var e := 2 if t > 0.1 else 1
	var cc := c if int(t * 12.0) % 2 == 0 else Color.WHITE
	_centre(texte, 3, cc, e)
	_centre("COMBO +%s" % _format(5000 * valeur), 23, ROSE)
