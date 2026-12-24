"""Salle de la table CLAUDE : une bibliothèque la nuit. Fenêtre sur les étoiles, rayonnages, bureau, fauteuil, grues suspendues."""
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
import generer_taverne as gt
import decor_claude as dc
import peinture_dragon as pd
import peinture_claude as pc
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm, sauver_image
from generer_taverne import plan

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_claude.glb")
GRUES = [(-1.55, 0.55, 2.38, 0.30, 0.4), (-0.95, -0.55, 2.52, 0.24, 2.0), (-0.20, 1.10, 2.56, 0.22, 1.1), (0.75, -0.75, 2.45, 0.28, -0.6),
         (1.35, 0.60, 2.30, 0.32, 2.6), (1.75, -1.45, 2.42, 0.24, 0.9), (-1.95, -1.25, 2.30, 0.26, -1.2), (0.55, 1.20, 2.62, 0.20, 3.0), (-0.75, 1.25, 2.20, 0.18, -2.2)]


def texture_fenetre():
    W, H = 768, 1024
    a = pc.ciel(H, W, 3, haut=(6, 9, 26), bas=(42, 54, 104), voile=(70, 56, 110))
    pc.etoiles(a, 300, 8, taille=1.3)
    mx, my, r = W * 0.66, H * 0.24, W * 0.085
    pd.lueur(a, mx, my, r * 5, (0.55, 0.55, 0.75), 0.6)
    im = pc.img(a)
    d = ImageDraw.Draw(im)
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=(246, 238, 214))
    d.ellipse([mx - r * 0.45, my - r * 1.1, mx + r * 1.45, my + r * 0.8], fill=tuple(int(v * 255) for v in a[int(my), int(mx + r * 1.6)]))
    # toits lointains et petites fenêtres éclairées
    rng = np.random.default_rng(5)
    x = 0
    while x < W:
        w = rng.integers(50, 130)
        h = rng.integers(40, 150)
        d.rectangle([x, H - h, x + w, H], fill=(10, 13, 28))
        if rng.random() < 0.6:
            d.polygon([(x, H - h), (x + w / 2, H - h - rng.integers(15, 50)), (x + w, H - h)], fill=(10, 13, 28))
        for _ in range(int(rng.integers(0, 4))):
            fx, fy = x + rng.integers(8, max(9, w - 16)), H - rng.integers(12, max(13, h - 8))
            d.rectangle([fx, fy, fx + 9, fy + 13], fill=(250, 190, 96))
        x += w
    return sauver_image("fenetre_nuit", pc.tab(im))


def texture_tapis():
    W, H = 512, 768
    n = pd.bruit(H, W, 6, 4, 3)
    a = np.empty((H, W, 3), np.float32)
    a[:] = np.array((0.27, 0.075, 0.045), np.float32)
    a *= (0.8 + 0.4 * n)[..., None]
    im = pc.img(a)
    d = ImageDraw.Draw(im)
    for m, c, ep in ((18, (226, 196, 140), 6), (36, (30, 44, 80), 10), (54, (226, 196, 140), 3)):
        d.rectangle([m, m, W - m, H - m], outline=c, width=ep)
    pc.etincelle(d, W / 2, H / 2, W * 0.24, (226, 196, 140))
    for x, y in ((0.22, 0.14), (0.78, 0.14), (0.22, 0.86), (0.78, 0.86)):
        pc.etincelle(d, W * x, H * y, W * 0.07, (30, 44, 80))
    a = pc.tab(im) * (0.85 + 0.3 * pd.bruit(H, W, 3, 9, 2))[..., None]
    return sauver_image("tapis_claude", a)


