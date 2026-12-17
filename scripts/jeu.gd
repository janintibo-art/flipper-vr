extends Node3D

signal evenement(type: String, texte: String, couleur: Color, valeur: int)

const RAYON := 0.0135
const ANGLE_BATTE := 0.9076
const VITESSE_MONTEE := 32.0
const VITESSE_DESCENTE := 20.0
const NB_BILLES := 3
const X_LANCEUR := 0.2215
const CX := -0.019
const DUREE_BALL_SAVE := 10.0
const VALEUR_JACKPOT := 250000

var table: Node3D
var sons
var mobile := false
var bas := Vector3.ZERO
var dir_haut := Vector3.FORWARD
var dir_droite := Vector3.RIGHT
var normale := Vector3.UP
var billes: Array[RigidBody3D] = []
var battes := {}
var slings := {}
var trous := []
var lanceur: Node3D
var lanceur_repos := Transform3D.IDENTITY
var spinner: Node3D
var spinner_repos := Transform3D.IDENTITY
var spinner_angle := 0.0
var spinner_vitesse := 0.0
var spinner_tours := 0
var tirage := 0.0
var depart := Vector3.ZERO
var score := 0
var meilleur_score := 0
var balle := 0
var en_jeu := false
var bonus_mult := 1
var rampes := 0
var rampes_balle := 0
var cibles_balle := 0
var spins_balle := 0
var locks := 0
var multibille := false
var fin_ball_save := 0.0
var fin_partie_bloquee := 0.0
var cibles := [false, false, false]
var couloirs := [false, false, false]
var inserts := {}
var capteurs := {}
var delais := {}
var manettes := {}
var vr_batte := {"G": false, "D": false}
var vr_lanceur := false
var lumiere := 0.45
var temps := 0.0
var entrees_actives := true
var chapeaux := []
var bumpers_pos := []
var flashers := []
var x_lanceur := X_LANCEUR
var limite_x := 0.32
var limite_y := 1.2
var demi_largeur := 0.26


func preparer(t: Node3D, est_mobile: bool, gestionnaire_sons) -> void:
	table = t
	mobile = est_mobile
	sons = gestionnaire_sons
	bas = _pos("REPERE_BAS")
	var haut := _pos("REPERE_HAUT")
	var droite := _pos("REPERE_DROITE")
	dir_haut = (haut - bas).normalized()
	dir_droite = (droite - bas).normalized()
	normale = dir_droite.cross(dir_haut).normalized()
	depart = _pos("DEPART_BILLE")
	demi_largeur = (droite - bas).length()
	limite_x = demi_largeur + 0.06
	limite_y = (haut - bas).length() + 0.13
	if _noeud("REPERE_LANCEUR"):
		x_lanceur = (_pos("REPERE_LANCEUR") - bas).dot(dir_droite)
	_creer_collisions()
	_creer_bumpers()
	_creer_battes()
	_creer_slings()
	_creer_trous()
	lanceur = _noeud("LANCEUR")
	if lanceur:
		lanceur_repos = lanceur.global_transform
	spinner = _noeud("SPINNER_VOLET")
	if spinner:
		spinner_repos = spinner.global_transform
	for n in table.find_children("CAPTEUR_*", "Node3D", true, false):
		capteurs[String(n.name)] = (n as Node3D).global_position
	for n in table.find_children("INSERT_*", "MeshInstance3D", true, false):
		var m := _materiau_unique(n as MeshInstance3D)
		if m:
			m.emission_enabled = true
			inserts[String(n.name)] = m
	for k in range(1, 5):
		var f := _noeud("FLASHER_%d" % k) as MeshInstance3D
		if f:
			flashers.append(_materiau_unique(f))
	_preparer_table()
	_servir_bille(false)


func _preparer_table() -> void:
	pass


func decalage_vue() -> Vector3:
	return Vector3.ZERO


func _reinitialiser_table() -> void:
	pass


