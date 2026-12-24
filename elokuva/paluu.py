"""Aalto 4, 7:07-10:54: väärä alku kartalla, paluu samalle tielle yöllä myrskyssä, railojen korjaaminen kolmella kaarella, läpimurto joka repii kaiken auki, ja syke."""
import math

import bpy
import numpy as np

import alku as AL
import demo as DE
import hahmo as H
import huuru as HU
import jarvi as J
import liike as M
import metsa as ME
import nayttamo as N
import paikat as Q
import ranta as RA
import saumat as SA
import tuisku as Y
import tunturi as TU
from otos import KUTSUT, SYKE, T, tahti

S_ = M.pehmea
PUNA, KULTA_, SINI = (1.0, .17, .025), (1.0, .50, .14), (.30, .78, 1.0)


class Ranta:
    """Rannan korkeus samassa muodossa kuin muutkin maat (tuisku lukee tätä)."""
    z0 = 0.0

    def __call__(self, x, y):
        return np.maximum(RA.korkeus(x, y)[0], 0.0)

    _z = __call__


class Jaakentta:
    z0 = 0.0

    def __call__(self, x, y):
        return np.zeros(np.broadcast(np.asarray(x, float), np.asarray(y, float)).shape)

    _z = __call__


def yojarvi(o, myrsky=1.0, kajo=.30, valotus=.75, kuu=.35, rev=None, metsa=True):
    """Sama järvi yöllä. myrsky 1 = ei horisonttia, 0 = kirkas yö ja revontulet."""
    ME.NYKY, o.valotus, ME.PILVEN_VALO, ME.PILVEN_VARI = o, valotus, .034, (.26, .38, .74)
    w = J.taivas(koitto=((.55, .30, .28), kajo * (1 - .8 * myrsky)), yo=(.012, .020, .050), teho=1.1, tahdet=1.6 * (1 - myrsky))
    if metsa:
        J.maasto(o)
    s = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, (.55, .70, 1.0), "Kajo")
    s.data.type, s.data.angle, s.data.energy = "SUN", math.radians(3), kuu
    s.rotation_euler = (math.radians(-58), 0, math.radians(-30))
    r = None
    if rev is not None:
        r = J.Revontulet(o, teho=0)
        o.joka(r.paivita)
        o.joka(lambda t, i: r.saada(teho=rev(t)))
    return w, r


def railosto(o, iskut, vari, hehku, x0=-60, x1=420, y0=-14, y1=420, siemen=9, nopeus=600, nimi="railosto", leveys=.17):
    """iskut: [(x, y, hetki, säteitä, pituus, suunta, hajonta)]. hehku(t) = valon voima. Jokainen railosto on oma ryhmänsä, joten ne voi rauhoittaa yksi kerrallaan."""
    hk = Q.Halkeamat(x0, x1, y0, y1, o.t0 - 30, o.t1 + 1, .12, siemen, kuvana=False)
    for x, y, t, n, L, su, ha in iskut:
        hk.isku(x, y, t, n, L, leveys, nopeus, haaroja=.16, askel=22 if L > 40 else 9, suunta=su, hajonta=ha)
    m = J.railot(hk, vari, nimi=nimi)
    o.joka(lambda t, i: (DE._saada(m, "aika", t), DE._saada(m, "hehkuteho", max(0.0, float(hehku(t))))))
    return m


# ---------- sauma: väärä alku ----------

def s04(o):
    """Väärä alku: teema alkaa väärältä säveleltä, eikä hän tiedä, kummassa paikassa on. Katse keinuu saman kartan yllä tunturin ja Kolin välillä kahden sävelen tahdissa, piste sahaa tiellä niiden välissä, ja paisutus syöksee molemmat Kolin järvelle."""
    o.valotus = .1
    SA.musta(o)
    k = SA.Kartta(o)
    DE._saada(k.m, "kantama", 9000)
    tk, tp = T("vaara_alku_keinuu"), T("vaara_alku_paisuu")
    het = [tahti(q / 2) for q in range(652, 669)]
    ph = M.pchip(het, np.arange(len(het), dtype=float), np.clip(o.t, het[0], het[-1]))
    ke = np.cos(np.pi * (ph - np.interp(tk, het, np.arange(len(het))))) * S_(o.t, tk - .7, tk + .3)       # +1 = tunturi, -1 = Koli: yksi puolinuotti kummallekin
    u = np.clip((o.t - tp) / (o.t1 + .1 - tp), 0, 1)[:, None] ** 2.2
    sy = S_(o.t, tp - .2, tp + 2.6)
    ke = ke * (1 - S_(o.t, tp + .2, tp + 2.0))

    def valo(t, i):
        DE._saada(k.m, "teho", 1.4 + 1.0 * S_(t, tk, tp) + 1.6 * S_(t, tp, o.t1) ** 1.6)
        DE._saada(k.m, "pohjoinen", (1 + .8 * ke[i]) * (1 - .6 * sy[i]))
        DE._saada(k.m, "etela", 1 - .8 * ke[i] + .8 * sy[i])
    o.joka(valo)
    a, b = SA.tien_kohta(33.8), 2.0 * (len(SA.tie()) - 1)
    keski = .55 * b
    matka = b + (keski - b) * S_(o.t, o.t0, tk) + 700 * ke * S_(o.t, tk, tk + .4)
    matka = matka + (a - matka) * S_(o.t, tp, o.t1 - .9)
    SA.Reitti(o, lambda t: float(np.interp(t, o.t, matka)), valmis=True)
    G = SA.paikka(a)
    C0, C1 = np.array([5000.0, -4900.0, 2100.0]), G + [32, -32, 16]
    et = np.exp(np.log(np.linalg.norm(C0 - C1)) * (1 - u) + math.log(60) * u) - 60 * u              # matka kohteeseen lyhenee suhteessa itseensä: syöksy tuntuu tasaiselta
    C = C1 + (C0 - C1) / np.linalg.norm(C0 - C1) * et
    K = np.column_stack([5000 + 1050 * ke, 1500 + 0 * ke, 100 + 0 * ke]) * (1 - sy[:, None]) + (G + [-14, 14, 4]) * sy[:, None]
    C = C + np.column_stack([260 * ke, 0 * ke, 0 * ke])
    SA.lento(o, C, K, 22 + 5 * sy, np.clip(et[:, 0] * .15, 8, 400))


