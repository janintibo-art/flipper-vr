extends "res://scripts/jeu.gd"

const SHADER_FLAMME := preload("res://shaders/flamme.gdshader")
const LETTRES := "BRAISE"
const DUREE_LEGENDE := 40.0
const JACKPOT_DRAGON := 200000
const SUPER_JACKPOT := 1000000
const COUPS_HERSE := 3
const PRIX_ECHOPPE := 100
const FAITE_TOIT := -0.088
const BUMPERS_MAX := 14
const RAYON_GUEULE := 0.020
const OUVERTURE_HAUT := 0.34
const OUVERTURE_BAS := 0.12
const LIEUX := ["VALCENDRE", "BOIS-NOIR", "PORT-BRUME", "TOUR GRISE", "MONT DRAK"]
const CLASSES := ["GUERRIER", "MAGE", "RODEUR", "VOLEUR", "BARDE"]
const OBJETS := [
	["BOUCLIER", "RELANCE A GAUCHE"],
	["PLUME DE VIE", "RELANCE A DROITE"],
	["POTION", "BONUS X+1"],
	["APPAT", "GELEE AFFAMEE"],
	["TORCHE", "+2 LETTRES"],
	["ARMURE", "BALLE PROTEGEE 15 S"],
	["CLE", "DONJON OUVERT"],
	["COURONNE", "250 000 POINTS"],
]
const FEU := Color(1.0, 0.33, 0.06)
const OR := Color(1.0, 0.8, 0.22)
const GELEE := Color(0.25, 0.65, 1.0)
const VERT := Color(0.4, 1.0, 0.35)

var lettres := [false, false, false, false, false, false]
var classes := [false, false, false, false, false]
var gueule_ouverte := false
var avalees := 0
var dragons_vaincus := 0
var coups_herse := 0
var herse_ouverte := false
var dernier_de := 0
var gelee_prete := true
var billes_lock: Array[RigidBody3D] = []
var slots: Array[Vector3] = []
var lieu := 0
var royaumes := 0
var pieces_or := 0
var achats := 0
var fin_legende := 0.0
var jackpots := 0
var super_pret := false
var etait_multi := false
var kickback_actif := true
var reinjection_active := false
var orbites_balle := 0
var bille_gueule: RigidBody3D = null
var liberation := false

var gueule_centre := Vector3.ZERO
var gueule_sortie := Vector3.ZERO
var gueule_dir := Vector3.ZERO
var gelee_sortie := Vector3.ZERO
var gelee_dir := Vector3.ZERO
var formes_gueule: Array[CollisionShape3D] = []
var formes_herse: Array[CollisionShape3D] = []
var pivot: Node3D
var pivot_repos := Transform3D.IDENTITY
var haut: Node3D
var haut_repos := Transform3D.IDENTITY
var bas_machoire: Node3D
var bas_repos := Transform3D.IDENTITY
var flamme: Node3D
var gorge: StandardMaterial3D
var yeux: StandardMaterial3D
var herse: Node3D
var herse_repos := Transform3D.IDENTITY
var de: Node3D
var de_repos := Transform3D.IDENTITY
var faces := {}
var gelee: Node3D
var gelee_repos := Transform3D.IDENTITY
var kicker: Node3D
var kicker_repos := Transform3D.IDENTITY
var ouverture := 0.0
var lacet := 0.0
var secousse := 0.0
var fin_flamme := 0.0
var fin_kicker := 0.0
var levee_herse := 0.0
var tremblement_herse := 0.0
var fin_de := 0.0
var angle_de := 0.0
var choix_de := Basis.IDENTITY
var tremblement_gelee := 0.0
var clapet: Node3D
var clapet_repos := Transform3D.IDENTITY
var battement := 0.0


