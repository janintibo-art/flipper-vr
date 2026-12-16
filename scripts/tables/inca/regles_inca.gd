extends "res://scripts/jeu.gd"

const LETTRES := "CONDOR"
const DUREE_OVERDRIVE := 30.0
const FENETRE_COMBO := 3.0
const PALIERS_COMBO := [3, 5, 8, 12, 16, 20, 30]
const SPINS_LETTRE := 15
const RAMPES_EXTRA := 8
const SUPER_JACKPOT := 1000000
const JACKPOT_INCA := 250000
const VALEUR_CHEMIN := 50000
const RAYON_NOYAU := 0.024
const TENUE_NOYAU := 2.0
const FENETRE_BOUCLE := 2.5
const HACKS := [
	["OR DU SOLEIL", 75000],
	["DISQUE D'INTI", 25000],
	["KICKBACK", 25000],
	["2E VIE", 25000],
	["BALL SAVE", 25000],
	["BONUS X+1", 25000],
	["LETTRE", 20000],
	["IDOLES", 25000],
	["EXTRA BALL", 10000],
]

var tombantes := {}
var tombantes_baissees := [false, false, false, false]
var chambre_ouverte := false
var billes_lock: Array[RigidBody3D] = []
var slots: Array[Vector3] = []
var chambre_sortie := Vector3.ZERO
var chambre_dir := Vector3.ZERO
var lettres := [false, false, false, false, false, false]
var fin_overdrive := 0.0
var spins_lettre := 0
var jackpots := 0
var super_pret := false
var terminal_pret := false
var noyau_actif := false
var noyau_centre := Vector3.ZERO
var noyau_captures := 0
var tenue := {}
var kickback_actif := true
var reinjection_active := false
var derniere_orbite := {"G": -10.0, "D": -10.0}
var boucles := 0
var noyaux_balle := 0
var etait_multi := false
var noyau: Node3D
var noyau_repos := Transform3D.IDENTITY
var anneaux := []
var angle_anneaux := 0.0
var tete: Node3D
var tete_repos := Transform3D.IDENTITY
var lacet_tete := 0.0
var visiere: StandardMaterial3D
var ailes := []
var chemins := 0
var chemins_balle := 0
var fin_pont := 0.0
var yeux2: MeshInstance3D
var combo := 0
var dernier_coup := -10.0
var meilleur_combo := 0
var kicker: Node3D
var kicker_repos := Transform3D.IDENTITY
var fin_kicker := 0.0
var agitation := 0.0


func _preparer_table() -> void:
	for corps in get_children():
		if corps is StaticBody3D and String(corps.get_meta("nom", "")).begins_with("COL_TOMBANTE_"):
			var i := int(String(corps.get_meta("nom")).trim_prefix("COL_TOMBANTE_"))
			var v := _noeud("TOMBANTE_%d" % i)
			tombantes[i] = {"corps": corps, "visuel": v, "repos": v.transform if v else Transform3D.IDENTITY}
	for k in range(1, 4):
		slots.append(_pos("LOCK_SLOT_%d" % k))
	chambre_sortie = _pos("CHAMBRE_SORTIE")
	chambre_dir = (_pos("CHAMBRE_SORTIE_DIR") - chambre_sortie).normalized()
	noyau = _noeud("NOYAU")
	if noyau:
		noyau_repos = noyau.transform
		noyau_centre = noyau.global_position
	for k in [1, 2]:
		var a := _noeud("NOYAU_ANNEAU_%d" % k)
		if a:
			anneaux.append([a, a.transform])
	tete = _noeud("CONDOR_TETE")
	if tete:
		tete_repos = tete.transform
	visiere = _materiau_unique(_noeud("CONDOR_OEIL_0") as MeshInstance3D)
	if visiere:
		visiere.emission_enabled = true
		yeux2 = _noeud("CONDOR_OEIL_2") as MeshInstance3D
		if yeux2:
			yeux2.material_override = visiere
	for k in [0, 2]:
		var a := _noeud("CONDOR_AILE_%d" % k)
		if a:
			ailes.append([a, a.transform, 1.0 if k == 0 else -1.0])
	kicker = _noeud("KICKBACK")
	if kicker:
		kicker_repos = kicker.transform


