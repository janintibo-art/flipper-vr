"""Objets 3D de la table L'Antre du Dragon : dragon assemblé, gelée vorace, dé à 20 faces, étal, chaudrons, torches."""
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
import decor_pirate as dp
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm
import sculpter_dragon as sd

DOSSIER = os.path.dirname(os.path.abspath(__file__))
POLICES = os.path.join(DOSSIER, "polices")
_sculptures = {}


def police(nom="CinzelDecorative-Black"):
    chemin = os.path.join(POLICES, nom + ".ttf")
    for f in bpy.data.fonts:
        if bpy.path.abspath(f.filepath) == chemin:
            return f
    return bpy.data.fonts.load(chemin)


def texte(nom, chaine, taille, loc, m, parent=None, rot=(0, 0, 0), extrusion=0.0, espacement=1.0, fonte="CinzelDecorative-Black"):
    c = bpy.data.curves.new(nom, "FONT")
    c.font = police(fonte)
    c.body = chaine
    c.size = taille
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.extrude = extrusion
    c.space_character = espacement
    c.resolution_u = 4
    if extrusion > 0:
        c.bevel_depth = extrusion * 0.3
        c.bevel_resolution = 1
    o = bpy.data.objects.new(nom, c)
    o.location = loc
    o.rotation_euler = rot
    gf.lier(o, parent)
    c.materials.append(m)
    return gf.convertir(o)


def oublier():
    _sculptures.clear()


LUEUR = {"tete": 0.8, "machoire": 0.8, "cou": 0.7, "grotte": 0.15, "porte": 0.35}


