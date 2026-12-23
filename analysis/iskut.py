r"""Puolinuotit ja isot iskut suoraan äänestä kuvaa varten: .venv\Scripts\python.exe analysis\iskut.py kullervo1

Lukee   build/<levytys>/soundtrack.wav, annotations/ajat_<levytys>.json (ankkurit, tahtikartta), cuet_<levytys>.json (aksentti_A/B, jos on)
Kirjoittaa annotations/iskut_<levytys>.json (GENEROITU, ei muokata käsin):
  puolitahdit  tahti tai puolitahti -> sekunti. Tahtikartta tarkennetaan soinnin nousuun (enintään 160 ms, tempo pysyy tasaisena); kartta voittaa, kun ero on alle 40 ms
  isot         [sekunti, voima 0-1]: nousu neljällä kaistalla + oppaan ankkuri + cue-listan aksentti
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
    ulos = {"_ohje": "GENEROITU (analysis/iskut.py), ei muokata käsin. puolitahdit: tahti -> s. isot: [s, voima 0-1].", "levytys": n, "puolitahdit": puoli, "isot": isot}
    s = json.dumps(ulos, ensure_ascii=False, indent=1)
    import re
    s = re.sub(r"\[\s+([\d.]+),\s+([\d.]+)\s+\]", r"[\1, \2]", s)
    (J / "annotations" / f"iskut_{n}.json").write_text(s + "\n", encoding="utf8")
    d = np.array([puoli[f"{k:g}"] for k in nimet]) - g
    print(f"puolinuotteja {len(g)}, tarkennettu {int(siirra.sum())}, suurin siirto {1000 * np.abs(d).max():.0f} ms, keskipoikkeama kartasta {1000 * o.mean():+.0f} ms; isoja iskuja {len(isot)}")
    return isot


if __name__ == "__main__":
    print([x for x in main(sys.argv[1] if len(sys.argv) > 1 else "kullervo1") if x[0] < 67])