# ---------- sama tie ----------

def _tiella(o, x_alku, x0, x1, iskut, raja=9.0, tarkkuus=1, voima=lambda t: .8, teho=1.0, puna=1.6, vanhat=(), tuuli=(-9.0, 4.5, -.7), n=70000, tark=.10, valaistus=1.0, kuu=.4, railoalue=(-60, 480), **k):
    """Sama tie ja sama järvi kuin alussa, nyt yöllä myrskyssä; railot ovat punaisia."""
    yojarvi(o, 1.0, kuu=kuu)
    RA_usva = J.usvalla
    AL.rannan(o, x0, x1, tark=tark, raja=raja)
    h, e, p, v = AL.pyoraile(o, x_alku, iskut, tarkkuus=tarkkuus, **k)
    Y.lyhty(o, h, p, teho)
    AL.valaise(o, h, p, teho=.55 * valaistus)
    X = e.X @ N.C.T
    ox = lambda t: float(np.interp(t, o.t, X[:, 0]))
    J.jaa(J.m_jaa(None, None, .46))
    railosto(o, [(ox(t) + 7, -5.5, t, 1, 150, math.pi / 2, .42) for t in iskut if o.t0 - 2 < t < o.t1 + .5] + list(vanhat), PUNA, lambda t: puna, x0=railoalue[0], x1=railoalue[1])
    return h, e, p, v, X


def _myrsky(o, kam, voima, tuuli=(-9.0, 4.5, -.7), n=70000):
    TU.Tuisku(o, Ranta(), kam, tuuli=tuuli, n=n, voima=voima, valo=.10)


def p01(o):
    """KERTAUS: sama kuva kuin teeman ensimmäisellä lauseella, sama tie, sama kamera. Nyt yö ja myrsky, ja railot ovat punaisia."""
    b = AL._iskut(o)
    h, e, p, v, X = _tiella(o, 33.8, 20, 74, b, kumara=.75, seisoo=.6, ilme=lambda t: {"vakava": .7, "viha": .3})
    k = AL._kehys(o, e, .8)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [1.9 - 3.0 * a, -4.9 - .7 * a, 1.55 + .45 * a]), k(i, [.75 - .6 * a, 2.0, .98 - .05 * a]), 28
    kam = AL._irti(o, kam)
    _myrsky(o, kam, .9)
    o.kamera(kam, None, keinu=1.4)


def p01b(o):
    """Sama lähikuva kuin alussa. Silloin suru väistyi, nyt se ei väisty."""
    b = AL._iskut(o)
    x0 = AL._jatkuu(o, 33.8) if False else 33.8 + 5.0 * (o.t0 - T("T_kertaus"))
    h, e, p, v, X = _tiella(o, x0, x0 - 16, x0 + 36, b, raja=4.6, tarkkuus=2, kumara=.7, seisoo=.6, ilme=lambda t: {"vakava": .8, "suru": .55, "viha": .3 * S_(t, o.t0, o.t1)})
    ed = DE.seuraa(o, h, (3.6, -.6, 2.4), (0, 0, 1.4), 60, 1.6, (.60, .76, 1.0))
    AL.vain(o, (ed,), [*h.osat, *p.osat])
    DE._ei_heijastu(o)
    k = AL._kehys(o, e, .7)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [3.3 - .5 * a, -1.25 + .55 * a, 1.42 + .08 * a]), k(i, [0, .12, 1.34 + .10 * a]), 40
    kam = AL._irti(o, kam)
    _myrsky(o, kam, .8)
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.1, 0, .04]), keinu=1.4)


def p02(o):
    """Syöksy: sama alamäki, ilman hymyä. Hän ajaa jotain vastaan."""
    vau = lambda t: 5.5 + 4.6 * S_(t, o.t0, o.t0 + 2.4) - 2.5 * S_(t, o.t0 + 4.0, o.t1)
    b = AL._iskut(o)
    h, e, p, v, X = _tiella(o, 168, 152, 246, b, kumara=1.0, nopeus=vau, tark=.12, ilme=lambda t: {"viha": .6, "vakava": .6}, railoalue=(100, 480))
    k = AL._kehys(o, e, .5)

    def kam(t, i):
        a = S_(t, o.t0 - .2, o.t1)
        return k(i, [-3.9 + 6.9 * a, -2.1 - .5 * a, .55 + .5 * a]), k(i, [1.3 - 1.0 * a, .75, 1.0]), 27
    kam = AL._irti(o, kam)
    _myrsky(o, kam, .9)
    o.kamera(kam, None, keinu=1.8)


def p02b(o):
    """Basso askeltaa: hän polkee seisaaltaan metsän reunassa, rungot pyyhkivät ohi iskuilla."""
    b = AL._iskut(o)
    h, e, p, v, X = _tiella(o, 262, 246, 336, b, raja=6.4, kumara=.9, seisoo=.95, tark=.12, ilme=lambda t: {"viha": .7, "vakava": .5}, railoalue=(200, 520))
    k = AL._kehys(o, e, .9)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [2.6 - 4.6 * a, -8.4 + .5 * a, 1.55 + .35 * a]), k(i, [.7 - 1.0 * a, 2.0, 1.10]), 46
    ta = [x for m_ in range(345, 356) for x in [tahti(m_)] if o.t0 + .3 < x < o.t1 - .1]
    kam = AL._irti(o, kam, e=e, rungot=ta)
    _myrsky(o, kam, lambda t: 1.0 - .6 * S_(t, T("T_vetaytyy") - .2, T("T_vetaytyy") + .5) + .5 * S_(t, T("T_vetaytyy") + 2, o.t1))
    o.kamera(kam, None, keinu=1.2)


def p03(o):
    """Paisutus: viimeinen nousu harjun laelle, kasvot vastatuulessa."""
    b = AL._iskut(o)
    h, e, p, v, X = _tiella(o, 352, 338, 392, b, raja=5.5, tarkkuus=2, kumara=.95, seisoo=.95, ilme=lambda t: {"viha": .8 * S_(t, o.t0 - 1, o.t1), "vakava": .5}, railoalue=(300, 600))
    k = AL._kehys(o, e, .7)

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .2)
        return k(i, [3.0 - .8 * a, -.9 + .5 * a, 1.10 + .15 * a]), k(i, [0, .05, 1.28 + .08 * a]), 38
    kam = AL._irti(o, kam)
    _myrsky(o, kam, 1.0)
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.8)


