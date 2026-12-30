"""Tunturi, 1:06-3:11: kartta vie pohjoiseen, sitten Saana, porotokka ja tuisku. Origo Tsahkaljärven jäällä Saanan edessä; +y osoittaa Saanalle (luoteeseen), +x koilliseen, z = 0 on jään pinta.
Maasto: Maanmittauslaitos, korkeusmalli 10 m (CC BY 4.0). Poro: best3deu (CC BY 4.0)."""
import math
import os

import bpy
import numpy as np

import ajo as A
import alku as AL
import demo as DE
import digi as DG
import hahmo as H
import huuru as HU
import jarvi as J
import liike as M
import nayttamo as N
import paikat as Q
import pyora as PY
import ranta as RA
from otos import ISOT, T, tahti
from solmut import uusi

D = J.D / "maasto" / "lappi"
E0, N0 = 257600.0, 7669000.0
R2 = math.sqrt(.5)
S_ = M.pehmea
def _korkeusmalli():
    f = D / "korkeus.npy"
    if not f.exists():
        raise FileNotFoundError("aja ensin: .venv/Scripts/python.exe elokuva/maasto.py lappi")
    return np.load(f)


TARKKA = os.environ.get("TARKKA") == "1"                                                    # 4K-renderointi: hienommat karvat; muuten kaikki ennallaan


class Maa:
    """Korkeus samasta funktiosta kaikille: maasto, porot ja hänen jalkansa. tasainen: [(x, y, säde)] = tallattu kohta."""
    def __init__(self, tasainen=()):
        self.F, self.tas, self.tarkka = _korkeusmalli(), tasainen, None
        self.z0 = float(self._z(0.0, 0.0))

    def _z(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        e, n = E0 + R2 * (x - y), N0 + R2 * (x + y)
        r, c = np.clip((7686000 - n) / 10 - .5, 0, 2398.9), np.clip((e - 236000) / 10 - .5, 0, 4798.9)
        i, j = r.astype(int), c.astype(int)
        u, v, F = r - i, c - j, self.F
        return (F[i, j] * (1 - v) + F[i, j + 1] * v) * (1 - u) + (F[i + 1, j] * (1 - v) + F[i + 1, j + 1] * v) * u

    def __call__(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = self._z(x, y) - self.z0
        u, v = x * .94 + y * .34, -x * .34 + y * .94                                          # tuulen suunta: sastrugit ovat pitkiä tuulen mukaan
        a = .16 * RA.kohina(u / 5.0, v, 2.6, 3, 4) + .05 * RA.kohina(u / 3.0, v, .7, 2, 8)
        if self.tarkka:                                                                       # hieno pinta häipyy tarkan ruudukon reunaan: karkea ruudukko ei pystyisi siihen, ja saumaan jäisi porras
            x0, x1, y0, y1 = self.tarkka
            a = a * S_(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)), .5, 5.0)
        a = a + .55 * RA.kohina(u / 2.2, v, 31, 2, 6)
        w = np.ones_like(a)
        for px, py, r in self.tas:
            w = w * S_(np.hypot(x - px, y - py), r * .5, r * 1.6)
        return z + a * w * .8


def m_tunturi():
    """Tuulen pieksemä lumi, jyrkänteissä kivi. Säädöt: kartta (korkeuskäyrien valo 0..1), rengas1..4 (säde m) ja valo1..4."""
    m, s, ul = uusi("Tunturi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
    d = s.n("ShaderNodeCameraData", ulos="View Distance")
    ko = s.kohina(P, .012, 8, .6)
    lumi = s.vari(s.ala(ko, .3, .7), (.60, .66, .78), (.80, .84, .92))
    kivi = s.vari(s.ala(s.kohina(P, .05, 8, .65), .3, .7), (.035, .036, .042), (.16, .155, .155))
    v = s.vari(s.ala(s.m("ADD", nz, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .03, 8, .7), .5), .42)), .60, .80), kivi, lumi)
    pit = s.v("MULTIPLY", P, (1.0, 1.0, 1.0))
    hi = s.m("ADD", s.kohina(pit, 9, 5, .6), s.m("MULTIPLY", s.kohina(P, 70, 3, .6), .4))
    nor = s.kuoppa(hi, .35, .03)
    kim = s.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 240}, "Color")
    kide = s.m("GREATER_THAN", s.n("ShaderNodeSeparateColor", {"Color": kim}, "Red"), .97)
    nor = s.v("NORMALIZE", s.v("ADD", nor, s.v("SCALE", s.v("SUBTRACT", kim, (.5, .5, .5)), sk=s.m("MULTIPLY", kide, 1.0))))
    # korkeuskäyrät: 25 m ja 100 m, viiva noin pikselin levyinen joka etäisyydellä
    ti = s.m("DIVIDE", s.m("SQRT", s.m("SUBTRACT", 1.0002, s.m("MULTIPLY", nz, nz))), s.m("MAXIMUM", nz, .2))
    def kayra(vali, pak):
        q = s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", s.m("ADD", k.outputs[2], vali * .5), vali)), .5))
        q = s.m("MULTIPLY", q, vali)
        return s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", q, s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", d, .00075), pak), s.m("ADD", ti, .02))), .6, 1.5))
    ek = s.m("MULTIPLY", s.m("MAXIMUM", s.m("MULTIPLY", kayra(25.0, 1.5), .45), kayra(100.0, 2.8)), s.m("MULTIPLY", s.arvo("kartta", 0), s.ala(k.outputs[2], 8, 40)))
    ek0 = ek
    # torven renkaat lumessa hänestä ulospäin
    r = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", k.outputs[0], s.arvo("rx", 0)), "Y": s.m("SUBTRACT", k.outputs[1], s.arvo("ry", 0))}))
    r = s.m("ADD", r, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .35, 4, .6), .5), s.m("MULTIPLY", r, .05)))
    # kartta syttyy hänestä ulospäin: vain säteen kartta_r sisällä, reunalla kirkas rintama
    kr = s.arvo("kartta_r", 60000)
    ek = s.m("MULTIPLY", ek0, s.m("ADD", s.ala(s.m("DIVIDE", r, kr), .90, 1.0, 1.0, 0.0), s.m("MULTIPLY", s.m("EXPONENT", s.m("MULTIPLY", s.m("POWER", s.m("DIVIDE", s.m("SUBTRACT", s.m("DIVIDE", r, kr), .93), .06), 2), -1)), 1.6)))
    er = 0
    for j in range(1, 5):
        ra = s.arvo(f"rengas{j}", 1)
        q = s.m("DIVIDE", s.m("SUBTRACT", r, ra), s.m("ADD", .035, s.m("MULTIPLY", d, .0022)))
        g = s.m("EXPONENT", s.m("MULTIPLY", s.m("MULTIPLY", q, q), -1))
        taka = s.m("MULTIPLY", s.m("LESS_THAN", r, ra), s.m("EXPONENT", s.m("DIVIDE", s.m("MINIMUM", s.m("SUBTRACT", r, ra), 0), s.m("ADD", .3, s.m("MULTIPLY", ra, .12)))))      # hehku jää hetkeksi renkaan sisäpuolelle; MINIMUM estää äärettömän kaukana (0 x ääretön sammuttaisi koko hehkun)
        er = s.m("ADD", er, s.m("MULTIPLY", s.m("ADD", g, s.m("MULTIPLY", taka, .10)), s.arvo(f"valo{j}", 0)))
    em = s.v("ADD", s.v("SCALE", (1.0, .62, .22), sk=ek), s.v("SCALE", (1.0, .56, .17), sk=er))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", .68, s.m("MULTIPLY", kide, .45)), "Specular IOR Level": .4, "Normal": nor, "Emission Color": em, "Emission Strength": 1.0})
    J.usvalla(s, ul, b, (.075, .085, .135), 1 / 14000.0)
    return m


def maasto(o, maa, x0=-22, x1=22, y0=-14, y1=46, tark=.10, kohta=(0, 0), kauko=(-9000, 9001, -400, 15001, 20)):
    """Kolme sisäkkäistä ruudukkoa. kohta: missä kohdassa tunturia ollaan (tarkat ruudukot siirtyvät sinne)."""
    cx_, cy_ = kohta
    x0, x1, y0, y1 = x0 + cx_, x1 + cx_, y0 + cy_, y1 + cy_
    maa.tarkka = (x0, x1, y0, y1)
    m = m_tunturi()
    def ruudukko(nimi, xs, ys, pois=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        n, k = X.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        if pois is not None:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            F = F[~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))]
        return Q.verkko(nimi, np.stack([X, Y, maa(X, Y)], -1).reshape(-1, 3), F, m, silea=True)
    ruudukko("tunturi_lahi", np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark))
    k = 1.0
    ruudukko("tunturi_keski", np.arange(cx_ - 260, cx_ + 260 + k, k), np.arange(cy_ - (60 if cy_ == 0 else 260), cy_ + (700 if cy_ == 0 else 260) + k, k), (x0 + k, x1 - k, y0 + k, y1 - k))
    ruudukko("tunturi", np.arange(*kauko[:2], kauko[4]), np.arange(*kauko[2:4], kauko[4]), (cx_ - 240, cx_ + 240, cy_ - (40 if cy_ == 0 else 240), cy_ + (680 if cy_ == 0 else 240)))
    return m


# ---------- porot ----------

SILMA_ULOS = .0066                                                                   # munan kuvun korkein kohta ihon pinnasta, m
SILMA_R = .041                                                                       # silmämunan säde mallin koossa, m (näkyvä aukko noin 42 x 31 mm)
MITTA = 43.0                                                                         # mallin yksikköä metrissä


