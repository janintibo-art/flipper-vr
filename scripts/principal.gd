extends Node3D

const TABLES := preload("res://scripts/tables.gd")
const SCRIPT_SONS := preload("res://scripts/sons.gd")
const SCRIPT_MENU := preload("res://scripts/menu.gd")
const SCRIPT_AUTOTEST := preload("res://scripts/autotest.gd")
const CENTRE_ORBITE := Vector3(0.0, 1.0, -0.05)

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
var env: Environment
var spot: SpotLight3D
var sonde: ReflectionProbe
var menu
var menu_ouvert := true
var transition_camera := 1.0
var temps := 0.0
var vr_ecran_menu: MeshInstance3D
var vr_viewport: SubViewport
var vr_laser: MeshInstance3D
var vr_main_menu: XRController3D
var vr_dernier_point := Vector2.ZERO
var index_table := 0
var vitres_visibles := true
var lumieres_table: Array[Node] = []
var manettes_vr := {}
var salle_defaut: Node3D
var salle_table: Node3D
var lanternes: Array[OmniLight3D] = []
var origine_vr: XROrigin3D
var position_vr := -1
var lumiere := 0.45
var decalage := Vector3.ZERO
var hauteur_origine := 0.0
var soleil: DirectionalLight3D
var ciel: Sky


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mode_mobile = RenderingServer.get_current_rendering_method() != "forward_plus"
	_creer_actions()
	_creer_environnement()
	_creer_salle()
	sons = SCRIPT_SONS.new()
	sons.name = "Sons"
	add_child(sons)
	index_table = _table_demandee()
	_charger_table(index_table)
	mode_vr = _demarrer_vr()
	if mode_vr:
		get_tree().create_timer(1.5).timeout.connect(_figer_sonde)
	else:
		_creer_camera_bureau()
	_creer_menu()
	sons.demarrer_musique()
	if "--capture" in OS.get_cmdline_user_args():
		_fermer_menu()
		transition_camera = 1.0
		_captures()
	elif "--autotest" in OS.get_cmdline_user_args():
		_fermer_menu()
		var auto := SCRIPT_AUTOTEST.new()
		auto.name = "Autotest"
		auto.principal = self
		add_child(auto)


func _table_demandee() -> int:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--table="):
			return TABLES.index_de(arg.trim_prefix("--table="))
	var cfg := ConfigFile.new()
	if cfg.load("user://options.cfg") == OK:
		var i := int(cfg.get_value("options", "table", 0))
		if TABLES.disponible(i):
			return i
	return 0


func _charger_table(i: int) -> void:
	if not TABLES.disponible(i):
		i = 0
	index_table = i
	var info: Dictionary = TABLES.LISTE[i]
	for n in [table, jeu, ecran]:
		if n != null and is_instance_valid(n):
			remove_child(n)
			n.queue_free()
	for l in lumieres_table:
		if is_instance_valid(l):
			l.queue_free()
	lumieres_table.clear()
	sons.charger_theme(String(info["sons"]))
	_appliquer_salle(String(info.get("salle", "")))
	_appliquer_exterieur(bool(info.get("exterieur", false)))
	decalage = Vector3.ZERO
	var scene := load(String(info["modele"])) as PackedScene
	table = scene.instantiate()
	add_child(table)
	jeu = load(String(info["regles"])).new()
	jeu.name = "Jeu"
	jeu.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(jeu)
	jeu.manettes = manettes_vr
	jeu.preparer(table, mode_mobile, sons)
	jeu.entrees_actives = not menu_ouvert
	ecran = load(String(info["ecran"])).new()
	ecran.name = "EcranDMD"
	ecran.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(ecran)
	ecran.preparer(table, jeu)
	_creer_lumieres_plateau()
	_regler_vitres()
	_appliquer_lumiere()
	if sonde:
		sonde.update_mode = ReflectionProbe.UPDATE_ALWAYS
		if mode_vr:
			get_tree().create_timer(1.5).timeout.connect(_figer_sonde)
		get_tree().create_timer(0.5).timeout.connect(func() -> void: sonde.update_mode = ReflectionProbe.UPDATE_ONCE)


