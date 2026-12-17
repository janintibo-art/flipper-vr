import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import textures_ascension as ta
import plateau_ascension as pa
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, texte, objet_bm, sauver_image,
                             bm_prisme, bm_boite, forme_batte, lier, plan_uv, contour_epais)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "ascension.glb")
PENTE = gf.PENTE
PAS = 6.25
N_ST = 16
L_TOT = 100.0
W = 0.56
W2 = W / 2
X_DIV = 0.212
Y_PORTE = 0.40
Y_POINTE = -0.50
X_CANAL = 0.030
R = gf.RAYON_BILLE
H_SOL = 0.758
PIVOT = (0.088, 0.175)
SLING = [(-0.160, 0.350), (-0.160, 0.268), (-0.098, 0.240)]
BLOC = [(-X_CANAL, 0.100), (-0.108, 0.165), (-0.106, 0.192), (-X_DIV, 0.236)]
ETAPES = ["LE VILLAGE", "LES MOULINS", "LA FORET", "LES DOUVES", "LES REMPARTS", "LA COUR", "LE DONJON", "LE DRAGON"]
COULEURS_ETAPES = [(0.9, 0.55, 0.15), (0.95, 0.8, 0.2), (0.3, 0.85, 0.3), (0.2, 0.6, 1.0), (0.75, 0.75, 0.85),
                   (1.0, 0.35, 0.2), (0.6, 0.35, 1.0), (1.0, 0.15, 0.1)]
BANNIERES = (4, 8, 12)
Y_TROU = 99.30
EAU = (3.00, 3.24)

Y_HAUT = 1.42
ARC_C = 1.14
XR = 0.165
Y_RAMPE = 0.86
Y_GRILLE = 0.835
Z_PISTE = 0.24
SPEC_COL = ("COL_TOMBANTE", "COL_ECU", "COL_RAMPE", "COL_SPINNER", "COL_QUETE")

# Côté de la rampe (-1 gauche, 1 droite, 0 les deux) et mécanisme de chaque étage
ETAGES = {
    0: (-1, "libre"), 1: (1, "tonneaux"),
    2: (-1, "moulin"), 3: (1, "roue"),
    4: (-1, "arbres"), 5: (1, "arbres"),
    6: (-1, "pont"), 7: (1, "pont"),
    8: (-1, "ecus"), 9: (1, "ecus"),
    10: (0, "joute"), 11: (0, "joute"),
    12: (-1, "cachot"), 13: (1, "cachot"),
    14: (-1, "dragon"), 15: (1, "dragon"),
}


def cotes_rampe(s):
    c = ETAGES[s][0]
    return (-1, 1) if c == 0 else (c,)


