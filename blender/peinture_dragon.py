"""Peintures 2D de la table L'Antre du Dragon : feu, ciel, montagnes, parchemin, or, plateau complet."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import cKDTree

DOSSIER = os.path.dirname(os.path.abspath(__file__))
POLICES = os.path.join(DOSSIER, "polices")
F = np.float32


def fonte(nom, taille):
    f = ImageFont.truetype(os.path.join(POLICES, nom + ".ttf"), int(taille))
    if nom == "Cinzel":
        f.set_variation_by_axes([800])
    return f


def bruit(h, w, cellule, graine, octaves=5):
    rng = np.random.default_rng(graine)
    t = np.zeros((h, w), F)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(2.0, cellule / 2 ** o)
        g = rng.random((int(h / c) + 4, int(w / c) + 4)).astype(F)
        ys, xs = np.arange(h, dtype=F) / c, np.arange(w, dtype=F) / c
        iy, ix = ys.astype(int), xs.astype(int)
        fy, fx = ys - iy, xs - ix
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        a, b = g[iy], g[iy + 1]
        t += amp * ((a[:, ix] * (1 - fx) + a[:, ix + 1] * fx) * (1 - fy) + (b[:, ix] * (1 - fx) + b[:, ix + 1] * fx) * fy)
        tot += amp
        amp *= 0.5
    return t / tot


def palette(t, stops):
    t = np.clip(t, 0, 1)
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][k] for s in stops]) for k in range(3)], -1).astype(F)


FEU = [(0, (0, 0, 0)), (0.22, (0.30, 0.02, 0.0)), (0.45, (0.85, 0.16, 0.01)), (0.68, (1.0, 0.50, 0.05)), (0.88, (1.0, 0.86, 0.35)), (1, (1.0, 0.98, 0.85))]
PIERRE = [(0, (0.035, 0.034, 0.042)), (0.5, (0.115, 0.108, 0.115)), (1, (0.23, 0.21, 0.20))]


def melange(a, b, m):
    m = m[..., None] if m.ndim == 2 else m
    return a * (1 - m) + b * m


def jet(h, w, a, b, r0, r1, graine, force=1.0):
    """Jet de flammes de a vers b (pixels) : renvoie (couleur, masque)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    d = np.array(b, F) - np.array(a, F)
    L = float(np.hypot(*d))
    u = d / L
    s = ((xx - a[0]) * u[0] + (yy - a[1]) * u[1]) / L
    t = (-(xx - a[0]) * u[1] + (yy - a[1]) * u[0])
    e = max(4.0, r1 * 0.9)
    n = bruit(h, w, e, graine, 5) - 0.5
    n2 = bruit(h, w, e * 0.45, graine + 9, 4) - 0.5
    larg = r0 + (r1 - r0) * np.clip(s, 0, 1) ** 0.8
    t = t + n * larg * 2.0 * np.clip(s * 1.6 + 0.12, 0, 1)
    v = 1 - np.abs(t) / larg
    v = v * np.clip(s * 14 + 0.4, 0, 1) * np.clip((1.12 - s + n * 0.8) * 2.4, 0, 1) + n2 * 0.55 * np.clip(s * 3, 0, 1)
    v = np.clip(v * force, 0, 1)
    return palette(v, FEU), np.clip(v * 2.2, 0, 1)


def lueur(img, x, y, r, c, f=1.0):
    h, w = img.shape[:2]
    x0, x1, y0, y1 = max(0, int(x - r)), min(w, int(x + r)), max(0, int(y - r)), min(h, int(y + r))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F)
    k = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 2 * f
    img[y0:y1, x0:x1] += k[..., None] * np.array(c, F)


def braises(img, n, graine, zone=None, rmax=3):
    h, w = img.shape[:2]
    rng = np.random.default_rng(graine)
    x0, y0, x1, y1 = zone or (0, 0, w, h)
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.uniform(0.8, rmax)
        lueur(img, x, y, r * 5, (1.0, 0.32, 0.04), 0.8)
        lueur(img, x, y, r * 1.8, (1.0, 0.8, 0.4), 1.2)


