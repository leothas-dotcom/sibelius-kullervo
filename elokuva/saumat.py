"""Kartta: korkeuskäyrät näkyvät vain saumoissa, joissa musiikkikin siirtyy paikasta toiseen (docs/VISIO.md, Kartan sääntö). Hän on kartalla yksi valopiste, jonka perään piirtyy reitti."""
import contextlib
import functools
import heapq
import json
import math
import os

import bpy
import numpy as np

import ajo as A
import alku as AL
import demo as DE
import digi as DG
import jarvi as J
import levytys as LV
import liike as M
import nayttamo as N
import paikat as Q
import ranta as RA
import tunturi as TU
from otos import T, TAHDIT, irrotus, puolinuotit, tahti
from solmut import S as _S, uusi

S_ = M.pehmea


def portaat(t, hetket, kesto=.35):
    """0 -> 1 portaittain: yksi askel jokaisella hetkellä."""
    return sum(S_(t, q - .03, q + kesto) for q in hetket) / len(hetket)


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


def korkeus(px, py, maa=None):
    """Pysyvän maaston korkeus pisteissä (maa = jokin muu maasto kuin voimassa oleva)."""
    x, y, z = maa or maailma()
    a = float(x[1] - x[0])
    u, v = np.clip((np.asarray(px) - x[0]) / a, 0, len(x) - 1.001), np.clip((np.asarray(py) - y[0]) / a, 0, len(y) - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    return (z[i, j] * (1 - g) + z[i, j + 1] * g) * (1 - f) + (z[i + 1, j] * (1 - g) + z[i + 1, j + 1] * g) * f


def halvin(z, h, a, b, vesi=None):
    """Halvin reitti (A*) ruudukossa z (väli h, m) solusta a soluun b: nousu maksaa neliönä. vesi = kuinka monta kertaa kalliimpi silta tai penger on kuin maa (None = järvet kiellettyjä)."""
    naap = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if math.gcd(i, j) == 1]
    hinta, mista, jono = {a: 0.0}, {}, [(0.0, a)]
    while jono:
        _, s = heapq.heappop(jono)
        if s == b:
            break
        for i, j in naap:
            n = (s[0] + i, s[1] + j)
            if not (0 <= n[0] < z.shape[0] and 0 <= n[1] < z.shape[1]) or z[n] < 2.5 and vesi is None:
                continue
            m = h * math.hypot(i, j)
            c = hinta[s] + m * (1 + ((z[n] - z[s]) / m / .035) ** 2) * (vesi if z[n] < 2.5 else 1)
            if c < hinta.get(n, 1e18):
                hinta[n], mista[n] = c, s
                heapq.heappush(jono, (c + h * math.hypot(n[0] - b[0], n[1] - b[1]), n))
    r = [b]
    while r[-1] != a:
        r.append(mista[r[-1]])
    return r[::-1]


