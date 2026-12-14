extends Node

const TABLES := preload("res://scripts/tables.gd")

var principal
var duree := 60.0
var toutes := false
var temps_table := 0.0
var temps_journal := 0.0
var fin_tir := 0.0
var tir_en_cours := false
var fin_batte := {"G": 0.0, "D": 0.0}
var immobile := {}
var tables_faites: Array[String] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--duree="):
			duree = maxf(10.0, arg.trim_prefix("--duree=").to_float())
		elif arg == "--toutes":
			toutes = true
	print("AUTOTEST : debut, ", duree, " s par table")
	_debut_table()


func _debut_table() -> void:
	temps_table = 0.0
	temps_journal = 0.0
	immobile.clear()
	tables_faites.append(_id_table())
	print("AUTOTEST : table ", _id_table())


func _id_table() -> String:
	return String(TABLES.LISTE[principal.index_table]["id"])


func _process(delta: float) -> void:
	var j = principal.jeu
	if j == null or not is_instance_valid(j) or principal.menu_ouvert:
		return
	temps_table += delta
	temps_journal += delta
	if not j.en_jeu:
		j.demarrer_partie()
	_lanceur(j)
	_battes(j)
	_surveiller(j)
	if temps_journal >= 10.0:
		temps_journal = 0.0
		print("AUTOTEST : ", _id_table(), " t=", int(temps_table), " s score=", j.score, " balle=", j.balle, " billes=", j.billes.size())
	if temps_table >= duree:
		_table_suivante()


func _lanceur(j) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	if tir_en_cours:
		if t >= fin_tir:
			j.vr_lanceur = false
			tir_en_cours = false
	elif j._bille_au_lanceur() != null:
		j.vr_lanceur = true
		tir_en_cours = true
		fin_tir = t + randf_range(0.5, 1.0)


func _battes(j) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var dir_haut: Vector3 = j.dir_haut
	var dir_droite: Vector3 = j.dir_droite
	for cote in j.battes:
		var info: Dictionary = j.battes[cote]
		var repos: Transform3D = info["repos"]
		var main := String(cote).left(1)
		var longueur := 0.085 if String(cote).length() == 1 else 0.065
		for b in j.billes:
			if not is_instance_valid(b) or b.get_meta("etat") != "jeu":
				continue
			var rel: Vector3 = b.global_position - repos.origin
			var x := rel.dot(dir_droite) * (1.0 if main == "G" else -1.0)
			var y := rel.dot(dir_haut)
			var vy: float = b.linear_velocity.dot(dir_haut)
			if x > -0.01 and x < longueur and y > -0.015 and y < 0.045 and vy < 0.2:
				fin_batte[main] = t + 0.25
	for main in ["G", "D"]:
		j.vr_batte[main] = t < float(fin_batte[main])


func _surveiller(j) -> void:
	for b in j.billes:
		if not is_instance_valid(b) or b.get_meta("etat") != "jeu":
			continue
		var id: int = b.get_instance_id()
		if b.linear_velocity.length() < 0.01 and j._bille_au_lanceur() != b:
			immobile[id] = float(immobile.get(id, 0.0)) + get_process_delta_time()
			if float(immobile[id]) > 12.0:
				var p: Vector3 = b.global_position - j.bas
				print("AUTOTEST : BILLE BLOQUEE sur ", _id_table(), " a x=%.3f y=%.3f z=%.3f" % [p.dot(j.dir_droite), p.dot(j.dir_haut), p.dot(j.normale)])
				immobile[id] = -30.0
		else:
			immobile[id] = 0.0


func _table_suivante() -> void:
	var j = principal.jeu
	j.vr_batte["G"] = false
	j.vr_batte["D"] = false
	j.vr_lanceur = false
	tir_en_cours = false
	print("AUTOTEST : fin de ", _id_table(), " score=", j.score)
	if toutes:
		for k in range(1, TABLES.LISTE.size() + 1):
			var i: int = (int(principal.index_table) + k) % TABLES.LISTE.size()
			if TABLES.disponible(i) and not (String(TABLES.LISTE[i]["id"]) in tables_faites):
				principal._charger_table(i)
				_debut_table()
				return
	print("AUTOTEST : FINI")
	get_tree().quit()
