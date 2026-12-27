"""Kullervon kotitalo Kolin rannalla kevätyössä (aallot 4 ja 5): ovi, joka halkeilee ja aukeaa, ovenpieli, johon on kaiverrettu nimi, ikkunat, katon lumi, räystään pisarat ja postilaatikko.
Koneisto, ei kohtauksia: hetket ja kirkkaudet annetaan funktioina ajasta. Akselit talon omat: x julkisivua pitkin oikealle, -y pihalle, z ylös; origo maassa oven kohdalla. Talo.M(p) vie ne maailmaan.
.venv/Scripts/python.exe elokuva/talo.py = palan lennon koe ilman Blenderiä."""
import math
import os
import sys
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
_L = np.random.default_rng(77).random((256, 256))

# ---------- mitat (m) ----------
LAT = .64                                                                             # kuistin ja huoneiden lattia maasta
NOUSU, ETENEMA = .16, .28                                                             # rappuset: kolme askelmaa ja lattia
X0, X1, SYV = -4.0, 5.0, 6.5                                                          # talon päädyt ja syvyys
RAY_Z, KALT, ULKO = 3.52, math.radians(36), .55                                       # räystään korkeus, katon kaltevuus, räystään ulottuma
KU_X, KU_Y = 1.25, 1.40                                                               # kuisti: puolileveys ja syvyys
KAT_X, KAT_Y, KAT_Z0, KAT_Z1 = 1.50, 1.80, 3.22, 2.84                                 # kuistin katos: puolileveys, etureuna, korkeus seinällä ja reunassa
OVI_L, OVI_K, OVI_Y = .95, 2.05, .030                                                 # oven leveys, korkeus ja etupinnan paikka
PIELI_X, PIELI_L, PIELI_P = .5375, .145, .036                                         # ovenpielen lauta: keskikohta, leveys, paksuus
PIELI_Y = -.046                                                                       # laudan etupinta
PALA_Z = (.745, 1.215)                                                                # irtoavan palan ala- ja yläreuna lattiasta
IKKUNAT = {"iso": (2.62, 1.50, 1.16, 1.42), "vasen": (-2.55, .98, 1.16, 1.42)}         # keskikohta x, leveys, korkeus, alareuna maasta
PAATY = (2.7, .98, 1.16, 1.42)                                                        # oikean päädyn ikkuna: y, leveys, korkeus, alareuna
TIPPA_XY = (1.10, -KAT_Y - .015)                                                      # pisaran paikka katoksen räystäällä: rappusten vieressä


def S01(x, a, b):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def arvo(x, y, koko, n=3, siemen=0):
    """Pehmeä arvokohina -1..1."""
    out, a, s = 0.0, 1.0, 0.0
    for k in range(n):
        u, v = np.asarray(x, float) / koko * 2 ** k + 13.7 * (siemen + k), np.asarray(y, float) / koko * 2 ** k + 7.1 * (siemen + 2 * k)
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        g = lambda p, q: _L[p % 256, q % 256]
        out = out + a * ((g(i, j) * (1 - fu) + g(i + 1, j) * fu) * (1 - fv) + (g(i, j + 1) * (1 - fu) + g(i + 1, j + 1) * fu) * fv)
        s += a
        a *= .5
    return 2 * out / s - 1


# ---------- pihan muoto ----------

LATAKKO = (TIPPA_XY[0] + .02, TIPPA_XY[1] - .03, .38, .33)                             # keskikohta ja puoliakselit


