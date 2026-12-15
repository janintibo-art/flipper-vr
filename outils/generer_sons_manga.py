import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
import generer_sons_cyber as gsc
from generer_sons import (SR, RNG, t_, env, decroit, sinus, scie, carre, bruit, filtre, mixer, place, echo, reverb,
                          solenoide, hz, ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "manga")
GAMME = [0, 1, 5, 7, 8]


def note_gamme(degre, base=62):
    o, k = divmod(degre, len(GAMME))
    return base + 12 * o + GAMME[k]


def taiko(force=1.0, grave=1.0):
    d = 0.6
    n = int(d * SR)
    f = (60 + 70 * decroit(n, 0.03)) * grave
    corps = np.sin(2 * np.pi * np.cumsum(f) / SR) * decroit(n, 0.22)
    peau = filtre(bruit(d), bas=1800, haut=120) * decroit(n, 0.03) * 0.5
    return (corps + peau) * force


def kakko(force=1.0):
    d = 0.12
    n = int(d * SR)
    return (sinus(820, d) * 0.6 + filtre(bruit(d), bas=6000, haut=1500) * 0.5) * decroit(n, 0.018) * force


def koto(f, duree=1.2, eclat=1.0):
    n = int(duree * SR)
    t = t_(duree)
    o = np.zeros(n)
    for k in range(1, 9):
        o += np.sin(2 * np.pi * f * k * (1 + 0.0007 * k * k) * t) * (eclat ** (k - 1)) / k * np.exp(-t * (2.2 + k * 1.1))
    attaque = filtre(bruit(0.01), haut=2000) * 0.3
    o[:len(attaque)] += attaque
    return o * env(n, 0.002, 0.0, 1.0, 0.02, duree - 0.022)


def shamisen(f, duree=0.5):
    n = int(duree * SR)
    o = koto(f, duree, 1.15) + filtre(scie(f, duree), bas=3500) * decroit(n, 0.05) * 0.4
    return o


def flute(f, duree, a=0.08):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.4, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    o = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)
    souffle = filtre(bruit(duree), bas=4000, haut=1200) * 0.12
    return (o + souffle) * env(n, a, 0.05, 0.85, 0.12, max(0.0, duree - a - 0.17))


def gong(force=1.0, d=3.0):
    n = int(d * SR)
    t = t_(d)
    o = np.zeros(n)
    for f, a, tau in ((92, 1.0, 1.4), (151, 0.6, 1.0), (233, 0.45, 0.8), (318, 0.3, 0.6), (447, 0.2, 0.4), (611, 0.12, 0.3)):
        o += np.sin(2 * np.pi * f * t * (1 + 0.01 * np.exp(-t * 3))) * a * np.exp(-t / tau)
    o += filtre(bruit(d), bas=3000, haut=300) * np.exp(-t / 0.15) * 0.3
    return o * force * np.clip(t / 0.01, 0, 1)


def sabre(d=0.9):
    n = int(d * SR)
    t = t_(d)
    o = np.zeros(n)
    for f, a in ((2950, 1.0), (4410, 0.7), (6230, 0.5), (8120, 0.3)):
        o += np.sin(2 * np.pi * f * t) * a * np.exp(-t / 0.35)
    glisse = filtre(gsc.balayage(0.25, 1500, 7000, "sin"), bas=9000) * decroit(int(0.25 * SR), 0.1) * 0.4
    sortie = np.zeros(n)
    sortie[:len(glisse)] += glisse
    return sortie + o * 0.3 * np.clip((t - 0.05) / 0.01, 0, 1)


