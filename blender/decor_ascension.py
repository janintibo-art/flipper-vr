import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

import generer_flipper as gf
from generer_flipper import vide, objet_bm, lier

M = {}
ga = None
rng = random.Random(7)


def monde(x, y, z=None):
    if z is None:
        z = -ga.H_SOL
    return ga.monde(x, y, z)


def boite(bm, sx, sy, sz, c, rotz=0.0):
    ga.bm_ajout_boite(bm, sx, sy, sz, c, rotz)


def cyl(bm, r, h, c, seg=10, r2=None):
    ga.bm_ajout_cylindre(bm, r, h, c, seg, r2)


def toit(bm, sx, sy, h, c, rotz=0.0):
    x, y, z = c
    pts = [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0), (0, -sy / 2, h), (0, sy / 2, h)]
    rot = Matrix.Rotation(rotz, 3, "Z")
    vs = [bm.verts.new(rot @ Vector(p) + Vector((x, y, z))) for p in pts]
    for f in ((0, 1, 2, 3), (0, 4, 1), (3, 2, 5), (0, 3, 5, 4), (1, 4, 5, 2)):
        bm.faces.new([vs[i] for i in f])


class Lot:
    def __init__(self, nom, parent):
        self.nom = nom
        self.parent = parent
        self.bms = {}

    def bm(self, cle):
        if cle not in self.bms:
            self.bms[cle] = bmesh.new()
        return self.bms[cle]

    def fin(self, echelles=None):
        echelles = echelles or {}
        for cle, bm in self.bms.items():
            if len(bm.verts) == 0:
                bm.free()
                continue
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ga.uv_boite(bm, echelles.get(cle, 1.0))
            objet_bm("%s_%s" % (self.nom, cle.upper()), bm, M[cle], self.parent, lisse=30)
        self.bms = {}


def maison(lot, p, rotz, taille=1.0):
    sx, sy, sz = 1.6 * taille, 1.1 * taille, 1.0 * taille
    c = Vector(p)
    rot = Matrix.Rotation(rotz, 3, "Z")
    boite(lot.bm("crepi"), sx, sy, sz, c + Vector((0, 0, sz / 2)), rotz)
    for dx in (-0.5, 0.0, 0.5):
        o = rot @ Vector((dx * sx * 0.98, 0, 0))
        boite(lot.bm("bois_sombre"), 0.07, sy + 0.02, sz, c + o + Vector((0, 0, sz / 2)), rotz)
    boite(lot.bm("bois_sombre"), sx + 0.02, sy + 0.02, 0.07, c + Vector((0, 0, sz * 0.55)), rotz)
    toit(lot.bm("tuiles"), sx + 0.25, sy + 0.25, 0.75 * taille, c + Vector((0, 0, sz)), rotz + math.pi / 2)
    o = rot @ Vector((sx * 0.25, sy * 0.1, 0))
    boite(lot.bm("pierre"), 0.18, 0.18, 0.6 * taille, c + o + Vector((0, 0, sz + 0.45 * taille)), rotz)


def arbre(lot, p, h=1.0, sapin=True):
    c = Vector(p)
    cyl(lot.bm("tronc"), 0.06 * h, 0.5 * h, c, 6)
    cle = "feuillage" if rng.random() < 0.5 else "feuillage_clair"
    if sapin:
        for k in range(3):
            cyl(lot.bm(cle), (0.55 - k * 0.13) * h, 0.65 * h, c + Vector((0, 0, (0.35 + k * 0.38) * h)), 7, 0.0)
    else:
        g = bmesh.ops.create_icosphere(lot.bm(cle), subdivisions=1, radius=0.55 * h)
        for v in g["verts"]:
            v.co = Vector((v.co.x, v.co.y, v.co.z * 0.85)) + c + Vector((0, 0, 0.95 * h))