func _maj_table_physique(_delta: float) -> void:
	pass


func _maj_table(_delta: float) -> void:
	pass


func _contact_table(_type: String, _corps: Node3D, _b: RigidBody3D) -> void:
	pass


func _noeud(nom: String) -> Node3D:
	return table.find_child(nom, true, false) as Node3D


func _pos(nom: String) -> Vector3:
	var n := _noeud(nom)
	if n == null:
		push_warning("Repere introuvable : " + nom)
		return Vector3.ZERO
	return n.global_position


func _materiau_unique(mi: MeshInstance3D) -> StandardMaterial3D:
	if mi == null or mi.mesh == null:
		return null
	var m := mi.get_active_material(0)
	if m == null or not (m is StandardMaterial3D):
		return null
	var copie := m.duplicate() as StandardMaterial3D
	mi.set_surface_override_material(0, copie)
	return copie


func _materiau_physique(rebond: float, friction: float) -> PhysicsMaterial:
	var m := PhysicsMaterial.new()
	m.bounce = rebond
	m.friction = friction
	return m


func _son(nom: String, ou: Vector3, volume_db: float = 0.0, hauteur: float = 1.0) -> void:
	if sons:
		sons.jouer(nom, ou, volume_db, hauteur)


func _jingle(nom: String, volume_db: float = -3.0, attenuer: float = 1.5) -> void:
	if sons:
		sons.jingle(nom, volume_db, attenuer)


func _annoncer(type: String, texte: String, couleur: Color, valeur: int = 0) -> void:
	evenement.emit(type, texte, couleur, valeur)


func _creer_collisions() -> void:
	var mat_mur := _materiau_physique(0.35, 0.15)
	var mat_sol := _materiau_physique(0.05, 0.2)
	var mat_vitre := _materiau_physique(0.0, 0.1)
	var mat_bord := _materiau_physique(0.35, 0.02)
	for n in table.find_children("COL_*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		mi.visible = false
		var nom := String(mi.name)
		var type := "mur"
		if nom.begins_with("COL_SLING"):
			type = "sling"
		elif nom.begins_with("COL_CIBLE"):
			type = "cible"
		elif nom.begins_with("COL_TOMBANTE"):
			type = "tombante"
		var forme_concave := mi.mesh.create_trimesh_shape()
		forme_concave.backface_collision = true
		var corps := StaticBody3D.new()
		var forme := CollisionShape3D.new()
		forme.shape = forme_concave
		corps.add_child(forme)
		add_child(corps)
		corps.global_transform = mi.global_transform
		corps.physics_material_override = mat_sol if nom.begins_with("COL_PLATEAU") else (mat_vitre if nom.begins_with("COL_VITRE") else (mat_bord if nom.begins_with("COL_BORDS") else mat_mur))
		corps.set_meta("type", type)
		corps.set_meta("nom", nom)


func _creer_bumpers() -> void:
	for i in range(1, 9):
		var b := _noeud("BUMPER_%d" % i)
		if b == null:
			continue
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


func _creer_battes() -> void:
	var mat_batte := _materiau_physique(0.25, 0.6)
	for cote in ["G", "D", "GH", "DH"]:
		var v := _noeud("BATTE_" + cote) as MeshInstance3D
		if v == null:
			continue
		var forme := CollisionShape3D.new()
		forme.shape = v.mesh.create_convex_shape(true, false)
		var corps := AnimatableBody3D.new()
		corps.sync_to_physics = false
		corps.add_child(forme)
		add_child(corps)
		corps.global_transform = v.global_transform
		corps.physics_material_override = mat_batte
		battes[cote] = {
			"corps": corps,
			"visuel": v,
			"repos": v.global_transform,
			"angle": 0.0,
			"actif": false,
			"sens": 1.0 if cote.begins_with("G") else -1.0,
		}


func _creer_slings() -> void:
	var centre := bas + dir_haut * 0.30 + dir_droite * CX
	for cote in ["G", "D"]:
		var a := _pos("SLING_%s_A" % cote)
		var c := _pos("SLING_%s_C" % cote)
		var d := normale.cross(c - a).normalized()
		if d.dot(centre - a) < 0.0:
			d = -d
		slings[cote] = {"a": a, "dir": d}


func _creer_trous() -> void:
	for i in range(1, 7):
		var t := _noeud("TROU_%d" % i)
		if t == null:
			continue
		var centre := t.global_position
		var d := _dans_plan(_pos("TROU_%d_DIR" % i) - centre).normalized()
		trous.append({"centre": centre, "dir": d, "bille": null, "index": i})


func _creer_bille() -> RigidBody3D:
	var b := RigidBody3D.new()
	b.name = "Bille"
	b.mass = 0.08
	b.continuous_cd = true
	b.contact_monitor = true
	b.max_contacts_reported = 6
	b.can_sleep = false
	b.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	b.linear_damp = 0.03
	b.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	b.angular_damp = 0.05
	b.physics_material_override = _materiau_physique(0.25, 0.12)
	var sphere := SphereShape3D.new()
	sphere.radius = RAYON
	var forme := CollisionShape3D.new()
	forme.shape = sphere
	b.add_child(forme)
	var mesh := SphereMesh.new()
	mesh.radius = RAYON
	mesh.height = RAYON * 2.0
	mesh.radial_segments = 48
	mesh.rings = 24
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.86, 0.86, 0.88)
	mat.metallic = 1.0
	mat.roughness = 0.05
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	b.add_child(mi)
	add_child(b)
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", 0.0)
	if sons:
		b.set_meta("roulement", sons.creer_roulement(b))
	b.body_entered.connect(_sur_contact.bind(b))
	billes.append(b)
	return b


