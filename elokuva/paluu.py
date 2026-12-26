"""Aalto 4 alkaa, 7:18-8:08: bussimatka kotiin. Aamu harjulla, sitten ilta: hän piirtää huuruiseen lasiin saman talon kuin pysäkillä, ja teeman huipulla oikea talo osuu piirroksen viivoihin.
Sisällä hahmo ei liiku, vaan maisema kulkee (Maisema); ulkona liikkuu bussi."""
import math

import bmesh
import bpy
import numpy as np

import alku as AL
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

PI = math.pi
VIIVAT = [tahti(342 + j) for j in range(11)]                                           # kymmenen viivaa, yksi tahtia kohti


def mies(o, tarkkuus=1):
    return H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")


def _harjulla(o, v, y0, lahi, kiellot=(), **k):
    """Bussi harjutiellä aamuauringossa. Palauttaa (maa, paikka(t) -> (x, y, z), suunta(y))."""
    HM.aamu(o, **k)
    o.valotus += .55                                                                   # vastavaloon ajetaan: varjojen on silti elettävä
    maa, P, m = HM.harju(o, lahi=lahi, kaista=(-20, 330), alue=(-70, 70, -30, 460), pysakki=False, tuuli=.05, kiellot=kiellot)
    y = lambda t: y0 + v * (t - o.t0)
    su = lambda q: math.atan2(1.0, float(maa.kaista(q + 3) - maa.kaista(q - 3)) / 6)
    pa = lambda t: (float(maa.kaista(y(t))) + 1.55, y(t), float(maa.tie_z(y(t))))
    return maa, pa, su


def p01(o):
    """Teema palaa täydellä painolla: kamera ajaa bussin perässä harjutietä, aurinko välähtää petäjien välistä ja märkä tie hohtaa. Hän on ainoa matkustaja."""
    maa, pa, su = _harjulla(o, 15.0, 34.0, (-7, 9, 16, 60))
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
    maa, pa, su = _harjulla(o, 17.0, 60.0, (-6, 8, -5, 6), usva=1 / 4200.0)
    PY.Bussi(o, lambda t: (*pa(t), su(pa(t)[1])), maa=None, poly=0)

    def kam(t, i):
        x, y, z = pa(t)
        u = float(S_(t, o.t0 - .4, o.t1 + .6))
        return np.array([x - 6 - 6 * u, y - 44 - 9 * u, 25 + 12 * u]), np.array([x - 2.0, y + 32 + 8 * u, 0.0]), 22
    o.kamera(kam, None, keinu=.3)


class Maisema:
    """Iltainen ranta kulkee ikkunan ohi: petäjiä lähellä, järvi ja vastaranta kauempana. vauhti m/s, puoli: kummalla puolella bussia (y-suunta)."""
    def __init__(self, o, vauhti=13.0, valotus=.8, siemen=3, puolet=(1, -1)):
        HL._yo(o, valotus)
        ME.USVA, ME.AURINKO_NYT[2] = ((.012, .018, .034), 1 / 420.0), 0.0                    # iltausva: puut haalistuvat siniseen, ei edellisen otoksen valoon
        r = np.random.default_rng(siemen)
        self.ob = []
        n = 90
        P = []
        for s in puolet:
            x = r.uniform(-60, 210, n)
            y = s * (5.5 + r.exponential(9.0, n))
            P.append(np.column_stack([x, y, np.full(n, -.55), r.uniform(.45, .85, n)]))
        P = np.concatenate(P)
        q = HM.istuta(P, 2, siemen)
        self.ob = [q] if hasattr(q, "location") else list(q)
        t1 = o.t1
        for b in self.ob:
            a = tuple(b.location)
            o.joka(lambda t, i, b=b, a=a: setattr(b, "location", (a[0] - vauhti * (t - o.t0), a[1], a[2])))


