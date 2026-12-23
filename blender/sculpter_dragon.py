"""Sculpture du dragon, de la grotte, de la porte du donjon et du rocher (table L'Antre du Dragon).

Formes organiques calculées en champs de distance (unités : centimètres), détail d'écailles posé sur un maillage
fin, puis normales et couleurs cuites sur un maillage léger pour le Quest. Résultat : blender/dragon_sculpt.blend
Usage : python3 blender/sculpter_dragon.py [piece ...]   (tete machoire cou grotte porte)
"""
import bpy
import math
import os
import sys
import io
import numpy as np
from PIL import Image
from mathutils import Vector
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes

DOSSIER = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(DOSSIER, "sculptures")
F = np.float32


class Champ:
    def __init__(self, bas, haut, pas):
        self.bas, self.pas = np.array(bas, F), pas
        n = [int(round((h - b) / pas)) + 1 for b, h in zip(bas, haut)]
        self.x = (bas[0] + pas * np.arange(n[0], dtype=F))[:, None, None]
        self.y = (bas[1] + pas * np.arange(n[1], dtype=F))[None, :, None]
        self.z = (bas[2] + pas * np.arange(n[2], dtype=F))[None, None, :]
        self.d = np.full(n, 1e3, F)

    def plus(self, d, k=0.0):
        if k <= 0:
            np.minimum(self.d, d, out=self.d)
        else:
            h = np.maximum(k - np.abs(self.d - d), 0) / k
            self.d = np.minimum(self.d, d) - h * h * k * 0.25

    def moins(self, d, k=0.0):
        d = -d
        if k <= 0:
            np.maximum(self.d, d, out=self.d)
        else:
            h = np.maximum(k - np.abs(self.d - d), 0) / k
            self.d = np.maximum(self.d, d) + h * h * k * 0.25

    def ell(self, c, r):
        q = np.sqrt(((self.x - c[0]) / r[0]) ** 2 + ((self.y - c[1]) / r[1]) ** 2 + ((self.z - c[2]) / r[2]) ** 2)
        return (q - 1) * min(r)

    def cap(self, a, b, ra, rb=None, aplati=(1, 1, 1)):
        rb = ra if rb is None else rb
        a, b = np.array(a, F), np.array(b, F)
        s = np.array(aplati, F)
        px, py, pz = (self.x - a[0]) / s[0], (self.y - a[1]) / s[1], (self.z - a[2]) / s[2]
        ba = (b - a) / s
        h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / float(ba @ ba), 0, 1)
        return np.sqrt((px - ba[0] * h) ** 2 + (py - ba[1] * h) ** 2 + (pz - ba[2] * h) ** 2) - (ra + (rb - ra) * h)

    def boite(self, c, r, arrondi=0.0):
        q = [np.abs(v - cc) - rr + arrondi for v, cc, rr in zip((self.x, self.y, self.z), c, r)]
        ext = np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2)
        return ext + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - arrondi

    def maille(self):
        v, f, _, _ = marching_cubes(self.d, 0.0)
        return v * self.pas + self.bas, f[:, ::-1]


def bezier(pts, n):
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    seg = len(p) - 3
    for k in range(n + 1):
        t = k / n * seg
        i = min(int(t), seg - 1)
        u = t - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def bruit3(p, echelle, graine, octaves=3):
    rng = np.random.default_rng(graine)
    t = np.zeros(len(p), F)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = rng.random((24, 24, 24)).astype(F)
        q = (p / echelle * 2 ** o + rng.random(3) * 24).T
        t += amp * map_coordinates(g, q, order=1, mode="grid-wrap")
        tot += amp
        amp *= 0.5
    return t / tot


def normales(v, f):
    n = np.zeros_like(v)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def ecailles(v, taille, graine, etire=(1, 1, 1)):
    """Renvoie (relief 0..1, joint 0..1, valeur par écaille) d'un pavage de Voronoï sur la surface."""
    rng = np.random.default_rng(graine)
    idx = rng.permutation(len(v))
    s = v / np.array(etire)
    pris = np.zeros(len(v), bool)
    arbre = cKDTree(s[idx[:min(len(v), 90000)]])
    base = idx[:min(len(v), 90000)]
    mort = np.zeros(len(base), bool)
    germes = []
    t = taille if np.ndim(taille) else np.full(len(v), taille)
    for i in range(len(base)):
        if mort[i]:
            continue
        germes.append(base[i])
        mort[arbre.query_ball_point(s[base[i]], t[base[i]])] = True
    germes = np.array(germes)
    d, j = cKDTree(s[germes]).query(s, k=2, workers=-1)
    bord = (d[:, 1] - d[:, 0]) / t
    relief = 1 - np.exp(-(bord * 2.6) ** 1.5)
    return relief, np.clip(1 - bord * 5, 0, 1), rng.random(len(germes))[j[:, 0]]


