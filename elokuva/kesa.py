"""Syke: talviyön pisara, kesämuisto ja osan hiljaisin kohta (syke - kooda). Otokset ajetaan jaksona ELOKUVA=koti.
Elokuvan sydän: hän muistaa paikan ehjänä, ja siitä raivo saa syyn. Kesä ja talvi ovat sama kuisti, sama mies ja sama pisara; vain valo, maali ja ovi vaihtuvat.
Isää ei näytetä: vain hänen varjonsa, joka tulee oviaukosta valon mukana, niin kuin se tulee uudestaan koodan lopussa."""
import ranta as RA
from kotipiha import *
from solmut import uusi

Q = PY.Q
SAMA = (np.array([2.15, -4.0, 1.55]), np.array([.62, -.6, 1.30]), 33)                   # talven ja kesän yhteinen kuvakulma
RASTA = np.array([TA.TIPPA_XY[0], TA.TIPPA_XY[1], TA.KAT_Z1 - .160])                      # jääpuikon kärki, josta pisarat lähtevät
KESAN_AURINKO = math.radians(118)                                                       # matala ilta-aurinko järven yllä vasemmalla: kulma kuten harju_maa.aamu
ISTUU = (-.30, -1.13)                                                                  # missä hän istuu kesällä: kuistin reunalla, jalat ylimmällä rapulla
OVELLA = (.0, -1.0)                                                                   # missä hän seisoo, kun käsi jää ilmaan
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

    def __init__(self, o, irti, taysi, vire=lambda t: 0.0, voima=lambda t: 1.0, jaa=lambda t: 0.0, koko=lambda t: 1.0, r=.0062, paikka=RASTA, maa=0.0, vari=(.70, .84, 1.0), putoava=None, kide=None):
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
        self.m = m
        tark = lambda p: p if kide is None else [(max(float(a), .0002), float(b)) for a, b in zip(*(M.pchip(np.arange(len(p)), [q[c] for q in p], np.linspace(0, len(p) - 1, 60)) for c in (0, 1)))]      # lähikuvassa sileä ääriviiva
        self.roikkuu, self.putoaa = PY.sorvi("roikkuva pisara", tark(self.PROFIILI), m, 28 if kide is None else 64), PY.sorvi("putoava pisara", tark(self.PUTOAA), m if putoava is None else self._silea(putoava, vari), 28 if kide is None else 64)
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


def koivu(siemen, H_, mt, ml, tiheys=1.0):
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
    V, F, K_ = _lehdet(np.concatenate(L), r)
    osat.append(Q.verkko("lehdet", V, F, ml, dict(k=K_)))
    return HM._liita(f"koivu{siemen}", osat)


def riippa(kohta, mt, ml, siemen=5, n=9, pit=.75, suunta=(1, 0)):
    """Koivun oksa kuvan reunassa kameran lähellä: kaari ja siitä riippuvat märät vitsat."""
    r, t = np.random.default_rng(siemen), np.linspace(0, 1, 12)
    e = np.array([*suunta, 0.0]) / np.hypot(*suunta)
    B = np.asarray(kohta, float) + e * (1.35 * t)[:, None] - np.array([0, 0, 1.0]) * (.34 * t ** 2)[:, None]
    osat, L = [Q.putki("riippaoksa", B, .006 * (1.2 - t), mt, 6)], []
    for w in range(n):
        i = 1 + 10 * (w + r.random()) / n
        b, lv = np.array([np.interp(i, range(12), B[:, c]) for c in range(3)]), pit * r.uniform(.45, 1.0)
        g = np.linspace(0, 1, 9)
        T_ = b + (r.normal(0, .16, 3) * [1, 1, 0] + e * .10) * np.sqrt(g)[:, None] - np.array([0, 0, lv]) * (g ** 1.2)[:, None]
        osat.append(Q.putki("vitsa", T_, .0013, mt, 5))
        q = np.linspace(.10, 1, int(30 * lv) + 4) + r.normal(0, .01, int(30 * lv) + 4)
        L.append(np.stack([np.interp(q * 8, range(9), T_[:, c]) for c in range(3)], 1) + r.normal(0, .004, (len(q), 3)))
    P = np.concatenate(L)
    V, F, K_ = _lehdet(P, r, (.030, .046))
    osat.append(Q.verkko("lehdet", V, F, ml, dict(k=K_)))
    return HM._liita(f"riippa{siemen}", osat)


