import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import generer_flipper as gf
import generer_cyber as gc
import decor_pirate as dp
import decor_cyber as dc
import decor_inca as di
import atlas_inca as ai
import police_dmd
from generer_flipper import (mat, vide, boite, prisme, cylindre, tore, sphere, texte, objet_bm, sauver_image, courbe,
                             convertir, profil_courbe, bm_prisme, forme_fleche, forme_cercle, arche_points, poteau, fbm)

dc.atlas_cyber = ai
gc.atlas_cyber = ai

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "inca.glb")
TITRE_1 = "MACHU"
TITRE_2 = "PICCHU"
ID = "inca"
SALLE = "generer_salle_inca"

W_PF, L_PF, CX, X_LANCEUR = gc.W_PF, gc.L_PF, gc.CX, gc.X_LANCEUR
RAYON_BILLE = gc.RAYON_BILLE
NOYAU, R_NOYAU = gc.NOYAU, gc.R_NOYAU
TETE_IA = gc.TETE_IA
CENTRE = (-0.009, 0.85)
R_PONT = 0.205


def _arc(theta, z):
    a = math.radians(theta)
    return (round(CENTRE[0] + R_PONT * math.cos(a), 4), round(CENTRE[1] + R_PONT * math.sin(a), 4), z)


MEGA_PTS = [(-0.125, 0.500, 0.0), (-0.131, 0.535, 0.0035), (-0.150, 0.620, 0.026), (-0.165, 0.740, 0.050), (-0.180, 0.850, 0.064),
            (-0.186, 0.925, 0.069), _arc(137, 0.064), _arc(117, 0.057), _arc(90, 0.054), _arc(63, 0.056),
            _arc(43, 0.060), _arc(24, 0.064), (0.200, 0.860, 0.064)]
MEGA_FIL = [(0.200, 0.860, 0.064), (0.226, 0.740, 0.058), (0.232, 0.600, 0.050), (0.222, 0.500, 0.038),
            (0.205, 0.440, 0.020), (0.199, 0.400, 0.008)]
TEMPLE_PTS = [(0.075, 0.530, 0.0), (0.078, 0.640, 0.025), (0.085, 0.760, 0.050), (0.094, 0.850, 0.060), (0.097, 0.890, 0.061)]
FIN_TEMPLE = TEMPLE_PTS[-1]
CAPTEUR_TEMPLE = (FIN_TEMPLE[0], FIN_TEMPLE[1] - 0.012, FIN_TEMPLE[2] + 0.0015)
SOMMET_PONT = _arc(90, 0.054)

TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.02),
    "rampe_or": ((1.0, 0.85, 0.55), 0.07),
    "rampe_jade": ((0.6, 1.0, 0.85), 0.07),
    "tube_verre": ((0.9, 0.97, 1.0), 0.08),
}

OR = (1.0, 0.72, 0.1)
TURQ = (0.1, 0.85, 0.8)
ROUGE = (1.0, 0.15, 0.08)
VERT = (0.4, 1.0, 0.3)
CREME = (1.0, 0.9, 0.7)
ORANGE = (1.0, 0.45, 0.05)
ROSE = (1.0, 0.35, 0.45)

CORRESPONDANCE = {gc.CYAN: TURQ, gc.MAGENTA: OR, gc.JAUNE: ORANGE, gc.VIOLET: ROSE, gc.VERT: VERT, gc.ROUGE: ROUGE,
                  gc.ORANGE: ORANGE, (1.0, 0.2, 0.5): ROUGE}
INSERTS = [(n, f, x, y, s, r, CORRESPONDANCE.get(c, c)) for n, f, x, y, s, r, c in gc.INSERTS]
INSERTS = [(n.replace("HACKER", "CONDOR"), f, x, y, s, r, c) for n, f, x, y, s, r, c in INSERTS]
LUMIERES = [
    ("LUMIERE_SLING_G_FFB040", CX - 0.15, 0.300, (1.0, 0.7, 0.25)),
    ("LUMIERE_SLING_D_30E0D0", CX + 0.15, 0.300, (0.2, 0.9, 0.8)),
    ("LUMIERE_BUMPERS_FFA030", -0.045, 0.905, (1.0, 0.65, 0.2)),
    ("LUMIERE_COULOIRS_FFD070", -0.060, 1.050, (1.0, 0.82, 0.45)),
    ("LUMIERE_NOYAU_FFB020", NOYAU[0], NOYAU[1], (1.0, 0.7, 0.15)),
    ("LUMIERE_TERMINAL_FF6020", 0.150, 0.720, (1.0, 0.4, 0.12)),
    ("LUMIERE_CHAMBRE_30E0D0", -0.060, 0.700, (0.2, 0.9, 0.8)),
    ("LUMIERE_BAS_FFE0B0", CX, 0.210, (1.0, 0.88, 0.7)),
    ("LUMIERE_ORBITE_G_FFC040", -0.275, 0.700, (1.0, 0.75, 0.25)),
    ("LUMIERE_ORBITE_D_FFC040", 0.235, 0.700, (1.0, 0.75, 0.25)),
    ("LUMIERE_PONT_FFC060", SOMMET_PONT[0], SOMMET_PONT[1] - 0.04, (1.0, 0.78, 0.4)),
]
BILLES_RENDU = gc.BILLES_RENDU
LETTRES = "CONDOR"


def _pil_float(img):
    return np.asarray(img.convert("RGB")).astype(np.float32) / 255.0


