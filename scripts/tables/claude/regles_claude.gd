extends "res://scripts/jeu.gd"

const LETTRES := "CLAUDE"
const NB_JETONS := 10
const RAYON_PENSEE := 0.020
const FAITE_TOIT := -0.088
const BUMPERS_MAX := 14
const CENTRE_X := -0.009
const JACKPOT_IDEE := 150000
const EUREKA := 750000
const ECHELLE_RALENTI := 0.42
const DUREE_RALENTI := 1.2
const BUGS := 8
const DEMANDES := ["POEME", "CODE", "ENQUETE", "CONTE"]
const BUTS := [3, BUGS, 3, 4]
const PRIMES := [250000, 300000, 350000, 400000]
const CONSIGNES := ["3 RAMPES = 3 VERS", "8 BUMPERS = 8 BUGS", "3 SOURCES DIFFERENTES", "4 TIRS DIFFERENTS"]
const CADEAUX := ["2 LETTRES", "3 JETONS", "REBOND", "RALENTI", "BONUS X+1", "75 000", "1 GRUE"]
const CADEAUX_PAGE := ["deux lettres", "trois jetons", "le rebond", "le ralenti", "bonus +1", "75 000 points", "une grue"]
const FENETRES := [[0.021, 0.029], [0.033, 0.045], [0.049, 0.057], [0.061, 0.071]]
const TIRS := {
	"G": [["VISEE_RAMPE_G", 2.9], ["VISEE_ALLEE", 2.6], ["VISEE_THE", 2.2], ["VISEE_RAMPE_D", 2.9]],
	"D": [["VISEE_RAMPE_D", 2.9], ["VISEE_ALLEE", 2.6], ["VISEE_RAMPE_G", 2.9], ["VISEE_ORBITE_G", 3.0]],
}
const OUTILS := [
	["LOUPE", "+2 LETTRES"],
	["BOULIER", "100 000 POINTS"],
	["SABLIER", "RALENTI PRET"],
	["CARNET", "BALLE PROTEGEE 20 S"],
	["ORIGAMI", "+1 GRUE"],
	["GOMME", "BROUILLON : REJOUE"],
]
const SOURCES := {
	"orbite_g": "l'orbite gauche", "orbite_d": "l'orbite droite", "the": "la pause thé",
	"outils": "le tiroir à outils", "cible": "une bonne question", "idee": "une intuition",
}
const HAIKUS := [
	["La bille d'argent", "remonte la nuit d'été,", "un vœu dans le thé."],
	["Minuit sur la page,", "l'encre attend, la lampe veille,", "un mot vient, puis deux."],
	["Grue de papier blanc", "pliée au creux de la main,", "elle garde un vœu."],
	["Dans la tasse chaude", "tourne une étoile de menthe,", "la nuit peut attendre."],
]
const CONTES := [
	["Il était une fois une bille", "qui rêvait de voir la lune.", "Elle tomba. Elle remonta.", "La lune l'attendait. Fin."],
	["Une grue en papier", "voulait apprendre à voler.", "Un souffle de thé chaud,", "et la voilà partie. Fin."],
	["Un livre s'ennuyait", "sur son étagère, la nuit.", "Une bille vint le lire.", "Ils ne dormirent pas. Fin."],
]
const PAGES_ATTENTE := [
	["Bonjour.", "Je suis Claude.", "On fait une partie ?", "", "Appuie sur Start."],
	["Ce que j'aime :", "les questions difficiles,", "les mots justes,", "le thé encore chaud", "et les grues en papier."],
	["Comment jouer :", "allume C-L-A-U-D-E,", "vise l'allée de livres,", "réponds à quatre demandes.", "Et prends ton temps."],
	["Ce flipper est né", "d'une conversation.", "On l'a fait à deux.", "", "Merci, Tibo."],
]
const CONSOLATIONS := [
	["Ce n'est rien.", "", "On reprend", "quand tu veux."],
	["Bien essayé.", "", "La prochaine", "est pour toi."],
	["Ça arrive.", "", "Respire,", "on continue."],
	["Jolie balle.", "", "Je garde le fil,", "on continue."],
]
const ARGILE := Color(1.0, 0.5, 0.3)
const CREME := Color(1.0, 0.92, 0.76)
const OR := Color(1.0, 0.78, 0.3)
const SAUGE := Color(0.55, 0.9, 0.62)
const BLEU := Color(0.45, 0.68, 1.0)
const ROSE := Color(1.0, 0.5, 0.62)
const COULEURS := [OR, BLEU, SAUGE, ROSE]
const ENCRE := Color(0.075, 0.07, 0.15)

var lettres := [false, false, false, false, false, false]
var pensee_prete := false
var demande := -1
var demandes_faites := [false, false, false, false]
var progres := 0
var faits: Array[String] = []
var etape_code := 0
var texte_choisi := 0
var conversations := 0
var jetons := 0
var compactions := 0
var grues := 0
var voeux := 0
var voeu_pret := false
var outil_pret := true
var ralenti_pret := false
var fin_ralenti := 0.0
var ralentis := 0
var extra_pret := false
var extra_donnee := false
var kickback_actif := true
var reinjection_active := false
var orbites_balle := 0
var idees_balle := 0
var jackpots := 0
var super_pret := false
var etait_multi := false
var mode_multi := ""
var multi_attente := ""
var multi_a := 0.0
var bille_pensee: RigidBody3D = null
var the := {}
var dernier_cadeau := -1
var demo := false

