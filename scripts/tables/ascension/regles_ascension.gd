extends "res://scripts/jeu.gd"

const PAS := 6.25
const N_ST := 16
const XR := 0.245
const Y_FIN_RAMPE := 1.19
const BANNIERES := [4, 8, 12]
const ETAPES := ["LE VILLAGE", "LES MOULINS", "LA FORET", "LES DOUVES", "LES REMPARTS", "LA COUR", "LE DONJON", "LE DRAGON"]
# côté de la rampe (-1 gauche, 1 droite, 0 les deux), mécanisme, quantité à atteindre
const ETAGES := [
	[-1, "libre", 0], [1, "tonneaux", 3],
	[-1, "moulin", 0], [1, "roue", 12],
	[-1, "arbres", 8], [1, "arbres", 12],
	[-1, "pont", 1], [1, "pont", 1],
	[-1, "ecus", 3], [1, "ecus", 3],
	[0, "joute", 0], [0, "joute", 0],
	[-1, "cachot", 1], [1, "cachot", 2],
	[-1, "dragon", 3], [1, "dragon", 5],
]
const DUREE_PONT := [10.0, 7.0]
const VITESSE_LIFT := 2.6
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
var troncons := {}
var pistes := {}
var suiveur: Node3D
var suiveur_repos := Vector3.ZERO
var victoire := false
var chrono := 0.0
var chrono_actif := false
var etages_vus := {}
var ailes: Array[Node3D] = []
var prog: Array[int] = []
var ouvert: Array[bool] = []
var tombees := {}
var ecus := {}
var pont_fin: Array[float] = []
var joute_cote: Array[int] = []
var joute_bascule := 0.0
var spinners := {}
var cachots := {}
var corps_par_nom := {}
var visuels_tombantes := {}
var allees := {}
var puits := {}
var quetes := {}
var puits_prix := 0
var puits_occupe := -1
var super_rampe := false


func _preparer_table() -> void:
	var glisse := _materiau_physique(0.05, 0.0)
	var mur_lisse := _materiau_physique(0.35, 0.02)
	var rampe_mat := _materiau_physique(0.02, 0.0)
	for c in get_children():
		if not c is StaticBody3D:
			continue
		var nom := String(c.get_meta("nom", ""))
		corps_par_nom[nom] = c
		if nom.begins_with("COL_PLATEAU"):
			(c as StaticBody3D).physics_material_override = glisse
		elif nom.begins_with("COL_RAMPE"):
			(c as StaticBody3D).physics_material_override = rampe_mat
		elif nom.begins_with("COL_") and String(c.get_meta("type", "")) in ["mur", "tombante"]:
			(c as StaticBody3D).physics_material_override = mur_lisse
	for s in N_ST:
		var noeuds: Array[Node3D] = []
		for nom in ["TRONCON_%d" % s, "TRONCON_%d_D" % s]:
			var n := _noeud(nom)
			if n:
				noeuds.append(n)
		troncons[s] = noeuds
		for cote in ["G", "D"]:
			var pts: Array[Vector3] = []
			var k := 0
			while true:
				var v := _noeud("PISTE_%d_%s_%d" % [s, cote, k])
				if v == null:
					break
				pts.append(v.global_position)
				k += 1
			if pts.size() > 1:
				pistes["%d_%s" % [s, cote]] = pts
		var sp := _noeud("SPINNER_ASC_%d" % s)
		if sp:
			spinners[s] = {"noeud": sp, "repos": sp.transform, "angle": 0.0, "vitesse": 0.0, "l": _loc(sp.global_position)}
		var pu := _noeud("PUITS_%d" % s)
		if pu:
			puits[s] = _loc(pu.global_position)
		var ca := _noeud("CACHOT_%d" % s)
		if ca:
			cachots[s] = _loc(ca.global_position)
		for k2 in 3:
			var t := _noeud("TOMBANTE_%d_%d" % [s, k2])
			if t:
				visuels_tombantes["%d_%d" % [s, k2]] = {"noeud": t, "repos": t.transform}
	for n in table.find_children("MOBILE_*", "Node3D", true, false):
		_creer_mobile(n as Node3D)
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
	super_rampe = false
	puits_prix = 0
	puits_occupe = -1
	chrono = 0.0
	chrono_actif = false
	etages_vus.clear()
	prog.clear()
	ouvert.clear()
	pont_fin.clear()
	joute_cote.clear()
	for s in N_ST:
		prog.append(0)
		ouvert.append(String(ETAGES[s][1]) in ["libre", "moulin", "joute"])
		pont_fin.append(-10.0)
		joute_cote.append(-1 if s % 2 == 0 else 1)
		ecus[s] = [false, false, false]
		allees[s] = [false, false, false]
		quetes[s] = [false, false, false]
		tombees[s] = [false, false, false]
		for k in 3:
			_relever_tombante(s, k)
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
		"x": l.x, "y": l.y, "ouverture": 0.0})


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


