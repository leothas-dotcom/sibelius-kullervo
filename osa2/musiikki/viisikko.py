r"""Viiden äänen kuvio (sekstoli, jonka kuudes nuotti on tauko) äänestä: .venv\Scripts\python.exe osa2\musiikki\viisikko.py

Lukee   build/berglund1970_osa2/soundtrack.wav, annotations/ajat_berglund1970_osa2.json
Kirjoittaa annotations/viisikot_berglund1970_osa2.json (GENEROITU): pitkän äänen alku, viiden lyönnin hetket, soittaja
Kuvio on toistettu sävel, joten sävelkorkeus ei muutu: haetaan voiman aaltoa, jossa on viisi tasaista huippua ja kuudennen kohdalla kuoppa. Jokainen sointikaista tutkitaan erikseen, koska kuvio on usein yhden soitinryhmän ja muu orkesteri soi sen päällä."""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import fftconvolve, find_peaks

J = Path(__file__).resolve().parents[2]
SR, H = 22050, 110
F = SR / H
VALIT = np.arange(.135, .235, .005)


def kaistat():
    x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=SR, mono=True)
    S = librosa.feature.melspectrogram(y=x, sr=SR, n_fft=1024, hop_length=H, n_mels=48, fmin=90, fmax=9000)
    L = gaussian_filter1d(10 * np.log10(S + 1e-7), 2.0, axis=1)
    return L - gaussian_filter1d(L, .30 * F, axis=1)


def malli(v):
    """Viisi huippua välein v, laaksot niiden välissä, kuudennen kohdalla kuoppa."""
    t = np.arange(-.35 * v, 6.15 * v, 1 / F)
    m = np.where(t < 4.6 * v, np.cos(2 * np.pi * (t / v - .22)), -.8)
    return m - m.mean()


def haku(X):
    """Normalisoitu vastaavuus joka hetkelle: (piste, väli, vahvimmat kaistat)."""
    n = X.shape[1]; best = np.zeros(n); vali = np.zeros(n); reki = np.zeros(n, int)
    C1, C2 = np.cumsum(np.pad(X, ((0, 0), (1, 0))), 1), np.cumsum(np.pad(X ** 2, ((0, 0), (1, 0))), 1)
    for v in VALIT:
        m = malli(v); m = m / np.linalg.norm(m); k, e0 = len(m), int(.35 * v * F)
        c = fftconvolve(X, m[None, ::-1], mode="valid", axes=1)
        ka = (C1[:, k:] - C1[:, :-k]) / k; e = np.sqrt(np.maximum(C2[:, k:] - C2[:, :-k] - k * ka ** 2, 1e-9))
        r = np.maximum(c / e, 0) * np.clip(e / np.sqrt(k) / .7, 0, 1)
        o = np.argpartition(r, -12, axis=0)[-12:]; q = np.take_along_axis(r, o, 0).mean(0)
        t = np.arange(len(q)) + e0; ok = (t < n); u = q[ok] > best[t[ok]]
        w = t[ok][u]; best[w] = q[ok][u]; vali[w] = v; reki[w] = np.sort(o, axis=0)[6][ok][u]
    return best, vali, reki


if __name__ == "__main__":
    X = kaistat(); A = json.load(open(J / "annotations/ajat_berglund1970_osa2.json", encoding="utf8"))
    f = librosa.mel_frequencies(50, fmin=90, fmax=9000)[1:-1]
    b, v, k = haku(X); raja = float(sys.argv[1]) if len(sys.argv) > 1 else .62
    p, _ = find_peaks(b, height=raja, distance=int(1.3 * F))
    nimet = sorted((q["t"], n) for n, q in A["ajat"].items()); ed = None
    print(f"tausta: mediaani {np.median(b):.2f}, 99 % {np.percentile(b, 99):.2f}; yli {raja}: {len(p)}")
    for i in p:
        t = i / F; n = [q for a, q in nimet if a <= t + .1]; n = n[-1] if n else "-"
        if n != ed: print(f"\n{n}: ", end=""); ed = n
        print(f"{int(t//60)}:{t%60:05.2f}({v[i]:.3f},{b[i]:.2f},{f[k[i]]:.0f}Hz)", end="  ")
    print()
    ulos = []                                                                                 # luettelo runko.json:ssa on katsottu silmällä; tässä se tarkennetaan ääneen
    for pit, viisi, kuka, per in json.load(open(Path(__file__).with_name("runko.json"), encoding="utf8"))["viisikot"]:
        if viisi is None:
            ulos.append(dict(pitka=pit, lyonnit=[], kuka=kuka, peruste=per, varmuus=None)); continue
        w = np.arange(int((viisi - .15) * F), int((viisi + .15) * F)); i = w[int(b[w].argmax())]; hyva = b[i] > .50
        t0, vv = (i / F, float(v[i])) if hyva else (viisi, .155)
        ulos.append(dict(pitka=pit, lyonnit=[round(t0 + j * vv, 3) for j in range(5)], kuka=kuka, peruste=per, varmuus=round(float(b[i]), 2)))
    print(f"viisikoita {len(ulos)}, äänestä tarkennettu {sum((q['varmuus'] or 0) > .5 for q in ulos)}, väli keskimäärin {np.mean([q['lyonnit'][1] - q['lyonnit'][0] for q in ulos if (q['varmuus'] or 0) > .5]):.3f} s")
    json.dump(dict(huom="GENEROITU (osa2/musiikki/viisikko.py): pitkän äänen alku, viiden lyönnin hetket, soittaja, peruste. varmuus alle 0.5 = aika arvioitu tahdista", viisikot=ulos), open(J / "annotations/viisikot_berglund1970_osa2.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