func _preparer_table() -> void:
	for corps in get_children():
		if corps is StaticBody3D:
			var nom := String(corps.get_meta("nom", ""))
			if nom == "COL_DRAGON_GUEULE":
				formes_gueule.append(corps.get_child(0))
			elif nom == "COL_HERSE":
				formes_herse.append(corps.get_child(0))
	for k in range(1, 4):
		slots.append(_pos("GELEE_SLOT_%d" % k))
	gueule_centre = _pos("GUEULE_CAPTURE")
	gueule_sortie = _pos("GUEULE_SORTIE")
	gueule_dir = _dans_plan(_pos("GUEULE_DIR") - gueule_sortie).normalized()
	gelee_sortie = _pos("GELEE_SORTIE")
	gelee_dir = (_pos("GELEE_DIR") - gelee_sortie).normalized()
	pivot = _noeud("DRAGON_PIVOT")
	pivot_repos = _repos(pivot)
	haut = _noeud("DRAGON_HAUT")
	haut_repos = _repos(haut)
	bas_machoire = _noeud("DRAGON_BAS")
	bas_repos = _repos(bas_machoire)
	flamme = _noeud("DRAGON_FLAMME")
	if flamme:
		_creer_flammes()
		flamme.visible = false
	gorge = _materiau_unique(_noeud("DRAGON_GORGE") as MeshInstance3D)
	yeux = _materiau_unique(_noeud("DRAGON_OEIL_0") as MeshInstance3D)
	var oeil2 := _noeud("DRAGON_OEIL_1") as MeshInstance3D
	if yeux and oeil2:
		yeux.emission_enabled = true
		oeil2.material_override = yeux
	herse = _noeud("HERSE")
	herse_repos = _repos(herse)
	de = _noeud("DE")
	de_repos = _repos(de)
	for k in range(1, 21):
		var f := _noeud("DE_FACE_%d" % k)
		if f:
			faces[k] = f.transform.basis.orthonormalized()
	gelee = _noeud("GELEE")
	gelee_repos = _repos(gelee)
	clapet = _noeud("CLAPET")
	clapet_repos = _repos(clapet)
	kicker = _noeud("KICKBACK")
	kicker_repos = _repos(kicker)


func _creer_flammes() -> void:
	var m := ShaderMaterial.new()
	m.shader = SHADER_FLAMME
	var plan := PlaneMesh.new()
	plan.size = Vector2(0.085, 0.17)
	for k in 3:
		var mi := MeshInstance3D.new()
		mi.mesh = plan
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.transform = Transform3D(Basis(Vector3.BACK, k * PI / 3.0), Vector3(0, 0, -0.085))
		mi.set_instance_shader_parameter("decalage", k * 3.7)
		flamme.add_child(mi)


func _repos(n: Node3D) -> Transform3D:
	return n.transform if n else Transform3D.IDENTITY


func _reinitialiser_table() -> void:
	for b in billes_lock:
		if is_instance_valid(b):
			_retirer_bille(b)
	billes_lock.clear()
	bille_gueule = null
	lettres = [false, false, false, false, false, false]
	classes = [false, false, false, false, false]
	_regler_gueule(false)
	_regler_herse(false)
	avalees = 0
	dragons_vaincus = 0
	coups_herse = 0
	dernier_de = 0
	gelee_prete = true
	lieu = 0
	royaumes = 0
	pieces_or = 0
	achats = 0
	fin_legende = 0.0
	jackpots = 0
	super_pret = false
	etait_multi = false
	liberation = false
	kickback_actif = true
	reinjection_active = false


func _nouvelle_balle_stats() -> void:
	super._nouvelle_balle_stats()
	orbites_balle = 0


func _bonus_fin_balle() -> int:
	return rampes_balle * 6000 + cibles_balle * 2500 + spins_balle * 150 + orbites_balle * 5000 + classes.count(true) * 15000 + avalees * 25000 + pieces_or * 50 + 2000


func legende() -> bool:
	return temps < fin_legende


func _ajouter_score(points: int) -> void:
	if en_jeu:
		score += points * bonus_mult * (3 if legende() else 1)


func _activer(formes: Array[CollisionShape3D], actif: bool) -> void:
	for f in formes:
		f.set_deferred("disabled", not actif)


func _regler_gueule(ouverte: bool) -> void:
	gueule_ouverte = ouverte
	_activer(formes_gueule, not ouverte)


func _regler_herse(ouverte: bool) -> void:
	herse_ouverte = ouverte
	_activer(formes_herse, not ouverte)


func _contact_table(_type: String, corps: Node3D, b: RigidBody3D) -> void:
	var nom := String(corps.get_meta("nom", ""))
	if not (nom.begins_with("COL_DRAGON") or nom == "COL_HERSE"):
		return
	if temps - float(delais.get(nom, -10.0)) < 0.35:
		return
	delais[nom] = temps
	if nom == "COL_HERSE":
		_frapper_herse(b)
	elif nom == "COL_DRAGON_GUEULE" and not gueule_ouverte:
		_frapper_dragon(b)


