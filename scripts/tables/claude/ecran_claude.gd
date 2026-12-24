extends "res://scripts/ecran_dmd.gd"

const ARGILE := Color(1.0, 0.45, 0.25)
const CREME := Color(1.0, 0.92, 0.76)
const OR := Color(1.0, 0.78, 0.3)
const SAUGE := Color(0.55, 0.9, 0.62)
const BLEU := Color(0.45, 0.68, 1.0)
const ROSE := Color(1.0, 0.5, 0.62)
const RAYONS := [1.0, 0.7, 0.9, 0.6, 1.0, 0.72, 0.86, 0.64, 0.96, 0.74, 0.88, 0.6]
const FINS := ["POEME TERMINE", "CODE LIVRE", "ENQUETE BOUCLEE", "CONTE FINI"]
const MESSAGE := "ALLUME C-L-A-U-D-E PUIS VISE L'ALLEE DE LIVRES : UNE DEMANDE COMMENCE     POEME, CODE, ENQUETE, CONTE : 4 DEMANDES = MERCI, 3 BILLES     10 JETONS = COMPACTION, 2 BILLES     3 CIBLES ? = LE TIROIR A OUTILS S'OUVRE     3 GRUES = UN VOEU AU THE     O-U-I = LE TEMPS RALENTIT     "


func _durees_table() -> Dictionary:
	return {"lettre": 1.4, "idee": 2.6, "pensee": 1.4, "demande": 3.0, "progres": 1.5, "fait": 3.2, "mode": 3.6,
		"compaction": 3.2, "grue": 1.7, "voeu": 2.8, "the": 6.6, "outil": 2.5, "ralenti": 1.2, "oui": 1.6}


func _degrade() -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.11 + py * 0.4 - temps * 2.5)
		return ARGILE.lerp(CREME, t * 0.55)


func _tape(texte: String, t: float, vitesse: float = 16.0) -> int:
	return clampi(int(t * vitesse), 0, texte.length())


func _etincelle(cx: float, cy: float, r: float, a: float, c: Color) -> void:
	if r < 1.0:
		return
	for k in 12:
		var w := a + TAU * k / 12.0
		var lg: float = r * float(RAYONS[k])
		var dx := cos(w)
		var dy := sin(w)
		_ligne(cx + dx * r * 0.28, cy + dy * r * 0.28, cx + dx * lg, cy + dy * lg, c)
		if r >= 9.0:
			_ligne(cx + dx * r * 0.28 - dy, cy + dy * r * 0.28 + dx, cx + dx * lg * 0.9 - dy, cy + dy * lg * 0.9 + dx, c * 0.8)
	_cercle(cx, cy, maxf(1.0, r * 0.2), c, true)


func _tri(a: Vector2, b: Vector2, c: Vector2, couleur: Color) -> void:
	var aire := (b - a).cross(c - a)
	if absf(aire) < 0.01:
		return
	for y in range(int(floor(minf(a.y, minf(b.y, c.y)))), int(ceil(maxf(a.y, maxf(b.y, c.y)))) + 1):
		for x in range(int(floor(minf(a.x, minf(b.x, c.x)))), int(ceil(maxf(a.x, maxf(b.x, c.x)))) + 1):
			var p := Vector2(x, y)
			if (b - a).cross(p - a) / aire >= -0.02 and (c - b).cross(p - b) / aire >= -0.02 and (a - c).cross(p - c) / aire >= -0.02:
				_px(x, y, couleur)


func _grue(cx: float, cy: float, s: float, aile: float, c: Color) -> void:
	_tri(Vector2(cx - 3.0 * s, cy), Vector2(cx - 1.0 * s, cy + 0.8 * s), Vector2(cx - 7.0 * s, cy - 3.0 * s), c * 0.6)
	_tri(Vector2(cx + 3.0 * s, cy), Vector2(cx + 1.5 * s, cy + 0.9 * s), Vector2(cx + 6.5 * s, cy - 3.5 * s), c * 0.8)
	_ligne(cx + 6.5 * s, cy - 3.5 * s, cx + 8.5 * s, cy - 2.4 * s, c)
	_tri(Vector2(cx - 3.0 * s, cy), Vector2(cx + 3.0 * s, cy), Vector2(cx, cy + 2.2 * s), c * 0.7)
	_tri(Vector2(cx - 2.4 * s, cy), Vector2(cx + 2.4 * s, cy), Vector2(cx - 0.6 * s, cy - 6.0 * s * aile), c)