func _reinitialiser_table() -> void:
	_relever_tombantes()
	for b in billes_lock:
		if is_instance_valid(b):
			_retirer_bille(b)
	billes_lock.clear()
	chambre_ouverte = false
	lettres = [false, false, false, false, false, false]
	fin_overdrive = 0.0
	spins_lettre = 0
	jackpots = 0
	super_pret = false
	terminal_pret = false
	noyau_actif = false
	noyau_captures = 0
	kickback_actif = true
	reinjection_active = false
	boucles = 0
	etait_multi = false
	combo = 0
	dernier_coup = -10.0
	meilleur_combo = 0
	chemins = 0


func _nouvelle_balle_stats() -> void:
	super._nouvelle_balle_stats()
	spins_lettre = 0
	noyaux_balle = 0
	chemins_balle = 0


func _bonus_fin_balle() -> int:
	return rampes_balle * 6000 + cibles_balle * 2500 + spins_balle * 150 + lettres.count(true) * 10000 + boucles * 15000 + noyaux_balle * 20000 + meilleur_combo * 5000 + chemins_balle * 20000 + 2000


func _ajouter_score(points: int) -> void:
	if en_jeu:
		score += points * bonus_mult * (3 if overdrive() else 1)


func vol_condor() -> bool:
	return overdrive()


func overdrive() -> bool:
	return temps < fin_overdrive


func _regler_tombante(i: int, baissee: bool, vite: bool = false) -> void:
	if not tombantes.has(i):
		return
	tombantes_baissees[i - 1] = baissee
	var info: Dictionary = tombantes[i]
	var corps: StaticBody3D = info["corps"]
	for f in corps.get_children():
		if f is CollisionShape3D:
			f.set_deferred("disabled", baissee)
	var v: Node3D = info["visuel"]
	if v:
		var repos: Transform3D = info["repos"]
		var cible := Transform3D(repos.basis, repos.origin - Vector3(0, 0.027, 0)) if baissee else repos
		var tw := create_tween()
		tw.tween_property(v, "transform", cible, 0.05 if vite or baissee else 0.12)


func _relever_tombantes() -> void:
	for i in tombantes:
		_regler_tombante(i, false)


func _baisser_tombantes() -> void:
	for i in tombantes:
		_regler_tombante(i, true)


func _contact_table(type: String, corps: Node3D, b: RigidBody3D) -> void:
	if type != "tombante":
		return
	var i := int(String(corps.get_meta("nom")).trim_prefix("COL_TOMBANTE_"))
	if i < 1 or i > 4 or tombantes_baissees[i - 1]:
		return
	_regler_tombante(i, true)
	_ajouter_score(7500)
	cibles_balle += 1
	_son("tombante", b.global_position)
	_coup()
	if not tombantes_baissees.has(false):
		_ouvrir_chambre()


func _ouvrir_chambre() -> void:
	chambre_ouverte = true
	_annoncer("idoles", "IDOLES TOMBEES", Color(1.0, 0.7, 0.15), billes_lock.size() + 1)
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
	_coup()
	if not cibles.has(false):
		cibles = [false, false, false]
		_ajouter_score(40000)
		terminal_pret = true
		_annoncer("oro", "O-R-O", Color(1.0, 0.75, 0.15))
		_jingle("cibles", -3.0, 1.0)


func _gagner_lettre(k: int) -> void:
	if overdrive() or lettres[k]:
		return
	lettres[k] = true
	_ajouter_score(15000)
	if lettres.has(false):
		_annoncer("lettre", LETTRES, Color(1.0, 0.7, 0.2), k)
		return
	lettres = [false, false, false, false, false, false]
	fin_overdrive = temps + DUREE_OVERDRIVE
	agitation = 1.0
	_annoncer("condor", "VOL DU CONDOR", Color(0.3, 0.9, 0.8))
	_jingle("overdrive", 0.0, 3.5)
	for f in flashers:
		_flash(f, 3.0)


func _lettre_suivante() -> void:
	for k in 6:
		if not lettres[k]:
			_gagner_lettre(k)
			return


