import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import generer_flipper as gf

CELLULE = 512
COLONNES = 4
LIGNES = 2
POLICE = os.path.join(gf.RACINE, "assets", "polices", "InterDisplay-BlackItalic.otf")
POLICE_FINE = os.path.join(gf.RACINE, "assets", "polices", "Inter-Bold.otf")
CELLULES = {"visage": 0, "ville": 1, "puce": 2, "danger": 3, "jackpot": 4, "surcharge": 5, "hack": 6, "noyau": 7}
NUIT = (28, 18, 22)
PIERRE = (150, 140, 122)
PIERRE_SOMBRE = (92, 84, 72)
TERRE = (176, 70, 38)
OR = (255, 196, 40)
OR_SOMBRE = (190, 120, 20)
TURQUOISE = (30, 170, 165)
VERT = (52, 120, 60)
VERT_CLAIR = (110, 170, 80)
CIEL = (120, 185, 235)
CREME = (245, 232, 205)
ROUGE = (200, 40, 40)


def uv_cellule(nom):
    i = CELLULES[nom]
    c, l = i % COLONNES, i // COLONNES
    u0, u1 = c / COLONNES, (c + 1) / COLONNES
    v1 = 1 - l / LIGNES
    v0 = 1 - (l + 1) / LIGNES
    return u0, v0, u1, v1


def police(taille, fine=False):
    return ImageFont.truetype(POLICE_FINE if fine else POLICE, int(taille))


def texte_contour(d, chaine, x, y, taille, couleur, contour=NUIT, ep=6, fine=False, ancre="mm"):
    d.text((x, y), chaine, font=police(taille, fine), fill=couleur, stroke_width=ep, stroke_fill=contour, anchor=ancre)


def texte_ajuste(d, s, chaine, y, taille, couleur, contour=NUIT, ep=6, largeur=0.86):
    t = taille
    while t > 20 and d.textlength(chaine, font=police(t)) > s * largeur:
        t -= 4
    texte_contour(d, chaine, s / 2, y, t, couleur, contour, ep)


def degrade(d, x0, y0, x1, y1, c0, c1):
    h = max(1, int(y1 - y0))
    for k in range(h):
        t = k / h
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        d.line([(x0, y0 + k), (x1, y0 + k)], fill=c)


def bande_andine(d, x0, y0, x1, h, c_fond=TERRE, c1=OR, c2=CREME, pas=None):
    pas = pas or h
    d.rectangle([x0, y0, x1, y0 + h], fill=c_fond)
    x = x0
    k = 0
    while x < x1:
        m = h * 0.18
        pts = [(x, y0 + h - m), (x + pas * 0.25, y0 + h - m), (x + pas * 0.25, y0 + h * 0.5), (x + pas * 0.5, y0 + h * 0.5),
               (x + pas * 0.5, y0 + m), (x + pas * 0.75, y0 + m), (x + pas * 0.75, y0 + h * 0.5), (x + pas, y0 + h * 0.5),
               (x + pas, y0 + h - m)]
        d.line(pts, fill=c1 if k % 2 == 0 else c2, width=max(2, int(h * 0.12)))
        d.rectangle([x + pas * 0.56, y0 + h * 0.58, x + pas * 0.69, y0 + h * 0.74], fill=c2 if k % 2 == 0 else c1)
        x += pas
        k += 1


def chakana(d, cx, cy, r, couleur, trou=None):
    u = r / 3
    pts = []
    for (a, b) in ((-1, -3), (1, -3), (1, -2), (2, -2), (2, -1), (3, -1), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (-1, 3),
                   (-1, 2), (-2, 2), (-2, 1), (-3, 1), (-3, -1), (-2, -1), (-2, -2), (-1, -2)):
        pts.append((cx + a * u, cy + b * u))
    d.polygon(pts, fill=couleur, outline=NUIT)
    if trou:
        d.ellipse([cx - u * 0.9, cy - u * 0.9, cx + u * 0.9, cy + u * 0.9], fill=trou)