func _billes_en_jeu() -> Array[RigidBody3D]:
	var r: Array[RigidBody3D] = []
	for b in billes:
		if b.get_meta("etat") == "jeu":
			r.append(b)
	return r


func _billes_actives() -> int:
	var n := 0
	for b in billes:
		if is_instance_valid(b) and not String(b.get_meta("etat")) in ["perdue", "lock"]:
			n += 1
	return n


func _servir_bille(auto: bool) -> void:
	var b := _creer_bille()
	b.global_position = depart
	if auto:
		await get_tree().create_timer(0.6, false).timeout
		if is_instance_valid(b) and b.global_position.distance_to(depart) < 0.06:
			b.linear_velocity = dir_haut * randf_range(3.9, 4.4)
			_son("lanceur", depart, -2.0)


func _retirer_bille(b: RigidBody3D) -> void:
	billes.erase(b)
	b.queue_free()


func demarrer_partie() -> void:
	if en_jeu or temps < fin_partie_bloquee:
		return
	score = 0
	balle = 1
	bonus_mult = 1
	rampes = 0
	locks = 0
	multibille = false
	cibles = [false, false, false]
	couloirs = [false, false, false]
	_nouvelle_balle_stats()
	_reinitialiser_table()
	for t in trous:
		if t["bille"] != null:
			_retirer_bille(t["bille"])
			t["bille"] = null
	en_jeu = true
	if _bille_au_lanceur() == null:
		for b in billes.duplicate():
			_retirer_bille(b)
		_servir_bille(false)
	fin_ball_save = 0.0
	_jingle("demarrage", -2.0, 2.5)
	if sons:
		sons.demarrer_musique()
	_annoncer("balle", "BALLE 1", Color(1.0, 0.55, 0.1))


