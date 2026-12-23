"""Musiikki näkyviin valmiisiin ruutuihin: soi.py ruudut kerros ulos [otos@osuus:osuus ... = koekuva]
Orkesterin voima on railojen valo, aksentti lähtee rannasta pulssina säröä pitkin, torvi on kultaa, vasket syventävät iltaruskon. Sama kieli kuin pilvi/README.md.
Kerros on valokerros.py:n mittatieto (peitto, matka, tuoreus), joten valo jää hänen ja puiden taakse. Säätö ei vaadi uutta renderöintiä."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter1d

J = Path(__file__).resolve().parent.parent
MATKA, FPS = 260.0, 24
_a = json.load(open(J / "annotations" / "ajat_kullervo1.json", encoding="utf8"))
AJAT, TAHDIT = {k: v["t"] for k, v in _a["ajat"].items()}, sorted(_a["tahdit"].values())
_t = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


class Soitto:
    """Voima (paisutukset), aksentit ja ryhmät äänestä."""
    def __init__(self):
        def lue(n):
            o = json.load(open(J / "build/kullervo1" / f"{n}.json", encoding="utf8"))
            return np.fromfile(J / "build/kullervo1" / f"{n}.f32", np.float32).reshape(-1, o["kanavia"]), {k["nimi"]: i for i, k in enumerate(o["kanavat"])}
        (o, on), (s, sn) = lue("ohjaus"), lue("soitin")
        e = gaussian_filter1d(o[:, on["orkesteri_taso"]].astype(float), 3)
        lo, hi = (gaussian_filter1d(f(e, 30 * 7), 30) for f in (minimum_filter1d, maximum_filter1d))
        self.v = .6 * np.clip((e - lo) / (hi - lo + .05), 0, 1) + .4 * np.clip((e - .35) / .5, 0, 1)          # paikallinen paisutus + todellinen taso
        a = e[:300]                                                                                          # alkukeinunta soi hiljaa: sen oma asteikko
        self.d = np.clip((a - np.percentile(a[25:], 5)) / (np.percentile(a[25:], 97) - np.percentile(a[25:], 5)), 0, 1.1)
        self.vask = gaussian_filter1d(s[:, sn["muut_vasket"]].astype(float), 6)
        q = json.load(open(J / "annotations" / "tapahtumat_kullervo1.json", encoding="utf8"))["aksentit"]
        ak = []
        for x in sorted((x for x in q if not x["laulu"] and x["voima01"] > .5), key=lambda x: -x["voima01"]):     # vahvin voittaa, väliä vähintään puolikas isku
            if all(abs(x["t"] - y[0]) > .42 for y in ak):
                ak.append((x["t"], x["voima01"]))
        self.ak = np.array(sorted(ak))
        self.torvi = [AJAT["torven_painot"] + k * (_a["ajat"]["torven_painot"]["loppu"] - AJAT["torven_painot"]) / 4 for k in range(4)]

    def voima(self, t):
        return float(np.interp(t * 30, np.arange(len(self.v)), self.v))

    def digi(self, t):
        return float(np.interp(t * 30, np.arange(300), self.d))

    def vasket(self, t):
        return float(np.interp(t * 30, np.arange(len(self.vask)), self.vask))

    def aksentit(self, t, kesto=2.2):
        return [(t - a, (v - .35) / .5) for a, v in self.ak if 0 <= t - a + .02 < kesto]

    def lyonti(self, t, vaim=.16):
        return min(1.3, sum(v * np.exp(-max(d, 0) / vaim) for d, v in self.aksentit(t, 1.2)))


def hehku(L):
    """Valon leviäminen linssissä: kolme sädettä."""
    p = cv2.resize(L, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    q = .55 * cv2.GaussianBlur(p, (0, 0), 1.2) + .32 * cv2.GaussianBlur(p, (0, 0), 4) + .22 * cv2.GaussianBlur(p, (0, 0), 12)
    return cv2.resize(q, (L.shape[1], L.shape[0]), interpolation=cv2.INTER_LINEAR)


def digi(x, t, S):
    """Digitaalinen Koli: korkeuskäyrät ja ruudukko hengittävät jousten voimalla; joka tahdin alku lähtee valona vuorelta katsojaa kohti."""
    h, w = x.shape[:2]
    y = np.linspace(0, 1, h)[:, None]
    g = np.full((h, 1), .16 + 1.9 * S.digi(t) + .6 * S.lyonti(t, .25))
    for a in [q for q in TAHDIT if 0 <= t - q < 1.3]:
        u = (t - a) / 1.3
        g += 2.6 * (1 - u) ** 1.2 * np.exp(-((y - (.30 + .80 * u ** 1.4)) / (.05 + .10 * u)) ** 2)
    g = np.repeat(g, w, 1)
    nimi = _t(np.arange(w) / w, .30, .34) * (1 - _t(np.arange(w) / w, .67, .71)) * (_t(y, .09, .12) * (1 - _t(y, .28, .31)))      # nimen teksti palaa tasaisesti
    return x * (1 + (g - 1) * (1 - nimi * float(_t(t, .9, 1.1) * (1 - _t(t, 6.4, 6.8)))))[..., None]


def soi(im, ker, t, S, nimi):
    x = (im[..., ::-1].astype(np.float32) / 255) ** 2.2                                                        # valo lasketaan lineaarisena
    v, l = S.voima(t), S.lyonti(t)
    h, w = x.shape[:2]
    if nimi == "a01":
        k = float(1 - _t(t, AJAT["teema_oktaavi"] + 1.6, AJAT["teema_oktaavi"] + 2.9))
        if k > 0:
            z = digi(x, t, S)
            z = z + hehku(np.maximum(z - x, 0).astype(np.float32)) * .9
            x = x * (1 - k) + z * k
        u = (t - AJAT["torvisointu"]) / 1.5                                                                    # torvet täyttävät soinnun: kultainen valo jään yli hänestä katsojaan
        if 0 < u < 1:
            y = np.linspace(0, 1, h)[:, None]
            b = np.exp(-((y - (.47 + .62 * u ** 2)) / (.012 + .11 * u)) ** 2) * (1 - u) ** .7 * _t(y, .455, .475)
            x = x + (x * 2.2 + .012) * (b[..., None] * np.array([1.0, .62, .22])).astype(np.float32)
        tausta = 1 - k
    else:
        tausta = 1.0
    if ker is not None:
        R, G, B = (ker[..., i].astype(np.float32) / 65535 for i in (2, 1, 0))
        d = np.where(R > .004, G / np.maximum(R, .004), 0) * MATKA
        if nimi != "a06":
            x = x * (1 - .60 * np.clip(cv2.GaussianBlur(R, (0, 0), 1.0) * 1.3, 0, 1))[..., None]                # railon oma tasainen hehku himmenee, musiikki tilalle
        syaani = np.full_like(R, .10 + 1.25 * v ** 1.8 + .9 * l) + .9 * B / np.maximum(R, .004) * (R > .004)
        kulta = np.zeros_like(R)
        for dt, a in S.aksentit(t):
            dt = max(dt, 0)
            syaani += 3.4 * a * np.exp(-dt / .85) * np.exp(-((d - 125 * dt) / (7 + 22 * dt)) ** 2)
        for a in S.torvi:
            if 0 <= t - a < 3:
                q = t - a
                kulta += 3.6 * np.exp(-q / 1.1) * np.exp(-((d - 95 * q) / (9 + 26 * q)) ** 2) + .8 * np.exp(-q / .9)
        val = np.clip(syaani / 3.5, 0, 1)[..., None]
        L = R[..., None] * (syaani[..., None] * (np.array([.16, .60, .92]) * (1 - val) + np.array([.62, .92, 1.0]) * val) + kulta[..., None] * np.array([1.0, .60, .18]))
        L = L.astype(np.float32) * .62
        x = x + L + hehku(L) * (.9 + .8 * v)
    r = np.clip((x[..., 0] - x[..., 2]) / (x[..., 0] + .02), 0, 1) * _t(x[..., 0], .10, .55)                     # iltarusko ja sen heijastus
    x = x * (1 + tausta * r[..., None] * S.vasket(t) * np.array([.62, .22, .05])).astype(np.float32)
    x = x * (1 + tausta * (.30 * (v - .55) + .13 * l))                                                           # koko kuvan valo hengittää
    x = np.where(x > .8, .8 + .2 * (1 - np.exp(-(x - .8) / .2)), x)
    return (np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1]


_S = None


def _yksi(q):
    global _S
    _S = _S or Soitto()
    cv2.setNumThreads(1)
    f, k, u, t, n = q
    ker = cv2.imread(k, cv2.IMREAD_UNCHANGED) if Path(k).exists() else None
    cv2.imwrite(u, soi(cv2.imread(f), ker, t, _S, n), [cv2.IMWRITE_JPEG_QUALITY, 97])


if __name__ == "__main__":
    A, K, U = (Path(x) for x in sys.argv[1:4])
    U.mkdir(parents=True, exist_ok=True)
    O = json.load(open(A / "otokset.json"))
    json.dump(O, open(U / "otokset.json", "w"))
    vain = {x.split("@")[0]: [float(q) for q in x.split("@")[1].split(":")] for x in sys.argv[4:]}
    T = []
    for n, t0, t1 in O:
        m = int(round((t1 - t0) * FPS))
        i_ = range(m) if not vain else [min(m - 1, int(q * m)) for q in vain.get(n, [])]
        (U / n).mkdir(exist_ok=True)
        T += [(str(A / n / f"{i:05d}.jpg"), str(K / n / f"{i:05d}.png"), str(U / n / f"{i:05d}.jpg"), t0 + i / FPS, n) for i in i_]
        puuttuu = [q[1] for q in T if q[4] == n and n != "a01" and not Path(q[1]).exists()]
        if puuttuu:
            print("KERROS PUUTTUU", n, len(puuttuu))
    with ProcessPoolExecutor(10) as p:
        list(p.map(_yksi, T, chunksize=4))
    print("valmis", len(T), "ruutua ->", U)