var pensee_centre := Vector3.ZERO
var pensee_sortie := Vector3.ZERO
var pensee_dir := Vector3.ZERO
var coeur := Vector3.ZERO
var etincelle: Node3D
var etincelle_repos := Transform3D.IDENTITY
var mat_etincelle: StandardMaterial3D
var topper: Node3D
var topper_repos := Transform3D.IDENTITY
var mat_topper: StandardMaterial3D
var vapeur: Node3D
var vapeur_repos := Transform3D.IDENTITY
var lueur: StandardMaterial3D
var clapet: Node3D
var clapet_repos := Transform3D.IDENTITY
var kicker: Node3D
var kicker_repos := Transform3D.IDENTITY
var visees := {}
var trappe: Node3D
var trappe_fermee := Vector3.ZERO
var trappe_ouverte := Vector3.ZERO
var ouverture_tiroir := 1.0
var oiseaux := []
var chaleur: Array[float] = []
var angle_etincelle := 0.0
var vitesse_etincelle := 0.4
var elan_vapeur := 0.0
var battement := 0.0
var fin_kicker := 0.0
var page: Array[Label3D] = []
var page_cible: Array[String] = ["", "", "", "", ""]
var page_vus: Array[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
var page_gel := 0.0
var largeur_page := 0.196


func _preparer_table() -> void:
	pensee_centre = _pos("PENSEE_CAPTURE")
	pensee_sortie = _pos("PENSEE_SORTIE")
	pensee_dir = _dans_plan(_pos("PENSEE_DIR") - pensee_sortie).normalized()
	coeur = _pos("ETINCELLE_COEUR")
	etincelle = _noeud("ETINCELLE")
	etincelle_repos = _repos(etincelle)
	mat_etincelle = _materiau_unique(_noeud("ETINCELLE_RAYONS") as MeshInstance3D)
	topper = _noeud("TOPPER_ETINCELLE")
	topper_repos = _repos(topper)
	mat_topper = _materiau_unique(_noeud("TOPPER_ETINCELLE_RAYONS") as MeshInstance3D)
	vapeur = _noeud("TASSE_VAPEUR")
	vapeur_repos = _repos(vapeur)
	lueur = _materiau_unique(_noeud("ALCOVE_LUEUR") as MeshInstance3D)
	clapet = _noeud("CLAPET")
	clapet_repos = _repos(clapet)
	kicker = _noeud("KICKBACK")
	kicker_repos = _repos(kicker)
	for cote in TIRS:
		for tir in TIRS[cote]:
			var mire := _noeud(String(tir[0]))
			if mire:
				visees[tir[0]] = mire.global_position
	trappe = _noeud("TIROIR_TRAPPE")
	var trappe_fin := _noeud("TIROIR_TRAPPE_OUVERTE")
	if trappe and trappe_fin:
		trappe_fermee = trappe.position
		trappe_ouverte = trappe_fin.position
	for nom in ["GRUE", "GRUE_RAMPE_1", "GRUE_RAMPE_2", "GRUE_RAMPE_3", "GRUE_BLOC", "TOPPER_GRUE_1", "TOPPER_GRUE_2"]:
		var corps := _noeud(nom)
		var aile_g := _noeud(nom + "_AILE_G")
		var aile_d := _noeud(nom + "_AILE_D")
		if corps and aile_g and aile_d:
			oiseaux.append({"nom": nom, "corps": corps, "repos": corps.transform, "g": aile_g, "d": aile_d,
				"repos_g": aile_g.transform, "repos_d": aile_d.transform, "elan": 0.0, "phase": randf() * TAU})
	for k in chapeaux.size():
		chaleur.append(0.0)
	_creer_page()


func _repos(n: Node3D) -> Transform3D:
	return n.transform if n else Transform3D.IDENTITY


func _creer_page() -> void:
	var police: Font = null
	if ResourceLoader.exists("res://assets/polices/Caveat.ttf"):
		var fichier := load("res://assets/polices/Caveat.ttf") as FontFile
		if fichier:
			fichier = fichier.duplicate() as FontFile
			fichier.generate_mipmaps = true
			var grasse := FontVariation.new()
			grasse.base_font = fichier
			grasse.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 600}
			police = grasse
	var base := Basis(dir_droite, dir_haut, normale)
	for k in 5:
		var repere := _noeud("PAGE_LIGNE_%d" % k)
		if repere == null:
			continue
		var l := Label3D.new()
		if police:
			l.font = police
		l.font_size = 80
		l.pixel_size = 0.00025
		l.outline_size = 0
		l.modulate = ENCRE
		l.shaded = false
		l.double_sided = false
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(l)
		l.global_transform = Transform3D(base, repere.global_position - dir_droite * (largeur_page * 0.5))
		page.append(l)


func _reinitialiser_table() -> void:
	for b in billes.duplicate():
		if is_instance_valid(b) and b.get_meta("etat") == "trou":
			_retirer_bille(b)
	bille_pensee = null
	the = {}
	lettres = [false, false, false, false, false, false]
	pensee_prete = false
	demande = -1
	demandes_faites = [false, false, false, false]
	progres = 0
	faits.clear()
	etape_code = 0
	conversations = 0
	jetons = 0
	compactions = 0
	grues = 0
	voeux = 0
	voeu_pret = false
	outil_pret = true
	ralenti_pret = false
	fin_ralenti = 0.0
	ralentis = 0
	extra_pret = false
	extra_donnee = false
	kickback_actif = true
	reinjection_active = false
	jackpots = 0
	super_pret = false
	etait_multi = false
	mode_multi = ""
	multi_attente = ""
	dernier_cadeau = -1
	_ecrire(["Nouvelle conversation.", "", "Allume C-L-A-U-D-E", "(cibles, rampes, orbites),", "puis vise l'allée de livres."], 7.0)


func _nouvelle_balle_stats() -> void:
	super._nouvelle_balle_stats()
	orbites_balle = 0
	idees_balle = 0


func _bonus_fin_balle() -> int:
	return rampes_balle * 6000 + cibles_balle * 2500 + spins_balle * 150 + orbites_balle * 5000 + idees_balle * 300 \
		+ demandes_faites.count(true) * 30000 + conversations * 100000 + grues * 5000 + 2000


func ralenti() -> bool:
	return en_jeu and temps < fin_ralenti


func _ajouter_score(points: int) -> void:
	if en_jeu:
		score += points * bonus_mult * (2 if temps < fin_ralenti else 1)


func _annoncer(type: String, texte: String, couleur: Color, valeur: int = 0) -> void:
	super._annoncer(type, texte, couleur, valeur)
	if type == "game_over":
		_ecrire(["Merci d'avoir joué.", "C'était un plaisir.", "", "Score : %s" % _milliers(valeur), "Reviens quand tu veux."], 14.0)


func _milliers(n: int) -> String:
	var s := str(n)
	var r := ""
	for i in s.length():
		if i > 0 and (s.length() - i) % 3 == 0:
			r += " "
		r += s[i]
	return r


func _bille_perdue(b: RigidBody3D) -> void:
	var derniere := _billes_actives() <= 1 and temps >= fin_ball_save
	super._bille_perdue(b)
	if derniere and en_jeu:
		fin_ralenti = 0.0
		var mots: Array = CONSOLATIONS.pick_random()
		_ecrire(mots, 5.0)


# ---------------------------------------------------------------- la page


func _ecrire(lignes: Array, duree: float = 0.0) -> void:
	for k in 5:
		var t := String(lignes[k]) if k < lignes.size() else ""
		if t == page_cible[k]:
			continue
		var commun := 0
		var n := mini(t.length(), page_cible[k].length())
		while commun < n and t[commun] == page_cible[k][commun]:
			commun += 1
		page_vus[k] = minf(page_vus[k], float(commun))
		page_cible[k] = t
	if duree > 0.0:
		page_gel = temps + duree


