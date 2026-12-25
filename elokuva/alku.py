"""Alku, 0:00-1:06 (musiikin aikaa; videossa ennen sitä 3,5 s hiljaisuutta): digitaalinen Koli muuttuu oikeaksi, laituri, ja pyörämatka lähtee. Järvi vastaa jokaiseen polkaisuun railolla."""
import math

import bpy
import numpy as np

import ajo as A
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
from otos import T, isku, mh, puolinuotit, tahti

S_ = M.pehmea
ILTA = dict(koitto=((1.0, .40, .13), 1.9), teho=2.6, tahdet=.25)


def ilta(o, metsa=True, aurinko=1.5, maasto={}, **k):
    """Sininen hetki: aurinko on juuri laskenut Kolin taakse."""
    o.valotus = getattr(o, "valotus", .25)
    w = J.taivas(**{**ILTA, **k})
    if metsa:
        J.maasto(o, **maasto)
    s = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, (1.0, .66, .42), "Kajo")
    s.data.type, s.data.angle, s.data.energy = "SUN", math.radians(24), aurinko
    s.rotation_euler = (math.radians(-80), 0, math.radians(-14))                     # valo tulee Kolin takaa, matalalta
    return w


def rannan(o, x0, x1, tark=.09, metsaa=None, raja=4.6):
    RA.maa(x0, x1, tark)
    a, b = metsaa or (x0 - 25, x1 + 70)
    RA.puusto(max(RA.X0 + 20, a), min(RA.X1 - 20, b), raja=raja)
    RA.ruovikko(x0 - 5, x1 + 10)
    RA.rantakivet(x0 - 5, x1 + 10)


# ---------- ajo musiikissa ----------

def poljenta(o, x_alku, iskut, kierros=.5, rulla=(), siemen=1, **k):
    """Kampi osuu iskuihin: jokaisella iskulla toinen poljin on edessä vaakasuorassa (voimavaihe). rulla: [(t0, t1)] = vapaarullaus, kampi pysähtyy, matka jatkuu."""
    t = o.t
    ph = np.interp(t, *A.KULKU[:2])                                                    # kierroksina
    th = 2 * np.pi * ph + np.pi / 2
    v = np.gradient(ph, t) * 2 * np.pi * A.R_PYORA * A.VALITYS
    return th, v


def ajaja(o, h, x_alku, iskut, kierros=.5, nopeus=None, kumara=.4, seisoo=0.0, ohjaus_elo=1.0, siemen=1):
    th, v = poljenta(o, x_alku, iskut, kierros)
    if nopeus is not None:                                                             # vapaarullaus: vauhti annetaan, kampi seisoo
        v = np.array([nopeus(q) for q in o.t])
        th = np.full_like(th, th[0])
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(o.t))])
    X, su, no, ka = RA.reitti(x_alku, s)
    n = len(o.t)
    huoj = ohjaus_elo * (.010 * np.sin(th) + .008 * np.sin(o.t * 1.7 + siemen))        # pieni tasapainoilu: ohjaus ja kallistus kulkevat yhdessä
    oh = np.arctan(1.11 * ka) + huoj
    kal = -np.arctan(v * v * ka / 9.81) - .55 * huoj + seisoo * .075 * np.sin(th)
    m = A.Mitat(h.luut, h.pohja)
    e = A.Ajo(h.luut, o.t, th, s, X, su, kallistus=kal, nousu=no, ohjaus=oh, seisoo=seisoo, kumara=kumara, mitat=m, siemen=siemen)
    print("ajo", {a: (round(float(x), 1) if np.isscalar(x) else tuple(round(float(q)) for q in x)) for a, x in e.mittaus.items() if a[:5] in ("poljin"[:5], "kahva", "polvi", "kyyna")}, "vauhti", v.min().round(1), v.max().round(1))
    return e, v


def pyoraile(o, x_alku, iskut, tarkkuus=1, kangas=True, ilme=None, katso=None, vari=None, **k):
    h = H.Ihminen("aikuinen", tarkkuus, asu="pyora", nimi="Kullervo")
    e, v = ajaja(o, h, x_alku, iskut, **k)
    if katso is not None:
        P = np.stack([katso(t, i) for i, t in enumerate(o.t)])
        e.katso(P, .7)
        e.katse(P, 1.0)
    p = PY.Pyora(e.m)
    p.esita(o, e, o.ruudut)                                                             # ennen kankaan esirullaa, joka pidentää esitystä
    h.ajossa = True
    DE.nayttele(o, h, e, .3, kangas, 34)
    if ilme:
        h.ilmeile(o.ruudut, o.t, ilme)
    HU.Huuru(o, h, vali=1.36, voima=1.25)
    return h, e, p, v