class Kesakoti:
    """Sama talo ja piha alkukesän iltana heti sateen jälkeen: matala aurinko järven yllä, ovi auki, kaikki ehjää."""
    def __init__(self, o, tippa=(), veto=.5, jarvi=True, takapuu=True, pisara=1.35, putoava=None, ruoho=dict(), aurinko=4.6, valotus=.95, taivas=.42):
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
        P = np.array([q for q in ((-9.5, -7.6, 1.0), (-14.5, -4.5, 1.15), (-19, -10.0, .9), (-24, -3.5, 1.2), (-31, -8, 1.1), (8.6, 2.5, 1.1), (-7.5, 5, 1.2), (12, 7, 1.2))])
        RA.instanssit("Koivut", np.column_stack([P[:, 0], P[:, 1], self.maa.maa(P[:, 0], P[:, 1]) - .05]), P[:, 2], np.arange(len(P)) * 2.1, [koivu(3, 8.5, mt, ml), koivu(8, 7.2, mt, ml)], .02)
        if jarvi:
            mv = m_vesi(o)
            HM._ruudukko("jarvi_lahi", np.arange(-160, 161, 4.0), np.arange(-170, 20, 4.0), self.maa.JZ, mv, lambda X, Y: {}, None, None)
            HM._ruudukko("jarvi_kauka", np.arange(-7200, 7201, 40.0), np.arange(-7200, 200, 40.0), self.maa.JZ - .02, mv, lambda X, Y: {}, (-158, 158, -168, 18))
            HM.rannat(self.maa)
        if takapuu:
            R = HM.mannyt(self.maa, alue=(-60, 46, 11, 60), tiheys=.022, siemen=5, vapaa=1.5, lisat=[(-27, 6, .9), (-34, 3, 1.0), (-39, 8, .95), (-22, 11, 1.0)])
            HM.istuta(R, harva=2)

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

VALO_SUUNTA = np.array([-.72, -.69, -.56])                                             # eteisen perältä oviaukon läpi avoimen ovilevyn sisäpintaan: siinä varjo seisoo pystyssä


