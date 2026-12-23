extends "res://scripts/ecran_dmd.gd"

const FEU := Color(1.0, 0.33, 0.06)
const OR := Color(1.0, 0.8, 0.22)
const ROUGE := Color(1.0, 0.12, 0.06)
const VERT := Color(0.4, 1.0, 0.35)
const BLEU := Color(0.25, 0.65, 1.0)
const MAUVE := Color(0.7, 0.35, 1.0)
const IVOIRE := Color(1.0, 0.92, 0.75)
const GRIS := Color(0.45, 0.42, 0.42)

const HAUT := [
	"..........y..y..............",
	"........yy.yy...............",
	".....yyyyrrrr...............",
	"...yyy.rrrrrrrr.............",
	".......rrrrkeerrrr..........",
	"......rrrrreerrrrrrrrr..r...",
	".....rrrrrrrrrrrrrrrrrrrrr..",
	"....rrrrrrrrrrrrrrrrrrrrrrr.",
	"...rrrrrrrrrwrwrrwrrwrwrrrr.",
	"..rrrrrrrrr.w.w..w..w.w.wr..",
	".rrrrrrrrr..............w...",
]
const BAS := [
	"rrrrrrrrr....w.w..w..w......",
	"rrrrrrrrrrr.rwrwrrwrrw......",
	"rrrrrrr.rrrrrrrrrrrrrrr.....",
	"rrrrrr....rrrrrrrrrrrr......",
]
const EPEE := [
	"......w",
	".....ww",
	"....ww.",
	"...ww..",
	"y.ww...",
	".yw....",
	".byy...",
	"b......",
]
const CHEVALIER := [
	"..gg...",
	".gggg..",
	".gkkg..",
	".gggg.w",
	"rrrrr.w",
	"rrrrrgw",
	"rrrr.yy",
	".gg.g..",
	".g..g..",
]

var palette := {}
var etincelles := []


func preparer(table: Node3D, j) -> void:
	super.preparer(table, j)
	palette = {"r": ROUGE, "y": OR, "e": Color(1, 0.9, 0.2), "k": Color(0.05, 0, 0), "w": IVOIRE, "b": Color(0.5, 0.25, 0.1), "g": GRIS}
	for k in 26:
		etincelles.append(Vector3(randf() * L, randf() * H, randf_range(5.0, 18.0)))


func _durees_table() -> Dictionary:
	return {"lettre": 1.5, "gueule": 2.4, "classe": 1.5, "legende": 3.4, "herse": 1.5, "de": 1.75, "resultat": 1.5,
		"critique": 2.4, "gelee": 1.8, "indigestion": 3.2, "lieu": 2.2, "combat": 2.6, "vaincu": 3.4, "achat": 2.2}


func _sprite(lignes: Array, x0: int, y0: int, echelle: int = 1, teinte: float = 1.0) -> void:
	for y in lignes.size():
		var ligne: String = lignes[y]
		for x in ligne.length():
			if ligne[x] == ".":
				continue
			var c: Color = palette.get(ligne[x], IVOIRE) * teinte
			image.fill_rect(Rect2i(x0 + x * echelle, y0 + y * echelle, echelle, echelle), c)


func _braises(intensite: float) -> void:
	for e in etincelles:
		var y := fposmod(e.y - temps * e.z, H)
		_px(int(e.x + sin(temps * 2.0 + e.y) * 2.0), int(y), FEU * intensite * (y / H))


func _flammes(hauteur: float, intensite: float = 1.0) -> void:
	for x in L:
		var h := hauteur * (0.55 + 0.25 * sin(x * 0.31 + temps * 7.0) + 0.2 * sin(x * 0.83 - temps * 11.0) + 0.15 * sin(x * 0.13 + temps * 3.0))
		for k in int(h):
			var t := k / maxf(h, 1.0)
			_px(x, H - 1 - k, Color(1.0, lerpf(0.85, 0.08, t), lerpf(0.25, 0.0, t)) * intensite)


func _degrade_feu() -> Callable:
	return func(px: int, py: int) -> Color:
		var t := 0.5 + 0.5 * sin(px * 0.17 + py * 0.5 - temps * 6.0)
		return OR.lerp(ROUGE, t * 0.8)


