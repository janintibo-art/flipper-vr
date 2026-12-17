extends "res://scripts/jeu.gd"

const PAS := 6.25
const N_ST := 16
const X_DIV := 0.212
const Y_PORTE := 0.40
const Y_POINTE := -0.50
const X_CANAL := 0.030
const BANNIERES := [4, 8, 12]
const EAU := [3.0, 3.24]
const Y_TROU := 99.30
const ETAPES := ["LE VILLAGE", "LES MOULINS", "LA FORET", "LES DOUVES", "LES REMPARTS", "LA COUR", "LE DONJON", "LE DRAGON"]
const VITESSE_RUNE := 5.0
const DECEL := 1.15
const AMORTI := 0.1
const DUREE_GLISSE := 1.6
const FORCE_BATTE := 1.5
const COULEUR_OR := Color(1.0, 0.75, 0.2)

var station_vue := 0
var vue_y := 0.0
var glisse_depart := 0.0
var glisse_debut := -10.0
var station_max := 0
var reprise := 0
var mobiles: Array[Dictionary] = []
var volets := {}
var troncons := {}
var runes: Array[Dictionary] = []
var suiveur: Node3D
var suiveur_repos := Vector3.ZERO
var victoire := false
var chrono := 0.0
var chrono_actif := false
var dernier_rune := -10.0
var dernier_plouf := -10.0
var etages_vus := {}
var ailes: Array[Node3D] = []


func _preparer_table() -> void:
	var glisse := _materiau_physique(0.05, 0.0)
	var mur_lisse := _materiau_physique(0.35, 0.02)
	var bloc_mou := _materiau_physique(0.1, 0.0)
	for c in get_children():
		if not c is StaticBody3D:
			continue
		var nom := String(c.get_meta("nom", ""))
		if nom.begins_with("COL_PLATEAU"):
			(c as StaticBody3D).physics_material_override = glisse
		elif nom.begins_with("COL_BLOC"):
			(c as StaticBody3D).physics_material_override = bloc_mou
		elif nom.begins_with("COL_") and String(c.get_meta("type", "")) == "mur":
			(c as StaticBody3D).physics_material_override = mur_lisse
	for s in N_ST:
		var noeuds: Array[Node3D] = []
		for nom in ["TRONCON_%d" % s, "TRONCON_%d_D" % s]:
			var n := _noeud(nom)
			if n:
				noeuds.append(n)
		troncons[s] = noeuds
	for n in table.find_children("MOBILE_*", "Node3D", true, false):
		_creer_mobile(n as Node3D)
	for n in table.find_children("VOLET_*", "Node3D", true, false):
		if not String(n.name).ends_with("_PLAQUE") and not String(n.name).ends_with("_AXE"):
			volets[String(n.name)] = {"noeud": n, "repos": (n as Node3D).transform, "t": -10.0}
	for n in table.find_children("RUNE_*", "Node3D", true, false):
		var l := _loc((n as Node3D).global_position)
		runes.append({"x": l.x, "y": l.y, "nom": String(n.name)})
	for n in table.find_children("AILES_MOULIN_*", "Node3D", true, false):
		if not String(n.name).ends_with("_PALES"):
			ailes.append(n as Node3D)
	suiveur = _noeud("SUIVEUR")
	if suiveur:
		suiveur_repos = suiveur.global_position
	_reinitialiser_table()


func _reinitialiser_table() -> void:
	station_max = 0
	reprise = 0
	victoire = false
	chrono = 0.0
	chrono_actif = false
	etages_vus.clear()
	_viser_station(0, true)


func _loc(p: Vector3) -> Vector3:
	var rel := p - bas
	return Vector3(rel.dot(dir_droite), rel.dot(dir_haut), rel.dot(normale))


func _monde(x: float, y: float, z: float) -> Vector3:
	return bas + dir_droite * x + dir_haut * y + normale * z