def sculpture(piece, nom, parent, loc=(0, 0, 0), rot=(0, 0, 0), echelle=1.0):
    if piece not in _sculptures:
        with bpy.data.libraries.load(os.path.join(sd.SORTIE, piece + ".blend")) as (src, dst):
            dst.objects = src.objects
        _sculptures[piece] = dst.objects[0].data
        bpy.data.objects.remove(dst.objects[0])
        # la sculpture s'éclaire un peu elle-même : elle reste lisible dans une pièce sombre
        nt = _sculptures[piece].materials[0].node_tree
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        nt.links.new(p.inputs["Base Color"].links[0].from_socket, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = LUEUR[piece]
    o = bpy.data.objects.new(nom, _sculptures[piece])
    o.location, o.rotation_euler, o.scale = loc, rot, (echelle,) * 3
    return gf.lier(o, parent)


def materiaux():
    return {
        "corne": mat("corne", (0.10, 0.075, 0.055), rugo=0.38),
        "ivoire": mat("ivoire", (0.86, 0.78, 0.62), rugo=0.28),
        "oeil": mat("oeil_dragon", (0.30, 0.035, 0.0), rugo=0.22, emission=(1.0, 0.16, 0.0), force=0.12),
        "pupille": mat("pupille", (0.004, 0.002, 0.002), rugo=0.15),
        "langue": mat("langue", (0.42, 0.03, 0.04), rugo=0.3),
        "membrane": mat("membrane_aile", (0.17, 0.018, 0.016), rugo=0.55),
        "feu_gorge": mat("feu_gorge", (1.0, 0.3, 0.02), rugo=0.5, emission=(1.0, 0.28, 0.02), force=4.0),
        "flamme": mat("flamme", (1.0, 0.25, 0.02), rugo=0.5, alpha=0.60, emission=(1.0, 0.16, 0.005), force=2.6),
        "flamme_coeur": mat("flamme_coeur", (1.0, 0.60, 0.12), rugo=0.5, alpha=0.85, emission=(1.0, 0.45, 0.05), force=3.0),
        "fer": mat("fer_forge", (0.055, 0.052, 0.055), metal=0.9, rugo=0.42),
        "acier": mat("acier_lame", (0.75, 0.76, 0.80), metal=1.0, rugo=0.16),
        "or": mat("or_piece", (1.0, 0.66, 0.18), metal=1.0, rugo=0.22),
        "bois": mat("bois_sombre", (0.075, 0.032, 0.014), rugo=0.6),
        "bois_clair": mat("bois_clair", (0.22, 0.10, 0.04), rugo=0.6),
        "cuir": mat("cuir", (0.12, 0.04, 0.018), rugo=0.55),
        "tissu_rouge": mat("tissu_rouge", (0.34, 0.012, 0.016), rugo=0.8),
        "tissu_creme": mat("tissu_creme", (0.62, 0.50, 0.32), rugo=0.8),
        "gelee": mat("gelee", (0.02, 0.26, 1.0), rugo=0.06, alpha=0.48, emission=(0.0, 0.11, 0.60), force=0.8, coat=1.0),
        "gelee_coeur": mat("gelee_coeur", (0.10, 0.62, 1.0), rugo=0.2, alpha=0.22, emission=(0.02, 0.30, 0.9), force=1.0),
        "potion_v": mat("potion_verte", (0.15, 1.0, 0.12), rugo=0.1, emission=(0.10, 1.0, 0.06), force=4.0),
        "potion_m": mat("potion_mauve", (0.6, 0.15, 1.0), rugo=0.1, emission=(0.5, 0.08, 1.0), force=4.0),
        "potion_o": mat("potion_orange", (1.0, 0.35, 0.03), rugo=0.1, emission=(1.0, 0.28, 0.02), force=4.0),
        "cristal": mat("cristal_de", (0.20, 0.004, 0.012), rugo=0.10, coat=1.0, emission=(0.55, 0.01, 0.02), force=0.5),
        "or_lum": mat("or_lumineux", (1.0, 0.72, 0.25), metal=0.6, rugo=0.3, emission=(1.0, 0.6, 0.15), force=1.2),
    }


def bm_corne(bm, pts, r0, r1=0.0002, seg=14, anneaux=0.0, n=10, aplati=1.0):
    pts = dp.catmull(pts, n)
    def rayon(t):
        r = r0 + (r1 - r0) * t ** 0.85
        return r * (1 + anneaux * (0.5 + 0.5 * math.cos(t * 2 * math.pi * 11)) * (1 - t))
    dp.bm_tube(bm, pts, rayon, seg=seg, aplati=aplati)


def lisser(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cm(*p):
    return Vector(p) / 100


def garniture_tete(nom, tete, D):
    """Cornes, crête, dents du haut et yeux, attachés à la tête (repère : x droite, y vers le museau)."""
    bm = bmesh.new()
    for s in (-1, 1):
        bm_corne(bm, [cm(s * 1.35, -1.2, 4.4), cm(s * 2.0, -3.2, 5.4), cm(s * 3.1, -5.4, 5.5), cm(s * 3.7, -7.2, 4.6), cm(s * 3.3, -8.8, 3.9)], 0.0082, anneaux=0.12, n=14)
        bm_corne(bm, [cm(s * 2.5, -1.4, 3.7), cm(s * 3.5, -2.8, 4.2), cm(s * 4.3, -4.4, 3.8), cm(s * 4.6, -5.8, 3.0)], 0.0052, anneaux=0.12, n=12)
        bm_corne(bm, [cm(s * 2.7, -0.6, 1.0), cm(s * 3.7, -1.9, 0.8), cm(s * 4.2, -3.4, 1.0)], 0.0040, n=8)
    for k in range(6):
        y = 2.2 - k * 0.95
        h = 0.75 + 0.35 * math.sin((k + 1) / 7 * math.pi)
        bm_corne(bm, [cm(0, y, 4.45), cm(0, y - 0.45, 4.7 + h * 0.7), cm(0, y - 1.15, 4.75 + h)], 0.0036, seg=8, n=5, aplati=0.6)
    objet_bm(nom + "_CORNES", lisser(bm), D["corne"], tete, lisse=60)
    bm = bmesh.new()
    for s in (-1, 1):
        for k in range(11):
            y = 9.95 - k * 0.78
            x = np.interp(y, (2, 6, 10.1), (2.05, 1.62, 1.0))
            l = 1.45 if k == 1 else (1.05 if k == 4 else 0.62 + 0.14 * (k % 2))
            bm_corne(bm, [cm(s * x, y, 0.75), cm(s * (x + 0.07), y + 0.04, 0.75 - l * 0.5), cm(s * (x - 0.02), y - 0.12, 0.75 - l)], 0.0022 if l > 1 else 0.0016, seg=8, n=4)
    for s in (-0.42, 0.42):
        bm_corne(bm, [cm(s, 10.65, 0.95), cm(s, 10.75, 0.55), cm(s, 10.65, 0.2)], 0.0016, seg=8, n=4)
    objet_bm(nom + "_DENTS_H", lisser(bm), D["ivoire"], tete, lisse=60)
    for i, s in enumerate((-1, 1)):
        sphere("%s_OEIL_%d" % (nom, i), 0.0058, cm(s * 1.98, 3.05, 3.34), D["oeil"], tete, seg=20, anneaux=12)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * 0.0013, v.co.y * 0.0017, v.co.z * 0.0049))
        objet_bm("%s_PUPILLE_%d" % (nom, i), bm, D["pupille"], tete, lisse=80, loc=cm(s * 2.50, 3.22, 3.38))


