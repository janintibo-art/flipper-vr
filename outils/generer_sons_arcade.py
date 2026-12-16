import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
from generer_sons import (SR, RNG, t_, env, decroit, sinus, carre, bruit, filtre, mixer, place, echo, reverb,
                          solenoide, hz, ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "arcade")
GAMME = [0, 2, 4, 7, 9]


def note_gamme(degre, base=60):
    o, k = divmod(degre, len(GAMME))
    return base + 12 * o + GAMME[k]


def puce(f, duree, rapport=0.25, a=0.002, s=0.7, r=0.03, vib=0.0):
    n = int(duree * SR)
    t = t_(duree)
    fr = f * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.08) / 0.1, 0, 1))
    ph = np.cumsum(fr) / SR
    o = np.where(np.mod(ph, 1.0) < rapport, 1.0, -1.0)
    return o * env(n, a, 0.04, s, r, max(0.0, duree - a - 0.04 - r)) * 0.5


def triangle(f, duree, s=0.9):
    n = int(duree * SR)
    ph = np.mod(np.cumsum(np.full(n, f)) / SR, 1.0)
    o = np.round((4 * np.abs(ph - 0.5) - 1) * 8) / 8
    return o * env(n, 0.002, 0.03, s, 0.02, max(0.0, duree - 0.052)) * 0.6


def glisse(f0, f1, duree, rapport=0.5):
    n = int(duree * SR)
    f = np.geomspace(f0, f1, n)
    o = np.where(np.mod(np.cumsum(f) / SR, 1.0) < rapport, 1.0, -1.0)
    return o * decroit(n, duree * 0.6) * 0.5