func _creer_mobile(n: Node3D) -> void:
	var nom := String(n.name)
	var morceaux := nom.split("_")
	var type := morceaux[1]
	var corps := AnimatableBody3D.new()
	corps.sync_to_physics = false
	if type == "PONT":
		corps.collision_layer = 0
		corps.collision_mask = 0
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		var forme := CollisionShape3D.new()
		forme.shape = m.mesh.create_convex_shape(true, false)
		forme.transform = n.global_transform.affine_inverse() * m.global_transform
		corps.add_child(forme)
	add_child(corps)
	corps.global_transform = n.global_transform
	corps.physics_material_override = _materiau_physique(0.45, 0.1)
	corps.set_meta("type", "mobile")
	corps.set_meta("nom", nom)
	var s := int(morceaux[2]) if morceaux.size() > 2 and morceaux[2].is_valid_int() else N_ST - 1
	var k := int(morceaux[3]) if morceaux.size() > 3 and morceaux[3].is_valid_int() else 0
	var l := _loc(n.global_position)
	mobiles.append({"noeud": n, "corps": corps, "type": type, "repos": n.transform, "s": s, "k": k,
		"x": l.x, "y": l.y, "ouverture": 1.0, "angle": 0.0})


func _creer_battes() -> void:
	var mat_batte := _materiau_physique(0.25, 0.6)
	for n in table.find_children("BATTE_*", "MeshInstance3D", true, false):
		var v := n as MeshInstance3D
		var cle := String(v.name).trim_prefix("BATTE_")
		if cle.ends_with("_AXE") or cle.split("_").size() != 2:
			continue
		var forme := CollisionShape3D.new()
		forme.shape = v.mesh.create_convex_shape(true, false)
		var corps := AnimatableBody3D.new()
		corps.sync_to_physics = false
		corps.add_child(forme)
		add_child(corps)
		corps.global_transform = v.global_transform
		corps.physics_material_override = mat_batte
		battes[cle] = {
			"corps": corps,
			"visuel": v,
			"repos": v.global_transform,
			"angle": 0.0,
			"actif": false,
			"sens": 1.0 if cle.begins_with("G") else -1.0,
			"station": int(cle.split("_")[1]),
		}


func _maj_battes(delta: float) -> void:
	for cote in battes:
		var b: Dictionary = battes[cote]
		var actif := _batte_active(cote)
		var cible := ANGLE_BATTE if actif else 0.0
		var vitesse := VITESSE_MONTEE * FORCE_BATTE if actif else VITESSE_DESCENTE
		var angle: float = b["angle"]
		var etait_actif: bool = b["actif"]
		if not actif and not etait_actif and angle == 0.0:
			continue
		angle = move_toward(angle, cible, vitesse * delta)
		var repos: Transform3D = b["repos"]
		if int(b["station"]) == station_vue:
			if actif and not etait_actif:
				_vibrer(String(cote).left(1), 0.5)
				_son("batte_haut", repos.origin)
			elif etait_actif and not actif:
				_son("batte_bas", repos.origin, -6.0)
		b["actif"] = actif
		b["angle"] = angle
		var sens: float = b["sens"]
		var t := Transform3D(Basis(normale, angle * sens) * repos.basis, repos.origin)
		var corps: AnimatableBody3D = b["corps"]
		var visuel: Node3D = b["visuel"]
		corps.global_transform = t
		visuel.global_transform = t


func _creer_bumpers() -> void:
	var i := 1
	while true:
		var b := _noeud("BUMPER_%d" % i)
		if b == null:
			break
		var cyl := CylinderShape3D.new()
		cyl.radius = 0.030
		cyl.height = 0.05
		var forme := CollisionShape3D.new()
		forme.shape = cyl
		var corps := StaticBody3D.new()
		corps.add_child(forme)
		add_child(corps)
		corps.global_transform = Transform3D(b.global_transform.basis, b.global_position + normale * 0.025)
		corps.physics_material_override = _materiau_physique(0.2, 0.1)
		corps.set_meta("type", "bumper")
		corps.set_meta("index", i)
		chapeaux.append(_materiau_unique(_noeud("BUMPER_%d_CHAPEAU" % i) as MeshInstance3D))
		bumpers_pos.append(b.global_position)
		i += 1