func _nouvelle_balle_stats() -> void:
	rampes_balle = 0
	cibles_balle = 0
	spins_balle = 0


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 2480150
	rampes = 2
	locks = 1
	multibille = true
	cibles = [true, false, true]
	couloirs = [false, true, false]
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = bas + dir_haut * 0.24 + dir_droite * (CX - 0.035) + normale * RAYON
	var b2 := _creer_bille()
	b2.freeze = true
	b2.global_position = bas + dir_haut * 0.70 + dir_droite * 0.02 + normale * RAYON
	_annoncer("multibille", "MULTIBILLE", Color(0.2, 1.0, 0.9))


func _bille_au_lanceur() -> RigidBody3D:
	for b in billes:
		if b.get_meta("etat") == "jeu" and b.global_position.distance_to(depart) < 0.06:
			return b
	return null


func _batte_active(cote: String) -> bool:
	if not entrees_actives:
		return false
	var main := cote.left(1)
	var action := "batte_gauche" if main == "G" else "batte_droite"
	return Input.is_action_pressed(action) or bool(vr_batte[main])


func _physics_process(delta: float) -> void:
	temps += delta
	_maj_battes(delta)
	_maj_lanceur(delta)
	for b in billes.duplicate():
		if is_instance_valid(b):
			_maj_bille(b)
	_maj_capteurs()
	_maj_table_physique(delta)


func _maj_battes(delta: float) -> void:
	for cote in battes:
		var b: Dictionary = battes[cote]
		var actif := _batte_active(cote)
		var cible := ANGLE_BATTE if actif else 0.0
		var vitesse := VITESSE_MONTEE if actif else VITESSE_DESCENTE
		var angle: float = b["angle"]
		angle = move_toward(angle, cible, vitesse * delta)
		var etait_actif: bool = b["actif"]
		var repos: Transform3D = b["repos"]
		if actif and not etait_actif:
			_vibrer(cote.left(1), 0.5)
			_son("batte_haut", repos.origin, 0.0 if cote.length() == 1 else -3.0)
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


func _maj_lanceur(delta: float) -> void:
	var tire := entrees_actives and (Input.is_action_pressed("lanceur") or vr_lanceur)
	if tire:
		if tirage == 0.0 and _bille_au_lanceur():
			_vibrer("D", 0.3)
		tirage = minf(1.0, tirage + delta * 1.6)
	elif tirage > 0.0:
		_lancer(tirage)
		tirage = 0.0
	if lanceur:
		lanceur.global_transform = Transform3D(lanceur_repos.basis, lanceur_repos.origin - dir_haut * tirage * 0.035)


func _lancer(force: float) -> void:
	if not en_jeu:
		demarrer_partie()
	_son("lanceur", depart, -2.0 + force * 3.0)
	var b := _bille_au_lanceur()
	if b:
		b.linear_velocity = dir_haut * lerpf(3.8, 4.6, force)
		_vibrer("D", 0.8)
		if fin_ball_save < temps and not multibille:
			fin_ball_save = temps + DUREE_BALL_SAVE


func _maj_bille(b: RigidBody3D) -> void:
	if b.get_meta("etat") != "jeu" or b.freeze:
		return
	var rel := b.global_position - bas
	var y := rel.dot(dir_haut)
	var x := rel.dot(dir_droite)
	var z := rel.dot(normale)
	if z < -0.05 or y > limite_y or y < -0.2 or absf(x) > limite_x:
		b.linear_velocity = Vector3.ZERO
		b.global_position = depart
		return
	if y < 0.05 and x < x_lanceur - 0.006:
		_bille_perdue(b)
		return
	_garder_hors_murs(b, x, z)
	_recherche_bille(b, x, y)
	if temps > float(b.get_meta("sans_capture")):
		for t in trous:
			var c: Vector3 = t["centre"]
			var d := _dans_plan(b.global_position - c)
			if d.length() < 0.012 and _dans_plan(b.linear_velocity).length() < 1.7 and z < RAYON + 0.01:
				_capturer(b, t)
				return


