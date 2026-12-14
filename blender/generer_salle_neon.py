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
import decor_pirate as dp
import decor_cyber as dc
import atlas_cyber
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm, fbm, sauver_image, texte

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_neon.glb")
LUMIERES = [
    ((-1.0, 1.45, 2.05), "FF20C0"),
    ((0.75, 1.45, 2.2), "20E0FF"),
    ((2.05, -0.35, 1.7), "9040FF"),
    ((1.7, 1.2, 0.9), "30FF90"),
]


def texture_carrelage():
    W = H = 1024
    n = fbm(H, W, 40, 701, 4)
    n2 = fbm(H, W, 200, 703, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / W
    joint = ((np.abs((xx * 8) % 1.0 - 0.5) > 0.485) | (np.abs((yy * 8) % 1.0 - 0.5) > 0.485)).astype(np.float32)
    idx = (np.floor(xx * 8) + np.floor(yy * 8) * 8).astype(np.int32)
    rng = np.random.default_rng(7)
    var = rng.uniform(0.7, 1.15, 64)[idx]
    v = (0.05 + 0.03 * n) * var
    img = np.stack([v * 0.9, v * 0.92, v * 1.15], -1)
    flaque = np.clip((n2 - 0.55) * 4, 0, 1)
    img *= (1 - joint * 0.7)[..., None]
    img *= (1 - flaque * 0.5)[..., None]
    return sauver_image("neon_sol", img.astype(np.float32))


def texture_beton():
    W = H = 1024
    n = fbm(H, W, 60, 711, 5)
    n2 = fbm(H, W, 12, 713, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / W
    panneau = ((np.abs((xx * 3) % 1.0 - 0.5) > 0.49) | (np.abs((yy * 2) % 1.0 - 0.5) > 0.49)).astype(np.float32)
    v = 0.07 + 0.05 * n + 0.02 * n2
    coulure = np.clip(np.sin(xx * 90 + n * 6) * 0.5 + 0.5, 0, 1) * np.clip(1 - yy * 1.5, 0, 1) * 0.02
    v = v - coulure
    img = np.stack([v * 0.95, v * 0.95, v * 1.08], -1)
    img *= (1 - panneau * 0.6)[..., None]
    rng = np.random.default_rng(3)
    for k in range(40):
        x0, y0 = rng.uniform(0, 1, 2)
        img[int(y0 * H):int(y0 * H) + rng.integers(2, 6), int(x0 * W):int(x0 * W) + rng.integers(20, 120)] *= 0.6
    return sauver_image("neon_beton", img.astype(np.float32))


def texture_distributeur():
    W, H = 256, 512
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    img[:] = np.array((0.05, 0.02, 0.1), np.float32)
    img += np.array((0.6, 0.05, 0.4), np.float32) * (1 - yy)[..., None] * 0.6
    for r in range(5):
        for c in range(4):
            y0 = int(H * (0.18 + r * 0.13))
            x0 = int(W * (0.08 + c * 0.2))
            coul = [(0.1, 0.9, 1.0), (1.0, 0.2, 0.7), (1.0, 0.85, 0.1), (0.3, 1.0, 0.4)][(r + c) % 4]
            img[y0:y0 + int(H * 0.08), x0:x0 + int(W * 0.12)] = np.array(coul, np.float32) * 0.8
    img[int(H * 0.04):int(H * 0.12), int(W * 0.08):int(W * 0.92)] = np.array((0.1, 0.9, 1.0), np.float32)
    return sauver_image("neon_distributeur", img)


def plan(nom, coins, uvs, m, parent):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(c) for c in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, uvs):
        l[lay].uv = uv
    return objet_bm(nom, bm, m, parent)


def materiaux():
    return {
        "sol": mat("neon_sol", rugo=0.12, coat=1.0, image=texture_carrelage()),
        "mur": mat("neon_beton", rugo=0.8, image=texture_beton()),
        "acier": mat("acier_salle", (0.12, 0.12, 0.14), metal=0.9, rugo=0.35),
        "noir": mat("noir_salle", (0.015, 0.015, 0.02), metal=0.4, rugo=0.4),
        "carbone": mat("carbone", (0.025, 0.025, 0.03), metal=0.3, rugo=0.35, coat=0.6),
        "chrome_noir": mat("chrome_noir", (0.05, 0.05, 0.06), metal=1.0, rugo=0.18),
        "neon_cyan": mat("neon_cyan_salle", (0.1, 0.9, 1.0), rugo=0.3, emission=(0.05, 0.85, 1.0), force=12.0),
        "neon_magenta": mat("neon_magenta_salle", (1.0, 0.15, 0.75), rugo=0.3, emission=(1.0, 0.08, 0.7), force=12.0),
        "neon_jaune": mat("neon_jaune_salle", (1.0, 0.85, 0.1), rugo=0.3, emission=(1.0, 0.75, 0.05), force=10.0),
        "neon_violet": mat("neon_violet_salle", (0.6, 0.3, 1.0), rugo=0.3, emission=(0.5, 0.2, 1.0), force=12.0),
        "neon_vert": mat("neon_vert_salle", (0.3, 1.0, 0.5), rugo=0.3, emission=(0.2, 1.0, 0.45), force=10.0),
        "ecran": mat("ecran_pub", rugo=0.15, image=atlas_cyber.texture_atlas(), image_emission=True, force=2.5),
        "distributeur": mat("distributeur", rugo=0.2, image=texture_distributeur(), image_emission=True, force=2.0),
        "carton": mat("carton", (0.05, 0.03, 0.015), rugo=0.85),
        "verre": mat("verre_salle", (0.6, 0.7, 0.8), rugo=0.05, alpha=0.3),
    }


def enseigne_texte(nom, chaine, taille, pos, rot, m, parent, cadre=None):
    o = texte(nom, chaine, taille, pos, m, parent, rot=rot, extrusion=0.01)
    return o


def borne_arcade(nom, pos, rot, M, parent, cellule):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    boite(nom + "_CORPS", 0.62, 0.7, 1.55, (0, 0, 0.775), M["noir"], g, biseau=0.01)
    boite(nom + "_FRONTON", 0.62, 0.2, 0.25, (0, -0.25, 1.62), M["noir"], g, biseau=0.01)
    u0, v0, u1, v1 = atlas_cyber.uv_cellule(cellule)
    plan(nom + "_ECRAN", [(-0.25, -0.352, 1.0), (0.25, -0.352, 1.0), (0.25, -0.352, 1.42), (-0.25, -0.352, 1.42)],
         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], M["ecran"], g)
    boite(nom + "_PUPITRE", 0.62, 0.3, 0.05, (0, -0.42, 0.9), M["acier"], g, biseau=0.01)
    for k in range(4):
        cylindre("%s_BOUTON_%d" % (nom, k), 0.02, 0.02, (-0.1 + k * 0.07, -0.45, 0.925), M["neon_magenta"] if k % 2 else M["neon_cyan"], g, segments=12)
    for sx in (-1, 1):
        dc.neon("%s_LED_%d" % (nom, sx + 1), [(sx * 0.315, -0.36, 0.05), (sx * 0.315, -0.36, 1.74)], 0.008, M["neon_cyan"] if sx < 0 else M["neon_magenta"], g)
    return g


