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
import decor_arcade as da
import atlas_arcade as aa
import police_dmd
from generer_flipper import (mat, vide, boite, prisme, cylindre, tore, sphere, texte, objet_bm, sauver_image,
                             forme_fleche, forme_cercle, arche_points, poteau, fbm)

dc.atlas_cyber = aa
gc.atlas_cyber = aa

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "arcade.glb")
TITRE_1 = "PIXEL"
TITRE_2 = "QUEST"
ID = "arcade"
SALLE = "generer_salle_arcade"

W_PF, L_PF, CX, X_LANCEUR = gc.W_PF, gc.L_PF, gc.CX, gc.X_LANCEUR
RAYON_BILLE = gc.RAYON_BILLE
NOYAU, R_NOYAU = gc.NOYAU, gc.R_NOYAU
TETE_IA = gc.TETE_IA

TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.02),
    "rampe_cyan": ((0.6, 0.95, 1.0), 0.07),
    "rampe_rose": ((1.0, 0.7, 0.92), 0.07),
    "tube_verre": ((0.9, 0.97, 1.0), 0.08),
}

ROSE = (1.0, 0.2, 0.7)
CYAN = (0.1, 0.85, 1.0)
JAUNE = (1.0, 0.85, 0.1)
VERT = (0.3, 1.0, 0.35)
ROUGE = (1.0, 0.1, 0.08)
VIOLET = (0.6, 0.25, 1.0)
ORANGE = (1.0, 0.45, 0.05)

CORRESPONDANCE = {gc.CYAN: CYAN, gc.MAGENTA: ROSE, gc.JAUNE: JAUNE, gc.VIOLET: VIOLET, gc.VERT: VERT, gc.ROUGE: ROUGE,
                  gc.ORANGE: ORANGE, (1.0, 0.2, 0.5): ROSE}