def garniture_machoire(nom, mach, D):
    bm = bmesh.new()
    for s in (-1, 1):
        for k in range(9):
            y = 9.7 - k * 0.92
            x = np.interp(y, (2, 6.6, 9.9), (1.95, 1.42, 0.72))
            l = 1.15 if k == 0 else 0.55 + 0.14 * ((k + 1) % 2)
            bm_corne(bm, [cm(s * x, y, -0.35), cm(s * (x + 0.05), y, -0.35 + l * 0.55), cm(s * x, y - 0.1, -0.35 + l)], 0.0020 if k == 0 else 0.0015, seg=8, n=4)
    objet_bm(nom + "_DENTS_B", lisser(bm), D["ivoire"], mach, lisse=60)
    bm = bmesh.new()
    dp.bm_tube(bm, dp.catmull([cm(0, -0.5, -0.75), cm(0, 3.5, -0.66), cm(0, 6.4, -0.60), cm(0, 8.4, -0.40)], 8), lambda t: 0.0105 * (1 - t) ** 0.45 + 0.0008, seg=16, aplati=0.22)
    objet_bm(nom + "_LANGUE", lisser(bm), D["langue"], mach, lisse=80)


def crete_cou(nom, cou, D):
    ax = sd.bezier(sd.COU, 60)
    r = np.interp(np.linspace(0, 1, len(ax)), (0, 0.25, 0.6, 1), (2.35, 2.45, 2.75, 3.1))
    bm = bmesh.new()
    for k in range(9, 47, 5):
        t = Vector(ax[k + 1] - ax[k - 1]).normalized()
        haut = (Vector((0, 0, 1)) - t * t.z).normalized()
        lat = t.cross(haut)
        for s, h, rr in ((0, 1.7, 0.0050), (-1, 0.8, 0.0032), (1, 0.8, 0.0032)):
            v = (haut * (1 if s == 0 else 0.62) + lat * s * 0.78).normalized()
            a = Vector(ax[k]) + v * (r[k] - 0.3)
            bm_corne(bm, [a / 100, (a + v * h * 0.55 + t * 0.35) / 100, (a + v * h * 0.85 + t * 1.35) / 100], rr, seg=8, n=5, aplati=0.6)
    objet_bm(nom + "_CRETE", lisser(bm), D["corne"], cou, lisse=60)


