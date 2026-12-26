"""Aalto 3, 3:30-7:18, Punkaharju kevättalvella: pysäkki ja pöllö, yömetsä ja bussi, harjutie, vastatuuli penkereellä, aurinko. Maisema harju_maa.py, pysäkki ja bussi pysakki.py, pöllö pollo.py, myrskyn verhot tuisku.py."""
import math

import bpy
import numpy as np

import alku as AL
import askel as AS
import demo as DE
import hahmo as H
import harju_maa as HM
import huuru as HU
import liike as M
import metsa as ME
import nayttamo as N
import pollo as PO
import huurulasi as HL
import pysakki as PY
import tuisku as Y
import tunturi as TU
from otos import T, alukkeet, tahti

S_ = M.pehmea
PI = math.pi
keho = lambda p: np.array([p[0], p[2], -p[1]])                                        # maailma -> hahmon akselit
MERKKI = np.array([4.10, 4.10])                                                        # pysäkkimerkin tolppa
KOTI = np.array([5.62, .95])                                                           # hänen paikkansa penkillä
BUSSISTA = np.array([-.5, -1.6])                                                       # mihin hän jää seisomaan, kun bussi menee
H.ILMEET.setdefault("tarkkana", [("eye-left-opened-up", .42), ("eye-right-opened-up", .42), ("eyebrows-left-inner-up", .22), ("eyebrows-right-inner-up", .22), ("mouth-compression", .22), ("mouth-corner-puller", .05)])      # silmät auki, suu kiinni: hän seuraa jotain eikä halua säikäyttää sitä
KATSOO = {"hellyys": .55, "vakava": .22}                                               # hänen kasvonsa pöllön edessä: suu kiinni, tarkkaavainen ja hellä
TAKANA = 1.42                                                                           # ja kuinka paljon paino on kantapäillä
JAAN_PINTA = .006                                                                      # ohuen jään pinta tien yläpuolella, m
NYRKKI_PINTAAN = JAAN_PINTA - .008                                                      # puristetun nyrkin pikkusormen puoli on 8 mm ylempänä kuin ote() laskee (kosketus.py): ilman tätä nyrkin ja peilikuvan väliin jää rako
PAA_YLOS = 1.05                                                                         # ja kuinka paljon pää nousee siitä: kasvot näkyvät hiusten alta
VAJOAA = 1.24                                                                          # kuinka kumarassa hän takoo jäätä (rad): sama kolmessa otoksessa


# ---------- apurit ----------

def rivit(t):
    """Näyttötaulu kertoo ajan: 3 min, 2 min, 1 min; bussin mentyä 58 min."""
    if t >= T("isku_fis") + .9:
        return "7 KOLI", "58 MIN"
    return "7 KOLI", "3 MIN" if t < T("K_kaanon") else "2 MIN" if t < T("hakkaus") else "1 MIN"


def hakkaa(t):
    """Oboen hakkaava sävel: kuusi iskua puolinuottia kohti, vain silloin kun se soi yksin."""
    for a, b in (("hakkaus", "askellus_2"), ("hakkaus_2", "fis_urkupiste")):
        if T(a) <= t < T(b):
            q = (t - T(a)) / ((tahti(190) - tahti(188)) / 24)
            return .25 + .75 * math.exp(-(q % 1.0) * 2.2)
    return .15


def pysakilla(o, kam, lahi=(-7, 9, -9, 12), sade=.7, lamppu=1.0, katos=9.0, kiellot=(), linjat=(), alue=(-55, 55, -90, 170), pyora=True, **k):
    """Pysäkki harjulla yöllä. kam = (x, y) kameran kohta, joka pidetään auki. Palauttaa (maa, pysäkki)."""
    HM.yo(o)
    maa, P, m = HM.harju(o, lahi=lahi, kiellot=[(kam[0], kam[1], 3.2), (*MERKKI, 2.8), *kiellot], linjat=linjat, alue=alue, **k)
    ps = PY.Pysakki(o, huurre=.30, rivit=rivit, piste=hakkaa, lampun_teho=lamppu, katosvalo=katos)
    o.tien_lamppu = ps.lamppu
    o.joka(lambda t, i: setattr(ps.lamppu, "visible_glossy", True))                    # lampun valo venyy märkään tiehen
    HM.rantasade(o, (2.6, 1.0, 3.6), (9, 12, 4.0), maa, m, sade)
    if pyora:                                                                          # pyörä nojaa katoksen päätyyn, ketju poikki
        p = ME.pyora_lumessa(o, 4.05, -2.75, -.06, -.02)
        p.ketju_irti = lambda t: (.30, .010)
    return maa, ps


def valaise(o, h, ps=None, lampusta=60, kuu=26, sivu=1):
    """Lampun lämmin valo hänen kasvoilleen ja kuutamo reunaan."""
    a = DE.seuraa(o, h, (-1.6 * sivu, 1.3, 2.1), (0, 0, 1.35), lampusta, .5, PY.LAMMIN, "Lampusta")
    b = DE.seuraa(o, h, (2.2 * sivu, -2.4, 2.8), (0, 0, 1.2), kuu, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    return a, b


def istumassa(o, h, ps, a=.8, rauha=1.0):
    return PY.istuu(o, h, KOTI, -PI / 2, ps.istuin_z, a=a, rauha=rauha)


def seisoo(o, h, maa, suunta, paikka=(0, 0), a=1.2, nop=.3, rauha=.7, siemen=3):
    """Hän seisoo kovalla maalla: kumpikin kenkä omassa kohdassaan tien pinnalla (askel.py ilman askelia)."""
    return AS.Askellus(o, h, maa, AS.askeleet(paikka, suunta, [], []), a=a, nop=nop, rauha=rauha, siemen=siemen)


def tarkkaa(e, kohde, paa=.9, ylos=.28, silmat=1.0):
    """Katsoo ylös niin kuin ihminen, joka ei halua säikäyttää: pää kääntyy kohti, leuka nousee vain vähän, ja silmät tekevät lopun."""
    k = np.broadcast_to(np.asarray(kohde, float), (e.n, 3)).copy()
    q, z = k.copy(), e.P()["head"][:, 1] + .07
    q[:, 1] = z + (k[:, 1] - z) * ylos
    e.katso(q, paa)
    e.katse(k, silmat)
    return e


def kehan_askeleet(keskus, R, a0, a1, het, loppu=0.0):
    """Askellista kehää pitkin kulmasta a0 kulmaan a1, askel jokaisella hetkellä. loppu = kuinka paljon hän viimeisillä askelilla kääntyy keskustaa kohti (rad)."""
    k, a = 1 if a1 > a0 else -1, np.linspace(a0, a1, len(het) + 1)
    c = lambda q: np.asarray(keskus, float) + R * np.array([math.cos(q), math.sin(q)])
    su = lambda q: q + (PI if k > 0 else 0.0)
    as_ = [(*c(q), su(q) + k * loppu * float(S_(j, len(het) - 3, len(het) - 1))) for j, q in enumerate(a[1:])]
    return AS.askeleet(c(a0), su(a0), as_, het)


def pollo_merkilla(o, ps, paa, suunta=.35, **k):
    p = PO.Pollo(o, PO.istuu(ps.merkin_paa, suunta, paa), kiilto=tuple(ps.lampun_paikka), **k)
    return p


def kohti_miesta(h, o, ps, suunta=.35, viive=0.0, jako=None):
    """Pöllön pään kierto, jolla se katsoo häneen: kääntyy pienin nykäyksin huilujen kolmijaossa, kuten pöllöt tekevät. -> f(t) -> (kierto, nyökkäys)"""
    c = np.asarray(ps.merkin_paa) + [0, 0, .32]
    P = h.P["head"][:len(o.t)]
    d = P - c
    a = np.unwrap(np.arctan2(d[:, 0], -d[:, 1])) - suunta
    a = a - round(float(a[0]) / (2 * PI)) * 2 * PI
    ny = np.arctan2(-d[:, 2], np.hypot(d[:, 0], d[:, 1]))
    if jako:
        het = [q for q in jako if o.t0 - 1 < q < o.t1 + 1]

        def f(t):
            j = max(0, np.searchsorted(het, t) - 1)
            u = S_(t, het[j], het[j] + .13)
            g = lambda q, x: float(np.interp(q - viive, o.t, x))
            e = het[max(j - 1, 0)]
            return tuple(g(e, x) + (g(het[j], x) - g(e, x)) * float(u) for x in (a, ny))
        return f
    return lambda t: (float(np.interp(t - viive, o.t, a)), float(np.interp(t - viive, o.t, ny)))


def rata_pisteista(P, lahto=None, v=6.0, kiihdytys=.55, t0=0.0):
    """Pehmeä lentorata pisteiden kautta vauhdilla v (m/s). lahto = hetki, jolloin se irtoaa ensimmäisestä pisteestä."""
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.linspace(0, L[-1], 400)
    Q_ = np.column_stack([M.gauss(np.interp(s, L, P[:, j]), 14) for j in range(3)])
    Q_[0] = P[0]
    al = t0 if lahto is None else lahto

    def f(t):
        a = max(t - al, 0)
        m = v * (a - kiihdytys * (1 - math.exp(-a / kiihdytys))) if lahto is not None else v * (t - al)
        return np.array([np.interp(m, s, Q_[:, j]) for j in range(3)]) + (Q_[-1] - Q_[-2]) / (s[-1] - s[-2]) * max(0, m - s[-1])
    return f


def kelo(x, y, maa, h, r=.11):
    """Katkennut kelo, jonka päässä pöllö istuu. Palauttaa pään paikan."""
    z = float(maa(x, y)) - .2
    n, k = 26, 14
    q = np.linspace(0, 2 * PI, k, endpoint=False)
    u = np.linspace(0, 1, n)
    V = np.array([[x + .05 * math.sin(3 * w + 1) + (r * (1.25 - .45 * w)) * math.cos(a) * (1 + .10 * math.sin(3 * a + 5 * w)), y + .04 * math.sin(4 * w) + (r * (1.25 - .45 * w)) * math.sin(a) * (1 + .10 * math.sin(3 * a + 5 * w)), z + w * (h + .2)] for w in u for a in q])
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    PY.Q.verkko("kelo", V, F, N.aine("Kelo", (.11, .098, .085), .9), silea=True)
    p = V[-k:].mean(0)
    PY.Q.verkko("kelon paa", np.vstack([V[-k:], p + [0, 0, .015]]), [(j, (j + 1) % k, k) for j in range(k)], N.aine("Kelon paa", (.17, .14, .10), .9))
    return p + [0, 0, .015]


class Tahdet:
    """Oikeita valopisteitä kaukana taivaalla: ne peilautuvat tyyneen veteen. voima(t) 0..1, tuike(t) = triangelin lisä."""
    def __init__(self, o, voima, tuike=lambda t: 0.0, n=2600, keski=(0, 0), R=2600.0, siemen=4):
        import pinta as PP
        r = np.random.default_rng(siemen)
        az, kor = r.uniform(0, 2 * PI, n), np.arcsin(r.uniform(.035, .97, n))
        self.p = np.column_stack([keski[0] + R * np.cos(az) * np.cos(kor), keski[1] + R * np.sin(az) * np.cos(kor), R * np.sin(kor)])
        self.k, self.f, self.v, self.tu = R * .00026 * np.minimum(r.lognormal(-.25, .75, n), 3.2), r.uniform(0, 6.28, n), voima, tuike
        m, s, ul = PY.uusi("Tahti")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": (.86, .92, 1.0), "Strength": s.arvo("teho", 6.0)}).outputs[0], ul.inputs[0])
        self.m = m
        me = bpy.data.meshes.new("tahdet")
        me.vertices.add(n)
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("tahdet", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        self.ob.visible_diffuse = self.ob.visible_shadow = False
        me.vertices.foreach_set("co", self.p.astype(np.float32).ravel())
        o.joka(self.paivita)

    def paivita(self, t, i):
        v, q = float(self.v(t)), float(self.tu(t))
        self.ob.hide_render = v < .02
        k = self.k * (.35 + .65 * v) * (1 + .22 * np.sin(t * 5.3 + self.f) + .9 * q * (np.sin(self.f * 7 + math.floor(t * 9) * 1.7) > .55))
        self.ob.data.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()
        DE._saada(self.m, "teho", 7.0 * v * (1 + .8 * q))


def kulje(o, h, maa, pisteet, askeleet, hetket, seis_suunta=None, kumara=.12, pituus=.80, a=1.4, sile=5, rauha=.7):
    """Kävelee murtoviivaa pitkin (maailman x, y) ja seisoo ennen ja jälkeen. hetket = (lähtö, pysähdys). Askel osuu annettuihin iskuihin, ja jalka pysyy paikallaan; matka säätyy askelista, joten viimeinen piste on aina perillä."""
    l0, l1 = hetket
    b = [q for q in askeleet if o.t0 - 4 < q < o.t1 + 4]
    e = M.Kavely(h.luut, "104_02", b, o.t, suunta=0.0, paikka=(0, 0), kumara=kumara, siemen=3, askelia=4, pituus=pituus)
    s = ME.seisoo(o, h, type("M", (), dict(uppo=0.0, __call__=lambda q, x, y: 0 * np.asarray(x, float)))(), 0.0, (0, 0), a=a, nop=.3, rauha=rauha, syv=0.0)
    w = S_(o.t, l0 - .25, l0 + .35) * (1 - S_(o.t, l1 - .35, l1 + .25))
    ds = np.cumsum(np.r_[0, np.linalg.norm(np.diff(e.L[:, [0, 2]], axis=0), axis=1)] * w)
    P = np.asarray(pisteet, float)
    L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    u = np.linspace(0, L_[-1], 200)
    Q_ = np.column_stack([M.gauss(np.interp(u, L_, P[:, j]), 9) for j in (0, 1)])
    Q_[0], Q_[-1] = P[0], P[-1]
    m = L_[-1] - ds[-1] + ds                                                          # lasketaan lopusta: viimeinen piste on perillä
    x, y = (np.interp(m, u, Q_[:, j]) for j in (0, 1))
    alle = m < 0
    d0 = (Q_[1] - Q_[0]) / np.linalg.norm(Q_[1] - Q_[0])
    x, y = np.where(alle, Q_[0, 0] + d0[0] * m, x), np.where(alle, Q_[0, 1] + d0[1] * m, y)
    dx, dy = np.gradient(Q_[:, 0]), np.gradient(Q_[:, 1])
    su = np.interp(np.clip(m, 0, L_[-1]), u, np.unwrap(np.arctan2(dx, -dy)))
    if seis_suunta is not None:
        loppu = seis_suunta + round((su[-1] - seis_suunta) / (2 * PI)) * 2 * PI
        k = S_(o.t, l1 - .3, l1 + .8)
        su = su * (1 - k) + loppu * k
    R = M.Ry(su)
    for l in e.G:
        U, _, V = np.linalg.svd(s.G[l] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None])
        e.G[l] = R @ (U @ V)
    e.L = np.column_stack([x, s.L[:, 1] * (1 - w) + e.L[:, 1] * w, -y])
    return TU.maahan(e, maa, sile=sile)


# ---------- pysäkki ----------

def y02b(o):
    """Klarinetti, pääteema duurissa: hän hengittää katoksen lasiin ja piirtää huuruun sormella talon niin kuin lapsi. Kun klarinetti jää yhteen säveleen, piirros haihtuu reunoilta sisään, viimeisenä ovi."""
    tp = T("muisto_pysahtyy")
    maa, ps = pysakilla(o, (5.55, 3.6), lahi=(-2, 9, -4, 8), katos=15.0, pyora=False, kiellot=[(5.5, 3.2, 3.5)])
    bpy.context.view_layer.update()

    def ruutu(q):
        V = np.array([q.matrix_world @ PY.Vector(c) for c in q.bound_box]) if hasattr(PY, "Vector") else np.array([list(q.matrix_world @ __import__("mathutils").Vector(c)) for c in q.bound_box])
        return V.min(0), V.max(0)
    la = max((ps.lasit[n].ob for n in ("vasen", "oikea")), key=lambda q: ruutu(q)[1][1])      # päätylasi merkin puolella
    p0, p1 = ruutu(la)
    la.hide_render = True
    for q in o.s.objects:                                                              # aikataulu ei saa olla piirroksen edessä
        if "aikataulu" in q.name.lower() or "juliste" in q.name.lower():
            a, b = ruutu(q)
            if b[1] > p0[1] - .12:
                q.hide_render = True
    keski, kulma = (p0 + p1) / 2, 0.0
    print("PAATYLASI", keski.round(3), (p1 - p0).round(3))
    # vain neljä viivaa, rauhallisesti: seinät, katto (harja klarinetin pitkällä sävelellä) ja ovi. Ikkunan ja savun hän muistaa vasta bussissa
    th = tahti(165.5) + .3
    vi = HL.talo_viivat([(tahti(161.5) + .25, tahti(162.5) - .15), (tahti(162.5), tahti(163) + .15), (tahti(163) + .35, tahti(164.5) + .10), (tahti(164.5) + .30, th)], HL.talo_kulmat((KOTI[0] - keski[0] - .04, 1.285 - keski[2])), vain=("vasen", "oikea", "katto", "ovi"))
    kk = (KOTI[0] - keski[0] - .02, 1.38 - keski[2])
    g = HL.Huurulasi(o, tuple(keski), (float(p1[0] - p0[0]), float(p1[2] - p0[2])), kulma, huuru=.05, hengitys=[(o.t0 - .2, kk, .25, 60)], piirros=vi, haihtuu=(tahti(166), o.t1 - tahti(166) - .15, .50), sakeus=.17)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = istumassa(o, h, ps, rauha=1.0)
    HL.kaantyy(e, -.85)
    HL.piirtaa(o, h, e, g, paino=lambda t: float(S_(t, o.t0 - .3, o.t0 + .9) * (1 - S_(t, th + .1, th + 1.1))))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .65, "ilo": .35 * float(S_(t, o.t0 + 1, tp) * (1 - S_(t, th, th + 1.4))), "suru": .55 * float(S_(t, th + .4, th + 1.9))})
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    valaise(o, h, ps, 34)
    c = np.array([KOTI[0] - .04, keski[1], 1.36])
    k = c + np.array([.10, 1.45, .10])
    o.kamera(lambda t, i: (k + np.array([0, -.16, 0]) * S_(t, o.t0, o.t1), c, 38), 5.6, lambda t, i: c + np.array([0, -.04, 0]), keinu=.25)


def syttyva(t):
    """Pysäkin lamppu herää huilun fraasissa yhtenä rauhallisena nousuna: täysi pimeys, hehku, täysi valo oboen alkaessa. 0..1"""
    a, b = T("muisto_huilu"), T("muisto_oboe")
    u = np.array([0, .10, .30, .55, .78, 1.0])
    x = float(M.pchip(a + (b - a) * u, np.log([.0008, .004, .030, .12, .36, 1.0]), np.array([min(max(t, a), b)]))[0])
    return math.exp(x) * float(S_(t, a + .04 * (b - a), a + .16 * (b - a)))


