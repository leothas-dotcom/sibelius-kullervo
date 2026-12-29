"""Aalto 3, 3:30-7:18: kartan kolme muistoa, yöllinen tuisku, porot kaanonina hänen lyhtynsä perässä, neljä mollisointua ja E-duurin aurinko. Sama metsä kuin aallossa 2 (metsa.py)."""
import math

import bpy
import numpy as np

import alku as AL
import demo as DE
import hahmo as H
import hanki as HK
import huuru as HU
import ilma as IL
import jarvi as J
import liike as M
import metsa as ME
import nayttamo as N
import paikat as Q
import ranta as RA
import saumat as SA
import tunturi as TU
from otos import T, tahti
from solmut import uusi

S_ = M.pehmea
KUU = math.radians(52)


# ---------- yö ----------

def yo(o, kuu=.16, valotus=.9, tahdet=0.0, taivas=.75, usva=1 / 70.0):
    """Lumimyrskyn yö: ei horisonttia, vain hanki, joka hohtaa vähän, ja hänen lyhtynsä."""
    ME.NYKY, o.valotus, ME.PILVEN_VALO, ME.PILVEN_VARI = o, valotus, .034, (.26, .38, .74)
    ME.USVA = ((.010 * taivas, .015 * taivas, .032 * taivas), usva)
    IL.taivaskuva("kuu", KUU, .085 * taivas, (.70, .84, 1.12), katto=1.2, nakyva=1.5 if tahdet else 1.0)          # kuutaivas; myrskyssä se jää lumen taakse
    ME.AURINKO_NYT[:] = [KUU, .6, 0.0]
    a = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, (.50, .66, 1.0), "Kuu")
    a.data.type, a.data.angle, a.data.energy = "SUN", math.radians(3), kuu
    a.rotation_euler = (math.radians(-52), 0, KUU)
    return a


def lyhty(o, h, p, teho=1.0, sammuu=None):
    """Pyörän oma lyhty valaisee tien ja lumisateen. sammuu = hetki, jolloin se pimenee."""
    lo = next(q for q in o.s.objects if q.type == "LIGHT" and q.data.type == "SPOT")
    lo.data.color, lo.data.spot_blend, lo.data.shadow_soft_size = (1.0, .74, .42), .75, .04
    lo.data.spot_size = math.radians(58)
    lo.visible_glossy = False
    k = lambda t: 1.0 if sammuu is None else (1.0 if t < sammuu - .02 else max(0.0, .28 * math.exp(-(t - sammuu) / .07)))
    o.joka(lambda t, i: (setattr(lo.data, "energy", 430 * teho * k(t)), DE._saada(p.lasi, "teho", 32 * k(t))))
    X = h.P["root"]
    ha = DE.seuraa(o, h, (.35, .5, 2.6), (0, 0, 1.35), 46, .7, (1.0, .74, .46), "Hajavalo")                      # lumesta takaisin heijastuva valo hänen kasvoillaan
    ku = DE.seuraa(o, h, (2.2, -2.6, 3.4), (0, 0, 1.1), 110, 1.6, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (ha, ku), [*h.osat, *p.osat])
    o.joka(lambda t, i: setattr(ha.data, "energy", 46 * teho * k(t)))
    DE._ei_heijastu(o)
    return X


def tuisku(o, maa, kam, tuuli=(-6.0, -4.0, -.6), voima=1.0, n=42000, valo=.05, verho=0.0):
    """Lentävä lumi viiruina. verho > 0: lisäksi pyryn verhot, joiden peitto seuraa samaa voimaa."""
    TU.Tuisku(o, maa, kam, tuuli=tuuli, voima=voima, n=n, valo=valo if not verho else valo * 2.4)
    if verho:
        Lumiverho(o, maa, kam, tuuli, voima, verho)