def tasaa(P, vali):
    """Murtoviiva tasavälisinä pisteinä."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.arange(0, s[-1], vali)
    return np.column_stack([np.interp(q, s, P[:, c]) for c in (0, 1)])


@functools.lru_cache(1)
def tie():
    """Tie Kolin rannasta Saanan metsärinteelle, pisteet 2 m:n välein: halvin reitti (A*), kun nousu maksaa neliönä ja järvet ovat kiellettyjä. Siksi tie seuraa korkeuskäyriä ja kiertää rinteet."""
    x, y, z = (q[::3] if q.ndim == 1 else q[::3, ::3] for q in maailma())
    h = 3 * ASKEL
    solu = lambda p: (int(round((p[0] - x[0]) / h)), int(round((p[1] - y[0]) / h)))
    sx = LAPPI[0] + np.arange(2200, 4400, 20.0)                                          # loppu: rinne Saanan alla, 230 m järven yläpuolella
    loppu = (float(sx[np.argmax(korkeus(sx, LAPPI[1] - 150) > 230)]), LAPPI[1] - 150)
    a, b = solu((RA.X1, float(RA.tie_y(RA.X1)))), solu(loppu)
    r = halvin(z, h, a, b)
    ha = np.arange(RA.X0 + 10, RA.X1 - 20, 20.0)
    P = np.vstack([np.column_stack([ha, RA.tie_y(ha)]), [(x[i], y[j]) for i, j in r]])
    P = tasaa(M.gauss(tasaa(P, 10.0), 8), 2.0)
    return P[:int(np.argmax((P[:, 0] > LAPPI[0] + 500) & (korkeus(P[:, 0], P[:, 1]) > 8)))]               # matka päättyy, kun Saana on vasta horisontissa: seuraavassa kuvassa hän seisoo tien päässä kaukana siitä


def tien_kohta(x):
    """Matka tien alusta kohtaan, jossa alun rantatie on x:ssä."""
    return 2.0 * int(np.argmin(np.abs(tie()[:400, 0] - x)))


@functools.lru_cache(8)
def soiva_kulku(alku, loppu, tyonto=None, hidas=None):
    """Pallon vauhti on musiikin vauhti: orkesterin voima (mitattu) kertaa jokaisen puolinuotin sysäys, työnnöstä alkaen kaksinkertainen, välillä hidas = (alku, loppu) vauhti painuu kolmannekseen, ja katkoon se pysähtyy. -> (ajat, kuljettu osuus 0-1)"""
    k = json.load(open(LV.koonti("ohjaus.json"), encoding="utf8"))
    x = np.fromfile(LV.koonti("ohjaus.f32"), np.float32).reshape(-1, k["kanavia"])[:, [q["nimi"] for q in k["kanavat"]].index("orkesteri_taso")].astype(float)
    g = np.arange(alku - 3, loppu + .5, .01)
    v = np.interp(g, np.arange(len(x)) / k["fps"], M.gauss(x, 5)); a, b = np.percentile(v, (3, 97)); v = .30 + np.clip((v - a) / (b - a), 0, 1)
    v = v * (.72 + sum(np.exp(-np.maximum(g - q, 0) / .30) * S_(g, q - .07, q + .03) for q in puolinuotit(alku - 3, loppu)))
    v = v * (1 + (1.3 * S_(g, tyonto - .3, tyonto + .8) if tyonto else 0)) * (1 - (.68 * S_(g, *hidas) if hidas else 0)) * (1 - S_(g, loppu - .7, loppu)) * S_(g, alku - 3.2, alku - 2.6)
    u = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * .01)])
    u0 = np.interp(alku, g, u)
    return g, (u - u0) / (u[-1] - u0)


def matkalla(t):
    """Hänen matkansa tiellä sillan aikana (m)."""
    a = tien_kohta(336 + A.matka(T("silta")) - A.matka(T("huippu_nousu")))
    return a + (2.0 * (len(tie()) - 1) - a) * np.interp(t, *soiva_kulku(T("silta"), irrotus("pysahdys_1"), T("silta_tyonto")))


LASKU, NOUSU = [tahti(55 + j) for j in range(4)], [tahti(60.5 + .5 * j) for j in range(8)]          # sillan laskeva linja ja basson portaat
HELMET = [tahti(n + j / 8) for n in range(53, 65) for j in range(8)]                    # helmi jokaisella kahdeksasosalla


# ---------- lento kartalla ----------

class Kartta:
    """Pysyvä maasto korkeuskäyrinä. Muoto ei muutu koskaan: vain valo elää. Säädöt: teho, etela ja pohjoinen (Kolin ja tunturin oma kirkkaus), kantama (m).
    valit: käyrävälit (m) · ruutu: ruudukon väli · pohja: tätä matalammalla ei ole käyriä · rantaviiva: järvien rannan kirkkaus · hieno: tiheimpien käyrien kirkkaus · lampo: korkeus, jossa väri on lämmin · rantatie: alun penger jää piirtämättä · vesi: järvien himmeä sininen täyttö · dz: koko kartan korkeus näyttämöllä."""
    def __init__(self, o, valit=(20.0, 100.0, 5.0), lahi=(2600, 900), kantama=5200, ruutu=250.0, pohja=(2.0, 5.0), rantatie=True, dz=0.0, rantaviiva=0.0, hieno=.16, ruudun_alku=0.0, lampo=None, vesi=0.0):
        self.maa = x, y, zz = maailma()
        X, Y = np.meshgrid(x, y, indexing="ij")
        n, k = zz.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        m, s, ul = uusi("Karttapinta")
        P = s.n("ShaderNodeTexCoord", ulos="Object")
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
        e = s.m("MAXIMUM", e, s.m("MULTIPLY", s.m("MULTIPLY", kayra(valit[2], .8), s.arvo("hieno", hieno)), s.ala(d, *lahi)))      # lähellä myös viiden metrin käyrät
        e = s.m("MULTIPLY", s.m("MULTIPLY", e, s.ala(z, *pohja)), s.attr("vapaa", "Fac"))      # tasainen maa ei täplity, eikä alun rantatien penger piirry käyrinä: tie on vain hänen valonsa
        if rantaviiva:
            q = s.m("DIVIDE", s.m("ABSOLUTE", s.m("SUBTRACT", z, 1.2)), s.m("MULTIPLY", s.m("MULTIPLY", d, .00095), s.m("ADD", ti, .004)))
            e = s.m("MAXIMUM", e, s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(q, .6, 1.5)), rantaviiva))
        if vesi:
            e = s.m("MAXIMUM", e, s.m("MULTIPLY", s.ala(z, 1.6, .4), s.arvo("vesi", vesi)))
        k_ = s.n("ShaderNodeSeparateXYZ", {"Vector": P})

        def ruudukko(vali, pak):
            q = [s.m("MULTIPLY", s.m("SUBTRACT", .5, s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", s.m("SUBTRACT", k_.outputs[c], ruudun_alku), vali)), .5))), vali) for c in (0, 1)]
            return [s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", c, s.m("MULTIPLY", d, .00075 * pak)), .6, 1.6)) for c in q]
        ra, rb = ruudukko(ruutu, .9)
        pa, pb = ruudukko(ruutu, 2.6)
        e = s.m("MAXIMUM", e, s.m("ADD", s.m("MULTIPLY", s.m("MAXIMUM", ra, rb), .055), s.m("MULTIPLY", s.m("MULTIPLY", pa, pb), .5)))       # kartan ruudukko: tyhjäkin maa on koneelle paikka
        e = s.m("MULTIPLY", e, s.m("EXPONENT", s.m("DIVIDE", d, s.m("MULTIPLY", s.arvo("kantama", kantama), -1))))
        po = s.ala(k_.outputs[0], 2800, 5600)
        e = s.m("MULTIPLY", e, s.m("ADD", s.m("MULTIPLY", s.arvo("pohjoinen", 1), po), s.m("MULTIPLY", s.arvo("etela", 1), s.m("SUBTRACT", 1, po))))
        v = s.vari(s.ala(z, valit[0] / 2, lampo or valit[0] * 21), (.05, .42, .62), (1.0, .62, .22))
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": v, "Strength": s.m("MULTIPLY", e, s.arvo("teho", 2.0))}).outputs[0], ul.inputs[0])
        self.m = m
        vapaa = np.ones(X.shape)
        if rantatie:
            t = tie()[:1600:12]                                                                 # alun rantatie ja kannas, 3,2 km
            lah = (X > t[:, 0].min() - 300) & (X < t[:, 0].max() + 60) & (Y > t[:, 1].min() - 300) & (Y < t[:, 1].max() + 300)
            d2 = np.min(np.hypot(X[lah][:, None] - t[None, :, 0], Y[lah][:, None] - t[None, :, 1]), axis=1) if lah.any() else []
            vapaa[lah] = S_(d2, 70, 190)
        self.ob = Q.verkko("kartta", np.stack([X, Y, zz], -1).reshape(-1, 3), F, m, dict(vapaa=vapaa.ravel()), silea=True)
        self.ob.location = (0, 0, dz)

    def __call__(self, x, y):
        return korkeus(x, y, self.maa)                                                  # oma maasto: kutsutaan vasta renderoinnissa


class Reitti:
    """Valopiste tiellä ja sen jättämä reitti: helmi jokaisella kahdeksasosalla, ohut viiva niiden välissä. matka(t) = piste tiellä (m); valmis = koko reitti on jo piirretty; helmet = helmien hetket; dz = kartan korkeus näyttämöllä; esiin(t) 0..1 = piste ja reitti syttyvät."""
    VIIVA = 60000

    def __init__(self, o, matka, valmis=False, alku=-1.0, helmet=None, dz=0.0, esiin=None):
        import pinta as PP
        self.o, self.matka, self.valmis, self.alku = o, matka, valmis, alku                    # alku: reitti piirtyy vasta tästä kohdasta (m)
        self.dz, self.esiin = np.array([0, 0, dz]), esiin or (lambda t: 1.0)
        he = np.asarray(HELMET if helmet is None else helmet)
        hs = matka(he)
        pit = 2.0 * (len(tie()) - 1)
        self.s, self.t, self.P = hs, he, paikka(hs) + self.dz                               # helmet
        self.vs = np.arange(0, pit, 2.0)                                                   # viivan pisteet ladotaan joka ruudulla tälle radalle
        self.tie = paikka(2.0 * np.arange(len(tie()))) + self.dz                          # talteen: renderoinnin aikana toinen_maa ei ole enää voimassa
        self.obs = []
        for nimi, te, n in (("Reitti", 3.0, self.VIIVA + len(hs)), ("Piste", 26.0, 1)):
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
        R = np.array(self.o.kam.rotation_quaternion.to_matrix())
        esiin = float(self.esiin(t))
        nosta = lambda P, d: P + np.column_stack([0 * d, 0 * d, np.minimum(7, .4 + d * .012)])
        koht = lambda s: np.column_stack([np.interp(s / 2.0, np.arange(len(self.tie)), self.tie[:, a]) for a in range(3)])
        p = np.array([np.interp(self.matka(t) / 2.0, np.arange(len(self.tie)), self.tie[:, c]) for c in range(3)])
        pd = np.linalg.norm(p - c)
        p = p + [0, 0, min(9, .5 + pd * .014)]
        pr = max(.15, pd * .0042)
        # viiva: pisteitä sitä tiheämmässä, mitä lähempänä kameraa ollaan, joten se on joka kohdassa yhtä leveä ja ehjä
        a, b = max(0.0, self.alku), float(self.vs[-1] if self.valmis else self.matka(t))
        g = np.linspace(a, max(b, a + 1e-3), 6000)
        w = 1 / np.maximum(np.linalg.norm(koht(g) - c, axis=1), 1.0)
        u = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]
        v = koht(np.interp(np.linspace(0, u[-1], self.VIIVA), u, g))
        dv, dh = np.linalg.norm(v - c, axis=1), np.linalg.norm(self.P - c, axis=1)
        v, q = nosta(v, dv), nosta(self.P, dh)
        # helmi kasvaa viivasta esiin vasta, kun valopiste on siitä selvästi irti: muuten ne sulavat yhteen soikeaksi
        yks = lambda x: (x - c) / np.linalg.norm(x - c, axis=-1, keepdims=True)
        vali = np.linalg.norm(yks(q) - yks(p), axis=1) / (pr / np.linalg.norm(p - c))
        kh = dh * .00085 * (1 + 1.4 * S_(vali, 2.6, 5.0) * (1 + 2.0 * np.exp(-np.clip(t - self.t, 0, 99) / .22))) * (self.s <= b) * (self.s >= self.alku)
        q, k = np.vstack([v, q]), np.r_[dv * .00085, kh] * esiin
        for ob, co, kk in ((self.obs[0], q, k), (self.obs[1], p[None], np.array([pr]) * esiin)):
            if ob.parent is None:                                                          # reitti ja piste kulkevat kameran mukana sulkimen ajan: liike-epäterävyys ei venytä pistettä soikeaksi (katselu 12: "siittiö")
                ob.parent = self.o.kam
            co = (co - c) @ R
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


def nostettu(C, vara):
    """Kameran rata, joka nousee pehmeästi maaston yli, jos vara (m, joka ruudulle) alittuisi. Tulostaa pienimmän korkeuden."""
    kulma = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    ymp = lambda p, r: max(float(np.max(korkeus(p[0] + r * f * np.cos(kulma), p[1] + r * f * np.sin(kulma)))) for f in (0, .5, 1))
    nosto = np.array([max(0, ymp(p, min(400, 2.0 * v)) + v - p[2]) for p, v in zip(C, vara)])
    lev = 14
    nosto = M.gauss(np.array([nosto[max(0, i - lev):i + lev + 1].max() for i in range(len(nosto))]), 6)
    C = C + np.column_stack([0 * nosto, 0 * nosto, nosto])
    print("LENTO kameran korkeus maasta: pienin %.1f m, suurin %.0f m; nosto enintään %.0f m" % (*(lambda h: (h.min(), h.max()))(C[:, 2] - korkeus(C[:, 0], C[:, 1])), nosto.max()))
    return C


def lento(o, C, K, mm, vara):
    """Kamera radalleen maaston yli, eikä mäki jää hänen ja katseen väliin."""
    C = nostettu(C, vara)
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
    o.joka(lambda t, i: DE._saada(k.m, "teho", (1.9 + 1.1 * valo(t) + 5.0 * math.exp(-max(t - ak, 0) / .45) * (t >= ak - .02) + 1.5 * S_(t, ty, o.t1)) * float(S_(t, o.t0 + .5, o.t0 + 2.3))))      # mustassa on ensin vain hänen pisteensä; maasto syttyy, kun kamera on jo korkealla
    Reitti(o, matkalla, alku=matkalla(o.t0))
    het = np.array([o.t0, o.t0 + .9, LASKU[0], LASKU[-1] + 1, NOUSU[-1] + .4, ty + .1, o.t1])
    g = lambda q: M.pchip(het, np.asarray(q, float), o.t)
    lisa = np.arange(-72, len(o.t) + 72) / N.FPS + o.t0
    p = M.gauss(paikka(matkalla(lisa)), .75 * N.FPS)[72:-72]
    oma = paikka(matkalla(o.t))
    w = S_(o.t, ty - .3, o.t1 - .5)[:, None]                                                 # syöksyssä kamera ottaa hänet kiinni
    w = np.maximum(w, 1 - S_(o.t, o.t0, o.t0 + 1.4)[:, None])
    p = p * (1 - w) + oma * w
    pp = tie()[-1]
    sk = math.degrees(math.atan2(LAPPI[1] - pp[1], LAPPI[0] + 4500 - pp[0]))                  # Saanan suunta tien päästä
    a = np.radians(g([33, 38, 48, 20, sk - 8, sk - 2, sk + 2]))                                        # katseen suunta: Koli, vaarat, Saana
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


# ---------- pyyhkäisy: yksi rengas vaihtaa maailman ----------

def pyyhi(o, keskus, sade, kartta, oikea="sisalla", hehku=lambda t: 1.0, ohita=("Reitti", "Piste")):
    """Sama rengas kuin alussa (digi.py), mutta kaikille aineille: renkaan toisella puolella on oikea maailma, toisella kartta (Kartta-olio samassa paikassa). oikea = "sisalla" | "ulkona".
    keskus (x, y) ja sade(t) metreinä, hehku(t) = renkaan reunan valo. Puut kutistuvat pois kartan puolelta, joten käyrien edessä ei ole mitään. ohita = aineiden nimien alkuja, joihin ei kosketa."""
    ohi = ("Kartta", "Tahtikaari", "Ikkunapiste", *ohita)
    saadot = []
    for m in list(bpy.data.materials):
        ul = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None) if m.node_tree else None
        oma = m == kartta.m
        if ul is None or not ul.inputs[0].links or not oma and m.name.startswith(ohi):
            continue
        s = _S(m.node_tree)
        alku = ul.inputs[0].links[0].from_socket
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Position")})
        x, y = s.m("SUBTRACT", k.outputs[0], keskus[0]), s.m("SUBTRACT", k.outputs[1], keskus[1])
        r = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": x, "Y": y}))
        ri = s.arvo("pyyhkaisy", 0)
        reuna = s.m("ADD", r, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", x, s.m("ADD", 8, ri)), "Y": s.m("DIVIDE", y, s.m("ADD", 8, ri))}), 5, 4, .6), .5), s.m("MULTIPLY", ri, .16)))
        f = s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", s.m("SUBTRACT", reuna, ri), s.m("ADD", .25, s.m("MULTIPLY", ri, .06))), -1, 0))                                # 1 = renkaan sisällä
        nakyy = f if (oikea == "sisalla") != oma else s.m("SUBTRACT", 1, f)
        ul_ = s.n("ShaderNodeMixShader", {0: nakyy, 1: s.n("ShaderNodeBsdfTransparent"), 2: alku})
        if oma:
            hr = s.m("POWER", s.m("MULTIPLY", s.m("MULTIPLY", f, s.m("SUBTRACT", 1, f)), 4), 3)
            ul_ = s.n("ShaderNodeAddShader", {0: ul_, 1: s.n("ShaderNodeEmission", {"Color": (.75, .95, 1.0), "Strength": s.m("MULTIPLY", hr, s.arvo("rengashehku", 0))})})
        s.t.links.new(ul_.outputs[0], ul.inputs[0])
        saadot.append(m)
    puut = []
    for ob in o.s.objects:
        if ob.type == "MESH" and ob.modifiers and "koko" in ob.data.attributes and "kierto" in ob.data.attributes:
            n = len(ob.data.vertices)
            q, c = np.empty(n, np.float32), np.empty(n * 3, np.float32)
            ob.data.attributes["koko"].data.foreach_get("value", q); ob.data.vertices.foreach_get("co", c)
            puut.append((ob, q, np.hypot(c[0::3] - keskus[0], c[1::3] - keskus[1])))

    def paivita(t, i):
        R = float(sade(t))
        for m in saadot:
            m.node_tree.nodes["pyyhkaisy"].outputs[0].default_value = R
        DE._saada(kartta.m, "rengashehku", float(hehku(t)))
        for ob, q, r in puut:
            u = S_((R - r) / (1.0 + .08 * R), -.9, .1)
            ob.data.attributes["koko"].data.foreach_set("value", (q * (u if oikea == "sisalla" else 1 - u)).astype(np.float32))
            ob.data.update(); ob.update_tag()
    o.joka(paivita)


def taivas_pois(o, maara):
    """Taivas häipyy kartan mustaksi: maara(t) 0 = oikea taivas, 1 = musta."""
    s = _S(o.s.world.node_tree)
    ul = next(n for n in s.t.nodes if n.type == "OUTPUT_WORLD")
    alku = ul.inputs[0].links[0].from_socket
    s.t.links.new(s.n("ShaderNodeMixShader", {0: s.arvo("pois", 0), 1: alku, 2: s.n("ShaderNodeBackground", {0: (.0012, .0018, .0035, 1), 1: 1.0})}).outputs[0], ul.inputs[0])
    o.joka(lambda t, i: DE._saada(o.s.world, "pois", maara(t)))


class Tahtikaaret:
    """Tähtitaivas kartan yllä: jokainen tähti piirtää taivaannavan ympäri kaarta niin kuin yön yli valotetussa kuvassa. Tunnit kuluvat. kierto(t) = kuljettu kulma (rad), voima(t) 0..1, napa = suunta (atsimuutti, korkeus).
        R = tähtien etäisyys: sen on oltava suurempi kuin kartan kaukaisin reuna, jolloin maasto itse peittää tähdet täsmälleen näkyvään taivaanrantaan asti (14 km oli kartan reunaa lähempänä, ja tähdet paistoivat maaston läpi).
        suunta: -1 = oikea kierto pohjoisnavan ympäri (etelään päin katsottaessa vasemmalta oikealle, pohjoiseen päin vastapäivään), ranta = korkeus (sin), jolla tähdet syttyvät horisontin yllä, pisin = vanan pituus (rad),
        kansi = kuinka laajalta navan ympäriltä tähtiä on (1 - cos kulma), napatahti = kirkas tähti melkein navassa: se pysyy paikallaan, kun muut kiertävät."""
    def __init__(self, o, kierto, voima, napa, n=1500, R=14000.0, leveys=.00060, siemen=8, suunta=1, ranta=(.015, .12), teho=.55, pisin=1.55, kansi=1.62, napatahti=False):
        from mathutils import Matrix, Vector
        self.o, self.kierto, self.voima, r, m_ = o, kierto, voima, np.random.default_rng(siemen), 40
        self.suunta, self.teho, self.pisin = suunta, teho, pisin
        a = np.array([math.cos(napa[0]) * math.cos(napa[1]), math.sin(napa[0]) * math.cos(napa[1]), math.sin(napa[1])])
        self.Q0 = Vector((0, 0, 1)).rotation_difference(Vector(a)).to_matrix()
        th, ph = np.arccos(1 - r.random(n) * kansi), r.uniform(0, 2 * np.pi, n)
        u = np.linspace(0, 1, m_)                                                          # 0 = tähti nyt, 1 = 1,6 rad sitten
        f = ph[:, None] - suunta * 1.6 * u[None]
        w = leveys * np.clip(r.lognormal(-.35, .6, n), .5, 2.4)
        V = np.stack([np.stack([np.sin(th + q * w)[:, None] * np.cos(f), np.sin(th + q * w)[:, None] * np.sin(f), np.broadcast_to(np.cos(th + q * w)[:, None], f.shape)], -1) for q in (-1, 1)], 2) * R
        i = (np.arange(n)[:, None] * m_ + np.arange(m_ - 1)).ravel() * 2
        ki = np.clip(r.lognormal(-.6, .8, n), .15, 3.0)
        kirkas, ika = np.repeat(ki, m_ * 2), np.tile(np.repeat(u, 2), n)
        V, F = V.reshape(-1, 3), np.stack([i, i + 1, i + 3, i + 2], -1)
        if napatahti:                                                                      # Pohjantähti on pyöreä kiekko: navan vieressä kaari on niin lyhyt, että siitä tulisi 4K:ssa kolmio (28.12.2026)
            sa, te, q = np.array([0, .0012, .0019, .0027, .0065]), np.array([11.0, 11.0, 2.0, .15, 0]), np.arange(32) * np.pi / 16
            K = np.stack([.0045 + sa[:, None] * np.cos(q), sa[:, None] * np.sin(q), np.ones((5, 32))], -1).reshape(-1, 3) * R
            g, l = np.meshgrid(np.arange(4), np.arange(32), indexing="ij")
            G = np.stack([g * 32 + l, g * 32 + (l + 1) % 32, g * 32 + 32 + (l + 1) % 32, g * 32 + 32 + l], -1).reshape(-1, 4) + len(V)
            V, F, kirkas, ika = np.vstack([V, K]), np.vstack([F, G]), np.concatenate([kirkas, np.repeat(te, 32)]), np.concatenate([ika, np.zeros(160)])
        m, s, ul = uusi("Tahtikaari")
        ik, pi = s.m("MULTIPLY", s.attr("ika", "Fac"), 1.6), s.arvo("pituus", .02)
        hanta = s.m("SUBTRACT", 1, s.m("DIVIDE", ik, pi), raja=True)
        kork = s.ala(s.m("MULTIPLY", s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Incoming")}, "Z"), -1), *ranta)
        e = s.n("ShaderNodeEmission", {"Color": (.72, .84, 1.0), "Strength": s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", hanta, kork), s.attr("kirkas", "Fac")), s.m("ADD", .30, s.m("MULTIPLY", s.ala(ik, .012, .004), 1.6))), s.arvo("teho", 0))})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: e}).outputs[0], ul.inputs[0])
        self.m = m
        self.ob = Q.verkko("tahtikaaret", V, F, m, dict(ika=ika, kirkas=kirkas))
        self.ob.visible_shadow = self.ob.visible_diffuse = self.ob.visible_glossy = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        from mathutils import Matrix
        k = float(self.kierto(t))
        self.ob.matrix_world = Matrix.Translation(self.o.kam.location) @ (self.Q0 @ Matrix.Rotation(self.suunta * k, 3, "Z")).to_4x4()
        DE._saada(self.m, "pituus", max(.004, min(k, self.pisin))); DE._saada(self.m, "teho", self.teho * float(self.voima(t)))


# ---------- matka kotiin: Punkaharju -> järven ranta ----------

KOTIASKEL = 8.0                                                                        # kamera lähtee harjun pinnasta: ruutu on puolet pohjoisen kartasta
KOTI = (15.0, 10660.0)                                                                 # talon valo rannassa, harjun näyttämön akseleina
BUSSI = 17.0                                                                           # bussin vauhti harjulla, m/s


@functools.lru_cache(1)
def kotimaailma():
    """Toinen matka yhtenä maastona harju_maa.py:n akseleina (+y = harjutie, z järven pinnasta): Punkaharju ja sen saaret oikeasta korkeusmallista, vaarat ja perillä järven ranta Kolin mallin eteläosasta."""
    import harju_maa as HM
    x, y = np.arange(-4200, 4201, KOTIASKEL), np.arange(-1600, 13601, KOTIASKEL)
    X, Y = np.meshgrid(x, y, indexing="ij")
    ma = HM.Harju(False)
    h, r = ma._kartta(X, Y)
    e, n = ma.d["o"][0] + X * ma.d["ri"][0] + Y * ma.d["su"][0], ma.d["o"][1] + X * ma.d["ri"][1] + Y * ma.d["su"][1]
    sis = (e > ma.d["kx"][0]) & (e < ma.d["kx"][-1]) & (n > ma.d["ky"][0]) & (n < ma.d["ky"][-1])
    ha = np.where((r > 0) & sis, (h + HM.NOSTO * S_(r, 4, 30)) * S_(r, -4, 12), 0)
    d = np.load(J.D / "maasto" / "koli.npz")
    i, j = (np.clip(np.searchsorted(-d[a], -q), 0, len(d[a]) - 1) for a, q in (("x", x + 3500), ("y", y - 450)))
    ko = np.where(d["jarvi"], 0, np.maximum(d["z"], 0))[np.ix_(i, j)]
    k = S_(Y + 900 * RA.kohina(X, Y, 1700, 2, 3), 4500, 6000)
    z = ha * (1 - k) + np.where(ko < 1.5, 0, ko) * k
    s = lambda q, v: M.gauss(M.gauss(q, v).T, v).T
    return x, y, np.where(Y < 4500, s(z, 1.4), s(z, 2.6))


@functools.lru_cache(1)
def kotitie():
    """Tie harjulta kotirantaan, pisteet 2 m:n välein: ensin oikea harjutie, sitten halvin reitti saaresta toiseen ja vaarojen yli."""
    import harju_maa as HM
    x, y, z = (q[::6] if q.ndim == 1 else q[::6, ::6] for q in kotimaailma())
    h = 6 * KOTIASKEL
    solu = lambda p: (int(round((p[0] - x[0]) / h)), int(round((p[1] - y[0]) / h)))
    ha = np.arange(-200, 1000, 20.0)
    hx = HM.Harju(False).kaista(ha) + 1.55
    r = halvin(z, h, solu((hx[-1], ha[-1])), solu((KOTI[0] - 40, KOTI[1] - 110)), vesi=3.0)
    return tasaa(M.gauss(tasaa(np.vstack([np.column_stack([hx, ha]), [(x[i], y[j]) for i, j in r[1:]]]), 10.0), 6), 2.0)


@functools.lru_cache(1)
def kotimaa():
    """Kotimatkan maasto, jossa tie ei kulje missään järven poikki: matalat salmet ylitetään kapealla penkereellä (Niko 27.12.2026: "tuo tie menisi tuonne järveen")."""
    x, y, z = kotimaailma()
    P, z = kotitie(), z.copy()
    for a, b in P[korkeus(P[:, 0], P[:, 1], (x, y, z)) < 3.0][::4]:
        i, j = (slice(max(0, int((q - c[0] - 60) / KOTIASKEL)), int((q - c[0] + 60) / KOTIASKEL) + 2) for q, c in ((a, x), (b, y)))
        d = np.hypot(x[i][:, None] - a, y[j][None] - b)
        z[i, j] = np.maximum(z[i, j], 3.2 * (1 - S_(d, 16, 44)))
    return x, y, z


def kotikartta():
    """Kotimatkan kartta voimaan otoksen rakentamisen ja mittaamisen ajaksi."""
    return toinen_maa(kotimaa(), kotitie())


@functools.lru_cache(1)
def _kotimatka():
    """Pallon matka: karttaan leikataan lautasella, ja piste kulkee heti musiikin vauhtia, joka hidastuu laajennuksen mukana ja pysähtyy huilulle."""
    tl, la, lk, si = (T(q) for q in ("lautanen_3", "laajennus", "laajennus_laskee", "silta_huilu"))
    g = np.arange(tl - 3, si + 1, .01)
    s0 = LAHTO
    p = s0 + BUSSI * np.r_[0, np.cumsum(1 - S_(g[1:], la, la + 1.5))] * .01
    p -= np.interp(tl, g, p) - s0
    a = tl
    q = np.where(g < a, 0, np.interp(g, *soiva_kulku(a, si, hidas=(T("laajennus_trioli"), lk + .5 * (si - lk)))))
    q = q * S_(g, a - .4, a + .6)                                                             # liukuu bussin vauhdista
    return g, p + (2.0 * (len(kotitie()) - 1) - p[-1]) * q


LAHTO, VANA = 1500.0, 1290.0                                                         # missä kohdassa tietä valopiste on, kun lautanen lyö (m), ja kuinka pitkä reitti sen takana jo näkyy: se jatkuu kuvan alareunan yli eikä ala tyhjästä


def kotimatkalla(t):
    return np.interp(t, *_kotimatka())


def kotilento():
    """Kamera lautaselta huilulle yhtenä ratana, joten leikkaus p03b -> p04 ei näy. Se on kartan yllä heti ensimmäisestä ruudusta ja katsoo KATSE-suuntaan melkein etelään; yön tullen katse nousee taivaalle.
    Palauttaa f(o) -> (paikat, kohteet, polttovälit) otoksen ruuduille, kartan akseleina. Kutsutaan kotikartan sisällä."""
    tl, la, tr, lk, si = (T(q) for q in ("lautanen_3", "laajennus", "laajennus_trioli", "laajennus_laskee", "silta_huilu"))
    n0, n1 = round(tl * N.FPS), round(si * N.FPS) + 1
    t = np.arange(n0, n1 + 1) / N.FPS
    g = lambda v: M.pchip(np.array([tl, (tl + la) / 2, la, tr, (tr + lk) / 2, lk, si]), np.asarray(v, float), t)
    lisa = np.arange(n0 - 72, n1 + 73) / N.FPS
    p = M.gauss(paikka(kotimatkalla(lisa)), .75 * N.FPS)[72:-72]
    a = KATSE + np.radians(g([4, 3, 2, 1, 0, 0, 0]))
    d, h = np.exp(g(np.log([1300, 1320, 1450, 1700, 1850, 1900, 1900]))), np.exp(g(np.log([350, 400, 480, 560, 580, 580, 580])))
    su = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    ez = np.array([0, 0, 1.0])
    C = nostettu(p - su * d[:, None] + ez * h[:, None], np.clip(h * .35, 6, 160))
    K = p + su * 2600 + ez * (C[:, 2:] - (d[:, None] + 2600) * np.tan(np.radians(g([8, 7, 5, 3, 2.5, 2.5, 2.5])))[:, None] - p[:, 2:])       # katse näin monta astetta horisontin alla
    mm = g([26, 26, 26, 25, 24, 24, 24])

    def f(o):
        i = np.clip(np.round(np.r_[o.t, o.t[-1]] * N.FPS).astype(int) - n0, 0, len(t) - 1)
        return C[i], K[i], mm[i]
    return f


def kotialku():
    """Reitti piirtyy bussin perästä alkaen (m)."""
    return float(kotimatkalla(T("lautanen_3"))) - VANA


def kotihelmet():
    """Helmi jokaisella laajennuksen neljäsosalla."""
    n = [k for k in sorted(TAHDIT) if T("lautanen_3") - .1 < tahti(k) < T("silta_huilu") - .1]
    return [tahti(k + j / 4) for k in n for j in range(4)]


KARTTA_KOTI = dict(valit=(10.0, 50.0, 2.5), lahi=(1500, 350), kantama=9000, rantatie=False, rantaviiva=.45, hieno=.24, ruudun_alku=95.0)      # harju on matala: käyrät viiden ja kymmenen metrin välein


class Piirrostalo:
    """Sama talo, jonka hän piirsi bussin lasiin, piirtyy kartalle kotirantaan viiva viivalta: kartan toinen piste on koti. viivat = huurulasi.talo_viivat, kohti = suunta (atsimuutti), johon talo katsoo, lev = talon leveys (m)."""
    def __init__(self, o, viivat, kohti, lev=24.0, teho=5.0):
        V, F, H, n0, sk = [], [], [], 0, lev / .30
        x0, z0 = 0.0, min(q["P"][:, 1].min() for q in viivat)
        oik = np.array([-math.sin(kohti), math.cos(kohti)])                               # katsojasta oikealle, kun katsoja on suunnassa kohti
        for q in viivat:
            P = (q["P"] - [x0, z0]) * sk
            d = np.gradient(P, axis=0)
            nor = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1, keepdims=True) * q["lev"] * sk * .34
            for a in (P - nor, P + nor):
                V.append(np.column_stack([KOTI[0] + a[:, 0] * oik[0], KOTI[1] + a[:, 0] * oik[1], a[:, 1]]))
                H.append(np.linspace(q["t0"], q["t1"], len(P)))
            i = np.arange(len(P) - 1) + n0
            F.append(np.stack([i, i + 1, i + 1 + len(P), i + len(P)], 1))
            n0 += 2 * len(P)
        m, s, ul = uusi("Ikkunapiste piirros")
        ero = s.m("SUBTRACT", s.arvo("nyt", 0), s.attr("hetki", "Fac"))
        e = s.n("ShaderNodeEmission", {"Color": (1.0, .66, .32), "Strength": s.m("ADD", teho * .5, s.m("MULTIPLY", s.ala(ero, .6, 0), teho))})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("GREATER_THAN", ero, 0), 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        V = np.vstack(V)
        V[:, 2] += float(korkeus(*KOTI)) + .5
        self.ob = Q.verkko("piirrostalo", V, np.vstack(F), m, dict(hetki=np.concatenate(H) - o.t0))
        o.joka(lambda t, i: DE._saada(m, "nyt", t - o.t0))


def kotikierto(t):
    """Tähtien kulkema kulma (rad): tunnit kuluvat koko matkan ajan, nopeimmin silloin, kun teema laajenee."""
    x = [T(q) for q in ("lautanen_3", "laajennus", "laajennus_trioli", "laajennus_laskee")]
    return float(M.pchip(np.array([x[0] - 1.5, *x]), np.array([0, .12, .42, .78, 1.45]), np.array([min(max(t, x[0] - 1.5), x[-1])]))[0])


# **Tähdet kiertävät MYÖTÄPÄIVÄÄN: nousevat vasemmalta, kulkevat yli ja laskevat oikealle.** Niko on sanonut tämän kahdesti (katselu 6 ja 28.12.2026 klo 17.2x: "Miksi sä yrität koko ajan laittaa nyt pyörimään vastapäivää?"): suuntaa ei muuteta.
# Kaaren muoto on ympyrän kaari (Niko, katselu 10: "nyt se on tuommoinen laakea (...) pitäisikö se olla enemmän niin kuin ympyrän kaari?"): kiertokeskus on edessä siinä suunnassa, mihin reitti vie, joten tähdet nousevat ja laskevat ympyröinä sen ympäri. Ennen keskus oli kaukana horisontin alla ja kaaret laakeita.
KATSE = math.radians(60)
NAPA = (math.radians(61.0), math.radians(4.0))                                         # keskellä paikallaan pysyvä Pohjantähti vähän taivaanrannan yläpuolella (Niko 28.12.2026: "voisiko pohjantähti olla vähän korkeammalla horisontissa?"; katselu 12: "vähän matalammalla", kun se oli 6 astetta)


# ---------- maailma ja taivas täyteen ----------

def kartan_jatke(k, leveys=16000.0, harva=6):
    """Kartta jatkuu joka suuntaan peilattuna maastona, ja käyrät himmenevät kaukana: maailman reuna ei tule vastaan."""
    x, y, z = k.maa
    a = harva * float(x[1] - x[0])
    z = z[::harva, ::harva]
    nx, ny = z.shape
    m = int(leveys / a)
    Z = np.pad(z, m, mode="symmetric")
    X, Y = np.meshgrid(x[0] + a * (np.arange(nx + 2 * m) - m), y[0] + a * (np.arange(ny + 2 * m) - m), indexing="ij")
    n, q = Z.shape
    j = np.arange(n * q).reshape(n, q)
    F = np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1)
    pois = np.zeros(F.shape[:2], bool)
    pois[m:m + nx - 1, m:m + ny - 1] = True                                                  # varsinaisen kartan paikka jää auki
    ob = Q.verkko("kartan_jatke", np.stack([X, Y, Z], -1).reshape(-1, 3), F[~pois], k.m, dict(vapaa=np.ones(n * q)), silea=True)
    ob.location = k.ob.location
    return ob


def kotivalo(t):
    """Kartan valo kotimatkalla: jokainen laajennuksen tahti ja leveän triolin kolme säveltä kirkastavat käyriä, ja lopussa valo laskee."""
    la, tr, lk, si = (T(q) for q in ("laajennus", "laajennus_trioli", "laajennus_laskee", "silta_huilu"))
    j = next(k for k in sorted(TAHDIT) if tahti(k) > tr - .05)
    het = [tahti(k) for k in range(j - 8, j + 6) if T("lautanen_3") - .1 < tahti(k) < lk and k != j] + [tahti(j + q / 6) for q in range(3)]
    return (2.4 + 1.0 * sum(math.exp(-max(t - q, 0) / .35) * (t >= q - .02) for q in het)) * (1 - .15 * float(S_(t, lk, si)))
