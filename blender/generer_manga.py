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
import decor_manga as dm
import atlas_manga as am
import police_dmd
from generer_flipper import (mat, vide, boite, prisme, cylindre, tore, sphere, texte, objet_bm, sauver_image,
                             forme_fleche, forme_cercle, arche_points, poteau, fbm)

dc.atlas_cyber = am
gc.atlas_cyber = am

SORTIE_GLB = os.path.join(gf.RACINE, "assets", "modeles", "manga.glb")
TITRE_1 = "SAKURA"
TITRE_2 = "STRIKE"
ID = "manga"
SALLE = "generer_salle_manga"

W_PF, L_PF, CX, X_LANCEUR = gc.W_PF, gc.L_PF, gc.CX, gc.X_LANCEUR
RAYON_BILLE = gc.RAYON_BILLE
NOYAU, R_NOYAU = gc.NOYAU, gc.R_NOYAU
TETE_IA = gc.TETE_IA

TEINTES_TRANSPARENTS = {
    "vitre": ((1.0, 1.0, 1.0), 0.02),
    "rampe_rose": ((1.0, 0.75, 0.88), 0.07),
    "rampe_ciel": ((0.7, 0.88, 1.0), 0.07),
    "tube_verre": ((0.9, 0.97, 1.0), 0.08),
}

ROSE = (1.0, 0.3, 0.6)
CIEL = (0.15, 0.6, 1.0)
OR = (1.0, 0.72, 0.08)
ROUGE = (1.0, 0.06, 0.06)
VERT = (0.35, 1.0, 0.35)
BLANC = (1.0, 0.95, 0.9)
ORANGE = (1.0, 0.4, 0.05)

CORRESPONDANCE = {gc.CYAN: CIEL, gc.MAGENTA: ROSE, gc.JAUNE: OR, gc.VIOLET: ORANGE, gc.VERT: VERT, gc.ROUGE: ROUGE,
                  gc.ORANGE: ORANGE, (1.0, 0.2, 0.5): ROSE}
INSERTS = [(n, f, x, y, s, r, CORRESPONDANCE.get(c, c)) for n, f, x, y, s, r, c in gc.INSERTS]
INSERTS = [(n.replace("HACKER", "SAKURA"), f, x, y, s, r, c) for n, f, x, y, s, r, c in INSERTS]
LUMIERES = [
    ("LUMIERE_SLING_G_FF4C9A", CX - 0.15, 0.300, (1.0, 0.3, 0.6)),
    ("LUMIERE_SLING_D_30A0FF", CX + 0.15, 0.300, (0.2, 0.6, 1.0)),
    ("LUMIERE_BUMPERS_FF6080", -0.045, 0.905, (1.0, 0.38, 0.5)),
    ("LUMIERE_COULOIRS_FFC040", -0.060, 1.050, (1.0, 0.75, 0.25)),
    ("LUMIERE_NOYAU_40B0FF", NOYAU[0], NOYAU[1], (0.25, 0.7, 1.0)),
    ("LUMIERE_TERMINAL_FF3020", 0.150, 0.720, (1.0, 0.2, 0.12)),
    ("LUMIERE_CHAMBRE_FF4C9A", -0.060, 0.700, (1.0, 0.3, 0.6)),
    ("LUMIERE_BAS_FFE0C0", CX, 0.210, (1.0, 0.88, 0.75)),
    ("LUMIERE_ORBITE_G_FFC040", -0.275, 0.700, (1.0, 0.75, 0.25)),
    ("LUMIERE_ORBITE_D_FFC040", 0.235, 0.700, (1.0, 0.75, 0.25)),
]
BILLES_RENDU = gc.BILLES_RENDU
LETTRES = "SAKURA"


def _pil_float(img):
    return np.asarray(img.convert("RGB")).astype(np.float32) / 255.0


def _police(taille, fine=False):
    return ImageFont.truetype(am.POLICE_FINE if fine else am.POLICE, int(taille))