func _frapper_dragon(b: RigidBody3D) -> void:
	secousse = 1.0
	_ajouter_score(8000)
	_son("dragon", b.global_position, -6.0, 1.25)
	_gagner_classe(0)
	_lettre_suivante()


func _frapper_herse(b: RigidBody3D) -> void:
	tremblement_herse = 1.0
	_ajouter_score(6000)
	_son("herse", b.global_position, -3.0, 1.1)
	coups_herse += 1
	if coups_herse >= COUPS_HERSE:
		coups_herse = 0
		_regler_herse(true)
		_annoncer("herse", "DONJON OUVERT", OR)
		_jingle("tombantes", -3.0, 1.2)
	else:
		_annoncer("herse", "HERSE %d/%d" % [coups_herse, COUPS_HERSE], OR, coups_herse)


func _cible(corps: Node3D, b: RigidBody3D) -> void:
	var nom: String = corps.get_meta("nom")
	var i := int(nom.trim_prefix("COL_CIBLE_")) - 1
	if i < 0 or i > 2 or temps - float(delais.get(nom, -10.0)) < 0.3:
		return
	delais[nom] = temps
	cibles_balle += 1
	_ajouter_score(5000)
	_son("cible", b.global_position)
	if not cibles[i]:
		cibles[i] = true
		_lettre_suivante()
	if not cibles.has(false):
		cibles = [false, false, false]
		_ajouter_score(40000)
		if gelee_prete or multibille:
			_annoncer("texte", "ECUS 40 000", OR)
		else:
			_nourrir("GELEE AFFAMEE")
		_jingle("cibles", -3.0, 1.0)


func _nourrir(texte: String) -> void:
	gelee_prete = true
	tremblement_gelee = 1.0
	_annoncer("gelee", texte, GELEE, billes_lock.size())
	_son("gelee", gelee_sortie, -2.0)


func _lettre_suivante() -> void:
	if gueule_ouverte or multibille or not en_jeu:
		return
	var k := lettres.find(false)
	if k < 0:
		return
	lettres[k] = true
	_ajouter_score(10000)
	if lettres.has(false):
		_annoncer("lettre", LETTRES, FEU, k)
		return
	_regler_gueule(true)
	_annoncer("gueule", "LA GUEULE S'OUVRE", FEU)
	_jingle("dragon", -1.0, 1.6)


func _gagner_classe(k: int) -> void:
	if not en_jeu or legende() or classes[k]:
		return
	classes[k] = true
	_ajouter_score(20000)
	if classes.has(false):
		_annoncer("classe", CLASSES[k], OR, k)
		_son("combo", bas + dir_haut * 0.4, -4.0)
		return
	classes = [false, false, false, false, false]
	fin_legende = temps + DUREE_LEGENDE
	_annoncer("legende", "LEGENDE", OR)
	_jingle("legende", 0.0, 3.5)
	for f in flashers:
		_flash(f, 3.0)


func _capteur(nom: String, b: RigidBody3D) -> void:
	var ou: Vector3 = capteurs[nom]
	match nom:
		"CAPTEUR_RAMPE_G":
			_sentier(ou)
		"CAPTEUR_RAMPE_D":
			_rampe_gelee(ou)
		"CAPTEUR_GELEE":
			_entrer_gelee(b)
		"CAPTEUR_ORBITE_G", "CAPTEUR_ORBITE_D":
			_orbite(ou)
		"CAPTEUR_SPINNER":
			var v := _dans_plan(b.linear_velocity).length()
			spinner_vitesse = clampf(v * 18.0, 8.0, 70.0) * (1.0 if b.linear_velocity.dot(dir_haut) > 0.0 else -1.0)
		"CAPTEUR_KICKBACK":
			_kickback(b)
		"CAPTEUR_REINJECTION":
			_reinjection(b)
		"CAPTEUR_SOMMET":
			if bool(b.get_meta("lancee", false)):
				b.set_meta("lancee", false)
				b.linear_velocity = -dir_droite * randf_range(0.15, 0.75) - dir_haut * 0.2
				battement = 1.0
				_son("couloir", ou, -2.0, 0.7)
		"CAPTEUR_PORTE":
			if b.linear_velocity.dot(dir_haut) < 0.0:
				b.linear_velocity = -dir_droite * 1.3 - dir_haut * 0.2
				_son("couloir", ou, -6.0, 1.4)
		_:
			if nom.begins_with("CAPTEUR_COULOIR_"):
				_couloir(int(nom.trim_prefix("CAPTEUR_COULOIR_")) - 1, ou)