def jarvi(o, iskut, paikat, vari=(.30, .78, 1.0), hehku=1.1, x0=-60, x1=420, siemen=9, leveys=.17, y=-5.5, pituus=(90, 230)):
    """Jää, johon jokaisesta iskusta lähtee railo rannasta ulapalle. paikat: x jokaiselle iskulle."""
    hk = Q.Halkeamat(x0, x1, -14, 420, o.t0 - 6, o.t1 + 1, .12, siemen, kuvana=False)
    r = np.random.default_rng(siemen)
    for t, x in zip(iskut, paikat):
        hk.isku(x, y, t, 1, r.uniform(*pituus), leveys, 600, haaroja=.16, askel=22, suunta=math.pi / 2, hajonta=.42)
    J.jaa(J.m_jaa(None, None, .40))
    m = J.railot(hk, vari)
    DE._saada(m, "hehkuteho", hehku)
    o.joka(lambda t, i: DE._saada(m, "aika", t))
    return m


# ---------- otokset ----------

def nimi(o, rivit, paalle, pois):
    """Alkuruudun nimi kameran edessä: ohut kirjain, joka syttyy ja sammuu."""
    from solmut import uusi
    m, s, ul = uusi("Nimi")
    te = s.arvo("teho", 0)
    s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": (1.0, .86, .66), "Strength": te})}).outputs[0], ul.inputs[0])
    for teksti, koko, y, vali in rivit:
        c = bpy.data.curves.new("nimi", "FONT")
        c.font = bpy.data.fonts.load("C:/Windows/Fonts/segoeuil.ttf", check_existing=True)
        c.body, c.size, c.space_character, c.align_x, c.align_y = teksti, koko, vali, "CENTER", "CENTER"
        ob = bpy.data.objects.new("nimi", c)
        c.materials.append(m)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = o.kam
        ob.location = (0, y, -10)
        ob.visible_glossy = ob.visible_diffuse = ob.visible_shadow = False
    o.joka(lambda t, i: DE._saada(m, "teho", .95 * S_(t, *paalle) * (1 - S_(t, *pois))))


SAVEL = T("alku") - .42                                                                  # ensimmäinen kuva musiikista alkaa juuri ennen ensimmäistä säveltä
HILJAA = 3.5 - SAVEL                                                                 # hiljaisuus ennen ensimmäistä säveltä
NIMI = [("KULLERVO", .78, 2.55, 1.75), ("Jean Sibelius, op. 7   ·   I Johdanto", .225, 1.80, 1.30)]


def a00(o):
    """Hiljaisuus: musta, josta nimi nousee esiin ennen ensimmäistä säveltä."""
    o.valotus = .25
    w = J.taivas(**ILTA)
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0
    o.kamera(lambda t, i: (np.zeros(3), np.array([0, -10.0, 0]), 27), None, keinu=0)
    nimi(o, NIMI, (o.t0 + 1.7, o.t0 + 3.2), (o.t0 + 90, o.t0 + 91))