class Tokka:
    """Porot omina verkkoinaan: asennot mallin omasta tallenteesta, turkki lyhyinä karvoina lähimmille. paikat: (x, y, suunta, asento 0..349, koko)."""
    def __init__(self, o, maa, paikat, karvaa=26000, turkki=4, siemen=5, pako=None, laukka=None, kamera=(0.0, -8.0), paa=None, nosto=None):
        """paa: tämä yksi poro on isosarvinen pääporo (paaporo.py), muut ovat entisiä poroja (Niko 29. ja 30.12.2026); nosto = hetki, jolloin pääporo nostaa päänsä (None = pää on jo ylhäällä). pako = (hetki, [(jakso, lisäkääntymä, viive), ...]): jokainen säikähtää ja lähtee juoksuun yhtenä liikkeenä (juoksu.py).
        laukka = dict(puut, ...): lauma.py laskee radat, juoksu tallenteesta. laukka = (vauhti, hetket): vanhat otokset ja pääporon kävely."""
        z = np.load(J.D / "porot" / "poro.npz")
        self.V, self.F, self.o, self.maa = z["V"] * (1.0 / MITTA), z["F"], o, maa               # säkäkorkeus noin 1,05 m
        self.V = self.V - np.array([self.V[..., 0].mean(), self.V[..., 1].mean(), self.V[0, :, 2].min()])
        kuva, uv = z["kuva"], z["uv"]
        h, w = kuva.shape[:2]
        c = kuva[np.clip(((uv[:, 1] % 1) * h).astype(int), 0, h - 1), np.clip(((uv[:, 0] % 1) * w).astype(int), 0, w - 1)]
        har = c.mean(1, keepdims=True)
        self.c = np.clip((har + (c - har) * .85) * np.array([.86, .76, .68]), 0, 1) ** 1.35        # maalattu väri luonnollisemmaksi
        self.sarvi = (self.V[0, :, 2] > 1.52) & (np.abs(self.V[0, :, 0]) > .03)
        self.naama = (self.V[0, :, 1] < -.44) & (self.V[0, :, 2] > .98)
        q0 = self.V[0]                                                                          # oikean poron väritys: vaalea kaula ja perä, harmaanruskea selkä, tummat jalat ja naama
        yy, zz = q0[:, 1], q0[:, 2]
        def vyo(x, a, b, r): return S_(x, a - r, a + r) * (1 - S_(x, b - r, b + r))
        kaula = vyo(yy, -.62, -.16, .10) * S_(zz, .62, .86) * (1 - self.naama)
        pera = S_(yy, .52, .66) * S_(zz, .60, .74)
        jalat = 1 - S_(zz, .36, .62)
        kirk = self.c.mean(1, keepdims=True)
        def sek(w, v): self.c[:] = self.c * (1 - w[:, None]) + np.array(v) * (.75 + .6 * kirk) * w[:, None]
        sek(np.full(len(q0), .55), (.17, .135, .115)); sek(jalat * .8, (.075, .060, .052)); sek(kaula * .85, (.50, .46, .42)); sek(pera * .8, (.52, .49, .46)); sek(self.naama * .7, (.085, .066, .055))
        self.V[..., 0] *= np.where(self.sarvi, 1, .88)                                            # malli on leveä: solakammaksi
        self._paa_kuntoon()
        r = np.random.default_rng(siemen)
        self.p = [dict(x=x, y=y, a=a, k=k, s=s, savy=r.uniform(.62, 1.15)) for x, y, a, k, s in paikat]
        self.m, self.mk = self._aine("Poro", False), self._aine("Karva", True)
        kam = np.array(kamera, float)
        if paa is not None:
            import paaporo
            self.p[paa]["malli"] = paaporo.Paaporo(self, self.p[paa], nosto)
        self._radat(o, z, pako, laukka, r)
        j = np.argsort([np.hypot(q["x"] - kam[0], q["y"] - kam[1]) for q in self.p])
        for n_, i in enumerate(j):
            self.p[i].get("malli", self)._luo(self.p[i], n_, karvaa if "malli" in self.p[i] else int(karvaa / (1 + n_ * .4)) if n_ < turkki else 0, r)
        if getattr(o, "hanki", None):                                                           # painuva lumi: sorkat jättävät jäljet
            import hanki as HK
            HK.poron_jaljet(o, self)

    def _paa_kuntoon(self):
        """Poron pää: leveä karvainen turpa, korvat, silmämunan paikka ja pään väritys. Muutokset lasketaan pään omassa koordinaatistossa, joten ne kulkevat mukana jokaisessa liikkeessä."""
        import poro_liike as PL
        v = self.V[0]
        n0 = self.n0 = len(v)
        self.pv = np.flatnonzero((PL.W[:, next(j for j, x in enumerate(PL.pn) if x.startswith("neck04"))] > .95) & ~self.sarvi)
        _, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)                           # irralliset osat: mallin omat silmämunat
        osa = inv.ravel().copy()
        for _ in range(60):
            m = osa[self.F].min(1)
            for k in range(3):
                np.minimum.at(osa, self.F[:, k], m)
            w = np.full(inv.max() + 1, 10 ** 6)
            np.minimum.at(w, inv.ravel(), osa)
            osa = w[inv.ravel()]
        self.muna = np.isin(osa, [k for k, c in zip(*np.unique(osa, return_counts=True)) if c < 200])
        self.sk = np.array([v[self.muna & (np.sign(v[:, 0] + .004) == a)].mean(0) for a in (1, -1)])
        self.pv = self.pv[~self.muna[self.pv]]
        d = np.zeros((n0, 3))
        tur = S_(-v[:, 1], .53, .63) * ~self.sarvi
        d[:, 0] = v[:, 0] * .13 * tur                                                             # turpa leveämmäksi ja tylpemmäksi
        d[:, 2] = -.012 * tur * (1 - S_(v[:, 2], 1.22, 1.29))
        ylh = np.exp(-((v[:, 1] - self.sk[0, 1]) / .045) ** 2 - ((v[:, 2] - self.sk[0, 2] - .052) / .022) ** 2) * S_(np.abs(v[:, 0]), .03, .06) * ~self.sarvi * ~self.muna
        d[:, 0] += np.sign(v[:, 0]) * .012 * ylh                                                  # kulmakaari silmän ylle
        self.iho = []                                                                           # ihon pinta silmän kohdalla: korkeus silmän suuntaan toisen asteen pintana ympäröivistä kärjistä
        for k in (0, 1):
            w, e, y = self._silman_akselit(k)
            q = v + d - self.sk[k]
            m = np.flatnonzero((np.hypot(q @ e, q @ y) < .075) & (q @ w > -.02) & ~self.muna & ~self.sarvi)
            K = lambda a, b: np.stack([1 + 0 * a, a, b, a * a, a * b, b * b], -1)
            g = np.exp(-(np.hypot(q[m] @ e, q[m] @ y) / .05) ** 2)[:, None]
            self.iho.append((K, np.linalg.lstsq(np.concatenate([K(q[m] @ e, q[m] @ y) * g, .15 * np.diag([0, 0, 0, .02, .02, .02])]), np.r_[(q[m] @ w) * g[:, 0], np.zeros(6)], rcond=None)[0]))
            m = self.muna & (np.sign(v[:, 0] + .004) == 1 - 2 * k)
            d[m] = (self.sk[k] + .046 * w - v[m]) * .50                                           # kaukaisten porojen silmä on mallin oma muna: pienemmäksi
        self.dp = d
        self.lp = v + d                                                                         # lepoasento, johon pää sovitetaan
        # korvat: pehmeä lehti, jossa on ulkopinta ja kovera sisäpinta
        nr, nk = 9, 12
        u, a = np.linspace(0, 1, nr)[:, None], np.linspace(0, 2 * math.pi, nk, endpoint=False)[None]
        lev = .034 * np.sin(math.pi * (.16 + .84 * u) ** .80) ** .75 + .001
        y = np.where(np.sin(a) > 0, .55, -.05 - .62 * S_(u, .1, .5) * -1 * .9) * np.sin(a) * lev    # takaa kupera, edestä kovera
        K_ = np.stack([np.cos(a) * lev, y + .018 * u ** 2, u * .125 + 0 * a], -1).reshape(-1, 3) * 1.12
        i, j = np.meshgrid(np.arange(nr - 1), np.arange(nk), indexing="ij")
        i, j, j2 = i.ravel(), j.ravel(), (j.ravel() + 1) % nk
        FK = np.concatenate([np.stack([i * nk + j, i * nk + j2, (i + 1) * nk + j2], 1), np.stack([i * nk + j, (i + 1) * nk + j2, (i + 1) * nk + j], 1)])
        self.korva = K_
        self.F = np.concatenate([self.F, FK + n0, FK + n0 + len(K_)]).astype(np.int32)
        nl = 2 * len(K_)
        sisa = np.tile((np.sin(a) < -.2).repeat(nr, 0).ravel(), 2)
        reuna = np.tile((u.repeat(nk, 1)).ravel(), 2)
        ck = np.where(sisa[:, None], np.array([.40, .36, .32]), np.array([.20, .165, .14])) * (1 - .35 * S_(reuna, .75, 1))[:, None]
        self.lepo2 = np.concatenate([self.lp, *[self._korva(sg, 0.0) for sg in (1, -1)]])
        self.c = self._paan_vari(self.lepo2, np.concatenate([self.c, ck]))
        self.c[:n0][self.muna] = (.012, .009, .008)
        self.sarvi = np.r_[self.sarvi, np.zeros(nl, bool)]
        self.naama = np.r_[self.naama, np.zeros(nl, bool)]
        self.onkorva = np.r_[np.zeros(n0, bool), np.ones(nl, bool)]
        self.kalju = self.sarvi | np.r_[self.muna, np.zeros(nl, bool)]

    def _korva(self, sg, kaanto):
        """Korva pään koordinaatistossa. kaanto 0 = rauhassa sivulle ja eteen, 1 = terävänä pystyssä ja kääntyneenä taaksepäin ääntä kohti."""
        z = np.array([sg * (.86 - .28 * kaanto), .34 + .10 * kaanto, .30 + .50 * kaanto])
        z /= np.linalg.norm(z)
        an = math.radians(18 + 95 * kaanto)                                                     # mihin aukko osoittaa: edestä sivun kautta taakse
        e = np.array([sg * math.sin(an), -math.cos(an), 0])
        y = -(e - z * (e @ z))
        y /= np.linalg.norm(y)
        return self.korva @ np.stack([np.cross(y, z), y, z]) + np.array([sg * .088, -.222, 1.395])

    def _paan_vari(self, P, c):
        """Pään väri lepoasennon paikasta: tummanruskea turvan selkä, harmaampi poski, vaalea leuka ja huulten seutu, tumma silmän ympärys."""
        x, y, z = np.abs(P[:, 0]), -P[:, 1], P[:, 2]
        ei = (P[:, 2] > 1.5) | (y < .20) | (P[:, 2] < 1.02)
        c = np.array(c, float)
        def sek(w, v):
            nonlocal c
            w = np.where(ei, 0, w)[:, None]
            c = c * (1 - w) + np.array(v) * w
        poski = S_(y, .33, .47)
        sek(.9 * poski, (.20, .165, .138))
        sek(.90 * S_(y, .40, .53) * S_(z + .35 * (y - .5), 1.22, 1.32), (.080, .061, .049))              # turvan selkä ja otsa tummimmat
        sek(.8 * poski * (1 - S_(z, 1.205, 1.255)), (.36, .32, .28))                               # leuka
        sek(.75 * S_(y, .640, .680), (.30, .265, .235))                                            # huulten vaalea karva
        sek(.75 * np.exp(-((z - 1.247 - .10 * (.69 - y)) / .0055) ** 2) * S_(y, .575, .61), (.035, .027, .023))      # suu
        d = self._silman_kehalla(P)
        sek(.60 * S_(d, 1.3, 1.6) * (1 - S_(d, 2.2, 3.4)), (.30, .262, .230))                        # vaalea karvakehä silmän ympärillä
        for k in (0, 1):                                                                       # tumma juova etunurkasta alas ja eteen (kyynelrauhanen)
            w_, e_, y_ = self._silman_akselit(k)
            a_, t_ = self._silman_pinta(k) + e_ * .024 - y_ * .002, (e_ * .72 - y_ * .69) / np.hypot(.72, .69)
            m_ = np.clip((P - a_) @ t_, 0, .034)
            sek(.88 * np.exp(-(np.linalg.norm(P - a_ - m_[:, None] * t_, axis=1) / (.0062 - .06 * m_)) ** 2), (.026, .020, .017))
        sek(.97 * (1 - S_(d, 1.42, 1.72)), (.020, .015, .013))                                      # luomen musta karvaton reuna
        return c

    def _silman_kehalla(self, P):
        """Etäisyys silmästä luomiaukon mitoissa: 1 = aukon reuna, 1,3 = mustan luomen reuna, siitä ulospäin karvaa."""
        r = []
        for k in (0, 1):
            w, e, y = self._silman_akselit(k)
            q = P - self._silman_pinta(k)
            r.append(np.sqrt((q @ e / .0215) ** 2 + (q @ y / .0172) ** 2 + (np.maximum(np.abs(q @ w) - .012, 0) / .012) ** 2))
        return np.minimum(*r)

    def _ihon_korkeus(self, k, a, b):
        """Ihon korkeus silmän ympärillä silmän suuntaan."""
        return self.iho[k][0](a, b) @ self.iho[k][1]

    def _silman_pinta(self, k):
        return self.sk[k] + float(self.iho[k][1][0]) * self._silman_suunta(k)

    def _silman_akselit(self, k):
        """Silmän suunta ulos, silmäkulmien suunta (sisäkulma edessä ja alempana) ja ylös."""
        w = self._silman_suunta(k)
        e = np.array([0, -1.0, -.18])
        e = e - w * (e @ w)
        e /= np.linalg.norm(e)
        y = np.array([0, 0, 1.0]) - w * w[2]
        y = y - e * (y @ e)
        return w, e, y / np.linalg.norm(y)

    def _silman_suunta(self, k):
        d = np.array([.94 * (1 - 2 * k), -.30, .12])
        return d / np.linalg.norm(d)

    def _sovita_paa(self, v, koko=1.0):
        """Pään kierto ja paikka verkon asennosta."""
        A, B = self.lp[self.pv] * koko, v[self.pv]
        a, b = A.mean(0), B.mean(0)
        U, _, Vt = np.linalg.svd((A - a).T @ (B - b))
        R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
        return R, b - R @ a

    def _paa_mukaan(self, v, korvat=0.0):
        R, x = self._sovita_paa(v + self.dp)
        R, x = self._sovita_paa(v + self.dp @ R.T)
        return np.concatenate([v + self.dp @ R.T, *[self._korva(sg, korvat) @ R.T + x for sg in (1, -1)]])

    def _aine(self, nimi, karva):
        m, s, ul = uusi(nimi)
        v = s.attr("vari", "Color")
        if not karva:
            k = s.kohina(s.n("ShaderNodeTexCoord", ulos="Object"), 26, 6, .65)
            v = s.vari(s.ala(k, .3, .7), s.v("SCALE", v, sk=.62), v)
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .92, "Specular IOR Level": .08, "Sheen Weight": .10, "Sheen Roughness": .6, "Sheen Tint": (.9, .88, .85, 1)})
        s.t.links.new(b.outputs[0], ul.inputs[0])
        return m

    def _radat(self, o, z, pako, laukka, r):
        """Jokaisen poron paikka, suunta ja liike joka ruudulle. Juoksu ja säikähdys: juoksu.py, tallenne 1:1."""
        import juoksu as JU
        self.La = np.load(J.D / "porot" / "poro_liike.npz")["laukka"][:24] / MITTA - np.array([z["V"][..., 0].mean(), z["V"][..., 1].mean(), 0]) / MITTA
        t = o.t
        if isinstance(laukka, dict):
            import lauma as LA
            for q, u in zip(self.p, LA.juokse(t, [(q["x"], q["y"], q["a"], q["k"], q["s"]) for q in self.p], **laukka)):
                if "malli" in q:                                                            # sama tallenne ja vaihe pääporon omilla luilla
                    u["liike"].d = lambda k, a: JU.data()[f"paa_{k.rstrip('P')}_{a}"]
                q.update(u, w=np.ones(len(t)))
            return
        for j, q in enumerate(self.p):
            n = len(t)
            q["X"], q["A"], q["w"], q["ph"], q["v"] = np.tile([q["x"], q["y"]], (n, 1)).astype(float), np.full(n, q["a"]), np.zeros(n), np.zeros(n), np.zeros(n)
            if pako is not None:                                                            # (hetki, joka porolle: jakso, lisäkääntymä asteina, viive)
                tp, porot = pako
                jakso, lisa, viive = porot[j]
                li = JU.Liike(JU.data(), "paa" if "malli" in q else "vanha", jakso, JU.KIERROT[1] if "malli" in q else JU.KIERROT[j % 3])
                u = t - tp - viive
                k0, k1 = (.95, .70) if jakso.startswith("saikky") else (.30 if jakso.startswith("kaannos") else .05, 1.25)      # takajaloillaan se ei käänny: ohjaus vasta, kun etujalat ovat maassa
                tr, X, A, v = li.rata((q["x"], q["y"]), q["a"], lambda x: math.radians(lisa) * float(S_(x, k0, k0 + k1)), q["s"], u[-1])
                f = lambda a: np.interp(np.maximum(u, 0), tr, a)
                q["X"], q["A"], q["v"], q["w"] = np.stack([f(X[:, 0]), f(X[:, 1])], 1), f(A), f(v) * (u >= 0), (u >= 0).astype(float)
                q.update(liike=li, u=u, ts=tp + viive)
                continue
            elif laukka is not None:
                vau, het = laukka
                q["A"] = q["a"] + .06 * np.sin(t * r.uniform(.6, 1.1) + r.uniform(0, 6))
                q["v"] = np.full(n, vau * r.uniform(.92, 1.10))
                q["w"] = np.ones(n)
                q["ph"] = np.interp(t, het, np.arange(len(het))) + r.normal(0, .07) + q.get("vaihe", 0)    # laukka osuu puolinuoteille
            else:
                continue
            h = np.stack([np.sin(q["A"]), -np.cos(q["A"])], 1) * q["v"][:, None]
            q["X"] = np.array([q["x"], q["y"]]) + np.vstack([[0, 0], np.cumsum((h[1:] + h[:-1]) / 2 * np.diff(t)[:, None], 0)])

    def polyt(self, o, vali=.13, alkaen=None):
        """Lumipöly kavioista: [t0, paikka, nopeus, koko, elo, peitto] laukkaaville."""
        r, out = np.random.default_rng(7), []
        for q in self.p:
            for t0 in np.arange(o.t[0], o.t[-1], vali) + r.uniform(0, vali):
                i = min(int((t0 - o.t[0]) * N.FPS), len(o.t) - 1)
                if q["v"][i] < 2:
                    continue
                h = np.array([math.sin(q["A"][i]), -math.cos(q["A"][i]), 0])
                x, y = q["X"][i] + r.normal(0, .22, 2) - h[:2] * r.uniform(-.3, .7)
                out.append((t0, x, y, float(self.maa(x, y)) + .12, *(h * q["v"][i] * .22 + r.normal(0, .55, 3) + [0, 0, .8]), r.uniform(.16, .34), r.uniform(.8, 1.7), r.uniform(.16, .34)))
        return out

    def _maassa(self, v, x, y, su, koko=1.0, vauhti=0.0):
        """Poro maahan rinteen mukaan (Niko 30.12.2026: "Juokseeko ne porot siinä lumen pinnalla"): neljän sorkan kohdalta mitattu taso, jolle koko eläin asettuu. Ennen korkeus tuli vain keskikohdasta, ja rinteessä sorkat jäivät hangen pinnalle.
        Sorkat uppoavat hankeen, juostessa syvemmälle."""
        c, s = math.cos(su), math.sin(su)
        p = koko * np.array([[a, b] for a in (-.13, .13) for b in (-.20, .56)])                      # sorkkien paikat rungon alla: pää on -y:ssä
        P = p @ np.array([[c, s], [-s, c]]) + [x, y]
        g = np.linalg.lstsq(np.column_stack([P - [x, y], np.ones(4)]), np.asarray(self.maa(P[:, 0], P[:, 1]), float), rcond=None)[0]
        up = getattr(self.maa, "uppo", .05)
        return np.column_stack([v[:, :2], v[:, 2] + g[2] + (v[:, 0] - x) * g[0] + (v[:, 1] - y) * g[1] - up * (1 + .6 * float(S_(vauhti, .8, 3.5)))])

    @staticmethod
    def _juoksee(q, i, seisoo):
        """Tallenteen asento; säikähdyksen alussa seisova asento vaihtuu siihen 0,16 sekunnissa."""
        u, v = q["u"][i], q["liike"].verkko(max(q["u"][i], 0))
        w = float(S_(u, 0, .16)) if q["liike"].na else 1.0
        return v if w >= 1 else seisoo * (1 - w) + v * w

    def asento(self, q, i):
        if "malli" in q:
            return q["malli"].asento(q, i)
        i = min(i, len(q["A"]) - 1)
        t = (q["k"] + i * .5) % 349
        a = int(t)
        v = self.V[a] + (self.V[min(a + 1, 349)] - self.V[a]) * (t - a)
        w = q["w"][i]
        if w > 0 and ("liike" not in q or q["u"][i] >= 0):
            if "liike" in q:
                v = self._juoksee(q, i, v)
            else:
                f = (q["ph"][i] % 1) * 24
                k = int(f) % 24
                v = v * (1 - w) + (self.La[k] + (self.La[(k + 1) % 24] - self.La[k]) * (f - int(f))) * w
        an = q["A"][i]
        c, s = math.cos(an), math.sin(an)
        v = self._paa_mukaan(v, float(S_(q["u"][i], 0, .12) * (1 - .5 * S_(q["u"][i], .5, .9))) if "liike" in q and q["liike"].na else 0.0) * q["s"] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        x, y = q["X"][i]
        return self._maassa(v + np.array([x, y, 0]), x, y, an, q["s"], q["v"][i])

    def _luo(self, q, n, karvaa, r):
        v = self.asento(q, 0)
        c = np.where(self.sarvi[:, None], np.array([.24, .19, .15]), self.c * q["savy"])
        ob = Q.verkko(f"poro{n}", v, self.F[~np.r_[self.muna, np.zeros(len(v) - self.n0, bool)][self.F].any(1)] if karvaa else self.F, self.m, silea=True)      # lähellä mallin silmämunat korvataan omilla
        a = ob.data.color_attributes.new("vari", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
        md = ob.modifiers.new("Sileä", "SUBSURF")
        md.levels = md.render_levels = 1
        q["ob"] = ob
        if karvaa:
            tri = self.F[~self.kalju[self.F].any(1)]
            A = np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=1)
            A = A * (1 + 2.0 * self._parta(self.lepo2[tri].mean(1)) + .6 * self.naama[tri].all(1))
            f = tri[r.choice(len(tri), karvaa, p=A / A.sum())]
            u = r.random((karvaa, 2))
            u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
            q["kar"] = (f, np.column_stack([1 - u.sum(1), u]), r.normal(0, .25, (karvaa, 3)), r.uniform(.6, 1.15, karvaa))
            savyt, ohut = r.uniform(.75, 1.2, (karvaa, 1)), 1.0
            if TARKKA:                                                                       # 4K: 1,6 mm:n karvat näkyisivät yksittäisinä piikkeinä, joten niitä on kahdeksan kertaa enemmän ja ne ovat kolmasosan paksuisia; oma arvonta, jotta muu lauma pysyy samana
                rt, karvaa, ohut = np.random.default_rng(4000 + n), 8 * karvaa, .34
                f = tri[rt.choice(len(tri), karvaa, p=A / A.sum())]
                u = rt.random((karvaa, 2))
                u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
                q["kar"] = (f, np.column_stack([1 - u.sum(1), u]), rt.normal(0, .25, (karvaa, 3)), rt.uniform(.6, 1.15, karvaa))
                savyt = rt.uniform(.75, 1.2, (karvaa, 1))
            L0 = (self.lepo2[f] * q["kar"][1][..., None]).sum(1)                                  # karvan juuri lepoasennossa: väri ja pituus tulevat siitä
            pa_, korv = self._parta(L0), self.onkorva[f].any(1)
            cv = (c[f] * q["kar"][1][..., None]).sum(1)
            cv = np.where(korv[:, None], cv, self._paan_vari(L0, cv / q["savy"]) * q["savy"])
            cv = (cv * (1 - .5 * pa_[:, None]) + np.array([.55, .51, .465]) * .5 * pa_[:, None]) * savyt
            ds = self._silman_kehalla(L0)
            pit = np.clip(L0[:, 2] / 1.1, .25, 1)
            pit = pit * (1 - .80 * S_(-L0[:, 1], .36, .50) * S_(L0[:, 2], 1.02, 1.12)) * (.24 + .76 * S_(ds, 1.4, 4.2)) * (ds > 1.17)
            q["pit"], q["parta"] = np.where(korv, .34, pit + 2.6 * pa_), pa_
            q["turkki"] = self._karvaverkko(n, karvaa, cv, ohut)
            self._karvat(q, v)
            self._silmat(q, n)

    def _karvaverkko(self, n, karvaa, vari, ohut):
        cu = bpy.data.hair_curves.new(f"turkki{n}")
        cu.add_curves([4] * karvaa)
        ko = bpy.data.objects.new(f"turkki{n}", cu)
        bpy.context.scene.collection.objects.link(ko)
        cu.materials.append(self.mk)
        cu.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(np.array([.0016, .0014, .0010, .0002], np.float32) * np.float32(ohut), karvaa))
        cu.attributes.new("vari", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.column_stack([vari, np.ones(karvaa)]).astype(np.float32).ravel())
        return ko

    def _parta(self, P):
        """Kaulan parta: pitkä vaalea karva leuan alta rintaan."""
        x, y, z = np.abs(P[:, 0]), -P[:, 1], P[:, 2]
        return S_(y, .16, .37) * S_(z, .50, .80) * (1 - S_(z, 1.02, 1.19)) * (1 - S_(x, .03, .17))

    LUOMI = (.046, .042), (-.0010, .0014, .0026, .0034, .0040, .0038, -.0060)                            # luomirenkaan ulkoreuna ylhäällä ja alhaalla, paksuus sisältä ulos
    MUNA = 1.25                                                                              # kuinka laaja kupu munasta tehdään (rad)
    LUOMEN_VARI = (.42, .80), (.058, .047, .040)                                                    # missä musta reuna vaihtuu karvan väriin, ja karvan väri

    def _silmat(self, q, n):
        """Silmät valokuvien mukaan (Wikimedia Commons, Rangifer tarandus heads; katsottu 29.12.2026): silmä täyttää koko pyöreän luomiaukon ja on melkein musta, yläosassa on himmeä pehmeäreunainen taivaan kajo ja reunassa aavistus ruskeaa,
        ympärillä paksu musta luomen reuna. Kirkas peilaus teki siitä lasikuulan (Niko), joten kajo on väriä, jonka kohtauksen oma valo valaisee. Sieraimet. Kiinni pään koordinaatistossa."""
        if not hasattr(self, "mm"):
            self.mm = []
            m, s, ul = uusi("Poron silma")
            b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.attr("vari", "Color"), "Roughness": .55, "Specular IOR Level": .06, "Coat Weight": .16, "Coat Roughness": .10})
            s.t.links.new(b.outputs[0], ul.inputs[0])
            self.mm.append(m)
            m, s, ul = uusi("Poron luomi")
            b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.attr("vari", "Color"), "Roughness": .70, "Specular IOR Level": .12})
            s.t.links.new(b.outputs[0], ul.inputs[0])
            self.mm.append(m)
        q["silmat"] = []

        def kpl(nimi, P, F, vari, m):
            ob = Q.verkko(nimi, P, F, m, silea=True)
            ob.data.color_attributes.new("vari", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([vari, np.ones(len(P))]).astype(np.float32).ravel())
            q["silmat"].append(ob)

        def rengas(P):
            a, b = P.shape[:2]
            i, j = (x.ravel() for x in np.meshgrid(np.arange(a - 1), np.arange(b), indexing="ij"))
            return P.reshape(-1, 3), np.stack([i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j], 1)
        fi = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        for k in (0, 1):
            w, e, y = self._silman_akselit(k)
            K, ker = self.iho[k]
            c0 = self.sk[k] + (float(ker[0]) - SILMA_R + SILMA_ULOS) * w                          # muna syvällä: vain sen kupu näkyy luomien välistä
            pal = lambda r_, th, f_: c0 + np.broadcast_to(r_, th.shape)[..., None] * (np.cos(th)[..., None] * w + np.sin(th)[..., None] * (np.cos(f_)[..., None] * e + np.sin(f_)[..., None] * y))
            th, ff = np.meshgrid(np.r_[1e-3, np.linspace(.02, self.MUNA, 72)], np.linspace(0, 2 * math.pi, 96, endpoint=False), indexing="ij")
            xn, yn = SILMA_R * np.sin(th) * np.cos(ff) / .0215, SILMA_R * np.sin(th) * np.sin(ff) / .0175
            r_ = np.hypot(xn, yn)
            puut = .26 + .08 * np.sin(4.1 * xn + 1.3 + k) + .03 * np.sin(11.7 * xn + 4.0 * k)            # taivaan kajon alareuna: puiden latvat
            kajo = (S_(yn, puut - .10, puut + .26) * (1 - S_(r_, .68, .95))).ravel()[:, None]
            reuna = (S_(r_, .60, .82) * (1 - S_(r_, .90, 1.02)) * (.35 + .65 * (1 - S_(yn, -.3, .5)))).ravel()[:, None]
            P, F = rengas(pal(SILMA_R, th, ff))
            kpl(f"silma{n}_{k}", P, F, np.array([.0055, .0040, .0033]) + kajo * np.array([.046, .053, .068]) + reuna * np.array([.026, .013, .006]), self.mm[0])
            # aukko: melkein pyöreä, etunurkka terävämpi; yläluomi varjostaa
            au = 1 / ((np.abs(np.cos(fi)) / .0215) ** 2 + (np.abs(np.sin(fi)) / np.where(np.sin(fi) > 0, .0182, .0162)) ** 2) ** .5 + .0036 * np.exp(-(np.arctan2(np.sin(fi), np.cos(fi)) / .20) ** 2)
            u = np.array([0, .04, .10, .20, .35, .55, .78, 1.0])[:, None]
            sa_ = au[None] + u * (np.where(np.sin(fi) > 0, *self.LUOMI[0])[None] - au[None])                          # etäisyys silmän keskeltä pinnan suunnassa
            ax, ay = sa_ * np.cos(fi), sa_ * np.sin(fi)
            muna = np.sqrt(np.maximum(SILMA_R ** 2 - sa_ ** 2, 0)) - SILMA_R + SILMA_ULOS + float(ker[0])           # munan pinta samassa korkeudessa
            iho = self._ihon_korkeus(k, ax, ay)
            sek_ = S_(u, 0, .55)
            ko = np.maximum(muna, iho - .004) * (1 - sek_) + iho * sek_
            ko += np.interp(u, [0, .04, .10, .20, .35, .55, 1.0], self.LUOMI[1])
            ko += .0030 * np.maximum(np.sin(fi), 0)[None] * np.exp(-((u - .14) / .14) ** 2)                        # yläluomi paksumpi: silmä jää kulmakaaren varjoon
            P, F = rengas(self.sk[k] + ax[..., None] * e + ay[..., None] * y + ko[..., None] * w)
            tum = S_(np.repeat(u, 48, 1).ravel(), *self.LUOMEN_VARI[0])[:, None]                                # luomen reuna on leveä, musta ja karvaton
            kpl(f"luomi{n}_{k}", P, F, np.array([.014, .010, .009]) * (1 - tum) + np.array(self.LUOMEN_VARI[1]) * q["savy"] * tum, self.mm[1])
            if "malli" in q:                                                                    # pääporon mallissa on omat sieraimet
                continue
            sg = 1 - 2 * k                                                                      # sierain: tumma pilkku turvan sivussa
            th, ff = np.meshgrid(np.linspace(1e-3, math.pi, 12), fi[::3], indexing="ij")
            S0 = np.stack([np.cos(th) * .006, np.sin(th) * np.cos(ff) * .013, np.sin(th) * np.sin(ff) * .0085], -1)
            nn = np.array([sg * .62, -.75, .10])
            nn /= np.linalg.norm(nn)
            T_ = self.lp[self.F[(self.F < self.n0).all(1)]]                                       # turvan pinta sierainten kohdalla: säde edestä sisään
            p0, E1, E2 = np.array([sg * .040, -.655, 1.302]) + nn * .2, T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]
            h = np.cross(-nn, E2)
            de = (E1 * h).sum(1) + 1e-15
            uu = ((p0 - T_[:, 0]) * h).sum(1) / de
            qq = np.cross(p0 - T_[:, 0], E1)
            vv, tt = (qq @ -nn) / de, (E2 * qq).sum(1) / de
            os_ = (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 0)
            pk = p0 - nn * (float(tt[os_].min()) + .0010 if os_.any() else .2)
            t1 = np.cross([0, 0, 1.0], nn)
            t1 /= np.linalg.norm(t1)
            S0 = S0 @ np.stack([nn, t1, np.cross(nn, t1)]) + pk
            a_, b_ = S0.shape[:2]
            P_, F_ = rengas(S0)
            kpl(f"sierain{n}_{k}", P_, F_, np.tile([.010, .008, .007], (len(P_), 1)), self.mm[1])
        if not hasattr(self, "silmavalo"):                                                       # elokuvaajan silmävalo: heijastuu vain kosteasta silmästä, muuten tumma silmä on kolo
            self.silmavalo = N.valo(bpy.context.scene, (0, 0, 0), (0, 0, 1), 26, .75, (.86, .93, 1.0), "Silmävalo")
            self.silmavalo.light_linking.receiver_collection = bpy.data.collections.new("Porojen silmät")
        for ob in q["silmat"]:
            if ob.name.startswith("silma"):
                self.silmavalo.light_linking.receiver_collection.objects.link(ob)
        self._silmat_paikoilleen(q, self.asento(q, 0))

    def _silmat_paikoilleen(self, q, v):
        from mathutils import Matrix
        R, x = self._sovita_paa(v, q["s"])
        M_ = np.eye(4)
        M_[:3, :3], M_[:3, 3] = R * q["s"], x
        for ob in q["silmat"]:
            ob.matrix_world = Matrix(M_.tolist())
        cam = bpy.context.scene.camera
        if cam and q is min((p for p in self.p if "silmat" in p), key=lambda p: math.hypot(p["X"][min(getattr(self, "i", 0), len(p["X"]) - 1)][0] - cam.location.x, p["X"][min(getattr(self, "i", 0), len(p["X"]) - 1)][1] - cam.location.y)):
            c = M_[:3, :3] @ self.sk.mean(0) + x                                                  # lähimmän poron silmien väli
            d = np.array(cam.location) - c
            d = d / np.linalg.norm(d) + [0, 0, .55] + .30 * (R @ [0, -1.0, 0])                      # kameran suunnasta, vähän ylempää ja turvan puolelta
            self.silmavalo.location = c + 2.6 * d / np.linalg.norm(d)
            N.kohti(self.silmavalo, c)
            self.silmavalo.visible_glossy = True

    def _karvat(self, q, v):
        f, b, e, l = q["kar"]
        P = (v[f] * b[..., None]).sum(1)
        n = np.zeros_like(v)
        fn = np.cross(v[self.F[:, 1]] - v[self.F[:, 0]], v[self.F[:, 2]] - v[self.F[:, 0]])
        for k in range(3):
            np.add.at(n, self.F[:, k], fn)
        n = (n[f] * b[..., None]).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        an = q["A"][min(getattr(self, "i", 0), len(q["A"]) - 1)]
        taka = np.array([-math.sin(an), math.cos(an), 0])                          # mallissa pää on -y:ssä: karva kallistuu +y:hyn, taaksepäin
        L_ = (.030 * l * q["pit"])[:, None] * q["s"]                                            # jaloissa ja naamassa lyhyt, kaulan alla pitkä parta
        pp = q["parta"][:, None]
        d = n * (.75 - .45 * pp) + taka * (.75 - .55 * pp) + np.array([0, 0, -.35]) - np.array([0, 0, .9]) * pp + e
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        X = np.stack([P - n * .004, P + (n * .45 + d * .55) * L_ * .33, P + (n * .25 + d * .8) * L_ * .68, P + d * L_ - np.array([0, 0, .15]) * L_], 1)
        cu = q["turkki"].data
        cu.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel())
        cu.update_tag()

    def paivita(self, t, i):
        self.i = i
        for q in self.p:
            v, m = self.asento(q, i), q.get("malli", self)
            m.i = i
            q["ob"].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            q["ob"].data.update()
            if "kar" in q:
                m._karvat(q, v)
                m._silmat_paikoilleen(q, v)


