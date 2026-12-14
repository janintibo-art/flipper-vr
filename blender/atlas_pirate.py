import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import generer_flipper as gf

CELLULE = 512
COLONNES = 4
LIGNES = 2
POLICE = os.path.join(gf.RACINE, "assets", "polices", "InterDisplay-BlackItalic.otf")
CELLULES = {"crane": 0, "pavillon": 1, "galion": 2, "kraken": 3, "butin": 4, "abordage": 5, "tourbillon": 6, "carte": 7}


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


def _corde_cadre(d, s, m, couleur=(150, 105, 50)):
    for k in range(0, 4 * (s - 2 * m), 14):
        if k < s - 2 * m:
            x, y = m + k, m
        elif k < 2 * (s - 2 * m):
            x, y = s - m, m + k - (s - 2 * m)
        elif k < 3 * (s - 2 * m):
            x, y = s - m - (k - 2 * (s - 2 * m)), s - m
        else:
            x, y = m, s - m - (k - 3 * (s - 2 * m))
        d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=couleur, outline=(70, 45, 20), width=2)


def _crane(d, cx, cy, r, os_=True, couleur=(235, 225, 200)):
    noir = (15, 8, 5)
    if os_:
        for a in (0.75, -0.75):
            dx, dy = math.cos(a) * r * 1.9, math.sin(a) * r * 1.9
            d.line([(cx - dx, cy + r * 0.3 - dy), (cx + dx, cy + r * 0.3 + dy)], fill=couleur, width=int(r * 0.32))
            for sx in (-1, 1):
                ex, ey = cx + sx * dx, cy + r * 0.3 + sx * dy
                for e in (-1, 1):
                    px, py = ex + e * r * 0.14 * math.sin(a), ey - e * r * 0.14 * math.cos(a)
                    d.ellipse([px - r * 0.22, py - r * 0.22, px + r * 0.22, py + r * 0.22], fill=couleur)
    d.ellipse([cx - r, cy - r, cx + r, cy + r * 0.9], fill=couleur)
    d.rounded_rectangle([cx - r * 0.55, cy + r * 0.5, cx + r * 0.55, cy + r * 1.2], radius=r * 0.15, fill=couleur)
    for sx in (-1, 1):
        d.ellipse([cx + sx * r * 0.42 - r * 0.28, cy - r * 0.05, cx + sx * r * 0.42 + r * 0.28, cy + r * 0.48], fill=noir)
    d.polygon([(cx, cy + r * 0.45), (cx - r * 0.12, cy + r * 0.7), (cx + r * 0.12, cy + r * 0.7)], fill=noir)
    for k in range(-2, 3):
        d.line([(cx + k * r * 0.2, cy + r * 0.85), (cx + k * r * 0.2, cy + r * 1.18)], fill=noir, width=max(2, int(r * 0.05)))


def _tentacule(d, x0, y0, longueur, angle, ep, couleur, graine, n=40):
    rng = np.random.default_rng(graine)
    ph = rng.random() * 6
    pts = [(x0, y0)]
    for k in range(1, n):
        s = k / n
        a = angle + math.sin(s * 3.5 + ph) * 0.6 * s + s ** 3 * 2.0
        pts.append((pts[-1][0] + math.cos(a) * longueur / n, pts[-1][1] + math.sin(a) * longueur / n))
    for k in range(n - 1):
        e = ep * (1 - k / n) + 3
        d.line([pts[k], pts[k + 1]], fill=couleur, width=int(e))
        d.ellipse([pts[k][0] - e / 2, pts[k][1] - e / 2, pts[k][0] + e / 2, pts[k][1] + e / 2], fill=couleur)
    for k in range(2, n - 3, 3):
        e = ep * (1 - k / n)
        d.ellipse([pts[k][0] - e * 0.18, pts[k][1] - e * 0.18 + e * 0.25, pts[k][0] + e * 0.18, pts[k][1] + e * 0.18 + e * 0.25], fill=(230, 160, 150))


def _texte(d, s, chaine, y, taille, couleur, ombre=(20, 10, 5)):
    f = ImageFont.truetype(POLICE, taille)
    l = d.textlength(chaine, font=f)
    while l > s * 0.86 and taille > 20:
        taille -= 4
        f = ImageFont.truetype(POLICE, taille)
        l = d.textlength(chaine, font=f)
    x = (s - l) / 2
    for dx, dy in ((4, 4), (3, 3)):
        d.text((x + dx, y + dy), chaine, font=f, fill=ombre)
    d.text((x, y), chaine, font=f, fill=couleur)