func _dragon(x: int, y: int, ouvert: float, crache: bool = false) -> void:
	var d := int(ouvert * 5.0)
	_sprite(BAS, x, y + 11 + d)
	_sprite(HAUT, x, y)
	if ouvert > 0.2:
		image.fill_rect(Rect2i(x + 1, y + 11, 9, d), ROUGE)
	if crache:
		for k in 90:
			var t := randf()
			var px := x + 24 + t * (L - x - 24)
			var py := y + 12 + d * 0.5 + randf_range(-1.0, 1.0) * (1.0 + t * 9.0)
			_px(int(px), int(py), Color(1.0, randf_range(0.2, 0.9), 0.1))
			_px(int(px) + 1, int(py), Color(1.0, randf_range(0.2, 0.7), 0.05))


func _fond_jeu() -> void:
	_braises(0.6)


func _dessiner_jeu() -> void:
	_fond_jeu()
	_texte("%d PO" % jeu.pieces_or, 2, 1, OR)
	var b := "BALLE %d" % mini(jeu.balle, 3)
	_texte(b, L - 2 - _largeur(b), 1, IVOIRE * 0.8)
	_centre(_format(jeu.score), 10, FEU, 2 if _largeur(_format(jeu.score), 2) <= L else 1, _degrade_feu())
	if jeu.legende():
		var reste := int(ceil(jeu.fin_legende - jeu.temps))
		_centre("LEGENDE X3  %d" % reste, 25, OR if int(temps * 4.0) % 2 == 0 else OR * 0.5)
	elif jeu.multibille:
		var pret: bool = jeu.super_pret and int(temps * 3.0) % 2 == 0
		_centre("TIRE DANS LA GUEULE" if pret else "JACKPOT : RAMPES", 25, OR if pret else BLEU)
	else:
		for k in 6:
			_texte("BRAISE"[k], 2 + k * 7, 25, FEU if jeu.lettres[k] else FEU * 0.18)
		for k in jeu.billes_lock.size():
			_bille(L - 6 - k * 8, 28, 2.5)
		if jeu.temps < jeu.fin_ball_save and int(temps * 4.0) % 2 == 0:
			_centre("SAVE", 25, VERT)
		elif jeu.gueule_ouverte and int(temps * 3.0) % 2 == 0:
			_texte("GUEULE", 50, 25, ROUGE)
		elif jeu.herse_ouverte and int(temps * 3.0) % 2 == 0:
			_texte("DONJON", 50, 25, OR)
		elif jeu.bonus_mult > 1:
			_texte("X%d" % jeu.bonus_mult, 58, 25, OR)


func _dessiner_attente() -> void:
	var scene := int(temps / 4.0) % 5
	var t := fmod(temps, 4.0)
	if scene == 0:
		_flammes(11.0, 0.8)
		_centre("L'ANTRE", 0, FEU, 2, _degrade_feu())
		_centre("DU DRAGON", 15, FEU, 2, _degrade_feu())
	elif scene == 1:
		_braises(1.0)
		_dragon(4, 6, clampf((t - 0.8) * 3.0, 0.0, 1.0), t > 1.5 and t < 3.4)
		if t < 1.5:
			_sprite(CHEVALIER, L - 14, 16)
	elif scene == 2:
		_de(26, 16, 13.0, int(temps * 8.0) % 20 + 1)
		_texte("LANCE LE DE", 50, 4, OR)
		_texte("DU DONJON", 50, 14, IVOIRE)
		_texte("20 = EXTRA", 50, 24, VERT)
	elif scene == 3:
		_braises(0.6)
		_centre("APPUIE SUR START", 2, FEU if int(temps * 2.0) % 2 == 0 else OR)
		_centre("MEILLEUR SCORE", 12, IVOIRE * 0.8)
		_centre(_format(jeu.meilleur_score), 22, OR)
	else:
		_braises(0.4)
		var message := "B-R-A-I-S-E OUVRE LA GUEULE : 3 PASSAGES = DRAGON VAINCU     3 COUPS SUR LA HERSE = DE A 20 FACES     3 BILLES GOBEES = INDIGESTION     5 CLASSES = LEGENDE X3     100 PO = UN OBJET A L'ECHOPPE     "
		_texte(message, L - int(t * 300.0), 12, OR)


