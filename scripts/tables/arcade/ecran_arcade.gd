extends "res://scripts/ecran_dmd.gd"

const ROSE := Color(1.0, 0.3, 0.75)
const CYAN := Color(0.25, 0.9, 1.0)
const JAUNE := Color(1.0, 0.85, 0.2)
const VERT := Color(0.35, 1.0, 0.4)
const ROUGE := Color(1.0, 0.2, 0.15)
const VIOLET := Color(0.6, 0.35, 1.0)
const BLANC := Color(1.0, 0.97, 0.92)

const HEROS := [
	"...rrr..",
	"..rrrrr.",
	"..wwww..",
	"..wkwk..",
	"..wwww..",
	".bbybbb.",
	"w.bbbb.w",
	"..bbbb..",
	"..b..b..",
	".kk..kk.",
]
const BOSS := [
	"y........y",
	".y......y.",
	"..rrrrrr..",
	".rrrrrrrr.",
	"rreerreerr",
	"rrrrrrrrrr",
	"rwkwkwkwkr",
	".rrrrrrrr.",
	"..rr..rr..",
]
const GLUANT := [
	"..gggg..",
	".gggggg.",
	"gwkggwkg",
	"gggggggg",
	"gggggggg",
]
const COEUR := [
	".rr.rr.",
	"rrrrrrr",
	"rrrrrrr",
	".rrrrr.",
	"..rrr..",
	"...r...",
]
const PIECE := [
	".yyy.",
	"yykyy",
	"yykyy",
	"yykyy",
	".yyy.",
]
const BLOC := [
	"yyyyyyyy",
	"ykkkkkky",
	"yk.yy.ky",
	"yk..y.ky",
	"yk.y..ky",
	"yk....ky",
	"ykkkkkky",
	"yyyyyyyy",
]

var etoiles_px := []
var palette := {}


func preparer(table: Node3D, j) -> void:
	super.preparer(table, j)
	for k in 30:
		etoiles_px.append(Vector3(randf() * L, randf() * H, randf_range(6.0, 30.0)))
	palette = {"r": ROUGE, "w": BLANC, "k": Color(0.05, 0.02, 0.1), "b": Color(0.2, 0.4, 1.0), "y": JAUNE,
		"g": VERT, "e": JAUNE}


func _durees_table() -> Dictionary:
	return {"boss": 3.8, "turbo": 3.6, "lettre": 1.6, "blocs": 2.0, "verrou": 2.2, "powerup": 2.8, "oneup": 1.8,
		"portail": 1.8, "hyper": 2.6, "boucle": 1.8, "reinjection": 1.6, "rampe_arcade": 1.5, "combo": 1.2,
		"pieces": 1.0}


func _sprite(lignes: Array, x0: int, y0: int, echelle: int = 1, teinte: float = 1.0, miroir: bool = false) -> void:
	for y in lignes.size():
		var ligne: String = lignes[y]
		for x in ligne.length():
			var ch := ligne[ligne.length() - 1 - x] if miroir else ligne[x]
			if ch == ".":
				continue
			var c: Color = palette.get(ch, BLANC) * teinte
			if echelle == 1:
				_px(x0 + x, y0 + y, c)
			else:
				image.fill_rect(Rect2i(x0 + x * echelle, y0 + y * echelle, echelle, echelle), c)


func _etoiles(intensite: float, vitesse: float = 1.0) -> void:
	for e in etoiles_px:
		var x := fposmod(e.x - temps * e.z * vitesse, L)
		_px(int(x), int(e.y), BLANC * intensite * (e.z / 30.0))


func _grille(base: int, intensite: float) -> void:
	for k in 6:
		var y := base + int(pow(fposmod(k / 6.0 + temps * 0.4, 1.0), 2.0) * (H - base))
		_ligne(0, y, L - 1, y, ROSE * intensite * 0.7)
	for k in range(-8, 9):
		_ligne(64 + k * 4, base, 64 + k * 18, H - 1, ROSE * intensite * 0.5)
	_ligne(0, base, L - 1, base, CYAN * intensite)


func _soleil(cx: float, cy: float, r: float, intensite: float) -> void:
	for y in range(int(cy - r), int(cy) + 1):
		if (int(cy) - y) % 3 == 2 and y > cy - r * 0.6:
			continue
		var demi := sqrt(maxf(0.0, r * r - (y - cy) * (y - cy)))
		var c := JAUNE.lerp(ROSE, clampf((y - (cy - r)) / r, 0.0, 1.0))
		_ligne(int(cx - demi), y, int(cx + demi), y, c * intensite)