func _tasse(cx: int, cy: int, c: Color, t: float) -> void:
	var demi := [8, 8, 8, 7, 7, 6, 5, 3]
	for k in demi.size():
		var d: int = demi[k]
		image.fill_rect(Rect2i(cx - d, cy + k, d * 2 + 1, 1), OR * 0.8 if k == 0 else c)
	for k in 4:
		_px(cx + 9 + (1 if k == 1 or k == 2 else 0), cy + 1 + k, c)
	image.fill_rect(Rect2i(cx - 10, cy + 9, 21, 1), c * 0.6)
	for k in 2:
		for y in 6:
			var x := cx - 3 + k * 6 + int(round(sin(y * 0.9 + t * 4.0 + k * 2.0) * 1.3))
			_px(x, cy - 2 - y, CREME * (0.6 - y * 0.08))


func _sablier(cx: int, cy: int, c: Color, niveau: float) -> void:
	image.fill_rect(Rect2i(cx - 7, cy - 10, 15, 1), c)
	image.fill_rect(Rect2i(cx - 7, cy + 10, 15, 1), c)
	var n := clampf(niveau, 0.0, 1.0)
	for k in 9:
		var d := 6 - int(k * 6 / 9.0)
		_px(cx - d, cy - 9 + k, c)
		_px(cx + d, cy - 9 + k, c)
		_px(cx - d, cy + 9 - k, c)
		_px(cx + d, cy + 9 - k, c)
		if d > 1:
			if k >= 2 + int(n * 6.0):
				image.fill_rect(Rect2i(cx - d + 1, cy - 9 + k, d * 2 - 1, 1), OR * 0.8)
			if k < 1 + int(n * 6.0):
				image.fill_rect(Rect2i(cx - d + 1, cy + 9 - k, d * 2 - 1, 1), OR * 0.8)
	if n < 1.0 and int(temps * 12.0) % 2 == 0:
		image.fill_rect(Rect2i(cx, cy - 1, 1, 8), OR)


func _jauge(x: int, y: int, n: int, c: Color) -> void:
	for k in 10:
		image.fill_rect(Rect2i(x + k * 4, y, 3, 5), c if k < n else c * 0.16)


func _fond_jeu() -> void:
	for e in etoiles:
		var p: Vector3 = e
		var v := 0.10 + 0.09 * sin(temps * (1.0 + p.z * 2.0) + p.x)
		_px(int(p.x), int(p.y), Color(v * 0.8, v * 0.9, v * 1.5))


func _dessiner_jeu() -> void:
	_fond_jeu()
	_jauge(2, 2, jeu.jetons, BLEU)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, CREME * 0.8)
	var s := _format(jeu.score)
	_centre(s, 10, ARGILE, 2 if _largeur(s, 2) <= L else 1, _degrade())
	if jeu.ralenti():
		var reste := clampf((jeu.fin_ralenti - jeu.temps) / jeu.DUREE_RALENTI, 0.0, 1.0)
		_centre("PRENDS TON TEMPS  X2", 24, SAUGE)
		image.fill_rect(Rect2i(0, 31, int(L * reste), 1), SAUGE * 0.6)
		return
	if jeu.multibille:
		var pret: bool = jeu.super_pret and int(temps * 3.0) % 2 == 0
		_centre("EUREKA : L'ALLEE" if pret else "BELLE IDEE : RAMPES", 24, ARGILE if pret else OR)
		return
	for k in 6:
		_texte("CLAUDE"[k], 2 + k * 7, 24, ARGILE if jeu.lettres[k] else ARGILE * 0.2)
	var droite := ""
	var cd := CREME
	var clignote := int(temps * 3.0) % 2 == 0
	if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
		droite = "PROTEGEE"
		cd = SAUGE
	elif is_instance_valid(jeu.bille_pensee):
		droite = "JE PENSE" + ".".repeat(int(temps * 4.0) % 4)
		cd = ARGILE
	elif jeu.demande >= 0:
		var i: int = jeu.demande
		cd = jeu.COULEURS[i]
		if i == 1:
			droite = "TESTS !" if jeu.etape_code == 1 else "BUGS %d/%d" % [jeu.progres, jeu.BUGS]
		else:
			droite = "%s %d/%d" % [jeu.DEMANDES[i], jeu.progres, jeu.BUTS[i]]
	elif jeu.pensee_prete:
		droite = "> L'ALLEE" if clignote else ""
		cd = ARGILE
	elif jeu.voeu_pret:
		droite = "VOEU : THE" if clignote else ""
		cd = ROSE
	elif jeu.bonus_mult > 1:
		droite = "X%d" % jeu.bonus_mult
		cd = OR
	_texte(droite, L - 2 - _largeur(droite), 24, cd)