# ---------- tuisku ----------

class Tuisku:
    """Tuulen ajama lumi: hiutaleet ovat lyhyitä viiruja (matka sulkimen aikana), ja maan pinnassa juoksee matalia lumikäärmeitä. voima 0..1."""
    def __init__(self, o, maa, kam, tuuli=(9.0, 3.2, -.25), n=60000, voima=1.0, valo=.30, matala=0, siemen=3, maassa=2.6):
        self.o, self.maa, self.kam, self.w, self.voima = o, maa, kam, np.array(tuuli, float), voima if callable(voima) else (lambda t: voima)
        r = np.random.default_rng(siemen)
        self.r = r
        self.n, self.L = n, np.array([46.0, 64.0, 9.0])
        self.q = r.random((n, 3)) * [1, 1, 1]
        self.q[:, 2] = r.random(n) ** maassa                                                    # 2,6: suurin osa lentää lähellä maata; 1: sataa koko kuvaan
        self.f, self.koko, self.vv = r.uniform(0, 6.28, (n, 3)), .0019 * r.lognormal(0, .45, n), r.uniform(.65, 1.25, n)
        m, s, ul = uusi("Tuisku")
        u, w_ = s.attr("pit", "Fac"), s.attr("lev", "Fac")                                        # viiru häipyy päistään ja reunoiltaan
        a = s.m("MULTIPLY", s.attr("a", "Fac"), s.m("MULTIPLY", s.m("SUBTRACT", 1, s.m("MULTIPLY", u, u), raja=True), s.m("SUBTRACT", 1, s.m("MULTIPLY", w_, w_), raja=True)))
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": (.62, .72, .95), "Strength": valo}), 1: s.n("ShaderNodeBsdfTranslucent", {"Color": (.85, .88, .95)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        self.ob = Q.verkko("tuisku", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), m, dict(a=np.zeros(n * 4), pit=np.tile([-1.0, -1.0, 1.0, 1.0], n), lev=np.tile([-1.0, 1.0, 1.0, -1.0], n)))
        self.ob.visible_shadow = self.ob.visible_glossy = self.ob.visible_diffuse = False
        # lumikäärmeet: matalia nauhoja maan pinnalla, kuvio juoksee tuulen mukana
        m2, s, ul = uusi("Lumikaarme")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        su = self.w / np.linalg.norm(self.w)
        aj = s.arvo("aika", 0)
        u = s.v("DOT_PRODUCT", P, tuple(su))
        v = s.v("DOT_PRODUCT", P, (-su[1], su[0], 0))
        pp = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", s.m("SUBTRACT", u, s.m("MULTIPLY", aj, 8.5)), .10), "Y": s.m("MULTIPLY", v, .75), "Z": s.m("MULTIPLY", aj, .35)})
        k = s.ala(s.kohina(pp, 1.0, 6, .62), .46, .70)
        h = s.attr("h", "Fac")
        a = s.m("MULTIPLY", s.m("MULTIPLY", k, h), s.arvo("voima", .6))
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": (.55, .63, .85), "Strength": valo * .5}), 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.85, .88, .95)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        self.m2 = m2
        X, Y = np.meshgrid(np.linspace(-70, 70, 141), np.r_[np.linspace(-12, 40, 105), np.linspace(41, 260, 110)], indexing="ij")
        a_ = np.arange(X.size).reshape(X.shape)
        F = np.stack([a_[:-1, :-1], a_[1:, :-1], a_[1:, 1:], a_[:-1, 1:]], -1).reshape(-1, 4)
        for j, z in enumerate((.05, .15, .30, .52, .85) if matala else ()):                      # matalat lumikäärmeet vain kauas: läheltä ne piirtyisivät jalkoihin raitoina
            ob = Q.verkko(f"lumikaarme{j}", np.stack([X, Y, maa(X, Y) + z + .0012 * np.maximum(Y, 0)], -1).reshape(-1, 3), F, m2, dict(h=np.full(X.size, (.80, .62, .46, .30, .17)[j])), silea=True)
            ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        vo = float(self.voima(t))
        c = np.asarray(self.kam(t, i)[0], float)
        keski = np.array([c[0], c[1] + self.L[1] * .5 - 1.5, 0])
        v = self.w[None] * self.vv[:, None] + np.stack([1.4 * np.sin(t * 2.1 + self.f[:, 0]), 1.0 * np.sin(t * 1.7 + self.f[:, 1]), .9 * np.sin(t * 2.6 + self.f[:, 2])], 1)
        P = self.q * self.L + self.w[None] * self.vv[:, None] * (t - self.o.t0)
        P = (P - keski + self.L / 2) % self.L + keski - self.L / 2                              # laatikko kulkee kameran mukana
        P[:, 2] = self.maa._z(P[:, 0], P[:, 1]) - self.maa.z0 + (self.q[:, 2] * self.L[2] + .25 * np.sin(t * 1.3 + self.f[:, 1]) * self.q[:, 2]) % self.L[2] + .02
        d = v / 70.0
        k = np.cross(d, P - c)
        k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
        et = np.linalg.norm(P - c, axis=1)
        w = np.maximum(self.koko, et * .00030)[:, None] * k
        V = np.stack([P - d / 2 - w, P - d / 2 + w, P + d / 2 + w, P + d / 2 - w], 1).reshape(-1, 3)
        a = S_(et, 1.2, 4.0) * (self.f[:, 0] / 6.28 < vo) * np.clip(self.koko / (et * .00030), .10, 1) * .62
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.attributes["a"].data.foreach_set("value", np.repeat(a, 4).astype(np.float32))
        self.ob.data.update()
        self.m2.node_tree.nodes["aika"].outputs[0].default_value = t
        self.m2.node_tree.nodes["voima"].outputs[0].default_value = .85 * vo