func _garder_hors_murs(b: RigidBody3D, x: float, z: float) -> void:
	var bord := demi_largeur - 0.003 - RAYON
	if absf(x) < bord + 0.004 or z > 0.09:
		return
	var cote := signf(x)
	b.global_position += dir_droite * (cote * bord - x)
	var vx := b.linear_velocity.dot(dir_droite)
	if vx * cote > 0.0:
		b.linear_velocity -= dir_droite * vx * 1.3


func _recherche_bille(b: RigidBody3D, x: float, y: float) -> void:
	var dt := get_physics_process_delta_time()
	if b.linear_velocity.length() > 0.02 or b == _bille_au_lanceur():
		b.set_meta("immobile", 0.0)
		return
	var t := float(b.get_meta("immobile", 0.0)) + dt
	if t > 5.0:
		t = 0.0
		var bercee := false
		for cote in battes:
			var info: Dictionary = battes[cote]
			var repos: Transform3D = info["repos"]
			if String(cote).length() == 1 and b.global_position.distance_to(repos.origin) < 0.11:
				bercee = true
		if not bercee:
			var essai := int(b.get_meta("recherches", 0)) + 1
			var dernier: Vector3 = b.get_meta("pos_recherche", Vector3(99, 99, 99))
			if dernier.distance_to(b.global_position) > 0.03:
				essai = 1
			b.set_meta("pos_recherche", b.global_position)
			b.set_meta("recherches", essai)
			if essai >= 2:
				b.set_meta("recherches", 0)
				b.set_meta("pos_recherche", Vector3(99, 99, 99))
				b.linear_velocity = Vector3.ZERO
				b.angular_velocity = Vector3.ZERO
				b.global_position = depart
				_annoncer("texte", "BILLE AU LANCEUR", Color(1.0, 0.75, 0.2))
				print("Bille replacee au lanceur : x=%.3f y=%.3f" % [x, y])
				b.set_meta("immobile", 0.0)
				return
			var vers_centre := -signf(x) if absf(x) > 0.02 else 1.0
			if essai % 2 == 0:
				b.linear_velocity = -dir_haut * 0.3 + dir_droite * randf_range(-0.5, 0.5) + normale * 0.2
			else:
				b.linear_velocity = dir_haut * 0.35 + dir_droite * vers_centre * 0.45 + normale * 0.25
			print("Recherche de bille : x=%.3f y=%.3f" % [x, y])
	b.set_meta("immobile", t)


func _bille_perdue(b: RigidBody3D) -> void:
	b.set_meta("etat", "perdue")
	_retirer_bille(b)
	var restantes := _billes_actives()
	if temps < fin_ball_save:
		_annoncer("save", "BALL SAVE", Color(0.3, 1.0, 0.5))
		_jingle("ball_save", -3.0, 1.0)
		_servir_bille(true)
		return
	if restantes >= 1:
		if multibille and restantes == 1:
			multibille = false
			_annoncer("texte", "FIN MULTIBILLE", Color(0.6, 0.6, 1.0))
		return
	multibille = false
	_son("bille_perdue", bas, -4.0)
	_jingle("bille_perdue", -6.0, 2.0)
	if not en_jeu:
		await get_tree().create_timer(1.0, false).timeout
		_servir_bille(false)
		return
	var bonus := _bonus_fin_balle() * bonus_mult
	score += bonus
	_annoncer("bonus", "BONUS", Color(1.0, 0.75, 0.2), bonus)
	for k in 10:
		await get_tree().create_timer(0.16, false).timeout
		_jingle("bonus_tick", -10.0, 0.5)
	await get_tree().create_timer(0.8, false).timeout
	bonus_mult = 1
	balle += 1
	_nouvelle_balle_stats()
	if balle > NB_BILLES:
		en_jeu = false
		meilleur_score = maxi(meilleur_score, score)
		fin_partie_bloquee = temps + 3.0
		_annoncer("game_over", "GAME OVER", Color(1.0, 0.15, 0.1), score)
		_jingle("game_over", -2.0, 3.0)
	else:
		_annoncer("balle", "BALLE %d" % balle, Color(1.0, 0.55, 0.1))
	_servir_bille(false)


