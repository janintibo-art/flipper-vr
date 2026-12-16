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
NUIT = (14, 10, 30)
VIOLET = (90, 30, 160)
ROSE = (255, 60, 170)
CYAN = (40, 220, 255)
JAUNE = (255, 220, 40)
VERT = (60, 220, 90)
ROUGE = (240, 50, 50)
BLANC = (250, 250, 250)

# Palette commune des sprites (une lettre = une couleur, "." = vide)
PALETTE = {
    "k": (20, 16, 32), "w": (250, 250, 250), "s": (190, 200, 220), "d": (110, 118, 150), "r": (230, 40, 50),
    "R": (150, 20, 40), "b": (50, 100, 230), "B": (30, 50, 140), "y": (255, 215, 40), "Y": (210, 140, 20),
    "f": (245, 195, 150), "g": (60, 210, 90), "G": (30, 130, 60), "m": (130, 80, 40), "p": (255, 90, 180),
    "c": (60, 220, 255), "o": (255, 140, 30), "v": (140, 60, 220), "e": (255, 245, 120),
}

# Sprites originaux (héros chevalier, gluant, boss dragon, objets)
SPRITES = {
    "heros": [
        ".....rr.....",
        "....rrr.....",
        "...kkkkkk...",
        "..kssssssk..",
        "..kskkkksk..",
        "..ksswwssk..",
        "..kssssssk..",
        "...kddddk...",
        ".kkbbybbbkk.",
        "kffbbybbbbsk",
        "kffbbybbbbsk",
        ".kkbbbbbbbsk",
        "...kmmmmk.sk",
        "...kbk.kbk.k",
        "...kbk.kbk..",
        "..kkkk.kkkk.",
    ],
    "gluant": [
        "....kkkk....",
        "..kkggggkk..",
        ".kggggggggk.",
        ".kgwwggwwgk.",
        "kggwkggwkggk",
        "kggggggggggk",
        "kgGggkkggGgk",
        "kGGGGGGGGGGk",
        ".kkkkkkkkkk.",
    ],
    "boss": [
        "..k..........k..",
        ".kyk........kyk.",
        ".kyyk......kyyk.",
        "..kyyk....kyyk..",
        "...kkrrrrrrkk...",
        "..krrrrrrrrrrk..",
        ".krrkkrrrrkkrrk.",
        ".krrkekrrkekrrk.",
        ".krrkkrrrrkkrrk.",
        "krrrrrrrrrrrrrrk",
        "krRRrrrrrrrrRRrk",
        "krrrrkrrrrkrrrrk",
        ".krwkwkwwkwkwrk.",
        ".krrrrrrrrrrrrk.",
        "..kRRRRRRRRRRk..",
        "...kkkkkkkkkk...",
    ],
    "coeur": [
        ".kk...kk.",
        "krrk.krrk",
        "krwrkrrrk",
        "krrrrrrrk",
        ".krrrrrk.",
        "..krrrk..",
        "...krk...",
        "....k....",
    ],
    "piece": [
        "..kkkk..",
        ".kyyyyk.",
        "kyeyyyYk",
        "kyeYYyYk",
        "kyeYYyYk",
        "kyeyyyYk",
        ".kYYYYk.",
        "..kkkk..",
    ],
    "etoile": [
        "....k....",
        "...kyk...",
        "...kyk...",
        "kkkkyykkk",
        "kyyyyyyyk",
        ".kyykyyk.",
        "..kyyyk..",
        ".kyykyyk.",
        "kyk...kyk",
        "kk.....kk",
    ],
    "vaisseau": [
        ".....k.....",
        "....kck....",
        "....kck....",
        "...kswsk...",
        "..ksswssk..",
        ".kssbbbssk.",
        "kssbbbbbssk",
        "krrk...krrk",
        ".ko.....ok.",
    ],
    "trophee": [
        "kkkkkkkkkk",
        "kyyyyyyyyk",
        "kkyeyyyyYk",
        "kykeyyyYkk",
        ".kkeyyyYk.",
        "..kyyyYk..",
        "...kyYk...",
        "....kk....",
        "...kyYk...",
        "..kkkkkk..",
        "..kmmmmk..",
        "..kkkkkk..",
    ],
    "manette": [
        "..kkkkkkkkkkkk..",
        ".kddddddddddddk.",
        "kddkddddddddrddk",
        "kdkkkddddddrdcdk",
        "kddkdddkkddyddrk",
        "kdddddddddddyddk",
        "kddddkkkkkkddddk",
        ".kdddk....kdddk.",
        "..kkk......kkk..",
    ],
    "potion": [
        "...kkk...",
        "...kmk...",
        "..kkwkk..",
        "..kpwpk..",
        ".kppwppk.",
        "kppppppwk",
        "kpppppppk",
        "kpPppppPk".replace("P", "p"),
        ".kkkkkkk.",
    ],
    "disquette": [
        "kkkkkkkkkk.",
        "kbbswwwsbbk",
        "kbbswwkswbk",
        "kbbswwwsbbk",
        "kbbbbbbbbbk",
        "kbwwwwwwwbk",
        "kbwkkkkkwbk",
        "kbwwwwwwwbk",
        "kbwkkkkkwbk",
        "kkkkkkkkkkk",
    ],
    "bloc": [
        "kkkkkkkkkk",
        "koooooooYk",
        "koeekkeeYk",
        "koekooekYk",
        "kooookekYk",
        "koooekoeYk",
        "kooooooeYk",
        "kooooekoYk",
        "kYYYYYYYYk",
        "kkkkkkkkkk",
    ],
}


