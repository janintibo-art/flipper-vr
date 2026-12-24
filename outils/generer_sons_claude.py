"""Sons et musique de la table Claude : piano électrique doux, kalimba, papier, thé (synthèse, aucun échantillon externe)."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generer_sons as gs
from generer_sons import SR, RNG, t_, env, decroit, scie, bruit, filtre, mixer, place, reverb, solenoide, hz, ecrire, ecrire_boucle

gs.SORTIE = os.path.join(gs.RACINE, "assets", "sons", "claude")

RE, MI, FAD, SOL, LA, SI, DOD = 62, 64, 66, 67, 69, 71, 73


def silence(d):
    return np.zeros(int(d * SR))


def piano(midi, d, force=1.0):
    """Piano électrique : modulation de fréquence 1:1 et petit choc de lamelle."""
    f = hz(midi)
    t = t_(d)
    indice = 1.5 * np.exp(-t / 0.35) * force + 0.18
    o = np.sin(2 * np.pi * f * t + indice * np.sin(2 * np.pi * f * t))
    o += 0.16 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.6)
    o += 0.10 * force * np.sin(2 * np.pi * 6.98 * f * t) * np.exp(-t / 0.04)
    tau = float(np.clip(1.6 * (220.0 / f) ** 0.5, 0.5, 2.6))
    return o * np.exp(-t / tau) * np.minimum(1.0, t / 0.003) * np.clip((d - t) / 0.06, 0, 1) * force


def kalimba(midi, d=1.0, force=1.0):
    f = hz(midi)
    t = t_(d)
    o = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.45)
    o += 0.30 * np.sin(2 * np.pi * 2.92 * f * t) * np.exp(-t / 0.07)
    o += 0.15 * np.sin(2 * np.pi * 5.8 * f * t) * np.exp(-t / 0.03)
    choc = filtre(bruit(0.02), bas=3500, haut=600) * decroit(int(0.02 * SR), 0.004) * 0.35
    o[:len(choc)] += choc[:len(o)]
    return o * np.minimum(1.0, t / 0.002) * np.clip((d - t) / 0.04, 0, 1) * force


def nappe(notes, d, force=1.0):
    o = np.zeros(int(d * SR))
    for m in notes:
        for det in (0.996, 1.004):
            o += scie(hz(m) * det, d)
    o = filtre(o, bas=750, haut=130)
    a = min(0.8, d * 0.3)
    return o * env(len(o), a, 0.1, 1.0, a, max(0.0, d - 2 * a - 0.1)) * force / (2 * len(notes))


def basse(midi, d, force=1.0):
    f = hz(midi)
    t = t_(d)
    o = np.sin(2 * np.pi * f * t) + 0.40 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.35) + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.15)
    return o * np.exp(-t / 0.9) * np.minimum(1.0, t / 0.008) * np.clip((d - t) / 0.05, 0, 1) * force


def balai(d=0.14, force=1.0):
    n = int(d * SR)
    return filtre(bruit(d), bas=7000, haut=2200) * env(n, 0.012, d * 0.6, 0.0, 0.0) * force


def pied(force=1.0):
    d = 0.22
    t = t_(d)
    return np.sin(2 * np.pi * np.cumsum(55 + 45 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.07) * force


def papier(d, force=1.0, grave=900, aigu=6500):
    n = int(d * SR)
    k = max(4, int(d * 60))
    grain = np.interp(np.arange(n), np.linspace(0, n, k), RNG.uniform(0.2, 1.0, k))
    return filtre(bruit(d), bas=aigu, haut=grave) * grain * env(n, d * 0.15, d * 0.3, 0.5, d * 0.4, d * 0.15) * force


def gratte(d=0.5, traits=4):
    """Une plume qui écrit : quelques traits rapides."""
    o = silence(d)
    t = 0.0
    for _ in range(traits):
        lg = RNG.uniform(0.05, 0.11)
        n = int(lg * SR)
        if t + lg > d:
            break
        x = np.arange(n)
        trait = filtre(bruit(lg), bas=5200, haut=1900)[:n] * np.sin(np.pi * x / n) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * RNG.uniform(35, 60) * x / SR))
        place(o, trait * RNG.uniform(0.6, 1.0), t)
        t += lg + RNG.uniform(0.015, 0.05)
    return o


def tintement(f=2100.0, d=0.7, force=1.0):
    return gs.cloche([f, f * 2.32, f * 3.9], d, 0.16) * force


def bois(f=330.0, force=1.0):
    d = 0.12
    t = t_(d)
    o = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t / 0.008)
    clic = filtre(bruit(d), bas=6000, haut=1500) * decroit(int(d * SR), 0.003) * 0.5
    return (o + clic) * force


def goutte(f0, f1, d=0.12):
    n = int(d * SR)
    return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, n)) / SR) * decroit(n, d * 0.35)


def arpege(notes, pas, d_note=0.9, instrument=kalimba, force=0.6):
    o = silence(pas * len(notes) + d_note + 0.1)
    for k, m in enumerate(notes):
        place(o, instrument(m, d_note, force), k * pas)
    return o


def accord(notes, d, force=0.5, etale=0.012):
    o = silence(d + etale * len(notes) + 0.05)
    for k, m in enumerate(notes):
        place(o, piano(m, d, force), k * etale)
    return o


def scintille(d, nb=18, grave=84, aigu=103):
    o = silence(d)
    for _ in range(nb):
        m = RNG.integers(grave, aigu)
        place(o, np.sin(2 * np.pi * hz(m) * t_(0.25)) * decroit(int(0.25 * SR), 0.05) * RNG.uniform(0.1, 0.35), RNG.uniform(0, max(0.01, d - 0.3)))
    return o


def sons():
    ecrire("bumper", mixer(tintement(1500, 0.3, 0.5), kalimba(81, 0.35, 0.5), solenoide(0.18, 100, 0.7, (900, 1700))), 0.8)
    ecrire("sling", mixer(solenoide(0.2, 115, 0.7, (1000, 1800)), bois(420, 0.7)), 0.7)
    ecrire("cible", mixer(bois(300, 0.9), kalimba(76, 0.5, 0.6)), 0.8)
    ecrire("cibles", reverb(arpege([74, 78, 81, 86], 0.09), 0.8, 0.25), 0.75)
    tr = mixer(pied(1.0), solenoide(0.3, 62, 0.6))
    place(tr, goutte(520, 170, 0.16) * 0.8, 0.05)
    ecrire("trou", tr, 0.85)
    ecrire("rampe", reverb(mixer(arpege([62, 69, 74, 78, 81], 0.055, 0.7, piano, 0.5), papier(0.35, 0.25)), 0.8, 0.25), 0.7)
    ecrire("kickback", mixer(solenoide(0.35, 70, 1.0), goutte(180, 720, 0.22) * 0.6), 0.85)
    re = silence(1.4)
    place(re, papier(0.45, 0.8, 500, 5000), 0.0)
    place(re, arpege([66, 69, 74, 78], 0.08, 0.8, kalimba, 0.6), 0.35)
    ecrire("reinjection", reverb(re, 0.9, 0.25), 0.7)
    ecrire("idee", reverb(mixer(tintement(1760, 1.2, 0.6), accord([74, 78, 81], 1.2, 0.5)), 1.0, 0.3), 0.8)
    d = 1.3
    t = t_(d)
    monte = sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f0 * 3.0, len(t))) / SR) * a for f0, a in ((220, 0.5), (330, 0.35), (441, 0.25)))
    monte *= (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * env(len(t), 0.25, 0.1, 0.9, 0.3, d - 0.65)
    ecrire("pensee", reverb(mixer(monte * 0.6, scintille(d, 26)), 0.9, 0.3), 0.7)
    ecrire("plume", mixer(gratte(0.55, 5), np.concatenate([silence(0.42), kalimba(81, 0.4, 0.25)])), 0.6)
    th = silence(1.5)
    n = int(0.9 * SR)
    verse = filtre(bruit(0.9), bas=2600, haut=500) * (0.6 + 0.4 * np.interp(np.arange(n), np.linspace(0, n, 30), RNG.uniform(0, 1, 30))) * env(n, 0.08, 0.1, 0.8, 0.25, 0.47)
    place(th, verse * 0.5, 0.0)
    for _ in range(22):
        f = RNG.uniform(500, 1500)
        place(th, goutte(f, f * RNG.uniform(1.3, 2.0), RNG.uniform(0.03, 0.07)) * RNG.uniform(0.15, 0.4), RNG.uniform(0.05, 0.8))
    place(th, tintement(2600, 0.5, 0.45), 0.95)
    ecrire("the", reverb(th, 0.5, 0.18), 0.7)
    gr = silence(0.9)
    for k, t0 in enumerate((0.0, 0.16, 0.30, 0.50)):
        place(gr, papier(RNG.uniform(0.08, 0.16), RNG.uniform(0.5, 0.9), 1400, 8000), t0)
    place(gr, kalimba(88, 0.4, 0.3), 0.55)
    ecrire("grue", gr, 0.65)
    ecrire("voeu", reverb(mixer(arpege([74, 76, 78, 81, 83, 86, 90], 0.11, 1.1, kalimba, 0.55), scintille(1.8, 30)), 1.3, 0.35), 0.75)
    d = 1.5
    t = t_(d)
    chute = np.cumsum(np.geomspace(1.0, 0.5, len(t))) / SR
    ra = sum(np.sin(2 * np.pi * hz(m) * chute) for m in (62, 66, 69, 74)) * 0.25 * np.exp(-t / 0.9)
    souffle = filtre(bruit(d), bas=900, haut=120) * env(len(t), 0.4, 0.2, 0.6, 0.6, 0.3) * 0.5
    ecrire("ralenti", reverb(mixer(ra, souffle), 1.0, 0.3), 0.75)
    co = silence(2.0)
    pas, t0 = 0.11, 0.0
    for k in range(10):
        place(co, kalimba(86 - k * 2 + (k % 2), 0.3, 0.5), t0)
        t0 += pas
        pas *= 0.82
    place(co, mixer(pied(0.9), accord([62, 69, 74, 78], 1.2, 0.55)), t0 + 0.08)
    place(co, tintement(1760, 0.9, 0.4), t0 + 0.28)
    ecrire("compaction", reverb(co, 0.9, 0.25), 0.8)
    ecrire("demande", reverb(mixer(papier(0.3, 0.45, 700, 5500), np.concatenate([silence(0.22), arpege([81, 86], 0.16, 0.9, kalimba, 0.6)])), 0.8, 0.28), 0.7)
    fa = silence(2.6)
    place(fa, arpege([62, 66, 69, 74, 78, 81], 0.07, 0.8, piano, 0.45), 0.0)
    place(fa, accord([62, 69, 74, 78, 81], 1.8, 0.5), 0.48)
    place(fa, tintement(2349, 1.0, 0.35), 0.52)
    ecrire("fait", reverb(fa, 1.2, 0.3), 0.8)
    ou = silence(1.2)
    place(ou, filtre(bruit(0.28), bas=700, haut=90) * env(int(0.28 * SR), 0.05, 0.1, 0.7, 0.08, 0.05) * 0.8, 0.0)
    place(ou, bois(240, 1.0), 0.27)
    place(ou, arpege([78, 83], 0.1, 0.7, kalimba, 0.55), 0.38)
    ecrire("outil", reverb(ou, 0.6, 0.2), 0.75)
    ecrire("jackpot", reverb(mixer(arpege([74, 78, 81, 86, 90], 0.07, 1.0, kalimba, 0.55), np.concatenate([silence(0.3), accord([62, 66, 69, 73], 1.2, 0.5)])), 1.1, 0.3), 0.8)
    sj = silence(3.0)
    place(sj, arpege([62, 66, 69, 74, 78, 81, 86, 90, 93], 0.055, 0.9, piano, 0.45), 0.0)
    place(sj, accord([50, 62, 66, 69, 73, 76], 2.0, 0.55), 0.52)
    place(sj, arpege([86, 90, 93, 98], 0.12, 1.0, kalimba, 0.5), 0.62)
    place(sj, scintille(1.8, 40), 0.6)
    ecrire("super_jackpot", reverb(sj, 1.4, 0.32), 0.85)
    ecrire("extra_ball", reverb(mixer(arpege([74, 81, 86], 0.13, 1.0, piano, 0.55), np.concatenate([silence(0.4), tintement(2349, 1.0, 0.4)])), 1.0, 0.3), 0.8)
    ecrire("ball_save", reverb(arpege([69, 74], 0.16, 0.8, kalimba, 0.6), 0.7, 0.25), 0.6)
    mu = silence(3.6)
    for k, (notes, t0) in enumerate((([62, 66, 69, 73], 0.0), ([67, 71, 74, 78], 0.7), ([69, 73, 76, 79], 1.4), ([62, 69, 74, 78, 81], 2.1))):
        place(mu, accord(notes, 1.4 if k == 3 else 0.75, 0.5), t0)
        place(mu, basse(notes[0] - 24, 0.7, 0.5), t0)
        place(mu, pied(0.6), t0)
        place(mu, balai(0.14, 0.4), t0 + 0.35)
    place(mu, arpege([81, 83, 86, 90, 86, 90, 93], 0.2, 0.9, kalimba, 0.5), 0.35)
    ecrire("multibille", reverb(mu, 1.2, 0.3), 0.85)
    me = silence(4.4)
    for k, (notes, t0, d_) in enumerate((([62, 66, 69, 73, 76], 0.0, 1.0), ([59, 62, 66, 69], 0.9, 1.0), ([67, 71, 74, 78], 1.8, 1.0), ([69, 74, 76, 79], 2.7, 0.9), ([62, 69, 74, 78, 81, 86], 3.4, 1.8))):
        place(me, accord(notes, d_, 0.5, 0.02), t0)
        place(me, basse(notes[0] - 24, d_ * 0.9, 0.5), t0)
    place(me, arpege([78, 81, 86, 85, 83, 81, 78, 81, 86, 90], 0.34, 1.1, kalimba, 0.55), 0.0)
    place(me, nappe([62, 69, 74, 78], 4.2, 0.5), 0.0)
    place(me, scintille(1.6, 30), 3.0)
    ecrire("merci", reverb(me, 1.5, 0.33), 0.85)
    de = silence(3.2)
    place(de, accord([50, 57, 62, 66, 69, 73], 2.6, 0.5, 0.06), 0.0)
    place(de, arpege([74, 78, 81, 86, 85, 81], 0.22, 1.0, kalimba, 0.55), 0.5)
    place(de, papier(0.4, 0.3, 700, 5500), 0.0)
    ecrire("demarrage", reverb(de, 1.3, 0.3), 0.8)
    go = silence(4.2)
    for k, (m, d_) in enumerate(((81, 0.5), (78, 0.5), (76, 0.5), (74, 0.5), (71, 0.5), (74, 1.6))):
        place(go, kalimba(m, d_ + 0.5, 0.55), k * 0.42)
    place(go, accord([55, 59, 62, 66], 1.3, 0.45, 0.03), 0.0)
    place(go, accord([57, 61, 64, 67], 1.0, 0.45, 0.03), 1.26)
    place(go, accord([50, 57, 62, 66, 69], 2.2, 0.5, 0.05), 2.1)
    ecrire("game_over", reverb(go, 1.4, 0.33), 0.8)
    pe = silence(1.7)
    place(pe, arpege([78, 74, 71, 69], 0.14, 0.8, kalimba, 0.55), 0.0)
    place(pe, papier(0.5, 0.35, 500, 4000), 0.45)
    place(pe, accord([55, 62, 66], 1.0, 0.35), 0.56)
    ecrire("bille_perdue", reverb(pe, 0.9, 0.28), 0.75)


ACCORDS = [
    (38, [54, 57, 61, 64]), (35, [54, 57, 62]), (43, [54, 59, 62]), (45, [55, 62, 64]),
    (38, [54, 57, 61, 64]), (42, [57, 61, 64]), (43, [54, 59, 62]), (45, [55, 61, 64]),
    (40, [55, 59, 62, 66]), (45, [55, 61, 64]), (42, [57, 61, 64]), (35, [54, 57, 62]),
    (43, [54, 59, 62]), (43, [58, 62, 64]), (45, [54, 57, 62]), (45, [55, 62, 64]),
]
MELODIE = [
    (0, 74, 2), (2, 78, 1), (3, 81, 3), (8, 83, 2), (10, 81, 2), (12, 78, 4),
    (16, 71, 2), (18, 74, 1), (19, 78, 3), (24, 76, 2), (26, 74, 2), (28, 76, 4),
    (32, 74, 2), (34, 78, 1), (35, 81, 3), (40, 85, 2), (42, 81, 2), (44, 76, 4),
    (48, 71, 2), (50, 74, 2), (52, 81, 3), (56, 76, 3), (60, 73, 4),
    (64, 79, 3), (67, 78, 1), (68, 76, 4), (72, 81, 2), (74, 79, 2), (76, 76, 4),
    (80, 78, 3), (83, 76, 1), (84, 73, 4), (88, 74, 2), (90, 78, 2), (92, 83, 4),
    (96, 83, 2), (98, 81, 2), (100, 79, 2), (102, 74, 2), (104, 82, 3), (107, 81, 1), (108, 79, 4),
    (112, 78, 4), (116, 76, 2), (118, 74, 2), (120, 76, 6),
]


def musique():
    """Boucle douce en ré majeur : piano électrique, kalimba, basse ronde et balais, 16 mesures à 90 à la noire."""
    croche = 60.0 / 90.0 / 2.0
    total = 16 * 8 * croche
    o = silence(total + 3.0)
    for m, (b, notes) in enumerate(ACCORDS):
        t0 = m * 8 * croche
        place(o, nappe(notes, 8 * croche + 0.4, 0.30), t0)
        place(o, basse(b, 3.2 * croche, 0.42), t0)
        place(o, basse(b, 1.6 * croche, 0.30), t0 + 3 * croche)
        place(o, basse(b + 7 if b < 43 else b - 5, 2.6 * croche, 0.30), t0 + 5 * croche)
        for k, m_ in enumerate(notes):
            place(o, piano(m_, 4.5 * croche, 0.30), t0 + 0.014 * k)
            place(o, piano(m_, 1.8 * croche, 0.20), t0 + 3 * croche + 0.012 * k)
        if m % 2 == 1:
            for k, m_ in enumerate(notes):
                place(o, piano(m_, 1.6 * croche, 0.17), t0 + 6 * croche + 0.012 * k)
        ordre = [0, 1, 2, 1] if len(notes) == 3 else [0, 1, 2, 3]
        for k in range(8):
            if m >= 8 or k % 2 == 1:
                place(o, piano(notes[ordre[k % 4]] + 12, 1.5 * croche, 0.10 + 0.04 * (k % 4 == 0)), t0 + k * croche)
        place(o, pied(0.50), t0)
        place(o, pied(0.32), t0 + 5 * croche)
        place(o, balai(0.16, 0.20), t0 + 2 * croche)
        place(o, balai(0.20, 0.24), t0 + 6 * croche)
        for k in range(8):
            place(o, balai(0.05, 0.05 + 0.04 * (k % 2)), t0 + k * croche + (0.012 if k % 2 else 0.0))
    for k, midi, lg in MELODIE:
        if k < 64:
            place(o, kalimba(midi, lg * croche + 0.5, 0.42), k * croche)
        else:
            place(o, piano(midi + 12, lg * croche + 0.3, 0.30), k * croche)
            place(o, kalimba(midi, lg * croche + 0.4, 0.16), k * croche + 0.01)
    o = filtre(reverb(o, 1.3, 0.22), bas=9000)
    n = int(total * SR)
    queue = o[n:n + int(2.5 * SR)]
    o = o[:n]
    o[:len(queue)] += queue
    ecrire_boucle("musique", o, 0.7)


if __name__ == "__main__":
    os.makedirs(gs.SORTIE, exist_ok=True)
    sons()
    musique()
    print("Sons Claude écrits dans", gs.SORTIE)