func _de(cx: float, cy: float, r: float, n: int, a: float = 0.0, c: Color = ROUGE) -> void:
	var ext := []
	var inte := []
	for k in 6:
		var w := a + TAU * k / 6.0 - PI / 2.0
		ext.append(Vector2(cx + cos(w) * r, cy + sin(w) * r))
	for k in 3:
		var w2 := a + TAU * k / 3.0 - PI / 2.0
		inte.append(Vector2(cx + cos(w2) * r * 0.62, cy + sin(w2) * r * 0.62))
	for k in 6:
		var p: Vector2 = ext[k]
		var q: Vector2 = ext[(k + 1) % 6]
		_ligne(p.x, p.y, q.x, q.y, c)
		var i: Vector2 = inte[k / 2]
		_ligne(p.x, p.y, i.x, i.y, c * 0.55)
		if k % 2 == 1:
			var i2: Vector2 = inte[((k + 1) / 2) % 3]
			_ligne(p.x, p.y, i2.x, i2.y, c * 0.55)
	for k in 3:
		var p2: Vector2 = inte[k]
		var q2: Vector2 = inte[(k + 1) % 3]
		_ligne(p2.x, p2.y, q2.x, q2.y, c * 0.8)
	var s := str(n)
	_texte(s, int(cx - _largeur(s) / 2.0), int(cy - 3), OR)


func _anim_table(t: float, type: String, texte: String, c: Color, valeur: int) -> bool:
	match type:
		"lettre":
			_anim_lettre(t, valeur)
		"gueule":
			_dragon(2, 5, clampf(t * 2.0, 0.0, 1.0), t > 0.8)
			if t > 0.5 and int(t * 6.0) % 2 == 0:
				_texte("GUEULE", 74, 1, OR)
				_texte("OUVERTE", 74, 24, OR)
		"classe":
			_anim_classe(t, texte, valeur)
		"legende":
			_flammes(12.0, 0.7)
			_sprite(EPEE, 4, 2, 2)
			_sprite(EPEE, L - 20, 2, 2)
			_centre(texte, 3, c, 2, _degrade_feu(), int(t * 14.0))
			if t > 0.9:
				_centre("POINTS X3 - 40 S", 22, IVOIRE)
		"herse":
			_anim_herse(t, texte, c, valeur)
		"de":
			var ralenti := pow(clampf(t / 1.5, 0.0, 1.0), 0.5)
			var n := valeur if t > 1.35 else int(hash(int(ralenti * 26.0))) % 20 + 1
			_de(64 + sin(t * 9.0) * 26.0 * (1.0 - ralenti), 16, 15.0, absi(n), ralenti * 14.0 if t < 1.35 else 0.0, OR if t > 1.35 else ROUGE)
		"resultat":
			_de(17, 16, 14.0, jeu.dernier_de, 0.0, c)
			_texte(texte, 36, 5, c)
			_texte(_format(valeur), 36, 18, IVOIRE)
		"critique":
			for k in 14:
				var a := TAU * k / 14.0 + t
				_ligne(64 + cos(a) * 14.0, 16 + sin(a) * 8.0, 64 + cos(a) * 80.0, 16 + sin(a) * 45.0, OR * 0.35)
			_de(20, 16, 15.0, 20, 0.0, OR if int(t * 8.0) % 2 == 0 else Color.WHITE)
			_texte("CRITIQUE", 38, 2, ROUGE, 1)
			_texte("500000", 38, 14, OR, 2)
		"gelee":
			_anim_gelee(t, texte, c, valeur)
		"indigestion":
			_anim_gelee(t, "", c, 3 if t < 1.0 else 0)
			if t > 1.0:
				for k in 3:
					_bille(24.0 + (t - 1.0) * 60.0 - k * 16.0, 27.0 - absf(sin(t * 7.0 + k)) * 5.0, 2.5)
			_texte("INDIGESTION", 46, 4, c.lightened(0.3))
			if t > 0.7:
				_texte("3 BILLES", 54, 15, IVOIRE)
		"lieu":
			_anim_lieu(t, texte, valeur)
		"combat":
			_dragon(2, 5, 0.5 + 0.5 * sin(t * 9.0), t > 1.0 and t < 2.0)
			if t < 1.0 or t > 1.9:
				_texte("COMBAT %d/3" % valeur, 66, 2, IVOIRE)
				_sprite(CHEVALIER, 104, 14, 1)
			elif int(t * 8.0) % 2 == 0:
				_centre(texte, 1, OR)
		"vaincu":
			_flammes(8.0, 0.5)
			var chute := int(clampf((t - 0.8) * 20.0, 0.0, 32.0))
			if t < 2.2:
				_dragon(4 + int(sin(t * 50.0) * 1.5), 5 + chute, 0.6)
				_sprite(EPEE, 40, 4 + mini(chute, 8), 1)
			_centre(texte if t > 1.2 else "", 1, OR, 1)
			if t > 1.6:
				_centre(_format(valeur), 13, OR, 2, _degrade_feu())
		"achat":
			_texte("ECHOPPE", 2, 2, OR * 0.7)
			_centre(texte, 12, c)
			_centre(jeu.OBJETS[valeur][1], 23, IVOIRE)
			for k in 6:
				_cercle(L - 8 - (k % 3) * 7, 5 + int(fposmod(t * 14.0 + k * 5.0, 12.0)), 2.0, OR, true)
		_:
			return false
	return true