def a01(o):
    """Alkuruutu: musta. Koli piirtyy korkeuskäyrinä järvestä ylöspäin, ruudukko aaltoilee jousten tahdissa. Teeman huipulta maailma muuttuu oikeaksi hänestä alkaen, ja laskeudutaan laiturille."""
    o.puukatto = 150000
    w = ilta(o, maasto=dict(y0=-6800, y1=3700, x0=-5200, x1=5200))
    RA.maa(-20, 30, .16)
    RA.puusto(-100, 560, tiheys=.026)
    o.laituri = RA.laituri()
    m = J.m_jaa(None, None, .40)
    J.jaa(m)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo_laiturilla(o, h)
    ka = np.tile(e.P()["head"].mean(0) + np.array([.3, .30, -9.0]), (o.n + 1, 1))              # katse Kolille, kameraa kohti
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .35, "vakava": .4})
    pyora_laiturilla(o, o.laituri[1] - 5.2)
    HU.Huuru(o, h, voima=.6)
    ke = N.valo(o.s, (3.4, o.laituri[1] + 1.2, 3.0), (0, o.laituri[1] - 1, 1.9), 90, .9, (1.0, .66, .40), "Iltavalo")
    re = N.valo(o.s, (-2.6, o.laituri[1] - 4.2, 3.6), (0, o.laituri[1] - 1, 1.9), 150, .7, (.62, .78, 1.0), "Reunavalo")
    vain(o, (ke, re), h.osat)
    for n, l in (("Vaara", "maa"), ("Rantalumi", "maa"), ("Jaa", "vesi"), ("Kuusi", "puu")):
        if bpy.data.materials.get(n):
            DG.digitoi(bpy.data.materials[n], l)
    kaikki = ("Vaara", "Rantalumi", "Jaa", "Kuusi")
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    teho = bg.inputs[1].default_value
    au = bpy.data.objects["Kajo"].data
    ta = T("teema_klarinetti")                                                         # rengas lähtee hänestä, kun klarinetti alkaa; oktaavihypyllä se pyyhkäisee katsojan yli
    ren = [ta, ta + .2, tahti(5.5), T("teema_oktaavi"), tahti(6.25), tahti(6.5), tahti(7), tahti(8), T("torvisointu")], np.log([25, 110, 300, 700, 1150, 1750, 3400, 6800, 9530])
    tah = np.array([tahti(k) for k in range(1, 14)])
    puut = {}

    def kasvata(R):
        """Puu on ensin pieni piste ja kasvaa täyteen mittaansa, kun rintama ohittaa sen."""
        me = bpy.data.objects["metsa"].data
        if puut.get("me") != me.name:
            n = len(me.vertices)
            q, c = np.empty(n, np.float32), np.empty(n * 3, np.float32)
            me.attributes["koko"].data.foreach_get("value", q)
            me.vertices.foreach_get("co", c)
            puut.update(me=me.name, koko=q, r=np.hypot(c[0::3] - DG.KESKUS[0], c[1::3] - DG.KESKUS[1]), f=-1.0)
        if puut["f"] == R:
            return
        puut["f"] = R
        x = np.clip((R - puut["r"]) / (6 + .10 * R) + .5, 0, 1)
        me.attributes["koko"].data.foreach_set("value", (puut["koko"] * (.24 + .76 * x * x * (3 - 2 * x))).astype(np.float32))
        me.update()
        bpy.data.objects["metsa"].update_tag()

    def paiv(t, i):
        R = 0 if t < ta - .5 / N.FPS else math.exp(float(M.pchip(*ren, np.array([min(max(t, ta), ren[0][-1])]))[0]))
        x = S_(t, ta, ta + 4.2)
        bg.inputs[1].default_value = teho * x
        au.energy = 1.5 * x
        kasvata(R)
        DG.saada(kaikki, rintama=R, aika=float(np.interp(t, tah, np.arange(13))) * 4 * math.pi, kaynti=.15 * S_(t, tahti(1) - .06, tahti(1) + .12) + .87 * S_(t, tahti(1), tahti(3.25)), aalto=S_(t, tahti(2) - .05, tahti(3)), pisteet=S_(t, T("alku_viulut") - .05, T("alku_viulut") + .8),
                 reunahehku=(.42 + 1.3 * math.exp(-max(0, t - ta) / .5)) * (1 - S_(t, ta + 2.2, ta + 4.5)))
    o.joka(paiv)
    y1 = o.laituri[1]
    paa = np.array([.05, y1 - 1.0, RA.LAITURI_Z + 1.62])
    # reitti etäisyyden mukaan: viivytään Kolin huipun yllä, ylitetään järvi ja hidastetaan hänen eteensä
    u = np.array([0, .20, .37, .47, .60, .72, .82, .90, .96, 1.0])
    dd = np.array([2620, 2420, 2050, 1600, 800, 250, 70, 25, 11.0, 7.4])
    zz = np.array([395, 372, 330, 268, 110, 24, 6.5, 3.1, 2.30, 2.00])
    xx = np.array([-230, -170, -70, 20, 70, 40, 12, 4.2, 2.5, 2.1])
    ky = np.array([1000, 760, 420, 150, 20, 0, 0, 0, 0, 0])                                 # katseen kohde: ensin järvenselkä, sitten hän
    L_ = np.log(dd)

    def kam(t, i):
        a = np.array([np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)])
        d = math.exp(M.pchip(u, L_, a)[0])
        f = lambda v: float(np.interp(-math.log(d), -L_, v))
        g = lambda v: float(M.pchip(u, v, a)[0])
        return np.array([paa[0] + g(xx), paa[1] + d, g(zz)]), paa + np.array([-.06 * min(1, 3 / d), g(ky), -.04 - 60 * S_(d, 900, 2600)]), 27 + 16 * S_(a[0], .62, 1.0)
    DE._ei_heijastu(o)
    o.kamera(kam, None, keinu=.15)
    nimi(o, NIMI, (o.t0 - 2.0, o.t0 - 1.0), (tahti(4) + .2, ta - .05))


def seisoo_laiturilla(o, h, kesto=None, x=.05, rauha=.35):
    y0, y1 = getattr(o, "laituri", None) or (float(RA.tie_y(0)) + 5.0, float(RA.tie_y(0)) + 20.0)
    o.laituri = (y0, y1)
    e = M.Esitys(h.luut, "77_02", [(o.t0, .8), (o.t1, .8 + min(5.5, (o.t1 - o.t0) * .4))], o.t, suunta=math.pi, paikka=(x, -(y1 - 1.0)), rauha=rauha)
    e.L[:, 1] += RA.LAITURI_Z + .014
    e.rennot(math.pi)
    return e


def pyora_laiturilla(o, y, x=.42):
    """Pyörä seisontatuellaan laiturilla."""
    v = H.K.lue_keho("aikuinen")["v"].astype(float)
    luut, _ = H.K.lue_luusto(v)
    m = A.Mitat(luut, .012)
    p = PY.Pyora(m)
    n = len(o.t)
    e = type("E", (), {})()
    e.t, e.kampi, e.matka, e.ohjaus = o.t, np.full(n, .9), np.zeros(n), np.full(n, -.22)
    e.X = np.tile([x, RA.LAITURI_Z + .012, -y], (n, 1))
    e.B = np.tile(M.Ry(np.array(math.pi)) @ A._rz(np.array(.10)), (n, 1, 1))
    p.esita(o, e, o.ruudut)
    p.tuki()
    return p


