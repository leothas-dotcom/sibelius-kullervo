r"""Kuvan tarvitsema muu data uudelle levytykselle mittausluvuista: .venv\Scripts\python.exe analysis\kuvadata.py kullervo1 berglund1970 berglund1985   (vanha uusi tuki; ensin siirra.py)

Kirjoittaa annotations/fraasi_<uusi>.json (jousten kaaret), annotations/tapahtumat_<uusi>.json (näppäykset), build/<uusi>/ohjaus ja soitin (voima, vasket) sekä build/<uusi>/spektri.npy (revontulien sävelet).
Voimat mitataan uudesta levytyksestä ja asteikko sovitetaan vanhan mukaan, jotta kuvan säädöt pätevät. Vasket ja melodian fraasit ovat samat partituurissa: ne siirretään ajassa."""
import json
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import find_peaks

import fraasi as F
import siirra as X

J = X.J
db = lambda v: 10 * np.log10(v + 1e-10)


def kanavat(n, f):
    o = json.load(open(J / "build" / n / f"{f}.json", encoding="utf8"))
    x = np.fromfile(J / "build" / n / f"{f}.f32", np.float32).reshape(-1, o["kanavia"]).astype(float)
    return o["fps"], x, {k["nimi"]: i for i, k in enumerate(o["kanavat"])}


def tasot(m, fps=30):
    """Kaistojen voima dB kuvan tahdissa: kaikki, 130-500, 500-2000, 2000-8000 Hz."""
    t = np.arange(int(m["kesto"] * fps)) / fps
    return np.stack([np.interp(t, np.arange(len(m["voima"])) / 1000, db(gaussian_filter1d(m["voima"][:, k].astype(float), 25))) for k in (7, 1, 2, 3)], 1)


def sovita(vanha_db, tavoite, uusi_db):
    """Vanhan levytyksen kanava dB-luvuista (jakaumat kohdakkain), sama muunnos uudelle."""
    p = np.linspace(0, 100, 201)
    a, b = np.percentile(vanha_db, p), np.percentile(tavoite, p)
    ero = np.percentile(uusi_db, 99) - np.percentile(vanha_db, 99)
    return np.interp(uusi_db - ero, a + np.arange(201) * 1e-7, b)


def main(vanha, uusi, tuki):
    s, ma, mb = X.Siirto(vanha, uusi, tuki), X.mitat(vanha), X.mitat(uusi)
    A, U = (json.load(open(J / "annotations" / f"ajat_{n}.json", encoding="utf8")) for n in (vanha, uusi))
    x, y = (np.array([q["ajat"][k]["t"] for k in A["ajat"]] + [q["tahdit"][k] for k in A["tahdit"]]) for q in (A, U))
    j = np.unique(x, return_index=True)[1]; x, y = x[j], np.maximum.accumulate(y[j])
    vie = lambda t: np.interp(t, np.r_[x[0] - 1, x, x[-1] + 10], np.r_[y[0] - 1, y, y[-1] + 10])
    tuo = lambda t: np.interp(t, np.r_[y[0] - 1, y, y[-1] + 10] + np.arange(len(y) + 2) * 1e-7, np.r_[x[0] - 1, x, x[-1] + 10])
    D = J / "build" / uusi

    # 1) voima ja vasket (soi.py), jousten sointialue (fraasi.py)
    fps, o, on = kanavat(vanha, "ohjaus"); _, so, sn = kanavat(vanha, "soitin")
    ta, tb = tasot(ma, fps), tasot(mb, fps); n = min(len(ta), len(o))
    nimet = dict(orkesteri_taso=0, orkesteri_aanekkyys=0, keski=2, korkea=3)
    K = {k: sovita(ta[:n, i], o[:n, on[k]], tb[:, i]) for k, i in nimet.items()}
    for f, d in (("ohjaus", K), ("soitin", {"muut_vasket": np.interp(tuo(np.arange(len(tb)) / fps) * fps, np.arange(len(so)), so[:, sn["muut_vasket"]])})):
        np.stack(list(d.values()), 1).astype(np.float32).tofile(D / f"{f}.f32")
        json.dump(dict(fps=fps, kesto_s=round(mb["kesto"], 3), kanavia=len(d), kanavat=[dict(nimi=k) for k in d]), open(D / f"{f}.json", "w", encoding="utf8"))

    # 2) fraasin kaaret: sama laskenta, melodian fraasit siirretty
    te = json.load(open(J / "annotations" / f"teemat_{vanha}.json", encoding="utf8"))
    f = J / "annotations" / f"teemat_{uusi}.json"
    json.dump({"_ohje": "GENEROITU (analysis/kuvadata.py): melodian fraasien alut siirretty", "fraasit": [dict(alku=round(float(vie(q["alku"])), 3), luotettavuus=q["luotettavuus"]) for q in te["fraasit"]]}, open(f, "w", encoding="utf8"), ensure_ascii=False, indent=0)
    F.main(uusi)

    # 3) aksentit: vain ne alukkeet, jotka erottuvat selvästi ympäristöstään (ennen lista sisälsi myös kohinan, ja lyönnit ja vedenrenkaat osuivat vääriin hetkiin, Niko 27.12.2026)
    I = X.iskut_mitoista(uusi, mb); w, h = I.spektrivuo(), I.nousut(); k = min(len(w), len(h))
    def erottuu(x):                                                                                # kuinka monta tavallista vaihtelua yli paikallisen tason (4 s)
        m = median_filter(x[::10], 81).repeat(10)[:len(x)]; x, m = x[:len(m)], m
        return (x - m) / (median_filter(np.abs(x - m)[::10], 81).repeat(10)[:len(m)] + .02 * x.std())
    z = .6 * erottuu(w[:k]) + .4 * erottuu(gaussian_filter1d(h[:k], 1.5))
    p = find_peaks(z, height=3.0, distance=16)[0]; v = np.clip((z[p] - 2.0) / 12, 0, 1)
    json.dump({"_ohje": "GENEROITU (analysis/kuvadata.py)", "aksentit": [dict(t=round(q / 200, 3), voima01=round(float(a), 3)) for q, a in zip(p, v)]}, open(J / "annotations" / f"tapahtumat_{uusi}.json", "w", encoding="utf8"))

    # 4) revontulien sävelkuva 30 kuvaa/s, kolme sädettä puolisävelelle, sama kirkkausjakauma kuin vanhassa
    v = np.load(J / "build" / "elokuva" / "spektri.npy", mmap_mode="r")
    S = mb["savel"]; S = np.clip(S - np.percentile(S, 99.5) + 58, 0, None) / 58
    S = np.clip(S - .75 * gaussian_filter1d(S, 4, axis=1), 0, None)
    t = np.arange(int(mb["kesto"] * 30)) / 30 * 40; i = np.clip(t.astype(int), 0, len(S) - 2); S = S[i] * (1 - (t - i))[:, None] + S[i + 1] * (t - i)[:, None]
    B = np.zeros((len(S), v.shape[1])); B[:, 1::3][:, :S.shape[1]] = S; B = gaussian_filter1d(B, .7, axis=1)
    pr = np.r_[np.linspace(0, 99, 100), 99.5, 99.9, 99.99]; B = np.interp(B, np.percentile(B, pr) + np.arange(len(pr)) * 1e-9, np.percentile(v[::3], pr))
    np.save(D / "spektri.npy", B.astype(np.float32)); print("spektri", B.shape, "vanha", v.shape, "| näppäyksiä", len(p))


if __name__ == "__main__":
    main(*sys.argv[1:4])
