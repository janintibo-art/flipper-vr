import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter, ImageChops

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import police_dmd
import decor_pirate as dp
import decor_cyber as dc
import atlas_cyber
import cyber_riche
from generer_flipper import (mat, vide, boite, prisme, mur, cylindre, tore, sphere, texte, plan_uv, objet_bm,
                             bm_prisme, bm_boite, courbe, convertir, fbm, sauver_image, Toile,
                             forme_fleche, forme_cercle, arche_points, construire_sling, construire_lanceur,
                             construire_rampe, construire_trou, poteau, forme_batte, profil_courbe)

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "cyber.glb")
TITRE_1 = "NEON"
TITRE_2 = "CIRCUIT"
ID = "cyber"
SALLE = "generer_salle_neon"
RICHE = False

W_PF = 0.600
L_PF = 1.150
CX = -0.009
X_LANCEUR = 0.2645
RAYON_BILLE = gf.RAYON_BILLE
MUR_H = gf.MUR_H


def miroir(p):
    return (2 * CX - p[0], p[1])


GUIDE_G = [(-0.235, 0.385), (-0.235, 0.245), (-0.113, 0.191)]
GUIDE_D = [miroir(p) for p in GUIDE_G]
SLING_G = [(-0.189, 0.365), (-0.189, 0.296), (-0.121, 0.240)]
SLING_D = [miroir(p) for p in SLING_G]
PIVOT_G = (CX - 0.088, 0.175)
PIVOT_D = miroir(PIVOT_G)
PIVOT_GH = (-0.236, 0.630)
PIVOT_DH = (0.180, 0.630)
OUTLANE_G = [(-0.282, -0.005), (-0.282, 0.40), (-0.300, 0.455)]
ORBITE_G = [(-0.235, 0.875), (-0.249, 0.83), (-0.255, 0.77), (-0.255, 0.64)]
SORTIE_G = [(-0.300, 0.625), (-0.284, 0.560), (-0.252, 0.528), (-0.215, 0.516)]
ORBITE_D = [(0.186, 0.875), (0.199, 0.835), (0.205, 0.78), (0.205, 0.64)]
SORTIE_D = [(X_LANCEUR, 0.625), (0.248, 0.560), (0.216, 0.528), (0.180, 0.516)]
HAUT_LANCEUR = 0.86
KICKBACK_X = -0.259
REINJECTION_X = 0.2405
SPINNER = (-0.2755, 0.745)
TROU_TERMINAL = (0.145, 0.700, (-0.55, -0.83))
TROU_PORT = (-0.175, 0.450, (0.55, -0.83))
NOYAU = (-0.030, 0.480)
R_NOYAU = 0.030
TOMBANTES_X = [-0.070, -0.046, -0.022, 0.002]
TOMBANTES_BORDS = [-0.084, 0.015]
TOMBANTES_Y = 0.615
CIBLES_X = [-0.118, -0.095, -0.072]
CIBLES_Y = 0.760
BUMPERS = [(-0.105, 0.925), (-0.020, 0.945), (-0.065, 0.870), (0.025, 0.885)]
COULOIRS_X = [-0.105, -0.060, -0.015]
SEPARATEURS_X = [-0.1275, -0.0825, -0.0375, 0.0075]
TETE_IA = (0.036, 0.826)
SLOTS = [(-0.062, 0.810, 0.057), (-0.090, 0.813, 0.057), (-0.118, 0.816, 0.057)]
RAMPE_G_PTS = [(-0.125, 0.500, 0.0), (-0.150, 0.620, 0.028), (-0.165, 0.740, 0.050), (-0.180, 0.850, 0.064),
               (-0.200, 0.930, 0.070), (-0.235, 0.965, 0.071), (-0.262, 0.930, 0.071)]
FIL_G_PTS = [(-0.262, 0.930, 0.071), (-0.274, 0.780, 0.062), (-0.268, 0.640, 0.054), (-0.250, 0.540, 0.042),
             (-0.230, 0.460, 0.024), (-0.221, 0.410, 0.010)]
RAMPE_D_PTS = [(0.075, 0.530, 0.0), (0.078, 0.640, 0.025), (0.085, 0.780, 0.052), (0.100, 0.900, 0.065),
               (0.140, 0.960, 0.069), (0.180, 0.930, 0.068), (0.200, 0.840, 0.064)]
FIL_D_PTS = [(0.200, 0.840, 0.064), (0.228, 0.720, 0.058), (0.232, 0.600, 0.050), (0.222, 0.500, 0.038),
             (0.205, 0.440, 0.020), (0.199, 0.400, 0.008)]
RAMPE_C_PTS = [(-0.030, 0.645, 0.0), (-0.030, 0.700, 0.014), (-0.030, 0.755, 0.030), (-0.030, 0.800, 0.042)]
FLASHERS = [(-0.178, 1.028), (0.060, 1.035)]

TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.02),
    "rampe_cyan": ((0.55, 0.95, 1.0), 0.07),
    "rampe_magenta": ((1.0, 0.6, 0.95), 0.07),
    "tube_verre": ((0.85, 0.95, 1.0), 0.08),
}

CYAN = (0.05, 0.9, 1.0)
MAGENTA = (1.0, 0.1, 0.75)
JAUNE = (1.0, 0.85, 0.1)
VIOLET = (0.55, 0.25, 1.0)
VERT = (0.2, 1.0, 0.45)
ROUGE = (1.0, 0.1, 0.08)
ORANGE = (1.0, 0.45, 0.05)


def lettres_hacker():
    pts = []
    for k in range(6):
        a = math.radians(203 + k * 26.8)
        pts.append((NOYAU[0] + 0.078 * math.cos(a), NOYAU[1] + 0.070 * math.sin(a)))
    return pts


def angle_vers(x, y, cx, cy):
    return -math.atan2(cx - x, cy - y)


INSERTS = [
    ("INSERT_RAMPEG_1", "fleche", -0.090, 0.335, 0.015, 0.20, CYAN),
    ("INSERT_RAMPEG_2", "fleche", -0.097, 0.370, 0.015, 0.20, CYAN),
    ("INSERT_RAMPEG_3", "fleche", -0.104, 0.405, 0.015, 0.20, CYAN),
    ("INSERT_RAMPED_1", "fleche", 0.068, 0.355, 0.015, -0.04, MAGENTA),
    ("INSERT_RAMPED_2", "fleche", 0.070, 0.390, 0.015, -0.04, MAGENTA),
    ("INSERT_RAMPED_3", "fleche", 0.072, 0.425, 0.015, -0.04, MAGENTA),
    ("INSERT_ORBITE_G", "fleche", -0.2765, 0.690, 0.016, 0.0, JAUNE),
    ("INSERT_ORBITE_D", "fleche", 0.2350, 0.690, 0.016, 0.0, JAUNE),
    ("INSERT_TERMINAL", "fleche", 0.122, 0.640, 0.014, angle_vers(0.122, 0.640, 0.145, 0.700), VERT),
    ("INSERT_PORT", "cercle", -0.150, 0.405, 0.0065, 0.0, VERT),
    ("INSERT_LOCK_1", "cercle", -0.055, 0.556, 0.0055, 0.0, MAGENTA),
    ("INSERT_LOCK_2", "cercle", -0.030, 0.556, 0.0055, 0.0, MAGENTA),
    ("INSERT_LOCK_3", "cercle", -0.005, 0.556, 0.0055, 0.0, MAGENTA),
    ("INSERT_KICKBACK", "cercle", KICKBACK_X, 0.215, 0.0085, 0.0, ORANGE),
    ("INSERT_REINJECTION", "cercle", REINJECTION_X, 0.215, 0.0085, 0.0, CYAN),
    ("INSERT_BONUS_2", "cercle", CX - 0.030, 0.280, 0.0068, 0.0, VIOLET),
    ("INSERT_BONUS_3", "cercle", CX - 0.010, 0.302, 0.0068, 0.0, VIOLET),
    ("INSERT_BONUS_4", "cercle", CX + 0.010, 0.302, 0.0068, 0.0, VIOLET),
    ("INSERT_BONUS_5", "cercle", CX + 0.030, 0.280, 0.0068, 0.0, VIOLET),
    ("INSERT_EXTRA", "cercle", CX, 0.345, 0.0100, 0.0, (1.0, 0.2, 0.5)),
    ("INSERT_TIR", "cercle", CX, 0.228, 0.0100, 0.0, ROUGE),
    ("INSERT_COULOIR_1", "cercle", COULOIRS_X[0], 1.010, 0.0060, 0.0, CYAN),
    ("INSERT_COULOIR_2", "cercle", COULOIRS_X[1], 1.010, 0.0060, 0.0, CYAN),
    ("INSERT_COULOIR_3", "cercle", COULOIRS_X[2], 1.010, 0.0060, 0.0, CYAN),
] + [("INSERT_TOMBANTE_%d" % (k + 1), "cercle", x, 0.592, 0.0045, 0.0, ROUGE) for k, x in enumerate(TOMBANTES_X)] \
  + [("INSERT_CIBLE_%d" % (k + 1), "cercle", x, 0.736, 0.0048, 0.0, JAUNE) for k, x in enumerate(CIBLES_X)] \
  + [("INSERT_HACKER_%d" % (k + 1), "cercle", x, y, 0.0090, 0.0, VERT) for k, (x, y) in enumerate(lettres_hacker())]

