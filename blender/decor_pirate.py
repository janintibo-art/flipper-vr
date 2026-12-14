import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix

import generer_flipper as gf
from generer_flipper import mat, vide, boite, cylindre, tore, sphere, objet_bm, Toile, fbm, sauver_image


def catmull(pts, n_par_segment=8):
    p = [Vector(x) for x in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n_par_segment):
            t = k / n_par_segment
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2])
    return out


def reperes(pts):
    n = len(pts)
    tang = []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        t = (b - a)
        tang.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tang[0].cross(ref).normalized()
    normales = [nrm]
    for i in range(1, n):
        axe = tang[i - 1].cross(tang[i])
        if axe.length > 1e-8:
            ang = math.asin(max(-1.0, min(1.0, axe.length)))
            nrm = Matrix.Rotation(ang, 3, axe.normalized()) @ nrm
        nrm = (nrm - tang[i] * nrm.dot(tang[i])).normalized()
        normales.append(nrm)
    binormales = [t.cross(nn) for t, nn in zip(tang, normales)]
    return tang, normales, binormales


def bm_tube(bm, pts, rayons, seg=12, fermer=True, aplati=1.0):
    pts = [Vector(p) for p in pts]
    tang, nrm, bnm = reperes(pts)
    anneaux = []
    for i, p in enumerate(pts):
        r = rayons(i / (len(pts) - 1)) if callable(rayons) else rayons
        anneaux.append([bm.verts.new(p + (nrm[i] * math.cos(2 * math.pi * k / seg) + bnm[i] * math.sin(2 * math.pi * k / seg) * aplati) * r) for k in range(seg)])
    for i in range(len(anneaux) - 1):
        for k in range(seg):
            bm.faces.new((anneaux[i][k], anneaux[i][(k + 1) % seg], anneaux[i + 1][(k + 1) % seg], anneaux[i + 1][k]))
    if fermer:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])
    return tang, nrm, bnm


def tube(nom, pts, rayons, m, parent=None, seg=12, fermer=True, lisse=True):
    bm = bmesh.new()
    bm_tube(bm, pts, rayons, seg, fermer)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if lisse:
        for f in bm.faces:
            f.smooth = True
    return objet_bm(nom, bm, m, parent)


def corde(nom, pts, r, m, parent=None, pas=0.016, densite=10, echantillons=6):
    chemin = catmull(pts, densite)
    longueur = 0.0
    abscisses = [0.0]
    for i in range(1, len(chemin)):
        longueur += (chemin[i] - chemin[i - 1]).length
        abscisses.append(longueur)
    n = max(8, int(longueur / (pas / echantillons)))
    fin = []
    j = 0
    for k in range(n + 1):
        s = longueur * k / n
        while j < len(chemin) - 2 and abscisses[j + 1] < s:
            j += 1
        seg_l = max(1e-9, abscisses[j + 1] - abscisses[j])
        fin.append(chemin[j].lerp(chemin[j + 1], (s - abscisses[j]) / seg_l))
    tang, nrm, bnm = reperes(fin)
    bm = bmesh.new()
    for brin in range(3):
        brin_pts = []
        for k, p in enumerate(fin):
            a = (longueur * k / n) / pas * 2 * math.pi + brin * 2 * math.pi / 3
            brin_pts.append(p + (nrm[k] * math.cos(a) + bnm[k] * math.sin(a)) * r * 0.5)
        bm_tube(bm, brin_pts, r * 0.55, seg=5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    return objet_bm(nom, bm, m, parent)


def tentacule(nom, base, hauteur, direction, M, parent, phase=0.0, r0=0.0085):
    bx, by, bz = base
    d = Vector((direction[0], direction[1], 0)).normalized()
    cote = Vector((-d.y, d.x, 0))
    pts = []
    n1 = 14
    for i in range(n1):
        u = i / (n1 - 1)
        pts.append(Vector((bx, by, bz)) + d * (0.012 * u) + cote * (0.010 * math.sin(u * 4 + phase) * u) + Vector((0, 0, hauteur * u)))
    sommet = pts[-1]
    n2 = 16
    for i in range(1, n2):
        u = i / (n2 - 1)
        a = u * 1.55 * math.pi
        R = 0.016 * (1 - 0.45 * u)
        pts.append(sommet + Vector((0, 0, 1)) * R * math.sin(a) + d * R * (1 - math.cos(a)))
    rayon = lambda s: r0 * (1 - s) ** 0.85 + 0.0012
    bm = bmesh.new()
    tang, nrm, bnm = bm_tube(bm, pts, rayon, seg=14)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    o = objet_bm(nom, bm, M["kraken"], parent)
    bmv = bmesh.new()
    for i in range(2, len(pts) - 3, 2):
        s = i / (len(pts) - 1)
        interieur = tang[i].cross(cote).normalized()
        if interieur.dot(d) > 0 and i < n1:
            interieur = -interieur
        r = rayon(s)
        c = pts[i] + interieur * r * 0.9
        rv = max(0.0012, r * 0.38)
        mtx = Matrix.Translation(c) @ interieur.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, 0.45, 1))
        bmesh.ops.create_uvsphere(bmv, u_segments=10, v_segments=6, radius=rv, matrix=mtx)
    for f in bmv.faces:
        f.smooth = True
    objet_bm(nom + "_VENTOUSES", bmv, M["ventouse"], parent)
    return o