func _dessiner_attente() -> void:
	var cycle := fmod(temps, 20.0)
	_fond_jeu()
	if cycle < 4.0:
		_etincelle(19.0, 16.0, 13.0, temps * 0.6, ARGILE)
		_texte("CLAUDE", 46, 3, ARGILE, 2, _degrade())
		var m := "BONJOUR !"
		var n := _tape(m, cycle - 0.6)
		_texte(m, 46, 22, CREME, 1, Callable(), n)
		if n < m.length() or int(temps * 3.0) % 2 == 0:
			image.fill_rect(Rect2i(46 + n * 6, 22, 4, 7), CREME * 0.7)
	elif cycle < 8.0:
		var t := cycle - 4.0
		var m1 := "ON FAIT UNE PARTIE ?"
		_centre(m1, 6, CREME, 1, Callable(), _tape(m1, t))
		if t > 1.6 and int(temps * 2.0) % 2 == 0:
			_centre("APPUIE SUR START", 19, ARGILE)
	elif cycle < 12.0:
		var t2 := cycle - 8.0
		_grue(fposmod(t2 * 38.0, L + 40.0) - 20.0, 8.0 + sin(t2 * 3.0) * 1.5, 1.0, sin(temps * 9.0), CREME)
		_centre("MEILLEUR SCORE", 13, CREME * 0.8)
		_centre(_format(jeu.meilleur_score), 23, OR)
	else:
		_texte(MESSAGE, L - int((cycle - 12.0) * 170.0), 12, CREME)


