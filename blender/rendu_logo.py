import bpy
import math
import os
import sys
from mathutils import Vector

DOSSIER = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(DOSSIER)
SORTIE = os.path.join(RACINE, "captures", "logo_brut")
POLICE = os.path.join(RACINE, "assets", "polices", "InterDisplay-BlackItalic.otf")


def remise_a_zero():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def lier(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def principe(m):
    if m.node_tree is None:
        m.use_nodes = True
    return m.node_tree.nodes.get("Principled BSDF")


def mat_or():
    m = bpy.data.materials.new("or_logo")
    nt = m.node_tree
    b = principe(m)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.16
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1.0, 0.28, 0.05, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.86, 0.45, 1)
    e = ramp.color_ramp.elements.new(0.55)
    e.color = (1.0, 0.6, 0.18, 1)
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    return m


def mat_emission(nom, couleur, force):
    m = bpy.data.materials.new(nom)
    b = principe(m)
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Emission Color"].default_value = (*couleur, 1)
    b.inputs["Emission Strength"].default_value = force
    return m


def mat_planete():
    m = bpy.data.materials.new("planete")
    nt = m.node_tree
    b = principe(m)
    b.inputs["Roughness"].default_value = 0.6
    coord = nt.nodes.new("ShaderNodeTexCoord")
    bruit = nt.nodes.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 3.0
    bruit.inputs["Detail"].default_value = 6.0
    nt.links.new(coord.outputs["Object"], bruit.inputs["Vector"])
    onde = nt.nodes.new("ShaderNodeTexWave")
    onde.wave_type = "BANDS"
    onde.bands_direction = "Z"
    onde.inputs["Scale"].default_value = 2.2
    onde.inputs["Distortion"].default_value = 7.0
    onde.inputs["Detail"].default_value = 3.0
    nt.links.new(coord.outputs["Object"], onde.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[2].default_value = 0.0
    nt.links.new(onde.outputs["Fac"], mix.inputs[0])
    nt.links.new(bruit.outputs["Fac"], mix.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].color = (0.05, 0.01, 0.01, 1)
    els[1].color = (0.9, 0.5, 0.2, 1)
    e = els.new(0.45)
    e.color = (0.5, 0.12, 0.03, 1)
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.2
    lw_m = nt.nodes.new("ShaderNodeMath")
    lw_m.operation = "POWER"
    lw_m.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs["Facing"], lw_m.inputs[0])
    nt.links.new(lw_m.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.35, 0.6, 1)
    return m


def texte(nom, chaine, taille, loc, m, extrusion=0.10, biseau=0.025):
    c = bpy.data.curves.new(nom, "FONT")
    c.body = chaine
    if os.path.exists(POLICE):
        c.font = bpy.data.fonts.load(POLICE)
    c.size = taille
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.extrude = extrusion
    c.bevel_depth = biseau
    c.bevel_resolution = 4
    c.space_character = 1.05
    o = bpy.data.objects.new(nom, c)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(m)
    return lier(o)


def lumiere(nom, pos, energie, couleur, taille, cible=(0, 0, 0)):
    l = bpy.data.lights.new(nom, "AREA")
    l.energy = energie
    l.color = couleur
    l.size = taille
    o = lier(bpy.data.objects.new(nom, l))
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def planete(loc, rayon, anneau=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=rayon, location=loc)
    p = bpy.context.object
    bpy.ops.object.shade_smooth()
    p.data.materials.append(mat_planete())
    p.rotation_euler = (math.radians(8), math.radians(-18), 0)
    if anneau:
        bpy.ops.mesh.primitive_torus_add(major_radius=rayon * 1.75, minor_radius=rayon * 0.07, location=loc,
                                         major_segments=160, minor_segments=16)
        a = bpy.context.object
        a.scale = (1.0, 1.0, 0.12)
        a.rotation_euler = (math.radians(14), math.radians(-18), 0)
        bpy.ops.object.shade_smooth()
        a.data.materials.append(mat_emission("anneau", (1.0, 0.72, 0.35), 3.0))
    return p


def scene_commune(largeur, hauteur, echantillons):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = largeur
    sc.render.resolution_y = hauteur
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("monde")
    sc.world = w
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = -1.0
    ramp.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], ramp.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].color = (0.02, 0.0, 0.05, 1)
    els[1].color = (0.02, 0.04, 0.15, 1)
    e = els.new(0.5)
    e.color = (1.0, 0.45, 0.15, 1)
    e2 = els.new(0.42)
    e2.color = (0.25, 0.02, 0.2, 1)
    nt.links.new(ramp.outputs["Result"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.7
    blanc = mat_emission("softbox", (1.0, 0.95, 0.9), 6.0)
    for k, (z, rx) in enumerate(((5.0, -0.4), (-4.0, 0.5))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -6, z))
        pl = bpy.context.object
        pl.scale = (14, 2.0, 1)
        pl.rotation_euler = (math.pi / 2 + rx, 0, 0)
        pl.data.materials.append(blanc)
        pl.visible_camera = False


def camera(pos, cible, ortho=None, focale=50):
    c = bpy.data.cameras.new("cam")
    if ortho:
        c.type = "ORTHO"
        c.ortho_scale = ortho
    else:
        c.lens = focale
    o = lier(bpy.data.objects.new("cam", c))
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o


def rendre(chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    bpy.context.scene.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    print("Image :", chemin)


def logo(echantillons=96):
    remise_a_zero()
    scene_commune(2048, 1024, echantillons)
    o = mat_or()
    texte("STELLAR", "STELLAR", 1.05, (0, 0, 0.55), o)
    texte("FORGE", "FORGE", 1.45, (0.25, 0, -0.62), o)
    contour = mat_emission("contour", (0.75, 0.02, 0.4), 1.2)
    t1 = texte("STELLAR_HALO", "STELLAR", 1.05, (0.02, 0.09, 0.53), contour, extrusion=0.02, biseau=0.06)
    t2 = texte("FORGE_HALO", "FORGE", 1.45, (0.27, 0.09, -0.64), contour, extrusion=0.02, biseau=0.06)
    planete((1.1, 2.5, 0.15), 1.55)
    lumiere("cle", (-3, -5, 4), 500, (1.0, 0.9, 0.8), 4)
    lumiere("bord", (4, 2, 3), 500, (0.4, 0.6, 1.0), 3)
    lumiere("bas", (0, -4, -3), 200, (1.0, 0.3, 0.6), 4)
    camera((0, -12, 0), (0.15, 0, 0), ortho=8.4)
    rendre(os.path.join(SORTIE, "logo.png"))


def icone(echantillons=128):
    remise_a_zero()
    scene_commune(1024, 1024, echantillons)
    planete((0.35, 1.2, 0.45), 1.15)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.72, location=(-0.45, -0.6, -0.55))
    b = bpy.context.object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("chrome")
    p = principe(m)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["Base Color"].default_value = (0.95, 0.95, 0.97, 1)
    b.data.materials.append(m)
    lumiere("cle", (-3, -5, 4), 400, (1.0, 0.9, 0.8), 3)
    lumiere("bord", (4, 2, 3), 400, (0.4, 0.6, 1.0), 3)
    lumiere("bas", (2, -4, -3), 150, (1.0, 0.3, 0.6), 4)
    camera((0, -12, 0), (0, 0, 0), ortho=4.4)
    rendre(os.path.join(SORTIE, "icone.png"))


if __name__ == "__main__":
    logo()
    icone()
