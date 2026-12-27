"""Jousten näppäykset äänestä: nappaykset.py <levytys>  -> annotations/iskut_<levytys>.json, avain "nappaykset" [[hetki, voima 0..1]].
Pizzicatot (t. 300-316) tulevat tasaisesti kolme tahdissa (~0,49 s). Pelkkä aksenttien haku löysi niitä kaksinkertaisen määrän (puhaltimien alukkeet ja huojunta mukana), ja vedenrenkaat syntyivät väärillä hetkillä (Niko 27.12.2026).
Siksi haetaan vahvin selvä näppäys ja kuljetaan siitä molempiin suuntiin sykkeen askelin: jokainen hetki tarkennetaan äänen omaan alukkeeseen (tarkkuus 5 ms). Heikko näppäys, jolla ei ole omaa huippua, jää pois."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import stft

J = Path(__file__).resolve().parent.parent


def alukkeet(ääni, t0, t1, lo=100, hi=4000, sr=24000, hop=60):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", str(ääni), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    f, t, Z = stft(np.frombuffer(r, np.float32), sr, nperseg=1024, noverlap=1024 - hop, boundary=None, padded=False)
    P = np.log1p(400 * np.abs(Z))[(f >= lo) & (f < hi)]
    k = 8
    o = np.r_[np.zeros(k), np.maximum(P[:, k:] - P[:, :-k], 0).mean(0)]
    o = gaussian_filter1d(o, 2.0)
    o = np.maximum(o - median_filter(o, 241), 0)
    return t + t0 - k * hop / sr / 2, o


def jono(t, o, a, b, vali, ikkuna=.085):
    """Tasavälinen näppäysjono: siemen = vahvin huippu, siitä askelin molempiin suuntiin."""
    m = (t >= a) & (t <= b)
    s = np.where(m)[0][np.argmax(o[m])]
    ulos = {round(float(t[s]), 3): float(o[s])}
    for su in (1, -1):
        p, v = float(t[s]), vali
        while True:
            e = p + su * v
            if not a - .02 <= e <= b + .02:
                break
            w = np.where(np.abs(t - e) < ikkuna)[0]
            q = o[w] * np.exp(-((t[w] - e) / .05) ** 2)
            i = w[np.argmax(q)]
            tuki = o[i] > .10 * np.percentile(o[m], 99.5)
            n = float(t[i]) if tuki else e
            if tuki:
                ulos[round(n, 3)] = float(o[i])
            v = .85 * v + .15 * np.clip(abs(n - p), vali * .85, vali * 1.15)
            p = n
    h = sorted(ulos.items())
    y = np.array([q[1] for q in h])
    y = np.clip(y / np.percentile(y, 90), .15, 1.3) / 1.3
    return [[k, round(float(w), 2)] for (k, _), w in zip(h, y)]


if __name__ == "__main__":
    lev = sys.argv[1]
    ä = J / "build" / lev / "soundtrack.wav"
    A = json.load(open(J / f"annotations/ajat_{lev}.json", encoding="utf-8"))
    T = {float(k): v for k, v in A["tahdit"].items()} if isinstance(A["tahdit"], dict) else {i + 1.0: v for i, v in enumerate(A["tahdit"])}
    a, b = T[300.0], A["ajat"]["pizzicatot_loppu"]["t"]
    t, o = alukkeet(ä, a - 2, b + 3)
    N = jono(t, o, a - .1, b + .15, float(np.median(np.diff([T[k] for k in sorted(T) if 300 <= k <= 316]))) / 3)
    p = J / f"annotations/iskut_{lev}.json"
    d = json.load(open(p, encoding="utf-8"))
    d["nappaykset"] = N
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    v = np.diff([q[0] for q in N])
    print(len(N), "näppäystä, väli", np.round(v, 2).tolist())
    print([(q[0], q[1]) for q in N])