func _anim_game_over(t: float, _c: Color, valeur: int, _duree: float) -> void:
	_fond_jeu()
	var m := "MERCI D'AVOIR JOUE"
	_centre(m, 3, CREME, 1, Callable(), _tape(m, t, 14.0))
	if t > 1.5:
		var s := _format(valeur)
		_centre(s, 15, ARGILE, 2 if _largeur(s, 2) <= L else 1, _degrade())


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"lettre":
			_fond_jeu()
			var x0 := int((L - _largeur("CLAUDE", 2)) / 2.0)
			for k in 6:
				var cc: Color = ARGILE if jeu.lettres[k] else ARGILE * 0.18
				if k == valeur:
					cc = Color.WHITE if int(t * 10.0) % 2 == 0 else OR
				_texte("CLAUDE"[k], x0 + k * 12, 4, cc, 2)
			var manque: int = jeu.lettres.count(false)
			if manque > 0:
				_centre("ENCORE %d" % manque, 23, CREME * 0.7)
		"idee":
			_etincelle(19.0, 16.0, clampf(t * 26.0, 0.0, 13.0), t * 2.5, ARGILE if int(t * 8.0) % 2 == 0 else OR)
			_texte(texte, 42, 3, CREME, 1, Callable(), _tape(texte, t - 0.3, 20.0))
			if t > 1.1:
				_texte("VISE L'ALLEE", 42, 14, ARGILE)
				_texte("DE LIVRES", 42, 23, ARGILE)
		"pensee":
			_etincelle(14.0, 16.0, 9.0, t * 6.0, ARGILE)
			_texte(texte, 32, 6, c)
			_texte("+" + _format(valeur), 32, 18, OR)
		"demande":
			_fond_jeu()
			_centre("NOUVELLE DEMANDE", 1, CREME * 0.7)
			_centre(texte, 10, c, 2, Callable(), _tape(texte, t - 0.3, 14.0))
			if t > 1.2:
				_centre(String(jeu.CONSIGNES[valeur]), 25, CREME)
		"progres":
			var e := _gros_ou_petit(texte)
			_centre(texte, 4 if e == 2 else 8, c if int(t * 6.0) % 2 == 0 else CREME, e)
			var lg := int(clampf(t / 0.8, 0.0, 1.0) * 100.0)
			image.fill_rect(Rect2i(14, 27, lg, 1), c * 0.7)
			_ligne(14 + lg, 26, 18 + lg, 20, CREME)
		"fait":
			for k in 14:
				var a := TAU * k / 14.0 + t * 0.8
				_ligne(64 + cos(a) * 16.0, 16 + sin(a) * 9.0, 64 + cos(a) * 80.0, 16 + sin(a) * 45.0, c * 0.22)
			var i: int = maxi(0, jeu.DEMANDES.find(texte))
			_centre(String(FINS[i]), 3, c if int(t * 8.0) % 2 == 0 else Color.WHITE)
			if t > 0.8:
				var s := "+" + _format(valeur)
				_centre(s, 15, OR, 2 if _largeur(s, 2) <= L else 1)
		"mode":
			if texte == "MERCI":
				_etincelle(64.0, 16.0, clampf(t * 40.0, 0.0, 34.0), t * 0.9, ARGILE * 0.3)
				_centre(texte, 4, ARGILE, 2, _degrade(), _tape(texte, t - 0.2, 8.0))
				if t > 1.3:
					_centre("3 BILLES POUR TOI", 23, CREME if int(t * 4.0) % 2 == 0 else OR)
			else:
				_centre(texte, 2, c, 1, Callable(), _tape(texte, t, 20.0))
				for k in 2:
					var x := fposmod(t * 55.0 + k * 64.0, L + 10.0) - 5.0
					_bille(x, 26.0 - absf(sin(t * 6.0 + k * 1.6)) * 9.0)
				if t > 1.4 and int(t * 4.0) % 2 == 0:
					_centre("2 BILLES", 13, CREME)
		"compaction":
			var k2 := clampf((t - 0.5) / 0.8, 0.0, 1.0)
			for i2 in 10:
				var x2 := lerpf(15.0 + i2 * 10.0, 59.0, k2)
				image.fill_rect(Rect2i(int(x2), 1, int(lerpf(8.0, 10.0, k2)), 6), c if int(t * 8.0) % 2 == 0 or k2 >= 1.0 else c.lightened(0.4))
			if t > 1.3:
				_centre(texte, 9, c, 2)
				_centre("2 BILLES  BONUS X%d" % valeur, 25, CREME)
		"grue":
			_grue(22.0, 17.0 - sin(t * 4.0) * 2.0, 1.6, sin(t * 12.0), CREME)
			_texte(texte, 48, 6, c)
			if valeur >= 3:
				if int(t * 4.0) % 2 == 0:
					_texte("AU THE", 48, 19, CREME)
			else:
				for k3 in 3:
					_grue(56.0 + k3 * 22.0, 25.0, 0.8, 0.8, CREME if k3 < valeur else CREME * 0.2)
		"voeu":
			_grue(18.0 + t * 12.0, 22.0 - t * 5.0, 1.4, sin(t * 12.0), CREME)
			_centre("VOEU EXAUCE", 2, c)
			if t > 0.8:
				_centre(texte, 22, CREME if int(t * 5.0) % 2 == 0 else OR)
		"the":
			_anim_the(t, texte, c)
		"outil":
			_texte("TIROIR A OUTILS", 2, 1, CREME * 0.6)
			_centre(texte, 10, c, 2)
			if t > 0.6:
				_centre(String(jeu.OUTILS[valeur][1]), 25, CREME)
		"ralenti":
			_sablier(14, 16, c, t / 1.2)
			_texte(texte, 30, 6, c if int(t * 6.0) % 2 == 0 else CREME)
			_texte("POINTS X2", 30, 19, OR)
		"oui":
			_centre("OUI !", 2, c, 2, _degrade())
			_centre("BONUS X%d + RALENTI" % valeur, 22, CREME)
		_:
			return false
	return true


func _anim_the(t: float, texte: String, c: Color) -> void:
	var options := texte.split("|")
	if options.size() < 2:
		return
	var pris: int = jeu.dernier_cadeau
	var fini: bool = jeu.the.is_empty() or float(jeu.the.get("sortie", 0.0)) > 0.0
	_tasse(64, 15, CREME, t)
	var gauche := String(options[0])
	var droite := String(options[1])
	var cg := c
	var cd := c
	if fini:
		if not anim.has("raccourci"):
			anim["raccourci"] = true
			anim["duree"] = minf(float(anim["duree"]), t + 1.3)
		var choisi := String(jeu.CADEAUX[pris]) if pris >= 0 else ""
		var blanc := Color.WHITE if int(t * 8.0) % 2 == 0 else OR
		cg = blanc if choisi == gauche else c * 0.25
		cd = blanc if choisi == droite else c * 0.25
		_centre("BON CHOIX", 1, CREME)
	else:
		_centre("PAUSE THE", 1, CREME)
		var bascule := int(t * 2.5) % 2 == 0
		_texte("< GAUCHE", 1, 25, CREME if bascule else CREME * 0.4)
		_texte("DROITE >", L - 1 - _largeur("DROITE >"), 25, CREME * 0.4 if bascule else CREME)
	_texte(gauche, 1, 14, cg)
	_texte(droite, L - 1 - _largeur(droite), 14, cd)
