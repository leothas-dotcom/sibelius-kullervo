r"""Kuunteluoppaan ajat levytyksestä toiseen: .venv\Scripts\python.exe analysis\siirra.py kullervo1 berglund1970 "Berglund / Bournemouth SO 1970" berglund1985

Lukee   build/<levytys>/mitat.{voima,sointi,savel,json} (analysis/mittari.cjs: vain mittauslukuja, ei ääntä) sekä annotations/ajat_ ja iskut_<vanha>.json
Kirjoittaa annotations/ajat_<uusi>.json (samat ankkurit, tahdit ja alukkeet) ja iskut_<uusi>.json. Kolmas sana on levytyksen koko nimi, neljäs tukilevytys.
1) Karkea kohdistus: puolisävelten voima 5 kertaa sekunnissa (dynaaminen ohjelmointi).  2) Tarkka: 40 kertaa sekunnissa karkean polun ympärillä, sävelet ja alukkeet.
3) Tukilevytyksen kautta sama uudestaan: keskiarvo on tarkempi ja ero kertoo epävarmuuden.  4) Puolinuotit tarttuvat uuden levytyksen omiin alukkeisiin (iskut.py)."""
import json
import sys
from pathlib import Path

import numba
import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter1d

J = Path(__file__).resolve().parent.parent


def mitat(n):
    d = J / "build" / n
    o = json.load(open(d / "mitat.json", encoding="utf8"))
    lue = lambda k, T, w: np.fromfile(d / f"mitat.{k}", T).reshape(-1, w)
    n_ = o["nayte"]
    return dict(kesto=n_ / 48000, voima=lue("voima", np.float32, o["nk"])[:n_ // 48], sointi=lue("sointi", np.uint16, o["ns"])[:n_ // 240 + 1] / 8000.0, savel=lue("savel", np.uint16, o["np"])[:n_ // 1200 + 1] / 400.0 - 120)


def piirteet(m):
    """40 kertaa sekunnissa: sävelet (paikallinen kontrasti, yksikköpituus) ja sävelten alukkeet."""
    S = m["savel"]
    taso = np.percentile(S, 99.5)
    x = np.clip(S - (taso - 62), 0, None) / 62
    x = np.clip(x - uniform_filter1d(x, 9, 1) * .85, 0, None)
    d = np.zeros_like(x); d[2:] = np.clip(x[2:] - x[:-2], 0, None)
    d = np.maximum.reduce([np.roll(d, k, 0) * (1 - .16 * k) for k in range(6)])                       # aluke hiipuu 150 ms
    nor = lambda q, p: q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), p)
    return nor(gaussian_filter1d(x, 1.0, axis=0), .25), nor(d, .12)


@numba.njit(cache=True)
def dtw(C0, C1, D0, D1, w, lo, hi):
    """Askeleet (1,1), (1,2), (2,1), (1,0), (0,1): suorat pienellä sakolla, jotta tauko tai fermaatti saa venyä."""
    n, W = C0.shape[0], int((hi - lo).max()) + 1
    S = np.full((n, W), 1e12); B = np.zeros((n, W), np.int8)
    for i in range(n):
        for k in range(hi[i] - lo[i] + 1):
            j = lo[i] + k
            a = 0.0
            for q in range(C0.shape[1]):
                a += C0[i, q] * C1[j, q]
            b = 0.0
            for q in range(D0.shape[1]):
                b += D0[i, q] * D1[j, q]
            c = (1 - a) + w * (1 - b)
            if i == 0 and j == 0:
                S[i, k] = c; continue
            best, bi = 1e12, 0
            for s in range(5):
                di, dj, p = ((1, 1, 1.0), (1, 2, 1.06), (2, 1, 1.06), (1, 0, 1.0), (0, 1, 1.0))[s]
                ii, jj = i - di, j - dj
                if ii < 0 or jj < 0 or jj < lo[ii] or jj > hi[ii]:
                    continue
                v = S[ii, jj - lo[ii]] + p * c + (.10 if s > 2 else .0)
                if v < best:
                    best, bi = v, s
            S[i, k], B[i, k] = best, bi
    i, k = n - 1, hi[n - 1] - lo[n - 1]
    P = [(i, lo[i] + k)]
    while i > 0 or lo[i] + k > 0:
        s = B[i, k]; di, dj = ((1, 1), (1, 2), (2, 1), (1, 0), (0, 1))[s]
        j = lo[i] + k - dj; i -= di; k = j - lo[i]
        P.append((i, j))
    return P[::-1], S[n - 1, hi[n - 1] - lo[n - 1]]