VANHAT = lambda t: [(60 + 26 * i, -5.5 + (i % 2) * 2, t, 1, 330, math.pi / 2, .50) for i in range(16)] + [(150 + 40 * i, 60 + 35 * (i % 3), t, 5, 140, None, math.pi) for i in range(6)]


def p03b(o):
    """LAUTANEN: harjun laki. Nyt hän katsoo järvelle, ja jokainen railo, jonka hän jätti, syttyy yhtä aikaa."""
    t = T("lautanen_3")
    yojarvi(o, .25, kuu=.5, kajo=.6)
    AL.rannan(o, 392, 430, tark=.11, raja=9)
    x = 408.0
    ty, tz = float(RA.tie_y(x)), float(RA.korkeus(x, RA.tie_y(x) + 1.2)[0])
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = M.Esitys(h.luut, "77_02", [(o.t0, 2.0), (o.t1, 4.6)], o.t, suunta=math.pi + .2, paikka=(x, -(ty + 1.2)), rauha=.4)
    e.L[:, 1] += tz
    DE.nayttele(o, h, e, .7)
    HU.Huuru(o, h, vali=1.3, voima=1.8)
    J.jaa(J.m_jaa(None, None, .46))
    railosto(o, VANHAT(o.t0 - 6), PUNA, lambda q: .5 + 5.5 * S_(q, t - .02, t + .06) * (.45 + .55 * math.exp(-max(q - t, 0) / 1.6)), x0=0, x1=640, y1=900, leveys=.26)
    a = DE.seuraa(o, h, (2.4, -3.2, 3.0), (0, 0, 1.1), 90, 2.0, (.50, .66, 1.0))
    b = DE.seuraa(o, h, (.2, 4.6, .4), (0, 0, 1.2), 0, 2.0, (1.0, .22, .06), "Railojen hehku")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda q, i: setattr(b.data, "energy", 260 * S_(q, t - .02, t + .10) * (.4 + .6 * math.exp(-max(q - t, 0) / 1.6))))
    c = h.P["root"].mean(0)

    def kam(q, i):
        u = S_(q, t - .2, o.t1 + .4)
        return np.array([c[0] + .9 - .3 * u, c[1] - 4.4 - 1.4 * u, c[2] + .7 + 1.5 * u]), np.array([c[0] - .4, c[1] + 40, c[2] - 3.2 - .8 * u]), 26
    kam = AL._irti(o, kam)
    _myrsky(o, kam, lambda q: 1.0 - .75 * S_(q, t - .1, t + .8), n=60000)
    o.kamera(kam, None, keinu=.8)


def p04(o):
    """Laajennus: kamera lentää järvelle. Hänen jälkensä kulkevat Kolille asti, ja valo laskee niistä pois."""
    tl = T("laajennus_laskee")
    yojarvi(o, .10, kuu=.5, kajo=.9, rev=lambda t: .35 * S_(t, o.t0, o.t0 + 4))
    J.jaa(J.m_jaa(None, None, .46))
    r = np.random.default_rng(5)
    isk = [(r.uniform(-420, 420), 60 + 105 * i, o.t0 - 8, 4, 300, math.pi / 2, 1.1) for i in range(15)]
    railosto(o, isk, PUNA, lambda t: 3.4 * (1 - .88 * S_(t, tl, o.t1)), x0=-900, x1=900, y0=-100, y1=2100, leveys=.62)

    def kam(t, i):
        a = S_(t, o.t0 - 2.5, o.t1 + 1.5)
        return np.array([60 - 60 * a, -120 + 900 * a, 34 + 150 * a]), np.array([10, 900 + 1000 * a, -20 + 60 * a]), 25
    o.kamera(kam, None, keinu=.4)


# ---------- jäällä ----------

def jaalla(o, myrsky=0.0, rev=None, lumi=.40, kajo=.9, valotus=.65, kuu=.5):
    yojarvi(o, myrsky, kajo=kajo, rev=rev, valotus=valotus, kuu=kuu)
    m = J.m_jaa(None, None, lumi)
    J.jaa(m)
    return m


def yovalot(o, h, takaa=170, edesta=26, muut=()):
    a = DE.seuraa(o, h, (2.8, 4.4, 3.2), (0, 0, 1.0), takaa, 1.8, (.46, .72, 1.0), "Reuna")
    b = DE.seuraa(o, h, (-2.8, -4.0, 2.8), (0, 0, 1.1), edesta * 3, 2.4, (.42, .58, 1.0), "Tayte")
    AL.vain(o, (a, b), [*h.osat, *muut])
    DE._ei_heijastu(o)


def p05(o):
    """Huilu: tuuli tyyntyy, suuria hiutaleita. Hän kävelee jäälle railojen väliin."""
    jaalla(o, .15, rev=lambda t: .30)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = DE.varovainen(h, o, (0, -3)) if False else TU.kay(o, h, Jaakentta(), TU.puolet(1), math.pi, (0, -2.0), kumara=.16)
    DE.nayttele(o, h, e, .3)
    HU.Huuru(o, h, vali=2.4, voima=1.4)
    yovalot(o, h)
    railosto(o, [(-9, -4, o.t0 - 9, 1, 90, 1.2, .3), (7, -6, o.t0 - 9, 1, 120, 1.9, .3), (-22, 14, o.t0 - 9, 4, 70, None, math.pi), (26, 22, o.t0 - 9, 4, 80, None, math.pi), (2, 34, o.t0 - 9, 5, 90, None, math.pi)], PUNA, lambda t: 1.0, x0=-140, x1=140, y0=-40, y1=260, leveys=.10)
    ME.Kiteet(o, (0, 2, 3), (7, 9, 3.4), n=900, koko=.0085, putoa=.55, tuuli=(.10, 0), varina=.15)
    o.kamera(lambda t, i: (np.array([1.0, -8.6 + 1.2 * S_(t, o.t0 - 1, o.t1 + 1), 1.9]), np.array([0, 22, 1.4]), 27), None, keinu=.3)


