import math
import numpy as np

N = 512


def _rng(graine):
    return np.random.default_rng(graine)


def bruit_tuile(n, cellules, graine):
    g = _rng(graine).random((cellules, cellules)).astype(np.float32)
    t = np.arange(n, dtype=np.float32) * cellules / n
    i0 = t.astype(np.int32) % cellules
    i1 = (i0 + 1) % cellules
    f = t - np.floor(t)
    f = f * f * (3 - 2 * f)
    fy = f[:, None]
    fx = f[None, :]
    a = g[i0][:, i0]
    b = g[i0][:, i1]
    c = g[i1][:, i0]
    d = g[i1][:, i1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm_tuile(n, cellules, graine, octaves=5):
    t = np.zeros((n, n), np.float32)
    amp, total, c = 0.5, 0.0, cellules
    for o in range(octaves):
        t += amp * bruit_tuile(n, max(2, int(c)), graine + o * 31)
        total += amp
        amp *= 0.5
        c *= 2
        if c > n // 2:
            break
    return t / total


def voronoi_tuile(n, npts, graine, etire=(1.0, 1.0)):
    rng = _rng(graine)
    pts = rng.random((npts, 2)).astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    d1 = np.full((n, n), 9.0, np.float32)
    d2 = np.full((n, n), 9.0, np.float32)
    ident = np.zeros((n, n), np.int32)
    for k, (px, py) in enumerate(pts):
        dx = np.abs(xx - px)
        dx = np.minimum(dx, 1 - dx) * etire[0]
        dy = np.abs(yy - py)
        dy = np.minimum(dy, 1 - dy) * etire[1]
        d = np.sqrt(dx * dx + dy * dy)
        plus_proche = d < d1
        d2 = np.where(plus_proche, d1, np.minimum(d2, d))
        ident = np.where(plus_proche, k, ident)
        d1 = np.where(plus_proche, d, d1)
    return d1, d2, ident


def _couleur(*c):
    return np.array(c, np.float32)


def _melange(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def _pierres_cellules(n, npts, graine, base, variation, joint, largeur_joint, etire=(1.0, 1.0)):
    d1, d2, ident = voronoi_tuile(n, npts, graine, etire)
    rng = _rng(graine + 5)
    teintes = rng.uniform(1 - variation, 1 + variation, (npts, 3)).astype(np.float32)
    teintes[:, 1:] = teintes[:, :1] * rng.uniform(0.95, 1.05, (npts, 2))
    img = base[None, None, :] * teintes[ident]
    grain = fbm_tuile(n, 16, graine + 9)
    img = img * (0.8 + 0.4 * grain[..., None])
    bord = np.clip((d2 - d1) / largeur_joint, 0, 1)
    bombe = 0.75 + 0.25 * np.sqrt(bord)
    img = img * bombe[..., None]
    return _melange(joint[None, None, :] * np.ones((n, n, 1), np.float32), img, bord * 1.4 - 0.15)


def paves():
    img = _pierres_cellules(N, 110, 11, _couleur(0.36, 0.31, 0.26), 0.22, _couleur(0.10, 0.09, 0.07), 0.018)
    salete = fbm_tuile(N, 4, 12)
    return img * (0.85 + 0.3 * salete[..., None])


def champs():
    y = np.arange(N, dtype=np.float32)[:, None] / N
    x = np.arange(N, dtype=np.float32)[None, :] / N
    sillons = 0.5 + 0.5 * np.sin(x * 2 * np.pi * 14)
    b = fbm_tuile(N, 8, 21)
    fin = fbm_tuile(N, 64, 22, 3)
    terre = _couleur(0.30, 0.20, 0.10)
    ble = _couleur(0.78, 0.60, 0.22)
    vert = _couleur(0.35, 0.45, 0.15)
    tiges = np.clip((fin - 0.45) * 4 + sillons * 0.6 - 0.2, 0, 1)
    base = _melange(terre[None, None, :] * np.ones((N, N, 1), np.float32), ble, tiges)
    base = _melange(base, vert, np.clip((b - 0.55) * 3, 0, 1) * 0.6)
    return base * (0.8 + 0.35 * fin[..., None]) + 0 * y[..., None]


def foret():
    b = fbm_tuile(N, 6, 31)
    fin = fbm_tuile(N, 48, 32, 4)
    mousse = _couleur(0.10, 0.22, 0.07)
    humus = _couleur(0.16, 0.11, 0.06)
    img = _melange(humus[None, None, :] * np.ones((N, N, 1), np.float32), mousse, (b - 0.35) * 3)
    rng = _rng(33)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for k in range(220):
        cx, cy = rng.random(2) * N
        r = rng.uniform(4, 9)
        a = rng.uniform(0, math.pi)
        dx = np.minimum(np.abs(xx - cx), N - np.abs(xx - cx))
        dy = np.minimum(np.abs(yy - cy), N - np.abs(yy - cy))
        u = dx * math.cos(a) + dy * math.sin(a)
        v = -dx * math.sin(a) + dy * math.cos(a)
        f = (u / r) ** 2 + (v / (r * 0.45)) ** 2
        teinte = [_couleur(0.55, 0.28, 0.06), _couleur(0.62, 0.42, 0.08), _couleur(0.35, 0.12, 0.04), _couleur(0.25, 0.35, 0.08)][k % 4]
        img = _melange(img, teinte, np.clip((1 - f) * 3, 0, 1) * 0.85)
    return img * (0.8 + 0.4 * fin[..., None])


def dalles(graine=41, base=(0.42, 0.42, 0.44), rangees=5, colonnes=3, humide=0.0):
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    rng = _rng(graine)
    rang = np.floor(yy * rangees).astype(np.int32)
    decal = (rang % 2) * 0.5 / colonnes
    col = np.floor(((xx + decal) % 1.0) * colonnes).astype(np.int32)
    ident = rang * colonnes + col
    teintes = rng.uniform(0.75, 1.2, rangees * colonnes).astype(np.float32)
    fy = (yy * rangees) % 1.0
    fx = (((xx + decal) % 1.0) * colonnes) % 1.0
    joint = np.minimum(np.minimum(fy, 1 - fy) * N / rangees, np.minimum(fx, 1 - fx) * N / colonnes)
    bord = np.clip(joint / 3.0, 0, 1)
    grain = fbm_tuile(N, 24, graine + 2)
    taches = fbm_tuile(N, 5, graine + 3)
    img = _couleur(*base)[None, None, :] * teintes[ident][..., None] * (0.78 + 0.4 * grain[..., None])
    img = img * (0.88 + 0.24 * taches[..., None])
    if humide > 0:
        img = _melange(img, _couleur(0.12, 0.2, 0.22), np.clip((taches - 0.5) * 3, 0, 1) * humide)
    return _melange(_couleur(0.06, 0.06, 0.06)[None, None, :] * np.ones((N, N, 1), np.float32), img, bord)


def sable():
    b = fbm_tuile(N, 10, 51)
    fin = fbm_tuile(N, 96, 52, 3)
    img = _couleur(0.62, 0.50, 0.32)[None, None, :] * (0.75 + 0.35 * b[..., None]) * (0.85 + 0.3 * fin[..., None])
    rng = _rng(53)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for k in range(70):
        cx, cy = rng.random(2) * N
        a = rng.uniform(0, math.pi)
        l = rng.uniform(8, 22)
        dx = np.minimum(np.abs(xx - cx), N - np.abs(xx - cx))
        dy = np.minimum(np.abs(yy - cy), N - np.abs(yy - cy))
        u = dx * math.cos(a) + dy * math.sin(a)
        v = -dx * math.sin(a) + dy * math.cos(a)
        f = np.clip(1 - np.abs(v) / 1.2, 0, 1) * (np.abs(u) < l)
        img = _melange(img, _couleur(0.85, 0.72, 0.35), f * 0.8)
    return img


def damier():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    k = (np.floor(xx * 6) + np.floor(yy * 6)) % 2
    grain = fbm_tuile(N, 32, 61)
    veines = np.abs(np.sin((xx * 9 + yy * 4 + fbm_tuile(N, 6, 62) * 3) * math.pi))
    clair = _couleur(0.75, 0.72, 0.66)
    sombre = _couleur(0.08, 0.08, 0.10)
    img = _melange(clair[None, None, :] * np.ones((N, N, 1), np.float32), sombre, k)
    img = img * (0.85 + 0.25 * grain[..., None]) * (0.92 + 0.08 * veines[..., None])
    fx = (xx * 6) % 1.0
    fy = (yy * 6) % 1.0
    joint = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * N / 6
    return _melange(_couleur(0.45, 0.36, 0.18)[None, None, :] * np.ones((N, N, 1), np.float32), img, np.clip(joint / 1.5, 0, 1))


def tapis():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    img = dalles(71, (0.38, 0.36, 0.34), 4, 2)
    dedans = (xx > 0.16) & (xx < 0.84)
    rouge = _couleur(0.42, 0.03, 0.04) * (0.85 + 0.25 * fbm_tuile(N, 64, 72, 3)[..., None])
    img = np.where(dedans[..., None], rouge, img)
    for bx in (0.19, 0.81):
        bande = np.clip(1 - np.abs(xx - bx) * N / 6, 0, 1)
        img = _melange(img, _couleur(0.85, 0.62, 0.15), bande)
    motif = (np.abs(((xx - 0.5) * 6) % 1.0 - 0.5) + np.abs(((yy) * 6) % 1.0 - 0.5)) < 0.18
    img = np.where((motif & dedans & (np.abs(xx - 0.5) < 0.28))[..., None], _couleur(0.75, 0.52, 0.12), img)
    return img


def mur_pierre():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    rangees = 8
    rng = _rng(81)
    rang = np.floor(yy * rangees).astype(np.int32)
    decal = rng.random(rangees).astype(np.float32)[rang]
    larg = 4
    col = np.floor(((xx + decal) % 1.0) * larg).astype(np.int32)
    ident = rang * larg + col
    teintes = rng.uniform(0.7, 1.2, rangees * larg).astype(np.float32)
    fy = (yy * rangees) % 1.0
    fx = (((xx + decal) % 1.0) * larg) % 1.0
    joint = np.minimum(np.minimum(fy, 1 - fy) * N / rangees, np.minimum(fx, 1 - fx) * N / larg)
    bord = np.clip(joint / 3.5, 0, 1)
    grain = fbm_tuile(N, 20, 82)
    mousse = fbm_tuile(N, 4, 83)
    img = _couleur(0.40, 0.37, 0.32)[None, None, :] * teintes[ident][..., None] * (0.75 + 0.45 * grain[..., None])
    img = img * (0.8 + 0.25 * np.sqrt(bord)[..., None])
    img = _melange(img, _couleur(0.15, 0.2, 0.08), np.clip((mousse - 0.62) * 4, 0, 1) * 0.5)
    return _melange(_couleur(0.13, 0.12, 0.10)[None, None, :] * np.ones((N, N, 1), np.float32), img, bord)


def herbe():
    b = fbm_tuile(N, 6, 91)
    fin = fbm_tuile(N, 128, 92, 3)
    img = _melange(_couleur(0.10, 0.20, 0.04)[None, None, :] * np.ones((N, N, 1), np.float32), _couleur(0.25, 0.33, 0.08), b * 1.4 - 0.2)
    img = _melange(img, _couleur(0.32, 0.27, 0.12), np.clip((b - 0.7) * 4, 0, 1) * 0.6)
    return img * (0.75 + 0.45 * fin[..., None])


def tuiles():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    rangees = 10
    rang = np.floor(yy * rangees)
    decal = (rang % 2) * 0.5 / 8
    fx = (((xx + decal) % 1.0) * 8) % 1.0
    fy = (yy * rangees) % 1.0
    arrondi = np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1))
    teinte = 0.55 + 0.45 * arrondi * (0.5 + 0.5 * fy)
    grain = fbm_tuile(N, 30, 101)
    img = _couleur(0.45, 0.13, 0.07)[None, None, :] * teinte[..., None] * (0.8 + 0.3 * grain[..., None])
    return img


def bois():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    planche = np.floor(xx * 6)
    rng = _rng(111)
    teintes = rng.uniform(0.75, 1.15, 6).astype(np.float32)
    veines = 0.5 + 0.5 * np.sin((yy * 40 + fbm_tuile(N, 8, 112) * 6 + planche * 3.1) * math.pi)
    img = _couleur(0.30, 0.18, 0.09)[None, None, :] * teintes[planche.astype(np.int32)][..., None] * (0.8 + 0.25 * veines[..., None])
    fx = (xx * 6) % 1.0
    joint = np.minimum(fx, 1 - fx) * N / 6
    return img * np.clip(joint / 2.0, 0.35, 1.0)[..., None]


SOLS = [paves, champs, foret, lambda: dalles(42, (0.36, 0.38, 0.40), 5, 3, 0.8), lambda: dalles(43, (0.45, 0.43, 0.40), 4, 2),
        sable, damier, tapis]
