"""Syke: talviyön pisara, kesämuisto ja osan hiljaisin kohta (syke - kooda). Otokset ajetaan jaksona ELOKUVA=koti.
Elokuvan sydän: hän muistaa paikan ehjänä, ja siitä raivo saa syyn. Kesä ja talvi ovat sama kuisti, sama mies ja sama pisara; vain valo, maali ja ovi vaihtuvat.
Isää ei näytetä: vain hänen varjonsa, joka tulee oviaukosta valon mukana, niin kuin se tulee uudestaan koodan lopussa."""
import keho as K
import ranta as RA
from kotipiha import *
from solmut import uusi

Q = PY.Q
SAMA = (np.array([2.15, -4.0, 1.55]), np.array([.62, -.6, 1.30]), 33)                   # talven ja kesän yhteinen kuvakulma
RASTA = np.array([TA.TIPPA_XY[0], TA.TIPPA_XY[1], TA.KAT_Z1 - .160])                      # jääpuikon kärki, josta pisarat lähtevät
KESAN_AURINKO = math.radians(118)                                                       # matala ilta-aurinko järven yllä vasemmalla: kulma kuten harju_maa.aamu
ISTUU = (-.30, -1.31)                                                                  # missä hän istuu kesällä: kuistin reunalla, jalat ylimmällä rapulla
SEISOO = (.02, -.66)                                                                   # missä hän seisoo ovella (sama kuin k01)


def lyonteja(a, b):
    """Bassojen näppäykset välillä a..b."""
    return [q for q in SYKE if a <= q < b]


# ---------- istuminen ----------

KASI = (.045, .101, .06, .62)                                                          # kämmen polvella: matka polvesta reittä ylös, korkeus nivelestä, sormien koukku (sama annetaan nayttele-kutsulle), kallistus säären puolelle

def istuu(o, h, paikka, su, jalat, selka=(-.30, .26), a=1.0, keinu=None, istuin=.115, kadet=1.0):
    """Hän istuu: lantio paikassa (x, y) kuistin lattialla, kengät kohdissa jalat = {puoli: (x, y, z)}. selka = (alaselän, niskan) kaarevuus. keinu (n) = vartalon kallistus lonkista eteenpäin (rad).
    Kämmenet lepäävät polvilla ja kulkevat keinunnan mukana."""
    n = len(o.t)
    e = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * .22)], o.t, suunta=su, paikka=(paikka[0], -paikka[1]), rauha=.9, lukitse=False)
    ete, siv, Y_ = np.array([math.sin(su), 0, math.cos(su)]), np.array([math.cos(su), 0, -math.sin(su)]), np.array([0, 1.0, 0])
    P = e.P()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    e.L = e.L + np.column_stack([paikka[0] - lon[:, 0], LAT + istuin - lon[:, 1], -paikka[1] - lon[:, 2]])
    ax, u = np.tile(siv, (n, 1)), np.linspace(0, 1, 10)
    for l, q in zip(("root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"), selka[0] + (selka[1] - selka[0]) * M.pehmea(u, 0, .85)):
        e.G[l] = M.kierto_akselista(ax, np.full(n, q)) @ e.G[l]
    for p in "LR":
        for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
            e.G[f"{l}.{p}"] = M.kierto_akselista(ax, np.full(n, .55 * selka[1])) @ e.G[f"{l}.{p}"]
    if keinu is not None:
        nojaa(e, keinu, su=su, luut={"spine05": .55, "spine04": .7, "spine03": .82, "spine02": .92, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": .9, "neck03": .8, "head": .7})
    nil = h.luut["foot.L"]["paa"][1] + .006
    for p, sg in (("L", 1), ("R", -1)):
        x, y, z = jalat[p]
        e.G[f"foot.{p}"] = np.tile(M.Ry(np.array(su + sg * .16)), (n, 1, 1))
        for q in range(1, 6):
            if f"toe{q}-1.{p}" in h.luut:
                e.G[f"toe{q}-1.{p}"] = e.G[f"foot.{p}"].copy()
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], np.tile(AS.kehoon(x, y, z + nil), (n, 1)), np.ones(n), np.tile(ete * .55 + Y_ + siv * sg * .16, (n, 1)), tasan=True)
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):                                                 # kämmen polven päällä, sormet säären puolelle
        kn, hi, ni = (P[f"{l}.{p}"].mean(0) for l in ("lowerleg01", "upperleg01", "foot"))
        r, s_ = (kn - hi) / np.linalg.norm(kn - hi), (ni - kn) / np.linalg.norm(ni - kn)
        no = r - s_                                                                     # polven kärki: reiden ja säären puolittaja
        no = no / np.linalg.norm(no) * KASI[3] + Y_ * .75 + siv * sg * .10
        no /= np.linalg.norm(no)
        so = ete - no * (ete @ no) + siv * sg * -.12
        e.ote(p, "kammen", np.tile(kn - r * KASI[0] + no * KASI[1], (n, 1)), no, 0.0, kadet, kourat=KASI[2], sormet=tuple(so / np.linalg.norm(so)), kyynar=-Y_ * .88 + siv * sg * .30 - ete * .20, nojaa=True)
    return e


# ---------- pisara ----------

