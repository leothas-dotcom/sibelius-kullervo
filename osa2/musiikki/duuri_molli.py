"""Duuri vai molli koko osassa, äänestä mitattuna (ei nuotista). Joka puoli sekuntia lasketaan 12 sävelluokan voima ja verrataan sitä kaikkiin duuri- ja mollisointuihin; peräkkäiset samansävyiset kohdat yhdistetään.
Tulos on arvio: "varmuus" on ero parhaan duurin ja parhaan mollin välillä samassa kohdassa. .venv/Scripts/python.exe osa2/musiikki/duuri_molli.py -> duuri_molli.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]; SR = 11025; N = 8192; NI = ["C", "Cis", "D", "Dis", "E", "F", "Fis", "G", "Gis", "A", "Ais", "H"]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(J / "build/berglund1970_osa2/soundtrack.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
w = np.hanning(N); F = np.fft.rfftfreq(N, 1 / SR); midi = np.arange(40, 90); ix = [np.flatnonzero((F > 440 * 2 ** ((m - 69 - .35) / 12)) & (F < 440 * 2 ** ((m - 69 + .35) / 12))) for m in midi]
T = np.arange(0, len(x) / SR - 1, .25); C = np.zeros((len(T), 12)); V = np.zeros(len(T))
for i, t in enumerate(T):
    a = x[int(t * SR):int(t * SR) + N]
    if len(a) < N: continue
    s = np.abs(np.fft.rfft(a * w)); V[i] = 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-7)
    for m, k in zip(midi, ix): C[i, m % 12] += s[k].max() if len(k) else 0
C = np.stack([np.convolve(C[:, k], np.ones(6) / 6, "same") for k in range(12)], 1); C /= C.max(1, keepdims=True) + 1e-9
P = {(r, q): np.isin(np.arange(12), [(r + k) % 12 for k in ((0, 4, 7) if q == "duuri" else (0, 3, 7))]) for r in range(12) for q in ("duuri", "molli")}
nimi = list(P); S = np.stack([C[:, P[k]].sum(1) - 1.0 * C[:, ~P[k]].mean(1) * 3 for k in nimi], 1); du = np.array([k[1] == "duuri" for k in nimi]); R = []
for i, t in enumerate(T):
    a, b = S[i, du].max(), S[i, ~du].max(); j = int(S[i].argmax()); R.append((float(t), nimi[j], float(a - b)))
E = []
for t, (r, q), e in R:
    if E and E[-1]["sointu"] == f"{NI[r]}-{q}": E[-1]["loppu"] = round(t + .25, 2); E[-1]["_e"].append(abs(e))
    else: E.append(dict(alku=round(t, 2), loppu=round(t + .25, 2), sointu=f"{NI[r]}-{q}", _e=[abs(e)]))
E = [dict(alku=q["alku"], loppu=q["loppu"], sointu=q["sointu"], varmuus=round(float(np.mean(q["_e"])), 2)) for q in E if q["loppu"] - q["alku"] >= .75]
J10 = [dict(alku=int(a), duuri_osuus=round(float(np.mean([e > 0 for t, _, e in R if a <= t < a + 5])), 2), voima_db=round(float(V[(T >= a) & (T < a + 5)].mean()), 1)) for a in range(0, int(T[-1]) - 4, 5)]
json.dump(dict(selitys="Arvio äänestä, ei nuotista. duuri_osuus = kuinka suuren osan viidestä sekunnista duuri selittää paremmin kuin molli.", viisi_sekuntia=J10, soinnut=E), open(J / "osa2/musiikki/duuri_molli.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
print("".join("D" if q["duuri_osuus"] > .65 else "m" if q["duuri_osuus"] < .35 else "-" for q in J10)); print([f"{int(q['alku']//60)}:{q['alku']%60:04.1f} {q['sointu']} {q['loppu']-q['alku']:.1f}s" for q in E if q["loppu"] - q["alku"] >= 2 and q["varmuus"] > .35][:60])
