"""Musiikin draama mitattuna: kuinka paljon musiikki todella muuttuu jokaisen oppaan ankkurin kohdalla.
Käyttö: python analysis/draama.py kullervo1 [kuva.png]  ->  annotations/draama_<levytys>.json
Jokaiselle ankkurille: voima (dB) ja kirkkaus (oktaavia) ennen ja jälkeen, aloitusten tiheys, ja muutos 0-1. Muutos kertoo, kuinka ison asian kuvassa pitää tapahtua."""
import json
import sys
from pathlib import Path

import librosa
import numpy as np

J = Path(__file__).resolve().parent.parent


def mittaa(lev):
    y, sr = librosa.load(J / f"build/{lev}/soundtrack.wav", sr=22050, mono=True)
    hop = 441                                                                          # 20 ms
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    voima = 10 * np.log10(S.sum(0) + 1e-9)
    voima -= np.percentile(voima, 99.8)
    L = np.log2(np.maximum(f, 40))
    kirkkaus = (S * L[:, None]).sum(0) / (S.sum(0) + 1e-9)
    kaistat = np.stack([10 * np.log10(S[(f >= a) & (f < b)].sum(0) + 1e-7) for a, b in ((30, 120), (120, 400), (400, 1500), (1500, 5000), (5000, 11000))])
    al = librosa.onset.onset_detect(onset_envelope=librosa.onset.onset_strength(S=librosa.power_to_db(S, ref=np.max), sr=sr, hop_length=hop), sr=sr, hop_length=hop, units="frames", delta=.05)
    t = np.arange(len(voima)) * hop / sr
    return t, voima, kirkkaus, kaistat, al * hop / sr


def ankkurit(lev, t, v, k, B, al):
    A = json.load(open(J / f"annotations/ajat_{lev}.json", encoding="utf8"))["ajat"]
    out = []
    ika = lambda x, a, b: x[..., (t >= a) & (t < b)]
    for n, q in sorted(A.items(), key=lambda q: q[1]["t"]):
        a = q["t"]
        e, j = (max(0, a - 1.3), a - .06), (a + .04, a + 1.3)
        if a < .5:
            e = (0, .3)
        ve, vj = np.median(ika(v, *e)), np.percentile(ika(v, *j), 60)
        isku = np.percentile(ika(v, a - .05, a + .35), 90) - np.percentile(ika(v, a - .5, a - .06), 60) if a > .6 else vj - ve
        be, bj = np.median(ika(B, *e), 1), np.median(ika(B, *j), 1)
        ke, kj = np.median(ika(k, *e)), np.median(ika(k, *j))
        ti = lambda r: ((al >= r[0]) & (al < r[1])).sum() / (r[1] - r[0])
        m = np.clip(abs(vj - ve) / 24, 0, 1) * .45 + np.clip(max(isku, 0) / 20, 0, 1) * .3 + np.clip(np.abs(bj - be).mean() / 18, 0, 1) * .25
        out.append(dict(nimi=n, t=round(a, 2), voima_ennen=round(float(ve), 1), voima=round(float(vj), 1), isku=round(float(isku), 1), kirkkaus=round(float(kj - ke), 2), tiheys=round(ti((a, a + 2.5)), 1), muutos=round(float(m), 2)))
    return out


if __name__ == "__main__":
    lev = sys.argv[1]
    t, v, k, B, al = mittaa(lev)
    R = ankkurit(lev, t, v, k, B, al)
    i = np.arange(0, len(t), 25)
    kayra = dict(vali_s=.5, voima=[round(float(np.median(v[a:a + 25])), 1) for a in i], kirkkaus=[round(float(np.median(k[a:a + 25])), 2) for a in i], tiheys=[int(((al >= t[a]) & (al < t[a] + 2)).sum()) for a in i])
    json.dump(dict(_ohje="GENEROITU (analysis/draama.py), ei muokata käsin. voima dB huipusta, isku = nousu dB 0,35 s:ssa, muutos 0-1.", levytys=lev, ankkurit=R, kayra=kayra), open(J / f"annotations/draama_{lev}.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("suurimmat muutokset:")
    for q in sorted(R, key=lambda q: -q["muutos"])[:45]:
        print(f"{int(q['t'] // 60):2d}:{q['t'] % 60:04.1f} {q['muutos']:.2f} {q['voima_ennen']:6.1f} -> {q['voima']:6.1f} dB  isku {q['isku']:5.1f}  kirkkaus {q['kirkkaus']:+.2f}  tiheys {q['tiheys']}  {q['nimi']}")
