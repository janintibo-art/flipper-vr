import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
import generer_sons_cyber as gsc
import generer_sons_manga as gsm
from generer_sons import (SR, RNG, t_, env, decroit, sinus, scie, carre, bruit, filtre, mixer, place, echo, reverb,
                          solenoide, hz, ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "inca")
GAMME = [0, 3, 5, 7, 10]


def note_gamme(degre, base=57):
    o, k = divmod(degre, len(GAMME))
    return base + 12 * o + GAMME[k]


def bombo(force=1.0, grave=1.0):
    d = 0.8
    n = int(d * SR)
    f = (48 + 55 * decroit(n, 0.04)) * grave
    corps = np.sin(2 * np.pi * np.cumsum(f) / SR) * decroit(n, 0.3)
    cuir = filtre(bruit(d), bas=1200, haut=80) * decroit(n, 0.05) * 0.55
    bord = filtre(bruit(0.05), bas=5000, haut=1500) * 0.3
    o = corps + cuir
    o[:len(bord)] += bord
    return o * force


def chajchas(force=1.0, d=0.35):
    n = int(d * SR)
    o = np.zeros(n)
    for k in range(14):
        p = int(RNG.uniform(0, d * 0.55) * SR)
        m = int(0.012 * SR)
        clic = filtre(bruit(0.012), bas=7000, haut=2200) * decroit(m, 0.004)
        o[p:p + m] += clic[:max(0, min(m, n - p))] * RNG.uniform(0.4, 1.0)
    return o * force


def quena(f, duree, a=0.06, souffle=0.22):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.15) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    o = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    vent = filtre(bruit(duree), bas=f * 3.5, haut=f * 0.8) * souffle
    return (o + vent) * env(n, a, 0.05, 0.85, 0.1, max(0.0, duree - a - 0.15))


def siku(f, duree):
    n = int(duree * SR)
    t = t_(duree)
    o = np.sin(2 * np.pi * f * t) + 0.12 * np.sin(4 * np.pi * f * t)
    vent = filtre(bruit(duree), bas=f * 2.5, haut=f * 0.6) * 0.5
    attaque = filtre(bruit(0.04), bas=4000, haut=900) * decroit(int(0.04 * SR), 0.01) * 0.8
    o = (o + vent) * env(n, 0.03, 0.08, 0.7, 0.12, max(0.0, duree - 0.23))
    o[:len(attaque)] += attaque
    return o


def charango(f, duree=0.8, eclat=1.05):
    o = np.zeros(int(duree * SR))
    for k, ratio in enumerate((1.0, 1.0, 1.5, 2.0, 2.0)):
        p = int(k * 0.012 * SR)
        s = gsm.koto(f * ratio * (1 + 0.003 * k), duree - 0.07, eclat) * (0.8 if k else 1.0)
        o[p:p + len(s)] += s[:len(o) - p]
    return o * 0.5


def accord_charango(degres, duree=0.8, base=57):
    return mixer(*[charango(hz(note_gamme(d, base)), duree) for d in degres])


def gamme_siku(degres, pas, base=69, duree=0.5):
    buf = np.zeros(int((len(degres) * pas + duree + 0.1) * SR))
    for i, dg in enumerate(degres):
        place(buf, siku(hz(note_gamme(dg, base)), duree), i * pas)
    return buf


def cri_condor(d=1.2):
    n = int(d * SR)
    t = t_(d)
    f = 900 + 500 * np.sin(np.pi * np.clip(t / d, 0, 1)) - 300 * t
    ph = 2 * np.pi * np.cumsum(f) / SR
    o = (np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t))
    o = filtre(o + filtre(bruit(d), bas=3500, haut=700) * 0.6, bas=4500)
    return o * env(n, 0.05, 0.2, 0.7, 0.4, max(0.0, d - 0.65))