def sylissa(e):
    """Kädet lepäävät omilla reisillään vielä senkin jälkeen, kun ylävartalo on kääntynyt ikkunaan."""
    P, y = e.P(), np.array([0, 1.0, 0])
    ete = (P["lowerleg01.R"] - P["upperleg01.R"])[0] * [1, 0, 1]
    ete /= np.linalg.norm(ete)
    siv = np.cross(y, ete)                                                               # hänen vasemmalleen
    e.kasi("R", P["lowerleg01.R"] * .62 + P["upperleg01.R"] * .38 + y * .135 - siv * .02, 1.0, kyynar=-siv * .8 - y * .5 - ete * .3, kammen=(ete + siv * .25, -y))
    f = e.G["wrist.L"][0] @ (e.luut["finger3-1.L"]["paa"] - e.luut["wrist.L"]["paa"]) * [1, 0, 1]
    e.kasi("L", P["wrist.L"] + y * .030, 1.0, kammen=(f, -y))


def p02(o):
    """Toinen lause, basso askeltaa: ulkoa ikkunan läpi. Hänen kasvonsa huuruisen lasin takana, rannan puut kulkevat heijastuksena yli. Hän piirtää saman talon kuin pysäkillä, viiva tahtia kohti."""
    Maisema(o)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.06, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.80, piirros=vi, sakeus=.0), sisa=2.2, teksti=("7 KOLI", ""))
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
    v = N.valo(o.s, tuple(bus.lasi.M((-.35, 1.3, .10))), tuple(bus.lasi.M((-.05, -.35, 0))), 9, .6, (.72, .82, 1.0), "Ulkovalo")
    AL.vain(o, (v,), h.osat)                                                             # hämärä osuu kasvoihin ja käteen silmien korkeudelta, ei huuruun
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k0, k1, g = bus.lasi.M((.10, 1.05, .0)), bus.lasi.M((-.02, .86, -.03)), bus.lasi.M((-.10, 0, -.01))
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1), g, 34), 5.6, lambda t, i: bus.lasi.M((-.05, -.05, 0)), keinu=.35)


def p02b(o):
    """Viulut kuiskaavat: sisältä. Ilta on pimentynyt, piirros on melkein valmis, ja maisema kulkee sen läpi. Käsi laskee syliin."""
    Maisema(o, valotus=.62)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.02, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.80, piirros=vi, sakeus=.0), sisa=2.0, teksti=("7 KOLI", ""))
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.60)
    sylissa(e)
    HL.piirtaa(o, h, e, bus.lasi, paino=lambda t: float(1 - S_(t, VIIVAT[-1] + .1, VIIVAT[-1] + 1.0)))
    v = N.valo(o.s, tuple(bus.lasi.M((-.35, 1.3, .10))), tuple(bus.lasi.M((-.05, -.35, 0))), 6, .6, (.72, .82, 1.0), "Ulkovalo")
    AL.vain(o, (v,), h.osat)
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k, g = bus.lasi.M((.44, .74, .10)), bus.lasi.M((-.06, -.06, .02))                     # ulkoa viistosta: hiha ei peitä kasvoja
    o.kamera(lambda t, i: (k + (g - k) * .12 * S_(t, o.t0, o.t1), g, 33), 5.6, lambda t, i: bus.lasi.M((0, 0, 0)), keinu=.4)


ISOT = dict(A="..XXXX.. .XX..XX. XX....XX XX....XX XXXXXXXX XXXXXXXX XX....XX XX....XX XX....XX", O="..XXXX.. .XX..XX. XX....XX XX....XX XX....XX XX....XX XX....XX .XX..XX. ..XXXX..", I="XX " * 9,
            J="......XX ......XX ......XX ......XX ......XX XX....XX XX....XX .XX..XX. ..XXXX..", L="XX...... " * 7 + "XXXXXXXX XXXXXXXX")


def _pysakin_nimi(bus, ts):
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


