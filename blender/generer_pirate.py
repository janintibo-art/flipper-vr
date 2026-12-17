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
import police_dmd
import decor_pirate as dp
import atlas_pirate
import pirate_riche
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, texte, plan_uv, objet_bm,
                             bm_prisme, bm_boite, bm_cylindre, courbe, convertir, fbm, sauver_image, Toile,
                             forme_fleche, forme_cercle, arche_points, construire_sling, construire_cible,
                             construire_lanceur, construire_rampe, construire_trou, poteau, forme_batte,
                             boucle_caoutchouc, lier)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "pirate.glb")
TITRE_1 = "L'OR DU"
TITRE_2 = "KRAKEN"
ID = "pirate"

CX = gf.CX
W_PF = gf.W_PF
L_PF = gf.L_PF
X_LANCEUR = gf.X_LANCEUR
RAYON_BILLE = gf.RAYON_BILLE
MUR_H = gf.MUR_H

TROU_COFFRE = (0.125, 0.665, (-0.55, -0.83))
TROU_CALE = (-0.035, 0.635, (0.35, -0.94))
TOMBANTES_X = [-0.065, -0.035, -0.005]
TOMBANTES_Y = 0.600
PIVOT_DH = (0.199, 0.585)
TOURBILLON = (0.110, 0.462, 0.028)
POTEAU = (CX, 0.150)
KICKBACK_X = -0.2345
CENTRE_KRAKEN = (CX, 0.445)
GALION_POS = (-0.07, 1.003, 0.042)
ECHELLE_GALION = (1.2, 1.3, 1.15)
SALLE = "generer_taverne"

TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.03),
    "rampe_acrylique": ((1.0, 0.82, 0.55), 0.06),
    "rampe_ambre": ((0.6, 1.0, 0.9), 0.06),
}

OR = (1.0, 0.78, 0.36)
ROUGE = (1.0, 0.12, 0.05)
TURQUOISE = (0.1, 1.0, 0.85)
AMBRE = (1.0, 0.6, 0.1)
BLEU = (0.2, 0.55, 1.0)
VERT = (0.3, 1.0, 0.35)


def lettres_kraken():
    pts = []
    for k in range(6):
        a = math.radians(168 - k * 31.2)
        pts.append((CENTRE_KRAKEN[0] + 0.068 * math.cos(a), CENTRE_KRAKEN[1] + 0.056 * math.sin(a)))
    return pts


def angle_vers(x, y, cx, cy):
    return -math.atan2(cx - x, cy - y)


