"""Aalto 4 alkaa, 7:18-8:08: bussimatka kotiin. Aamu harjulla, sitten ilta: hän piirtää huuruiseen lasiin saman talon kuin pysäkillä, ja teeman huipulla oikea talo osuu piirroksen viivoihin.
Sisällä hahmo ei liiku, vaan maisema kulkee (Maisema); ulkona liikkuu bussi."""
import math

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
import pysakki as PY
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


def p02(o):
    """Toinen lause, basso askeltaa: ulkoa ikkunan läpi. Hänen kasvonsa huuruisen lasin takana, rannan puut kulkevat heijastuksena yli. Hän piirtää saman talon kuin pysäkillä, viiva tahtia kohti."""
    Maisema(o)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.06, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.95, piirros=vi, sakeus=.22), sisa=1.5, teksti=("7 KOLI", ""))
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus)
    s = HL.piirtaa(o, h, e, bus.lasi, paino=lambda t: float(S_(t, o.t0 - .2, VIIVAT[0])))
    print("SORMI virhe", s.virhe)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .6, "ilo": .15})
    v = N.valo(o.s, tuple(bus.lasi.M((.7, 1.6, .6))), tuple(bus.lasi.M((-.1, -.4, 0))), 7, .5, (.62, .76, 1.0), "Ulkovalo")
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k0, k1, g = bus.lasi.M((.10, 1.05, .0)), bus.lasi.M((-.02, .86, -.03)), bus.lasi.M((-.10, 0, -.01))
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1), g, 34), 5.6, lambda t, i: bus.lasi.M((-.05, -.05, 0)), keinu=.35)


def p02b(o):
    """Viulut kuiskaavat: sisältä. Ilta on pimentynyt, piirros on melkein valmis, ja maisema kulkee sen läpi. Käsi laskee syliin."""
    Maisema(o, valotus=.62)
    vi = HL.talo_viivat(VIIVAT, HL.talo_kulmat((-.02, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.86, piirros=vi, sakeus=.08), sisa=1.6, teksti=("7 KOLI", ""))
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.60)
    HL.piirtaa(o, h, e, bus.lasi, paino=lambda t: float(1 - S_(t, VIIVAT[-1] + .1, VIIVAT[-1] + 1.0)))
    v = N.valo(o.s, tuple(bus.lasi.M((-.9, 1.4, .5))), tuple(bus.lasi.M((-.1, -.4, 0))), 5, .5, (.62, .76, 1.0), "Ulkovalo")
    v.visible_glossy = v.visible_transmission = v.visible_camera = False
    k, g = bus.lasi.M((.44, .74, .10)), bus.lasi.M((-.06, -.06, .02))                     # ulkoa viistosta: hiha ei peitä kasvoja
    o.kamera(lambda t, i: (k + (g - k) * .12 * S_(t, o.t0, o.t1), g, 33), 5.6, lambda t, i: bus.lasi.M((0, 0, 0)), keinu=.4)


def p03(o):
    """PIIRROS KÄY TOTEEN: hänen silmistään. Bussi hidastaa, pimeässä liukuu esiin talo, ja lautasella sen pääty, katto ja valaistu ikkuna osuvat täsmälleen piirroksen viivojen sisään. Alla järvi."""
    tl = T("lautanen_3")
    lev = 30.0
    keski = np.array([TA.X1 + lev, TA.SYV / 2, 0.0])
    ko = KO.Koti(o, kuu=.40, valotus=1.0, ikkunat={"iso": 1.0, "paaty": 1.0}, linjat=[((TA.X1 + lev, TA.SYV / 2 + d), (TA.X1, TA.SYV / 2), 5.0) for d in (0, -8, -16)])
    zt = float(ko.maa.maa(*keski[:2]))
    su = PI / 2                                                                        # ajosuunta +y, ikkuna vasemmalla = -x
    pa = np.array([keski[0] + 1.235, keski[1] - HL.BussinSisus.IKKUNA_X, zt])
    apu = HL.Huurulasi(o, PY._maail(tuple(pa), su)((HL.BussinSisus.IKKUNA_X, 1.235, 1.62)), HL.BussinSisus.LASI, kulma=su)
    k = apu.M((-.02, -.95, .02))
    x = TA.X1
    Y0, Y1 = 0.0, TA.SYV
    har = float(ko.ta.harja_z)
    w0, w1 = TA.PAATY[0] - TA.PAATY[1] / 2, TA.PAATY[0] + TA.PAATY[1] / 2
    pist = dict(seina_va=(x, Y0, .25), seina_vy=(x, Y0, TA.RAY_Z), seina_oa=(x, Y1, .25), seina_oy=(x, Y1, TA.RAY_Z), harja=(x, (Y0 + Y1) / 2, har), raystas_v=(x, Y0 - TA.ULKO, TA.RAY_Z - .38), raystas_o=(x, Y1 + TA.ULKO, TA.RAY_Z - .38),
                ikkuna_va=(x, w0, TA.PAATY[3]), ikkuna_vy=(x, w0, TA.PAATY[3] + TA.PAATY[2]), ikkuna_oy=(x, w1, TA.PAATY[3] + TA.PAATY[2]), ikkuna_oa=(x, w1, TA.PAATY[3]))
    ku = HL.sovita(apu.lasin_tasoon(k, pist))
    bpy.data.objects.remove(apu.ob)
    o.paivitykset.remove(apu.paivita)
    vi = HL.talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.5, 8), ku, kasi=.45, lev=.0085)
    bus = HL.BussinSisus(o, paikka=tuple(pa), suunta=su, lasi=dict(huuru=.95, piirros=vi, pisaroita=3, sakeus=.30), sisa=.45)
    a = 2.4
    tp = tl + .15                                                                      # pysähtyy, kun talo on paikallaan
    dy = lambda t: -(.5 * a * max(tp - t, 0) ** 2)
    ju, p0 = bus.isa, np.array(bus.isa.location)
    o.joka(lambda t, i: setattr(ju, "location", tuple(p0 + [0, dy(t), .004 * math.sin(t * 9) * min(1, tp - t if t < tp else 0)])))
    val = N.valo(o.s, (x + 2.2, TA.PAATY[0], 2.2), (x, TA.PAATY[0], 1.8), 60, .8, KO.KULTA, "Ikkunan kajo")
    val.visible_glossy = False
    g = bus.lasi.M((float(ku["seina_va"][0] + ku["seina_oy"][0]) / 2, 0, .02))
    o.kamera(lambda t, i: (k + [0, dy(t), 0], g + [0, dy(t), 0], 40), 16, lambda t, i: (g + [0, dy(t), 0]) * (1 - S_(t, tl - .2, tl + 1.2)) + np.array([k[0] - 3.4, k[1] + dy(t), 1.4]) * S_(t, tl - .2, tl + 1.2), keinu=0)