class Lahipisara:
    """Räystään pisara läheltä: täyttyy puikon kärjessä, irtoaa ja putoaa vapaasti maahan asti. irti = irtoamishetket, taysi(t) 0..1 = kuinka täynnä kärjessä roikkuva pisara on, vire(t) = sen värähdys näppäyksestä.
    voima(t) = kirkkaus, jaa(t) 0..1 = pisara jäätyy: kiilto muuttuu huurteeksi ja kirkkaaksi ytimeksi.
    putoava = putoavan pisaran oma kirkkaus: se on silloin sileä ja oikean kokoinen. kide(t) 0..1 = roikkuvan pisaran sisällä kasvaa kuusihaarainen jääkide."""
    PROFIILI = [(.0002, -1.0), (.42, -.92), (.76, -.66), (.97, -.22), (1.0, .10), (.90, .48), (.66, .92), (.42, 1.36), (.27, 1.80), (.20, 2.2)]
    PUTOAA = [(.0002, -1.0), (.42, -.92), (.76, -.66), (.97, -.22), (1.0, .10), (.90, .46), (.66, .80), (.36, 1.08), (.12, 1.28), (.0002, 1.36)]

    ROIKKUU = [(.0002, -1.0), (.36, -.94), (.68, -.75), (.90, -.44), (1.0, -.06), (.96, .30), (.80, .64), (.60, .90), (.45, 1.12), (.37, 1.34), (.34, 1.60), (.33, 1.9)]      # oikea riippuva pisara: melkein pallo, kaula jatkuu puikkoon

    def __init__(self, o, irti, taysi, vire=lambda t: 0.0, voima=lambda t: 1.0, jaa=lambda t: 0.0, koko=lambda t: 1.0, r=.0062, paikka=RASTA, maa=0.0, vari=(.70, .84, 1.0), putoava=None, kide=None, vesi=False):
        self.o, self.irti, self.taysi, self.vire, self.voima, self.jaa, self.koko, self.r0, self.p, self.maa = o, sorted(irti), taysi, vire, voima, jaa, koko, r, np.asarray(paikka, float), maa
        m, s, ul = uusi("Lahipisara")
        l = s.n("ShaderNodeLayerWeight", {"Blend": .35}, "Facing")
        ja, teho = s.arvo("jaa", 0.0), s.arvo("teho", 1.0)
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        hal = s.m("SUBTRACT", 1, s.ala(s.halkeama(P, 2.2), .01, .06))                   # jään sisäiset halkeamat
        kuu = s.n("ShaderNodeSeparateXYZ", {"Vector": P}).outputs
        lasi = s.n("ShaderNodeBsdfGlass", {"Color": (.90, .95, 1.0), "Roughness": s.m("MULTIPLY", ja, .16 if kide is None else .03), "IOR": 1.33, "Normal": s.kuoppa(s.kohina(P, 5, 4, .7), s.m("MULTIPLY", ja, .55 if kide is None else .12), .25)})
        reuna = s.m("ADD", .015, s.m("MULTIPLY", s.m("POWER", l, 3.2), 1.5))
        ydin = s.m("MULTIPLY", s.m("MULTIPLY", ja, 1.0 if kide is None else .30), s.m("ADD", s.m("MULTIPLY", hal, .16), s.m("ADD", .015, s.m("MULTIPLY", s.m("POWER", l, 2.4), .8))))
        e = s.n("ShaderNodeEmission", {"Color": vari, "Strength": s.m("MULTIPLY", s.m("ADD", reuna, ydin), teho)})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: e, 1: lasi}).outputs[0], ul.inputs[0])
        if vesi:                                                                           # pelkkä kirkas vesi: valo taittuu ja kiiltää, mikään ei hehku reunoista (Niko: "miksi nuo vesipisarat näyttää noin oudoilta?")
            s.t.links.new(s.n("ShaderNodeBsdfGlass", {"Color": (.97, .99, 1.0), "Roughness": 0.0, "IOR": 1.33}).outputs[0], ul.inputs[0])
        self.m = m
        tark = lambda p: p if kide is None and not vesi else [(max(float(a), .0002), float(b)) for a, b in zip(*(M.pchip(np.arange(len(p)), [q[c] for q in p], np.linspace(0, len(p) - 1, 60)) for c in (0, 1)))]      # lähikuvassa sileä ääriviiva
        self.roikkuu, self.putoaa = PY.sorvi("roikkuva pisara", tark(self.ROIKKUU if vesi else self.PROFIILI), m, 28 if kide is None and not vesi else 64), PY.sorvi("putoava pisara", tark(self.PUTOAA), m if putoava is None else self._silea(putoava, vari), 28 if kide is None else 64)
        self.oma_koko, self.kide = putoava is not None, kide
        if kide is not None:
            self._kide()
        for q in (self.roikkuu, self.putoaa):
            q.rotation_euler = (math.pi / 2, 0, 0)                                       # sorvin akseli y -> z
            q.visible_shadow = q.visible_diffuse = False
            q.cycles.use_motion_blur = False                                          # sulkimen venytys tekisi siitä kynttilän näköisen juovan
        o.joka(self.paivita)

    @staticmethod
    def _silea(teho, vari):
        """Kirkas vesipisara kaukaa: tasainen lasi ja ohut valoreuna. Roikkuvan pisaran kirkas aine rikkoi pienen putoavan pisaran rosoiseksi valkoiseksi läiskäksi."""
        m, s, ul = uusi("Putoava pisara")
        l = s.n("ShaderNodeLayerWeight", {"Blend": .35}, "Facing")
        e = s.n("ShaderNodeEmission", {"Color": vari, "Strength": s.m("MULTIPLY", s.m("ADD", .10, s.m("MULTIPLY", s.m("POWER", l, 2.0), .9)), teho)})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: e, 1: s.n("ShaderNodeBsdfTransparent", {"Color": (.62, .68, .76)})}).outputs[0], ul.inputs[0])
        return m

    def _kide(self):
        """Jääkide pisaran sisällä kohtisuorassa kameraan: kuusi haaraa sivuoksineen. Se kasvaa keskeltä ulos, ja kasvava reuna hohtaa."""
        m, s, ul = uusi("Jaakide")
        r = s.v("LENGTH", s.n("ShaderNodeTexCoord", ulos="Object"))
        ka = s.arvo("kasvu", 0.0)
        esiin = s.m("LESS_THAN", r, ka)
        hoh = s.m("ADD", .75, s.m("MULTIPLY", s.ala(s.m("SUBTRACT", ka, r), 0, .16, 1, 0), 1.6))
        s.t.links.new(s.n("ShaderNodeMixShader", {0: esiin, 1: s.n("ShaderNodeBsdfTransparent"), 2: s.n("ShaderNodeEmission", {"Color": (.78, .90, 1.0), "Strength": hoh})}).outputs[0], ul.inputs[0])
        self.mk, osat = m, []
        for j in range(6):
            a, v = j * PI / 3 + PI / 2 + .16, (1.0, .82, .94, .78, .97, .86)[j]              # luonnon kide ei ole aivan tasainen
            e, n = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
            osat.append(Q.putki("kide", np.linspace(0, 1, 6)[:, None] * e * .80 * v, np.linspace(.050, .016, 6), m, 6))
            for u, l in ((.24, .20), (.42, .26), (.60, .17)):
                for sg in (-1, 1):
                    d = e * .5 + n * sg * .866
                    osat.append(Q.putki("kide", e * u * v + np.linspace(0, 1, 4)[:, None] * d * l * v, np.linspace(.030, .012, 4), m, 5))
        self.kiteet = HM._liita("jaakide", osat)
        self.kiteet.visible_shadow = self.kiteet.visible_diffuse = False

    def korkeus(self, t):
        """Putoavan pisaran korkeus hetkellä t."""
        j = int(np.searchsorted(self.irti, t, side="right")) - 1
        return None if j < 0 else self.p[2] - .010 - 4.905 * (t - self.irti[j]) ** 2

    def paivita(self, t, i):
        a, b, w = self.putoaa, self.roikkuu, float(self.voima(t))
        DE._saada(self.m, "teho", w)
        DE._saada(self.m, "jaa", float(self.jaa(t)))
        z, self.r = self.korkeus(t), self.r0 * float(self.koko(t))
        a.hide_render = z is None or z < self.maa
        if self.oma_koko:
            self.r = self.r0
        if not a.hide_render:
            x = t - self.irti[int(np.searchsorted(self.irti, t, side="right")) - 1]
            v = 1 + min(.55, 9.81 * x / 14) + .16 * math.exp(-x / .07) * math.cos(x * 95)
            a.location, a.scale = (*self.p[:2], z), (self.r * .94 / v ** .5, self.r * .94 * v, self.r * .94 / v ** .5)
        self.r = self.r0 * float(self.koko(t))
        g, q = float(np.clip(self.taysi(t), 0, 1)), float(self.vire(t))
        b.hide_render = g < .02
        k = self.r * (.34 + .66 * g ** .5)
        ven = .55 + .45 * g + q
        b.location, b.scale = (*self.p[:2], self.p[2] + .003 - 1.9 * k * ven), (k * (1 - .5 * q), k * ven, k * (1 - .5 * q))
        if self.kide is not None:
            x = float(self.kide(t))
            self.kiteet.location, self.kiteet.scale, self.kiteet.hide_render = b.location, (k * .92, k * .92, k * .92 * ven), x < .01
            v = self.o.kP[min(i, len(self.o.kP) - 1)] - np.asarray(b.location)
            self.kiteet.rotation_euler = (0, 0, math.atan2(v[0], -v[1]))
            DE._saada(self.mk, "kasvu", .84 * x)


def tasainen(irti, kesto=.50):
    """Pisara kasvaa uudestaan heti pudottuaan ja on täysi juuri ennen seuraavaa näppäystä."""
    irti = sorted(irti)

    def f(t):
        j = int(np.searchsorted(irti, t, side="right"))
        if j == len(irti):
            return 0.0
        a = irti[j - 1] if j else irti[0] - 2 * kesto
        return float(np.clip((t - a - .06) / max(irti[j] - a - .10, .1), 0, 1)) ** .8
    return f


# ---------- kesäinen piha ----------

class Kesamaa(Kotimaa):
    """Sama piha ilman lunta: nurmi, tallattu polku ovelta rantaan, lätäkkö räystään alla."""
    def polku(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return np.exp(-((x - .45 * np.sin(y * .42) - .04 * y) / .42) ** 2) * TA.S01(-y, 1.0, 1.8)

    @staticmethod
    def latakko(x, y):
        """Etäisyys lätäkön keskeltä, 1 = ranta: epäsäännöllinen reuna, ei soikio."""
        return np.hypot((x - TA.LATAKKO[0]) / TA.LATAKKO[2], (y - TA.LATAKKO[1]) / TA.LATAKKO[3]) / 1.06 + .20 * RA.kohina(x, y, .33, 3, 31)

    def maa(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        z = .015 + .045 * RA.kohina(x, y, 3.2, 3, 12) * S_(np.hypot(x, y), 2, 7) + .016 * RA.kohina(x, y, .6, 3, 13) + .028 * np.maximum(y - 9, 0) - 1.62 * (1 - S_(self.ranta(x, y), -1.5, 9.5))
        q = self.latakko(x, y)
        return z - .035 * self.polku(x, y) - .050 * (1 - TA.S01(q, .75, 1.25))

    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        z = self.maa(x, y)
        for i in range(3):
            y1 = -TA.KU_Y - i * TA.ETENEMA
            z = np.where((np.abs(x) < .65) & (y <= y1) & (y > y1 - TA.ETENEMA), np.maximum(z, LAT - (i + 1) * TA.NOUSU), z)
        return np.where((np.abs(x) < TA.KU_X) & (y > -TA.KU_Y), LAT, z)


def m_nurmi():
    """Märkä kevätmaa ja nurmen pohja; polulla paljas tumma multa."""
    m, s, ul = uusi("Nurmen maa")
    P, po = s.n("ShaderNodeNewGeometry", ulos="Position"), s.attr("polku", "Fac")
    g = s.kohina(s.v("MULTIPLY", P, (1, 1, .3)), 42, 5, .7)
    v = s.vari(s.ala(s.kohina(P, .8, 5, .6), .3, .7), (.030, .062, .012), (.060, .095, .020))
    v = s.vari(s.ala(g, .3, .7, 0, .6), v, (.022, .030, .010))
    raja = s.ala(s.m("ADD", po, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 7, 5, .7), .5), .7)), .35, .62)
    v = s.vari(raja, v, s.vari(s.ala(s.kohina(P, 30, 5, .7), .35, .65), (.030, .020, .012), (.085, .060, .038)))
    ro = s.vari(raja, (.7,) * 3, s.ala(s.kohina(P, 2.6, 4), .42, .60, .55, .16))
    no = s.kuoppa(g, .5, .02)
    ME.usva(s, ul, s.n("ShaderNodeMixShader", {0: raja, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": v, "Normal": no}), 2: s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Normal": no})}))      # nurmi ei kiillä vastavalossa
    return m


def m_vesi(o):
    """Avoin järvi illalla: tumma ja väreilevä. Auringon alla väreet kimaltavat itsestään, koska valo heijastuu niistä."""
    m, s, ul = uusi("Kesajarvi")
    P, aika = s.n("ShaderNodeNewGeometry", ulos="Position"), s.arvo("aika")
    li = s.v("ADD", s.v("MULTIPLY", P, (1.0, .55, 1)), s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", aika, .45), "Y": s.m("MULTIPLY", aika, .12), "Z": s.m("MULTIPLY", aika, .30)}))
    aal = s.m("ADD", s.kohina(li, 2.4, 3, .55), s.m("MULTIPLY", s.kohina(li, .55, 2, .5), 1.8))
    cd = s.n("ShaderNodeCameraData", ulos="View Distance")
    tyyni = s.ala(s.kohina(s.v("MULTIPLY", P, (.35, 1, 1)), .022, 3, .5), .36, .60, .30, 1.0)      # tyynet juovat selällä
    nor = s.kuoppa(aal, s.m("MULTIPLY", tyyni, s.ala(cd, 20, 500, .30, .12)), .06)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.006, .016, .022), "Roughness": s.ala(cd, 30, 700, .05, .20), "IOR": 1.33, "Specular IOR Level": .5, "Normal": nor})
    ME.usva(s, ul, b)
    o.joka(lambda t, i: DE._saada(m, "aika", t - o.t0 + 20))
    return m