LUMIERES = [
    ("LUMIERE_SLING_G_FF30C0", CX - 0.15, 0.300, (1.0, 0.25, 0.8)),
    ("LUMIERE_SLING_D_20E0FF", CX + 0.15, 0.300, (0.15, 0.85, 1.0)),
    ("LUMIERE_BUMPERS_9040FF", -0.045, 0.905, (0.6, 0.3, 1.0)),
    ("LUMIERE_COULOIRS_20E0FF", -0.060, 1.050, (0.2, 0.9, 1.0)),
    ("LUMIERE_NOYAU_FF30C0", NOYAU[0], NOYAU[1], (1.0, 0.2, 0.8)),
    ("LUMIERE_TERMINAL_30FF70", 0.150, 0.720, (0.2, 1.0, 0.45)),
    ("LUMIERE_CHAMBRE_FF30C0", -0.060, 0.700, (1.0, 0.25, 0.8)),
    ("LUMIERE_BAS_FFC080", CX, 0.210, (1.0, 0.78, 0.55)),
    ("LUMIERE_ORBITE_G_FFD020", -0.275, 0.700, (1.0, 0.82, 0.2)),
    ("LUMIERE_ORBITE_D_FFD020", 0.235, 0.700, (1.0, 0.82, 0.2)),
]
BILLES_RENDU = [(PIVOT_G[0] + 0.05, 0.215), (0.02, 0.62), (-0.18, 0.55)]


def dimensionner():
    gf.dimensions(W_PF, L_PF, -0.700, 0.720, 0.660, 0.478, CX, X_LANCEUR)
    gf.PIVOT_G = PIVOT_G
    gf.PIVOT_D = PIVOT_D


def _pil_vers_float(img):
    return np.asarray(img.convert("RGB")).astype(np.float32) / 255.0


