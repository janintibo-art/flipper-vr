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
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm, fbm, sauver_image, Toile

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "salle_taverne.glb")
LANTERNES = [(-1.2, 0.9, 2.15), (1.15, 0.55, 2.2), (0.0, -1.6, 2.25), (1.9, -1.0, 2.0)]


def texture_planches(nom, W, H, graine, teinte, largeur_planche, horizontal=True):
    n = fbm(H, W, 18, graine, 4)
    n2 = fbm(H, W, 140, graine + 3, 3)
    if horizontal:
        coord = np.linspace(0, 1, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
        long = np.linspace(0, 1, W, dtype=np.float32)[None, :] * np.ones((H, 1), np.float32)
    else:
        coord = np.linspace(0, 1, W, dtype=np.float32)[None, :] * np.ones((H, 1), np.float32)
        long = np.linspace(0, 1, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
    nb = int(round(1 / largeur_planche))
    idx = np.floor(coord * nb).astype(np.int32)
    rng = np.random.default_rng(graine)
    variation = rng.uniform(0.75, 1.2, nb + 1)[idx]
    decalage = rng.uniform(0, 1, nb + 1)[idx]
    joint = np.abs((coord * nb) % 1.0 - 0.5) > 0.47
    bout = np.abs(((long + decalage) * 2.0) % 1.0 - 0.5) > 0.495
    veine = 0.85 + 0.15 * np.sin((long * 90 + n * 8 + idx * 3.1))
    v = variation * veine * (0.75 + 0.5 * n2)
    img = np.stack([v * teinte[0], v * teinte[1], v * teinte[2]], -1).astype(np.float32)
    img *= (1 - (joint | bout) * 0.75)[..., None]
    clous = np.zeros_like(v, dtype=bool)
    return sauver_image(nom, img)


def texture_carte_tresor():
    W, H = 768, 512
    n = fbm(H, W, 90, 501)
    n2 = fbm(H, W, 20, 503, 3)
    img = np.zeros((H, W, 3), np.float32) + np.array((0.72, 0.57, 0.34), np.float32)
    img -= np.array((0.3, 0.25, 0.18), np.float32) * np.clip((n - 0.5) * 2, 0, 1)[..., None]
    t = Toile(img, 0, 1.5, 1, 0)
    ile = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        r = 0.28 + 0.06 * math.sin(a * 3) + 0.04 * math.sin(a * 7 + 1)
        ile.append((0.75 + r * math.cos(a) * 1.3, 0.5 + r * math.sin(a)))
    t.polygone(ile, (0.62, 0.48, 0.26), 0.9)
    t.polyligne(ile, 0.006, (0.3, 0.18, 0.08), 0.9, ferme=True)
    chemin = [(0.35, 0.62), (0.5, 0.55), (0.6, 0.62), (0.75, 0.48), (0.9, 0.52), (1.02, 0.42)]
    for i in range(len(chemin) - 1):
        a, b = Vector(chemin[i]), Vector(chemin[i + 1])
        for k in range(6):
            if k % 2 == 0:
                t.segment(tuple(a.lerp(b, k / 6)), tuple(a.lerp(b, (k + 1) / 6)), 0.006, (0.55, 0.06, 0.03), 0.9)
    for s in (-1, 1):
        t.segment((1.02 - 0.03, 0.42 - 0.03 * s), (1.02 + 0.03, 0.42 + 0.03 * s), 0.01, (0.6, 0.05, 0.03), 1.0)
    cx, cy = 0.22, 0.25
    for k in range(8):
        a = k * math.pi / 4
        lg = 0.12 if k % 2 == 0 else 0.07
        t.polygone([(cx, cy), (cx + 0.015 * math.cos(a + 1.2), cy + 0.015 * math.sin(a + 1.2)), (cx + lg * math.cos(a), cy + lg * math.sin(a))], (0.3, 0.18, 0.08), 0.9)
    t.anneau(cx, cy, 0.09, 0.004, (0.3, 0.18, 0.08), 0.8)
    for k in range(12):
        y = 0.1 + k * 0.07
        t.segment((0.05, y), (0.05 + 0.08 * ((k * 7) % 5) / 5 + 0.05, y), 0.004, (0.25, 0.4, 0.45), 0.4)
    img = t.img
    img -= (n2[..., None] - 0.5) * 0.08
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bord = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 40.0
    img *= (0.35 + 0.65 * np.clip(bord + (n2 - 0.5) * 0.6, 0, 1))[..., None]
    return sauver_image("carte_tresor", img)


def plan(nom, verts, uv, m, parent=None):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    f = bm.faces.new(vs)
    lay = bm.loops.layers.uv.new("UVMap")
    for l, u in zip(f.loops, uv):
        l[lay].uv = u
    return objet_bm(nom, bm, m, parent)


def tonneau(nom, pos, M, parent, h=0.85, r=0.3, couche=False):
    g = vide(nom, pos, parent)
    if couche:
        g.rotation_euler = (0, math.pi / 2, 0.3)
    bm = bmesh.new()
    seg = 28
    profil = [(r * 0.86, 0.0), (r * 0.95, h * 0.2), (r, h * 0.5), (r * 0.95, h * 0.8), (r * 0.86, h)]
    anneaux = [[bm.verts.new((rr * math.cos(2 * math.pi * k / seg), rr * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for rr, z in profil]
    lay = bm.loops.layers.uv.new("UVMap")
    for a in range(len(anneaux) - 1):
        for k in range(seg):
            f = bm.faces.new((anneaux[a][k], anneaux[a][(k + 1) % seg], anneaux[a + 1][(k + 1) % seg], anneaux[a + 1][k]))
            for l, (u, v) in zip(f.loops, ((k, a), (k + 1, a), (k + 1, a + 1), (k, a + 1))):
                l[lay].uv = (u / seg * 3, v / 4)
    bm.faces.new(list(reversed(anneaux[0])))
    bm.faces.new(anneaux[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    objet_bm(nom + "_CORPS", bm, M["tonneau"], g)
    for k, (rr, z) in enumerate(((r * 0.9, h * 0.1), (r * 0.985, h * 0.32), (r * 0.985, h * 0.68), (r * 0.9, h * 0.9))):
        tore("%s_CERCLE_%d" % (nom, k), rr + 0.004, 0.008, (0, 0, z), M["fer_noir"], g, seg=32, seg2=6).scale = (1, 1, 0.5)
    return g


def caisse(nom, pos, taille, M, parent, rot=0.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    boite(nom + "_CORPS", taille, taille, taille, (0, 0, taille / 2), M["planche"], g, biseau=0.01)
    for k, z in enumerate((0.1, 0.9)):
        for j, (sx, sy) in enumerate(((1.04, 0.06), (0.06, 1.04))):
            boite("%s_LATTE_%d_%d" % (nom, k, j), taille * sx, taille * sy, taille * 0.08, (0, 0, taille * z), M["bois_galion"], g)
    return g


def materiaux():
    tex_sol = texture_planches("taverne_sol", 1024, 1024, 601, (0.30, 0.18, 0.09), 1 / 8, horizontal=False)
    tex_mur = texture_planches("taverne_mur", 1024, 1024, 611, (0.24, 0.14, 0.07), 1 / 6, horizontal=True)
    tex_carte = texture_carte_tresor()
    tex_tonneau = texture_planches("taverne_tonneau", 512, 512, 621, (0.26, 0.15, 0.07), 1 / 8, horizontal=False)
    return {
        "sol": mat("taverne_sol", rugo=0.55, image=tex_sol),
        "mur": mat("taverne_mur", rugo=0.75, image=tex_mur),
        "poutre": mat("poutre", (0.02, 0.01, 0.004), rugo=0.7),
        "planche": mat("planche_caisse", (0.06, 0.03, 0.012), rugo=0.75),
        "bois_galion": mat("bois_galion_salle", (0.035, 0.014, 0.005), rugo=0.55),
        "bois_clair": mat("bois_clair_salle", (0.12, 0.06, 0.02), rugo=0.5),
        "chrome_satin": mat("laiton_salle", (0.85, 0.62, 0.32), metal=1.0, rugo=0.3),
        "fer_noir": mat("fer_forge_salle", (0.06, 0.055, 0.05), metal=0.85, rugo=0.45),
        "tonneau": mat("bois_tonneau_salle", rugo=0.6, image=tex_tonneau),
        "os": mat("os_salle", (0.88, 0.82, 0.68), rugo=0.45),
        "noir_creux": mat("noir_creux_salle", (0.01, 0.005, 0.0), rugo=0.9),
        "corde": mat("corde_salle", (0.1, 0.065, 0.028), rugo=0.85),
        "carte": mat("carte_tresor", rugo=0.8, image=tex_carte),
        "cadre": mat("cadre_dore", (0.7, 0.5, 0.2), metal=0.9, rugo=0.35),
        "verre_lanterne": mat("verre_lanterne_salle", (1.0, 0.6, 0.2), rugo=0.1, alpha=0.9, emission=(1.0, 0.55, 0.15), force=8.0),
        "bouteille": mat("bouteille_verte", (0.1, 0.35, 0.12), rugo=0.05, alpha=0.75),
    }


def construire_salle(parent=None):
    M = materiaux()
    racine = vide("SALLE_TAVERNE", (0, 0, 0), parent)
    plan("TAVERNE_SOL", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 0), (4, 0), (4, 4), (0, 4)], M["sol"], racine)
    plan("TAVERNE_MUR_FOND", [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], [(0, 0), (8, 0), (8, 3), (0, 3)], M["mur"], racine)
    plan("TAVERNE_MUR_DROIT", [(2.2, 4, 0), (2.2, -4, 0), (2.2, -4, 3), (2.2, 4, 3)], [(0, 0), (8, 0), (8, 3), (0, 3)], M["mur"], racine)
    for k, x in enumerate((-2.6, -1.3, 0.0, 1.3)):
        boite("TAVERNE_POTEAU_%d" % k, 0.16, 0.16, 3.0, (x, 1.52, 1.5), M["poutre"], racine, biseau=0.01)
    boite("TAVERNE_POUTRE_FOND", 8.0, 0.18, 0.2, (0, 1.5, 2.65), M["poutre"], racine, biseau=0.01)
    boite("TAVERNE_POUTRE_DROITE", 0.18, 8.0, 0.2, (2.12, 0, 2.65), M["poutre"], racine, biseau=0.01)
    boite("TAVERNE_PLINTHE", 8.0, 0.05, 0.14, (0, 1.57, 0.07), M["poutre"], racine)
    boite("TAVERNE_CADRE", 1.06, 0.05, 0.74, (-0.95, 1.57, 1.75), M["cadre"], racine, biseau=0.015)
    plan("TAVERNE_CARTE", [(-1.45, 1.54, 1.42), (-0.45, 1.54, 1.42), (-0.45, 1.54, 2.08), (-1.45, 1.54, 2.08)], [(0, 0), (1, 0), (1, 1), (0, 1)], M["carte"], racine)
    dp.gouvernail("TAVERNE_GOUVERNAIL", (2.13, -0.55, 1.6), 0.42, M, racine, rot=(math.pi / 2, 0, -math.pi / 2))
    dp.ancre("TAVERNE_ANCRE", (0.75, 1.52, 1.55), 1.1, M, racine)
    dp.crane("TAVERNE_CRANE", (1.75, 1.25, 0.9), 0.12, M, racine, rot=(0, 0, -0.5))
    tonneau("TAVERNE_TONNEAU_1", (1.75, 1.25, 0.0), M, racine)
    tonneau("TAVERNE_TONNEAU_2", (1.85, 0.55, 0.0), M, racine, h=0.75, r=0.27)
    tonneau("TAVERNE_TONNEAU_3", (-2.1, 1.15, 0.0), M, racine)
    tonneau("TAVERNE_TONNEAU_4", (1.5, -1.6, 0.3), M, racine, h=0.8, r=0.28, couche=True)
    caisse("TAVERNE_CAISSE_1", (-1.6, 1.2, 0.0), 0.5, M, racine, 0.2)
    caisse("TAVERNE_CAISSE_2", (-1.55, 1.15, 0.5), 0.36, M, racine, -0.3)
    for k in range(3):
        cylindre("TAVERNE_BOUTEILLE_%d" % k, 0.035, 0.22, (-1.68 + k * 0.09, 1.1 + 0.03 * k, 0.86), M["bouteille"], racine, segments=14)
        cylindre("TAVERNE_GOULOT_%d" % k, 0.012, 0.08, (-1.68 + k * 0.09, 1.1 + 0.03 * k, 1.08), M["bouteille"], racine, segments=10)
    spirale = []
    for k in range(120):
        a = k * 0.35
        r = 0.08 + k * 0.0016
        spirale.append((1.3 + r * math.cos(a), 1.05 + r * math.sin(a), 0.02 + (k // 18) * 0.03))
    dp.corde("TAVERNE_CORDAGE", spirale, 0.022, M["corde"], racine, pas=0.06, densite=3)
    for k, (x, y, z) in enumerate(LANTERNES):
        cylindre("TAVERNE_CHAINE_%d" % k, 0.006, 3.0 - z - 0.12, (x, y, z + 0.12), M["fer_noir"], racine, segments=6)
        dp.lanterne("TAVERNE_LANTERNE_%d" % k, (x, y, z - 0.1), M, racine, M["verre_lanterne"], 2.2)
        vide("LUMIERE_TAVERNE_%d" % (k + 1), (x, y, z - 0.02), racine)
    return racine


if __name__ == "__main__":
    gf.remise_a_zero()
    gf.MATS.clear()
    construire_salle()
    gf.exporter(SORTIE_GLB)
    print("Export termine :", SORTIE_GLB)