def m_lehti(nimi, tumma, vaalea, lapi=.45, karheus=.36):
    """Ohut märkä lehti: valo tulee läpi, pinta kiiltää."""
    m, s, ul = uusi(nimi)
    k, r = s.attr("k", "Fac"), s.n("ShaderNodeObjectInfo", ulos="Random")
    v = s.vari(s.m("ADD", s.m("MULTIPLY", k, .7), s.m("MULTIPLY", r, .3)), tumma, vaalea)
    ME.usva(s, ul, s.n("ShaderNodeMixShader", {0: lapi, 1: s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karheus, "Specular IOR Level": .5}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": s.v("MULTIPLY", v, (1.5, 1.45, .7))})}))
    return m


def nurmi(maa, kamera=(2.1, -4.0), sade=15.0, tiheys=60, siemen=4):
    """Alkukesän ruoho tuppaina: tiheä kameran lähellä, harvenee kauemmas; polulla, lätäkössä ja kuistin alla ei kasva mitään. Seassa voikukkia."""
    r, m, mal = np.random.default_rng(siemen), m_lehti("Ruoho", (.030, .070, .010), (.105, .165, .030)), []
    for q in range(6):
        V, F, K_ = [], [], []
        for _ in range(34):
            p, su, L, w = r.normal(0, .045, 2), r.uniform(0, 6.283), r.uniform(.05, .17), r.uniform(.0016, .0030)
            e, y = np.array([math.cos(su), math.sin(su)]), np.array([-math.sin(su), math.cos(su)])
            tai, n0 = r.uniform(.15, .85), len(V)
            for t in np.linspace(0, 1, 5):
                c = np.array([*(p + e * tai * L * t * t), L * (t - .28 * tai * t * t) - .01])
                for sg in (-1, 1):
                    V.append(c + np.array([*(y * sg * w * (1 - t) ** .6), 0]))
                    K_.append(t)
            F += [[n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2] for i in range(4)]
        mal.append(Q.verkko(f"ruoho{q}", V, F, m, dict(k=np.array(K_)), silea=True))
    n = int(4 * sade * sade * tiheys)
    x, y = r.uniform(-sade, sade, n) + kamera[0], r.uniform(-sade, sade, n) + kamera[1]
    d = np.hypot(x - kamera[0], y - kamera[1])
    q = maa.latakko(x, y) + r.uniform(-.12, .12, n)
    ok = (r.random(n) < np.clip(1.25 - d / sade, .0, 1) ** 1.3) & (y < -.10) & (q > .95) & ~((np.abs(x) < TA.KU_X + .02) & (y > -TA.KU_Y)) & ~((np.abs(x) < .70) & (y > -2.30))
    ok &= (maa.polku(x, y) + .35 * RA.kohina(x, y, .4, 2, 9) < .42) & (maa.ranta(x, y) > .6) & (d > .45)
    x, y = x[ok], y[ok]
    RA.instanssit("Nurmi", np.column_stack([x, y, maa.maa(x, y)]), r.uniform(.6, 1.35, len(x)) * (1 + .35 * RA.kohina(x, y, 1.6, 2, 5)), r.uniform(0, 6.283, len(x)), mal, .10)
    kukat = [q for q in Q.malli("dandelion_01") if q.type == "MESH" and q.name.startswith(("dandelion_01_a_LOD0", "dandelion_01_b_LOD0"))]
    for ob in kukat:
        W = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", W)
        W = W.reshape(-1, 3)
        W -= [(W[:, 0].min() + W[:, 0].max()) / 2, (W[:, 1].min() + W[:, 1].max()) / 2, W[:, 2].min()]
        ob.data.vertices.foreach_set("co", W.ravel())
        ob.parent = None
    j = np.flatnonzero((RA.kohina(x, y, 1.9, 2, 77) > .18) & (r.random(len(x)) < .035))
    RA.instanssit("Voikukat", np.column_stack([x[j], y[j], maa.maa(x[j], y[j]) - .005]), r.uniform(.8, 1.25, len(j)), r.uniform(0, 6.283, len(j)), kukat, .08)
    return len(x)


def kaukoruoho(maa, x=(-46, -7), y=(-20, 12), n=26000, siemen=9):
    """Harvempi ja isompi ruoho pihan reunalla järveä kohti: vastavalossa se hohtaa läpi."""
    r = np.random.default_rng(siemen)
    X, Y = r.uniform(*x, n), r.uniform(*y, n)
    ok = (maa.ranta(X, Y) > .8) & (r.random(n) < np.clip(1.2 + X / 60, .3, 1))
    X, Y = X[ok], Y[ok]
    mal = [bpy.data.objects.new(f"kaukoruoho{q}", bpy.data.objects[f"ruoho{q}"].data) for q in range(6)]
    for q in mal:
        bpy.context.scene.collection.objects.link(q)
    return RA.instanssit("Kaukonurmi", np.column_stack([X, Y, maa.maa(X, Y)]), r.uniform(1.6, 2.9, len(X)), r.uniform(0, 6.283, len(X)), mal, .10)


def _lehdet(P, r, koko=(.026, .042), roikkuu=.75):
    """Koivunlehdet pisteisiin P: vinoneliö, joka on taittunut keskisuontaan pitkin ja roikkuu ruodistaan."""
    n = len(P)
    a, L = r.uniform(0, 6.283, n), r.uniform(*koko, n)
    e = np.stack([np.cos(a), np.sin(a), -r.uniform(.2, 1.6, n) * roikkuu], 1)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    s = np.cross(e, r.normal(0, 1, (n, 3)) + [0, 0, 1.2])
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    c = P + e * L[:, None] * .25
    V = np.stack([c, c + e * L[:, None] * .42 + s * L[:, None] * .40, c + e * L[:, None] * 1.1, c + e * L[:, None] * .42 - s * L[:, None] * .40], 1)
    return V.reshape(-1, 3), np.arange(n * 4).reshape(n, 4), np.repeat(r.random(n), 4)


def _oikeat_lehdet(P, kanta, r, koko, roikkuu=.75):
    """4K (TARKKA=1): lähioksan koivunlehdet oikean muotoisina. Sama arvonta kuin _lehdet, joten lehdet ovat samoissa paikoissa ja asennoissa, mutta niissä on suippo kärki, sahalaita ja keskisuoni, jota pitkin lehti on taittunut, ja ruoti, joka alkaa vitsasta (kanta).
    Vinoneliö oli 4K-lähikuvassa paperinpala, joka leijui vitsan vieressä."""
    n = len(P)
    a, L = r.uniform(0, 6.283, n), r.uniform(*koko, n)
    e = np.stack([np.cos(a), np.sin(a), -r.uniform(.2, 1.6, n) * roikkuu], 1)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    s = np.cross(e, r.normal(0, 1, (n, 3)) + [0, 0, 1.2])
    s /= np.linalg.norm(s, axis=1, keepdims=True)
    v, c = np.cross(s, e), P + e * L[:, None] * .25
    v *= np.sign(v[:, 2:] + 1e-9)                                                        # yläpinta ylöspäin: puolikkaat nousevat keskisuonesta ja kärki kaartuu alas
    u = np.linspace(0, 1, 27)
    w = np.interp(u, (0, .03, .10, .19, .28, .38, .50, .62, .74, .85, .94, 1), (.006, .10, .27, .385, .42, .395, .315, .225, .145, .080, .030, .003))
    ham = (np.arange(27) % 2 == 1) & (u > .10) & (u < .97)                              # sahalaidan hampaat osoittavat kärkeen päin
    w, uh = w * np.where(ham, 1.06, .93), u + .020 * ham
    fi, ka = r.uniform(.18, .50, n)[:, None], r.uniform(.04, .26, n)[:, None]            # taitto keskisuonta pitkin (rad), kärjen kaari
    V = []
    for sg, x in ((-1, uh), (0, u), (1, uh)):
        ww = w[None] * L[:, None] * abs(sg)
        V.append(c[:, None] + e[:, None] * (x[None] * L[:, None] * 1.1)[..., None] + s[:, None] * (sg * ww * np.cos(fi))[..., None] + v[:, None] * (ww * np.sin(fi) - ka * L[:, None] * x[None] ** 2)[..., None])
    V = np.stack(V, 1).reshape(-1, 3)                                                    # lehti, reuna/suoni/reuna, u
    i = np.arange(26)
    F = np.concatenate([np.stack([i + q * 27, i + 1 + q * 27, i + 1 + (q + 1) * 27, i + (q + 1) * 27], 1) for q in (0, 1)])
    F = (F[None] + (np.arange(n) * 81)[:, None, None]).reshape(-1, 4)
    k = r.random(n)[:, None, None] * .80 + np.array([.0, .22, .0])[None, :, None] + np.zeros((1, 1, 27))
    lv = .00055
    R = np.stack([np.stack([kanta - d * lv, kanta + d * lv, c + e * .001 + d * lv, c + e * .001 - d * lv], 1) for d in (s, v)], 1).reshape(-1, 3)      # ruoti: kaksi ristikkäistä kaistaletta
    return np.concatenate([V, R]), np.concatenate([F, np.arange(len(R)).reshape(-1, 4) + len(V)]), np.concatenate([k.ravel(), np.full(len(R), .55)])


def m_tuohi():
    m, s, ul = uusi("Tuohi")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    z = s.n("ShaderNodeSeparateXYZ", {"Vector": P}).outputs[2]
    ju = s.ala(s.kohina(s.v("MULTIPLY", P, (5, 5, 34)), 1.0, 4, .6), .60, .66)                       # vaakaviirut
    kar = s.m("MULTIPLY", s.ala(s.kohina(P, 5, 5, .7), .46, .56), s.ala(z, .3, 2.2, 1, .12))             # tyven musta kaarna
    v = s.vari(s.ala(s.kohina(P, 3, 4), .3, .7), (.52, .49, .44), (.72, .69, .63))
    v = s.vari(s.m("MAXIMUM", s.m("MULTIPLY", ju, .85), kar), v, (.030, .026, .022))
    ME.usva(s, ul, s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .6, "Normal": s.kuoppa(s.m("ADD", ju, kar), .4, .006)}))
    return m


