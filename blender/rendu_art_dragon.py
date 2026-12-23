"""Illustrations de L'Antre du Dragon : rendus 3D des sculptures, composés sur des fonds peints.
Produit blender/sculptures/art_*.jpg (fronton, flanc, atlas des plastiques). Usage : python3 blender/rendu_art_dragon.py [heros porte gelee tresor] puis compose"""
import bpy
import math
import os
import sys
import numpy as np
from mathutils import Vector
from PIL import Image

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DOSSIER)
import generer_flipper as gf
import decor_dragon as dd
import sculpter_dragon as sd
import peinture_dragon as pd

TMP = os.path.join(gf.RACINE, "captures", "art_dragon")


def scene(cam, cible, focale, larg, haut, lampes, ech=40):
    sc = bpy.context.scene
    c = bpy.data.cameras.new("c")
    c.lens, c.clip_start = focale, 0.005
    o = bpy.data.objects.new("c", c)
    sc.collection.objects.link(o)
    o.location = cam
    o.rotation_euler = (Vector(cible) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    for p, e, coul, t in lampes:
        l = bpy.data.lights.new("l", "AREA")
        l.energy, l.color, l.size = e, coul, t
        lo = bpy.data.objects.new("l", l)
        sc.collection.objects.link(lo)
        lo.location = p
        lo.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.02, 0.03, 1)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = ech
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 12
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = larg, haut
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"
    sc.render.image_settings.color_mode = "RGBA"
    bpy.context.view_layer.update()


def rendre(nom, repere=None):
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(TMP, nom + ".png")
    bpy.ops.render.render(write_still=True)
    if repere is not None:
        from bpy_extras.object_utils import world_to_camera_view
        p = world_to_camera_view(sc, sc.camera, repere)
        open(os.path.join(TMP, nom + ".txt"), "w").write("%f %f" % (p.x, 1 - p.y))


def neuf():
    gf.remise_a_zero()
    gf.MATS.clear()
    dd.oublier()
    os.makedirs(TMP, exist_ok=True)
    open(os.path.join(TMP, ".gdignore"), "w").close()
    return dd.materiaux()


def heros():
    D = neuf()
    g, t, m = dd.dragon("D", None, (0, 0, 0), math.pi, D, ouverture=math.radians(17))
    m.rotation_euler = (math.radians(-14), 0, 0)
    dd.aile("AG", None, (-0.03, 0.11, 0.03), -1, D, 0.20, (0.1, 0, -0.25))
    dd.aile("AD", None, (0.03, 0.11, 0.03), 1, D, 0.20, (0.1, 0, 0.25))
    bouche = Vector((0, -0.105, 0.012))
    scene((0.25, -0.43, 0.055), (0.02, 0.02, 0.085), 34, 1400, 1150,
          [((0.25, -0.30, 0.42), 5, (1.0, 0.86, 0.72), 0.12), ((0.12, -0.30, -0.10), 4, (1.0, 0.34, 0.06), 0.1), ((-0.35, 0.30, 0.30), 9, (0.45, 0.55, 1.0), 0.2), ((0.35, 0.35, 0.25), 6, (1.0, 0.35, 0.15), 0.2)], 26)
    rendre("heros", bouche)


def porte():
    D = neuf()
    dd.sculpture("porte", "PORTE", None)
    for s in (-1, 1):
        dd.torche("T%d" % s, (s * 0.024, -0.010, 0.030), D, None, graine=s + 3)
    scene((0.09, -0.30, 0.03), (0, 0, 0.05), 50, 900, 900,
          [((-0.25, -0.30, 0.35), 3.2, (0.6, 0.7, 1.0), 0.1), ((0.05, -0.12, 0.05), 0.5, (1.0, 0.45, 0.12), 0.05), ((0.3, 0.2, 0.3), 3, (1.0, 0.45, 0.2), 0.1)])
    rendre("porte")


def gelee():
    D = neuf()
    dd.gelee("GEL", (0, 0, 0), (0.105, 0.080, 0.075), [(0.022, 0.017, 0.012)], D, None)
    scene((0.08, -0.26, 0.10), (0, 0, 0.035), 50, 900, 900,
          [((-0.2, -0.25, 0.35), 3, (0.9, 0.95, 1.0), 0.1), ((0.0, 0.18, 0.02), 3, (0.2, 0.55, 1.0), 0.12), ((0.3, 0.1, 0.3), 3, (0.5, 0.7, 1.0), 0.1)], 48)
    rendre("gelee")


def tresor():
    D = neuf()
    dd.pieces("TAS", (0, 0, 0), 0.085, 1300, D, None, hauteur=0.028, r=0.0062)
    dd.coffre("COF", (-0.012, 0.012, 0.024), 0.35, 0.062, D, None)
    dd.de20("DE", (0.046, -0.030, 0.034), 0.019, D, None)
    dd.epee("EP", (0.036, 0.024, 0.10), (math.pi - 0.25, 0.22, 0.6), 0.12, D, None)
    dd.fiole("FI", (-0.052, -0.040, 0.012), 0.010, "potion_v", D, None)
    scene((0.05, -0.27, 0.15), (0, 0, 0.034), 50, 900, 900,
          [((-0.25, -0.25, 0.35), 5, (1.0, 0.85, 0.65), 0.08), ((0.3, -0.1, 0.2), 3, (1.0, 0.5, 0.2), 0.1), ((0, 0.3, 0.2), 4, (0.5, 0.6, 1.0), 0.15)])
    rendre("tresor")


def lire(nom):
    im = Image.open(os.path.join(TMP, nom + ".png")).convert("RGBA")
    t = os.path.join(TMP, nom + ".txt")
    return im, (tuple(float(v) for v in open(t).read().split()) if os.path.exists(t) else None)