def texture_plateau():
    W = 2048
    H = int(W * L_PF / W_PF)
    img = np.zeros((H, W, 3), dtype=np.float32)
    t = Toile(img, -W_PF / 2, W_PF / 2, 0.0, L_PF)
    n1 = fbm(H, W, 500, 301)
    n2 = fbm(H, W, 90, 307)
    yy = np.linspace(L_PF, 0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, W, dtype=np.float32)[None, :]
    img[:] = np.array((0.012, 0.012, 0.028), np.float32)
    img += (np.array((0.05, 0.015, 0.06), np.float32) * np.clip(n1 * 1.6 - 0.5, 0, 1)[..., None])
    img += (np.array((0.0, 0.03, 0.05), np.float32) * np.clip(n2 * 1.4 - 0.5, 0, 1)[..., None])
    hx = (xx / 0.028)
    hy = (yy / 0.0242)
    decal = (np.floor(hy) % 2) * 0.5
    fx = np.abs(((hx + decal) % 1.0) - 0.5)
    fy = np.abs((hy % 1.0) - 0.5)
    hexa = ((fx > 0.46) | (fy > 0.45)).astype(np.float32)
    zone = np.clip((yy - 0.45) * 3.0, 0, 1) * np.clip((1.05 - yy) * 4, 0, 1)
    img += np.array((0.08, 0.02, 0.12), np.float32) * (hexa * zone * 0.6)[..., None]
    horizon = 0.44
    sol = np.clip((horizon - yy) * 60.0, 0, 1) * (yy > 0.10)
    prof = np.clip((horizon - yy) / 0.3, 0.02, 1.0)
    lignes_h = (np.abs(((1.0 / prof) * 0.6) % 1.0 - 0.5) > 0.47).astype(np.float32)
    lignes_v = (np.abs((((xx - CX) / prof) / 0.05) % 1.0 - 0.5) > 0.46).astype(np.float32)
    grille = np.maximum(lignes_h, lignes_v) * sol * (0.25 + 0.75 * prof)
    img += np.array((0.65, 0.05, 0.55), np.float32) * (grille * 0.55)[..., None]
    img += np.array((0.25, 0.02, 0.2), np.float32) * (np.exp(-((yy - horizon) ** 2) / 0.0006) * 0.8)[..., None]
    t.img = img
    rng = np.random.default_rng(17)
    for k in range(70):
        x = rng.uniform(-0.27, 0.24)
        y = rng.uniform(0.42, 1.02)
        pts = [(x, y)]
        for j in range(4):
            if j % 2 == 0:
                x += rng.choice([-1, 1]) * rng.uniform(0.01, 0.06)
            else:
                y += rng.choice([-1, 1]) * rng.uniform(0.01, 0.05)
            pts.append((x, y))
        c = (0.0, 0.45, 0.55) if k % 3 else (0.5, 0.05, 0.45)
        t.polyligne(pts, 0.0012, c, 0.7)
        t.disque(pts[-1][0], pts[-1][1], 0.0022, c, alpha=0.9)
        t.disque(pts[0][0], pts[0][1], 0.0016, c, alpha=0.9)
    ciel = Image.new("RGB", (W, int(H * 0.2)), (0, 0, 0))
    d = ImageDraw.Draw(ciel)
    hc = ciel.size[1]
    for y in range(hc):
        f = y / hc
        d.line([(0, y), (W, y)], fill=(int(20 + 120 * f), int(5 + 15 * f), int(40 + 50 * f)))
    d.ellipse([W * 0.38, hc * 0.25, W * 0.62, hc * 1.05], fill=(255, 120, 70))
    for k in range(7):
        y = hc * 0.55 + k * hc * 0.06
        d.rectangle([0, y, W, y + 3 + k * 2], fill=(int(20 + 120 * y / hc), 8, int(40 + 50 * y / hc)))
    atlas_cyber._immeubles(d, W, hc, 51, (30, 8, 50), [(150, 60, 120), (50, 120, 160)], 0.12 * W / hc, 1.6, 0.25)
    atlas_cyber._immeubles(d, W, hc + 6, 53, (8, 4, 16), [(40, 230, 255), (255, 40, 190), (255, 220, 40)], 0.18 * W / hc, 1.8, 0.3)
    arr = _pil_vers_float(ciel)
    y0 = 0
    bande = img[y0:y0 + hc]
    masque = np.clip((np.linspace(1, 0, hc, dtype=np.float32) - 0.05) * 3.0, 0, 1)[:, None, None]
    img[y0:y0 + hc] = bande * (1 - masque) + arr * masque
    t.img = img
    cx, cy = NOYAU
    for k, (r, c) in enumerate(((0.045, MAGENTA), (0.052, CYAN), (0.105, VIOLET))):
        t.anneau(cx, cy, r, 0.0016, tuple(v * 0.6 for v in c), 0.8)
    for k in range(24):
        a = 2 * math.pi * k / 24
        t.segment((cx + 0.056 * math.cos(a), cy + 0.056 * math.sin(a)), (cx + (0.066 if k % 2 else 0.062) * math.cos(a), cy + (0.066 if k % 2 else 0.062) * math.sin(a)), 0.0014, (0.2, 0.7, 0.8), 0.7)
    t.lueur(cx, cy, 0.09, (0.25, 0.02, 0.2), 0.8)
    t.polygone([(-0.089, 0.603), (0.017, 0.603), (0.017, 0.628), (-0.089, 0.628)], (0.15, 0.0, 0.02), 0.9)
    for k in range(11):
        x = -0.089 + k * 0.01
        t.segment((x, 0.603), (x + 0.01, 0.628), 0.003, (0.6, 0.05, 0.05), 0.6)
    t.polyligne([(-0.089, 0.603), (0.017, 0.603), (0.017, 0.628), (-0.089, 0.628)], 0.0015, ROUGE, 0.9, ferme=True)
    t.polygone([(X_LANCEUR, 0.0), (W_PF / 2, 0.0), (W_PF / 2, HAUT_LANCEUR), (X_LANCEUR, HAUT_LANCEUR)], (0.03, 0.025, 0.0), 0.95)
    for k in range(48):
        y = 0.01 + k * 0.018
        t.polygone([(X_LANCEUR, y), (X_LANCEUR + 0.010, y), (W_PF / 2, y + 0.024), (W_PF / 2 - 0.010, y + 0.024)], (0.85, 0.65, 0.02), 0.85)
    for pts, c in ((GUIDE_G, CYAN), (GUIDE_D, MAGENTA)):
        dec = [(p[0] + (0.012 if pts is GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        t.polyligne(dec, 0.0018, c, 0.9)
        t.polyligne(dec, 0.006, tuple(v * 0.25 for v in c), 0.5)
    for s, c in ((SLING_G, MAGENTA), (SLING_D, CYAN)):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        t.polygone(grand, (0.02, 0.0, 0.04), 0.85)
        t.polyligne(grand, 0.002, c, 0.9, ferme=True)
    if RICHE:
        cyber_riche.peindre(t)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        if forme == "fleche":
            pts = forme_fleche(x, y, s * 1.35, rot)
            t.polygone(pts, (0.0, 0.0, 0.0), 0.9)
            t.polyligne(pts, 0.0016, tuple(v * 0.8 for v in coul), 0.95, ferme=True)
        else:
            t.disque(x, y, s * 1.6, (0.0, 0.0, 0.0), alpha=0.9)
            t.anneau(x, y, s * 1.6, 0.0016, tuple(v * 0.8 for v in coul), 0.95)
        t.lueur(x, y, s * 4.5, tuple(c * 0.45 for c in coul), 0.35)
    for bx, by in BUMPERS:
        t.disque(bx, by, 0.044, (0.03, 0.0, 0.06), alpha=0.7)
        t.anneau(bx, by, 0.044, 0.0014, VIOLET, 0.8)
    t.polyligne(arche_points(72, 0.02), 0.0018, (0.6, 0.1, 0.8), 0.6)
    for x in SEPARATEURS_X:
        t.segment((x, 1.025), (x, 1.085), 0.004, (0.0, 0.0, 0.0), 0.6)
    for x, c in ((KICKBACK_X, ORANGE), (REINJECTION_X, CYAN)):
        t.polyligne([(x - 0.018, 0.06), (x + 0.018, 0.06), (x + 0.018, 0.24), (x - 0.018, 0.24)], 0.0014, c, 0.6, ferme=True)
    grain = (fbm(H, W, 6, 399, 2) - 0.5) * 0.02
    img += grain[..., None]
    bord = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    img *= (0.55 + 0.45 * np.clip(bord / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_cyber", img)


def _neon_pil(img, dessin, rayon=8, force=1.8):
    calque = Image.new("RGB", img.size, (0, 0, 0))
    dessin(ImageDraw.Draw(calque))
    flou = calque.filter(ImageFilter.GaussianBlur(rayon))
    flou = Image.eval(flou, lambda v: min(255, int(v * force)))
    return ImageChops.add(ImageChops.add(img, flou), calque)


def _ville_pil(W, H, graine, horizon, pluie=True, soleil=True):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(H):
        f = y / H
        d.line([(0, y), (W, y)], fill=(int(10 + 110 * f ** 1.5), int(4 + 14 * f), int(30 + 60 * f)))
    if soleil:
        r = H * 0.22
        cx, cy = W * 0.5, H * horizon - r * 0.2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 110, 70))
        for k in range(8):
            y = cy + k * r * 0.13
            d.rectangle([cx - r, y, cx + r, y + 2 + k * 2], fill=(int(10 + 110 * (y / H) ** 1.5), 8, int(30 + 60 * y / H)))
    e = W / 380.0
    atlas_cyber._immeubles(d, W, int(H * horizon), graine, (35, 10, 55), [(150, 60, 120), (50, 120, 160)], 0.5 * horizon, e * 0.8, 0.25)
    atlas_cyber._immeubles(d, W, int(H * (horizon + 0.12)), graine + 2, (8, 4, 16), [(40, 230, 255), (255, 40, 190), (255, 220, 40)], 0.6 * horizon, e, 0.3)
    d.rectangle([0, int(H * (horizon + 0.12)), W, H], fill=(6, 3, 12))
    if pluie:
        rng = np.random.default_rng(graine)
        for k in range(int(W * H / 2500)):
            x = rng.uniform(0, W)
            y = rng.uniform(0, H)
            d.line([(x, y), (x - 3, y + 18)], fill=(70, 80, 120), width=1)
    return img


def texture_flanc():
    H, W = 768, 2048
    img = _ville_pil(W, H, 71, 0.62, soleil=False)

    def dessin(d):
        for k in range(3):
            y = H * (0.80 + k * 0.05)
            d.line([(0, y), (W, y - 40)], fill=(20, 230, 255) if k % 2 == 0 else (255, 40, 190), width=6)
        d.rounded_rectangle([12, 12, W - 12, H - 12], radius=30, outline=(255, 40, 190), width=8)
        for k in range(10):
            x = W * 0.05 + k * W * 0.09
            d.rectangle([x, H * 0.12, x + W * 0.05, H * 0.14], fill=(20, 230, 255))
    img = _neon_pil(img, dessin, 10)
    return sauver_image("flanc_cyber", _pil_vers_float(img))


def texture_fronton():
    H, W = 1024, 1092
    img = _ville_pil(W, H, 91, 0.70)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, int(H * 0.36)], fill=(4, 2, 10))
    for y in range(int(H * 0.36), int(H * 0.46)):
        f = (y - H * 0.36) / (H * 0.1)
        d.line([(0, y), (W, y)], fill=tuple(int(a * (1 - f) + b * f) for a, b in zip((4, 2, 10), img.getpixel((5, int(H * 0.47))))))
    cx = W * 0.5
    d.polygon([(cx - 160, H * 0.98), (cx - 120, H * 0.62), (cx - 70, H * 0.52), (cx + 70, H * 0.52), (cx + 120, H * 0.62), (cx + 160, H * 0.98)], fill=(12, 10, 22))
    d.polygon([(cx - 90, H * 0.66), (cx - 80, H * 0.56), (cx + 80, H * 0.56), (cx + 90, H * 0.66), (cx + 60, H * 0.80), (cx - 60, H * 0.80)], fill=(120, 125, 140))
    d.polygon([(cx, H * 0.56), (cx + 80, H * 0.56), (cx + 90, H * 0.66), (cx + 60, H * 0.80), (cx, H * 0.80)], fill=(80, 82, 100))

    def dessin(dd):
        dd.rectangle([cx - 78, H * 0.615, cx + 78, H * 0.645], fill=(255, 40, 190))
        for k in range(5):
            dd.line([(cx - 30 + k * 15, H * 0.73), (cx - 30 + k * 15, H * 0.77)], fill=(20, 230, 255), width=4)
        for sx in (-1, 1):
            dd.line([(cx + sx * 90, H * 0.66), (cx + sx * 200, H * 0.66), (cx + sx * 220, H * 0.98)], fill=(20, 230, 255), width=5)
        dd.rectangle([W * 0.07, H * 0.50, W * 0.10, H * 0.72], fill=(255, 220, 40))
        dd.rectangle([W * 0.88, H * 0.45, W * 0.91, H * 0.70], fill=(255, 40, 190))
        dd.rounded_rectangle([10, 10, W - 10, H - 10], radius=26, outline=(20, 230, 255), width=10)
        dd.line([(40, H * 0.36), (W - 40, H * 0.36)], fill=(255, 40, 190), width=4)
    img = _neon_pil(img, dessin, 12, 2.0)
    return sauver_image("fronton_cyber", _pil_vers_float(img))


def texture_tablier():
    W, H = 1024, 256
    img = Image.new("RGB", (W, H), (10, 8, 18))

    def dessin(d):
        for k in range(0, W, 40):
            d.line([(k, H * 0.15), (k + 20, H * 0.85)], fill=(60, 15, 70), width=3)
        d.rounded_rectangle([8, 12, W - 8, H - 12], radius=18, outline=(20, 230, 255), width=6)
        d.line([(20, H * 0.5), (W - 20, H * 0.5)], fill=(255, 40, 190), width=2)
    img = _neon_pil(img, dessin, 6)
    return sauver_image("tablier_cyber", _pil_vers_float(img))


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for x in range(W):
        for y in range(26, H):
            if (x * 3 + y * 7) % 11 == 0:
                grille[y][x] = (0.4, 0.05, 0.3)
    for x in range(0, W, 4):
        h = 22 + (x * 7) % 6
        for y in range(h, 26):
            grille[y][x] = (0.05, 0.35, 0.45)
    s = "SURCHARGE"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 3, (1.0, 0.2, 0.75), 2)
    s = "4,207,700"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s)) // 2, 20, (0.2, 0.9, 1.0))
    C = 8
    img = np.zeros((H * C, W * C, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    d = np.sqrt((xx - C / 2 + 0.5) ** 2 + (yy - C / 2 + 0.5) ** 2)
    pt = np.clip((C * 0.42 - d) / 1.0, 0, 1)[..., None]
    for y in range(H):
        for x in range(W):
            c = np.array(grille[y][x], np.float32)
            if c.sum() == 0:
                c = np.array((0.012, 0.02, 0.035), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_cyber", img)


def materiaux():
    tex = {
        "pf": texture_plateau(), "flanc": texture_flanc(), "fronton": texture_fronton(),
        "tablier": texture_tablier(), "carte": gf.texture_carte(), "grille": gf.texture_grille(),
        "ecran": texture_ecran(), "atlas": atlas_cyber.texture_atlas(),
    }
    return {
        "plateau": mat("plateau_cyber", rugo=0.18, coat=1.0, image=tex["pf"]),
        "bois": mat("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": mat("caisse_noire", (0.012, 0.012, 0.016), metal=0.3, rugo=0.25, coat=1.0),
        "flanc": mat("flanc_cyber", rugo=0.3, coat=0.8, image=tex["flanc"], image_emission=True, force=0.25),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.6, 0.62, 0.66), metal=1.0, rugo=0.28),
        "chrome_noir": mat("chrome_noir", (0.05, 0.05, 0.06), metal=1.0, rugo=0.18),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.025), metal=0.7, rugo=0.42),
        "anodise": mat("anodise_violet", (0.35, 0.12, 0.7), metal=1.0, rugo=0.2),
        "caoutchouc": mat("caoutchouc_noir_mat", (0.03, 0.03, 0.035), rugo=0.75),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.02, 0.02, 0.02), rugo=0.8),
        "plastique_blanc": mat("plastique_fume", (0.05, 0.05, 0.07), rugo=0.2),
        "batte": mat("batte_blanche", (0.92, 0.93, 0.95), rugo=0.2),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_cyan", (0.45, 0.9, 1.0), rugo=0.03, alpha=0.32),
        "rampe_m": mat("rampe_magenta", (1.0, 0.45, 0.9), rugo=0.03, alpha=0.32),
        "tube_verre": mat("tube_verre", (0.8, 0.95, 1.0), rugo=0.02, alpha=0.2),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": mat("neon_logo", (0.1, 0.9, 1.0), rugo=0.2, emission=(0.1, 0.9, 1.0), force=2.5),
        "blanc_texte": mat("texte_neon", (0.9, 0.95, 1.0), rugo=0.3, emission=(0.8, 0.95, 1.0), force=0.9),
        "tablier": mat("tablier_cyber", rugo=0.4, image=tex["tablier"], image_emission=True, force=0.5),
        "carte": mat("carte_regles", rugo=0.6, image=tex["carte"]),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex["grille"]),
        "fronton": mat("fronton_cyber", image=tex["fronton"], image_emission=True, force=2.2, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex["ecran"], image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_neon", (1.0, 0.15, 0.75), rugo=0.2, emission=(1.0, 0.1, 0.65), force=2.2),
        "cible": mat("cible_jaune", (1.0, 0.82, 0.05), rugo=0.3, emission=(1.0, 0.7, 0.0), force=0.6),
        "tombante": mat("tombante_rouge", (0.6, 0.02, 0.03), rugo=0.3, emission=(1.0, 0.05, 0.05), force=0.8),
        "bumper_corps": mat("bumper_corps", (0.05, 0.05, 0.07), metal=0.8, rugo=0.25),
        "bumper_rouge": mat("chapeau_magenta", (1.0, 0.15, 0.75), rugo=0.12, alpha=0.93, emission=(1.0, 0.1, 0.7), force=5.0),
        "bumper_bleu": mat("chapeau_cyan", (0.1, 0.85, 1.0), rugo=0.12, alpha=0.93, emission=(0.05, 0.8, 1.0), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.4), rugo=0.15, emission=(0.1, 1.0, 0.4), force=2.0),
        "bouton_bleu": mat("bouton_cyan", (0.1, 0.8, 1.0), rugo=0.15, alpha=0.9, emission=(0.1, 0.8, 1.0), force=1.5),
        "flash_rouge": mat("flash_magenta", (1.0, 0.15, 0.7), rugo=0.1, alpha=0.85, emission=(1.0, 0.1, 0.7), force=3.0),
        "flash_bleu": mat("flash_cyan", (0.1, 0.85, 1.0), rugo=0.1, alpha=0.85, emission=(0.05, 0.85, 1.0), force=3.0),
        "pommeau": mat("pommeau_lanceur", (0.1, 0.8, 1.0), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": mat("plastiques_neon", rugo=0.2, coat=0.8, image=tex["atlas"], image_emission=True, force=0.6),
        "art_lumineux": mat("ecrans_holo", rugo=0.15, coat=1.0, image=tex["atlas"], image_emission=True, force=1.8),
        "neon_cyan": mat("neon_cyan", (0.1, 0.9, 1.0), rugo=0.3, emission=(0.05, 0.85, 1.0), force=6.0),
        "neon_magenta": mat("neon_magenta", (1.0, 0.15, 0.75), rugo=0.3, emission=(1.0, 0.08, 0.7), force=6.0),
        "neon_jaune": mat("neon_jaune", (1.0, 0.85, 0.1), rugo=0.3, emission=(1.0, 0.75, 0.05), force=5.0),
        "neon_violet": mat("neon_violet", (0.6, 0.3, 1.0), rugo=0.3, emission=(0.5, 0.2, 1.0), force=6.0),
        "carbone": mat("carbone", (0.025, 0.025, 0.03), metal=0.3, rugo=0.35, coat=0.6),
        "helice": mat("helice", (0.1, 0.1, 0.12), rugo=0.4, alpha=0.6),
        "blindage": mat("blindage", (0.55, 0.57, 0.62), metal=0.9, rugo=0.3),
        "visiere": mat("visiere_ia", (1.0, 0.1, 0.2), rugo=0.1, emission=(1.0, 0.05, 0.15), force=5.0),
        "immeuble": mat("immeuble", (0.03, 0.025, 0.05), metal=0.4, rugo=0.4),
    }


