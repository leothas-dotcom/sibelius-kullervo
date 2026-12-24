"""Huuruinen lasi, johon hän piirtää sormella talon, ja bussin sisänäkymä ikkunapaikalta (y02b, p02, p03, p04).
Koneisto, ei kohtauksia: kaikki hetket annetaan. Lasin paikalliset akselit: x = leveys, z = korkeus, sisäpuoli (hengitys ja sormi) = -y; origo lasin keskellä. Piirros on metreinä samassa tasossa (x, z)."""
import math
from pathlib import Path

import bpy
import numpy as np

import demo as DE
import hahmo as H
import liike as M
import nayttamo as N
import paikat as Q
import pysakki as PY
from otos import T
from solmut import uusi

S_, C, ajassa = M.pehmea, N.C, PY.ajassa
LEVEYS = .010                                                                         # sormen jälki, m
OVI = (-.041, -.068, .052, .080)                                                      # oletusovi (x, z, leveys, korkeus), kun piirrosta ei ole


# ---------- lapsen talo viivoina ----------

TALO = dict(maa_v=(-.150, -.105), maa_o=(.150, -.113), seina_va=(-.098, -.106), seina_vy=(-.102, .013), seina_oa=(.094, -.111), seina_oy=(.099, .009), raystas_v=(-.121, -.003), harja=(-.005, .098), raystas_o=(.119, -.008),
            ovi_va=(-.066, -.107), ovi_vy=(-.068, -.030), ovi_oy=(-.018, -.027), ovi_oa=(-.015, -.108), ikkuna_va=(.014, -.067), ikkuna_vy=(.013, -.005), ikkuna_oy=(.073, -.002), ikkuna_oa=(.076, -.069),
            piippu_va=(.040, .062), piippu_vy=(.039, .110), piippu_oy=(.067, .107), piippu_oa=(.068, .038))
SAVU = np.array([(.054, .119), (.061, .131), (.056, .144), (.043, .150), (.034, .142), (.040, .131), (.056, .134), (.070, .147), (.080, .163), (.095, .172), (.112, .170)])


def talo_kulmat(keski=(0, 0), skaala=1.0, **omat):
    """Lapsen talon kulmapisteet {nimi: (x, z)} lasin tasossa, noin 30 x 27 cm."""
    return {k: np.asarray(omat.get(k, np.array(p) * skaala + keski), float) for k, p in TALO.items()}


def sovita(kulmat):
    """Oikean talon pisteet lasin tasossa (nimet kuten TALO, vähintään kolme) -> täysi kulmasto: puuttuvat pisteet ja savu tulevat samalla affiinilla muunnoksella."""
    n = [k for k in kulmat if k in TALO]
    A, *_ = np.linalg.lstsq(np.array([[*TALO[k], 1] for k in n]), np.array([kulmat[k] for k in n], float), rcond=None)
    u = {k: np.array([*p, 1]) @ A for k, p in TALO.items()}
    u.update({k: np.asarray(kulmat[k], float) for k in n})
    return dict(u, savu=np.column_stack([SAVU, np.ones(len(SAVU))]) @ A)


def _kulku(P, n=140, pyor=.004):
    """Murtoviiva tasavälisiksi pisteiksi; sormi oikaisee kulmissa hiukan."""
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    X = np.column_stack([np.interp(q, s, P[:, j]) for j in (0, 1)])
    Y = M.gauss(np.vstack([2 * X[0] - X[1:25][::-1], X, 2 * X[-1] - X[-25:-1][::-1]]), max(.3, pyor / (s[-1] / n)))[24:24 + n]
    return Y, s[-1]


def talo_viivat(hetket, kulmat=None, kasi=1.0, lev=LEVEYS, siemen=3, vain=None):
    """Talo sormella piirrettynä. hetket: [(alku, loppu), ...] tai nousevat hetket (n + 1 kpl); yhdeksän viivaa jaetaan niille järjestyksessä pituuden mukaan.
    kulmat: talo_kulmat() tai sovita(...). kasi: käden vapina 0..1 (oikeaan taloon sovitettaessa noin .4). Palauttaa viivalistan Huurulasille ja sormelle."""
    k = kulmat or talo_kulmat()
    savu = k.get("savu")
    if savu is None:
        savu = sovita(k)["savu"]
    V = [("maaviiva", ["maa_v", "maa_o"]), ("vasen", ["seina_vy", "seina_va"]), ("oikea", ["seina_oy", "seina_oa"]), ("katto", ["raystas_v", "harja", "raystas_o"]), ("ovi", ["ovi_va", "ovi_vy", "ovi_oy", "ovi_oa"]),
         ("ikkuna", ["ikkuna_vy", "ikkuna_va", "ikkuna_oa", "ikkuna_oy", "ikkuna_vy"]), ("risti", None), ("piippu", ["piippu_va", "piippu_vy", "piippu_oy", "piippu_oa"]), ("savu", None)]
    V = [q for q in V if vain is None or q[0] in vain]                                    # vain = vain nämä viivat: rauhallinen käsi ehtii piirtää vain muutaman
    r = np.random.default_rng(siemen)
    mitta = np.linalg.norm(k["maa_o"] - k["maa_v"]) / .30
    out = []
    for nimi, n in V:
        if nimi == "risti":
            a, b, c, d = (k[f"ikkuna_{q}"] for q in ("va", "vy", "oy", "oa"))
            osat = [[(b + c) / 2, (a + d) / 2], [(a + b) / 2, (c + d) / 2]]
        else:
            osat = [savu if nimi == "savu" else [k[q] for q in n]]
        for P in osat:
            X, L = _kulku(P, pyor=(.0025 if nimi == "savu" else .004) * mitta)
            u = np.linspace(0, 1, len(X))
            va = sum(np.column_stack([np.sin(u * L * f + p[0]), np.sin(u * L * f * 1.13 + p[1])]) * a for f, a, p in ((22, .0016, r.uniform(0, 6.28, 2)), (60, .0006, r.uniform(0, 6.28, 2))))
            out.append(dict(nimi=nimi, P=X + va * kasi * mitta, L=L, lev=lev * {"savu": .72, "risti": .62}.get(nimi, 1.0) * r.uniform(.92, 1.08)))
    h = list(hetket)
    vali = [tuple(x) for x in h] if hasattr(h[0], "__len__") else list(zip(h[:-1], h[1:]))
    # viivat peräkkäin aikaväleille: väli saa viivoja osuutensa mukaan, jokainen väli vähintään yhden niin kauan kuin riittää
    m, n = len(vali), len(out)
    if m >= n:
        jako = [[j] for j in range(n)]
    else:
        L, kesto = np.array([q["L"] + .03 for q in out]), np.array([b - a for a, b in vali])
        ra = np.r_[0, np.searchsorted((np.cumsum(L) - L / 2) / L.sum(), np.cumsum(kesto)[:-1] / kesto.sum()), n]
        for j in range(1, m):
            ra[j] = np.clip(ra[j], ra[j - 1] + 1, n - m + j)
        jako = [list(range(ra[j], ra[j + 1])) for j in range(m)]
    for (a, b), js in zip(vali, jako):
        w = np.array([out[j]["L"] + .02 for j in js])
        nosto = min(.16, .25 * (b - a) / len(js))                                       # käsi siirtyy viivojen välissä
        e = np.r_[0, np.cumsum(w / w.sum())] * (b - a) + a
        for i, j in enumerate(js):
            out[j]["t0"], out[j]["t1"] = e[i], e[i + 1] - nosto
    return out


def _viivaksi(q):
    if isinstance(q, dict):
        return dict(q)
    P, a, b = q
    X, L = _kulku(P)
    return dict(nimi="viiva", P=X, L=L, lev=LEVEYS, t0=a, t1=b)


def _ajat(q):
    """Hetki, jolloin sormi on kussakin viivan pisteessä: lähtee ja pysähtyy pehmeästi."""
    if "ajat" in q:
        return q["ajat"]
    u = np.linspace(0, 1, 400)
    s = .55 * u + .45 * u * u * (3 - 2 * u)
    return q["t0"] + (q["t1"] - q["t0"]) * np.interp(np.linspace(0, 1, len(q["P"])), s, u)


# ---------- huuruinen lasi ----------