func _appliquer_salle(chemin: String) -> void:
	if salle_table != null and is_instance_valid(salle_table):
		salle_table.queue_free()
	salle_table = null
	lanternes.clear()
	salle_defaut.visible = chemin == ""
	if chemin == "" or not ResourceLoader.exists(chemin):
		salle_defaut.visible = true
		return
	salle_table = (load(chemin) as PackedScene).instantiate() as Node3D
	add_child(salle_table)
	var n := 0
	var reperes := salle_table.find_children("LUMIERE_TAVERNE_*", "Node3D", true, false)
	reperes.append_array(salle_table.find_children("LUMIERE_SALLE_*", "Node3D", true, false))
	for m in reperes:
		if mode_mobile and n >= 2:
			break
		var l := OmniLight3D.new()
		l.light_color = _couleur_nom(String(m.name), Color(1.0, 0.6, 0.25))
		l.light_energy = 2.2
		l.omni_range = 4.5
		l.shadow_enabled = false
		salle_table.add_child(l)
		l.global_position = (m as Node3D).global_position
		lanternes.append(l)
		n += 1


func _appliquer_exterieur(actif: bool) -> void:
	if actif:
		salle_defaut.visible = false
		if ciel == null:
			var m := ProceduralSkyMaterial.new()
			m.sky_top_color = Color(0.18, 0.28, 0.55)
			m.sky_horizon_color = Color(0.95, 0.62, 0.38)
			m.ground_horizon_color = Color(0.55, 0.42, 0.32)
			m.ground_bottom_color = Color(0.08, 0.07, 0.06)
			m.sun_angle_max = 8.0
			m.sun_curve = 0.08
			ciel = Sky.new()
			ciel.sky_material = m
			ciel.process_mode = Sky.PROCESS_MODE_QUALITY if not mode_mobile else Sky.PROCESS_MODE_AUTOMATIC
		env.background_mode = Environment.BG_SKY
		env.sky = ciel
		env.ambient_light_color = Color(0.55, 0.52, 0.58)
		env.ambient_light_energy = 0.55
		if soleil == null:
			soleil = DirectionalLight3D.new()
			soleil.light_color = Color(1.0, 0.78, 0.55)
			soleil.rotation_degrees = Vector3(-24.0, -35.0, 0.0)
			soleil.shadow_enabled = not mode_mobile
			soleil.directional_shadow_max_distance = 12.0
			soleil.light_specular = 0.3
			add_child(soleil)
		soleil.visible = true
		soleil.light_energy = 1.1
	else:
		env.background_mode = Environment.BG_COLOR
		env.ambient_light_color = Color(0.45, 0.38, 0.40)
		env.ambient_light_energy = 0.45
		if soleil:
			soleil.visible = false


func _couleur_nom(nom: String, defaut: Color) -> Color:
	var h := nom.get_slice("_", nom.get_slice_count("_") - 1)
	if h.length() == 6 and h.is_valid_hex_number():
		return Color.html(h)
	return defaut


func _sur_table_choisie(i: int) -> void:
	if i != index_table and TABLES.disponible(i):
		_charger_table(i)


func _sur_changer_table() -> void:
	get_tree().paused = false
	_charger_table(index_table)
	_ouvrir_menu("principal")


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
	_ajouter_action("vitre", [KEY_G], [])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("quitter"):
		_basculer_pause()
	elif menu_ouvert:
		return
	elif event.is_action_pressed("depart"):
		jeu.demarrer_partie()
	elif event.is_action_pressed("vitre"):
		vitres_visibles = not vitres_visibles
		_regler_vitres()
	elif event.is_action_pressed("vue") and camera_bureau:
		_appliquer_vue(vue_actuelle + 1)


func _creer_menu() -> void:
	menu = SCRIPT_MENU.new()
	menu.jouer.connect(_sur_jouer)
	menu.reprendre.connect(_fermer_menu)
	menu.recommencer.connect(_sur_recommencer)
	menu.quitter.connect(func() -> void: get_tree().quit())
	menu.options_changees.connect(_appliquer_options)
	menu.table_choisie.connect(_sur_table_choisie)
	menu.changer_table.connect(_sur_changer_table)
	menu.index_table = index_table
	if mode_vr:
		_creer_menu_vr()
	else:
		var calque := CanvasLayer.new()
		calque.layer = 10
		add_child(calque)
		calque.add_child(menu)
	_appliquer_options(menu.options)
	_ouvrir_menu("principal")


func _ouvrir_menu(mode_menu: String) -> void:
	menu_ouvert = true
	jeu.entrees_actives = false
	menu.afficher(mode_menu)
	if vr_ecran_menu:
		vr_ecran_menu.visible = true
		vr_laser.visible = true
	if mode_menu == "pause":
		get_tree().paused = true