def construire_salle(parent=None):
    M = materiaux()
    racine = vide("SALLE_NEON", (0, 0, 0), parent)
    plan("NEON_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (5, 0), (5, 5), (0, 5)], M["sol"], racine)
    plan("NEON_MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (3, 0), (3, 1.2), (0, 1.2)], M["mur"], racine)
    plan("NEON_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (3, 0), (3, 1.2), (0, 1.2)], M["mur"], racine)
    plan("NEON_PLAFOND", [(-4, -4, 3), (-4, 4, 3), (4, 4, 3), (4, -4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["noir"], racine)
    rot_fond = (math.pi / 2, 0, 0)
    enseigne_texte("ENSEIGNE_ARCADE", "ARCADE", 0.28, (-1.0, 1.56, 2.05), rot_fond, M["neon_magenta"], racine)
    dc.neon("ENSEIGNE_ARCADE_CADRE", [(-1.62, 1.55, 1.82), (-0.38, 1.55, 1.82), (-0.38, 1.55, 2.3), (-1.62, 1.55, 2.3), (-1.62, 1.55, 1.82)], 0.012, M["neon_cyan"], racine, n=1)
    enseigne_texte("ENSEIGNE_24", "24/7", 0.22, (0.75, 1.56, 2.25), rot_fond, M["neon_cyan"], racine)
    dc.neon("ENSEIGNE_FLECHE", [(0.35, 1.55, 1.92), (1.15, 1.55, 1.92), (1.05, 1.55, 1.98), (1.15, 1.55, 1.92), (1.05, 1.55, 1.86)], 0.012, M["neon_jaune"], racine, n=1)
    rot_droit = (math.pi / 2, 0, math.pi / 2)
    u0, v0, u1, v1 = atlas_cyber.uv_cellule("visage")
    plan("NEON_ECRAN_PUB", [(2.17, 0.35, 1.2), (2.17, -1.05, 1.2), (2.17, -1.05, 2.6), (2.17, 0.35, 2.6)],
         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], M["ecran"], racine)
    boite("NEON_ECRAN_PUB_CADRE", 0.05, 1.5, 1.5, (2.18, -0.35, 1.9), M["noir"], racine)
    dc.neon("NEON_ECRAN_PUB_LED", [(2.15, 0.4, 1.15), (2.15, -1.1, 1.15)], 0.01, M["neon_violet"], racine)
    enseigne_texte("ENSEIGNE_ZONE", "ZONE 7", 0.18, (2.16, 1.0, 1.0), rot_droit, M["neon_vert"], racine)
    boite("DISTRIBUTEUR", 0.75, 0.6, 1.8, (1.75, 1.2, 0.9), M["noir"], racine, biseau=0.02)
    plan("DISTRIBUTEUR_FACE", [(1.42, 0.895, 0.25), (2.08, 0.895, 0.25), (2.08, 0.895, 1.72), (1.42, 0.895, 1.72)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["distributeur"], racine)
    boite("DISTRIBUTEUR_VITRE", 0.68, 0.01, 1.5, (1.75, 0.89, 0.98), M["verre"], racine)
    borne_arcade("BORNE_1", (-1.95, 1.15, 0.0), 0.0, M, racine, "ville")
    borne_arcade("BORNE_2", (-2.65, 1.15, 0.0), 0.0, M, racine, "hack")
    for k, y in enumerate((1.45, 1.38)):
        cylindre("TUYAU_FOND_%d" % k, 0.05 - k * 0.015, 8.0, (-4.0, y, 2.7 - k * 0.12), M["acier"], racine, segments=16, axe="X")
    cylindre("TUYAU_DROIT", 0.045, 8.0, (2.1, -4.0, 2.75), M["acier"], racine, segments=16, axe="Y")
    for k in range(5):
        x0 = -2.0 + k * 0.9
        dc.cable("CABLE_PLAFOND_%d" % k, (x0, 1.4, 2.9), (x0 + 0.7, 1.0, 2.95), 0.35 + 0.1 * (k % 2), 0.01, M["carbone"], racine)
    for k in range(3):
        y = -1.5 + k * 1.2
        dc.neon("NEON_PLAFOND_%d" % k, [(-1.2, y, 2.95), (1.2, y, 2.95)], 0.015, M["neon_violet"] if k % 2 else M["neon_cyan"], racine)
    for k, (x, y, r, h) in enumerate(((-1.6, -0.3, 0.3, 0.42), (1.2, -1.4, 0.0, 0.3), (-0.4, 1.2, 0.5, 0.36), (-1.55, -0.25, 0.1, 0.28))):
        g = vide("CAISSE_METAL_%d" % k, (x, y, 0.0 if k < 3 else 0.42), racine)
        g.rotation_euler = (0, 0, r)
        boite("CAISSE_METAL_%d_CORPS" % k, 0.5, 0.38, h, (0, 0, h / 2), M["acier"], g, biseau=0.01)
        boite("CAISSE_METAL_%d_BANDE" % k, 0.505, 0.385, 0.025, (0, 0, h * 0.75), M["neon_jaune"] if k % 2 else M["neon_cyan"], g)
        for sx in (-1, 1):
            boite("CAISSE_METAL_%d_COIN_%d" % (k, sx + 1), 0.03, 0.39, h + 0.005, (sx * 0.24, 0, h / 2), M["noir"], g)
    for k, ((x, y, z), coul) in enumerate(LUMIERES):
        vide("LUMIERE_SALLE_%d_%s" % (k + 1, coul), (x, y, z), racine)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