func _station_de(y: float) -> int:
	return clampi(int(floor((y + 0.1) / PAS)), 0, N_ST - 1)


func _bumper(corps: Node3D, b: RigidBody3D) -> void:
	var d := _dans_plan(b.global_position - corps.global_position)
	if d.length() < 0.001:
		d = dir_haut
	d = d.normalized().rotated(normale, randf_range(-0.15, 0.15))
	var v := _dans_plan(b.linear_velocity)
	b.linear_velocity = d * clampf(v.length() * 0.8, 1.2, 2.3)
	_ajouter_score(1000)
	var i: int = corps.get_meta("index")
	_son("bumper", corps.global_position)
	if i - 1 < chapeaux.size():
		_flash(chapeaux[i - 1], 5.0)
	var s := _station_de(_loc(b.global_position).y)
	if String(ETAGES[s][1]) == "arbres":
		_progres(s, 1)
	elif String(ETAGES[s][1]) == "joute" and s == 10:
		_basculer_joute(s)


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
	var s := int(cle.split("_")[1])
	if String(ETAGES[s][1]) == "joute":
		_basculer_joute(s)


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
	var s := _station_de(y)
	var yr := y - s * PAS
	if z < -0.05 or z > 0.2 or y > PAS * N_ST + 0.2 or y < -0.25 or absf(x) > limite_x or yr > 1.75:
		_replacer(b, s)
		return
	if yr < 0.05 and absf(x) < 0.12:
		_chute(b, s)
		return
	_garder_hors_murs(b, x, z)
	_recherche_bille(b, x, y)
	_rampes(b, s, x, yr, z)
	_spinner(b, s, x, yr)
	_cachot(b, s, x, yr)
	_puits(b, s, x, yr)
	_allees(b, s, x, yr)
	b.set_meta("y_prec", yr)
	_progression(s)


func _rampes(b: RigidBody3D, s: int, x: float, yr: float, z: float) -> void:
	if yr < Y_FIN_RAMPE or z < 0.045:
		return
	for sg in [-1, 1]:
		if absf(x - sg * XR) > 0.04:
			continue
		var cote := "G" if sg < 0 else "D"
		if not pistes.has("%d_%s" % [s, cote]):
			continue
		if String(ETAGES[s][1]) == "joute" and joute_cote[s] != sg:
			b.linear_velocity = -dir_haut * 1.0
			b.angular_velocity = Vector3.ZERO
			_ajouter_score(5000)
			_son("herse", b.global_position, -2.0)
			_annoncer("texte", "PAS PAR LA !", Color(1.0, 0.4, 0.2))
			return
		_monte_charge(b, s, cote)
		return