KORJATTAVA = (.42, .62)                                                                  # railo hänen edessään: missä kämmen on


def _kyykyssa(o, h, su=0.0, nousee=None):
    """Hän kyykistyy railon viereen, kämmen aivan jään yllä."""
    e = ME.seisoo(o, h, Jaakentta(), su, (0, 0), a=1.0, nop=.22, rauha=.9)
    al = np.ones(e.n) * .43 if nousee is None else .43 * (1 - S_(o.t, *nousee))
    Y.kyykky(e, al)
    q = al / .43
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine05": .4, "spine04": .55, "spine03": .7, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.05, "neck02": 1.1, "neck03": 1.1, "head": 1.1}, M.kierto_akselista(ax, .62 * q))
    R = M.Ry(np.array(su))
    P = e.P()
    koh = P["spine05"] * [1, 0, 1] + R @ np.array([-.10, .17, .62])
    e.kasi("R", koh, .97 * q, kyynar=R @ np.array([-.5, .1, -.3]), kammen=(R @ np.array([.05, -.12, 1.0]), R @ np.array([0, -1.0, -.1])))
    return e, R


def p06(o):
    """Torven laulu jousilla: hän kyykistyy railon viereen. Punainen valo rauhoittuu kämmenen alla kultaiseksi."""
    jaalla(o, .05, rev=lambda t: .35)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e, R = _kyykyssa(o, h, -.9)
    P = e.P()
    ka = P["wrist.R"] + R @ np.array([0, -.1, .1])
    e.katso(ka, .5)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .12)
    HU.Huuru(o, h, vali=2.6, voima=1.4)
    c = (h.P["wrist.R"]).mean(0)
    u = lambda t: S_(t, T("laulu") + 1.0, o.t1 - .3)
    isk = [(c[0] - 14, c[1] - 9, o.t0 - 9, 1, 60, .62, .12), (c[0] + .15, c[1] + .1, o.t0 - 9, 5, 26, None, math.pi)]
    railosto(o, isk, PUNA, lambda t: 2.2 * (1 - u(t)), x0=-60, x1=60, y0=-60, y1=60, leveys=.05, nimi="punainen")
    railosto(o, isk, KULTA_, lambda t: 1.7 * u(t) * (1 - .3 * S_(t, o.t1 - .5, o.t1)), x0=-60, x1=60, y0=-60, y1=60, leveys=.05, nimi="kultainen")
    a = N.valo(o.s, tuple(c + [0, 0, .06]), tuple(c + [0, 0, 1]), 0, .5, PUNA, "Railon punainen")
    b = N.valo(o.s, tuple(c + [0, 0, .06]), tuple(c + [0, 0, 1]), 0, .5, KULTA_, "Railon kulta")
    o.joka(lambda t, i: (setattr(a.data, "energy", 13 * (1 - u(t))), setattr(b.data, "energy", 15 * u(t))))
    yovalot(o, h, 130, 22)
    AL.vain(o, (a, b), h.osat)
    ME.Kiteet(o, (0, 0, 2), (5, 5, 2.4), n=500, koko=.006, putoa=.45, tuuli=(.08, 0), varina=.12)
    o.kamera(lambda t, i: (np.array([-2.5 + .5 * S_(t, o.t0, o.t1), -3.9, .95]), np.array([.10, .3, .62]), 34), 4.2, lambda t, i: np.array([0, 0, .6]), keinu=.25)


def p06b(o):
    """Laulu laskee ja nousee: kämmen läheltä. Kulta sammuu, jää on ehjä. Ehkä tämän voi korjata."""
    jaalla(o, .05, rev=lambda t: .4)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e, R = _kyykyssa(o, h, .55)
    P = e.P()
    n = S_(o.t, T("laulu_fis") + 1.2, T("laulu_fis") + 2.8)[:, None]
    ka = (P["wrist.R"] + R @ np.array([0, -.1, .1])) * (1 - n) + (P["head"] + R @ np.array([-.2, .25, 3.0])) * n
    e.katso(ka, .55)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .12)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8, "suru": .4 * (1 - S_(t, o.t0 + 3, o.t1)), "ilo": .3 * S_(t, T("laulu_fis") + 1, o.t1)})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    c = h.P["wrist.R"].mean(0)
    u = lambda t: 1 - S_(t, o.t0 + .5, T("laulu_fis") + 1.0)
    isk = [(c[0] - 14, c[1] - 9, o.t0 - 9, 1, 60, .62, .12), (c[0] + .15, c[1] + .1, o.t0 - 9, 5, 26, None, math.pi)]
    railosto(o, isk, KULTA_, lambda t: 1.7 * u(t), x0=-60, x1=60, y0=-60, y1=60, leveys=.05, nimi="kultainen")
    b = N.valo(o.s, tuple(c + [0, 0, .06]), tuple(c + [0, 0, 1]), 0, .5, KULTA_, "Railon kulta")
    o.joka(lambda t, i: setattr(b.data, "energy", 15 * u(t)))
    yovalot(o, h, 130, 40)
    AL.vain(o, (b,), h.osat)
    he = h.P["head"].mean(0)
    o.kamera(lambda t, i: (np.array([he[0] - .25 + .2 * S_(t, o.t0, o.t1), he[1] - 1.95, .52 + .22 * S_(t, T("laulu_fis"), o.t1)]), np.array([he[0] + .02, he[1], he[2] - .20 + .16 * S_(t, T("laulu_fis"), o.t1)]), 40), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.25)


NOUSUT = ["laulu_nousu", "laulu_a", "laulu_kaantyy", "laulu_c", "pitka_paisutus", "laulu_e_molli"]


