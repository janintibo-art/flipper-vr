import math
import sys


def _gc():
    m = sys.modules.get("__main__")
    if m is not None and hasattr(m, "construire_terminal") and getattr(m, "ID", "") == "cyber":
        return m
    import generer_cyber
    return generer_cyber


SENTINELLE = (0.125, 0.975)
PATROUILLE = (0.070, 0.180)
ROUGE = (1.0, 0.08, 0.1)
CYAN = (0.05, 0.9, 1.0)


def inserts(liste):
    if any(i[0] == "INSERT_SENTINELLE_1" for i in liste):
        return liste
    nouveaux = [("INSERT_SENTINELLE_%d" % (k + 1), "cercle", 0.105 + k * 0.020, 0.938, 0.0052, 0.0, ROUGE) for k in range(3)]
    nouveaux.append(("INSERT_INTRUSION", "fleche", 0.106, 0.672, 0.011, _gc().angle_vers(0.106, 0.672, 0.145, 0.700), CYAN))
    return liste + nouveaux


def peindre(t):
    y = SENTINELLE[1]
    x0, x1 = PATROUILLE[0] - 0.022, PATROUILLE[1] + 0.022
    t.polygone([(x0, y - 0.013), (x1, y - 0.013), (x1, y + 0.013), (x0, y + 0.013)], (0.05, 0.0, 0.02), 0.85)
    for yy in (y - 0.013, y + 0.013):
        t.segment((x0, yy), (x1, yy), 0.0015, (1.0, 0.1, 0.2), 0.9)
    k = 0
    x = x0 + 0.004
    while x < x1 - 0.004:
        t.polygone([(x, y - 0.011), (x + 0.005, y - 0.011), (x + 0.010, y + 0.011), (x + 0.005, y + 0.011)], (0.9, 0.7, 0.05) if k % 2 == 0 else (0.05, 0.02, 0.02), 0.55)
        x += 0.010
        k += 1


def enrichir(P, M):
    gc = _gc()
    gf = gc.gf
    dc = gc.dc
    laser = gf.mat("laser_rouge", (1.0, 0.05, 0.08), rugo=0.2, emission=(1.0, 0.02, 0.05), force=8.0, alpha=0.75)
    x, y = SENTINELLE
    gf.boite("SENTINELLE_RAIL", PATROUILLE[1] - PATROUILLE[0] + 0.036, 0.004, 0.0012, (x, y, 0.0006), M["chrome_noir"], P)
    dc.neon("NEON_SENTINELLE_RAIL", [(PATROUILLE[0] - 0.018, y, 0.0016), (PATROUILLE[1] + 0.018, y, 0.0016)], 0.0009, M["neon_magenta"], P)
    s = gf.vide("SENTINELLE", (x, y, 0.0), P)
    gf.boite("SENTINELLE_PATIN", 0.030, 0.018, 0.005, (0, 0, 0.0025), M["chrome_noir"], s, biseau=0.0012)
    gf.boite("SENTINELLE_CORPS", 0.027, 0.016, 0.015, (0, 0.001, 0.0125), M["blindage"], s, biseau=0.004)
    gf.boite("SENTINELLE_VISIERE", 0.021, 0.003, 0.0045, (0, -0.0072, 0.0145), M["visiere"], s, biseau=0.001)
    for sx in (-1, 1):
        gf.boite("SENTINELLE_FLANC_%d" % (sx + 1), 0.003, 0.012, 0.009, (sx * 0.0145, 0.001, 0.011), M["carbone"], s, biseau=0.0008)
        gf.cylindre("SENTINELLE_CANON_%d" % (sx + 1), 0.0016, 0.010, (sx * 0.0165, -0.002, 0.016), M["chrome_noir"], s, segments=10, axe="Y", z0=-0.005)
    g = gf.vide("SENTINELLE_GYRO", (0, 0.002, 0.0205), s)
    gf.sphere("SENTINELLE_DOME", 0.0055, (0, 0, 0), M["neon_magenta"], g, seg=14, anneaux=8, demi=True)
    gf.boite("SENTINELLE_GYRO_LAME", 0.012, 0.0015, 0.004, (0, 0, 0.002), M["chrome_noir"], g)
    gf.cylindre("SENTINELLE_ANTENNE", 0.0006, 0.010, (0.008, 0.006, 0.020), M["chrome_noir"], s, segments=6)
    gf.boite("SENTINELLE_LASER", 0.0012, 0.060, 0.0012, (0, -0.038, 0.012), laser, s)
    gf.vide("SENTINELLE_CHUTE", (x, y, -0.030), P)
    term = bpy_objet("TERMINAL")
    if term is not None:
        for sx in (-1, 1):
            gf.boite("PAREFEU_EMETTEUR_%d" % (sx + 1), 0.004, 0.004, 0.030, (sx * 0.0255, -0.010, 0.015), M["chrome_noir"], term, biseau=0.0008)
            gf.sphere("PAREFEU_LED_%d" % (sx + 1), 0.0018, (sx * 0.0255, -0.0125, 0.032), laser, term, seg=10, anneaux=6)
        for k, z in enumerate((0.010, 0.018, 0.026)):
            gf.boite("PAREFEU_LASER_%d" % (k + 1), 0.049, 0.0010, 0.0010, (0, -0.0125, z), laser, term)


def bpy_objet(nom):
    import bpy
    return bpy.data.objects.get(nom)
