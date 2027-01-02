"""Aalto 4 alkaa, 7:18-8:08: bussimatka kotiin. Aamu harjulla ja bussissa: hän piirtää huuruiseen lasiin saman talon kuin pysäkillä, päivä kuluu kartalla, ja perille tullaan illalla.
Sisällä hahmo ei liiku, vaan maisema kulkee (Maisema); ulkona liikkuu bussi."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

import alku as AL
import askel as AS
import demo as DE
import hahmo as H
import harju as HA
import harju_maa as HM
import huurulasi as HL
import kotipiha as KO
import liike as M
import metsa as ME
import nayttamo as N
import paikat as Q
import pysakki as PY
import saumat as SA
import talo as TA
from harju import S_, keho
from otos import T, tahti
from solmut import S

PI = math.pi
VIIVAT = [tahti(342 + j) for j in range(11)]                                           # kymmenen viivaa, yksi tahtia kohti


def mies(o, tarkkuus=1):
    return H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")


def _harjulla(o, v, y0, lahi, kiellot=(), kirkkaus=.55, **k):
    """Bussi harjutiellä aamuauringossa. Palauttaa (maa, paikka(t) -> (x, y, z), suunta(y))."""
    HM.aamu(o, **k)
    o.valotus += kirkkaus                                                                   # vastavaloon ajetaan: varjojen on silti elettävä
    maa, P, m = HM.harju(o, lahi=lahi, kaista=(-20, 330), alue=(-70, 70, -30, 460), pysakki=False, tuuli=.05, kiellot=kiellot)
    y = lambda t: y0 + v * (t - o.t0)
    su = lambda q: math.atan2(1.0, float(maa.kaista(q + 3) - maa.kaista(q - 3)) / 6)
    pa = lambda t: (float(maa.kaista(y(t))) + 1.55, y(t), float(maa.tie_z(y(t))))
    return maa, pa, su


def p01(o):
    """Teema palaa täydellä painolla: kamera ajaa bussin perässä harjutietä, aurinko välähtää petäjien välistä ja märkä tie hohtaa. Hän on ainoa matkustaja."""
    maa, pa, su = _harjulla(o, 15.0, 34.0, (-7, 9, 16, 60), kirkkaus=1.25)
    PY.Bussi(o, lambda t: (*pa(t), su(pa(t)[1])), maa=maa, poly=.35)
    DE._ei_heijastu(o)

    def kam(t, i):
        x, y, z = pa(t)
        u = float(S_(t, o.t0, o.t1))
        yk = y - 15.5 + 5.0 * u                                                       # ottaa bussia kiinni jousten mukana
        return np.array([float(maa.kaista(yk)) - 1.9 - .5 * u, yk, float(maa.tie_z(yk)) + 1.55 + .5 * u]), np.array([float(maa.kaista(y + 12)) + .1, y + 12, z + 1.9]), 27
    o.kamera(kam, None, keinu=.8)


def p01b(o):
    """Teeman kaari: kamera nousee latvojen yli ja seuraa bussia. Kapea harju kahden veden välissä, ja koko selkä hohtaa auringossa."""
    maa, pa, su = _harjulla(o, 17.0, 60.0, (-6, 8, -5, 6), usva=1 / 4200.0, kirkkaus=.90)
    PY.Bussi(o, lambda t: (*pa(t), su(pa(t)[1])), maa=None, poly=0)

    def kam(t, i):
        x, y, z = pa(t)
        u = float(S_(t, o.t0 - .4, o.t1 + .6))
        return np.array([x - 6 - 6 * u, y - 44 - 9 * u, 25 + 12 * u]), np.array([x - 2.0, y + 32 + 8 * u, 0.0]), 22
    o.kamera(kam, None, keinu=.3)


class Jarvenranta:
    """Järvi bussin ikkunoista valon asettamisen jälkeen: sulavaa jäätä molemmin puolin, vastaranta, ja rannan petäjät kulkevat ohi. vauhti m/s, puolet: millä puolilla bussia petäjiä on (y-suunta), metsa: oikealla on metsänreuna eikä järveä."""
    def __init__(self, o, vauhti=13.0, siemen=5, puolet=(1,), metsa=False, lumi=(.42, .46, .54), auringon_tie=None):
        m = HM.m_jaa()
        aj = lambda X, Y_: dict(ranta=np.full(X.shape, 60.0))
        HM._ruudukko("jarvi_lahi", np.arange(-120, 400, 2.0), np.arange(9, 300, 2.0), -1.7, m, aj)
        HM._ruudukko("jarvi_kauka", np.arange(-3000, 5001, 40.0), np.arange(-3000, 5001, 40.0), -1.75, m, aj, (-118, 398, 9, 298))
        Q.taso("penkka", -120, 400, -70 if metsa else -14, 9.5, -.42, Q.m_yks("Penkan lumi", lumi, .85))
        if metsa:                                                                              # oikealla puolella on metsänreuna: tumma tausta, jota vasten huuru ja piirros erottuvat
            r_ = np.random.default_rng(2)
            X = np.linspace(-120, 400, 3600)
            k = 6.2 + 1.3 * np.sin(X * .21) + .9 * np.sin(X * .067 + 1) - 3.4 * np.abs((X * .55 + .35 * np.sin(X * 1.3)) % 1 - .5) + r_.uniform(0, .5, 3600)
            V = np.vstack([np.column_stack([X, 0 * X - 46, 0 * X - 1]), np.column_stack([X, 0 * X - 46, k])])
            i = np.arange(3599)
            q = Q.verkko("metsanreuna", V, np.stack([i, i + 1, i + 3601, i + 3600], 1), N.aine("Metsanreuna", (.016, .017, .018), 1.0))
            o.joka(lambda t, i, q=q: setattr(q, "location", (-vauhti * (t - o.t0), 0, 0)))
        r = np.random.default_rng(siemen)
        a = np.linspace(-.6, PI + .6, 2600) if -1 not in puolet else np.linspace(-PI, PI, 4400)
        k = 11 + 5 * np.sin(a * 9 + 1) + 3 * np.sin(a * 23) + r.uniform(0, 3.4, len(a))
        V = np.vstack([np.column_stack([1150 * np.cos(a), 1150 * np.sin(a), 0 * a - 2]), np.column_stack([1150 * np.cos(a), 1150 * np.sin(a), k])])
        i, n = np.arange(len(a) - 1), len(a)
        Q.verkko("vastaranta", V, np.stack([i, i + 1, i + n + 1, i + n], 1), N.aine("Vastaranta", (.030, .026, .030), 1.0))
        P = np.concatenate([np.column_stack([np.arange(17) * 15.0 - 40 + r.uniform(-5, 5, 17), q * (6.5 + r.exponential(1.6, 17)), np.full(17, -.5), r.uniform(.5, .8, 17)]) for q in puolet])
        if auringon_tie is not None:                                                       # aurinko näkyy kuvassa: puu, joka kulkisi sen editse, sammuttaisi häikäisyn yhden ruudun ajaksi (elokuva/valke.py)
            ylitys = o.t0 + (P[:, 0] - P[:, 1] / math.tan(auringon_tie)) / vauhti
            P = P[(ylitys < o.t0 - .5) | (ylitys > o.t1 + .5)]
        q = HM.istuta(P, 2, siemen)
        for b in ([q] if hasattr(q, "location") else list(q)):
            for c in (b, *b.children_recursive):
                c.visible_shadow = False                                                   # ohi kulkeva runko ei katkaise auringon valoa: kasvot ja huuru välkkyivät yhden ruudun ajan
            a_ = tuple(b.location)
            o.joka(lambda t, i, b=b, a_=a_: setattr(b, "location", (a_[0] - vauhti * (t - o.t0), a_[1], a_[2])))


def aamujarvi(o, suunta=.62, korkeus=3.0, valotus=-.45, puolet=(1,), aurinko_kuvassa=False):
    """Sama aamu kuin pysäkillä (v01b) ja harjutiellä (p01): matala kultainen aurinko järven yllä. suunta = auringon suunta ajosuunnasta vasemmalle (rad)."""
    a = HM.aamu(o, korkeus=korkeus, aurinko=1.5, suunta=suunta - PI / 2, valotus=valotus, usva=1 / 5200.0, taivas=.34)
    Jarvenranta(o, puolet=puolet, metsa=-1 in puolet, lumi=(.82, .58, .40) if -1 in puolet else (.72, .60, .50), auringon_tie=suunta if aurinko_kuvassa else None)
    return a


def iltajarvi(o, suunta=.72, valotus=1.0):
    """Aurinko on juuri laskenut: syvä sininen taivas niin kuin perillä (p05), ja vastarannan yllä kapea tumma puna, joka peilautuu järveen."""
    HM.yo(o, usva=1 / 2600.0, kuu=.35, taivas=1.3, valotus=valotus)
    t = o.s.world.node_tree
    s = S(t)
    d = s.n("ShaderNodeTexCoord", ulos="Generated")
    z = s.m("ABSOLUTE", s.n("ShaderNodeSeparateXYZ", {"Vector": d}, "Z"))
    c = s.m("MAXIMUM", s.v("DOT_PRODUCT", d, (math.cos(suunta), math.sin(suunta), 0)), 0)
    g = s.m("MULTIPLY", s.m("EXPONENT", s.m("DIVIDE", z, -.030)), s.m("ADD", .22, s.m("MULTIPLY", s.m("POWER", c, 5), .78)))
    for b in [n for n in t.nodes if n.type == "BACKGROUND"]:
        p = b.inputs["Color"]
        s.kiinni(p, s.v("ADD", p.links[0].from_socket, s.v("SCALE", PUNA, sk=g)))
    Jarvenranta(o)


PUNA = (.85, .115, .035)                                                               # iltaruskon viimeinen juova


def sylissa(e):
    """Kädet lepäävät omilla reisillään vielä senkin jälkeen, kun ylävartalo on kääntynyt ikkunaan."""
    P, y = e.P(), np.array([0, 1.0, 0])
    ete = (P["lowerleg01.R"] - P["upperleg01.R"])[0] * [1, 0, 1]
    ete /= np.linalg.norm(ete)
    siv = np.cross(y, ete)                                                               # hänen vasemmalleen
    r, po = P["upperleg01.R"], P["lowerleg01.R"]                                          # sama ote kuin pysäkin penkillä (pysakki.istuu): kämmen lepää reiden pintaa pitkin. Vaakasuora käsi leijui polven yllä (28.12.2026)
    u = (po - r).mean(0)
    u /= np.linalg.norm(u)
    nv = y - u * (y @ u) + siv * .12
    nv /= np.linalg.norm(nv)
    e.ote("R", "kammen", r + (po - r) * .74 + nv * .129 - siv * .004, nv, sormet=u + siv * .16, nojaa=True, kourat=.16, kyynar=-siv * .32 - y * .92 - ete * .25)
    f = e.G["wrist.L"][0] @ (e.luut["finger3-1.L"]["paa"] - e.luut["wrist.L"]["paa"]) * [1, 0, 1]
    e.kasi("L", P["wrist.L"] - y * .018, 1.0, kammen=(f, -y))                              # housujen oikeasta pinnasta mitattuna käsi jäi 5 cm ilmaan (29.12.2026)


def p02(o):
    """Toinen lause, basso askeltaa: ulkoa ikkunan läpi, sama aamu. Hänen kasvonsa huuruisen lasin takana, rannan puut kulkevat heijastuksena yli. Hän piirtää saman talon kuin pysäkillä, viiva tahtia kohti."""
    aamujarvi(o, puolet=(1, -1), valotus=.15)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.06, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.80, piirros=vi, sakeus=.0), sisa=2.2, teksti=("7", ""))
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus)
    s = HL.Osoittava(h, bus.lasi)
    pa = lambda t: float(S_(t, o.t0 - .2, VIIVAT[0]))
    s.luonnollinen(o, e, paino=pa)
    q = o.sile(s.aseta(o, e, paino=pa), .25)
    al = VIIVAT[0] + .15 * (VIIVAT[1] - VIIVAT[0])
    w = S_(o.t, o.t0 + .2 * (al - o.t0), al + .5 * (VIIVAT[1] - VIIVAT[0]))[:, None]         # ensin hän katsoo ulos, sitten sormeaan: kasvot näkyvät heti
    koh = PY._kohde(bus.lasi.M((.12, 2.4, .02))) * (1 - w) + np.array([PY._kohde(p + [0, 0, .05]) for p in q]) * w
    e.katso(koh, .75)
    e.katse(koh, .9)
    DE.nayttele(o, h, e, .3, kangas=False)
    s.sormet(o, e)
    print("SORMI virhe", s.virhe)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .6, "ilo": .15})
    v = N.valo(o.s, tuple(bus.lasi.M((-.35, 1.3, .10))), tuple(bus.lasi.M((-.05, -.35, 0))), 14, .6, (1.0, .84, .66), "Ulkovalo")
    AL.vain(o, (v,), h.osat)                                                             # aamun valo osuu kasvoihin ja käteen silmien korkeudelta, ei huuruun
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k0, k1, g = bus.lasi.M((.10, 1.05, .0)), bus.lasi.M((-.02, .86, -.03)), bus.lasi.M((-.10, 0, -.01))
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1), g, 34), 5.6, lambda t, i: bus.lasi.M((-.05, -.05, 0)), keinu=.35)


def p02b(o):
    """Viulut kuiskaavat: sisältä. Aamuaurinko paistaa järven yli, piirros on melkein valmis, ja maisema kulkee sen läpi. Käsi laskee syliin."""
    aamujarvi(o, puolet=(1, -1), valotus=.15)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.02, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.80, piirros=vi, sakeus=.0), sisa=2.0, teksti=("7", ""))
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.60)
    sylissa(e)
    HL.piirtaa(o, h, e, bus.lasi, paino=lambda t: float(1 - S_(t, VIIVAT[-1] + .1, VIIVAT[-1] + 1.0)))
    v = N.valo(o.s, tuple(bus.lasi.M((-.35, 1.3, .10))), tuple(bus.lasi.M((-.05, -.35, 0))), 12, .6, (1.0, .84, .66), "Ulkovalo")
    AL.vain(o, (v,), h.osat)
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k, g = bus.lasi.M((.44, .74, .10)), bus.lasi.M((-.06, -.06, .02))                     # ulkoa viistosta: hiha ei peitä kasvoja
    o.kamera(lambda t, i: (k + (g - k) * .12 * S_(t, o.t0, o.t1), g, 33), 5.6, lambda t, i: bus.lasi.M((0, 0, 0)), keinu=.4)


def p03(o):
    """Paisutus: sisällä. Hän on ainoa matkustaja, piirros on jo haihtumassa, ja aamuaurinko on järven yllä. Hän katsoo talostaan ikkunan taakse, ja kamera perääntyy käytävää pitkin musiikin kasvaessa. Näytössä on vain linja: määränpäätä ei kerrota ennen kuin ollaan perillä (Niko 27.12.2026)."""
    aamujarvi(o, aurinko_kuvassa=True)
    vi = HL.talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.2, 8), HL.talo_kulmat((.10, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.9, piirros=vi), stop=0.0, teksti=("7 ÄIJÖLÄ", "07:20"), sisa=1.7, muut_huuru=.16)
    h = mies(o, 1)
    q = Q.laatikot("s_matto", [(1.45, .80, bus.LATTIA + .004)], [(1.1, .80, .006)], N.aine("Lattiamatto", (.006, .006, .007), .9))      # aurinko osuu lattiaan penkkien raossa: kirkas läikkä veisi katseen
    q.parent = bus.isa
    v = N.valo(o.s, tuple(bus.M((-1.0, -.5, 2.1))), tuple(bus.M((0, .9, 1.35))), 16, .7, (1.0, .84, .66), "Aamun kajo")
    AL.vain(o, (v,), h.osat)                                                             # vastavalossa hiukset ja paita pysyvät väreissään
    v.visible_glossy = False
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.45)
    sylissa(e)
    n = S_(o.t, o.t0 + .9, o.t0 + 2.2)[:, None]
    ka = PY._kohde(bus.lasi.M((.2, 2.0, -.05))) * (1 - n) + PY._kohde(bus.lasi.M((2.6, 6.0, .10))) * n
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .12, kangas=False)
    k, g = bus.M((-.55, -.80, 1.66)), bus.M((.62, .42, 1.42))
    u = lambda t: float(S_(t, o.t0 - 1.0, o.t1 + .4))
    o.kamera(lambda t, i: (k - (g - k) * [.62, .10, 0] * u(t), g, 27), 5.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


def _kartalla(o):
    """Kotimatka kartalla (p03b ja p04 ovat sama kuva ja sama rata). Täsmälleen sama musta kartta kuin 1:24:ssä (SA.s02): turkoosit käyrät, kultainen reitti, ei järveä eikä päivää. Ajan kulun kertovat vain tähdet, jotka täyttävät koko taivaan ja kiertävät.
    Niko 27.12.2026: "korkeuskäyrällä, joka on samannäköinen kuin ne aikaisemmat korkeuskäyrät, plus nuo tähdet, niin se tarkoittaa sitä, että aika kuluu"."""
    o.valotus = .1
    SA.musta(o)
    tl = T("lautanen_3")
    with SA.kotikartta():
        k = SA.Kartta(o, **SA.KARTTA_KOTI)
        SA.kartan_jatke(k)
        SA.Reitti(o, SA.kotimatkalla, alku=SA.kotialku(), helmet=SA.kotihelmet())
        SA.Tahtikaaret(o, SA.kotikierto, lambda t: .55 + .45 * float(S_(t, tl + 1.0, T("laajennus"))), SA.NAPA, n=2300, suunta=1, R=50000.0, ranta=(-.060, -.055), teho=.85, pisin=.80, kansi=.55, napatahti=True)
        o.joka(lambda t, i: DE._saada(k.m, "teho", SA.kotivalo(t) + 3.0 * math.exp(-max(t - tl, 0) / .5)))      # käyrät välähtävät lautasella, johon leikataan
        C, K, mm = SA.kotilento()(o)
    o.kamera(lambda t, i: (C[i], K[i], mm[i]), None, keinu=0)


def p03b(o):
    """Lautanen, teeman huippu: suora leikkaus karttaan niin kuin 1:24:ssä. Valopiste on matkalla, ja koko taivas on täynnä tähtiä."""
    _kartalla(o)


def p04(o):
    """Laajennus, sama siltateema kuin alussa mutta leveänä: tähdet kiertävät Pohjantähteä ympyröinä myötäpäivään: nousevat vasemmalta ja laskevat oikealle, ja aika kuluu. Kun teema laskeutuu, on ilta ja ollaan taas bussissa (p04b)."""
    _kartalla(o)


def _seisomatila(bus, a=-1.1, b=1.35):
    """Keskioven kohdalla ei ole istuimia eikä lasissa kuuraa: katse kulkee bussin läpi piirrokseen."""
    for q in bus.osat:
        q.hide_render = q.name == "b_tanko3"                                                 # tanko ei jää piirroksen eteen
        if q.name.startswith(("b_istuimet", "b_nojat", "b_istuinjalat")):
            me = q.data
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if a < v.co.x < b], context="VERTS")
            bm.to_mesh(me)
            bm.free()
    t = bpy.data.materials["Bussin kori"].node_tree
    for n in [n for n in t.nodes if n.type == "BSDF_TRANSLUCENT"]:
        mx = n.outputs[0].links[0].to_node
        t.links.remove(mx.inputs[0].links[0])
        mx.inputs[0].default_value = 0
        kir = mx.inputs[1].links[0].from_node                                                 # tummennettu lasi kirkkaaksi: rannan talo näkyy kahden ikkunan läpi
        ti = next(q for q in (kir.inputs[1], kir.inputs[2]) if q.links[0].from_node.type == "BSDF_TRANSPARENT").links[0].from_node
        for q in list(ti.inputs[0].links):
            t.links.remove(q)
        ti.inputs[0].default_value = (.90, .94, .95, 1)


class Kotiranta(HM.Harju):
    """Harju, mutta talon pihassa ja sen metsässä on yhtenäinen hanki niin kuin kotipihalla. hanki = [(x, y, säde)]."""
    hanki = ()

    def lumi(self, x, y, d=None):
        l = super().lumi(x, y, d)
        for a, b, r in self.hanki:
            l = np.maximum(l, .97 * (1 - S_(np.hypot(np.asarray(x, float) - a, np.asarray(y, float) - b), .72 * r, r)))
        return l


def _paksu_katto(ta, kerroin=1.9):
    """Katon lumi yhtä paksuna kuin kotipihalla: se kasvaa kohtisuoraan lapetta vasten, reunat pysyvät kiinni."""
    c, q = math.cos(TA.KALT), math.sin(TA.KALT)
    for ob, taka in ((ta.kattolumi, False), (ta.takalumi, True)):
        V = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        y = TA.SYV - V[:, 1] if taka else V[:, 1]
        h = (V[:, 2] - TA.RAY_Z) * c - (y + TA.ULKO) * q
        lisa = np.maximum(h, 0) * (kerroin - 1)
        V[:, 1] += lisa * q * (1 if taka else -1)
        V[:, 2] += lisa * c
        ob.data.vertices.foreach_set("co", V.ravel())
        ob.data.update()


def _kotikuuset(o, maa, C, G):
    """Kotipihan lumiset kuuset tieltä nähtynä: tiheä metsä talon takana (kuvassa oikealla) ja muutama päädyn vieressä. Talo ja pala järveä jäävät näkyviin."""
    lin = [(C, G + d, 4.6) for d in ((0, -3), (0, 0), (0, 3))]
    P = ME.kuuset(maa, alue=(-38.5, -17, 15, 74), tiheys=.16, siemen=6, vapaa=1.0, kiellot=[(*G, 9.5)], linjat=lin, lisat=[(-35.0, 18.5, 11.5), (-31.5, 20.5, 12.5), (-27.0, 21.5, 11.0), (-37.0, 22.0, 13.0), (-33.0, -.5, 11.0), (-36.0, 2.6, 9.5), (-28.5, -4.5, 12.5), (-37.0, -3.0, 12.0)])
    P = P[maa.ranta(P[:, 0], P[:, 1]) > 1.5]
    ME.ei_pudotusta(o, maa, P)


ISOT = dict(A="..XXXX.. .XX..XX. XX....XX XX....XX XXXXXXXX XXXXXXXX XX....XX XX....XX XX....XX", O="..XXXX.. .XX..XX. XX....XX XX....XX XX....XX XX....XX XX....XX .XX..XX. ..XXXX..", I="XX " * 9,
            J="......XX ......XX ......XX ......XX ......XX XX....XX XX....XX .XX..XX. ..XXXX..", L="XX...... " * 7 + "XXXXXXXX XXXXXXXX")


def _seuraava(bus, ts):
    """Näytön toinen sivu: SEURAAVA pienellä ja himmeämpänä, ÄIJÖLÄ isona. Pisteet ovat irti kirjaimesta, joten Ä ja Ö lukevat kaukaakin."""
    A, x = np.zeros((bus.RIV, bus.SAR), np.float32), 3
    p = PY.pisteet("SEURAAVA")
    A[0:7, 3:3 + p.shape[1]] = .26 * p
    for c in "ÄIJÖLÄ":
        k = np.array([[q == "X" for q in r] for r in ISOT[{"Ä": "A", "Ö": "O"}.get(c, c)].split()], np.float32)
        A[11:20, x:x + k.shape[1]] = k
        if c in "ÄÖ":
            A[8:10, x + 1:x + 3] = A[8:10, x + 5:x + 7] = 1
        x += k.shape[1] + 2
    vanha = bus.taulu.sis
    bus.taulu.sis = lambda t: A if t >= ts else vanha(t)


def _naytto_lahemmas(bus, dx):
    """Näyttö roikkuu käytävän päällä pari penkkiriviä lähempänä: nimi on tämän otoksen asia."""
    for q in [*bus.osat, bus.taulu.ob, *(q for q in bpy.data.objects if q.type == "FONT" and bus.m_kt.name in q.data.materials)]:
        if q.name.startswith(("s_naytto", "s_nayton", "s_kilpi", "pisteet", "teksti")):
            q.location.x -= dx
    bus.naytto_paikka = bus.naytto_paikka - (bus.M((dx, 0, 0)) - bus.M((0, 0, 0)))


def p04b(o):
    """Teema laskeutuu, matka on ohi: sama kuva bussin sisältä kuin aamulla (p03), mutta nyt on ilta: aurinko on laskenut, taivas on syvän sininen ja bussin valot palavat. Näyttö vaihtuu tahdin alussa, SEURAAVA ÄIJÖLÄ, ja seuraavalla tahdilla pysäytysvalo syttyy. Hän nostaa katseensa näyttöön (Nikon järjestys 27.12.2026: ensin matka kartalla, sitten vasta määränpää)."""
    iltajarvi(o)
    b = [q for q in (tahti(j) for j in range(360, 376)) if o.t0 + 1.2 < q < o.t1]
    ts, tn = b[0], b[1]
    bus = HL.BussinSisus(o, lasi=dict(huuru=.14), stop=lambda t: float(S_(t, tn - .02, tn + .06)), teksti=("7 ÄIJÖLÄ", "18:20"), sisa=1.0, muut_huuru=.10)          # aamusta iltaan: kello kertoo, että päivä on kulunut
    _seuraava(bus, ts)
    _naytto_lahemmas(bus, .95)
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.45)
    sylissa(e)
    n = S_(o.t, ts + .25, ts + 1.2)[:, None]
    ka = PY._kohde(bus.lasi.M((.2, 2.0, -.05))) * (1 - n) + PY._kohde(bus.naytto_paikka) * n
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .12, kangas=False)
    k, g = bus.M((-.78, -.86, 1.74)), bus.M((.62, .36, 1.68))
    P = h.P["head"]
    q = lambda i: float(n[min(i, len(n) - 1), 0])
    o.kamera(lambda t, i: (k + (g - k) * .10 * S_(t, o.t0 - .5, o.t1 + .5), g + [0, 0, .10 * S_(t, ts, o.t1)], 22 + 2 * S_(t, ts, o.t1)), 5.6, lambda t, i: P[min(i, len(P) - 1)] * (1 - q(i)) + bus.naytto_paikka * q(i), keinu=.4)


def p05(o):
    """Silta huilulla: perillä. Tienvarsi ja vanha postilaatikko, KALERVO. Hän on noussut bussista, bussi lähtee, ja sen takaa paljastuu talo rannassa. Ei kylttejä: määränpää luki jo bussin näytössä (Niko 27.12.2026)."""
    HM.yo(o, usva=1 / 2600.0, kuu=.8, taivas=1.3)
    hu, lah, lop = T("silta_huilu"), tahti(373.5), o.t1                                    # bussi lähtee puolinuotilla: piirros ehtii olla talon päällä
    C0, C1 = np.array([7.4, -5.6, 1.62]), np.array([7.25, -5.45, 1.62])
    G, pk, mk = np.array([-29.0, 9.6]), np.array([5.92, -3.48]), np.array([4.62, -2.95])
    alkup = HM.Harju
    HM.Harju = Kotiranta
    Kotiranta.hanki = [(*G, 19.0), (-29.0, 26.0, 17.0), (-28.0, 45.0, 20.0)]
    try:
        maa, P, m = HM.harju(o, lahi=(-5, 9, -8, 12), kaista=(-40, 90), alue=(-50, 50, -60, 110), pysakki=False, tuuli=.04, kiellot=[(*C0[:2], 3.4), (*G, 13.0), (*pk, 2.0), (-30.0, 22.0, 11.0), (-30.0, 36.0, 12.0)], linjat=[(C0[:2], G + d, 3.2) for d in ((0, -4), (0, 0), (0, 4))])
    finally:
        HM.Harju = alkup
    Kotiranta.hanki, hanki_ = (), Kotiranta.hanki                                          # talo seisoo samalla korkeudella kuin ennen hankea: piirros on mitattu siihen
    pohja_z = float(maa(*G))
    Kotiranta.hanki = hanki_
    # talo rannassa: pääty tielle päin
    ko = .82
    sk = math.atan2(*(C0[:2] - G)[::-1]) + .10
    ju = np.array([*G, pohja_z + 1.0]) - ko * np.array([math.cos(sk) * TA.X1 - math.sin(sk) * TA.SYV / 2, math.sin(sk) * TA.X1 + math.cos(sk) * TA.SYV / 2, 0])
    ta = TA.Talo(o, paikka=tuple(ju), suunta=sk, ikkunat={"iso": 1.0, "paaty": 1.0}, piha=False)
    ta.isa.scale = (ko,) * 3
    _paksu_katto(ta)
    _kotikuuset(o, maa, C0[:2], G)
    talo = lambda x, y, z: ta.M(ko * np.array([x, y, z]))
    # bussi lähtee liikkeelle, ja sen vasemmassa ikkunassa on piirros
    a = 2 * 15.0 / (lop - lah) ** 2                                                       # laulun alkaessa bussi on 15 metrin päässä
    lasi = np.array([HL.BussinSisus.IKKUNA_X, 1.19, 1.62])
    r_ = (C0[0] - (1.55 - lasi[1])) / (C0[0] - G[0])
    y1 = float(C0[1] + r_ * (G[1] - C0[1])) - lasi[0]                                      # bussin paikka, kun ikkuna on kameran ja talon välissä
    y = lambda t: y1 + .5 * a * max(t - lah, 0) ** 2
    ra = lambda t: (float(maa.kaista(y(t))) + 1.55, y(t), float(maa.tie_z(y(t))), PI / 2)
    bus = PY.Bussi(o, ra, maa=None, poly=0, sisa=.8)
    _seisomatila(bus)
    X = TA.X1
    kam = lambda t: C0 + (C1 - C0) * S_(t, o.t0 - 1, o.t1 + 1)
    # hän
    h = mies(o, 1)
    e = AS.Tallenne(o, h, maa, "113_16", [(o.t0, .1), (o.t1, 5.7)], tuple(mk), -1.95, 1.0).nollaa()      # oikea ihminen seisoo rauhassa ja odottaa; 1,7 metriä bussin kyljestä
    n = S_(o.t, lah + .9, lah + 2.2)[:, None]
    ohi = np.array([keho((float(ra(t)[0]), max(y(t), -1.0) - 1.0, 1.9)) for t in o.t])
    ka = ohi * (1 - n) + keho(talo(X, TA.PAATY[0], 1.9)) * n
    e.katso(np.vstack([ka, ka[-1:]])[: e.n], .8)
    e.kadet_irti()
    DE.nayttele(o, h, e, .3, kangas=False)
    HA.HU.Huuru(o, h, vali=2.2, voima=1.4)
    omat = {q.name for ob in [*bus.osat, *bus.isa.children_recursive, *h.osat] if ob.type == "MESH" for q in ob.data.materials if q}      # bussi, hän ja laatikko kulkivat kartan läpi: ne ovat oikeita koko ajan
    ju_, te = TA.postilaatikko(o, (*pk, float(maa(*pk)) - .02), math.atan2(C0[0] - pk[0], pk[1] - C0[1]) + .10)
    omat |= {q.name for ob in [ju_, *ju_.children_recursive] if ob.type == "MESH" for q in ob.data.materials if q}
    v = N.valo(o.s, tuple(np.array([*pk, 0]) + [-.2, -1.5, 2.3]), tuple(te), 9, .5, (.62, .76, 1.0), "Kuu laatikolla")
    v.visible_glossy = False
    b = DE.seuraa(o, h, (2.6, 1.4, 2.8), (0, 0, 1.2), 60, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (kam(t), np.array([-6.0, 3.45, 1.22]), 32), None, keinu=.25)


LISTA = [("p01", T("T_kertaus"), p01), ("p01b", T("T_kaari"), p01b), ("p02", T("T_syoksy"), p02), ("p02b", T("T_basso_askeltaa"), p02b), ("p03", T("T_paisutus"), p03), ("p03b", T("lautanen_3"), p03b), ("p04", T("laajennus"), p04), ("p04b", T("laajennus_laskee"), p04b), ("p05", T("silta_huilu"), p05)]
LOPPU = T("laulu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
