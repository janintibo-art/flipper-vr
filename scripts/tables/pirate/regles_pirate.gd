extends "res://scripts/jeu.gd"

const LETTRES := "KRAKEN"
const SOURCES_LETTRES := ["rampe", "rampe_g", "orbite", "spinner", "couloirs", "tombantes"]
const DUREE_KRAKEN := 30.0
const SPINS_LETTRE := 15
const RAMPES_EXTRA := 6
const SUPER_JACKPOT := 500000
const TRESORS := [
	["DOUBLONS", 50000],
	["RUBIS", 75000],
	["COURONNE", 150000],
	["KICKBACK", 25000],
	["BALL SAVE", 25000],
	["BONUS X+1", 25000],
	["EXTRA BALL", 10000],
]

var tombantes := {}
var tombantes_baissees := [false, false, false]
var cale_ouverte := false
var coffre_pret := false
var kickback_actif := true
var lettres := [false, false, false, false, false, false]
var fin_kraken := 0.0
var spins_lettre := 0
var super_pret := false
var couvercle: Node3D
var couvercle_repos := Transform3D.IDENTITY
var angle_couvercle := 0.0
var ouverture_forcee := 0.0
var galion: Node3D
var galion_repos := Transform3D.IDENTITY
var kicker: Node3D
var kicker_repos := Transform3D.IDENTITY
var fin_kicker := 0.0
var feux_canon: Array[StandardMaterial3D] = []
var balancement := 0.0


func _preparer_table() -> void:
	for corps in get_children():
		if corps is StaticBody3D and String(corps.get_meta("nom", "")).begins_with("COL_TOMBANTE_"):
			var i := int(String(corps.get_meta("nom")).trim_prefix("COL_TOMBANTE_"))
			var v := _noeud("TOMBANTE_%d" % i)
			tombantes[i] = {"corps": corps, "visuel": v, "repos": v.transform if v else Transform3D.IDENTITY}
	couvercle = _noeud("COFFRE_COUVERCLE")
	if couvercle:
		couvercle_repos = couvercle.transform
	galion = _noeud("GALION")
	if galion:
		galion_repos = galion.transform
	kicker = _noeud("KICKBACK")
	if kicker:
		kicker_repos = kicker.transform
	for k in [1, 2]:
		var m := _materiau_unique(_noeud("CANON_FEU_%d" % k) as MeshInstance3D)
		if m:
			m.emission_enabled = true
			m.emission_energy_multiplier = 0.0
			feux_canon.append(m)


func _reinitialiser_table() -> void:
	_relever_tombantes()
	cale_ouverte = false
	coffre_pret = false
	kickback_actif = true
	lettres = [false, false, false, false, false, false]
	fin_kraken = 0.0
	spins_lettre = 0
	super_pret = false


func _nouvelle_balle_stats() -> void:
	super._nouvelle_balle_stats()
	spins_lettre = 0


func _bonus_fin_balle() -> int:
	var n_lettres := lettres.count(true)
	return rampes_balle * 6000 + cibles_balle * 2500 + spins_balle * 150 + n_lettres * 10000 + 2000


func _ajouter_score(points: int) -> void:
	if en_jeu:
		var mult := 2 if mode_kraken() else 1
		score += points * bonus_mult * mult


func mode_kraken() -> bool:
	return temps < fin_kraken


func _relever_tombantes() -> void:
	tombantes_baissees = [false, false, false]
	for i in tombantes:
		var info: Dictionary = tombantes[i]
		var corps: StaticBody3D = info["corps"]
		for f in corps.get_children():
			if f is CollisionShape3D:
				f.set_deferred("disabled", false)
		var v: Node3D = info["visuel"]
		if v:
			var tw := create_tween()
			tw.tween_property(v, "transform", info["repos"], 0.12)