class Lumiverho:
    """Pyry: tuulen ajamia lumiverhoja usealla etäisyydellä kamerasta. Kuvio on kiinni ilmassa eikä kamerassa, joten verhot liukuvat toistensa ohi oikein ja näkyvyys huononee kauas mentäessä."""
    def __init__(self, o, maa, kam, tuuli, voima, peitto=1.0, matkat=(3.4, 5.2, 8.0, 12.5, 20.0, 32.0, 52.0), vari=(.40, .53, .86), valo=.060):
        self.o, self.kam, self.voima, self.d = o, kam, voima if callable(voima) else (lambda t: voima), np.array(matkat)
        w = np.array(tuuli, float)
        v, su = float(np.linalg.norm(w)), w / np.linalg.norm(w)
        si = np.cross(su, [0, 0, 1.0]); si /= np.linalg.norm(si)
        m, s, ul = uusi("Lumiverho")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        aj, sk, no = s.arvo("aika", 0), s.attr("sk", "Fac"), s.attr("no", "Fac")
        u = s.m("SUBTRACT", s.v("DOT_PRODUCT", P, tuple(su)), s.m("MULTIPLY", aj, v))
        q, z = s.v("DOT_PRODUCT", P, tuple(si)), s.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z")
        yht = lambda a, b, c: s.n("ShaderNodeCombineXYZ", {"X": s.m("ADD", s.m("MULTIPLY", u, a), no), "Y": s.m("MULTIPLY", q, b), "Z": s.m("ADD", s.m("MULTIPLY", z, c), s.m("MULTIPLY", aj, .22))})
        hieno = s.kohina(s.v("SCALE", yht(.11, .50, .72), sk=sk), 1.0, 7, .64)
        iso = s.kohina(yht(.030, .055, .085), 1.0, 3, .5)                                          # puuskan muoto: välillä lähes kirkasta, välillä ei näe mitään
        a = s.m("MULTIPLY", s.ala(hieno, .43, .80), s.m("ADD", .18, s.m("MULTIPLY", s.ala(iso, .38, .66), .95)))
        mz = s.m("ADD", .55, s.m("MULTIPLY", s.m("EXPONENT", s.m("MULTIPLY", s.m("MAXIMUM", s.m("SUBTRACT", z, s.arvo("maa", 0)), 0), -.30)), .75))      # tihein lähellä hankea
        a = s.m("MULTIPLY", a, s.ala(s.m("SUBTRACT", z, s.attr("mk", "Fac")), .02, 1.1))                  # verho haihtuu maata kohti: taso leikkaisi tien suorana vaakaviivana
        a = s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", a, mz), s.attr("al", "Fac")), s.arvo("voima", 0), raja=True)
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": vari, "Strength": valo}), 1: s.n("ShaderNodeBsdfTranslucent", {"Color": (.70, .76, .90)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        k, self.m, self.maa, self.peitto = len(matkat), m, maa, peitto
        self.ob = Q.verkko("lumiverho", np.zeros((k * 4, 3)), np.arange(k * 4).reshape(-1, 4), m, dict(sk=np.repeat((9.0 / self.d) ** .7, 4), no=np.repeat(np.arange(k) * 7.31, 4), al=np.repeat(np.interp(np.log(self.d), np.log([3, 6, 50]), [.34, .52, .80]), 4), mk=np.zeros(k * 4)))
        self.ob.visible_shadow = self.ob.visible_glossy = self.ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        x = self.kam(t, i)
        c, g, f = np.asarray(x[0], float), np.asarray(x[1], float), float(x[2])
        e = (g - c) / np.linalg.norm(g - c)
        r = np.cross(e, [0, 0, 1.0]); r /= np.linalg.norm(r)
        y = np.cross(r, e)
        k = 18.0 / f * 1.35                                                                          # puolikas kuva-ala ja vara käsivaran keinunnalle
        V = np.array([[c + d * (e + sx * k * r + sy * k * y) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d in self.d])
        self.ob.data.vertices.foreach_set("co", V.reshape(-1).astype(np.float32))
        q = c + e * self.d[:, None]
        self.ob.data.attributes["mk"].data.foreach_set("value", np.repeat(np.asarray(self.maa(q[:, 0], q[:, 1]), np.float32), 4))
        self.ob.data.update()
        mies = getattr(self.o, "mies", None)                                                       # verho hänen edessään on ohut: muuten hän haalistuu haamuksi, mutta varjo jää
        if mies is not None and "root" in mies.P:
            r_ = np.asarray(mies.P["root"][min(i, len(mies.P["root"]) - 1)], float)
            ed = float((r_ - c) @ e)
            al = np.repeat(np.interp(np.log(self.d), np.log([3, 6, 50]), [.34, .52, .80]) * (.30 + .70 * S_(self.d - ed, -.2, 1.0)), 4)
            self.ob.data.attributes["al"].data.foreach_set("value", al.astype(np.float32))
            self.ob.data.update()
        nn = self.m.node_tree.nodes
        nn["aika"].outputs[0].default_value, nn["voima"].outputs[0].default_value = t, self.peitto * float(self.voima(t))
        nn["maa"].outputs[0].default_value = float(np.asarray(self.maa(g[0], g[1])))


TIE = [(np.array([[0.0, -160.0], [0.0, 160.0]]), 2.7)]


def tiemetsa(o, y0, y1, lahi=(-7, 7), vapaa=1.6, siemen=5, tiheys=.05, **k):
    maa = ME.Maa([], [], tiet=TIE, tz=0.0)
    ME.maa_verkot(maa, lahi[0], lahi[1], y0, y1, tark=.055)
    P = ME.kuuset(maa, alue=(-34, 34, y0 - 30, y1 + 45), siemen=siemen, vapaa=vapaa, tiheys=tiheys, **k)
    ME.ei_pudotusta(o, maa, P)
    return maa


def rinnalla(o, maa, e, lista, kamera=(0, 0), turkki=4, karvaa=16000, tahtiin=1.0):
    """Porot, jotka juoksevat hänen vauhtiaan. lista: [(sivulle, eteen, koko, tulohetki, lähtöhetki)]: hetket ohjaavat poron omaa valoa: se tulee näkyviin, kun sen ääni alkaa."""
    X = e.X @ N.C.T
    het = [q for q in TU.puolet() if o.t0 - 1.5 < q < o.t1 + 1.5]
    v = np.gradient(X[:, 1], o.t)
    pa = [(X[0, 0] + a, X[0, 1] + b, math.pi, 0, k) for a, b, k, *_ in lista]
    to = TU.Tokka(o, maa, pa, laukka=(1.0, het), kamera=kamera, turkki=turkki, karvaa=karvaa)
    for j, (q, (a, b, k, t0, t1)) in enumerate(zip(to.p, lista)):
        s = .10 * np.sin(o.t * .7 + j * 2.1)
        jaa = 0 if t1 is None else np.cumsum(S_(o.t, t1, t1 + 1.4)) / N.FPS * 4.5                                # lähtöhetken jälkeen poro jää jälkeen
        q["X"] = np.column_stack([X[:, 0] + a + s, X[:, 1] + b - jaa])[:len(o.t)]
        q["A"] = np.full(len(o.t), math.pi) + .03 * np.sin(o.t * .9 + j)
        q["v"] = v[:len(o.t)]
        ob = [q["ob"]] + ([q["turkki"]] if "turkki" in q else [])
        l1 = N.valo(o.s, (0, 0, 3), (0, 0, 0), 0, 1.0, (.48, .64, 1.0), "Poron kuu")
        l2 = N.valo(o.s, (0, 0, 3), (0, 0, 0), 0, .6, (1.0, .72, .40), "Poron lyhty")
        AL.vain(o, (l1, l2), ob)
        for w in (l1, l2):
            w.visible_glossy = w.visible_diffuse = False

        def paiv(t, i, q=q, l1=l1, l2=l2, t0=t0, t1=t1):
            x, y = q["X"][min(i, len(q["X"]) - 1)]
            u = S_(t, t0 - .1, t0 + .55) * (1 if t1 is None else 1 - .85 * S_(t, t1 + .2, t1 + 1.3))
            l1.location, l2.location = (x + 2.0, y - 2.2, 3.0), (x * .3, y + 2.6, 1.5)
            N.kohti(l1, (x, y, .8)); N.kohti(l2, (x, y, .8))
            l1.data.energy, l2.data.energy = 90 * u, 60 * u
        o.joka(paiv)
    o.joka(to.paivita)
    return to


def ajo(o, maa, y0, ilme=None, tarkkuus=1, kumara=.6, seisoo=0.0, teho=1.0, sammuu=None, joka=2, kangas=True):
    """Hän ajaa tietä +y-suuntaan. joka 2 = polkaisu puolinuotilla, 1 = tahdilla (hidas)."""
    b = [q for q in TU.puolet(joka) if o.t0 - 4 < q < o.t1 + 4]
    h, e, p = TU.pyoralla(o, maa, (0, y0), math.pi / 2, b, tarkkuus=tarkkuus, kumara=kumara, seisoo=seisoo, ilme=ilme, kangas=kangas)
    lyhty(o, h, p, teho, sammuu)
    k = AL._kehys(o, e, .8)                                                                # [eteen, vasemmalle, ylös]
    return h, e, p, k


# ---------- otokset ----------

def y01(o):
    """Kaanon ppp: musta yö ja yksi valo, joka tulee kohti tuiskun läpi."""
    yo(o, kuu=.10)
    maa = tiemetsa(o, -34, 8, kiellot=[(1.2, 3.0, 3.0)])
    h, e, p, k = ajo(o, maa, -30, teho=.8)
    kam = lambda t, i: (np.array([1.15, 2.6, .85]), np.array([.05, -12, 1.35]), 40)
    tuisku(o, maa, kam, tuuli=(-5.0, 3.0, -.6))
    o.kamera(kam, None, keinu=.4)


def y01b(o):
    """Kaanon tihenee: jokaisella uudella äänellä valon reunaan ilmestyy uusi poro, kukin edellisen jäljessä."""
    yo(o)
    maa = tiemetsa(o, -30, 52, lisat=[(-4.8, y, 9 + (y % 3)) for y in range(-26, 60, 7)])
    h, e, p, k = ajo(o, maa, -8, tarkkuus=1, ilme=lambda t: {"vakava": .5 * (1 - S_(t, tahti(177), tahti(178))), "hellyys": .7 * S_(t, tahti(177), tahti(178.5))})
    tu = [T("K_tihenee"), tahti(177.5), tahti(179), T("K_sellot")]
    rinnalla(o, maa, e, [(.95, -3.0, 1.0, tu[0], None), (-.55, -6.0, .95, tu[1], None), (1.05, -9.2, 1.04, tu[2], None), (-.45, -12.4, .97, tu[3], None)], kamera=(3, 0))

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [4.6 - .5 * a, -2.35 + .2 * a, 1.35 + .25 * a]), k(i, [-2.6 - 1.2 * a, .1, 1.05]), 30
    tuisku(o, maa, kam, tuuli=(-5.0, -3.0, -.6))
    o.kamera(kam, None, keinu=.9)


def _taluttaa(o, tarkkuus, yl=1.45, kumara=.12, punainen=0.0, porot=((.9, -3.2), (-.5, -5.6), (.8, -8.2), (-.6, -10.6)), alku=0.0):
    """Hän kävelee ja taluttaa pyörää (rajauksen alapuolella), lyhty valaisee lunta hänen edessään. Askel joka näppäyksellä, porot jonossa perässä samaa tahtia."""
    maa = tiemetsa(o, -24, 22, siemen=8)
    h = H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")
    e = TU.kay(o, h, maa, TU.puolet(), math.pi, (0, alku), kumara=kumara)
    X = e.L @ N.C.T
    zl = np.load(J.D / "porot" / "poro_liike.npz")
    het = [q for q in TU.puolet(1) if o.t0 - 2 < q < o.t1 + 2]
    to = TU.Tokka(o, maa, [(X[0, 0] + a, X[0, 1] + b, math.pi, 0, .97 + .02 * j) for j, (a, b) in enumerate(porot)], laukka=(1.0, het), kamera=(0, 4), turkki=4, karvaa=22000)
    ka = (lambda z: np.array([z["V"][..., 0].mean(), z["V"][..., 1].mean(), 0]) / TU.MITTA)(np.load(J.D / "porot" / "poro.npz"))
    kv = zl["kavely"][:56]
    to.La = kv[np.round(np.linspace(0, 55, 24)).astype(int)] / TU.MITTA - ka
    for j, (q, (a, b)) in enumerate(zip(to.p, porot)):
        q["X"] = np.column_stack([X[:, 0] + a, X[:, 1] + b])[:len(o.t)]
        q["A"] = np.full(len(o.t), math.pi)
        q["ph"] = np.interp(o.t, het, np.arange(len(het))) + .21 * j                      # kaanon: sama askel, porrastettuna
    o.joka(to.paivita)
    return maa, h, e, to


def _talutusvalot(o, h, to):
    ly = DE.seuraa(o, h, (.55, .55, .95), (.4, 7, .2), 0, .06, (1.0, .74, .42), "Lyhty")
    ly.data.type = "SPOT"
    ly.data.spot_size, ly.data.spot_blend, ly.data.energy = math.radians(64), .9, 430
    ha = DE.seuraa(o, h, (.7, 1.5, .9), (0, 0, 1.5), 30, .5, (1.0, .72, .42), "Hajavalo")
    ku = DE.seuraa(o, h, (2.4, -2.8, 3.2), (0, 0, 1.2), 90, 1.4, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (ha, ku), h.osat)
    pv = DE.seuraa(o, h, (2.6, -4.0, 4.5), (0, -7, .8), 420, 3.0, (.48, .64, 1.0), "Porojen kuu")
    pl = DE.seuraa(o, h, (.2, -.8, 2.2), (0, -6, .8), 34, 1.0, (1.0, .72, .42), "Porojen lyhty")
    AL.vain(o, (pv, pl), TU.turkit(to))
    DE._ei_heijastu(o)