func _monte_charge(b: RigidBody3D, s: int, cote: String) -> void:
	b.set_meta("etat", "lift")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	var pts: Array[Vector3] = pistes["%d_%s" % [s, cote]]
	_ajouter_score((50000 + 10000 * s) * (2 if super_rampe else 1))
	if super_rampe:
		super_rampe = false
		_jingle("cibles", -4.0, 1.0)
	_son("rampe", b.global_position, -1.0)
	var derniere := s == N_ST - 1
	if not derniere:
		_annoncer("montee", "EN HAUT !", Color(0.4, 0.8, 1.0), s + 1)
		_viser_station(s + 1)
	else:
		_annoncer("montee", "VERS LE TRONE", COULEUR_OR, s + 1)
	var tw := create_tween()
	var precedent := b.global_position
	for p in pts:
		var duree := maxf(0.05, precedent.distance_to(p + normale * 0.006) / VITESSE_LIFT)
		tw.tween_property(b, "global_position", p + normale * 0.006, duree)
		precedent = p + normale * 0.006
	if derniere:
		tw.parallel().tween_property(self, "vue_y", vue_y + 4.5, 2.4)
	await tw.finished
	if not is_instance_valid(b):
		return
	if derniere:
		_victoire(b)
		return
	var fin := pts[pts.size() - 1]
	b.global_position = fin + normale * 0.002
	b.freeze = false
	b.linear_velocity = -dir_haut * 0.6
	b.angular_velocity = Vector3.ZERO
	b.set_meta("etat", "jeu")
	b.set_meta("immobile", 0.0)


func _chute(b: RigidBody3D, s: int) -> void:
	if s == 0:
		_bille_perdue(b)
		return
	if s <= reprise:
		_perte_reprise(b)
		return
	b.set_meta("etat", "chute")
	b.freeze = true
	_son("bille_perdue", b.global_position, -10.0, 1.4)
	_annoncer("texte", "ETAGE %d" % s, Color(0.8, 0.5, 0.3))
	_viser_station(s - 1)
	await get_tree().create_timer(1.0, false).timeout
	if not is_instance_valid(b):
		return
	_replacer(b, s - 1)
	b.freeze = false
	b.set_meta("etat", "jeu")


func _replacer(b: RigidBody3D, s: int) -> void:
	var x := -0.246
	if s > 0 and randf() < 0.5:
		x = 0.246
	b.global_position = _monde(x, s * PAS + 0.38, RAYON + 0.002)
	b.linear_velocity = -dir_haut * 0.4
	b.angular_velocity = Vector3.ZERO
	b.set_meta("immobile", 0.0)


func _spinner(b: RigidBody3D, s: int, x: float, yr: float) -> void:
	if not spinners.has(s):
		return
	var sp: Dictionary = spinners[s]
	var l: Vector3 = sp["l"]
	var ys := l.y - s * PAS
	var yp := float(b.get_meta("y_prec", yr))
	if absf(x - l.x) < 0.028 and ((yp < ys and yr >= ys) or (yp > ys and yr <= ys)):
		var v := _dans_plan(b.linear_velocity).length()
		sp["vitesse"] = clampf(v * 22.0, 8.0, 60.0) * (1.0 if yr > yp else -1.0)


func _cachot(b: RigidBody3D, s: int, x: float, yr: float) -> void:
	if not cachots.has(s):
		return
	var c: Vector3 = cachots[s]
	if Vector2(x - c.x, yr - (c.y - s * PAS)).length() > 0.016 or _dans_plan(b.linear_velocity).length() > 1.8:
		return
	b.set_meta("etat", "cachot")
	b.freeze = true
	b.global_position = _monde(c.x, c.y, RAYON - 0.01)
	_son("trou", b.global_position)
	_ajouter_score(25000)
	_progres(s, 1)
	await get_tree().create_timer(1.0, false).timeout
	if not is_instance_valid(b):
		return
	b.global_position = _monde(c.x, c.y - 0.03, RAYON + 0.002)
	b.freeze = false
	b.linear_velocity = (-dir_haut * 1.3 + dir_droite * (-signf(c.x)) * 0.4)
	b.set_meta("etat", "jeu")
	_son("ejection", b.global_position)


