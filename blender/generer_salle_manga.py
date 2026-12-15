import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import decor_cyber as dc
import decor_manga as dm
import atlas_manga as am
from generer_flipper import mat, vide, boite, cylindre, objet_bm, fbm, sauver_image, texte

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_manga.glb")
LUMIERES = [
    ((-1.1, 0.9, 2.35), "FF6040"),
    ((0.8, 0.7, 2.35), "FFA060"),
    ((1.6, -0.6, 2.3), "FF4C9A"),
    ((-0.2, -1.4, 2.4), "FFD0A0"),
]
COULEURS_LIVRES = [(0.55, 0.04, 0.05), (0.05, 0.15, 0.5), (0.9, 0.75, 0.6), (0.05, 0.3, 0.12), (0.9, 0.5, 0.05),
                   (0.6, 0.2, 0.45), (0.02, 0.02, 0.025), (0.85, 0.85, 0.8)]


def texture_parquet():
    W = H = 1024
    n = fbm(H, W, 30, 801, 4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / W
    lame = np.floor(xx * 8)
    decal = (lame * 0.37) % 1.0
    joint_l = (np.abs((xx * 8) % 1.0 - 0.5) > 0.48).astype(np.float32)
    joint_t = (np.abs(((yy + decal) * 2) % 1.0 - 0.5) > 0.495).astype(np.float32)
    rng = np.random.default_rng(5)
    var = rng.uniform(0.8, 1.15, 64)[(lame + np.floor((yy + decal) * 2) * 8).astype(np.int32) % 64]
    veine = 0.5 + 0.5 * np.sin((xx * 8 % 1.0) * 30 + n * 8)
    v = (0.45 + 0.1 * veine + 0.08 * n) * var
    img = np.stack([v * 0.62, v * 0.40, v * 0.24], -1)
    img *= (1 - np.maximum(joint_l, joint_t) * 0.6)[..., None]
    return sauver_image("manga_parquet", img.astype(np.float32))


def texture_shoji():
    W, H = 512, 1024
    n = fbm(H, W, 40, 811, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 0.86 + 0.06 * n
    img = np.stack([v, v * 0.95, v * 0.85], -1)
    grille = ((xx % 128) < 10) | ((yy % 170) < 10) | (xx < 22) | (xx > W - 22) | (yy < 22) | (yy > H - 22)
    img[grille] = np.array((0.22, 0.12, 0.07), np.float32)
    return sauver_image("manga_shoji", img.astype(np.float32))


def plan(nom, coins, uvs, m, parent):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(c) for c in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, uvs):
        l[lay].uv = uv
    return objet_bm(nom, bm, m, parent)


def materiaux():
    M = {
        "sol": mat("manga_parquet", rugo=0.35, coat=0.6, image=texture_parquet()),
        "mur": mat("manga_enduit", (0.55, 0.45, 0.34), rugo=0.85),
        "shoji": mat("manga_shoji", rugo=0.8, image=texture_shoji(), image_emission=True, force=0.6),
        "bois": mat("manga_bois", (0.12, 0.06, 0.03), rugo=0.5),
        "bois_clair": mat("manga_bois_clair", (0.35, 0.22, 0.12), rugo=0.55),
        "plafond": mat("manga_plafond", (0.08, 0.05, 0.03), rugo=0.7),
        "affiche": mat("manga_affiches", rugo=0.4, image=am.texture_atlas(), image_emission=True, force=0.5),
        "enseigne": mat("manga_enseigne", (1.0, 0.15, 0.2), rugo=0.3, emission=(1.0, 0.1, 0.15), force=8.0),
        "enseigne_or": mat("manga_enseigne_or", (1.0, 0.75, 0.2), rugo=0.3, emission=(1.0, 0.65, 0.15), force=6.0),
        "neon_magenta": mat("led_rose", (1.0, 0.35, 0.6), rugo=0.3, emission=(1.0, 0.25, 0.55), force=6.0),
        "neon_jaune": mat("led_or", (1.0, 0.75, 0.2), rugo=0.3, emission=(1.0, 0.65, 0.1), force=5.0),
        "lanterne_papier": mat("lanterne_papier", (1.0, 0.25, 0.15), rugo=0.6, emission=(1.0, 0.35, 0.12), force=3.0),
        "carbone": mat("laque_noire_mate", (0.02, 0.018, 0.02), rugo=0.4),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "coussin": mat("coussin_rouge", (0.5, 0.03, 0.05), rugo=0.9),
        "pierre": mat("pierre", (0.18, 0.17, 0.16), rugo=0.85),
        "bois_rouge": mat("bois_vermillon", (0.62, 0.05, 0.02), rugo=0.4, coat=0.5),
        "chrome_noir": mat("laque_noire", (0.02, 0.018, 0.02), metal=0.3, rugo=0.15, coat=1.0),
        "tuile": mat("tuile_bleue", (0.04, 0.05, 0.08), metal=0.3, rugo=0.35),
        "sakura": mat("sakura", (1.0, 0.25, 0.5), rugo=0.7, emission=(1.0, 0.2, 0.45), force=0.15),
        "sakura_clair": mat("sakura_clair", (1.0, 0.5, 0.7), rugo=0.7, emission=(1.0, 0.45, 0.65), force=0.15),
        "ecorce": mat("ecorce", (0.06, 0.03, 0.025), rugo=0.8),
    }
    M["livres"] = [mat("livre_%d" % k, c, rugo=0.5) for k, c in enumerate(COULEURS_LIVRES)]
    return M


def etagere(nom, pos, rot, largeur, hauteur, profondeur, rangs, M, parent, graine):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    boite(nom + "_FOND", largeur, 0.02, hauteur, (0, profondeur / 2, hauteur / 2), M["bois"], g)
    for sx in (-1, 1):
        boite("%s_COTE_%d" % (nom, sx + 1), 0.03, profondeur, hauteur, (sx * largeur / 2, 0, hauteur / 2), M["bois"], g)
    rng = np.random.default_rng(graine)
    bms = [bmesh.new() for _ in COULEURS_LIVRES]
    pas = (hauteur - 0.06) / rangs
    for r in range(rangs + 1):
        z = 0.03 + r * pas
        boite("%s_PLANCHE_%d" % (nom, r), largeur, profondeur, 0.025, (0, 0, z), M["bois"], g)
        if r == rangs:
            break
        x = -largeur / 2 + 0.025
        serie = int(rng.integers(len(COULEURS_LIVRES)))
        while x < largeur / 2 - 0.04:
            if rng.random() < 0.25:
                serie = int(rng.integers(len(COULEURS_LIVRES)))
            e = rng.uniform(0.014, 0.02)
            h = min(pas - 0.04, rng.uniform(0.17, 0.2))
            p = profondeur * rng.uniform(0.6, 0.75)
            penche = 0.0
            if rng.random() < 0.04:
                penche = rng.uniform(0.1, 0.3)
            m = Matrix.Translation((x + e / 2, -profondeur / 2 + p / 2 + 0.02, z + 0.0125 + h / 2)) @ Matrix.Rotation(penche, 4, "Y") @ Matrix.Diagonal((e, p, h, 1))
            bmesh.ops.create_cube(bms[serie], size=1.0, matrix=m)
            x += e + 0.0015 + (0.02 if rng.random() < 0.03 else 0.0)
    for k, bm in enumerate(bms):
        if bm.verts:
            objet_bm("%s_LIVRES_%d" % (nom, k), bm, M["livres"][k], g)
        else:
            bm.free()
    return g


def affiche(nom, cellule, centre, taille, normale, M, parent):
    u0, v0, u1, v1 = am.uv_cellule(cellule)
    cx, cy, cz = centre
    h = taille / 2
    if normale == "Y":
        coins = [(cx - h, cy, cz - h), (cx + h, cy, cz - h), (cx + h, cy, cz + h), (cx - h, cy, cz + h)]
    else:
        coins = [(cx, cy + h, cz - h), (cx, cy - h, cz - h), (cx, cy - h, cz + h), (cx, cy + h, cz + h)]
    plan(nom, coins, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], M["affiche"], parent)