def maan_korkeus(x, y):
    """Kevätpihan pinta: laikkuinen painunut hanki, sula polku ovelta pihalle, räystään alla sula juova. Palauttaa (z, lumen määrä 0..1)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = arvo(x, y, 2.6, 4, 3)
    m = S01(k + .30, -.10, .22)
    polku = np.exp(-((x - .25 * np.sin(y * .7)) / .80) ** 2) * S01(-y, 1.2, 2.2)
    m = m * (1 - .92 * polku)
    lahi = np.exp(-((y + .62) / .16) ** 2) * (np.abs(x) > KU_X)                         # räystään tippuma juova
    m = np.clip(m * (1 - .55 * lahi), 0, 1)
    vier = S01(x, 1.22, 1.34) * (1 - S01(x, 2.4, 3.0)) * S01(-y, .05, .25) * (1 - S01(-y, 1.2, 1.7))     # kuistin kylkeen jäänyt kinos: pala putoaa siihen
    m = np.maximum(m, vier)
    q = np.hypot((x - LATAKKO[0]) / LATAKKO[2], (y - LATAKKO[1]) / LATAKKO[3])
    la = 1 - S01(q, .75, 1.25)
    m = m * (1 - la)
    z = m * (.115 + .05 * arvo(x, y, .9, 3, 9)) + .012 * arvo(x, y, .35, 3, 5) + .05 * vier - .045 * la
    return z, m


# ---------- ovenpielen pala: jäykkä kappale ----------

PALA_ALKU = dict(v=(-.057, -4.414, 1.441), w=(6.82, -.83, -1.894))                       # haettu 300 heitosta: pala lentää rappusten yli ovesta tulevaan valokaistaan ja jää lumeen nimi ylöspäin ja luettavaksi pihalta


def palan_lento(v, w, T=3.2, dt=1 / 3000, joka=25):
    """Laudanpala irtoaa, osuu kuistiin, kaatuu reunan yli ja jää lumeen. Palauttaa (askel, paikat (n, 3), kierrot (n, 3, 3)) talon akseleissa."""
    a = np.array([PIELI_L, PIELI_P, PALA_Z[1] - PALA_Z[0]])
    c = np.array([PIELI_X, PIELI_Y + PIELI_P / 2 - .012, LAT + sum(PALA_Z) / 2])
    ma = 620 * a.prod()
    I = ma / 12 * np.array([a[1] ** 2 + a[2] ** 2, a[0] ** 2 + a[2] ** 2, a[0] ** 2 + a[1] ** 2])
    G = np.stack(np.meshgrid(np.linspace(-.5, .5, 4), (-.5, .5), np.linspace(-.5, .5, 13), indexing="ij"), -1).reshape(-1, 3) * a
    R, v, w = np.eye(3), np.array(v, float), np.array(w, float)
    P_, R_ = [c.copy()], [R.copy()]
    n = int(T / dt)
    for i in range(n):
        q = G @ R.T
        p = q + c
        u = v + np.cross(w, q)
        F = np.zeros_like(p)
        # kuisti: laatikko, josta työnnytään lyhintä tietä ulos
        dz, dx, dy = LAT - p[:, 2], KU_X - p[:, 0], p[:, 1] + KU_Y
        s = (dz > 0) & (dx > 0) & (dy > 0)
        for j in np.nonzero(s)[0]:
            e = int(np.argmin((dz[j], dx[j], dy[j])))
            no = np.array([(0, 0, 1.0), (1.0, 0, 0), (0, -1.0, 0)][e])
            d = (dz[j], dx[j], dy[j])[e]
            fn = max(0.0, 16000 * d - 16.0 * (u[j] @ no))
            t = u[j] - no * (u[j] @ no)
            F[j] += no * fn - t * min(3.0, .45 * fn / (np.linalg.norm(t) + 1e-6))
        # hanki: pehmeä, vaimentaa eikä palauta
        m = LUMI_Z - p[:, 2]
        s = (m > 0) & ((p[:, 0] > KU_X - .02) | (p[:, 1] < -KU_Y - 3 * ETENEMA))              # kinos kuistin vieressä ja piha rappusten edessä
        F[s, 2] += np.maximum(0, 190 * m[s] - 2.6 * u[s, 2])
        F[s, :2] -= 1.5 * u[s, :2]
        # seinä
        m = p[:, 1] - (PIELI_Y + .004)
        s = m > 0
        if i > 200:
            F[s, 1] -= np.maximum(0, 1500 * m[s] + 4 * u[s, 1])
        v = v + (F.sum(0) / ma - [0, 0, 9.81]) * dt
        L = np.cross(q, F).sum(0)
        w = w + R @ ((R.T @ L) / I) * dt
        w *= 1 - .15 * dt
        c = c + v * dt
        k = np.linalg.norm(w)
        if k > 1e-6:
            x, y, z = w / k
            K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
            R = (np.eye(3) + math.sin(k * dt) * K + (1 - math.cos(k * dt)) * K @ K) @ R
            if i % 50 == 0:
                U, _, V = np.linalg.svd(R)
                R = U @ V
        if (i + 1) % joka == 0:
            P_.append(c.copy()); R_.append(R.copy())
    return dt * joka, np.array(P_), np.array(R_)


LUMI_Z = .162                                                                         # kinoksen pinta kuistin vieressä

if __name__ == "__main__":
    d_, P_, R_ = palan_lento(**PALA_ALKU)
    print("kinos", maan_korkeus(*P_[-1][:2])[0].round(3), "pala", P_[-1].round(3), "kasvot ylös", -R_[-1][2, 1].round(3), "lepo", round(d_ * (len(P_) - (np.abs(P_ - P_[-1]).max(1)[::-1] > .003).argmax()), 2), "s")
    sys.exit()

import bpy  # noqa: E402

import demo as DE  # noqa: E402
import hahmo as H  # noqa: E402
import metsa as ME  # noqa: E402
import nayttamo as N  # noqa: E402
import paikat as Q  # noqa: E402
import pinta as PP  # noqa: E402
import pysakki as PY  # noqa: E402
import tuisku as TS  # noqa: E402
from otos import T  # noqa: E402
from solmut import uusi  # noqa: E402

ajassa = lambda f: f if callable(f) else (lambda t: f)
LAMMIN, KULTA = (1.0, .60, .27), (1.0, .56, .17)
LANKUT = [(118, 328), (328, 543), (543, 762), (762, 973), (973, 1190), (1190, 1411), (1411, 1627), (1627, 1838)]      # valokuvan lankut, px / 1932


# ---------- puu: jokainen lauta saa oman kohtansa valokuvatusta lankusta ----------

class Laudat:
    """Kerää laudat ja tekee niistä yhden kappaleen. Syy kulkee laudan pisintä sivua pitkin. syy = (poikki, paksuus, pitkin) m, lankku = kohta valokuvassa."""
    def __init__(self, nimi, mat, isa=None, viiste=.004, siemen=0):
        self.nimi, self.mat, self.isa, self.viiste, self.r, self.osat = nimi, mat, isa, viiste, np.random.default_rng(siemen), []

    def lisaa(self, k, koko, R=None, yla=None, syy=None):
        koko = np.asarray(koko, float)
        P = Q._K * koko
        j = int(np.argmax(koko)) if syy is None else syy
        muut = [q for q in range(3) if q != j]
        muut.sort(key=lambda q: -koko[q])
        U = P[:, [*muut, j]]
        if yla is not None:                                                            # vino yläpää: lisäkorkeus vasemmalla ja oikealla
            P[Q._K[:, 2] > 0, 2] += np.where(Q._K[Q._K[:, 2] > 0, 0] < 0, yla[0], yla[1])
        la = LANKUT[self.r.integers(8)]
        u = (la[0] + la[1]) / 2 / 1932 + U[:, 0] / max(koko[muut[0]], .05) * (la[1] - la[0]) / 1932 * .80
        w = np.stack([u, U[:, 2] / 1.45 + self.r.random() + U[:, 1] * .7, np.zeros(8)], 1)
        U = U + self.r.uniform(0, 40, 3)
        self.osat.append(((P @ np.asarray(R).T if R is not None else P) + np.asarray(k, float), U, w, self.r.random()))
        return self

    def valmis(self):
        n = len(self.osat)
        V, U, W = (np.concatenate([o[i] for o in self.osat]) for i in range(3))
        F = (Q._KF[None] + np.arange(n)[:, None, None] * 8).reshape(-1, 4)
        ob = Q.verkko(self.nimi, V, F, self.mat, dict(syy=U, lankku=W, sat=np.repeat([o[3] for o in self.osat], 8)))
        if self.viiste:
            b = ob.modifiers.new("Viiste", "BEVEL")
            b.width, b.segments, b.limit_method = self.viiste, 2, "ANGLE"
        ob.parent = self.isa
        return ob


def _puu(s, maali, puu, kulunut=.35, marka=.5, valokuva=True, lika=.5, maalattu=None):
    """Maalattu vanha puu: maali on lohkeillut syiden suuntaan, alla harmaantunut puu. Palauttaa (väri, karheus, korkeus, maalin peitto)."""
    q, sat = s.attr("syy"), s.attr("sat", "Fac")
    g = s.kohina(s.v("MULTIPLY", q, (75, 75, 2.4)), 1.0, 6, .62)
    iso = s.kohina(s.v("MULTIPLY", q, (12, 12, 1.1)), 1.0, 5, .62)
    if valokuva:
        k = bpy.data.images.load(str(Q.PIN / "weathered_planks" / "diff.jpg"), check_existing=True)
        ku = s.n("ShaderNodeTexImage", {"Vector": s.attr("lankku")}, "Color", image=k)
        L = s.n("ShaderNodeSeparateColor", {"Color": ku}, "Red")                                          # valokuvan syyt, oksat ja naarmut
        L = s.m("ADD", s.m("MULTIPLY", s.m("POWER", L, .45), .9), s.m("MULTIPLY", s.m("SUBTRACT", g, .5), .35))
    else:
        L = s.m("ADD", .42, s.m("MULTIPLY", s.m("SUBTRACT", g, .5), 1.0))
    pv = s.v("SCALE", puu, sk=s.ala(L, .15, .85, .42, 1.55))
    kynnys = s.m("ADD", s.m("ADD", s.m("MULTIPLY", iso, .75), s.m("MULTIPLY", L, .55)), s.m("MULTIPLY", s.m("SUBTRACT", sat, .5), .10))
    raja = .92 - .42 * kulunut
    peit = s.m("SUBTRACT", 1, s.ala(kynnys, raja, raja + .035))
    if maalattu is not None:
        peit = s.m("MULTIPLY", peit, maalattu)
    mv = s.v("SCALE", maali, sk=s.m("MULTIPLY", s.ala(L, .15, .8, .62, 1.22), s.ala(sat, 0, 1, .80, 1.15)))
    v = s.vari(peit, pv, mv)
    Pz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Position")}).outputs[2]
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    va = s.ala(s.kohina(s.v("MULTIPLY", P, (5.0, 5.0, .55)), 1.0, 5, .6), .42, .72)                        # valumajäljet
    v = s.vari(s.m("MULTIPLY", va, lika), v, s.v("MULTIPLY", v, (.42, .40, .40)))
    ma = s.m("MULTIPLY", s.ala(s.kohina(s.v("MULTIPLY", P, (2.2, 2.2, .7)), 1.0, 5, .6), .40, .60), marka)
    v = s.vari(ma, v, s.v("MULTIPLY", v, (.58, .58, .60)))
    ro = s.m("SUBTRACT", s.m("ADD", .52, s.m("MULTIPLY", s.m("SUBTRACT", 1, peit), .22)), s.m("MULTIPLY", ma, .34))
    ko = s.m("ADD", s.m("MULTIPLY", L, .7), s.m("MULTIPLY", peit, .35))
    return v, ro, ko, peit


def m_puu(nimi, maali, puu=(.17, .145, .12), kuoppa=.5, **k):
    m, s, ul = uusi(nimi)
    v, ro, ko, _ = _puu(s, maali, puu, **k)
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Normal": s.kuoppa(ko, kuoppa, .0025)}).outputs[0], ul.inputs[0])
    return m


# ---------- veitsellä vedetyt merkit ----------

_KIR = {"K": [(0, 0, 0, 1), (.85, 1, 0, .43), (.22, .57, .9, 0)], "U": [(0, 1, .03, .22), (.03, .22, .38, 0), (.38, 0, .78, .2), (.78, .2, .8, 1)], "L": [(0, 1, 0, 0), (0, 0, .72, .03)],
        "E": [(0, 0, 0, 1), (0, 1, .74, .98), (0, .52, .58, .54), (0, 0, .76, .02)], "R": [(0, 0, 0, 1), (0, 1, .7, .86), (.7, .86, .68, .6), (.68, .6, 0, .47), (.2, .48, .82, 0)],
        "V": [(0, 1, .4, 0), (.4, 0, .82, 1)], "O": [(.38, 1, .02, .62), (.02, .62, .08, .2), (.08, .2, .42, 0), (.42, 0, .8, .3), (.8, .3, .76, .75), (.76, .75, .38, 1)],
        "A": [(0, 0, .42, 1), (.42, 1, .84, 0), (.17, .36, .68, .36)], "N": [(0, 0, 0, 1), (0, 1, .76, 0), (.76, 0, .76, 1)], "T": [(0, 1, .84, 1), (.42, 1, .42, 0)],
        "M": [(0, 0, 0, 1), (0, 1, .45, .3), (.45, .3, .9, 1), (.9, 1, .9, 0)],
        "3": [(.05, .95, .65, 1), (.65, 1, .3, .58), (.3, .58, .7, .35), (.7, .35, .5, .02), (.5, .02, 0, .08)], "4": [(.5, 1, 0, .35), (0, .35, .8, .38), (.55, .62, .52, 0)],
        "5": [(.7, 1, .12, .98), (.12, .98, .08, .58), (.08, .58, .6, .55), (.6, .55, .66, .2), (.66, .2, .35, 0), (.35, 0, 0, .1)], "6": [(.6, 1, .1, .5), (.1, .5, .08, .15), (.08, .15, .4, 0), (.4, 0, .68, .2), (.68, .2, .5, .5), (.5, .5, .1, .4)]}


def _vedot(teksti, x0, z0, lev, kor, vali, r=None, horju=0.0):
    """Kirjainten vedot janoina (x, z, x, z)."""
    out = []
    for i, c in enumerate(teksti):
        h = r.normal(0, horju, 4) if r is not None else np.zeros(4)
        k, l, ka = kor * (1 + h[0]), lev * (1 + h[1]), h[2] * .8
        for a, b, c_, d in _KIR.get(c, []):
            f = lambda x, y: (x0 + i * vali + x * l + ka * y * k, z0 + h[3] * kor * .6 + y * k)
            p, q = np.array(f(a, b)), np.array(f(c_, d))
            if r is not None:                                                          # veitsi luistaa hieman yli
                e = (q - p) / (np.linalg.norm(q - p) + 1e-9)
                p, q = p - e * abs(r.normal(0, horju)) * kor * .5, q + e * abs(r.normal(0, horju)) * kor * .9
            out.append((*p, *q))
    return out


def _piirra(K, ala, janat, leveys, teho=1.0, terava=True):
    """Janat kuvaan K (H, W): terava = veitsen V-ura, muuten tasainen viiva."""
    H_, W_ = K.shape
    x0, x1, z0, z1 = ala
    px = (x1 - x0) / W_
    for a, b, c, d in janat:
        A, B = np.array([(a - x0) / px, (b - z0) / px]), np.array([(c - x0) / px, (d - z0) / px])
        r = leveys / px + 2
        i0, i1 = int(max(0, min(A[0], B[0]) - r)), int(min(W_, max(A[0], B[0]) + r + 1))
        j0, j1 = int(max(0, min(A[1], B[1]) - r)), int(min(H_, max(A[1], B[1]) + r + 1))
        if i1 <= i0 or j1 <= j0:
            continue
        X, Y = np.meshgrid(np.arange(i0, i1) + .5, np.arange(j0, j1) + .5)
        D = B - A
        t = np.clip(((X - A[0]) * D[0] + (Y - A[1]) * D[1]) / (D @ D + 1e-9), 0, 1)
        e = np.hypot(X - A[0] - t * D[0], Y - A[1] - t * D[1]) * px
        w = leveys / 2 * (np.minimum(1, .45 + 2.6 * np.minimum(t, 1 - t)) if terava else 1)
        m = np.clip(1 - e / w, 0, 1) if terava else np.clip((w - e) / px + .5, 0, 1)
        np.maximum(K[j0:j1, i0:i1], m * teho, out=K[j0:j1, i0:i1])


def _kuva(nimi, kanavat):
    H_, W_ = kanavat[0].shape
    im = bpy.data.images.new(nimi, W_, H_, float_buffer=True, is_data=True)
    a = np.ones((H_, W_, 4), np.float32)
    for i, k in enumerate(kanavat):
        a[..., i] = k
    im.pixels.foreach_set(a.ravel())
    im.pack()
    return im


def _kuvasta(s, im, x, z, ala):
    x0, x1, z0, z1 = ala
    uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("SUBTRACT", x, x0), x1 - x0), "Y": s.m("DIVIDE", s.m("SUBTRACT", z, z0), z1 - z0)})
    return s.n("ShaderNodeSeparateColor", {"Color": s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=im, extension="CLIP")})


# ---------- ovenpieli ----------

PIELI_ALA = (-PIELI_L / 2, PIELI_L / 2, .70, 1.27)
NIMI_Z, NIMI_K = 1.104, .023


def _pielen_merkit():
    """Vanha nimi KULLERVO pienenä puukolla kaiverrettuna: R = uran syvyys."""
    px = .00016
    W, H_ = int(PIELI_L / px), int((PIELI_ALA[3] - PIELI_ALA[2]) / px)
    ura, r = np.zeros((H_, W), np.float32), np.random.default_rng(12)
    _piirra(ura, PIELI_ALA, _vedot("KULLERVO", -.041, NIMI_Z, .0078, NIMI_K, .0104, r, .06), .0021)
    return _kuva("Pielen merkit", (ura, np.zeros_like(ura), np.zeros_like(ura)))


def m_pieli(ehja=False):
    """Vaalea kulunut lauta: maali on hioutunut pois siitä, mihin käsi on osunut, ja peittää nimen osittain. tuore = murtopinta."""
    m, s, ul = uusi("Ovenpieli")
    q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("paikka")})
    x, z = q.outputs[0], q.outputs[2]
    kasi = s.m("ADD", s.ala(z, 1.28, 1.62), s.m("SUBTRACT", 1, s.ala(z, .30, .62)), raja=True)
    v, ro, ko, pe = _puu(s, (.50, .48, .43), (.33, .255, .175), kulunut=.05 if ehja else .42, marka=.05 if ehja else .18, lika=.05 if ehja else .25, maalattu=None if ehja else kasi)
    et = s.m("LESS_THAN", q.outputs[1], .003)                                                           # vain etupinta on kaiverrettu
    k = _kuvasta(s, _pielen_merkit(), x, z, PIELI_ALA)
    ura = s.m("MULTIPLY", k.outputs[0], et)
    yli = s.ala(s.kohina(s.v("MULTIPLY", s.attr("paikka"), (60, 1, 34)), 1.0, 4, .6), .44, .54)            # vanha maali on täyttänyt uran paikoin
    ura = s.m("MULTIPLY", ura, s.m("SUBTRACT", 1, s.m("MULTIPLY", yli, .0 if ehja else .68)))
    v = s.vari(s.ala(ura, .05, .55, 0, .80), v, (.050, .034, .022))                                      # vuosien lika urassa
    tu = s.attr("tuore", "Fac")
    g = s.kohina(s.v("MULTIPLY", s.attr("paikka"), (420, 420, 16)), 1.0, 5, .7)
    v = s.vari(tu, v, s.vari(s.ala(g, .3, .7), (.34, .19, .085), (.72, .50, .29)))
    ko = s.m("ADD", s.m("SUBTRACT", s.m("MULTIPLY", ko, .5), s.m("MULTIPLY", ura, 2.2)), s.m("MULTIPLY", s.m("MULTIPLY", g, tu), 2.0))
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("MAXIMUM", ro, s.m("MULTIPLY", tu, .8)), "Specular IOR Level": .4, "Normal": s.kuoppa(ko, .8, .0016)}).outputs[0], ul.inputs[0])
    return m


def _murto(k):
    """Murtolinjan korkeus laudan kohdassa (x, y): puu katkeaa säleiksi syitä pitkin. k = 0 alempi, 1 ylempi."""
    z0 = (PALA_Z[0] + .008, PALA_Z[1] - .004)[k]
    def f(x, y):
        a = arvo(x, y * .5, .016, 2, 31 + k) * .017 + arvo(x, y, .0055, 2, 41 + k) * .012 + (x / PIELI_L) * (.035, -.030)[k]
        t = np.maximum(0, arvo(x, y * .3, .010, 1, 55 + k) - .45) * (.055, -.05)[k]                      # pitkät säleet
        return z0 + a + t
    return f


def _pielen_osa(nimi, ala, yla, mat, keski=0.0):
    """Laudan osa kahden pinnan välissä. ala, yla: luku tai f(x, y). Origo laudan keskilinjalla korkeudella keski."""
    F = lambda q: q if callable(q) else (lambda x, y: np.full(np.shape(x), float(q)))
    a, b, nx, ny, nz = F(ala), F(yla), 36, 9, 16
    L, P, c = PIELI_L / 2, PIELI_P / 2, .0035
    x, y = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)
    reu = np.concatenate([np.stack([x * (L - c), np.full(nx, -P)], 1), np.stack([np.full(ny, L), y * (P - c)], 1), np.stack([-x * (L - c), np.full(nx, P)], 1), np.stack([np.full(ny, -L), -y * (P - c)], 1)])
    n, u = len(reu), np.linspace(0, 1, nz)[:, None]
    za, zb = a(reu[:, 0], reu[:, 1]), b(reu[:, 0], reu[:, 1])
    V = np.stack([np.broadcast_to(reu[:, 0], (nz, n)), np.broadcast_to(reu[:, 1], (nz, n)), za + (zb - za) * u], -1).reshape(-1, 3)
    i, j = np.arange(nz - 1)[:, None] * n + np.arange(n), np.arange(nz - 1)[:, None] * n + (np.arange(n) + 1) % n
    T_ = [np.stack([i, j, j + n, i + n], -1).reshape(-1, 4)]
    VV, tu, k0 = [V], [np.zeros(len(V))], len(V)
    X, Y = np.meshgrid(x * L * .9995, y * P * .9995, indexing="ij")
    id_ = np.arange(nx * ny).reshape(nx, ny)
    for f, sg in ((a, -1), (b, 1)):
        VV.append(np.stack([X, Y, f(X, Y)], -1).reshape(-1, 3)); tu.append(np.ones(nx * ny))
        q = np.stack([id_[:-1, :-1], id_[1:, :-1], id_[1:, 1:], id_[:-1, 1:]], -1).reshape(-1, 4) + k0
        T_.append(q if sg > 0 else q[:, ::-1]); k0 += nx * ny
    V, tu = np.concatenate(VV), np.concatenate(tu)
    pa = V + [0, P, 0]                                                                 # etupinta y = 0
    la = LANKUT[3]
    lank = np.stack([(la[0] + la[1]) / 2 / 1932 + V[:, 0] / PIELI_L * (la[1] - la[0]) / 1932 * .8, V[:, 2] / 1.45 + .13 + V[:, 1] * .7, 0 * V[:, 0]], 1)
    return Q.verkko(nimi, V - [0, 0, keski], np.concatenate(T_), mat, dict(paikka=pa, syy=V + [3.0, 5.0, 7.0], lankku=lank, tuore=tu, sat=np.full(len(V), .5)))


# ---------- ovi ja sen halkeamat ----------

class Puuhalkeamat:
    """Ovilevyn halkeamat: kulkevat syitä pitkin, hyppäävät välillä syyltä toiselle ja haarautuvat terävässä kulmassa. s = etäisyys / puolileveys, synty = hetki, w = puolileveys, paljas = lohjennut maali."""
    PX, N = .0012, 3                                                                  # N: päähaaroja iskua kohti ylös ja alas

    def __init__(self, siemen=0):
        self.W, self.H = int(OVI_L / self.PX), int(OVI_K / self.PX)
        z = lambda x: np.full((self.H, self.W), x, np.float32)
        self.s, self.synty, self.w, self.paljas = z(4.0), z(1e6), z(0.0), z(0.0)
        self.r, self.polut, self.keskukset = np.random.default_rng(siemen), [], []

    def _ikkuna(self, p, q, r):
        c = lambda a: ((a[0] + OVI_L / 2) / self.PX, a[1] / self.PX)
        A, B = np.array(c(p)), np.array(c(q))
        i0, i1 = int(max(0, min(A[0], B[0]) - r / self.PX)), int(min(self.W, max(A[0], B[0]) + r / self.PX + 1))
        j0, j1 = int(max(0, min(A[1], B[1]) - r / self.PX)), int(min(self.H, max(A[1], B[1]) + r / self.PX + 1))
        if i1 <= i0 or j1 <= j0:
            return None
        X, Y = np.meshgrid(np.arange(i0, i1) + .5, np.arange(j0, j1) + .5)
        D = B - A
        u = np.clip(((X - A[0]) * D[0] + (Y - A[1]) * D[1]) / (D @ D + 1e-9), 0, 1)
        return (slice(j0, j1), slice(i0, i1)), u, np.hypot(X - A[0] - u * D[0], Y - A[1] - u * D[1]) * self.PX

    def _jana(self, p, q, wa, wb, ta, tb):
        x = self._ikkuna(p, q, max(wa, wb) * 4 + .004)
        if x is None:
            return
        o, u, e = x
        w = np.maximum(wa + (wb - wa) * u, 2e-4)
        d_uusi, d_vanha = w - e, self.w[o] * (1 - self.s[o])                             # voittaa se, jonka raossa ollaan syvemmällä
        t = ta + (tb - ta) * u
        m = (d_uusi > d_vanha) & (e / w < 4)
        for K, v in ((self.s, e / w), (self.synty, t), (self.w, w)):
            K[o] = np.where(m, v, K[o])

    def halkeama(self, x, z, su, L, w, t, nopeus, taso=0, a=0.0):
        r, p, k, v, polku = self.r, np.array([x, z]), 0.0, a, []
        while k < L:
            st = .011 * r.uniform(.6, 1.5)
            v += r.normal(0, .10) - v * .22
            q = p + np.array([math.sin(v), su * math.cos(v)]) * st
            if r.random() < .085:                                                      # hyppy viereiseen syyhyn
                q = p + np.array([r.choice([-1, 1]) * r.uniform(.003, .010), su * r.uniform(.006, .016)])
            q[0] = np.clip(q[0], -OVI_L / 2 + .012, OVI_L / 2 - .012)
            if not .015 < q[1] < OVI_K - .015:
                break
            f0, f1 = max(0, 1 - k / L), max(0, 1 - (k + st) / L)
            tb = t + st / nopeus
            g = lambda f: w * f ** .7 * (.75 + .5 * r.random())
            self._jana(p, q, g(f0), g(f1), t, tb)
            polku.append((*q, w * f1 ** .7, tb))
            if taso < 3 and r.random() < .075:
                self.halkeama(*q, su, (L - k) * r.uniform(.25, .7), w * f1 * r.uniform(.22, .6), tb, nopeus, taso + 1, r.choice([-1, 1]) * r.uniform(.25, .75))
            p, t, k = q, tb, k + st
        self.polut.append((taso, np.array(polku)))

    def isku(self, t, kohta, voima=1.0):
        r, (x, z) = self.r, kohta
        for su, n, pi in ((1, self.N, 1.0), (-1, self.N, .72)):
            for i in range(n):
                L = voima * pi * r.uniform(.55, 1.0) * (.95 if i == 0 else .48)
                self.halkeama(x + (r.normal(0, .006) if i == 0 else r.normal(0, .045)), z + r.normal(0, .015), su, L, voima * (.0050 if i == 0 else .0021) * r.uniform(.8, 1.2), t, L / r.uniform(.11, .28))
        for i in range(7):                                                             # iskukohta murskautuu myös poikki syiden
            a, L = r.uniform(0, 6.28), voima * r.uniform(.02, .055)
            p = np.array([x, z])
            for j in range(4):
                q = p + L / 4 * np.array([math.cos(a + r.normal(0, .5)) * 1.3, math.sin(a + r.normal(0, .5))])
                self._jana(p, q, .0022 * voima * (1 - j / 4) + 3e-4, .0022 * voima * (1 - (j + 1) / 4) + 2e-4, t, t + .02)
                p = q
        self.lohkea((x, z - .035 * voima), (x, z + .04 * voima), .030 * voima, t)
        self.keskukset.append((t, x, z + .12 * voima, voima))

    def lohkea(self, p, q, r, t):
        """Maali lohkeaa pois rosoiselta alueelta."""
        x = self._ikkuna(p, q, r * 1.6)
        if x is None:
            return
        o, u, e = x
        X, Y = np.meshgrid(np.arange(o[1].start, o[1].stop) * self.PX, np.arange(o[0].start, o[0].stop) * self.PX)
        m = np.clip((r * (1 + .55 * (1.1 * arvo(X, Y * .10, .0045, 2, 3) + .7 * arvo(X, Y * .2, .016, 2, 5))) - e) / .002, 0, 1)
        self.synty[o] = np.where((m > .02) & (self.synty[o] > 1e5), t, self.synty[o])
        self.paljas[o] = np.maximum(self.paljas[o], m)

    def kuvat(self, t0):
        """R = s / 4, G = hetki alusta (s), B = puolileveys / 2 cm; toinen kuva: paljas."""
        sy = self.synty.copy()
        for _ in range(5):                                                               # hetki jatkuu raon ulkopuolelle, jottei kuvan suodatus katko ohuita viivoja
            tyh = sy > 1e5
            na = np.minimum.reduce([np.roll(sy, 1, 0), np.roll(sy, -1, 0), np.roll(sy, 1, 1), np.roll(sy, -1, 1)])
            sy = np.where(tyh, na, sy)
        sy = np.where(sy > 1e5, 1e4, sy - t0)
        return _kuva("Oven halkeamat", (self.s / 4, sy, np.where(self.w > 0, self.w, .02) / .02)), _kuva("Oven lohkeamat", (self.paljas,) * 3)


OVI_VARI = (.030, .066, .066)                                                          # kulunut sinivihreä
KESAOVI = (.030, .125, .068)                                                           # sama ovi vastamaalattuna


def _oven_aine(hk, t0, vari=OVI_VARI, kulunut=.80):
    """Oven etupinta: vanha maali, ja railot, joiden sisällä palaa sisältä tuleva kulta. Säädöt: aika, leveys, valo."""
    m, s, ul = uusi("Ovi")
    v, ro, ko, pe = _puu(s, vari, (.20, .155, .11), kulunut=kulunut, marka=.35 if kulunut > .5 else .10, lika=.45 if kulunut > .5 else .08)
    if hk is not None:
        q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("paikka")})
        ala = (-OVI_L / 2, OVI_L / 2, 0, OVI_K)
        a, b = hk.kuvat(t0)
        k, pj = _kuvasta(s, a, q.outputs[0], q.outputs[2], ala), _kuvasta(s, b, q.outputs[0], q.outputs[2], ala)
        ika = s.m("SUBTRACT", s.arvo("aika", 0), k.outputs[1])
        au = s.m("MULTIPLY", s.m("DIVIDE", ika, .10, raja=True), s.arvo("leveys", 1.0))
        d = s.m("MULTIPLY", s.m("SUBTRACT", au, s.m("MULTIPLY", k.outputs[0], 4)), s.m("MULTIPLY", k.outputs[2], .02))      # matka raon reunasta sisään, m
        on = s.m("GREATER_THAN", ika, 0)
        P = s.attr("paikka")
        roso = s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(s.v("MULTIPLY", P, (600, 1, 60)), 1.0, 3, .6), .5), .0032)
        d = s.m("ADD", d, s.m("MULTIPLY", roso, s.ala(k.outputs[2], .02, .2)))
        rako = s.m("MULTIPLY", s.m("ADD", s.m("DIVIDE", d, .0009), .5, raja=True), on)
        syva = s.m("MULTIPLY", s.ala(d, .0009, .0030), on)
        huuli = s.m("MULTIPLY", s.m("ADD", 1, s.m("DIVIDE", d, s.m("ADD", .0004, s.m("MULTIPLY", s.ala(s.kohina(s.v("MULTIPLY", P, (170, 1, 14)), 1.0, 5, .7), .42, .72), .0075))), raja=True), on)
        huuli = s.m("MULTIPLY", s.ala(huuli, .15, .45), s.ala(k.outputs[2], .035, .12))
        pal = s.m("MAXIMUM", huuli, s.m("MULTIPLY", pj.outputs[0], on))
        g = s.kohina(s.v("MULTIPLY", P, (330, 1, 9)), 1.0, 5, .65)
        v = s.vari(pal, v, s.vari(s.ala(g, .3, .7), (.13, .085, .050), (.36, .265, .175)))                    # tuore puu maalin alta
        v = s.vari(s.m("MULTIPLY", s.m("ADD", s.m("DIVIDE", d, .0022), 1.0, raja=True), s.m("MULTIPLY", on, .85)), v, (.020, .010, .005))      # tumma reuna
        v = s.vari(rako, v, s.vari(s.ala(g, .35, .65), (.012, .006, .003), (.060, .030, .013)))
        ro = s.m("MAXIMUM", ro, s.m("MULTIPLY", pal, .8))
        ko = s.m("SUBTRACT", s.m("ADD", ko, s.m("MULTIPLY", s.m("MULTIPLY", g, pal), 1.2)), s.m("MULTIPLY", rako, 4.0))
        el = s.ala(s.kohina(s.v("MULTIPLY", P, (70, 1, 13)), 1.0, 4, .65), .36, .62, .04, 1.30)                     # valo ei ole tasainen: säleet varjostavat sitä
        em = s.m("MULTIPLY", s.m("ADD", s.m("MULTIPLY", syva, s.m("MULTIPLY", el, 3.4)), s.m("MULTIPLY", rako, .22)), s.arvo("valo", 0))
        vari = s.vari(s.ala(d, .0015, .0075), (1.0, .33, .055), (1.0, .60, .20))
    else:
        em, vari = 0.0, KULTA
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Normal": s.kuoppa(ko, .55, .0025), "Emission Color": vari, "Emission Strength": em}).outputs[0], ul.inputs[0])
    return m


class Saleet:
    """Ovesta irti repsottavat säleet: toinen pää on kiinni, toinen taipuu ulos iskusta ja jää värisemään."""
    def __init__(self, hk, mat, isa, siemen=3):
        r, self.rivit = np.random.default_rng(siemen), []
        paa = [p for t, p in hk.polut if t == 0 and len(p) > 12]
        for t, x, z, voima in hk.keskukset:
            lah = [p for p in paa if abs(p[0, 0] - x) < .15 and abs(p[0, 1] - z) < .35 and abs(p[0, 3] - t) < .1]
            for k in range(min(4, len(lah))):
                p = lah[k][r.integers(2, max(3, len(lah[k]) // 2))]
                L, w = voima * r.uniform(.11, .27), r.uniform(.007, .017)
                self.rivit.append((p[3], p[0] + r.choice([-1, 1]) * (p[2] + w * .4), p[1], r.choice([-1, 1]), L, w, r.uniform(.22, .75) * voima, r.uniform(-.5, .5), r.uniform(9, 15)))
                hk.lohkea((self.rivit[-1][1], p[1]), (self.rivit[-1][1], p[1] + self.rivit[-1][3] * L), w * .62, p[3])
        n, m = len(self.rivit), 14
        self.m, u = m, np.linspace(0, 1, m)
        F, A, W, S = [], [], [], []
        for k in range(n):
            i = np.arange(m - 1)[:, None] * 4 + np.arange(4) + k * m * 4
            j = np.arange(m - 1)[:, None] * 4 + (np.arange(4) + 1) % 4 + k * m * 4
            F.append(np.stack([i, j, j + 4, i + 4], -1).reshape(-1, 4))
            F.append(np.array([[0, 1, 2, 3]]) + k * m * 4 + (m - 1) * 4)
            A.append(np.stack([np.tile([0, .01, .01, 0], m), np.zeros(4 * m), np.repeat(u * self.rivit[k][4], 4)], 1) + r.uniform(0, 9, 3))
            S.append(np.tile([1.0, 1.0, 0, 0], m))
        self.ro = [np.random.default_rng(50 + k).normal(0, 1, (m, 2)) for k in range(n)]
        self.ob = Q.verkko("saleet", self.paikat(-1e9), np.concatenate(F), mat, dict(syy=np.concatenate(A), maalattu=np.concatenate(S))) if n else None
        if self.ob:
            self.ob.parent = isa

    def paikat(self, t):
        V, u = [], np.linspace(0, 1, self.m)
        for (t0, x, z, su, L, w, amax, kier, om), ro in zip(self.rivit, self.ro):
            a = max(0.0, t - t0)
            am = amax * (1 - math.exp(-a / .045) * math.cos(om * a)) * (1 + .35 * math.exp(-a / .30) * math.sin(om * 5 * a)) if t > t0 else 0.0
            th = am * u ** .75
            zz, yy = np.cumsum(np.cos(th)) * L / self.m, -np.cumsum(np.sin(th)) * L / self.m
            le = w * (1 - .80 * u ** 1.6) * (1 + .12 * ro[:, 0]) * .5
            pak = .0042 * (1 - .75 * u)
            ka = kier * th
            c = np.stack([x + .0012 * ro[:, 1] * u, yy - .0006, z + su * zz], 1)
            sx, no = np.stack([np.cos(ka), -np.sin(ka), 0 * u], 1), np.stack([0 * u, np.cos(th), su * np.sin(th)], 1)
            pi = 0.0 if t > t0 else .02                                                  # ennen iskua säle on oven sisällä piilossa
            V.append(np.stack([c - sx * le[:, None], c + sx * le[:, None], c + sx * le[:, None] * .7 + no * pak[:, None], c - sx * le[:, None] * .7 + no * pak[:, None]], 1).reshape(-1, 3) + [0, pi, 0])
        return np.concatenate(V) if V else np.zeros((0, 3))

    def paivita(self, t, i):
        if self.ob:
            self.ob.data.vertices.foreach_set("co", self.paikat(t).astype(np.float32).ravel())
            self.ob.data.update()


def _m_sale():
    m, s, ul = uusi("Sale")
    P = s.attr("syy")
    g = s.kohina(s.v("MULTIPLY", P, (330, 330, 9)), 1.0, 5, .65)
    ma = s.m("MULTIPLY", s.ala(s.attr("maalattu", "Fac"), .4, .6), s.ala(s.kohina(s.v("MULTIPLY", P, (120, 120, 18)), 1.0, 4, .6), .52, .46))
    v = s.vari(ma, s.vari(s.ala(g, .3, .7), (.20, .105, .045), (.55, .36, .20)), OVI_VARI)
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .7, "Normal": s.kuoppa(g, .7, .002)}).outputs[0], ul.inputs[0])
    return m


# ---------- lento: sälöt ja lumipaakut ----------

class Lento(Q.Lohkareet):
    """Kappaleet, jotka putoavat talon pintojen päälle: pohja(x, y) = lattian korkeus, liuku(x, y) = kaltevan katoksen vetovoima ulospäin."""
    def __init__(self, nimi, mat, pohja, siemen=0, lumi=False, liuku=None, venytys=None, isa=None, T_=4.0):
        super().__init__(nimi, mat, siemen, lumi)
        self.pohja, self.liuku, self.venytys, self.isa, self.T_ = pohja, liuku, venytys, isa, T_

    def _paakut(self, n, r):
        """Halkeillut kinos: isot kappaleet ovat särmikkäitä lohkoja, pienet pyöreämpiä murusia."""
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3 if n < 1500 else 2, radius=1.0)
        U, F = np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        m, V = len(U), np.empty((n, len(U), 3), np.float32)
        for i in range(n):
            q, _ = np.linalg.qr(r.normal(size=(3, 3)))
            w = U @ q
            t = np.full(m, 9.0)
            for j in range(9):                                                           # murtopinnat: satunnaiset tasot leikkaavat pallon särmiksi
                d = r.normal(size=3); d /= np.linalg.norm(d)
                t = np.minimum(t, r.uniform(.50, .95) / np.maximum(w @ d, 1e-3))
            V[i] = w * np.minimum(t, 1.05)[:, None] * (1 + .10 * arvo(w[:, 0] * 2 + i, w[:, 1] * 2 + w[:, 2], .55, 3, i % 50))[:, None] * r.uniform(.65, 1.35, 3)
        self.V0 = V * self.k[:, None, None]
        self.ob = Q.verkko(self.nimi, self.V0.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3), self.mat, dict(sat=np.repeat(r.random(n), m)))

    def valmis(self):
        super().valmis()
        if self.venytys is not None:
            self.V0 = self.V0 * np.asarray(self.venytys)
        self.ob.parent = self.isa

    def _lento(self, n, r):
        self.dt = 1 / 96
        il = np.clip(.012 / self.k, .10, 5.0)[:, None] if self.lumi else .5
        m = int(self.T_ / self.dt)
        P, A = np.empty((m, n, 3), np.float32), np.empty((m, n), np.float32)
        p, v, an, om = self.p.copy(), self.v.copy(), np.zeros(n), np.linalg.norm(self.w, axis=1) * r.uniform(2, 6, n)
        self.ax = self.w / np.linalg.norm(self.w, axis=1, keepdims=True)
        for i in range(m):
            P[i], A[i] = p, an
            v[:, 2] -= 9.81 * self.dt
            v *= 1 - il * self.dt
            p = p + v * self.dt
            an = an + om * self.dt
            z = self.pohja(p[:, 0], p[:, 1]) + self.k * .35
            os_ = (p[:, 2] < z) & (p[:, 2] > z - .45)                                    # vain ylhäältä tuleva osuu katokseen
            os_ |= p[:, 2] < maan_korkeus(p[:, 0], p[:, 1])[0]
            p[os_, 2] = z[os_]
            v[os_, 2] = np.where(np.abs(v[os_, 2]) < .5, 0, -v[os_, 2] * (.06 if self.lumi else .3))
            v[os_, :2] *= (np.where(self.liuku(p[os_, 0], p[os_, 1]) > 0, .985, .72)[:, None] if self.liuku is not None else .72)
            if self.liuku is not None:
                v[os_, 1] -= self.liuku(p[os_, 0], p[os_, 1]) * self.dt
            om[os_] *= .6
        self.P, self.A = P, A

    def paivita(self, t):
        """Lisäksi nopeus attribuuttina: Cycles tekee siitä liike-epäterävyyden."""
        super().paivita(t)
        me, x = self.ob.data, (t - self.t) / self.dt
        i, j = np.clip(x, 0, len(self.P) - 2).astype(int), np.arange(len(self.t))
        v = (self.P[i + 1, j] - self.P[i, j]) / self.dt * ((x > 0) & (x < len(self.P) - 2))[:, None]
        _nopeus(me, np.repeat(v, self.V0.shape[1], 0))


def _nopeus(me, v):
    a = me.attributes.get("velocity") or me.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.asarray(v, np.float32).ravel())


def pohja_kuisti(x, y):
    """Korkein pinta kohdassa (x, y) katoksen alla: maa, rappuset tai kuisti."""
    z = maan_korkeus(x, y)[0]
    for i in range(3):
        z = np.where((np.abs(x) < .65) & (y < -KU_Y) & (y > -KU_Y - (i + 1) * ETENEMA), np.maximum(z, LAT - (i + 1) * NOUSU), z)
    return np.where((np.abs(x) < KU_X) & (y > -KU_Y), LAT, z)


def katoksen_z(y):
    return KAT_Z0 + (KAT_Z1 - KAT_Z0) * (-np.asarray(y, float) / KAT_Y) + .07


def pohja_katos(x, y):
    """Sama ylhäältä: katos on ylimpänä."""
    return np.where((np.abs(x) < KAT_X) & (y > -KAT_Y) & (y < 0), katoksen_z(y), pohja_kuisti(x, y))


# ---------- aineet ----------

def m_kevatlumi(nimi="Kevatlumi", maa=False):
    """Vanha karkea lumi: märkä, rakeinen, hieman likainen. maa=True: lumen alta paljastuu märkä maa (attribuutti lumi)."""
    m, s, ul = uusi(nimi)
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    r = s.kohina(P, 95, 4, .7)
    iso = s.kohina(P, 1.7, 6, .62)
    v = s.vari(s.ala(iso, .35, .70), (.62, .66, .73), (.80, .83, .88))
    v = s.vari(s.m("MULTIPLY", s.ala(s.kohina(P, 26, 5, .75), .60, .74), .45), v, (.20, .17, .14))                 # havuja ja roskaa
    ro, ko = s.ala(s.kohina(P, 14, 4), .3, .7, .34, .62), s.m("ADD", s.m("MULTIPLY", r, .20), s.kohina(P, 13, 6, .60))
    sss = .22
    if maa:
        l = s.attr("lumi", "Fac")
        raja = s.ala(s.m("ADD", l, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 11, 6, .7), .5), .75)), .32, .44)
        he = s.kohina(s.v("MULTIPLY", P, (1, 1, .3)), 60, 6, .75)
        mu = s.vari(s.ala(he, .35, .65), (.012, .009, .006), (.060, .046, .026))
        mu = s.vari(s.ala(s.kohina(P, 3.3, 5, .6), .45, .65), mu, s.v("MULTIPLY", mu, (1.5, 1.5, .8)))
        kiv = s.halkeama(P, 38)
        mu = s.vari(s.m("MULTIPLY", s.ala(kiv, .10, .22), s.ala(s.kohina(P, 6, 3), .5, .6)), mu, (.085, .080, .076))             # soraa
        v, sss = s.vari(raja, mu, v), s.m("MULTIPLY", raja, .22)
        mar = s.ala(s.kohina(P, 2.1, 5, .6), .42, .60)
        ro = s.m("ADD", s.m("MULTIPLY", raja, ro), s.m("MULTIPLY", s.m("SUBTRACT", 1, raja), s.ala(mar, 0, 1, .55, .16)))
        ko = s.m("ADD", s.m("MULTIPLY", raja, s.m("ADD", ko, .8)), s.m("MULTIPLY", s.m("SUBTRACT", 1, raja), s.m("ADD", he, s.m("MULTIPLY", s.ala(kiv, .05, .3), .5))))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Subsurface Weight": sss, "Subsurface Radius": (.03, .05, .08), "Subsurface Scale": .25, "Normal": s.kuoppa(ko, .55, .018)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def m_lasi():
    """Vanha ikkunalasi: läpi näkee, pinta heijastaa ja aaltoilee hieman."""
    m, s, ul = uusi("Ikkunalasi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    no = s.kuoppa(s.kohina(P, 3.5, 2), .12, .02)
    f = s.m("ADD", s.n("ShaderNodeFresnel", {"IOR": 1.5, "Normal": no}), .02)
    f = s.m("MULTIPLY", f, s.m("SUBTRACT", 1, s.n("ShaderNodeLightPath", ulos="Is Shadow Ray")))
    s.t.links.new(s.n("ShaderNodeMixShader", {0: f, 1: s.n("ShaderNodeBsdfTransparent", {"Color": (.93, .95, .94)}), 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .02, "Normal": no})}).outputs[0], ul.inputs[0])
    return m


def m_pitsi(hehku=False):
    """Verhokangas: poimut ja pitsireuna, valo tulee läpi. Attribuutti kangas = (leveys, 0, korkeus alareunasta) m. Säätö teho, jos verho hohtaa itse."""
    m, s, ul = uusi("Pitsi")
    q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("kangas")})
    x, z = q.outputs[0], q.outputs[2]
    lan = s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", x, 1900)), s.m("SINE", s.m("MULTIPLY", z, 1900)))
    solu = lambda a: s.n("ShaderNodeTexVoronoi", {"Vector": s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", x, a), "Y": s.m("MULTIPLY", z, a)}), "Scale": 1.0, "Randomness": .0}, "Distance")
    kuk = s.m("MULTIPLY", s.m("GREATER_THAN", solu(34), .17), s.m("SUBTRACT", 1, s.m("MULTIPLY", s.m("GREATER_THAN", solu(90), .30), s.m("LESS_THAN", solu(34), .36))))
    kaari = s.m("ADD", .010, s.m("MULTIPLY", s.m("ABSOLUTE", s.m("SINE", s.m("MULTIPLY", x, 70))), .016))
    pitsi = s.m("LESS_THAN", z, .105)
    a = s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", 1, pitsi), s.ala(lan, -.8, .8, .66, .92)), s.m("MULTIPLY", s.m("MULTIPLY", pitsi, s.ala(kuk, .2, .8, .10, .97)), s.m("GREATER_THAN", z, kaari)))
    v = (.78, .73, .64)
    k = s.n("ShaderNodeMixShader", {0: .55, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": v}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})})
    if hehku:
        k = s.n("ShaderNodeAddShader", {0: k, 1: s.n("ShaderNodeEmission", {"Color": LAMMIN, "Strength": s.arvo("teho", 0)})})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: k}).outputs[0], ul.inputs[0])
    return m


def m_jaa():
    m, s, ul = uusi("Jaapuikko")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.86, .93, 1.0), "Roughness": .06, "IOR": 1.31, "Transmission Weight": .92, "Normal": s.kuoppa(s.kohina(s.v("MULTIPLY", P, (1, 1, .5)), 45, 3), .35, .004)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


# ---------- karjalainen vuorilauta ja käspaikka ----------

VUORI_L, VUORI_VALI = .200, .460                                                       # laudan leveys ja auringonpyörien väli


def m_vuorilauta():
    """Vaalea lauta, johon on veistetty ja punattu auringonpyöriä: kehä, kahdeksan sädettä ja napa, pyörien välissä vinoneliö ja reunassa hammastus."""
    H_, W_ = 920, 400
    K, ala = np.zeros((H_, W_), np.float32), (-.1, .1, 0, VUORI_VALI)
    a = np.linspace(0, 2 * np.pi, 49)
    c = np.array([0, VUORI_VALI / 2])
    ympyra = lambda r, k=c: [(*(k + r * np.array([math.cos(p), math.sin(p)])), *(k + r * np.array([math.cos(q), math.sin(q)]))) for p, q in zip(a, a[1:])]
    _piirra(K, ala, ympyra(.072), .0085, 1, False)
    _piirra(K, ala, ympyra(.012), .016, 1, False)
    sat = [(p, .024, .062) for p in np.arange(8) * np.pi / 4]
    _piirra(K, ala, [(*(c + r0 * np.array([math.cos(p), math.sin(p)])), *(c + r1 * np.array([math.cos(p), math.sin(p)]))) for p, r0, r1 in sat], .0095, 1, False)
    for z0 in (0, VUORI_VALI):                                                         # vinoneliö pyörien välissä, sauma sen keskellä
        q = [(0, z0 - .062), (.045, z0), (0, z0 + .062), (-.045, z0)]
        _piirra(K, ala, [(*u, *w) for u, w in zip(q, q[1:] + q[:1])], .008, 1, False)
        _piirra(K, ala, ympyra(.008, np.array([0, z0])), .014, 1, False)
    for sg in (-1, 1):
        z = np.arange(0, VUORI_VALI + .001, VUORI_VALI / 20)
        _piirra(K, ala, [(sg * (.082 + .008 * (i % 2)), u, sg * (.082 + .008 * ((i + 1) % 2)), w) for i, (u, w) in enumerate(zip(z, z[1:]))], .0038, 1, False)
    m, s, ul = uusi("Vuorilauta")
    P = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("paikka")})
    uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("ADD", P.outputs[0], .1), .2), "Y": s.m("DIVIDE", P.outputs[2], VUORI_VALI)})
    k = s.n("ShaderNodeSeparateColor", {"Color": s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=_kuva("Auringonpyorat", (K, K, K)), extension="REPEAT")}, "Red")
    v, ro, ko, _ = _puu(s, (.63, .59, .49), (.33, .255, .175), kulunut=.10, marka=.05, lika=.06)
    v = s.vari(s.ala(k, .25, .75), v, (.27, .026, .016))
    s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Normal": s.kuoppa(s.m("SUBTRACT", s.m("MULTIPLY", ko, .4), s.m("MULTIPLY", k, 1.6)), .8, .004)}).outputs[0], ul.inputs[0])
    return m


def vuorilauta(sg, mat, isa, korkeus=2.30):
    """Lauta ovenpielen ulkopuolella (sg = puoli); ulkoreuna on sahattu kaariksi."""
    n = int(korkeus / .004)
    z = np.linspace(0, korkeus, n)
    ulko = VUORI_L / 2 - .022 * np.abs(np.sin(np.pi * z / (VUORI_VALI / 5))) ** .6 * 1.0
    x0, y0, y1 = PIELI_X + PIELI_L / 2 + VUORI_L / 2 + .003, -.076, -.044
    V = np.stack([np.stack([x, np.full(n, y), z], 1) for x, y in ((np.full(n, -VUORI_L / 2), y0), (ulko, y0), (ulko, y1), (np.full(n, -VUORI_L / 2), y1))], 1)      # (n, 4, 3)
    i, j = np.arange(n - 1)[:, None] * 4 + np.arange(4), np.arange(n - 1)[:, None] * 4 + (np.arange(4) + 1) % 4
    F = np.concatenate([np.stack([i, j, j + 4, i + 4], -1).reshape(-1, 4), [[3, 2, 1, 0]], np.arange(4)[None] + (n - 1) * 4])
    P = V.reshape(-1, 3)
    W = P * [sg, 1, 1]
    ob = Q.verkko("vuorilauta", W + [sg * x0, 0, LAT - .10], F if sg > 0 else F[:, ::-1], mat, dict(paikka=P * [1, 1, 1], syy=P + 7 * sg, lankku=np.stack([.35 + P[:, 0] * .5, P[:, 2] / 1.45, 0 * P[:, 0]], 1), sat=np.full(len(P), .5)))
    ob.parent = isa
    return ob


def _kaspaikan_kuvio(n=45):
    """Punakirjonta ruutuina: hammasreunat, kahdeksankantaiset tähdet ja lintupari elämänpuun vieressä. Kuvio on symmetrinen niin kuin käspaikoissa."""
    lintu = ["......XX...", ".....XXXX..", "X....XX.X..", "XX...XX....", "XXX.XXXX...", ".XXXXXXXX..", "..XXXXXXX..", "...XXXXX...", "....X.X....", "....X.X....", "...XX.XX..."]
    puu = ["....X....", "...XXX...", ".X..X..X.", ".XX.X.XX.", "..XXXXX..", "X...X...X", "XX..X..XX", ".XXXXXXX.", "....X....", "...XXX...", "..XXXXX.."]
    rivit = []
    tyhja = lambda k: [np.zeros(n)] * k
    ham = lambda: [np.array([float((x % 4) in q) for x in range(n)]) for q in ((0,), (0, 1, 3), (0, 1, 2, 3))]
    def tahti_():
        R = np.zeros((13, n))
        for c in range(n // 2 % 15 - 15, n + 15, 15):
            for y in range(13):
                for x in range(-6, 7):
                    a, b = abs(x), abs(y - 6)
                    if 0 <= c + x < n and ((a + b <= 6 and max(a, b) > 1 and (a == b or min(a, b) >= 1 or a + b <= 3)) or a + b == 6 or (a + b == 0)):
                        R[y, c + x] = 1
        return list(R)
    def linnut():
        R, c = np.zeros((11, n)), n // 2
        for y in range(11):
            for x, q in enumerate(puu[y]):
                R[y, c - 4 + x] = q == "X"
            for x, q in enumerate(lintu[y]):
                if q == "X":
                    R[y, c + 7 + 10 - x] = R[y, c - 7 - 10 + x] = 1
        return list(R)
    rivit = tyhja(3) + ham() + tyhja(2) + tahti_() + tyhja(2) + ham()[::-1] + tyhja(3) + linnut() + tyhja(3) + ham() + tyhja(1) + [np.ones(n)] * 2 + tyhja(2)
    return np.array(rivit, np.float32)[::-1]                                             # alin rivi ensin


class Kaspaikka:
    """Punakirjottu pellavaliina oviaukon yläkarmista: riippuu vapaana ja elää ilmavirrassa. veto(t) 0..1 = kuinka paljon ilma liikuttaa sitä."""
    def __init__(self, o, isa, x=-.215, lev=.33, pit=1.28, y=-.02, veto=.5, siemen=3):
        K = _kaspaikan_kuvio()
        H_, W_ = K.shape
        self.kuvio_k = lev * H_ / W_
        m, s, ul = uusi("Kaspaikka")
        P = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("kangas")})
        im = _kuva("Kirjonta", (np.kron(K, np.ones((8, 8), np.float32)),) * 3)
        uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", P.outputs[0], lev), "Y": s.m("DIVIDE", s.m("SUBTRACT", P.outputs[2], .035), self.kuvio_k)})
        k = s.n("ShaderNodeSeparateColor", {"Color": s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=im, extension="CLIP")}, "Red")
        pisto = s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", P.outputs[0], 2 * math.pi * W_ / lev)), s.m("SINE", s.m("MULTIPLY", P.outputs[2], 2 * math.pi * W_ / lev)))
        v = s.vari(k, (.74, .70, .61), s.vari(s.ala(pisto, -.8, .8), (.42, .014, .012), (.58, .030, .022)))
        lan = s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", P.outputs[0], 2600)), s.m("SINE", s.m("MULTIPLY", P.outputs[2], 2600)))
        hapsu = s.m("MAXIMUM", s.m("GREATER_THAN", P.outputs[2], .035), s.m("GREATER_THAN", s.m("SINE", s.m("MULTIPLY", P.outputs[0], 900)), -.2))      # alareunan hapsut
        b = s.n("ShaderNodeMixShader", {0: .35, 1: s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .8, "Specular IOR Level": .2, "Normal": s.kuoppa(s.m("ADD", lan, s.m("MULTIPLY", k, 3)), .25, .0008)}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: hapsu, 1: s.n("ShaderNodeBsdfTransparent"), 2: b}).outputs[0], ul.inputs[0])
        nx, nz = 24, 70
        self.U, self.W = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz), indexing="ij")      # W = 0 alhaalla, 1 kiinni karmissa
        self.x, self.lev, self.pit, self.y, self.veto = x, lev, pit, y, ajassa(veto)
        self.f = np.random.default_rng(siemen).uniform(0, 6.28, 6)
        i = np.arange(nx * nz).reshape(nx, nz)
        self.ob = Q.verkko("kaspaikka", self.paikat(o.t0), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, dict(kangas=np.stack([self.U * lev, 0 * self.U, self.W * pit], -1).reshape(-1, 3)), silea=True)
        self.ob.parent = isa
        o.joka(self.paivita)

    def paikat(self, t):
        U, d, f, v = self.U, 1 - self.W, self.f, float(self.veto(t))
        kul = v * (.10 + .10 * math.sin(.9 * t + f[0]) + .05 * math.sin(2.1 * t + f[1]))      # koko liina kallistuu pihalle päin ja palaa
        th = kul * (.35 + .65 * d) + v * .10 * np.sin(3.1 * t - 5.0 * d + f[2] + .8 * U) * d
        ds = self.pit / (U.shape[1] - 1)
        ka = lambda q: np.cumsum((q * ds)[:, ::-1], 1)[:, ::-1] - q[:, -1:] * ds
        poimu = .008 * np.sin(U * 9 + f[3] + .5 * d) * (1 - .4 * d) + v * .010 * np.sin(U * 5 + 2.3 * t - 3 * d + f[4]) * d
        siv = v * .035 * math.sin(1.3 * t + f[5]) * d ** 1.4
        return np.stack([self.x + (U - .5) * self.lev * (1 - .03 * np.sin(3 * d) ** 2) + siv, self.y - ka(np.sin(th)) + poimu, LAT + OVI_K - .02 - ka(np.cos(th))], -1).reshape(-1, 3)

    def paivita(self, t, i):
        self.ob.data.vertices.foreach_set("co", self.paikat(t).astype(np.float32).ravel())
        self.ob.data.update()


# ---------- talo ----------

def _aukoton(x0, x1, z0, z1, aukot):
    """Seinän suorakulmiot aukkojen ympärillä: [(x0, x1, z0, z1)]. aukot samassa muodossa."""
    xs = sorted({x0, x1, *[min(max(q, x0), x1) for a in aukot for q in a[:2]]})
    out = []
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a < 1e-6:
            continue
        zz = sorted((max(z0, q[2]), min(z1, q[3])) for q in aukot if q[0] < (a + b) / 2 < q[1] and q[2] < z1 and q[3] > z0)
        z = z0
        for c, d in zz:
            if c > z + 1e-6:
                out.append((a, b, z, c))
            z = max(z, d)
        if z1 > z + 1e-6:
            out.append((a, b, z, z1))
    return out


class Talo:
    """Kullervon kotitalo. paikka = oven kohta maassa, suunta = kierto (0: ovi katsoo -y:hyn).
    Funktiot ajasta (luku käy myös): auki 0..1 · oven_valo = valo oven takana · ikkunat = {"iso" | "vasen" | "paaty": f} · lukko = f(t) -> ((r, g, b), kirkkaus) · kahva 0..1 = kahva painuu · tarina = oven lisätärinä 0..1 · verho 0..1 = ison ikkunan verho liikahtaa.
    iskut = [(hetki, (x oven keskeltä, z lattiasta), voima)], railon_valo = f(t) 0..1. murtuu = hetki, jolloin ovenpieli katkeaa (None = ehjä, "poissa" = pala on jo viety). luisu = hetki, jolloin katon lumi lähtee (None = katolla, "poissa" = jo pudonnut). tippa = pisaran osumahetket.
    Luettavaa: M(p), R(v), paikallinen(P), kohdat (sanakirja maailman pisteitä), pala_paikka(t), pala_kierto(t), lattia_z, rappuset, istuin_z."""

    lumipeite = False

    def __init__(self, o, paikka=(0, 0, 0), suunta=0.0, auki=0.0, oven_valo=0.0, ikkunat=None, lukko=((1.0, .05, .03), 1.0), kahva=0.0, tarina=0.0, verho=0.0, iskut=(), railon_valo=1.0,
                 murtuu=None, luisu=None, tippa=(), tipan_valo=.25, piha=True, siemen=0, kesa=False):
        """kesa=True: sama talo ehjänä alkukesällä: tuore maali, ei lunta eikä jääpuikkoja, vanha avainlukko älylukon paikalla, ovenpielissä karjalaiset vuorilaudat."""
        self.kesa = kesa
        self.o, self.paikka, self.suunta, self.M = o, np.asarray(paikka, float), suunta, PY._maail(paikka, suunta)
        self.isa = PY._tyhja("talo", paikka, suunta)
        self.siemen, self.iskut = siemen, sorted((float(t), tuple(k), float(v)) for t, k, v in iskut)
        ik = {"iso": 0.0, "vasen": 0.0, "paaty": 0.0, **(ikkunat or {})}
        self.puna = m_puu("Punamulta", (.150, .026, .015), (.120, .098, .082), kulunut=.78, marka=.65, lika=.6)
        self.valk = m_puu("Valkoinen lauta", (.50, .49, .45), (.17, .145, .12), kulunut=.76, marka=.45, lika=.45)
        self.harmaa = m_puu("Harmaa lauta", (.10, .095, .09), (.150, .130, .110), kulunut=.9, marka=.95, lika=.3)
        if kesa:
            self.puna = m_puu("Punamulta", (.205, .032, .017), (.120, .098, .082), kulunut=.18, marka=.12, lika=.12)
            self.valk = m_puu("Valkoinen lauta", (.60, .575, .50), (.17, .145, .12), kulunut=.10, marka=.08, lika=.08)
            self.harmaa = m_puu("Harmaa lauta", (.16, .135, .105), (.195, .160, .120), kulunut=.7, marka=.45, lika=.12)
        self.lumi, self.jaa = m_kevatlumi(), m_jaa()
        self.tumma = N.aine("Pimea", (.006, .005, .004), .9)
        self.aukot = {"ovi": (-OVI_L / 2 - .04, OVI_L / 2 + .04, LAT, LAT + OVI_K + .05)}
        for n, (x, l, k, z) in IKKUNAT.items():
            self.aukot[n] = (x - l / 2, x + l / 2, z, z + k)
        self._runko()
        self._kuisti()
        self._ovi(auki, oven_valo, lukko, kahva, tarina, railon_valo)
        self._pieli(murtuu)
        self._ikkunat(ik, verho)
        self._katon_lumi(luisu)
        self._puikot(luisu)
        self._tippa(tippa, tipan_valo)
        self.piha = self._piha(murtuu, luisu) if piha else None
        self._kohdat()
        if kesa:
            self._kesaksi()

    # ----- paikat -----
    def R(self, v):
        """Suunta talon akseleista maailmaan."""
        return np.asarray(self.M(v), float) - self.paikka

    def paikallinen(self, P):
        c, s = math.cos(self.suunta), math.sin(self.suunta)
        return (np.asarray(P, float) - self.paikka) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

    def _kohdat(self):
        z0 = self.paikka[2]
        self.lattia_z, self.kynnys_z, self.istuin_z = z0 + LAT, z0 + LAT + .030, z0 + LAT
        self.rappuset = [dict(z=z0 + LAT - (i + 1) * NOUSU, keski=self.M((0, -KU_Y - (i + .5) * ETENEMA, LAT - (i + 1) * NOUSU)), reuna=self.M((0, -KU_Y - (i + 1) * ETENEMA, LAT - (i + 1) * NOUSU))) for i in (2, 1, 0)]      # alin ensin
        f = lambda *p: self.M(p)
        self.kohdat = dict(ovi=f(0, OVI_Y, LAT + OVI_K / 2), koputus=f(.06, OVI_Y, LAT + 1.42), kahva=f(.375, OVI_Y - .06, LAT + 1.0), lukko=f(.375, OVI_Y - .02, LAT + 1.24), peitelevy=f(.375, OVI_Y, LAT + .80),
                           kynnys=f(0, -.02, LAT + .03), seisoo=f(0, -.62, LAT), istuin=f(-.18, -KU_Y + .14, LAT), jalat=f(-.18, -KU_Y - 1.5 * ETENEMA, LAT - 2 * NOUSU), nimi=f(PIELI_X, PIELI_Y, LAT + NIMI_Z + NIMI_K / 2),
                           viivat=f(PIELI_X, PIELI_Y, LAT + .925), pieli=f(PIELI_X, PIELI_Y, LAT + sum(PALA_Z) / 2), iso=f(IKKUNAT["iso"][0], 0, IKKUNAT["iso"][3] + IKKUNAT["iso"][2] / 2), vasen=f(IKKUNAT["vasen"][0], 0, IKKUNAT["vasen"][3] + .58),
                           paaty=f(X1, PAATY[0], PAATY[3] + .58), ikkunalla=f(IKKUNAT["iso"][0], -.62, 0), latakko=f(LATAKKO[0], LATAKKO[1], 0), rasta=f(*TIPPA_XY, KAT_Z1 - .16), piha=f(0, -3.6, 0), portti=f(.4, -11, 0),
                           valo=f(0, 2.75, LAT + 2.25), varjo=f(0, .95, LAT), harja=f((X0 + X1) / 2, SYV / 2, self.harja_z))

    def pala_paikka(self, t=1e9):
        """Ovenpielen palan keskipiste maailmassa hetkellä t (oletus: lopullinen paikka lumessa)."""
        return self.M(self._pala(t)[0])

    def pala_kierto(self, t=1e9):
        """Palan kierto maailmassa (3 x 3): sarakkeet laudan leveys, paksuus (etupinta on miinuspuolella) ja pituus."""
        c, s = math.cos(self.suunta), math.sin(self.suunta)
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ self._pala(t)[1]

    def _pala(self, t):
        d, P, R = self.lento
        k = float(np.clip((t - self.murtuu) / d, 0, len(P) - 1)) if isinstance(self.murtuu, (int, float)) else (len(P) - 1.0 if self.murtuu else 0.0)
        i = min(int(k), len(P) - 2)
        U, _, V = np.linalg.svd(R[i] * (1 - k + i) + R[i + 1] * (k - i))
        return P[i] * (1 - k + i) + P[i + 1] * (k - i), U @ V

    # ----- runko, katto, vuorilaudat -----
    def _runko(self):
        isa, tan = self.isa, math.tan(KALT)
        self.harja_z = RAY_Z + (SYV / 2 + ULKO) * tan
        katto = lambda y: RAY_Z + (ULKO + min(y, SYV - y)) * tan - .15
        ylos = katto(0) + .02
        sis = Laudat("runko", self.harmaa, isa, 0, 1)
        for a, b, c, d in _aukoton(X0, X1, .10, ylos, list(self.aukot.values())):
            sis.lisaa(((a + b) / 2, .10, (c + d) / 2), (b - a, .20, d - c))
        py0, py1 = PAATY[0] - PAATY[1] / 2, PAATY[0] + PAATY[1] / 2
        for a, b, c, d in _aukoton(.2, SYV, .10, ylos, [(py0, py1, PAATY[3], PAATY[3] + PAATY[2])]):
            sis.lisaa((X1 - .10, (a + b) / 2, (c + d) / 2), (.20, b - a, d - c))
        sis.lisaa((X0 + .10, SYV / 2, (ylos + .1) / 2), (.20, SYV - .4, ylos - .1)).lisaa(((X0 + X1) / 2, SYV - .1, (ylos + .1) / 2), (X1 - X0, .20, ylos - .1))
        sis.valmis()
        # lomalaudoitus: leveät laudat, rimat saumojen päällä
        ulko, r = Laudat("vuori", self.puna, isa, .003, 2), np.random.default_rng(4)
        vuo = {n: (a - .10, b + .10, c - .08 if n != "ovi" else 0, d + .10) for n, (a, b, c, d) in self.aukot.items()}
        x, sau = X0, []
        while x < X1 - .02:
            w = min(r.uniform(.145, .19), X1 - x)
            for a, b, c, d in _aukoton(x + .002, x + w - .002, .42, ylos, list(vuo.values())):
                if b - a > .015:
                    ulko.lisaa(((a + b) / 2, -.0125 + r.normal(0, .0012), (c + d) / 2 + (r.uniform(-.015, .01) if c < .5 else 0)), (b - a, .024, d - c), syy=2)
            sau.append(x); x += w
        rima = lambda x, w=.045: [ulko.lisaa(((a + b) / 2, -.034 + r.normal(0, .001), (c + d) / 2), (b - a, .020, d - c), syy=2) for a, b, c, d in _aukoton(x - w / 2, x + w / 2, .40, ylos, list(vuo.values())) if b - a > .02]
        for q in sau[1:]:
            rima(q)
        kul = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])                              # paikallinen x -> +y, ulkopinta oikealle
        for xp, sg in ((X1, 1), (X0, -1)):
            y, au = 0.0, [(PAATY[0] - PAATY[1] / 2 - .10, PAATY[0] + PAATY[1] / 2 + .10, PAATY[3] - .08, PAATY[3] + PAATY[2] + .10)] if sg > 0 else []
            while y < SYV - .02:
                w = min(r.uniform(.145, .19), SYV - y)
                for ri, a0, b0, d_, pa in ((0, y + .002, y + w - .002, .0125, .024), (1, y - .022, y + .022, .034, .020)):
                    if ri and y == 0:
                        continue
                    za, zb = katto(max(a0, 0)), katto(min(b0, SYV))
                    zm = min(za, zb)
                    for a, b, c, d in _aukoton(a0, b0, .42, zm, au):
                        if b - a > .015:
                            ylin = d > zm - 1e-6
                            ulko.lisaa((xp + sg * d_, (a + b) / 2, (c + d) / 2), (b - a, pa, d - c), kul, yla=(za - zm, zb - zm) if ylin else None, syy=2)
                y += w
        ulko.valmis()
        # nurkka-, räystäs- ja ikkunalaudat
        va = Laudat("valkoiset", self.valk, isa, .004, 3)
        for xx in (X0, X1):
            sg = 1 if xx > 0 else -1
            va.lisaa((xx - sg * .055, -.052, (ylos + .40) / 2), (.15, .022, ylos - .40)).lisaa((xx + sg * .052, .055, (ylos + .40) / 2), (.022, .15, ylos - .40))
        va.lisaa(((X0 + X1) / 2, -ULKO + .012, RAY_Z - .10), (X1 - X0 + .70, .024, .17))
        Lr = (SYV / 2 + ULKO) / math.cos(KALT)
        for xx in (X0 - .34, X1 + .34):
            for sg in (1, -1):
                Rk = np.array([[1, 0, 0], [0, math.cos(KALT), -sg * math.sin(KALT)], [0, sg * math.sin(KALT), math.cos(KALT)]])
                k = np.array([xx, SYV / 2 - sg * (SYV / 2 + ULKO) / 2, RAY_Z + (SYV / 2 + ULKO) / 2 * tan]) - Rk[:, 2] * .10
                va.lisaa(k, (.024, Lr, .18), Rk)
        for n, (a, b, c, d) in self.aukot.items():
            if n != "ovi":
                self._vuorilauta(va, lambda x, y, z: (x, y, z), a, b, c, d, None)
        a, b = PAATY[0] - PAATY[1] / 2, PAATY[0] + PAATY[1] / 2
        self._vuorilauta(va, lambda x, y, z: (X1 - y, x, z), a, b, PAATY[3], PAATY[3] + PAATY[2], kul)
        va.valmis()
        # kivijalka
        kj = Q.m_yks("Kivijalka", (.15, .145, .14), .7, kuoppa=.8)
        r, xs, kk, ks = np.random.default_rng(9), X0 + .03, [], []
        while xs < X1 - .05:
            w = min(r.uniform(.45, .9), X1 - .03 - xs)
            kk.append((xs + w / 2, .10 + r.normal(0, .008), .20)); ks.append((w - .02, .22, .46)); xs += w
        ys = .2
        while ys < SYV - .1:
            w = min(r.uniform(.45, .9), SYV - ys)
            for xx in (X0 + .12, X1 - .12):
                kk.append((xx, ys + w / 2, .20)); ks.append((.22, w - .02, .46))
            ys += w
        Q.laatikot("kivijalka", kk, ks, kj, viiste=.022).parent = isa
        Q.laatikot("kivijalka_sauma", [((X0 + X1) / 2, SYV / 2 + .05, .2)], [(X1 - X0 - .12, SYV - .22, .40)], self.tumma).parent = isa
        # katto: laudat alla, vanha huopa päällä, kattotuolien päät
        hu = N.aine("Kattohuopa", (.018, .018, .020), .38)
        ka = Laudat("kattotuolit", self.harmaa, isa, .004, 6)
        for sg in (1, -1):
            Rk = np.array([[1, 0, 0], [0, sg * math.cos(KALT), -sg * math.sin(KALT)], [0, math.sin(KALT), math.cos(KALT)]])
            e = np.array([(X0 + X1) / 2, SYV / 2 - sg * (SYV / 2 + ULKO), RAY_Z])
            q = Q.laatikot("katto", [(0, Lr / 2, -.012)], [(X1 - X0 + .74, Lr + .02, .024)], hu, viiste=.004)
            from mathutils import Matrix
            q.location, q.rotation_mode, q.rotation_quaternion, q.parent = tuple(e), "QUATERNION", Matrix((Rk * [1, sg, 1]).tolist()).to_quaternion() if sg > 0 else Matrix(((-1, 0, 0), (0, -math.cos(KALT), math.sin(KALT)), (0, math.sin(KALT), math.cos(KALT)))).to_quaternion(), isa
            for i in range(8):
                ka.lisaa(e + Rk[:, 1] * ((i + .5) * .13) - Rk[:, 2] * .036, (X1 - X0 + .70, .125, .022), Rk)
            for xx in np.arange(X0 + .2, X1, .9):
                ka.lisaa(np.array([xx, e[1], e[2]]) + Rk[:, 1] * (Lr / 2 + .03) - Rk[:, 2] * .11, (.06, Lr - .06, .125), Rk)
        ka.valmis()
        # savupiippu
        ti = N.aine("Tiili", (.13, .050, .034), .8)
        kk, ks, r = [], [], np.random.default_rng(3)
        for j in range(16):
            for i in range(3):
                for (px, py, w, d) in (((i - 1) * .21 + (.05 if j % 2 else -.05), -.24, .20, .11), ((i - 1) * .21 + (.05 if j % 2 else -.05), .24, .20, .11)):
                    kk.append((1.4 + np.clip(px, -.23, .23), SYV / 2 + .5 + py + r.normal(0, .002), self.harja_z - .42 + j * .078)); ks.append((w, d, .068))
            for sx in (-1, 1):
                kk.append((1.4 + sx * .27, SYV / 2 + .5, self.harja_z - .42 + j * .078)); ks.append((.11, .36, .068))
        Q.laatikot("piippu", kk, ks, ti, viiste=.004).parent = isa
        Q.laatikot("piipun_sauma", [(1.4, SYV / 2 + .5, self.harja_z + .15), (1.4, SYV / 2 + .5, self.harja_z + .86)], [(.62, .56, 1.2), (.74, .68, .07)], Q.m_yks("Laasti", (.12, .115, .11), .85), viiste=.004).parent = isa
        PY.lumipatja("piipun_lumi", 1.4 - .36, 1.4 + .36, SYV / 2 + .17, SYV / 2 + .83, self.harja_z + .89, .10, self.lumi, siemen=4).parent = isa

    def _vuorilauta(self, va, M, a, b, c, d, R):
        w = .105
        for (x, z), k in ((((a - w / 2 + .012), (c + d) / 2), (w, .026, d - c + .02)), ((b + w / 2 - .012, (c + d) / 2), (w, .026, d - c + .02)), (((a + b) / 2, d + w / 2 - .01), (b - a + 2 * w + .03, .030, w + .015))):
            va.lisaa(M(x, -.050, z), k, R)
        va.lisaa(M((a + b) / 2, -.062, c - .022), (b - a + 2 * w + .05, .115, .034), R)       # vesipenkki

    # ----- kesä -----
    def _kesaksi(self):
        """Lumi ja jää pois, älylukko pois, tilalle avaimenreikä; ovenpieliin vuorilaudat, joita talvella ei enää ole."""
        for q in self.isa.children_recursive:
            if q.type == "MESH" and any(m in (self.lumi, self.jaa) for m in q.data.materials):
                q.hide_render = True
        for q in self.saranat.children_recursive:
            if q.name.startswith(("lukko", "lukon", "Lukon", "peitelevy", "ruuvi")):
                q.hide_render = True
        rauta, tumma = N.aine("Avainkilpi", (.055, .045, .035), .45, .8), self.tumma
        x = OVI_L / 2 + .375
        for nimi, k, koko, m in (("avainkilpi", (x, -.0035, .795), (.040, .006, .095), rauta), ("avaimenreika", (x, -.0070, .795), (.008, .002, .026), tumma)):
            Q.laatikot(nimi, [k], [koko], m, viiste=.0015).parent = self.saranat
        m = m_vuorilauta()
        self.vuorilaudat = [vuorilauta(sg, m, self.isa) for sg in (-1, 1)]

    # ----- kuisti -----
    def _kuisti(self):
        isa, g, r = self.isa, Laudat("kuisti", self.harmaa, self.isa, .005, 11), np.random.default_rng(7)
        n = 11
        for i in range(n):                                                               # lattialaudat julkisivun suuntaan
            w = KU_Y / n
            g.lisaa((r.normal(0, .004), -(i + .5) * w - .002, LAT - .016 + r.normal(0, .0008)), (2 * KU_X, w - .007, .032))
        g.lisaa((0, -KU_Y + .02, LAT - .10), (2 * KU_X - .04, .036, .13))
        for sx in (-1, 1):
            g.lisaa((sx * (KU_X - .035), -KU_Y / 2, LAT - .10), (.036, KU_Y - .06, .13)).lisaa((sx * 1.12, -KU_Y + .10, .27), (.10, .10, .56))
            g.lisaa((sx * .60, -KU_Y - 1.5 * ETENEMA + .02, .16), (.045, 3.0 * ETENEMA, .20), np.array([[1, 0, 0], [0, math.cos(.51), math.sin(-.51) * -1], [0, math.sin(.51), math.cos(.51)]]))
        for i in range(3):
            for j in range(2):
                g.lisaa((r.normal(0, .005), -KU_Y - i * ETENEMA - (j + .5) * ETENEMA / 2 - .004, LAT - (i + 1) * NOUSU - .017), (1.30, ETENEMA / 2 - .006, .034))
            g.lisaa((0, -KU_Y - i * ETENEMA - .012, LAT - (i + 1) * NOUSU + NOUSU / 2 - .034), (1.22, .020, NOUSU - .036))
        g.valmis()
        v = Laudat("kuistin_valkoiset", self.valk, isa, .008, 12)
        kz = lambda y: KAT_Z0 + (KAT_Z1 - KAT_Z0) * (-y / KAT_Y)
        yt = -KU_Y + .12
        for sx in (-1, 1):
            v.lisaa((sx * 1.15, yt, (LAT + kz(yt) - .13) / 2), (.098, .098, kz(yt) - .13 - LAT))
            v.lisaa((sx * 1.15, yt, LAT + .05), (.125, .125, .10))
        v.lisaa((0, yt, kz(yt) - .085), (2 * KAT_X - .16, .10, .12))
        al = math.atan2(KAT_Z0 - KAT_Z1, KAT_Y)
        Ry = np.array([[1, 0, 0], [0, math.cos(al), -math.sin(al)], [0, math.sin(al), math.cos(al)]])
        L = KAT_Y / math.cos(al)
        ke = np.array([0, -KAT_Y / 2, (KAT_Z0 + KAT_Z1) / 2])
        v.lisaa((0, -KAT_Y + .005, KAT_Z1 - .045), (2 * KAT_X + .04, .024, .12))
        for sx in (-1, 1):
            v.lisaa(ke + [sx * KAT_X, 0, -.03], (.024, L, .13), Ry)
        v.valmis()
        k = Laudat("katoksen_laudat", self.harmaa, isa, .003, 13)
        for i in range(14):
            k.lisaa(ke + Ry[:, 1] * (-L / 2 + (i + .5) * L / 14) + Ry[:, 2] * -.012, (2 * KAT_X - .02, L / 14 - .004, .022), Ry)
        for xx in np.linspace(-1.35, 1.35, 5):
            k.lisaa(ke + [xx, 0, 0] - Ry[:, 2] * .070, (.05, L - .06, .09), Ry)
        k.valmis()
        q = Q.laatikot("katoksen_huopa", [(0, 0, .010)], [(2 * KAT_X + .05, L + .03, .018)], N.aine("Katoksen huopa", (.020, .020, .022), .35), viiste=.003)
        q.location, q.rotation_euler, q.parent = tuple(ke), (al, 0, 0), isa
        q = PY.lumipatja("katoksen_lumi", -KAT_X + .04, KAT_X - .06, -L / 2 + .06, L / 2 - .02, .016, .115, self.lumi, tark=.025, yli=.03, kinos=.15, siemen=21)
        q.location, q.rotation_euler, q.parent = tuple(ke), (al, 0, 0), isa
        # sulavaa lunta kuistin nurkissa ja rappusten päissä
        for s_, (a, b, c, d, z) in enumerate(((-1.24, -.55, -1.38, -.06, LAT), (.95, 1.24, -.40, -.06, LAT), (-.65, -.36, -KU_Y - ETENEMA + .02, -KU_Y - .04, LAT - NOUSU), (.42, .65, -KU_Y - 2 * ETENEMA + .02, -KU_Y - ETENEMA - .02, LAT - 2 * NOUSU))):
            self._riekale(a, b, c, d, z, 30 + s_)

    def _riekale(self, a, b, c, d, z, siemen):
        """Sulava lumen jäänne: paksuin seinän ja ulkoreunan nurkassa, ohenee rosoisesti nollaan."""
        x, y = np.linspace(a, b, int((b - a) / .008)), np.linspace(c, d, int((d - c) / .008))
        X, Y = np.meshgrid(x, y, indexing="ij")
        ulko = b if abs(b) > abs(a) else a
        e = np.abs(X - ulko) / (b - a)
        k = np.minimum.reduce([X - a, b - X, Y - c, d - Y]) / .018
        h = (.040 * (1 - 1.35 * e) + .022 * arvo(X, Y, .16, 4, siemen) + .005 * arvo(X, Y, .02, 2, siemen)) * np.clip(k, 0, 1) ** .5
        h = np.where(h > 0, np.sqrt(np.maximum(h, 0) * .020), -.004)
        i = np.arange(X.size).reshape(X.shape)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        F = F[(h.ravel()[F] > 0).any(1)]
        Q.verkko("riekale", np.stack([X, Y, z + h], -1).reshape(-1, 3), F, self.lumi, silea=True).parent = self.isa

    # ----- ovi -----
    def _ovi(self, auki, valo, lukko, kahva, tarina, railon_valo):
        o, isa = self.o, self.isa
        auki, valo, kahva, tarina, rv, luk = ajassa(auki), ajassa(valo), ajassa(kahva), ajassa(tarina), ajassa(railon_valo), lukko if callable(lukko) else (lambda t: lukko)
        self.auki_f, self.valo_f = auki, valo
        ka = Laudat("karmi", self.valk, isa, .003, 21)
        for sx in (-1, 1):
            ka.lisaa((sx * (OVI_L / 2 + .022), .095, LAT + OVI_K / 2), (.036, .21, OVI_K + .04))
        ka.lisaa((0, .095, LAT + OVI_K + .028), (OVI_L + .08, .21, .044)).lisaa((0, .070, LAT + .010), (OVI_L, .20, .040))
        # vasen ja ylälauta; oikea lauta on ovenpieli
        ka.lisaa((-PIELI_X, PIELI_Y + PIELI_P / 2, LAT + OVI_K / 2 - .01), (PIELI_L, PIELI_P, OVI_K - .01)).lisaa((0, PIELI_Y + PIELI_P / 2 - .002, LAT + OVI_K + .060), (OVI_L + .30, PIELI_P + .006, .145))
        ka.valmis()
        # eteinen: valo tulee kaukaa perältä, joten ovesta tuleva varjo on pitkä ja terävä
        self.m_etei = Q.m_valo("Eteisen valo", (1.0, .62, .27), 0)
        E = .95
        V = [(-E, .2, LAT), (E, .2, LAT), (E, 3.1, LAT), (-E, 3.1, LAT), (-E, .2, LAT + 2.5), (E, .2, LAT + 2.5), (E, 3.1, LAT + 2.5), (-E, 3.1, LAT + 2.5)]
        q = Q.verkko("eteinen", V, [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], self.m_etei)
        q.parent, q.visible_diffuse, q.visible_glossy = isa, False, True
        va = self.oven_lamppu = N.valo(o.s, (0, 2.75, LAT + 2.25), (0, -4.2, 0), 0, .22, (1.0, .66, .33), "Oven valo")
        va.parent, va.visible_camera = isa, False
        va.data.spread = math.radians(150)
        ha = self.oven_haja = N.valo(o.s, (0, .16, LAT + 1.1), (0, -3, LAT + .6), 0, 1.0, (1.0, .62, .30), "Oven haja")      # kirkkaan eteisen oma hohto ulos
        ha.data.shape, ha.data.size, ha.data.size_y = "RECTANGLE", .85, 1.9
        ha.parent, ha.visible_camera, ha.visible_glossy = isa, False, False
        # ovilevy saranoilla
        sa = self.saranat = PY._tyhja("saranat", (-OVI_L / 2, OVI_Y, LAT + .034), 0, isa)
        hk = self.hk = None
        if self.iskut:
            hk = self.hk = Puuhalkeamat(self.siemen + 5)
            for t, k, v in self.iskut:
                hk.isku(t, k, v)
            self.saleet = Saleet(hk, _m_sale(), sa)
            self.saleet.ob.location = (OVI_L / 2, 0, 0)
            o.joka(self.saleet.paivita)
            sl = self.salot = Lento("salot", _m_sale(), pohja_kuisti, siemen=8, venytys=(.30, .22, 2.6), isa=isa)
            for t, k, v in self.iskut:
                sl.isku(t, (k[0], OVI_Y - .02, LAT + k[1]), (0, -1, .15), n=int(16 * v), nopeus=2.2 * v, koko=.0075, hajonta=.75, ala=(.05, .004, .09))
            sl.valmis()
            for at in ("syy", "maalattu"):
                self.salot.ob.data.attributes.new(at, "FLOAT_VECTOR" if at == "syy" else "FLOAT", "POINT")
            self.salot.ob.data.attributes["syy"].data.foreach_set("vector", (self.salot.V0.reshape(-1, 3) + 3).astype(np.float32).ravel())
            o.joka(lambda t, i: sl.paivita(t))
        K_ = OVI_K - .038
        nx, nz = 238, 500
        x, z = np.linspace(-OVI_L / 2, OVI_L / 2, nx), np.linspace(0, K_, nz)
        Xg, Zg = np.meshgrid(x, z, indexing="ij")
        r = np.random.default_rng(5)
        reu = np.array([-OVI_L / 2, -.285, -.096, .102, .288, OVI_L / 2])                     # viisi lautaa
        lau = np.clip(np.searchsorted(reu, x, side="right") - 1, 0, 4)
        ura = np.min(np.abs(x[:, None] - reu[1:-1]), axis=1)
        Y0 = np.broadcast_to((.0055 * np.clip(1 - ura / .0055, 0, 1) + r.normal(0, .0007, 5)[lau])[:, None], Xg.shape)
        us = np.array([(LANKUT[k][0] + LANKUT[k][1]) / 2 / 1932 for k in (5, 2, 4, 5, 1)])[lau] + (x - (reu[lau] + reu[lau + 1]) / 2) / .19 * .088
        si = r.uniform(0, 30, (5, 3))[lau]
        idx = np.arange(nx * nz).reshape(nx, nz)
        F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        V = np.stack([Xg + OVI_L / 2, Y0, Zg], -1)
        self.m_ovi = _oven_aine(hk, self.iskut[0][0] if self.iskut else 0, *((KESAOVI, .12) if self.kesa else ()))
        lev = self.ovilevy = Q.verkko("ovi", V.reshape(-1, 3), F, self.m_ovi, dict(paikka=np.stack([Xg, 0 * Xg, Zg], -1).reshape(-1, 3), syy=(np.stack([Xg, 0 * Xg, Zg], -1) + si[:, None]).reshape(-1, 3),
                                      lankku=np.stack([np.broadcast_to(us[:, None], Xg.shape), Zg / 1.45 + si[:, None, 0], 0 * Xg], -1).reshape(-1, 3), sat=np.repeat(r.random(5)[lau], nz)))
        lev.parent = sa
        ru = Laudat("ovirunko", m_puu("Oven sisapuoli", KESAOVI if self.kesa else OVI_VARI, kulunut=.12 if self.kesa else .4), sa, .002, 23)
        ru.lisaa((OVI_L / 2, .029, K_ / 2), (OVI_L - .001, .040, K_ - .001)); ru.valmis()
        self._heloitus(sa, luk, kahva)
        # railojen valo hänen kasvoilleen ja kuistille
        rl = self.railovalo = N.valo(o.s, (0, OVI_Y - .035, LAT + 1.3), (0, -2, LAT + 1.3), 0, .3, KULTA, "Railojen valo")
        rl.data.shape, rl.parent, rl.visible_camera, rl.visible_glossy = "RECTANGLE", isa, False, False
        if hk is not None:
            fx = np.clip(((Xg + OVI_L / 2) / hk.PX).astype(int), 0, hk.W - 1)
            fz = np.clip((Zg / hk.PX).astype(int), 0, hk.H - 1)
            S_, W_, B_ = hk.s[fz, fx], hk.w[fz, fx], hk.synty[fz, fx]
            puoli = np.sign(arvo(Xg, Zg * .12, .02, 1, 8))
        def f(t, i):
            a = float(auki(t))
            y = kul = 0.0
            for t0, k, v in self.iskut:
                d = t - t0
                if -.02 < d < .8:
                    q = v * math.exp(-max(d, 0) / .085) * math.cos(2 * math.pi * 9 * max(d, 0))
                    y += .0075 * q; kul += .004 * q
            y += .0035 * float(tarina(t)) * math.sin(t * 71) + .002 * float(tarina(t)) * math.sin(t * 113 + 1)
            sa.location = (-OVI_L / 2, OVI_Y + max(y, -.004), LAT + .034)
            sa.rotation_euler = (0, 0, 1.78 * a + abs(kul))
            v = float(valo(t))
            nak = S01(a, .0, .04)
            va.data.energy, ha.data.energy = 4200 * v * nak, 26 * v * S01(a, .0, .6)
            va.hide_render = ha.hide_render = v * nak < 1e-4
            DE._saada(self.m_etei, "teho", 6.5 * v)
            if hk is not None:
                n = sum(float(S01(t, t0, t0 + .12)) * v_ for t0, _, v_ in self.iskut)
                le, w = min(1.35, .80 + .12 * n), float(rv(t))
                for nimi, q in (("aika", t - self.iskut[0][0]), ("leveys", le), ("valo", w)):
                    DE._saada(self.m_ovi, nimi, q)
                ik = np.clip((t - B_) / .10, 0, 1)
                d = (ik * le - S_) * W_
                nos = np.where(ik > 0, np.clip(1 + d / .012, 0, 1) * np.clip(-d / .001 + 1, 0, 1), 0) * np.clip(W_ / .006, 0, 1.3)
                Y = Y0 - .0042 * nos * (.55 + .45 * puoli) * ik + .0045 * np.clip(d / .003, 0, 1)
                C = V.copy(); C[..., 1] = Y
                lev.data.vertices.foreach_set("co", C.astype(np.float32).ravel()); lev.data.update()
                au = [(S01(t, k[0], k[0] + .15) * k[3], k) for k in hk.keskukset]
                s_ = sum(q for q, _ in au)
                rl.hide_render = s_ * w < 1e-3
                if s_ > 1e-3:
                    xs, zs = (sum(q * k[j] for q, k in au) / s_ for j in (1, 2))
                    sz = max(.0, max(k[2] for q, k in au if q > 0) - min(k[2] for q, k in au if q > 0))
                    rl.location = (xs, OVI_Y - .035, LAT + zs)
                    rl.data.size, rl.data.size_y, rl.data.energy = .14, .45 + sz, 7.5 * s_ * w
            else:
                rl.hide_render = True
        o.joka(f)

    def _heloitus(self, sa, luk, kahva):
        """Rautakahva, peitelevy vanhan avaimenreiän paikalla ja älylukko."""
        o, x = self.o, OVI_L / 2 + .375
        m, s, ul = uusi("Vanha rauta")
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        ru = s.m("ADD", s.m("MULTIPLY", s.ala(s.kohina(P, 90, 8, .78), .50, .62), .55), s.m("MULTIPLY", s.ala(s.kohina(P, 14, 5, .6), .45, .7), .3))
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(ru, (.10, .098, .095), (.075, .030, .013)), "Metallic": s.m("SUBTRACT", 1, s.m("MULTIPLY", ru, .9)), "Roughness": s.ala(ru, 0, 1, .34, .85), "Normal": s.kuoppa(s.kohina(P, 130, 4), .4, .0015)}).outputs[0], ul.inputs[0])
        osat = [Q.laatikot("kahvalevy", [(x, -.004, 1.0)], [(.042, .007, .20)], m, viiste=.003)]
        for z in (.915, 1.085):
            osat.append(self._ruuvi(x, -.008, z, .006, m))
        for q in osat:
            q.parent = sa
        self.kahvan_isa = PY._tyhja("kahva", (x, 0, 1.005), 0, sa)
        a = np.linspace(0, 1, 22)
        p = np.stack([-.115 * S01(a, .28, 1.0) * 1.0, -.052 * np.minimum(1, a / .30) ** .8 - .004 * np.sin(a * 3), .008 * np.sin(a * np.pi) - .012 * S01(a, .75, 1)], 1)
        va = Q.putki("kahva", p, .0085 + .0020 * np.sin(np.pi * np.clip(a * 1.2 - .2, 0, 1)), m, 16)
        pa = Q.putki("kahvan_paa", [p[-1] + [.002, 0, 0], p[-1] + [-.004, 0, -.001], p[-1] + [-.0075, 0, -.002], p[-1] + [-.0085, 0, -.002]], [.0083, .0088, .006, .0005], m, 16)
        va.parent = pa.parent = self.kahvan_isa
        # peitelevy: uusi kirkas teräs vanhassa ovessa
        te = Q.m_yks("Harjattu teras", (.42, .43, .44), .34, .9)
        q = [Q.laatikot("peitelevy", [(x, -.0035, .795)], [(.052, .004, .088)], te, viiste=.0015)] + [self._ruuvi(x + a_, -.0058, .795 + b_, .0036, te) for a_ in (-.019, .019) for b_ in (-.036, .036)]
        # älylukko
        mu = N.aine("Lukon runko", (.012, .012, .014), .38, .3)
        q += [Q.laatikot("lukko", [(x, -.012, 1.245)], [(.070, .024, .152)], mu, viiste=.009)]
        W, H_ = (800, 1760) if os.environ.get("TARKKA") == "1" else (200, 440)
        ala, K = (-.031, .031, -.068, .068), np.zeros((H_, W), np.float32)
        px, V7 = .062 / W, {"1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "0": "abcdef"}
        J = dict(a=(0, 1, 1, 1), b=(1, 1, 1, .5), c=(1, .5, 1, 0), d=(0, 0, 1, 0), e=(0, .5, 0, 0), f=(0, 1, 0, .5), g=(0, .5, 1, .5))
        for i, c in enumerate("123456789 0 "):
            cx, cz = (i % 3 - 1) * .0175 - .0026, .026 - (i // 3) * .0225 - .0042
            _piirra(K, ala, [(cx + J[k][0] * .0052, cz + J[k][1] * .0084, cx + J[k][2] * .0052, cz + J[k][3] * .0084) for k in V7.get(c, "")], .00085, 1, False)
        m, s, ul = uusi("Lukon lasi")
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("paikka")})
        g = _kuvasta(s, _kuva("Numerot", (K, K, K)), k.outputs[0], k.outputs[2], ala)
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.004, .004, .005), "Roughness": .05, "Specular IOR Level": .6, "Emission Color": (.75, .85, 1.0), "Emission Strength": s.m("MULTIPLY", g.outputs[0], s.arvo("teho", .5))}).outputs[0], ul.inputs[0])
        a, b = .031, .068
        L = Q.verkko("lukon_lasi", [(x - a, -.0245, 1.245 - b), (x + a, -.0245, 1.245 - b), (x + a, -.0245, 1.245 + b), (x - a, -.0245, 1.245 + b)], [(0, 1, 2, 3)], m, dict(paikka=[(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)]))
        self.m_lukko, self.m_led = m, Q.m_valo("Lukon valo", (1, 1, 1), 1.0)
        le = self.led = Q.laatikot("lukon_led", [(x, -.0248, 1.245 + .052)], [(.0060, .0012, .0060)], self.m_led, viiste=.0016)
        d = bpy.data.lights.new("Lukon valo", "POINT")
        d.shadow_soft_size = .004
        lv = self.lukon_valo = bpy.data.objects.new("Lukon valo", d)
        o.s.collection.objects.link(lv)
        lv.location = (x, -.045, 1.245 + .052)
        for w in (*q, L, le, lv):
            w.parent = sa
        em = next(n for n in self.m_led.node_tree.nodes if n.type == "EMISSION")
        def f(t, i):
            c, v = luk(t)
            em.inputs[0].default_value = (*c, 1)
            DE._saada(self.m_led, "teho", 22 * v)
            DE._saada(self.m_lukko, "teho", .03 + .22 * v)
            d.color, d.energy = c, .045 * v
            self.kahvan_isa.rotation_euler = (0, -.62 * float(kahva(t)), 0)
        o.joka(f)

    def levita_led(self, koko):
        """Epätarkkana merkkivalo piirtyy rakeisena, koska pieneen pisteeseen osuu liian harva säde. koko(t) = kuinka moninkertaisena se näkyy; kirkkaus laskee samassa suhteessa, joten linssin läpi tulee yhtä paljon valoa."""
        x, z = OVI_L / 2 + .375, 1.245 + .052

        def f(t, i):
            k = float(koko(t))
            self.led.scale, self.led.location = (k, 1, k), (x * (1 - k), 0, z * (1 - k))
            n = self.m_led.node_tree.nodes["teho"].outputs[0]
            n.default_value /= k * k
        self.o.joka(f)

    def _ruuvi(self, x, y, z, r, mat):
        q = PY.sorvi("ruuvi", [(.0001, -r * .55), (r * .7, -r * .45), (r, 0), (r, r * .5)], mat, 16)
        q.location = (x, y, z)
        return q

    # ----- ovenpieli -----
    def _pieli(self, murtuu):
        self.murtuu = murtuu
        self.lento = palan_lento(**PALA_ALKU)
        m, isa = m_pieli(self.kesa), self.isa
        self.m_pieli = m
        a, b, zk = _murto(0), _murto(1), sum(PALA_Z) / 2
        y = PIELI_Y + PIELI_P / 2
        for q, k in ((_pielen_osa("pieli_ala", -.0, a, m), 0), (_pielen_osa("pieli_yla", b, OVI_K - .012, m), 0)):
            q.location, q.parent = (PIELI_X, y, LAT), isa
        p = self.pala = _pielen_osa("pala", a, b, m, zk)
        p.parent = isa
        if murtuu is None:
            p.location = (PIELI_X, y, LAT + zk)
        elif murtuu == "poissa":
            p.hide_render = True
        else:
            from mathutils import Matrix
            P, E, ed = [], [], None
            for t in self.o.t:
                c, R = self._pala(t) if t > murtuu else (np.array([PIELI_X, y, LAT + zk]), np.eye(3))
                e = Matrix(R.tolist()).to_euler("XYZ", ed) if ed else Matrix(R.tolist()).to_euler("XYZ")
                ed = e
                P.append(c); E.append(tuple(e))
            PY._polku(self.o, p, np.array(P), np.array(E))
            sl = Lento("pielen_salot", _m_sale(), pohja_kuisti, siemen=18, venytys=(.30, .22, 3.2), isa=isa)
            for z in PALA_Z:
                sl.isku(murtuu, (PIELI_X, PIELI_Y - .01, LAT + z), (.25, -1, .3), n=13, nopeus=1.7, koko=.008, hajonta=.7, ala=(.05, .006, .02))
            sl.valmis()
            sl.ob.data.attributes.new("syy", "FLOAT_VECTOR", "POINT"); sl.ob.data.attributes.new("maalattu", "FLOAT", "POINT")
            sl.ob.data.attributes["syy"].data.foreach_set("vector", (sl.V0.reshape(-1, 3) + 5).astype(np.float32).ravel())
            self.o.joka(lambda t, i: sl.paivita(t))

    def irtopala(self, nimi="irtopala"):
        """Sama pala irtokappaleena, esimerkiksi käteen. Origo palan keskellä; x = leveys (14,5 cm), -y = nimen puoli, z = pituus (noin 47 cm, nimi yläpäässä)."""
        q = bpy.data.objects.new(nimi, self.pala.data)
        self.o.s.collection.objects.link(q)
        return q

    # ----- ikkunat -----
    def _ikkunat(self, ik, verho):
        o, isa = self.o, self.isa
        f = {k: ajassa(v) for k, v in ik.items()}
        self.ikkuna_f, lasi = f, m_lasi()
        ka = Laudat("puitteet", self.valk, isa, .003, 31)
        kul = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])
        def puite(M, a, b, c, d, nx, nz, R, nimi):
            p = .045
            for (x, z), k in (((a + p / 2, (c + d) / 2), (p, .05, d - c)), ((b - p / 2, (c + d) / 2), (p, .05, d - c)), (((a + b) / 2, c + p / 2), (b - a, .05, p)), (((a + b) / 2, d - p / 2), (b - a, .05, p))):
                ka.lisaa(M(x, .045, z), k, R)
            for i in range(1, nx):
                ka.lisaa(M(a + (b - a) * i / nx, .045, (c + d) / 2), (.045 if nx < 4 else .03, .044, d - c - .06), R)
            for j in range(1, nz):
                ka.lisaa(M((a + b) / 2, .045, c + (d - c) * (.68 if nz == 2 else j / nz)), (b - a - .06, .036, .030), R)
            V = [M(x, .045, z) for x, z in ((a, c), (b, c), (b, d), (a, d))]
            q = Q.verkko("lasi_" + nimi, V, [(0, 1, 2, 3)], lasi); q.parent = isa
        su = lambda x, y, z: (x, y, z)
        for n in ("iso", "vasen"):
            puite(su, *self.aukot[n], 3 if n == "iso" else 2, 2, None, n)
        a, b, c, d = PAATY[0] - PAATY[1] / 2, PAATY[0] + PAATY[1] / 2, PAATY[3], PAATY[3] + PAATY[2]
        Mp = lambda x, y, z: (X1 - y, x, z)
        puite(Mp, a, b, c, d, 2, 2, kul, "paaty")
        ka.valmis()
        # pienet ikkunat: verho ja takana hämärä huone
        self.m_ver = {}
        for n, M, (a_, b_, c_, d_) in (("vasen", su, self.aukot["vasen"]), ("paaty", Mp, (a, b, c, d))):
            m = self.m_ver[n] = m_pitsi(True)
            for x0, x1 in ((a_ - .03, a_ + (b_ - a_) * .40), (b_ - (b_ - a_) * .40, b_ + .03)):
                self._verho(M, x0, x1, c_ - .05, d_ + .03, .115, m, "verho_" + n)
            mt = Q.m_valo("Takahuone_" + n, (1.0, .50, .20), 0)
            self.m_ver[n + "_taka"] = mt
            q = Q.verkko("takahuone_" + n, [M(x, 1.0, z) for x, z in ((a_ - 1, c_ - .7), (b_ + 1, c_ - .7), (b_ + 1, d_ + .7), (a_ - 1, d_ + .7))], [(0, 1, 2, 3)], mt)
            q.parent = isa
            lv = N.valo(o.s, M((a_ + b_) / 2, .75, d_ - .1), M((a_ + b_) / 2, -2.5, 0), 0, .5, LAMMIN, "Ikkunan valo")
            lv.parent, lv.visible_camera, lv.visible_glossy = isa, False, False
            def g(t, i, n=n, m=m, mt=mt, lv=lv):
                v = float(f[n](t))
                DE._saada(m, "teho", .55 * v); DE._saada(mt, "teho", .75 * v)
                lv.data.energy, lv.hide_render = 42 * v, v < 1e-4
            o.joka(g)
        self._huone(f["iso"], ajassa(verho))

    def _verho(self, M, x0, x1, z0, z1, y, mat, nimi, poimu=.045):
        nx, nz = 60, 30
        u, w = np.linspace(0, 1, nx), np.linspace(0, 1, nz)
        U, W = np.meshgrid(u, w, indexing="ij")
        X = x0 + (x1 - x0) * U
        fa = X / poimu * 2 * np.pi
        Y = y + .013 * np.sin(fa + .5 * np.sin(W * 2)) * (.6 + .4 * (1 - W)) + .004 * np.sin(fa * .37 + 3 * W)
        Z = z0 + (z1 - z0) * W
        P = np.array([M(a, b, c) for a, b, c in zip(X.ravel(), Y.ravel(), Z.ravel())])
        i = np.arange(nx * nz).reshape(nx, nz)
        q = Q.verkko(nimi, P, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), mat, dict(kangas=np.stack([(U * (x1 - x0) * 1.7).ravel(), 0 * U.ravel(), (W * (z1 - z0)).ravel()], 1)), silea=True)
        q.parent = self.isa
        return q, P, U, W

    def _huone(self, f, verho):
        """Ison ikkunan takana oikea huone: pöytä, tuoli, höyryävä kuppi, lamppu ja takaseinä."""
        o, isa = self.o, self.isa
        a, b, y0, y1, z0, z1 = 1.02, X1 - 1.15, .2, 3.7, LAT, LAT + 2.45
        m, s, ul = uusi("Tapetti")
        q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Object")})
        x = s.m("ADD", q.outputs[0], q.outputs[1])
        rai = s.ala(s.m("SINE", s.m("MULTIPLY", x, 2 * math.pi / .11)), -.2, .2)
        kuk = s.ala(s.n("ShaderNodeTexVoronoi", {"Vector": s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", x, .11), "Y": s.m("DIVIDE", q.outputs[2], .16)}), "Scale": 1.0, "Randomness": .0}, "Distance"), .26, .20)
        v = s.vari(s.m("MULTIPLY", rai, .35), (.40, .33, .21), (.30, .27, .17))
        v = s.vari(s.m("MULTIPLY", kuk, .55), v, (.26, .11, .06))
        v = s.vari(s.ala(s.kohina(s.n("ShaderNodeTexCoord", ulos="Object"), 1.6, 5), .4, .8, 0, .5), v, s.v("MULTIPLY", v, (.6, .55, .45)))
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .85}).outputs[0], ul.inputs[0])
        V = lambda *P: Q.verkko("huone", P, [(0, 1, 2, 3)], m)
        os_ = [V((a, y1, z0), (b, y1, z0), (b, y1, z1), (a, y1, z1)), V((a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0, z1)), V((b, y1, z0), (b, y0, z0), (b, y0, z1), (b, y1, z1))]
        os_.append(Q.verkko("huoneen_katto", [(a, y0, z1), (a, y1, z1), (b, y1, z1), (b, y0, z1)], [(0, 1, 2, 3)], N.aine("Sisakatto", (.42, .38, .31), .8)))
        for q in os_:
            q.parent = isa
        pu = m_puu("Lattiapuu", (.17, .085, .035), (.20, .11, .05), kulunut=.5, marka=0, lika=.2)
        hu = m_puu("Huonekalu", (.10, .042, .018), (.17, .085, .04), kulunut=.30, marka=0, lika=.1)
        mv = m_puu("Paneeli", (.33, .34, .28), (.2, .13, .08), kulunut=.25, marka=0, lika=.2)
        g = Laudat("huoneen_lattia", pu, isa, .002, 41)
        for i in range(24):
            g.lisaa(((a + b) / 2, y0 + (i + .5) * (y1 - y0) / 24, z0 - .012), (b - a, (y1 - y0) / 24 - .003, .024))
        g.valmis()
        g = Laudat("paneelit", mv, isa, .003, 42)
        for i in range(36):
            g.lisaa((a + (i + .5) * (b - a) / 36, y1 - .010, z0 + .46), ((b - a) / 36 - .003, .018, .92))
        g.lisaa(((a + b) / 2, y1 - .022, z0 + .94), (b - a, .036, .05)).lisaa(((a + b) / 2, y1 - .018, z0 + .05), (b - a, .03, .10)).valmis()
        # pöytä ikkunan lähellä, tuoli sen takana
        g, px, py, pz = Laudat("poyta", hu, isa, .005, 43), 2.70, 1.35, z0 + .74
        for i in range(5):
            g.lisaa((px, py + (i - 2) * .15, pz - .015), (1.25, .148, .030))
        for sx in (-1, 1):
            for sy in (-1, 1):
                g.lisaa((px + sx * .55, py + sy * .30, (pz + z0 - .03) / 2), (.06, .06, pz - z0 - .03))
            g.lisaa((px + sx * .55, py, pz - .08), (.025, .55, .09))
        g.lisaa((px, py - .30, pz - .08), (1.05, .025, .09)).lisaa((px, py + .30, pz - .08), (1.05, .025, .09))
        tx, ty = px + .22, py + .66
        g.lisaa((tx, ty, z0 + .45), (.42, .40, .035))
        for sx in (-1, 1):
            g.lisaa((tx + sx * .18, ty - .17, z0 + .22), (.036, .036, .44)).lisaa((tx + sx * .18, ty + .18, z0 + .48), (.036, .036, .96))
        for z in (.62, .74, .88):
            g.lisaa((tx, ty + .18, z0 + z), (.34, .018, .065))
        g.valmis()
        # hylly ja kello takaseinällä, kehystetty kuva
        g = Laudat("hylly", hu, isa, .004, 44)
        g.lisaa((1.75, y1 - .12, z0 + 1.62), (.95, .20, .026)).lisaa((1.75, y1 - .12, z0 + 1.28), (.95, .20, .026)).lisaa((1.29, y1 - .12, z0 + 1.45), (.024, .20, .46)).lisaa((2.21, y1 - .12, z0 + 1.45), (.024, .20, .46))
        for (kx, kz, kw, kh) in ((3.35, 1.62, .46, .36),):
            for sx, sz, w_, h_ in ((0, .5, 1, 0), (0, -.5, 1, 0), (.5, 0, 0, 1), (-.5, 0, 0, 1)):
                g.lisaa((kx + sx * kw, y1 - .015, z0 + kz + sz * kh), (kw + .03 if w_ else .03, .025, kh + .03 if h_ else .03))
        g.valmis()
        Q.laatikot("kuva", [(3.35, y1 - .006, z0 + 1.62)], [(.46, .008, .36)], N.aine("Kuva", (.20, .24, .22), .35)).parent = isa
        r, kk, ks = np.random.default_rng(2), [], []
        xx = 1.34
        while xx < 2.12:
            w = r.uniform(.018, .042); h = r.uniform(.17, .25)
            if r.random() < .85:
                kk.append((xx + w / 2, y1 - .11, z0 + 1.293 + h / 2)); ks.append((w - .002, .14, h))
            xx += w
        m, s, ul = uusi("Kirjat")
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.n("ShaderNodeHueSaturation", {"Hue": s.m("ADD", .45, s.m("MULTIPLY", s.attr("sat", "Fac"), .22)), "Saturation": .8, "Value": s.m("ADD", .4, s.attr("sat", "Fac")), "Color": (.20, .07, .04)}), "Roughness": .6}).outputs[0], ul.inputs[0])
        Q.laatikot("kirjat", kk, ks, m, viiste=.002).parent = isa
        # kuppi ja aluslautanen
        po = N.aine("Posliini", (.70, .67, .60), .14)
        kx, ky = px - .16, py - .16
        self.kuppi = np.array([kx, ky, pz + .05])
        for nimi, pr, mat in (("kuppi", [(.0005, .004), (.024, .004), (.027, .008), (.036, .030), (.041, .068), (.0385, .068), (.0335, .032), (.024, .012), (.0005, .011)], po), ("lautanen", [(.0005, .001), (.045, .002), (.072, .012), (.0715, .014), (.045, .0055), (.0005, .004)], po), ("kahvi", [(.0005, .056), (.0375, .056)], N.aine("Kahvi", (.020, .008, .003), .08))):
            q = PY.sorvi(nimi, pr, mat, 40)
            q.location, q.rotation_euler, q.parent = (kx, ky, pz + (.004 if nimi != "lautanen" else 0)), (math.pi / 2, 0, .4), isa
        t = np.linspace(-1.35, 1.35, 14)
        q = Q.putki("kupin_korva", np.stack([kx + .036 + .022 * np.cos(t), np.full(14, ky), pz + .042 + .020 * np.sin(t)], 1), .0035, po, 10); q.parent = isa
        # höyry
        m, s, ul = uusi("Hoyry")
        q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("kangas")})
        x, z = q.outputs[0], q.outputs[2]
        ai = s.arvo("aika", 0)
        kie = s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(s.n("ShaderNodeCombineXYZ", {"X": 3.0, "Y": s.m("MULTIPLY", s.m("SUBTRACT", z, s.m("MULTIPLY", ai, .10)), 11)}), 1.0, 2), .5), s.m("MULTIPLY", z, .45))
        xk = s.m("SUBTRACT", x, kie)
        n_ = s.kohina(s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", xk, 55), "Y": s.m("MULTIPLY", s.m("SUBTRACT", z, s.m("MULTIPLY", ai, .13)), 16), "Z": s.m("MULTIPLY", ai, .25)}), 1.0, 4, .55, .6)
        al = s.m("MULTIPLY", s.ala(n_, .45, .72), s.m("MULTIPLY", s.ala(s.m("ABSOLUTE", xk), s.m("ADD", .022, s.m("MULTIPLY", z, .12)), .004), s.m("MULTIPLY", s.ala(z, .0, .03), s.ala(z, .26, .08))))
        e = s.n("ShaderNodeEmission", {"Color": (1.0, .80, .56), "Strength": s.arvo("teho", 0)})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", al, .55), 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        w = .07
        ho = Q.verkko("hoyry", [(kx - w, ky, pz + .055), (kx + w, ky, pz + .055), (kx + w, ky, pz + .335), (kx - w, ky, pz + .335)], [(0, 1, 2, 3)], m, dict(kangas=[(-w, 0, 0), (w, 0, 0), (w, 0, .28), (-w, 0, .28)]))
        ho.parent, ho.visible_shadow, ho.visible_diffuse, m_h = isa, False, False, m
        # lamppu pöydän päällä
        lz = z0 + 1.62
        va = N.aine("Varjostin", (.55, .40, .20), .7)
        va.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, .50, .16, 1)
        q = PY.sorvi("varjostin", [(.035, .15), (.05, .148), (.13, .07), (.185, -.02), (.182, -.021), (.127, .067), (.05, .143)], va, 48)
        q.location, q.rotation_euler, q.parent = (px, py, lz), (math.pi / 2, 0, 0), isa
        q = Q.putki("lampun_johto", [(px, py, lz + .14), (px, py, z1 - .3), (px, py, z1)], .004, self.tumma, 8); q.parent = isa
        self.m_poltin = Q.m_valo("Hehkulamppu", (1.0, .66, .32), 0)
        q = PY.sorvi("poltin", [(.001, -.035), (.018, -.028), (.028, -.004), (.024, .02), (.013, .045), (.012, .09)], self.m_poltin, 24)
        q.location, q.rotation_euler, q.parent, q.visible_shadow = (px, py, lz + .02), (math.pi / 2, 0, 0), isa, False
        d = bpy.data.lights.new("Huoneen lamppu", "POINT")
        d.color, d.shadow_soft_size = LAMMIN, .03
        lv = self.huonelamppu = bpy.data.objects.new("Huoneen lamppu", d)
        o.s.collection.objects.link(lv)
        lv.location, lv.parent = (px, py, lz - .035), isa
        ul_ = self.ikkunavalo = N.valo(o.s, (IKKUNAT["iso"][0], .085, IKKUNAT["iso"][3] + .95), (IKKUNAT["iso"][0], -2.6, 0), 0, 1.0, LAMMIN, "Ikkunan valo")       # huoneen yhteinen hohto pihalle
        ul_.data.shape, ul_.data.size, ul_.data.size_y, ul_.parent, ul_.visible_camera, ul_.visible_glossy = "RECTANGLE", 1.3, .35, isa, False, False
        # verhot: kaksi sivuverhoa ja kappa
        a, b, c, d_ = self.aukot["iso"]
        mp = m_pitsi()
        su = lambda x, y, z: (x, y, z)
        self._verho(su, a - .04, b + .04, d_ - .25, d_ + .04, .150, mp, "kappa", .06)
        Vv = [self._verho(su, a - .04, a + .36, c - .06, d_ + .02, .125, mp, "verho_vasen"), self._verho(su, b - .36, b + .04, c - .06, d_ + .02, .125, mp, "verho_oikea")]
        emv = va.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        def g(t, i):
            v, k = float(f(t)), float(verho(t))
            d.energy, ul_.data.energy = 60 * v, 30 * v
            lv.hide_render = ul_.hide_render = v < 1e-4
            emv.default_value = 1.1 * v
            DE._saada(self.m_poltin, "teho", 38 * v); DE._saada(m_h, "teho", .85 * v); DE._saada(m_h, "aika", t - o.t0)
            q, P, U, W = Vv[0]                                                          # vasen verho, ovea lähinnä: joku raottaa sitä
            D = P.copy()
            D[:, 0] += (-.085 * k * np.exp(-((W - .52) / .24) ** 2) * U + .016 * k * np.sin(7 * W + 2.2 * t) * (1 - W) * U).ravel()
            D[:, 1] += (.05 * k * np.exp(-((W - .52) / .20) ** 2) * U ** 2).ravel()
            q.data.vertices.foreach_set("co", D.astype(np.float32).ravel()); q.data.update()
        o.joka(g)

    # ----- katon lumi -----
    A_, V0_ = 4.3, 1.1                                                                  # liu'un kiihtyvyys (m/s2) ja alkunopeus

    def _rinne(self, s, h):
        """Matka räystäältä ylös s ja korkeus katon pinnasta h -> (y, z)."""
        c, q = math.cos(KALT), math.sin(KALT)
        return -ULKO + s * c - h * q, RAY_Z + s * q + h * c

    def _katon_lumi(self, luisu):
        self.luisu, isa = luisu, self.isa
        Lr = (SYV / 2 + ULKO) / math.cos(KALT)
        x0, x1 = X0 - .36, X1 + .36
        def patja(nimi, taka):
            nx, ns = 170, 84
            g = lambda n: (np.sin(np.linspace(-1, 1, n) * np.pi / 2) * .4 + np.linspace(-1, 1, n) * .6 + 1) / 2
            U, W = np.meshgrid(g(nx), g(ns), indexing="ij")
            X, S_ = x0 + (x1 - x0) * U, -.09 + (Lr + .09) * W
            r_ = .30
            d1 = np.clip((r_ - np.minimum(X - x0, x1 - X)) / r_, 0, 1)
            d2 = np.clip((r_ - (S_ + .09)) / r_, 0, 1)
            e = np.sqrt(np.clip(1 - np.clip(np.hypot(d1, d2), 0, 1) ** 2.4, 0, 1))
            h = e * (.30 + .07 * arvo(X, S_, 1.6, 4, 14) + .025 * arvo(X, S_, .22, 3, 15) + .06 * (1 - W))
            i = np.arange(nx * ns).reshape(nx, ns)
            F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
            y, z = self._rinne(S_, h)
            ob = Q.verkko(nimi, np.stack([X, y if not taka else SYV - y, z], -1).reshape(-1, 3), F if not taka else F[:, ::-1], self.lumi, silea=True)
            ob.parent = isa
            return ob, X, S_, h
        self.takalumi = patja("takalumi", True)[0]
        ob, X, S_, h = patja("katon_lumi", False)
        self.kattolumi = ob
        if luisu is None:
            return
        if luisu == "poissa":
            ob.hide_render = True
            return
        viive = lambda x: .10 + .09 * arvo(x, 0 * np.asarray(x), 1.3, 2, 44)                # lappeen kohdat irtoavat hieman eri aikaan
        A_, V0_, t0 = self.A_, self.V0_, luisu
        def matka(a):
            a = np.maximum(a, 0)
            return V0_ * a + A_ * a * a / 2
        def paivita(t, i):
            a = np.maximum(t - t0 - viive(X), 0)
            s = S_ - matka(a)
            yli = np.maximum(-.09 - s, 0)
            v = np.sqrt(V0_ ** 2 + 2 * A_ * np.maximum(S_, 0)) + .1
            dt = np.minimum(yli / v, .13)                                                  # reunan yli taittunut kieleke; siitä eteenpäin lumi on paakkuina
            hh = h * np.clip(1 - yli / .55, 0, 1) * (1 + .20 * S01(a, 0, .3) * arvo(X * 1.7, S_, .28, 3, 51))
            y, z = self._rinne(np.maximum(s, -.09), hh)
            y, z = y - v * math.cos(KALT) * dt, z - v * math.sin(KALT) * dt - 4.9 * dt * dt
            ob.data.vertices.foreach_set("co", np.stack([X, y, z], -1).astype(np.float32).ravel()); ob.data.update()
            ob.hide_render = bool((s < -.6).all())
        self.o.joka(paivita)
        r = np.random.default_rng(6)
        lk = self.vyory = Lento("vyory", self.lumi, pohja_katos, siemen=7, lumi=True, liuku=lambda x, y: np.where((np.abs(x) < KAT_X) & (y > -KAT_Y), 7.0, 0.0), isa=isa, T_=3.2)
        for n, koko in ((420, .150), (900, .075), (1700, .030)):
            x, s = r.uniform(x0 + .1, x1 - .1, n), Lr * r.random(n)
            te = t0 + viive(x) + (-V0_ + np.sqrt(V0_ ** 2 + 2 * A_ * s)) / A_
            v = np.sqrt(V0_ ** 2 + 2 * A_ * s) * r.uniform(.8, 1.08, n)
            hh = r.uniform(0, .30, n)
            y, z = self._rinne(np.full(n, .05), hh)
            vv = np.stack([r.normal(0, .30, n), -v * math.cos(KALT) + r.normal(0, .25, n), -v * math.sin(KALT) + r.normal(.1, .35, n)], 1)
            lk.osat.append((te, np.stack([x, y, z], 1), vv, koko * r.lognormal(0, .40, n), r.normal(size=(n, 3)), np.zeros(n)))
        self._puuteri(t0, viive, x0, x1, Lr)
        lk.valmis()
        self.o.joka(lambda t, i: lk.paivita(t))
        # pöly
        R = []
        for k in range(150):
            x, s = r.uniform(x0, x1), Lr * r.random()
            te = t0 + float(viive(x)) + (-V0_ + math.sqrt(V0_ ** 2 + 2 * A_ * s)) / A_
            v = math.sqrt(V0_ ** 2 + 2 * A_ * s)
            y, z = self._rinne(0, .15)
            R.append((te, x, y - .1, z, r.normal(0, .3), -v * .75, -v * .7 - 1.2, r.uniform(.40, .80), r.uniform(1.8, 3.4)))
            if k % 2:                                                                    # maahan osuva lumi puhaltaa pölyn ulos
                R.append((te + .62, x, y - .5 - v * .62, .30, r.normal(0, .7), -1.6 - r.random(), .55, r.uniform(.6, 1.15), r.uniform(2.4, 4.4)))
        self.poly = ME.Pilvet(self.o, R, vajoaa=.35, tuuli=(.1, -.15), tiheys=2.6, vokseli=.14, pyorre=.35)
        self.poly.ob.parent = isa

    def _puuteri(self, t0, viive, x0, x1, Lr, n=26000):
        """Hieno irtolumi vyöryn joukossa: putoaa hitaammin ja jää leijumaan."""
        r = np.random.default_rng(66)
        x, s = r.uniform(x0, x1, n), Lr * r.random(n)
        te = t0 + viive(x) + (-self.V0_ + np.sqrt(self.V0_ ** 2 + 2 * self.A_ * s)) / self.A_ + r.exponential(.05, n)
        v = np.sqrt(self.V0_ ** 2 + 2 * self.A_ * s) * r.uniform(.5, 1.1, n)
        y, z = self._rinne(np.zeros(n), r.uniform(0, .36, n))
        p0, v0 = np.stack([x, y, z], 1), np.stack([r.normal(0, .5, n), -v * math.cos(KALT) + r.normal(0, .5, n), -v * math.sin(KALT) + r.normal(.2, .6, n)], 1)
        ko, vt, f = .0055 * r.lognormal(0, .55, n), r.uniform(1.6, 7.0, n), r.uniform(0, 6.28, (n, 3))
        me = bpy.data.meshes.new("puuteri"); me.vertices.add(n); me.attributes.new("koko", "FLOAT", "POINT")
        ob = bpy.data.objects.new("puuteri", me); self.o.s.collection.objects.link(ob); PP.pallot(ob, self.lumi); ob.parent = self.isa
        def f_(t, i):
            a = np.maximum(t - te, 0)
            c = 9.81 / vt
            e = (1 - np.exp(-c * a)) / c
            q = p0 + v0 * e[:, None]
            q[:, 2] -= vt * (a - e)
            q += (.10 * np.minimum(a, 2))[:, None] * np.sin(f + a[:, None] * [2.1, 1.7, 1.9])
            me.vertices.foreach_set("co", q.astype(np.float32).ravel())
            me.attributes["koko"].data.foreach_set("value", np.where((t > te) & (q[:, 2] > .05), ko, 0).astype(np.float32))
            w = np.exp(-c * a)[:, None]
            _nopeus(me, v0 * w - np.array([0, 0, 1.0]) * vt[:, None] * (1 - w)); me.update(); ob.update_tag()
        self.o.joka(f_)

    # ----- jääpuikot -----
    def _puikot(self, luisu):
        r, V, F, n = np.random.default_rng(17), [], [], 0
        self.puikot = []
        def puikko(x, y, z, L, w):
            nonlocal n
            k, m = 7, 8
            u = np.linspace(0, 1, k)
            ra = w * (1 - u) ** .75 * (1 + .16 * np.sin(u * 19 + r.uniform(0, 6))) + .0014
            a = np.linspace(0, 2 * np.pi, m, endpoint=False)
            tai = r.normal(0, .02, 2)
            P = np.stack([x + tai[0] * L * u[:, None] ** 2 + ra[:, None] * np.cos(a), y + tai[1] * L * u[:, None] ** 2 + ra[:, None] * np.sin(a), np.broadcast_to(z - L * u[:, None], (k, m))], -1).reshape(-1, 3)
            i, j = np.arange(k - 1)[:, None] * m + np.arange(m), np.arange(k - 1)[:, None] * m + (np.arange(m) + 1) % m
            V.append(P); F.append(np.stack([i, i + m, j + m, j], -1).reshape(-1, 4) + n); n += k * m
        def tee(nimi):
            nonlocal V, F, n
            q = Q.verkko(nimi, np.concatenate(V), np.concatenate(F), self.jaa, silea=True); q.parent = self.isa
            V, F, n = [], [], 0
            return q
        for x in np.arange(X0 - .3, X1 + .3, .062):
            if r.random() < .72:
                iso = max(0, float(arvo(x, 0, .8, 2, 3)) + .35)
                puikko(x + r.uniform(-.03, .03), -ULKO - .006, RAY_Z - .02, r.uniform(.03, .13) + .34 * iso * r.random(), r.uniform(.006, .013) + .008 * iso)
        q = tee("puikot")
        if luisu is not None:
            if luisu == "poissa":
                q.hide_render = True
            else:                                                                        # lumi vie puikot mennessään
                te = luisu + .12
                def f(t, i, q=q):
                    a = max(0.0, t - te)
                    q.location, q.rotation_euler = (0, -1.3 * a, -4.905 * a * a), (0, 0, 0)
                    q.hide_render = a > .85
                self.o.joka(f)
        for x in np.arange(-KAT_X + .03, KAT_X, .07):
            if r.random() < .62 and abs(x - TIPPA_XY[0]) > .05:
                puikko(x + r.uniform(-.02, .02), -KAT_Y - .015, KAT_Z1 + .005, r.uniform(.03, .13), r.uniform(.005, .010))
        puikko(*TIPPA_XY, KAT_Z1 + .005, .165, .0105)                                       # tästä pisarat lähtevät
        tee("katoksen_puikot")

    # ----- pisarat -----
    def _tippa(self, hetket, valo):
        """Pisara kasvaa puikon kärjessä, putoaa ja osuu lätäkköön täsmälleen annetulla hetkellä."""
        o, isa, self.tipat = self.o, self.isa, sorted(float(q) for q in hetket)
        # vesi
        n1, n2 = 150, 130
        U, W = np.meshgrid(np.linspace(-1.25, 1.25, n1), np.linspace(-1.25, 1.25, n2), indexing="ij")
        X, Y = LATAKKO[0] + U * LATAKKO[2], LATAKKO[1] + W * LATAKKO[3]
        i = np.arange(n1 * n2).reshape(n1, n2)
        m, s, ul = uusi("Latakko")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.010, .009, .008), "Roughness": .025, "IOR": 1.33, "Specular IOR Level": .6, "Normal": s.kuoppa(s.kohina(P, 5, 2), .03, .01)}).outputs[0], ul.inputs[0])
        if self.kesa:                                                                      # kesällä matala sadevesi: savinen pohja kuultaa, ja valoisa seinä ja taivas peilautuvat
            peili = s.m("ADD", .34, s.m("MULTIPLY", s.n("ShaderNodeFresnel", {"IOR": 1.33}), .66, raja=True), raja=True)
            pohja = s.n("ShaderNodeBsdfDiffuse", {"Color": s.vari(s.ala(s.kohina(P, 9, 4, .6), .3, .7), (.075, .058, .036), (.170, .132, .086))})
            s.t.links.new(s.n("ShaderNodeMixShader", {0: peili, 1: pohja, 2: s.n("ShaderNodeBsdfGlossy", {"Color": (.95, .97, 1.0), "Roughness": .03, "Normal": s.kuoppa(s.kohina(P, 5, 2), .03, .01)})}).outputs[0], ul.inputs[0])
        ve = self.vesi = Q.verkko("latakko", np.stack([X, Y, 0 * X - .004], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, silea=True)
        ve.parent = isa
        if not self.tipat:
            return
        R = np.hypot(X - TIPPA_XY[0], Y - TIPPA_XY[1])
        def rengas(t, i):
            z = np.zeros_like(R)
            for h in self.tipat:
                a = t - h
                if 0 < a < 2.6:
                    for c, L, A in ((.30, .060, .0011), (.23, .030, .0004)):
                        z += A * math.exp(-a / .75) * np.cos(2 * np.pi * (R - c * a) / L) * np.exp(-((R - c * a) / (.030 + .045 * a)) ** 2) / (1 + 5 * R)
                    z += -.004 * math.exp(-a / .05) * np.exp(-(R / .012) ** 2)
            ve.data.vertices.foreach_set("co", np.stack([X, Y, z - .004], -1).astype(np.float32).ravel()); ve.data.update()
        o.joka(rengas)
        # pisarat avainruutuina, jotta putoava pisara venyy liike-epäterävyydessä oikein
        m, s, ul = uusi("Pisara")
        g = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.95, .98, 1.0), "Roughness": .0, "IOR": 1.33, "Transmission Weight": 1.0, "Emission Color": (1.0, .78, .48), "Emission Strength": s.arvo("teho", 0)})
        s.t.links.new(g.outputs[0], ul.inputs[0])
        z1, z0 = KAT_Z1 - (.110 if self.kesa else .162), .0                                  # kesällä pisara lähtee räystäslaudasta, talvella puikosta
        tf = math.sqrt(2 * (z1 - z0) / 9.81)
        self.putoamisaika, kpl = tf, 3
        val = ajassa(valo)
        for k in range(kpl):
            omat = self.tipat[k::kpl]
            ob = PY.sorvi("pisara", [(.0002, -.0044), (.0026, -.0036), (.0042, -.0010), (.0040, .0014), (.0024, .0042), (.0010, .0064), (.0002, .0075)], m, 20)
            ob.parent = isa
            Z, nak, ko = np.full(len(o.t), z1), np.zeros(len(o.t), bool), np.ones(len(o.t))
            for h in omat:
                a = o.t - (h - tf)
                q = (a > -.45) & (o.t < h + 1.01 / N.FPS)
                Z = np.where(q, z1 - np.where(a > 0, 4.905 * a * a, 0) - .004, Z)
                nak |= (a > -.45) & (o.t <= h + .2 / N.FPS)
                ko = np.where(q, np.clip((a + .45) / .42, .05, 1), ko)
            P_ = np.stack([np.full(len(Z), TIPPA_XY[0]), np.full(len(Z), TIPPA_XY[1]), Z], 1)
            PY._polku(o, ob, P_, np.tile([math.pi / 2, 0, 0], (len(Z), 1)))
            def f(t, i, ob=ob, nak=nak, ko=ko):
                ob.hide_render = not nak[min(i, len(nak) - 1)]
                ob.scale = (ko[min(i, len(ko) - 1)],) * 3
            o.joka(f)
        def g_(t, i):
            v = max([math.exp(-((t - h + .16) / .10) ** 2) for h in self.tipat], default=0)                 # välähtää kerran matkalla
            DE._saada(m, "teho", 9 * v * float(val(t)))
        o.joka(g_)
        r, n = np.random.default_rng(3), len(self.tipat) * 9
        me = bpy.data.meshes.new("roiske"); me.vertices.add(n); me.attributes.new("koko", "FLOAT", "POINT")
        ob = bpy.data.objects.new("roiske", me); o.s.collection.objects.link(ob); PP.pallot(ob, m); ob.parent = isa
        th, h_ = np.repeat(self.tipat, 9), r.uniform(0, 2 * np.pi, n)
        vr, vz, ko = r.uniform(.12, .42, n), r.uniform(.45, 1.15, n), r.uniform(.0007, .0017, n)
        def ro(t, i):
            a = t - th
            z = vz * a - 4.905 * a * a
            q = np.stack([TIPPA_XY[0] + vr * np.cos(h_) * a, TIPPA_XY[1] + vr * np.sin(h_) * a, z], 1)
            me.vertices.foreach_set("co", q.astype(np.float32).ravel())
            me.attributes["koko"].data.foreach_set("value", np.where((a > 0) & (z > 0), ko, 0).astype(np.float32)); me.update(); ob.update_tag()
        o.joka(ro)

    # ----- piha -----
    def _piha(self, murtuu, luisu):
        """Oma pieni kevätpiha talon ympärillä; reunat laskevat, joten sen voi upottaa isompaan maastoon."""
        g = lambda a, b, n, k, w: np.unique(np.concatenate([np.linspace(a, b, n), np.linspace(k - w, k + w, int(2 * w / .022))]))
        x, y = g(-10, 11, 330, .7, 1.6), g(-15, .5, 260, -1.5, 1.2)
        X, Y = np.meshgrid(x, y, indexing="ij")
        z, l = maan_korkeus(X, Y)
        if self.lumipeite:                                                              # katolta tullut puuteri peittää koko pihan
            z, l = np.maximum(z, .055 + .03 * arvo(X, Y, .9, 3, 9)), np.maximum(l, .95)
        reuna = S01(np.minimum.reduce([X + 10, 11 - X, Y + 15]), 0, 2.0)
        z = z * reuna - .25 * (1 - reuna)
        i = np.arange(X.size).reshape(X.shape)
        m = m_kevatlumi("Piha", True)
        ob = Q.verkko("piha", np.stack([X, Y, z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m, dict(lumi=l.ravel()), silea=True)
        ob.parent = self.isa
        P, R = self.lento[1][-1], self.lento[2][-1]
        q = np.stack([X - P[0], Y - P[1]], -1)
        e = np.maximum(np.abs(q @ R[:2, 0]) - PIELI_L / 2, np.abs(q @ R[:2, 2]) - (PALA_Z[1] - PALA_Z[0]) / 2)
        pai = 1 - S01(e, -.006, .014)                                                     # palan painauma lumessa
        vall = .010 * np.exp(-((e - .022) / .014) ** 2)
        kasa = .34 * np.exp(-((Y + 2.75 + .25 * arvo(X, 0 * X, 1.5, 2, 61)) / .85) ** 2) * S01(X, X0 - .7, X0 + .2) * (1 - S01(X, X1 - .2, X1 + .7)) * (1 - .88 * np.exp(-(X / 1.35) ** 4))
        kasa = kasa * (1 + .45 * arvo(X, Y, .35, 3, 62) + .3 * arvo(X, Y, .10, 2, 63))
        kasa = np.maximum(kasa, 0)
        self.kasan_korkeus = lambda x, y: float(kasa[np.abs(X[:, 0] - x).argmin(), np.abs(Y[0] - y).argmin()])
        lepo = self.lento[0] * (len(self.lento[1]) - 1) * .5
        def f(t, i_):
            a = 0.0 if murtuu is None else (1.0 if murtuu == "poissa" else float(S01(t, murtuu + 1.05, murtuu + lepo)))
            b = 0.0 if luisu is None else (1.0 if luisu == "poissa" else float(S01(t, luisu + .75, luisu + 2.3)))
            if (a, b) == getattr(self, "_pihan_tila", (0, 0)):
                return
            self._pihan_tila = (a, b)
            zz = z + kasa * b + a * (np.minimum(0, P[2] - PIELI_P / 2 - .002 - z) * pai + vall)
            ob.data.vertices.foreach_set("co", np.stack([X, Y, zz], -1).astype(np.float32).ravel())
            ob.data.attributes["lumi"].data.foreach_set("value", np.maximum(l, S01(kasa * b, .02, .10)).astype(np.float32).ravel()); ob.data.update()
        self.o.joka(f)
        return ob


# ---------- postilaatikko ----------

def postilaatikko(o, paikka=(0, 0, 0), suunta=0.0, isa=None):
    """Suomalainen maaseudun postilaatikko: matala peltilaatikko, loiva ylös aukeava kansi, kiinni lankussa ja tolpassa. Edessä (-y) pienellä käsin maalattu KALERVO. Palauttaa (juuri, tekstin keskipiste maailmassa)."""
    ju = PY._tyhja("postilaatikko", paikka, suunta)
    ju.parent = isa
    L, B, E, KA, z0 = .42, .23, .175, .30, 1.03                                              # leveys, syvyys, etureunan korkeus, kannen kaltevuus, pohja
    yla = lambda y: E + KA * (y + B / 2)                                                     # kannen alapinta
    ha = m_puu("Tolppa", (.10, .095, .09), (.155, .135, .115), kulunut=.95, marka=.8, lika=.4)
    kal = np.array([[math.cos(.03), 0, math.sin(.03)], [0, 1, 0], [-math.sin(.03), 0, math.cos(.03)]])
    g = Laudat("tolppa", ha, ju, .006, 51)
    g.lisaa((-.012, B / 2 + .080, .56), (.095, .095, 1.30), kal)                             # tolppa laatikon takana
    g.lisaa((.02, B / 2 + .016, z0 + .115), (.74, .028, .125)).lisaa((.02, B / 2 + .016, z0 - .045), (.70, .028, .10))      # laudat, joihin laatikko on ruuvattu
    for x in (-.13, .13):                                                                    # kannattimet pohjan alla
        g.lisaa((x, -.005, z0 - .017), (.038, B - .02, .030))
    g.valmis()
    W, H_ = 1200, 520
    ala = (-L / 2, L / 2, 0, L * H_ / W)
    K, r = np.zeros((H_, W), np.float32), np.random.default_rng(23)
    _piirra(K, ala, _vedot("KALERVO", -.104, .066, .0215, .036, .0300, r, .045), .0050, 1.0, False)
    m, s, ul = uusi("Postilaatikon pelti")
    P = s.attr("paikka")
    q = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    ku = _kuvasta(s, _kuva("Kalervo", (K, K, K)), q.outputs[0], q.outputs[2], ala)
    et = s.m("LESS_THAN", q.outputs[1], -B / 2 + .002)
    ruo = s.m("ADD", s.m("MULTIPLY", s.kohina(P, 9, 7, .68), .72), s.m("MULTIPLY", s.kohina(s.v("MULTIPLY", P, (55, 55, 6)), 1.0, 4), .28))        # ruoste valuu alas
    ruo = s.m("ADD", ruo, s.m("MULTIPLY", s.ala(q.outputs[2], .0, .035, 1, 0), .055))         # ja alkaa pohjan saumasta
    rv = s.ala(ruo, .575, .635)
    mv = s.vari(s.ala(s.kohina(P, 5, 5, .6), .35, .65), (.125, .160, .135), (.205, .230, .200))                      # haalistunut vihreä
    kir = s.m("MULTIPLY", s.m("MULTIPLY", ku.outputs[0], et), s.m("MULTIPLY", s.ala(s.kohina(P, 85, 6, .72), .66, .50), s.ala(s.kohina(s.v("MULTIPLY", P, (260, 1, 60)), 1.0, 3), .30, .55, .45, .92)))
    mv = s.vari(kir, mv, (.60, .58, .50))
    rr = s.vari(s.ala(s.kohina(P, 120, 5, .7), .35, .65), (.055, .020, .009), (.19, .075, .026))
    v = s.vari(rv, mv, rr)
    v = s.vari(s.m("MULTIPLY", s.ala(s.kohina(s.v("MULTIPLY", P, (30, 30, 3)), 1.0, 4), .5, .75), .5), v, s.v("MULTIPLY", v, (.45, .42, .38)))
    lom = s.kuoppa(s.kohina(P, 11, 1, .4), .55, .010)                                        # lommot pellissä
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("ADD", s.ala(s.kohina(P, 12, 4), .4, .6, .36, .52), s.m("MULTIPLY", rv, .35)), "Metallic": s.m("MULTIPLY", rv, .15), "Specular IOR Level": .4,
                                         "Normal": s.kuoppa(s.m("ADD", s.m("MULTIPLY", rv, s.kohina(P, 200, 4)), s.m("MULTIPLY", kir, .5)), .5, .0012, lom)})
    s.t.links.new(b.outputs[0], ul.inputs[0])

    def pelti(nimi, k, koko, vino, viiste, siirto=0.0):
        """Särmätty pelti. vino: 0 = suora, 1 = yläpinta seuraa kantta, 2 = koko kappale seuraa kantta."""
        V = Q._K * np.asarray(koko, float) + np.asarray(k, float)
        q = (Q._K[:, 2] > 0) if vino == 1 else np.full(8, vino == 2)
        V[q, 2] += KA * (V[q, 1] + B / 2)
        ob = Q.verkko(nimi, V, Q._KF, m, dict(paikka=V + [0, siirto, 0]))
        w = ob.modifiers.new("Viiste", "BEVEL")
        w.width, w.segments, w.limit_method = viiste, 3, "ANGLE"
        return ob
    ka = L + .036, B + .040                                                                  # kansi ylittää laatikon joka puolelta
    osat = [pelti("laatikko", (0, 0, E / 2), (L, B, E), 1, .005),
            pelti("kansi", (0, -.012, E + .005), (ka[0], ka[1], .004), 2, .0015, 3.0),
            pelti("kannen_etu", (0, -.012 - ka[1] / 2 + .001, E - .006), (ka[0], .003, .026), 2, .001, 3.0),
            *(pelti("kannen_sivu", (sx * ka[0] / 2, -.012, E - .004), (.003, ka[1], .022), 2, .001, 3.0) for sx in (-1, 1)),
            pelti("sarana", (0, B / 2 + .004, E + .006), (L - .04, .011, .011), 2, .004, 3.0)]
    # märkä lumi kannella
    q = PY.lumipatja("laatikon_lumi", -ka[0] / 2 + .012, ka[0] / 2 - .035, -ka[1] / 2 + .012, B / 2 - .012, 0, .034, m_kevatlumi("Laatikon lumi"), tark=.007, yli=.006, kinos=-.25, siemen=9)
    P_ = np.empty(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get("co", P_); P_ = P_.reshape(-1, 3)
    P_[:, 2] += yla(P_[:, 1]) + .006
    q.data.vertices.foreach_set("co", P_.ravel()); q.data.update()
    osat.append(q)
    for q in osat:
        q.location, q.parent = (0, 0, z0), ju
    return ju, PY._maail(paikka, suunta)((0, -B / 2, z0 + .085))


# ---------- koeotokset ----------

def _ymparisto(o, kuu=.30, metsa=True):
    """Kevätyö ja musta metsänreuna talon takana."""
    TS.yo(o, kuu=kuu, taivas=1.5)
    v = N.valo(o.s, (-9, -15, 9), (0, 0, 2), 900, 7, (.50, .64, 1.0), "Taivasvalo")                         # hangesta ja taivaalta heijastuva hajavalo julkisivulle
    v.visible_glossy = False
    if metsa:
        r, V, F = np.random.default_rng(5), [], []
        for a0, a1, R, h in ((-1.35, 1.35, 30, 9.0), (-1.7, 1.7, 44, 13.0)):
            for a in np.linspace(a0, a1, int(R * 5)):
                x, y, k, w = R * math.sin(a) + r.normal(0, 1), 3 + R * math.cos(a), h * r.uniform(.55, 1.15), r.uniform(.9, 1.6)
                for q in range(6):
                    zz = k * q / 6
                    n = len(V); ww = w * (1 - q / 6.5) * r.uniform(.8, 1.2)
                    V += [(x - ww, y, zz), (x + ww, y, zz), (x, y, zz + k * .30)]; F.append((n, n + 1, n + 2))
        Q.verkko("metsanreuna", V, F, N.aine("Metsanreuna", (.004, .006, .007), .95))
        Q.taso("kaukomaa", -90, 90, -40, 70, -.12, N.aine("Kaukomaa", (.16, .18, .22), .8))


def x01(o):
    """Talo pihalta yöllä, iso ikkuna valossa."""
    _ymparisto(o)
    ta = Talo(o, ikkunat={"iso": 1.0})
    k, g = ta.M((-4.6, -11.0, 1.62)), ta.M((.65, 0, 2.35))
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (k, g, 32), None, keinu=.3)


def x02(o):
    """Ovi ja ovenpieli läheltä."""
    _ymparisto(o, metsa=False)
    u = lambda t: (t - o.t0) / (o.t1 - o.t0)
    ta = Talo(o, ikkunat={"iso": 1.0})
    N.valo(o.s, tuple(ta.M((1.9, -1.9, 2.3))), tuple(ta.kohdat["nimi"]), 34, .5, (1.0, .72, .45), "Tayte")
    DE._ei_heijastu(o)
    n, v = ta.kohdat["nimi"], ta.kohdat["viivat"]
    o.kamera(lambda t, i: (n + ta.R((-.12, -.80, -.02)), n + ta.R((-.03, 0, -.115)), 50) if u(t) < .5 else (ta.kohdat["ovi"] + ta.R((-.25, -1.75, .18)), ta.kohdat["ovi"] + ta.R((.16, 0, .06)), 30), 5.6, None, keinu=.2)


def x02b(o):
    """Halkeamat ja säleet aivan läheltä."""
    _ymparisto(o, metsa=False)
    h = [o.t0 + q for q in (.2, .8, 1.4, 2.0)]
    ta = Talo(o, iskut=[(h[0], (-.05, 1.12), .8), (h[1], (.08, 1.22), .9), (h[2], (.02, 1.38), 1.0), (h[3], (.22, 1.42), 1.15)], murtuu=h[3], railon_valo=lambda t: 1.0 - float(S01(t, o.t0 + 4, o.t0 + 4.8)))
    N.valo(o.s, tuple(ta.M((-2.2, -3.0, 3.0))), tuple(ta.kohdat["ovi"]), 40, 1.0, (.55, .68, 1.0), "Tayte")
    DE._ei_heijastu(o)
    p = ta.M((.16, OVI_Y, LAT + 1.27))
    o.kamera(lambda t, i: (p + ta.R((-.42, -1.05, .05)), p + ta.R((.05, 0, 0)), 38), None, keinu=.2)


def x03(o):
    """Ovi halkeilee neljällä iskulla, viimeisellä ovenpieli murtuu ja pala putoaa."""
    _ymparisto(o, metsa=False)
    h = [o.t0 + q for q in (.4, 1.0, 1.6, 2.2)]
    ta = Talo(o, iskut=[(h[0], (-.05, 1.12), .8), (h[1], (.08, 1.22), .9), (h[2], (.02, 1.38), 1.0), (h[3], (.22, 1.42), 1.15)], murtuu=h[3], railon_valo=1.0, ikkunat={"iso": .0})
    N.valo(o.s, tuple(ta.M((-2.2, -3.0, 3.0))), tuple(ta.kohdat["ovi"]), 16, 1.0, (.55, .68, 1.0), "Tayte")
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (ta.M((-.55, -3.15, 2.05)), ta.M((.32, -.1, 1.72)), 30) if t < h[3] + 1.35 else (ta.pala_paikka() + ta.R((-.10, -.95, .95)), ta.pala_paikka(), 40), None, keinu=.3)


def x04(o):
    """Ovi aukeaa, valokaista rappusille ja lumelle."""
    _ymparisto(o)
    u = lambda t: (t - o.t0) / (o.t1 - o.t0)
    ta = Talo(o, auki=lambda t: float(S01(u(t), .15, .8)), oven_valo=1.0, tippa=[o.t0 + q for q in (1.0, 2.0, 3.0)], luisu="poissa")
    DE._ei_heijastu(o)
    ta.oven_lamppu.visible_glossy = False
    o.kamera(lambda t, i: (ta.M((-3.2, -6.4, 1.55)), ta.M((.15, -1.2, 1.35)), 30), None, keinu=.3)


def x05(o):
    """Iso ikkuna ja huone; verho liikahtaa."""
    _ymparisto(o, metsa=False)
    u = lambda t: (t - o.t0) / (o.t1 - o.t0)
    ta = Talo(o, ikkunat={"iso": 1.0}, verho=lambda t: float(S01(u(t), .3, .5) * (1 - S01(u(t), .85, 1))))
    DE._ei_heijastu(o)
    p = ta.kohdat["iso"]
    o.kamera(lambda t, i: (p + ta.R((-.35, -2.0, -.10)), p + ta.R((.02, 0, -.02)), 35), None, None, keinu=.3)


def x06(o):
    """Postilaatikko läheltä, talon ikkuna takana epäterävänä."""
    _ymparisto(o)
    ta = Talo(o, ikkunat={"iso": 1.0, "vasen": .6})
    ju, p = postilaatikko(o, tuple(ta.M((-1.6, -9.6, .05))), .18)
    N.valo(o.s, tuple(p + [-.9, -1.6, 1.0]), tuple(p), 7, .6, (.62, .74, 1.0), "Tayte")
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (p + np.array([-.16, -1.02, .10]), p + np.array([.055, 0, .035]), 48), 2.8, lambda t, i: p, keinu=.2)


def x07(o):
    """Koko lappeen lumi irtoaa kerralla."""
    _ymparisto(o)
    ta = Talo(o, ikkunat={"iso": 1.0}, luisu=o.t0 + .3)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (ta.M((-6.4, -10.5, 1.7)), ta.M((.2, 0, 2.75)), 30), None, keinu=.3)


def x08(o):
    """Räystään pisara ja lätäkkö rappusten vieressä."""
    _ymparisto(o, metsa=False)
    ta = Talo(o, ikkunat={"iso": 1.0}, tippa=[o.t0 + q for q in (1.0, 2.0, 3.0, 4.0)])
    DE._ei_heijastu(o)
    p = ta.kohdat["latakko"]
    o.kamera(lambda t, i: (p + ta.R((-.75, -1.55, .55)), p + ta.R((.05, .1, .13)), 38), None, keinu=.2)


def x09(o):
    """Käännetty talo jälkikäteen: ovi auki, varjo ovesta lumelle, pala viety ja lepäämässä rappusella."""
    _ymparisto(o)
    ta = Talo(o, paikka=(2.0, 1.5, .10), suunta=-.35, auki=1.0, oven_valo=1.0, luisu="poissa", murtuu="poissa", iskut=[(o.t0 - 3, (.05, 1.3), 1.0)], railon_valo=0.0)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Varjo")
    p = ta.kohdat["varjo"]
    DE.nayttele(o, h, ME.seisoo(o, h, lambda x, y: np.full(np.shape(x), ta.lattia_z), ta.suunta, p[:2], syv=0.0), .35, kangas=False)
    q = ta.irtopala()
    q.location, q.rotation_euler = tuple(ta.rappuset[0]["keski"] + [0, 0, PIELI_P / 2 + .002]), (-math.pi / 2, 0, ta.suunta + 1.35)
    DE._ei_heijastu(o)
    k, g = ta.M((2.6, -7.6, 2.3)), ta.M((.1, -1.6, .95))
    o.kamera(lambda t, i: (k, g, 30), None, keinu=.3)


LISTA = [("x01", T("laulu"), x01), ("x02", T("laulu_nousu"), x02), ("x02b", T("kooda_lasku"), x02b), ("x05", T("kaari_3"), x05), ("x08", T("syke"), x08), ("x03", T("kooda"), x03), ("x04", T("F_duuri"), x04), ("x09", T("F_huokaukset"), x09), ("x06", T("sointu_1"), x06), ("x07", T("loppukuvio"), x07)]


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    return [(n, r(t), r(t) + 5.0, f) for n, t, f in LISTA]