INSERTS = [
    ("INSERT_RAMPE_1", "fleche", 0.045, 0.360, 0.016, 0.0, AMBRE),
    ("INSERT_RAMPE_2", "fleche", 0.045, 0.395, 0.016, 0.0, AMBRE),
    ("INSERT_RAMPE_3", "fleche", 0.045, 0.430, 0.016, 0.0, AMBRE),
    ("INSERT_JACKPOT", "fleche", 0.045, 0.468, 0.013, 0.0, (1.0, 0.85, 0.2)),
    ("INSERT_RAMPEG_1", "fleche", -0.098, 0.300, 0.015, 0.25, TURQUOISE),
    ("INSERT_RAMPEG_2", "fleche", -0.100, 0.335, 0.015, 0.25, TURQUOISE),
    ("INSERT_RAMPEG_3", "fleche", -0.102, 0.370, 0.015, 0.25, TURQUOISE),
    ("INSERT_ORBITE", "fleche", -0.2285, 0.385, 0.017, 0.0, AMBRE),
    ("INSERT_CALE", "fleche", -0.035, 0.552, 0.012, 0.0, ROUGE),
    ("INSERT_LOCK_1", "cercle", -0.060, 0.546, 0.0055, 0.0, ROUGE),
    ("INSERT_LOCK_2", "cercle", -0.010, 0.546, 0.0055, 0.0, ROUGE),
    ("INSERT_TOMBANTE_1", "cercle", TOMBANTES_X[0], 0.580, 0.0048, 0.0, (1.0, 0.45, 0.1)),
    ("INSERT_TOMBANTE_2", "cercle", TOMBANTES_X[1], 0.580, 0.0048, 0.0, (1.0, 0.45, 0.1)),
    ("INSERT_TOMBANTE_3", "cercle", TOMBANTES_X[2], 0.580, 0.0048, 0.0, (1.0, 0.45, 0.1)),
    ("INSERT_COFFRE", "fleche", 0.106, 0.615, 0.014, angle_vers(0.106, 0.615, 0.125, 0.665), (1.0, 0.8, 0.2)),
    ("INSERT_KICKBACK", "cercle", KICKBACK_X, 0.215, 0.0085, 0.0, (1.0, 0.35, 0.1)),
    ("INSERT_TOURBILLON", "cercle", 0.110, 0.415, 0.0065, 0.0, TURQUOISE),
    ("INSERT_POTEAU", "cercle", CX, 0.190, 0.0055, 0.0, ROUGE),
    ("INSERT_CIBLE_1", "cercle", -0.172, gf.CIBLES_Y[0], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_CIBLE_2", "cercle", -0.172, gf.CIBLES_Y[1], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_CIBLE_3", "cercle", -0.172, gf.CIBLES_Y[2], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_BONUS_2", "cercle", CX - 0.030, 0.300, 0.0070, 0.0, BLEU),
    ("INSERT_BONUS_3", "cercle", CX - 0.010, 0.325, 0.0070, 0.0, BLEU),
    ("INSERT_BONUS_4", "cercle", CX + 0.010, 0.325, 0.0070, 0.0, BLEU),
    ("INSERT_BONUS_5", "cercle", CX + 0.030, 0.300, 0.0070, 0.0, BLEU),
    ("INSERT_EXTRA", "cercle", CX, 0.375, 0.0105, 0.0, (1.0, 0.15, 0.5)),
    ("INSERT_TIR", "cercle", CX, 0.232, 0.0105, 0.0, ROUGE),
    ("INSERT_COULOIR_1", "cercle", -0.130, 0.915, 0.0065, 0.0, TURQUOISE),
    ("INSERT_COULOIR_2", "cercle", -0.080, 0.915, 0.0065, 0.0, TURQUOISE),
    ("INSERT_COULOIR_3", "cercle", -0.030, 0.915, 0.0065, 0.0, TURQUOISE),
] + [("INSERT_KRAKEN_%d" % (k + 1), "cercle", x, y, 0.0092, 0.0, VERT) for k, (x, y) in enumerate(lettres_kraken())]

LUMIERES = [
    ("LUMIERE_SLING_G", CX - 0.13, 0.300, (1.0, 0.8, 0.55)),
    ("LUMIERE_SLING_D", CX + 0.13, 0.300, (1.0, 0.8, 0.55)),
    ("LUMIERE_BUMPERS", -0.075, 0.770, (1.0, 0.65, 0.35)),
    ("LUMIERE_COULOIRS", -0.080, 0.950, (0.7, 0.95, 1.0)),
    ("LUMIERE_RAMPE", 0.085, 0.540, (1.0, 0.8, 0.5)),
    ("LUMIERE_ORBITE", -0.225, 0.600, (1.0, 0.7, 0.4)),
    ("LUMIERE_BAS", CX, 0.200, (1.0, 0.85, 0.7)),
    ("LUMIERE_COFFRE", 0.130, 0.700, (1.0, 0.75, 0.3)),
    ("LUMIERE_TOURBILLON", 0.110, 0.462, (0.4, 0.9, 1.0)),
]


def texture_plateau():
    W, H = 2048, 4096
    img = np.zeros((H, W, 3), dtype=np.float32)
    t = Toile(img, -W_PF / 2, W_PF / 2, 0.0, L_PF)
    n1 = fbm(H, W, 600, 103)
    n2 = fbm(H, W, 180, 107)
    n3 = fbm(H, W, 40, 109, 4)
    yy = np.linspace(L_PF, 0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, W, dtype=np.float32)[None, :]
    parchemin = np.array((0.62, 0.47, 0.26), np.float32)
    tache = np.array((0.36, 0.22, 0.09), np.float32)
    img[:] = parchemin
    img += (tache - parchemin) * (np.clip((n1 - 0.45) * 2.2, 0, 1) * 0.6 + np.clip((n3 - 0.55) * 3.0, 0, 1) * 0.25)[..., None]
    cote = 0.06 * np.sin(yy * 9.0 + n1 * 6.0) + (n2 - 0.5) * 0.14
    mer = np.clip(((-xx + 0.02) * 0.9 + (yy - 0.55) * 0.75 + cote) * 9.0, 0, 1)
    mer = np.maximum(mer, np.clip((yy - 0.78) * 8.0 + (n2 - 0.5) * 2.0, 0, 1))
    eau_p = np.array((0.03, 0.17, 0.22), np.float32)
    eau_c = np.array((0.06, 0.33, 0.36), np.float32)
    eau = eau_p + (eau_c - eau_p) * np.clip(n2 * 1.4 - 0.2, 0, 1)[..., None]
    img = img * (1 - mer[..., None]) + eau * mer[..., None]
    rivage = np.exp(-((mer - 0.5) ** 2) / 0.02)
    img += np.array((0.35, 0.3, 0.2), np.float32) * (rivage * 0.35)[..., None]
    vague = (np.sin((yy * 260.0 + np.sin(xx * 60.0) * 2.5 + n2 * 8.0)) > 0.93) * mer * 0.25
    img += np.array((0.6, 0.85, 0.85), np.float32) * vague[..., None]
    t.img = img
    t.lueur(-0.075, 0.775, 0.22, (0.05, 0.4, 0.3), 0.55)
    for k in range(7):
        a0 = math.radians(200 + k * 22)
        pts = []
        for s in np.linspace(0, 1, 40):
            r = 0.07 + s * 0.26
            a = a0 + math.sin(s * 5.0 + k) * 0.35 * s
            pts.append((-0.075 + r * math.cos(a), 0.775 + r * math.sin(a) * 1.15))
        for i in range(len(pts) - 1):
            ep = 0.016 * (1 - i / len(pts)) + 0.002
            t.segment(pts[i], pts[i + 1], ep, (0.05, 0.16, 0.10), 0.7)
        for i in range(4, len(pts) - 4, 4):
            t.disque(pts[i][0], pts[i][1], 0.0022, (0.35, 0.55, 0.35), alpha=0.6)
    cx, cy = CENTRE_KRAKEN
    t.anneau(cx, cy, 0.105, 0.0025, OR, 0.8)
    t.anneau(cx, cy, 0.112, 0.0010, OR, 0.6)
    for k in range(32):
        a = 2 * math.pi * k / 32
        r0 = 0.096 if k % 4 else 0.088
        t.segment((cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + 0.105 * math.cos(a), cy + 0.105 * math.sin(a)), 0.0012, OR, 0.8)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 2
        lg = 0.13 if k % 2 == 0 else 0.07
        pointe = (cx + lg * math.cos(a), cy + lg * math.sin(a))
        g = (cx + 0.016 * math.cos(a + 0.8), cy + 0.016 * math.sin(a + 0.8))
        d = (cx + 0.016 * math.cos(a - 0.8), cy + 0.016 * math.sin(a - 0.8))
        t.polygone([(cx, cy), g, pointe], (0.55, 0.36, 0.12) if k % 2 else (0.75, 0.55, 0.2), 0.75)
        t.polygone([(cx, cy), pointe, d], (0.25, 0.14, 0.05), 0.75)
    chemin = [(CX + 0.06, 0.16), (CX + 0.11, 0.26), (0.09, 0.36), (0.085, 0.47), (0.10, 0.56), (0.115, 0.625)]
    for i in range(len(chemin) - 1):
        a, b = Vector(chemin[i]), Vector(chemin[i + 1])
        n = int((b - a).length / 0.012)
        for k in range(n):
            if k % 2 == 0:
                p = a + (b - a) * (k / n)
                q = a + (b - a) * ((k + 0.6) / n)
                t.segment(tuple(p), tuple(q), 0.0022, (0.6, 0.05, 0.03), 0.8)
    for s in (-1, 1):
        t.segment((0.150 - 0.012, 0.712 - 0.012 * s), (0.150 + 0.012, 0.712 + 0.012 * s), 0.003, (0.65, 0.05, 0.03), 0.9)
    pont = np.clip((0.215 - yy) * 40.0, 0, 1) * (xx < X_LANCEUR)
    planches = 0.30 + 0.05 * np.sin(xx * 900.0 + n3 * 20.0) + 0.04 * (n3 - 0.5)
    joint = (np.abs(((xx + 0.3) % 0.045) - 0.0225) > 0.0215).astype(np.float32)
    bois = np.stack([planches * 0.62, planches * 0.38, planches * 0.18], -1) * (1 - joint * 0.6)[..., None]
    img[:] = img * (1 - pont[..., None]) + bois * pont[..., None]
    t.img = img
    for k in range(10):
        x = -0.235 + k * 0.045
        for y in (0.04, 0.12, 0.19):
            if x < X_LANCEUR - 0.01:
                t.disque(x + 0.022, y, 0.0018, (0.15, 0.12, 0.1), alpha=0.9)
    t.polygone([(X_LANCEUR, 0.0), (W_PF / 2, 0.0), (W_PF / 2, 0.80), (X_LANCEUR, 0.80)], (0.12, 0.07, 0.03), 0.9)
    for k in range(40):
        y = 0.01 + k * 0.02
        t.segment((X_LANCEUR + 0.008, y), (W_PF / 2 - 0.008, y + 0.012), 0.0045, (0.75, 0.6, 0.35), 0.8)
    for pts in (gf.GUIDE_G, gf.GUIDE_D):
        dec = [(p[0] + (0.012 if pts is gf.GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        t.polyligne(dec, 0.0022, OR, 0.9)
    for s in (gf.SLING_G, gf.SLING_D):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        t.polygone(grand, (0.08, 0.03, 0.02), 0.85)
        t.polyligne(grand, 0.0025, OR, 0.9, ferme=True)
    t.polyligne([(p[0] + 0.010, p[1]) for p in gf.ORBITE], 0.0022, OR, 0.8)
    pirate_riche.peindre(t)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        if forme in ("pas", "croix"):
            pts = pirate_riche.forme(forme, x, y, s * 1.3, rot)
            t.polygone(pts, (0.02, 0.01, 0.0), 0.85)
            t.lueur(x, y, s * 3.5, tuple(c * 0.5 for c in coul), 0.3)
            continue
        if forme == "fleche":
            pts = forme_fleche(x, y, s * 1.35, rot)
            t.polygone(pts, (0.02, 0.01, 0.0), 0.85)
            t.polyligne(pts, 0.0018, OR, 0.95, ferme=True)
        else:
            t.disque(x, y, s * 1.65, (0.02, 0.01, 0.0), alpha=0.85)
            t.anneau(x, y, s * 1.65, 0.0018, OR, 0.95)
        t.lueur(x, y, s * 4.5, tuple(c * 0.5 for c in coul), 0.35)
    for bx, by in gf.BUMPERS:
        t.disque(bx, by, 0.046, (0.02, 0.05, 0.05), alpha=0.7)
        t.anneau(bx, by, 0.046, 0.0016, OR, 0.8)
    t.polygone([(-0.085, 0.588), (0.015, 0.588), (0.015, 0.612), (-0.085, 0.612)], (0.05, 0.02, 0.0), 0.9)
    t.polyligne([(-0.085, 0.588), (0.015, 0.588), (0.015, 0.612), (-0.085, 0.612)], 0.0015, OR, 0.9, ferme=True)
    t.polyligne(arche_points(64, 0.02), 0.0020, OR, 0.55)
    for x in gf.COULOIRS_X:
        t.segment((x, 0.900), (x, 0.990), 0.004, (0.0, 0.0, 0.0), 0.6)
    t.polyligne([(-0.256, 0.06), (-0.214, 0.06), (-0.214, 0.20), (-0.256, 0.20)], 0.0015, OR, 0.6)
    grain = (fbm(H, W, 6, 199, 2) - 0.5) * 0.035
    img += grain[..., None]
    bord = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    img *= (0.55 + 0.45 * np.clip(bord / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_pirate", img)


def texture_flanc():
    H, W = 768, 2048
    img, t = dp.peinture(H, W, 141, 0.56, (0.35, 0.2), (1.55, 0.62, 0.42, 0.05), (2.25, 0.5, 0.16))
    asp = W / H
    t.polyligne([(0.02, 0.03), (asp - 0.02, 0.03), (asp - 0.02, 0.97), (0.02, 0.97)], 0.012, OR, 0.95, ferme=True)
    t.polyligne([(0.045, 0.06), (asp - 0.045, 0.06), (asp - 0.045, 0.94), (0.045, 0.94)], 0.004, OR, 0.7, ferme=True)
    return sauver_image("flanc_pirate", t.img)


def texture_fronton():
    H, W = 1024, 962
    asp = W / H
    img, t = dp.peinture(H, W, 161, 0.66, (0.2, 0.42), (0.40, 0.80, 0.30, -0.06), (0.70, 0.66, 0.12), titre_sombre=0.36)
    t.polyligne([(0.012, 0.012), (asp - 0.012, 0.012), (asp - 0.012, 0.988), (0.012, 0.988)], 0.012, OR, 0.95, ferme=True)
    return sauver_image("fronton_pirate", t.img)


def texture_tablier():
    W, H = 1024, 256
    n = fbm(H, W, 30, 171, 4)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    v = 0.28 + 0.06 * np.sin(xx * 140 + n * 12) + (n - 0.5) * 0.08
    img = np.stack([v * 0.62, v * 0.40, v * 0.2], -1).astype(np.float32)
    img = np.broadcast_to(img, (H, W, 3)).copy()
    t = Toile(img, 0, 1, 0, 1)
    for k in range(1, 6):
        t.segment((0, k / 6), (1, k / 6), 0.004, (0.08, 0.05, 0.02), 0.8)
    t.polyligne([(0.01, 0.06), (0.99, 0.06), (0.99, 0.94), (0.01, 0.94)], 0.010, OR, 0.9, ferme=True)
    return sauver_image("tablier_pirate", img)


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for x in range(W):
        h = int(28 + math.sin(x * 0.18) * 1.2)
        for y in range(h, H):
            if (x + y) % 3 == 0:
                grille[y][x] = (0.05, 0.3, 0.45)
        grille[h][x] = (0.5, 0.8, 1.0)
    s = "ABORDAGE"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 3, (1.0, 0.35, 0.12), 2)
    s = "3,125,400"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s)) // 2, 20, (1.0, 0.75, 0.25))
    C = 8
    img = np.zeros((H * C, W * C, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    d = np.sqrt((xx - C / 2 + 0.5) ** 2 + (yy - C / 2 + 0.5) ** 2)
    pt = np.clip((C * 0.42 - d) / 1.0, 0, 1)[..., None]
    for y in range(H):
        for x in range(W):
            c = np.array(grille[y][x], np.float32)
            if c.sum() == 0:
                c = np.array((0.045, 0.018, 0.006), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_pirate", img)


def texture_bois_tonneau():
    W, H = 512, 256
    n = fbm(H, W, 20, 181, 4)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    douelle = (np.abs(((xx * 16) % 1.0) - 0.5) > 0.46).astype(np.float32)
    v = 0.35 + 0.08 * np.sin(np.linspace(0, 1, H)[:, None] * 60 + n * 10) + (n - 0.5) * 0.1
    img = np.stack([v * 0.75, v * 0.45, v * 0.2], -1) * (1 - douelle * 0.7)[..., None]
    return sauver_image("bois_tonneau", img.astype(np.float32))


def materiaux():
    tex = {
        "pf": texture_plateau(), "flanc": texture_flanc(), "fronton": texture_fronton(),
        "tablier": texture_tablier(), "carte": gf.texture_carte(), "grille": gf.texture_grille(),
        "ecran": texture_ecran(), "tonneau": texture_bois_tonneau(), "atlas": atlas_pirate.texture_atlas(),
    }
    return {
        "plateau": mat("plateau_pirate", rugo=0.2, coat=1.0, image=tex["pf"]),
        "bois": mat("bois_contreplaque", (0.42, 0.28, 0.16), rugo=0.6),
        "caisse": mat("caisse_acajou", (0.075, 0.025, 0.012), rugo=0.32, coat=0.8),
        "flanc": mat("flanc_pirate", rugo=0.3, coat=0.8, image=tex["flanc"]),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("laiton_satine", (0.85, 0.62, 0.32), metal=1.0, rugo=0.3),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.022), metal=0.7, rugo=0.42),
        "anodise": mat("laiton_poli", (0.95, 0.72, 0.38), metal=1.0, rugo=0.15),
        "caoutchouc": mat("caoutchouc_blanc", (0.85, 0.85, 0.82), rugo=0.75),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": mat("plastique_creme", (0.85, 0.8, 0.68), rugo=0.25),
        "batte": mat("batte_ivoire", (0.95, 0.9, 0.78), rugo=0.22),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_acrylique", (1.0, 0.72, 0.4), rugo=0.03, alpha=0.34),
        "rampe_ambre": mat("rampe_ambre", (0.35, 0.95, 0.85), rugo=0.03, alpha=0.32),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "spinner": mat("spinner_metal", (0.85, 0.85, 0.88), metal=1.0, rugo=0.15),
        "plast_rouge": mat("plastique_rouge", (0.9, 0.08, 0.03), rugo=0.15, alpha=0.85, emission=(0.9, 0.06, 0.02), force=0.4),
        "plast_mer": mat("plastique_mer", (0.05, 0.55, 0.6), rugo=0.15, alpha=0.82, emission=(0.03, 0.5, 0.55), force=0.4),
        "or_deco": mat("dorure", (1.0, 0.72, 0.3), metal=1.0, rugo=0.2, emission=(1.0, 0.6, 0.2), force=0.4),
        "blanc_texte": mat("texte_creme", (0.95, 0.9, 0.78), rugo=0.3, emission=(1.0, 0.92, 0.75), force=0.6),
        "tablier": mat("tablier_pirate", rugo=0.4, image=tex["tablier"]),
        "carte": mat("carte_regles", rugo=0.6, image=tex["carte"]),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex["grille"]),
        "fronton": mat("fronton_pirate", image=tex["fronton"], image_emission=True, force=2.2, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex["ecran"], image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_or", (1.0, 0.75, 0.3), metal=0.6, rugo=0.2, emission=(1.0, 0.6, 0.15), force=2.2),
        "cible": mat("cible_jaune", (1.0, 0.82, 0.05), rugo=0.3, emission=(1.0, 0.7, 0.0), force=0.15),
        "tombante": mat("tombante_rouge", (0.75, 0.05, 0.03), rugo=0.3, emission=(0.8, 0.05, 0.02), force=0.25),
        "tonneau": mat("bois_tonneau", rugo=0.55, image=tex["tonneau"]),
        "bois_galion": mat("bois_galion", (0.22, 0.1, 0.04), rugo=0.5),
        "bois_clair": mat("bois_clair", (0.5, 0.3, 0.12), rugo=0.45),
        "voile": mat("voile", (0.92, 0.86, 0.7), rugo=0.85),
        "pavillon": mat("pavillon_noir", (0.02, 0.02, 0.02), rugo=0.7),
        "piece": mat("pieces_or", (1.0, 0.75, 0.25), metal=1.0, rugo=0.12, emission=(1.0, 0.6, 0.15), force=0.6),
        "feu_canon": mat("feu_canon", (1.0, 0.5, 0.1), rugo=0.4, emission=(1.0, 0.45, 0.08), force=0.0),
        "bumper_corps": mat("bumper_corps", (0.92, 0.92, 0.9), rugo=0.25),
        "bumper_rouge": mat("chapeau_tonneau_rouge", (1.0, 0.2, 0.03), rugo=0.12, alpha=0.93, emission=(1.0, 0.25, 0.02), force=5.0),
        "bumper_bleu": mat("chapeau_tonneau_vert", (0.1, 1.0, 0.5), rugo=0.12, alpha=0.93, emission=(0.1, 1.0, 0.45), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.2), rugo=0.15, emission=(0.1, 1.0, 0.2), force=2.0),
        "bouton_bleu": mat("bouton_or", (1.0, 0.7, 0.2), rugo=0.15, alpha=0.9, emission=(1.0, 0.6, 0.1), force=1.5),
        "flash_rouge": mat("lanterne_orange", (1.0, 0.45, 0.08), rugo=0.1, alpha=0.85, emission=(1.0, 0.45, 0.05), force=3.0),
        "flash_bleu": mat("lanterne_verte", (0.2, 1.0, 0.4), rugo=0.1, alpha=0.85, emission=(0.15, 1.0, 0.35), force=3.0),
        "pommeau": mat("pommeau_lanceur", (0.9, 0.6, 0.1), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": mat("plastiques_peints", rugo=0.2, coat=0.8, image=tex["atlas"], image_emission=True, force=0.35),
        "art_lumineux": mat("tourbillon_lumineux", rugo=0.15, coat=1.0, image=tex["atlas"], image_emission=True, force=1.6),
        "ara_rouge": mat("ara_rouge", (0.55, 0.02, 0.01), rugo=0.5),
        "ara_bleu": mat("ara_bleu", (0.02, 0.07, 0.45), rugo=0.5),
        "ara_jaune": mat("ara_jaune", (0.8, 0.5, 0.02), rugo=0.5),
        "bec": mat("bec", (0.06, 0.055, 0.05), rugo=0.4),
        "kraken": mat("peau_kraken", (0.08, 0.32, 0.16), rugo=0.35, coat=0.6),
        "ventouse": mat("ventouses", (0.85, 0.55, 0.5), rugo=0.4),
        "os": mat("os_ivoire", (0.88, 0.82, 0.68), rugo=0.45),
        "noir_creux": mat("noir_creux", (0.01, 0.005, 0.0), rugo=0.9),
        "fer_noir": mat("fer_forge", (0.06, 0.055, 0.05), metal=0.85, rugo=0.45),
        "sable": mat("sable", (0.78, 0.62, 0.36), rugo=0.9),
        "rocher": mat("rocher", (0.25, 0.23, 0.22), rugo=0.8),
        "palmier": mat("tronc_palmier", (0.35, 0.22, 0.1), rugo=0.8),
        "feuille": mat("palmes", (0.12, 0.45, 0.12), rugo=0.5),
        "corde": mat("corde_chanvre", (0.36, 0.25, 0.12), rugo=0.85),
        "verre_lanterne": mat("verre_lanterne", (1.0, 0.6, 0.2), rugo=0.1, alpha=0.9, emission=(1.0, 0.55, 0.15), force=4.0),
    }


def construire():
    global INSERTS
    INSERTS = pirate_riche.inserts(INSERTS)
    gf.remise_a_zero()
    gf.MATS.clear()
    gf.MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.TITRE_1 = TITRE_1
    gf.TITRE_2 = TITRE_2
    gf.ORBITE = [(-0.200, 0.535), (-0.200, 0.69), (-0.193, 0.745), (-0.178, 0.79)]
    M = materiaux()
    racine = vide("FLIPPER")
    gf.construire_caisse(racine, M)
    gf.construire_fronton(racine, M)
    decor_caisse(racine, M)
    plateau = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
    plateau.rotation_euler = (gf.PENTE, 0, 0)
    construire_plateau(plateau, M)
    return racine


def construire_plateau(P, M):
    COL = gf.MAT_COL
    w2 = W_PF / 2
    bm = bm_prisme([(-w2, 0), (w2, 0), (w2, L_PF), (-w2, L_PF)], -0.0127, 0.0)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > 0.9 else 1
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + w2) / W_PF, l.vert.co.y / L_PF)
    objet_bm("PLATEAU_BOIS", bm, [M["plateau"], M["bois"]], P)
    prisme("COL_PLATEAU", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], -0.03, 0.0, COL, P, lisse=None)
    prisme("COL_VITRE", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], gf.RETRAIT_VITRE - 0.012, gf.RETRAIT_VITRE + 0.01, COL, P, lisse=None)
    vide("REPERE_BAS", (0, 0, 0), P)
    vide("REPERE_HAUT", (0, L_PF, 0), P)
    vide("REPERE_DROITE", (w2, 0, 0), P)
    bord_ext = [(-w2 - 0.003, -0.02)] + arche_points(56, -0.003) + [(w2 + 0.003, -0.02)]
    prisme("COL_BORDS", gf.contour_epais(bord_ext, 0.012), -0.005, 0.10, COL, P, lisse=None)
    mur("ARCHE", arche_points(56, 0.0035)[4:-4], 0.0015, 0.045, M["chrome_satin"], P, collision=False)
    prisme("BORD_BOIS_G", [(-w2 - 0.01, 0), (-w2, 0), (-w2, L_PF), (-w2 - 0.01, L_PF)], 0, gf.RETRAIT_VITRE, M["caisse"], P, lisse=None)
    prisme("BORD_BOIS_D", [(w2, 0), (w2 + 0.01, 0), (w2 + 0.01, L_PF), (w2, L_PF)], 0, gf.RETRAIT_VITRE, M["caisse"], P, lisse=None)
    prisme("BORD_BOIS_H", [(-w2, L_PF), (w2, L_PF), (w2, L_PF + 0.01), (-w2, L_PF + 0.01)], 0, gf.RETRAIT_VITRE, M["caisse"], P, lisse=None)
    for s in (-1, 1):
        mur("RAIL_BILLE_%s" % ("G" if s < 0 else "D"), [(s * (w2 - 0.0012), 0.0), (s * (w2 - 0.0012), gf.CENTRE_ARCHE[1] - 0.01)], 0.0015, 0.04, M["chrome_satin"], P, collision=False)
    prisme("COL_FOND", [(-w2, -0.03), (X_LANCEUR, -0.03), (X_LANCEUR, -0.012), (-w2, -0.012)], -0.005, 0.10, COL, P, lisse=None)
    mur("MUR_LANCEUR", [(X_LANCEUR, -0.01), (X_LANCEUR, 0.80)], 0.007, MUR_H, M["caisse"], P)
    boite("MUR_LANCEUR_CAPOT", 0.009, 0.81, 0.003, (X_LANCEUR, 0.395, MUR_H + 0.0015), M["chrome_satin"], P, biseau=0.001)
    prisme("COL_BUTEE", [(X_LANCEUR, 0.080), (w2, 0.080), (w2, 0.095), (X_LANCEUR, 0.095)], -0.005, 0.05, COL, P, lisse=None)
    vide("DEPART_BILLE", ((X_LANCEUR + w2) / 2 + 0.002, 0.095 + RAYON_BILLE + 0.002, RAYON_BILLE + 0.001), P)
    construire_lanceur(P, M)
    mur("ORBITE", gf.ORBITE, 0.007, MUR_H, M["caisse"], P)
    boite("ORBITE_CAPOT", 0.009, gf.ORBITE[1][1] - gf.ORBITE[0][1], 0.003, (-0.200, (gf.ORBITE[0][1] + gf.ORBITE[1][1]) / 2, MUR_H + 0.0015), M["chrome_satin"], P, biseau=0.001)
    for nom, pts in (("GUIDE_G", gf.GUIDE_G), ("GUIDE_D", gf.GUIDE_D)):
        mur(nom, pts, 0.006, MUR_H, M["chrome_satin"], P)
        poteau(nom + "_POTEAU", pts[0], P, M)
        poteau(nom + "_POTEAU_B", pts[1], P, M)
    construire_sling("SLING_G", gf.SLING_G, M["plast_rouge"], P, M)
    construire_sling("SLING_D", gf.SLING_D, M["plast_mer"], P, M)
    for i, x in enumerate(gf.COULOIRS_X):
        mur("COULOIR_%d" % (i + 1), [(x, 0.925), (x, 0.962 if i == 0 else 0.975)], 0.006, 0.030, M["chrome_satin"], P)
        poteau("COULOIR_%d_POTEAU" % (i + 1), (x, 0.925), P, M, h=0.032)
    for i, (x, y) in enumerate(gf.BUMPERS):
        construire_tonneau(i + 1, x, y, M["bumper_rouge"] if i != 1 else M["bumper_bleu"], P, M)
    for i, y in enumerate(gf.CIBLES_Y):
        construire_cible(i + 1, -0.1955, y, P, M)
    for i, x in enumerate((-0.13, -0.08, -0.03)):
        vide("CAPTEUR_COULOIR_%d" % (i + 1), (x, 0.950, RAYON_BILLE), P)
    vide("CAPTEUR_ORBITE", (-0.205, 0.93, RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE", (gf.FIL_PTS[2][0], gf.FIL_PTS[2][1], gf.FIL_PTS[2][2] + RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE_G", (gf.FIL_G_PTS[2][0], gf.FIL_G_PTS[2][1], gf.FIL_G_PTS[2][2] + RAYON_BILLE), P)
    vide("CAPTEUR_SPINNER", (gf.SPINNER[0], gf.SPINNER[1], RAYON_BILLE), P)
    vide("CAPTEUR_KICKBACK", (KICKBACK_X, 0.150, RAYON_BILLE), P)
    R, F = gf.RAMPE_PTS, gf.FIL_PTS
    construire_rampe(P, M, "", R, F, [(R[2], 0.028), (R[3], -0.028), (R[4], 0.028), (R[5], -0.028), (F[1], 0.028), (F[2], -0.028), (F[3], 0.028)])
    RG, FG = gf.RAMPE_G_PTS, gf.FIL_G_PTS
    construire_rampe(P, M, "_G", RG, FG, [(RG[3], 0.028), (RG[4], 0.03), (RG[5], 0.0), (FG[1], -0.022), (FG[2], -0.022)], mat_rampe=M["rampe_ambre"])
    gf.pied_fil_g(P, M, [(-0.203, 0.419), (-0.150, 0.419), (-0.150, 0.500), (-0.203, 0.462)])
    gf.pied_fil_d(P, M)
    gf.coin_batte_dh(PIVOT_DH, P, M)
    for i, (x, y, d) in enumerate((TROU_COFFRE, TROU_CALE)):
        construire_trou(i + 1, x, y, d, P, M)
    construire_coffre(P, M)
    construire_tombantes(P, M)
    construire_spinner(P, M)
    construire_battes(P, M)
    construire_kickback(P, M)
    gf.construire_tablier(P, M)
    construire_plastiques(P, M)
    construire_galion(P, M)
    construire_lanternes(P, M)
    jouets_plateau(P, M)
    pirate_riche.enrichir(P, M)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        pts = pirate_riche.forme(forme, x, y, s, rot)
        m = mat("insert_" + nom.lower(), coul, rugo=0.08, emission=coul, force=4.0, alpha=1.0)
        prisme(nom, pts, -0.001, 0.0004, m, P, lisse=None)
    for nom, x, y, coul in LUMIERES:
        vide(nom, (x, y, 0.012), P)
    textes(P, M)


def textes(P, M):
    B = M["blanc_texte"]
    texte("TEXTE_TITRE_1", TITRE_1, 0.016, (0.118, 0.565, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.026, (0.118, 0.536, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_CALE", "CALE", 0.0062, (-0.035, 0.532, 0.0003), B, P)
    texte("TEXTE_COFFRE", "COFFRE", 0.0058, (0.098, 0.594, 0.0003), B, P, rot=(0, 0, angle_vers(0.106, 0.615, 0.125, 0.665)))
    texte("TEXTE_JACKPOT", "JACKPOT", 0.0058, (0.045, 0.450, 0.0003), B, P)
    texte("TEXTE_TIR", "SHOOT AGAIN", 0.0075, (CX, 0.212, 0.0003), B, P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0065, (CX, 0.392, 0.0003), B, P)
    texte("TEXTE_RAMPE", "RAMPE", 0.009, (0.045, 0.335, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE", "ORBITE", 0.0085, (-0.2285, 0.345, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_KICKBACK", "KICKBACK", 0.0062, (KICKBACK_X, 0.245, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    for i, c in enumerate("CAP"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, ((-0.13, -0.08, -0.03)[i], 0.893, 0.0003), B, P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.300), (CX - 0.01, 0.325), (CX + 0.01, 0.325), (CX + 0.03, 0.300))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0055, (x, y - 0.0125, 0.0003), B, P)
    noir = mat("texte_noir", (0.02, 0.01, 0.0), rugo=0.4)
    for k, (x, y) in enumerate(lettres_kraken()):
        texte("TEXTE_KRAKEN_%d" % (k + 1), "KRAKEN"[k], 0.0105, (x, y - 0.0038, 0.0006), noir, P)


def construire_tonneau(i, x, y, m_chapeau, P, M):
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["noir_mat"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    bm = bmesh.new()
    profil = [(0.0235, 0.004), (0.0265, 0.012), (0.0280, 0.022), (0.0265, 0.032), (0.0235, 0.040)]
    anneaux = []
    seg = 40
    for r, z in profil:
        anneaux.append([bm.verts.new((x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    uvl = bm.loops.layers.uv.new("UVMap")
    for a in range(len(anneaux) - 1):
        for k in range(seg):
            f = bm.faces.new((anneaux[a][k], anneaux[a][(k + 1) % seg], anneaux[a + 1][(k + 1) % seg], anneaux[a + 1][k]))
            for l, (u, v) in zip(f.loops, ((k, a), (k + 1, a), (k + 1, a + 1), (k, a + 1))):
                l[uvl].uv = (u / seg, v / (len(anneaux) - 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    objet_bm(nom + "_CORPS", bm, M["tonneau"], P)
    for k, (r, z) in enumerate(((0.0255, 0.010), (0.0282, 0.022), (0.0255, 0.034))):
        tore("%s_CERCLAGE_%d" % (nom, k), r, 0.0013, (x, y, z), M["chrome_satin"], P)
    cylindre(nom + "_CHAPEAU", 0.024, 0.010, (x, y, 0.040), m_chapeau, P, segments=48, r2=0.022, biseau=0.003)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.014), M["chrome"], P)
    texte(nom + "_LOGO", "1000", 0.007, (x, y, 0.0502), M["blanc_texte"], P)


def construire_coffre(P, M):
    x, y, d = TROU_COFFRE
    ang = math.atan2(d[0], -d[1])
    rot = Matrix.Rotation(ang, 4, "Z")
    centre = Vector((x, y)) - Vector(d).normalized() * 0.036
    base = vide("COFFRE", (centre.x, centre.y, 0.0), P)
    base.rotation_euler = (0, 0, ang)
    boite("COFFRE_CAISSE", 0.054, 0.032, 0.024, (0, 0, 0.012), M["bois_galion"], base, biseau=0.0015)
    for k, xx in enumerate((-0.022, 0.0, 0.022)):
        boite("COFFRE_FERRURE_%d" % k, 0.004, 0.0335, 0.0245, (xx, 0, 0.012), M["chrome_satin"], base, biseau=0.0006)
    boite("COFFRE_SERRURE", 0.008, 0.002, 0.009, (0, -0.0168, 0.017), M["anodise"], base, biseau=0.0006)
    for k in range(18):
        a = k * 2.399
        r = 0.003 + (k % 6) * 0.003
        cylindre("COFFRE_PIECE_%d" % k, 0.0042, 0.0012, (math.cos(a) * r * 1.6, math.sin(a) * r * 0.6, 0.0245 + (k % 3) * 0.0012), M["piece"], base, segments=16)
    for k in range(4):
        sphere("COFFRE_PERLE_%d" % k, 0.0024, (-0.015 + k * 0.01, 0.006, 0.026), M["bumper_rouge"] if k % 2 else M["bumper_bleu"], base, seg=12, anneaux=8)
    charniere = vide("COFFRE_COUVERCLE", (0, 0.016, 0.024), base)
    bm = bmesh.new()
    seg = 10
    cotes = []
    for s in (-1, 1):
        cotes.append([bm.verts.new((s * 0.027, -0.016 + 0.016 - 0.016 * math.cos(math.pi * k / seg) - 0.016, 0.012 * math.sin(math.pi * k / seg))) for k in range(seg + 1)])
    for k in range(seg):
        bm.faces.new((cotes[0][k], cotes[0][k + 1], cotes[1][k + 1], cotes[1][k]))
    bm.faces.new(cotes[0][::-1])
    bm.faces.new(cotes[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    objet_bm("COFFRE_COUVERCLE_BOIS", bm, M["bois_galion"], charniere)
    for k, xx in enumerate((-0.022, 0.0, 0.022)):
        bm = bmesh.new()
        arc = [bm.verts.new((xx - 0.002, -0.016 - 0.0165 * math.cos(math.pi * j / seg), 0.0125 * math.sin(math.pi * j / seg))) for j in range(seg + 1)]
        arc2 = [bm.verts.new((xx + 0.002, -0.016 - 0.0165 * math.cos(math.pi * j / seg), 0.0125 * math.sin(math.pi * j / seg))) for j in range(seg + 1)]
        for j in range(seg):
            bm.faces.new((arc[j], arc[j + 1], arc2[j + 1], arc2[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        objet_bm("COFFRE_COUVERCLE_FER_%d" % k, bm, M["chrome_satin"], charniere)
    prisme("COL_COFFRE", [tuple(Vector((x, y)) - Vector(d).normalized() * 0.036 + (rot @ Vector((px, py, 0))).to_2d()) for px, py in ((-0.029, -0.018), (0.029, -0.018), (0.029, 0.018), (-0.029, 0.018))], -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_tombantes(P, M):
    y = TOMBANTES_Y
    boite("TOMBANTES_FENTE", 0.10, 0.014, 0.0008, (-0.035, y, 0.0002), M["noir_mat"], P)
    for i, x in enumerate(TOMBANTES_X):
        nom = "TOMBANTE_%d" % (i + 1)
        o = boite(nom, 0.024, 0.005, 0.026, (x, y, 0.013), M["tombante"], P, biseau=0.0012)
        texte(nom + "_EMBLEME", "X", 0.012, (x, y - 0.0027, 0.011), M["blanc_texte"], o, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.0125, y - 0.004), (x + 0.0125, y - 0.004), (x + 0.0125, y + 0.004), (x - 0.0125, y + 0.004)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for s in (-1, 1):
        x = -0.035 + s * 0.050
        poteau("TOMBANTES_POTEAU_%d" % (s + 1), (x, y), P, M, h=0.03)
        prisme("COL_TOMBANTES_BORD_%d" % (s + 1), gf.contour_epais([(x, y - 0.004), (x, y + 0.004)], 0.004), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_spinner(P, M):
    x, y = gf.SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.024, y, 0), M["chrome_satin"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.050, (x - 0.025, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    bm = bm_boite(0.040, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1)
    objet_bm("SPINNER_PLAQUE", bm, M["anodise"], v)
    texte("SPINNER_MOTIF", "X", 0.012, (0, -0.0009, -0.0115), M["tombante"], v, rot=(math.pi / 2, 0, 0))


def construire_battes(P, M):
    for nom, piv, rot, lg in (("BATTE_G", gf.PIVOT_G, math.radians(-28), 0.075), ("BATTE_D", gf.PIVOT_D, math.radians(180 + 28), 0.075),
                              ("BATTE_DH", PIVOT_DH, math.radians(180 + 28), 0.056)):
        bm = bm_prisme(forme_batte(longueur=lg, r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
        bm2 = bm_prisme(forme_batte(longueur=lg), 0.0085, 0.0165, biseau=0.002)
        me_tmp = bpy.data.meshes.new("tmp")
        bm2.to_mesh(me_tmp)
        bm2.free()
        n0 = len(bm.faces)
        bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        bm.faces.ensure_lookup_table()
        for k, f in enumerate(bm.faces):
            f.material_index = 0 if k < n0 else 1
        o = objet_bm(nom, bm, [M["batte"], M["caoutchouc_noir"]], P, lisse=35, loc=(piv[0], piv[1], 0.0), rot=(0, 0, rot))
        cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), M["anodise"], o, segments=16)
        texte(nom + "_MARQUE", "KRAKEN" if lg > 0.06 else "OR", 0.0055, (lg * 0.45, 0, 0.0228), M["tombante"], o)


def construire_kickback(P, M):
    k = vide("KICKBACK", (KICKBACK_X, 0.090, 0.0), P)
    cylindre("KICKBACK_TIGE", 0.004, 0.03, (0, -0.012, 0.010), M["chrome"], k, segments=16, axe="Y")
    cylindre("KICKBACK_TETE", 0.0085, 0.006, (0, 0.016, 0.010), M["caoutchouc_noir"], k, segments=20, axe="Y", biseau=0.0015)
    boite("KICKBACK_GUIDE", 0.024, 0.014, 0.02, (KICKBACK_X, 0.098, 0.01), M["chrome_satin"], P, biseau=0.002)


def construire_plastiques(P, M):
    for nom, tri, cellule in (("PLASTIQUE_SLING_G", gf.SLING_G, "kraken"), ("PLASTIQUE_SLING_D", gf.SLING_D, "galion")):
        cx = sum(p[0] for p in tri) / 3
        cy = sum(p[1] for p in tri) / 3
        contour = [tuple(Vector(p) + (Vector(p) - Vector((cx, cy))).normalized() * 0.016) for p in tri]
        dp.plaque_art(nom, contour, 0.046, 0.049, cellule, M["art"], P)
    dp.plaque_art("PLASTIQUE_GUIDE_G", [(-0.252, 0.292), (-0.194, 0.292), (-0.194, 0.392), (-0.218, 0.400), (-0.252, 0.392)], 0.046, 0.049, "pavillon", M["art"], P)
    dp.plaque_art("PLASTIQUE_GUIDE_D", [(0.156, 0.292), (0.214, 0.292), (0.214, 0.392), (0.180, 0.400), (0.156, 0.392)], 0.046, 0.049, "crane", M["art"], P)
    dp.plaque_art("PLASTIQUE_ORBITE", [(-0.240, 0.640), (-0.188, 0.640), (-0.186, 0.770), (-0.214, 0.792), (-0.240, 0.770)], 0.046, 0.049, "carte", M["art"], P)
    for k, (x, y) in enumerate(((-0.212, 0.300), (2 * CX + 0.212, 0.300), (-0.200, 0.650), (-0.193, 0.745))):
        poteau("PLASTIQUE_ENTRETOISE_%d" % k, (x, y), P, M, h=0.046)
    vague = []
    for k in range(25):
        x = -0.168 + k * (0.178 / 24)
        vague.append((x, 0.984 + 0.006 * math.sin(k * 0.9)))
    vague += [(0.010, 1.003), (-0.168, 1.003)]
    prisme("PLASTIQUE_VAGUE", vague, 0.036, 0.040, M["plast_mer"], P, biseau=0.001)


def construire_galion(P, M):
    gx, gy, gz = GALION_POS
    for k, x in enumerate((gx - 0.045, gx + 0.045)):
        cylindre("GALION_SUPPORT_%d" % k, 0.0025, gz + 0.002, (x, gy, 0.0), M["chrome_satin"], P, segments=10)
    g = vide("GALION", (gx, gy, gz), P)
    g.scale = ECHELLE_GALION
    plafond = (gf.RETRAIT_VITRE - 0.006 - gz) / ECHELLE_GALION[2]
    bm = bmesh.new()
    sections = []
    n = 14
    for i in range(n + 1):
        u = i / n
        xx = -0.075 + u * 0.15
        largeur = 0.020 * math.sin(math.pi * (0.08 + u * 0.84)) ** 0.6
        haut = 0.016 + 0.010 * (1 - u) ** 3 + 0.004 * u ** 4
        fond = 0.002 + 0.006 * (abs(u - 0.5) * 2) ** 3
        sec = [bm.verts.new((xx, -largeur, haut)), bm.verts.new((xx, -largeur * 0.92, fond + 0.004)),
               bm.verts.new((xx, 0.0, fond)), bm.verts.new((xx, largeur * 0.92, fond + 0.004)), bm.verts.new((xx, largeur, haut))]
        sections.append(sec)
    for i in range(n):
        for j in range(4):
            bm.faces.new((sections[i][j], sections[i + 1][j], sections[i + 1][j + 1], sections[i][j + 1]))
    bm.faces.new(sections[0])
    bm.faces.new(sections[-1][::-1])
    pont = [sections[i][0] for i in range(n + 1)] + [sections[i][4] for i in range(n, -1, -1)]
    bm.faces.new(pont)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    objet_bm("GALION_COQUE", bm, M["bois_galion"], g)
    boite("GALION_CHATEAU", 0.028, 0.036, 0.010, (-0.058, 0, 0.026), M["bois_clair"], g, biseau=0.001)
    boite("GALION_LISSE", 0.15, 0.041, 0.0015, (0, 0, 0.0145), M["chrome_satin"], g)
    for k, x in enumerate((-0.04, -0.012, 0.016, 0.044)):
        cylindre("GALION_CANON_%d" % k, 0.0017, 0.010, (x, -0.029, 0.011), M["noir_mat"], g, segments=10, axe="Y")
    for k, x in enumerate((-0.026, 0.030)):
        sphere("CANON_FEU_%d" % (k + 1), 0.0028, (x, -0.0295, 0.011), M["feu_canon"], g, seg=12, anneaux=8)
    cylindre("GALION_BEAUPRE", 0.0012, 0.04, (0.07, 0, 0.018), M["bois_clair"], g, segments=8, axe="X")
    bpy.data.objects["GALION_BEAUPRE"].rotation_euler = (0, math.radians(-20), 0)
    for k, (x, h) in enumerate(((-0.035, 0.050), (0.005, 0.060), (0.042, 0.046))):
        h = min(h, plafond - 0.012)
        cylindre("GALION_MAT_%d" % k, 0.0013, h, (x, 0, 0.012), M["bois_clair"], g, segments=8)
        for j, (z0, lv) in enumerate(((0.018, 0.020), (0.034, 0.016))):
            if z0 + 0.013 > h:
                continue
            bm = bmesh.new()
            nx = 6
            ny = 4
            grille = []
            for a in range(ny + 1):
                ligne = []
                for b in range(nx + 1):
                    u = b / nx
                    v = a / ny
                    gonfle = math.sin(math.pi * u) * math.sin(math.pi * v) * 0.005 + 0.001
                    ligne.append(bm.verts.new((x - lv / 2 + lv * u, -gonfle, 0.012 + z0 + v * 0.013)))
                grille.append(ligne)
            for a in range(ny):
                for b in range(nx):
                    bm.faces.new((grille[a][b], grille[a][b + 1], grille[a + 1][b + 1], grille[a + 1][b]))
            for f in bm.faces:
                f.smooth = True
            objet_bm("GALION_VOILE_%d_%d" % (k, j), bm, M["voile"], g)
            cylindre("GALION_VERGUE_%d_%d" % (k, j), 0.0008, lv + 0.004, (x - lv / 2 - 0.002, 0, 0.012 + z0 + 0.013), M["bois_clair"], g, segments=6, axe="X")
    boite("GALION_PAVILLON", 0.012, 0.0006, 0.008, (0.011, 0, min(0.072, plafond) - 0.005), M["pavillon"], g)
    texte("GALION_NOM", "KRAKEN", 0.0045, (0.02, -0.0205, 0.0115), M["or_deco"], g, rot=(math.pi / 2, 0, 0))


def construire_lanternes(P, M):
    for k, (x, y, m) in enumerate(((-0.215, 1.0, M["flash_rouge"]), (0.20, 0.985, M["flash_bleu"]))):
        cylindre("FLASHER_%d_SOCLE" % (k + 1), 0.010, 0.028, (x, y, 0), M["chrome_satin"], P, segments=16)
        cylindre("FLASHER_%d" % (k + 1), 0.012, 0.024, (x, y, 0.028), m, P, segments=20)
        cylindre("FLASHER_%d_TOIT" % (k + 1), 0.014, 0.006, (x, y, 0.052), M["chrome_satin"], P, segments=20, r2=0.004)
        for j in range(4):
            a = j * math.pi / 2 + 0.4
            cylindre("FLASHER_%d_BARREAU_%d" % (k + 1, j), 0.0012, 0.024, (x + 0.0125 * math.cos(a), y + 0.0125 * math.sin(a), 0.028), M["chrome_satin"], P, segments=6)


def decor_caisse(racine, M):
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        y0, y1 = gf.CAB_Y0 + 0.09, gf.BB_Y0 - 0.03
        dp.corde("CORDE_FLANC_%d" % (s + 1), [(s * (xo + 0.008), y0, gf.z_haut(y0) - 0.034), (s * (xo + 0.008), y1, gf.z_haut(y1) - 0.034)], 0.0055, M["corde"], racine)
        bm = bmesh.new()
        for k in range(22):
            y = gf.CAB_Y0 + 0.03 + k * (gf.CAB_Y1 - gf.CAB_Y0 - 0.06) / 21
            for z in (gf.Z_BAS + 0.014, gf.z_haut(y) - 0.055):
                bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0042, matrix=Matrix.Translation((s * (xo + 0.0005), y, z)) @ Matrix.Diagonal((0.6, 1, 1, 1)))
        for f in bm.faces:
            f.smooth = True
        objet_bm("RIVETS_FLANC_%d" % (s + 1), bm, M["chrome_satin"], racine)
        dp.ancre("ANCRE_FLANC_%d" % (s + 1), (s * (xo + 0.012), gf.CAB_Y0 + 0.16, gf.Z_BAS + 0.135), 0.17, M, racine, rot=(0, 0, math.pi / 2))
    y0, y1 = gf.BB_Y0, gf.CAB_Y1
    z1 = gf.BB_Z0 + gf.BB_H
    dp.corde("CORDE_FRONTON", [(-gf.BB_W / 2 - 0.004, y0 - 0.012, z1 - 0.006), (0.0, y0 - 0.02, z1 - 0.01), (gf.BB_W / 2 + 0.004, y0 - 0.012, z1 - 0.006)], 0.006, M["corde"], racine)
    for sx in (-1, 1):
        for z in (gf.BB_Z0 + 0.02, z1 - 0.02):
            boite("FRONTON_COIN_%d_%d" % (sx + 1, int(z * 100)), 0.05, 0.012, 0.05, (sx * (gf.BB_W / 2 - 0.02), y0 - 0.006, z), M["chrome_satin"], racine, biseau=0.003)
        dp.lanterne("LANTERNE_FRONTON_%d" % (sx + 1), (sx * (gf.BB_W / 2 - 0.045), y0 + 0.06, z1), M, racine, M["verre_lanterne"], 1.1)
    yc = (y0 + y1) / 2
    cylindre("GOUVERNAIL_PIED", 0.012, 0.06, (0, yc + 0.03, z1), M["bois_galion"], racine, segments=16)
    dp.gouvernail("GOUVERNAIL", (0, yc, z1 + 0.19), 0.15, M, racine)
    dp.crane("GOUVERNAIL_CRANE", (0, yc - 0.03, z1 + 0.19), 0.06, M, racine, os_croises=False)


def jouets_plateau(P, M):
    for nom, pts, cellule in (("PANNEAU_RAMPE", gf.RAMPE_PTS, "butin"), ("PANNEAU_RAMPE_G", gf.RAMPE_G_PTS, "abordage")):
        g, poteaux = dp.panneau(nom, pts[0], pts[1], 0.066, 0.046, 0.026, cellule, M, P)
        for k, (x, y) in enumerate(poteaux):
            if nom == "PANNEAU_RAMPE_G" and k == 0:
                continue
            prisme("COL_%s_%d" % (nom, k), forme_cercle(x, y, 0.0032, 10), -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    dp.perroquet("PERROQUET", (-0.222, 0.342, 0.049), 0.35, M, P)
    dp.tourbillon("TOURBILLON", TOURBILLON[:2], TOURBILLON[2], M, P)
    dp.poteau_secours("POTEAU_SECOURS", (POTEAU[0], POTEAU[1], 0.0), M, P)
    prisme("COL_POTEAU", forme_cercle(POTEAU[0], POTEAU[1], 0.0075, 16), -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    dp.pieces_or("PIECES_COFFRE", (0.168, 0.722), M, P)
    dp.boulets("BOULETS", (-0.244, 0.985), M, P)
    dp.tentacule("PF_TENTACULE_1", (-0.236, 1.036, 0.0), 0.058, (1.0, -0.55), M, P, phase=0.4)
    dp.tentacule("PF_TENTACULE_2", (-0.196, 1.055, 0.0), 0.042, (0.4, -1.0), M, P, phase=2.1, r0=0.0065)
    dp.ile("ILE_TRESOR", (0.232, 1.033, 0.0), M, P)
    x, y, d = TROU_CALE
    dn = Vector(d).normalized()
    dp.crane("CRANE_CALE", (x - dn.x * 0.031, y - dn.y * 0.031, 0.013), 0.024, M, P, rot=(0, 0, math.atan2(d[0], -d[1])))
    for nom, pts in (("", gf.RAMPE_PTS), ("_G", gf.RAMPE_G_PTS)):
        lisse = dp.catmull(pts, 6)
        tang, nrm, bnm = dp.reperes(lisse)
        for cote in (-1, 1):
            bord = []
            for i, p in enumerate(lisse):
                lat = Vector((-tang[i].y, tang[i].x, 0)).normalized()
                bord.append(tuple(p + lat * cote * 0.0245 + Vector((0, 0, 0.0255))))
            dp.corde("CORDE_RAMPE%s_%d" % (nom, cote + 1), bord[::3] + [bord[-1]], 0.0022, M["corde"], P, pas=0.011, densite=4)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