def crane(nom, centre, taille, M, parent, rot=(0, 0, 0), os_croises=True):
    g = vide(nom, centre, parent)
    g.rotation_euler = rot
    s = taille
    o = sphere(nom + "_TETE", 0.5 * s, (0, 0, 0.05 * s), M["os"], g, seg=24, anneaux=14)
    o.scale = (0.95, 1.0, 1.05)
    boite(nom + "_MACHOIRE", 0.55 * s, 0.45 * s, 0.28 * s, (0, -0.12 * s, -0.36 * s), M["os"], g, biseau=0.08 * s)
    for sx in (-1, 1):
        sphere(nom + "_OEIL_%d" % (sx + 1), 0.15 * s, (sx * 0.19 * s, -0.40 * s, 0.0), M["noir_creux"], g, seg=12, anneaux=8)
    sphere(nom + "_NEZ", 0.07 * s, (0, -0.47 * s, -0.17 * s), M["noir_creux"], g, seg=8, anneaux=6)
    for k in range(5):
        boite("%s_DENT_%d" % (nom, k), 0.075 * s, 0.04 * s, 0.11 * s, ((k - 2) * 0.095 * s, -0.355 * s, -0.33 * s), M["os"], g, biseau=0.015 * s)
    if os_croises:
        for k, a in enumerate((0.75, -0.75)):
            dx, dz = math.cos(a), math.sin(a)
            p0 = Vector((-dx * 0.95 * s, 0.12 * s, -dz * 0.95 * s - 0.05 * s))
            p1 = Vector((dx * 0.95 * s, 0.12 * s, dz * 0.95 * s - 0.05 * s))
            tube("%s_OS_%d" % (nom, k), [p0, p1], 0.07 * s, M["os"], g, seg=10)
            for j, p in enumerate((p0, p1)):
                for e in (-1, 1):
                    perp = Vector((-dz, 0, dx)) * e * 0.07 * s
                    sphere("%s_OS_%d_BOUT_%d%d" % (nom, k, j, e + 1), 0.08 * s, tuple(p + perp), M["os"], g, seg=10, anneaux=6)
    return g


def gouvernail(nom, centre, R, M, parent, rot=(math.pi / 2, 0, 0)):
    g = vide(nom, centre, parent)
    g.rotation_euler = rot
    t = tore(nom + "_JANTE", R, R * 0.06, (0, 0, 0), M["bois_galion"], g, seg=56, seg2=10)
    tore(nom + "_JANTE_INT", R * 0.42, R * 0.04, (0, 0, 0), M["bois_galion"], g, seg=36, seg2=8)
    tore(nom + "_CERCLAGE", R, R * 0.068, (0, 0, 0), M["chrome_satin"], g, seg=56, seg2=6).scale = (1, 1, 0.35)
    cylindre(nom + "_MOYEU", R * 0.16, R * 0.18, (0, 0, -R * 0.09), M["chrome_satin"], g, segments=24, biseau=R * 0.02)
    for k in range(8):
        a = 2 * math.pi * k / 8
        d = Vector((math.cos(a), math.sin(a), 0))
        tube("%s_RAYON_%d" % (nom, k), [d * R * 0.12, d * R * 0.5, d * R * 1.0], lambda s: R * (0.05 - 0.015 * s), M["bois_galion"], g, seg=10)
        poignee = [d * R * 1.04, d * R * 1.18, d * R * 1.3]
        tube("%s_POIGNEE_%d" % (nom, k), poignee, lambda s: R * (0.035 + 0.025 * math.sin(math.pi * s)), M["bois_clair"], g, seg=10)
        sphere("%s_BOUT_%d" % (nom, k), R * 0.045, tuple(d * R * 1.32), M["bois_clair"], g, seg=10, anneaux=6)
    return g


