import bpy
import bmesh
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import decor_cyber as dc
import decor_arcade as da
import atlas_arcade as aa
from generer_flipper import mat, vide, boite, cylindre, sphere, objet_bm, sauver_image, texte

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_arcade.glb")
LUMIERES = [
    ((-1.3, 0.7, 2.6), "FF40C0"),
    ((0.9, 0.6, 2.6), "40D0FF"),
    ((1.5, -1.0, 2.6), "A060FF"),
    ((-0.4, -1.5, 2.6), "FFE0C0"),
]


def texture_moquette():
    """Moquette de salle d'arcade : fond sombre, formes géométriques fluo."""
    S = 1024
    img = Image.new("RGB", (S, S), (12, 8, 28))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(31)
    couleurs = [(255, 40, 170), (40, 220, 255), (255, 220, 40), (130, 70, 240), (60, 220, 90)]
    for _ in range(90):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        c = couleurs[int(rng.integers(0, len(couleurs)))]
        t = rng.uniform(14, 34)
        f = int(rng.integers(0, 4))
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                xx, yy = x + ox, y + oy
                if f == 0:
                    d.ellipse([xx - t, yy - t, xx + t, yy + t], outline=c, width=5)
                elif f == 1:
                    d.polygon([(xx, yy - t), (xx + t, yy + t), (xx - t, yy + t)], outline=c, width=5)
                elif f == 2:
                    d.line([(xx - t, yy), (xx - t / 2, yy - t / 2), (xx, yy), (xx + t / 2, yy - t / 2), (xx + t, yy)], fill=c, width=5)
                else:
                    d.rectangle([xx - t / 3, yy - t / 3, xx + t / 3, yy + t / 3], fill=c)
    return sauver_image("arcade_moquette", np.asarray(img).astype(np.float32) / 255.0)


def texture_mur():
    S = 1024
    img = Image.new("RGB", (S, S), (22, 14, 44))
    d = ImageDraw.Draw(img)
    for y in range(0, S, 64):
        d.line([(0, y), (S, y)], fill=(30, 20, 60), width=3)
    for x in range(0, S, 128):
        d.line([(x, 0), (x, S)], fill=(30, 20, 60), width=3)
    d.rectangle([0, int(S * 0.70), S, int(S * 0.72)], fill=(255, 40, 170))
    d.rectangle([0, int(S * 0.74), S, int(S * 0.75)], fill=(40, 220, 255))
    return sauver_image("arcade_mur", np.asarray(img).astype(np.float32) / 255.0)


def plan(nom, coins, uvs, m, parent):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(c) for c in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, uvs):
        l[lay].uv = uv
    return objet_bm(nom, bm, m, parent)


def materiaux():
    return {
        "sol": mat("arcade_moquette", rugo=0.95, image=texture_moquette(), image_emission=True, force=0.25),
        "mur": mat("arcade_mur", rugo=0.8, image=texture_mur(), image_emission=True, force=0.35),
        "plafond": mat("arcade_plafond", (0.015, 0.012, 0.025), rugo=0.9),
        "affiche": mat("arcade_affiches", rugo=0.4, image=aa.texture_atlas(), image_emission=True, force=0.7),
        "art": mat("arcade_affiches", rugo=0.4, image=aa.texture_atlas(), image_emission=True, force=0.7),
        "art_lumineux": mat("arcade_ecrans", rugo=0.15, image=aa.texture_atlas(), image_emission=True, force=1.5),
        "borne": mat("borne_noire", (0.025, 0.02, 0.04), metal=0.2, rugo=0.3, coat=0.6),
        "noir_mat": mat("plastique_noir", (0.02, 0.02, 0.025), metal=0.2, rugo=0.45),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_noir": mat("laque_noire", (0.02, 0.018, 0.03), metal=0.3, rugo=0.15, coat=1.0),
        "chrome_satin": mat("acier_satine", (0.6, 0.62, 0.66), metal=1.0, rugo=0.28),
        "coque_grise": mat("coque_grise", (0.35, 0.35, 0.38), rugo=0.5),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.84, 0.82), rugo=0.25),
        "neon_cyan": mat("led_cyan", (0.1, 0.8, 1.0), rugo=0.3, emission=(0.05, 0.75, 1.0), force=6.0),
        "neon_magenta": mat("led_rose", (1.0, 0.2, 0.7), rugo=0.3, emission=(1.0, 0.15, 0.65), force=6.0),
        "neon_jaune": mat("led_jaune", (1.0, 0.8, 0.15), rugo=0.3, emission=(1.0, 0.7, 0.08), force=5.0),
        "neon_violet": mat("led_violet", (0.6, 0.25, 1.0), rugo=0.3, emission=(0.55, 0.2, 1.0), force=6.0),
        "yeux": mat("yeux_boss", (1.0, 0.95, 0.3), rugo=0.1, emission=(1.0, 0.9, 0.2), force=5.0),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "lampe": mat("lampe_salle", (1.0, 0.9, 0.95), rugo=0.4, emission=(1.0, 0.85, 0.95), force=4.0),
        "bois": mat("comptoir", (0.05, 0.02, 0.08), rugo=0.4, coat=0.6),
    }


