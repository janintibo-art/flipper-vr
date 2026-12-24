"""Table 9 : CLAUDE. Un bureau d'écrivain la nuit : une étincelle au-dessus des livres, du thé, des grues en papier.
Table dédiée à Claude, imaginée librement par lui à l'invitation de Tibo."""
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
import generer_cyber as gc
import generer_dragon as gd
import decor_pirate as dp
import decor_dragon as dd
import decor_claude as dc
import peinture_dragon as pd
import peinture_claude as pc
import police_dmd
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, objet_bm, bm_prisme, bm_boite,
                             sauver_image, forme_fleche, forme_cercle, arche_points, poteau, plan_uv)
from generer_dragon import (W_PF, L_PF, CX, X_LANCEUR, RB, MUR_H, HAUT_LANCEUR, GUIDE_G, GUIDE_D, SLING_G, SLING_D, OUTLANE_G, ORBITE_D,
                            SORTIE_G, SORTIE_D, ORBITE_G, PIVOT_DH, KICKBACK_X, REINJECTION_X, SPINNER, RAMPE_G_PTS, FIL_G_PTS, RAMPE_D_PTS,
                            FIL_D_PTS, BUMPERS, COULOIRS_X, SEPARATEURS_X, CIBLES, col, muret, fl)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "claude.glb")
TITRE_1 = "CLAUDE"
TITRE_2 = ""
ID = "claude"
SALLE = "generer_salle_claude"

# L'allée de livres qui mène sous l'étincelle (repère : y vers le joueur le long de l'allée)
ALLEE = gd.CHARNIERE
ANGLE_ALLEE = gd.ANGLE_TETE
A = gd.tete_vers_plateau
BLOC = gd.GROTTE
INCLINAISON = math.radians(40)
ETINCELLE = (ALLEE[0], ALLEE[1], 0.0665)
R_ETINCELLE = 0.039
ALCOVE = gd.DONJON
TROU_THE = gd.TROU_DONJON


def guide_orbite_g():
    """Entrée de l'orbite gauche. La bille tirée par la batte droite arrive à 31° de la verticale : elle rejoint le guide
    en le frôlant, puis il tourne (rayon 16 cm pour le centre de la bille) jusqu'à la verticale du couloir. Le bas du guide
    s'écarte de la trajectoire pour ne pas accrocher la bille. Renvoie le guide, du haut vers le bas, et le point où la bille
    le rejoint (la mire de la batte)."""
    a, rho, x_haut, y_haut = math.radians(31.2), 0.16, -0.2845, 0.6953
    cx, r = x_haut + rho, rho + RB + 0.0035
    pts = [(-0.3035, 0.745)] + [(cx - r * math.cos(a * k / 8), y_haut - r * math.sin(a * k / 8)) for k in range(9)]
    x, y = pts[-1]
    b = math.radians(19)
    pts.append((x + 0.070 * math.sin(b), y - 0.070 * math.cos(b)))
    return pts, (cx - rho * math.cos(a), y_haut - rho * math.sin(a))


SORTIE_G, MIRE_ORBITE_G = guide_orbite_g()
# le mur intérieur de l'orbite commence plus haut : le bas du couloir est tenu par l'éperon, ce qui laisse passer la bille guidée
ORBITE_G = ORBITE_G[:3] + [(-0.249, 0.712)]
# le tiroir à outils : une trappe sur le chemin naturel de la bille qui quitte les ampoules par la droite
TROU_OUTIL = (0.177, 0.727, (-0.12, -0.993))
MEUBLE_Y = 0.740
LETTRES = "CLAUDE"
LETTRES_POS = gd.LETTRES_POS
PAGE = (-0.118, 0.266, 0.100, 0.418)
PAGE_LIGNES = [0.371, 0.349, 0.327, 0.305, 0.283]
DEMANDES = ["poème", "code", "enquête", "conte"]
DEMANDES_POS = [(CX + dx, 0.4035) for dx in (-0.078, -0.026, 0.026, 0.078)]
JETONS_POS = [(CX - 0.08325 + 0.0185 * k, 0.442) for k in range(10)]
GRUES_POS = [(0.125 + 0.022 * k, 0.535) for k in range(3)]

ARG = (1.0, 0.33, 0.16)
OR = (1.0, 0.70, 0.22)
CREME = (1.0, 0.88, 0.66)
BLEU = (0.25, 0.50, 1.0)
SAUGE = (0.35, 1.0, 0.55)
ROSE = (1.0, 0.32, 0.50)
AMBRE = (1.0, 0.52, 0.08)

INSERTS = [
    fl("INSERT_RAMPEG_1", -0.1155, 0.444, 0.0110, OR, rot=0.50), fl("INSERT_RAMPEG_2", -0.129, 0.468, 0.0110, OR, rot=0.50),
    fl("INSERT_RAMPED_1", 0.048, 0.462, 0.0110, CREME, rot=-0.32), fl("INSERT_RAMPED_2", 0.057, 0.488, 0.0110, CREME, rot=-0.32),
    fl("INSERT_ORBITE_G", -0.2765, 0.690, 0.016, SAUGE), fl("INSERT_ORBITE_D", 0.2350, 0.690, 0.016, SAUGE),
    fl("INSERT_THE_1", 0.0125, 0.625, 0.0135, AMBRE, rot=0.02), fl("INSERT_THE_2", 0.0105, 0.660, 0.0135, AMBRE, rot=0.02),
    fl("INSERT_PENSEE", -0.052, 0.540, 0.0150, ARG, rot=ANGLE_ALLEE - math.pi),
    ("INSERT_HALO", "cercle", *A(0, 0.055), 0.0150, 0.0, ARG),
    ("INSERT_OUTIL", "cercle", 0.1715, 0.7010, 0.0056, 0.0, SAUGE),
    ("INSERT_KICKBACK", "cercle", KICKBACK_X, 0.215, 0.0085, 0.0, ARG),
    ("INSERT_REINJECTION", "cercle", REINJECTION_X, 0.215, 0.0085, 0.0, SAUGE),
    ("INSERT_BONUS_2", "cercle", CX - 0.039, 0.246, 0.0066, 0.0, BLEU),
    ("INSERT_BONUS_3", "cercle", CX - 0.014, 0.257, 0.0066, 0.0, BLEU),
    ("INSERT_BONUS_4", "cercle", CX + 0.014, 0.257, 0.0066, 0.0, BLEU),
    ("INSERT_BONUS_5", "cercle", CX + 0.039, 0.246, 0.0066, 0.0, BLEU),
    ("INSERT_EXTRA", "cercle", 0.030, 0.560, 0.0085, 0.0, ROSE),
    ("INSERT_TIR", "cercle", CX, 0.216, 0.0100, 0.0, ARG),
    ("INSERT_TEMPS", "sablier", CX, 0.1865, 0.0085, 0.0, BLEU),
    ("INSERT_COULOIR_1", "cercle", COULOIRS_X[0], 1.012, 0.0055, 0.0, BLEU),
    ("INSERT_COULOIR_2", "cercle", COULOIRS_X[1], 1.012, 0.0055, 0.0, BLEU),
    ("INSERT_COULOIR_3", "cercle", COULOIRS_X[2], 1.012, 0.0055, 0.0, BLEU),
    ("INSERT_CIBLE_1", "cercle", -0.119, 0.630, 0.0050, 0.0, OR),
    ("INSERT_CIBLE_2", "cercle", 0.1205, 0.696, 0.0045, 0.0, OR),
    ("INSERT_CIBLE_3", "cercle", 0.1385, 0.687, 0.0045, 0.0, OR),
] + [("INSERT_LETTRE_%d" % (k + 1), "cercle", x, y, 0.0092, 0.0, ARG) for k, (x, y) in enumerate(LETTRES_POS)] \
  + [("INSERT_JETON_%d" % (k + 1), "cercle", x, y, 0.0062, 0.0, CREME if k < 9 else ARG) for k, (x, y) in enumerate(JETONS_POS)] \
  + [("INSERT_DEMANDE_%d" % (k + 1), "losange", x, y, 0.0080, 0.0, c) for k, ((x, y), c) in enumerate(zip(DEMANDES_POS, (OR, BLEU, SAUGE, ROSE)))] \
  + [("INSERT_GRUE_%d" % (k + 1), "cercle", x, y, 0.0072, 0.0, CREME) for k, (x, y) in enumerate(GRUES_POS)]