def dragon(nom, parent, charniere, angle, D, echelle=1.0, ouverture=0.0, avec_cou=True, grotte=False):
    """charniere : point (x, y, z) de la mâchoire. angle : direction du museau (0 = vers +y)."""
    g = vide(nom, charniere, parent)
    g.scale = (echelle,) * 3
    pivot = vide(nom + "_PIVOT", (0, 0, 0), g)
    pivot.rotation_euler = (0, 0, angle)
    t = vide(nom + "_HAUT", (0, 0, 0), pivot)
    t.rotation_euler = (ouverture, 0, 0)
    sculpture("tete", nom + "_TETE", t)
    garniture_tete(nom, t, D)
    m = vide(nom + "_BAS", (0, 0, 0), pivot)
    sculpture("machoire", nom + "_MACHOIRE", m)
    garniture_machoire(nom, m, D)
    sphere(nom + "_GORGE", 0.0115, cm(0, 0.6, 0.35), D["feu_gorge"], pivot, seg=16, anneaux=10)
    if avec_cou:
        c = vide(nom + "_BASE", (0, 0, -0.026), g)
        sculpture("cou", nom + "_COU", c)
        crete_cou(nom, c, D)
        if grotte:
            sculpture("grotte", nom + "_GROTTE", c)
    return g, t, m


def aile(nom, parent, base, sens, D, taille=0.3, rot=(0, 0, 0)):
    """Aile de chauve-souris : doigts coniques et membrane festonnée."""
    g = vide(nom, base, parent)
    g.rotation_euler = rot
    T = taille
    ep, co, po = Vector((0, 0, 0)), Vector((sens * 0.34 * T, 0, 0.42 * T)), Vector((sens * 0.52 * T, 0, 0.95 * T))
    bouts = [Vector((sens * x * T, y * T, z * T)) for x, y, z in ((1.42, 0.05, 0.92), (1.36, 0.10, 0.36), (1.02, 0.12, -0.06), (0.52, 0.10, -0.20))]
    bm = bmesh.new()
    bm_corne(bm, [ep, co * 0.55 + Vector((0, 0.01 * T, 0)), co], 0.026 * T, 0.018 * T, seg=10, n=6)
    bm_corne(bm, [co, (co + po) / 2 + Vector((sens * -0.03 * T, 0, 0)), po], 0.018 * T, 0.013 * T, seg=10, n=6)
    bm_corne(bm, [po, po + Vector((sens * -0.02 * T, 0, 0.12 * T)), po + Vector((sens * -0.12 * T, 0, 0.17 * T))], 0.012 * T, seg=8, n=5)
    arcs = []
    for b in bouts:
        mil = (po + b) / 2 + Vector((0, -0.05 * T, 0.10 * T))
        bm_corne(bm, [po, mil, b], 0.010 * T, 0.002 * T, seg=8, n=8)
        arcs.append(dp.catmull([po, mil, b], 10))
    objet_bm(nom + "_OS", lisser(bm), D["corne"], g, lisse=60)
    bm = bmesh.new()
    arcs.append(dp.catmull([po, co, ep], 10))
    for a, b in zip(arcs[:-1], arcs[1:]):
        n = 8
        grille = []
        for i in range(len(a)):
            t = i / (len(a) - 1)
            ligne = []
            for j in range(n + 1):
                u = j / n
                creux = math.sin(math.pi * u)
                p = a[i].lerp(b[i], u)
                p = p.lerp(po, 0.17 * creux * t) + Vector((0, 0.05 * T * creux * t, 0))
                ligne.append(bm.verts.new(p))
            grille.append(ligne)
        for i in range(len(a) - 1):
            for j in range(n):
                try:
                    bm.faces.new((grille[i][j], grille[i][j + 1], grille[i + 1][j + 1], grille[i + 1][j]))
                except ValueError:
                    pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    geo = bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.006 * T)
    objet_bm(nom + "_MEMBRANE", lisser(bm), D["membrane"], g, lisse=80)
    return g


def flamme(nom, pos, taille, D, parent, graine=0):
    rng = np.random.default_rng(graine)
    g = vide(nom, pos, parent)
    for k, (cle, e) in enumerate((("flamme", 1.0), ("flamme_coeur", 0.55))):
        bm = bmesh.new()
        for j in range(3 if k == 0 else 1):
            a = rng.uniform(0, 6.28)
            d = 0.28 * taille * (j > 0)
            h = taille * e * (1.0 if j == 0 else 0.62)
            b = Vector((math.cos(a) * d * 0.6, math.sin(a) * d * 0.6, 0))
            l = Vector((rng.uniform(-.1, .1), rng.uniform(-.1, .1), 0)) * taille
            dp.bm_tube(bm, dp.catmull([b, b + Vector((0, 0, h * 0.35)) + l * 0.5, b + Vector((0, 0, h * 0.7)) - l, b + Vector((0, 0, h)) + l * 0.5], 5),
                       lambda t: 0.26 * taille * e * max(0.02, math.sin(math.pi * min(1, 0.18 + t * 0.85)) ** 1.1 * (1 - t) ** 0.35), seg=10)
        objet_bm("%s_%d" % (nom, k), lisser(bm), D[cle], g, lisse=80)
    return g