func _couloir(i: int, ou: Vector3) -> void:
	couloirs[i] = true
	_ajouter_score(3000)
	_son("couloir", ou)
	if couloirs.has(false):
		return
	couloirs = [false, false, false]
	bonus_mult = mini(5, bonus_mult + 1)
	kickback_actif = true
	_annoncer("texte", "ORC BATTU  X%d" % bonus_mult, VERT)
	_jingle("cibles", -4.0, 1.0)


func _orbite(ou: Vector3) -> void:
	orbites_balle += 1
	_ajouter_score(10000)
	_son("couloir", ou, 0.0, 0.8)
	_gagner_classe(2)
	if not gelee_prete and not multibille and billes_lock.size() < 3:
		_nourrir("GELEE AFFAMEE")


func _jackpot(ou: Vector3) -> void:
	jackpots += 1
	_ajouter_score(JACKPOT_DRAGON)
	_annoncer("jackpot", "JACKPOT", OR, JACKPOT_DRAGON)
	_jingle("jackpot", -2.0, 2.0)
	_son("rampe", ou, -4.0)
	if jackpots >= 3 and not super_pret:
		super_pret = true
		_annoncer("texte", "SUPER : LA GUEULE", FEU)


func _sentier(ou: Vector3) -> void:
	rampes += 1
	rampes_balle += 1
	_ajouter_score(25000)
	_son("rampe", ou, -2.0)
	_gagner_classe(4)
	_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	if multibille:
		_jackpot(ou)
		return
	if not en_jeu:
		return
	lieu += 1
	if lieu < 5:
		_annoncer("lieu", LIEUX[lieu - 1], OR, lieu)
		return
	lieu = 0
	royaumes += 1
	if royaumes == 1:
		balle = maxi(1, balle - 1)
		_annoncer("lieu", LIEUX[4], OR, 5)
		_annoncer("extra", "EXTRA BALL", Color(1.0, 0.3, 0.5))
		_jingle("extra_ball", -2.0, 2.0)
	else:
		_ajouter_score(300000)
		_annoncer("jackpot", "ROYAUME", OR, 300000)
		_jingle("jackpot", -2.0, 2.0)


func _rampe_gelee(ou: Vector3) -> void:
	rampes += 1
	rampes_balle += 1
	_ajouter_score(20000)
	_son("rampe", ou, -2.0, 0.9)
	_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	if multibille:
		_jackpot(ou)


func _entrer_gelee(b: RigidBody3D) -> void:
	tremblement_gelee = 1.0
	_son("gelee", b.global_position, -2.0)
	if multibille or liberation or not gelee_prete or not en_jeu or billes_lock.size() >= 3:
		return
	gelee_prete = false
	var k := billes_lock.size()
	b.set_meta("etat", "lock")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	billes_lock.append(b)
	var tw := create_tween()
	tw.tween_property(b, "global_position", slots[k], 0.8).set_trans(Tween.TRANS_SINE)
	_ajouter_score(40000)
	if billes_lock.size() < 3:
		_annoncer("gelee", "BILLE GOBEE %d" % billes_lock.size(), GELEE, billes_lock.size())
		_jingle("lock", -3.0, 1.8)
		await get_tree().create_timer(1.2, false).timeout
		if en_jeu:
			_servir_bille(false)
		return
	_indigestion()


func _debut_multi() -> void:
	multibille = true
	etait_multi = true
	jackpots = 0
	super_pret = false
	_regler_gueule(true)
	_regler_herse(true)
	for f in flashers:
		_flash(f, 3.0)


func _indigestion() -> void:
	_debut_multi()
	liberation = true
	_annoncer("indigestion", "INDIGESTION", GELEE)
	_jingle("multibille", 0.0, 3.5)
	await get_tree().create_timer(2.2, false).timeout
	fin_ball_save = temps + DUREE_BALL_SAVE + 3.0
	var a_liberer := billes_lock.duplicate()
	for b in a_liberer:
		if not is_instance_valid(b) or not (b in billes_lock):
			continue
		var tw := create_tween()
		tw.tween_property(b, "global_position", gelee_sortie, 0.35)
		await tw.finished
		if not is_instance_valid(b):
			continue
		billes_lock.erase(b)
		b.set_meta("etat", "jeu")
		b.set_meta("sans_capture", temps + 0.8)
		b.freeze = false
		b.linear_velocity = gelee_dir * 0.9
		tremblement_gelee = 1.0
		_son("ejection", gelee_sortie)
		await get_tree().create_timer(0.6, false).timeout
	liberation = false