func _contact_table(type: String, corps: Node3D, b: RigidBody3D) -> void:
	if type != "tombante":
		return
	var i := int(String(corps.get_meta("nom")).trim_prefix("COL_TOMBANTE_"))
	if i < 1 or i > 3 or tombantes_baissees[i - 1]:
		return
	tombantes_baissees[i - 1] = true
	for f in corps.get_children():
		if f is CollisionShape3D:
			f.set_deferred("disabled", true)
	var info: Dictionary = tombantes[i]
	var v: Node3D = info["visuel"]
	if v:
		var repos: Transform3D = info["repos"]
		var tw := create_tween()
		tw.tween_property(v, "transform", Transform3D(repos.basis, repos.origin - Vector3(0, 0.027, 0)), 0.05)
	_ajouter_score(7500)
	cibles_balle += 1
	_son("tombante", b.global_position)
	if not tombantes_baissees.has(false):
		cale_ouverte = true
		_gagner_lettre(5)
		_annoncer("cale", "CALE OUVERTE", Color(1.0, 0.75, 0.2))
		_jingle("tombantes", -3.0, 1.2)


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
		cibles = [false, false, false]
		_ajouter_score(40000)
		coffre_pret = true
		var relance := not kickback_actif
		kickback_actif = true
		_annoncer("carte", "CARTE COMPLETE", Color(1.0, 0.85, 0.3), 1 if relance else 0)
		_jingle("cibles", -3.0, 1.0)


func _gagner_lettre(k: int) -> void:
	if mode_kraken() or lettres[k]:
		return
	lettres[k] = true
	_ajouter_score(15000)
	if lettres.has(false):
		_annoncer("lettre", LETTRES, Color(0.3, 1.0, 0.8), k)
		return
	lettres = [false, false, false, false, false, false]
	fin_kraken = temps + DUREE_KRAKEN
	_annoncer("kraken", "LE KRAKEN", Color(0.4, 1.0, 0.5))
	_jingle("kraken", 0.0, 3.5)
	_tir_canons()


func _capteur(nom: String, b: RigidBody3D) -> void:
	var ou: Vector3 = capteurs[nom]
	if nom == "CAPTEUR_RAMPE" or nom == "CAPTEUR_RAMPE_G":
		rampes += 1
		rampes_balle += 1
		_ajouter_score(25000)
		_son("rampe", ou, -2.0)
		_gagner_lettre(0 if nom == "CAPTEUR_RAMPE" else 1)
		if multibille:
			_ajouter_score(VALEUR_JACKPOT)
			super_pret = true
			_annoncer("jackpot", "JACKPOT", Color(1.0, 0.8, 0.15), VALEUR_JACKPOT)
			_jingle("jackpot", -2.0, 2.0)
			_tir_canons()
		elif rampes % RAMPES_EXTRA == 0 and en_jeu:
			_extra_ball()
		else:
			_annoncer("rampe", "RAMPE", Color(0.95, 0.7, 0.3), rampes % RAMPES_EXTRA)
		_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	elif nom == "CAPTEUR_ORBITE":
		_ajouter_score(10000)
		_son("couloir", ou, 0.0, 0.8)
		_gagner_lettre(2)
		_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	elif nom == "CAPTEUR_SPINNER":
		var v := _dans_plan(b.linear_velocity).length()
		spinner_vitesse = clampf(v * 18.0, 8.0, 70.0) * (1.0 if b.linear_velocity.dot(dir_haut) > 0.0 else -1.0)
	elif nom == "CAPTEUR_KICKBACK":
		_kickback(b)
	elif nom.begins_with("CAPTEUR_COULOIR_"):
		var i := int(nom.trim_prefix("CAPTEUR_COULOIR_")) - 1
		couloirs[i] = true
		_ajouter_score(3000)
		_son("couloir", ou)
		if not couloirs.has(false):
			couloirs = [false, false, false]
			bonus_mult = mini(5, bonus_mult + 1)
			_gagner_lettre(4)
			_annoncer("texte", "BONUS X%d" % bonus_mult, Color(0.3, 0.7, 1.0))
			_jingle("cibles", -4.0, 1.0)


