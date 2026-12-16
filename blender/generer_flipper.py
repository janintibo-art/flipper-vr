import bpy
import bmesh
import math
import os
import sys
import tempfile
import numpy as np
from mathutils import Vector, Matrix

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import police_dmd

RACINE = os.path.dirname(DOSSIER)
SORTIE_GLB = os.path.join(RACINE, "assets", "modeles", "flipper.glb")
DOSSIER_TEX = os.path.join(tempfile.gettempdir(), "flipper_vr_textures")

TITRE_1 = "STELLAR"
TITRE_2 = "FORGE"

PENTE = math.radians(6.5)
TP = math.tan(PENTE)
L_PF = 1.067
W_PF = 0.514
CX = -0.019
CAB_Y0 = -0.68
CAB_Y1 = 0.68
EP = 0.019
CAB_W = W_PF + 2 * EP
Z_BAS = 0.62
Z_AVANT = 0.92
RETRAIT_VITRE = 0.115
Y_PF0 = CAB_Y0 + EP + 0.002
BB_Y0 = 0.42
BB_Z0 = 1.045
BB_H = 0.80
BB_W = 0.58

MUR_H = 0.035
RAYON_BILLE = 0.0135


def z_haut(y):
    return Z_AVANT + (y - CAB_Y0) * TP


ORIGINE_PF = Vector((0.0, Y_PF0, z_haut(Y_PF0) - RETRAIT_VITRE))


def dimensions(largeur, longueur, cab_y0, cab_y1, bb_w, bb_y0, cx, x_lanceur):
    global W_PF, L_PF, CAB_Y0, CAB_Y1, CAB_W, Y_PF0, BB_W, BB_Y0, ORIGINE_PF, CX, X_LANCEUR, CENTRE_ARCHE
    W_PF, L_PF = largeur, longueur
    CAB_Y0, CAB_Y1 = cab_y0, cab_y1
    CAB_W = W_PF + 2 * EP
    Y_PF0 = CAB_Y0 + EP + 0.002
    BB_W, BB_Y0 = bb_w, bb_y0
    ORIGINE_PF = Vector((0.0, Y_PF0, z_haut(Y_PF0) - RETRAIT_VITRE))
    CX, X_LANCEUR = cx, x_lanceur
    CENTRE_ARCHE = (0.0, L_PF - W_PF / 2)


def remise_a_zero():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(DOSSIER_TEX, exist_ok=True)


def lier(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def vide(nom, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None)
    o.empty_display_size = 0.02
    o.location = loc
    return lier(o, parent)


MATS = {}


def principe(m):
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], out.inputs[0])
    return b


def mat(nom, couleur=(0.8, 0.8, 0.8), metal=0.0, rugo=0.5, emission=None, force=0.0,
        alpha=1.0, coat=0.0, image=None, image_emission=False, transmission=0.0):
    if nom in MATS:
        return MATS[nom]
    m = bpy.data.materials.new(nom)
    b = principe(m)
    b.inputs["Base Color"].default_value = (*couleur, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rugo
    if coat > 0:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.03
    if transmission > 0:
        b.inputs["Transmission Weight"].default_value = transmission
    if emission is not None:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = force
    if image is not None:
        nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        t.interpolation = "Linear"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if image_emission:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = force
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
        try:
            m.blend_method = "BLEND"
        except Exception:
            pass
    m.diffuse_color = (*couleur, alpha)
    MATS[nom] = m
    return m


def lisser(bm, angle_deg):
    a = math.radians(angle_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if e.calc_face_angle(math.pi) > a:
            e.smooth = False


def objet_bm(nom, bm, mats, parent=None, lisse=None, loc=None, rot=None):
    if lisse is not None:
        lisser(bm, lisse)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    if not isinstance(mats, (list, tuple)):
        mats = [mats]
    for m in mats:
        if m is not None:
            me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    if loc is not None:
        o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    return lier(o, parent)


def bm_boite(sx, sy, sz, centre=(0, 0, 0), biseau=0.0, segments=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx + centre[0], v.co.y * sy + centre[1], v.co.z * sz + centre[2]))
    if biseau > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=biseau, segments=segments,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def boite(nom, sx, sy, sz, centre, m, parent=None, biseau=0.0, segments=3):
    return objet_bm(nom, bm_boite(sx, sy, sz, centre, biseau, segments), m, parent, lisse=35)


def bm_prisme(points, z0, z1, biseau=0.0, segments=2):
    bm = bmesh.new()
    bas = [bm.verts.new((p[0], p[1], z0)) for p in points]
    haut = [bm.verts.new((p[0], p[1], z1)) for p in points]
    n = len(points)
    aire = sum(points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1] for i in range(n))
    if aire < 0:
        bas.reverse()
        haut.reverse()
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if biseau > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=biseau, segments=segments,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def prisme(nom, points, z0, z1, m, parent=None, biseau=0.0, lisse=35):
    return objet_bm(nom, bm_prisme(points, z0, z1, biseau), m, parent, lisse=lisse)


def contour_epais(points, ep):
    n = len(points)
    g, d = [], []
    for i in range(n):
        p = Vector((points[i][0], points[i][1]))
        if i == 0:
            t = (Vector(points[1]) - p).normalized()
            nrm = Vector((-t.y, t.x))
            k = 1.0
        elif i == n - 1:
            t = (p - Vector(points[i - 1])).normalized()
            nrm = Vector((-t.y, t.x))
            k = 1.0
        else:
            t1 = (p - Vector(points[i - 1])).normalized()
            t2 = (Vector(points[i + 1]) - p).normalized()
            n1 = Vector((-t1.y, t1.x))
            n2 = Vector((-t2.y, t2.x))
            nrm = (n1 + n2).normalized()
            k = 1.0 / max(0.3, nrm.dot(n1))
        g.append(p + nrm * ep * 0.5 * k)
        d.append(p - nrm * ep * 0.5 * k)
    return [tuple(v) for v in g] + [tuple(v) for v in reversed(d)]


def mur(nom, points, ep, h, m, parent, z0=0.0, biseau=0.0012, collision=True):
    contour = contour_epais(points, ep)
    o = prisme(nom, contour, z0, z0 + h, m, parent, biseau=biseau)
    if collision:
        contour_c = contour_epais(points, max(ep, 0.006))
        prisme("COL_" + nom, contour_c, -0.005, 0.10, MAT_COL, parent, lisse=None)
    return o


def bm_cylindre(r, h, segments=32, z0=0.0, r2=None, axe="Z"):
    bm = bmesh.new()
    r2 = r if r2 is None else r2
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=r, radius2=r2, depth=h)
    for v in bm.verts:
        v.co.z += z0 + h / 2
    if axe == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    elif axe == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, "X"))
    return bm


def cylindre(nom, r, h, loc, m, parent=None, segments=32, r2=None, axe="Z", z0=0.0, biseau=0.0):
    bm = bm_cylindre(r, h, segments, z0, r2, axe)
    if biseau > 0:
        bords = [e for e in bm.edges if e.calc_face_angle(0) > math.radians(60)]
        bmesh.ops.bevel(bm, geom=bords, offset=biseau, segments=2, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    return objet_bm(nom, bm, m, parent, lisse=40, loc=loc)


def tore(nom, R, r, loc, m, parent=None, seg=40, seg2=12):
    bm = bmesh.new()
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        anneau = []
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            anneau.append(bm.verts.new((x, y, z)))
        vs.append(anneau)
    for i in range(seg):
        for j in range(seg2):
            a1 = vs[i][j]
            a2 = vs[(i + 1) % seg][j]
            a3 = vs[(i + 1) % seg][(j + 1) % seg2]
            a4 = vs[i][(j + 1) % seg2]
            bm.faces.new((a1, a2, a3, a4))
    return objet_bm(nom, bm, m, parent, lisse=80, loc=loc)


def sphere(nom, r, loc, m, parent=None, seg=32, anneaux=16, echelle_z=1.0, demi=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anneaux, radius=r)
    if demi:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context="VERTS")
    for v in bm.verts:
        v.co.z *= echelle_z
    return objet_bm(nom, bm, m, parent, lisse=80, loc=loc)


def boucle_caoutchouc(nom, points, r_tube, m, parent, z):
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r_tube
    c.bevel_resolution = 3
    c.resolution_u = 8
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for i, p in enumerate(points):
        s.points[i].co = (p[0], p[1], z, 1)
    s.use_cyclic_u = True
    o = bpy.data.objects.new(nom, c)
    lier(o, parent)
    o.data.materials.append(m)
    return convertir(o)


def convertir(o):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    nom = o.name
    parent = o.parent
    mw = o.matrix_basis.copy()
    bpy.data.objects.remove(o, do_unlink=True)
    n = bpy.data.objects.new(nom, me)
    n.matrix_basis = mw
    lier(n, parent)
    for p in me.polygons:
        p.use_smooth = True
    return n


def courbe(nom, points, parent, m, profil=None, rayon=0.0, resolution=10):
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "3D"
    c.twist_mode = "Z_UP"
    c.resolution_u = resolution
    if profil is not None:
        c.bevel_mode = "OBJECT"
        c.bevel_object = profil
        c.use_fill_caps = False
    else:
        c.bevel_depth = rayon
        c.bevel_resolution = 4
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points) - 1)
    for i, p in enumerate(points):
        bp = s.bezier_points[i]
        bp.co = p
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(nom, c)
    lier(o, parent)
    if m is not None:
        o.data.materials.append(m)
    return o


def profil_courbe(nom, splines):
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "2D"
    for pts, cyclique in splines:
        s = c.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            s.points[i].co = (p[0], p[1], 0, 1)
        s.use_cyclic_u = cyclique
    o = bpy.data.objects.new(nom, c)
    lier(o)
    return o