func _avaler(b: RigidBody3D) -> void:
	bille_gueule = b
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	var tw := create_tween()
	tw.tween_property(b, "global_position", gueule_centre, 0.12)
	_son("avale", gueule_centre)
	secousse = 0.6
	var attente := 1.4
	if multibille:
		if super_pret:
			super_pret = false
			jackpots = 0
			_ajouter_score(SUPER_JACKPOT)
			_annoncer("jackpot", "SUPER JACKPOT", OR, SUPER_JACKPOT)
			_jingle("super_jackpot", 0.0, 2.5)
		else:
			_jackpot(gueule_centre)
	else:
		lettres = [false, false, false, false, false, false]
		_regler_gueule(false)
		avalees += 1
		attente = 2.4
		match avalees:
			1:
				_ajouter_score(150000)
				_annoncer("combat", "PREMIER SANG", FEU, 1)
				_jingle("flammes", -2.0, 2.0)
			2:
				_ajouter_score(300000)
				_annoncer("combat", "FUREUR DU DRAGON", FEU, 2)
				_jingle("surcharge", -1.0, 3.0)
				_debut_multi()
				_servir_bille(true)
				fin_ball_save = temps + DUREE_BALL_SAVE + 2.0
			_:
				avalees = 0
				dragons_vaincus += 1
				_ajouter_score(SUPER_JACKPOT)
				_annoncer("vaincu", "DRAGON VAINCU", OR, SUPER_JACKPOT)
				_jingle("victoire", 0.0, 4.0)
				attente = 3.2
	await get_tree().create_timer(attente, false).timeout
	bille_gueule = null
	if not is_instance_valid(b):
		return
	_activer(formes_gueule, false)
	fin_flamme = temps + 0.9
	_son("flammes", gueule_centre)
	await get_tree().create_timer(0.35, false).timeout
	if not is_instance_valid(b):
		return
	b.global_position = gueule_sortie
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 1.2)
	b.freeze = false
	b.linear_velocity = gueule_dir * randf_range(1.7, 2.0)
	_vibrer("G", 0.6)
	_vibrer("D", 0.6)
	await get_tree().create_timer(0.6, false).timeout
	if not gueule_ouverte:
		_activer(formes_gueule, true)


func _bumper(corps: Node3D, b: RigidBody3D) -> void:
	if temps < float(b.get_meta("bumper_calme", 0.0)):
		return
	super._bumper(corps, b)
	var serie := int(b.get_meta("bumper_serie", 0)) + 1 if temps - float(b.get_meta("bumper_dernier", -10.0)) < 0.9 else 1
	b.set_meta("bumper_dernier", temps)
	var d := _dans_plan(b.global_position - corps.global_position).normalized()
	if d.dot(dir_haut) < -0.2:
		var cote := -1.0 if (b.global_position - bas).dot(dir_droite) < FAITE_TOIT else 1.0
		b.linear_velocity = (d + dir_droite * cote * 0.9).normalized() * 1.2
	if serie >= BUMPERS_MAX:
		serie = 0
		b.set_meta("bumper_calme", temps + 1.8)
	b.set_meta("bumper_serie", serie)
	if not en_jeu:
		return
	pieces_or += 10
	if pieces_or == PRIX_ECHOPPE:
		_annoncer("texte", "ECHOPPE OUVERTE", VERT)
		_son("achat", corps.global_position, -4.0)


func _kickback(b: RigidBody3D) -> void:
	if not kickback_actif or b.linear_velocity.dot(dir_haut) > 0.0:
		return
	kickback_actif = false
	b.linear_velocity = dir_haut * 3.1 + dir_droite * 0.12
	fin_kicker = temps + 0.15
	_son("kickback", b.global_position)
	_vibrer("G", 0.8)
	_annoncer("texte", "BOUCLIER", FEU)


