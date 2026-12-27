r"""II osan tahtikartta äänestä: .venv\Scripts\python.exe osa2\musiikki\tahdit.py [kuvakansio]

Lukee   build/berglund1970_osa2/soundtrack.wav ja osa2/musiikki/runko.json (jaksojen alut: likimääräinen aika ja tahti; tahdit Peattie 1996, s. 43-48)
Kirjoittaa annotations/ajat_berglund1970_osa2.json (GENEROITU): ankkurit ja tahdit sekunteina.
Jaksojen alut tarkennetaan äänen alukkeeseen, ja niiden väliin sovitetaan puolinuotit (3 tahdissa) dynaamisella ohjelmoinnilla: isku osuu alukkeeseen, tempo ei nyi."""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

J = Path(__file__).resolve().parents[2]
SR, H = 22050, 220
R = json.load(open(Path(__file__).with_name("runko.json"), encoding="utf8"))


def aluke():
    x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=SR, mono=True)
    S = np.log1p(60 * librosa.feature.melspectrogram(y=x, sr=SR, n_fft=2048, hop_length=H, n_mels=96, fmin=35, fmax=7000) ** .5)
    d = np.maximum(S[:, 3:] - S[:, :-3], 0).mean(0)
    d = np.r_[0, 0, d, 0]
    p = d - gaussian_filter1d(d, 1.5 * SR / H)
    return S, np.maximum(p, 0) / (gaussian_filter1d(d, 4 * SR / H) + .002)


def sovita(o, f, a, b, n, kireys=60.0):
    """n+1 iskua välille a..b: ensimmäinen ja viimeinen kiinni."""
    w, m = maximum_filter1d(gaussian_filter1d(o, 2), 3), (b - a) / n
    A, B = int(a * f), int(b * f)
    ha = int(.35 * m * f)
    ed, polku = {0: 0.0}, []
    for k in range(1, n + 1):
        kesk = int(round(k * m * f))
        paikat = [B - A] if k == n else range(kesk - ha * 3, kesk + ha * 3 + 1, 1)
        uusi, mista = {}, {}
        q = np.array(list(ed)); v = np.array([ed[i] for i in q])
        for p in paikat:
            d = (p - q) / (m * f)
            ok = (d > .6) & (d < 1.5)
            if not ok.any() or p < 0:
                continue
            s = np.where(ok, v - kireys * np.log(np.where(ok, d, 1)) ** 2, -1e9)
            i = int(s.argmax()); uusi[p] = s[i] + (w[A + p] if A + p < len(w) else 0); mista[p] = q[i]
        polku.append(mista); ed = uusi
    p, out = B - A, [B - A]
    for mista in reversed(polku):
        p = mista[p]; out.append(p)
    return (np.array(out[::-1]) + A) / f


if __name__ == "__main__":
    S, o = aluke(); f = SR / H
    J_ = R["jaksot"]
    for q in J_:
        if q.get("kiintea"):
            continue
        i, r = int(q["t"] * f), int(q.get("haku", .6) * f)
        k = np.arange(max(i - r, 0), i + r); q["t"] = float(k[np.argmax(o[k] * np.exp(-.5 * ((k - i) / r) ** 2))] / f)
    iskut, tahdit = [], {}
    for a, b in zip(J_, J_[1:]):
        if "tahti" not in a or "tahti" not in b or a.get("vapaa"):
            continue
        n = 3 * (b["tahti"] - a["tahti"])
        t = sovita(o, f, a["t"], b["t"], n)
        for j, x in enumerate(t[:-1]):
            iskut.append([round(float(x), 3), a["tahti"] + j // 3, j % 3 + 1])
            if j % 3 == 0:
                tahdit[a["tahti"] + j // 3] = round(float(x), 3)
        d = np.diff(t); v = o[(t[1:-1] * f).astype(int)]
        print(f"{a['nimi']:18s} t. {a['tahti']:3d}-{b['tahti']-1:3d}  {int(a['t']//60)}:{a['t']%60:05.2f}  tahti {3*np.mean(d):.2f} s  hajonta {np.std(d)/np.mean(d)*100:.0f} %  iskun aluke / keskiarvo {v.mean()/o[int(a['t']*f):int(b['t']*f)].mean():.1f}")
    ul = dict(levytys="berglund1970_osa2", nimi="Berglund / Bournemouth SO 1970, II osa", huom="GENEROITU (osa2/musiikki/tahdit.py)", kesto=842.5,
              ajat={q["nimi"]: dict(t=round(q["t"], 3), **({"tahti": q["tahti"]} if "tahti" in q else {})) for q in J_}, tahdit=tahdit, puolinuotit=iskut)
    json.dump(ul, open(J / "annotations/ajat_berglund1970_osa2.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    if len(sys.argv) > 1:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        O = Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True)
        for n0 in range(0, 6):
            fig, ax = plt.subplots(4, 1, figsize=(26, 17))
            for k in range(4):
                a = (n0 * 4 + k) * 35.2; b = a + 35.2; i, j = int(a * f), min(S.shape[1], int(b * f))
                if i >= S.shape[1]: continue
                ax[k].imshow(S[:, i:j], origin="lower", aspect="auto", cmap="magma", extent=[a, a + (j - i) / f, 0, 96]); ax[k].plot(np.arange(i, j) / f, o[i:j] * 6, "w", lw=.7)
                for m, t in tahdit.items():
                    if a <= t < b: ax[k].axvline(t, color="w", lw=.8, alpha=.7); ax[k].text(t, 97, str(m), fontsize=9)
                for q in J_:
                    if a <= q["t"] < b: ax[k].axvline(q["t"], color="yellow", lw=2); ax[k].text(q["t"], 88, q["nimi"], color="yellow", fontsize=12)
                ax[k].set_xlim(a, b); ax[k].set_xticks(np.arange(np.ceil(a / 5) * 5, b, 5)); ax[k].set_xticklabels([f"{int(t)//60}:{int(t)%60:02d}" for t in np.arange(np.ceil(a / 5) * 5, b, 5)])
            plt.tight_layout(); plt.savefig(O / f"kaista_{n0}.png", dpi=62); plt.close()