def arche(n=40, r=W2, yc=ARC_C, a0=0.0, a1=math.pi):
    return [(r * math.cos(a0 + (a1 - a0) * k / n), yc + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def y_arche(x):
    return ARC_C + math.sqrt(max(0.0, W2 * W2 - x * x))


def piste(s, sg):
    xr = sg * X_FIN
    y = yd(s)
    pts = [(xr, y + 1.22, 0.066), (xr, y + 1.30, 0.075), (xr, y + 1.45, 0.13), (sg * 0.30, y + 1.75, Z_PISTE)]
    if s < N_ST - 1:
        yn = yd(s + 1)
        pts += [(sg * 0.305, y + 3.4, Z_PISTE + 0.01), (sg * 0.305, yn - 0.25, Z_PISTE), (sg * 0.27, yn + 0.30, 0.17),
                (sg * 0.246, yn + 0.46, 0.06), (sg * 0.246, yn + 0.38, R + 0.002)]
    else:
        pts += [(sg * 0.305, y + 3.2, Z_PISTE + 0.01), (sg * 0.24, L_TOT - 0.9, Z_PISTE), (sg * 0.08, L_TOT - 0.35, 0.18),
                (0.0, L_TOT - 0.08, 0.13), (0.0, L_TOT + 0.06, 0.10)]
    return pts


AXE = [(0.212, 0.72, 0.0), (0.234, 0.775, 0.004), (0.243, 0.85, 0.012), (0.245, 0.96, 0.030), (0.245, 1.10, 0.052), (0.245, 1.22, 0.064)]
X_FIN = 0.245
ANG = math.atan2(0.454, 1.0)
BOUCHE = (0.204, 0.702)


def axe_bouche(sg):
    return (sg * math.sin(ANG), math.cos(ANG)), (math.cos(ANG), -sg * math.sin(ANG))


def repere(sg, px, py, y0=0.0):
    ax, pe = axe_bouche(sg)
    ox, oy = sg * BOUCHE[0], BOUCHE[1] + y0
    return (ox + px * pe[0] + py * ax[0], oy + px * pe[1] + py * ax[1])


def rampe(s, sg, T):
    e = s // 2
    y = yd(s)
    suf = "_%d_%s" % (s, "G" if sg < 0 else "D")
    plast = [(sg * p[0], y + p[1], p[2]) for p in AXE]
    fil = [plast[-1], (sg * X_FIN, y + 1.29, 0.070)]
    supports = [((sg * 0.245, y + 0.96, 0.030), -sg * 0.028), ((sg * 0.245, y + 1.10, 0.052), -sg * 0.028)]
    gf.construire_rampe(T, M, suf, plast, fil, supports, mat_rampe=M["rampe"], entree=(0.035, -0.0042))
    ax, pe = axe_bouche(sg)
    p0 = (sg * AXE[0][0], AXE[0][1])
    co = (p0[0] + sg * 0.028 * pe[0], p0[1] + sg * 0.028 * pe[1])
    ci = (p0[0] - sg * 0.028 * pe[0], p0[1] - sg * 0.028 * pe[1])
    bloc = [(sg * W2, 0.58), co, (sg * 0.262, 0.775), (sg * 0.270, 0.85), (sg * 0.272, 0.95), (sg * W2, 0.95)]
    if sg > 0:
        bloc = bloc[::-1]
    prisme("PORTE%s_BLOC" % suf, decale(bloc, y), 0.0, 0.034, M["bloc"], T, biseau=0.002)
    col("COL_PORTE%s_BLOC" % suf, decale(bloc, y), T)
    debut = (ci[0] - 0.10 * ax[0], ci[1] - 0.10 * ax[1])
    mur("PORTE%s_ENTONNOIR" % suf, decale([debut, ci], y), 0.010, 0.034, M["bloc_haut"], T)
    cylindre("PORTE%s_BORNE" % suf, 0.007, 0.036, (debut[0], y + debut[1], 0), M["or"], T, segments=12)
    sous = [(sg * 0.218, 0.95), (sg * 0.218, 1.10), (sg * 0.218, y_arche(0.218) + 0.01)]
    col("COL_SOUS_RAMPE%s" % suf, decale(gf.contour_epais(sous, 0.008), y), T, -0.005, 0.02)
    pts = piste(s, sg)
    gf.convertir(gf.courbe("PISTE" + suf, pts, T, M["chrome"], rayon=0.0016, resolution=3))
    for dx in (-0.0085, 0.0085):
        gf.convertir(gf.courbe("PISTE%s_RAIL_%d" % (suf, int(dx * 10000)), [(p[0] + dx, p[1], p[2] - 0.009) for p in pts], T, M["chrome"], rayon=0.0014, resolution=3))
    for k, p in enumerate(pts):
        vide("PISTE%s_%d" % (suf, k), p, T)
    yy = y + 1.9
    yfin = (yd(s + 1) - 0.4) if s < N_ST - 1 else L_TOT - 1.0
    k = 0
    while yy < yfin:
        cylindre("PISTE%s_POTEAU_%d" % (suf, k), 0.0035, Z_PISTE - 0.11, (sg * 0.305, yy, 0.11), M["bois_sombre"], T, segments=6)
        k += 1
        yy += 0.45
    tour = vide("TREUIL%s" % suf, (sg * (X_FIN - 0.02), y + 1.47, 0.0), T)
    cylindre("TREUIL%s_PILIER" % suf, 0.035, 0.075, (0, 0.0, 0), M["pierre"], tour, segments=10)
    cylindre("TREUIL%s_TOIT" % suf, 0.042, 0.045, (0, 0.0, 0.075), M["tuiles"], tour, segments=10, r2=0.0)
    fx, fy = repere(sg, 0.0, -0.10)
    insert("INSERT_RAMPE%s" % suf, fleche(fx, y + fy, 0.022, -sg * ANG), COULEURS_ETAPES[e], T)
    return plast


def cadre(s, sg, T, nom):
    y = yd(s)
    ox, oy = repere(sg, 0.0, 0.0)
    v = vide(nom, (ox, y + oy, 0.0), T)
    v.rotation_euler = (0, 0, -sg * ANG)
    return v


def grille(s, sg, T):
    k = 0 if sg < 0 else 1
    c = cadre(s, sg, T, "PORTE_GRILLE_%d_%d" % (s, k))
    v = vide("MOBILE_GRILLE_%d_%d" % (s, k), (0, 0, 0.0), c)
    lw = 0.056
    bm = bmesh.new()
    for i in range(6):
        bm_ajout_boite(bm, 0.0035, 0.004, 0.05, (-lw / 2 + i * lw / 5, 0, 0.025))
    for z in (0.012, 0.03, 0.046):
        bm_ajout_boite(bm, lw, 0.004, 0.004, (0, 0, z))
    objet_bm("GRILLE_%d_%d_FER" % (s, k), bm, M["fer"], v)
    for dx in (-0.032, 0.032):
        boite("GRILLE_%d_%d_MONTANT_%d" % (s, k, int(dx * 1000)), 0.010, 0.012, 0.075, (dx, 0, 0.0375), M["bloc_haut"], c)
        px, py = repere(sg, dx, 0.0)
        col("COL_GRILLE_MONTANT_%d_%d_%d" % (s, k, int(dx * 1000)), cercle(px, yd(s) + py, 0.007, 8), T)
    boite("GRILLE_%d_%d_LINTEAU" % (s, k), 0.076, 0.014, 0.014, (0, 0, 0.082), M["bloc_haut"], c)


def pont_levis(s, sg, T):
    k = 0 if sg < 0 else 1
    c = cadre(s, sg, T, "PORTE_PONT_%d_%d" % (s, k))
    v = vide("MOBILE_PONT_%d_%d" % (s, k), (0, 0.004, 0.0), c)
    bm = bm_boite(0.056, 0.004, 0.095, (0, 0, 0.0475))
    objet_uv("PONT_%d_%d_TABLIER" % (s, k), bm, M["bois"], v, 0.06)
    for dx in (-0.032, 0.032):
        boite("PONT_%d_%d_TOUR_%d" % (s, k, int(dx * 1000)), 0.012, 0.014, 0.10, (dx, 0.01, 0.05), M["bloc_haut"], c)
        px, py = repere(sg, dx, 0.01)
        col("COL_PONT_TOUR_%d_%d_%d" % (s, k, int(dx * 1000)), cercle(px, yd(s) + py, 0.007, 8), T)
        cylindre("PONT_%d_%d_CHAINE_%d" % (s, k, int(dx * 1000)), 0.0012, 0.10, (dx * 0.8, 0.01, 0.0), M["fer"], c, segments=5)
    eau = [repere(sg, -0.05, -0.105), repere(sg, 0.05, -0.105), repere(sg, 0.05, -0.005), repere(sg, -0.05, -0.005)]
    if sg < 0:
        eau = eau[::-1]
    prisme("EAU_%d_%d" % (s, k), decale(eau, yd(s)), -0.0004, 0.0006, M["eau"], T, lisse=None)
    cible_simple(s, "TREUIL", -sg * 0.06, 1.12, T, M["toile_bleue"], 0.0)


def cible_simple(s, nom, x, y_rel, T, m, rot):
    y = yd(s) + y_rel
    cle = "%s_%d" % (nom, s)
    c, si = math.cos(rot), math.sin(rot)
    pts = [(-0.022, -0.004), (0.022, -0.004), (0.022, 0.004), (-0.022, 0.004)]
    pts = [(x + px * c - py * si, y + px * si + py * c) for px, py in pts]
    prisme(cle + "_FACE", pts, 0.0, 0.032, m, T, biseau=0.0015)
    col("COL_ECU_%s" % cle, pts, T, -0.005, 0.05)
    insert("INSERT_ECU_%s" % cle, cercle(x - 0.03 * si, y - 0.03 * c, 0.010, 12), (1.0, 0.85, 0.25), T)


def ecus(s, sg, T):
    o = -sg
    for k, (x, yy) in enumerate(((o * 0.02, 1.07), (o * 0.09, 1.10), (o * 0.16, 1.09))):
        rot = math.atan2(-0.0, 1.0) + o * (0.15 * k - 0.05)
        cle = "ECU_%d_%d" % (s, k)
        y = yd(s) + yy
        c, si = math.cos(rot), math.sin(rot)
        pts = [(-0.022, -0.004), (0.022, -0.004), (0.022, 0.004), (-0.022, 0.004)]
        pts = [(x + px * c - py * si, y + px * si + py * c) for px, py in pts]
        bl = [(px * 0.024, py * 0.024) for px, py in [(-0.9, 0.8), (0.9, 0.8), (0.9, 0.0), (0.5, -0.7), (0.0, -1.0), (-0.5, -0.7), (-0.9, 0.0)]]
        v = vide(cle, (x, y - 0.006, 0.02), T)
        v.rotation_euler = (math.pi / 2, 0, rot)
        prisme(cle + "_BOUCLIER", bl, -0.002, 0.002, M["etape_%d" % (s // 2)], v, biseau=0.0008)
        prisme(cle + "_PIED", pts, 0.0, 0.006, M["noir_mat"], T)
        col("COL_ECU_%d_%d" % (s, k), pts, T, -0.005, 0.05)
        insert("INSERT_ECU_%d_%d" % (s, k), cercle(x, y - 0.035, 0.010, 12), (1.0, 0.85, 0.25), T)


def tonneaux(s, sg, T):
    o = -sg
    for k, (x, yy) in enumerate(((o * 0.03, 1.02), (o * 0.09, 1.045), (o * 0.15, 1.02))):
        y = yd(s) + yy
        nom = "TOMBANTE_%d_%d" % (s, k)
        v = vide(nom, (x, y, 0.0), T)
        cylindre(nom + "_FUT", 0.019, 0.036, (0, 0, 0), M["bois_clair"], v, segments=14)
        for z in (0.006, 0.030):
            tore(nom + "_CERCLE_%d" % int(z * 1000), 0.0195, 0.0016, (0, 0, z), M["fer"], v, seg=14, seg2=4)
        col("COL_" + nom, cercle(x, y, 0.020, 12), T, -0.005, 0.05)
        insert("INSERT_TONNEAU_%d_%d" % (s, k), cercle(x, y - 0.045, 0.009, 10), (1.0, 0.6, 0.15), T)


def moulin_rampe(s, sg, T):
    x, y = repere(sg, -sg * 0.058, -0.075)
    y += yd(s)
    v = vide("MOBILE_MOULIN_%d_0" % s, (x, y, 0), T)
    cylindre("MOULIN_%d_MOYEU" % s, 0.014, 0.040, (0, 0, 0.0), M["bois_sombre"], v, segments=12)
    for kk in range(2):
        a = kk * math.pi
        lp = 0.052
        bm = bm_boite(lp, 0.014, 0.026, (lp / 2 + 0.010, 0, 0.015))
        for vv in bm.verts:
            vv.co = Matrix.Rotation(a, 3, "Z") @ vv.co
        objet_uv("MOULIN_%d_PALE_%d" % (s, kk), bm, M["bois"], v, 0.1)
    cylindre("MOULIN_%d_CAPOT" % s, 0.016, 0.012, (0, 0, 0.040), M["toile_rouge"], v, segments=12, r2=0.006)
    col("COL_MOULIN_AXE_%d" % s, cercle(x, y, 0.015, 10), T)


def roue(s, sg, T):
    o = -sg
    x = o * 0.20
    y = yd(s)
    for dx in (-0.032, 0.032):
        mur("ALLEE_%d_%d" % (s, int(dx * 1000)), [(x + dx, y + 0.86), (x + dx, y + 1.06)], 0.008, 0.034, M["bloc_haut"], T)
        cylindre("ALLEE_%d_%d_BOUT" % (s, int(dx * 1000)), 0.006, 0.036, (x + dx, y + 0.86, 0), M["or"], T, segments=10)
    v = vide("SPINNER_ASC_%d" % s, (x, y + 0.96, 0.034), T)
    bm = bm_boite(0.052, 0.003, 0.026, (0, 0, -0.014))
    objet_uv("SPINNER_ASC_%d_PALE" % s, bm, M["bois"], v, 0.05)
    cylindre("SPINNER_ASC_%d_AXE" % s, 0.002, 0.058, (-0.029, 0, 0), M["chrome"], v, segments=6, axe="X")
    insert("INSERT_ROUE_%d" % s, fleche(x, y + 0.80, 0.016), (0.95, 0.8, 0.2), T)


def cachot(s, sg, T):
    o = -sg
    x, y = o * 0.13, yd(s) + 1.06
    vide("CACHOT_%d" % s, (x, y, 0), T)
    cylindre("CACHOT_%d_FOND" % s, 0.020, 0.0006, (x, y, -0.0001), M["trou"], T, segments=32)
    tore("CACHOT_%d_BAGUE" % s, 0.021, 0.002, (x, y, 0.0008), M["fer"], T)
    arc = [(x + 0.03 * math.cos(a), y + 0.03 * math.sin(a)) for a in [math.radians(d) for d in range(20, 161, 14)]]
    mur("CACHOT_%d_MURET" % s, arc, 0.006, 0.028, M["bloc_haut"], T)
    for i in range(4):
        cylindre("CACHOT_%d_BARREAU_%d" % (s, i), 0.0016, 0.03, (x - 0.015 + i * 0.01, y + 0.028, 0.0), M["fer"], T, segments=5)
    insert("INSERT_CACHOT_%d" % s, fleche(x, y - 0.075, 0.016), (0.7, 0.4, 1.0), T)


def dragon(s, T):
    y = yd(s) + 1.07
    v = vide("MOBILE_DRAGON_%d_0" % s, (0.0, y, 0.0), T)
    bm = bm_boite(0.075, 0.05, 0.04, (0, 0, 0.02), biseau=0.007)
    objet_bm("DRAGON_%d_TETE" % s, bm, M["dragon"], v, lisse=40)
    bm = bm_boite(0.05, 0.035, 0.018, (0, -0.035, 0.011), biseau=0.005)
    objet_bm("DRAGON_%d_MACHOIRE" % s, bm, M["dragon"], v, lisse=40)
    for sg in (-1, 1):
        cylindre("DRAGON_%d_CORNE_%d" % (s, sg), 0.006, 0.04, (sg * 0.028, 0.016, 0.034), M["bloc_haut"], v, segments=8, r2=0.0)
        sphere("DRAGON_%d_OEIL_%d" % (s, sg), 0.006, (sg * 0.021, -0.022, 0.03), M["oeil"], v, seg=10, anneaux=6)
    for k in range(5 if s == 15 else 3):
        insert("INSERT_DRAGON_%d_%d" % (s, k), cercle(-0.04 * ((5 if s == 15 else 3) - 1) / 2 + k * 0.04, yd(s) + 0.92, 0.010, 10), (1.0, 0.2, 0.1), T)


def station(s, T):
    y = yd(s)
    e = s // 2
    sg_r, meca = ETAGES[s]
    gauche = [(-X_CANAL, -0.03), (-X_CANAL, 0.100)] + BLOC[1:] + [(-W2, 0.264), (-W2, -0.03)]
    droite = [(-p[0], p[1]) for p in gauche]
    if s == 0:
        droite = [(X_CANAL, -0.03), (X_DIV, -0.03), (X_DIV, 0.236)] + [(-p[0], p[1]) for p in reversed(BLOC)]
    for nom, pts in (("BLOC_G_%d" % s, gauche), ("BLOC_D_%d" % s, droite)):
        pts = decale(pts, y)
        prisme(nom, pts, 0.0, 0.034, M["bloc"], T, biseau=0.002)
        col("COL_" + nom, pts, T)
    if s > 0:
        col("COL_FOND_%d" % s, [(-W2, y - 0.06), (W2, y - 0.06), (W2, y - 0.03), (-W2, y - 0.03)], T, -0.005, 0.12)
    for sg, cote in ((-1, "G"), (1, "D")):
        if True:
            y_bas = 0.226 if (s == 0 and cote == "D") else 0.305
            mur("DIV_%s_%d" % (cote, s), [(sg * (X_DIV - 0.0055), y + y_bas), (sg * (X_DIV - 0.0055), y + Y_PORTE)], 0.008, 0.034, M["bloc_haut"], T)
        cylindre("DIV_%s_%d_POTEAU" % (cote, s), 0.004, 0.036, (sg * (X_DIV - 0.004), y + Y_PORTE, 0), M["or"], T, segments=12)
        insert("INSERT_COULOIR_%d_%s" % (s, cote), fleche(sg * (X_DIV + W2) / 2, y + 0.33, 0.016, math.pi), COULEURS_ETAPES[e], T)
    arc = arche(r=W2 + 0.007)
    mur("ARCHE_%d" % s, decale(arc, y), 0.014, 0.034, M["bloc_haut"], T)
    for sg in (-1, 1):
        cote_pts = sorted([p for p in arc if p[0] * sg > 0.001], key=lambda p: -abs(p[0]))
        coin = cote_pts + [(0.0, Y_HAUT + 0.03), (sg * W2, Y_HAUT + 0.03)]
        prisme("COIN_HAUT_%d_%d" % (s, sg), decale(coin, y), 0.0, 0.03, M["bloc"], T, lisse=None)
    for sg, cote in ((-1, "G"), (1, "D")):
        tri = SLING if sg < 0 else miroir(SLING)
        gf.construire_sling("SLING_%s_%d" % (cote, s), decale(tri, y), M["toile_rouge"] if cote == "G" else M["toile_bleue"], T, M)
        batte("BATTE_%s_%d" % (cote, s), (sg * PIVOT[0], y + PIVOT[1]), math.radians(-28) if sg < 0 else math.radians(180 + 28), T)
    texte("NUMERO_%d" % s, "%d" % (s + 1), 0.04, (0, y + 0.47, 0.0003), M["etape_%d" % e], T)
    prisme("BLASON_%d" % s, [(px * 0.04, y + 0.475 + py * 0.04) for px, py in
                              [(-0.8, 0.75), (0.8, 0.75), (0.8, 0.0), (0.45, -0.6), (0.0, -0.95), (-0.45, -0.6), (-0.8, 0.0)]],
           -0.0005, 0.0002, M["bloc_haut"], T, lisse=None)
    texte("NOM_ETAPE_%d" % s, ETAPES[e], 0.026, (0, y + 0.40, 0.0003), M["blanc_texte"], T, espacement=1.1)
    for k in range(6):
        insert("INSERT_OBJ_%d_%d" % (s, k), cercle(-0.0625 + k * 0.025, y + 0.56, 0.008, 10), COULEURS_ETAPES[e], T)
    for sgr in cotes_rampe(s):
        rampe(s, sgr, T)
        if meca == "pont":
            pont_levis(s, sgr, T)
        elif meca not in ("libre", "moulin", "joute"):
            grille(s, sgr, T)
    if meca == "tonneaux":
        tonneaux(s, sg_r, T)
        bumper(-sg_r * 0.17, y + 0.78, M["bumper_%d" % e], T)
    elif meca == "libre":
        bumper(0.10, y + 1.02, M["bumper_%d" % e], T)
        bumper(0.03, y + 0.84, M["bumper_%d" % e], T)
    elif meca == "moulin":
        moulin_rampe(s, sg_r, T)
        bumper(-sg_r * 0.12, y + 1.04, M["bumper_%d" % e], T)
        bumper(-sg_r * 0.04, y + 0.88, M["bumper_%d" % e], T)
    elif meca == "roue":
        roue(s, sg_r, T)
        moulin_rampe(s, sg_r, T)
        bumper(-sg_r * 0.07, y + 1.05, M["bumper_%d" % e], T)
    elif meca == "arbres":
        o = -sg_r
        for (x, yy) in ((o * 0.05, 1.04), (o * 0.15, 1.10), (o * 0.12, 0.90)):
            bumper(x, y + yy, M["bumper_%d" % e], T)
        for k, (x, yy) in enumerate(((o * 0.24, 0.80), (o * 0.235, 0.98), (o * 0.15, 1.24))):
            nom = "ARBRE_%d_%d" % (s, k)
            cylindre(nom + "_TRONC", 0.008, 0.03, (x, y + yy, 0), M["tronc"], T, segments=8)
            cylindre(nom + "_CIME", 0.022, 0.05, (x, y + yy, 0.022), M["feuillage" if k % 2 else "feuillage_clair"], T, segments=7, r2=0.0)
            col("COL_" + nom, cercle(x, y + yy, 0.009, 8), T)
    elif meca == "pont":
        bumper(sg_r * 0.02, y + 1.12, M["bumper_%d" % e], T)
        bumper(-sg_r * 0.16, y + 0.92, M["bumper_%d" % e], T)
    elif meca == "ecus":
        ecus(s, sg_r, T)
        bumper(-sg_r * 0.14, y + 0.80, M["bumper_%d" % e], T)
        if s == 9:
            fleau_centre(s, T)
    elif meca == "joute":
        bumper(0.0, y + 1.05, M["bumper_%d" % e], T)
        bumper(-0.06, y + 0.86, M["bumper_%d" % e], T)
        bumper(0.06, y + 0.86, M["bumper_%d" % e], T)
    elif meca == "cachot":
        cachot(s, sg_r, T)
        bumper(-sg_r * 0.02, y + 0.86, M["bumper_%d" % e], T)
        bumper(-sg_r * 0.20, y + 0.86, M["bumper_%d" % e], T)
    elif meca == "dragon":
        dragon(s, T)
        bumper(-sg_r * 0.17, y + 0.84, M["bumper_%d" % e], T)
    milieu(s, sg_r, T)
    if s != 9:
        allees(s, T)
    for sgr in cotes_rampe(s):
        x0, y0 = -sgr * 0.05, 0.25
        x1, y1 = repere(sgr, 0.0, -0.03)
        ang = math.atan2(x1 - x0, y1 - y0)
        for k, t in enumerate((0.42, 0.56, 0.70)):
            insert("INSERT_VISEE_%d_%s_%d" % (s, "G" if sgr < 0 else "D", k),
                   fleche(x0 + (x1 - x0) * t, y + y0 + (y1 - y0) * t, 0.014, -ang), COULEURS_ETAPES[e], T)
    if s in BANNIERES:
        for sg in (-1, 1):
            b = vide("BANNIERE_%d_%s" % (s, "G" if sg < 0 else "D"), (sg * (W2 + 0.03), y + 0.45, 0.10), T)
            cylindre("BANNIERE_%d_%d_MAT" % (s, sg), 0.004, 0.32, (0, 0, 0), M["bois_sombre"], b, segments=8)
            boite("BANNIERE_%d_%d_TOILE" % (s, sg), 0.003, 0.12, 0.16, (0, 0, 0.22), M["etape_%d" % e], b)
        insert("INSERT_BANNIERE_%d" % s, cercle(0, y + 0.63, 0.022, 6), (1.0, 0.85, 0.2), T)


Y_PUITS = 0.715
Y_QUETE = (0.605, 0.670, 0.735)


def milieu(s, sg_r, T):
    y = yd(s)
    e = s // 2
    vide("PUITS_%d" % s, (0.0, y + Y_PUITS, 0), T)
    cylindre("PUITS_%d_FOND" % s, 0.020, 0.0006, (0.0, y + Y_PUITS, -0.0001), M["trou"], T, segments=32)
    tore("PUITS_%d_BAGUE" % s, 0.021, 0.002, (0.0, y + Y_PUITS, 0.0008), M["or"], T)
    for k in range(8):
        a = math.pi / 2 + k * math.tau / 8
        insert("INSERT_PUITS_%d_%d" % (s, k), cercle(0.042 * math.cos(a), y + Y_PUITS + 0.042 * math.sin(a), 0.0065, 10), (1.0, 0.8, 0.3), T)
    if sg_r == 0:
        return
    o = -sg_r
    xf = o * W2
    plaque = [(xf, y + 0.575), (xf - o * 0.004, y + 0.575), (xf - o * 0.004, y + 0.765), (xf, y + 0.765)]
    prisme("QUETE_%d_FOND" % s, plaque, 0.0, 0.034, M["bloc_haut"], T, lisse=None)
    col("COL_QUETE_FOND_%d" % s, plaque, T)
    for k, yy in enumerate(Y_QUETE):
        pts = [(xf - o * 0.003, y + yy - 0.022), (xf - o * 0.012, y + yy - 0.022), (xf - o * 0.012, y + yy + 0.022), (xf - o * 0.003, y + yy + 0.022)]
        prisme("QUETE_%d_%d" % (s, k), pts, 0.0, 0.032, M["etape_%d" % e], T, biseau=0.0012)
        col("COL_QUETE_%d_%d" % (s, k), pts, T, -0.005, 0.05)
        insert("INSERT_QUETE_%d_%d" % (s, k), fleche(o * (W2 - 0.045), y + yy, 0.013, -o * math.pi / 2), (1.0, 0.85, 0.25), T)


def allees(s, T):
    y = yd(s)
    e = s // 2
    for k, x in enumerate((-0.075, -0.025, 0.025, 0.075)):
        mur("ALLEE_HAUT_%d_%d" % (s, k), [(x, y + 1.17), (x, y + 1.27)], 0.006, 0.030, M["bloc_haut"], T)
        cylindre("ALLEE_HAUT_%d_%d_BOUT" % (s, k), 0.005, 0.032, (x, y + 1.17, 0), M["or"], T, segments=10)
    for k, x in enumerate((-0.05, 0.0, 0.05)):
        insert("INSERT_ALLEE_%d_%d" % (s, k), cercle(x, y + 1.215, 0.009, 12), COULEURS_ETAPES[e], T)
        prisme("ALLEE_%d_%d_BLASON" % (s, k), [(x + px * 0.012, y + 1.245 + py * 0.012) for px, py in
                                               [(-0.8, 0.75), (0.8, 0.75), (0.8, 0.0), (0.45, -0.6), (0.0, -0.95), (-0.45, -0.6), (-0.8, 0.0)]],
               -0.0004, 0.0003, M["or"], T, lisse=None)


def fleau_centre(s, T):
    y = yd(s) + 1.27
    v = vide("MOBILE_FLEAU_%d_0" % s, (0.0, y, 0.0), T)
    cylindre("FLEAU_%d_PIVOT" % s, 0.014, 0.05, (0, 0, 0), M["fer"], v, segments=12)
    bm = bm_boite(0.016, 0.12, 0.018, (0, -0.065, 0.014))
    objet_uv("FLEAU_%d_BRAS" % s, bm, M["bois_sombre"], v, 0.05)
    sphere("FLEAU_%d_MASSE" % s, 0.018, (0, -0.13, 0.02), M["fer"], v, seg=12, anneaux=8)
    col("COL_FLEAU_PIVOT_%d" % s, cercle(0.0, y, 0.015, 10), T)


MAT_COL = None
M = {}
compteur_bumper = [0]


def yd(s):
    return s * PAS


def monde(x, y, z):
    return gf.ORIGINE_PF + Matrix.Rotation(PENTE, 3, "X") @ Vector((x, y, z))


def miroir(pts):
    return [(-p[0], p[1]) for p in pts]


def decale(pts, dy):
    return [(p[0], p[1] + dy) for p in pts]


def col(nom, pts, parent, z0=-0.005, z1=0.10):
    return prisme(nom, pts, z0, z1, MAT_COL, parent, lisse=None)


def col_plaque(nom, x0, x1, y0, y1, z0, z1, parent, pas=0.5):
    bm = bmesh.new()
    n = max(1, int(math.ceil((y1 - y0) / pas)))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    haut_g = [bm.verts.new((x0, yy, z1)) for yy in ys]
    haut_d = [bm.verts.new((x1, yy, z1)) for yy in ys]
    bas_g = [bm.verts.new((x0, yy, z0)) for yy in ys]
    bas_d = [bm.verts.new((x1, yy, z0)) for yy in ys]
    for k in range(n):
        bm.faces.new((haut_g[k], haut_d[k], haut_d[k + 1], haut_g[k + 1]))
        bm.faces.new((bas_g[k + 1], bas_d[k + 1], bas_d[k], bas_g[k]))
        bm.faces.new((bas_g[k], bas_g[k + 1], haut_g[k + 1], haut_g[k]))
        bm.faces.new((bas_d[k + 1], bas_d[k], haut_d[k], haut_d[k + 1]))
    bm.faces.new((bas_g[0], bas_d[0], haut_d[0], haut_g[0]))
    bm.faces.new((bas_d[-1], bas_g[-1], haut_g[-1], haut_d[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm, MAT_COL, parent)


def bm_ajout_boite(bm, sx, sy, sz, c, rotz=0.0):
    g = bmesh.ops.create_cube(bm, size=1.0)
    rot = Matrix.Rotation(rotz, 3, "Z")
    for v in g["verts"]:
        v.co = rot @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + Vector(c)


def bm_ajout_cylindre(bm, r, h, c, segments=12, r2=None):
    g = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
    for v in g["verts"]:
        v.co += Vector((c[0], c[1], c[2] + h / 2))


def uv_boite(bm, echelle):
    bm.normal_update()
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 0:
                u, v = co.y, co.z
            elif ax == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            l[uv].uv = (u / echelle, v / echelle)


def objet_uv(nom, bm, m, parent, echelle, loc=None):
    uv_boite(bm, echelle)
    return objet_bm(nom, bm, m, parent, lisse=30, loc=loc)


def materiaux():
    global MAT_COL
    MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.MAT_COL = MAT_COL
    for i, f in enumerate(ta.SOLS):
        M["sol_%d" % i] = mat("sol_etape_%d" % i, rugo=0.5, coat=0.12, image=sauver_image("asc_sol_%d" % i, pa.peindre(i, f(), COULEURS_ETAPES[i])))
    M["pierre"] = mat("pierre_mur", rugo=0.85, image=sauver_image("asc_pierre", ta.mur_pierre()))
    M["herbe"] = mat("herbe", rugo=0.95, image=sauver_image("asc_herbe", ta.herbe()))
    M["tuiles"] = mat("tuiles", rugo=0.7, image=sauver_image("asc_tuiles", ta.tuiles()))
    M["bois"] = mat("bois_planches", rugo=0.7, image=sauver_image("asc_bois", ta.bois()))
    M["paves"] = mat("paves_chemin", rugo=0.8, image=sauver_image("asc_paves", ta.paves()))
    M.update({
        "bloc": mat("pierre_taillee", (0.30, 0.27, 0.23), rugo=0.6),
        "bloc_haut": mat("pierre_claire", (0.52, 0.48, 0.40), rugo=0.5),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.75, 0.75, 0.78), metal=1.0, rugo=0.28),
        "fer": mat("fer_forge", (0.06, 0.06, 0.065), metal=0.8, rugo=0.45),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.022), metal=0.7, rugo=0.42),
        "caoutchouc": mat("caoutchouc_blanc", (0.85, 0.85, 0.82), rugo=0.75),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.85, 0.86), rugo=0.25),
        "batte": mat("batte_ivoire", (0.95, 0.90, 0.78), rugo=0.22),
        "bois_sombre": mat("bois_sombre", (0.09, 0.05, 0.025), rugo=0.6),
        "bois_clair": mat("bois_clair", (0.28, 0.16, 0.07), rugo=0.6),
        "or": mat("dorure", (1.0, 0.72, 0.3), metal=1.0, rugo=0.2, emission=(1.0, 0.6, 0.2), force=0.3),
        "blanc_texte": mat("texte_blanc", (0.95, 0.92, 0.85), rugo=0.3, emission=(1.0, 0.95, 0.85), force=0.5),
        "flamme": mat("flamme", (1.0, 0.55, 0.1), emission=(1.0, 0.45, 0.08), force=6.0),
        "eau": mat("eau_douves", (0.03, 0.12, 0.16), rugo=0.04, emission=(0.02, 0.1, 0.14), force=0.6, coat=1.0),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "bumper_corps": mat("bumper_pierre", (0.45, 0.42, 0.38), rugo=0.5),
        "crepi": mat("crepi_blanc", (0.62, 0.58, 0.50), rugo=0.9),
        "toile_rouge": mat("toile_rouge", (0.55, 0.04, 0.04), rugo=0.8),
        "toile_bleue": mat("toile_bleue", (0.04, 0.10, 0.45), rugo=0.8),
        "toile_or": mat("toile_or", (0.75, 0.55, 0.10), rugo=0.7),
        "feuillage": mat("feuillage", (0.04, 0.12, 0.03), rugo=0.9),
        "feuillage_clair": mat("feuillage_clair", (0.10, 0.22, 0.04), rugo=0.9),
        "tronc": mat("tronc", (0.10, 0.06, 0.03), rugo=0.9),
        "neige": mat("neige", (0.8, 0.82, 0.88), rugo=0.6),
        "roche": mat("roche_montagne", (0.06, 0.07, 0.06), rugo=0.9),
        "dragon": mat("ecailles_dragon", (0.22, 0.02, 0.02), metal=0.3, rugo=0.35),
        "oeil": mat("oeil_dragon", (1.0, 0.8, 0.1), emission=(1.0, 0.7, 0.05), force=5.0),
        "pommeau": mat("pommeau_lanceur", (0.6, 0.05, 0.03), rugo=0.15),
        "rampe": mat("rampe_bois_vernis", (0.30, 0.16, 0.06), rugo=0.35, coat=0.4),
        "ecran": mat("ECRAN_dmd", (0.02, 0.01, 0.0), rugo=0.2, emission=(0.2, 0.08, 0.0), force=1.0),
    })
    for i, c in enumerate(COULEURS_ETAPES):
        M["etape_%d" % i] = mat("blason_%d" % i, c, rugo=0.3, emission=c, force=0.25)
        M["bumper_%d" % i] = mat("bumper_chapeau_%d" % i, c, rugo=0.12, alpha=0.93, emission=c, force=4.0)


def insert(nom, pts, couleur, parent):
    m = mat("insert_" + nom.lower(), couleur, rugo=0.08, emission=couleur, force=4.0)
    return prisme(nom, pts, -0.001, 0.0004, m, parent, lisse=None)


def fleche(x, y, s, rot=0.0):
    pts = [(0, 1.0), (0.75, 0.1), (0.32, 0.1), (0.32, -1.0), (-0.32, -1.0), (-0.32, 0.1), (-0.75, 0.1)]
    c, si = math.cos(rot), math.sin(rot)
    return [(x + s * (px * c - py * si), y + s * (px * si + py * c)) for px, py in pts]


def cercle(x, y, r, n=24):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sol(T, s, y0, y1):
    ym = min(y1, yd(s) + Y_HAUT + 0.03)
    for nom, ya, yb, m in (("PLATEAU_%d" % s, y0, ym, M["sol_%d" % (s // 2)]), ("CHEMIN_%d" % s, ym, y1, M["paves"])):
        if yb - ya < 0.01:
            continue
        bm = bmesh.new()
        vs = [bm.verts.new((-W2, ya, 0)), bm.verts.new((W2, ya, 0)), bm.verts.new((W2, yb, 0)), bm.verts.new((-W2, yb, 0))]
        f = bm.faces.new(vs)
        uv = bm.loops.layers.uv.new("UVMap")
        for l in f.loops:
            if nom.startswith("PLATEAU"):
                l[uv].uv = ((l.vert.co.x + W2) / W, (l.vert.co.y - yd(s) - pa.Y0) / (pa.Y1 - pa.Y0))
            else:
                l[uv].uv = ((l.vert.co.x + W2) / W, l.vert.co.y / W)
        objet_bm(nom, bm, m, T)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, y1 - y0, H_SOL, (0, (y0 + y1) / 2, -H_SOL / 2 - 0.002))
    objet_uv("CAUSSEE_%d" % s, bm, M["pierre"], T, 0.9)
    remparts(T, s, y0, y1)


def remparts(T, s, y0, y1):
    bm = bmesh.new()
    for sg in (-1, 1):
        bm_ajout_boite(bm, 0.05, y1 - y0, 0.075, (sg * (W2 + 0.025), (y0 + y1) / 2, 0.0375))
        n = int((y1 - y0) / 0.15)
        for k in range(n):
            y = y0 + (k + 0.5) * (y1 - y0) / n
            bm_ajout_boite(bm, 0.05, 0.075, 0.035, (sg * (W2 + 0.025), y, 0.0925))
    objet_uv("REMPART_%d" % s, bm, M["pierre"], T, 0.35)
    bm = bmesh.new()
    for sg in (-1, 1):
        bm_ajout_boite(bm, 0.004, y1 - y0, 0.004, (sg * (W2 - 0.002), (y0 + y1) / 2, 0.012))
    objet_bm("RAIL_%d" % s, bm, M["chrome_satin"], T)
    for k, y in enumerate((y0 + 0.9, (y0 + y1) / 2 + 0.6, y1 - 1.0)):
        for sg, cote in ((-1, "G"), (1, "D")):
            torche("TORCHE_%d_%d_%s" % (s, k, cote), sg * (W2 + 0.025), y, T)


def torche(nom, x, y, T):
    cylindre(nom + "_MANCHE", 0.006, 0.07, (x, y, 0.11), M["bois_sombre"], T, segments=8)
    cylindre(nom + "_COUPE", 0.012, 0.018, (x, y, 0.175), M["fer"], T, segments=10, r2=0.016)
    sphere(nom + "_FLAMME", 0.012, (x, y, 0.198), M["flamme"], T, seg=10, anneaux=6, echelle_z=1.8)


def batte(nom, pivot, rot, T):
    bm = bm_prisme(forme_batte(r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
    bm2 = bm_prisme(forme_batte(), 0.0085, 0.0165, biseau=0.002)
    me_tmp = bpy.data.meshes.new("tmp")
    bm2.to_mesh(me_tmp)
    bm2.free()
    n0 = len(bm.faces)
    bm.from_mesh(me_tmp)
    bpy.data.meshes.remove(me_tmp)
    bm.faces.ensure_lookup_table()
    for k, f in enumerate(bm.faces):
        f.material_index = 0 if k < n0 else 1
    o = objet_bm(nom, bm, [M["batte"], M["caoutchouc_noir"]], T, lisse=35, loc=(pivot[0], pivot[1], 0.0), rot=(0, 0, rot))
    cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), M["or"], o, segments=16)
    return o


def bumper(x, y, m_chapeau, T):
    compteur_bumper[0] += 1
    i = compteur_bumper[0]
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), T)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["noir_mat"], T, segments=24)
    cylindre(nom + "_CORPS", 0.025, 0.032, (x, y, 0.004), M["bumper_corps"], T, segments=10)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.012), M["or"], T, seg=24, seg2=6)
    cylindre(nom + "_CHAPEAU", 0.033, 0.012, (x, y, 0.036), m_chapeau, T, segments=8, r2=0.026)
    sphere(nom + "_POINTE", 0.007, (x, y, 0.050), M["chrome"], T, seg=10, anneaux=6)


