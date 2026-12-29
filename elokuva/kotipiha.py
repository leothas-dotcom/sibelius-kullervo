"""Koti: paikka, valot, teot ja jäljet, joita kaikki kotikohtaukset käyttävät (koti.py, kesa.py, kooda.py). Talo talo.py, järvi harju_maa.py. Samat kamerapaikat palaavat: SIVU, KYNNYS, PIHA, TAIVAS.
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
import levytys as LV
import liike as M
import metsa as ME
import nayttamo as N
import pysakki as PY
import talo as TA
import tuisku as Y
import tunturi as TU
from harju import S_, keho, kulje
from otos import ISOT, KUTSUT, SYKE, T, alukkeet, irrotus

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


def kutsut(a, b):
    """Patarummun kutsut, jotka alkavat välillä a-b: [[t1, t2, t3], ...]. Kohtaus valitsee kutsunsa tästä, ei järjestysnumerolla."""
    return [k for k in KUTSUT if a <= k[0] < b]


def kutsu_alkaen(t):
    """Ensimmäinen kutsu hetken t jälkeen."""
    return next((k for k in KUTSUT if k[0] >= t), KUTSUT[-1])


def lyonnit(a, b, vali=.7):
    """Hänen lyöntinsä jyrinän päällä: orkesterin pohjasyke (analysis/nappaykset.py), väli vähintään noin vali sekuntia. [(hetki, voima 0..1)]"""
    pohja = LV.data("iskut").get("pohjasyke", [])
    if pohja:                                                                               # joka lyönti on sykkeessä: harvemmassa jaksossa joka toisella iskulla läpimurrosta laskien, tiheässä jokaisella, paitsi hiljaisimmilla
        vali_ = np.median(np.diff([t for t, _ in pohja]))
        n = max(1, math.ceil(vali / vali_ - .12))
        return [(t, .60 + .40 * w) for k, (t, w) in enumerate(pohja) if a <= t < b and k % n == 0 and (n > 1 or w > .5)]
    q = sorted([(1.0 + w, t) for t, w in ISOT if a <= t < b] + [(x["voima01"], x["t"]) for x in LV.data("tapahtumat")["aksentit"] if a <= x["t"] < b and x["voima01"] > .24], reverse=True)
    ulos = []
    for w, t in q:
        if all(abs(t - u) >= vali for u, _ in ulos):
            ulos.append((t, min(1.0, .45 + .55 * w)))
    return sorted(ulos)


def tarahdys(t, het, vaim=.12):
    """Oven tärinä lyönneistä [(hetki, voima)]."""
    return max([w * math.exp(-(t - q) / vaim) for q, w in het if 0 <= t - q < .9] or [0.0])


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
    """Huoneen valo: palaa, kunnes värin tummuttua kutsun kolme lyöntiä sammuttaa kolme lamppua; viimeisellä soinnulla se syttyy."""
    a = kutsu_alkaen(T("kaari_tummuu"))
    return 1.0 - .36 * float(S_(t, a[0], a[0] + .05)) - .34 * float(S_(t, a[1], a[1] + .05)) - .30 * float(S_(t, a[2], a[2] + .05)) + float(S_(t, T("viimeinen") - .04, T("viimeinen")))


def kuistilamppu(t):
    return float(1 - S_(t, irrotus("katko"), irrotus("katko") + .05))


class Koti:
    """Talo, piha, järvi, metsä ja yö. Kaikki hetket tulevat musiikista; k menee Talo-luokalle. pudotus(P) = hetket, joina kuuset pudottavat lumensa."""
    def __init__(self, o, metsa=True, jarvi=True, rev=None, kajo=2.2, kuu=.40, valotus=1.0, tukka=None, lumipeite=False, usva=1 / 2200.0, linjat=(), pilvi=None, pudotus=None, vyory=.70, kamera=(0, 0), **k):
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
            la = T("lautanen_4")                                                        # pihan kuuset ovat lumessa, kunnes hänen lyöntinsä lautasella varistavat ne; lumi ei palaa puihin
            ME.VYORY = vyory                                                             # kuinka kauan yhden kuusen lumi lähtee latvasta alas
            if pudotus:
                ME.Metsa(o, self.maa, P, pudotus(P), lahella=75.0, kamera=kamera, poly_n=8000, tuuli=(.1, .1), tiheys=2.4)
            else:
                ME.ei_pudotusta(o, self.maa, P, paljaana=t0 >= la)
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
    def __init__(self, o, iskut, x=(-1.45, 1.45), y=-TA.KAT_Y + .02, z=TA.KAT_Z1 + .06, n=1500, koko=.0017, lattia=.10, siemen=6, vauhti=1.55):
        import pinta as PP
        r = np.random.default_rng(siemen)
        P = []
        for t, w in iskut:
            m = int(n * w)
            P.append(np.column_stack([t + r.exponential(.10, m) + r.uniform(0, .10, m), r.uniform(*x, m), y + r.normal(0, .05, m) - r.exponential(.05, m), np.full(m, z) + r.normal(0, .03, m), r.normal(0, .07, m), r.normal(-.05, .07, m), np.clip(vauhti * r.lognormal(0, .30, m), .5 * vauhti, 2.1 * vauhti), koko * r.lognormal(0, .35, m)]))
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


def koputtaa(e, p, x, z, het, w, voima=1.0, odotus=.05):
    """Koputus rystysillä: patarummun kolme lyöntiä yhden iskun aikana. Käsivarsi pysyy paikallaan, ranne avautuu ja napauttaa: etu- ja keskisormen nivelet osuvat oveen tasan hetkillä het.
    voima = kuinka paljon ranne avautuu (ja kyynärvarsi antaa vauhtia). odotus = kuinka kaukana ovesta rystyset epäröivät ennen ensimmäistä lyöntiä."""
    t, het = np.asarray(e.t, float), sorted(het)
    auki = lyonti(t, het, 1.0, .11, .13)
    auki = np.maximum(auki, .55 * S_(t, het[-1] + .14, het[-1] + .55))                    # viimeisen jälkeen käsi irtoaa ovesta ja jää kuuntelemaan
    f0, n0, S = e._kasi_mitat(p, .95)
    c = (S[2, 2] + S[3, 2]) / 2
    cf, cn = float(c @ f0), float(c @ n0) * math.cos(math.radians(32))
    a0, ku = math.radians(40), 34 * min(voima, 1.35) * auki
    a = a0 + np.radians(ku)
    eteen, ylos = lambda q: cf * np.cos(q) + cn * np.sin(q), lambda q: cf * np.sin(q) - cn * np.cos(q)      # rystysten paikka ranteesta, kun käsi on kallellaan q
    d = eteen(a0) - eteen(a) + .024 * voima * auki + odotus * (1 - S_(t, het[0] - .55, het[0] - .14))
    k = np.column_stack([np.full(e.n, x), LAT + z + ylos(a) - ylos(a0), np.full(e.n, -TA.OVI_Y)])
    return e.ote(p, "rystyt", k, etaisyys=np.maximum(d, 0), w=w, kallistus=ku)


def raivo(t, het, veto, lepo=.09, isku=.17):
    """Nyrkin etäisyys ovesta raivossa: isku pysähtyy oveen, ja nyrkki nousee heti takaisin ylös. Se ei jää nojaamaan."""
    t, het = np.asarray(t, float), sorted(het)
    d = np.full(t.shape, float(veto))
    for j, h in enumerate(het):
        nousu = min(1.1, (het[j + 1] - h - lepo - isku) * .92 if j + 1 < len(het) else .8)
        d = np.where(t >= h - isku, veto * (1 - np.clip((t - h + isku) / isku, 0, 1) ** 1.9), d)
        d = np.where(t >= h, veto * S_(t, h + lepo, h + lepo + max(nousu, .12)), d)
    return d


def hakkaa_raivolla(e, p, x, z, het, w, veto=.28):
    """Hakkaaminen koko käsivarrella: nyrkki kohoaa korvan korkeudelle ja iskeytyy oveen pikkusormen puoli edellä, ranne kyynärvarren jatkona."""
    d = raivo(e.t, het, veto)
    u = d / veto
    k = np.column_stack([x + (.05 if p == "R" else -.05) * u, LAT + z + .12 * u, np.full(e.n, -TA.OVI_Y)])
    return e.ote(p, "syrja", k, etaisyys=d, w=w, kallistus=-20 + 62 * u)


def hakkaa_nyrkilla(e, p, x, z, het, w, veto=.22, alku=0.0, sivu=0.0):
    """Hakkaaminen: nyrkin syrjä osuu oveen hetkillä het. Veto kaartaa taakse ja ylös kyynärpään ympäri. sivu = kuinka paljon veto avautuu kehosta ulospäin (m), jottei nyrkki kulje kasvojen edestä."""
    d = np.maximum(lyonti(e.t, het, veto, .24, .26), alku)
    k = np.column_stack([x + sivu * (1 if p == "R" else -1) * d / max(veto, 1e-3), LAT + z + .30 * d, np.full(e.n, -TA.OVI_Y)])
    return e.ote(p, "syrja", k, etaisyys=d, w=w, kallistus=60 * d / max(veto, .2))


def ovella(o, h, maa, y=-.66, x=.02, su=PI, a=1.2, nop=.3, rauha=.7, liike=None):
    return ME.seisoo(o, h, maa, su, (x, y), a=a, nop=nop, rauha=rauha, syv=-.012)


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
    o.joka(lambda t, i: setattr(a.data, "energy", .72 * lampusta * max(kuistilamppu(t), 1e-4)))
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
    return JL.jaljet_polusta([*PIHATIE, (1.2, -4.9), (.40, -3.2), (.05, -2.5)])


def LAHTOJALJET():
    """Jäljet, joita pitkin hän lähti ovelta viimeisen kerran, laudan ohi pihan reunaan."""
    return JL.jaljet_polusta([(.05, -2.45), (.10, -3.2), (-.35, -5.2), (-.85, -8.6), (-1.1, -12.4)], siemen=7)


class Syvalumi(JL.Lumimaa):
    """Sama pinta, mutta kenkä painuu syvemmälle: yön pehmeä hanki, jossa jälki näkyy pihakuvassakin."""
    syva = 1.0

    def painuma(self, x, y):
        return super().painuma(x, y) * self.syva


def lumi(o, ko, syva=1.0):
    """Näkyvä lumen pinta ja se, kuinka syvälle kenkä painuu: kävely ja jäljet lukevat samaa."""
    if not hasattr(ko, "lumimaa"):
        ko.lumimaa = Syvalumi(o, ko.maa)
        ko.lumimaa.syva = syva
    return ko.lumimaa


def jaljet(o, ko, e=None, *aiemmat):
    """Oikeat painaumat lumeen: hänen omat askeleensa tässä otoksessa ja ne, jotka jäivät aiemmin."""
    K_ = [q for a in aiemmat for q in (a() if callable(a) else a)] + (list(e.jaljet) if e is not None else [])
    K_ = [q for i, q in enumerate(K_) if q[3] > o.t0 or not any(math.hypot(q[0] - r[0], q[1] - r[1]) < .27 for r in K_[i + 1:] if r[3] <= o.t0)]      # päällekkäin osuneista vanhoista jää viimeinen
    return JL.Jaljet(o, lumi(o, ko), K_)


def kavelee(o, h, ko, paikka, suunta, hetket, pituus=.80, kumara=.18, syva=1.5, tyo=.55, liike="104_02", siemen=3):
    """Kävely pihalla SAMALLA tallenteella ja tavalla kuin metsässä (hanki.kahlaa), jota Niko kehui: jalka nousee hangesta, paino siirtyy, hartiat vastaavat. Suora reitti: paikka = missä hän on otoksen alussa (maailman x, y), suunta (0 = -y), hetket = kannan osumat. Palauttaa (e, jäljet): jäljet ovat täsmälleen kengän alla."""
    import hanki as HK
    lm = lumi(o, ko, syva)
    e = HK.kahlaa(o, h, lm, hetket, suunta, paikka, syv=0.0, liike=liike, pituus=pituus, kumara=kumara, tyo=tyo, siemen=siemen, nosto=.055)
    return e


KAVELY_VALI = .80                                                                      # tallenteen 104_35 oma askelväli (s): kävelyä ei soviteta musiikin iskuihin (Niko 29.12.2026)


def kavelee_maata(o, h, ko, paikka, suunta, hetket, pituus=1.0, kumara=.06, liike="104_35"):
    """Tavallinen, ryhdikäs hidas kävely omassa vauhdissaan (CMU 104_35 "SlowWalk", 0,83 m/s; liike="91_10" = väsynyt, 0,51 m/s ja askelväli 1,03 s). Tallenteessa 104_02 polvet ovat tukiaskelessakin 30-40 asteen koukussa: hangessa se on oikein, pihalla se näytti hiippailulta.
    """
    import harju as HA
    e = HA.tiella(o, h, lumi(o, ko, .5), paikka[0], paikka[1], hetket, pituus=pituus, kumara=kumara, suunta=suunta, liike=liike)
    return e.kadet_irti()


def kavelyn_jaljet(o, ko, h, *aiemmat):
    """Kutsutaan nayttele-kutsun jälkeen: jälki siihen, missä kenkä oikeasti seisoi."""
    K_ = [q for a in aiemmat for q in (a() if callable(a) else a)] + JL.jaljet_hahmosta(o, h)
    return JL.Jaljet(o, lumi(o, ko), K_)


def takajaljet(paikka, suunta, askel, n=14, leveys=.17):
    """Jäljet, jotka hän on jo tehnyt ennen otosta: samaa reittiä taaksepäin."""
    F = np.array([math.sin(suunta), -math.cos(suunta)])
    a = np.array(paikka, float) - F * askel * .5
    return JL.jaljet_polusta([a - F * askel * n, a], askel=askel, leveys=leveys)


def askelten_jaljet(A):
    """Askellistan jäljet valmiina: samat paikat, joihin hän edellisessä otoksessa astui."""
    return [(x, y, math.atan2(-math.cos(r), math.sin(r)), -1e6, -1e6, p) for _, p, x, y, r in A["askel"]]


PIHATIE = [(5.2, -14.6), (4.4, -12.6), (2.4, -11.0), (1.15, -9.2), (1.1, -7.1)]             # tieltä pihalle hankea pitkin, jotta jäljet jäävät; tästä hän jatkaa portaille

ASKELMA = [-TA.KU_Y - (i + .5) * TA.ETENEMA for i in (2, 1, 0)]                        # rappusten keskikohdat alhaalta ylös (maailman y)


KOURA = .80                                                                            # sormien koukku, kun avain on peukalon ja etusormen välissä


def _avainote(luut, p):
    """Avain peukalon ja etusormen kyljen välissä lepokäden akseleissa (ranteesta): renkaan keskikohta, varren suunta ja lappeen normaali."""
    f0, n0, S = M.Esitys._kasi_mitat(type("L", (), dict(luut=luut))(), p, KOURA)
    r = luut[f"finger2-1.{p}"]["paa"] - luut[f"finger5-1.{p}"]["paa"]
    r = r - f0 * (r @ f0)
    r = r / np.linalg.norm(r)
    return S[2, 2] - f0 * .010 + r * .013, f0, r


def avain_lukkoon(e, p, karki, suunta, kammen, w=1.0):
    """Käsi vie avaimen kärjen pisteeseen karki(n) maailmassa: varsi osoittaa suuntaan, kämmen katsoo suuntaan kammen. Ranne ja kyynärpää tulevat rigistä."""
    f, nn = (np.ravel(keho(np.asarray(q, float))) / np.linalg.norm(q) for q in (suunta, kammen))
    nn = nn - f * (nn @ f)
    nn /= np.linalg.norm(nn)
    f0, n0, _ = e._kasi_mitat(p, KOURA)
    R = np.stack([f, nn, np.cross(f, nn)], 1) @ np.stack([f0, n0, np.cross(f0, n0)], 1).T
    c, l, _ = _avainote(e.luut, p)
    ranne = np.asarray(karki, float)[:, [0, 2, 1]] * [1, 1, -1] - R @ (c + l * .068)
    return e._asento(p, "avain", np.broadcast_to(ranne, (e.n, 3)), np.broadcast_to(f, (e.n, 3)), np.broadcast_to(R, (e.n, 3, 3)), np.broadcast_to(np.asarray(w, float), (e.n,)).copy())


def avain(o, h, p="R", siirto=(0, 0, 0), kiinni=lambda t: 0.0, kulma=(.82, .57), sormissa=False):
    """Vanha rautainen avain kämmenellä: liikkuu käden mukana. kiinni(t) 0..1: sormien sulkeutuessa avain painuu kämmeneen ja jää niiden alle. sormissa: avain on peukalon ja etusormen välissä kärki eteenpäin (avain_lukkoon)."""
    m = N.aine("Vanha avain", (.46, .35, .23), .34, .9)
    a = np.linspace(0, 2 * PI, 20)
    osat = [PY.Q.putki("avaimen rengas", [(.0, .013 * math.cos(q), .013 * math.sin(q)) for q in a], .0026, m, 10),
            PY.Q.putki("avaimen varsi", [(0, -.013, 0), (0, -.030, 0), (0, -.066, 0)], [.0030, .0034, .0026], m, 12),
            PY.Q.laatikot("avaimen lehti", [(0, -.058, .0085), (0, -.050, .006)], [(.0034, .0052, .015), (.0034, .0052, .010)], m, viiste=.0006)]
    ju = PY._tyhja("avain")
    for q in osat:
        q.parent = ju
    from mathutils import Matrix
    P1, P2, W = h.P[f"finger2-1.{p}"], h.P[f"finger5-1.{p}"], h.P[f"wrist.{p}"]

    if sormissa:
        c0, l0, r0 = (H.C @ q for q in _avainote(h.luut, p))

        def g(t, i):
            j = min(i, len(W) - 1)
            G = h.Gb[f"wrist.{p}"][j]
            c, lin, nor = W[j] + G @ c0, G @ l0, G @ r0
            z = np.cross(nor, -lin)
            nor, z = (nor, z) if z[2] < 0 else (-nor, -z)                                # avaimen lehti alaspäin
            ju.matrix_world = Matrix([[*q, x] for q, x in zip(np.column_stack([nor, -lin, z]), c)] + [[0, 0, 0, 1]])
        o.joka(g)
        return ju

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


def kuppi(h, o, p="R", koukku=.34, yhdessa=1.0, peukalo=.35):
    """Rento kämmen, jolla lepää jotain (malli: valokuva vanhasta avaimesta kämmenellä): sormet vierekkäin ja loivasti koukussa, pikkusormi enemmän, peukalo levossa sivulla. Kutsutaan nayttele-kutsun jälkeen."""
    from mathutils import Quaternion
    a, j, m = h.arm.animation_data.action, h.luut, 1 if p == "L" else -1
    sivu = j[f"finger2-1.{p}"]["paa"] - j[f"finger5-1.{p}"]["paa"]
    f0 = j[f"finger3-1.{p}"]["paa"] - j[f"wrist.{p}"]["paa"]
    nor = np.cross(sivu, f0) * -m
    q = lambda ak, kul, n: Quaternion([math.cos(kul / 2), *map(float, math.sin(kul / 2) * (h.lepo[n].T @ (H.C @ (ak / np.linalg.norm(ak)))))])
    for s in range(1, 6):
        for k in range(1, 4):
            n = f"finger{s}-{k}.{p}"
            if s == 1:                                                                     # peukalo: kääntyy kämmenen reunan viereen, kärki sormien suuntaan
                r = q(np.array([0, -m * 1.0, .45]), m * math.radians(peukalo * (26, 14, 10)[k - 1]), n) @ q(nor, m * math.radians(-peukalo * (34, 6, 2)[k - 1]), n)
            else:
                r = q(sivu, -m * math.radians(koukku * (46, 62, 40)[k - 1] * (.72, .88, 1.05, 1.25)[s - 2]), n)
                if k == 1:
                    r = r @ q(nor, m * math.radians(yhdessa * {2: -10.5, 3: 0, 4: 7.0, 5: 13.0}[s]), n)
            polku = f'pose.bones["{n}"].rotation_quaternion'
            for c in [a.fcurves.find(polku, index=i) for i in range(4)]:
                if c is not None:
                    a.fcurves.remove(c)
            h.arm.pose.bones[n].rotation_mode = "QUATERNION"
            h._kayra(a, polku, np.asarray(o.ruudut)[:1], np.array([list(r)]))


ju_iholla = {}                                                                        # avaimen nimi -> iholla(): mihin hiutale laskeutuu


def _rengaspinta(nimi, R, r, m, n=120, k=24):
    """Umpinainen sileä rengas tasossa yz."""
    a, b = np.meshgrid(np.linspace(0, 2 * PI, n, endpoint=False), np.linspace(0, 2 * PI, k, endpoint=False), indexing="ij")
    V = np.stack([r * np.sin(b), (R + r * np.cos(b)) * np.cos(a), (R + r * np.cos(b)) * np.sin(a)], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(k), indexing="ij"))
    return PY.Q.verkko(nimi, V, np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j], 1), m, silea=True)


def _avaimen_osat():
    """Vanha rauta-avain omissa akseleissaan: renkaan keskikohta origossa, varsi -y-suuntaan, avain litteänä tasossa yz. Sama esine kämmenellä ovella ja lopussa nimilaudan päällä."""
    m = N.aine("Vanha avain", (.46, .35, .23), .34, .9)
    a = np.linspace(0, 2 * PI, 24)
    if H.TARKKA:                                                                          # 4K: renkaassa näkyivät 24 kulmaa ja sauma
        y_ = np.linspace(-.0125, -.064, 40)
        pinnat = [_rengaspinta("avaimen rengas", .0125, .0023, m), PY.Q.putki("avaimen varsi", np.column_stack([0 * y_, y_, 0 * y_]), M.pchip([0, .0055, .0175, .0515], [.0030, .0036, .0027, .0024], -.0125 - y_), m, 32)]
    else:
        pinnat = [PY.Q.putki("avaimen rengas", [(.0, .0125 * math.cos(q), .0125 * math.sin(q)) for q in a], .0023, m, 12), PY.Q.putki("avaimen varsi", [(0, -.0125, 0), (0, -.018, 0), (0, -.030, 0), (0, -.064, 0)], [.0030, .0036, .0027, .0024], m, 14)]
    osat = [*pinnat,
            PY.Q.laatikot("avaimen lehti", [(0, -.057, .0080), (0, -.0485, .0060)], [(.0028, .0050, .013), (.0028, .0042, .009)], m, viiste=.0006)]
    ju = PY._tyhja("avain")
    for q in osat:
        q.parent = ju
    return ju


def avain_pinnalla(paikka, yl, suunta):
    """Avain makaa tasolla: paikka = renkaan keskikohta pinnalla, yl = pinnan normaali, suunta = mihin varsi osoittaa. Se lepää varren paksunnoksen (3,6 mm) ja kärjen (2,4 mm) varassa niin kuin oikea avain, joten rengas on pari millimetriä irti pinnasta."""
    from mathutils import Matrix
    ju, yl, d = _avaimen_osat(), np.array(yl, float), np.array(suunta, float)
    yl /= np.linalg.norm(yl)
    d -= yl * (d @ yl)
    d /= np.linalg.norm(d)
    kal = (.0024 - .0036) / (.064 - .018)
    lin = (d + yl * kal) / math.hypot(1, kal)
    ulos = yl - lin * (lin @ yl)
    ulos /= np.linalg.norm(ulos)
    c = np.array(paikka, float) + yl * (.0036 - .018 * kal)
    R = np.column_stack([ulos, -lin, np.cross(ulos, -lin)])
    ju.matrix_world = Matrix([[*map(float, R[k]), float(c[k])] for k in range(3)] + [[0, 0, 0, 1]])
    return ju


def avain_kammenella(o, h, p="R", rengas=(.50, -.004), karki=(1.02, .006), koko=1.0):
    """Vanha avain lepää kämmenellä painovoiman mukaan: rengas kämmenen kuopassa, kärki sormien tyvellä. Paikka lasketaan ihon oikeasta pinnasta: avain lasketaan ylhäältä, kunnes se koskettaa, joten se ei leiju eikä uppoa.
    rengas, karki = (osuus ranteesta keskisormen tyveen, siirto peukaloon päin m). Käsi ei saa muuttaa sormiensa asentoa tämän jälkeen: avain kulkee ranteen mukana."""
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    ju = _avaimen_osat()
    o.s.frame_set(int(o.ruudut[0]))
    dg = bpy.context.evaluated_depsgraph_get()
    ob = h.ob.evaluated_get(dg)
    me = ob.to_mesh()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    M_ = np.array(ob.matrix_world)
    V = v.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]
    W, K3 = h.P[f"wrist.{p}"][0], h.P[f"finger3-1.{p}"][0]
    lah = np.linalg.norm(V - (W + K3) / 2, axis=1) < .19
    F = [tuple(q.vertices) for q in me.polygons if lah[q.vertices[0]]]
    pinta = BVHTree.FromPolygons([tuple(q) for q in V], F)
    ob.to_mesh_clear()
    pit = (K3 - W)
    siv = h.P[f"finger2-1.{p}"][0] - h.P[f"finger5-1.{p}"][0]
    siv = siv / np.linalg.norm(siv)
    yl = np.array([0, 0, 1.0])

    def osuu(x):                                                                           # ihon korkeus pisteen x alla (kämmen on ylöspäin)
        q = pinta.ray_cast(Vector((float(x[0]), float(x[1]), float(x[2]) + .08)), Vector((0, 0, -1)))[0]
        return float(q[2]) if q is not None else -9.0
    A, B = W + pit * rengas[0] + siv * rengas[1], W + pit * karki[0] + siv * karki[1]
    d = B - A
    d[2] = 0
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0])
    ux = np.linspace(-.0125, .064, 26) * koko                                               # näytteet avaimen pituudelta ja renkaan leveydeltä
    piste = lambda u: A + d * u
    r = np.array([max(osuu(piste(u) + n * w) for w in ((-.0125, -.006, 0, .006, .0125) if u < .0126 else (-.002, .002)) ) for u in ux]) + .0024 * koko
    # suora, joka lepää kahden korkeimman tukipisteen varassa: painopiste (varren alussa) niiden välissä
    parhaat = None
    for i in range(len(ux)):
        for k in range(i + 4, len(ux)):
            if ux[i] < .018 * koko < ux[k]:
                su = r[i] + (ux - ux[i]) * (r[k] - r[i]) / (ux[k] - ux[i])
                yli = float((r - su).max())
                if yli < .0004:
                    ko = r[i] + (.018 * koko - ux[i]) * (r[k] - r[i]) / (ux[k] - ux[i])
                    if parhaat is None or ko < parhaat[0]:
                        parhaat = (ko, i, k)
    _, i, k = parhaat if parhaat else (0, 0, len(ux) - 1)
    kal = (r[k] - r[i]) / (ux[k] - ux[i])
    lin = d + yl * kal
    lin /= np.linalg.norm(lin)
    z = np.cross(n, lin)
    c = np.array([*A[:2], r[i] - ux[i] * kal])
    M.VIESTIT.append(f"AVAIN: tukipisteet {ux[i] * 1000:.0f} ja {ux[k] * 1000:.0f} mm, kallistus {math.degrees(math.atan(kal)):.0f} astetta")
    R0 = np.column_stack([z if z[2] > 0 else -z, -lin, np.cross(z if z[2] > 0 else -z, -lin)]) * koko      # x = kämmenestä ulos, -y = varren suunta, lehti sivulla
    G0 = h.Gb[f"wrist.{p}"][0]
    c_, R_ = G0.T @ (c - W), G0.T @ R0

    def iholla(pit_, siv_):                                                                # pisteen (matka renkaasta kärkeä kohti, sivulle) paikka ihon pinnalla avaimen akseleissa
        w = c + R0 @ np.array([0, -pit_, siv_]) / koko
        w[2] = osuu(w)
        return R0.T @ (w - c) / koko ** 2
    ju_iholla[ju.name] = iholla

    def f(t, i_):
        q = min(i_, len(h.P[f"wrist.{p}"]) - 1)
        G = h.Gb[f"wrist.{p}"][q]
        R, x = G @ R_, h.P[f"wrist.{p}"][q] + G @ c_
        ju.matrix_world = Matrix([[*map(float, R[b]), float(x[b])] for b in range(3)] + [[0, 0, 0, 1]])
    o.joka(f)
    return ju


def avainkuva(o, h, e, p, su, vapina=0.0):
    """Hän katsoo avainta kämmenellään (p07c, lampun valossa ovella; vain kerran elokuvassa, Niko, katselu 10). Kutsutaan esityksen e jälkeen; hoitaa asennon, vaatteet, avaimen ja kameran. Palauttaa (avain, kämmenen keskikohta (n, 3)).
    Mitat haettu koestudiossa 27.12. valokuvan mukaan: kämmen melkein vaakasuorassa, sormet yhdessä loivassa kupissa, avain lepää kahden tukipisteen varassa."""
    m = 1 if p == "L" else -1
    e.kammenelle(p, su, 1.0, korkeus=(-.24 + np.asarray(vapina) + 0 * o.t)[:, None], eteen=.32, sisaan=.10, kaanto=38, kallista=3.0)
    ka = e.P()[f"wrist.{p}"] + np.array([math.sin(su) * .05, .06, math.cos(su) * .05])
    e.katso(ka, .75)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, (.35, .2) if p == "R" else (.2, .35), kangas=False)
    kuppi(h, o, p, .50, 1.7, .5)
    av = avain_kammenella(o, h, p)
    kes = o.sile((h.P[f"wrist.{p}"] + h.P[f"finger3-1.{p}"]) / 2, .6)
    c, s = math.cos(su), math.sin(su)
    maailmaan = lambda v: np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])       # vektori hänen suunnassaan (0 = -y): x = hänen vasemmalleen
    u = lambda t: float(M.pehmea(t, o.t0 - 1.0, o.t1 + 1.0))
    q = lambda i: kes[min(i, len(kes) - 1)]
    o.kamera(lambda t, i: (q(i) + maailmaan(np.array([m * .03, -.33, .55]) * (1.06 - .12 * u(t))), q(i) + maailmaan([-m * .012, -.012, .012]), 80), 5.6, lambda t, i: q(i) + np.array([0, 0, .012]), keinu=.12)
    return av, kes, maailmaan


def pihalta(o, het, rev=None, luisu=None, **k):
    """Laajakuva pihalta: iso musta talo, pieni mies kuistin lampun alla, taivas. het = [(hetki, voima)]."""
    het = [q if isinstance(q, (tuple, list)) else (q, 1.0) for q in het]
    ko = Koti(o, rev=rev, luisu=luisu, tarina=lambda t: tarahdys(t, het), **k)
    h = mies(o, 1)
    e = ovella(o, h, ko.maa, y=-.60, a=1.4, nop=.6, rauha=.4)
    ryntaa(o, e, het, .10, .15, .16)
    hakkaa(o, h, e, [q for q, _ in het[::2]], [q for q, _ in het[1::2]])
    DE.nayttele(o, h, e, .95, kangas=False)
    valaise(o, h, 34, 90, puoli=-1)
    return ko, h, e


def jalat_paikallaan(e, P0):
    """Kengät jäävät siihen, missä ne olivat (P0 = nivelet ennen liikettä), kun vartalo liikkuu: polvi antaa periksi."""
    for p in "LR":
        ete = e.G[f"foot.{p}"] @ np.array([0, 0, 1.0])
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], P0[f"foot.{p}"], np.ones(e.n), ete, tasan=True)


def ryntaa(o, e, het, matka=.10, kulma=.16, kierto=0.0, yhdella=False):
    """Isolla lyönnillä koko vartalo menee mukana: hän vetää ensin taakse, painaa oveen ja palaa. Jalat pysyvät paikallaan ja polvet joustavat. het = hetkiä tai (hetki, voima); kierto = hartiat kiertyvät lyövän nyrkin mukana, joka toinen oikea (yhdella: aina oikea)."""
    het = [q if isinstance(q, (tuple, list)) else (q, 1.0) for q in het]
    P0 = {k: np.array(x) for k, x in e.P().items() if k.startswith("foot.")}
    n, r = np.zeros(e.n), np.zeros(e.n)
    for j, (q, w) in enumerate(het):
        eteen = S_(o.t, q - .20, q) * (1 - S_(o.t, q + .10, q + .75))
        taakse = S_(o.t, q - .52, q - .22) * (1 - S_(o.t, q - .20, q - .02))
        n += w * (eteen - .35 * taakse)
        r += (1 if yhdella or j % 2 == 0 else -1) * w * (eteen - .8 * taakse)
    n, r = np.clip(n, -.4, 1), np.clip(r, -1, 1)
    e.L[:, 2] -= matka * n
    e.L[:, 1] -= .022 * np.abs(n)
    nojaa(e, kulma * n)
    if kierto:
        Y_ = np.tile([0, 1.0, 0], (e.n, 1))
        e.kaanna({"spine04": .25, "spine03": .5, "spine02": .8, "spine01": 1, **{f"{l}.{p}": 1 for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist") for p in "LR"}, "neck01": .7, "neck02": .4, "neck03": .2}, M.kierto_akselista(Y_, kierto * r))
    jalat_paikallaan(e, P0)
    return n


ULOS = -.80                                                                            # suunta, johon hän lähtee portailta


def pihalle(alku=(.12, -.80)):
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


def hakkaa(o, h, e, het_r, het_l=(), nousu=None, veto=.24):
    """Molemmat nyrkit ovella: oikea hetkillä het_r, vasen het_l."""
    hakkaa_nyrkilla(e, "R", .22, 1.56, het_r, np.ones(e.n) if nousu is None else nousu[0], veto)
    if len(het_l):
        hakkaa_nyrkilla(e, "L", -.22, 1.58, het_l, np.ones(e.n) if nousu is None else nousu[1], veto)
    return e
