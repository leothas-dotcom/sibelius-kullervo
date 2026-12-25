"""Koti ja finaali ovella, 8:08-12:54 (aallon 4 loppu ja aalto 5). Talo talo.py, järvi harju_maa.py. Samat kamerapaikat palaavat: SIVU (koputus 8:57, isku 11:59), KYNNYS (9:09, 12:16), PIHA (10:05, 11:15), KUISTILTA (10:48, 11:13).
Talon akselit ovat maailman akselit: ovi y = 0, piha -y, järvi pihan alla. Kullervo katsoo oveen, kun suunta on PI."""
import math

import bpy
import numpy as np

import alku as AL
import askel as AS
import demo as DE
import hahmo as H
import harju as HA
import harju_maa as HM
import huuru as HU
import jaljet as JL
import jarvi as J
import liike as M
import metsa as ME
import nayttamo as N
import pysakki as PY
import talo as TA
import tuisku as Y
import tunturi as TU
from harju import S_, keho, kulje
from otos import ISOT, KUTSUT, SYKE, T, alukkeet

PI, LAT = math.pi, TA.LAT
TA.Puuhalkeamat.N = 1                                                                  # yksi halkeama, ei verkkoa
KULTA = (1.0, .66, .33)
RANTA_Y = -19.0                                                                        # vesiraja pihan alla

# samat kuvat, jotka palaavat
SIVU = (np.array([2.95, -.52, LAT + 1.46]), np.array([0.0, -.46, LAT + 1.36]), 42)
KYNNYS = (np.array([-1.05, -.74, LAT + .10]), np.array([.10, .02, LAT + .115]), 34)
PIHA = (np.array([-6.4, -13.2, 1.62]), np.array([.55, 0, 3.15]), 27)
TAIVAS = (np.array([-7.6, -16.8, 1.45]), np.array([.55, 0, 5.75]), 21)                   # sama piha, mutta kamera on nostanut katseensa: talo on pieni ja taivas iso
KUISTILTA = (np.array([1.32, -.075, LAT + 1.50]), np.array([1.32 - math.cos(math.radians(37)), -.075 - math.sin(math.radians(37)), LAT + 1.36]), 16)
PIELI = (np.array([.46, -1.36, LAT + 1.12]), np.array([.40, 0, LAT + 1.03]), 42)
LUMESTA = (np.array([.82, -5.55, .60]), np.array([.18, 0, .92]), 22)


def isot(a, b):
    return [q for q, _ in ISOT if a <= q < b]


# ---------- paikka ----------