class Poly:
    """Lumipöly: pehmeitä pilviä yhtenä verkkona, aina kameraan päin. hiuk: rivejä [t0, x, y, z, vx, vy, vz, koko, elo, peitto]."""
    def __init__(self, o, maa, kam, hiuk, vari=(.60, .68, .88), valo=.16, kasvu=3.2):
        self.o, self.kam, self.H, self.kasvu = o, kam, np.asarray(hiuk, float).reshape(-1, 10), kasvu
        n = len(self.H)
        m, s, ul = uusi("Poly")
        u, w = s.attr("pu", "Fac"), s.attr("pv", "Fac")
        r2 = s.m("ADD", s.m("MULTIPLY", u, u), s.m("MULTIPLY", w, w))
        k = s.kohina(s.n("ShaderNodeCombineXYZ", {"X": u, "Y": w, "Z": s.attr("ps", "Fac")}), 1.9, 6, .66)
        f = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(s.m("ADD", r2, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), 3.2)), .02, 1.05)), s.m("SUBTRACT", 1, s.ala(r2, .45, 1.0)))
        z = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Position")}, "Z")
        f = s.m("MULTIPLY", f, s.ala(s.m("SUBTRACT", z, s.attr("pg", "Fac")), -.02, .42))                     # häipyy maahan pehmeästi: pilven alareuna ei leikkaudu viivaksi
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": vari, "Strength": valo}), 1: s.n("ShaderNodeBsdfTranslucent", {"Color": (.80, .84, .92)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", f, s.attr("pa", "Fac")), 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        r = np.random.default_rng(3)
        self.kul = r.uniform(0, 6.28, n)
        self.ob = Q.verkko("poly", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), m, dict(pu=np.tile([-1.0, 1, 1, -1], n), pv=np.tile([-1.0, -1, 1, 1], n), ps=np.repeat(r.uniform(0, 90, n), 4), pa=np.zeros(n * 4), pg=np.repeat(np.asarray(maa(self.H[:, 1], self.H[:, 2]), float), 4)))
        self.ob.visible_shadow = self.ob.visible_glossy = self.ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        H = self.H
        a = t - H[:, 0]
        el = np.clip(a / H[:, 8], 0, 1)
        c, k = (np.asarray(x, float) for x in self.kam(t, i)[:2])
        f = (k - c) / np.linalg.norm(k - c)
        oik = np.cross(f, [0, 0, 1.0])
        oik /= np.linalg.norm(oik)
        yl = np.cross(oik, f)
        P = H[:, 1:4] + H[:, 4:7] * ((1 - np.exp(-2.6 * np.maximum(a, 0))) / 2.6)[:, None] - np.array([0, 0, .10]) * np.maximum(a, 0)[:, None] ** 2
        ko = H[:, 7] * (1 + self.kasvu * np.sqrt(np.maximum(a, 0) / H[:, 8]))
        ko = np.where((a < 0) | (el >= 1), 0, ko)[:, None]
        cu, su = np.cos(self.kul)[:, None], np.sin(self.kul)[:, None]
        X, Y = (oik * cu + yl * su) * ko, (yl * cu - oik * su) * ko
        V = np.stack([P - X - Y, P + X - Y, P + X + Y, P - X + Y], 1).reshape(-1, 3)
        al = H[:, 9] * np.clip(a / .06, 0, 1) * (1 - el) ** 1.4 * (a >= 0) * S_(np.linalg.norm(P - c, axis=1), .5, 1.8)
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.attributes["pa"].data.foreach_set("value", np.repeat(al, 4).astype(np.float32))
        self.ob.data.update()


