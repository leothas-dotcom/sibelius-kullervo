"""Punkaharju kevättalvella (aalto 3): kapea mäntyharju kahden veden välissä, märkä tie, petäjät, haalistunut jää ja penger aavan selän yli.
Näyttämö: +y = harjutie kaakkoon (kohti harjun päätä), origo bussipysäkillä, tie z = 0, järven pinta z = Harju.JZ. Koneisto, ei kohtauksia: hetket annetaan funktioina ajasta.
Maaston pohja: .venv/Scripts/python.exe elokuva/harju_maa.py (syntyy itsestään, jos se puuttuu)."""
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
POHJA = JUURI / "build" / "elokuva" / "harju" / "pohja.npz"
LATVAT = POHJA.with_name("latvat.npz")
KESKI = [(-1650, 860), (-850, 567), (-650, 370), (-450, 210), (-250, 80), (-50, 40)]                # harjunauhan keskilinja aineistossa
ASKEL = 2.5                                                                                         # lähikartan ruutu, m
PENGER_O = (0.0, 2800.0)                                                                            # penkereen origo aineistossa: Puruveden aava selkä
TARKKA = os.environ.get("TARKKA") == "1"                                                            # 4K-renderöinti; muuten kaikki ennallaan
UV = "kuvakohta" if TARKKA else "uv"                                                                # "uv" on Cyclesin varaama nimi: se lukee nollaa, joten neulasten väleissä ei ollut reikiä eikä räntäviirulla pehmeää reunaa. 960-kuvat hyväksyttiin niin


