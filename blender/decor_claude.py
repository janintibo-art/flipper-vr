"""Objets 3D de la table CLAUDE : étincelle, livres, ampoules, tasse de thé, théière, grues en papier, crayons, fichier, lampe."""
import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
import decor_pirate as dp
import decor_dragon as dd
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm

ARGILE = (0.50, 0.105, 0.045)
CREME = (0.62, 0.56, 0.44)
NUIT = (0.012, 0.022, 0.060)
COUVERTURES = ["c_argile", "c_nuit", "c_sauge", "c_ocre", "c_prune", "c_creme", "c_sarcelle", "c_brique"]


def materiaux():
    n = mat
    D = {
        "papier": n("papier_creme", CREME, rugo=0.75),
        "papier_grue": n("papier_origami", (0.80, 0.74, 0.62), rugo=0.7, emission=(1.0, 0.85, 0.65), force=0.10),
        "papier_argile": n("papier_argile", ARGILE, rugo=0.7, emission=ARGILE, force=0.15),
        "argile": n("argile", ARGILE, rugo=0.45),
        "etincelle": n("etincelle_argile", (0.60, 0.13, 0.055), rugo=0.35, emission=(1.0, 0.24, 0.08), force=1.1),
        "nuit": n("laque_nuit", NUIT, rugo=0.3, coat=0.6),
        "laiton": n("laiton_doux", (0.78, 0.55, 0.22), metal=1.0, rugo=0.28),
        "fer": n("fer_brosse", (0.05, 0.05, 0.055), metal=0.8, rugo=0.45),
        "bois": n("noyer", (0.085, 0.040, 0.016), rugo=0.5),
        "bois_clair": n("chene_clair", (0.26, 0.15, 0.06), rugo=0.55),
        "porcelaine": n("porcelaine", (0.70, 0.68, 0.62), rugo=0.12, coat=0.8),
        "the": n("the_ambre", (0.55, 0.20, 0.03), rugo=0.05, emission=(1.0, 0.42, 0.06), force=0.9),
        "vapeur": n("vapeur", (1.0, 0.97, 0.92), rugo=0.9, alpha=0.14, emission=(1.0, 0.95, 0.88), force=0.3),
        "ampoule_a": n("ampoule_ambre", (0.90, 0.55, 0.20), rugo=0.08, alpha=0.92, emission=(1.0, 0.50, 0.12), force=0.9),
        "ampoule_b": n("ampoule_rose", (0.90, 0.40, 0.28), rugo=0.08, alpha=0.92, emission=(1.0, 0.30, 0.14), force=0.9),
        "ampoule_c": n("ampoule_ivoire", (0.90, 0.75, 0.50), rugo=0.08, alpha=0.92, emission=(1.0, 0.72, 0.38), force=0.9),
        "abat_jour": n("email_sauge", (0.10, 0.20, 0.13), rugo=0.25, coat=0.6),
        "lumiere_lampe": n("lumiere_lampe", (1.0, 0.85, 0.6), rugo=0.3, emission=(1.0, 0.72, 0.40), force=4.0),
        "encre": n("encre_bleue", (0.01, 0.02, 0.09), rugo=0.08, alpha=0.85),
        "mine": n("mine_graphite", (0.03, 0.03, 0.035), rugo=0.4),
        "gomme": n("gomme_rose", (0.75, 0.30, 0.28), rugo=0.8),
        "or": n("dorure", (1.0, 0.72, 0.28), metal=0.9, rugo=0.3),
        "c_argile": n("couv_argile", ARGILE, rugo=0.6),
        "c_nuit": n("couv_nuit", (0.020, 0.045, 0.15), rugo=0.6),
        "c_sauge": n("couv_sauge", (0.09, 0.16, 0.09), rugo=0.6),
        "c_ocre": n("couv_ocre", (0.42, 0.23, 0.04), rugo=0.6),
        "c_prune": n("couv_prune", (0.14, 0.03, 0.07), rugo=0.6),
        "c_creme": n("couv_creme", (0.45, 0.38, 0.27), rugo=0.6),
        "c_sarcelle": n("couv_sarcelle", (0.02, 0.13, 0.15), rugo=0.6),
        "c_brique": n("couv_brique", (0.26, 0.045, 0.025), rugo=0.6),
    }
    return D