def y02(o):
    """Askellus: kaksi askelta tahdissa. Hän kävelee, porot jonossa perässä samaa tahtia."""
    yo(o)
    maa, h, e, to = _taluttaa(o, 1, alku=-4.5)
    DE.nayttele(o, h, e, .5)
    _talutusvalot(o, h, to)
    HU.Huuru(o, h, vali=2.0, voima=1.4)
    k = o.sile(h.P["root"], 1.0)

    def kam(t, i):
        p, a = k[min(i, len(k) - 1)], S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([p[0] - 1.5 + .5 * a, p[1] + 3.3 + .3 * a, 1.72]), np.array([p[0] + .1, p[1] - 2.2, 1.36]), 32
    tuisku(o, maa, kam, tuuli=(-3.5, -2.5, -.7), voima=lambda t: .8)
    o.kamera(kam, None, keinu=.6)


def punaiset(o, y, x0, x1, z, n=13, siemen=4):
    """Tuulivoimaloiden lentoestevalot horisontissa: kaikki syttyvät ja sammuvat yhtä aikaa, kerran puolinuotissa."""
    r = np.random.default_rng(siemen)
    x = np.linspace(x0, x1, n) + r.normal(0, (x1 - x0) / n * .16, n)
    yy = y + r.uniform(-.12, .12, n) * y
    m, s, ul = uusi("Punainen valo")
    s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .035, .02), "Strength": s.arvo("teho", 0)}).outputs[0], ul.inputs[0])
    t_ = N.aine("Masto", (.012, .015, .025), .9)
    d = np.hypot(x, yy)
    for a, b, zz, dd in zip(x, yy, z + r.normal(0, z * .05, n), d):
        q = Q.putki("masto", [[a, b, -20], [a, b, zz]], dd * .0007, t_, 6)
        w = Q.laatikot("valo", [[a, b, zz + dd * .002]], [[dd * .0042] * 3], m, viiste=dd * .0012)
        for ob in (q, w):
            ob.visible_shadow = False
    het = [q for q in TU.puolet() if o.t0 - 3 < q < o.t1 + 1]

    def voima(t):
        u = [t - q for q in het if q <= t + .02]
        return math.exp(-max(u[-1] - .16, 0) / .16) if u else 0.0
    o.joka(lambda t, i: DE._saada(m, "teho", .35 + 26 * voima(t)))
    return voima


def y03(o):
    """Hakkaus: kaikki muu lakkaa, myös tuuli. Kaukana rivi punaisia valoja vilkkuu yhtä aikaa. Hän ja porot seisovat ja katsovat."""
    yo(o, kuu=.22, tahdet=.35, usva=1 / 260.0)
    maa, P = _yolaki(o)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi, (0, 0), a=1.0, rauha=.7)
    DE.nayttele(o, h, e, .4, kangas=False)
    HU.Huuru(o, h, vali=2.2, voima=1.6)
    to = TU.Tokka(o, maa, [(1.7, -.7, math.pi - .2, 262, 1.0), (-2.0, -1.4, math.pi + .25, 205, .96), (3.4, .6, math.pi - .1, 120, 1.03), (-3.9, .4, math.pi + .1, 60, .98)], kamera=(0, -6), turkki=4, karvaa=22000)
    o.joka(to.paivita)
    v = N.valo(o.s, (3.5, -5, 5), (0, 0, 1), 260, 3, (.46, .62, 1.0), "Kuutamo")
    w = N.valo(o.s, (.5, 5.5, .5), (0, 0, 1.0), 240, .6, (1.0, .72, .42), "Lyhty hangella")
    AL.vain(o, (v, w), [*h.osat, *TU.turkit(to)])
    DE._ei_heijastu(o)
    punaiset(o, 1500, -620, 620, 78)
    ME.Kiteet(o, (0, 2, 2.6), (8, 9, 3.2), n=3500, putoa=.55, tuuli=(0, 0))
    o.kamera(lambda t, i: (np.array([.7, -6.4 - .5 * S_(t, o.t0, o.t1), 1.5]), np.array([.1, 20, 2.1]), 30), None, keinu=.12)


def _yolaki(o, **k):
    """Metsän reuna yöllä: laakso ja kaukaiset tunturit tummina."""
    maa = ME.Laki([], [(0, 0, 4.0)])
    m = ME.m_hanki()

    def ruudukko(nimi, xs, ys, pois=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        n, q = X.shape
        a = np.arange(n * q).reshape(n, q)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        if pois:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            F = F[~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))]
        Q.verkko(nimi, np.stack([X, Y, maa(X, Y)], -1).reshape(-1, 3), F, m, silea=True)
    o.hanki = HK.Hanki(o, maa, m, -12, 12, -9, 12, .055)
    ruudukko("laakso", np.arange(-900, 901, 3.0), np.arange(-40, 1701, 3.0), (-13.5, 13.5, -11.5, 19.5))
    P = ME.kuuset(maa, alue=(-420, 420, 22, 900), tiheys=.022, vapaa=9.0, siemen=11, lisat=k.get("lisat", [(-9.5, 9, 10), (10.5, 8, 11.5), (13, 15, 10)]))
    ME.ei_pudotusta(o, maa, P)
    return maa, P


def y04(o):
    """Askellus palaa, sellot esiin: hänen kasvonsa lyhdyn valossa, askel joka näppäyksellä."""
    yo(o)
    maa, h, e, to = _taluttaa(o, 2, alku=-5.0, porot=((.75, -2.6), (-.8, -4.2), (.9, -6.6)))
    ka = e.P()["head"] + np.array([.2, -.3, -5.0])
    e.katso(ka, .4)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .5)
    _talutusvalot(o, h, to)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .4, "hellyys": .5 * S_(t, o.t0 + 2, o.t0 + 5)})
    HU.Huuru(o, h, vali=2.0, voima=1.4)
    k = o.sile(h.P["root"], 1.0)

    def kam(t, i):
        p, a = k[min(i, len(k) - 1)], S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([p[0] + .75 - .35 * a, p[1] + 2.0, 1.50]), np.array([p[0] + .12, p[1], 1.48]), 40
    tuisku(o, maa, kam, tuuli=(-3.5, -2.5, -.7), voima=lambda t: .8)
    o.kamera(kam, 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.5)


def y04b(o):
    """Toinen hakkaus: valot hänen kasvoillaan. Sävel painuu, ja hänen katseensa painuu sen mukana."""
    yo(o, kuu=.10)
    maa = tiemetsa(o, -16, 6, siemen=8)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi, (0, 0), a=1.4, rauha=.9)
    n = S_(o.t, T("hakkaus_liukuu"), T("hakkaus_liukuu") + 2.2)[:, None]
    ka = e.P()["head"] + np.array([.4, .25, -6.0]) * (1 - n) + np.array([.6, -1.7, -3.2]) * n
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .4)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .5, "suru": .55 * S_(t, T("hakkaus_liukuu"), T("hakkaus_liukuu") + 2)})
    HU.Huuru(o, h, vali=2.4, voima=1.5)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [.5, 2.4, .5]), tuple(c), 0, .7, (1.0, .05, .03), "Punainen"), N.valo(o.s, tuple(c + [1.6, .8, -.5]), tuple(c), 9, .5, (1.0, .72, .42)), N.valo(o.s, tuple(c + [-1.6, -1.3, 1.2]), tuple(c), 26, 1.0, (.48, .64, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    het = [q for q in TU.puolet() if o.t0 - 3 < q < o.t1 + 1]
    o.joka(lambda t, i: setattr(v[0].data, "energy", 1.5 + 34 * math.exp(-max(t - max(q for q in het if q <= t + .02) - .16, 0) / .16)))
    k = o.sile(h.P["head"], 1.4)
    ME.Kiteet(o, c + [0, .2, 0], (2.6, 3, 1.8), n=1500, koko=.0018, putoa=.5, tuuli=(0, 0))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.40 - .1 * S_(t, o.t0, o.t1), 1.35 - .12 * S_(t, o.t0, o.t1), .02]), k[min(i, len(k) - 1)] + np.array([.05, 0, .01]), 58), 2.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .04]), keinu=.2)


def kilahdus(o):
    """Triangelin lyönnit: kiteet välähtävät kaksi kertaa tahdissa."""
    het = [q for q in TU.puolet() if o.t0 - 2 < q < o.t1 + 1]
    return lambda t: .15 + .85 * math.exp(-max(t - max([q for q in het if q <= t + .02] or [t - 9]), 0) / .17)


def _kisa(o, lista, y0=-8, alue=(-26, 60), ilme=None, tarkkuus=1, kumara=.75, seisoo=0.0, teho=1.1, kiteita=5000, **k):
    yo(o, kuu=.20)
    maa = tiemetsa(o, alue[0], alue[1], siemen=6, **k)
    h, e, p, ke = ajo(o, maa, y0, tarkkuus=tarkkuus, kumara=kumara, seisoo=seisoo, teho=teho, ilme=ilme or (lambda t: {"ilo": .8}))
    to = rinnalla(o, maa, e, lista, kamera=(0, 0), turkki=6)
    X = o.sile(e.X @ N.C.T, .6)
    ME.Kiteet(o, lambda t, i: X[min(i, len(X) - 1)] + [0, 2, 1.8], (5, 9, 2.6), n=kiteita, koko=.0024, putoa=.4, tuuli=(-1.5, -1.0), valke=kilahdus(o))
    ME.kaviopoly(o, to, koko=2.0, vokseli=.15, tiheys=.8)
    return maa, h, e, p, ke