def polku(a, b):
    (xa, da), (xb, db) = piirteet(a), piirteet(b)
    ka = lambda x: np.stack([x[i:i + 8].mean(0) for i in range(0, len(x) - 7, 8)])
    nor = lambda q: np.ascontiguousarray(q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), .1))
    A, B = nor(ka(xa)), nor(ka(xb))
    r = len(B) / len(A)
    m = np.arange(len(A)) * r
    lo, hi = np.clip(m - 400, 0, len(B) - 1).astype(np.int64), np.clip(m + 400, 0, len(B) - 1).astype(np.int64)
    lo[0], hi[-1] = 0, len(B) - 1
    P = np.array(dtw(A, B, nor(ka(da)), nor(ka(db)), .5, lo, hi)[0], float) * 8 + 3.5
    k = np.interp(np.arange(len(xa)), P[:, 0], P[:, 1])
    lo, hi = np.clip(k - 90, 0, len(xb) - 1).astype(np.int64), np.clip(k + 90, 0, len(xb) - 1).astype(np.int64)
    lo[0], hi[-1] = 0, len(xb) - 1
    P = np.array(dtw(*(np.ascontiguousarray(q) for q in (xa, xb, da, db)), 1.2, lo, hi)[0], float) / 40
    t = np.arange(0, P[-1, 0], .025)
    u = np.unique(P[:, 0])
    y = np.array([P[P[:, 0] == q, 1].mean() for q in u]) if len(u) < 5e4 else P[:, 1]
    return t, gaussian_filter1d(np.interp(t, u, y), 5)                                                 # 125 ms:n tasoitus


class Siirto:
    """s(t) = sama musiikin kohta uudessa levytyksessä. Kolmas levytys (tuki) antaa toisen reitin: niiden keskiarvo on tarkempi, ja ero kertoo, missä kohdistus on epävarma."""
    def __init__(self, vanha, uusi, tuki=None):
        self.a, self.b, self.P, self.tuki = mitat(vanha), mitat(uusi), {}, tuki
        for p, q in [(vanha, uusi)] + ([(vanha, tuki), (tuki, uusi)] if tuki else []):
            f = J / "build" / q / f"polku_{p}.npy"
            if not f.exists() or f.stat().st_mtime < max((J / "build" / n / "mitat.json").stat().st_mtime for n in (p, q)):
                np.save(f, np.stack(polku(mitat(p), mitat(q))))
            self.P[p, q] = np.load(f)
        self.n = vanha, uusi

    def __call__(self, t):
        """-> (ajat uudessa, epävarmuus s)"""
        v, u = self.n; suora = np.interp(t, *self.P[v, u])
        if not self.tuki:
            return suora, np.zeros(np.shape(t))
        kierto = np.interp(np.interp(t, *self.P[v, self.tuki]), *self.P[self.tuki, u])
        return .6 * suora + .4 * kierto, np.abs(suora - kierto)