func _creer_slings() -> void:
	for n in table.find_children("SLING_*_A", "Node3D", true, false):
		var cle := String(n.name).trim_prefix("SLING_").trim_suffix("_A")
		var a := (n as Node3D).global_position
		var c := _pos("SLING_%s_C" % cle)
		var station := int(cle.split("_")[1])
		var centre := _monde(0.0, station * PAS + 0.30, 0.0)
		var d := normale.cross(c - a).normalized()
		if d.dot(centre - a) < 0.0:
			d = -d
		slings[cle] = {"a": a, "dir": d}


func _bumper(corps: Node3D, b: RigidBody3D) -> void:
	var d := _dans_plan(b.global_position - corps.global_position)
	if d.length() < 0.001:
		d = dir_haut
	d = d.normalized().rotated(normale, randf_range(-0.15, 0.15))
	var v := _dans_plan(b.linear_velocity)
	b.linear_velocity = d * clampf(v.length() * 0.75, 1.1, 2.2)
	_ajouter_score(1000)
	var i: int = corps.get_meta("index")
	_son("bumper", corps.global_position)
	if i - 1 < chapeaux.size():
		_flash(chapeaux[i - 1], 5.0)


func _creer_bille() -> RigidBody3D:
	var b := super._creer_bille()
	b.linear_damp = 0.1
	return b


func _sling(corps: Node3D, b: RigidBody3D) -> void:
	var cle := String(corps.get_meta("nom")).trim_prefix("COL_SLING_")
	if not slings.has(cle):
		return
	var info: Dictionary = slings[cle]
	var a: Vector3 = info["a"]
	var d: Vector3 = info["dir"]
	if (b.global_position - a).dot(d) < 0.004:
		return
	b.linear_velocity = (d * randf_range(1.15, 1.45)).rotated(normale, randf_range(-0.25, 0.25))
	_ajouter_score(100)
	_son("sling", b.global_position)
	_vibrer(cle.left(1), 0.3)


func _lancer(force: float) -> void:
	if not en_jeu:
		demarrer_partie()
	_son("lanceur", depart, -2.0 + force * 3.0)
	var b := _bille_au_lanceur()
	if b:
		b.linear_velocity = dir_haut * lerpf(1.7, 3.0, force)
		_vibrer("D", 0.8)
		chrono_actif = true
		if fin_ball_save < temps:
			fin_ball_save = temps + DUREE_BALL_SAVE


func _servir_bille(auto: bool) -> void:
	_viser_station(0)
	super._servir_bille(auto)


func _maj_bille(b: RigidBody3D) -> void:
	if b.get_meta("etat") != "jeu" or b.freeze:
		return
	var l := _loc(b.global_position)
	var x := l.x
	var y := l.y
	var z := l.z
	if z < -0.05 or z > 0.2 or y > PAS * N_ST + 0.2 or y < -0.25 or absf(x) > limite_x:
		_replacer(b, _station_de(y))
		return
	if y < 0.05 and absf(x) < 0.12:
		_bille_perdue(b)
		return
	if _portes(b, x, y):
		l = _loc(b.global_position)
		x = l.x
		y = l.y
	b.set_meta("y_prec", y)
	_garder_hors_murs(b, x, z)
	_recherche_bille(b, x, y)
	_eau(b, x, y)
	_runes(b, x, y)
	_trone(b, x, y)
	_chute_reprise(b, y)
	_progression(y)


func _station_de(y: float) -> int:
	return clampi(int(floor((y - Y_PORTE) / PAS)), 0, N_ST - 1)


