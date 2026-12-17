import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import textures_ascension as ta
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, texte, objet_bm, sauver_image,
                             bm_prisme, bm_boite, forme_batte, lier, plan_uv, contour_epais)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "ascension.glb")
PENTE = gf.PENTE
PAS = 6.25
N_ST = 16
L_TOT = 100.0
W = 0.56
W2 = W / 2
X_DIV = 0.212
Y_PORTE = 0.40
Y_POINTE = -0.50
X_CANAL = 0.030
R = gf.RAYON_BILLE
H_SOL = 0.758
PIVOT = (0.088, 0.175)
SLING = [(-0.160, 0.350), (-0.160, 0.268), (-0.098, 0.240)]
BLOC = [(-X_CANAL, 0.100), (-0.108, 0.165), (-0.106, 0.192), (-X_DIV, 0.236)]
ETAPES = ["LE VILLAGE", "LES MOULINS", "LA FORET", "LES DOUVES", "LES REMPARTS", "LA COUR", "LE DONJON", "LE DRAGON"]
COULEURS_ETAPES = [(0.9, 0.55, 0.15), (0.95, 0.8, 0.2), (0.3, 0.85, 0.3), (0.2, 0.6, 1.0), (0.75, 0.75, 0.85),
                   (1.0, 0.35, 0.2), (0.6, 0.35, 1.0), (1.0, 0.15, 0.1)]
BANNIERES = (4, 8, 12)
Y_TROU = 99.30
EAU = (3.00, 3.24)

OBSTACLES = {
    0: [("bumper", 0.0, 2.4), ("bumper", -0.23, 3.0), ("bumper", 0.23, 3.0)],
    1: [("tonneau", -0.12, 2.6), ("tonneau", 0.0, 3.3), ("tonneau", 0.23, 2.2), ("bumper", -0.23, 4.0), ("bumper", 0.23, 4.0)],
    2: [("moulin", 0.0, 3.0)],
    3: [("bumper", 0.0, 2.2), ("moulin", 0.0, 3.7)],
    4: [("arbres", 1.9, 4)],
    5: [("arbres", 1.7, 4), ("bumper", 0.0, 3.7)],
    6: [("douves", 2)],
    7: [("douves", 3), ("fleau", -1, 4.3)],
    8: [("herse", -1, 3.0), ("herse", 1, 3.0)],
    9: [("fleau", -1, 2.4), ("fleau", 1, 3.6)],
    10: [("bumper", -0.22, 2.3), ("bumper", 0.0, 2.3), ("bumper", 0.22, 2.3), ("bumper", 0.0, 2.9)],
    11: [("fleau", 1, 2.2), ("fleau", -1, 3.3), ("bumper", 0.0, 4.4)],
    12: [("herse", 0, 2.6), ("bumper", -0.23, 3.6), ("bumper", 0.0, 3.6), ("bumper", 0.23, 3.6)],
    13: [("moulin2", -0.215, 2.8), ("moulin2", 0.215, 3.5), ("bumper", 0.0, 4.2)],
    14: [("herse", -1, 2.4), ("herse", 1, 3.4), ("fleau", 1, 4.5)],
    15: [("dragon", 5.05), ("bumper", -0.23, 2.6), ("bumper", 0.23, 2.6)],
}
RUNES = {s: [(-0.12, 1.0), (0.12, 1.0)] for s in range(N_ST)}

MAT_COL = None
M = {}
compteur_bumper = [0]


def yd(s):
    return s * PAS


def monde(x, y, z):
    return gf.ORIGINE_PF + Matrix.Rotation(PENTE, 3, "X") @ Vector((x, y, z))


def miroir(pts):
    return [(-p[0], p[1]) for p in pts]


def decale(pts, dy):
    return [(p[0], p[1] + dy) for p in pts]


def col(nom, pts, parent, z0=-0.005, z1=0.10):
    return prisme(nom, pts, z0, z1, MAT_COL, parent, lisse=None)


