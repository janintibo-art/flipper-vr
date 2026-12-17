import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
from generer_sons import (SR, RNG, t_, env, decroit, sinus, scie, bruit, filtre, mixer, place, reverb, solenoide, hz,
                          ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "ascension")
DORIEN = [0, 2, 3, 5, 7, 9, 10]


def note_mode(degre, base=50):
    o, k = divmod(degre, len(DORIEN))
    return base + 12 * o + DORIEN[k]


def silence(d):
    return np.zeros(int(d * SR))


def cor(f, duree, force=1.0, cuivre=0.6):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.2) / 0.3, 0, 1)
    montee = 1 - 0.03 * decroit(n, 0.03)
    o = scie(f * vib * montee, duree)
    o = filtre(o, bas=f * (2.5 + cuivre * 3 * np.clip(t[-1], 0, 1)))
    o = o + 0.35 * sinus(f * vib, duree)
    return o * env(n, 0.04, 0.1, 0.8, 0.12, max(0.0, duree - 0.26)) * force


def trompette(f, duree, force=1.0):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.6 * t)
    o = scie(f * vib, duree) * 0.7 + scie(f * 2.003 * vib, duree) * 0.2
    o = filtre(o, bas=min(9000, f * 6))
    return o * env(n, 0.02, 0.08, 0.75, 0.08, max(0.0, duree - 0.18)) * force


def tambour(force=1.0, grave=1.0, d=0.5):
    n = int(d * SR)
    f = (70 + 60 * decroit(n, 0.03)) * grave
    corps = np.sin(2 * np.pi * np.cumsum(f) / SR) * decroit(n, 0.18)
    peau = filtre(bruit(d), bas=2500, haut=150) * decroit(n, 0.04) * 0.6
    return (corps + peau) * force


def luth(f, duree=1.2, eclat=0.996):
    n = int(duree * SR)
    p = max(2, int(SR / f))
    buf = RNG.uniform(-1, 1, p)
    o = np.zeros(n)
    for i in range(n):
        o[i] = buf[i % p]
        buf[i % p] = eclat * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return filtre(o, bas=5000) * env(n, 0.002, 0.05, 1.0, 0.05, max(0.0, duree - 0.1))


def flute(f, duree, souffle=0.15):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.005 * np.sin(2 * np.pi * 5.5 * t)
    o = sinus(f * vib, duree) + 0.12 * sinus(2 * f * vib, duree)
    o = o + filtre(bruit(duree), bas=f * 3, haut=f * 0.7) * souffle
    return o * env(n, 0.05, 0.05, 0.85, 0.08, max(0.0, duree - 0.18))


def cloche(f, duree=1.5):
    return gs.cloche([f, f * 2.76, f * 5.4], duree, 0.5)


def epee(force=1.0):
    d = 0.6
    n = int(d * SR)
    metal = gs.cloche([1650, 2470, 3960, 5200], d, 0.12)
    choc = filtre(bruit(0.04), bas=9000, haut=2000) * decroit(int(0.04 * SR), 0.008)
    o = metal * 0.7
    o[:len(choc)] += choc
    return o * force


def accord_luth(degres, duree=1.0, base=50, pas=0.03):
    o = silence(duree + pas * len(degres) + 0.1)
    for k, dg in enumerate(degres):
        place(o, luth(hz(note_mode(dg, base)), duree) * 0.5, k * pas)
    return o


def appel_cor(degres, pas, base=50, fin=0.8):
    o = silence(pas * len(degres) + fin + 0.3)
    for k, dg in enumerate(degres):
        d = pas * 0.95 if k < len(degres) - 1 else fin
        place(o, cor(hz(note_mode(dg, base)), d) * 0.7, k * pas)
    return o


def fanfare(degres, durees, base=62):
    total = sum(durees) + 0.6
    o = silence(total)
    t = 0.0
    for dg, d in zip(degres, durees):
        place(o, trompette(hz(note_mode(dg, base)), d * 0.95) * 0.5, t)
        place(o, trompette(hz(note_mode(dg - 2, base)), d * 0.95) * 0.3, t)
        t += d
    return o