def p07(o):
    """Laulu kiipeää portaittain: joka portaalla sammuu yksi railosto ja revontulet syttyvät korkeammalle. Hän kävelee yhä kauemmas jäälle."""
    por = [T(q) for q in NOUSUT[:4]]
    jaalla(o, 0, rev=lambda t: .25 + 1.3 * SA.portaat(t, por, 1.2))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = TU.kay(o, h, Jaakentta(), TU.puolet() + [T("laulu_nousu") + .68 * j for j in range(-6, 40)] if False else [T("laulu_nousu") + .70 * j for j in range(-8, 40)], math.pi, (0, 0), kumara=.10)
    DE.nayttele(o, h, e, .3)
    HU.Huuru(o, h, vali=2.2, voima=1.3)
    yovalot(o, h, 200, 26)
    pai = [(-13, 16, 5), (15, 26, 5), (-26, 48, 6), (24, 70, 6), (-6, 105, 7)]
    for j, (x, y, n) in enumerate(pai[:4]):
        railosto(o, [(x, y, o.t0 - 9, n, 46 + 14 * j, None, math.pi)], PUNA, lambda t, q=por[j]: 1.5 * (1 - S_(t, q + .1, q + 1.5)), x0=-260, x1=260, y0=-60, y1=380, siemen=20 + j, leveys=.11 + .03 * j, nimi=f"ryhma{j}")
    k = o.sile(h.P["root"], 1.5)

    def kam(t, i):
        a, p = S_(t, o.t0 - 1, o.t1 + 1), k[min(i, len(k) - 1)]
        return np.array([1.6 - 1.2 * a, p[1] - 5.6 - 5.0 * a, 1.5 + 2.4 * a]), np.array([0, p[1] + 30, 4.2 + 3.2 * a]), 25
    o.kamera(kam, None, keinu=.3)


def _jaapyora(o, rata, p0, tarkkuus=1, teho=1.0, kierros_vali=None, ilme=None, kumara=.5, seisoo=0.0, kangas=True):
    """Hän ajaa jäällä. rata(matka) -> suunta. kierros_vali: polkaisujen väli sekunteina (oletus: patarummun kutsun neljäsosa)."""
    v = kierros_vali or .80
    b = np.arange(o.t0 - 4, o.t1 + 4, v)
    h, e, p = TU.pyoralla(o, Jaakentta(), p0, 0, b, tarkkuus=tarkkuus, kumara=kumara, seisoo=seisoo, ilme=ilme, kangas=kangas, rata=rata)
    Y.lyhty(o, h, p, teho)
    yovalot(o, h, 220, 26, p.osat)
    return h, e, p, e.X @ N.C.T


def kutsu(o, voima=1.0, vaim=.20):
    """Patarummun kutsu: kolme lyöntiä jään alta."""
    het = [q for k in KUTSUT for q in k]
    return lambda t: voima * max([math.exp(-(t - q) / vaim) for q in het if 0 <= t - q + .02 < 1.2] or [0])


def p07b(o):
    """Ylin askel ja paisutus: hän ajaa mustalla jäällä revontulten alla. Kaikki heijastuu."""
    por = [T(q) for q in NOUSUT[3:]]
    jaalla(o, 0, rev=lambda t: 1.4 + .9 * SA.portaat(t, por, 1.5), lumi=.30)
    h, e, p, X = _jaapyora(o, lambda q: math.pi / 2 + .10 * np.sin(q / 14.0), (0, -4))
    k = AL._kehys(o, e, 1.0)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [-5.2 + 2.0 * a, -2.6 - 1.2 * a, .75 + .5 * a]), k(i, [6, 2.6, 2.4 + .6 * a]), 24
    o.kamera(kam, None, keinu=.5)


def p08(o):
    """Kuusi neljäsosaa, patarummun kutsu: läheltä jäätä. Kolme lyöntiä jään alta, ja jää taipuu hänen allaan mutta kantaa."""
    jaalla(o, 0, rev=lambda t: 1.6, lumi=.30)
    h, e, p, X = _jaapyora(o, lambda q: math.pi / 2 + 0 * q, (0, -7))
    ku = kutsu(o)
    railosto(o, [(.5, 6, o.t0 - 9, 6, 40, None, math.pi), (-7, 15, o.t0 - 9, 5, 50, None, math.pi)], SINI, lambda t: 2.4 * ku(t), x0=-80, x1=80, y0=-30, y1=120, leveys=.06, nimi="alta")
    k = AL._kehys(o, e, .6)
    o.kamera(lambda t, i: (k(i, [1.9 - .8 * S_(t, o.t0, o.t1), -1.9, .22 + .02 * ku(t)]), k(i, [.1, .2, .50 + .012 * ku(t)]), 28), None, keinu=.8)


def _kaari(o, keski, sade, a0, suunta=1):
    """Ympyrän kaari: palauttaa radan suunnan ja aloituspaikan."""
    p0 = (keski[0] + sade * math.cos(a0), keski[1] + sade * math.sin(a0))
    return (lambda q: a0 + suunta * math.pi / 2 + suunta * q / sade), p0


def _kaarikuva(o, ryhmat, sade, a0, suunta, kork, rev, kork2=None, uudestaan=None):
    """Kaari ylhäältä: railot, joiden yli hän ajaa, rauhoittuvat yksi kerrallaan. ryhmat: [(kulma kaarella, hetki)]."""
    jaalla(o, 0, rev=rev, lumi=.34)
    rata, p0 = _kaari(o, (0, 0), sade, a0, suunta)
    h, e, p, X = _jaapyora(o, rata, p0, teho=1.4, kangas=False)
    ku = kutsu(o, .8)
    for j, (an, t) in enumerate(ryhmat):
        x, y = sade * math.cos(an), sade * math.sin(an)
        f = (lambda q, t=t: (1.7 + ku(q)) * (1 - S_(q, t, t + 1.3)))
        if uudestaan and uudestaan[0] == j:
            f = lambda q, t=t: (1.7 + ku(q)) * (1 - S_(q, t, t + 1.3)) + 3.2 * S_(q, uudestaan[1], uudestaan[1] + .12)
        railosto(o, [(x, y, o.t0 - 9, 6, 17, None, math.pi)], PUNA, f, x0=-120, x1=120, y0=-120, y1=120, siemen=40 + j, leveys=.10, nimi=f"kaari{j}")
    k = o.sile(X, 1.6)

    def kam(t, i):
        a, q = S_(t, o.t0 - .5, o.t1 + .5), k[min(i, len(k) - 1)]
        z = kork + ((kork2 or kork) - kork) * a
        return np.array([q[0] * .80, q[1] * .80 - z * .80, z]), np.array([q[0] * .90, q[1] * .90 + z * .10, 0]), 27
    o.kamera(kam, None, keinu=.3)
    return h, X