def _laituripaikka(o, tark=.10):
    ilta(o)
    RA.maa(-14, 16, tark)
    RA.puusto(-60, 120)
    RA.ruovikko(-25, 40)
    RA.rantakivet(-25, 40)
    o.laituri = RA.laituri()
    pyora_laiturilla(o, o.laituri[1] - 5.2)


PAINOT = [tahti(13), tahti(15), tahti(17)]                                             # torven pitkä sävel joka toisen tahdin alkuun (opas, tahdit 13, 15 ja 17)


def a02(o):
    """Oboet: hänen profiilinsa sinistä iltaa vasten. Torven ensimmäinen paino halkaisee jään, ja hän kääntyy katsomaan."""
    _laituripaikka(o)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = seisoo_laiturilla(o, h, x=-.15, rauha=.9)
    P = e.P()
    n1 = S_(o.t, PAINOT[0] + .12, PAINOT[0] + 1.3)                                       # reaktio tulee vasta iskun jälkeen
    ka = P["head"] + np.array([.5, .05, -5.0]) * (1 - n1[:, None]) + np.array([-2.6, -.9, -4.0]) * n1[:, None]
    e.katso(ka, .7)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .35)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .45, "vakava": .35})
    jarvi(o, [PAINOT[0]] * 3, [-9, -17, -28], hehku=1.5)
    HU.Huuru(o, h, voima=1.3)
    p = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(p + [.6, 2.6, .9]), tuple(p), 46, .9, (1.0, .62, .34)), N.valo(o.s, tuple(p + [2.4, -1.2, .8]), tuple(p), 22, 2.0, (.55, .74, 1.0)))
    vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    def kam(t, i):
        a = S_(t, o.t0 - 1, o.t1 + .6)
        return k[i] + np.array([1.95 - .45 * a, .55 + .25 * a, .02]), k[i] + np.array([0, .16 - .08 * a, .02]), 50
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][i] + np.array([.08, .06, .03]), keinu=.3)


def a02b(o):
    """Laaja: mies, laituri, pyörä, järvi ja Koli. Torven toinen ja kolmas paino halkovat jään kauas."""
    _laituripaikka(o)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo_laiturilla(o, h, x=-.15)
    DE.nayttele(o, h, e, .35, kangas=False)
    jarvi(o, [PAINOT[0], PAINOT[1], PAINOT[1], PAINOT[2], PAINOT[2], isku(19, 20), isku(19, 20)], [-9, 9, -16, -5, 16, -14, 4], hehku=2.0)
    y0, y1 = o.laituri
    v = N.valo(o.s, (-5, y1 - 9, 6), (0, y1 - 3, 1.4), 520, 2.0, (.55, .74, 1.0))
    vain(o, (v,), [q for q in o.s.objects if q.type == "MESH" and not q.name.startswith(("ranta", "jaa", "vaara", "metsa", "Puut", "Ruov", "Rantak"))])
    DE._ei_heijastu(o)
    def kam(t, i):
        a = S_(t, o.t0 - .8, o.t1 + .8)
        return np.array([1.15 - .35 * a, y0 - 3.4 + 1.3 * a, 2.55 + .35 * a]), np.array([-.75, y1 + 14, 2.25 + .25 * a]), 26
    o.kamera(kam, None, keinu=.5)