def koivu(siemen, H_, mt, ml, tiheys=1.0, lehti=(.026, .042)):
    """Rauduskoivu: valkoinen runko, nousevat oksat ja niistä riippuvat ohuet vitsat, joissa hiirenkorvaa isommat lehdet."""
    r = np.random.default_rng(siemen)
    z = np.linspace(-.2, H_, 24)
    kx, ky = (r.normal(0, .35) * (z / H_) ** 2 + .12 * np.sin(z / H_ * 5 + r.uniform(0, 6)) * (z / H_) for _ in range(2))
    osat, L = [Q.putki("runko", np.column_stack([kx, ky, z]), .013 * H_ * (1 - z / H_ * .93) + .006, mt, 14)], []
    for k in range(int(46 * tiheys)):
        u = r.uniform(.24, .98)
        h0, a, l = u * H_, r.uniform(0, 6.283), H_ * (.30 * (1 - u) ** .7 + .05) * r.uniform(.7, 1.15)
        p0, t = np.array([np.interp(h0, z, kx), np.interp(h0, z, ky), h0]), np.linspace(0, 1, 9)
        e = np.array([math.cos(a), math.sin(a), 0])
        B = p0 + e * (l * t)[:, None] + np.array([0, 0, 1.0]) * (l * (.75 * t - .62 * t ** 2.4))[:, None] + r.normal(0, .02 * l, (9, 3)) * t[:, None]
        osat.append(Q.putki("oksa", B, .0048 * H_ / 8 * (1.15 - t) + .002, mt, 5))
        for w in range(int((5 + 9 * l) * tiheys)):
            i = r.uniform(2, 8)
            b, lv = np.array([np.interp(i, range(9), B[:, c]) for c in range(3)]), r.uniform(.25, .85) * min(1.0, .4 + l * .5)
            g, d = np.linspace(0, 1, 7), r.normal(0, .30, 3) * [1, 1, 0] + e * .18
            T_ = b + d * (lv * np.sqrt(g))[:, None] * .8 - np.array([0, 0, 1.0]) * (lv * g ** 1.3)[:, None]
            osat.append(Q.putki("vitsa", T_, .0016, mt, 3))
            q = r.uniform(.12, 1.0, int(26 * lv) + 5)
            L.append(np.stack([np.interp(q * 6, range(7), T_[:, c]) for c in range(3)], 1) + r.normal(0, .012, (len(q), 3)))
    V, F, K_ = _lehdet(np.concatenate(L), r, lehti)
    osat.append(Q.verkko("lehdet", V, F, ml, dict(k=K_)))
    return HM._liita(f"koivu{siemen}", osat)


def riippa(kohta, mt, ml, siemen=5, n=9, pit=.75, suunta=(1, 0)):
    """Koivun oksa kuvan reunassa kameran lähellä: kaari ja siitä riippuvat märät vitsat."""
    r, t = np.random.default_rng(siemen), np.linspace(0, 1, 12)
    e = np.array([*suunta, 0.0]) / np.hypot(*suunta)
    B = np.asarray(kohta, float) + e * (1.35 * t)[:, None] - np.array([0, 0, 1.0]) * (.34 * t ** 2)[:, None]
    osat, L, K0 = [Q.putki("riippaoksa", B, .006 * (1.2 - t), mt, 6)], [], []
    vitsa = N.aine("Koivun vitsa", (.052, .028, .018), .5) if H.TARKKA else mt             # vitsa on ohut ja punaruskea, vain runko on valkoinen
    for w in range(n):
        i = 1 + 10 * (w + r.random()) / n
        b, lv = np.array([np.interp(i, range(12), B[:, c]) for c in range(3)]), pit * r.uniform(.45, 1.0)
        g = np.linspace(0, 1, 9)
        T_ = b + (r.normal(0, .16, 3) * [1, 1, 0] + e * .10) * np.sqrt(g)[:, None] - np.array([0, 0, lv]) * (g ** 1.2)[:, None]
        osat.append(Q.putki("vitsa", T_, np.linspace(.0013, .0006, 9) if H.TARKKA else .0013, vitsa, 5))
        q = np.linspace(.10, 1, int(30 * lv) + 4) + r.normal(0, .01, int(30 * lv) + 4)
        K0.append(np.stack([np.interp(q * 8, range(9), T_[:, c]) for c in range(3)], 1))
        L.append(K0[-1] + r.normal(0, .004, (len(q), 3)))
    P = np.concatenate(L)
    V, F, K_ = _oikeat_lehdet(P, np.concatenate(K0), r, (.030, .046)) if H.TARKKA else _lehdet(P, r, (.030, .046))
    osat.append(Q.verkko("lehdet", V, F, ml, dict(k=K_), silea=H.TARKKA))
    return HM._liita(f"riippa{siemen}", osat)


def aurinkoon(x, y, H_, korkeus=11.0):
    """Onko puu ilta-auringon ja kuistin tai pihan välissä: silloin se jätetään pois. Aurinko matalalla on koko kesäkuvan valo; kun kuuset varjostivat sen, kohtaus oli harmaa."""
    e = np.array([-math.sin(KESAN_AURINKO), math.cos(KESAN_AURINKO)])
    t, q = x * e[0] + y * e[1], -x * e[1] + y * e[0]                                    # matka aurinkoa kohti, sivulle
    q = q * (1 if e[0] < 0 else -1) * -1
    return (t > 1.0) & (q > -8.0) & (q < 11.0) & (H_ + 1.0 > np.maximum(t - 12, 0) * math.tan(math.radians(korkeus)))