class Kotimaa(HM.Penger):
    """Koti niemen kärjessä järven rannalla: tasainen piha, rinne vesirajaan, takana metsä. Vastarannat oikeasta korkeusmallista."""
    def __init__(self):
        super().__init__(korkeus=1.35)
        self.tiet, self.polut, self.aukiot, self.uppo = [], [], (), 0.0

    def ranta(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        lahi = y - RANTA_Y - .010 * (np.abs(x) - 14).clip(0) ** 1.5 + 1.1 * HM.RA.kohina(x, 0 * y, 9, 2, 31)
        return np.where((np.abs(x) < 400) & (y < 400), lahi, np.minimum(self._kartta(x, y)[1], -40))

    def etaisyys(self, x, y, vain_tiet=False):
        return np.hypot(np.maximum(np.abs(np.asarray(x, float) - .5) - 10, 0), np.maximum(np.maximum(np.asarray(y, float) - 8.5, -19 - np.asarray(y, float)), 0)) - .5

    def maa(self, x, y):
        """Pihan ympärillä oleva maa: painunut kevätlumi, reunassa talon oman pihan alle."""
        r = self.ranta(x, y)
        z = .10 + .10 * HM.RA.kohina(x, y, 3.2, 3, 12) + .05 * HM.RA.kohina(x, y, .8, 2, 13) + .028 * np.maximum(np.asarray(y, float) - 9, 0) - (1.65 * (1 - S_(r, -1.5, 9.5)))
        d = np.minimum.reduce(np.broadcast_arrays(np.asarray(x, float) + 10, 11 - np.asarray(x, float), np.asarray(y, float) + 15))
        d = np.where(np.asarray(y, float) > .5, np.minimum(d, 1.4 - (np.asarray(y, float) - .5)), d)
        return z - .42 * S_(d, .1, 1.5)

    def __call__(self, x, y):
        """Mihin jalka osuu: kuisti, rappuset, piha tai ranta."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        z = np.where((x > -9.4) & (x < 10.4) & (y > -14.4) & (y < .5), TA.maan_korkeus(x, y)[0], self.maa(x, y))
        for i in range(3):
            y1 = -TA.KU_Y - i * TA.ETENEMA
            z = np.where((np.abs(x) < 1.1) & (y <= y1) & (y > y1 - TA.ETENEMA), np.maximum(z, LAT - (i + 1) * TA.NOUSU), z)
        return np.where((np.abs(x) < TA.KU_X) & (y > -TA.KU_Y), LAT, z)


def ikkunavalo(t):
    """Huoneen valo: palaa, kunnes 12. kutsun kolme lyöntiä sammuttaa kolme lamppua; viimeisellä soinnulla se syttyy."""
    a = KUTSUT[11]
    return 1.0 - .36 * float(S_(t, a[0], a[0] + .05)) - .34 * float(S_(t, a[1], a[1] + .05)) - .30 * float(S_(t, a[2], a[2] + .05)) + float(S_(t, T("viimeinen") - .04, T("viimeinen")))


def kuistilamppu(t):
    return float(1 - S_(t, T("katko"), T("katko") + .05))


class Koti:
    """Talo, piha, järvi, metsä ja yö. Kaikki hetket tulevat musiikista; k menee Talo-luokalle."""
    def __init__(self, o, metsa=True, jarvi=True, rev=None, kajo=2.2, kuu=.40, valotus=1.0, tukka=None, lumipeite=False, usva=1 / 2200.0, linjat=(), pilvi=None, **k):
        HM.yo(o, kuu=kuu, valotus=valotus, usva=usva)
        if pilvi:                                                                      # lumipilven oma hajavalo
            ME.PILVEN_VALO = pilvi
        self.o, self.maa = o, Kotimaa()
        t0 = o.t0
        k.setdefault("ikkunat", {"iso": ikkunavalo})
        k.setdefault("lukko", lambda t: ((1.0, .05, .03), 1.0))
        k.setdefault("luisu", None if t0 < T("kooda") else "poissa")
        k.setdefault("tippa", [q for q in SYKE if o.t0 - 1 < q < o.t1 + .5])
        k.setdefault("tipan_valo", 2.5)
        TA.Talo.lumipeite = lumipeite
        self.ta = TA.Talo(o, **k)
        self._ovi_ulospain()
        m = TA.m_kevatlumi("Pihan ymparys", True)
        at = lambda X, Y_: dict(lumi=np.clip(.80 + .5 * HM.RA.kohina(X, Y_, 5.0, 3, 8) - 1.3 * (1 - S_(self.maa.ranta(X, Y_), .2, 3.0)), 0, 1))
        HM._ruudukko("ymparys", np.arange(-42, 42.1, .30), np.arange(-26, 40.1, .30), self.maa.maa, m, at, None, lambda X, Y_, Z: Z > self.maa.JZ - .3)
        HM._ruudukko("ymparys_kauka", np.arange(-160, 161, 2.5), np.arange(-60, 260, 2.5), self.maa.maa, m, at, (-41, 41, -25, 39), lambda X, Y_, Z: Z > self.maa.JZ - .3)
        if jarvi:
            mj = HM.m_jaa()
            aj = lambda X, Y_: dict(ranta=np.clip(-self.maa.ranta(X, Y_), -5, 100))
            HM._ruudukko("jaa_lahi", np.arange(-160, 161, 2.0), np.arange(-170, -10, 1.0), self.maa.JZ, mj, aj)
            HM._ruudukko("jaa_kauka", np.arange(-7200, 7201, 40.0), np.arange(-7200, -100, 40.0), self.maa.JZ - .02, mj, lambda X, Y_: dict(ranta=np.full(X.shape, 60.0)))
            mj.node_tree.nodes["tuuli"].outputs[0].default_value = .06
            HM.rannat(self.maa)
        if metsa:
            P = ME.kuuset(self.maa, alue=(-46, 46, 9, 62), tiheys=.075, siemen=6, vapaa=1.0, linjat=linjat, lisat=[q for q in ((-12.5, 7, 12.5), (-15.5, 3, 11), (13.5, 6, 13), (17.0, 1.0, 10.5), (-18.5, -4, 9.5), (20.5, -6, 11)) if not (len(linjat) and q[0] > 0)])
            P[:, 2] = self.maa.maa(P[:, 0], P[:, 1]) - .15
            ME.ei_pudotusta(o, self.maa, P, paljaana=True)
        self.rev = None
        if rev is not None:
            r = self.rev = J.Revontulet(o, teho=0, taivas=True, kajo=kajo)
            o.joka(r.paivita)
            o.joka(lambda t, i: r.saada(teho=float(rev(t))))
        self._lamppu()

    def _ovi_ulospain(self):
        """Suomalainen ulko-ovi aukeaa ulos: sarana siirtyy karmin etureunaan heti raon auetessa."""
        sa, f = self.ta.saranat, self.ta.auki_f

        def g(t, i):
            a = float(f(t))
            if a <= 1e-5:
                return
            u = float(S_(a, 0, .10))
            sa.location = (-TA.OVI_L / 2 + .014 * u, TA.OVI_Y - .092 * u, LAT + .034)
            sa.rotation_euler = (0, 0, -1.80 * a)
        self.o.joka(g)

    def _lamppu(self):
        o, p = self.o, np.array([0, -.95, 2.86])
        m = PY.Q.m_valo("Kuistin kupu", (1.0, .70, .40), 14)
        t_ = m.node_tree                                                                 # sammuneena kupu on maitolasia, joka saa valonsa kuusta: pelkkä hohto näkyi litteänä kiekkona
        ul = next(q for q in t_.nodes if q.type == "OUTPUT_MATERIAL")
        la, su = t_.nodes.new("ShaderNodeBsdfPrincipled"), t_.nodes.new("ShaderNodeAddShader")
        la.inputs["Base Color"].default_value, la.inputs["Roughness"].default_value = (.62, .60, .55, 1), .22
        t_.links.new(ul.inputs[0].links[0].from_socket, su.inputs[0])
        t_.links.new(la.outputs[0], su.inputs[1])
        t_.links.new(su.outputs[0], ul.inputs[0])
        k = PY.Q.laatikot("kuistilampun kanta", [p + [0, 0, .085]], [(.09, .09, .05)], N.aine("Lampun kanta", (.03, .03, .032), .5), viiste=.01)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=.062, location=tuple(p))
        ku = bpy.context.object
        ku.data.materials.append(m)
        for q in ku.data.polygons:
            q.use_smooth = True
        ku.visible_shadow = False
        v = self.lamppu = N.valo(o.s, tuple(p), tuple(p - [0, 0, 1]), 0, .12, (1.0, .72, .44), "Kuistilamppu")
        v.data.type = "POINT"
        v.data.shadow_soft_size = .062
        v.visible_glossy = False

        def f(t, i):
            x = kuistilamppu(t)
            v.data.energy = 46 * x
            v.hide_render = x < 1e-3
            DE._saada(m, "teho", 14 * x)
        o.joka(f)


class Valojuova:
    """Oven alla lämmin rako ja siinä toisen varjo, ei jalkoja: jalat(t) -> [(x, paikalla 0..1), ...]. voima(t) = eteisen valo.
    Sama pehmeä puolivarjo himmentää juovan ja kaksi valoa: leveä kajo ja lattiaa pitkin viistävä valo, joka vie varjon laudoille."""
    SYVYYS = 5.5                                                                       # varjon keskellä valoa jää exp(-SYVYYS)

    def _varjo(self, s, teho):
        """Hehku, jota varjo himmentää kohdan x mukaan. Reuna on eksponentiaalinen, jotta se on pehmeä myös ylivalottuvassa juovassa."""
        x = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Position")}).outputs[0]
        su = 0.0
        for j in range(2):
            d = s.m("ABSOLUTE", s.m("SUBTRACT", x, s.arvo(f"paikka{j}")))
            su = s.m("ADD", su, s.m("MULTIPLY", s.ala(d, .008, .098, 1, 0), s.arvo(f"paino{j}")))
        return s.m("MULTIPLY", s.arvo("teho", teho), s.m("EXPONENT", s.m("MULTIPLY", s.m("MINIMUM", su, 1), -self.SYVYYS)))

    def __init__(self, o, voima, jalat):
        z = LAT + .0365
        m, s, ul = PY.Q.uusi("Kynnysvalo")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": KULTA, "Strength": self._varjo(s, 9)}).outputs[0], ul.inputs[0])
        PY.Q.laatikot("kynnysvalo", [(0, TA.OVI_Y - .001, z)], [(TA.OVI_L - .02, .002, .011)], m)
        valot = []
        for nimi, teho, haja in (("Kynnyksen kajo", 1.8, 180), ("Kynnyksen viisto", 2.2, 16)):
            v = N.valo(o.s, (0, TA.OVI_Y - .006, z), (0, -1.4, LAT - .05), 0, .3, KULTA, nimi)
            v.data.shape, v.data.size, v.data.size_y, v.data.spread = "RECTANGLE", TA.OVI_L - .06, .010, math.radians(haja)
            v.visible_camera = v.visible_glossy = False
            v.data.use_nodes = True
            v.data.node_tree.nodes.clear()
            q = type(s)(v.data.node_tree)
            q.t.links.new(q.n("ShaderNodeEmission", {"Strength": self._varjo(q, 1)}).outputs[0], q.n("ShaderNodeOutputLight").inputs[0])
            valot.append((v, teho))

        def f(t, i):
            x = float(voima(t))
            DE._saada(m, "teho", 9 * x)
            for v, teho in valot:
                v.data.energy, v.hide_render = teho * x, x < 1e-3
            for j, (a, w) in enumerate(jalat(t)):
                for k in (m, *(v.data for v, _ in valot)):
                    DE._saada(k, f"paikka{j}", a - .09 * (1 - w))                          # liukuu sivusta paikalleen
                    DE._saada(k, f"paino{j}", w)
        o.joka(f)


# ---------- teot ----------

def lyonti(t, het, veto=.13, ennen=.20, jalkeen=.30):
    """Nyrkin etäisyys ovesta: ennen ensimmäistä lyöntiä koholla, osuu tasan hetkellä, lepää ovea vasten ja vetäytyy vasta juuri ennen seuraavaa."""
    t = np.asarray(t, float)
    het = sorted(het)
    if not het:
        return np.zeros(t.shape)
    d = np.where(t < het[0] - ennen, veto, 0.0)
    for j, h in enumerate(het):
        vali = 9.0 if j == 0 else h - het[j - 1]
        e = min(ennen, vali * .42)
        k = min(jalkeen, vali * .40)
        ylos = 1.0 if j == 0 else S_(t, h - e - k, h - e)
        d = np.maximum(d, np.where(t < h, veto * ylos * (1 - np.clip((t - h + e) / e, 0, 1) ** 1.8), 0.0) * (t > (h - vali)))
    return d


class Rapina:
    """Katoksen reunalta iskusta irtoava hieno lumi: jokainen isku pudottaa oman ryöppynsä voimansa mukaan, hiukkaset putoavat ilmanvastuksen rajanopeudella maahan ja jäävät siihen. Mikään ei leiju eikä nouse."""
    def __init__(self, o, iskut, x=(-1.45, 1.45), y=-TA.KAT_Y + .02, z=TA.KAT_Z1 + .06, n=1500, koko=.0017, lattia=.10, siemen=6):
        import pinta as PP
        r = np.random.default_rng(siemen)
        P = []
        for t, w in iskut:
            m = int(n * w)
            P.append(np.column_stack([t + r.exponential(.10, m) + r.uniform(0, .10, m), r.uniform(*x, m), y + r.normal(0, .05, m) - r.exponential(.05, m), np.full(m, z) + r.normal(0, .03, m), r.normal(0, .07, m), r.normal(-.05, .07, m), np.clip(1.55 * r.lognormal(0, .30, m), .8, 3.2), koko * r.lognormal(0, .35, m)]))
        self.P, self.la, self.f = np.concatenate(P), lattia, r.uniform(0, 6.28, sum(len(q) for q in P))
        m, s, ul = PY.uusi("Rapina")
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": (.72, .80, 1.0), "Strength": .10}), 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.9, .92, .96)})}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new("rapina")
        me.vertices.add(len(self.P))
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("rapina", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        self.ob.visible_diffuse = self.ob.visible_shadow = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        t0, x, y, z, vx, vy, vt, k = self.P.T
        a = np.maximum(t - t0, 0)
        ta = vt / 9.81
        zz = z - vt * (a - ta * (1 - np.exp(-a / ta)))
        e = 1 - np.exp(-a * 1.5)
        q = np.column_stack([x + vx * e + .012 * np.sin(a * 5 + self.f) * np.minimum(a, 1), y + vy * e, np.maximum(zz, self.la)])
        nak = (t >= t0) & (zz > self.la)
        self.ob.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.ob.data.attributes["koko"].data.foreach_set("value", (k * nak).astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()
        self.ob.hide_render = not nak.any()


def koputtaa(e, p, x, z, het, w, veto=.09):
    """Koputus rystysillä: etu- ja keskisormen nivelet osuvat oveen tasan hetkillä het, liike lähtee kyynärpäästä ja ranne napauttaa."""
    d = lyonti(e.t, het, veto, .16, .22)
    return e.ote(p, "rystyt", keho((x, TA.OVI_Y, LAT + z)), etaisyys=d, w=w, kallistus=26 * d / veto)


def hakkaa_nyrkilla(e, p, x, z, het, w, veto=.22, alku=0.0):
    """Hakkaaminen: nyrkin syrjä osuu oveen hetkillä het. Veto kaartaa taakse ja ylös kyynärpään ympäri."""
    d = np.maximum(lyonti(e.t, het, veto, .24, .26), alku)
    k = np.column_stack([np.full(e.n, x), LAT + z + .30 * d, np.full(e.n, -TA.OVI_Y)])
    return e.ote(p, "syrja", k, etaisyys=d, w=w, kallistus=60 * d / max(veto, .2))


def ovella(o, h, maa, y=-.66, x=.02, su=PI, a=1.2, nop=.3, rauha=.7, liike=None):
    return ME.seisoo(o, h, maa, su, (x, y), a=a, nop=nop, rauha=rauha, syv=0.0)


def nojaa(e, kulma, su=PI, luut=None):
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna(luut or {"spine05": .30, "spine04": .45, "spine03": .65, "spine02": .85, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": .95, "neck03": .9, "head": .85}, M.kierto_akselista(ax, np.broadcast_to(kulma, (e.n,))))
    return e


def valaise(o, h, lampusta=26, kuu=34, puoli=1, ikkuna=0.0):
    """Kuistilampun lämmin valo ylhäältä ja kuu pihalta. Lamppu sammuu katkossa. Oikea lamppu on niin lähellä päätä, että se polttaisi hiukset puhki: hänet valaisee sen pehmeämpi kaksonen."""
    for q in o.s.objects:
        if q.type == "LIGHT" and q.name.startswith("Kuistilamppu"):
            c = bpy.data.collections.new("Ei lamppua")
            for x in h.osat:
                c.objects.link(x)
            for x in c.collection_objects:
                x.light_linking.link_state = "EXCLUDE"
            q.light_linking.receiver_collection = c
    a = DE.seuraa(o, h, (1.25 * puoli, .32, 2.20), (0, 0, 1.35), lampusta, .6, (1.0, .72, .44), "Lampusta")
    b = DE.seuraa(o, h, (2.6 * puoli, -3.4, 2.6), (0, 0, 1.2), kuu, 1.4, (.48, .64, 1.0), "Kuutamo")
    o.joka(lambda t, i: setattr(a.data, "energy", 1.3 * lampusta * max(kuistilamppu(t), 1e-4)))
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    return a, b


def mies(o, tarkkuus=2):
    return H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")


def kehoon_suunta(su, matka, korkeus=0.0):
    """Piste kehon akseleissa matkan päässä suuntaan su(n)."""
    su = np.asarray(su, float)
    return np.stack([np.sin(su) * matka, 0 * su + korkeus, np.cos(su) * matka], -1)


def TULOJALJET():
    """Jäljet, jotka jäivät, kun hän tuli tieltä pihan poikki portaille."""
    return JL.jaljet_polusta([*PIHATIE, (1.5, -5.2), (.35, -3.3), (.05, -2.5)])


def LAHTOJALJET():
    """Jäljet, joita pitkin hän lähti ovelta viimeisen kerran, laudan ohi pihan reunaan."""
    return JL.jaljet_polusta([(.05, -2.45), (.10, -3.2), (-.35, -5.2), (-.85, -8.6), (-1.1, -12.4)], siemen=7)


def lumi(o, ko):
    """Näkyvä lumen pinta ja se, kuinka syvälle kenkä painuu: kävely ja jäljet lukevat samaa."""
    if not hasattr(ko, "lumimaa"):
        ko.lumimaa = JL.Lumimaa(o, ko.maa)
    return ko.lumimaa


def jaljet(o, ko, e=None, *aiemmat):
    """Oikeat painaumat lumeen: hänen omat askeleensa tässä otoksessa ja ne, jotka jäivät aiemmin."""
    K_ = [q for a in aiemmat for q in (a() if callable(a) else a)] + (list(e.jaljet) if e is not None else [])
    K_ = [q for i, q in enumerate(K_) if q[3] > o.t0 or not any(math.hypot(q[0] - r[0], q[1] - r[1]) < .27 for r in K_[i + 1:] if r[3] <= o.t0)]      # päällekkäin osuneista vanhoista jää viimeinen
    return JL.Jaljet(o, lumi(o, ko), K_)


def askelten_jaljet(A):
    """Askellistan jäljet valmiina: samat paikat, joihin hän edellisessä otoksessa astui."""
    return [(x, y, math.atan2(-math.cos(r), math.sin(r)), -1e6, -1e6, p) for _, p, x, y, r in A["askel"]]


# ---------- piha ----------

def p05(o):
    """Huilun ryöpyt: vanha peltinen postilaatikko tien varressa. Siinä lukee pienellä isän nimi, KALERVO. Hän tulee taustalla ja pysähtyy, kun näkee sen."""
    HM.yo(o, usva=1 / 2200.0)
    maa, P, m = HM.harju(o, lahi=(-5, 9, -6, 14), alue=(-40, 60, -20, 160), kiellot=[(4.9, 0, 4.2), (3.6, -2.5, 3.2)], linjat=[((3.6, -2.5), (4.9, 1), 2.0), ((4.9, 0), (0, 16), 3.0)], pysakki=False)
    x, y = 4.75, .0
    ju, te = TA.postilaatikko(o, (x, y, float(maa(x, y)) - .02), .12)
    h = mies(o, 1)
    e = HA.tiella(o, h, maa, 2.9, 10.5, TU.puolet(), pituus=.85, suunta=.30)
    e.katso(keho((*te[:2], te[2])), .8 * S_(o.t, o.t0 + 1.4, o.t0 + 2.6))
    DE.nayttele(o, h, e, .3, kangas=False)
    HU.Huuru(o, h, vali=2.0, voima=1.4)
    a = N.valo(o.s, (x - 1.3, y - 1.7, te[2] + 1.0), tuple(te), 16, .35, (1.0, .84, .62), "Bussin takavalo")
    a.visible_glossy = False
    b = DE.seuraa(o, h, (2.4, 2.4, 2.8), (0, 0, 1.2), 70, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (b,), h.osat)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (te + np.array([-.42 + .10 * S_(t, o.t0, o.t1), -1.30, .10]), te + np.array([-.16, .3, -.01]), 44), 2.8, lambda t, i: te, keinu=.25)


PIHATIE = [(5.6, -15.5), (3.9, -11.5), (2.75, -8.2), (2.35, -7.1)]                      # tieltä pihalle; tästä hän jatkaa portaille


def p06(o):
    """Torven laulu jousilla: koti. Ikkunan kultainen valo lumella. Hän tulee pihalle, pysähtyy valon reunaan ja kävelee sitten sen läpi portaiden juurelle."""
    ko = Koti(o)
    h = mies(o, 1)
    s1, v = T("laulu_laskee") + 2.2, HA.tahti(376) - HA.tahti(375.5)
    Q_ = AS.polku(PIHATIE, 15)
    A = AS.askeleet(PIHATIE[0], .36 + PI, [*Q_, Q_[-1]], [s1 - (15 - k) * v for k in range(16)])
    R_ = AS.polku([PIHATIE[-1], (1.2, -4.4), (.05, -2.50)], 8)                          # laulu nousee Fis-duuriin: hän uskaltaa valoon ja portaille asti
    A = AS.jatkuu(A, [*R_, (*R_[-1], PI)], np.linspace(T("laulu_fis") + .15, o.t1 - .25, 9))
    e = AS.Askellus(o, h, lumi(o, ko), A, kumara=.10)
    e.katso(keho(ko.ta.kohdat["iso"]), .85)
    DE.nayttele(o, h, e, .3, kangas=False)
    jaljet(o, ko, e)
    HU.Huuru(o, h, vali=2.2, voima=1.4)
    a = DE.seuraa(o, h, (1.0, 3.4, 1.9), (0, 0, 1.2), 40, 1.0, KULTA, "Ikkunasta")
    b = DE.seuraa(o, h, (-2.6, -2.4, 2.6), (0, 0, 1.2), 46, 1.4, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    k0, k1 = np.array([-3.0, -16.0, 1.55]), np.array([-2.2, -13.4, 1.60])
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1 + 1), np.array([1.3, 0, 2.15]), 29), None, keinu=.35)


ASKELMA = [-TA.KU_Y - (i + .5) * TA.ETENEMA for i in (2, 1, 0)]                        # rappusten keskikohdat alhaalta ylös (maailman y)


def p07(o):
    """Laulu kiipeää portaittain, ja hän kuistille: joka nousulla yksi rappunen, ja hän tuo toisen jalan viereen ennen kuin uskaltaa seuraavalle. Kasvot kohti ovea, valo kasvaa."""
    ko = Koti(o)
    h = mies(o, 2)
    t1 = T("laulu_kaantyy")
    ylos = isot(T("laulu_a") + 3, t1)[0]
    het = [T("laulu_nousu") + .95, T("laulu_a"), (T("laulu_a") + ylos) / 2, ylos]
    x = .05
    A = AS.askeleet((x, -2.50), PI, [q for y in ASKELMA for q in ((x, y), (x, y))] + [(x, -1.14), (x, -.80), (x, -.80)],
                    [q for t in het[:3] for q in (t, t + .85)] + [ylos, ylos + .80, ylos + 1.45])
    e = AS.Askellus(o, h, lumi(o, ko), A, a=1.0, kadet=.55)
    nojaa(e, .09 * sum(np.exp(-((o.t - q + .25) / .35) ** 2) for q in het))
    n = keho(ko.ta.kohdat["viivat"])
    e.katso(keho((0, .4, LAT + 1.5)) * (1 - S_(o.t, t1 - .3, t1 + .8))[:, None] + n * S_(o.t, t1 - .3, t1 + .8)[:, None], .8)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .5 + .3 * S_(t, t1, t1 + 2), "suru": .3, "ilo": .25 * S_(t, t1 + .3, t1 + 1.5)})
    HU.Huuru(o, h, vali=2.2, voima=1.3)
    valaise(o, h, 3.2, 26)
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (np.array([1.02, -.30, LAT + 1.30]) + np.array([.1, 0, .12]) * S_(t, o.t0, o.t1), k[min(i, len(k) - 1)] + np.array([.02, 0, -.05]), 34), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def p07b(o):
    """Kääntyy: ovenpielessä on vanha puukolla kaiverrettu nimi, puoliksi maalin alla. Hänen sormenpäänsä kulkevat sen yli. laulu_c: kämmen aukeaa, ja siinä on vanha avain; ovessa peitelevy ja punainen piste."""
    ko = Koti(o, metsa=False, jarvi=False)
    h = mies(o, 2)
    vi, ni = ko.ta.kohdat["viivat"], ko.ta.kohdat["nimi"]
    e = ME.seisoo(o, h, ko.maa, PI - .42, (-.02, -.56), a=1.4, nop=.3, rauha=.7, syv=0.0)
    ylin = np.array([TA.PIELI_X, TA.PIELI_Y, LAT + 1.03])
    tk = T("laulu_c")
    w = S_(o.t, o.t0 - .6, o.t0 + .8)
    m = S_(o.t, o.t0 + .7, o.t1 - .3)                                                      # sormenpäät kulkevat nimen yli kirjain kerrallaan
    e.ote("R", "sormet", keho((0, TA.PIELI_Y, 0)) + np.column_stack([ni[0] - .050 + .075 * m, np.full(e.n, ni[2] - .040), 0 * m]), w=w, kierto=-52)
    e.katso(keho(ylin), .8)
    DE.nayttele(o, h, e, (.10, .3), kangas=False)
    valaise(o, h, 16, 20)
    t = N.valo(o.s, (1.5, -1.5, LAT + 1.9), tuple(ni), 13, .35, (1.0, .74, .48), "Pielen valo")
    t.visible_glossy = False
    a, b, f = PIELI
    o.kamera(lambda q, i: (a + np.array([.05, .10, 0]) * S_(q, o.t0, o.t1), b, f), 4.5, lambda q, i: ni, keinu=.25)


def pielella(e, p, z, w, x=None):
    """Sormet ovenpielen viivalla korkeudella z (n): käsivarsi kulkee seinän suuntaisesti, joten se ei peitä nimeä kameralta."""
    z = np.broadcast_to(np.asarray(z, float), (e.n,))
    koh = np.column_stack([np.full(e.n, (TA.PIELI_X if x is None else x) - .085), z - .045, np.full(e.n, -(TA.PIELI_Y - .040))])
    e.kasi(p, koh, w, kyynar=np.array([-.3, -.9, .25]), kammen=(np.array([.95, .30, -.10]), np.array([.05, .05, -1.0])), akselilla=True)


def avain(o, h, p="R", siirto=(0, 0, 0), kiinni=lambda t: 0.0, kulma=(.82, .57)):
    """Vanha rautainen avain kämmenellä: liikkuu käden mukana. kiinni(t) 0..1: sormien sulkeutuessa avain painuu kämmeneen ja jää niiden alle."""
    m = N.aine("Vanha avain", (.30, .225, .15), .36, .9)
    a = np.linspace(0, 2 * PI, 20)
    osat = [PY.Q.putki("avaimen rengas", [(.0, .013 * math.cos(q), .013 * math.sin(q)) for q in a], .0026, m, 10),
            PY.Q.putki("avaimen varsi", [(0, -.013, 0), (0, -.030, 0), (0, -.066, 0)], [.0030, .0034, .0026], m, 12),
            PY.Q.laatikot("avaimen lehti", [(0, -.058, .0085), (0, -.050, .006)], [(.0034, .0052, .015), (.0034, .0052, .010)], m, viiste=.0006)]
    ju = PY._tyhja("avain")
    for q in osat:
        q.parent = ju
    from mathutils import Matrix
    P1, P2, W = h.P[f"finger2-1.{p}"], h.P[f"finger5-1.{p}"], h.P[f"wrist.{p}"]

    def f(t, i):
        j = min(i, len(W) - 1)
        pit = (P1[j] + P2[j]) / 2 - W[j]
        pit /= np.linalg.norm(pit)
        siv = P1[j] - P2[j]
        siv -= pit * (siv @ pit)
        siv /= np.linalg.norm(siv)
        nor = np.cross(siv, pit) * (1 if p == "R" else -1)                               # kämmenestä ulos
        nor = nor if nor[2] > -2 else -nor
        c = W[j] * .30 + (P1[j] + P2[j]) / 2 * .70 + nor * (.020 - .013 * min(1.0, float(kiinni(t)) * 1.6)) + pit * siirto[0] + siv * siirto[1] + nor * siirto[2]
        lin = (siv * kulma[0] + pit * kulma[1]) / math.hypot(*kulma)                    # varren suunta: (peukalon puolelle, sormia kohti)
        R = np.column_stack([nor, -lin, np.cross(nor, -lin)])
        for q in osat:
            q.hide_render = float(kiinni(t)) > .62
        ju.matrix_world = Matrix([[*R[k], c[k]] for k in range(3)] + [[0, 0, 0, 1]])
    o.joka(f)
    return ju


def p07c(o):
    """laulu_c: hänen kämmenellään vanha avain. Ovessa avaimenreiän paikalla on kiiltävä peitelevy ja sen yläpuolella uusi lukko, jossa palaa punainen piste. Avain ei sovi enää mihinkään, ja käsi vetäytyy."""
    ko = Koti(o, metsa=False, jarvi=False, lukko=lambda t: ((1.0, .05, .03), 1.0 + 8.0 * max([math.exp(-(t - q) / .16) for q in (T("laulu_c") + .05,) if t >= q] or [0.0])))
    h = mies(o, 2)
    pl = ko.ta.kohdat["peitelevy"]
    e = ME.seisoo(o, h, ko.maa, 1.96, (-.34, -.44), a=1.4 + o.t0 - T("laulu_kaantyy"), nop=.3, rauha=.7, syv=0.0)
    tc = T("laulu_c")
    ko_ = S_(o.t, tc - .55, tc) * (1 - S_(o.t, tc + .7, tc + 1.25))                      # laulu_c: avain peitelevylle, eikä siinä ole enää reikää
    koh = keho(pl + np.array([-.155, -.17, .02])) + np.column_stack([.075 * ko_, 0 * ko_, -.085 * ko_])
    e.kasi("L", koh, np.ones(e.n), kyynar=np.array([-.3, -.9, .25]), kammen=(np.array([.97, .02, -.05]), np.array([.02, 1.0, .22])), akselilla=True)
    e.katso(koh, .9)
    ts = o.t1
    DE.nayttele(o, h, e, (lambda t: .30 + .10 * float(S_(t, tc + .7, tc + 1.4)), .3), kangas=False)      # avain on kämmenellä koko kuvan ajan: mitään ei ilmesty eikä katoa
    avain(o, h, "L")
    valaise(o, h, 5, 14)
    t = N.valo(o.s, (1.1, -1.7, LAT + 1.9), tuple(pl), 6, .30, (1.0, .74, .48), "Avaimen valo")
    t.visible_glossy = False
    o.kamera(lambda q, i: (pl + np.array([.02, -.98, .62]), pl + np.array([-.045, -.10, .105]), 40), 4.0, lambda q, i: pl + np.array([-.05, -.17, .04]) if q < ts else pl, keinu=.25)


# ---------- koputus ----------

def p08(o):
    """Paisutus on epäröintiä: käsi nousee koko ajan ja pysähtyy kämmenen päähän ovesta. Kolme koputusta patarummun kutsulla. Puhdas sivukuva, sama kuin poron luona."""
    ko = Koti(o, metsa=False)
    h = mies(o, 2)
    k = KUTSUT[0]
    e = ovella(o, h, ko.maa, y=-.56)
    w = S_(o.t, o.t0 + .5, T("h_urkupiste"))
    koputtaa(e, "R", .13, 1.38, k, w)
    e.katso(keho((.05, .1, LAT + 1.45)), .6)
    e.katse(keho((.05, .1, LAT + 1.42)), 1.0)
    DE.nayttele(o, h, e, (.52, lambda t: .25 + .70 * float(S_(t, T("h_urkupiste") - 1.6, T("h_urkupiste") - .2))))
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .35, "hellyys": .45})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    valaise(o, h, 7, 30)
    a, b, f = SIVU
    o.kamera(lambda t, i: (a + np.array([.55, 0, 0]) * (1 - S_(t, o.t0 - 1, T("h_urkupiste"))), b, f), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.2)


def lukon_vilku(t):
    """Lukko vastaa jokaiseen kutsuun kolmella välähdyksellä."""
    return max([math.exp(-(t - q) / .14) for k in KUTSUT for q in k if 0 <= t - q + .01 < 1.0] or [0.0])


def p09l(o):
    """Lukko vastaa hänelle: patarummun toisella kutsulla punainen piste välähtää kolmesti. Näppäimistö läheltä, hänen huurunsa lasissa."""
    ko = Koti(o, metsa=False, jarvi=False, lukko=lambda t: ((1.0, .05, .03), .8 + 12 * lukon_vilku(t)))
    lu = ko.ta.kohdat["lukko"]
    t_ = N.valo(o.s, (-.9, -1.3, LAT + 1.9), tuple(lu), 5, .4, (1.0, .74, .48), "Lukon valo ylhaalta")
    t_.visible_glossy = False
    p = N.valo(o.s, tuple(lu + [0, -.10, .03]), tuple(lu), 0, .02, (1.0, .06, .03), "Lukon hehku")
    p.visible_glossy = False
    o.joka(lambda t, i: setattr(p.data, "energy", .05 + .9 * lukon_vilku(t)))
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (lu + np.array([-.17, -.52, .07]), lu + np.array([-.015, 0, .018]), 44), 3.2, lambda t, i: lu, keinu=.2)


def p09a(o):
    """Ensimmäinen kaari: hän odottaa. Lukon punainen valo välähtää joka kutsulla kolmesti hänen poskellaan. Katse painuu oven alareunaan."""
    ko = Koti(o, metsa=False, lukko=lambda t: ((1.0, .05, .03), .6 + 9 * lukon_vilku(t)))
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.72, a=1.8)
    td = T("kaari_d")
    n = S_(o.t, td, td + 1.0)[:, None]
    ka = keho((.02, .3, LAT + 1.62)) * (1 - n) + keho((.02, .05, LAT + .1)) * n
    e.katso(ka, .75)
    e.katse(ka, 1.0)
    nojaa(e, -.05 * S_(o.t, T("kaari_1_huippu") - .5, T("kaari_1_huippu") + .8))
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": .25 * S_(t, o.t0 + .5, T("kaari_1_huippu")) * (1 - S_(t, td - 1, td + .5)), "hellyys": .5, "suru": .15 + .35 * S_(t, td, td + 1.5)})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    valaise(o, h, 16, 40)
    pu = DE.seuraa(o, h, (.42, .55, 1.28), (0, 0, 1.52), 0, .05, (1.0, .06, .03), "Lukon valo")
    AL.vain(o, (pu,), h.osat)
    o.joka(lambda t, i: setattr(pu.data, "energy", 1.5 + 34 * lukon_vilku(t)))
    k = o.sile(h.P["head"], 1.4)
    o.kamera(lambda t, i: (np.array([-.42, -.03, LAT + 1.60]), k[min(i, len(k) - 1)] + np.array([.06, 0, .035]), 30), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.2)


def p09b(o):
    """Toinen kaari: kynnys lattian tasalta. Kuudennella kutsulla hän koputtaa kovempaa. Seitsemännellä valojuovaan tulee toisen jalan varjo, sitten toisen, ja ne jäävät siihen. Yhdeksännellä ne lähtevät. Lopuksi lähtee hänkin: hänen kenkänsä kulkevat kuvasta ikkunaa kohti."""
    k6, k7, k9 = KUTSUT[5], KUTSUT[6], KUTSUT[8]
    ko = Koti(o, metsa=False, tarina=lambda t: max([math.exp(-(t - q) / .10) for q in k6 if 0 <= t - q < .8] or [0.0]))
    h = mies(o, 2)
    A = AS.askeleet((-.05, -.52), PI, [(.12, -.60, 2.2), (.62, -.70, PI / 2), (1.15, -.75, PI / 2)], [o.t1 - 1.25, o.t1 - .70, o.t1 - .18], eka="R")      # kukaan ei avaa: hän lähtee ikkunalle
    e = AS.Askellus(o, h, ko.maa, A, a=1.2, rauha=1.0)
    koputtaa(e, "R", .10, 1.40, k6, S_(o.t, k6[0] - 1.2, k6[0] - .5) * (1 - S_(o.t, k6[2] + .4, k6[2] + 1.4)))
    DE.nayttele(o, h, e, (.3, .9), kangas=False)
    ja = lambda t: [(-.20, float(S_(t, k7[0] - .05, k7[0] + .12) * (1 - S_(t, k9[0] - .10, k9[0] + .05)))), (-.03, float(S_(t, k7[2] - .05, k7[2] + .12) * (1 - S_(t, k9[2] - .10, k9[2] + .05))))]
    Valojuova(o, lambda t: 1.0, ja)
    valaise(o, h, 9, 14)
    a, b, f = KYNNYS
    o.kamera(lambda t, i: (a, b, f), 4.0, lambda t, i: np.array([.1, 0, LAT + .04]), keinu=.12)


def p09c(o):
    """Kolmas kaari, kirkkain: ikkuna sisältä päin. Kuppi höyryää, lasin takana hänen kasvonsa kullassa ja kämmen lasilla. Kahdennentoista kutsun kolmella lyönnillä kolme lamppua sammuu, ja kasvot jäävät siniseen."""
    ko = Koti(o, metsa=False)
    bpy.data.objects["lasi_iso"].hide_render = True                                       # lampun heijastus lasissa näytti kuviolta hänen rinnassaan
    x0, l, kk, za = TA.IKKUNAT["iso"]
    h = mies(o, 2)
    k12, tp = KUTSUT[11], T("kaari_4")
    maa = type("M", (), dict(uppo=0.0, __call__=lambda s, x, y: 0 * np.asarray(x, float) + .28))()   # kinos ikkunan alla
    # hän tulee ikkunalle ovelta ja palaa sinne: kuvan oikealta puolelta sisään ja samaa tietä ulos
    A = AS.askeleet((x0 - 1.55, -.55), PI / 2, [(x0 - 1.0, -.53), (x0 - .48, -.48), (x0 - .08, -.43, 2.5), (x0 - .03, -.42, PI), (x0 - .03, -.42, PI)], [o.t0 + .15, o.t0 + .70, o.t0 + 1.28, o.t0 + 1.9, o.t0 + 2.5], eka="L")
    A = AS.jatkuu(A, [(x0 - .10, -.45, 4.2), (x0 - .55, -.50, 1.5 * PI), (x0 - 1.10, -.53, 1.5 * PI), (x0 - 1.65, -.55, 1.5 * PI)], [o.t1 - 2.0, o.t1 - 1.42, o.t1 - .86, o.t1 - .30])
    e = AS.Askellus(o, h, maa, A, a=1.6, nop=.25, rauha=.7, kadet=.6)
    w = S_(o.t, T("kaari_huippu") - 2.4, T("kaari_huippu") - .9) * (1 - S_(o.t, tp - .3, tp + .8))
    e.ote("R", "kammen", keho((x0 + .17, .040, za + .50)), (0, 0, 1.0), 0.0, w, kierto=-6, kyynar=(.22, -.80, .56))      # kyynärvarsi nousee lasin vieressä ja koko käsivarsi näkyy
    n = S_(o.t, tp, tp + 1.4)[:, None]
    ka = keho((x0 - .1, 2.4, za + .55)) * (1 - n) + keho((x0 - 4.0, -1.5, 1.2)) * n
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, (.3, .06))
    hu = T("kaari_huippu")
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8, "ilo": .26 * float(S_(t, hu - 2.5, hu) * (1 - S_(t, k12[0], k12[2]))), "suru": .1 + .75 * float(S_(t, k12[0], k12[2] + 1.0))})
    HU.Huuru(o, h, vali=2.6, voima=.8)
    a = DE.seuraa(o, h, (-.4, 1.6, 1.5), (0, 0, 1.5), 0, .7, KULTA, "Huoneesta")
    b = DE.seuraa(o, h, (1.4, -2.0, 2.2), (0, 0, 1.4), 40, 1.0, (.44, .60, 1.0), "Kuutamo")
    c = DE.seuraa(o, h, (-1.0, 2.0, 2.0), (0, 0, 1.5), 15, 1.0, (.36, .52, 1.0), "Sininen")
    AL.vain(o, (a, b, c), h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: setattr(a.data, "energy", 15 * ikkunavalo(t)))
    k = o.sile(h.P["head"], 1.6)
    o.kamera(lambda t, i: (np.array([x0 - .08, 1.55 - .30 * S_(t, o.t0 - 1, hu), za + .60]), np.array([x0 + .02, 0, za + .50]), 40), 4.0, lambda t, i: k[min(i, len(k) - 1)], keinu=.2)


def hakkaa(o, h, e, het_r, het_l=(), nousu=None, veto=.24):
    """Molemmat nyrkit ovella: oikea hetkillä het_r, vasen het_l."""
    hakkaa_nyrkilla(e, "R", .17, 1.56, het_r, np.ones(e.n) if nousu is None else nousu[0], veto)
    if len(het_l):
        hakkaa_nyrkilla(e, "L", -.17, 1.58, het_l, np.ones(e.n) if nousu is None else nousu[1], veto)
    return e


def ryntaa(o, e, het, matka=.10, kulma=.16):
    """Isolla lyönnillä koko vartalo menee mukana: painaa oveen ja palaa."""
    n = sum(S_(o.t, q - .22, q) * (1 - S_(o.t, q + .10, q + .75)) for q in het)
    n = np.clip(n, 0, 1)
    e.L[:, 2] -= matka * n
    nojaa(e, kulma * n)
    return n


def p10(o):
    """Kutsu yksin: kolme hiljaista koputusta ja kaksi sekuntia odotusta. Kuudestoista kutsu ei enää lopu, vaan koputus kasvaa hakkaamiseksi, kun orkesteri tulee päälle. Yksi kuva takaa, hartiat peittävät kädet."""
    k15, k16, lm = KUTSUT[14], KUTSUT[15], T("lapimurto_ylhaalla")
    iso = [lm] + isot(lm + 1.0, o.t1 + .1)
    ta = max(math.exp(0), 1)
    ko = Koti(o, metsa=False, jarvi=False, tarina=lambda t: (.35 if t < lm - .5 else 1.0) * max([math.exp(-(t - q) / .12) for q in [*k15, *k16, *iso] if 0 <= t - q < .9] or [0.0]))
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.63, a=1.2, nop=.6, rauha=.5)
    het_r = [*k15, *k16] + iso
    het_l = [q + .0 for q in iso]
    nl = S_(o.t, k16[2] + .1, lm - .1)
    ryntaa(o, e, iso)
    nojaa(e, .16 * (1 - S_(o.t, k16[0] - .8, k16[0])) * S_(o.t, o.t0 - .5, o.t0 + .5), luut={"neck01": .4, "neck02": .7, "neck03": .9, "head": 1.4})
    koputtaa(e, "R", .13, 1.40, [*k15, *k16], S_(o.t, k15[0] - 1.0, k15[0] - .3))
    hakkaa_nyrkilla(e, "R", .21, 1.56, iso, nl)                                          # koputus kasvaa hakkaamiseksi
    hakkaa_nyrkilla(e, "L", -.18, 1.58, het_l, nl)
    DE.nayttele(o, h, e, .95)
    valaise(o, h, 34, 60)
    o.kamera(lambda t, i: (np.array([1.00, -2.42, LAT + 1.56]) + np.array([-.05, .08, 0]) * S_(t, o.t0, o.t1), np.array([.02, -.10, LAT + 1.36]), 32), 5.0, lambda t, i: h.P["neck03"][min(i, len(h.P["head"]) - 1)], keinu=.25 if o.t0 < lm else .6)


def p11(o):
    """Kirkas nousu: sivulta läheltä, hän lyö koko vartalolla. Sama kuva kuin koputuksessa, mutta lähempänä."""
    iso = isot(o.t0 - .1, o.t1 + .1)
    vali = sorted(set(iso + [q for q in TU.puolet(2) if o.t0 - .2 < q < o.t1 + .2 and all(abs(q - x) > .45 for x in iso)]))
    ko = Koti(o, metsa=False, tarina=lambda t: max([math.exp(-(t - q) / .12) for q in vali if 0 <= t - q < .9] or [0.0]))
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.60, a=2.0, nop=.6, rauha=.4)
    ryntaa(o, e, vali, .10, .15)
    hakkaa(o, h, e, vali[::2], vali[1::2])
    e.katse(keho((0, .3, LAT + 1.5)), 1.0)
    DE.nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .80 + .25 * S_(t, o.t0, o.t1), "huuto": .45 * max([math.exp(-max(t - q, 0) / .22) * (t >= q - .10) for q in vali] or [0.0]), "suru": .20}, raapays=False)
    HU.Huuru(o, h, vali=1.0, voima=1.6)
    valaise(o, h, 9, 40)
    a, b, f = SIVU
    o.kamera(lambda t, i: (a + np.array([-.75, -.04, .02]), b + np.array([0, .05, .06]), f), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.9)


def pihalta(o, het, rev, luisu=None, **k):
    """Laajakuva pihalta: iso musta talo, pieni mies kuistin lampun alla, taivas."""
    ko = Koti(o, rev=rev, luisu=luisu, tarina=lambda t: max([math.exp(-(t - q) / .12) for q in het if 0 <= t - q < .9] or [0.0]), **k)
    h = mies(o, 1)
    e = ovella(o, h, ko.maa, y=-.60, a=1.4, nop=.6, rauha=.4)
    ryntaa(o, e, het, .10, .15)
    hakkaa(o, h, e, het[::2], het[1::2])
    DE.nayttele(o, h, e, .95, kangas=False)
    valaise(o, h, 34, 90, puoli=-1)
    return ko, h, e


def p12(o):
    """Juoksu huipulle ja pauhu: kamera vetäytyy, ja näkyviin tulee iso musta talo, katto täynnä lunta, ja pieni mies kuistin lampun alla. Lautasella revontulet täyttävät koko taivaan, ja kamera nostaa katseensa niihin: maailma vastaa hänelle, mutta hän hakkaa ovea eikä näe. Katkossa lamppu ja taivas sammuvat."""
    la, ka = T("lautanen_4"), T("katko")
    het = sorted(set(isot(o.t0, ka) + [q for q in TU.puolet(2) if o.t0 - .2 < q < ka - .2]))
    ko, h, e = pihalta(o, het, lambda t: (.25 + 2.1 * float(S_(t, la - .25, la + .08))) * float(1 - S_(t, ka, ka + .9)))
    jaljet(o, ko, None, TULOJALJET)
    a, b, f = PIHA
    a0, b0 = np.array([-1.7, -4.4, 1.75]), np.array([.1, 0, LAT + 1.5])
    w = lambda t: float(S_(t, o.t0 - .6, T("huippu_h") + 2.2))
    y = lambda t: float(S_(t, la - .6, la + 5.5))
    o.kamera(lambda t, i: (a0 + (a - a0) * w(t) + (TAIVAS[0] - a) * y(t), b0 + (b - b0) * w(t) + (TAIVAS[1] - b) * y(t), 33 + (f - 33) * w(t) + (TAIVAS[2] - f) * y(t)), None, keinu=.3)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 7.0 * float(S_(t, ka + .15, ka + 1.05))))


# ---------- syke ----------

def istumassa(o, h, ko, x=.20, y=-.24, su=-.10, a=1.0, polvet=(.36, .30)):
    """Hän istuu kuistin lattialla selkä ovenpieltä vasten, polvet koukussa."""
    n = len(o.t)
    e = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * .22)], o.t, suunta=su, paikka=(x, -y), rauha=.9, lukitse=False)
    ete, siv = np.array([math.sin(su), 0, math.cos(su)]), np.array([math.cos(su), 0, -math.sin(su)])
    Y_ = np.array([0, 1.0, 0])
    P = e.P()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    e.L = e.L + np.column_stack([x - lon[:, 0], LAT + .115 - lon[:, 1], -y - lon[:, 2]])
    ax = np.tile(siv, (n, 1))
    for l, q in (("root", -.30), ("spine05", -.24), ("spine04", -.12), ("spine03", .0), ("spine02", .08), ("spine01", .14), ("neck01", .20), ("neck02", .24), ("neck03", .26), ("head", .24)):
        e.G[l] = M.kierto_akselista(ax, np.full(n, q)) @ e.G[l]
    for p in "LR":
        for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
            e.G[f"{l}.{p}"] = M.kierto_akselista(ax, np.full(n, .14)) @ e.G[f"{l}.{p}"]
    nil = h.luut["foot.L"]["paa"][1] + LAT + .012
    for (p, sg), j in zip((("L", 1), ("R", -1)), polvet):
        A = e.P()[f"upperleg01.{p}"]
        koh = A * [1, 0, 1] + ete * (j + .10) + siv * sg * .06 + Y_ * nil
        e.G[f"foot.{p}"] = np.tile(M.Ry(np.array(su + sg * .14)), (n, 1, 1))
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], koh, np.ones(n), np.tile(ete * .55 + Y_ + siv * sg * .16, (n, 1)))
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):                                                 # kyynärvarret polvien ympäri
        kn = P[f"lowerleg01.{p}"] * .60 + P[f"foot.{p}"] * .40                              # hän halaa polviaan: kädet säärten edessä ristissä, eivät ilmassa
        e.kasi(p, kn + ete * (.115 + .022 * (sg < 0)) + Y_ * (.05 * (sg < 0)) - siv * sg * .055, 1.0, kyynar=siv * sg * .9 - Y_ * .35 + ete * .1)
    return e


class Lahipisara:
    """Pisara läheltä kameraa: roikkuu palkin reunassa, irtoaa ja kulkee kuvan keskikorkeuden (z0) ohi tasan näppäyksellä. voima(t) = kirkkaus ja koko; venyy sulkimen ajan mitan."""
    def __init__(self, o, paikka, katto, z0, hetket, voima, r=.0034, loiste=lambda t: 1.0):
        self.loiste = loiste
        self.o, self.p, self.k, self.z0, self.h, self.v, self.r = o, np.asarray(paikka, float), katto, z0, sorted(hetket), voima, r
        m, s, ul = PY.uusi("Lahipisara")
        l = s.n("ShaderNodeLayerWeight", {"Blend": .35}, "Facing")
        # vesi: maisema taittuu pisaran läpi, ja vain reuna kiiltää. Tasainen hohto näytti valkoiselta soikiolta.
        e = s.n("ShaderNodeEmission", {"Color": (.70, .84, 1.0), "Strength": s.m("MULTIPLY", s.m("ADD", .015, s.m("MULTIPLY", s.m("POWER", l, 3.5), 1.5)), s.arvo("teho", 1.0))})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: e, 1: s.n("ShaderNodeBsdfGlass", {"Color": (.90, .95, 1.0), "Roughness": .02, "IOR": 1.33})}).outputs[0], ul.inputs[0])
        self.m, self.ob = m, []
        for j in range(2):                                                             # putoava ja seuraavaksi kasvava
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0)
            q = bpy.context.object
            q.data.materials.append(m)
            for x in q.data.polygons:
                x.use_smooth = True
            q.visible_shadow = q.visible_diffuse = False
            q.cycles.use_motion_blur = False                                          # sulkimen venytys tekisi siitä kynttilän näköisen juovan
            self.ob.append(q)
        self.T = math.sqrt(2 * (katto - z0) / 9.81)
        o.joka(self.paivita)

    def paivita(self, t, i):
        a, b = self.ob
        irti = [h - self.T for h in self.h]
        j = int(np.searchsorted(irti, t)) - 1
        w = float(self.v(t))
        DE._saada(self.m, "teho", .75 * w * float(self.loiste(t)))
        r = self.r * (.55 + .45 * w)
        x = t - irti[j] if j >= 0 else 9.0
        a.hide_render = not 0 <= x < .75
        if not a.hide_render:
            ve = 9.81 * x
            a.location = (self.p[0], self.p[1], self.k - 4.905 * x * x)
            a.scale = (r, r, r * 1.25 + ve / 420.0)                                       # lyhyt venymä: pisara erottuu pisarana eikä viivana
        seur = irti[j + 1] if j + 1 < len(irti) else None
        g = 0.0 if seur is None else float(S_(t, max(seur - .55, irti[j] + .08 if j >= 0 else 0), seur))
        b.hide_render = g < .05
        b.location, b.scale = (self.p[0], self.p[1], self.k - .4 * r * g), (r * (.5 + .5 * g),) * 3


def p13(o):
    """Syke: mustasta erottuu pisara, joka putoaa räystäältä joka näppäyksellä. Terävyys siirtyy taakse: hän istuu kuistin lattialla ovenpieltä vasten."""
    ko = Koti(o, metsa=False, jarvi=False, kuu=.8, tippa=())
    h = mies(o, 2)
    e = istumassa(o, h, ko)
    e.katso(keho((.8, -2.4, LAT + .2)), .6)
    DE.nayttele(o, h, e, .4, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .7})
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    valaise(o, h, 1, 90)
    p = ko.ta.kohdat["rasta"]
    tl = T("syke_linja")
    Lahipisara(o, (1.24, -1.84, 0), 2.80, 1.50, SYKE, lambda t: 1.0, r=.0062, loiste=lambda t: 2.0 ** (4.6 * (1 - float(S_(t, o.t0 - .3, o.t0 + 1.8)))))      # mustasta erottuu ensin vain pisara
    p = np.array([1.24, -1.84, 1.60])
    w = lambda t: float(S_(t, tl - .4, tl + 1.0))
    k = np.array([2.15, -4.0, 1.55])
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 5.0 * (1 - float(S_(t, o.t0 - .3, o.t0 + 1.8)))))
    o.kamera(lambda t, i: (k, np.array([.62, -.6, 1.30]), 33), 1.8, lambda t, i: (p + [0, 0, -.2]) * (1 - w(t)) + np.array([.2, -.3, 1.3]) * w(t), keinu=.15)


def p14(o):
    """Dis ja D vuorotellen: hän istuu selkä ovea vasten ja keinuu hiljaa edestakaisin, sävel eteen, sävel taakse, niin kuin ihminen, joka lohduttaa itseään. Aallolla pää nousee ja katse hakee lukon punaisen pisteen. Juoksulla hän nousee äkkiä, ja juoksu katkeaa: hän seisoo."""
    hu, aa, le = T("syke_huokaus"), T("syke_aalto"), T("syke_leimahdus")
    ko = Koti(o, metsa=False, jarvi=False, kuu=1.15, tippa=())
    h = mies(o, 2)
    ny = S_(o.t, le - .05, le + 1.30)
    e = istumassa(o, h, ko, x=.06, y=-.30, su=-.12)
    dis = [hu - 1.8, hu, hu + 1.5, hu + 3.0]                                               # dis eteen, d taakse
    ke = sum((1 if k % 2 == 0 else -1) * S_(o.t, q - .15, q + 1.1) for k, q in enumerate(dis)) + S_(o.t, aa + 1.6, aa + 2.9) - S_(o.t, aa + 3.1, aa + 4.6)
    nojaa(e, .06 * (1 - ny) + .25 * M.gauss(ke, 6) * (1 - ny), su=-.12)
    ylo = S_(o.t, aa - .1, aa + .9) * (1 - S_(o.t, aa + 1.6, aa + 2.6))                    # aallolla hän vilkaisee lukkoa
    ka = keho((.10, -2.6, LAT + .15)) * (1 - ylo)[:, None] + keho((.55, -.35, LAT + 1.30)) * ylo[:, None]
    e.katso(ka, .55)
    s = ME.seisoo(o, h, ko.maa, -.12, (.06, -.50), a=1.4, nop=.3, rauha=.7, syv=0.0)
    s.katso(keho((-.6, -6.0, .8)), .6)
    for l in e.G:                                                                      # istumasta seisomaan
        U, _, V = np.linalg.svd(e.G[l] * (1 - ny)[:, None, None] + s.G[l] * ny[:, None, None])
        e.G[l] = U @ V
    e.L = e.L * (1 - ny)[:, None] + s.L * ny[:, None]
    e.katse(ka, 1.0 - ny)
    nojaa(e, .34 * np.sin(np.pi * ny), su=-.12)                                            # paino käy jalkojen päällä ennen kuin polvet ojentuvat
    DE.nayttele(o, h, e, (.45, .45), kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .6 + .3 * S_(t, le + 1.0, o.t1), "hellyys": .3})
    HU.Huuru(o, h, vali=2.6, voima=1.2)
    valaise(o, h, 1, 44)
    si = DE.seuraa(o, h, (-.25, -2.3, .42), (0, .1, 1.05), 11, .9, (.60, .73, 1.0), "Hangen heijaste")      # lumen heijastama valo alhaalta: silmät näkyvät kulmien alta
    AL.vain(o, (si,), h.osat)
    t_ = N.valo(o.s, (-1.6, -2.6, LAT + 2.0), (TA.PIELI_X, 0, LAT + 1.1), 70, .8, (.52, .68, 1.0), "Kuu pieleen")
    t_.visible_glossy = False
    Lahipisara(o, (-.42, -1.05, 0), 2.80, LAT + .95, SYKE, lambda t: .7, r=.0046)       # sama syke jatkuu etualalla
    c = np.array([.16, -.10, LAT + .82])
    yl = lambda t: np.array([0, 0, .72 * float(S_(t, le, le + 1.35))])                    # kamera nousee hänen mukanaan
    o.kamera(lambda t, i: (c + np.array([-.10, -2.35, .10]) + yl(t), c + yl(t), 38), 3.5, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.15)


ULOS = -.80                                                                            # suunta, johon hän lähtee portailta


def _pihalle(alku=(.12, -.80)):
    """Hiljainen lähtö ovelta: jokainen näppäys on yksi askel, raput yksi kerrallaan. Hän pysähtyy, kun viimeinen sävel sammuu. Yksinäisillä näppäyksillä hän kääntyy taloa kohti ja palaa portaiden juurelle. Viimeisen näppäyksen jälkeen on hiljaista, ja hän syöksyy ovelle: kooda alkaa siitä iskusta."""
    ts, k = T("syke_yksin"), T("kooda")
    b = [q for q in SYKE if T("syke_ohenee") + .3 < q < T("syke_viimeinen_aani") + .4]
    al, suora = np.array([.0, -2.46]), np.array([math.sin(ULOS), -math.cos(ULOS)])      # sulalta polulta hangelle: jäljet näkyvät
    ulos = [(.10, -1.20), *[(.06, y) for y in ASKELMA[::-1]], tuple(al)]
    ulos += [tuple(al + suora * .52 * (j + 1)) for j in range(len(b) - len(ulos) - 1)]
    A = AS.askeleet(alku, 0.0, [*ulos, ulos[-1]], b, leveys=.11)
    c, y = [q for q in SYKE if q > ts + .1][:7], np.array(ulos[-1])
    kot = np.array([.02, -2.78])
    su = math.atan2(kot[0] - y[0], -(kot[1] - y[1]))
    A = AS.jatkuu(A, [(*y, ULOS + (su - ULOS) * (j + 1) / 4) for j in range(4)] + [(*(y + (kot - y) * .5), su), (*kot, PI), (*kot, PI)], c, leveys=.12)
    return AS.jatkuu(A, [(.06, ASKELMA[1], PI), (.05, -1.18, PI), (.02, -.62, PI)], [k - .76, k - .46, k - .17], leveys=.13)


def p14b(o):
    """Osan hiljaisin kohta, yksi leikkaamaton kuva kuistilta pihalle: oven reuna oikealla, pisara edessä. Hän lähtee oven edestä aivan kameran vierestä ja laskeutuu raput, askel näppäystä kohti; jäljet jäävät lumeen. Hän pysähtyy, kun viimeinen sävel sammuu, ja järven ylle nousee revontuli. Hän kääntyy, palaa portaiden juurelle ja katsoo ovea. Viimeisen näppäyksen jälkeen on hiljaista, ja siinä hän syöksyy ovelle."""
    ts, k = T("syke_yksin"), T("kooda")
    ko = Koti(o, kuu=.62, valotus=1.15, tipan_valo=2.5, rev=lambda t: 1.7 * float(S_(t, ts - 5, ts + 2)), kajo=.8)
    h = mies(o, 1)
    e = AS.Askellus(o, h, lumi(o, ko), _pihalle(), kumara=.15, a=1.0, nop=.12, rauha=.95, kadet=.8, siemen=5)
    pal, sy = S_(o.t, ts + 1.2, ts + 3.4), S_(o.t, k - 1.05, k - .45)
    nojaa(e, .20 * sy)
    kohta = (e.P()["head"] + kehoon_suunta(e.suunta, 4.0, -.8)) * (1 - pal)[:, None] + keho((.02, .1, LAT + 1.45)) * pal[:, None]
    e.katso(kohta, .5 + .2 * pal)
    ov = (e.P()["upperarm01.L"][:, 2] + e.P()["upperarm01.R"][:, 2]) / 2 + TA.OVI_Y            # hartioiden matka ovelle: nyrkit ovat rinnan edessä, kunnes ovi on käden ulottuvilla
    ir = np.maximum(.30 * (1 - S_(o.t, k - .16, k - .01)), ov - .40)
    for p, x, z in (("R", .20, 1.58), ("L", -.26, 1.60)):                                # nyrkit nousevat juoksussa: isku on koodan ensimmäinen ääni
        e.ote(p, "syrja", keho((x, TA.OVI_Y, LAT + z)), etaisyys=ir, w=S_(o.t, k - .48, k - .18))
    DE.nayttele(o, h, e, lambda t: .45 + .50 * float(S_(t, ts + 6, k - .8)), kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .8 * float(1 - S_(t, k - 2.4, k - .7)), "viha": .95 * float(S_(t, k - 2.6, k - .6)), "huuto": .5 * float(S_(t, k - .45, k - .1))}, raapays=False)
    jaljet(o, ko, e, TULOJALJET)
    HU.Huuru(o, h, vali=2.6, voima=1.5)
    b = DE.seuraa(o, h, (-3.0, -3.0, 2.8), (0, 0, 1.2), 220, 1.4, (.52, .68, 1.0), "Kuutamo")
    c = DE.seuraa(o, h, (1.6, 2.2, 1.5), (0, 0, 1.4), 26, 1.2, (.55, .72, .95), "Lumen heijaste")
    o.joka(lambda t, i: setattr(c.data, "energy", 26 + 60 * float(S_(t, k - .9, k - .3))))      # katoksen alla hän ei muutu mustaksi siluetiksi ennen koodaa
    AL.vain(o, (b, c), h.osat)
    DE._ei_heijastu(o)
    a, g, f = KUISTILTA
    Lahipisara(o, (.84, -.98, 0), 2.86, LAT + 1.36, SYKE, lambda t: 1.0 - .55 * float(S_(t, ts + 2, SYKE[-1] - 1.0)))      # hiljenee näppäysten mukana
    o.kamera(lambda t, i: (a, g, f), None, keinu=.10)


# ---------- finaali ----------

OVEN_X = .10                                                                           # yhden halkeaman linja ovessa


def iskut_oveen(raja=None):
    """Koodan iskut yhteen halkeamaan: ensimmäiset keskelle, sitten ylös, viimeiset ovenpieltä kohti. Ajat äänestä."""
    a = isot(T("kooda") - .1, T("kooda_huokaukset") - 1.2)
    k = [(OVEN_X, 1.22, .22), (OVEN_X, 1.26, .14), (OVEN_X + .005, 1.20, .20), (OVEN_X, 1.28, .14), (OVEN_X + .01, 1.24, .14)]
    v = [(OVEN_X + .01, 1.10, .42), (OVEN_X + .012, 1.42, .52), (OVEN_X + .015, .95, .50), (OVEN_X + .02, 1.60, .55), (OVEN_X + .05, 1.66, .34), (OVEN_X + .09, 1.50, .40)]
    p = (k[: sum(q < T("kooda_lasku") - .1 for q in a)] + v)[: len(a)]
    return [(q, (x, z), w) for q, (x, z, w) in zip(a, p) if raja is None or q < raja]


def railon_valo(t):
    """Eteisen valo raossa: joku sytyttää lampun askelten alkaessa; tauossa hän astuu eteen, ja säde katkeaa."""
    te = T("kooda_huokaukset") - .9
    return .42 * float(S_(t, T("kooda_lasku"), T("kooda_lasku") + .3)) * (1 - .97 * float(S_(t, te, te + .07) * (1 - S_(t, te + 1.5, te + 2.4))))


def k01(o):
    """KOODA. Täsmälleen sama rajaus kuin edellä, mutta hän täyttää kuvan: hartia ja nyrkki osuvat oveen, ja katoksen lumi putoaa hänen takanaan valkoisena seinänä."""
    t = T("kooda") - .02
    ko = Koti(o, kuu=.62, valotus=1.15, rev=lambda t: 1.7, kajo=.8, iskut=iskut_oveen(), railon_valo=railon_valo, luisu=isot(t + 2, t + 3.5)[0])
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.66, x=.02, a=2.4, nop=.4, rauha=.3)
    n = S_(o.t, o.t0 - .5, o.t0 - .2) * (1 - S_(o.t, t + .5, t + 1.5)) + S_(o.t, o.t1 - .35, o.t1)
    n = .45 + .55 * n                                                                    # iskun jälkeen hän jää nyrkkiensä varaan, ei kimpoa irti
    e.L[:, 2] -= .12 * n
    nojaa(e, .06 + .24 * n)
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .7, "neck02": .5, "neck03": .3}, M.Ry(.42 * n))
    hakkaa_nyrkilla(e, "R", .20, 1.58, [o.t0, o.t1], np.ones(e.n), .26)
    hakkaa_nyrkilla(e, "L", -.26, 1.60, [o.t0 + .02, o.t1 + .3], np.ones(e.n), .24)
    e.katse(keho((0, .4, LAT + 1.5)), 1.0)
    DE.nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0, "huuto": .8 * float(1 - S_(q, t + .7, t + 1.6)), "suru": .5}, raapays=False)
    a_ = DE.seuraa(o, h, (.9, -1.6, 2.0), (0, 0, 1.4), 44, .8, (.52, .68, 1.0), "Kuutamo")
    b_ = DE.seuraa(o, h, (-2.0, -2.0, 2.4), (0, 0, 1.4), 90, 1.0, (.50, .66, 1.0), "Kuun reuna")
    AL.vain(o, (a_, b_), h.osat)
    DE._ei_heijastu(o)
    # katoksen lumi putoaa seinänä
    r = np.random.default_rng(3)
    m = 900
    x = r.uniform(-1.6, 1.6, m)
    ME.PILVEN_VALO = .16
    P = np.column_stack([t - .12 + r.uniform(.0, .25, m), x, -TA.KAT_Y - r.uniform(.0, .35, m), 2.85 + r.uniform(0, .25, m), r.normal(0, .5, m), r.normal(-.7, .5, m), r.normal(-1.0, .6, m), r.uniform(.16, .50, m), r.uniform(1.0, 2.2, m)])
    ME.Pilvet(o, P, tiheys=2.6, vokseli=.10, tuuli=(0, -.2), pyorre=.5, vajoaa=1.6)
    Rapina(o, [(t - .02, 1.6)] + [(q, .8 * w) for q, w in TU.isot(t + .3, o.t1, .4)], n=1900)
    f = lambda q: .035 * math.exp(-max(q - t, 0) * 3.2) * math.sin((q - t) * 46)
    a, g, fl = KUISTILTA
    o.kamera(lambda q, i: (a + [0, 0, f(q)], g + [0, 0, .06 + f(q)], fl), None, keinu=.3)


def k02(o):
    """Koko osan huippu: sama iso taivas kuin pauhun lopussa. Nyt koko katon lumi irtoaa ja vyöryy maahan huippuiskulla, ja revontulet leimahtavat zeniittiin asti."""
    het = [o.t0 + .02] + isot(o.t0 + .3, o.t1 + .1)
    hu = isot(o.t0 + .5, o.t0 + 1.6)[0]
    ko, h, e = pihalta(o, het, pilvi=.13, rev=lambda t: 1.2 + 2.2 * float(S_(t, hu - .10, hu + .02)) * (.55 + .45 * math.exp(-max(t - hu, 0) / 1.4)), luisu=o.t0 + .02, kuu=.85, iskut=iskut_oveen(), railon_valo=railon_valo)
    jaljet(o, ko, None, TULOJALJET, askelten_jaljet(_pihalle()))
    f = lambda t: .06 * math.exp(-max(t - hu, 0) * 2.6) * math.sin((t - hu) * 40) * (t >= hu)
    a, b, fl = TAIVAS
    o.kamera(lambda t, i: (a + [0, 0, f(t)], b + [0, 0, f(t)], fl), None, keinu=.25)


def k03(o):
    """Neljä raskasta askelta alas ja kaksi nopeaa: hänen olkansa yli oveen. Yksi halkeama pitenee joka iskulla, samaa muotoa kuin ensimmäinen railo. Raosta ohut valonsäde. Tauossa säde katkeaa: joku astui eteen. Hän jähmettyy."""
    I = iskut_oveen()
    het = [q for q, _, _ in I if q >= o.t0 - .1]
    te = T("kooda_huokaukset") - .9
    ko = Koti(o, metsa=False, jarvi=False, iskut=I, railon_valo=railon_valo, kuu=.55)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.62, x=-.10, a=1.6, nop=.5, rauha=.4)
    ryntaa(o, e, het, .12, .18)
    w = np.ones(e.n)
    hakkaa_nyrkilla(e, "R", .11, 1.56, het, w, .28)
    hakkaa_nyrkilla(e, "L", -.36, 1.58, het, w, .28)
    DE.nayttele(o, h, e, .95)
    HU.Huuru(o, h, vali=1.3, voima=.35)
    a = DE.seuraa(o, h, (2.0, -2.6, 2.4), (0, 0, 1.4), 70, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    t_ = N.valo(o.s, (2.4, -3.4, 3.0), (0, 0, LAT + 1.4), 26, 1.0, (.50, .66, 1.0), "Kuu oveen")
    t_.visible_glossy = False
    DE._ei_heijastu(o)
    PY.yoilma(o, keski=(0, -1.2, 1.9), koko=(2.4, 2.2, 2.4), tiheys=.016)                 # lumipöly, jossa säde piirtyy
    f = lambda q: sum(.012 * math.exp(-max(q - t, 0) * 5) * math.sin((q - t) * 48) * (q >= t) for t in het)
    o.kamera(lambda t, i: (np.array([.62, -1.95, LAT + 1.72 + f(t)]), np.array([.10, 0, LAT + 1.30 + f(t)]), 34), 4.0, lambda t, i: np.array([.1, 0, LAT + 1.3]), keinu=.5)


HUOKAUKSET = alukkeet("kooda_huokaukset")


def k04(o):
    """Huokaukset: hän nojaa oveen kämmenillä ja otsalla, ohut valojuova posken yli. Jokaisella huokauksella hartiat putoavat ja huuru osuu puuhun."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=railon_valo, kuu=.5, rev=lambda t: 1.5, kajo=.5)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.575, x=-.06, a=2.6, nop=.2, rauha=.7)
    hu = sum(S_(o.t, q - .22, q + .20) * (1 - S_(o.t, q + .40, q + .95)) * (.6 + .07 * j) for j, q in enumerate(HUOKAUKSET))
    nojaa(e, .26 + .045 * hu)
    e.L[:, 1] -= .018 * hu
    e.ote("R", "kammen", keho((.21, TA.OVI_Y, LAT + 1.50)), kierto=4, nojaa=True)              # koko kämmen ovessa, paino sen varassa; toinen käsi roikkuu
    DE.nayttele(o, h, e, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .85, "silmat": 1.0} if "silmat" in getattr(H, "ILMEET", {}) else {"suru": .9})
    HU.Huuru(o, h, vali=1.17, voima=1.8)
    va = DE.seuraa(o, h, (.10, .62, 1.52), (0, 0, 1.50), 0, .10, KULTA, "Raosta")
    a = DE.seuraa(o, h, (1.8, -1.8, 2.2), (0, 0, 1.4), 50, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (va, a), h.osat)
    o.joka(lambda t, i: setattr(va.data, "energy", 5 * railon_valo(t)))
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (np.array([1.55, -.40, LAT + 1.44]), k[min(i, len(k) - 1)] + np.array([0, .05, -.04]), 40), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