func _portes(b: RigidBody3D, x: float, y: float) -> bool:
	var yp := float(b.get_meta("y_prec", y))
	var v := b.linear_velocity
	var vy := v.dot(dir_haut)
	var s := int(round((y - Y_PORTE) / PAS))
	if s >= 0 and s < N_ST and absf(x) > X_DIV and (s > 0 or x > 0.0):
		var yg := s * PAS + Y_PORTE
		if vy > 0.0 and yp < yg and y >= yg:
			var cle := "VOLET_%d_%s" % [s, "G" if x < 0.0 else "D"]
			if volets.has(cle):
				volets[cle]["t"] = temps
			_son("couloir", b.global_position, -6.0, 1.3)
		elif vy < 0.0 and yp >= yg - 0.001 and y < yg + RAYON:
			var vx := v.dot(dir_droite)
			var vz := v.dot(normale)
			var cote := -signf(x)
			b.global_position = _monde(x, yg + RAYON + 0.0005, _loc(b.global_position).z)
			b.linear_velocity = dir_haut * absf(vy) * 0.2 + dir_droite * (cote * maxf(0.45, absf(vx) * 0.5)) + normale * minf(vz, 0.0)
			b.set_meta("y_prec", yg + RAYON + 0.0005)
			return true
	var sc := int(round((y - Y_POINTE) / PAS))
	if sc >= 1 and sc < N_ST and absf(x) < X_CANAL:
		var yc := sc * PAS + Y_POINTE
		if vy > 0.0 and yp <= yc + 0.001 and y > yc - RAYON:
			var cote2 := signf(x) if absf(x) > 0.002 else (1.0 if randf() < 0.5 else -1.0)
			var vit := maxf(0.4, _dans_plan(v).length() * 0.85)
			b.global_position = _monde(x, yc - RAYON - 0.0005, _loc(b.global_position).z)
			b.linear_velocity = (dir_droite * cote2 * 0.8 + dir_haut * 0.6) * vit
			b.set_meta("y_prec", yc - RAYON - 0.0005)
			_son("couloir", b.global_position, -8.0, 0.7)
			return true
	return false


func _eau(b: RigidBody3D, x: float, y: float) -> void:
	var s := int(floor(y / PAS))
	if s != 6 and s != 7:
		return
	var ys := y - s * PAS
	if ys < EAU[0] + 0.012 or ys > EAU[1] - 0.012:
		return
	for m in mobiles:
		if m["type"] == "PONT" and int(m["s"]) == s and float(m["ouverture"]) < 0.08:
			var demi := 0.065
			if absf(x - float(m["x"])) < demi - 0.004:
				return
	_plouf(b, s)


func _plouf(b: RigidBody3D, s: int) -> void:
	dernier_plouf = temps
	_son("plouf", b.global_position)
	_annoncer("plouf", "PLOUF !", Color(0.3, 0.7, 1.0))
	_replacer(b, s)


func _replacer(b: RigidBody3D, s: int) -> void:
	var cote := -1.0 if randf() < 0.5 else 1.0
	b.global_position = _monde(cote * 0.185, s * PAS + 0.34, RAYON + 0.002)
	b.linear_velocity = -dir_haut * 0.2
	b.angular_velocity = Vector3.ZERO
	b.set_meta("y_prec", s * PAS + 0.34)
	b.set_meta("immobile", 0.0)


func _runes(b: RigidBody3D, x: float, y: float) -> void:
	if temps - dernier_rune < 0.4:
		return
	var v := _dans_plan(b.linear_velocity)
	var vy := v.dot(dir_haut)
	if vy < 0.3:
		return
	for r in runes:
		if absf(x - float(r["x"])) < 0.05 and absf(y - float(r["y"])) < 0.035:
			dernier_rune = temps
			var s := _station_de(y)
			var nv := Vector3.ZERO
			if s == N_ST - 1:
				var vy0 := _vitesse_tir(Y_TROU - y, 0.8)
				var duree := log((DECEL + AMORTI * vy0) / (DECEL + AMORTI * 0.8)) / AMORTI
				nv = dir_haut * vy0 + dir_droite * (-x / duree)
			else:
				var vx := clampf(v.dot(dir_droite) * 0.1, -0.03, 0.03)
				nv = dir_haut * maxf(VITESSE_RUNE, vy) + dir_droite * vx
			b.linear_velocity = nv + normale * minf(0.0, b.linear_velocity.dot(normale))
			b.angular_velocity = Vector3.ZERO
			_son("rune", b.global_position)
			_ajouter_score(2000)
			_annoncer("rune", "ELAN", Color(0.4, 0.8, 1.0))
			return