def sons():
    ecrire("bumper", mixer(epee(1.0), tambour(0.5, 1.6, 0.3)), 0.85)
    ecrire("sling", mixer(solenoide(0.2, 110, 0.7, (900, 1600)), filtre(bruit(0.06), bas=3000, haut=400) * 0.4), 0.7)
    ecrire("trou", mixer(tambour(1.0, 0.7, 0.8), solenoide(0.4, 60, 1.0)), 0.85)
    r = silence(1.0)
    for k, dg in enumerate((7, 9, 11, 14, 16)):
        place(r, cloche(hz(note_mode(dg, 62)), 0.8) * 0.35, k * 0.045)
    place(r, filtre(bruit(0.5), bas=9000, haut=3000) * env(int(0.5 * SR), 0.1, 0.2, 0.3, 0.2, 0.0) * 0.4, 0.0)
    ecrire("rune", reverb(r, 0.8, 0.3), 0.7)
    d = 1.2
    n = int(d * SR)
    plouf = filtre(bruit(d), bas=1800, haut=120) * decroit(n, 0.12)
    for k in range(9):
        f0 = RNG.uniform(500, 1400)
        m = int(0.06 * SR)
        bulle = np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.8, m)) / SR) * decroit(m, 0.02)
        place(plouf, bulle * 0.3, RNG.uniform(0.1, 0.9))
    ecrire("plouf", reverb(plouf, 0.6, 0.2), 0.85)
    herse = silence(0.7)
    for k in range(12):
        place(herse, gs.cloche([RNG.uniform(1800, 3200), RNG.uniform(3500, 5000)], 0.12, 0.03) * RNG.uniform(0.3, 0.7), k * 0.045)
    place(herse, solenoide(0.3, 70, 0.8), 0.5)
    ecrire("herse", herse, 0.75)
    ecrire("fleau", mixer(tambour(0.8, 1.3, 0.4), epee(0.4)), 0.75)
    d = 1.6
    n = int(d * SR)
    t = t_(d)
    f = 70 + 25 * np.sin(2 * np.pi * 3 * t) * np.exp(-t)
    grogne = filtre(scie(f, d) + 0.5 * scie(f * 1.5, d), bas=900) * env(n, 0.08, 0.3, 0.7, 0.5, 0.7)
    souffle = filtre(bruit(d), bas=2500, haut=200) * env(n, 0.3, 0.3, 0.6, 0.5, 0.5) * 0.7
    ecrire("dragon", reverb(mixer(grogne, souffle), 1.0, 0.3), 0.9)
    ecrire("etage", reverb(appel_cor([0, 4, 7], 0.18, 50, 0.6), 1.0, 0.3), 0.75)
    ban = mixer(fanfare([4, 4, 4, 7, 6, 7], [0.14, 0.14, 0.14, 0.45, 0.2, 0.9]),
                np.concatenate([tambour(1.0), silence(0.15), tambour(0.9), silence(0.1), tambour(1.0)]))
    ecrire("banniere", reverb(ban, 1.2, 0.3))
    vic = mixer(fanfare([0, 2, 4, 7, 4, 7, 9, 11, 14], [0.18, 0.18, 0.18, 0.5, 0.18, 0.3, 0.3, 0.3, 1.8]),
                np.concatenate([silence(0.0)] + [np.concatenate([tambour(0.9), silence(0.05)]) for _ in range(8)]),
                np.concatenate([silence(2.1), cloche(hz(62), 2.5), ]) * 0.6,
                np.concatenate([silence(2.1), accord_luth([0, 4, 7, 11, 14], 2.2, 50)]) * 0.8)
    ecrire("victoire", reverb(vic, 1.5, 0.35))
    ecrire("extra_ball", reverb(mixer(fanfare([7, 9, 11], [0.12, 0.12, 0.6]), cloche(hz(74), 1.2) * 0.4), 1.0, 0.3))
    ecrire("ball_save", reverb(appel_cor([4, 7], 0.15, 50, 0.4), 0.7, 0.25), 0.6)
    dem = mixer(appel_cor([0, 0, 4, 7, 4, 7], 0.2, 50, 1.2),
                np.concatenate([silence(1.3), tambour(1.0), silence(0.12), tambour(1.0), silence(0.12), tambour(1.2)]))
    ecrire("demarrage", reverb(dem, 1.3, 0.3))
    go = silence(3.4)
    for k, dg in enumerate((7, 6, 4, 2, 0)):
        place(go, cor(hz(note_mode(dg, 50)), 0.5 if k < 4 else 1.6) * 0.6, k * 0.42)
    place(go, tambour(1.0, 0.7, 1.0), 1.68)
    ecrire("game_over", reverb(go, 1.4, 0.35))
    perdu = silence(1.6)
    for k, dg in enumerate((9, 7, 4, 2, 0)):
        place(perdu, luth(hz(note_mode(dg, 50)), 0.6) * 0.6, k * 0.12)
    place(perdu, tambour(0.8, 0.8), 0.6)
    ecrire("bille_perdue", reverb(perdu, 0.9, 0.25))
    ecrire("jackpot", reverb(mixer(fanfare([7, 9, 11, 14], [0.12, 0.12, 0.12, 0.8]), cloche(hz(74), 1.5) * 0.5), 1.2, 0.3))


def musique():
    tempo = 0.30
    mesures = 24
    total = mesures * 8 * tempo
    o = silence(total + 2.0)
    grille = [[0, 2, 4], [5, 7, 9], [3, 5, 7], [4, 6, 8], [0, 2, 4], [6, 8, 10], [3, 5, 7], [4, 6, 8]]
    melodie = [7, 9, 10, 9, 7, 6, 4, 6, 7, 9, 11, 9, 7, 6, 7, None,
               11, 10, 9, 7, 9, 10, 9, 7, 6, 7, 9, 6, 4, 6, 7, None]
    for m in range(mesures):
        acc = grille[m % len(grille)]
        t0 = m * 8 * tempo
        for k in range(8):
            dg = acc[k % 3] + (7 if k in (3, 7) else 0)
            place(o, luth(hz(note_mode(dg, 38)), 0.9) * 0.45, t0 + k * tempo)
        place(o, tambour(0.45, 1.1, 0.4), t0)
        place(o, tambour(0.3, 1.4, 0.3), t0 + 3 * tempo)
        place(o, tambour(0.35, 1.1, 0.4), t0 + 4 * tempo)
        place(o, tambour(0.25, 1.4, 0.3), t0 + 6 * tempo)
        if m >= 4:
            phrase = melodie[(m % 4) * 8:(m % 4) * 8 + 8]
            for k, dg in enumerate(phrase):
                if dg is not None:
                    place(o, flute(hz(note_mode(dg, 62)), tempo * 0.95) * 0.32, t0 + k * tempo)
    o = reverb(o, 1.1, 0.25)[:int(total * SR)]
    fondu = int(0.05 * SR)
    o[:fondu] *= np.linspace(0, 1, fondu)
    o[-fondu:] *= np.linspace(1, 0, fondu)
    ecrire_boucle("musique", o, 0.7)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    musique()
    print("Sons ascension ecrits dans", gs.SORTIE)