func _degrade_arcade(decalage: float = 0.0) -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.09 + temps * 3.0 + decalage)
		return ROSE.lerp(CYAN, t) if py % 2 == 0 else ROSE.lerp(CYAN, t).darkened(0.15)


func _fond_jeu() -> void:
	_etoiles(0.18, 0.5)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("1UP", 2, 1, CYAN)
	_sprite(PIECE, 22, 1)
	_texte("%d" % jeu.pieces, 29, 1, JAUNE)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, CYAN)
	_centre(_format(jeu.score), 10, ROSE, 2, _degrade_arcade())
	if jeu.turbo():
		var reste := int(ceil(jeu.fin_overdrive - jeu.temps))
		_centre("TURBO X3  %d" % reste, 25, JAUNE if int(temps * 4.0) % 2 == 0 else JAUNE.darkened(0.5))
	elif jeu.multibille:
		_centre("BOSS FINAL", 25, Color.from_hsv(fmod(temps * 0.7, 1.0), 0.6, 1.0))
		if jeu.super_pret and int(temps * 3.0) % 2 == 0:
			_texte("SUPER", L - 31, 25, JAUNE)
	else:
		for k in 6:
			var c: Color = CYAN if jeu.lettres[k] else CYAN.darkened(0.8)
			_texte("ARCADE"[k], 2 + k * 7, 25, c)
		for k in jeu.billes_lock.size():
			_bille(L - 6 - k * 8, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_centre("SAVE", 25, VERT)
		elif jeu.combo_actif():
			_centre("COMBO %d" % jeu.combo, 25, JAUNE)
		elif jeu.chambre_ouverte and int(temps * 3.0) % 2 == 0:
			_centre("DONJON", 25, ROUGE)
		elif jeu.bonus_mult > 1:
			_centre("X%d" % jeu.bonus_mult, 25, JAUNE)


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_etoiles(0.4)
		_centre("PIXEL", 1, ROSE, 2, _degrade_arcade())
		_centre("QUEST", 17, CYAN, 2, _degrade_arcade(0.4))
	elif scene == 1:
		_soleil(64.0, 18.0, 11.0, 0.9)
		_grille(18, 1.0)
		_etoiles(0.3)
		var x := int(fposmod(t * 30.0, L + 20.0)) - 10
		_sprite(HEROS, x, 8 - int(absf(sin(t * 6.0)) * 3.0))
		_sprite(GLUANT, L - x - 8, 13)
		_texte("STAGE 1", 2, 1, CYAN)
	elif scene == 2:
		_etoiles(0.2)
		_sprite(BOSS, 4, 4, 3)
		_texte("LE BOSS", 52, 4, ROUGE)
		_texte("GARDE LE", 52, 14, ROSE)
		_texte("DONJON", 52, 23, JAUNE)
	elif scene == 3:
		_grille(22, 0.4)
		_centre("INSERT COIN", 2, ROSE if int(temps * 2.0) % 2 == 0 else JAUNE)
		_centre("HIGH SCORE", 11, CYAN)
		_centre(_format(jeu.meilleur_score), 20, JAUNE)
	else:
		_etoiles(0.15)
		var message := "4 BLOCS PUIS LE DONJON : 3 LOCKS = BOSS FINAL 4 BILLES     1-U-P = SAVE POINT     POWER = PORTAIL     A-R-C-A-D-E = TURBO X3     100 PIECES = EXTRA BALL     ENCHAINE LES COUPS POUR LE COMBO     "
		var xm := L - int(fmod(temps - 16.0, 4.0) * 170.0)
		_texte(message, xm, 12, CYAN, 1)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"boss":
			_anim_boss(t, c)
		"turbo":
			_anim_turbo(t, c)
		"lettre":
			_anim_lettre(t, c, valeur)
		"blocs":
			_anim_blocs(t, texte, c, valeur)
		"verrou":
			_anim_verrou(t, texte, c, valeur)
		"powerup":
			_anim_powerup(t, texte, c, valeur)
		"oneup":
			_anim_oneup(t, texte, c)
		"portail", "hyper":
			_anim_portail(t, texte, c, valeur, type == "hyper")
		"boucle":
			_anim_boucle(t, texte, c, valeur)
		"reinjection":
			_anim_reinjection(t, texte, c)
		"rampe_arcade":
			_anim_rampe(t, c, valeur)
		"combo":
			_anim_combo(t, texte, c, valeur)
		"pieces":
			_anim_pieces(t, c, valeur)
		_:
			return false
	return true


func _explosion(cx: float, cy: float, t: float, c: Color) -> void:
	for k in 12:
		var a := k * TAU / 12.0
		var r := t * 40.0
		_px(int(cx + cos(a) * r), int(cy + sin(a) * r * 0.6), c)
		_px(int(cx + cos(a) * r * 0.6), int(cy + sin(a) * r * 0.4), JAUNE)


func _anim_boss(t: float, c: Color) -> void:
	if t < 1.2:
		_etoiles(0.5, 4.0)
		_sprite(HEROS, 6, 3, 3)
		_texte("VS", 54, 8, JAUNE, 2)
		var tremble := int(sin(t * 40.0) * 1.5)
		_sprite(BOSS, 92 + tremble, 2, 3)
		return
	var tt := t - 1.2
	_grille(20, 0.6)
	_centre("BOSS", 1, c, 2, _degrade_arcade(), int(tt * 16.0))
	if tt > 0.8:
		_centre("FINAL - 4 BILLES", 20, JAUNE)
		for k in 4:
			var x := fposmod(tt * 60.0 + k * 34.0, L + 10.0) - 5.0
			_bille(x, 29.0 - absf(sin(tt * 8.0 + k)) * 2.0, 2.0)


func _anim_turbo(t: float, c: Color) -> void:
	for k in 24:
		var y := (k * 37) % H
		var x := fposmod(-t * 300.0 - k * 53.0, L + 30.0) - 15.0
		_ligne(x, y, x + 12.0, y, (CYAN if k % 2 == 0 else c) * 0.6)
	if t < 0.6:
		_sprite(HEROS, int(lerpf(-10.0, 60.0, t / 0.6)), 8, 2)
		return
	if t < 0.75:
		image.fill(Color.WHITE * 0.6)
	var cc := c if int(t * 8.0) % 2 == 0 else JAUNE
	_centre("TURBO", 2, cc, 2)
	_centre("POINTS X3 - 30 S", 22, JAUNE)


func _anim_lettre(t: float, c: Color, valeur: int) -> void:
	_etoiles(0.3, 2.0)
	var x0 := int((L - _largeur("ARCADE", 2)) / 2.0)
	for k in 6:
		var allume: bool = jeu.lettres[k]
		var cc: Color = CYAN if allume else CYAN.darkened(0.8)
		var saut := 0
		if k == valeur:
			cc = Color.WHITE if int(t * 10.0) % 2 == 0 else c
			saut = -int(absf(sin(t * 8.0)) * 3.0) if t < 0.6 else 0
		_texte("ARCADE"[k], x0 + k * 12, 3 + saut, cc, 2)
	_centre("+15,000", 23, JAUNE)


func _anim_blocs(t: float, texte: String, c: Color, valeur: int) -> void:
	for k in 4:
		var casse := t - 0.15 - k * 0.15
		var x := 10 + k * 32
		if casse < 0.0:
			_sprite(BLOC, x, 18, 1)
			_sprite(BLOC, x + 8, 18, 1)
		else:
			for m in 4:
				var dx := (m % 2 * 2 - 1) * casse * 25.0
				var dy := -30.0 * casse + 80.0 * casse * casse + (m / 2) * 4
				image.fill_rect(Rect2i(int(x + 6 + dx), int(20 + dy), 3, 3), JAUNE)
			if casse < 0.4:
				_sprite(PIECE, x + 6, int(14 - casse * 20.0))
	_centre(texte, 2, c if int(t * 8.0) % 2 == 0 else JAUNE)
	if t > 1.0:
		_centre("DONJON OUVERT  LOCK %d" % valeur, 12, ROSE)


func _anim_verrou(t: float, texte: String, c: Color, valeur: int) -> void:
	image.fill_rect(Rect2i(70, 18, 54, 10), Color(0.08, 0.04, 0.12))
	_ligne(70, 18, 123, 18, VIOLET)
	_ligne(70, 27, 123, 27, VIOLET)
	for k in 3:
		var x := 116 - k * 17
		if k < valeur - 1 or (k == valeur - 1 and t > 0.7):
			_bille(x, 22.5, 3.5)
	if t < 0.7:
		var x2 := lerpf(10.0, 116.0 - (valeur - 1) * 17.0, t / 0.7)
		_bille(x2, 22.5, 3.5)
	_texte(texte, 4, 3, c, 2)
	_texte("DONJON", 4, 20, JAUNE)


func _anim_powerup(t: float, texte: String, c: Color, valeur: int) -> void:
	var tourne := t < 1.0
	var y := 10 - int(absf(sin(t * 10.0)) * 4.0) if tourne else 10
	_sprite(BLOC, 8, y, 2)
	if not tourne:
		var monte := clampf((t - 1.0) * 3.0, 0.0, 1.0)
		_cercle(16.0, 8.0 - monte * 6.0, 3.0, VERT if int(t * 8.0) % 2 == 0 else c, true)
	_texte("POWER-UP", 30, 2, CYAN)
	if t > 1.0:
		var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
		_texte(texte, 30, 13, cc)
		_texte(_format(valeur), 30, 23, JAUNE)


func _anim_oneup(t: float, texte: String, c: Color) -> void:
	for k in 3:
		var x := 18 + k * 40
		var y := 22 - int(clampf((t - 0.2 * k) * 4.0, 0.0, 1.0) * 6.0)
		_sprite(COEUR, x - 3, y)
	_centre(texte, 2, c, 2)
	if t > 1.0:
		image.fill_rect(Rect2i(0, 17, L, 15), Color.BLACK)
		_centre("SAVE POINT PRET", 21, VERT)


func _anim_portail(t: float, texte: String, c: Color, valeur: int, hyper: bool) -> void:
	var cx := 18.0
	var cy := 16.0
	for k in 4:
		var r := fposmod(14.0 - t * 20.0 - k * 4.0, 16.0)
		_cercle(cx, cy, r, Color.from_hsv(fposmod(k * 0.2 + t, 1.0), 0.7, 1.0), false, 0.85)
	_cercle(cx, cy, 2.0, Color.WHITE, true)
	if hyper and t < 0.6 and int(t * 16.0) % 2 == 0:
		image.fill(c * 0.35)
	var cc := c if int(t * 8.0) % 2 == 0 else Color.WHITE
	_texte(texte, 38, 4, cc, 2 if _largeur(texte, 2) <= L - 40 else 1)
	if hyper:
		_texte("+1 BILLE", 38, 22, JAUNE)
	elif valeur > 0:
		_texte("HYPER DANS %d" % valeur, 38, 22, CYAN)
	else:
		_texte("VISE LE PORTAIL", 38, 22, CYAN)


func _anim_boucle(t: float, texte: String, c: Color, valeur: int) -> void:
	var n := int(t * 90.0)
	for k in mini(n, 120):
		var a := k * 0.0524 - PI * 0.5
		_px(int(64 + cos(a) * 58.0), int(16 + sin(a) * 13.0), ROSE.lerp(CYAN, fmod(k / 120.0 + temps, 1.0)))
	var a2 := mini(n, 120) * 0.0524 - PI * 0.5
	_sprite(HEROS, int(60 + cos(a2) * 58.0), int(11 + sin(a2) * 13.0))
	_centre(texte, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
	_centre(_format(valeur), 16, JAUNE)


func _anim_reinjection(t: float, texte: String, c: Color) -> void:
	var y := lerpf(28.0, -4.0, clampf(t / 1.0, 0.0, 1.0))
	for k in 6:
		_ligne(112, y + 4 + k * 2, 112, y + 5 + k * 2, c.darkened(k * 0.15))
	_bille(112, y, 3.0)
	_texte(texte, 4, 6, c if int(t * 8.0) % 2 == 0 else Color.WHITE, 2)
	_texte("CONTINUE ?  OUI !", 4, 23, CYAN)


func _anim_rampe(t: float, c: Color, valeur: int) -> void:
	for cote in [10, 117]:
		for k in 4:
			var y := int(fposmod(30.0 - t * 40.0 - k * 9.0, 40.0)) - 4
			for d in 5:
				_px(cote - d, y + d, c)
				_px(cote + d, y + d, c)
	_centre("WARP", 3, c, 2)
	if valeur > 0:
		_centre("%d / 8 EXTRA BALL" % valeur, 23, JAUNE)


func _anim_combo(t: float, texte: String, c: Color, valeur: int) -> void:
	_explosion(64.0, 16.0, fmod(t, 0.6), ROSE)
	var e := 2 if t > 0.1 else 1
	var cc := c if int(t * 12.0) % 2 == 0 else Color.WHITE
	_centre(texte, 3, cc, e)
	_centre("COMBO +%s" % _format(5000 * valeur), 23, CYAN)


func _anim_pieces(t: float, c: Color, valeur: int) -> void:
	for k in 8:
		var x := 8 + k * 15
		var y := 30 - int(fposmod(t * 50.0 + k * 7.0, 36.0))
		_sprite(PIECE, x, y)
	_centre("%d PIECES" % valeur, 4, c, 2)
	_centre("100 = EXTRA BALL", 23, CYAN)