def sommet(T):
    yh = L_TOT
    col("COL_BORDS_HAUT", [(-W2 - 0.03, yh), (W2 + 0.03, yh), (W2 + 0.03, yh + 0.03), (-W2 - 0.03, yh + 0.03)], T, -0.005, 0.12)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, 0.05, 0.075, (0, yh + 0.025, 0.0375))
    for k in range(5):
        bm_ajout_boite(bm, 0.07, 0.05, 0.035, (-0.26 + k * 0.13, yh + 0.025, 0.0925))
    vide("TRONE_ARRIVEE", (0, yh + 0.06, 0.10), T)
    objet_uv("REMPART_HAUT", bm, M["pierre"], T, 0.35)
    insert("INSERT_COURONNE", [(-0.05, L_TOT - 0.43), (-0.05, L_TOT - 0.39), (-0.025, L_TOT - 0.41), (0.0, L_TOT - 0.385),
                               (0.025, L_TOT - 0.41), (0.05, L_TOT - 0.39), (0.05, L_TOT - 0.43)], (1.0, 0.8, 0.15), T)
    texte("TEXTE_TRONE", "LE TRONE", 0.028, (0, L_TOT - 0.50, 0.0003), M["or"], T, espacement=1.15)
    v = vide("TRONE", (0, yh + 0.08, 0.0), T)
    boite("TRONE_ASSISE", 0.16, 0.10, 0.06, (0, 0, 0.03), M["toile_rouge"], v, biseau=0.006)
    boite("TRONE_DOSSIER", 0.18, 0.025, 0.24, (0, 0.05, 0.12), M["or"], v, biseau=0.006)
    for sg in (-1, 1):
        cylindre("TRONE_POMMEAU_%d" % sg, 0.012, 0.03, (sg * 0.09, 0.05, 0.24), M["or"], v, segments=10, r2=0.0)