def puuskat(hetket, n=26, koko=.35, vauhti=3.4, elo=2.0, peitto=.5, siemen=2, ylos=1.0, poispain=None):
    """Iskun lumipilvi: [(t, x, y, z, voima)] -> Poly-rivit. Kaikki alkavat täsmälleen iskulla. poispain(t) -> kulma, jonka puolelle (pois kamerasta) pilvi painottuu: hän näkyy pilven edessä."""
    r, out = np.random.default_rng(siemen), []
    for t, x, y, z, w in hetket:
        for _ in range(int(n * (.5 + .5 * w))):
            a, u = r.uniform(0, 6.28) if poispain is None else poispain(t) + r.normal(0, .95), r.random()
            v = vauhti * w * r.uniform(.35, 1.1)
            out.append((t + r.uniform(0, .05), x + .15 * math.cos(a), y + .15 * math.sin(a), z + .08, v * math.cos(a) * (1 - .55 * u), v * math.sin(a) * (1 - .55 * u), v * (.25 + 1.1 * u) * ylos, koko * r.uniform(.5, 1.2) * (.6 + .4 * w), elo * r.uniform(.6, 1.2), peitto * r.uniform(.6, 1.1)))
    return out


# ---------- otokset ----------

def tokan_paikat(n=46, siemen=8):
    r = np.random.default_rng(siemen)
    out = [(2.3, 9.5, .55, 262, 1.0), (-3.6, 13.5, -.75, 120, .93), (5.6, 15.0, 1.9, 60, 1.05), (-.6, 19.5, .25, 205, .9)]
    while len(out) < n:
        y = 17 + 75 * r.random() ** 1.3
        x = r.normal(0, .42) * (y * .75 + 6)
        if all(math.hypot(x - q[0], y - q[1]) > 2.3 for q in out):
            out.append((x, y, r.choice([1.45, -1.6, .3, 2.4]) + r.normal(0, .45), r.uniform(0, 349), r.uniform(.78, 1.08)))
    return out


def nayttamo(o, tasainen=(), koitto=((1.0, .43, .18), 1.55), teho=2.6, tahdet=.4, sade=1.7, suunta=-26, korkeus=9, vari=(1.0, .60, .40), valotus=.35, **k):
    """Taivas, matala kajo Saanan takaa ja maasto. Palauttaa (maa, materiaali)."""
    o.valotus = valotus
    J.taivas(koitto=koitto, teho=teho, tahdet=tahdet)
    a = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, vari, "Kajo")
    a.data.type, a.data.angle, a.data.energy = "SUN", math.radians(20), sade
    a.rotation_euler = (math.radians(-90 + korkeus), 0, math.radians(suunta))
    maa = Maa(tasainen)
    return maa, maasto(o, maa, **k)


def maahan(e, maa, sile=6, vara=.02):
    """Koko keho maaston korkeudelle; hanki pettää aina muutaman sentin."""
    e.L[:, 1] += M.gauss(np.asarray(maa(e.L[:, 0], -e.L[:, 2]), float), sile) - vara
    return e


def kay(o, h, maa, askeleet, suunta, paikka, liike="104_02", askelia=4, kumara=.10, **k):
    """Kävely tai juoksu: kanta osuu maahan annetuilla hetkillä. paikka = missä hän on otoksen alussa."""
    b = [q for q in askeleet if o.t0 - 3 < q < o.t1 + 3]
    return maahan(M.Kavely(h.luut, liike, b, o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), kumara=kumara, siemen=3, askelia=askelia, **k), maa)


def puolet(jako=2):
    """Askelten hetket: jako 1 = tahti, 2 = puolinuotti, 4 = neljäsosa."""
    return [tahti(1 + k / jako) for k in range(0, 375 * jako)]


def valot(o, h, takaa=420, edesta=60, muut=()):
    """Lämmin reunavalo Saanan puolelta ja viileä täyte kameran puolelta, kulkevat hänen mukanaan ja osuvat vain häneen."""
    a = DE.seuraa(o, h, (3.8, 5.5, 3.6), (0, 0, 1.0), takaa, 2.2, (1.0, .62, .38), "Reunavalo")
    b = DE.seuraa(o, h, (-3.0, -4.5, 3.2), (0, 0, 1.1), edesta * 3, 3.0, (.52, .70, 1.0), "Taivasvalo")
    AL.vain(o, (a, b), [*h.osat, *muut])
    DE._ei_heijastu(o)


def turkit(to):
    return [q["ob"] for q in to.p] + [q["turkki"] for q in to.p if "turkki" in q]


def tokan_valo(o, to, paikka=(-7, -7, 6), kohde=(0, 14, .6), teho=900):
    v = N.valo(o.s, paikka, kohde, teho, 5, (.50, .68, 1.0), "Tokanvalo")
    AL.vain(o, (v,), turkit(to))


def renkaat(o, m, hetket, P, alku=.5, vauhti=9.0, voima=3.2, vaim=2.6, kartta=.75):
    """Torven renkaat: jokaisesta sävelestä yksi, hänestä ulospäin."""
    def paiv(t, i):
        n = [q for q in hetket if q <= t + .5 / N.FPS][-4:]
        for j in range(4):
            q = max(t - n[j], 0) if j < len(n) else -1
            DE._saada(m, f"rengas{j + 1}", alku + vauhti * max(q, 0) ** .92)
            DE._saada(m, f"valo{j + 1}", 0 if q < 0 else voima * math.exp(-q / vaim))
        p = P[min(i, len(P) - 1)]
        DE._saada(m, "rx", p[0])
        DE._saada(m, "ry", p[1])
        DE._saada(m, "kartta", kartta(t) if callable(kartta) else kartta)
    o.joka(paiv)


def lumipala():
    m = N.aine("Hanki", (.86, .90, .96), .8)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.60, .68, .88, 1), .05        # valo kulkee lumen läpi: palat eivät mustu vastavalossa
    return m


def isot(a, b, raja=.55):
    return [(t, w) for t, w in ISOT if a - .02 <= t < b and w >= raja]


TORVI = ["torvi", "torvi_toisto", "torvi_painuu", "torvi_nousu", "torvi_huippu", "torvi_haipuu"]


def pyoralla(o, maa, p0, suunta, iskut, tarkkuus=1, kumara=.55, seisoo=0.0, ilme=None, mutka=0.0, kangas=True, huuru=True, rata=None):
    """Pyöräily tunturissa: rata suuntaan suunta (Blenderin kulma: 0 = +x, pi/2 = +y), korkeus maastosta. Kampi osuu iskuihin."""
    h = H.Ihminen("aikuinen", tarkkuus, asu="pyora", nimi="Kullervo")
    th, v = AL.poljenta(o, 0, iskut)
    s_ = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(o.t))])
    q = np.arange(-6, s_.max() + 8, .05)
    an = suunta + mutka * np.sin(q / 17.0) if rata is None else rata(q)                    # rata(matka) -> suunta: vapaa kaari
    r = np.stack([np.cumsum(np.cos(an)) * .05, np.cumsum(np.sin(an)) * .05], 1)
    r += np.asarray(p0, float) - np.array([np.interp(0, q, r[:, 0]), np.interp(0, q, r[:, 1])])
    z = M.gauss(np.asarray(maa(r[:, 0], r[:, 1]), float), 8)
    f = lambda x, a: np.interp(x, q, a)
    za, zb = f(s_ - .47, z), f(s_ + .64, z)
    dx, dy = f(s_ + .64, r[:, 0]) - f(s_ - .47, r[:, 0]), f(s_ + .64, r[:, 1]) - f(s_ - .47, r[:, 1])
    su, no = np.unwrap(np.arctan2(dx, -dy)), np.arctan2(zb - za, 1.11)
    ka = f(s_, np.gradient(an, q))
    X = np.stack([f(s_, r[:, 0]), za + (zb - za) * .47 / 1.11, -f(s_, r[:, 1])], 1)
    huoj = .010 * np.sin(th) + .008 * np.sin(o.t * 1.7 + 1)
    m = A.Mitat(h.luut, h.pohja)
    e = A.Ajo(h.luut, o.t, th, s_, X, su, kallistus=-np.arctan(v * v * ka / 9.81) - .55 * huoj + seisoo * .075 * np.sin(th), nousu=no, ohjaus=np.arctan(1.11 * ka) + huoj, seisoo=seisoo, kumara=kumara, mitat=m, siemen=1)
    p = PY.Pyora(e.m)
    p.esita(o, e, o.ruudut)
    DE.nayttele(o, h, e, .3, kangas, 34)
    if ilme:
        h.ilmeile(o.ruudut, o.t, ilme)
    if huuru:
        HU.Huuru(o, h, vali=1.36, voima=1.25)
    return h, e, p


def irti(o, maa, kam, vara=.35):
    """Kamera ei uppoa hankeen."""
    R = [kam(t, i) for i, t in enumerate(o.t)]
    P = np.array([r[0] for r in R], float)
    z = np.asarray(maa(P[:, 0], P[:, 1]), float)
    n = np.maximum(0, z + vara - P[:, 2])
    n = M.gauss(np.array([n[max(0, i - 9):i + 10].max() for i in range(len(n))]), 5) if len(n) > 12 else n
    return lambda t, i: (P[min(i, len(P) - 1)] + np.array([0, 0, n[min(i, len(P) - 1)]]), R[min(i, len(P) - 1)][1], R[min(i, len(P) - 1)][2])


def t01(o):
    """Kartta vie pohjoiseen. Huippu laskee: maailma on taas korkeuskäyriä, ja niiden yli lennetään Lappiin; hänen lamppunsa on ainoa liikkuva piste. Sillan alussa rengas lähtee hänestä, ja tunturi muuttuu oikeaksi."""
    ts = T("silta")
    maa, m = nayttamo(o, [(0, 0, 30)], tahdet=.2, x0=-26, x1=26, y0=-34, y1=30, tark=.14, kauko=(-9000, 9001, -9000, 11001, 25))
    w = o.s.world
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    teho, au = bg.inputs[1].default_value, bpy.data.objects["Kajo"].data
    DG.digitoi(m, "maa", pohja=2.0)
    b = [q for q in puolet() if o.t0 - 2 < q < o.t1 + 2]
    v0 = 5.0
    h, e, p = pyoralla(o, maa, (0, -1.0 - v0 * (ts - o.t0)), math.pi / 2, b, kangas=False, huuru=False)
    X = e.X @ N.C.T
    la = N.valo(o.s, (0, 0, 1), (0, 0, 0), 0, .25, (1.0, .80, .45), "Lyhty")
    la.data.type = "POINT"
    valaisimet = [DE.seuraa(o, h, (3.8, 5.5, 3.6), (0, 0, 1.0), 320, 2.2, (1.0, .62, .38), "Reunavalo"), DE.seuraa(o, h, (-3, -4.5, 3.2), (0, 0, 1.1), 170, 3.0, (.52, .70, 1.0), "Taivasvalo")]
    te = [q.data.energy for q in valaisimet]
    ren = [ts, ts + .2, tahti(53.5), tahti(54), tahti(54.5), tahti(55)], np.log([6, 26, 90, 420, 1700, 9500])

    def paiv(t, i):
        R = 0 if t < ts - .5 / N.FPS else math.exp(float(M.pchip(*ren, np.array([min(max(t, ts), ren[0][-1])]))[0]))
        x = S_(t, ts, ts + 1.9)
        bg.inputs[1].default_value, au.energy = teho * x, 1.7 * x
        lyo = max([w_ * math.exp(-max(0, t - a_) / .35) for a_, w_ in isot(o.t0 - 1, o.t1, .4) + [(T("silta_patarumpu"), .9)] if t - a_ > -.5 / N.FPS] or [0])
        DG.saada(("Tunturi",), rintama=R, aika=t * 4, kaynti=1.12, reunahehku=(.5 + 1.4 * math.exp(-max(0, t - ts) / .5)) * (1 - S_(t, ts + 1.6, ts + 2.4)))
        o.valotus_nyt = .35 + .5 * lyo * (1 - x)
        o.s.view_settings.exposure = o.valotus_nyt
        for q, e_ in zip(valaisimet, te):
            q.data.energy = e_ * x
        k = min(i, len(X) - 1)
        la.location = (X[k, 0], X[k, 1] + 1.0, X[k, 2] + .9)
        la.data.energy = 60 * (1 - x) + 12
    o.joka(paiv)
    y0 = np.array([0, .30, .55, .72, .84, .93, 1.0])
    d = np.log([6200, 3900, 1500, 420, 90, 17, 11.0])
    z = np.array([1500, 1050, 460, 130, 26, 4.2, 2.5])
    sx = np.array([-900, -420, -90, 10, 9, 5.0, 4.0])

    def kam(t, i):
        u = np.array([np.clip((t - o.t0) / (T("silta") + .9 - o.t0), 0, 1)])
        x = X[min(i, len(X) - 1)]
        a_ = S_(t, ts - 1.5, ts + 1.5)
        g = lambda y: float(M.pchip(y0, y, u)[0])
        return np.array([x[0] + g(sx), x[1] - math.exp(g(d)), max(x[2] + g(z), 1.0)]), np.array([x[0] * a_, x[1] + 700 * (1 - a_) + 9 * a_, x[2] + 1.0 + 60 * (1 - a_)]), 27 + 6 * a_
    DE._ei_heijastu(o)
    o.kamera(irti(o, maa, kam), None, keinu=.2)