def pohja():
    """Kääntää korkeusmallin näyttämön suuntaan, tasoittaa 10 metrin ruudut rannoiksi ja etsii harjun keskilinjan."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d, map_coordinates
    d = np.load(JUURI / "build/elokuva/maasto/harju.npz")
    z, j, x, y = d["z"].astype(float), d["jarvi"], d["x"], d["y"]
    sd = (distance_transform_edt(~j) - distance_transform_edt(j)) * 10
    sd = gaussian_filter(sd, .8)
    z = gaussian_filter(np.where(j, 0, np.maximum(z, .35)), .6)
    hae = lambda A, e, n, k=3: map_coordinates(A, [(np.asarray(e) - x[0]) / 10, (np.asarray(n) - y[0]) / 10], order=k, mode="nearest")
    K = np.array(KESKI, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(K, axis=0).T))]
    q = np.arange(0, L[-1] + 1, 5.0)
    c = np.column_stack([np.interp(q, L, K[:, 0]), np.interp(q, L, K[:, 1])])
    r = np.arange(-160, 161, 2.0)
    for _ in range(6):                                                                              # linja hakeutuu rantojen puoliväliin
        c = gaussian_filter1d(c, 6, axis=0, mode="nearest")
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nv = np.column_stack([t[:, 1], -t[:, 0]])
        A = hae(sd, c[:, :1] + nv[:, :1] * r, c[:, 1:] + nv[:, 1:] * r, 1) > 0
        for i, a in enumerate(A):
            m = 80 if a[80] else int(np.argmin(np.where(a, np.abs(r), 1e9)))
            p0 = m - int(np.argmin(np.r_[a[:m + 1][::-1], False])) + 1
            p1 = m + int(np.argmin(np.r_[a[m:], False])) - 1
            if p1 > p0 and r[p1] - r[p0] < 130:
                c[i] += nv[i] * (r[p0] + r[p1]) / 2 * .8
    c = gaussian_filter1d(c, 8, axis=0, mode="nearest")
    i0 = int(np.argmin(np.hypot(c[:, 0] + 650, c[:, 1] - 380)))
    o = c[i0]
    su = c[i0 + 14] - c[i0 - 14]
    su /= np.linalg.norm(su)
    ri = np.array([su[1], -su[0]])                                                                  # näyttämön +x
    kX, kY = (c - o) @ ri, (c - o) @ su
    ys = np.arange(-900, 1101, 5.0)
    jj = np.argsort(kY)
    tx = np.interp(ys, kY[jj], kX[jj])
    s = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
    tx = gaussian_filter1d(tx * s((np.abs(ys) - 45) / 140), 7)                                      # pysäkin kohdalla tie on suora x = 0
    X, Y = np.meshgrid(np.arange(-320, 320 + 1, ASKEL), np.arange(-900, 1100 + 1, ASKEL), indexing="ij")
    E, Nn = o[0] + X * ri[0] + Y * su[0], o[1] + X * ri[1] + Y * su[1]
    H, SD = gaussian_filter(hae(z, E, Nn, 1), 1.6), gaussian_filter(hae(sd, E, Nn), 1.2)
    ty = hae(z, o[0] + tx * ri[0] + ys * su[0], o[1] + tx * ri[1] + ys * su[1], 1)
    tz = gaussian_filter1d(np.maximum(ty, 2.2), 12)
    z0 = float(np.interp(0, ys, tz))
    tz = z0 + (tz - z0) * s((np.abs(ys) - 40) / 120)
    paa = float(ys[(np.interp(ys, ys, hae(sd, o[0] + tx * ri[0] + ys * su[0], o[1] + tx * ri[1] + ys * su[1], 1)) > 4) & (ys > 0)].max())
    POHJA.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(POHJA, H=H.astype(np.float32), SD=SD.astype(np.float32), tx=tx, tz=tz, ty=ys, o=o, su=su, ri=ri, jz=-z0, kz=z.astype(np.float32), ksd=sd.astype(np.float32), kx=x, ky=y)
    print("origo", o.round(1), "suunta", su.round(3), "järvi", -z0, "tie x", tx[::20].round(0), "tie z", (tz - z0)[::20].round(1), "maata tien kohdalla y <", paa)


HAVUT = POHJA.with_name("havut4k.png")


def havukuva():
    """4K-tilan männynoksa: valmiin kuvan neulaset olisivat 4K:ssa pisteen levyisiä ja kohinanpoisto sulattaisi ne sileäksi läikäksi. Sama oksa, sama koko ja peitto, mutta harvemmat ja paksummat neulaset."""
    import cv2
    from scipy.ndimage import distance_transform_edt
    k = JUURI / "build/elokuva/pinnat/pine_tree_01/textures"
    A = cv2.imread(str(k / "pine_tree_01_twig_alpha_1k.png"), cv2.IMREAD_UNCHANGED)[..., 2] / 65535.0
    D, K, n0 = cv2.imread(str(k / "pine_tree_01_twig_diff_1k.png")), 2, 1024
    B = cv2.resize(A.astype(np.float32), (n0 * K, n0 * K), interpolation=cv2.INTER_LINEAR)
    tausta = cv2.morphologyEx((A < .4).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)) > 0
    for (y0, y1, x0, x1), juuri, karki, tyvi, n, pit, lev, kulma, si in (((0, 462, 0, 262), (140, 445), (130, 88), .28, 12, 126, 15, 46, 3), ((318, 545, 636, 1016), (676, 478), (905, 436), .12, 11, 114, 13, 44, 5)):
        r, u8 = np.random.default_rng(si), np.zeros(B.shape, np.uint8)
        j, e = np.array(juuri, float) * K, np.array(karki, float) * K
        L = np.linalg.norm(e - j)
        ax = (e - j) / L
        cv2.line(u8, tuple(int(q) for q in j), tuple(int(q) for q in e), 255, 9 * K)
        for i in range(n):
            for puoli in (-1, 1):
                u = tyvi + (1 - tyvi) * (i + r.uniform(-.25, .25) + .5) / n
                c = puoli * math.radians(np.interp(u, [tyvi, .8, 1], [kulma, kulma * .8, kulma * .28]) + r.normal(0, 5))
                d = np.array([ax[0] * math.cos(c) - ax[1] * math.sin(c), ax[0] * math.sin(c) + ax[1] * math.cos(c)])
                l, nv, w, q = pit * K * np.interp(u, [tyvi, tyvi + .2, 1], [.7, 1, .75]) * r.uniform(.85, 1.1), np.array([-d[1], d[0]]), lev * K / 2, j + ax * L * u
                cv2.fillPoly(u8, [np.array([q - nv * w * .7, q + d * l * .35 - nv * w, q + d * l, q + d * l * .35 + nv * w, q + nv * w * .7]).round().astype(np.int32)], 255, cv2.LINE_AA)
        m = np.zeros((n0, n0), np.uint8)
        m[y0:y1, x0:x1] = tausta[y0:y1, x0:x1]
        m = cv2.resize(m, u8.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
        B[m] = u8[m] / 255.0
    j = distance_transform_edt(~((A > .6) & (D.max(2) > 12)), return_distances=False, return_indices=True)             # väri lähimmästä oikeasta neulasesta, myös niiden väliin
    HAVUT.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(HAVUT), np.dstack([cv2.resize(D[j[0], j[1]], u8.shape[::-1], interpolation=cv2.INTER_LINEAR), (B * 255).clip(0, 255).astype(np.uint8)]))


if __name__ == "__main__" and "bpy" not in sys.modules:
    havukuva() if "havut" in sys.argv else pohja()
    sys.exit()

import bpy  # noqa: E402

import hanki as HK  # noqa: E402
import ilma as IL  # noqa: E402
import liike as M  # noqa: E402
import metsa as ME  # noqa: E402
import nayttamo as N  # noqa: E402
import paikat as Q  # noqa: E402
import pysakki as PY  # noqa: E402
import ranta as RA  # noqa: E402
import tuisku as TS  # noqa: E402
from otos import T  # noqa: E402
from solmut import S, uusi  # noqa: E402

S_ = M.pehmea
NOSTO = 2.4                                                                           # 10 metrin malli ja tasoitus madaltavat kapean laen: palautetaan
LEV = 3.3                                                                             # asfaltin puolileveys, m


def _bilin(A, u, v):
    """Ruudukon arvo välipisteissä (reunoilla lähin)."""
    u, v = np.clip(u, 0, A.shape[0] - 1.001), np.clip(v, 0, A.shape[1] - 1.001)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    return (A[i, j] * (1 - a) + A[i + 1, j] * a) * (1 - b) + (A[i, j + 1] * (1 - a) + A[i + 1, j + 1] * a) * b


# ---------- maa ----------

class Harju:
    """Harjun yksi korkeusfunktio (käy kaikkialle, minne metsa.Maa). Luettavaa: JZ järven pinnan korkeus, PAA harjun pään y, kaista(y) tien keskilinjan x, tie_z(y) tien korkeus, ranta(x, y) matka rannasta (+ maalla).
    pysakki=False jättää syvennyksen pois. Puut annetaan sulattaa(P):lle ennen verkkoja: rungon juurelta lumi on sulanut."""
    PAA = 815.0

    def __init__(self, pysakki=True, lumi=.50):
        if not POHJA.exists():
            subprocess.run([str(JUURI / ".venv/Scripts/python.exe"), str(Path(__file__).resolve())], check=True, cwd=str(JUURI))
        self.d = {k: v for k, v in np.load(POHJA).items()}
        self.JZ = float(self.d["jz"]) - NOSTO
        self.z0, self.tz, self.nousu, self.uppo, self.polut, self.aukiot = 0.0, 0.0, 0.0, .05, [], ()
        self.lumisuus, self.sula = lumi, None
        self.levennys = [(3.4, 1.7, 8.5), (5.3, 1.75, 3.2)] if pysakki else []              # (keski x, puolileveys, puolipituus): syvennys ja katoksen laatta
        y = np.arange(-880, 900, 10.0)
        self.tiet = [(np.column_stack([self.kaista(y), y]), LEV)] + ([(np.array([[3.4, -8.5], [3.4, 8.5]]), 1.7), (np.array([[5.3, -3.2], [5.3, 3.2]]), 1.75)] if pysakki else [])

    # --- pohjakartta
    def kaista(self, y):
        return np.interp(y, self.d["ty"], self.d["tx"])

    def tie_z(self, y):
        return np.interp(y, self.d["ty"], self.d["tz"]) + self.d["jz"]

    def _kartta(self, x, y):
        """Korkeus järvestä ja matka rannasta: lähellä tarkka kartta, kaukana alkuperäinen."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        d = self.d
        u, v = (x + 320) / ASKEL, (y + 900) / ASKEL
        h, s = _bilin(d["H"], u, v), _bilin(d["SD"], u, v)
        ulk = (u < 0) | (v < 0) | (u > d["H"].shape[0] - 1) | (v > d["H"].shape[1] - 1)
        if ulk.any():
            e, n = d["o"][0] + x[ulk] * d["ri"][0] + y[ulk] * d["su"][0], d["o"][1] + x[ulk] * d["ri"][1] + y[ulk] * d["su"][1]
            a, b = (e - d["kx"][0]) / 10, (n - d["ky"][0]) / 10
            h, s = h.copy(), s.copy()
            h[ulk], s[ulk] = _bilin(d["kz"], a, b), _bilin(d["ksd"], a, b)
        return h, s

    def ranta(self, x, y):
        s = self._kartta(x, y)[1]
        return s + 1.7 * RA.kohina(x, y, 9, 3, 21)

    def sivu(self, x, y):
        """Matka tien keskiviivasta, + oikealla."""
        k = np.gradient(self.d["tx"], self.d["ty"])
        return (np.asarray(x, float) - self.kaista(y)) / np.sqrt(1 + np.interp(y, self.d["ty"], k) ** 2)

    def etaisyys(self, x, y, vain_tiet=False):
        """Matka asfaltin tai katoksen laatan reunasta (negatiivinen = sen päällä)."""
        d = np.abs(self.sivu(x, y)) - LEV
        for kx, w, l in self.levennys:
            qx, qy = np.abs(np.asarray(x, float) - kx) - w, np.maximum(np.abs(np.asarray(y, float)) - l, 0)
            d = np.minimum(d, np.where(qx > 0, np.hypot(qx, qy), np.maximum(qx, qy) + np.minimum(qy, 0)))
        return d

    def tieosuus(self, x, y):
        return 1 - S_(self.etaisyys(x, y), -.05, .05)

    def sulattaa(self, P):
        """Rungot (n, 2+): niiden juurelta lumi on sulanut. Kutsutaan ennen verkkoja."""
        q = .25
        P = np.asarray(P, float)
        x0, y0 = P[:, 0].min() - 3, P[:, 1].min() - 3
        A = np.zeros((int((P[:, 0].max() + 3 - x0) / q) + 2, int((P[:, 1].max() + 3 - y0) / q) + 2), np.float32)
        g = np.arange(-8, 9)
        gx, gy = np.meshgrid(g, g, indexing="ij")
        for a, b in P[:, :2]:
            i, j = int(round((a - x0) / q)), int(round((b - y0) / q))
            k = 1 - S_(np.hypot(gx * q, gy * q), .45, 1.7)
            w = (slice(max(i - 8, 0), i + 9), slice(max(j - 8, 0), j + 9))
            o_ = A[w]
            A[w] = np.maximum(o_, k[-o_.shape[0]:, -o_.shape[1]:] if i < 8 or j < 8 else k[:o_.shape[0], :o_.shape[1]])
        self.sula = (A, x0, y0, q)

    def lumi(self, x, y, d=None):
        """Lumen peitto 0..1: laikkuja, rungon juurelta sulanut. Sama luku antaa paksuuden ja värin."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        k = .62 * RA.kohina(x, y, 7.5, 3, 31) + .38 * RA.kohina(x, y, 1.7, 3, 32) + .16 * RA.kohina(x, y, .4, 2, 33)
        if self.sula is not None:
            A, x0, y0, q = self.sula
            u, v = (x - x0) / q, (y - y0) / q
            s = _bilin(A, u, v) * ((u > 0) & (v > 0) & (u < A.shape[0] - 1) & (v < A.shape[1] - 1))
            k = k - .75 * s
        return S_(k, .5 - self.lumisuus - .06, .5 - self.lumisuus + .10)

    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        h, s = self._kartta(x, y)
        s = s + 1.7 * RA.kohina(x, y, 9, 3, 21)
        h = (h + NOSTO * S_(s, 4, 30)) * S_(s, -1, 15) + .045 * np.clip(s, 0, 8)                    # rantapenkka
        h = np.where(s > 0, h, np.maximum(.16 * s, -3)) + self.JZ
        d = self.etaisyys(x, y)
        w = S_(d, .9, 13)
        maalla = S_(s, 0, 5)
        lu = self.lumi(x, y)
        mets = h + maalla * (.30 * RA.kohina(x, y, 5.5, 3, 4) + .08 * RA.kohina(x, y, 1.1, 2, 8) + .020 * RA.kohina(x, y, .28, 2, 9))
        tie_z = self.tie_z(y)
        u = self.sivu(x, y)
        ura = -.013 * sum(np.exp(-((np.abs(u) - c) / .26) ** 2) for c in (.78, 2.35))
        asf = tie_z - .010 * np.abs(u) + ura + .003 * RA.kohina(x + .4 * y, y - .4 * x, 2.6, 2, 9)
        piennar = tie_z - .05 - .10 * S_(d, .2, 3) + .05 * RA.kohina(x, y, .8, 3, 12) * S_(d, 0, .5)
        z = np.where(d < 0, asf, piennar * (1 - w) + mets * w)
        z = z + S_(d, .7, 1.5) * maalla * lu * (.10 + .05 * RA.kohina(x, y, 2.3, 2, 14))              # lumilaikku on paksumpi kuin paljas maa
        return z + self.valli(x, y, d)

    def valli(self, x, y, d):
        """Vanha aurausvalli: matala, katkeileva, jyrkkä tien puolelta."""
        k = S_(RA.kohina(x, y, 4.5, 3, 41), -.55, .25)
        return k * (.27 + .13 * RA.kohina(x, y, .9, 3, 42) + .05 * RA.kohina(x, y, .22, 2, 43)) * S_(d, .02, .42) * (1 - S_(d, .55, 1.75))

    _z = __call__

    def pinta(self, x, y):
        """Pinnan aineen luvut verkkoon: u sivu tien keskeltä, d matka asfaltin reunasta, lumi, valli."""
        d = self.etaisyys(x, y)
        return dict(u=self.sivu(x, y), d=np.clip(d, -4, 6), lumi=np.maximum(self.lumi(x, y) * S_(d, .6, 1.4), 0), valli=np.clip(self.valli(x, y, d) / .14, 0, 1), tie=1 - S_(d, -.05, .05))


class Penger(Harju):
    """Tie kapealla kivipenkereellä aavan selän yli: suora, x = 0, y -900..900. Origo on Puruveden selällä, suunta sama kuin harjulla, joten valo jatkuu."""
    def __init__(self, leveys=5.2, korkeus=2.3):
        super().__init__(pysakki=False)
        self.d["o"], self.JZ, self.puoli = np.array(PENGER_O), -korkeus, leveys
        self.tiet = [(np.array([[0.0, -1500.0], [0.0, 1500.0]]), LEV)]

    kaista = lambda self, y: np.zeros(np.shape(y))
    tie_z = lambda self, y: np.zeros(np.shape(y))
    sivu = lambda self, x, y: np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))[0]

    def _kartta(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        d = self.d
        e, n = d["o"][0] + x * d["ri"][0] + y * d["su"][0], d["o"][1] + x * d["ri"][1] + y * d["su"][1]
        a, b = (e - d["kx"][0]) / 10, (n - d["ky"][0]) / 10
        h, s = _bilin(d["kz"], a, b), _bilin(d["ksd"], a, b)
        if TARKKA:
            return h, np.minimum(s, np.maximum((np.abs(x) - 420) * .5, -60))                         # 4K: saaren pää laskee loivasti veteen, ei katkea pystysuoraan
        return h, np.where(np.abs(x) < 420, np.minimum(s, -60), s)                                   # saaret penkereen vierestä pois: selkä on aava

    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        a = np.abs(x)
        d = a - LEV
        ura = -.013 * sum(np.exp(-((a - c) / .26) ** 2) for c in (.78, 2.35))
        asf = -.010 * a + ura + .003 * RA.kohina(x + .4 * y, y - .4 * x, 2.6, 2, 9)
        lu = self.lumi(x, y)
        luiska = -.06 - .06 * S_(d, .1, 1.6) + .03 * RA.kohina(x, y, .7, 3, 12) - (a - self.puoli).clip(0) * .62
        kivi = S_(a, self.puoli, self.puoli + .8) * (.24 * RA.kohina(x, y, .85, 2, 15) + .10 * RA.kohina(x, y, .35, 2, 16))
        z = np.where(d < 0, asf, luiska + kivi + S_(d, .5, 1.3) * lu * .07)
        return np.maximum(z, self.JZ - 1.5) + self.valli(x, y, d) * .8

    _z = __call__

    def ranta(self, x, y):
        a = self.puoli + (-self.JZ - .1) / .62
        return np.maximum(a - np.abs(np.asarray(x, float)) + .5 * RA.kohina(x, y, 3, 2, 21), self._kartta(x, y)[1])


# ---------- aineet ----------

def m_maa(jz=-5.0, aikaan=None):
    """Märkä asfaltti, sohjo, likainen valli, lumilaikut ja kanervikon karike yhdessä aineessa. Säädöt: markyys (0..1), aika (s) ja sade (0..1, renkaat lätäköissä)."""
    m, s, ul = uusi("Harjun maa")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    u, d, lu, va = (s.attr(k, "Fac") for k in ("u", "d", "lumi", "valli"))
    aika, sade, mar = s.arvo("aika"), s.arvo("sade", 0.0), s.arvo("markyys", 1.0)
    # --- asfaltti
    uv = s.v("DIVIDE", P, (2.2, 2.2, 2.2))
    def kuva(f, data=False, k="asphalt_02", v=uv, tapa="FLAT"):
        x = s.n("ShaderNodeTexImage", {"Vector": v}, "Color", projection=tapa)
        x.node.image = bpy.data.images.load(str(Q.PIN / k / f), check_existing=True)
        if data:
            x.node.image.colorspace_settings.name = "Non-Color"
        return x
    au = s.m("ABSOLUTE", u)
    ura = s.m("ADD", *(s.m("EXPONENT", s.m("MULTIPLY", s.m("POWER", s.m("DIVIDE", s.m("SUBTRACT", au, c), .30), 2), -1)) for c in (.78, 2.35)))
    iso, pieni = s.kohina(s.v("MULTIPLY", P, (1.0, .30, 1.0)), .55, 5, .55), s.kohina(P, 2.6, 5, .6)
    dis = s.n("ShaderNodeSeparateColor", {"Color": kuva("disp.jpg", True)}, "Red")
    vesi = s.m("ADD", s.m("ADD", s.m("MULTIPLY", ura, .20), s.m("MULTIPLY", iso, 1.05)), s.m("MULTIPLY", s.m("SUBTRACT", pieni, .5), .24))
    vesi = s.m("ADD", vesi, s.ala(d, -.75, -.15, 0, .13))                                                    # reunaan jää vettä sohjon taakse
    lat = s.m("MULTIPLY", s.ala(s.m("SUBTRACT", vesi, s.m("MULTIPLY", s.m("SUBTRACT", dis, .5), .10)), .59, .665), mar)
    kiilto = s.m("MULTIPLY", s.ala(vesi, .28, .60), mar)                                                                            # kostea kalvo lätäkön ympärillä
    av = s.v("MULTIPLY", kuva("diff.jpg"), s.vari(s.ala(iso, .3, .7), (.30, .31, .34), (.46, .46, .48)))
    paik = s.ala(s.halkeama(s.v("MULTIPLY", P, (1, .35, 1)), .16), .0, .012)                                  # paikkausten saumat
    av = s.vari(s.m("SUBTRACT", 1, paik), av, (.006, .006, .007))
    kul = s.ala(s.m("ADD", s.kohina(P, 5.0, 6, .72), s.m("MULTIPLY", dis, .25)), .50, .66)
    viiva = lambda keski, w: s.m("SUBTRACT", 1, s.ala(s.m("ABSOLUTE", s.m("SUBTRACT", au, keski)), w - .008, w + .008))
    yy = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Y")
    katko = s.m("LESS_THAN", s.m("FRACT", s.m("DIVIDE", yy, 12.0)), .25)
    maali = s.m("MULTIPLY", s.m("MAXIMUM", viiva(3.02, .05), s.m("MULTIPLY", viiva(0, .05), katko)), s.m("SUBTRACT", 1, s.m("MULTIPLY", kul, .92)))
    av = s.vari(s.m("MULTIPLY", maali, .75), av, (.42, .42, .40))
    av = s.vari(s.m("MULTIPLY", lat, .65), av, (.004, .0045, .005))
    ar = s.m("SUBTRACT", .42, s.m("MULTIPLY", kiilto, .22))
    ar = s.m("ADD", s.m("MULTIPLY", ar, s.m("SUBTRACT", 1, lat)), s.m("MULTIPLY", lat, .018))
    # sadepisaran renkaat lätäkössä: solussa oma vaihe
    ce = s.n("ShaderNodeTexVoronoi", {"Vector": s.v("MULTIPLY", P, (1, 1, 0)), "Scale": 7.0}, feature="F1", voronoi_dimensions="2D")
    vaihe = s.m("FRACT", s.m("ADD", s.m("MULTIPLY", aika, 1.3), s.m("MULTIPLY", s.n("ShaderNodeSeparateColor", {"Color": ce.outputs["Color"]}, "Red"), 7.0)))
    et = s.m("SUBTRACT", ce.outputs["Distance"], s.m("MULTIPLY", vaihe, .42))
    reng = s.m("MULTIPLY", s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", et, 60.0)), s.m("EXPONENT", s.m("MULTIPLY", s.m("POWER", s.m("MULTIPLY", et, 14.0), 2), -1))), s.m("SUBTRACT", 1, vaihe))
    kork = s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", 1, lat), s.m("ADD", dis, s.m("MULTIPLY", s.kohina(P, 160, 3, .7), .5))), s.m("MULTIPLY", s.m("MULTIPLY", reng, lat), s.m("MULTIPLY", sade, .05)))
    # --- sohjo tien reunassa
    soh = s.m("MULTIPLY", s.ala(s.m("ADD", d, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 1.5, 6, .68), .5), 1.7)), -.42, -.10), s.ala(s.kohina(P, .55, 3), .36, .54))
    lik = s.kohina(P, 3.4, 7, .70)
    sv = s.vari(s.ala(lik, .34, .62), (.050, .046, .042), (.27, .28, .30))
    # --- metsän pohja: neulaskarike, varvut, sammal; lumi laikkuina
    vk = s.v("MULTIPLY", P, (1, 1, .3))
    neu = s.m("MAXIMUM", *(s.ala(s.kohina(s.n("ShaderNodeVectorRotate", {"Vector": s.v("ADD", vk, s.v("SCALE", s.kohina(P, 9, 2, ulos="Color"), sk=.10)), "Angle": a}, rotation_type="Z_AXIS").outputs[0], 1, 1), .62, .72) for a in (0, 1.2)))
    str_ = [s.kohina(s.v("MULTIPLY", s.n("ShaderNodeVectorRotate", {"Vector": P, "Angle": a}, rotation_type="Z_AXIS").outputs[0], (26, 210, 60)), 1.0, 2, .5, .8) for a in (.4, 1.9, 2.9)]
    neu = s.m("MAXIMUM", s.m("MAXIMUM", *(s.ala(q, .60, .70) for q in str_[:2])), s.ala(str_[2], .60, .70))
    kv = s.vari(s.ala(s.kohina(P, 1.3, 6, .66), .36, .66), (.022, .015, .010), (.060, .034, .018))
    kv = s.vari(s.m("MULTIPLY", s.ala(s.kohina(s.v("ADD", P, (7, 3, 0)), .9, 5, .6), .54, .66), .75), kv, (.026, .038, .012))
    kv = s.vari(s.m("MULTIPLY", neu, .8), kv, (.150, .072, .030))
    kv = s.vari(s.ala(d, .9, 2.2, .55, 0), kv, (.045, .042, .040))                                            # pientareen sora
    reu = s.m("ADD", lu, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 9, 6, .7), .5), .9))
    lk = s.ala(reu, .42, .56)
    ros = s.m("MULTIPLY", s.ala(s.kohina(P, 26, 5, .72), .56, .68), .75)                                       # roskaa vanhan lumen päällä
    lv = s.vari(s.ala(s.kohina(P, 2.0, 5, .6), .3, .7), (.40, .43, .47), (.62, .65, .70))
    lv = s.vari(ros, lv, (.09, .065, .045))
    mv = s.vari(lk, kv, lv)
    vl = s.ala(s.m("ADD", va, s.m("MULTIPLY", s.m("SUBTRACT", lik, .5), .8)), .22, .5)
    mv = s.vari(vl, mv, s.vari(s.ala(s.m("ADD", lik, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 22, 4, .7), .5), .5)), .38, .66), (.036, .032, .029), (.33, .34, .36)))
    lumia = s.m("MAXIMUM", lk, vl)
    mk = s.m("ADD", s.m("MULTIPLY", s.kohina(P, 14, 6, .7), s.vari(lumia, (1.0,) * 3, (.7,) * 3)), s.m("MULTIPLY", s.m("ADD", neu, s.kohina(P, 90, 4, .7)), .30))
    # --- yhdistys: asfaltin reuna on murtunut
    asf = s.m("SUBTRACT", 1, s.ala(s.m("ADD", d, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 3.5, 5, .65), .5), .22)), -.02, .02))
    v = s.vari(asf, mv, s.vari(soh, av, sv))
    ro = s.vari(asf, s.vari(lumia, (.82,) * 3, (.48,) * 3), s.vari(soh, ar, (.30,) * 3))
    nm = s.kuoppa(mk, .75, .035)
    na = s.kuoppa(kork, .50, .007, s.v("NORMALIZE", s.vari(lat, s.n("ShaderNodeNewGeometry", ulos="Normal"), (0, 0, 1))))       # vesi on vaakasuora, vaikka ura on kuopalla
    ns = s.kuoppa(s.m("ADD", s.kohina(P, 11, 6, .72), s.m("MULTIPLY", s.kohina(P, 70, 3, .7), .3)), .8, .030)
    nor = s.vari(asf, nm, s.vari(soh, na, ns))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": s.vari(asf, (.35,) * 3, (.65,) * 3), "Normal": s.v("NORMALIZE", nor)})
    ME.usva(s, ul, b)
    if aikaan is not None:
        aikaan.joka(lambda t, i: setattr(aika.node.outputs[0], "default_value", t - aikaan.t0 + 5))
    return m


def m_jaa():
    """Kevätjää: tumma, haalistunut, vesikalvo päällä; harmaita lumilaikkuja ja rannassa sula railo. Säädöt: tuuli (0..1) ja aika (s)."""
    m, s, ul = uusi("Kevatjaa")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    ra, tu, aika = s.attr("ranta", "Fac"), s.arvo("tuuli", .1), s.arvo("aika")
    k1, k2 = s.kohina(P, .020, 6, .62), s.kohina(s.v("MULTIPLY", P, (.5, 1.3, 1)), .09, 6, .60)
    k3 = s.kohina(P, 1.1, 6, .7)
    sula = s.m("SUBTRACT", 1, s.ala(s.m("ADD", ra, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .22, 6, .66), .5), 7.0)), 2.3, 2.7))
    reuna = s.m("MULTIPLY", s.m("SUBTRACT", 1, sula), s.m("SUBTRACT", 1, s.ala(s.m("ADD", ra, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .22, 6, .66), .5), 7.0)), 2.6, 4.2)))
    hal = s.halkeama(s.v("ADD", P, s.v("SCALE", s.kohina(P, .05, 4, .6, ulos="Color"), sk=26)), .013)         # pitkät lämpöhalkeamat
    hal = s.m("SUBTRACT", 1, s.ala(hal, .0008, .0035))
    lumi = s.m("MULTIPLY", s.ala(s.m("ADD", s.m("ADD", s.m("MULTIPLY", k2, .60), s.m("MULTIPLY", k1, .85)), s.m("MULTIPLY", s.m("SUBTRACT", k3, .5), .16)), 0.785, .825), s.m("SUBTRACT", 1, sula))
    haal = s.ala(s.m("ADD", k1, s.m("MULTIPLY", s.m("SUBTRACT", k3, .5), .25)), .38, .66)                      # haalistunut, puikkoontunut jää
    v = s.vari(haal, (.012, .019, .025), (.075, .092, .105))
    v = s.vari(s.m("MULTIPLY", hal, .55), v, (.20, .23, .25))
    v = s.vari(s.m("MULTIPLY", reuna, .6), v, (.26, .29, .32))
    v = s.vari(lumi, v, s.vari(s.ala(k3, .35, .65), (.20, .22, .25), (.40, .43, .48)))
    v = s.vari(sula, v, (.003, .006, .008))
    kalvo = s.m("SUBTRACT", 1, s.m("MULTIPLY", s.ala(s.m("ADD", s.m("MULTIPLY", k2, .6), s.m("MULTIPLY", s.kohina(P, .35, 5, .6), .45)), .55, .66), s.m("SUBTRACT", 1, sula)))
    ro = s.vari(kalvo, (.20,) * 3, s.m("ADD", .012, s.m("MULTIPLY", tu, .10)))
    ro = s.vari(lumi, ro, (.55,) * 3)
    # tuulen väre: kulkee, puuskat laikkuina; kaukana väre muuttuu karheudeksi
    li = s.v("ADD", s.v("MULTIPLY", P, (1.0, .42, 1)), s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", aika, .55), "Y": s.m("MULTIPLY", aika, .10), "Z": s.m("MULTIPLY", aika, .25)}))
    puu = s.ala(s.kohina(s.v("ADD", P, s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", aika, 2.2)})), .03, 3, .5), .35, .62, .25, 1)
    aal = s.m("ADD", s.kohina(li, 3.2, 3, .55), s.m("MULTIPLY", s.kohina(li, .8, 2, .5), 1.6))
    cd = s.n("ShaderNodeCameraData", ulos="View Distance")
    vo = s.m("MULTIPLY", s.m("MULTIPLY", tu, puu), s.m("MULTIPLY", kalvo, s.ala(cd, 20, 400, .55, .12)))
    nor = s.kuoppa(aal, s.m("ADD", vo, .004), .05)
    nor = s.vari(lumi, nor, s.kuoppa(k3, .5, .05))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "IOR": 1.33, "Specular IOR Level": .5, "Normal": s.v("NORMALIZE", nor)})
    ME.usva(s, ul, b)
    return m


# ---------- verkot ----------

def _ruudukko(nimi, xs, ys, z, mat, attr, pois=None, ehto=None):
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    n, k = X.shape
    a = np.arange(n * k).reshape(n, k)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    Z = np.asarray(z(X, Y), float) if callable(z) else np.full(X.shape, float(z))
    ok = np.ones(len(F), bool)
    if pois is not None:
        cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
        ok &= ~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))
    if ehto is not None:
        ok &= ehto(X, Y, Z).ravel()[F].any(1)
    if not ok.any():
        return None
    return Q.verkko(nimi, np.stack([X, Y, Z], -1).reshape(-1, 3), F[ok], mat, {q: v.ravel() for q, v in attr(X, Y).items()}, silea=True)


def _aamutaivas():
    """Taivaanranta kultaa, ylempänä vaalea sininen: sama kuva, mutta kevään aamun värit."""
    t = bpy.context.scene.world.node_tree
    s = S(t)
    z = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Generated")}, "Z")
    k = s.vari(s.ala(z, .0, .16), (1.30, .80, .44), s.vari(s.ala(z, .10, .55), (.80, .84, .92), (.30, .50, .86)))
    for b in [n for n in t.nodes if n.type == "BACKGROUND"]:
        p = b.inputs["Color"]
        s.kiinni(p, s.v("MULTIPLY", p.links[0].from_socket, k))


def verkot(o, maa, x0=-7, x1=9, y0=-12, y1=20, tark=.055, kaista=(-140, 200), kaukana=True, alue=None):
    """Tarkka maa kuvan kohdalle (o.hanki, johon jalat painuvat), harva kaista tien varteen, harju ja kaukaiset rannat. Palauttaa maan aineen."""
    m = m_maa(maa.JZ, o)
    hk = o.hanki = HK.Hanki(o, maa, m, x0, x1, y0, y1, tark)
    me = hk.ob.data
    for k, v in maa.pinta(hk.X, hk.Y).items():
        a = me.attributes.get(k) or me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
    y0k, y1k = min(kaista[0], y0 - 6), max(kaista[1], y1 + 6)
    vesi = lambda X, Y, Z: Z > maa.JZ - .5
    r = .8
    lx = maa.kaista(np.array([y0k, y1k]))
    ax, bx = min(lx.min(), 0) - 24, max(lx.max(), 0) + 24
    if TARKKA:                                                                         # 4K: tarkan ja harvan maan limitys jätti tiehen ja penkkaan ohuita mustia rakoja
        a, b, c, d = hk.X[0, 0], hk.X[-1, 0], hk.Y[0, 0], hk.Y[0, -1]
        xs, ys = HK.viivat(ax, bx, a, b, .36, .12), HK.viivat(y0k, y1k, c, d, .45, .15)
        hk.reunaan(maa, xs, ys)
        _ruudukko("harju_kaista", xs, ys, maa, m, maa.pinta, (a, b, c, d), vesi)
    else:
        _ruudukko("harju_kaista", np.arange(ax, bx, .36), np.arange(y0k, y1k, .45), maa, m, maa.pinta, (x0 + r, x1 - r, y0 + r, y1 - r), vesi)
    if isinstance(maa, Penger):
        ys = np.arange(-900, 901, 3.0)
        if TARKKA:                                                                     # 4K: tie jatkuu vastarantaan asti; 900 metrin kohdalla se loppui järveen
            ys = np.concatenate([np.arange(-5700, -900, 12.0), ys, np.arange(912, 5701, 12.0)])
        _ruudukko("penger_kaukana", np.arange(-14, 14.1, .7), ys, maa, m, maa.pinta, (-13, 13, y0k + 3, y1k - 3), vesi)
    else:
        _ruudukko("harju_iso", np.arange(-320, 320, 2.5), np.arange(-895, 1095, 2.5), maa, m, maa.pinta, (ax + 3, bx - 3, y0k + 3, y1k - 3), vesi)
    if kaukana:
        rannat(maa, alue)
    return m


def jarvi(o, maa, tuuli=.10):
    """Jään pinta rannasta horisonttiin. tuuli = luku tai funktio ajasta (0 peili, 1 väreilee)."""
    m = m_jaa()
    at = lambda X, Y: dict(ranta=np.clip(-maa.ranta(X, Y), -5, 100))
    p = isinstance(maa, Penger)
    w = 60 if p else 320
    dy = (-900, 900) if p else (-895, 1095)
    _ruudukko("jaa_lahi", np.arange(-w, w + 1, 1.5 if p else 3.0), np.arange(dy[0], dy[1] + 1, 6.0 if p else 3.0), maa.JZ, m, at)
    _ruudukko("jaa_kauka", np.arange(-7200, 7201, 40.0), np.arange(-7200, 7201, 40.0), maa.JZ - .02, m, lambda X, Y: dict(ranta=np.full(X.shape, 60.0)))
    f = PY.ajassa(tuuli)
    n = m.node_tree.nodes
    o.joka(lambda t, i: (setattr(n["tuuli"].outputs[0], "default_value", float(f(t))), setattr(n["aika"].outputs[0], "default_value", t - o.t0 + 20)))
    return m


def m_kaukometsa():
    m, s, ul = uusi("Kaukometsa")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    v = s.vari(s.ala(s.kohina(P, .05, 6, .7), .3, .7), (.008, .014, .010), (.030, .040, .026))
    ME.usva(s, ul, s.n("ShaderNodeBsdfDiffuse", {"Color": v}))
    return m


def _kaukopuu(m, siemen):
    """Harva sadan tahon puu vastarannalle: runko ja latvuksen kokkareet."""
    r = np.random.default_rng(siemen)
    V, F = [], []
    def lohko(c, a, h, n=6):
        k = len(V)
        q = np.linspace(0, 6.283, n, endpoint=False) + r.uniform(0, 1)
        for zz, w in ((-.5, .55), (.05, 1.0), (.5, .35)):
            V.extend([[c[0] + a * w * r.uniform(.6, 1.3) * math.cos(b), c[1] + a * w * r.uniform(.6, 1.3) * math.sin(b), c[2] + h * (zz + r.uniform(-.12, .12))] for b in q])
        for j in range(2):
            F.extend([[k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i] for i in range(n)])
    def tupsut(c, a, h, n, alas=0.0, pit=(.45, .85)):
        """4K: lohkon pinnasta ulos sojottavat havutupsut. Ilman niitä läheisen kaukopuun reuna on kulmikas monitahokas."""
        q, z = r.uniform(0, 6.283, n), r.uniform(-.95, .95, n)
        su = np.column_stack([np.cos(q) * np.sqrt(1 - z ** 2), np.sin(q) * np.sqrt(1 - z ** 2), z])
        d = su * [1, 1, .6] - [0, 0, alas]
        d /= np.linalg.norm(d, axis=1)[:, None]
        p, L_ = np.asarray(c) + su * [a * .75, a * .75, h * .42], a * r.uniform(*pit, n)[:, None]
        t = np.cross(d, r.normal(size=(n, 3)))
        t *= .15 * L_ / np.linalg.norm(t, axis=1)[:, None]
        k = len(V)
        V.extend(np.stack([p - t, p + t, p + d * L_ + t * .12, p + d * L_ - t * .12], 1).reshape(-1, 3).tolist())
        F.extend((k + np.arange(n * 4).reshape(-1, 4)).tolist())
    lohko((0, 0, .32), .012, .64, 4)
    manty = siemen % 3
    if TARKKA:
        for i in range(9 if manty else 24):
            if manty:
                z = .55 + .43 * i / 8
                c, w = (r.normal(0, .045), r.normal(0, .045), z), .12 * (1.15 - abs(i - 3.2) / 6.5)
                lohko(c, w * .72, .085)
                tupsut(c, w, .12, 170)
            else:
                z = .10 + .87 * i / 23
                w = .165 * (1 - z) ** .85 + .010
                lohko((0, 0, z), w * .42, .05)
                tupsut((0, 0, z), w * .80, .02, 60, alas=.32, pit=(.55, .95))
        return Q.verkko("kaukopuu", V, F, m)
    for i in range(7):
        z = .55 + .43 * i / 6 if manty else .14 + .82 * i / 6
        w = (.13 * (1.15 - abs(i - 2.5) / 5)) if manty else .17 * (1.05 - i / 6.5)
        lohko((r.normal(0, .035 if manty else .008), r.normal(0, .035 if manty else .008), z), w, .13 if manty else .18)
    return Q.verkko("kaukopuu", V, F, m)


def rannat(maa, alue=None, sade=6200, puut=3200, siemen=3):
    """Vastarannat ja saaret oikeasta korkeusmallista, metsä niiden päällä: lähempänä yksittäiset puut rannassa, kauempana metsän hahmo."""
    d, m, r = maa.d, m_kaukometsa(), np.random.default_rng(siemen)
    X, Y = np.meshgrid(np.arange(-sade, sade + 1, 25.0), np.arange(-sade, sade + 1, 25.0), indexing="ij")
    e = lambda x, y: (d["o"][0] + x * d["ri"][0] + y * d["su"][0], d["o"][1] + x * d["ri"][1] + y * d["su"][1])
    def kart(x, y):
        E, Nn = e(x, y)
        sis = (E > d["kx"][0] + 30) & (E < d["kx"][-1] - 30) & (Nn > d["ky"][0] + 30) & (Nn < d["ky"][-1] - 30)
        h, s = maa._kartta(x, y)
        reuna = np.hypot(x, y) > sade * .9                                                      # aineiston ulkopuolella horisontin sulkee matala ranta
        return np.where(sis, h, 14.0), np.where(sis & ~reuna, s, 60.0)
    h, s = kart(X, Y)
    lahella = (np.abs(X) < 300) & (Y > -870) & (Y < 1070) if not isinstance(maa, Penger) else np.abs(X) < (0 if TARKKA else 200)      # 4K: vastaranta on ehjä myös tien suunnassa, ei pystysuoraan katkaistu
    latvus = (8.0 + 4.0 * r.random(X.shape)) * S_(s, 8, 45)
    Z = np.where(s > 0, h * S_(s, 0, 30) + latvus, -2.5) + maa.JZ
    n, k = X.shape
    a = np.arange(n * k).reshape(n, k)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    ok = (s.ravel()[F] > 0).any(1) & ~lahella.ravel()[F].any(1)
    Q.verkko("vastarannat", np.stack([X, Y, Z], -1).reshape(-1, 3), F[ok], m, silea=False)
    g = np.arange(-puut, puut, 8.0)
    x, y = (q.ravel() + r.uniform(-4, 4, q.size) for q in np.meshgrid(g, g, indexing="ij"))
    h, s = kart(x, y)
    if isinstance(maa, Penger):
        la = np.abs(x) < 200
    else:                                                                                     # oikeat petäjät ovat alueella, muu harju saa kaukopuut
        q = alue or (-60, 60, -130, 260)
        la = (x > q[0]) & (x < q[1]) & (y > q[2]) & (y < q[3]) | (np.abs(maa.sivu(x, y)) < 7) & (np.abs(x) < 316) & (y > -890) & (y < 900)
    ok = (s > 3) & ((s < 45) | (r.random(len(s)) < .30)) & (np.hypot(x, y) < puut) & ~la
    x, y, h, s = x[ok], y[ok], h[ok], s[ok]
    pit = np.clip(r.normal(15, 3.6, len(x)), 7, 23)
    if TARKKA and getattr(istuta, "mallit", None):                                             # 4K: metsän jatkeena lähellä kasvavat puut ovat samoja petäjiä kuin kuvan alueella
        q = alue or (-60, 60, -130, 260)
        la = np.hypot(np.maximum(np.maximum(q[0] - x, x - q[1]), 0), np.maximum(np.maximum(q[2] - y, y - q[3]), 0)) < 150
        if la.any():
            RA.instanssit("Lahipetajat", np.column_stack([x, y, h * S_(s, 0, 30) + maa.JZ - .3])[la], np.clip(pit[la] / 17.5, .70, 1.14), r.uniform(0, 6.28, int(la.sum())), [q_.copy() for q_ in istuta.mallit], .016)
            print("lähipetäjiä", int(la.sum()))
        x, y, h, s, pit, istuta.mallit = x[~la], y[~la], h[~la], s[~la], pit[~la], None
    RA.instanssit("Kaukopuut", np.column_stack([x, y, h * S_(s, 0, 30) + maa.JZ - .3]), pit, r.uniform(0, 6.28, len(x)), [_kaukopuu(m, q) for q in range(6)], .03)
    return len(x)


# ---------- männyt ----------

def m_kaarna():
    """Petäjän kuori: alhaalla harmaanruskeat kilpilaatat ja syvät vaot, ylhäällä ohut oranssinpunainen hilseilevä kuori. Vako ja korkeus tulevat verkosta."""
    m, s, ul = uusi("Kaarna")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    va, pu, la = s.attr("vako", "Fac"), s.attr("puna", "Fac"), s.attr("laatta", "Fac")
    por = s.kohina(s.v("MULTIPLY", P, (1, 1, .55)), 16, 5, .62)                                                      # laatan päällekkäiset suomut portaina
    ast = s.m("DIVIDE", s.m("FLOOR", s.m("MULTIPLY", por, 11)), 11)
    reuna = s.ala(s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("MULTIPLY", por, 11)), .5)), .34, .5)
    hie = s.kohina(s.v("MULTIPLY", P, (1, 1, .4)), 85, 5, .72)
    d = Q.PIN / "bark_brown_02"
    kuv = s.n("ShaderNodeTexImage", {"Vector": s.v("DIVIDE", P, (.9, .9, .9))}, "Color", projection="BOX", projection_blend=.25)
    kuv.node.image = bpy.data.images.load(str(d / "diff.jpg"), check_existing=True)
    kir = s.n("ShaderNodeSeparateColor", {"Color": kuv}, "Red")
    alav = s.vari(s.ala(s.m("ADD", ast, s.m("MULTIPLY", s.m("SUBTRACT", hie, .5), .5)), .30, .68), (.075, .050, .038), (.225, .172, .140))
    alav = s.vari(s.m("MULTIPLY", s.ala(la, .55, .95), .55), alav, (.175, .160, .150))                                  # vanhimmat laatat harmaantuneet
    alav = s.vari(s.m("MULTIPLY", reuna, .5), alav, (.170, .070, .034))                                                 # tuore murros punertaa
    alav = s.vari(s.m("MULTIPLY", s.ala(s.kohina(P, 2.2, 5, .7), .60, .72), .55), alav, (.105, .115, .075))             # jäkälää
    alav = s.v("SCALE", alav, sk=s.ala(kir, .05, .35, .62, 1.25))
    alav = s.vari(s.ala(va, .30, .85), alav, s.vari(s.ala(va, .5, .95), (.085, .036, .020), (.016, .010, .007)))
    pil = s.kohina(s.v("MULTIPLY", P, (1, 1, .30)), 10, 5, .64)
    pas = s.m("DIVIDE", s.m("FLOOR", s.m("MULTIPLY", pil, 9)), 9)
    pre = s.ala(s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("MULTIPLY", pil, 9)), .5)), .38, .5)
    ylav = s.vari(s.ala(pas, .34, .66), (.25, .080, .024), (.47, .205, .085))
    ylav = s.vari(s.m("MULTIPLY", pre, .55), ylav, (.10, .040, .020))
    ylav = s.vari(s.m("MULTIPLY", s.ala(hie, .5, .75), .35), ylav, (.50, .30, .17))
    v = s.vari(pu, alav, ylav)
    na = s.kuoppa(s.m("ADD", s.m("ADD", ast, s.m("MULTIPLY", hie, .28)), s.m("MULTIPLY", kir, .35)), .85, .010)
    ny = s.kuoppa(s.m("ADD", pas, s.m("MULTIPLY", hie, .16)), .55, .005)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("ADD", .66, s.m("MULTIPLY", hie, .2)), "Specular IOR Level": .32, "Normal": s.v("NORMALIZE", s.vari(pu, na, ny))})
    ME.usva(s, ul, b)
    return m


def m_neulaset():
    m, s, ul = uusi("Mannynneula")
    d = Q.PIN / "pine_tree_01" / "textures"
    uv = s.attr(UV)
    k = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color")
    k.node.image = bpy.data.images.load(str(d / "pine_tree_01_twig_diff_1k.png"), check_existing=True)
    a = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color")
    a.node.image = bpy.data.images.load(str(d / "pine_tree_01_twig_alpha_1k.png"), check_existing=True)
    a.node.image.colorspace_settings.name = "Non-Color"
    if TARKKA:
        if not HAVUT.exists():
            subprocess.run([str(JUURI / ".venv/Scripts/python.exe"), str(Path(__file__).resolve()), "havut"], check=True)
        k.node.image = bpy.data.images.load(str(HAVUT), check_existing=True)
        k.node.image.alpha_mode = "CHANNEL_PACKED"
    v = s.v("MULTIPLY", k, (.50, .66, .50))
    b = s.n("ShaderNodeMixShader", {0: .28, 1: s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .5, "Specular IOR Level": .35}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})})
    cd = s.n("ShaderNodeCameraData", ulos="View Distance")
    al = s.m("GREATER_THAN", k.node.outputs["Alpha"] if TARKKA else s.n("ShaderNodeSeparateColor", {"Color": a}, "Red"), .4)
    mx = s.n("ShaderNodeMixShader", {0: al, 1: s.n("ShaderNodeBsdfTransparent"), 2: b})
    ME.usva(s, ul, b)
    for l in list(ul.inputs[0].links):                                                                       # usva vain neulasiin, ei niiden väleihin
        s.t.links.new(l.from_socket, mx.inputs[2])
    s.t.links.new(mx.outputs[0], ul.inputs[0])
    return m


def _latvat():
    """Valmiin männyn oksisto (Poly Haven pine_tree_01, LOD2) kolmioina ja sen rungon keskilinja, tallessa kevyenä."""
    if not LATVAT.exists():
        A = {}
        for q, ob in enumerate(sorted((x for x in Q.malli("pine_tree_01", objektit=lambda n: n in [f"pine_tree_01_{c}_LOD2" for c in "abc"]) if x.type == "MESH"), key=lambda x: x.name)):
            me = ob.data
            me.calc_loop_triangles()
            n = len(me.loop_triangles)
            L, M_, V = np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(len(me.vertices) * 3, np.float32)
            me.loop_triangles.foreach_get("loops", L); me.loop_triangles.foreach_get("material_index", M_); me.vertices.foreach_get("co", V)
            vi, uv = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 2, np.float32)
            me.loops.foreach_get("vertex_index", vi); me.uv_layers.active.data.foreach_get("uv", uv)
            V, uv = V.reshape(-1, 3), uv.reshape(-1, 2)
            nim = [(m.name if m else "") for m in me.materials]
            lj = np.array([0 if "bark" in x or not x or "dead" in x else 1 if "twig" in x else 2 for x in nim])[M_]        # 0 oksa, 1 neulaset, 2 runko
            ru = V[np.unique(vi[L.reshape(-1, 3)[lj == 2]])]
            z = np.arange(1.5, ru[:, 2].max(), .5)
            kl = np.array([ru[np.abs(ru[:, 2] - a) < .5][:, :2].mean(0) if (np.abs(ru[:, 2] - a) < .5).any() else (np.nan, np.nan) for a in z])
            ok = ~np.isnan(kl[:, 0])
            for k in (0, 1):
                T_ = L.reshape(-1, 3)[lj == k]
                l, inv = np.unique(np.column_stack([vi[T_.ravel()], (uv[T_.ravel()] * 4096).round()]).astype(np.int64), axis=0, return_inverse=True)
                A.update({f"V{q}{k}": V[l[:, 0]], f"U{q}{k}": (l[:, 1:] / 4096).astype(np.float32), f"F{q}{k}": np.asarray(inv).reshape(-1, 3).astype(np.int32)})
            A[f"k{q}"] = np.column_stack([z[ok], kl[ok]])
            bpy.data.objects.remove(ob)
        np.savez_compressed(LATVAT, **A)
    return dict(np.load(LATVAT))


def _runko(H_, r0, keskilinja, siemen, sivuja=160):
    """Rungon verkko: juurenniska, kilpikaarnan laatat oikeana muotona (alhaalla syvät vaot, ylhäällä sileä). Palauttaa kärjet, tahot ja luvut aineelle."""
    r = np.random.default_rng(siemen)
    z = np.r_[np.arange(-.45, 3.6, .0105), 3.6 + np.cumsum(np.geomspace(.011, .22, 95))]
    z = np.r_[z[z < H_ - .3], H_ - .25]
    a = np.linspace(0, 2 * np.pi, sivuja, endpoint=False)
    Z, A = np.meshgrid(z, a, indexing="ij")
    R = r0 * (1 - .52 * np.clip(Z / H_, 0, 1) - .40 * np.clip(Z / H_, 0, 1) ** 5)
    vai = r.uniform(0, 6.28, 3)
    juu = np.exp(-np.maximum(Z, -.2) / .22)
    R = R * (1 + juu * (.20 + .16 * np.cos(3 * A + vai[0]) + .12 * np.cos(5 * A + vai[1])) + .025 * np.cos(2 * A + vai[2] + Z * .3))
    # kilpilaatat: vääristetty solukko sylinterin pinnalla, saumaton ympäri
    cx, cy = np.cos(A) * r0, np.sin(A) * r0
    vx = RA.kohina(cx * 5 + Z * 3.1, cy * 5 - Z * 2.3, .55, 4, siemen)
    vz = RA.kohina(cx * 5 - Z * 2.7, cy * 5 + Z * 3.3, .55, 4, siemen + 4)
    hx = RA.kohina(cx * 20 + Z * 9, cy * 20 - Z * 11, .8, 2, siemen + 2)
    def solut(lev, kork, vaa):
        """Matka solun reunaan ja solun arpa. lev, kork = laatan koko, m."""
        ny = max(8, int(round(2 * np.pi * r0 / lev)))
        ky, kz = A / (2 * np.pi) * ny + vaa * vx + .07 * hx, Z / kork + vaa * vz + .05 * hx
        i, j = np.floor(ky).astype(int), np.floor(kz).astype(int)
        G = r.random((ny, int(kz.max()) + 12, 3))
        f1, f2, tun = np.full(Z.shape, 9.0), np.full(Z.shape, 9.0), np.zeros(Z.shape)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                g = G[(i + di) % ny, np.clip(j + dj + 4, 0, G.shape[1] - 1)]
                e = np.abs(i + di + .06 + .88 * g[..., 0] - ky) + .85 * np.abs(j + dj + .06 + .88 * g[..., 1] - kz)      # kulmikas laatta, ei pyöreä kivi
                u = e < f1
                f2 = np.where(u, f1, np.minimum(f2, e))
                tun = np.where(u, g[..., 2], tun)
                f1 = np.where(u, e, f1)
        return f2 - f1, tun
    e1, tun = solut(.070, .150, .80)
    e2, tu2 = solut(.030, .048, .50)
    lv = .19 + .10 * RA.kohina(cx * 6, cy * 6 + Z * 4, .6, 2, 7)                                          # vaon leveys vaihtelee: paikoin umpeen kasvanut
    v1, v2 = 1 - S_(e1, .01, lv), 1 - S_(e2, .0, .16)
    vako = np.clip(np.maximum(v1, .42 * v2 * (tu2 > .35)), 0, 1)
    puna = S_(Z + 1.0 * RA.kohina(cx * 4, cy * 4 + Z * .8, 1.0, 3, 5), .20 * H_, .40 * H_)
    paks = (1 - S_(Z, .12 * H_, .38 * H_)) * r0 / .21
    R = R + paks * (.011 * (tun - .5) + .006 * (tu2 - .5) - .020 * v1 ** 1.2 - .005 * v2 * (tu2 > .35) + .0016 * hx)
    kx, kyy = (np.interp(z, keskilinja[:, 0], keskilinja[:, q])[:, None] for q in (1, 2))
    V = np.stack([kx + R * np.cos(A), kyy + R * np.sin(A), Z], -1).reshape(-1, 3)
    n = np.arange(len(z) - 1)[:, None] * sivuja + np.arange(sivuja)
    m = np.arange(len(z) - 1)[:, None] * sivuja + (np.arange(sivuja) + 1) % sivuja
    return V, np.stack([n, m, m + sivuja, n + sivuja], -1).reshape(-1, 4), dict(vako=(vako * (1 - puna)).ravel(), puna=puna.ravel(), laatta=tun.ravel())


PUUT = [(21.0, .215, 0, .54, 1), (23.5, .245, 1, .58, 2), (18.5, .180, 2, .52, 3), (22.0, .200, 2, .60, 4)]           # korkeus, rungon säde, oksiston malli, latvan alku osuutena, siemen


def mantymallit(harva=1):
    """Neljä petäjää: oma runko ja mallin oksisto siitä ylöspäin, missä harjun männyissä oksat alkavat. Jokainen on objektipari (runko, latva)."""
    A, mk, mn, out = _latvat(), m_kaarna(), m_neulaset(), []
    for H_, r0, q, alku, si in PUUT:
        r = np.random.default_rng(si)
        kl, Hm = A[f"k{q}"], max(A[f"V{q}1"][:, 2].max(), A[f"V{q}0"][:, 2].max())
        sz, sx = (1 - alku) * H_ / (Hm - 4.6), 1.18 * H_ / 21
        zz = np.linspace(0, H_, 40)
        zm = Hm - (H_ - zz) / sz
        nx, ny = r.normal(0, .25, 2)
        lin = np.column_stack([zz] + [np.interp(zm, kl[:, 0], kl[:, c]) * S_(zz, .3 * H_, .7 * H_) * sx + a * S_(zz, 0, H_) * 2 + .10 * np.sin(zz / H_ * 5 + a * 9) * S_(zz, 0, 4) for c, a in ((1, nx), (2, ny))])
        V, F, at = _runko(H_, r0, lin, si)
        osat = [Q.verkko(f"petaja_runko{si}", V, F, mk, at, silea=True)]
        Vs, Fs, Us, n0 = [], [], [], 0
        ulos = []
        for k in (0, 1):
            V, F, U = A[f"V{q}{k}"], A[f"F{q}{k}"], A[f"U{q}{k}"]
            z = H_ - (Hm - V[:, 2]) * sz
            W = np.column_stack([np.interp(z, lin[:, 0], lin[:, c]) + (V[:, c - 1] - np.interp(V[:, 2], kl[:, 0], kl[:, c])) * sx for c in (1, 2)] + [z])
            c = V[F].mean(1)
            kul = np.arctan2(c[:, 1], c[:, 0])
            raja = alku * H_ + 1.3 * np.sin(kul * 2 + si) + .9 * np.sin(kul * 5 + si * 2)
            F = F[(z[F].mean(1) > raja) & (np.arange(len(F)) % harva == 0 if k and harva > 1 else True)]
            u, inv = np.unique(F, return_inverse=True)
            at = {UV: np.column_stack([U[u], 0 * U[u, 0]])} if k else dict(vako=np.full(len(u), .25), puna=np.full(len(u), .75), laatta=np.zeros(len(u)))
            ulos.append(Q.verkko(f"petaja_{'neulaset' if k else 'oksat'}{si}", W[u], inv.reshape(-1, 3), mn if k else mk, at, silea=not k))
        # kuivat oksantyngät rungossa latvan alla
        for w in range(9):
            zt, a, l = H_ * r.uniform(.24, alku + .04), r.uniform(0, 6.28), r.uniform(.15, .9) * r.uniform(.5, 1)
            p = np.array([np.interp(zt, lin[:, 0], lin[:, 1]), np.interp(zt, lin[:, 0], lin[:, 2]), zt])
            su = np.array([math.cos(a), math.sin(a), r.uniform(-.25, .25)])
            t = np.linspace(0, 1, 5)[:, None]
            tynka = Q.putki("tynka", p + su * (r0 * .45 + l * t) + np.array([0, 0, -.18 * l]) * t ** 2, np.linspace(.022, .006, 5), mk, 6)
            ulos.append(tynka)
        osat += ulos
        out.append(_liita(f"petaja{si}", osat))
    return out


def _liita(nimi, obs):
    """Objektit yhdeksi verkoksi, aineet ja luvut säilyvät."""
    with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
        bpy.ops.object.join()
    obs[0].name = nimi
    return obs[0]


def mannyt(maa, alue=(-60, 60, -130, 190), tiheys=.030, siemen=4, vapaa=2.8, kiellot=(), linjat=(), lisat=()):
    """Petäjien paikat (x, y, z, korkeuskerroin). alue, kiellot [(x, y, säde)] ja linjat [((kamera), (kohde), leveys)] kuten metsa.kuuset; lisat [(x, y, kerroin)]. Metsä harvenee rantaa kohti, joten vesi näkyy."""
    r = np.random.default_rng(siemen)
    n = int((alue[1] - alue[0]) * (alue[3] - alue[2]) * tiheys * 1.6)
    x, y = r.uniform(alue[0], alue[1], n), r.uniform(alue[2], alue[3], n)
    s, d = maa.ranta(x, y), maa.etaisyys(x, y)
    ok = (d > vapaa) & (s > 1.2) & (RA.kohina(x, y, 16, 2, 40) > -.45) & (r.random(n) < 1 / 1.6)
    for ax, ay, ar in kiellot:
        ok &= np.hypot(x - ax, y - ay) > ar
    for (ax, ay), (bx, by), w in linjat:
        u = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        ok &= np.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)) > w
    x, y = np.r_[[q[0] for q in lisat], x[ok]], np.r_[[q[1] for q in lisat], y[ok]]
    k = np.r_[[q[2] for q in lisat], np.clip(r.normal(.97, .10, int(ok.sum())), .74, 1.14)]
    pit, ruutu = [], {}
    for i in range(len(x)):
        c = (int(x[i] // 3), int(y[i] // 3))
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > 2.7 ** 2 for a in (-1, 0, 1) for b in (-1, 0, 1) for j in ruutu.get((c[0] + a, c[1] + b), ())):
            pit.append(i)
            ruutu.setdefault(c, []).append(i)
    x, y, k = x[pit], y[pit], k[pit]
    return np.column_stack([x, y, maa(x, y) - .05, k])


def istuta(P, harva=1, siemen=7):
    """Petäjät paikoilleen instansseina."""
    r = np.random.default_rng(siemen)
    istuta.mallit = mantymallit(harva)
    return RA.instanssit("Petajat", P[:, :3], P[:, 3], r.uniform(0, 6.28, len(P)), istuta.mallit, .016)


# ---------- maan pienet: varvut, neulaset, kävyt ----------

def varvikko(maa, keski, sade=9.0, tiheys=5.0, siemen=5):
    """Kanervaa ja puolukkaa lumettomiin kohtiin kameran lähelle, neulasia ja muutama käpy."""
    r = np.random.default_rng(siemen)
    m, s, ul = uusi("Varpu")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    le = s.attr("lehti", "Fac")
    v = s.vari(le, (.050, .030, .020), s.vari(s.ala(s.kohina(P, 6, 4, .6), .4, .6), (.030, .042, .016), (.105, .050, .034)))
    ME.usva(s, ul, s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .55, "Specular IOR Level": .4}))
    mal = []
    for q in range(5):
        V, F, K_ = [], [], []
        for _ in range(20):
            p, k, h = r.normal(0, .055, 2), r.normal(0, .5, 2), r.uniform(.09, .25)
            c = lambda t: np.array([p[0] + k[0] * h * t * t, p[1] + k[1] * h * t * t, h * t - .01])
            a = r.uniform(0, 3.14)
            u = np.array([math.cos(a), math.sin(a), 0])
            n0 = len(V)
            for t in np.linspace(0, 1, 4):
                V += [c(t) - u * .0013, c(t) + u * .0013]
                K_ += [0, 0]
            F += [[n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2] for i in range(3)]
            for t in np.linspace(.25, 1, 22):
                e, l = r.normal(0, 1, 3) + [0, 0, .7], r.uniform(.006, .013)
                e = e / np.linalg.norm(e) * l
                w = np.cross(e, r.normal(0, 1, 3))
                w = w / np.linalg.norm(w) * l * .28
                n0, b = len(V), c(t)
                V += [b, b + e * .5 + w, b + e, b + e * .5 - w]
                K_ += [1] * 4
                F.append([n0, n0 + 1, n0 + 2, n0 + 3])
        mal.append(Q.verkko(f"varpu{q}", V, F, m, dict(lehti=np.array(K_, float))))
    def paikat(t, suoja=1.2, k=1.0):
        n = int(math.pi * sade ** 2 * t)
        a, q = r.uniform(0, 6.283, n), sade * np.sqrt(r.random(n))
        x, y = keski[0] + q * np.cos(a), keski[1] + q * np.sin(a)
        ok = (maa.etaisyys(x, y) > suoja) & (maa.lumi(x, y) < .25) & (maa.ranta(x, y) > 1) & (RA.kohina(x, y, 2.2, 2, 61) > -.15 * k)
        return x[ok], y[ok]
    x, y = paikat(tiheys * 3)
    n = len(x)
    RA.instanssit("Varvikko", np.column_stack([x, y, maa(x, y) - .012]), r.uniform(.65, 1.35, n), r.uniform(0, 6.28, n), mal, .12)
    # neulasparit
    mn, s, ul = uusi("Karikeneula")
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.n("ShaderNodeObjectInfo", ulos="Random"), (.075, .034, .014), (.21, .105, .045)), "Roughness": .5}).outputs[0], ul.inputs[0])
    nel = []
    for q in range(6):
        V, F = [], []
        for _ in range(70):
            c, a, l = r.uniform(-.13, .13, 2), r.uniform(0, 6.28), r.uniform(.022, .034)
            for da in (-.12, .12):
                e, w = np.array([math.cos(a + da), math.sin(a + da), 0]), np.array([-math.sin(a), math.cos(a), 0]) * .00075
                b = np.array([*c, r.uniform(.001, .010)])
                n0 = len(V)
                V += [b - w, b + w, b + e * l + w * .5 + [0, 0, r.uniform(-.004, .006)], b + e * l - w * .5]
                F.append([n0, n0 + 1, n0 + 2, n0 + 3])
        nel.append(Q.verkko(f"neulaset{q}", V, F, mn))
    x, y = paikat(tiheys * 4, k=9)
    RA.instanssit("Karike", np.column_stack([x, y, maa(x, y) + .002]), np.ones(len(x)), r.uniform(0, 6.28, len(x)), nel, .03)
    # kävyt
    mk = Q.m_yks("Kapy", (.095, .062, .040), .7)
    V, F = [], []
    for i in range(70):
        t = i / 69
        a, z, w = i * 2.39996, .040 * t, .0125 * math.sin(math.pi * (.16 + .80 * t)) + .002
        e, y_ = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        n0 = len(V)
        V += [e * w * .4 + [0, 0, z], e * w + y_ * .0048 + [0, 0, z + .001], e * w * 1.25 + [0, 0, z + .005], e * w - y_ * .0048 + [0, 0, z + .001]]
        F.append([n0, n0 + 1, n0 + 2, n0 + 3])
    V = (np.array(V) - [0, 0, .02])[:, [2, 0, 1]] + [0, 0, .011]                                                 # käpy makaa kyljellään
    x, y = paikat(.7, k=9)
    RA.instanssit("Kavyt", np.column_stack([x, y, maa(x, y)]), r.uniform(.8, 1.25, len(x)), r.uniform(0, 6.28, len(x)), [Q.verkko("kapy", V, F, mk)], .25)
    return n


# ---------- penger: aurausviitat ----------

class Viitat:
    """Punakeltaiset aurausviitat heijastinnauhoineen tien molemmin puolin 40 m välein. valaise(f): f(t, i) -> [(paikka, suunta, voima)], ajovalot tai lamppu, jonka nauhat palauttavat."""
    def __init__(self, o, maa, y0=-400, y1=880, vali=40.0, siemen=2):
        r = np.random.default_rng(siemen)
        val, pun, kel, mus = [], N.aine("Viitan punainen", (.42, .022, .012), .45), N.aine("Viitan keltainen", (.62, .33, .015), .45), N.aine("Viitan tyvi", (.03, .03, .032), .6)
        m, s, ul = uusi("Heijastin")
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.55, .56, .55), "Roughness": .3, "Emission Color": (1.0, .93, .80), "Emission Strength": s.attr("kirk", "Fac")}).outputs[0], ul.inputs[0])
        self.o, self.P, nau, vyot = o, [], [], {0: [], 1: [], 2: []}
        for y in np.arange(math.ceil(y0 / vali) * vali, y1, vali):
            for sg in (-1, 1):
                x = float(maa.kaista(y)) + sg * (LEV + .95 + r.normal(0, .05))
                z = float(maa(x, y))
                ka = r.normal(0, .035, 2)
                f = lambda h: (x + ka[0] * h, y + ka[1] * h, z + h)
                for a, b, l in ((-.3, .35, 2), (.35, .80, 0), (.80, 1.25, 1), (1.25, 1.70, 0), (1.70, 2.10, 1)):
                    vyot[l].append((f(a), f(b)))
                nau.append((f(1.52), f(1.62)))
                self.P.append(f(1.57))
        self.P = np.array(self.P)
        for l, mat in ((0, pun), (1, kel), (2, mus)):
            self._putket(f"viitat{l}", vyot[l], .026, mat)
        self.nauha = self._putket("heijastimet", nau, .029, m, dict(kirk=np.zeros(len(nau) * 16)))

    def _putket(self, nimi, vali, r, mat, attr=None):
        a = np.linspace(0, 6.283, 8, endpoint=False)
        k = np.column_stack([np.cos(a), np.sin(a), 0 * a]) * r
        V = np.array([np.vstack([np.array(p) + k, np.array(q) + k]) for p, q in vali]).reshape(-1, 3)
        i = np.arange(8)
        F = np.stack([i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8], -1)
        return Q.verkko(nimi, V, (F[None] + np.arange(len(vali))[:, None, None] * 16).reshape(-1, 4), mat, attr, silea=True)

    def valaise(self, f, teho=14.0):
        def p(t, i):
            k = np.zeros(len(self.P))
            for pa, su, vo in f(t, i):
                d = self.P - np.asarray(pa, float)
                l = np.linalg.norm(d, axis=1)
                su = np.asarray(su, float) / np.linalg.norm(su)
                k += vo * S_(d @ su / l, .80, .985) * np.minimum(1.0, (55 / l) ** 1.5)
            a = self.nauha.data.attributes["kirk"]
            a.data.foreach_set("value", np.repeat(k * teho, 16).astype(np.float32))
            self.nauha.data.update()
        self.o.joka(p)
        return self


def kivet(maa, y0, y1, siemen=6):
    """Penkereen luiskan louhikko vesirajassa."""
    r = np.random.default_rng(siemen)
    obs = RA._puumallit("boulder_01") + RA._puumallit("namaqualand_boulder_02")
    n = int((y1 - y0) * 5)
    y, x = r.uniform(y0, y1, n), r.choice([-1, 1], n) * (maa.puoli + r.uniform(.5, 3.9, n))
    return RA.instanssit("Louhikko", np.column_stack([x, y, maa(x, y) - .12]), r.lognormal(-1.45, .4, n), r.uniform(0, 6.28, n), obs, .5)


# ---------- valo ja sade ----------

def _taivas_peiliin(haja=1.0):
    """Vesi peilaa saman taivaan, jonka katsoja näkee (muuten peilikuva olisi hajavalon himmeä)."""
    t = bpy.context.scene.world.node_tree
    lp = next(n for n in t.nodes if n.type == "LIGHT_PATH")
    mx = next(n for n in t.nodes if n.type == "MIX_SHADER")
    a = t.nodes.new("ShaderNodeMath")
    a.operation = "MAXIMUM"
    t.nodes["hajavalo"].outputs[0].default_value *= haja
    t.links.new(lp.outputs["Is Camera Ray"], a.inputs[0]); t.links.new(lp.outputs["Is Glossy Ray"], a.inputs[1]); t.links.new(a.outputs[0], mx.inputs[0])


def yo(o, kuu=1.1, haja=4.0, taivas=1.0, usva=1 / 900.0, valotus=1.0, **k):
    """Kevättalven yö: kuu ja harva pilvi, taivas peilautuu veteen."""
    a = TS.yo(o, kuu=kuu, taivas=taivas, usva=usva, valotus=valotus, tahdet=1, **k)
    _taivas_peiliin(haja)                                                              # metsän pohjalla ja rungoissa on enemmän taivaan valoa kuin kuvassa näkyvä taivas antaisi
    return a


AAMUN_SUUNTA = math.radians(-20)                                                      # aurinko melkein edessä, hieman oikealla (+y:stä)


def aamu(o, korkeus=4.0, aurinko=2.2, suunta=AAMUN_SUUNTA, valotus=-.35, usva=1 / 4500.0, taivas=.17, kiekko=True):
    """Kevään ensimmäinen aurinko matalalla selän yllä: kulta ja vaalea sininen, koko selkä peilaa."""
    ME.USVA = ((.40, .36, .38), usva)
    a = ME.valaistus(o, korkeus=korkeus, aurinko=aurinko, vari=(1.0, .66, .36), valotus=valotus, taivas=taivas, taivasnimi="aamu", kulma=suunta)
    a.data.angle = math.radians(.9)
    _aamutaivas()
    if kiekko:                                                                         # itse aurinko: näkyy katsojalle ja nousee samasta kohdasta, josta valo tulee
        w = 5800.0
        m, s, ul = uusi("Aurinkokiekko")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .74, .42), "Strength": 26}).outputs[0], ul.inputs[0])
        mh, s, ul = uusi("Auringon kajo")                                              # ilman kirkastuma auringon ympärillä
        g = s.m("POWER", s.m("SUBTRACT", 1, s.attr("reuna", "Fac"), raja=True), 5.5)
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": (1.0, .60, .26), "Strength": s.m("MULTIPLY", g, 4.5)})}).outputs[0], ul.inputs[0])
        q = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        su = np.array([-math.sin(suunta) * math.cos(math.radians(korkeus)), math.cos(suunta) * math.cos(math.radians(korkeus)), math.sin(math.radians(korkeus))])
        si = np.array([math.cos(suunta), math.sin(suunta), 0])
        yl = np.cross(si, su)
        ob = Q.verkko("aurinkokiekko", su * w + w * .0062 * (np.cos(q)[:, None] * si + np.sin(q)[:, None] * yl), np.arange(48)[None], m)
        ke = [su * (w + 60) + w * r_ * (np.cos(q)[:, None] * si + np.sin(q)[:, None] * yl) for r_ in np.linspace(.0002, .30, 14)]
        i = np.arange(13)[:, None] * 48 + np.arange(48)
        j = np.arange(13)[:, None] * 48 + (np.arange(48) + 1) % 48
        kj = Q.verkko("auringon_kajo", np.concatenate(ke), np.stack([i, j, j + 48, i + 48], -1).reshape(-1, 4), mh, dict(reuna=np.repeat(np.linspace(0, 1, 14), 48)))
        for x in (ob, kj):
            x.visible_diffuse = x.visible_glossy = x.visible_shadow = False
    _taivas_peiliin()
    return a


class Ranta:
    """Räntäsade: raskaat märät hiutaleet putoavat nopeasti, venyvät liikkeessä ja sulavat tiehen. voima(t) 0..1 = kuinka moni putoaa."""
    def __init__(self, o, keski, ala, maa=None, n=9000, koko=.0033, putoa=3.4, tuuli=(-.9, .35), voima=1.0, siemen=5, oma=.004):
        r = np.random.default_rng(siemen)
        self.o, self.keski, self.ala, self.maa, self.voima = o, np.asarray(keski, float), np.asarray(ala, float), maa, PY.ajassa(voima)
        self.p0, self.f, self.nro = r.uniform(-1, 1, (n, 3)) * self.ala, r.uniform(0, 6.28, (n, 2)), r.permutation(n) / n
        self.k, self.v = koko * r.lognormal(0, .35, n), np.column_stack([tuuli[0] * r.uniform(.8, 1.2, n), tuuli[1] * r.uniform(.8, 1.2, n), -putoa * r.uniform(.8, 1.25, n)])
        m, s, ul = uusi("Ranta")
        c = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr(UV)})
        reu = s.m("MULTIPLY", s.ala(s.m("ABSOLUTE", c.outputs[0]), .25, 1, 1, 0), s.ala(s.m("ABSOLUTE", c.outputs[1]), .35, 1, 1, 0))
        if TARKKA:                                                                     # 4K: suorakaiteen kulmat näkyisivät valossa lautana, joten viirulla on pyöreät päät
            reu = s.ala(s.m("ADD", s.m("POWER", s.m("ABSOLUTE", c.outputs[0]), 2), s.m("POWER", s.m("ABSOLUTE", c.outputs[1]), 3)), .12, 1, 1, 0)
        w = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeMixShader", {0: .6, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.75, .79, .85)}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.80, .84, .90)})}), 1: s.n("ShaderNodeEmission", {"Color": (.6, .7, 1.0), "Strength": oma})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", reu, .62), 1: s.n("ShaderNodeBsdfTransparent"), 2: w}).outputs[0], ul.inputs[0])
        F = np.array([[0, 1, 3, 2], [2, 3, 5, 4]])[None] + np.arange(n)[:, None, None] * 6
        uv = np.tile([[-1, -1, 0], [1, -1, 0], [-1, 0, 0], [1, 0, 0], [-1, 1, 0], [1, 1, 0]], (n, 1))
        self.ob = Q.verkko("ranta", np.zeros((n * 6, 3)), F.reshape(-1, 4), m, {UV: uv})
        self.ob.visible_shadow = self.ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        a = t - self.o.t0
        p = self.p0 + self.v * a + .05 * np.sin(np.column_stack([a * 4 + self.f[:, 0], a * 3.3 + self.f[:, 1], 0 * self.f[:, 0]]))
        p = (p + self.ala) % (2 * self.ala) - self.ala + self.keski
        kam = np.asarray(self.o.kam.location) if getattr(self.o, "kam", None) else np.zeros(3)
        d = np.linalg.norm(p - kam, axis=1)
        k = np.maximum(self.k, d * .00022) * S_(d, 1.6, 4.5) * (self.nro < float(self.voima(t)))
        for f in getattr(self.o, "sateensuojat", []):
            k[f(p, t)] = 0
        if self.maa is not None:
            k[p[:, 2] < self.maa(p[:, 0], p[:, 1])] = 0
        siv = np.cross(self.v, p - kam)
        siv *= (k / (np.linalg.norm(siv, axis=1) + 1e-9))[:, None]
        pit = self.v * (.5 / N.FPS * .55) * (k > 0)[:, None]                                                    # suljin auki puoli ruutua
        pit += self.v / np.linalg.norm(self.v, axis=1)[:, None] * k[:, None]
        V = np.stack([p - siv - pit, p + siv - pit, p - siv, p + siv, p - siv + pit, p + siv + pit], 1)
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.update()


def rantasade(o, keski, ala, maa=None, m=None, voima=1.0, **k):
    """Räntäsade ja sen renkaat lätäköissä. m = verkot():n palauttama aine."""
    f = PY.ajassa(voima)
    if m is not None:
        o.joka(lambda t, i: setattr(m.node_tree.nodes["sade"].outputs[0], "default_value", float(f(t))))
    return Ranta(o, keski, ala, maa, voima=f, **k)


# ---------- koko näyttämö ----------

def harju(o, lahi=(-7, 9, -12, 20), kaista=(-140, 200), alue=(-60, 60, -130, 260), tuuli=.10, pysakki=True, varvut=None, puita=True, harva=1, tark=.055, **k):
    """Harjun näyttämö valon jälkeen: (maa, P, maan aine). k menee mannyt():lle; pysakin kohta pidetään auki."""
    maa = Harju(pysakki)
    k["kiellot"] = [*k.get("kiellot", ()), *([(6.2, 0, 3.6)] if pysakki else [])]
    P = mannyt(maa, alue=alue, **k) if puita else None
    if puita:
        maa.sulattaa(P)
        istuta(P, harva)
    m = verkot(o, maa, *lahi, tark=tark, kaista=kaista, alue=alue if puita else (0, 0, 0, 0))
    jarvi(o, maa, tuuli)
    if varvut:
        varvikko(maa, *varvut)
    return maa, P, m


def penger(o, lahi=(-6.5, 6.5, -6, 22), kaista=(-60, 320), tuuli=.12, tark=.055, markyys=1.0):
    """Penkereen näyttämö valon jälkeen: (maa, viitat, maan aine). Ei puita muistissa."""
    maa = Penger()
    m = verkot(o, maa, *lahi, tark=tark, kaista=kaista)
    jarvi(o, maa, tuuli)
    m.node_tree.nodes["markyys"].outputs[0].default_value = markyys
    kivet(maa, lahi[2] - 30, lahi[3] + 120)
    return maa, Viitat(o, maa), m


def valopiste(o, paikka, teho=900, koko=.16, vari=PY.LAMMIN):
    """Yksi lamppu kaukaa nähtynä: hehkuva kupu ja sen valo maassa."""
    x, y, z = paikka
    Q.laatikot("valopiste", [(x, y, z)], [(koko * 2, koko * 2, koko)], Q.m_valo("Valopiste", vari, 60), viiste=koko * .3)
    q = PY._spot(o, "Valopiste", vari, 150, .8, .1)
    q.location, q.data.energy = (x, y, z - .15), teho
    q.visible_glossy = False
    return q


# ---------- koeotokset ----------

def x01(o):
    """Pysäkki harjulla yöllä: märkä tie peilaa lampun, runkojen välistä vesi."""
    yo(o)
    maa, P, m = harju(o, lahi=(-7, 9, -14, 18), kiellot=[(-.6, -13, 3.5)])
    PY.Pysakki(o).lamppu.visible_glossy = True                                         # lampun valo venyy märkään tiehen
    rantasade(o, (2, 0, 3.6), (9, 13, 4.0), maa, m, .8)
    o.kamera(lambda t, i: (np.array([-.6, -13.0, 1.15]), np.array([2.7, 6, 1.9]), 27), None, keinu=.3)


def x02(o):
    """Kuja petäjien välissä matalalta."""
    yo(o)
    maa, P, m = harju(o, lahi=(-6, 12, 26, 50), kaista=(0, 260), alue=(-60, 60, 0, 330), kiellot=[(6.4, 28, 1.5)], linjat=[((6.4, 28), (9, 48), 1.3)], pysakki=False, varvut=((7.0, 32), 8.0))
    z = float(maa(6.4, 28.0))
    o.kamera(lambda t, i: (np.array([6.4, 28.0, z + .55]), np.array([5.4, 60, z + 3.2]), 26), None, keinu=.3)


def x03(o):
    """Ilmakuva: nauha kahden veden välissä yöllä, tiellä yksi valopiste."""
    yo(o, usva=1 / 2600.0, valotus=1.3)
    maa, P, m = harju(o, lahi=(-6, 8, -5, 6), tark=.15, kaista=(-300, 420), alue=(-190, 170, -560, 810), tiheys=.026, vapaa=5.0)
    valopiste(o, (2.6, 1.0, 6.4), 9000, .3)
    o.kamera(lambda t, i: (np.array([24.0, -270, 125]), np.array([-14, 60, 0]), 26), None, keinu=0)


def x04(o):
    """Penger yöllä: viitat häipyvät aavalle, ajovalot tulevat takaa."""
    yo(o, usva=1 / 2600.0)
    maa, v, m = penger(o)
    p, su = (1.6, -9.0, .9), (0, 1, -.035)
    for sx in (-.8, .8):
        q = PY._spot(o, "Ajovalo", (1.0, .90, .74), 62, .9, .05)
        q.location, q.data.energy = (p[0] + sx, p[1], p[2]), 2600
        N.kohti(q, (p[0] + sx, p[1] + 30, p[2] - 1.05))
        q.visible_glossy = False
    v.valaise(lambda t, i: [(p, su, 1.0)])
    o.kamera(lambda t, i: (np.array([-1.2, -4, 1.7]), np.array([.6, 60, 1.4]), 28), None, keinu=.3)


def x05(o):
    """Sama penger aamulla."""
    aamu(o)
    maa, v, m = penger(o, tuuli=.25, markyys=.55)
    o.kamera(lambda t, i: (np.array([-1.2, -4, 1.7]), np.array([.6, 60, 1.4]), 28), None, keinu=.3)


def x06(o):
    """Kuori ja maa läheltä: puoltatoista metriä petäjästä."""
    yo(o)
    maa, P, m = harju(o, lahi=(-13, -6, 36, 45), tark=.030, kaista=(10, 120), alue=(-60, 60, 0, 200), pysakki=False, lisat=[(-10.2, 41.0, 1.0)], kiellot=[(-8.9, 40.0, 1.0)], linjat=[((-8.9, 40.0), (-13, 45), .5)], varvut=((-10, 41), 4.5, 7.0))
    z = float(maa(-10.2, 41.0))
    a = N.valo(o.s, (-7.6, 41.8, z + 2.6), (-10.2, 41, z + .7), 110, .5, PY.LAMMIN, "Lampun kajo")
    o.kamera(lambda t, i: (np.array([-8.95, 40.05, z + 1.25]), np.array([-10.25, 41.15, z + .62]), 30), None, keinu=.2)


def x07(o):
    """Aamu harjutiellä: aurinko runkojen välistä, vesi molemmin puolin."""
    aamu(o)
    maa, P, m = harju(o, lahi=(-7, 9, 20, 44), kaista=(-20, 300), alue=(-60, 60, -30, 420), pysakki=False, tuuli=.05)
    o.kamera(lambda t, i: (np.array([-1.4, 20.0 + .4 * (t - o.t0), 1.5]), np.array([3, 60, 4.2]), 24), None, keinu=.3)


LISTA = [("x01", T("muisto_huilu"), x01), ("x02", T("muisto_oboe"), x02), ("x03", T("hakkaus"), x03), ("x04", T("fis_urkupiste"), x04), ("x05", T("nousu_fis"), x05), ("x06", T("isku_fis"), x06), ("x07", T("c_isku"), x07)]
LOPPU = T("c_isku") + 5.0


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], min(t[i + 1], t[i] + 5.0), f) for i, (n, _, f) in enumerate(LISTA)]