def texte(nom, chaine, taille, loc, m, parent=None, rot=(0, 0, 0), extrusion=0.0, align="CENTER", espacement=1.0):
    c = bpy.data.curves.new(nom, "FONT")
    c.body = chaine
    c.size = taille
    c.align_x = align
    c.align_y = "CENTER"
    c.extrude = extrusion
    c.space_character = espacement
    if extrusion > 0:
        c.bevel_depth = extrusion * 0.3
        c.bevel_resolution = 2
    o = bpy.data.objects.new(nom, c)
    o.location = loc
    o.rotation_euler = rot
    lier(o, parent)
    o.data.materials.append(m)
    return convertir(o)


def plan_uv(nom, points, z, m, parent=None, uv_bornes=None, flip_u=False):
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], z)) for p in points]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1, y0, y1 = uv_bornes if uv_bornes else (min(xs), max(xs), min(ys), max(ys))
    for l in f.loops:
        u = (l.vert.co.x - x0) / (x1 - x0)
        v = (l.vert.co.y - y0) / (y1 - y0)
        l[uv].uv = (1 - u if flip_u else u, v)
    return objet_bm(nom, bm, m, parent)


def sauver_image(nom, arr):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(nom, w, h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(arr[..., :3], 0, 1)
    img.pixels.foreach_set(np.flipud(rgba).ravel())
    chemin = os.path.join(DOSSIER_TEX, nom + ".png")
    img.filepath_raw = chemin
    img.file_format = "PNG"
    img.save()
    return img


def bruit(h, w, cellule, graine):
    rng = np.random.default_rng(graine)
    gh = int(h / cellule) + 3
    gw = int(w / cellule) + 3
    g = rng.random((gh, gw)).astype(np.float32)
    ys = np.arange(h, dtype=np.float32) / cellule
    xs = np.arange(w, dtype=np.float32) / cellule
    y0 = ys.astype(np.int32)
    x0 = xs.astype(np.int32)
    fy = ys - y0
    fx = xs - x0
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]
    b = g[y0][:, x0 + 1]
    c = g[y0 + 1][:, x0]
    d = g[y0 + 1][:, x0 + 1]
    fx = fx[None, :]
    fy = fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(h, w, cellule, graine, octaves=5):
    t = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    total = 0.0
    for o in range(octaves):
        t += amp * bruit(h, w, max(2.0, cellule / (2 ** o)), graine + o * 17)
        total += amp
        amp *= 0.5
    return t / total


class Toile:
    def __init__(self, img, x0, x1, y0, y1):
        self.img = img
        self.h, self.w = img.shape[:2]
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.ppm = self.w / (x1 - x0)

    def px(self, x, y):
        return ((x - self.x0) / (self.x1 - self.x0) * self.w,
                (self.y1 - y) / (self.y1 - self.y0) * self.h)

    def fenetre(self, cx, cy, r):
        x0 = max(0, int(cx - r - 2))
        x1 = min(self.w, int(cx + r + 3))
        y0 = max(0, int(cy - r - 2))
        y1 = min(self.h, int(cy + r + 3))
        if x0 >= x1 or y0 >= y1:
            return None
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return (slice(y0, y1), slice(x0, x1), xx + 0.5, yy + 0.5)

    def melanger(self, sl, couv, couleur):
        sy, sx = sl
        a = np.clip(couv, 0, 1)[..., None]
        self.img[sy, sx, :3] = self.img[sy, sx, :3] * (1 - a) + np.array(couleur, np.float32) * a

    def ajouter(self, sl, couv, couleur):
        sy, sx = sl
        a = np.clip(couv, 0, 1)[..., None]
        self.img[sy, sx, :3] = self.img[sy, sx, :3] + np.array(couleur, np.float32) * a

    def disque(self, x, y, r, couleur, flou=1.0, alpha=1.0, additif=False):
        cx, cy = self.px(x, y)
        rp = r * self.ppm
        f = self.fenetre(cx, cy, rp + flou * 2)
        if f is None:
            return
        sy, sx, xx, yy = f
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        couv = np.clip((rp - d) / max(flou, 0.5) + 0.5, 0, 1) * alpha
        (self.ajouter if additif else self.melanger)((sy, sx), couv, couleur)

    def lueur(self, x, y, r, couleur, force=1.0):
        cx, cy = self.px(x, y)
        rp = r * self.ppm
        f = self.fenetre(cx, cy, rp)
        if f is None:
            return
        sy, sx, xx, yy = f
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rp
        couv = np.clip(1 - d, 0, 1) ** 2 * force
        self.ajouter((sy, sx), couv, couleur)

    def anneau(self, x, y, r, ep, couleur, alpha=1.0):
        cx, cy = self.px(x, y)
        rp = r * self.ppm
        ep_p = max(1.0, ep * self.ppm)
        f = self.fenetre(cx, cy, rp + ep_p)
        if f is None:
            return
        sy, sx, xx, yy = f
        d = np.abs(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) - rp)
        couv = np.clip(ep_p / 2 - d + 0.5, 0, 1) * alpha
        self.melanger((sy, sx), couv, couleur)

    def segment(self, a, b, ep, couleur, alpha=1.0, additif=False):
        ax, ay = self.px(*a)
        bx, by = self.px(*b)
        ep_p = max(1.0, ep * self.ppm)
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        r = math.hypot(bx - ax, by - ay) / 2 + ep_p
        f = self.fenetre(cx, cy, r)
        if f is None:
            return
        sy, sx, xx, yy = f
        dx, dy = bx - ax, by - ay
        l2 = max(dx * dx + dy * dy, 1e-6)
        t = np.clip(((xx - ax) * dx + (yy - ay) * dy) / l2, 0, 1)
        d = np.sqrt((xx - ax - t * dx) ** 2 + (yy - ay - t * dy) ** 2)
        couv = np.clip(ep_p / 2 - d + 0.5, 0, 1) * alpha
        (self.ajouter if additif else self.melanger)((sy, sx), couv, couleur)

    def polyligne(self, pts, ep, couleur, alpha=1.0, ferme=False):
        n = len(pts)
        for i in range(n - 1 + (1 if ferme else 0)):
            self.segment(pts[i], pts[(i + 1) % n], ep, couleur, alpha)

    def polygone(self, pts, couleur, alpha=1.0):
        P = [self.px(*p) for p in pts]
        xs = [p[0] for p in P]
        ys = [p[1] for p in P]
        x0, x1 = max(0, int(min(xs)) - 1), min(self.w, int(max(xs)) + 2)
        y0, y1 = max(0, int(min(ys)) - 1), min(self.h, int(max(ys)) + 2)
        if x0 >= x1 or y0 >= y1:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        xx += 0.5
        yy += 0.5
        dedans = np.zeros(xx.shape, dtype=bool)
        n = len(P)
        for i in range(n):
            xa, ya = P[i]
            xb, yb = P[(i + 1) % n]
            cond = (ya > yy) != (yb > yy)
            xi = (xb - xa) * (yy - ya) / ((yb - ya) if yb != ya else 1e-6) + xa
            dedans ^= cond & (xx < xi)
        self.melanger((slice(y0, y1), slice(x0, x1)), dedans.astype(np.float32) * alpha, couleur)


def miroir(p):
    return (2 * CX - p[0], p[1])


GUIDE_G = [(CX - 0.193, 0.365), (CX - 0.193, 0.235), (CX - 0.104, 0.191)]
GUIDE_D = [miroir(p) for p in GUIDE_G]
SLING_G = [(CX - 0.150, 0.350), (CX - 0.150, 0.275), (CX - 0.098, 0.240)]
SLING_D = [miroir(p) for p in SLING_G]
ORBITE = [(-0.200, 0.43), (-0.200, 0.69), (-0.193, 0.745), (-0.178, 0.79)]
BUMPERS = [(-0.120, 0.800), (-0.025, 0.830), (-0.075, 0.715)]
COULOIRS_X = [-0.155, -0.105, -0.055, -0.005]
PIVOT_G = (CX - 0.088, 0.175)
PIVOT_D = miroir(PIVOT_G)
CENTRE_ARCHE = (0.0, L_PF - W_PF / 2)
X_LANCEUR = 0.2215
CIBLES_Y = [0.585, 0.635, 0.685]
RAMPE_G_PTS = [(-0.103, 0.430, 0.0), (-0.122, 0.530, 0.030), (-0.138, 0.640, 0.056),
               (-0.147, 0.760, 0.070), (-0.155, 0.855, 0.076), (-0.190, 0.905, 0.078),
               (-0.228, 0.850, 0.072)]
FIL_G_PTS = [(-0.228, 0.850, 0.072), (-0.229, 0.700, 0.058), (-0.227, 0.570, 0.050),
             (-0.205, 0.500, 0.046), (-0.190, 0.448, 0.040), (-0.187, 0.412, 0.026),
             (-0.186, 0.388, 0.011)]
TROUS = [(0.125, 0.665, (-0.55, -0.83)), (-0.035, 0.635, (0.35, -0.94))]
SPINNER = (-0.2285, 0.600)
RAMPE_PTS = [(0.045, 0.495, 0.0), (0.045, 0.60, 0.018), (0.047, 0.76, 0.050),
             (0.065, 0.905, 0.068), (0.110, 0.955, 0.070), (0.158, 0.905, 0.068),
             (0.180, 0.80, 0.062)]
FIL_PTS = [(0.180, 0.80, 0.062), (0.190, 0.66, 0.052), (0.186, 0.52, 0.040),
           (0.168, 0.43, 0.024), (0.153, 0.375, 0.012)]

