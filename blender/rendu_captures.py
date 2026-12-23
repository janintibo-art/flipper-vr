import bpy
import math
import os
import sys
from mathutils import Vector

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import importlib
import generer_flipper as gf

SORTIE = os.path.join(gf.RACINE, "captures")
TABLE = gf
TEINTES_DEFAUT = {
    "vitre": ((1.0, 1.0, 1.0), 0.03),
    "rampe_acrylique": ((0.82, 0.92, 1.0), 0.06),
    "rampe_ambre": ((1.0, 0.78, 0.45), 0.06),
}

VUES = {
    "1_ensemble": ((-1.85, -2.45, 1.62), (0.0, 0.05, 1.02), 35),
    "2_joueur": ((0.0, -1.12, 1.63), (0.0, -0.02, 0.90), 26),
    "3_plateau": ((0.16, -0.62, 1.22), (-0.04, 0.12, 0.93), 24),
    "4_fronton": ((0.42, -0.62, 1.42), (0.0, 0.42, 1.27), 40),
    "5_sommet": ((0.75, -0.55, 2.05), (0.0, 0.45, 1.72), 32),
    "6_dessus": ((0.0, 0.02, 2.45), (0.0, 0.10, 0.95), 42),
    "7_haut": ((0.05, -0.32, 1.30), (0.0, 0.17, 0.92), 30),
    "8_canon": ((0.10, 0.12, 1.10), (0.01, 0.32, 0.98), 45),
}


def camera(nom, pos, cible, focale):
    c = bpy.data.cameras.new(nom)
    c.lens = focale
    c.clip_start = 0.02
    o = bpy.data.objects.new(nom, c)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    d = Vector(cible) - Vector(pos)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def lumiere(nom, type_, pos, energie, couleur=(1, 1, 1), taille=0.1, cible=None, forme="SQUARE", taille_y=None):
    l = bpy.data.lights.new(nom, type_)
    l.energy = energie
    l.color = couleur
    if type_ == "AREA":
        l.use_shadow = True
        l.shape = "RECTANGLE" if taille_y else forme
        l.size = taille
        if taille_y:
            l.size_y = taille_y
    elif type_ in ("POINT", "SPOT"):
        l.shadow_soft_size = taille
    o = bpy.data.objects.new(nom, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    if type_ == "AREA":
        o.visible_glossy = False
    if cible is not None:
        d = Vector(cible) - Vector(pos)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def transparent_cycles(nom, teinte, reflet):
    m = bpy.data.materials.get(nom)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*teinte, 1)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Roughness"].default_value = 0.01
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.12
    lp = nt.nodes.new("ShaderNodeLightPath")
    maths = nt.nodes.new("ShaderNodeMath")
    maths.operation = "MULTIPLY_ADD"
    maths.inputs[1].default_value = 0.9
    maths.inputs[2].default_value = reflet
    nt.links.new(lw.outputs["Fresnel"], maths.inputs[0])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(maths.outputs[0], sub.inputs[0])
    nt.links.new(lp.outputs["Is Shadow Ray"], sub.inputs[1])
    clamp = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(sub.outputs[0], clamp.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(clamp.outputs[0], mix.inputs[0])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(gloss.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])


def materiau_sol():
    m = bpy.data.materials.new("sol_beton")
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.018, 0.016, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.06, 0.05, 0.045, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    r2 = nt.nodes.new("ShaderNodeMapRange")
    r2.inputs["To Min"].default_value = 0.18
    r2.inputs["To Max"].default_value = 0.45
    nt.links.new(noise.outputs["Fac"], r2.inputs["Value"])
    nt.links.new(r2.outputs["Result"], b.inputs["Roughness"])
    return m


def decor_salle(nom_module):
    salle = importlib.import_module(nom_module)
    salle.construire_salle()
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.name.startswith("LUMIERE_TAVERNE_"):
            lumiere("L_" + o.name, "POINT", o.matrix_world.translation, 25, (1.0, 0.55, 0.2), taille=0.08)
        elif o.name.startswith("LUMIERE_SALLE_"):
            h = o.name.split("_")[-1]
            coul = tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
            lumiere("L_" + o.name, "POINT", o.matrix_world.translation, 30, coul, taille=0.1)
    w = bpy.data.worlds.new("monde")
    bpy.context.scene.world = w
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.006, 0.004, 0.003, 1)
    bg.inputs["Strength"].default_value = 1.0


