"""ajoitus.py video.mp4 ruutukansio [valokerros]. Mitataan valmiista videosta, ei koodin luvuista:
(1) ääni verrattuna alkuperäiseen, (2) leikkaukset verrattuna äänestä mitattuihin aikoihin, (3) mikä ruutu oikeasti syttyy joka polkaisulla ja iskulla, (4) milloin rengas näkyy, (5) välkkyykö kuva iskujen välissä.
Aikaleimat ovat musiikin aikaa: videon alun hiljaisuus vähennetään."""
import json
import subprocess
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import fftconvolve

sys.stdout.reconfigure(encoding="utf-8")
V, D = sys.argv[1], sys.argv[2]
L = json.load(open(D + "/otokset.json"))
A = json.load(open("annotations/ajat_kullervo1.json", encoding="utf8"))
I = json.load(open("annotations/iskut_kullervo1.json", encoding="utf8"))
T, P, ISOT = A["ajat"], {float(k): v for k, v in I["puolitahdit"].items()}, [x for x in I["isot"] if 25 < x[0] < 66]
A0 = -L[0][1]                                                       # hiljaisuus ennen musiikkia


def aani(f, *t):
    r = subprocess.run(["ffmpeg", "-v", "error", *t, "-i", f, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32)


a, b = aani(V), aani("build/kullervo1/soundtrack.wav", "-t", "70")
i0 = int((25 + A0) * 22050)
c = fftconvolve(b, a[i0:i0 + 22050 * 20][::-1], "valid")
print("ääni siirtynyt %.1f ms, hiljaisuus alussa %.2f s, sen taso %.6f" % ((np.argmax(c) - 25 * 22050) / 22.05, A0, np.abs(a[:int(max(0, A0 - .1) * 22050)]).max() if A0 > .1 else 0))
W, H = 480, 270
r = subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
X = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
n = len(X)
t = np.arange(n) / 24 - A0
d = np.array([np.abs(X[i + 1, ::3, ::3].astype(np.int16) - X[i, ::3, ::3]).mean() for i in range(n - 1)])
print("ruutuja", n, "kesto %.2f" % (n / 24))
merkit = {**{k: v["t"] for k, v in T.items()}, **{f"tahti {k:g}": v for k, v in P.items()}}
for nm, t0, _ in L[1:]:
    i = int(round((t0 + A0) * 24)); j = max(range(i - 12, i + 12), key=lambda q: d[q - 1]); m = min(merkit.items(), key=lambda k: abs(k[1] - t[j]))
    print(f"leikkaus {nm}: kuvassa {t[j]:6.2f}, {m[0]} {m[1]:.2f} (ero {1000 * (t[j] - m[1]):+.0f} ms)")
K = sys.argv[3] if len(sys.argv) > 3 else None
if K:                                                               # railojen oma kirkkaus: valokerros kertoo, missä pisteessä railo on, joten puut ja kameran liike eivät sotke mittaa
    import cv2
    Z = np.full(n, np.nan)
    for nm, t0, t1 in L:
        for i in range(int(round((t1 - t0) * 24))):
            f = cv2.imread(f"{K}/{nm}/{i:05d}.png", -1) if t0 > 16 else None
            j = int(round((t0 + A0) * 24)) + i
            if f is not None and j < n:
                w = cv2.resize(f[..., 2].astype(np.float32) / 65535, (W, H), interpolation=cv2.INTER_AREA)
                if w.sum() > 60:
                    Z[j] = (X[j].max(-1) * w).sum() / w.sum()
    er, ok = [], 0
    for k, v in P.items():
        i = int(round((v + A0) * 24))
        if 26.2 < v < 65.9 and (k == int(k) or k >= 22.5) and np.isfinite(Z[i - 4:i + 4]).all():
            d_ = np.diff(Z[i - 4:i + 4]); j = int(d_.argmax()) - 3
            er.append(1000 * (t[i + j] - v)); ok += d_.max() > 6
    print("railojen valo polkaisuilla: mitattu %d, syttyy selvästi %d, keskivirhe %.0f ms, yli 60 ms: %d" % (len(er), ok, np.mean(np.abs(er)), sum(abs(x) > 60 for x in er)), [round(x) for x in er])
# mikä ruutu syttyy: valon lisäys verrattuna kahteen edelliseen ruutuun, vain sinivalkoiset ja kultaiset railon pisteet
Y = np.zeros(n)
for i in range(2, n):
    q = X[i].max(-1).astype(np.int16) - np.maximum(X[i - 1].max(-1), X[i - 2].max(-1))
    Y[i] = np.maximum(q - 14, 0).mean()
leik = {int(round((x[1] + A0) * 24)) for x in L}
print("syttyminen (ruudun ero iskuun, ms; k = iskun ruutu on leikkaus):")
for nimi, lista in (("polkaisut ja tahdit", [(k, v) for k, v in P.items() if 26.2 < v < 65.9]), ("isot iskut", [(f"{x:.2f}", x) for x, _ in ISOT]), ("torven painot", [(k, P[k]) for k in (13, 15, 17)])):
    out, er = [], []
    for k, v in lista:
        i = int(round((v + A0) * 24))
        if any(abs(i - q) <= 1 for q in leik):
            out.append(f"{k}:k"); continue
        w = Y[i - 4:i + 5]; j = int(w.argmax()) - 4; e = 1000 * (t[i + j] - v)
        out.append(f"{k}:{e:+.0f}({w.max() / (np.median(Y[max(2, i - 12):i + 13]) + .02):.0f}x)"); er.append(e)
    print(" ", nimi, " ".join(out), "| keskivirhe %.0f ms, yli 60 ms: %d/%d" % (np.mean(np.abs(er)) if er else 0, sum(abs(x) > 60 for x in er), len(er)))
v = T["teema_klarinetti"]["t"]
i = int(round((v + A0) * 24))
for j in range(-3, 13):
    q = np.abs(X[i + j].astype(np.int16) - X[i + j - 1]).max(-1)
    print("rengas %+4d ms: muuttuneita pisteitä %d, kirkkain muutos %d" % (1000 * (t[i + j] - v), (q > 40).sum(), q.max())) if j in (-3, -2, -1, 0, 1, 2, 4, 8, 12) else None
m = X[:, ::2, ::2].mean((1, 2, 3))
for nm, t0, t1 in L:
    i, j = int(round((t0 + A0) * 24)), int(round((t1 + A0) * 24)); u = m[i:j]
    print(f"{nm}: kirkkauden nopea vaihtelu {(u - gaussian_filter1d(u, 6)).std():.2f}", end=" | ")