func _fermer_menu() -> void:
	menu_ouvert = false
	menu.visible = false
	get_tree().paused = false
	jeu.entrees_actives = true
	if vr_ecran_menu:
		vr_ecran_menu.visible = false
		vr_laser.visible = false
	if camera_bureau:
		transition_camera = 0.0


func _sur_jouer() -> void:
	_fermer_menu()
	jeu.demarrer_partie()


func _sur_recommencer() -> void:
	_fermer_menu()
	jeu.en_jeu = false
	jeu.fin_partie_bloquee = 0.0
	jeu.demarrer_partie()


func _basculer_pause() -> void:
	if not menu_ouvert:
		_ouvrir_menu("pause")
	elif menu.en_options():
		menu.afficher(menu.mode)
	elif menu.mode == "pause":
		_fermer_menu()


func _appliquer_options(options: Dictionary) -> void:
	sons.regler_volumes(float(options["musique"]), float(options["effets"]))
	var haute := int(options["qualite"]) == 1 and not mode_mobile
	if env:
		env.ssao_enabled = haute
		env.ssr_enabled = false
		env.ssil_enabled = haute and not mode_vr
	if spot:
		spot.shadow_enabled = haute
	if mode_vr:
		get_viewport().msaa_3d = Viewport.MSAA_2X
	else:
		get_viewport().msaa_3d = Viewport.MSAA_4X if haute else Viewport.MSAA_2X
	lumiere = float(options.get("lumiere", 0.45))
	_appliquer_lumiere()
	if origine_vr:
		var assis := int(options.get("position_vr", 0)) == 1
		hauteur_origine = (0.40 if assis else 0.0) - float(options.get("hauteur_vr", 0.0))
		origine_vr.position.y = hauteur_origine + decalage.y
		if position_vr != int(assis):
			if position_vr != -1:
				XRServer.center_on_hmd(XRServer.RESET_BUT_KEEP_TILT, true)
			position_vr = int(assis)


func _figer_sonde() -> void:
	if sonde and mode_vr:
		sonde.update_mode = ReflectionProbe.UPDATE_ONCE


func _appliquer_lumiere() -> void:
	if spot:
		spot.light_energy = 5.0 * lumiere
	for l in lumieres_table:
		if is_instance_valid(l):
			(l as Light3D).light_energy = float(l.get_meta("energie", 0.3)) * lumiere
	if table == null or not is_instance_valid(table):
		return
	if jeu:
		jeu.lumiere = lumiere
	var teinte := clampf(0.55 + (lumiere - 0.15) / 0.3 * 0.45, 0.55, 1.0) * float(TABLES.LISTE[index_table].get("teinte", 1.0))
	for mi in table.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mi as MeshInstance3D).mesh
		if mesh == null:
			continue
		for k in mesh.get_surface_count():
			var m := (mi as MeshInstance3D).get_active_material(k) as BaseMaterial3D
			if m == null:
				continue
			if String(mi.name).begins_with("ECRAN") or m.resource_name.begins_with("ECRAN"):
				continue
			if not m.has_meta("albedo_base"):
				m.set_meta("albedo_base", m.albedo_color)
			var ab: Color = m.get_meta("albedo_base")
			m.albedo_color = Color(ab.r * teinte, ab.g * teinte, ab.b * teinte, ab.a)
			if not m.emission_enabled:
				continue
			if not m.has_meta("emission_base"):
				m.set_meta("emission_base", m.emission_energy_multiplier)
			m.emission_energy_multiplier = float(m.get_meta("emission_base")) * lumiere


func _process(delta: float) -> void:
	temps += delta
	_suivre_table()
	for k in lanternes.size():
		var f := 0.88 + 0.07 * sin(temps * 7.3 + k * 1.7) + 0.05 * sin(temps * 13.1 + k * 0.9)
		lanternes[k].light_energy = 2.2 * f
	if camera_bureau and menu_ouvert and menu.mode == "principal":
		var a := temps * 0.12
		var pos := CENTRE_ORBITE + decalage + Vector3(sin(a) * 2.3, 0.55 + sin(temps * 0.21) * 0.15, cos(a) * 2.3)
		camera_bureau.fov = 40.0
		camera_bureau.look_at_from_position(pos, CENTRE_ORBITE + decalage + Vector3(0.35, 0.05, 0.0), Vector3.UP)
	elif camera_bureau and transition_camera < 1.0:
		transition_camera = minf(1.0, transition_camera + delta * 1.2)
		var v: Array = VUES[vue_actuelle]
		var cible_pos: Vector3 = v[0] + decalage
		var cible_vise: Vector3 = v[1] + decalage
		var t := smoothstep(0.0, 1.0, transition_camera)
		var depart := camera_bureau.global_position
		camera_bureau.global_position = depart.lerp(cible_pos, t)
		camera_bureau.look_at(cible_vise, Vector3.UP)
		camera_bureau.fov = lerpf(camera_bureau.fov, v[2], t)
	if vr_ecran_menu and vr_ecran_menu.visible:
		_maj_laser_vr()