def uv_cellule(nom):
    i = CELLULES[nom]
    c, l = i % COLONNES, i // COLONNES
    return c / COLONNES, 1 - (l + 1) / LIGNES, (c + 1) / COLONNES, 1 - l / LIGNES


def sprite(nom):
    return SPRITES[nom]


def dessiner_sprite(d, nom, x, y, px, palette=None, miroir=False):
    """Dessine un sprite pixel art ; (x, y) = coin haut gauche, px = taille d'un pixel."""
    pal = dict(PALETTE)
    if palette:
        pal.update(palette)
    lignes = SPRITES[nom]
    for j, ligne in enumerate(lignes):
        if miroir:
            ligne = ligne[::-1]
        for i, ch in enumerate(ligne):
            if ch in pal:
                d.rectangle([x + i * px, y + j * px, x + (i + 1) * px - 1, y + (j + 1) * px - 1], fill=pal[ch])


def sprite_centre(d, nom, cx, cy, hauteur, palette=None, miroir=False):
    lignes = SPRITES[nom]
    px = max(1, int(hauteur / len(lignes)))
    w = len(lignes[0]) * px
    h = len(lignes) * px
    dessiner_sprite(d, nom, int(cx - w / 2), int(cy - h / 2), px, palette, miroir)


def police(taille, fine=False):
    return ImageFont.truetype(POLICE_FINE if fine else POLICE, int(taille))


def texte_contour(d, chaine, x, y, taille, couleur, contour=NUIT, ep=6, fine=False, ancre="mm"):
    d.text((x, y), chaine, font=police(taille, fine), fill=couleur, stroke_width=ep, stroke_fill=contour, anchor=ancre)


def texte_ajuste(d, s, chaine, y, taille, couleur, contour=NUIT, ep=6, largeur=0.86):
    t = taille
    while t > 20 and d.textlength(chaine, font=police(t)) > s * largeur:
        t -= 4
    texte_contour(d, chaine, s / 2, y, t, couleur, contour, ep)


def texte_pixel(d, chaine, x, y, px, couleur, ombre=NUIT, ancre="m"):
    """Texte en police matricielle (celle de l'écran DMD), agrandie en gros pixels."""
    import police_dmd
    w = police_dmd.largeur_texte(chaine)
    grille = [[None] * (w + 2) for _ in range(9)]
    police_dmd.dessiner_texte(grille, chaine, 0, 0, (1, 1, 1))
    x0 = x - (w * px / 2 if ancre == "m" else 0)
    y0 = y - 3.5 * px
    for dec, c in (((px * 0.25, px * 0.25), ombre), ((0, 0), couleur)):
        if c is None:
            continue
        for j, ligne in enumerate(grille):
            for i, v in enumerate(ligne):
                if v:
                    d.rectangle([x0 + i * px + dec[0], y0 + j * px + dec[1], x0 + (i + 1) * px - 1 + dec[0], y0 + (j + 1) * px - 1 + dec[1]], fill=c)


def degrade(d, x0, y0, x1, y1, c0, c1, pas=1):
    h = max(1, int(y1 - y0))
    for k in range(0, h, pas):
        t = k / h
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        d.rectangle([x0, y0 + k, x1, y0 + k + pas - 1], fill=c)


def grille_neon(d, s, horizon, couleur, pas=8, ep=3):
    """Sol en grille fuyante façon années 80."""
    for k in range(-pas * 2, pas * 2 + 1):
        d.line([(s / 2 + k * s / pas * 0.15, horizon), (s / 2 + k * s / pas * 1.4, s)], fill=couleur, width=ep)
    y = horizon
    e = 4
    while y < s:
        d.line([(0, y), (s, y)], fill=couleur, width=ep)
        y += e
        e *= 1.35