class Huurulasi:
    """Kostea lasi. keski, koko (leveys, korkeus) ja kulma kuten Huurrelasilla; sisäpuoli on paikallinen -y (kulma 0: katsoja sisällä katsoo +y).
    huuru: luku tai f(t) = koko lasin peitto 0..1. hengitys: [(hetki, (x, z), säde[, kesto s])]. piirros: viivat (talo_viivat) tai [(polku, alku, loppu)]. pisaroita: valuvien pisaroiden määrä. sakeus 0..1: 0 = kasvot erottuvat huurun läpi, 1 = pelkkä valokajo.
    haihtuu(t0, kesto): huuru vetäytyy reunoilta sisään ja viimeisenä katoaa ovi. Luettavaa: ob, viivat, M(p) paikallinen -> maailma, paikallinen(p), lasin_tasoon(kamera, pisteet)."""
    TARK = .0004

    def __init__(self, o, keski, koko, kulma=0.0, huuru=1.0, hengitys=(), piirros=(), pisaroita=3, haihtuu=None, sakeus=.5, siemen=0, isa=None, nimi="huurulasi", savy=(.955, .975, .970)):
        self.o, self.koko, self.huuru, self.hengitys, self.siemen = o, koko, ajassa(huuru), [tuple(q) for q in hengitys], siemen
        self.viivat = [_viivaksi(q) for q in piirros]
        self.pisarat = self._valumat(pisaroita if self.viivat else 0)
        ov = [q for q in self.viivat if q["nimi"] == "ovi"]
        if ov:
            a, b = ov[0]["P"].min(0), ov[0]["P"].max(0)
            self.ovi = (*(a + b) / 2, *(b - a))
        else:
            self.ovi = OVI
        self.veto = None
        if haihtuu:
            self.haihtuu(*haihtuu)
        self.m = self._aine(savy, sakeus)
        w, k = koko[0] / 2, koko[1] / 2
        self.ob = Q.verkko(nimi, [(-w, 0, -k), (w, 0, -k), (w, 0, k), (-w, 0, k)], [(0, 1, 2, 3)], self.m)      # normaali sisäänpäin (-y)
        self.ob.location, self.ob.rotation_euler, self.ob.parent = tuple(keski), (0, 0, kulma), isa
        A = PY._maail(keski, kulma)
        B = PY._maail(tuple(isa.location), isa.rotation_euler.z) if isa else (lambda p: p)
        self.M = lambda p: B(A(p))
        self.normaali = self.M((0, -1, 0)) - self.M((0, 0, 0))                          # sisäänpäin
        self._helmet()
        o.joka(self.paivita)

    def haihtuu(self, t0, kesto, alku=None):
        """alku: matka ovesta (m), josta vetäytyminen lähtee; oletus lasin kaukaisin kulma."""
        x, z, a, b = self.ovi
        self.veto = (t0, kesto, alku or math.hypot(self.koko[0] / 2 + abs(x) - a / 2, self.koko[1] / 2 + abs(z) - b / 2) + .03)

    def paikallinen(self, p):
        O = self.M((0, 0, 0))
        R = np.array([self.M(q) - O for q in np.eye(3)])
        return (np.asarray(p, float) - O) @ R.T

    def lasin_tasoon(self, kamera, pisteet):
        """Missä kohdassa lasia (x, z) kamera näkee maailman pisteet. pisteet: {nimi: (x, y, z)} -> {nimi: (x, z)}; anna tulos sovita():lle."""
        k = self.paikallinen(kamera)
        u = {}
        for n, p in pisteet.items():
            d = self.paikallinen(p) - k
            u[n] = (k - d * (k[1] / d[1]))[[0, 2]]
        return u

    def _valumat(self, n):
        """Pisara kertyy viivan alareunaan ja valuu nykäyksittäin."""
        r, u = np.random.default_rng(self.siemen + 11), []
        ehd = [q for nimi in ("ikkuna", "maaviiva", "katto", "maaviiva", "ovi", "vasen") for q in self.viivat if q["nimi"] == nimi] or list(self.viivat)
        for j in range(min(n, len(ehd))):
            q = ehd[j]
            i = {"ikkuna": lambda: int(np.argmin(q["P"][:, 1] + .2 * q["P"][:, 0])), "katto": lambda: len(q["P"]) - 1}.get(q["nimi"], lambda: int(r.uniform(.12, .9) * len(q["P"])))()
            x, z = q["P"][i]
            L, m = r.uniform(.022, .055), 60
            s = np.linspace(0, 1, m)
            P = np.column_stack([x + .0011 * np.sin(s * L * 170 + r.uniform(0, 6)) * s, z - q["lev"] * .42 - s * L])
            v = .010 + .030 * r.random(m) ** 2 * (1 - .55 * s)                            # nopeus m/s: pysähtelee
            v = M.gauss(v[:, None], 2)[:, 0]
            t = _ajat(q)[i] + r.uniform(.25, .7) + np.r_[0, np.cumsum(L / (m - 1) / v[1:])]
            u.append(dict(nimi="pisara", P=P, L=L, lev=r.uniform(.0028, .0038), ajat=t, t0=t[0], t1=t[-1]))
        return u

    def _kuvat(self):
        """Kaksi kuvaa (parilliset ja parittomat viivat): R = läheisyys viivan keskeltä (1 keskellä, 2/3 jäljen reunalla, 0 kolmen leveyden päässä), G = piirtymisen hetki."""
        kaikki = self.viivat + self.pisarat
        A = np.vstack([q["P"] for q in kaikki])
        a, b, T_ = A.min(0) - .035, A.max(0) + .035, self.TARK
        W, K_ = (np.ceil((b - a) / T_)).astype(int)
        self.ta, self.tb = min(_ajat(q)[0] for q in kaikki), max(_ajat(q)[-1] for q in kaikki) + .01
        kuvat = []
        for par in (0, 1):
            R, G = np.zeros((K_, W), np.float32), np.ones((K_, W), np.float32)
            for q in kaikki[par::2]:
                P, t = (q["P"] - a) / T_, (_ajat(q) - self.ta) / (self.tb - self.ta)
                w = q["lev"] / 2 / T_
                for p, d_, t0, t1 in zip(P[:-1], np.diff(P, axis=0), t[:-1], t[1:]):
                    v = 3 * w + 1
                    x0, y0 = np.maximum(0, np.floor(np.minimum(p, p + d_) - v)).astype(int)
                    x1, y1 = np.ceil(np.maximum(p, p + d_) + v).astype(int)
                    X, Y = np.meshgrid(np.arange(x0, min(x1, W)) + .5, np.arange(y0, min(y1, K_)) + .5)
                    s = np.clip(((X - p[0]) * d_[0] + (Y - p[1]) * d_[1]) / (d_ @ d_ + 1e-9), 0, 1)
                    e = 1 - np.hypot(X - p[0] - s * d_[0], Y - p[1] - s * d_[1]) / (3 * w)
                    o_, g = R[y0:y1, x0:x1], G[y0:y1, x0:x1]
                    tt = t0 + (t1 - t0) * s
                    uusi_ = e > o_
                    g[:] = np.where(uusi_, np.where(o_ > .66, np.minimum(g, tt), tt), g)          # jo pyyhitty kohta pysyy pyyhittynä
                    np.maximum(o_, e, out=o_)
            im = bpy.data.images.new(f"piirros{par}", int(W), int(K_), float_buffer=True, is_data=True)
            im.pixels.foreach_set(np.dstack([R, G, 0 * R, 0 * R + 1]).astype(np.float32).ravel())
            im.pack()
            kuvat.append(im)
        return kuvat, a, np.array([W, K_]) * T_

    def _aine(self, savy, sakeus):
        m, s, ul = uusi("Huurulasi")
        kerro, tai = (lambda *a: PY._ketju(s, "MULTIPLY", a)), (lambda *a: PY._ketju(s, "MAXIMUM", a))
        pois = lambda x: s.m("SUBTRACT", 1, x)
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        o3 = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        x, z = o3.outputs[0], o3.outputs[2]
        P2 = s.v("ADD", s.v("MULTIPLY", P, (1, 0, 1)), (self.siemen * 1.7, 0, self.siemen * .9))
        iso, hieno, rae = s.kohina(P2, 3.2, 4, .55), s.kohina(P2, 38, 4, .6), s.kohina(P2, 1100, 2, .6)
        valu = s.kohina(s.v("MULTIPLY", P2, (34, 1, 2.2)), 1.0, 3, .5)                      # pystyt valumajäljet
        reuna = s.m("MINIMUM", s.m("SUBTRACT", self.koko[0] / 2, s.m("ABSOLUTE", x)), s.m("ADD", s.m("SUBTRACT", self.koko[1] / 2, z), 0))
        pohja = s.m("ADD", s.ala(iso, .30, .66, .60, 1.0), s.m("MULTIPLY", s.m("SUBTRACT", hieno, .5), .34))
        pohja = s.m("ADD", pohja, s.m("MULTIPLY", s.m("SUBTRACT", valu, .5), .42))
        pohja = kerro(pohja, s.arvo("huuru", 1.0), s.ala(reuna, .0, .05, .75, 1.0))
        for j, q in enumerate(self.hengitys):
            r, vo = s.arvo(f"r{j}", 0), s.arvo(f"v{j}", 0)
            d = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("SUBTRACT", x, q[1][0]), 1.15), "Y": s.m("SUBTRACT", z, q[1][1])}))
            d = s.m("ADD", d, s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P2, 9, 3, .5), .5), .10), s.m("MULTIPLY", s.m("SUBTRACT", hieno, .5), .035)))
            pohja = tai(pohja, kerro(s.ala(s.m("SUBTRACT", d, r), .030, -.045), vo, s.ala(hieno, .2, .7, .88, 1.0)))
        # vetäytyminen ovea kohti
        ox, oz, ow, ok = self.ovi
        dx = s.m("MAXIMUM", s.m("SUBTRACT", s.m("ABSOLUTE", s.m("SUBTRACT", x, ox)), ow / 2), 0)
        dz = s.m("MAXIMUM", s.m("SUBTRACT", s.m("ABSOLUTE", s.m("SUBTRACT", z, oz)), ok / 2), 0)
        dd = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": dx, "Y": dz}))
        ep = kerro(s.ala(dd, .0, .10), .10)                                                # ovea lähestyessä raja tarkentuu
        dd = s.m("ADD", dd, s.m("ADD", kerro(s.m("SUBTRACT", s.kohina(P2, 7, 4, .6), .5), ep, 2.4), s.m("MULTIPLY", s.m("SUBTRACT", hieno, .5), .016)))
        jaljella = s.ala(s.m("SUBTRACT", dd, s.arvo("veto", 9.0)), .012, -.030)
        maara = kerro(pohja, jaljella)
        # ohut huuru hajoaa erillisiksi mikropisaroiksi
        huu = kerro(s.ala(s.m("ADD", maara, s.m("MULTIPLY", s.m("SUBTRACT", rae, .5), .55)), .10, .62), s.ala(maara, .0, .85, .55, .97))
        # sormen jälki
        # tiivistyneet pisarat: harvassa ylhäällä, tiheämmässä alareunaa kohti; huuru on imeytynyt niiden ympäriltä
        vo = s.n("ShaderNodeTexVoronoi", {"Vector": P2, "Scale": 150, "Randomness": 1.0})
        ar = s.n("ShaderNodeSeparateColor", {"Color": vo.outputs["Color"]})
        sad = kerro(s.ala(s.m("ADD", ar.outputs[0], s.ala(z, .15, -self.koko[1] / 2, 0, .22)), .94, 1.22), .62)
        helmi = kerro(s.ala(s.m("DIVIDE", vo.outputs["Distance"], s.m("MAXIMUM", sad, .001)), 1.0, .35), s.ala(maara, .25, .7))
        selva, valli = None, None
        if self.viivat:
            kuvat, a, L = self._kuvat()
            uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("SUBTRACT", x, a[0]), L[0]), "Y": s.m("DIVIDE", s.m("SUBTRACT", z, a[1]), L[1])})
            nyt = s.arvo("nyt", -1)
            for im in kuvat:
                c = s.n("ShaderNodeSeparateColor", {"Color": s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=im, extension="CLIP")})
                e = s.m("ADD", c.outputs[0], s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P2, 420, 2, .5), .5), .05), s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P2, 90, 2), .5), .10)))
                tehty = s.m("GREATER_THAN", nyt, c.outputs[1])
                p = kerro(s.ala(e, .60, .70), tehty)
                w = kerro(s.ala(e, .50, .62), pois(s.ala(e, .62, .74)), tehty, s.ala(s.kohina(P2, 75, 2), .34, .66, .15, 1.0))
                selva, valli = (p, w) if selva is None else (tai(selva, p), tai(valli, w))
            valli = tai(kerro(valli, pois(kerro(selva, .6)), s.ala(jaljella, 0, .4)), kerro(helmi, pois(selva)))
            jaama = kerro(s.ala(s.kohina(P2, 420, 2, .5), .60, .72), .30)                    # sormi jättää muutaman pisaran
            huu = kerro(huu, pois(kerro(selva, pois(jaama))), pois(kerro(valli, .85)))
        else:
            valli, huu = helmi, kerro(huu, pois(kerro(helmi, .85)))
        inc = s.n("ShaderNodeVectorTransform", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Incoming")}, vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")
        ulkoa = s.m("GREATER_THAN", s.n("ShaderNodeSeparateXYZ", {"Vector": inc}).outputs[1], 0)
        taka = s.n("ShaderNodeNewGeometry", ulos="Backfacing")
        ior = lambda n: s.m("ADD", s.m("MULTIPLY", taka, 1 / n - n), n)                       # sama hajotus kummaltakin puolelta, ei kokonaisheijastusta
        fre = s.m("MULTIPLY", s.n("ShaderNodeFresnel", {"IOR": 1.5}), 1.7, raja=True)             # kaksi pintaa
        peili = s.n("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1), "Roughness": .012})
        lasi = s.n("ShaderNodeMixShader", {0: fre, 1: s.n("ShaderNodeBsdfTransparent", {"Color": savy}), 2: peili})
        nor = s.kuoppa(valli, 1.0, .0022)
        vesi = s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", s.n("ShaderNodeFresnel", {"IOR": 1.33, "Normal": nor}), 1.6, raja=True), 1: s.n("ShaderNodeBsdfRefraction", {"IOR": ior(1.25), "Roughness": .03, "Normal": nor}), 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .05, "Normal": nor})})
        lasi = s.n("ShaderNodeMixShader", {0: kerro(valli, .9), 1: lasi, 2: vesi})
        # huuru: kapea ja leveä hajonta eteenpäin sekä vaalea harso, johon sisävalo osuu
        kapea = s.n("ShaderNodeBsdfRefraction", {"Color": (.93, .95, .96), "IOR": ior(1.09), "Roughness": .35 + .55 * sakeus})
        levea = s.n("ShaderNodeBsdfRefraction", {"Color": (.90, .93, .95), "IOR": ior(1.30), "Roughness": .95})
        harso = s.n("ShaderNodeMixShader", {0: .5, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.62, .66, .69)}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.72, .77, .80)})})
        sumu = s.n("ShaderNodeMixShader", {0: s.ala(maara, .3, 1.0, .05 + .30 * sakeus, .14 + .50 * sakeus), 1: kapea, 2: levea})
        sumu = s.n("ShaderNodeMixShader", {0: s.ala(maara, .2, 1.0, .10 + .08 * sakeus, .20 + .14 * sakeus), 1: sumu, 2: harso})
        ka = s.n("ShaderNodeMixShader", {0: huu, 1: lasi, 2: sumu})
        ka = s.n("ShaderNodeMixShader", {0: kerro(ulkoa, huu, fre), 1: ka, 2: peili})              # ulkopinta on sileä huurunkin kohdalla
        varjo = s.n("ShaderNodeBsdfTransparent", {"Color": s.vari(huu, (.92, .94, .94), (.66, .69, .71))})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.n("ShaderNodeLightPath", ulos="Is Shadow Ray"), 1: ka, 2: varjo}).outputs[0], ul.inputs[0])
        return m

    def _helmet(self):
        """Valuvan pisaran pää on oikea kupera vesihelmi."""
        self.helmi = []
        if not self.pisarat:
            return
        m, s, ul = uusi("Vesihelmi")
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.n("ShaderNodeLightPath", ulos="Is Shadow Ray"), 1: s.n("ShaderNodeBsdfGlass", {"IOR": 1.33, "Roughness": .0}), 2: s.n("ShaderNodeBsdfTransparent")}).outputs[0], ul.inputs[0])
        for q in self.pisarat:
            a = q["lev"] * .56
            ob = PY.sorvi("helmi", [(a * math.cos(k), -a * .55 * math.sin(k)) for k in np.linspace(0, math.pi / 2, 7)], m, 16)
            ob.parent, ob.scale = self.ob, (1, 1, 1.25)
            self.helmi.append((ob, q))

    def paivita(self, t, i):
        DE._saada(self.m, "huuru", self.huuru(t))
        for j, q in enumerate(self.hengitys):
            a, kesto = t - q[0], q[3] if len(q) > 3 else 7.0
            u = np.clip((a - .5) / kesto, 0, 1)
            DE._saada(self.m, f"r{j}", q[2] * float(S_(a, -.02, .5)) ** .6 * (1 - .95 * u ** 1.5) if a > 0 else -.1)       # leviää puolessa sekunnissa, kuivuu reunoilta
            DE._saada(self.m, f"v{j}", (1 - .35 * u) * float(S_(a, 0, .35)) * (1 - S_(u, .85, 1.0)))
        if self.veto:
            t0, k, R = self.veto
            u = np.clip((t - t0) / k, 0, 1)
            DE._saada(self.m, "veto", R - (R + .055) * (1 - (1 - u) ** 1.25) if u > 0 else 9.0)                          # nopeasti reunoilta, ovella viipyen
        if self.viivat:
            DE._saada(self.m, "nyt", (t - self.ta) / (self.tb - self.ta))
        for ob, q in self.helmi:
            aj = q["ajat"]
            p = [np.interp(t, aj, q["P"][:, c]) for c in (0, 1)]
            ob.location = (p[0], -.0002, p[1])
            ob.hide_render = bool(t < aj[0] - .15 or (self.veto and t > self.veto[0] + .55 * self.veto[1]))