def a02c(o):
    """Paisutus: pyörä rullaa jo, kun kuva alkaa, ja kiihtyy koko paisutuksen ajan. Polkaisu tahdin alkuun, lopussa puolinuotein: osuu A-kirjaimeen täydessä vauhdissa."""
    ilta(o)
    rannan(o, 14, 48)
    h = H.Ihminen("aikuinen", 1, asu="pyora", nimi="Kullervo")
    t = o.t
    u = np.clip((t - o.t0 - .35) / (o.t1 - o.t0 - .35), 0, 1)
    po = [tahti(x) for x in (18, 19, 20, 21, 22, 22.5, 23, 23.5, 24)]                   # polkaisut
    ph = M.pchip(po, np.arange(len(po)) * .5, np.linspace(t[0] - 1, t[-1] + 1, 24 * 8))
    ph = np.interp(t, np.linspace(t[0] - 1, t[-1] + 1, 24 * 8), M.gauss(ph, 5))
    th = 2 * np.pi * (ph - 1.0) + np.pi / 2
    s_ = (ph - ph[0]) * 2 * np.pi * A.R_PYORA * A.VALITYS                               # matka tulee kammesta: vauhti ja poljenta sopivat aina yhteen
    print("vauhti", np.round(np.gradient(s_, t)[[0, len(t) // 2, -1]], 1))
    X, su, no, ka = RA.reitti(33.8 - s_[-1], s_)
    m = A.Mitat(h.luut, h.pohja)
    ke = 1 - S_(u, .3, .9)
    e = A.Ajo(h.luut, t, th, s_, X, su, kallistus=.05 * np.sin(th) * ke, nousu=no, ohjaus=np.arctan(1.11 * ka) + .05 * np.sin(th + .6) * ke, seisoo=.75 * ke, kumara=.7, mitat=m)
    p = PY.Pyora(m)
    p.esita(o, e, o.ruudut)
    h.ajossa = True
    DE.nayttele(o, h, e, .3, True, 34)
    valaise(o, h, p, teho=1.1)
    b = [q for q in po if o.t0 - .1 < q < o.t1 + 1]
    jarvi(o, b, [float(np.interp(q, t, e.X[:, 0])) + 5 for q in b], hehku=1.1)
    k = _kehys(o, e, .5)
    def kam(q, i):
        a = S_(q, o.t0 - .3, o.t1 + .3)
        return k(i, [-1.35 + 1.0 * a, -1.55 - .75 * a, .30 + .16 * a]), k(i, [.10 + .06 * a, .25, .42 + .16 * a]), 30
    o.kamera(_irti(o, kam), None, keinu=1.0)


def vain(o, valot, kohteet):
    """Valo osuu vain näihin kappaleisiin (valaistuksen linkitys)."""
    c = bpy.data.collections.new("Valon kohteet")
    for q in kohteet:
        c.objects.link(q)
    for v in valot:
        v.light_linking.receiver_collection = c


def valaise(o, h, p, puoli=-1, teho=1.0):
    """Kulkee mukana ja osuu vain häneen ja pyörään: viileä taivaanvalo kameran puolelta ja lämmin reunavalo Kolin takaa."""
    a = DE.seuraa(o, h, (-1.6, 3.2 * puoli, 2.6), (0, 0, .9), 150 * teho, 2.6, (.60, .76, 1.0))
    b = DE.seuraa(o, h, (2.4, -3.4 * puoli, 2.4), (0, 0, 1.1), 190 * teho, .9, (1.0, .60, .32))
    vain(o, (a, b), [*h.osat, *p.osat])
    DE._ei_heijastu(o)


def _kehys(o, e, sile):
    """Kameran paikat ajajan omassa kehikossa: k(i, [eteen, vasemmalle, ylös]) -> piste maailmassa. Tien mutkat ja mäet kulkevat mukana."""
    X = e.X @ N.C.T
    n = len(X)
    u = np.linspace(0, 1, n)[:, None]
    lin = X[0] + (X[-1] - X[0]) * u                                                           # tasoitetaan vain poikkeama suorasta: seuranta ei jää jälkeen otoksen päissä
    P = lin + o.sile(X - lin, sile)
    a0 = e.suunta[:n]
    al = a0[0] + (a0[-1] - a0[0]) * u[:, 0]
    su = al + M.gauss(np.unwrap(a0) - al, 12)                                                 # Blenderissä kulkusuunta = (sin, -cos)
    f = np.stack([np.sin(su), -np.cos(su), 0 * su], 1)
    v = np.stack([-f[:, 1], f[:, 0], 0 * su], 1)

    def k(i, d):
        i = min(i, n - 1)
        return P[i] + f[i] * d[0] + v[i] * d[1] + np.array([0, 0, d[2]])
    return k


def raivaa(P, K_, sade=3.4, linja=1.9, hanta=None, kauas=11):
    """Poistaa puut, joiden läpi kamera kulkisi tai jotka peittäisivät hänet: reitti on aina vapaa."""
    d = K_ - P
    pit = np.linalg.norm(d[:, :2], axis=1, keepdims=True)
    T_ = P[:, None, :2] + (d[:, None, :2] * np.minimum(1, kauas / pit)[:, None]) * np.linspace(0, 1, 12 if kauas < 12 else 36)[None, :, None]
    if hanta is not None:                                                                     # ja koko väli kamerasta häneen
        T_ = np.concatenate([T_, P[:, None, :2] + (hanta[:, None, :2] - P[:, None, :2]) * np.linspace(0, 1, T_.shape[1])[None, :, None]])
    for ob in [q for q in bpy.context.scene.objects if q.name.startswith("Puut")]:
        me = ob.data
        n = len(me.vertices)
        c = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)[:, :2]
        a = np.min(np.linalg.norm(c[:, None] - P[None, ::4, :2], axis=2), 1)
        b = np.min(np.linalg.norm(c[:, None] - T_[::6].reshape(-1, 2)[None], axis=2), 1)
        pois = (a < sade) | (b < linja)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co.reshape(-1, 3)[pois, 2] = -500                                                     # maan alle, pois kuvasta
        me.vertices.foreach_set("co", co)
        me.update()


def runkorivi(o, P, ha, iskut, osuus=.40):
    """Männynrungot kameran ja hänen väliinsä: runko pyyhkäisee hänen editseen täsmälleen jokaisella iskulla."""
    obs = RA._puumallit("pine_tree_01", r"^pine_tree_01_[a-z]_LOD1$")
    for q in obs:
        h = max(c[2] for c in q.bound_box)
        for v in q.data.vertices:
            v.co /= h
    f = lambda A, t: np.array([np.interp(t, o.t[:len(A)], A[:, j]) for j in range(3)])
    pp = np.array([f(P, t) + (f(ha, t) - f(P, t)) * osuus for t in iskut])
    pp[:, 2] = RA.korkeus(pp[:, 0], pp[:, 1])[0] - .12
    r = np.random.default_rng(6)
    RA.instanssit("Runkorivi", pp, r.uniform(15, 18, len(pp)), r.uniform(0, 6.28, len(pp)), obs, .012)


def _irti(o, kam, vara=.30, e=None, rungot=None, **k):
    """Kamera ei voi upota penkkaan: korkeus on aina vähintään vara maan yläpuolella, ja nosto on pehmeä."""
    R = [kam(t, i) for i, t in enumerate(o.t)]
    P = np.array([r[0] for r in R])
    nosto = np.maximum(0, RA.korkeus(P[:, 0], P[:, 1])[0] + vara - P[:, 2])
    lev = 9
    nosto = np.array([nosto[max(0, i - lev):i + lev + 1].max() for i in range(len(nosto))])
    nosto = M.gauss(nosto, 5) if len(nosto) > 12 else nosto
    ha = None if e is None else e.X[:len(P)] @ N.C.T
    raivaa(P, np.array([r[1] for r in R]), hanta=ha, **k)
    if rungot is not None:
        runkorivi(o, P, ha, rungot)
    return lambda t, i: (P[i] + np.array([0, 0, nosto[i]]), R[i][1], R[i][2])


def _iskut(o, a=-1.5, b=1.5):
    return [q for q in puolinuotit(o.t0 + a, o.t1 + b)]


def _jatkuu(o, x_alku=33.8):
    """Paikka tiellä otoksen alussa, kun ajo on jatkunut A_jousista asti samaa tahtia."""
    return x_alku + A.matka(o.t0) - A.matka(T("A_jouset"))


ILO = lambda o, a=.6: (lambda t: {"vakava": .3 * (1 - S_(t, o.t0, o.t1)), "ilo": a * S_(t, o.t0 + .4, o.t1 - .3)})


def a03(o):
    """A_jouset: matka lähtee täydellä äänellä. Maan puolelta järvelle; jokaisella polkaisulla railo ulapalle."""
    b = _iskut(o)
    ilta(o)
    rannan(o, 20, 72, raja=9.0)
    h, e, p, v = pyoraile(o, 33.8, b, kumara=.55, ilme=lambda t: {"vakava": .5})
    valaise(o, h, p)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    jarvi(o, b, [ox(t) + 7 for t in b], hehku=2.0)
    k = _kehys(o, e, .8)
    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [1.9 - 3.0 * a, -4.9 - .7 * a, 1.55 + .45 * a]), k(i, [.75 - .6 * a, 2.0, .98 - .05 * a]), 28
    o.kamera(_irti(o, kam), None, keinu=1.0)


def a04(o):
    """A_kaari: edestä. Kasvot, kädet tangossa ja lamppu, joka palaa vauhdista. Suru väistyy: hän melkein hymyilee."""
    b = _iskut(o)
    ilta(o)
    x0 = _jatkuu(o)
    rannan(o, x0 - 14, x0 + 34)
    h, e, p, v = pyoraile(o, x0, b, tarkkuus=2, kumara=.45, ilme=ILO(o, .55), katso=None)
    valaise(o, h, p, teho=1.0)
    ed = DE.seuraa(o, h, (3.6, -.6, 2.4), (0, 0, 1.4), 90, 1.6, (.66, .80, 1.0))
    vain(o, (ed,), [*h.osat, *p.osat])
    DE._ei_heijastu(o)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    jarvi(o, b, [ox(t) - 6 for t in b])
    k = _kehys(o, e, .7)
    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [3.3 - .5 * a, -1.25 + .55 * a, 1.42 + .08 * a]), k(i, [0, .12, 1.30 + .10 * a]), 40
    o.kamera(_irti(o, kam), 2.8, lambda t, i: h.P["head"][i] + np.array([.1, 0, .04]), keinu=1.0)


def a05(o):
    """Hengähdys ja syöksy: mäen päältä alas. Kampi seisoo, pyörät laulavat, railo juoksee järvellä kilpaa hänen kanssaan."""
    ilta(o)
    rannan(o, 160, 232)
    h = None
    v0 = float((A.matka(o.t0) - A.matka(o.t0 - 1)))                                             # sama vauhti kuin edellisessä kuvassa, sitten mäki vie
    vau = lambda t: v0 + 3.6 * S_(t, T("A_syoksy") - .1, o.t1 + .4)
    h, e, p, v = pyoraile(o, 172, _iskut(o), nopeus=vau, kumara=1.0, tarkkuus=1, ilme=ILO(o, .8))
    valaise(o, h, p, teho=1.5)
    ta = DE.seuraa(o, h, (-4.0, -2.4, 2.4), (0, 0, 1.0), 260, 1.8, (.62, .78, 1.0))
    vain(o, (ta,), [*h.osat, *p.osat])
    DE._ei_heijastu(o)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    b = [T("A_syoksy") + .12 * i for i in range(10)]
    jarvi(o, b, [ox(q) + 9 + 2.0 * i for i, q in enumerate(b)], hehku=1.6, x0=100, x1=420)
    k = _kehys(o, e, .5)
    def kam(t, i):
        a = S_(t, o.t0 - .2, o.t1 + .3)
        return k(i, [-3.9 + .7 * a, -1.75, .42 + .12 * a]), k(i, [1.3, .75, .98]), 25
    o.kamera(_irti(o, kam), None, keinu=1.6)


def a06(o):
    """Teeman jatko: lähikuva kammesta, ketjusta ja sinisistä sukista. Jokainen iskun sävel on yksi polkaisu."""
    b = _iskut(o)
    ilta(o)
    rannan(o, 214, 262)
    h, e, p, v = pyoraile(o, 228, b, kumara=.6)
    valaise(o, h, p, teho=1.2)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    jarvi(o, b, [ox(t) + 4 for t in b], x0=150, x1=420)
    k = _kehys(o, e, .3)
    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .3)
        return k(i, [.62 - .95 * a, -1.50 - .15 * a, .52 + .06 * a]), k(i, [.02 - .10 * a, .10, .40 + .04 * a]), 34
    o.kamera(_irti(o, kam), 4.0, lambda t, i: k(i, [0, -.10, .35]), keinu=.7)