def murtuma():
    """Neljäs isku toisella julistuksella: ovenpieli katkeaa."""
    return [q for q in isot(T("kooda_2") - .3, T("kooda_basso_laskee") - .4)]


def k05(o):
    """Toinen julistus: vain ovenpieli. Iskut tulevat kuvan ulkopuolelta. Nimi tärähtää, ja viimeisellä iskulla pala katkeaa ja putoaa pois. Jäljelle jää raaka puu."""
    het = murtuma()
    tm = max(isot(T("kooda_2") + 1, T("kooda_basso_laskee") - .4), key=lambda q: dict(ISOT)[q])      # vahvin isku irrottaa laudan
    het = [q for q in het if q <= tm]
    vanha = TA.PALA_ALKU
    TA.PALA_ALKU = dict(v=(.10, -.55, .35), w=(-1.6, .5, .9))                             # tässä kuvassa lauta kaatuu irti ja putoaa kuvasta; lentorata pihalle on seuraavassa
    ko = Koti(o, metsa=False, jarvi=False, iskut=iskut_oveen() + [(q, (.24 + .03 * j, 1.30 + .08 * j), .22) for j, q in enumerate(het)], railon_valo=railon_valo, murtuu=tm, kuu=.6)
    TA.PALA_ALKU = vanha
    esi = [q for q in het if q < tm - .05]                                              # ennen katkeamista lauta hypähtää irti naulasta joka iskulla

    def hypy(t, i):                                                                    # delta-arvot: laudan oma rata on avainruutuina
        q, e_ = ko.ta.pala, t < tm
        a = sum(float(S_(t, h_, h_ + .03)) for h_ in esi) * e_
        v = sum(math.exp(-(t - h_) / .10) * math.cos((t - h_) * 55) for h_ in esi if t >= h_) * e_
        q.delta_location = (.004 * a + .004 * v, -.007 * a - .010 * abs(v), .003 * v)
        q.delta_rotation_euler = (.012 * a, .030 * a + .020 * v, 0)
    o.joka(hypy)
    pi = ko.ta.kohdat["pieli"]
    t_ = N.valo(o.s, (1.7, -1.9, LAT + 2.0), tuple(pi), 34, .5, (.62, .74, 1.0), "Kuu pieleen")
    t_.visible_glossy = False
    DE._ei_heijastu(o)
    f = lambda q: sum(.007 * math.exp(-max(q - t, 0) * 6) * math.sin((q - t) * 52) * (q >= t) for t in het)
    o.kamera(lambda t, i: (PIELI[0] + [0, 0, f(t)], PIELI[1] + [0, 0, f(t)], PIELI[2]), 4.0, lambda t, i: pi, keinu=.3)