def torche(nom, pos, D, parent, h=0.022, graine=0):
    g = vide(nom, pos, parent)
    cylindre(nom + "_MANCHE", 0.0011, h, (0, 0, 0), D["bois_clair"], g, segments=8, r2=0.0017)
    cylindre(nom + "_COUPE", 0.0020, 0.0035, (0, 0, h), D["fer"], g, segments=10, r2=0.0031)
    flamme(nom + "_FEU", (0, 0, h + 0.003), 0.013, D, g, graine)
    return g


def epee(nom, pos, rot, longueur, D, parent):
    g = vide(nom, pos, parent)
    g.rotation_euler = rot
    L = longueur
    bm = bmesh.new()
    w, e = 0.032 * L, 0.010 * L
    for z, k in ((0.0, 1.0), (0.72 * L, 0.8)):
        pass
    sec = [(-w, 0), (0, -e), (w, 0), (0, e)]
    a = [bm.verts.new((x, y, 0)) for x, y in sec]
    b = [bm.verts.new((x * 0.78, y, 0.66 * L)) for x, y in sec]
    p = bm.verts.new((0, 0, 0.76 * L))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new((b[i], b[j], p))
    bm.faces.new(list(reversed(a)))
    objet_bm(nom + "_LAME", lisser(bm), D["acier"], g)
    boite(nom + "_GARDE", 0.26 * L, 0.030 * L, 0.028 * L, (0, 0, -0.010 * L), D["or"], g, biseau=0.006 * L)
    cylindre(nom + "_POIGNEE", 0.016 * L, 0.17 * L, (0, 0, -0.19 * L), D["cuir"], g, segments=10)
    sphere(nom + "_POMMEAU", 0.028 * L, (0, 0, -0.205 * L), D["or"], g, seg=12, anneaux=8)
    return g


def os_(nom, a, b, r, D, parent):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    dp.bm_tube(bm, dp.catmull([a, a.lerp(b, 0.5), b], 5), lambda t: r * (0.65 + 0.5 * abs(2 * t - 1) ** 3), seg=10)
    t = (b - a).normalized()
    lat = t.cross(Vector((0.3, 0.2, 1))).normalized()
    for p in (a, b):
        for s in (-1, 1):
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r * 1.15, matrix=Matrix.Translation(p + lat * s * r * 0.8))
    return objet_bm(nom, bm, D["ivoire"], parent, lisse=70)


def chaine(nom, pts, r, D, parent):
    bm = bmesh.new()
    ch = dp.catmull(pts, 12)
    lg = [0.0]
    for a, b in zip(ch[:-1], ch[1:]):
        lg.append(lg[-1] + (b - a).length)
    pas = r * 3.0
    for k in range(int(lg[-1] / pas)):
        s = k * pas
        i = max(0, int(np.searchsorted(lg, s)) - 1)
        p, d = ch[i], (ch[i + 1] - ch[i]).normalized()
        q = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Rotation(k % 2 * math.pi / 2, 4, "Y")
        ann = []
        for u in range(12):
            a = 2 * math.pi * u / 12
            c = Vector((math.cos(a) * r * 1.0, math.sin(a) * r * 1.6, 0))
            n = Vector((math.cos(a), math.sin(a), 0))
            ann.append([bm.verts.new(p + q.to_3x3() @ (c + (n * math.cos(v * math.pi / 3) + Vector((0, 0, 1)) * math.sin(v * math.pi / 3)) * r * 0.32)) for v in range(6)])
        for u in range(12):
            for v in range(6):
                bm.faces.new((ann[u][v], ann[(u + 1) % 12][v], ann[(u + 1) % 12][(v + 1) % 6], ann[u][(v + 1) % 6]))
    return objet_bm(nom, lisser(bm), D["fer"], parent, lisse=80)


