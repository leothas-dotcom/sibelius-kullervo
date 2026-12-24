"""Kartta: korkeuskäyrät näkyvät vain saumoissa, joissa musiikkikin siirtyy paikasta toiseen (docs/VISIO.md, Kartan sääntö). Hän on kartalla yksi valopiste, jonka perään piirtyy reitti."""
import contextlib
import functools
import heapq
import math

import bpy
import numpy as np

import alku as AL
import demo as DE
import digi as DG
import jarvi as J
import liike as M
import nayttamo as N
import paikat as Q
import ranta as RA
import tunturi as TU
from otos import T, tahti
from solmut import uusi

S_ = M.pehmea


def portaat(t, hetket, kesto=.35):
    """0 -> 1 portaittain: yksi askel jokaisella hetkellä."""
    return sum(S_(t, q - .03, q + kesto) for q in hetket) / len(hetket)


def s01(o):
    """Huippu laskee, ylä-äänet sammuvat pala kerrallaan: oikea maailma vetäytyy kaukaa häntä kohti, ja sen alta paljastuu kartta. Alku takaperin."""
    b = AL._iskut(o)
    o.puukatto = 90000
    w = AL.ilta(o)
    x0 = 336 + 5.0 * (o.t0 - T("huippu_nousu"))
    AL.rannan(o, x0 - 18, min(x0 + 52, 470), tark=.11)
    h, e, p, v = AL.pyoraile(o, x0, b, kumara=.5, tarkkuus=1, ilme=lambda t: {"ilo": .4})
    AL.valaise(o, h, p, teho=1.2)
    X = e.X @ N.C.T
    r_ = [o.t0 - 5.5 + .1 * i for i in range(14)]
    m = AL.jarvi(o, r_ + b, [180 + 14.5 * i for i in range(14)] + [float(np.interp(q, o.t, X[:, 0])) + 6 for q in b], x0=20, x1=640, hehku=2.0)
    DG.KESKUS = tuple(X[-1][:2])
    kaikki = []
    for n, l in (("Vaara", "maa"), ("Rantalumi", "maa"), ("Jaa", "vesi"), ("Kuusi", "puu")):
        if bpy.data.materials.get(n):
            DG.digitoi(bpy.data.materials[n], l)
            kaikki.append(n)
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    teho, au = bg.inputs[1].default_value, bpy.data.objects["Kajo"].data
    valot = [(q.data, q.data.energy) for q in o.s.objects if q.type == "LIGHT" and q.data.type == "AREA"]
    het = [tahti(k) for k in (49, 50, 51, 52)] + [T("silta_patarumpu")]
    sateet = np.log([12000, 4200, 1500, 420, 90, 11])

    def paiv(t, i):
        a = portaat(t, het, .9) * (len(sateet) - 1)
        R = math.exp(float(np.interp(a, np.arange(len(sateet)), sateet)))
        x = 1 - S_(t, het[1], het[-1] + .5)
        bg.inputs[1].default_value, au.energy = teho * (.10 + .90 * x), 1.5 * x
        DE._saada(m, "hehkuteho", 2.0 * x)
        for d, q in valot:
            d.energy = q * (1.6 - .6 * x)
        DG.saada(kaikki, rintama=R, aika=t * 4.0, kaynti=1.2, aalto=.8, pisteet=.8, reunahehku=.8 - .2 * S_(math.log(R), 6, 8), reunakapea=1 + 149 * S_(t, het[2], het[3]))
    o.joka(paiv)
    la = DE.seuraa(o, h, (.3, .6, 4.2), (0, 0, .6), 0, 1.0, (1.0, .74, .44), 'Hänen valonsa')
    o.joka(lambda t, i: setattr(la.data, 'energy', 420 * S_(t, het[1], het[-1])))
    k = AL._kehys(o, e, 1.2)

    def kam(t, i):
        a = S_(t, o.t0 - 1.2, o.t1 + .3)
        return k(i, [-12.2 - 3 * a, -7.6 - 2 * a, 6.2 + 11 * a]), k(i, [26 - 24 * a, 41 - 39 * a, .3 + .5 * a]), 25 + 5 * a
    o.kamera(AL._irti(o, kam, e=e, kauas=60, linja=4.5), None, keinu=.5)


