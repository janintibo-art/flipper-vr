extends Control

signal jouer
signal reprendre
signal recommencer
signal quitter
signal options_changees(options: Dictionary)

const LOGO := preload("res://assets/interface/logo.png")
const POLICE := preload("res://assets/polices/Inter-SemiBold.otf")
const POLICE_TITRE := preload("res://assets/polices/InterDisplay-BlackItalic.otf")
const FICHIER_OPTIONS := "user://options.cfg"
const VERSION := "v0.5"

var mode := "principal"
var options := {"musique": 0.8, "effets": 0.9, "qualite": 1}
var boites_boutons: VBoxContainer
var boites_options: VBoxContainer
var titre_section: Label
var curseur_musique: HSlider
var curseur_effets: HSlider
var choix_qualite: OptionButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	theme = _creer_theme()
	_charger_options()
	_construire()
	afficher("principal")


func _creer_theme() -> Theme:
	var t := Theme.new()
	t.default_font = POLICE
	t.default_font_size = 30
	var normal := _boite(Color(0.05, 0.03, 0.09, 0.82), Color(1.0, 0.5, 0.15, 0.55), 2)
	var survol := _boite(Color(0.25, 0.08, 0.2, 0.92), Color(1.0, 0.72, 0.3, 1.0), 3)
	survol.shadow_color = Color(1.0, 0.4, 0.1, 0.45)
	survol.shadow_size = 14
	var appui := _boite(Color(0.55, 0.18, 0.05, 0.95), Color(1.0, 0.85, 0.5, 1.0), 3)
	for type in ["Button", "OptionButton"]:
		t.set_stylebox("normal", type, normal)
		t.set_stylebox("hover", type, survol)
		t.set_stylebox("focus", type, survol)
		t.set_stylebox("pressed", type, appui)
		t.set_stylebox("hover_pressed", type, appui)
		t.set_color("font_color", type, Color(1.0, 0.86, 0.66))
		t.set_color("font_hover_color", type, Color(1.0, 1.0, 1.0))
		t.set_color("font_focus_color", type, Color(1.0, 1.0, 1.0))
		t.set_color("font_pressed_color", type, Color(1.0, 1.0, 1.0))
	t.set_color("font_color", "Label", Color(1.0, 0.86, 0.66))
	var rail := StyleBoxFlat.new()
	rail.bg_color = Color(0.2, 0.12, 0.25, 0.9)
	rail.set_corner_radius_all(6)
	rail.content_margin_top = 6
	rail.content_margin_bottom = 6
	var rempli := StyleBoxFlat.new()
	rempli.bg_color = Color(1.0, 0.5, 0.15)
	rempli.set_corner_radius_all(6)
	rempli.content_margin_top = 6
	rempli.content_margin_bottom = 6
	t.set_stylebox("slider", "HSlider", rail)
	t.set_stylebox("grabber_area", "HSlider", rempli)
	t.set_stylebox("grabber_area_highlight", "HSlider", rempli)
	return t


