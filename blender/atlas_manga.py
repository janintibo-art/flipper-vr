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
ENCRE = (18, 14, 20)
PAPIER = (246, 240, 228)
ROUGE = (225, 30, 45)
ROSE = (255, 120, 170)
CIEL = (70, 170, 255)
OR = (255, 200, 40)


def uv_cellule(nom):
    i = CELLULES[nom]
    c, l = i % COLONNES, i // COLONNES
    u0, u1 = c / COLONNES, (c + 1) / COLONNES
    v1 = 1 - l / LIGNES
    v0 = 1 - (l + 1) / LIGNES
    return u0, v0, u1, v1


def trame(d, x0, y0, x1, y1, pas=10, r=2.2, couleur=ENCRE, decal=True):
    j = 0
    y = y0
    while y < y1:
        x = x0 + (pas / 2 if decal and j % 2 else 0)
        while x < x1:
            d.ellipse([x - r, y - r, x + r, y + r], fill=couleur)
            x += pas
        y += pas
        j += 1


def lignes_vitesse(d, s, cx, cy, n=90, couleur=ENCRE, r0=0.32, graine=3, largeur=1.0):
    rng = np.random.default_rng(graine)
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r1 = s * rng.uniform(r0, r0 + 0.15)
        r2 = s * 1.2
        e = rng.uniform(0.004, 0.018) * largeur
        p1 = (cx + math.cos(a) * r1, cy + math.sin(a) * r1)
        p2 = (cx + math.cos(a - e) * r2, cy + math.sin(a - e) * r2)
        p3 = (cx + math.cos(a + e) * r2, cy + math.sin(a + e) * r2)
        d.polygon([p1, p2, p3], fill=couleur)


def eclat(cx, cy, r1, r2, n=14, graine=5):
    rng = np.random.default_rng(graine)
    pts = []
    for k in range(n * 2):
        a = math.pi * k / n
        r = r2 * rng.uniform(0.85, 1.1) if k % 2 == 0 else r1 * rng.uniform(0.9, 1.05)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def texte_contour(d, chaine, x, y, taille, couleur, contour=ENCRE, ep=6, police=POLICE, ancre="mm"):
    f = ImageFont.truetype(police, taille)
    d.text((x, y), chaine, font=f, fill=couleur, stroke_width=ep, stroke_fill=contour, anchor=ancre)


def texte_ajuste(d, s, chaine, y, taille, couleur, contour=ENCRE, ep=6, largeur=0.86):
    while taille > 20:
        f = ImageFont.truetype(POLICE, taille)
        if d.textlength(chaine, font=f) <= s * largeur:
            break
        taille -= 4
    texte_contour(d, chaine, s / 2, y, taille, couleur, contour, ep)


def petale(d, cx, cy, r, a, couleur=ROSE):
    pts = []
    for k in range(16):
        t = k / 15 * math.pi
        x = math.sin(t) * r * 0.55
        y = -math.cos(t) * r
        if k in (0, 15):
            x = 0
        pts.append((x, y))
    pts += [(-p[0], p[1]) for p in reversed(pts)]
    pts.append((0, -r * 0.7))
    ca, sa = math.cos(a), math.sin(a)
    d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=couleur, outline=(200, 60, 110))


def fleur(d, cx, cy, r, couleur=(255, 175, 205)):
    for k in range(5):
        a = k * 2 * math.pi / 5
        petale(d, cx + math.cos(a - math.pi / 2) * r * 0.5, cy + math.sin(a - math.pi / 2) * r * 0.5, r * 0.6, a, couleur)
    d.ellipse([cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18], fill=(255, 220, 90))


def pluie_petales(d, s, n, graine):
    rng = np.random.default_rng(graine)
    for k in range(n):
        petale(d, rng.uniform(0, s), rng.uniform(0, s), rng.uniform(8, 16), rng.uniform(0, 6.3), (255, int(rng.uniform(130, 190)), int(rng.uniform(170, 210))))