def etoiles(d, s, n, graine, h=None):
    rng = np.random.default_rng(graine)
    h = h or s
    for _ in range(n):
        x, y = rng.uniform(0, s), rng.uniform(0, h)
        r = rng.choice([2, 3, 4])
        d.rectangle([x, y, x + r, y + r], fill=(255, 255, int(rng.uniform(180, 255))))


def nuage_pixel(d, x, y, px):
    for (i, j, w) in ((2, 0, 4), (1, 1, 7), (0, 2, 10), (0, 3, 10)):
        d.rectangle([x + i * px, y + j * px, x + (i + w) * px, y + (j + 1) * px], fill=BLANC)
    d.rectangle([x, y + 4 * px, x + 10 * px, y + 4 * px + px // 2], fill=(180, 200, 255))


def briques(d, x0, y0, x1, y1, px, c=(200, 90, 40), joint=(90, 30, 20)):
    d.rectangle([x0, y0, x1, y1], fill=joint)
    j = 0
    y = y0
    while y < y1:
        dec = 0 if j % 2 == 0 else px * 2
        x = x0 - dec
        while x < x1:
            d.rectangle([max(x0, x + 2), y + 2, min(x1, x + px * 4 - 2), min(y1, y + px * 2 - 2)], fill=c)
            x += px * 4
        y += px * 2
        j += 1


def cadre(d, s, ep=12, couleur=CYAN):
    d.rectangle([ep // 2, ep // 2, s - ep // 2, s - ep // 2], outline=couleur, width=ep)
    d.rectangle([ep + 4, ep + 4, s - ep - 4, s - ep - 4], outline=NUIT, width=4)


def scanlines(img, force=0.18):
    arr = np.asarray(img).astype(np.float32)
    arr[1::4] *= (1 - force)
    arr[2::4] *= (1 - force * 0.5)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def _cellule(nom, s):
    img = Image.new("RGB", (s, s), NUIT)
    d = ImageDraw.Draw(img)
    if nom == "visage":
        degrade(d, 0, 0, s, s * 0.7, (40, 20, 110), (255, 110, 120), 8)
        etoiles(d, s, 30, 1, s * 0.4)
        d.ellipse([s * 0.55, s * 0.12, s * 0.85, s * 0.42], fill=(255, 200, 80))
        for k in range(5):
            d.rectangle([s * 0.5, s * (0.2 + k * 0.05), s * 0.9, s * (0.2 + k * 0.05) + 6], fill=(255, 110, 120))
        grille_neon(d, s, s * 0.7, ROSE)
        sprite_centre(d, "heros", s * 0.42, s * 0.56, s * 0.62)
        texte_pixel(d, "PLAYER 1", s / 2, s * 0.09, 6, JAUNE)
        cadre(d, s)
    elif nom == "ville":
        degrade(d, 0, 0, s, s, (90, 170, 255), (170, 220, 255), 8)
        for x, y in ((0.08, 0.12), (0.55, 0.06), (0.7, 0.3)):
            nuage_pixel(d, s * x, s * y, 10)
        d.polygon([(0, s * 0.78), (s * 0.25, s * 0.5), (s * 0.5, s * 0.78)], fill=(60, 170, 80))
        briques(d, 0, s * 0.82, s, s, 12, c=(150, 95, 55), joint=(95, 55, 30))
        d.rectangle([0, s * 0.80, s, s * 0.84], fill=VERT)
        for k in range(0, s, 24):
            d.rectangle([k, s * 0.84, k + 12, s * 0.855], fill=(40, 150, 60))
        briques(d, s * 0.55, s * 0.55, s * 0.85, s * 0.62, 8, c=(150, 150, 170), joint=(70, 70, 90))
        for k in range(3):
            sprite_centre(d, "piece", s * (0.6 + k * 0.1), s * 0.48, 36)
        d.rectangle([s * 0.82, s * 0.42, s * 0.96, s * 0.82], fill=(150, 150, 170), outline=NUIT, width=4)
        for k in range(3):
            d.rectangle([s * (0.82 + k * 0.05), s * 0.38, s * (0.82 + k * 0.05) + 16, s * 0.42], fill=(150, 150, 170), outline=NUIT, width=3)
        d.rectangle([s * 0.87, s * 0.66, s * 0.91, s * 0.82], fill=NUIT)
        sprite_centre(d, "heros", s * 0.25, s * 0.70, s * 0.2)
        sprite_centre(d, "gluant", s * 0.45, s * 0.765, s * 0.07)
        texte_pixel(d, "STAGE 1", s * 0.3, s * 0.1, 6, BLANC)
        cadre(d, s, couleur=VERT)
    elif nom == "puce":
        degrade(d, 0, 0, s, s, (30, 10, 60), (120, 20, 120), 8)
        grille_neon(d, s, s * 0.55, (80, 220, 255), 10, 2)
        sprite_centre(d, "manette", s / 2, s * 0.48, s * 0.42)
        texte_pixel(d, "PRESS START", s / 2, s * 0.85, 6, JAUNE)
        cadre(d, s, couleur=ROSE)
    elif nom == "danger":
        degrade(d, 0, 0, s, s, (60, 0, 10), (20, 0, 10), 8)
        for k in range(12):
            a = k * math.pi / 6
            d.polygon([(s / 2, s / 2), (s / 2 + math.cos(a) * s, s / 2 + math.sin(a) * s), (s / 2 + math.cos(a + 0.25) * s, s / 2 + math.sin(a + 0.25) * s)], fill=(110, 10, 20))
        sprite_centre(d, "boss", s / 2, s * 0.55, s * 0.62)
        texte_pixel(d, "BOSS !", s / 2, s * 0.12, 11, ROUGE, JAUNE)
        cadre(d, s, couleur=ROUGE)
    elif nom == "jackpot":
        degrade(d, 0, 0, s, s, (60, 20, 100), (10, 5, 30), 8)
        etoiles(d, s, 40, 4)
        sprite_centre(d, "trophee", s / 2, s * 0.44, s * 0.48)
        for k in range(5):
            sprite_centre(d, "piece", s * (0.14 + k * 0.18), s * 0.77, 44)
        texte_pixel(d, "HIGH SCORE", s / 2, s * 0.91, 6, JAUNE)
        cadre(d, s, couleur=JAUNE)
    elif nom == "surcharge":
        degrade(d, 0, 0, s, s, (0, 70, 140), (0, 20, 50), 8)
        for k in range(6):
            y = s * (0.88 - k * 0.12)
            d.rectangle([s * 0.06 + k * s * 0.07, y, s * 0.94, y + s * 0.03], fill=CYAN if k % 2 else VIOLET)
        d.polygon([(s * 0.5, s * 0.22), (s * 0.72, s * 0.46), (s * 0.58, s * 0.46), (s * 0.58, s * 0.66), (s * 0.42, s * 0.66), (s * 0.42, s * 0.46), (s * 0.28, s * 0.46)], fill=VERT, outline=NUIT)
        sprite_centre(d, "etoile", s * 0.16, s * 0.3, 70)
        sprite_centre(d, "etoile", s * 0.84, s * 0.3, 70)
        texte_pixel(d, "WARP", s / 2, s * 0.1, 11, JAUNE)
        texte_pixel(d, "LEVEL UP", s / 2, s * 0.8, 7, BLANC)
        cadre(d, s, couleur=CYAN)
    elif nom == "hack":
        degrade(d, 0, 0, s, s, (20, 60, 60), (5, 20, 30), 8)
        etoiles(d, s, 25, 9)
        sprite_centre(d, "disquette", s * 0.32, s * 0.48, s * 0.36)
        sprite_centre(d, "potion", s * 0.70, s * 0.47, s * 0.36)
        texte_pixel(d, "SAVE", s / 2, s * 0.13, 10, VERT)
        texte_pixel(d, "POWER-UP", s / 2, s * 0.82, 7, JAUNE)
        cadre(d, s, couleur=VERT)
    elif nom == "noyau":
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx, dy = (xx - s / 2) / (s / 2), (yy - s / 2) / (s / 2)
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        spirale = (np.sin(a * 3 + r * 14) > 0).astype(np.float32)
        arr = np.zeros((s, s, 3), np.float32)
        arr[..., 0] = 0.55 + 0.45 * spirale
        arr[..., 1] = 0.15 + 0.2 * (1 - spirale) + np.clip(0.35 - r, 0, 1) * 2
        arr[..., 2] = 0.85 + 0.15 * spirale
        arr *= (r < 1.0)[..., None]
        arr = arr[::8, ::8].repeat(8, 0).repeat(8, 1)
        img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        sprite_centre(d, "etoile", s / 2, s / 2, s * 0.26)
        d.ellipse([6, 6, s - 6, s - 6], outline=CYAN, width=12)
    if nom != "noyau":
        img = scanlines(img, 0.12)
    return img


def texture_atlas_pil():
    s = CELLULE
    atlas = Image.new("RGB", (s * COLONNES, s * LIGNES))
    for nom, i in CELLULES.items():
        atlas.paste(_cellule(nom, s), ((i % COLONNES) * s, (i // COLONNES) * s))
    return atlas


def texture_atlas():
    arr = np.asarray(texture_atlas_pil()).astype(np.float32) / 255.0
    return gf.sauver_image("atlas_arcade", arr)


if __name__ == "__main__":
    texture_atlas_pil().save("/tmp/atlas_arcade.png")
