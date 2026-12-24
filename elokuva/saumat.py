"""Kartta: korkeuskäyrät näkyvät vain saumoissa, joissa musiikkikin siirtyy paikasta toiseen (docs/VISIO.md, Kartan sääntö). Hän on kartalla yksi valopiste, jonka perään piirtyy reitti."""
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


# ---------- lento kartalla ----------

def _korkeudet(x, y):
    """Kolin ja Lapin korkeudet samassa ruudukossa, reunoilta häivytettyinä."""
    d = np.load(J.D / "maasto" / "koli.npz")
    i = np.clip(np.searchsorted(-d["x"], -x), 0, len(d["x"]) - 1)
    j = np.clip(np.searchsorted(-d["y"], -(y + 1965)), 0, len(d["y"]) - 1)
    koli = np.where(d["jarvi"][np.ix_(i, j)], 0, np.maximum(d["z"][np.ix_(i, j)], 0))
    tu = TU.Maa()
    X, Y = np.meshgrid(x, y, indexing="ij")
    lappi = np.maximum(tu._z(X, Y + 2600) - tu.z0, 0)
    reuna = S_(6200 - np.hypot(X, Y * .9), 0, 2200)
    f = lambda z: M.gauss(M.gauss(z, 1.0).T, 1.0).T * reuna
    return X, Y, f(koli), f(lappi)


class Kartta:
    """Yksi verkko, joka muuttuu paikasta toiseen. Käyrät tulevat pinnan omasta korkeudesta, joten ne virtaavat, kun maa nousee tai laskee."""
    def __init__(self, o, askel=26.0):
        self.o = o
        x, y = np.arange(-6000, 6001, askel), np.arange(-5200, 5801, askel)
        self.x, self.y = x, y
        self.X, self.Y, self.A, self.B = _korkeudet(x, y)
        n, k = self.X.shape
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
        e = s.m("MAXIMUM", s.m("MULTIPLY", kayra(20.0, 1.0), .45), kayra(100.0, 1.7))
        e = s.m("MAXIMUM", e, s.m("MULTIPLY", s.m("MULTIPLY", kayra(5.0, .8), .16), s.ala(d, 2600, 900)))      # lähellä myös viiden metrin käyrät
        e = s.m("MULTIPLY", e, s.ala(z, 2.0, 5.0))                                          # tasainen maa ei täplity
        k_ = s.n("ShaderNodeSeparateXYZ", {"Vector": P})

        def ruutu(vali, pak):
            q = [s.m("MULTIPLY", s.m("SUBTRACT", .5, s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", k_.outputs[c], vali)), .5))), vali) for c in (0, 1)]
            return [s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", c, s.m("MULTIPLY", d, .00075 * pak)), .6, 1.6)) for c in q]
        ra, rb = ruutu(250.0, .9)
        pa, pb = ruutu(250.0, 2.6)
        e = s.m("MAXIMUM", e, s.m("ADD", s.m("MULTIPLY", s.m("MAXIMUM", ra, rb), .055), s.m("MULTIPLY", s.m("MULTIPLY", pa, pb), .5)))       # kartan ruudukko: tyhjäkin maa on koneelle paikka
        e = s.m("MULTIPLY", e, s.m("EXPONENT", s.m("MULTIPLY", d, -1 / 5200)))
        v = s.vari(s.ala(z, 10, 420), (.05, .42, .62), (1.0, .62, .22))
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": v, "Strength": s.m("MULTIPLY", e, s.arvo("teho", 2.0))}).outputs[0], ul.inputs[0])
        self.m, self.z = m, self.A
        self.ob = Q.verkko("kartta", np.stack([self.X, self.Y, self.A], -1).reshape(-1, 3), F, m, silea=True)
        self.co = np.stack([self.X, self.Y, self.A], -1).astype(np.float32)

    def aseta(self, a, b):
        self.z = self.A * a + self.B * b
        self.co[..., 2] = self.z
        self.ob.data.vertices.foreach_set("co", self.co.ravel())
        self.ob.data.update()

    def __call__(self, x, y):
        u, v = np.clip((np.asarray(x) - self.x[0]) / (self.x[1] - self.x[0]), 0, len(self.x) - 1.001), np.clip((np.asarray(y) - self.y[0]) / (self.y[1] - self.y[0]), 0, len(self.y) - 1.001)
        i, j = u.astype(int), v.astype(int)
        f, g, z = u - i, v - j, self.z
        return (z[i, j] * (1 - g) + z[i, j + 1] * g) * (1 - f) + (z[i + 1, j] * (1 - g) + z[i + 1, j + 1] * g) * f


class Reitti:
    """Valopiste ja sen jättämä reitti: helmi jokaisella kahdeksasosalla, ohut viiva niiden välissä."""
    def __init__(self, o, kartta, rata, helmet, koko=1.0):
        import pinta as PP
        self.k, self.rata = kartta, rata
        tt = np.arange(o.t0 - 9, o.t1 + .2, .012)
        he = np.asarray(helmet)
        self.t = np.r_[tt, he]
        self.P = np.array([rata(q) for q in self.t])
        self.r = np.r_[np.full(len(tt), 1.0), np.full(len(he), 3.4)] * koko
        self.h = np.r_[np.zeros(len(tt)), np.ones(len(he))]
        self.obs = []
        for nimi, te, n in (("Reitti", 3.0, len(self.t)), ("Piste", 26.0, 1)):
            m, s, ul = uusi(nimi)
            s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .62, .25) if nimi == "Reitti" else (1.0, .84, .62), "Strength": s.arvo("teho", te)}).outputs[0], ul.inputs[0])
            me = bpy.data.meshes.new(nimi)
            me.vertices.add(n)
            me.attributes.new("koko", "FLOAT", "POINT")
            ob = bpy.data.objects.new(nimi, me)
            o.s.collection.objects.link(ob)
            PP.pallot(ob, m)
            self.obs.append(ob)
        self.koko, self.o = koko, o
        o.joka(self.paivita)

    def paivita(self, t, i):
        c = np.array(self.o.kam.location)
        z = self.k(self.P[:, 0], self.P[:, 1]) + 7 * self.koko
        q = np.column_stack([self.P, z])
        d = np.linalg.norm(q - c, axis=1)
        a = t - self.t
        k = np.maximum(self.r, d * .00085 * (1 + 1.4 * self.h)) * (a >= 0) * (1 + 1.6 * self.h * np.exp(-np.maximum(a, 0) / .22))
        p = np.asarray(self.rata(t))
        pz = float(self.k(p[0], p[1])) + 9 * self.koko
        pd = np.linalg.norm(np.array([*p, pz]) - c)
        for ob, co, kk in ((self.obs[0], q, k), (self.obs[1], np.array([[*p, pz]]), np.array([max(5.0 * self.koko, pd * .0042)]))):
            ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
            ob.data.attributes["koko"].data.foreach_set("value", kk.astype(np.float32))
            ob.data.update(); ob.update_tag()