def texture_plateau():
    E = 2
    W = 2048 * E
    H = int(W * L_PF / W_PF)
    k = W / W_PF

    def P(x, y):
        return ((x + W_PF / 2) * k, (L_PF - y) * k)

    def R(r):
        return r * k

    img = Image.new("RGB", (W, H), (232, 224, 208))
    d = ImageDraw.Draw(img)
    y_ciel = P(0, 0.47)[1]
    for y in range(0, int(y_ciel), 4):
        t = y / y_ciel
        c = (int(110 + 110 * t), int(170 + 50 * t), int(245 - 30 * t))
        d.rectangle([0, y, W, y + 4], fill=c)
    am.trame(d, 0, int(P(0, 0.95)[1]), W, y_ciel, 26, 4.0, (120, 180, 240))
    rng = np.random.default_rng(41)
    for j in range(7):
        cx, cy = P(rng.uniform(-0.25, 0.22), rng.uniform(0.62, 0.95))
        for i in range(4):
            r = R(rng.uniform(0.014, 0.026))
            x = cx + i * r * 1.3
            d.ellipse([x - r, cy - r * 0.6, x + r, cy + r * 0.6], fill=(255, 255, 255), outline=am.ENCRE, width=5)
    hb = int(P(0, 0.975)[1])
    bande = Image.new("RGB", (W, hb), (0, 0, 0))
    db = ImageDraw.Draw(bande)
    for y in range(hb):
        t = y / hb
        db.line([(0, y), (W, y)], fill=(int(255 - 10 * t), int(130 + 80 * t), int(90 + 70 * t)))
    sx, sy = P(CX, 1.10)
    db.ellipse([sx - R(0.07), sy - R(0.07), sx + R(0.07), sy + R(0.07)], fill=(230, 40, 50))
    db.polygon([P(-0.31, 1.02), P(-0.16, 1.11), P(-0.08, 1.07), P(0.04, 1.13), P(0.18, 1.06), P(0.31, 1.10), P(0.31, 0.97), P(-0.31, 0.97)], fill=(110, 70, 120))
    db.polygon([P(0.00, 1.13), P(0.04, 1.13), P(0.06, 1.118), P(0.02, 1.122)], fill=(255, 255, 255))
    for x0 in (-0.24, -0.12, 0.10, 0.22):
        bx, by = P(x0, 0.99)
        for e in range(3):
            w = R(0.03 - e * 0.006)
            hh = R(0.012)
            yb = by - e * hh * 1.4
            db.rectangle([bx - w * 0.35, yb - hh, bx + w * 0.35, yb], fill=(60, 30, 50))
            db.polygon([(bx - w * 0.6, yb - hh), (bx + w * 0.6, yb - hh), (bx + w * 0.3, yb - hh * 1.5), (bx - w * 0.3, yb - hh * 1.5)], fill=(40, 20, 40))
    masque = Image.linear_gradient("L").resize((W, hb))
    masque = masque.point(lambda v: 255 if v < 170 else int(255 * max(0, (255 - v) / 85)))
    img.paste(bande, (0, 0), masque)
    y_bas_haut = P(0, 0.455)[1]
    y_bas_bas = P(0, 0.07)[1]
    fx, fy = P(CX, 0.27)
    zone = Image.new("RGB", (W, int(y_bas_bas - y_bas_haut)), (238, 232, 222))
    dz = ImageDraw.Draw(zone)
    am.lignes_vitesse(dz, W, fx, fy - y_bas_haut, 170, am.ENCRE, 0.12, 21, 0.8)
    dz.ellipse([fx - R(0.10), fy - y_bas_haut - R(0.075), fx + R(0.10), fy - y_bas_haut + R(0.075)], fill=(238, 232, 222))
    img.paste(zone, (0, int(y_bas_haut)))
    for xa, ya, xb, yb in ((-0.31, 0.455, 0.31, 0.47), (-0.31, 0.445, 0.31, 0.46)):
        pass
    d.polygon([P(-0.31, 0.47), P(0.31, 0.445), P(0.31, 0.432), P(-0.31, 0.457)], fill=(255, 255, 255))
    d.line([P(-0.31, 0.47), P(0.31, 0.445)], fill=am.ENCRE, width=10)
    d.line([P(-0.31, 0.457), P(0.31, 0.432)], fill=am.ENCRE, width=10)
    for k2 in range(60):
        x, y = rng.uniform(-0.29, 0.25), rng.uniform(0.09, 0.98)
        am.petale(d, *P(x, y), R(rng.uniform(0.004, 0.007)), rng.uniform(0, 6.3), (255, int(rng.uniform(140, 190)), int(rng.uniform(180, 215))))
    cx, cy = P(*NOYAU)
    for j in range(5):
        r = R(0.062 + j * 0.0016)
        a0 = 20 + j * 7
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 320 - j * 12, fill=am.ENCRE, width=int(R(0.006) - j * 3))
    tx0, tx1 = P(-0.089, 0.628), P(0.017, 0.603)
    d.rectangle([*tx0, *tx1], fill=(200, 25, 40))
    for j in range(16):
        x = tx0[0] + j * (tx1[0] - tx0[0]) / 16
        d.line([(x, tx0[1]), (x + R(0.012), tx1[1])], fill=(255, 220, 220), width=6)
    d.rectangle([*tx0, *tx1], outline=am.ENCRE, width=8)
    l0, l1 = P(X_LANCEUR, gc.HAUT_LANCEUR), P(W_PF / 2, 0.0)
    d.rectangle([*l0, *l1], fill=(255, 255, 255))
    for j in range(60):
        y = 0.01 + j * 0.015
        d.polygon([P(X_LANCEUR, y), P(X_LANCEUR + 0.010, y), P(W_PF / 2, y + 0.022), P(W_PF / 2 - 0.010, y + 0.022)], fill=(215, 30, 45))
    for pts, c in ((gc.GUIDE_G, (230, 60, 130)), (gc.GUIDE_D, (40, 130, 230))):
        dec = [P(p[0] + (0.012 if pts is gc.GUIDE_G else -0.012), p[1] + 0.004) for p in pts]
        d.line(dec, fill=c, width=int(R(0.004)), joint="curve")
    for s, c in ((gc.SLING_G, (255, 120, 170)), (gc.SLING_D, (90, 170, 255))):
        cxs = sum(p[0] for p in s) / 3
        cys = sum(p[1] for p in s) / 3
        grand = [P(cxs + (p[0] - cxs) * 1.45, cys + (p[1] - cys) * 1.45) for p in s]
        d.polygon(grand, fill=c, outline=am.ENCRE, width=8)
    for bx, by in gc.BUMPERS:
        pts = am.eclat(*P(bx, by), R(0.036), R(0.050), 10, int(bx * 1000) % 97)
        d.polygon(pts, fill=(255, 235, 120), outline=am.ENCRE, width=6)
    d.line([P(*p) for p in arche_points(72, 0.02)], fill=(200, 30, 45), width=int(R(0.003)))
    for x in gc.SEPARATEURS_X:
        d.line([P(x, 1.025), P(x, 1.085)], fill=am.ENCRE, width=int(R(0.004)))
    for x, c in ((gc.KICKBACK_X, (255, 120, 20)), (gc.REINJECTION_X, (40, 140, 240))):
        d.rectangle([*P(x - 0.018, 0.24), *P(x + 0.018, 0.06)], outline=c, width=int(R(0.0025)))
    for nom, forme, x, y, s, rot, coul in INSERTS:
        c8 = tuple(int(255 * v) for v in coul)
        if forme == "fleche":
            pts = [P(*p) for p in forme_fleche(x, y, s * 1.35, rot)]
            d.polygon(pts, fill=am.ENCRE)
            d.line(pts + [pts[0]], fill=c8, width=int(R(0.0018)))
        else:
            r = R(s * 1.6)
            px, py = P(x, y)
            d.ellipse([px - r, py - r, px + r, py + r], fill=am.ENCRE)
            d.ellipse([px - r * 0.86, py - r * 0.86, px + r * 0.86, py + r * 0.86], outline=c8, width=int(R(0.0014)))

    def onomato(chaine, x, y, taille, couleur, rot):
        f = _police(R(taille))
        calque = Image.new("RGBA", (int(R(taille) * len(chaine) * 0.9 + 60), int(R(taille) * 1.6)), (0, 0, 0, 0))
        dc_ = ImageDraw.Draw(calque)
        dc_.text((calque.size[0] / 2, calque.size[1] / 2), chaine, font=f, fill=couleur, stroke_width=int(R(taille) * 0.09), stroke_fill=am.ENCRE, anchor="mm")
        calque = calque.rotate(rot, expand=True, resample=Image.BICUBIC)
        px, py = P(x, y)
        img.paste(calque, (int(px - calque.size[0] / 2), int(py - calque.size[1] / 2)), calque)

    onomato("ZUBAAN!", -0.205, 0.525, 0.026, (255, 220, 40), 12)
    onomato("BAM!", -0.215, 0.205, 0.020, (255, 120, 170), 25)
    onomato("DOKAN!", 0.190, 0.205, 0.018, (90, 170, 255), -25)
    img = img.resize((W // E, H // E), Image.LANCZOS)
    arr = _pil_float(img)
    h2, w2 = arr.shape[:2]
    grain = (fbm(h2, w2, 6, 399, 2) - 0.5) * 0.03
    papier = (fbm(h2, w2, 300, 401, 4) - 0.5) * 0.05
    arr += (grain + papier)[..., None]
    yy = np.linspace(L_PF, 0, h2, dtype=np.float32)[:, None]
    xx = np.linspace(-W_PF / 2, W_PF / 2, w2, dtype=np.float32)[None, :]
    bord = np.minimum(np.minimum(xx + W_PF / 2, W_PF / 2 - xx), np.minimum(yy, L_PF - yy))
    arr *= (0.6 + 0.4 * np.clip(bord / 0.03, 0, 1))[..., None]
    return sauver_image("plateau_manga", np.clip(arr, 0, 1))


def _bande_manga(W, H, cellules, graine):
    img = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(img)
    n = len(cellules)
    marge = int(H * 0.06)
    x = marge
    largeur = (W - marge * (n + 1)) / n
    rng = np.random.default_rng(graine)
    for k, nom in enumerate(cellules):
        incl = int(rng.uniform(-0.08, 0.08) * H)
        x0, x1 = x, x + largeur
        poly = [(x0 + incl, marge), (x1 + incl, marge), (x1 - incl, H - marge), (x0 - incl, H - marge)]
        cel = am._cellule(nom, 512).resize((int(largeur + 2 * abs(incl)), H - 2 * marge), Image.LANCZOS)
        masque = Image.new("L", img.size, 0)
        ImageDraw.Draw(masque).polygon(poly, fill=255)
        calque = Image.new("RGB", img.size)
        calque.paste(cel, (int(x0 - abs(incl)), marge))
        img.paste(calque, (0, 0), masque)
        d.polygon(poly, outline=am.ENCRE, width=8)
        x += largeur + marge
    return img


def texture_flanc():
    img = _bande_manga(2048, 768, ["visage", "danger", "ville", "puce"], 3)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 2048, 14], fill=(200, 25, 40))
    d.rectangle([0, 754, 2048, 768], fill=(200, 25, 40))
    return sauver_image("flanc_manga", _pil_float(img))