def decor():
    if getattr(TABLE, "SALLE", None):
        decor_salle(TABLE.SALLE)
        return
    sol = bpy.data.meshes.new("sol")
    sol.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("SOL", sol)
    bpy.context.scene.collection.objects.link(o)
    sol.materials.append(materiau_sol())
    mur_m = bpy.data.materials.new("mur_brique")
    b = mur_m.node_tree.nodes.get("Principled BSDF")
    nt = mur_m.node_tree
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = (0.09, 0.03, 0.02, 1)
    brick.inputs["Color2"].default_value = (0.06, 0.02, 0.015, 1)
    brick.inputs["Mortar"].default_value = (0.02, 0.02, 0.02, 1)
    brick.inputs["Scale"].default_value = 4.0
    brick.inputs["Mortar Size"].default_value = 0.012
    coord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    for nom, verts in (("MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)]),
                       ("MUR_DROIT", [(2.2, -4, 0), (2.2, 4, 0), (2.2, 4, 3), (2.2, -4, 3)])):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(verts, [], [(0, 1, 2, 3)])
        mm = mur_m
        if nom == "MUR_DROIT":
            mm = mur_m.copy()
            mm.node_tree.nodes["Mapping"].inputs["Rotation"].default_value = (math.pi / 2, 0, math.pi / 2)
        me.materials.append(mm)
        ob = bpy.data.objects.new(nom, me)
        bpy.context.scene.collection.objects.link(ob)
    neon = bpy.data.materials.new("neon_cyan")
    b = neon.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Color"].default_value = (0.1, 0.7, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 12.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=2.4, location=(0.0, 1.58, 2.35), rotation=(0, math.pi / 2, 0))
    bpy.context.object.data.materials.append(neon)
    neon2 = bpy.data.materials.new("neon_magenta")
    b = neon2.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Color"].default_value = (1.0, 0.1, 0.5, 1)
    b.inputs["Emission Strength"].default_value = 10.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=2.0, location=(2.18, 0.2, 2.1), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(neon2)
    w = bpy.data.worlds.new("monde")
    bpy.context.scene.world = w
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.004, 0.004, 0.006, 1)
    bg.inputs["Strength"].default_value = 1.0


def eclairage():
    lumiere("PLAFONNIER", "AREA", (0.0, 0.75, 2.6), 160, (1.0, 0.78, 0.55), taille=0.9, taille_y=0.5, cible=(0, -0.1, 0))
    lumiere("CONTRE_JOUR", "AREA", (1.4, 1.3, 2.1), 90, (0.4, 0.6, 1.0), taille=0.8, cible=(0, 0.2, 1.0))
    lumiere("APPOINT", "AREA", (-2.2, -1.6, 1.6), 25, (1.0, 0.85, 0.7), taille=1.5, cible=(0, 0, 1.0))
    P = bpy.data.objects["PLATEAU"]
    bpy.context.view_layer.update()
    for nom, x, y, coul in getattr(TABLE, "LUMIERES", gf.LUMIERES):
        e = bpy.data.objects[nom]
        lumiere("L_" + nom, "POINT", e.matrix_world.translation, 0.9, coul, taille=0.01)
    for k in (1, 2):
        f = bpy.data.objects["FLASHER_%d" % k]
        coul = tuple(f.active_material.diffuse_color)[:3] if f.active_material else (1.0, 0.4, 0.2)
        lumiere("L_FLASH_%d" % k, "POINT", f.matrix_world.translation + Vector((0, 0, 0.05)), 0.6, coul, taille=0.01)
    bille = gf.mat("bille_chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.05)
    me = bpy.data.meshes.new("BILLE")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=gf.RAYON_BILLE)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bille)
    for k, (x, y) in enumerate(getattr(TABLE, "BILLES_RENDU", ((gf.PIVOT_G[0] + 0.05, 0.215), (0.02, 0.70), (-0.16, 0.50)))):
        o = bpy.data.objects.new("BILLE_%d" % k, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = P
        o.location = (x, y, gf.RAYON_BILLE)


def rendre(echantillons=64, largeur=1280, hauteur=720, vues=None):
    TABLE.construire()
    for o in bpy.data.objects:
        if o.name.startswith("COL_"):
            o.hide_render = True
    for nom, (teinte, reflet) in getattr(TABLE, "TEINTES_TRANSPARENTS", TEINTES_DEFAUT).items():
        transparent_cycles(nom, teinte, reflet)
    decor()
    eclairage()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x = largeur
    sc.render.resolution_y = hauteur
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"
    os.makedirs(SORTIE, exist_ok=True)
    open(os.path.join(SORTIE, ".gdignore"), "w").close()
    for nom, (pos, cible, focale) in {**VUES, **getattr(TABLE, "VUES", {})}.items():
        if vues and nom not in vues:
            continue
        cam = camera("CAM_" + nom, pos, cible, focale)
        for v in ("VITRE", "FRONTON_VITRE"):
            if v in bpy.data.objects:
                bpy.data.objects[v].hide_render = nom in getattr(TABLE, "SANS_VITRE", ())
        sc.camera = cam
        sc.render.filepath = os.path.join(SORTIE, nom + ".png")
        bpy.ops.render.render(write_still=True)
        print("Capture :", sc.render.filepath)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    n = int(args[0]) if args else 64
    if len(args) > 1 and args[1] != "stellar":
        TABLE = importlib.import_module("generer_" + args[1])
        SORTIE = os.path.join(gf.RACINE, "captures", args[1])
    rendre(echantillons=n, vues=args[2].split(",") if len(args) > 2 else None)