func _reinjection(b: RigidBody3D) -> void:
	if not reinjection_active or b.linear_velocity.dot(dir_haut) > 0.0 or b.get_meta("etat") != "jeu":
		return
	reinjection_active = false
	b.set_meta("etat", "perdue")
	b.freeze = true
	_son("reinjection", b.global_position)
	_annoncer("texte", "RENAISSANCE", VERT)
	_reinjecter.call_deferred(b)


func _reinjecter(b: RigidBody3D) -> void:
	if is_instance_valid(b):
		_retirer_bille(b)
	_servir_bille(true)


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	var attente := 0.8
	if en_jeu:
		attente = _donjon() if int(t["index"]) == 1 else _echoppe()
	await get_tree().create_timer(attente, false).timeout
	if is_instance_valid(b):
		_ejecter(b, t)


func _ejecter(b: RigidBody3D, t: Dictionary) -> void:
	super._ejecter(b, t)
	if int(t["index"]) != 1:
		return
	await get_tree().create_timer(0.7, false).timeout
	if not multibille and herse_ouverte:
		_regler_herse(false)


func _donjon() -> float:
	_gagner_classe(1)
	if multibille:
		_jackpot(trous[0]["centre"])
		return 1.0
	_lancer_de(randi_range(1, 20))
	return 3.2


func _lancer_de(n: int) -> void:
	dernier_de = n
	fin_de = temps + 1.6
	if faces.has(n) and de:
		var vers := (normale * 0.80 - dir_haut * 0.60).normalized()
		var droite := dir_haut.cross(vers).normalized()
		if droite.dot(dir_droite) < 0.0:
			droite = -droite
		var en_haut := vers.cross(droite).normalized()
		var voulu := Basis(droite, vers, -en_haut)
		var parent := (de.get_parent() as Node3D).global_transform.basis.orthonormalized()
		choix_de = parent.inverse() * voulu * (faces[n] as Basis).inverse()
	_annoncer("de", "", OR, n)
	_jingle("de", -2.0, 1.6)
	await get_tree().create_timer(1.7, false).timeout
	if not en_jeu:
		return
	if n == 1:
		_ajouter_score(1000)
		_annoncer("resultat", "ECHEC CRITIQUE", Color(1.0, 0.2, 0.15), 1)
		_jingle("bille_perdue", -6.0, 1.0)
	elif n <= 7:
		_ajouter_score(n * 10000)
		_annoncer("resultat", "TROLL : FUITE", Color(1.0, 0.6, 0.2), n * 10000)
	elif n <= 13:
		_ajouter_score(n * 15000)
		pieces_or += 50
		_annoncer("resultat", "COFFRE +50 PO", OR, n * 15000)
		_jingle("coffre", -3.0, 1.0)
	elif n <= 19:
		_ajouter_score(n * 20000)
		reinjection_active = true
		_annoncer("resultat", "TROLL VAINCU", VERT, n * 20000)
		_jingle("jackpot", -3.0, 1.5)
	else:
		_ajouter_score(500000)
		balle = maxi(1, balle - 1)
		_annoncer("critique", "20 CRITIQUE", OR, 500000)
		_annoncer("extra", "EXTRA BALL", Color(1.0, 0.3, 0.5))
		_jingle("critique", 0.0, 2.5)