def texture_fronton():
    W, H = 1092, 1024
    img = Image.new("RGB", (W, H), (20, 24, 60))
    d = ImageDraw.Draw(img)
    am.lignes_vitesse(d, W, W / 2, H * 0.17, 120, (60, 70, 130), 0.2, 33, 0.7)
    haut = int(H * 0.40)
    bas = Image.new("RGB", (W, H - haut), am.PAPIER)
    db = ImageDraw.Draw(bas)
    hb = H - haut
    for y in range(hb):
        t = y / hb
        db.line([(0, y), (W, y)], fill=(int(255 - 20 * t), int(200 - 110 * t), int(140 - 60 * t)))
    db.ellipse([W * 0.5 - 170, 20, W * 0.5 + 170, 360], fill=(230, 40, 50), outline=am.ENCRE, width=6)
    am.lignes_vitesse(db, W, W * 0.5, hb * 0.45, 80, (255, 245, 230), 0.33, 9, 0.6)
    dragon_img = Image.new("RGB", (620, 620), (255, 0, 255))
    am.dragon(ImageDraw.Draw(dragon_img), 620)
    m = Image.eval(dragon_img.convert("L"), lambda v: 255)
    arr = np.asarray(dragon_img)
    cle = ((arr[..., 0] > 250) & (arr[..., 1] < 5) & (arr[..., 2] > 250))
    masque = Image.fromarray(((~cle) * 255).astype(np.uint8))
    dragon_img = dragon_img.transpose(Image.FLIP_LEFT_RIGHT)
    masque = masque.transpose(Image.FLIP_LEFT_RIGHT)
    bas.paste(dragon_img, (W - 640, -120), masque)
    heros_img = Image.new("RGB", (520, 520), (255, 0, 255))
    am.heros(ImageDraw.Draw(heros_img), 520, 260, 250, 0.9, 0.6)
    arr = np.asarray(heros_img)
    cle = ((arr[..., 0] > 250) & (arr[..., 1] < 5) & (arr[..., 2] > 250))
    bas.paste(heros_img, (-30, hb - 470), Image.fromarray(((~cle) * 255).astype(np.uint8)))
    am.texte_contour(db, "VS", W * 0.55, hb * 0.62, 150, am.OR, am.ENCRE, 9)
    am.pluie_petales(db, W, 30, 77)
    img.paste(bas, (0, haut))
    d.line([(0, haut), (W, haut)], fill=am.ENCRE, width=10)
    d.rectangle([5, 5, W - 5, H - 5], outline=(200, 25, 40), width=14)
    return sauver_image("fronton_manga", _pil_float(img))


