import math
import sys

gf = sys.modules.get("__main__")
if not hasattr(gf, "construire_plateau"):
    import generer_flipper as gf
vide, mat, cylindre, sphere, boite, courbe, texte, tore = gf.vide, gf.mat, gf.cylindre, gf.sphere, gf.boite, gf.courbe, gf.texte, gf.tore

TUBE_R = 0.0165
TUBE_1 = [(0.125, 0.665, -0.012), (0.131, 0.681, 0.028), (0.136, 0.712, 0.068), (0.112, 0.760, 0.090),
          (0.035, 0.800, 0.094), (-0.060, 0.862, 0.094)]
TUBE_2 = [(-0.035, 0.635, -0.012), (-0.040, 0.656, 0.030), (-0.046, 0.700, 0.078), (-0.054, 0.790, 0.092),
          (-0.060, 0.862, 0.094)]
TUBE_C = [(-0.060, 0.862, 0.094), (-0.118, 0.928, 0.093), (-0.172, 0.978, 0.092), (-0.225, 1.015, 0.088)]
RESERVOIR = (-0.225, 1.015)
SORTIE = (-0.178, 0.962)
FOURS = [(0.139, 0.686), (-0.043, 0.660)]
MOBILE = (-0.073, 0.782)

ECHELLE_G = [(-0.078 - 0.0035 * k, 0.250 + 0.026 * k) for k in range(7)]
ECHELLE_D = [(0.045, 0.252 + 0.032 * k) for k in range(7)]
NOMS_G = ["FER", "CUIVRE", "BRONZE", "ACIER", "ARGENT", "OR", "ETOILE"]
NOMS_D = ["10K", "25K", "50K", "75K", "100K", "150K", "EXTRA"]


def inserts(liste):
    garder = [i for i in liste if not i[0].startswith("INSERT_RAMPE")]
    for k, (x, y) in enumerate(ECHELLE_G):
        t = k / 6
        garder.append(("INSERT_ECHELLE_G_%d" % (k + 1), "barre", x, y, 0.0105, 0.13, (1.0, 0.75 - 0.45 * t, 0.15 + 0.1 * t)))
    for k, (x, y) in enumerate(ECHELLE_D):
        t = k / 6
        garder.append(("INSERT_ECHELLE_D_%d" % (k + 1), "barre", x, y, 0.0105, 0.0, (0.15 + 0.6 * t, 1.0 - 0.6 * t, 0.35 + 0.65 * t)))
    return garder


def chemin(nom, pts, P):
    for k, p in enumerate(pts):
        vide("%s_P%d" % (nom, k), p, P)


def tube(nom, pts, P, M):
    from mathutils import Vector
    courbe(nom, pts, P, M["tube_verre"], rayon=TUBE_R, resolution=16)
    courbe(nom + "_DOS", [(x, y, z - TUBE_R - 0.0012) for x, y, z in pts[1:]], P, M["chrome"], rayon=0.0013, resolution=12)
    for k in range(1, len(pts)):
        a, b = Vector(pts[k - 1]), Vector(pts[k])
        for f in (0.5,) if k > 1 else ():
            c = a.lerp(b, f)
            o = tore(nom + "_BAGUE_%d" % k, TUBE_R + 0.0010, 0.0016, tuple(c), M["anneau_forge"], P, seg=24, seg2=8)
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())


def four(i, x, y, P, M):
    cylindre("FOUR_%d" % i, 0.016, 0.030, (x, y, 0.0), M["four"], P, segments=24, biseau=0.002)
    cylindre("COL_FOUR_%d" % i, 0.016, 0.10, (x, y, -0.005), gf.MAT_COL, P, segments=16)
    tore("FOUR_%d_CERCLE" % i, 0.0165, 0.0018, (x, y, 0.030), M["chrome"], P, seg=24, seg2=8)
    cylindre("FOUR_%d_BOUCHE" % i, 0.010, 0.004, (x, y, 0.029), M["braise"], P, segments=20)
    piv = vide("FOUR_%d_MARTEAU" % i, (x + 0.014, y, 0.034), P)
    boite("FOUR_%d_MANCHE" % i, 0.028, 0.0035, 0.0035, (-0.014, 0.0, 0.0), M["bois"], piv, biseau=0.0008)
    boite("FOUR_%d_TETE" % i, 0.008, 0.012, 0.008, (-0.028, 0.0, 0.0), M["noir_mat"], piv, biseau=0.0012)
    boite("FOUR_%d_ENCLUME" % i, 0.016, 0.010, 0.005, (x - 0.014, y, 0.0325), M["noir_mat"], P, biseau=0.001)


