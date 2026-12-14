import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
from generer_sons import (SR, RNG, t_, env, decroit, sinus, scie, carre, bruit, filtre, mixer, place, echo, reverb,
                          solenoide, hz, ecrire, ecrire_boucle)

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "cyber")


def supersaw(f, duree, a=0.01, r=0.15, voix=5, ecart=0.012, coupure=3200):
    n = int(duree * SR)
    o = sum(scie(f * (1 + ecart * (k - voix // 2) / voix), duree) for k in range(voix)) / voix
    o = filtre(o, bas=coupure, haut=90)
    return o * env(n, a, 0.08, 0.8, r, max(0.0, duree - a - 0.08 - r))


def pluck(f, duree, forme=0.3):
    n = int(duree * SR)
    o = carre(f, duree, forme) * 0.7 + scie(f * 2.003, duree) * 0.3
    return filtre(o, bas=4200) * decroit(n, 0.09)


def basse(f, duree):
    n = int(duree * SR)
    o = scie(f, duree) * 0.7 + carre(f * 0.5, duree, 0.5) * 0.5
    return filtre(o, bas=700) * env(n, 0.003, 0.05, 0.7, 0.04, max(0.0, duree - 0.093))


def kick(force=1.0):
    d = 0.35
    n = int(d * SR)
    f = 48 + 130 * decroit(n, 0.025)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * decroit(n, 0.12)
    clic = filtre(bruit(d), bas=5000, haut=1500) * decroit(n, 0.003) * 0.4
    return (x + clic) * force


def caisse(force=1.0):
    d = 0.3
    n = int(d * SR)
    corps = sinus(190, d) * decroit(n, 0.04)
    souffle = filtre(bruit(d), bas=7000, haut=900) * decroit(n, 0.07)
    return (corps * 0.6 + souffle) * force


def charley(force=1.0, ouvert=False):
    d = 0.18 if ouvert else 0.05
    n = int(d * SR)
    return filtre(bruit(d), haut=7000) * decroit(n, 0.06 if ouvert else 0.012) * force


def balayage(d, f0, f1, forme="scie"):
    n = int(d * SR)
    f = np.geomspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    o = (2 * ((ph / (2 * np.pi)) % 1.0) - 1) if forme == "scie" else np.sin(ph)
    return o


def zap(d=0.25, f0=2400, f1=180):
    n = int(d * SR)
    return filtre(balayage(d, f0, f1), bas=6000) * decroit(n, 0.08)


def bips(notes, pas, d=0.06, forme=0.5):
    buf = np.zeros(int((len(notes) * pas + d + 0.05) * SR))
    for i, m in enumerate(notes):
        n = int(d * SR)
        place(buf, carre(hz(m), d, forme) * env(n, 0.002, 0.01, 0.8, 0.01, max(0.0, d - 0.022)), i * pas)
    return buf


def accord(notes, duree, **kw):
    return sum(supersaw(hz(m), duree, **kw) for m in notes) / len(notes)


def sons():
    n = int(0.4 * SR)
    ecrire("bumper", mixer(solenoide(0.4, 75, 0.8, (1300, 2200)), zap(0.3, 3200, 260) * 0.7, sinus(110, 0.4) * decroit(n, 0.06) * 0.6))
    ecrire("tombante", mixer(solenoide(0.22, 90, 0.7), zap(0.12, 1800, 400) * 0.5), 0.85)
    ecrire("tombantes", reverb(mixer(bips([76, 72, 69, 64], 0.07), np.concatenate([np.zeros(int(0.3 * SR)), zap(0.6, 3000, 60)])), 0.8, 0.25))
    ecrire("kickback", mixer(solenoide(0.4, 60, 1.3, (900, 1700)), zap(0.2, 500, 3000) * 0.5))
    ecrire("cibles", echo(bips([81, 84, 88, 93], 0.05), 0.09, 0.35, 3), 0.6)
    ecrire("rampe", echo(mixer(balayage(0.35, 300, 2400) * decroit(int(0.35 * SR), 0.2) * 0.3, bips([69, 76, 81], 0.07, 0.09)), 0.11, 0.3, 3), 0.7)
    ecrire("lock", reverb(mixer(zap(0.5, 200, 1600) * 0.6, np.concatenate([np.zeros(int(0.35 * SR)), solenoide(0.4, 55, 1.2, (700, 1400))]),
                                 np.concatenate([np.zeros(int(0.5 * SR)), bips([64, 71, 76], 0.08, 0.12)])), 0.9, 0.25))
    ecrire("jackpot", reverb(mixer(accord([69, 73, 76, 81], 1.4, a=0.005, r=0.6), bips([81, 85, 88, 93, 97], 0.06, 0.08) * 0.6, zap(0.8, 4000, 100) * 0.4), 1.2, 0.3))
    ecrire("super_jackpot", reverb(mixer(accord([69, 73, 76, 81, 85], 2.4, a=0.005, r=1.0),
                                         np.concatenate([np.zeros(int(0.4 * SR)), accord([71, 75, 78, 83], 1.8, a=0.005, r=0.8)]),
                                         bips([81, 85, 88, 93, 97, 100, 105], 0.05, 0.07) * 0.5, kick(1.2)), 1.5, 0.35))
    rampe_n = np.zeros(int(3.4 * SR))
    for k in range(16):
        place(rampe_n, kick(0.4 + k * 0.04), k * 0.09 * (1 - k * 0.025))
    surcharge = mixer(rampe_n, balayage(1.6, 60, 1200) * env(int(1.6 * SR), 0.6, 0.2, 0.8, 0.3, 0.5) * 0.35,
                      np.concatenate([np.zeros(int(1.5 * SR)), accord([57, 64, 69, 72, 76], 1.9, a=0.01, r=0.9) * 1.3]),
                      np.concatenate([np.zeros(int(1.5 * SR)), zap(1.2, 5000, 40) * 0.6]))
    ecrire("surcharge", reverb(surcharge, 1.4, 0.3))
    d = 3.0
    od = mixer(balayage(d, 80, 2000) * env(int(d * SR), 0.05, 0.3, 0.7, 1.0, 1.4) * 0.35,
               accord([62, 69, 74, 78], 2.4, a=0.3, r=0.9) * 0.9, np.concatenate([np.zeros(int(0.8 * SR)), bips([74, 78, 81, 86, 90, 93], 0.06, 0.07) * 0.5]))
    ecrire("overdrive", reverb(od, 1.2, 0.3))
    frappes = np.zeros(int(1.4 * SR))
    for k in range(14):
        place(frappes, filtre(bruit(0.03), bas=6000, haut=1500) * decroit(int(0.03 * SR), 0.006) * RNG.uniform(0.5, 1.0), k * 0.06 + RNG.uniform(0, 0.02))
    ecrire("hack", mixer(frappes, np.concatenate([np.zeros(int(0.9 * SR)), bips([84, 88, 91, 96], 0.06, 0.07)])), 0.85)
    d = 1.6
    n = int(d * SR)
    t = t_(d)
    hum = (sinus(55, d) + sinus(110.5, d) * 0.6 + scie(165, d) * 0.15) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
    ecrire("noyau", reverb(mixer(filtre(hum, bas=900) * env(n, 0.05, 0.2, 0.8, 0.5, 0.85), balayage(d, 200, 900, "sin") * env(n, 0.4, 0.2, 0.5, 0.5, 0.5) * 0.3), 0.9, 0.3), 0.8)
    ecrire("boucle", echo(mixer(balayage(0.6, 400, 3200, "sin") * decroit(int(0.6 * SR), 0.25) * 0.5, bips([76, 79, 83, 88], 0.05)), 0.1, 0.35, 3))
    ecrire("reinjection", reverb(mixer(balayage(0.7, 2000, 120) * decroit(int(0.7 * SR), 0.25) * 0.5, np.concatenate([np.zeros(int(0.45 * SR)), solenoide(0.3, 70, 1.0)])), 0.6, 0.2))
    ecrire("extra_ball", reverb(mixer(accord([72, 76, 79, 84], 1.6, a=0.005, r=0.7), bips([84, 88, 91, 96, 100], 0.07, 0.09) * 0.6), 1.0, 0.25))
    ecrire("ball_save", echo(bips([81, 86, 81, 86], 0.08, 0.09), 0.1, 0.3, 2), 0.6)
    demarrage = mixer(balayage(1.2, 50, 800, "sin") * env(int(1.2 * SR), 0.5, 0.2, 0.6, 0.3, 0.4) * 0.5,
                      np.concatenate([np.zeros(int(0.9 * SR)), accord([57, 64, 69, 72], 1.6, a=0.01, r=0.8)]), np.concatenate([np.zeros(int(0.9 * SR)), kick(1.0)]))
    ecrire("demarrage", reverb(demarrage, 1.2, 0.3))
    go = np.zeros(int(3.2 * SR))
    for k, m in enumerate((69, 67, 64, 60, 57)):
        place(go, supersaw(hz(m), 0.6 if k < 4 else 1.6, a=0.01, r=0.3, coupure=2000), k * 0.32)
    ecrire("game_over", reverb(go, 1.4, 0.35))
    d = 1.4
    n = int(d * SR)
    chute = filtre(balayage(d, 1200, 40), bas=2500) * env(n, 0.01, 0.1, 0.8, 0.4, 0.89)
    ecrire("bille_perdue", reverb(mixer(chute * 0.6, np.concatenate([np.zeros(int(1.0 * SR)), kick(0.8)])), 0.9, 0.25))


def musique():
    bpm = 108
    temps_ = 60 / bpm
    double = temps_ / 2
    seize = temps_ / 4
    mesure = 4 * temps_
    grille = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62]),
              (57, [57, 60, 64]), (53, [53, 57, 60]), (50, [50, 53, 57]), (52, [52, 56, 59])]
    duree = mesure * len(grille)
    n = int(duree * SR)
    buf = np.zeros(n + int(2 * SR))
    pompe = np.ones(n + int(2 * SR))
    for i, (b, notes) in enumerate(grille):
        t0 = i * mesure
        place(buf, accord([m + 12 for m in notes], mesure, a=0.15, r=0.3, coupure=2200) * 0.22, t0)
        for k in range(8):
            place(buf, basse(hz(b - 12), double * 0.9) * 0.5, t0 + k * double)
        arp = [notes[0] + 24, notes[1] + 24, notes[2] + 24, notes[1] + 24]
        for k in range(16):
            place(buf, pluck(hz(arp[k % 4] + (12 if k % 8 == 7 else 0)), seize * 1.4) * 0.13, t0 + k * seize)
        for k in range(4):
            place(buf, kick(0.9), t0 + k * temps_)
            a = int((t0 + k * temps_) * SR)
            lg = int(0.22 * SR)
            pompe[a:a + lg] = np.minimum(pompe[a:a + lg], 0.45 + 0.55 * np.linspace(0, 1, lg) ** 0.7)
            if k % 2 == 1:
                place(buf, caisse(0.55), t0 + k * temps_)
            for j in range(2):
                place(buf, charley(0.18 if j else 0.1, ouvert=(j == 1 and k == 3)), t0 + k * temps_ + j * double)
    melodie = [(76, 3), (74, 1), (72, 2), (69, 2), (72, 3), (74, 1), (76, 4), (79, 3), (77, 1), (76, 2), (74, 2), (72, 2), (74, 2), (76, 4),
               (76, 3), (74, 1), (72, 2), (69, 2), (65, 3), (67, 1), (69, 4), (71, 2), (72, 2), (74, 2), (76, 2), (80, 6), (0, 2)]
    t = 0.0
    for m, dd in melodie:
        if m and t < duree:
            place(buf, supersaw(hz(m), dd * double, a=0.02, r=0.12, voix=3, ecart=0.006, coupure=4200) * 0.12, t)
        t += dd * double
    buf *= pompe
    queue = int(2 * SR)
    wet = reverb(buf[:n + queue], 1.2, 0.18)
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