func _bonus_fin_balle() -> int:
	return rampes_balle * 5000 + cibles_balle * 2000 + spins_balle * 100 + 1000


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	_ajouter_score(10000)
	var i: int = t["index"]
	if multibille:
		_annoncer("jackpot", "SUPER JACKPOT", Color(1.0, 0.8, 0.15), 100000)
		_ajouter_score(100000)
		_jingle("jackpot", -2.0, 2.0)
		await get_tree().create_timer(1.0, false).timeout
		_ejecter(b, t)
		return
	if t["bille"] != null or not en_jeu:
		await get_tree().create_timer(0.7, false).timeout
		_ejecter(b, t)
		return
	t["bille"] = b
	locks += 1
	if locks < 2:
		_annoncer("lock", "LOCK %d" % i, Color(0.2, 1.0, 0.9), locks)
		_jingle("lock", -3.0, 1.8)
		await get_tree().create_timer(1.2, false).timeout
		_servir_bille(false)
		return
	locks = 0
	multibille = true
	_annoncer("multibille", "MULTIBILLE", Color(0.2, 1.0, 0.9))
	_jingle("multibille", 0.0, 3.5)
	_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	await get_tree().create_timer(2.2, false).timeout
	fin_ball_save = temps + DUREE_BALL_SAVE
	for tt in trous:
		if tt["bille"] != null:
			var bb: RigidBody3D = tt["bille"]
			tt["bille"] = null
			_ejecter(bb, tt)
			await get_tree().create_timer(0.35, false).timeout
	_servir_bille(true)


func _ejecter(b: RigidBody3D, t: Dictionary) -> void:
	if not is_instance_valid(b):
		return
	var c: Vector3 = t["centre"]
	var d: Vector3 = t["dir"]
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 0.8)
	b.global_position = c + normale * (RAYON + 0.002) + d * 0.012
	b.freeze = false
	b.linear_velocity = d * randf_range(1.3, 1.6)
	_son("ejection", c)
	_vibrer("G", 0.3)


func _maj_capteurs() -> void:
	for b in billes:
		if b.get_meta("etat") != "jeu":
			continue
		var p := b.global_position
		for nom in capteurs:
			var c: Vector3 = capteurs[nom]
			if p.distance_to(c) < 0.022:
				if String(nom).begins_with("CAPTEUR_POCHE"):
					_poche(b)
					continue
				var cle := "%s_%d" % [nom, b.get_instance_id()]
				var dernier: float = delais.get(cle, -10.0)
				if temps - dernier > 0.8:
					delais[cle] = temps
					_capteur(nom, b)


func _poche(b: RigidBody3D) -> void:
	if b.linear_velocity.length() > 0.15 or temps < float(b.get_meta("fin_poche", 0.0)):
		return
	b.set_meta("fin_poche", temps + 0.6)
	b.linear_velocity = dir_haut * 0.9 + dir_droite * randf_range(-0.25, 0.25) + normale * 0.1
	_son("kickback", b.global_position, -10.0, 1.4)