def a06b(o):
    """Toinen juoksu ylös: katse nousee polkimista kasvoihin. Hän ajaa kilpaa valon kanssa ja hymyilee."""
    b = _iskut(o)
    ilta(o)
    x0 = 228 + A.matka(o.t0) - A.matka(tahti(32))
    rannan(o, x0 - 16, x0 + 40)
    h, e, p, v = pyoraile(o, x0, b, tarkkuus=2, kumara=.6, ilme=ILO(o, .7))
    valaise(o, h, p, teho=.8)
    ed = DE.seuraa(o, h, (3.0, -2.2, 2.2), (0, 0, 1.4), 30, 1.6, (.66, .80, 1.0))
    vain(o, (ed,), [*h.osat, *p.osat])
    DE._ei_heijastu(o)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    jarvi(o, b, [ox(t) + 9 for t in b], x0=150, x1=480, hehku=1.6)
    k = _kehys(o, e, .6)
    def kam(t, i):
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return k(i, [1.55 - .55 * a, -2.35 - .15 * a, 1.50 + .08 * a]), k(i, [.22 + .04 * a, .2, 1.30 + .04 * a]), 42
    o.kamera(_irti(o, kam), 3.2, lambda t, i: h.P["head"][i] + np.array([.08, -.05, .03]), keinu=.7)


