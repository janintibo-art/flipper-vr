"""Table 8 : L'ANTRE DU DRAGON. Thème donjon et dragon original (aucun nom, texte ni dessin repris d'un flipper du commerce)."""
import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import generer_cyber as gc
import decor_pirate as dp
import decor_dragon as dd
import sculpter_dragon as sd
import peinture_dragon as pd
import police_dmd
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, objet_bm, bm_prisme, bm_boite,
                             sauver_image, forme_fleche, forme_cercle, arche_points, poteau, plan_uv)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "dragon.glb")
TITRE_1 = "L'ANTRE"
TITRE_2 = "DU DRAGON"
ID = "dragon"
SALLE = "generer_taverne"

W_PF, L_PF, CX, X_LANCEUR = gc.W_PF, gc.L_PF, gc.CX, gc.X_LANCEUR
RB, MUR_H, HAUT_LANCEUR = gf.RAYON_BILLE, gf.MUR_H, gc.HAUT_LANCEUR
GUIDE_G, GUIDE_D, SLING_G, SLING_D = gc.GUIDE_G, gc.GUIDE_D, gc.SLING_G, gc.SLING_D
OUTLANE_G, ORBITE_D = gc.OUTLANE_G, gc.ORBITE_D
SORTIE_G = gc.SORTIE_G[:2] + [(-0.262, 0.532), (-0.242, 0.522)]
SORTIE_D = [(X_LANCEUR - 0.007, 0.628)] + gc.SORTIE_D[1:]
ORBITE_G = [(-0.242, 0.857), (-0.250, 0.82), (-0.255, 0.77), (-0.255, 0.64)]
PIVOT_DH = (0.189, 0.630)
KICKBACK_X, REINJECTION_X, SPINNER = gc.KICKBACK_X, gc.REINJECTION_X, gc.SPINNER

RAMPE_G_PTS = [(-0.126, 0.484, 0.0), (-0.161, 0.562, 0.015), (-0.177, 0.655, 0.034), (-0.183, 0.755, 0.051), (-0.187, 0.850, 0.0595),
               (-0.206, 0.925, 0.064), (-0.237, 0.957, 0.0655), (-0.264, 0.920, 0.065)]
FIL_G_PTS = [(-0.264, 0.920, 0.065), (-0.274, 0.780, 0.059), (-0.268, 0.640, 0.053), (-0.250, 0.540, 0.042),
             (-0.230, 0.460, 0.024), (-0.221, 0.410, 0.010)]
RAMPE_D_PTS = [(0.062, 0.507, 0.0), (0.080, 0.575, 0.014), (0.086, 0.660, 0.031), (0.089, 0.780, 0.051), (0.102, 0.900, 0.060),
               (0.140, 0.960, 0.064), (0.180, 0.930, 0.063), (0.200, 0.840, 0.060)]
FIL_D_PTS = [(0.200, 0.840, 0.060), (0.228, 0.720, 0.055), (0.232, 0.600, 0.049), (0.222, 0.500, 0.038),
             (0.205, 0.440, 0.020), (0.199, 0.400, 0.008)]
BUMPERS = [(-0.118, 0.965), (-0.020, 0.965), (0.035, 0.885)]
COULOIRS_X, SEPARATEURS_X = gc.COULOIRS_X, gc.SEPARATEURS_X

# Dragon : charnière de la mâchoire et direction du museau
CHARNIERE = (-0.078, 0.700)
DIR_TETE = Vector((0.196, -0.981)).normalized()
ANGLE_TETE = math.atan2(-DIR_TETE.x, DIR_TETE.y)
H_CHARNIERE = 0.026


def tete_vers_plateau(x, y):
    """Point (x à droite du museau vu de derrière, y vers l'avant), en mètres, du repère de la tête vers le plateau."""
    c, s = math.cos(ANGLE_TETE), math.sin(ANGLE_TETE)
    return (CHARNIERE[0] + x * c - y * s, CHARNIERE[1] + x * s + y * c)


GROTTE = [(CHARNIERE[0] + x / 100, CHARNIERE[1] + y / 100) for x, y in sd.GROTTE]
DONJON = (0.006, 0.715)
TROU_DONJON = (0.006, 0.750, (0.10, -0.995))
TROU_ECHOPPE = (0.183, 0.740, (-0.42, -0.91))
CIBLES = [(-0.122, 0.655, 0.18, 1.0), (0.1265, 0.7165, -0.45, 0.78), (0.1450, 0.7075, -0.45, 0.78)]
DE = (0.150, 0.775, 0.078)

ROUGE = (1.0, 0.06, 0.03)
ORANGE = (1.0, 0.33, 0.03)
OR = (1.0, 0.70, 0.12)
VERT = (0.15, 1.0, 0.18)
BLEU = (0.05, 0.42, 1.0)
CYAN = (0.10, 0.85, 1.0)
MAUVE = (0.62, 0.18, 1.0)
BLANC = (1.0, 0.92, 0.80)

LETTRES = "BRAISE"
LETTRES_POS = [(-0.090, 0.500), (-0.096, 0.531), (-0.085, 0.561), (-0.021, 0.563), (0.000, 0.535), (0.006, 0.503)]
CLASSES = [("epee", "GUERRIER"), ("baton", "MAGE"), ("arc", "RODEUR"), ("cle", "VOLEUR"), ("luth", "BARDE")]
CLASSES_POS = [(CX - 0.076 + 0.038 * k, 0.442 - 0.006 * abs(k - 2)) for k in range(5)]
LIEUX = [("Valcendre", -0.092, 0.292), ("Bois-Noir", -0.080, 0.372), ("Port-Brume", -0.009, 0.332), ("Tour Grise", 0.062, 0.300), ("Mont Drak", 0.058, 0.378)]


def fl(nom, x, y, s, c, vers=None, rot=0.0):
    return (nom, "fleche", x, y, s, gc.angle_vers(x, y, *vers) if vers else rot, c)


INSERTS = [
    fl("INSERT_RAMPEG_1", -0.1155, 0.444, 0.0110, OR, rot=0.50), fl("INSERT_RAMPEG_2", -0.129, 0.468, 0.0110, OR, rot=0.50),
    fl("INSERT_RAMPED_1", 0.048, 0.462, 0.0110, BLEU, rot=-0.32), fl("INSERT_RAMPED_2", 0.057, 0.488, 0.0110, BLEU, rot=-0.32),
    fl("INSERT_ORBITE_G", -0.2765, 0.690, 0.016, VERT), fl("INSERT_ORBITE_D", 0.2350, 0.690, 0.016, VERT),
    fl("INSERT_DONJON_1", 0.0125, 0.625, 0.0135, ORANGE, rot=0.02), fl("INSERT_DONJON_2", 0.0105, 0.660, 0.0135, ORANGE, rot=0.02),
    fl("INSERT_GUEULE", -0.052, 0.540, 0.0150, ROUGE, rot=ANGLE_TETE - math.pi),
    ("INSERT_ECHOPPE", "cercle", 0.172, 0.703, 0.0060, 0.0, VERT),
    ("INSERT_GELEE_1", "cercle", 0.125, 0.535, 0.0072, 0.0, CYAN),
    ("INSERT_GELEE_2", "cercle", 0.147, 0.535, 0.0072, 0.0, CYAN),
    ("INSERT_GELEE_3", "cercle", 0.169, 0.535, 0.0072, 0.0, CYAN),
    ("INSERT_KICKBACK", "cercle", KICKBACK_X, 0.215, 0.0085, 0.0, ORANGE),
    ("INSERT_REINJECTION", "cercle", REINJECTION_X, 0.215, 0.0085, 0.0, VERT),
    ("INSERT_BONUS_2", "cercle", CX - 0.039, 0.246, 0.0066, 0.0, MAUVE),
    ("INSERT_BONUS_3", "cercle", CX - 0.014, 0.257, 0.0066, 0.0, MAUVE),
    ("INSERT_BONUS_4", "cercle", CX + 0.014, 0.257, 0.0066, 0.0, MAUVE),
    ("INSERT_BONUS_5", "cercle", CX + 0.039, 0.246, 0.0066, 0.0, MAUVE),
    ("INSERT_EXTRA", "cercle", 0.030, 0.560, 0.0085, 0.0, (1.0, 0.2, 0.5)),
    ("INSERT_TIR", "cercle", CX, 0.216, 0.0100, 0.0, ROUGE),
    ("INSERT_COULOIR_1", "cercle", COULOIRS_X[0], 1.012, 0.0055, 0.0, CYAN),
    ("INSERT_COULOIR_2", "cercle", COULOIRS_X[1], 1.012, 0.0055, 0.0, CYAN),
    ("INSERT_COULOIR_3", "cercle", COULOIRS_X[2], 1.012, 0.0055, 0.0, CYAN),
    ("INSERT_CIBLE_1", "cercle", -0.119, 0.630, 0.0050, 0.0, OR),
    ("INSERT_CIBLE_2", "cercle", 0.1205, 0.696, 0.0045, 0.0, OR),
    ("INSERT_CIBLE_3", "cercle", 0.1385, 0.687, 0.0045, 0.0, OR),
] + [("INSERT_BRAISE_%d" % (k + 1), "cercle", x, y, 0.0092, 0.0, ROUGE) for k, (x, y) in enumerate(LETTRES_POS)] \
  + [("INSERT_CLASSE_%d" % (k + 1), "ecu", x, y, 0.0140, 0.0, c) for k, ((x, y), c) in enumerate(zip(CLASSES_POS, (ROUGE, BLEU, VERT, OR, MAUVE)))] \
  + [("INSERT_LIEU_%d" % (k + 1), "losange", x, y, 0.0085, 0.0, c) for k, ((_, x, y), c) in enumerate(zip(LIEUX, (OR, VERT, CYAN, MAUVE, ROUGE)))]