def col_plaque(nom, x0, x1, y0, y1, z0, z1, parent, pas=0.5):
    bm = bmesh.new()
    n = max(1, int(math.ceil((y1 - y0) / pas)))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    haut_g = [bm.verts.new((x0, yy, z1)) for yy in ys]
    haut_d = [bm.verts.new((x1, yy, z1)) for yy in ys]
    bas_g = [bm.verts.new((x0, yy, z0)) for yy in ys]
    bas_d = [bm.verts.new((x1, yy, z0)) for yy in ys]
    for k in range(n):
        bm.faces.new((haut_g[k], haut_d[k], haut_d[k + 1], haut_g[k + 1]))
        bm.faces.new((bas_g[k + 1], bas_d[k + 1], bas_d[k], bas_g[k]))
        bm.faces.new((bas_g[k], bas_g[k + 1], haut_g[k + 1], haut_g[k]))
        bm.faces.new((bas_d[k + 1], bas_d[k], haut_d[k], haut_d[k + 1]))
    bm.faces.new((bas_g[0], bas_d[0], haut_d[0], haut_g[0]))
    bm.faces.new((bas_d[-1], bas_g[-1], haut_g[-1], haut_d[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm, MAT_COL, parent)


def bm_ajout_boite(bm, sx, sy, sz, c, rotz=0.0):
    g = bmesh.ops.create_cube(bm, size=1.0)
    rot = Matrix.Rotation(rotz, 3, "Z")
    for v in g["verts"]:
        v.co = rot @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + Vector(c)


def bm_ajout_cylindre(bm, r, h, c, segments=12, r2=None):
    g = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
    for v in g["verts"]:
        v.co += Vector((c[0], c[1], c[2] + h / 2))


def uv_boite(bm, echelle):
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            if ax == 0:
                u, v = co.y, co.z
            elif ax == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            l[uv].uv = (u / echelle, v / echelle)


def objet_uv(nom, bm, m, parent, echelle, loc=None):
    uv_boite(bm, echelle)
    return objet_bm(nom, bm, m, parent, lisse=30, loc=loc)


def materiaux():
    global MAT_COL
    MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.MAT_COL = MAT_COL
    for i, f in enumerate(ta.SOLS):
        M["sol_%d" % i] = mat("sol_etape_%d" % i, rugo=0.5, coat=0.12, image=sauver_image("asc_sol_%d" % i, f()))
    M["pierre"] = mat("pierre_mur", rugo=0.85, image=sauver_image("asc_pierre", ta.mur_pierre()))
    M["herbe"] = mat("herbe", rugo=0.95, image=sauver_image("asc_herbe", ta.herbe()))
    M["tuiles"] = mat("tuiles", rugo=0.7, image=sauver_image("asc_tuiles", ta.tuiles()))
    M["bois"] = mat("bois_planches", rugo=0.7, image=sauver_image("asc_bois", ta.bois()))
    M["paves"] = mat("paves_chemin", rugo=0.8, image=sauver_image("asc_paves", ta.paves()))
    M.update({
        "bloc": mat("pierre_taillee", (0.30, 0.27, 0.23), rugo=0.6),
        "bloc_haut": mat("pierre_claire", (0.52, 0.48, 0.40), rugo=0.5),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.75, 0.75, 0.78), metal=1.0, rugo=0.28),
        "fer": mat("fer_forge", (0.06, 0.06, 0.065), metal=0.8, rugo=0.45),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.022), metal=0.7, rugo=0.42),
        "caoutchouc": mat("caoutchouc_blanc", (0.85, 0.85, 0.82), rugo=0.75),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.85, 0.86), rugo=0.25),
        "batte": mat("batte_ivoire", (0.95, 0.90, 0.78), rugo=0.22),
        "bois_sombre": mat("bois_sombre", (0.09, 0.05, 0.025), rugo=0.6),
        "bois_clair": mat("bois_clair", (0.28, 0.16, 0.07), rugo=0.6),
        "or": mat("dorure", (1.0, 0.72, 0.3), metal=1.0, rugo=0.2, emission=(1.0, 0.6, 0.2), force=0.3),
        "blanc_texte": mat("texte_blanc", (0.95, 0.92, 0.85), rugo=0.3, emission=(1.0, 0.95, 0.85), force=0.5),
        "flamme": mat("flamme", (1.0, 0.55, 0.1), emission=(1.0, 0.45, 0.08), force=6.0),
        "eau": mat("eau_douves", (0.03, 0.12, 0.16), rugo=0.04, emission=(0.02, 0.1, 0.14), force=0.6, coat=1.0),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "bumper_corps": mat("bumper_pierre", (0.45, 0.42, 0.38), rugo=0.5),
        "crepi": mat("crepi_blanc", (0.62, 0.58, 0.50), rugo=0.9),
        "toile_rouge": mat("toile_rouge", (0.55, 0.04, 0.04), rugo=0.8),
        "toile_bleue": mat("toile_bleue", (0.04, 0.10, 0.45), rugo=0.8),
        "toile_or": mat("toile_or", (0.75, 0.55, 0.10), rugo=0.7),
        "feuillage": mat("feuillage", (0.04, 0.12, 0.03), rugo=0.9),
        "feuillage_clair": mat("feuillage_clair", (0.10, 0.22, 0.04), rugo=0.9),
        "tronc": mat("tronc", (0.10, 0.06, 0.03), rugo=0.9),
        "neige": mat("neige", (0.8, 0.82, 0.88), rugo=0.6),
        "roche": mat("roche_montagne", (0.06, 0.07, 0.06), rugo=0.9),
        "dragon": mat("ecailles_dragon", (0.22, 0.02, 0.02), metal=0.3, rugo=0.35),
        "oeil": mat("oeil_dragon", (1.0, 0.8, 0.1), emission=(1.0, 0.7, 0.05), force=5.0),
        "pommeau": mat("pommeau_lanceur", (0.6, 0.05, 0.03), rugo=0.15),
        "ecran": mat("ECRAN_dmd", (0.02, 0.01, 0.0), rugo=0.2, emission=(0.2, 0.08, 0.0), force=1.0),
    })
    for i, c in enumerate(COULEURS_ETAPES):
        M["etape_%d" % i] = mat("blason_%d" % i, c, rugo=0.3, emission=c, force=0.25)
        M["bumper_%d" % i] = mat("bumper_chapeau_%d" % i, c, rugo=0.12, alpha=0.93, emission=c, force=4.0)