def _hetket(o, sade, a0, suunta, X_nopeus=4.3, n=4, alku=.12):
    """Railot kaaren varrella niissä kohdissa, joihin hän ehtii."""
    ma = (o.t1 - o.t0) * X_nopeus
    return [(a0 + suunta * ma * u / sade, o.t0 + (o.t1 - o.t0) * u) for u in np.linspace(alku, .85, n)]


def p09(o):
    """Ensimmäinen kaari: hän ajaa hitaasti ja varovasti, ja railot rauhoittuvat hänen jäljessään."""
    _kaarikuva(o, _hetket(o, 13, -2.4, 1, n=4), 13, -2.4, 1, 11, lambda t: 1.4, 14)


def p09b(o):
    """Toinen kaari, enemmän soittimia ja valoa: sivulta matalalta, revontulet jäässä. Hän uskoo jo siihen."""
    jaalla(o, 0, rev=lambda t: 1.6 + .5 * S_(t, T("kaari_2_e"), T("kaari_2_e") + 2), lumi=.26)
    rata, p0 = _kaari(o, (0, 0), 16, -2.7, 1)
    h, e, p, X = _jaapyora(o, rata, p0, tarkkuus=2, teho=1.1, ilme=lambda t: {"hellyys": .5, "ilo": .55 * S_(t, T("kaari_2_e"), T("kaari_2_e") + 2)})
    ku = kutsu(o, 1.2)
    for j, (an, t) in enumerate(_hetket(o, 16, -2.7, 1, n=4)):
        railosto(o, [(16 * math.cos(an) + 1.0, 16 * math.sin(an), o.t0 - 9, 6, 15, None, math.pi)], PUNA, lambda q, t=t: (1.4 + ku(q)) * (1 - S_(q, t, t + 1.1)), x0=-120, x1=120, y0=-120, y1=120, siemen=50 + j, leveys=.08, nimi=f"kaari{j}")
    k = AL._kehys(o, e, 1.0)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [3.8 - 3.0 * a, -2.7 - .5 * a, .85 + .3 * a]), k(i, [.1, .4, 1.15]), 30
    o.kamera(kam, None, keinu=.7)


def p09c(o):
    """Kolmas kaari, kirkkain: koko järvi hänen allaan tyyntyy."""
    _kaarikuva(o, _hetket(o, 24, -2.6, 1, n=6), 24, -2.6, 1, 19, lambda t: 2.0 + .8 * S_(t, T("kaari_huippu") - 1, T("kaari_huippu") + .5), 25)


def p09d(o):
    """Väri tummuu: yksi railo aukeaa hänen takanaan uudestaan."""
    het = _hetket(o, 15, -2.2, 1, n=4, alku=.02)
    _kaarikuva(o, het, 15, -2.2, 1, 9.5, lambda t: 2.4 * (1 - .75 * S_(t, T("kaari_tummuu"), T("kaari_tummuu") + 3)), 8.5, uudestaan=(1, T("kaari_4")))


def p10(o):
    """Väistö: hän on pysähtynyt ja kuuntelee. Kolme lyöntiä suoraan jalkojen alta, ja joka lyönnillä railo tulee lähemmäs."""
    jaalla(o, 0, rev=lambda t: .55, lumi=.30, kuu=.4)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, Jaakentta(), .25, (0, 0), a=1.2, rauha=.8)
    ly = [q for k in KUTSUT for q in k if o.t0 < q < o.t1 - .05]
    n = SA.portaat(o.t, ly, .25) if ly else 0 * o.t
    P = e.P()["head"]
    ka = P + np.array([.6, .1, 3.0]) * (1 - n[:, None]) + np.array([.2, -1.75, 2.2]) * n[:, None]
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, lambda t: .2 + .6 * S_(t, T("kutsu_yksin"), o.t1))
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .6, "suru": .5 * S_(t, T("kutsu_yksin"), o.t1), "hapea": .4 * S_(t, T("kutsu_yksin"), o.t1)})
    HU.Huuru(o, h, vali=2.2, voima=1.6)
    p, isk = np.array([-3.4, 15.0]), []
    for j, q in enumerate(ly):
        s = np.array([0.0, 0.0]) - p
        L = np.linalg.norm(s) * (.55 if j < len(ly) - 1 else .92)
        isk.append((p[0], p[1], q, 2, L, math.atan2(s[1], s[0]), .16))
        p = p + s / np.linalg.norm(s) * L
    railosto(o, isk or [(0, 9, o.t0, 2, 9, -1.5, .2)], PUNA, lambda t: 2.6, x0=-40, x1=40, y0=-20, y1=40, leveys=.05, nopeus=70)
    a = N.valo(o.s, (.2, 1.6, .15), (0, 0, 1.3), 0, .8, PUNA, "Railon punainen")
    o.joka(lambda t, i: setattr(a.data, "energy", 46 * float(np.interp(t, o.t, n))))
    yovalot(o, h, 150, 30)
    AL.vain(o, (a,), h.osat)
    k = o.sile(h.P["root"], 1.2)
    o.kamera(lambda t, i: (np.array([1.1 - .3 * S_(t, o.t0, o.t1), -3.6 + .4 * S_(t, o.t0, o.t1), 1.75]), np.array([-.25, 2.5, .85]), 28), None, keinu=.3)