# ---------- sormi ----------

def sormen_rata(viivat, t, nosto=.026, tulo=.45):
    """Etusormen kärjen paikka lasin tasossa: palauttaa (x, z) (n, 2) ja irti (n,) = matka lasista metreinä (0 = koskettaa). Viivojen välissä käsi irtoaa 2-3 cm, lyhyellä välillä vähemmän."""
    t, vv = np.atleast_1d(np.asarray(t, float)), sorted(viivat, key=lambda q: q["t0"])
    X, d = np.zeros((len(t), 2)), np.zeros(len(t))
    for i, x in enumerate(t):
        j = sum(1 for q in vv if q["t0"] <= x) - 1
        if j < 0:
            X[i], d[i] = vv[0]["P"][0], .060 * (1 - S_(x, vv[0]["t0"] - tulo, vv[0]["t0"]))
        elif x <= vv[j]["t1"]:
            aj = _ajat(vv[j])
            X[i] = [np.interp(x, aj, vv[j]["P"][:, c]) for c in (0, 1)]
        elif j == len(vv) - 1:
            X[i], d[i] = vv[j]["P"][-1], .060 * S_(x, vv[j]["t1"], vv[j]["t1"] + tulo)
        else:
            a, b = vv[j]["t1"], vv[j + 1]["t0"]
            u = (x - a) / (b - a)
            X[i] = vv[j]["P"][-1] + (vv[j + 1]["P"][0] - vv[j]["P"][-1]) * S_(u, 0, 1)
            d[i] = min(nosto, .16 * (b - a)) * math.sin(math.pi * u) ** .8
    return X, d