def construire():
    global INSERTS, RICHE
    RICHE = True
    INSERTS = cyber_riche.inserts(INSERTS)
    dimensionner()
    gf.remise_a_zero()
    gf.MATS.clear()
    gf.MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.TITRE_1 = TITRE_1
    gf.TITRE_2 = TITRE_2
    M = materiaux()
    racine = vide("FLIPPER")
    gf.construire_caisse(racine, M)
    gf.construire_fronton(racine, M)
    decor_caisse(racine, M)
    plateau = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
    plateau.rotation_euler = (gf.PENTE, 0, 0)
    construire_plateau(plateau, M)
    return racine


def col_poteau(nom, x, y, r, P):
    prisme(nom, forme_cercle(x, y, r, 12), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_plateau(P, M):
    COL = gf.MAT_COL
    w2 = W_PF / 2
    bm = bm_prisme([(-w2, 0), (w2, 0), (w2, L_PF), (-w2, L_PF)], -0.0127, 0.0)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > 0.9 else 1
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + w2) / W_PF, l.vert.co.y / L_PF)
    objet_bm("PLATEAU_BOIS", bm, [M["plateau"], M["bois"]], P)
    prisme("COL_PLATEAU", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], -0.03, 0.0, COL, P, lisse=None)
    prisme("COL_VITRE", [(-w2, -0.05), (w2, -0.05), (w2, L_PF), (-w2, L_PF)], gf.RETRAIT_VITRE - 0.012, gf.RETRAIT_VITRE + 0.01, COL, P, lisse=None)
    vide("REPERE_BAS", (0, 0, 0), P)
    vide("REPERE_HAUT", (0, L_PF, 0), P)
    vide("REPERE_DROITE", (w2, 0, 0), P)
    vide("REPERE_LANCEUR", (X_LANCEUR, 0, 0), P)
    bord_ext = [(-w2 - 0.003, -0.02)] + arche_points(64, -0.003) + [(w2 + 0.003, -0.02)]
    prisme("COL_BORDS", gf.contour_epais(bord_ext, 0.012), -0.005, 0.10, COL, P, lisse=None)
    mur("ARCHE", arche_points(64, 0.0035)[4:-4], 0.0015, 0.045, M["chrome_noir"], P, collision=False)
    dc.neon("NEON_ARCHE", [(p[0], p[1], 0.046) for p in arche_points(40, 0.0035)[3:-3]], 0.0018, M["neon_magenta"], P, n=4)
    for nom, pts, m in (("BORD_BOIS_G", [(-w2 - 0.01, 0), (-w2, 0), (-w2, L_PF), (-w2 - 0.01, L_PF)], M["caisse"]),
                        ("BORD_BOIS_D", [(w2, 0), (w2 + 0.01, 0), (w2 + 0.01, L_PF), (w2, L_PF)], M["caisse"]),
                        ("BORD_BOIS_H", [(-w2, L_PF), (w2, L_PF), (w2, L_PF + 0.01), (-w2, L_PF + 0.01)], M["caisse"])):
        prisme(nom, pts, 0, gf.RETRAIT_VITRE, m, P, lisse=None)
    for s, m in ((-1, M["neon_cyan"]), (1, M["neon_magenta"])):
        dc.neon("NEON_BORD_%s" % ("G" if s < 0 else "D"), [(s * (w2 - 0.002), 0.02, 0.09), (s * (w2 - 0.002), gf.CENTRE_ARCHE[1], 0.09)], 0.0016, m, P)
    prisme("COL_FOND", [(-w2, -0.03), (X_LANCEUR, -0.03), (X_LANCEUR, -0.012), (-w2, -0.012)], -0.005, 0.10, COL, P, lisse=None)
    mur("MUR_LANCEUR", [(X_LANCEUR, -0.01), (X_LANCEUR, HAUT_LANCEUR)], 0.007, MUR_H, M["caisse"], P)
    dc.neon("NEON_LANCEUR", [(X_LANCEUR, 0.0, MUR_H + 0.002), (X_LANCEUR, HAUT_LANCEUR - 0.004, MUR_H + 0.002)], 0.0019, M["neon_jaune"], P)
    prisme("COL_BUTEE", [(X_LANCEUR, 0.080), (w2, 0.080), (w2, 0.095), (X_LANCEUR, 0.095)], -0.005, 0.05, COL, P, lisse=None)
    vide("DEPART_BILLE", ((X_LANCEUR + w2) / 2 + 0.002, 0.095 + RAYON_BILLE + 0.002, RAYON_BILLE + 0.001), P)
    construire_lanceur(P, M)
    vide("CAPTEUR_PORTE", (0.283, 0.905, RAYON_BILLE), P)
    cylindre("PORTE_LANCEUR_LED", 0.004, 0.006, (X_LANCEUR, HAUT_LANCEUR, MUR_H), M["neon_jaune"], P, segments=12)
    for nom, pts, m in (("ORBITE_G", ORBITE_G, M["neon_cyan"]), ("ORBITE_D", ORBITE_D, M["neon_magenta"]),
                        ("SORTIE_G", SORTIE_G, M["neon_cyan"]), ("SORTIE_D", SORTIE_D, M["neon_magenta"]),
                        ("OUTLANE_G", OUTLANE_G, M["neon_jaune"])):
        mur(nom, pts, 0.007, MUR_H, M["caisse"], P, collision=False)
        prisme("COL_" + nom, gf.contour_epais(pts, 0.007), -0.005, MUR_H + 0.001, COL, P, lisse=None)
        dc.neon("NEON_" + nom, [(p[0], p[1], MUR_H + 0.002) for p in pts], 0.0019, m, P, n=4)
    for nom, pts, m in (("GUIDE_G", GUIDE_G, M["neon_cyan"]), ("GUIDE_D", GUIDE_D, M["neon_magenta"])):
        mur(nom, pts, 0.006, MUR_H, M["chrome_noir"], P)
        dc.neon("NEON_" + nom, [(p[0], p[1], MUR_H + 0.002) for p in pts], 0.0016, m, P, n=2)
        poteau(nom + "_POTEAU", pts[0], P, M)
        poteau(nom + "_POTEAU_B", pts[1], P, M)
    construire_sling("SLING_G", SLING_G, M["neon_magenta"], P, M)
    construire_sling("SLING_D", SLING_D, M["neon_cyan"], P, M)
    for i, x in enumerate(SEPARATEURS_X):
        mur("COULOIR_%d" % (i + 1), [(x, 1.035), (x, 1.082)], 0.006, 0.030, M["chrome_noir"], P)
        poteau("COULOIR_%d_POTEAU" % (i + 1), (x, 1.035), P, M, h=0.032)
        cylindre("COULOIR_%d_LED" % (i + 1), 0.0026, 0.003, (x, 1.035, 0.035), M["neon_cyan"], P, segments=10)
    for i, x in enumerate(COULOIRS_X):
        vide("CAPTEUR_COULOIR_%d" % (i + 1), (x, 1.058, RAYON_BILLE), P)
    for i, (x, y) in enumerate(BUMPERS):
        construire_bumper(i + 1, x, y, M["bumper_rouge"] if i % 2 == 0 else M["bumper_bleu"], P, M)
    construire_cibles(P, M)
    vide("CAPTEUR_ORBITE_G", (-0.2775, 0.810, RAYON_BILLE), P)
    vide("CAPTEUR_ORBITE_D", (0.2350, 0.760, RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE_G", (FIL_G_PTS[1][0], FIL_G_PTS[1][1], FIL_G_PTS[1][2] + RAYON_BILLE), P)
    vide("CAPTEUR_RAMPE_D", (FIL_D_PTS[1][0], FIL_D_PTS[1][1], FIL_D_PTS[1][2] + RAYON_BILLE), P)
    vide("CAPTEUR_SPINNER", (SPINNER[0], SPINNER[1], RAYON_BILLE), P)
    vide("CAPTEUR_KICKBACK", (KICKBACK_X, 0.150, RAYON_BILLE), P)
    vide("CAPTEUR_REINJECTION", (REINJECTION_X, 0.150, RAYON_BILLE), P)
    R, F = RAMPE_D_PTS, FIL_D_PTS
    construire_rampe(P, M, "_D", R, F, [(R[2], 0.028), (R[3], -0.029), (R[4], 0.029), (F[1], 0.0), (F[3], -0.018)], mat_rampe=M["rampe_m"])
    RG, FG = RAMPE_G_PTS, FIL_G_PTS
    construire_rampe(P, M, "_G", RG, FG, [(RG[2], 0.029), (RG[3], 0.029), (RG[5], 0.0), (FG[1], 0.0), (FG[3], 0.0)], mat_rampe=M["rampe"])
    for suffixe, pts, m in (("_G", RG, M["neon_cyan"]), ("_D", R, M["neon_magenta"])):
        lisse = dp.catmull(pts, 6)
        tang, nrm, bnm = dp.reperes(lisse)
        for cote in (-1, 1):
            bord = [tuple(p + Vector((-tang[i].y, tang[i].x, 0)).normalized() * cote * 0.0245 + Vector((0, 0, 0.0245))) for i, p in enumerate(lisse)]
            dc.neon("NEON_RAMPE%s_%d" % (suffixe, cote + 1), bord[::2] + [bord[-1]], 0.0011, m, P, n=3, seg=6)
    construire_rampe_chambre(P, M)
    anti_pieges(P, M)
    for i, (x, y, d) in enumerate((TROU_TERMINAL, TROU_PORT)):
        construire_trou(i + 1, x, y, d, P, M)
    construire_terminal(P, M)
    construire_tombantes(P, M)
    construire_spinner(P, M)
    construire_battes(P, M)
    construire_kickback(P, M)
    construire_reinjection(P, M)
    gf.construire_tablier(P, M)
    construire_plastiques(P, M)
    construire_flashers(P, M)
    jouets_plateau(P, M)
    for nom, forme, x, y, s, rot, coul in INSERTS:
        pts = forme_fleche(x, y, s, rot) if forme == "fleche" else forme_cercle(x, y, s)
        m = mat("insert_" + nom.lower(), coul, rugo=0.08, emission=coul, force=4.0, alpha=1.0)
        prisme(nom, pts, -0.001, 0.0004, m, P, lisse=None)
    for nom, x, y, coul in LUMIERES:
        vide(nom, (x, y, 0.012), P)
    textes(P, M)
    if RICHE:
        cyber_riche.enrichir(P, M)


def construire_rampe_chambre(P, M):
    lw = 0.023
    pts = RAMPE_C_PTS
    profil_u = profil_courbe("PROFIL_RAMPE_C", [([(-lw - 0.002, 0.024), (-lw, 0.024), (-lw, 0.0015), (lw, 0.0015), (lw, 0.024), (lw + 0.002, 0.024), (lw + 0.002, -0.0005), (-lw - 0.002, -0.0005)], True)])
    r = courbe("RAMPE_C", pts, P, M["rampe_m"], profil=profil_u)
    convertir(r)
    profil_col = profil_courbe("PROFIL_COL_C", [([(-lw - 0.004, 0.035), (-lw, 0.035), (-lw, 0.0), (lw, 0.0), (lw, 0.035), (lw + 0.004, 0.035), (lw + 0.004, -0.004), (-lw - 0.004, -0.004)], True)])
    pts_col = [(pts[0][0], pts[0][1] - 0.012, -0.003)] + pts[1:]
    c = courbe("COL_RAMPE_C", pts_col, P, gf.MAT_COL, profil=profil_col)
    convertir(c)
    for o in (profil_u, profil_col):
        bpy.data.objects.remove(o, do_unlink=True)
    x, y1, z1 = pts[-1]
    boite("RAMPE_C_FOND", 2 * lw + 0.004, 0.004, 0.030, (x, y1 + 0.002, z1 + 0.014), M["chrome_noir"], P, biseau=0.001)
    prisme("COL_RAMPE_C_FOND", [(x - lw - 0.004, y1), (x + lw + 0.004, y1), (x + lw + 0.004, y1 + 0.006), (x - lw - 0.004, y1 + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for k, (p, dx) in enumerate(((pts[2], 0.029), (pts[3], -0.029), (pts[3], 0.029))):
        cylindre("RAMPE_C_SUPPORT_%d" % k, 0.0025, p[2] - 0.001, (p[0] + dx, p[1], 0), M["chrome_satin"], P, segments=10)
    lang = [(x - lw, pts[0][1] - 0.017), (x + lw, pts[0][1] - 0.017), (x + lw, pts[0][1] + 0.002), (x - lw, pts[0][1] + 0.002)]
    objet_bm("RAMPE_C_LANGUETTE", bm_prisme(lang, 0.0, 0.0012), M["chrome_satin"], P)
    vide("CAPTEUR_CHAMBRE", (x, y1 - 0.020, z1 + 0.0015 + RAYON_BILLE), P)
    vide("CHAMBRE_SORTIE", (x, y1 - 0.025, z1 + 0.0015 + RAYON_BILLE), P)
    vide("CHAMBRE_SORTIE_DIR", (x, y1 - 0.075, z1 - 0.012 + RAYON_BILLE), P)
    dc.tube_lock("TUBE_LOCK", [(-0.048, 0.808, 0.057), (-0.085, 0.812, 0.057), (-0.132, 0.817, 0.057)], 0.0165, M, P)
    for k, (sx, sy, sz) in enumerate(SLOTS):
        vide("LOCK_SLOT_%d" % (k + 1), (sx, sy, sz), P)
    for k, x2 in enumerate((-0.078, -0.128)):
        cylindre("TUBE_LOCK_PIED_%d" % k, 0.0022, 0.042, (x2, 0.814, 0.0), M["chrome_noir"], P, segments=10)
        col_poteau("COL_TUBE_LOCK_PIED_%d" % k, x2, 0.814, 0.0035, P)
    dc.neon("NEON_RAMPE_C_G", [(x - 0.0245, pts[0][1] + 0.01, 0.025), (x - 0.0245, y1, z1 + 0.0245)], 0.0011, M["neon_magenta"], P, seg=6)
    dc.neon("NEON_RAMPE_C_D", [(x + 0.0245, pts[0][1] + 0.01, 0.025), (x + 0.0245, y1, z1 + 0.0245)], 0.0011, M["neon_magenta"], P, seg=6)


def anti_pieges(P, M):
    px, py = PIVOT_GH
    xm = ORBITE_G[-1][0] + 0.0035
    coin = [(xm, py - 0.005), (xm, py + 0.060), (px + 0.004, py + 0.0105), (px - 0.004, py + 0.004)]
    prisme("COL_COIN_BATTE_GH", coin, -0.005, MUR_H + 0.001, gf.MAT_COL, P, lisse=None)
    prisme("COIN_BATTE_GH", coin, 0.0, MUR_H, M.get("chrome_noir", M["caisse"]), P, biseau=0.0008)
    for k, p in enumerate((ORBITE_G[0], ORBITE_D[0], GUIDE_G[0], GUIDE_D[0])):
        prisme("COL_POINTE_%d" % k, forme_cercle(p[0], p[1], 0.0045, 12), -0.005, MUR_H + 0.001, gf.MAT_COL, P, lisse=None)
        if k < 2:
            poteau("POINTE_%d" % k, p, P, M, h=MUR_H + 0.002)
    for i, x in enumerate(SEPARATEURS_X):
        for y in (1.035, 1.082):
            col_poteau("COL_POINTE_COULOIR_%d_%d" % (i, int(y * 1000)), x, y, 0.0042, P)
    mur("DEFLECTEUR_TOMBANTES", [(-0.003, 0.656), (TOMBANTES_BORDS[1] + 0.002, 0.624)], 0.004, 0.026, M["chrome_noir"], P)
    mur("DEFLECTEUR_TOMBANTES_G", [(-0.059, 0.652), (TOMBANTES_BORDS[0] - 0.002, 0.624)], 0.004, 0.026, M["chrome_noir"], P)
    for k, x in enumerate((CIBLES_X[0] + 0.006, CIBLES_X[2] - 0.004)):
        vide("CAPTEUR_POCHE_%d" % (k + 1), (x, CIBLES_Y + 0.020, RAYON_BILLE), P)
    x = RAMPE_C_PTS[0][0]
    bloc = [(x - 0.0255, 0.740), (x + 0.0255, 0.740), (x + 0.0255, 0.807), (x - 0.0255, 0.807)]
    prisme("COL_SOUS_RAMPE_C", bloc, -0.005, 0.021, gf.MAT_COL, P, lisse=None)
    prisme("SOUS_RAMPE_C", bloc, 0.0, 0.020, M["chrome_noir"], P, biseau=0.001)


def construire_bumper(i, x, y, m_chapeau, P, M):
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["noir_mat"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    cylindre(nom + "_CORPS", 0.024, 0.030, (x, y, 0.004), M["bumper_corps"], P, segments=40)
    for k in range(3):
        tore("%s_LED_%d" % (nom, k), 0.0243, 0.0009, (x, y, 0.012 + k * 0.008), m_chapeau, P, seg=40, seg2=6)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.014), M["chrome"], P)
    cylindre(nom + "_CHAPEAU", 0.030, 0.012, (x, y, 0.034), m_chapeau, P, segments=6, r2=0.026, biseau=0.002)
    texte(nom + "_LOGO", "NC", 0.008, (x, y, 0.0465), M["blanc_texte"], P)


def construire_cibles(P, M):
    y = CIBLES_Y
    for i, x in enumerate(CIBLES_X):
        nom = "CIBLE_%d" % (i + 1)
        boite(nom + "_SUPPORT", 0.014, 0.004, 0.028, (x, y + 0.004, 0.014), M["chrome_noir"], P, biseau=0.0008)
        boite(nom, 0.020, 0.004, 0.024, (x, y - 0.0005, 0.016), M["cible"], P, biseau=0.0012)
        texte(nom + "_LETTRE", "ICE"[i], 0.010, (x, y - 0.0028, 0.016), M["noir_mat"], P, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.011, y - 0.003), (x + 0.011, y - 0.003), (x + 0.011, y + 0.006), (x - 0.011, y + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_terminal(P, M):
    x, y, d = TROU_TERMINAL
    dn = Vector(d).normalized()
    c = Vector((x, y)) - dn * 0.036
    ang = math.atan2(d[0], -d[1])
    g = vide("TERMINAL", (c.x, c.y, 0.0), P)
    g.rotation_euler = (0, 0, ang)
    boite("TERMINAL_CAISSON", 0.050, 0.020, 0.036, (0, 0.004, 0.018), M["chrome_noir"], g, biseau=0.002)
    bm = bmesh.new()
    u0, v0, u1, v1 = atlas_cyber.uv_cellule("hack")
    coins = [(-0.020, -0.0065, 0.010), (0.020, -0.0065, 0.010), (0.020, -0.0065, 0.032), (-0.020, -0.0065, 0.032)]
    f = bm.faces.new([bm.verts.new(p) for p in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[lay].uv = (u0 + (u1 - u0) * (l.vert.co.x + 0.02) / 0.04, v0 + (v1 - v0) * (0.2 + 0.6 * (l.vert.co.z - 0.01) / 0.022))
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    objet_bm("TERMINAL_ECRAN", bm, M["art_lumineux"], g)
    for k in range(5):
        boite("TERMINAL_TOUCHE_%d" % k, 0.006, 0.004, 0.0015, (-0.014 + k * 0.007, -0.009, 0.006), M["neon_cyan"] if k % 2 else M["neon_magenta"], g)
    for sx in (-1, 1):
        dc.cable("TERMINAL_CABLE_%d" % (sx + 1), (sx * 0.024, 0.01, 0.03), (sx * 0.05, 0.05, 0.0), 0.012, 0.0014, M["carbone"], g)
    pts = [tuple(Vector((x, y)) - dn * 0.036 + Vector((px * math.cos(ang) - py * math.sin(ang), px * math.sin(ang) + py * math.cos(ang)))) for px, py in ((-0.026, -0.008), (0.026, -0.008), (0.026, 0.016), (-0.026, 0.016))]
    prisme("COL_TERMINAL", pts, -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_tombantes(P, M):
    y = TOMBANTES_Y
    boite("TOMBANTES_FENTE", 0.100, 0.014, 0.0008, (-0.034, y, 0.0002), M["noir_mat"], P)
    for i, x in enumerate(TOMBANTES_X):
        nom = "TOMBANTE_%d" % (i + 1)
        o = boite(nom, 0.022, 0.005, 0.026, (x, y, 0.013), M["tombante"], P, biseau=0.0012)
        boite(nom + "_BANDE", 0.022, 0.0008, 0.004, (0, -0.0028, 0.006), M["neon_jaune"], o)
        texte(nom + "_SIGNE", "!", 0.012, (0, -0.0029, -0.003), M["blanc_texte"], o, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.0115, y - 0.004), (x + 0.0115, y - 0.004), (x + 0.0115, y + 0.004), (x - 0.0115, y + 0.004)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for s, x in zip((-1, 1), TOMBANTES_BORDS):
        poteau("TOMBANTES_POTEAU_%d" % (s + 1), (x, y), P, M, h=0.03)
        prisme("COL_TOMBANTES_BORD_%d" % (s + 1), gf.contour_epais([(x, y - 0.004), (x, y + 0.004)], 0.004), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_spinner(P, M):
    x, y = SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), M["chrome_noir"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    objet_bm("SPINNER_PLAQUE", bm_boite(0.036, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1), M["chrome_noir"], v)
    boite("SPINNER_LED", 0.030, 0.0005, 0.003, (0, -0.001, -0.004), M["neon_jaune"], v)
    texte("SPINNER_MOTIF", "NC", 0.008, (0, -0.0009, -0.013), M["neon_cyan"], v, rot=(math.pi / 2, 0, 0))


def construire_battes(P, M):
    for nom, piv, rot, lg in (("BATTE_G", PIVOT_G, math.radians(-28), 0.075), ("BATTE_D", PIVOT_D, math.radians(180 + 28), 0.075),
                              ("BATTE_GH", PIVOT_GH, math.radians(-22), 0.056), ("BATTE_DH", PIVOT_DH, math.radians(180 + 22), 0.056)):
        bm = bm_prisme(forme_batte(longueur=lg, r1=0.0105, r2=0.0050), 0.0025, 0.0225, biseau=0.0015)
        bm2 = bm_prisme(forme_batte(longueur=lg), 0.0085, 0.0165, biseau=0.002)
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
        cylindre(nom + "_AXE", 0.0045, 0.004, (0, 0, 0.0225), M["chrome_noir"], o, segments=16)
        boite(nom + "_LED", lg * 0.7, 0.0018, 0.0008, (lg * 0.45, 0, 0.0229), M["neon_magenta"] if "G" in nom[6:] else M["neon_cyan"], o)


def construire_kickback(P, M):
    k = vide("KICKBACK", (KICKBACK_X, 0.090, 0.0), P)
    cylindre("KICKBACK_TIGE", 0.004, 0.03, (0, -0.012, 0.010), M["chrome"], k, segments=16, axe="Y")
    cylindre("KICKBACK_TETE", 0.0085, 0.006, (0, 0.016, 0.010), M["caoutchouc_noir"], k, segments=20, axe="Y", biseau=0.0015)
    boite("KICKBACK_GUIDE", 0.024, 0.014, 0.02, (KICKBACK_X, 0.098, 0.01), M["chrome_noir"], P, biseau=0.002)
    boite("KICKBACK_LED", 0.020, 0.0008, 0.004, (KICKBACK_X, 0.0905, 0.014), M["neon_jaune"], P)


def construire_reinjection(P, M):
    x = REINJECTION_X
    tore("REINJECTION_ANNEAU", 0.014, 0.0012, (x, 0.150, 0.0008), M["neon_cyan"], P, seg=32, seg2=6)
    tore("REINJECTION_ANNEAU_2", 0.009, 0.0009, (x, 0.150, 0.0008), M["neon_magenta"], P, seg=32, seg2=6)
    for k in range(3):
        boite("REINJECTION_CHEVRON_%d" % k, 0.016, 0.002, 0.0006, (x, 0.175 + k * 0.008, 0.0003), M["neon_cyan"], P)


def construire_plastiques(P, M):
    for nom, tri, cellule in (("PLASTIQUE_SLING_G", SLING_G, "visage"), ("PLASTIQUE_SLING_D", SLING_D, "ville")):
        cx = sum(p[0] for p in tri) / 3
        cy = sum(p[1] for p in tri) / 3
        contour = [tuple(Vector(p) + (Vector(p) - Vector((cx, cy))).normalized() * 0.016) for p in tri]
        dc.plaque_art(nom, contour, 0.046, 0.049, cellule, M["art"], P)
    dc.plaque_art("PLASTIQUE_GUIDE_G", [(-0.298, 0.300), (-0.236, 0.300), (-0.236, 0.392), (-0.262, 0.402), (-0.298, 0.392)], 0.046, 0.049, "puce", M["art"], P)
    dc.plaque_art("PLASTIQUE_GUIDE_D", [(0.218, 0.300), (0.262, 0.300), (0.262, 0.392), (0.240, 0.402), (0.218, 0.392)], 0.046, 0.049, "danger", M["art"], P)
    dc.plaque_art("PLASTIQUE_SORTIE_G", [(-0.300, 0.540), (-0.262, 0.540), (-0.256, 0.600), (-0.282, 0.625), (-0.300, 0.620)], 0.046, 0.049, "danger", M["art"], P)
    for k, (x, y) in enumerate(((-0.262, 0.300), (0.240, 0.300), (-0.282, 0.395), (-0.272, 0.570))):
        poteau("PLASTIQUE_ENTRETOISE_%d" % k, (x, y), P, M, h=0.046)
    prisme("PLASTIQUE_COULOIRS", [(-0.138, 1.088), (0.018, 1.088), (0.018, 1.100), (-0.138, 1.100)], 0.036, 0.039, M["neon_violet"], P, biseau=0.001)


def construire_flashers(P, M):
    for k, ((x, y), m) in enumerate(zip(FLASHERS, (M["flash_rouge"], M["flash_bleu"]))):
        cylindre("FLASHER_%d_SOCLE" % (k + 1), 0.010, 0.026, (x, y, 0), M["chrome_noir"], P, segments=16)
        sphere("FLASHER_%d" % (k + 1), 0.0125, (x, y, 0.030), m, P, seg=24, anneaux=12, demi=True)
        tore("FLASHER_%d_BAGUE" % (k + 1), 0.0128, 0.0012, (x, y, 0.030), M["neon_cyan"], P, seg=32, seg2=6)
        col_poteau("COL_FLASHER_%d" % (k + 1), x, y, 0.011, P)


def decor_caisse(racine, M):
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        m = M["neon_cyan"] if s < 0 else M["neon_magenta"]
        y0, y1 = gf.CAB_Y0 + 0.02, gf.CAB_Y1 - 0.02
        dc.neon("LED_FLANC_HAUT_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.z_haut(y0) - 0.03), (s * (xo + 0.002), y1, gf.z_haut(y1) - 0.03)], 0.0028, m, racine)
        dc.neon("LED_FLANC_BAS_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.Z_BAS + 0.012), (s * (xo + 0.002), y1, gf.Z_BAS + 0.012)], 0.0028, m, racine)
        for k in range(3):
            y = gf.CAB_Y0 + 0.25 + k * 0.32
            boite("EVENT_FLANC_%d_%d" % (s + 1, k), 0.004, 0.09, 0.03, (s * (xo + 0.001), y, gf.Z_BAS + 0.09), M["chrome_noir"], racine, biseau=0.001)
            for j in range(4):
                boite("EVENT_FENTE_%d_%d_%d" % (s + 1, k, j), 0.0045, 0.08, 0.002, (s * (xo + 0.0012), y, gf.Z_BAS + 0.081 + j * 0.006), M["neon_violet"], racine)
        for sy in (-1, 1):
            yy = sy * (gf.CAB_Y1 - 0.005)
            dc.neon("LED_PIED_%d_%d" % (s + 1, sy + 1), [(s * (xo + 0.004), yy, 0.06), (s * (xo + 0.004), yy, gf.Z_BAS - 0.02)], 0.003, m, racine)
    y0, y1 = gf.BB_Y0, gf.CAB_Y1
    z0, z1 = gf.BB_Z0, gf.BB_Z0 + gf.BB_H
    for s in (-1, 1):
        m = M["neon_cyan"] if s < 0 else M["neon_magenta"]
        dc.neon("LED_FRONTON_%d" % (s + 1), [(s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z0 + 0.01), (s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z1 - 0.01)], 0.003, m, racine)
    dc.neon("LED_FRONTON_HAUT", [(-gf.BB_W / 2, y0 + 0.004, z1 + 0.002), (gf.BB_W / 2, y0 + 0.004, z1 + 0.002)], 0.003, M["neon_violet"], racine)
    yc = (y0 + y1) / 2
    boite("ANTENNE_SOCLE", 0.08, 0.06, 0.02, (0.18, yc, z1 + 0.01), M["chrome_noir"], racine, biseau=0.003)
    for k, h in enumerate((0.16, 0.11, 0.07)):
        x = 0.16 + k * 0.022
        cylindre("ANTENNE_%d" % k, 0.003, h, (x, yc, z1 + 0.02), M["chrome_noir"], racine, segments=8)
        sphere("ANTENNE_LED_%d" % k, 0.006, (x, yc, z1 + 0.02 + h), M["neon_magenta"] if k % 2 else M["neon_cyan"], racine, seg=12, anneaux=8)
    g, _ = dc.panneau("ENSEIGNE_FRONTON", (-0.05, yc + 0.02), (-0.05, yc - 0.1), 0.24, z1 + 0.035, 0.09, "ville", M, racine)
    for sx in (-1, 1):
        cylindre("ENSEIGNE_PIED_%d" % (sx + 1), 0.004, 0.04, (-0.05 + sx * 0.12, yc + 0.03, z1), M["chrome_noir"], racine, segments=10)
    dc.drone("DRONE_FRONTON", (-0.20, y0 - 0.06, z1 + 0.09), M, racine, echelle=2.2)
    dc.cable("DRONE_FRONTON_CABLE", (-0.20, y0 - 0.06, z1 + 0.07), (-0.24, y0 + 0.03, z1 + 0.002), 0.01, 0.0012, M["carbone"], racine)


def jouets_plateau(P, M):
    for nom, pts, cellule in (("PANNEAU_RAMPE_G", RAMPE_G_PTS, "jackpot"), ("PANNEAU_RAMPE_D", RAMPE_D_PTS, "hack")):
        g, poteaux = dc.panneau(nom, pts[0], pts[1], 0.062, 0.050, 0.024, cellule, M, P)
        for k, (x, y) in enumerate(poteaux):
            col_poteau("COL_%s_%d" % (nom, k), x, y, 0.0032, P)
    dc.noyau("NOYAU", NOYAU, R_NOYAU, M, P)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        col_poteau("COL_NOYAU_PYLONE_%d" % k, NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012), 0.0035, P)
    for k, (r, z, m) in enumerate(((0.027, 0.048, M["neon_cyan"]), (0.021, 0.058, M["neon_magenta"]))):
        a = vide("NOYAU_ANNEAU_%d" % (k + 1), (NOYAU[0], NOYAU[1], z), P)
        tore("NOYAU_ANNEAU_%d_TORE" % (k + 1), r, 0.0013, (0, 0, 0), m, a, seg=48, seg2=8)
        for j in range(4):
            aa = j * math.pi / 2
            sphere("NOYAU_ANNEAU_%d_NOEUD_%d" % (k + 1, j), 0.0022, (r * math.cos(aa), r * math.sin(aa), 0), M["blindage"], a, seg=10, anneaux=6)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        px, py = NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012)
        dp.tube("NOYAU_BRAS_%d" % k, [(px, py, 0.019), (px - math.cos(a) * 0.008, py - math.sin(a) * 0.008, 0.044), (NOYAU[0] + math.cos(a) * 0.027, NOYAU[1] + math.sin(a) * 0.027, 0.048)], 0.0011, M["chrome_noir"], P, seg=6)
    cylindre("TETE_IA_POTEAU", 0.004, 0.040, (TETE_IA[0], TETE_IA[1], 0.0), M["chrome_noir"], P, segments=12)
    col_poteau("COL_TETE_IA", TETE_IA[0], TETE_IA[1], 0.0055, P)
    dc.tete_ia("IA", (TETE_IA[0], TETE_IA[1], 0.052), math.radians(10), M, P, echelle=1.15)
    dc.drone("DRONE", (0.262, 1.072, 0.062), M, P, echelle=1.0)
    dp.tube("DRONE_BRAS", [(0.262, 1.078, 0.056), (0.285, 1.10, 0.07), (0.298, 1.12, 0.07)], 0.0016, M["chrome_noir"], P, seg=8)
    rc = W_PF / 2 + 0.012
    hors_arche = lambda x, y: (x ** 2 + (y - gf.CENTRE_ARCHE[1]) ** 2) > rc ** 2 and y > gf.CENTRE_ARCHE[1]
    dc.immeubles("VILLE_G", -0.298, -0.12, 0.99, 1.148, M, P, graine=7, hmax=0.075, emprise=hors_arche)
    dc.immeubles("VILLE_D", 0.13, 0.298, 0.99, 1.148, M, P, graine=9, hmax=0.05, emprise=lambda x, y: hors_arche(x, y) and not (x > 0.235 and y > 1.04))
    dc.cable("CABLE_TETE_1", (TETE_IA[0] - 0.004, TETE_IA[1] + 0.002, 0.045), (-0.040, 0.812, 0.072), 0.008, 0.0011, M["carbone"], P)
    dc.cable("CABLE_TETE_2", (TETE_IA[0] + 0.004, TETE_IA[1] + 0.004, 0.045), (0.082, 0.83, 0.07), 0.01, 0.0011, M["neon_magenta"], P)


def textes(P, M):
    B = M["blanc_texte"]
    texte("TEXTE_TITRE_1", TITRE_1, 0.020, (0.140, 0.505, 0.0003), M["logo"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.017, (0.140, 0.478, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_LOCK", "CHAMBRE FORTE", 0.0050, (-0.030, 0.570, 0.0003), B, P)
    texte("TEXTE_TERMINAL", "TERMINAL", 0.0055, (0.118, 0.622, 0.0003), B, P, rot=(0, 0, angle_vers(0.122, 0.640, 0.145, 0.700)))
    texte("TEXTE_PORT", "PORT", 0.0055, (-0.150, 0.392, 0.0003), B, P)
    texte("TEXTE_TIR", "SHOOT AGAIN", 0.0072, (CX, 0.208, 0.0003), B, P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0060, (CX, 0.361, 0.0003), B, P)
    texte("TEXTE_RAMPE_G", "RAMPE", 0.0085, (-0.112, 0.300, 0.0003), B, P, rot=(0, 0, math.pi / 2 + 0.2))
    texte("TEXTE_RAMPE_D", "RAMPE", 0.0085, (0.090, 0.320, 0.0003), B, P, rot=(0, 0, math.pi / 2 - 0.04))
    texte("TEXTE_ORBITE_G", "ORBITE", 0.0075, (-0.2765, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE_D", "ORBITE", 0.0075, (0.2350, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_KICKBACK", "KICKBACK", 0.0058, (KICKBACK_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_REINJECTION", "REINJECT", 0.0058, (REINJECTION_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_NOYAU", "NOYAU", 0.0060, (NOYAU[0], NOYAU[1] - 0.040, 0.0003), B, P)
    for i, c in enumerate("NEO"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, (COULOIRS_X[i], 0.993, 0.0003), B, P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.280), (CX - 0.01, 0.302), (CX + 0.01, 0.302), (CX + 0.03, 0.280))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0052, (x, y - 0.0122, 0.0003), B, P)
    noir = mat("texte_noir", (0.01, 0.01, 0.015), rugo=0.4)
    for k, (x, y) in enumerate(lettres_hacker()):
        texte("TEXTE_HACKER_%d" % (k + 1), "HACKER"[k], 0.0100, (x, y - 0.0036, 0.0006), noir, P)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
