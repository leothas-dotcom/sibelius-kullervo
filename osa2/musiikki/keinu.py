"""Basson keinun kääntöpisteet äänestä: .venv/Scripts/python.exe osa2/musiikki/keinu.py  -> keinu.json. Ajetaan vain, kun levytys vaihtuu; ohjehetket ovat Bournemouthin levytyksestä, joten uudelle levytykselle ne katsotaan uudestaan (kuuntele.py)."""
import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]

HUOM = """Basson keinun kääntöpisteet äänestä (Berglund / Bournemouth 1970, II osa), mitattu 27.12.2026 (osa2/musiikki/keinu.py). Lyönnin hetki = sävelen voima on noussut puoleen huipustaan kapealla kaistalla.
tritonus = Cis2:n lyönnit; G1 soi täsmälleen niiden välissä (g1). Cis-G on 0,46 s ja Cis-Cis 0,92 s: vene on laita alhaalla jokaisella Cis:llä ja menee suoran kautta jokaisella G:llä. Koko heilahdus edestakaisin kestää 1,85 s, mikä on suunnilleen 4,5 metrin soutuveneen oma keinunta (arvio 1,5-2 s); jos jokainen sävel olisi kääntöpiste, vene tärisisi 0,9 sekunnin jaksossa.
valissa = basson E2-lyönnit 138,6-141,3: keinu ei katkea tritonuksen ja kellon välissä. kello = Fis3-näppäykset, joka toinen oikealle, joka toinen vasemmalle.
tahdit = aallon pohja (tahdin alku) ja huippu (tahdin keskikohta) vuorotellen: kaari haettu sointikuvasta kosinina, josta seisovat sävelet on poistettu; nousun ja laskun arvio erikseen, ja väli tasoitettu niin, että peräkkäiset puolikkaat eivät nyi. mitattu = ennen tasoitusta.
varmuus: varma = lyönti nousee vähintään 20 dB, tai kaaren kaksi arviota ovat enintään 0,25 s päässä toisistaan; todennäköinen = 12-20 dB tai 0,25-0,6 s (aalto viipyy pohjalla, hetki on viipymisen keskellä); epävarma = ei erotu, hetki on naapurien väli.
tahtikartan (ajat_berglund1970_osa2.json) puolinuotit ovat 149,5-151,8 noin 0,1-0,5 s myöhässä: kello käy tasaisesti 0,90 s ja vasta viimeinen isku ennen 152,8 venyy 1,5 sekuntiin."""


def _aani(a, b, sr=4000):
    import soundfile as sf
    from scipy.signal import resample_poly
    x, f = sf.read(J / "build/berglund1970_osa2/soundtrack.wav", start=int(a * 48000), stop=int(b * 48000)); return resample_poly(x.mean(1), 1, f // sr), a + np.arange(len(x) // (f // sr) + 1) / sr


def _kaista(x, f0, w, lp=20, sr=4000):
    from scipy.signal import butter, hilbert, sosfiltfilt
    y = sosfiltfilt(butter(3, [f0 - w, f0 + w], "bandpass", fs=sr, output="sos"), x); return np.clip(sosfiltfilt(butter(2, lp, "lowpass", fs=sr, output="sos"), np.abs(hilbert(y))), 1e-7, None)


def lyonnit(savel, w, ohjeet, ik=.3, lp=20):
    """[(hetki, nousu dB)]: lähin voimahuippu ohjehetken ympärillä ja sen nousun puoliväli."""
    x, t = _aani(ohjeet[0] - 2, ohjeet[-1] + 2); e = _kaista(x, savel, w, lp); R = []
    for h in ohjeet:
        q = np.flatnonzero((t[:len(e)] > h - ik) & (t[:len(e)] < h + ik)); i = q[np.argmax(e[q])]; a = max(0, i - 1800); k = i
        while k > a and e[k] > e[i] / 2: k -= 1
        R.append((round(float(t[k]), 2), float(20 * np.log10(e[i] / e[a:i + 1].min()))))
    return R


def kaari():
    """Aallon pohjat ja huiput 152,6-176: [(hetki, ero nousun ja laskun arvion välillä)]."""
    import warnings
    import librosa
    from scipy.ndimage import gaussian_filter, median_filter
    warnings.simplefilter("ignore"); sr, H = 11025, 128; fs = sr / H; x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=sr, offset=150, duration=29); D = 20 * np.log10(np.abs(librosa.cqt(x, sr=sr, hop_length=H, fmin=librosa.note_to_hz("C2"), n_bins=108, bins_per_octave=36, filter_scale=.6)) + 1e-5); D = np.clip(D - np.percentile(D, 60), 0, 30)
    S = np.clip(D - median_filter(D, size=(1, int(1.1 * fs) | 1)), 0, None); S = gaussian_filter(S / (gaussian_filter(S.mean(0), fs)[None] + 1e-3), (1.5, 2)); T = {int(k): v for k, v in json.load(open(J / "annotations/ajat_berglund1970_osa2.json", encoding="utf8"))["tahdit"].items()}
    def arvo(ta, tb, pa, pb): q = np.arange(ta, tb, 1 / fs); p = pa + (pb - pa) * (1 - np.cos(np.pi * (q - ta) / (tb - ta))) / 2; return S[np.clip(((p - 36) * 3).round().astype(int), 0, 107), ((q - 150) * fs).astype(int)].mean()
    def hae(a, b, A, B): R = sorted(((arvo(ta, tb, pa, pb), ta, tb) for ta in np.arange(a - .45, a + .46, .05) for tb in np.arange(b - .45, b + .46, .05) if tb - ta > .8 for pa in A for pb in B), reverse=True)[:25]; return np.mean([r[1:] for r in R], 0)
    M = lambda k: (T[k] + T[k + 1]) / 2; matala, korkea = range(37, 46, 2), range(52, 66, 2); keski, yla = range(48, 56, 2), range(60, 70, 2); K = []                       # tahdista 57 aalto kulkee ylempänä (altot ja toiset viulut)
    for k in range(53, 62):
        A, B = (matala, korkea) if k < 57 else (keski, yla); al = T[k] + (.3 if 57 <= k < 60 else 0); K += [(al, M(k), A, B), (M(k), T[k + 1], B, A)] if k < 60 else [(T[k], M(k), B, A), (M(k), T[k + 1], A, B)]      # tahdeissa 60-61 aalto tulee ylhäältä alas
    v = np.array([hae(*q) for q in K[:-1]]);
    alku, loppu = np.r_[v[:, 0], np.nan], np.r_[np.nan, v[:, 1]]; return [(float(np.nanmean([a, b])), float(abs(a - b)) if np.isfinite(a + b) else .3) for a, b in zip(alku, loppu)]