INSERTS = [
    ("INSERT_RAMPE_1", "fleche", 0.045, 0.360, 0.016, 0.0, (0.1, 1.0, 0.25)),
    ("INSERT_RAMPE_2", "fleche", 0.045, 0.395, 0.016, 0.0, (0.1, 1.0, 0.25)),
    ("INSERT_RAMPE_3", "fleche", 0.045, 0.430, 0.016, 0.0, (0.1, 1.0, 0.25)),
    ("INSERT_ORBITE", "fleche", -0.2285, 0.385, 0.017, 0.0, (1.0, 0.45, 0.05)),
    ("INSERT_RAMPEG_1", "fleche", -0.098, 0.300, 0.015, 0.25, (1.0, 0.75, 0.1)),
    ("INSERT_RAMPEG_2", "fleche", -0.100, 0.335, 0.015, 0.25, (1.0, 0.75, 0.1)),
    ("INSERT_RAMPEG_3", "fleche", -0.102, 0.370, 0.015, 0.25, (1.0, 0.75, 0.1)),
    ("INSERT_LOCK_1", "cercle", 0.125, 0.622, 0.0085, 0.0, (0.2, 1.0, 0.9)),
    ("INSERT_LOCK_2", "cercle", -0.045, 0.597, 0.0085, 0.0, (0.2, 1.0, 0.9)),
    ("INSERT_JACKPOT", "cercle", CX, 0.515, 0.0125, 0.0, (1.0, 0.8, 0.15)),
    ("INSERT_CIBLE_1", "cercle", -0.172, CIBLES_Y[0], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_CIBLE_2", "cercle", -0.172, CIBLES_Y[1], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_CIBLE_3", "cercle", -0.172, CIBLES_Y[2], 0.0075, 0.0, (1.0, 0.85, 0.1)),
    ("INSERT_BONUS_2", "cercle", CX - 0.030, 0.300, 0.0070, 0.0, (0.2, 0.6, 1.0)),
    ("INSERT_BONUS_3", "cercle", CX - 0.010, 0.325, 0.0070, 0.0, (0.2, 0.6, 1.0)),
    ("INSERT_BONUS_4", "cercle", CX + 0.010, 0.325, 0.0070, 0.0, (0.2, 0.6, 1.0)),
    ("INSERT_BONUS_5", "cercle", CX + 0.030, 0.300, 0.0070, 0.0, (0.2, 0.6, 1.0)),
    ("INSERT_EXTRA", "cercle", CX, 0.375, 0.0110, 0.0, (1.0, 0.15, 0.6)),
    ("INSERT_TIR", "cercle", CX, 0.232, 0.0105, 0.0, (1.0, 0.1, 0.05)),
    ("INSERT_CENTRE", "fleche", CX, 0.445, 0.030, 0.0, (0.75, 0.2, 1.0)),
    ("INSERT_COULOIR_1", "cercle", -0.130, 0.915, 0.0065, 0.0, (0.2, 0.8, 1.0)),
    ("INSERT_COULOIR_2", "cercle", -0.080, 0.915, 0.0065, 0.0, (0.2, 0.8, 1.0)),
    ("INSERT_COULOIR_3", "cercle", -0.030, 0.915, 0.0065, 0.0, (0.2, 0.8, 1.0)),
]

LUMIERES = [
    ("LUMIERE_SLING_G", CX - 0.13, 0.300, (1.0, 0.85, 0.65)),
    ("LUMIERE_SLING_D", CX + 0.13, 0.300, (1.0, 0.85, 0.65)),
    ("LUMIERE_BUMPERS", -0.075, 0.770, (1.0, 0.7, 0.45)),
    ("LUMIERE_COULOIRS", -0.080, 0.950, (0.8, 0.9, 1.0)),
    ("LUMIERE_RAMPE", 0.085, 0.540, (0.7, 1.0, 0.8)),
    ("LUMIERE_ORBITE", -0.225, 0.600, (1.0, 0.7, 0.4)),
    ("LUMIERE_BAS", CX, 0.200, (1.0, 0.9, 0.8)),
    ("LUMIERE_HAUT_D", 0.150, 0.850, (0.9, 0.85, 1.0)),
]


def forme_fleche(x, y, s, rot):
    pts = [(0, 0.5), (0.45, 0.0), (0.22, 0.0), (0.22, -0.5), (-0.22, -0.5), (-0.22, 0.0), (-0.45, 0.0)]
    c, si = math.cos(rot), math.sin(rot)
    return [(x + (px * c - py * si) * s, y + (px * si + py * c) * s * 1.35) for px, py in pts]


def forme_barre(x, y, s, rot):
    pts = [(-1.1, -0.5), (1.1, -0.5), (1.1, 0.5), (-1.1, 0.5)]
    c, si = math.cos(rot), math.sin(rot)
    return [(x + (px * c - py * si) * s, y + (px * si + py * c) * s) for px, py in pts]


def forme_insert(forme, x, y, s, rot):
    if forme == "fleche":
        return forme_fleche(x, y, s, rot)
    if forme == "barre":
        return forme_barre(x, y, s, rot)
    return forme_cercle(x, y, s)


def forme_cercle(x, y, r, n=28):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arche_points(n=48, marge=0.0):
    r = W_PF / 2 - marge
    pts = []
    for i in range(n + 1):
        a = math.pi - math.pi * i / n
        pts.append((CENTRE_ARCHE[0] + r * math.cos(a), CENTRE_ARCHE[1] + r * math.sin(a)))
    return pts


