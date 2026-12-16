import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
import decor_pirate as dp
import atlas_cyber
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm


def neon(nom, pts, r, m, parent, n=6, seg=10):
    chemin = dp.catmull(pts, n) if len(pts) > 2 else [Vector(p) for p in pts]
    return dp.tube(nom, chemin, r, m, parent, seg=seg)


def plaque_art(nom, contour, z0, z1, cellule, m_art, parent, rotation_uv=0.0):
    u0, v0, u1, v1 = atlas_cyber.uv_cellule(cellule)
    xs = [p[0] for p in contour]
    ys = [p[1] for p in contour]
    cote = max(max(xs) - min(xs), max(ys) - min(ys))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    bm = gf.bm_prisme(contour, z0, z1, biseau=0.0008, segments=1)
    lay = bm.loops.layers.uv.new("UVMap")
    c, s = math.cos(rotation_uv), math.sin(rotation_uv)
    for f in bm.faces:
        for l in f.loops:
            x, y = l.vert.co.x - cx, l.vert.co.y - cy
            x, y = x * c - y * s, x * s + y * c
            u = min(1, max(0, 0.5 + x / cote))
            v = min(1, max(0, 0.5 + y / cote))
            l[lay].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    return objet_bm(nom, bm, m_art, parent)


def panneau(nom, p0, p1, largeur, z_bas, hauteur, cellule, M, parent):
    u0, v0, u1, v1 = atlas_cyber.uv_cellule(cellule)
    a = Vector(p0[:2])
    d = (Vector(p1[:2]) - a).normalized()
    lat = Vector((d.y, -d.x))
    c = a + d * 0.012
    g = vide(nom, (c.x, c.y, 0.0), parent)
    g.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
    bm = bmesh.new()
    e = 0.0018
    w = largeur / 2
    coins = [(-w, -e, z_bas), (w, -e, z_bas), (w, -e, z_bas + hauteur), (-w, -e, z_bas + hauteur)]
    vs = [bm.verts.new(p) for p in coins]
    dos = [bm.verts.new((p[0], e, p[2])) for p in coins]
    bm.faces.new(vs)
    bm.faces.new(list(reversed(dos)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[j], vs[i], dos[i], dos[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lay = bm.loops.layers.uv.new("UVMap")
    bande = (hauteur / largeur) * (v1 - v0)
    vm = (v0 + v1) / 2
    for f in bm.faces:
        for l in f.loops:
            x, z = l.vert.co.x, l.vert.co.z
            l[lay].uv = (u0 + (u1 - u0) * (x + w) / largeur, vm - bande / 2 + bande * (z - z_bas) / hauteur)
    objet_bm(nom + "_ECRAN", bm, M["art_lumineux"], g)
    boite(nom + "_CADRE_H", largeur + 0.004, 0.005, 0.003, (0, 0, z_bas + hauteur + 0.0015), M["noir_mat"], g, biseau=0.0008)
    boite(nom + "_CADRE_B", largeur + 0.004, 0.005, 0.003, (0, 0, z_bas - 0.0015), M["noir_mat"], g, biseau=0.0008)
    for sx in (-1, 1):
        cylindre("%s_MONTANT_%d" % (nom, sx + 1), 0.0022, z_bas + hauteur + 0.004, (sx * (w + 0.002), 0, 0), M["noir_mat"], g, segments=10)
        cylindre("%s_LED_%d" % (nom, sx + 1), 0.0012, hauteur, (sx * (w + 0.002), -0.0022, z_bas), M["neon_cyan"], g, segments=6)
    return g, [tuple(c + lat * sx * (w + 0.002)) for sx in (-1, 1)]


def immeubles(nom, x0, x1, y0, y1, M, parent, graine=5, hmax=0.085, emprise=None):
    rng = np.random.default_rng(graine)
    bm = bmesh.new()
    bm_f = bmesh.new()
    bm_m = bmesh.new()
    x = x0
    while x < x1 - 0.006:
        w = rng.uniform(0.008, 0.016)
        y = y0
        while y < y1 - 0.006:
            dy = rng.uniform(0.008, 0.016)
            cx, cy = x + w / 2, y + dy / 2
            if emprise is None or emprise(cx, cy):
                h = rng.uniform(0.02, hmax) * (0.6 + 0.4 * (cy - y0) / max(1e-6, y1 - y0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, h / 2)) @ Matrix.Diagonal((w * 0.9, dy * 0.9, h, 1)))
                for etage in np.arange(0.006, h - 0.004, 0.0055):
                    if rng.random() < 0.55:
                        cible = bm_f if rng.random() < 0.7 else bm_m
                        bmesh.ops.create_cube(cible, size=1.0, matrix=Matrix.Translation((cx, cy - dy * 0.45 - 0.0003, etage)) @ Matrix.Diagonal((w * 0.7, 0.0008, 0.0018, 1)))
                if rng.random() < 0.3:
                    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0006, radius2=0.0003, depth=0.012, matrix=Matrix.Translation((cx, cy, h + 0.006)))
            y += dy
        x += w
    objet_bm(nom, bm, M["immeuble"], parent)
    objet_bm(nom + "_FENETRES", bm_f, M["neon_cyan"], parent)
    objet_bm(nom + "_FENETRES_M", bm_m, M["neon_magenta"], parent)


def drone(nom, pos, M, parent, echelle=1.0):
    g = vide(nom, pos, parent)
    g.scale = (echelle, echelle, echelle)
    o = sphere(nom + "_CORPS", 0.011, (0, 0, 0), M["carbone"], g, seg=20, anneaux=12)
    o.scale = (1.2, 1.5, 0.55)
    sphere(nom + "_OEIL", 0.004, (0, -0.014, -0.002), M["neon_magenta"], g, seg=12, anneaux=8)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        bx, by = math.cos(a) * 0.026, math.sin(a) * 0.026
        dp.tube("%s_BRAS_%d" % (nom, k), [(math.cos(a) * 0.008, math.sin(a) * 0.008, 0.0), (bx, by, 0.002)], 0.0016, M["carbone"], g, seg=8)
        cylindre("%s_MOTEUR_%d" % (nom, k), 0.0035, 0.004, (bx, by, 0.0), M["chrome_noir"], g, segments=12)
        h = vide("%s_HELICE_%d" % (nom, k), (bx, by, 0.0045), g)
        boite("%s_PALE_%d" % (nom, k), 0.024, 0.0025, 0.0006, (0, 0, 0), M["helice"], h)
        tore("%s_GARDE_%d" % (nom, k), 0.013, 0.0007, (bx, by, 0.0045), M["neon_cyan"], g, seg=24, seg2=6)
    for sx in (-1, 1):
        dp.tube("%s_PATTE_%d" % (nom, sx + 1), [(sx * 0.006, -0.006, -0.004), (sx * 0.008, -0.004, -0.012), (sx * 0.008, 0.008, -0.012)], 0.0008, M["chrome_noir"], g, seg=6)
    return g


def tete_ia(nom, pos, rot_z, M, parent, echelle=1.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot_z)
    g.scale = (echelle, echelle, echelle)
    cylindre(nom + "_COU", 0.004, 0.012, (0, 0, -0.012), M["chrome_noir"], g, segments=12)
    for k in range(3):
        tore("%s_COU_ANNEAU_%d" % (nom, k), 0.0048, 0.0009, (0, 0, -0.010 + k * 0.004), M["neon_cyan"], g, seg=16, seg2=6)
    t = vide(nom + "_TETE", (0, 0, 0.0), g)
    o = gf.objet_bm(nom + "_CRANE", gf.bm_boite(0.026, 0.024, 0.026, (0, 0, 0.012), biseau=0.006, segments=3), M["blindage"], t, lisse=35)
    boite(nom + "_MACHOIRE", 0.018, 0.006, 0.008, (0, -0.011, 0.002), M["chrome_noir"], t, biseau=0.0015)
    boite(nom + "_VISIERE", 0.022, 0.003, 0.006, (0, -0.0125, 0.015), M["visiere"], t, biseau=0.0012)
    for sx in (-1, 1):
        cylindre("%s_OREILLE_%d" % (nom, sx + 1), 0.005, 0.004, (sx * 0.013, 0, 0.012), M["chrome_noir"], t, segments=16, axe="X")
        tore("%s_OREILLE_LED_%d" % (nom, sx + 1), 0.004, 0.0007, (sx * 0.0155, 0, 0.012), M["neon_magenta"], t, seg=16, seg2=6)
        bpy.data.objects["%s_OREILLE_LED_%d" % (nom, sx + 1)].rotation_euler = (0, math.pi / 2, 0)
    cylindre(nom + "_ANTENNE", 0.0007, 0.014, (0.006, 0.004, 0.024), M["chrome_noir"], t, segments=6)
    sphere(nom + "_ANTENNE_LED", 0.0016, (0.006, 0.004, 0.039), M["neon_magenta"], t, seg=10, anneaux=6)
    for k in range(4):
        boite("%s_GRILLE_%d" % (nom, k), 0.0012, 0.0008, 0.005, (-0.0045 + k * 0.003, -0.0142, 0.002), M["neon_cyan"], t)
    return g


def tube_lock(nom, pts, r, M, parent):
    neon(nom, pts, r, M["tube_verre"], parent, n=8, seg=20)
    for k, p in enumerate((pts[0], pts[-1])):
        sphere("%s_BOUCHON_%d" % (nom, k), r * 1.15, p, M["chrome_noir"], parent, seg=16, anneaux=8)
    chemin = dp.catmull(pts, 8)
    tang, nrm, bnm = dp.reperes(chemin)
    for k in range(1, len(chemin) - 1, 5):
        bm = bmesh.new()
        mtx = Matrix.Translation(chemin[k]) @ tang[k].to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=r * 1.12, radius2=r * 1.12, depth=0.002, matrix=mtx)
        objet_bm("%s_BAGUE_%d" % (nom, k), bm, M["neon_magenta"], parent)