def keinu(kuva=None):
    ci = lyonnit(69.3, 7, [131.26, 132.16, 133.07, 133.99, 134.9, 135.82, 136.74, 137.66], .33); g = lyonnit(49, 8, [131.75, 132.7, 133.6, 134.5, 135.4, 136.35, 137.25]); e2 = lyonnit(82.4, 8, [138.57, 139.47, 140.39, 141.31]); f3 = lyonnit(185, 18, [142.23, 143.15, 144.05, 144.96, 145.88, 146.87, 147.72, 148.65, 149.55, 150.45, 151.35], .25, 30); fis2 = lyonnit(92.5, 8, [146.87], .25)
    varma = lambda db: "varma" if db >= 20 else "todennäköinen" if db >= 12 else "epävarma"; tri = [[t, varma(d)] for t, d in ci]; kel = [[t, varma(d)] for t, d in f3]
    tri[1] = [round((tri[0][0] + tri[2][0]) / 2, 2), "epävarma"]; tri[3][1] = "todennäköinen"         # toinen Cis on 15 dB heikompi ja sen nousu alkaa kahdesti; neljännessä on kaksi alkua
    kel[5] = [round((kel[5][0] + fis2[0][0]) / 2 - .04, 2), "todennäköinen"]                              # Fis3 alkaa pehmeästi: hetki Fis2:n ja D3:n lyönneistä
    kel[10][1] = "todennäköinen" if f3[10][1] < 25 else "varma"; q = kaari(); m = np.array([a for a, _ in q]); w = np.array([1 / (.10 + b) for _, b in q]); n = len(m); D2 = np.diff(np.eye(n), 2, 0); s = np.linalg.solve(np.diag(w) + .8 * D2.T @ D2, w * m)      # tasoitus: toinen erotus pieneksi, varmat hetket painavat enemmän
    vah = lambda b: "varma" if b <= .25 else "todennäköinen" if b <= .6 else "epävarma"
    ul = dict(huom=HUOM, tritonus=[a for a, _ in tri], valissa=[a for a, _ in e2], kello=[a for a, _ in kel], tahdit=[round(float(a), 2) for a in s], g1=[a for a, _ in g], mitattu=dict(tahdit=[round(float(a), 2) for a in m]), varmuus=dict(tritonus=[b for _, b in tri], valissa=[varma(d) for _, d in e2], kello=[b for _, b in kel], tahdit=[vah(b) for _, b in q]))
    r = json.dumps(ul, ensure_ascii=False, indent=1); import re; r = re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda z: "[" + re.sub(r"\s*\n\s*", " ", z.group(1)) + "]", r); open(J / "osa2/musiikki/keinu.json", "w", encoding="utf8", newline="\n").write(r + "\n")
    for k in ("tritonus", "valissa", "kello", "tahdit"): print(k, list(zip(ul[k], ul["varmuus"][k])), "välit", np.diff(ul[k]).round(2))
    print("tasoitus siirsi enintään", round(1000 * float(np.abs(s - m).max())), "ms")


if __name__ == "__main__": keinu()