class IsanVarjo:
    """Oviaukosta lankeava lämmin valo ja siinä ihmisen varjo avoimella ovella, hänen selkänsä takana: pystyssä, ihmisen kokoinen. Ihminen kävelee eteisessä valon suuntaa pitkin kynnykselle oikein askelin; kamera ei näe häntä, valo näkee.
    Siksi varjo ei liu'u sivulta, vaan nousee paikallaan ja tarkentuu sitä mukaa kuin hän tulee lähemmäs.
    voima(t) = valon kirkkaus. het = askelten hetket (None = ei ketään, pelkkä valo), kasi(n) 0..1 = vasen käsi ojentuu niin, että sen varjo laskeutuu pisteeseen olka (maailma, ovilevyllä istujan hartian takana)."""
    SEISOO = (-.02, -.03)

    def __init__(self, o, h, ta, voima, het=None, kasi=None, olka=None, matka=1.9):
        d = VALO_SUUNTA / np.linalg.norm(VALO_SUUNTA)
        isa, haja = [], lambda t: math.radians(3)
        if het:
            h2 = self.h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
            lat = type("M", (), dict(uppo=0.0, __call__=lambda s_, a, b: 0 * np.asarray(a, float) + LAT))()
            n, c = len(het) - 1, np.array(self.SEISOO)
            v_ = d[:2] / np.hypot(*d[:2])
            su = math.atan2(v_[0], -v_[1])
            A = AS.askeleet(c - v_ * matka, su, [(*(c - v_ * matka * (1 - (j + 1) / n)), su) for j in range(n)] + [(*c, su)], het)
            e = AS.Askellus(o, h2, lat, A, a=3.4, nop=.2, rauha=.9, kumara=.04, kadet=.4)
            k_ = S_(np.asarray(kasi), .0, .8)
            nojaa(e, .10 * k_, su=su)
            e.kadet_irti("LR", 1.0)
            olk = AS.MAAILMA(e.P()["upperarm01.L"])[-1]
            koh = olka - d * float((olka - olk) @ d)                                     # varjon paikkaan osuvalla valonsäteellä se kohta, johon käsi yltää
            M.VIESTIT.append(f"ISÄN KÄSI: matka olasta {np.linalg.norm(koh - olk):.2f} m")
            nosto = (1 - np.asarray(kasi))[:, None] * [.0, .0, .22]                       # käsi tulee ylhäältä ja laskeutuu
            so = keho_(koh - olk)
            e.ote("L", "kammen", keho_(koh + nosto), (0, 1.0, 0), 0.0, S_(np.asarray(kasi), .0, .55), kourat=.22, sormet=(so[0], 0, so[2]))
            DE.nayttele(o, h2, e, .3, kangas=False)
            for q in h2.osat:
                for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                    setattr(q, a, False)
            isa, haja = list(h2.osat), lambda t: math.radians(7.0 - 4.6 * float(S_(t, het[0], het[-1] + .6)))
        # valo: yhdensuuntainen. Oveen ja lankuille se tulee aukon rajaamana, häneen ilman karmin varjoa, jotta käsi hartialla näkyy
        a, a2, b = TA.OVI_L / 2 - .01, .80, LAT + TA.OVI_K + .62                       # aukko on vähän oviaukkoa leveämpi, jotta valo yltää ovilevyn ulkoreunaan ja varjon käteen asti
        V = [(x, .012, z) for x, z in ((-4, 0), (-a, 0), (-a, 6), (-4, 6), (a2, 0), (5, 0), (5, 6), (a2, 6), (-a, b), (a2, b), (-a, LAT), (a2, LAT))]
        self.aukko = Q.verkko("aukon_varjostin", V, [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 7, 2), (1, 4, 11, 10)], ta.tumma)
        for q in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(self.aukko, q, False)
        kohteet = [q for q in ta.isa.children_recursive if q.type == "MESH" and q.name.startswith(("kuisti", "ovi", "vuorilauta"))]
        self.valot = []
        for nimi, esteet, ottaa in (("Isän valo", [*isa, *h.osat, self.aukko], kohteet), ("Isän valo häneen", [*isa, *h.osat], list(h.osat))):
            v = N.valo(o.s, tuple(-d * 10), (0, 0, 0), 1, 1, (1.0, .60, .27), nimi)
            v.data.type = "SUN"
            v.visible_glossy = False
            v.light_linking.blocker_collection = self._kokoelma(nimi + ": varjostajat", esteet)
            v.light_linking.receiver_collection = self._kokoelma(nimi + ": kohteet", ottaa)
            self.valot.append(v)
        c = self._kokoelma("Ei isän varjoa", [*isa, self.aukko])
        for x in c.collection_objects:
            x.light_linking.link_state = "EXCLUDE"
        for q in o.s.objects:                                                             # muut valot eivät tiedä hänestä
            if q.type == "LIGHT" and q not in self.valot and q.light_linking.blocker_collection is None:
                q.light_linking.blocker_collection = c

        def f(t, i):
            for v, k in zip(self.valot, (1.0, .62)):
                v.data.energy, v.data.angle = max(1e-5, k * float(voima(t))), float(haja(t))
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

def putoamisaika(z):
    return math.sqrt(2 * (RASTA[2] - .010 - z) / 9.81)