LUMIERES = [
    ("LUMIERE_BAS_FFE0B0", CX, 0.200, (1.0, 0.85, 0.65)),
    ("LUMIERE_NOYAU_FF7040", -0.050, 0.560, (1.0, 0.40, 0.2)),
    ("LUMIERE_BUMPERS_FFB060", -0.045, 0.925, (1.0, 0.65, 0.3)),
    ("LUMIERE_TERMINAL_FFA040", 0.012, 0.690, (1.0, 0.6, 0.2)),
    ("LUMIERE_SLING_G_FFC080", CX - 0.15, 0.300, (1.0, 0.72, 0.45)),
    ("LUMIERE_SLING_D_FFC080", CX + 0.15, 0.300, (1.0, 0.72, 0.45)),
    ("LUMIERE_COULOIRS_8090FF", -0.060, 1.050, (0.45, 0.55, 1.0)),
    ("LUMIERE_ETINCELLE_FF6030", -0.095, 0.700, (1.0, 0.35, 0.15)),
    ("LUMIERE_CHAMBRE_FFE0C0", 0.150, 0.900, (1.0, 0.85, 0.7)),
    ("LUMIERE_ORBITE_G_6080FF", -0.275, 0.800, (0.3, 0.45, 1.0)),
    ("LUMIERE_ORBITE_D_6080FF", 0.235, 0.700, (0.3, 0.45, 1.0)),
]

VUES = {
    "a_etincelle": (gd._monde(0.105, 0.375, 0.120), gd._monde(-0.050, 0.655, 0.040), 32),
    "b_the": (gd._monde(-0.035, 0.540, 0.150), gd._monde(0.050, 0.800, 0.035), 26),
    "c_topper": ((-0.50, -0.75, 1.90), (0.0, 0.42, 1.86), 36),
}
SANS_VITRE = ("a_etincelle", "b_the")
BILLES_RENDU = [(gf.PIVOT_G[0] + 0.05, 0.215), (0.030, 0.600), (-0.19, 0.55)]
TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.015),
    "rampe_creme": ((0.92, 0.86, 0.76), 0.07),
    "rampe_argile": ((1.0, 0.74, 0.60), 0.07),
}


def contour_insert(forme, x, y, s, rot):
    if forme == "sablier":
        return [(x + a * s, y + b * s) for a, b in ((-0.8, -1), (0.8, -1), (0.2, 0), (0.8, 1), (-0.8, 1), (-0.2, 0))]
    return gd.contour_insert(forme, x, y, s, rot)