def t02(o):
    """Sillan laskeva kuvio: kevyt vauhti tunturin poikki, Saana takana. Tuuli nostaa ensimmäiset lumikäärmeet."""
    b = [q for q in puolet() if o.t0 - 2 < q < o.t1 + 2]
    maa, m = nayttamo(o, x0=-14, x1=60, y0=-10, y1=22, tark=.12)
    h, e, p = pyoralla(o, maa, (-3, 0), .12, b, ilme=lambda t: {"ilo": .35 * (1 - S_(t, o.t0, o.t1)), "vakava": .4 * S_(t, o.t0 + 1, o.t1)}, mutka=.06)
    AL.valaise(o, h, p, teho=1.1)
    k = AL._kehys(o, e, .8)
    DE._saada(m, "kartta", .55)

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [2.6 - 4.8 * a, -5.4 + .5 * a, 1.15 + .25 * a]), k(i, [.8 - 1.2 * a, 3.5, 1.35]), 32
    kam = irti(o, maa, kam)
    Tuisku(o, maa, kam, voima=lambda t: .25 + .5 * S_(t, o.t0, o.t1))
    o.kamera(kam, None, keinu=1.0)


def t03(o):
    """Sillan nousu: matalat jouset, vastatuuli. Hän nousee polkimille ja katoaa tuiskuun."""
    b = [q for q in puolet() if o.t0 - 2 < q < o.t1 + 2]
    maa, m = nayttamo(o, koitto=((1.0, .40, .16), 1.1), sade=1.2, x0=-12, x1=12, y0=-46, y1=14, tark=.12)
    h, e, p = pyoralla(o, maa, (0, 0), -math.pi / 2, b, tarkkuus=2, kumara=.95, seisoo=.8 * S_(o.t, T("silta_aksentti") - .1, T("silta_aksentti") + .5), ilme=lambda t: {"vakava": .5, "viha": .55 * S_(t, T("silta_aksentti") - .1, o.t1)}, mutka=.04)
    AL.valaise(o, h, p, teho=1.3)
    ed = DE.seuraa(o, h, (.8, -3.6, 2.4), (0, 0, 1.4), 40, 1.8, (.62, .78, 1.0))
    AL.vain(o, (ed,), [*h.osat, *p.osat])
    k = AL._kehys(o, e, .7)

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1)
        return k(i, [4.4 + 2.4 * a, -1.0 + .5 * a, 1.05 + .15 * a]), k(i, [0, .1, 1.20 + .05 * a]), 48
    kam = irti(o, maa, kam)
    vo = lambda t: .55 + .30 * S_(t, T("silta_aksentti") - .05, T("silta_aksentti") + .3) + .15 * S_(t, T("silta_tyonto"), o.t1)
    Tuisku(o, maa, kam, tuuli=(5.0, 11.0, -.4), voima=vo, n=90000, valo=.34)
    r, H_ = np.random.default_rng(6), []
    P = e.X @ N.C.T
    for t0 in np.arange(T("silta_aksentti") - .4, o.t1, .035):                            # tuuli nostaa hangen hänen ja kameran väliin; työnnöllä kaikki peittyy
        w = float(np.interp(t0, [T("silta_aksentti") - .4, T("silta_tyonto"), o.t1 - .5], [.25, .7, 2.6]))
        j = min(int((t0 - o.t0) * N.FPS), len(P) - 1)
        for _ in range(1 + int(w * 1.4)):
            H_.append((t0, P[j, 0] + r.uniform(-4, 1.5), P[j, 1] - r.uniform(-1.5, 6.0), P[j, 2] + r.uniform(.1, 1.2), 3.6, 1.5, .5, r.uniform(.4, .9), 1.7, .16 * w))
    Poly(o, maa, kam, H_)
    o.kamera(kam, 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.4)


def t04(o):
    """Pysähdys: tuuli lakkaa kerralla. Viimeiset hiutaleet leijuvat, ja hän näkee ne."""
    maa, m = nayttamo(o, [(0, 0, 8)])
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 2.6)], o.t, suunta=math.pi - .9, paikka=(0, 0), rauha=.8), maa)
    P = e.P()
    n1 = S_(o.t, o.t0 + .7, o.t0 + 2.2)[:, None]
    ka = P["head"] + np.array([2.6, -.8, -1.2]) * (1 - n1) + np.array([.5, .05, -6.0]) * n1                  # maasta ylös tokkaa kohti
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .35 * (1 - S_(t, o.t0, o.t0 + 1.2)), "vakava": .3, "hellyys": .7 * S_(t, o.t0 + 1.6, o.t0 + 3.2)})
    HU.Huuru(o, h, vali=2.2, voima=1.6)
    p = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(p + [1.6, 2.4, .8]), tuple(p), 70, .9, (1.0, .62, .36)), N.valo(o.s, tuple(p + [1.4, -1.8, .7]), tuple(p), 26, 1.8, (.55, .74, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        q = k[min(i, len(k) - 1)]
        return q + np.array([1.55 - .30 * a, -.55 + .30 * a, .03]), q + np.array([.02, .10, .03]), 55
    Tuisku(o, maa, kam, voima=lambda t: .06 + .74 * (1 - S_(t, o.t0 - .1, o.t0 + .7)), tuuli=(1.1, .5, -.5), matala=0)
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.05, -.03, .03]), keinu=.3)


def t05(o):
    """Torven laulu: hän kävelee tokkaa kohti. Joka torven sävelestä leviää kultainen rengas lumeen."""
    maa, m = nayttamo(o, [(-1.0, 0.0, 7.0), (-1.0, 5.0, 6.0)])
    to = Tokka(o, maa, tokan_paikat())
    o.joka(to.paivita)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = kay(o, h, maa, puolet(), math.pi, (-1.0, 1.2))
    DE.nayttele(o, h, e, .25)
    HU.Huuru(o, h, voima=1.4)
    valot(o, h)
    tokan_valo(o, to)
    P = o.sile(h.P["root"], .8)
    renkaat(o, m, [T(x) for x in TORVI], P)

    def kam(t, i):
        a = S_(t, o.t0 - 1, o.t1 + 1)
        p = P[min(i, len(P) - 1)]
        return np.array([p[0] + 1.35 + .5 * a, p[1] - 4.9 - .6 * a, 1.05 + .35 * a]), np.array([p[0] + .75, p[1] + 20, 2.55]), 30
    Tuisku(o, maa, kam, voima=.45)
    o.kamera(kam, None, keinu=.7)


def t06(o):
    """Torvi kurottaa ylemmäs: tokan puolelta. Hän tulee porojen välistä, päät kääntyvät, valo osuu kasvoihin."""
    maa, m = nayttamo(o, [(0, 2, 12)], koitto=((1.0, .43, .18), 1.55), suunta=-14, y0=-30, y1=20)
    pa = [(1.75, 5.3, -.42, 268, 1.0), (-1.95, 4.6, .60, 236, 1.03), (3.0, .4, -1.1, 95, .95), (-3.4, -.6, 1.2, 170, .9), (-7.5, -1.5, 1.2, 20, 1.0), (7.2, -2.0, -1.0, 210, 1.0), (10, 5, 2.0, 130, .92), (-11, 7, -.6, 300, 1.0)]
    to = Tokka(o, maa, pa, kamera=(0, 11), turkki=5, karvaa=30000)
    o.joka(to.paivita)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = kay(o, h, maa, puolet(), math.pi, (.1, -5.2), kumara=.06)
    ka = np.tile([.9, 1.35, -8.5], (e.n, 1))
    e.katso(ka, .5)
    e.katse(ka, 1.0)
    P0 = e.P()
    n1 = S_(o.t, T("torvi_huippu") - .3, T("torvi_huippu") + 1.8)
    e.kasi("R", P0["upperarm01.R"] + np.array([.10, -.16, -.46]), .85 * n1, kyynar=np.array([.5, -.8, .1]), kammen=((0, .10, -1.0), (0, -1.0, -.1)))
    DE.nayttele(o, h, e, lambda t: .25 * (1 - S_(t, T("torvi_huippu"), T("torvi_huippu") + 1)))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .75, "suru": .25})
    HU.Huuru(o, h, voima=1.4)
    a = DE.seuraa(o, h, (2.2, 5.0, 2.6), (0, 0, 1.3), 260, 2.0, (1.0, .66, .42), "Kasvovalo")
    b = DE.seuraa(o, h, (-3.0, -3.5, 3.4), (0, 0, 1.2), 200, 2.0, (.50, .68, 1.0), "Taustavalo")
    AL.vain(o, (a, b), h.osat)
    tokan_valo(o, to, (5, 13, 5), (0, 4, .8), 700)
    DE._ei_heijastu(o)
    P = o.sile(h.P["root"], .8)
    renkaat(o, m, [T(x) for x in TORVI], P, kartta=.4)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([.45 - .5 * a, 10.6 - 1.2 * a, 1.42 + .05 * a]), np.array([-.05, 0, .92 + .16 * a]), 42 + 8 * a
    Tuisku(o, maa, lambda t, i: (np.array([0, -20, 1.2]), 0), voima=.22, valo=.18)
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.6)


PORO_X = 1.82                                                                         # turpa 1,09 m kohdassa, käden kärki enintään noin 0,80


def _kohtaaminen(o, maa, x_h, tarkkuus=2):
    """Yksi poro vastapäätä: turpa pysyy aina kaukana hänen kädestään."""
    pa = [(PORO_X, 0, -math.pi / 2, 268, 1.02), (7.5, 9, 2.0, 60, .95), (4.2, 14, .5, 205, 1.0), (11, 13, -1.2, 120, .9), (-5, 17, 1.4, 20, 1.0), (.5, 22, 1.9, 90, .95), (-9, 24, -1.6, 240, 1.0), (15, 22, 1.5, 10, 1.0), (8, 30, -1.5, 300, .9)]
    to = Tokka(o, maa, pa, kamera=(1.0, -5.0), turkki=3, karvaa=60000)
    o.joka(to.paivita)
    return to


def t07(o):
    """Torven neljä painoa: neljä askelta, yksi tahdissa. Poro odottaa."""
    maa, m = nayttamo(o, [(0, 0, 12)])
    to = _kohtaaminen(o, maa, 0)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = kay(o, h, maa, puolet(1), math.pi / 2, (-2.75, 0), kumara=.14)
    ka = np.tile([1.1, 1.35, 0], (e.n, 1))
    e.katso(ka, .4)
    P0 = e.P()
    e.kasi("R", P0["upperarm01.R"] + np.array([.42, -.18, .02]), .9, kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .05, 0), (0, -1.0, .1)))
    DE.nayttele(o, h, e, .15)
    HU.Huuru(o, h, voima=1.2)
    valot(o, h, 330, 40)
    tokan_valo(o, to, (4, -5, 3.5), (2, 0, .8), 260)
    P = o.sile(h.P["root"], .6)
    renkaat(o, m, [tahti(k) for k in (82, 83, 84, 85)], P, vauhti=5.0, voima=3.6, vaim=1.3)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([-.35 + .25 * a, -5.4 + .8 * a, .55 + .30 * a]), np.array([-.10 + .20 * a, 0, .98 + .10 * a]), 36
    Tuisku(o, maa, kam, voima=.16, tuuli=(2.0, .6, -.35))
    o.kamera(kam, 5.6, lambda t, i: np.array([0, 0, 1.0]), keinu=.4)