def p03(o):
    """Paisutus: sisällä. Näyttö vaihtuu tahdin alussa, SEURAAVA ÄIJÖLÄ, ja seuraavalla tahdilla pysäytysnappi syttyy punaisena. Hän nostaa katseensa piirroksestaan näyttöön."""
    Maisema(o, valotus=.62)
    ts, tn = tahti(354), tahti(355)
    vi = HL.talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.2, 8), HL.talo_kulmat((.10, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.9, piirros=vi), stop=lambda t: float(S_(t, tn - .02, tn + .06)), teksti=("7 KOLI", ""), sisa=.8)
    _pysakin_nimi(bus, ts)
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
    o.kamera(lambda t, i: (k + (g - k) * .10 * S_(t, o.t0 - .5, o.t1 + .5), g + [0, 0, .10 * S_(t, ts, o.t1)], 22 + 2 * S_(t, ts, o.t1)), 5.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] * (1 - n[min(i, len(n) - 1)]) + bus.naytto_paikka * n[min(i, len(n) - 1)], keinu=.4)


def p03b(o):
    """Lautanen, teeman huippu: kamera irtoaa bussista ylös, ja iltainen harju aukeaa kahden veden välissä. Iskulla bussista lähtee sama rengas kuin alussa, mutta nyt se tekee oikeasta maisemasta kartan. Bussista jää jäljelle yksi valopiste."""
    HM.yo(o, kuu=1.2, taivas=2.4, usva=1 / 5000.0, valotus=1.2)                              # sininen hetki: sama ilta kuin ikkunan takana
    maa, P, m = HM.harju(o, lahi=(-6, 8, SA.LAHTO - 14, SA.LAHTO + 12), kaista=(-10, 380), alue=(-70, 70, -30, 460), pysakki=False, tuuli=.05)
    tl, dz = T("lautanen_3"), np.array([0, 0, maa.JZ - .3])                               # kartta jään pinnan alla: pinnat eivät osu päällekkäin
    q = (T("laajennus") - tl) / 5.4                                                       # renkaan vauhti suhteessa levytykseen
    ren = [tl + x * q for x in (0, .3, .8, 1.4, 2.1, 2.9, 3.9, 5.0)], np.log([3, 9, 27, 110, 420, 1700, 6500, 15000])
    R = lambda t: 0.0 if t < tl - .02 else math.exp(float(M.pchip(*ren, np.array([min(t, ren[0][-1])]))[0]))
    with SA.kotikartta():
        su = lambda y: math.atan2(1.0, float(maa.kaista(y + 3) - maa.kaista(y - 3)) / 6)

        def rata(t):
            y = float(SA.LAHTO + SA.BUSSI * (t - tl))
            return float(maa.kaista(y)) + 1.55, y, float(maa.tie_z(y)), su(y)
        bu = PY.Bussi(o, rata, maa=None, poly=0, sisa=1.3)
        k = SA.Kartta(o, dz=dz[2], **SA.KARTTA_KOTI)
        esiin = lambda t: float(S_(R(t), 120, 900))
        SA.Reitti(o, SA.kotimatkalla, alku=SA.kotialku(), helmet=SA.kotihelmet(), dz=dz[2], esiin=esiin)
        bussin = {q_ for ob in [*bu.osat, *bu.isa.children_recursive] if ob.type == "MESH" for q_ in ob.data.materials if q_}
        SA.pyyhi(o, rata(tl)[:2], R, k, "ulkona", lambda t: (.8 + 3.0 * math.exp(-max(0, t - tl) / .5)) * float(1 - S_(R(t), 3000, 12000)), ohita=("Reitti", "Piste", *(q_.name for q_ in bussin)))
        pois = lambda t: float(S_(math.log(max(R(t), 1)), math.log(500), math.log(9000)))
        SA.taivas_pois(o, pois)
        SA.Tahtikaaret(o, SA.kotikierto, pois, SA.NAPA)
        au = [(v, v.data.energy) for v in o.s.objects if v.type == "LIGHT" and v.data.type == "SUN"]

        def kaikki(t, i):
            DE._saada(k.m, "teho", SA.kotivalo(t))
            for v, w in au:
                v.data.energy = w * (1 - .9 * pois(t))
            for ob in bu.isa.children_recursive:                                             # kaukaa bussi on vain valopiste
                ob.hide_render = esiin(t) > .6
        o.joka(kaikki)
        C, K, mm = SA.kotilento()(o)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (C[i] + dz, K[i] + dz, mm[i]), None, keinu=0)