def T(x=0.0, y=0.0, z=0.0, rz=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z")


class Lot:
    """Accumule des formes simples de plusieurs matériaux dans un seul objet."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def marquer(self, n0, m, lisse=False):
        if m not in self.mats:
            self.mats.append(m)
        i = self.mats.index(m)
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n0:]:
            f.material_index = i
            f.smooth = lisse

    def boite(self, taille, M4, m):
        n0 = len(self.bm.faces)
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=M4 @ Matrix.Diagonal((taille[0], taille[1], taille[2], 1)))
        self.marquer(n0, m)

    def cyl(self, r1, r2, h, M4, m, seg=16, lisse=True):
        n0 = len(self.bm.faces)
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=max(r1, 1e-5), radius2=max(r2, 1e-5), depth=h, matrix=M4 @ Matrix.Translation((0, 0, h / 2)))
        self.marquer(n0, m, lisse)
        if lisse:
            self.bm.faces.ensure_lookup_table()
            for f in self.bm.faces[n0:]:
                if len(f.verts) > 4:
                    f.smooth = False

    def sph(self, r, M4, m, seg=14, ech=(1, 1, 1)):
        n0 = len(self.bm.faces)
        bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r, matrix=M4 @ Matrix.Diagonal((ech[0], ech[1], ech[2], 1)))
        self.marquer(n0, m, True)

    def tour(self, profil, M4, m, seg=28):
        """Solide de révolution autour de Z à partir de (rayon, z)."""
        n0 = len(self.bm.faces)
        an = [[self.bm.verts.new(M4 @ Vector((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z))) for k in range(seg)] for r, z in profil]
        for a, b in zip(an[:-1], an[1:]):
            for k in range(seg):
                self.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
        self.bm.faces.new(list(reversed(an[0])))
        self.bm.faces.new(an[-1])
        self.marquer(n0, m, True)
        self.bm.faces.ensure_lookup_table()
        self.bm.faces[-1].smooth = self.bm.faces[-2].smooth = False

    def tube(self, pts, rayons, m, seg=10, aplati=1.0):
        n0 = len(self.bm.faces)
        if isinstance(rayons, (list, tuple)):
            rs = list(rayons)
            rayons = lambda t: float(np.interp(t, np.linspace(0, 1, len(rs)), rs))
        dp.bm_tube(self.bm, [Vector(p) for p in pts], rayons, seg=seg, aplati=aplati)
        self.marquer(n0, m, True)

    def objet(self, nom, parent, loc=None, rot=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        return objet_bm(nom, self.bm, self.mats, parent, loc=loc, rot=rot)


def livre(lot, M4, L, l, e, couv, D, dore=True):
    """Livre couché : dos du côté -Y, longueur L le long de X, base en z = 0."""
    lot.boite((L - 0.0016, l - 0.0010, e - 0.0012), M4 @ T(0, 0.0004, e / 2), D["papier"])
    for z in (0.0004, e - 0.0004):
        lot.boite((L, l, 0.0008), M4 @ T(0, 0, z), couv)
    lot.boite((L, 0.0008, e), M4 @ T(0, -l / 2, e / 2), couv)
    if dore:
        for x in (-L * 0.32, L * 0.32):
            lot.boite((L * 0.035, 0.0003, e * 0.98), M4 @ T(x, -l / 2 - 0.0004, e / 2), D["or"])


def pile(nom, x, y, z0, n, L, l, angle, P, D, graine=0, ep=(0.006, 0.011)):
    rng = np.random.default_rng(graine)
    lot = Lot()
    z = z0
    for k in range(n):
        e = rng.uniform(*ep)
        f = rng.uniform(0.82, 1.0)
        livre(lot, T(x + rng.uniform(-.003, .003), y + rng.uniform(-.003, .003), z, angle + rng.uniform(-.22, .22)), L * f, l * rng.uniform(0.85, 1.0), e, D[COUVERTURES[int(rng.integers(len(COUVERTURES)))]], D)
        z += e
    lot.objet(nom, P)
    return z


def rangee(nom, pts, P, D, graine=0, h=(0.022, 0.034), prof=0.012, z0=0.0, ep=(0.0035, 0.0085), dore=0.006, lot=None, trous=0.0):
    """Livres debout, serrés le long d'une ligne brisée. Avec lot, ajoute à un objet commun ; trous laisse des vides sur l'étagère."""
    rng = np.random.default_rng(graine)
    propre = lot is None
    lot = lot or Lot()
    debout = Matrix.Rotation(-math.pi / 2, 4, "Y")
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b)
        ang = math.atan2(b.y - a.y, b.x - a.x)
        s, lg = 0.0, (b - a).length
        while s < lg - ep[0] * 0.5:
            e = min(rng.uniform(*ep), lg - s)
            if rng.random() < trous:
                s += e * rng.uniform(2.0, 5.0)
                continue
            ht = rng.uniform(*h)
            p = a.lerp(b, (s + e) / lg)
            penche = rng.uniform(-0.05, 0.05)
            livre(lot, T(p.x, p.y, z0 + ht / 2, ang) @ Matrix.Rotation(penche, 4, "Y") @ debout, ht, prof * rng.uniform(0.82, 1.0), e * 0.94, D[COUVERTURES[int(rng.integers(len(COUVERTURES)))]], D, dore=e > dore)
            s += e
    return lot.objet(nom, P) if propre else lot


from peinture_claude import RAYONS


def bm_etincelle(lot, R, m, ep=0.5, M4=Matrix.Identity(4)):
    """Étoile à rayons inégaux, dans le plan XZ, face vers -Y."""
    for a, lg in RAYONS:
        a = math.radians(a + 4)
        o = M4 @ Matrix.Rotation(a, 4, "Y") @ Matrix.Diagonal((1, ep, 1, 1))
        lot.cyl(0.070 * R, 0.098 * R, lg * R * 0.93, o @ T(0, 0, 0.10 * R), m, seg=10)
        lot.sph(0.098 * R, o @ T(0, 0, (0.10 + lg * 0.93) * R), m, seg=10, ech=(1, 1, 0.8))
    lot.sph(0.19 * R, M4, m, seg=14, ech=(1, ep * 0.9, 1))


def etincelle(nom, parent, loc, R, D, incline=0.0, m=None):
    g = vide(nom, loc, parent)
    g.rotation_euler = (incline, 0, 0)
    lot = Lot()
    bm_etincelle(lot, R, m or D["etincelle"])
    lot.objet(nom + "_RAYONS", g)
    return g


def ampoule(i, x, y, cle, M, D, P):
    """Bumper en ampoule : une idée qui s'allume à chaque choc."""
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    lot = Lot()
    lot.tour([(0.036, 0.0), (0.036, 0.003), (0.033, 0.0045)], T(), D["nuit"], seg=40)
    lot.tour([(0.033, 0.0045), (0.034, 0.008), (0.031, 0.013), (0.0305, 0.0165), (0.026, 0.018), (0.015, 0.0225), (0.0125, 0.024)], T(), D["laiton"], seg=40)
    lot.tour([(0.0118, 0.024), (0.0118, 0.0265), (0.0105, 0.0272), (0.0118, 0.028), (0.0118, 0.0300), (0.0105, 0.0307), (0.0118, 0.0314), (0.0118, 0.0335), (0.0105, 0.0342), (0.0112, 0.035)], T(), D["fer"], seg=24)
    lot.objet(nom + "_CORPS", P, loc=(x, y, 0))
    tore(nom + "_ANNEAU", 0.030, 0.0022, (x, y, 0.014), M["chrome"], P)
    lot = Lot()
    prof = [(0.0100, 0.0345), (0.0112, 0.038), (0.0150, 0.0425), (0.0195, 0.048), (0.0222, 0.0545), (0.0228, 0.060), (0.0212, 0.0655), (0.0172, 0.0705), (0.0110, 0.0742), (0.0045, 0.0758)]
    lot.tour(prof, T(), D[cle], seg=28)
    lot.objet(nom + "_CHAPEAU", P, loc=(x, y, 0))


def tasse(nom, x, y, P, D, r=0.0335, anse=0.0):
    """Tasse de thé encastrée dans le plateau : la bille y prend un bain."""
    g = vide(nom, (x, y, 0), P)
    g.rotation_euler = (0, 0, anse)
    lot = Lot()
    lot.tour([(r, 0.0), (r + 0.001, 0.0008), (r * 0.90, 0.0014), (0.0196, 0.0009)], T(), D["porcelaine"], seg=40)
    lot.objet(nom + "_SOUCOUPE", g, loc=(0, 0, 0.0001))
    tore(nom + "_FILET", r * 0.95, 0.0005, (0, 0, 0.0013), D["argile"], g, seg=40, seg2=6)
    cylindre(nom + "_THE", 0.0180, 0.0005, (0, 0, 0.0011), D["the"], g, segments=36)
    tore(nom + "_BORD", 0.0188, 0.0019, (0, 0, 0.0022), D["porcelaine"], g, seg=40, seg2=10)
    o = tore(nom + "_ANSE", 0.0062, 0.0016, (0.0255, 0, 0.0020), D["porcelaine"], g, seg=20, seg2=8)
    o.scale = (1.0, 0.8, 0.7)
    v = vide(nom + "_VAPEUR", (x, y, 0.006), P)
    lot = Lot()
    for k in range(3):
        a0 = k * 2.1
        pts = [(0.0065 * math.cos(a0 + t * 2.4) * (1 - 0.4 * t) + 0.004 * math.sin(t * 5 + k), 0.0065 * math.sin(a0 + t * 2.4) * (1 - 0.4 * t), 0.004 + t * (0.040 + 0.006 * k)) for t in np.linspace(0, 1, 12)]
        lot.tube(pts, [0.0005 + 0.0024 * math.sin(math.pi * t) ** 0.7 for t in np.linspace(0.02, 0.98, 12)], D["vapeur"], seg=6, aplati=0.35)
    lot.objet(nom + "_VAPEUR_FILETS", v)
    return v


def theiere(nom, loc, rz, D, P, e=1.0):
    g = vide(nom, loc, P)
    g.rotation_euler = (0, 0, rz)
    g.scale = (e, e, e)
    lot = Lot()
    lot.tour([(0.010, 0.0), (0.0125, 0.0012), (0.0185, 0.007), (0.0205, 0.014), (0.0190, 0.021), (0.0140, 0.0262), (0.0098, 0.0278)], T(), D["porcelaine"])
    lot.tour([(0.0102, 0.0276), (0.0090, 0.0296), (0.0050, 0.0312), (0.0022, 0.0318)], T(), D["argile"])
    lot.sph(0.0030, T(0, 0, 0.0342), D["laiton"], seg=10)
    lot.tube([(0.0165, 0, 0.009), (0.026, 0, 0.012), (0.0305, 0, 0.019), (0.0345, 0, 0.0265)], [0.0052, 0.0042, 0.0032, 0.0026], D["porcelaine"], seg=10)
    lot.tube([(-0.0175, 0, 0.0215), (-0.0285, 0, 0.0230), (-0.0320, 0, 0.0150), (-0.0270, 0, 0.0075), (-0.0185, 0, 0.0070)], 0.0021, D["porcelaine"], seg=8)
    lot.tour([(0.0206, 0.0128), (0.0209, 0.0140), (0.0206, 0.0152)], T(), D["argile"])
    lot.objet(nom + "_CORPS", g)
    return g


def crayon(lot, M4, L, r, couv, D, gomme=True):
    """Crayon le long de +Z : pointe en haut."""
    lot.cyl(r, r, L * 0.80, M4, couv, seg=6, lisse=False)
    lot.cyl(r, r * 0.32, L * 0.14, M4 @ T(0, 0, L * 0.80), D["bois_clair"], seg=6)
    lot.cyl(r * 0.32, 0.0, L * 0.06, M4 @ T(0, 0, L * 0.94), D["mine"], seg=6)
    if gomme:
        lot.cyl(r * 1.06, r * 1.06, L * 0.06, M4 @ T(0, 0, -L * 0.06), D["laiton"], seg=10)
        lot.cyl(r * 0.95, r * 0.90, L * 0.07, M4 @ T(0, 0, -L * 0.13), D["gomme"], seg=10)


def pot_crayons(nom, x, y, P, D, h=0.032, r=0.0128, graine=0):
    rng = np.random.default_rng(graine)
    lot = Lot()
    lot.tour([(r * 0.92, 0.0), (r, 0.002), (r, h), (r * 0.86, h), (r * 0.86, h - 0.003)], T(), D["argile"], seg=24)
    lot.tour([(r, h * 0.58), (r + 0.0005, h * 0.62), (r, h * 0.66)], T(), D["porcelaine"], seg=24)
    for k in range(6):
        a = k * 1.05 + rng.uniform(-.3, .3)
        d = r * 0.50
        incl = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rng.uniform(0.10, 0.26), 4, "Y")
        crayon(lot, T(d * math.cos(a), d * math.sin(a), h * 0.25) @ incl, rng.uniform(0.042, 0.056), 0.0021, D[COUVERTURES[(k * 3 + graine) % len(COUVERTURES)]], D, gomme=False)
    return lot.objet(nom, P, loc=(x, y, 0))


