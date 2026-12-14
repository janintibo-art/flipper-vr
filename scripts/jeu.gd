extends Node3D

signal evenement(texte: String, couleur: Color)

const RAYON := 0.0135
const ANGLE_BATTE := 0.9076
const VITESSE_MONTEE := 32.0
const VITESSE_DESCENTE := 20.0
const NB_BILLES := 3
const X_LANCEUR := 0.2215
const CX := -0.019

var table: Node3D
var mobile := false
var bas := Vector3.ZERO
var dir_haut := Vector3.FORWARD
var dir_droite := Vector3.RIGHT
var normale := Vector3.UP
var bille: RigidBody3D
var battes := {}
var slings := {}
var lanceur: Node3D
var lanceur_repos := Transform3D.IDENTITY
var tirage := 0.0
var depart := Vector3.ZERO
var score := 0
var meilleur_score := 0
var balle := 0
var en_jeu := false
var attente_bille := false
var bonus_mult := 1
var rampes := 0
var cibles := [false, false, false]
var couloirs := [false, false, false]
var inserts := {}
var capteurs := {}
var delais := {}
var manettes := {}
var vr_batte := {"G": false, "D": false}
var vr_lanceur := false
var temps := 0.0
var chapeaux := []
var flashers := []


func preparer(t: Node3D, est_mobile: bool) -> void:
	table = t
	mobile = est_mobile
	bas = _pos("REPERE_BAS")
	var haut := _pos("REPERE_HAUT")
	var droite := _pos("REPERE_DROITE")
	dir_haut = (haut - bas).normalized()
	dir_droite = (droite - bas).normalized()
	normale = dir_droite.cross(dir_haut).normalized()
	depart = _pos("DEPART_BILLE")
	_creer_collisions()
	_creer_bumpers()
	_creer_battes()
	_creer_slings()
	_creer_bille()
	lanceur = _noeud("LANCEUR")
	if lanceur:
		lanceur_repos = lanceur.global_transform
	for nom in ["CAPTEUR_RAMPE", "CAPTEUR_ORBITE", "CAPTEUR_COULOIR_1", "CAPTEUR_COULOIR_2", "CAPTEUR_COULOIR_3"]:
		var n := _noeud(nom)
		if n:
			capteurs[nom] = n.global_position
	for n in table.find_children("INSERT_*", "MeshInstance3D", true, false):
		var m := _materiau_unique(n as MeshInstance3D)
		if m:
			m.emission_enabled = true
			inserts[String(n.name)] = m
	for k in [1, 2]:
		var f := _noeud("FLASHER_%d" % k) as MeshInstance3D
		flashers.append(_materiau_unique(f))
	_placer_bille()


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