def _pako(o, rev, tarkkuus=1, n_railot=26, puna=3.4, kierros=.42, ilme=None, y0=-10, **k):
    """Hän polkee pakoon koko voimallaan: mitä kovempaa, sitä enemmän jäätä repeää takana."""
    jaalla(o, 0, rev=rev, lumi=.32)
    h, e, p, X = _jaapyora(o, lambda q: math.pi / 2 + .02 * np.sin(q / 9), (0, y0), tarkkuus=tarkkuus, teho=1.5, kierros_vali=kierros, kumara=1.0, seisoo=.95, ilme=ilme or (lambda t: {"viha": 1.0}), **k)
    r = np.random.default_rng(7)
    isk = []
    for t in np.linspace(o.t0 - 2.0, o.t1, n_railot):
        y = float(np.interp(t, o.t, X[:, 1])) if t >= o.t0 else X[0, 1] + (t - o.t0) * 9.0
        isk.append((r.normal(0, .6), y - 1.1, t, 4, r.uniform(16, 60), None, math.pi))
    railosto(o, isk, PUNA, lambda t: puna, x0=-160, x1=160, y0=-120, y1=260, leveys=.13, nopeus=90)
    ME.kaviopoly if False else None
    pv = DE.seuraa(o, h, (0, -2.2, .3), (0, 0, 1.0), 190, 1.4, PUNA, "Railojen hehku")
    AL.vain(o, (pv,), [*h.osat, *p.osat])
    DE._ei_heijastu(o)
    return h, e, p, X, AL._kehys(o, e, .7)


def p11(o):
    """LÄPIMURTO: jyrinä, ja hän polkee sitä pakoon. Edestä: jää repeää hänen takanaan."""
    h, e, p, X, k = _pako(o, lambda t: 1.2 + 1.2 * S_(t, T("lapimurto_ylhaalla"), T("lapimurto_ylhaalla") + 2))
    o.kamera(lambda t, i: (k(i, [5.2 - 1.6 * S_(t, o.t0, o.t1), 1.2 - 1.7 * S_(t, o.t0, o.t1), .75 + .9 * S_(t, o.t0, o.t1)]), k(i, [-3.5, 0, .85]), 27), None, keinu=1.8)


def p11b(o):
    """Uusi korkea kerros: kasvot. Hän ei katso taakseen."""
    h, e, p, X, k = _pako(o, lambda t: 2.6, tarkkuus=2, ilme=lambda t: {"viha": .8, "suru": .6, "huuto": .4 * S_(t, o.t1 - 2, o.t1)})
    o.kamera(lambda t, i: (k(i, [2.7 - .4 * S_(t, o.t0, o.t1), -.9 + .5 * S_(t, o.t0, o.t1), 1.2]), k(i, [0, 0, 1.22]), 36), 3.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=1.8)


def p12(o):
    """Juoksu huipulle: kamera nousee hänen ylleen, ja railot juoksevat hänen edelleen joka suuntaan."""
    h, e, p, X, k = _pako(o, lambda t: 2.6 + 1.6 * S_(t, T("huippu_h") - .5, T("huippu_h") + 1), n_railot=34, puna=4.0)

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1)
        return k(i, [-5.5 - 9 * a, -.6, 1.8 + 13 * a]), k(i, [4 + 8 * a, 0, .8]), 26
    o.kamera(kam, None, keinu=1.4)


def p12b(o):
    """Lautanen ja pauhu: kaikki, minkä hän korjasi, repeää auki yhtä aikaa. Taivas palaa punaisena, ja hän on pieni piste sen keskellä."""
    t = T("lautanen_4")
    _, r = yojarvi(o, 0, kajo=1.0, rev=lambda q: 3.2, valotus=.6, kuu=.5)
    o.joka(lambda q, i: r.saada(viha=S_(q, t - .05, t + .8)))
    J.jaa(J.m_jaa(None, None, .36))
    h, e, p, X = _jaapyora(o, lambda q: math.pi / 2 + 0 * q, (0, 0), teho=2.0, kierros_vali=.42, kumara=1.0, seisoo=.95, kangas=False)
    rr = np.random.default_rng(11)
    railosto(o, [(rr.normal(0, 60), 30 + 62 * j + rr.normal(0, 20), t - .02 + .02 * j, 6, 260, None, math.pi) for j in range(17)] + [(rr.choice([-1, 1]) * rr.uniform(160, 420), rr.uniform(60, 900), t + .1, 5, 240, None, math.pi) for _ in range(12)], PUNA,
             lambda q: 5.0 * (.7 + .3 * math.sin(q * 9)), x0=-800, x1=800, y0=-200, y1=1500, leveys=.52, nopeus=900)

    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + 1)
        y = X[min(i, len(X) - 1), 1]
        return np.array([3 - 3 * a, y - 26 - 60 * a, 13 + 42 * a]), np.array([0, y + 160, 6 + 16 * a]), 25
    o.kamera(kam, None, keinu=1.2)


def p13(o):
    """Katko: pyörä makaa jäällä, pyörä pyörii vielä. Hän on kääntynyt ja näkee sen."""
    import ajo as A
    import pyora as PY
    jaalla(o, 0, rev=lambda t: .30, lumi=.32)
    v = H.K.lue_keho("aikuinen")["v"].astype(float)
    luut, _ = H.K.lue_luusto(v)
    p = PY.Pyora(A.Mitat(luut, .012))
    n, e = len(o.t), type("E", (), {})()
    e.t, e.kampi, e.ohjaus = o.t, np.full(n, .9), np.full(n, -.5)
    e.matka = 5.5 * (1 - np.exp(-(o.t - o.t0) / 1.8)) * 1.8
    e.X = np.tile([.9, .24, -.6], (n, 1))
    e.B = np.tile(M.Ry(np.array(2.4)) @ A._rz(np.array(-1.36)), (n, 1, 1))
    p.esita(o, e, o.ruudut)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    q = ME.seisoo(o, h, Jaakentta(), math.pi - .3, (-.6, 2.6), a=2.2, rauha=.4)
    DE.nayttele(o, h, q, .5)
    HU.Huuru(o, h, vali=1.0, voima=2.0)
    r = np.random.default_rng(3)
    railosto(o, [(r.normal(0, 16), 5 + 13 * j, o.t0 - 9, 6, 70, None, math.pi) for j in range(9)], PUNA, lambda t: 2.6 * math.exp(-(t - o.t0) / 2.5) + .5, x0=-200, x1=200, y0=-60, y1=320, leveys=.12)
    yovalot(o, h, 200, 26, p.osat)
    o.kamera(lambda t, i: (np.array([1.5, -2.3 - .2 * S_(t, o.t0, o.t1), .55]), np.array([-.1, 6, .95]), 27), None, keinu=.3)