def ciel(h, w, graine, horizon=0.7):
    y = np.linspace(0, 1, h, dtype=F)[:, None] * np.ones((1, w), F)
    img = palette(y / horizon, [(0, (0.012, 0.008, 0.030)), (0.35, (0.10, 0.035, 0.085)), (0.72, (0.46, 0.09, 0.05)), (1, (0.98, 0.38, 0.08))])
    n = bruit(h, w, w * 0.28, graine, 6)
    n2 = bruit(h, w, w * 0.12, graine + 3, 5)
    nu = np.clip((n - 0.42) * 3.2, 0, 1)
    img = melange(img, img * 0.22, nu * 0.7)
    img += (np.clip(n2 - 0.55, 0, 1) * np.clip(y / horizon, 0, 1) ** 2 * 1.5)[..., None] * np.array((1.0, 0.35, 0.10), F)
    return img


def monts(img, base, amp, c, graine, neige=None):
    h, w = img.shape[:2]
    n = bruit(4, w, w / 5.0, graine, 7)[1]
    crete = np.abs(n - 0.5) * 2
    prof = (base - amp * (1 - crete) ** 1.5) * h
    yy = np.arange(h, dtype=F)[:, None]
    m = np.clip(yy - prof[None], 0, 1)
    t = bruit(h, w, w * 0.05, graine + 1, 5)
    col = np.array(c, F) * (0.55 + 0.9 * t[..., None])
    if neige:
        k = np.clip(1 - (yy - prof[None]) / (amp * h * 0.35), 0, 1) * (t > 0.48)
        col = melange(col, np.array(neige, F) * np.ones_like(col), k)
    return melange(img, col, m)


def coller(img, calque, x, y, echelle=1.0, miroir=False):
    if miroir:
        calque = calque.transpose(Image.FLIP_LEFT_RIGHT)
    calque = calque.resize((int(calque.width * echelle), int(calque.height * echelle)), Image.LANCZOS)
    base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    base.paste(calque, (int(x), int(y)), calque)
    return np.asarray(base).astype(F) / 255