def t08(o):
    """Toinen pysähdys: käsi melkein turvan edessä, kahden hengityksen huuru."""
    maa, m = nayttamo(o, [(0, 0, 12)])
    to = _kohtaaminen(o, maa, 0)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, 1.4), (o.t1, 2.8)], o.t, suunta=math.pi / 2, paikka=(.02, 0), rauha=.9), maa)
    ka = np.tile([1.25, 1.40, 0], (e.n, 1))
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    P0 = e.P()
    n1 = S_(o.t, o.t0 - .5, o.t1 - .3)
    e.kasi("R", P0["upperarm01.R"] + np.array([.42, -.14, .04]) + np.array([.09, .05, 0]) * n1[:, None], .95, kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .12, 0), (0, -1.0, .15)))
    DE.nayttele(o, h, e, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8, "ilo": .35 * S_(t, o.t0 + 1.5, o.t1 - .5)})
    HU.Huuru(o, h, vali=2.3, voima=1.4)
    pv = [(t0 + .05 * j, 1.06, -.02, 1.15, .9, 0, .12, .05, 1.5, .30) for t0 in np.arange(o.t0 + .5, o.t1, 2.1) for j in range(9)]             # poron hengitys sieraimista
    p = h.P["head"].mean(0)
    v = (N.valo(o.s, (2.0, 3.2, 2.6), (.4, 0, 1.4), 150, 1.2, (1.0, .62, .36)), N.valo(o.s, (.6, -3.4, 2.4), (.5, 0, 1.4), 60, 2.2, (.55, .74, 1.0)))
    AL.vain(o, v, [*h.osat, *turkit(to)])
    DE._ei_heijastu(o)
    DE._saada(m, "kartta", .75)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([.60, -2.95 + .55 * a, 1.40]), np.array([.62 - .02 * a, 0, 1.40]), 46
    Tuisku(o, maa, kam, voima=.05, tuuli=(.8, .3, -.4))
    Poly(o, maa, lambda t, i: kam(t, i), [(a, b, c, d, -x, y, z, k, l, q) for a, b, c, d, x, y, z, k, l, q in pv], valo=.20)
    o.kamera(kam, 2.8, lambda t, i: np.array([.4, 0, 1.4]), keinu=.3)


def t09(o):
    """ISKU: hän ei malta, vaan astuu. Hanki repeää laukauksena, ja koko tokka syöksyy pakoon viulujen mukana."""
    t = T("isku_h") + .02
    maa, m = nayttamo(o, [(0, 0, 9)])
    h, e = DE._polkaisu(o, t, suunta=math.pi + .15)
    maahan(e, maa)
    DE.nayttele(o, h, e, .7)
    pa = [(1.5, 3.4, .5, 268, 1.02), (-2.2, 5.6, -.9, 120, .95)] + tokan_paikat(44)[1:]
    to = Tokka(o, maa, pa, pako=(t, np.array([0.0, 0.0]), 10.5), kamera=(0, -6), turkki=4)
    o.joka(to.paivita)
    r = np.random.default_rng(8)
    aalto = []
    for R_ in np.arange(1.0, 34.0, .55):                                                         # hanki painuu renkaana hänestä ulospäin: lumi pöllähtää, kun aalto kulkee ohi
        for _ in range(int(5 + R_ * .9)):
            an = r.uniform(0, 6.28)
            x, y = R_ * math.sin(an), R_ * math.cos(an)
            aalto.append((t + R_ / 34.0 + r.uniform(0, .03), x, y, float(maa(x, y)) + .04, 1.6 * math.sin(an), 1.6 * math.cos(an), r.uniform(.5, 1.3), r.uniform(.07, .15), r.uniform(.6, 1.1), .34 * math.exp(-R_ / 26)))
    lo = Q.Lohkareet("lumilohkareet", lumipala(), 4)
    lo.isku(t, (0, 0, .03), (0, 0, 1), 420, 3.6, .018, .95, ala=.35)
    lo.isku(t, (0, 0, .03), (0, 0, 1), 900, 4.6, .012, .95, ala=.4)
    lo.valmis()
    o.joka(lambda q, i: lo.paivita(q))
    valot(o, h, 420, 60)
    tokan_valo(o, to)
    DE._saada(m, "kartta", .75)
    f = lambda q: .05 * math.exp(-max(q - t, 0) * 5) * math.sin((q - t) * 46) * (q >= t)

    def kam(q, i):
        a = S_(q, t, o.t1 + .4)
        return np.array([-1.4 + .5 * a, -5.2 - 2.4 * a, .75 + 1.9 * a + f(q)]), np.array([.4, 9, 1.25 + .5 * a + f(q) * .5]), 27
    Poly(o, maa, kam, puuskat([(t, 0, 0, 0, 1.0)], n=46, vauhti=6.0, koko=.26, peitto=.40, elo=1.3, ylos=.62) + aalto + to.polyt(o))
    Tuisku(o, maa, kam, voima=lambda q: .15 + .5 * S_(q, t, t + .6))
    o.kamera(kam, None, keinu=.6)


class Jaljet:
    """Kavionjäljet pakoradoilla: matalia varjoja lumessa."""
    def __init__(self, maa, radat, n=70, siemen=4):
        r, V, F = np.random.default_rng(siemen), [], []
        a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        for (x, y, an) in radat:
            h, s = np.array([math.sin(an), -math.cos(an)]), np.array([math.cos(an), math.sin(an)])
            for k in range(n):
                p = np.array([x, y]) + h * (.62 * k + r.uniform(-.12, .12)) + s * ((.13 if k % 2 else -.13) + r.normal(0, .05) + .5 * math.sin(k * .09 + an))
                q = p[None] + np.cos(a)[:, None] * h * .10 + np.sin(a)[:, None] * s * .065
                F.append(np.arange(8) + len(V) * 8)
                V.append(np.column_stack([q, np.asarray(maa(q[:, 0], q[:, 1]), float) + .012]))
        m = N.aine("Jalki", (.16, .20, .34), .9)
        self.ob = Q.verkko("jaljet", np.concatenate(V), [tuple(int(i) for i in f) for f in F], m)
        self.ob.visible_shadow = False


def t10(o):
    """Torven aihe korkealla, outo tyyneys: tyhjä tunturi ja jäljet. Hän katsoo kättään, ja kamera jättää hänet yksin."""
    maa, m = nayttamo(o, [(0, 0, 9)], x0=-30, x1=30, y0=-22, y1=50, tark=.12)
    pa = tokan_paikat(44)
    r = np.random.default_rng(9)
    Jaljet(maa, [(x, y, math.pi + r.normal(0, .30) - .02 * x) for x, y, *_ in pa] + [(1.5, 3.4, math.pi - .2)])
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, .8), (o.t1, 4.6)], o.t, suunta=math.pi - .35, paikka=(0, 0), rauha=.5), maa)
    P = e.P()
    R = M.Ry(np.array(math.pi - .35))
    n1 = S_(o.t, o.t0 + .8, o.t0 + 2.4)
    e.kasi("R", P["spine01"] + R @ np.array([-.16, -.20, .36]), n1, kyynar=R @ np.array([-.55, -.8, -.2]), kammen=(R @ np.array([.25, .30, .85]), R @ np.array([0, .85, -.45])))
    P = e.P()
    ka = P["wrist.R"] + R @ np.array([0, .02, .08])
    yl = P["head"] + np.array([-.5, .1, -8.0])
    n2 = (S_(o.t, o.t0 + 1.0, o.t0 + 2.4) * (1 - S_(o.t, T("kaiku_ylempana"), T("kaiku_ylempana") + 1.6)))[:, None]
    e.katso(ka * n2 + yl * (1 - n2), .75)
    e.katse(ka * n2 + yl * (1 - n2), 1.0)
    DE.nayttele(o, h, e, .2)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hapea": .8, "suru": .5})
    HU.Huuru(o, h, voima=1.3)
    valot(o, h)
    DE._saada(m, "kartta", .75)

    def kam(t, i):
        a = S_(t, o.t0 + 1.2, o.t1 + .8)
        d = 3.1 * math.exp(2.25 * a)
        k = 2.55 - 2.35 * S_(t, o.t0, o.t1)
        return np.array([d * math.sin(k), -d * math.cos(k), 1.5 + .34 * d * a]), np.array([0, 6 * a, 1.2 - .2 * a]), 34 - 5 * a
    kam = irti(o, maa, kam)
    Tuisku(o, maa, kam, voima=lambda t: .30 * (1 - S_(t, o.t0, o.t0 + 2.5)) + .08, tuuli=(3.0, 1.2, -.3))
    o.kamera(kam, None, keinu=.4)


def t11(o):
    """Toinen sysäys: viha itseä kohtaan. Jokaisella iskulla hän polkaisee, ja lumi nousee seinänä; viidellä viimeisellä se peittää hänet."""
    maa, m = nayttamo(o, [(0, 0, 14)], koitto=((1.0, .34, .12), 1.0), teho=2.0, sade=1.3, x0=-16, x1=16, y0=-22, y1=22)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    b = [q for q in puolet() if o.t0 - 3 < q < o.t1 + 3]
    e = kay(o, h, maa, b, 0.0, (0, 2.2), liike="91_19", kumara=.16)
    hit = isot(o.t0, o.t1, .4)
    lyo = sum(np.exp(-np.clip(o.t - t, 0, None) / .22) * S_(o.t, t - .16, t + .02) * w for t, w in hit)
    e.kaanna({"spine03": .3, "spine02": .6, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .6, "neck03": .5, "head": .3}, M.kierto_akselista(np.tile([1.0, 0, 0], (e.n, 1)), .34 * np.clip(lyo, 0, 1.2)))
    DE.nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0, "huuto": .9 * max([w * math.exp(-max(q - t, 0) / .30) for t, w in hit if q >= t - .06] or [0])}, raapays=False)
    valot(o, h, 520, 80)
    P = h.P["root"]
    X = lambda t: P[int(np.clip(round((t - o.t0) * N.FPS), 0, len(P) - 1))]
    v5 = T("viisi_iskua") - .1
    kul = lambda q: -.75 + 1.35 * S_(q, o.t0 - .5, o.t1 + .5)                                     # kameran kulma hänestä katsottuna
    pois = lambda q: math.atan2(math.cos(kul(q)), -math.sin(kul(q)))
    pu = puuskat([(t, X(t)[0], X(t)[1], 0, w) for t, w in hit if t < v5], n=70, vauhti=5.2, koko=.22, elo=1.4, peitto=.36, ylos=1.35, poispain=pois)
    pu += [q for j, (t, w) in enumerate([x for x in hit if x[0] >= v5]) for q in puuskat([(t, X(t)[0], X(t)[1], 0, 1.0 + .12 * j)], n=60 + 34 * j, vauhti=5.0, koko=.28 + .05 * j, elo=1.6 + .25 * j, peitto=.34 + .06 * j, ylos=1.3, siemen=20 + j, poispain=None if j > 1 else pois)]      # viidellä viimeisellä seinä kiertää hänet
    lo = Q.Lohkareet("lumilohkareet", lumipala(), 4)
    for t, w in hit:
        lo.isku(t, (X(t)[0], X(t)[1], .03), (0, 0, 1), int(420 * w), 3.8 * w, .010, .95, ala=.30)
    lo.valmis()
    o.joka(lambda q, i: lo.paivita(q))
    f = lambda q: sum(.028 * w * math.exp(-max(q - t, 0) * 6) * math.sin((q - t) * 46) * (q >= t) for t, w in hit)
    k = o.sile(P, 1.0)

    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + .5)
        n = sum(S_(q, t - .02, t + .20) for t, w in hit if t >= v5)                               # viisi viimeistä iskua: kamera hyppää lähemmäs joka iskulla
        p, an, d = k[min(i, len(k) - 1)], kul(q), 4.6 - .42 * n
        return np.array([p[0] + d * math.sin(an), p[1] - d * math.cos(an), .55 + .55 * a + f(q)]), np.array([p[0], p[1], 1.10 + .06 * n + f(q) * .4]), 30
    Poly(o, maa, kam, pu)
    Tuisku(o, maa, kam, voima=lambda q: .35 + .6 * S_(q, o.t0, v5), n=80000)
    o.kamera(kam, None, keinu=.8)


def t12(o):
    """Hiljainen välike ja kolmas sysäys: tuisku pyyhkii jäljet. Hän kulkee tuulta päin; kolmannella iskulla puuska melkein kaataa hänet."""
    t3 = T("isku_3")
    maa, m = nayttamo(o, [(0, 0, 14)], koitto=((.80, .42, .30), .8), teho=1.7, tahdet=.1, sade=.9, x0=-16, x1=16, y0=-14, y1=26)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    pu_ = sum(np.exp(-np.clip(o.t - t, 0, None) / .55) * S_(o.t, t - .04, t + .16) * w for t, w in isot(t3 - .2, o.t1, .5))
    e = kay(o, h, maa, puolet(1), math.pi + .5, (.6, 0), kumara=.34)
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .9, "neck02": .9, "neck03": .9, "head": .8}, M.kierto_akselista(np.tile([.85, 0, .5], (e.n, 1)) / np.linalg.norm([.85, 0, .5]), .30 * np.clip(pu_, 0, 1)))
    P0 = e.P()
    R = M.Ry(np.array(math.pi + .5))
    e.kasi("R", P0["head"] + R @ np.array([-.10, .02, .30]), S_(o.t, t3 - .1, t3 + .30) * .95, kyynar=R @ np.array([-.7, -.5, .3]))         # käsi suojaa kasvoja puuskassa
    DE.nayttele(o, h, e, .5)
    valot(o, h, 260, 40)
    P = o.sile(h.P["root"], .8)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        p = P[min(i, len(P) - 1)]
        ta = sum(.03 * w * math.exp(-max(t - q, 0) * 4) * math.sin((t - q) * 40) * (t >= q) for q, w in isot(t3 - .2, o.t1, .5))
        return np.array([p[0] + 2.4 - .6 * a, p[1] - 7.6 + 1.6 * a, .85 + ta]), np.array([p[0] + .3, p[1] + 1, 1.25 + ta]), 34
    vo = lambda t: .55 + .45 * max([w * math.exp(-max(t - q, 0) / 1.2) for q, w in isot(t3 - .2, o.t1, .5) if t >= q - .04] or [0])
    Tuisku(o, maa, kam, tuuli=(12.0, -3.0, -.5), voima=vo, n=90000, valo=.34)
    r, H_ = np.random.default_rng(6), []
    for t0 in np.arange(o.t0 - 1.5, o.t1, .05):
        j = min(max(int((t0 - o.t0) * N.FPS), 0), len(P) - 1)
        w = vo(t0)
        for _ in range(3):
            H_.append((t0, P[j, 0] - r.uniform(1, 9), P[j, 1] + r.uniform(-4, 6), r.uniform(.05, 1.0 + w), 9.0, -2.0, .3, r.uniform(.4, .9), 1.6, .10 + .16 * w * (t0 > t3 - .05)))
    Poly(o, maa, kam, H_)
    o.kamera(kam, None, keinu=1.2)


