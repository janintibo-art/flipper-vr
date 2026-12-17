"""Peinture du plateau de chaque étape de La Citadelle (une image par étape, plateau entier)."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = 0.56
Y0 = -0.06
Y1 = 1.45
LARG = 384
HAUT = int(round(LARG * (Y1 - Y0) / W))
SUR = 2


def _px(x, y):
    return ((x + W / 2) / W * LARG * SUR, (Y1 - y) / (Y1 - Y0) * HAUT * SUR)


def _pts(pts):
    return [_px(x, y) for x, y in pts]


def _r(m):
    return m / W * LARG * SUR


def _c(rgb, a=255):
    return tuple(int(max(0, min(1, v)) * 255) for v in rgb) + (a,)


def _cercle(d, x, y, r, **kw):
    cx, cy = _px(x, y)
    rr = _r(r)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], **kw)


def _embleme(d, e, cx, cy, k, coul):
    def P(pts):
        d.polygon(_pts([(cx + px * k, cy + py * k) for px, py in pts]), fill=coul)

    if e == 0:
        P([(-0.8, -0.7), (0.8, -0.7), (0.8, 0.2), (0.0, 0.9), (-0.8, 0.2)])
        P([(0.35, 0.45), (0.6, 0.45), (0.6, 0.85), (0.35, 0.85)])
    elif e == 1:
        P([(-0.35, -0.8), (0.35, -0.8), (0.2, 0.3), (-0.2, 0.3)])
        for a in range(4):
            t = math.radians(45 + 90 * a)
            c, s = math.cos(t), math.sin(t)
            pale = [(0.05, 0.0), (0.95, 0.0), (0.95, 0.22), (0.05, 0.22)]
            P([(px * c - py * s, 0.35 + px * s + py * c) for px, py in pale])
    elif e == 2:
        for i, (w, y) in enumerate(((0.8, -0.4), (0.62, 0.05), (0.45, 0.45))):
            P([(-w, y), (w, y), (0.0, y + 0.55)])
        P([(-0.1, -0.85), (0.1, -0.85), (0.1, -0.4), (-0.1, -0.4)])
    elif e == 3:
        P([(-0.9, -0.2), (0.9, -0.2), (0.9, 0.05), (-0.9, 0.05)])
        for i in range(-2, 3):
            P([(i * 0.36 - 0.05, 0.05), (i * 0.36 + 0.05, 0.05), (i * 0.36 + 0.05, 0.6), (i * 0.36 - 0.05, 0.6)])
        for j in range(3):
            y = -0.45 - j * 0.18
            d.line(_pts([(cx + (-0.9 + t * 0.1) * k, cy + (y + 0.05 * math.sin(t * 1.6)) * k) for t in range(19)]), fill=coul, width=int(_r(0.012)))
    elif e == 4:
        P([(-0.7, -0.8), (0.7, -0.8), (0.7, 0.45), (-0.7, 0.45)])
        for i in range(4):
            x = -0.7 + i * 0.4
            P([(x, 0.45), (x + 0.22, 0.45), (x + 0.22, 0.75), (x, 0.75)])
    elif e == 5:
        for sgn in (-1, 1):
            t = math.radians(40 * sgn)
            c, s = math.cos(t), math.sin(t)
            lame = [(-0.07, -0.5), (0.07, -0.5), (0.07, 0.75), (0.0, 0.9), (-0.07, 0.75)]
            garde = [(-0.3, -0.5), (0.3, -0.5), (0.3, -0.38), (-0.3, -0.38)]
            poignee = [(-0.05, -0.85), (0.05, -0.85), (0.05, -0.5), (-0.05, -0.5)]
            for f in (lame, garde, poignee):
                P([(px * c - py * s, px * s + py * c) for px, py in f])
    elif e == 6:
        P([(-0.55, -0.8), (0.55, -0.8), (0.55, 0.5), (-0.55, 0.5)])
        for x in (-0.55, -0.15, 0.25):
            P([(x, 0.5), (x + 0.3, 0.5), (x + 0.3, 0.75), (x, 0.75)])
        d.ellipse([*_px(cx - 0.12 * k, cy + 0.12 * k), *_px(cx + 0.12 * k, cy - 0.12 * k)], fill=(0, 0, 0, 120))
    else:
        P([(-0.75, 0.25), (0.0, -0.85), (0.75, 0.25), (0.45, 0.55), (-0.45, 0.55)])
        P([(-0.45, 0.5), (-0.75, 0.95), (-0.2, 0.55)])
        P([(0.45, 0.5), (0.75, 0.95), (0.2, 0.55)])


def peindre(e, base, couleur):
    """base : texture de l'étape (N x N x 3, valeurs 0..1). Renvoie l'image du plateau (HAUT x LARG x 3)."""
    tuile = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).resize((LARG, LARG), Image.BILINEAR)
    fond = Image.new("RGB", (LARG, HAUT))
    for y in range(0, HAUT, LARG):
        fond.paste(tuile, (0, y))
    fond = fond.resize((LARG * SUR, HAUT * SUR), Image.BILINEAR).convert("RGBA")
    calque = Image.new("RGBA", fond.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    clair = tuple(min(1.0, 0.35 + c * 0.8) for c in couleur)
    sombre = tuple(c * 0.35 for c in couleur)
    or_ = (1.0, 0.78, 0.30)

    for sg in (-1, 1):
        x0, y0, x1, y1 = -sg * 0.05, 0.26, sg * 0.22, 0.73
        ang = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(ang) * 0.028, math.cos(ang) * 0.028
        d.polygon(_pts([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]), fill=_c(clair, 55))
        for t in (0.15, 0.32, 0.49, 0.66, 0.83):
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ux, uy = math.cos(ang) * 0.016, math.sin(ang) * 0.016
            d.line(_pts([(cx - ux + nx * 0.7, cy - uy + ny * 0.7), (cx + ux, cy + uy), (cx - ux - nx * 0.7, cy - uy - ny * 0.7)]),
                   fill=_c(clair, 120), width=int(_r(0.004)))

    _cercle(d, 0.0, 1.00, 0.215, fill=_c(sombre, 150), outline=_c(or_, 200), width=int(_r(0.006)))
    _cercle(d, 0.0, 1.00, 0.195, outline=_c(or_, 130), width=int(_r(0.002)))
    for i in range(24):
        a = i * math.tau / 24
        r0, r1 = 0.198, 0.212
        d.line(_pts([(r0 * math.cos(a), 1.0 + r0 * math.sin(a)), (r1 * math.cos(a), 1.0 + r1 * math.sin(a))]), fill=_c(or_, 160), width=int(_r(0.002)))
    _embleme(d, e, 0.0, 1.0, 0.15, _c(clair, 110))

    _cercle(d, 0.0, 0.715, 0.062, fill=_c(sombre, 140), outline=_c(or_, 190), width=int(_r(0.004)))
    for i in range(8):
        a = math.pi / 2 + i * math.tau / 8
        r0, r1 = 0.064, 0.090 if i % 2 == 0 else 0.076
        p0 = (r0 * math.cos(a), 0.715 + r0 * math.sin(a))
        p1 = (r1 * math.cos(a), 0.715 + r1 * math.sin(a))
        pa = (0.012 * math.cos(a + math.pi / 2), 0.012 * math.sin(a + math.pi / 2))
        d.polygon(_pts([(p0[0] + pa[0], p0[1] + pa[1]), p1, (p0[0] - pa[0], p0[1] - pa[1])]), fill=_c(or_, 170))

    d.rounded_rectangle([*_px(-0.15, 0.425), *_px(0.15, 0.385)], radius=_r(0.008), fill=_c(sombre, 200), outline=_c(or_, 200), width=int(_r(0.003)))
    for sg in (-1, 1):
        d.polygon(_pts([(sg * 0.15, 0.425), (sg * 0.19, 0.425), (sg * 0.172, 0.405), (sg * 0.19, 0.385), (sg * 0.15, 0.385)]), fill=_c(sombre, 200))

    for sg in (-1, 1):
        x = sg * (W / 2 - 0.012)
        d.line(_pts([(x, 0.42), (x, 1.14)]), fill=_c(or_, 120), width=int(_r(0.003)))
        x2 = sg * (W / 2 - 0.020)
        d.line(_pts([(x2, 0.45), (x2, 1.10)]), fill=_c(or_, 70), width=int(_r(0.0015)))
        for k in range(4):
            yy = 0.52 + k * 0.17
            cx = sg * (W / 2 - 0.016)
            d.polygon(_pts([(cx, yy + 0.012), (cx + 0.006, yy), (cx, yy - 0.012), (cx - 0.006, yy)]), fill=_c(or_, 150))

    for k in range(5):
        x = -0.10 + k * 0.05
        d.polygon(_pts([(x, 1.32), (x + 0.012, 1.305), (x, 1.29), (x - 0.012, 1.305)]), fill=_c(clair, 90))

    ombre = Image.new("L", fond.size, 0)
    od = ImageDraw.Draw(ombre)
    m = int(_r(0.05))
    od.rectangle([m, m, fond.size[0] - m, fond.size[1] - m], fill=255)
    ombre = ombre.filter(ImageFilter.GaussianBlur(m * 0.8))
    noir = Image.new("RGBA", fond.size, (8, 6, 4, 255))
    fond = Image.composite(fond, noir, ombre.point(lambda v: int(110 + v * 145 / 255)))
    fond = Image.alpha_composite(fond, calque).convert("RGB").resize((LARG, HAUT), Image.LANCZOS)
    return np.asarray(fond, dtype=np.float32) / 255.0