def materiaux():
    tex_sol = gt.texture_planches("biblio_sol", 1024, 1024, 701, (0.21, 0.115, 0.05), 1 / 7, horizontal=False)
    return {
        "sol": mat("biblio_sol", rugo=0.45, image=tex_sol),
        "mur": mat("mur_bleu_canard", (0.022, 0.040, 0.058), rugo=0.9),
        "plafond": mat("plafond_nuit", (0.012, 0.014, 0.022), rugo=0.95),
        "boiserie": mat("boiserie_noyer", (0.050, 0.024, 0.010), rugo=0.5),
        "boiserie2": mat("boiserie_fonce", (0.028, 0.013, 0.006), rugo=0.55),
        "fenetre": mat("fenetre_nuit", image=texture_fenetre(), image_emission=True, force=0.9, rugo=0.1),
        "tapis": mat("tapis_claude", rugo=0.95, image=texture_tapis()),
        "tissu": mat("velours_argile", (0.30, 0.060, 0.028), rugo=0.9),
        "coussin": mat("coussin_creme", (0.50, 0.44, 0.33), rugo=0.9),
        "abat": mat("abat_jour_papier", (1.0, 0.86, 0.62), rugo=0.6, emission=(1.0, 0.70, 0.38), force=3.0),
        "lanterne": mat("lanterne_papier", (1.0, 0.90, 0.72), rugo=0.7, emission=(1.0, 0.76, 0.46), force=2.4),
        "fil": mat("fil_grue", (0.5, 0.5, 0.5), rugo=0.6),
    }


def etagere(nom, a, b, z0, niveaux, hauteur, prof, M, D, racine, graine, vers):
    """Rayonnage le long de a-b (au sol) ; vers = +1 ou -1 : côté où regardent les livres."""
    a, b = Vector(a), Vector(b)
    lg, ang = (b - a).length, math.atan2(b.y - a.y, b.x - a.x)
    nrm = Vector((-math.sin(ang), math.cos(ang))) * vers
    c = (a + b) / 2 + nrm * prof / 2
    o = dc.T(c.x, c.y, 0, ang)
    lot = dc.Lot()
    haut = niveaux * hauteur
    lot.boite((lg, 0.02, haut + 0.06), o @ dc.T(0, -vers * (prof / 2 - 0.01), z0 + haut / 2), M["boiserie2"])
    for x in (-lg / 2 + 0.02, lg / 2 - 0.02, 0.0):
        lot.boite((0.04, prof, haut + 0.06), o @ dc.T(x, 0, z0 + haut / 2), M["boiserie"])
    for k in range(niveaux + 1):
        lot.boite((lg, prof + 0.01, 0.035), o @ dc.T(0, vers * 0.005, z0 + k * hauteur), M["boiserie"])
    lot.boite((lg + 0.06, prof + 0.05, 0.07), o @ dc.T(0, vers * 0.02, z0 + haut + 0.05), M["boiserie"])
    lot.objet(nom, racine)
    livres = dc.Lot()
    u = (b - a).normalized()
    for k in range(niveaux):
        for i, (s0, s1) in enumerate(((0.045, lg / 2 - 0.025), (lg / 2 + 0.025, lg - 0.045))):
            p0, p1 = a + u * s0 + nrm * prof * 0.56, a + u * s1 + nrm * prof * 0.56
            dc.rangee("", [tuple(p0), tuple(p1)], None, D, graine=graine * 31 + k * 7 + i, h=(hauteur * 0.52, hauteur * 0.84), prof=prof * 0.70, z0=z0 + k * hauteur + 0.018,
                      ep=(0.022, 0.058), dore=1.0, lot=livres, trous=0.05)
    livres.objet(nom + "_LIVRES", racine)


def fauteuil(nom, pos, rz, M, racine):
    g = vide(nom, pos, racine)
    g.rotation_euler = (0, 0, rz)
    for n, t, c, b in (("ASSISE", (0.62, 0.62, 0.26), (0, 0, 0.27), 0.05), ("DOSSIER", (0.62, 0.18, 0.62), (0, 0.27, 0.62), 0.06),
                       ("BRAS_G", (0.14, 0.66, 0.30), (-0.36, 0.02, 0.48), 0.05), ("BRAS_D", (0.14, 0.66, 0.30), (0.36, 0.02, 0.48), 0.05)):
        boite("%s_%s" % (nom, n), *t, c, M["tissu"], g, biseau=b)
    boite(nom + "_COUSSIN", 0.40, 0.14, 0.36, (0.02, 0.14, 0.56), M["coussin"], g, biseau=0.06).rotation_euler = (0.25, 0, 0.1)
    for k, (x, y) in enumerate(((-0.33, -0.26), (0.33, -0.26), (-0.33, 0.30), (0.33, 0.30))):
        cylindre("%s_PIED_%d" % (nom, k), 0.022, 0.14, (x, y, 0), M["boiserie2"], g, segments=10, r2=0.03)
    return g