func _suivre_table() -> void:
	var d := Vector3.ZERO
	if jeu != null and is_instance_valid(jeu):
		d = jeu.decalage_vue()
	if d.is_equal_approx(decalage):
		return
	var delta_d := d - decalage
	decalage = d
	if origine_vr:
		origine_vr.position = Vector3(0.0, hauteur_origine, 1.05) + d
	if camera_bureau and transition_camera >= 1.0 and not (menu_ouvert and menu.mode == "principal"):
		camera_bureau.global_position += delta_d
	if spot:
		spot.position = Vector3(0, 2.6, -0.75) + d
	if vr_ecran_menu:
		vr_ecran_menu.position = Vector3(0.0, 1.55, 0.25) + d
	if soleil:
		soleil.position = d


func _creer_menu_vr() -> void:
	vr_viewport = SubViewport.new()
	vr_viewport.size = Vector2i(1600, 1000)
	vr_viewport.transparent_bg = true
	vr_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vr_viewport.gui_embed_subwindows = true
	vr_viewport.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(vr_viewport)
	vr_viewport.add_child(menu)
	var quad := QuadMesh.new()
	quad.size = Vector2(1.2, 0.75)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_texture = vr_viewport.get_texture()
	vr_ecran_menu = MeshInstance3D.new()
	vr_ecran_menu.mesh = quad
	vr_ecran_menu.material_override = m
	vr_ecran_menu.position = Vector3(0.0, 1.55, 0.25)
	vr_ecran_menu.rotation_degrees = Vector3(-8.0, 0.0, 0.0)
	add_child(vr_ecran_menu)
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.002
	cyl.bottom_radius = 0.002
	cyl.height = 1.0
	var ml := StandardMaterial3D.new()
	ml.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ml.albedo_color = Color(1.0, 0.5, 0.15)
	vr_laser = MeshInstance3D.new()
	vr_laser.mesh = cyl
	vr_laser.material_override = ml
	add_child(vr_laser)


func _maj_laser_vr() -> void:
	if vr_main_menu == null:
		return
	var origine := vr_main_menu.global_position
	var direction := -vr_main_menu.global_transform.basis.z
	var plan_t := vr_ecran_menu.global_transform
	var normale_plan := plan_t.basis.z.normalized()
	var denom := direction.dot(normale_plan)
	var longueur := 2.0
	if absf(denom) > 0.0001:
		var d := (plan_t.origin - origine).dot(normale_plan) / denom
		if d > 0.0:
			longueur = d
			var local := plan_t.affine_inverse() * (origine + direction * d)
			var uv := Vector2(local.x / 1.2 + 0.5, 0.5 - local.y / 0.75)
			if uv.x >= 0.0 and uv.x <= 1.0 and uv.y >= 0.0 and uv.y <= 1.0:
				vr_dernier_point = uv * Vector2(vr_viewport.size)
				var ev := InputEventMouseMotion.new()
				ev.position = vr_dernier_point
				ev.global_position = vr_dernier_point
				vr_viewport.push_input(ev)
	var milieu := origine + direction * longueur * 0.5
	var axe_y := direction.normalized()
	var axe_x := axe_y.cross(Vector3.UP)
	if axe_x.length() < 0.01:
		axe_x = axe_y.cross(Vector3.RIGHT)
	axe_x = axe_x.normalized()
	var axe_z := axe_x.cross(axe_y)
	vr_laser.global_transform = Transform3D(Basis(axe_x, axe_y * longueur, axe_z), milieu)


func _clic_vr(appuye: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = appuye
	ev.position = vr_dernier_point
	ev.global_position = vr_dernier_point
	vr_viewport.push_input(ev)


func _creer_environnement() -> void:
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.008, 0.008, 0.012)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.45, 0.38, 0.40)
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.0
	env.glow_enabled = true
	env.glow_intensity = 0.2
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.3
	if not mode_mobile:
		env.ssao_enabled = true
		env.ssao_radius = 0.25
		env.ssao_intensity = 1.6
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
	salle_defaut.add_child(mi)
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
	salle_defaut.add_child(l)