def pimeydesta(o, ps, yo):
    """Kaikki muu kuin lamppu tulee esiin vasta, kun silmä tottuu: yo(t) 0..1 = taivas ja kuu, lamppu(t) vetää mukanaan katoksen valon."""
    n = o.s.world.node_tree.nodes
    taivas = [(n[q].outputs[0], n[q].outputs[0].default_value) for q in ("hajavalo", "nakyva") if q in n]
    pinnat = [(m.node_tree.nodes["teho"].outputs[0], m.node_tree.nodes["teho"].outputs[0].default_value, m.name.startswith("Piste")) for m in bpy.data.materials if m.name.startswith(("Piste", "Katosvalo_m")) and m.use_nodes and "teho" in m.node_tree.nodes]
    # usvan, rännän ja hengityksen oma kajo on sekin yön valoa
    kajot = [(e.inputs["Strength"], e.inputs["Strength"].default_value, m.name.startswith("Huuru")) for m in bpy.data.materials if m.use_nodes for e in m.node_tree.nodes if e.type == "EMISSION" and not e.inputs["Strength"].is_linked]
    viime, kanta = {}, {}

    def f(t, i):
        x, la, na = float(yo(t)), syttyva(t), float(S_(t, T("muisto_oboe") - .1, T("muisto_oboe") + .5))
        for q, a in taivas:
            q.default_value = a * x
        for q, a, naytto in pinnat:
            q.default_value = a * (na if naytto else la)
        for q, a, henki in kajot:
            q.default_value = a * (la if henki else x)
        for q in o.s.objects:
            if q.type == "LIGHT" and q != ps.lamppu:
                if q.name not in viime or abs(q.data.energy - viime[q.name]) > 1e-6:   # joku muu asetti tehon tälle ruudulle
                    kanta[q.name] = q.data.energy
                k = la if q.name.startswith(("Lampusta", "Katosvalo")) else na if q.name.startswith("Nayton") else x
                q.data.energy = kanta[q.name] * k
                viime[q.name] = q.data.energy
    o.joka(f)


def y02(o):
    """Huilu yksin: täysi pimeys, jossa pysäkin lamppu herää ja räntä alkaa näkyä valossa. Oboe: valossa on pysäkki, ja hän istuu penkillä, otsalamppu sammuneena; pyörä nojaa katokseen. Sommittelu kuin laiturilla alussa, mutta lamppu on auringon tilalla ja märkä tie järven tilalla."""
    maa, ps = pysakilla(o, (-1.4, -12.0), lahi=(-7, 9, -13, 16), linjat=[((-1.4, -12.0), (3.6, 4), 2.6)], lamppu=syttyva)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = istumassa(o, h, ps)
    e.katso(keho((-6, 4, 1.0)), .5)
    DE.nayttele(o, h, e, .35, kangas=False)
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    PY.Otsalamppu(o, h, sytytys=0.0)
    valaise(o, h, ps, 26)
    pimeydesta(o, ps, lambda t: S_(t, tahti(156), T("muisto_oboe") + .6))
    o.kamera(lambda t, i: (np.array([-1.4, -12.0 + .7 * S_(t, o.t0 - 1, o.t1 + 2), 1.55]), np.array([2.5, 6, 2.35]), 27), None, keinu=.3)


def y03(o):
    """Neljä torvea pp: lampun valo hänen kasvoillaan. Viulut hiipivät: pimeässä hänen takanaan aukeaa kaksi keltaista silmää."""
    tv = T("viulut_hiipivat")
    maa, ps = pysakilla(o, (3.6, -.6), lahi=(-3, 11, -5, 10), katos=16.0, pyora=False)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = istumassa(o, h, ps, rauha=1.2)
    ka = keho((-3.0, -1.2, 1.0))
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .45, "hellyys": .35})
    HU.Huuru(o, h, vali=2.7, voima=1.4)
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    valaise(o, h, ps, 34)
    # silmät metsän pimeässä lasin takana
    kp = kelo(8.75, 2.30, maa, .95)
    lah = tv + 1.05                                                                    # avaa silmät, katsoo hetken ja lähtee äänettä merkille
    ra = rata_pisteista([tuple(kp), kp + np.array([-.3, .9, .35]), (7.6, 4.6, 2.75), (6.2, 5.6, 3.2), (4.4, 6.2, 3.3), (2.5, 6.4, 3.2)], lahto=lah, v=4.6)
    p = PO.Pollo(o, PO.lentaa(ra, o.t0, o.t1, lahto=lah, suunta_alku=-1.05), hohto=0.0)
    alku = p.tila
    p.tila = lambda t: {**alku(t), "silma": float(1 - S_(t, tv, tv + .5))}
    o.joka(lambda t, i: p.hohda(5.0 * float(S_(t, tv, tv + .5) * (1 - S_(t, lah + .2, lah + .8)))))
    k = o.sile(h.P["head"], 1.4)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-1.75 + .15 * S_(t, o.t0, o.t1), -1.35, .06]), k[min(i, len(k) - 1)] + np.array([.55, .42, .06]), 46), 2.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([-.08, 0, .04]) if t < tv + .4 else np.array([8.6, 2.3, 1.9]), keinu=.25)


def _kaanon():
    """Ensimmäinen ääni ja sitä matkiva toinen: hän kääntää päänsä, ja kaksi tahtia myöhemmin pöllö."""
    a = T("K_kaanon") + 1.1
    return a, a + tahti(174) - tahti(172)


def y04(o):
    """Kaanon ppp: hän kääntää hitaasti päänsä kohti merkkiä. Hetken päästä pöllö merkin päällä kääntää omansa häneen, niin kuin toinen ääni seuraa ensimmäistä."""
    t1, t2 = _kaanon()
    maa, ps = pysakilla(o, (2.7, -2.2), lahi=(-4, 9, -6, 11), katos=15.0, pyora=False)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = istumassa(o, h, ps, rauha=1.2)
    n = S_(o.t, t1, t1 + 1.5)[:, None]
    ka = keho((-3.0, -.8, 1.1)) * (1 - n) + keho((*MERKKI, 2.75)) * n
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .35 * (1 - S_(t, t1, t1 + 2)), "hellyys": .3 + .3 * S_(t, t1 + 1, t1 + 3)})
    HU.Huuru(o, h, vali=2.8, voima=1.2)
    PY.Otsalamppu(o, h, sytytys=0.0)
    valaise(o, h, ps, 30)
    f = kohti_miesta(h, o, ps)
    pollo_merkilla(o, ps, lambda t: ((1 - S_(t, t2, t2 + 1.1)) * -2.3 + S_(t, t2, t2 + 1.1) * f(t)[0], f(t)[1] * float(S_(t, t2, t2 + 1.1)), 0.0))
    o.kamera(lambda t, i: (np.array([2.75 + .15 * S_(t, o.t0, o.t1), -2.15 + .25 * S_(t, o.t0, o.t1), 1.42]), np.array([4.78, 2.6, 1.86]), 37), 5.6, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] if t < t2 - .3 else np.array([*MERKKI, 2.85]), keinu=.25)


def y04b(o):
    """Uusia ääniä: pöllö läheltä lampun valossa. Se katsoo häneen, räpäyttää ja kallistaa aavistuksen."""
    maa, ps = pysakilla(o, (5.1, 1.9), lahi=(-2, 9, -4, 9), pyora=False)
    t = T("K_tihenee")
    f = lambda q: (.10 + .10 * math.sin(q * .7), .30, .16 * float(S_(q, t + 2.6, t + 3.2)))
    pollo_merkilla(o, ps, f, suunta=.35)
    DE._ei_heijastu(o)
    c = np.array([*MERKKI, 2.88])
    o.kamera(lambda q, i: (np.array([4.95, 1.95, 2.42]) + np.array([-.10, .12, .04]) * S_(q, o.t0, o.t1), c + [0, 0, -.02], 62), 3.2, lambda q, i: c + [.03, -.12, .02], keinu=.25)


def y04c(o):
    """Sellot nousevat laulamaan: sama profiili kuin alussa, nyt lampun valossa. Pieni hymy."""
    maa, ps = pysakilla(o, (4.1, -.7), lahi=(-3, 10, -5, 8), katos=15.0, pyora=False)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = istumassa(o, h, ps, rauha=1.2)
    ka = keho((*MERKKI, 2.75))
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .6, "ilo": .08 + .30 * S_(t, o.t0 + .2, o.t0 + 1.4)})
    HU.Huuru(o, h, vali=2.4, voima=1.2)
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    valaise(o, h, ps, 36)
    k = o.sile(h.P["head"], 1.4)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-1.62, .62 - .12 * S_(t, o.t0, o.t1), .02]), k[min(i, len(k) - 1)] + np.array([0, .10, .03]), 50), 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([-.07, .04, .04]), keinu=.3)


KOLMIOT = [tahti(q + j / 6) for q in range(170, 202) for j in range(6)]


def y05(o):
    """Askellus: hän kiertää merkkiä, askel joka näppäyksellä, katse pöllössä. Pöllön pää kääntyy perässä huilujen kolmijaossa. Katkossa hän pysähtyy kesken kierroksen ja kääntyy sitä kohti."""
    kat = T("askellus_katko")
    maa, ps = pysakilla(o, (.1, 8.4), lahi=(-4, 9, -4, 12))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet() if o.t0 - 1.0 < q < kat + .1]
    e = AS.Askellus(o, h, maa, kehan_askeleet(MERKKI, 1.45, math.radians(-58), math.radians(158), b, .8), kumara=.10)
    tarkkaa(e, keho((*MERKKI, 2.85)))
    DE.nayttele(o, h, e, .35)
    h.ilmeile(o.ruudut, o.t, lambda t: KATSOO)
    HU.Huuru(o, h, vali=1.9, voima=1.1)
    PY.Otsalamppu(o, h, sytytys=0.0)
    valaise(o, h, ps, 34)
    f = kohti_miesta(h, o, ps, jako=KOLMIOT)
    pollo_merkilla(o, ps, lambda t: (*f(t), 0.0))
    o.kamera(lambda t, i: (np.array([-.9 + .4 * S_(t, o.t0, o.t1), 9.3 - .5 * S_(t, o.t0, o.t1), 2.25]), np.array([4.15, 3.7, 1.52]), 30), None, keinu=.35)


def _jahmetty(o, kulma, R, siirto):
    """Hän seisoo kesken askeleen paikallaan ja katsoo pöllöön."""
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    p = MERKKI + R * np.array([math.cos(kulma), math.sin(kulma)])
    d = MERKKI - p
    return h, p, math.atan2(d[0], -d[1]) + siirto


def y06(o):
    """Hakkaus: yksi sävel jää yksin, ja molemmat jähmettyvät. Näytön piste vilkkuu sävelen tahdissa: 1 MIN. Hän ei katso sitä."""
    maa, ps = pysakilla(o, (3.75, -4.0), lahi=(-4, 9, -6, 10), pyora=False)
    h, p, su = _jahmetty(o, math.radians(158), 1.45, -.75)
    e = seisoo(o, h, maa, su, p, a=1.2, nop=.10, rauha=1.4)
    tarkkaa(e, keho((*MERKKI, 2.85)))
    DE.nayttele(o, h, e, .35)
    h.ilmeile(o.ruudut, o.t, lambda t: KATSOO)
    PY.Otsalamppu(o, h, sytytys=0.0)
    valaise(o, h, ps, 40)
    f = kohti_miesta(h, o, ps)
    pollo_merkilla(o, ps, lambda t: (*f(o.t0 + .5), 0.0))
    n = ps.naytto.isa.location
    n = np.array([n[0], n[1], n[2]])
    ta, tb = o.t0 + .39 * (o.t1 - o.t0), o.t0 + .60 * (o.t1 - o.t0)
    o.kamera(lambda t, i: (np.array([3.75 - .10 * S_(t, o.t0, o.t1), -4.0, 1.80]), np.array([4.88, 4.0, 2.14]), 42), 3.2, lambda t, i: n + [0, -.05, 0] if t < ta else n * (1 - S_(t, ta, tb)) + np.array([*p, 1.8]) * S_(t, ta, tb), keinu=.15)


def y07(o):
    """Askellus palaa, sellot laulavat: hän jatkaa kierrosta, vaihtaa äkkiä suuntaa ja koettaa, huijaako se pöllöä. Pöllön pää tulee perässä. Hänen kasvonsa tolpan takaa, ja maailma kääntyy niiden takana."""
    maa, ps = pysakilla(o, tuple(MERKKI), lahi=(-5, 9, -3, 11), pyora=False, kiellot=[(*MERKKI, 3.6)])
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet() if o.t0 - .1 < q < o.t1 + .1]
    n1 = max(3, 2 * round(.18 * len(b)) + 1)                                               # eteenpäin (pariton: käännös alkaa sisäjalalla), käännös merkkiä kohti, takaisin ja lähemmäs
    n2 = max(3, round(.30 * len(b)))
    a0, a1, a2 = math.radians(158), math.radians(212), math.radians(168)
    c = lambda q, R: MERKKI + R * np.array([math.cos(q), math.sin(q)])
    p0, p1 = c(a0, 1.45), c(a1, 1.40)
    d = MERKKI - p0
    s1, s2 = a1 + PI + .35, a1 + 2 * PI - .35                                              # kehän suunta tulo- ja paluumatkalla
    A = AS.askeleet(p0, math.atan2(d[0], -d[1]) - .75, [(*c(q, 1.42), q + PI + .25) for q in np.linspace(a0, a1, n1 + 1)[1:-1]] + [(*p1, s1)], b[:n1])
    A = AS.jatka(A, AS.askeleet(p1, s1, [(*p1, s1 + (s2 - s1) * (j + 1) / (n2 - 1)) for j in range(n2 - 1)] + [(*p1, s2)], b[n1:n1 + n2], "L", leveys=.16))
    m = len(b) - n1 - n2
    lahe = [(*c(q, R), q + 2 * PI - .25 - (PI / 2 - .25) * float(S_(j, m - 4, m - 1))) for j, (q, R) in enumerate(zip(np.linspace(a1, a2, m + 1)[1:], np.linspace(1.40, .95, m + 1)[1:]))]
    A = AS.jatka(A, AS.askeleet(p1, s2, lahe, b[n1 + n2:], "R" if n2 % 2 else "L"))
    e = AS.Askellus(o, h, maa, A, kumara=.10)
    tarkkaa(e, keho((*MERKKI, 2.85)), .9, .20, .62)
    DE.nayttele(o, h, e, .35)
    kk = b[min(n1 + n2 - 1, len(b) - 1)]
    h.ilmeile(o.ruudut, o.t, lambda t: {"tarkkana": 1.0, "vakava": .15 * (1 - float(S_(t, kk - .3, kk + .7))), "hellyys": .35 * float(S_(t, kk - .3, kk + .7))})
    HU.Huuru(o, h, vali=3.4, voima=.09, tuuli=(.30, .12, .0))                                        # hän on kasvot kameraan päin: huuru vain aavistus, ettei se peitä ilmettä
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    valaise(o, h, ps, 18, sivu=-1)
    f = kohti_miesta(h, o, ps, jako=KOLMIOT)
    pollo_merkilla(o, ps, lambda t: (*f(t), 0.0))
    k = o.sile(h.P["head"], .8)

    def kam(t, i):                                                                     # merkin toiselta puolelta: tolppa jää etualalle sivuun, ja kamera kiertyy hänen mukanaan
        c_ = k[min(i, len(k) - 1)]
        q = math.atan2(c_[1] - MERKKI[1], c_[0] - MERKKI[0]) + PI + .46
        return np.array([*(MERKKI + 1.30 * np.array([math.cos(q), math.sin(q)])), 1.50]), c_ + np.array([0, 0, -.05]), 44
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def y07b(o):
    """Toinen hakkaus: he ovat aivan lähekkäin. Kun sävel painuu puoliaskelen, pöllön pää kallistuu, ja hän kallistaa omansa."""
    tl, q_ = T("hakkaus_liukuu"), (o.t1 - T("hakkaus_liukuu")) / 3.9
    maa, ps = pysakilla(o, (3.6, 7.2), lahi=(-3, 10, -2, 11), pyora=False)
    h, p, su = _jahmetty(o, math.radians(168), .95, 0.0)
    e = seisoo(o, h, maa, su, p, a=1.2, nop=.10, rauha=1.4)
    tarkkaa(e, keho((*MERKKI, 2.86)), .95, .34)
    d = M.Ry(np.array(su)) @ np.array([0, 0, 1.0])
    n = S_(o.t, tl + 1.3 * q_, tl + 2.0 * q_)
    e.kaanna({"neck02": .3, "neck03": .6, "head": 1.0}, M.kierto_akselista(np.tile(d, (e.n, 1)), .30 * n))
    e.katse(keho((*MERKKI, 2.86)), 1.0)
    DE.nayttele(o, h, e, .35)
    h.ilmeile(o.ruudut, o.t, lambda t: {**KATSOO, "ilo": .75 * float(S_(t, tl + 1.4 * q_, tl + 2.3 * q_))})
    HU.Huuru(o, h, vali=2.6, voima=1.0)
    PY.Otsalamppu(o, h, sytytys=0.0)
    valaise(o, h, ps, 44, sivu=-1)
    f = kohti_miesta(h, o, ps)
    pollo_merkilla(o, ps, lambda t: (f(o.t0 + .5)[0], f(o.t0 + .5)[1], .52 * float(S_(t, tl, tl + .7))))
    o.kamera(lambda t, i: (np.array([3.35 + .12 * S_(t, o.t0, o.t1), 7.25 - .25 * S_(t, o.t0, o.t1), 1.86]), np.array([3.62, 4.1, 2.10]), 25), 5.6, lambda t, i: np.array([3.75, 4.1, 2.5]), keinu=.25)


# ---------- yömetsä ----------

def valokeila(o, h, sytytys=1.0, teho=1500, **k):
    ol = PY.Otsalamppu(o, h, sytytys=sytytys, teho=teho, aste=34, **k)
    return ol


def osuma(o, h, pollo, rata, teho=60):
    """Otsalampun keila osuu pöllöön: valo hänen päästään, vain pöllölle."""
    v = N.valo(o.s, (0, 0, 2), (0, 0, 3), teho, .25, (.96, .97, 1.0), "Keila pollossa")
    v.visible_glossy = False
    def f(t, i):
        p, k = h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, 0, .12]), np.asarray(rata(t), float) + [0, 0, .2]
        d = np.linalg.norm(k - p)
        v.location = tuple(k + (p - k) / d * min(d, 2.2))
        N.kohti(v, tuple(k))
    o.joka(f)
    AL.vain(o, (v,), [pollo.ob])
    DE._ei_heijastu(o)
    return v


def metsassa(o, lahi, kam, alue, kiellot=(), linjat=(), lisat=(), sade=.45, tiheys=.050, ala=((0, 0, 3.0), (9, 11, 3.6)), kaista=(-20, 160), pysakki=False):
    """Petäjikkö pysäkin takana yöllä: vain kuu ja hänen lamppunsa."""
    HM.yo(o)
    maa, P, m = HM.harju(o, lahi=lahi, kiellot=[(kam[0], kam[1], 1.6), *kiellot], linjat=linjat, lisat=lisat, alue=alue, tiheys=tiheys, kaista=kaista, pysakki=pysakki)
    HM.rantasade(o, ala[0], ala[1], maa, m, sade)
    return maa


def juoksee(o, h, maa, suunta, paikka, kumara=.20, pituus=1.05):
    """Juoksu petäjikössä: askel neljäsosilla, kädet lähellä vartaloa."""
    return TU.maahan(M.Kavely(h.luut, "35_17", [q for q in TU.puolet(4) if o.t0 - 3 < q < o.t1 + 3], o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), kumara=kumara, siemen=3, askelia=2, pituus=pituus), maa, vara=.03)