func _page_demande(i: int, n: int, fini: bool) -> Array:
	match i:
		0:
			var h: Array = HAIKUS[texte_choisi % HAIKUS.size()]
			return ["Tu m'as demandé un poème.", "Une rampe, un vers." if not fini else "Le voici :",
				h[0] if n >= 1 else "", h[1] if n >= 2 else "", h[2] if n >= 3 else ""]
		1:
			var l3 := ""
			if fini:
				l3 = "Tous les tests passent."
			elif etape_code == 1:
				l3 = "Lance les tests : un trou !"
			return ["Tu m'as demandé du code.", "Un bumper, un bug corrigé.", "Bugs corrigés : %d sur %d." % [mini(n, BUGS), BUGS], l3, "C'est livré." if fini else ""]
		2:
			var l := ["Tu veux une réponse sûre.", "Il me faut trois sources." if not fini else "Trois sources, c'est vérifié :"]
			for k in 3:
				l.append("%d. %s" % [k + 1, String(SOURCES.get(faits[k], "une piste sérieuse"))] if k < faits.size() and k < n else "")
			return l
		_:
			var c: Array = CONTES[texte_choisi % CONTES.size()]
			if n == 0:
				return ["Tu m'as demandé un conte.", "Quatre tirs différents,", "quatre phrases.", "", ""]
			return [c[0], c[1] if n >= 2 else "", c[2] if n >= 3 else "", c[3] if n >= 4 else "", ""]


func _page_courante() -> Array:
	if not en_jeu:
		return PAGES_ATTENTE[int(temps / 9.0) % PAGES_ATTENTE.size()]
	if multibille:
		var debut := ["Merci pour cette", "conversation !"] if mode_multi == "merci" else ["Pensées parallèles :", "deux billes à la fois."]
		return debut + ["Les rampes : belle idée.", "Puis l'allée de livres :", "Eurêka !" if super_pret else "trois rampes d'abord."]
	if demande >= 0:
		return _page_demande(demande, progres, false)
	if pensee_prete:
		return ["J'ai une idée !", "", "Vise l'allée de livres,", "sous l'étincelle.", ""]
	var manque := lettres.count(false)
	return ["Je cherche une idée...", "Allume C-L-A-U-D-E :", "cibles, rampes, orbites.",
		"Il manque %d lettre%s." % [manque, "s" if manque > 1 else ""], "Demandes : %d sur 4." % demandes_faites.count(true)]


func _maj_page(delta: float) -> void:
	if temps >= page_gel:
		_ecrire(_page_courante())
	var libre := true
	for k in page.size():
		var n := page_cible[k].length()
		if libre and page_vus[k] < float(n):
			page_vus[k] = minf(float(n), page_vus[k] + delta * 32.0)
			libre = false
		var montre := page_cible[k].substr(0, int(page_vus[k]))
		var l := page[k]
		if l.text != montre:
			l.text = montre
			var large := 0.0
			if l.font and montre != "":
				large = l.font.get_string_size(montre, HORIZONTAL_ALIGNMENT_LEFT, -1, l.font_size).x * l.pixel_size
			l.scale = Vector3(minf(1.0, largeur_page / maxf(large, 0.001)), 1.0, 1.0)


# ---------------------------------------------------------------- lettres, jetons, demandes


func _lettre(annonce: bool = true) -> void:
	if pensee_prete or multibille or not en_jeu:
		return
	var k := lettres.find(false)
	if k < 0:
		return
	lettres[k] = true
	_ajouter_score(10000)
	if lettres.has(false):
		if annonce:
			_annoncer("lettre", LETTRES, ARGILE, k)
		return
	pensee_prete = true
	_annoncer("idee", "J'AI UNE IDEE", ARGILE)
	_jingle("idee", -2.0, 1.6)


func _jeton(n: int = 1) -> void:
	if multibille or not en_jeu or multi_attente != "":
		return
	jetons = mini(NB_JETONS, jetons + n)
	if jetons < NB_JETONS:
		return
	jetons = 0
	compactions += 1
	bonus_mult = mini(5, bonus_mult + 1)
	_ajouter_score(100000)
	_ecrire(["Contexte plein...", "Je résume :", "tu joues très bien.", "", "Deux billes, bonus +1."], 7.0)
	_annoncer("compaction", "COMPACTION", BLEU, bonus_mult)
	_jingle("compaction", -1.0, 3.0)
	multi_attente = "paralleles"
	multi_a = temps + 2.2


func _nouvelle_demande() -> void:
	demande = maxi(0, demandes_faites.find(false))
	progres = 0
	faits.clear()
	etape_code = 0
	texte_choisi = randi() % 12
	_annoncer("demande", DEMANDES[demande], COULEURS[demande], demande)
	_jingle("demande", -1.0, 2.5)


func _coup_de_pouce() -> void:
	_annoncer("texte", "COUP DE POUCE", ARGILE)
	match demande:
		1:
			if etape_code == 0:
				_bug(3)
			else:
				_terminer()
		2:
			_source("pouce%d" % progres)
		3:
			_conte("pouce%d" % progres)
		_:
			_avancer()


func _avancer() -> void:
	if demande < 0 or not en_jeu:
		return
	progres += 1
	_ajouter_score(20000)
	if progres >= int(BUTS[demande]):
		_terminer()
		return
	_annoncer("progres", "%s %d/%d" % [DEMANDES[demande], progres, BUTS[demande]], COULEURS[demande], progres)
	_son("plume", bas + dir_haut * 0.34, -2.0)


func _bug(n: int = 1) -> void:
	if demande != 1 or etape_code != 0 or not en_jeu:
		return
	var avant := progres
	progres = mini(BUGS, progres + n)
	_ajouter_score(5000 * (progres - avant))
	if progres < BUGS:
		if progres / 2 != avant / 2:
			_annoncer("progres", "BUGS %d/%d" % [progres, BUGS], BLEU, progres)
		return
	etape_code = 1
	_annoncer("progres", "LANCE LES TESTS", BLEU, BUGS)
	_son("plume", bas + dir_haut * 0.34, -2.0)


func _source(cle: String) -> void:
	if demande != 2 or cle in faits or not en_jeu:
		return
	faits.append(cle)
	_avancer()


func _conte(cle: String) -> void:
	if demande != 3 or cle in faits or not en_jeu:
		return
	faits.append(cle)
	_avancer()