def bruit_8bit(duree, pas=8, tau=0.05):
    n = int(duree * SR)
    b = np.repeat(RNG.choice([-1.0, 1.0], n // pas + 1), pas)[:n]
    return b * decroit(n, tau) * 0.5


def piece(force=1.0):
    a = puce(hz(83), 0.06, 0.5, s=0.9, r=0.005)
    b = puce(hz(88), 0.3, 0.5, s=0.8, r=0.15)
    return np.concatenate([a, b]) * force


def arpege(degres, pas, duree, base=60, rapport=0.25):
    buf = np.zeros(int((len(degres) * pas + duree + 0.05) * SR))
    for i, dg in enumerate(degres):
        place(buf, puce(hz(note_gamme(dg, base)), duree, rapport), i * pas)
    return buf


def caisse(force=1.0):
    return mixer(glisse(180, 45, 0.18, 0.5) * 1.2, bruit_8bit(0.08, 4, 0.02) * 0.5) * force


def sons():
    ecrire("bumper", mixer(piece(0.7), solenoide(0.3, 80, 0.6, (1300, 2200)) * 0.5), 0.85)
    ecrire("tombante", mixer(solenoide(0.22, 90, 0.6), bruit_8bit(0.15, 6, 0.04)), 0.85)
    ecrire("tombantes", reverb(mixer(arpege([7, 6, 5, 4, 3, 2, 1, 0], 0.05, 0.1, 60, 0.5), bruit_8bit(0.6, 12, 0.25)), 0.5, 0.15))
    ecrire("kickback", mixer(solenoide(0.4, 60, 1.3, (900, 1700)), glisse(120, 900, 0.25, 0.25)))
    ecrire("cibles", arpege([5, 7, 10], 0.05, 0.12, 60, 0.125), 0.7)
    ecrire("rampe", reverb(mixer(glisse(200, 1600, 0.45, 0.25), arpege([0, 2, 4, 5], 0.07, 0.1, 72)), 0.5, 0.15), 0.7)
    ecrire("lock", mixer(caisse(1.0), np.concatenate([np.zeros(int(0.2 * SR)), arpege([0, 3, 5], 0.08, 0.15, 48, 0.5)])))
    ecrire("jackpot", reverb(mixer(arpege([5, 7, 9, 10, 12, 15], 0.06, 0.18, 60, 0.25),
                                   np.concatenate([np.zeros(int(0.36 * SR)), puce(hz(84), 0.8, 0.5, vib=0.01) * 0.8])), 0.7, 0.2))
    sj = np.zeros(int(2.6 * SR))
    for k in range(3):
        place(sj, arpege([0, 2, 4, 5, 7, 9, 10], 0.04, 0.1, 60 + 12 * (k % 2), 0.25), k * 0.32)
    place(sj, puce(hz(84), 1.4, 0.5, vib=0.012), 1.0)
    place(sj, puce(hz(79), 1.4, 0.25, vib=0.012) * 0.6, 1.0)
    for k in range(6):
        place(sj, caisse(0.6), 1.0 + k * 0.2)
    ecrire("super_jackpot", reverb(sj, 0.9, 0.2))
    boss = np.zeros(int(3.6 * SR))
    for k in range(12):
        place(boss, puce(hz(36 + (k % 2) * 1), 0.14, 0.5, s=0.9), k * 0.15)
    for k in range(8):
        place(boss, caisse(0.5 + k * 0.06), k * 0.2)
    place(boss, glisse(80, 1200, 0.6, 0.5), 1.6)
    place(boss, arpege([0, 3, 5, 8, 10], 0.07, 0.4, 48, 0.5) * 0.8, 2.2)
    ecrire("surcharge", reverb(boss, 0.8, 0.2))
    turbo = mixer(glisse(100, 2400, 1.0, 0.125), np.concatenate([np.zeros(int(0.9 * SR)), arpege([7, 9, 10, 12, 14, 15, 17], 0.05, 0.14, 60, 0.25)]))
    ecrire("overdrive", reverb(turbo, 0.6, 0.2))
    ecrire("hack", reverb(mixer(np.concatenate([glisse(300, 1200, 0.5, 0.5), arpege([0, 4, 7, 9, 12], 0.06, 0.12, 72, 0.5)])), 0.5, 0.15), 0.85)
    d = 1.6
    t = t_(d)
    tremolo = np.where(np.mod(t * (6 + 10 * t / d), 1.0) < 0.5, 1.0, 0.4)
    ecrire("noyau", reverb(mixer(glisse(110, 660, d, 0.25) * tremolo, triangle(55, d) * 0.6), 0.6, 0.2), 0.8)
    ecrire("boucle", reverb(mixer(glisse(400, 1600, 0.35, 0.25), np.concatenate([np.zeros(int(0.3 * SR)), arpege([5, 7, 10, 12], 0.05, 0.1, 72)])), 0.5, 0.15))
    ecrire("reinjection", mixer(glisse(900, 200, 0.4, 0.5) * 0.6, np.concatenate([np.zeros(int(0.4 * SR)), glisse(200, 1200, 0.3, 0.25)])))
    ecrire("extra_ball", reverb(mixer(arpege([0, 2, 4, 5, 7, 9, 10], 0.07, 0.12, 72, 0.5),
                                      np.concatenate([np.zeros(int(0.5 * SR)), puce(hz(96), 0.6, 0.5, vib=0.01) * 0.7])), 0.6, 0.2))
    ecrire("ball_save", arpege([10, 7, 10, 12], 0.08, 0.12, 60, 0.5), 0.6)
    ecrire("combo", mixer(piece(0.6), caisse(0.5)), 0.7)
    dem = np.zeros(int(2.6 * SR))
    for k, (dg, dd) in enumerate([(0, 0.12), (2, 0.12), (4, 0.12), (7, 0.36), (4, 0.12), (7, 0.9)]):
        place(dem, puce(hz(note_gamme(dg, 72)), dd, 0.5), sum(x[1] for x in [(0, 0.12), (2, 0.12), (4, 0.12), (7, 0.36), (4, 0.12)][:k]))
        place(dem, triangle(hz(note_gamme(dg, 48)), dd), sum(x[1] for x in [(0, 0.12), (2, 0.12), (4, 0.12), (7, 0.36), (4, 0.12)][:k]))
    ecrire("demarrage", reverb(dem, 0.6, 0.2))
    go = np.zeros(int(3.0 * SR))
    for k, dg in enumerate((7, 6, 5, 4, 3, 2)):
        place(go, puce(hz(note_gamme(dg, 60)), 0.3 if k < 5 else 1.2, 0.5, vib=0.006 if k == 5 else 0.0), k * 0.3)
        place(go, triangle(hz(note_gamme(dg, 36)), 0.3 if k < 5 else 1.2), k * 0.3)
    ecrire("game_over", reverb(go, 0.8, 0.2))
    ecrire("bille_perdue", mixer(glisse(800, 60, 1.0, 0.5), np.concatenate([np.zeros(int(0.8 * SR)), bruit_8bit(0.5, 16, 0.2)])))


def musique():
    bpm = 132
    noire = 60 / bpm
    croche = noire / 2
    double = noire / 4
    mesure = 4 * noire
    grille = [(48, [0, 2, 4]), (45, [5, 7, 9]), (41, [3, 5, 8]), (43, [4, 6, 9]),
              (48, [0, 2, 4]), (45, [5, 7, 9]), (41, [3, 5, 8]), (43, [4, 6, 9])]
    duree = mesure * len(grille)
    n = int(duree * SR)
    buf = np.zeros(n + int(1 * SR))
    for i, (b, degres) in enumerate(grille):
        t0 = i * mesure
        for k in range(16):
            dg = degres[k % 3] + (5 if k % 6 >= 3 else 0)
            place(buf, puce(hz(note_gamme(dg, 60)), double * 0.9, 0.125, s=0.5) * 0.11, t0 + k * double)
        for k in range(8):
            place(buf, triangle(hz(b - 12 + (12 if k % 2 else 0)), croche * 0.9) * 0.45, t0 + k * croche)
        for k in range(4):
            if k % 2 == 0:
                place(buf, glisse(160, 45, 0.12, 0.5) * 0.5, t0 + k * noire)
            else:
                place(buf, bruit_8bit(0.12, 3, 0.04) * 0.5, t0 + k * noire)
            place(buf, bruit_8bit(0.04, 1, 0.01) * 0.25, t0 + k * noire + croche)
    melodie = [(4, 2), (5, 1), (7, 1), (9, 2), (7, 2), (5, 2), (4, 2), (2, 4),
               (4, 2), (5, 1), (7, 1), (9, 2), (11, 2), (10, 4), (None, 4),
               (10, 2), (9, 1), (7, 1), (5, 2), (4, 2), (3, 2), (4, 2), (5, 4),
               (7, 2), (5, 1), (4, 1), (2, 2), (1, 2), (0, 6), (None, 2)]
    t = 0.0
    for dg, dd in melodie:
        if dg is not None and t < duree:
            place(buf, puce(hz(note_gamme(dg, 72)), dd * croche * 0.92, 0.5, vib=0.008 if dd >= 2 else 0.0) * 0.16, t)
        t += dd * croche
    out = echo(buf[:n], retard=croche * 3, gain=0.2, n=2)[:n]
    ecrire_boucle("musique", out, 0.7)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    musique()
    total = 0
    for f in sorted(os.listdir(gs.SORTIE)):
        total += os.path.getsize(os.path.join(gs.SORTIE, f))
        print(f, os.path.getsize(os.path.join(gs.SORTIE, f)))
    print("total", total)