def juoksuun(o, h, maa, s, su, l0, l1, pituus=1.0, kumara=.18):
    """Seisoma-asento s (Askellus) vaihtuu juoksuksi suuntaan su hetkien l0 ja l1 välissä; juoksu lähtee siitä, missä hän seisoo."""
    e = M.Kavely(h.luut, "35_17", [q for q in TU.puolet(4) if o.t0 - 3 < q < o.t1 + 3], o.t, suunta=su, paikka=(0, 0), kumara=kumara, siemen=3, askelia=2, pituus=pituus)
    w = S_(o.t, l0, l1)
    for l in e.G:
        U, _, V = np.linalg.svd(s.G[l] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None])
        e.G[l] = U @ V
    ds = np.cumsum(np.r_[0, np.linalg.norm(np.diff(e.L[:, [0, 2]], axis=0), axis=1)] * w)
    x, z = s.L[:, 0] + ds * math.sin(su), s.L[:, 2] + ds * math.cos(su)
    ylla = s.L[:, 1] - M.gauss(np.asarray(maa(s.L[:, 0], -s.L[:, 2]), float), 6)
    e.L = np.column_stack([x, ylla * (1 - w) + e.L[:, 1] * w + M.gauss(np.asarray(maa(x, -z), float), 6), z])
    return pohjat(e, maa)


def y08(o):
    """Triangelin ensimmäinen lyönti: otsalamppu syttyy. Pöllö irtoaa merkistä äänettömin siivin. Hän huomaa sen: ensin silmät, sitten pää, hartiat ja jalat. Vasta kun se on jo puiden välissä, hän lähtee perään."""
    t0, k_ = T("fis_urkupiste"), (o.t1 - o.t0) / 5.9
    maa, ps = pysakilla(o, (3.0, -4.2), lahi=(-13, 9, -7, 16), pyora=False, linjat=[((3.0, -4.2), (-7, 14), 1.8), ((4.1, 4.1), (-9, 20), 1.7)], sade=.6)
    h, p, su0 = _jahmetty(o, math.radians(168), .95, 0.0)
    su = math.atan2(-.62, -.78) + 2 * PI                                                  # kohti metsää: -x ja +y, vasemman kautta
    irti, lah = t0 + .35 * k_, t0 + 1.95 * k_
    s = AS.Askellus(o, h, maa, AS.kaannos(p, su0, su, irti + .55 * k_, 1.15 * k_), a=1.2, nop=.15, rauha=1.0)
    e = juoksuun(o, h, maa, s, su, lah - .10, lah + .55 * k_)
    rata = rata_pisteista([(*MERKKI, 2.6), (3.0, 4.9, 2.75), (.2, 7.2, 2.55), (-3.6, 11.5, 2.4), (-8.0, 18.0, 3.0), (-11, 27, 3.6), (-12, 40, 4.2)], lahto=irti, v=4.4)
    ka = lambda viive: (lambda q: np.vstack([q, q[-1:]])[:e.n])(np.array([keho(rata(t - viive) + [0, 0, .2]) for t in o.t]))
    e.katso(ka(.30) - [0, .25, 0], .75)
    e.katse(ka(.10), 1.0)
    DE.nayttele(o, h, e, .4)
    h.ilmeile(o.ruudut, o.t, lambda t: KATSOO)
    HU.Huuru(o, h, vali=1.3, voima=1.2)
    valokeila(o, h, lambda t: S_(t, t0 - .01, t0 + .03), teho=2200)
    valaise(o, h, ps, 15)
    osuma(o, h, pol := PO.Pollo(o, PO.lentaa(rata, o.t0, o.t1, lahto=irti, suunta_alku=.35 - 1.5, paa=lambda t: (0, 0, 0)), kiilto=tuple(ps.lampun_paikka)), rata, 40)
    PY.yoilma(o, keski=(-3, 14, 3), koko=(40, 50, 9), tiheys=.003)
    kk = o.sile(h.P["root"], .8)

    def kam(t, i):                                                                     # kun hän lähtee, kamera lähtee mukaan ja jää pari metriä jälkeen
        c, u = kk[min(i, len(kk) - 1)], float(S_(t, lah - .2, lah + 2.2 * k_))
        d = np.array([-.62, .78, 0])
        g = np.array([3.1, 5, 1.95]) * (1 - u) + (c + d * 6.0 + [0, 0, 1.15]) * u
        return np.array([3.1, -3.2, 1.60]) * (1 - u) + (c - d * 4.6 + np.array([.9, .3, .62])) * u, g, 34
    o.kamera(kam, None, keinu=.8)


REITTI = [(-9.0, 26.0), (-13.5, 33.0), (-9.5, 40.5), (-14.0, 48.0), (-10.5, 56.0), (-14.5, 64.0), (-12, 74)]


def _pujottelu(o, maa, v, t0, kork):
    P = [(x, y, float(maa(x, y)) + kork + .35 * math.sin(j * 1.9)) for j, (x, y) in enumerate(REITTI)]
    return rata_pisteista(P, v=v, t0=t0)


