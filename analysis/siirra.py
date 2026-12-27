r"""Kuunteluoppaan ajat levytyksestä toiseen: .venv\Scripts\python.exe analysis\siirra.py kullervo1 berglund1970 "Berglund / Bournemouth SO 1970" berglund1985

Lukee   build/<levytys>/mitat.{voima,sointi,savel,json} (analysis/mittari.cjs: vain mittauslukuja, ei ääntä) sekä annotations/ajat_ ja iskut_<vanha>.json; jos on, tarkistetut_<uusi>.json (silmällä varmistetut hetket)
Kirjoittaa annotations/ajat_<uusi>.json (samat ankkurit, tahdit ja alukkeet) ja iskut_<uusi>.json. Kolmas sana on levytyksen koko nimi, neljäs tukilevytys.
1) Karkea kohdistus: puolisävelten voima 5 kertaa sekunnissa (dynaaminen ohjelmointi).  2) Tarkka: 40 kertaa sekunnissa karkean polun ympärillä, sävelet ja alukkeet.
3) Tahti kerrallaan: tahdin sävelet etsitään uudesta kahta reittiä (suoraan ja tukilevytyksen kautta), tempo ei saa nykiä; reittien ero kertoo epävarmuuden.  4) Puolinuotit tarttuvat uuden levytyksen omiin alukkeisiin (iskut.py)."""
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


def savelet(m):
    """Sävelkuva 5 ms:n välein: sointiväri ja yleisvoima pois, vain mitkä sävelet soivat."""
    S = m["savel"] - np.percentile(m["savel"], 20, axis=0)[None]
    x = np.clip(S - (np.percentile(S, 99.5) - 45), 0, None) / 45
    x = gaussian_filter1d(np.clip(x - uniform_filter1d(x, 9, 1) * .8, 0, None), 1.0, axis=0)
    return np.ascontiguousarray(np.repeat(x, 5, 0)[:len(m["sointi"])].astype(np.float32))


@numba.njit(parallel=True, cache=True)
def samuus(Xa, Xb, ta, C, Q):
    """S[k, i, j]: kuinka hyvin vanhan levytyksen tahti k vastaa uuden levytyksen väliä C[k, i] ... C[k+1, j]"""
    K, I = C.shape
    S = np.full((K - 1, I, I), -9.0, np.float32)
    for k in numba.prange(K - 1):
        A = np.zeros((Q, Xa.shape[1]), np.float32)
        for q in range(Q):
            A[q] = Xa[min(len(Xa) - 1, int((ta[k] + (q + .5) / Q * (ta[k + 1] - ta[k])) * 200))]
        na = np.sqrt((A * A).sum()) + .3
        for i in range(I):
            for j in range(I):
                d = C[k + 1, j] - C[k, i]
                if not .62 < d / (ta[k + 1] - ta[k]) < 1.75:
                    continue
                s, n = 0.0, 0.0
                for q in range(Q):
                    v = max(0, min(len(Xb) - 1, int((C[k, i] + (q + .5) / Q * d) * 200)))
                    for p in range(A.shape[1]):
                        s += A[q, p] * Xb[v, p]; n += Xb[v, p] ** 2
                S[k, i, j] = s / (na * (np.sqrt(n) + .3))
    return S


@numba.njit(cache=True)
def ketjuta(S, ta, C, jous, lam):
    """Paras tahtien ketju: samuus miinus tempon nykäykset (tempo verrataan vanhan levytyksen rubatoon; taukojen kohdalla jous on pieni)."""
    K, I = C.shape
    V, E = S[0].copy(), np.zeros((K - 1, I, I), np.int16)
    for k in range(1, K - 1):
        U = np.full((I, I), -1e9, np.float32)
        for i in range(I):
            for j in range(I):
                if S[k, i, j] < -8:
                    continue
                r, b, bi = np.log((C[k + 1, j] - C[k, i]) / (ta[k + 1] - ta[k])), -1e9, 0
                for h in range(I):
                    if V[h, i] < -1e8 or S[k - 1, h, i] < -8:
                        continue
                    q = np.log((C[k, i] - C[k - 1, h]) / (ta[k] - ta[k - 1])); v = V[h, i] - lam * jous[k] * min((r - q) ** 2 / .0036, 30.0)
                    if v > b:
                        b, bi = v, h
                U[i, j] = b + S[k, i, j]; E[k, i, j] = bi
        V = U
    f = int(V.argmax()); i, j = f // I, f % I
    o = [j, i]
    for k in range(K - 2, 0, -1):
        h = E[k, i, j]; o.append(h); i, j = h, i
    return o[::-1]