func _terminer() -> void:
	var i := demande
	var prime: int = int(PRIMES[i]) * (conversations + 1)
	_ecrire(_page_demande(i, int(BUTS[i]), true), 7.0)
	demandes_faites[i] = true
	demande = -1
	progres = 0
	etape_code = 0
	faits.clear()
	kickback_actif = true
	_ajouter_score(prime)
	_annoncer("fait", DEMANDES[i], COULEURS[i], prime)
	_jingle("fait", -1.0, 3.0)
	for f in flashers:
		_flash(f, 3.0)
	if demandes_faites.count(true) == 2 and not extra_donnee:
		extra_donnee = true
		extra_pret = true
		_annoncer("texte", "EXTRA BALL : RAMPE G", ROSE)
	if not demandes_faites.has(false):
		conversations += 1
		demandes_faites = [false, false, false, false]
		multi_attente = "merci"
		multi_a = temps + 3.2


func _bille_libre() -> bool:
	for b in billes:
		if not is_instance_valid(b):
			continue
		var etat := String(b.get_meta("etat"))
		if etat == "trou" or (etat == "jeu" and b.global_position.distance_to(depart) > 0.12):
			return true
	return false


func _lancer_multi() -> void:
	var mode := multi_attente
	multi_attente = ""
	mode_multi = mode
	multibille = true
	etait_multi = true
	jackpots = 0
	super_pret = false
	for f in flashers:
		_flash(f, 3.0)
	fin_ball_save = maxf(fin_ball_save, temps + DUREE_BALL_SAVE + (4.0 if mode == "merci" else 2.0))
	if mode == "merci":
		_ecrire(["Poème, code, enquête, conte :", "tout y est.", "", "Merci pour cette", "conversation."], 8.0)
		_annoncer("mode", "MERCI", ARGILE, 3)
		_jingle("merci", 0.0, 4.0)
	else:
		_annoncer("mode", "PENSEES PARALLELES", BLEU, 2)
		_jingle("multibille", 0.0, 3.5)
	_servir_bille(true)
	if mode == "merci":
		await get_tree().create_timer(1.5, false).timeout
		if en_jeu and multibille:
			_servir_bille(true)


func _jackpot(ou: Vector3) -> void:
	jackpots += 1
	var v := JACKPOT_IDEE * (2 if mode_multi == "merci" else 1)
	_ajouter_score(v)
	_annoncer("jackpot", "BELLE IDEE", OR, v)
	_jingle("jackpot", -2.0, 2.0)
	_son("rampe", ou, -4.0)
	if jackpots >= 3 and not super_pret:
		super_pret = true
		_annoncer("texte", "EUREKA : L'ALLEE", ARGILE)


# ---------------------------------------------------------------- l'étincelle