def y08b(o):
    """Kaanon jatkuu: pöllö pujottelee petäjien välistä kohti katsojaa, valokeila sen perässä, hän keilan perässä. Sama reitti hetken jäljessä."""
    kam = (-11.2, 53.5)
    maa = metsassa(o, (-20, -4, 28, 58), kam, (-42, 30, 4, 110), linjat=[((a[0], a[1]), (b[0], b[1]), 1.25) for a, b in zip(REITTI, REITTI[1:])] + [(kam, (-11.6, 40), 1.5)], ala=((-11.5, 46, 1.2), (6, 9, 3.0)))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = juoksee(o, h, maa, PI + .06, (-11.0, 24.5))
    r = _pujottelu(o, maa, 5.6, o.t0 - 1.2, 2.0)
    ka = np.array([keho(r(t)) for t in o.t])
    e.katso(np.vstack([ka, ka[-1:]])[:e.n], .8)
    DE.nayttele(o, h, e, .4, kangas=False)
    HU.Huuru(o, h, vali=.9, voima=1.2)
    valokeila(o, h, teho=2400)
    b = DE.seuraa(o, h, (2.2, -2.4, 2.8), (0, 0, 1.2), 40, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    pol = PO.Pollo(o, PO.lentaa(r, o.t0, o.t1), kiilto=lambda t: tuple(h.P["head"][min(int(round((t - o.t0) * N.FPS)), len(h.P["head"]) - 1)]))
    osuma(o, h, pol, r, 70)
    ed = N.valo(o.s, (0, 0, 2), (0, 0, 3), 30, .5, (.60, .74, 1.0), "Kuu pollossa")
    ed.visible_glossy = False
    o.joka(lambda t, i: (setattr(ed, "location", tuple(np.asarray(r(t), float) + [1.0, 2.0, 1.2])), N.kohti(ed, tuple(np.asarray(r(t), float) + [0, 0, .2]))))
    AL.vain(o, (ed,), [pol.ob])
    z = float(maa(*kam))
    PY.yoilma(o, keski=(-11, 44, z + 3), koko=(34, 40, 9), tiheys=.010)
    o.kamera(lambda t, i: (np.array([*kam, z + 1.15]), np.array([-11.4, 40, z + 1.9]), 30), None, keinu=.6)


def y08c(o):
    """Äänet lähempänä toisiaan: sivulta runkojen läpi. Pöllö liukuu edellä, hän juoksee nauraen perässä, rungot vilisevät välissä."""
    maa = metsassa(o, (-20, -5, 24, 56), (-7.0, 30), (-42, 30, 0, 100), linjat=[((-14.5, 20), (-14.5, 66), 1.35), ((-7.0, 24), (-7.0, 56), .9)], tiheys=.060, ala=((-12, 38, 1.4), (6, 10, 3.0)))
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = juoksee(o, h, maa, PI, (-14.5, 27.0))
    k = o.sile(np.column_stack([e.L[:, 0], -e.L[:, 2], e.L[:, 1]])[:len(o.t)], .8)
    r = lambda t: np.array([-14.0 + .5 * math.sin(t * 2.0), np.interp(t, o.t, k[:, 1]) + 3.4, float(maa(-14.0, float(np.interp(t, o.t, k[:, 1])) + 3.4)) + 1.72 + .15 * math.sin(t * 1.3)])
    ka = np.array([keho(r(t)) for t in o.t])
    e.katso(np.vstack([ka, ka[-1:]])[:e.n], .8)
    DE.nayttele(o, h, e, .4)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": 1.0})
    HU.Huuru(o, h, vali=.9, voima=1.2)
    valokeila(o, h, teho=1800)
    a = DE.seuraa(o, h, (2.6, 1.4, 1.9), (0, 0, 1.3), 30, .9, (.80, .88, 1.0), "Keilan kajo")
    b = DE.seuraa(o, h, (-2.2, -2.4, 2.8), (0, 0, 1.2), 50, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    osuma(o, h, PO.Pollo(o, PO.lentaa(r, o.t0, o.t1, taajuus=2.3), kiilto=lambda t: tuple(np.array([-12, float(np.interp(t, o.t, k[:, 1])), 3.0]))), r, 60)
    PY.yoilma(o, keski=(-12, 40, 1.5), koko=(30, 60, 9), tiheys=.007)
    kam = lambda t, i: (np.array([-7.0, k[min(i, len(k) - 1), 1] + 1.0, k[min(i, len(k) - 1), 2] + .35]), np.array([-14.4, k[min(i, len(k) - 1), 1] + 1.9, k[min(i, len(k) - 1), 2] + .62]), 34)
    o.kamera(kam, None, keinu=1.0)


AUKIO = np.array([-13.0, 78.0])


def y09(o):
    """Kaanonin huippu ja triangelin tremolo: harjun laen aukio aivan tien vieressä. Pöllö kaartaa hänen yllään valokeilassa, ja räntä kimaltaa keilassa kuin tähdet."""
    maa = metsassa(o, (-21, -5, 68, 90), AUKIO + [1.6, -6.2], (-46, 30, 40, 150), kiellot=[(*AUKIO, 6.4)], linjat=[(tuple(AUKIO + [1.6, -6.2]), tuple(AUKIO + [0, 6]), 2.2)], sade=1.0, ala=((*AUKIO, 3.6), (7, 7, 4.2)), kaista=(20, 180))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    z = float(maa(*AUKIO))
    w = 2 * PI / 4.6
    r = lambda t: np.array([AUKIO[0] + 2.7 * math.cos(1.2 + w * (t - o.t0)), AUKIO[1] + 2.7 * math.sin(1.2 + w * (t - o.t0)), z + 2.75 + .35 * math.sin(1.1 * (t - o.t0))])
    e = seisoo(o, h, maa, PI - .2, AUKIO, a=1.4, nop=.6, rauha=.6)
    ka = np.array([keho(r(t)) for t in o.t])
    ka = np.vstack([ka, ka[-1:]])[:e.n]
    e.katso(ka, .95)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": 1.0})
    HU.Huuru(o, h, vali=1.2, voima=1.2)
    valokeila(o, h, teho=2600)
    b = DE.seuraa(o, h, (2.4, 1.8, 2.4), (0, 0, 1.2), 46, 1.2, (.55, .70, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    osuma(o, h, PO.Pollo(o, PO.lentaa(r, o.t0, o.t1, liukuu=lambda t: 1.0 if (t - o.t0) % 2.4 > .9 else 0.0), kiilto=lambda t: (*AUKIO, z + 1.75)), r, 110)
    PY.yoilma(o, keski=(*AUKIO, z + 4), koko=(30, 30, 9), tiheys=.012)
    tri = T("triangeli_trilli")
    ME.Kiteet(o, (*AUKIO, z + 3.0), (4.5, 4.5, 2.6), n=5200, koko=.0030, putoa=.6, valke=lambda t: .9 * S_(t, tri - .1, tri + .5), vari=(.86, .92, 1.0), teho=9.0)
    c = AUKIO + [1.6, -6.2]
    o.kamera(lambda t, i: (np.array([*c, z + .85]), np.array([AUKIO[0], AUKIO[1] + 1.5, z + 2.25]), 22), None, keinu=.5)


def y10(o):
    """Leimahdus ja tyhjää: hän katsoo yhä sinne, minne pöllö meni. Notkahduksessa hän huomaa bussin tulevan tietä pitkin pysäkille, josta hän on lähtenyt: silmät, pää ja sitten koko mies kääntyy sitä kohti."""
    tn = T("fis_notkahdus")
    p10 = np.array([-6.0, AUKIO[1]])                                                    # tien pientareella: tie jatkuu hänen vierestään pysäkille asti
    kam = p10 + [.75, 3.3]
    maa = metsassa(o, (-12, 5, 60, 84), kam, (-46, 34, -30, 130), kiellot=[(*p10, 3.4)], linjat=[(tuple(kam), (5.0, -8), 2.6), (tuple(kam), (-3.0, 10), 2.0)], sade=.5, ala=((*p10, 3.0), (7, 8, 3.6)), kaista=(-160, 120), pysakki=True)
    PY.Pysakki(o, huurre=.30, rivit=rivit, piste=hakkaa).lamppu.visible_glossy = True
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    z = float(maa(*p10))
    # bussi tulee tien omaa kaarretta pitkin ja on otoksen lopussa juuri ennen pysäkkiä
    rb = bussin_rata(o.t1 + 1.8, maa, 15.0)
    su0, su1 = 2.05, .62                                                                  # poikittain kameraan, sitten bussia kohti: kasvot jäävät sivulta näkyviin
    e = AS.Askellus(o, h, maa, AS.kaannos(p10, su0, su1, tn + .10, 1.05), a=1.6, nop=.35, rauha=.9)
    n1, n2 = S_(o.t, o.t0 + .21 * (o.t1 - o.t0), o.t0 + .42 * (o.t1 - o.t0))[:, None], S_(o.t, tn - .10, tn + .55)[:, None]
    n3 = S_(o.t, tn - .22, tn + .05)[:, None]                                              # silmät ensin
    lintu = keho((*(p10 + [3.2, 1.6]), z + 4.0)) * (1 - n1) + keho((*(p10 + [3.2, -.4]), z + 2.7)) * n1
    bu = np.array([keho((*rb(t)[:2], rb(t)[2] + 1.6)) for t in o.t])
    bu = np.vstack([bu, bu[-1:]])[:e.n]
    pa = e.P()["head"]
    yks = lambda q: (q - pa) / np.linalg.norm(q - pa, axis=1, keepdims=True) * 4 + pa       # suunnat yhtä kaukaa: katse kulkee kaarta, ei hyppää
    e.katso(yks(lintu) * (1 - n2) + yks(bu) * n2, .9)
    e.katse(yks(lintu) * (1 - n3) + yks(bu) * n3, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": .85 * (1 - S_(t, tn - 1.2, tn)), "suru": .25 * S_(t, tn, tn + .8), "vakava": .8 * S_(t, tn, tn + .6)})
    PY.Otsalamppu(o, h, sytytys=.35, teho=2400, aste=34).valo.data.volume_factor = 0
    a = DE.seuraa(o, h, (1.6, 2.4, 1.9), (0, 0, 1.4), 26, .8, (.80, .88, 1.0), "Keilan kajo")
    b = DE.seuraa(o, h, (-2.2, -2.4, 2.8), (0, 0, 1.2), 40, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    PY.Bussi(o, rb, maa=maa, teho=2600, sisa=1.0, poly=0, kaukaa=1.0)
    PY.yoilma(o, keski=(-6, 30, 3), koko=(40, 150, 10), tiheys=.006)
    k = o.sile(h.P["head"], 1.4)
    o.kamera(lambda t, i: (np.array([*(kam - [.0, .3 * S_(t, o.t0, o.t1)]), z + 1.50]), k[min(i, len(k) - 1)] + np.array([.34, 0, .02]), 46), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def bussin_rata(t_ohi, maa, v=17.0, x=1.55):
    """Bussi ajaa harjutietä +y-suuntaan tien omaa kaarretta ja korkeutta pitkin ja on pysäkin kohdalla hetkellä t_ohi."""
    y_ = np.arange(-400, 700, 2.0)
    k = M.gauss(maa.kaista(y_), 4)
    d = np.gradient(k, y_)

    def r(t):
        y = v * (t - t_ohi)
        return float(np.interp(y, y_, k)) + x, y, float(maa.tie_z(y)), math.atan2(1.0, float(np.interp(y, y_, d)))
    return r


def y11(o):
    """Nousu iskuun: hän juoksee takaisin pysäkille, ja kamera juoksee hänen kannoillaan. Edessä runkojen välissä pysäkin lamppu, ja sen takaa bussin valot tulevat vastaan ja kasvavat iskuun asti."""
    ti = T("isku_fis")
    p0, su = np.array([-13.5, 40.0]), math.atan2(.27, .96)
    d = np.array([math.sin(su), -math.cos(su)])                                          # juoksun suunta maan tasossa
    sv = np.array([-d[1], d[0]])
    loppu = p0 + d * 22
    maa = metsassa(o, (-20, 2, 14, 48), p0 - d * 4, (-44, 34, -70, 70), linjat=[(tuple(p0 - d * 6), tuple(loppu), 1.7), (tuple(p0 + d * 4), (1.6, -30), 1.1)], sade=.7, ala=((-9, 26, 2.6), (7, 12, 3.6)), kaista=(-130, 90), tiheys=.055, pysakki=True)
    PY.Pysakki(o, huurre=.30, rivit=rivit, piste=hakkaa).lamppu.visible_glossy = True
    ME.pyora_lumessa(o, 4.05, -2.75, -.06, -.02).ketju_irti = lambda t: (.30, .010)          # sama pyörä nojaa katokseen kuin seuraavassa kuvassa
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = juoksee(o, h, maa, su, tuple(p0), kumara=.24, pituus=1.25)
    r = bussin_rata(ti, maa)
    bu = np.array([keho((*r(t)[:2], 1.7)) for t in o.t])
    e.katso(np.vstack([bu, bu[-1:]])[:e.n], .5)
    DE.nayttele(o, h, e, .5)
    HU.Huuru(o, h, vali=.8, voima=1.2)
    valokeila(o, h, teho=1300)
    a = DE.seuraa(o, h, (float(-d[0] * 2.6 + sv[0] * 1.6), float(-d[1] * 2.6 + sv[1] * 1.6), 2.5), (0, 0, 1.1), 46, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    PY.Bussi(o, r, maa=maa, teho=5200, poly=0, kaukaa=1.0)
    PY.yoilma(o, keski=(-6, 0, 4), koko=(44, 130, 12), tiheys=.009)
    r_ = np.asarray(h.P["root"], float)[:len(o.t)]
    k = np.column_stack([np.polyval(np.polyfit(o.t, r_[:, j], 1), o.t) for j in range(3)])            # tasainen vauhti hänen tahdissaan

    def kam(t, i):
        c, u = k[min(i, len(k) - 1)], float(S_(t, o.t0, o.t1))
        x = c[:2] - d * (3.7 - .7 * u) + sv * .75
        return np.array([*x, c[2] + .28]), np.array([*(c[:2] + d * 9 + sv * 1.1), c[2] + .30]), 28
    o.kamera(kam, None, keinu=1.4)


def y11b(o):
    """ISKU: yksi laaja kuva. Valaistu tyhjä katos, bussi menee hidastamatta ohi, ja hän tulee petäjiköstä tien toiselta puolelta muutaman metrin liian myöhään."""
    ti = T("isku_fis")
    maa, ps = pysakilla(o, (8.0, -11.0), lahi=(-13, 10, -13, 14), linjat=[((8.0, -11.0), (-6, 8), 3.4)], sade=.8, kiellot=[(8.4, -10.6, 3.6)])
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet(4) if o.t0 - 3 < q < o.t1 + 3]
    su = math.atan2(.93, .36)
    e = M.Kavely(h.luut, "35_17", b, o.t, suunta=su, paikka=(0, 0), kumara=.20, siemen=3, askelia=2, pituus=1.1)
    s = ME.seisoo(o, h, maa, su, (0, 0), a=1.2, nop=.4, rauha=.6, syv=0.0)
    ts = o.t1 + 1.5                                                                    # juoksee vielä leikkauksessa: pysähdys on seuraavassa otoksessa
    w = 1 - S_(o.t, ts - .5, ts + .25)
    for l in e.G:
        U, _, V = np.linalg.svd(s.G[l] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None])
        e.G[l] = U @ V
    ds = np.r_[0, np.linalg.norm(np.diff(e.L[:, [0, 2]], axis=0), axis=1)] * w
    ete = np.array([math.sin(su), math.cos(su)])
    q = np.cumsum(ds)
    e.L = np.column_stack([-2.9 - (q[-1] - q) * ete[0], s.L[:, 1] * (1 - w) + e.L[:, 1] * w, -3.0 - (q[-1] - q) * ete[1]])
    pohjat(TU.maahan(e, maa, vara=0), maa)
    e.kadet_irti()
    r = bussin_rata(ti, maa)
    ka = np.array([keho((r(t)[0], r(t)[1] + 1.0, 1.8)) for t in o.t])
    e.katso(np.vstack([ka, ka[-1:]])[:e.n], .8 * S_(o.t, ti - .2, ti + .4))
    DE.nayttele(o, h, e, .4, kangas=False)
    HU.Huuru(o, h, vali=.9, voima=1.4)
    valokeila(o, h, teho=700)
    PY.Bussi(o, r, maa=maa)
    valaise(o, h, ps, 40)
    PY.yoilma(o, keski=(0, 10, 4), koko=(34, 100, 10), tiheys=.006)
    f = lambda t: .035 * math.exp(-max(t - ti, 0) * 3.0) * math.sin((t - ti) * 40) * (t >= ti)
    o.kamera(lambda t, i: (np.array([8.1, -10.9, 1.50 + f(t)]), np.array([.6, 4.0, 1.75 + f(t)]), 27), None, keinu=.5)


def y12(o):
    """c-molli: bussin nostama räntä pyörii, punaiset valot loittonevat märässä tiessä tien kaarretta pitkin. Hän juoksee tielle perään ja pysähtyy. Näyttö: 58 MIN."""
    ti, tc, su = T("isku_fis"), T("c_teema"), math.atan2(.93, .36)
    maa, ps = pysakilla(o, (1.5, -7.2), lahi=(-6, 9, -9, 16), linjat=[((1.5, -7.2), (1.5, 60), 3.6), ((1.5, -7.2), (-1.0, 130), 3.2), ((-.5, -1.6), (-9.0, 1.7), 1.2)], sade=lambda t: .5 + .5 * math.exp(-max(t - o.t0, 0) / 3.0))
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = M.Kavely(h.luut, "35_17", [q for q in TU.puolet(4) if o.t0 - 3 < q < o.t1 + 3], o.t, suunta=0.0, paikka=(0, 0), kumara=.18, siemen=3, askelia=2, pituus=1.1)
    s = ME.seisoo(o, h, maa, 0.0, (0, 0), a=1.2, nop=.35, rauha=1.0, syv=0.0)
    w = 1 - S_(o.t, tc - 1.0, tc - .15)
    ku = su + (PI + .05 - su) * S_(o.t, tc - .85, tc + .25)
    for l in e.G:
        U, _, V = np.linalg.svd(s.G[l] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None])
        e.G[l] = M.Ry(ku) @ (U @ V)
    q = np.cumsum(np.r_[0, np.linalg.norm(np.diff(e.L[:, [0, 2]], axis=0), axis=1)] * w)
    s.L[:, 1] -= np.asarray(maa(0.0, 0.0), float)
    e.L = np.column_stack([BUSSISTA[0] - (q[-1] - q) * math.sin(su), s.L[:, 1] * (1 - w) + e.L[:, 1] * w, -BUSSISTA[1] - (q[-1] - q) * math.cos(su)])
    pohjat(TU.maahan(e, maa, vara=0), maa)
    r = bussin_rata(ti, maa)
    bu = np.array([keho((*r(t)[:2], 1.7)) for t in o.t])
    e.katso(np.vstack([bu, bu[-1:]])[:e.n], .75)
    e.kadet_irti()
    DE.nayttele(o, h, e, .25)
    HU.Huuru(o, h, vali=1.0, voima=1.7)
    valokeila(o, h, teho=600)
    PY.Bussi(o, r, maa=maa)
    valaise(o, h, ps, 46)
    PY.yoilma(o, keski=(0, 40, 4), koko=(34, 160, 10), tiheys=.007)
    o.kamera(lambda t, i: (np.array([1.7 - .3 * S_(t, o.t0, o.t1), -7.4 + .8 * S_(t, o.t0, o.t1), 1.50]), np.array([3.0, 6, 1.85]), 30), None, keinu=.4)


def y12b(o):
    """Hidas teema: hän seisoo tiellä hengästyneenä, ja hänen takanaan on valaistu tyhjä katos. Punainen valo haihtuu kasvoilta. Pää painuu, ja kun matalat tulevat, hän nostaa katseensa tielle ja lähtee kävelemään."""
    te, tm = tahti(232), T("c_matala")
    kam = np.array([-4.5, -2.55])                                                        # hänen vierellään, katoksen päädyssä, nojaa pyörä: sekin jäi
    maa, ps = pysakilla(o, tuple(kam), lahi=(-6, 9, -7, 9), katos=22.0, linjat=[(tuple(kam), (5.3, -.6), 1.8), (tuple(kam), (4.0, -2.8), 1.2)], sade=.5)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet() if tm + .55 < q < o.t1 + 1.5]
    p = lambda j: (BUSSISTA[0] - .10 * j, BUSSISTA[1] + .55 * j)
    e = AS.Askellus(o, h, maa, AS.askeleet(BUSSISTA, PI + .05, [p(j + 1) for j in range(len(b))], b), a=1.2, rauha=.7, kumara=.12)
    e._hengita(2.6 * np.exp(-(o.t - o.t0) / 3.5))                                            # juoksun jälkeen rinta nousee
    al = S_(o.t, te - .2, te + 1.4) * (1 - S_(o.t, tm + .1, tm + 1.1))
    ka = keho((0, 45, 1.5)) * (1 - al)[:, None] + keho((-.3, 2.2, .15)) * al[:, None]
    e.katso(ka, .8)
    e.katse(ka, .9)
    e.kadet_irti()
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .55 * float(S_(t, te - .4, te + 1.2)), "vakava": .35 + .5 * float(S_(t, tm, tm + .8))})
    hu = HU.Huuru(o, h, vali=1.5, voima=1.1)
    valokeila(o, h, teho=420).ohita(hu.obs)
    valaise(o, h, ps, 38)
    pun = DE.seuraa(o, h, (.4, 4.2, 1.5), (0, 0, 1.45), 0, .8, (1.0, .045, .02), "Takavalojen kajo")
    AL.vain(o, (pun,), h.osat)
    pun.visible_glossy = False
    o.joka(lambda t, i: setattr(pun.data, "energy", 70 * math.exp(-(t - o.t0) / 1.4)))
    PY.yoilma(o, keski=(0, 10, 4), koko=(34, 60, 10), tiheys=.006)
    k = o.sile(h.P["root"], 1.2)
    o.kamera(lambda t, i: (np.array([*(kam + np.array([.45, .25]) * S_(t, o.t0, o.t1)), 1.45]), np.array([BUSSISTA[0], BUSSISTA[1] - .30 + 1.0 * float(S_(t, tm + .3, o.t1 + .6)), 1.36]), 40), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.35)


# ---------- harjutie ----------

def pylvas(o, maa, x, y, voima):
    """Katulamppu tien oikealla puolella, varsi tielle päin. voima(t) 0..1. Palauttaa valaisimen paikan."""
    z = float(maa(x, y))
    si, ku = N.aine("Lampputolppa", (.20, .21, .22), .5, .7), N.aine("Valaisimen kuori", (.05, .055, .06), .4, .4)
    a = np.linspace(0, PI / 2, 9)
    kaari = [(x - .55 + .55 * math.cos(q), y, z + 5.95 + .55 * math.sin(q)) for q in a]
    PY.Q.putki("lampputolppa", [(x, y, z - .3), (x, y, z + .9), (x, y, z + 4), *kaari, (x - 1.25, y, z + 6.54)], np.r_[.075, .070, .045, np.full(len(kaari), .036), .030], si, 16)
    c = np.array([x - 1.50, y, z + 6.53])
    PY.Q.laatikot("valaisin", [c], [(.62, .27, .085)], ku, viiste=.035)
    lasi = PY.Q.laatikot("valaisimen lasi", [c - [0, 0, .046]], [(.46, .20, .012)], PY.Q.m_valo(f"Pylvas_{y:.0f}", PY.LAMMIN, 46), viiste=.005)
    v = PY._spot(o, "Katulamppu", PY.LAMMIN, 138, .85, .11)
    v["keila"] = 1
    v.location = c - [0, 0, .07]
    v.visible_glossy = False
    o.joka(lambda t, i: (setattr(v.data, "energy", 2600 * float(voima(t))), setattr(lasi, "hide_render", float(voima(t)) < .05)))
    return c + [0, 0, .05]


def syttyy(t0, sammuu=None):
    """Lamppu syttyy täyteen kirkkauteen siinä ruudussa, jossa sävel alkaa, ja asettuu."""
    return lambda t: 0.0 if t < t0 - .5 / N.FPS else (float(np.interp(t - t0, [0, .08, .45, 1.2], [1.25, 1.25, .95, 1])) * (1.0 if sammuu is None else float(1 - S_(t, sammuu, sammuu + .25))))


HITAAT = [236, 237.5, 238, 239, 240, 241.5]                                              # hitaan teeman kuusi säveltä (C B As G B F) toisella kerralla; kohdat tarkistettu sointikuvasta, hetket tulevat tahtien ajoista


def pohjat(e, maa):
    """Kengänpohjat eivät painu tien sisään: keho nousee juuri sen verran kuin syvimmällä oleva kohta vaatii."""
    P, j = e.P(), e.luut
    ali = np.min([P[l][:, 1] - float(j[l]["paa"][1]) - np.asarray(maa(P[l][:, 0], -P[l][:, 2]), float) for l in ("foot.L", "foot.R", "toe2-1.L", "toe2-1.R")], 0)
    k = np.clip(.011 - ali, 0, .08)
    if e.n > 8:
        k = M.gauss(np.max([np.r_[np.full(max(0, -q), k[0]), k[max(0, q):e.n + min(0, q)], np.full(max(0, q), k[-1])] for q in range(-2, 3)], 0), 1.2)
    e.L[:, 1] += k
    return e


def tiella(o, h, maa, x, y, askeleet, pituus=.95, kumara=.12, suunta=PI, liike="104_02"):
    b = [q for q in askeleet if o.t0 - 3 < q < o.t1 + 3]
    e = TU.maahan(M.Kavely(h.luut, liike, b, o.t, suunta=suunta, paikka=(x, -y), kumara=kumara, siemen=3, askelia=4, pituus=pituus), maa, vara=0)
    return pohjat(e, maa)


def tieta(o, h, maa, y, askeleet, sivu=-.55, pituus=.60, kumara=.10, **k):
    """Raskas kävely tien suuntaan: askel jokaisella hetkellä, jalka pysyy asfaltissa siinä, mihin astui. y = missä hän on otoksen alussa, sivu = matka keskiviivasta."""
    b = [q for q in askeleet if o.t0 - 2.2 < q < o.t1 + 2.2]
    y0 = y - pituus * sum(q < o.t0 for q in b)
    p = lambda q: (float(maa.kaista(q)) + sivu, q)
    return AS.Askellus(o, h, maa, AS.askeleet(p(y0), PI, [p(y0 + pituus * (j + 1)) for j in range(len(b))], b), kumara=kumara, **k)


def otsavalo(o, h, voima=1.0):
    """Mihin otsalampun keila osuu: aurausviittojen heijastimet palauttavat sen."""
    def f(t, i):
        j = min(i, len(h.P["head"]) - 1)
        return [(h.P["head"][j] + np.array([0, .1, .05]), (0, 1, -.035), float(voima(t)) if callable(voima) else voima)]
    return f


def y13(o):
    """Hidas teema täytenä: hän lähtee kävelemään harjutietä. Jokaisella teeman sävelellä syttyy kauempana yksi lamppu, ja tie aukeaa valo kerrallaan pimeään."""
    HM.yo(o)
    kam = (1.7, 27.0)
    maa, P, m = HM.harju(o, lahi=(-7, 7, 26, 50), kaista=(-10, 330), alue=(-60, 60, 0, 420), kiellot=[(*kam, 3.0)], linjat=[(kam, (3.6, 125), 2.2)], pysakki=False)
    HM.rantasade(o, (0, 38, 3.4), (8, 13, 4.0), maa, m, .45)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = tieta(o, h, maa, 31.2, TU.puolet())
    DE.nayttele(o, h, e, .3, kangas=False)
    HU.Huuru(o, h, vali=1.9, voima=1.4)
    valokeila(o, h, teho=500)
    for j, q in enumerate(HITAAT):
        y = 47 + 13.0 * j
        pylvas(o, maa, float(maa.kaista(y)) + 4.4, y, syttyy(tahti(q)))
    b = DE.seuraa(o, h, (2.2, 2.4, 2.8), (0, 0, 1.2), 60, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    PY.yoilma(o, keski=(-3, 110, 4), koko=(40, 190, 10), tiheys=.0035)
    o.kamera(lambda t, i: (np.array([1.7, 27.0 + 1.6 * S_(t, o.t0 - 1, o.t1 + 1), 1.15]), np.array([.2, 60, 2.7]), 30), None, keinu=.5)


def y14(o):
    """as-molli, torven aihe vilahtaa: viimeisen lampun päällä istuu pöllö. Kaaren alkaessa se lähtee pimeään, sinne minne tie jatkuu. Hän katsoo sen perään ja lähtee vasta sitten."""
    tk = T("c_kaari")
    HM.yo(o)
    yl = 96.0
    kam = np.array([1.0, yl - 15.0])
    maa, P, m = HM.harju(o, lahi=(-7, 7, yl - 16, yl + 10), kaista=(60, 330), alue=(-60, 60, 50, 420), kiellot=[(*kam, 3.0)], pysakki=False)
    xl = float(maa.kaista(yl)) + 4.4
    pp = pylvas(o, maa, xl, yl, lambda t: 1.0)
    HM.rantasade(o, (0, yl, 3.4), (8, 12, 4.0), maa, m, .35)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet() if tk + 1.5 < q < o.t1 + 2]
    p = lambda j: (float(maa.kaista(yl - 4.4 + .60 * j)) + .75, yl - 4.4 + .60 * j)
    e = AS.Askellus(o, h, maa, AS.askeleet(p(0), PI - .25, [(*p(j + 1), PI) for j in range(len(b))], b), a=1.2, kumara=.10)
    lah = tk + .05
    r = rata_pisteista([tuple(pp), (xl - 2.4, yl + 2.4, pp[2] + .2), (float(maa.kaista(yl + 10)) + .3, yl + 10, pp[2] - 1.6), (float(maa.kaista(yl + 30)), yl + 30, pp[2] - 2.6), (float(maa.kaista(yl + 90)), yl + 90, pp[2] - 1.5)], lahto=lah, v=7.0)
    ka = np.array([keho(r(t - .2) + [0, 0, .3]) for t in o.t])
    tarkkaa(e, np.vstack([ka, ka[-1:]])[:e.n], .85, .55)
    DE.nayttele(o, h, e, .3)
    HU.Huuru(o, h, vali=2.0, voima=1.4)
    valokeila(o, h, teho=600)
    pol = PO.Pollo(o, PO.lentaa(r, o.t0, o.t1, lahto=lah, suunta_alku=-.2, paa=lambda t: ((1 - S_(t, lah - .3, lah)) * .1, .5 * (1 - S_(t, lah - .3, lah)), .25 * S_(t, o.t0 + .7, o.t0 + 1.2) * (1 - S_(t, lah - .5, lah)))), kiilto=(xl - 1.5, yl - 3, pp[2] - 3))
    a = DE.seuraa(o, h, (1.6, 2.2, 3.4), (0, 0, 1.4), 60, .5, PY.LAMMIN, "Lampusta")
    AL.vain(o, (a,), h.osat)
    q = N.valo(o.s, (xl - 2.2, yl - 2.6, pp[2] + .4), tuple(pp + [0, 0, .35]), 150, .5, PY.LAMMIN, "Pollon valo")
    q.visible_glossy = False
    AL.vain(o, (q,), [pol.ob])
    DE._ei_heijastu(o)
    DE._saada(bpy.data.materials[f"Pylvas_{yl:.0f}"], "teho", 9)                        # lampun lasi himmeämmäksi, ettei pöllö huku hehkuun
    PY.yoilma(o, keski=(-3, yl + 40, 4), koko=(40, 110, 12), tiheys=.005)
    u = lambda t: float(S_(t, lah + .3, lah + 2.2))
    o.kamera(lambda t, i: (np.array([kam[0], kam[1] + .8 * S_(t, o.t0, o.t1), 1.35]), np.array([xl - 1.9, yl, 5.55]) * (1 - u(t)) + np.array([.6, yl + 14, 3.9]) * u(t), 62 - 24 * u(t)), None, keinu=.5)


# ---------- penger ja takatalven myrsky ----------

VASTA = (-3.4, -9.0, -.5)                                                              # vastatuuli: hän kulkee +y-suuntaan


def penkereella(o, lahi=(-6.5, 6.5, -6, 22), usva=1 / 2600.0, tuuli=.12, kaista=(-60, 320), kuu=.42, valotus=1.0, taivas=1.0, juova=.30, **k):
    """Penger järvenselällä yöllä: horisontissa ohut vaalea juova."""
    HM.yo(o, usva=usva, kuu=kuu, valotus=valotus, taivas=taivas)
    return HM.penger(o, lahi=lahi, tuuli=tuuli, kaista=kaista)


class Ajolumi(TU.Tuisku):
    """Lumimyrsky läheltä: hiutaleet täyttävät kuvan alan katsoipa kamera mihin tahansa ja venyvät tuulen suuntaan sulkimen ajan."""
    def __init__(self, o, maa, kam, tuuli, voima, n=30000, ala=(17, 17, 7.5), koko=.0030, valo=.16, siemen=11):
        super().__init__(o, maa, kam, tuuli=tuuli, n=n, voima=voima, valo=valo, siemen=siemen)
        r = np.random.default_rng(siemen)
        self.L, self.q, self.koko = np.array(ala, float), r.random((n, 3)), koko * r.lognormal(0, .40, n)

    def paivita(self, t, i):
        vo = float(self.voima(t))
        a, b = (np.asarray(q, float) for q in self.kam(t, i)[:2])
        e = (b - a) / np.linalg.norm(b - a)
        kes = a + e * self.L[0] * .42
        x = t - self.o.t0
        hu = np.stack([.10 * np.sin(x * 5.1 + self.f[:, 0]), .10 * np.sin(x * 4.3 + self.f[:, 1]), .12 * np.sin(x * 5.9 + self.f[:, 2])], 1)
        v = self.w[None] * self.vv[:, None] + np.stack([.5 * np.cos(x * 5.1 + self.f[:, 0]), .4 * np.cos(x * 4.3 + self.f[:, 1]), .7 * np.cos(x * 5.9 + self.f[:, 2])], 1)
        P = (self.q * self.L + self.w[None] * self.vv[:, None] * x + hu - kes + self.L / 2) % self.L + kes - self.L / 2
        d = v / 48.0                                                                   # suljin auki puoli ruutua
        k = np.cross(d, P - a)
        k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
        et = np.linalg.norm(P - a, axis=1)
        raja = et * .00045
        w = np.maximum(self.koko, raja)[:, None] * k
        V = np.stack([P - d / 2 - w, P - d / 2 + w, P + d / 2 + w, P + d / 2 - w], 1).reshape(-1, 3)
        al = S_(et, .7, 2.2) * (self.f[:, 0] / 6.28 < vo) * np.clip(self.koko / raja, .18, 1) * .85 * (P[:, 2] > np.asarray(self.maa(P[:, 0], P[:, 1])))
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.attributes["a"].data.foreach_set("value", np.repeat(al, 4).astype(np.float32))
        self.ob.data.update()


def harmaa(o, kam, f, vari=(.026, .040, .072), matka=1.6):
    """Lumiseinä nielee kaiken: tasainen harmaa kameran edessä, f(t) 0..1."""
    m, s, ul = PY.uusi("Harmaa")
    a = s.arvo("peitto", 0)
    s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: s.n("ShaderNodeEmission", {"Color": vari, "Strength": 1.0})}).outputs[0], ul.inputs[0])
    ob = PY.Q.verkko("harmaa", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False

    def p(t, i):
        c, g, l = kam(t, i)
        c, g = np.asarray(c, float), np.asarray(g, float)
        ob.location = tuple(c + (g - c) / np.linalg.norm(g - c) * matka)
        N.kohti(ob, tuple(c))
        ob.scale = (matka * 18 / l * 1.6,) * 3
        x = float(f(t))
        DE._saada(m, "peitto", x)
        ob.hide_render = x < 1e-3
    o.joka(p)


def aalto(*hetket):
    """Tuulen voima: [(hetki, voima)] pehmeästi."""
    t, v = zip(*hetket)
    return lambda q: float(M.pchip(np.array(t, float), np.array(v, float), np.array([q]))[0])


def myrsky(t):
    """Takatalven myrskyn voima 0..1: kasvaa purkaus purkaukselta ja vetäytyy niiden välissä, mutta on täysi vasta loppupaisutuksen lautasella."""
    ps, l = T("loppupaisutus"), T("lautanen_1")
    x = [T("triangeli_3"), T("purkaus_3"), T("purkaus_3_huippu"), T("purkaus_4"), T("purkaus_4_huippu"), ps, ps + .55 * (l - ps), l - .25, l + .05]
    return float(np.interp(t, x, [.04, .10, .34, .26, .38, .30, .39, .47, 1.0]))


def tukka_tuulessa(o, h, suunta, voima):
    """Sama tuuli tukkaan kuin lumeen; voima = funktio musiikin ajasta."""
    h.tuulessa(suunta, lambda s: np.array([float(voima(o.t0 + q)) for q in np.atleast_1d(s)]))


class Linnunrata:
    """Tähtien vyö, lintujen tie: tuhansia himmeitä valopisteitä yhdellä kaarella horisontista ylös. Ne syttyvät alhaalta ylöspäin, triangeli lyönti lyönniltä. alku = missä kaari nousee horisontista, loppu = mihin se katoaa (suuntakulma, korkeus; rad)."""
    def __init__(self, o, alku, loppu, valmis, tuike=lambda t: 0.0, n=30000, leveys=.030, keski=(0, 0), R=2600.0, siemen=7):
        import pinta as PP
        r = np.random.default_rng(siemen)
        v = lambda q: np.array([math.cos(q[1]) * math.cos(q[0]), math.cos(q[1]) * math.sin(q[0]), math.sin(q[1])])
        a, b = v(alku), v(loppu)
        kul = math.acos(float(a @ b))
        siv = np.cross(a, b) / math.sin(kul)
        self.u = r.uniform(-.02, 1.0, n)
        rako = r.normal(0, 1.0, n)
        rako = np.where((np.abs(rako - .25) < .22 + .16 * np.sin(self.u * 13)) & (r.random(n) < .75), r.normal(0, 1.7, n), rako)      # tumma juova keskellä: siitä vyön tuntee
        w = leveys * (1 + .35 * np.sin(self.u * 9 + 1) + .2 * np.sin(self.u * 23)) * np.where(r.random(n) < .80, rako, r.normal(0, 2.4, n))      # reunat haihtuvat taivaaseen
        d = (np.sin((1 - self.u) * kul)[:, None] * a + np.sin(self.u * kul)[:, None] * b) / math.sin(kul)
        d = d + w[:, None] * siv
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        self.p = np.array([*keski, 0]) + R * d
        self.k = R * .000062 * np.minimum(r.lognormal(-.2, .60, n), 3.6) * (d[:, 2] > .012)
        self.f, self.v, self.tu = r.uniform(0, 6.28, n), valmis, tuike
        m, s, ul = PY.uusi("Linnunrata")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": (.80, .88, 1.0), "Strength": 1.9}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new("linnunrata")
        me.vertices.add(n)
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("linnunrata", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        self.ob.visible_diffuse = self.ob.visible_shadow = False
        me.vertices.foreach_set("co", self.p.astype(np.float32).ravel())
        o.joka(self.paivita)

    def paivita(self, t, i):
        x, q = float(self.v(t)) * 1.25, float(self.tu(t))                               # x = kuinka pitkälle kaari on syttynyt
        k = self.k * S_(x - self.u, 0, .22) * (1 + .20 * np.sin(t * 4.7 + self.f) + .7 * q * (np.sin(self.f * 7 + math.floor(t * 9) * 1.7) > .5))
        self.ob.hide_render = x < .01
        self.ob.data.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()


def y15(o):
    """Huilu ja lukittunut basso: harju loppuu, tie jatkuu keskelle aavaa. Räntä harvenee yksittäisiksi hiutaleiksi. Kaksi ensimmäistä purkausta ovat kaksi puuskaa: lumi juoksee tien yli."""
    p1, p2 = T("purkaus_1"), T("purkaus_2")
    maa, v, m = penkereella(o, lahi=(-6.5, 6.5, -9, 16), tuuli=lambda t: .10 + .5 * max(math.exp(-abs(t - p1 - .8) / .9), math.exp(-abs(t - p2 - .8) / 1.1)))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = tiella(o, h, maa, .55, -3.6, TU.puolet(), pituus=1.0)
    ax = np.tile(M.Ry(np.array(PI)) @ np.array([1.0, 0, 0]), (e.n, 1))
    no = sum(S_(o.t, q - .1, q + .7) * (1 - S_(o.t, q + 1.8, q + 3.2)) for q in (p1, p2))
    e.kaanna({"spine04": .4, "spine03": .6, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": 1, "neck03": 1, "head": .8}, M.kierto_akselista(ax, .16 * no))
    e.kadet_irti()
    voi = lambda t: .05 + .75 * max(math.exp(-abs(t - p1 - .7) / .8), 1.0 * math.exp(-abs(t - p2 - .8) / 1.0))
    tukka_tuulessa(o, h, (-4.5, -8.0), lambda t: .9 * voi(t))
    DE.nayttele(o, h, e, lambda t: .3 + .5 * float(np.interp(t, o.t, no)))
    HU.Huuru(o, h, vali=1.9, voima=1.4)
    ol = valokeila(o, h, teho=6000, aito=True, alas=-5)
    v.valaise(otsavalo(o, h))
    b = DE.seuraa(o, h, (2.4, 3.2, 2.8), (0, 0, 1.2), 90, 1.2, (.55, .68, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    kam = lambda t, i: (np.array([-1.5, -9.2 + 3.6 * S_(t, o.t0 - 1, o.t1 + 2), 1.50]), np.array([.15, 40, 2.6]), 28)
    ol.lumeen(TU.Tuisku(o, maa, kam, tuuli=(-4.5, -8.0, -.2), voima=voi, n=36000, valo=.10, matala=1),
              Ajolumi(o, maa, kam, (-4.5, -8.0, -.8), lambda t: .05 + .55 * voi(t), n=16000))
    o.kamera(kam, None, keinu=.5)


def y15b(o):
    """Juoksu ylös nostaa lumen ilmaan, ja triangelilla tuuli hellittää: tähdet taivaalla ja vedessä. Lyönti lyönniltä ne piirtävät Linnunradan, lintujen tien. Matalalta veden pinnasta: pieni mies ja lamppu kahden taivaan välissä."""
    j0, j1, tr = T("O_juoksu"), T("O_juoksu_alas"), T("triangeli_3")
    maa, v, m = penkereella(o, lahi=(-6.5, 6.5, -4, 24), tuuli=lambda t: .75 * (1 - S_(t, tr - .6, tr + 1.4)) + .015, usva=1 / 4000.0, valotus=1.25)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = tiella(o, h, maa, -1.2, 1.0, TU.puolet(), pituus=1.0)
    ax = np.tile(M.Ry(np.array(PI)) @ np.array([1.0, 0, 0]), (e.n, 1))
    no = S_(o.t, j0, j0 + .9) * (1 - S_(o.t, tr - .4, tr + .9))
    e.kaanna({"spine03": .6, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": 1, "neck03": 1, "head": .8}, M.kierto_akselista(ax, .22 * no - .05 * (1 - no)))
    ylos = S_(o.t, tr + .3, tr + 1.8)[:, None]
    P0 = e.P()["head"]
    e.katso(P0 + (np.array([0, .1, -5.0]) * (1 - ylos) + np.array([1.5, 3.2, -5.0]) * ylos), .8)
    e.kadet_irti()
    tukka_tuulessa(o, h, (-5.5, -8.5), lambda t: .08 + .9 * float(S_(t, j0 - .1, j0 + 1.0) * (1 - S_(t, j1 + .3, tr + .7))))
    DE.nayttele(o, h, e, lambda t: .3 + .6 * float(np.interp(t, o.t, no)), kangas=False)
    HU.Huuru(o, h, vali=1.9, voima=1.6)
    ol = valokeila(o, h, teho=3500, aito=True, alas=-2)
    v.valaise(otsavalo(o, h))
    b = DE.seuraa(o, h, (2.8, 2.2, 2.8), (0, 0, 1.2), 150, 1.2, (.55, .68, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(np.column_stack([e.L[:, 0], -e.L[:, 2]])[:len(o.t)], 2.0)
    tr_ = [q for q in TU.puolet(4) if q >= tr]
    tuike = lambda t: max([math.exp(-(t - q) / .12) for q in tr_ if 0 <= t - q < .7] or [0.0])
    Tahdet(o, lambda t: float(S_(t, tr - .5, tr + 1.3)), tuike)
    om = [q for q in tr_ if q < tr + .78 * (o.t1 - tr)]                                     # jokainen lyönti vie kaarta pykälän ylemmäs
    Linnunrata(o, (math.radians(25), -.010), (math.radians(4), .30), lambda t: sum(float(S_(t, q, q + .42)) for q in om) / len(om), tuike, keski=(-27, 5))
    kam = lambda t, i: (np.array([-27.0, k[min(i, len(k) - 1), 1] - 5.0, maa.JZ + .50]), np.array([0, k[min(i, len(k) - 1), 1] + 1.8, maa.JZ + 1.05]), 43)
    tu = TU.Tuisku(o, maa, kam, tuuli=(-5.5, -8.5, .5), voima=lambda t: .9 * float(S_(t, j0 - .1, j0 + 1.0) * (1 - S_(t, j1 + .3, tr + .7))) + .03, n=42000, valo=.10)
    aj = Ajolumi(o, maa, kam, (-5.5, -8.5, -.4), lambda t: .02 + .9 * float(S_(t, j0 - .1, j0 + .9) * (1 - S_(t, j1 + .2, tr + .6))), n=26000, ala=(34, 34, 12), koko=.005)
    Y.Lumiverho(o, maa, kam, (-5.5, -8.5, .5), lambda t: float(S_(t, j0, j0 + 1.2) * (1 - S_(t, j1 + .2, tr + .6))), 1.0)
    ol.lumeen(tu, aj)
    o.kamera(kam, None, keinu=.25)


def y16(o):
    """Kolmas purkaus: tuuli kasvaa. Hän nojaa siihen ja vetää henkeä koko nousun; huippusävelellä hän huutaa sitä päin. Horisontti näkyy vielä: täysi myrsky tulee vasta lautasella."""
    t = T("purkaus_3_huippu")
    maa, v, m = penkereella(o, lahi=(-6, 6, -7, 7), usva=1 / 420.0, tuuli=lambda q: .25 + 1.2 * myrsky(q), kuu=.38, valotus=1.05)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = PI - .22
    e = seisoo(o, h, maa, su, (0, 0), a=2.4, rauha=.5)
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    no = S_(o.t, o.t0 - .5, t - .6) * (1 - .4 * S_(o.t, t + 1.0, o.t1))
    e.kaanna({"spine05": .3, "spine04": .5, "spine03": .7, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .7, "neck03": .6, "head": .4}, M.kierto_akselista(ax, .22 * no))
    n = Y.huuto(o, h, e, t, su)
    e.katse(e.P()["head"] + (M.Ry(np.array(su)) @ np.array([0, .9, 3.0])), 1.0)
    e.kadet_irti()
    tukka_tuulessa(o, h, (3.0, -9.0), lambda q: .15 + 1.7 * myrsky(q))
    DE.nayttele(o, h, e, lambda q: .5 + .5 * S_(q, t - 1.5, t - .3))
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": .25 + .6 * S_(q, t - 2.5, t), "huuto": float(np.interp(q, o.t, n)), "suru": .5 * S_(q, t + 1.6, o.t1)}, raapays=False)
    ol = PY.Otsalamppu(o, h, sytytys=1.0, teho=700, aito=True)
    Y.kylmavalo(o, h, 260, 50)
    k = o.sile(h.P["head"], 1.2)
    ME.Pilvet(o, Y.paineaalto(o, t, (0, 0), maa, .8), tiheys=1.0, vokseli=.16, pyorre=.3)
    f = lambda q: .02 * math.exp(-max(q - t, 0) * 2.2) * math.sin((q - t) * 50) * (q >= t)

    def kam(q, i):
        a, b = S_(q, o.t0 - .5, t), S_(q, t, o.t1 + .5)
        c = k[min(i, len(k) - 1)]
        return c + np.array([-.85 + .35 * a, 3.0 - .95 * a + .7 * b, -.10 + f(q)]), c + np.array([-.02, 0, -.10 + f(q)]), 42
    Y.Lumiverho(o, maa, kam, (3.0, -9.0, -.6), myrsky, .7)
    ol.lumeen(Ajolumi(o, maa, kam, (3.4, -10.0, -1.2), myrsky, n=34000, ala=(13, 13, 6)))
    o.kamera(kam, 2.8, lambda q, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.9)


def y16b(o):
    """Neljäs purkaus, sama korkeammalta ja kaukaa: pieni mies ja lamppu nousevassa myrskyssä. Lumi väistyy hänestä renkaana ja sulkeutuu takaisin."""
    t = T("purkaus_4_huippu")
    maa, v, m = penkereella(o, lahi=(-6.5, 6.5, -10, 14), usva=1 / 330.0, tuuli=lambda q: .25 + 1.2 * myrsky(q), kuu=.5, valotus=1.15)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    su = PI - .1
    e = seisoo(o, h, maa, su, (0, 0), a=3.0, rauha=.4)
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine04": .5, "spine03": .7, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .7, "neck03": .6, "head": .4}, M.kierto_akselista(ax, .24 * S_(o.t, o.t0 - .3, t - .6) * (1 - .3 * S_(o.t, t + 1, o.t1))))
    Y.huuto(o, h, e, t, su, 1.2)
    e.kadet_irti()
    tukka_tuulessa(o, h, (-3.4, -11.0), lambda q: .15 + 1.7 * myrsky(q))
    DE.nayttele(o, h, e, 1.0, kangas=False)
    ol = PY.Otsalamppu(o, h, sytytys=1.0, teho=6500, aito=True, alas=6)
    ol.valo.data.volume_factor = ol.haja.data.volume_factor = .08                       # keila ei saa polttaa lumipilveä puhki
    v.valaise(otsavalo(o, h))
    Y.kylmavalo(o, h, 420, 40)
    ME.Pilvet(o, Y.paineaalto(o, t, (0, 0), maa, .95, 300), tiheys=.42, vokseli=.24, pyorre=.4)
    f = lambda q: .05 * math.exp(-max(q - t, 0) * 2.5) * math.sin((q - t) * 48) * (q >= t)

    def kam(q, i):
        a, b = S_(q, o.t0 - .5, t), S_(q, t - .05, t + 2.4)
        return np.array([-3.4 - 1.0 * b, -8.2 + 1.0 * a - 3.2 * b, 2.2 + 1.7 * b + f(q)]), np.array([.2, 3.5, 1.2 + f(q)]), 27
    vo = lambda q: 1.15 * myrsky(q) * (1 - .75 * float(S_(q, t, t + .35)) * (1 - float(S_(q, t + .9, t + 2.6))))      # huuto työntää myrskyn hetkeksi pois
    Y.Lumiverho(o, maa, kam, (-3.0, -10.0, -.6), vo, .8)
    ol.lumeen(Ajolumi(o, maa, kam, (-3.4, -11.0, -1.0), vo, n=46000, ala=(22, 22, 8), koko=.0036))
    o.kamera(kam, None, keinu=.9)


HARMAA = .66                                                                           # täysi myrsky: maisema katoaa, lumi näkyy vielä
LAHESTYY = [279, 280, 281, 282, 283]


def y17(o):
    """Loppupaisutus, juoksu juoksun perään: hän puskee eteenpäin eikä pääse. Joka juoksulla kauimmaiset heijastimet katoavat, seinä tulee lähemmäs. Lautasella myrsky on täysi: harmaa nielee lampun valon."""
    tl = T("lautanen_1")
    maa, v, m = penkereella(o, lahi=(-6.5, 6.5, -6, 14), usva=1 / 300.0, tuuli=1.0, kuu=.4, valotus=1.05)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    het = [tahti(q) for q in LAHESTYY]
    e = tiella(o, h, maa, .35, -.6, TU.puolet(), pituus=.42, kumara=.42)
    ax = np.tile(M.Ry(np.array(PI)) @ np.array([1.0, 0, 0]), (e.n, 1))
    isk = sum(np.exp(-np.clip(o.t - t, 0, None) / .6) * S_(o.t, t - .22, t + .05) * (.5 + .1 * j) for j, t in enumerate(het + [tl]))
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .9, "neck02": .9, "neck03": .9, "head": .8}, M.kierto_akselista(ax, .14 * isk))
    e.kadet_irti()
    vo = lambda t: max(myrsky(t), .25 + .22 * sum(float(S_(t, q - .22, q + .08)) for q in het) / len(het))
    tukka_tuulessa(o, h, (-2.6, -13.0), lambda t: .3 + 1.6 * vo(t))
    DE.nayttele(o, h, e, 1.0)
    ol = PY.Otsalamppu(o, h, sytytys=1.0, teho=4500, aito=True, alas=-22)
    ol.valo.data.volume_factor = ol.haja.data.volume_factor = .08
    raja = lambda t: float(np.interp(t, np.ravel([[q - .22, q + .05] for q in [*het, tl]]), np.ravel([[a, b] for a, b in zip((230, 165, 125, 85, 45, 24), (165, 125, 85, 45, 24, 2))])))
    v.valaise(otsavalo(o, h), teho=22)

    def katoaa(t, i):                                                                  # heijastin näkyy vain myrskyn rajaan asti
        a = v.nauha.data.attributes["kirk"]
        k = np.zeros(len(a.data), np.float32)
        a.data.foreach_get("value", k)
        j = min(i, len(h.P["head"]) - 1)
        d = np.repeat(np.linalg.norm(v.P - h.P["head"][j], axis=1), 16)
        a.data.foreach_set("value", (k * (1 - S_(d, raja(t) - 10, raja(t)))).astype(np.float32))
        v.nauha.data.update()
    o.joka(katoaa)
    Y.kylmavalo(o, h, 320, 34)
    k = o.sile(h.P["root"], 1.2)
    Y.puuskat(o, maa, np.tile([[0.0, 2.0, 0.0]], (len(k), 1)), [(t, .35 + .12 * j) for j, t in enumerate(het)] + [(tl, 1.3)], tiheys=.9)

    def kam(t, i):
        c = k[min(i, len(k) - 1)]
        a = S_(t, o.t0 - .3, tl)
        return np.array([-1.15 + .3 * a, c[1] - 3.3 + .9 * a, 1.72]), np.array([.25, c[1] + 20, 1.35]), 30
    Y.Lumiverho(o, maa, kam, (-2.2, -12.0, -.5), vo, 1.0)
    ol.lumeen(Ajolumi(o, maa, kam, (-2.6, -13.0, -1.0), vo, n=48000, ala=(18, 18, 7)))
    harmaa(o, kam, lambda t: HARMAA * float(S_(t, tl - .06, tl + .12)))
    o.kamera(kam, None, keinu=1.7)


def polvillaan(o, h, maa, su, a1, tR, tL, istuu, noja, paikka=(0, 0), paa=0.0, sivu=0.0, kallis=0.0, levea=0.0):
    """Hän on polvillaan tiellä tai vajoaa siihen (a1, tR, tL kuten _polville). noja (n) = kuinka paljon koko ylävartalo kaatuu eteen (rad), lantiosta alkaen; paa (n) = pää siitä ylös. sivu (m) ja kallis (rad) = huojunta vasemmalle, kun jalat ovat paikallaan, levea (m) = kuinka paljon vasen astuu sivulle."""
    n = len(o.t)
    e = seisoo(o, h, maa, su, paikka, a=3.0, nop=.25, rauha=.6)
    P0, tayt = e.P(), lambda x: np.broadcast_to(np.asarray(x, float), (n,)).copy()
    a1, tR, tL, istuu, noja, paa, sivu, kallis = (tayt(q) for q in (a1, tR, tL, istuu, noja, paa, sivu, kallis))
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (n, 1))
    e.kaanna({l: 1.0 for l in LANTIO}, M.kierto_akselista(ax, .60 * np.clip(noja - .25, 0, None)))
    e.L = e.L + ax * sivu[:, None]
    _polville(e, su, maa, a1, tR, tL, istuu, P0, levea=levea)
    e.kaanna({"spine05": .3, "spine04": .45, "spine03": .65, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .9, "neck02": .8, "neck03": .7, "head": .55}, M.kierto_akselista(np.tile(M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), (n, 1)), -kallis))
    e.kaanna({"spine05": .45, "spine04": .60, "spine03": .75, "spine02": .9, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.05, "neck02": 1.08, "neck03": 1.1, "head": 1.12}, M.kierto_akselista(ax, noja))
    e.kaanna({"neck01": .3, "neck02": .5, "neck03": .75, "head": 1}, M.kierto_akselista(ax, -paa))
    return e


def _iskukohta(e, su, i=-1):
    """Missä nyrkki ja tukikäsi osuvat tiehen: hartioista suoraan alas ja vähän eteen. Kehon akseleissa (nyrkki R, kämmen L)."""
    F, S = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0])
    P = e.P()
    c = (P["upperarm01.L"][i] + P["upperarm01.R"][i]) / 2
    return c + F * .24 - S * .10, c + F * .12 + S * .19


LANTIO = ("root", "pelvis.L", "pelvis.R")


def _polville(e, su, maa, a1, tR, tL, istuu, P0, askel=.69, levea=0.0):
    """Raskaasti polvilleen: a1 = vasen astuu eteen, tR ja tL = polvet maahan, istuu = paino valuu taakse (kaikki 0..1, n), P0 = nivelet ennen lantion kallistusta. Päkiä pysyy paikallaan, kantapää nousee sen ympäri, polvinivel jää housujen paksuuden verran tien yläpuolelle."""
    n = e.n
    F, S, Y = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    P, j = e.P(), e.luut
    maan = lambda q: np.asarray(maa(q[:, 0], -q[:, 2]), float)
    l1, l2 = (float(np.linalg.norm(P[a][0] - P[b][0])) for a, b in (("upperleg01.R", "lowerleg01.R"), ("lowerleg01.R", "foot.R")))
    ta = np.maximum(tR, tL)[:, None]                                                    # lantio suoraan: muuten toinen polvi jää ilmaan
    ak = P["upperleg01.L"] - P["upperleg01.R"]
    ak /= np.linalg.norm(ak, axis=1, keepdims=True)
    e.kaanna({l: 1.0 for l in LANTIO}, M.suunta_kierto(ak, ak * (1 - ta) + S * ta))
    P = e.P()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    kaar = lambda w: np.sin(PI * np.clip(w, 0, 1))
    pk = {p: P0[f"toe2-1.{p}"] for p in "LR"}                                             # päkiä
    kul, polvi = {"R": .84 * tR, "L": .84 * tL}, .043 - .011 * tL
    L0 = pk["L"] + F * (askel * a1)[:, None] + S * (levea * a1)[:, None]
    L1 = pk["R"] + S * (((pk["L"] - pk["R"]) @ S) * 1.15)[:, None]
    pk["L"] = L0 * (1 - tL)[:, None] + L1 * tL[:, None] + Y * (.07 * kaar(a1) + .05 * kaar(tL))[:, None]
    for p, w in (("R", .012 + .005 * tR), ("L", .012 * tR + .005 * tL)):                # ajourassa tie on senttiä matalammalla kuin lantion kohdalla
        pk[p] = pk[p] + Y * (maan(pk[p]) - maan(P0["root"]) + .004 + w)[:, None]                          # ja nilkan taipuessa kengän kärki painuu sentin
    nil = {}
    for p in "LR":
        v = P0[f"foot.{p}"] - P0[f"toe2-1.{p}"]
        nil[p] = pk[p] + np.einsum("nij,nj->ni", M.kierto_akselista(np.tile(S, (n, 1)), kul[p]), v)
    u = np.maximum(tR, tL)
    ma = maan(lon)
    ede = (nil["R"] - lon) @ F + np.sqrt(l2 ** 2 - np.clip(nil["R"][:, 1] - ma - polvi, 0, .3) ** 2)
    d_e = .20 * a1 * (1 - u) + u * (ede - l1 * np.sin(.10 + .42 * istuu))
    d_y = -.05 * a1 * (1 - u) + u * (ma + polvi + l1 * np.cos(.10 + .42 * istuu) - lon[:, 1])
    d_s = u * ((nil["R"] * (1 - .5 * tL)[:, None] + nil["L"] * (.5 * tL)[:, None] - lon) @ S + .06 * (1 - tL))      # paino polvien päälle
    e.L = e.L + F * d_e[:, None] + S * d_s[:, None] + Y * d_y[:, None]
    for p, w in (("R", tR), ("L", tL)):
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil[p], np.ones(n), 8 * (np.tile(F, (n, 1)) - Y * (.35 * w)[:, None]))
        e.kaanna({f"foot.{p}": 1.0}, M.kierto_akselista(np.tile(S, (n, 1)), kul[p]))        # varpaat jäävät tietä vasten


def _tueksi(e, su, maa, p, kohta, w, nosto=.081, ranta=.15, alku=(0, 0, 0)):
    """Kämmen tiehen: kohta (eteen, sivulle) hänen lähtöpaikastaan, w (n) 0..1 = käsi matkalla maahan. Ranne lasketaan vinosta kyynärvarresta, sormet eteen."""
    F, S, Y = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    si = 1 if p == "L" else -1
    k = np.asarray(alku, float) + F * kohta[0] + S * kohta[1]
    k[1] = float(maa(k[0], -k[2])) + nosto
    r = e.P()[f"wrist.{p}"]
    q = r + (k - r) * w[:, None]
    q[:, 1] = np.maximum(q[:, 1], k[1] + .15 * (1 - w) ** .7)                           # käsi ei käy tien alla matkallakaan: sormet roikkuvat vielä
    q = r + (q - r) / np.maximum(w, .02)[:, None]
    e.kasi(p, q, w, kyynar=-F * .75 + S * si * .55 + Y * .10, kammen=(F * math.cos(ranta) - Y * math.sin(ranta) - S * si * .18, -Y - S * si * .12), akselilla=True)


def takomiset():
    """Hitaan triolin lyönnit äänestä mitattuina. Levytyksessä, josta niitä ei ole mitattu, puolinuotti jaetaan kolmeen."""
    try:
        return alukkeet("ketju_4")
    except KeyError:
        a, b = T("ketju_4"), T("E_duuri")
        n = max(2, round((b - a) / (tahti(296) - tahti(295)) * 3))
        return [a + (b - a) * j / n for j in range(n)]


def _vajoaa(t, a, b):
    """Polvi maahan omalla painollaan: lähtee hitaasti, kiihtyy ja osuu hetkellä b."""
    u = np.clip((t - a) / (b - a), 0, 1)
    return M.gauss(u ** 2 * (1.9 - .9 * u), 1.4)


def y18(o):
    """Kolme laskevaa mollisointua, paino eikä tuuli: hän horjahtaa, toinen polvi, toinen polvi. Sitten vasen nyrkki nojaa jäähän, ja oikea nousee: neljäs sointu tulee."""
    c1, c2, c3 = (T(f"ketju_{j}") for j in range(1, 4))
    maa, v, m = penkereella(o, lahi=(-6, 6, -7, 8), usva=1 / 240.0, tuuli=.8, kuu=.55, valotus=1.1)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = PI - .35
    q3 = (o.t1 - c3) / 3.0
    ka = S_(o.t, c3 + .75 * q3, c3 + 2.2 * q3)                                                # ylävartalo antaa periksi
    pu = lambda c: S_(o.t, c - .02, c + .16) * np.exp(-np.clip(o.t - c - .16, 0, None) / .45)      # osuma kulkee selän läpi
    ta = .10 + .17 * S_(o.t, c1 - .05, c1 + .9) + .07 * S_(o.t, c1 + .8, c2 - .8) + .10 * S_(o.t, c2 - .9, c2 + .3) + .09 * S_(o.t, c3 - .9, c3 + .4) + .07 * (pu(c2) + pu(c3))
    elo = S_(o.t, o.t0 - .2, c1 + .9) * (1 - ka)                                             # hän ei pysähdy hetkeksikään: vartalo hakee tasapainoa ja painuu koko ajan
    hu = elo * (np.sin(2 * PI * (o.t - c1 - .55) / 2.5) + .35 * np.sin(2 * PI * (o.t - c1) / 1.45 + 1.1))
    tR = .24 * S_(o.t, c1 + .45, c2 - .5) + .76 * _vajoaa(o.t, c2 - 1.05, c2 + .02)            # polvi antaa ensin vähän periksi, sitten kokonaan: osuma on soinnulla
    tL = _vajoaa(o.t, c3 - 1.05, c3 + .02)
    is_ = .10 * S_(o.t, c2, c3 - .9) + .08 * pu(c2) + .20 * S_(o.t, c3, c3 + .8) + (TAKANA - .30) * ka
    e = polvillaan(o, h, maa, su, S_(o.t, c1 - .05, c1 + .80), tR, tL, is_, (ta + .035 * hu) * (1 - ka) + VAJOAA * ka, paa=PAA_YLOS * ka, sivu=.030 * hu, kallis=.060 * hu, levea=.09)
    nyr, kam_ = _iskukohta(e, su)
    F = M.Ry(np.array(su)) @ np.array([0, 0, 1.0])
    vap = 1 - S_(o.t, c3 + .5 * q3, c3 + .9 * q3)
    ed = S_(o.t, c1 - .05, c1 + .80) * (1 - S_(o.t, c3 - .10, c3 + .75))                     # vasen jalka edessä: vasen käsi jää taakse, ei polven sisään
    e.rennot(su, {"L": -.42 * ed + .07 * hu, "R": .10 * ed - .09 * hu}, w=vap)
    e.kadet_irti(w=vap)
    nyr[1], kam_[1] = (float(maa(q[0], -q[2])) + NYRKKI_PINTAAN for q in (nyr, kam_))
    wl, wr = S_(o.t, c3 + .8 * q3, c3 + 1.9 * q3), S_(o.t, c3 + 1.0 * q3, c3 + 2.5 * q3)
    e.ote("L", "syrja", kam_, (0, 1, 0), etaisyys=.10 * (1 - wl), w=wl, sormet=F, kallistus=-24)
    e.ote("R", "syrja", nyr, (0, 1, 0), etaisyys=.05 + .21 * wr, w=wr, sormet=F, kallistus=60 * wr - 24)
    DE.nayttele(o, h, e, (lambda t: .5 + .5 * float(np.interp(t, o.t, wl)), lambda t: .5 + .6 * float(np.interp(t, o.t, wr))))
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .4 + .5 * S_(t, c2, c3), "viha": .35 * (1 - S_(t, c1, c2)) + .55 * S_(t, c3 + 1.2 * q3, o.t1)})
    hy = HU.Huuru(o, h, vali=1.7, voima=.35)
    ol = PY.Otsalamppu(o, h, sytytys=1.0, teho=900, aito=True, alas=-6)
    Y.kylmavalo(o, h, 300, 44)
    ol.ohita(hy.obs)                                                                   # hengitys ei pala keilassa puhki irralliseksi valopalloksi
    ol.valo.visible_glossy = True                                                      # kamera on keilan edessä: märkä tie heijastaa sen pitkänä juovana
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - .32 * sum(float(S_(t, q - .02, q + .20)) for q in (c2, c3))))
    f = lambda q: sum(.010 * math.exp(-max(q - t, 0) * 4) * math.sin((q - t) * 44) * (q >= t) for t in (c2, c3))
    k = o.sile(h.P["head"], .8)

    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1)
        z = .62 * k[min(i, len(k) - 1), 2] + .05
        return np.array([-1.9 + .5 * a, 4.9 - .9 * a, .95 - .30 * a + f(q)]), np.array([0, 0, z + f(q)]), 32
    vo = lambda t: .80 * (1 - .8 * float(S_(t, c1, o.t1))) + .1
    tukka_tuulessa(o, h, (1.6, -9.0), lambda t: 1.0 * vo(t))
    Y.Lumiverho(o, maa, kam, (1.6, -9.0, -.8), vo, .8)
    ol.lumeen(Ajolumi(o, maa, kam, (1.8, -8.0, -1.6), vo, n=30000, ala=(14, 14, 6)))
    harmaa(o, kam, lambda t: HARMAA * (1 - float(S_(t, o.t0, o.t0 + 1.5))))
    o.kamera(kam, 4.0, lambda q, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.6)