def a07(o):
    """Basso askeltaa: hän nousee polkimille. Metsän reunasta puiden läpi, vauhti kasvaa."""
    b = _iskut(o)
    ilta(o)
    rannan(o, 248, 330, raja=6.4)
    n1 = S_(o.t, o.t0 + .4, o.t0 + 1.4)
    h, e, p, v = pyoraile(o, 262, b, kumara=.8, seisoo=n1, ilme=lambda t: {"ilo": .45, "vakava": .3})
    valaise(o, h, p, teho=1.3)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    jarvi(o, b, [ox(t) + 8 for t in b], x0=200, x1=480, hehku=1.6)
    k = _kehys(o, e, .9)
    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return k(i, [2.6 - 4.6 * a, -8.4 + .5 * a, 1.55 + .35 * a]), k(i, [.7 - 1.0 * a, 2.0, 1.10]), 46
    tahdit = [x for m_ in range(20, 80) for x in [tahti(m_)] if o.t0 + .3 < x < o.t1 - .1]              # tahdin ykköset
    o.kamera(_irti(o, kam, e=e, rungot=tahdit), None, keinu=.8)


def a08(o):
    """Huippu ja lasku samassa katkeamattomassa kuvassa: ylämäki harjun laelle, kamera nousee hänen ylitseen, ja koko järvi näkyy: jokainen railo, jonka hän on jättänyt. Kun ylä-äänet sammuvat, kamera jatkaa nousuaan ja kääntyy alas, ilta pimenee, ja lopulta näkyy vain hänen lamppunsa: yksi valopiste mustassa. Siitä kartta alkaa (saumat.s02)."""
    b = _iskut(o)
    w = ilta(o)
    tl, ts = T("huippu_laskee"), T("silta")
    rannan(o, 318, 452, tark=.13)
    n1 = 1 - S_(o.t, T("teema_huippu") - .3, T("teema_huippu") + .8)
    h, e, p, v = pyoraile(o, 336, b, kumara=.7, seisoo=.85 * n1, ilme=lambda t: {"ilo": .7}, tarkkuus=1)
    valaise(o, h, p, teho=1.4)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    vanhat = [o.t0 - 5.5 + .1 * i for i in range(13)]                                      # matkan aikana syntyneet railot ovat jo jäässä
    ra = jarvi(o, vanhat + b, [150 + 14.5 * i for i in range(13)] + [ox(t) + 6 for t in b], x0=20, x1=640, hehku=2.2)
    k = _kehys(o, e, 1.2)
    tu = T("teema_huippu")
    # ilta sammuu ylä-äänten mukana; viimeisenä hänen lamppunsa
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    teho, au = bg.inputs[1].default_value, bpy.data.objects["Kajo"].data
    kajo = au.energy
    muut = [(q.data, q.data.energy) for q in o.s.objects if q.type == "LIGHT" and q.data.type == "AREA"]
    kiilat = [(q.data, q.data.energy) for q in o.s.objects if q.type == "LIGHT" and q.data.type == "SPOT"]
    piste = _valopiste(o, e.X @ N.C.T, lambda t: float(S_(t, ts - .95, ts - .15)))

    def hiipuu(t, i):
        x = float(1 - S_(t, tl + .5, ts - .30))
        bg.inputs[1].default_value, au.energy = teho * x, kajo * x
        DE._saada(ra, "hehkuteho", 2.2 * x)
        for d, q in muut:
            d.energy = q * x
        for d, q in kiilat:
            d.energy = q * float(1 - S_(t, ts - 1.1, ts - .25))
    o.joka(hiipuu)

    def kam(t, i):
        a = S_(t, o.t0 + .4, tu + 2.6)
        c = float(S_(t, tl - 1.0, ts + .10))                                                  # toinen nousu alkaa ennen kuin ensimmäinen on pysähtynyt
        C = k(i, [-3.6 - 8.5 * a - 3.0 * c, -2.2 - 5.6 * a - 1.8 * c, 1.25 + 5.0 * a + 12.0 * c])
        X = e.X[min(i, len(e.X) - 1)] @ N.C.T
        d = X - C
        r = float(np.hypot(*d[:2]))
        ku = math.atan2(-d[2], r) - math.atan(.142 * 18 / 27 / 2)                              # lopussa valopiste on samassa kohdassa kuvaa kuin kartan ensimmäisessä ruudussa
        K1 = np.array([*(C[:2] + d[:2] / r * (-d[2] / math.tan(ku))), X[2]])
        K0 = k(i, [5.0 + 21 * a, 7.0 + 34 * a, .95 - .7 * a])
        s0, s1 = (q - C for q in (K0, K1))
        s0, s1 = s0 / np.linalg.norm(s0), s1 / np.linalg.norm(s1)
        g = math.acos(float(np.clip(s0 @ s1, -1, 1)))
        s = (math.sin((1 - c) * g) * s0 + math.sin(c * g) * s1) / max(math.sin(g), 1e-6)       # katse kääntyy alas tasaisella kaarella
        return C, C + 20 * s, 25 + 2 * c
    o.kamera(_irti(o, kam, e=e, kauas=60, linja=4.5), None, keinu=.6)                         # huipulla järvi näkyy vapaana