def noyau(nom, centre, r, M, parent, decalage=0.0):
    u0, v0, u1, v1 = atlas_cyber.uv_cellule("noyau")
    x, y = centre
    bm = bmesh.new()
    n = 48
    c = bm.verts.new((0, 0, 0))
    bord = [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    lay = bm.loops.layers.uv.new("UVMap")
    for k in range(n):
        f = bm.faces.new((c, bord[k], bord[(k + 1) % n]))
        for l in f.loops:
            l[lay].uv = (u0 + (u1 - u0) * (0.5 + l.vert.co.x / (2 * r)), v0 + (v1 - v0) * (0.5 + l.vert.co.y / (2 * r)))
    g = vide(nom, (x, y, 0.0003), parent)
    objet_bm(nom + "_DISQUE", bm, M["art_lumineux"], g)
    tore(nom + "_BAGUE", r + 0.0012, 0.0012, (x, y, 0.0008), M["chrome_noir"], parent, seg=48, seg2=6)
    for k in range(3):
        a = math.pi / 2 + decalage + k * 2 * math.pi / 3
        px, py = x + math.cos(a) * (r + 0.012), y + math.sin(a) * (r + 0.012)
        cylindre("%s_PYLONE_%d" % (nom, k), 0.0032, 0.016, (px, py, 0), M["chrome_noir"], parent, segments=10)
        sphere("%s_PYLONE_LED_%d" % (nom, k), 0.0028, (px, py, 0.017), M["neon_magenta"], parent, seg=10, anneaux=6)
    return g


def cable(nom, a, b, affaissement, r, m, parent):
    a, b = Vector(a), Vector(b)
    pts = []
    for k in range(13):
        t = k / 12
        p = a.lerp(b, t)
        p.z -= affaissement * 4 * t * (1 - t)
        pts.append(p)
    return dp.tube(nom, pts, r, m, parent, seg=6)