def depart(T):
    x_l = (X_DIV + 0.004 + W2) / 2
    gf.X_LANCEUR = X_DIV + 0.004
    gf.W_PF = W
    vide("REPERE_LANCEUR", (X_DIV + 0.004, 0, 0), T)
    col("COL_FOND", [(-W2, -0.06), (W2, -0.06), (W2, -0.03), (-W2, -0.03)], T, -0.005, 0.12)
    col("COL_BUTEE", [(X_DIV + 0.004, 0.080), (W2, 0.080), (W2, 0.095), (X_DIV + 0.004, 0.095)], T, -0.005, 0.05)
    vide("DEPART_BILLE", (x_l + 0.002, 0.095 + R + 0.002, R + 0.001), T)
    gf.construire_lanceur(T, M)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, 0.06, H_SOL, (0, -0.06, -H_SOL / 2 - 0.002))
    objet_uv("CAUSSEE_FACE", bm, M["pierre"], T, 0.9)
    texte("TEXTE_TITRE", "LA CITADELLE", 0.032, (-0.02, 0.0, 0.0003), M["or"], T, espacement=1.15)
    texte("TEXTE_SOUS_TITRE", "100 M JUSQU'AU TRONE", 0.012, (-0.02, 0.040, 0.0003), M["blanc_texte"], T)