func _capteur(nom: String, b: RigidBody3D) -> void:
	var ou: Vector3 = capteurs[nom]
	if nom == "CAPTEUR_RAMPE" or nom == "CAPTEUR_RAMPE_G":
		rampes += 1
		rampes_balle += 1
		_ajouter_score(25000)
		_son("rampe", ou, -2.0)
		if multibille:
			_ajouter_score(VALEUR_JACKPOT)
			_annoncer("jackpot", "JACKPOT", Color(1.0, 0.8, 0.15), VALEUR_JACKPOT)
			_jingle("jackpot", -2.0, 2.0)
		elif rampes % 4 == 0 and en_jeu:
			balle = maxi(1, balle - 1)
			_annoncer("extra", "EXTRA BALL", Color(1.0, 0.2, 0.7))
			_jingle("extra_ball", -2.0, 2.0)
		else:
			_annoncer("rampe", "RAMPE", Color(0.2, 1.0, 0.4) if nom == "CAPTEUR_RAMPE" else Color(1.0, 0.7, 0.1), rampes % 4)
		_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	elif nom == "CAPTEUR_ORBITE":
		_ajouter_score(10000)
		_son("couloir", ou, 0.0, 0.8)
		_annoncer("texte", "ORBITE", Color(1.0, 0.5, 0.1))
		_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	elif nom == "CAPTEUR_SPINNER":
		var v := _dans_plan(b.linear_velocity).length()
		spinner_vitesse = clampf(v * 18.0, 8.0, 70.0) * (1.0 if b.linear_velocity.dot(dir_haut) > 0.0 else -1.0)
	elif nom.begins_with("CAPTEUR_COULOIR_"):
		var i := int(nom.trim_prefix("CAPTEUR_COULOIR_")) - 1
		couloirs[i] = true
		_ajouter_score(3000)
		_son("couloir", ou)
		if not couloirs.has(false):
			couloirs = [false, false, false]
			bonus_mult = mini(5, bonus_mult + 1)
			_annoncer("texte", "BONUS X%d" % bonus_mult, Color(0.3, 0.7, 1.0))
			_jingle("cibles", -4.0, 1.0)


func _sur_contact(corps: Node, b: RigidBody3D) -> void:
	if not corps.has_meta("type") or not is_instance_valid(b):
		return
	var type: String = corps.get_meta("type")
	match type:
		"bumper":
			_bumper(corps as Node3D, b)
		"sling":
			_sling(corps as Node3D, b)
		"cible":
			_cible(corps as Node3D, b)
		_:
			_contact_table(type, corps as Node3D, b)


func _dans_plan(v: Vector3) -> Vector3:
	return v - normale * v.dot(normale)


func _bumper(corps: Node3D, b: RigidBody3D) -> void:
	var d := _dans_plan(b.global_position - corps.global_position)
	if d.length() < 0.001:
		d = dir_haut
	d = d.normalized()
	var v := _dans_plan(b.linear_velocity)
	b.linear_velocity = d * maxf(1.7, v.length() * 0.7)
	_ajouter_score(1000)
	var i: int = corps.get_meta("index")
	_son("bumper", corps.global_position)
	if i - 1 < chapeaux.size():
		_flash(chapeaux[i - 1], 5.0)


func _sling(corps: Node3D, b: RigidBody3D) -> void:
	var nom: String = corps.get_meta("nom")
	var cote := "G" if nom.ends_with("_G") else "D"
	var info: Dictionary = slings[cote]
	var a: Vector3 = info["a"]
	var d: Vector3 = info["dir"]
	if (b.global_position - a).dot(d) < 0.004:
		return
	b.linear_velocity = d * 1.6 + dir_haut * 0.35
	_ajouter_score(100)
	_son("sling", b.global_position)
	_vibrer(cote, 0.3)


func _cible(corps: Node3D, b: RigidBody3D) -> void:
	var nom: String = corps.get_meta("nom")
	var i := int(nom.trim_prefix("COL_CIBLE_")) - 1
	if i < 0 or i > 2:
		return
	if temps - float(delais.get(nom, -10.0)) < 0.3:
		return
	delais[nom] = temps
	cibles[i] = true
	cibles_balle += 1
	_ajouter_score(5000)
	_son("cible", b.global_position)
	if not cibles.has(false):
		_ajouter_score(50000)
		_annoncer("cibles", "CIBLES !", Color(1.0, 0.85, 0.1))
		_jingle("cibles", -3.0, 1.0)
		cibles = [false, false, false]


func _ajouter_score(points: int) -> void:
	if en_jeu:
		score += points * bonus_mult