def soleil(d, cx, cy, r, rayons=16, c=OR, c2=OR_SOMBRE, visage=True):
    for k in range(rayons):
        a = 2 * math.pi * k / rayons
        a1, a2 = a - math.pi / rayons * 0.55, a + math.pi / rayons * 0.55
        long = r * (1.75 if k % 2 == 0 else 1.45)
        d.polygon([(cx + math.cos(a1) * r * 0.9, cy + math.sin(a1) * r * 0.9), (cx + math.cos(a) * long, cy + math.sin(a) * long),
                   (cx + math.cos(a2) * r * 0.9, cy + math.sin(a2) * r * 0.9)], fill=c if k % 2 == 0 else c2, outline=NUIT)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=NUIT, width=max(2, int(r * 0.06)))
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], outline=c2, width=max(2, int(r * 0.07)))
    if visage:
        e = r * 0.16
        for sx in (-1, 1):
            ox = cx + sx * r * 0.32
            d.rectangle([ox - e, cy - r * 0.2 - e * 0.45, ox + e, cy - r * 0.2 + e * 0.45], fill=NUIT)
            d.line([(ox - e * 1.3, cy - r * 0.38), (ox + e * 1.3, cy - r * 0.38)], fill=c2, width=max(2, int(r * 0.06)))
        d.polygon([(cx, cy - r * 0.15), (cx - r * 0.1, cy + r * 0.18), (cx + r * 0.1, cy + r * 0.18)], fill=c2)
        d.rectangle([cx - r * 0.3, cy + r * 0.36, cx + r * 0.3, cy + r * 0.46], fill=NUIT)
        for k in range(5):
            x = cx - r * 0.24 + k * r * 0.12
            d.line([(x, cy + r * 0.36), (x, cy + r * 0.46)], fill=c, width=max(1, int(r * 0.03)))


def montagnes(d, s, y_base, graine=3, couleurs=((70, 95, 80), (48, 75, 58))):
    rng = np.random.default_rng(graine)
    for k, c in enumerate(couleurs):
        pts = [(0, s)]
        x = -20.0
        while x < s + 40:
            pts.append((x, y_base - rng.uniform(0.05, 0.28) * s * (1.0 - k * 0.35)))
            x += rng.uniform(0.07, 0.16) * s
        pts += [(s, s)]
        d.polygon(pts, fill=c)


def machu_picchu(d, s, cx=None, base=None, e=1.0):
    cx = s * 0.5 if cx is None else cx
    base = s * 0.92 if base is None else base
    pic = [(cx + s * 0.02 * e, base - s * 0.25 * e), (cx + s * 0.12 * e, base - s * 0.70 * e), (cx + s * 0.17 * e, base - s * 0.74 * e),
           (cx + s * 0.24 * e, base - s * 0.62 * e), (cx + s * 0.34 * e, base - s * 0.30 * e), (cx + s * 0.40 * e, base - s * 0.22 * e)]
    d.polygon(pic + [(cx + s * 0.40 * e, base), (cx, base)], fill=(52, 92, 60), outline=NUIT)
    d.line([(cx + s * 0.14 * e, base - s * 0.70 * e), (cx + s * 0.20 * e, base - s * 0.45 * e)], fill=(80, 125, 85), width=max(2, int(4 * e)))
    plateau = [(cx - s * 0.42 * e, base - s * 0.20 * e), (cx - s * 0.20 * e, base - s * 0.28 * e), (cx + s * 0.05 * e, base - s * 0.26 * e), (cx + s * 0.08 * e, base)]
    d.polygon(plateau + [(cx - s * 0.42 * e, base)], fill=(80, 130, 70), outline=NUIT)
    for k in range(7):
        y = base - s * (0.03 + k * 0.027) * e
        x0 = cx - s * (0.40 - k * 0.025) * e
        x1 = cx + s * (0.06 - k * 0.006) * e
        d.line([(x0, y), (x1, y)], fill=(125, 160, 95), width=max(2, int(3 * e)))
    for k in range(9):
        bx = cx - s * (0.33 - k * 0.04) * e
        by = base - s * (0.215 + (k % 3) * 0.012) * e
        w = s * 0.028 * e
        h = s * 0.022 * e
        d.rectangle([bx - w / 2, by - h, bx + w / 2, by], fill=PIERRE, outline=NUIT)
        d.polygon([(bx - w * 0.6, by - h), (bx, by - h * 1.9), (bx + w * 0.6, by - h)], fill=(120, 90, 50), outline=NUIT)