def texture_plateau():
    W = 3072
    H = int(W * L_PF / W_PF)
    k = W / W_PF
    X = lambda x: (x + W_PF / 2) * k
    Y = lambda y: (L_PF - y) * k
    q = lambda x, y: (X(x), Y(y))
    e = lambda m: max(1, int(round(m * k)))
    a = pc.ciel(H, W, 41, haut=(8, 12, 28), bas=(17, 25, 52), voile=(44, 36, 78))
    xa, ya = A(0, 0.075)
    pd.lueur(a, X(xa), Y(ya), 0.17 * k, (0.60, 0.20, 0.09), 0.70)
    pd.lueur(a, X(CX), Y(0.33), 0.30 * k, (0.26, 0.15, 0.09), 0.55)
    pd.lueur(a, X(-0.03), Y(0.95), 0.22 * k, (0.34, 0.20, 0.08), 0.5)
    pd.lueur(a, X(0.006), Y(0.72), 0.09 * k, (0.5, 0.26, 0.05), 0.6)
    pc.etoiles(a, 1500, 17, taille=1.7)
    im = pc.img(a)
    d = ImageDraw.Draw(im)
    trait, trait2 = (150, 164, 214), (88, 100, 150)
    rng = np.random.default_rng(12)
    # ondes autour de la pensée et constellations
    for r in (0.040, 0.062, 0.086, 0.112):
        n = int(r * 420)
        for i in range(n):
            if i % 2 == 0:
                d.arc([X(xa) - r * k, Y(ya) - r * k, X(xa) + r * k, Y(ya) + r * k], 360 * i / n, 360 * (i + 0.55) / n, fill=(200, 110, 80), width=e(0.0009))
    figures = [([(-0.118, 0.965), (-0.020, 0.965), (0.035, 0.885), (-0.050, 0.900), (-0.150, 0.910)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4)]),
               ([(-0.235, 0.470), (-0.205, 0.500), (-0.170, 0.490), (-0.160, 0.530), (-0.215, 0.560)], [(0, 1), (1, 2), (2, 3), (1, 4)]),
               ([(0.150, 0.590), (0.185, 0.615), (0.170, 0.650), (0.130, 0.640), (0.118, 0.600)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
               ([(-0.250, 1.060), (-0.215, 1.085), (-0.180, 1.070), (-0.205, 1.110)], [(0, 1), (1, 2), (1, 3)]),
               ([(-0.215, 0.180), (-0.190, 0.150), (-0.165, 0.160)], [(0, 1), (1, 2)]), ([(0.150, 0.165), (0.175, 0.150), (0.200, 0.172)], [(0, 1), (1, 2)])]
    for pts, liens in figures:
        pc.constellation(d, [q(*p) for p in pts], liens, c=trait2, r=e(0.0016), ep=e(0.0007))
    for x, y, s, mi in ((0.150, 0.612, 0.050, False), (-0.200, 0.505, 0.042, True), (0.215, 1.085, 0.050, False), (-0.062, 0.480, 0.026, False)):
        pc.grue(d, X(x), Y(y), s * k, c=(40, 54, 96), ombre=(30, 42, 78), miroir=mi, trait=trait, ep=e(0.0006))
    # la page d'écriture
    x0, y0, x1, y1 = PAGE
    ombre = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ombre).rectangle([X(x0) + e(0.004), Y(y1) + e(0.005), X(x1) + e(0.004), Y(y0) + e(0.005)], fill=150)
    from PIL import ImageFilter
    bx = (int(X(x0)) - 60, int(Y(y1)) - 60, int(X(x1)) + 80, int(Y(y0)) + 80)
    im.paste(Image.new("RGB", (bx[2] - bx[0], bx[3] - bx[1]), (0, 0, 0)), bx[:2], ombre.crop(bx).filter(ImageFilter.GaussianBlur(14)))
    pw, ph = int(X(x1) - X(x0)), int(Y(y0) - Y(y1))
    pa = pc.page(pw, ph, 5) * np.array((0.93, 0.92, 0.90), np.float32)
    im.paste(pc.img(pa), (int(X(x0)), int(Y(y1))))
    d = ImageDraw.Draw(im)
    encre, ligne = (44, 42, 64), (150, 160, 190)
    for yl in PAGE_LIGNES:
        d.line([q(x0 + 0.008, yl - 0.0075), q(x1 - 0.008, yl - 0.0075)], fill=ligne, width=e(0.0005))
    d.line([q(x0 + 0.008, 0.3875), q(x1 - 0.008, 0.3875)], fill=(190, 110, 84), width=e(0.0007))
    for nom, (x, y) in zip(DEMANDES, DEMANDES_POS):
        d.text((X(x), Y(y - 0.0118)), nom, font=pc.fonte("main", 0.0080 * k), fill=encre, anchor="mm")
    pc.etincelle(d, X(x1 - 0.011), Y(y0 + 0.010), 0.0065 * k, pc.ARGILE)
    # règle graduée dans le couloir du lanceur
    d.rectangle([X(X_LANCEUR), Y(HAUT_LANCEUR), W, Y(0)], fill=(168, 128, 70))
    for j in range(int(HAUT_LANCEUR * 200)):
        y = 0.02 + j * 0.005
        if y > HAUT_LANCEUR - 0.01:
            break
        lg = 0.016 if j % 10 == 0 else (0.011 if j % 2 == 0 else 0.007)
        d.line([q(W_PF / 2 - 0.002, y), q(W_PF / 2 - 0.002 - lg, y)], fill=(40, 26, 14), width=e(0.0006))
        if j % 10 == 0 and j:
            pd.ombre_texte(im, str(j // 2), X(X_LANCEUR + 0.010), Y(y), pc.fonte("serif", 0.0070 * k), (40, 26, 14), contour=(168, 128, 70), ep=0, rot=90)
    d = ImageDraw.Draw(im)
    # liserés des inserts, des couloirs et des bumpers
    dore = (216, 166, 92)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        g = 1.25 if forme == "fleche" else 1.18
        pts = [q(*p) for p in contour_insert(forme, x, y, s * g, rot)]
        d.polygon(pts, fill=(8, 9, 18))
        d.line(pts + pts[:2], fill=dore, width=e(.0010), joint="curve")
    jx0, jx1, jy = JETONS_POS[0][0] - 0.012, JETONS_POS[-1][0] + 0.012, JETONS_POS[0][1]
    for s, xx in ((1, jx0), (-1, jx1)):
        d.line([q(xx + s * 0.004, jy + 0.010), q(xx, jy + 0.010), q(xx, jy - 0.010), q(xx + s * 0.004, jy - 0.010)], fill=dore, width=e(.0012), joint="curve")
    for pts in (GUIDE_G, GUIDE_D):
        s = 1 if pts is GUIDE_G else -1
        d.line([q(p[0] + s * .012, p[1] + .004) for p in pts], fill=dore, width=e(.0016), joint="curve")
    for s in (SLING_G, SLING_D):
        cxs, cys = sum(p[0] for p in s) / 3, sum(p[1] for p in s) / 3
        g = [q(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        d.polygon(g, fill=(10, 14, 32))
        d.line(g + g[:2], fill=dore, width=e(.0016), joint="curve")
    for bx_, by_ in BUMPERS:
        for r, c in ((.044, dore), (.0425, (10, 12, 26)), (.040, (120, 62, 40)), (.0388, (10, 12, 26))):
            d.ellipse([X(bx_) - e(r), Y(by_) - e(r), X(bx_) + e(r), Y(by_) + e(r)], fill=c)
        for i in range(16):
            t = 2 * math.pi * i / 16
            d.line([q(bx_ + .047 * math.cos(t), by_ + .047 * math.sin(t)), q(bx_ + (.053 + .004 * (i % 2)) * math.cos(t), by_ + (.053 + .004 * (i % 2)) * math.sin(t))], fill=dore, width=e(.0009))
    d.line([q(*p) for p in arche_points(72, .02)], fill=dore, width=e(.0016), joint="curve")
    for x, c in ((KICKBACK_X, (200, 104, 72)), (REINJECTION_X, (110, 170, 120))):
        d.rectangle([X(x - .018), Y(.255), X(x + .018), Y(.06)], outline=c, width=e(.0012))
    # légendes
    creme = (244, 232, 206)
    sf = lambda t: pc.fonte("serif", t * k)
    for t, x, y, h in (("REJOUE", CX, .2000, .0060), ("EXTRA BALL", .030, .5455, .0048), ("OUTILS", .178, .6905, .0052),
                       ("REBOND", KICKBACK_X, .238, .0048), ("BROUILLON", REINJECTION_X, .238, .0042),
                       ("PAUSE THÉ", .0135, .5935, .0058), ("PENSÉE", -.050, .5130, .0056), ("ORBITE", -.2765, .655, .0054), ("ORBITE", .235, .655, .0054),
                       ("FENÊTRE DE CONTEXTE", -.032, .4595, .0050), ("GRUES EN PAPIER", .147, .5545, .0046), ("IDÉES", -.047, .845, .0064)):
        pd.ombre_texte(im, t, X(x), Y(y), sf(h), creme, contour=(8, 10, 22), ep=e(.0007))
    pd.ombre_texte(im, "POÈME", X(-.142), Y(.432), sf(.0056), creme, contour=(8, 10, 22), ep=e(.0007), rot=-28)
    pd.ombre_texte(im, "ORIGAMI", X(.079), Y(.452), sf(.0056), creme, contour=(8, 10, 22), ep=e(.0007), rot=18)
    for i, c in enumerate("OUI"):
        pd.ombre_texte(im, c, X(COULOIRS_X[i]), Y(1.060), sf(.0125), creme, contour=(8, 10, 22), ep=e(.0008))
    a = pc.tab(im)
    yy = np.linspace(L_PF, 0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, W, dtype=np.float32)[None]
    b = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    a *= (0.6 + 0.4 * np.clip(b / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_claude", a)


def texture_ecran():
    W, H = 128, 32
    g = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for s, y, e, c in (("CLAUDE", 2, 2, (1.0, 0.42, 0.22)), ("BONJOUR !", 20, 1, (1.0, 0.86, 0.62))):
        police_dmd.dessiner_texte(g, s, (W - police_dmd.largeur_texte(s, e)) // 2, y, c, e)
    C = 8
    a = np.array(g, np.float32)
    a[a.sum(-1) == 0] = (0.030, 0.016, 0.010)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    pt = np.clip(C * .42 - np.hypot(xx - C / 2 + .5, yy - C / 2 + .5), 0, 1)
    return sauver_image("ecran_claude", a.repeat(C, 0).repeat(C, 1) * np.tile(pt, (H, W))[..., None])


def materiaux():
    n = lambda *a, **k: mat(*a, **k)
    M = {
        "plateau": n("plateau_claude", rugo=0.2, coat=1.0, image=texture_plateau()),
        "bois": n("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": n("laque_bleu_nuit", (0.010, 0.017, 0.048), rugo=0.28, coat=0.8),
        "flanc": n("flanc_claude", rugo=0.3, coat=0.8, image=sauver_image("flanc_claude", pc.flanc()), image_emission=True, force=0.18),
        "chrome": n("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": n("acier_satine", (0.55, 0.53, 0.50), metal=1.0, rugo=0.3),
        "noir_mat": n("fer_noir", (0.02, 0.018, 0.018), metal=0.7, rugo=0.42),
        "anodise": n("laiton_brosse", (0.60, 0.40, 0.15), metal=1.0, rugo=0.28),
        "caoutchouc": n("caoutchouc_argile", (0.42, 0.09, 0.04), rugo=0.7),
        "caoutchouc_noir": n("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": n("plastique_creme", (0.74, 0.66, 0.50), rugo=0.3),
        "batte": n("batte_creme", (0.90, 0.85, 0.74), rugo=0.2),
        "vitre": n("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": n("rampe_creme", (0.80, 0.70, 0.55), rugo=0.03, alpha=0.26),
        "rampe_b": n("rampe_argile", (1.0, 0.48, 0.30), rugo=0.03, alpha=0.28),
        "trou": n("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": n("dorure_logo", (1.0, 0.72, 0.34), metal=0.8, rugo=0.25, emission=(1.0, 0.6, 0.25), force=0.7),
        "blanc_texte": n("texte_creme", (0.95, 0.88, 0.72), rugo=0.4, emission=(1.0, 0.85, 0.6), force=0.3),
        "tablier": n("tablier_claude", rugo=0.5, image=sauver_image("tablier_claude", pc.tablier())),
        "carte": n("carte_regles_claude", rugo=0.6, image=sauver_image("carte_claude", pc.carte())),
        "grille": n("grille_hp", rugo=0.5, metal=0.6, image=gf.texture_grille()),
        "fronton": n("fronton_claude", image=sauver_image("fronton_claude", pc.fronton()), image_emission=True, force=1.5, rugo=0.15),
        "ecran": n("ECRAN_dmd", image=texture_ecran(), image_emission=True, force=3.0, rugo=0.2),
        "logo": n("logo_claude", (1.0, 0.90, 0.72), metal=0.2, rugo=0.25, emission=(1.0, 0.84, 0.62), force=1.6),
        "cible": n("cible_argile", (0.50, 0.105, 0.045), rugo=0.3, emission=(1.0, 0.25, 0.10), force=0.4),
        "bouton_rouge": n("bouton_argile", (1.0, 0.30, 0.14), rugo=0.15, emission=(1.0, 0.28, 0.12), force=2.0),
        "bouton_vert": n("bouton_sauge", (0.3, 1.0, 0.5), rugo=0.15, emission=(0.25, 1.0, 0.45), force=2.0),
        "bouton_bleu": n("bouton_creme", (1.0, 0.85, 0.6), rugo=0.15, alpha=0.9, emission=(1.0, 0.8, 0.5), force=1.5),
        "flash_rouge": n("flash_argile", (1.0, 0.30, 0.14), rugo=0.1, alpha=0.85, emission=(1.0, 0.26, 0.10), force=3.0),
        "flash_bleu": n("flash_ambre", (1.0, 0.62, 0.2), rugo=0.1, alpha=0.85, emission=(1.0, 0.55, 0.12), force=3.0),
        "pommeau": n("pommeau_lanceur", (0.72, 0.20, 0.10), rugo=0.1, alpha=0.9),
        "verre_ecran": n("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": n("plastiques_claude", rugo=0.2, coat=0.8, image=sauver_image("atlas_claude", pc.atlas()), image_emission=True, force=0.3),
    }
    return M


CELLULES = {"etincelle": "dragon", "grue": "porte", "the": "gelee", "plume": "tresor"}


def plaque_art(nom, contour, z0, z1, cellule, M, parent):
    return gd.plaque_art(nom, contour, z0, z1, CELLULES[cellule], M, parent)


def construire():
    gc.dimensionner()
    gf.remise_a_zero()
    gf.MATS.clear()
    dd.oublier()
    gf.MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.TITRE_1, gf.TITRE_2 = TITRE_1, TITRE_2
    M, D = materiaux(), dc.materiaux()
    ancien = gf.texte

    def texte(nom, ch, t, loc, m, parent=None, rot=(0, 0, 0), extrusion=0.0, align="CENTER", espacement=1.0):
        if not ch.strip():
            return vide(nom, loc, parent)
        if nom == "FRONTON_LOGO_1":
            t, loc = t * 1.30, (loc[0], loc[1], loc[2] - 0.012)
        return dd.texte(nom, ch.strip(), t, loc, m, parent, rot, extrusion, 1.04, fonte="DMSerifDisplay-Regular")

    gf.texte = texte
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
    couloirs(P, M, D)
    for i, ((x, y), c) in enumerate(zip(BUMPERS, ("ampoule_a", "ampoule_b", "ampoule_c"))):
        dc.ampoule(i + 1, x, y, c, M, D, P)
    capteurs(P)
    visees(P)
    rampes(P, M, D)
    toits(P, M, D)
    allee(P, M, D)
    alcove(P, M, D)
    cibles(P, M, D)
    outils(P, M, D)
    spinner(P, M, D)
    battes(P, M, D)
    relances(P, M, D)
    plastiques(P, M, D)
    for k, ((x, y), m) in enumerate(zip(((-0.178, 1.028), (0.060, 1.035)), (M["flash_rouge"], M["flash_bleu"]))):
        cylindre("FLASHER_%d_SOCLE" % (k + 1), 0.010, 0.026, (x, y, 0), D["fer"], P, segments=16)
        sphere("FLASHER_%d" % (k + 1), 0.0125, (x, y, 0.030), m, P, seg=24, anneaux=12, demi=True)
        tore("FLASHER_%d_BAGUE" % (k + 1), 0.0128, 0.0012, (x, y, 0.030), D["laiton"], P, seg=32, seg2=6)
        gc.col_poteau("COL_FLASHER_%d" % (k + 1), x, y, 0.011, P)
    encre = mat("encre_noire", (0.012, 0.010, 0.016), rugo=0.5)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        m = mat("insert_" + nom.lower(), tuple(0.25 + 0.55 * c for c in coul), rugo=0.10, emission=coul, force=4.0)
        prisme(nom, contour_insert(forme, x, y, s, rot), -0.001, 0.0004, m, P, lisse=None)
    for k, (x, y) in enumerate(LETTRES_POS):
        dd.texte("TEXTE_LETTRE_%d" % k, LETTRES[k], 0.0135, (x, y, 0.0006), encre, P, fonte="DMSerifDisplay-Regular")
    for k in range(4):
        i = [t for t in INSERTS if t[0] == "INSERT_BONUS_%d" % (k + 2)][0]
        dd.texte("TEXTE_BONUS_%d" % k, "%dx" % (k + 2), 0.0078, (i[2], i[3], 0.0006), encre, P, fonte="DMSerifDisplay-Regular")
    for nom, x, y, _ in LUMIERES:
        vide(nom, (x, y, 0.012), P)
    x0, y0, x1, y1 = PAGE
    for k, yl in enumerate(PAGE_LIGNES):
        vide("PAGE_LIGNE_%d" % k, ((x0 + x1) / 2, yl, 0.0012), P)
    decor_haut(P, M, D)


def couloirs(P, M, D):
    """Couloirs O-U-I du haut : les séparateurs sont de gros crayons couchés, pointe vers le joueur."""
    lot = dc.Lot()
    couche = Matrix.Rotation(math.pi / 2, 4, "X")
    for i, x in enumerate(SEPARATEURS_X):
        col("COULOIR_%d" % (i + 1), gf.contour_epais([(x, 1.035), (x, 1.082)], 0.006), P, 0.030)
        for y in (1.035, 1.082):
            gc.col_poteau("COL_POINTE_COULOIR_%d_%d" % (i, int(y * 1000)), x, y, 0.0042, P)
        dc.crayon(lot, dc.T(x, 1.0795, 0.0046) @ couche, 0.052, 0.0046, D[dc.COUVERTURES[(i * 3) % 8]], D)
    lot.objet("COULOIRS_CRAYONS", P)
    for i, x in enumerate(COULOIRS_X):
        vide("CAPTEUR_COULOIR_%d" % (i + 1), (x, 1.058, RB), P)


def capteurs(P):
    F, R = FIL_G_PTS, FIL_D_PTS
    for nom, p in (("ORBITE_G", (-0.2775, 0.810, RB)), ("ORBITE_D", (0.2350, 0.760, RB)),
                   ("RAMPE_G", (F[1][0], F[1][1], F[1][2] + RB)), ("RAMPE_D", (R[1][0], R[1][1], R[1][2] + RB)),
                   ("SPINNER", (SPINNER[0], SPINNER[1], RB)), ("KICKBACK", (KICKBACK_X, 0.150, RB)), ("REINJECTION", (REINJECTION_X, 0.150, RB)),
                   ("SOMMET", (0.040, gf.CENTRE_ARCHE[1] + math.sqrt((W_PF / 2 - RB - 0.004) ** 2 - 0.040 ** 2), RB))):
        vide("CAPTEUR_" + nom, p, P)


def visees(P):
    """Points de mire des battes : les règles envoient la bille vers l'un d'eux selon le moment où l'on appuie."""
    for nom, (x, y) in (("ALLEE", A(0, 0.108)), ("THE", (ALCOVE[0], ALCOVE[1] - 0.010)), ("RAMPE_G", RAMPE_G_PTS[0][:2]), ("RAMPE_D", RAMPE_D_PTS[0][:2]),
                        ("ORBITE_G", MIRE_ORBITE_G)):
        vide("VISEE_" + nom, (x, y, RB), P)


def regle(nom, a, b, h, P, D, ep=0.0036):
    """Règle en bois posée sur la tranche, graduée sur ses deux faces."""
    a, b = Vector(a), Vector(b)
    lg, ang = (b - a).length, math.atan2(b.y - a.y, b.x - a.x)
    lot = dc.Lot()
    o = dc.T((a.x + b.x) / 2, (a.y + b.y) / 2, 0, ang)
    lot.boite((lg, ep, h), o @ dc.T(0, 0, h / 2), D["bois_clair"])
    n = int(lg / 0.004)
    for k in range(1, n):
        ht = h * (0.34 if k % 5 == 0 else 0.18)
        for s in (-1, 1):
            lot.boite((0.0005, 0.0003, ht), o @ dc.T(-lg / 2 + k * lg / n, s * (ep / 2 + 0.0001), h - ht / 2 - 0.001), D["mine"])
    return lot.objet(nom, P)


def liasse(nom, contour, h, P, D, graine=0, couches=6):
    """Pile de feuilles un peu en désordre, sur un contour de collision."""
    rng = np.random.default_rng(graine)
    cx, cy = sum(p[0] for p in contour) / len(contour), sum(p[1] for p in contour) / len(contour)
    bm = bmesh.new()
    me = bpy.data.meshes.new("tmp")
    for k in range(couches):
        a, f = rng.uniform(-0.035, 0.035), rng.uniform(0.955, 1.0)
        c, s = math.cos(a), math.sin(a)
        pts = [(cx + ((x - cx) * c - (y - cy) * s) * f, cy + ((x - cx) * s + (y - cy) * c) * f) for x, y in contour]
        b2 = bm_prisme(pts, h * k / couches, h * (k + 1) / couches - 0.0004)
        n0 = len(bm.faces)
        b2.to_mesh(me)
        b2.free()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for fa in bm.faces[n0:]:
            fa.material_index = k % 2
    bpy.data.meshes.remove(me)
    papier2 = mat("papier_ivoire", (0.74, 0.70, 0.62), rugo=0.75)
    return objet_bm(nom, bm, [D["papier"], papier2], P)


def rampes(P, M, D):
    R, F = RAMPE_G_PTS, FIL_G_PTS
    gf.construire_rampe(P, M, "_G", R, F, [(R[3], 0.028), (R[4], 0.029), (F[1], 0.021), (F[3], 0.020)], mat_rampe=M["rampe"], entree=(0.035, -0.0042), avant=[(0.13, -0.035)])
    R, F = RAMPE_D_PTS, FIL_D_PTS
    gf.construire_rampe(P, M, "_D", R, F, [(R[3], 0.028), (F[1], -0.021), (F[3], -0.021)], mat_rampe=M["rampe_b"], entree=(0.035, -0.0042), avant=[(0.13, -0.035)])
    gd.ouvrir_entree("COL_RAMPE_G", RAMPE_G_PTS)
    gd.ouvrir_entree("COL_RAMPE_D", RAMPE_D_PTS)
    # rampe du poème : un long ruban de papier couvert de lignes d'écriture
    ch = [p for p in dp.catmull(RAMPE_G_PTS, 9)]
    lot = dc.Lot()
    rng = np.random.default_rng(3)
    for a, b in zip(ch[4:-1], ch[5:]):
        t = (b - a)
        o = Matrix.Translation((a + b) / 2 + Vector((0, 0, 0.0018))) @ Matrix.Rotation(math.atan2(t.y, t.x), 4, "Z") @ Matrix.Rotation(-math.atan2(t.z, math.hypot(t.x, t.y)), 4, "Y")
        lot.boite((t.length * 1.04, 0.043, 0.0005), o, D["papier"])
        for lat in (-0.014, -0.007, 0.0, 0.007, 0.014):
            if rng.random() < 0.82:
                f = rng.uniform(0.45, 0.92)
                lot.boite((t.length * f, 0.0011, 0.0003), o @ dc.T(t.length * (f - 1) / 2 * rng.uniform(0.2, 1.0), lat, 0.0004), D["mine"])
    lot.objet("RUBAN_POEME", P)
    for nom, pts, m in (("G", RAMPE_G_PTS, "laiton"), ("D", RAMPE_D_PTS, "laiton")):
        li = dp.catmull(pts, 8)
        for cote in (-1, 1):
            bord = []
            for i, p in enumerate(li):
                t = (li[min(i + 1, len(li) - 1)] - li[max(i - 1, 0)])
                bord.append(p + Vector((-t.y, t.x, 0)).normalized() * cote * 0.0242 + Vector((0, 0, 0.0245)))
            dp.tube("LISERE_RAMPE_%s_%d" % (nom, cote + 1), bord, 0.0009, D[m], P, seg=6)
    for nom, F in (("G", FIL_G_PTS), ("D", FIL_D_PTS)):
        li = dp.catmull(F, 6)
        for k in range(4, len(li) - 2, 5):
            t = (li[k + 1] - li[k - 1]).normalized()
            lat = Vector((-t.y, t.x, 0)).normalized()
            pts = [li[k] + lat * 0.0178 * math.cos(a) + Vector((0, 0, 0.0165 - 0.0195 * math.sin(a))) for a in np.linspace(0, math.pi, 12)]
            dp.tube("COLLIER_%s_%d" % (nom, k), pts, 0.0011, M["chrome"], P, seg=6)
    # petites grues posées sur le bord de la rampe de droite
    li = dp.catmull(RAMPE_D_PTS, 8)
    for k, i in enumerate((14, 24, 34)):
        t = (li[i + 1] - li[i - 1])
        p = li[i] + Vector((-t.y, t.x, 0)).normalized() * -0.0262 + Vector((0, 0, 0.0285))
        dc.grue("GRUE_RAMPE_%d" % (k + 1), tuple(p), math.atan2(t.y, t.x) + 0.4, 0.030, D, P)


def toits(P, M, D):
    """Murs bas en pente (des règles graduées) : la bille qui descend des ampoules repart vers l'orbite gauche ou la batte du haut."""
    for nom, pts, h in (("TOIT_G", [(-0.088, 0.890), (-0.160, 0.876), (-0.2405, 0.8585)], 0.040), ("TOIT_D", [(-0.088, 0.890), (-0.040, 0.838), (0.053, 0.790), (0.110, 0.738), (0.152, 0.7165)], 0.034)):
        col(nom, gf.contour_epais(pts, 0.007), P, h + 0.001)
        for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            regle("%s_REGLE_%d" % (nom, k), a, b, h, P, D)
            col("%s_JOINT_%d" % (nom, k), gc.forme_cercle(a[0], a[1], 0.0035, 12), P, h + 0.001)
            cylindre("%s_PIVOT_%d" % (nom, k), 0.0032, h + 0.002, (a[0], a[1], 0), D["laiton"], P, segments=12)
        cylindre("%s_PIVOT_FIN" % nom, 0.0032, h + 0.002, (pts[-1][0], pts[-1][1], 0), D["laiton"], P, segments=12)
    for nom, pts, g in (("SOUS_RAMPE_D", [(0.056, 0.662), (0.111, 0.662), (0.114, 0.731), (0.095, 0.750), (0.052, 0.787)], 3), ("SOUS_RAMPE_G", [(-0.2525, 0.665), (-0.202, 0.648), (-0.147, 0.640), (-0.147, 0.690), (-0.2525, 0.700)], 4)):
        col(nom, pts, P, 0.020)
        liasse(nom, pts, 0.018, P, D, g)
    coin = [(-0.2525, 0.638), (-0.1915, 0.556), (-0.1985, 0.606), (-0.2035, 0.655), (-0.2080, 0.700), (-0.2525, 0.706)]
    col("EPERON_G", coin, P, 0.045)
    liasse("EPERON_G", coin, 0.034, P, D, 7, couches=9)
    y, xm = PIVOT_DH[1], ORBITE_D[-1][0] - 0.0035
    coin = [(xm, y - 0.005), (xm, y + 0.060), (PIVOT_DH[0] - 0.004, y + 0.0105), (PIVOT_DH[0] + 0.004, y + 0.004)]
    col("COIN_BATTE_DH", coin, P, MUR_H + 0.001)
    liasse("COIN_BATTE_DH", coin, 0.024, P, D, 5)


def allee(P, M, D):
    """Deux rangées de livres debout mènent sous l'étincelle ; la bille y est cueillie et monte en son cœur."""
    rng = np.random.default_rng(8)
    debout = Matrix.Rotation(-math.pi / 2, 4, "Y")
    for s in (-1, 1):
        pts = [A(s * 0.0215, 0.108), A(s * 0.0250, 0.108), A(s * 0.031, 0.060), A(s * 0.038, 0.0), A(s * 0.038, -0.060), A(s * 0.0175, -0.060), A(s * 0.0175, 0.050)]
        col("ALLEE_%s" % ("D" if s > 0 else "G"), pts, P)
        lot = dc.Lot()
        y = 0.1065
        while y > -0.058:
            ep = min(rng.uniform(0.0045, 0.0095), y + 0.060)
            ym = y - ep / 2
            dedans = float(np.interp(ym, [-0.06, 0.05, 0.108], [0.0175, 0.0175, 0.0215]))
            dehors = float(np.interp(ym, [-0.06, 0.0, 0.06, 0.108], [0.038, 0.038, 0.031, 0.0262]))
            ht = rng.uniform(0.024, 0.037) * (0.72 if ym > 0.085 else 1.0)
            cx_, cy_ = A(s * (dedans + dehors) / 2, ym)
            dc.livre(lot, dc.T(cx_, cy_, ht / 2, ANGLE_ALLEE + math.pi / 2) @ Matrix.Rotation(rng.uniform(-0.03, 0.03), 4, "Y") @ debout, ht, dehors - dedans, ep * 0.94,
                     D[dc.COUVERTURES[int(rng.integers(8))]], D, dore=ep > 0.006)
            y -= ep
        lot.objet("ALLEE_LIVRES_%s" % ("D" if s > 0 else "G"), P)
        bx, by = A(s * 0.0236, 0.1105)
        o = dc.T(bx, by, 0, ANGLE_ALLEE)
        lot = dc.Lot()
        lot.boite((0.0075, 0.0012, 0.022), o @ dc.T(0, 0, 0.011), D["laiton"])
        lot.boite((0.0075, 0.010, 0.0010), o @ dc.T(0, -0.0045, 0.0005), D["laiton"])
        lot.objet("ALLEE_SERRE_LIVRES_%s" % ("D" if s > 0 else "G"), P)
    col("ALLEE_FOND", [A(-0.020, 0.036), A(0.020, 0.036), A(0.020, -0.05), A(-0.020, -0.05)], P)
    fx, fy = A(0, -0.008)
    dc.pile("ALLEE_FOND_LIVRES", fx, fy, 0, 2, 0.084, 0.0335, ANGLE_ALLEE + math.pi / 2, P, D, graine=5, ep=(0.008, 0.010))
    vide("PENSEE_CAPTURE", (*A(0, 0.055), RB), P)
    vide("PENSEE_SORTIE", (*A(0, 0.100), RB + 0.001), P)
    # la bille redescend en douceur vers la base de la batte droite : le joueur a toute la batte pour choisir son tir
    sx, sy = A(0, 0.100)
    lg = math.hypot(0.055 - sx, 0.180 - sy)
    vide("PENSEE_DIR", (sx + (0.055 - sx) / lg * 0.1, sy + (0.180 - sy) / lg * 0.1, RB + 0.001), P)
    # derrière l'allée : une pile de grands livres porte la tige de laiton de l'étincelle
    col("BLOC", BLOC, P)
    haut = dc.pile("BLOC_LIVRES", -0.094, 0.817, 0, 4, 0.122, 0.092, 0.42, P, D, graine=11, ep=(0.0075, 0.0105))
    n = Vector((0, -math.cos(INCLINAISON), math.sin(INCLINAISON)))
    c = Vector(ETINCELLE)
    pied = Vector((ALLEE[0] - 0.004, 0.772, haut))
    lot = dc.Lot()
    lot.tour([(0.012, 0.0), (0.012, 0.0015), (0.009, 0.003), (0.003, 0.004)], dc.T(*pied), D["laiton"], seg=24)
    lot.tube([pied + Vector((0, 0, 0.003)), c - n * 0.034, c - n * 0.006], 0.0016, D["laiton"], seg=8)
    lot.sph(0.0032, dc.T(*(c - n * 0.034)), D["laiton"], seg=10)
    lot.objet("ETINCELLE_TIGE", P)
    dc.etincelle("ETINCELLE", P, ETINCELLE, R_ETINCELLE, D, incline=-INCLINAISON)
    vide("ETINCELLE_COEUR", tuple(c + n * 0.0145), P)
    dc.pot_crayons("BLOC_POT", -0.128, 0.852, P, D, graine=3).location.z = haut
    dc.grue("GRUE_BLOC", (-0.060, 0.846, haut + 0.006), 2.2, 0.034, D, P)


def alcove(P, M, D):
    """La pause thé : une niche entre deux piles de livres, la tasse au fond, la théière au-dessus."""
    x, y = ALCOVE
    col("ALCOVE_G", [(x - 0.0345, y - 0.0135), (x - 0.0215, y - 0.0060), (x - 0.0215, y + 0.060), (x - 0.0340, y + 0.068)], P)
    col("ALCOVE_D", [(x + 0.0345, y - 0.0135), (x + 0.0215, y - 0.0060), (x + 0.0215, y + 0.060), (x + 0.0340, y + 0.068)], P)
    for s in (-1, 1):
        gc.col_poteau("COL_POT_%d" % (s + 1), x + s * 0.0355, y, 0.0135, P)
        dc.pot_crayons("ALCOVE_POT_%d" % (s + 1), x + s * 0.0355, y, P, D, h=0.034, r=0.0132, graine=s + 6)
        dc.pile("ALCOVE_PILE_%d" % (s + 1), x + s * 0.0283, y + 0.038, 0, 4, 0.060, 0.0132, math.pi / 2, P, D, graine=s + 14, ep=(0.0068, 0.0092))
    col("ALCOVE_FOND", [(x - 0.034, y + 0.056), (x + 0.034, y + 0.056), (x + 0.034, y + 0.066), (x - 0.034, y + 0.066)], P)
    lot = dc.Lot()
    dc.livre(lot, dc.T(x, y + 0.061, 0.021) @ Matrix.Rotation(math.pi / 2, 4, "X"), 0.068, 0.042, 0.0095, D["c_argile"], D)
    dc.bm_etincelle(lot, 0.011, D["or"], ep=0.25, M4=dc.T(x, y + 0.0555, 0.021))
    lot.objet("ALCOVE_LIVRE_FOND", P)
    tx, ty, d = TROU_THE
    vide("TROU_1", (tx, ty, 0), P)
    vide("TROU_1_DIR", (tx + d[0] * 0.05, ty + d[1] * 0.05, 0), P)
    dc.tasse("TASSE", tx, ty, P, D, r=0.0212, anse=-math.pi / 2)
    dc.theiere("THEIERE", (x - 0.004, y + 0.090, 0.0), -0.5, D, P, e=0.92)
    lueur = mat("lueur_the", (1.0, 0.5, 0.12), rugo=0.5, emission=(1.0, 0.42, 0.08), force=1.6)
    boite("ALCOVE_LUEUR", 0.040, 0.0008, 0.003, (x, y + 0.0553, 0.0015), lueur, P)


def cibles(P, M, D):
    for i, (x, y, a, e_) in enumerate(CIBLES):
        nom = "CIBLE_%d" % (i + 1)
        g = vide(nom + "_G", (x, y, 0), P)
        g.rotation_euler = (0, 0, a)
        g.scale = (e_, 1, 1)
        dc.cible_question(nom, D, g, M["cible"])
        c, s = math.cos(a), math.sin(a)
        col(nom, [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-0.0125 * e_, -0.003), (0.0125 * e_, -0.003), (0.0125 * e_, 0.007), (-0.0125 * e_, 0.007))], P)
    col("CIBLE1_COTES", gf.contour_epais([(-0.1475, 0.664), (-0.100, 0.672)], 0.005), P, 0.045)
    regle("CIBLE1_REGLE", (-0.1475, 0.664), (-0.100, 0.672), 0.030, P, D)


def outils(P, M, D):
    """Le meuble à tiroirs : les outils de Claude (loupe, boulier, sablier...). Devant lui, une trappe ronde : ouverte, elle avale la bille."""
    y = MEUBLE_Y
    col("OUTILS", [(0.2000, y + 0.095), (0.2000, y + 0.028), (0.158, y + 0.028), (0.158, y + 0.046)], P, 0.040)
    dc.fichier("OUTILS_MEUBLE", 0.1585, 0.1995, y + 0.0285, y + 0.064, 0.038, P, D)
    liasse("OUTILS_FEUILLES", [(0.1995, y + 0.093), (0.1995, y + 0.065), (0.159, y + 0.065), (0.159, y + 0.047)], 0.016, P, D, 9, couches=5)
    tx, ty, d = TROU_OUTIL
    vide("TROU_2", (tx, ty, 0), P)
    vide("TROU_2_DIR", (tx + d[0] * 0.05, ty + d[1] * 0.05, 0), P)
    cylindre("TIROIR_CADRE", 0.0188, 0.0004, (tx, ty, 0.0001), D["laiton"], P, segments=40)
    cylindre("TIROIR_FOND", 0.0170, 0.0003, (tx, ty, 0.0004), M["trou"], P, segments=40)
    # le couvercle glisse sous le meuble quand le tiroir est ouvert (animé par les règles)
    g = vide("TIROIR_TRAPPE", (tx, ty, 0.0008), P)
    lot = dc.Lot()
    lot.cyl(0.0175, 0.0175, 0.0007, dc.T(0, 0, 0), D["bois_clair"], seg=40, lisse=False)
    for k in (-1, 0, 1):
        lot.boite((0.0005, 0.031 - abs(k) * 0.006, 0.0002), dc.T(k * 0.0085, 0, 0.0007), D["bois"])
    lot.cyl(0.0034, 0.0034, 0.0006, dc.T(0, -0.0105, 0.0007), D["laiton"], seg=16, lisse=False)
    lot.objet("TIROIR_TRAPPE_BOIS", g)
    vide("TIROIR_TRAPPE_OUVERTE", (tx + 0.002, ty + 0.0365, 0.0008), P)
    # loupe posée contre le meuble
    lot = dc.Lot()
    c = Vector((0.1685, y + 0.050, 0.0475))
    o = dc.T(*c) @ Matrix.Rotation(math.radians(62), 4, "X")
    n0 = len(lot.bm.faces)
    bmesh.ops.create_cone(lot.bm, cap_ends=False, segments=24, radius1=0.0085, radius2=0.0085, depth=0.0022, matrix=o)
    lot.marquer(n0, D["laiton"], True)
    lot.cyl(0.0080, 0.0080, 0.0005, o @ dc.T(0, 0, -0.00025), mat("verre_loupe", (0.75, 0.9, 1.0), rugo=0.02, alpha=0.30, emission=(0.6, 0.8, 1.0), force=0.25), seg=24)
    lot.tube([c + (o.to_3x3() @ Vector((0.0085, 0, 0))), c + (o.to_3x3() @ Vector((0.022, 0, 0)))], 0.0014, D["bois"], seg=8)
    lot.objet("OUTILS_LOUPE", P)


def spinner(P, M, D):
    x, y = SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), D["fer"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    lot = dc.Lot()
    lot.boite((0.036, 0.0015, 0.020), dc.T(0, 0, -0.0105), D["papier"])
    for s in (-1, 1):
        dc.bm_etincelle(lot, 0.0078, D["argile"], ep=0.12, M4=dc.T(0, s * 0.0009, -0.0105))
    lot.objet("SPINNER_PLAQUE", v)


def battes(P, M, D):
    couche = Matrix.Rotation(math.pi / 2, 4, "Y")
    for nom, piv, rot, lg, c in (("BATTE_G", gf.PIVOT_G, math.radians(-28), 0.075, "c_ocre"), ("BATTE_D", gf.PIVOT_D, math.radians(208), 0.075, "c_ocre"), ("BATTE_DH", PIVOT_DH, math.radians(202), 0.046, "c_sarcelle")):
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
        cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), D["laiton"], o, segments=16)
        lot = dc.Lot()
        dc.crayon(lot, dc.T(0.010, 0, 0.0250) @ couche, lg * 0.78, 0.0024, D[c], D)
        lot.objet(nom + "_CRAYON", o)


def relances(P, M, D):
    k = vide("KICKBACK", (KICKBACK_X, 0.090, 0.0), P)
    cylindre("KICKBACK_TIGE", 0.004, 0.03, (0, -0.012, 0.010), M["chrome"], k, segments=16, axe="Y")
    cylindre("KICKBACK_TETE", 0.0095, 0.005, (0, 0.016, 0.0105), D["gomme"], k, segments=24, axe="Y", biseau=0.0015)
    boite("KICKBACK_GUIDE", 0.024, 0.014, 0.02, (KICKBACK_X, 0.098, 0.01), D["fer"], P, biseau=0.002)
    lum = mat("trait_sauge", (0.3, 1.0, 0.5), rugo=0.3, emission=(0.2, 1.0, 0.4), force=2.0)
    tore("REINJECTION_ANNEAU", 0.014, 0.0009, (REINJECTION_X, 0.150, 0.0006), lum, P, seg=32, seg2=6)
    lot = dc.Lot()
    dc.bm_etincelle(lot, 0.0105, lum, ep=0.08, M4=dc.T(REINJECTION_X, 0.150, 0.0006) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    lot.objet("REINJECTION_ETOILE", P)


def plastiques(P, M, D):
    for nom, tri, cel in (("PLASTIQUE_SLING_G", SLING_G, "etincelle"), ("PLASTIQUE_SLING_D", SLING_D, "grue")):
        c = Vector((sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3))
        plaque_art(nom, [tuple(Vector(p) + (Vector(p) - c).normalized() * 0.016) for p in tri], 0.046, 0.049, cel, M, P)
    plaque_art("PLASTIQUE_GUIDE_G", [(-0.298, 0.300), (-0.236, 0.300), (-0.236, 0.392), (-0.262, 0.402), (-0.298, 0.392)], 0.046, 0.049, "plume", M, P)
    plaque_art("PLASTIQUE_GUIDE_D", [(0.218, 0.300), (0.262, 0.300), (0.262, 0.392), (0.240, 0.402), (0.218, 0.392)], 0.046, 0.049, "the", M, P)
    for k, (x, y) in enumerate(((-0.262, 0.300), (0.240, 0.300), (-0.282, 0.395))):
        poteau("PLASTIQUE_ENTRETOISE_%d" % k, (x, y), P, M, h=0.046)
    prisme("PLASTIQUE_COULOIRS", [(-0.138, 1.088), (0.018, 1.088), (0.018, 1.100), (-0.138, 1.100)], 0.036, 0.039, D["laiton"], P, biseau=0.001)
    dc.plume_encrier("PLUME", (-0.270, 0.345, 0.049), 0.5, D, P, e=0.70)
    dc.pile("PILE_PLASTIQUE_G", -0.262, 0.378, 0.049, 2, 0.030, 0.022, 0.3, P, D, graine=2, ep=(0.004, 0.006))
    dc.lampe("LAMPE", (0.246, 0.372, 0.049), math.radians(-105), D, P, e=0.78)
    dc.pile("PILE_PLASTIQUE_D", 0.240, 0.322, 0.049, 3, 0.034, 0.024, -0.2, P, D, graine=6, ep=(0.004, 0.006))


def decor_haut(P, M, D):
    """Coins hors de l'arche : piles de livres, grande grue qui bat des ailes, bougie ; fond peint."""
    h = dc.pile("COIN_PILE_D", 0.243, 1.090, 0, 4, 0.085, 0.062, 0.25, P, D, graine=21, ep=(0.008, 0.011))
    dc.grue("GRUE", (0.243, 1.090, h + 0.011), math.radians(215), 0.082, D, P)
    h = dc.pile("COIN_PILE_G", -0.243, 1.092, 0, 5, 0.085, 0.062, -0.3, P, D, graine=23, ep=(0.008, 0.011))
    dc.theiere("COIN_THEIERE", (-0.243, 1.092, h), 2.4, D, P, e=1.15)
    dc.rangee("COIN_RANGEE_G", [(-0.296, 1.146), (-0.150, 1.146)], P, D, graine=4, h=(0.040, 0.070), prof=0.020, ep=(0.006, 0.013))
    dc.rangee("COIN_RANGEE_D", [(0.150, 1.146), (0.296, 1.146)], P, D, graine=9, h=(0.040, 0.070), prof=0.020, ep=(0.006, 0.013))
    # clapet du lanceur : retient la bille au-dessus des couloirs O-U-I
    ys = gf.CENTRE_ARCHE[1] + math.sqrt((W_PF / 2) ** 2 - 0.022 ** 2)
    clapet = vide("CLAPET", (0.022, ys - 0.002, 0.036), P)
    cylindre("CLAPET_AXE", 0.0016, 0.034, (0, -0.032, 0), M["chrome"], clapet, segments=8, axe="Y")
    objet_bm("CLAPET_PLAQUE", bm_boite(0.0016, 0.026, 0.026, (0, -0.016, -0.0145), biseau=0.0005, segments=1), D["laiton"], clapet)
    a = pc.img(pc.flanc()).crop((560, 120, 2048, 404)).resize((1024, 196), Image.LANCZOS)
    m = mat("fond_claude", rugo=0.4, image=sauver_image("fond_claude", pc.tab(a)), image_emission=True, force=0.35)
    bm = bmesh.new()
    w = W_PF / 2
    f = bm.faces.new([bm.verts.new(p) for p in ((-w, L_PF - 0.0008, 0), (w, L_PF - 0.0008, 0), (w, L_PF - 0.0008, 0.112), (-w, L_PF - 0.0008, 0.112))])
    uv = bm.loops.layers.uv.new("UVMap")
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    objet_bm("FOND_PEINT", bm, m, P)


def decor_caisse(racine, M, D):
    """Sur le fronton : la grande étincelle, des piles de livres, la lampe et un vol de grues."""
    y0, y1, z1 = gf.BB_Y0, gf.CAB_Y1, gf.BB_Z0 + gf.BB_H
    yc = (y0 + y1) / 2
    h = dc.pile("TOPPER_PILE", 0.0, yc, z1, 3, 0.30, 0.20, 0.06, racine, D, graine=31, ep=(0.022, 0.030))
    lot = dc.Lot()
    lot.tour([(0.045, 0.0), (0.045, 0.006), (0.030, 0.012), (0.008, 0.016)], dc.T(0, yc, h), D["laiton"], seg=32)
    lot.tube([(0, yc, h + 0.014), (0, yc, h + 0.060)], 0.006, D["laiton"], seg=12)
    lot.objet("TOPPER_PIED", racine)
    dc.etincelle("TOPPER_ETINCELLE", racine, (0.0, yc - 0.004, h + 0.215), 0.155, D)
    hg = dc.pile("TOPPER_PILE_G", -0.235, yc + 0.01, z1, 4, 0.150, 0.110, 0.5, racine, D, graine=33, ep=(0.018, 0.026))
    dc.grue("TOPPER_GRUE_1", (-0.235, yc, hg + 0.030), math.radians(-60), 0.20, D, racine)
    dc.rangee("TOPPER_RANGEE", [(0.165, yc + 0.02), (0.300, yc + 0.02)], racine, D, graine=35, h=(0.13, 0.20), prof=0.12, z0=z1, ep=(0.016, 0.034))
    dc.grue("TOPPER_GRUE_2", (0.235, yc - 0.01, z1 + 0.235), math.radians(-125), 0.13, D, racine)
    dc.lampe("TOPPER_LAMPE", (0.125, y0 + 0.06, z1), math.radians(170), D, racine, e=3.2)
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        for yy in (gf.CAB_Y0 + 0.10, gf.CAB_Y1 - 0.10):
            boite("FERRURE_%d_%d" % (s + 1, int(yy * 100)), 0.003, 0.045, gf.Z_AVANT - gf.Z_BAS - 0.02, (s * (xo + 0.0012), yy, (gf.Z_AVANT + gf.Z_BAS) / 2 - 0.004), D["laiton"], racine, biseau=0.0008)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