def construire_salle(parent=None):
    M = materiaux()
    racine = vide("SALLE_MANGA", (0, 0, 0), parent)
    plan("MANGA_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (4, 0), (4, 4), (0, 4)], M["sol"], racine)
    plan("MANGA_MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["mur"], racine)
    plan("MANGA_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["mur"], racine)
    plan("MANGA_PLAFOND", [(-4, -4, 3), (-4, 4, 3), (4, 4, 3), (4, -4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["plafond"], racine)
    for k in range(9):
        x = -3.6 + k * 0.9
        boite("POUTRE_PLAFOND_%d" % k, 0.12, 8.0, 0.14, (x, 0, 2.93), M["bois"], racine)
    for k, x in enumerate((-0.25, 0.55)):
        plan("SHOJI_%d" % k, [(x, 1.59, 0.9), (x + 0.75, 1.59, 0.9), (x + 0.75, 1.59, 2.5), (x, 1.59, 2.5)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["shoji"], racine)
    for x in (-0.3, 0.5, 1.33):
        boite("PILIER_FOND_%d" % int(x * 10 + 5), 0.1, 0.1, 3.0, (x, 1.55, 1.5), M["bois"], racine)
    etagere("ETAGERE_1", (-1.55, 1.38, 0.0), 0.0, 1.25, 2.1, 0.36, 7, M, racine, 3)
    etagere("ETAGERE_2", (-2.9, 1.38, 0.0), 0.0, 1.25, 2.1, 0.36, 7, M, racine, 4)
    etagere("ETAGERE_3", (1.98, 0.45, 0.0), math.pi / 2, 1.3, 2.1, 0.36, 7, M, racine, 5)
    etagere("ETAGERE_4", (1.98, -1.05, 0.0), math.pi / 2, 1.3, 2.1, 0.36, 7, M, racine, 6)
    rot_fond = (math.pi / 2, 0, 0)
    texte("ENSEIGNE_MANGA", "MANGA", 0.26, (0.55, 1.56, 2.62), M["enseigne"], racine, rot=rot_fond, extrusion=0.012)
    texte("ENSEIGNE_KISSA", "KISSA", 0.12, (0.55, 1.56, 2.42), M["enseigne_or"], racine, rot=rot_fond, extrusion=0.01)
    dc.neon("ENSEIGNE_CADRE", [(-0.15, 1.55, 2.33), (1.25, 1.55, 2.33), (1.25, 1.55, 2.82), (-0.15, 1.55, 2.82), (-0.15, 1.55, 2.33)], 0.01, M["neon_magenta"], racine, n=1)
    affiche("AFFICHE_HEROS", "visage", (2.18, 1.25, 2.45), 0.55, "X", M, racine)
    affiche("AFFICHE_DRAGON", "ville", (2.18, -0.3, 2.45), 0.55, "X", M, racine)
    affiche("AFFICHE_VS", "surcharge", (-2.25, 1.58, 2.5), 0.5, "Y", M, racine)
    affiche("AFFICHE_DOKAN", "danger", (1.75, 1.58, 1.55), 0.55, "Y", M, racine)
    for k, ((x, y, z), coul) in enumerate(LUMIERES):
        dm.lanterne("LANTERNE_SALLE_%d" % k, (x, y, z), M, racine, echelle=9.0, fil=0.04)
        vide("LUMIERE_SALLE_%d_%s" % (k + 1, coul), (x, y, z - 0.05), racine)
    g = vide("TABLE_BASSE", (-1.5, -0.5, 0.0), racine)
    boite("TABLE_BASSE_PLATEAU", 0.9, 0.6, 0.04, (0, 0, 0.34), M["bois_clair"], g, biseau=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            boite("TABLE_BASSE_PIED_%d_%d" % (sx + 1, sy + 1), 0.05, 0.05, 0.32, (sx * 0.38, sy * 0.24, 0.16), M["bois"], g)
    for k, (dx, dy) in enumerate(((-0.6, 0.0), (0.6, 0.0), (0.0, -0.5))):
        boite("COUSSIN_%d" % k, 0.42, 0.42, 0.08, (dx, dy, 0.04), M["coussin"], g, biseau=0.03)
    rng = np.random.default_rng(9)
    z = 0.36
    for k in range(6):
        o = boite("PILE_LIVRE_%d" % k, 0.13, 0.18, 0.016, (0.2 + rng.uniform(-0.01, 0.01), 0.05, z + 0.008), M["livres"][k % len(M["livres"])], g)
        o.rotation_euler = (0, 0, rng.uniform(-0.2, 0.2))
        z += 0.016
    dm.arbre_sakura("SAKURA_SALLE", -2.6, -1.2, 1.6, M, racine, graine=31)
    boite("POT_SAKURA", 0.4, 0.4, 0.35, (-2.6, -1.2, 0.175), M["chrome_noir"], racine, biseau=0.02)
    dm.torii("TORII_SALLE", (-0.6, 1.25, 0.0), 0.5, 0.55, M, racine)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