def y05(o):
    """Fis-urkupiste ja triangeli: hän on taas satulassa, ja porot ottavat kisan vastaan."""
    maa, h, e, p, k = _kisa(o, [(1.9, -2.2, 1.0, T("kaanon_fis"), None), (2.4, -5.4, .96, tahti(203.5), None)])

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [1.9 - 1.5 * a, 4.2, 1.05 + .2 * a]), k(i, [-.2 - .5 * a, -.5, 1.0]), 30
    tuisku(o, maa, kam, tuuli=(-2.0, -3.0, -.7), voima=.6)
    o.kamera(kam, None, keinu=1.2)


def y05b(o):
    """Kaanonin uusi kierros: edestä. Hän vilkaisee sivulle ja hymyilee."""
    tu = [T("kaanon_fis_2"), tahti(207), tahti(208.5)]
    maa, h, e, p, k = _kisa(o, [(1.55, -1.5, 1.0, o.t0 - 2, None), (-1.75, -2.4, .97, tu[0], None), (1.95, -4.8, .95, tu[1], None), (-1.5, -6.0, 1.03, tu[2], None)], tarkkuus=2, ilme=lambda t: {"ilo": .3 + .6 * S_(t, tu[0] + .3, tu[0] + 1.5)})

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [3.9 - .5 * a, -.7 + 1.0 * a, 1.05 + .15 * a]), k(i, [0, .05, 1.15]), 34
    tuisku(o, maa, kam, tuuli=(-2.0, -3.0, -.7), voima=.6)
    o.kamera(kam, 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.2)


def y05c(o):
    """Kolmas kierros, äänet lähempänä toisiaan: lyhdyn valo tiellä, porot molemmin puolin."""
    maa, h, e, p, k = _kisa(o, [(1.7, 1.2, 1.0, o.t0 - 2, None), (-1.8, .2, .97, o.t0 - 2, None), (1.9, 4.2, .95, tahti(211), None), (-1.9, 5.0, 1.03, tahti(212), None), (2.2, -2.4, 1.0, o.t0 - 2, None)])

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .3)
        return k(i, [-4.4 + .5 * a, -.5 + .8 * a, 2.0 - .2 * a]), k(i, [6, 0, .95]), 27
    tuisku(o, maa, kam, tuuli=(-2.0, -3.0, -.7), voima=.6)
    o.kamera(kam, None, keinu=1.2)


def y06(o):
    """Kaanonin huippu: kaikki rinnakkain täyttä vauhtia."""
    r = np.random.default_rng(3)
    li = [(s * (1.75 + .9 * (j % 2)), 4.6 - 2.5 * j + r.normal(0, .3), r.uniform(.92, 1.05), o.t0 - 2, None) for j in range(5) for s in (1, -1)]
    maa, h, e, p, k = _kisa(o, li, kiteita=8000, teho=1.4)

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [6.4 + .6 * a, 3.4 - 2.6 * a, 2.1 + .6 * a]), k(i, [-1.0, 0, .9]), 28
    tuisku(o, maa, kam, tuuli=(-2.0, -4.0, -.7), voima=.6)
    o.kamera(kam, None, keinu=1.4)


def y06b(o):
    """Leimahdus: hän nauraa, nousee polkimille ja kiihdyttää. Notkahdus: hän on ajanut niiden ohi, ja porot jäävät valon ulkopuolelle."""
    tn = T("fis_notkahdus") - 1.4
    maa, h, e, p, k = _kisa(o, [(1.55, -1.3, 1.0, o.t0 - 2, tn), (-1.7, -2.2, .97, o.t0 - 2, tn + .15), (1.8, -4.4, 1.0, o.t0 - 2, tn + .3)], tarkkuus=2, seisoo=S_(o.t, o.t0 + .5, o.t0 + 1.4), ilme=lambda t: {"ilo": 1.0 * (1 - S_(t, o.t1 - .7, o.t1))})

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [3.1 - .4 * a, -1.0 + .5 * a, 1.35 + .1 * a]), k(i, [0, 0, 1.28]), 34
    tuisku(o, maa, kam, tuuli=(-2.0, -4.0, -.7), voima=lambda t: .5 + .5 * S_(t, tn, o.t1))
    o.kamera(kam, 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.3)


def y07(o):
    """Nousu: hän polkee yksin yhä kovempaa, myrsky palaa portaittain. Iskulla lyhty sammuu."""
    ti = T("isku_fis")
    yo(o, kuu=.13)
    maa = tiemetsa(o, -26, 46, siemen=9)
    h, e, p, k = ajo(o, maa, -8, tarkkuus=2, kumara=.95, seisoo=.9, teho=1.3, sammuu=ti, ilme=lambda t: {"viha": .25 + .75 * S_(t, o.t0, ti), "vakava": .4})

    def kam(t, i):
        a = S_(t, o.t0 - .3, ti)
        return k(i, [3.6 - 1.0 * a, .9 - .6 * a, .95 + .1 * a]), k(i, [0, 0, 1.15 + .1 * a]), 36
    tuisku(o, maa, kam, tuuli=(-5.0, -9.0, -.8), n=70000, voima=lambda t: min(1, .3 + .7 * SA.portaat(t, [tahti(222.5 + .5 * j) for j in range(7)], .3)))
    o.kamera(kam, 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.6)


# ---------- pimeys ja nousu ----------

def _rinne(o, kuu=.42, tahdet=0.0, usva=1 / 150.0, lahi=(-14, 14, -14, 18), nousu=.0, valotus=1.0):
    """Puuton rinne yöllä, vain muutama yksinäinen lumikuusi: tuuli pääsee täysin."""
    yo(o, kuu=kuu, tahdet=tahdet, usva=usva, valotus=valotus)
    maa = ME.Maa([(np.array([[-70.0, 0], [70.0, 0]]), 2.0), (np.array([[0.0, -70.0], [0.0, 70.0]]), 1.5)], [], rinne=.16, nousu=nousu)
    ME.maa_verkot(maa, *lahi, tark=.055)
    return maa


def juoksee(o, h, maa, suunta, paikka, kumara=.32, pituus=1.1):
    return ME.kahlaa(o, h, maa, TU.puolet(2), suunta, paikka, syv=.22, kumara=kumara, pituus=pituus, tyo=1.7, takana=True)


def lumiaallot(o, hetket, maa, suunta=-1, y=(3, 60), x0=30.0, vauhti=6.5, koko=2.6, tiheys=.62, siemen=5, n=460):
    """Teeman hidas aika: jokaisesta pitkästä sävelestä vyöryy yksi matala lumiaalto rinteen poikki."""
    r, H_ = np.random.default_rng(siemen), []
    for t in hetket:
        yy = r.uniform(*y, n)
        u = r.exponential(1.0, n)                                                            # etureuna on jyrkkä, helma laahaa perässä ja harvenee
        xx = -suunta * x0 + .28 * yy * suunta - suunta * 3.6 * u + r.normal(0, .7, n) + 1.5 * np.sin(yy * .55 + t)
        H_.append(np.column_stack([t + r.uniform(-.1, .5, n), xx, yy, maa(xx, yy) + r.exponential(.55, n) + .16 * u, 0 * xx, 0 * xx, r.uniform(0, 1.0, n), koko * r.uniform(.20, .62, n) * (1 + yy / 60), r.uniform(6, 10, n)]))
    ME.Pilvet(o, np.concatenate(H_), tiheys=tiheys, vokseli=.36, tuuli=(suunta * vauhti, -.5), pyorre=.55, vajoaa=.02)


def kylmavalo(o, h, takaa=200, edesta=16):
    a = DE.seuraa(o, h, (2.6, 4.2, 3.4), (0, 0, 1.0), takaa, 1.8, (.50, .68, 1.0), "Kuun reuna")
    b = DE.seuraa(o, h, (-2.4, -4.0, 2.8), (0, 0, 1.1), edesta * 3, 2.5, (.36, .50, .95), "Yon tayte")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    return a, b


HITAAT = [229, 230.5, 231, 233, 234, 235]


def y08(o):
    """c-molli, kaksi aikaa: hän kahlaa pimeässä pienenä ja kiireellä. Rinteen poikki vyöryy hitaita lumiaaltoja, yksi teeman pitkälle sävelelle."""
    maa = _rinne(o, lahi=(-22, 22, -10, 14))
    P = ME.kuuset(maa, alue=(-90, 90, 8, 150), tiheys=.0045, siemen=3, vapaa=4)
    ME.ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = juoksee(o, h, maa, math.pi / 2, (-13, 0))
    DE.nayttele(o, h, e, .6, kangas=False)
    kylmavalo(o, h, 300, 20)
    lumiaallot(o, [tahti(q) for q in HITAAT], maa, suunta=-1, x0=34)
    k = o.sile(h.P["root"], 1.5)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        x = k[min(i, len(k) - 1), 0]
        return np.array([x * .55 + 1, -13.0, 2.0 + .5 * a]), np.array([x * .75, 6, 2.6]), 29
    tuisku(o, maa, kam, tuuli=(-11.0, -2.0, -.6), n=60000, voima=.8, verho=0.9)
    o.kamera(kam, None, keinu=.7)