def lampe(nom, loc, rz, D, P, e=1.0, nom_lumiere=None):
    """Lampe de bureau articulée, abat-jour émaillé tourné vers +X."""
    g = vide(nom, loc, P)
    g.rotation_euler = (0, 0, rz)
    g.scale = (e, e, e)
    lot = Lot()
    lot.tour([(0.016, 0.0), (0.016, 0.0025), (0.013, 0.004), (0.004, 0.0052)], T(), D["abat_jour"])
    a, b, c = Vector((0, 0, 0.005)), Vector((-0.012, 0, 0.034)), Vector((0.016, 0, 0.058))
    lot.tube([a, b], 0.0014, D["laiton"], seg=8)
    lot.tube([b, c], 0.0014, D["laiton"], seg=8)
    for p in (a, b, c):
        lot.sph(0.0026, T(*p), D["laiton"], seg=10)
    o = T(*c) @ Matrix.Rotation(math.radians(118), 4, "Y")
    lot.tour([(0.0045, 0.0), (0.0060, 0.004), (0.0150, 0.020), (0.0158, 0.0205)], o, D["abat_jour"])
    lot.sph(0.0062, o @ T(0, 0, 0.013), D["lumiere_lampe"], seg=12)
    lot.objet(nom + "_CORPS", g)
    return g