TAUOT = ("pysahdys_1", "pysahdys_2", "valike_katko", "fermaatti", "katko", "suuri_tauko", "tauko_1", "tauko_2", "tauko_3", "kooda", "syke", "sointu_1", "sointu_2", "sointu_3", "loppukuvio", "viimeinen", "muisto_huilu", "F_duuri")


class Siirto:
    """s(t) = sama musiikin kohta uudessa levytyksessä. Yksikkö on tahti: sen sävelet etsitään uudesta niin, että tempo elää uskottavasti.
    Kolmas levytys (tuki) antaa toisen riippumattoman reitin: ero kertoo, missä kohdistus on epävarma, ja lopullinen haku käyttää molempia malleina."""
    def __init__(self, vanha, uusi, tuki):
        self.b = mitat(uusi)
        a = json.load(open(J / "annotations" / f"ajat_{vanha}.json", encoding="utf8"))
        T = [a["tahdit"][k] for k in sorted(a["tahdit"], key=int)]
        for t in sorted({v["t"] for v in a["ajat"].values() if v["t"] > T[-1] + .7}):                  # tahtikartan jälkeen ankkurien välit jaetaan tahdin mittaisiin paloihin
            if t - T[-1] >= .75:
                p, m = T[-1], max(1, round((t - T[-1]) / 1.45)); T += [p + (t - p) * q / m for q in range(1, m + 1)]
        self.T = T = np.array(T)
        jous = np.array([.12 if min(abs(t - a["ajat"][k]["t"]) for k in TAUOT if k in a["ajat"]) < 2.2 else 1.0 for t in T])
        P = {}
        for p, q in ((vanha, uusi), (vanha, tuki), (tuki, uusi)):
            f = J / "build" / q / f"polku_{p}.npy"
            if not f.exists() or f.stat().st_mtime < max((J / "build" / n / "mitat.json").stat().st_mtime for n in (p, q)):
                np.save(f, np.stack(polku(mitat(p), mitat(q))))
            P[p, q] = np.load(f)
        X = {n: savelet(mitat(n)) for n in (vanha, uusi, tuki)}

        def hae(mallit, arvio, var, dt, Q):
            C = np.maximum(arvio[:, None] + np.arange(-var, var + 1e-6, dt)[None], 0.0) + np.arange(int(2 * var / dt + 1.5))[None] * 1e-6
            S = sum(samuus(X[n], X[u], ta, C, Q) for n, ta, u in mallit) / len(mallit)
            return C[np.arange(len(T)), ketjuta(S.astype(np.float32), T, C, jous, .1)]
        st = np.interp(T, *P[vanha, tuki]); su = .6 * np.interp(T, *P[vanha, uusi]) + .4 * np.interp(st, *P[tuki, uusi])
        yt = hae([(vanha, T, tuki)], st, .6, .02, 12)
        if (J / "annotations" / f"tarkistetut_{tuki}.json").exists():                               # tuen hetket on jo varmistettu silmällä: käytetään niitä
            b = json.load(open(J / "annotations" / f"ajat_{tuki}.json", encoding="utf8"))
            q = np.array(sorted({**{a["tahdit"][k]: b["tahdit"][k] for k in a["tahdit"]}, **{v["t"]: b["ajat"][k]["t"] for k, v in a["ajat"].items()}}.items()))
            yt = np.interp(T, q[:, 0], np.maximum.accumulate(q[:, 1]))
        y1, y2 = hae([(vanha, T, uusi)], su, .6, .02, 12), hae([(tuki, yt, uusi)], su, .6, .02, 12)
        self.ero = np.abs(y1 - y2)
        self.y = hae([(vanha, T, uusi), (tuki, yt, uusi)], (y1 + y2) / 2, max(.12, min(.3, float(np.percentile(self.ero, 95)))), .01, 24)

    def __call__(self, t):
        """-> (ajat uudessa, epävarmuus s)"""
        k = np.clip(np.searchsorted(self.T, t, side="right") - 1, 0, len(self.T) - 2)
        r = (self.y[k + 1] - self.y[k]) / (self.T[k + 1] - self.T[k])                                 # reunojen yli jatketaan viimeisellä tempolla
        return self.y[k] + (np.asarray(t) - self.T[k]) * r, np.interp(t, self.T, self.ero)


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


