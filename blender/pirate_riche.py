import math
import sys

import bmesh
import bpy


def _gp():
    m = sys.modules.get("__main__")
    if m is not None and hasattr(m, "construire_galion"):
        return m
    import generer_pirate
    return generer_pirate


CANON_POS = (0.012, 0.997, 0.061)
CIBLES_CANON = [(-0.085, 0.880), (0.110, 0.462), (0.115, 0.862)]
CIBLES_X = (0, 2)
CARTE_PAS = [(0.086, 0.706), (0.080, 0.731), (0.088, 0.757), (0.083, 0.783), (0.094, 0.808), (0.091, 0.834)]
ROUGE_X = (1.0, 0.12, 0.05)
OR_PAS = (1.0, 0.7, 0.25)


def forme_pas(x, y, s, rot, n=16):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        px = math.cos(a) * s * 0.55
        py = math.sin(a) * s * (1.0 if math.sin(a) > 0 else 0.8)
        c, si = math.cos(rot), math.sin(rot)
        pts.append((x + px * c - py * si, y + px * si + py * c))
    return pts


def forme_croix(x, y, s, rot):
    e = s * 0.32
    bras = [(e, 0), (s, s - e), (s - e, s), (0, e), (-s + e, s), (-s, s - e), (-e, 0), (-s, -s + e), (-s + e, -s), (0, -e), (s - e, -s), (s, -s + e)]
    c, si = math.cos(rot), math.sin(rot)
    return [(x + px * c - py * si, y + px * si + py * c) for px, py in bras]


def forme(nom_forme, x, y, s, rot):
    gp = _gp()
    if nom_forme == "pas":
        return forme_pas(x, y, s, rot)
    if nom_forme == "croix":
        return forme_croix(x, y, s, rot)
    if nom_forme == "fleche":
        return gp.forme_fleche(x, y, s, rot)
    return gp.forme_cercle(x, y, s)


def _angle_pas(k):
    a = CARTE_PAS[k]
    b = CARTE_PAS[k + 1] if k + 1 < len(CARTE_PAS) else CIBLES_CANON[2]
    return math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2


def inserts(liste):
    if any(i[0] == "INSERT_CANON_1" for i in liste):
        return liste
    nouveaux = [("INSERT_CANON_%d" % (k + 1), "croix", x, y, 0.0105, 0.0, ROUGE_X) for k, (x, y) in enumerate(CIBLES_CANON) if k in CIBLES_X]
    nouveaux += [("INSERT_PISTE_%d" % (k + 1), "pas", x, y, 0.0068, _angle_pas(k), OR_PAS) for k, (x, y) in enumerate(CARTE_PAS)]
    return liste + nouveaux


def peindre(t):
    encre = (0.12, 0.05, 0.02)
    chemin = [(0.080, 0.690)] + CARTE_PAS + [CIBLES_CANON[2]]
    for a, b in zip(chemin, chemin[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(2, int(d / 0.006))
        for k in range(0, n, 2):
            u0, u1 = k / n, min(1.0, (k + 1) / n)
            t.segment((a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0),
                      (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1), 0.0016, encre, 0.8)
    for x, y in (CIBLES_CANON[k] for k in CIBLES_X):
        t.disque(x, y, 0.024, (0.05, 0.015, 0.005), alpha=0.75)
        t.anneau(x, y, 0.024, 0.0018, (1.0, 0.72, 0.3), 0.9)
        t.anneau(x, y, 0.019, 0.0010, (0.75, 0.1, 0.05), 0.9)
        for k in range(8):
            a = k * math.pi / 4
            t.segment((x + math.cos(a) * 0.026, y + math.sin(a) * 0.026), (x + math.cos(a) * 0.031, y + math.sin(a) * 0.031), 0.0014, (1.0, 0.72, 0.3), 0.8)
    x, y = CIBLES_CANON[2]
    t.lueur(x, y, 0.05, (0.5, 0.3, 0.05), 0.4)


def enrichir(P, M):
    gp = _gp()
    gf = gp.gf
    noir = M["noir_mat"]
    bronze = gf.mat("bronze_canon", (0.42, 0.24, 0.10), metal=1.0, rugo=0.32)
    bois = M["bois_clair"]
    cx, cy, cz = CANON_POS
    gf.cylindre("CANON_SOCLE", 0.010, 0.004, (cx, cy, cz - 0.004), noir, P, segments=24, biseau=0.0008)
    c = gf.vide("CANON", (cx, cy, cz), P)
    gf.boite("CANON_AFFUT", 0.018, 0.026, 0.008, (0, 0.003, 0.004), bois, c, biseau=0.0008)
    for s in (-1, 1):
        cote = "G" if s < 0 else "D"
        gf.cylindre("CANON_ROUE_" + cote, 0.0042, 0.0025, (s * 0.0102, -0.006, 0.0042), bois, c, segments=14, axe="X", z0=-0.00125)
        gf.cylindre("CANON_ROUE_AR_" + cote, 0.0036, 0.0025, (s * 0.0102, 0.012, 0.0036), bois, c, segments=14, axe="X", z0=-0.00125)
    f = gf.vide("CANON_FUT", (0, 0, 0.0125), c)
    gf.cylindre("CANON_TUBE", 0.0074, 0.040, (0, -0.024, 0), bronze, f, segments=24, r2=0.0094, axe="Y")
    for k, (y, r) in enumerate(((-0.0245, 0.0088), (-0.010, 0.0090), (0.006, 0.0102))):
        gf.cylindre("CANON_FRETTE_%d" % k, r, 0.0026, (0, y, 0), bronze, f, segments=24, axe="Y")
    gf.sphere("CANON_CULASSE", 0.0094, (0, 0.016, 0), bronze, f, seg=18, anneaux=10)
    gf.sphere("CANON_BOUTON", 0.0030, (0, 0.0255, 0), bronze, f, seg=10, anneaux=6)
    gf.cylindre("CANON_TOURILLONS", 0.0022, 0.024, (0, 0.002, 0), bronze, f, segments=10, axe="X", z0=-0.012)
    gf.cylindre("CANON_AME", 0.0056, 0.0015, (0, -0.0252, 0), noir, f, segments=20, axe="Y")
    gf.sphere("CANON_FLAMME", 0.0085, (0, -0.032, 0), M["feu_canon"], f, seg=12, anneaux=8)
    gf.vide("CANON_BOUCHE", (0, -0.030, 0), f)
    gf.prisme("COL_SOUS_RAMPE_D", [(0.016, 0.615), (0.074, 0.615), (0.074, 0.685), (0.045, 0.745), (0.016, 0.685)], -0.005, 0.016, gf.MAT_COL, P, lisse=None)
    for k, (x, y) in enumerate(CIBLES_CANON):
        gf.vide("CANON_CIBLE_%d" % (k + 1), (x, y, gf.RAYON_BILLE), P)
