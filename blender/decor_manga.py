import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
import decor_pirate as dp
from generer_flipper import vide, boite, cylindre, tore, sphere, objet_bm


def effile(a, b):
    return lambda t: a + (b - a) * t


def toit(nom, cx, cy, z, w, d, h, debord, m, parent):
    bm = bmesh.new()
    w2, d2 = w / 2 + debord, d / 2 + debord
    bas = [bm.verts.new((cx + sx * w2, cy + sy * d2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    coin = [bm.verts.new((cx + sx * (w2 + debord * 0.6), cy + sy * (d2 + debord * 0.6), z + h * 0.25)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    haut = [bm.verts.new((cx + sx * w * 0.12, cy + sy * d * 0.12, z + h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(bas)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bas[i], bas[j], coin[j], coin[i]))
        bm.faces.new((coin[i], coin[j], haut[j], haut[i]))
    bm.faces.new(haut)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm, m, parent)


def pagode(nom, x, y, etages, e, M, parent, rot=0.0):
    g = vide(nom, (x, y, 0.0), parent)
    g.rotation_euler = (0, 0, rot)
    z = 0.0
    w = 0.020 * e
    boite(nom + "_SOCLE", w * 1.3, w * 1.3, 0.004 * e, (0, 0, 0.002 * e), M["pierre"], g)
    z = 0.004 * e
    for k in range(etages):
        h = 0.012 * e * (1 - k * 0.08)
        boite("%s_ETAGE_%d" % (nom, k), w, w, h, (0, 0, z + h / 2), M["bois_rouge"], g)
        boite("%s_FENETRE_%d" % (nom, k), w * 0.5, w * 1.02, h * 0.45, (0, 0, z + h * 0.5), M["lanterne_papier"], g)
        z += h
        toit("%s_TOIT_%d" % (nom, k), 0, 0, z, w, w, 0.006 * e, 0.005 * e, M["tuile"], g)
        z += 0.0035 * e
        w *= 0.84
    cylindre(nom + "_FLECHE", 0.0008 * e, 0.016 * e, (0, 0, z), M["or"], g, segments=8)
    for k in range(4):
        tore("%s_ANNEAU_%d" % (nom, k), 0.0016 * e, 0.0004 * e, (0, 0, z + 0.003 * e + k * 0.003 * e), M["or"], g, seg=12, seg2=4)
    return g


def arbre_sakura(nom, x, y, h, M, parent, graine=1):
    rng = np.random.default_rng(graine)
    g = vide(nom, (x, y, 0.0), parent)
    tronc = [(0, 0, 0), (rng.uniform(-0.004, 0.004), rng.uniform(-0.004, 0.004), h * 0.45), (rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), h * 0.8)]
    dp.tube(nom + "_TRONC", dp.catmull(tronc, 4), effile(h * 0.07, h * 0.035), M["ecorce"], g, seg=8)
    bm = bmesh.new()
    bm2 = bmesh.new()
    for k in range(9):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.0, h * 0.35)
        c = Vector((math.cos(a) * r, math.sin(a) * r, h * rng.uniform(0.75, 1.05)))
        rr = h * rng.uniform(0.18, 0.28)
        cible = bm if k % 3 else bm2
        bmesh.ops.create_icosphere(cible, subdivisions=2, radius=rr, matrix=Matrix.Translation(c) @ Matrix.Diagonal((1.0, 1.0, 0.75, 1.0)))
    for v in bm.verts:
        v.co += v.normal * 0.0
    objet_bm(nom + "_FLEURS", bm, M["sakura"], g, lisse=40)
    objet_bm(nom + "_FLEURS_2", bm2, M["sakura_clair"], g, lisse=40)
    return g


def torii(nom, pos, larg, haut, M, parent, rot=0.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    r = larg * 0.045
    for sx in (-1, 1):
        cylindre("%s_PILIER_%d" % (nom, sx + 1), r, haut, (sx * larg * 0.36, 0, 0), M["bois_rouge"], g, segments=12, r2=r * 0.85)
        cylindre("%s_PIED_%d" % (nom, sx + 1), r * 1.25, haut * 0.08, (sx * larg * 0.36, 0, 0), M["chrome_noir"], g, segments=12)
    boite(nom + "_NUKI", larg * 0.95, r * 1.2, r * 1.5, (0, 0, haut * 0.76), M["bois_rouge"], g)
    boite(nom + "_KASAGI", larg * 1.12, r * 2.0, r * 1.6, (0, 0, haut * 0.98), M["bois_rouge"], g, biseau=r * 0.2)
    boite(nom + "_TOIT", larg * 1.2, r * 2.4, r * 1.0, (0, 0, haut * 0.98 + r * 1.3), M["carbone"], g, biseau=r * 0.2)
    boite(nom + "_PLAQUE", r * 2.2, r * 0.8, haut * 0.17, (0, -r * 0.4, haut * 0.86), M["carbone"], g)
    return g


def lanterne(nom, pos, M, parent, echelle=1.0, fil=0.0):
    g = vide(nom, pos, parent)
    g.scale = (echelle, echelle, echelle)
    sphere(nom + "_PAPIER", 0.012, (0, 0, 0), M["lanterne_papier"], g, seg=20, anneaux=12, echelle_z=1.3)
    for k in range(5):
        z = -0.011 + k * 0.0055
        rr = 0.012 * math.sqrt(max(0.0, 1 - (z / 0.0156) ** 2)) + 0.0002
        tore("%s_COTE_%d" % (nom, k), rr, 0.00035, (0, 0, z), M["carbone"], g, seg=24, seg2=4)
    cylindre(nom + "_HAUT", 0.0055, 0.003, (0, 0, 0.0145), M["carbone"], g, segments=16)
    cylindre(nom + "_BAS", 0.0055, 0.003, (0, 0, -0.0175), M["carbone"], g, segments=16)
    boite(nom + "_BANDE", 0.0008, 0.0245, 0.012, (0, 0, -0.002), M["carbone"], g)
    for k in range(3):
        dp.tube("%s_GLAND_%d" % (nom, k), [(0.002 * (k - 1), 0, -0.018), (0.003 * (k - 1), 0, -0.028)], 0.0005, M["or"], g, seg=4)
    if fil > 0:
        cylindre(nom + "_FIL", 0.0004, fil, (0, 0, 0.0165), M["carbone"], g, segments=6)
    return g


def tete_dragon(nom, pos, rot_z, M, parent, echelle=1.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot_z)
    g.scale = (echelle, echelle, echelle)
    cou = [(0.0, 0.010, -0.050), (0.0, 0.012, -0.030), (0.0, 0.006, -0.012), (0.0, 0.0, 0.0)]
    dp.tube(nom + "_COU", dp.catmull(cou, 4), effile(0.0075, 0.0065), M["ecaille"], g, seg=12)
    for k in range(4):
        z = -0.044 + k * 0.011
        sphere("%s_CRETE_COU_%d" % (nom, k), 0.0032, (0, 0.016, z), M["criniere"], g, seg=8, anneaux=6, echelle_z=1.6)
    t = vide(nom + "_TETE", (0, 0, 0.0), g)
    o = gf.objet_bm(nom + "_CRANE", gf.bm_boite(0.020, 0.022, 0.016, (0, 0.002, 0.008), biseau=0.005, segments=3), M["ecaille"], t, lisse=35)
    gf.objet_bm(nom + "_MUSEAU", gf.bm_boite(0.015, 0.020, 0.009, (0, -0.016, 0.006), biseau=0.003, segments=2), M["ecaille"], t, lisse=35)
    gf.objet_bm(nom + "_MACHOIRE", gf.bm_boite(0.013, 0.018, 0.004, (0, -0.014, -0.0005), biseau=0.0015, segments=2), M["ecaille_ventre"], t, lisse=35)
    for k in range(5):
        x = -0.0045 + k * 0.00225
        cylindre("%s_DENT_%d" % (nom, k), 0.0006, 0.0022, (x, -0.023, 0.0012), M["corne"], t, segments=6, r2=0.0001)
    sphere(nom + "_NARINE_G", 0.0015, (-0.004, -0.026, 0.0095), M["carbone"], t, seg=8, anneaux=6)
    sphere(nom + "_NARINE_D", 0.0015, (0.004, -0.026, 0.0095), M["carbone"], t, seg=8, anneaux=6)
    for sx in (-1, 1):
        sphere("%s_YEUX_%d" % (nom, sx + 1), 0.0026, (sx * 0.0072, -0.007, 0.0135), M["yeux"], t, seg=12, anneaux=8)
        boite("%s_SOURCIL_%d" % (nom, sx + 1), 0.008, 0.003, 0.002, (sx * 0.0072, -0.006, 0.0165), M["ecaille_sombre"], t)
        bpy.data.objects["%s_SOURCIL_%d" % (nom, sx + 1)].rotation_euler = (0, sx * 0.35, 0)
        dp.tube("%s_CORNE_%d" % (nom, sx + 1), dp.catmull([(sx * 0.006, 0.006, 0.015), (sx * 0.010, 0.014, 0.024), (sx * 0.012, 0.026, 0.030)], 4), effile(0.0024, 0.0004), M["corne"], t, seg=8)
        dp.tube("%s_MOUSTACHE_%d" % (nom, sx + 1), dp.catmull([(sx * 0.006, -0.024, 0.006), (sx * 0.018, -0.028, 0.004), (sx * 0.028, -0.020, 0.0), (sx * 0.034, -0.010, -0.006)], 4), effile(0.0008, 0.0002), M["or"], t, seg=5)
        for k in range(3):
            sphere("%s_CRINIERE_%d_%d" % (nom, sx + 1, k), 0.0042, (sx * (0.010 + k * 0.001), 0.010 + k * 0.004, 0.006 - k * 0.003), M["criniere"], t, seg=8, anneaux=6)
    return g


def masque_oni(nom, m_peau, M, parent):
    for sx in (-1, 1):
        cylindre("%s_CORNE_%d" % (nom, sx + 1), 0.0018, 0.006, (sx * 0.0065, 0.0, 0.012), M["corne"], parent, segments=8, r2=0.0003)
        boite("%s_OEIL_%d" % (nom, sx + 1), 0.0055, 0.0008, 0.003, (sx * 0.0045, -0.0029, 0.004), M["yeux_oni"], parent)
        boite("%s_SOURCIL_%d" % (nom, sx + 1), 0.006, 0.0009, 0.0014, (sx * 0.0045, -0.003, 0.0075), M["carbone"], parent)
        bpy.data.objects["%s_SOURCIL_%d" % (nom, sx + 1)].rotation_euler = (0, sx * 0.4, 0)
    boite(nom + "_BOUCHE", 0.012, 0.0008, 0.0035, (0, -0.0029, -0.004), M["carbone"], parent)
    for k in range(2):
        boite("%s_CROC_%d" % (nom, k), 0.0016, 0.0009, 0.003, ((k - 0.5) * 0.007, -0.0031, -0.0035), M["corne"], parent)


def katana(nom, a, b, z, M, parent):
    a, b = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
    d = (b - a)
    L = d.length
    g = vide(nom, tuple(a), parent)
    g.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    bm = bmesh.new()
    lame = [(L * 0.25, -0.0012), (L * 0.97, -0.0010), (L, 0.0008), (L * 0.25, 0.0014)]
    vs = [bm.verts.new((x, y, 0.0)) for x, y in lame]
    vs2 = [bm.verts.new((x, y, 0.0009)) for x, y in lame]
    bm.faces.new(vs)
    bm.faces.new(list(reversed(vs2)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[i], vs[j], vs2[j], vs2[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm(nom + "_LAME", bm, M["chrome"], g)
    boite(nom + "_POIGNEE", L * 0.22, 0.0028, 0.0024, (L * 0.11, 0, 0.0005), M["carbone"], g)
    for k in range(6):
        boite("%s_TRESSE_%d" % (nom, k), 0.0012, 0.003, 0.0026, (L * (0.02 + k * 0.035), 0, 0.0005), M["or"], g)
    cylindre(nom + "_TSUBA", 0.0042, 0.0012, (L * 0.235, 0, 0.0005), M["or"], g, segments=12, axe="X")
    return g
