extends Node3D

const SCENE_FLIPPER := preload("res://assets/modeles/flipper.glb")
const SCRIPT_JEU := preload("res://scripts/jeu.gd")
const SCRIPT_ECRAN := preload("res://scripts/ecran_dmd.gd")
const SCRIPT_SONS := preload("res://scripts/sons.gd")

const VUES := [
	[Vector3(0.0, 1.62, 1.12), Vector3(0.0, 0.90, 0.02), 45.0],
	[Vector3(-1.85, 1.62, 2.45), Vector3(0.0, 1.02, -0.05), 42.0],
	[Vector3(0.16, 1.22, 0.62), Vector3(-0.04, 0.93, -0.12), 55.0],
	[Vector3(0.42, 1.42, 0.62), Vector3(0.0, 1.27, -0.42), 40.0],
]

var table: Node3D
var jeu
var ecran
var sons
var mode_vr := false
var mode_mobile := false
var camera_bureau: Camera3D
var vue_actuelle := 0


func _ready() -> void:
	mode_mobile = RenderingServer.get_current_rendering_method() != "forward_plus"
	_creer_actions()
	_creer_environnement()
	_creer_salle()
	table = SCENE_FLIPPER.instantiate()
	add_child(table)
	sons = SCRIPT_SONS.new()
	sons.name = "Sons"
	add_child(sons)
	jeu = SCRIPT_JEU.new()
	jeu.name = "Jeu"
	add_child(jeu)
	jeu.preparer(table, mode_mobile, sons)
	ecran = SCRIPT_ECRAN.new()
	ecran.name = "EcranDMD"
	add_child(ecran)
	ecran.preparer(table, jeu)
	_creer_lumieres_plateau()
	mode_vr = _demarrer_vr()
	if not mode_vr:
		_creer_camera_bureau()
	if "--capture" in OS.get_cmdline_user_args():
		_captures()


func _ajouter_action(nom: String, touches: Array, boutons: Array, gauche_droite: int = -1) -> void:
	if not InputMap.has_action(nom):
		InputMap.add_action(nom)
	for t in touches:
		var ev := InputEventKey.new()
		ev.physical_keycode = t
		InputMap.action_add_event(nom, ev)
	if gauche_droite >= 0:
		for t in [KEY_SHIFT, KEY_CTRL]:
			var ev2 := InputEventKey.new()
			ev2.keycode = t
			ev2.location = gauche_droite
			InputMap.action_add_event(nom, ev2)
	for b in boutons:
		var evj := InputEventJoypadButton.new()
		evj.button_index = b
		InputMap.action_add_event(nom, evj)


func _creer_actions() -> void:
	_ajouter_action("batte_gauche", [KEY_LEFT], [JOY_BUTTON_LEFT_SHOULDER], KEY_LOCATION_LEFT)
	_ajouter_action("batte_droite", [KEY_RIGHT], [JOY_BUTTON_RIGHT_SHOULDER], KEY_LOCATION_RIGHT)
	_ajouter_action("lanceur", [KEY_SPACE, KEY_DOWN], [JOY_BUTTON_A])
	_ajouter_action("depart", [KEY_ENTER, KEY_1], [JOY_BUTTON_START])
	_ajouter_action("vue", [KEY_C, KEY_V], [JOY_BUTTON_BACK])
	_ajouter_action("quitter", [KEY_ESCAPE], [])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("depart"):
		jeu.demarrer_partie()
	elif event.is_action_pressed("vue") and camera_bureau:
		_appliquer_vue(vue_actuelle + 1)
	elif event.is_action_pressed("quitter"):
		get_tree().quit()


