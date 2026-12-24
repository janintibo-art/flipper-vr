extends Node3D

const NOMS := [
	"batte_haut", "batte_bas", "bumper", "sling", "cible", "cibles", "lanceur", "trou",
	"ejection", "spinner", "couloir", "roulement", "rampe", "lock", "multibille", "jackpot",
	"bille_perdue", "extra_ball", "ball_save", "demarrage", "game_over", "bonus_tick", "musique",
	"canon", "coffre", "tombante", "tombantes", "kraken", "abordage", "kickback", "tresor",
	"perroquet", "tourbillon", "poteau",
	"super_jackpot", "surcharge", "overdrive", "hack", "noyau", "boucle", "reinjection", "combo", "chemin",
	"rune", "plouf", "herse", "fleau", "dragon", "etage", "banniere", "victoire",
	"flammes", "avale", "de", "gelee", "achat", "legende", "critique",
	"idee", "pensee", "plume", "the", "grue", "voeu", "ralenti", "compaction", "merci", "demande", "fait", "outil",
]
const NB_VOIX_3D := 16
const NB_VOIX_2D := 4

var flux := {}
var voix_3d: Array[AudioStreamPlayer3D] = []
var voix_2d: Array[AudioStreamPlayer] = []
var prochaine_3d := 0
var prochaine_2d := 0
var musique: AudioStreamPlayer
var volume_musique := -11.0
var fin_attenuation := 0.0
var temps := 0.0


func _bus(nom: String) -> void:
	if AudioServer.get_bus_index(nom) == -1:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, nom)
		AudioServer.set_bus_send(i, "Master")


func regler_volumes(v_musique: float, v_effets: float) -> void:
	for paire in [["Musique", v_musique], ["Effets", v_effets]]:
		var i := AudioServer.get_bus_index(paire[0])
		if i >= 0:
			var v: float = paire[1]
			AudioServer.set_bus_mute(i, v <= 0.001)
			AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.001)))


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_bus("Musique")
	_bus("Effets")
	_charger_flux("")
	for i in NB_VOIX_3D:
		var p := AudioStreamPlayer3D.new()
		p.unit_size = 1.6
		p.max_distance = 12.0
		p.attenuation_filter_cutoff_hz = 20500.0
		p.bus = &"Effets"
		add_child(p)
		voix_3d.append(p)
	for i in NB_VOIX_2D:
		var p2 := AudioStreamPlayer.new()
		p2.bus = &"Effets"
		add_child(p2)
		voix_2d.append(p2)
	musique = AudioStreamPlayer.new()
	musique.stream = flux.get("musique")
	musique.volume_db = volume_musique
	musique.bus = &"Musique"
	add_child(musique)


func _charger_flux(dossier: String) -> void:
	flux.clear()
	for nom in NOMS:
		var chemins := ["res://assets/sons/%s.wav" % nom]
		if dossier != "":
			chemins.push_front("res://assets/sons/%s/%s.wav" % [dossier, nom])
		for chemin in chemins:
			if ResourceLoader.exists(chemin):
				flux[nom] = load(chemin)
				break
	for nom in ["roulement", "musique"]:
		var w := flux.get(nom) as AudioStreamWAV
		if w:
			w.loop_mode = AudioStreamWAV.LOOP_FORWARD
			w.loop_begin = 0
			w.loop_end = int(w.get_length() * w.mix_rate)


func charger_theme(dossier: String) -> void:
	var jouait := musique != null and musique.playing
	_charger_flux(dossier)
	if musique:
		musique.stop()
		musique.stream = flux.get("musique")
		if jouait:
			musique.play()


func demarrer_musique() -> void:
	if musique.stream and not musique.playing:
		musique.play()


func jouer(nom: String, position_son: Vector3, volume_db: float = 0.0, hauteur: float = 1.0) -> void:
	if not flux.has(nom):
		return
	var p := voix_3d[prochaine_3d]
	prochaine_3d = (prochaine_3d + 1) % NB_VOIX_3D
	p.stream = flux[nom]
	p.global_position = position_son
	p.volume_db = volume_db
	p.pitch_scale = hauteur * randf_range(0.97, 1.03)
	p.play()


func jingle(nom: String, volume_db: float = -3.0, attenuer: float = 1.5) -> void:
	if not flux.has(nom):
		return
	var p := voix_2d[prochaine_2d]
	prochaine_2d = (prochaine_2d + 1) % NB_VOIX_2D
	p.stream = flux[nom]
	p.volume_db = volume_db
	p.play()
	fin_attenuation = maxf(fin_attenuation, temps + attenuer)


func creer_roulement(parent: Node3D) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = flux.get("roulement")
	p.unit_size = 1.2
	p.bus = &"Effets"
	p.volume_db = -60.0
	parent.add_child(p)
	if p.stream:
		p.play()
	return p


func _process(delta: float) -> void:
	temps += delta
	if musique:
		var cible := volume_musique - (9.0 if temps < fin_attenuation else 0.0)
		musique.volume_db = move_toward(musique.volume_db, cible, delta * 30.0)
