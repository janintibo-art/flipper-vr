"""Illustrations de la table CLAUDE, dessinées au trait : nuit étoilée, étincelle, grues en papier, bureau d'écrivain."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import peinture_dragon as pd

F = np.float32
NUIT, NUIT2, CREME, ARGILE, ARGILE_F, OR, SAUGE, ENCRE = (13, 20, 42), (30, 44, 80), (240, 230, 208), (217, 119, 87), (170, 80, 52), (224, 178, 100), (122, 152, 120), (36, 36, 54)
LIVRES = [(190, 96, 68), (44, 70, 130), (104, 136, 104), (206, 160, 76), (120, 52, 76), (214, 200, 168), (40, 110, 116), (150, 56, 40)]
RAYONS = [(0, 1.0), (28, 0.80), (58, 0.96), (90, 0.74), (118, 1.0), (150, 0.84), (182, 0.95), (212, 0.76), (240, 1.0), (272, 0.82), (300, 0.93), (331, 0.75)]


def fonte(nom, taille):
    return pd.fonte({"serif": "DMSerifDisplay-Regular", "main": "Caveat"}.get(nom, nom), taille)


def tab(im):
    return np.asarray(im.convert("RGB")).astype(F) / 255


def img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def ciel(h, w, graine, haut=(7, 10, 26), bas=(34, 44, 86), voile=(90, 60, 96)):
    t = np.linspace(0, 1, h, dtype=F)[:, None, None]
    a = np.array(haut, F) / 255 * (1 - t) + np.array(bas, F) / 255 * t
    a = np.repeat(a, w, 1)
    n = pd.bruit(h // 4, w // 4, w / 10, graine, 4)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(F) / 255
    a += (np.clip(n - 0.5, 0, 1) * 0.55)[..., None] * np.array(voile, F) / 255
    return a


def etoiles(a, n, graine, zone=None, taille=1.0):
    h, w = a.shape[:2]
    rng = np.random.default_rng(graine)
    x0, y0, x1, y1 = zone or (0, 0, w, h)
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        f = rng.random() ** 3
        c = (1.0, 0.92 - 0.2 * rng.random(), 0.75 + 0.25 * rng.random())
        pd.lueur(a, x, y, (1.6 + 5 * f) * taille, c, 0.5 + 0.9 * f)
        if f > 0.55:
            r = (9 + 22 * f) * taille
            for dx, dy in ((1, 0), (0, 1)):
                for s in np.linspace(-r, r, int(r * 2)):
                    xi, yi = int(x + dx * s), int(y + dy * s)
                    if 0 <= xi < w and 0 <= yi < h:
                        a[yi, xi] += np.array(c, F) * (1 - abs(s) / r) ** 2 * 0.7


def etincelle(d, cx, cy, R, c, rot=0.0, gras=1.0):
    for a, lg in RAYONS:
        a = math.radians(a + 4) + rot
        u, v = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
        r0, r1, w0, w1 = 0.10 * R, lg * R, 0.066 * R * gras, 0.094 * R * gras
        p = lambda r, w: (cx + u[0] * r + v[0] * w, cy + u[1] * r + v[1] * w)
        d.polygon([p(r0, -w0), p(r1, -w1), p(r1, w1), p(r0, w0)], fill=c)
        x, y = p(r1, 0)
        d.ellipse([x - w1, y - w1, x + w1, y + w1], fill=c)
    d.ellipse([cx - 0.2 * R, cy - 0.2 * R, cx + 0.2 * R, cy + 0.2 * R], fill=c)


def grue(d, cx, cy, s, c=CREME, ombre=None, miroir=False, trait=None, ep=2):
    m = -1 if miroir else 1
    P = lambda x, y: (cx + m * x * s, cy - y * s)
    ombre = ombre or tuple(int(v * 0.72) for v in c)
    formes = [([(-0.19, 0), (-0.47, 0.40), (-0.08, 0.065)], ombre), ([(0.19, 0), (0.41, 0.42), (0.08, 0.065)], ombre),
              ([(0.41, 0.42), (0.56, 0.31), (0.385, 0.345)], c), ([(0.19, 0), (0, -0.10), (-0.19, 0), (0, 0.075)], c),
              ([(-0.15, 0.06), (0.15, 0.06), (0.10, 0.62)], c), ([(-0.15, 0.06), (0.10, 0.62), (-0.02, 0.30)], ombre)]
    for pts, coul in formes:
        d.polygon([P(*p) for p in pts], fill=coul, outline=trait, width=ep if trait else 0)


def rangee_livres(d, x0, x1, base, hmin, hmax, graine, trait=None):
    rng = np.random.default_rng(graine)
    x = x0
    while x < x1 - 4:
        w = min(rng.uniform(0.22, 0.5) * hmin, x1 - x)
        h = rng.uniform(hmin, hmax)
        c = LIVRES[int(rng.integers(len(LIVRES)))]
        d.rectangle([x, base - h, x + w, base], fill=c, outline=trait or tuple(int(v * 0.55) for v in c), width=2)
        for t in (0.18, 0.80):
            d.line([(x + 2, base - h * t), (x + w - 2, base - h * t)], fill=OR, width=max(2, int(h * 0.02)))
        x += w


def pile_livres(d, cx, base, larg, n, graine, ep):
    rng = np.random.default_rng(graine)
    y = base
    for k in range(n):
        h = ep * rng.uniform(0.8, 1.2)
        w = larg * rng.uniform(0.78, 1.0)
        dx = rng.uniform(-0.06, 0.06) * larg
        c = LIVRES[int(rng.integers(len(LIVRES)))]
        d.rounded_rectangle([cx - w / 2 + dx, y - h, cx + w / 2 + dx, y], radius=h * 0.18, fill=c, outline=tuple(int(v * 0.55) for v in c), width=2)
        d.rectangle([cx - w / 2 + dx + h * 0.5, y - h * 0.82, cx + w / 2 + dx, y - h * 0.18], fill=CREME)
        y -= h
    return y


def tasse(d, cx, base, s, c=CREME):
    d.pieslice([cx - s, base - s * 2.0, cx + s, base], 0, 180, fill=c)
    d.rectangle([cx - s, base - s * 1.25, cx + s, base - s], fill=c)
    d.arc([cx + s * 0.65, base - s * 1.15, cx + s * 1.5, base - s * 0.35], -100, 100, fill=c, width=max(2, int(s * 0.16)))
    d.ellipse([cx - s * 1.5, base - s * 0.14, cx + s * 1.5, base + s * 0.12], fill=c)
    d.line([(cx - s, base - s * 1.0), (cx + s, base - s * 1.0)], fill=ARGILE, width=max(2, int(s * 0.08)))
    for k in (-1, 0, 1):
        pts = [(cx + k * s * 0.45 + math.sin(t * 5 + k) * s * 0.16, base - s * 1.45 - t * s * 1.5) for t in np.linspace(0, 1, 14)]
        d.line(pts, fill=(200, 196, 200), width=max(2, int(s * 0.07)), joint="curve")


def lampe(d, cx, base, s, vers=-1):
    d.ellipse([cx - s * 0.6, base - s * 0.16, cx + s * 0.6, base + s * 0.06], fill=SAUGE)
    a, b, c = (cx, base - s * 0.1), (cx - vers * s * 0.45, base - s * 1.35), (cx + vers * s * 0.55, base - s * 2.25)
    d.line([a, b, c], fill=OR, width=max(3, int(s * 0.07)), joint="curve")
    d.polygon([(c[0] - vers * s * 0.1, c[1] - s * 0.3), (c[0] + vers * s * 0.75, c[1] - s * 0.15), (c[0] + vers * s * 0.85, c[1] + s * 0.55), (c[0] + vers * s * 0.05, c[1] + s * 0.25)], fill=SAUGE)
    return (c[0] + vers * s * 0.5, c[1] + s * 0.42)


def constellation(d, pts, liens, c=(150, 160, 200), r=4, ep=2):
    for i, j in liens:
        d.line([pts[i], pts[j]], fill=c, width=ep)
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=CREME)


def fronton(W=1092, H=1024, k=2):
    w, h = W * k, H * k
    a = ciel(h, w, 7)
    cx, cy, R = w * 0.5, h * 0.545, w * 0.200
    pd.lueur(a, cx, cy, R * 2.6, (1.0, 0.45, 0.22), 0.55)
    pd.lueur(a, cx, h * 0.84, w * 0.55, (1.0, 0.62, 0.30), 0.30)
    etoiles(a, 520, 11, taille=k * 0.8)
    im = img(a)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    for ox, oy, n in ((0.14, 0.33, 5), (0.80, 0.26, 6), (0.86, 0.60, 4), (0.16, 0.62, 4)):
        pts = [(w * (ox + rng.uniform(-.09, .09)), h * (oy + rng.uniform(-.07, .07))) for _ in range(n)]
        constellation(d, pts, [(i, i + 1) for i in range(n - 1)], r=3 * k, ep=k)
    # le livre ouvert d'où monte l'étincelle
    base = h * 0.895
    d.rectangle([0, base, w, h], fill=(46, 26, 16))
    d.rectangle([0, base, w, base + 5 * k], fill=(104, 62, 34))
    lum = Image.new("L", (w, h), 0)
    ImageDraw.Draw(lum).polygon([(cx - w * 0.16, base - h * 0.03), (cx + w * 0.16, base - h * 0.03), (cx + R * 0.9, cy), (cx - R * 0.9, cy)], fill=70)
    lum = lum.filter(ImageFilter.GaussianBlur(26 * k))
    im.paste(Image.new("RGB", (w, h), (255, 196, 140)), (0, 0), lum)
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        d.polygon([(cx, base - h * 0.012), (cx + s * w * 0.19, base - h * 0.052), (cx + s * w * 0.20, base - h * 0.012), (cx, base + h * 0.022)], fill=CREME, outline=(120, 96, 70), width=k)
        for t in (0.3, 0.5, 0.7):
            d.line([(cx + s * w * 0.03, base - h * (0.004 + 0.012 * t)), (cx + s * w * 0.17, base - h * (0.012 + 0.036 * t))], fill=(150, 130, 110), width=k)
    d.polygon([(cx - w * 0.205, base - h * 0.006), (cx, base + h * 0.030), (cx + w * 0.205, base - h * 0.006), (cx + w * 0.205, base + h * 0.012), (cx, base + h * 0.046), (cx - w * 0.205, base + h * 0.012)], fill=ARGILE_F)
    etincelle(d, cx, cy, R, ARGILE)
    rangee_livres(d, w * 0.035, w * 0.20, base, h * 0.085, h * 0.135, 3)
    tasse(d, w * 0.262, base, w * 0.022)
    y = pile_livres(d, w * 0.80, base, w * 0.15, 4, 8, h * 0.022)
    grue(d, w * 0.80, y - h * 0.018, w * 0.09, miroir=True)
    lp = lampe(d, w * 0.925, base, w * 0.055)
    for x, y, s, mi in ((0.20, 0.42, 0.085, False), (0.10, 0.50, 0.055, False), (0.30, 0.335, 0.05, False), (0.76, 0.44, 0.075, True), (0.885, 0.385, 0.05, True), (0.69, 0.34, 0.04, True)):
        grue(d, w * x, h * y, w * s, miroir=mi)
    f = fonte("main", 50 * k)
    d.text((cx, h * 0.800), "l'atelier des idées", font=f, fill=CREME, anchor="mm")
    a = tab(im.resize((W, H), Image.LANCZOS))
    return pd.cadre(a, 6, c=(0.85, 0.62, 0.34))


def flanc(W=2048, H=768, k=2):
    w, h = W * k, H * k
    a = ciel(h, w, 23)
    pd.lueur(a, w * 0.16, h * 0.52, h * 0.95, (1.0, 0.45, 0.22), 0.55)
    etoiles(a, 620, 5, taille=k * 0.8)
    im = img(a)
    d = ImageDraw.Draw(im)
    etincelle(d, w * 0.16, h * 0.52, h * 0.36, ARGILE)
    for i in range(11):
        t = i / 10
        grue(d, w * (0.30 + 0.60 * t), h * (0.72 - 0.42 * t + 0.07 * math.sin(i * 2.1)), h * (0.09 + 0.11 * t), miroir=False)
    rng = np.random.default_rng(9)
    pts = [(w * (0.36 + 0.055 * i), h * (0.16 + 0.10 * rng.random())) for i in range(6)]
    constellation(d, pts, [(i, i + 1) for i in range(5)], r=3 * k, ep=k)
    a = tab(im.resize((W, H), Image.LANCZOS))
    return pd.cadre(a, 6, c=(0.85, 0.62, 0.34), marge=0.016)


def atlas(S=1024, k=2):
    s = S * k
    c = s // 2
    a = ciel(s, s, 31)
    etoiles(a, 260, 2, taille=k * 0.7)
    for x, y in ((0.25, 0.25), (0.75, 0.25)):
        pd.lueur(a, s * x, s * y, c * 0.5, (1.0, 0.45, 0.22), 0.5)
    im = img(a)
    d = ImageDraw.Draw(im)
    etincelle(d, c * 0.5, c * 0.5, c * 0.30, ARGILE)
    grue(d, c * 1.5, c * 0.60, c * 0.52)
    # bas gauche : thé et livres ; bas droite : plume et encrier
    d.rectangle([0, c, c, s], fill=(52, 30, 18))
    rangee_livres(d, c * 0.08, c * 0.92, c * 1.62, c * 0.28, c * 0.42, 5)
    tasse(d, c * 0.5, c * 1.90, c * 0.085)
    d.rectangle([c, c, s, s], fill=NUIT2)
    d.ellipse([c * 1.32, c * 1.62, c * 1.62, c * 1.86], fill=(20, 26, 60), outline=OR, width=3 * k)
    d.rectangle([c * 1.40, c * 1.54, c * 1.54, c * 1.66], fill=OR)
    q0, q1 = (c * 1.47, c * 1.60), (c * 1.78, c * 1.10)
    d.line([q0, q1], fill=CREME, width=3 * k)
    for cote in (-1, 1):
        pts = [q1]
        for t in np.linspace(1, 0.25, 12):
            px, py = q0[0] + (q1[0] - q0[0]) * t, q0[1] + (q1[1] - q0[1]) * t
            l = c * 0.10 * math.sin(math.pi * ((t - 0.25) / 0.75) ** 0.8)
            pts.append((px + cote * l * 0.85, py + cote * l * 0.53))
        d.polygon(pts, fill=ARGILE if cote > 0 else ARGILE_F)
    return tab(im.resize((S, S), Image.LANCZOS))


def page(w, h, graine=3, lignes=0):
    n = pd.bruit(h, w, w * 0.4, graine, 5)
    a = np.empty((h, w, 3), F)
    a[:] = np.array((0.80, 0.745, 0.63), F)
    a *= (0.90 + 0.2 * n)[..., None]
    if lignes:
        for y in range(lignes, h - lignes // 2, lignes):
            a[y:y + 2] *= np.array((0.80, 0.86, 0.95), F)
    return a


def tablier(W=1024, H=256):
    a = ciel(H, W, 14, haut=(10, 15, 34), bas=(24, 34, 68))
    etoiles(a, 90, 3)
    im = img(a)
    d = ImageDraw.Draw(im)
    for x in (0.08, 0.92):
        etincelle(d, W * x, H * 0.5, H * 0.26, ARGILE)
    return pd.cadre(tab(im), 5, c=(0.85, 0.62, 0.34), marge=0.008)


def carte(W=512, H=320):
    im = img(page(W, H, 60))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], outline=ARGILE_F, width=3)
    etincelle(d, 44, 40, 22, ARGILE)
    d.text((W / 2 + 18, 38), "COMMENT JOUER AVEC CLAUDE", font=fonte("serif", 25), fill=ENCRE, anchor="mm")
    for k, t in enumerate(("C-L-A-U-D-E : une idée attend sous l'étincelle", "L'étincelle lance une demande : poème, code, enquête, conte",
                           "Chaque tir remplit le contexte : 10 jetons = 2 billes", "O-U-I : le temps ralentit pour mieux viser",
                           "Rampe droite : plie des grues, 3 grues = un vœu dans le thé", "Pause thé : choisis avec les battes",
                           "3 cibles ? : le tiroir à outils s'ouvre", "Battes : le moment où tu appuies choisit le tir")):
        d.text((24, 74 + k * 26), t, font=fonte("main", 23), fill=ENCRE, anchor="lm")
    d.text((W - 22, H - 26), "fait avec joie, pour Tibo", font=fonte("main", 24), fill=ARGILE_F, anchor="rm")
    return tab(im)
