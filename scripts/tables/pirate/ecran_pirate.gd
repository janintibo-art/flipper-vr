extends "res://scripts/ecran_dmd.gd"

const OR := Color(1.0, 0.72, 0.22)
const OR_CLAIR := Color(1.0, 0.88, 0.5)
const MER := Color(0.05, 0.35, 0.55)
const ECUME := Color(0.6, 0.85, 1.0)
const BOIS := Color(0.55, 0.3, 0.1)
const VOILE := Color(0.95, 0.9, 0.75)
const KRAKEN := Color(0.35, 1.0, 0.55)


func _durees_table() -> Dictionary:
	return {"abordage": 3.6, "tresor": 2.8, "kraken": 3.6, "lettre": 1.6, "cale": 1.8, "carte": 1.8, "tourbillon": 1.6, "poteau": 1.8, "sauvetage": 1.8, "canon": 1.8}


func _vagues(y0: float, amplitude: float, vitesse: float, intensite: float) -> void:
	for x in L:
		var h := y0 + sin(x * 0.18 + temps * vitesse) * amplitude + sin(x * 0.07 - temps * vitesse * 0.6) * amplitude * 0.6
		var yh := int(round(h))
		_px(x, yh, ECUME * intensite)
		for y in range(yh + 1, H):
			if (x + y) % 3 == 0:
				_px(x, y, MER * intensite * (1.0 - float(y - yh) / 14.0))


func _galion(cx: float, cy: float, e: float = 1.0, canons: float = 0.0) -> void:
	var roulis := sin(temps * 1.6) * 1.2
	for y in range(0, int(5 * e)):
		var demi := (18.0 - y * 1.2) * e
		var yy := cy - y
		_ligne(cx - demi, yy + roulis * 0.3, cx + demi + 3 * e, yy - roulis * 0.3, BOIS.lightened(0.1 * y / e))
	_ligne(cx + 18 * e, cy - 4 * e, cx + 26 * e, cy - 7 * e, BOIS)
	for m in [-8.0, 2.0, 11.0]:
		var hm := (18.0 if m == 2.0 else 14.0) * e
		_ligne(cx + m * e, cy - 5 * e, cx + m * e, cy - 5 * e - hm, BOIS.darkened(0.2))
		for k in 2:
			var ys := cy - 7 * e - hm * (0.15 + 0.42 * k)
			var lv := (6.0 - k) * e
			for yy2 in range(int(4 * e)):
				var gonfle := sin(float(yy2) / (4 * e) * PI) * 1.5 * e
				_ligne(cx + m * e - lv + gonfle, ys + yy2, cx + m * e + lv + gonfle, ys + yy2, VOILE)
	_px(int(cx + 2 * e), int(cy - 24 * e), Color(0.9, 0.1, 0.1))
	_px(int(cx + 3 * e), int(cy - 24 * e), Color(0.9, 0.1, 0.1))
	if canons > 0.0:
		for k in 3:
			var x := cx - 10 * e + k * 9 * e
			_cercle(x, cy - 2 * e, 1.5 + canons * 4.0, Color(1.0, 0.6, 0.2) * canons, true)


func _tentacule(x0: float, base: float, hauteur: float, phase: float, c: Color) -> void:
	var n := int(hauteur)
	for k in n:
		var t := float(k) / maxf(1.0, n)
		var x := x0 + sin(t * 4.0 + temps * 2.5 + phase) * (2.0 + t * 5.0)
		var y := base - k
		var largeur := int(lerpf(4.0, 0.5, t))
		for d in range(-largeur, largeur + 1):
			_px(int(x) + d, int(y), c.darkened(absf(d) / 6.0))
		if k % 3 == 0 and largeur > 1:
			_px(int(x) + largeur, int(y), c.lightened(0.5))


func _crane(cx: int, cy: int, c: Color) -> void:
	_cercle(cx, cy, 5, c, true)
	image.fill_rect(Rect2i(cx - 3, cy + 4, 7, 3), c)
	_cercle(cx - 2, cy, 1.3, Color.BLACK, true)
	_cercle(cx + 2, cy, 1.3, Color.BLACK, true)
	_px(cx, cy + 3, Color.BLACK)
	for k in [-2, 0, 2]:
		_px(cx + k, cy + 6, Color.BLACK)
	_ligne(cx - 9, cy - 4, cx + 9, cy + 10, c)
	_ligne(cx + 9, cy - 4, cx - 9, cy + 10, c)