def y08b(o):
    """Hidas teema täyteläisempänä: rinnalla lähempää. Hän juoksee vastatuuleen, aallot kulkevat hänen ylitseen."""
    maa = _rinne(o, lahi=(-20, 30, -8, 12))
    P = ME.kuuset(maa, alue=(-60, 90, 7, 110), tiheys=.006, siemen=4, vapaa=4)
    ME.ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = juoksee(o, h, maa, math.pi / 2, (-14, 0), kumara=.42, pituus=.95)
    DE.nayttele(o, h, e, .6)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .6, "vakava": .5})
    HU.Huuru(o, h, vali=.9, voima=1.4)
    kylmavalo(o, h, 260, 26)
    lumiaallot(o, [T("c_isku"), T("c_teema_taysi"), tahti(238), tahti(239), tahti(241)], maa, suunta=-1, y=(1.8, 40), x0=22, vauhti=8.5, koko=2.0)
    k = o.sile(h.P["root"], 1.2)

    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        x = k[min(i, len(k) - 1), 0]
        return np.array([x + 2.0 - 1.4 * a, -5.0 + .8 * a, 1.15]), np.array([x + .5, 0, 1.25]), 32
    tuisku(o, maa, kam, tuuli=(-12.0, -2.0, -.6), n=60000, voima=.9, verho=1.0)
    o.kamera(kam, None, keinu=1.3)


def y08c(o):
    """As-molli, torven aihe vilahtaa: hän pysähtyy hengästyneenä ja katsoo sinne, missä kultainen valo kerran oli. Se on vain kajo horisontissa."""
    maa = _rinne(o, kuu=.25)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, .4, (0, 0), a=2.0, nop=.6, rauha=.6)
    s1 = S_(o.t, o.t0 + .5, o.t0 + 1.8)[:, None]
    s2 = S_(o.t, T("c_kaari") + 1.6, T("c_kaari") + 3.4)[:, None]
    R = M.Ry(np.array(.4))
    P0 = e.P()["head"]
    ka = P0 + (R @ np.array([-.3, -1.2, 2.6])) * (1 - s1) + (R @ np.array([1.9, .25, 2.4])) * (s1 - s2) + (R @ np.array([.2, 1.0, 2.8])) * s2
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .5)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .8, "vakava": .5 * S_(t, T("c_kaari"), T("c_kaari") + 3)})
    HU.Huuru(o, h, vali=1.5, voima=1.8)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [2.4, -.4, .1]), tuple(c), 0, .8, (1.0, .56, .20), "Kaukainen kulta"), N.valo(o.s, tuple(c + [-1.6, 1.7, 1.0]), tuple(c), 70, .9, (.50, .68, 1.0)), N.valo(o.s, tuple(c + [-1.0, -1.9, .6]), tuple(c), 12, 1.6, (.40, .54, .95)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: setattr(v[0].data, "energy", 30 * S_(t, T("as_molli"), T("as_molli") + .8) * (1 - S_(t, T("c_kaari") + .8, T("c_kaari") + 3.0))))
    k = o.sile(h.P["head"], 1.4)
    kam = lambda t, i: (k[min(i, len(k) - 1)] + np.array([.30 - .15 * S_(t, o.t0, o.t1), -1.85 + .2 * S_(t, o.t0, o.t1), .02]), k[min(i, len(k) - 1)] + np.array([.03, 0, .01]), 52)
    tuisku(o, maa, kam, tuuli=(-7.0, 1.0, -.6), voima=.6, verho=0.55)
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.02, -.09, .04]), keinu=.5)


def puuskat(o, maa, k, hetket, siemen=7, n=150, tiheys=1.2):
    """Tuulenpuuska: lumiseinä, joka lähtee rinteestä juuri aallon alkaessa ja kulkee hänen ylitseen. hetket: [(t, voima)]."""
    r, H_ = np.random.default_rng(siemen), []
    for t, w in hetket:
        p = k[int(np.clip(round((t - o.t0) * N.FPS), 0, len(k) - 1))]
        m = int(n * w)
        x, y = p[0] + r.normal(0, 4.5, m), p[1] + r.uniform(1.5, 11, m)
        H_.append(np.column_stack([t - .25 + r.uniform(0, 1.1, m), x, y, maa(x, y) + r.uniform(.0, 2.2, m) * w, r.normal(-2, 1, m), r.normal(-9, 2, m) * w, r.uniform(.2, 2.0, m), r.uniform(.5, 1.2, m) * w, r.uniform(1.4, 2.6, m)]))
    ME.Pilvet(o, np.concatenate(H_), tiheys=tiheys, vokseli=.24, tuuli=(-2, -6), pyorre=.6)


def _kiipeaa(o, hetket, tarkkuus=1, kumara=.5, nousu=.20, alku=-3.0, jako=1, **k):
    maa = _rinne(o, nousu=nousu, **k)
    h = H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")
    e = ME.kahlaa(o, h, maa, TU.puolet(jako), math.pi, (0, alku), kumara=kumara * .8, pituus=.72, tyo=1.5)
    isk = sum(np.exp(-np.clip(o.t - t, 0, None) / .8) * S_(o.t, t - .1, t + .35) * w for t, w in hetket) if hetket else 0 * o.t
    ax = np.tile(M.Ry(np.array(math.pi)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .9, "neck02": .9, "neck03": .9, "head": .8}, M.kierto_akselista(ax, .26 * isk))
    return maa, h, e


def y09(o):
    """G alkaa jylistä: hän kiipeää tunturiin vastatuuleen. Joka purkaus on puuska, joka taivuttaa hänet."""
    het = [(T("purkaus_1"), .8), (T("purkaus_2"), 1.1)]
    maa, h, e = _kiipeaa(o, het)
    P = ME.kuuset(maa, alue=(-50, 50, 6, 110), tiheys=.008, siemen=5, vapaa=3.5)
    ME.ei_pudotusta(o, maa, P)
    DE.nayttele(o, h, e, .6)
    kylmavalo(o, h, 300, 26)
    k = o.sile(h.P["root"], 1.2)

    def kam(t, i):
        p, a = k[min(i, len(k) - 1)], S_(t, o.t0 - .5, o.t1 + .5)
        return p + np.array([1.6 - .8 * a, -4.6 - .4 * a, -.35]), p + np.array([0, 3, .75]), 28
    puuskat(o, maa, k, het)
    tuisku(o, maa, kam, tuuli=(-3.0, -11.0, -.8), n=70000, voima=lambda t: .45 + .5 * max([w * math.exp(-max(t - q, 0) / 1.3) for q, w in het if t >= q - .1] or [0]), verho=1.15)
    o.kamera(kam, None, keinu=1.4)


def y09b(o):
    """Juoksu ylös ja triangeli: puuska nostaa pilven pois, ja hetken näkyvät tähdet ja revontulet. Kaikki kimaltaa."""
    tj, tt = T("O_juoksu"), T("triangeli_3")
    maa = _rinne(o, tahdet=2.2, usva=1 / 900.0, nousu=.10, kuu=.5)
    P = ME.kuuset(maa, alue=(-90, 90, 9, 190), tiheys=.010, siemen=5, vapaa=4.5, lisat=[(-5.4, 7.5, 9), (6.4, 10.5, 11)])
    ME.ei_pudotusta(o, maa, P)
    rev = J.Revontulet(o, teho=0)
    o.joka(rev.paivita)
    o.joka(lambda t, i: rev.saada(teho=1.5 * S_(t, tj + .8, tt + 1.0)))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi, (0, 0), a=2.0, rauha=.6)
    n = S_(o.t, tj + .6, tt + .6)[:, None]
    e.katso(e.P()["head"] + np.array([0, -.6, -4.0]) * (1 - n) + np.array([.3, 2.8, -4.0]) * n, .9)
    DE.nayttele(o, h, e, .4, kangas=False)
    HU.Huuru(o, h, vali=2.0, voima=1.6)
    kylmavalo(o, h, 260, 24)
    r = np.random.default_rng(4)
    m = 420
    x, y = r.uniform(-12, 12, m), r.uniform(-3, 16, m)
    ME.Pilvet(o, np.column_stack([o.t0 - 1 + r.uniform(0, .9, m) + np.where(r.random(m) < .5, tj - o.t0 + .8, 0) * 0, x, y, maa(x, y) + r.uniform(.2, 4, m), 0 * x, 0 * x, 0 * x, r.uniform(1.0, 2.0, m), r.uniform(1.8, 4.6, m)]), tiheys=.6, vokseli=.3, vajoaa=-r.uniform(.4, 2.2, m), tuuli=(-2, -1))
    ME.Kiteet(o, (0, 2, 3.2), (9, 9, 4), n=9000, koko=.0024, putoa=.12, tuuli=(-.3, 0), valke=lambda t: S_(t, tj + .8, tt) * (1 - .6 * S_(t, tt + 4, o.t1)), vari=(.72, .86, 1.0))

    def kam(t, i):
        a = S_(t, tj, tt + 3)
        return np.array([1.1, -6.6, 1.2 - .25 * a]), np.array([.2, 10, 2.0 + 3.4 * a]), 24
    tuisku(o, maa, kam, tuuli=(-3.0, -9.0, -.6), voima=lambda t: .9 * (1 - S_(t, tj, tt)), verho=1.0)
    o.kamera(kam, None, keinu=.5)


