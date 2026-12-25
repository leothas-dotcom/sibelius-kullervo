r"""Puolinuotit ja isot iskut suoraan äänestä kuvaa varten: .venv\Scripts\python.exe analysis\iskut.py kullervo1

Lukee   build/<levytys>/soundtrack.wav, annotations/ajat_<levytys>.json (ankkurit, tahtikartta), cuet_<levytys>.json (aksentti_A/B, jos on)
Kirjoittaa annotations/iskut_<levytys>.json (GENEROITU, ei muokata käsin):
  puolitahdit  tahti tai puolitahti -> sekunti. Tahtikartta tarkennetaan soinnin nousuun (enintään 160 ms, tempo pysyy tasaisena); kartta voittaa, kun ero on alle 40 ms
  isot         [sekunti, voima 0-1]: nousu neljällä kaistalla + oppaan ankkuri + cue-listan aksentti
  syke         bassojen tasainen näppäys H:lla (`syke`): jokaisen lyönnin sekunti, seurattu 123 Hz:n nousuista
  irrotukset   ankkuri -> sekunti, jolla orkesteri irrottaa ennen katkoa (yli 1 kHz putoaa): kuva leikkaa tähän eikä tahtiviivaan
  kutsut       patarummun kutsu (`patarumpukutsu`): [kolmen nopean lyönnin sekunnit] kerta kerralta, viimeinen on läpimurto
Kuva lukee vain tätä: yhtään iskun aikaa ei kirjoiteta kohtauskoodiin. Uusi levytys: uusi ajat_<levytys>.json (ankkurit ja tahdit siirretään siihen), sitten tämä komento."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt, stft

J = Path(__file__).resolve().parent.parent
FS = 200                                                             # mittausväli 5 ms


def lataa(n):
    y, sr = sf.read(J / "build" / n / "soundtrack.wav", dtype="float32", always_2d=True)
    return y.mean(1), sr


def nousut(y, sr):
    """Äänen nousu desibeleinä joka hetkellä: 60 ms jälkeen miinus 60 ms ennen, neljä kaistaa."""
    m = sr // 1000
    ulos = 0
    for a, b, ms, w in ((45, 130, 14, .8), (130, 500, 10, 1), (500, 2000, 8, 1), (2000, 8000, 6, .8)):
        z = sosfiltfilt(butter(4, [a, b], "band", fs=sr, output="sos"), y)
        e = gaussian_filter1d((z[:len(z) // m * m] ** 2).reshape(-1, m).mean(1), ms)[2::5]
        e, h = 10 * np.log10(e + 1e-12), 12
        c = np.r_[0, np.cumsum(e)]
        i = np.arange(h + 2, len(e) - h - 2)
        r = np.zeros(len(e))
        r[i] = (c[i + h + 2] - c[i + 2]) / h - (c[i - 1] - c[i - 1 - h]) / h
        ulos = ulos + w * np.maximum(0, r)
    return ulos


def spektrivuo(y, sr):
    """Uusien sävelten määrä: jokaisen taajuuskaistan nousu, vibrato ei laske."""
    W, H, osa = 2048, sr // FS, []
    y = np.pad(y, (W // 2, W))
    for k in range(0, len(y) - W, H * FS * 60):                      # minuutti kerrallaan
        f, _, Z = stft(y[k:k + H * FS * 60 + W], sr, nperseg=W, noverlap=W - H, boundary=None, padded=False)
        s = (f > 45) & (f < 6000)
        q = np.log1p(200 * np.abs(Z[s]))
        fb = np.unique(np.geomspace(3, len(q) - 1, 80).astype(int))
        osa.append((np.add.reduceat(q, fb, 0) / np.diff(np.r_[fb, len(q)])[:, None])[:, :FS * 60])
    B, d = np.concatenate(osa, 1), 8
    v = np.zeros(B.shape[1])
    e = B[:, :-d]
    v[d:] = np.maximum(0, B[:, d:] - np.maximum(np.maximum(e, np.roll(e, 1, 0)), np.roll(e, -1, 0))).sum(0)
    v = np.roll(v, -d // 2)
    return gaussian_filter1d(v / (gaussian_filter1d(v, 400) + 1e-6), 3)


def tarkenna(g, vuo):
    """Paras siirtymä jokaiselle puolinuotille (dynaaminen ohjelmointi): osuu nousuun, mutta tempo ei nyi."""
    t, off = np.arange(len(vuo)) / FS, np.arange(-.16, .161, .005)
    C = np.array([np.interp(g + o, t, vuo) for o in off]).T - 28 * off ** 2
    best, bp = C[0].copy(), []
    for i in range(1, len(g)):
        tr = best[None] - 90 * (off[:, None] - off[None]) ** 2
        j = tr.argmax(1)
        bp.append(j)
        best = C[i] + tr.max(1)
    k = [int(best.argmax())]
    for j in bp[::-1]:
        k.append(int(j[k[-1]]))
    return off[np.array(k[::-1])]


def matala(y, sr, a, b):
    """H-sävelen (62 ja 123 Hz) äkillinen nousu 5 ms:n välein ajalla a..b, dB."""
    ulos, k = 0, 14
    for lo, hi in ((52, 72), (110, 138)):
        z = sosfiltfilt(butter(3, [lo, hi], "band", fs=sr, output="sos"), y[int((a - 1) * sr):int((b + 1) * sr)].astype(float))
        m = sr // FS
        e = 10 * np.log10(gaussian_filter1d((z[:len(z) // m * m] ** 2).reshape(-1, m).mean(1), 3) + 1e-12)
        d = np.zeros_like(e)
        d[k // 2:-k // 2] = e[k:] - e[:-k]
        ulos = ulos + np.clip(d, 0, 18)
    return a - 1 + np.arange(len(ulos)) / FS, ulos


def ketju(t, pist, alku, vali, sallittu, loppu):
    """Tasainen lyöntien ketju: jokaisen väli on lähellä edellistä, ja lyönnit osuvat nousuihin (dynaaminen ohjelmointi)."""
    i0, v = int(np.argmin(np.abs(t - alku))), np.arange(int((vali - sallittu) * FS), int((vali + sallittu) * FS) + 1)
    n = int(np.argmin(np.abs(t - loppu)))
    S, E = np.full(n + 1, -1e9), np.zeros(n + 1, int)
    S[i0] = 0
    for i in range(i0 + v[0], n + 1):
        j = i - v[v <= i - i0]
        q = S[j] + pist[i] - 60 * ((i - j) / FS - vali) ** 2 / sallittu ** 2 * .1
        k = int(q.argmax())
        S[i], E[i] = q[k], j[k]
    i, out = n - v[-1] + int(np.argmax(S[n - v[-1]:n + 1])), []
    while i > i0:
        out.append(i); i = E[i]
    return [round(float(t[q]), 3) for q in [i0, *out[::-1]]]


def ketju_n(p, a, b, n, vali, sallittu, alkuvara=1.2):
    """Tasan n hetkeä ajalla a..b, väli vali ± sallittu, pisteet p joka 5 ms (dynaaminen ohjelmointi)."""
    i0, i1 = max(0, int(a * FS)), min(len(p), int(b * FS)); s = p[i0:i1]
    S, E = np.full((n, len(s)), -1e9), np.zeros((n, len(s)), int)
    S[0, :int(alkuvara * FS)] = s[:int(alkuvara * FS)]
    v = np.arange(int((vali - sallittu) * FS), int((vali + sallittu) * FS) + 1); sakko = .6 * ((v / FS - vali) / sallittu) ** 2
    for q in range(1, n):
        for j in range(v[0], len(s)):
            m = int((v <= j).sum()); c = S[q - 1, j - v[:m]] - sakko[:m]; k = int(c.argmax())
            S[q, j], E[q, j] = c[k] + s[j], j - v[k]
    j = int(S[-1].argmax()); ulos = [j]
    for q in range(n - 1, 0, -1):
        j = E[q, j]; ulos.append(j)
    return [(i0 + j) / FS for j in ulos[::-1]]


def kutsut(x, a, b, n=16):
    """Patarummun kutsu on kolme nopeaa lyöntiä yhden iskun aikana (trioli, noin 0,25 s:n välein), n kertaa kahden tahdin välein; viimeinen on läpimurto (b).
    x = H-patarummun osaäänten 187-234 Hz voima 5 ms:n välein. Vanha haku tunsi vain 0,46-0,60 s:n välit ja osui siksi väärään (Niko kuuli sen 25.12.)."""
    e = gaussian_filter1d(x, 1.6); d = np.zeros_like(e); d[3:-3] = np.clip(e[6:] - e[:-6], 0, None)
    c, i = np.r_[0, np.cumsum(e)], np.arange(len(e))
    ka = lambda p, q: (c[np.clip(i + q, 0, len(e))] - c[np.clip(i + p, 0, len(e))]) / (q - p)
    G = np.arange(42, 66); hu = lambda k: np.maximum.reduce([np.interp(i + k + o, i, d) for o in (-2, 0, 2)])
    T = np.stack([hu(0) * 1.2 + hu(g) + hu(2 * g) for g in G]); k = T.argmax(0)
    p = 1.6 * T.max(0) + np.clip(ka(4, 130) - ka(-70, -8), 0, None) + .5 * np.clip(ka(4, 130) - ka(190, 300), 0, None)
    vali = (b - a) / (n - 1)
    return [[round(t + q * float(G[k[int(t * FS)]]) / FS, 3) for q in range(3)] for t in ketju_n(p, a - .45, b + .6, n, vali, .14 * vali, .9)]


def kutsukaista(y, sr):
    W, H = 2048, sr // FS
    y = np.pad(y, (W // 2, W)); n = (len(y) - W) // H; w = np.hanning(W + 1)[:-1]; ulos = np.empty(n)
    f = np.fft.rfftfreq(W, 1 / sr); s = (f > 176) & (f < 246)
    for k in range(0, n, 4000):
        j = np.arange(k, min(n, k + 4000))
        ulos[j] = np.log1p(200 * np.abs(np.fft.rfft(y[j[:, None] * H + np.arange(W)] * w, axis=1)[:, s]) / (W / 2)).mean(1)
    return ulos


def syke_ja_kutsut(y, sr, A):
    a, b = A["syke"]["t"], A["syke"]["loppu"]
    t, d = matala(y, sr, a, b)
    return ketju(t, d, a, .755, .055, b - .3), kutsut(kutsukaista(y, sr), A["patarumpukutsu"]["t"], A["lapimurto"]["t"])


def irrotukset(y, sr, A):
    """Generaalipaussien ja katkojen todellinen alku: viimeinen hetki, jolla ylä-äänet (yli 1 kHz) vielä soivat. Kaiku ja matala tremolo eivät sotke."""
    m, ulos = sr // FS, {}
    for k in ("pysahdys_1", "pysahdys_2", "valike_katko", "fermaatti", "katko", "suuri_tauko", "tauko_1", "tauko_2", "tauko_3"):
        if k not in A:
            continue
        t = A[k]["t"]
        i = int((t - 2.0) * sr)
        z = sosfiltfilt(butter(4, 1000, "high", fs=sr, output="sos"), y[i:int((t + 1.2) * sr)].astype(float))
        e = 10 * np.log10(gaussian_filter1d((z[:len(z) // m * m] ** 2).reshape(-1, m).mean(1), 3) + 1e-12)
        q = t - 2.0 + np.arange(len(e)) / FS
        w = (q > t - .9) & (q < t + .6)
        ennen = np.median(e[(q > t - 1.3) & (q < t - .5)])
        soi = np.flatnonzero(w & (e > ennen - 5))
        if len(soi) and e[(q > t + .5) & (q < t + .9)].mean() < ennen - 12:                     # vain todellinen katko
            ulos[k] = round(float(q[soi[-1]]), 3)
    return ulos


def main(n):
    y, sr = lataa(n)
    A = json.load(open(J / "annotations" / f"ajat_{n}.json", encoding="utf8"))
    Td = {int(k): v for k, v in A["tahdit"].items()}
    nimet = [x for k in sorted(Td) for x in ((k, k + .5) if k + 1 in Td else (k,))]
    g = np.array([Td[k] if k == int(k) else (Td[int(k)] + Td[int(k) + 1]) / 2 for k in nimet])
    ank = {v["t"]: k for k, v in A["ajat"].items()}
    o = tarkenna(g, spektrivuo(y, sr))
    hiljaa = np.array([np.sqrt((y[int(max(0, x - .3) * sr):int((x + .3) * sr) + 1] ** 2).mean()) for x in g]) < 2e-3     # hiljaisuudessa ei ole mihin tarttua
    lahella = np.array([min(abs(x - a) for a in ank) < .02 for x in g])                                                  # oppaan ankkuri on jo tarkistettu äänikuvasta: siirretään vain, jos ero on iso
    siirra = (np.abs(o) >= np.where(lahella, .048, .04)) & ~hiljaa
    puoli = {f"{k:g}": round(float(a + (b if s else 0)), 3) for k, a, b, s in zip(nimet, g, o, siirra)}
    r = nousut(y, sr)
    pk, _ = find_peaks(r, height=6, distance=int(.18 * FS))
    try:
        C = json.load(open(J / "annotations" / f"cuet_{n}.json", encoding="utf8"))["cuet"]
        ab = np.array(sorted(c.get("t", c.get("alku")) for c in C if c["laji"] in ("aksentti_A", "aksentti_B")))
    except FileNotFoundError:
        ab = np.array([-9.0])
    ru = np.array(sorted(puoli.values()))
    ehd = []
    for i in pk:
        t = i / FS
        lah = lambda q: np.abs(q - t).min()
        k = sum(abs(v["t"] - t) < .11 for v in A["ajat"].values())   # montako oppaan kohtaa alkaa tästä
        s = r[i] / 16 + .35 * (k > 0) + .15 * min(2, max(0, k - 1)) + .15 * (lah(ab) < .09)
        if s >= .8 and (lah(ru) < .09 or lah(ab) < .09 or t > max(Td.values())):
            ehd.append((s, t))
    isot = []
    for s, t in sorted(ehd, reverse=True):                           # vahvin ensin, väliä vähintään 0,6 s
        if all(abs(t - q) >= .6 for q, _ in isot):
            isot.append((t, s))
    isot = [[round(t, 3), round(float(np.clip((s - .5) / .7, .4, 1)), 2)] for t, s in sorted(isot)]
    syke, kutsut = syke_ja_kutsut(y, sr, A["ajat"])
    ulos = {"_ohje": "GENEROITU (analysis/iskut.py), ei muokata käsin. puolitahdit: tahti -> s. isot: [s, voima 0-1].", "levytys": n, "puolitahdit": puoli, "isot": isot, "irrotukset": irrotukset(y, sr, A["ajat"]), "syke": syke, "kutsut": kutsut}
    s = json.dumps(ulos, ensure_ascii=False, indent=1)
    import re
    s = re.sub(r"\[\s+([\d.]+),\s+([\d.]+)\s+\]", r"[\1, \2]", s)
    s = re.sub(r"\[\s+([\d.]+),\s+([\d.]+),\s+([\d.]+)\s+\]", r"[\1, \2, \3]", s)
    (J / "annotations" / f"iskut_{n}.json").write_text(s + "\n", encoding="utf8")
    d = np.array([puoli[f"{k:g}"] for k in nimet]) - g
    print(f"puolinuotteja {len(g)}, tarkennettu {int(siirra.sum())}, suurin siirto {1000 * np.abs(d).max():.0f} ms, keskipoikkeama kartasta {1000 * o.mean():+.0f} ms; isoja iskuja {len(isot)}, sykkeen lyöntejä {len(syke)}, kutsuja {len(kutsut)}")
    return isot


if __name__ == "__main__":
    print([x for x in main(sys.argv[1] if len(sys.argv) > 1 else "kullervo1") if x[0] < 67])