def condor(d, cx, cy, envergure, couleur=NUIT, blanc=(235, 230, 220)):
    e = envergure / 2
    for sx in (-1, 1):
        aile = [(cx, cy - e * 0.05), (cx + sx * e * 0.35, cy - e * 0.22), (cx + sx * e * 0.75, cy - e * 0.18),
                (cx + sx * e, cy - e * 0.05), (cx + sx * e * 0.92, cy + e * 0.02), (cx + sx * e * 0.82, cy - e * 0.0),
                (cx + sx * e * 0.78, cy + e * 0.07), (cx + sx * e * 0.66, cy + e * 0.04), (cx + sx * e * 0.6, cy + e * 0.11),
                (cx + sx * e * 0.48, cy + e * 0.07), (cx + sx * e * 0.25, cy + e * 0.1), (cx, cy + e * 0.08)]
        d.polygon(aile, fill=couleur)
        d.line([(cx + sx * e * 0.2, cy - e * 0.08), (cx + sx * e * 0.7, cy - e * 0.1)], fill=blanc, width=max(2, int(e * 0.05)))
    d.ellipse([cx - e * 0.1, cy - e * 0.12, cx + e * 0.1, cy + e * 0.25], fill=couleur)
    d.ellipse([cx - e * 0.08, cy - e * 0.2, cx + e * 0.08, cy - e * 0.06], fill=blanc)
    d.ellipse([cx - e * 0.05, cy - e * 0.3, cx + e * 0.05, cy - e * 0.16], fill=(200, 90, 80))
    d.polygon([(cx - e * 0.08, cy + e * 0.24), (cx + e * 0.08, cy + e * 0.24), (cx, cy + e * 0.36)], fill=couleur)


def lama(d, cx, cy, h, laine=CREME, tapis=TERRE):
    u = h / 10
    d.ellipse([cx - 3.2 * u, cy - 1.8 * u, cx + 2.6 * u, cy + 1.4 * u], fill=laine, outline=NUIT, width=max(2, int(u * 0.25)))
    for dx in (-2.4, -1.2, 1.0, 2.0):
        d.rectangle([cx + dx * u - 0.35 * u, cy + 0.6 * u, cx + dx * u + 0.35 * u, cy + 4.0 * u], fill=laine, outline=NUIT, width=max(1, int(u * 0.2)))
    d.polygon([(cx + 1.6 * u, cy - 1.0 * u), (cx + 2.6 * u, cy - 1.2 * u), (cx + 2.9 * u, cy - 5.6 * u), (cx + 1.9 * u, cy - 5.6 * u)], fill=laine, outline=NUIT)
    d.ellipse([cx + 1.6 * u, cy - 6.8 * u, cx + 3.8 * u, cy - 5.0 * u], fill=laine, outline=NUIT, width=max(2, int(u * 0.25)))
    for ox in (2.0, 2.8):
        d.polygon([(cx + ox * u, cy - 6.5 * u), (cx + (ox + 0.3) * u, cy - 7.8 * u), (cx + (ox + 0.6) * u, cy - 6.4 * u)], fill=laine, outline=NUIT)
    d.ellipse([cx + 2.9 * u, cy - 6.2 * u, cx + 3.2 * u, cy - 5.9 * u], fill=NUIT)
    d.rectangle([cx - 1.6 * u, cy - 1.9 * u, cx + 0.8 * u, cy - 0.2 * u], fill=tapis, outline=NUIT)
    bande_andine(d, cx - 1.6 * u, cy - 1.3 * u, cx + 0.8 * u, 0.6 * u, tapis, OR, CREME, pas=0.8 * u)
    for k in range(3):
        d.ellipse([cx + (2.0 + k * 0.4) * u, cy - 7.4 * u, cx + (2.3 + k * 0.4) * u, cy - 7.1 * u], fill=(ROUGE, OR, TURQUOISE)[k])