class Kesakoti:
    """Sama talo ja piha alkukesän iltana heti sateen jälkeen: matala aurinko järven yllä, ovi auki, kaikki ehjää."""
    def __init__(self, o, tippa=(), veto=.5, jarvi=True, takapuu=True, koivut=True, pisara=1.35, putoava=None, ruoho=dict(), aurinko=4.6, valotus=.95, taivas=.42):
        self.aurinko = HM.aamu(o, korkeus=11.0, aurinko=aurinko, suunta=KESAN_AURINKO, valotus=valotus, usva=1 / 5200.0, taivas=.46)
        DE._saada(bpy.context.scene.world, "nakyva", bpy.context.scene.world.node_tree.nodes["nakyva"].outputs[0].default_value * taivas)
        self.o, self.maa = o, Kesamaa()
        self.ta = TA.Talo(o, kesa=True, piha=False, luisu="poissa", auki=.865, oven_valo=0.0, tippa=tippa, tipan_valo=.35)
        Koti._ovi_ulospain(self)
        pis = [q for q in self.ta.isa.children if q.name.startswith("pisara")]
        o.joka(lambda t, i: [setattr(q, "hide_render", True) for q in pis])               # talo tekee renkaat ja roiskeen; itse pisara on terävä eikä liikkeen juova
        z = TA.KAT_Z1 - .110
        lento = math.sqrt(2 * (z - .010) / 9.81)
        Lahipisara(o, [q - lento for q in tippa if q > o.t0 + .1], tasainen([q - lento for q in tippa]) if tippa else (lambda t: 0.0), voima=lambda t: 2.6, koko=lambda t: pisara, paikka=(*TA.TIPPA_XY, z), vari=(1.0, .86, .66), putoava=putoava)
        self._eteinen()
        TA.Kaspaikka(o, self.ta.isa, veto=veto)
        m, at = m_nurmi(), lambda X, Y: dict(polku=self.maa.polku(X, Y))
        HM._ruudukko("nurmi_lahi", np.arange(-9, 9.05, .05), np.arange(-12, .3, .05), self.maa.maa, m, at)
        HM._ruudukko("nurmi_piha", np.arange(-46, 46.1, .4), np.arange(-26, 40.1, .4), self.maa.maa, m, at, (-8.6, 8.6, -11.6, -.1), lambda X, Y, Z: Z > self.maa.JZ - .3)
        HM._ruudukko("nurmi_kauka", np.arange(-160, 161, 2.5), np.arange(-60, 260, 2.5), self.maa.maa, m, at, (-45, 45, -25, 39), lambda X, Y, Z: Z > self.maa.JZ - .3)
        self.ruohoja = nurmi(self.maa, **ruoho)
        kaukoruoho(self.maa)
        mt, ml = m_tuohi(), m_lehti("Koivunlehti", (.050, .120, .012), (.130, .230, .030), .5, .22)
        self.mt, self.ml = mt, ml
        P = np.array([(-29.0, 8.6, .86), (-33.5, 11.5, .95), (-31.0, 5.6, .78), (-38, 9.0, 1.0), (-36, 15.5, .95), (8.6, 2.5, 1.1), (-7.5, 5, 1.2), (12, 7, 1.2)])      # niin kaukana, että koko puu latvoineen mahtuu kuvaan
        P = P[~aurinkoon(P[:, 0], P[:, 1], 8 * P[:, 2])]
        if koivut:
            RA.instanssit("Koivut", np.column_stack([P[:, 0], P[:, 1], self.maa.maa(P[:, 0], P[:, 1]) - .05]), P[:, 2], np.arange(len(P)) * 2.1, [koivu(3, 8.5, mt, ml, 1.7, (.040, .066)), koivu(8, 7.2, mt, ml, 1.7, (.040, .066))], .02)
        if jarvi:
            mv = m_vesi(o)
            HM._ruudukko("jarvi_lahi", np.arange(-160, 161, 4.0), np.arange(-170, 20, 4.0), self.maa.JZ, mv, lambda X, Y: {}, None, None)
            HM._ruudukko("jarvi_kauka", np.arange(-7200, 7201, 40.0), np.arange(-7200, 200, 40.0), self.maa.JZ - .02, mv, lambda X, Y: {}, (-158, 158, -168, 18))
            HM.rannat(self.maa)
        if takapuu:
            # samat kuuset samoilla paikoilla kuin talvipihalla (kotipiha.Koti): maahan asti tuuheat, nyt vihreinä. Mäntyjen paljaat rungot näyttivät kepeiltä, koska latvat jäivät kuvan ulkopuolelle.
            R = ME.kuuset(self.maa, alue=(-62, 46, 9, 62), tiheys=.075, siemen=6, vapaa=1.0, lisat=[(-12.5, 7, 12.5), (13.5, 6, 13), (17.0, 1.0, 10.5), (20.5, -6, 11)])
            d_ = np.hypot(R[:, 0] - 1.6, R[:, 1] + 2.7)
            ka = np.degrees(np.arctan2(R[:, 1] + 2.7, R[:, 0] - 1.6)) % 360                       # suunta kesäkuvan kamerasta (p14k): kaistale talon vasemmalla puolella
            R = R[~aurinkoon(R[:, 0], R[:, 1], R[:, 3]) & ~((ka > 150) & (ka < 178) & (d_ < 40))]
            R[:, 2] = self.maa.maa(R[:, 0], R[:, 1]) - .15
            ME.ei_pudotusta(o, self.maa, R, kesa=True)

    def _eteinen(self):
        """Avoimen oven takana oikea eteinen: lankkulattia, paneeliseinät ja perällä ikkuna, josta tulee iltavaloa."""
        for q in self.ta.isa.children:
            if q.name.startswith("eteinen"):
                q.hide_render = True
        isa, E, y1 = self.ta.isa, .95, 3.1
        pa, la = TA.m_puu("Eteisen paneeli", (.42, .36, .24), (.2, .13, .08), kulunut=.1, marka=0, lika=.05), TA.m_puu("Eteisen lattia", (.24, .125, .050), (.20, .11, .05), kulunut=.35, marka=0, lika=.1)
        g = TA.Laudat("eteisen_lattia", la, isa, .002, 51)
        for i in range(12):
            g.lisaa((-E + (i + .5) * 2 * E / 12, (.2 + y1) / 2, LAT - .012), (2 * E / 12 - .003, y1 - .2, .024))
        g.valmis()
        g = TA.Laudat("eteisen_seinat", pa, isa, .003, 52)
        for i in range(18):
            for sg in (-1, 1):
                g.lisaa((sg * (E + .01), .2 + (i + .5) * (y1 - .2) / 18, LAT + 1.25), (.02, (y1 - .2) / 18 - .003, 2.5))
        for i in range(12):
            x = -E + (i + .5) * 2 * E / 12
            for a, b in ((0, 1.0), (1.95, 2.5)) if abs(x) < .42 else ((0, 2.5),):
                g.lisaa((x, y1, LAT + (a + b) / 2), (2 * E / 12 - .003, .02, b - a))
        g.lisaa((0, (.2 + y1) / 2, LAT + 2.51), (2 * E, y1 - .2, .02))
        g.lisaa((0, y1 - .02, LAT + 1.475), (.035, .03, .95)).lisaa((0, y1 - .02, LAT + 1.55), (.84, .03, .035)).valmis()
        Q.laatikot("eteisen_ikkuna", [(0, y1 + .03, LAT + 1.475)], [(.92, .01, 1.0)], Q.m_valo("Eteisen ikkuna", (1.0, .86, .62), 2.6)).parent = isa
        bpy.data.objects["eteisen_ikkuna"].visible_glossy = False                             # muuten se kiiltää ovilevyssä usvana
        v = N.valo(self.o.s, (0, y1 - .08, LAT + 1.5), (0, 0, LAT + .6), 26, .8, (1.0, .82, .58), "Eteisen iltavalo")
        v.parent, v.visible_camera, v.visible_glossy = isa, False, False


# ---------- isän varjo ----------

VALO_SUUNTA = np.array([-.69, -.72, -.17])                                             # eteisen perältä oikealta oviaukon läpi avoimen ovilevyn sisäpintaan, lampun korkeudelta melkein vaakasuoraan: varjo on ihmisen mittainen ja seisoo pystyssä


def lyhyt_tukka(o, h):
    """Lyhyt tukka isän päässä, vain varjoa varten: soikio pään ympärillä, ei lippaa eikä reunaa."""
    n, m = 24, 12
    V = [(.096 * math.cos(a) * math.sin(q), .100 + .112 * math.sin(a), .004 + .104 * math.cos(a) * math.cos(q)) for a in np.linspace(-PI / 2, PI / 2, m + 1) for q in np.linspace(0, 2 * PI, n, endpoint=False)]
    F = [(a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b) for a in range(m) for b in range(n)]
    ob = Q.verkko("lyhyt_tukka", np.asarray(V) @ H.C.T, F, N.aine("Tukka varjoon", (.05, .05, .05), .9))

    def f(t, i):
        ob.location = h.P["head"][min(i, len(h.P["head"]) - 1)]
    o.joka(f)
    return ob


H.ILMEET.setdefault("tarkkana", [("eye-left-opened-up", .42), ("eye-right-opened-up", .42), ("eyebrows-left-inner-up", .22), ("eyebrows-right-inner-up", .22), ("mouth-compression", .22), ("mouth-corner-puller", .05)])      # sama kuin harju.py: silmät auki, suu kiinni


class IsanVarjo:
    """Oviaukosta lankeava lämmin valo ja siinä isän varjo avoimella ovella, hänen selkänsä takana.
    **Varjo syntyy niin kuin oikeasti** (Niko 27.12.2026: "miten jonkun henkilön varjo ilmestyy ovelle, jos valo tulee takaa ja se henkilö liikkuu eteenpäin"): lamppu on kaukana hänen takanaan (LAMPPU), ja hän kävelee tallenteen mukaan valosta poispäin ovea
    kohti, seinän takana, mihin kamera ei näe. Siksi varjo tulee oviaukon puolelta ensin isona, matalana ja pehmeänä, ja joka askeleella se nousee, pienenee ja terävöityy ihmisen kokoiseksi; jalkojen varjo jatkuu lattialla. Kun valo tulee suoraan takaa, kädet ovat
    varjossa kyljillä niin kuin seisovalla ihmisellä. **Mitään ei aseteta, litistetä eikä liikuteta itse:** viisto yhdensuuntainen valo jätti käden roikkumaan irralleen ("joku slerssi"), ja litistetty hahmo liukui oven poikki ("Slenderman").
    voima(t) = valon kirkkaus. het = askelten hetket (None = ei ketään, pelkkä valo). Tulon voi piirtää ilman Blenderiä: keho lampusta ovilevylle ja sieltä kameraan."""
    LEVY = np.array([-.461, -.537, LAT + 1.10])                                           # avoimen ovilevyn keskikohta
    SUUNTA = VALO_SUUNTA[:2] / math.hypot(*VALO_SUUNTA[:2])                                # sama suunta kuin muissa kesäkuvissa
    ETAISYYS, KALTEVUUS, SADE = 17.0, .17, .34                                              # lamppu levystä, sen korkeus matkaa kohti ja varjostimen säde
    SEISOO, KATSE = LEVY[:2] - SUUNTA * 1.45 + np.array([.0072, -.0069]), -.93            # puolitoista metriä levystä, seinän takana, kasvot ovelle päin; varjo osuu levyn keskelle. Hartiat ovat kuvassa oikean miehen levyiset

    def __init__(self, o, h, ta, voima, het=None):
        d = VALO_SUUNTA / np.linalg.norm(VALO_SUUNTA)
        isa = []
        if het:                                                                            # oikea ihminen tallenteesta: kävelee ovelle ja pysähtyy
            h2 = self.h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
            kannat = [8.88, 9.79, 10.75, 11.75, 12.70][-len(het):]                           # tallenteen kannat: neljä askelta ja viimeinen jalka viereen; 12,70-12,84 molemmat jalat ovat maassa (12,50 oli kesken askeleen)
            with K.ilman_nollakohtaa():
                e = AS.Tallenne(o, h2, lambda a, b: 0 * np.asarray(a, float) + LAT, "91_10", [*zip(het, kannat), (het[-1] + 30, 12.84)], self.SEISOO, self.KATSE, 12.80, peili=True, haara=lambda b: .08 * float(S_(b, 11.8, 12.4)))
            DE.nayttele(o, h2, e, .5, kangas=False)
            h2.osat.remove(h2.hius)
            h2.hius.hide_render = True
            h2.osat.append(lyhyt_tukka(o, h2))
            for q in h2.osat:
                for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                    setattr(q, a, False)
            isa = list(h2.osat)
        # valo: oveen ja lankuille se tulee aukon rajaamana, häneen ilman karmin varjoa. Kun isä kävelee, oven valo on oikea lamppu; muuten yhdensuuntainen
        a, a2, b = TA.OVI_L / 2 - .01, .80, LAT + TA.OVI_K + .62                       # aukko on vähän oviaukkoa leveämpi, jotta valo yltää ovilevyn ulkoreunaan asti
        V = [(x, .012, z) for x, z in ((-4, 0), (-a, 0), (-a, 6), (-4, 6), (a2, 0), (5, 0), (5, 6), (a2, 6), (-a, b), (a2, b), (-a, LAT), (a2, LAT))]
        self.aukko = Q.verkko("aukon_varjostin", V, [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 7, 2), (1, 4, 11, 10)], ta.tumma)
        for q in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(self.aukko, q, False)
        kohteet = [q for q in ta.isa.children_recursive if q.type == "MESH" and q.name.startswith(("kuisti", "ovi", "vuorilauta"))]
        self.valot = []
        for nimi, esteet, ottaa, k in (("Isän valo", [*isa, *h.osat, self.aukko], kohteet, 1.0), ("Isän valo häneen", list(h.osat), list(h.osat), .62)):
            v = N.valo(o.s, tuple(-d * 10), (0, 0, 0), 1, 1, (1.0, .60, .27), nimi)
            if het and nimi == "Isän valo":
                v.data.type = "POINT"
                v.data.shadow_soft_size = self.SADE
                v.location = (*(self.LEVY[:2] - self.SUUNTA * self.ETAISYYS), self.LEVY[2] + self.KALTEVUUS * self.ETAISYYS)
                k *= 4 * PI * self.ETAISYYS ** 2 * (1 + self.KALTEVUUS ** 2)                # sama kirkkaus ovella kuin yhdensuuntaisella valolla
            else:
                v.data.type = "SUN"
                v.data.angle = math.radians(3)
            v.visible_glossy = False
            v.light_linking.blocker_collection = self._kokoelma(nimi + ": varjostajat", esteet)
            v.light_linking.receiver_collection = self._kokoelma(nimi + ": kohteet", ottaa)
            self.valot.append((v, k))
        c = self._kokoelma("Ei isän varjoa", [*isa, self.aukko])
        for x in c.collection_objects:
            x.light_linking.link_state = "EXCLUDE"
        omat = [v for v, _ in self.valot]
        for q in o.s.objects:                                                             # muut valot eivät tiedä hänestä
            if q.type == "LIGHT" and q not in omat and q.light_linking.blocker_collection is None:
                q.light_linking.blocker_collection = c

        def f(t, i):
            for v, k in self.valot:
                v.data.energy = max(1e-5, k * float(voima(t)))
        o.joka(f)

    @staticmethod
    def _kokoelma(nimi, obs):
        c = bpy.data.collections.new(nimi)
        for q in obs:
            c.objects.link(q)
        return c


