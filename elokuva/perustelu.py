"""perustelu.py ruutukansio [levytys]: ohjaako musiikki kuvaa? Mitataan renderöidyistä ruuduista molempiin suuntiin.
(1) Jokainen iso muutos musiikissa (annotations/draama_*.json): muuttuuko kuva samalla hetkellä?  (2) Jokainen iso muutos kuvassa: onko sille syy musiikissa?  (3) Kulkeeko kuvan liike äänen voiman mukana?"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D, LEV = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else __import__("levytys").LEV
L = json.load(open(D / "otokset.json"))
DR = json.load(open(f"annotations/draama_{LEV}.json", encoding="utf8"))
IS = json.load(open(f"annotations/iskut_{LEV}.json", encoding="utf8"))
m_ = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"

t, X, nimet = [], [], []
for n, t0, t1 in L:
    for f in sorted((D / n).glob("*.jpg")) if (D / n).exists() else []:
        t.append(t0 + int(f.stem) / 24)
        X.append(cv2.resize(cv2.imread(str(f)), (96, 54), interpolation=cv2.INTER_AREA).astype(np.float32))
        nimet.append(n)
t, X = np.array(t), np.array(X)
j = np.argsort(t)
t, X, nimet = t[j], X[j], [nimet[i] for i in j]
dt = np.median(np.diff(t))
leik = [i for i in range(1, len(t)) if nimet[i] != nimet[i - 1]]
ero = np.r_[0, np.abs(np.diff(X, axis=0)).mean((1, 2, 3))]                     # liike ja välähdykset ruudusta toiseen
liike = ero.copy()
for i in leik:
    liike[i] = liike[min(i + 1, len(t) - 1)]
w = max(2, int(round(.5 / dt)))
tila = np.array([np.abs(X[i:i + w].mean(0) - X[max(0, i - w):i].mean(0)).mean() if 0 < i < len(t) - 1 else 0 for i in range(len(t))])       # kuinka eri näköinen kuva on ennen ja jälkeen
hyppy = np.array([ero[i] - np.median(ero[max(0, i - w):i + w + 1]) for i in range(len(t))])                                          # äkillinen tapahtuma
sija = lambda v, x: float((v < x).mean())

a = [q for q in DR["ankkurit"] if t[0] < q["t"] < t[-1] and q["muutos"] >= .18]
print(f"{len(t)} ruutua, {m_(t[0])}-{m_(t[-1])}, väli {dt:.3f} s")
print("\n(1) MUSIIKKI -> KUVA: musiikin muutos 0-1, kuvan muutoksen sija koko jaksossa 0-1")
heikot = []
for q in a:
    i = np.flatnonzero(np.abs(t - q["t"]) <= .22)
    if not len(i):
        continue
    s, h = sija(tila, tila[i].max()), sija(hyppy, hyppy[i].max())
    l = any(abs(t[k] - q["t"]) < .22 for k in leik)
    ok = max(s, h) > .80
    if not ok:
        heikot.append(q["nimi"])
    print(f"  {m_(q['t'])} {q['nimi']:22s} musiikki {q['muutos']:.2f}  kuva {max(s, h):.2f} {'leikkaus' if l else '        '} {'' if ok else '<-- EI NÄY'}")
print("  näkymättä:", heikot or "ei yhtään")

syyt = sorted([(q["t"], q["nimi"]) for q in DR["ankkurit"]] + [(x, "isku") for x, v in IS["isot"]] + [(v, f"tahti {k}") for k, v in IS["puolitahdit"].items() if float(k) == int(float(k))])
st = np.array([x for x, _ in syyt])
print("\n(2) KUVA -> MUSIIKKI: suurimmat äkilliset tapahtumat kuvassa ja lähin syy")
raja, huiput = np.percentile(hyppy, 97), []
for i in np.argsort(-hyppy):
    if hyppy[i] < max(raja, .6):
        break
    if all(abs(t[i] - t[k]) > .4 for k in huiput):
        huiput.append(i)
ilman = []
for i in sorted(huiput):
    k = int(np.abs(st - t[i]).argmin())
    e = t[i] - st[k]
    if abs(e) > .15:
        ilman.append((m_(t[i]), nimet[i]))
    print(f"  {m_(t[i])} {nimet[i]:5s} voima {hyppy[i]:5.1f}  {'leikkaus ' if i in leik else ''}<- {syyt[k][1]} ({1000 * e:+.0f} ms){'  <-- EI SYYTÄ' if abs(e) > .15 else ''}")
print("  ilman syytä:", ilman or "ei yhtään")

v = np.interp(t, np.arange(len(DR["kayra"]["voima"])) * .5, DR["kayra"]["voima"])
g = lambda x, s: np.convolve(np.pad(x, 3 * s, mode="edge"), np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2) / np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2).sum(), "valid")
s = int(1.0 / dt)
print(f"\n(3) kuvan liike ja äänen voima kulkevat yhdessä: korrelaatio {np.corrcoef(g(np.log(liike + .2), s), g(v, s))[0, 1]:.2f} (1 = täysin, 0 = ei lainkaan)")
print("    otoksen liike / voima dB:", " · ".join(f"{n} {liike[[k for k, x in enumerate(nimet) if x == n]].mean():.1f}/{v[[k for k, x in enumerate(nimet) if x == n]].mean():.0f}" for n, *_ in L if n in nimet))