def souffle(d=0.6, f0=300, f1=3000):
    n = int(d * SR)
    b = bruit(d)
    morceaux = []
    pas = int(0.02 * SR)
    fs = np.geomspace(f0, f1, n // pas + 1)
    for k in range(0, n, pas):
        morceaux.append(filtre(b[k:k + pas], bas=fs[k // pas] * 1.5, haut=fs[k // pas] * 0.5))
    o = np.concatenate(morceaux)[:n]
    return o * env(n, d * 0.4, 0.05, 0.6, d * 0.4, max(0.0, d * 0.15))


def gamme_koto(degres, pas, base=62, duree=1.0):
    buf = np.zeros(int((len(degres) * pas + duree + 0.1) * SR))
    for i, dg in enumerate(degres):
        place(buf, koto(hz(note_gamme(dg, base)), duree), i * pas)
    return buf


def sons():
    ecrire("bumper", mixer(taiko(0.9, 1.4), solenoide(0.35, 80, 0.6, (1300, 2200)) * 0.6, kakko(0.4)))
    ecrire("tombante", mixer(solenoide(0.22, 90, 0.6), kakko(0.9)), 0.85)
    ecrire("tombantes", reverb(mixer(sabre(0.9), np.concatenate([np.zeros(int(0.25 * SR)), gong(0.6, 1.6)])), 0.9, 0.25))
    ecrire("kickback", mixer(solenoide(0.4, 60, 1.3, (900, 1700)), taiko(0.8, 1.2), souffle(0.3, 400, 3000) * 0.5))
    ecrire("cibles", reverb(gamme_koto([5, 6, 7, 8, 10], 0.06), 0.8, 0.25), 0.7)
    ecrire("rampe", reverb(mixer(souffle(0.45, 300, 4000) * 0.6, gamme_koto([0, 2, 4, 5], 0.07, 74, 0.7)), 0.8, 0.25), 0.7)
    ecrire("lock", reverb(mixer(taiko(1.0), np.concatenate([np.zeros(int(0.25 * SR)), taiko(0.8, 1.1)]),
                                 np.concatenate([np.zeros(int(0.5 * SR)), gong(0.5, 1.5)])), 0.9, 0.25))
    ecrire("jackpot", reverb(mixer(gong(0.9, 2.2), gamme_koto([5, 7, 9, 10, 12, 15], 0.05, 62, 1.2) * 0.8,
                                   gsc.accord([62, 67, 70, 74], 1.6, a=0.01, r=0.7) * 0.35), 1.2, 0.3))
    ecrire("super_jackpot", reverb(mixer(gong(1.0, 3.0), np.concatenate([np.zeros(int(0.3 * SR)), gong(0.7, 2.5)]),
                                         gamme_koto([0, 2, 4, 5, 7, 9, 10, 12, 14, 15], 0.045, 62, 1.2) * 0.7,
                                         gsc.accord([62, 67, 70, 74, 79], 2.4, a=0.01, r=1.0) * 0.4), 1.5, 0.35))
    roulement = np.zeros(int(3.6 * SR))
    for k in range(22):
        place(roulement, taiko(0.35 + k * 0.03), k * 0.075 * (1 - k * 0.018))
    combat = mixer(roulement, np.concatenate([np.zeros(int(1.6 * SR)), gong(1.0, 2.0)]),
                   np.concatenate([np.zeros(int(1.6 * SR)), gsc.accord([50, 57, 62, 65, 69], 1.9, a=0.01, r=0.9) * 0.7]),
                   np.concatenate([np.zeros(int(1.5 * SR)), sabre(1.0) * 0.6]))
    ecrire("surcharge", reverb(combat, 1.4, 0.3))
    hissatsu = mixer(souffle(1.2, 200, 6000) * 0.6, np.concatenate([np.zeros(int(1.0 * SR)), sabre(1.2)]),
                     np.concatenate([np.zeros(int(1.1 * SR)), taiko(1.2), gamme_koto([7, 9, 10, 12, 14, 15, 17], 0.05, 62, 1.0) * 0.6]))
    ecrire("overdrive", reverb(hissatsu, 1.2, 0.3))
    secoue = np.zeros(int(1.4 * SR))
    for k in range(12):
        place(secoue, kakko(RNG.uniform(0.3, 0.7)) * 0.7, k * 0.07 + RNG.uniform(0, 0.02))
    ecrire("hack", reverb(mixer(secoue, np.concatenate([np.zeros(int(0.9 * SR)), gs.cloche([1320, 1980, 2640], 1.0, 0.4) * 0.6])), 0.8, 0.25), 0.85)
    d = 1.6
    n = int(d * SR)
    t = t_(d)
    hum = (sinus(73, d) + sinus(146.5, d) * 0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * (3 + 9 * t / d) * t))
    ecrire("noyau", reverb(mixer(filtre(hum, bas=900) * env(n, 0.05, 0.2, 0.8, 0.5, 0.85), souffle(d, 200, 2500) * 0.5), 0.9, 0.3), 0.8)
    ecrire("boucle", reverb(mixer(souffle(0.7, 500, 5000) * 0.7, gamme_koto([5, 7, 10, 12], 0.06, 74, 0.8) * 0.6), 0.7, 0.25))
    ecrire("reinjection", reverb(mixer(flute(hz(74), 0.5) * 0.5, np.concatenate([np.zeros(int(0.45 * SR)), solenoide(0.3, 70, 1.0)])), 0.6, 0.2))
    ecrire("extra_ball", reverb(mixer(gong(0.6, 1.8), gamme_koto([0, 2, 4, 5, 7, 9, 10], 0.07, 74, 1.0)), 1.0, 0.25))
    ecrire("ball_save", reverb(gamme_koto([10, 7, 10, 12], 0.09, 62, 0.6), 0.6, 0.2), 0.6)
    ecrire("combo", mixer(kakko(1.0), koto(hz(note_gamme(12)), 0.5) * 0.8, taiko(0.5, 1.6)), 0.7)
    demarrage = mixer(np.concatenate([taiko(1.0), np.zeros(int(0.1 * SR)), taiko(1.0), np.zeros(int(0.05 * SR)), taiko(1.1)]),
                      np.concatenate([np.zeros(int(1.0 * SR)), gong(0.8, 2.0)]),
                      np.concatenate([np.zeros(int(1.0 * SR)), flute(hz(74), 1.4) * 0.5]))
    ecrire("demarrage", reverb(demarrage, 1.2, 0.3))
    go = np.zeros(int(3.6 * SR))
    for k, dg in enumerate((10, 8, 7, 5, 3)):
        place(go, flute(hz(note_gamme(dg)), 0.6 if k < 4 else 1.6) * 0.6, k * 0.36)
    place(go, gong(0.7, 2.0), 1.44)
    ecrire("game_over", reverb(go, 1.4, 0.35))
    chute = mixer(souffle(1.0, 3000, 200) * 0.6, np.concatenate([np.zeros(int(0.7 * SR)), koto(hz(50), 1.2) * 0.8, ]))
    ecrire("bille_perdue", reverb(mixer(chute, np.concatenate([np.zeros(int(0.7 * SR)), taiko(0.8, 0.8)])), 0.9, 0.25))


def musique():
    bpm = 132
    temps_ = 60 / bpm
    croche = temps_ / 2
    double = temps_ / 4
    mesure = 4 * temps_
    grille = [(50, [50, 57, 62]), (46, [46, 53, 58]), (48, [48, 55, 60]), (45, [45, 52, 57]),
              (50, [50, 57, 62]), (46, [46, 53, 58]), (43, [43, 50, 55]), (45, [45, 52, 57])]
    duree = mesure * len(grille)
    n = int(duree * SR)
    buf = np.zeros(n + int(2 * SR))
    for i, (b, notes) in enumerate(grille):
        t0 = i * mesure
        place(buf, gsc.accord([m + 12 for m in notes], mesure, a=0.12, r=0.3, coupure=1800) * 0.14, t0)
        for k in range(8):
            place(buf, gsc.basse(hz(b - 12 + (7 if k in (3, 7) else 0)), croche * 0.85) * 0.45, t0 + k * croche)
        for k in range(16):
            dg = [0, 2, 3, 4, 3, 2, 4, 5][k % 8] + (0 if i % 2 == 0 else 1)
            place(buf, shamisen(hz(note_gamme(dg, notes[0] + 12)), double * 2.2) * 0.12, t0 + k * double)
        for k in range(4):
            place(buf, taiko(0.95 if k % 2 == 0 else 0.6), t0 + k * temps_)
            if k % 2 == 1:
                place(buf, gsc.caisse(0.5), t0 + k * temps_)
            for j in range(2):
                place(buf, kakko(0.25 if j else 0.15), t0 + k * temps_ + j * croche)
        if i % 4 == 3:
            for k in range(4):
                place(buf, taiko(0.5 + k * 0.12, 1.3), t0 + 3 * temps_ + k * double)
    melodie = [(10, 3), (9, 1), (7, 2), (5, 2), (7, 3), (9, 1), (10, 4), (12, 3), (10, 1), (9, 2), (7, 2), (5, 2), (7, 2), (9, 4),
               (10, 3), (9, 1), (7, 2), (5, 2), (4, 3), (5, 1), (7, 4), (8, 2), (9, 2), (10, 2), (12, 2), (14, 6), (None, 2)]
    t = 0.0
    for dg, dd in melodie:
        if dg is not None and t < duree:
            place(buf, flute(hz(note_gamme(dg, 62)), dd * croche * 0.95) * 0.16, t)
        t += dd * croche
    queue = int(2 * SR)
    wet = reverb(buf[:n + queue], 1.2, 0.2)
    out = wet[:n].copy()
    out[:queue] += wet[n:n + queue]
    ecrire_boucle("musique", out, 0.72)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    musique()
    total = 0
    for f in sorted(os.listdir(gs.SORTIE)):
        total += os.path.getsize(os.path.join(gs.SORTIE, f))
        print(f, os.path.getsize(os.path.join(gs.SORTIE, f)))
    print("total", total)
