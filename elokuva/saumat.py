"""Kartta: korkeuskäyrät näkyvät vain saumoissa, joissa musiikkikin siirtyy paikasta toiseen (docs/VISIO.md, Kartan sääntö). Hän on kartalla yksi valopiste, jonka perään piirtyy reitti."""
import contextlib
import functools
import heapq
import json
import math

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
    def __init__(self, o, matka, valmis=False, alku=-1.0, helmet=None, dz=0.0, esiin=None):
        import pinta as PP
        self.o, self.matka, self.valmis, self.alku = o, matka, valmis, alku                    # alku: reitti piirtyy vasta tästä kohdasta (m)
        self.dz, self.esiin = np.array([0, 0, dz]), esiin or (lambda t: 1.0)
        he = np.asarray(HELMET if helmet is None else helmet)
        hs = matka(he)
        pit = 2.0 * (len(tie()) - 1)
        vi = np.r_[np.arange(0, 900, .2), np.arange(900, pit - 150, 1.5), np.arange(pit - 150, pit, .2)]        # päissä kamera on lähellä: siellä viiva on tiheämpi
        self.s = np.r_[vi, hs]
        self.t = np.r_[np.full(len(vi), -1e9), he]
        self.P = paikka(self.s) + self.dz
        self.h = np.r_[np.zeros(len(vi)), np.ones(len(he))]
        self.tie = paikka(2.0 * np.arange(len(tie()))) + self.dz                          # talteen: renderoinnin aikana toinen_maa ei ole enää voimassa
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
        k = float(self.esiin(t)) * np.maximum(.10, d * .00085) * (1 + 1.4 * self.h) * (self.s <= raja) * (self.s >= self.alku) * (1 + 1.6 * self.h * np.exp(-np.clip(t - self.t, 0, 99) / .22))
        p = np.array([np.interp(self.matka(t) / 2.0, np.arange(len(self.tie)), self.tie[:, c]) for c in range(3)])
        pd = np.linalg.norm(p - c)
        p = p + [0, 0, min(9, .5 + pd * .014)]
        for ob, co, kk in ((self.obs[0], q, k), (self.obs[1], p[None], np.array([max(.15, pd * .0042)]) * float(self.esiin(t)))):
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
        suunta: -1 = oikea kierto pohjoisnavan ympäri (etelään päin katsottaessa vasemmalta oikealle, pohjoiseen päin vastapäivään), ranta = korkeus (sin), jolla tähdet syttyvät horisontin yllä, pisin = vanan pituus (rad)."""
    def __init__(self, o, kierto, voima, napa, n=1500, R=14000.0, leveys=.00060, siemen=8, suunta=1, ranta=(.015, .12), teho=.55, pisin=1.55):
        from mathutils import Matrix, Vector
        self.o, self.kierto, self.voima, r, m_ = o, kierto, voima, np.random.default_rng(siemen), 40
        self.suunta, self.teho, self.pisin = suunta, teho, pisin
        a = np.array([math.cos(napa[0]) * math.cos(napa[1]), math.sin(napa[0]) * math.cos(napa[1]), math.sin(napa[1])])
        self.Q0 = Vector((0, 0, 1)).rotation_difference(Vector(a)).to_matrix()
        th, ph = np.arccos(1 - r.random(n) * 1.62), r.uniform(0, 2 * np.pi, n)
        u = np.linspace(0, 1, m_)                                                          # 0 = tähti nyt, 1 = 1,6 rad sitten
        f = ph[:, None] - suunta * 1.6 * u[None]
        w = leveys * np.clip(r.lognormal(-.35, .6, n), .5, 2.4)
        V = np.stack([np.stack([np.sin(th + q * w)[:, None] * np.cos(f), np.sin(th + q * w)[:, None] * np.sin(f), np.broadcast_to(np.cos(th + q * w)[:, None], f.shape)], -1) for q in (-1, 1)], 2) * R
        i = (np.arange(n)[:, None] * m_ + np.arange(m_ - 1)).ravel() * 2
        kirkas = np.repeat(np.clip(r.lognormal(-.6, .8, n), .15, 3.0), m_ * 2)
        m, s, ul = uusi("Tahtikaari")
        ik, pi = s.m("MULTIPLY", s.attr("ika", "Fac"), 1.6), s.arvo("pituus", .02)
        hanta = s.m("SUBTRACT", 1, s.m("DIVIDE", ik, pi), raja=True)
        kork = s.ala(s.m("MULTIPLY", s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Incoming")}, "Z"), -1), *ranta)
        e = s.n("ShaderNodeEmission", {"Color": (.72, .84, 1.0), "Strength": s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", hanta, kork), s.attr("kirkas", "Fac")), s.m("ADD", .30, s.m("MULTIPLY", s.ala(ik, .012, .004), 1.6))), s.arvo("teho", 0))})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: e}).outputs[0], ul.inputs[0])
        self.m = m
        self.ob = Q.verkko("tahtikaaret", V.reshape(-1, 3), np.stack([i, i + 1, i + 3, i + 2], -1), m, dict(ika=np.tile(np.repeat(u, 2), n), kirkas=kirkas))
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


def kotikartta():
    """Kotimatkan kartta voimaan otoksen rakentamisen ja mittaamisen ajaksi."""
    return toinen_maa(kotimaailma(), kotitie())


@functools.lru_cache(1)
def _kotimatka():
    """Pallon matka: karttaan leikataan lautasella, ja piste kulkee heti musiikin vauhtia, joka hidastuu laajennuksen mukana ja pysähtyy huilulle."""
    tl, la, lk, si = (T(q) for q in ("lautanen_3", "laajennus", "laajennus_laskee", "silta_huilu"))
    g = np.arange(tl - 3, si + 1, .01)
    s0 = 2.0 * int(np.argmin(np.abs(kotitie()[:400, 1] - LAHTO)))
    p = s0 + BUSSI * np.r_[0, np.cumsum(1 - S_(g[1:], la, la + 1.5))] * .01
    p -= np.interp(tl, g, p) - s0
    a = tl
    q = np.where(g < a, 0, np.interp(g, *soiva_kulku(a, si, hidas=(T("laajennus_trioli"), lk + .5 * (si - lk)))))
    q = q * S_(g, a - .4, a + .6)                                                             # liukuu bussin vauhdista
    return g, p + (2.0 * (len(kotitie()) - 1) - p[-1]) * q


LAHTO = 60.0                                                                           # bussin paikka harjutiellä (y), kun lautanen lyö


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
    d, h = np.exp(g(np.log([950, 1080, 1350, 1700, 1850, 1900, 1900]))), np.exp(g(np.log([330, 400, 480, 560, 580, 580, 580])))
    su = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    ez = np.array([0, 0, 1.0])
    C = nostettu(p - su * d[:, None] + ez * h[:, None], np.clip(h * .35, 6, 160))
    K = p + su * 2600 + ez * (C[:, 2:] - (d[:, None] + 2600) * np.tan(np.radians(g([12.5, 9.5, 7, 3.5, 2.5, 2.5, 2.5])))[:, None] - p[:, 2:])       # katse näin monta astetta horisontin alla
    mm = g([26, 26, 26, 25, 24, 24, 24])

    def f(o):
        i = np.clip(np.round(np.r_[o.t, o.t[-1]] * N.FPS).astype(int) - n0, 0, len(t) - 1)
        return C[i], K[i], mm[i]
    return f


def kotialku():
    """Reitti piirtyy bussin perästä alkaen (m)."""
    return float(kotimatkalla(T("lautanen_3"))) - 4


def kotihelmet():
    """Helmi jokaisella laajennuksen neljäsosalla."""
    n = [k for k in sorted(TAHDIT) if T("lautanen_3") - .1 < tahti(k) < T("silta_huilu") - .1]
    return [tahti(k + j / 4) for k in n for j in range(4)]


KARTTA_KOTI = dict(valit=(10.0, 50.0, 2.5), lahi=(1500, 350), kantama=6500, rantatie=False, rantaviiva=.75, hieno=.24, ruudun_alku=95.0, vesi=.012)      # harju on matala: käyrät viiden ja kymmenen metrin välein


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
    """Tähtien kulkema kulma: tunnit kuluvat laajennuksesta alkaen."""
    a, b = T("laajennus") + .35 * (T("laajennus_trioli") - T("laajennus")), T("laajennus_laskee")
    u = max(0.0, (t - a) / (b - a))
    return 1.15 * min(u, 1.4)


# Harjun näyttämön +y on oikeassa maailmassa kaakko (harju/pohja.npz: su = 133 astetta) ja etelä on atsimuutissa ETELA. Kamera katsoo melkein etelään, joten tähdet nousevat vasemmalta ja laskevat oikealle: myötäpäivään.
ETELA = math.radians(43)
KATSE = math.radians(60)
NAPA = (ETELA + math.pi, math.radians(62))                                             # pohjantähti selän takana, Suomen korkeudella


# ---------- päivä kartalla ----------

# päivän vaihe: (taivaanranta, ylempi taivas, auringon kajo, auringon valo maahan)
PAIVA = [(0.00, (.95, .56, .30), (.24, .33, .47), (1.0, .58, .26), (1.00, .62, .34)),
         (0.18, (.82, .76, .66), (.16, .35, .66), (.80, .62, .38), (1.05, .88, .66)),
         (0.38, (.50, .68, .88), (.10, .28, .66), (.40, .38, .32), (1.10, 1.04, .94)),
         (0.58, (.86, .68, .44), (.15, .28, .52), (.80, .54, .26), (1.05, .80, .50)),
         (0.74, (.66, .29, .15), (.045, .080, .21), (1.0, .36, .11), (.60, .20, .08)),
         (0.88, (.085, .050, .090), (.009, .019, .058), (.22, .060, .026), (0, 0, 0)),
         (1.00, (.020, .030, .072), (.0030, .0065, .021), (.060, .018, .012), (0, 0, 0))]


def kotipaiva(t):
    """Päivän vaihe kotimatkalla 0..1: lautasella aamu, keskipäivä nousussa, laajennuksen alussa aurinko on laskemassa, triolilla on ilta."""
    x = [T(q) for q in ("lautanen_3", "laajennus", "laajennus_trioli", "laajennus_laskee")]
    return float(np.clip(M.pchip(np.array(x), np.array([0, .72, .93, 1.0]), np.array([min(max(t, x[0]), x[-1])]))[0], 0, 1))


class Paivataivas:
    """Yksi päivä kartan yllä: taivas, auringon kulku vasemmalta (itä) oikealle (länsi), maaston oma varjostus ja ilma, johon maa häipyy ennen horisonttia. Taivaanranta ja kaukainen maa ovat samaa väriä, joten kartalla ei ole reunaa.
    kartta = Kartta, vaihe(t) 0..1, ilma = etäisyys (m), jolla maa on puoliksi häipynyt."""
    NIMET = ("ranta", "yla", "kajo", "valo")

    def __init__(self, o, kartta, vaihe, ilma=6400.0):
        self.vaihe, self.puut, self.kartta, self.ilma = vaihe, [], kartta, ilma
        w = bpy.data.worlds.new("Paivataivas")
        o.s.world = w
        w.use_nodes = True
        w.node_tree.nodes.clear()
        s = self._s(w.node_tree)
        d = s.n("ShaderNodeTexCoord", ulos="Generated")
        v = self._savy(s, d, kiekko=True)
        s.t.links.new(s.n("ShaderNodeBackground", {"Color": v, "Strength": 1.0}).outputs[0], s.n("ShaderNodeOutputWorld").inputs[0])
        t = kartta.m.node_tree
        ul = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        em = ul.inputs[0].links[0].from_node
        s = self._s(t)
        viiva = s.v("SCALE", em.inputs["Color"].links[0].from_socket, sk=em.inputs["Strength"].links[0].from_socket)
        g = s.n("ShaderNodeNewGeometry")
        n = s.v("NORMALIZE", s.v("MULTIPLY", g.outputs["Normal"], (2.6, 2.6, 1)))                # matala maa: varjostus hieman jyrkempänä
        z = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Object")}, "Z")
        kat = s.v("SCALE", g.outputs["Incoming"], sk=-1.0)
        maa = s.vari(s.ala(z, 4, 190), (.060, .082, .074), (.30, .29, .26))
        va = s.v("ADD", s.v("SCALE", self._vari(s, "valo"), sk=s.m("MAXIMUM", s.v("DOT_PRODUCT", n, self._aurinko(s)), 0)), s.v("ADD", s.v("SCALE", self._vari(s, "yla"), sk=.75), s.v("SCALE", self._vari(s, "ranta"), sk=.22)))
        maa = s.v("MULTIPLY", maa, va)
        vesi = s.v("SCALE", self._savy(s, s.v("MULTIPLY", kat, (1, 1, -1))), sk=.62)                 # järvet peilaavat saman taivaan
        maa = s.vari(s.ala(z, .8, 1.6), vesi, maa)
        vaaka = s.v("NORMALIZE", s.v("MULTIPLY", kat, (1, 1, 0)))
        dd = s.m("DIVIDE", s.n("ShaderNodeCameraData", ulos="View Distance"), s.arvo("ilma", ilma))
        hai = s.m("SUBTRACT", 1, s.m("EXPONENT", s.m("MULTIPLY", s.m("MULTIPLY", dd, dd), -.7)))
        em2 = s.n("ShaderNodeEmission", {"Color": s.vari(hai, s.v("ADD", maa, viiva), self._savy(s, vaaka)), "Strength": 1.0})
        t.links.new(em2.outputs[0], ul.inputs[0])
        o.joka(self.paivita)

    def _s(self, tree):
        for q in self.NIMET:
            n = tree.nodes.new("ShaderNodeRGB")
            n.name = "paiva_" + q
        n = tree.nodes.new("ShaderNodeCombineXYZ")
        n.name = "paiva_aurinko"
        self.puut.append(tree)
        return _S(tree)

    def _vari(self, s, nimi):
        return s.t.nodes["paiva_" + nimi].outputs[0]

    def _aurinko(self, s):
        return s.t.nodes["paiva_aurinko"].outputs[0]

    def _savy(self, s, d, kiekko=False):
        """Taivaan väri suunnassa d."""
        z = s.m("MAXIMUM", s.n("ShaderNodeSeparateXYZ", {"Vector": d}, "Z"), 0)
        v = s.vari(s.m("SUBTRACT", 1, s.m("EXPONENT", s.m("DIVIDE", z, -.105))), self._vari(s, "ranta"), self._vari(s, "yla"))
        c = s.m("MAXIMUM", s.v("DOT_PRODUCT", d, self._aurinko(s)), 0)
        g = s.m("ADD", s.m("MULTIPLY", s.m("POWER", c, 7), .38), s.m("MULTIPLY", s.m("POWER", c, 110), .85))
        if kiekko:
            g = s.m("ADD", g, s.m("MULTIPLY", s.ala(c, .99985, .99992), 14))
        return s.v("ADD", v, s.v("SCALE", self._vari(s, "kajo"), sk=g))

    def paivita(self, t, i):
        u = float(self.vaihe(t))
        x = [q[0] for q in PAIVA]
        az = KATSE + math.radians(np.interp(u, [0, .74, 1], [30, -27, -40]))                     # vasemmasta reunasta oikeaan: itä -> länsi
        ko = math.radians(np.interp(u, [0, .20, .38, .56, .74, 1], [3.5, 19, 27, 17, .2, -7]))
        DE._saada(self.kartta.m, "ilma", self.ilma * (1 + .75 * float(S_(u, .78, .97))))                 # yöllä näkyy kauemmas: käyrät ja tähdet kohtaavat taivaanrannassa
        for tr in self.puut:
            for j, q in enumerate(self.NIMET):
                tr.nodes["paiva_" + q].outputs[0].default_value = (*(float(np.interp(u, x, [p[1 + j][c] for p in PAIVA])) for c in range(3)), 1)
            for j, q in enumerate((math.cos(az) * math.cos(ko), math.sin(az) * math.cos(ko), math.sin(ko))):
                tr.nodes["paiva_aurinko"].inputs[j].default_value = q


def kartan_jatke(k, leveys=16000.0, harva=6):
    """Kartta jatkuu joka suuntaan peilattuna maastona, kunnes ilma peittää sen: maailman reuna ei tule vastaan."""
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
