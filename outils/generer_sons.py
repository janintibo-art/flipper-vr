import os
import wave
import numpy as np

SR = 32000
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "assets", "sons")
RNG = np.random.default_rng(42)


def t_(duree):
    return np.arange(int(duree * SR)) / SR


def env(n, a=0.002, d=0.1, s=0.0, r=0.0, duree_s=0.0):
    na, nd, ns, nr = int(a * SR), int(d * SR), int(duree_s * SR), int(r * SR)
    e = np.concatenate([np.linspace(0, 1, max(na, 1)), np.linspace(1, s, max(nd, 1)), np.full(ns, s), np.linspace(s, 0, max(nr, 1))])
    if len(e) < n:
        e = np.concatenate([e, np.zeros(n - len(e))])
    return e[:n]


def decroit(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def sinus(f, duree, phase=0.0):
    t = t_(duree)
    if np.isscalar(f):
        return np.sin(2 * np.pi * f * t + phase)
    return np.sin(2 * np.pi * np.cumsum(f) / SR + phase)


def scie(f, duree):
    t = t_(duree)
    ph = np.cumsum(np.full(len(t), f) if np.isscalar(f) else f) / SR
    return 2.0 * (ph % 1.0) - 1.0


def carre(f, duree, rapport=0.5):
    t = t_(duree)
    ph = np.cumsum(np.full(len(t), f) if np.isscalar(f) else f) / SR
    return np.where((ph % 1.0) < rapport, 1.0, -1.0)


def bruit(duree):
    return RNG.uniform(-1, 1, int(duree * SR))


def filtre(x, bas=None, haut=None):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if bas is not None:
        g *= 1 / np.sqrt(1 + (f / bas) ** 4)
    if haut is not None:
        g *= 1 / np.sqrt(1 + (haut / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X * g, len(x))


def mixer(*pistes):
    n = max(len(p) for p in pistes)
    out = np.zeros(n)
    for p in pistes:
        out[:len(p)] += p
    return out


def place(buf, x, debut):
    i = int(debut * SR)
    fin = min(len(buf), i + len(x))
    buf[i:fin] += x[:fin - i]


def echo(x, retard=0.12, gain=0.35, n=4):
    out = np.concatenate([x, np.zeros(int(retard * SR * n))])
    for k in range(1, n + 1):
        i = int(retard * SR * k)
        out[i:i + len(x)] += x * gain ** k
    return out


def reverb(x, duree=0.8, mix=0.25):
    ir_n = int(duree * SR)
    ir = RNG.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR / (duree / 5))
    ir = filtre(ir, bas=6000)
    n = len(x) + ir_n
    y = np.fft.irfft(np.fft.rfft(x, n * 2) * np.fft.rfft(ir, n * 2), n * 2)[:n]
    y = y / (np.max(np.abs(y)) + 1e-9) * np.max(np.abs(x))
    out = np.concatenate([x, np.zeros(ir_n)]) * (1 - mix) + y * mix
    return out


def normaliser(x, crete=0.9):
    m = np.max(np.abs(x))
    return x / m * crete if m > 0 else x


def ecrire(nom, x, crete=0.9):
    x = normaliser(x, crete)
    fondu = min(len(x), int(0.004 * SR))
    x[-fondu:] *= np.linspace(1, 0, fondu)
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(SORTIE, nom + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def ecrire_boucle(nom, x, crete=0.8):
    x = normaliser(x, crete)
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(SORTIE, nom + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def solenoide(duree=0.25, grave=85, force=1.0, metal=(1750, 3100)):
    n = int(duree * SR)
    choc = sinus(grave * (1 + 0.6 * decroit(n, 0.01)), duree) * decroit(n, 0.045)
    clic = filtre(bruit(duree), bas=6500, haut=1800) * decroit(n, 0.006)
    ring = sum(sinus(f, duree) * decroit(n, 0.05 + 0.02 * i) * 0.25 for i, f in enumerate(metal))
    return (choc * 1.0 + clic * 0.9 + ring * 0.5) * force


def cloche(freqs, duree, tau=0.35):
    n = int(duree * SR)
    x = np.zeros(n)
    for i, f in enumerate(freqs):
        x += sinus(f, duree) * decroit(n, tau) / (1 + i * 0.5)
        x += sinus(f * 2.76, duree) * decroit(n, tau * 0.3) * 0.25
    return x


def note(f, duree, forme="carre", a=0.005, d=0.1, s=0.6, r=0.08):
    n = int(duree * SR)
    if forme == "carre":
        o = carre(f, duree, 0.3) * 0.6 + carre(f * 1.005, duree, 0.5) * 0.4
    elif forme == "scie":
        o = scie(f, duree) * 0.6 + scie(f * 1.007, duree) * 0.4
    else:
        o = sinus(f, duree)
    return o * env(n, a, d, s, r, max(0.0, duree - a - d - r))


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def arpege(notes, pas, duree_note, forme="carre", total=None):
    total = total or pas * len(notes) + duree_note
    buf = np.zeros(int(total * SR))
    for i, m in enumerate(notes):
        place(buf, note(hz(m), duree_note, forme), i * pas)
    return buf


def sons_mecaniques():
    ecrire("batte_haut", solenoide(0.28, 95, 1.0))
    ecrire("batte_bas", solenoide(0.16, 70, 0.6, (1200, 2300)), 0.6)
    b = mixer(solenoide(0.5, 80, 1.0, (1500, 2600)), cloche([988, 1480], 0.5, 0.18) * 0.5)
    ecrire("bumper", b)
    ecrire("sling", mixer(solenoide(0.22, 110, 1.0, (2200, 3600)), filtre(bruit(0.05), bas=3000) * decroit(int(0.05 * SR), 0.01) * 0.6))
    n = int(0.18 * SR)
    cible = sinus(180 * (1 + decroit(n, 0.01)), 0.18) * decroit(n, 0.03) + filtre(bruit(0.18), bas=5000, haut=1500) * decroit(n, 0.004) * 0.8
    ecrire("cible", cible, 0.8)
    n = int(0.5 * SR)
    f = 520 * np.exp(-np.arange(n) / SR / 0.25) + 160
    ressort = sinus(f * (1 + 0.04 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)), 0.5) * decroit(n, 0.15) * 0.5
    lanceur = mixer(filtre(bruit(0.5), bas=3000, haut=300) * decroit(n, 0.03), ressort, solenoide(0.3, 70, 0.6))
    ecrire("lanceur", lanceur)
    n = int(0.45 * SR)
    chute = sinus(140 * (1 + 0.4 * decroit(n, 0.02)), 0.45) * decroit(n, 0.06)
    rattle = np.zeros(n)
    for k, ti in enumerate([0.0, 0.05, 0.085, 0.11, 0.13]):
        place(rattle, filtre(bruit(0.03), bas=4000, haut=900) * decroit(int(0.03 * SR), 0.006) * (0.9 - k * 0.15), ti)
    ecrire("trou", mixer(chute, rattle), 0.8)
    ecrire("ejection", mixer(solenoide(0.35, 75, 1.0, (1300, 2100)), filtre(bruit(0.1), bas=2000) * decroit(int(0.1 * SR), 0.02) * 0.4))
    n = int(0.03 * SR)
    ecrire("spinner", filtre(bruit(0.03), bas=7000, haut=2500) * decroit(n, 0.004) + sinus(2600, 0.03) * decroit(n, 0.006) * 0.4, 0.5)
    n = int(0.12 * SR)
    ecrire("couloir", sinus(1900, 0.12) * decroit(n, 0.03) * 0.6 + filtre(bruit(0.12), bas=6000, haut=2000) * decroit(n, 0.003), 0.55)
    d = 2.0
    n = int(d * SR)
    br = np.cumsum(RNG.normal(0, 1, n))
    br = br - np.convolve(br, np.ones(800) / 800, mode="same")
    roul = filtre(br, bas=900, haut=60)
    roul += filtre(bruit(d), bas=3500, haut=1200) * 0.15
    roul *= 1 + 0.25 * np.sin(2 * np.pi * 7 * np.arange(n) / SR)
    fondu = int(0.05 * SR)
    roul[:fondu] = roul[:fondu] * np.linspace(0, 1, fondu) + roul[-fondu:] * np.linspace(1, 0, fondu)
    roul = roul[:n - fondu]
    ecrire_boucle("roulement", roul, 0.7)


def sons_jeu():
    n = int(0.9 * SR)
    sweep = filtre(bruit(0.9), bas=5000, haut=400) * env(n, 0.4, 0.1, 0.4, 0.4)
    ram = mixer(sweep * 0.4, np.concatenate([np.zeros(int(0.35 * SR)), arpege([76, 79, 83, 88], 0.07, 0.2, "carre")]) * 0.6)
    ecrire("rampe", echo(ram, 0.11, 0.3, 3))
    ecrire("lock", reverb(echo(arpege([60, 64, 67, 72, 76], 0.08, 0.25, "carre"), 0.12, 0.35, 3), 0.8, 0.2))
    mb = np.zeros(int(2.6 * SR))
    for i, accord in enumerate([[57, 64, 69, 72], [57, 64, 69, 72], [60, 67, 72, 76], [62, 69, 74, 78]]):
        for m in accord:
            place(mb, note(hz(m), 0.22 if i < 3 else 1.2, "scie", d=0.08, s=0.7, r=0.2) * 0.3, [0, 0.25, 0.5, 0.85][i])
    n = len(mb)
    montee = filtre(bruit(2.6), bas=6000, haut=800) * env(n, 0.8, 0.1, 0.0, 0.0) * 0.4
    place(mb, arpege([81, 84, 88, 93, 96, 100], 0.05, 0.15, "carre") * 0.4, 0.85)
    ecrire("multibille", reverb(mixer(mb, montee, solenoide(2.6, 60, 0.8)), 1.2, 0.3))
    jp = np.zeros(int(2.2 * SR))
    for m in [57, 64, 69, 73, 76, 81]:
        place(jp, note(hz(m), 1.6, "scie", d=0.2, s=0.6, r=0.5) * 0.25, 0.0)
    for k in range(14):
        place(jp, cloche([hz(84 + (k * 5) % 12)], 0.4, 0.12) * 0.25, 0.1 + k * 0.08)
    ecrire("jackpot", reverb(mixer(jp, solenoide(1.0, 55, 1.0)), 1.2, 0.3))
    n = int(1.2 * SR)
    f = 600 * np.exp(-np.arange(n) / SR / 0.6) + 80
    ecrire("bille_perdue", reverb(scie(f, 1.2) * env(n, 0.01, 0.2, 0.6, 0.6, 0.4) * 0.5, 0.8, 0.25))
    ecrire("extra_ball", reverb(echo(arpege([72, 76, 79, 84, 88, 91, 96], 0.06, 0.25, "carre"), 0.1, 0.4, 3), 1.0, 0.25))
    ecrire("ball_save", echo(arpege([79, 84, 79, 84], 0.1, 0.12, "carre"), 0.1, 0.3, 2))
    ecrire("demarrage", reverb(mixer(arpege([57, 60, 64, 69, 72, 76, 81], 0.09, 0.3, "scie"), np.concatenate([np.zeros(int(0.63 * SR)), note(hz(69), 0.9, "scie", d=0.2, s=0.5, r=0.4)]) * 0.5), 1.0, 0.25))
    ecrire("cibles", echo(arpege([67, 71, 74, 79], 0.06, 0.18, "carre"), 0.1, 0.35, 3))
    ecrire("game_over", reverb(arpege([69, 67, 64, 60, 57], 0.22, 0.4, "scie"), 1.2, 0.3))
    n = int(0.08 * SR)
    ecrire("bonus_tick", sinus(1320, 0.08) * decroit(n, 0.02), 0.5)


def musique():
    bpm = 118
    temps = 60 / bpm
    mesures = 8
    duree = mesures * 4 * temps
    buf = np.zeros(int(duree * SR))
    accords = [(57, [57, 60, 64]), (53, [53, 57, 60]), (60, [60, 64, 67]), (55, [55, 59, 62])]
    for m in range(mesures):
        racine, acc = accords[(m // 2) % 4]
        t0 = m * 4 * temps
        for k in range(8):
            f = hz(racine - 24 + (12 if k % 2 else 0))
            b = scie(f, temps / 2) * env(int(temps / 2 * SR), 0.005, 0.12, 0.3, 0.05)
            place(buf, filtre(b, bas=900) * 0.32, t0 + k * temps / 2)
        pad = sum(note(hz(n + 12), 4 * temps, "scie", a=0.3, d=0.5, s=0.6, r=0.6) for n in acc)
        place(buf, filtre(pad, bas=1800) * 0.12, t0)
        for k in range(16):
            n_ = acc[k % 3] + 24 + (12 if k % 8 == 7 else 0)
            place(buf, filtre(note(hz(n_), temps / 4, "carre", a=0.002, d=0.06, s=0.2, r=0.03), bas=4000) * 0.07, t0 + k * temps / 4)
        for k in range(4):
            nk = int(0.3 * SR)
            kick = sinus(50 + 110 * decroit(nk, 0.03), 0.3) * decroit(nk, 0.12)
            place(buf, kick * 0.55, t0 + k * temps)
            if k % 2 == 1:
                ns = int(0.25 * SR)
                snare = filtre(bruit(0.25), bas=7000, haut=900) * decroit(ns, 0.07) + sinus(190, 0.25) * decroit(ns, 0.05) * 0.5
                place(buf, snare * 0.3, t0 + k * temps)
            for h in range(2):
                nh = int(0.05 * SR)
                place(buf, filtre(bruit(0.05), haut=7000) * decroit(nh, 0.012) * 0.12, t0 + k * temps + h * temps / 2 + temps / 4)
    if True:
        melodie = [69, 72, 76, 74, 72, 69, 67, 69, 65, 69, 72, 74, 76, 74, 72, 67]
        for i, m in enumerate(melodie):
            place(buf, filtre(note(hz(m + 12), temps * 1.8, "scie", a=0.01, d=0.2, s=0.5, r=0.3), bas=3000) * 0.10, 4 * 4 * temps + i * temps)
    queue = int(1.5 * SR)
    wet = reverb(buf, 1.5, 0.22)
    out = wet[:len(buf)].copy()
    out[:queue] += wet[len(buf):len(buf) + queue]
    ecrire_boucle("musique", out, 0.75)


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    sons_mecaniques()
    sons_jeu()
    musique()
    for f in sorted(os.listdir(SORTIE)):
        print(f, os.path.getsize(os.path.join(SORTIE, f)))