func _vitesse_tir(dy: float, vf: float) -> float:
	var bas := vf
	var haut := 12.0
	for k in 40:
		var v0 := (bas + haut) * 0.5
		var d := (v0 - vf) / AMORTI - DECEL / (AMORTI * AMORTI) * log((DECEL + AMORTI * v0) / (DECEL + AMORTI * vf))
		if d < dy:
			bas = v0
		else:
			haut = v0
	return (bas + haut) * 0.5


func _trone(b: RigidBody3D, x: float, y: float) -> void:
	if victoire or absf(y - Y_TROU) > 0.03 or absf(x) > 0.03:
		return
	if Vector2(x, y - Y_TROU).length() < 0.021 and _dans_plan(b.linear_velocity).length() < 2.2:
		_victoire(b)


func _victoire(b: RigidBody3D) -> void:
	victoire = true
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = _monde(0.0, Y_TROU, RAYON - 0.01)
	_son("trou", b.global_position)
	var bonus := 1000000 + maxi(0, int(900.0 - chrono)) * 1000 + (NB_BILLES - balle + 1) * 250000
	if en_jeu:
		score += bonus
	chrono_actif = false
	_annoncer("victoire", "VICTOIRE", COULEUR_OR, bonus)
	_jingle("victoire", 0.0, 6.0)
	await get_tree().create_timer(7.0, false).timeout
	if is_instance_valid(b):
		_retirer_bille(b)
	en_jeu = false
	meilleur_score = maxi(meilleur_score, score)
	fin_partie_bloquee = temps + 2.0
	_annoncer("game_over", "FIN DE PARTIE", COULEUR_OR, score)
	_viser_station(0)
	super._servir_bille(false)


func _chute_reprise(b: RigidBody3D, y: float) -> void:
	if reprise <= 0:
		return
	if y < reprise * PAS + Y_POINTE - 0.06:
		_perte_reprise(b)


func _perte_reprise(b: RigidBody3D) -> void:
	var s := reprise
	if temps < fin_ball_save:
		_annoncer("save", "BALL SAVE", Color(0.3, 1.0, 0.5))
		_jingle("ball_save", -3.0, 1.0)
		_replacer(b, s)
		return
	_son("bille_perdue", b.global_position, -4.0)
	_jingle("bille_perdue", -6.0, 2.0)
	if not en_jeu:
		_replacer(b, s)
		return
	balle += 1
	if balle > NB_BILLES:
		_retirer_bille(b)
		_fin_partie()
		return
	_annoncer("banniere", "BALLE %d" % balle, Color(1.0, 0.55, 0.1), s)
	_viser_station(s)
	_replacer(b, s)
	fin_ball_save = temps + 4.0


func _fin_partie() -> void:
	en_jeu = false
	chrono_actif = false
	meilleur_score = maxi(meilleur_score, score)
	fin_partie_bloquee = temps + 3.0
	_annoncer("game_over", "GAME OVER", Color(1.0, 0.15, 0.1), score)
	_jingle("game_over", -2.0, 3.0)
	_viser_station(0)
	super._servir_bille(false)


func _bille_perdue(b: RigidBody3D) -> void:
	_viser_station(0)
	super._bille_perdue(b)


func _bonus_fin_balle() -> int:
	return station_max * 10000 + 1000


