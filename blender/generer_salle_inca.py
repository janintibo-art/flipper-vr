import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import decor_cyber as dc
import decor_inca as di
import atlas_inca as ai
from generer_flipper import mat, vide, boite, cylindre, sphere, objet_bm, fbm, sauver_image, texte

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_inca.glb")
LUMIERES = [
    ((-1.2, 0.8, 2.3), "FF9040"),
    ((0.9, 0.6, 2.3), "FFB060"),
    ((1.6, -0.8, 2.25), "FF8030"),
    ((-0.3, -1.4, 2.35), "FFD0A0"),
]


def texture_pierres(nom, graine, teinte=(0.50, 0.46, 0.40), n=180):
    S = 1024
    rng = np.random.default_rng(graine)
    pts = rng.uniform(0, S, (n, 2))
    pts[:, 1] = (pts[:, 1] * 0.8 + (np.arange(n) % 7) * S / 7 * 0.2) % S
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d1 = np.full((S, S), 1e9, np.float32)
    d2 = np.full((S, S), 1e9, np.float32)
    idx = np.zeros((S, S), np.int32)
    for k, (px, py) in enumerate(pts):
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                d = np.sqrt((xx - px - ox) ** 2 * 0.55 + (yy - py - oy) ** 2)
                plus = d < d1
                d2 = np.where(plus, d1, np.minimum(d2, d))
                idx = np.where(plus, k, idx)
                d1 = np.minimum(d1, d)
    joint = np.clip((d2 - d1) / 4.0, 0, 1)
    var = rng.uniform(0.8, 1.15, n)[idx]
    bord = np.clip((d2 - d1) / 25.0, 0, 1)
    n2 = fbm(S, S, 20, graine + 5, 4)
    v = (0.75 + 0.25 * bord) * var * (0.85 + 0.3 * n2) * (0.25 + 0.75 * joint)
    img = np.stack([v * teinte[0], v * teinte[1], v * teinte[2]], -1)
    return sauver_image(nom, img.astype(np.float32))


def texture_sol():
    S = 1024
    n = fbm(S, S, 40, 901, 4)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    joint = ((np.abs((xx * 4) % 1.0 - 0.5) > 0.485) | (np.abs((yy * 4 + np.floor(xx * 4) * 0.5) % 1.0 - 0.5) > 0.485)).astype(np.float32)
    v = 0.42 + 0.12 * n
    img = np.stack([v * 0.75, v * 0.45, v * 0.30], -1) * (1 - joint * 0.5)[..., None]
    return sauver_image("inca_sol", img.astype(np.float32))


def texture_panorama():
    W, H = 2048, 1024
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    ai.degrade(d, 0, 0, W, H * 0.8, (60, 120, 200), (250, 200, 150))
    ai.soleil(d, W * 0.78, H * 0.22, 60, 16, (255, 220, 120), (240, 170, 60), False)
    ai.montagnes(d, W, int(H * 0.62), 41, ((150, 160, 175), (115, 130, 140)))
    ai.machu_picchu(d, H, W * 0.42, H * 1.0, 1.0)
    ai.montagnes(d, W, int(H * 1.02), 43, ((60, 95, 60),))
    for k in range(9):
        y = H * (0.12 + (k % 4) * 0.06)
        x = (k * 397) % W
        d.ellipse([x, y, x + 220, y + 50], fill=(255, 250, 245))
    ai.condor(d, W * 0.25, H * 0.25, 220)
    return sauver_image("inca_panorama", np.asarray(img).astype(np.float32) / 255.0)


def texture_tissu():
    W, H = 512, 1024
    img = Image.new("RGB", (W, H), (150, 30, 30))
    d = ImageDraw.Draw(img)
    couleurs = [((150, 30, 30), (255, 200, 60), (245, 232, 205)), ((30, 120, 110), (255, 160, 40), (245, 232, 205)),
                ((200, 90, 20), (40, 40, 90), (245, 232, 205)), ((90, 20, 60), (255, 200, 60), (40, 170, 160))]
    y = 0
    k = 0
    while y < H:
        h = 60 if k % 3 else 110
        c = couleurs[k % 4]
        if k % 3:
            d.rectangle([0, y, W, y + h], fill=c[0])
            for j in range(0, W, 40):
                d.rectangle([j + 10, y + 20, j + 30, y + h - 20], fill=c[1])
        else:
            ai.bande_andine(d, 0, y, W, h, c[0], c[1], c[2], pas=90)
        y += h
        k += 1
    return sauver_image("inca_tissu", np.asarray(img).astype(np.float32) / 255.0)