INSERTS = [(n, f, x, y, s, r, CORRESPONDANCE.get(c, c)) for n, f, x, y, s, r, c in gc.INSERTS]
INSERTS = [(n.replace("HACKER", "ARCADE"), f, x, y, s, r, c) for n, f, x, y, s, r, c in INSERTS]
LUMIERES = [
    ("LUMIERE_SLING_G_FF30B0", CX - 0.15, 0.300, (1.0, 0.2, 0.7)),
    ("LUMIERE_SLING_D_20D0FF", CX + 0.15, 0.300, (0.1, 0.8, 1.0)),
    ("LUMIERE_BUMPERS_A040FF", -0.045, 0.905, (0.65, 0.25, 1.0)),
    ("LUMIERE_COULOIRS_FFD020", -0.060, 1.050, (1.0, 0.8, 0.15)),
    ("LUMIERE_NOYAU_C040FF", NOYAU[0], NOYAU[1], (0.75, 0.25, 1.0)),
    ("LUMIERE_TERMINAL_40FF60", 0.150, 0.720, (0.25, 1.0, 0.4)),
    ("LUMIERE_CHAMBRE_FF3020", -0.060, 0.700, (1.0, 0.2, 0.12)),
    ("LUMIERE_BAS_FFE0C0", CX, 0.210, (1.0, 0.88, 0.75)),
    ("LUMIERE_ORBITE_G_20D0FF", -0.275, 0.700, (0.1, 0.8, 1.0)),
    ("LUMIERE_ORBITE_D_FF30B0", 0.235, 0.700, (1.0, 0.2, 0.7)),
]
BILLES_RENDU = gc.BILLES_RENDU
LETTRES = "ARCADE"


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

    px = int(R(0.006))
    img = Image.new("RGB", (W, H), (16, 10, 42))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(23)
    # ciel du haut (dégradé en bandes de pixels) et soleil rétro rayé
    y_hor = P(0, 0.80)[1]
    for j in range(0, int(y_hor), px * 2):
        t = j / y_hor
        c = (int(30 + 200 * t ** 1.5), int(15 + 60 * t), int(90 + 40 * t))
        d.rectangle([0, j, W, j + px * 2], fill=c)
    aa.etoiles(d, W, 160, 3, y_hor * 0.6)
    sx, sy, sr = W * 0.5, P(0, 0.86)[1], R(0.13)
    for j in range(int(sy - sr), int(sy)):
        t = (j - (sy - sr)) / sr
        dy = sy - j
        larg = math.sqrt(max(0, sr * sr - dy * dy))
        if int((j - (sy - sr)) / px) % 4 == 3 and t > 0.35:
            continue
        c = (255, int(230 - 150 * t), int(80 + 60 * t))
        d.line([(sx - larg, j), (sx + larg, j)], fill=c)
    # montagnes en escalier et château pixel
    for couche, (c, base, amp, graine) in enumerate((((70, 30, 120), 0.80, 0.09, 5), ((40, 20, 80), 0.80, 0.05, 9))):
        r2 = np.random.default_rng(graine)
        x = 0
        while x < W:
            w = int(R(r2.uniform(0.02, 0.05)) // px * px)
            h = int(R(r2.uniform(0.01, amp)) // px * px)
            d.rectangle([x, y_hor - h, x + w, y_hor], fill=c)
            x += w
    cx0, cy0 = P(0.17, 0.80)
    for i, (dx, h) in enumerate(((-6, 12), (-3, 16), (0, 22), (3, 16), (6, 12))):
        d.rectangle([cx0 + dx * px, cy0 - h * px, cx0 + (dx + 3) * px, cy0], fill=(25, 15, 50))
        for c2 in range(0, 3, 2):
            d.rectangle([cx0 + (dx + c2) * px, cy0 - (h + 1) * px, cx0 + (dx + c2 + 1) * px, cy0 - h * px], fill=(25, 15, 50))
        d.rectangle([cx0 + (dx + 1) * px, cy0 - (h - 3) * px, cx0 + (dx + 2) * px, cy0 - (h - 5) * px], fill=(255, 210, 80))
    for x, y in ((-0.25, 1.06), (0.12, 1.10), (-0.05, 0.99), (0.22, 0.95)):
        aa.nuage_pixel(d, *P(x, y), px)
    # sol en grille néon (zone centrale)
    y_bas = P(0, 0.47)[1]
    d.rectangle([0, y_hor, W, y_bas], fill=(20, 8, 46))
    vx = W * 0.5
    for kk in range(-14, 15):
        d.line([(vx + kk * W * 0.03, y_hor), (vx + kk * W * 0.22, y_bas)], fill=(255, 40, 170), width=int(R(0.0025)))
    y = y_hor
    e = R(0.006)
    while y < y_bas:
        d.line([(0, y), (W, y)], fill=(255, 40, 170), width=int(R(0.0025)))
        y += e
        e *= 1.22
    d.line([(0, y_hor), (W, y_hor)], fill=(255, 220, 120), width=int(R(0.003)))
    # sprites sur le sol
    for nom, x, y, h, mir in (("heros", -0.215, 0.56, 0.085, False), ("gluant", -0.16, 0.515, 0.035, False),
                              ("boss", 0.20, 0.57, 0.075, False), ("coeur", -0.26, 0.74, 0.025, False),
                              ("coeur", -0.225, 0.74, 0.025, False), ("coeur", -0.19, 0.74, 0.025, False)):
        aa.sprite_centre(d, nom, *P(x, y), R(h), miroir=mir)
    for k2 in range(7):
        aa.sprite_centre(d, "piece", *P(-0.10 + k2 * 0.03, 0.70), R(0.018))
    # zone basse : cible pixel arc-en-ciel autour du bas
    fx, fy = P(CX, 0.27)
    couleurs = [(255, 40, 60), (255, 140, 30), (255, 220, 40), (60, 220, 90), (40, 200, 255), (130, 70, 240), (255, 60, 180)]
    pas = R(0.016)
    for i in range(len(couleurs), 0, -1):
        r = i * pas + R(0.05)
        rq = int(r / px) * px
        pts = []
        n = 72
        for kk in range(n):
            a = 2 * math.pi * kk / n
            xx, yy = fx + math.cos(a) * rq, fy + math.sin(a) * rq
            pts.append((round(xx / px) * px, round(yy / px) * px))
        d.polygon(pts, fill=couleurs[(i - 1) % len(couleurs)])
    d.ellipse([fx - R(0.05), fy - R(0.05), fx + R(0.05), fy + R(0.05)], fill=(16, 10, 42))
    aa.texte_pixel(d, "INSERT", fx, fy - R(0.012), int(R(0.0028)), (255, 230, 60))
    aa.texte_pixel(d, "COIN", fx, fy + R(0.014), int(R(0.0028)), (255, 230, 60))
    d.rectangle([0, P(0, 0.465)[1], W, P(0, 0.455)[1]], fill=(255, 220, 60))
    for xx in range(0, W, px * 4):
        d.rectangle([xx, P(0, 0.465)[1], xx + px * 2, P(0, 0.455)[1]], fill=(255, 60, 170))
    # damier dans le couloir du lanceur et colonnes de blocs sur les côtés
    l0, l1 = P(X_LANCEUR, gc.HAUT_LANCEUR), P(W_PF / 2, 0.0)
    cote = R(0.009)
    for j in range(int((l1[1] - l0[1]) / cote) + 1):
        for i in range(int((l1[0] - l0[0]) / cote) + 1):
            c = (250, 250, 250) if (i + j) % 2 == 0 else (20, 16, 32)
            d.rectangle([l0[0] + i * cote, l0[1] + j * cote, l0[0] + (i + 1) * cote, l0[1] + (j + 1) * cote], fill=c)
    for j in range(24):
        y0 = 0.08 + j * 0.016
        aa.sprite_centre(d, "bloc" if j % 3 else "piece", *P(-W_PF / 2 + 0.010, y0), R(0.014))
    for pts, c in ((gc.GUIDE_G, (255, 60, 180)), (gc.GUIDE_D, (40, 210, 255))):
        dec = [P(p[0] + (0.012 if pts is gc.GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        d.line(dec, fill=c, width=int(R(0.004)), joint="curve")
    for s, c in ((gc.SLING_G, (255, 60, 180)), (gc.SLING_D, (40, 210, 255))):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [P(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        d.polygon(grand, fill=c, outline=aa.NUIT, width=8)
    for bx, by in gc.BUMPERS:
        bx_, by_ = P(bx, by)
        for i, c in enumerate(((255, 220, 40), (16, 10, 42), (130, 70, 240))):
            r = R(0.046 - i * 0.004)
            d.rectangle([bx_ - r, by_ - r, bx_ + r, by_ + r], fill=c) if i == 0 else d.ellipse([bx_ - r, by_ - r, bx_ + r, by_ + r], fill=c)
    d.line([P(*p) for p in arche_points(72, 0.02)], fill=(255, 220, 60), width=int(R(0.003)))
    for x in gc.SEPARATEURS_X:
        d.line([P(x, 1.025), P(x, 1.085)], fill=aa.NUIT, width=int(R(0.004)))
    for x, c in ((gc.KICKBACK_X, (255, 140, 30)), (gc.REINJECTION_X, (40, 210, 255))):
        d.rectangle([*P(x - 0.018, 0.24), *P(x + 0.018, 0.06)], outline=c, width=int(R(0.0025)))
    tx0, tx1 = P(-0.089, 0.628), P(0.017, 0.603)
    aa.briques(d, tx0[0], tx0[1], tx1[0], tx1[1], int(R(0.0035)), c=(240, 120, 40), joint=(90, 30, 20))
    for nom, forme, x, y, s, rot, coul in INSERTS:
        c8 = tuple(int(255 * v) for v in coul)
        if forme == "fleche":
            pts = [P(*p) for p in forme_fleche(x, y, s * 1.35, rot)]
            d.polygon(pts, fill=aa.NUIT)
            d.line(pts + [pts[0]], fill=c8, width=int(R(0.0018)))
        else:
            r = R(s * 1.6)
            px_, py_ = P(x, y)
            d.rectangle([px_ - r, py_ - r, px_ + r, py_ + r], fill=aa.NUIT)
            d.rectangle([px_ - r * 0.86, py_ - r * 0.86, px_ + r * 0.86, py_ + r * 0.86], outline=c8, width=int(R(0.0014)))
    for k2 in range(40):
        x, y = rng.uniform(-0.28, 0.25), rng.uniform(0.08, 0.45)
        if math.hypot(x - CX, (y - 0.27)) < 0.20:
            continue
        r = R(0.0018)
        xx, yy = P(x, y)
        d.rectangle([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 200))
    img = img.resize((W // E, H // E), Image.LANCZOS)
    arr = _pil_float(img)
    h2, w2 = arr.shape[:2]
    arr[1::3] *= 0.93
    yy = np.linspace(L_PF, 0, h2, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, w2, dtype=np.float32)[None, :]
    bord = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    arr *= (0.6 + 0.4 * np.clip(bord / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_arcade", np.clip(arr, 0, 1))


def texture_flanc():
    W, H = 2048, 768
    img = Image.new("RGB", (W, H), aa.NUIT)
    d = ImageDraw.Draw(img)
    aa.grille_neon(d, W, H * 0.55, (255, 40, 170), 16, 4)
    for k, nom in enumerate(["visage", "danger", "ville", "puce"]):
        cel = aa._cellule(nom, 420)
        img.paste(cel, (int(60 + k * 500), int((H - 420) / 2)))
    d.rectangle([0, 0, W, 14], fill=(40, 210, 255))
    d.rectangle([0, H - 14, W, H], fill=(255, 60, 180))
    return sauver_image("flanc_arcade", _pil_float(img))


def texture_fronton():
    W, H = 1092, 1024
    img = Image.new("RGB", (W, H), aa.NUIT)
    d = ImageDraw.Draw(img)
    aa.degrade(d, 0, 0, W, H * 0.62, (30, 10, 80), (255, 90, 120), 8)
    aa.etoiles(d, W, 60, 12, H * 0.35)
    sx, sy, sr = W / 2, H * 0.62, 230
    for j in range(int(sy - sr), int(sy)):
        t = (j - (sy - sr)) / sr
        if int((j - (sy - sr)) / 10) % 4 == 3 and t > 0.35:
            continue
        larg = math.sqrt(max(0, sr * sr - (sy - j) ** 2))
        d.line([(sx - larg, j), (sx + larg, j)], fill=(255, int(230 - 150 * t), int(80 + 60 * t)))
    d.rectangle([0, sy, W, H], fill=(20, 8, 46))
    for kk in range(-12, 13):
        d.line([(W / 2 + kk * 30, sy), (W / 2 + kk * 200, H)], fill=(255, 40, 170), width=3)
    y, e = sy, 6
    while y < H:
        d.line([(0, y), (W, y)], fill=(255, 40, 170), width=3)
        y += e
        e *= 1.3
    aa.sprite_centre(d, "heros", W * 0.24, H * 0.70, 330)
    aa.sprite_centre(d, "boss", W * 0.76, H * 0.66, 340)
    aa.texte_pixel(d, "VS", W / 2, H * 0.74, 14, (255, 230, 60))
    for k, nom in enumerate(("piece", "etoile", "coeur", "piece", "etoile")):
        aa.sprite_centre(d, nom, W * (0.12 + k * 0.19), H * 0.07, 44)
    for k in range(3):
        aa.sprite_centre(d, "coeur", 60 + k * 70, H * 0.93, 56)
    for k in range(3):
        aa.sprite_centre(d, "piece", W - 60 - k * 70, H * 0.93, 50)
    d.rectangle([5, 5, W - 5, H - 5], outline=(40, 220, 255), width=14)
    img = aa.scanlines(img, 0.10)
    return sauver_image("fronton_arcade", _pil_float(img))


def texture_tablier():
    W, H = 1024, 256
    img = Image.new("RGB", (W, H), aa.NUIT)
    d = ImageDraw.Draw(img)
    for i in range(0, W, 32):
        for j in range(0, H, 32):
            if (i // 32 + j // 32) % 2 == 0:
                d.rectangle([i, j, i + 31, j + 31], fill=(40, 20, 80))
    for k in range(5):
        aa.sprite_centre(d, "coeur", 120 + k * 190, H / 2, 90)
    d.rectangle([4, 4, W - 4, H - 4], outline=(255, 60, 180), width=8)
    return sauver_image("tablier_arcade", _pil_float(img))


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for k in range(18):
        x = (k * 37) % W
        y = (k * 11) % 22 + 8
        grille[y][x] = (0.4, 0.9, 1.0)
    s = "PIXEL QUEST"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 3, (0.3, 0.9, 1.0), 2)
    s = "INSERT COIN"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s)) // 2, 21, (1.0, 0.8, 0.2))
    C = 8
    img = np.zeros((H * C, W * C, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    dd = np.sqrt((xx - C / 2 + 0.5) ** 2 + (yy - C / 2 + 0.5) ** 2)
    pt = np.clip((C * 0.42 - dd) / 1.0, 0, 1)[..., None]
    for y in range(H):
        for x in range(W):
            c = np.array(grille[y][x], np.float32)
            if c.sum() == 0:
                c = np.array((0.015, 0.02, 0.04), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_arcade", img)


def materiaux():
    tex = {
        "pf": texture_plateau(), "flanc": texture_flanc(), "fronton": texture_fronton(),
        "tablier": texture_tablier(), "carte": gf.texture_carte(), "grille": gf.texture_grille(),
        "ecran": texture_ecran(), "atlas": aa.texture_atlas(),
    }
    return {
        "plateau": mat("plateau_arcade", rugo=0.2, coat=1.0, image=tex["pf"]),
        "bois": mat("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": mat("laque_violette", (0.05, 0.012, 0.12), metal=0.3, rugo=0.2, coat=1.0),
        "flanc": mat("flanc_arcade", rugo=0.3, coat=0.8, image=tex["flanc"], image_emission=True, force=0.15),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.6, 0.62, 0.66), metal=1.0, rugo=0.28),
        "chrome_noir": mat("laque_noire", (0.02, 0.018, 0.03), metal=0.3, rugo=0.15, coat=1.0),
        "noir_mat": mat("plastique_noir", (0.02, 0.02, 0.025), metal=0.2, rugo=0.45),
        "anodise": mat("anodise_violet", (0.4, 0.15, 0.8), metal=1.0, rugo=0.22),
        "caoutchouc": mat("caoutchouc_blanc", (0.75, 0.74, 0.72), rugo=0.7),
        "caoutchouc_noir": mat("caoutchouc_noir", (0.03, 0.03, 0.035), rugo=0.75),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.84, 0.82), rugo=0.25),
        "batte": mat("batte_blanche", (0.92, 0.93, 0.95), rugo=0.2),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_cyan", (0.5, 0.9, 1.0), rugo=0.03, alpha=0.32),
        "rampe_m": mat("rampe_rose", (1.0, 0.55, 0.85), rugo=0.03, alpha=0.32),
        "tube_verre": mat("tube_verre", (0.8, 0.95, 1.0), rugo=0.02, alpha=0.2),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": mat("or_brillant", (1.0, 0.75, 0.2), metal=1.0, rugo=0.15, emission=(1.0, 0.6, 0.1), force=1.2),
        "blanc_texte": mat("texte_blanc", (0.9, 0.9, 0.95), rugo=0.4, emission=(0.9, 0.9, 1.0), force=0.3),
        "tablier": mat("tablier_arcade", rugo=0.4, image=tex["tablier"], image_emission=True, force=0.3),
        "carte": mat("carte_regles", rugo=0.6, image=tex["carte"]),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex["grille"]),
        "fronton": mat("fronton_arcade", image=tex["fronton"], image_emission=True, force=1.1, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex["ecran"], image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_pixel", (0.1, 0.85, 1.0), rugo=0.2, emission=(0.1, 0.8, 1.0), force=1.6),
        "cible": mat("cible_jaune", (1.0, 0.8, 0.05), rugo=0.3, emission=(1.0, 0.65, 0.0), force=0.6),
        "tombante": mat("bloc_orange", (1.0, 0.35, 0.03), rugo=0.35, emission=(1.0, 0.3, 0.02), force=0.4),
        "bumper_corps": mat("bumper_corps", (0.9, 0.88, 0.85), rugo=0.3),
        "bumper_rouge": mat("bouton_arcade_rose", (1.0, 0.2, 0.65), rugo=0.12, alpha=0.93, emission=(1.0, 0.15, 0.6), force=5.0),
        "bumper_bleu": mat("bouton_arcade_cyan", (0.1, 0.8, 1.0), rugo=0.12, alpha=0.93, emission=(0.05, 0.75, 1.0), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.4), rugo=0.15, emission=(0.1, 1.0, 0.4), force=2.0),
        "bouton_bleu": mat("bouton_violet", (0.6, 0.3, 1.0), rugo=0.15, alpha=0.9, emission=(0.55, 0.25, 1.0), force=1.5),
        "flash_rouge": mat("flash_rose", (1.0, 0.25, 0.7), rugo=0.1, alpha=0.85, emission=(1.0, 0.2, 0.65), force=3.0),
        "flash_bleu": mat("flash_cyan", (0.1, 0.8, 1.0), rugo=0.1, alpha=0.85, emission=(0.05, 0.75, 1.0), force=3.0),
        "pommeau": mat("pommeau_lanceur", (0.1, 0.85, 1.0), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": mat("plastiques_arcade", rugo=0.2, coat=0.8, image=tex["atlas"], image_emission=True, force=0.35),
        "art_lumineux": mat("panneaux_arcade", rugo=0.15, coat=1.0, image=tex["atlas"], image_emission=True, force=1.2),
        "neon_cyan": mat("led_cyan", (0.1, 0.8, 1.0), rugo=0.3, emission=(0.05, 0.75, 1.0), force=6.0),
        "neon_magenta": mat("led_rose", (1.0, 0.2, 0.7), rugo=0.3, emission=(1.0, 0.15, 0.65), force=6.0),
        "neon_jaune": mat("led_jaune", (1.0, 0.8, 0.15), rugo=0.3, emission=(1.0, 0.7, 0.08), force=5.0),
        "neon_violet": mat("led_violet", (0.6, 0.25, 1.0), rugo=0.3, emission=(0.55, 0.2, 1.0), force=6.0),
        "carbone": mat("plastique_noir_mat", (0.02, 0.018, 0.025), rugo=0.4),
        "helice": mat("helice", (0.1, 0.1, 0.12), rugo=0.4, alpha=0.6),
        "blindage": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "visiere": mat("yeux_boss", (1.0, 0.95, 0.3), rugo=0.1, emission=(1.0, 0.9, 0.2), force=5.0),
        "immeuble": mat("plastique_violet", (0.08, 0.03, 0.15), rugo=0.5),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "yeux": mat("yeux_boss", (1.0, 0.95, 0.3), rugo=0.1, emission=(1.0, 0.9, 0.2), force=5.0),
        "borne": mat("borne_noire", (0.025, 0.02, 0.04), metal=0.2, rugo=0.3, coat=0.6),
        "coque_grise": mat("coque_grise", (0.35, 0.35, 0.38), rugo=0.5),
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
    gc.SORTIE_D = [(X_LANCEUR - 0.007, 0.628)] + gc.SORTIE_D[1:]
    for nom in ("RAMPE_G_PTS", "FIL_G_PTS", "RAMPE_D_PTS", "FIL_D_PTS"):
        setattr(gc, nom, [(x, y, z - 0.005 * min(1.0, max(0.0, (z - 0.045) / 0.02))) for x, y, z in getattr(gc, nom)])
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
    return racine


def construire_rampe(P, M, suffixe, pts_plast, pts_fil, supports, mat_rampe=None):
    """Rampes latérales avec entrée enterrée en douceur (évite les chocs fantômes de Jolt à l'entrée)."""
    gf.construire_rampe(P, M, suffixe, pts_plast, pts_fil, supports, mat_rampe=mat_rampe, entree=(0.035, -0.0042), avant=[(0.13, -0.035)])


def construire_bumper(i, x, y, m_chapeau, P, M):
    """Bumper en forme de gros bouton d'arcade."""
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["chrome_noir"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    cylindre(nom + "_CORPS", 0.024, 0.030, (x, y, 0.004), M["bumper_corps"], P, segments=40)
    for k in range(3):
        tore("%s_LED_%d" % (nom, k), 0.0243, 0.0009, (x, y, 0.012 + k * 0.008), m_chapeau, P, seg=40, seg2=6)
    cylindre(nom + "_BAGUE", 0.029, 0.004, (x, y, 0.033), M["noir_mat"], P, segments=40, biseau=0.001)
    cylindre(nom + "_BOUTON", 0.024, 0.008, (x, y, 0.035), m_chapeau, P, segments=40, biseau=0.004)
    da.sprite_voxel(nom + "_ETOILE", "etoile", 0.018, P, loc=(x, y, 0.0525), rot=(math.pi / 2, 0, 0), profondeur=1)


def construire_cibles(P, M):
    y = gc.CIBLES_Y
    for i, x in enumerate(gc.CIBLES_X):
        nom = "CIBLE_%d" % (i + 1)
        boite(nom + "_SUPPORT", 0.014, 0.004, 0.028, (x, y + 0.004, 0.014), M["chrome_noir"], P, biseau=0.0008)
        boite(nom, 0.020, 0.004, 0.024, (x, y - 0.0005, 0.016), M["cible"], P, biseau=0.0012)
        texte(nom + "_LETTRE", "1UP"[i], 0.010, (x, y - 0.0028, 0.016), M["noir_mat"], P, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.011, y - 0.003), (x + 0.011, y - 0.003), (x + 0.011, y + 0.006), (x - 0.011, y + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_terminal(P, M):
    """SAVE POINT : mini borne d'arcade derrière le trou."""
    x, y, d = gc.TROU_TERMINAL
    dn = Vector(d).normalized()
    c = Vector((x, y)) - dn * 0.036
    ang = math.atan2(d[0], -d[1])
    g = vide("TERMINAL", (c.x, c.y, 0.0), P)
    g.rotation_euler = (0, 0, ang)
    da.borne("SAVE_BORNE", (0, 0.010, 0), math.pi, M, g, echelle=0.2, cellule="hack", couleur="neon_cyan")
    bm = bmesh.new()
    u0, v0, u1, v1 = aa.uv_cellule("hack")
    coins = [(-0.020, -0.0032, 0.006), (0.020, -0.0032, 0.006), (0.020, -0.0032, 0.040), (-0.020, -0.0032, 0.040)]
    f = bm.faces.new([bm.verts.new(p) for p in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[lay].uv = (u0 + (u1 - u0) * (0.05 + 0.9 * (l.vert.co.x + 0.020) / 0.040), v0 + (v1 - v0) * (0.05 + 0.9 * (l.vert.co.z - 0.006) / 0.034))
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    objet_bm("TERMINAL_ECRAN", bm, M["art_lumineux"], g)
    boite("TERMINAL_CADRE", 0.046, 0.004, 0.040, (0, -0.001, 0.023), M["noir_mat"], g, biseau=0.001)
    for sx in (-1, 1):
        cylindre("TERMINAL_LED_%d" % (sx + 1), 0.0016, 0.040, (sx * 0.025, -0.002, 0.003), M["neon_cyan"], g, segments=8)
    pts = [tuple(Vector((x, y)) - dn * 0.036 + Vector((px * math.cos(ang) - py * math.sin(ang), px * math.sin(ang) + py * math.cos(ang)))) for px, py in ((-0.026, -0.008), (0.026, -0.008), (0.026, 0.016), (-0.026, 0.016))]
    prisme("COL_TERMINAL", pts, -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_tombantes(P, M):
    """4 blocs pixel tombants."""
    y = gc.TOMBANTES_Y
    boite("TOMBANTES_FENTE", 0.100, 0.014, 0.0008, (-0.034, y, 0.0002), M["noir_mat"], P)
    for i, x in enumerate(gc.TOMBANTES_X):
        nom = "TOMBANTE_%d" % (i + 1)
        o = boite(nom, 0.021, 0.006, 0.024, (x, y, 0.012), M["tombante"], P, biseau=0.0006)
        da.sprite_voxel(nom + "_BLOC", "bloc", 0.022, o, loc=(0, -0.0032, 0.0), profondeur=1)
        prisme("COL_" + nom, [(x - 0.0115, y - 0.004), (x + 0.0115, y - 0.004), (x + 0.0115, y + 0.004), (x - 0.0115, y + 0.004)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for s, x in zip((-1, 1), gc.TOMBANTES_BORDS):
        poteau("TOMBANTES_POTEAU_%d" % (s + 1), (x, y), P, M, h=0.03)
        prisme("COL_TOMBANTES_BORD_%d" % (s + 1), gf.contour_epais([(x, y - 0.004), (x, y + 0.004)], 0.004), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_spinner(P, M):
    x, y = gc.SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), M["chrome_noir"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["chrome"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    gf.objet_bm("SPINNER_PLAQUE", gf.bm_boite(0.036, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1), M["cible"], v)
    boite("SPINNER_LED", 0.030, 0.0005, 0.003, (0, -0.001, -0.004), M["neon_magenta"], v)
    texte("SPINNER_MOTIF", "XP", 0.010, (0, -0.0009, -0.013), M["noir_mat"], v, rot=(math.pi / 2, 0, 0))


def decor_caisse(racine, M):
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        y0, y1 = gf.CAB_Y0 + 0.02, gf.CAB_Y1 - 0.02
        dc.neon("LED_FLANC_HAUT_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.z_haut(y0) - 0.03), (s * (xo + 0.002), y1, gf.z_haut(y1) - 0.03)], 0.0028, M["neon_cyan"], racine)
        dc.neon("LED_FLANC_BAS_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.Z_BAS + 0.012), (s * (xo + 0.002), y1, gf.Z_BAS + 0.012)], 0.0028, M["neon_magenta"], racine)
        for sy in (-1, 1):
            yy = sy * (gf.CAB_Y1 - 0.005)
            dc.neon("LED_PIED_%d_%d" % (s + 1, sy + 1), [(s * (xo + 0.004), yy, 0.06), (s * (xo + 0.004), yy, gf.Z_BAS - 0.02)], 0.003, M["neon_violet"], racine)
    y0, y1 = gf.BB_Y0, gf.CAB_Y1
    z0, z1 = gf.BB_Z0, gf.BB_Z0 + gf.BB_H
    for s in (-1, 1):
        dc.neon("LED_FRONTON_%d" % (s + 1), [(s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z0 + 0.01), (s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z1 - 0.01)], 0.003, M["neon_magenta"], racine)
    yc = (y0 + y1) / 2
    da.sprite_voxel("HEROS_FRONTON", "heros", 0.20, racine, loc=(-0.20, yc, z1 + 0.10), profondeur=4)
    da.tete_boss("BOSS_FRONTON", (0.17, yc, z1 + 0.12), 0.0, M, racine, hauteur=0.20)
    bpy.data.objects["BOSS_FRONTON_COU"].hide_render = False
    for k in range(3):
        da.sprite_voxel("COEUR_FRONTON_%d" % k, "coeur", 0.045, racine, loc=(-0.06 + k * 0.05, yc, z1 + 0.03), profondeur=3)
    da.sprite_voxel("PIECE_FRONTON", "piece", 0.06, racine, loc=(0.0, yc, z1 + 0.12), profondeur=2)
    da.joystick("JOYSTICK_FRONTON", (-0.04, yc - 0.02, z1), M, racine, echelle=1.6)
    for k, m in enumerate((M["bumper_rouge"], M["bumper_bleu"], M["cible"])):
        da.bouton_arcade("BOUTON_FRONTON_%d" % k, (0.03 + k * 0.03, yc - 0.03, z1), 0.009, m, M, racine)


def jouets_plateau(P, M):
    for nom, pts, cellule in (("PANNEAU_RAMPE_G", gc.RAMPE_G_PTS, "jackpot"), ("PANNEAU_RAMPE_D", gc.RAMPE_D_PTS, "surcharge")):
        g, poteaux = dc.panneau(nom, pts[0], pts[1], 0.062, 0.050, 0.024, cellule, M, P)
        for k, (x, y) in enumerate(poteaux):
            gc.col_poteau("COL_%s_%d" % (nom, k), x, y, 0.0032, P)
    dc.noyau("NOYAU", NOYAU, R_NOYAU, M, P, decalage=math.pi / 6)
    for k in range(3):
        a = math.pi / 2 + math.pi / 6 + k * 2 * math.pi / 3
        gc.col_poteau("COL_NOYAU_PYLONE_%d" % k, NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012), 0.0035, P)
    for k, (r, z, m) in enumerate(((0.027, 0.048, M["neon_cyan"]), (0.021, 0.058, M["neon_magenta"]))):
        a = vide("NOYAU_ANNEAU_%d" % (k + 1), (NOYAU[0], NOYAU[1], z), P)
        tore("NOYAU_ANNEAU_%d_TORE" % (k + 1), r, 0.0013, (0, 0, 0), m, a, seg=48, seg2=8)
        for j in range(4):
            aa_ = j * 2 * math.pi / 4
            boite("NOYAU_ANNEAU_%d_PIXEL_%d" % (k + 1, j), 0.004, 0.004, 0.004, (r * math.cos(aa_), r * math.sin(aa_), 0), M["neon_jaune"], a)
    for k in range(3):
        a = math.pi / 2 + math.pi / 6 + k * 2 * math.pi / 3
        px, py = NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012)
        dp.tube("NOYAU_BRAS_%d" % k, [(px, py, 0.019), (px - math.cos(a) * 0.008, py - math.sin(a) * 0.008, 0.044), (NOYAU[0] + math.cos(a) * 0.027, NOYAU[1] + math.sin(a) * 0.027, 0.048)], 0.0011, M["chrome_noir"], P, seg=6)
    gc.col_poteau("COL_TETE_IA", TETE_IA[0], TETE_IA[1], 0.0055, P)
    cylindre("BOSS_PIED", 0.006, 0.035, (TETE_IA[0], TETE_IA[1], 0.0), M["chrome_noir"], P, segments=12)
    da.tete_boss("BOSS", (TETE_IA[0], TETE_IA[1], 0.060), math.radians(10), M, P, hauteur=0.042)
    piece = vide("PIECE", (0.262, 1.068, 0.064), P)
    da.sprite_voxel("PIECE_VOXELS", "piece", 0.030, piece, profondeur=2)
    cylindre("PIECE_MAT", 0.0016, 0.05, (0.262, 1.068, 0.0), M["chrome_noir"], P, segments=8)
    rc = W_PF / 2 + 0.018
    hors = lambda x, y, m=0.0: (x ** 2 + (y - gf.CENTRE_ARCHE[1]) ** 2) > (rc + m) ** 2 and y > gf.CENTRE_ARCHE[1]
    for k, (x, y, h) in enumerate(((-0.262, 1.112, 0.006), (-0.205, 1.128, 0.005), (0.205, 1.125, 0.005), (-0.288, 1.035, 0.004))):
        if hors(x, y, 0.01):
            da.arbre_pixel("ARBRE_PIXEL_%d" % k, (x, y, 0.0), h, P)
    if hors(0.232, 1.100, 0.008):
        da.cartouche("CARTOUCHE", (0.232, 1.100, 0.0), (0, 0, 0.3), M, P, cellule="ville", echelle=0.7)
    da.nuage("NUAGE_PIXEL_0", (-0.16, 1.14, 0.075), 0.005, P, M)
    da.sprite_voxel("HEROS_PLASTIQUE", "heros", 0.034, P, loc=(-0.268, 0.346, 0.0495 + 0.017), rot=(0, 0, 0.3), profondeur=2)
    da.sprite_voxel("GLUANT_PLASTIQUE", "gluant", 0.018, P, loc=(0.240, 0.346, 0.0495 + 0.009), rot=(0, 0, -0.3), profondeur=6)


def textes(P, M):
    B = M["blanc_texte"]
    texte("TEXTE_TITRE_1", TITRE_1, 0.020, (0.140, 0.505, 0.0003), M["logo"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.017, (0.140, 0.478, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_LOCK", "DONJON", 0.0062, (-0.030, 0.570, 0.0003), B, P)
    texte("TEXTE_TERMINAL", "SAVE POINT", 0.0050, (0.118, 0.622, 0.0003), B, P, rot=(0, 0, gc.angle_vers(0.122, 0.640, 0.145, 0.700)))
    texte("TEXTE_PORT", "POWER", 0.0055, (-0.150, 0.392, 0.0003), B, P)
    texte("TEXTE_TIR", "CONTINUE ?", 0.0072, (CX, 0.208, 0.0003), B, P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0060, (CX, 0.361, 0.0003), B, P)
    texte("TEXTE_RAMPE_G", "RAMPE", 0.0085, (-0.112, 0.300, 0.0003), B, P, rot=(0, 0, math.pi / 2 + 0.2))
    texte("TEXTE_RAMPE_D", "WARP", 0.0085, (0.090, 0.320, 0.0003), B, P, rot=(0, 0, math.pi / 2 - 0.04))
    texte("TEXTE_ORBITE_G", "ORBITE", 0.0075, (-0.2765, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE_D", "ORBITE", 0.0075, (0.2350, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_KICKBACK", "KICKBACK", 0.0058, (gc.KICKBACK_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_REINJECTION", "2E VIE", 0.0062, (gc.REINJECTION_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_NOYAU", "PORTAIL", 0.0055, (NOYAU[0], NOYAU[1] - 0.040, 0.0003), B, P)
    texte("TEXTE_ONI", "BLOCS", 0.0060, (-0.034, 0.640, 0.0003), B, P)
    for i, c in enumerate("MAX"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, (gc.COULOIRS_X[i], 0.993, 0.0003), B, P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.280), (CX - 0.01, 0.302), (CX + 0.01, 0.302), (CX + 0.03, 0.280))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0052, (x, y - 0.0122, 0.0003), B, P)
    for k, (x, y) in enumerate(gc.lettres_hacker()):
        texte("TEXTE_ARCADE_%d" % (k + 1), LETTRES[k], 0.0100, (x, y - 0.0036, 0.0006), M["or_deco"], P)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