func _puits(b: RigidBody3D, s: int, x: float, yr: float) -> void:
	if not puits.has(s) or puits_occupe >= 0:
		return
	var c: Vector3 = puits[s]
	if Vector2(x - c.x, yr - (c.y - s * PAS)).length() > 0.016 or _dans_plan(b.linear_velocity).length() > 1.6:
		return
	puits_occupe = s
	b.set_meta("etat", "puits")
	b.freeze = true
	b.global_position = _monde(c.x, c.y, RAYON - 0.01)
	_son("trou", b.global_position)
	_ajouter_score(10000)
	var meca := String(ETAGES[s][1])
	var prix := puits_prix % 4
	puits_prix += 1
	if prix == 0 and meca == "pont":
		pont_fin[s] = temps + DUREE_PONT[0 if s == 6 else 1]
		_annoncer("texte", "LE PONT S'ABAISSE", Color(0.3, 0.7, 1.0))
	elif prix == 0 and int(ETAGES[s][2]) > 0 and not ouvert[s]:
		_annoncer("texte", "VOEU : OBJECTIF +1", COULEUR_OR)
		_progres(s, 1)
	elif prix == 1:
		bonus_mult = mini(5, bonus_mult + 1)
		_annoncer("texte", "VOEU : BONUS X%d" % bonus_mult, COULEUR_OR)
	elif prix == 2 and not super_rampe:
		super_rampe = true
		_annoncer("texte", "VOEU : SUPER RAMPE", COULEUR_OR)
	else:
		_ajouter_score(50000)
		_annoncer("texte", "VOEU : 50 000", COULEUR_OR)
	_jingle("cibles", -6.0, 1.2)
	await get_tree().create_timer(1.2, false).timeout
	puits_occupe = -1
	if not is_instance_valid(b):
		return
	var cote := -1.0 if puits_prix % 2 == 0 else 1.0
	b.global_position = _monde(c.x + cote * 0.012, c.y - 0.026, RAYON + 0.002)
	b.freeze = false
	b.linear_velocity = -dir_haut * 0.9 + dir_droite * cote * 0.75
	b.set_meta("etat", "jeu")
	_son("ejection", b.global_position)


func _allees(b: RigidBody3D, s: int, x: float, yr: float) -> void:
	if s == 9 or yr < 1.19 or yr > 1.25 or absf(x) > 0.07:
		return
	var k := clampi(int(round(x / 0.05)) + 1, 0, 2)
	var cle := "allee_%d_%d" % [s, k]
	if temps - float(delais.get(cle, -10.0)) < 0.6:
		return
	delais[cle] = temps
	_ajouter_score(2000)
	_son("couloir", b.global_position, -4.0)
	if allees[s][k]:
		return
	allees[s][k] = true
	if not (allees[s] as Array).has(false):
		allees[s] = [false, false, false]
		bonus_mult = mini(5, bonus_mult + 1)
		_ajouter_score(25000)
		_annoncer("texte", "BLASONS X%d" % bonus_mult, COULEUR_OR)
		_jingle("cibles", -4.0, 1.0)


func _progres(s: int, n: int) -> void:
	var besoin := int(ETAGES[s][2])
	if besoin <= 0 or ouvert[s]:
		return
	prog[s] += n
	if prog[s] >= besoin:
		prog[s] = besoin
		_ouvrir(s)
	elif String(ETAGES[s][1]) != "roue":
		_annoncer("objectif", objectif(s), Color(1.0, 0.8, 0.35), prog[s])


func _ouvrir(s: int) -> void:
	ouvert[s] = true
	_ajouter_score(50000)
	_son("herse", _monde(0.0, s * PAS + 0.85, 0.0), 0.0)
	var textes := {"tonneaux": "RAMPE OUVERTE", "roue": "LA ROUE A TOURNE", "arbres": "LA FORET S'OUVRE",
		"ecus": "HERSE LEVEE", "cachot": "TU AS LA CLE", "dragon": "DRAGON ASSOMME"}
	_annoncer("ouvert", String(textes.get(String(ETAGES[s][1]), "RAMPE OUVERTE")), COULEUR_OR, s)
	_jingle("etage", -4.0, 1.0)


func _basculer_joute(s: int) -> void:
	if temps - joute_bascule < 0.2:
		return
	joute_bascule = temps
	joute_cote[s] = -joute_cote[s]