func _penser(b: RigidBody3D) -> void:
	bille_pensee = b
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.angular_velocity = Vector3.ZERO
	var montee := create_tween()
	montee.tween_property(b, "global_position", coeur, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_son("pensee", pensee_centre)
	var attente := 0.9
	if not en_jeu:
		pass
	elif multibille:
		attente = 1.3
		if super_pret:
			super_pret = false
			jackpots = 0
			var v := EUREKA * (2 if mode_multi == "merci" else 1)
			_ajouter_score(v)
			_annoncer("jackpot", "EUREKA", ARGILE, v)
			_jingle("super_jackpot", 0.0, 2.5)
			attente = 1.9
		else:
			_jackpot(pensee_centre)
	elif pensee_prete:
		pensee_prete = false
		lettres = [false, false, false, false, false, false]
		_ajouter_score(50000)
		_jeton()
		if demande < 0:
			_nouvelle_demande()
			attente = 2.9
		else:
			_coup_de_pouce()
			attente = 2.0
	else:
		attente = 1.3
		_ajouter_score(20000)
		_jeton()
		if demande == 1 and etape_code == 1:
			_terminer()
			attente = 2.4
		elif demande == 2 and not ("idee" in faits):
			_source("idee")
		elif demande == 3 and not ("idee" in faits):
			_conte("idee")
		else:
			_annoncer("pensee", "PETITE IDEE", CREME, 20000)
		_lettre(false)
	await get_tree().create_timer(attente, false).timeout
	if not is_instance_valid(b):
		bille_pensee = null
		return
	var descente := create_tween()
	descente.tween_property(b, "global_position", pensee_sortie, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await descente.finished
	bille_pensee = null
	if not is_instance_valid(b):
		return
	_eclat_bille(b, 0.0)
	b.global_position = pensee_sortie
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 1.2)
	b.freeze = false
	var elan := randf_range(1.0, 1.2)
	b.linear_velocity = pensee_dir * elan
	b.angular_velocity = normale.cross(pensee_dir) * (elan / RAYON)
	_son("ejection", pensee_sortie)
	_vibrer("G", 0.6)
	_vibrer("D", 0.6)


func _eclat_bille(b: RigidBody3D, force: float) -> void:
	if not is_instance_valid(b):
		return
	for enfant in b.get_children():
		var mi := enfant as MeshInstance3D
		if mi == null:
			continue
		var m := mi.material_override as StandardMaterial3D
		if m:
			m.emission_enabled = force > 0.01
			m.emission = Color(1.0, 0.5, 0.25)
			m.emission_energy_multiplier = force * lumiere


# ---------------------------------------------------------------- tirs


func _cible(corps: Node3D, b: RigidBody3D) -> void:
	var nom: String = corps.get_meta("nom")
	if not nom.begins_with("COL_CIBLE_"):
		return
	var i := int(nom.trim_prefix("COL_CIBLE_")) - 1
	if i < 0 or i > 2 or temps - float(delais.get(nom, -10.0)) < 0.3:
		return
	delais[nom] = temps
	cibles_balle += 1
	_ajouter_score(5000)
	_son("cible", b.global_position)
	if not en_jeu:
		return
	var silencieux := demande >= 2
	_source("cible")
	_conte("cible")
	if not cibles[i]:
		cibles[i] = true
		_lettre(not silencieux)
	if not cibles.has(false):
		cibles = [false, false, false]
		_ajouter_score(40000)
		_jeton()
		if not outil_pret and not multibille:
			outil_pret = true
			_annoncer("texte", "TIROIR OUVERT", SAUGE)
		else:
			_annoncer("texte", "QUESTIONS 40 000", SAUGE)
		_jingle("cibles", -3.0, 1.0)


func _capteur(nom: String, b: RigidBody3D) -> void:
	var ou: Vector3 = capteurs[nom]
	match nom:
		"CAPTEUR_RAMPE_G":
			_rampe(0, ou)
		"CAPTEUR_RAMPE_D":
			_rampe(1, ou)
		"CAPTEUR_ORBITE_G":
			_orbite(0, ou, b.linear_velocity.dot(dir_haut) > 0.0)
		"CAPTEUR_ORBITE_D":
			_orbite(1, ou, b.linear_velocity.dot(dir_haut) > 0.0)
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
	_conte("couloir")
	if couloirs.has(false):
		return
	couloirs = [false, false, false]
	bonus_mult = mini(5, bonus_mult + 1)
	kickback_actif = true
	if en_jeu and not multibille:
		ralenti_pret = true
	_jeton()
	_annoncer("oui", "OUI !  X%d" % bonus_mult, SAUGE, bonus_mult)
	_jingle("cibles", -4.0, 1.0)


func _orbite(cote: int, ou: Vector3, monte: bool = true) -> void:
	orbites_balle += 1
	_ajouter_score(10000)
	_son("couloir", ou, 0.0, 0.8)
	if not en_jeu or multibille:
		return
	if monte:
		_jeton()
	var silencieux := demande >= 2
	_source("orbite_g" if cote == 0 else "orbite_d")
	_conte("orbite")
	_lettre(not silencieux)


func _rampe(cote: int, ou: Vector3) -> void:
	rampes += 1
	rampes_balle += 1
	_ajouter_score(25000)
	_son("rampe", ou, -2.0, 1.0 if cote == 0 else 0.9)
	_flash(flashers[cote] if flashers.size() > cote else null, 3.0)
	if cote == 1:
		_envol("GRUE", 1.0)
	if not en_jeu:
		return
	if multibille:
		_jackpot(ou)
		return
	_jeton()
	if cote == 0 and extra_pret:
		extra_pret = false
		balle = maxi(1, balle - 1)
		_annoncer("extra", "EXTRA BALL", ROSE)
		_jingle("extra_ball", -2.0, 2.0)
	var silencieux := demande == 0 or demande == 3
	if demande == 0:
		_avancer()
	else:
		_conte("rampe_g" if cote == 0 else "rampe_d")
	if cote == 1:
		_plier_grue(not silencieux)
	_lettre(not silencieux and cote == 0)


func _envol(nom: String, force: float) -> void:
	for o in oiseaux:
		if String(o["nom"]) == nom:
			o["elan"] = force


func _plier_grue(annonce: bool = true) -> void:
	if voeu_pret or multibille or not en_jeu:
		return
	grues += 1
	_envol("GRUE_RAMPE_%d" % grues, 1.0)
	_son("grue", bas + dir_haut * 0.55 + dir_droite * 0.14, -1.0)
	_ajouter_score(15000)
	if grues < 3:
		if annonce:
			_annoncer("grue", "GRUE %d/3" % grues, CREME, grues)
		return
	voeu_pret = true
	_annoncer("grue", "FAIS UN VOEU", ROSE, 3)
	_jingle("voeu", -3.0, 1.5)


func _voeu() -> void:
	voeu_pret = false
	grues = 0
	voeux += 1
	var texte := "500 000 POINTS"
	var mots := "500 000 points."
	match (voeux - 1) % 3:
		0:
			reinjection_active = true
			_ajouter_score(200000)
			texte = "BROUILLON + 200 000"
			mots = "un brouillon de secours."
		1:
			fin_ball_save = maxf(fin_ball_save, temps + 30.0)
			_ajouter_score(300000)
			texte = "BALLE PROTEGEE 30 S"
			mots = "trente secondes à l'abri."
		_:
			_ajouter_score(500000)
	for o in oiseaux:
		o["elan"] = 1.0
	_ecrire(["Trois grues en papier :", "fais un vœu.", "", "Vœu exaucé :", mots], 6.5)
	_annoncer("voeu", texte, ROSE, voeux)
	_jingle("voeu", -1.0, 2.5)


func _bumper(corps: Node3D, b: RigidBody3D) -> void:
	if temps < float(b.get_meta("bumper_calme", 0.0)):
		return
	var d := _dans_plan(b.global_position - corps.global_position)
	if d.length() < 0.001:
		d = dir_haut
	d = d.normalized()
	b.linear_velocity = d * maxf(1.7, _dans_plan(b.linear_velocity).length() * 0.7)
	_ajouter_score(1000)
	_son("bumper", corps.global_position)
	var i := int(corps.get_meta("index")) - 1
	if i >= 0 and i < chaleur.size():
		chaleur[i] = 1.0
	var serie := int(b.get_meta("bumper_serie", 0)) + 1 if temps - float(b.get_meta("bumper_dernier", -10.0)) < 0.9 else 1
	b.set_meta("bumper_dernier", temps)
	if d.dot(dir_haut) < -0.2:
		var cote := -1.0 if (b.global_position - bas).dot(dir_droite) < FAITE_TOIT else 1.0
		b.linear_velocity = (d + dir_droite * cote * 0.9).normalized() * 1.2
	if serie >= BUMPERS_MAX:
		serie = 0
		b.set_meta("bumper_calme", temps + 1.8)
	b.set_meta("bumper_serie", serie)
	if not en_jeu:
		return
	idees_balle += 1
	_bug()
	_conte("bumper")


func _kickback(b: RigidBody3D) -> void:
	if not kickback_actif or b.linear_velocity.dot(dir_haut) > 0.0:
		return
	kickback_actif = false
	b.linear_velocity = dir_haut * 3.1 + dir_droite * 0.12
	fin_kicker = temps + 0.15
	_son("kickback", b.global_position)
	_vibrer("G", 0.8)
	_annoncer("texte", "REBOND", SAUGE)


func _reinjection(b: RigidBody3D) -> void:
	if not reinjection_active or b.linear_velocity.dot(dir_haut) > 0.0 or b.get_meta("etat") != "jeu":
		return
	reinjection_active = false
	b.set_meta("etat", "perdue")
	b.freeze = true
	_son("reinjection", b.global_position)
	_annoncer("texte", "BROUILLON : REJOUE", SAUGE)
	_reinjecter.call_deferred(b)


func _reinjecter(b: RigidBody3D) -> void:
	if is_instance_valid(b):
		_retirer_bille(b)
	_servir_bille(true)


# ---------------------------------------------------------------- le thé et les outils


func _capturer(b: RigidBody3D, t: Dictionary) -> void:
	if int(t["index"]) == 2 and (not _tiroir_ouvert() or ouverture_tiroir < 0.7):
		return
	var c: Vector3 = t["centre"]
	b.set_meta("etat", "trou")
	b.freeze = true
	b.linear_velocity = Vector3.ZERO
	b.global_position = c + normale * (RAYON - 0.009)
	_son("trou", c)
	var attente := 0.8
	if int(t["index"]) == 1:
		if the.is_empty():
			_pause_the(b, t)
			return
	elif en_jeu:
		attente = _tiroir()
	await get_tree().create_timer(attente, false).timeout
	if not is_instance_valid(b):
		return
	if int(t["index"]) == 2:
		_sortir_du_tiroir(b, t)
	else:
		_ejecter(b, t)


# La bille ressort du tiroir en douceur et roule vers la batte du haut, comme une bille qui descend des ampoules.
func _sortir_du_tiroir(b: RigidBody3D, t: Dictionary) -> void:
	var c: Vector3 = t["centre"]
	var d: Vector3 = t["dir"]
	b.set_meta("etat", "jeu")
	b.set_meta("sans_capture", temps + 0.8)
	b.global_position = c + normale * (RAYON + 0.002) + d * 0.012
	b.freeze = false
	b.linear_velocity = d * randf_range(0.4, 0.6)
	_son("ejection", c, -4.0)
	_vibrer("G", 0.2)


func _pause_the(b: RigidBody3D, t: Dictionary) -> void:
	the = {"bille": b, "trou": t, "g": -1, "d": -1, "ouvre": 0.0, "limite": 0.0, "sortie": temps + 0.9, "etat_g": true, "etat_d": true}
	elan_vapeur = 1.0
	_ajouter_score(10000)
	if not en_jeu:
		return
	if multibille:
		_ajouter_score(40000)
		_annoncer("texte", "THE EXPRESS", OR)
		return
	_son("the", b.global_position, -2.0)
	_jeton()
	if demande == 1 and etape_code == 1:
		_terminer()
		the["sortie"] = temps + 2.4
		return
	_source("the")
	_conte("the")
	if voeu_pret:
		_voeu()
		the["sortie"] = temps + 3.0
		return
	var possibles: Array[int] = []
	for k in CADEAUX.size():
		if (k == 0 and pensee_prete) or (k == 2 and kickback_actif) or (k == 3 and ralenti_pret) or (k == 4 and bonus_mult >= 5) or (k == 6 and voeu_pret):
			continue
		possibles.append(k)
	possibles.shuffle()
	the["g"] = possibles[0]
	the["d"] = possibles[1]
	the["ouvre"] = temps + 0.6
	the["limite"] = temps + 6.0
	the["sortie"] = 0.0
	dernier_cadeau = -1
	_annoncer("the", "%s|%s" % [CADEAUX[possibles[0]], CADEAUX[possibles[1]]], OR)
	_ecrire(["Pause thé. Tu choisis :", "", "batte gauche : %s" % CADEAUX_PAGE[possibles[0]], "batte droite : %s" % CADEAUX_PAGE[possibles[1]], ""], 6.5)


func _maj_the() -> void:
	var b: RigidBody3D = the["bille"] if is_instance_valid(the["bille"]) else null
	if b == null:
		the = {}
		return
	if float(the["sortie"]) > 0.0:
		if temps >= float(the["sortie"]):
			var t: Dictionary = the["trou"]
			the = {}
			_ejecter(b, t)
		return
	var g := _batte_active("G")
	var d := _batte_active("D")
	var pris := -1
	if temps >= float(the["ouvre"]):
		if g and not bool(the["etat_g"]):
			pris = int(the["g"])
		elif d and not bool(the["etat_d"]):
			pris = int(the["d"])
	the["etat_g"] = g
	the["etat_d"] = d
	if pris < 0 and temps >= float(the["limite"]):
		pris = int(the["g"])
	if not en_jeu:
		the["sortie"] = temps + 0.3
	elif pris >= 0:
		the["sortie"] = temps + 1.3
		page_gel = minf(page_gel, temps + 1.3)
		_cadeau(pris)


func _cadeau(k: int) -> void:
	dernier_cadeau = k
	_jingle("outil", -4.0, 1.0)
	match k:
		0:
			_lettre(false)
			_lettre(false)
		1:
			_jeton(3)
		2:
			kickback_actif = true
		3:
			ralenti_pret = true
		4:
			bonus_mult = mini(5, bonus_mult + 1)
		5:
			_ajouter_score(75000)
		6:
			_plier_grue(false)


# Le tiroir à outils s'ouvre après 3 bonnes questions (les cibles « ? »), ou quand la demande en cours a besoin de lui.
func _tiroir_ouvert() -> bool:
	if outil_pret:
		return true
	if demande == 1:
		return etape_code == 1
	return demande >= 2 and not ("outils" in faits)


func _tiroir() -> float:
	_ajouter_score(10000)
	if multibille:
		_ajouter_score(40000)
		return 0.6
	_jeton()
	if demande == 1 and etape_code == 1:
		_terminer()
		return 2.4
	_source("outils")
	_conte("outils")
	if not outil_pret:
		return 1.2
	outil_pret = false
	var possibles: Array[int] = []
	for k in OUTILS.size():
		if (k == 0 and pensee_prete) or (k == 2 and ralenti_pret) or (k == 4 and voeu_pret) or (k == 5 and reinjection_active):
			continue
		possibles.append(k)
	var i: int = possibles.pick_random()
	match i:
		0:
			_lettre(false)
			_lettre(false)
		1:
			_ajouter_score(100000)
		2:
			ralenti_pret = true
		3:
			fin_ball_save = maxf(fin_ball_save, temps + 20.0)
		4:
			_plier_grue(false)
		5:
			reinjection_active = true
	_annoncer("outil", OUTILS[i][0], SAUGE, i)
	_jingle("outil", -2.0, 1.5)
	return 2.4


# ---------------------------------------------------------------- les battes
# Le moment où l'on appuie choisit la cible. La bille qui roule sur une batte du bas traverse quatre fenêtres,
# de la base vers la pointe ; chacune vise une cible. Entre deux fenêtres, le tir glisse d'une cible à l'autre.
# Une bille qui arrive vite ou qui rebondit garde la physique ordinaire.


func _maj_battes(delta: float) -> void:
	var fronts: Array[String] = []
	for cote in TIRS:
		if battes.has(cote):
			var info: Dictionary = battes[cote]
			if _batte_active(cote) and not bool(info["actif"]) and float(info["angle"]) < 0.15:
				fronts.append(cote)
	super._maj_battes(delta)
	for cote in fronts:
		_tirer(cote)


func _tirer(cote: String) -> void:
	var info: Dictionary = battes[cote]
	var repos: Transform3D = info["repos"]
	var le_long := _dans_plan(repos.basis.x).normalized()
	var dessus := normale.cross(le_long)
	if dessus.dot(dir_haut) < 0.0:
		dessus = -dessus
	var sens := 1.0 if cote == "G" else -1.0
	var tirs: Array = TIRS[cote]
	var n := FENETRES.size()
	var glisse := sens * deg_to_rad(0.6)
	for b in billes:
		if b.get_meta("etat") != "jeu" or b.freeze:
			continue
		var rel: Vector3 = b.global_position - repos.origin
		var s := rel.dot(le_long)
		if s < 0.010 or s > 0.080:
			continue
		var epaisseur := lerpf(0.0115, 0.0058, clampf(s / 0.075, 0.0, 1.0))
		var v: Vector3 = b.linear_velocity
		var ecart := rel.dot(dessus) - epaisseur - RAYON
		var approche := v.dot(dessus)
		if ecart < -0.005 or ecart > 0.007 or v.length() > 2.5 or approche < -1.6 or approche > 0.9:
			continue
		var angles: Array[float] = []
		var vitesses: Array[float] = []
		for tir in tirs:
			var mire: Vector3 = visees.get(tir[0], bas + dir_haut * 0.6)
			var d := _dans_plan(mire - b.global_position)
			angles.append(atan2(d.dot(dir_droite), d.dot(dir_haut)))
			vitesses.append(float(tir[1]))
		var angle := angles[0]
		var vitesse := vitesses[0]
		var debut: float = FENETRES[0][0]
		var fin: float = FENETRES[n - 1][1]
		if s < debut:
			var k := (debut - s) / (debut - 0.010)
			angle = angles[0] - glisse
			vitesse = vitesses[0] * lerpf(1.0, 0.6, k)
		elif s > fin:
			var k := clampf((s - fin) / 0.009, 0.0, 1.0)
			angle = angles[n - 1] + glisse + sens * deg_to_rad(14.0) * k
			vitesse = vitesses[n - 1] * lerpf(1.0, 0.75, k)
		else:
			for i in n:
				var a: float = FENETRES[i][0]
				var c: float = FENETRES[i][1]
				if s <= c:
					angle = angles[i] + glisse * ((s - a) / (c - a) * 2.0 - 1.0)
					vitesse = vitesses[i]
					break
				var suivante: float = FENETRES[i + 1][0]
				if s < suivante:
					var k := (s - c) / (suivante - c)
					angle = lerpf(angles[i] + glisse, angles[i + 1] - glisse, k)
					vitesse = lerpf(vitesses[i], vitesses[i + 1], k)
					break
		var dir := dir_haut * cos(angle) + dir_droite * sin(angle)
		b.linear_velocity = dir * vitesse
		b.angular_velocity = normale.cross(dir) * (vitesse / RAYON)


# ---------------------------------------------------------------- le temps


func _ralentir() -> void:
	ralenti_pret = false
	fin_ralenti = temps + DUREE_RALENTI
	ralentis += 1
	_annoncer("ralenti", "PRENDS TON TEMPS", SAUGE)
	_jingle("ralenti", -2.0, 2.0)


func _regler_temps(e: float) -> void:
	Engine.time_scale = e
	AudioServer.playback_speed_scale = lerpf(1.0, 0.86, clampf((1.0 - e) / (1.0 - ECHELLE_RALENTI), 0.0, 1.0))


func _maj_ralenti(delta: float) -> void:
	var voulu := 1.0
	if en_jeu and temps < fin_ralenti:
		voulu = ECHELLE_RALENTI
	elif ralenti_pret and en_jeu and not multibille and the.is_empty():
		for b in billes:
			if b.get_meta("etat") != "jeu" or b.freeze:
				continue
			var rel := b.global_position - bas
			var y := rel.dot(dir_haut)
			if y > 0.20 and y < 0.40 and absf(rel.dot(dir_droite) - CENTRE_X) < 0.19 and b.linear_velocity.dot(dir_haut) < -0.6:
				_ralentir()
				voulu = ECHELLE_RALENTI
				break
	var e := Engine.time_scale
	if e != voulu:
		_regler_temps(move_toward(e, voulu, delta / maxf(e, 0.05) * 3.5))


func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED or what == NOTIFICATION_EXIT_TREE:
		_regler_temps(1.0)


func _maj_table_physique(delta: float) -> void:
	if etait_multi and not multibille:
		etait_multi = false
		mode_multi = ""
		super_pret = false
		jackpots = 0
	for b in billes:
		var rel_b := b.global_position - bas
		if rel_b.dot(dir_droite) > x_lanceur and rel_b.dot(dir_haut) < 0.5:
			b.set_meta("lancee", true)
	if not the.is_empty():
		_maj_the()
	if multi_attente != "" and temps >= multi_a:
		if not en_jeu:
			multi_attente = ""
		elif not multibille and _bille_libre():
			_lancer_multi()
	_maj_ralenti(delta)
	if bille_pensee != null:
		if not is_instance_valid(bille_pensee):
			bille_pensee = null
		return
	for b in billes:
		if b.get_meta("etat") != "jeu" or b.freeze or temps < float(b.get_meta("sans_capture")):
			continue
		var rel := b.global_position - pensee_centre
		if _dans_plan(rel).length() < RAYON_PENSEE and absf(rel.dot(normale)) < 0.02:
			_penser(b)
			return


# ---------------------------------------------------------------- animations


func _maj_table(delta: float) -> void:
	_maj_page(delta)
	var pense := bille_pensee != null and is_instance_valid(bille_pensee)
	var eveil := pensee_prete or (multibille and super_pret)
	var voulue := 0.4
	if pense:
		voulue = 9.0
	elif eveil:
		voulue = 2.2
	vitesse_etincelle = lerpf(vitesse_etincelle, voulue, minf(1.0, delta * 3.0))
	angle_etincelle = fmod(angle_etincelle + vitesse_etincelle * delta, TAU)
	if etincelle:
		var pouls := 1.0 + (0.06 * sin(temps * 11.0) if pense else 0.02 * sin(temps * 2.0))
		etincelle.transform = Transform3D(etincelle_repos.basis * Basis(Vector3.FORWARD, angle_etincelle) * Basis.from_scale(Vector3.ONE * pouls), etincelle_repos.origin)
	if mat_etincelle:
		var e := 0.55 + 0.15 * sin(temps * 1.7)
		if pense:
			e = 2.0 + 0.6 * sin(temps * 14.0)
		elif eveil:
			e = 1.2 + 0.7 * sin(temps * 6.0)
		mat_etincelle.emission_energy_multiplier = e * lumiere
	if pense:
		_eclat_bille(bille_pensee, 1.3 + 0.5 * sin(temps * 14.0))
	if topper:
		topper.transform = Transform3D(topper_repos.basis * Basis(Vector3.FORWARD, -angle_etincelle * 0.5), topper_repos.origin)
	if mat_topper:
		mat_topper.emission_energy_multiplier = (0.7 + 0.2 * sin(temps * 1.3) + (1.2 if pense or eveil else 0.0)) * lumiere
	if vapeur:
		elan_vapeur = move_toward(elan_vapeur, 1.0 if not the.is_empty() else 0.0, delta * 0.6)
		var h := 1.0 + 0.10 * sin(temps * 1.9) + 0.5 * elan_vapeur
		vapeur.transform = Transform3D(vapeur_repos.basis * Basis(Vector3.UP, temps * 0.7) * Basis.from_scale(Vector3(1.0 + 0.3 * elan_vapeur, h, 1.0 + 0.3 * elan_vapeur)), vapeur_repos.origin)
	if lueur:
		lueur.emission_energy_multiplier = (0.8 + 0.3 * sin(temps * 2.3) + (1.6 if voeu_pret and fmod(temps, 0.5) < 0.25 else 0.0)) * lumiere
	for k in chaleur.size():
		if not demo:
			chaleur[k] = move_toward(chaleur[k], 0.0, delta * 0.9)
		var m: StandardMaterial3D = chapeaux[k]
		if m:
			var c := chaleur[k]
			m.emission_energy_multiplier = (0.35 + 3.0 * c * c) * lumiere
	for o in oiseaux:
		var elan: float = move_toward(float(o["elan"]), 0.0, delta * 0.55)
		o["elan"] = elan
		var nom := String(o["nom"])
		var calme := 0.05
		if nom.begins_with("GRUE_RAMPE_"):
			calme = 0.10 if int(nom.right(1)) <= grues or voeu_pret else 0.0
		var a := sin(temps * (1.6 + 9.0 * elan) + float(o["phase"])) * (calme + 0.5 * elan) + 0.25 * elan
		var aile_g: Node3D = o["g"]
		var aile_d: Node3D = o["d"]
		var repos_g: Transform3D = o["repos_g"]
		var repos_d: Transform3D = o["repos_d"]
		aile_g.transform = Transform3D(repos_g.basis * Basis(Vector3.RIGHT, a), repos_g.origin)
		aile_d.transform = Transform3D(repos_d.basis * Basis(Vector3.RIGHT, -a), repos_d.origin)
		var corps: Node3D = o["corps"]
		var repos: Transform3D = o["repos"]
		corps.transform = Transform3D(repos.basis, repos.origin + Vector3(0, 0.006 * elan * absf(sin(temps * 9.0)), 0))
	if clapet:
		battement = move_toward(battement, 0.0, delta * 1.5)
		clapet.transform = Transform3D(clapet_repos.basis * Basis(Vector3.FORWARD, battement * sin(temps * 22.0) * 0.9), clapet_repos.origin)
	if kicker:
		kicker.transform = Transform3D(kicker_repos.basis, kicker_repos.origin + Vector3(0, 0, -0.014 if temps < fin_kicker else 0.0))
	if trappe:
		ouverture_tiroir = move_toward(ouverture_tiroir, 1.0 if _tiroir_ouvert() else 0.0, delta * 3.5)
		trappe.position = trappe_fermee.lerp(trappe_ouverte, smoothstep(0.0, 1.0, ouverture_tiroir))


func _etat_insert(nom: String) -> Array:
	var allume := false
	var clignote := false
	if nom.begins_with("INSERT_LETTRE_"):
		allume = lettres[int(nom.right(1)) - 1]
		clignote = pensee_prete
	elif nom == "INSERT_HALO" or nom == "INSERT_PENSEE":
		clignote = pensee_prete or (multibille and super_pret)
		allume = demande == 1 and etape_code == 1
	elif nom.begins_with("INSERT_DEMANDE_"):
		var k := int(nom.right(1)) - 1
		allume = demandes_faites[k]
		clignote = demande == k
	elif nom.begins_with("INSERT_JETON_"):
		allume = jetons >= int(nom.trim_prefix("INSERT_JETON_"))
		clignote = multi_attente == "paralleles" or (multibille and mode_multi == "paralleles")
	elif nom.begins_with("INSERT_GRUE_"):
		allume = grues >= int(nom.right(1))
		clignote = voeu_pret
	elif nom == "INSERT_THE_1":
		allume = not multibille
		clignote = voeu_pret
	elif nom == "INSERT_THE_2":
		clignote = (demande == 1 and etape_code == 1) or (demande == 2 and not ("the" in faits))
	elif nom == "INSERT_OUTIL":
		allume = outil_pret
		clignote = _tiroir_ouvert() and not outil_pret
	elif nom == "INSERT_KICKBACK":
		allume = kickback_actif
	elif nom == "INSERT_REINJECTION":
		allume = reinjection_active
	elif nom == "INSERT_ORBITE_G":
		allume = not pensee_prete
		clignote = demande == 2 and not ("orbite_g" in faits)
	elif nom == "INSERT_ORBITE_D":
		allume = not pensee_prete
		clignote = demande == 2 and not ("orbite_d" in faits)
	elif nom == "INSERT_EXTRA":
		clignote = extra_pret
	elif nom.begins_with("INSERT_RAMPEG_"):
		allume = true
		clignote = multibille or demande == 0 or extra_pret
	elif nom.begins_with("INSERT_RAMPED_"):
		allume = grues < 3
		clignote = multibille or demande == 0
	elif nom == "INSERT_TEMPS":
		allume = ralenti_pret
		clignote = temps < fin_ralenti
	else:
		return super._etat_insert(nom)
	return [allume, clignote]


func demo_capture() -> void:
	demo = true
	en_jeu = true
	balle = 2
	score = 4815160
	bonus_mult = 3
	cibles = [true, false, true]
	couloirs = [true, true, false]
	lettres = [true, true, true, true, false, false]
	demandes_faites = [false, false, false, false]
	demande = 0
	progres = 2
	texte_choisi = 0
	jetons = 7
	grues = 2
	ralenti_pret = true
	reinjection_active = true
	outil_pret = true
	page_gel = 0.0
	var lignes := _page_demande(0, 2, false)
	_ecrire(lignes)
	for k in 5:
		page_vus[k] = float(page_cible[k].length())
	var b := billes[0] if billes.size() > 0 else _creer_bille()
	b.freeze = true
	b.global_position = bas + dir_haut * 0.24 + dir_droite * (CENTRE_X - 0.035) + normale * RAYON
	var b2 := _creer_bille()
	b2.freeze = true
	b2.set_meta("etat", "trou")
	b2.global_position = coeur
	bille_pensee = b2
	for k in chaleur.size():
		chaleur[k] = 1.0 if k != 1 else 0.3
	_annoncer("demande", DEMANDES[0], COULEURS[0], 0)