def texture_plateau():
    E = 2
    W = 2048 * E
    H = int(W * L_PF / W_PF)
    k = W / W_PF

    def P(x, y):
        return ((x + W_PF / 2) * k, (L_PF - y) * k)

    def R(r):
        return r * k

    img = Image.fromarray(maconnerie_inca(W // E, H // E)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    panorama_inca(img, W, H, P, R, rng)
    d = ImageDraw.Draw(img)
    for x0 in (-W_PF / 2 + 0.001, X_LANCEUR - 0.0135):
        tocapus(d, P(x0, 0.0)[0], P(0, 0.47)[1], P(0, 0.06)[1], R(0.012), rng)
    fx, fy = P(CX, 0.27)
    rayons_inti(d, fx, fy, R(0.205), R(0.10))
    anneau_tocapus(d, fx, fy, R(0.172), R(0.016), rng)
    for r in (0.155, 0.189):
        d.ellipse([fx - R(r), fy - R(r), fx + R(r), fy + R(r)], outline=ai.NUIT, width=int(R(0.003)))
    ai.soleil(d, fx, fy, R(0.085), 24, (255, 200, 60), (230, 140, 40), True)
    for sx in (-1, 1):
        ai.lama(d, *P(CX + sx * 0.212, 0.432), R(0.030), laine=(255, 205, 70), tapis=(170, 40, 40))
    for y0 in (0.090, 0.462):
        ai.bande_andine(d, 0, P(0, y0)[1], W, R(0.014), (150, 50, 30), (255, 200, 60), (245, 232, 205), pas=R(0.022))
    cx, cy = P(*NOYAU)
    ai.chakana(d, cx, cy, R(0.062), (40, 130, 125), (230, 180, 60))
    for k2, (x, y) in enumerate(gc.lettres_hacker()):
        px, py = P(x, y)
        d.ellipse([px - R(0.014), py - R(0.014), px + R(0.014), py + R(0.014)], fill=(60, 30, 25), outline=(255, 200, 60), width=6)
    tx0, tx1 = P(-0.089, 0.628), P(0.017, 0.603)
    d.rectangle([*tx0, *tx1], fill=(150, 50, 30))
    ai.bande_andine(d, tx0[0], tx0[1] + R(0.004), tx1[0], R(0.017), (150, 50, 30), (255, 200, 60), (245, 232, 205), pas=R(0.018))
    l0, l1 = P(X_LANCEUR, gc.HAUT_LANCEUR), P(W_PF / 2, 0.0)
    d.rectangle([*l0, *l1], fill=(60, 30, 25))
    for j in range(40):
        y = 0.02 + j * 0.021
        ai.chakana(d, (l0[0] + l1[0]) / 2, P(0, y)[1], R(0.008), (255, 200, 60))
    for pts, c in ((gc.GUIDE_G, (255, 200, 60)), (gc.GUIDE_D, (40, 190, 180))):
        dec = [P(p[0] + (0.012 if pts is gc.GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        d.line(dec, fill=c, width=int(R(0.004)), joint="curve")
    for s, c in ((gc.SLING_G, (230, 120, 40)), (gc.SLING_D, (40, 170, 160))):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [P(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        d.polygon(grand, fill=c, outline=ai.NUIT, width=8)
    for bx, by in gc.BUMPERS:
        px, py = P(bx, by)
        ai.soleil(d, px, py, R(0.034), 16, (255, 210, 80), (220, 140, 40), False)
    d.line([P(*p) for p in arche_points(72, 0.02)], fill=(150, 50, 30), width=int(R(0.003)))
    for x in gc.SEPARATEURS_X:
        d.line([P(x, 1.025), P(x, 1.085)], fill=ai.NUIT, width=int(R(0.004)))
    for x, c in ((gc.KICKBACK_X, (255, 140, 30)), (gc.REINJECTION_X, (40, 190, 180))):
        d.rectangle([*P(x - 0.018, 0.24), *P(x + 0.018, 0.06)], outline=c, width=int(R(0.0025)))
    pont = [P(*_arc(t, 0)[:2]) for t in range(150, 19, -5)]
    d.line(pont, fill=(255, 220, 120), width=int(R(0.002)))
    for nom, forme, x, y, s, rot, coul in INSERTS:
        c8 = tuple(int(255 * v) for v in coul)
        if forme == "fleche":
            pts = [P(*p) for p in forme_fleche(x, y, s * 1.35, rot)]
            d.polygon(pts, fill=ai.NUIT)
            d.line(pts + [pts[0]], fill=c8, width=int(R(0.0018)))
        else:
            r = R(s * 1.6)
            px, py = P(x, y)
            d.ellipse([px - r, py - r, px + r, py + r], fill=ai.NUIT)
            d.ellipse([px - r * 0.86, py - r * 0.86, px + r * 0.86, py + r * 0.86], outline=c8, width=int(R(0.0014)))
    img = img.resize((W // E, H // E), Image.LANCZOS)
    arr = _pil_float(img)
    h2, w2 = arr.shape[:2]
    grain = (fbm(h2, w2, 6, 399, 2) - 0.5) * 0.05
    taches = (fbm(h2, w2, 200, 401, 4) - 0.5) * 0.06
    arr += (grain + taches)[..., None]
    yy = np.linspace(L_PF, 0, h2, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, w2, dtype=np.float32)[None, :]
    bord = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    arr *= (0.6 + 0.4 * np.clip(bord / 0.03, 0, 1))[..., None]
    gris = arr.mean(axis=2, keepdims=True)
    arr = gris + (arr - gris) * 1.3
    arr = 0.5 + (arr - 0.5) * 1.12
    return sauver_image("plateau_inca", np.clip(arr, 0, 1))


def maconnerie_inca(w, h, graine=11):
    """Pierres polygonales incas (cellules de Voronoi) avec joints sombres, en uint8."""
    rng = np.random.default_rng(graine)
    pas = w / (W_PF / 0.034)
    nx, ny = int(w / pas) + 3, int(h / pas) + 3
    germes = (np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1) + rng.uniform(0.1, 0.9, (ny, nx, 2))) * pas
    teinte = rng.uniform(-1, 1, (ny, nx))
    chaud = rng.uniform(0, 1, (ny, nx))
    out = np.zeros((h, w, 3), np.uint8)
    xs = np.arange(w, dtype=np.float32)
    for y0 in range(0, h, 256):
        ys = np.arange(y0, min(h, y0 + 256), dtype=np.float32)
        X, Y = np.meshgrid(xs, ys)
        cx, cy = (X / pas).astype(int), (Y / pas).astype(int)
        f1 = np.full(X.shape, 1e9, np.float32)
        f2 = np.full(X.shape, 1e9, np.float32)
        id1 = np.zeros(X.shape + (2,), int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                gx, gy = np.clip(cx + dx, 0, nx - 1), np.clip(cy + dy, 0, ny - 1)
                g = germes[gy, gx]
                dist = np.hypot(g[..., 0] - X, g[..., 1] - Y)
                plus_pres = dist < f1
                f2 = np.where(plus_pres, f1, np.minimum(f2, dist))
                f1 = np.where(plus_pres, dist, f1)
                id1[plus_pres] = np.stack([gy, gx], -1)[plus_pres]
        t = teinte[id1[..., 0], id1[..., 1]][..., None]
        c = chaud[id1[..., 0], id1[..., 1]][..., None]
        base = np.array([150, 132, 108], np.float32) * (1 - c) + np.array([182, 140, 96], np.float32) * c
        col = base * (1 + 0.13 * t)
        joint = np.clip((f2 - f1) / (pas * 0.07), 0, 1)[..., None]
        relief = np.clip((f2 - f1) / (pas * 0.35), 0, 1)[..., None]
        col = col * (0.80 + 0.20 * relief)
        col = col * joint + np.array([48, 36, 30], np.float32) * (1 - joint)
        out[y0:y0 + len(ys)] = np.clip(col, 0, 255).astype(np.uint8)
    return out


def tocapus(d, x0, y0, y1, taille, rng):
    """Colonne de carrés tocapu (motifs géométriques incas)."""
    y = y0
    while y + taille <= y1:
        tocapu(d, x0, y, taille, int(rng.integers(0, 6)), int(rng.integers(0, 4)))
        y += taille


COULEURS_TOCAPU = [((170, 30, 35), (255, 196, 40)), ((28, 18, 22), (30, 170, 165)), ((255, 196, 40), (170, 30, 35)),
                   ((30, 120, 115), (245, 232, 205))]


def tocapu(d, x, y, t, motif, couleur):
    fond, trait = COULEURS_TOCAPU[couleur % 4]
    d.rectangle([x, y, x + t, y + t], fill=fond, outline=ai.NUIT, width=max(2, int(t * 0.06)))
    m, u = t * 0.18, t / 6
    ep = max(2, int(t * 0.08))
    if motif == 0:
        d.line([(x + m, y + m), (x + t - m, y + t - m)], fill=trait, width=ep * 2)
        d.line([(x + t - m, y + m), (x + m, y + t - m)], fill=trait, width=ep * 2)
    elif motif == 1:
        ai.chakana(d, x + t / 2, y + t / 2, t * 0.36, trait)
    elif motif == 2:
        for k in range(3):
            d.rectangle([x + m + k * t * 0.1, y + m + k * t * 0.1, x + t - m - k * t * 0.1, y + t - m - k * t * 0.1], outline=trait if k % 2 == 0 else ai.NUIT, width=ep)
    elif motif == 3:
        d.polygon([(x + t / 2, y + m), (x + t - m, y + t / 2), (x + t / 2, y + t - m), (x + m, y + t / 2)], fill=trait, outline=ai.NUIT)
    elif motif == 4:
        marches = [(x + m, y + t - m)]
        for k in range(4):
            marches += [(x + m + k * u, y + t - m - (k + 1) * u), (x + m + (k + 1) * u, y + t - m - (k + 1) * u)]
        marches += [(x + t - m, y + t - m)]
        d.polygon(marches, fill=trait, outline=ai.NUIT)
    else:
        for i in range(2):
            for j in range(2):
                d.rectangle([x + m + i * t * 0.34, y + m + j * t * 0.34, x + m + i * t * 0.34 + t * 0.26, y + m + j * t * 0.34 + t * 0.26],
                            fill=trait if (i + j) % 2 == 0 else ai.NUIT)


def anneau_tocapus(d, cx, cy, r, t, rng):
    n = int(2 * math.pi * r / (t * 1.08))
    for k in range(n):
        a = 2 * math.pi * k / n
        tocapu(d, cx + math.cos(a) * r - t / 2, cy + math.sin(a) * r - t / 2, t, k % 6, (k // 2) % 4)


def rayons_inti(d, cx, cy, r, r0):
    n = 32
    for k in range(n):
        a1, a2 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        c = (196, 60, 34) if k % 2 == 0 else (232, 150, 40)
        d.polygon([(cx + math.cos(a1) * r0, cy + math.sin(a1) * r0), (cx + math.cos(a1) * r, cy + math.sin(a1) * r),
                   (cx + math.cos(a2) * r, cy + math.sin(a2) * r), (cx + math.cos(a2) * r0, cy + math.sin(a2) * r0)], fill=c)


def maison_inca(d, x, base, w, h, toit=True):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(170, 160, 140), outline=ai.NUIT, width=max(2, int(w * 0.05)))
    d.polygon([(x - w * 0.12, base), (x - w * 0.09, base - h * 0.55), (x + w * 0.09, base - h * 0.55), (x + w * 0.12, base)], fill=ai.NUIT)
    for i in range(3):
        yy = base - h * (0.25 + i * 0.25)
        d.line([(x - w / 2, yy), (x + w / 2, yy)], fill=(120, 110, 95), width=max(1, int(w * 0.03)))
    if toit:
        d.polygon([(x - w * 0.62, base - h), (x, base - h * 2.0), (x + w * 0.62, base - h)], fill=(205, 160, 70), outline=ai.NUIT)
        for i in range(1, 5):
            d.line([(x - w * 0.62 + i * w * 0.25, base - h), (x, base - h * 2.0)], fill=(160, 115, 45), width=max(1, int(w * 0.03)))


def panorama_inca(img, W, H, P, R, rng):
    """Ciel à l'aube, Andes enneigées, Huayna Picchu et la citadelle en terrasses (moitié haute du plateau)."""
    y_bas = P(0, 0.475)[1]
    pano = Image.new("RGB", (W, int(y_bas)))
    d = ImageDraw.Draw(pano)
    yh = P(0, 0.80)[1]
    ai.degrade(d, 0, 0, W, yh * 0.55, (22, 30, 88), (120, 70, 140))
    ai.degrade(d, 0, yh * 0.55, W, yh, (120, 70, 140), (255, 170, 90))
    ai.degrade(d, 0, yh, W, y_bas, (255, 170, 90), (255, 210, 140))
    sx, sy = P(0.17, 0.80)
    for k in range(18):
        a1, a2 = math.pi + k * math.pi / 18, math.pi + (k + 0.5) * math.pi / 18
        d.polygon([(sx, sy), (sx + math.cos(a1) * W, sy + math.sin(a1) * W), (sx + math.cos(a2) * W, sy + math.sin(a2) * W)], fill=(255, 190, 110))
    ai.degrade(d, 0, 0, W, yh * 0.30, (22, 30, 88), (60, 50, 120))
    d.ellipse([sx - R(0.07), sy - R(0.07), sx + R(0.07), sy + R(0.07)], fill=(255, 225, 120), outline=(255, 160, 60), width=int(R(0.004)))
    for k in range(40):
        x, y = rng.uniform(0, W), rng.uniform(0, yh * 0.22)
        r = rng.uniform(3, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 220))
    # Andes enneigées au loin
    pts = [(0, yh)]
    x = 0.0
    while x < W:
        pts.append((x, yh - R(rng.uniform(0.04, 0.13))))
        x += R(rng.uniform(0.035, 0.07))
    pts.append((W, yh))
    d.polygon(pts, fill=(118, 112, 160))
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        if py < yh - R(0.08):
            d.polygon([(px, py), (px - R(0.016), py + R(0.025)), (px - R(0.004), py + R(0.02)), (px + R(0.004), py + R(0.028)), (px + R(0.014), py + R(0.022))], fill=(245, 240, 250))
    # crête intermédiaire
    pts2 = [(0, P(0, 0.70)[1])]
    x = 0.0
    while x < W:
        pts2.append((x, P(0, rng.uniform(0.76, 0.82))[1]))
        x += R(rng.uniform(0.05, 0.09))
    pts2.append((W, P(0, 0.70)[1]))
    d.polygon(pts2, fill=(70, 88, 110))
    # brume
    brume = Image.new("L", pano.size, 0)
    db = ImageDraw.Draw(brume)
    for k in range(26):
        x, y = rng.uniform(-0.05, 1.05) * W, P(0, rng.uniform(0.74, 0.80))[1]
        rx, ry = R(rng.uniform(0.04, 0.09)), R(rng.uniform(0.008, 0.016))
        db.ellipse([x - rx, y - ry, x + rx, y + ry], fill=150)
    pano.paste((250, 235, 235), (0, 0), brume)
    # Huayna Picchu (pic pointu) et Machu Picchu (montagne de gauche)
    for pts3, c, c2 in (([(-0.30, 0.70), (-0.27, 0.86), (-0.24, 0.93), (-0.21, 0.95), (-0.17, 0.90), (-0.11, 0.80), (-0.05, 0.70)], (48, 96, 58), (34, 72, 44)),
                        ([(-0.06, 0.68), (0.00, 0.80), (0.04, 0.95), (0.08, 1.08), (0.10, 1.12), (0.125, 1.10), (0.15, 1.02), (0.19, 0.88), (0.25, 0.76), (0.30, 0.70)], (40, 110, 60), (26, 80, 44))):
        poly = [P(*p) for p in pts3]
        d.polygon(poly, fill=c, outline=ai.NUIT)
        for k in range(1, len(pts3) - 1):
            d.line([P(*pts3[k]), P(pts3[k][0] + 0.02, pts3[k][1] - 0.09)], fill=c2, width=int(R(0.004)))
    for k in range(9):
        y = 0.80 + k * 0.025
        d.line([P(0.035 + k * 0.006, y), P(0.075 + k * 0.004, y + 0.004)], fill=(120, 160, 90), width=int(R(0.0025)))
    # selle de la citadelle
    selle = [P(-0.30, 0.70), P(-0.20, 0.735), P(-0.05, 0.745), P(0.10, 0.735), P(0.30, 0.71), P(0.30, 0.475), P(-0.30, 0.475)]
    d.polygon(selle, fill=(88, 140, 70))
    # terrasses en cascade
    for k in range(10):
        y = 0.70 - k * 0.022
        haut = [P(-0.30, y + 0.006 * math.sin(k)), P(-0.15, y + 0.012), P(0.0, y + 0.014), P(0.15, y + 0.010), P(0.30, y)]
        bas = [P(0.30, y - 0.016), P(0.15, y - 0.006), P(0.0, y - 0.004), P(-0.15, y - 0.006), P(-0.30, y - 0.016 + 0.006 * math.sin(k))]
        vert = (70 + (k % 2) * 30, 130 + (k % 2) * 25, 60)
        d.polygon(haut + bas, fill=vert)
        d.line(haut, fill=(150, 140, 120), width=int(R(0.004)))
        d.line([(p[0], p[1] + R(0.003)) for p in haut], fill=(70, 60, 50), width=int(R(0.0015)))
    # escalier central
    for k in range(18):
        y = 0.49 + k * 0.012
        d.rectangle([*P(0.050 - 0.010, y + 0.006), *P(0.050 + 0.010, y)], fill=(165, 155, 135), outline=ai.NUIT)
    # quartiers de maisons, place, temple du soleil
    d.polygon([P(-0.17, 0.735), P(0.03, 0.74), P(0.03, 0.705), P(-0.17, 0.70)], fill=(120, 175, 90), outline=(150, 140, 120))
    for rang, (y, xs) in enumerate(((0.745, (-0.27, -0.245, -0.22, -0.195, 0.06, 0.085, 0.11, 0.135, 0.16)),
                                     (0.718, (-0.285, -0.26, -0.235, 0.075, 0.10, 0.125, 0.15, 0.175)),
                                     (0.690, (-0.27, -0.245, 0.09, 0.115, 0.14)))):
        for x in xs:
            maison_inca(d, *P(x, y), R(0.019), R(0.012), toit=(rang + int(x * 100)) % 3 != 0)
    tx, ty = P(-0.075, 0.745)
    d.rectangle([tx - R(0.035), ty - R(0.006), tx + R(0.035), ty], fill=(150, 140, 120), outline=ai.NUIT)
    d.chord([tx - R(0.024), ty - R(0.050), tx + R(0.024), ty + R(0.002)], 180, 360, fill=(190, 180, 160), outline=ai.NUIT, width=int(R(0.0015)))
    d.rectangle([tx - R(0.024), ty - R(0.026), tx + R(0.024), ty - R(0.006)], fill=(190, 180, 160), outline=ai.NUIT)
    for k in range(3):
        d.polygon([(tx - R(0.015) + k * R(0.012), ty - R(0.020)), (tx - R(0.011) + k * R(0.012), ty - R(0.020)),
                   (tx - R(0.010) + k * R(0.012), ty - R(0.012)), (tx - R(0.016) + k * R(0.012), ty - R(0.012))], fill=ai.NUIT)
    ix, iy = P(-0.14, 0.76)
    d.polygon([(ix - R(0.012), iy), (ix + R(0.012), iy), (ix + R(0.006), iy - R(0.008)), (ix + R(0.003), iy - R(0.020)), (ix - R(0.004), iy - R(0.014)), (ix - R(0.006), iy - R(0.008))], fill=(200, 190, 170), outline=ai.NUIT)
    for x, y, h in ((-0.12, 0.712, 0.012), (-0.03, 0.716, 0.010), (0.20, 0.60, 0.012), (-0.22, 0.58, 0.011)):
        ai.lama(d, *P(x, y), R(h), laine=(245, 232, 205), tapis=(190, 40, 40))
    for x, y, e in ((-0.20, 1.00, 0.07), (0.20, 0.97, 0.055), (-0.02, 1.08, 0.04), (0.24, 0.62, 0.05)):
        ai.condor(d, *P(x, y), R(e))
    masque = Image.new("L", pano.size, 255)
    dm = ImageDraw.Draw(masque)
    y0 = P(0, 0.50)[1]
    for i in range(int(y_bas - y0)):
        dm.line([(0, y0 + i), (W, y0 + i)], fill=int(255 * (1 - i / (y_bas - y0))))
    img.paste(pano, (0, 0), masque)


def texture_flanc():
    W, H = 2048, 768
    img = Image.new("RGB", (W, H), ai.CREME)
    d = ImageDraw.Draw(img)
    ai.degrade(d, 0, 0, W, H, (240, 170, 90), (160, 60, 40))
    for k, nom in enumerate(["ville", "puce", "visage", "danger"]):
        cel = ai._cellule(nom, 512).resize((420, 420), Image.LANCZOS)
        img.paste(cel, (60 + k * 500, 150))
    ai.bande_andine(d, 0, 0, W, 90, (120, 40, 25), (255, 200, 60), (245, 232, 205), pas=120)
    ai.bande_andine(d, 0, H - 90, W, 90, (120, 40, 25), (255, 200, 60), (245, 232, 205), pas=120)
    return sauver_image("flanc_inca", _pil_float(img))


def texture_fronton():
    W, H = 1092, 1024
    img = Image.new("RGB", (W, H), (30, 20, 30))
    d = ImageDraw.Draw(img)
    ai.degrade(d, 0, 0, W, H * 0.75, (40, 60, 120), (250, 160, 80))
    ai.soleil(d, W * 0.80, H * 0.60, 85, 24, (255, 210, 80), (235, 150, 40), True)
    ai.montagnes(d, W, int(H * 0.72), 31, ((110, 120, 140), (80, 95, 100)))
    ai.machu_picchu(d, W, W * 0.30, H * 0.98, 0.9)
    ai.condor(d, W * 0.22, H * 0.58, 260)
    ai.condor(d, W * 0.62, H * 0.66, 150)
    ai.lama(d, W * 0.86, H * 0.90, 190)
    ai.bande_andine(d, 0, H - 60, W, 60, (120, 40, 25), (255, 200, 60), (245, 232, 205), pas=80)
    d.rectangle([5, 5, W - 5, H - 5], outline=(220, 160, 40), width=14)
    return sauver_image("fronton_inca", _pil_float(img))


def texture_tablier():
    W, H = 1024, 256
    img = Image.new("RGB", (W, H), (120, 40, 25))
    d = ImageDraw.Draw(img)
    ai.bande_andine(d, 0, 0, W, H * 0.3, (120, 40, 25), (255, 200, 60), (245, 232, 205), pas=70)
    ai.bande_andine(d, 0, H * 0.7, W, H * 0.3, (120, 40, 25), (255, 200, 60), (245, 232, 205), pas=70)
    for k in range(9):
        ai.chakana(d, 60 + k * 112, H * 0.5, 22, (40, 170, 160))
    return sauver_image("tablier_inca", _pil_float(img))


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for k in range(10):
        x = (k * 37) % W
        y = (k * 11) % 22 + 8
        grille[y][x] = (1.0, 0.7, 0.2)
    s = "CITE D'OR"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 3, (1.0, 0.7, 0.15), 2)
    s = "7,415,200"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s)) // 2, 21, (1.0, 0.85, 0.4))
    C = 8
    img = np.zeros((H * C, W * C, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    dd = np.sqrt((xx - C / 2 + 0.5) ** 2 + (yy - C / 2 + 0.5) ** 2)
    pt = np.clip((C * 0.42 - dd) / 1.0, 0, 1)[..., None]
    for y in range(H):
        for x in range(W):
            c = np.array(grille[y][x], np.float32)
            if c.sum() == 0:
                c = np.array((0.03, 0.018, 0.01), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_inca", img)


def materiaux():
    tex = {
        "pf": texture_plateau(), "flanc": texture_flanc(), "fronton": texture_fronton(),
        "tablier": texture_tablier(), "carte": gf.texture_carte(), "grille": gf.texture_grille(),
        "ecran": texture_ecran(), "atlas": ai.texture_atlas(),
    }
    return {
        "plateau": mat("plateau_inca", rugo=0.25, coat=1.0, image=tex["pf"]),
        "bois": mat("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": mat("bois_andin", (0.16, 0.05, 0.025), metal=0.0, rugo=0.35, coat=0.8),
        "flanc": mat("flanc_inca", rugo=0.3, coat=0.8, image=tex["flanc"], image_emission=True, force=0.15),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("bronze_satine", (0.62, 0.45, 0.25), metal=1.0, rugo=0.3),
        "chrome_noir": mat("bronze_sombre", (0.08, 0.05, 0.03), metal=0.6, rugo=0.3, coat=0.5),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.025), metal=0.7, rugo=0.42),
        "anodise": mat("anodise_or", (0.8, 0.55, 0.15), metal=1.0, rugo=0.22),
        "caoutchouc": mat("caoutchouc_blanc", (0.75, 0.74, 0.72), rugo=0.7),
        "caoutchouc_noir": mat("caoutchouc_terre", (0.35, 0.08, 0.03), rugo=0.75),
        "plastique_blanc": mat("plastique_creme", (0.85, 0.78, 0.62), rugo=0.25),
        "batte": mat("batte_blanche", (0.92, 0.93, 0.95), rugo=0.2),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_or", (1.0, 0.8, 0.45), rugo=0.03, alpha=0.32),
        "rampe_m": mat("rampe_jade", (0.5, 1.0, 0.8), rugo=0.03, alpha=0.32),
        "tube_verre": mat("tube_verre", (0.8, 0.95, 1.0), rugo=0.02, alpha=0.2),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": mat("or_brillant", (1.0, 0.75, 0.2), metal=1.0, rugo=0.15, emission=(1.0, 0.6, 0.1), force=1.2),
        "blanc_texte": mat("encre_brune", (0.03, 0.012, 0.006), rugo=0.4),
        "tablier": mat("tablier_inca", rugo=0.4, image=tex["tablier"], image_emission=True, force=0.3),
        "carte": mat("carte_regles", rugo=0.6, image=tex["carte"]),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex["grille"]),
        "fronton": mat("fronton_inca", image=tex["fronton"], image_emission=True, force=1.1, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex["ecran"], image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_inca", (1.0, 0.7, 0.1), metal=0.5, rugo=0.2, emission=(1.0, 0.55, 0.05), force=1.6),
        "cible": mat("cible_pierre", (0.55, 0.5, 0.42), rugo=0.6, emission=(0.4, 0.3, 0.1), force=0.15),
        "tombante": mat("idole_or", (1.0, 0.7, 0.2), metal=1.0, rugo=0.2, emission=(1.0, 0.5, 0.05), force=0.3),
        "bumper_corps": mat("bumper_pierre", (0.42, 0.38, 0.32), rugo=0.7),
        "bumper_rouge": mat("chapeau_soleil", (1.0, 0.65, 0.15), rugo=0.12, alpha=0.93, emission=(1.0, 0.55, 0.1), force=5.0),
        "bumper_bleu": mat("chapeau_jade", (0.15, 0.9, 0.75), rugo=0.12, alpha=0.93, emission=(0.1, 0.85, 0.7), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.4), rugo=0.15, emission=(0.1, 1.0, 0.4), force=2.0),
        "bouton_bleu": mat("bouton_or", (1.0, 0.7, 0.2), rugo=0.15, alpha=0.9, emission=(1.0, 0.6, 0.1), force=1.5),
        "flash_rouge": mat("flash_soleil", (1.0, 0.6, 0.15), rugo=0.1, alpha=0.85, emission=(1.0, 0.5, 0.1), force=3.0),
        "flash_bleu": mat("flash_jade", (0.15, 0.9, 0.75), rugo=0.1, alpha=0.85, emission=(0.1, 0.85, 0.7), force=3.0),
        "pommeau": mat("pommeau_lanceur", (1.0, 0.6, 0.1), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": mat("plastiques_inca", rugo=0.2, coat=0.8, image=tex["atlas"], image_emission=True, force=0.35),
        "art_lumineux": mat("panneaux_inca", rugo=0.15, coat=1.0, image=tex["atlas"], image_emission=True, force=1.2),
        "neon_cyan": mat("led_jade", (0.15, 0.9, 0.75), rugo=0.3, emission=(0.1, 0.85, 0.7), force=5.0),
        "neon_magenta": mat("led_soleil", (1.0, 0.6, 0.15), rugo=0.3, emission=(1.0, 0.5, 0.08), force=5.0),
        "neon_jaune": mat("led_or", (1.0, 0.8, 0.3), rugo=0.3, emission=(1.0, 0.7, 0.2), force=4.0),
        "neon_violet": mat("led_rouge", (1.0, 0.2, 0.1), rugo=0.3, emission=(1.0, 0.15, 0.05), force=5.0),
        "carbone": mat("bois_noirci", (0.03, 0.02, 0.015), rugo=0.5),
        "helice": mat("helice", (0.1, 0.1, 0.12), rugo=0.4, alpha=0.6),
        "blindage": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "visiere": mat("yeux_or", (1.0, 0.8, 0.1), rugo=0.1, emission=(1.0, 0.7, 0.05), force=4.0),
        "yeux_or": mat("yeux_or", (1.0, 0.8, 0.1), rugo=0.1, emission=(1.0, 0.7, 0.05), force=4.0),
        "immeuble": mat("bois_sombre", (0.05, 0.025, 0.02), rugo=0.5),
        "pierre": mat("pierre_andesite", (0.15, 0.14, 0.12), rugo=0.85),
        "pierre_claire": mat("pierre_granit", (0.24, 0.22, 0.19), rugo=0.8),
        "pierre_sombre": mat("pierre_sombre", (0.13, 0.12, 0.10), rugo=0.9),
        "ombre": mat("ombre_porte", (0.01, 0.008, 0.006), rugo=0.95),
        "chaume": mat("chaume", (0.42, 0.30, 0.12), rugo=0.95),
        "herbe": mat("herbe_terrasse", (0.10, 0.30, 0.06), rugo=0.9),
        "montagne": mat("montagne_verte", (0.02, 0.055, 0.02), rugo=0.85),
        "laine": mat("laine_lama", (0.80, 0.72, 0.60), rugo=0.95),
        "laine_rouge": mat("laine_rouge", (0.7, 0.05, 0.04), rugo=0.9),
        "tissu": mat("tissu_andin", (0.55, 0.08, 0.05), rugo=0.85),
        "plume": mat("plumes_condor", (0.02, 0.018, 0.02), rugo=0.6),
        "plume_blanche": mat("plumes_blanches", (0.85, 0.83, 0.8), rugo=0.7),
        "peau_condor": mat("peau_condor", (0.45, 0.12, 0.10), rugo=0.6),
        "corne": mat("corne_ivoire", (0.9, 0.85, 0.7), rugo=0.35),
        "turquoise": mat("turquoise", (0.05, 0.55, 0.5), rugo=0.25, emission=(0.05, 0.5, 0.45), force=0.4),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "or_sombre": mat("or_patine", (0.75, 0.45, 0.12), metal=1.0, rugo=0.35),
        "bois_rouge": mat("bois_vermillon", (0.45, 0.10, 0.03), rugo=0.45),
    }


def construire():
    gc.dimensionner()
    gf.remise_a_zero()
    gf.MATS.clear()
    gf.MAT_COL = mat("collision", (1.0, 0.0, 1.0), alpha=0.25)
    gf.TITRE_1 = TITRE_1
    gf.TITRE_2 = TITRE_2
    gc.INSERTS = INSERTS
    gc.LUMIERES = LUMIERES
    gc.RAMPE_G_PTS = MEGA_PTS
    gc.FIL_G_PTS = MEGA_FIL
    gc.RAMPE_D_PTS = TEMPLE_PTS
    gc.FIL_D_PTS = [CAPTEUR_TEMPLE] * 4
    gc.SORTIE_D = [(X_LANCEUR - 0.007, 0.628)] + gc.SORTIE_D[1:]
    for nom in ("construire_bumper", "construire_cibles", "construire_terminal", "construire_tombantes",
                "construire_spinner", "jouets_plateau", "textes", "decor_caisse", "construire_rampe"):
        setattr(gc, nom, globals()[nom])
    M = materiaux()
    racine = vide("FLIPPER")
    gf.construire_caisse(racine, M)
    gf.construire_fronton(racine, M)
    decor_caisse(racine, M)
    plateau = vide("PLATEAU", tuple(gf.ORIGINE_PF), racine)
    plateau.rotation_euler = (gf.PENTE, 0, 0)
    gc.construire_plateau(plateau, M)
    degager_sous_mega(plateau)
    return racine


def _corridor_mega(pas=0.004):
    pts = []
    for a, b in zip(MEGA_PTS, MEGA_PTS[1:]):
        n = max(1, int(math.dist(a[:2], b[:2]) / pas))
        for k in range(n):
            t = k / n
            pts.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
    return pts


def degager_sous_mega(P):
    haut = gc.MUR_H + 0.001
    chemin = [p for p in _corridor_mega() if p[2] > 0.03]
    for o in list(P.children_recursive):
        if o.type != "MESH" or not o.name.startswith("COL_") or o.name.startswith(("COL_RAMPE", "COL_VITRE")):
            continue
        mw = o.matrix_local if o.parent == P else P.matrix_world.inverted() @ o.matrix_world
        inv = mw.inverted()
        bouge = False
        entier = o.name.startswith(("COL_COULOIR", "COL_POINTE_COULOIR", "COL_FLASHER"))
        if entier and any(math.hypot((mw @ v.co).x - x, (mw @ v.co).y - y) < 0.034 for v in o.data.vertices for x, y, z in chemin):
            for v in o.data.vertices:
                c = mw @ v.co
                if c.z > haut:
                    v.co = inv @ Vector((c.x, c.y, haut))
            print("Collision abaissee sous la mega rampe :", o.name)
            continue
        for v in o.data.vertices:
            c = mw @ v.co
            if c.z <= haut:
                continue
            if any(math.hypot(c.x - x, c.y - y) < 0.034 for x, y, z in chemin):
                v.co = inv @ Vector((c.x, c.y, haut))
                bouge = True
        if bouge:
            print("Collision abaissee sous la mega rampe :", o.name)


def construire_rampe(P, M, suffixe, pts_plast, pts_fil, supports, mat_rampe=None):
    if suffixe == "_G":
        construire_mega(P, M)
    else:
        construire_rampe_temple(P, M)


def construire_mega(P, M):
    R, F = MEGA_PTS, MEGA_FIL
    gf.construire_rampe(P, M, "_G", R, F, [(R[3], 0.029), (R[4], 0.029), (F[1], 0.0), (F[3], 0.0)], mat_rampe=M["rampe"], entree=(0.035, -0.0042), avant=[(0.13, -0.035)])
    for k, t in enumerate((140, 115, 90, 65, 40)):
        a = math.radians(t)
        z = {140: 0.064, 115: 0.057, 90: 0.054, 65: 0.056, 40: 0.060}[t]
        r_int = R_PONT + 0.026
        r_ext = W_PF / 2 - 0.006
        p0 = (CENTRE[0] + r_int * math.cos(a), CENTRE[1] + r_int * math.sin(a), z + 0.012)
        pm = (CENTRE[0] + (r_int + 0.03) * math.cos(a), CENTRE[1] + (r_int + 0.03) * math.sin(a), z + 0.006)
        p1 = (CENTRE[0] + r_ext * math.cos(a), CENTRE[1] + r_ext * math.sin(a), 0.046)
        dp.tube("PONT_ETAI_%d" % k, [p0, pm, p1], 0.0016, M["chrome_satin"], P, seg=8)
        boite("PONT_PIERRE_%d" % k, 0.016, 0.010, 0.010, (p1[0], p1[1], 0.051), M["pierre"], P, biseau=0.001)
        bpy.data.objects["PONT_PIERRE_%d" % k].rotation_euler = (0, 0, a - math.pi / 2)
        sx, sy = CENTRE[0] + (R_PONT - 0.0265) * math.cos(a), CENTRE[1] + (R_PONT - 0.0265) * math.sin(a)
        di.soleil_or("PONT_MEDAILLON_%d" % k, (sx, sy, z + 0.014), 0.0055, M, P, rayons=10, ep=0.0012,
                     rot=(math.pi / 2, 0, a - math.pi / 2), visage=False)
    sx, sy, sz = SOMMET_PONT
    di.soleil_or("PONT_SOLEIL", (sx, sy + 0.028, sz + 0.03), 0.012, M, P, rayons=16, ep=0.0025, rot=(math.pi / 2, 0, 0))
    boite("PONT_SOLEIL_PIED", 0.004, 0.004, 0.02, (sx, sy + 0.029, sz + 0.012), M["or_sombre"], P)
    vide("CAPTEUR_PONT", (sx, sy, sz + 0.0015 + RAYON_BILLE), P)
    vide("CAPTEUR_MEGA_ENTREE", (R[2][0], R[2][1], R[2][2] + 0.0015 + RAYON_BILLE), P)


def construire_rampe_temple(P, M):
    lw = 0.023
    pts = TEMPLE_PTS
    profil_u = profil_courbe("PROFIL_RAMPE_T", [([(-lw - 0.002, 0.024), (-lw, 0.024), (-lw, 0.0015), (lw, 0.0015), (lw, 0.024), (lw + 0.002, 0.024), (lw + 0.002, -0.0005), (-lw - 0.002, -0.0005)], True)])
    r = courbe("RAMPE_D", pts, P, M["rampe_m"], profil=profil_u)
    convertir(r)
    profil_col = profil_courbe("PROFIL_COL_T", [([(-lw - 0.004, 0.035), (-lw, 0.035), (-lw, 0.0), (lw, 0.0), (lw, 0.035), (lw + 0.004, 0.035), (lw + 0.004, -0.004), (-lw - 0.004, -0.004)], True)])
    d = Vector((pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])).normalized()
    pts_col = [(pts[0][0] - d.x * k, pts[0][1] - d.y * k, z) for k, z in ((0.13, -0.035), (0.035, -0.0042))] + pts[1:]
    c = courbe("COL_RAMPE_D", pts_col, P, gf.MAT_COL, profil=profil_col)
    convertir(c)
    for o in (profil_u, profil_col):
        bpy.data.objects.remove(o, do_unlink=True)
    x, y1, z1 = FIN_TEMPLE
    prisme("COL_RAMPE_D_FOND", [(x - lw - 0.004, y1), (x + lw + 0.004, y1), (x + lw + 0.004, y1 + 0.006), (x - lw - 0.004, y1 + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    bloc = [(x - 0.027, y1 - 0.040), (x + 0.027, y1 - 0.040), (x + 0.027, y1 + 0.006), (x - 0.027, y1 + 0.006)]
    prisme("COL_SOUS_TEMPLE", bloc, -0.005, z1 - 0.006, gf.MAT_COL, P, lisse=None)
    di.maconnerie("SOCLE_TEMPLE", 0.054, 0.044, z1 - 0.006, (x, y1 - 0.017, 0.0), M, P, rangs=5, graine=9)
    di.temple("TEMPLE_RAMPE", (x, y1 + 0.004, z1 - 0.004), 0.0, 0.062, 0.022, 0.030, M, P, portes=1, toit=False, graine=12)
    di.soleil_or("TEMPLE_RAMPE_SOLEIL", (x, y1 - 0.007, z1 + 0.036), 0.0075, M, P, rayons=12, ep=0.0016, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1):
        boite("TEMPLE_RAMPE_MUR_%d" % (sx + 1), 0.006, 0.018, 0.030, (x + sx * 0.028, y1 - 0.006, z1 + 0.011), M["pierre"], P, biseau=0.0008)
    boite("TEMPLE_RAMPE_LINTEAU", 0.062, 0.018, 0.006, (x, y1 - 0.006, z1 + 0.029), M["pierre_claire"], P, biseau=0.0008)
    for k, (p, dx) in enumerate(((pts[2], 0.029), (pts[2], -0.029))):
        cylindre("RAMPE_D_SUPPORT_%d" % k, 0.0025, p[2] - 0.001, (p[0] + dx, p[1], 0), M["chrome_satin"], P, segments=10)
    ang = math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]) - math.pi / 2
    c_, s_ = math.cos(ang), math.sin(ang)
    lang = [(-lw, -0.017), (lw, -0.017), (lw, 0.002), (-lw, 0.002)]
    lang = [(pts[0][0] + px * c_ - py * s_, pts[0][1] + px * s_ + py * c_) for px, py in lang]
    objet_bm("RAMPE_D_LANGUETTE", bm_prisme(lang, 0.0, 0.0012), M["chrome_satin"], P)


def construire_bumper(i, x, y, m_chapeau, P, M):
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["pierre_sombre"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["or_sombre"], P, segments=40, r2=0.028)
    cylindre(nom + "_CORPS", 0.024, 0.030, (x, y, 0.004), M["bumper_corps"], P, segments=24)
    for k in range(3):
        tore("%s_LED_%d" % (nom, k), 0.0243, 0.0009, (x, y, 0.012 + k * 0.008), m_chapeau, P, seg=40, seg2=6)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.014), M["or"], P)
    bm = bmesh.new()
    n = 12
    for k in range(n):
        a = 2 * math.pi * k / n
        a1, a2 = a - math.pi / n * 0.6, a + math.pi / n * 0.6
        L = 0.030 if k % 2 == 0 else 0.025
        tri = [(math.cos(a1) * 0.014, math.sin(a1) * 0.014), (math.cos(a) * L, math.sin(a) * L), (math.cos(a2) * 0.014, math.sin(a2) * 0.014)]
        bm2 = bm_prisme([(x + px, y + py) for px, py in tri], 0.034, 0.0365)
        tmp = bpy.data.meshes.new("tmp")
        bm2.to_mesh(tmp)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bm2.free()
    rond = bm_prisme(forme_cercle(x, y, 0.0155, 32), 0.034, 0.040, 0.001)
    tmp = bpy.data.meshes.new("tmp")
    rond.to_mesh(tmp)
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    rond.free()
    objet_bm(nom + "_CHAPEAU", bm, m_chapeau, P)
    di.soleil_or(nom + "_VISAGE", (x, y, 0.0405), 0.010, M, P, rayons=12, ep=0.0012)


def construire_cibles(P, M):
    y = gc.CIBLES_Y
    for i, x in enumerate(gc.CIBLES_X):
        nom = "CIBLE_%d" % (i + 1)
        boite(nom + "_SUPPORT", 0.014, 0.004, 0.028, (x, y + 0.004, 0.014), M["chrome_noir"], P, biseau=0.0008)
        boite(nom, 0.020, 0.004, 0.024, (x, y - 0.0005, 0.016), M["cible"], P, biseau=0.0012)
        texte(nom + "_LETTRE", "ORO"[i], 0.010, (x, y - 0.0028, 0.016), M["or_deco"], P, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.011, y - 0.003), (x + 0.011, y - 0.003), (x + 0.011, y + 0.006), (x - 0.011, y + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_terminal(P, M):
    x, y, d = gc.TROU_TERMINAL
    dn = Vector(d).normalized()
    c = Vector((x, y)) - dn * 0.036
    ang = math.atan2(d[0], -d[1])
    g = vide("TERMINAL", (c.x, c.y, 0.0), P)
    g.rotation_euler = (0, 0, ang)
    di.temple("TEMPLE_SOLEIL", (0, 0.006, 0.0), 0.0, 0.050, 0.020, 0.032, M, g, portes=3, toit=True, graine=5)
    bm = bmesh.new()
    u0, v0, u1, v1 = ai.uv_cellule("hack")
    coins = [(-0.012, -0.0045, 0.012), (0.012, -0.0045, 0.012), (0.012, -0.0045, 0.030), (-0.012, -0.0045, 0.030)]
    f = bm.faces.new([bm.verts.new(p) for p in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[lay].uv = (u0 + (u1 - u0) * (0.1 + 0.8 * (l.vert.co.x + 0.012) / 0.024), v0 + (v1 - v0) * (0.05 + 0.9 * (l.vert.co.z - 0.012) / 0.018))
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    objet_bm("TERMINAL_ECRAN", bm, M["art_lumineux"], g)
    for sx in (-1, 1):
        cylindre("TEMPLE_TORCHE_%d" % (sx + 1), 0.0014, 0.026, (sx * 0.030, -0.006, 0.0), M["carbone"], g, segments=8)
        sphere("TEMPLE_FLAMME_%d" % (sx + 1), 0.0032, (sx * 0.030, -0.006, 0.029), M["neon_magenta"], g, seg=10, anneaux=6, echelle_z=1.6)
    pts = [tuple(Vector((x, y)) - dn * 0.036 + Vector((px * math.cos(ang) - py * math.sin(ang), px * math.sin(ang) + py * math.cos(ang)))) for px, py in ((-0.026, -0.008), (0.026, -0.008), (0.026, 0.016), (-0.026, 0.016))]
    prisme("COL_TERMINAL", pts, -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_tombantes(P, M):
    y = gc.TOMBANTES_Y
    boite("TOMBANTES_FENTE", 0.100, 0.014, 0.0008, (-0.034, y, 0.0002), M["noir_mat"], P)
    for i, x in enumerate(gc.TOMBANTES_X):
        nom = "TOMBANTE_%d" % (i + 1)
        o = boite(nom, 0.022, 0.005, 0.026, (x, y, 0.013), M["tombante"], P, biseau=0.0012)
        di.idole(nom + "_IDOLE", M, o)
        prisme("COL_" + nom, [(x - 0.0115, y - 0.004), (x + 0.0115, y - 0.004), (x + 0.0115, y + 0.004), (x - 0.0115, y + 0.004)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for s, x in zip((-1, 1), gc.TOMBANTES_BORDS):
        poteau("TOMBANTES_POTEAU_%d" % (s + 1), (x, y), P, M, h=0.03)
        prisme("COL_TOMBANTES_BORD_%d" % (s + 1), gf.contour_epais([(x, y - 0.004), (x, y + 0.004)], 0.004), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_spinner(P, M):
    x, y = gc.SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), M["or_sombre"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["or"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    gf.objet_bm("SPINNER_PLAQUE", gf.bm_boite(0.036, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1), M["or"], v)
    boite("SPINNER_LED", 0.030, 0.0005, 0.003, (0, -0.001, -0.004), M["neon_cyan"], v)
    texte("SPINNER_MOTIF", "INTI", 0.008, (0, -0.0009, -0.013), M["blanc_texte"], v, rot=(math.pi / 2, 0, 0))


def decor_caisse(racine, M):
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        y0, y1 = gf.CAB_Y0 + 0.02, gf.CAB_Y1 - 0.02
        dc.neon("LED_FLANC_HAUT_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.z_haut(y0) - 0.03), (s * (xo + 0.002), y1, gf.z_haut(y1) - 0.03)], 0.0028, M["neon_jaune"], racine)
        dc.neon("LED_FLANC_BAS_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.Z_BAS + 0.012), (s * (xo + 0.002), y1, gf.Z_BAS + 0.012)], 0.0028, M["neon_jaune"], racine)
        for sy in (-1, 1):
            yy = sy * (gf.CAB_Y1 - 0.005)
            dc.neon("LED_PIED_%d_%d" % (s + 1, sy + 1), [(s * (xo + 0.004), yy, 0.06), (s * (xo + 0.004), yy, gf.Z_BAS - 0.02)], 0.003, M["neon_cyan"], racine)
    y0, y1 = gf.BB_Y0, gf.CAB_Y1
    z0, z1 = gf.BB_Z0, gf.BB_Z0 + gf.BB_H
    for s in (-1, 1):
        dc.neon("LED_FRONTON_%d" % (s + 1), [(s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z0 + 0.01), (s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z1 - 0.01)], 0.003, M["neon_jaune"], racine)
    yc = (y0 + y1) / 2
    w = gf.BB_W
    g = vide("CIME_FRONTON", (0.0, yc, z1), racine)
    di.montagne("CIME_HUAYNA", 0.10, 0.02, 0.17, 0.34, M, g, graine=4, pic=0.15)
    di.montagne("CIME_MONTAGNE_G", -0.24, 0.05, 0.12, 0.18, M, g, graine=8, pic=-0.2)
    di.terrasses("CIME_TERRASSES", -0.10, -0.03, 0.30, 0.12, 5, 0.012, M, g)
    for k, (x, yy) in enumerate(((-0.20, -0.05), (-0.13, -0.045), (-0.06, -0.05), (0.0, -0.045))):
        di.temple("CIME_MAISON_%d" % k, (x, yy, 0.06), 0.0, 0.040, 0.030, 0.024, M, g, portes=1 + (k % 2) * 2, graine=20 + k)
    di.soleil_or("CIME_SOLEIL", (-0.08, -0.01, 0.27), 0.07, M, g, rayons=20, ep=0.012, rot=(math.pi / 2, 0, 0))
    di.lama("CIME_LAMA_1", (0.22, -0.06, 0.0), 0.6, 2.4, M, g)
    di.lama("CIME_LAMA_2", (-0.27, -0.07, 0.0), -0.4, 2.0, M, g)
    di.condor("CIME_CONDOR", (-0.18, 0.02, 0.36), math.pi, 3.0, M, g)


def jouets_plateau(P, M):
    for nom, pts, cellule in (("PANNEAU_RAMPE_G", MEGA_PTS, "surcharge"), ("PANNEAU_RAMPE_D", TEMPLE_PTS, "jackpot")):
        g, poteaux = dc.panneau(nom, pts[0], pts[1], 0.062, 0.050, 0.024, cellule, M, P)
        for k, (x, y) in enumerate(poteaux):
            gc.col_poteau("COL_%s_%d" % (nom, k), x, y, 0.0032, P)
    dc.noyau("NOYAU", NOYAU, R_NOYAU, M, P, decalage=math.pi / 6)
    for k in range(3):
        a = math.pi / 2 + math.pi / 6 + k * 2 * math.pi / 3
        gc.col_poteau("COL_NOYAU_PYLONE_%d" % k, NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012), 0.0035, P)
    for k, (r, z, m) in enumerate(((0.027, 0.048, M["neon_magenta"]), (0.021, 0.058, M["neon_cyan"]))):
        a = vide("NOYAU_ANNEAU_%d" % (k + 1), (NOYAU[0], NOYAU[1], z), P)
        tore("NOYAU_ANNEAU_%d_TORE" % (k + 1), r, 0.0013, (0, 0, 0), m, a, seg=48, seg2=8)
        for j in range(8):
            aa = j * 2 * math.pi / 8
            prisme("NOYAU_ANNEAU_%d_RAYON_%d" % (k + 1, j), [(r * math.cos(aa - 0.12), r * math.sin(aa - 0.12)), ((r + 0.006) * math.cos(aa), (r + 0.006) * math.sin(aa)),
                                                             (r * math.cos(aa + 0.12), r * math.sin(aa + 0.12))], -0.0006, 0.0006, M["or"], a, lisse=None)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        px, py = NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012)
        dp.tube("NOYAU_BRAS_%d" % k, [(px, py, 0.019), (px - math.cos(a) * 0.008, py - math.sin(a) * 0.008, 0.044), (NOYAU[0] + math.cos(a) * 0.027, NOYAU[1] + math.sin(a) * 0.027, 0.048)], 0.0011, M["or_sombre"], P, seg=6)
    gc.col_poteau("COL_TETE_IA", TETE_IA[0], TETE_IA[1], 0.0055, P)
    di.maconnerie("CONDOR_PILIER", 0.012, 0.012, 0.046, (TETE_IA[0], TETE_IA[1], 0.0), M, P, rangs=6, graine=31)
    di.condor("CONDOR", (TETE_IA[0], TETE_IA[1], 0.054), 0.0, 0.55, M, P)
    rc = W_PF / 2 + 0.018
    hors = lambda x, y, m=0.0: (x ** 2 + (y - gf.CENTRE_ARCHE[1]) ** 2) > (rc + m) ** 2 and y > gf.CENTRE_ARCHE[1]
    if hors(0.250, 1.100, 0.02):
        di.montagne("HUAYNA_PICCHU", 0.250, 1.100, 0.040, 0.085, M, P, graine=6, pic=0.2)
    for k, (x, y, rot) in enumerate(((-0.265, 1.095, 0.5), (-0.215, 1.130, 0.3))):
        if hors(x, y, 0.016):
            di.temple("RUINE_%d" % k, (x, y, 0.0), rot, 0.030, 0.022, 0.020, M, P, portes=1, graine=40 + k)
    if hors(-0.170, 1.143, 0.006):
        di.terrasses("TERRASSES_HAUT", -0.170, 1.143, 0.04, 0.012, 3, 0.006, M, P, rot=0.2)
    if hors(0.195, 1.135, 0.008):
        di.lama("LAMA", (0.195, 1.135, 0.0), 0.9, 0.9, M, P)
    if hors(0.292, 1.010, 0.004):
        di.intihuatana("INTIHUATANA", (0.292, 1.010, 0.0), 0.8, M, P)
    di.tumi("TUMI", (-0.292, 0.300), (-0.292, 0.392), 0.0495, M, P)


def textes(P, M):
    B = M["blanc_texte"]
    texte("TEXTE_TITRE_1", TITRE_1, 0.020, (0.140, 0.505, 0.0003), M["logo"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.017, (0.140, 0.478, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_LOCK", "CITE PERDUE", 0.0055, (-0.030, 0.570, 0.0003), B, P)
    texte("TEXTE_TERMINAL", "TEMPLE", 0.0055, (0.118, 0.622, 0.0003), B, P, rot=(0, 0, gc.angle_vers(0.122, 0.640, 0.145, 0.700)))
    texte("TEXTE_PORT", "PUMA", 0.0055, (-0.150, 0.392, 0.0003), B, P)
    texte("TEXTE_TIR", "SHOOT AGAIN", 0.0072, (CX, 0.208, 0.0003), B, P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0060, (CX, 0.361, 0.0003), B, P)
    texte("TEXTE_RAMPE_G", "CHEMIN", 0.0080, (-0.112, 0.300, 0.0003), B, P, rot=(0, 0, math.pi / 2 + 0.2))
    texte("TEXTE_RAMPE_D", "TEMPLE", 0.0080, (0.090, 0.320, 0.0003), B, P, rot=(0, 0, math.pi / 2 - 0.04))
    texte("TEXTE_ORBITE_G", "ORBITE", 0.0075, (-0.2765, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE_D", "ORBITE", 0.0075, (0.2350, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_KICKBACK", "KICKBACK", 0.0058, (gc.KICKBACK_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_REINJECTION", "2E VIE", 0.0062, (gc.REINJECTION_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_NOYAU", "DISQUE D'INTI", 0.0050, (NOYAU[0], NOYAU[1] - 0.040, 0.0003), B, P)
    texte("TEXTE_IDOLES", "IDOLES", 0.0060, (-0.034, 0.640, 0.0003), B, P)
    for i, c in enumerate("SOL"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, (gc.COULOIRS_X[i], 0.993, 0.0003), B, P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.280), (CX - 0.01, 0.302), (CX + 0.01, 0.302), (CX + 0.03, 0.280))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0052, (x, y - 0.0122, 0.0003), B, P)
    for k, (x, y) in enumerate(gc.lettres_hacker()):
        texte("TEXTE_CONDOR_%d" % (k + 1), LETTRES[k], 0.0100, (x, y - 0.0036, 0.0006), M["or_deco"], P)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