def p13(o):
    """Syke: mustasta erottuu pisara jääpuikon kärjessä. Jokaisella näppäyksellä yksi irtoaa. Kamera laskeutuu ja peruuttaa, ja näkyviin tulee, missä ollaan: hän istuu suljettua ovea vasten, epäterävänä. Viulujen linjalla terävyys löytää hänet. Viimeinen pisara putoaa, ja kamera seuraa sitä alas."""
    vika = o.t1 - putoamisaika(0)                                                      # viimeinen osuu maahan samassa ruudussa, jossa kesä alkaa
    irti = [q for q in lyonteja(o.t0 - 1, vika - .30)] + [vika]
    tl = T("syke_linja")
    ko = Koti(o, metsa=False, jarvi=False, kuu=1.15, tippa=())
    o.valotus += .50                                                                    # yö näkyy puhelimellakin
    h = mies(o, 2)
    e = istuu(o, h, (.20, -.25), -.10, {"L": (.36, -.92, LAT), "R": (.02, -.78, LAT)}, selka=(-.30, .24))
    e.katso(keho((.7, -2.2, LAT + .1)), .55)
    DE.nayttele(o, h, e, KASI[2], kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .7})
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    a_ = DE.seuraa(o, h, (2.6, -3.4, 2.4), (0, 0, .5), 74, 1.2, (.48, .64, 1.0), "Kuutamo")
    b_ = DE.seuraa(o, h, (-2.2, -1.0, 1.35), (0, 0, .62), 58, .7, (.46, .62, 1.0), "Kuun reuna")
    AL.vain(o, (a_, b_), h.osat)
    t_ = N.valo(o.s, (-2.4, -4.2, 4.2), (.2, 0, LAT + 1.0), 185, 1.4, (.48, .64, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    auki = lambda t: float(S_(t, o.t0 - .2, o.t0 + 1.3))
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 2.6 * (1 - auki(t))))
    k0, g0 = RASTA + [.13, -.52, -.055], RASTA + [.0, .0, -.040]
    k1, g1, f = SAMA
    las = np.array([RASTA[0], RASTA[1], .06])
    w = lambda t: float(M.pehmea(t, irti[1] if len(irti) > 1 else o.t0, tl + .55 * (o.t1 - tl)))
    Lahipisara(o, irti, tasainen(irti), voima=lambda t: 1.15 + 4.0 * w(t), koko=lambda t: 1 + .55 * w(t), r=.0060, putoava=1.5)      # kamera loittonee: pisara erottuu silti joka näppäyksellä
    sy, al = lambda t: float(S_(t, tl - .2, tl + 1.3)), lambda t: float(S_(t, vika + .10, o.t1 + .04))

    def kam(t, i):
        u = w(t)
        g = g0 + (g1 - g0) * S_(u, .0, .72)
        return k0 + (k1 - k0) * [u, u, S_(u, 0, .8)], g + (las - g) * al(t), f

    def tarkka(t, i):
        p = RASTA + [0, 0, -.02]
        return (p * (1 - sy(t)) + np.array([.2, -.35, 1.25]) * sy(t)) * (1 - al(t)) + las * al(t)
    o.kamera(kam, 2.4, tarkka, keinu=.12)


def p14(o):
    """Pisara osuu kesään, ja koko värimaailma vaihtuu yhdessä ruudussa. Kamera nousee lätäköstä samaan kuvaan, jossa talvi äsken oli: sama kuisti sateen jälkeen, matala aurinko, ovi auki. Vihreä maali, vuorilaudan auringonpyörät ja nimi ovat ehjiä, käspaikka elää ilmavirrassa. Hän istuu rapulla, sama mies samassa paidassa, ja räystäs tippuu yhä samassa sykkeessä."""
    ko = Kesakoti(o, tippa=[o.t0 + .5 / N.FPS] + lyonteja(o.t0 + .3, o.t1 + .6), veto=lambda t: .55 + .25 * math.sin((t - o.t0) * 1.1), jarvi=False, valotus=1.35, putoava=.45)
    h = mies(o, 2)
    e = kesalla(o, h, 0.0 * o.t)
    e.katso(keho((-2.5, -6.5, .9)), .6)
    e.katse(keho((-2.5, -6.5, .9)), .8)
    h.tuulessa((.6, 1.0), .10)
    DE.nayttele(o, h, e, KASI[2], kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .7})
    jarvesta(o, h, 30)
    riippa((3.05, -2.05, 2.30), ko.mt, ko.ml, 5, 9, .50, (-1, -.10))
    k, g, f = SAMA
    las = np.array([TA.TIPPA_XY[0], TA.TIPPA_XY[1], .0])
    y = lambda t: float(S_(t, o.t0 + .16, o.t0 + 1.55))
    ka = lambda t: float(M.pehmea(t, o.t0 + 1.0, o.t1 + 1.5))
    o.kamera(lambda t, i: (k + np.array([-.55, .75, -.02]) * ka(t), las + (g + np.array([-.42, 0, .0]) * ka(t) - las) * y(t), f), 4.0, lambda t, i: las * (1 - y(t)) + np.array([-.1, -1.2, 1.3]) * y(t), keinu=.12)


def kesalla(o, h, keinu):
    """Hän istuu kesäisen kuistin reunalla, jalat ylimmällä rapulla."""
    x, y = ISTUU
    z = LAT - TA.NOUSU
    return istuu(o, h, ISTUU, 0.0, {"L": (x + .15, y - .43, z), "R": (x - .14, y - .41, z)}, selka=(-.10, .16), keinu=keinu)