# ---------- pysyvä maasto ja tie ----------

LAPPI = (5500.0, 900.0)                                                               # tunturimallin origo kartalla; Saana on siitä 4,5 km pohjoiseen
ASKEL = 16.0


@functools.lru_cache(1)
def maailma():
    """Koko matka yhtenä maastona, joka ei koskaan muutu: Koli ja Pielinen etelässä, vaaroja ja järviä välissä, Saana pohjoisessa. +x = pohjoinen, +y = länsi, samat metrit kuin alun Kolissa."""
    x, y = np.arange(-3600, 13201, ASKEL), np.arange(-5200, 6801, ASKEL)
    X, Y = np.meshgrid(x, y, indexing="ij")
    d = np.load(J.D / "maasto" / "koli.npz")
    i, j = (np.clip(np.searchsorted(-d[a], -q), 0, len(d[a]) - 1) for a, q in (("x", x), ("y", y)))
    z = np.where(d["jarvi"], 0, np.maximum(d["z"], 0))[np.ix_(i, j)]
    koli = np.where(z < 1.5, 0, z)
    vali = np.maximum(58 + 150 * RA.kohina(X + .5 * Y, Y - .5 * X, 2300, 2, 21) + 95 * RA.kohina((X + .8 * Y) / 2.2, Y - .8 * X, 620, 3, 5), 0)      # vaarat ovat jään suuntaan pitkiä, painanteet järviä
    lappi = np.maximum(TU.Maa()._z(LAPPI[1] - Y, X - LAPPI[0]) - 474, 0)
    k, l = 1 - S_(X + 700 * RA.kohina(X, Y, 1500, 2, 3), 2600, 4600), 1 - S_(np.hypot(X - LAPPI[0] - 3600, Y - LAPPI[1]), 3600, 6000)
    z = koli * k + (vali * (1 - l) + lappi * l) * (1 - k)
    z = M.gauss(M.gauss(z, 1.5).T, 1.5).T
    ha = np.linspace(RA.X0, RA.X1, 60)                                                    # harju, jolla hän ajoi, ja sen kannas rantaan
    ha = np.vstack([np.column_stack([ha, RA.tie_y(ha)]), [(720, 40), (860, 250), (980, 600), (1070, 1000), (1190, 1400), (1330, 1780)]])
    ha = M.gauss(np.column_stack([np.interp(np.arange(0, len(ha) - 1, .1), np.arange(len(ha)), ha[:, c]) for c in (0, 1)]), 4)[::4]
    q = np.full(X.shape, 1e9)
    for a, b in zip(ha[:-1], ha[1:]):
        u = np.clip(((X - a[0]) * (b[0] - a[0]) + (Y - a[1]) * (b[1] - a[1])) / ((b - a) @ (b - a)), 0, 1)
        q = np.minimum(q, np.hypot(X - a[0] - u * (b[0] - a[0]), Y - a[1] - u * (b[1] - a[1])))
    return x, y, np.maximum(z, 13 * np.exp(-(q / 48) ** 2))