def insert(nom, pts, couleur, parent):
    m = mat("insert_" + nom.lower(), couleur, rugo=0.08, emission=couleur, force=4.0)
    return prisme(nom, pts, -0.001, 0.0004, m, parent, lisse=None)


def fleche(x, y, s, rot=0.0):
    pts = [(0, 1.0), (0.75, 0.1), (0.32, 0.1), (0.32, -1.0), (-0.32, -1.0), (-0.32, 0.1), (-0.75, 0.1)]
    c, si = math.cos(rot), math.sin(rot)
    return [(x + s * (px * c - py * si), y + s * (px * si + py * c)) for px, py in pts]


def cercle(x, y, r, n=24):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sol(T, s, y0, y1):
    bm = bmesh.new()
    vs = [bm.verts.new((-W2, y0, 0)), bm.verts.new((W2, y0, 0)), bm.verts.new((W2, y1, 0)), bm.verts.new((-W2, y1, 0))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + W2) / W, l.vert.co.y / W)
    objet_bm("PLATEAU_%d" % s, bm, M["sol_%d" % (s // 2)], T)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, y1 - y0, H_SOL, (0, (y0 + y1) / 2, -H_SOL / 2 - 0.002))
    objet_uv("CAUSSEE_%d" % s, bm, M["pierre"], T, 0.9)
    remparts(T, s, y0, y1)


def remparts(T, s, y0, y1):
    bm = bmesh.new()
    for sg in (-1, 1):
        bm_ajout_boite(bm, 0.05, y1 - y0, 0.075, (sg * (W2 + 0.025), (y0 + y1) / 2, 0.0375))
        n = int((y1 - y0) / 0.15)
        for k in range(n):
            y = y0 + (k + 0.5) * (y1 - y0) / n
            bm_ajout_boite(bm, 0.05, 0.075, 0.035, (sg * (W2 + 0.025), y, 0.0925))
    objet_uv("REMPART_%d" % s, bm, M["pierre"], T, 0.35)
    bm = bmesh.new()
    for sg in (-1, 1):
        bm_ajout_boite(bm, 0.004, y1 - y0, 0.004, (sg * (W2 - 0.002), (y0 + y1) / 2, 0.012))
    objet_bm("RAIL_%d" % s, bm, M["chrome_satin"], T)
    for k, y in enumerate((y0 + 0.9, (y0 + y1) / 2 + 0.6, y1 - 1.0)):
        for sg, cote in ((-1, "G"), (1, "D")):
            torche("TORCHE_%d_%d_%s" % (s, k, cote), sg * (W2 + 0.025), y, T)


def torche(nom, x, y, T):
    cylindre(nom + "_MANCHE", 0.006, 0.07, (x, y, 0.11), M["bois_sombre"], T, segments=8)
    cylindre(nom + "_COUPE", 0.012, 0.018, (x, y, 0.175), M["fer"], T, segments=10, r2=0.016)
    sphere(nom + "_FLAMME", 0.012, (x, y, 0.198), M["flamme"], T, seg=10, anneaux=6, echelle_z=1.8)


def batte(nom, pivot, rot, T):
    bm = bm_prisme(forme_batte(r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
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
    o = objet_bm(nom, bm, [M["batte"], M["caoutchouc_noir"]], T, lisse=35, loc=(pivot[0], pivot[1], 0.0), rot=(0, 0, rot))
    cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), M["or"], o, segments=16)
    return o


def station(s, T):
    y = yd(s)
    e = s // 2
    if s == 0:
        gauche = [(-W2, -0.03), (-X_CANAL, -0.03)] + BLOC + [(-X_DIV, 0.40), (-W2, 0.44)]
        droite = [(X_CANAL, -0.03), (X_DIV, -0.03), (X_DIV, 0.236)] + [(-p[0], p[1]) for p in reversed(BLOC)]
    else:
        gauche = [(-X_CANAL, Y_POINTE)] + BLOC + [(-X_DIV, -0.05)]
        droite = [(-p[0], p[1]) for p in gauche]
    for nom, pts in (("BLOC_G_%d" % s, gauche), ("BLOC_D_%d" % s, droite)):
        pts = decale(pts, y)
        prisme(nom, pts, 0.0, 0.034, M["bloc"], T, biseau=0.002)
        col("COL_" + nom, pts, T)
    for sg, cote in ((-1, "G"), (1, "D")):
        if s == 0 and cote == "G":
            continue
        y_bas = 0.236 if s > 0 or cote == "G" else 0.236
        mur("DIV_%s_%d" % (cote, s), [(sg * (X_DIV - 0.0055), y + y_bas - 0.01), (sg * (X_DIV - 0.0055), y + Y_PORTE)], 0.008, 0.034, M["bloc_haut"], T)
        cylindre("DIV_%s_%d_POTEAU" % (cote, s), 0.004, 0.036, (sg * (X_DIV - 0.004), y + Y_PORTE, 0), M["or"], T, segments=12)
        v = vide("VOLET_%d_%s" % (s, cote), (sg * (X_DIV + W2) / 2, y + Y_PORTE, 0.045), T)
        boite("VOLET_%d_%s_PLAQUE" % (s, cote), W2 - X_DIV - 0.012, 0.002, 0.040, (0, 0, -0.02), M["fer"], v, biseau=0.0005)
        cylindre("VOLET_%d_%s_AXE" % (s, cote), 0.002, W2 - X_DIV, (-(W2 - X_DIV) / 2, 0, 0), M["chrome"], v, segments=8, axe="X")
        insert("INSERT_COULOIR_%d_%s" % (s, cote), fleche(sg * (X_DIV + W2) / 2, y + 0.20 if s > 0 else y + 0.25, 0.018), COULEURS_ETAPES[e], T)
    if s > 0:
        g = vide("GRILLE_%d" % s, (0, y + Y_POINTE, 0), T)
        for k in range(5):
            cylindre("GRILLE_%d_BARREAU_%d" % (s, k), 0.0018, 0.05, (-0.024 + k * 0.012, 0, 0), M["fer"], g, segments=6)
        cylindre("GRILLE_%d_TRAVERSE" % s, 0.0022, 0.064, (-0.032, 0, 0.045), M["fer"], g, segments=6, axe="X")
    for sg, cote in ((-1, "G"), (1, "D")):
        tri = SLING if sg < 0 else miroir(SLING)
        gf.construire_sling("SLING_%s_%d" % (cote, s), decale(tri, y), M["toile_rouge"] if cote == "G" else M["toile_bleue"], T, M)
        batte("BATTE_%s_%d" % (cote, s), (sg * PIVOT[0], y + PIVOT[1]), math.radians(-28) if sg < 0 else math.radians(180 + 28), T)
    texte("NUMERO_%d" % s, "%d" % (s + 1), 0.05, (0, y + 0.55, 0.0003), M["etape_%d" % e], T)
    prisme("BLASON_%d" % s, [(px * 0.05, y + 0.555 + py * 0.05) for px, py in
                              [(-0.8, 0.75), (0.8, 0.75), (0.8, 0.0), (0.45, -0.6), (0.0, -0.95), (-0.45, -0.6), (-0.8, 0.0)]],
           -0.0005, 0.0002, M["bloc_haut"], T, lisse=None)
    if s % 2 == 0:
        texte("NOM_ETAPE_%d" % s, ETAPES[e], 0.035, (0, y + 0.80, 0.0003), M["blanc_texte"], T, espacement=1.1)
    for k, (x, yy) in enumerate(RUNES.get(s, [])):
        vide("RUNE_%d_%d" % (s, k), (x, y + yy, R), T)
        insert("INSERT_RUNE_%d_%d" % (s, k), cercle(x, y + yy, 0.036), (0.3, 0.8, 1.0), T)
        insert("INSERT_RUNEF_%d_%d" % (s, k), fleche(x, y + yy + 0.075, 0.02), (0.3, 0.8, 1.0), T)
    if s in BANNIERES:
        for sg in (-1, 1):
            b = vide("BANNIERE_%d_%s" % (s, "G" if sg < 0 else "D"), (sg * (W2 + 0.03), y + 0.45, 0.10), T)
            cylindre("BANNIERE_%d_%d_MAT" % (s, sg), 0.004, 0.32, (0, 0, 0), M["bois_sombre"], b, segments=8)
            boite("BANNIERE_%d_%d_TOILE" % (s, sg), 0.003, 0.12, 0.16, (0, -sg * 0.0, 0.22), M["etape_%d" % e], b)
        insert("INSERT_BANNIERE_%d" % s, cercle(0, y + 1.0, 0.03, 6), (1.0, 0.85, 0.2), T)
    for o in OBSTACLES.get(s, []):
        obstacle(s, o, T)


def bumper(x, y, m_chapeau, T):
    compteur_bumper[0] += 1
    i = compteur_bumper[0]
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), T)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["noir_mat"], T, segments=24)
    cylindre(nom + "_CORPS", 0.025, 0.032, (x, y, 0.004), M["bumper_corps"], T, segments=10)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.012), M["or"], T, seg=24, seg2=6)
    cylindre(nom + "_CHAPEAU", 0.033, 0.012, (x, y, 0.036), m_chapeau, T, segments=8, r2=0.026)
    sphere(nom + "_POINTE", 0.007, (x, y, 0.050), M["chrome"], T, seg=10, anneaux=6)