def ancre(nom, centre, taille, M, parent, rot=(0, 0, 0)):
    g = vide(nom, centre, parent)
    g.rotation_euler = rot
    s = taille
    m = M["fer_noir"]
    tube(nom + "_VERGE", [(0, 0, -0.42 * s), (0, 0, 0.42 * s)], 0.045 * s, m, g, seg=10)
    tore(nom + "_ORGANEAU", 0.1 * s, 0.025 * s, (0, 0, 0.53 * s), m, g, seg=20, seg2=6).rotation_euler = (math.pi / 2, 0, 0)
    tube(nom + "_JAS", [(-0.3 * s, 0, 0.32 * s), (0.3 * s, 0, 0.32 * s)], 0.035 * s, m, g, seg=8)
    for sx in (-1, 1):
        sphere("%s_JAS_BOUT_%d" % (nom, sx + 1), 0.05 * s, (sx * 0.3 * s, 0, 0.32 * s), m, g, seg=10, anneaux=6)
    arc = [(0.38 * s * math.sin(a), 0, -0.42 * s + 0.38 * s * (1 - math.cos(a)) - 0.02 * s) for a in np.linspace(-1.25, 1.25, 15)]
    tube(nom + "_BRAS", arc, lambda u: 0.045 * s * (0.75 + 0.25 * math.sin(math.pi * u)), m, g, seg=10)
    for sx in (-1, 1):
        a = sx * 1.25
        p = Vector((0.38 * s * math.sin(a), 0, -0.42 * s + 0.38 * s * (1 - math.cos(a)) - 0.02 * s))
        o = sphere("%s_PATTE_%d" % (nom, sx + 1), 0.11 * s, tuple(p), m, g, seg=12, anneaux=8)
        o.scale = (0.55, 0.25, 1.0)
        o.rotation_euler = (0, sx * 0.7, 0)
    return g


def lanterne(nom, pos, M, parent, m_verre, echelle=1.0):
    g = vide(nom, pos, parent)
    g.scale = (echelle, echelle, echelle)
    cylindre(nom + "_SOCLE", 0.03, 0.012, (0, 0, 0), M["fer_noir"], g, segments=16, biseau=0.002)
    cylindre(nom + "_VERRE", 0.024, 0.06, (0, 0, 0.012), m_verre, g, segments=20)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cylindre("%s_MONTANT_%d" % (nom, k), 0.0025, 0.06, (0.026 * math.cos(a), 0.026 * math.sin(a), 0.012), M["fer_noir"], g, segments=6)
    cylindre(nom + "_TOIT", 0.034, 0.025, (0, 0, 0.072), M["fer_noir"], g, segments=16, r2=0.006)
    tore(nom + "_ANSE", 0.018, 0.0025, (0, 0, 0.105), M["fer_noir"], g, seg=20, seg2=6).rotation_euler = (math.pi / 2, 0, 0)
    return g