def p04(o):
    """Laajennus, sama siltateema kuin alussa mutta leveänä: valopiste kulkee kartalla saaresta toiseen, vaaran ympäri ja kohti pohjoista. Tähdet kiertyvät, yö kuluu. Teema hidastuu, ja piste sen mukana. Kamera laskeutuu järven rantaan, ja sinne piirtyy neljäsosa neljäsosalta se talo, jonka hän piirsi lasiin."""
    o.valotus = .1
    SA.musta(o)
    with SA.kotikartta():
        k = SA.Kartta(o, **SA.KARTTA_KOTI)
        SA.Reitti(o, SA.kotimatkalla, alku=SA.kotialku(), helmet=SA.kotihelmet())
        SA.Pisteet(o, k, 1, lambda t: np.array([SA.KOTI]), lambda t: np.array([1.0 + 2.2 * S_(t, T("laajennus_laskee"), o.t1)]) * S_(t, T("laajennus_laskee") - 1.2, T("laajennus_laskee") + 1.5), (1.0, .56, .20), 22.0, korkeus=3.0, nimi="Ikkunapiste")
        SA.Tahtikaaret(o, SA.kotikierto, lambda t: 1.0, SA.NAPA)
        lk = T("laajennus_laskee")
        pi = [q for q in SA.kotihelmet() if lk + .25 * (o.t1 - lk) < q < o.t1 - .12 * (o.t1 - lk)]
        pe = SA.paikka(SA.kotimatkalla(o.t1))
        SA.Piirrostalo(o, HL.talo_viivat(pi, HL.talo_kulmat(), kasi=.45), math.atan2(pe[1] - SA.KOTI[1], pe[0] - SA.KOTI[0]))

        def ranta(t, i):                                                                      # perillä käyrät tihenevät ja järvi erottuu maasta
            u = float(S_(t, lk, lk + .7 * (o.t1 - lk)))
            DE._saada(k.m, "teho", SA.kotivalo(t) * (1 + .5 * u)); DE._saada(k.m, "hieno", .24 + .5 * u); DE._saada(k.m, "vesi", .012 + .010 * u)
        o.joka(ranta)
        C, K, mm = SA.kotilento()(o)
    o.kamera(lambda t, i: (C[i], K[i], mm[i]), None, keinu=0)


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