class Tienjaa:
    """Ohut jää tien pinnassa: jokainen lyönti (hetki) pidentää säröjä samasta kohdasta. Säröt syntyvät iskukohdasta ulospäin, ja valkoinen murros jää."""
    def __init__(self, o, maa, kohta, hetket, koko=2.6, siemen=3):
        x, y = kohta
        a = koko / 2
        hk = PY.Q.Halkeamat(x - a, x + a, y - a, y + a, hetket[0] - .1, hetket[-1] + 1.0, .0012, siemen)
        for j, t in enumerate(hetket):
            u = (j + 1) / len(hetket)
            hk.isku(x + .012 * math.sin(5 * j), y + .012 * math.cos(3 * j), t, 3 + j % 2, .10 + .52 * u ** 1.3, .0035 + .0045 * u, 7.0, haaroja=.22, askel=.55, rengas=1 if j else 0)
        n = 131
        X, Y_ = np.meshgrid(np.linspace(x - a, x + a, n), np.linspace(y - a, y + a, n), indexing="ij")
        ko = HM.RA.kohina(X, Y_, .9, 3, 5) * .5 + HM.RA.kohina(X, Y_, .25, 3, 6) * .2
        ra = 1 - np.hypot(X - x, Y_ - y) / a + .28 * ko
        Z = np.asarray(maa(X, Y_), float) + JAAN_PINTA - .02 * (1 - S_(ra, .04, .16))                    # reuna laskeutuu asfalttiin
        i = np.arange(n * n).reshape(n, n)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        m, s, ul = PY.uusi("Tienjaa")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        im = s.n("ShaderNodeTexImage", {"Vector": s.v("DIVIDE", s.v("SUBTRACT", P, (x - a, y - a, 0)), (koko, koko, 1))}, image=hk.kuva("tienjaa"), extension="CLIP")
        k3 = s.n("ShaderNodeSeparateColor", {"Color": im.outputs[0]})
        aika = s.arvo("aika", 0.0)
        auki = s.m("MULTIPLY", s.ala(k3.outputs[0], .15, .55), s.m("LESS_THAN", k3.outputs[1], aika))
        kuura = s.ala(s.kohina(P, 7, 6, .7), .46, .72)
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(auki, s.vari(kuura, (.020, .030, .040), (.15, .19, .24)), (.86, .92, 1.0)), "Roughness": s.m("ADD", .07, s.m("MULTIPLY", s.m("MAXIMUM", s.m("MULTIPLY", kuura, .30), auki), .8)),
                                               "Normal": s.kuoppa(s.m("SUBTRACT", s.m("MULTIPLY", s.kohina(P, 24, 3), .25), auki), .5, .004), "Coat Weight": .5, "Coat Roughness": .04})
        s.t.links.new(b.outputs[0], ul.inputs[0])
        self.ob = PY.Q.verkko("tienjaa", np.stack([X, Y_, Z], -1).reshape(-1, 3), F, m, silea=True)
        o.joka(lambda t, i: DE._saada(m, "aika", (t - hk.t0) / (hk.t1 - hk.t0)))