def t13(o):
    """Huokaukset: kasvot. Puoliaskel kulkee ylhäällä ja alhaalla, hän hengittää sen mukana."""
    maa, m = nayttamo(o, [(0, 0, 8)], koitto=((.95, .42, .24), 1.2), teho=2.2)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, 2.0), (o.t1, 4.6)], o.t, suunta=.55, paikka=(0, 0), rauha=.8), maa)
    P = e.P()
    n1 = S_(o.t, o.t0 + 4.2, o.t0 + 6.4)[:, None]
    ka = P["head"] + np.array([.9, -1.3, 2.2]) * (1 - n1) + np.array([3.2, 1.3, -2.4]) * n1        # maasta kohti huippua: hän on päättänyt
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .9 * (1 - .6 * S_(t, o.t0 + 4.5, o.t0 + 6.5)), "hapea": .4 * (1 - S_(t, o.t0 + 4, o.t0 + 6)), "vakava": .7 * S_(t, o.t0 + 5, o.t0 + 7)})
    HU.Huuru(o, h, vali=2.7, voima=1.2)
    p = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(p + [1.6, 1.9, .9]), tuple(p), 60, .9, (1.0, .60, .34)), N.valo(o.s, tuple(p + [-1.4, -1.6, .8]), tuple(p), 30, 1.6, (.52, .72, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        q = k[min(i, len(k) - 1)]
        return q + np.array([.95 - .5 * a, -1.45 + .12 * a, .02]), q + np.array([.02, 0, .03]), 58
    Tuisku(o, maa, kam, voima=.32, tuuli=(3.4, 1.0, -.5), matala=0)
    o.kamera(kam, 2.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.03, -.09, .05]), keinu=.35)


RINNE, HUIPPU = (0.0, 2830.0), (20.0, 3500.0)


def t14(o):
    """Kasvu: hän kiipeää Saanan rinnettä päin tuulta, laakso jää alas."""
    maa, m = nayttamo(o, koitto=((1.0, .43, .18), 1.2), teho=2.2, tahdet=.8, sade=1.4, korkeus=16, kohta=RINNE, x0=-16, x1=16, y0=-20, y1=26)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = kay(o, h, maa, puolet(), math.pi, RINNE, kumara=.38)
    ka = e.P()["head"] + np.array([0, 1.6, -5.0])
    e.katso(ka, .7)
    DE.nayttele(o, h, e, .5)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .7, "viha": .25})
    HU.Huuru(o, h, vali=1.4, voima=1.5)
    valot(o, h, 420, 70)
    P = o.sile(h.P["root"], .8)
    DE._saada(m, "kartta", .5)

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        p = P[min(i, len(P) - 1)]
        return p + np.array([5.2 - 1.8 * a, -3.6 - 2.2 * a, -1.1 + .4 * a]), p + np.array([-.1, 1.6 + 1.6 * a, .45 + .5 * a]), 28
    kam = irti(o, maa, kam, .5)
    vo = lambda t: .45 + .5 * S_(t, o.t0, o.t1)
    Tuisku(o, maa, kam, tuuli=(7.0, -8.0, -1.5), voima=vo, n=80000)
    r, H_ = np.random.default_rng(6), []
    for t0 in np.arange(o.t0 - 1.5, o.t1, .05):
        j = min(max(int((t0 - o.t0) * N.FPS), 0), len(P) - 1)
        for _ in range(2):
            x, y = P[j, 0] + r.uniform(-7, 4), P[j, 1] + r.uniform(-1, 9)
            H_.append((t0, x, y, float(maa(x, y)) + r.uniform(.05, .8), 5.0, -5.5, -1.2, r.uniform(.4, .9), 1.5, .13))
    Poly(o, maa, kam, H_)
    o.kamera(kam, None, keinu=1.2)


def t15(o):
    """Huippu: pilvi repeää, revontulet. Pasuunoilla korkeuskäyrät syttyvät hänestä ulospäin tunturi tunturilta."""
    t1 = T("pasuunat")
    maa, m = nayttamo(o, [(*HUIPPU, 7)], koitto=((1.0, .40, .16), .95), teho=1.5, tahdet=1.0, sade=.9, valotus=.5, kohta=HUIPPU, x0=-14, x1=14, y0=-18, y1=18, kauko=(-11000, 11001, 1000, 16001, 25))
    rev = J.Revontulet(o, teho=1.0)
    for ob, *_ in rev.v:
        ob.location = (HUIPPU[0], HUIPPU[1] - 500, 700)
    o.joka(rev.paivita)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, 3.0), (o.t1, 5.6)], o.t, suunta=math.pi, paikka=(HUIPPU[0], -HUIPPU[1]), rauha=.4), maa)
    P0 = e.P()
    n1 = S_(o.t, t1 - .35, t1 + .5)
    for q, sg in (("L", 1), ("R", -1)):                                                              # pasuunoilla kädet avautuvat
        e.kasi(q, P0[f"upperarm01.{q}"] + np.array([-sg * .44, -.10, -.14]), n1, kyynar=np.array([-sg * .6, -.7, .3]), kammen=((-sg * 1.0, -.05, -.25), (0, -.25, -1.0)))
    e.katso(e.P()["head"] + np.array([0, 1.3, -5.0]), .6 * n1)
    DE.nayttele(o, h, e, lambda t: .8 * (1 - S_(t, t1 - .4, t1 + .2)))
    HU.Huuru(o, h, voima=1.5)
    valot(o, h, 300, 50)
    lyo = isot(o.t0, o.t1, .4)

    def paiv(t, i):
        q = max(t - t1, 0)
        l_ = max([w * math.exp(-max(t - a, 0) / .4) for a, w in lyo if t >= a - .02] or [0])
        DE._saada(m, "rx", HUIPPU[0])
        DE._saada(m, "ry", HUIPPU[1])
        DE._saada(m, "kartta", 0 if t < t1 - .02 else 1.6 + 1.2 * l_)
        DE._saada(m, "kartta_r", 40 + 5200 * q ** 1.5)
        rev.saada(teho=.25 + 1.3 * S_(t, o.t0, t1) + .9 * l_)
    o.joka(paiv)
    z0 = float(maa(*HUIPPU))

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .3)
        return np.array([HUIPPU[0] + 1.8 - 2.6 * a, HUIPPU[1] - 4.6 - 9.5 * a, z0 + 1.0 + 4.6 * a]), np.array([HUIPPU[0], HUIPPU[1] + 40, z0 + 4.2 + 1.2 * a]), 22
    kam = irti(o, maa, kam, .6)
    Tuisku(o, maa, kam, voima=lambda t: .9 * (1 - S_(t, o.t0, t1)) + .10, tuuli=(8.0, 3.0, -.3))
    o.kamera(kam, None, keinu=.6)


def t16b(o):
    """Puupuhaltimet hyppäävät mukaan: sama laukka edestä. Hän nauraa, tokka tulee kohti."""
    t16(o, edesta=True)


def t16(o, edesta=False):
    """Triangeli ja laukka: hän juoksee, ja tokka laukkaa hänen ympärillään. Kahdeksan sekuntia hän kuuluu johonkin."""
    maa, m = nayttamo(o, koitto=((1.0, .46, .18), 1.9), sade=2.3, x0=-18, x1=18, y0=-34, y1=52, tark=.12)
    h = H.Ihminen("aikuinen", 2 if edesta else 1, asu="jaa", nimi="Kullervo")
    e = kay(o, h, maa, puolet(4), math.pi, (0, 0), liike="35_17", askelia=2, kumara=.10, pituus=1.25)
    vau = float(np.linalg.norm(e.L[-1, [0, 2]] - e.L[0, [0, 2]]) / (o.t[-1] - o.t[0]))
    DE.nayttele(o, h, e, .4)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": 1.0})
    HU.Huuru(o, h, vali=1.0, voima=1.2)
    P = o.sile(h.P["root"], 1.0)

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .3)
        p = P[min(i, len(P) - 1)]
        if edesta:
            return np.array([p[0] - 1.7 + 1.0 * a, p[1] + 4.9 - .5 * a, p[2] - .05 + .10 * a]), np.array([p[0] + .1, p[1], p[2] + .28]), 34
        return np.array([p[0] + 2.3 - .9 * a, p[1] - 4.6 - .3 * a, p[2] - .20 + .25 * a]), np.array([p[0] + .1, p[1] + 7, p[2] + .32]), 27
    kam = irti(o, maa, kam)
    r, pa, yri = np.random.default_rng(12), [], 0
    vp, kesto = 8.2, o.t1 - o.t0
    ko = np.array([kam(t, i)[0][:2] for i, t in enumerate(o.t)])
    while len(pa) < 58 and yri < 20000:
        yri += 1
        y = r.uniform(-(vp - vau) * kesto - (26 if edesta else 10), 6 if edesta else 16)
        x = r.choice([-1, 1]) * (1.75 + r.exponential(2.6))
        rata = np.stack([np.full(len(o.t), x), y + vp * (o.t - o.t0)], 1)                       # kukaan ei juokse kameran läpi eikä aivan sen vierestä
        if abs(x) < 15 and np.linalg.norm(rata - ko, axis=1).min() > 2.3 and all(math.hypot((x - q[0]) * 1.4, y - q[1]) > 2.7 for q in pa):
            pa.append((x, y, math.pi + r.normal(0, .025), 0, r.uniform(.86, 1.08)))
    het = [q for q in puolet() if o.t0 - 1.5 < q < o.t1 + 1.5]
    to = Tokka(o, maa, pa, laukka=(vp, het), kamera=(0, -6 if edesta else 1), turkki=9, karvaa=26000)
    o.joka(to.paivita)
    valot(o, h, 520, 80)
    sy = 12 if edesta else -9
    v = N.valo(o.s, (-7, sy, 6), (0, -4 if edesta else 6, .8), 1400, 6, (1.0, .74, .52) if edesta else (.55, .72, 1.0), "Tokanvalo")
    AL.vain(o, (v,), turkit(to))
    o.joka(lambda t, i: setattr(v, "location", (-7, P[min(i, len(P) - 1), 1] + sy, 6)))
    tri = isot(o.t0, o.t1, .4)
    DE._saada(m, "kartta", .75)

    Poly(o, maa, kam, to.polyt(o, vali=.11), valo=.20)
    Tuisku(o, maa, kam, tuuli=(2.0, 5.0, -.4), voima=lambda t: .45 + .5 * max([w * math.exp(-max(t - q, 0) / .25) for q, w in tri if t >= q - .02] or [0]), valo=.5)
    o.kamera(kam, None, keinu=1.4)


def t17(o):
    """Fermaatti: laukka katkeaa. Pöly laskeutuu, ja hän on yksin."""
    maa, m = nayttamo(o, [(0, 0, 10)], koitto=((1.0, .46, .18), 1.7), sade=2.0, x0=-20, x1=20, y0=-20, y1=40, tark=.12)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = maahan(M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.9)], o.t, suunta=math.pi + .2, paikka=(0, 0), rauha=.3), maa)
    DE.nayttele(o, h, e, .3)
    HU.Huuru(o, h, vali=1.0, voima=1.8)
    valot(o, h, 480, 70)
    r = np.random.default_rng(3)
    H_ = [(o.t0 - r.uniform(.1, 1.0), r.normal(0, 7), r.uniform(-3, 16), r.uniform(.1, .9), r.normal(0, .5), 1.6, .35, r.uniform(.3, .6), r.uniform(1.8, 3.2), r.uniform(.2, .4)) for _ in range(260)]
    Jaljet(maa, [(x, -8 + r.uniform(-3, 3), math.pi + r.normal(0, .04)) for x in np.r_[np.linspace(-9, -1.6, 9), np.linspace(1.6, 9, 9)]], n=70)

    def kam(t, i):
        a = S_(t, o.t0 - .2, o.t1 + .6)
        return np.array([.5, -6.5 - 2.5 * a, 1.5 + 1.3 * a]), np.array([0, 8, 1.35]), 27
    Poly(o, maa, kam, H_, valo=.20)
    Tuisku(o, maa, kam, voima=.12, tuuli=(.8, 1.0, -.5))
    o.kamera(kam, None, keinu=.4)


LISTA = [("t01", T("huippu_laskee"), t01), ("t02", tahti(55), t02), ("t03", T("silta_basso"), t03), ("t04", T("pysahdys_1"), t04), ("t05", T("torvi"), t05), ("t06", T("torvi_nousu"), t06), ("t07", T("torvi_painot"), t07),
         ("t08", T("pysahdys_2"), t08), ("t09", T("isku_h") - .35, t09), ("t10", T("kaiku_torvesta"), t10), ("t11", T("isku_2") - .05, t11), ("t12", tahti(110.5), t12), ("t13", T("fis_huokaukset"), t13), ("t14", T("kasvu_h"), t14),
         ("t15", T("huippu_tutti"), t15), ("t16", T("laukka"), t16), ("t16b", T("laukka_puupuhaltimet"), t16b), ("t17", T("fermaatti"), t17)]
LOPPU = T("paatos_huilu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