def p04(o):
    """Viulut jäävät huipulle, voima valuu pois: bussin näyttö vaihtuu, SEURAAVA ÄIJÖLÄ, ja pysäytysnappi palaa punaisena. Hän katsoo taloa piirroksensa läpi."""
    HL._yo(o, .62)
    ts = tahti(361)                                                                    # näyttö vaihtuu tahdin alussa
    HL._sijaistalo(o, 7, 30)
    for m in __import__("bpy").data.materials:                                              # huurun läpi ikkuna oli iso valopallo hänen päänsä vieressä: himmeä kajo riittää
        if m.name.startswith("Ikkunan valo"):
            for q in m.node_tree.nodes:
                if q.type == "EMISSION":
                    for x in list(q.inputs["Strength"].links):
                        m.node_tree.links.remove(x)
                    q.inputs["Strength"].default_value = .35
    for q in o.s.objects:
        if q.type == "LIGHT" and q.name.startswith("Ikkunan kajo"):
            q.visible_transmission = q.visible_camera = False
    vi = HL.talo_viivat(np.linspace(o.t0 - 6, o.t0 - 1.2, 8), HL.talo_kulmat((.10, -.04)))
    bus = HL.BussinSisus(o, lasi=dict(huuru=.9, piirros=vi), stop=lambda t: float(t >= ts), teksti=lambda t: ("SEURAAVA", "ÄIJÖLÄ") if t >= ts else ("7 KOLI", ""), sisa=.8)
    h = mies(o, 1)
    e = HL.istu_ikkunaan(o, h, bus, kaanny=.45)
    n = S_(o.t, ts + .9, ts + 2.0)[:, None]
    e.katso(PY._kohde(bus.lasi.M((.2, 2.0, -.05))) * (1 - n) + PY._kohde(bus.naytto_paikka) * n, .8)
    DE.nayttele(o, h, e, .3, kangas=False)
    k, g = bus.M((-.78, -.86, 1.74)), bus.M((.62, .42, 1.62))
    o.kamera(lambda t, i: (k, g, 22), 5.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def p04b(o):
    """Laajennus laskee: hän seisoo tien varressa yössä, ja bussi lähtee tyhjänä. Valaistu ikkuna, jossa hänen piirroksensa on, loittonee pimeään."""
    HM.yo(o)
    kam = (-2.9, -8.2)
    maa, P, m = HM.harju(o, lahi=(-6, 8, -10, 14), kaista=(-30, 220), alue=(-60, 60, -40, 330), pysakki=False, kiellot=[(*kam, 3.4)], linjat=[(kam, (2, 60), 3.0)])
    h = mies(o, 1)
    e = ME.seisoo(o, h, maa, PI + .10, (3.65, -.4), a=1.4, nop=.3, rauha=.9, syv=0.0)
    lah = tahti(366)                                                                   # bussi lähtee tahdin alussa
    y = lambda t: 2.6 + (0 if t < lah else .5 * 1.25 * min(t - lah, 7.0) ** 2 + max(t - lah - 7.0, 0) * 8.75)
    su = lambda q: math.atan2(1.0, float(maa.kaista(q + 3) - maa.kaista(q - 3)) / 6)
    PY.Bussi(o, lambda t: (float(maa.kaista(y(t))) + 1.55, y(t), float(maa.tie_z(y(t))), su(y(t))), maa=maa)
    e.katso(np.array([keho((float(maa.kaista(y(t))) + 1.55, y(t) + 1, 1.9)) for t in np.r_[o.t, o.t[-1]]])[: e.n], .75)
    DE.nayttele(o, h, e, .3, kangas=False)
    HA.HU.Huuru(o, h, vali=2.2, voima=1.4)
    b = DE.seuraa(o, h, (-2.2, -2.6, 2.6), (0, 0, 1.2), 80, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (np.array([-2.9, -8.2 + .7 * S_(t, o.t0, o.t1), 1.50]), np.array([2.0, 9, 1.95]), 30), None, keinu=.35)


LISTA = [("p01", T("T_kertaus"), p01), ("p01b", T("T_kaari"), p01b), ("p02", T("T_syoksy"), p02), ("p02b", T("T_basso_askeltaa"), p02b), ("p03", T("T_paisutus"), p03), ("p04", T("laajennus"), p04), ("p04b", tahti(365), p04b)]
LOPPU = T("silta_huilu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