class Osoittava:
    """Oikea käsi, jonka etusormi on ojossa ja muut koukussa. Sormenpään kosketuskohta lasketaan ihon pisteistä, joten sormi ei mene lasin läpi eikä jää irti.
    suunta: (vasemmalle/oikealle lasin tasossa, lasia kohti, ylös) ranteesta rystysiin; Luettavaa: vara = kuinka lähelle lasia muu käsi tulee (m, > 0)."""
    def __init__(self, h, lasi, suunta=(-.42, .72, .50), koukku=(14, 20, 12), muut=(74, 92, 60)):
        self.h, self.lasi, j = h, lasi, h.luut
        J = lambda n: np.asarray(j[f"{n}.R"]["paa"], float)
        si = J("finger2-1") - J("finger5-1")
        si /= np.linalg.norm(si)
        self.rv = {f"finger2-{o}.R": si * math.radians(koukku[o - 1]) for o in (1, 2, 3)}
        for s in (3, 4, 5):
            self.rv.update({f"finger{s}-{o}.R": si * math.radians(muut[o - 1] * (1 + .06 * (s - 3))) for o in (1, 2, 3)})
        self.rv.update({f"finger1-{o}.R": np.array(H.PEUKALO[o - 1]) * [1, -1, -1] * (.9 if o == 1 else 1.0) for o in (1, 2, 3)})
        # käden iho asennossa (ranne origossa, lepoasennon akselit), kuten ote.py
        luut = [n for n in j if n.endswith(".R") and n.startswith(("wrist", "metacarpal", "finger"))]
        W = {}
        for a, n in enumerate(luut):
            for i, w in h.painot.get(n, ()):
                if i < H.K.VARTALO_N:
                    W.setdefault(i, np.zeros(len(luut)))[a] = w
        idx = np.array([i for i, w in W.items() if w.sum() > .85])
        Wm = np.array([W[i] for i in idx])
        Wm /= Wm.sum(1, keepdims=True)
        Rm, Pm, V = {}, {}, np.zeros((len(idx), 3))
        for a, n in enumerate(luut):
            q, p = j[n]["vanh"], np.asarray(j[n]["paa"], float)
            Rm[n], Pm[n] = (Rm[q], Pm[q] + Rm[q] @ (p - j[q]["paa"])) if q in Rm else (np.eye(3), p)
            if n in self.rv:
                v = self.rv[n]
                Rm[n] = Rm[n] @ M.kierto_akselista(v[None], np.array([np.linalg.norm(v)]))[0]
            V += Wm[:, a:a + 1] * ((h.v[idx] - p) @ Rm[n].T + Pm[n])
        V -= J("wrist")
        self.V, self.ryhma, self.J = V, np.array(luut)[Wm.argmax(1)], J
        self.ky = None
        self.suuntaa(suunta)
        L_ = lambda a, b: np.linalg.norm(np.asarray(j[a]["paa"]) - j[b]["paa"])
        self.ulottuma = .945 * (L_("upperarm01.R", "lowerarm01.R") + L_("lowerarm01.R", "wrist.R"))

    def suuntaa(self, suunta):
        """Käden suunta lasiin nähden ja siitä sormenpään kosketuskohta."""
        lasi, J, V, ryhma = self.lasi, self.J, self.V, self.ryhma
        # lasin suunnat kehon akseleissa
        k = lambda p: PY._kohde(lasi.M(p) - lasi.M((0, 0, 0)))
        ex, ey, ez = k((1, 0, 0)), k((0, 1, 0)), k((0, 0, 1))
        f = ex * suunta[0] + ey * suunta[1] + ez * suunta[2]
        f /= np.linalg.norm(f)
        n = ey * .62 - ez * .80                                                           # kämmen alas ja lasiin päin: jälki tehdään sormen kärkipehmusteella
        n -= f * (n @ f)
        self.kammen = (f, n / np.linalg.norm(n))
        f0, s0 = J("finger3-1") - J("wrist"), J("finger2-1") - J("finger5-1")
        f0 /= np.linalg.norm(f0)
        n0 = np.cross(s0, f0)
        n0 /= np.linalg.norm(n0)
        self.R = np.stack([f, self.kammen[1], np.cross(f, self.kammen[1])], 1) @ np.stack([f0, n0, np.cross(f0, n0)], 1).T
        Vw = V @ self.R.T
        syv = Vw @ ey
        ka = np.flatnonzero(ryhma == "finger2-3.R")
        ylin = ka[np.argsort(-syv[ka])[:6]]
        self.karki = Vw[ylin].mean(0)
        self.karki = self.karki + ey * (syv[ylin].max() - self.karki @ ey)                    # ranteesta kosketuspisteeseen
        self.vara = float(syv[ylin].max() - syv[~np.char.startswith(ryhma, "finger2")].max())
        self.ey = ey

    def luonnollinen(self, o, e, **k):
        """Haetaan käden suunta ja kyynärpään paikka, joilla ranne pysyy lähes suorana ja kyynärpää alhaalla koko piirtämisen ajan. Muuten käsi roikkuu ranteesta kuin nukella."""
        import copy
        ex, ey, ez = (PY._kohde(self.lasi.M(p) - self.lasi.M((0, 0, 0))) for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
        paras = None
        for a in (-1.1, -.75, -.42, -.1, .25, .6):
            for b in (-.1, .2, .5, .9):
                self.suuntaa((a, .72, b))
                if self.vara < .004:
                    continue
                for s in (-.7, -.2, .3, .8):
                    q = copy.copy(e)
                    q.G, q.L = {l: g.copy() for l, g in e.G.items()}, e.L.copy()
                    self.ky = -ez * .9 - ey * .35 + ex * s
                    self.aseta(o, q, hiljaa=True, **k)
                    P, m = q.P(), q.osoitus_w > .9
                    if not m.any():
                        continue
                    kv = P["wrist.R"] - P["lowerarm01.R"]
                    ra = np.degrees(np.arccos(np.clip((kv / np.linalg.norm(kv, axis=1, keepdims=True)) @ self.kammen[0], -1, 1)))
                    yl = (P["lowerarm01.R"] - P["upperarm01.R"])[:, 1]
                    h_ = (np.percentile(ra[m], 95) / 35) ** 2 + (max(0, np.percentile(yl[m], 95) + .04) / .08) ** 2 + (self.virhe / .004) ** 2
                    if paras is None or h_ < paras[0]:
                        paras = (h_, (a, .72, b), self.ky, float(ra[m].max()), float(yl[m].max()), self.virhe)
        if paras:
            self.suuntaa(paras[1])
            self.ky = paras[2]
            M.VIESTIT.append(f"OTE osoittava.R: suunta {paras[1]}, ranne enintään {paras[3]:.0f} astetta, kyynärpää olkaan nähden enintään {paras[4] * 100:.0f} cm, vajaa {paras[5] * 1000:.0f} mm")

    def aseta(self, o, e, viivat=None, paino=1.0, raja=.0004, hiljaa=False):
        """Ennen nayttele-kutsua: ranne niin, että sormenpää kulkee piirroksen viivoja. paino(t) 0..1 = käsi nousee sylistä ja laskee. Asettaa e.sormen_paa (maailman pisteet, n x 3) katsetta varten."""
        X, d = sormen_rata(viivat or self.lasi.viivat, o.t)
        P = self.lasi.M(np.column_stack([X[:, 0], -(d + raja), X[:, 1]]))
        w = np.array([float(ajassa(paino)(x)) for x in o.t])
        koh = np.array([PY._kohde(p) for p in P])
        ey, ex, ez = self.ey, *(PY._kohde(self.lasi.M(p) - self.lasi.M((0, 0, 0))) for p in ((1, 0, 0), (0, 0, 1)))
        # kurotus: hartia nousee ja selkä kallistuu vain sen verran kuin käsi tarvitsee
        for _ in range(4):
            K_ = e.P()
            v = koh - self.karki - K_["upperarm01.R"]
            yli = o.sile(np.clip(np.linalg.norm(v, axis=1) - self.ulottuma, 0, .20)[:, None] * w[:, None], .22)[:, 0]
            if yli.max() < .002:
                break
            ol = np.array([c for c in e.G if c.startswith(("clavicle", "shoulder01", "upperarm", "lowerarm", "wrist")) and c.endswith(".R")])
            sivu = K_["upperarm01.R"] - K_["clavicle.R"]
            for c in ol:
                e.G[c] = M.kierto_akselista(np.cross(sivu, [0, 1.0, 0]), np.clip(yli * 1.6, 0, .16)) @ e.G[c]
            va = v * [1, 0, 1]
            kaantyy(e, np.clip(yli * 1.6, 0, .20), akseli=np.cross([0, 1.0, 0], va / np.linalg.norm(va, axis=1, keepdims=True)))
        ky, j = -ez * .9 - ey * .35 + ex * .15 if self.ky is None else self.ky, self.h.luut
        G1 = e.G["lowerarm02.R"].copy()
        e.kasi("R", koh - self.karki, w, kyynar=ky, kammen=self.kammen)
        # kyynärvarsi kiertyy vain pituusakselinsa ympäri: kasi() taivuttaisi sen loppupäätä, ja sormi siirtyisi senttejä
        ak = np.einsum("nij,j->ni", e.G["lowerarm01.R"], j["wrist.R"]["paa"] - j["lowerarm02.R"]["paa"])
        ak /= np.linalg.norm(ak, axis=1, keepdims=True)
        E = np.einsum("nij,nkj->nik", e.G["wrist.R"], e.G["lowerarm01.R"])
        si_ = (np.stack([E[:, 2, 1] - E[:, 1, 2], E[:, 0, 2] - E[:, 2, 0], E[:, 1, 0] - E[:, 0, 1]], 1) * ak).sum(1)
        ku = 2 * np.arctan2(si_, 1 + np.trace(E, axis1=1, axis2=2))
        e.G["lowerarm02.R"] = np.where(w[:, None, None] > 0, M.kierto_akselista(ak, ku * .5 * w) @ e.G["lowerarm01.R"], G1)
        e._kaksi("upperarm01.R", "lowerarm01.R", "wrist.R", ["upperarm01.R", "upperarm02.R"], ["lowerarm01.R", "lowerarm02.R"], [], koh - self.karki, w, np.tile(ky, (e.n, 1)))
        e.sormen_paa, e.osoitus_w, e.sormen_irti = P, w, d
        ran = e.P()["wrist.R"] + self.karki
        self.virhe = float(np.linalg.norm(ran - koh, axis=1)[w > .99].max()) if (w > .99).any() else 0.0          # > 1 mm: käsi ei ylety
        if self.virhe > .001 and not hiljaa:
            print(f"SORMI: käsi ei ylety piirrokseen, vajaa {self.virhe * 1000:.0f} mm")
        return P

    def sormet(self, o, e, rento=.30):
        """nayttele-kutsun jälkeen: sormien asento rennosta (rento) osoittavaksi painon mukana."""
        h, a = self.h, self.h.arm.animation_data.action
        x = np.clip(e.osoitus_w[-len(o.t):] * 1.4, 0, 1)[:, None]
        j = h.luut
        si = j["finger2-1.R"]["paa"] - j["finger5-1.R"]["paa"]
        si = si / np.linalg.norm(si)
        for n, v in self.rv.items():
            s, q = int(n[6]), int(n[8])
            r0 = si * math.radians(rento * (78 if q == 2 else 60)) if s > 1 else v * rento * .6
            rv = (r0 * (1 - x) + v * x) @ C.T @ h.lepo[n]
            ku = np.linalg.norm(rv, axis=1, keepdims=True) + 1e-9
            polku = f'pose.bones["{n}"].rotation_quaternion'
            for i in range(4):
                fc = a.fcurves.find(polku, index=i)
                if fc:
                    a.fcurves.remove(fc)
            h.arm.pose.bones[n].rotation_mode = "QUATERNION"
            h._kayra(a, polku, o.ruudut, np.concatenate([np.cos(ku / 2), np.sin(ku / 2) * rv / ku], 1))


def kaantyy(e, kulma, reidelle=True, akseli=(0, 1.0, 0)):
    """Istuvan ylävartalo kääntyy (rad, + = hänen vasemmalleen) tai kallistuu annetun akselin ympäri: selkä vähitellen, hartiat ja pää kokonaan. Kutsutaan ennen kättä ja katsetta."""
    w, ak = np.broadcast_to(np.asarray(kulma, float), (e.n,)), np.broadcast_to(np.asarray(akseli, float), (e.n, 3))
    va = e.P()["wrist.L"].copy()
    os = dict(spine05=.10, spine04=.25, spine03=.45, spine02=.65, spine01=.85)
    for l in list(e.G):
        if l == "root" or any(q in l for q in ("leg", "foot", "toe", "pelvis")):
            continue
        e.G[l] = M.kierto_akselista(ak, w * os.get(l, 1.0)) @ e.G[l]
    if reidelle:
        f0 = e.luut["finger3-1.L"]["paa"] - e.luut["wrist.L"]["paa"]
        su = e.G["wrist.L"][0] @ f0 * [1, 0, 1]
        su /= np.linalg.norm(su)
        alku = {l: g.copy() for l, g in e.G.items()}
        for s in np.arange(0, .29, .04):                                                    # käsi liukuu reittä pitkin polvea kohti, kunnes ranne ei enää taitu
            e.G = {l: g.copy() for l, g in alku.items()}
            e.kasi("L", va + su * s, 1.0, kammen=(su, (0, -1.0, 0)))
            P = e.P()
            kv, ks = P["wrist.L"] - P["lowerarm01.L"], np.einsum("nij,j->ni", e.G["wrist.L"], f0)
            ra = np.degrees(np.arccos(np.clip((kv * ks).sum(1) / np.linalg.norm(kv, axis=1) / np.linalg.norm(ks, axis=1), -1, 1))).max()
            if ra < 58:
                break
        if ra > 60:
            M.VIESTIT.append(f"OTE reidella.L: ranne enintään {ra:.0f} astetta, siirto {s * 100:.0f} cm")


# ---------- bussin sisus ----------

def _pehmuste(keski, koko, r, kaari=0.0, painuma=0.0):
    """Pyöristetty tyyny verkkona (V, F). kaari: selkänojan taive x-suunnassa, painuma: istuinkohdan kuoppa."""
    h = np.asarray(koko, float) / 2
    g = [np.r_[-a + r * np.array([0, .10, .30, .60]), np.linspace(-a + r, a - r, 9), a - r * np.array([.60, .30, .10, 0])] for a in h]
    V, F, n0 = [], [], 0
    for ak in range(3):
        b, c = (ak + 1) % 3, (ak + 2) % 3
        B, C_ = np.meshgrid(g[b], g[c], indexing="ij")
        for sg in (-1, 1):
            p = np.zeros((B.size, 3))
            p[:, ak], p[:, b], p[:, c] = sg * h[ak], B.ravel(), C_.ravel()
            i = np.arange(B.size).reshape(B.shape)
            f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
            V.append(p); F.append((f if sg > 0 else f[:, ::-1]) + n0); n0 += B.size
    V, F = np.vstack(V), np.vstack(F)
    _, e, k = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True)
    V, F = V[e], k.ravel()[F]
    q = np.clip(V, -(h - r), h - r)
    d = V - q
    V = q + r * d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    u = V / h
    V[:, 0] += kaari * (u[:, 2] ** 2 - .35) - .05 * u[:, 2] * (kaari > 0)
    V[:, 2] -= painuma * np.clip(1 - u[:, 0] ** 2, 0, 1) * np.clip(1 - u[:, 1] ** 2, 0, 1) * (V[:, 2] > 0)
    return V + keski, F