def obstacle(s, o, T):
    y = yd(s)
    e = s // 2
    t = o[0]
    if t == "bumper":
        bumper(o[1], y + o[2], M["bumper_%d" % e], T)
    elif t == "tonneau":
        x, yy = o[1], y + o[2]
        cylindre("TONNEAU_%d_%d" % (s, int(o[2] * 100)), 0.024, 0.045, (x, yy, 0), M["bois_clair"], T, segments=16, r2=0.024)
        for z in (0.008, 0.037):
            tore("TONNEAU_%d_%d_CERCLE_%d" % (s, int(o[2] * 100), int(z * 1000)), 0.0245, 0.0018, (x, yy, z), M["fer"], T, seg=16, seg2=4)
        col("COL_TONNEAU_%d_%d" % (s, int(o[2] * 100)), cercle(x, yy, 0.025, 12), T)
    elif t in ("moulin", "moulin2"):
        x, yy = o[1], y + o[2]
        petit = t == "moulin2"
        k = 0 if x <= 0 else 1
        v = vide("MOBILE_MOULIN_%d_%d" % (s, k), (x, yy, 0), T)
        cylindre("MOULIN_%d_%d_MOYEU" % (s, k), 0.020, 0.040, (0, 0, 0.0), M["bois_sombre"], v, segments=12)
        for kk in range(2):
            a = kk * math.pi + (math.pi / 2 if k else 0.0)
            lp = 0.095 if petit else 0.150
            bm = bm_boite(lp, 0.020, 0.028, (lp / 2 + 0.015, 0, 0.016))
            for vv in bm.verts:
                vv.co = Matrix.Rotation(a, 3, "Z") @ vv.co
            objet_uv("MOULIN_%d_%d_PALE_%d" % (s, k, kk), bm, M["bois"], v, 0.1)
        cylindre("MOULIN_%d_%d_CAPOT" % (s, k), 0.022, 0.012, (0, 0, 0.040), M["toile_rouge"], v, segments=12, r2=0.008)
        col("COL_MOULIN_AXE_%d_%d" % (s, k), cercle(x, yy, 0.021, 10), T)
    elif t == "arbres":
        y0, rangs = y + o[1], o[2]
        k = 0
        for r in range(rangs):
            dx = 0.012 if r % 2 == 0 else -0.012
            xs = [-0.232, -0.035 + dx, 0.035 + dx, 0.232] if r % 2 == 0 else [-0.225, 0.0 + dx, 0.225]
            for x in xs:
                yy = y0 + r * 0.22
                nom = "ARBRE_%d_%d" % (s, k)
                cylindre(nom + "_TRONC", 0.011, 0.04, (x, yy, 0), M["tronc"], T, segments=8)
                cylindre(nom + "_CIME", 0.030, 0.06, (x, yy, 0.03), M["feuillage" if k % 2 else "feuillage_clair"], T, segments=7, r2=0.0)
                col("COL_" + nom, cercle(x, yy, 0.012, 8), T)
                k += 1
    elif t == "douves":
        y0, y1 = y + EAU[0], y + EAU[1]
        prisme("EAU_%d" % s, [(-W2, y0), (W2, y0), (W2, y1), (-W2, y1)], -0.0004, 0.0006, M["eau"], T, lisse=None)
        for yy in (y0 - 0.006, y1 + 0.006):
            prisme("DOUVE_BORD_%d_%d" % (s, int(yy * 100)), [(-W2, yy - 0.006), (W2, yy - 0.006), (W2, yy + 0.006), (-W2, yy + 0.006)], 0.0, 0.0015, M["bloc_haut"], T, lisse=None)
        ponts = [(-0.12, 0.13), (0.12, 0.13)]
        for k, (x, lw) in enumerate(ponts):
            v = vide("MOBILE_PONT_%d_%d" % (s, k), (x, y1, 0.0), T)
            bm = bm_boite(lw, y1 - y0 + 0.012, 0.004, (0, -(y1 - y0) / 2, -0.0015))
            objet_uv("PONT_%d_%d_PLANCHER" % (s, k), bm, M["bois"], v, 0.06)
            for sg in (-1, 1):
                cylindre("PONT_%d_%d_CHAINE_%d" % (s, k, sg), 0.0015, 0.09, (sg * lw / 2, 0.0, 0.0), M["fer"], v, segments=6)
                boite("PONT_%d_%d_TOUR_%d" % (s, k, sg), 0.012, 0.012, 0.12, (x + sg * (lw / 2 + 0.008), y1 + 0.012, 0.06), M["bloc_haut"], T)
                col("COL_PONT_TOUR_%d_%d_%d" % (s, k, sg), [(x + sg * (lw / 2 + 0.008) - 0.007, y1 + 0.005), (x + sg * (lw / 2 + 0.008) + 0.007, y1 + 0.005),
                                                          (x + sg * (lw / 2 + 0.008) + 0.007, y1 + 0.019), (x + sg * (lw / 2 + 0.008) - 0.007, y1 + 0.019)], T)
    elif t == "herse":
        cote, yy = o[1], y + o[2]
        if cote == 0:
            x0, x1 = -W2, W2
        elif cote < 0:
            x0, x1 = -W2, 0.0
        else:
            x0, x1 = 0.0, W2
        k = 0 if cote <= 0 else 1
        v = vide("MOBILE_HERSE_%d_%d" % (s, k), ((x0 + x1) / 2, yy, 0.0), T)
        lw = x1 - x0 - 0.004
        bm = bmesh.new()
        n = int(lw / 0.022)
        for i in range(n + 1):
            bm_ajout_boite(bm, 0.004, 0.004, 0.068, (-lw / 2 + i * lw / n, 0, -0.001))
            bm_ajout_boite(bm, 0.0035, 0.0035, 0.004, (-lw / 2 + i * lw / n, 0, -0.037))
        for z in (-0.02, 0.0, 0.02):
            bm_ajout_boite(bm, lw, 0.005, 0.004, (0, 0, z))
        objet_bm("HERSE_%d_%d_GRILLE" % (s, k), bm, M["fer"], v)
        bm = bmesh.new()
        bm_ajout_boite(bm, x1 - x0, 0.05, 0.04, ((x0 + x1) / 2, yy, 0.125))
        objet_uv("HERSE_%d_%d_LINTEAU" % (s, k), bm, M["pierre"], T, 0.2)
    elif t == "fleau":
        sg, yy = o[1], y + o[2]
        k = 0 if sg < 0 else 1
        v = vide("MOBILE_FLEAU_%d_%d" % (s, k), (sg * (W2 - 0.02), yy, 0.0), T, )
        cylindre("FLEAU_%d_%d_PIVOT" % (s, k), 0.016, 0.05, (0, 0, 0), M["fer"], v, segments=12)
        bm = bm_boite(0.15, 0.016, 0.02, (-sg * 0.085, 0, 0.014))
        objet_uv("FLEAU_%d_%d_BRAS" % (s, k), bm, M["bois_sombre"], v, 0.05)
        sphere("FLEAU_%d_%d_MASSE" % (s, k), 0.022, (-sg * 0.165, 0, 0.022), M["fer"], v, seg=12, anneaux=8)
        for a in range(6):
            ang = a * math.pi / 3
            cylindre("FLEAU_%d_%d_PIC_%d" % (s, k, a), 0.004, 0.012, (-sg * 0.165 + 0.02 * math.cos(ang), 0.02 * math.sin(ang), 0.016), M["chrome"], v, segments=6, r2=0.0)
        col("COL_FLEAU_PIVOT_%d_%d" % (s, k), cercle(sg * (W2 - 0.02), yy, 0.017, 10), T)
    elif t == "chicane":
        y0 = y + o[1]
        murs = [[(-W2, y0), (-0.06, y0 + 0.22)], [(W2, y0 + 0.55), (0.06, y0 + 0.77)], [(-W2, y0 + 1.1), (-0.06, y0 + 1.32)]]
        for k, pts in enumerate(murs):
            mur("CHICANE_%d_%d" % (s, k), pts, 0.012, 0.034, M["bloc_haut"], T)
            cylindre("CHICANE_%d_%d_BOUT" % (s, k), 0.008, 0.036, (pts[1][0], pts[1][1], 0), M["or"], T, segments=12)
    elif t == "dragon":
        yy = y + o[1]
        v = vide("MOBILE_DRAGON", (0.0, yy, 0.0), T)
        bm = bm_boite(0.11, 0.06, 0.045, (0, 0, 0.0225), biseau=0.008)
        objet_bm("DRAGON_TETE", bm, M["dragon"], v, lisse=40)
        bm = bm_boite(0.07, 0.045, 0.02, (0, -0.045, 0.012), biseau=0.006)
        objet_bm("DRAGON_MACHOIRE", bm, M["dragon"], v, lisse=40)
        for sg in (-1, 1):
            cylindre("DRAGON_CORNE_%d" % sg, 0.008, 0.05, (sg * 0.04, 0.02, 0.04), M["bloc_haut"], v, segments=8, r2=0.0)
            sphere("DRAGON_OEIL_%d" % sg, 0.008, (sg * 0.03, -0.028, 0.035), M["oeil"], v, seg=10, anneaux=6)
            cylindre("DRAGON_DENT_%d" % sg, 0.004, 0.012, (sg * 0.02, -0.065, 0.004), M["plastique_blanc"], v, segments=6, r2=0.0)