def _cellule(nom, s):
    img = Image.new("RGB", (s, s), (0, 0, 0))
    d = ImageDraw.Draw(img)
    if nom == "crane":
        _fond(d, s, (110, 15, 10), (40, 5, 5))
        _crane(d, s / 2, s * 0.42, s * 0.2)
        _corde_cadre(d, s, 26)
    elif nom == "pavillon":
        _fond(d, s, (30, 60, 90), (10, 25, 40))
        d.rectangle([s * 0.14, s * 0.08, s * 0.18, s * 0.95], fill=(90, 60, 30))
        pts = [(s * 0.18 + k * s * 0.07, s * 0.12 + math.sin(k * 0.9) * s * 0.03) for k in range(11)]
        pts += [(s * 0.18 + k * s * 0.07, s * 0.62 + math.sin(k * 0.9 + 0.5) * s * 0.03) for k in range(10, -1, -1)]
        d.polygon(pts, fill=(12, 12, 14))
        _crane(d, s * 0.53, s * 0.33, s * 0.11)
        _corde_cadre(d, s, 18)
    elif nom == "galion":
        _fond(d, s, (230, 110, 40), (70, 20, 50))
        d.ellipse([s * 0.55, s * 0.2, s * 0.85, s * 0.5], fill=(255, 200, 90))
        d.rectangle([0, s * 0.62, s, s], fill=(20, 40, 60))
        for k in range(8):
            y = s * 0.66 + k * s * 0.04
            d.line([(0, y), (s, y + 6)], fill=(60, 100, 120), width=3)
        d.polygon([(s * 0.12, s * 0.6), (s * 0.82, s * 0.6), (s * 0.9, s * 0.5), (s * 0.68, s * 0.54), (s * 0.25, s * 0.54), (s * 0.08, s * 0.47)], fill=(25, 12, 8))
        for m, h in ((0.3, 0.38), (0.5, 0.46), (0.68, 0.34)):
            d.line([(s * m, s * 0.54), (s * m, s * (0.54 - h))], fill=(25, 12, 8), width=8)
            for j in range(3):
                y0 = s * (0.54 - h + 0.04 + j * h * 0.3)
                d.polygon([(s * (m - 0.08), y0), (s * (m + 0.08), y0), (s * (m + 0.09), y0 + s * h * 0.24), (s * (m - 0.07), y0 + s * h * 0.24)], fill=(35, 18, 10))
        _corde_cadre(d, s, 18)
    elif nom == "kraken":
        _fond(d, s, (10, 50, 45), (5, 15, 20))
        for k in range(7):
            _tentacule(d, s * (0.1 + k * 0.13), s * 1.02, s * 0.75, -math.pi / 2 + (k - 3) * 0.25, s * 0.09, (40, 140, 75), 70 + k)
        d.ellipse([s * 0.25, s * 0.18, s * 0.75, s * 0.62], fill=(30, 110, 60))
        d.ellipse([s * 0.36, s * 0.3, s * 0.64, s * 0.5], fill=(255, 200, 40))
        d.ellipse([s * 0.47, s * 0.3, s * 0.53, s * 0.5], fill=(10, 5, 0))
    elif nom in ("butin", "abordage"):
        _fond(d, s, (120, 75, 35), (80, 45, 20))
        for k in range(5):
            y = s * 0.2 * k
            d.line([(0, y), (s, y)], fill=(50, 28, 12), width=6)
            for j in range(40):
                x = (j * 53 + k * 17) % s
                d.line([(x, y + 10), (x + 30, y + 14)], fill=(100, 60, 28), width=2)
        for x, y in ((30, 30), (s - 30, 30), (30, s - 30), (s - 30, s - 30)):
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(200, 160, 80), outline=(90, 60, 20), width=3)
        if nom == "butin":
            _texte(d, s, "BUTIN", s * 0.3, 170, (255, 210, 90))
        else:
            _texte(d, s, "ABORDAGE", s * 0.34, 110, (255, 120, 70))
    elif nom == "tourbillon":
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx, dy = (xx - s / 2) / (s / 2), (yy - s / 2) / (s / 2)
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        spirale = 0.5 + 0.5 * np.sin(a * 3 + r * 14)
        arr = np.zeros((s, s, 3), np.float32)
        arr[..., 0] = 0.02 + 0.25 * spirale * r
        arr[..., 1] = 0.15 + 0.6 * spirale * (1 - r * 0.5)
        arr[..., 2] = 0.25 + 0.65 * spirale
        arr *= np.clip(1.15 - r, 0, 1)[..., None] ** 0.5
        arr += np.clip(0.25 - r, 0, 1)[..., None] * 2.5
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        d.ellipse([4, 4, s - 4, s - 4], outline=(220, 170, 80), width=14)
    elif nom == "carte":
        _fond(d, s, (200, 160, 100), (150, 110, 60))
        cx, cy = s / 2, s / 2
        for k in range(16):
            a = k * math.pi / 8
            lg = s * (0.4 if k % 4 == 0 else (0.25 if k % 2 == 0 else 0.15))
            d.polygon([(cx, cy), (cx + math.cos(a + 0.2) * 18, cy + math.sin(a + 0.2) * 18), (cx + math.cos(a) * lg, cy + math.sin(a) * lg)], fill=(90, 50, 20) if k % 2 else (140, 30, 20))
        d.ellipse([cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42], outline=(90, 50, 20), width=6)
        _texte(d, s, "N", 6, 70, (140, 30, 20))
    return img


def texture_atlas():
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    arr = np.asarray(atlas).astype(np.float32) / 255.0
    return gf.sauver_image("atlas_pirate", arr)