def k05b(o):
    """Lauta on poissa, ja lyönnit loppuvat kesken. Hänen kasvonsa ovenpielen kohdalta: viha putoaa niiltä pois, kun hän näkee, mitä hän rikkoi. Siinä luki hänen nimensä."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=railon_valo, murtuu="poissa", kuu=.55, valotus=.25)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.62, x=-.12, a=2.4, nop=.2, rauha=.6)
    nojaa(e, .10 * (1 - S_(o.t, o.t0, o.t0 + .9)))
    ka = keho((TA.PIELI_X, -.02, LAT + 1.00))
    e.katso(ka, .62)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .5, kangas=False)
    x = lambda t: float(S_(t, o.t0 + .05, o.t0 + .75))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .85 * (1 - x(t)), "kauhu": .55 * x(t), "suru": .30 + .35 * x(t)}, raapays=False)
    HU.Huuru(o, h, vali=1.2, voima=1.0)
    a = DE.seuraa(o, h, (1.5, -.9, 2.1), (0, 0, 1.55), 20, .6, (.56, .70, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (.25, .55, 1.35), (0, 0, 1.52), .45, .12, KULTA, "Raosta")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (np.array([.74, -.115, LAT + 1.34]), k[min(i, len(k) - 1)] + np.array([.03, .05, .03]), 44), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.08, .03, .03]), keinu=.35)


def pala_lumeen(ko, nosta=0.0):
    """Katkennut ovenpielen pala lumessa, nimi ylöspäin."""
    from mathutils import Matrix
    q, p, R = ko.ta.irtopala(), ko.ta.pala_paikka(), ko.ta.pala_kierto()
    q.parent = None
    # pinta sen alta oikeasta verkosta: lauta makaa lumessa eikä leiju sen yllä
    import bpy
    q.hide_render = q.hide_viewport = True
    ko.ta.pala.hide_viewport = True
    bpy.context.view_layer.update()
    dg, osu = bpy.context.evaluated_depsgraph_get(), []
    pit = R[:, 2] * [1, 1, 0]
    pit = pit / np.linalg.norm(pit)                                                        # laudan pituus pihan suunnassa
    lev = np.array([pit[1], -pit[0], 0])
    for u, w in ((0, 0), (-.06, -.21), (.06, -.21), (-.06, .21), (.06, .21), (0, .12), (0, -.12)):
        c = p + lev * u + pit * w
        ok, osuma, *_ = bpy.context.scene.ray_cast(dg, tuple(c + [0, 0, .60]), (0, 0, -1))
        if ok:
            osu.append(tuple(osuma))
            M.VIESTIT.append(f"OTE lauta: osuma {_[2].name if len(_) > 2 and _[2] else ''} z {osuma[2]:.3f}")
    if len(osu) > 3:                                                                       # lauta pinnan suuntaisesti lumen päällä, nimi ylöspäin
        O_ = np.array(osu)
        a_, *_ = np.linalg.lstsq(np.column_stack([O_[:, :2] - p[:2], np.ones(len(O_))]), O_[:, 2], rcond=None)
        yl = np.array([-a_[0], -a_[1], 1.0])
        yl /= np.linalg.norm(yl)
        z_ = pit - yl * (pit @ yl)
        z_ /= np.linalg.norm(z_)
        R = np.column_stack([np.cross(-yl, z_), -yl, z_])
        nouse = float((O_[:, 2] - (O_[:, :2] - p[:2]) @ a_[:2] - a_[2]).max())                # ylin nyppylä kantaa lautaa
        p = np.array([p[0], p[1], float(a_[2])]) + yl * (.013 + .5 * nouse + nosta)
    ko.ta.pala.hide_viewport = False
    q.matrix_world = Matrix([[*map(float, R[i]), float(p[i])] for i in range(3)] + [[0, 0, 0, 1]])
    q.hide_render = q.hide_viewport = False
    return q


F_ = T("F_duuri")


def avautuu(t):
    """Ovi aukeaa sisäpuolelta: salpa irtoaa juuri ennen F-duuria, ja raosta leimahtava valo osuu sointuun."""
    return .20 * float(S_(t, F_ - .50, F_ - .02)) + .80 * float(S_(t, F_ - .10, F_ + 1.5))


def lukko_loppu(t):
    return ((.05, 1.0, .25), 1.6) if F_ - 1.05 < t < F_ + 6 else ((1.0, .05, .03), 1.0)


def _portailta():
    """Basso kävelee alas, ja hän sen mukana: kääntyy pois ovelta kolmella askeleella, tulee raput yksi kerrallaan ja pysähtyy lumelle laudan viereen."""
    b = isot(T("kooda_basso_laskee") - .1, F_ - .2)
    v = lambda i: (b[i] + b[i + 1]) / 2
    het = [b[1], v(1), b[2], v(2), b[3], v(3), b[4], b[5], b[5] + .62]
    ase = [(.10, -.86, 2.15), (.13, -1.00, 1.05), (.15, -1.20, .10), *[(.17, y, .02) for y in ASKELMA[::-1]], (.19, -2.50, 0.0), (.20, -2.82, 0.0), (.20, -2.82, 0.0)]
    return AS.askeleet((.06, -.72), PI, ase, het, eka="R", leveys=.115)


def k06(o):
    """Basso kävelee kohti kotisäveltä: pala putoaa lumeen kameran eteen, KULLERVO ylöspäin. Hän kääntyy selin oveen ja tulee raput alas basson askelin. F-duurissa, ilman iskua, ovi aukeaa hänen selkänsä takana, kulta osuu nimeen, ja hänen oma varjonsa lankeaa lumelle."""
    b = isot(o.t0 - .1, F_ - .2)
    d0, P0_, _q = TA.palan_lento(**TA.PALA_ALKU)
    lev = int(np.flatnonzero(np.linalg.norm(P0_ - P0_[-1], axis=1) > .03).max()) + 1       # laudan lento on ohi tässä askeleessa
    tm = b[0] - d0 * lev                                                                  # ja se osuu lumeen otoksen ensimmäisellä iskulla
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=railon_valo, murtuu=tm, lumipeite=True, auki=avautuu, oven_valo=lambda t: .40 * float(S_(t, F_ - .30, F_ + .10)), lukko=lukko_loppu, kuu=.60, valotus=1.05)
    h = mies(o, 1)
    e = AS.Askellus(o, h, lumi(o, ko), _portailta(), kumara=.15, a=1.6, kadet=.9)
    pp = ko.ta.pala_paikka()
    alas = S_(o.t, b[2], b[3]) * (1 - S_(o.t, F_ + .15, F_ + 1.0))                       # hän katsoo nimeään, kunnes valo nostaa katseen
    e.katso(keho(pp) * alas[:, None] + (e.P()["head"] + kehoon_suunta(e.suunta, 4.0, -.35)) * (1 - alas)[:, None], .75 * np.maximum(alas, S_(o.t, F_ + .1, F_ + .8)))
    DE.nayttele(o, h, e, .45, kangas=False)
    huokaus(o, h, b[2] + .4, voima=.9)                                                   # yksi henkäys rappusilla; oven valossa huuru peittäisi kasvot
    a = DE.seuraa(o, h, (2.4, 3.0, 2.6), (0, 0, 1.2), 50, 1.2, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    mitta = pala_lumeen(ko)                                                                # lento päättyi hangen yläpuolelle: viimeiset sentit lumen pintaan asti
    jaljet(o, ko, e)
    tl = b[0] + .03
    o.joka(lambda t, i: (setattr(mitta, "hide_render", t < tl - .03), setattr(ko.ta.pala, "hide_render", t >= tl - .03)))      # osuessaan lauta asettuu lumen pinnan mukaan
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 16, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    o.joka(lambda t, i: setattr(t_.data, "energy", 34 - 18 * z(t)))                        # nimi luetaan ensin, sitten kuva hämärtyy yöksi
    DE._ei_heijastu(o)
    varjovalo(o, lambda t: 6500 * float(S_(t, F_ - .22, F_ + .06)), hahmot=[*h.osat, mitta])
    k, g, fl = LUMESTA
    k0, g0 = pp + np.array([-.02, -.30, .50]), pp + np.array([-.03, .19, .02])               # ensin nimi läheltä, sitten kamera perääntyy ja ovi tulee näkyviin
    z = lambda t: float(S_(t, b[1] - .3, b[3] + .6))
    o.kamera(lambda t, i: (k0 + (k - k0) * z(t), g0 + (g - g0) * z(t), 36 + (fl - 36) * z(t)), 5.0, lambda t, i: pp if t < F_ - 1.5 else (pp * (1 - S_(t, F_ - 1.5, F_ - .3)) + np.array([.2, -2.8, 1.4]) * S_(t, F_ - 1.5, F_ - .3)), keinu=.2)


ULKONA = {"piha", "ymparys", "ymparys_kauka", "kuisti", "kuistin_valkoiset", "riekale", "karmi", "pala", "irtopala", "ovenpieli", "pielen_pala", "saleet"}


def varjovalo(o, teho, paikka=(0.0, 7.8, 4.45), hahmot=(), valaistavat=(), vain=None):
    """Eteisen kaukainen lamppu: oviaukon muotoinen valokaista ja terävät pitkät varjot pihalle. Vain oviaukko ja annetut hahmot varjostavat sitä. vain = osuu vain näihin kappaleisiin: lumi kestää kirkkaan valon, iho ei, joten hänellä on samassa paikassa oma himmeämpi lamppunsa."""
    v = N.valo(o.s, paikka, (0, -6, 0), 1, .10, KULTA, "Varjovalo")
    v.data.type = "POINT"
    v.data.shadow_soft_size = .055
    v.visible_camera = v.visible_glossy = False
    a, b, c, d = -TA.OVI_L / 2, TA.OVI_L / 2, LAT, LAT + TA.OVI_K
    ma = PY.Q.verkko("aukon maski", [(x, .05, z) for x, z in ((-9, -3), (9, -3), (9, 9), (-9, 9), (a, c), (b, c), (b, d), (a, d))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], N.aine("Maski", (0, 0, 0), 1))
    for q in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(ma, q, False)
    k, r = bpy.data.collections.new("Varjostajat"), bpy.data.collections.new("Valokaista")
    for q in [ma, *hahmot]:
        k.objects.link(q)
    for q in o.s.objects:                                                              # valo osuu vain ulos: pihaan, kuistiin ja häneen, ei huoneisiin
        if (q in vain) if vain is not None else (q.type == "MESH" and q.name.split(".")[0] in ULKONA or q in hahmot or q in valaistavat):
            r.objects.link(q)
    v.light_linking.blocker_collection, v.light_linking.receiver_collection = k, r
    f = teho if callable(teho) else (lambda t: teho)
    o.joka(lambda t, i: (setattr(v.data, "energy", max(float(f(t)), 1e-3)), setattr(v, "hide_render", float(f(t)) < 1)))
    return v


def vain_omat(o, h, omat):
    """Häneen osuvat vain nämä valot: ovensuun ja huoneen muut lamput polttavat kasvot puhki, kun hän tulee lähelle."""
    muut = bpy.data.collections.new("Ei muita valoja")
    for q in h.osat:
        muut.objects.link(q)
    for q in muut.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for q in o.s.objects:
        if q.type == "LIGHT" and q not in omat and q.light_linking.receiver_collection is None:
            q.light_linking.receiver_collection = muut


VETO, _, KARMI = alukkeet("loppuisku")                                                # kolme iskua: käsi osuu oveen, ovi on puolimatkassa, ovi osuu karmiin (kovin)


def paiskautuu(t):
    """Avoin ovi lyödään kiinni: käsi osuu siihen ensimmäisellä iskulla, ja se on karmissa kolmannella, kovimmalla."""
    return 1 - min(1.0, max(0.0, (t - VETO + .02) / (KARMI - VETO + .02)) ** 1.35)


def _takaisin():
    """F-duurin huokaukset: kolme pientä askelta paikallaan kohti valoa, sitten raput ylös askel kerrallaan ovelle asti."""
    a = alukkeet("F_huokaukset")
    d = (a[2] - a[1]) / 3
    het = [a[0] - .10, a[0] + .48, a[0] + .98, a[1], a[1] + d, a[1] + 2 * d, a[2], a[2] + .58, a[2] + 1.10]
    ase = [(.20, -2.80, -1.00), (.19, -2.80, -2.10), (.17, -2.80, -PI), *[(x, y, -PI) for x, y in zip((.13, .09, .06), ASKELMA)], (.03, -1.22, -PI), (.0, -1.02, -PI), (.0, -1.02, -PI)]
    return AS.askeleet((.20, -2.82), 0.0, ase, het, eka="L", leveys=.115), (a[0] + .95, a[2] + .30, a[4])


ISA = (.17, .17)                                                                      # isä seisoo kynnyksellä tässä: häntä ei näytetä, vain hänen varjonsa


def isan_varjo(o, tulo, x=ISA[0]):
    """Toinen ihminen kynnyksellä valon edessä: kamera ei näe häntä, mutta valo näkee. tulo(n) 0..1 = hän astuu valon eteen."""
    h2 = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
    e2 = ME.seisoo(o, h2, type("M", (), dict(uppo=0.0, __call__=lambda s_, a, b: 0 * np.asarray(a, float) + LAT))(), .0, (x, ISA[1]), a=3.4, nop=.2, rauha=.9, syv=0.0)
    e2.L[:, 0] -= .95 * (1 - tulo)
    DE.nayttele(o, h2, e2, .3, kangas=False)
    for q in h2.osat:
        for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(q, a, False)
    return h2


def k07(o):
    """ELOKUVAN YDIN, yksi otos isän silmin: kamera on oviaukossa sen paikalla, jonka varjon me näemme. Kullervo seisoo selin valokaistassa. Varjo lankeaa hänen ylitseen, ja hän kääntyy. Hän tulee raput ylös kohti meitä ja nousee samalla varjosta valoon: epäusko, toivo, melkein hymy. Kolmannella huokauksella katse osuu ovenpieleen, jonka hän rikkoi, ja hymy sammuu. Hän katsoo isäänsä, pelkää omia käsiään ja lyö oven kiinni meidän edestämme. Isää ei näytetä. Revontulet täyttävät taivaan hänen takanaan; hän ei näe niitä."""
    A, (h1, h2, h3) = _takaisin()
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), murtuu="poissa", lumipeite=True, auki=paiskautuu, oven_valo=.10, lukko=lukko_loppu, kuu=.30, valotus=1.0, rev=lambda t: 1.4 + .9 * float(S_(t, h1, h2 + 1)), kajo=.35)      # taivas palaa, mutta piha pysyy samassa yössä kuin edellisessä kuvassa
    o.joka(lambda q, i: [setattr(v, "hide_render", True) for v in (ko.ta.oven_lamppu, ko.ta.oven_haja)])      # valo tulee yhdestä paikasta: kaukaa eteisen perältä
    pala = pala_lumeen(ko)
    h = mies(o, 2)
    e = AS.Askellus(o, h, lumi(o, ko), A, kumara=.05, a=2.2, nop=.15, rauha=.9, kadet=.5)
    pel, isku = S_(o.t, h3 + .75, h3 + 1.35), S_(o.t, VETO - .30, VETO + .05)
    nojaa(e, .05 * S_(o.t, h2, h2 + 1) * (1 - pel) - .07 * pel + .10 * isku)
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .6, "neck02": .4, "neck03": .2}, M.Ry(.30 * isku - .75 * S_(o.t, VETO + .10, KARMI)))
    isa, pieli = keho((ISA[0], .30, LAT + 1.63)), keho((TA.PIELI_X + .02, -.04, LAT + 1.02))
    w0, wp = S_(o.t, h1 - .7, h1 + .1), S_(o.t, h3 - .05, h3 + .32) * (1 - S_(o.t, h3 + .85, h3 + 1.15))
    ka = np.tile(isa, (e.n, 1)) * (1 - wp)[:, None] + np.tile(pieli, (e.n, 1)) * wp[:, None]
    e.katso(ka, .72 * w0 * (1 - .62 * wp))
    e.katse(ka, w0)
    # vasen käsi tarttuu avoimen oven reunaan ja vetää sen kiinni: tapahtuu kuvan reunassa ja oven takana
    kul = -1.80 * np.array([paiskautuu(q) for q in o.t])
    ul = np.column_stack([np.sin(kul), -np.cos(kul)])
    va = np.column_stack([-TA.OVI_L / 2 + .014 + .86 * np.cos(kul) + .062 * ul[:, 0], np.full(e.n, LAT + 1.16), -(TA.OVI_Y - .092 * (kul < -.02) + .86 * np.sin(kul) + .062 * ul[:, 1])])
    e.kasi("L", va, S_(o.t, VETO - .42, VETO - .02) * (1 - S_(o.t, KARMI + .1, KARMI + .5)), kyynar=np.array([-.6, -.6, .3]))
    DE.nayttele(o, h, e, .4)
    toi = lambda t: float(S_(t, h1 + .3, h2) * (1 - S_(t, h3 + .10, h3 + .55)))
    kau = lambda t: float(S_(t, h3 + .30, h3 + .95) * (1 - .5 * S_(t, VETO - .1, VETO + .2)))
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .45 * float(1 - S_(t, h1, h2)) + .28 * kau(t), "toivo": .95 * toi(t), "hellyys": .55 * toi(t), "ilo": .30 * float(S_(t, h2 + .6, h2 + 1.45) * (1 - S_(t, h3, h3 + .4))), "kauhu": .80 * kau(t), "viha": .5 * float(S_(t, VETO - .1, VETO + .15))}, raapays=False)
    huokaus(o, h, h1 - .5, voima=.8)                                                    # yksi henkäys kaukana; läheltä huuru peittäisi suun ja ilmeen
    h2_ = isan_varjo(o, S_(o.t, o.t0 - .25, h1 - .75))
    jaljet(o, ko, e, askelten_jaljet(_portailta()))
    va_ = varjovalo(o, lambda t: 9000 * float(t < KARMI + .02), hahmot=[*h2_.osat, *h.osat, pala])
    for q in h.osat:
        va_.light_linking.receiver_collection.objects.unlink(q)
    ka_ = varjovalo(o, lambda t: (2300 - 700 * float(S_(t, h2 - .9, h2 + .3))) * float(t < KARMI + .02), hahmot=[*h2_.osat, *h.osat], vain=h.osat)
    ka_.data.shadow_soft_size = .30                                                      # isän varjon reuna on hänen kasvoillaan pehmeä
    b = DE.seuraa(o, h, (1.7, -1.9, 2.4), (0, 0, 1.5), 60, .8, (.48, .66, 1.0), "Kuun reuna")
    c = DE.seuraa(o, h, (.5, 2.4, 2.1), (0, 0, 1.45), 9, 1.4, (.62, .74, 1.0), "Taivaan kajo")      # varjossakin hänen kasvonsa erottuvat
    AL.vain(o, (b, c), h.osat)
    vain_omat(o, h, (va_, ka_, b, c))
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], .9)
    al = lambda t: float(S_(t, h1 - .2, h2 + .6))                                         # kamera laskeutuu hänen silmiensä tasalle, kun hän nousee
    o.kamera(lambda t, i: (np.array([-.03, .40, LAT + 1.93 - .36 * al(t)]), k[min(i, len(k) - 1)] + np.array([.0, 0, -.42 + .42 * al(t)]), 27 + 9 * al(t) + 12 * float(S_(t, h2 + .3, h3 + .6))), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.35)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 10.0 * float(t > KARMI)))      # ovi on kiinni: pimeää


def k08(o):
    """Suuri tauko. Ovi on kiinni, ja hän on väärällä puolella. Ohimo ovea vasten, kasvot läheltä. Hän ei hengitä. Vasta tauon keskellä huuru lähtee, ja silmät täyttyvät: hän teki sen itse."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=.0, murtuu="poissa", kuu=.5, valotus=1.05)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.52, x=-.02, a=2.8, nop=.08, rauha=1.0)
    nojaa(e, .24)
    ovea_vasten(e)
    te = o.t0 + 2.1
    e.katse(keho((1.6, -.50, LAT + 1.10)), 1.0)
    DE.nayttele(o, h, e, (.95, .5))
    h.ilmeile(o.ruudut, o.t, lambda t: {"kauhu": .75 * float(1 - S_(t, te - .4, te + 1.2)), "suru": .35 + .65 * float(S_(t, te - .4, te + 1.2)), "kiinni": .55 * float(S_(t, te + 1.1, te + 1.9))}, raapays=False)
    huokaus(o, h, te)
    a = DE.seuraa(o, h, (1.5, -1.0, 2.0), (0, 0, 1.5), 40, .6, (.54, .69, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (.50, .42, 1.42), (0, 0, 1.52), .9, .05, (1.0, .06, .03), "Lukon hehku")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.5)
    o.kamera(lambda t, i: (np.array([.84, -.40, LAT + 1.47]), k[0] + np.array([.04, .01, .02]), 46), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.09, .03, .02]), keinu=.10)