def suiveur(racine):
    s = vide("SUIVEUR", (0, 0, 0), racine)
    c = Vector((-0.60, -0.50, 1.32))
    p = vide("PANNEAU", tuple(c), s)
    p.rotation_euler = (math.radians(78), 0, math.radians(-38))
    ew, eh = 0.36, 0.09
    boite("PANNEAU_CADRE", ew + 0.05, 0.03, eh + 0.05, (0, 0.016, 0), M["bois_sombre"], p, biseau=0.006)
    bm = bmesh.new()
    vs = [bm.verts.new((-ew / 2, 0, -eh / 2)), bm.verts.new((ew / 2, 0, -eh / 2)), bm.verts.new((ew / 2, 0, eh / 2)), bm.verts.new((-ew / 2, 0, eh / 2))]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + ew / 2) / ew, (l.vert.co.z + eh / 2) / eh)
    objet_bm("ECRAN", bm, M["ecran"], p)
    for sg in (-1, 1):
        sphere("PANNEAU_RIVET_%d" % sg, 0.008, (sg * (ew / 2 + 0.012), -0.002, eh / 2 + 0.012), M["or"], p, seg=8, anneaux=6)
    boite("PANNEAU_FANION", ew * 0.8, 0.004, 0.035, (0, 0.0, eh / 2 + 0.045), M["toile_rouge"], p)
    texte("PANNEAU_TITRE", "LA CITADELLE", 0.022, (0, -0.003, eh / 2 + 0.045), M["or"], p, rot=(math.radians(90), 0, 0))
    cylindre("PANNEAU_POTEAU", 0.018, 1.30, (c.x + 0.03, c.y + 0.03, c.z - 1.32), M["bois_sombre"], s, segments=10)
    cylindre("PANNEAU_TORCHE", 0.010, 0.06, (c.x + 0.03, c.y + 0.03, c.z + 0.11), M["fer"], s, segments=8, r2=0.016)
    sphere("PANNEAU_FLAMME", 0.014, (c.x + 0.03, c.y + 0.03, c.z + 0.18), M["flamme"], s, seg=10, anneaux=6, echelle_z=1.8)