def reservoir(P, M):
    x, y = RESERVOIR
    cylindre("RESERVOIR_VERRE", 0.0175, 0.098, (x, y, 0.0), M["tube_verre"], P, segments=32)
    cylindre("RESERVOIR_SOCLE", 0.022, 0.006, (x, y, 0.0), M["chrome"], P, segments=32, biseau=0.0015)
    cylindre("RESERVOIR_CHAPEAU", 0.021, 0.008, (x, y, 0.096), M["chrome"], P, segments=32, biseau=0.0015)
    for k in range(3):
        tore("RESERVOIR_ANNEAU_%d" % k, 0.0182, 0.0014, (x, y, 0.025 + 0.028 * k), M["anneau_forge"], P, seg=32, seg2=8)
    for k in range(3):
        vide("RESERVOIR_SLOT_%d" % (k + 1), (x, y, gf.RAYON_BILLE + 0.006 + 0.027 * k), P)
    vide("RESERVOIR_HAUT", (x, y, 0.088), P)
    sx, sy = SORTIE
    vide("RESERVOIR_SORTIE", (sx, sy, gf.RAYON_BILLE + 0.002), P)
    vide("RESERVOIR_SORTIE_DIR", (sx + 0.45, sy - 0.89, gf.RAYON_BILLE + 0.002), P)
    courbe("RESERVOIR_GOULOTTE", [(x, y, 0.012), (x + 0.020, y - 0.022, 0.011), (sx - 0.006, sy + 0.010, 0.010)], P, M["tube_verre"], rayon=TUBE_R, resolution=10)
    texte("TEXTE_RESERVOIR", "FORGE", 0.0065, (x, y - 0.031, 0.0004), M["blanc_texte"], P)


def mobile(P, M):
    x, y = MOBILE
    cylindre("MOBILE_MAT", 0.0035, 0.066, (x, y, 0.0), M["chrome"], P, segments=12)
    cylindre("COL_MOBILE", 0.004, 0.10, (x, y, -0.005), gf.MAT_COL, P, segments=10)
    rot = vide("MOBILE", (x, y, 0.060), P)
    sphere("MOBILE_SOLEIL", 0.0075, (0, 0, 0.007), M["soleil"], rot, seg=24, anneaux=12)
    planetes = [(0.040, 0.0, 0.0065, "planete_1"), (0.030, 2.2, 0.0055, "planete_2"), (0.046, 4.1, 0.0075, "planete_3")]
    for k, (r, a, rp, m) in enumerate(planetes):
        bras = (r * math.cos(a), r * math.sin(a))
        boite("MOBILE_BRAS_%d" % k, r, 0.0015, 0.0015, (bras[0] / 2, bras[1] / 2, 0.003), M["chrome"], rot).rotation_euler = (0, 0, a)
        sphere("MOBILE_PLANETE_%d" % k, rp, (bras[0], bras[1], 0.003), M[m], rot, seg=24, anneaux=12)
    tore("MOBILE_ANNEAU", 0.010, 0.0012, (0.046 * math.cos(4.1), 0.046 * math.sin(4.1), 0.003), M["chrome"], rot, seg=24, seg2=6)


def echelles(P, M):
    for k, (x, y) in enumerate(ECHELLE_G):
        texte("TEXTE_ECHELLE_G_%d" % (k + 1), NOMS_G[k], 0.0036, (x - 0.026, y - 0.0015, 0.0006), M["blanc_texte"], P)
    for k, (x, y) in enumerate(ECHELLE_D):
        texte("TEXTE_ECHELLE_D_%d" % (k + 1), NOMS_D[k], 0.0036, (x + 0.026, y - 0.0015, 0.0006), M["blanc_texte"], P)


def poteaux_bord(P, M):
    for k, (x, y) in enumerate([(-0.205, 0.40), (-0.205, 0.74), (0.205, 0.86), (0.150, 0.33), (-0.188, 0.33)]):
        cylindre("POTEAU_DECOR_%d" % k, 0.0032, 0.050, (x, y, 0.0), M["chrome"], P, segments=12)
        sphere("POTEAU_DECOR_%d_TETE" % k, 0.0045, (x, y, 0.050), M["anneau_forge"], P, seg=16, anneaux=8)


def materiaux(M):
    M["tube_verre"] = mat("tube_verre", (0.55, 0.85, 1.0), rugo=0.02, alpha=0.32, emission=(0.1, 0.35, 0.6), force=0.25)
    M["four"] = mat("four_forge", (0.08, 0.06, 0.07), metal=0.8, rugo=0.35)
    M["braise"] = mat("braise", (1.0, 0.35, 0.05), rugo=0.4, emission=(1.0, 0.3, 0.03), force=4.0)
    M["anneau_forge"] = mat("anneau_forge", (1.0, 0.5, 0.1), metal=0.6, rugo=0.2, emission=(1.0, 0.45, 0.08), force=1.5)
    M["soleil"] = mat("mobile_soleil", (1.0, 0.8, 0.3), rugo=0.3, emission=(1.0, 0.7, 0.2), force=3.0)
    M["planete_1"] = mat("planete_bleue", (0.15, 0.45, 1.0), rugo=0.35, emission=(0.05, 0.2, 0.6), force=0.5)
    M["planete_2"] = mat("planete_rouge", (0.9, 0.25, 0.1), rugo=0.45)
    M["planete_3"] = mat("planete_violette", (0.55, 0.25, 0.9), rugo=0.35, emission=(0.3, 0.1, 0.6), force=0.4)


def enrichir(P, M):
    materiaux(M)
    tube("TUBE_1", TUBE_1, P, M)
    tube("TUBE_2", TUBE_2, P, M)
    tube("TUBE_C", TUBE_C, P, M)
    chemin("TUBE_1", TUBE_1, P)
    chemin("TUBE_2", TUBE_2, P)
    chemin("TUBE_C", TUBE_C, P)
    for i, (x, y) in enumerate(FOURS):
        four(i + 1, x, y, P, M)
    reservoir(P, M)
    mobile(P, M)
    echelles(P, M)