def sommet(T):
    yh = L_TOT
    col("COL_BORDS_HAUT", [(-W2 - 0.03, yh), (W2 + 0.03, yh), (W2 + 0.03, yh + 0.03), (-W2 - 0.03, yh + 0.03)], T, -0.005, 0.12)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, 0.05, 0.075, (0, yh + 0.025, 0.0375))
    for k in range(5):
        bm_ajout_boite(bm, 0.07, 0.05, 0.035, (-0.26 + k * 0.13, yh + 0.025, 0.0925))
    objet_uv("REMPART_HAUT", bm, M["pierre"], T, 0.35)
    vide("TROU_1", (0, Y_TROU, 0), T)
    vide("TROU_1_DIR", (0, Y_TROU - 0.05, 0), T)
    cylindre("TROU_1_FOND", 0.022, 0.0006, (0, Y_TROU, -0.0001), M["trou"], T, segments=40)
    tore("TROU_1_BAGUE", 0.023, 0.002, (0, Y_TROU, 0.0008), M["or"], T)
    arc = [(0.055 * math.cos(a), Y_TROU + 0.055 * math.sin(a)) for a in [math.radians(d) for d in range(-35, 216, 10)]]
    mur("FER_CHEVAL", arc, 0.008, 0.034, M["or"], T)
    insert("INSERT_COURONNE", [(-0.05, Y_TROU - 0.13), (-0.05, Y_TROU - 0.09), (-0.025, Y_TROU - 0.11), (0.0, Y_TROU - 0.085),
                               (0.025, Y_TROU - 0.11), (0.05, Y_TROU - 0.09), (0.05, Y_TROU - 0.13)], (1.0, 0.8, 0.15), T)
    texte("TEXTE_TRONE", "LE TRONE", 0.028, (0, Y_TROU - 0.20, 0.0003), M["or"], T, espacement=1.15)
    v = vide("TRONE", (0, yh + 0.08, 0.0), T)
    boite("TRONE_ASSISE", 0.16, 0.10, 0.06, (0, 0, 0.03), M["toile_rouge"], v, biseau=0.006)
    boite("TRONE_DOSSIER", 0.18, 0.025, 0.24, (0, 0.05, 0.12), M["or"], v, biseau=0.006)
    for sg in (-1, 1):
        cylindre("TRONE_POMMEAU_%d" % sg, 0.012, 0.03, (sg * 0.09, 0.05, 0.24), M["or"], v, segments=10, r2=0.0)