def tour(lot, p, r, h, couleur_drapeau=None, toit_pointu=True):
    c = Vector(p)
    cyl(lot.bm("pierre"), r, h, c, 14)
    cyl(lot.bm("pierre"), r * 1.12, 0.12 * r / 0.3, c + Vector((0, 0, h)), 14)
    n = 8
    for k in range(n):
        a = 2 * math.pi * k / n
        boite(lot.bm("pierre"), r * 0.35, r * 0.25, r * 0.4, c + Vector((math.cos(a) * r * 1.02, math.sin(a) * r * 1.02, h + 0.12 * r / 0.3 + r * 0.2)), a)
    if toit_pointu:
        cyl(lot.bm("tuiles"), r * 1.2, r * 2.6, c + Vector((0, 0, h + 0.12 * r / 0.3)), 14, 0.0)
        sommet = h + 0.12 * r / 0.3 + r * 2.6
    else:
        sommet = h + r * 0.6
    if couleur_drapeau:
        cyl(lot.bm("bois_sombre"), 0.015 * r / 0.2, r * 1.6, c + Vector((0, 0, sommet - 0.05)), 6)
        boite(lot.bm(couleur_drapeau), r * 0.9, 0.01, r * 0.5, c + Vector((r * 0.45, 0, sommet + r * 1.3)))
    for k in range(3):
        a = rng.random() * 2 * math.pi
        z = h * (0.3 + 0.2 * k)
        boite(lot.bm("bois_sombre"), r * 0.12, r * 0.12, r * 0.3, c + Vector((math.cos(a) * r, math.sin(a) * r, z)), a)


def mur_crenele(lot, a, b, h, ep=0.5):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    ang = math.atan2(d.y, d.x)
    m = (a + b) / 2
    boite(lot.bm("pierre"), L, ep, h, m + Vector((0, 0, h / 2)), ang)
    n = int(L / 0.7)
    for k in range(n):
        t = (k + 0.5) / n
        p = a + d * t
        boite(lot.bm("pierre"), 0.35, ep * 1.05, 0.35, p + Vector((0, 0, h + 0.17)), ang)


def moulin_decor(lot, p, rot, nom_ailes, parent):
    c = Vector(p)
    cyl(lot.bm("crepi"), 0.9, 3.2, c, 12, 0.6)
    cyl(lot.bm("tuiles"), 0.75, 1.0, c + Vector((0, 0, 3.2)), 12, 0.0)
    v = vide(nom_ailes, tuple(c + Matrix.Rotation(rot, 3, "Z") @ Vector((0, -0.75, 3.1))), parent)
    v.rotation_euler = (math.pi / 2, 0, rot)
    bm = bmesh.new()
    for k in range(4):
        a = k * math.pi / 2
        r = Matrix.Rotation(a, 3, "Z")
        g = bmesh.ops.create_cube(bm, size=1.0)
        for vv in g["verts"]:
            vv.co = r @ Vector((vv.co.x * 0.08, vv.co.y * 2.4 + 1.25, vv.co.z * 0.06))
        g = bmesh.ops.create_cube(bm, size=1.0)
        for vv in g["verts"]:
            vv.co = r @ Vector((vv.co.x * 0.55 + 0.3, vv.co.y * 1.9 + 1.45, vv.co.z * 0.02))
    ga.uv_boite(bm, 0.5)
    objet_bm(nom_ailes + "_PALES", bm, M["bois"], v, lisse=30)


def tente(lot, p, r, cle):
    c = Vector(p)
    cyl(lot.bm(cle), r, 0.9 * r, c, 10)
    cyl(lot.bm(cle), r * 1.05, 1.1 * r, c + Vector((0, 0, 0.9 * r)), 10, 0.0)
    cyl(lot.bm("bois_sombre"), 0.02, 0.5, c + Vector((0, 0, 2.0 * r)), 6)
    boite(lot.bm("toile_or"), 0.3, 0.01, 0.18, c + Vector((0.15, 0, 2.0 * r + 0.4)))


def chevalier(lot, p, rotz):
    c = Vector(p)
    cyl(lot.bm("pierre"), 0.35, 0.5, c, 8)
    cyl(lot.bm("fer"), 0.16, 0.7, c + Vector((0, 0, 0.5)), 8, 0.2)
    g = bmesh.ops.create_icosphere(lot.bm("fer"), subdivisions=1, radius=0.13)
    for v in g["verts"]:
        v.co += c + Vector((0, 0, 1.33))
    rot = Matrix.Rotation(rotz, 3, "Z")
    boite(lot.bm("chrome"), 0.04, 0.04, 1.2, c + rot @ Vector((0.25, 0, 1.1)), rotz)
    boite(lot.bm("toile_rouge"), 0.05, 0.3, 0.4, c + rot @ Vector((-0.2, 0, 1.0)), rotz)


