"""Sons et musique de L'Antre du Dragon (synthèse, aucun échantillon externe)."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons_ascension as ga
from generer_sons_ascension import (gs, SR, RNG, t_, env, decroit, sinus, scie, bruit, filtre, mixer, place, reverb, solenoide,
                                    hz, ecrire, ecrire_boucle, silence, cor, tambour, luth, flute, cloche, epee, fanfare)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "dragon")
ga.DORIEN[:] = [0, 2, 3, 5, 7, 8, 11]
note = ga.note_mode


def choeur(f, duree, force=1.0):
    t = t_(duree)
    o = sum(scie(f * d * (1 + 0.004 * np.sin(2 * np.pi * (4.5 + k * .3) * t + k)), duree) for k, d in enumerate((0.996, 1.0, 1.005)))
    o = filtre(o, bas=1100, haut=180) + 0.4 * filtre(o, bas=2900, haut=2300)
    n = int(duree * SR)
    return o[:n] * env(n, 0.18, 0.1, 0.9, 0.25, max(0.0, duree - 0.53)) * force * 0.3


def rugissement(d, base=62):
    n = int(d * SR)
    t = t_(d)
    f = base * (1 + 0.5 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2) * (1 + 0.05 * np.sin(2 * np.pi * 27 * t))
    g = filtre(scie(f, d) + 0.6 * scie(f * 1.49, d) + 0.4 * scie(f * 2.02, d), bas=1500, haut=50)
    g *= 0.7 + 0.3 * np.sin(2 * np.pi * 33 * t)
    s = filtre(bruit(d), bas=3200, haut=250) * 0.5
    return (g + s) * env(n, 0.10, 0.2, 0.8, 0.5, max(0.0, d - 0.8))


def feu(d):
    n = int(d * SR)
    lent = np.interp(np.arange(n), np.linspace(0, n, 40), RNG.uniform(0.6, 1.0, 40))
    o = filtre(bruit(d), bas=1400, haut=90) * lent + 0.35 * filtre(bruit(d), bas=6000, haut=1800) * lent
    for _ in range(26):
        place(o, filtre(bruit(0.012), haut=1500) * decroit(int(0.012 * SR), 0.003) * RNG.uniform(0.3, 0.9), RNG.uniform(0, d - 0.05))
    return o * env(n, 0.05, 0.15, 0.85, 0.45, max(0.0, d - 0.65))


def goutte(f0, f1, d=0.12):
    n = int(d * SR)
    return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * decroit(n, d * 0.35)


def pieces(nb, d):
    o = silence(d)
    for _ in range(nb):
        f = RNG.uniform(3200, 5600)
        place(o, gs.cloche([f, f * 1.51, f * 2.3], 0.25, 0.06) * RNG.uniform(0.2, 0.6), RNG.uniform(0, d - 0.3))
    return o


def sons():
    b = mixer(gs.cloche([290, 610, 1130], 0.4, 0.10) * 0.8, solenoide(0.2, 95, 0.8, (700, 1400)))
    place(b, goutte(320, 900, 0.09) * 0.5, 0.05)
    ecrire("bumper", b, 0.85)
    ecrire("sling", mixer(solenoide(0.2, 110, 0.7, (900, 1600)), epee(0.35)), 0.7)
    ecrire("cible", mixer(epee(0.8), tambour(0.4, 1.8, 0.2)), 0.8)
    ecrire("trou", mixer(tambour(1.0, 0.7, 0.8), solenoide(0.4, 60, 1.0)), 0.85)
    ecrire("dragon", reverb(rugissement(1.7), 1.2, 0.3), 0.95)
    ecrire("flammes", mixer(reverb(feu(1.6), 0.6, 0.2), rugissement(1.1, 80) * 0.5), 0.95)
    av = mixer(solenoide(0.3, 55, 1.0), rugissement(0.5, 95) * 0.6)
    place(av, goutte(420, 90, 0.22) * 0.9, 0.12)
    ecrire("avale", av, 0.9)
    ge = silence(1.1)
    for k in range(13):
        f = RNG.uniform(140, 420)
        place(ge, goutte(f, f * RNG.uniform(1.5, 2.6), RNG.uniform(0.06, 0.16)) * RNG.uniform(0.3, 0.8), RNG.uniform(0, 0.85))
    ecrire("gelee", mixer(ge, filtre(bruit(0.8), bas=700, haut=120) * decroit(int(0.8 * SR), 0.2) * 0.5), 0.85)
    d = silence(1.75)
    pas = 0.0
    k = 0
    while pas < 1.5:
        place(d, mixer(gs.cloche([1250 + RNG.uniform(-150, 150), 2900], 0.08, 0.015), filtre(bruit(0.03), bas=5000, haut=700) * decroit(int(0.03 * SR), 0.006)) * (1 - pas * 0.35), pas)
        k += 1
        pas += 0.05 + 0.011 * k
    ecrire("de", reverb(d, 0.4, 0.2), 0.8)
    he = silence(0.8)
    for k in range(12):
        place(he, gs.cloche([RNG.uniform(1500, 2900), RNG.uniform(3300, 4700)], 0.14, 0.035) * RNG.uniform(0.3, 0.7), k * 0.04)
    place(he, tambour(1.0, 0.8, 0.5), 0.0)
    ecrire("herse", he, 0.8)
    tb = silence(1.4)
    for k in range(16):
        place(tb, gs.cloche([RNG.uniform(1100, 1500), 2600], 0.1, 0.03) * 0.5, k * 0.055)
    place(tb, tambour(1.1, 0.7, 0.6), 0.9)
    ecrire("tombantes", reverb(tb, 0.9, 0.3), 0.8)
    ecrire("achat", reverb(mixer(pieces(16, 0.9), np.concatenate([ga.accord_luth([7, 9, 11], 0.7, 50, 0.07)])), 0.7, 0.25), 0.75)
    ecrire("coffre", reverb(pieces(28, 1.2), 0.8, 0.3), 0.75)
    ecrire("cibles", reverb(fanfare([7, 9, 11], [0.10, 0.10, 0.4]), 0.8, 0.25), 0.75)
    ecrire("lock", reverb(mixer(ge, np.concatenate([silence(0.25), cor(hz(note(0, 50)), 0.9) * 0.6])), 0.9, 0.3), 0.8)
    ecrire("rampe", reverb(mixer(ga.accord_luth([0, 4, 7, 9, 11, 14], 0.8, 50, 0.05), epee(0.25)), 0.8, 0.25), 0.7)
    ecrire("kickback", mixer(solenoide(0.35, 70, 1.0), epee(0.6)), 0.85)
    ecrire("reinjection", reverb(ga.accord_luth([0, 2, 4, 7, 9, 11, 14], 1.0, 50, 0.06), 1.0, 0.3), 0.7)
    ecrire("combo", reverb(mixer(cloche(hz(note(4, 62)), 0.9) * 0.5, cloche(hz(note(7, 62)), 0.9) * 0.4), 0.8, 0.3), 0.65)
    mu = mixer(fanfare([0, 0, 0, 4, 2, 4, 7, 7], [0.16, 0.16, 0.16, 0.5, 0.2, 0.3, 0.3, 1.3]),
               np.concatenate([np.concatenate([tambour(1.0, 1, 0.3), silence(0.02)]) for _ in range(9)]),
               np.concatenate([choeur(hz(note(0, 50)), 3.2) + choeur(hz(note(2, 50)), 3.2) + choeur(hz(note(4, 50)), 3.2)]))
    ecrire("multibille", reverb(mu, 1.3, 0.3))
    ecrire("surcharge", reverb(mixer(rugissement(2.0) * 0.9, np.concatenate([silence(0.7), mu * 0.7])), 1.2, 0.3))
    ecrire("legende", reverb(mixer(fanfare([4, 7, 9, 11, 9, 11, 14], [0.2, 0.2, 0.2, 0.5, 0.2, 0.2, 1.6]),
                                   np.concatenate([choeur(hz(note(4, 50)), 3.2) + choeur(hz(note(7, 50)), 3.2)]), np.concatenate([silence(1.4), epee(1.2)])), 1.4, 0.35))
    ecrire("victoire", reverb(mixer(fanfare([0, 2, 4, 7, 4, 7, 9, 11, 14], [0.18, 0.18, 0.18, 0.5, 0.18, 0.3, 0.3, 0.3, 1.6]),
                                    rugissement(1.6, 52) * np.linspace(1, 0.1, int(1.6 * SR)) * 0.7, np.concatenate([silence(2.1), pieces(40, 2.0)]),
                                    np.concatenate([silence(1.8), choeur(hz(note(0, 62)), 2.2) + choeur(hz(note(4, 62)), 2.2)])), 1.5, 0.35))
    ecrire("super_jackpot", reverb(mixer(fanfare([7, 9, 11, 14, 11, 14], [0.12, 0.12, 0.12, 0.4, 0.15, 1.2]), pieces(30, 2.0), tambour(1.2, 0.8, 0.8)), 1.3, 0.3))
    ecrire("critique", reverb(mixer(fanfare([0, 4, 7, 11, 14], [0.09, 0.09, 0.09, 0.09, 1.4]), pieces(30, 1.8), cloche(hz(74), 1.8) * 0.5), 1.3, 0.35))
    ecrire("jackpot", reverb(mixer(fanfare([7, 9, 11, 14], [0.12, 0.12, 0.12, 0.8]), pieces(14, 1.1)), 1.2, 0.3))
    ecrire("extra_ball", reverb(mixer(fanfare([7, 11, 14], [0.12, 0.12, 0.7]), cloche(hz(74), 1.2) * 0.4), 1.0, 0.3))
    ecrire("ball_save", reverb(ga.appel_cor([4, 7], 0.15, 50, 0.4), 0.7, 0.25), 0.6)
    ecrire("demarrage", reverb(mixer(ga.appel_cor([0, 0, 4, 7, 6, 7], 0.2, 45, 1.2), np.concatenate([silence(1.1), rugissement(1.6) * 0.8])), 1.3, 0.3))
    go = silence(3.4)
    for k, dg in enumerate((7, 6, 4, 2, 0)):
        place(go, cor(hz(note(dg, 45)), 0.5 if k < 4 else 1.6) * 0.6, k * 0.42)
    place(go, choeur(hz(note(0, 45)), 1.7), 1.6)
    ecrire("game_over", reverb(go, 1.4, 0.35))
    pe = silence(1.6)
    for k, dg in enumerate((9, 7, 4, 2, 0)):
        place(pe, luth(hz(note(dg, 50)), 0.6) * 0.6, k * 0.12)
    place(pe, rugissement(0.9, 50) * 0.5, 0.5)
    ecrire("bille_perdue", reverb(pe, 0.9, 0.25))


def musique():
    """Boucle épique en mineur harmonique : cordes pincées en triolets, tambours, choeur et cor."""
    croche = 0.1875
    mesures = 32
    total = mesures * 12 * croche
    o = silence(total + 2.5)
    grille = [0, 0, 5, 4, 0, 3, 5, 4]
    melodie = [(0, 7, 6), (6, 9, 3), (9, 8, 3), (12, 7, 9), (21, 4, 3), (24, 5, 6), (30, 7, 3), (33, 9, 3), (36, 8, 9), (45, 6, 3),
               (48, 7, 6), (54, 11, 6), (60, 10, 6), (66, 9, 6), (72, 9, 3), (75, 8, 3), (78, 7, 6), (84, 6, 9), (93, 4, 3)]
    cache = {}
    def corde(dg):
        if dg not in cache:
            cache[dg] = luth(hz(note(dg, 38)), 0.7)
        return cache[dg]
    for m in range(mesures):
        t0 = m * 12 * croche
        r = grille[m % 8]
        for k in range(12):
            dg = r + (0, 4, 7, 9, 7, 4)[k % 6]
            place(o, corde(dg) * (0.42 if k % 3 == 0 else 0.28), t0 + k * croche)
        for k, f in ((0, 0.65), (5, 0.25), (6, 0.5), (9, 0.3), (11, 0.3)):
            place(o, tambour(f, 0.9 if k in (0, 6) else 1.4, 0.35), t0 + k * croche)
        if m % 16 >= 8:
            for dg in (r, r + 2, r + 4):
                place(o, choeur(hz(note(dg, 50)), 12 * croche) * 0.45, t0)
    for tour in range(mesures // 8):
        if tour == 0:
            continue
        for k, dg, l in melodie:
            f = hz(note(dg, 50 if tour % 2 else 62))
            n = cor(f, l * croche * 0.96) * 0.42 if tour % 2 else flute(f, l * croche * 0.96) * 0.30
            place(o, n, tour * 96 * croche + k * croche)
    o = reverb(o, 1.2, 0.25)
    n = int(total * SR)
    queue = o[n:n + int(1.5 * SR)]
    o = o[:n]
    o[:len(queue)] += queue
    ecrire_boucle("musique", o, 0.7)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    musique()
    print("Sons dragon écrits dans", gs.SORTIE)