LUMIERES = [
    ("LUMIERE_SLING_G_FFB060", CX - 0.15, 0.300, (1.0, 0.65, 0.3)),
    ("LUMIERE_SLING_D_FFB060", CX + 0.15, 0.300, (1.0, 0.65, 0.3)),
    ("LUMIERE_BUMPERS_60FF50", -0.045, 0.925, (0.35, 1.0, 0.3)),
    ("LUMIERE_COULOIRS_FFD090", -0.060, 1.050, (1.0, 0.8, 0.5)),
    ("LUMIERE_NOYAU_FF4010", -0.048, 0.560, (1.0, 0.25, 0.05)),
    ("LUMIERE_DRAGON_FF9050", -0.115, 0.690, (1.0, 0.55, 0.3)),
    ("LUMIERE_TERMINAL_FFA040", 0.012, 0.690, (1.0, 0.6, 0.2)),
    ("LUMIERE_CHAMBRE_2060FF", 0.150, 0.900, (0.1, 0.4, 1.0)),
    ("LUMIERE_BAS_FFE0B0", CX, 0.200, (1.0, 0.85, 0.65)),
    ("LUMIERE_ORBITE_G_FF5020", -0.275, 0.800, (1.0, 0.3, 0.1)),
    ("LUMIERE_ORBITE_D_3080FF", 0.235, 0.700, (0.15, 0.5, 1.0)),
]


def _monde(x, y, z):
    """Point du plateau (large) vers le monde, pour cadrer les rendus."""
    c, s = math.cos(gf.PENTE), math.sin(gf.PENTE)
    return (x, -0.6790 + y * c - z * s, 0.8074 + y * s + z * c)


VUES = {
    "a_dragon": (_monde(0.105, 0.375, 0.120), _monde(-0.050, 0.655, 0.035), 32),
    "b_gelee": (_monde(0.050, 0.585, 0.170), _monde(0.125, 0.880, 0.050), 24),
    "c_topper": ((-0.50, -0.75, 1.90), (0.0, 0.42, 1.86), 36),
}
SANS_VITRE = ("a_dragon", "b_gelee")
BILLES_RENDU = [(gf.PIVOT_G[0] + 0.05, 0.215), (0.050, 0.620), (-0.19, 0.55)]
TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.015),
    "rampe_fumee": ((0.86, 0.80, 0.72), 0.07),
    "rampe_bleue": ((0.55, 0.78, 1.0), 0.07),
}


def contour_insert(forme, x, y, s, rot):
    if forme == "fleche":
        return forme_fleche(x, y, s, rot)
    if forme == "ecu":
        p = [(-0.85, 0.85), (0, 1.05), (0.85, 0.85), (0.85, 0.0), (0.62, -0.55), (0, -1.15), (-0.62, -0.55), (-0.85, 0.0)]
        return [(x + a * s, y + b * s) for a, b in reversed(p)]
    if forme == "losange":
        return [(x + s, y), (x, y + s), (x - s, y), (x, y - s)]
    return forme_cercle(x, y, s)


def _img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def _float(i):
    return np.asarray(i.convert("RGB")).astype(np.float32) / 255