def depart(T):
    x_l = (X_DIV + 0.004 + W2) / 2
    gf.X_LANCEUR = X_DIV + 0.004
    gf.W_PF = W
    vide("REPERE_LANCEUR", (X_DIV + 0.004, 0, 0), T)
    col("COL_FOND", [(-W2, -0.06), (W2, -0.06), (W2, -0.03), (-W2, -0.03)], T, -0.005, 0.12)
    col("COL_BUTEE", [(X_DIV + 0.004, 0.080), (W2, 0.080), (W2, 0.095), (X_DIV + 0.004, 0.095)], T, -0.005, 0.05)
    vide("DEPART_BILLE", (x_l + 0.002, 0.095 + R + 0.002, R + 0.001), T)
    gf.construire_lanceur(T, M)
    bm = bmesh.new()
    bm_ajout_boite(bm, W + 0.10, 0.06, H_SOL, (0, -0.06, -H_SOL / 2 - 0.002))
    objet_uv("CAUSSEE_FACE", bm, M["pierre"], T, 0.9)
    texte("TEXTE_TITRE", "LA CITADELLE", 0.032, (-0.02, 0.0, 0.0003), M["or"], T, espacement=1.15)
    texte("TEXTE_SOUS_TITRE", "100 M JUSQU'AU TRONE", 0.012, (-0.02, 0.040, 0.0003), M["blanc_texte"], T)