def _yhdessa(nimi, osat, mat):
    n, V, F = 0, [], []
    for v, f in osat:
        V.append(v); F.append(f + n); n += len(v)
    return Q.verkko(nimi, np.vstack(V), np.vstack(F), mat, silea=True)


def _m_kangas():
    """Linja-auton plyysi: tumma sininen, harva kuvio, istuinkohdista kulunut."""
    m, s, ul = uusi("Bussin plyysi")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    o3 = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", o3.outputs[1], 1.0), "Y": s.m("ADD", o3.outputs[2], s.m("MULTIPLY", o3.outputs[0], .8))})
    vo = s.n("ShaderNodeTexVoronoi", {"Vector": s.v("MULTIPLY", uv, (1.0, 2.6, 1)), "Scale": 30, "Randomness": .75}, feature="F1", distance="CHEBYCHEV")
    c = s.n("ShaderNodeSeparateColor", {"Color": vo.outputs["Color"]})
    tikku = s.m("MULTIPLY", s.ala(vo.outputs["Distance"], .24, .20), s.m("GREATER_THAN", c.outputs[0], .30))
    kuvio = s.vari(s.m("GREATER_THAN", c.outputs[1], .72), (.035, .19, .24), (.36, .14, .035))
    kul = s.ala(s.kohina(P, 7, 5, .6), .42, .74)
    v = s.vari(tikku, (.018, .034, .080), kuvio)
    v = s.vari(s.m("MULTIPLY", kul, .35), v, (.060, .066, .080))
    nukka = s.kohina(P, 900, 2, .7)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .92, "Specular IOR Level": .2, "Sheen Weight": .35, "Sheen Roughness": .5, "Normal": s.kuoppa(s.m("ADD", nukka, s.m("MULTIPLY", s.kohina(P, 16, 3), 1.2)), .35, .0025)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _m_muovi(nimi, vari, karheus=.5, lika=.5):
    """Käytössä kulunut muovi tai maali: naarmuja, tahroja, tummentuneet alareunat."""
    m, s, ul = uusi(nimi)
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    z = s.n("ShaderNodeSeparateXYZ", {"Vector": P}).outputs[2]
    t = s.kohina(P, 3.5, 6, .65)
    naar = s.ala(s.kohina(s.v("MULTIPLY", P, (9, 9, 60)), 2.0, 4, .7), .62, .70)
    li = s.m("MULTIPLY", s.m("ADD", s.ala(t, .42, .74), s.ala(s.m("ADD", z, s.m("MULTIPLY", t, .3)), .85, .42, 0, .6)), lika, raja=True)
    v = s.vari(li, vari, tuple(q * .42 + .006 for q in vari))
    v = s.vari(s.m("MULTIPLY", naar, .22), v, tuple(min(1, q * 1.5 + .03) for q in vari))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("ADD", karheus, s.m("MULTIPLY", s.m("SUBTRACT", t, .45), .5)), "Specular IOR Level": .4, "Normal": s.kuoppa(s.kohina(P, 420, 3), .12, .001)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _m_lattia():
    m, s, ul = uusi("Bussin vinyyli")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    hile = s.ala(s.kohina(P, 260, 1), .62, .68)
    marka = s.ala(s.kohina(P, 2.6, 5, .6), .46, .62)                                       # kenkien tuoma sulanut lumi
    v = s.vari(s.m("MULTIPLY", hile, .5), (.038, .041, .047), (.16, .17, .18))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(marka, v, (.022, .023, .026)), "Roughness": s.ala(marka, 0, 1, .62, .16)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _teksti(sana, korkeus, mat, paikka, kierto, isa):
    c = bpy.data.curves.new("teksti", "FONT")
    c.font = bpy.data.fonts.load("C:/Windows/Fonts/segoeuib.ttf", check_existing=True)
    c.body, c.size, c.align_x, c.align_y, c.extrude = sana, korkeus / .70, "CENTER", "CENTER", .0003
    ob = bpy.data.objects.new("teksti", c)
    bpy.context.scene.collection.objects.link(ob)
    c.materials.append(mat)
    ob.location, ob.rotation_euler, ob.parent = tuple(paikka), kierto, isa
    return ob