def sons():
    ecrire("bumper", mixer(bombo(0.9, 1.5), solenoide(0.35, 80, 0.6, (1300, 2200)) * 0.6, chajchas(0.35, 0.15)))
    ecrire("tombante", mixer(solenoide(0.22, 90, 0.6), chajchas(0.9, 0.2)), 0.85)
    ecrire("tombantes", reverb(mixer(gamme_siku([10, 8, 7, 5, 3, 0], 0.07, 57, 0.4), np.concatenate([np.zeros(int(0.4 * SR)), gsm.gong(0.6, 1.6)])), 0.9, 0.25))
    ecrire("kickback", mixer(solenoide(0.4, 60, 1.3, (900, 1700)), bombo(0.8, 1.2), gsm.souffle(0.3, 400, 3000) * 0.5))
    ecrire("cibles", reverb(gamme_siku([5, 6, 7, 8, 10], 0.06), 0.8, 0.25), 0.7)
    ecrire("rampe", reverb(mixer(gsm.souffle(0.45, 300, 4000) * 0.5, gamme_siku([0, 2, 4, 5], 0.07, 69, 0.45)), 0.8, 0.25), 0.7)
    chemin = np.zeros(int(2.4 * SR))
    for k, dg in enumerate((0, 2, 3, 4, 5, 7, 9, 10)):
        place(chemin, siku(hz(note_gamme(dg, 57)), 0.3) * 0.7, k * 0.09)
    place(chemin, accord_charango([5, 7, 10], 1.4), 0.75)
    place(chemin, bombo(1.0), 0.75)
    ecrire("chemin", reverb(chemin, 1.1, 0.3), 0.85)
    ecrire("lock", reverb(mixer(bombo(1.0), np.concatenate([np.zeros(int(0.25 * SR)), bombo(0.8, 1.1)]),
                                 np.concatenate([np.zeros(int(0.5 * SR)), gsm.gong(0.5, 1.5)])), 0.9, 0.25))
    ecrire("jackpot", reverb(mixer(gsm.gong(0.9, 2.2), gamme_siku([5, 7, 9, 10, 12, 15], 0.05, 57, 0.6) * 0.8,
                                   accord_charango([0, 2, 4, 5], 1.6) * 0.6), 1.2, 0.3))
    ecrire("super_jackpot", reverb(mixer(gsm.gong(1.0, 3.0), np.concatenate([np.zeros(int(0.3 * SR)), gsm.gong(0.7, 2.5)]),
                                         gamme_siku([0, 2, 4, 5, 7, 9, 10, 12, 14, 15], 0.045, 57, 0.6) * 0.7,
                                         accord_charango([0, 2, 4, 5, 7], 2.4) * 0.6), 1.5, 0.35))
    roulement = np.zeros(int(3.6 * SR))
    for k in range(22):
        place(roulement, bombo(0.35 + k * 0.03), k * 0.075 * (1 - k * 0.018))
    cite = mixer(roulement, np.concatenate([np.zeros(int(1.6 * SR)), gsm.gong(1.0, 2.0)]),
                 np.concatenate([np.zeros(int(1.6 * SR)), accord_charango([0, 2, 4, 5, 7], 1.9) * 0.8]),
                 np.concatenate([np.zeros(int(1.5 * SR)), quena(hz(note_gamme(7, 69)), 1.8) * 0.5]))
    ecrire("surcharge", reverb(cite, 1.4, 0.3))
    vol = mixer(gsm.souffle(1.4, 200, 5000) * 0.6, cri_condor(1.2) * 0.7,
                np.concatenate([np.zeros(int(1.0 * SR)), bombo(1.2), gamme_siku([7, 9, 10, 12, 14, 15, 17], 0.05, 57, 0.5) * 0.6]))
    ecrire("overdrive", reverb(vol, 1.2, 0.3))
    ecrire("hack", reverb(mixer(chajchas(0.8, 1.0), np.concatenate([np.zeros(int(0.8 * SR)), gs.cloche([880, 1320, 1760], 1.0, 0.4) * 0.6])), 0.8, 0.25), 0.85)
    d = 1.6
    n = int(d * SR)
    t = t_(d)
    hum = (sinus(55, d) + sinus(110.5, d) * 0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * (3 + 9 * t / d) * t))
    ecrire("noyau", reverb(mixer(filtre(hum, bas=900) * env(n, 0.05, 0.2, 0.8, 0.5, 0.85), gsm.souffle(d, 200, 2500) * 0.5), 0.9, 0.3), 0.8)
    ecrire("boucle", reverb(mixer(gsm.souffle(0.7, 500, 5000) * 0.7, gamme_siku([5, 7, 10, 12], 0.06, 69, 0.4) * 0.6), 0.7, 0.25))
    ecrire("reinjection", reverb(mixer(quena(hz(81), 0.5) * 0.5, np.concatenate([np.zeros(int(0.45 * SR)), solenoide(0.3, 70, 1.0)])), 0.6, 0.2))
    ecrire("extra_ball", reverb(mixer(gsm.gong(0.6, 1.8), gamme_siku([0, 2, 4, 5, 7, 9, 10], 0.07, 69, 0.5)), 1.0, 0.25))
    ecrire("ball_save", reverb(gamme_siku([10, 7, 10, 12], 0.09, 57, 0.4), 0.6, 0.2), 0.6)
    ecrire("combo", mixer(chajchas(0.8, 0.2), siku(hz(note_gamme(12)), 0.3) * 0.8, bombo(0.5, 1.6)), 0.7)
    demarrage = mixer(np.concatenate([bombo(1.0), np.zeros(int(0.1 * SR)), bombo(1.0), np.zeros(int(0.05 * SR)), bombo(1.1)]),
                      np.concatenate([np.zeros(int(1.0 * SR)), gsm.gong(0.8, 2.0)]),
                      np.concatenate([np.zeros(int(1.0 * SR)), quena(hz(81), 1.4) * 0.5]))
    ecrire("demarrage", reverb(demarrage, 1.2, 0.3))
    go = np.zeros(int(3.6 * SR))
    for k, dg in enumerate((10, 8, 7, 5, 3)):
        place(go, quena(hz(note_gamme(dg, 69)), 0.6 if k < 4 else 1.6) * 0.6, k * 0.36)
    place(go, gsm.gong(0.7, 2.0), 1.44)
    ecrire("game_over", reverb(go, 1.4, 0.35))
    chute = mixer(gsm.souffle(1.0, 3000, 200) * 0.6, np.concatenate([np.zeros(int(0.7 * SR)), charango(hz(45), 1.2) * 0.8]))
    ecrire("bille_perdue", reverb(mixer(chute, np.concatenate([np.zeros(int(0.7 * SR)), bombo(0.8, 0.8)])), 0.9, 0.25))