def sauver(nom, img):
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(sd.SORTIE, "art_%s.jpg" % nom), quality=93)


def cracher(img, a, b, r0, r1, graine):
    c, m = pd.jet(*img.shape[:2], a, b, r0, r1, graine, 1.35)
    halo = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((m.shape[1] // 8, m.shape[0] // 8)).filter(pd.ImageFilter.GaussianBlur(r1 / 10)).resize((m.shape[1], m.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
    img = img + halo[..., None] * np.array((0.55, 0.14, 0.02), np.float32)
    return pd.melange(img, c, m)


def colline(img, cx, y, larg, haut, graine):
    """Éperon rocheux qui porte le donjon."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = pd.bruit(H, W, 60, graine, 5)
    d = np.abs(xx - cx) / (larg * (0.5 + 0.9 * np.clip((yy - y) / haut, 0, 1)) + (n - 0.5) * larg * 0.5)
    m = np.clip((1 - d) * 30, 0, 1) * np.clip((yy - y) / 3, 0, 1)
    c = np.array((0.16, 0.075, 0.06), np.float32) * (0.35 + 1.3 * n)[..., None] * np.clip(1.25 - (yy - y) / haut, 0.25, 1.2)[..., None]
    return pd.melange(img, c, m)


def lune(img, cx, cy, r):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - cx, yy - cy)
    n = pd.bruit(H, W, r * 0.6, 77, 5)
    img = img + np.exp(-np.clip(d - r, 0, None) / (r * 0.55))[..., None] * np.array((0.42, 0.10, 0.03), np.float32)
    return pd.melange(img, np.array((0.95, 0.50, 0.24), np.float32) * (0.50 + 0.55 * n)[..., None], np.clip(r - d, 0, 1.5) / 1.5)


def composer():
    her, b = lire("heros")
    her, b = her.transpose(Image.FLIP_LEFT_RIGHT), (1 - b[0], b[1])
    por, _ = lire("porte")
    gel, _ = lire("gelee")
    tre, _ = lire("tresor")
    # fronton : le dragon domine le donjon et crache son feu sur le héros
    H, W = 1024, 1092
    img = pd.ciel(H, W, 5, 0.86)
    img = lune(img, W * 0.40, H * 0.30, H * 0.235)
    img = pd.monts(img, 0.80, 0.28, (0.075, 0.035, 0.055), 21, (0.42, 0.20, 0.16))
    img = pd.monts(img, 0.92, 0.18, (0.035, 0.018, 0.026), 33)
    img = colline(img, W * 0.835, H * 0.565, W * 0.105, H * 0.42, 6)
    img = pd.coller(img, por, W * 0.68, H * 0.345, 0.37)
    e, x0, y0 = 1.42, -W * 0.645, -H * 0.535
    img = pd.coller(img, her, x0, y0, e)
    a = (x0 + (b[0] - 0.05) * her.width * e, y0 + (b[1] + 0.045) * her.height * e)
    img = cracher(img, a, (W * 1.02, H * 0.80), 16, 120, 8)
    img = pd.coller(img, tre, W * 0.60, H * 0.68, 0.44)
    pd.braises(img, 130, 4)
    img[:int(H * 0.36)] *= np.linspace(0.42, 1.0, int(H * 0.36))[:, None, None]
    sauver("fronton", pd.cadre(img, 9))
    # flanc de caisse
    H, W = 768, 2048
    img = pd.ciel(H, W, 15, 0.95)
    img = pd.monts(img, 0.86, 0.45, (0.075, 0.035, 0.055), 41, (0.42, 0.20, 0.16))
    img = pd.monts(img, 1.0, 0.28, (0.03, 0.016, 0.024), 43)
    img = lune(img, W * 0.42, H * 0.36, H * 0.26)
    img = colline(img, W * 0.815, H * 0.725, W * 0.085, H * 0.35, 16)
    img = pd.coller(img, por, W * 0.645, H * 0.07, 0.78)
    e, x0, y0 = 0.92, W * 0.02, -H * 0.22
    img = pd.coller(img, her, x0, y0, e)
    a = (x0 + b[0] * her.width * e, y0 + b[1] * her.height * e)
    img = cracher(img, a, (W * 0.82, H * 0.80), 14, 125, 18)
    pd.braises(img, 200, 14)
    sauver("flanc", pd.cadre(img, 10, marge=0.006))
    # atlas 2x2 des plastiques
    S = 512
    atlas = np.zeros((2 * S, 2 * S, 3), np.float32)
    for k, (cal, e, dx, dy, fond) in enumerate(((her, 1.0, -1.05, -1.08, 7), (por, 0.95, -0.33, -0.36, 9), (gel, 0.85, -0.25, -0.24, 11), (tre, 0.70, -0.11, -0.16, 13))):
        c = pd.ciel(S, S, fond, 1.0)
        if k == 2:
            c = c[..., ::-1] * np.array((0.5, 0.9, 1.0), np.float32)
        if k == 0:
            pd.lueur(c, S * 0.6, S * 0.9, S * 0.9, (1.0, 0.3, 0.05), 0.7)
        c = pd.coller(c, cal, S * dx, S * dy, e)
        pd.braises(c, 26, fond)
        atlas[(k // 2) * S:(k // 2 + 1) * S, (k % 2) * S:(k % 2 + 1) * S] = c
    sauver("atlas", atlas)


if __name__ == "__main__":
    noms = sys.argv[1:] or ["heros", "porte", "gelee", "tresor", "composer"]
    for n in noms:
        globals()[n]()