func _flash(m: StandardMaterial3D, base: float) -> void:
	if m == null:
		return
	m.emission_energy_multiplier = base * 3.0 * lumiere
	var tw := create_tween()
	tw.tween_property(m, "emission_energy_multiplier", base * lumiere, 0.25)


func _vibrer(cote: String, force: float) -> void:
	if manettes.has(cote):
		var c: XRController3D = manettes[cote]
		c.trigger_haptic_pulse("haptic", 0.0, force, 0.05, 0.0)


func _process(delta: float) -> void:
	_maj_spinner(delta)
	_maj_roulements()
	_maj_inserts()
	_maj_table(delta)


func _maj_spinner(delta: float) -> void:
	if spinner == null:
		return
	if absf(spinner_vitesse) > 1.5:
		var avant := int(floor(spinner_angle / PI))
		spinner_angle += spinner_vitesse * delta
		spinner_vitesse *= exp(-1.2 * delta)
		var apres := int(floor(spinner_angle / PI))
		if apres != avant:
			spins_balle += 1
			_ajouter_score(100)
			_son("spinner", spinner_repos.origin, -4.0)
	else:
		spinner_vitesse = 0.0
		var cible := roundf(spinner_angle / TAU) * TAU
		spinner_angle = lerpf(spinner_angle, cible, minf(1.0, delta * 4.0))
	spinner.global_transform = Transform3D(spinner_repos.basis * Basis(Vector3.RIGHT, spinner_angle), spinner_repos.origin)


func _maj_roulements() -> void:
	for b in billes:
		if not b.has_meta("roulement"):
			continue
		var p: AudioStreamPlayer3D = b.get_meta("roulement")
		var v := 0.0
		if b.get_meta("etat") == "jeu" and not b.freeze:
			v = b.linear_velocity.length()
		var force := clampf(v / 2.5, 0.0, 1.0)
		p.volume_db = lerpf(-60.0, -4.0, sqrt(force)) if force > 0.02 else -60.0
		p.pitch_scale = 0.7 + force * 0.6


func _maj_inserts() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var clignote_vite := fmod(t * 2.5, 1.0) < 0.5
	for nom in inserts:
		var m: StandardMaterial3D = inserts[nom]
		var etat := [false, false]
		if not en_jeu:
			var phase := float(absi(hash(nom)) % 100) / 100.0
			etat[0] = fmod(t * 0.8 + phase, 1.0) < 0.5
		else:
			etat = _etat_insert(nom)
		var e := 0.08
		if etat[1]:
			e = 4.0 if clignote_vite else 0.08
		elif etat[0]:
			e = 4.0
		m.emission_energy_multiplier = e * lumiere


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_CIBLE_"):
		allume = cibles[int(nom.trim_prefix("INSERT_CIBLE_")) - 1]
	elif nom.begins_with("INSERT_COULOIR_"):
		allume = couloirs[int(nom.trim_prefix("INSERT_COULOIR_")) - 1]
	elif nom.begins_with("INSERT_BONUS_"):
		allume = bonus_mult >= int(nom.trim_prefix("INSERT_BONUS_"))
	elif nom.begins_with("INSERT_RAMPE_") or nom.begins_with("INSERT_RAMPEG_"):
		var k := int(nom.right(1))
		allume = rampes % 4 >= k
		clignote = multibille or not allume
	elif nom.begins_with("INSERT_LOCK_"):
		var k2 := int(nom.trim_prefix("INSERT_LOCK_")) - 1
		allume = k2 < trous.size() and trous[k2]["bille"] != null
		clignote = not allume and not multibille
	elif nom == "INSERT_JACKPOT":
		clignote = multibille
	elif nom == "INSERT_EXTRA":
		allume = rampes % 4 == 3
	elif nom == "INSERT_TIR":
		allume = temps < fin_ball_save
		clignote = allume and fin_ball_save - temps < 3.0
	else:
		clignote = true
	return [allume, clignote]
