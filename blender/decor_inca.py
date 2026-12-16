import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
import decor_pirate as dp
from generer_flipper import vide, boite, cylindre, tore, sphere, objet_bm, prisme


def effile(a, b):
    return lambda t: a + (b - a) * t


def maconnerie(nom, w, d, h, centre, M, parent, rangs=4, graine=1, m=None, m2=None):
    rng = np.random.default_rng(graine)
    m = m or M["pierre"]
    m2 = m2 or M["pierre_claire"]
    cx, cy, z0 = centre
    hr = h / rangs
    for r in range(rangs):
        x = -w / 2
        k = 0
        while x < w / 2 - 1e-4:
            lw = min(w / 2 - x, w * rng.uniform(0.18, 0.32))
            if w / 2 - x - lw < w * 0.08:
                lw = w / 2 - x
            boite("%s_%d_%d" % (nom, r, k), lw - 0.0004, d, hr - 0.0004, (cx + x + lw / 2, cy, z0 + r * hr + hr / 2),
                  m if (r + k) % 3 else m2, parent, biseau=min(0.0012, hr * 0.15), segments=1)
            x += lw
            k += 1


def trapeze(nom, cx, cz, w_bas, w_haut, h, y, ep, m, parent):
    bm = bmesh.new()
    pts = [(cx - w_bas / 2, cz), (cx + w_bas / 2, cz), (cx + w_haut / 2, cz + h), (cx - w_haut / 2, cz + h)]
    av = [bm.verts.new((x, y - ep / 2, z)) for x, z in pts]
    ar = [bm.verts.new((x, y + ep / 2, z)) for x, z in pts]
    bm.faces.new(av)
    bm.faces.new(list(reversed(ar)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((av[j], av[i], ar[i], ar[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm, m, parent)


def toit_chaume(nom, w, d, h, z, M, parent):
    bm = bmesh.new()
    w2, d2 = w / 2, d / 2
    bas = [bm.verts.new((sx * w2, sy * d2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a = bm.verts.new((-w2 * 0.45, 0, z + h))
    b = bm.verts.new((w2 * 0.45, 0, z + h))
    bm.faces.new(list(reversed(bas)))
    bm.faces.new((bas[0], bas[1], b, a))
    bm.faces.new((bas[2], bas[3], a, b))
    bm.faces.new((bas[1], bas[2], b))
    bm.faces.new((bas[3], bas[0], a))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm, M["chaume"], parent)


def temple(nom, pos, rot, w, d, h, M, parent, portes=3, toit=True, graine=4):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    boite(nom + "_SOCLE", w * 1.08, d * 1.15, h * 0.08, (0, 0, h * 0.04), M["pierre_sombre"], g, biseau=0.0008, segments=1)
    maconnerie(nom + "_MUR", w, d, h * 0.92, (0, 0, h * 0.08), M, g, rangs=5, graine=graine)
    for k in range(portes):
        x = (k - (portes - 1) / 2) * w / (portes + 0.4)
        grande = portes % 2 == 1 and k == portes // 2
        hh = h * (0.62 if grande else 0.38)
        zb = h * (0.08 if grande else 0.36)
        trapeze("%s_PORTE_%d" % (nom, k), x, zb, w * 0.17, w * 0.12, hh, -d / 2 - 0.0002, 0.0012, M["ombre"], g)
        trapeze("%s_LINTEAU_%d" % (nom, k), x, zb + hh, w * 0.16, w * 0.16, h * 0.05, -d / 2 - 0.0006, 0.0016, M["pierre_claire"], g)
    if toit:
        toit_chaume(nom + "_TOIT", w * 1.1, d * 1.2, h * 0.55, h, M, g)
    return g


def terrasses(nom, x, y, w, d, niveaux, h, M, parent, rot=0.0, decal=None):
    g = vide(nom, (x, y, 0.0), parent)
    g.rotation_euler = (0, 0, rot)
    decal = decal if decal is not None else d / (niveaux + 1)
    for k in range(niveaux):
        dd = d - k * decal
        yy = k * decal / 2
        boite("%s_MUR_%d" % (nom, k), w - k * 0.002, dd, h, (0, yy, h * (k + 0.5)), M["pierre"], g, biseau=0.0006, segments=1)
        boite("%s_HERBE_%d" % (nom, k), w - k * 0.002 - 0.001, dd - 0.002, h * 0.18, (0, yy + 0.0005, h * (k + 1) + 0.0002), M["herbe"], g, segments=1)
    return g


def lama(nom, pos, rot, e, M, parent, m_laine=None):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    g.scale = (e, e, e)
    m_laine = m_laine or M["laine"]
    sphere(nom + "_CORPS", 0.010, (0, 0, 0.022), m_laine, g, seg=16, anneaux=10, echelle_z=0.75).scale = (0.75, 1.45, 0.75)
    for k, (x, y) in enumerate(((-0.005, 0.009), (0.005, 0.009), (-0.005, -0.009), (0.005, -0.009))):
        cylindre("%s_PATTE_%d" % (nom, k), 0.0018, 0.019, (x, y, 0.0), m_laine, g, segments=8, r2=0.0014)
        cylindre("%s_SABOT_%d" % (nom, k), 0.0019, 0.0025, (x, y, 0.0), M["ombre"], g, segments=8)
    dp.tube(nom + "_COU", dp.catmull([(0, -0.012, 0.024), (0, -0.016, 0.036), (0, -0.017, 0.046)], 3), effile(0.0042, 0.0032), m_laine, g, seg=10)
    t = vide(nom + "_TETE", (0, -0.018, 0.049), g)
    sphere(nom + "_CRANE", 0.0048, (0, 0, 0), m_laine, t, seg=12, anneaux=8).scale = (0.9, 1.0, 0.95)
    sphere(nom + "_MUSEAU", 0.003, (0, -0.005, -0.0012), m_laine, t, seg=10, anneaux=6).scale = (0.9, 1.2, 0.85)
    sphere(nom + "_NEZ", 0.0011, (0, -0.0083, -0.0008), M["ombre"], t, seg=8, anneaux=6)
    for sx in (-1, 1):
        cylindre("%s_OREILLE_%d" % (nom, sx + 1), 0.0013, 0.0075, (sx * 0.0028, 0.001, 0.0035), m_laine, t, segments=8, r2=0.0004)
        sphere("%s_OEIL_%d" % (nom, sx + 1), 0.0008, (sx * 0.0035, -0.0035, 0.0012), M["ombre"], t, seg=8, anneaux=6)
        sphere("%s_POMPON_%d" % (nom, sx + 1), 0.0014, (sx * 0.0028, 0.001, 0.0108), (M["laine_rouge"], M["or"])[sx > 0], t, seg=8, anneaux=6)
    boite(nom + "_TAPIS", 0.016, 0.011, 0.0012, (0, 0, 0.0295), M["tissu"], g, biseau=0.0004)
    for sx in (-1, 1):
        boite("%s_TAPIS_PAN_%d" % (nom, sx + 1), 0.0012, 0.011, 0.008, (sx * 0.0078, 0, 0.0255), M["tissu"], g)
    dp.tube(nom + "_QUEUE", [(0, 0.014, 0.025), (0, 0.017, 0.021)], 0.0018, m_laine, g, seg=8)
    return g


def condor(nom, pos, rot, e, M, parent, ouvert=1.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot)
    g.scale = (e, e, e)
    sphere(nom + "_CORPS", 0.008, (0, 0, 0), M["plume"], g, seg=16, anneaux=10).scale = (0.8, 1.5, 0.75)
    tore(nom + "_COLLERETTE", 0.0045, 0.0018, (0, -0.010, 0.002), M["plume_blanche"], g, seg=16, seg2=8)
    t = vide(nom + "_TETE", (0, -0.013, 0.0045), g)
    sphere(nom + "_CRANE", 0.0035, (0, 0, 0), M["peau_condor"], t, seg=12, anneaux=8)
    sphere(nom + "_CRETE", 0.002, (0, -0.0005, 0.003), M["peau_condor"], t, seg=8, anneaux=6).scale = (0.5, 1.4, 1.0)
    dp.tube(nom + "_BEC", dp.catmull([(0, -0.003, 0.0005), (0, -0.0065, 0.0), (0, -0.0078, -0.0022)], 3), effile(0.0013, 0.0003), M["corne"], t, seg=8)
    for sx in (-1, 1):
        sphere("%s_OEIL_%d" % (nom, sx + 1), 0.0007, (sx * 0.0023, -0.0018, 0.001), M["yeux_or"], t, seg=8, anneaux=6)
        a = vide("%s_AILE_%d" % (nom, sx + 1), (sx * 0.004, -0.002, 0.002), g)
        a.rotation_euler = (0, sx * -0.25 * ouvert, 0)
        bm = bmesh.new()
        contour = [(0.0, -0.004), (0.020, -0.007), (0.040, -0.006), (0.052, -0.002), (0.050, 0.002), (0.045, 0.0015), (0.044, 0.005),
                   (0.038, 0.004), (0.036, 0.008), (0.030, 0.006), (0.026, 0.010), (0.012, 0.008), (0.0, 0.006)]
        haut = [bm.verts.new((sx * x, y, 0.0009)) for x, y in contour]
        bas = [bm.verts.new((sx * x, y, -0.0009)) for x, y in contour]
        bm.faces.new(haut)
        bm.faces.new(list(reversed(bas)))
        n = len(contour)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((haut[i], haut[j], bas[j], bas[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        objet_bm("%s_AILE_%d_PLUMES" % (nom, sx + 1), bm, M["plume"], a)
        boite("%s_AILE_%d_BANDE" % (nom, sx + 1), 0.026, 0.003, 0.0021, (sx * 0.024, -0.002, 0.0), M["plume_blanche"], a)
    dp.tube(nom + "_QUEUE", [(0, 0.010, 0.0), (0, 0.018, -0.001)], effile(0.003, 0.0045), M["plume"], g, seg=8)
    return g


def soleil_or(nom, pos, r, M, parent, rayons=16, ep=0.003, rot=(0, 0, 0), visage=True, m=None, m2=None):
    g = vide(nom, pos, parent)
    g.rotation_euler = rot
    m = m or M["or"]
    m2 = m2 or M["or_sombre"]
    cylindre(nom + "_DISQUE", r, ep, (0, 0, 0), m, g, segments=48)
    tore(nom + "_BORD", r * 0.98, ep * 0.45, (0, 0, ep), m2, g, seg=48, seg2=6)
    tore(nom + "_ANNEAU", r * 0.7, ep * 0.3, (0, 0, ep), m2, g, seg=40, seg2=6)
    for k in range(rayons):
        a = 2 * math.pi * k / rayons
        L = r * (0.75 if k % 2 == 0 else 0.5)
        larg = r * 0.22
        pts = [(math.cos(a - 0.5 * larg / r) * r * 0.95, math.sin(a - 0.5 * larg / r) * r * 0.95), (math.cos(a) * (r + L), math.sin(a) * (r + L)),
               (math.cos(a + 0.5 * larg / r) * r * 0.95, math.sin(a + 0.5 * larg / r) * r * 0.95)]
        prisme("%s_RAYON_%d" % (nom, k), pts, ep * 0.1, ep * 0.9, m if k % 2 == 0 else m2, g, lisse=None)
    if visage:
        for sx in (-1, 1):
            boite("%s_OEIL_%d" % (nom, sx + 1), r * 0.22, r * 0.09, ep * 0.6, (sx * r * 0.3, r * 0.18, ep * 1.1), M["ombre"], g)
            boite("%s_SOURCIL_%d" % (nom, sx + 1), r * 0.3, r * 0.05, ep * 0.6, (sx * r * 0.3, r * 0.35, ep * 1.1), m2, g)
        boite(nom + "_NEZ", r * 0.12, r * 0.3, ep * 0.8, (0, -0.02 * r, ep * 1.2), m2, g)
        boite(nom + "_BOUCHE", r * 0.5, r * 0.08, ep * 0.6, (0, -r * 0.38, ep * 1.1), M["ombre"], g)
    return g


def montagne(nom, x, y, rb, h, M, parent, graine=3, pic=0.25, m=None, m_neige=None):
    rng = np.random.default_rng(graine)
    bm = bmesh.new()
    n = 28
    anneaux = 7
    rangs = []
    for j in range(anneaux):
        t = j / (anneaux - 1)
        rr = rb * (1 - t) ** 1.25 * (1 + 0.12 * rng.uniform(-1, 1))
        z = h * t
        decx = pic * rb * t
        rang = []
        for k in range(n):
            a = 2 * math.pi * k / n
            bruit = 1 + 0.18 * math.sin(a * 3 + graine) + 0.1 * rng.uniform(-1, 1)
            rang.append(bm.verts.new((decx + math.cos(a) * rr * bruit, math.sin(a) * rr * bruit * 0.8, z)))
        rangs.append(rang)
    sommet = bm.verts.new((pic * rb, 0, h * 1.04))
    for j in range(anneaux - 1):
        for k in range(n):
            kk = (k + 1) % n
            bm.faces.new((rangs[j][k], rangs[j][kk], rangs[j + 1][kk], rangs[j + 1][k]))
    for k in range(n):
        bm.faces.new((rangs[-1][k], rangs[-1][(k + 1) % n], sommet))
    bm.faces.new(list(reversed(rangs[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = objet_bm(nom, bm, m or M["montagne"], parent, lisse=50)
    o.location = (x, y, 0.0)
    return o


def intihuatana(nom, pos, e, M, parent):
    g = vide(nom, pos, parent)
    g.scale = (e, e, e)
    boite(nom + "_BASE", 0.030, 0.020, 0.008, (0, 0, 0.004), M["pierre"], g, biseau=0.001)
    boite(nom + "_MARCHE", 0.022, 0.016, 0.006, (0.002, 0, 0.011), M["pierre_claire"], g, biseau=0.001)
    trapeze(nom + "_GNOMON", 0.004, 0.014, 0.009, 0.006, 0.014, 0.0, 0.007, M["pierre_claire"], g)
    return g


def tumi(nom, a, b, z, M, parent):
    a, b = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
    d = (b - a)
    L = d.length
    g = vide(nom, tuple(a), parent)
    g.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    boite(nom + "_MANCHE", L * 0.7, 0.004, 0.0025, (L * 0.35, 0, 0.0), M["or"], g, biseau=0.0006)
    for k in range(5):
        boite("%s_ANNEAU_%d" % (nom, k), 0.0016, 0.0048, 0.003, (L * (0.12 + k * 0.1), 0, 0.0), M["turquoise"], g)
    bm = bmesh.new()
    contour = [(L * 0.7, -0.0025), (L * 0.84, -0.0035), (L, -0.012), (L * 1.02, 0.0), (L, 0.012), (L * 0.84, 0.0035), (L * 0.7, 0.0025)]
    h = [bm.verts.new((x, y, 0.0007)) for x, y in contour]
    l = [bm.verts.new((x, y, -0.0007)) for x, y in contour]
    bm.faces.new(h)
    bm.faces.new(list(reversed(l)))
    for i in range(len(contour)):
        j = (i + 1) % len(contour)
        bm.faces.new((h[i], h[j], l[j], l[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm(nom + "_LAME", bm, M["or"], g)
    soleil_or(nom + "_TETE", (0.0, 0.0, 0.0), 0.0055, M, g, rayons=10, ep=0.0015, rot=(math.pi / 2, 0, -math.pi / 2), visage=False)
    return g


def idole(nom, M, parent):
    for sx in (-1, 1):
        boite("%s_OEIL_%d" % (nom, sx + 1), 0.0055, 0.0008, 0.0026, (sx * 0.0045, -0.0029, 0.005), M["turquoise"], parent)
        boite("%s_OREILLE_%d" % (nom, sx + 1), 0.0018, 0.003, 0.008, (sx * 0.0118, 0.0, 0.002), M["or_sombre"], parent)
    boite(nom + "_NEZ", 0.003, 0.0012, 0.006, (0, -0.0031, 0.0005), M["or_sombre"], parent)
    boite(nom + "_BOUCHE", 0.010, 0.0008, 0.0018, (0, -0.0029, -0.0055), M["ombre"], parent)
    for k in range(5):
        boite("%s_COIFFE_%d" % (nom, k), 0.0028, 0.0012, 0.005, ((k - 2) * 0.0045, -0.0006, 0.0145 + (2 - abs(k - 2)) * 0.0012), (M["turquoise"], M["laine_rouge"])[k % 2], parent)