func _capteur(nom: String, b: RigidBody3D) -> void:
	var ou: Vector3 = capteurs[nom]
	match nom:
		"CAPTEUR_RAMPE_G":
			_chemin(ou)
		"CAPTEUR_RAMPE_D":
			_metro_temple(b, ou)
		"CAPTEUR_PONT":
			if b.linear_velocity.dot(dir_droite) > 0.0:
				fin_pont = temps + 2.0
				_ajouter_score(5000)
				_son("couloir", ou, -4.0, 0.7)
		"CAPTEUR_CHAMBRE":
			_chambre(b)
		"CAPTEUR_ORBITE_G", "CAPTEUR_ORBITE_D":
			_orbite(nom.right(1), ou)
		"CAPTEUR_SPINNER":
			var v := _dans_plan(b.linear_velocity).length()
			spinner_vitesse = clampf(v * 18.0, 8.0, 70.0) * (1.0 if b.linear_velocity.dot(dir_haut) > 0.0 else -1.0)
		"CAPTEUR_KICKBACK":
			_kickback(b)
		"CAPTEUR_REINJECTION":
			_reinjection(b)
		"CAPTEUR_PORTE":
			if b.linear_velocity.dot(dir_haut) < 0.0:
				b.linear_velocity = -dir_droite * 1.3 - dir_haut * 0.2
				_son("couloir", ou, -6.0, 1.4)
		_:
			if nom.begins_with("CAPTEUR_COULOIR_"):
				var i := int(nom.trim_prefix("CAPTEUR_COULOIR_")) - 1
				couloirs[i] = true
				_ajouter_score(3000)
				_son("couloir", ou)
				_coup()
				if not couloirs.has(false):
					couloirs = [false, false, false]
					bonus_mult = mini(5, bonus_mult + 1)
					kickback_actif = true
					_gagner_lettre(5)
					_annoncer("texte", "BONUS X%d" % bonus_mult, Color(1.0, 0.75, 0.2))
					_jingle("cibles", -4.0, 1.0)


func _chemin(ou: Vector3) -> void:
	chemins += 1
	chemins_balle += 1
	var v := VALEUR_CHEMIN + 25000 * mini(chemins_balle - 1, 6)
	_ajouter_score(v)
	if not multibille and chemins % 3 == 0:
		_ajouter_score(250000)
		_annoncer("chemin", "PELERINAGE", Color(1.0, 0.75, 0.15), 250000)
		_jingle("jackpot", -2.0, 2.0)
	elif not multibille:
		_annoncer("chemin", "CHEMIN DE L'INCA", Color(1.0, 0.75, 0.15), v)
		_jingle("chemin", -3.0, 1.5)
	_rampe("CAPTEUR_RAMPE_G", ou, true)


func _metro_temple(b: RigidBody3D, ou: Vector3) -> void:
	if b.get_meta("etat") != "jeu":
		return
	_rampe("CAPTEUR_RAMPE_D", ou, true)
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.visible = false
	_son("trou", ou, -2.0, 0.8)
	await get_tree().create_timer(0.7, false).timeout
	if not is_instance_valid(b):
		return
	var cible: Dictionary = {}
	for t in trous:
		if int(t["index"]) == 1:
			cible = t
	b.visible = true
	if cible.is_empty():
		b.set_meta("etat", "jeu")
		b.freeze = false
		return
	_capturer(b, cible)


func _rampe(nom: String, ou: Vector3, silencieux: bool = false) -> void:
	rampes += 1
	rampes_balle += 1
	_ajouter_score(25000)
	_son("rampe", ou, -2.0)
	_coup()
	_gagner_lettre(0 if nom == "CAPTEUR_RAMPE_G" else 1)
	var c := Color(1.0, 0.75, 0.15) if nom == "CAPTEUR_RAMPE_G" else Color(0.3, 0.9, 0.8)
	if multibille:
		jackpots += 1
		_ajouter_score(JACKPOT_INCA)
		_annoncer("jackpot", "JACKPOT", c, JACKPOT_INCA)
		_jingle("jackpot", -2.0, 2.0)
		if jackpots >= 2 and not super_pret:
			super_pret = true
			_annoncer("texte", "SUPER JACKPOT ALLUME", Color(1.0, 0.85, 0.2))
	elif rampes % RAMPES_EXTRA == 0 and en_jeu:
		balle = maxi(1, balle - 1)
		_annoncer("extra", "EXTRA BALL", Color(1.0, 0.75, 0.15))
		_jingle("extra_ball", -2.0, 2.0)
	elif not silencieux:
		_annoncer("rampe_inca", "RAMPE", c, rampes % RAMPES_EXTRA)
	agitation = maxf(agitation, 0.4)
	_flash(flashers[0 if nom == "CAPTEUR_RAMPE_G" else 1] if flashers.size() > 1 else null, 3.0)