def cadre(d, s, ep=10, couleur=ENCRE):
    d.rectangle([ep // 2, ep // 2, s - ep // 2, s - ep // 2], outline=couleur, width=ep)


def heros(d, s, cx, cy, e=1.0, regard=0.0):
    def P(x, y):
        return (cx + x * e * s, cy + y * e * s)
    cheveux = [(-0.30, 0.02), (-0.40, -0.10), (-0.30, -0.12), (-0.42, -0.28), (-0.24, -0.24), (-0.30, -0.44), (-0.12, -0.32),
               (-0.06, -0.50), (0.06, -0.34), (0.20, -0.48), (0.22, -0.28), (0.40, -0.36), (0.30, -0.16), (0.44, -0.10), (0.30, 0.02)]
    d.polygon([P(*p) for p in cheveux], fill=(30, 30, 60), outline=ENCRE)
    visage = [(-0.24, -0.16), (0.24, -0.16), (0.25, 0.06), (0.15, 0.24), (0.0, 0.32), (-0.15, 0.24), (-0.25, 0.06)]
    d.polygon([P(*p) for p in visage], fill=(255, 222, 196), outline=ENCRE, width=4)
    d.polygon([P(-0.27, -0.17), P(0.27, -0.17), P(0.27, -0.10), P(-0.27, -0.10)], fill=ROUGE, outline=ENCRE)
    d.polygon([P(0.27, -0.16), P(0.46, -0.22), P(0.40, -0.12), P(0.50, -0.06), P(0.27, -0.11)], fill=ROUGE, outline=ENCRE)
    for sx in (-1, 1):
        x0 = sx * 0.11
        d.polygon([P(x0 - 0.08, -0.02), P(x0 + 0.08, -0.02), P(x0 + 0.07, 0.10), P(x0 - 0.07, 0.10)], fill=(255, 255, 255), outline=ENCRE, width=3)
        ix = x0 + regard * 0.03
        d.ellipse([*P(ix - 0.045, 0.0), *P(ix + 0.045, 0.10)], fill=(40, 120, 220), outline=ENCRE)
        d.ellipse([*P(ix - 0.02, 0.025), *P(ix + 0.02, 0.075)], fill=ENCRE)
        d.ellipse([*P(ix - 0.03, 0.01), *P(ix - 0.005, 0.035)], fill=(255, 255, 255))
        d.line([P(x0 - 0.09, -0.06), P(x0 + 0.08, -0.04 if sx < 0 else -0.08)], fill=ENCRE, width=6)
    d.line([P(-0.05, 0.22), P(0.05, 0.21)], fill=ENCRE, width=4)
    d.polygon([P(-0.24, 0.30), P(0.24, 0.30), P(0.40, 0.55), P(-0.40, 0.55)], fill=(245, 245, 250), outline=ENCRE, width=4)
    d.polygon([P(-0.06, 0.30), P(0.06, 0.30), P(0.0, 0.42)], fill=ROUGE, outline=ENCRE)


def dragon(d, s, graine=2, couleur=(40, 160, 90), ventre=(240, 210, 120)):
    pts = []
    for k in range(60):
        t = k / 59
        x = s * (0.08 + 0.84 * t)
        y = s * (0.62 + 0.18 * math.sin(t * 9.0) * (1 - t * 0.4))
        pts.append((x, y, s * (0.025 + 0.06 * (1 - t) ** 0.8)))
    for k in range(len(pts) - 1, -1, -1):
        x, y, r = pts[k]
        d.ellipse([x - r, y - r, x + r, y + r], fill=couleur, outline=ENCRE, width=3)
        if k % 3 == 0:
            d.polygon([(x - r * 0.4, y - r * 0.9), (x + r * 0.2, y - r * 1.7), (x + r * 0.5, y - r * 0.8)], fill=ROUGE, outline=ENCRE)
        d.arc([x - r * 0.7, y - r * 0.2, x + r * 0.7, y + r * 0.9], 20, 160, fill=ventre, width=max(2, int(r * 0.25)))
    hx, hy = pts[0][0] + s * 0.08, pts[0][1] - s * 0.12
    tete = [(-0.10, 0.02), (-0.02, -0.08), (0.12, -0.08), (0.24, -0.02), (0.26, 0.04), (0.10, 0.06), (0.22, 0.12), (0.02, 0.10), (-0.10, 0.10)]
    d.polygon([(hx + x * s, hy + y * s) for x, y in tete], fill=couleur, outline=ENCRE, width=4)
    d.polygon([(hx - 0.04 * s, hy - 0.07 * s), (hx - 0.14 * s, hy - 0.22 * s), (hx + 0.02 * s, hy - 0.09 * s)], fill=OR, outline=ENCRE)
    d.polygon([(hx + 0.02 * s, hy - 0.08 * s), (hx - 0.02 * s, hy - 0.25 * s), (hx + 0.08 * s, hy - 0.08 * s)], fill=OR, outline=ENCRE)
    d.ellipse([hx + 0.05 * s, hy - 0.05 * s, hx + 0.10 * s, hy - 0.01 * s], fill=(255, 230, 40), outline=ENCRE, width=2)
    d.line([(hx + 0.07 * s, hy - 0.045 * s), (hx + 0.075 * s, hy - 0.015 * s)], fill=ENCRE, width=3)
    for sy in (-1, 1):
        d.line([(hx + 0.22 * s, hy + 0.0 * s), (hx + 0.40 * s, hy + sy * 0.10 * s - 0.04 * s), (hx + 0.46 * s, hy + sy * 0.16 * s)], fill=ENCRE, width=4)
    d.polygon([(hx + 0.24 * s, hy + 0.06 * s), (hx + 0.34 * s, hy + 0.04 * s), (hx + 0.30 * s, hy + 0.10 * s)], fill=(255, 140, 40))


def nuages(d, s, y, graine, couleur=(255, 255, 255)):
    rng = np.random.default_rng(graine)
    for k in range(6):
        cx = rng.uniform(0, s)
        for j in range(3):
            r = s * rng.uniform(0.04, 0.08)
            x = cx + j * r * 1.2
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=couleur, outline=ENCRE, width=3)


def torii(d, cx, base, h, couleur=ROUGE):
    w = h * 1.1
    d.rectangle([cx - w * 0.36, base - h, cx - w * 0.28, base], fill=couleur, outline=ENCRE, width=3)
    d.rectangle([cx + w * 0.28, base - h, cx + w * 0.36, base], fill=couleur, outline=ENCRE, width=3)
    d.rectangle([cx - w * 0.45, base - h * 0.78, cx + w * 0.45, base - h * 0.70], fill=couleur, outline=ENCRE, width=3)
    d.polygon([(cx - w * 0.58, base - h * 1.02), (cx + w * 0.58, base - h * 1.02), (cx + w * 0.5, base - h * 0.9), (cx - w * 0.5, base - h * 0.9)], fill=couleur, outline=ENCRE)
    d.rectangle([cx - w * 0.5, base - h * 1.08, cx + w * 0.5, base - h * 1.02], fill=ENCRE)
    d.rectangle([cx - w * 0.06, base - h * 0.9, cx + w * 0.06, base - h * 0.72], fill=ENCRE)


def branche(d, s, x0, y0, x1, y1, graine):
    rng = np.random.default_rng(graine)
    pts = [(x0, y0)]
    for k in range(1, 6):
        t = k / 5
        pts.append((x0 + (x1 - x0) * t + rng.uniform(-12, 12), y0 + (y1 - y0) * t + rng.uniform(-12, 12)))
    for k in range(len(pts) - 1):
        d.line([pts[k], pts[k + 1]], fill=(60, 30, 30), width=int(14 - k * 2))
    for k in range(14):
        p = pts[int(rng.integers(1, len(pts)))]
        fleur(d, p[0] + rng.uniform(-40, 40), p[1] + rng.uniform(-30, 30), rng.uniform(18, 30))


def _cellule(nom, s):
    img = Image.new("RGB", (s, s), PAPIER)
    d = ImageDraw.Draw(img)
    if nom == "visage":
        trame(d, 0, 0, s, s, 12, 2.4, (215, 200, 205))
        lignes_vitesse(d, s, s * 0.5, s * 0.45, 110, ENCRE, 0.36, 7)
        heros(d, s, s * 0.5, s * 0.47, 0.85, 0.4)
        texte_contour(d, "!!", s * 0.86, s * 0.14, 90, ROUGE, ENCRE, 6)
        cadre(d, s)
    elif nom == "ville":
        for y in range(s):
            t = y / s
            d.line([(0, y), (s, y)], fill=(int(255 - 40 * t), int(210 - 120 * t), int(120 - 40 * t)))
        d.ellipse([s * 0.52, s * 0.08, s * 0.92, s * 0.48], fill=ROUGE, outline=ENCRE, width=4)
        nuages(d, s, s * 0.4, 9)
        dragon(d, s)
        nuages(d, s, s * 0.9, 12)
        cadre(d, s)
    elif nom == "puce":
        for y in range(s):
            t = y / s
            d.line([(0, y), (s, y)], fill=(int(120 + 120 * t), int(170 + 40 * t), int(255 - 40 * t)))
        d.polygon([(0, s * 0.78), (s * 0.35, s * 0.42), (s * 0.48, s * 0.5), (s * 0.7, s * 0.30), (s, s * 0.7), (s, s), (0, s)], fill=(90, 100, 150), outline=ENCRE)
        d.polygon([(s * 0.62, s * 0.37), (s * 0.7, s * 0.30), (s * 0.78, s * 0.38), (s * 0.72, s * 0.36), (s * 0.68, s * 0.40)], fill=(255, 255, 255))
        torii(d, s * 0.5, s * 0.95, s * 0.45)
        branche(d, s, -10, s * 0.1, s * 0.6, s * 0.25, 4)
        pluie_petales(d, s, 18, 5)
        cadre(d, s)
    elif nom == "danger":
        d.rectangle([0, 0, s, s], fill=(255, 225, 60))
        lignes_vitesse(d, s, s * 0.5, s * 0.5, 120, ENCRE, 0.3, 11)
        d.polygon(eclat(s * 0.5, s * 0.5, s * 0.30, s * 0.46, 13, 4), fill=(255, 255, 255), outline=ENCRE, width=8)
        texte_ajuste(d, s, "DOKAN!", s * 0.5, 150, ROUGE, ENCRE, 8, 0.8)
        cadre(d, s)
    elif nom in ("jackpot", "surcharge", "hack"):
        fond = {"jackpot": (255, 210, 60), "surcharge": (40, 40, 70), "hack": (250, 245, 235)}[nom]
        d.rectangle([0, 0, s, s], fill=fond)
        if nom == "surcharge":
            d.polygon([(0, 0), (s * 0.62, 0), (s * 0.38, s), (0, s)], fill=(200, 30, 50))
            lignes_vitesse(d, s, s * 0.5, s * 0.5, 80, (255, 255, 255), 0.25, 13, 0.6)
            texte_contour(d, "VS", s * 0.5, s * 0.5, 230, OR, ENCRE, 10)
            texte_contour(d, "COMBAT", s * 0.5, s * 0.84, 80, (255, 255, 255), ENCRE, 6)
        elif nom == "jackpot":
            lignes_vitesse(d, s, s * 0.5, s * 0.5, 100, ROUGE, 0.3, 17)
            d.polygon(eclat(s * 0.5, s * 0.5, s * 0.33, s * 0.47, 16, 8), fill=(255, 255, 255), outline=ENCRE, width=6)
            texte_ajuste(d, s, "JACKPOT", s * 0.5, 120, ROUGE, ENCRE, 7)
        else:
            trame(d, 0, 0, s, s, 14, 2.0, (225, 215, 205))
            torii(d, s * 0.5, s * 0.62, s * 0.36)
            d.rectangle([s * 0.36, s * 0.66, s * 0.64, s * 0.94], fill=(255, 255, 255), outline=ENCRE, width=5)
            for k in range(4):
                d.line([(s * (0.42 + k * 0.055), s * 0.70), (s * (0.42 + k * 0.055), s * 0.90)], fill=ROUGE if k == 1 else ENCRE, width=6)
            texte_contour(d, "OMIKUJI", s * 0.5, s * 0.12, 70, ROUGE, ENCRE, 5)
        cadre(d, s)
    elif nom == "noyau":
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx, dy = (xx - s / 2) / (s / 2), (yy - s / 2) / (s / 2)
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        spirale = 0.5 + 0.5 * np.sin(a * 3 + r * 14)
        arr = np.zeros((s, s, 3), np.float32)
        coeur = np.clip(0.45 - r, 0, 1) * 3.0
        arr[..., 0] = 0.25 * spirale + coeur
        arr[..., 1] = 0.55 * spirale + 0.2 + coeur
        arr[..., 2] = 1.0 * spirale * 0.8 + 0.35 + coeur
        arr *= (r < 1.0)[..., None]
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        d.ellipse([6, 6, s - 6, s - 6], outline=(255, 255, 255), width=10)
        texte_contour(d, "KI", s * 0.5, s * 0.5, 150, (255, 255, 255), (30, 60, 160), 8)
    return img


def texture_atlas_pil():
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    return atlas


def texture_atlas():
    arr = np.asarray(texture_atlas_pil()).astype(np.float32) / 255.0
    return gf.sauver_image("atlas_manga", arr)


if __name__ == "__main__":
    texture_atlas_pil().save("/tmp/atlas_manga.png")