def lampe(nom, pos, M, parent, couleur):
    g = vide(nom, pos, parent)
    cylindre(nom + "_FIL", 0.006, 0.4, (0, 0, 0.1), M["noir_mat"], g, segments=8)
    cylindre(nom + "_ABAT", 0.16, 0.12, (0, 0, -0.02), M["noir_mat"], g, segments=24, r2=0.05)
    cylindre(nom + "_TUBE", 0.155, 0.01, (0, 0, -0.025), M[couleur], g, segments=24)
    return g


def construire_salle(parent=None):
    M = materiaux()
    racine = vide("SALLE_ARCADE", (0, 0, 0), parent)
    plan("ARCADE_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (4, 0), (4, 4), (0, 4)], M["sol"], racine)
    plan("ARCADE_MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (4, 0), (4, 1), (0, 1)], M["mur"], racine)
    plan("ARCADE_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (4, 0), (4, 1), (0, 1)], M["mur"], racine)
    plan("ARCADE_PLAFOND", [(-4, -4, 3), (-4, 4, 3), (4, 4, 3), (4, -4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["plafond"], racine)
    for k, x in enumerate((-3.4, -2.75, -2.1, -1.45)):
        da.borne("BORNE_FOND_%d" % k, (x, 1.25, 0.0), math.pi, M, racine, echelle=6.6,
                 cellule=("visage", "danger", "ville", "puce")[k], couleur=("neon_magenta", "neon_cyan", "neon_jaune", "neon_violet")[k])
    for k, y in enumerate((0.6, -0.1, -0.8)):
        da.borne("BORNE_DROITE_%d" % k, (1.85, y, 0.0), math.pi / 2, M, racine, echelle=6.6,
                 cellule=("jackpot", "surcharge", "hack")[k], couleur=("neon_cyan", "neon_magenta", "neon_jaune")[k])
    for k, (x, cel) in enumerate(((1.0, "danger"), (1.55, "visage"))):
        g = vide("AFFICHE_%d" % k, (x, 1.595, 1.7), racine)
        da._plaque_uv("AFFICHE_%d_IMAGE" % k, 0.45, 0.45, (0, 0, 0), cel, M["affiche"], g)
        boite("AFFICHE_%d_CADRE" % k, 0.49, 0.01, 0.49, (0, 0.006, 0), M["neon_cyan" if k else "neon_magenta"], g)
    texte("ENSEIGNE_ARCADE", "ARCADE", 0.28, (0.2, 1.55, 2.55), M["neon_magenta"], racine, rot=(math.pi / 2, 0, 0), extrusion=0.03)
    texte("ENSEIGNE_ARCADE_2", "GAME ZONE", 0.12, (2.17, -0.1, 2.45), M["neon_cyan"], racine, rot=(math.pi / 2, 0, -math.pi / 2), extrusion=0.02)
    for k, z in enumerate((0.05, 2.9)):
        dc.neon("NEON_PLINTHE_FOND_%d" % k, [(-4.0, 1.58, z), (4.0, 1.58, z)], 0.012, M["neon_cyan" if k else "neon_magenta"], racine)
        dc.neon("NEON_PLINTHE_DROITE_%d" % k, [(2.18, 4.0, z), (2.18, -4.0, z)], 0.012, M["neon_violet" if k else "neon_cyan"], racine)
    for k, ((x, y, z), coul) in enumerate(LUMIERES):
        lampe("LAMPE_SALLE_%d" % k, (x, y, z), M, racine, ("neon_magenta", "neon_cyan", "neon_violet", "neon_jaune")[k])
        vide("LUMIERE_SALLE_%d_%s" % (k + 1, coul), (x, y, z - 0.12), racine)
    g = vide("COMPTOIR", (-2.4, -1.0, 0.0), racine)
    boite("COMPTOIR_CORPS", 1.2, 0.5, 0.95, (0, 0, 0.475), M["bois"], g, biseau=0.01)
    dc.neon("COMPTOIR_NEON", [(-0.6, -0.26, 0.9), (0.6, -0.26, 0.9)], 0.01, M["neon_cyan"], g)
    da.pile_pieces("PIECES_COMPTOIR", (0.3, 0.0, 0.95), 8, M, g)
    da.sprite_voxel("TROPHEE_COMPTOIR", "trophee", 0.35, g, loc=(-0.25, 0.05, 1.13), profondeur=4)
    da.sprite_voxel("HEROS_GEANT", "heros", 1.3, racine, loc=(-3.6, 0.2, 0.65), rot=(0, 0, math.pi / 2), profondeur=3)
    da.sprite_voxel("COEUR_MUR_0", "coeur", 0.25, racine, loc=(2.17, 1.2, 2.1), rot=(0, 0, -math.pi / 2), profondeur=1)
    da.sprite_voxel("ETOILE_MUR", "etoile", 0.3, racine, loc=(2.17, -1.6, 2.05), rot=(0, 0, -math.pi / 2), profondeur=1)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
