import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
from generer_sons import (SR, RNG, t_, env, decroit, sinus, scie, bruit, filtre, mixer, place, echo, reverb,
                          solenoide, cloche, hz, ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "pirate")


def accordeon(f, duree, a=0.03, r=0.08, tremolo=5.5):
    n = int(duree * SR)
    o = scie(f, duree) * 0.5 + scie(f * 1.004, duree) * 0.35 + scie(f * 0.997 * 2, duree) * 0.15
    o = filtre(o, bas=2600, haut=180)
    o *= 1 + 0.12 * np.sin(2 * np.pi * tremolo * t_(duree))
    return o * env(n, a, 0.05, 0.85, r, max(0.0, duree - a - 0.05 - r))


def violon(f, duree):
    n = int(duree * SR)
    t = t_(duree)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.25, 0, 1)
    o = scie(f * vib, duree)
    o = filtre(o, bas=3800, haut=250)
    return o * env(n, 0.04, 0.08, 0.8, 0.07, max(0.0, duree - 0.19))


def tambour(duree=0.35, f=70, force=1.0):
    n = int(duree * SR)
    corps = sinus(f * (1 + 0.5 * decroit(n, 0.02)), duree) * decroit(n, 0.09)
    peau = filtre(bruit(duree), bas=1200, haut=100) * decroit(n, 0.03) * 0.5
    return (corps + peau) * force


def tambourin(duree=0.12):
    n = int(duree * SR)
    return filtre(bruit(duree), haut=6500) * decroit(n, 0.04) * (1 + 0.5 * np.sin(2 * np.pi * 60 * t_(duree)))


def boulet(duree=1.6, force=1.0):
    n = int(duree * SR)
    grave = filtre(bruit(duree), bas=380) * decroit(n, 0.35) * 2.2
    sub = sinus(42 * (1 + 0.8 * decroit(n, 0.05)), duree) * decroit(n, 0.25)
    crack = filtre(bruit(duree), haut=1500) * decroit(n, 0.012) * 0.8
    return reverb((grave + sub + crack) * force, 1.4, 0.3)


def pieces(duree=1.0, n_pieces=26, debut=0.0):
    buf = np.zeros(int((duree + debut + 0.2) * SR))
    for k in range(n_pieces):
        ti = debut + RNG.random() ** 1.6 * duree
        f = RNG.uniform(3200, 6800)
        d = 0.12
        nn = int(d * SR)
        x = (sinus(f, d) + sinus(f * 1.47, d) * 0.5 + sinus(f * 2.09, d) * 0.3) * decroit(nn, 0.03)
        place(buf, x * RNG.uniform(0.2, 0.6), ti)
    return buf


def grincement(duree=0.7):
    n = int(duree * SR)
    t = t_(duree)
    f = 210 + 90 * np.sin(2 * np.pi * 1.3 * t) + 40 * RNG.normal(0, 1, n).cumsum() / np.sqrt(n)
    x = scie(f, duree) * (0.5 + 0.5 * (np.sin(2 * np.pi * 23 * t) > 0.6))
    return filtre(x, bas=2200, haut=400) * env(n, 0.05, 0.1, 0.7, 0.2, max(0.0, duree - 0.35))


def cloche_navire(duree=1.6):
    return cloche([830, 1245, 1660], duree, 0.6)


def melodie(notes, pas, instrument, total=None):
    longueur = sum(d for _, d in notes) * pas
    buf = np.zeros(int(((total or longueur) + 0.6) * SR))
    t = 0.0
    for m, d in notes:
        if m is not None:
            place(buf, instrument(hz(m), d * pas + 0.03), t)
        t += d * pas
    return buf