func _coup() -> void:
	if not en_jeu:
		return
	if temps - dernier_coup <= FENETRE_COMBO:
		combo += 1
	else:
		combo = 1
	dernier_coup = temps
	meilleur_combo = maxi(meilleur_combo, combo)
	if combo in PALIERS_COMBO:
		var v := 5000 * combo
		_ajouter_score(v)
		_annoncer("combo", "CHASQUI %d" % combo, Color(1.0, 0.85, 0.2), combo)
		_jingle("combo", -4.0, 0.4)


func combo_actif() -> bool:
	return combo >= 2 and temps - dernier_coup <= FENETRE_COMBO


func _orbite(cote: String, ou: Vector3) -> void:
	_ajouter_score(10000)
	_son("couloir", ou, 0.0, 0.8)
	_coup()
	_gagner_lettre(2 if cote == "G" else 3)
	var autre := "D" if cote == "G" else "G"
	if temps - float(derniere_orbite[autre]) < FENETRE_BOUCLE:
		boucles += 1
		derniere_orbite[autre] = -10.0
		var v := 50000 * mini(boucles, 4)
		_ajouter_score(v)
		_annoncer("boucle", "VENT DES ANDES", Color(0.3, 0.9, 0.8), v)
		_son("boucle", ou)
	else:
		derniere_orbite[cote] = temps


func _kickback(b: RigidBody3D) -> void:
	if not kickback_actif or b.linear_velocity.dot(dir_haut) > 0.0:
		return
	kickback_actif = false
	b.linear_velocity = dir_haut * 3.1 + dir_droite * 0.12
	fin_kicker = temps + 0.15
	_son("kickback", b.global_position)
	_vibrer("G", 0.8)
	_annoncer("texte", "KICKBACK", Color(1.0, 0.5, 0.1))


func _reinjection(b: RigidBody3D) -> void:
	if not reinjection_active or b.linear_velocity.dot(dir_haut) > 0.0 or b.get_meta("etat") != "jeu":
		return
	reinjection_active = false
	b.set_meta("etat", "perdue")
	b.freeze = true
	_son("reinjection", b.global_position)
	_annoncer("reinjection", "2E VIE", Color(0.3, 0.9, 0.8))
	_reinjecter.call_deferred(b)


func _reinjecter(b: RigidBody3D) -> void:
	if is_instance_valid(b):
		_retirer_bille(b)
	_servir_bille(true)


func _chambre(b: RigidBody3D) -> void:
	if b.get_meta("etat") != "jeu":
		return
	if multibille:
		if super_pret:
			super_pret = false
			jackpots = 0
			_ajouter_score(SUPER_JACKPOT)
			_annoncer("jackpot", "SUPER JACKPOT", Color(1.0, 0.85, 0.2), SUPER_JACKPOT)
			_jingle("super_jackpot", 0.0, 3.0)
			agitation = 1.0
			for f in flashers:
				_flash(f, 3.0)
		else:
			_ajouter_score(50000)
			_annoncer("texte", "CITE 50K", Color(1.0, 0.75, 0.15))
		return
	if not chambre_ouverte or not en_jeu:
		_ajouter_score(5000)
		_son("trou", capteurs["CAPTEUR_CHAMBRE"], -8.0, 1.4)
		return
	chambre_ouverte = false
	var k := billes_lock.size()
	b.set_meta("etat", "lock")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	billes_lock.append(b)
	var tw := create_tween()
	tw.tween_property(b, "global_position", slots[mini(k, slots.size() - 1)], 0.45).set_trans(Tween.TRANS_SINE)
	_son("lock", b.global_position)
	_ajouter_score(30000)
	if billes_lock.size() < 3:
		_relever_tombantes()
		_annoncer("verrou", "LOCK %d" % billes_lock.size(), Color(1.0, 0.75, 0.15), billes_lock.size())
		_jingle("lock", -3.0, 1.8)
		await get_tree().create_timer(1.2, false).timeout
		_servir_bille(false)
		return
	_surcharge()