def plan(nom, coins, uvs, m, parent):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(c) for c in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, uvs):
        l[lay].uv = uv
    return objet_bm(nom, bm, m, parent)


def materiaux():
    return {
        "sol": mat("inca_sol", rugo=0.6, image=texture_sol()),
        "mur": mat("inca_mur", rugo=0.85, image=texture_pierres("inca_pierres", 3)),
        "panorama": mat("inca_panorama", rugo=0.9, image=texture_panorama(), image_emission=True, force=1.4),
        "tissu": mat("inca_tissu", rugo=0.9, image=texture_tissu(), image_emission=True, force=0.12),
        "bois": mat("inca_bois", (0.10, 0.05, 0.025), rugo=0.6),
        "plafond": mat("inca_plafond", (0.07, 0.045, 0.025), rugo=0.8),
        "affiche": mat("inca_affiches", rugo=0.4, image=ai.texture_atlas(), image_emission=True, force=0.4),
        "pierre": mat("pierre_andesite", (0.15, 0.14, 0.12), rugo=0.85),
        "pierre_claire": mat("pierre_granit", (0.24, 0.22, 0.19), rugo=0.8),
        "pierre_sombre": mat("pierre_sombre", (0.13, 0.12, 0.10), rugo=0.9),
        "ombre": mat("ombre_porte", (0.01, 0.008, 0.006), rugo=0.95),
        "chaume": mat("chaume", (0.42, 0.30, 0.12), rugo=0.95),
        "herbe": mat("herbe_terrasse", (0.10, 0.30, 0.06), rugo=0.9),
        "laine": mat("laine_lama", (0.80, 0.72, 0.60), rugo=0.95),
        "laine_rouge": mat("laine_rouge", (0.7, 0.05, 0.04), rugo=0.9),
        "tissu_uni": mat("tissu_andin", (0.55, 0.08, 0.05), rugo=0.85),
        "plume": mat("plumes_condor", (0.02, 0.018, 0.02), rugo=0.6),
        "plume_blanche": mat("plumes_blanches", (0.85, 0.83, 0.8), rugo=0.7),
        "peau_condor": mat("peau_condor", (0.45, 0.12, 0.10), rugo=0.6),
        "corne": mat("corne_ivoire", (0.9, 0.85, 0.7), rugo=0.35),
        "yeux_or": mat("yeux_or", (1.0, 0.8, 0.1), rugo=0.1, emission=(1.0, 0.7, 0.05), force=4.0),
        "turquoise": mat("turquoise", (0.05, 0.55, 0.5), rugo=0.25, emission=(0.05, 0.5, 0.45), force=0.4),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "or_sombre": mat("or_patine", (0.75, 0.45, 0.12), metal=1.0, rugo=0.35),
        "terre_cuite": mat("terre_cuite", (0.45, 0.14, 0.05), rugo=0.7),
        "lanterne": mat("lanterne_andine", (1.0, 0.55, 0.2), rugo=0.6, emission=(1.0, 0.5, 0.15), force=4.0),
        "enseigne": mat("enseigne_or", (1.0, 0.7, 0.2), metal=0.6, rugo=0.25, emission=(1.0, 0.55, 0.1), force=3.0),
        "montagne": mat("montagne_verte", (0.02, 0.055, 0.02), rugo=0.85),
        "carbone": mat("bois_noirci", (0.03, 0.02, 0.015), rugo=0.5),
    }


def niche(nom, x, y, z, w, h, prof, M, parent, rot=0.0):
    g = vide(nom, (x, y, z), parent)
    g.rotation_euler = (0, 0, rot)
    di.trapeze(nom + "_FOND", 0.0, 0.0, w, w * 0.72, h, prof, 0.01, M["ombre"], g)
    di.trapeze(nom + "_LINTEAU", 0.0, h, w * 0.9, w * 0.9, 0.06, -0.005, 0.03, M["pierre_claire"], g)
    return g