def construire(decor=True):
    gf.remise_a_zero()
    gf.MATS.clear()
    materiaux()
    racine = vide("ASCENSION")
    P = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
    P.rotation_euler = (PENTE, 0, 0)
    vide("REPERE_BAS", (0, 0, 0), P)
    vide("REPERE_HAUT", (0, L_TOT, 0), P)
    vide("REPERE_DROITE", (W2, 0, 0), P)
    y0, y1 = -0.06, L_TOT + 0.02
    col_plaque("COL_PLATEAU", -W2 - 0.02, W2 + 0.02, y0, y1, -0.03, 0.0, P)
    col_plaque("COL_VITRE", -W2 - 0.02, W2 + 0.02, y0, y1, 0.103, 0.125, P)
    col_plaque("COL_BORDS_G", -W2 - 0.03, -W2, y0, y1, -0.005, 0.12, P)
    col_plaque("COL_BORDS_D", W2, W2 + 0.03, y0, y1, -0.005, 0.12, P)
    for s in range(N_ST):
        T = vide("TRONCON_%d" % s, (0, 0, 0), P)
        y0 = yd(s) - 0.06 if s > 0 else -0.03
        y1 = yd(s + 1) - 0.06 if s < N_ST - 1 else L_TOT
        vide("STATION_%d" % s, (0, yd(s), 0), T)
        sol(T, s, y0, y1)
        station(s, T)
        if s == 0:
            depart(T)
        if s == N_ST - 1:
            sommet(T)
    suiveur(racine)
    if decor:
        import decor_ascension
        decor_ascension.construire(racine, M, sys.modules[__name__])
    fusionner()
    return racine