def construire_salle(parent=None):
    M, D = materiaux(), dc.materiaux()
    racine = vide("SALLE_CLAUDE", (0, 0, 0), parent)
    plan("BIBLIO_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (4, 0), (4, 4), (0, 4)], M["sol"], racine)
    plan("BIBLIO_MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (4, 0), (4, 1), (0, 1)], M["mur"], racine)
    plan("BIBLIO_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (4, 0), (4, 1), (0, 1)], M["mur"], racine)
    plan("BIBLIO_PLAFOND", [(-4, -4, 3), (-4, 4, 3), (4, 4, 3), (4, -4, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["plafond"], racine)
    plan("BIBLIO_TAPIS", [(-1.25, -1.9, 0.004), (1.25, -1.9, 0.004), (1.25, 1.2, 0.004), (-1.25, 1.2, 0.004)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["tapis"], racine)
    lot = dc.Lot()
    lot.boite((6.2, 0.04, 0.95), dc.T(-0.9, 1.58, 0.475), M["boiserie2"])
    lot.boite((6.2, 0.06, 0.05), dc.T(-0.9, 1.57, 0.96), M["boiserie"])
    lot.boite((6.2, 0.05, 0.12), dc.T(-0.9, 1.575, 0.06), M["boiserie"])
    for x in np.arange(-3.9, 0.5, 0.62):
        lot.boite((0.05, 0.05, 0.86), dc.T(float(x), 1.57, 0.50), M["boiserie"])
    # fenêtre sur la nuit
    fx0, fx1, fz0, fz1 = -2.05, -0.80, 1.08, 2.52
    for x in (fx0, fx1, (fx0 + fx1) / 2):
        lot.boite((0.07 if x != (fx0 + fx1) / 2 else 0.035, 0.07, fz1 - fz0 + 0.07), dc.T(x, 1.565, (fz0 + fz1) / 2), M["boiserie"])
    for z in (fz0, fz1, fz0 + (fz1 - fz0) * 0.36, fz0 + (fz1 - fz0) * 0.68):
        lot.boite((fx1 - fx0 + 0.07, 0.07 if z in (fz0, fz1) else 0.05, 0.07 if z in (fz0, fz1) else 0.03), dc.T((fx0 + fx1) / 2, 1.565, z), M["boiserie"])
    lot.boite((fx1 - fx0 + 0.24, 0.16, 0.04), dc.T((fx0 + fx1) / 2, 1.52, fz0 - 0.04), M["boiserie"])
    lot.objet("BIBLIO_BOISERIES", racine)
    plan("BIBLIO_FENETRE", [(fx0, 1.592, fz0), (fx1, 1.592, fz0), (fx1, 1.592, fz1), (fx0, 1.592, fz1)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["fenetre"], racine)
    dc.theiere("BIBLIO_THEIERE_FENETRE", ((fx0 + fx1) / 2 + 0.3, 1.50, fz0 - 0.02), 0.6, D, racine, e=5.0)
    dc.pile("BIBLIO_PILE_FENETRE", (fx0 + fx1) / 2 - 0.25, 1.50, fz0 - 0.02, 3, 0.26, 0.13, 0.15, racine, D, graine=41, ep=(0.03, 0.045))
    # rayonnages
    etagere("BIBLIO_RAYON_FOND", (0.62, 1.59), (2.16, 1.59), 0.10, 6, 0.40, 0.26, M, D, racine, 1, -1)
    etagere("BIBLIO_RAYON_DROIT", (2.19, 1.30), (2.19, -1.90), 0.10, 6, 0.40, 0.26, M, D, racine, 2, 1)
    # bureau d'écrivain et sa lampe
    bx, by = -1.85, 0.62
    lot = dc.Lot()
    lot.boite((0.70, 1.30, 0.045), dc.T(bx, by, 0.74), M["boiserie"])
    lot.boite((0.62, 1.20, 0.12), dc.T(bx, by, 0.66), M["boiserie2"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            lot.boite((0.055, 0.055, 0.72), dc.T(bx + sx * 0.30, by + sy * 0.60, 0.36), M["boiserie"])
    lot.boite((0.30, 0.42, 0.006), dc.T(bx + 0.06, by - 0.05, 0.766, 0.12), D["papier"])
    lot.boite((0.30, 0.42, 0.004), dc.T(bx + 0.04, by + 0.02, 0.771, -0.2), D["papier"])
    lot.objet("BIBLIO_BUREAU", racine)
    lp = dc.lampe("BIBLIO_LAMPE", (bx - 0.12, by + 0.48, 0.762), math.radians(-70), D, racine, e=7.0)
    vide("LUMIERE_SALLE_1_FFB070", (bx - 0.02, by + 0.34, 1.12), racine)
    dc.pile("BIBLIO_PILE_BUREAU", bx - 0.10, by - 0.42, 0.762, 4, 0.27, 0.19, 0.3, racine, D, graine=43, ep=(0.030, 0.045))
    dc.pot_crayons("BIBLIO_POT", bx + 0.20, by + 0.45, racine, D, h=0.11, r=0.045, graine=4).location.z = 0.762
    dc.plume_encrier("BIBLIO_PLUME", (bx + 0.20, by + 0.20, 0.762), 0.8, D, racine, e=4.0)
    dc.grue("BIBLIO_GRUE_BUREAU", (bx - 0.08, by - 0.42, 0.955), 0.8, 0.22, D, racine)
    # coin lecture
    fauteuil("BIBLIO_FAUTEUIL", (1.45, -1.05, 0), math.radians(-128), M, racine)
    lot = dc.Lot()
    lot.tour([(0.20, 0.0), (0.20, 0.02), (0.03, 0.035), (0.03, 0.50), (0.24, 0.52), (0.24, 0.545)], dc.T(1.80, -0.38, 0), M["boiserie"], seg=24)
    lot.tour([(0.15, 0.0), (0.15, 0.02), (0.016, 0.04), (0.016, 1.42)], dc.T(1.92, 0.28, 0), M["boiserie2"], seg=16)
    lot.objet("BIBLIO_GUERIDON", racine)
    lot = dc.Lot()
    lot.tour([(0.10, 1.40), (0.21, 1.66), (0.20, 1.665), (0.095, 1.405)], dc.T(1.92, 0.28, 0), M["abat"], seg=24)
    lot.objet("BIBLIO_ABAT_JOUR", racine)
    vide("LUMIERE_SALLE_2_FFC890", (1.82, 0.22, 1.50), racine)
    dc.theiere("BIBLIO_THEIERE", (1.80, -0.38, 0.545), 2.4, D, racine, e=4.2)
    dc.pile("BIBLIO_PILE_SOL", 1.72, -1.72, 0.0, 6, 0.28, 0.20, 0.5, racine, D, graine=47, ep=(0.03, 0.05))
    # lanterne de papier et grues suspendues
    lx, ly, lz = -0.55, -1.15, 2.42
    sphere("BIBLIO_LANTERNE", 0.21, (lx, ly, lz), M["lanterne"], racine, seg=24, anneaux=14, echelle_z=0.86)
    cylindre("BIBLIO_LANTERNE_FIL", 0.004, 3.0 - lz - 0.17, (lx, ly, lz + 0.17), M["fil"], racine, segments=6)
    vide("LUMIERE_SALLE_3_FFD9A0", (lx, ly, lz - 0.05), racine)
    fils = dc.Lot()
    for k, (x, y, z, env, rz) in enumerate(GRUES):
        dc.grue("BIBLIO_GRUE_%d" % (k + 1), (x, y, z), rz, env, D, racine, m=D["papier_grue"] if k % 3 else D["papier_argile"])
        fils.cyl(0.0015, 0.0015, 3.0 - z - env * 0.07, dc.T(x, y, z + env * 0.07), M["fil"], seg=4)
    fils.objet("BIBLIO_FILS", racine)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