func _creer_salle() -> void:
	salle_defaut = Node3D.new()
	salle_defaut.name = "SalleDefaut"
	add_child(salle_defaut)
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
	spot = SpotLight3D.new()
	spot.position = Vector3(0, 2.6, -0.75)
	spot.rotation_degrees = Vector3(-90, 0, 0)
	spot.spot_range = 4.0
	spot.spot_angle = 48.0
	spot.light_energy = 6.0
	spot.light_color = Color(1.0, 0.8, 0.6)
	spot.light_specular = 0.0
	spot.shadow_enabled = not mode_mobile
	add_child(spot)
	var contre := OmniLight3D.new()
	contre.position = Vector3(1.4, 2.1, -1.3)
	contre.light_color = Color(0.45, 0.6, 1.0)
	contre.light_energy = 1.8
	contre.omni_range = 4.0
	salle_defaut.add_child(contre)
	var appoint := OmniLight3D.new()
	appoint.position = Vector3(-2.2, 1.6, 1.6)
	appoint.light_color = Color(1.0, 0.85, 0.7)
	appoint.light_energy = 1.6
	appoint.omni_range = 6.0
	salle_defaut.add_child(appoint)
	if not mode_mobile:
		sonde = ReflectionProbe.new()
		sonde.position = Vector3(0, 1.4, -0.1)
		sonde.size = Vector3(4.4, 2.9, 3.2)
		sonde.box_projection = true
		sonde.update_mode = ReflectionProbe.UPDATE_ONCE
		add_child(sonde)


func _regler_vitres() -> void:
	if table == null:
		return
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.85, 0.9, 0.95, 0.03)
	m.roughness = 0.05
	m.metallic_specular = 0.06
	for nom in ["VITRE", "FRONTON_VITRE"]:
		var v := table.find_child(nom, true, false) as MeshInstance3D
		if v:
			v.material_override = m
			v.visible = vitres_visibles or nom != "VITRE"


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
		l.light_color = _couleur_nom(String(m.name), couleurs.get(String(m.name), Color(1.0, 0.82, 0.6)))
		l.set_meta("energie", 0.35)
		l.light_energy = 0.35 * lumiere
		l.omni_range = 0.15
		l.omni_attenuation = 1.6
		l.light_specular = 0.2
		add_child(l)
		lumieres_table.append(l)
		l.global_position = (m as Node3D).global_position + jeu.normale * 0.02
		n += 1
	for k in range(1, 5):
		var f := table.find_child("FLASHER_%d" % k, true, false) as Node3D
		if f == null:
			continue
		var l := OmniLight3D.new()
		var mf: StandardMaterial3D = null
		if f is MeshInstance3D:
			mf = (f as MeshInstance3D).get_active_material(0) as StandardMaterial3D
		l.light_color = mf.emission if mf else Color(1.0, 0.4, 0.2)
		l.set_meta("energie", 0.4)
		l.light_energy = 0.4 * lumiere
		l.omni_range = 0.18
		l.light_specular = 0.2
		add_child(l)
		lumieres_table.append(l)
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
	var pos: Vector3 = v[0] + decalage
	var cible: Vector3 = v[1] + decalage
	camera_bureau.fov = v[2]
	camera_bureau.look_at_from_position(pos, cible, Vector3.UP)


func _demarrer_vr() -> bool:
	var xr := XRServer.find_interface("OpenXR")
	if xr == null or not xr.is_initialized():
		return false
	get_viewport().use_xr = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var origine := XROrigin3D.new()
	origine.process_mode = Node.PROCESS_MODE_ALWAYS
	origine.position = Vector3(0.0, 0.0, 1.05)
	add_child(origine)
	origine_vr = origine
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
		manettes_vr[cote] = c
		if cote == "D":
			vr_main_menu = c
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
	if menu_ouvert:
		if nom == "trigger_click" and cote == "D":
			_clic_vr(appuye)
		elif nom == "menu_button" and appuye:
			_basculer_pause()
		return
	if nom == "menu_button" and appuye:
		_basculer_pause()
		return
	match nom:
		"trigger_click", "grip_click":
			jeu.vr_batte[cote] = appuye
		"ax_button", "by_button", "primary_click", "thumbstick_click":
			if cote == "D":
				jeu.vr_lanceur = appuye
			elif appuye:
				jeu.demarrer_partie()


func _captures() -> void:
	var dossier := ProjectSettings.globalize_path("res://captures_godot").path_join(String(TABLES.LISTE[index_table]["id"]))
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
