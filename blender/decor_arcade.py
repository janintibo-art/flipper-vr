import math
import bmesh
import bpy
from mathutils import Vector

import generer_flipper as gf
import atlas_arcade as aa
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm

LUMINEUX = {"e": 3.0, "c": 0.6, "y": 0.25, "p": 0.4}


def _lineaire(c):
    return tuple((v / 255.0) ** 2.2 for v in c)


def mat_pixel(ch):
    c = aa.PALETTE[ch]
    lin = _lineaire(c)
    force = LUMINEUX.get(ch, 0.0)
    return mat("pixel_" + ch + ("_maj" if ch.isupper() else ""), lin, rugo=0.45, coat=0.3,
               emission=lin if force else None, force=force)


def voxels(nom, lignes, px, parent, loc=(0, 0, 0), rot=(0, 0, 0), profondeur=2, garder=None, exclure="", centre=True,
           mats=None):
    """Extrude un sprite pixel art en voxels (plan XZ, face avant vers -Y). Une seule maillage, faces cachées retirées."""
    h = len(lignes)
    w = max(len(l) for l in lignes)
    plein = {}
    for j, ligne in enumerate(lignes):
        for i, ch in enumerate(ligne):
            if ch in aa.PALETTE and ch not in exclure and (garder is None or garder(i, j, ch)):
                plein[(i, j)] = ch
    if not plein:
        return None
    ordre = sorted(set(plein.values()))
    index = {ch: k for k, ch in enumerate(ordre)}
    bm = bmesh.new()
    ox = -w * px / 2 if centre else 0.0
    oz = h * px if centre else h * px
    e = profondeur * px / 2
    for (i, j), ch in plein.items():
        x0, x1 = ox + i * px, ox + (i + 1) * px
        z1 = oz - j * px - (h * px / 2 if centre else 0)
        z0 = z1 - px
        v = [bm.verts.new(p) for p in ((x0, -e, z0), (x1, -e, z0), (x1, e, z0), (x0, e, z0),
                                         (x0, -e, z1), (x1, -e, z1), (x1, e, z1), (x0, e, z1))]
        faces = [((0, 1, 5, 4), True), ((2, 3, 7, 6), True),
                 ((1, 2, 6, 5), (i + 1, j) not in plein), ((3, 0, 4, 7), (i - 1, j) not in plein),
                 ((4, 5, 6, 7), (i, j - 1) not in plein), ((3, 2, 1, 0), (i, j + 1) not in plein)]
        for idx, garde in faces:
            if garde:
                f = bm.faces.new([v[k] for k in idx])
                f.material_index = index[ch]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=px * 0.001)
    bm.normal_update()
    mlist = [(mats or {}).get(ch) or mat_pixel(ch) for ch in ordre]
    o = objet_bm(nom, bm, mlist, parent)
    o.location = loc
    o.rotation_euler = rot
    return o


def sprite_voxel(nom, sprite, hauteur, parent, loc=(0, 0, 0), rot=(0, 0, 0), profondeur=2, **k):
    lignes = aa.SPRITES[sprite]
    return voxels(nom, lignes, hauteur / len(lignes), parent, loc, rot, profondeur, **k)


def tete_boss(nom, pos, rot_z, M, parent, hauteur=0.06):
    """Tête de dragon boss en voxels ; noeuds NOM_TETE, NOM_YEUX_0 et NOM_YEUX_2 animés par les règles."""
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot_z)
    t = vide(nom + "_TETE", (0, 0, 0), g)
    lignes = aa.SPRITES["boss"]
    px = hauteur / len(lignes)
    w = len(lignes[0])
    voxels(nom + "_CRANE", lignes, px, t, profondeur=6, exclure="e")
    voxels(nom + "_NUQUE", lignes[4:15], px, t, loc=(0, 4 * px, -2 * px), profondeur=4, exclure="e")
    for cote, sx in ((0, -1), (2, 1)):
        o = voxels("%s_YEUX_%d" % (nom, cote), lignes, px, t, profondeur=6.4, garder=lambda i, j, ch, sx=sx: ch == "e" and (i < w / 2) == (sx < 0),
                   mats={"e": M["yeux"]})
    cylindre(nom + "_COU", hauteur * 0.22, hauteur * 0.9, (0, px * 3, -hauteur * 1.3), mat_pixel("R"), g, segments=8)
    return g


def joystick(nom, pos, M, parent, echelle=1.0, couleur="r"):
    g = vide(nom, pos, parent)
    g.scale = (echelle,) * 3
    boite(nom + "_SOCLE", 0.03, 0.03, 0.004, (0, 0, 0.002), M["noir_mat"], g, biseau=0.001)
    cylindre(nom + "_JUPE", 0.008, 0.003, (0, 0, 0.004), M["chrome_noir"], g, segments=16)
    cylindre(nom + "_MANCHE", 0.0018, 0.03, (0, 0, 0.006), M["chrome"], g, segments=10)
    sphere(nom + "_BOULE", 0.0075, (0, 0, 0.037), mat_pixel(couleur), g, seg=20, anneaux=12)
    return g


def bouton_arcade(nom, pos, r, m, M, parent):
    g = vide(nom, pos, parent)
    cylindre(nom + "_BAGUE", r * 1.25, r * 0.25, (0, 0, 0), M["noir_mat"], g, segments=24)
    cylindre(nom + "_CHAPEAU", r, r * 0.45, (0, 0, r * 0.2), m, g, segments=24, biseau=r * 0.15)
    return g