def huuto(o, h, e, t, su, voima=1.0):
    """Huuto täyttä kurkkua: pää taakse, rinta auki."""
    n = S_(o.t, t - .5, t) * (1 - S_(o.t, t + 1.7, t + 2.6))
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    ku = S_(o.t, t - 1.6, t - .5) * (1 - S_(o.t, t - .4, t))
    e.kaanna({"spine03": .5, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.6, "head": 1.8}, M.kierto_akselista(ax, (.30 * ku - .17 * n) * voima))
    return n


def paineaalto(o, t, p, maa, voima=1.0, n=420, tiheys=1.3):
    """Huudon tai iskun aalto: lumi lentää hänestä poispäin joka suuntaan."""
    r = np.random.default_rng(int(t * 7) % 1000)
    a, u = r.uniform(0, 6.28, n), r.uniform(.25, 1.0, n)
    x, y = p[0] + 1.1 * np.cos(a), p[1] + 1.1 * np.sin(a)
    return np.column_stack([t + r.uniform(0, .10, n), x, y, maa(x, y) + r.uniform(.05, .5, n), 17 * u * np.cos(a) * voima, 17 * u * np.sin(a) * voima, r.uniform(.5, 5, n) * voima, r.uniform(.35, .9, n) * voima, r.uniform(1.2, 2.8, n)])


def y10(o):
    """Ensimmäinen purkaus: hän huutaa myrskyä päin. Huippusävelellä lumi lentää hänestä poispäin."""
    t = T("purkaus_3_huippu")
    maa = _rinne(o, kuu=.34)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = .25
    e = ME.seisoo(o, h, maa, su, (0, 0), a=2.4, rauha=.4)
    n = huuto(o, h, e, t, su)
    e.katse(e.P()["head"] + (M.Ry(np.array(su)) @ np.array([0, .9, 3.0])), 1.0)
    DE.nayttele(o, h, e, lambda q: .4 + .6 * S_(q, t - 1.5, t - .3))
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": .3 + .7 * S_(q, t - 2.5, t), "huuto": float(np.interp(q, o.t, n)), "suru": .4 * S_(q, t + 1.8, o.t1)}, raapays=False)
    kylmavalo(o, h, 260, 44)
    k = o.sile(h.P["head"], 1.2)
    ME.Pilvet(o, paineaalto(o, t, (0, 0), maa, .8), tiheys=1.3, vokseli=.16, pyorre=.3)
    f = lambda q: .02 * math.exp(-max(q - t, 0) * 2.2) * math.sin((q - t) * 50) * (q >= t)

    def kam(q, i):
        a = S_(q, o.t0 - .5, t)
        b = S_(q, t, o.t1 + .5)
        return k[min(i, len(k) - 1)] + np.array([.8 - .35 * a, -3.0 + .95 * a - .7 * b, -.12 + f(q)]), k[min(i, len(k) - 1)] + np.array([.02, 0, -.10 + f(q)]), 42
    tuisku(o, maa, kam, tuuli=(-4.0, 9.0, -.6), n=60000, voima=lambda q: .3 + .7 * S_(q, o.t0, t) * (1 - .6 * S_(q, t + .5, o.t1)), verho=1.0)
    o.kamera(kam, 2.8, lambda q, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.9)


def y10b(o):
    """Toinen, terävämpi purkaus: kaukaa. Koko rinteen lumi lähtee liikkeelle hänen huudostaan."""
    t = T("purkaus_4_huippu")
    maa = _rinne(o, kuu=.5, usva=1 / 220.0, lahi=(-18, 18, -10, 22), nousu=.06)
    P = ME.kuuset(maa, alue=(-90, 90, 9, 150), tiheys=.012, siemen=5, vapaa=5)
    d = np.hypot(P[:, 0], P[:, 1])
    ME.Metsa(o, maa, P, np.where(d < 75, t + .05 + d / 55.0, np.inf), kamera=(0, -10), lahella=75, poly_n=5000, tiheys=1.3)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi - .2, (0, 0), a=3.0, rauha=.35)
    huuto(o, h, e, t, math.pi - .2, 1.2)
    P0 = e.P()
    n = S_(o.t, t - .5, t) * (1 - .8 * S_(o.t, t + 1.8, o.t1))
    for q, sg in (("L", 1), ("R", -1)):
        e.kasi(q, P0[f"upperarm01.{q}"] + np.array([-sg * .34, -.34, .06]), .9 * n, kyynar=np.array([-sg * .6, -.5, .5]))
    DE.nayttele(o, h, e, 1.0)
    kylmavalo(o, h, 420, 30)
    ME.Pilvet(o, paineaalto(o, t, (0, 0), maa, 1.4, 700), tiheys=1.2, vokseli=.22, pyorre=.5)
    f = lambda q: .05 * math.exp(-max(q - t, 0) * 2.5) * math.sin((q - t) * 48) * (q >= t)

    def kam(q, i):
        a, b = S_(q, o.t0 - .5, t), S_(q, t - .05, t + 1.6)
        return np.array([1.2 - .4 * a, -5.6 + .8 * a - 3.8 * b, .9 + 1.0 * b + f(q)]), np.array([.2, 8, 1.9 + .4 * b + f(q)]), 27
    tuisku(o, maa, kam, tuuli=(-3.0, -10.0, -.6), n=70000, voima=lambda q: .35 + .65 * S_(q, o.t0, t), verho=1.0)
    o.kamera(kam, None, keinu=.9)


def y11(o):
    """Viimeinen paisutus: juoksu juoksun perään, jokainen puuska kovempi. Kasvot. Lautasella kaikki on valkoista."""
    tl = T("lautanen_1")
    maa = _rinne(o, kuu=.4)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    het = [tahti(279 + j) for j in range(6)]
    e = ME.seisoo(o, h, maa, math.pi, (0, 0), a=3.0, rauha=.35)
    ax = np.tile(M.Ry(np.array(math.pi)) @ np.array([1.0, 0, 0]), (e.n, 1))
    isk = sum(np.exp(-np.clip(o.t - t, 0, None) / .6) * S_(o.t, t - .05, t + .25) * (.5 + .1 * j) for j, t in enumerate(het))
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .9, "neck02": .9, "neck03": .9, "head": .8}, M.kierto_akselista(ax, .12 + .16 * isk))
    e.katse(e.P()["head"] + np.array([0, .1, -5.0]), 1.0)
    DE.nayttele(o, h, e, 1.0)
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .6 + .4 * S_(t, o.t0, tl), "huuto": .5 * S_(t, tahti(282), tl)}, raapays=False)
    kylmavalo(o, h, 300, 60)
    wh = N.valo(o.s, (0, 9, 2.2), (0, 0, 1.4), 0, 6, (.86, .92, 1.0), "Valkoinen")
    o.joka(lambda t, i: (setattr(wh.data, "energy", 60 * S_(t, tahti(281), tl) + 9000 * S_(t, tl - .04, tl + .10)), setattr(o.s.view_settings, "exposure", o.valotus + 3.4 * S_(t, tl - .02, tl + .22))))
    k = o.sile(h.P["root"], 1.2)
    puuskat(o, maa, np.tile([[0.0, 0.0, 0.0]], (len(k), 1)), [(t, .6 + .12 * j) for j, t in enumerate(het)], tiheys=1.0)

    def kam(t, i):
        a = S_(t, o.t0 - .3, tl)
        an = -.75 + 1.1 * a
        return np.array([2.9 * math.sin(an), 2.9 * math.cos(an), 1.35]), np.array([0, 0, 1.38]), 34 + 8 * a
    tuisku(o, maa, kam, tuuli=(-3.0, -12.0, -.6), n=80000, voima=lambda t: .5 + .5 * SA.portaat(t, het, .3), verho=1.2)
    o.kamera(kam, None, keinu=1.8)