def keinunta(o, a, b):
    """Itkuvirren keinunta: Dis eteen, D taakse, kaksi sykkeen lyöntiä kullekin sävelelle. Palauttaa (-1..1) joka ruudulle."""
    s = np.array(lyonteja(a - .4, b))
    askel = 2 * float(np.median(np.diff(s))) if len(s) > 1 else .11 * (b - a)
    het = np.arange(T("syke_huokaus") - 2 * askel, b + askel, askel)
    k = sum((2 if j % 2 == 0 else -2) * S_(o.t, q - .12 * askel, q + .92 * askel) for j, q in enumerate(het)) - 1.0
    return M.gauss(k, .10 * askel * N.FPS)


# Kameran paikka hänen päästään: kesän viimeinen ja talven ensimmäinen kuva ovat sama kuva
SIVULTA = np.array([1.14, -1.55, .02])                                                 # hänen takaviistostaan: oviaukko ja käsi sen edessä


def istunta(o, h):
    """Kesän istuma-asento keinuntoineen: sama hetki antaa saman asennon, joten se jatkuu leikkauksen yli."""
    hu, aa, le = T("syke_huokaus"), T("syke_aalto"), T("syke_leimahdus")
    hil = 1 - .72 * S_(o.t, aa - .2, aa + 1.6)                                            # käden alla keinunta tyyntyy
    return kesalla(o, h, .035 + .085 * keinunta(o, hu, le) * hil + .26 * S_(o.t, le - .02, le + .30))


def p14k(o):
    """Dis ja D: hän keinuu hiljaa, sävel eteen, sävel taakse, niin kuin itkuvirren laulaja. Oviaukosta tulee valo avoimelle ovelle hänen selkänsä taakse, ja siihen nousee isän varjo: askel askeleelta lähemmäs, seisova ihminen. Aallolla varjon käsi laskeutuu hänen olalleen. Hän ei käänny: silmät sulkeutuvat, suupieli pehmenee."""
    hu, aa, le = T("syke_huokaus"), T("syke_aalto"), T("syke_leimahdus")
    ko = Kesakoti(o, tippa=lyonteja(o.t0, o.t1 + .6), veto=lambda t: .35 + .30 * float(S_(t, aa - .4, aa + .8)), jarvi=False, pisara=.62, valotus=1.15, putoava=.45)
    h = mies(o, 2)
    e = istunta(o, h)
    e.katso(keho(ALAS), .60)
    e.katse(keho(ALAS), 1.0)
    h.tuulessa((.6, 1.0), .10)
    DE.nayttele(o, h, e, KASI[2], kangas=False)
    kii = lambda t: float(S_(t, aa + .10, aa + .85))
    import kooda
    kooda.luomet(h)                                                                       # suljettu luomi on poskea vaalea, ei tumma aukko
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .45 + .55 * kii(t), "ilo": .55 * kii(t), "kiinni": .96 * kii(t), "suru": .35 * float(1 - S_(t, aa - .5, aa + .5))}, raapays=False)
    s_ = lyonteja(hu - .5, aa - .2)
    ha = AS.MAAILMA(e.P()["upperarm01.L"][min(int(np.searchsorted(o.t, aa + .6)), e.n - 1)]) + [.0, -.07, .035]      # hänen olkapäänsä päällys, kun käsi laskeutuu
    ka = KUVA_K[0] + [-.10, .06, -.02]
    olka = ka + (ha - ka) * (OVILEVY_X - ka[0]) / (ha[0] - ka[0])                              # ovilevyn kohta, joka on kuvassa hänen hartiansa takana: varjon käsi laskeutuu hartialle ja katoaa sen taakse
    het = s_[max(0, len(s_) - 5):]                                                        # viisi viimeistä näppäystä ennen aaltoa: neljä askelta ja viimeinen jalka viereen
    IsanVarjo(o, h, ko.ta, OVEN_VALO, het, S_(o.t, aa - .75, aa + .75), olka)
    u = lambda t: float(M.pehmea(t, o.t0 - 2, o.t1 + 1))
    k, g = KUVA_K
    P = o.sile(h.P["head"], .3)
    jarvesta(o, h, 34)
    o.kamera(lambda t, i: (k + np.array([-.16, .10, -.03]) * u(t), g, 32), 4.0, lambda t, i: P[min(i, len(P) - 1)], keinu=.12)


OVILEVY_X = -.45                                                                       # avoimen oven sisäpinta
KUVA_K = (np.array([1.62, -2.72, LAT + 1.20]), np.array([-.36, -.80, LAT + .87]))      # hän etuviistosta, ovilevy takana melkein kohtisuorassa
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