class BussinSisus:
    """Bussi sisältä ikkunapaikalta. Paikalliset akselit kuten pysakki.Bussi: x = ajosuunta, y = vasen, z = korkeus tiestä (lattia .35). Oletuspaikka nostaa lattian korkeuteen .10, jota pysakki.istuu olettaa.
    puoli: 1 = hän istuu vasemmalla, -1 = oikealla. lasi: dict Huurulasin säätöjä hänen ikkunaansa (huuru, piirros, hengitys, haihtuu). stop(t) 0..1, teksti(t) -> (ylärivi, alarivi), sisa(t) = sisävalo 0..1.
    Luettavaa: M(p), penkki, istuin_z, suunta (hahmon istumasuunta), lasi (Huurulasi), nappi, naytto_paikka (maailman pisteitä)."""
    LATTIA, IKKUNA_X, VALI, LASI = .35, .34, 1.50, (1.42, 1.28)

    def __init__(self, o, paikka=(0, 0, -.25), suunta=0.0, puoli=1, lasi=None, stop=0.0, teksti=("SEURAAVA", "ÄIJÖLÄ"), sisa=1.0, muut_huuru=.55, x0=-3.6, x1=5.2):
        self.o, self.M, self.puoli = o, PY._maail(paikka, suunta), puoli
        self.isa = PY._tyhja("bussin_sisus", paikka, suunta)
        self.stop, self.teksti, self.sisa = ajassa(stop), teksti if callable(teksti) else (lambda t: teksti), ajassa(sisa)
        L, osat = self.LATTIA, []
        vaalea, tumma, kan = _m_muovi("Seinamuovi", (.36, .37, .37), .5, .55), _m_muovi("Tumma muovi", (.030, .032, .036), .45, .4), _m_kangas()
        kel, kumi = _m_muovi("Kaiteen maali", (.62, .33, .018), .32, .25), N.aine("Tiiviste", (.008, .008, .009), .7)
        pit, kx, yl = x1 - x0, (x0 + x1) / 2, 1.225
        osat += [Q.laatikot("s_lattia", [(kx, 0, L - .03)], [(pit, 2.44, .06)], _m_lattia()), Q.laatikot("s_katto", [(kx, 0, 2.60)], [(pit, 1.80, .04)], vaalea)]
        za, zy = .98, .98 + self.LASI[1]
        ik = [self.IKKUNA_X + self.VALI * k for k in range(-3, 4) if x0 - .8 < self.IKKUNA_X + self.VALI * k < x1 + .8]
        self.lasit = []
        for sg in (1, -1):
            y = sg * (yl + .03)
            osat += [Q.laatikot("s_seina", [(kx, y, (L + za) / 2 - .02), (kx, y, zy + .14)], [(pit, .06, za - L - .04), (pit, .06, .26)], vaalea, viiste=.004),
                     Q.laatikot("s_lista", [(kx, sg * (yl - .02), za - .035)], [(pit, .085, .030)], tumma, viiste=.010),                                  # ikkunalauta
                     Q.laatikot("s_lammitin", [(kx, sg * (yl - .045), L + .11)], [(pit, .09, .15)], tumma, viiste=.012)]
            pil = [x + self.VALI / 2 for x in ik[:-1]]
            osat += [Q.laatikot("s_pilari", [(x, y - sg * .012, (za + zy) / 2) for x in pil], [(self.VALI - self.LASI[0] - .012, .075, zy - za + .04)], tumma, viiste=.012)]
            w, k = self.LASI[0] / 2, self.LASI[1] / 2
            tk = [(x + a, sg * (yl + .012), (za + zy) / 2 + b) for x in ik for a, b in ((-w, 0), (w, 0), (0, -k), (0, k))]
            osat += [Q.laatikot("s_tiiviste", tk, [(.020, .034, 2 * k + .02), (.020, .034, 2 * k + .02), (2 * w, .034, .020), (2 * w, .034, .020)] * len(ik), kumi, viiste=.005)]
            # katon taite: valolista ja kaareva kotelo
            V = np.array([(x, sg * (yl - .40 + .40 * math.cos(a)), 2.28 + .30 * math.sin(a)) for x in (x0, x1) for a in np.linspace(0, math.pi / 2, 10)])
            i = np.arange(9)
            osat += [Q.verkko("s_kotelo", V, np.stack([i, i + 1, i + 11, i + 10], 1), vaalea, silea=True)]
            for x in ik:
                oma = sg == puoli and x == self.IKKUNA_X
                om = dict(lasi or {}) if oma else dict(huuru=muut_huuru)
                g = Huurulasi(o, (x, sg * (yl + .010), (za + zy) / 2), self.LASI, 0 if sg > 0 else math.pi, isa=self.isa, siemen=0 if oma else 3 + len(self.lasit), **om)
                self.lasit.append(g)
                if oma:
                    self.lasi = g
        # istuimet: hänen rivinsä on x = 0
        ist, noj, kuoret, jalat, kahvat = [], [], [], [], []
        for x in np.arange(-4, 6) * .80:
            if not x0 + .5 < x < x1 - 1.1:
                continue
            for y in (.92, .475, -.475, -.92):
                ist.append(_pehmuste((x + .10, y, L + .425), (.44, .425, .10), .042, painuma=.014))
                noj.append(_pehmuste((x - .195, y, L + .80), (.080, .425, .66), .038, kaari=.022))
                kuoret.append(_pehmuste((x - .232, y, L + .78), (.040, .430, .69), .018, kaari=.022))
                jalat.append((x + .06, y, L + .19))
                if abs(y) < .6:
                    s_ = np.sign(y)
                    kahvat.append(np.array([(x - .285, y - s_ * .19, L + 1.02), (x - .285, y - s_ * .205, L + 1.13), (x - .285, y - s_ * .15, L + 1.185), (x - .285, y + s_ * .02, L + 1.185), (x - .285, y + s_ * .06, L + 1.11)]))
        osat += [_yhdessa("s_istuimet", ist + noj, kan), _yhdessa("s_kuoret", kuoret, tumma), Q.laatikot("s_jalat", jalat, [(.05, .30, .38)], tumma, viiste=.012)]
        osat += [Q.putki(f"s_kahva{j}", np.column_stack([M.gauss(np.interp(np.linspace(0, 4, 48), range(5), k[:, c])[:, None], 2.6)[:, 0] for c in range(3)]), .0125, kel, 12) for j, k in enumerate(kahvat)]
        for j, (x, y) in enumerate([(-1.05, .27), (1.15, .30), (3.0, .27), (3.0, -.27)]):
            osat += [Q.putki(f"s_tanko{j}", [(x, y, L), (x, y, 1.5), (x, y, 2.58)], .0165, kel, 16)]
        osat += [Q.putki(f"s_kaide{y}", [(x0, y, 2.20), (0, y, 2.20), (x1, y, 2.20)], .0155, kel, 14) for y in (-.36, .36)]
        osat += [Q.laatikot("s_kiinnike", [(x, y, 2.39) for x in np.arange(x0 + .5, x1, 1.5) for y in (-.36, .36)], [(.022, .022, .38)], tumma)]
        # keula ja perä: väliseinä, tuulilasin musta aukko
        osat += [Q.laatikot("s_paadyt", [(x0 - .02, 0, 1.45), (x1 + .02, 0, .75), (x1 + .02, 0, 2.48)], [(.04, 2.5, 2.4), (.04, 2.5, .86), (.04, 2.5, .30)], tumma),
                 Q.laatikot("s_kojelauta", [(x1 - .22, 0, 1.02), (x1 - .24, .62, 1.20)], [(.50, 2.42, .34), (.16, .80, .10)], tumma, viiste=.05),
                 Q.laatikot("s_keulapylvaat", [(x1, y, 1.75) for y in (-1.18, 0, 1.18)], [(.07, .12, 1.3), (.03, .035, 1.3), (.07, .12, 1.3)], tumma, viiste=.01)]
        osat += [Huurulasi(o, (x1, 0, 1.75), (2.36, 1.20), -math.pi / 2, huuru=.35, isa=self.isa, siemen=9, nimi="tuulilasi").ob]
        # valot
        self.led = Q.m_valo("Sisuksen led", (1.0, .90, .76), 3.0)
        osat += [Q.laatikot("s_led", [(kx, y, 2.572) for y in (-.80, .80)], [(pit - .3, .045, .012)], self.led)]
        self.valot = []
        for x in np.arange(x0 + 1.1, x1, 2.2):
            v = N.valo(o.s, (x, 0, 2.55), (x, 0, 0), 0, 1.0, (1.0, .90, .76), "Sisuksen valo")
            v.data.shape, v.data.size, v.data.size_y, v.parent, v.visible_glossy = "RECTANGLE", 2.0, 1.5, self.isa, False
            self.valot.append(v)
        # pysäytysnappi hänen ikkunansa etupilarissa
        px, py, pz = self.IKKUNA_X + self.VALI / 2, puoli * (yl - .028), 1.50
        self.m_nappi, self.m_kilpi = Q.m_valo("Stop-nappi", (1.0, .030, .015), .1), Q.m_valo("Stop-kilpi", (1.0, .025, .012), 0)
        val, ha = N.aine("Napin teksti", (.75, .75, .72), .5), _m_muovi("Napin kotelo", (.62, .33, .018), .4, .5)
        rot = (math.pi / 2, 0, 0 if puoli > 0 else math.pi)
        osat += [Q.laatikot("s_nappikotelo", [(px, py, pz)], [(.066, .030, .120)], ha, viiste=.009)]
        b = PY.sorvi("s_nappi", [(.0, -.008), (.018, -.0075), (.0215, -.005), (.0225, .0)], self.m_nappi, 36)
        b.location, b.rotation_euler = (px, py - puoli * .015, pz - .018), (0, 0, 0 if puoli > 0 else math.pi)
        r_ = PY.sorvi("s_napin_kaulus", [(.0225, .001), (.0235, -.004), (.027, -.004), (.028, .001)], tumma, 36)
        r_.location, r_.rotation_euler = b.location, b.rotation_euler
        osat += [b, r_]
        _teksti("STOP", .013, tumma, (px, py - puoli * .0156, pz + .034), rot, self.isa)
        # näyttö käytävän päällä: kaksi riviä ja punainen STOP-kilpi
        nx, nz, va = 2.35, 2.33, .0080
        self.SAR, self.RIV = 62, 20
        lev, kor = (self.SAR + 4) * va, (self.RIV + 4) * va
        osat += [Q.laatikot("s_naytto", [(nx + .035, 0, nz)], [(.07, lev + .20, kor + .03)], tumma, viiste=.008), Q.laatikot("s_nayton_tausta", [(nx - .001, .075, nz)], [(.004, lev, kor)], N.aine("Nayton musta", (.003, .003, .004), .3)),
                 Q.laatikot("s_nayton_varsi", [(nx + .035, y, 2.50) for y in (-.2, .2)], [(.02, .02, .18)], tumma)]
        self.taulu = PY.Pistetaulu(o, self.RIV, self.SAR, va, self._sisalto, teho=4.5, isa=self.isa, paikka=(nx - .0045, .075, nz), kulma=-math.pi / 2, koko=.40)
        osat += [Q.laatikot("s_kilpi", [(nx - .002, -.250, nz)], [(.006, .115, .105)], self.m_kilpi, viiste=.002)]
        self.m_kt = Q.m_valo("Kilven teksti", (1.0, .80, .72), 0)
        _teksti("STOP", .026, self.m_kt, (nx - .0055, -.250, nz), (math.pi / 2, 0, -math.pi / 2), self.isa)
        self.puna = [N.valo(o.s, (nx - .12, 0, nz - .12), (.6, 0, .6), 0, .35, (1.0, .045, .025), "Stopin puna"), N.valo(o.s, (px, py - puoli * .05, pz - .018), (px - .3, 0, pz - .1), 0, .05, (1.0, .045, .025), "Napin puna")]
        for v in self.puna:
            v.parent, v.visible_glossy = self.isa, False
        for q in osat:
            q.parent = self.isa
        self.osat = osat
        self.penkki, self.istuin_z = self.M((0, puoli * .92, 0)), float(self.M((0, 0, L + .465))[2])
        self.suunta = suunta + math.pi / 2
        self.nappi, self.naytto_paikka = self.M((px, py, pz)), self.M((nx, 0, nz))
        o.joka(self.paivita)

    def _sisalto(self, t):
        A = np.zeros((self.RIV, self.SAR), np.float32)
        for r, x in zip((1, 12), self.teksti(t)):
            p = PY.pisteet(x)[:, :self.SAR - 2] if x else np.zeros((7, 1))
            A[r:r + 7, 2:2 + p.shape[1]] = p[:, :self.SAR - 2]
        return A

    def paivita(self, t, i):
        s, v = float(self.stop(t)), float(self.sisa(t))
        DE._saada(self.led, "teho", 3.0 * v)
        for q in self.valot:
            q.data.energy = 11 * v
        DE._saada(self.m_nappi, "teho", .06 + 3.2 * s); DE._saada(self.m_kilpi, "teho", .012 + 1.1 * s); DE._saada(self.m_kt, "teho", .02 + 7 * s)
        self.puna[0].data.energy, self.puna[1].data.energy = 20 * s, .5 * s