def musique():
    bpm = 112
    temps_ = 60 / bpm
    croche = temps_ / 2
    double = temps_ / 4
    mesure = 4 * temps_
    grille = [(45, [0, 2, 4]), (43, [5, 7, 9]), (41, [3, 5, 7]), (40, [4, 6, 8]),
              (45, [0, 2, 4]), (48, [2, 4, 6]), (43, [5, 7, 9]), (45, [0, 2, 4])]
    duree = mesure * len(grille)
    n = int(duree * SR)
    buf = np.zeros(n + int(2 * SR))
    for i, (b, degres) in enumerate(grille):
        t0 = i * mesure
        for k in range(8):
            if k in (0, 2, 3, 5, 6):
                place(buf, accord_charango(degres, croche * 1.6, 57) * (0.16 if k % 3 == 0 else 0.11), t0 + k * croche)
        for k in range(4):
            place(buf, gsc.basse(hz(b - 12 + (7 if k == 2 else 0)), temps_ * 0.9) * 0.42, t0 + k * temps_)
        for k in range(4):
            place(buf, bombo(0.9 if k % 2 == 0 else 0.55), t0 + k * temps_)
            place(buf, chajchas(0.25, 0.2), t0 + k * temps_ + croche)
        if i % 4 == 3:
            for k in range(4):
                place(buf, bombo(0.5 + k * 0.12, 1.3), t0 + 3 * temps_ + k * double)
    melodie = [(7, 2), (9, 1), (10, 1), (12, 2), (10, 2), (9, 2), (7, 2), (5, 4),
               (7, 2), (9, 1), (10, 1), (12, 2), (14, 2), (12, 4), (None, 4),
               (12, 2), (10, 1), (9, 1), (7, 2), (5, 2), (4, 2), (5, 2), (7, 4),
               (9, 2), (7, 1), (5, 1), (4, 2), (2, 2), (0, 6), (None, 2)]
    t = 0.0
    for dg, dd in melodie:
        if dg is not None and t < duree:
            place(buf, quena(hz(note_gamme(dg, 57)), dd * croche * 0.95) * 0.17, t)
        t += dd * croche
    for k in range(16):
        dg = [0, 2, 4, 2][k % 4] + 7
        place(buf, siku(hz(note_gamme(dg, 57)), croche * 0.9) * 0.05, duree * 0.5 + k * croche)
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