def korkeus(px, py):
    """Pysyvän maaston korkeus pisteissä."""
    x, y, z = maailma()
    u, v = np.clip((np.asarray(px) - x[0]) / ASKEL, 0, len(x) - 1.001), np.clip((np.asarray(py) - y[0]) / ASKEL, 0, len(y) - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    return (z[i, j] * (1 - g) + z[i, j + 1] * g) * (1 - f) + (z[i + 1, j] * (1 - g) + z[i + 1, j + 1] * g) * f


@functools.lru_cache(1)
def tie():
    """Tie Kolin rannasta Saanan metsärinteelle, pisteet 2 m:n välein: halvin reitti (A*), kun nousu maksaa neliönä ja järvet ovat kiellettyjä. Siksi tie seuraa korkeuskäyriä ja kiertää rinteet."""
    x, y, z = (q[::3] if q.ndim == 1 else q[::3, ::3] for q in maailma())
    h = 3 * ASKEL
    solu = lambda p: (int(round((p[0] - x[0]) / h)), int(round((p[1] - y[0]) / h)))
    sx = LAPPI[0] + np.arange(2200, 4400, 20.0)                                          # loppu: rinne Saanan alla, 230 m järven yläpuolella
    loppu = (float(sx[np.argmax(korkeus(sx, LAPPI[1] - 150) > 230)]), LAPPI[1] - 150)
    a, b = solu((RA.X1, float(RA.tie_y(RA.X1)))), solu(loppu)
    naap = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if math.gcd(i, j) == 1]
    hinta, mista, jono = {a: 0.0}, {}, [(0.0, a)]
    while jono:
        _, s = heapq.heappop(jono)
        if s == b:
            break
        for i, j in naap:
            n = (s[0] + i, s[1] + j)
            if not (0 <= n[0] < len(x) and 0 <= n[1] < len(y)) or z[n] < 2.5:
                continue
            m = h * math.hypot(i, j)
            c = hinta[s] + m * (1 + ((z[n] - z[s]) / m / .035) ** 2)
            if c < hinta.get(n, 1e18):
                hinta[n], mista[n] = c, s
                heapq.heappush(jono, (c + h * math.hypot(n[0] - b[0], n[1] - b[1]), n))
    r = [b]
    while r[-1] != a:
        r.append(mista[r[-1]])
    ha = np.arange(RA.X0 + 10, RA.X1 - 20, 20.0)
    P = np.vstack([np.column_stack([ha, RA.tie_y(ha)]), [(x[i], y[j]) for i, j in r[::-1]]])

    def tasaa(P, vali):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        q = np.arange(0, s[-1], vali)
        return np.column_stack([np.interp(q, s, P[:, c]) for c in (0, 1)])
    return tasaa(M.gauss(tasaa(P, 10.0), 8), 2.0)


def tien_kohta(x):
    """Matka tien alusta kohtaan, jossa alun rantatie on x:ssä."""
    return 2.0 * int(np.argmin(np.abs(tie()[:400, 0] - x)))


def matkalla(t):
    """Hänen matkansa tiellä sillan aikana (m): jokainen laskevan linjan sävel ja basson askel työntää eteenpäin, työntö tuo perille."""
    ty = T("silta_tyonto")
    a = tien_kohta(336 + 5.0 * (T("silta") - T("huippu_nousu")))
    u = .34 * S_(t, T("silta") - .4, ty) + .24 * portaat(t, LASKU, 1.0) + .42 * portaat(t, NOUSU, .60)
    return a + (2.0 * (len(tie()) - 1) - a) * u


LASKU, NOUSU = [tahti(55 + j) for j in range(4)], [tahti(60.5 + .5 * j) for j in range(8)]          # sillan laskeva linja ja basson portaat
HELMET = [tahti(n + j / 8) for n in range(53, 65) for j in range(8)]                    # helmi jokaisella kahdeksasosalla


# ---------- lento kartalla ----------