func _creer_environnement() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.008, 0.008, 0.012)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.45, 0.38, 0.40)
	env.ambient_light_energy = 0.22
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.1
	env.glow_enabled = true
	env.glow_intensity = 0.55
	env.glow_bloom = 0.04
	env.glow_hdr_threshold = 0.95
	if not mode_mobile:
		env.ssao_enabled = true
		env.ssao_radius = 0.25
		env.ssao_intensity = 1.6
		env.ssr_enabled = true
		env.ssr_max_steps = 96
		env.ssil_enabled = true
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _materiau(couleur: Color, rugo: float, metal: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = couleur
	m.roughness = rugo
	m.metallic = metal
	return m


func _boite(taille: Vector3, pos: Vector3, m: Material) -> MeshInstance3D:
	var bm := BoxMesh.new()
	bm.size = taille
	var mi := MeshInstance3D.new()
	mi.mesh = bm
	mi.material_override = m
	mi.position = pos
	add_child(mi)
	return mi


func _neon(taille: Vector3, pos: Vector3, couleur: Color) -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = couleur
	m.emission_enabled = true
	m.emission = couleur
	m.emission_energy_multiplier = 6.0
	_boite(taille, pos, m)
	var l := OmniLight3D.new()
	l.light_color = couleur
	l.light_energy = 0.6
	l.omni_range = 2.5
	l.position = pos + Vector3(0, -0.1, 0.1)
	add_child(l)


func _creer_salle() -> void:
	var sol := _materiau(Color(0.055, 0.048, 0.044), 0.3)
	var bruit := FastNoiseLite.new()
	bruit.frequency = 0.015
	var tex := NoiseTexture2D.new()
	tex.noise = bruit
	tex.width = 512
	tex.height = 512
	tex.seamless = true
	sol.roughness_texture = tex
	sol.uv1_scale = Vector3(3, 3, 3)
	_boite(Vector3(8, 0.02, 8), Vector3(0, -0.01, 0), sol)
	var brique := _materiau(Color(0.11, 0.04, 0.028), 0.85)
	_boite(Vector3(8, 3, 0.1), Vector3(0, 1.5, -1.65), brique)
	_boite(Vector3(0.1, 3, 8), Vector3(2.25, 1.5, 0), brique)
	_neon(Vector3(2.4, 0.025, 0.025), Vector3(0, 2.35, -1.58), Color(0.1, 0.7, 1.0))
	_neon(Vector3(0.025, 0.025, 2.0), Vector3(2.18, 2.1, -0.2), Color(1.0, 0.1, 0.5))
	var spot := SpotLight3D.new()
	spot.position = Vector3(0, 2.6, -0.75)
	spot.rotation_degrees = Vector3(-90, 0, 0)
	spot.spot_range = 4.0
	spot.spot_angle = 48.0
	spot.light_energy = 6.0
	spot.light_color = Color(1.0, 0.8, 0.6)
	spot.shadow_enabled = not mode_mobile
	add_child(spot)
	var contre := OmniLight3D.new()
	contre.position = Vector3(1.4, 2.1, -1.3)
	contre.light_color = Color(0.45, 0.6, 1.0)
	contre.light_energy = 1.2
	contre.omni_range = 4.0
	add_child(contre)
	var appoint := OmniLight3D.new()
	appoint.position = Vector3(-2.2, 1.6, 1.6)
	appoint.light_color = Color(1.0, 0.85, 0.7)
	appoint.light_energy = 0.5
	appoint.omni_range = 5.0
	add_child(appoint)
	if not mode_mobile:
		var sonde := ReflectionProbe.new()
		sonde.position = Vector3(0, 1.4, -0.1)
		sonde.size = Vector3(4.4, 2.9, 3.2)
		sonde.box_projection = true
		sonde.update_mode = ReflectionProbe.UPDATE_ONCE
		add_child(sonde)


func _creer_lumieres_plateau() -> void:
	var couleurs := {
		"LUMIERE_COULOIRS": Color(0.8, 0.9, 1.0),
		"LUMIERE_RAMPE": Color(0.7, 1.0, 0.8),
		"LUMIERE_HAUT_D": Color(0.9, 0.85, 1.0),
	}
	var n := 0
	for m in table.find_children("LUMIERE_*", "Node3D", true, false):
		if mode_mobile and n >= 4:
			break
		var l := OmniLight3D.new()
		l.light_color = couleurs.get(String(m.name), Color(1.0, 0.82, 0.6))
		l.light_energy = 0.35
		l.omni_range = 0.22
		l.omni_attenuation = 1.6
		add_child(l)
		l.global_position = (m as Node3D).global_position + jeu.normale * 0.02
		n += 1
	for k in [1, 2]:
		var f := table.find_child("FLASHER_%d" % k, true, false) as Node3D
		if f == null:
			continue
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.2, 0.1) if k == 1 else Color(0.2, 0.4, 1.0)
		l.light_energy = 0.4
		l.omni_range = 0.3
		add_child(l)
		l.global_position = f.global_position + jeu.normale * 0.05


func _creer_camera_bureau() -> void:
	camera_bureau = Camera3D.new()
	camera_bureau.near = 0.02
	add_child(camera_bureau)
	_appliquer_vue(0)
	camera_bureau.make_current()


func _appliquer_vue(i: int) -> void:
	vue_actuelle = i % VUES.size()
	var v: Array = VUES[vue_actuelle]
	var pos: Vector3 = v[0]
	var cible: Vector3 = v[1]
	camera_bureau.fov = v[2]
	camera_bureau.look_at_from_position(pos, cible, Vector3.UP)


func _demarrer_vr() -> bool:
	var xr := XRServer.find_interface("OpenXR")
	if xr == null or not xr.is_initialized():
		return false
	get_viewport().use_xr = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var origine := XROrigin3D.new()
	origine.position = Vector3(0.0, 0.0, 1.05)
	add_child(origine)
	var cam := XRCamera3D.new()
	cam.near = 0.02
	origine.add_child(cam)
	for cote in ["G", "D"]:
		var c := XRController3D.new()
		c.tracker = &"left_hand" if cote == "G" else &"right_hand"
		origine.add_child(c)
		c.add_child(_modele_manette())
		c.button_pressed.connect(_sur_bouton_vr.bind(cote, true))
		c.button_released.connect(_sur_bouton_vr.bind(cote, false))
		jeu.manettes[cote] = c
	return true


func _modele_manette() -> MeshInstance3D:
	var cap := CapsuleMesh.new()
	cap.radius = 0.02
	cap.height = 0.12
	var mi := MeshInstance3D.new()
	mi.mesh = cap
	mi.rotation_degrees = Vector3(-60, 0, 0)
	mi.material_override = _materiau(Color(0.1, 0.1, 0.12), 0.4, 0.5)
	return mi


func _sur_bouton_vr(nom: String, cote: String, appuye: bool) -> void:
	match nom:
		"trigger_click", "grip_click":
			jeu.vr_batte[cote] = appuye
		"ax_button":
			if cote == "D":
				jeu.vr_lanceur = appuye
			elif appuye:
				jeu.demarrer_partie()
		"by_button", "menu_button":
			if appuye:
				jeu.demarrer_partie()


func _captures() -> void:
	var dossier := ProjectSettings.globalize_path("res://captures_godot")
	DirAccess.make_dir_recursive_absolute(dossier)
	var ignore := FileAccess.open(dossier.path_join(".gdignore"), FileAccess.WRITE)
	if ignore:
		ignore.close()
	jeu.demo_capture()
	for k in 90:
		await get_tree().process_frame
	for i in VUES.size():
		_appliquer_vue(i)
		for k in 20:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png(dossier.path_join("vue_%d.png" % (i + 1)))
	get_tree().quit()