def suiveur(racine):
    s = vide("SUIVEUR", (0, 0, 0), racine)
    c = Vector((-0.60, -0.50, 1.32))
    p = vide("PANNEAU", tuple(c), s)
    p.rotation_euler = (math.radians(78), 0, math.radians(-38))
    ew, eh = 0.36, 0.09
    boite("PANNEAU_CADRE", ew + 0.05, 0.03, eh + 0.05, (0, 0.016, 0), M["bois_sombre"], p, biseau=0.006)
    bm = bmesh.new()
    vs = [bm.verts.new((-ew / 2, 0, -eh / 2)), bm.verts.new((ew / 2, 0, -eh / 2)), bm.verts.new((ew / 2, 0, eh / 2)), bm.verts.new((-ew / 2, 0, eh / 2))]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[uv].uv = ((l.vert.co.x + ew / 2) / ew, (l.vert.co.z + eh / 2) / eh)
    objet_bm("ECRAN", bm, M["ecran"], p)
    for sg in (-1, 1):
        sphere("PANNEAU_RIVET_%d" % sg, 0.008, (sg * (ew / 2 + 0.012), -0.002, eh / 2 + 0.012), M["or"], p, seg=8, anneaux=6)
    boite("PANNEAU_FANION", ew * 0.8, 0.004, 0.035, (0, 0.0, eh / 2 + 0.045), M["toile_rouge"], p)
    texte("PANNEAU_TITRE", "LA CITADELLE", 0.022, (0, -0.003, eh / 2 + 0.045), M["or"], p, rot=(math.radians(90), 0, 0))
    cylindre("PANNEAU_POTEAU", 0.018, 1.30, (c.x + 0.03, c.y + 0.03, c.z - 1.32), M["bois_sombre"], s, segments=10)
    cylindre("PANNEAU_TORCHE", 0.010, 0.06, (c.x + 0.03, c.y + 0.03, c.z + 0.11), M["fer"], s, segments=8, r2=0.016)
    sphere("PANNEAU_FLAMME", 0.014, (c.x + 0.03, c.y + 0.03, c.z + 0.18), M["flamme"], s, seg=10, anneaux=6, echelle_z=1.8)