def ovea_vasten(e, kaanto=-.85, vali=.105):
    """Pää kallistuu ja ohimo jää kiinni oveen: keho siirtyy niin, että pään keskikohta on vali metriä ovesta. kaanto = pään kierto poispäin ovesta (rad)."""
    e.kaanna({"neck01": .25, "neck02": .5, "neck03": .75, "head": 1.0}, M.Ry(np.full(e.n, kaanto)))
    ax = np.tile([0, 0, 1.0], (e.n, 1))
    e.kaanna({"neck02": .3, "neck03": .6, "head": 1.0}, M.kierto_akselista(ax, np.full(e.n, .10)))
    p = e.P()["head"]
    y = -(p[:, 2]) + 0                                                                    # maailman y
    e.L[:, 2] -= (TA.OVI_Y - vali) - y
    return e


def huokaus(o, h, t, n=240, voima=1.0):
    """Yksi pitkä uloshengitys: huuru lähtee suusta ja leviää."""
    r1 = np.random.default_rng(8)
    i = int(np.clip((t - o.t0) * N.FPS, 0, o.n - 1))
    p, d = h.P["head"][i], h.Gb["head"][i] @ np.array([0, -1.0, 0])
    s_ = p + d * .125 + np.array([0, 0, -.005])
    P = np.column_stack([t + r1.uniform(0, .9, n), *(s_[k] + r1.normal(0, .012, n) for k in range(3)), *(d[k] * r1.uniform(.25, .6, n) + r1.normal(0, .06, n) for k in range(3)), r1.uniform(.05, .13, n) * voima, r1.uniform(1.2, 2.6, n)])
    ME.PILVEN_VALO = .10
    ME.Pilvet(o, P, tiheys=.8, vokseli=.04, tuuli=(0, -.05), pyorre=.35, vajoaa=-.03)