def gelee(nom, centre, dims, arches, D, parent, graine=4):
    """Bloc de gelée translucide aux parois ondulées, percé d'arches sur sa face avant, avec ses proies à l'intérieur."""
    sx, sy, sz = [100 * d / 2 for d in dims]
    P = 0.14
    h = sd.Champ((-sx - 1, -sy - 1, -0.6), (sx + 1, sy + 1, 2 * sz + 1), P)
    onde = 0.17 * np.sin(h.x * 1.3 + 0.8) * np.sin(h.z * 1.5) + 0.15 * np.sin(h.y * 1.7 + h.z) + 0.12 * np.sin(h.x * 0.9 - h.y * 1.2)
    h.plus(h.boite((0, 0, sz), (sx, sy, sz), 0.75) + onde)
    rng = np.random.default_rng(graine)
    for k in range(9):
        a = rng.uniform(-sx + 1, sx - 1)
        cote = -sy if k % 3 else sy
        l = rng.uniform(0.6, 1.9)
        h.plus(h.cap((a, cote, 2 * sz - 1.0), (a, cote * 1.02, 2 * sz - 1.4 - l), 0.42, 0.34), 0.5)
    for x, r, z in arches:
        d = np.minimum(np.maximum(np.abs(h.x - x) - r, h.z - z), np.sqrt((h.x - x) ** 2 + (h.z - z) ** 2) - r)
        h.moins(np.maximum(d, h.y - (-sy + 2.4)), 0.3)
    v, f = h.maille()
    o = sd.objet(nom + "_PEAU", v, f)
    md = o.modifiers.new("d", "DECIMATE")
    md.ratio = 0.16
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="d")
    o.data.materials.append(D["gelee"])
    g = vide(nom, centre, parent)
    o.parent = g
    rot = lambda *a: tuple(math.radians(x) for x in a)
    crane = vide(nom + "_CRANE_G", (0.004, 0.006, dims[2] * 0.72), g)
    crane.rotation_euler = rot(18, 12, -14)
    dp.crane(nom + "_CRANE", (0, 0, 0), 0.0095, {"os": D["ivoire"], "noir_creux": D["pupille"]}, crane, os_croises=False)
    hx, hy, hz = dims[0] / 2, dims[1] / 2, dims[2]
    os_(nom + "_OS_0", (-hx * 0.78, -hy * 0.70, hz * 0.30), (-hx * 0.62, -hy * 0.55, hz * 0.82), 0.0021, D, g)
    os_(nom + "_OS_1", (hx * 0.12, hy * 0.3, hz * 0.86), (hx * 0.50, -hy * 0.2, hz * 0.78), 0.0017, D, g)
    epee(nom + "_DAGUE", (-hx * 0.20, -hy * 0.62, hz * 0.88), rot(100, 25, 72), 0.036, D, g)
    chaine(nom + "_CHAINE", [(-hx * 0.30, -hy * 0.80, hz * 0.52), (-hx * 0.08, -hy * 0.84, hz * 0.42), (hx * 0.14, -hy * 0.80, hz * 0.50), (hx * 0.24, -hy * 0.7, hz * 0.64)], 0.0014, D, g)
    for k in range(9):
        c = (rng.uniform(-hx, hx) * 0.8, rng.uniform(-hy, hy) * 0.7, rng.uniform(0.2, 0.9) * hz)
        sphere("%s_BULLE_%d" % (nom, k), rng.uniform(0.0012, 0.0030), c, D["gelee_coeur"], g, seg=10, anneaux=6)
    return g