func _surcharge() -> void:
	multibille = true
	etait_multi = true
	jackpots = 0
	super_pret = false
	_baisser_tombantes()
	_annoncer("cite_or", "CITE D'OR", Color(1.0, 0.75, 0.15))
	_jingle("surcharge", 0.0, 4.0)
	agitation = 1.0
	for f in flashers:
		_flash(f, 3.0)
	await get_tree().create_timer(2.4, false).timeout
	fin_ball_save = temps + DUREE_BALL_SAVE
	var a_liberer := billes_lock.duplicate()
	billes_lock.clear()
	for b in a_liberer:
		if not is_instance_valid(b):
			continue
		var tw := create_tween()
		tw.tween_property(b, "global_position", chambre_sortie, 0.25)
		await tw.finished
		if is_instance_valid(b):
			b.set_meta("etat", "jeu")
			b.set_meta("sans_capture", temps + 0.8)
			b.freeze = false
			b.linear_velocity = chambre_dir * 0.9
			_son("ejection", chambre_sortie)
		await get_tree().create_timer(0.45, false).timeout
	_servir_bille(true)


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	var i: int = t["index"]
	if i == 1:
		await _terminal(b, t)
	else:
		await _port(b, t)


func _ejecter_sur(b, t: Dictionary) -> void:
	if is_instance_valid(b):
		_ejecter(b, t)


func _terminal(b, t: Dictionary) -> void:
	if not en_jeu:
		await get_tree().create_timer(0.8, false).timeout
		_ejecter_sur(b, t)
		return
	if multibille:
		_ajouter_score(100000)
		_annoncer("jackpot", "BENEDICTION", Color(1.0, 0.75, 0.2), 100000)
		_jingle("jackpot", -3.0, 2.0)
		await get_tree().create_timer(1.0, false).timeout
		_ejecter_sur(b, t)
		return
	if not terminal_pret:
		_ajouter_score(15000)
		_son("hack", t["centre"], -8.0)
		await get_tree().create_timer(0.8, false).timeout
		_ejecter_sur(b, t)
		return
	terminal_pret = false
	var tirage_hack := randi() % HACKS.size()
	if tirage_hack == HACKS.size() - 1 and randf() > 0.35:
		tirage_hack = 0
	var hack: Array = HACKS[tirage_hack]
	var nom_hack: String = hack[0]
	_ajouter_score(int(hack[1]))
	match nom_hack:
		"DISQUE D'INTI":
			noyau_actif = true
		"KICKBACK":
			kickback_actif = true
		"2E VIE":
			reinjection_active = true
		"BALL SAVE":
			fin_ball_save = temps + 15.0
		"BONUS X+1":
			bonus_mult = mini(5, bonus_mult + 1)
		"LETTRE":
			_lettre_suivante()
		"IDOLES":
			_baisser_tombantes()
			chambre_ouverte = true
		"EXTRA BALL":
			balle = maxi(1, balle - 1)
	_annoncer("offrande", nom_hack, Color(1.0, 0.75, 0.15), int(hack[1]))
	_jingle("hack", -2.0, 2.5)
	await get_tree().create_timer(2.2, false).timeout
	_ejecter_sur(b, t)


func _port(b, t: Dictionary) -> void:
	_ajouter_score(20000)
	_coup()
	if en_jeu:
		if noyau_actif:
			_lettre_suivante()
			_annoncer("texte", "PUMA 20K", Color(1.0, 0.6, 0.2))
		else:
			noyau_actif = true
			_annoncer("inti", "DISQUE D'INTI", Color(1.0, 0.7, 0.15), 0)
			_son("noyau", noyau_centre, -4.0)
	await get_tree().create_timer(0.9, false).timeout
	_ejecter_sur(b, t)