def iskut_mitoista(n, m):
    """analysis/iskut.py mittausluvuista ilman äänitiedostoa: samat kaavat, kaistat tulevat mittarista."""
    import iskut as I
    v5 = lambda k, s: gaussian_filter1d(m["voima"][:, k].astype(float), s)[2::5]

    def nousut(*_):
        ulos = 0
        for k, ms, w in ((0, 14, .8), (1, 10, 1), (2, 8, 1), (3, 6, .8)):
            e, h = 10 * np.log10(v5(k, ms) + 1e-12), 12
            c = np.r_[0, np.cumsum(e)]; i = np.arange(h + 2, len(e) - h - 2); r = np.zeros(len(e))
            r[i] = (c[i + h + 2] - c[i + 2]) / h - (c[i - 1] - c[i - 1 - h]) / h
            ulos = ulos + w * np.maximum(0, r)
        return ulos

    def vuo(*_):
        B, d = m["sointi"].T, 8
        v, e = np.zeros(B.shape[1]), B[:, :-8]
        v[d:] = np.maximum(0, B[:, d:] - np.maximum(np.maximum(e, np.roll(e, 1, 0)), np.roll(e, -1, 0))).sum(0)
        v = np.roll(v, -d // 2)
        return gaussian_filter1d(v / (gaussian_filter1d(v, 400) + 1e-6), 3)

    def irrotukset(y, sr, A):
        e0, ulos = 10 * np.log10(v5(6, 3) + 1e-12), {}
        for k in ("pysahdys_1", "pysahdys_2", "valike_katko", "fermaatti", "katko", "suuri_tauko", "tauko_1", "tauko_2", "tauko_3"):
            if k in A:
                t = A[k]["t"]; i = int((t - 2) * 200); e = e0[i:int((t + 1.2) * 200)]; q = (i + np.arange(len(e))) / 200
                ennen = np.median(e[(q > t - 1.3) & (q < t - .5)]); soi = np.flatnonzero((q > t - .9) & (q < t + .6) & (e > ennen - 5))
                if len(soi) and e[(q > t + .5) & (q < t + .9)].mean() < ennen - 12:
                    ulos[k] = round(float(q[soi[-1]]), 3)
        return ulos

    class Hiljaa:                                                                                  # iskut.py kysyy vain, onko kohta hiljaa
        def __getitem__(self, s):
            return np.sqrt(m["voima"][max(0, s.start // 48):s.stop // 48 + 1, 7].astype(float))
    I.lataa, I.nousut, I.spektrivuo, I.irrotukset = (lambda n: (Hiljaa(), 48000)), nousut, vuo, irrotukset
    return I


def main(vanha, uusi, nimi, tuki=None):
    lue = lambda f: json.load(open(J / "annotations" / f"{f}_{vanha}.json", encoding="utf8"))
    s, a, i = Siirto(vanha, uusi, tuki), lue("ajat"), lue("iskut")
    A, ajat, epa = a["ajat"], {}, []
    I = iskut_mitoista(uusi, s.b)
    # tahdit ensin: puolinuotit tarttuvat uuden levytyksen omiin alukkeisiin, ja ankkuri, joka on tahdin alussa, seuraa niitä
    ta = np.array(sorted(a["tahdit"].values())); nt = s(ta)[0]
    puoli = np.sort(np.r_[ta, (ta[1:] + ta[:-1]) / 2]); g = s(puoli)[0]
    o = I.tarkenna(g, I.spektrivuo()); uusi_p = g + np.where(np.abs(o) >= .04, o, 0)

    def hetki(t):
        k = int(np.abs(puoli - t).argmin())
        return float(uusi_p[k] + (t - puoli[k])) if abs(puoli[k] - t) < .06 else float(s(t)[0])
    for k, v in A.items():
        q = {"t": round(hetki(v["t"]), 2)}
        if "loppu" in v:
            q["loppu"] = round(max(hetki(v["loppu"]), q["t"] + .05), 2)
        if "alukkeet" in v:
            q["alukkeet"] = [round(hetki(t), 2) for t in v["alukkeet"]]
        ajat[k] = q
        if s(v["t"])[1] > .15:
            epa.append(k)
    ulos = {"levytys": uusi, "nimi": nimi, "huom": f"GENEROITU (analysis/siirra.py {vanha} {uusi}): kuunteluoppaan ankkurit ja tahdit siirretty soinnin perusteella. Mitattu soitosta, ei äänitiedostosta: aika 0 = levyn ensimmäinen ääni. epavarmat = kaksi reittiä eroaa yli 0,15 s, tarkista korvalla.",
            "epavarmat": epa, "tahdit": {k: round(float(q), 2) for k, q in zip(sorted(a["tahdit"], key=int), nt)}}
    rivit = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in ajat.items())
    (J / "annotations" / f"ajat_{uusi}.json").write_text(json.dumps(ulos, ensure_ascii=False)[:-1].replace('"epavarmat"', '\n"epavarmat"').replace('"tahdit"', '\n"tahdit"') + ',\n"ajat": {\n' + rivit + "\n}}\n", encoding="utf8")

    def syke_ja_kutsut(*_):
        v = lambda k: np.clip(gaussian_filter1d(np.roll(e := 10 * np.log10(gaussian_filter1d(s.b["voima"][:, k].astype(float), 6)[2::5] + 1e-12), -7) - np.roll(e, 7), 1), 0, 18)
        x, n = np.array(i["syke"]), len(i["syke"]); y = s(x)[0]; vali = float((y[-1] - y[0]) / (n - 1))
        return [round(t, 3) for t in I.ketju_n((v(4) + v(5)) / 12, y[0] - .2, y[-1] + .4, n, vali, .10 * vali, .4)], I.kutsut(s.b["sointi"][:, 3:6].mean(1), ajat["patarumpukutsu"]["t"], ajat["lapimurto"]["t"])
    I.syke_ja_kutsut = syke_ja_kutsut
    I.main(uusi)
    print(f"{nimi}: epävarmoja ankkureita {len(epa)}/{len(A)}: {epa}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