func _creer_collisions() -> void:
	var mat_mur := _materiau_physique(0.35, 0.15)
	var mat_sol := _materiau_physique(0.05, 0.2)
	for n in table.find_children("COL_*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		mi.visible = false
		var nom := String(mi.name)
		var type := "mur"
		if nom.begins_with("COL_SLING"):
			type = "sling"
		elif nom.begins_with("COL_CIBLE"):
			type = "cible"
		var forme_concave := mi.mesh.create_trimesh_shape()
		forme_concave.backface_collision = true
		var corps := StaticBody3D.new()
		var forme := CollisionShape3D.new()
		forme.shape = forme_concave
		corps.add_child(forme)
		add_child(corps)
		corps.global_transform = mi.global_transform
		corps.physics_material_override = mat_sol if nom == "COL_PLATEAU" else mat_mur
		corps.set_meta("type", type)
		corps.set_meta("nom", nom)


func _creer_bumpers() -> void:
	for i in range(1, 4):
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


func _creer_battes() -> void:
	var mat_batte := _materiau_physique(0.25, 0.6)
	for cote in ["G", "D"]:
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
			"sens": 1.0 if cote == "G" else -1.0,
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


func _creer_bille() -> void:
	bille = RigidBody3D.new()
	bille.name = "Bille"
	bille.mass = 0.08
	bille.continuous_cd = true
	bille.contact_monitor = true
	bille.max_contacts_reported = 6
	bille.can_sleep = false
	bille.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	bille.linear_damp = 0.03
	bille.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	bille.angular_damp = 0.05
	bille.physics_material_override = _materiau_physique(0.25, 0.12)
	var sphere := SphereShape3D.new()
	sphere.radius = RAYON
	var forme := CollisionShape3D.new()
	forme.shape = sphere
	bille.add_child(forme)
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
	bille.add_child(mi)
	add_child(bille)
	bille.body_entered.connect(_sur_contact)


func _placer_bille() -> void:
	bille.freeze = false
	bille.linear_velocity = Vector3.ZERO
	bille.angular_velocity = Vector3.ZERO
	bille.global_position = depart
	attente_bille = false


func demarrer_partie() -> void:
	if en_jeu:
		return
	score = 0
	balle = 1
	bonus_mult = 1
	rampes = 0
	cibles = [false, false, false]
	couloirs = [false, false, false]
	en_jeu = true
	if bille.global_position.distance_to(depart) > 0.06:
		_placer_bille()
	evenement.emit("BALLE 1", Color(1.0, 0.55, 0.1))


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 1250430
	cibles = [true, false, true]
	couloirs = [false, true, false]
	bille.freeze = true
	bille.global_position = bas + dir_haut * 0.24 + dir_droite * (CX - 0.035) + normale * RAYON


func _batte_active(cote: String) -> bool:
	var action := "batte_gauche" if cote == "G" else "batte_droite"
	return Input.is_action_pressed(action) or bool(vr_batte[cote])


func _physics_process(delta: float) -> void:
	if bille == null:
		return
	temps += delta
	_maj_battes(delta)
	_maj_lanceur(delta)
	_maj_bille()
	_maj_capteurs()


func _maj_battes(delta: float) -> void:
	for cote in battes:
		var b: Dictionary = battes[cote]
		var actif := _batte_active(cote)
		var cible := ANGLE_BATTE if actif else 0.0
		var vitesse := VITESSE_MONTEE if actif else VITESSE_DESCENTE
		var angle: float = b["angle"]
		angle = move_toward(angle, cible, vitesse * delta)
		var etait_actif: bool = b["actif"]
		if actif and not etait_actif:
			_vibrer(cote, 0.5)
		b["actif"] = actif
		b["angle"] = angle
		var sens: float = b["sens"]
		var repos: Transform3D = b["repos"]
		var t := Transform3D(Basis(normale, angle * sens) * repos.basis, repos.origin)
		var corps: AnimatableBody3D = b["corps"]
		var visuel: Node3D = b["visuel"]
		corps.global_transform = t
		visuel.global_transform = t


func _maj_lanceur(delta: float) -> void:
	var tire := Input.is_action_pressed("lanceur") or vr_lanceur
	if tire:
		tirage = minf(1.0, tirage + delta * 1.4)
	elif tirage > 0.0:
		_lancer(tirage)
		tirage = 0.0
	if lanceur:
		lanceur.global_transform = Transform3D(lanceur_repos.basis, lanceur_repos.origin - dir_haut * tirage * 0.035)


func _lancer(force: float) -> void:
	if not en_jeu:
		demarrer_partie()
	if bille.global_position.distance_to(depart) < 0.06:
		bille.linear_velocity = dir_haut * lerpf(1.4, 4.6, force)
		_vibrer("D", 0.8)


func _maj_bille() -> void:
	if attente_bille or bille.freeze:
		return
	var rel := bille.global_position - bas
	var y := rel.dot(dir_haut)
	var x := rel.dot(dir_droite)
	var z := rel.dot(normale)
	if z < -0.05 or y > 1.2 or y < -0.2 or absf(x) > 0.32:
		_placer_bille()
		return
	if y < 0.05 and x < X_LANCEUR - 0.006:
		_bille_perdue()


func _bille_perdue() -> void:
	attente_bille = true
	if en_jeu:
		balle += 1
		if balle > NB_BILLES:
			en_jeu = false
			meilleur_score = maxi(meilleur_score, score)
			evenement.emit("GAME OVER", Color(1.0, 0.15, 0.1))
		else:
			evenement.emit("BALLE %d" % balle, Color(1.0, 0.55, 0.1))
	await get_tree().create_timer(1.2).timeout
	_placer_bille()


func _maj_capteurs() -> void:
	var p := bille.global_position
	for nom in capteurs:
		var c: Vector3 = capteurs[nom]
		if p.distance_to(c) < 0.022:
			var dernier: float = delais.get(nom, -10.0)
			if temps - dernier > 1.0:
				delais[nom] = temps
				_capteur(nom)


func _capteur(nom: String) -> void:
	if nom == "CAPTEUR_RAMPE":
		rampes += 1
		_ajouter_score(25000)
		if rampes % 3 == 0 and en_jeu:
			balle = maxi(1, balle - 1)
			evenement.emit("EXTRA BALL", Color(1.0, 0.2, 0.7))
		else:
			evenement.emit("RAMPE !", Color(0.2, 1.0, 0.4))
		_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	elif nom == "CAPTEUR_ORBITE":
		_ajouter_score(10000)
		evenement.emit("ORBITE", Color(1.0, 0.5, 0.1))
		_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	elif nom.begins_with("CAPTEUR_COULOIR_"):
		var i := int(nom.trim_prefix("CAPTEUR_COULOIR_")) - 1
		couloirs[i] = true
		_ajouter_score(3000)
		if not couloirs.has(false):
			couloirs = [false, false, false]
			bonus_mult = mini(5, bonus_mult + 1)
			evenement.emit("BONUS X%d" % bonus_mult, Color(0.3, 0.7, 1.0))


func _sur_contact(corps: Node) -> void:
	if not corps.has_meta("type"):
		return
	var type: String = corps.get_meta("type")
	match type:
		"bumper":
			_bumper(corps as Node3D)
		"sling":
			_sling(corps as Node3D)
		"cible":
			_cible(corps as Node3D)


func _dans_plan(v: Vector3) -> Vector3:
	return v - normale * v.dot(normale)


func _bumper(corps: Node3D) -> void:
	var d := _dans_plan(bille.global_position - corps.global_position)
	if d.length() < 0.001:
		d = dir_haut
	d = d.normalized()
	var v := _dans_plan(bille.linear_velocity)
	bille.linear_velocity = d * maxf(1.7, v.length() * 0.7)
	_ajouter_score(1000)
	var i: int = corps.get_meta("index")
	if i - 1 < chapeaux.size():
		_flash(chapeaux[i - 1], 5.0)


func _sling(corps: Node3D) -> void:
	var nom: String = corps.get_meta("nom")
	var cote := "G" if nom.ends_with("_G") else "D"
	var info: Dictionary = slings[cote]
	var a: Vector3 = info["a"]
	var d: Vector3 = info["dir"]
	if (bille.global_position - a).dot(d) < 0.004:
		return
	bille.linear_velocity = d * 1.6 + dir_haut * 0.35
	_ajouter_score(100)
	_vibrer(cote, 0.3)


func _cible(corps: Node3D) -> void:
	var nom: String = corps.get_meta("nom")
	var i := int(nom.trim_prefix("COL_CIBLE_")) - 1
	if i < 0 or i > 2:
		return
	if temps - float(delais.get(nom, -10.0)) < 0.3:
		return
	delais[nom] = temps
	cibles[i] = true
	_ajouter_score(5000)
	if not cibles.has(false):
		_ajouter_score(50000)
		evenement.emit("CIBLES !", Color(1.0, 0.85, 0.1))
		cibles = [false, false, false]


func _ajouter_score(points: int) -> void:
	if en_jeu:
		score += points * bonus_mult


func _flash(m: StandardMaterial3D, base: float) -> void:
	if m == null:
		return
	m.emission_energy_multiplier = base * 4.0
	var tw := create_tween()
	tw.tween_property(m, "emission_energy_multiplier", base, 0.25)


func _vibrer(cote: String, force: float) -> void:
	if manettes.has(cote):
		var c: XRController3D = manettes[cote]
		c.trigger_haptic_pulse("haptic", 0.0, force, 0.05, 0.0)


func _process(_delta: float) -> void:
	_maj_inserts()


func _maj_inserts() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for nom in inserts:
		var m: StandardMaterial3D = inserts[nom]
		var allume := false
		var clignote := false
		if not en_jeu:
			var phase := float(hash(nom) % 100) / 100.0
			allume = fmod(t * 0.8 + phase, 1.0) < 0.5
		elif nom.begins_with("INSERT_CIBLE_"):
			allume = cibles[int(nom.trim_prefix("INSERT_CIBLE_")) - 1]
		elif nom.begins_with("INSERT_COULOIR_"):
			allume = couloirs[int(nom.trim_prefix("INSERT_COULOIR_")) - 1]
		elif nom.begins_with("INSERT_BONUS_"):
			allume = bonus_mult >= int(nom.trim_prefix("INSERT_BONUS_"))
		elif nom.begins_with("INSERT_RAMPE_"):
			allume = rampes % 3 >= int(nom.trim_prefix("INSERT_RAMPE_"))
			clignote = not allume
		elif nom == "INSERT_EXTRA":
			allume = rampes % 3 == 2
		elif nom == "INSERT_TIR":
			allume = balle == 1
		else:
			clignote = true
		var e := 0.08
		if allume:
			e = 4.0
		elif clignote:
			e = 4.0 if fmod(t * 2.5, 1.0) < 0.5 else 0.08
		m.emission_energy_multiplier = e