func _saisir_noyau(b: RigidBody3D) -> void:
	noyau_actif = false
	noyau_captures += 1
	noyaux_balle += 1
	b.set_meta("etat", "noyau")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	tenue = {"bille": b, "fin": temps + TENUE_NOYAU, "depart": b.global_position, "debut": temps}
	_ajouter_score(50000)
	_son("noyau", noyau_centre, 0.0)
	agitation = maxf(agitation, 0.7)
	if noyau_captures % 3 == 0:
		_annoncer("eclipse", "ECLIPSE", Color(1.0, 0.7, 0.15), 0)
		_jingle("surcharge", -2.0, 3.0)
	else:
		_annoncer("inti", "CHARGE SOLEIL", Color(1.0, 0.7, 0.15), 3 - noyau_captures % 3)


func _relacher_noyau() -> void:
	var b: RigidBody3D = tenue.get("bille")
	tenue = {}
	if not is_instance_valid(b):
		return
	var a := randf_range(-0.7, 0.7)
	var d := (-dir_haut * cos(a) + dir_droite * sin(a)).normalized()
	b.global_position = noyau_centre + normale * (RAYON + 0.001)
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 1.0)
	b.freeze = false
	b.linear_velocity = d * 1.7
	_son("ejection", noyau_centre, -2.0, 1.3)
	if noyau_captures % 3 == 0 and en_jeu and billes.size() < 6:
		if not multibille:
			multibille = true
			etait_multi = true
			fin_ball_save = temps + 8.0
		_servir_bille(true)


func demo_capture() -> void:
	en_jeu = true
	balle = 2
	score = 7415200
	rampes = 5
	multibille = true
	cibles = [true, false, true]
	couloirs = [true, false, true]
	lettres = [true, true, false, true, false, false]
	terminal_pret = true
	noyau_actif = true
	kickback_actif = true
	reinjection_active = true
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = bas + dir_haut * 0.24 + dir_droite * (CX - 0.035) + normale * RAYON
	var b2 := _creer_bille()
	b2.freeze = true
	b2.set_meta("etat", "noyau")
	b2.global_position = noyau_centre + normale * (RAYON + 0.022)
	for k in 2:
		var bl := _creer_bille()
		bl.freeze = true
		bl.set_meta("etat", "lock")
		bl.global_position = slots[k]
		billes_lock.append(bl)
	_annoncer("cite_or", "CITE D'OR", Color(1.0, 0.75, 0.15))


func _maj_table_physique(_delta: float) -> void:
	if spins_balle - spins_lettre >= SPINS_LETTRE:
		spins_lettre = spins_balle
		_gagner_lettre(4)
	if etait_multi and not multibille:
		etait_multi = false
		jackpots = 0
		super_pret = false
		_relever_tombantes()
	if not tenue.is_empty():
		var b: RigidBody3D = tenue["bille"]
		if not is_instance_valid(b):
			tenue = {}
		else:
			var t := clampf((temps - float(tenue["debut"])) / 0.35, 0.0, 1.0)
			var cible := noyau_centre + normale * (RAYON + 0.022 + sin(temps * 6.0) * 0.003)
			b.global_position = (tenue["depart"] as Vector3).lerp(cible, t)
			if temps >= float(tenue["fin"]):
				_relacher_noyau()
		return
	if not noyau_actif or noyau == null:
		return
	for b in billes:
		if b.get_meta("etat") != "jeu" or b.freeze or temps < float(b.get_meta("sans_capture")):
			continue
		var rel := b.global_position - noyau_centre
		if _dans_plan(rel).length() < RAYON_NOYAU and rel.dot(normale) < RAYON + 0.01:
			_saisir_noyau(b)
			return