func _tomber(s: int, k: int) -> void:
	var cle := "%d_%d" % [s, k]
	tombees[s][k] = true
	var c := corps_par_nom.get("COL_TOMBANTE_" + cle) as StaticBody3D
	if c:
		c.collision_layer = 0
		c.collision_mask = 0
	if visuels_tombantes.has(cle):
		var v: Dictionary = visuels_tombantes[cle]
		var n: Node3D = v["noeud"]
		n.transform = (v["repos"] as Transform3D) * Transform3D(Basis.IDENTITY, Vector3(0.0, -0.05, 0.0))


func _relever_tombante(s: int, k: int) -> void:
	var cle := "%d_%d" % [s, k]
	var c := corps_par_nom.get("COL_TOMBANTE_" + cle) as StaticBody3D
	if c:
		c.collision_layer = 1
		c.collision_mask = 1
	if visuels_tombantes.has(cle):
		var v: Dictionary = visuels_tombantes[cle]
		(v["noeud"] as Node3D).transform = v["repos"]


func objectif(s: int = -1) -> String:
	if s < 0:
		s = station_vue
	var besoin := int(ETAGES[s][2])
	match String(ETAGES[s][1]):
		"libre":
			return "VISE LA RAMPE"
		"tonneaux":
			return "RAMPE OUVERTE" if ouvert[s] else "TONNEAUX %d/%d" % [prog[s], besoin]
		"moulin":
			return "PASSE LE MOULIN"
		"roue":
			return "RAMPE OUVERTE" if ouvert[s] else "ROUE %d/%d" % [prog[s], besoin]
		"arbres":
			return "RAMPE OUVERTE" if ouvert[s] else "ARBRES %d/%d" % [prog[s], besoin]
		"pont":
			return ("PONT BAISSE %d" % ceili(pont_fin[s] - temps)) if temps < pont_fin[s] else "CIBLE : PONT-LEVIS"
		"ecus":
			return "RAMPE OUVERTE" if ouvert[s] else "ECUS %d/3" % prog[s]
		"joute":
			return "RAMPE %s" % ("GAUCHE" if joute_cote[s] < 0 else "DROITE")
		"cachot":
			return "RAMPE OUVERTE" if ouvert[s] else "CACHOT %d/%d" % [prog[s], besoin]
		"dragon":
			return "RAMPE OUVERTE" if ouvert[s] else "DRAGON %d/%d" % [prog[s], besoin]
	return ""


func _victoire(b: RigidBody3D) -> void:
	victoire = true
	b.set_meta("etat", "trou")
	b.freeze = true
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
	station_vue = -1
	_viser_station(0)
	super._servir_bille(false)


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


func _progression(s: int) -> void:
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
	if s != station_vue and glisse_debut < 0.0:
		_viser_station(s)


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
	if temps - joute_bascule > 2.5 and station_vue == 11:
		_basculer_joute(11)
	for m in mobiles:
		_maj_mobile(m, delta)


func _maj_mobile(m: Dictionary, delta: float) -> void:
	var n: Node3D = m["noeud"]
	var repos: Transform3D = m["repos"]
	var k: int = m["k"]
	var s: int = m["s"]
	var corps: AnimatableBody3D = m["corps"]
	match String(m["type"]):
		"MOULIN":
			var sens := 1.0 if s % 2 == 0 else -1.0
			n.transform = repos * Transform3D(Basis(Vector3.UP, temps * (1.6 if s == 2 else 2.0) * sens), Vector3.ZERO)
		"FLEAU":
			var a := 1.1 * sin(TAU * temps / 2.6 + k * 1.9 + s)
			n.transform = repos * Transform3D(Basis(Vector3.UP, a), Vector3.ZERO)
		"GRILLE":
			var cible := 1.0 if ouvert[s] else 0.0
			m["ouverture"] = move_toward(float(m["ouverture"]), cible, delta * 1.5)
			n.transform = repos * Transform3D(Basis.IDENTITY, Vector3(0.0, -0.062 * float(m["ouverture"]), 0.0))
		"PONT":
			var cible2 := 1.0 if temps < pont_fin[s] else 0.0
			if cible2 < float(m["ouverture"]) and _bille_sur(float(m["x"]), float(m["y"]), 0.06):
				cible2 = float(m["ouverture"])
			m["ouverture"] = move_toward(float(m["ouverture"]), cible2, delta * 2.0)
			n.transform = repos * Transform3D(Basis(Vector3.RIGHT, PI * 0.5 * float(m["ouverture"])), Vector3.ZERO)
			corps.collision_layer = 0 if float(m["ouverture"]) > 0.85 else 1
			corps.collision_mask = corps.collision_layer
		"DRAGON":
			var amp := 0.13 if s == 15 else 0.10
			var periode := 3.6 if s == 15 else 4.6
			n.transform = repos * Transform3D(Basis(Vector3.UP, 0.25 * sin(TAU * temps / periode + 1.0)), Vector3(amp * sin(TAU * temps / periode), 0.0, 0.0))
	corps.global_transform = n.global_transform