def sons():
    n = int(0.45 * SR)
    tonneau = sinus(105 * (1 + 0.5 * decroit(n, 0.015)), 0.45) * decroit(n, 0.08)
    cognee = filtre(bruit(0.45), bas=1800, haut=200) * decroit(n, 0.02)
    ecrire("bumper", mixer(tonneau * 1.2, cognee * 0.9, solenoide(0.45, 80, 0.6, (900, 1500))))
    n = int(0.2 * SR)
    clac = filtre(bruit(0.2), bas=3500, haut=500) * decroit(n, 0.012) + sinus(320, 0.2) * decroit(n, 0.02) * 0.6
    ecrire("tombante", mixer(solenoide(0.2, 90, 0.7), clac), 0.85)
    ecrire("tombantes", mixer(cloche_navire(1.4), np.concatenate([np.zeros(int(0.35 * SR)), cloche_navire(1.4)]) * 0.9))
    ecrire("canon", boulet(1.6))
    ecrire("kickback", mixer(solenoide(0.4, 60, 1.3, (900, 1700)), filtre(bruit(0.15), bas=2500) * decroit(int(0.15 * SR), 0.03) * 0.6))
    ecrire("coffre", mixer(grincement(0.7), pieces(0.6, 12, 0.35)), 0.8)
    chaine = np.zeros(int(1.2 * SR))
    for k in range(14):
        d = 0.05
        x = filtre(bruit(d), haut=2500) * decroit(int(d * SR), 0.01) + sinus(RNG.uniform(2500, 4200), d) * decroit(int(d * SR), 0.015) * 0.5
        place(chaine, x * (1 - k / 16), k * 0.045 + RNG.uniform(0, 0.015))
    ecrire("lock", reverb(mixer(chaine, np.concatenate([np.zeros(int(0.6 * SR)), cloche_navire(1.2) * 0.8])), 0.8, 0.2))
    fanfare = melodie([(62, 1), (66, 1), (69, 1), (74, 3)], 0.11, accordeon)
    ecrire("tresor", reverb(mixer(grincement(0.5) * 0.6, pieces(1.4, 40, 0.3), np.concatenate([np.zeros(int(0.4 * SR)), fanfare])), 1.0, 0.25))
    ecrire("jackpot", reverb(mixer(pieces(1.6, 60, 0.0), cloche_navire(1.6) * 0.7, melodie([(74, 1), (78, 1), (81, 1), (86, 4)], 0.09, violon)), 1.2, 0.3))
    cors = melodie([(62, 2), (62, 1), (69, 2), (74, 4)], 0.14, lambda f, d: accordeon(f, d, tremolo=0.1) + accordeon(f * 1.5, d, tremolo=0.1) * 0.6)
    roulement = np.zeros(int(1.4 * SR))
    for k in range(22):
        place(roulement, tambour(0.2, 90, 0.4 + k * 0.03), k * 0.055)
    abordage = mixer(roulement, np.concatenate([np.zeros(int(1.2 * SR)), cors * 1.2]), np.concatenate([np.zeros(int(1.25 * SR)), boulet(1.6, 0.8)]),
                     np.concatenate([np.zeros(int(1.9 * SR)), boulet(1.6, 0.7)]))
    ecrire("abordage", reverb(abordage, 1.2, 0.25))
    d = 3.2
    n = int(d * SR)
    t = t_(d)
    grond = scie(55 * (1 + 0.03 * np.sin(2 * np.pi * 0.7 * t)), d) + scie(55.4, d)
    grond = filtre(grond, bas=500) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)) * env(n, 0.6, 0.4, 0.8, 1.2, 1.0)
    accord = sum(accordeon(hz(m), 2.4, a=0.4, r=0.8, tremolo=3.0) for m in (50, 53, 57, 61))
    ecrire("kraken", reverb(mixer(grond * 1.3, np.concatenate([np.zeros(int(0.6 * SR)), accord * 0.5]), filtre(bruit(d), bas=300) * env(n, 1.0, 0.5, 0.6, 1.0, 0.7) * 0.8), 1.5, 0.35))
    ecrire("extra_ball", reverb(mixer(cloche_navire(1.6), melodie([(74, 1), (78, 1), (81, 1), (86, 1), (90, 3)], 0.08, violon)), 1.0, 0.25))
    ecrire("ball_save", echo(melodie([(81, 1), (86, 1), (81, 1), (86, 2)], 0.09, violon), 0.1, 0.3, 2))
    ecrire("demarrage", reverb(mixer(cloche_navire(1.0) * 0.6, melodie([(62, 1), (65, 1), (69, 1), (74, 2), (72, 1), (74, 4)], 0.12, accordeon)), 1.0, 0.25))
    ecrire("game_over", reverb(melodie([(74, 2), (72, 1), (69, 2), (65, 1), (62, 6)], 0.16, accordeon), 1.2, 0.3))
    n = int(1.3 * SR)
    sifflet = sinus(1400 * np.exp(-t_(1.3) * 1.2) + 300, 1.3) * env(n, 0.02, 0.1, 0.8, 0.3, 0.8)
    plouf = filtre(bruit(1.3), bas=900) * decroit(n, 0.3) * env(n, 0.001, 0.01, 1.0, 0.0, 1.3)
    ecrire("bille_perdue", reverb(mixer(sifflet * 0.6, np.concatenate([np.zeros(int(0.9 * SR)), plouf[:int(0.4 * SR)] * 1.4])), 0.8, 0.25))
    ecrire("cibles", echo(melodie([(74, 1), (78, 1), (81, 1), (86, 2)], 0.06, violon), 0.1, 0.35, 3))
    ecrire("rampe", echo(melodie([(69, 1), (74, 1), (78, 2)], 0.07, accordeon), 0.11, 0.3, 3))