def _b(k, x, y):
    """Lapin korkeus pehmeästi kameran alla."""
    i, j = np.clip(np.searchsorted(k.x, [x - 300, x + 300]), 0, len(k.x)), np.clip(np.searchsorted(k.y, [y - 300, y + 300]), 0, len(k.y))
    return k.B[i[0]:i[1] + 1, j[0]:j[1] + 1].mean()


def musta(o):
    w = bpy.data.worlds.new("Musta")
    o.s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.0012, .0018, .0035, 1)


def s02(o):
    """Silta: valopiste kiitää kartalla ja vetää reittiä perässään, helmi joka kahdeksasosalla. Koli painuu laskevan linjan sävelillä, Lapin tunturit nousevat basson portaissa. Aksentilla käyrät välähtävät, työnnöllä syöksytään maahan."""
    o.valotus = .1
    musta(o)
    k = Kartta(o)
    print('Koli', k.A.max(), 'Lappi', k.B.max())
    lasku = [tahti(55 + j) for j in range(4)]
    nousu = [tahti(60.5 + .5 * j) for j in range(8)]
    ak, ty = T("silta_aksentti"), T("silta_tyonto")
    y = lambda t: float(np.interp(t, [o.t0 - 9, o.t0, o.t1], [-4100, -1750, 1500]))
    rata = lambda t: np.array([-420 + 260 * math.sin(y(t) / 900.0) + 120 * math.sin(y(t) / 330.0), y(t)])
    helmet = [tahti(n + j / 8) for n in range(47, 66) for j in range(8)]
    o.joka(lambda t, i: (k.aseta(1 - .58 * portaat(t, lasku, .8) - .42 * portaat(t, nousu, .45), portaat(t, nousu, .45)), DE._saada(k.m, "teho", 2.0 + 5.0 * math.exp(-max(t - ak, 0) / .45) * (t >= ak - .02) + 2.0 * S_(t, ty, o.t1)))[0])
    Reitti(o, k, rata, helmet)
    u = np.array([0, .25, .55, .80, .93, 1.0])
    d, z = np.log([800, 1150, 1300, 1400, 760, 300]), np.array([240, 430, 520, 600, 350, 170])
    sx = np.array([-300, -420, 200, 420, 190, 70])

    def kam(t, i):
        a = np.array([np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)])
        g = lambda q: float(M.pchip(u, q, a)[0])
        p = np.array([rata(q) for q in np.linspace(t - .9, t + .9, 9)]).mean(0)
        b, sy = portaat(t, nousu, 1.2), S_(t, ty - .2, o.t1 - .1)
        H = lambda x, y: float(_b(k, x, y)) * b                      # kamera nousee maan mukana, syöksyy lopussa sen pintaan
        c = np.array([p[0] + g(sx), p[1] - math.exp(g(d))])
        return np.array([*c, max(g(z), 30) + H(*p) * (1 - sy) + H(*c) * sy]), np.array([p[0], p[1] + 700 * (1 - sy), H(*p) * (.75 + .25 * sy)]), 27
    o.kamera(kam, None, keinu=.1)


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
    lappi = lambda t: S_(t, tm - .6, tm + 1.0) * (1 - S_(t, tk - .9, tk + .5))
    koli = lambda t: S_(t, tk - .1, tk + 1.6) * (1 - S_(t, tp + .4, tp + 3.6))
    o.joka(lambda t, i: (k.aseta(koli(t), lappi(t)), DE._saada(k.m, "teho", 2.0 * max(.10, 1 - .9 * S_(t, tp + 1.0, tt)))))
    y = lambda t: float(np.interp(t, [o.t0 - 30, o.t0, tk, o.t1], [-5200, 700, 760, 780]))
    rata = lambda t: np.array([-420 + 260 * math.sin(y(t) / 900.0) + 120 * math.sin(y(t) / 330.0), y(t)])
    hel = [tahti(n + j / 8) for n in range(47, 66) for j in range(8)]
    Reitti(o, k, rata, [o.t0 - 30 + 30 * (q - hel[0]) / (hel[-1] - hel[0]) for q in hel])
    han = rata(o.t0)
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
        return han + np.column_stack([x, yy])
    Pisteet(o, k, n2, tokka, lambda t: np.full(n2, 1.5) * S_(t, to - .1, to + .5) * (1 - S_(t, tk - .4, tk + .5)), (1.0, .60, .24), 7.0, nimi="Tokka kartalla")
    # viulut hiipivät: lumi alkaa väreillä reitin yllä
    ME.Kiteet(o, lambda t, i: np.array(o.kam.location) + [0, 34, -8], (26, 26, 16), n=5000, koko=.02, putoa=3.0, tuuli=(4.0, 0), valke=lambda t: 1.0 * S_(t, tv - .1, o.t1), varina=.3, vari=(.75, .82, 1.0), teho=5.0)
    u = np.array([0, .30, .55, .75, 1.0])
    ka, dd, zz = np.array([-.35, -.12, .10, .22, .30]), np.log([1050, 900, 1700, 2100, 2500]), np.array([520, 520, 900, 1400, 2300])

    def kam(t, i):
        a_ = np.array([np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)])
        g = lambda q: float(M.pchip(u, q, a_)[0])
        q, e = g(ka), math.exp(g(dd))
        h = _b(k, *han) * S_(t, tm - .6, tm + 1) * (1 - S_(t, tk - .9, tk + 2.5))
        return np.array([han[0] + e * math.sin(q), han[1] - e * math.cos(q), g(zz) + h]), np.array([han[0], han[1] - 1100 * S_(t, tk - .5, tt), h * .8]), 27
    o.kamera(kam, None, keinu=.1)