def ile(nom, pos, M, parent):
    g = vide(nom, pos, parent)
    o = sphere(nom + "_SABLE", 0.026, (0, 0, -0.004), M["sable"], g, seg=24, anneaux=12, demi=True)
    o.scale = (1.0, 0.85, 0.45)
    for k in range(5):
        a = k * 1.3
        sphere("%s_ROCHER_%d" % (nom, k), 0.006 + 0.002 * (k % 2), (0.022 * math.cos(a), 0.018 * math.sin(a), 0.0), M["rocher"], g, seg=8, anneaux=5)
    tronc = [(0.004, 0.0, 0.006), (0.0, 0.002, 0.03), (-0.008, 0.004, 0.055), (-0.018, 0.006, 0.072)]
    tube(nom + "_TRONC", catmull(tronc, 6), lambda s: 0.0042 - 0.0018 * s, M["palmier"], g, seg=10)
    sommet = Vector(tronc[-1])
    bmf = bmesh.new()
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        cote = Vector((-d.y, d.x, 0))
        rangs = []
        for i in range(9):
            u = i / 8
            c = sommet + d * (0.034 * u) + Vector((0, 0, 0.012 * math.sin(u * 2.2) - 0.022 * u * u))
            w = 0.0075 * math.sin(math.pi * min(1.0, u * 1.1 + 0.05))
            rangs.append((bmf.verts.new(c - cote * w + Vector((0, 0, 0.002 * u))), bmf.verts.new(c), bmf.verts.new(c + cote * w + Vector((0, 0, 0.002 * u)))))
        for i in range(8):
            for j in range(2):
                bmf.faces.new((rangs[i][j], rangs[i][j + 1], rangs[i + 1][j + 1], rangs[i + 1][j]))
    for f in bmf.faces:
        f.smooth = True
    objet_bm(nom + "_PALMES", bmf, M["feuille"], g)
    for k in range(3):
        sphere("%s_COCO_%d" % (nom, k), 0.0032, tuple(sommet + Vector((0.004 * math.cos(k * 2.1), 0.004 * math.sin(k * 2.1), -0.005))), M["bois_galion"], g, seg=8, anneaux=6)
    c = vide(nom + "_COFFRET", (0.012, -0.012, 0.004), g)
    c.rotation_euler = (0, 0, 0.5)
    boite(nom + "_COFFRET_CAISSE", 0.014, 0.009, 0.007, (0, 0, 0.0035), M["bois_galion"], c, biseau=0.0008)
    boite(nom + "_COFFRET_OR", 0.012, 0.007, 0.002, (0, 0, 0.0075), M["piece"], c)
    o = boite(nom + "_COFFRET_COUVERCLE", 0.014, 0.0025, 0.008, (0, 0.0045, 0.011), M["bois_galion"], c, biseau=0.0006)
    return g


