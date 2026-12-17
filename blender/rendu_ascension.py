import bpy
import math
import os
import sys
from mathutils import Vector

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import generer_ascension as ga
import rendu_captures as rc

SORTIE = os.path.join(gf.RACINE, "captures", "ascension")


def decalage(s):
    return ga.monde(0, ga.yd(s), 0) - ga.monde(0, 0, 0)


def vue_joueur(s, focale=24, regard=(0.0, 1.4, 0.0)):
    d = decalage(s)
    pos = Vector((0.0, -1.12, 1.63)) + d
    cible = ga.monde(regard[0], ga.yd(s) + regard[1], regard[2])
    return pos, cible, focale


def ciel():
    w = bpy.data.worlds.new("ciel")
    bpy.context.scene.world = w
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        try:
            sky.sky_type = "NISHITA"
        except Exception:
            pass
    try:
        sky.sun_elevation = math.radians(14)
        sky.sun_rotation = math.radians(215)
    except Exception:
        pass
    nt.links.new(sky.outputs[0], bg.inputs[0])
    bg.inputs["Strength"].default_value = 0.35


def masquer_avant(s):
    for o in bpy.data.objects:
        if o.name.startswith("TRONCON_"):
            k = int(o.name.split("_")[1])
            cacher = k < s
            for c in [o] + list(o.children_recursive):
                c.hide_render = cacher or c.name.startswith("COL_")


def bille(s, x, y):
    me = bpy.data.meshes.get("BILLE_ME")
    if me is None:
        import bmesh
        me = bpy.data.meshes.new("BILLE_ME")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=ga.R)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        bm.free()
        me.materials.append(gf.mat("bille_chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.05))
    o = bpy.data.objects.new("BILLE_%d" % len(bpy.data.objects), me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = bpy.data.objects["PLATEAU"]
    o.location = (x, ga.yd(s) + y, ga.R)


def rendre(echantillons=24, largeur=1280, hauteur=720, filtre=None):
    ga.construire(decor="--sans-decor" not in sys.argv)
    for o in bpy.data.objects:
        if o.name.startswith("COL_"):
            o.hide_render = True
    ciel()
    soleil = rc.lumiere("SOLEIL", "SUN", (0, 0, 10), 3.2, (1.0, 0.82, 0.62))
    soleil.rotation_euler = (math.radians(66), 0, math.radians(215))
    soleil.data.angle = math.radians(1.5)
    for s in (0, 8, 15):
        bille(s, -0.07, 0.23)
    bille(8, 0.12, 1.6)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x = largeur
    sc.render.resolution_y = hauteur
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    os.makedirs(SORTIE, exist_ok=True)
    open(os.path.join(SORTIE, ".gdignore"), "w").close()
    vues = {
        "1_depart": (0, vue_joueur(0, 22, (0.0, 0.85, 0.0))),
        "2_au_loin": (0, (Vector((0.0, -1.12, 1.75)), ga.monde(0, 40, 2.0), 28)),
        "3_ensemble": (0, (ga.monde(-9.0, -6.0, 6.0), ga.monde(0, 30, 0), 26)),
        "4_remparts": (8, vue_joueur(8, 22, (0.0, 0.85, 0.0))),
        "5_douves": (6, vue_joueur(6, 22, (0.0, 0.85, 0.0))),
        "6_sommet": (15, vue_joueur(15, 22, (0.0, 1.0, 0.1))),
        "7_chateau": (11, (ga.monde(-7.0, ga.yd(11), 7.5), ga.monde(0, 101, 1.5), 30)),
        "8_moulin": (2, vue_joueur(2, 22, (0.0, 0.85, 0.0))),
    }
    for k in range(ga.N_ST):
        vues["d_%02d" % k] = (k, (ga.monde(0.0, ga.yd(k) + 0.72, 2.7), ga.monde(0.0, ga.yd(k) + 0.72, 0.0), 32))
    for nom, (s, (pos, cible, focale)) in vues.items():
        if filtre and nom not in filtre:
            continue
        masquer_avant(s)
        cam = rc.camera("CAM_" + nom, pos, cible, focale)
        cam.data.clip_end = 1000
        sc.camera = cam
        sc.render.filepath = os.path.join(SORTIE, nom + ".png")
        bpy.ops.render.render(write_still=True)
        print("Capture :", sc.render.filepath)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    n = int(args[0]) if args else 24
    rendre(echantillons=n, filtre=args[1].split(",") if len(args) > 1 else None)