def joindre(objs, nom):
    if not objs:
        return None
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    objs[0].name = nom
    return objs[0]


def fusionner():
    for T in [o for o in bpy.data.objects if o.name.startswith("TRONCON_")]:
        fixes, murs, blocs = [], [], []
        for o in list(T.children):
            if o.type != "MESH" or o.children:
                continue
            n = o.name
            if n.startswith("COL_"):
                if n.startswith("COL_SLING") or n.startswith(SPEC_COL):
                    continue
                (blocs if n.startswith("COL_BLOC") else murs).append(o)
            elif n.startswith(("BATTE_", "INSERT_", "ECRAN")) or n.endswith("_CHAPEAU"):
                continue
            else:
                fixes.append(o)
        joindre(fixes, "STATIQUE_" + T.name[8:])
        joindre(murs, "COL_MURS_" + T.name[8:])
        joindre(blocs, "COL_BLOC_" + T.name[8:])
    for me in bpy.data.meshes:
        if len(me.uv_layers) and not any(u.active_render for u in me.uv_layers):
            me.uv_layers[0].active = True
            me.uv_layers[0].active_render = True


def exporter(chemin=SORTIE_GLB):
    gf.exporter(chemin)


if __name__ == "__main__":
    sans_decor = "--sans-decor" in sys.argv
    construire(decor=not sans_decor)
    exporter()
    print("Export termine :", SORTIE_GLB)