def cartouche(nom, pos, rot, M, parent, cellule="ville", echelle=1.0):
    g = vide(nom, pos, parent)
    g.rotation_euler = rot
    g.scale = (echelle,) * 3
    boite(nom + "_COQUE", 0.06, 0.012, 0.07, (0, 0, 0.035), M["coque_grise"], g, biseau=0.002)
    boite(nom + "_PRISE", 0.05, 0.008, 0.012, (0, 0, -0.004), M["chrome_satin"], g, biseau=0.001)
    for k in range(5):
        boite("%s_STRIE_%d" % (nom, k), 0.04, 0.001, 0.002, (0, -0.0062, 0.062 - k * 0.004), M["noir_mat"], g)
    _plaque_uv(nom + "_ETIQUETTE", 0.046, 0.04, (0, -0.0062, 0.032), cellule, M["art"], g)
    return g


def _plaque_uv(nom, w, h, centre, cellule, m, parent, normale_y=-1):
    u0, v0, u1, v1 = aa.uv_cellule(cellule)
    bm = bmesh.new()
    cx, cy, cz = centre
    vs = [bm.verts.new(p) for p in ((cx - w / 2, cy, cz - h / 2), (cx + w / 2, cy, cz - h / 2), (cx + w / 2, cy, cz + h / 2), (cx - w / 2, cy, cz + h / 2))]
    f = bm.faces.new(vs)
    lay = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        t = (l.vert.co.x - cx) / w + 0.5
        if normale_y > 0:
            t = 1 - t
        l[lay].uv = (u0 + (u1 - u0) * t, v0 + (v1 - v0) * ((l.vert.co.z - cz) / h + 0.5))
    bm.normal_update()
    if (f.normal.y > 0) != (normale_y > 0):
        f.normal_flip()
    return objet_bm(nom, bm, m, parent)


def borne(nom, pos, rot_z, M, parent, echelle=1.0, cellule="puce", couleur="neon_magenta", ecran=None):
    """Borne d'arcade générique (silhouette classique, sans marque), façade vers +Y."""
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot_z)
    g.scale = (echelle,) * 3
    L, P_ = 0.06, 0.07
    prof = [(0.0, 0.0), (P_, 0.0), (P_, 0.150), (P_ * 1.12, 0.163), (P_ * 0.78, 0.176), (P_ * 0.56, 0.236),
            (P_ * 0.72, 0.240), (P_ * 0.72, 0.266), (0.0, 0.266)]
    bm = bmesh.new()
    gauche = [bm.verts.new((-L / 2, y, z)) for y, z in prof]
    droite = [bm.verts.new((L / 2, y, z)) for y, z in prof]
    bm.faces.new(gauche)
    bm.faces.new(list(reversed(droite)))
    n = len(prof)
    for k in range(n):
        bm.faces.new((gauche[k], gauche[(k + 1) % n], droite[(k + 1) % n], droite[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm(nom + "_CAISSE", bm, M["borne"], g)
    e = _plaque_uv(nom + "_ECRAN", L * 0.80, 0.052, (0, 0, 0), cellule, ecran or M["art_lumineux"], g, normale_y=1)
    e.location = (0, P_ * 0.672, 0.206)
    e.rotation_euler = (-math.atan2(P_ * 0.22, 0.060), 0, 0)
    m = _plaque_uv(nom + "_FRONTON", L * 0.92, 0.020, (0, 0, 0), "puce", M[couleur], g, normale_y=1)
    m.location = (0, P_ * 0.722, 0.253)
    pan = vide(nom + "_PANNEAU", (0, P_ * 0.95, 0.170), g)
    pan.rotation_euler = (-math.atan2(0.013, P_ * 0.34), 0, 0)
    sphere(nom + "_BOULE", 0.0035, (-L * 0.22, 0, 0.012), mat_pixel("r"), pan, seg=10, anneaux=6)
    cylindre(nom + "_MANCHE", 0.0008, 0.010, (-L * 0.22, 0, 0.001), M["chrome"], pan, segments=6)
    for k, ch in enumerate("ycg"):
        cylindre("%s_BOUTON_%d" % (nom, k), 0.0026, 0.002, (L * (0.02 + k * 0.11), 0, 0.001), mat_pixel(ch), pan, segments=10)
    for sx in (-1, 1):
        boite("%s_LISERE_%d" % (nom, sx + 1), 0.002, P_ * 1.1, 0.002, (sx * (L / 2 + 0.001), P_ * 0.55, 0.15), M[couleur], g)
    return g


def nuage(nom, pos, px, parent, M):
    lignes = ["..wwww....", ".wwwwwww..", "wwwwwwwwww", "wwwwwwwwww", ".cccccccc."]
    return voxels(nom, lignes, px, parent, pos, (0, 0, 0), profondeur=3, mats={"c": M["plastique_blanc"]})


def arbre_pixel(nom, pos, px, parent):
    lignes = ["..gggg..", ".gGgggg.", "ggggGggg", "gGgggggg", ".gggggG.", "...mm...", "...mm...", "...mm..."]
    return voxels(nom, lignes, px, parent, pos, (0, 0, 0), profondeur=5)


def pile_pieces(nom, pos, n, M, parent):
    g = vide(nom, pos, parent)
    for k in range(n):
        cylindre("%s_%d" % (nom, k), 0.009, 0.003, ((k % 2) * 0.001, 0, k * 0.0031), M["or"], g, segments=20)
    return g