func _bille_sur(x: float, y: float, marge: float) -> bool:
	for b in billes:
		if is_instance_valid(b) and b.get_meta("etat") == "jeu":
			var l := _loc(b.global_position)
			if absf(l.y - y) < 0.05 and absf(l.x - x) < marge:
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
	var nom := String(corps.get_meta("nom", ""))
	var cle := "contact_" + nom
	if temps - float(delais.get(cle, -10.0)) < 0.25:
		return
	if type == "tombante" and nom.begins_with("COL_TOMBANTE_"):
		delais[cle] = temps
		var p := nom.trim_prefix("COL_TOMBANTE_").split("_")
		var s := int(p[0])
		var k := int(p[1])
		if tombees[s][k]:
			return
		_tomber(s, k)
		_son("cible", b.global_position)
		_ajouter_score(5000)
		_progres(s, 1)
		return
	if nom.begins_with("COL_QUETE_") and not nom.begins_with("COL_QUETE_FOND"):
		delais[cle] = temps
		var pq := nom.trim_prefix("COL_QUETE_").split("_")
		var sq := int(pq[0])
		var kq := int(pq[1])
		_son("cible", b.global_position)
		_ajouter_score(3000)
		if quetes[sq][kq]:
			return
		quetes[sq][kq] = true
		if not (quetes[sq] as Array).has(false):
			quetes[sq] = [false, false, false]
			super_rampe = true
			_ajouter_score(30000)
			_annoncer("texte", "QUETE : SUPER RAMPE", COULEUR_OR)
			_jingle("cibles", -4.0, 1.0)
		return
	if nom.begins_with("COL_ECU_TREUIL_"):
		delais[cle] = temps
		var s2 := int(nom.trim_prefix("COL_ECU_TREUIL_"))
		pont_fin[s2] = temps + DUREE_PONT[0 if s2 == 6 else 1]
		_son("herse", b.global_position, -2.0, 0.8)
		_ajouter_score(10000)
		_annoncer("texte", "LE PONT S'ABAISSE", Color(0.3, 0.7, 1.0))
		return
	if nom.begins_with("COL_ECU_"):
		delais[cle] = temps
		var p2 := nom.trim_prefix("COL_ECU_").split("_")
		var s3 := int(p2[0])
		var k3 := int(p2[1])
		_son("cible", b.global_position)
		_ajouter_score(5000)
		if not ecus[s3][k3]:
			ecus[s3][k3] = true
			_progres(s3, 1)
		return
	if type != "mobile":
		return
	delais[cle] = temps
	if nom.begins_with("MOBILE_DRAGON"):
		var s4 := int(nom.split("_")[2])
		_ajouter_score(10000)
		_son("dragon", b.global_position, -2.0)
		if not ouvert[s4]:
			_progres(s4, 1)
	elif nom.begins_with("MOBILE_GRILLE"):
		_son("herse", b.global_position, -6.0)
	elif nom.begins_with("MOBILE_MOULIN"):
		_son("fleau", b.global_position, -6.0)
		_ajouter_score(500)
	else:
		_son("fleau", b.global_position, -4.0)
		_ajouter_score(1000)