def p14l(o):
    """Nopea nousu: hän on jo jaloillaan, kääntyy ja kurottaa avointa ovea kohti. Kuva on hänen takaviistostaan, joten käsi osuu oviaukkoon, jossa ei näy ketään; varjo on poissa ovilevyltä. Nousu katkeaa kesken."""
    k_ = o.t1 - o.t0
    ko = Kesakoti(o, tippa=lyonteja(o.t0, o.t1 + .6), veto=lambda t: .65 + .5 * float(S_(t, o.t0, o.t1)), putoava=.45)
    h = mies(o, 2)
    e = istunta(o, h)
    alas, ovi = keho(ALAS), keho((.34, .3, LAT + 1.45))
    e.katso(alas, .60)
    x, y = ISTUU[0] + .35, ISTUU[1] + .08                                                # hän nousee oviaukon keskelle, ei liinan taakse
    A = AS.jatka(AS.askeleet((x, y), 0.0, [(x, y)], [o.t0 - 6]), AS.kaannos((x, y), 0.0, 2.9, o.t0 - .12 * k_, kesto=1.05 * k_))
    s = AS.Askellus(o, h, ko.maa, A, kumara=.10, a=1.4, nop=.3, rauha=.7, kadet=.6)
    e.sekoita_asentoon(s, S_(o.t, o.t0 + .02 * k_, o.t0 + .55 * k_))
    ku = S_(o.t, o.t0 + .25 * k_, o.t1 + .05)
    nojaa(e, .10 * ku, su=2.9)
    e.katso(ovi, .75 * S_(o.t, o.t0 + .15 * k_, o.t0 + .65 * k_))
    e.katse(alas * (1 - ku)[:, None] + ovi * ku[:, None], 1.0)
    e.kadet_irti("LR", S_(o.t, o.t0 + .15 * k_, o.t0 + .55 * k_))
    kurotus(e, KASI_EDESSA + [x + .15, y - .03, 0], ku, (.50, -.25, .60))                           # kämmen auki eteiseen päin, liinasta sivuun
    h.tuulessa((.6, 1.0), .10)
    DE.nayttele(o, h, e, lambda t: KASI[2] + .16 * float(S_(t, o.t0 + .2 * k_, o.t0 + .5 * k_)), kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": 1 - float(S_(t, o.t0, o.t0 + .4)), "kiinni": .96 * float(1 - S_(t, o.t0 + .05, o.t0 + .28)), "toivo": .95 * float(S_(t, o.t0 + .1, o.t0 + .5 * k_))}, raapays=False)
    IsanVarjo(o, h, ko.ta, OVEN_VALO)
    v = DE.seuraa(o, h, (.9, 1.5, 1.7), (0, 0, 1.5), 70, .8, (1.0, .74, .46), "Eteisestä")
    v.visible_glossy = False
    P = o.sile(h.P["head"], .16)
    o.kamera(lambda t, i: (P[min(i, len(P) - 1)] + SIVULTA, P[min(i, len(P) - 1)] + KESKELLA, KULMA), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.12)


KESKELLA = np.array([.12, .30, -.17])                                                  # kurotuksen kuvassa: pää vasemmalla, käsi ja oviaukko oikealla
KULMA = 34                                                                             # saman kuvan polttoväli
KASI_EDESSA = np.array([.16, .65, LAT + 1.25])                                          # avoin kämmen hänen paikastaan ovelle päin; sama kesällä ja talvella


def kurotus(e, kohta, w, normaali=(.64, -.76, 0)):
    """Oikea käsi ojentuu ovea kohti avoimena, kämmen ylöspäin ja vähän sisään, sormet käsivarren jatkona: hän pyytää sisään."""
    koh = np.broadcast_to(np.asarray(kohta, float), (e.n, 3))
    so = keho_(koh[-1] - AS.MAAILMA(e.P()["upperarm01.R"])[-1])
    so = so / np.linalg.norm(so) + [0, .10, 0]
    return e.ote("R", "kammen", keho_(koh), normaali, 0.0, w, kourat=.17, sormet=tuple(so), kyynar=(.45, -.9, .1), nojaa=True)


def p14b(o):
    """Sama ele, sama kuva, mutta yö: ovi on kiinni, maali lohkeillut, vuorilauta ja liina poissa. Käsi on ilmassa oven edessä eikä osu mihinkään. Kun viimeinen pitkä sävel jää yksin, se laskeutuu. Hän kääntyy pois ovelta, ja silmissä palaa lukon punainen piste."""
    va, ts = T("syke_viimeinen_aani"), o.t1
    ko = Koti(o, metsa=False, kuu=.95, tippa=(), usva=1 / 2600.0)
    h = mies(o, 2)
    las = S_(o.t, o.t0 + .30 * (va - o.t0), va + .38 * (ts - va))
    tk = va + .42 * (ts - va)
    A = AS.jatka(AS.askeleet(OVELLA, PI, [OVELLA], [o.t0 - 6]), AS.kaannos(OVELLA, PI, KAANTYNYT, tk, kesto=1.5))
    e = AS.Askellus(o, h, ko.maa, A, kumara=.06, a=1.2, nop=.2, rauha=.9, kadet=.4)
    nojaa(e, .10 * (1 - las), su=PI)
    ov, pois = keho((.05, .3, LAT + 1.45)), keho((1.6, -.35, LAT + 1.30))
    kp = S_(o.t, tk - .3, tk + 1.6)
    alh = S_(o.t, va, tk)
    kasi = np.tile(KASI_EDESSA + [*OVELLA, 0], (e.n, 1)) + np.array([.0, -.08, -.32]) * las[:, None]
    kurotus(e, kasi, 1 - S_(o.t, va, va + .40 * (ts - va)))
    e.katso(ov * (1 - alh)[:, None] + keho((.2, .1, LAT + 1.0)) * alh[:, None] * (1 - kp)[:, None] + (alh * kp)[:, None] * pois, .50)
    lu = keho((.55, -.03, LAT + 1.50))                                                    # hieman lukon yläpuolelle, jotta luomet eivät peitä silmiä
    e.katse(ov * (1 - alh)[:, None] + lu * alh[:, None], .9)
    DE.nayttele(o, h, e, .24, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"toivo": .95 * float(1 - S_(t, o.t0 + .3, va)), "suru": .72 * float(S_(t, o.t0 + .8, va + .5)), "hellyys": .15})
    HU.Huuru(o, h, vali=2.7, voima=1.1)
    a = DE.seuraa(o, h, (-1.6, -3.0, 2.6), (0, 0, 1.4), 22, 1.2, (.50, .66, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (2.8, -2.2, 2.0), (0, 0, 1.5), 44, 1.2, (.46, .62, 1.0), "Lumen heijaste")
    AL.vain(o, (a, b), h.osat)
    t_ = N.valo(o.s, (-1.8, -3.6, 3.4), (.3, 0, LAT + 1.3), 130, 1.2, (.50, .66, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    P = o.sile(h.P["head"], .5)
    lahi = lambda t: float(M.pehmea(t, va, ts - .15 * (ts - va)))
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


KAANTYNYT = 2.12                                                                       # suunta, johon hän jää: kylki oveen, kasvot kuistin päätyyn


def harveneva(het):
    """Pisara täyttyy yhä hitaammin: väli irtoamisten välillä kasvaa näppäyksen kerrallaan (1, 2, 3, ...). Viimeinen ei enää irtoa. Palauttaa (irtoamiset, viimeisen täyttymisen alku)."""
    i, v, irti = 0, 1, []
    while i < len(het) - 4:
        irti.append(i)
        i, v = i + v, v + 1
    return irti


def p14c(o):
    """Pelkkä syke: räystään pisara aivan läheltä. Jokainen näppäys tuo siihen vähän vettä ja värähdyksen, mutta se täyttyy yhä hitaammin, ja viimeinen ei enää putoa vaan jäätyy: se kirkastuu, ja sen sisään kasvaa kide. Kamera lähestyy sitä hitaasti koko ajan. Epäterävänä sen takana hän kääntyy oveen ja nostaa nyrkit. Kooda alkaa lyönnistä."""
    k = T("kooda")
    het = lyonteja(o.t0 + .15, k - .2)
    j = harveneva(het)
    irti, n = [het[q] for q in j], len(het)
    jaalle = 4                                                                          # neljä viimeistä näppäystä jäädyttävät; niistä ensimmäinen vielä täyttää

    def taysi(t):
        a = int(np.searchsorted(irti, t, side="right")) - 1
        ed, seu = (j[a] if a >= 0 else -1), (j[a + 1] if a + 1 < len(j) else n - jaalle + 1)
        osat = [float(S_(t, het[q], het[q] + .22)) for q in range(ed + 1, seu)]
        return (.22 * float(S_(t, irti[a] + .05, irti[a] + .35)) if a >= 0 else .7) + (.78 if a >= 0 else .3) * (sum(osat) + float(S_(t, het[seu] - .35, het[seu]) if a + 1 < len(j) else 0)) / (len(osat) + (1 if a + 1 < len(j) else 0) or 1)
    jaassa = lambda t: sum(float(S_(t, q, q + .28)) for q in het[-jaalle:]) / jaalle
    vire = lambda t: sum(.11 * math.exp(-(t - q) / .13) * math.cos((t - q) * 36) for q in het if 0 <= t - q < .8) * (1 - jaassa(t))
    kirkas = lambda t: .95 + .35 * jaassa(t) + .55 * math.exp(-max(t - het[-1], 0) / .5) * float(S_(t, het[-1] - .02, het[-1] + .10))
    ko = Koti(o, metsa=False, jarvi=False, kuu=1.05, tippa=())
    o.valotus += .45
    h = mies(o, 1)
    tk = o.t0 + .20 * (k - o.t0)
    A = AS.jatka(AS.askeleet(OVELLA, KAANTYNYT, [OVELLA], [o.t0 - 6]), AS.kaannos(OVELLA, KAANTYNYT, PI, tk, kesto=1.6))
    A = AS.jatkuu(A, [(*SEISOO, PI), (*SEISOO, PI)], [tk + 2.2, tk + 2.8])                   # yksi pieni askel oven eteen
    e = AS.Askellus(o, h, ko.maa, A, kumara=.08, a=1.2, nop=.2, rauha=.9, kadet=.4)
    nojaa(e, .06 - .02 * S_(o.t, o.t0 + .5 * (k - o.t0), k))
    e.katso(keho((1.2, -1.1, LAT + .9)), .4 * (1 - S_(o.t, tk - .3, tk + .8)))
    ylos = S_(o.t, o.t0 + .44 * (k - o.t0), o.t0 + .74 * (k - o.t0))
    for p, x, z, w, v in (("R", .19, 1.55, ylos, .27), ("L", -.27, 1.57, S_(o.t, o.t0 + .62 * (k - o.t0), o.t0 + .88 * (k - o.t0)), .23)):      # nyrkit jäävät koholle samaan asentoon, josta kooda.k01 lyö
        hakkaa_nyrkilla(e, p, x, z, [k], w, v)
    DE.nayttele(o, h, e, lambda t: .3 + .65 * float(S_(t, o.t0 + .40 * (k - o.t0), o.t0 + .62 * (k - o.t0))), kangas=False)
    a = DE.seuraa(o, h, (2.2, -3.0, 2.4), (0, 0, 1.4), 120, 1.2, (.50, .66, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (2.3, .10, 1.9), (0, 0, 1.5), 60, .7, (.50, .66, 1.0), "Kuun reuna")
    AL.vain(o, (a, b), h.osat)
    N.valo(o.s, (2.6, -3.8, 3.2), (.1, 0, LAT + 1.4), 70, 1.0, (.50, .66, 1.0), "Kuu oveen")
    DE._ei_heijastu(o)
    Lahipisara(o, irti, taysi, vire, kirkas, jaassa, koko=lambda t: 1 + .30 * jaassa(t), r=.0072, kide=jaassa)      # jäätyvä vesi laajenee
    c = RASTA + [0, 0, -.012]
    su = np.array([.84, -.54, -.02])
    et = lambda t: .50 - .32 * float(np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)) ** 1.15           # kamera lähestyy tasaisesti koko otoksen; tausta pysyy paikallaan, pisara kasvaa
    o.kamera(lambda t, i: (c + su * et(t), c + np.array([.026, .050, -.056]) * et(t) / .50, 42), 3.2, lambda t, i: c, keinu=.03)
    o.joka(lambda t, i: setattr(o.kam.data.dof, "aperture_fstop", 3.2 * (.50 / et(t)) ** 1.35))      # tausta ei sumene lisää, kun tarkennus tulee lähelle: nyrkin nousu näkyy


LISTA = [("p13", T("syke"), p13),
         ("p14", T("syke_keski"), p14),
         ("p14k", T("syke_huokaus"), p14k),
         ("p14l", T("syke_leimahdus"), p14l),
         ("p14b", T("syke_ohenee"), p14b),
         ("p14c", T("syke_yksin"), p14c)]