def keho_(P):
    """Maailman pisteet (n, 3) kehon akseleihin."""
    P = np.asarray(P, float)
    return np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)


# ---------- otokset ----------

YO_HUURU = .42                                                                          # yön hengityshuuru: tasainen usva, ei kimalletta (huuru.py)


def putoamisaika(z):
    return math.sqrt(2 * (RASTA[2] - .010 - z) / 9.81)


def p14(o):
    """Takauma alkaa siitä, missä kaunis musiikki alkaa: hiljaisuus ja tähdet, ja ensimmäisellä näppäyksellä pisara osuu kesään. Koko värimaailma vaihtuu yhdessä ruudussa. Kamera nousee lätäköstä samaan kuvaan, jossa talvi äsken oli: sama kuisti sateen jälkeen, matala aurinko, ovi auki. Vihreä maali, vuorilaudan auringonpyörät ja nimi ovat ehjiä, käspaikka elää ilmavirrassa. Hän istuu rapulla, sama mies samassa paidassa, ja räystäs tippuu yhä samassa sykkeessä."""
    ko = Kesakoti(o, tippa=[o.t0 + .5 / N.FPS] + lyonteja(o.t0 + .3, o.t1 + .6), veto=lambda t: .55 + .25 * math.sin((t - o.t0) * 1.1), jarvi=False, valotus=1.35, putoava=.45)
    h = mies(o, 2)
    e = kesalla(o, h)
    e.katso(keho((-2.5, -6.5, .9)), .6)
    e.katse(keho((-2.5, -6.5, .9)), .8)
    h.tuulessa((.6, 1.0), .10)
    DE.nayttele(o, h, e, .32)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .7})
    jarvesta(o, h, 30)
    riippa((3.05, -2.05, 2.30), ko.mt, ko.ml, 5, 9, .50, (-1, -.10))
    k, g, f = SAMA
    las = np.array([TA.TIPPA_XY[0], TA.TIPPA_XY[1], .0])
    y = lambda t: float(S_(t, o.t0 + .16, o.t0 + 1.55))
    ka = lambda t: float(M.pehmea(t, o.t0 + 1.0, o.t1 + 2.5))
    o.kamera(lambda t, i: (k + np.array([-.62, .80, -.02]) * ka(t), las + (g + np.array([-.62, -.10, -.17]) * ka(t) - las) * y(t), f), 4.0, lambda t, i: las * (1 - y(t)) + np.array([-.1, -1.2, 1.3]) * y(t), keinu=.12)


def p14y(o):
    """Keskirekisteri täyttyy: sama hetki eteisestä, ovesta ulos. Hän istuu portailla selin, liina liikkuu tuulessa, ja järvi on ilta-auringossa. Tästä samasta paikasta toinen katsoo häntä koodassa."""
    ko = Kesakoti(o, tippa=lyonteja(o.t0, o.t1 + .6), veto=lambda t: .55 + .30 * math.sin((t - o.t0) * .9), valotus=1.0, putoava=.45)
    h = mies(o, 1)
    e = kesalla(o, h)
    e.katso(keho((-2.5, -9.0, .8)), .45)
    h.tuulessa((.6, 1.0), .14)
    DE.nayttele(o, h, e, .32)
    IsanVarjo(o, h, ko.ta, lambda t: 1.6)
    u = lambda t: float(M.pehmea(t, o.t0 - 1.5, o.t1 + 1.5))
    P = o.sile(h.P["head"], .8)
    o.kamera(lambda t, i: (np.array([.74, 2.25 - .65 * u(t), LAT + 1.36]), np.array([-.02, -.55, LAT + .98 - .02 * u(t)]), 29), 5.0, lambda t, i: P[min(i, len(P) - 1)], keinu=.10)


KESAN_ISTUMA = ("13_04", 5.0, 6.5)                                                      # hän istuu jalat haarallaan, kyynärvarret reisillä ja kädet rentoina: oikea ihminen lepää. 13_05:n käsivarret riippuivat ilmassa polvien edessä ja huojuivat (Niko, katselu 12: "kädet ei lepää jaloilla niin kuin rennosti")
LEPO = 5.6                                                                             # tallenteen hetki, jossa kädet lepäävät: siihen ne jäävät koko kohtauksen ajaksi
VAIPUU, SUORANA = 6.55, 6.84                                                           # sama tallenne eteenpäin: selkä suoristuu puolessa sekunnissa = hän hätkähtää
OIKAISU = 21                                                                           # näin paljon pystymmässä hänen vartalonsa on kuin tallenteen ihmisellä: rapuilla polvet ovat ylempänä kuin jakkaralla
KESAN_KADET = {"L": ((55.7, 50.4, -9.3, -26.2), (44.4, 71.7, -1.8, -27.6), 28), "R": ((51.6, 57.1, -4.2, -31.9), (51.9, 71.0, -0.5, -33.5), 21)}      # askel.kasivarret_lepaamaan: pienin muutos tallenteeseen, jolla kyynärvarret ja kädet lepäävät hänen jaloillaan (1-2 mm housujen oikeasta pinnasta)


def istuman_kartta():
    """[(musiikin hetki, tallenteen hetki)]: hän istuu tallenteen omassa vauhdissa edestakaisin samaa lepäävää pätkää, vaipuu muistoonsa, kun isä on ovella, ja havahtuu suoraksi sillä hetkellä, kun maailma vaihtuu talveksi (p14b)."""
    a, b = KESAN_ISTUMA[1:]
    t, k, L = T("syke") - 1, 0, []
    while t < T("syke_aalto") - 1.5:
        L.append((t, (a, b)[k % 2]))
        t += (2.1, 2.6, 1.9, 2.9)[k % 4]
        k += 1
    oh, va = T("syke_ohenee"), T("syke_viimeinen_aani")
    L += [(T("syke_aalto") - .2, a + .4), (T("syke_leimahdus") + .3, VAIPUU - .15), (oh + .12, VAIPUU), (oh + .50, SUORANA), (oh + 1.25, SUORANA + .01), (oh + 2.6, VAIPUU + .12), (oh + 4.8, VAIPUU), (va + 3, a + .3)]
    return L


def _istuma(o, h, kartta):
    e = AS.istuva(o, h, KESAN_ISTUMA[0], kartta, ISTUU, 0.0, LAT, LAT - 2 * TA.NOUSU, kohta=LEPO)
    k = e.P()["foot.L"] + [0, 0, .058]                                                      # vasen kenkä kuusi senttiä eteenpäin: kanta oli ylemmän rapun sisällä
    e._kaksi("upperleg01.L", "lowerleg01.L", "foot.L", ["upperleg01.L", "upperleg02.L"], ["lowerleg01.L", "lowerleg02.L"], [], k, np.ones(e.n), e.G["upperleg01.L"] @ np.array([0, 0, 1.0]))
    AS.oikaise(e, OIKAISU)
    AS.rennot_hartiat(e, h)
    return AS.kasivarret_lepaamaan(e, KESAN_KADET)


def kesalla(o, h, kaanny=None):
    """Hän istuu kuistin reunalla, jalat toisella rapulla: asento ja elo ovat oikean ihmisen tallenteesta, hartiat alhaalla ja kyynärvarret reisillä. Kädet lepäävät paikallaan, vaikka hartiat elävät, hän säpsähtää tai kääntyy katsomaan ovea.
    Sama musiikin hetki antaa aina saman asennon, joten se jatkuu leikkausten yli, myös kesästä talveen. kaanny(e) = vartalon käännös, joka tehdään ennen kuin kädet jäävät reisille."""
    e = _istuma(o, h, istuman_kartta())
    if kaanny:
        kaanny(e)
    return AS.kadet_lepaavat(e, _istuma(AS.hetkessa(o.t[0]), h, [(o.t[0] - 1, LEPO), (o.t[0] + 1, LEPO)]))