def roi_inca(d, s, cx, cy, e=1.0):
    u = s * 0.01 * e
    d.polygon([(cx - 30 * u, cy + 48 * u), (cx - 22 * u, cy + 20 * u), (cx + 22 * u, cy + 20 * u), (cx + 30 * u, cy + 48 * u)], fill=TERRE, outline=NUIT)
    bande_andine(d, cx - 26 * u, cy + 30 * u, cx + 26 * u, 8 * u, TERRE, OR, CREME, pas=8 * u)
    d.rectangle([cx - 7 * u, cy + 10 * u, cx + 7 * u, cy + 22 * u], fill=(170, 105, 70), outline=NUIT)
    d.ellipse([cx - 16 * u, cy - 20 * u, cx + 16 * u, cy + 16 * u], fill=(185, 115, 75), outline=NUIT, width=max(2, int(u * 0.8)))
    for sx in (-1, 1):
        ox = cx + sx * 6 * u
        d.line([(ox - 4 * u, cy - 4 * u), (ox + 4 * u, cy - 4 * u)], fill=NUIT, width=max(2, int(u * 1.2)))
        d.line([(ox - 4 * u, cy - 8 * u), (ox + 4 * u, cy - 9 * u * (1 if sx < 0 else 1))], fill=NUIT, width=max(2, int(u * 0.8)))
        d.ellipse([cx + sx * 17 * u - 3 * u, cy - 2 * u, cx + sx * 17 * u + 3 * u, cy + 6 * u], fill=OR, outline=NUIT)
    d.line([(cx, cy - 2 * u), (cx - 2 * u, cy + 6 * u), (cx + 1 * u, cy + 6 * u)], fill=NUIT, width=max(2, int(u * 0.6)))
    d.line([(cx - 5 * u, cy + 10 * u), (cx + 5 * u, cy + 10 * u)], fill=NUIT, width=max(2, int(u * 0.8)))
    d.rectangle([cx - 17 * u, cy - 24 * u, cx + 17 * u, cy - 15 * u], fill=ROUGE, outline=NUIT)
    for k in range(7):
        x = cx - 15 * u + k * 5 * u
        d.rectangle([x, cy - 23 * u, x + 2.2 * u, cy - 16 * u], fill=OR)
    soleil(d, cx, cy - 34 * u, 9 * u, 12, OR, OR_SOMBRE, False)
    for k in range(5):
        a = math.radians(-150 + k * 30)
        d.polygon([(cx + math.cos(a) * 12 * u, cy - 34 * u + math.sin(a) * 12 * u), (cx + math.cos(a - 0.12) * 34 * u, cy - 34 * u + math.sin(a - 0.12) * 34 * u),
                   (cx + math.cos(a + 0.12) * 34 * u, cy - 34 * u + math.sin(a + 0.12) * 34 * u)], fill=(TURQUOISE, ROUGE, OR, ROUGE, TURQUOISE)[k], outline=NUIT)


def temple(d, cx, base, w, h, couleur=PIERRE):
    d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=couleur, outline=NUIT, width=4)
    for k in range(5):
        y = base - h + k * h / 5
        d.line([(cx - w / 2, y), (cx + w / 2, y)], fill=PIERRE_SOMBRE, width=3)
        dec = (k % 2) * w / 12
        for j in range(7):
            x = cx - w / 2 + dec + j * w / 6
            d.line([(x, y), (x, y + h / 5)], fill=PIERRE_SOMBRE, width=2)
    for sx in (-0.3, 0.0, 0.3):
        x = cx + sx * w
        bw = w * (0.10 if sx else 0.14)
        bh = h * (0.4 if sx else 0.62)
        d.polygon([(x - bw * 0.42, base - bh - (0 if not sx else h * 0.2)), (x + bw * 0.42, base - bh - (0 if not sx else h * 0.2)),
                   (x + bw * 0.55, base - (0 if not sx else h * 0.2)), (x - bw * 0.55, base - (0 if not sx else h * 0.2))], fill=NUIT)