def texture_plateau():
    W = 3072
    H = int(W * L_PF / W_PF)
    k = W / W_PF
    X = lambda x: (x + W_PF / 2) * k
    Y = lambda y: (L_PF - y) * k
    q = lambda x, y: (X(x), Y(y))
    img, joint = pd.dalles(H, W, 0.034 * k, 3)
    yy = np.linspace(L_PF, 0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, W, dtype=np.float32)[None]
    img *= np.array((1.0, 0.90, 0.84), np.float32)
    # joints incandescents près de l'antre et dans le haut
    d = np.hypot(xx + 0.09, (yy - 0.80) * 0.8)
    chaud = np.clip(1.15 - d / 0.24, 0, 1)
    img += (joint * chaud)[..., None] * np.array((1.0, 0.24, 0.02), np.float32) * 0.9
    n = pd.bruit(H // 4, W // 4, 0.09 * k / 4, 12, 5)
    n = np.asarray(_img(n).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    # zone de la gelée (bleu, à droite)
    dg = np.hypot((xx - 0.165) * 1.1, (yy - 0.60) * 0.55) + (n - 0.5) * 0.10
    m = np.clip((0.115 - dg) * 22, 0, 1)
    slime = pd.palette(n * 1.3 - 0.1, [(0, (0.0, 0.02, 0.12)), (0.5, (0.01, 0.15, 0.55)), (0.8, (0.06, 0.45, 0.95)), (1, (0.55, 0.90, 1.0))])
    img = pd.melange(img, img * 0.35 + slime * 0.8, m)
    # trésor autour du souffle
    t0, t1 = int(Y(0.632)), int(Y(0.462))
    x0, x1 = int(X(-0.215)), int(X(0.095))
    tr = pd.tresor(t1 - t0, x1 - x0, 0.0042 * k, 6)
    dt = np.hypot((xx[:, x0:x1] + 0.062) / 0.128, (yy[t0:t1] - 0.545) / 0.082) + (n[t0:t1, x0:x1] - 0.5) * 0.55
    mt = np.clip((1.0 - dt) * 7, 0, 1)
    img[t0:t1, x0:x1] = pd.melange(img[t0:t1, x0:x1], tr * 0.80, mt)
    # souffle de feu, de la gueule au parchemin
    bouche = tete_vers_plateau(0, 0.105)
    bout = (bouche[0] + DIR_TETE.x * 0.150, bouche[1] + DIR_TETE.y * 0.150)
    f0, f1, g0, g1 = int(Y(0.62)), int(Y(0.395)), int(X(-0.20)), int(X(0.12))
    c, mm = pd.jet((f1 - f0) // 2, (g1 - g0) // 2, ((X(bouche[0]) - g0) / 2, (Y(bouche[1]) - f0) / 2), ((X(bout[0]) - g0) / 2, (Y(bout[1]) - f0) / 2), 0.008 * k / 2, 0.080 * k / 2, 31, 1.2)
    gr = lambda a: np.asarray(_img(a).resize((g1 - g0, f1 - f0), Image.BICUBIC)).astype(np.float32) / 255
    img[f0:f1, g0:g1] = pd.melange(img[f0:f1, g0:g1], gr(c) * 0.92, gr(mm))
    # parchemin : carte du royaume
    bx = np.abs(xx - CX) / 0.127
    by = np.abs(yy - 0.334) / 0.082
    bord = np.maximum(bx, by) + (n - 0.5) * 0.16
    mp = np.clip((1.0 - bord) * 60, 0, 1)
    ombre = np.clip((1.06 - bord) * 9, 0, 1)
    img *= (1 - 0.72 * ombre)[..., None]
    p0, p1, r0, r1 = int(Y(0.43)), int(Y(0.24)), int(X(CX - 0.15)), int(X(CX + 0.15))
    par = pd.parchemin(p1 - p0, r1 - r0, 17)
    brul = np.clip((bord[p0:p1, r0:r1] - 0.86) * 7, 0, 1)
    par = pd.melange(par, np.array((0.13, 0.05, 0.015), np.float32) * np.ones_like(par), brul * 0.9)
    img[p0:p1, r0:r1] = pd.melange(img[p0:p1, r0:r1], par, mp[p0:p1, r0:r1])
    # bas : lueur d'incendie et armée en ombres chinoises
    bas = np.clip((0.215 - yy) / 0.12, 0, 1)
    feu = pd.palette(np.clip(n * 1.25 - 0.25 + np.exp(-((yy - 0.155) / 0.05) ** 2) * 0.25, 0, 0.8), pd.FEU)
    img = pd.melange(img, feu * 0.75, np.clip(bas * 1.4, 0, 1) * (np.abs(xx - CX) < 0.105).astype(np.float32) * np.clip((0.105 - np.abs(xx - CX)) * 60, 0, 1))
    np.clip(img, 0, 1, out=img)
    im = _img(img)
    dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(8)
    e = lambda v: max(1, int(v * k))
    for rang in range(3):
        base = 0.176 - rang * 0.020
        coul = [(58, 16, 8), (34, 9, 6), (14, 5, 5)][rang]
        for j in range(46):
            x = CX - 0.100 + 0.200 * (j + rng.uniform(-.3, .3)) / 45
            h = rng.uniform(0.007, 0.010) * (1 + rang * 0.25)
            y = base - abs(x - CX) * 0.05
            dr.ellipse([X(x) - e(.0019), Y(y + h) - e(.0022), X(x) + e(.0019), Y(y + h) + e(.0022)], fill=coul)
            dr.polygon([q(x - .0034, y - .03), q(x - .0030, y + h - .003), q(x + .0030, y + h - .003), q(x + .0034, y - .03)], fill=coul)
            if j % 3 == 0:
                l = rng.uniform(0.012, 0.024)
                dx = rng.uniform(-.004, .004)
                dr.line([q(x + .003, y), q(x + .003 + dx, y + h + l)], fill=coul, width=e(.0007))
                dr.polygon([q(x + .003 + dx - .0012, y + h + l), q(x + .003 + dx, y + h + l + .005), q(x + .003 + dx + .0012, y + h + l)], fill=coul)
            elif j % 11 == 4:
                dr.line([q(x, y), q(x, y + h + .022)], fill=coul, width=e(.0008))
                dr.polygon([q(x, y + h + .022), q(x + .013, y + h + .018), q(x, y + h + .012)], fill=(120, 14, 10))
    # relief de la carte
    encre, encre2 = (62, 30, 12), (112, 66, 30)
    def mont(x, y, t):
        dr.polygon([q(x - t, y), q(x - t * .1, y + t * 1.5), q(x + t, y)], fill=(150, 104, 56), outline=encre)
        dr.polygon([q(x - t * .1, y + t * 1.5), q(x + t, y), q(x + t * .15, y)], fill=(92, 54, 26))
        dr.line([q(x - t, y), q(x - t * .1, y + t * 1.5), q(x + t, y)], fill=encre, width=e(.0006))
        dr.polygon([q(x - t * .38, y + t), q(x - t * .1, y + t * 1.5), q(x + t * .25, y + t), q(x, y + t * .82)], fill=(232, 220, 196))
    def sapin(x, y, t):
        for a in range(3):
            dr.polygon([q(x - t * (.62 - a * .14), y + t * a * .45), q(x, y + t * (.95 + a * .42)), q(x + t * (.62 - a * .14), y + t * a * .45)], fill=(44 + a * 12, 66 + a * 13, 26), outline=(28, 34, 12))
    for x, y, t in sorted([(0.028, .392, .011), (.045, .399, .014), (.080, .396, .013), (.097, .388, .010), (.090, .352, .009), (.099, .340, .008), (.030, .372, .008), (-.030, .400, .009), (-.016, .404, .011)], key=lambda v: -v[1]):
        mont(x, y, t)
    for _ in range(34):
        a, r = rng.uniform(0, 6.28), math.sqrt(rng.random())
        x, y = -.098 + math.cos(a) * r * .030, .392 + math.sin(a) * r * .014
        sapin(x, y, .0058)
    for _ in range(12):
        sapin(rng.uniform(-.055, -.032), rng.uniform(.362, .384), .0052)
    lac = [(-.052, .342), (-.030, .352), (-.004, .350), (.016, .344), (.024, .328), (.010, .314), (-.012, .310), (-.040, .314), (-.056, .326)]
    lacs = [tuple(v) for v in dp.catmull([(a, b, 0) for a, b in lac + lac[:2]], 8)]
    dr.polygon([q(a, b) for a, b, _ in lacs], fill=(56, 104, 118), outline=encre)
    for j in range(9):
        x, y = rng.uniform(-.042, .010), rng.uniform(.318, .344)
        dr.arc([X(x) - e(.003), Y(y) - e(.0012), X(x) + e(.003), Y(y) + e(.0012)], 180, 360, fill=(170, 206, 204), width=e(.0005))
    riv = dp.catmull([(.024, .330, 0), (.040, .338, 0), (.050, .356, 0), (.070, .366, 0)], 10)
    dr.line([q(a, b) for a, b, _ in riv], fill=(56, 104, 118), width=e(.0030), joint="curve")
    riv = dp.catmull([(-.030, .312, 0), (-.040, .296, 0), (-.028, .280, 0), (-.036, .262, 0)], 10)
    dr.line([q(a, b) for a, b, _ in riv], fill=(56, 104, 118), width=e(.0030), joint="curve")
    for x, y, t in ((.098, .312, .7), (-.108, .318, .6), (.036, .278, .5)):
        dr.rectangle([X(x) - e(.004 * t), Y(y) - e(.010 * t), X(x) + e(.004 * t), Y(y)], fill=(128, 110, 92), outline=encre)
        dr.polygon([q(x - .0055 * t, y + .010 * t), q(x, y + .018 * t), q(x + .0055 * t, y + .010 * t)], fill=(140, 30, 18), outline=encre)
    route = [(LIEUX[0][1], LIEUX[0][2]), (-.104, .330), (LIEUX[1][1], LIEUX[1][2]), (-.050, .358), (LIEUX[2][1], LIEUX[2][2]), (.028, .306), (LIEUX[3][1], LIEUX[3][2]), (.082, .338), (LIEUX[4][1], LIEUX[4][2])]
    ch = dp.catmull([(a, b, 0) for a, b in route], 40)
    lg = 0
    for a, b in zip(ch[:-1], ch[1:]):
        lg += (b - a).length
        if int(lg / .0032) % 2 == 0:
            dr.line([q(a.x, a.y), q(b.x, b.y)], fill=(158, 18, 10), width=e(.0014))
    rx, ry, rr = .083, .268, .0125
    for a in range(8):
        t = a * math.pi / 4
        l = rr if a % 2 == 0 else rr * .6
        for s_, c_ in ((-1, encre), (1, (196, 150, 86))):
            dr.polygon([q(rx, ry), q(rx + math.sin(t + s_ * .4) * rr * .24, ry + math.cos(t + s_ * .4) * rr * .24), q(rx + math.sin(t) * l, ry + math.cos(t) * l)], fill=c_)
    dr.ellipse([X(rx) - e(rr * .8), Y(ry) - e(rr * .8), X(rx) + e(rr * .8), Y(ry) + e(rr * .8)], outline=encre, width=e(.0005))
    for nom, x, y in LIEUX:
        pd.ombre_texte(im, nom, X(x), Y(y - .0165), pd.fonte("PirataOne-Regular", .0098 * k), (52, 20, 6), (222, 186, 128), e(.0007))
    # cadres des inserts
    dr = ImageDraw.Draw(im)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        c8 = tuple(int(255 * min(1, v * .75 + .12)) for v in coul)
        g = 1.38 if forme != "cercle" else 1.42
        pts = [q(*p) for p in contour_insert(forme, x, y, s * g, rot)]
        dr.polygon(pts, fill=(12, 6, 6))
        dr.line(pts + pts[:2], fill=(206, 152, 62), width=e(.0011), joint="curve")
    for pts in (GUIDE_G, GUIDE_D):
        s = 1 if pts is GUIDE_G else -1
        dr.line([q(p[0] + s * .012, p[1] + .004) for p in pts], fill=(196, 140, 52), width=e(.0018), joint="curve")
    for s in (SLING_G, SLING_D):
        cxs, cys = sum(p[0] for p in s) / 3, sum(p[1] for p in s) / 3
        g = [q(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        dr.polygon(g, fill=(34, 8, 8))
        dr.line(g + g[:2], fill=(206, 152, 62), width=e(.0018), joint="curve")
    for bx, by in BUMPERS:
        for r, c in ((.044, (206, 152, 62)), (.0425, (16, 8, 10)), (.040, (90, 26, 10)), (.0388, (16, 8, 10))):
            dr.ellipse([X(bx) - e(r), Y(by) - e(r), X(bx) + e(r), Y(by) + e(r)], fill=c)
    dr.line([q(*p) for p in arche_points(72, .02)], fill=(206, 152, 62), width=e(.0018), joint="curve")
    # couloir du lanceur : planches de bois et fer
    for j in range(24):
        y = j * HAUT_LANCEUR / 24
        v = rng.uniform(.75, 1.15)
        dr.rectangle([X(X_LANCEUR), Y(y + HAUT_LANCEUR / 24) + 3, W, Y(y)], fill=tuple(int(c * v) for c in (88, 48, 22)))
        for a in range(5):
            yy_ = Y(y) - rng.uniform(.1, .9) * HAUT_LANCEUR / 24 * k
            dr.line([(X(X_LANCEUR), yy_), (W, yy_ + rng.uniform(-6, 6))], fill=tuple(int(c * v * .65) for c in (88, 48, 22)), width=2)
        for x in (X_LANCEUR + .007, W_PF / 2 - .005):
            dr.ellipse([X(x) - 7, Y(y + .018) - 7, X(x) + 7, Y(y + .018) + 7], fill=(150, 140, 130), outline=(20, 14, 10), width=2)
    for x, c in ((KICKBACK_X, (206, 96, 30)), (REINJECTION_X, (60, 170, 70))):
        dr.rectangle([X(x - .018), Y(.255), X(x + .018), Y(.06)], outline=c, width=e(.0014))
    # rubans et légendes
    B, creme = (52, 20, 6), (246, 226, 180)
    cz = lambda t: pd.fonte("Cinzel", t * k)
    pd.ruban(dr, X(CX), Y(.2735), .092 * k, .0100 * k, ep=e(.0006))
    dr.text((X(CX), Y(.2735)), "LA CARTE DU ROYAUME", font=cz(.0064), fill=B, anchor="mm")
    pd.ruban(dr, X(.147), Y(.5615), .070 * k, .0095 * k, c=(150, 200, 236), bord=(6, 20, 60), ep=e(.0006))
    dr.text((X(.147), Y(.5615)), "GELÉE VORACE", font=cz(.0064), fill=(6, 20, 60), anchor="mm")
    for (ic, nom), (x, y) in zip(CLASSES, CLASSES_POS):
        pd.ombre_texte(im, nom, X(x), Y(y - .0235), cz(.0048), creme, ep=e(.0006))
    for t, x, y, h, rot in (("REJOUE", CX, .1995, .0068, 0), ("EXTRA BALL", .030, .5455, .0050, 0), ("ÉCHOPPE", .178, .6905, .0050, 0),
                            ("BOUCLIER", KICKBACK_X, .238, .0050, 0), ("RENAISSANCE", REINJECTION_X, .238, .0042, 0),
                            ("DONJON", .0135, .5935, .0062, 0), ("GUEULE", -.053, .513, .0056, 0),
                            ("ORBITE", -.2765, .655, .0056, 0), ("ORBITE", .235, .655, .0056, 0)):
        pd.ombre_texte(im, t, X(x), Y(y), cz(h), creme, ep=e(.0008), rot=rot)
    for i, c in enumerate("ORC"):
        pd.ombre_texte(im, c, X(COULOIRS_X[i]), Y(.996), cz(.0110), creme, ep=e(.0008))
    a = _float(im)
    b = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    a *= (0.55 + 0.45 * np.clip(b / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_dragon", a)


def art(nom):
    return _float(Image.open(os.path.join(sd.SORTIE, "art_%s.jpg" % nom)))


def texture_tablier():
    W, H = 1024, 256
    a, j = pd.dalles(H, W, 60, 44)
    a *= np.array((0.9, 0.55, 0.42), np.float32)
    a += j[..., None] * np.array((0.9, 0.2, 0.02), np.float32) * 0.6
    return sauver_image("tablier_dragon", pd.cadre(a, 5, marge=0.008))


def texture_carte():
    W, H = 512, 320
    im = _img(pd.parchemin(H, W, 60))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], outline=(70, 30, 12), width=4)
    d.text((W / 2, 36), "LES RÈGLES DE L'ANTRE", font=pd.fonte("Cinzel", 27), fill=(130, 14, 8), anchor="mm")
    for k, t in enumerate(("B-R-A-I-S-E : la gueule du dragon s'ouvre", "3 coups sur la herse : lance le dé à 20 faces", "3 billes dans la gelée : MULTIBILLE", "Sentier : avance sur la carte du royaume", "5 classes réunies : LÉGENDE, points x3", "Bumpers : l'or se dépense à l'échoppe")):
        d.text((26, 78 + k * 38), t, font=pd.fonte("PirataOne-Regular", 28), fill=(44, 18, 6), anchor="lm")
    return sauver_image("carte_dragon", _float(im))


def texture_ecran():
    W, H = 128, 32
    g = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for x in range(W):
        h = 3 + int(3 * abs(math.sin(x * .7)) + 2 * abs(math.sin(x * 1.9)))
        for y in range(H - h, H):
            t = (H - y) / h
            g[y][x] = (1.0, 0.75 - 0.6 * t, 0.05)
    for s, y, e, c in (("DRAGON", 2, 2, (1.0, 0.25, 0.05)), ("12,480,000", 18, 1, (1.0, 0.8, 0.3))):
        police_dmd.dessiner_texte(g, s, (W - police_dmd.largeur_texte(s, e)) // 2, y, c, e)
    C = 8
    a = np.array(g, np.float32)
    a[a.sum(-1) == 0] = (0.035, 0.014, 0.006)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    pt = np.clip(C * .42 - np.hypot(xx - C / 2 + .5, yy - C / 2 + .5), 0, 1)
    return sauver_image("ecran_dragon", a.repeat(C, 0).repeat(C, 1) * np.tile(pt, (H, W))[..., None])


def materiaux():
    im = {n: sauver_image(n + "_dragon", art(n)) for n in ("fronton", "flanc", "atlas")}
    n = lambda *a, **k: mat(*a, **k)
    M = {
        "plateau": n("plateau_dragon", rugo=0.2, coat=1.0, image=texture_plateau()),
        "bois": n("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": n("bois_laque_noir", (0.016, 0.009, 0.008), rugo=0.28, coat=0.8),
        "flanc": n("flanc_dragon", rugo=0.3, coat=0.8, image=im["flanc"], image_emission=True, force=0.18),
        "chrome": n("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": n("acier_satine", (0.55, 0.53, 0.50), metal=1.0, rugo=0.3),
        "noir_mat": n("fer_noir", (0.02, 0.018, 0.018), metal=0.7, rugo=0.42),
        "anodise": n("laiton_patine", (0.42, 0.24, 0.08), metal=1.0, rugo=0.28),
        "caoutchouc": n("caoutchouc_rouge", (0.30, 0.012, 0.010), rugo=0.7),
        "caoutchouc_noir": n("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": n("plastique_ivoire", (0.72, 0.62, 0.46), rugo=0.3),
        "batte": n("batte_ivoire", (0.92, 0.87, 0.76), rugo=0.2),
        "vitre": n("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": n("rampe_fumee", (0.62, 0.50, 0.38), rugo=0.03, alpha=0.30),
        "rampe_b": n("rampe_bleue", (0.25, 0.55, 1.0), rugo=0.03, alpha=0.32),
        "trou": n("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": n("dorure_logo", (1.0, 0.66, 0.2), metal=0.8, rugo=0.25, emission=(1.0, 0.5, 0.1), force=0.7),
        "blanc_texte": n("texte_creme", (0.95, 0.88, 0.72), rugo=0.4, emission=(1.0, 0.85, 0.6), force=0.3),
        "tablier": n("tablier_dragon", rugo=0.5, image=texture_tablier()),
        "carte": n("carte_regles", rugo=0.6, image=texture_carte()),
        "grille": n("grille_hp", rugo=0.5, metal=0.6, image=gf.texture_grille()),
        "fronton": n("fronton_dragon", image=im["fronton"], image_emission=True, force=1.5, rugo=0.15),
        "ecran": n("ECRAN_dmd", image=texture_ecran(), image_emission=True, force=3.0, rugo=0.2),
        "logo": n("logo_dragon", (1.0, 0.62, 0.15), metal=0.4, rugo=0.2, emission=(1.0, 0.42, 0.05), force=1.8),
        "cible": n("cible_rouge", (0.75, 0.03, 0.02), rugo=0.3, emission=(1.0, 0.05, 0.02), force=0.4),
        "bouton_rouge": n("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": n("bouton_vert", (0.1, 1.0, 0.2), rugo=0.15, emission=(0.1, 1.0, 0.2), force=2.0),
        "bouton_bleu": n("bouton_ambre", (1.0, 0.45, 0.05), rugo=0.15, alpha=0.9, emission=(1.0, 0.35, 0.03), force=1.5),
        "flash_rouge": n("flash_rouge", (1.0, 0.08, 0.05), rugo=0.1, alpha=0.85, emission=(1.0, 0.05, 0.02), force=3.0),
        "flash_bleu": n("flash_ambre", (1.0, 0.5, 0.05), rugo=0.1, alpha=0.85, emission=(1.0, 0.42, 0.03), force=3.0),
        "pommeau": n("pommeau_lanceur", (0.8, 0.02, 0.02), rugo=0.1, alpha=0.9),
        "verre_ecran": n("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": n("plastiques_dragon", rugo=0.2, coat=0.8, image=im["atlas"], image_emission=True, force=0.3),
    }
    return M


CELLULES = {"dragon": (0, 0.5), "porte": (0.5, 0.5), "gelee": (0, 0), "tresor": (0.5, 0)}


def plaque_art(nom, contour, z0, z1, cellule, M, parent):
    u0, v0 = CELLULES[cellule]
    xs, ys = [p[0] for p in contour], [p[1] for p in contour]
    c = max(max(xs) - min(xs), max(ys) - min(ys))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    bm = bm_prisme(contour, z0, z1, biseau=0.0008, segments=1)
    lay = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[lay].uv = (u0 + 0.5 * min(.995, max(.005, .5 + (l.vert.co.x - cx) / c)), v0 + 0.5 * min(.995, max(.005, .5 + (l.vert.co.y - cy) / c)))
    return objet_bm(nom, bm, M["art"], parent)


def construire():
    gc.dimensionner()
    gf.remise_a_zero()
    gf.MATS.clear()
    dd.oublier()
    gf.MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.TITRE_1, gf.TITRE_2 = TITRE_1, TITRE_2
    M, D = materiaux(), dd.materiaux()
    ancien = gf.texte
    gf.texte = lambda nom, ch, t, loc, m, parent=None, rot=(0, 0, 0), extrusion=0.0, align="CENTER", espacement=1.0: dd.texte(
        nom, ch, t * (0.80 if ch == TITRE_2 else 0.92), loc, m, parent, rot, extrusion, 1.0)
    try:
        racine = vide("FLIPPER")
        gf.construire_caisse(racine, M)
        gf.construire_fronton(racine, M)
        decor_caisse(racine, M, D)
        P = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
        P.rotation_euler = (gf.PENTE, 0, 0)
        construire_plateau(P, M, D)
        gf.construire_tablier(P, M)
    finally:
        gf.texte = ancien
    for me in bpy.data.meshes:
        if len(me.uv_layers) and not any(l.active_render for l in me.uv_layers):
            me.uv_layers[0].active_render = True
    return racine


def col(nom, pts, P, z1=0.10):
    prisme("COL_" + nom, pts, -0.005, z1, gf.MAT_COL, P, lisse=None)


def muret(nom, pts, P, M, h=MUR_H, ep=0.007, m="caisse"):
    mur(nom, pts, ep, h, M[m], P, collision=False)
    col(nom, gf.contour_epais(pts, ep), P, h + 0.001)
    mur(nom + "_LISERE", pts, ep * 0.45, 0.0016, M["anodise"], P, z0=h, collision=False, biseau=0.0004)


def construire_plateau(P, M, D):
    w2 = W_PF / 2
    bm = bm_prisme([(-w2, 0), (w2, 0), (w2, L_PF), (-w2, L_PF)], -0.0127, 0.0)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > 0.9 else 1
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + w2) / W_PF, l.vert.co.y / L_PF)
    objet_bm("PLATEAU_BOIS", bm, [M["plateau"], M["bois"]], P)
    rect = [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)]
    prisme("COL_PLATEAU", rect, -0.03, 0.0, gf.MAT_COL, P, lisse=None)
    prisme("COL_VITRE", rect, gf.RETRAIT_VITRE - 0.012, gf.RETRAIT_VITRE + 0.01, gf.MAT_COL, P, lisse=None)
    for nom, p in (("BAS", (0, 0, 0)), ("HAUT", (0, L_PF, 0)), ("DROITE", (w2, 0, 0)), ("LANCEUR", (X_LANCEUR, 0, 0))):
        vide("REPERE_" + nom, p, P)
    col("BORDS", gf.contour_epais([(-w2 - 0.003, -0.02)] + arche_points(64, -0.003) + [(w2 + 0.003, -0.02)], 0.012), P)
    mur("ARCHE", arche_points(64, 0.0035)[4:-4], 0.0015, 0.045, M["chrome_satin"], P, collision=False)
    for nom, pts in (("G", [(-w2 - 0.01, 0), (-w2, 0), (-w2, L_PF), (-w2 - 0.01, L_PF)]), ("D", [(w2, 0), (w2 + 0.01, 0), (w2 + 0.01, L_PF), (w2, L_PF)]),
                     ("H", [(-w2, L_PF), (w2, L_PF), (w2, L_PF + 0.01), (-w2, L_PF + 0.01)])):
        prisme("BORD_BOIS_" + nom, pts, 0, gf.RETRAIT_VITRE, M["caisse"], P, lisse=None)
    for s in (-1, 1):
        mur("RAIL_BILLE_%s" % ("G" if s < 0 else "D"), [(s * (w2 - 0.0012), 0.0), (s * (w2 - 0.0012), gf.CENTRE_ARCHE[1] - 0.01)], 0.0015, 0.04, M["chrome_satin"], P, collision=False)
    col("FOND", [(-w2, -0.03), (X_LANCEUR, -0.03), (X_LANCEUR, -0.012), (-w2, -0.012)], P)
    mur("MUR_LANCEUR", [(X_LANCEUR, -0.01), (X_LANCEUR, HAUT_LANCEUR)], 0.007, MUR_H, M["caisse"], P)
    boite("MUR_LANCEUR_CAPOT", 0.009, HAUT_LANCEUR, 0.003, (X_LANCEUR, HAUT_LANCEUR / 2, MUR_H + 0.0015), M["anodise"], P, biseau=0.001)
    col("BUTEE", [(X_LANCEUR, 0.080), (w2, 0.080), (w2, 0.095), (X_LANCEUR, 0.095)], P, 0.05)
    vide("DEPART_BILLE", ((X_LANCEUR + w2) / 2 + 0.002, 0.095 + RB + 0.002, RB + 0.001), P)
    gf.construire_lanceur(P, M)
    vide("CAPTEUR_PORTE", (0.283, 0.905, RB), P)
    for nom, pts in (("ORBITE_G", ORBITE_G), ("ORBITE_D", ORBITE_D), ("SORTIE_G", SORTIE_G), ("SORTIE_D", SORTIE_D), ("OUTLANE_G", OUTLANE_G)):
        muret(nom, pts, P, M)
    for nom, pts in (("GUIDE_G", GUIDE_G), ("GUIDE_D", GUIDE_D)):
        mur(nom, pts, 0.006, MUR_H, M["chrome_satin"], P)
        poteau(nom + "_POTEAU", pts[0], P, M)
        poteau(nom + "_POTEAU_B", pts[1], P, M)
    for k, p in enumerate((ORBITE_G[0], ORBITE_D[0], GUIDE_G[0], GUIDE_D[0])):
        col("POINTE_%d" % k, forme_cercle(p[0], p[1], 0.0045, 12), P, MUR_H + 0.001)
        if k < 2:
            poteau("POINTE_%d" % k, p, P, M, h=MUR_H + 0.002)
    gf.construire_sling("SLING_G", SLING_G, M["art"], P, M)
    gf.construire_sling("SLING_D", SLING_D, M["art"], P, M)
    for i, x in enumerate(SEPARATEURS_X):
        mur("COULOIR_%d" % (i + 1), [(x, 1.035), (x, 1.082)], 0.006, 0.030, M["chrome_satin"], P)
        for y in (1.035, 1.082):
            gc.col_poteau("COL_POINTE_COULOIR_%d_%d" % (i, int(y * 1000)), x, y, 0.0042, P)
        poteau("COULOIR_%d_POTEAU" % (i + 1), (x, 1.035), P, M, h=0.032)
    for i, x in enumerate(COULOIRS_X):
        vide("CAPTEUR_COULOIR_%d" % (i + 1), (x, 1.058, RB), P)
    for i, ((x, y), c) in enumerate(zip(BUMPERS, ("potion_v", "potion_m", "potion_o"))):
        dd.chaudron(i + 1, x, y, c, M, D, P)
    capteurs(P)
    rampes(P, M, D)
    toits(P, M, D)
    antre(P, M, D)
    donjon(P, M, D)
    cibles(P, M, D)
    gelee(P, M, D)
    gf.construire_trou(1, *TROU_DONJON, P, M)
    gf.construire_trou(2, *TROU_ECHOPPE, P, M)
    echoppe(P, M, D)
    spinner(P, M, D)
    battes(P, M, D)
    relances(P, M, D)
    plastiques(P, M, D)
    for k, ((x, y), m) in enumerate(zip(((-0.178, 1.028), (0.060, 1.035)), (M["flash_rouge"], M["flash_bleu"]))):
        cylindre("FLASHER_%d_SOCLE" % (k + 1), 0.010, 0.026, (x, y, 0), D["fer"], P, segments=16)
        sphere("FLASHER_%d" % (k + 1), 0.0125, (x, y, 0.030), m, P, seg=24, anneaux=12, demi=True)
        tore("FLASHER_%d_BAGUE" % (k + 1), 0.0128, 0.0012, (x, y, 0.030), D["or"], P, seg=32, seg2=6)
        gc.col_poteau("COL_FLASHER_%d" % (k + 1), x, y, 0.011, P)
    noir = mat("encre_noire", (0.012, 0.006, 0.004), rugo=0.5)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        m = mat("insert_" + nom.lower(), tuple(0.25 + 0.55 * c for c in coul), rugo=0.10, emission=coul, force=4.0)
        prisme(nom, contour_insert(forme, x, y, s, rot), -0.001, 0.0004, m, P, lisse=None)
    for k, (x, y) in enumerate(LETTRES_POS):
        dd.texte("TEXTE_BRAISE_%d" % k, LETTRES[k], 0.0125, (x, y, 0.0006), noir, P, fonte="Cinzel")
    for k in range(4):
        i = [t for t in INSERTS if t[0] == "INSERT_BONUS_%d" % (k + 2)][0]
        dd.texte("TEXTE_BONUS_%d" % k, "%dx" % (k + 2), 0.0075, (i[2], i[3], 0.0006), noir, P, fonte="Cinzel")
    for k in range(3):
        dd.texte("TEXTE_GELEE_%d" % k, "I" * (k + 1), 0.0080, (0.125 + 0.022 * k, 0.535, 0.0006), noir, P, fonte="Cinzel")
    for k, ((ic, _), (x, y)) in enumerate(zip(CLASSES, CLASSES_POS)):
        embleme("EMBLEME_%d" % k, ic, x, y + 0.0004, noir, P)
    for nom, x, y, _ in LUMIERES:
        vide(nom, (x, y, 0.012), P)
    decor_haut(P, M, D)


def embleme(nom, ic, x, y, m, P):
    """Emblème de classe découpé en relief très fin sur l'insert (contours tirés du pictogramme)."""
    from skimage.measure import find_contours, approximate_polygon
    S = 200
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    couleur = {"v": 255}
    class Gris:
        def __getattr__(self, a):
            f = getattr(d, a)
            def g(*p, **k):
                for c in ("fill", "outline"):
                    if c in k and k[c] is not None:
                        k[c] = 255 if k[c] == 255 else 0
                return f(*p, **k)
            return g
    pd.icone(ic, Gris(), S / 2, S / 2, S * 0.46, 255, S * 0.07)
    a = np.asarray(im).astype(float) / 255
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "2D"
    c.fill_mode = "FRONT"
    e = 0.0205 / S
    for ct in find_contours(np.pad(a, 2), 0.5):
        ct = approximate_polygon(ct, 0.7)[:-1]
        if len(ct) < 3:
            continue
        s = c.splines.new("POLY")
        s.points.add(len(ct) - 1)
        for i, (r, q) in enumerate(ct):
            s.points[i].co = ((q - S / 2 - 2) * e, -(r - S / 2 - 2) * e, 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new(nom, c)
    o.location = (x, y, 0.0007)
    gf.lier(o, P)
    c.materials.append(m)
    gf.convertir(o)


def capteurs(P):
    F, R = FIL_G_PTS, FIL_D_PTS
    for nom, p in (("ORBITE_G", (-0.2775, 0.810, RB)), ("ORBITE_D", (0.2350, 0.760, RB)),
                   ("RAMPE_G", (F[1][0], F[1][1], F[1][2] + RB)), ("RAMPE_D", (R[1][0], R[1][1], R[1][2] + RB)),
                   ("GELEE", (RAMPE_D_PTS[5][0], RAMPE_D_PTS[5][1], RAMPE_D_PTS[5][2] + 0.0015 + RB)),
                   ("SPINNER", (SPINNER[0], SPINNER[1], RB)), ("KICKBACK", (KICKBACK_X, 0.150, RB)), ("REINJECTION", (REINJECTION_X, 0.150, RB)),
                   ("SOMMET", (0.040, gf.CENTRE_ARCHE[1] + math.sqrt((W_PF / 2 - RB - 0.004) ** 2 - 0.040 ** 2), RB))):
        vide("CAPTEUR_" + nom, p, P)


def ouvrir_entree(nom, pts):
    """Ôte les parois invisibles qui dépassent devant l'entrée de la rampe (elles faisaient sauter la bille qui passe à côté)."""
    o = bpy.data.objects[nom]
    a = Vector(pts[0])
    d = Vector((pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], 0)).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=a, plane_no=d, dist=1e-5)
    devant = [f for f in bm.faces if all((v.co - a).dot(d) < 0.0002 for v in f.verts) and (abs(f.normal.z) < 0.7 or min(v.co.z for v in f.verts) > 0.006
              or ((f.calc_center_median() - a).dot(d) < -0.03 and max(v.co.z for v in f.verts) > -0.002))]
    bmesh.ops.delete(bm, geom=devant, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def rocher(nom, contour, h, P, graine=1):
    """Bloc de roche brute posé sur un contour de collision."""
    from mathutils import noise
    m = mat("roche_sombre", (0.045, 0.036, 0.036), rugo=0.85)
    bm = bm_prisme(contour, 0.0, h)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    for _ in range(4):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.005], cuts=1)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
    cx, cy = sum(p[0] for p in contour) / len(contour), sum(p[1] for p in contour) / len(contour)
    for v in bm.verts:
        q = noise.noise_vector(v.co * 130 + Vector((graine, 0, 0)))
        haut = v.co.z / h
        v.co.x += (cx - v.co.x) * 0.10 * haut + q.x * 0.0026
        v.co.y += (cy - v.co.y) * 0.10 * haut + q.y * 0.0026
        v.co.z *= 1.0 + 0.55 * q.z * (haut > 0.5) - 0.10
    return objet_bm(nom, bm, m, P, lisse=22)


def rampes(P, M, D):
    R, F = RAMPE_G_PTS, FIL_G_PTS
    gf.construire_rampe(P, M, "_G", R, F, [(R[3], 0.028), (R[4], 0.029), (F[1], 0.021), (F[3], 0.020)], mat_rampe=M["rampe"], entree=(0.035, -0.0042), avant=[(0.13, -0.035)])
    R, F = RAMPE_D_PTS, FIL_D_PTS
    gf.construire_rampe(P, M, "_D", R, F, [(R[3], 0.028), (F[1], -0.021), (F[3], -0.021)], mat_rampe=M["rampe_b"], entree=(0.035, -0.0042), avant=[(0.13, -0.035)])
    ouvrir_entree("COL_RAMPE_G", RAMPE_G_PTS)
    ouvrir_entree("COL_RAMPE_D", RAMPE_D_PTS)
    # pont de planches sous la rampe gauche et cordage de fer
    ch = [p for p in dp.catmull(RAMPE_G_PTS, 9)]
    bm = bmesh.new()
    from mathutils import Matrix
    rng = np.random.default_rng(3)
    for a, b in zip(ch[4:-1], ch[5:]):
        t = (b - a)
        ang = math.atan2(t.y, t.x)
        pente = math.atan2(t.z, math.hypot(t.x, t.y))
        m = Matrix.Translation((a + b) / 2 + Vector((0, 0, 0.0004))) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(-pente, 4, "Y") @ Matrix.Diagonal((t.length * 0.82, 0.043 * rng.uniform(.94, 1.0), 0.0014, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    objet_bm("PONT_PLANCHES", bm, D["bois_clair"], P)
    for s, nom, pts, m in ((1, "G", RAMPE_G_PTS, "or"), (1, "D", RAMPE_D_PTS, "acier")):
        li = dp.catmull(pts, 8)
        for cote in (-1, 1):
            bord = []
            for i, p in enumerate(li):
                t = (li[min(i + 1, len(li) - 1)] - li[max(i - 1, 0)])
                bord.append(p + Vector((-t.y, t.x, 0)).normalized() * cote * 0.0242 + Vector((0, 0, 0.0245)))
            dp.tube("LISERE_RAMPE_%s_%d" % (nom, cote + 1), bord, 0.0009, D[m], P, seg=6)
    # colliers d'acier des rampes en fil
    for nom, F in (("G", FIL_G_PTS), ("D", FIL_D_PTS)):
        li = dp.catmull(F, 6)
        for k in range(4, len(li) - 2, 5):
            t = (li[k + 1] - li[k - 1]).normalized()
            lat = Vector((-t.y, t.x, 0)).normalized()
            pts = [li[k] + lat * 0.0178 * math.cos(a) + Vector((0, 0, 0.0165 - 0.0195 * math.sin(a))) for a in np.linspace(0, math.pi, 12)]
            dp.tube("COLLIER_%s_%d" % (nom, k), pts, 0.0011, M["chrome"], P, seg=6)
    # fin des fils : pas de poche sous le rail
    gf.pied_fil_g(P, M, bloc=[(-0.2315, 0.400), (-0.204, 0.400), (-0.204, 0.418), (-0.2315, 0.432)]) if False else None


def toits(P, M, D):
    """Murs bas en pente : la bille qui descend des chaudrons repart vers l'orbite gauche ou la batte du haut."""
    muret("TOIT_G", [(-0.088, 0.890), (-0.160, 0.876), (-0.2405, 0.8585)], P, M, h=0.040)
    muret("TOIT_D", [(-0.088, 0.890), (-0.040, 0.838), (0.053, 0.790), (0.110, 0.738), (0.152, 0.7165)], P, M, h=0.034)
    for nom, pts in (("SOUS_RAMPE_D", [(0.056, 0.662), (0.111, 0.662), (0.114, 0.731), (0.095, 0.750), (0.052, 0.787)]), ("SOUS_RAMPE_G", [(-0.2525, 0.665), (-0.202, 0.648), (-0.147, 0.640), (-0.147, 0.690), (-0.2525, 0.700)])):
        col(nom, pts, P, 0.020)
        rocher(nom, pts, 0.017, P, 3)
    # éperon rocheux : renvoie vers l'orbite gauche la bille qui passe à gauche de la rampe
    coin = [(-0.2525, 0.638), (-0.1915, 0.556), (-0.1985, 0.606), (-0.2035, 0.655), (-0.2080, 0.700), (-0.2525, 0.706)]
    col("EPERON_G", coin, P, 0.045)
    rocher("EPERON_G", coin, 0.034, P, 7)
    y, xm = PIVOT_DH[1], ORBITE_D[-1][0] - 0.0035
    coin = [(xm, y - 0.005), (xm, y + 0.060), (PIVOT_DH[0] - 0.004, y + 0.0105), (PIVOT_DH[0] + 0.004, y + 0.004)]
    col("COIN_BATTE_DH", coin, P, MUR_H + 0.001)
    rocher("COIN_BATTE_DH", coin, 0.024, P, 5)


def antre(P, M, D):
    g, haut, bas = dd.dragon("DRAGON", P, (CHARNIERE[0], CHARNIERE[1], H_CHARNIERE), ANGLE_TETE, D, grotte=True)
    col("GROTTE", GROTTE, P)
    # tête : un U de collision ouvert vers le joueur, et un bouclier qui ferme la gueule
    T = tete_vers_plateau
    for s in (-1, 1):
        pts = [T(s * 0.0215, 0.108), T(s * 0.0250, 0.108), T(s * 0.031, 0.060), T(s * 0.038, 0.0), T(s * 0.038, -0.060), T(s * 0.0175, -0.060), T(s * 0.0175, 0.050)]
        col("DRAGON_%s" % ("D" if s > 0 else "G"), pts, P)
    col("DRAGON_FOND", [T(-0.020, 0.036), T(0.020, 0.036), T(0.020, -0.05), T(-0.020, -0.05)], P)
    col("DRAGON_GUEULE", [T(-0.0245, 0.106), T(0.0245, 0.106), T(0.011, 0.117), T(-0.011, 0.117)], P)
    vide("GUEULE_CAPTURE", (*T(0, 0.055), RB), P)
    vide("GUEULE_SORTIE", (*T(0, 0.100), RB + 0.001), P)
    vide("GUEULE_DIR", (*T(0, 0.200), RB + 0.001), P)
    # départ des flammes (dessinées par le jeu, voir shaders/flamme.gdshader)
    vide("DRAGON_FLAMME", (*T(0, 0.095), 0.024), P).rotation_euler = (0, 0, ANGLE_TETE)
    # lave au pied de l'antre et os éparpillés
    lave = mat("lave", (1.0, 0.18, 0.01), rugo=0.4, emission=(1.0, 0.16, 0.005), force=2.2)
    cylindre("LAVE_ANTRE", 0.030, 0.0012, (CHARNIERE[0] - 0.018, CHARNIERE[1] + 0.100, 0.0), lave, P, segments=24)
    for k, (x, y, r) in enumerate(((-0.143, 0.770, .5), (-0.131, 0.758, 1.7), (-0.046, 0.768, 2.6))):
        g2 = vide("ANTRE_CRANE_G_%d" % k, (x, y, 0.006 if k else 0.007), P)
        g2.rotation_euler = (0.3, 0, r - 1.5)
        dp.crane("ANTRE_CRANE_%d" % k, (0, 0, 0), 0.011, {"os": D["ivoire"], "noir_creux": D["pupille"]}, g2, os_croises=False)


def donjon(P, M, D):
    x, y = DONJON
    dd.sculpture("porte", "DONJON_FACADE", P, (x, y, 0.0))
    col("DONJON_G", [(x - 0.0345, y - 0.0135), (x - 0.0215, y - 0.0060), (x - 0.0215, y + 0.060), (x - 0.0340, y + 0.068)], P)
    col("DONJON_D", [(x + 0.0345, y - 0.0135), (x + 0.0215, y - 0.0060), (x + 0.0215, y + 0.060), (x + 0.0340, y + 0.068)], P)
    for s in (-1, 1):
        gc.col_poteau("COL_TOUR_%d" % (s + 1), x + s * 0.0355, y, 0.0135, P)
    col("DONJON_FOND", [(x - 0.034, y + 0.056), (x + 0.034, y + 0.056), (x + 0.034, y + 0.066), (x - 0.034, y + 0.066)], P)
    h = vide("HERSE", (x, y - 0.0015, 0.0), P)
    for k in range(5):
        boite("HERSE_V_%d" % k, 0.0024, 0.0022, 0.043, (-0.016 + 0.008 * k, 0, 0.0235), D["fer"], h, biseau=0.0005)
        c = cylindre("HERSE_POINTE_%d" % k, 0.0002, 0.005, (-0.016 + 0.008 * k, 0, 0.0), D["fer"], h, segments=6, r2=0.0016)
    for k in range(4):
        boite("HERSE_H_%d" % k, 0.039, 0.0018, 0.0024, (0, 0.0004, 0.009 + 0.010 * k), D["fer"], h, biseau=0.0005)
    col("HERSE", [(x - 0.022, y - 0.0050), (x + 0.022, y - 0.0050), (x + 0.022, y + 0.0020), (x - 0.022, y + 0.0020)], P)
    lum = mat("lueur_donjon", (1.0, 0.45, 0.08), rugo=0.5, emission=(1.0, 0.35, 0.04), force=2.5)
    boite("DONJON_LUEUR", 0.036, 0.001, 0.030, (x, y + 0.0545, 0.019), lum, P)
    for s in (-1, 1):
        dd.torche("DONJON_TORCHE_%d" % (s + 1), (x + s * 0.0235, y - 0.0085, 0.030), D, P, h=0.018, graine=s + 4)
        dd.chaine("DONJON_CHAINE_%d" % (s + 1), [(x + s * 0.017, y - 0.007, 0.062), (x + s * 0.017, y - 0.0085, 0.052), (x + s * 0.016, y - 0.005, 0.043)], 0.0010, D, P)
        cylindre("DONJON_HAMPE_%d" % (s + 1), 0.0006, 0.012, (x + s * 0.0355, y, 0.088), D["bois"], P, segments=6)
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((0, 0, 0.0115), (0.013, 0.001, 0.0095), (0.0095, -0.001, 0.0070), (0.013, 0.001, 0.0045), (0, 0, 0.0045))]
        bm.faces.new(v)
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.0003)
        objet_bm("DONJON_FANION_%d" % (s + 1), bm, D["tissu_rouge"], P, loc=(x + s * 0.0355, y, 0.088))
    # dé du destin, suspendu à une potence de fer au-dessus du passage
    px, py = 0.122, 0.748
    dd.de20("DE", DE, 0.0195, D, P)
    dp.tube("DE_POTENCE", [(px, py, 0.0), (px, py, 0.055), (px + 0.004, py + 0.003, 0.058)], 0.0022, D["fer"], P, seg=10)
    gc.col_poteau("COL_DE_POTENCE", px, py, 0.0032, P) if False else None
    arc = [Vector((DE[0] + 0.0235 * math.cos(a), DE[1] + 0.0, DE[2] + 0.0235 * math.sin(a))) for a in np.linspace(math.radians(215), math.radians(325), 14)]
    dp.tube("DE_BERCEAU", [Vector((px, py, 0.056))] + arc, 0.0016, D["or"], P, seg=8)


def cibles(P, M, D):
    for i, (x, y, a, e_) in enumerate(CIBLES):
        nom = "CIBLE_%d" % (i + 1)
        g = vide(nom + "_G", (x, y, 0), P)
        g.rotation_euler = (0, 0, a)
        g.scale = (e_, 1, 1)
        boite(nom + "_SUPPORT", 0.014, 0.004, 0.028, (0, 0.004, 0.014), D["fer"], g, biseau=0.0008)
        ecu = [(-0.0115, 0.028), (0, 0.030), (0.0115, 0.028), (0.0115, 0.015), (0.008, 0.007), (0, 0.002), (-0.008, 0.007), (-0.0115, 0.015)]
        for n, e, dy, m in (("", 1.0, 0.0, D["or"]), ("_CHAMP", 0.84, -0.0012, M["cible"])):
            bm = bm_prisme([(px * e, 0.0165 + (pz - 0.0165) * e) for px, pz in ecu], 0, 0.003, biseau=0.0006)
            for v in bm.verts:
                v.co = Vector((v.co.x, dy - 0.0005 - v.co.z + 0.0015, v.co.y))
            objet_bm(nom + n, dd.lisser(bm), m, g, lisse=35)
        dd.epee(nom + "_BLASON", (0, -0.0034, 0.0245), (math.pi, 0, 0.6), 0.020, D, g)
        c, s = math.cos(a), math.sin(a)
        col(nom, [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-0.0125 * e_, -0.003), (0.0125 * e_, -0.003), (0.0125 * e_, 0.007), (-0.0125 * e_, 0.007))], P)
    # ferme les vides de part et d'autre de la cible de gauche
    col("CIBLE1_COTES", gf.contour_epais([(-0.1475, 0.664), (-0.100, 0.672)], 0.005), P, 0.045)


def gelee(P, M, D):
    c = (0.146, 0.963, 0.0425)
    dd.gelee("GELEE", c, (0.138, 0.090, 0.056), [(-0.046, 0.0205, 0.030), (0.046, 0.0205, 0.030)], D, P)
    for k, (dx, dy, dz) in enumerate(((-0.030, 0.020, 0.037), (0.002, 0.027, 0.040), (0.034, 0.018, 0.037))):
        vide("GELEE_SLOT_%d" % (k + 1), (c[0] + dx, c[1] + dy, c[2] + dz), P)
    vide("GELEE_SORTIE", (RAMPE_D_PTS[6][0] + 0.004, RAMPE_D_PTS[6][1] - 0.008, RAMPE_D_PTS[6][2] + 0.0025 + RB), P)
    vide("GELEE_DIR", (FIL_D_PTS[0][0], FIL_D_PTS[0][1], FIL_D_PTS[0][2] + 0.0025 + RB), P)
    boite("GELEE_SOCLE", 0.128, 0.078, 0.003, (c[0], c[1], c[2] - 0.0015), D["fer"], P, biseau=0.001)
    for k, (x, y) in enumerate(((0.090, 0.998), (0.203, 0.998))):
        cylindre("GELEE_PIED_%d" % k, 0.0028, 0.040, (x, y, 0), D["fer"], P, segments=12)
        gc.col_poteau("COL_GELEE_PIED_%d" % k, x, y, 0.0035, P)
    # flaques de gelée qui débordent sur les plastiques
    for k, (x, y, r) in enumerate(((0.128, 0.505, .008), (0.170, 0.590, .010), (0.158, 0.512, .005))):
        o = sphere("GELEE_FLAQUE_%d" % k, r, (x, y, 0.0), D["gelee"], P, seg=20, anneaux=10, demi=True, echelle_z=0.035)


def echoppe(P, M, D):
    x, y, d = TROU_ECHOPPE
    c = Vector((0.178, y + 0.042))
    a = 0.0
    dd.etal("ECHOPPE", (c.x, c.y, 0), a, D, P)
    col("ECHOPPE", [(0.2000, y + 0.095), (0.2000, y + 0.028), (0.158, y + 0.028), (0.158, y + 0.046)], P, 0.040)


def spinner(P, M, D):
    x, y = SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), D["fer"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    objet_bm("SPINNER_PLAQUE", bm_boite(0.036, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1), D["or"], v)
    dd.texte("SPINNER_MOTIF", "XX", 0.013, (0, -0.0010, -0.0110), D["tissu_rouge"], v, rot=(math.pi / 2, 0, 0), fonte="Cinzel")


def battes(P, M, D):
    for nom, piv, rot, lg in (("BATTE_G", gf.PIVOT_G, math.radians(-28), 0.075), ("BATTE_D", gf.PIVOT_D, math.radians(208), 0.075), ("BATTE_DH", PIVOT_DH, math.radians(202), 0.046)):
        bm = bm_prisme(gf.forme_batte(longueur=lg, r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
        bm2 = bm_prisme(gf.forme_batte(longueur=lg), 0.0085, 0.0165, biseau=0.002)
        me = bpy.data.meshes.new("tmp")
        bm2.to_mesh(me)
        bm2.free()
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        for k, f in enumerate(bm.faces):
            f.material_index = 0 if k < n0 else 1
        o = objet_bm(nom, bm, [M["batte"], M["caoutchouc"]], P, lisse=35, loc=(piv[0], piv[1], 0.0), rot=(0, 0, rot))
        cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), D["or"], o, segments=16)
        dd.epee(nom + "_EPEE", (0.020, 0, 0.0228), (math.pi / 2, 0, math.pi / 2), lg * 0.62, D, o)


def relances(P, M, D):
    k = vide("KICKBACK", (KICKBACK_X, 0.090, 0.0), P)
    cylindre("KICKBACK_TIGE", 0.004, 0.03, (0, -0.012, 0.010), M["chrome"], k, segments=16, axe="Y")
    cylindre("KICKBACK_TETE", 0.0095, 0.005, (0, 0.016, 0.0105), D["or"], k, segments=24, axe="Y", biseau=0.0015)
    sphere("KICKBACK_UMBO", 0.0040, (0, 0.021, 0.0105), D["fer"], k, seg=14, anneaux=8)
    boite("KICKBACK_GUIDE", 0.024, 0.014, 0.02, (KICKBACK_X, 0.098, 0.01), D["fer"], P, biseau=0.002)
    lum = mat("rune_verte", (0.1, 1.0, 0.3), rugo=0.3, emission=(0.06, 1.0, 0.2), force=2.0)
    tore("REINJECTION_ANNEAU", 0.014, 0.0009, (REINJECTION_X, 0.150, 0.0006), lum, P, seg=32, seg2=6)
    for a in range(5):
        b, c = a * 0.8 * math.pi + math.pi / 2, (a + 1) * 0.8 * math.pi + math.pi / 2
        dp.tube("REINJECTION_ETOILE_%d" % a, [(REINJECTION_X + .013 * math.cos(t), 0.150 + .013 * math.sin(t), 0.0005) for t in (b, c)], 0.0006, lum, P, seg=6)


def plastiques(P, M, D):
    for nom, tri, cel in (("PLASTIQUE_SLING_G", SLING_G, "dragon"), ("PLASTIQUE_SLING_D", SLING_D, "porte")):
        c = Vector((sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3))
        plaque_art(nom, [tuple(Vector(p) + (Vector(p) - c).normalized() * 0.016) for p in tri], 0.046, 0.049, cel, M, P)
    plaque_art("PLASTIQUE_GUIDE_G", [(-0.298, 0.300), (-0.236, 0.300), (-0.236, 0.392), (-0.262, 0.402), (-0.298, 0.392)], 0.046, 0.049, "tresor", M, P)
    plaque_art("PLASTIQUE_GUIDE_D", [(0.218, 0.300), (0.262, 0.300), (0.262, 0.392), (0.240, 0.402), (0.218, 0.392)], 0.046, 0.049, "gelee", M, P)
    for k, (x, y) in enumerate(((-0.262, 0.300), (0.240, 0.300), (-0.282, 0.395))):
        poteau("PLASTIQUE_ENTRETOISE_%d" % k, (x, y), P, M, h=0.046)
    prisme("PLASTIQUE_COULOIRS", [(-0.138, 1.088), (0.018, 1.088), (0.018, 1.100), (-0.138, 1.100)], 0.036, 0.039, D["or"], P, biseau=0.001)
    dd.coffre("COFFRE_PLASTIQUE", (-0.270, 0.340, 0.049), 0.5, 0.028, D, P)
    dd.pieces("OR_PLASTIQUE_G", (-0.258, 0.322, 0.049), 0.012, 70, D, P, hauteur=0.004, r=0.0022)
    rocher = vide("EPEE_ROCHER", (0.243, 0.345, 0.049), P)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.010)
    b = sd.bruit3(np.array([v.co for v in bm.verts]) * 100, 0.7, 3)
    for v, t in zip(bm.verts, b):
        v.co = Vector((v.co.x, v.co.y, max(0, v.co.z * 0.85))) * (0.65 + 0.7 * float(t))
    objet_bm("ROCHER", bm, mat("roche_grise", (0.13, 0.12, 0.115), rugo=0.9), rocher, lisse=30)
    dd.epee("EXCALIBUR", (0, 0, 0.030), (math.pi - 0.12, 0.10, 0.5), 0.038, D, rocher)


def decor_haut(P, M, D):
    """Coins hors de l'arche : pics rocheux, torches, or ; fond peint."""
    rc = W_PF / 2 + 0.006
    roc = mat("roche_grise", (0.13, 0.12, 0.115), rugo=0.9)
    rng = np.random.default_rng(21)
    bm = bmesh.new()
    n = 0
    while n < 70:
        x, y = rng.uniform(-0.296, 0.296), rng.uniform(0.96, 1.146)
        r = rng.uniform(0.006, 0.017)
        if math.hypot(x, y - gf.CENTRE_ARCHE[1]) < rc + r * 0.8 or abs(x) + r > 0.299:
            continue
        h = rng.uniform(0.025, 0.085)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r * 0.08, depth=h, matrix=__import__("mathutils").Matrix.Translation((x, y, h / 2)))
        n += 1
    b = sd.bruit3(np.array([v.co for v in bm.verts]) * 100, 1.2, 5)
    for v, t in zip(bm.verts, b):
        v.co.x += (float(t) - .5) * .006 * (v.co.z > .002)
    objet_bm("PICS", bm, roc, P, lisse=25)
    for k, (x, y) in enumerate(((-0.266, 1.090), (0.266, 1.090))):
        dd.torche("TORCHE_COIN_%d" % k, (x, y, 0.045), D, P, h=0.026, graine=k + 9)
    # clapet du lanceur : retient la bille au-dessus des couloirs O-R-C
    ys = gf.CENTRE_ARCHE[1] + math.sqrt((W_PF / 2) ** 2 - 0.022 ** 2)
    clapet = vide("CLAPET", (0.022, ys - 0.002, 0.036), P)
    cylindre("CLAPET_AXE", 0.0016, 0.034, (0, -0.032, 0), M["chrome"], clapet, segments=8, axe="Y")
    objet_bm("CLAPET_PLAQUE", bm_boite(0.0016, 0.026, 0.026, (0, -0.016, -0.0145), biseau=0.0005, segments=1), D["or"], clapet)
    a = _img(art("flanc")).crop((300, 250, 2048, 585)).resize((1024, 196), Image.LANCZOS)
    m = mat("fond_dragon", rugo=0.4, image=sauver_image("fond_dragon", _float(a)), image_emission=True, force=0.35)
    bm = bmesh.new()
    w = W_PF / 2
    f = bm.faces.new([bm.verts.new(p) for p in ((-w, L_PF - 0.0008, 0), (w, L_PF - 0.0008, 0), (w, L_PF - 0.0008, 0.112), (-w, L_PF - 0.0008, 0.112))])
    uv = bm.loops.layers.uv.new("UVMap")
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    objet_bm("FOND_PEINT", bm, m, P)


def decor_caisse(racine, M, D):
    """Dragon géant sur le fronton, ferrures et clous sur la caisse."""
    y0, y1, z1 = gf.BB_Y0, gf.CAB_Y1, gf.BB_Z0 + gf.BB_H
    yc = (y0 + y1) / 2
    e = 2.1
    g, t, m = dd.dragon("TOPPER", racine, (0.0, y0 + 0.055, z1 + 0.150), math.pi - 0.16, D, echelle=e, ouverture=math.radians(16))
    m.rotation_euler = (math.radians(-9), 0, 0)
    sd_ = -1
    for s, nom in ((-1, "G"), (1, "D")):
        dd.aile("TOPPER_AILE_" + nom, racine, (s * 0.07, yc + 0.075, z1 + 0.10), s, D, 0.235, (0.10, 0, s * 0.10))
    rng = np.random.default_rng(31)
    bm = bmesh.new()
    from mathutils import Matrix
    for k in range(46):
        x = rng.uniform(-0.31, 0.31)
        h = rng.uniform(0.04, 0.16) * (1 - abs(x) / 0.36)
        r = rng.uniform(0.022, 0.052)
        y = rng.uniform(y0 + 0.055, y1 - 0.055)
        if abs(x) < 0.11 and y < yc:
            h = min(h, 0.075)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=r * 1.25, radius2=r * 0.12, depth=h + 0.02, matrix=Matrix.Translation((x, y, z1 + h / 2)))
    from mathutils import noise
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    for _ in range(3):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.022], cuts=1)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
    for v in bm.verts:
        if v.co.z > z1 + 0.002:
            v.co += noise.noise_vector(v.co * 26) * 0.013 + noise.noise_vector(v.co * 70) * 0.006
            v.co.y = min(max(v.co.y, y0 + 0.012), y1 - 0.012)
    objet_bm("TOPPER_ROCHERS", bm, mat("roche_sombre", (0.045, 0.036, 0.036), rugo=0.85), racine, lisse=22)
    dd.pieces("TOPPER_OR", (0.20, y0 + 0.055, z1), 0.065, 260, D, racine, hauteur=0.028, r=0.0085)
    dd.pieces("TOPPER_OR_G", (-0.20, y0 + 0.055, z1), 0.060, 220, D, racine, hauteur=0.024, r=0.0085)
    for s in (-1, 1):
        dd.torche("TOPPER_TORCHE_%d" % (s + 1), (s * 0.275, y0 + 0.03, z1), D, racine, h=0.05, graine=s + 5).scale = (2.4, 2.4, 1.6)
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        for yy in (gf.CAB_Y0 + 0.10, gf.CAB_Y1 - 0.10):
            boite("FERRURE_%d_%d" % (s + 1, int(yy * 100)), 0.003, 0.045, gf.Z_AVANT - gf.Z_BAS - 0.02, (s * (xo + 0.0012), yy, (gf.Z_AVANT + gf.Z_BAS) / 2 - 0.004), D["fer"], racine, biseau=0.0008)
            for k in range(5):
                for dy in (-0.014, 0.014):
                    sphere("CLOU_%d_%d_%d_%d" % (s + 1, int(yy * 100), k, int(dy * 1000)), 0.0055, (s * (xo + 0.002), yy + dy, gf.Z_BAS + 0.035 + k * 0.055), D["or"], racine, seg=10, anneaux=6)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