def istu_ikkunaan(o, h, bus, kaanny=.70, noja=.05, **k):
    """Hän istuu hänen paikallaan ikkunan vieressä, ylävartalo kääntyneenä lasiin päin (rad)."""
    e = PY.istuu(o, h, bus.penkki[:2], bus.suunta, bus.istuin_z, noja=noja, **k)
    kaantyy(e, kaanny * bus.puoli)
    return e


def piirtaa(o, h, e, lasi, paino=1.0, katse=True, kourat=.3, **k):
    """Koko teko yhdellä kutsulla (korvaa nayttele-kutsun): käsi, katse, liike ja sormet."""
    s = Osoittava(h, lasi, **k)
    if "suunta" not in k:
        s.luonnollinen(o, e, paino=paino)
    P = s.aseta(o, e, paino=paino)
    if katse:
        q = o.sile(P, .25)
        koh = np.array([PY._kohde(p) for p in q])
        e.katso(koh, .75)
        e.katse(koh, .9)
    DE.nayttele(o, h, e, kourat, kangas=False)
    s.sormet(o, e)
    return s


def ulkokuva(o, lasi, kuva, etaisyys=6.0, leveys=9.0, teho=1.0, korkeus=0.0):
    """Valmis kuva tai kuvasarja (polku tai f(t) -> polku) lasin takana hehkuvana seinänä; ei varjoa eikä valaise."""
    f = lambda t: bpy.data.images.load(str(PY.JUURI / Path(kuva(t) if callable(kuva) else kuva)), check_existing=True)
    m, s, ul = uusi("Ulkokuva")
    n = s.n("ShaderNodeTexImage", {"Vector": s.n("ShaderNodeTexCoord", ulos="Generated")}, image=f(o.t0), extension="EXTEND")
    o3 = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Generated")})
    s.kiinni(n.inputs["Vector"], s.n("ShaderNodeCombineXYZ", {"X": o3.outputs[0], "Y": o3.outputs[2]}))
    s.t.links.new(s.n("ShaderNodeEmission", {"Color": n.outputs[0], "Strength": teho}).outputs[0], ul.inputs[0])
    b, k = leveys / 2, leveys * n.image.size[1] / max(1, n.image.size[0]) / 2
    ob = Q.verkko("ulkokuva", [lasi.M(p) for p in ((-b, etaisyys, korkeus - k), (b, etaisyys, korkeus - k), (b, etaisyys, korkeus + k), (-b, etaisyys, korkeus + k))], [(0, 1, 2, 3)], m)
    ob.visible_shadow = ob.visible_diffuse = False

    def vaihda(t, i):
        I = f(t)
        if n.image != I:
            v, n.image = n.image, I
            if v is not None and v.users == 0:
                bpy.data.images.remove(v)
    if callable(kuva):
        o.joka(vaihda)
    return ob


# ---------- koeotokset ----------

def _yo(o, valotus=.6):
    """Kevyt yö: sininen taivas, hanki ja musta metsänraja. Ei puita."""
    o.valotus = valotus
    Q.taivas((.006, .010, .024), (.030, .044, .080), pilvet=.5)
    m = Q.m_yks("Hanki", (.55, .62, .72), .8)
    Q.taso("hanki", -160, 160, -160, 260, -.35, m)
    r = np.random.default_rng(2)
    X = np.linspace(-150, 150, 900)
    k = 5 + 2.2 * np.sin(X * .05) + 3.6 * np.abs(((X * .62 + r.normal(0, .12, 900)) % 1) - .5) + r.uniform(0, .7, 900)
    V = np.vstack([np.column_stack([X, 0 * X + 95, 0 * X - 1]), np.column_stack([X, 0 * X + 95, k])])
    i = np.arange(899)
    Q.verkko("metsanraja", V, np.stack([i, i + 1, i + 901, i + 900], 1), N.aine("Metsa", (.004, .006, .008), 1.0))
    a = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, (.50, .66, 1.0), "Kuu")
    a.data.type, a.data.angle, a.data.energy, a.rotation_euler = "SUN", math.radians(3), .25, (math.radians(50), 0, .7)