class Kartta:
    """Pysyvä maasto korkeuskäyrinä. Muoto ei muutu koskaan: vain valo elää. Säädöt: teho, etela ja pohjoinen (Kolin ja tunturin oma kirkkaus), kantama (m)."""
    def __init__(self, o, valit=(20.0, 100.0, 5.0), lahi=(2600, 900), kantama=5200):
        x, y, zz = maailma()
        X, Y = np.meshgrid(x, y, indexing="ij")
        n, k = zz.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        m, s, ul = uusi("Karttapinta")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        z = s.n("ShaderNodeSeparateXYZ", {"Vector": P}).outputs[2]
        d = s.n("ShaderNodeCameraData", ulos="View Distance")
        nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
        ti = s.m("DIVIDE", s.m("SQRT", s.m("SUBTRACT", 1.0002, s.m("MULTIPLY", nz, nz))), s.m("MAXIMUM", nz, .2))

        def kayra(vali, pak):
            q = s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", z, vali)), .5))
            q = s.m("MULTIPLY", s.m("SUBTRACT", .5, q), vali)
            le = s.m("MULTIPLY", s.m("MULTIPLY", d, .00075 * pak), s.m("ADD", ti, .015))
            return s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", q, le), .6, 1.5))
        e = s.m("MAXIMUM", s.m("MULTIPLY", kayra(valit[0], 1.0), .45), kayra(valit[1], 1.7))
        e = s.m("MAXIMUM", e, s.m("MULTIPLY", s.m("MULTIPLY", kayra(valit[2], .8), .16), s.ala(d, *lahi)))      # lähellä myös viiden metrin käyrät
        e = s.m("MULTIPLY", e, s.ala(z, 2.0, 5.0))                                          # tasainen maa ei täplity
        k_ = s.n("ShaderNodeSeparateXYZ", {"Vector": P})

        def ruutu(vali, pak):
            q = [s.m("MULTIPLY", s.m("SUBTRACT", .5, s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", k_.outputs[c], vali)), .5))), vali) for c in (0, 1)]
            return [s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", c, s.m("MULTIPLY", d, .00075 * pak)), .6, 1.6)) for c in q]
        ra, rb = ruutu(250.0, .9)
        pa, pb = ruutu(250.0, 2.6)
        e = s.m("MAXIMUM", e, s.m("ADD", s.m("MULTIPLY", s.m("MAXIMUM", ra, rb), .055), s.m("MULTIPLY", s.m("MULTIPLY", pa, pb), .5)))       # kartan ruudukko: tyhjäkin maa on koneelle paikka
        e = s.m("MULTIPLY", e, s.m("EXPONENT", s.m("DIVIDE", d, s.m("MULTIPLY", s.arvo("kantama", kantama), -1))))
        po = s.ala(k_.outputs[0], 2800, 5600)
        e = s.m("MULTIPLY", e, s.m("ADD", s.m("MULTIPLY", s.arvo("pohjoinen", 1), po), s.m("MULTIPLY", s.arvo("etela", 1), s.m("SUBTRACT", 1, po))))
        v = s.vari(s.ala(z, valit[0] / 2, valit[0] * 21), (.05, .42, .62), (1.0, .62, .22))
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": v, "Strength": s.m("MULTIPLY", e, s.arvo("teho", 2.0))}).outputs[0], ul.inputs[0])
        self.m = m
        self.ob = Q.verkko("kartta", np.stack([X, Y, zz], -1).reshape(-1, 3), F, m, silea=True)

    def __call__(self, x, y):
        return korkeus(x, y)


class Reitti:
    """Valopiste tiellä ja sen jättämä reitti: helmi jokaisella kahdeksasosalla, ohut viiva niiden välissä. matka(t) = piste tiellä (m); valmis = koko reitti on jo piirretty."""
    def __init__(self, o, matka, valmis=False):
        import pinta as PP
        self.o, self.matka, self.valmis = o, matka, valmis
        he = np.asarray(HELMET)
        hs = matkalla(he)
        pit = 2.0 * (len(tie()) - 1)
        vi = np.r_[np.arange(0, 900, .2), np.arange(900, pit - 150, 1.5), np.arange(pit - 150, pit, .2)]        # päissä kamera on lähellä: siellä viiva on tiheämpi
        self.s = np.r_[vi, hs]
        self.t = np.r_[np.full(len(vi), -1e9), he]
        self.P = paikka(self.s)
        self.h = np.r_[np.zeros(len(vi)), np.ones(len(he))]
        self.obs = []
        for nimi, te, n in (("Reitti", 3.0, len(self.s)), ("Piste", 26.0, 1)):
            m, s, ul = uusi(nimi)
            s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .62, .25) if nimi == "Reitti" else (1.0, .84, .62), "Strength": s.arvo("teho", te)}).outputs[0], ul.inputs[0])
            me = bpy.data.meshes.new(nimi)
            me.vertices.add(n)
            me.attributes.new("koko", "FLOAT", "POINT")
            ob = bpy.data.objects.new(nimi, me)
            o.s.collection.objects.link(ob)
            PP.pallot(ob, m)
            self.obs.append(ob)
        o.joka(self.paivita)

    def paivita(self, t, i):
        c = np.array(self.o.kam.location)
        d = np.linalg.norm(self.P - c, axis=1)
        q = self.P + np.column_stack([0 * d, 0 * d, np.minimum(7, .4 + d * .012)])
        raja = 1e9 if self.valmis else self.matka(t)
        k = np.maximum(.10, d * .00085) * (1 + 1.4 * self.h) * (self.s <= raja) * (1 + 1.6 * self.h * np.exp(-np.clip(t - self.t, 0, 99) / .22))
        p = paikka(self.matka(t))
        pd = np.linalg.norm(p - c)
        p = p + [0, 0, min(9, .5 + pd * .014)]
        for ob, co, kk in ((self.obs[0], q, k), (self.obs[1], p[None], np.array([max(.15, pd * .0042)]))):
            ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
            ob.data.attributes["koko"].data.foreach_set("value", kk.astype(np.float32))
            ob.data.update(); ob.update_tag()