def vase(nom, pos, h, M, parent):
    g = vide(nom, pos, parent)
    profil = [(0.0, 0.0), (0.35, 0.02), (0.5, 0.3), (0.45, 0.6), (0.2, 0.8), (0.16, 0.95), (0.22, 1.0)]
    bm = bmesh.new()
    n = 24
    rangs = []
    for r, z in profil:
        rangs.append([bm.verts.new((math.cos(2 * math.pi * k / n) * r * h * 0.5, math.sin(2 * math.pi * k / n) * r * h * 0.5, z * h)) for k in range(n)])
    for j in range(len(rangs) - 1):
        for k in range(n):
            kk = (k + 1) % n
            bm.faces.new((rangs[j][k], rangs[j][kk], rangs[j + 1][kk], rangs[j + 1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm(nom + "_CORPS", bm, M["terre_cuite"], g, lisse=60)
    gf.tore(nom + "_BANDE", h * 0.245, h * 0.02, (0, 0, h * 0.45), M["or_sombre"], g, seg=24, seg2=6)
    return g


def lanterne(nom, pos, M, parent):
    g = vide(nom, pos, parent)
    cylindre(nom + "_FIL", 0.006, 0.5, (0, 0, 0.12), M["carbone"], g, segments=8)
    cylindre(nom + "_CORPS", 0.09, 0.16, (0, 0, -0.05), M["lanterne"], g, segments=6, r2=0.11)
    cylindre(nom + "_CHAPEAU", 0.12, 0.05, (0, 0, 0.11), M["or_sombre"], g, segments=6, r2=0.03)
    for k in range(6):
        a = 2 * math.pi * k / 6
        cylindre("%s_MONTANT_%d" % (nom, k), 0.006, 0.17, (math.cos(a) * 0.1, math.sin(a) * 0.1, -0.055), M["or_sombre"], g, segments=6)
    return g


def construire_salle(parent=None):
    M = materiaux()
    racine = vide("SALLE_INCA", (0, 0, 0), parent)
    plan("INCA_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (4, 0), (4, 4), (0, 4)], M["sol"], racine)
    fen_x0, fen_x1, fen_z0, fen_z1 = -0.55, 0.95, 0.95, 2.35
    for nom, coins, uvs in (
        ("INCA_MUR_FOND_G", [(-4, 1.6, 0), (fen_x0 - 0.12, 1.6, 0), (fen_x0 - 0.12, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (1.3, 0), (1.3, 1), (0, 1)]),
        ("INCA_MUR_FOND_D", [(fen_x1 + 0.12, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (fen_x1 + 0.12, 1.6, 3)], [(0, 0), (1.0, 0), (1.0, 1), (0, 1)]),
        ("INCA_MUR_FOND_B", [(fen_x0 - 0.12, 1.6, 0), (fen_x1 + 0.12, 1.6, 0), (fen_x1, 1.6, fen_z0), (fen_x0, 1.6, fen_z0)], [(0, 0), (0.5, 0), (0.5, 0.3), (0, 0.3)]),
        ("INCA_MUR_FOND_H", [(fen_x0 + 0.12, 1.6, fen_z1), (fen_x1 - 0.12, 1.6, fen_z1), (fen_x1 + 0.12, 1.6, 3), (fen_x0 - 0.12, 1.6, 3)], [(0, 0), (0.5, 0), (0.5, 0.2), (0, 0.2)]),
        ("INCA_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (2.6, 0), (2.6, 1), (0, 1)]),
    ):
        plan(nom, coins, uvs, M["mur"], racine)
    for nom, coins in (("INCA_FENETRE_JOUE_G", [(fen_x0 - 0.12, 1.6, 0.0), (fen_x0, 1.6, fen_z0), (fen_x0 + 0.12, 1.6, fen_z1), (fen_x0 - 0.12, 1.6, 3)]),
                       ("INCA_FENETRE_JOUE_D", [(fen_x1 + 0.12, 1.6, 3), (fen_x1 - 0.12, 1.6, fen_z1), (fen_x1, 1.6, fen_z0), (fen_x1 + 0.12, 1.6, 0.0)])):
        plan(nom, coins, [(0, 0), (0.05, 0.3), (0.05, 0.8), (0, 1)], M["mur"], racine)
    for sx, x0, x1 in ((-1, fen_x0, fen_x0 + 0.12), (1, fen_x1, fen_x1 - 0.12)):
        plan("INCA_EMBRASURE_%d" % (sx + 1), [(x0, 1.6, fen_z0), (x0, 1.9, fen_z0), (x1, 1.9, fen_z1), (x1, 1.6, fen_z1)], [(0, 0), (0.1, 0), (0.1, 0.5), (0, 0.5)], M["mur"], racine)
    plan("INCA_EMBRASURE_BAS", [(fen_x0, 1.6, fen_z0), (fen_x1, 1.6, fen_z0), (fen_x1, 1.9, fen_z0), (fen_x0, 1.9, fen_z0)], [(0, 0), (0.5, 0), (0.5, 0.1), (0, 0.1)], M["mur"], racine)
    boite("INCA_LINTEAU_FENETRE", fen_x1 - fen_x0 - 0.1, 0.36, 0.14, ((fen_x0 + fen_x1) / 2, 1.72, fen_z1 + 0.07), M["pierre_claire"], racine)
    plan("INCA_PANORAMA", [(-3.0, 3.2, -0.4), (3.4, 3.2, -0.4), (3.4, 3.2, 3.6), (-3.0, 3.2, 3.6)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["panorama"], racine)
    plan("INCA_PLAFOND", [(-4, -4, 3), (-4, 4, 3), (4, 4, 3), (4, -4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["plafond"], racine)
    for k in range(9):
        x = -3.6 + k * 0.9
        cylindre("POUTRE_PLAFOND_%d" % k, 0.07, 8.0, (x, -4.0, 2.9), M["bois"], racine, segments=10, axe="Y")
    for k, (x, z) in enumerate(((-1.4, 1.1), (-2.3, 1.1), (-3.2, 1.1))):
        niche("NICHE_FOND_%d" % k, x, 1.595, z, 0.42, 0.62, 0.005, M, racine)
    vase("VASE_NICHE_0", (-1.4, 1.55, 1.12), 0.38, M, racine)
    di.soleil_or("SOLEIL_NICHE", (-2.3, 1.55, 1.42), 0.13, M, racine, rayons=16, ep=0.02, rot=(math.pi / 2, 0, 0))
    di.lama("LAMA_NICHE", (-3.2, 1.45, 1.12), 0.4, 7.0, M, racine)
    for k, (y, z) in enumerate(((0.9, 1.1), (-0.2, 1.1), (-1.3, 1.1))):
        niche("NICHE_DROITE_%d" % k, 2.195, y, z, 0.42, 0.62, 0.005, M, racine, rot=math.pi / 2)
    vase("VASE_NICHE_1", (2.15, 0.9, 1.12), 0.42, M, racine)
    vase("VASE_NICHE_2", (2.15, -1.3, 1.12), 0.35, M, racine)
    di.condor("CONDOR_NICHE", (2.12, -0.2, 1.35), math.pi / 2, 9.0, M, racine)
    plan("TENTURE_FOND", [(1.35, 1.58, 0.6), (1.95, 1.58, 0.6), (1.95, 1.58, 2.4), (1.35, 1.58, 2.4)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["tissu"], racine)
    plan("TENTURE_DROITE", [(2.18, -1.9, 0.5), (2.18, -2.6, 0.5), (2.18, -2.6, 2.5), (2.18, -1.9, 2.5)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["tissu"], racine)
    cylindre("TRINGLE_FOND", 0.015, 0.7, (1.3, 1.56, 2.42), M["bois"], racine, segments=8, axe="X")
    texte("ENSEIGNE_INCA", "INTI WASI", 0.2, (0.2, 1.5, 2.62), M["enseigne"], racine, rot=(math.pi / 2, 0, 0), extrusion=0.02)
    for k, ((x, y, z), coul) in enumerate(LUMIERES):
        lanterne("LANTERNE_SALLE_%d" % k, (x, y, z), M, racine)
        vide("LUMIERE_SALLE_%d_%s" % (k + 1, coul), (x, y, z - 0.08), racine)
    di.terrasses("TERRASSES_SALLE", -2.7, -1.2, 0.9, 0.9, 4, 0.12, M, racine)
    di.lama("LAMA_SALLE", (-2.6, -1.1, 0.48), 0.8, 9.0, M, racine)
    g = vide("TABLE_BASSE", (-1.5, -0.4, 0.0), racine)
    di.maconnerie("TABLE_BASSE_PIED", 0.5, 0.4, 0.34, (0, 0, 0.0), M, g, rangs=3, graine=50)
    boite("TABLE_BASSE_PLATEAU", 0.9, 0.6, 0.05, (0, 0, 0.365), M["bois"], g, biseau=0.01)
    vase("VASE_TABLE", (0.15, 0.05, 0.39), 0.25, M, g)
    boite("TISSU_TABLE", 0.5, 0.62, 0.004, (-0.15, 0.0, 0.392), M["tissu"], g)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