func _kickback(b: RigidBody3D) -> void:
	if not kickback_actif or b.linear_velocity.dot(dir_haut) > 0.0:
		return
	kickback_actif = false
	b.linear_velocity = dir_haut * 3.1 + dir_droite * 0.12
	fin_kicker = temps + 0.15
	_son("kickback", b.global_position)
	_vibrer("G", 0.8)
	_annoncer("texte", "KICKBACK", Color(1.0, 0.4, 0.2))


func _extra_ball() -> void:
	balle = maxi(1, balle - 1)
	_annoncer("extra", "EXTRA BALL", Color(1.0, 0.2, 0.5))
	_jingle("extra_ball", -2.0, 2.0)


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	var i: int = t["index"]
	if i == 1:
		await _coffre(b, t)
	else:
		await _cale(b, t)


func _coffre(b: RigidBody3D, t: Dictionary) -> void:
	ouverture_forcee = temps + 2.5
	if not en_jeu:
		await get_tree().create_timer(0.8, false).timeout
		_ejecter(b, t)
		return
	if multibille and super_pret:
		super_pret = false
		_ajouter_score(SUPER_JACKPOT)
		_annoncer("jackpot", "SUPER JACKPOT", Color(1.0, 0.85, 0.2), SUPER_JACKPOT)
		_jingle("jackpot", 0.0, 2.5)
		_tir_canons()
		await get_tree().create_timer(1.4, false).timeout
		_ejecter(b, t)
		return
	if not coffre_pret:
		_ajouter_score(10000)
		_son("coffre", c_pos(t), -4.0)
		await get_tree().create_timer(0.8, false).timeout
		_ejecter(b, t)
		return
	coffre_pret = false
	var tirage_tresor := randi() % TRESORS.size()
	if tirage_tresor == TRESORS.size() - 1 and randf() > 0.4:
		tirage_tresor = 0
	var tresor: Array = TRESORS[tirage_tresor]
	var nom_tresor: String = tresor[0]
	_ajouter_score(int(tresor[1]))
	match nom_tresor:
		"KICKBACK":
			kickback_actif = true
		"BALL SAVE":
			fin_ball_save = temps + 15.0
		"BONUS X+1":
			bonus_mult = mini(5, bonus_mult + 1)
		"EXTRA BALL":
			balle = maxi(1, balle - 1)
	_annoncer("tresor", nom_tresor, Color(1.0, 0.8, 0.25), int(tresor[1]))
	_jingle("tresor", -2.0, 2.5)
	_son("coffre", c_pos(t))
	await get_tree().create_timer(2.2, false).timeout
	_ejecter(b, t)


func c_pos(t: Dictionary) -> Vector3:
	return t["centre"]


func _cale(b: RigidBody3D, t: Dictionary) -> void:
	_ajouter_score(15000)
	if not en_jeu:
		await get_tree().create_timer(0.8, false).timeout
		_ejecter(b, t)
		return
	if multibille:
		_ajouter_score(100000)
		_annoncer("jackpot", "BUTIN", Color(1.0, 0.75, 0.2), 100000)
		_jingle("jackpot", -2.0, 2.0)
		await get_tree().create_timer(1.0, false).timeout
		_ejecter(b, t)
		return
	if not cale_ouverte:
		await get_tree().create_timer(0.7, false).timeout
		_ejecter(b, t)
		return
	cale_ouverte = false
	_relever_tombantes()
	locks += 1
	if locks < 2:
		_annoncer("lock", "LOCK %d" % locks, Color(1.0, 0.7, 0.2), locks)
		_jingle("lock", -3.0, 1.8)
		await get_tree().create_timer(1.2, false).timeout
		_retirer_bille(b)
		_servir_bille(false)
		return
	locks = 0
	multibille = true
	super_pret = false
	_annoncer("abordage", "ABORDAGE", Color(1.0, 0.3, 0.15))
	_jingle("abordage", 0.0, 4.0)
	_tir_canons()
	await get_tree().create_timer(2.6, false).timeout
	fin_ball_save = temps + DUREE_BALL_SAVE
	_ejecter(b, t)
	await get_tree().create_timer(0.5, false).timeout
	_tir_canons()
	_servir_bille(true)
	await get_tree().create_timer(1.2, false).timeout
	_servir_bille(true)