# Kameran paikka hänen päästään: kesän viimeinen ja talven ensimmäinen kuva ovat sama kuva
SIVULTA = np.array([1.14, -1.55, .02])                                                 # hänen takaviistostaan: oviaukko ja käsi sen edessä


def p14k(o):
    """Dis ja D: hän istuu, ja oviaukosta tulee valo avoimelle ovelle hänen selkänsä taakse. Isän varjo tulee ovelle oviaukosta, askel näppäykseltä, ja jää seisomaan. Hän ei käänny: hän painuu muistoonsa, silmät sulkeutuvat ja suupieli nousee. Nopealla nousulla valo kasvaa, ja kun se katkeaa, maailma vaihtuu (p14b) täsmälleen samassa kuvassa."""
    hu, aa, le = T("syke_huokaus"), T("syke_aalto"), T("syke_leimahdus")
    ko = Kesakoti(o, tippa=lyonteja(o.t0, o.t1 + .6), veto=lambda t: .35 + .30 * float(S_(t, aa - .4, aa + .8)) + .5 * float(S_(t, le - .1, o.t1)), jarvi=False, takapuu=True, koivut=True, pisara=.62, valotus=1.15, putoava=.45)      # taustalla tuuheat kuuset ja koivut (Niko: "puut pitää tehdä hyvin, ei semmoisia keppejä")
    h = mies(o, 2)
    e = kesalla(o, h)
    e.katso(keho(ALAS), .45 * (1 - S_(o.t, aa - .2, aa + 1.2)))
    e.katse(keho(ALAS), 1.0)
    h.tuulessa((.6, 1.0), .10)
    DE.nayttele(o, h, e, .32)
    kii = lambda t: float(S_(t, aa + .10, aa + .85))
    import kooda
    kooda.luomet(h)                                                                       # suljettu luomi on poskea vaalea, ei tumma aukko
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .45 + .55 * kii(t), "ilo": .55 * kii(t), "kiinni": .96 * kii(t), "suru": .35 * float(1 - S_(t, aa - .5, aa + .5))}, raapays=False)
    s_ = lyonteja(hu - .5, aa - .2)
    het = s_[max(0, len(s_) - 5):]                                                        # viisi viimeistä näppäystä ennen aaltoa: neljä askelta ja viimeinen jalka viereen
    IsanVarjo(o, h, ko.ta, lambda t: OVEN_VALO(t) * (1 + .9 * float(S_(t, le, o.t1))), het)
    jarvesta(o, h, 34)
    istuva_kuva(o, h)


def istuva_kuva(o, h):
    """Yksi kuva kahdessa maailmassa: kesän viimeinen (p14k) ja talven ensimmäinen (p14b) jatkavat samaa kameran liikettä, joten leikkauksessa vaihtuu vain maailma. Talvessa kamera tulee lähemmäs: reaktio on kuvan asia."""
    hu, oh, va = T("syke_huokaus"), T("syke_ohenee"), T("syke_viimeinen_aani")
    k, g = KUVA_K
    P = o.sile(h.P["head"], .5)
    u = lambda t: float(M.pehmea(t, hu - 2, oh + 1.5))
    la = lambda t: float(M.pehmea(t, oh + .2, va + .6))
    pa = lambda i: P[min(i, len(P) - 1)]
    k0 = lambda t: k + np.array([-.16, .10, -.03]) * u(t)
    o.kamera(lambda t, i: (k0(t) + (pa(i) + np.array([.92, -1.22, .10]) - k0(t)) * .80 * la(t), g + (pa(i) + np.array([.16, .10, -.10]) - g) * .85 * la(t), 26.5 + 9 * la(t)), 4.0, lambda t, i: pa(i), keinu=.12)


KUVA_K = (np.array([1.62, -2.95, LAT + 1.12]), np.array([-.38, -.90, LAT + .80]))      # hän etuviistosta, ovilevy takana melkein kohtisuorassa
ALAS = (.45, -4.2, LAT + .35)                                                          # mihin hän katsoo keinuessaan: ruohoon portaiden edessä


def jarvesta(o, h, teho=34):
    """Järven pinnasta heijastuva iltavalo matalalta: kasvot näkyvät otsatukan alta."""
    v = DE.seuraa(o, h, (-1.5, -3.0, .75), (0, 0, .62), teho, 1.6, (1.0, .74, .50), "Järven heijaste")
    AL.vain(o, (v,), h.osat)
    v.visible_glossy = False
    return v


def OVEN_VALO(t):
    """Eteisen valon kirkkaus: syttyy pehmeästi, kun Dis alkaa."""
    return 4.8 * float(S_(t, T("syke_huokaus") - .2, T("syke_huokaus") + 1.8))


def _oven_edessa(o, h, maa):
    """Kesän viimeinen ja talven ensimmäinen kuva: sama ihminen samassa paikassa ja asennossa, kädet sivuilla, kasvot oveen."""
    return ME.seisoo(o, h, maa, PI, SEISOO, a=1.2 + .22 * (o.t0 - T("syke_leimahdus")), nop=.22, rauha=.9, syv=-.012)


KESKELLA = np.array([.12, .30, -.17])                                                  # kurotuksen kuvassa: pää vasemmalla, käsi ja oviaukko oikealla
KULMA = 34                                                                             # saman kuvan polttoväli