def ovelle_polvilleen(o, h, ko, polv, t1, roikkuu=False):
    """Pää ovea vasten, kädet voimattomina sivuilla; sitten polvet pettävät hetkestä t1 (polv 0..1) ja hän valuu ovea pitkin lattialle. Sama asento kahdessa kuvassa.
    roikkuu: kädet jäävät sivuille. Takaviistosta reidellä lepäävästä kädestä näkyisi vain kämmenen kanta, kuin käsi olisi poikki."""
    e = ovella(o, h, ko.maa, y=-.56, x=-.02, a=2.9, nop=.05, rauha=1.0)
    n = o.n + 1
    nojaa(e, .24)
    M.polvistu(e, PI, S_(o.t, t1 - .02, t1 + .75), S_(o.t, t1 + .12, t1 + .95), o.t, askel=np.zeros(n), istuu=S_(o.t, t1 + .7, t1 + 1.8))
    nojaa(e, .16 * polv)
    ovea_vasten(e, kaanto=-.55)
    if roikkuu:
        return e.rennot(PI, koukku=16.0)
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):                                                 # polvillaan kädet lepäävät reisillä
        re = P[f"upperleg01.{p}"] * .42 + P[f"lowerleg01.{p}"] * .58
        e.ote(p, "kammen", re + np.array([0, .098, 0]), (0, 1.0, .12), 0.0, S_(polv, .55, 1.0), sormet=(-.15 * sg, 0, -1.0), nojaa=True)
    return e