func _boite(fond: Color, bord: Color, epaisseur: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fond
	s.border_color = bord
	s.set_border_width_all(epaisseur)
	s.set_corner_radius_all(12)
	s.content_margin_left = 28
	s.content_margin_right = 28
	s.content_margin_top = 12
	s.content_margin_bottom = 12
	return s


func _construire() -> void:
	var degrade := Gradient.new()
	degrade.set_color(0, Color(0.0, 0.0, 0.02, 0.92))
	degrade.set_color(1, Color(0.0, 0.0, 0.02, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = degrade
	tex.fill_from = Vector2(0.0, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	var fond := TextureRect.new()
	fond.texture = tex
	fond.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fond.stretch_mode = TextureRect.STRETCH_SCALE
	fond.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	fond.anchor_right = 0.62
	fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fond)
	var marge := MarginContainer.new()
	marge.set_anchors_preset(Control.PRESET_FULL_RECT)
	for cote in ["left", "right", "top", "bottom"]:
		marge.add_theme_constant_override("margin_" + cote, 60 if cote != "left" else 90)
	add_child(marge)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 18)
	colonne.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	marge.add_child(colonne)
	var logo := TextureRect.new()
	logo.texture = LOGO
	logo.custom_minimum_size = Vector2(680, 340)
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	colonne.add_child(logo)
	titre_section = Label.new()
	titre_section.add_theme_font_override("font", POLICE_TITRE)
	titre_section.add_theme_font_size_override("font_size", 40)
	titre_section.add_theme_color_override("font_color", Color(1.0, 0.55, 0.2))
	colonne.add_child(titre_section)
	boites_boutons = VBoxContainer.new()
	boites_boutons.add_theme_constant_override("separation", 14)
	colonne.add_child(boites_boutons)
	boites_options = VBoxContainer.new()
	boites_options.add_theme_constant_override("separation", 16)
	colonne.add_child(boites_options)
	_construire_options()
	var espace := Control.new()
	espace.size_flags_vertical = Control.SIZE_EXPAND_FILL
	colonne.add_child(espace)
	var aide := Label.new()
	aide.text = "Shift / flèches : battes    Espace : lanceur    Échap : pause    C : caméra    " + VERSION
	aide.add_theme_font_size_override("font_size", 18)
	aide.add_theme_color_override("font_color", Color(0.75, 0.68, 0.8))
	colonne.add_child(aide)


func _bouton(texte: String, action: Callable) -> Button:
	var b := Button.new()
	b.text = texte
	b.custom_minimum_size = Vector2(440, 66)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.pressed.connect(action)
	boites_boutons.add_child(b)
	return b


func _ligne_option(texte: String, controle: Control) -> void:
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 24)
	var l := Label.new()
	l.text = texte
	l.custom_minimum_size = Vector2(260, 0)
	ligne.add_child(l)
	controle.custom_minimum_size = Vector2(360, 44)
	controle.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ligne.add_child(controle)
	boites_options.add_child(ligne)


func _construire_options() -> void:
	curseur_musique = HSlider.new()
	curseur_musique.max_value = 1.0
	curseur_musique.step = 0.05
	curseur_musique.value = options["musique"]
	curseur_musique.value_changed.connect(func(v: float) -> void: _changer("musique", v))
	_ligne_option("Musique", curseur_musique)
	curseur_effets = HSlider.new()
	curseur_effets.max_value = 1.0
	curseur_effets.step = 0.05
	curseur_effets.value = options["effets"]
	curseur_effets.value_changed.connect(func(v: float) -> void: _changer("effets", v))
	_ligne_option("Effets sonores", curseur_effets)
	choix_qualite = OptionButton.new()
	choix_qualite.add_item("Rapide")
	choix_qualite.add_item("Haute qualité")
	choix_qualite.selected = int(options["qualite"])
	choix_qualite.item_selected.connect(func(i: int) -> void: _changer("qualite", i))
	_ligne_option("Graphismes", choix_qualite)
	var retour := Button.new()
	retour.text = "RETOUR"
	retour.custom_minimum_size = Vector2(440, 66)
	retour.alignment = HORIZONTAL_ALIGNMENT_LEFT
	retour.pressed.connect(func() -> void: afficher(mode))
	boites_options.add_child(retour)


func _changer(cle: String, valeur) -> void:
	options[cle] = valeur
	_sauver_options()
	options_changees.emit(options)


func _charger_options() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(FICHIER_OPTIONS) == OK:
		for cle in options.keys():
			options[cle] = cfg.get_value("options", cle, options[cle])


func _sauver_options() -> void:
	var cfg := ConfigFile.new()
	for cle in options.keys():
		cfg.set_value("options", cle, options[cle])
	cfg.save(FICHIER_OPTIONS)


func afficher(nouveau_mode: String) -> void:
	mode = nouveau_mode
	visible = true
	boites_options.visible = false
	boites_boutons.visible = true
	for enfant in boites_boutons.get_children():
		enfant.queue_free()
	var premier: Button
	if mode == "principal":
		titre_section.text = ""
		premier = _bouton("JOUER", func() -> void: jouer.emit())
		_bouton("OPTIONS", _afficher_options)
		_bouton("QUITTER", func() -> void: quitter.emit())
	else:
		titre_section.text = "PAUSE"
		premier = _bouton("REPRENDRE", func() -> void: reprendre.emit())
		_bouton("NOUVELLE PARTIE", func() -> void: recommencer.emit())
		_bouton("OPTIONS", _afficher_options)
		_bouton("QUITTER", func() -> void: quitter.emit())
	premier.call_deferred("grab_focus")


func _afficher_options() -> void:
	titre_section.text = "OPTIONS"
	boites_boutons.visible = false
	boites_options.visible = true
	curseur_musique.call_deferred("grab_focus")


func en_options() -> bool:
	return boites_options.visible