def de20(nom, centre, r, D, parent):
    """Dé à 20 faces en cristal rouge, chiffres dorés gravés."""
    g = vide(nom, centre, parent)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    faces = [(f.calc_center_median().copy(), f.normal.copy(), f.verts[0].co.copy()) for f in bm.faces]
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r * 0.045, segments=2, profile=0.6, affect="EDGES")
    objet_bm(nom + "_CORPS", bm, D["cristal"], g, lisse=20)
    ordre = [20, 8, 14, 2, 17, 5, 11, 19, 3, 13, 7, 16, 1, 10, 4, 18, 9, 15, 6, 12]
    objs = []
    for k, (c, n, s) in enumerate(faces):
        y = (s - c)
        y = (y - n * y.dot(n)).normalized()
        x = y.cross(n)
        t = texte("%s_CHIFFRE_%d" % (nom, k), str(ordre[k]), r * 0.62, (0, 0, 0), D["or_lum"], g, fonte="Cinzel")
        t.matrix_local = Matrix.Translation(c + n * r * 0.012) @ Matrix((x, y, n)).transposed().to_4x4()
        objs.append(t)
        vide("%s_FACE_%d" % (nom, ordre[k]), (0, 0, 0), g).matrix_local = Matrix.Translation(c) @ Matrix((x, y, n)).transposed().to_4x4()
    fusionner(nom + "_CHIFFRES", objs)
    return g


def fusionner(nom, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = nom
    return objs[0]


def pieces(nom, centre, rayon, n, D, parent, hauteur=0.010, r=0.0030, graine=2):
    """Tas de pièces d'or."""
    rng = np.random.default_rng(graine)
    bm = bmesh.new()
    for k in range(n):
        a, d = rng.uniform(0, 6.283), rayon * math.sqrt(rng.random())
        z = hauteur * (1 - d / rayon) * rng.uniform(0.75, 1.0) + 0.0006
        m = Matrix.Translation((math.cos(a) * d, math.sin(a) * d, z)) @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 4, "X") @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 4, "Y")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=r * 0.3, matrix=m)
    return objet_bm(nom, bm, D["or"], parent, lisse=35, loc=centre)


def coffre(nom, pos, rotz, t, D, parent):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rotz)
    boite(nom + "_CAISSE", t, t * 0.62, t * 0.42, (0, 0, t * 0.21), D["bois_clair"], g, biseau=t * 0.02)
    for sx in (-0.38, 0.0, 0.38):
        boite("%s_FER_%d" % (nom, int(sx * 10) + 5), t * 0.07, t * 0.66, t * 0.44, (sx * t, 0, t * 0.21), D["fer"], g, biseau=t * 0.01)
    pieces(nom + "_OR", (0, 0, t * 0.40), t * 0.36, 60, D, g, hauteur=t * 0.18, r=t * 0.07)
    c = vide(nom + "_COUVERCLE", (0, t * 0.31, t * 0.42), g)
    c.rotation_euler = (math.radians(-68), 0, 0)
    bm = bmesh.new()
    prof = [(-t * 0.31 + t * 0.31 * math.cos(math.pi * k / 10), t * 0.24 * math.sin(math.pi * k / 10)) for k in range(11)]
    bm2 = gf.bm_prisme(prof, -t / 2, t / 2)
    for v in bm2.verts:
        v.co = Vector((v.co.z, v.co.x, v.co.y))
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    bm.free()
    objet_bm(nom + "_BOMBE", bm2, D["bois_clair"], c, lisse=35)
    boite(nom + "_SERRURE", t * 0.12, t * 0.05, t * 0.14, (0, -t * 0.33, t * 0.34), D["or"], g, biseau=t * 0.015)
    return g


def fiole(nom, pos, t, cle, D, parent):
    g = vide(nom, pos, parent)
    sphere(nom + "_VENTRE", t, (0, 0, t), D[cle], g, seg=14, anneaux=10)
    cylindre(nom + "_COL", t * 0.38, t * 0.9, (0, 0, t * 1.8), D[cle], g, segments=10)
    cylindre(nom + "_BOUCHON", t * 0.45, t * 0.45, (0, 0, t * 2.6), D["bois_clair"], g, segments=10)
    return g