def texture_plateau():
    W, H = 2048, 4096
    img = np.zeros((H, W, 3), dtype=np.float32)
    t = Toile(img, -W_PF / 2, W_PF / 2, 0.0, L_PF)
    n1 = fbm(H, W, 700, 3)
    n2 = fbm(H, W, 260, 11)
    n3 = fbm(H, W, 90, 23, 4)
    vy = np.linspace(1, 0, H, dtype=np.float32)[:, None]
    nuit = np.array((0.010, 0.012, 0.045), np.float32)
    violet = np.array((0.20, 0.035, 0.30), np.float32)
    magenta = np.array((0.55, 0.06, 0.32), np.float32)
    orange = np.array((0.95, 0.38, 0.06), np.float32)
    m1 = np.clip((n1 - 0.38) * 2.6, 0, 1) * (0.35 + 0.65 * vy)
    m2 = np.clip((n2 * n1 - 0.25) * 3.5, 0, 1)
    m3 = np.clip((n3 - 0.62) * 4.0, 0, 1) * m1
    img[:] = nuit
    img += (violet - nuit) * m1[..., None]
    img += (magenta - violet * 0.5) * (m2 * 0.6)[..., None]
    img += orange * (m3 * 0.35)[..., None]
    rng = np.random.default_rng(7)
    ne = 2600
    sx = rng.integers(0, W, ne)
    sy = rng.integers(0, H, ne)
    sb = rng.random(ne) ** 3
    for x, y, b in zip(sx, sy, sb):
        r = 1 if b < 0.7 else 2
        img[max(0, y - r):y + r, max(0, x - r):x + r] += 0.9 * b
    cx_b, cy_b = -0.075, 0.775
    for k in range(36):
        a = 2 * math.pi * k / 36
        if k % 2 == 0:
            p1 = (cx_b + 0.09 * math.cos(a), cy_b + 0.09 * math.sin(a))
            p2 = (cx_b + 0.40 * math.cos(a), cy_b + 0.40 * math.sin(a))
            t.segment(p1, p2, 0.010, (0.9, 0.5, 0.15), alpha=0.06, additif=True)
    t.lueur(cx_b, cy_b, 0.20, (0.7, 0.25, 0.05), 0.55)
    t.anneau(cx_b, cy_b, 0.105, 0.003, (0.95, 0.72, 0.30), 0.85)
    t.anneau(cx_b, cy_b, 0.112, 0.0012, (0.95, 0.72, 0.30), 0.6)
    hx = 0.032
    for j in range(-2, 16):
        for i in range(-6, 10):
            x = i * hx * 1.5 + (j % 2) * hx * 0.75 - 0.25
            y = j * hx * 0.866 * 0.5 + 0.02
            if y > 0.48:
                continue
            fade = max(0.0, min(1.0, (0.48 - y) / 0.25))
            hexa = [(x + hx * 0.5 * math.cos(math.pi / 3 * q), y + hx * 0.5 * math.sin(math.pi / 3 * q)) for q in range(6)]
            t.polyligne(hexa, 0.0010, (0.85, 0.62, 0.25), alpha=0.25 * fade, ferme=True)
    t.lueur(CX, 0.30, 0.22, (0.05, 0.25, 0.6), 0.45)
    t.polygone([(X_LANCEUR, 0.0), (W_PF / 2, 0.0), (W_PF / 2, 0.80), (X_LANCEUR, 0.80)], (0.02, 0.02, 0.03), 0.85)
    for k in range(12):
        y = 0.06 + k * 0.06
        t.segment((X_LANCEUR + 0.006, y), (W_PF / 2 - 0.006, y + 0.012), 0.004, (1.0, 0.45, 0.05), 0.55)
    or_ = (0.98, 0.75, 0.32)
    for pts in (GUIDE_G, GUIDE_D):
        dec = [(p[0] + (0.012 if pts is GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        t.polyligne(dec, 0.0022, or_, 0.9)
    for s in (SLING_G, SLING_D):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        t.polygone(grand, (0.02, 0.01, 0.03), 0.8)
        t.polyligne(grand, 0.0025, or_, 0.9, ferme=True)
    t.polyligne([(p[0] + 0.010, p[1]) for p in ORBITE], 0.0022, or_, 0.8)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        if forme in ("fleche", "barre"):
            pts = forme_insert(forme, x, y, s * 1.35, rot)
            t.polygone(pts, (0.0, 0.0, 0.0), 0.85)
            t.polyligne(pts, 0.0018, or_, 0.95, ferme=True)
        else:
            t.disque(x, y, s * 1.65, (0.0, 0.0, 0.0), alpha=0.85)
            t.anneau(x, y, s * 1.65, 0.0018, or_, 0.95)
        t.lueur(x, y, s * 4.5, tuple(c * 0.5 for c in coul), 0.35)
    for bx, by in BUMPERS:
        t.disque(bx, by, 0.046, (0.0, 0.0, 0.0), alpha=0.7)
        t.anneau(bx, by, 0.046, 0.0016, or_, 0.8)
    t.polyligne(arche_points(64, 0.02), 0.0020, or_, 0.55)
    for x in COULOIRS_X:
        t.segment((x, 0.900), (x, 0.990), 0.004, (0.0, 0.0, 0.0), 0.6)
    t.lueur(0.045, 0.52, 0.09, (0.1, 0.8, 0.3), 0.35)
    t.segment((0.020, 0.47), (0.020, 0.93), 0.0018, or_, 0.7)
    t.segment((0.070, 0.47), (0.072, 0.90), 0.0018, or_, 0.7)
    grain = (fbm(H, W, 6, 99, 2) - 0.5) * 0.03
    img += grain[..., None]
    return sauver_image("plateau_art", img)


def texture_flanc():
    W, H = 2048, 768
    img = np.zeros((H, W, 3), dtype=np.float32)
    n1 = fbm(H, W, 400, 41)
    n2 = fbm(H, W, 120, 43, 4)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    bande = np.exp(-((yy - 0.55 + (xx - 0.5) * 0.35 - (n1 - 0.5) * 0.4) ** 2) / 0.012)
    bande2 = np.exp(-((yy - 0.30 + (xx - 0.5) * 0.15 - (n2 - 0.5) * 0.3) ** 2) / 0.004)
    img[:] = (0.008, 0.008, 0.014)
    img += np.array((1.0, 0.36, 0.04), np.float32) * (bande * (0.5 + n2))[..., None]
    img += np.array((0.05, 0.6, 1.0), np.float32) * (bande2 * 0.8)[..., None]
    img += np.array((0.35, 0.05, 0.5), np.float32) * (np.clip(n1 - 0.45, 0, 1) * 1.2)[..., None]
    t = Toile(img, 0, 1, 0, 1)
    for k in range(9):
        x = 0.06 + k * 0.035
        t.segment((x, 0.04), (x + 0.12, 0.96), 0.006, (1.0, 0.55, 0.1), 0.25)
    t.polyligne([(0.012, 0.03), (0.988, 0.03), (0.988, 0.97), (0.012, 0.97)], 0.004, (0.95, 0.72, 0.3), 0.9, ferme=True)
    rng = np.random.default_rng(5)
    for _ in range(900):
        x, y = rng.integers(0, W), rng.integers(0, H)
        img[y:y + 2, x:x + 2] += rng.random() * 0.8
    return sauver_image("flanc_art", img)


def texture_fronton():
    S = 1024
    img = np.zeros((S, int(S * 0.94), 3), dtype=np.float32)
    H, W = img.shape[:2]
    n1 = fbm(H, W, 300, 61)
    n2 = fbm(H, W, 80, 67, 4)
    img[:] = (0.01, 0.01, 0.04)
    img += np.array((0.45, 0.06, 0.55), np.float32) * (np.clip(n1 - 0.35, 0, 1) * 1.6)[..., None]
    img += np.array((1.0, 0.4, 0.08), np.float32) * (np.clip(n2 * n1 - 0.3, 0, 1) * 1.5)[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, r = W * 0.5, H * 0.60, W * 0.27
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    dedans = d < 1.0
    nz = np.sqrt(np.clip(1 - d ** 2, 0, 1))
    lx, ly = -0.55, -0.45
    lum = np.clip((((xx - cx) / r) * lx + ((yy - cy) / r) * ly + nz * 0.7), 0, 1)
    bandes = 0.5 + 0.5 * np.sin((yy - cy) / r * 14 + n2 * 6)
    plan = np.stack([0.85 * bandes + 0.3, 0.35 * bandes + 0.1, 0.12 + 0.05 * bandes], -1) * (0.15 + lum[..., None] * 1.1)
    img[dedans] = plan[dedans]
    halo = np.clip(1.25 - d, 0, 0.25) * 4 * (~dedans)
    img += np.array((1.0, 0.5, 0.15), np.float32) * (halo ** 2 * 0.6)[..., None]
    anneau = np.abs(np.sqrt(((xx - cx) / 1.0) ** 2 + ((yy - cy) / 0.28) ** 2) - r * 1.55) < r * 0.08
    devant = (yy > cy) | (~dedans)
    img[anneau & devant] = img[anneau & devant] * 0.3 + np.array((1.0, 0.75, 0.35)) * 0.9
    rng = np.random.default_rng(9)
    for _ in range(700):
        x, y = rng.integers(0, W), rng.integers(0, H)
        img[y:y + 2, x:x + 2] += rng.random() ** 2
    img[:int(H * 0.30)] *= np.linspace(0.45, 1.0, int(H * 0.30))[:, None, None]
    return sauver_image("fronton_art", img)


def texture_tablier():
    W, H = 1024, 256
    img = np.zeros((H, W, 3), dtype=np.float32)
    n = fbm(H, W, 40, 71, 3)
    img[:] = (0.06, 0.06, 0.07)
    img += (n[..., None] - 0.5) * 0.04
    t = Toile(img, 0, 1, 0, 1)
    for k in range(18):
        x = k / 18
        t.segment((x, 0.0), (x + 0.08, 1.0), 0.012, (1.0, 0.45, 0.05), 0.35)
    t.polyligne([(0.01, 0.06), (0.99, 0.06), (0.99, 0.94), (0.01, 0.94)], 0.008, (0.95, 0.72, 0.3), 0.9, ferme=True)
    return sauver_image("tablier_art", img)


def texture_carte():
    W, H = 512, 320
    img = np.ones((H, W, 3), dtype=np.float32) * np.array((0.92, 0.9, 0.84), np.float32)
    t = Toile(img, 0, 1, 0, 1)
    t.polygone([(0.0, 0.82), (1.0, 0.82), (1.0, 1.0), (0.0, 1.0)], (0.75, 0.15, 0.05), 1.0)
    for k in range(7):
        y = 0.70 - k * 0.09
        t.segment((0.08, y), (0.92 - (k % 3) * 0.12, y), 0.025, (0.15, 0.15, 0.18), 0.9)
    return sauver_image("carte_regles", img)


def texture_grille():
    S = 256
    img = np.ones((S, S, 3), dtype=np.float32) * 0.12
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    p = 10.0
    gx = (xx % p) - p / 2
    gy = (yy % p) - p / 2
    trou = np.sqrt(gx ** 2 + gy ** 2) < 3.2
    img[trou] = 0.005
    return sauver_image("grille_hp", img)


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    orange = (1.0, 0.42, 0.08)
    for k in range(3):
        r = 14 + k * 9
        for a in range(360):
            px = int(64 + r * 1.9 * math.cos(math.radians(a)))
            py = int(16 + r * 0.5 * math.sin(math.radians(a)))
            if 0 <= px < W and 0 <= py < H:
                grille[py][px] = (0.25, 0.05, 0.35) if k else (0.5, 0.1, 0.6)
    s = "MULTIBILLE"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 4, (0.2, 1.0, 0.9), 2)
    s = "2,480,150"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s)) // 2, 22, orange)
    C = 8
    img = np.zeros((H * C, W * C, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    d = np.sqrt((xx - C / 2 + 0.5) ** 2 + (yy - C / 2 + 0.5) ** 2)
    pt = np.clip((C * 0.42 - d) / 1.0, 0, 1)[..., None]
    for y in range(H):
        for x in range(W):
            c = np.array(grille[y][x], np.float32)
            if c.sum() == 0:
                c = np.array((0.045, 0.018, 0.006), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_dmd", img)


RICHE = False


def construire():
    global INSERTS, RICHE
    RICHE = True
    import stellar_riche
    INSERTS = stellar_riche.inserts(INSERTS)
    remise_a_zero()
    global MAT_COL
    MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)

    tex_pf = texture_plateau()
    tex_flanc = texture_flanc()
    tex_fronton = texture_fronton()
    tex_tablier = texture_tablier()
    tex_carte = texture_carte()
    tex_grille = texture_grille()
    tex_ecran = texture_ecran()

    M = {
        "plateau": mat("plateau_art", rugo=0.18, coat=1.0, image=tex_pf),
        "bois": mat("bois_contreplaque", (0.42, 0.28, 0.16), rugo=0.6),
        "caisse": mat("caisse_noire", (0.012, 0.012, 0.014), rugo=0.35, coat=0.6),
        "flanc": mat("flanc_art", rugo=0.3, coat=0.8, image=tex_flanc),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.75, 0.75, 0.78), metal=1.0, rugo=0.28),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.022), metal=0.7, rugo=0.42),
        "anodise": mat("alu_anodise", (0.10, 0.10, 0.12), metal=1.0, rugo=0.25),
        "caoutchouc": mat("caoutchouc_blanc", (0.85, 0.85, 0.82), rugo=0.75),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.85, 0.86), rugo=0.25),
        "batte": mat("batte_plastique", (0.95, 0.93, 0.88), rugo=0.22),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_acrylique", (0.55, 0.75, 1.0), rugo=0.03, alpha=0.32),
        "rampe_ambre": mat("rampe_ambre", (1.0, 0.6, 0.25), rugo=0.03, alpha=0.34),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "spinner": mat("spinner_metal", (0.85, 0.85, 0.88), metal=1.0, rugo=0.15),
        "plast_orange": mat("plastique_orange", (1.0, 0.35, 0.03), rugo=0.15, alpha=0.82, emission=(1.0, 0.3, 0.02), force=0.4),
        "plast_violet": mat("plastique_violet", (0.45, 0.08, 0.85), rugo=0.15, alpha=0.82, emission=(0.4, 0.05, 0.9), force=0.4),
        "plast_cyan": mat("plastique_cyan", (0.05, 0.6, 1.0), rugo=0.15, alpha=0.82, emission=(0.05, 0.5, 1.0), force=0.4),
        "or_deco": mat("dorure", (1.0, 0.72, 0.3), metal=1.0, rugo=0.2, emission=(1.0, 0.6, 0.2), force=0.4),
        "blanc_texte": mat("texte_blanc", (0.95, 0.95, 0.95), rugo=0.3, emission=(1.0, 1.0, 1.0), force=0.6),
        "tablier": mat("tablier_art", rugo=0.35, metal=0.4, image=tex_tablier),
        "carte": mat("carte_regles", rugo=0.6, image=tex_carte),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex_grille),
        "fronton": mat("fronton_art", image=tex_fronton, image_emission=True, force=2.2, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex_ecran, image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_lumineux", (1.0, 0.55, 0.12), metal=0.3, rugo=0.2, emission=(1.0, 0.45, 0.08), force=2.5),
        "cible": mat("cible_jaune", (1.0, 0.82, 0.05), rugo=0.3, emission=(1.0, 0.7, 0.0), force=0.15),
        "bumper_corps": mat("bumper_corps", (0.92, 0.92, 0.9), rugo=0.25),
        "bumper_rouge": mat("bumper_chapeau_rouge", (1.0, 0.05, 0.03), rugo=0.12, alpha=0.93, emission=(1.0, 0.08, 0.02), force=5.0),
        "bumper_bleu": mat("bumper_chapeau_bleu", (0.05, 0.3, 1.0), rugo=0.12, alpha=0.93, emission=(0.05, 0.25, 1.0), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.2), rugo=0.15, emission=(0.1, 1.0, 0.2), force=2.0),
        "bouton_bleu": mat("bouton_bleu", (0.15, 0.4, 1.0), rugo=0.15, alpha=0.9, emission=(0.1, 0.35, 1.0), force=1.5),
        "flash_rouge": mat("flasher_rouge", (1.0, 0.1, 0.05), rugo=0.1, alpha=0.85, emission=(1.0, 0.08, 0.02), force=3.0),
        "flash_bleu": mat("flasher_bleu", (0.1, 0.4, 1.0), rugo=0.1, alpha=0.85, emission=(0.1, 0.4, 1.0), force=3.0),
        "pommeau": mat("pommeau_lanceur", (0.9, 0.05, 0.05), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
    }

    racine = vide("FLIPPER")
    construire_caisse(racine, M)
    construire_fronton(racine, M)
    plateau = vide("PLATEAU", tuple(ORIGINE_PF), racine)
    plateau.rotation_euler = (PENTE, 0, 0)
    construire_plateau(plateau, M)
    return racine