def dragon(racine, p):
    d = vide("DRAGON_DECOR", tuple(p), racine)
    bm = bmesh.new()
    pts = [(0, 0, 0, 1.1), (0, 1.6, 0.5, 0.9), (0, 2.8, 1.6, 0.6), (0, 3.4, 2.8, 0.45), (0, -1.6, -0.2, 0.7), (0, -3.0, -0.3, 0.45), (0, -4.2, 0.1, 0.25)]
    for x, y, z, r in pts:
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in g["verts"]:
            v.co += Vector((x, y, z))
    g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g["verts"]:
        v.co = Vector((v.co.x * 0.8, v.co.y * 1.6 + 4.0, v.co.z * 0.7 + 3.0))
    for sg in (-1, 1):
        for k in range(2):
            vs = [bm.verts.new((sg * 0.6, -0.4 + k * 0.4, 0.6)), bm.verts.new((sg * 4.5, -1.5 + k * 0.8, 3.5)),
                  bm.verts.new((sg * 5.0, 1.8, 1.0)), bm.verts.new((sg * 0.6, 1.2, 0.5))]
            bm.faces.new(vs)
        for k in range(2):
            g = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.15, radius2=0.0, depth=0.8)
            for v in g["verts"]:
                v.co = Vector((v.co.x + sg * 0.35, v.co.y + 3.4, v.co.z + 3.6))
    objet_bm("DRAGON_DECOR_CORPS", bm, M["dragon"], d, lisse=50)
    for sg in (-1, 1):
        gf.sphere("DRAGON_DECOR_OEIL_%d" % (sg + 1), 0.13, (sg * 0.35, 4.75, 3.25), M["oeil"], d, seg=10, anneaux=6)
    return d


def sol(P):
    xs = [-140, -90, -60, -40, -26, -16, -10, -6, -3.5, -2.2, -1.4, -0.9]
    xs = xs + [0.0] + [-x for x in reversed(xs)]
    ys = [-40 + 5 * k for k in range(37)]
    bm = bmesh.new()
    grille = []
    for y in ys:
        ligne = []
        for x in xs:
            ax = abs(x)
            chute = 0.0 if ax < 1.2 else 0.38 * (ax - 1.2) ** 1.12
            if ax > 70:
                chute -= (ax - 70) * 0.55
            if y > 100:
                chute *= max(0.0, 1 - (y - 100) / 15)
            z = -ga.H_SOL - 0.01 - chute + (0.0 if ax < 3 else rng.uniform(-0.6, 0.6) * min(1.0, ax / 20))
            ligne.append(bm.verts.new((x, y, z)))
        grille.append(ligne)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            bm.faces.new((grille[j][i], grille[j][i + 1], grille[j + 1][i + 1], grille[j + 1][i]))
    ga.uv_boite(bm, 3.0)
    objet_bm("PAYSAGE_SOL", bm, M["herbe"], P, lisse=60)
    bm = bmesh.new()
    vs = [bm.verts.new((-0.85, -3.0, -ga.H_SOL + 0.003)), bm.verts.new((0.85, -3.0, -ga.H_SOL + 0.003)),
          bm.verts.new((0.85, 101.0, -ga.H_SOL + 0.003)), bm.verts.new((-0.85, 101.0, -ga.H_SOL + 0.003))]
    bm.faces.new(vs)
    ga.uv_boite(bm, 1.2)
    objet_bm("PAYSAGE_CHEMIN", bm, M["paves"], P)
    bm = bmesh.new()
    for sg in (-1, 1):
        boite(bm, 0.12, 104.0, 0.08, (sg * 0.91, 49.0, -ga.H_SOL + 0.03))
    ga.uv_boite(bm, 0.5)
    objet_bm("PAYSAGE_BORDURES", bm, M["pierre"], P)


def montagnes(racine):
    lot = Lot("MONTAGNES", racine)
    for k in range(16):
        a = math.radians(-70 + k * 140 / 15)
        dist = rng.uniform(190, 260)
        x = math.sin(a) * dist
        y = 60 + math.cos(a) * dist
        h = rng.uniform(45, 95)
        r = h * rng.uniform(1.0, 1.4)
        base = Vector((x, y, -25))
        cyl(lot.bm("roche"), r, h, base, 9, 0.0)
        cyl(lot.bm("neige"), r * 0.32, h * 0.32 + 0.5, base + Vector((0, 0, h * 0.68)), 9, 0.0)
    lot.fin({"roche": 20.0, "neige": 20.0})