def peinture(H, W, graine, horizon, lune, galion, kraken, eclair=True, titre_sombre=0.0):
    rng = np.random.default_rng(graine)
    asp = W / H
    img = np.zeros((H, W, 3), dtype=np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xx = np.linspace(0, asp, W, dtype=np.float32)[None, :]
    n1 = fbm(H, W, max(8, H // 4), graine)
    n2 = fbm(H, W, max(4, H // 14), graine + 7, 4)
    n3 = fbm(H, W, max(3, H // 40), graine + 13, 3)
    haut = np.array((0.015, 0.02, 0.06), np.float32)
    bas = np.array((0.22, 0.14, 0.24), np.float32)
    img[:] = haut + (bas - haut) * np.clip(yy / horizon, 0, 1)[..., None] ** 1.4
    d_lune = np.sqrt((xx - lune[0]) ** 2 + (yy - lune[1]) ** 2)
    img += np.array((0.55, 0.5, 0.65), np.float32) * (np.exp(-d_lune * 5.0) * 0.45)[..., None]
    nuage = np.clip((n1 * 0.7 + n2 * 0.3 - 0.47) * 3.2, 0, 1) * (yy < horizon + 0.02)
    eclaire = np.clip(1.0 - d_lune * 1.6, 0, 1) * np.clip((n2 - 0.4) * 3, 0, 1)
    couleur_nuage = np.array((0.09, 0.08, 0.14), np.float32) + np.array((0.7, 0.62, 0.55), np.float32) * eclaire[..., None]
    img = img * (1 - nuage[..., None] * 0.85) + couleur_nuage * (nuage[..., None] * 0.85)
    disque = np.clip((0.055 - d_lune) * 300, 0, 1) * (1 - nuage * 0.7)
    img = img * (1 - disque[..., None]) + np.array((1.0, 0.96, 0.82), np.float32) * disque[..., None]
    t = Toile(img, 0, asp, 1, 0)
    if eclair:
        x = lune[0] + asp * 0.45
        y = 0.0
        pts = [(x, y)]
        while y < horizon - 0.05:
            y += rng.uniform(0.03, 0.07)
            x += rng.uniform(-0.05, 0.05)
            pts.append((x, y))
        t.lueur(pts[len(pts) // 2][0], pts[len(pts) // 2][1], 0.35, (0.35, 0.45, 0.9), 0.55)
        t.polyligne(pts, 0.010, (0.55, 0.7, 1.0), 0.6)
        t.polyligne(pts, 0.004, (1.0, 1.0, 1.0), 1.0)
        b = pts[len(pts) // 2]
        t.polyligne([b, (b[0] + 0.06, b[1] + 0.05), (b[0] + 0.05, b[1] + 0.1)], 0.003, (0.85, 0.9, 1.0), 0.9)
    if kraken:
        kx, ky, ks = kraken
        dome = ((xx - kx) / (ks * 1.0)) ** 2 + ((yy - ky) / (ks * 0.8)) ** 2
        tete = (dome < 1.0) & (yy < ky + 0.02)
        ombre = np.clip(0.4 + (xx - kx) / ks * -0.3 + (yy - ky) / ks * 0.4, 0.2, 1)
        peau = np.array((0.06, 0.22, 0.14), np.float32) * (0.6 + 0.8 * n3)[..., None] * ombre[..., None]
        img = np.where(tete[..., None], peau, img)
        t.img = img
        for sx in (-1, 1):
            ex, ey = kx + sx * ks * 0.38, ky - ks * 0.25
            t.lueur(ex, ey, ks * 0.5, (1.0, 0.6, 0.05), 0.7)
            t.disque(ex, ey, ks * 0.14, (1.0, 0.82, 0.15), alpha=1.0)
            t.disque(ex, ey, ks * 0.05, (0.0, 0.0, 0.0), alpha=1.0)
    mer = yy > horizon + (n2 - 0.5) * 0.025
    eau = np.array((0.01, 0.05, 0.07), np.float32) + np.array((0.04, 0.2, 0.24), np.float32) * (n2 * np.clip((yy - horizon) * 3, 0.3, 1.0))[..., None]
    crete = np.sin(yy * 140 + np.sin(xx * 9 + n1 * 5) * 3 + n2 * 9)
    ecume = np.clip((crete - 0.82) * 6, 0, 1) * np.clip((yy - horizon) * 4, 0, 1)
    eau = eau + np.array((0.55, 0.75, 0.8), np.float32) * (ecume * 0.55)[..., None]
    reflet = np.exp(-((xx - lune[0]) * 5) ** 2) * (crete > 0.4) * np.clip(1.2 - (yy - horizon) * 3, 0, 1) * 0.45
    eau = eau + np.array((0.9, 0.85, 0.65), np.float32) * reflet[..., None]
    img = np.where(mer[..., None], eau, img)
    t.img = img
    if kraken:
        kx, ky, ks = kraken
        for k in range(7):
            x0 = kx + (k - 3) * ks * 0.55 + rng.uniform(-0.03, 0.03)
            ang = -math.pi / 2 + (k - 3) * 0.28 + rng.uniform(-0.15, 0.15)
            tentacule_2d(t, x0, horizon + 0.03 + rng.uniform(0, 0.06), ks * rng.uniform(2.2, 3.4), ang, ks * 0.2, 800 + graine + k)
    if galion:
        gx, gy, gs, inclinaison = galion
        galion_2d(t, gx, gy, gs, inclinaison)
        if kraken:
            kx, ky, ks = kraken
            tentacule_2d(t, gx + gs * 0.25, gy + 0.12, gs * 1.1, -math.pi / 2 - 0.5, ks * 0.17, 990 + graine)
    vague = 0.93 + 0.03 * np.sin(xx * 7 + 1.0) + (n1 - 0.5) * 0.04
    front = yy > vague
    img = t.img
    img = np.where(front[..., None], np.array((0.02, 0.09, 0.11), np.float32) + np.array((0.5, 0.7, 0.75), np.float32) * np.clip(1 - (yy - vague) * 40, 0, 1)[..., None] * 0.7, img)
    vig = np.clip(1.25 - np.sqrt(((xx / asp) - 0.5) ** 2 + (yy - 0.5) ** 2) * 1.1, 0, 1)
    img *= (0.45 + 0.55 * vig)[..., None]
    if titre_sombre > 0:
        ht = int(H * titre_sombre)
        img[:ht] *= np.linspace(0.3, 1.0, ht)[:, None, None]
    t.img = img
    return img, t


def tentacule_2d(t, x0, y0, longueur, angle, ep, graine, n=60):
    rng = np.random.default_rng(graine)
    ph = rng.random() * 6
    sens = 1 if rng.random() > 0.5 else -1
    pts = [(x0, y0)]
    for k in range(1, n):
        s = k / (n - 1)
        a = angle + sens * (math.sin(s * 3.5 + ph) * 0.5 * s + s ** 3 * 2.2)
        px, py = pts[-1]
        pts.append((px + math.cos(a) * longueur / n, py + math.sin(a) * longueur / n))
    for k in range(n - 1):
        e = ep * (1 - k / n) ** 0.9 + ep * 0.06
        t.segment(pts[k], pts[k + 1], e, (0.08, 0.26, 0.15), 1.0)
    for k in range(n - 1):
        e = ep * (1 - k / n) ** 0.9 + ep * 0.06
        dx, dy = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
        nn = math.hypot(dx, dy) or 1
        off = (-dy / nn * e * 0.25 * sens, dx / nn * e * 0.25 * sens)
        t.segment((pts[k][0] - off[0], pts[k][1] - off[1]), (pts[k + 1][0] - off[0], pts[k + 1][1] - off[1]), e * 0.35, (0.25, 0.55, 0.3), 0.5)
    for k in range(3, n - 4, 3):
        dx, dy = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
        nn = math.hypot(dx, dy) or 1
        e = ep * (1 - k / n) ** 0.9
        cx, cy = pts[k][0] + dy / nn * e * 0.42 * sens, pts[k][1] - dx / nn * e * 0.42 * sens
        t.disque(cx, cy, e * 0.22, (0.85, 0.6, 0.55), alpha=0.95)
        t.disque(cx, cy, e * 0.09, (0.4, 0.2, 0.2), alpha=0.9)


def galion_2d(t, cx, cy, s, inclinaison=0.0):
    ci, si = math.cos(inclinaison), math.sin(inclinaison)

    def p(dx, dy):
        x, y = dx * s, -dy * s
        return (cx + x * ci - y * si, cy + x * si + y * ci)
    coque = [p(-0.5, 0.0), p(0.42, 0.0), p(0.58, 0.2), p(0.34, 0.14), p(-0.36, 0.14), p(-0.42, 0.3), p(-0.58, 0.3)]
    t.polygone(coque, (0.10, 0.05, 0.03), 1.0)
    t.polyligne([p(-0.56, 0.24), p(-0.4, 0.12), p(0.36, 0.12), p(0.54, 0.17)], 0.008 * s, (0.85, 0.62, 0.25), 0.95)
    for k in range(9):
        x = -0.32 + k * 0.08
        t.polygone([p(x, 0.05), p(x + 0.035, 0.05), p(x + 0.035, 0.085), p(x, 0.085)], (1.0, 0.75, 0.3), 0.95)
    t.lueur(*p(-0.5, 0.33), 0.08 * s, (1.0, 0.6, 0.15), 0.8)
    for m, h in ((-0.25, 0.8), (0.04, 1.0), (0.3, 0.75)):
        t.segment(p(m, 0.14), p(m, 0.14 + h), 0.014 * s, (0.08, 0.05, 0.03), 1.0)
        for y0, lv in ((0.22, 0.19), (0.47, 0.16), (0.69, 0.11)):
            if y0 + 0.2 < h + 0.14:
                b0, b1 = 0.14 + y0, 0.14 + y0 + 0.2
                t.polygone([p(m - lv, b0), p(m + lv, b0), p(m + lv * 0.9 + 0.04, b1), p(m - lv * 0.9 + 0.04, b1)], (0.78, 0.68, 0.5), 0.97)
                t.polygone([p(m, b0), p(m + lv, b0), p(m + lv * 0.9 + 0.04, b1), p(m + 0.02, b1)], (0.55, 0.45, 0.32), 0.8)
                t.segment(p(m - lv - 0.02, b1), p(m + lv * 0.9 + 0.06, b1), 0.008 * s, (0.08, 0.05, 0.03), 1.0)
    t.segment(p(0.42, 0.16), p(0.78, 0.36), 0.01 * s, (0.08, 0.05, 0.03), 1.0)
    t.polygone([p(0.42, 0.2), p(0.04, 0.95), p(0.4, 0.35)], (0.7, 0.6, 0.44), 0.9)
    t.polygone([p(0.05, 1.14), p(0.2, 1.1), p(0.19, 1.02), p(0.05, 1.04)], (0.02, 0.02, 0.02), 1.0)
    t.disque(*p(0.12, 1.08), 0.012 * s, (0.9, 0.9, 0.85), alpha=1.0)


def plaque_art(nom, contour, z0, z1, cellule, m_art, parent, rotation_uv=0.0):
    import atlas_pirate
    u0, v0, u1, v1 = atlas_pirate.uv_cellule(cellule)
    xs = [p[0] for p in contour]
    ys = [p[1] for p in contour]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cote = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bm = gf.bm_prisme(contour, z0, z1, biseau=0.0008, segments=1)
    lay = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            x, y = l.vert.co.x - cx, l.vert.co.y - cy
            if rotation_uv:
                c, s = math.cos(rotation_uv), math.sin(rotation_uv)
                x, y = x * c - y * s, x * s + y * c
            u = 0.5 + x / cote
            v = 0.5 + y / cote
            l[lay].uv = (u0 + (u1 - u0) * min(1, max(0, u)), v0 + (v1 - v0) * min(1, max(0, v)))
    return objet_bm(nom, bm, m_art, parent)


def panneau(nom, p0, p1, largeur, z_bas, hauteur, cellule, M, parent):
    import atlas_pirate
    u0, v0, u1, v1 = atlas_pirate.uv_cellule(cellule)
    a = Vector(p0[:2])
    d = (Vector(p1[:2]) - a).normalized()
    lat = Vector((d.y, -d.x))
    c = a + d * 0.012
    ang = math.atan2(d.y, d.x) - math.pi / 2
    g = vide(nom, (c.x, c.y, 0.0), parent)
    g.rotation_euler = (0, 0, ang)
    bm = bmesh.new()
    e = 0.0025
    w = largeur / 2
    coins = [(-w, -e, z_bas), (w, -e, z_bas), (w, -e, z_bas + hauteur), (-w, -e, z_bas + hauteur)]
    vs = [bm.verts.new(p) for p in coins]
    dos = [bm.verts.new((p[0], e, p[2])) for p in coins]
    face = bm.faces.new(vs)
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
    objet_bm(nom + "_PLAQUE", bm, M["art"], g)
    for sx in (-1, 1):
        cylindre("%s_POTEAU_%d" % (nom, sx + 1), 0.0022, z_bas + hauteur + 0.004, (sx * (w + 0.002), 0, 0), M["bois_galion"], g, segments=10)
        sphere("%s_POMMEAU_%d" % (nom, sx + 1), 0.0032, (sx * (w + 0.002), 0, z_bas + hauteur + 0.005), M["chrome_satin"], g, seg=10, anneaux=6)
    return g, [tuple(c + lat * sx * (w + 0.002)) for sx in (-1, 1)]


def perroquet(nom, pos, rot_z, M, parent):
    g = vide(nom, pos, parent)
    g.rotation_euler = (0, 0, rot_z)
    tube(nom + "_PERCHOIR", [(-0.012, 0.0, 0.002), (0.012, 0.0, 0.002)], 0.0016, M["bois_galion"], g, seg=8)
    o = sphere(nom + "_CORPS", 0.0085, (0, 0.001, 0.013), M["ara_rouge"], g, seg=16, anneaux=10)
    o.scale = (0.95, 0.9, 1.45)
    o.rotation_euler = (-0.25, 0, 0)
    tete = vide(nom + "_TETE", (0, -0.002, 0.025), g)
    sphere(nom + "_CRANE", 0.0068, (0, 0, 0.002), M["ara_rouge"], tete, seg=16, anneaux=10)
    sphere(nom + "_JOUE_G", 0.0035, (-0.0045, -0.004, 0.001), M["os"], tete, seg=10, anneaux=6)
    sphere(nom + "_JOUE_D", 0.0035, (0.0045, -0.004, 0.001), M["os"], tete, seg=10, anneaux=6)
    for sx in (-1, 1):
        sphere("%s_OEIL_%d" % (nom, sx + 1), 0.0013, (sx * 0.0048, -0.0055, 0.003), M["noir_creux"], tete, seg=8, anneaux=6)
    bec = [(0, -0.0055, 0.0015), (0, -0.0095, 0.0005), (0, -0.0102, -0.0025), (0, -0.0085, -0.004)]
    tube(nom + "_BEC", catmull(bec, 4), lambda s: 0.0028 * (1 - s) + 0.0004, M["bec"], tete, seg=10)
    queue = [(0, 0.006, 0.006), (0, 0.012, -0.002), (0, 0.016, -0.014)]
    bmq = bmesh.new()
    bm_tube(bmq, catmull(queue, 5), lambda s: 0.003 * (1 - s * 0.6), seg=8, aplati=0.25)
    for f in bmq.faces:
        f.smooth = True
    objet_bm(nom + "_QUEUE", bmq, M["ara_bleu"], g)
    for sx, cote in ((-1, "G"), (1, "D")):
        aile = vide("%s_AILE_%s" % (nom, cote), (sx * 0.0075, 0.001, 0.019), g)
        o = sphere("%s_AILE_%s_PLUMES" % (nom, cote), 0.008, (sx * 0.002, 0.004, -0.006), M["ara_bleu"], aile, seg=12, anneaux=8)
        o.scale = (0.3, 0.75, 1.2)
        o.rotation_euler = (-0.35, 0, 0)
        o = sphere("%s_AILE_%s_JAUNE" % (nom, cote), 0.005, (sx * 0.0028, 0.0, -0.002), M["ara_jaune"], aile, seg=10, anneaux=6)
        o.scale = (0.3, 0.8, 1.0)
    return g


def tourbillon(nom, centre, r, M, parent):
    import atlas_pirate
    u0, v0, u1, v1 = atlas_pirate.uv_cellule("tourbillon")
    g = vide(nom, (centre[0], centre[1], 0.0002), parent)
    bm = bmesh.new()
    n = 48
    c = bm.verts.new((0, 0, 0))
    bord = [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    lay = bm.loops.layers.uv.new("UVMap")
    for k in range(n):
        f = bm.faces.new((c, bord[k], bord[(k + 1) % n]))
        for l in f.loops:
            u = 0.5 + l.vert.co.x / (2 * r)
            v = 0.5 + l.vert.co.y / (2 * r)
            l[lay].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    objet_bm(nom + "_DISQUE", bm, M["art_lumineux"], g)
    tore(nom + "_BAGUE", r + 0.001, 0.0011, (centre[0], centre[1], 0.0006), M["chrome_satin"], parent, seg=48, seg2=6)
    return g


def poteau_secours(nom, pos, M, parent):
    g = vide(nom, pos, parent)
    cylindre(nom + "_FUT", 0.005, 0.03, (0, 0, -0.002), M["chrome_satin"], g, segments=20)
    tore(nom + "_CAOUTCHOUC", 0.0062, 0.0016, (0, 0, 0.014), M["caoutchouc_noir"], g, seg=24, seg2=8)
    sphere(nom + "_TETE", 0.0058, (0, 0, 0.028), M["tombante"], g, seg=16, anneaux=8, demi=True)
    tore(nom + "_BAGUE_SOL", 0.0075, 0.0012, (pos[0], pos[1], 0.0005), M["chrome_satin"], parent, seg=24, seg2=6)
    return g


def pieces_or(nom, centre, M, parent, n=14, graine=3):
    rng = np.random.default_rng(graine)
    bm = bmesh.new()
    for k in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 0.012)
        x, y = centre[0] + r * math.cos(ang), centre[1] + r * math.sin(ang)
        z = 0.0006 + (k % 4) * 0.0012
        mtx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "X")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.004, radius2=0.004, depth=0.0011, matrix=mtx)
    return objet_bm(nom, bm, M["piece"], parent)


def boulets(nom, centre, M, parent, r=0.0065):
    bm = bmesh.new()
    pos = [(-r, -r * 0.6, r), (r, -r * 0.6, r), (0, r * 1.1, r), (0, 0, r * 2.6)]
    for p in pos:
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r, matrix=Matrix.Translation((centre[0] + p[0], centre[1] + p[1], p[2])))
    for f in bm.faces:
        f.smooth = True
    return objet_bm(nom, bm, M["fer_noir"], parent)