func _progression(y: float) -> void:
	var s := _station_de(y)
	if s > station_vue:
		_viser_station(s)
	elif s < station_vue and y < station_vue * PAS + Y_POINTE - 0.25:
		_viser_station(s)
	if s > station_max:
		station_max = s
		if en_jeu and not etages_vus.has(s):
			etages_vus[s] = true
			_ajouter_score(25000 * s)
			if s in BANNIERES:
				reprise = maxi(reprise, s)
				balle = maxi(1, balle - 1)
				_ajouter_score(100000)
				_annoncer("banniere", "BANNIERE", COULEUR_OR, s)
				_jingle("banniere", -2.0, 2.5)
			elif s % 2 == 0:
				_annoncer("etage", ETAPES[s / 2], Color(1.0, 0.8, 0.35), s)
				_jingle("etage", -3.0, 1.5)
			else:
				_annoncer("etage", "ETAGE %d" % (s + 1), Color(1.0, 0.8, 0.35), s)
				_jingle("etage", -5.0, 1.0)


func _viser_station(s: int, immediat: bool = false) -> void:
	if s == station_vue and not immediat:
		return
	station_vue = s
	if immediat:
		vue_y = s * PAS
		glisse_debut = -10.0
	else:
		glisse_depart = vue_y
		glisse_debut = temps
	_maj_troncons()


func _maj_troncons() -> void:
	var premier := mini(station_vue, int(floor(vue_y / PAS + 0.001)))
	for s in troncons:
		for n in troncons[s]:
			(n as Node3D).visible = int(s) >= premier


func decalage_vue() -> Vector3:
	return dir_haut * vue_y


func _maj_table_physique(delta: float) -> void:
	if chrono_actif and en_jeu:
		chrono += delta
	for m in mobiles:
		_maj_mobile(m)


func _maj_mobile(m: Dictionary) -> void:
	var n: Node3D = m["noeud"]
	var repos: Transform3D = m["repos"]
	var k: int = m["k"]
	var s: int = m["s"]
	match String(m["type"]):
		"MOULIN":
			var sens := (1.0 if s % 2 == 0 else -1.0) * (1.0 if k == 0 else -1.0)
			n.transform = repos * Transform3D(Basis(Vector3.UP, temps * 1.15 * sens), Vector3.ZERO)
		"FLEAU":
			var a := 1.3 * sin(TAU * temps / 3.0 + k * 1.9 + s)
			n.transform = repos * Transform3D(Basis(Vector3.UP, a), Vector3.ZERO)
		"HERSE":
			var periode := 4.4
			var phase := fmod(temps + k * periode * 0.5 + s * 0.7, periode) / periode
			var cible := 1.0 if phase < 0.62 else 0.0
			if cible < float(m["ouverture"]) and _bille_pres(float(m["y"]), 0.045):
				cible = float(m["ouverture"])
			m["ouverture"] = move_toward(float(m["ouverture"]), cible, get_physics_process_delta_time() * 1.6)
			n.transform = repos * Transform3D(Basis.IDENTITY, Vector3(0.0, 0.078 * float(m["ouverture"]), 0.0))
		"PONT":
			var periode := 4.2 if s == 6 else 3.6
			var phase := fmod(temps + (k * periode * 0.5 if s == 6 else 0.0), periode) / periode
			var cible := 1.0 if phase > (0.62 if s == 6 else 0.72) else 0.0
			if cible > float(m["ouverture"]) and _bille_sur(float(m["x"]), float(m["y"]) - 0.12, 0.08):
				cible = float(m["ouverture"])
			m["ouverture"] = move_toward(float(m["ouverture"]), cible, get_physics_process_delta_time() * 2.2)
			n.transform = repos * Transform3D(Basis(Vector3.RIGHT, -1.45 * float(m["ouverture"])), Vector3.ZERO)
		"DRAGON":
			n.transform = repos * Transform3D(Basis(Vector3.UP, 0.25 * sin(TAU * temps / 4.6 + 1.0)), Vector3(0.17 * sin(TAU * temps / 4.6), 0.0, 0.0))
	var corps: AnimatableBody3D = m["corps"]
	corps.global_transform = n.global_transform


func _bille_pres(y: float, marge: float) -> bool:
	for b in billes:
		if is_instance_valid(b) and b.get_meta("etat") == "jeu":
			if absf(_loc(b.global_position).y - y) < marge:
				return true
	return false