def chateau(racine):
    lot = Lot("CHATEAU", racine)
    yb = 103.5
    base = monde(0, yb)
    c = Vector((0, base.y, base.z))
    lw = 16.0
    mur_crenele(lot, c + Vector((-lw / 2, 0, -1)), c + Vector((-1.8, 0, -1)), 6.0, 1.2)
    mur_crenele(lot, c + Vector((1.8, 0, -1)), c + Vector((lw / 2, 0, -1)), 6.0, 1.2)
    boite(lot.bm("pierre"), 3.8, 1.4, 2.6, c + Vector((0, 0, 3.7 + 1.3 - 1)))
    for sg in (-1, 1):
        tour(lot, c + Vector((sg * 2.4, 0, -1)), 1.2, 8.5, "toile_rouge")
        tour(lot, c + Vector((sg * lw / 2, 0, -1)), 1.6, 9.5, "toile_bleue")
        mur_crenele(lot, c + Vector((sg * lw / 2, 0, -1)), c + Vector((sg * lw / 2, 14, -1)), 6.0, 1.2)
        tour(lot, c + Vector((sg * lw / 2, 14, -1)), 1.6, 9.5, "toile_or")
    k = c + Vector((0, 8.5, -1))
    boite(lot.bm("pierre"), 7.0, 7.0, 15.0, k + Vector((0, 0, 7.5)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            tour(lot, k + Vector((sx * 3.5, sy * 3.5, 0)), 1.1, 17.0, "toile_rouge")
    for i in range(8):
        for sg in (-1, 1):
            boite(lot.bm("pierre"), 0.6, 0.6, 0.6, k + Vector((-3.0 + i * 0.86, sg * 3.5, 15.3)))
            boite(lot.bm("pierre"), 0.6, 0.6, 0.6, k + Vector((sg * 3.5, -3.0 + i * 0.86, 15.3)))
    for z in (5.0, 9.0, 12.5):
        for x in (-1.8, 0, 1.8):
            boite(lot.bm("noir_mat"), 0.5, 0.1, 1.0, k + Vector((x, -3.52, z)))
    boite(lot.bm("noir_mat"), 2.6, 0.3, 2.6, c + Vector((0, -0.6, 0.3)))
    lot.fin({"pierre": 2.0, "tuiles": 1.5})
    dragon(racine, k + Vector((0, 0.5, 15.6)))
    lum = vide("LUMIERE_SALLE_DRAGON_FF5A1E", tuple(k + Vector((0, -4.5, 16.5))), racine)
    return lum


def construire(racine, materiaux, module):
    global ga
    ga = module
    M.update(materiaux)
    P = racine.children[0] if racine.children and racine.children[0].name == "PLATEAU" else bpy.data.objects["PLATEAU"]
    paysage = vide("PAYSAGE", (0, 0, 0), racine)
    sol(P)
    montagnes(paysage)
    chateau(paysage)
    for s in range(ga.N_ST):
        TD = vide("TRONCON_%d_D" % s, (0, 0, 0), racine)
        e = s // 2
        lot = Lot("TOURS_%d" % s, TD)
        y = ga.yd(s) + 0.9
        couleur = ["toile_rouge", "toile_bleue", "toile_or"][s % 3]
        for sg in (-1, 1):
            tour(lot, monde(sg * 0.95, y), 0.15, 1.0, couleur)
        lot.fin({"pierre": 0.6, "tuiles": 0.5})
        loin = Lot("DECOR_%d" % s, paysage)
        y0, y1 = ga.yd(s), ga.yd(s) + ga.PAS
        if e == 0:
            for k in range(4):
                for sg in (-1, 1):
                    yy = y0 + 0.8 + k * 1.5 + rng.uniform(-0.3, 0.3)
                    x = sg * rng.uniform(2.6, 4.2)
                    maison(loin, monde(x, yy, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12), rng.uniform(-0.3, 0.3) + (math.pi / 2), rng.uniform(0.9, 1.3))
            for sg in (-1, 1):
                for k in range(3):
                    x = sg * rng.uniform(5.5, 9)
                    yy = y0 + rng.uniform(0, ga.PAS)
                    arbre(loin, monde(x, yy, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12), rng.uniform(1.0, 1.6), False)
        elif e == 1:
            for sg in (-1, 1):
                x = sg * rng.uniform(2.0, 6.0)
                yy = y0 + rng.uniform(0.5, ga.PAS - 0.5)
                bm = loin.bm("sol_1")
                p = monde(x, yy, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12 + 0.02)
                boite(bm, 3.0, 4.5, 0.05, p, rng.uniform(-0.3, 0.3))
            if s == 2:
                for sg in (-1, 1):
                    x = sg * 4.5
                    moulin_decor(loin, monde(x, y0 + 3.0, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12), -math.pi / 2 * sg * 0.3, "AILES_MOULIN_%d" % (sg + 1), paysage)
        elif e == 2:
            for k in range(40):
                sg = -1 if k % 2 else 1
                x = sg * rng.uniform(1.25, 9.0)
                yy = y0 + rng.uniform(0, ga.PAS)
                arbre(loin, monde(x, yy, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12 if abs(x) > 1.2 else -ga.H_SOL), rng.uniform(0.9, 2.0), True)
        elif e == 3:
            if s == 6:
                for sg in (-1, 1):
                    xm = sg * 7.0
                    boite(loin.bm("eau"), 11.0, 2.2, 0.05, monde(xm, y0 + 3.1, -ga.H_SOL - 0.38 * 5.8 ** 1.12 + 0.05))
                    for sg2 in (-1, 1):
                        boite(loin.bm("pierre"), 11.0, 0.25, 0.25, monde(xm, y0 + 3.1 + sg2 * 1.2, -ga.H_SOL - 0.38 * 5.8 ** 1.12 + 0.05))
            for k in range(6):
                sg = -1 if k % 2 else 1
                x = sg * rng.uniform(2.0, 7.0)
                arbre(loin, monde(x, y0 + rng.uniform(0, ga.PAS), -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12), rng.uniform(0.8, 1.4), False)
        elif e == 4:
            for sg in (-1, 1):
                mur_crenele(loin, monde(sg * 2.3, y0, -ga.H_SOL - 0.4), monde(sg * 2.3, y1, -ga.H_SOL - 0.4), 2.6, 0.6)
                tour(loin, monde(sg * 2.3, y0 + 3.2, -ga.H_SOL - 0.4), 0.6, 3.6, "toile_rouge" if sg < 0 else "toile_bleue")
            if s == 8:
                p = monde(0, y0 + 0.9)
                for sg in (-1, 1):
                    tour(loin, p + Vector((sg * 1.3, 0, -0.3)), 0.55, 3.2, "toile_or")
                boite(loin.bm("pierre"), 2.6, 0.9, 0.9, p + Vector((0, 0, 2.55)))
                for k in range(5):
                    boite(loin.bm("pierre"), 0.3, 0.95, 0.3, p + Vector((-1.0 + k * 0.5, 0, 3.15)))
        elif e == 5:
            for k in range(5):
                sg = -1 if k % 2 else 1
                x = sg * rng.uniform(1.8, 4.5)
                tente(loin, monde(x, y0 + 0.6 + k * 1.1, -ga.H_SOL - 0.38 * (abs(x) - 1.2) ** 1.12), rng.uniform(0.6, 0.9), ["toile_rouge", "toile_bleue", "toile_or"][k % 3])
            for sg in (-1, 1):
                chevalier(loin, monde(sg * 1.35, y0 + 3.0), -sg * math.pi / 2)
        elif e == 6:
            for sg in (-1, 1):
                mur_crenele(loin, monde(sg * 1.6, y0, -ga.H_SOL), monde(sg * 1.6, y1, -ga.H_SOL), 3.2, 0.5)
                for k in range(3):
                    cyl(loin.bm("fer"), 0.12, 0.9, monde(sg * 1.25, y0 + 1 + k * 2.0), 8, 0.2)
                    cyl(loin.bm("flamme"), 0.12, 0.25, monde(sg * 1.25, y0 + 1 + k * 2.0) + Vector((0, 0, 0.9)), 8, 0.0)
                boite(loin.bm("toile_rouge"), 0.02, 0.6, 1.6, monde(sg * 1.33, y0 + 3.0) + Vector((0, 0, 1.6)))
        elif e == 7:
            for sg in (-1, 1):
                mur_crenele(loin, monde(sg * 2.0, y0, -ga.H_SOL), monde(sg * 2.0, y1, -ga.H_SOL), 4.0, 0.6)
                for k in range(2):
                    p = monde(sg * 1.5, y0 + 1.5 + k * 3.0)
                    cyl(loin.bm("pierre"), 0.25, 3.5, p, 10)
                    boite(loin.bm("toile_or"), 0.02, 0.5, 1.2, p + Vector((-sg * 0.27, 0, 2.2)))
        loin.fin({"pierre": 2.0, "crepi": 1.0, "tuiles": 1.0, "sol_1": 1.5, "eau": 5.0, "bois_sombre": 1.0})
    chateau_lum = None