def texture_tablier():
    W, H = 1024, 256
    img = Image.new("RGB", (W, H), am.PAPIER)
    d = ImageDraw.Draw(img)
    am.trame(d, 0, 0, W, H, 12, 2.2, (230, 200, 210))
    d.rectangle([0, H * 0.42, W, H * 0.58], fill=(200, 25, 40))
    am.pluie_petales(d, W, 14, 8)
    d.rectangle([4, 4, W - 4, H - 4], outline=am.ENCRE, width=8)
    return sauver_image("tablier_manga", _pil_float(img))


def texture_ecran():
    W, H = 128, 32
    grille = [[(0.0, 0.0, 0.0) for _ in range(W)] for _ in range(H)]
    for k in range(14):
        x = (k * 37) % W
        y = (k * 11) % 22 + 8
        grille[y][x] = (1.0, 0.45, 0.7)
        if x + 1 < W:
            grille[y][x + 1] = (0.8, 0.3, 0.55)
    s = "HISSATSU"
    police_dmd.dessiner_texte(grille, s, (W - police_dmd.largeur_texte(s, 2)) // 2, 3, (1.0, 0.35, 0.6), 2)
    s = "5,180,400"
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
                c = np.array((0.03, 0.015, 0.02), np.float32)
            img[y * C:(y + 1) * C, x * C:(x + 1) * C] = pt * c
    return sauver_image("ecran_manga", img)


def materiaux():
    tex = {
        "pf": texture_plateau(), "flanc": texture_flanc(), "fronton": texture_fronton(),
        "tablier": texture_tablier(), "carte": gf.texture_carte(), "grille": gf.texture_grille(),
        "ecran": texture_ecran(), "atlas": am.texture_atlas(),
    }
    return {
        "plateau": mat("plateau_manga", rugo=0.2, coat=1.0, image=tex["pf"]),
        "bois": mat("bois_contreplaque", (0.32, 0.22, 0.14), rugo=0.6),
        "caisse": mat("laque_rouge", (0.30, 0.012, 0.016), metal=0.1, rugo=0.2, coat=1.0),
        "flanc": mat("flanc_manga", rugo=0.3, coat=0.8, image=tex["flanc"], image_emission=True, force=0.15),
        "chrome": mat("chrome", (0.92, 0.92, 0.94), metal=1.0, rugo=0.07),
        "chrome_satin": mat("acier_satine", (0.6, 0.62, 0.66), metal=1.0, rugo=0.28),
        "chrome_noir": mat("laque_noire", (0.02, 0.018, 0.02), metal=0.3, rugo=0.15, coat=1.0),
        "noir_mat": mat("metal_noir", (0.02, 0.02, 0.025), metal=0.7, rugo=0.42),
        "anodise": mat("anodise_or", (0.8, 0.55, 0.15), metal=1.0, rugo=0.22),
        "caoutchouc": mat("caoutchouc_blanc", (0.75, 0.74, 0.72), rugo=0.7),
        "caoutchouc_noir": mat("caoutchouc_rouge", (0.45, 0.02, 0.03), rugo=0.75),
        "plastique_blanc": mat("plastique_blanc", (0.85, 0.84, 0.82), rugo=0.25),
        "batte": mat("batte_blanche", (0.92, 0.93, 0.95), rugo=0.2),
        "vitre": mat("vitre", (0.85, 0.9, 0.95), rugo=0.0, alpha=0.06),
        "rampe": mat("rampe_rose", (1.0, 0.6, 0.8), rugo=0.03, alpha=0.32),
        "rampe_m": mat("rampe_ciel", (0.5, 0.8, 1.0), rugo=0.03, alpha=0.32),
        "tube_verre": mat("tube_verre", (0.8, 0.95, 1.0), rugo=0.02, alpha=0.2),
        "trou": mat("trou_noir", (0.003, 0.003, 0.004), rugo=0.9),
        "or_deco": mat("or_brillant", (1.0, 0.75, 0.2), metal=1.0, rugo=0.15, emission=(1.0, 0.6, 0.1), force=1.2),
        "blanc_texte": mat("encre", (0.012, 0.01, 0.014), rugo=0.4),
        "tablier": mat("tablier_manga", rugo=0.4, image=tex["tablier"], image_emission=True, force=0.3),
        "carte": mat("carte_regles", rugo=0.6, image=tex["carte"]),
        "grille": mat("grille_hp", rugo=0.5, metal=0.6, image=tex["grille"]),
        "fronton": mat("fronton_manga", image=tex["fronton"], image_emission=True, force=1.1, rugo=0.15),
        "ecran": mat("ECRAN_dmd", image=tex["ecran"], image_emission=True, force=3.0, rugo=0.2),
        "logo": mat("logo_sakura", (1.0, 0.08, 0.2), rugo=0.2, emission=(1.0, 0.06, 0.2), force=1.6),
        "cible": mat("cible_or", (1.0, 0.75, 0.05), rugo=0.3, emission=(1.0, 0.6, 0.0), force=0.6),
        "tombante": mat("masque_oni", (0.7, 0.03, 0.03), rugo=0.35, emission=(1.0, 0.05, 0.02), force=0.5),
        "bumper_corps": mat("bumper_corps", (0.9, 0.88, 0.85), rugo=0.3),
        "bumper_rouge": mat("chapeau_rose", (1.0, 0.35, 0.6), rugo=0.12, alpha=0.93, emission=(1.0, 0.25, 0.55), force=5.0),
        "bumper_bleu": mat("chapeau_ciel", (0.2, 0.6, 1.0), rugo=0.12, alpha=0.93, emission=(0.15, 0.55, 1.0), force=5.0),
        "bouton_rouge": mat("bouton_rouge", (1.0, 0.1, 0.05), rugo=0.15, emission=(1.0, 0.1, 0.05), force=2.0),
        "bouton_vert": mat("bouton_vert", (0.1, 1.0, 0.4), rugo=0.15, emission=(0.1, 1.0, 0.4), force=2.0),
        "bouton_bleu": mat("bouton_rose", (1.0, 0.4, 0.7), rugo=0.15, alpha=0.9, emission=(1.0, 0.35, 0.65), force=1.5),
        "flash_rouge": mat("flash_rose", (1.0, 0.35, 0.6), rugo=0.1, alpha=0.85, emission=(1.0, 0.3, 0.55), force=3.0),
        "flash_bleu": mat("flash_ciel", (0.2, 0.6, 1.0), rugo=0.1, alpha=0.85, emission=(0.15, 0.55, 1.0), force=3.0),
        "pommeau": mat("pommeau_lanceur", (1.0, 0.3, 0.5), rugo=0.1, alpha=0.9),
        "verre_ecran": mat("verre_ecran", (0.02, 0.02, 0.02), rugo=0.05, alpha=0.25),
        "art": mat("plastiques_manga", rugo=0.2, coat=0.8, image=tex["atlas"], image_emission=True, force=0.35),
        "art_lumineux": mat("panneaux_manga", rugo=0.15, coat=1.0, image=tex["atlas"], image_emission=True, force=1.2),
        "neon_cyan": mat("led_ciel", (0.2, 0.6, 1.0), rugo=0.3, emission=(0.15, 0.55, 1.0), force=6.0),
        "neon_magenta": mat("led_rose", (1.0, 0.35, 0.6), rugo=0.3, emission=(1.0, 0.25, 0.55), force=6.0),
        "neon_jaune": mat("led_or", (1.0, 0.75, 0.2), rugo=0.3, emission=(1.0, 0.65, 0.1), force=5.0),
        "neon_violet": mat("led_rouge", (1.0, 0.1, 0.1), rugo=0.3, emission=(1.0, 0.06, 0.05), force=6.0),
        "carbone": mat("laque_noire_mate", (0.02, 0.018, 0.02), rugo=0.4),
        "helice": mat("helice", (0.1, 0.1, 0.12), rugo=0.4, alpha=0.6),
        "blindage": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "visiere": mat("yeux_dragon", (1.0, 0.85, 0.1), rugo=0.1, emission=(1.0, 0.75, 0.05), force=5.0),
        "immeuble": mat("bois_sombre", (0.05, 0.025, 0.02), rugo=0.5),
        "pierre": mat("pierre", (0.18, 0.17, 0.16), rugo=0.85),
        "bois_rouge": mat("bois_vermillon", (0.62, 0.05, 0.02), rugo=0.4, coat=0.5),
        "tuile": mat("tuile_bleue", (0.04, 0.05, 0.08), metal=0.3, rugo=0.35),
        "or": mat("or_massif", (1.0, 0.72, 0.25), metal=1.0, rugo=0.2),
        "lanterne_papier": mat("lanterne_papier", (1.0, 0.25, 0.15), rugo=0.6, emission=(1.0, 0.35, 0.12), force=3.0),
        "sakura": mat("sakura", (1.0, 0.25, 0.5), rugo=0.7, emission=(1.0, 0.2, 0.45), force=0.15),
        "sakura_clair": mat("sakura_clair", (1.0, 0.5, 0.7), rugo=0.7, emission=(1.0, 0.45, 0.65), force=0.15),
        "ecorce": mat("ecorce", (0.06, 0.03, 0.025), rugo=0.8),
        "ecaille": mat("ecailles_dragon", (0.03, 0.35, 0.12), metal=0.5, rugo=0.3, coat=0.6),
        "ecaille_sombre": mat("ecailles_sombres", (0.01, 0.08, 0.03), metal=0.4, rugo=0.4),
        "ecaille_ventre": mat("ventre_dragon", (0.8, 0.6, 0.25), rugo=0.4),
        "criniere": mat("criniere_dragon", (1.0, 0.15, 0.05), rugo=0.5, emission=(1.0, 0.2, 0.05), force=0.6),
        "corne": mat("corne_ivoire", (0.9, 0.85, 0.7), rugo=0.35),
        "yeux": mat("yeux_dragon", (1.0, 0.85, 0.1), rugo=0.1, emission=(1.0, 0.75, 0.05), force=5.0),
        "yeux_oni": mat("yeux_oni", (1.0, 0.9, 0.2), rugo=0.2, emission=(1.0, 0.85, 0.1), force=3.0),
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
    for nom in ("construire_bumper", "construire_cibles", "construire_terminal", "construire_tombantes",
                "construire_spinner", "jouets_plateau", "textes", "decor_caisse"):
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


def construire_bumper(i, x, y, m_chapeau, P, M):
    nom = "BUMPER_%d" % i
    vide(nom, (x, y, 0), P)
    cylindre(nom + "_SOCLE", 0.036, 0.004, (x, y, 0), M["chrome_noir"], P, segments=40, biseau=0.0015)
    cylindre(nom + "_JUPE", 0.034, 0.003, (x, y, 0.009), M["plastique_blanc"], P, segments=40, r2=0.028)
    cylindre(nom + "_CORPS", 0.024, 0.030, (x, y, 0.004), M["bumper_corps"], P, segments=40)
    for k in range(3):
        tore("%s_LED_%d" % (nom, k), 0.0243, 0.0009, (x, y, 0.012 + k * 0.008), m_chapeau, P, seg=40, seg2=6)
    tore(nom + "_ANNEAU", 0.030, 0.0025, (x, y, 0.014), M["or"], P)
    for k in range(5):
        a = math.pi / 2 + k * 2 * math.pi / 5
        o = sphere("%s_PETALE_%d" % (nom, k), 0.0125, (x + math.cos(a) * 0.012, y + math.sin(a) * 0.012, 0.037), m_chapeau, P, seg=16, anneaux=8, echelle_z=0.45)
        o.scale = (1.0, 0.75, 1.0)
        o.rotation_euler = (0, 0, a)
    sphere(nom + "_COEUR", 0.006, (x, y, 0.040), M["or"], P, seg=12, anneaux=8, echelle_z=0.6)


def construire_cibles(P, M):
    y = gc.CIBLES_Y
    for i, x in enumerate(gc.CIBLES_X):
        nom = "CIBLE_%d" % (i + 1)
        boite(nom + "_SUPPORT", 0.014, 0.004, 0.028, (x, y + 0.004, 0.014), M["chrome_noir"], P, biseau=0.0008)
        boite(nom, 0.020, 0.004, 0.024, (x, y - 0.0005, 0.016), M["cible"], P, biseau=0.0012)
        texte(nom + "_LETTRE", "KEN"[i], 0.010, (x, y - 0.0028, 0.016), M["blanc_texte"], P, rot=(math.pi / 2, 0, 0))
        prisme("COL_" + nom, [(x - 0.011, y - 0.003), (x + 0.011, y - 0.003), (x + 0.011, y + 0.006), (x - 0.011, y + 0.006)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_terminal(P, M):
    x, y, d = gc.TROU_TERMINAL
    dn = Vector(d).normalized()
    c = Vector((x, y)) - dn * 0.036
    ang = math.atan2(d[0], -d[1])
    g = vide("TERMINAL", (c.x, c.y, 0.0), P)
    g.rotation_euler = (0, 0, ang)
    boite("SANCTUAIRE_SOCLE", 0.054, 0.024, 0.006, (0, 0.004, 0.003), M["pierre"], g, biseau=0.001)
    boite("SANCTUAIRE_CORPS", 0.046, 0.018, 0.030, (0, 0.006, 0.021), M["bois_rouge"], g, biseau=0.001)
    dm.toit("SANCTUAIRE_TOIT", 0, 0.006, 0.036, 0.046, 0.018, 0.014, 0.006, M["tuile"], g)
    cylindre("SANCTUAIRE_FLECHE", 0.0012, 0.008, (0, 0.006, 0.049), M["or"], g, segments=8)
    bm = bmesh.new()
    u0, v0, u1, v1 = am.uv_cellule("hack")
    coins = [(-0.018, -0.0032, 0.009), (0.018, -0.0032, 0.009), (0.018, -0.0032, 0.033), (-0.018, -0.0032, 0.033)]
    f = bm.faces.new([bm.verts.new(p) for p in coins])
    lay = bm.loops.layers.uv.new("UVMap")
    for l in f.loops:
        l[lay].uv = (u0 + (u1 - u0) * (0.1 + 0.8 * (l.vert.co.x + 0.018) / 0.036), v0 + (v1 - v0) * (0.05 + 0.9 * (l.vert.co.z - 0.009) / 0.024))
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    objet_bm("TERMINAL_ECRAN", bm, M["art_lumineux"], g)
    for sx in (-1, 1):
        dm.lanterne("SANCTUAIRE_LANTERNE_%d" % (sx + 1), (sx * 0.028, -0.004, 0.024), M, g, echelle=0.35, fil=0.012)
    pts = [tuple(Vector((x, y)) - dn * 0.036 + Vector((px * math.cos(ang) - py * math.sin(ang), px * math.sin(ang) + py * math.cos(ang)))) for px, py in ((-0.026, -0.008), (0.026, -0.008), (0.026, 0.016), (-0.026, 0.016))]
    prisme("COL_TERMINAL", pts, -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_tombantes(P, M):
    y = gc.TOMBANTES_Y
    boite("TOMBANTES_FENTE", 0.100, 0.014, 0.0008, (-0.034, y, 0.0002), M["noir_mat"], P)
    for i, x in enumerate(gc.TOMBANTES_X):
        nom = "TOMBANTE_%d" % (i + 1)
        o = boite(nom, 0.022, 0.005, 0.026, (x, y, 0.013), M["tombante"], P, biseau=0.0012)
        dm.masque_oni(nom + "_ONI", M["tombante"], M, o)
        prisme("COL_" + nom, [(x - 0.0115, y - 0.004), (x + 0.0115, y - 0.004), (x + 0.0115, y + 0.004), (x - 0.0115, y + 0.004)], -0.005, 0.10, gf.MAT_COL, P, lisse=None)
    for s, x in zip((-1, 1), gc.TOMBANTES_BORDS):
        poteau("TOMBANTES_POTEAU_%d" % (s + 1), (x, y), P, M, h=0.03)
        prisme("COL_TOMBANTES_BORD_%d" % (s + 1), gf.contour_epais([(x, y - 0.004), (x, y + 0.004)], 0.004), -0.005, 0.10, gf.MAT_COL, P, lisse=None)


def construire_spinner(P, M):
    x, y = gc.SPINNER
    for s in (-1, 1):
        cylindre("SPINNER_MONTANT_%d" % (s + 1), 0.0016, 0.032, (x + s * 0.0215, y, 0), M["bois_rouge"], P, segments=8)
    cylindre("SPINNER_AXE", 0.0014, 0.045, (x - 0.0225, y, 0.031), M["or"], P, segments=8, axe="X")
    v = vide("SPINNER_VOLET", (x, y, 0.031), P)
    gf.objet_bm("SPINNER_PLAQUE", gf.bm_boite(0.036, 0.0015, 0.020, (0, 0, -0.0105), biseau=0.0005, segments=1), M["plastique_blanc"], v)
    boite("SPINNER_LED", 0.030, 0.0005, 0.003, (0, -0.001, -0.004), M["neon_magenta"], v)
    texte("SPINNER_MOTIF", "ZEN", 0.008, (0, -0.0009, -0.013), M["blanc_texte"], v, rot=(math.pi / 2, 0, 0))


def decor_caisse(racine, M):
    xo = gf.CAB_W / 2
    for s in (-1, 1):
        y0, y1 = gf.CAB_Y0 + 0.02, gf.CAB_Y1 - 0.02
        dc.neon("LED_FLANC_HAUT_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.z_haut(y0) - 0.03), (s * (xo + 0.002), y1, gf.z_haut(y1) - 0.03)], 0.0028, M["neon_jaune"], racine)
        dc.neon("LED_FLANC_BAS_%d" % (s + 1), [(s * (xo + 0.002), y0, gf.Z_BAS + 0.012), (s * (xo + 0.002), y1, gf.Z_BAS + 0.012)], 0.0028, M["neon_jaune"], racine)
        for sy in (-1, 1):
            yy = sy * (gf.CAB_Y1 - 0.005)
            dc.neon("LED_PIED_%d_%d" % (s + 1, sy + 1), [(s * (xo + 0.004), yy, 0.06), (s * (xo + 0.004), yy, gf.Z_BAS - 0.02)], 0.003, M["neon_magenta"], racine)
    y0, y1 = gf.BB_Y0, gf.CAB_Y1
    z0, z1 = gf.BB_Z0, gf.BB_Z0 + gf.BB_H
    for s in (-1, 1):
        dc.neon("LED_FRONTON_%d" % (s + 1), [(s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z0 + 0.01), (s * (gf.BB_W / 2 + 0.002), y0 + 0.004, z1 - 0.01)], 0.003, M["neon_jaune"], racine)
    yc = (y0 + y1) / 2
    dm.torii("TORII_FRONTON", (0.0, yc, z1), gf.BB_W * 0.95, 0.20, M, racine)
    for s in (-1, 1):
        dm.lanterne("LANTERNE_FRONTON_%d" % (s + 1), (s * gf.BB_W * 0.34, y0 - 0.02, z1 + 0.13), M, racine, echelle=2.6, fil=0.016)
    dm.pagode("PAGODE_FRONTON", 0.0, yc + 0.04, 3, 3.0, M, racine)
    bpy.data.objects["PAGODE_FRONTON"].location.z = z1
    for k, x in enumerate((-0.235, 0.235)):
        dm.arbre_sakura("SAKURA_FRONTON_%d" % k, x, yc + 0.07, 0.22, M, racine, graine=20 + k)
        bpy.data.objects["SAKURA_FRONTON_%d" % k].location.z = z1


def jouets_plateau(P, M):
    for nom, pts, cellule in (("PANNEAU_RAMPE_G", gc.RAMPE_G_PTS, "jackpot"), ("PANNEAU_RAMPE_D", gc.RAMPE_D_PTS, "surcharge")):
        g, poteaux = dc.panneau(nom, pts[0], pts[1], 0.062, 0.050, 0.024, cellule, M, P)
        for k, (x, y) in enumerate(poteaux):
            gc.col_poteau("COL_%s_%d" % (nom, k), x, y, 0.0032, P)
    dc.noyau("NOYAU", NOYAU, R_NOYAU, M, P)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        gc.col_poteau("COL_NOYAU_PYLONE_%d" % k, NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012), 0.0035, P)
    for k, (r, z, m) in enumerate(((0.027, 0.048, M["neon_cyan"]), (0.021, 0.058, M["neon_magenta"]))):
        a = vide("NOYAU_ANNEAU_%d" % (k + 1), (NOYAU[0], NOYAU[1], z), P)
        tore("NOYAU_ANNEAU_%d_TORE" % (k + 1), r, 0.0013, (0, 0, 0), m, a, seg=48, seg2=8)
        for j in range(5):
            aa = j * 2 * math.pi / 5
            o = sphere("NOYAU_ANNEAU_%d_PETALE_%d" % (k + 1, j), 0.0032, (r * math.cos(aa), r * math.sin(aa), 0), M["sakura_clair"], a, seg=10, anneaux=6, echelle_z=0.4)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        px, py = NOYAU[0] + math.cos(a) * (R_NOYAU + 0.012), NOYAU[1] + math.sin(a) * (R_NOYAU + 0.012)
        dp.tube("NOYAU_BRAS_%d" % k, [(px, py, 0.019), (px - math.cos(a) * 0.008, py - math.sin(a) * 0.008, 0.044), (NOYAU[0] + math.cos(a) * 0.027, NOYAU[1] + math.sin(a) * 0.027, 0.048)], 0.0011, M["bois_rouge"], P, seg=6)
    gc.col_poteau("COL_TETE_IA", TETE_IA[0], TETE_IA[1], 0.0055, P)
    dm.tete_dragon("DRAGON", (TETE_IA[0], TETE_IA[1], 0.056), math.radians(10), M, P, echelle=1.2)
    for k in range(5):
        a = k * 2 * math.pi / 5
        sphere("DRAGON_NUAGE_%d" % k, 0.007, (TETE_IA[0] + math.cos(a) * 0.009, TETE_IA[1] + math.sin(a) * 0.009, 0.002), M["plastique_blanc"], P, seg=12, anneaux=8, echelle_z=0.6)
    dm.lanterne("LANTERNE", (0.262, 1.068, 0.062), M, P, echelle=1.3)
    dp.tube("LANTERNE_BRAS", [(0.262, 1.074, 0.086), (0.285, 1.10, 0.09), (0.298, 1.12, 0.07), (0.298, 1.12, 0.0)], 0.0016, M["ecorce"], P, seg=8)
    cylindre("LANTERNE_FIL", 0.0004, 0.013, (0.262, 1.072, 0.0745), M["carbone"], P, segments=6)
    rc = W_PF / 2 + 0.018
    hors = lambda x, y, m=0.0: (x ** 2 + (y - gf.CENTRE_ARCHE[1]) ** 2) > (rc + m) ** 2 and y > gf.CENTRE_ARCHE[1]
    if hors(-0.262, 1.112, 0.012):
        dm.pagode("PAGODE_G", -0.262, 1.112, 3, 1.25, M, P)
    for k, (x, y, h) in enumerate(((-0.205, 1.128, 0.07), (-0.288, 1.035, 0.05), (-0.160, 1.140, 0.045), (0.205, 1.125, 0.05), (0.160, 1.140, 0.04))):
        if hors(x, y, 0.005):
            dm.arbre_sakura("SAKURA_%d" % k, x, y, h, M, P, graine=k + 3)
    if hors(0.232, 1.100, 0.008):
        dm.pagode("PAGODE_D", 0.232, 1.100, 2, 0.9, M, P)
    dm.katana("KATANA", (-0.292, 0.300), (-0.292, 0.392), 0.0495, M, P)


def textes(P, M):
    B = M["blanc_texte"]
    texte("TEXTE_TITRE_1", TITRE_1, 0.020, (0.140, 0.505, 0.0003), M["logo"], P, espacement=1.15)
    texte("TEXTE_TITRE_2", TITRE_2, 0.017, (0.140, 0.478, 0.0003), M["or_deco"], P, espacement=1.15)
    texte("TEXTE_LOCK", "DOJO", 0.0062, (-0.030, 0.570, 0.0003), B, P)
    texte("TEXTE_TERMINAL", "SANCTUAIRE", 0.0050, (0.118, 0.622, 0.0003), B, P, rot=(0, 0, gc.angle_vers(0.122, 0.640, 0.145, 0.700)))
    texte("TEXTE_PORT", "TORII", 0.0055, (-0.150, 0.392, 0.0003), B, P)
    texte("TEXTE_TIR", "SHOOT AGAIN", 0.0072, (CX, 0.208, 0.0003), B, P)
    texte("TEXTE_EXTRA", "EXTRA BALL", 0.0060, (CX, 0.361, 0.0003), B, P)
    texte("TEXTE_RAMPE_G", "RAMPE", 0.0085, (-0.112, 0.300, 0.0003), B, P, rot=(0, 0, math.pi / 2 + 0.2))
    texte("TEXTE_RAMPE_D", "RAMPE", 0.0085, (0.090, 0.320, 0.0003), B, P, rot=(0, 0, math.pi / 2 - 0.04))
    texte("TEXTE_ORBITE_G", "ORBITE", 0.0075, (-0.2765, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_ORBITE_D", "ORBITE", 0.0075, (0.2350, 0.655, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_KICKBACK", "KICKBACK", 0.0058, (gc.KICKBACK_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_REINJECTION", "2E VIE", 0.0062, (gc.REINJECTION_X, 0.248, 0.0003), B, P, rot=(0, 0, math.pi / 2))
    texte("TEXTE_NOYAU", "ORBE DE KI", 0.0055, (NOYAU[0], NOYAU[1] - 0.040, 0.0003), B, P)
    texte("TEXTE_ONI", "ONI", 0.0060, (-0.034, 0.640, 0.0003), B, P)
    for i, c in enumerate("ZEN"):
        texte("TEXTE_COULOIR_%d" % (i + 1), c, 0.010, (gc.COULOIRS_X[i], 0.993, 0.0003), B, P)
    for i, (x, y) in enumerate(((CX - 0.03, 0.280), (CX - 0.01, 0.302), (CX + 0.01, 0.302), (CX + 0.03, 0.280))):
        texte("TEXTE_BONUS_%d" % (i + 2), "%dX" % (i + 2), 0.0052, (x, y - 0.0122, 0.0003), B, P)
    for k, (x, y) in enumerate(gc.lettres_hacker()):
        texte("TEXTE_SAKURA_%d" % (k + 1), LETTRES[k], 0.0100, (x, y - 0.0036, 0.0006), B, P)


def exporter():
    gf.exporter(SORTIE_GLB)


if __name__ == "__main__":
    construire()
    exporter()
    print("Export termine :", SORTIE_GLB)