def y18b(o):
    """Neljäs sointu on hidas trioli: jokaisella lyönnillä hänen nyrkkinsä osuu jäiseen tiehen, ja särö pitenee hänestä poispäin. Viimeisellä otsalamppu sammuu."""
    import kotipiha as KP
    a = takomiset()
    maa, v, m = penkereella(o, lahi=(-6, 6, -7, 8), usva=1 / 240.0, tuuli=.4, kuu=.55, valotus=.75)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = PI - .35
    vali = (a[-1] - a[0]) / (len(a) - 1)
    d = KP.lyonti(o.t, a, .26, .36 * vali, .38 * vali)
    d[o.t > a[-1]] = 0.0
    e = polvillaan(o, h, maa, su, 1.0, 1.0, 1.0, TAKANA, VAJOAA + .07 * (1 - d / .26), paa=PAA_YLOS)              # koko selkä tekee työn, ei pelkkä käsi
    nyr, kam_ = _iskukohta(e, su, 0)
    F, S = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0])
    nyr[1], kam_[1] = (float(maa(q[0], -q[2])) + NYRKKI_PINTAAN for q in (nyr, kam_))
    Tienjaa(o, maa, (nyr[0], -nyr[2]), a)
    e.ote("L", "syrja", kam_, (0, 1, 0), w=1.0, sormet=F, kallistus=-24)
    e.ote("R", "syrja", nyr, (0, 1, 0), etaisyys=d, w=1.0, sormet=F, kallistus=60 * d / .26 - 24)
    e.katso(np.tile(nyr, (e.n, 1)), .25)
    e.katse(np.tile(nyr, (e.n, 1)), 1.0)
    DE.nayttele(o, h, e, (1.0, 1.1))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .85 - .5 * float(S_(t, a[-1], o.t1)), "suru": .45 + .5 * float(S_(t, a[-1] - vali, o.t1))}, raapays=False)
    ol = PY.Otsalamppu(o, h, sytytys=lambda t: 1.0 if t < a[-1] - .5 / N.FPS else .5 * math.exp(-(t - a[-1]) / .05), teho=620, aito=True, alas=6)
    t_ = ol.valo.data.node_tree                                                        # lampun edessä käyvä nyrkki ei pala valkoiseksi: valo ei kasva lähellä rajatta
    em = next(q for q in t_.nodes if q.type == "EMISSION")
    lf = t_.nodes.new("ShaderNodeLightFalloff")
    lf.inputs["Smooth"].default_value = 1.6
    t_.links.new(em.inputs["Strength"].links[0].from_socket, lf.inputs["Strength"])
    t_.links.new(lf.outputs["Quadratic"], em.inputs["Strength"])
    ol.valo.visible_glossy = True
    Y.kylmavalo(o, h, 300, 40)
    kajo = N.valo(o.s, (nyr[0] + .50 * F[0], -nyr[2] - .50 * F[2], .04), (nyr[0] - .35 * F[0], -nyr[2] + .35 * F[2], 1.0), 4.0, .35, (.80, .90, 1.0), "Kajo jaasta")                      # lampun valo heijastuu jäästä hänen kasvoilleen ja sammuu sen mukana
    kajo.visible_glossy = False
    AL.vain(o, (kajo,), h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: setattr(kajo.data, "energy", 4.0 * (1.0 if t < a[-1] - .5 / N.FPS else .5 * math.exp(-(t - a[-1]) / .05))))
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 1.6 * float(S_(t, a[-1], o.t1))))
    f = lambda q: sum(.004 * math.exp(-(q - t) * 14) * math.sin((q - t) * 70) for t in a if q >= t)
    c = np.array([nyr[0], -nyr[2], 0.0])
    Fm, Sm = np.array([F[0], -F[2], 0]), np.array([S[0], -S[2], 0])
    k = c + Fm * 1.60 + Sm * .95 + np.array([0, 0, .27])                                  # matalalla jään tasalla: kasvot näkyvät alta, nyrkki on lähinnä
    vo = lambda t: .16
    kam = lambda q, i: (k + np.array([0, 0, f(q)]) - Fm * .10 * float(S_(q, o.t0, o.t1)), c - Fm * .14 + Sm * .06 + np.array([0, 0, .32 + f(q)]), 34)
    ol.lumeen(Ajolumi(o, maa, kam, (1.8, -5.0, -1.2), vo, n=16000, ala=(9, 9, 4)))
    tukka_tuulessa(o, h, (1.6, -9.0), lambda t: .25)
    o.kamera(kam, 5.0, lambda q, i: c + [0, 0, .1], keinu=.5)