def y12(o):
    """Neljä laskevaa mollisointua: neljä puuskaa painaa hänet alas, ja joka soinnulla kuva tummenee portaan."""
    het = [T(f"ketju_{j}") for j in range(1, 5)]
    maa = _rinne(o, kuu=.6, usva=1 / 200.0)
    P = ME.kuuset(maa, alue=(-60, 60, 8, 120), tiheys=.012, siemen=5, vapaa=4)
    ME.ei_pudotusta(o, maa, P, paljaana=True)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, .35, (0, 0), a=3.0, nop=.25, rauha=.5)
    ta = sum(S_(o.t, t - .04, t + .55) * (1 - .25 * S_(o.t, t + .9, t + 2.4)) for t in het)                 # joka soinnulla syvemmälle, välissä hän yrittää nousta
    ax = np.tile(M.Ry(np.array(.35)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine05": .35, "spine04": .5, "spine03": .7, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.15, "neck02": 1.25, "neck03": 1.3, "head": 1.4}, M.kierto_akselista(ax, .19 * ta))
    kyykky(e, .115 * ta)
    DE.nayttele(o, h, e, .7)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .5 + .5 * S_(t, het[1], het[3]), "viha": .6 * (1 - S_(t, het[1], het[2]))})
    kylmavalo(o, h, 340, 40)
    puuskat(o, maa, np.tile([[0.0, -2.0, 0.0]], (len(o.t), 1)), [(t + .1, 1.35) for t in het], n=230, tiheys=1.2)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus + 3.0 * math.exp(-max(t - o.t0, 0) / .35) - .55 * sum(S_(t, q - .02, q + .20) for q in het[1:]) - 2.2 * S_(t, o.t1 - .9, o.t1)))
    f = lambda q: sum(.04 * math.exp(-max(q - t, 0) * 4) * math.sin((q - t) * 44) * (q >= t) for t in het)

    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1)
        return np.array([1.5 - .8 * a, -5.4 + .5 * a, .85 - .2 * a + f(q)]), np.array([0, 0, 1.35 - .35 * a + f(q)]), 31
    tuisku(o, maa, kam, tuuli=(-3.0, -10.0, -.9), n=70000, voima=lambda t: .3 + .7 * max([math.exp(-max(t - q, 0) / 1.3) for q in het if t >= q - .05] or [0]), verho=1.15)
    o.kamera(kam, None, keinu=.8)


def kyykky(e, alas):
    """Lantio laskee, jalat pysyvät maassa: polvet taipuvat."""
    P = e.P()
    jalat = {q: P[f"foot.{q}"].copy() for q in "LR"}
    alas = np.broadcast_to(np.asarray(alas, float), (e.n,))
    e.L[:, 1] -= alas
    for q in "LR":
        ete = e.G["spine05"] @ np.array([0, 0, 1.0])
        e._kaksi(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", [f"upperleg01.{q}", f"upperleg02.{q}"], [f"lowerleg01.{q}", f"lowerleg02.{q}"], [], jalat[q], np.ones(e.n), ete)


# ---------- aurinko ----------

def paiva(o, **k):
    """E-duuri: kaamos loppuu. Kulta ja valkoinen, haloilmiö auringon ympärillä."""
    ME.USVA = ((.50, .42, .36), 1 / 700.0)
    return ME.valaistus(o, taivasnimi="aamu", **{**dict(korkeus=13, aurinko=13.0, vari=(1.0, .70, .42), koitto=((1.0, .56, .26), 2.6), teho=3.6, valotus=.75, tahdet=0), **k})


def halo(o, kam, voima):
    """22 asteen halo ja sivuauringot: kehä kameran suunnassa, aina auringon ympärillä."""
    m, s, ul = uusi("Halo")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    r = s.v("LENGTH", P)
    keh = s.m("EXPONENT", s.m("MULTIPLY", s.m("POWER", s.m("DIVIDE", s.m("SUBTRACT", r, 1.0), .030), 2), -1))
    ulk = s.m("MULTIPLY", s.m("GREATER_THAN", r, 1.0), s.m("EXPONENT", s.m("MULTIPLY", s.m("SUBTRACT", r, 1.0), -9)))
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    sivu = s.m("EXPONENT", s.m("MULTIPLY", s.m("ADD", s.m("POWER", s.m("DIVIDE", s.m("SUBTRACT", s.m("ABSOLUTE", k.outputs[0]), 1.03), .09), 2), s.m("POWER", s.m("DIVIDE", k.outputs[1], .055), 2)), -1))
    kes = s.m("EXPONENT", s.m("MULTIPLY", s.m("POWER", s.m("DIVIDE", r, .16), 2), -1))
    e = s.m("ADD", s.m("ADD", s.m("MULTIPLY", keh, .20), s.m("MULTIPLY", ulk, .10)), s.m("ADD", s.m("MULTIPLY", sivu, 1.3), s.m("MULTIPLY", kes, 9.0)))
    v = s.vari(s.ala(r, .95, 1.06), (1.0, .60, .32), (.95, .95, 1.0))
    s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": v, "Strength": s.m("MULTIPLY", e, s.arvo("teho", 0))})}).outputs[0], ul.inputs[0])
    ob = Q.verkko("halo", [(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [(0, 1, 2, 3)], m)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    kor = math.radians(8.0)
    su = np.array([-math.sin(HALO_SUUNTA) * math.cos(kor), math.cos(HALO_SUUNTA) * math.cos(kor), math.sin(kor)])
    D_ = 5200.0

    def paiv(t, i):
        c = np.asarray(kam(t, i)[0], float)
        ob.location = tuple(c + su * D_)
        N.kohti(ob, tuple(c))
        ob.rotation_euler.rotate_axis("X", math.pi)
        ob.scale = (D_ * math.tan(math.radians(22)),) * 3
        DE._saada(m, "teho", voima(t))
    o.joka(paiv)


HALO_SUUNTA = math.radians(-14)


def y13(o):
    """E-DUURI: aurinko. Koko värimaailma vaihtuu yhdessä ruudussa. Tuhannet lumiset puut hänen allaan, haloilmiö taivaalla."""
    t = T("E_duuri")
    ME.USVA = ((.50, .42, .36), 1 / 1100.0)
    maa, P = ME._laki(o, taivasnimi="aamu", kulma=HALO_SUUNTA, alue=(-420, 420, 26, 900), lisat=[(-13.5, 12, 11), (12.5, 10, 12), (-9.5, 19, 9), (16, 17, 11)], korkeus=12, aurinko=13.0, vari=(1.0, .70, .42), koitto=((1.0, .56, .26), 2.6), teho=3.6, valotus=.75, tahdet=0)
    ME.ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi, (0, 0), a=3.0, nop=.5, rauha=.6)
    n = S_(o.t, t + .15, t + 2.6)
    kyykky(e, .34 * (1 - n))
    ax = np.tile(M.Ry(np.array(math.pi)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine04": .4, "spine03": .6, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.1, "neck02": 1.2, "neck03": 1.3, "head": 1.4}, M.kierto_akselista(ax, .62 * (1 - n) - .06 * n))
    DE.nayttele(o, h, e, .3)
    HU.Huuru(o, h, vali=2.2, voima=1.6)
    ME.valaise(o, h, 700, 60)

    def kam(q, i):
        a = S_(q, t - .3, o.t1 + .3)
        return np.array([1.2 - .9 * a, -4.6 - 2.6 * a, 1.0 + 2.2 * a]), np.array([.4, 60, 6.5 - 2.6 * a]), 25
    halo(o, kam, lambda q: 1.0)
    ME.Kiteet(o, (0, 5, 3.4), (10, 12, 4.4), n=6000, koko=.0024, putoa=.10, tuuli=(-.1, 0))
    o.joka(lambda q, i: setattr(o.s.view_settings, "exposure", o.valotus + 2.4 * math.exp(-max(q - t, 0) / .5)))
    o.kamera(kam, None, keinu=.3)


def pizzit(o):
    """Jousten näppäykset analysaattorilta: jokaisella yksi kide syttyy."""
    import levytys
    d = levytys.data("tapahtumat")
    return [q["t"] for q in d["aksentit"] if o.t0 - .5 <= q["t"] < o.t1 and q["voima01"] > .30]


class Syttyvat:
    """Joka näppäyksellä yksi kide syttyy eri paikassa ja hiipuu."""
    def __init__(self, o, hetket, keski, ala, siemen=3, kesto=1.5, koko=.010):
        import pinta as PP
        r = np.random.default_rng(siemen)
        n = len(hetket)
        self.t, self.k, self.kesto, self.koko = np.asarray(hetket), np.asarray(keski, float), kesto, koko
        self.p = r.uniform(-1, 1, (n, 3)) * np.asarray(ala, float) + self.k
        m, s, ul = uusi("Syttyva")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .82, .52), "Strength": 60}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new("syttyvat")
        me.vertices.add(max(n, 1))
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("syttyvat", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        self.ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        if not len(self.t):
            return
        a = t - self.t
        q = self.p - np.array([0, 0, .10]) * np.maximum(a, 0)[:, None]
        k = self.koko * (a >= -.01) * np.exp(-np.maximum(a, 0) / (self.kesto * .4))
        self.ob.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.ob.data.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()


def _aamumetsa(o, kiellot, linjat, lisat=(), siemen=4, **k):
    maa = ME.Maa(ME.SUORA, [(0, 0, 4.4)])
    paiva(o, **k)
    ME.maa_verkot(maa, -12, 12, -10, 18)
    ME.ei_pudotusta(o, maa, ME.kuuset(maa, alue=(-70, 70, -30, 130), siemen=siemen, kiellot=kiellot, linjat=linjat, lisat=lisat))
    return maa


def y14(o):
    """Näppäykset: ilma on täynnä jääkiteitä. Joka näppäyksellä yksi syttyy hänen ympärillään, ja hän seuraa niitä katseellaan."""
    maa = _aamumetsa(o, [(0, -2.2, 3.0)], [((0, -2.2), (0, 0), 1.6)], korkeus=15)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = .2
    e = ME.seisoo(o, h, maa, su, (0, 0), a=1.2, rauha=.9)
    pz = pizzit(o)
    R = M.Ry(np.array(su))
    r = np.random.default_rng(2)
    ka = np.zeros((e.n, 3)) + R @ np.array([.4, .5, 2.5])
    for t in pz[2::5]:
        ka += (R @ np.array([r.uniform(-1.3, 1.3), r.uniform(-.2, 1.0), 2.5]) - ka[-1]) * S_(o.t, t + .1, t + .8)[:, None]
    ka = e.P()["head"] + ka
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .2)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .5 * (1 - S_(t, o.t0, o.t0 + 3)), "hellyys": .7 * S_(t, o.t0 + 1.5, o.t0 + 4), "ilo": .25 * S_(t, T("pizzicatot_yksin"), T("pizzicatot_yksin") + 3)})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.7, 1.9, .9]), tuple(c), 130, .9, (1.0, .70, .42)), N.valo(o.s, tuple(c + [-1.4, -1.8, .7]), tuple(c), 34, 1.8, (.70, .82, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    Syttyvat(o, pz, c + [0, .5, .15], (1.35, 1.2, .62))
    ME.Kiteet(o, c + [0, 1.4, .3], (3.2, 4.0, 2.2), n=2600, koko=.0017, putoa=.10, tuuli=(.03, 0))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.30 - .30 * S_(t, o.t0, o.t1), -2.35 + .45 * S_(t, o.t0, o.t1), -.02]), k[min(i, len(k) - 1)] + np.array([0, 0, .03]), 46), 2.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, -.09, .04]), keinu=.2)