func _tir_canons() -> void:
	balancement = 1.0
	for k in feux_canon.size():
		var m := feux_canon[k]
		var tw := create_tween()
		tw.tween_interval(0.18 * k)
		tw.tween_callback(func() -> void:
			m.emission_energy_multiplier = 25.0
			if galion:
				_son("canon", galion.global_position, -2.0, randf_range(0.9, 1.1))
		)
		tw.tween_property(m, "emission_energy_multiplier", 0.0, 0.45)


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 3125400
	rampes = 3
	locks = 1
	multibille = true
	cibles = [true, false, true]
	couloirs = [true, false, true]
	lettres = [true, true, false, true, false, false]
	coffre_pret = true
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = bas + dir_haut * 0.24 + dir_droite * (CX - 0.035) + normale * RAYON
	var b2 := _creer_bille()
	b2.freeze = true
	b2.global_position = bas + dir_haut * 0.48 + dir_droite * 0.10 + normale * RAYON
	_annoncer("abordage", "ABORDAGE", Color(1.0, 0.3, 0.15))


func _maj_table_physique(_delta: float) -> void:
	if spins_balle - spins_lettre >= SPINS_LETTRE:
		spins_lettre = spins_balle
		_gagner_lettre(3)


func _maj_table(delta: float) -> void:
	if couvercle:
		var ouvert := (coffre_pret and en_jeu) or temps < ouverture_forcee or not en_jeu
		var cible := 1.15 if ouvert else 0.0
		if not en_jeu and temps >= ouverture_forcee:
			cible = 0.35 + 0.35 * sin(temps * 0.8)
		angle_couvercle = move_toward(angle_couvercle, cible, delta * 2.5)
		couvercle.transform = Transform3D(couvercle_repos.basis * Basis(Vector3.RIGHT, -angle_couvercle), couvercle_repos.origin)
	if galion:
		balancement = move_toward(balancement, 0.0, delta * 0.4)
		var force := 0.03 + (0.06 if multibille or mode_kraken() else 0.0) + balancement * 0.08
		var roulis := sin(temps * 1.3) * force
		var tangage := sin(temps * 0.9 + 1.0) * force * 0.5
		galion.transform = Transform3D(galion_repos.basis * Basis(Vector3.RIGHT, roulis) * Basis(Vector3.BACK, tangage), galion_repos.origin)
	if kicker:
		var sortie := 0.014 if temps < fin_kicker else 0.0
		kicker.transform = Transform3D(kicker_repos.basis, kicker_repos.origin + Vector3(0, 0, -sortie))


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_KRAKEN_"):
		var k := int(nom.trim_prefix("INSERT_KRAKEN_")) - 1
		allume = lettres[k]
		clignote = mode_kraken()
	elif nom.begins_with("INSERT_TOMBANTE_"):
		var k2 := int(nom.trim_prefix("INSERT_TOMBANTE_")) - 1
		allume = tombantes_baissees[k2]
	elif nom == "INSERT_CALE":
		clignote = cale_ouverte or multibille
	elif nom.begins_with("INSERT_LOCK_"):
		var k3 := int(nom.trim_prefix("INSERT_LOCK_"))
		allume = locks >= k3
		clignote = not allume and cale_ouverte
	elif nom == "INSERT_COFFRE":
		clignote = coffre_pret or super_pret
	elif nom == "INSERT_KICKBACK":
		allume = kickback_actif
	elif nom == "INSERT_JACKPOT":
		clignote = multibille
	elif nom == "INSERT_EXTRA":
		allume = rampes % RAMPES_EXTRA == RAMPES_EXTRA - 1
	elif nom.begins_with("INSERT_RAMPE_") or nom.begins_with("INSERT_RAMPEG_"):
		var k4 := int(nom.right(1))
		allume = (rampes % RAMPES_EXTRA) * 3 / RAMPES_EXTRA >= k4
		clignote = multibille or not allume
	else:
		return super._etat_insert(nom)
	return [allume, clignote]