func _echoppe() -> float:
	_gagner_classe(3)
	_ajouter_score(10000)
	if multibille:
		return 0.5
	if pieces_or < PRIX_ECHOPPE:
		pieces_or += 20
		_annoncer("texte", "ECHOPPE +20 PO", OR)
		_jingle("coffre", -6.0, 0.6)
		return 0.8
	pieces_or -= PRIX_ECHOPPE
	achats += 1
	var possibles := []
	for k in OBJETS.size():
		if (k == 0 and kickback_actif) or (k == 1 and reinjection_active) or (k == 2 and bonus_mult >= 5):
			continue
		if (k == 3 and gelee_prete) or (k == 4 and gueule_ouverte) or (k == 6 and herse_ouverte):
			continue
		possibles.append(k)
	var i: int = possibles.pick_random()
	match i:
		0:
			kickback_actif = true
		1:
			reinjection_active = true
		2:
			bonus_mult += 1
		3:
			gelee_prete = true
		4:
			_lettre_suivante()
			_lettre_suivante()
		5:
			fin_ball_save = maxf(fin_ball_save, temps + 15.0)
		6:
			coups_herse = 0
			_regler_herse(true)
		7:
			_ajouter_score(250000)
	_annoncer("achat", OBJETS[i][0], VERT, i)
	_jingle("achat", -2.0, 1.5)
	return 2.4


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 7340250
	lieu = 3
	pieces_or = 140
	cibles = [true, false, true]
	couloirs = [true, false, true]
	lettres = [true, true, true, true, true, false]
	classes = [true, false, true, true, false]
	bonus_mult = 3
	reinjection_active = true
	_regler_gueule(true)
	ouverture = 1.0
	_regler_herse(true)
	levee_herse = 1.0
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = bas + dir_haut * 0.24 + dir_droite * (CX - 0.035) + normale * RAYON
	var b2 := _creer_bille()
	b2.freeze = true
	b2.global_position = bas + dir_haut * 0.50 + dir_droite * 0.030 + normale * RAYON
	for k in 2:
		var bl := _creer_bille()
		bl.freeze = true
		bl.set_meta("etat", "lock")
		bl.global_position = slots[k]
		billes_lock.append(bl)
	fin_flamme = temps + 60.0
	_annoncer("gueule", "LA GUEULE S'OUVRE", FEU)


func _maj_table_physique(_delta: float) -> void:
	if etait_multi and not multibille:
		etait_multi = false
		super_pret = false
		jackpots = 0
		gelee_prete = billes_lock.is_empty() or gelee_prete
		_regler_gueule(false)
		_regler_herse(false)
		coups_herse = 0
	for b in billes:
		var rel_b := b.global_position - bas
		if rel_b.dot(dir_droite) > x_lanceur and rel_b.dot(dir_haut) < 0.5:
			b.set_meta("lancee", true)
	if not gueule_ouverte or bille_gueule != null:
		return
	for b in billes:
		if b.get_meta("etat") != "jeu" or b.freeze or temps < float(b.get_meta("sans_capture")):
			continue
		var rel := b.global_position - gueule_centre
		if _dans_plan(rel).length() < RAYON_GUEULE and absf(rel.dot(normale)) < 0.02:
			_avaler(b)
			return


func _maj_table(delta: float) -> void:
	_maj_dragon(delta)
	if herse:
		levee_herse = move_toward(levee_herse, 1.0 if herse_ouverte else 0.0, delta * 3.0)
		tremblement_herse = move_toward(tremblement_herse, 0.0, delta * 3.0)
		var dx := sin(temps * 70.0) * 0.0012 * tremblement_herse
		herse.transform = Transform3D(herse_repos.basis, herse_repos.origin + Vector3(dx, levee_herse * 0.036, 0))
	if de:
		if temps < fin_de:
			angle_de += delta * lerpf(6.0, 26.0, clampf((fin_de - temps) / 1.6, 0.0, 1.0))
			de.transform.basis = Basis(Vector3(0.6, 0.7, 0.4).normalized(), angle_de) * Basis(Vector3.RIGHT, angle_de * 0.7)
		elif dernier_de > 0:
			de.transform.basis = de.transform.basis.orthonormalized().slerp(choix_de.orthonormalized(), minf(1.0, delta * 12.0))
		else:
			de.transform = Transform3D(de_repos.basis * Basis(Vector3.UP, temps * 0.6), de_repos.origin)
	if gelee:
		tremblement_gelee = move_toward(tremblement_gelee, 0.0, delta * 0.8)
		var a := 0.006 + 0.035 * tremblement_gelee
		var o := sin(temps * (2.2 + 14.0 * tremblement_gelee)) * a
		gelee.transform = Transform3D(gelee_repos.basis.scaled(Vector3(1.0 + o, 1.0 - o, 1.0 + o * 0.6)), gelee_repos.origin)
	if clapet:
		battement = move_toward(battement, 0.0, delta * 1.5)
		clapet.transform = Transform3D(clapet_repos.basis * Basis(Vector3.FORWARD, battement * sin(temps * 22.0) * 0.9), clapet_repos.origin)
	if kicker:
		kicker.transform = Transform3D(kicker_repos.basis, kicker_repos.origin + Vector3(0, 0, -0.014 if temps < fin_kicker else 0.0))