def construire_caisse(racine, M):
    y0, y1 = CAB_Y0, CAB_Y1
    xo = CAB_W / 2
    for s, nom in ((-1, "G"), (1, "D")):
        trap = [(y0, Z_BAS), (y1, Z_BAS), (y1, z_haut(y1)), (y0, z_haut(y0))]
        bm = bm_prisme(trap, 0, EP, biseau=0.003)
        for v in bm.verts:
            yy, zz, xx = v.co.x, v.co.y, v.co.z
            v.co = Vector(((xo - EP + xx) * s if s > 0 else -(xo - EP + xx), yy, zz))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        objet_bm("CAISSE_FLANC_" + nom, bm, M["caisse"], racine, lisse=35)
        m = 0.012
        pts = [(y0 + m, Z_BAS + m), (y1 - m, Z_BAS + m), (y1 - m, z_haut(y1) - m - 0.025), (y0 + m, z_haut(y0) - m - 0.025)]
        bm = bmesh.new()
        vs = [bm.verts.new((s * (xo + 0.0006), p[0], p[1])) for p in pts]
        f = bm.faces.new(vs if s > 0 else list(reversed(vs)))
        uv = bm.loops.layers.uv.new("UVMap")
        zmax = z_haut(y1)
        for l in f.loops:
            u = (l.vert.co.y - y0) / (y1 - y0)
            v = (l.vert.co.z - Z_BAS) / (zmax - Z_BAS)
            l[uv].uv = (u if s > 0 else 1 - u, v)
        objet_bm("CAISSE_DECOR_" + nom, bm, M["flanc"], racine)
        rot_txt = (math.pi / 2, 0, math.pi / 2 if s > 0 else -math.pi / 2)
        texte("CAISSE_LOGO_" + nom, TITRE_1 + " " + TITRE_2, 0.055,
              (s * (xo + 0.0012), 0.08, Z_BAS + 0.20), M["or_deco"], racine, rot=rot_txt, extrusion=0.0008)
    boite("CAISSE_AVANT", CAB_W, EP, Z_AVANT - Z_BAS, (0, y0 + EP / 2, (Z_AVANT + Z_BAS) / 2), M["caisse"], racine, biseau=0.003)
    boite("CAISSE_ARRIERE", CAB_W, EP, z_haut(y1) - Z_BAS, (0, y1 - EP / 2, (z_haut(y1) + Z_BAS) / 2), M["caisse"], racine, biseau=0.003)
    boite("CAISSE_FOND", CAB_W, y1 - y0, EP, (0, 0, Z_BAS + EP / 2), M["caisse"], racine)
    porte_z0, porte_z1 = Z_BAS + 0.03, Z_AVANT - 0.035
    yf = y0 - 0.004
    boite("PORTE_CADRE", 0.27, 0.008, porte_z1 - porte_z0, (0, yf, (porte_z0 + porte_z1) / 2), M["chrome_satin"], racine, biseau=0.003)
    boite("PORTE_PANNEAU", 0.25, 0.010, porte_z1 - porte_z0 - 0.02, (0, yf - 0.002, (porte_z0 + porte_z1) / 2), M["noir_mat"], racine, biseau=0.002)
    for i, x in enumerate((-0.055, 0.055)):
        boite("PORTE_FENTE_%d" % i, 0.05, 0.012, 0.075, (x, yf - 0.006, porte_z1 - 0.065), M["chrome"], racine, biseau=0.003)
        boite("PORTE_BOUTON_%d" % i, 0.022, 0.006, 0.022, (x, yf - 0.012, porte_z1 - 0.075), M["bouton_rouge"], racine, biseau=0.003)
        boite("PORTE_RENDU_%d" % i, 0.04, 0.010, 0.022, (x, yf - 0.006, porte_z0 + 0.04), M["chrome"], racine, biseau=0.003)
    cylindre("PORTE_SERRURE", 0.011, 0.012, (0.0, yf - 0.008, porte_z0 + 0.09), M["chrome"], racine, axe="Y", biseau=0.002)
    cylindre("BOUTON_START_BAGUE", 0.019, 0.010, (-0.205, y0 - 0.002, Z_AVANT - 0.05), M["chrome"], racine, axe="Y", biseau=0.002)
    cylindre("BOUTON_START", 0.014, 0.012, (-0.205, y0 - 0.006, Z_AVANT - 0.05), M["bouton_vert"], racine, axe="Y", biseau=0.003)
    for s in (-1, 1):
        cylindre("BOUTON_BATTE_BAGUE_%s" % ("G" if s < 0 else "D"), 0.020, 0.005,
                 (xo if s > 0 else -(xo + 0.005), y0 + 0.095, Z_AVANT - 0.045), M["chrome"], racine, axe="X", biseau=0.0015)
        cylindre("BOUTON_BATTE_%s" % ("G" if s < 0 else "D"), 0.015, 0.014,
                 (xo - 0.002 if s > 0 else -(xo + 0.012), y0 + 0.095, Z_AVANT - 0.045), M["bouton_bleu"], racine, axe="X", biseau=0.003)
    za = z_haut(y0)
    barre = [(y0 - 0.02, za - 0.01), (y0 + 0.075, za - 0.01 + 0.095 * TP), (y0 + 0.075, za + 0.022 + 0.095 * TP), (y0 - 0.02, za + 0.022)]
    bm = bm_prisme(barre, -0.29, 0.29, biseau=0.008, segments=4)
    for v in bm.verts:
        v.co = Vector((v.co.z, v.co.x, v.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm("BARRE_VERROU", bm, M["anodise"], racine, lisse=35)
    cylindre("BOUTON_ACTION_BAGUE", 0.019, 0.006, (0.0, y0 + 0.03, za + 0.022 + 0.05 * TP), M["chrome"], racine, biseau=0.002)
    cylindre("BOUTON_ACTION", 0.0145, 0.010, (0.0, y0 + 0.03, za + 0.024 + 0.05 * TP), M["bouton_rouge"], racine, biseau=0.003)
    for s in (-1, 1):
        ya, yb = y0 + 0.075, BB_Y0 + 0.01
        rail = [(ya, z_haut(ya) - 0.010), (yb, z_haut(yb) - 0.010), (yb, z_haut(yb) + 0.012), (ya, z_haut(ya) + 0.012)]
        bm = bm_prisme(rail, xo - 0.016, xo + 0.008, biseau=0.005, segments=3)
        for v in bm.verts:
            v.co = Vector((s * v.co.z, v.co.x, v.co.y))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        objet_bm("RAIL_LATERAL_" + ("G" if s < 0 else "D"), bm, M["chrome"], racine, lisse=35)
        for nom, yy in (("AV", y0), ("AR", y1)):
            zt = z_haut(yy)
            bm = bm_boite(0.012, 0.09, 0.16, (s * (xo + 0.004), yy + (0.04 if nom == "AV" else -0.04), zt - 0.07), biseau=0.003)
            objet_bm("ARMURE_%s_%s" % (nom, "G" if s < 0 else "D"), bm, M["chrome_satin"], racine, lisse=35)
    ya, yb = y0 + 0.075, BB_Y0
    vitre = [(ya, z_haut(ya) - 0.004), (yb, z_haut(yb) - 0.004), (yb, z_haut(yb) - 0.0), (ya, z_haut(ya) - 0.0)]
    bm = bm_prisme(vitre, -(xo - 0.006), xo - 0.006)
    for v in bm.verts:
        v.co = Vector((v.co.z, v.co.x, v.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objet_bm("VITRE", bm, M["vitre"], racine)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * (xo + 0.004)
            y = sy * (CAB_Y1 - 0.005)
            nom = "PIED_%s%s" % ("G" if sx < 0 else "D", "AV" if sy < 0 else "AR")
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.032, radius2=0.044, depth=Z_BAS + 0.12 - 0.035)
            for v in bm.verts:
                v.co.z += (Z_BAS + 0.12 - 0.035) / 2 + 0.035
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 4, 3, "Z"))
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.004, segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
            objet_bm(nom, bm, M["chrome"], racine, lisse=35, loc=(x, y, 0))
            cylindre(nom + "_VERIN", 0.009, 0.03, (x, y, 0.008), M["chrome_satin"], racine, segments=16)
            cylindre(nom + "_PATIN", 0.020, 0.008, (x, y, 0.0), M["caoutchouc_noir"], racine, biseau=0.002)
            cylindre(nom + "_ECROU", 0.014, 0.008, (x, y, 0.036), M["chrome_satin"], racine, segments=6)
            for k, zb in enumerate((Z_BAS + 0.035, Z_BAS + 0.085)):
                cylindre("%s_BOULON_%d" % (nom, k), 0.0075, 0.006, (x + sx * 0.031, y, zb), M["chrome"], racine, segments=6, axe="X")
                cylindre("%s_BOULONB_%d" % (nom, k), 0.0075, 0.006, (x, y + sy * 0.031, zb), M["chrome"], racine, segments=6, axe="Y")


def construire_fronton(racine, M):
    y0, y1 = BB_Y0, CAB_Y1
    z0, z1 = BB_Z0, BB_Z0 + BB_H
    boite("FRONTON_CAISSE", BB_W, y1 - y0, BB_H, (0, (y0 + y1) / 2, (z0 + z1) / 2), M["caisse"], racine, biseau=0.006)
    for s in (-1, 1):
        bm = bmesh.new()
        m = 0.02
        pts = [(y0 + m, z0 + m), (y1 - m, z0 + m), (y1 - m, z1 - m), (y0 + m, z1 - m)]
        vs = [bm.verts.new((s * (BB_W / 2 + 0.0006), p[0], p[1])) for p in pts]
        f = bm.faces.new(vs if s > 0 else list(reversed(vs)))
        uv = bm.loops.layers.uv.new("UVMap")
        for l in f.loops:
            u = 0.25 + (l.vert.co.y - y0) / (y1 - y0) * 0.35
            v = (l.vert.co.z - z0) / (z1 - z0)
            l[uv].uv = (u if s > 0 else 1 - u, v)
        objet_bm("FRONTON_DECOR_" + ("G" if s < 0 else "D"), bm, M["flanc"], racine)
        cylindre("FRONTON_CHARNIERE_" + ("G" if s < 0 else "D"), 0.012, 0.03, (s * (BB_W / 2 + 0.012), y1 - 0.06, z0 + 0.03), M["chrome"], racine, axe="X")
    yf = y0 - 0.001
    tz0, tz1 = z0 + 0.255, z1 - 0.025
    tw = BB_W - 0.06
    boite("FRONTON_CADRE", BB_W - 0.012, 0.012, tz1 - tz0 + 0.022, (0, yf + 0.002, (tz0 + tz1) / 2), M["chrome"], racine, biseau=0.004)
    bm = bmesh.new()
    pts = [(-tw / 2, tz0), (tw / 2, tz0), (tw / 2, tz1), (-tw / 2, tz1)]
    vs = [bm.verts.new((p[0], yf - 0.0045, p[1])) for p in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + tw / 2) / tw, (l.vert.co.z - tz0) / (tz1 - tz0))
    objet_bm("FRONTON_TRANSLITE", bm, M["fronton"], racine)
    rot = (math.pi / 2, 0, 0)
    texte("FRONTON_LOGO_1", TITRE_1, 0.085, (0, yf - 0.0065, tz1 - 0.085), M["logo"], racine, rot=rot, extrusion=0.0015, espacement=1.1)
    texte("FRONTON_LOGO_2", TITRE_2, 0.105, (0, yf - 0.0065, tz1 - 0.175), M["logo"], racine, rot=rot, extrusion=0.0015, espacement=1.2)
    boite("FRONTON_VITRE", tw, 0.003, tz1 - tz0, (0, yf - 0.009, (tz0 + tz1) / 2), M["vitre"], racine)
    hz0, hz1 = z0 + 0.02, z0 + 0.245
    boite("FRONTON_PANNEAU_HP", BB_W - 0.03, 0.010, hz1 - hz0, (0, yf - 0.001, (hz0 + hz1) / 2), M["noir_mat"], racine, biseau=0.003)
    for s in (-1, 1):
        cylindre("HP_GRILLE_" + ("G" if s < 0 else "D"), 0.058, 0.004, (s * 0.195, yf - 0.007, (hz0 + hz1) / 2), M["grille"], racine, axe="Y", segments=48)
        tore("HP_BAGUE_" + ("G" if s < 0 else "D"), 0.060, 0.004, (s * 0.195, yf - 0.009, (hz0 + hz1) / 2), M["chrome"], racine)
        objets = bpy.data.objects
        objets["HP_BAGUE_" + ("G" if s < 0 else "D")].rotation_euler = (math.pi / 2, 0, 0)
        grille = objets["HP_GRILLE_" + ("G" if s < 0 else "D")]
        me = grille.data
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                uvl.data[li].uv = (vco.x / 0.03 + 0.5, vco.z / 0.03 + 0.5)
    ew, eh = 0.27, 0.0675
    ez = (hz0 + hz1) / 2
    boite("ECRAN_CADRE", ew + 0.02, 0.008, eh + 0.02, (0, yf - 0.009, ez), M["anodise"], racine, biseau=0.003)
    bm = bmesh.new()
    pts = [(-ew / 2, ez - eh / 2), (ew / 2, ez - eh / 2), (ew / 2, ez + eh / 2), (-ew / 2, ez + eh / 2)]
    vs = [bm.verts.new((p[0], yf - 0.0135, p[1])) for p in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + ew / 2) / ew, (l.vert.co.z - (ez - eh / 2)) / eh)
    objet_bm("ECRAN", bm, M["ecran"], racine)
    boite("ECRAN_VITRE", ew, 0.002, eh, (0, yf - 0.0150, ez), M["verre_ecran"], racine)


