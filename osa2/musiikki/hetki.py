r"""Tarkka hetki äänestä: missä ääni alkaa ja kuinka paljon voima muuttuu.  .venv\Scripts\python.exe osa2\musiikki\hetki.py 402.5 5:47 ...   (sekunteja tai min:s; ikkuna=0.7 muuttaa hakua)
Piirteet lasketaan kerran (build/berglund1970_osa2/hetki.npz, 5,8 ms:n välein): voima dB ja 48 sävelkaistan nousut. aluke = kohta, jossa nousevien kaistojen voima ylittää puolet matkastaan; terävyys kertoo, onko se isku (yli 1) vai liuku (alle 0,5).
hetket(t, ikkuna) -> [(aika, vahvuus, terävyys ms)], voimat(t) -> dB ennen, jälkeen, huippu."""
import json
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]; F = J / "build/berglund1970_osa2/hetki.npz"; SR, HOP = 22050, 128; DT = HOP / SR
_d = {}


def piirteet():
    if _d: return _d
    if not F.exists():
        import librosa
        x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=SR); n = 1 + len(x) // HOP; mel = []; ker = librosa.filters.mel(sr=SR, n_fft=1024, n_mels=48, fmin=55, fmax=9000).astype(np.float32)
        for a in range(0, len(x), HOP * 8192): b = x[max(0, a - 512):a + HOP * 8192 + 512]; b = np.pad(b, (512 - min(a, 512), 0)); S = np.abs(librosa.stft(b, n_fft=1024, hop_length=HOP, center=False)) ** 2; mel.append((ker @ S)[:, :8192].astype(np.float32))      # paloina, ettei muisti kulu
        M = np.concatenate(mel, 1)[:, :n]; v = np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(441) / 441, "same"))[::HOP][:M.shape[1]]; np.savez(F, mel=(10 * np.log10(M + 1e-7)).astype(np.float16), voima=(20 * np.log10(v + 1e-6)).astype(np.float32))
    z = np.load(F); m = z["mel"].astype(np.float32); k = np.exp(-.5 * (np.arange(-3, 4) / 1.3) ** 2); k /= k.sum(); m = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, m); L = 5; d = np.zeros_like(m); d[:, L:-L] = m[:, 2 * L:] - m[:, :-2 * L]; lattia = np.percentile(m, 20, axis=1, keepdims=True)
    f = (np.clip(d, 0, 18) * (m > lattia + 6)).mean(0); _d.update(mel=m, flux=f, voima=z["voima"], taso=np.median(f)); return _d


def hetket(t, ikkuna=.7, n=4):
    """Selvimmät alukkeet hetken t ympäriltä, vahvin ensin: (aika, vahvuus, nousun kesto ms)."""
    p = piirteet(); f = p["flux"]; a, b = max(1, int((t - ikkuna) / DT)), min(len(f) - 1, int((t + ikkuna) / DT)); i = np.arange(a, b); h = i[(f[i] > f[i - 1]) & (f[i] >= f[i + 1])]; o = []
    for q in h[np.argsort(-f[h])]:
        if all(abs(q - r) * DT > .05 for r, *_ in o): o.append((q, float(f[q])))
        if len(o) >= n: break
    R = []
    for q, v in o:
        kai = p["mel"][:, max(0, q - 14):q + 15]; no = kai[:, 14:].max(1) - kai[:, :15].min(1); w = no > max(4, np.percentile(no, 70)); s = kai[w].mean(0) if w.any() else kai.mean(0); lo, hi = s[:15].min(), s[14:].max(); y = np.flatnonzero((s[:-1] < (lo + hi) / 2) & (s[1:] >= (lo + hi) / 2)); c = y[np.abs(y - 14).argmin()] if len(y) else 14; y1, y9 = (np.flatnonzero(s >= lo + u * (hi - lo)) for u in (.15, .85)); kesto = (y9[y9 >= c][0] - y1[y1 <= c][0]) * DT * 1000 if len(y9[y9 >= c]) and len(y1[y1 <= c]) else 0
        R.append((round((max(0, q - 14) + c + .5) * DT, 3), round(v / (p["taso"] + 1e-6), 1), int(kesto)))
    return R


def voimat(t, ennen=.35, jalkeen=.35):
    v = piirteet()["voima"]; m = lambda a, b: float(10 * np.log10(np.mean(10 ** (v[max(0, int(a / DT)):max(1, int(b / DT))] / 10)) + 1e-12)); return round(m(t - ennen, t - .03), 1), round(m(t + .02, t + jalkeen), 1), round(float(v[int(max(0, t - .1) / DT):int((t + 1) / DT)].max()), 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); ik = .7
    for a in sys.argv[1:]:
        if a.startswith("ikkuna="): ik = float(a[7:]); continue
        t = sum(float(x.replace(",", ".")) * 60 ** i for i, x in enumerate(reversed(a.split(":")))); e, j, h = voimat(t); print(f"{a} = {t:.2f} s: voima ennen {e} dB, jälkeen {j} dB, huippu sekunnin sisällä {h} dB; alukkeet " + ", ".join(f"{x:.2f} (vahvuus {v}, nousu {k} ms)" for x, v, k in hetket(t, ik)))