@contextlib.contextmanager
def toinen_maa(maa, reitti):
    """Sama kartta toisesta paikasta otoksen rakentamisen ajaksi: maa = (x, y, z), reitti = pisteet 2 m:n välein."""
    global maailma, tie, ASKEL
    a, b, c = maailma, tie, ASKEL
    maailma, tie, ASKEL = (lambda: maa), (lambda: reitti), float(maa[0][1] - maa[0][0])
    try:
        yield
    finally:
        maailma, tie, ASKEL = a, b, c


def paikka(s):
    """Tien pisteet matkan s kohdalla, maan pinnalla."""
    P = tie()
    x, y = (np.interp(np.asarray(s) / 2.0, np.arange(len(P)), P[:, c]) for c in (0, 1))
    return np.stack([x, y, korkeus(x, y)], -1)


def lento(o, C, K, mm, vara):
    """Kamera radalleen: nousee pehmeästi maaston yli, jos vara (m, joka ruudulle) alittuisi, eikä mäki jää hänen ja katseen väliin. Tulostaa pienimmän korkeuden."""
    kulma = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    ymp = lambda p, r: max(float(np.max(korkeus(p[0] + r * f * np.cos(kulma), p[1] + r * f * np.sin(kulma)))) for f in (0, .5, 1))
    nosto = np.array([max(0, ymp(p, min(400, 2.0 * v)) + v - p[2]) for p, v in zip(C, vara)])
    lev = 14
    nosto = M.gauss(np.array([nosto[max(0, i - lev):i + lev + 1].max() for i in range(len(nosto))]), 6)
    C = C + np.column_stack([0 * nosto, 0 * nosto, nosto])
    print("LENTO kameran korkeus maasta: pienin %.1f m, suurin %.0f m; nosto enintään %.0f m" % (*(lambda h: (h.min(), h.max()))(C[:, 2] - korkeus(C[:, 0], C[:, 1])), nosto.max()))
    o.kamera(lambda t, i: (C[i], K[i], mm[i]), None, keinu=0)


def musta(o):
    w = bpy.data.worlds.new("Musta")
    o.s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.0012, .0018, .0035, 1)