def p14b(o):
    """Paluu: sama kuva ja sama asento, mutta maailma on vaihtunut. Yö, lumi, ovi kiinni, isä poissa. Hän istuu yhä kuistin reunalla, silmät kiinni. Sitten hän havahtuu: silmät aukeavat, hän hätkähtää suoraksi (tallenteen oma liike), henki höyryää, ja katse hakee ovea, jossa isä äsken oli. Toivo valuu pois (Niko 27.12.2026: "miksei se voi vaan istua siinä ja sitten se muuttuu; se voisi havahtua, että hetkinen, mä oonkin todellisessa maailmassa")."""
    oh, va = T("syke_ohenee"), T("syke_viimeinen_aani")
    ko = Koti(o, kuu=.95, tippa=(), usva=1 / 2600.0)
    for q in [q for q in bpy.data.objects if q.name.startswith("riekale") and min(v.co.x for v in q.data.vertices) < -1.2]:      # kuistin nurkan lumi osui kuvassa hänen kämmeneensä ja näytti valkoiselta esineeltä kädessä: nurkka on jo sulanut
        for v in q.data.vertices:
            k = float(M.pehmea(v.co.y, -1.05, -.90))
            v.co.z = LAT + (v.co.z - LAT) * k - .012 * (1 - k)
    h = mies(o, 2)
    e = kesalla(o, h, lambda e: AS.kierra(e, math.radians(40) * S_(o.t, oh + 1.75, oh + 3.0) * (1 - .80 * S_(o.t, oh + 4.9, va + .3))))      # hän katsoo olkansa yli ovea ja kääntyy hitaasti takaisin
    alas = S_(o.t, oh + 4.9, va)
    ov = keho((.30, -.02, LAT + 1.40))
    kat = S_(o.t, oh + 1.6, oh + 2.7) * (1 - S_(o.t, oh + 4.9, va + .2))
    e.katso(keho((.30, -.02, LAT + .92)) * kat[:, None] + keho(ALAS) * (1 - kat)[:, None], .60 * kat + .55 * alas)                    # ovi on 158 astetta hänen takanaan: pää kääntyy olan yli niin pitkälle kuin istuva ihminen kääntyy
    e.katse(ov, .60 * S_(o.t, oh + 1.35, oh + 1.6) * (1 - alas))                              # silmät vain vähän päätä pidemmälle: äärimmilleen käännettynä näkyi pelkkä valkuainen
    DE.nayttele(o, h, e, .32)
    import kooda
    kooda.luomet(h)
    au = lambda t: float(S_(t, oh + .16, oh + .34))                                        # silmät aukeavat
    sa = lambda t: float(S_(t, oh + .16, oh + .45) * (1 - S_(t, oh + 2.8, oh + 5.0)))      # säpsähdys
    h.ilmeile(o.ruudut, o.t, lambda t: {"kiinni": .96 * (1 - au(t)), "hellyys": 1.0 - .85 * float(S_(t, oh + .3, oh + 1.2)), "ilo": .55 * (1 - au(t)), "tarkkana": 1.15 * sa(t), "toivo": .24 * float(S_(t, oh + 1.6, oh + 2.8) * (1 - S_(t, oh + 4.0, oh + 5.6))), "suru": .80 * float(S_(t, oh + 4.2, va))}, raapays=False)
    HU.Huuru(o, h, vali=2.7, voima=1.1, yo=YO_HUURU)
    a = DE.seuraa(o, h, (1.7, -2.6, 2.9), (0, 0, .80), 46, 1.2, (.50, .66, 1.0), "Kuutamo")          # kuu paistaa ylhäältä: vaakatasosta tullut valo jätti otsaan harmaan läiskän, kun hän katsoo ylös ovelle
    b = DE.seuraa(o, h, (-2.4, -1.6, 1.2), (0, 0, .7), 26, 1.4, (.46, .62, 1.0), "Lumen heijaste")
    AL.vain(o, (a, b), h.osat)
    N.valo(o.s, (-1.8, -3.6, 3.4), (.3, 0, LAT + 1.3), 130, 1.2, (.50, .66, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    istuva_kuva(o, h)


def p14d(o):
    """Viimeinen pitkä sävel yksin: hän on noussut ja seisoo oven edessä. Kasvot sivulta aivan läheltä, katse uudessa lukossa, ja silmissä palaa lukon punainen piste (Niko: "tää on äärettömän hyvä")."""
    va, ts = T("syke_viimeinen_aani"), o.t1
    ko = Koti(o, metsa=False, kuu=.95, tippa=(), usva=1 / 2600.0)
    h = mies(o, 2)
    tk = va + .42 * (ts - va)
    e = _oven_edessa(o, h, ko.maa)
    alh = np.ones(e.n)                                                                    # katse on jo lukossa
    nojaa(e, .05 * alh)
    ov, lu = keho((.05, .3, LAT + 1.45)), keho((.36, -.03, LAT + 1.34))                       # viimeisellä pitkällä sävelellä katse siirtyy uuteen lukkoon
    e.katso(ov * (1 - alh)[:, None] + lu * alh[:, None], .45)
    e.katse(ov * (1 - alh)[:, None] + lu * alh[:, None], .9)
    DE.nayttele(o, h, e, .12, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .72, "hellyys": .15})
    HU.Huuru(o, h, vali=2.7, voima=1.1, yo=YO_HUURU)
    a = DE.seuraa(o, h, (-1.6, -3.0, 2.6), (0, 0, 1.4), 22, 1.2, (.50, .66, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (2.8, -2.2, 2.0), (0, 0, 1.5), 44, 1.2, (.46, .62, 1.0), "Lumen heijaste")
    AL.vain(o, (a, b), h.osat)
    t_ = N.valo(o.s, (-1.8, -3.6, 3.4), (.3, 0, LAT + 1.3), 130, 1.2, (.50, .66, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    P = o.sile(h.P["head"], .5)
    lahi = lambda t: .72 + .28 * float(M.pehmea(t, va - .8, ts - .15 * (ts - va)))         # kuva alkaa jo läheltä: nousu portailta jää leikkauksen taakse
    o.joka(lambda t, i: setattr(b.data, "energy", 13 + 31 * lahi(t)))                          # selkä jää hämärään, kasvot saavat lumen valon
    o.kamera(lambda t, i: (P[min(i, len(P) - 1)] + SIVULTA * (1 - lahi(t)) + np.array([.94, -.34, .02]) * lahi(t), P[min(i, len(P) - 1)] + KESKELLA * (1 - lahi(t)) + np.array([0, .05, .055]) * lahi(t), KULMA + (52 - KULMA) * lahi(t)), 3.2, lambda t, i: h.P["eye.R"][min(i, len(h.P["eye.R"]) - 1)], keinu=.12)
    Silmakipina(o, h, (.375, -.03, LAT + 1.30), lambda t: 4.5 * float(S_(t, tk + .7, tk + 2.0)))


class Silmakipina:
    """Lukon merkkivalo silmien kiillossa: piste on sarveiskalvolla täsmälleen siinä, mistä lampun kuva heijastuisi kameraan. Itse heijastus jäisi kuvassa alle kuvapisteen kokoiseksi."""
    def __init__(self, o, h, valo, voima, koko=.00042, vari=(1.0, .05, .03)):
        self.o, self.h, self.valo, self.voima = o, h, np.asarray(valo, float), voima
        c = H.C @ h.luut["eye.L"]["paa"]
        V = np.array([q.co for q in next(q for q in h.osat if q.name.endswith("silmat")).data.vertices]) - c
        V = V[np.linalg.norm(V, axis=1) < .022]
        self.r = float(-V[:, 1].min()) if len(V) else .0145                               # silmän keskeltä sarveiskalvon etupintaan
        self.m, self.ob = Q.m_valo("Silmäkipinä", vari, 0), []
        for _ in "LR":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=koko)
            q = bpy.context.object
            q.data.materials.append(self.m)
            q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
            self.ob.append(q)
        o.joka(self.paivita)

    def paivita(self, t, i):
        DE._saada(self.m, "teho", float(self.voima(t)))
        yks = lambda v: v / np.linalg.norm(v)
        for q, p in zip(self.ob, "LR"):
            P = self.h.P[f"eye.{p}"]
            j = min(i, len(P) - 1)
            n = yks(yks(self.o.kP[min(i, len(self.o.kP) - 1)] - P[j]) + yks(self.valo - P[j]))
            q.location = tuple(P[j] + n * (self.r + .0002))
            q.hide_render = self.voima(t) < .01


def harveneva(het):
    """Pisara täyttyy yhä hitaammin: väli irtoamisten välillä kasvaa näppäyksen kerrallaan (1, 2, 3, ...). Viimeinen ei enää irtoa. Palauttaa (irtoamiset, viimeisen täyttymisen alku)."""
    i, v, irti = 0, 1, []
    while i < len(het) - 4:
        irti.append(i)
        i, v = i + v, v + 1
    return irti


def p14c(o):
    """Pelkkä syke: jääpuikon kärki aivan läheltä. Jokainen näppäys pudottaa pisaran, ja uusi täyttyy sen paikalle. Näppäykset harvenevat; viimeinen pisara jää roikkumaan ja värähtää. Sen takana epäterävänä hän seisoo ovella, painaa päänsä ja nostaa nyrkit. Kooda alkaa lyönnistä."""
    k = T("kooda")
    het = lyonteja(o.t0 + .15, k - .2)
    irti = [het[q] for q in harveneva(het)]
    seur = lambda t: next((q for q in irti if q > t), k + 1.2)
    edel = lambda t: next((q for q in reversed(irti) if q <= t), o.t0 - 1.0)
    taysi = lambda t: .10 + .90 * float(np.clip((t - edel(t) - .05) / max(seur(t) - edel(t) - .12, .2), 0, 1)) ** .75      # täyttyy tasaisesti ja on täynnä juuri ennen seuraavaa näppäystä
    vire = lambda t: sum(.09 * math.exp(-(t - q) / .13) * math.cos((t - q) * 36) for q in het if 0 <= t - q < .8)
    ko = Koti(o, metsa=False, jarvi=False, kuu=1.05, tippa=())
    o.valotus += .45
    h = mies(o, 1)
    e = _oven_edessa(o, h, ko.maa)                                                       # hän seisoo samassa kohdassa kuin edellisessä kuvassa, kasvot oveen
    nojaa(e, .06 - .02 * S_(o.t, o.t0 + .5 * (k - o.t0), k))
    ylos = S_(o.t, o.t0 + .44 * (k - o.t0), o.t0 + .74 * (k - o.t0))
    for p, x, z, w, v in (("R", .268, 1.55, ylos, .27), ("L", -.27, 1.57, S_(o.t, o.t0 + .62 * (k - o.t0), o.t0 + .88 * (k - o.t0)), .23)):      # nyrkit jäävät koholle samaan asentoon, josta kooda.k01 lyö
        hakkaa_nyrkilla(e, p, x, z, [k], w, v)
    DE.nayttele(o, h, e, lambda t: .3 + .65 * float(S_(t, o.t0 + .40 * (k - o.t0), o.t0 + .62 * (k - o.t0))), kangas=False)
    a = DE.seuraa(o, h, (2.2, -3.0, 2.4), (0, 0, 1.4), 70, 1.2, (.50, .66, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (2.3, .10, 1.9), (0, 0, 1.5), 28, .7, (.50, .66, 1.0), "Kuun reuna")
    AL.vain(o, (a, b), h.osat)
    N.valo(o.s, (2.6, -3.8, 3.2), (.1, 0, LAT + 1.4), 70, 1.0, (.50, .66, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    jaapuikko(RASTA)
    Lahipisara(o, irti, taysi, vire, r=.0058, vesi=True, putoava=.35)
    su = np.array([.84, -.54, -.02])
    kii = N.valo(o.s, tuple(RASTA + np.array([.50, .10, .42])), tuple(RASTA), 1.1, .16, (.80, .90, 1.0), "Kuun kiilto pisarassa")      # yksi kiiltopiste, niin kuin kuu tekee
    kii.visible_diffuse = False
    c = RASTA + [0, 0, -.012]
    et = lambda t: .46 - .20 * float(np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)) ** 1.15           # kamera lähestyy tasaisesti koko otoksen
    o.kamera(lambda t, i: (c + su * et(t), c + np.array([.026, .050, -.056]) * et(t) / .50, 42), 3.2, lambda t, i: c, keinu=.03)
    o.joka(lambda t, i: setattr(o.kam.data.dof, "aperture_fstop", 3.2 * (.46 / et(t)) ** 1.35))      # tausta ei sumene lisää, kun tarkennus tulee lähelle


def jaapuikko(p, pituus=.17, seed=4):
    """Räystään jääpuikko lähikuvaan: kirkasta jäätä, vähän epätasainen, kärki täsmälleen siinä, mistä pisara roikkuu."""
    r = np.random.default_rng(seed)
    z = np.linspace(0, 1, 40)
    x = M.gauss(r.normal(0, 1, 40), 1.6)
    prof = [(.0002, -.0004)] + [(.0021 + .0125 * q ** 1.25 + .0009 * u * q ** .5, pituus * q) for q, u in zip(z, x)]
    m, s, ul = uusi("Puikon jaa")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    s.t.links.new(s.n("ShaderNodeBsdfGlass", {"Color": (.90, .95, .98), "Roughness": .06, "IOR": 1.31, "Normal": s.kuoppa(s.kohina(P, 90, 3, .6), .25, .001)}).outputs[0], ul.inputs[0])
    ob = PY.sorvi("lahipuikko", prof, m, 48)
    ob.rotation_euler, ob.location = (PI / 2, 0, 0), tuple(np.asarray(p) + [0, 0, .001])
    ob.visible_shadow = False
    return ob


LISTA = [("p14", T("syke"), p14),
         ("p14y", T("syke_keski"), p14y),
         ("p14k", T("syke_huokaus"), p14k),
         ("p14b", T("syke_ohenee"), p14b),
         ("p14d", T("syke_viimeinen_aani"), p14d),
         ("p14c", T("syke_yksin"), p14c)]
