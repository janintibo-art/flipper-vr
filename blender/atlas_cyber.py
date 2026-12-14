import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

import generer_flipper as gf

CELLULE = 512
COLONNES = 4
LIGNES = 2
POLICE = os.path.join(gf.RACINE, "assets", "polices", "InterDisplay-BlackItalic.otf")
POLICE_FINE = os.path.join(gf.RACINE, "assets", "polices", "Inter-Bold.otf")
CELLULES = {"visage": 0, "ville": 1, "puce": 2, "danger": 3, "jackpot": 4, "surcharge": 5, "hack": 6, "noyau": 7}
CYAN = (20, 230, 255)
MAGENTA = (255, 40, 190)
JAUNE = (255, 220, 40)
VIOLET = (140, 60, 255)


def uv_cellule(nom):
    i = CELLULES[nom]
    c, l = i % COLONNES, i // COLONNES
    u0, u1 = c / COLONNES, (c + 1) / COLONNES
    v1 = 1 - l / LIGNES
    v0 = 1 - (l + 1) / LIGNES
    return u0, v0, u1, v1


def _fond(d, s, c1, c2):
    for y in range(s):
        t = y / s
        d.line([(0, y), (s, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))


def _lueur(img, calque, rayon=10, force=1.6):
    flou = calque.filter(ImageFilter.GaussianBlur(rayon))
    flou = Image.eval(flou, lambda v: min(255, int(v * force)))
    return ImageChops.add(ImageChops.add(img, flou), calque)


def _grille(d, s, couleur, pas=32):
    for k in range(0, s, pas):
        d.line([(k, 0), (k, s)], fill=couleur, width=1)
        d.line([(0, k), (s, k)], fill=couleur, width=1)


def _cadre_neon(calque, s, couleur, m=14, ep=6):
    d = ImageDraw.Draw(calque)
    d.rounded_rectangle([m, m, s - m, s - m], radius=28, outline=couleur, width=ep)


def _texte(d, s, chaine, y, taille, couleur, police=POLICE, x=None):
    f = ImageFont.truetype(police, taille)
    l = d.textlength(chaine, font=f)
    while l > s * 0.86 and taille > 20:
        taille -= 4
        f = ImageFont.truetype(police, taille)
        l = d.textlength(chaine, font=f)
    d.text(((s - l) / 2 if x is None else x, y), chaine, font=f, fill=couleur)


def _immeubles(d, s, base, graine, teinte, fenetres, hmax=0.6, echelle=1.0, proba=0.35):
    rng = np.random.default_rng(graine)
    x = -10
    e = echelle
    while x < s:
        w = int(rng.uniform(s * 0.06, s * 0.15))
        h = int(rng.uniform(s * 0.18, s * hmax))
        d.rectangle([x, base - h, x + w, base], fill=teinte)
        if rng.random() < 0.3:
            d.line([(x + w // 2, base - h), (x + w // 2, base - h - s * 0.06)], fill=teinte, width=max(3, int(2 * e)))
        allume = rng.random() < 0.8
        couleur_immeuble = fenetres[int(rng.integers(len(fenetres)))]
        for fy in range(base - h + int(8 * e), base - int(6 * e), int(12 * e)):
            for fx in range(x + int(5 * e), x + w - int(5 * e), int(10 * e)):
                if allume and rng.random() < proba:
                    c = couleur_immeuble if rng.random() < 0.8 else fenetres[int(rng.integers(len(fenetres)))]
                    d.rectangle([fx, fy, fx + int(4 * e), fy + int(5 * e)], fill=c)
        if rng.random() < 0.25 and w > 20 * e:
            y0 = base - h + int(rng.uniform(0.15, 0.5) * h)
            d.rectangle([x + 3 * e, y0, x + 6 * e, y0 + h * 0.25], fill=fenetres[int(rng.integers(len(fenetres)))])
        x += w + int(rng.uniform(0, 8 * e))


def _cellule(nom, s):
    img = Image.new("RGB", (s, s), (0, 0, 0))
    d = ImageDraw.Draw(img)
    neon = Image.new("RGB", (s, s), (0, 0, 0))
    dn = ImageDraw.Draw(neon)
    if nom == "visage":
        _fond(d, s, (40, 5, 60), (5, 5, 25))
        _grille(d, s, (40, 20, 70), 28)
        cx, cy = s * 0.5, s * 0.5
        d.polygon([(cx - s * 0.22, cy - s * 0.25), (cx + s * 0.22, cy - s * 0.25), (cx + s * 0.25, cy + s * 0.05),
                   (cx + s * 0.12, cy + s * 0.33), (cx - s * 0.12, cy + s * 0.33), (cx - s * 0.25, cy + s * 0.05)], fill=(150, 160, 175))
        d.polygon([(cx, cy - s * 0.25), (cx + s * 0.22, cy - s * 0.25), (cx + s * 0.25, cy + s * 0.05),
                   (cx + s * 0.12, cy + s * 0.33), (cx, cy + s * 0.33)], fill=(95, 100, 120))
        d.polygon([(cx - s * 0.30, cy - s * 0.18), (cx - s * 0.24, cy - s * 0.42), (cx + s * 0.24, cy - s * 0.42), (cx + s * 0.30, cy - s * 0.18),
                   (cx + s * 0.22, cy - s * 0.25), (cx - s * 0.22, cy - s * 0.25)], fill=(30, 30, 45))
        dn.rectangle([cx - s * 0.2, cy - s * 0.06, cx + s * 0.2, cy + s * 0.01], fill=MAGENTA)
        d.rectangle([cx - s * 0.2, cy - s * 0.06, cx + s * 0.2, cy + s * 0.01], fill=(90, 10, 60))
        for k in range(5):
            dn.line([(cx - s * 0.08 + k * s * 0.04, cy + s * 0.2), (cx - s * 0.08 + k * s * 0.04, cy + s * 0.27)], fill=CYAN, width=5)
        for sx in (-1, 1):
            dn.line([(cx + sx * s * 0.25, cy + s * 0.05), (cx + sx * s * 0.42, cy + s * 0.05), (cx + sx * s * 0.42, cy + s * 0.45)], fill=CYAN, width=6)
        _cadre_neon(neon, s, VIOLET)
    elif nom == "ville":
        _fond(d, s, (60, 10, 70), (240, 60, 110))
        d.ellipse([s * 0.3, s * 0.12, s * 0.7, s * 0.52], fill=(255, 150, 60))
        for k in range(8):
            y = s * 0.32 + k * s * 0.025
            d.rectangle([0, y, s, y + 2 + k], fill=(60, 10, 70))
        _immeubles(d, s, int(s * 0.72), 11, (35, 10, 55), [(255, 120, 200), (80, 220, 255)], 0.55)
        _immeubles(d, s, int(s * 0.95), 13, (10, 5, 20), [CYAN, MAGENTA, JAUNE], 0.6)
        for k in range(18):
            yy = s * 0.72 + k * 14
            dn.line([(0, yy), (s, yy)], fill=(int(30 + k * 6), 10, int(60 + k * 8)), width=1)
        dn.rectangle([s * 0.12, s * 0.48, s * 0.17, s * 0.68], fill=CYAN)
        dn.rectangle([s * 0.78, s * 0.4, s * 0.83, s * 0.62], fill=MAGENTA)
        _cadre_neon(neon, s, CYAN)
    elif nom == "puce":
        _fond(d, s, (5, 25, 30), (5, 10, 15))
        rng = np.random.default_rng(31)
        for k in range(46):
            y = rng.uniform(0.05, 0.95) * s
            x0 = 0 if k % 2 else s
            x1 = rng.uniform(0.25, 0.75) * s
            y1 = y + rng.uniform(-60, 60)
            c = CYAN if k % 3 else MAGENTA
            dn.line([(x0, y), (x1, y), (x1 + (30 if x0 == 0 else -30), y1)], fill=tuple(v // 2 for v in c), width=3)
            dn.ellipse([x1 - 6 + (30 if x0 == 0 else -30), y1 - 6, x1 + 6 + (30 if x0 == 0 else -30), y1 + 6], outline=c, width=3)
        d.rounded_rectangle([s * 0.3, s * 0.3, s * 0.7, s * 0.7], radius=10, fill=(20, 22, 30), outline=(120, 130, 150), width=4)
        for k in range(10):
            for cote in range(4):
                t = s * (0.33 + k * 0.035)
                pts = {0: (t, s * 0.27, t, s * 0.3), 1: (t, s * 0.7, t, s * 0.73), 2: (s * 0.27, t, s * 0.3, t), 3: (s * 0.7, t, s * 0.73, t)}[cote]
                d.line(pts, fill=(200, 190, 140), width=5)
        _texte(d, s, "N-C", s * 0.42, 90, (220, 230, 240))
        dn.rectangle([s * 0.36, s * 0.6, s * 0.64, s * 0.62], fill=CYAN)
    elif nom == "danger":
        for k in range(-s, s * 2, 64):
            d.polygon([(k, 0), (k + 32, 0), (k + 32 - s, s), (k - s, s)], fill=(250, 200, 20))
        d.rectangle([s * 0.08, s * 0.3, s * 0.92, s * 0.7], fill=(15, 12, 20))
        _texte(d, s, "ZONE 7", s * 0.34, 120, JAUNE)
        _texte(d, s, "ACCES INTERDIT", s * 0.56, 44, (255, 80, 60), POLICE_FINE)
        dn.rectangle([s * 0.08, s * 0.3, s * 0.92, s * 0.31], fill=MAGENTA)
        dn.rectangle([s * 0.08, s * 0.69, s * 0.92, s * 0.7], fill=MAGENTA)
    elif nom in ("jackpot", "surcharge", "hack"):
        _fond(d, s, (8, 6, 18), (2, 2, 6))
        _grille(d, s, (25, 18, 45), 32)
        couleur = {"jackpot": JAUNE, "surcharge": MAGENTA, "hack": (60, 255, 120)}[nom]
        chaine = {"jackpot": "JACKPOT", "surcharge": "SURCHARGE", "hack": "HACK"}[nom]
        _texte(dn, s, chaine, s * 0.33, 150, couleur)
        _texte(d, s, chaine, s * 0.33, 150, tuple(min(255, v + 120) for v in couleur))
        if nom == "hack":
            for k in range(6):
                _texte(dn, s, "> " + ["ICE BREAK", "ROOT 0x7F", "PORT 2077", "DECRYPT", "OVERRIDE", "ACCESS OK"][k], 40 + k * 22 if k < 2 else s * 0.62 + (k - 2) * 40, 26, (40, 200, 90), POLICE_FINE, x=40)
        _cadre_neon(neon, s, couleur)
    elif nom == "noyau":
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx, dy = (xx - s / 2) / (s / 2), (yy - s / 2) / (s / 2)
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        secteurs = (np.sin(a * 6) > 0.2).astype(np.float32)
        anneaux = 0.5 + 0.5 * np.sin(r * 40)
        arr = np.zeros((s, s, 3), np.float32)
        arr[..., 0] = 0.6 * anneaux * secteurs * r + np.clip(0.35 - r, 0, 1) * 2.5
        arr[..., 1] = 0.1 * anneaux + np.clip(0.35 - r, 0, 1) * 2.8
        arr[..., 2] = 0.7 * anneaux * secteurs + 0.25 + np.clip(0.35 - r, 0, 1) * 2.8
        arr *= (r < 1.0)[..., None]
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        dn.ellipse([6, 6, s - 6, s - 6], outline=CYAN, width=12)
        dn.ellipse([s * 0.3, s * 0.3, s * 0.7, s * 0.7], outline=MAGENTA, width=8)
    return _lueur(img, neon, 9, 1.8)


def texture_atlas():
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    arr = np.asarray(atlas).astype(np.float32) / 255.0
    return gf.sauver_image("atlas_cyber", arr)


if __name__ == "__main__":
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    atlas.save("/tmp/atlas_cyber.png")