def sons_v8():
    syllabes = np.zeros(int(0.75 * SR))
    for k, (debut, d, f0, f1) in enumerate(((0.0, 0.22, 1500, 2300), (0.3, 0.32, 2100, 1300))):
        n = int(d * SR)
        t = t_(d)
        f = np.linspace(f0, f1, n) * (1 + 0.08 * np.sin(2 * np.pi * 95 * t))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR + 2.5 * np.sin(2 * np.pi * 160 * t))
        x = x + filtre(bruit(d), bas=5000, haut=1200) * 0.35
        place(syllabes, x * env(n, 0.01, 0.05, 0.8, 0.08, d - 0.14), debut)
    ecrire("perroquet", filtre(syllabes, bas=6000, haut=500), 0.8)
    d = 1.3
    n = int(d * SR)
    t = t_(d)
    br = bruit(d)
    out = np.zeros(n)
    for k in range(12):
        seg = slice(k * n // 12, (k + 1) * n // 12)
        fc = 400 + 1600 * (0.5 + 0.5 * np.sin(k * 1.3))
        out[seg] = filtre(br, bas=fc * 1.4, haut=fc * 0.7)[seg]
    out = filtre(out, bas=3000) * env(n, 0.15, 0.2, 0.8, 0.5, 0.45) * (1 + 0.5 * np.sin(2 * np.pi * 6 * t))
    ecrire("tourbillon", reverb(out, 0.8, 0.3), 0.7)
    n = int(0.6 * SR)
    ecrire("poteau", mixer(solenoide(0.35, 70, 1.0, (1100, 1900)), cloche([660, 990], 0.6, 0.15) * 0.4))


def musique():
    pas = 0.18
    mesure = 6 * pas
    accords = ["Dm", "Dm", "C", "C", "Bb", "C", "Dm", "A", "Dm", "Dm", "F", "C", "Bb", "Gm", "A", "Dm"]
    notes_acc = {"Dm": (50, [62, 65, 69]), "C": (48, [60, 64, 67]), "Bb": (46, [58, 62, 65]), "A": (45, [61, 64, 69]),
                 "F": (41, [60, 65, 69]), "Gm": (43, [62, 67, 70])}
    duree = len(accords) * mesure
    buf = np.zeros(int(duree * SR))
    for m, nom in enumerate(accords):
        racine, acc = notes_acc[nom]
        t0 = m * mesure
        place(buf, accordeon(hz(racine - 12), pas * 2.2, a=0.01, r=0.05) * 0.45, t0)
        place(buf, accordeon(hz(racine - 5), pas * 2.2, a=0.01, r=0.05) * 0.35, t0 + 3 * pas)
        for k in (1, 2, 4, 5):
            accord = sum(accordeon(hz(n_), pas * 0.8, a=0.008, r=0.04) for n_ in acc)
            place(buf, accord * 0.11, t0 + k * pas)
        place(buf, tambour(0.35, 65, 0.9), t0)
        place(buf, tambour(0.3, 80, 0.55), t0 + 3 * pas)
        place(buf, tambour(0.2, 95, 0.25), t0 + 5 * pas)
        for k in (2, 5):
            place(buf, tambourin() * 0.18, t0 + k * pas)
    air = [(69, 3), (74, 1), (76, 1), (77, 1), (76, 2), (74, 1), (72, 2), (69, 1), (67, 3), (72, 1), (74, 1), (76, 1),
           (79, 3), (76, 3), (77, 2), (76, 1), (74, 2), (77, 1), (76, 2), (74, 1), (72, 2), (76, 1),
           (74, 2), (69, 1), (65, 2), (69, 1), (76, 3), (73, 3), (74, 1), (76, 1), (77, 1), (81, 3),
           (79, 2), (77, 1), (76, 2), (74, 1), (72, 2), (77, 1), (81, 2), (77, 1), (79, 3), (76, 3),
           (74, 2), (77, 1), (82, 2), (81, 1), (79, 2), (77, 1), (76, 2), (74, 1), (73, 2), (76, 1), (81, 3), (74, 6)]
    place(buf, melodie(air, pas, violon) * 0.16, 0.0)
    nmer = len(buf)
    houle = filtre(RNG.normal(0, 1, nmer), bas=500, haut=60) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(nmer) / SR / (duree / 3)))
    buf += houle * 0.05
    queue = int(1.2 * SR)
    wet = reverb(buf, 1.2, 0.2)
    out = wet[:len(buf)].copy()
    out[:queue] += wet[len(buf):len(buf) + queue]
    ecrire_boucle("musique", out, 0.75)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    sons_v8()
    musique()
    total = 0
    for f in sorted(os.listdir(gs.SORTIE)):
        total += os.path.getsize(os.path.join(gs.SORTIE, f))
        print(f, os.path.getsize(os.path.join(gs.SORTIE, f)))
    print("total", total)