def cadre(img, ep, c=(0.83, 0.60, 0.22), marge=0.012):
    h, w = img.shape[:2]
    m = int(marge * w)
    base = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(base)
    cc = tuple(int(255 * v) for v in c)
    d.rectangle([m, m, w - m, h - m], outline=cc, width=ep)
    d.rectangle([m + ep * 2, m + ep * 2, w - m - ep * 2, h - m - ep * 2], outline=tuple(int(v * 0.6) for v in cc), width=max(1, ep // 3))
    for x in (m, w - m):
        for y in (m, h - m):
            r = ep * 3
            d.polygon([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], fill=cc)
    return np.asarray(base).astype(F) / 255


def dalles(h, w, taille, graine):
    """Sol de pierres irrégulières : (couleur, joint)."""
    k = 2
    hh, ww = h // k, w // k
    rng = np.random.default_rng(graine)
    ts = taille / k
    gy, gx = np.mgrid[-1:hh / ts + 1, -1:ww / ts + 1]
    pts = np.stack([(gx + 0.5 + rng.uniform(-.36, .36, gx.shape) + (gy.astype(int) % 2) * 0.5).ravel() * ts, (gy + 0.5 + rng.uniform(-.36, .36, gy.shape)).ravel() * ts], -1)
    yy, xx = np.mgrid[0:hh, 0:ww]
    d, i = cKDTree(pts).query(np.stack([xx.ravel(), yy.ravel()], -1), k=2, workers=-1)
    bord = ((d[:, 1] - d[:, 0]) / ts).reshape(hh, ww).astype(F)
    val = rng.random(len(pts)).astype(F)[i[:, 0]].reshape(hh, ww)
    dx = (xx - pts[i[:, 0], 0].reshape(hh, ww)) / ts
    dy = (yy - pts[i[:, 0], 1].reshape(hh, ww)) / ts
    lum = 1 - 0.35 * (dx + dy)
    n = bruit(hh, ww, ts * 0.6, graine + 1, 5)
    c = palette(val * 0.55 + n * 0.55 - 0.05, PIERRE) * lum[..., None]
    joint = np.clip(1 - bord * 9, 0, 1)
    c *= (1 - 0.88 * joint)[..., None]
    grand = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(F) / 255
    return grand(c), grand(joint)


def tresor(h, w, r, graine, densite=1.0):
    """Champ de pièces d'or et de joyaux vus du dessus."""
    img = Image.new("RGB", (w, h), (46, 24, 5))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(graine)
    n = int(h * w / (r * r) * 0.75 * densite)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        rr = r * rng.uniform(0.75, 1.1)
        e = rng.uniform(0.45, 1.0)
        v = rng.uniform(0.55, 1.0)
        a = lambda s, c, dx=0, dy=0: d.ellipse([x - rr * s + dx, y - rr * e * s + dy, x + rr * s + dx, y + rr * e * s + dy], fill=tuple(int(q * v) for q in c))
        a(1.12, (25, 12, 2), r * 0.12, r * 0.22)
        a(1.0, (168, 100, 18))
        a(0.93, (250, 190, 62), -r * 0.05, -r * 0.06)
        a(0.74, (190, 122, 26))
        a(0.68, (232, 164, 44), r * 0.03, r * 0.05)
    for _ in range(max(2, n // 45)):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        rr = r * rng.uniform(0.8, 1.3)
        c = [(200, 20, 40), (30, 90, 220), (30, 170, 80), (170, 50, 200)][rng.integers(4)]
        pts = [(x + rr * math.cos(k * math.pi / 3), y + rr * math.sin(k * math.pi / 3)) for k in range(6)]
        d.polygon(pts, fill=c, outline=(20, 10, 10))
        for k in range(6):
            q = tuple(min(255, int(v * (0.5 + 0.28 * k))) for v in c)
            p = [(x + (u - x) * 0.55, y + (v - y) * 0.55) for u, v in (pts[k], pts[(k + 1) % 6])]
            d.polygon([pts[k], pts[(k + 1) % 6], p[1], p[0]], fill=q)
        d.ellipse([x - rr * .35, y - rr * .4, x - rr * .1, y - rr * .15], fill=(255, 255, 255))
    return np.asarray(img).astype(F) / 255


def parchemin(h, w, graine):
    n = bruit(h, w, w * 0.35, graine, 6)
    n2 = bruit(h, w, w * 0.02, graine + 2, 3)
    c = palette(0.35 + (n - 0.5) * 1.5 + (n2 - 0.5) * 0.35 + 0.2, [(0, (0.34, 0.20, 0.08)), (0.5, (0.66, 0.46, 0.22)), (1, (0.83, 0.66, 0.38))])
    return c


ICONES = {}


def icone(nom, d, x, y, s, c, ep):
    """Pictogrammes des classes et des lieux, dessinés au trait plein."""
    P = lambda *pts: [(x + a * s, y + b * s) for a, b in pts]
    if nom == "epee":
        d.polygon(P((-0.07, 0.35), (-0.07, -0.75), (0, -0.95), (0.07, -0.75), (0.07, 0.35)), fill=c)
        d.rectangle([x - 0.34 * s, y + 0.33 * s, x + 0.34 * s, y + 0.45 * s], fill=c)
        d.rectangle([x - 0.055 * s, y + 0.45 * s, x + 0.055 * s, y + 0.78 * s], fill=c)
        d.ellipse([x - 0.12 * s, y + 0.74 * s, x + 0.12 * s, y + 0.98 * s], fill=c)
    elif nom == "baton":
        d.line(P((-0.30, 0.95), (0.18, -0.35)), fill=c, width=int(ep * 1.4))
        d.polygon(P((0.28, -0.95), (0.50, -0.62), (0.28, -0.28), (0.06, -0.62)), fill=c)
        d.arc([x - 0.12 * s, y - 0.92 * s, x + 0.62 * s, y - 0.12 * s], 60, 200, fill=c, width=int(ep))
        for a, b in ((-0.45, -0.55), (-0.25, -0.8), (0.65, 0.05)):
            d.polygon(P((a, b - 0.13), (a + 0.04, b), (a, b + 0.13), (a - 0.04, b)), fill=c)
            d.polygon(P((a - 0.13, b), (a, b - 0.04), (a + 0.13, b), (a, b + 0.04)), fill=c)
    elif nom == "arc":
        d.arc([x - 0.95 * s, y - 0.9 * s, x + 0.45 * s, y + 0.9 * s], -72, 72, fill=c, width=int(ep * 1.6))
        d.line(P((-0.04, -0.84), (-0.04, 0.84)), fill=c, width=max(1, int(ep * 0.5)))
        d.line(P((-0.5, 0), (0.75, 0)), fill=c, width=int(ep * 0.8))
        d.polygon(P((0.95, 0), (0.62, -0.16), (0.62, 0.16)), fill=c)
    elif nom == "cle":
        d.ellipse([x - 0.38 * s, y - 0.95 * s, x + 0.38 * s, y - 0.19 * s], outline=c, width=int(ep * 1.5))
        d.line(P((0, -0.2), (0, 0.92)), fill=c, width=int(ep * 1.5))
        d.rectangle([x, y + 0.45 * s, x + 0.34 * s, y + 0.58 * s], fill=c)
        d.rectangle([x, y + 0.74 * s, x + 0.42 * s, y + 0.87 * s], fill=c)
    elif nom == "luth":
        d.ellipse([x - 0.48 * s, y - 0.1 * s, x + 0.48 * s, y + 0.95 * s], fill=c)
        d.polygon(P((-0.30, 0.1), (-0.07, -0.45), (0.07, -0.45), (0.30, 0.1)), fill=c)
        d.rectangle([x - 0.07 * s, y - 0.8 * s, x + 0.07 * s, y - 0.3 * s], fill=c)
        d.polygon(P((-0.13, -0.78), (0.13, -0.78), (0.18, -0.98), (-0.18, -0.98)), fill=c)
        d.ellipse([x - 0.15 * s, y + 0.25 * s, x + 0.15 * s, y + 0.55 * s], fill=(20, 8, 6))


def ombre_texte(img, txt, x, y, f, c, contour=(20, 9, 4), ep=3, rot=0, ancre="mm"):
    if rot:
        l, t, r, b = f.getbbox(txt, stroke_width=ep)
        im = Image.new("RGBA", (r - l + 12, b - t + 12), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((im.width / 2, im.height / 2), txt, font=f, fill=c, stroke_width=ep, stroke_fill=contour, anchor="mm")
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        img.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
    else:
        ImageDraw.Draw(img).text((x, y), txt, font=f, fill=c, stroke_width=ep, stroke_fill=contour, anchor=ancre)


def ruban(d, x, y, l, h, c=(206, 170, 112), bord=(60, 30, 12), ep=4):
    p = h * 0.55
    for s in (-1, 1):
        d.polygon([(x + s * (l / 2 - p), y + h * 0.72), (x + s * (l / 2 + p * 1.6), y + h * 0.72), (x + s * (l / 2 + p * 0.8), y + h * 0.22), (x + s * (l / 2 + p * 1.6), y - h * 0.28), (x + s * (l / 2 - p), y - h * 0.28)], fill=tuple(int(v * 0.62) for v in c), outline=bord, width=ep)
    d.rectangle([x - l / 2, y - h / 2, x + l / 2, y + h / 2], fill=c, outline=bord, width=ep)