# ---------- aurinko ----------

def aamulla(o, lahi=(-6.5, 6.5, -6, 22), tuuli=.05, **k):
    HM.aamu(o, **k)
    return HM.penger(o, lahi=lahi, tuuli=tuuli)


AUR = np.array([-math.sin(HM.AAMUN_SUUNTA), math.cos(HM.AAMUN_SUUNTA)])                 # auringon suunta maan tasossa


def aamuvalo(o, h, takaa=420, edesta=46):
    a = DE.seuraa(o, h, (AUR[0] * 4.5, AUR[1] * 4.5, 2.6), (0, 0, 1.0), takaa, 1.6, (1.0, .68, .40), "Aamuaurinko")
    b = DE.seuraa(o, h, (-1.8, -4.0, 2.4), (0, 0, 1.1), edesta * 2, 2.5, (.60, .70, .95), "Taivasvalo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)


def _auringossa(o, h, maa, t0, t1):
    """E-duuri samana eleenä kahdessa otoksessa (t0 = sointu, t1 = näppäykset): nyrkki aukeaa tiestä, selkä nousee, kädet käyvät reisillä ja aukeavat hitaasti kohti valoa, matalalla. Palauttaa (e, suunta)."""
    q = (t1 - t0) / 5.3
    su, pa = PI - .35, (.12, 0)
    n = S_(o.t, t0 + .15 * q, t0 + 2.5 * q)                                               # valossa selkä suoristuu ja pää nousee
    e = polvillaan(o, h, maa, su, 1.0, 1.0, 1.0, TAKANA - .10 * S_(o.t, t0 + .5 * q, t0 + 2.6 * q), VAJOAA * (1 - n) - .02 * n, pa, paa=PAA_YLOS * (1 - n) + .55 * S_(o.t, t0 + 1.0 * q, t0 + 3.6 * q))
    F, S, Y_ = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    P = e.P()
    maahan, reidelle, auki = 1 - S_(o.t, t0 + .3 * q, t0 + 1.3 * q), S_(o.t, t0 + .8 * q, t0 + 2.3 * q), .92 * S_(o.t, t0 + 2.4 * q, t0 + 5.0 * q)
    for p, k in (("L", 1), ("R", 0)):                                                      # alussa nyrkit ovat vielä jäätä vasten
        c = _iskukohta(e, su, 0)[k]
        c[1] = float(maa(c[0], -c[2])) + JAAN_PINTA
        e.ote(p, "syrja", c, Y_, w=maahan, sormet=F, kallistus=-24)
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):
        r, po = P[f"upperleg01.{p}"], P[f"lowerleg01.{p}"]
        u = (po - r)[-1] / np.linalg.norm((po - r)[-1])
        nv = Y_ * .62 + F * .55 + S * sg * .30
        nv = nv - u * (nv @ u)
        nv /= np.linalg.norm(nv)
        e.ote(p, "kammen", r + (po - r) * .74 + nv * .150 + S * sg * .015, nv, w=reidelle, sormet=u - S * sg * .1, nojaa=True, kourat=.06, kallistus=14, kyynar=S * sg * .22 - Y_ * .95 - F * .25)
        e.kammenelle(p, np.full(e.n, su + sg * .45), w=auki, korkeus=(-.42 + .16 * auki)[:, None], eteen=.30, sisaan=.37, kaanto=-20.0, kallista=30.0)
    e.kadet_irti(w=np.maximum((1 - reidelle) * (1 - maahan), np.clip(auki * 10, 0, 1)) * (1 - S_(auki, .6, 1.0)))
    return e, su, n


def y19(o):
    """E-DUURI: aurinko järvenselän yli. Koko värimaailma vaihtuu yhdessä ruudussa. Hän on polvillaan kumarassa ja nostaa päänsä; selkä peilaa taivasta."""
    t = T("E_duuri")
    maa, v, m = aamulla(o, lahi=(-6.5, 6.5, -9, 12), tuuli=lambda q: .5 * math.exp(-max(q - t, 0) / 1.2) + .03)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e, su, n = _auringossa(o, h, maa, t, T("pizzicatot"))
    tukka_tuulessa(o, h, (.4, -1.0), lambda q: .30 * math.exp(-(q - t) / 1.6) + .08)
    DE.nayttele(o, h, e, .25)
    PY.Otsalamppu(o, h, sytytys=0.0)
    HU.Huuru(o, h, vali=2.2, voima=1.6)
    aamuvalo(o, h)
    o.joka(lambda q, i: setattr(o.s.view_settings, "exposure", o.valotus + 2.6 * math.exp(-max(q - t, 0) / .45)))
    c0, c1 = np.array([-.62, -2.10, .92]), np.array([-.85, -2.60, 1.10])                   # lähellä hänen takanaan: selkä ja pää nousevat valoa vasten
    o.kamera(lambda q, i: (c0 + (c1 - c0) * S_(q, t - .3, o.t1 + 1.0), np.array([2.2, 40, 2.6]), 25), None, keinu=.3)


def y19b(o):
    """Valo hänen kasvoillaan: silmät siristyvät, hartiat laskevat, ja kädet, jotka äsken takoivat jäätä, aukeavat hitaasti polvilta kohti aurinkoa."""
    t, t1 = T("E_duuri"), T("pizzicatot")
    maa, v, m = aamulla(o, lahi=(-6.5, 6.5, -9, 12), tuuli=.04)
    o.valotus += .35
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e, su, n = _auringossa(o, h, maa, t, t1)
    F, S = np.array([math.sin(su), -math.cos(su), 0]), np.array([math.cos(su), math.sin(su), 0])
    pa = e.P()["head"]
    e.katso(pa + keho((*(np.array([math.sin(su), -math.cos(su)]) * 4), 1.9)), .95 * S_(o.t, t + .20 * (t1 - t), t + .72 * (t1 - t)))      # kasvot nousevat valoon
    e.katse(e.P()["head"] + keho((AUR[0] * 20, AUR[1] * 20, 4.0)), 1.0)
    tukka_tuulessa(o, h, (.4, -1.0), lambda q: .10)
    DE.nayttele(o, h, e, .22)
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    h.ilmeile(o.ruudut, o.t, lambda q: {"kiinni": .40 - .32 * float(S_(q, o.t0 + .5, o.t1)), "hellyys": .35 + .45 * float(S_(q, o.t0, o.t1)), "suru": .40 * (1 - float(S_(q, o.t0, o.t0 + 1.8))), "ilo": .75 * float(S_(q, o.t0 + .35 * (o.t1 - o.t0), o.t1))})
    HU.Huuru(o, h, vali=2.2, voima=1.0)
    aamuvalo(o, h, 520, 60)
    k = o.sile(h.P["head"], 1.0)
    c = k[len(k) // 2] * [1, 1, 0] + [0, 0, .78]
    kp = c + F * 2.45 + S * 1.95 + np.array([0, 0, .30])
    o.kamera(lambda q, i: (kp - (F * 2.45 + S * 1.95) * .10 * float(S_(q, o.t0 - .5, o.t1 + .5)), c, 52), 3.2, lambda q, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


class Lampi:
    """Sulavesi tien pinnassa: jokainen pisara tekee renkaan juuri osumahetkellään. pisarat [(hetki, x, y, voima)]."""
    def __init__(self, o, keski, koko, pisarat, tark=.006, syv=.0016):
        self.o, self.D, self.s = o, np.asarray(pisarat, float), syv
        nx, ny = int(koko[0] / tark), int(koko[1] / tark)
        self.X, self.Y = np.meshgrid(np.linspace(-koko[0] / 2, koko[0] / 2, nx) + keski[0], np.linspace(-koko[1] / 2, koko[1] / 2, ny) + keski[1], indexing="ij")
        i = np.arange(nx * ny).reshape(nx, ny)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        ko = lambda k, s: (lambda q: (q - q.mean()) / q.std())(HM.RA.kohina(self.X, self.Y, k, 3, s))           # vapaa rantaviiva: suora reuna paljastaisi levyn
        u = (np.abs((self.X - keski[0]) / (koko[0] / 2)) ** 2.6 + np.abs((self.Y - keski[1]) / (koko[1] / 2)) ** 2.6) ** (1 / 2.6)
        ra = (.80 - u) * min(koko) / 2 + .10 * ko(.9, 5) + .030 * ko(.22, 6)
        F = F[(ra.ravel()[F] > 0).any(1)]
        self.z = keski[2] - .016 * (1 - S_(ra, 0, .07))                                 # reuna laskeutuu asfalttiin
        m = N.aine("Sulavesi", (.020, .024, .028), .02)
        self.ob = PY.Q.verkko("lampi", np.column_stack([self.X.ravel(), self.Y.ravel(), self.z.ravel()]), F, m, silea=True)
        o.joka(self.paivita)

    def paivita(self, t, i):
        a = t - self.D[:, 0]
        ok = (a > 0) & (a < 2.4)
        Z = np.zeros(self.X.shape)
        for (t0, x, y, w), q in zip(self.D[ok], a[ok]):
            r = np.hypot(self.X - x, self.Y - y)
            f = .42 * q                                                                # renkaan reuna etenee 42 cm sekunnissa
            Z += w * np.exp(-((r - f) / (.030 + .045 * q)) ** 2) * np.cos((r - f) * 150 / (1 + .8 * q)) * math.exp(-q * 1.5) / (1 + 5 * r)
        me = self.ob.data
        me.vertices.foreach_set("co", np.column_stack([self.X.ravel(), self.Y.ravel(), (self.z + self.s * 3.2 * Z).ravel()]).astype(np.float32).ravel())
        me.update()


class Pisarat:
    """Putoavat pisarat: jokainen kasvaa, irtoaa ja osuu veteen tasan näppäyksen hetkellä."""
    def __init__(self, o, D, katto, z, r=.0052):
        import pinta as PP
        self.o, self.D, self.k, self.z, self.r = o, np.asarray(D, float), np.asarray(katto, float), z, r
        m = bpy.data.materials.new("Pisara")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = (.95, .97, 1, 1), .0, 1.0, 1.33
        me = bpy.data.meshes.new("pisarat")
        me.vertices.add(len(self.D))
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("pisarat", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        o.joka(self.paivita)

    def paivita(self, t, i):
        T_ = np.sqrt(2 * (self.k - self.z) / 9.81)
        a = t - (self.D[:, 0] - T_)                                                    # irtoamisesta
        z = self.k - .5 * 9.81 * np.clip(a, 0, None) ** 2
        k = self.r * np.sqrt(np.clip(self.D[:, 3], .3, 1.4)) * np.clip((a + .5) / .5, 0, 1) * (z > self.z)
        self.ob.data.vertices.foreach_set("co", np.column_stack([self.D[:, 1], self.D[:, 2], z]).astype(np.float32).ravel())
        self.ob.data.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()


def nappaykset(t0, t1, raja=.20, vali=.10):
    """Jousten näppäykset datasta: [(hetki, voima)]."""
    import levytys
    d = levytys.data("tapahtumat")
    ulos = []
    for q in d["aksentit"]:
        if t0 <= q["t"] < t1 and q["voima01"] > raja and (not ulos or q["t"] - ulos[-1][0] > vali):
            ulos.append((q["t"], q["voima01"]))
    return ulos


def nousee(e, su, w):
    """Nousu kyykystä seisomaan: jalat pysyvät paikallaan, lantio laskee ja selkä kumartuu osuudella w (n,)."""
    P = e.P()
    jal = {p: P[f"foot.{p}"].copy() for p in "LR"}
    F, S = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0])
    e.L[:, 1] -= .30 * w
    e.L -= F[None] * (.10 * w)[:, None]
    e.kaanna({"spine05": .4, "spine04": .55, "spine03": .7, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": .95, "neck03": .9, "head": .8}, M.kierto_akselista(np.tile(S, (e.n, 1)), .55 * w))
    for p in "LR":
        jal[p][:, 1] += .014 * w
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], jal[p], np.ones(e.n), np.tile(F, (e.n, 1)))
    e.rennot(su)
    e.kadet_irti()


def y20(o):
    """Näppäykset alkavat: kaikki sulaa. Hän on noussut seisomaan, ja viittojen, tien ja lumen reunoilta putoilee pisaroita, jokainen näppäyksellä."""
    maa, v, m = aamulla(o, lahi=(-6.5, 6.5, -5, 16), tuuli=.04)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, PI + .35, (-.3, 3.0), a=1.4, nop=.35, rauha=.8)
    nousee(e, PI + .35, 1 - S_(o.t, o.t0 - .5, o.t0 + 1.7))                                # edellisessä kuvassa hän oli polvillaan: epäterävänä lätäkön takana hän nousee seisomaan
    ka = keho((14, 30, 4.0))
    e.katso(ka, .7 * S_(o.t, o.t0, o.t0 + 1.5))
    DE.nayttele(o, h, e, .2)
    PY.Otsalamppu(o, h, sytytys=0.0)
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    aamuvalo(o, h, 380, 60)
    r = np.random.default_rng(4)
    na = nappaykset(o.t0 - .2, o.t1, .15)
    z = float(maa(1.35, .2)) + .012
    D = [(t, 1.25 + r.uniform(-.75, .75), .3 + r.uniform(-1.0, 1.0), .5 + w) for t, w in na]
    Lampi(o, (1.25, .3, z), (3.0, 3.8), D, tark=.010, syv=.0020)
    Pisarat(o, D, np.array([z + 1.6 + .5 * r.random() for _ in D]), z)
    o.kamera(lambda t, i: (np.array([1.9, -2.1 + .3 * S_(t, o.t0, o.t1), .42]), np.array([.35, 3.2, .95]), 28), 4.0, lambda t, i: np.array([1.0, .9, .1]) if t < o.t0 + 1.4 else np.array([0, 3.0, 1.0]), keinu=.25)


def y20b(o):
    """Näppäykset yksin: tien lätäkkö läheltä. Jokainen näppäys on pisara ja rengas, ja renkaiden välissä vesi tyyntyy hetkeksi hänen kuvakseen."""
    maa, v, m = aamulla(o, lahi=(-5, 5, -4, 9), tuuli=.03)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, .12, (.0, 4.1), a=1.2, nop=.3, rauha=.7)
    e.katso(keho((.1, 1.2, .0)), .9)
    e.katse(keho((.1, 1.2, .0)), 1.0)
    DE.nayttele(o, h, e, .2)
    PY.Otsalamppu(o, h, sytytys=0.0)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .6, "ilo": .25 * S_(t, o.t0 + 3, o.t0 + 5)})
    aamuvalo(o, h, 340, 150)
    r = np.random.default_rng(9)
    z = float(maa(0, 0)) + .014
    D = [(t, r.uniform(-1.1, 1.1), r.uniform(-.7, 2.3), .45 + 1.3 * w) for t, w in nappaykset(o.t0 - .3, o.t1, .24, .16)]
    Lampi(o, (0, .95, z), (6.0, 6.0), D, tark=.011, syv=.0024)
    Pisarat(o, D, np.array([z + 1.2] * len(D)), z)
    o.kamera(lambda t, i: (np.array([-.25 + .20 * S_(t, o.t0, o.t1), -1.65, .50]), np.array([.0, 1.15, 0.0]), 31), None, keinu=.2)