def etal(nom, pos, rotz, D, parent):
    """Échoppe du marchand : comptoir, auvent rayé, fioles, lanterne."""
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rotz)
    L, l, H = 0.040, 0.020, 0.044
    boite(nom + "_COMPTOIR", L, l * 0.6, 0.013, (0, 0, 0.0065), D["bois_clair"], g, biseau=0.0008)
    boite(nom + "_PLATEAU", L + 0.004, l * 0.75, 0.0018, (0, 0, 0.0140), D["bois"], g, biseau=0.0005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylindre("%s_POTEAU_%d_%d" % (nom, sx, sy), 0.0011, H - (0.006 if sy < 0 else 0), (sx * L * 0.48, sy * l * 0.5, 0), D["bois"], g, segments=8)
    bms = [bmesh.new(), bmesh.new()]
    n = 8
    for k in range(n):
        bm = bms[k % 2]
        x0, x1 = -L * 0.56 + L * 1.12 * k / n, -L * 0.56 + L * 1.12 * (k + 1) / n
        prof = [(l * 0.62, H + 0.003), (0, H), (-l * 0.8, H - 0.0085), (-l * 0.84, H - 0.0125)]
        vs = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (x0, x1)]
        for i in range(3):
            bm.faces.new((vs[0][i], vs[0][i + 1], vs[1][i + 1], vs[1][i]))
    for bm, cle in zip(bms, ("tissu_rouge", "tissu_creme")):
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.0006)
        objet_bm(nom + "_AUVENT_" + cle.upper(), lisser(bm), D[cle], g)
    for k, cle in enumerate(("potion_v", "potion_m", "potion_o")):
        fiole("%s_FIOLE_%d" % (nom, k), (-0.013 + k * 0.0085, -0.001, 0.015), 0.0026, cle, D, g)
    pieces(nom + "_OR", (0.0145, 0, 0.0148), 0.0042, 16, D, g, hauteur=0.003, r=0.0015)
    texte(nom + "_ENSEIGNE", "Échoppe", 0.0066, (0, -l * 0.845, H - 0.0175), D["or_lum"], g, rot=(math.pi / 2, 0, 0), extrusion=0.0003, fonte="PirataOne-Regular")
    return g


def chaudron(i, x, y, cle, M, D, P):
    """Bumper en chaudron de sorcière : cuve en fonte rivetée et potion lumineuse bouillonnante."""
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), D["fer"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    tore(nom + "_ANNEAU", 0.030, 0.0022, (x, y, 0.014), M["chrome"], P)
    bm = bmesh.new()
    prof = [(0.018, 0.004), (0.0235, 0.012), (0.0285, 0.023), (0.0300, 0.033), (0.0285, 0.042), (0.0262, 0.047), (0.0290, 0.0505), (0.0290, 0.0530), (0.0250, 0.0530), (0.0235, 0.047)]
    n = 36
    an = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in prof]
    for a, b in zip(an[:-1], an[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for k in range(12):
        a = 2 * math.pi * k / 12
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=0.0014, matrix=Matrix.Translation((0.0285 * math.cos(a), 0.0285 * math.sin(a), 0.0425)))
    objet_bm(nom + "_CORPS", bm, D["fer"], P, lisse=50, loc=(x, y, 0))
    rng = np.random.default_rng(i)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=0.0245, radius2=0.0245, depth=0.002)
    for k in range(13):
        a, d = rng.uniform(0, 6.28), 0.019 * math.sqrt(rng.random())
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=rng.uniform(0.0022, 0.0062), matrix=Matrix.Translation((d * math.cos(a), d * math.sin(a), 0.0008)))
    objet_bm(nom + "_CHAPEAU", bm, D[cle], P, lisse=60, loc=(x, y, 0.0495))
    for s in (-1, 1):
        t = tore("%s_ANSE_%d" % (nom, s + 1), 0.0058, 0.0012, (x + s * 0.0305, y, 0.041), D["fer"], P, seg=18, seg2=6)
        t.rotation_euler = (math.pi / 2, 0, 0)