func _coffre(cx: int, cy: int, ouverture: float) -> void:
	image.fill_rect(Rect2i(cx - 12, cy, 24, 10), BOIS)
	image.fill_rect(Rect2i(cx - 12, cy + 3, 24, 1), OR)
	image.fill_rect(Rect2i(cx - 2, cy + 1, 4, 4), OR_CLAIR)
	var lev := int(ouverture * 8.0)
	image.fill_rect(Rect2i(cx - 12, cy - 4 - lev, 24, 4), BOIS.lightened(0.15))
	image.fill_rect(Rect2i(cx - 12, cy - 4 - lev, 24, 1), OR)
	if ouverture > 0.3:
		for k in 14:
			var a := TAU * k / 14.0 + temps * 2.0
			var r := 4.0 + fmod(temps * 22.0 + k * 3.0, 14.0)
			_px(int(cx + cos(a) * r * 1.6), int(cy - 2 - absf(sin(a)) * r), OR_CLAIR * ouverture)


func _fond_jeu() -> void:
	_vagues(29.0, 0.8, 1.5, 0.35)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("JOUEUR 1", 2, 1, OR_CLAIR)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, OR_CLAIR)
	_centre(_format(jeu.score), 10, OR, 2)
	if jeu.mode_kraken():
		var reste := int(ceil(jeu.fin_kraken - jeu.temps))
		_centre("KRAKEN X2  %d" % reste, 25, KRAKEN if int(temps * 4.0) % 2 == 0 else KRAKEN.darkened(0.4))
	elif jeu.multibille:
		_centre("ABORDAGE", 25, Color.from_hsv(0.03 + 0.05 * sin(temps * 6.0), 0.85, 1.0))
	else:
		for k in 6:
			var c: Color = OR_CLAIR if jeu.lettres[k] else OR.darkened(0.75)
			_texte("KRAKEN"[k], 2 + k * 7, 25, c)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_texte("SAVE", L - 26, 25, Color(0.3, 1.0, 0.5))
		elif jeu.bonus_mult > 1:
			_texte("X%d" % jeu.bonus_mult, L - 14, 25, Color(0.3, 0.7, 1.0))


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_vagues(28.0, 1.0, 1.2, 0.4)
		var brillance := fmod(t * 50.0, L + 60.0) - 30.0
		var degrade := func(px: int, py: int) -> Color:
			var d := absf(px + py * 0.6 - brillance)
			var base := OR_CLAIR.lerp(Color(0.85, 0.45, 0.1), float(py) / H)
			return base.lerp(Color.WHITE, clampf(1.0 - d / 10.0, 0.0, 1.0))
		_centre("L'OR DU", 1, OR, 1, degrade)
		_centre("KRAKEN", 10, OR, 2, degrade)
	elif scene == 1:
		_vagues(26.0, 1.2, 1.4, 0.6)
		var x := lerpf(-30.0, L + 30.0, t / 4.0)
		_galion(x, 25.0, 1.0, maxf(0.0, 1.0 - fmod(t, 1.3) * 3.0))
	elif scene == 2:
		_vagues(27.0, 1.5, 2.0, 0.5)
		for k in 4:
			var hauteur := clampf(t * 14.0 - k * 4.0, 0.0, 24.0)
			_tentacule(18.0 + k * 30.0, 31.0, hauteur, k * 1.7, KRAKEN.darkened(0.3))
		if t > 2.0:
			_centre("LE KRAKEN", 3, KRAKEN, 1)
	elif scene == 3:
		_crane(16, 13, OR_CLAIR)
		_crane(L - 17, 13, OR_CLAIR)
		_centre("APPUIE SUR START", 3, OR_CLAIR if int(temps * 2.0) % 2 == 0 else OR)
		_centre("MEILLEUR SCORE", 13, OR)
		_centre(_format(jeu.meilleur_score), 23, OR_CLAIR)
	else:
		_vagues(28.0, 0.8, 1.0, 0.3)
		var message := "BAISSE LES 3 CANONS PUIS VISE LA CALE : 2 LOCKS = ABORDAGE     CARTE COMPLETE = COFFRE     K-R-A-K-E-N = MODE KRAKEN     "
		var xm := L - int(fmod(temps - 16.0, 4.0) * 110.0)
		_texte(message, xm, 11, OR, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"abordage":
			_anim_abordage(t, c)
		"tresor":
			_anim_tresor(t, texte, c, valeur)
		"kraken":
			_anim_kraken(t, c)
		"lettre":
			_anim_lettre(t, c, valeur)
		"cale":
			_anim_cale(t, texte, c)
		"carte":
			_anim_carte(t, texte, c, valeur)
		"tourbillon":
			_anim_tourbillon(t, texte, c, valeur)
		"canon":
			_anim_canon(t, texte, c, valeur)
		"poteau", "sauvetage":
			_anim_poteau(t, texte, c, type == "sauvetage")
		_:
			return false
	return true


func _anim_abordage(t: float, c: Color) -> void:
	_vagues(28.0, 1.5, 3.0, 0.6)
	if t < 1.4:
		var x := lerpf(-20.0, 40.0, t / 1.4)
		_galion(x, 26.0, 1.0, maxf(0.0, 1.0 - fmod(t, 0.45) * 4.0))
		var x2 := lerpf(L + 20.0, 92.0, t / 1.4)
		_galion(x2, 26.0, 0.8, maxf(0.0, 1.0 - fmod(t + 0.2, 0.45) * 4.0))
		return
	if int(t * 10.0) % 3 == 0:
		image.fill(Color(1.0, 0.5, 0.15) * 0.25)
	var lettres := int((t - 1.4) * 14.0)
	var degrade := func(px: int, py: int) -> Color:
		return c.lerp(OR_CLAIR, 0.5 + 0.5 * sin(px * 0.2 + temps * 9.0))
	_centre("ABORDAGE", 2, c, 2, degrade, lettres)
	if t > 2.2:
		_centre("MULTIBILLE 3 BILLES", 22, OR_CLAIR)


func _anim_tresor(t: float, texte: String, c: Color, valeur: int) -> void:
	_coffre(64, 18, clampf((t - 0.3) / 0.6, 0.0, 1.0))
	if t > 1.0:
		var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
		_texte(texte, 2, 2, cc)
		var v := _format(valeur)
		_texte(v, L - 2 - _largeur(v), 2, OR_CLAIR)
	else:
		_centre("TRESOR !", 1, c)


func _anim_kraken(t: float, c: Color) -> void:
	if t < 0.3 and int(t * 20.0) % 2 == 0:
		image.fill(c * 0.4)
	_vagues(29.0, 1.8, 3.5, 0.7)
	for k in 5:
		var hauteur := clampf(t * 30.0 - k * 5.0, 0.0, 30.0)
		_tentacule(8.0 + k * 28.0, 32.0, hauteur, k * 1.3, c.darkened(0.25))
	if t > 1.2:
		var cc := c if int(t * 6.0) % 2 == 0 else Color.WHITE
		_centre("KRAKEN", 2, cc, 2)
		_centre("POINTS X2 - 30 S", 20, OR_CLAIR)


func _anim_lettre(t: float, c: Color, valeur: int) -> void:
	var x0 := int((L - _largeur("KRAKEN", 2)) / 2.0)
	for k in 6:
		var allume: bool = jeu.lettres[k]
		var cc: Color = c if allume else c.darkened(0.8)
		if k == valeur:
			cc = Color.WHITE if int(t * 10.0) % 2 == 0 else c
		_texte("KRAKEN"[k], x0 + k * 12, 3, cc, 2)
	_centre("+ 15,000", 23, OR_CLAIR)


func _anim_cale(t: float, texte: String, c: Color) -> void:
	_vagues(29.0, 1.0, 2.0, 0.4)
	var ouverture := clampf(t / 0.6, 0.0, 1.0)
	var lx := int(ouverture * 14.0)
	image.fill_rect(Rect2i(50 - lx, 21, 14, 6), BOIS)
	image.fill_rect(Rect2i(64 + lx, 21, 14, 6), BOIS)
	image.fill_rect(Rect2i(64 - lx, 21, lx * 2, 6), Color(0.05, 0.02, 0.0))
	_centre(texte, 4, c if int(t * 8.0) % 2 == 0 else OR_CLAIR, 1)
	_centre("VISE LA CALE", 12, OR.darkened(0.2))


func _anim_carte(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(4, 3, 40, 26), Color(0.45, 0.35, 0.18))
	for k in 6:
		var x := 8 + k * 6
		_ligne(x, 26 - k * 3, x + 5, 24 - k * 3 - (k % 2) * 2, Color(0.15, 0.1, 0.05))
	if t > 0.4:
		_ligne(34, 8, 40, 14, Color(0.9, 0.1, 0.1))
		_ligne(40, 8, 34, 14, Color(0.9, 0.1, 0.1))
	_texte("CARTE", 52, 4, c, 2)
	_texte("COFFRE PRET", 52, 21, OR_CLAIR if int(t * 6.0) % 2 == 0 else OR)
	if valeur == 1 and t > 1.0:
		image.fill_rect(Rect2i(52, 19, 75, 11), Color.BLACK)
		_texte("KICKBACK", 52, 21, Color(1.0, 0.4, 0.2))


func _anim_tourbillon(t: float, texte: String, c: Color, valeur: int) -> void:
	for k in 220:
		var a := k * 0.35 - t * 9.0
		var rr := k * 0.11
		_px(int(20 + cos(a) * rr * 1.4), int(16 + sin(a) * rr * 0.5), c.darkened(clampf(rr / 26.0, 0.0, 0.8)))
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	var lignes := texte.split(" ")
	for i in lignes.size():
		_texte(lignes[i], 46, 4 + i * 9, cc)
	if valeur > 0:
		_texte(_format(valeur), 46, 22, OR_CLAIR)


func _anim_poteau(t: float, texte: String, c: Color, sauve: bool) -> void:
	var monte := clampf(t / 0.5, 0.0, 1.0)
	var x := 14
	image.fill_rect(Rect2i(0, 28, 30, 4), BOIS)
	var h := int(18.0 * monte)
	image.fill_rect(Rect2i(x - 2, 28 - h, 5, h), OR)
	image.fill_rect(Rect2i(x - 3, 28 - h, 7, 2), Color(0.9, 0.15, 0.1))
	if sauve and t > 0.5:
		var bx := 14.0 + sin(t * 3.0) * 2.0
		var by := lerpf(2.0, 6.0, absf(sin(t * 6.0)))
		_bille(bx, by)
	var cc := c if int(t * 8.0) % 2 == 0 else OR_CLAIR
	if sauve:
		_texte(texte, 36, 6, cc, 1)
		_texte("+ 10,000", 36, 20, OR_CLAIR)
	else:
		_texte("POTEAU DE", 36, 3, cc)
		_texte("SECOURS", 36, 12, cc)
		_texte("30 SECONDES", 36, 23, OR_CLAIR)


func _anim_canon(t: float, texte: String, c: Color, valeur: int) -> void:
	_vagues(29.0, 1.0, 2.5, 0.4)
	var feu := maxf(0.0, 1.0 - fmod(t, 0.9) * 3.0) if valeur > 0 else 0.0
	_galion(20.0, 26.0, 0.7, feu)
	var cc := c if int(t * 8.0) % 2 == 0 else OR_CLAIR
	if valeur > 0:
		var u := clampf(t / 0.8, 0.0, 1.0)
		_bille(lerpf(30.0, 120.0, u), 24.0 - sin(u * PI) * 20.0)
		_texte(texte, 46, 4, cc)
		_texte(_format(valeur), 46, 20, OR_CLAIR)
	else:
		_texte(texte, 46, 4, cc)
		_texte("BATTE = FEU !", 46, 20, OR_CLAIR if int(t * 4.0) % 2 == 0 else OR)