def objet(nom, v, f, couleur=None):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", (np.asarray(v, F) / 100).ravel())
    me.loops.add(len(f) * 3)
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32))
    me.update()
    me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if couleur is not None:
        c = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", np.c_[np.clip(couleur, 0, 1), np.ones(len(v))].astype(F).ravel())
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def cuire(nom, haut, triangles, taille, rugo=0.5, coat=0.0, cage=0.0012):
    """Simplifie le maillage fin, le déplie et cuit couleur (avec occlusion) + normales."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    bas = haut.copy()
    bas.data = haut.data.copy()
    bas.name = nom
    sc.collection.objects.link(bas)
    bpy.ops.object.select_all(action="DESELECT")
    bas.select_set(True)
    bpy.context.view_layer.objects.active = bas
    m = bas.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, triangles / len(bas.data.polygons))
    bpy.ops.object.modifier_apply(modifier="d")
    for a in list(bas.data.color_attributes):
        bas.data.color_attributes.remove(a)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    mh = bpy.data.materials.new(nom + "_haut")
    mh.use_nodes = True
    nt = mh.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Col"
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.012
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.85
    nt.links.new(at.outputs["Color"], mx.inputs[6])
    nt.links.new(ao.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    haut.data.materials.clear()
    haut.data.materials.append(mh)
    mb = bpy.data.materials.new("sculpt_" + nom.lower())
    mb.use_nodes = True
    nb = mb.node_tree
    p = nb.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rugo
    p.inputs["Coat Weight"].default_value = coat
    bas.data.materials.clear()
    bas.data.materials.append(mb)
    noeuds = {}
    for genre, espace in (("couleur", "sRGB"), ("normale", "Non-Color")):
        img = bpy.data.images.new("%s_%s" % (nom.lower(), genre), taille, taille, alpha=False)
        img.colorspace_settings.name = espace
        n = nb.nodes.new("ShaderNodeTexImage")
        n.image = img
        noeuds[genre] = n
    haut.select_set(True)
    bas.select_set(True)
    bpy.context.view_layer.objects.active = bas
    bk = sc.render.bake
    bk.use_selected_to_active = True
    bk.cage_extrusion = cage
    bk.max_ray_distance = cage * 3
    bk.margin = 8
    for genre, type_ in (("couleur", "EMIT"), ("normale", "NORMAL")):
        nb.nodes.active = noeuds[genre]
        bpy.ops.object.bake(type=type_)
        img = noeuds[genre].image
        img.filepath_raw = os.path.join(SORTIE, img.name + ".png")
        img.file_format = "PNG"
        img.pack()
    nb.links.new(noeuds["couleur"].outputs[0], p.inputs["Base Color"])
    nm = nb.nodes.new("ShaderNodeNormalMap")
    nb.links.new(noeuds["normale"].outputs[0], nm.inputs["Color"])
    nb.links.new(nm.outputs[0], p.inputs["Normal"])
    bpy.data.objects.remove(haut, do_unlink=True)
    print("%s : %d triangles" % (nom, len(bas.data.polygons)), flush=True)
    return bas


SOMBRE = np.array((0.030, 0.014, 0.020))
BORDEAUX = np.array((0.24, 0.022, 0.022))
OCRE = np.array((0.52, 0.17, 0.055))
CORNE = np.array((0.055, 0.042, 0.036))


def melange(a, b, t):
    return a * (1 - t[:, None]) + b * t[:, None]


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def peau(v, f, taille, graine, ventre, relief=0.040):
    n = normales(v, f)
    r, j, val = ecailles(v, taille, graine)
    r2, j2, val2 = ecailles(v, taille * 0.45, graine + 1)
    g = bruit3(v, 2.2, graine)
    v2 = v + n * ((r * relief * 1.3 + r2 * relief * 0.35 + (g - 0.5) * 0.10)[:, None])
    c = melange(SOMBRE, BORDEAUX, np.clip(0.25 + (g - 0.5) * 2.2 + (val - 0.5) * 0.55, 0, 1))
    c = melange(c, SOMBRE * 1.2, 0.72 * lisse(n[:, 2], 0.35, 0.95))
    c = melange(c, OCRE, np.clip(ventre + (val - 0.5) * 0.25 * (ventre > 0.05), 0, 1))
    c = c * (0.55 + 0.75 * r[:, None]) * (0.85 + 0.3 * val2[:, None])
    c = melange(c, c * 0.25, j * 0.8)
    return v2, c


def tete():
    P = 0.062
    h = Champ((-4.6, -4.2, -1.2), (4.6, 12.0, 8.4), P)
    h.plus(h.ell((0, 0.0, 2.9), (3.0, 3.2, 2.15)))
    h.plus(h.cap((0, 1.5, 2.7), (0, 9.4, 1.85), 2.15, 1.35, (1.15, 1, 0.92)), 1.2)
    h.plus(h.ell((0, 9.7, 2.05), (1.45, 1.45, 1.05)), 0.8)
    h.plus(h.cap((0, 3.0, 4.2), (0, 8.6, 3.0), 0.55, 0.45), 0.9)
    for s in (-1, 1):
        h.plus(h.ell((s * 2.35, -0.4, 1.7), (1.1, 2.2, 1.5)), 0.9)
        h.plus(h.cap((s * 1.15, 5.2, 3.65), (s * 2.15, 2.9, 4.55), 0.50, 0.68), 0.5)
        h.plus(h.cap((s * 2.15, 2.9, 4.55), (s * 2.7, 0.6, 4.7), 0.68, 0.48), 0.5)
        h.plus(h.cap((s * 2.75, 0.6, 4.7), (s * 3.3, -1.2, 5.3), 0.36, 0.06), 0.35)
        h.plus(h.cap((s * 2.15, 1.0, 0.9), (s * 1.62, 6.0, 0.85), 0.52, 0.45), 0.6)
        h.plus(h.cap((s * 1.62, 6.0, 0.85), (s * 1.05, 10.1, 1.05), 0.45, 0.42), 0.6)
        h.plus(h.cap((s * 1.9, 4.6, 2.0), (s * 1.2, 8.2, 1.9), 0.42, 0.3), 0.6)
        h.moins(h.ell((s * 2.45, 3.05, 3.42), (1.0, 1.15, 0.85)), 0.35)
        h.plus(h.ell((s * 0.78, 10.2, 2.75), (0.55, 0.62, 0.42)), 0.35)
        h.moins(h.ell((s * 0.98, 10.65, 2.85), (0.30, 0.42, 0.26)), 0.15)
        h.moins(h.cap((s * 1.55, 6.4, 3.0), (s * 1.15, 8.7, 2.6), 0.22, 0.16), 0.35)
        for k, (y, z, l) in enumerate(((-1.9, 2.6, 1.7), (-2.0, 1.4, 1.9), (-1.5, 0.3, 1.5))):
            h.plus(h.cap((s * 2.9, y, z), (s * (2.9 + l * 0.55), y - l, z + 0.25), 0.38, 0.05), 0.35)
    h.plus(h.cap((0, 9.3, 2.7), (0, 8.35, 4.75), 0.62, 0.05, (0.85, 1, 1)), 0.45)
    h.plus(h.cap((0, 7.4, 3.0), (0, 6.8, 3.95), 0.36, 0.05, (0.85, 1, 1)), 0.4)
    h.moins(h.boite((0, 6.3, -0.65), (5, 6.6, 1.15)), 0.12)
    for s in (0,):
        h.moins(h.cap((0, 0.5, 0.4), (0, 8.9, 0.55), 1.15, 0.72, (1.05, 1, 0.8)), 0.3)
    v, f = h.maille()
    fin = np.clip(1.15 - (v[:, 1] - 1) / 12, 0.55, 1.1)
    v2, c = peau(v, f, 0.46 * fin, 11, lisse(v[:, 2], 2.0, 0.7) * 0.75 * lisse(np.abs(v[:, 0]), 0.6, 1.2))
    dans = lisse(1.10 - v[:, 2] + 0 * v[:, 0], 0.0, 0.25) * (np.abs(v[:, 0]) < 1.55 - v[:, 1] * 0.055)
    c = melange(c, np.array((0.16, 0.012, 0.012)), np.clip(dans, 0, 1))
    pointe = lisse(v[:, 2], 3.35, 4.3) * (np.hypot(v[:, 0] / 0.85, v[:, 1] - 8.7) < 1.1)
    pointe = np.maximum(pointe, lisse(np.abs(v[:, 0]), 3.0, 3.6))
    pointe = np.maximum(pointe, lisse(v[:, 2], 5.0, 5.4) * (np.abs(v[:, 0]) < 0.5))
    c = melange(c, CORNE * 2.2, pointe)
    v2 = v2 * (1 - pointe[:, None]) + v * pointe[:, None]
    return cuire("DRAGON_TETE", objet("h", v2, f, c), 17000, 2048, rugo=0.56, coat=0.0)


def machoire():
    P = 0.06
    h = Champ((-4.0, -2.6, -2.4), (4.0, 11.4, 2.0), P)
    for s in (-1, 1):
        h.plus(h.cap((s * 2.15, -0.9, 0.35), (s * 2.0, 1.8, -0.55), 0.85, 0.72, (0.8, 1, 1)), 0.5)
        h.plus(h.cap((s * 2.0, 1.8, -0.55), (s * 1.45, 6.6, -0.75), 0.70, 0.55, (0.85, 1, 1)), 0.6)
        h.plus(h.cap((s * 1.45, 6.6, -0.75), (s * 0.7, 9.7, -0.7), 0.55, 0.6, (0.9, 1, 1)), 0.6)
        for k in range(4):
            y = -1.0 + k * 1.5
            h.plus(h.cap((s * (2.55 - k * 0.14), y, -0.6), (s * (3.35 - k * 0.22), y - 1.2, -1.05), 0.34, 0.05), 0.35)
    h.plus(h.ell((0, 9.6, -0.8), (1.15, 1.05, 0.62)), 0.6)
    h.plus(h.cap((0, 9.6, -1.1), (0, 9.2, -2.0), 0.4, 0.06), 0.4)
    h.plus(h.boite((0, 4.4, -1.15), (1.9, 5.4, 0.28), 0.2), 0.5)
    h.moins(h.boite((0, 5.0, 1.55), (5, 9.0, 1.72), 0.05), 0.12)
    v, f = h.maille()
    v2, c = peau(v, f, 0.42, 31, lisse(-v[:, 2], 0.3, 1.3) * 0.8)
    dessus = lisse(v[:, 2], -0.95, -0.80) * (np.abs(v[:, 0]) < 1.75 - v[:, 1] * 0.10) * (v[:, 1] < 9.7)
    c = melange(c, np.array((0.20, 0.014, 0.014)), dessus)
    v2 = v2 * (1 - dessus[:, None]) + v * dessus[:, None]
    return cuire("DRAGON_MACHOIRE", objet("h", v2, f, c), 8000, 1024, rugo=0.56, coat=0.0)


# axe du cou, en cm, dans le repère du plateau centré sur la charnière (x droite, y vers le fond, z hauteur)
COU = [(0.0, -0.6, 4.5), (-0.3, 2.2, 5.0), (-1.4, 5.4, 5.0), (-2.2, 8.8, 4.3), (-2.0, 11.6, 2.3), (-1.7, 13.0, 0.4)]


def cou():
    P = 0.075
    ax = bezier(COU, 46)
    h = Champ((-7.4, -3.4, -1.5), (6.0, 17.0, 9.6), P)
    n = len(ax)
    r = np.interp(np.linspace(0, 1, n), (0, 0.25, 0.6, 1), (2.35, 2.45, 2.75, 3.1))
    for k in range(n - 1):
        h.plus(h.cap(ax[k], ax[k + 1], r[k], r[k + 1], (1.0, 1, 1)), 0.0)
    v, f = h.maille()
    d, i = cKDTree(ax).query(v)
    rel = v - ax[i]
    bas = lisse(-rel[:, 2] / r[i], 0.15, 0.6)
    long_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(ax, axis=0), axis=1)])
    v2, c = peau(v, f, 0.62, 51, bas * 0.9, 0.050)
    pointe = lisse(d - r[i], 0.35, 0.8)
    c = melange(c, CORNE * 2.2, pointe)
    v2 = v2 * (1 - pointe[:, None]) + v * pointe[:, None]
    return cuire("DRAGON_COU", objet("h", v2, f, c), 15000, 2048, rugo=0.58)


# contour au sol de la grotte, en cm, même repère que le cou (le contour de collision du plateau est le même)
GROTTE = [(-6.3, 7.6), (-6.9, 11.0), (-6.6, 16.0), (-1.0, 18.3), (3.6, 13.5), (4.2, 8.4), (2.6, 5.6), (-2.6, 5.2)]


def dist_poly(x, y, pts):
    d = np.full(np.broadcast(x, y).shape, 1e9, F)
    s = np.ones_like(d)
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        wx, wy = x - a[0], y - a[1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = y >= a[1], y < b[1], ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def roche_couleur(v, n, graine, chaud=None):
    g, g2 = bruit3(v, 1.6, graine), bruit3(v, 0.5, graine + 3)
    c = melange(np.array((0.055, 0.048, 0.050)), np.array((0.20, 0.165, 0.145)), np.clip((g - 0.3) * 1.6 + (g2 - 0.5) * 0.7, 0, 1))
    mousse = np.clip((n[:, 2] - 0.55) * 2, 0, 1) * lisse(bruit3(v, 2.5, graine + 7), 0.52, 0.66)
    c = melange(c, np.array((0.045, 0.085, 0.022)), mousse * 0.8)
    if chaud is not None:
        c = melange(c, np.array((0.60, 0.10, 0.015)), chaud)
    return c


def grotte():
    P = 0.10
    h = Champ((-8.2, 3.6, -0.6), (5.6, 19.8, 9.4), P)
    d2 = dist_poly(h.x[:, :, 0], h.y[:, :, 0], GROTTE)[:, :, None]
    toit = 7.4 - 0.35 * np.abs(h.x + 1.5) - 0.20 * np.abs(h.y - 12.5)
    corps = np.maximum(d2 + 0.10 * h.z + 0.25, h.z - toit)
    h.plus(corps)
    rng = np.random.default_rng(5)
    for k in range(26):
        a = rng.uniform(0, len(GROTTE))
        i = int(a)
        p, q = np.array(GROTTE[i]), np.array(GROTTE[(i + 1) % len(GROTTE)])
        c = (p + (q - p) * (a - i)) * 0.80 + np.array((-1.4, 12.0)) * 0.20
        r = rng.uniform(0.7, 1.35)
        haut = rng.uniform(1.5, 6.6)
        h.plus(h.cap((c[0], c[1], -0.4), (c[0] + rng.uniform(-.5, .5), c[1] + rng.uniform(-.5, .5), haut), r, 0.12 + 0.1 * r), 0.35)
    ax = bezier(COU, 46)
    for k in range(10, len(ax) - 1):
        h.moins(h.cap(ax[k], ax[k + 1], 3.05), 0.5)
    h.d = np.maximum(h.d, -(h.z + 0.05))
    v, f = h.maille()
    n = normales(v, f)
    r, j, val = ecailles(v, 1.5, 71, (1, 1, 1.6))
    r2 = bruit3(v, 0.35, 72)
    g = bruit3(v, 1.1, 73)
    d, _ = cKDTree(ax).query(v)
    chaud = lisse(-d, -3.45, -2.95) * lisse(-v[:, 2], -5.5, -1.0)
    v2 = v + n * (((r - 0.7) * 0.22 + (r2 - 0.5) * 0.12 + (g - 0.5) * 0.35) * lisse(v[:, 2], -0.4, 0.4))[:, None]
    c = roche_couleur(v, normales(v2, f), 75, chaud * 0.7)
    c = melange(c, c * 0.3, j * 0.6)
    return cuire("GROTTE", objet("h", v2, f, c), 15000, 2048, rugo=0.85, cage=0.0045)


def porte():
    """Façade du donjon : deux tours, un arc, des créneaux. Origine au centre du seuil, y vers le fond."""
    P = 0.055
    h = Champ((-5.2, -1.7, -0.3), (5.2, 6.6, 9.9), P)
    tours = [(-3.55, 0.0, 1.25), (3.55, 0.0, 1.25)]
    for x, y, r in tours:
        rr = np.sqrt((h.x - x) ** 2 + (h.y - y) ** 2)
        h.plus(np.maximum(rr - r - 0.12 * np.maximum(0, 1.2 - h.z), np.abs(h.z - 4.0) - 4.4))
        h.plus(np.maximum(rr - r - 0.28, np.abs(h.z - 8.55) - 0.75))
        h.moins(np.maximum(rr - r + 0.22, np.abs(h.z - 9.3) - 0.95))
        ang = np.arctan2(h.y - y, h.x - x)
        cren = np.maximum(np.maximum(rr - r - 0.5, 0.62 * r - rr), np.maximum(np.abs(h.z - 9.35) - 0.35, 0.30 - np.abs(((ang / (2 * math.pi) * 6) % 1) - 0.5) * 1.6))
        h.moins(cren)
        for dz in (3.3, 6.2):
            h.moins(h.boite((x, y - r, dz), (0.16, 0.6, 0.62), 0.05))
    h.plus(h.boite((0, 0.35, 3.6), (3.4, 0.62, 3.75), 0.05))
    h.plus(h.boite((0, 0.35, 7.35), (3.3, 0.85, 0.30), 0.05))
    for k in range(5):
        h.plus(h.boite((-2.0 + k * 1.0, 0.0, 7.95), (0.30, 0.42, 0.42), 0.05))
    arc = np.minimum(np.maximum(np.abs(h.x) - 2.05, h.z - 2.6), np.sqrt(h.x ** 2 + (h.z - 2.6) ** 2) - 2.05)
    arc_ext = np.minimum(np.maximum(np.abs(h.x) - 2.55, h.z - 2.6), np.sqrt(h.x ** 2 + (h.z - 2.6) ** 2) - 2.55)
    h.plus(np.maximum(np.maximum(arc_ext, -arc), np.abs(h.y + 0.35) - 0.28))
    h.moins(np.maximum(arc, np.abs(h.y) - 3))
    for s in (-1, 1):
        h.plus(h.boite((s * 2.95, 3.6, 2.2), (0.42, 3.2, 2.3), 0.05))
    h.plus(h.boite((0, 6.0, 2.2), (3.3, 0.45, 2.3), 0.05))
    h.d = np.maximum(h.d, -(h.z + 0.05))
    v, f = h.maille()
    n = normales(v, f)
    x, y, z = v.T
    # appareillage de pierres : assises en z, joints décalés le long du mur (ou de l'angle sur les tours)
    u = np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), y, x)
    for tx, ty, r in tours:
        dans = np.hypot(x - tx, y - ty) < r + 0.55
        u = np.where(dans, np.arctan2(y - ty, x - tx) * r, u)
    hr = 0.62
    rang = np.floor(z / hr)
    fz = z / hr - rang
    lu = u / 1.05 + (rang % 2) * 0.5 + 0.13 * np.sin(rang * 12.9)
    col = np.floor(lu)
    fu = lu - col
    bord = np.minimum(np.minimum(fz, 1 - fz) * hr, np.minimum(fu, 1 - fu) * 1.05)
    plat = np.abs(n[:, 2]) < 0.6
    joint = np.where(plat, 1 - lisse(bord, 0.02, 0.085), 0)
    val = np.modf(np.abs(np.sin(rang * 127.1 + col * 311.7)) * 43758.5)[0]
    g = bruit3(v, 0.6, 91)
    v2 = v + n * (-joint * 0.085 + (g - 0.5) * 0.10 + (val - 0.5) * 0.05 * plat)[:, None]
    base = melange(np.array((0.10, 0.092, 0.088)), np.array((0.30, 0.265, 0.225)), np.clip(val * 0.75 + (g - 0.5) * 0.9 + 0.1, 0, 1))
    mousse = lisse(bruit3(v, 1.8, 95), 0.55, 0.7) * lisse(-z, -4.5, 0.5)
    base = melange(base, np.array((0.05, 0.085, 0.025)), mousse * 0.75)
    base = melange(base, base * 0.22, joint)
    return cuire("PORTE_DONJON", objet("h", v2, f, base), 14000, 2048, rugo=0.85)


def alleger(o):
    """Remplace les textures cuites par des JPEG (fichiers trois fois plus petits)."""
    for n in o.data.materials[0].node_tree.nodes:
        if n.type != "TEX_IMAGE":
            continue
        vieux = n.image
        espace, nom = vieux.colorspace_settings.name, vieux.name
        chemin = os.path.join(bpy.app.tempdir, nom + ".jpg")
        Image.open(io.BytesIO(vieux.packed_file.data)).convert("RGB").save(chemin, quality=93)
        img = bpy.data.images.load(chemin)
        img.colorspace_settings.name = espace
        img.pack()
        n.image = img
        bpy.data.images.remove(vieux)
        img.name = nom


PIECES = {"tete": tete, "machoire": machoire, "cou": cou, "grotte": grotte, "porte": porte}

if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in PIECES] or list(PIECES)
    os.makedirs(SORTIE, exist_ok=True)
    for nom in noms:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = PIECES[nom]()
        alleger(o)
        bpy.data.libraries.write(os.path.join(SORTIE, nom + ".blend"), {o}, compress=True)
