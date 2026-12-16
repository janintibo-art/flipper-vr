extends "res://scripts/jeu.gd"

const VITESSE_TUBE := 0.6
const VALEURS_D := [10000, 25000, 50000, 75000, 100000, 150000]
const NOMS_FORGE := ["FER", "CUIVRE", "BRONZE", "ACIER", "ARGENT", "OR", "ETOILE"]

var chemins := {}
var commun: Array[Vector3] = []
var slots: Array[Vector3] = []
var reservoir_haut := Vector3.ZERO
var sortie := Vector3.ZERO
var sortie_dir := Vector3.ZERO
var stock: Array[RigidBody3D] = []
var forge := 0
var echelle_d := 0
var etoiles_forgees := 0
var planetes: Node3D
var planetes_repos := Transform3D.IDENTITY
var marteaux := {}
var anneaux: Array[StandardMaterial3D] = []


func _preparer_table() -> void:
	for i in [1, 2]:
		chemins[i] = _points("TUBE_%d" % i)
	commun = _points("TUBE_C")
	for k in range(1, 4):
		slots.append(_pos("RESERVOIR_SLOT_%d" % k))
	reservoir_haut = _pos("RESERVOIR_HAUT")
	sortie = _pos("RESERVOIR_SORTIE")
	sortie_dir = (_pos("RESERVOIR_SORTIE_DIR") - sortie).normalized()
	planetes = _noeud("MOBILE")
	if planetes:
		planetes_repos = planetes.transform
	for i in [1, 2]:
		var m := _noeud("FOUR_%d_MARTEAU" % i)
		if m:
			marteaux[i] = {"noeud": m, "repos": m.transform, "fin": -10.0}
	for k in range(3):
		var mat := _materiau_unique(_noeud("RESERVOIR_ANNEAU_%d" % k) as MeshInstance3D)
		if mat:
			anneaux.append(mat)


func _points(nom: String) -> Array[Vector3]:
	var r: Array[Vector3] = []
	var k := 0
	while _noeud("%s_P%d" % [nom, k]) != null:
		r.append(_pos("%s_P%d" % [nom, k]))
		k += 1
	return r


func _reinitialiser_table() -> void:
	for b in stock:
		if is_instance_valid(b) and b in billes:
			_retirer_bille(b)
	stock.clear()
	forge = 0
	echelle_d = 0
	etoiles_forgees = 0


func _bonus_fin_balle() -> int:
	return super._bonus_fin_balle() + forge * 5000 + etoiles_forgees * 50000


func _voyager(b: RigidBody3D, pts: Array[Vector3]) -> void:
	var pos := b.global_position
	for p in pts:
		if not is_instance_valid(b):
			return
		var tw := create_tween()
		tw.tween_property(b, "global_position", p, maxf(0.02, pos.distance_to(p) / VITESSE_TUBE))
		await tw.finished
		pos = p


func _trajet(i: int) -> Array[Vector3]:
	var r: Array[Vector3] = []
	var c: Array[Vector3] = chemins.get(i, [])
	r.append_array(c.slice(1))
	r.append_array(commun.slice(1))
	r.append(reservoir_haut)
	return r


func _sortir(b: RigidBody3D) -> void:
	if not is_instance_valid(b):
		return
	b.set_meta("etat", "trou")
	var fin: Array[Vector3] = [slots[0], sortie]
	await _voyager(b, fin)
	if not is_instance_valid(b):
		return
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 0.8)
	b.freeze = false
	b.linear_velocity = sortie_dir * 0.9
	_son("ejection", sortie)