def p05(o):
    """Silta huilulla: huilun ryöpyllä rengas tekee kartasta oikean talviyön. Tienvarsi. Hän on noussut bussista, ja tyhjän bussin ikkunassa hänen piirroksensa on hetken täsmälleen rannassa olevan talon päällä. Bussi lähtee ja vie piirroksen, talo jää. Edessä vanha postilaatikko, KALERVO. Hän seisoo tiellä ja katsoo valaistua ikkunaa."""
    HM.yo(o, usva=1 / 2600.0, kuu=.8, taivas=1.3)
    hu, lah, lop = T("silta_huilu"), tahti(373.5), o.t1                                    # bussi lähtee puolinuotilla: piirros ehtii olla talon päällä
    C0, C1 = np.array([7.4, -5.6, 1.62]), np.array([7.25, -5.45, 1.62])
    G, pk, mk = np.array([-29.0, 9.6]), np.array([5.92, -3.48]), np.array([3.62, -2.35])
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
    x, _, z, _ = ra(hu)
    sis = lambda p: np.array([p[1] - y(hu), x - p[0], p[2] - z])                            # maailma -> bussin akselit sillä hetkellä
    pan = HL.Huurulasi(o, tuple(lasi), HL.BussinSisus.LASI, isa=bus.isa, huuru=0)
    X, w0, w1 = TA.X1, TA.PAATY[0] - TA.PAATY[1] / 2, TA.PAATY[0] + TA.PAATY[1] / 2
    pist = dict(seina_va=(X, 0, .25), seina_vy=(X, 0, TA.RAY_Z), seina_oa=(X, TA.SYV, .25), seina_oy=(X, TA.SYV, TA.RAY_Z), harja=(X, TA.SYV / 2, float(ta.harja_z)), raystas_v=(X, -TA.ULKO, TA.RAY_Z - .38), raystas_o=(X, TA.SYV + TA.ULKO, TA.RAY_Z - .38),
                ikkuna_va=(X, w0, TA.PAATY[3]), ikkuna_vy=(X, w0, TA.PAATY[3] + TA.PAATY[2]), ikkuna_oy=(X, w1, TA.PAATY[3] + TA.PAATY[2]), ikkuna_oa=(X, w1, TA.PAATY[3]))
    kam = lambda t: C0 + (C1 - C0) * S_(t, o.t0 - 1, o.t1 + 1)
    ku = HL.sovita(pan.lasin_tasoon(sis(kam(lah)), {n: sis(talo(*p)) for n, p in pist.items()}))
    bpy.data.objects.remove(pan.ob)
    o.paivitykset.remove(pan.paivita)
    vi = HL.talo_viivat(np.linspace(o.t0 - 9, o.t0 - 2, 8), ku, kasi=.45, lev=.018)
    HL.Huurulasi(o, tuple(lasi), HL.BussinSisus.LASI, isa=bus.isa, huuru=.10, sakeus=.0, pisaroita=0, piirros=vi)
    ve = Q.m_valo("Piirroksen vesi", (.80, .90, 1.0), 1.1)                                    # vesihelmet sormen jäljen reunoilla keräävät bussin valon: viiva on vaalea tummaa taloa vasten
    for q in vi:
        u = Q.putki("piirros", np.column_stack([q["P"][:, 0], 0 * q["P"][:, 0] - .008, q["P"][:, 1]]), .0050 * q["lev"] / .018, ve, 6)
        u.parent, u.location = bus.isa, tuple(lasi)
    # hän
    h = mies(o, 1)
    e = ME.seisoo(o, h, maa, -1.95, mk, a=1.2, nop=.3, rauha=.8, syv=0.0)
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
    # kartta samasta maasta, ja rengas, joka tekee siitä oikean
    gx, gy = np.arange(-90, 70, .5), np.arange(-60, 130, .5)
    gX, gY = np.meshgrid(gx, gy, indexing="ij")
    ren = [hu + q * (lah - hu) / 2.3 for q in (0, .10, .25, .42, .60, .85, 1.1)], np.log([2.2, 3.2, 6, 16, 90, 1500, 9000])
    R = lambda t: math.exp(float(M.pchip(*ren, np.array([min(max(t, hu), ren[0][-1])]))[0]))
    with SA.toinen_maa((gx, gy, np.maximum(maa(gX, gY) - maa.JZ, 0)), np.zeros((2, 2))):
        k = SA.Kartta(o, valit=(.5, 2.5, .25), lahi=(30, 8), kantama=160, ruutu=12.5, pohja=(.15, .4), rantatie=False, hieno=.3, lampo=24.0, dz=maa.JZ - .15)
        ik = talo(X, TA.PAATY[0], 1.9)
        SA.Pisteet(o, lambda x, y: 0 * x + ik[2], 1, lambda t: ik[None, :2], lambda t: np.array([3.2 * float(1 - S_(R(t), 30, 120))]), (1.0, .56, .20), 22.0, korkeus=0, nimi="Ikkunapiste")
        o.joka(lambda t, i: DE._saada(k.m, "teho", 2.0))
        SA.pyyhi(o, (1.55, -3.0), R, k, "sisalla", lambda t: (.8 + 2.0 * math.exp(-max(0, t - hu) / .5)) * float(1 - S_(R(t), 200, 3000)), ohita=tuple(omat))
    SA.taivas_pois(o, lambda t: 1 - float(S_(math.log(R(t)), math.log(8), math.log(300))))
    o.kamera(lambda t, i: (kam(t), np.array([-6.0, 3.45, 1.22]), 32), None, keinu=.25)


LISTA = [("p01", T("T_kertaus"), p01), ("p01b", T("T_kaari"), p01b), ("p02", T("T_syoksy"), p02), ("p02b", T("T_basso_askeltaa"), p02b), ("p03", T("T_paisutus"), p03), ("p03b", T("lautanen_3"), p03b), ("p04", T("laajennus"), p04), ("p05", T("silta_huilu"), p05)]
LOPPU = T("laulu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
