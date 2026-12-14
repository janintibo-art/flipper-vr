import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUT = os.path.join(RACINE, "captures", "logo_brut")
INTERFACE = os.path.join(RACINE, "assets", "interface")
INSTALLATEUR = os.path.join(RACINE, "installateur")


def lueur(img, rayon, force, couleur=None):
    a = np.asarray(img).astype(np.float32) / 255.0
    lum = a[..., :3].max(-1) * a[..., 3]
    masque = np.clip((lum - 0.55) * 2.5, 0, 1)
    src = np.zeros_like(a)
    src[..., :3] = (a[..., :3] if couleur is None else np.array(couleur, np.float32)) * masque[..., None]
    src[..., 3] = masque
    flou = Image.fromarray((src * 255).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(rayon))
    f = np.asarray(flou).astype(np.float32) / 255.0
    out = a.copy()
    alpha_l = f[..., 3] * force
    out[..., :3] = out[..., :3] * out[..., 3:4] + f[..., :3] * force
    out[..., 3] = np.clip(out[..., 3] + alpha_l, 0, 1)
    out[..., :3] = np.clip(out[..., :3] / np.maximum(out[..., 3:4], 1e-4), 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


def rogner(img, marge=30):
    bbox = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    x0, y0, x1, y1 = bbox
    return img.crop((max(0, x0 - marge), max(0, y0 - marge), min(img.width, x1 + marge), min(img.height, y1 + marge)))


def bruit_doux(l, h, cellule, rng):
    petit = rng.random((max(2, h // cellule + 2), max(2, l // cellule + 2)))
    img = Image.fromarray((petit * 255).astype(np.uint8)).resize((l, h), Image.BICUBIC)
    img = img.filter(ImageFilter.GaussianBlur(cellule * 0.35))
    return np.asarray(img).astype(np.float32) / 255


def fbm(l, h, cellule, rng, octaves=5):
    t = np.zeros((h, l), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        t += bruit_doux(l, h, max(4, cellule >> o), rng) * amp
        total += amp
        amp *= 0.5
    t /= total
    return (t - t.min()) / (t.max() - t.min() + 1e-6)


def nebuleuse(l, h, graine=3):
    rng = np.random.default_rng(graine)
    n = fbm(l, h, 384, rng)
    n2 = fbm(l, h, 160, rng)
    yy = np.linspace(0, 1, h)[:, None]
    base = np.zeros((h, l, 3), np.float32)
    base[:] = (0.015, 0.008, 0.045)
    base += np.array((0.40, 0.06, 0.50)) * (np.clip(n - 0.45, 0, 1) * 2.0)[..., None]
    base += np.array((1.0, 0.42, 0.12)) * (np.clip(n * n2 - 0.32, 0, 1) * 2.2)[..., None]
    base += np.array((0.08, 0.02, 0.16)) * (1 - yy)[..., None]
    etoiles = rng.random((h, l)) > 0.9988
    base[etoiles] += rng.random(etoiles.sum())[:, None] * 0.9
    return Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8), "RGB")


def carre_arrondi(taille, rayon):
    m = Image.new("L", (taille, taille), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, taille - 1, taille - 1), rayon, fill=255)
    return m


def main(rendu_jeu):
    os.makedirs(INTERFACE, exist_ok=True)
    os.makedirs(INSTALLATEUR, exist_ok=True)
    logo = rogner(lueur(Image.open(os.path.join(BRUT, "logo.png")).convert("RGBA"), 22, 0.9))
    logo.thumbnail((1600, 800), Image.LANCZOS)
    logo.save(os.path.join(INTERFACE, "logo.png"))
    S = 1024
    fond = nebuleuse(S, S, 11).convert("RGBA")
    rendu = lueur(Image.open(os.path.join(BRUT, "icone.png")).convert("RGBA"), 18, 0.7)
    fond.alpha_composite(rendu.resize((S, S), Image.LANCZOS))
    bord = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(bord).rounded_rectangle((10, 10, S - 11, S - 11), 190, outline=(255, 150, 60, 255), width=14)
    bord = bord.filter(ImageFilter.GaussianBlur(3))
    fond.alpha_composite(bord)
    icone = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icone.paste(fond, (0, 0), carre_arrondi(S, 200))
    icone.save(os.path.join(INTERFACE, "icone_1024.png"))
    icone.resize((256, 256), Image.LANCZOS).save(os.path.join(INTERFACE, "icone_256.png"))
    icone.resize((192, 192), Image.LANCZOS).save(os.path.join(INTERFACE, "icone_192.png"))
    icone.save(os.path.join(INTERFACE, "icone.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    W, H = 1920, 1080
    splash = nebuleuse(W, H, 5).convert("RGBA")
    noir = Image.new("RGBA", (W, H), (0, 0, 0, 150))
    splash.alpha_composite(noir)
    l2 = logo.copy()
    l2.thumbnail((1200, 600), Image.LANCZOS)
    splash.alpha_composite(l2, ((W - l2.width) // 2, (H - l2.height) // 2 - 40))
    splash.convert("RGB").save(os.path.join(INTERFACE, "demarrage.png"))
    jeu = Image.open(rendu_jeu).convert("RGBA")
    for echelle, (lw, lh) in ((100, (164, 314)), (150, (246, 471)), (250, (410, 797))):
        ratio = lh / lw
        cw = int(jeu.height / ratio)
        x0 = (jeu.width - cw) // 2
        img = jeu.crop((x0, 0, x0 + cw, jeu.height)).resize((lw, lh), Image.LANCZOS)
        voile = Image.new("RGBA", (lw, lh))
        grad = np.zeros((lh, lw, 4), np.uint8)
        grad[..., 3] = (np.clip(1.0 - np.linspace(0, 1, lh) / 0.55, 0, 1) * 230).astype(np.uint8)[:, None]
        voile = Image.fromarray(grad, "RGBA")
        img.alpha_composite(voile)
        l3 = logo.copy()
        l3.thumbnail((int(lw * 0.94), int(lh * 0.4)), Image.LANCZOS)
        img.alpha_composite(l3, ((lw - l3.width) // 2, int(lh * 0.03)))
        img.convert("RGB").save(os.path.join(INSTALLATEUR, "assistant_grand_%d.bmp" % echelle))
    for echelle, cote in ((100, 55), (150, 83), (250, 138)):
        img = Image.new("RGBA", (cote, cote), (255, 255, 255, 255))
        img.alpha_composite(icone.resize((cote, cote), Image.LANCZOS))
        img.convert("RGB").save(os.path.join(INSTALLATEUR, "assistant_petit_%d.bmp" % echelle))
    print("Images pretes dans", INTERFACE, "et", INSTALLATEUR)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "captures", "2_joueur.png"))