func _maj_table(delta: float) -> void:
	agitation = move_toward(agitation, 0.0, delta * 0.5)
	var vite := 1.0 + (6.0 if not tenue.is_empty() else 0.0) + (2.0 if noyau_actif else 0.0) + (3.0 if overdrive() else 0.0)
	angle_anneaux += delta * vite
	for k in anneaux.size():
		var info: Array = anneaux[k]
		var n: Node3D = info[0]
		var repos: Transform3D = info[1]
		var sens := 1.0 if k == 0 else -1.4
		var incl := 0.25 * sin(temps * 1.3 + k * 2.0) if not tenue.is_empty() else 0.0
		n.transform = Transform3D(repos.basis * Basis(Vector3.RIGHT, incl) * Basis(Vector3.UP, angle_anneaux * sens), repos.origin)
	if noyau:
		noyau.transform = Transform3D(noyau_repos.basis * Basis(Vector3.UP, -angle_anneaux * 0.3), noyau_repos.origin)
	if tete:
		var cible_lacet := sin(temps * 0.5) * 0.5
		var proche := INF
		for b in billes:
			if b.get_meta("etat") == "jeu" and is_instance_valid(b):
				var d := tete.global_position.distance_to(b.global_position)
				if d < proche:
					proche = d
					var parent_tete := tete.get_parent() as Node3D
					var local: Vector3 = parent_tete.global_transform.basis.inverse() * (b.global_position - tete.global_position)
					cible_lacet = clampf(atan2(local.x, local.z), -1.2, 1.2)
		lacet_tete = lerp_angle(lacet_tete, cible_lacet, minf(1.0, delta * 5.0))
		tete.transform = Transform3D(tete_repos.basis * Basis(Vector3.UP, lacet_tete), tete_repos.origin)
	if visiere:
		var c := Color(1.0, 0.75, 0.05)
		if chambre_ouverte:
			c = Color(1.0, 0.1, 0.05) if fmod(temps * 3.0, 1.0) < 0.5 else Color(0.3, 0.05, 0.0)
		elif multibille:
			c = Color.from_hsv(fmod(temps * 0.6, 1.0), 0.8, 1.0)
		elif overdrive():
			c = Color(0.3, 0.9, 0.8)
		visiere.emission = c
		visiere.emission_energy_multiplier = (4.0 + agitation * 6.0) * lumiere
	for info in ailes:
		var n: Node3D = info[0]
		var repos: Transform3D = info[1]
		var sens: float = info[2]
		var battement := sin(temps * (2.0 + agitation * 10.0)) * (0.08 + agitation * 0.45)
		n.transform = Transform3D(repos.basis * Basis(Vector3.FORWARD, battement * sens), repos.origin)
	if kicker:
		var sortie := 0.014 if temps < fin_kicker else 0.0
		kicker.transform = Transform3D(kicker_repos.basis, kicker_repos.origin + Vector3(0, 0, -sortie))


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_CONDOR_"):
		allume = lettres[int(nom.trim_prefix("INSERT_CONDOR_")) - 1]
		clignote = overdrive()
	elif nom.begins_with("INSERT_TOMBANTE_"):
		allume = tombantes_baissees[int(nom.trim_prefix("INSERT_TOMBANTE_")) - 1]
		clignote = chambre_ouverte
	elif nom.begins_with("INSERT_LOCK_"):
		var k := int(nom.trim_prefix("INSERT_LOCK_"))
		allume = billes_lock.size() >= k
		clignote = (chambre_ouverte and k == billes_lock.size() + 1) or multibille
	elif nom == "INSERT_TERMINAL":
		clignote = terminal_pret or multibille
	elif nom == "INSERT_PORT":
		allume = noyau_actif
		clignote = not noyau_actif
	elif nom == "INSERT_KICKBACK":
		allume = kickback_actif
	elif nom == "INSERT_REINJECTION":
		allume = reinjection_active
	elif nom == "INSERT_ORBITE_G" or nom == "INSERT_ORBITE_D":
		var autre := "D" if nom.ends_with("G") else "G"
		clignote = temps - float(derniere_orbite[autre]) < FENETRE_BOUCLE
		allume = not lettres[2 if nom.ends_with("G") else 3]
	elif nom == "INSERT_EXTRA":
		allume = rampes % RAMPES_EXTRA == RAMPES_EXTRA - 1
	elif nom.begins_with("INSERT_RAMPEG_"):
		var k3 := int(nom.right(1))
		allume = chemins_balle >= k3
		clignote = multibille or temps < fin_pont or not allume
	elif nom.begins_with("INSERT_RAMPED_"):
		var k2 := int(nom.right(1))
		allume = (rampes % RAMPES_EXTRA) * 3 / RAMPES_EXTRA >= k2
		clignote = multibille or not allume
	else:
		return super._etat_insert(nom)
	return [allume, clignote]