def construire(decor=True):
    gf.remise_a_zero()
    gf.MATS.clear()
    materiaux()
    racine = vide("ASCENSION")
    P = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
    P.rotation_euler = (PENTE, 0, 0)
    vide("REPERE_BAS", (0, 0, 0), P)
    vide("REPERE_HAUT", (0, L_TOT, 0), P)
    vide("REPERE_DROITE", (W2, 0, 0), P)
    y0, y1 = -0.06, L_TOT + 0.02
    col_plaque("COL_PLATEAU", -W2 - 0.02, W2 + 0.02, y0, y1, -0.03, 0.0, P)
    col_plaque("COL_VITRE", -W2 - 0.02, W2 + 0.02, y0, y1, 0.103, 0.125, P)
    col_plaque("COL_BORDS_G", -W2 - 0.03, -W2, y0, y1, -0.005, 0.12, P)
    col_plaque("COL_BORDS_D", W2, W2 + 0.03, y0, y1, -0.005, 0.12, P)
    for s in range(N_ST):
        T = vide("TRONCON_%d" % s, (0, 0, 0), P)
        y0 = yd(s) + Y_POINTE if s > 0 else -0.03
        y1 = yd(s + 1) + Y_POINTE if s < N_ST - 1 else L_TOT
        vide("STATION_%d" % s, (0, yd(s), 0), T)
        sol(T, s, y0, y1)
        station(s, T)
        if s == 0:
            depart(T)
        if s == N_ST - 1:
            sommet(T)
    suiveur(racine)
    if decor:
        import decor_ascension
        decor_ascension.construire(racine, M, sys.modules[__name__])
    fusionner()
    return racine


def joindre(objs, nom):
    if not objs:
        return None
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    objs[0].name = nom
    return objs[0]


def fusionner():
    for T in [o for o in bpy.data.objects if o.name.startswith("TRONCON_")]:
        fixes, murs, blocs = [], [], []
        for o in list(T.children):
            if o.type != "MESH" or o.children:
                continue
            n = o.name
            if n.startswith("COL_"):
                if n.startswith("COL_SLING"):
                    continue
                (blocs if n.startswith("COL_BLOC") else murs).append(o)
            elif n.startswith(("BATTE_", "INSERT_", "ECRAN")) or n.endswith("_CHAPEAU"):
                continue
            else:
                fixes.append(o)
        joindre(fixes, "STATIQUE_" + T.name[8:])
        joindre(murs, "COL_MURS_" + T.name[8:])
        joindre(blocs, "COL_BLOC_" + T.name[8:])


def exporter(chemin=SORTIE_GLB):
    gf.exporter(chemin)


if __name__ == "__main__":
    sans_decor = "--sans-decor" in sys.argv
    construire(decor=not sans_decor)
    exporter()
    print("Export termine :", SORTIE_GLB)