def _valopiste(o, X, voima):
    """Hänen valonsa kaukaa: sama piste kuin kartalla (saumat.Reitti)."""
    import pinta as PP
    from solmut import uusi
    m, s, ul = uusi("Piste")
    s.t.links.new(s.n("ShaderNodeEmission", {"Color": (1.0, .84, .62), "Strength": 26.0}).outputs[0], ul.inputs[0])
    me = bpy.data.meshes.new("Piste")
    me.vertices.add(1)
    me.attributes.new("koko", "FLOAT", "POINT")
    ob = bpy.data.objects.new("Piste", me)
    o.s.collection.objects.link(ob)
    PP.pallot(ob, m)
    ob.visible_diffuse = ob.visible_glossy = False

    def f(t, i):
        p, v = X[min(i, len(X) - 1)] + [0, 0, .9], voima(t)
        ob.hide_render = v < .02
        me.vertices.foreach_set("co", p.astype(np.float32))
        me.attributes["koko"].data.foreach_set("value", np.array([max(.05, .0042 * np.linalg.norm(p - np.array(o.kam.location))) * v], np.float32))
        me.update(); ob.update_tag()
    o.joka(f)
    return ob


LISTA = [("a00", -HILJAA, a00), ("a01", SAVEL, a01), ("a02", T("teema_oboet"), a02), ("a02b", PAINOT[1], a02b), ("a02c", T("puhallinpaisutus"), a02c), ("a03", T("A_jouset"), a03), ("a04", T("A_kaari"), a04),
         ("a05", T("A_hengahdys"), a05), ("a06", tahti(32), a06), ("a06b", tahti(35), a06b), ("a07", T("basso_askeltaa") - .05, a07), ("a08", T("huippu_nousu"), a08)]
LOPPU = T("silta")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