def bm_grue_corps(e):
    P_ = lambda x, y, z: Vector((x * e, y * e, z * e))
    bm = bmesh.new()
    av, ar, bas = P_(0.19, 0, 0.0), P_(-0.19, 0, 0.0), P_(0, 0, -0.10)
    for s in (-1, 1):
        haut = P_(0, s * 0.035, 0.075)
        bm.faces.new([bm.verts.new(p) for p in (av, bas, haut)])
        bm.faces.new([bm.verts.new(p) for p in (bas, ar, haut)])
        # cou et queue, repliés en deux
        bm.faces.new([bm.verts.new(p) for p in (av, P_(0.08, s * 0.02, 0.065), P_(0.41, 0, 0.42))])
        bm.faces.new([bm.verts.new(p) for p in (ar, P_(-0.08, s * 0.02, 0.065), P_(-0.47, 0, 0.40))])
        bm.faces.new([bm.verts.new(p) for p in (P_(0.41, 0, 0.42), P_(0.385, s * 0.012, 0.345), P_(0.56, 0, 0.31))])
    bm.faces.new([bm.verts.new(p) for p in (P_(0, -0.035, 0.075), P_(0.08, 0, 0.066), P_(0, 0.035, 0.075), P_(-0.08, 0, 0.066))])
    return bm