func _maj_dragon(delta: float) -> void:
	secousse = move_toward(secousse, 0.0, delta * 1.4)
	var crache := temps < fin_flamme
	var voulu := 1.0 if gueule_ouverte or crache else 0.0
	if bille_gueule != null:
		voulu = 0.18 + 0.14 * sin(temps * 13.0)
	ouverture = move_toward(ouverture, voulu, delta * (7.0 if crache else 4.0))
	var cible_lacet := sin(temps * 0.45) * 0.05
	if pivot and not gueule_ouverte and not crache and bille_gueule == null:
		var proche := 0.45
		var vers := pivot.global_transform.basis.orthonormalized()
		for b in billes:
			if is_instance_valid(b) and b.get_meta("etat") == "jeu":
				var d := b.global_position - pivot.global_position
				if d.length() < proche:
					proche = d.length()
					var parent := (pivot.get_parent() as Node3D).global_transform.basis.orthonormalized() * pivot_repos.basis.orthonormalized()
					var local := parent.inverse() * d
					cible_lacet = clampf(atan2(-local.x, -local.z), -0.10, 0.10)
	lacet = lerpf(lacet, cible_lacet, minf(1.0, delta * 4.0))
	var souffle := sin(temps * 1.6) * 0.012
	if pivot:
		var tremble := sin(temps * 55.0) * 0.05 * secousse
		pivot.transform = Transform3D(pivot_repos.basis * Basis(Vector3.UP, lacet + tremble), pivot_repos.origin)
	if haut:
		haut.transform = Transform3D(haut_repos.basis * Basis(Vector3.RIGHT, maxf(0.0, ouverture * OUVERTURE_HAUT + souffle)), haut_repos.origin)
	if bas_machoire:
		bas_machoire.transform = Transform3D(bas_repos.basis * Basis(Vector3.RIGHT, -ouverture * OUVERTURE_BAS), bas_repos.origin)
	if flamme:
		flamme.visible = crache
		if crache:
			var f := clampf((fin_flamme - temps) / 0.25, 0.0, 1.0)
			var v := 0.85 + 0.15 * sin(temps * 47.0)
			flamme.scale = Vector3(0.8 + 0.2 * sin(temps * 61.0), 0.9 + 0.1 * sin(temps * 39.0), v) * maxf(f, 0.05)
	if gorge:
		gorge.emission_energy_multiplier = (0.6 + 4.5 * ouverture + (4.0 if crache else 0.0) + sin(temps * 9.0) * 0.4) * lumiere
	if yeux:
		var pulsation := 0.5 + 0.5 * sin(temps * (9.0 if gueule_ouverte else 2.0))
		yeux.emission_energy_multiplier = (0.25 + (1.6 * pulsation if gueule_ouverte or multibille else 0.15 * pulsation) + 2.0 * secousse) * lumiere


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_BRAISE_"):
		allume = lettres[int(nom.right(1)) - 1]
		clignote = gueule_ouverte
	elif nom.begins_with("INSERT_CLASSE_"):
		allume = classes[int(nom.right(1)) - 1]
		clignote = legende()
	elif nom.begins_with("INSERT_LIEU_"):
		var k := int(nom.right(1))
		allume = lieu >= k
		clignote = k == lieu + 1
	elif nom.begins_with("INSERT_GELEE_"):
		var k2 := int(nom.right(1))
		allume = billes_lock.size() >= k2
		clignote = multibille or (gelee_prete and k2 == billes_lock.size() + 1)
	elif nom.begins_with("INSERT_DONJON_"):
		allume = coups_herse >= int(nom.right(1))
		clignote = herse_ouverte
	elif nom == "INSERT_GUEULE":
		clignote = gueule_ouverte
	elif nom == "INSERT_ECHOPPE":
		clignote = pieces_or >= PRIX_ECHOPPE
	elif nom == "INSERT_KICKBACK":
		allume = kickback_actif
	elif nom == "INSERT_REINJECTION":
		allume = reinjection_active
	elif nom.begins_with("INSERT_ORBITE_"):
		allume = not classes[2]
		clignote = not gelee_prete and not multibille
	elif nom == "INSERT_EXTRA":
		allume = lieu == 4 and royaumes == 0
	elif nom.begins_with("INSERT_RAMPEG_"):
		allume = lieu < 5
		clignote = multibille or lieu == 4
	elif nom.begins_with("INSERT_RAMPED_"):
		clignote = multibille or gelee_prete
	else:
		return super._etat_insert(nom)
	return [allume, clignote]