def construire_plateau(P, M):
    w2 = W_PF / 2
    bm = bm_prisme([(-w2, 0), (w2, 0), (w2, L_PF), (-w2, L_PF)], -0.0127, 0.0)
    uv = bm.loops.layers.uv.new("UVMap")
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > 0.9 else 1
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + w2) / W_PF, l.vert.co.y / L_PF)
    objet_bm("PLATEAU_BOIS", bm, [M["plateau"], M["bois"]], P)
    prisme("COL_PLATEAU", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], -0.03, 0.0, MAT_COL, P, lisse=None)
    prisme("COL_VITRE", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], RETRAIT_VITRE - 0.012, RETRAIT_VITRE + 0.01, MAT_COL, P, lisse=None)
    vide("REPERE_BAS", (0, 0, 0), P)
    vide("REPERE_HAUT", (0, L_PF, 0), P)
    vide("REPERE_DROITE", (w2, 0, 0), P)
    bord = [(-w2 + 0.002, 0.0)] + arche_points(56, 0.002)[:] + [(w2 - 0.002, 0.0)]
    bord_ext = [(-w2 - 0.003, -0.02)] + arche_points(56, -0.003) + [(w2 + 0.003, -0.02)]
    prisme_c = contour_epais(bord_ext, 0.012)
    prisme("COL_BORDS", prisme_c, -0.005, 0.10, MAT_COL, P, lisse=None)
    mur("ARCHE", arche_points(56, 0.0035)[4:-4], 0.0015, 0.045, M["chrome_satin"], P, collision=False)
    prisme("BORD_BOIS_G", [(-w2 - 0.01, 0), (-w2, 0), (-w2, L_PF), (-w2 - 0.01, L_PF)], 0, RETRAIT_VITRE, M["caisse"], P, lisse=None)
    prisme("BORD_BOIS_D", [(w2, 0), (w2 + 0.01, 0), (w2 + 0.01, L_PF), (w2, L_PF)], 0, RETRAIT_VITRE, M["caisse"], P, lisse=None)
    prisme("BORD_BOIS_H", [(-w2, L_PF), (w2, L_PF), (w2, L_PF + 0.01), (-w2, L_PF + 0.01)], 0, RETRAIT_VITRE, M["caisse"], P, lisse=None)
    for s in (-1, 1):
        mur("RAIL_BILLE_%s" % ("G" if s < 0 else "D"), [(s * (w2 - 0.0012), 0.0), (s * (w2 - 0.0012), CENTRE_ARCHE[1] - 0.01)], 0.0015, 0.04, M["chrome_satin"], P, collision=False)
    prisme("COL_FOND", [(-w2, -0.03), (X_LANCEUR, -0.03), (X_LANCEUR, -0.012), (-w2, -0.012)], -0.005, 0.10, MAT_COL, P, lisse=None)
    mur("MUR_LANCEUR", [(X_LANCEUR, -0.01), (X_LANCEUR, 0.80)], 0.007, MUR_H, M["caisse"], P)
    boite("MUR_LANCEUR_CAPOT", 0.009, 0.81, 0.003, (X_LANCEUR, 0.395, MUR_H + 0.0015), M["chrome_satin"], P, biseau=0.001)
    prisme("COL_BUTEE", [(X_LANCEUR, 0.080), (w2, 0.080), (w2, 0.095), (X_LANCEUR, 0.095)], -0.005, 0.05, MAT_COL, P, lisse=None)
    vide("DEPART_BILLE", ((X_LANCEUR + w2) / 2 + 0.002, 0.095 + RAYON_BILLE + 0.002, RAYON_BILLE + 0.001), P)
    construire_lanceur(P, M)
    mur("ORBITE", ORBITE, 0.007, MUR_H, M["caisse"], P)
    boite("ORBITE_CAPOT", 0.009, ORBITE[1][1] - ORBITE[0][1], 0.003, (-0.200, (ORBITE[0][1] + ORBITE[1][1]) / 2, MUR_H + 0.0015), M["chrome_satin"], P, biseau=0.001)
    for nom, pts in (("GUIDE_G", GUIDE_G), ("GUIDE_D", GUIDE_D)):
        mur(nom, pts, 0.006, MUR_H, M["chrome_satin"], P)
        poteau(nom + "_POTEAU", pts[0], P, M)
        poteau(nom + "_POTEAU_B", pts[1], P, M)
    for nom, tri, mat_p in (("SLING_G", SLING_G, M["plast_orange"]), ("SLING_D", SLING_D, M["plast_violet"])):
        construire_sling(nom, tri, mat_p, P, M)
    for i, x in enumerate(COULOIRS_X):
        mur("COULOIR_%d" % (i + 1), [(x, 0.925), (x, 0.975)], 0.006, 0.030, M["chrome_satin"], P)
        poteau("COULOIR_%d_POTEAU" % (i + 1), (x, 0.925), P, M, h=0.032)
    for i, (x, y) in enumerate(BUMPERS):
        construire_bumper(i + 1, x, y, M["bumper_rouge"] if i != 1 else M["bumper_bleu"], P, M)
    for i, y in enumerate(CIBLES_Y):
        construire_cible(i + 1, -0.1955, y, P, M)
    for i, x in enumerate((-0.13, -0.08, -0.03)):
        vide("CAPTEUR_COULOIR_%d" % (i + 1), (x, 0.950, RAYON_BILLE), P)
    vide("CAPTEUR_ORBITE", (-0.205, 0.93, RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE", (FIL_PTS[2][0], FIL_PTS[2][1], FIL_PTS[2][2] + RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE_G", (FIL_G_PTS[2][0], FIL_G_PTS[2][1], FIL_G_PTS[2][2] + RAYON_BILLE), P)
    vide("CAPTEUR_SPINNER", (SPINNER[0], SPINNER[1], RAYON_BILLE), P)
    construire_rampe(P, M, "", RAMPE_PTS, FIL_PTS, [(RAMPE_PTS[2], 0.028), (RAMPE_PTS[3], -0.028), (RAMPE_PTS[4], 0.028), (RAMPE_PTS[5], -0.028), (FIL_PTS[1], 0.028), (FIL_PTS[2], -0.028), (FIL_PTS[3], 0.028)])
    construire_rampe(P, M, "_G", RAMPE_G_PTS, FIL_G_PTS, [(RAMPE_G_PTS[3], 0.028), (RAMPE_G_PTS[4], 0.03), (RAMPE_G_PTS[5], 0.0), (FIL_G_PTS[1], -0.022), (FIL_G_PTS[2], -0.022)], mat_rampe=M["rampe_ambre"])
    pied_fil_g(P, M)
    pied_fil_d(P, M, [(0.155, 0.41), (0.2155, 0.41), (0.2155, 0.60), (0.155, 0.50)])
    for i, (x, y, d) in enumerate(TROUS):
        construire_trou(i + 1, x, y, d, P, M)
    construire_spinner(P, M)
    construire_battes(P, M)
    construire_tablier(P, M)
    construire_plastiques(P, M)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        pts = forme_insert(forme, x, y, s, rot)
        m = mat("insert_" + nom.lower(), coul, rugo=0.08, emission=coul, force=4.0, alpha=1.0)
        prisme(nom, pts, -0.001, 0.0004, m, P, lisse=None)
    for nom, x, y, coul in LUMIERES:
        vide(nom, (x, y, 0.012), P)
    if RICHE:
        import stellar_riche
        stellar_riche.enrichir(P, M)
    texte("TEXTE_TITRE_1", TITRE_1, 0.020, (0.118, 0.565, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.024, (0.118, 0.538, 0.0003), M["or_deco"], P, espacement=1.2)
    texte("TEXTE_LOCK_1", "LOCK", 0.0065, (0.125, 0.605, 0.0003), M["blanc_texte"], P)
    texte("TEXTE_LOCK_2", "LOCK", 0.0065, (-0.045, 0.580, 0.0003), M["blanc_texte"], P)
    texte("TEXTE_JACKPOT", "JACKPOT", 0.0065, (CX, 0.496, 0.0003), M["blanc_texte"], P)
    texte("TEXTE_TIR", "SHOOT AGAIN", 0.0075, (CX, 0.212, 0.0003), M["blanc_texte"], P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0065, (CX, 0.392, 0.0003), M["blanc_texte"], P)
    texte("TEXTE_RAMPE", "RAMPE", 0.009, (0.045, 0.335, 0.0003), M["blanc_texte"], P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE", "ORBITE", 0.0085, (-0.2285, 0.345, 0.0003), M["blanc_texte"], P, rot=(0, 0, math.pi / 2))
    for i, c in enumerate("NOV"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, ((-0.13, -0.08, -0.03)[i], 0.893, 0.0003), M["blanc_texte"], P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.300), (CX - 0.01, 0.325), (CX + 0.01, 0.325), (CX + 0.03, 0.300))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0055, (x, y - 0.0125, 0.0003), M["blanc_texte"], P)
    for k, (x, y, m) in enumerate(((-0.215, 1.0, M["flash_rouge"]), (0.20, 0.985, M["flash_bleu"]))):
        cylindre("FLASHER_%d_SOCLE" % (k + 1), 0.012, 0.03, (x, y, 0), M["noir_mat"], P, segments=20)
        sphere("FLASHER_%d" % (k + 1), 0.016, (x, y, 0.03), m, P, demi=True, echelle_z=1.4)


def poteau(nom, p, P, M, h=0.034):
    cylindre(nom, 0.0035, h, (p[0], p[1], 0), M["chrome"], P, segments=12)
    cylindre(nom + "_TETE", 0.0055, 0.003, (p[0], p[1], h), M["chrome"], P, segments=6)


def construire_sling(nom, tri, mat_p, P, M):
    cx = sum(p[0] for p in tri) / 3
    cy = sum(p[1] for p in tri) / 3
    corps = [(cx + (p[0] - cx) * 0.78, cy + (p[1] - cy) * 0.78) for p in tri]
    prisme(nom + "_CORPS", corps, 0, 0.026, M["plastique_blanc"], P, biseau=0.002)
    for i, p in enumerate(tri):
        cylindre("%s_POTEAU_%d" % (nom, i), 0.0035, 0.034, (p[0], p[1], 0), M["chrome"], P, segments=12)
        cylindre("%s_ENTRETOISE_%d" % (nom, i), 0.004, 0.012, (p[0], p[1], 0.034), M["chrome_satin"], P, segments=6)
    boucle = []
    n = len(tri)
    for i in range(n):
        a = Vector(tri[i])
        prev = Vector(tri[i - 1])
        nxt = Vector(tri[(i + 1) % n])
        centre = Vector((cx, cy))
        for k in range(7):
            ang0 = math.atan2((a - centre).y, (a - centre).x)
            d1 = (a - prev).normalized()
            d2 = (nxt - a).normalized()
            n1 = Vector((d1.y, -d1.x))
            n2 = Vector((d2.y, -d2.x))
            if n1.dot(a - centre) < 0:
                n1 = -n1
                n2 = -n2
            t = k / 6
            v = (n1 * (1 - t) + n2 * t).normalized()
            boucle.append(tuple(a + v * 0.0065))
    boucle_caoutchouc(nom + "_CAOUTCHOUC", boucle, 0.0032, M["caoutchouc"], P, 0.016)
    gros = [(cx + (p[0] - cx) * 1.0, cy + (p[1] - cy) * 1.0) for p in tri]
    contour = []
    for i in range(3):
        a = Vector(gros[i])
        v = (a - Vector((cx, cy))).normalized()
        contour.append(tuple(a + v * 0.011))
    prisme("COL_" + nom, contour, -0.005, 0.10, MAT_COL, P, lisse=None)
    vide(nom + "_A", (tri[0][0], tri[0][1], 0), P)
    vide(nom + "_C", (tri[2][0], tri[2][1], 0), P)


def construire_bumper(i, x, y, m_chapeau, P, M):
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["noir_mat"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_CORPS", 0.024, 0.032, (x, y, 0.004), M["bumper_corps"], P, segments=40)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.012), M["chrome"], P)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    cylindre(nom + "_CHAPEAU", 0.032, 0.014, (x, y, 0.036), m_chapeau, P, segments=48, r2=0.029, biseau=0.004)
    texte(nom + "_LOGO", "1000", 0.008, (x, y, 0.0505), M["blanc_texte"], P)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        cylindre("%s_VIS_%d" % (nom, k), 0.0022, 0.0015, (x + 0.0215 * math.cos(a), y + 0.0215 * math.sin(a), 0.050), M["chrome"], P, segments=8)


def construire_cible(i, x, y, P, M):
    nom = "CIBLE_%d" % i
    support = boite(nom + "_SUPPORT", 0.004, 0.016, 0.03, (x - 0.004, y, 0.015), M["chrome_satin"], P, biseau=0.0008)
    face = boite(nom, 0.004, 0.022, 0.026, (x + 0.0005, y, 0.017), M["cible"], P, biseau=0.0012)
    prisme("COL_" + nom, [(x - 0.004, y - 0.013), (x + 0.004, y - 0.013), (x + 0.004, y + 0.013), (x - 0.004, y + 0.013)], -0.005, 0.10, MAT_COL, P, lisse=None)


def construire_lanceur(P, M):
    x = (X_LANCEUR + W_PF / 2) / 2 + 0.002
    L = vide("LANCEUR", (x, 0.0, 0.0), P)
    cylindre("LANCEUR_TIGE", 0.0035, 0.13, (0, -0.045, 0.012), M["chrome"], L, segments=16, axe="Y")
    cylindre("LANCEUR_EMBOUT", 0.0075, 0.012, (0, 0.081, 0.012), M["caoutchouc_noir"], L, segments=20, axe="Y", biseau=0.002)
    cylindre("LANCEUR_POMMEAU_TIGE", 0.006, 0.05, (0, -0.105, 0.012), M["chrome"], L, segments=16, axe="Y")
    sphere("LANCEUR_POMMEAU", 0.017, (0, -0.110, 0.012), M["pommeau"], L, echelle_z=1.0)
    bpy.data.objects["LANCEUR_POMMEAU"].scale = (1.0, 1.25, 1.0)
    pts = []
    for k in range(120):
        a = k / 120 * 2 * math.pi * 10
        pts.append((x + 0.0068 * math.cos(a), 0.020 + k / 120 * 0.05, 0.012 + 0.0068 * math.sin(a)))
    c = bpy.data.curves.new("LANCEUR_RESSORT", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = 0.0009
    c.bevel_resolution = 2
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (p[0], p[1], p[2], 1)
    o = bpy.data.objects.new("LANCEUR_RESSORT", c)
    lier(o, P)
    o.data.materials.append(M["chrome"])
    convertir(o)
    boite("LANCEUR_GUIDE", 0.02, 0.012, 0.03, (x, -0.004, 0.015), M["chrome_satin"], P, biseau=0.002)


def construire_rampe(P, M, suffixe, pts_plast, pts_fil, supports, mat_rampe=None, entree=(0.012, -0.003), avant=()):
    lw = 0.023
    profil_u = profil_courbe("PROFIL_RAMPE", [([(-lw - 0.002, 0.024), (-lw, 0.024), (-lw, 0.0015), (lw, 0.0015), (lw, 0.024), (lw + 0.002, 0.024), (lw + 0.002, -0.0005), (-lw - 0.002, -0.0005)], True)])
    r = courbe("RAMPE" + suffixe, pts_plast, P, mat_rampe or M["rampe"], profil=profil_u)
    convertir(r)
    cercle = lambda cx, cy, rr: ([(cx + rr * math.cos(2 * math.pi * k / 10), cy + rr * math.sin(2 * math.pi * k / 10)) for k in range(10)], True)
    profil_fil = profil_courbe("PROFIL_FIL", [cercle(-0.0085, 0.0, 0.0013), cercle(0.0085, 0.0, 0.0013), cercle(-0.017, 0.016, 0.0013), cercle(0.017, 0.016, 0.0013)])
    f = courbe("RAMPE_FIL" + suffixe, pts_fil, P, M["chrome"], profil=profil_fil)
    convertir(f)
    profil_col = profil_courbe("PROFIL_COL", [([(-lw - 0.004, 0.035), (-lw, 0.035), (-lw, 0.0), (lw, 0.0), (lw, 0.035), (lw + 0.004, 0.035), (lw + 0.004, -0.004), (-lw - 0.004, -0.004)], True)])
    pts_col = pts_plast[:-1] + [(p[0], p[1], p[2] - 0.0005) for p in pts_fil]
    x0, y0 = pts_plast[0][0], pts_plast[0][1]
    dx, dy = pts_plast[1][0] - x0, pts_plast[1][1] - y0
    n = math.hypot(dx, dy)
    pts_col[0] = (x0 - dx / n * entree[0], y0 - dy / n * entree[0], entree[1])
    pts_col[:0] = [(x0 - dx / n * d, y0 - dy / n * d, z) for d, z in avant]
    c = courbe("COL_RAMPE" + suffixe, pts_col, P, MAT_COL, profil=profil_col)
    convertir(c)
    for o in (profil_u, profil_fil, profil_col):
        bpy.data.objects.remove(o, do_unlink=True)
    for i, (p, dec) in enumerate(supports):
        cylindre("RAMPE%s_SUPPORT_%d" % (suffixe, i), 0.0025, max(0.004, p[2] - 0.001), (p[0] + dec, p[1], 0), M["chrome_satin"], P, segments=10)
    ang = math.atan2(dy, dx) - math.pi / 2
    c_, s_ = math.cos(ang), math.sin(ang)
    lang = [(-lw, -0.017), (lw, -0.017), (lw, 0.002), (-lw, 0.002)]
    lang = [(x0 + px * c_ - py * s_, y0 + px * s_ + py * c_) for px, py in lang]
    objet_bm("RAMPE%s_LANGUETTE" % suffixe, bm_prisme(lang, 0.0, 0.0012), M["chrome_satin"], P)


def pied_fil_g(P, M, bloc=None):
    bloc = bloc or [(-0.213, 0.419), (-0.176, 0.419), (-0.176, 0.444), (-0.213, 0.472)]
    prisme("COL_PIED_FIL_G", bloc, -0.005, 0.021, MAT_COL, P)
    prisme("PIED_FIL_G", bloc, 0.0, 0.020, M["chrome_satin"], P, biseau=0.001)


def pied_fil_d(P, M, bloc=None):
    bloc = bloc or [(0.155, 0.41), (0.2155, 0.41), (0.2155, 0.552), (0.165, 0.540), (0.155, 0.50)]
    prisme("COL_PIED_FIL_D", bloc, -0.005, 0.016, MAT_COL, P)
    prisme("PIED_FIL_D", bloc, 0.0, 0.015, M["chrome_satin"], P, biseau=0.001)


def coin_batte_dh(pivot, P, M):
    x, y = pivot
    coin = [(0.2155, y - 0.007), (0.2155, y + 0.047), (x, y + 0.014)]
    prisme("COL_COIN_DH", coin, -0.005, 0.03, MAT_COL, P)
    prisme("COIN_DH", coin, 0.0, 0.028, M["chrome_satin"], P, biseau=0.001)


def construire_trou(i, x, y, d, P, M):
    nom = "TROU_%d" % i
    vide(nom, (x, y, 0), P)
    vide(nom + "_DIR", (x + d[0] * 0.05, y + d[1] * 0.05, 0), P)
    cylindre(nom + "_FOND", 0.0175, 0.0006, (x, y, -0.0001), M["trou"], P, segments=40)
    tore(nom + "_BAGUE", 0.0185, 0.0016, (x, y, 0.0008), M["chrome"], P)
    a0 = math.atan2(-d[1], -d[0])
    arc = [(x + 0.024 * math.cos(a0 + t), y + 0.024 * math.sin(a0 + t)) for t in np.linspace(-1.3, 1.3, 14)]
    mur(nom + "_ECRAN", arc, 0.0025, 0.022, M["chrome_satin"], P, collision=False)


def construire_spinner(P, M):
    x, y = SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.024, y, 0), M["chrome"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.050, (x - 0.025, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    bm = bm_boite(0.040, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1)
    objet_bm("SPINNER_PLAQUE", bm, M["spinner"], v)
    texte("SPINNER_MOTIF", "SF", 0.010, (0, -0.0009, -0.011), M["or_deco"], v, rot=(math.pi / 2, 0, 0))


def forme_batte(longueur=0.075, r1=0.0115, r2=0.0058, n=14):
    pts = []
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n
        pts.append((r1 * math.cos(a), r1 * math.sin(a)))
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((longueur + r2 * math.cos(a), r2 * math.sin(a)))
    return pts


def construire_battes(P, M):
    for nom, piv, rot in (("BATTE_G", PIVOT_G, math.radians(-28)), ("BATTE_D", PIVOT_D, math.radians(180 + 28))):
        bm = bm_prisme(forme_batte(r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
        corps_faces = list(bm.faces)
        bm2 = bm_prisme(forme_batte(), 0.0085, 0.0165, biseau=0.002)
        me_tmp = bpy.data.meshes.new("tmp")
        bm2.to_mesh(me_tmp)
        bm2.free()
        n0 = len(bm.faces)
        bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        bm.faces.ensure_lookup_table()
        for k, f in enumerate(bm.faces):
            f.material_index = 0 if k < n0 else 1
        o = objet_bm(nom, bm, [M["batte"], M["caoutchouc_noir"]], P, lisse=35, loc=(piv[0], piv[1], 0.0), rot=(0, 0, rot))
        cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), M["chrome"], o, segments=16)
        texte(nom + "_MARQUE", "SF", 0.0075, (0.030, 0, 0.0228), M["or_deco"], o)


def construire_tablier(P, M):
    w2 = W_PF / 2
    pts = [(-w2, -0.02), (X_LANCEUR - 0.004, -0.02), (X_LANCEUR - 0.004, 0.105), (CX + 0.075, 0.105),
           (CX + 0.045, 0.128), (CX - 0.045, 0.128), (CX - 0.075, 0.105), (-w2, 0.105)]
    bm = bm_prisme(pts, 0.0, 0.034, biseau=0.002)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + w2) / (X_LANCEUR + w2), (l.vert.co.y + 0.02) / 0.148)
    objet_bm("TABLIER", bm, M["tablier"], P, lisse=35)
    for k, (x0, x1) in enumerate(((-0.235, -0.12), (0.062, 0.177))):
        plan_uv("CARTE_%d" % (k + 1), [(x0, 0.02), (x1, 0.02), (x1, 0.088), (x0, 0.088)], 0.0345, M["carte"], P)
    texte("TABLIER_LOGO", TITRE_1 + " " + TITRE_2, 0.0105, (CX, 0.112 - 0.004, 0.0345), M["or_deco"], P, espacement=1.1)


def construire_plastiques(P, M):
    for nom, tri, m in (("PLASTIQUE_SLING_G", SLING_G, M["plast_orange"]), ("PLASTIQUE_SLING_D", SLING_D, M["plast_violet"])):
        cx = sum(p[0] for p in tri) / 3
        cy = sum(p[1] for p in tri) / 3
        contour = []
        for p in tri:
            v = (Vector(p) - Vector((cx, cy)))
            contour.append(tuple(Vector(p) + v.normalized() * 0.016))
        prisme(nom, contour, 0.046, 0.049, m, P, biseau=0.001)
    guide_h = [(-0.165, 0.905), (-0.150, 0.905), (0.010, 0.905), (0.025, 0.905), (0.025, 0.920), (-0.165, 0.920)]
    prisme("PLASTIQUE_COULOIRS", [(-0.168, 0.985), (0.010, 0.985), (0.010, 1.0), (-0.168, 1.0)], 0.036, 0.039, M["plast_orange"], P, biseau=0.001)


def exporter(chemin=SORTIE_GLB):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=chemin,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_image_format="JPEG",
        export_jpeg_quality=92,
        export_lights=False,
        export_cameras=False,
        export_extras=False,
        use_selection=False,
    )


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