class Joutsenet:
    """Laulujoutsenet kaukana tulvavedessä: valkoinen runko, pysty kaula, keltamusta nokka. linnut [(x, y, suunta, vauhti m/s)]. Ne lipuvat hiljaa, ja kaula elää."""
    def __init__(self, o, linnut, z, siemen=2):
        self.o, self.L, self.z = o, linnut, z
        m, s, ul = PY.uusi("Joutsen")
        va = s.attr("vari", "Fac")
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(va, (.86, .85, .82), (.03, .025, .02)), "Roughness": .7, "Subsurface Weight": .25, "Subsurface Radius": (.05, .04, .03)})
        s.t.links.new(b.outputs[0], ul.inputs[0])
        # runko: soikeat poikkileikkaukset perästä rintaan (x eteen); (x, z keski, leveys, korkeus)
        R = [(-.56, .17, .012, .010), (-.50, .165, .05, .030), (-.38, .15, .125, .085), (-.20, .135, .185, .145), (.02, .125, .205, .170), (.22, .115, .185, .160), (.36, .125, .130, .125), (.44, .15, .070, .080), (.47, .17, .02, .025)]
        K_ = [(.38, .20, .062), (.425, .30, .048), (.42, .42, .040), (.395, .54, .036), (.39, .65, .035), (.415, .735, .037), (.455, .775, .042), (.50, .775, .040), (.535, .755, .026), (.575, .738, .017), (.60, .728, .008)]
        a = np.linspace(0, 2 * PI, 18, endpoint=False)
        V, F, W = [], [], []

        def putki(rivit, vari=0.0):
            n0 = len(V)
            for P in rivit:
                V.extend(P)
            k = len(a)
            for i in range(len(rivit) - 1):
                F.extend([(n0 + i * k + j, n0 + i * k + (j + 1) % k, n0 + (i + 1) * k + (j + 1) % k, n0 + (i + 1) * k + j) for j in range(k)])
            W.extend(np.repeat(np.broadcast_to(vari, (len(rivit),)), k))
        tih = lambda D, n: np.column_stack([M.pchip(np.arange(len(D), dtype=float), np.array(D, float)[:, j], np.linspace(0, len(D) - 1, n)) for j in range(len(D[0]))])
        putki([[(x + (.05 * max(math.sin(q), 0) if x < -.3 else 0), w * math.cos(q), z_ + k_ * math.sin(q) * (1.0 if math.sin(q) > 0 else .8)) for q in a] for x, z_, w, k_ in tih(R, 26)])
        C_ = tih(K_, 34)
        d = np.gradient(C_[:, :2], axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        putki([[(x - e[1] * r * math.sin(q), r * math.cos(q) * .9, z_ + e[0] * r * math.sin(q)) for q in a] for (x, z_, r), e in zip(C_, d)], [float(S_(j, 25.5, 27.5)) for j in range(34)])
        self.V, V = np.array(V), None
        self.obs = []
        for x, y, su, _ in linnut:
            ob = PY.Q.verkko("joutsen", self.V, F, m, dict(vari=np.array(W)), silea=True)
            ob.scale = (1.08,) * 3
            self.obs.append(ob)
        o.joka(self.paivita)

    def paivita(self, t, i):
        for j, (ob, (x, y, su, v)) in enumerate(zip(self.obs, self.L)):
            s = v * (t - self.o.t0) + .06 * math.sin(t * .9 + j * 2)
            ob.location = (x + s * math.cos(su), y + s * math.sin(su), self.z - .035 + .006 * math.sin(t * 1.7 + j))
            ob.rotation_euler = (.015 * math.sin(t * 1.3 + j), .02 * math.sin(t * 1.1 + 2 * j), su + .05 * math.sin(t * .35 + j))


def penkereen_pysakki(o, maa, kamera=None, teho=70):
    """Keltainen linja-autopysäkin kilpi penkereen pientareella. kamera = mistä se nähdään: vastavalossa taivas kameran takana valaisee kilven pinnan, muuten se olisi musta laatta."""
    q = PY.Merkki(o, (*KILPI, float(maa(*KILPI))))
    if kamera is not None:
        z = float(maa(*KILPI)) + 2.5
        va = N.valo(o.s, (KILPI[0] + .45 * (kamera[0] - KILPI[0]), KILPI[1] + .45 * (kamera[1] - KILPI[1]), z + .3), (*KILPI, z), teho, 1.2, (1.0, .93, .82), "Taivas kilpeen")
        va.visible_glossy = False
        AL.vain(o, (va,), q.osat)
    return q


PYSAKILLA = np.array([-3.80, 3.40])                                                    # missä hän odottaa penkereellä
KILPI = (-4.40, 1.70)                                                                  # pysäkin keltainen kilpi pientareella
OVELLE = 3.40                                                                          # bussin etuovi pysähtyy hänen kohdalleen


def y21(o):
    """Teema duurissa, ainoan kerran. Punkaharju aamussa: penger kulkee tulvaveden yli aurinkoon, kaksi joutsenta lipuu tyynessä vedessä, ja pieni mies kävelee tiellä kohti pysäkin keltaista kilpeä."""
    maa, v, m = aamulla(o, lahi=(-6, 6, -14, 8), tuuli=.02)
    penkereen_pysakki(o, maa)
    h = H.Ihminen("aikuinen", 0, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet() if o.t0 - 2 < q < o.t1 + 2]
    L_ = .56 * len(b)
    P_ = AS.polku([(-1.6, PYSAKILLA[1] - 1.2 - L_), (-1.9, PYSAKILLA[1] - 5), (PYSAKILLA[0] + .5, PYSAKILLA[1] - 1.2)], len(b))
    e = AS.Askellus(o, h, maa, AS.askeleet((-1.6, PYSAKILLA[1] - 1.2 - L_ - .5), PI, P_, b), kumara=.07)
    DE.nayttele(o, h, e, .3, kangas=False)
    PY.Otsalamppu(o, h, sytytys=0.0)
    aamuvalo(o, h, 420, 90)
    Joutsenet(o, [(-17.5, -9.0, math.radians(62), .16), (-19.6, -11.2, math.radians(50), .15)], maa.JZ)
    kam = lambda t, i: (np.array([-24.0, -34.0, 3.2]) + np.array([-1.5, 5.5, 5.2]) * float(S_(t, o.t0 - 2, o.t1 + 2)), np.array([4.0, 40, .8 - 2.2 * float(S_(t, o.t0 - 2, o.t1 + 2))]), 27)
    o.kamera(kam, None, keinu=.15)


def _kasi_nousee(e, p, G0, G1, s):
    """Käsivarsi asennosta G0 asentoon G1 nivel kerrallaan niin kuin ihminen sen nostaa: olka, kyynärpää ja ranne kiertyvät kukin omassa nivelessään. s = {luun alku: osuus(n)}. Ranne pysyy koko matkan kyynärvarren jatkona eikä roiku."""
    isa = "spine01"
    for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
        l_ = f"{l}.{p}"
        a, b = (np.einsum("nji,njk->nik", G[isa], G[l_]) for G in (G0, G1))
        w = s.get(l, s["olka"])
        R = np.einsum("nji,njk->nik", a, b)
        ak = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1)
        kul = np.arctan2(np.linalg.norm(ak, axis=1), np.trace(R, axis1=1, axis2=2) - 1)
        e.G[l_] = e.G[isa] @ a @ M.kierto_akselista(ak, kul * w)
        isa = l_


def _lippa(e, su, x):
    """Oikea käsi lipaksi silmien ylle. x(n): 0 = käsi roikkuu vapaana, 1 = lippa. Matkalla avoin käsi käy pystyssä ohimon vieressä, kämmen päähän päin; sama rata alas, kun x laskee."""
    F, S, Y_ = M.Ry(np.array(su)) @ np.array([0, 0, 1.0]), M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    P = e.P()
    ots = (P["eye.L"] + P["eye.R"]) / 2 + Y_ * .008 + F * .168 - S * .012                                   # sormenpäät kulmien edessä, kämmen tiehen päin alas
    e.kadet_irti()
    talteen = lambda: {q: g.copy() for q, g in e.G.items()}
    G0 = talteen()
    e.ote("R", "kammen", ots - S * .20 - Y_ * .034 + F * .02, -S, w=1.0, sormet=Y_ * .92 + F * .38, kourat=.18, kyynar=-S * .55 - Y_ * .80 + F * .35)
    Gv = talteen()
    e.G.update({q: g.copy() for q, g in G0.items()})
    e.ote("R", "kammen", ots, Y_ * .94 - F * .30, w=1.0, sormet=S * .90 + F * .42, kourat=.18, kallistus=22, kyynar=-S * .80 + F * .45 - Y_ * .75)
    G1 = talteen()
    _kasi_nousee(e, "R", G0, Gv, {"olka": S_(x, .06, .74), "lowerarm01": S_(x, 0, .70), "lowerarm02": S_(x, 0, .70), "wrist": S_(x, .1, .74)})
    _kasi_nousee(e, "R", talteen(), G1, {"olka": S_(x, .48, 1)})
    e.ohjattu["R"] = S_(x, 0, .5)


def _varjostaa(o, h, maa, t0, t1, kaantyy=None):
    """Hän seisoo kilven vieressä aurinkoon päin ja varjostaa oikealla kädellä silmiään (nousu t0-t1). kaantyy: hetki, jolloin hän alkaa kääntyä vedestä tielle päin. Palauttaa (e, suunta, w)."""
    su = PI - .12
    if kaantyy is None:
        e = seisoo(o, h, maa, su, PYSAKILLA, a=2.0, nop=.25, rauha=.8)
    else:
        e = AS.Askellus(o, h, maa, AS.kaannos(PYSAKILLA, su + .62, su, kaantyy, 1.5), a=1.6, nop=.25, rauha=.8)
    w = S_(o.t, t0, t1)
    vesi, tie = keho((-26.0, 22.0, -.5)), keho((-1.4, 60.0, 1.6))
    tk = t0 - .5 * (t1 - t0) if kaantyy is None else kaantyy
    n = S_(o.t, tk, tk + 1.7)[:, None]                                                      # ensin hän katsoo vettä, sitten tielle
    e.katso(vesi * (1 - n) + tie * n, .85)
    e.katse(vesi * (1 - n) + tie * n, .9)
    _lippa(e, su, (o.t - t0) / (t1 - t0))
    return e, su, w


def y22(o):
    """Puupuhaltimet yksin, kyselevästi: hän katsoo tulvaveden yli. Aurinko on matalalla tien päässä. Hän kääntyy sinne ja varjostaa kädellä silmiään."""
    maa, v, m = aamulla(o, lahi=(-6.5, 5, -6, 10), tuuli=.02)
    o.valotus += .20
    penkereen_pysakki(o, maa)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    d = o.t1 - o.t0
    e, su, w = _varjostaa(o, h, maa, o.t0 + .42 * d, o.t0 + .42 * d + 2.2, kaantyy=o.t0 + .17 * d)
    tukka_tuulessa(o, h, (.5, -1.0), lambda q: .12)
    DE.nayttele(o, h, e, (.25, .18))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .6, "ilo": .35 * (1 - float(S_(t, o.t0 + .4 * d, o.t0 + .6 * d))), "vakava": .3 * float(S_(t, o.t0 + .5 * d, o.t0 + .7 * d)), "kiinni": .22 * float(np.interp(t, o.t, 1 - w))})
    PY.Otsalamppu(o, h, sytytys=0.0, kireys=78)
    HU.Huuru(o, h, vali=2.8, voima=1.0)
    aamuvalo(o, h, 300, 70)
    k = o.sile(h.P["head"], 1.4)
    c = k[len(k) // 2] * [1, 1, 0] + [0, 0, 1.62]
    kp = c + np.array([1.55, 2.35, -.06])
    o.kamera(lambda t, i: (kp + np.array([-.10, -.14, 0]) * float(S_(t, o.t0, o.t1)), c, 42), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


def bussin_tulo():
    """Seuraava bussi samana ajona kolmessa otoksessa: kaukana kahden painon kohdalla, jarruttaa ja on pysähtynyt juuri ennen kuin paisutus alkaa. -> rata(t): keskikohta (x, y, suunta)"""
    ta, tb = T("puupuhaltimet_painot"), T("vaara_alku_paisuu") - .15
    ja, v = .58 * (tb - ta), 0.0                                                              # jarrutusmatka-aika
    y1 = OVELLE + 4.55
    v = 132.0 / ((tb - ta) - ja / 2)

    def r(t):
        if t < tb - ja:
            s = v * (tb - ja - t) + v * ja / 2
        else:
            u = np.clip((tb - t) / ja, 0, 1)
            s = v * ja / 2 * u ** 2 * (1 + .0 * u)
        return -1.4, y1 + float(s), -PI / 2
    return r


def y22b(o):
    """Kaksi painotettua sointua: tien päässä, auringon alla, syttyy kaksi valoa. Bussi tulee jo. Hän seisoo kilven vieressä käsi otsalla."""
    p1, p2 = T("puupuhaltimet_painot"), T("puupuhaltimet_pito")
    maa, v, m = aamulla(o, lahi=(-6.5, 5, -4, 14), tuuli=.02)
    ps = penkereen_pysakki(o, maa)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e, su, w = _varjostaa(o, h, maa, o.t0 - 3.0, o.t0 - 1.5)
    tukka_tuulessa(o, h, (.5, -1.0), lambda q: .12)
    DE.nayttele(o, h, e, (.25, .18))
    PY.Otsalamppu(o, h, sytytys=0.0)
    aamuvalo(o, h, 380, 60)
    ra = bussin_tulo()
    vilk = lambda t: .55 + 1.6 * sum(math.exp(-(t - q) / .55) * (t >= q - .02) for q in (p1, p2))
    PY.Bussi(o, ra, maa=maa, kaukaa=lambda t: 1.0, keinu=vilk, poly=0)
    kp = np.array([PYSAKILLA[0] + .95, PYSAKILLA[1] - 3.3, 1.62])
    o.kamera(lambda t, i: (kp + np.array([0, .25, 0]) * float(S_(t, o.t0, o.t1)), np.array([-.4, 60, 2.5]), 41), 8.0, lambda t, i: np.array([-1.4, 40.0, 1.5]), keinu=.3)


def v01(o):
    """Väärä alku: tiellä kaksi valoa, jotka keinuvat teeman mukana. Bussi jarruttaa keltaisen kilven kohdalle, ja hän laskee kätensä ja kääntyy sitä kohti."""
    k1, k2 = T("vaara_alku_keinuu"), T("vaara_alku_paisuu")
    maa, v, m = aamulla(o, lahi=(-6.5, 6.5, -8, 14), tuuli=.03)
    penkereen_pysakki(o, maa, (-2.75, -5.2))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    ra = bussin_tulo()
    e = AS.Askellus(o, h, maa, AS.kaannos(PYSAKILLA, PI - .12, PI / 2 + .25, k2 - 1.7, 1.2), a=1.0, rauha=.8)
    e.katso(np.array([keho((-1.4, max(ra(t)[1] - 6, OVELLE), 1.9)) for t in np.r_[o.t, o.t[-1]]])[: e.n], .8)
    _lippa(e, PI - .12, 1 - (o.t - o.t0 - .15) / 1.9)                                        # käsi laskee otsalta samaa rataa kuin nousi
    tukka_tuulessa(o, h, (.5, -1.0), lambda q: .10 + .5 * math.exp(-((q - k2 + .4) / .7) ** 2))
    DE.nayttele(o, h, e, (.25, .18), kangas=False)
    PY.Otsalamppu(o, h, sytytys=0.0)
    HU.Huuru(o, h, vali=2.6, voima=1.2)
    pu = [q for q in TU.puolet(2) if k1 - .2 < q < k2 + 1]                                # ajovalot keinuvat puolinuoteilla; kilpi pysyy, joten se on bussi alusta asti
    kei = lambda t: 1.0 - .75 * max([math.exp(-((t - q) / .26) ** 2) for q in pu[1::2]] or [0.0]) * float(S_(t, k1, k1 + .3) * (1 - S_(t, k2 - .8, k2)))
    PY.Bussi(o, ra, maa=maa, kaukaa=lambda t: float(S_(ra(t)[1], 16, 60)), keinu=kei, poly=.25)
    aamuvalo(o, h, 380, 60)
    u = lambda t: float(S_(t, o.t0, o.t1))
    o.kamera(lambda t, i: (np.array([-2.75 - .1 * u(t), -5.2 + .6 * u(t), 1.58]), np.array([-2.35, 14, 1.95]), 30), None, keinu=.35)


def v01b(o):
    """Paisutus: ovi aukeaa keltaisen kilven vieressä, sisältä tuleva valo osuu häneen, ja hän nousee kyytiin. Ovi sulkeutuu juuri ennen kertausta."""
    te = o.t1
    q = (o.t1 - o.t0) / 6.4                                                                 # eleet paisutuksen mitassa
    t = lambda s: o.t0 + s * q
    maa, v, m = aamulla(o, lahi=(-7, 6.5, -5, 12), tuuli=.03)
    penkereen_pysakki(o, maa, (-7.4, .1))
    ovi = lambda x: float(S_(x, t(.35), t(1.5)) * (1 - S_(x, te - 1.0 * q, te - .1 * q)))
    ra = lambda x: (-1.4, OVELLE + 4.55, -PI / 2)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    x0, y0 = PYSAKILLA
    b = [t(q_) for q_ in (1.75, 2.35, 3.0, 3.6, 4.15, 4.7, 5.25, 5.8, 6.35)]
    as_ = [(x, y0 + .03, PI / 2) for x in (x0 + .44, -2.92, -2.42, -1.98)] + [(-1.60, y0 + .14, PI / 2 + .55), (-1.42, y0 + .50, PI - .25), (-1.40, y0 + .98, PI), (-1.40, y0 + 1.48, PI), (-1.40, y0 + 1.98, PI)]      # käytävää taakse, istuimille
    lattia = BussinLattia(maa)
    e = AS.Askellus(o, h, lattia, AS.askeleet((x0, y0), PI / 2 + .12, as_, b, "R"), a=1.0, rauha=.8, kumara=.08)
    ka = keho((-1.4, y0 + .3, 1.55))
    e.katso(ka, .6 * (1 - S_(o.t, t(2.2), t(3.0))))
    e.kadet_irti()
    DE.nayttele(o, h, e, .25)
    PY.Otsalamppu(o, h, sytytys=0.0)
    HU.Huuru(o, h, vali=2.6, voima=.3)
    PY.Bussi(o, ra, maa=maa, poly=0, ovi=ovi)
    aamuvalo(o, h, 380, 70)
    ov = N.valo(o.s, (-2.45, OVELLE + .1, 2.46), (-3.5, OVELLE, .6), 0, .7, (.92, .96, 1.0), "Oven valo")
    ov.visible_glossy = False
    o.joka(lambda x, i: setattr(ov.data, "energy", 55 * ovi(x)))
    for p_, k_, w_ in (((-2.30, OVELLE - .75, 2.42), (-1.5, OVELLE + .3, 1.2), 20), ((-1.95, OVELLE + 1.0, 2.50), (-1.4, OVELLE + 1.6, 1.0), 16)):      # sisävalo oven yltä ja käytävältä: koko pää ja lattia näkyvät vielä sisälläkin
        va = N.valo(o.s, p_, k_, w_, .8, (.90, .95, 1.0), "Eteisen valo")
        va.visible_glossy = False
    u = lambda x: float(S_(x, o.t0, o.t1))
    o.kamera(lambda x, i: (np.array([-7.4 + .5 * u(x), .1 + .3 * u(x), 1.55]), np.array([-2.75, 3.15, 1.66]), 27), 6.3, lambda x, i: np.array([-3.0, 3.5, 1.4]), keinu=.3)


class BussinLattia:
    """Maa, jolla hän astuu bussiin: tie, ja oven kohdalta bussin lattia."""
    def __init__(self, maa, x=-2.66, z=.352):
        self.maa, self.x, self.z = maa, x, z

    def __call__(self, x, y):
        x = np.asarray(x, float)
        tie = np.max([np.asarray(self.maa(x + d, y), float) for d in (-.13, 0, .13)], 0)                 # pientareen rinteessä kenkä on korkeimman kohdan varassa eikä uppoa siihen
        return np.where(x > self.x, self.z, tie)


def _ennen():
    """Leikkaus ennen lyöntisarjaa: nyrkki on koholla ja ehtii pudota ensimmäiselle lyönnille."""
    a = takomiset()
    return a[0] - 1.05 * (a[1] - a[0])


LISTA = [("y02", T("muisto_huilu"), y02), ("y02b", T("muisto_klarinetti"), y02b), ("y03", T("torvisointu_dis"), y03), ("y04", T("K_kaanon"), y04), ("y04b", T("K_tihenee"), y04b), ("y04c", T("K_sellot"), y04c), ("y05", T("askellus"), y05), ("y06", T("hakkaus"), y06), ("y07", T("askellus_2"), y07),
         ("y07b", T("hakkaus_2"), y07b), ("y08", T("fis_urkupiste"), y08), ("y08b", T("kaanon_fis_2"), y08b), ("y08c", T("kaanon_fis_3"), y08c), ("y09", T("kaanon_huippu"), y09), ("y10", T("fis_leimahdus"), y10), ("y11", T("nousu_fis"), y11),
         ("y11b", tahti(225), y11b), ("y12", T("c_kudos"), y12), ("y12b", T("c_teema"), y12b), ("y13", T("c_isku"), y13), ("y14", T("as_molli"), y14), ("y15", T("O_huilu"), y15), ("y15b", T("O_juoksu"), y15b), ("y16", T("purkaus_3"), y16), ("y16b", T("purkaus_4"), y16b), ("y17", T("loppupaisutus"), y17),
         ("y18", T("ketju_1") - .05, y18), ("y18b", _ennen(), y18b), ("y19", T("E_duuri"), y19), ("y19b", T("E_hiipuu"), y19b), ("y20", T("pizzicatot"), y20), ("y20b", T("pizzicatot_yksin"), y20b), ("y21", T("S_teema"), y21), ("y22", T("puupuhaltimet_yksin"), y22), ("y22b", T("puupuhaltimet_painot"), y22b), ("v01", T("vaara_alku"), v01), ("v01b", T("vaara_alku_paisuu"), v01b)]
LOPPU = T("T_kertaus")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