func _maj_table(delta: float) -> void:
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
			ailes[k].rotate_object_local(Vector3.UP, delta * (0.6 + 0.15 * k))
	for s in spinners:
		var sp: Dictionary = spinners[s]
		var v := float(sp["vitesse"])
		if absf(v) > 1.5:
			var avant := int(floor(float(sp["angle"]) / PI))
			sp["angle"] = float(sp["angle"]) + v * delta
			sp["vitesse"] = v * exp(-1.1 * delta)
			if int(floor(float(sp["angle"]) / PI)) != avant:
				_ajouter_score(500)
				_son("spinner", (sp["noeud"] as Node3D).global_position, -6.0)
				_progres(int(s), 1)
		else:
			sp["vitesse"] = 0.0
			sp["angle"] = lerpf(float(sp["angle"]), roundf(float(sp["angle"]) / TAU) * TAU, minf(1.0, delta * 4.0))
		(sp["noeud"] as Node3D).transform = (sp["repos"] as Transform3D) * Transform3D(Basis(Vector3.RIGHT, float(sp["angle"])), Vector3.ZERO)


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	var p := nom.split("_")
	if nom.begins_with("INSERT_OBJ_"):
		var s := int(p[2])
		var k := int(p[3])
		var besoin := int(ETAGES[s][2])
		if ouvert[s] and besoin > 0:
			clignote = true
		elif besoin > 0:
			allume = k < int(6.0 * prog[s] / besoin)
		else:
			allume = s <= station_max
	elif nom.begins_with("INSERT_RAMPE_"):
		var s2 := int(p[2])
		var sg := -1 if p[3] == "G" else 1
		if String(ETAGES[s2][1]) == "joute":
			clignote = joute_cote[s2] == sg
		elif String(ETAGES[s2][1]) == "pont":
			clignote = temps < pont_fin[s2]
		else:
			clignote = ouvert[s2]
	elif nom.begins_with("INSERT_QUETE_"):
		allume = quetes[int(p[2])][int(p[3])]
		clignote = super_rampe and not allume
	elif nom.begins_with("INSERT_PUITS_"):
		var vitesse := 14.0 if puits_occupe == int(p[2]) else 3.0
		var phase := int(temps * vitesse) % 8
		allume = phase == int(p[3]) or (puits_occupe == int(p[2]) and phase == (int(p[3]) + 4) % 8)
	elif nom.begins_with("INSERT_ALLEE_"):
		allume = allees[int(p[2])][int(p[3])]
	elif nom.begins_with("INSERT_VISEE_"):
		var s4 := int(p[2])
		var sg2 := -1 if p[3] == "G" else 1
		var actif := ouvert[s4]
		if String(ETAGES[s4][1]) == "joute":
			actif = joute_cote[s4] == sg2
		elif String(ETAGES[s4][1]) == "pont":
			actif = temps < pont_fin[s4]
		allume = actif and int(temps * 5.0) % 4 == int(p[4])
		clignote = false
	elif nom.begins_with("INSERT_TONNEAU_"):
		allume = tombees[int(p[2])][int(p[3])]
	elif nom.begins_with("INSERT_ECU_TREUIL_"):
		clignote = temps >= pont_fin[int(p[3])]
		allume = not clignote
	elif nom.begins_with("INSERT_ECU_"):
		allume = ecus[int(p[2])][int(p[3])]
	elif nom.begins_with("INSERT_DRAGON_"):
		allume = int(p[3]) < prog[int(p[2])]
	elif nom.begins_with("INSERT_CACHOT_") or nom.begins_with("INSERT_ROUE_"):
		clignote = not ouvert[int(p[2])]
		allume = not clignote
	elif nom.begins_with("INSERT_COULOIR_"):
		allume = int(p[2]) <= station_max
	elif nom.begins_with("INSERT_BANNIERE_"):
		var s3 := int(p[2])
		allume = reprise >= s3
		clignote = not allume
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
	b.global_position = _monde(-0.05, 0.7, RAYON)
	_annoncer("texte", "LA CITADELLE", COULEUR_OR)