def grue(nom, loc, rz, envergure, D, P, m=None, incline=0.0):
    """Grue en papier plié ; les ailes sont des objets à part pour battre."""
    e = envergure
    m = m or D["papier_grue"]
    g = vide(nom, loc, P)
    g.rotation_euler = (0, incline, rz)
    objet_bm(nom + "_CORPS", bm_grue_corps(e), m, g)
    for s, c in ((1, "G"), (-1, "D")):
        bm = bmesh.new()
        r0, r1, bout, pli = Vector((0.15 * e, 0, 0)), Vector((-0.15 * e, 0, 0)), Vector((0.02 * e, s * 0.50 * e, 0.17 * e)), Vector((0.0, s * 0.20 * e, 0.105 * e))
        bm.faces.new([bm.verts.new(p) for p in (r0, pli, bout)])
        bm.faces.new([bm.verts.new(p) for p in (pli, r1, bout)])
        bm.faces.new([bm.verts.new(p) for p in (r0, r1, pli)])
        objet_bm("%s_AILE_%s" % (nom, c), bm, m, g, loc=(0, s * 0.03 * e, 0.07 * e))
    return g


def plume_encrier(nom, loc, rz, D, P, e=1.0):
    g = vide(nom, loc, P)
    g.rotation_euler = (0, 0, rz)
    g.scale = (e, e, e)
    lot = Lot()
    lot.tour([(0.0105, 0.0), (0.0115, 0.0015), (0.0115, 0.011), (0.0085, 0.0145), (0.0052, 0.0155), (0.0052, 0.0185)], T(), D["encre"], seg=20)
    lot.tour([(0.0060, 0.0185), (0.0064, 0.0195), (0.0060, 0.0205), (0.0040, 0.0205)], T(), D["laiton"], seg=20)
    base, bout = Vector((0, 0, 0.012)), Vector((0.026, 0.008, 0.068))
    lot.tube([base, base.lerp(bout, 0.5) + Vector((-0.002, 0, 0.002)), bout], [0.0009, 0.0007, 0.0003], D["papier"], seg=6)
    lot.objet(nom + "_ENCRIER", g)
    bm = bmesh.new()
    axe = (bout - base)
    lat = axe.cross(Vector((0, 1, 0.2))).normalized()
    n = 14
    for cote in (-1, 1):
        for k in range(n):
            t0, t1 = 0.30 + 0.70 * k / n, 0.30 + 0.70 * (k + 1) / n
            w0, w1 = (0.0085 * math.sin(math.pi * ((t - 0.30) / 0.70) ** 0.75) for t in (t0, t1))
            p0, p1 = base + axe * t0, base + axe * t1
            bm.faces.new([bm.verts.new(p) for p in (p0, p1, p1 + lat * cote * w1 + axe.normalized() * 0.003, p0 + lat * cote * w0 + axe.normalized() * 0.003)])
    objet_bm(nom + "_PLUME", bm, D["papier_argile"], g)
    return g