def k08b(o):
    """Ensimmäinen sointu: sama sivukuva kuin koputuksessa. Mikään ei liiku, kunnes huokauksella polvet pettävät, ja hän valuu ovea pitkin lattialle. Oven alla on yhä valoa."""
    h1 = T("loppuhuokaus_1") - .22                                                        # polvet pettävät hiukan ennen huokausta: putoaminen on täydessä vauhdissa sen paisuessa
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=.0, murtuu="poissa", kuu=.5, valotus=1.05)
    h = mies(o, 2)
    e = ovelle_polvilleen(o, h, ko, S_(o.t, h1 - .05, h1 + 1.1), h1)
    DE.nayttele(o, h, e, .5, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": 1.0, "kiinni": .8}, raapays=False)
    huokaus(o, h, h1 + .1, voima=1.2)
    ku = DE.seuraa(o, h, (1.6, -2.4, 2.4), (0, 0, 1.2), 60, 1.2, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (ku,), h.osat)
    Valojuova(o, lambda t: .75, lambda t: [(-.20, 1.0), (-.03, 1.0)])
    DE._ei_heijastu(o)
    A, B, fl = SIVU
    o.kamera(lambda t, i: (A + [-.25, -.10, -.10 * float(S_(t, h1, h1 + 2))], B + [0, .02, -.42 * float(S_(t, h1, h1 + 1.8))], fl), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.12)


def k09(o):
    """Toinen sointu: sama kynnys. Hän on polvillaan ovea vasten, ja oven toisella puolella, kämmenen päässä hänen polvistaan, seisoo isä: oven alla ohut valojuova ja siinä varjo. Huokauksen kahdella aallolla varjo lähtee, ensin toinen jalka, sitten toinen."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.45)
    h = mies(o, 2)
    e = ovelle_polvilleen(o, h, ko, np.ones(o.n + 1), o.t0 - 9, roikkuu=True)
    DE.nayttele(o, h, e, .22, kangas=False)
    a1, a2 = alukkeet("loppuhuokaus_2")
    ja = lambda t: [(-.20, float(1 - S_(t, a1 - .06, a1 + .14))), (-.03, float(1 - S_(t, a2 - .06, a2 + .14)))]
    Valojuova(o, lambda t: .75, ja)
    a = DE.seuraa(o, h, (-1.6, -1.4, 1.6), (0, 0, .3), 14, .9, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    A, B, f = KYNNYS
    o.kamera(lambda t, i: (A + [-.10, -.10, .04], B + [-.34, -.06, .05], f), 4.0, lambda t, i: np.array([-.02, -.2, LAT + .06]), keinu=.08)


def k10(o):
    """Kolmas sointu: nimi lumessa pimeässä, tyhjä kuisti, jäljet palan ohi pois. Huokauksella oven alta sammuu valo."""
    hk = T("loppuhuokaus_3")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=True, kuu=.42, valotus=1.05)
    pp = ko.ta.pala_paikka()
    pala_lumeen(ko, .016)
    jaljet(o, ko, None, askelten_jaljet(_portailta()), askelten_jaljet(_takaisin()[0]), LAHTOJALJET)
    Valojuova(o, lambda t: .75 * float(1 - S_(t, hk, hk + .08)), lambda t: [(0, 0.0), (0, 0.0)])
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 16, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    o.joka(lambda t, i: setattr(t_.data, "energy", 16 - 13 * float(S_(t, hk, hk + 1.4))))
    DE._ei_heijastu(o)
    k = pp + np.array([.10, -1.52, .60])
    g = pp * np.array([.62, .55, 0]) + np.array([0, 0, .05])
    o.kamera(lambda t, i: (k, g, 33), 8.0, lambda t, i: pp + [0, .4, 0], keinu=.10)


def _avainkasi(o, tark=1):
    """Hän seisoo pihan reunassa selin taloon. Avain on kämmenellä jo kuvan alkaessa; ensimmäisellä näppäyksellä sormet kaartuvat sen ympärille, ja leikkauksen jälkeen toisella näppäyksellä käsi on nyrkissä. Mikään ei ilmesty käteen."""
    n1, n2 = T("loppu_nappays_1"), T("loppu_nappays_2")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.46, valotus=1.05, lumipeite=True)
    h = mies(o, tark)
    e = ME.seisoo(o, h, ko.maa, .10, (-1.1, -12.4), a=2.2 + o.t0 - T("loppukuvio"), nop=.15, rauha=.9, syv=0.0)
    e.kammenelle("R", .10, S_(o.t, T("loppukuvio") - .6, T("loppukuvio") + .5), korkeus=-.235, eteen=.31, sisaan=.13)
    n = S_(o.t, n2 + .1, n2 + 1.2)[:, None]
    ka = (e.P()["wrist.R"] + np.array([.06, 0, .1])) * (1 - n) + np.array([-3.2, 1.7, 17.0]) * n
    e.katso(ka, .62 + .13 * n[:, 0])
    e.katse(ka, 1.0)
    edesta = o.t0 > n1                                                                    # etukuva alkaa nyrkistä
    DE.nayttele(o, h, e, (.35, (lambda t: .93 + .07 * float(S_(t, n2, n2 + .35))) if edesta else (lambda t: .30 + .17 * float(S_(t, n1 - .60, n1 + .04)))))
    av = avain(o, h, siirto=(-.006, -.012, 0), kiinni=lambda t: float(edesta), kulma=(.10, 1.0))
    return ko, h, e, av


def k10b(o):
    """Loppukuvio: hänen olkansa yli alas kämmenelle. Siinä on vanha avain, joka ei sovi enää mihinkään. Näppäyksellä sormet kaartuvat sen ympärille."""
    ko, h, e, av = _avainkasi(o, 2)
    W, F_ = h.P["wrist.R"], h.P["finger3-1.R"]
    va = N.valo(o.s, (0, 0, 2), (0, 0, 1), 10, 1.4, (.86, .90, 1.0), "Kuu avaimessa")       # iso valo: pienestä sormien varjot näyttivät lialta sormenpäissä
    va.visible_glossy = False
    kes = lambda i: (W[min(i, len(W) - 1)] + F_[min(i, len(F_) - 1)]) / 2
    o.joka(lambda t, i: (setattr(va, "location", tuple(kes(i) + [-.45, .05, 1.0])), N.kohti(va, tuple(kes(i)))))
    a = DE.seuraa(o, h, (-2.2, -1.0, 1.8), (0, 0, 1.3), 18, 1.4, (.74, .83, 1.0), "Kuutamo")
    AL.vain(o, (va, a), [*h.osat, *av.children])
    DE._ei_heijastu(o)
    HU.Huuru(o, h, vali=2.6, voima=1.0)
    k = o.sile(h.P["head"], 1.6)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-.30, .10 - .03 * S_(t, o.t0, o.t1), .13]), kes(i) + np.array([.01, -.01, .0]), 46), 2.8, lambda t, i: kes(i), keinu=.2)


def k11(o):
    """Toinen näppäys: edestä pihan reunassa, koti epäterävänä takana. Nyrkki sulkeutuu avaimen ympärille, ja hän nostaa katseensa. Viimeisellä soinnulla ikkunaan hänen takanaan syttyy valo. Hän ei näe sitä."""
    n2, vi = T("loppu_nappays_2"), T("viimeinen")
    ko, h, e, av = _avainkasi(o, 2)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .8 * float(1 - S_(t, n2, n2 + .8)) + .15, "viha": .80 * float(S_(t, n2 - .1, n2 + .7))}, raapays=False)
    HU.Huuru(o, h, vali=2.6, voima=1.5)
    a = DE.seuraa(o, h, (-2.2, -1.0, 1.8), (0, 0, 1.5), 24, .45, (.74, .83, 1.0), "Kuutamo")      # sivulta: edestä hiukset litistyisivät karvahatuksi
    b = DE.seuraa(o, h, (1.7, 1.7, 2.3), (0, 0, 1.55), 170, .6, (.60, .74, 1.0), "Reunavalo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    jaljet(o, ko, None, LAHTOJALJET)
    k = o.sile(h.P["head"], 1.6)
    w = lambda t: float(S_(t, vi - .25, vi + .5))                                         # terävyys pysyy kasvoissa siihen asti, kun ikkunaan syttyy valo
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.0, -1.22, -.05]), k[min(i, len(k) - 1)] + np.array([.27, 1.2, .02]), 35), 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] * (1 - w(t)) + np.array([1.6, 0, 2.0]) * w(t), keinu=.2)
    ko.ta.levita_led(lambda t: 1 + 4.5 * (1 - w(t)))
    lo = vi + 1.15
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 12.0 * float(S_(t, lo, lo + .05))))


LISTA = [("p05", T("silta_huilu"), p05), ("p06", T("laulu"), p06), ("p07", T("laulu_nousu"), p07), ("p07b", T("laulu_kaantyy"), p07b), ("p07c", T("laulu_c") - 1.36, p07c), ("p08", T("pitka_paisutus"), p08), ("p09l", KUTSUT[0][2] + .75, p09l), ("p09a", KUTSUT[1][2] + .75, p09a),
         ("p09b", T("kaari_2"), p09b), ("p09c", T("kaari_3"), p09c), ("p10", T("vaisto"), p10), ("p11", T("nousu_kirkas"), p11), ("p12", T("juoksu_huipulle"), p12), ("p13", T("syke"), p13), ("p14", T("syke_keski"), p14), ("p14b", T("syke_ohenee"), p14b),
         ("k01", T("kooda") - .02, k01), ("k02", T("kooda_kohotahti") - .03, k02), ("k03", T("kooda_lasku") - .04, k03), ("k04", T("kooda_huokaukset"), k04), ("k05", T("kooda_2") - .09, k05), ("k05b", murtuma()[-1], k05b), ("k06", T("kooda_basso_laskee"), k06), ("k07", T("F_huokaukset") + .5, k07),
         ("k08", T("suuri_tauko"), k08), ("k08b", T("sointu_1"), k08b), ("k09", T("sointu_2"), k09), ("k10", T("sointu_3"), k10), ("k10b", T("loppukuvio"), k10b), ("k11", T("loppu_nappays_2") - .04, k11)]
LOPPU = T("viimeinen") + 1.6


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