def _syke(o, tarkkuus=1, paikka=(0, 0), rev=.30, kourat=.35, ilme=None, katse=None, railot=True):
    jaalla(o, 0, rev=lambda t: rev, lumi=.34, valotus=.5)
    h = H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")
    b = [SYKE[0] - .76 * k for k in range(8, 0, -1)] + SYKE
    e = M.Kavely(h.luut, DE.KAVELY, b, o.t, suunta=math.pi, paikka=(paikka[0], -paikka[1]), kumara=.18, siemen=3)
    if katse is not None:
        ka = e.P()["head"] + katse(o.t)
        e.katso(ka, .6)
        e.katse(ka, 1.0)
    DE.nayttele(o, h, e, kourat)
    if ilme:
        h.ilmeile(o.ruudut, o.t, ilme)
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    yovalot(o, h, 150, 22)
    return h, e, o.sile(h.P["root"], 1.3)


def p14(o):
    """Syke: hän kävelee pois railoista ehjälle jäälle, askel joka näppäyksellä."""
    h, e, k = _syke(o)
    r = np.random.default_rng(3)
    railosto(o, [(r.normal(0, 18), -8 - 12 * j, o.t0 - 9, 6, 60, None, math.pi) for j in range(7)] + [(6, 3, o.t0 - 9, 4, 14, None, math.pi)], PUNA, lambda t: 1.1 * (1 - .5 * S_(t, o.t0, o.t1)), x0=-200, x1=200, y0=-220, y1=80, leveys=.11)

    def kam(t, i):
        a, p = S_(t, o.t0 - 1, o.t1 + 1), k[min(i, len(k) - 1)]
        return np.array([1.5 - .7 * a, p[1] + 6.2 + .8 * a, 1.1 + .9 * a]), np.array([-.2, p[1] - 8, .9]), 28
    o.kamera(kam, None, keinu=.3)


def p14b(o):
    """Keskirekisteri täyttyy: kasvot. Hän kuuntelee jokaista askelta."""
    h, e, k = _syke(o, 2, ilme=lambda t: {"suru": .8, "vakava": .3}, katse=lambda t: np.array([.2, -.9, -3.0]) + 0 * t[:, None])
    ed = DE.seuraa(o, h, (1.6, 3.4, 1.7), (0, 0, 1.5), 20, 1.2, (1.0, .66, .42))
    AL.vain(o, (ed,), h.osat)

    def kam(t, i):
        a, p = S_(t, o.t0 - 1, o.t1 + 1), k[min(i, len(k) - 1)]
        return np.array([p[0] + .65 - .3 * a, p[1] + 2.05, 1.46]), np.array([p[0] + .06, p[1], 1.47]), 44
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.4)


def p14c(o):
    """Huokaus sykkeen päällä: jalat, askel joka näppäyksellä. Jää on ehjä ja musta, revontuli heijastuu siihen."""
    h, e, k = _syke(o, rev=.7)

    def kam(t, i):
        a, p = S_(t, o.t0 - 1, o.t1 + 1), k[min(i, len(k) - 1)]
        return np.array([p[0] - 1.05 + .3 * a, p[1] + 2.0 - .5 * a, .20 + .05 * a]), np.array([p[0] + .1, p[1] - .6, .42 + .1 * a]), 30
    o.kamera(kam, 2.6, lambda t, i: k[min(i, len(k) - 1)] * [1, 1, 0] + [0, .1, .15], keinu=.4)


def p14d(o):
    """Leimahdus: yhden askelen alta välähtää railo ja sammuu. Hän pysähtyy hetkeksi ja jatkaa."""
    h, e, k = _syke(o, rev=.35)
    t = min(SYKE, key=lambda q: abs(q - T("syke_leimahdus")))
    i = int(np.clip(round((t - o.t0) * N.FPS), 0, o.n - 1))
    p = min((h.P["foot.L"][i], h.P["foot.R"][i]), key=lambda q: q[2])
    railosto(o, [(p[0], p[1] + .08, t, 7, 9, None, math.pi)], PUNA, lambda q: 3.6 * math.exp(-max(q - t, 0) / .9) * (q >= t - .02), x0=-30, x1=30, y0=-30, y1=40, leveys=.05, nopeus=26)
    a = N.valo(o.s, (p[0], p[1], .06), (p[0], p[1], 1), 0, .8, PUNA, "Leimahdus")
    AL.vain(o, (a,), h.osat)
    o.joka(lambda q, j: setattr(a.data, "energy", 70 * math.exp(-max(q - t, 0) / .5) * (q >= t - .02)))

    def kam(q, j):
        a_, r = S_(q, o.t0 - 1, o.t1 + 1), k[min(j, len(k) - 1)]
        return np.array([2.2 - .8 * a_, r[1] - 4.6, 1.15 + .5 * a_]), np.array([0, r[1] + 3, .95]), 29
    o.kamera(kam, None, keinu=.4)


LISTA = [("s04", T("vaara_alku"), s04), ("p01", T("T_kertaus"), p01), ("p01b", T("T_kaari"), p01b), ("p02", T("T_syoksy"), p02), ("p02b", T("T_basso_askeltaa"), p02b), ("p03", T("T_paisutus"), p03), ("p03b", T("lautanen_3") - .5, p03b),
         ("p04", T("laajennus"), p04), ("p05", T("silta_huilu"), p05), ("p06", T("laulu"), p06), ("p06b", T("laulu_laskee"), p06b), ("p07", T("laulu_nousu"), p07), ("p07b", T("laulu_c"), p07b), ("p08", T("tahtilaji_6_4"), p08),
         ("p09", T("kaari_1_huippu"), p09), ("p09b", T("kaari_2"), p09b), ("p09c", T("kaari_3"), p09c), ("p09d", T("kaari_tummuu"), p09d), ("p10", T("vaisto"), p10), ("p11", T("lapimurto"), p11), ("p11b", T("nousu_kirkas"), p11b),
         ("p12", T("juoksu_huipulle"), p12), ("p12b", T("lautanen_4") - .06, p12b), ("p13", T("katko"), p13), ("p14", T("syke"), p14), ("p14b", T("syke_keski"), p14b), ("p14c", T("syke_huokaus"), p14c), ("p14d", T("syke_leimahdus") - 1.5, p14d)]
LOPPU = T("syke_viimeinen_aani")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