def fichier(nom, x0, x1, y0, y1, h, P, D):
    """Meuble à tiroirs de bibliothèque : les outils de Claude."""
    lot = Lot()
    cx, cy, w, p = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    lot.boite((w, p, h), T(cx, cy, h / 2), D["bois"])
    lot.boite((w + 0.003, p + 0.003, 0.0015), T(cx, cy, h + 0.0007), D["bois_clair"])
    for i in range(2):
        for j in range(3):
            x = x0 + w * (0.27 + 0.46 * i)
            z = h * (0.19 + 0.31 * j)
            lot.boite((w * 0.40, 0.0012, h * 0.25), T(x, y0 - 0.0006, z), D["bois_clair"])
            lot.boite((w * 0.22, 0.0005, h * 0.085), T(x, y0 - 0.0014, z + h * 0.045), D["papier"])
            lot.sph(0.0013, T(x, y0 - 0.0020, z - h * 0.06), D["laiton"], seg=8)
    return lot.objet(nom, P)


def cible_question(nom, D, g, m_face):
    lot = Lot()
    lot.boite((0.012, 0.004, 0.016), T(0, 0.004, 0.008), D["fer"])
    lot.cyl(0.0122, 0.0122, 0.003, T(0, 0.0015, 0.0185) @ Matrix.Rotation(math.pi / 2, 4, "X"), D["laiton"], seg=28)
    lot.cyl(0.0105, 0.0105, 0.0012, T(0, -0.0015, 0.0185) @ Matrix.Rotation(math.pi / 2, 4, "X"), m_face, seg=28)
    lot.objet(nom, g)
    dd.texte(nom + "_SIGNE", "?", 0.017, (0, -0.0031, 0.0185), D["papier"], g, rot=(math.pi / 2, 0, 0), fonte="DMSerifDisplay-Regular")