def _sijaistalo(o, x, y, z=-.35, lev=7.0):
    """Koetalo: pääty katsojaan päin. Palauttaa kulmapisteet maailmassa samoilla nimillä kuin TALO."""
    p = lambda a, b, d=0.0: np.array([x + a * lev / 7, y + d, z + b * lev / 7])
    P = dict(maa_v=p(-5.2, 0), maa_o=p(5.2, 0), seina_va=p(-3.5, 0), seina_vy=p(-3.5, 3.0), seina_oa=p(3.5, 0), seina_oy=p(3.5, 3.0), raystas_v=p(-4.1, 2.6), harja=p(0, 5.9), raystas_o=p(4.1, 2.6),
             ovi_va=p(-2.2, 0), ovi_vy=p(-2.2, 2.1), ovi_oy=p(-1.1, 2.1), ovi_oa=p(-1.1, 0), ikkuna_va=p(.7, 1.0), ikkuna_vy=p(.7, 2.3), ikkuna_oy=p(2.2, 2.3), ikkuna_oa=p(2.2, 1.0),
             piippu_va=p(1.35, 4.81), piippu_vy=p(1.35, 6.5), piippu_oy=p(2.15, 6.5), piippu_oa=p(2.15, 4.17))
    se, lu, pu = Q.m_yks("Hirsi", (.10, .030, .018), .85, kuoppa=.4), N.aine("Kattolumi", (.62, .68, .78), .8), N.aine("Vuorilauta", (.42, .42, .40), .7)
    s_ = np.array([P[k] for k in ("seina_va", "seina_oa", "seina_oy", "harja", "seina_vy")]) - [0, 0, .001]
    s_[3, 2] -= .35 * lev / 7
    Q.verkko("t_paaty", s_, [(0, 1, 2, 3, 4)], se)
    for a, b in ((P["raystas_v"], P["harja"]), (P["harja"], P["raystas_o"])):
        V = np.array([a + [0, d, h] for d in (-.5, 7) for h in (0, -.28)] + [b + [0, d, h] for d in (-.5, 7) for h in (0, -.28)])
        Q.verkko("t_lape", V, [(0, 4, 6, 2), (0, 1, 5, 4), (1, 3, 7, 5), (2, 6, 7, 3)], lu)
    lamp = Q.m_valo("Ikkunan valo", (1.0, .56, .20), 3.2)
    aukko = lambda n, m, d: Q.verkko(n, [P[f"{n}_{k}"] + [0, d, 0] for k in ("va", "oa", "oy", "vy")], [(0, 1, 2, 3)], m)
    aukko("ikkuna", lamp, -.03); aukko("ovi", N.aine("Ovi", (.035, .05, .045), .6), -.02)
    a, b, c, d = (P[f"ikkuna_{k}"] for k in ("va", "vy", "oy", "oa"))
    Q.laatikot("t_karmit", [(a + c) / 2 + [0, -.05, 0]] * 2 + [(a + b) / 2, (c + d) / 2, (b + c) / 2, (a + d) / 2], [(.07, .05, 1.3), (1.5, .05, .07), (.12, .08, 1.4), (.12, .08, 1.4), (1.6, .08, .12), (1.6, .08, .12)], pu)
    Q.laatikot("t_piippu", [(P["piippu_va"] + P["piippu_oy"]) / 2 + [0, .5, -.4]], [(.8 * lev / 7, .8, 2.4 * lev / 7)], se)
    N.valo(o.s, tuple((a + c) / 2 + [0, -.3, 0]), tuple(a + [0, -5, -1]), 120, 1.2, (1.0, .56, .20), "Ikkunan kajo").visible_glossy = False
    return P


def _hetket(o, a=.06, b=.86):
    return np.linspace(o.t0 + a * (o.t1 - o.t0), o.t0 + b * (o.t1 - o.t0), 8)


def x01(o):
    """Lasi ulkoa: hänen kasvonsa huurun takana, sormi piirtää taloa."""
    _yo(o)
    vi = talo_viivat(_hetket(o), talo_kulmat((-.06, -.04)))
    bus = BussinSisus(o, lasi=dict(huuru=.95, piirros=vi, sakeus=.25), sisa=1.5)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    h_e = istu_ikkunaan(o, h, bus)
    s = piirtaa(o, h, h_e, bus.lasi)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .5})
    print("vara", s.vara, "virhe", s.virhe)
    v = N.valo(o.s, tuple(bus.lasi.M((.7, 1.6, .6))), tuple(bus.lasi.M((-.1, -.4, 0))), 7, .5, (.62, .76, 1.0), "Ulkovalo")
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k, g = bus.lasi.M((-.02, .80, -.04)), bus.lasi.M((-.10, 0, -.01))
    o.kamera(lambda t, i: (k, g, 34), 5.6, lambda t, i: bus.lasi.M((-.05, -.06, 0)), keinu=.3)


def x02(o):
    """Lasi sisältä: valmis piirros, ja oikea talo osuu viivojen sisään."""
    _yo(o)
    bus0 = PY._maail((0, 0, -.25), 0)
    k = bus0((.10, .30, 1.60))
    P = _sijaistalo(o, 2.8, 24.0)
    # sama lasi kuin sisuksessa: kulmat lasketaan ennen rakentamista apulasilla
    apu = Huurulasi(o, (BussinSisus.IKKUNA_X, 1.235, 1.62 - .25), BussinSisus.LASI)
    ku = sovita(apu.lasin_tasoon(k, P))
    bpy.data.objects.remove(apu.ob)
    o.paivitykset.remove(apu.paivita)
    vi = talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.5, 8), ku, kasi=.45, lev=.0085)
    bus = BussinSisus(o, lasi=dict(huuru=.95, piirros=vi, pisaroita=3), sisa=.55)
    g = bus.lasi.M((*[(ku["seina_va"] + ku["seina_oy"])[0] / 2], 0, .02))
    o.kamera(lambda t, i: (k, g, 38), 11, lambda t, i: bus.lasi.M((0, 0, 0)), keinu=0)


def x03(o):
    """Piirros haihtuu reunoilta sisään, viimeisenä ovi."""
    _yo(o)
    _sijaistalo(o, 9, 40)
    vi = talo_viivat(np.linspace(o.t0 - 5, o.t0 - .6, 8), talo_kulmat((0, -.05)))
    bus = BussinSisus(o, lasi=dict(huuru=.10, hengitys=[(o.t0 - 6, (0, -.02), .30, 60)], piirros=vi, haihtuu=(o.t0 + .3, .84 * (o.t1 - o.t0), .34)), sisa=.55)
    k, g = bus.lasi.M((-.10, -.62, .05)), bus.lasi.M((0, 0, -.03))
    o.kamera(lambda t, i: (k, g, 34), 8, None, keinu=.3)


def x04(o):
    """Bussin sisus: hän ikkunapaikalla, nappi syttyy ja näyttö vaihtuu."""
    _yo(o)
    _sijaistalo(o, 7, 26)
    ts = o.t0 + .4 * (o.t1 - o.t0)
    vi = talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.2, 8), talo_kulmat((.10, -.04)))
    bus = BussinSisus(o, lasi=dict(huuru=.9, piirros=vi), stop=lambda t: float(t >= ts), teksti=lambda t: ("SEURAAVA", "ÄIJÖLÄ") if t >= ts else ("7 KOLI", ""), sisa=.8)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = istu_ikkunaan(o, h, bus, kaanny=.45)
    e.katso(PY._kohde(bus.lasi.M((.2, 2.0, -.05))), .8)
    DE.nayttele(o, h, e, .3, kangas=False)
    k, g = bus.M((-.78, -.86, 1.74)), bus.M((.62, .42, 1.62))
    o.kamera(lambda t, i: (k, g, 22), 5.6, lambda t, i: h.P["head"][i], keinu=.4)


def x05(o):
    """Käsi ja kasvot läheltä lasin vierestä: hengitys huurtaa lasin, ja sormi piirtää siihen."""
    _yo(o)
    _sijaistalo(o, 3, 30)
    vi = talo_viivat(_hetket(o, .25, .95), talo_kulmat((-.06, -.04)))
    bus = BussinSisus(o, lasi=dict(huuru=.12, hengitys=[(o.t0 + .1, (-.05, -.02), .24, 9)], piirros=vi, sakeus=.4))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    piirtaa(o, h, istu_ikkunaan(o, h, bus), bus.lasi, paino=lambda t: S_(t, o.t0 - .3, o.t0 + .6))
    k, g = bus.lasi.M((.30, -.20, .04)), bus.lasi.M((-.10, -.075, -.02))
    o.kamera(lambda t, i: (k, g, 28), 5.6, lambda t, i: bus.lasi.M((-.06, -.03, -.04)), keinu=.3)


LISTA = [("x01", T("muisto_klarinetti"), x01), ("x05", T("muisto_klarinetti"), x05), ("x03", T("muisto_pysahtyy"), x03), ("x02", T("T_syoksy"), x02), ("x04", T("T_paisutus"), x04)]


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    return [(n, r(a), r(a) + 4.0, f) for n, a, f in LISTA]