func _bille_sur(x: float, y: float, marge: float) -> bool:
	for b in billes:
		if is_instance_valid(b) and b.get_meta("etat") == "jeu":
			var l := _loc(b.global_position)
			if absf(l.y - y) < 0.16 and absf(l.x - x) < marge:
				return true
	return false


func _recherche_bille(b: RigidBody3D, x: float, y: float) -> void:
	var dt := get_physics_process_delta_time()
	if b.linear_velocity.length() > 0.02 or b == _bille_au_lanceur():
		b.set_meta("immobile", 0.0)
		return
	var t := float(b.get_meta("immobile", 0.0)) + dt
	if t > 5.0:
		t = 0.0
		var s := _station_de(y)
		var sur_batte := false
		for cle in battes:
			var info: Dictionary = battes[cle]
			var repos: Transform3D = info["repos"]
			if b.global_position.distance_to(repos.origin) < 0.11:
				sur_batte = true
		if not sur_batte:
			var essai := int(b.get_meta("recherches", 0)) + 1
			b.set_meta("recherches", essai)
			if essai >= 3:
				b.set_meta("recherches", 0)
				print("Bille replacee : x=%.3f y=%.3f" % [x, y])
				_replacer(b, s)
				return
			b.linear_velocity = dir_haut * 0.35 + dir_droite * (-signf(x) if absf(x) > 0.02 else 1.0) * 0.45 + normale * 0.25
			print("Recherche de bille : x=%.3f y=%.3f" % [x, y])
	b.set_meta("immobile", t)


func _contact_table(type: String, corps: Node3D, b: RigidBody3D) -> void:
	if type != "mobile":
		return
	var nom := String(corps.get_meta("nom"))
	var cle := "contact_" + nom
	if temps - float(delais.get(cle, -10.0)) < 0.25:
		return
	delais[cle] = temps
	if nom.begins_with("MOBILE_DRAGON"):
		_ajouter_score(5000)
		_son("dragon", b.global_position, -2.0)
		_annoncer("texte", "GRRR !", Color(1.0, 0.25, 0.1))
	elif nom.begins_with("MOBILE_HERSE"):
		_son("herse", b.global_position, -4.0)
		_ajouter_score(500)
	else:
		_son("fleau", b.global_position, -4.0)
		_ajouter_score(1000)


func _maj_table(_delta: float) -> void:
	if glisse_debut > -1.0:
		var t := clampf((temps - glisse_debut) / DUREE_GLISSE, 0.0, 1.0)
		vue_y = lerpf(glisse_depart, station_vue * PAS, smoothstep(0.0, 1.0, t))
		if t >= 1.0:
			glisse_debut = -10.0
			_maj_troncons()
	if suiveur:
		suiveur.global_position = suiveur_repos + decalage_vue()
	for k in ailes.size():
		if ailes[k].is_visible_in_tree():
			ailes[k].rotate_object_local(Vector3.UP, _delta * (0.6 + 0.15 * k))
	for cle in volets:
		var v: Dictionary = volets[cle]
		var age := temps - float(v["t"])
		var a := 1.1 * clampf(1.0 - age / 0.45, 0.0, 1.0)
		var n: Node3D = v["noeud"]
		n.transform = (v["repos"] as Transform3D) * Transform3D(Basis(Vector3.RIGHT, a), Vector3.ZERO)


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_COULOIR_"):
		var s := int(nom.split("_")[2])
		allume = s <= station_max
		clignote = s == station_vue + 1
	elif nom.begins_with("INSERT_RUNE"):
		allume = true
		clignote = temps - dernier_rune < 0.8
	elif nom.begins_with("INSERT_BANNIERE_"):
		var s2 := int(nom.trim_prefix("INSERT_BANNIERE_"))
		allume = reprise >= s2
		clignote = not allume
	elif nom == "INSERT_COURONNE":
		clignote = true
	else:
		clignote = true
	return [allume, clignote]


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 1480150
	station_max = 5
	reprise = 4
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = _monde(-0.05, 0.9, RAYON)
	_annoncer("texte", "LA CITADELLE", COULEUR_OR)