def main(vanha, uusi, nimi, tuki):
    lue = lambda f: json.load(open(J / "annotations" / f"{f}_{vanha}.json", encoding="utf8"))
    s, a, i = Siirto(vanha, uusi, tuki), lue("ajat"), lue("iskut")
    A, ajat, epa = a["ajat"], {}, []
    f = J / "annotations" / f"tarkistetut_{uusi}.json"
    V = json.load(open(f, encoding="utf8")) if f.exists() else {"ajat": {}, "alukkeet": {}, "loput": {}}
    if V["ajat"]:                                                                                  # tarkistettu hetki taivuttaa tahteja ympärillään, vaikutus loppuu 2,8 sekunnissa
        t = np.array(sorted({**{A[k]["t"]: y for k, y in V["ajat"].items()}, **{a["tahdit"][k]: y for k, y in V.get("tahdit", {}).items()}}.items())); x, r = t[:, 0], t[:, 1] - s(t[:, 0])[0]
        n = [q for q in np.r_[x - 2.8, x + 2.8] if np.abs(x - q).min() > 2.79]; j = np.argsort(np.r_[x, n]); s.y = s.y + np.interp(s.T, np.r_[x, n][j], np.r_[r, np.zeros(len(n))][j])
    I = iskut_mitoista(uusi, s.b)
    # tahdit ensin: puolinuotit tarttuvat uuden levytyksen omiin alukkeisiin, ja ankkuri, joka on tahdin alussa, seuraa niitä
    ta = np.array(sorted(a["tahdit"].values())); nt = s(ta)[0]
    puoli = np.sort(np.r_[ta, (ta[1:] + ta[:-1]) / 2]); g = s(puoli)[0]
    tark = I.tarkenna
    I.tarkenna = lambda q, vuo: (lambda o: np.where(np.abs(o) <= .10, o, 0))(tark(q, vuo))              # kohdistus on jo ruudun tarkka: yli 0,1 s:n siirto olisi naapuriääni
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
        if k in V["ajat"]:
            q["t"] = V["ajat"][k]
        if k in V["alukkeet"]:
            q["alukkeet"] = V["alukkeet"][k]
        if "loppu" in q:
            q["loppu"] = V["loput"].get(k, max(q["loppu"], round(q["t"] + .05, 2)))
        ajat[k] = q
        if s(v["t"])[1] > .10 and k not in V["ajat"]:
            epa.append(k)
    ulos = {"levytys": uusi, "nimi": nimi, "huom": f"GENEROITU (analysis/siirra.py {vanha} {uusi}): kuunteluoppaan ankkurit ja tahdit siirretty soinnin perusteella. Mitattu äänestä (analysis/mittari.cjs), varmistetut hetket tarkistetut_{uusi}.json: aika 0 = levyn ensimmäinen ääni. epavarmat = kaksi reittiä eroaa yli 0,10 s, tarkista korvalla.",
            "epavarmat": epa, "tahdit": {k: round(float(q), 2) for k, q in zip(sorted(a["tahdit"], key=int), nt)}}
    rivit = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in ajat.items())
    (J / "annotations" / f"ajat_{uusi}.json").write_text(json.dumps(ulos, ensure_ascii=False)[:-1].replace('"epavarmat"', '\n"epavarmat"').replace('"tahdit"', '\n"tahdit"') + ',\n"ajat": {\n' + rivit + "\n}}\n", encoding="utf8")

    def syke_ja_kutsut(*_):
        v = lambda k: np.clip(gaussian_filter1d(np.roll(e := 10 * np.log10(gaussian_filter1d(s.b["voima"][:, k].astype(float), 6)[2::5] + 1e-12), -7) - np.roll(e, 7), 1), 0, 18)
        x, n = np.array(i["syke"]), len(i["syke"]); y = s(x)[0]; vali = float((y[-1] - y[0]) / (n - 1))
        ly = [round(t, 3) for t in I.ketju_n((v(4) + v(5)) / 12, y[0] - .2, y[-1] + .4, n, vali, .10 * vali, .4)]
        ly[0] = ajat["syke"]["t"] if abs(ly[0] - ajat["syke"]["t"]) < .35 else ly[0]                 # ensimmäinen näppäys alkaa hiljaisuudesta: se on tarkistettu hetki
        ku = V.get("kutsut") or None                                                                  # silmällä varmistetut patarummun kutsut voittavat haun
        return ly, ku or I.kutsut(s.b["sointi"][:, 3:6].mean(1), ajat["patarumpukutsu"]["t"], ajat["lapimurto"]["t"])
    I.syke_ja_kutsut = syke_ja_kutsut
    I.main(uusi)
    print(f"{nimi}: epävarmoja ankkureita {len(epa)}/{len(A)}: {epa}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