def s02(o):
    """Silta: valopiste kiitää oikeaa tietä Kolin rannalta Lappiin, helmi joka kahdeksasosalla. Kamera nousee hänen luotaan katsomaan maisemaa, painuu laskevan linjan sävelillä, nousee basson portaissa. Aksentilla käyrät välähtävät, työnnöllä syöksytään hänen luokseen metsärinteelle."""
    o.valotus = .1
    musta(o)
    k = Kartta(o)
    ak, ty = T("silta_aksentti"), T("silta_tyonto")
    valo = lambda t: sum(math.exp(-max(t - q, 0) / .30) * (t >= q - .02) for q in LASKU + NOUSU)
    o.joka(lambda t, i: DE._saada(k.m, "teho", 1.9 + 1.1 * valo(t) + 5.0 * math.exp(-max(t - ak, 0) / .45) * (t >= ak - .02) + 1.5 * S_(t, ty, o.t1)))
    Reitti(o, matkalla)
    het = np.array([o.t0, o.t0 + .9, LASKU[0], LASKU[-1] + 1, NOUSU[-1] + .4, ty + .1, o.t1])
    g = lambda q: M.pchip(het, np.asarray(q, float), o.t)
    lisa = np.arange(-72, len(o.t) + 72) / N.FPS + o.t0
    p = M.gauss(paikka(matkalla(lisa)), .75 * N.FPS)[72:-72]
    oma = paikka(matkalla(o.t))
    w = S_(o.t, ty - .3, o.t1 - .5)[:, None]                                                 # syöksyssä kamera ottaa hänet kiinni
    w = np.maximum(w, 1 - S_(o.t, o.t0, o.t0 + 1.4)[:, None])
    p = p * (1 - w) + oma * w
    a = np.radians(g([33, 38, 48, 20, -6, 6, 14]))                                        # katseen suunta: Koli, vaarat, Saana
    d = np.exp(g(np.log([34, 190, 1150, 1050, 1750, 1150, 34])))
    h = np.exp(g(np.log([26, 130, 1000, 1000, 820, 560, 9])) - .70 * portaat(o.t, LASKU, 1.1) + .70 * portaat(o.t, NOUSU, .9))
    e = g([.1, .15, .30, .30, .50, .45, .30]) * d
    su = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    ez = np.array([0, 0, 1.0])
    lento(o, p - su * d[:, None] + ez * h[:, None], p + su * e[:, None] + ez * (g([0, 0, 0, 20, 120, 60, 3])[:, None]), np.full(len(o.t), 27.0), np.clip(h * .30, 5, 160))


# ---------- kolme muistoa ----------