def cadre(d, s, ep=10, couleur=NUIT):
    d.rectangle([ep // 2, ep // 2, s - ep // 2, s - ep // 2], outline=couleur, width=ep)


def _cellule(nom, s):
    img = Image.new("RGB", (s, s), CREME)
    d = ImageDraw.Draw(img)
    if nom == "visage":
        degrade(d, 0, 0, s, s, (250, 180, 70), (190, 60, 40))
        soleil(d, s * 0.5, s * 0.42, s * 0.30, 20, (255, 215, 90), (240, 160, 50), False)
        roi_inca(d, s, s * 0.5, s * 0.58, 0.95)
        bande_andine(d, 0, s * 0.9, s, s * 0.1, TERRE, OR, CREME)
        cadre(d, s)
    elif nom == "ville":
        degrade(d, 0, 0, s, s * 0.7, (120, 175, 230), (235, 215, 190))
        montagnes(d, s, s * 0.62, 5, ((120, 140, 150), (95, 120, 120)))
        machu_picchu(d, s, s * 0.42, s * 0.98, 1.05)
        for k in range(4):
            y = s * (0.18 + k * 0.05)
            d.ellipse([s * (0.05 + k * 0.17), y, s * (0.30 + k * 0.17), y + s * 0.05], fill=(255, 255, 255))
        cadre(d, s)
    elif nom == "puce":
        degrade(d, 0, 0, s, s, (70, 130, 200), (250, 190, 120))
        soleil(d, s * 0.75, s * 0.30, s * 0.09, 14, OR, OR_SOMBRE, False)
        montagnes(d, s, s * 0.8, 9, ((80, 105, 110), (50, 75, 70)))
        condor(d, s * 0.46, s * 0.44, s * 0.82)
        cadre(d, s)
    elif nom == "danger":
        degrade(d, 0, 0, s, s, (140, 200, 240), (250, 230, 190))
        montagnes(d, s, s * 0.72, 13, ((130, 150, 140), (100, 130, 100)))
        d.rectangle([0, s * 0.78, s, s], fill=VERT_CLAIR)
        lama(d, s * 0.42, s * 0.66, s * 0.62)
        texte_contour(d, "LAMA !", s * 0.5, s * 0.12, 70, OR, NUIT, 6)
        cadre(d, s)
    elif nom == "jackpot":
        degrade(d, 0, 0, s, s, (90, 30, 20), (30, 10, 10))
        soleil(d, s * 0.5, s * 0.48, s * 0.22, 18)
        texte_ajuste(d, s, "TRESOR", s * 0.86, 110, OR, NUIT, 7)
        bande_andine(d, 0, 0, s, s * 0.08, TERRE, OR, CREME)
        cadre(d, s)
    elif nom == "surcharge":
        degrade(d, 0, 0, s, s, (60, 110, 70), (25, 50, 35))
        for k in range(9):
            y = s * (0.92 - k * 0.075)
            x0 = s * (0.05 + k * 0.04)
            d.rectangle([x0, y - s * 0.05, s - x0 * 0.3, y], fill=PIERRE if k % 2 else PIERRE_SOMBRE, outline=NUIT)
        d.line([(s * 0.12, s * 0.9), (s * 0.4, s * 0.62), (s * 0.3, s * 0.45), (s * 0.62, s * 0.22), (s * 0.9, s * 0.08)], fill=OR, width=16, joint="curve")
        texte_contour(d, "CHEMIN", s * 0.5, s * 0.16, 96, OR, NUIT, 7)
        texte_contour(d, "DE L'INCA", s * 0.5, s * 0.30, 64, CREME, NUIT, 6)
        cadre(d, s)
    elif nom == "hack":
        degrade(d, 0, 0, s, s, (250, 220, 150), (230, 160, 90))
        temple(d, s * 0.5, s * 0.92, s * 0.8, s * 0.42)
        soleil(d, s * 0.5, s * 0.30, s * 0.12, 14)
        texte_contour(d, "OFFRANDE", s * 0.5, s * 0.08, 64, ROUGE, NUIT, 5)
        cadre(d, s)
    elif nom == "noyau":
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx, dy = (xx - s / 2) / (s / 2), (yy - s / 2) / (s / 2)
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        spirale = 0.5 + 0.5 * np.sin(a * 4 + r * 12)
        arr = np.zeros((s, s, 3), np.float32)
        coeur = np.clip(0.4 - r, 0, 1) * 2.5
        arr[..., 0] = 0.75 + 0.25 * spirale + coeur
        arr[..., 1] = 0.45 * spirale + 0.25 + coeur
        arr[..., 2] = 0.05 + 0.1 * spirale + coeur * 0.5
        arr *= (r < 1.0)[..., None]
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        soleil(d, s * 0.5, s * 0.5, s * 0.2, 16, OR, OR_SOMBRE, True)
        d.ellipse([6, 6, s - 6, s - 6], outline=OR, width=10)
    return img


def texture_atlas_pil():
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    return atlas


def texture_atlas():
    arr = np.asarray(texture_atlas_pil()).astype(np.float32) / 255.0
    return gf.sauver_image("atlas_inca", arr)


if __name__ == "__main__":
    texture_atlas_pil().save("/tmp/atlas_inca.png")