func _frapper(i: int) -> void:
	if marteaux.has(i):
		marteaux[i]["fin"] = temps + 0.6


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	var i: int = t["index"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	_ajouter_score(10000)
	_frapper(i)
	var trajet := _trajet(i)
	if multibille or not en_jeu or t["bille"] != null:
		if multibille:
			_annoncer("jackpot", "SUPER JACKPOT", Color(1.0, 0.8, 0.15), 100000)
			_ajouter_score(100000)
			_jingle("jackpot", -2.0, 2.0)
		else:
			_annoncer("texte", "TUBE DE FORGE", Color(1.0, 0.55, 0.1))
		await _voyager(b, trajet)
		await _sortir(b)
		return
	t["bille"] = b
	stock.append(b)
	locks += 1
	var slot: Vector3 = slots[mini(stock.size() - 1, slots.size() - 1)]
	trajet.append(slot)
	if locks < 2:
		_annoncer("lock", "LOCK %d" % i, Color(0.2, 1.0, 0.9), locks)
		_jingle("lock", -3.0, 1.8)
		await _voyager(b, trajet)
		if is_instance_valid(b) and b in stock:
			b.set_meta("etat", "lock")
		_servir_bille(false)
		return
	locks = 0
	await _voyager(b, trajet)
	if is_instance_valid(b) and b in stock:
		b.set_meta("etat", "lock")
	multibille = true
	_annoncer("multibille", "MULTIBILLE", Color(0.2, 1.0, 0.9))
	_jingle("multibille", 0.0, 3.5)
	_flash(flashers[0] if flashers.size() > 0 else null, 3.0)
	_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	await get_tree().create_timer(1.5, false).timeout
	fin_ball_save = temps + DUREE_BALL_SAVE
	for tt in trous:
		tt["bille"] = null
	var a_sortir := stock.duplicate()
	stock.clear()
	for bb in a_sortir:
		await _sortir(bb)
		await get_tree().create_timer(0.3, false).timeout
	_servir_bille(true)


func _capteur(nom: String, b: RigidBody3D) -> void:
	if nom != "CAPTEUR_RAMPE" and nom != "CAPTEUR_RAMPE_G":
		super._capteur(nom, b)
		return
	var ou: Vector3 = capteurs[nom]
	rampes += 1
	rampes_balle += 1
	_ajouter_score(25000)
	_son("rampe", ou, -2.0)
	_flash(flashers[1] if flashers.size() > 1 else null, 3.0)
	if multibille:
		_ajouter_score(VALEUR_JACKPOT)
		_annoncer("jackpot", "JACKPOT", Color(1.0, 0.8, 0.15), VALEUR_JACKPOT)
		_jingle("jackpot", -2.0, 2.0)
		return
	if nom == "CAPTEUR_RAMPE_G":
		forge += 1
		if forge >= 7:
			forge = 0
			etoiles_forgees += 1
			_ajouter_score(250000)
			_annoncer("jackpot", "ETOILE FORGEE", Color(1.0, 0.75, 0.2), 250000)
			_jingle("jackpot", -2.0, 2.0)
		else:
			_ajouter_score(5000 * forge)
			_annoncer("rampe", "FORGE %s" % NOMS_FORGE[forge - 1], Color(1.0, 0.7, 0.1), forge)
	else:
		echelle_d += 1
		if echelle_d >= 7:
			echelle_d = 0
			if en_jeu:
				balle = maxi(1, balle - 1)
			_annoncer("extra", "EXTRA BALL", Color(1.0, 0.2, 0.7))
			_jingle("extra_ball", -2.0, 2.0)
		else:
			var v: int = VALEURS_D[echelle_d - 1]
			_ajouter_score(v)
			_annoncer("rampe", "RAMPE %s" % _format_k(v), Color(0.2, 1.0, 0.4), echelle_d)


func _format_k(v: int) -> String:
	return "%dK" % (v / 1000)


func _maj_table(delta: float) -> void:
	if planetes:
		planetes.transform = Transform3D(planetes_repos.basis * Basis(Vector3.UP, temps * (0.8 + (2.5 if multibille else 0.0))), planetes_repos.origin)
	for i in marteaux:
		var m: Dictionary = marteaux[i]
		var reste: float = m["fin"] - temps
		var angle := 0.0
		if reste > 0.0:
			angle = sin((0.6 - reste) / 0.6 * PI * 3.0) * 0.6
		var n: Node3D = m["noeud"]
		var repos: Transform3D = m["repos"]
		n.transform = Transform3D(repos.basis * Basis(Vector3.FORWARD, angle), repos.origin)
	for k in anneaux.size():
		var allume := k < stock.size() or (multibille and int(temps * 6.0 + k) % 2 == 0)
		anneaux[k].emission_energy_multiplier = (4.0 if allume else 0.6 + 0.4 * sin(temps * 2.0 + k)) * lumiere


func _etat_insert(nom: String) -> Array:
	if nom.begins_with("INSERT_ECHELLE_G_"):
		var k := int(nom.trim_prefix("INSERT_ECHELLE_G_"))
		return [forge >= k, forge + 1 == k]
	if nom.begins_with("INSERT_ECHELLE_D_"):
		var k2 := int(nom.trim_prefix("INSERT_ECHELLE_D_"))
		return [echelle_d >= k2, echelle_d + 1 == k2]
	if nom == "INSERT_EXTRA":
		return [echelle_d == 6, echelle_d == 6]
	return super._etat_insert(nom)