def y15(o):
    """Teema duurissa, ainoan kerran: poro tulee takaisin. Hän ei liiku."""
    maa = _aamumetsa(o, [(-1.6, -5.6, 3.0)], [((-1.6, -5.6), (1.0, 6), 2.6)], [(-4.9, 5.6, 12), (5.8, 7.4, 12.5)], korkeus=13)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi - .55, (-.6, 0), a=1.6, nop=.25, rauha=.9)
    n = len(o.t)
    het = [q for q in TU.puolet(1) if o.t0 - 2 < q < o.t1 + 2]
    to = kavelija(o, maa, [(3.4, 11.5), (2.6, 7.2), (1.15, 2.55)], het, o.t1 - 1.6)
    ka = np.column_stack([to.p[0]["X"][:, 0], np.full(n, 1.2), -to.p[0]["X"][:, 1]])
    e.katso(np.vstack([ka, ka[-1:]])[:e.n], .8)
    DE.nayttele(o, h, e, .15)
    HU.Huuru(o, h, vali=2.6, voima=1.2)
    ME.valaise(o, h, 560, 50)
    TU.tokan_valo(o, to, (-4, -5, 4), (1.5, 4, .8), 420)
    Syttyvat(o, pizzit(o), (0, 2, 2.0), (3.2, 3.5, 1.4), koko=.014)
    ME.Kiteet(o, (0, 2, 2), (5, 6, 2.6), n=2600, putoa=.10, tuuli=(.03, 0))
    o.kamera(lambda t, i: (np.array([-1.7 + .3 * S_(t, o.t0, o.t1), -4.9 + .5 * S_(t, o.t0, o.t1), 1.45]), np.array([.35, 3, 1.35]), 33), 5.6, lambda t, i: np.array([.4, 2.0, 1.1]), keinu=.25)


def kavelija(o, maa, reitti, het, perille, karvaa=60000, kamera=(-1, -4), a0=None, paa=None):
    """Yksi poro kävelee reittiä pitkin ja pysähtyy hetkeen perille. paa=0: se on isosarvinen pääporo."""
    ra = np.asarray(reitti, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ra, axis=0).T))])
    u = np.clip((o.t - o.t0 + .8) / (perille - o.t0 + .8), 0, 1)
    s = L[-1] * (1 - (1 - u) ** 1.25)
    x, y = np.interp(s, L, ra[:, 0]), np.interp(s, L, ra[:, 1])
    x, y = M.gauss(x, 14), M.gauss(y, 14)
    to = TU.Tokka(o, maa, [(x[0], y[0], 0, 268, 1.02)], laukka=(1.0, het), kamera=kamera, turkki=1, karvaa=karvaa, paa=paa)
    zl = np.load(J.D / "porot" / "poro_liike.npz")["kavely"][:56]
    z = np.load(J.D / "porot" / "poro.npz")
    to.La = zl[np.round(np.linspace(0, 55, 24)).astype(int)] / TU.MITTA - np.array([z["V"][..., 0].mean(), z["V"][..., 1].mean(), 0]) / TU.MITTA
    q = to.p[0]
    d = np.gradient(np.column_stack([x, y]), axis=0)
    an = np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))
    v = np.hypot(*d.T) * N.FPS
    an = np.where(v > .05, an, an[np.flatnonzero(v > .05)[-1]] if (v > .05).any() else 0)
    q["X"], q["A"], q["v"] = np.column_stack([x, y]), M.gauss(an, 10), v
    q["w"] = S_(v, .06, .5)
    import paaporo
    q["ph"] = np.r_[0, np.cumsum(np.hypot(*np.diff(np.column_stack([x, y]), axis=0).T))] / (1.15 if paa is None else paaporo.KAVELY * q["s"])                                # askel tulee matkasta: kaviot eivät liu'u
    o.joka(to.paivita)
    return to


def y16(o):
    """Puupuhaltimet yksin: poro katsoo häntä ja kävelee pois. Hän antaa sen mennä. Kaksi painoa, kaksi katsetta."""
    maa = _aamumetsa(o, [(1.9, 5.4, 3.0)], [((1.9, 5.4), (-.6, 0), 2.4)], [(-4.2, -5.5, 12), (3.2, -7.5, 12.5)], korkeus=15)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi - .5, (-.6, 0), a=1.6, nop=.25, rauha=.9)
    p1, p2 = T("puupuhaltimet_painot"), tahti(323.5)
    het = [q for q in TU.puolet(1) if o.t0 - 2 < q < o.t1 + 2]
    to = kavelija(o, maa, [(1.15, 2.55), (1.9, 1.2), (3.6, -1.2), (4.6, -6)], het, o.t1 + 1.5, kamera=(1.9, 5))
    X = to.p[0]["X"]
    ka = np.column_stack([X[:, 0], np.full(len(X), 1.15), -X[:, 1]])
    ka = np.vstack([ka, ka[-1:]])[:e.n]
    alas = e.P()["head"] + (M.Ry(np.array(math.pi - .5)) @ np.array([.2, -1.6, 1.8]))
    w = (S_(o.t, p1, p1 + .5) * (1 - S_(o.t, p2, p2 + .5)))[:, None]
    ka = ka * (1 - w) + alas * w
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .15)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8 * (1 - S_(t, p1, o.t1)), "suru": .3 + .5 * S_(t, p1, o.t1)})
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    a = DE.seuraa(o, h, (2.2, 3.2, 2.0), (0, 0, 1.4), 90, 1.2, (1.0, .72, .46), "Kasvovalo")
    b = DE.seuraa(o, h, (-2.6, -2.6, 2.8), (0, 0, 1.2), 160, 1.6, (.70, .82, 1.0), "Reuna")
    AL.vain(o, (a, b), h.osat)
    TU.tokan_valo(o, to, (4, 6, 4), (2, 0, .8), 420)
    ME.Kiteet(o, (0, 0, 2), (5, 6, 2.6), n=1800, putoa=.10, tuuli=(.03, 0))
    o.kamera(lambda t, i: (np.array([.75 - .35 * S_(t, o.t0, o.t1), 3.3 - .5 * S_(t, o.t0, o.t1), 1.48]), np.array([-.05, 0, 1.38]), 36), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


LISTA = [("s03", T("muisto_huilu"), SA.s03), ("y01", T("K_kaanon"), y01), ("y01b", T("K_tihenee"), y01b), ("y02", T("askellus"), y02), ("y03", T("hakkaus"), y03), ("y04", T("askellus_2"), y04), ("y04b", T("hakkaus_2"), y04b),
         ("y05", T("fis_urkupiste"), y05), ("y05b", T("kaanon_fis_2"), y05b), ("y05c", T("kaanon_fis_3"), y05c), ("y06", T("kaanon_huippu"), y06), ("y06b", T("fis_leimahdus"), y06b), ("y07", T("nousu_fis"), y07),
         ("y08", T("c_kudos"), y08), ("y08b", T("c_matala"), y08b), ("y08c", T("as_molli"), y08c), ("y09", T("O_urkupiste"), y09), ("y09b", T("O_juoksu"), y09b), ("y10", T("purkaus_3"), y10), ("y10b", T("purkaus_4"), y10b),
         ("y11", T("loppupaisutus"), y11), ("y12", T("ketju_1"), y12), ("y13", T("E_duuri"), y13), ("y14", T("pizzicatot"), y14), ("y15", T("S_teema"), y15), ("y16", T("puupuhaltimet_yksin"), y16)]
LOPPU = T("vaara_alku")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