func _anim_lettre(t: float, valeur: int) -> void:
	_flammes(6.0, 0.5)
	var x0 := int((L - _largeur("BRAISE", 2)) / 2.0)
	for k in 6:
		var c := FEU if jeu.lettres[k] else FEU * 0.16
		if k == valeur:
			c = Color.WHITE if int(t * 10.0) % 2 == 0 else OR
		_texte("BRAISE"[k], x0 + k * 12, 7, c, 2)


func _anim_classe(t: float, texte: String, valeur: int) -> void:
	for k in 5:
		var x := 12 + k * 24
		var c: Color = [ROUGE, BLEU, VERT, OR, MAUVE][k]
		if not jeu.classes[k]:
			c *= 0.18
		elif k == valeur and int(t * 8.0) % 2 == 0:
			c = Color.WHITE
		for y in 12:
			var demi := 6 if y < 7 else 6 - (y - 6)
			image.fill_rect(Rect2i(x + 4 - demi, 18 + y, demi * 2, 1), c)
	_centre(texte, 1, OR, 2 if _largeur(texte, 2) <= L else 1)


func _anim_herse(t: float, texte: String, c: Color, valeur: int) -> void:
	var leve := 0 if valeur > 0 else int(clampf(t * 24.0, 0.0, 22.0))
	var dx := int(sin(t * 60.0) * 2.0 * clampf(0.5 - t, 0.0, 0.5) * 2.0)
	image.fill_rect(Rect2i(2, 3, 34, 29), GRIS * 0.55)
	image.fill_rect(Rect2i(8, 10, 22, 22), Color(0.35, 0.12, 0.02))
	for k in 5:
		image.fill_rect(Rect2i(9 + k * 5 + dx, 10, 1, maxi(0, 22 - leve)), IVOIRE * 0.8)
	for k in 4:
		if 13 + k * 5 < 32 - leve:
			image.fill_rect(Rect2i(8 + dx, 13 + k * 5, 22, 1), IVOIRE * 0.6)
	for k in 4:
		image.fill_rect(Rect2i(2 + k * 10, 0, 5, 3), GRIS * 0.55)
	_texte(texte, 42, 12, c if int(t * 6.0) % 2 == 0 else IVOIRE)


func _anim_gelee(t: float, texte: String, c: Color, valeur: int) -> void:
	for y in range(4, 30):
		var o := sin(y * 0.5 + t * 8.0) * 1.6
		for x in 32:
			var bord := x < 2 or x > 29 or y < 6
			_px(int(5 + x + o), y, c * (0.8 if bord else 0.32 + 0.08 * sin(x * 0.7 + y + t * 5.0)))
	for k in valeur:
		_bille(12 + k * 9, 17 + sin(t * 4.0 + k) * 2.0, 3.0)
	if texte != "":
		_texte(texte, 42, 12, c.lightened(0.3) if int(t * 6.0) % 2 == 0 else c)


func _anim_lieu(t: float, texte: String, valeur: int) -> void:
	var pts := [Vector2(12, 25), Vector2(36, 17), Vector2(62, 24), Vector2(88, 16), Vector2(114, 22)]
	image.fill_rect(Rect2i(0, 11, L, 21), Color(0.20, 0.11, 0.03))
	for k in 4:
		var a: Vector2 = pts[k]
		var b: Vector2 = pts[k + 1]
		for i in 9:
			var p := a.lerp(b, i / 9.0)
			if i % 2 == 0:
				_px(int(p.x), int(p.y), ROUGE if k < valeur - 1 else ROUGE * 0.35)
	for k in 5:
		_cercle(pts[k].x, pts[k].y, 2.5, OR if k < valeur else OR * 0.3, k < valeur)
	var i0 := maxi(0, valeur - 2)
	var h: Vector2 = pts[i0].lerp(pts[valeur - 1], clampf(t / 1.0, 0.0, 1.0))
	_sprite(CHEVALIER, int(h.x) - 3, int(h.y) - 11 - int(absf(sin(t * 10.0)) * 2.0) * int(t < 1.0))
	_centre(texte, 1, OR if int(t * 6.0) % 2 == 0 else IVOIRE)