class Pisteet:
    """Valopisteitä kartalla. paikka(t) -> (n, 2), koko(t) -> (n,) suhteessa kameran etäisyyteen (1 = selvä piste)."""
    def __init__(self, o, kartta, n, paikka, koko, vari, teho=5.0, korkeus=6.0, nimi="Kartan pisteet"):
        import pinta as PP
        self.o, self.k, self.p, self.s, self.h = o, kartta, paikka, koko, korkeus
        m, s, ul = uusi(nimi)
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": vari, "Strength": teho}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new(nimi)
        me.vertices.add(n)
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new(nimi, me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        o.joka(self.paivita)

    def paivita(self, t, i):
        p = self.p(t)
        q = np.column_stack([p, self.k(p[:, 0], p[:, 1]) + self.h])
        d = np.linalg.norm(q - np.array(self.o.kam.location), axis=1)
        self.ob.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.ob.data.attributes["koko"].data.foreach_set("value", (self.s(t) * d * .0011).astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()


def s03(o):
    """Kolme muistoa, kukin yhdellä soittimella: huilu piirtää metsän, oboe tokan, joka jakautuu hänen pisteensä ympäriltä, klarinetti Kolin, josta kaikki alkoi. Torvisoinnulla jää vain reitti. Viulut: lumi alkaa väreillä."""
    import metsa as ME
    o.valotus = .1
    musta(o)
    k = Kartta(o)
    tm, to, tk, tp, tt, tv = (T(x) for x in ("muisto_huilu", "muisto_oboe", "muisto_klarinetti", "muisto_pysahtyy", "torvisointu_dis", "viulut_hiipivat"))
    r = np.random.default_rng(4)

    def valo(t, i):
        him = max(.10, 1 - .9 * S_(t, tp + 1.0, tt))
        DE._saada(k.m, "teho", 2.0 * him)
        DE._saada(k.m, "pohjoinen", 1 - .75 * S_(t, tk - .4, tk + .8))
        DE._saada(k.m, "etela", 1 + 7.0 * S_(t, tk - .1, tk + 1.6) * (1 - S_(t, tp + .4, tp + 3.6)))      # klarinetti sytyttää Kolin kaukana etelässä
    o.joka(valo)
    perilla = 2.0 * (len(tie()) - 1)
    Reitti(o, lambda t: perilla, valmis=True)
    han = paikka(perilla)[:2]
    # huilu: metsä pisteinä, aalto kulkee hänestä ulospäin melodian mukana
    n = 5200
    a, d = r.uniform(0, 6.28, n), 60 + 1900 * r.random(n) ** .6
    mp = han + np.stack([np.cos(a), np.sin(a)], 1) * d[:, None]
    Pisteet(o, k, n, lambda t: mp, lambda t: (.55 + .35 * np.sin(a * 9 + t * 2)) * S_(t - tm, d / 700, d / 700 + .5) * (1 - S_(t, to - .3 - d / 4000, to + .7)), (.16, .72, .74), 3.0, nimi="Metsä kartalla")
    # oboe: tokka lähestyy, pysähtyy ja jakautuu kahtia hänen ympäriltään
    n2 = 46
    x0, y0 = r.uniform(-420, 420, n2), r.uniform(330, 900, n2)
    si = np.sign(x0)

    def tokka(t):
        u, v = S_(t, to, to + 1.9), max(0, t - (to + 2.0))
        x = x0 * (1 - .72 * u) + si * (60 * u + 330 * v ** 1.5)
        yy = y0 * (1 - .60 * u) - 190 * v ** 1.2
        return han + np.column_stack([yy, -x])
    Pisteet(o, k, n2, tokka, lambda t: np.full(n2, 1.5) * S_(t, to - .1, to + .5) * (1 - S_(t, tk - .4, tk + .5)), (1.0, .60, .24), 7.0, nimi="Tokka kartalla")
    # viulut hiipivät: lumi alkaa väreillä reitin yllä
    ME.Kiteet(o, lambda t, i: np.array(o.kam.location) + [0, 34, -8], (26, 26, 16), n=5000, koko=.02, putoa=3.0, tuuli=(4.0, 0), valke=lambda t: 1.0 * S_(t, tv - .1, o.t1), varina=.3, vari=(.75, .82, 1.0), teho=5.0)
    g = lambda q: M.pchip(np.array([o.t0, to, tk, tp, o.t1]), np.asarray(q, float), o.t)
    su = np.radians(g([10, 25, 42, 45, 45]) + 108 * S_(o.t, tk - .6, tp + .5))                 # katse tunturiin; klarinetilla kierretään hänet ja katsotaan tietä pitkin etelään
    su = np.column_stack([np.cos(su), np.sin(su), 0 * su])
    et, h = np.exp(g(np.log([1150, 850, 950, 1500, 1750]))), g([520, 430, 520, 760, 840])
    p, w = paikka(perilla), S_(o.t, tk - .6, tp + .5)
    ez = np.array([0, 0, 1.0])
    lento(o, p - su * et[:, None] + ez * h[:, None], p + su * (350 + 1000 * w)[:, None] + ez * (40 - 60 * w)[:, None], 27 + 9 * w, np.full(len(o.t), 150.0))
