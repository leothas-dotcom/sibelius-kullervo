"""Kooda ja loppu ovella. Otokset ajetaan jaksona ELOKUVA=koti.
Kaari: hän lyö ja kiroaa, taivas vastaa · hän rikkoo oman nimensä irti · ovi aukeaa ilman iskua, isän varjo asettuu hänen varjonsa viereen, ja ovi suljetaan · polvet pettävät · hän lähtee, eikä näe, että ikkunaan syttyy valo."""
from kotipiha import *
from otos import LV


# ---------- hetket: levytys saa vaihtua, iskuja saa olla mikä määrä tahansa ----------

AKSENTIT = [(q["t"], q["voima01"]) for q in LV.data("tapahtumat")["aksentit"]]


def painot(a, b, n, vali=.42):
    """Tasan n raskasta hetkeä välille a..b: mitatut isot iskut; aukkoihin aukon keskivaiheen vahvin aksentti, ja jos sitäkään ei ole, aukon puoliväli."""
    w = dict(ISOT)
    het = []
    for q in sorted(isot(a, b), key=lambda q: -w[q]):
        if len(het) < n and all(abs(q - x) > vali for x in het):
            het.append(q)
    while len(het) < n:
        r = sorted([a, *het, b])
        i = max(range(len(r) - 1), key=lambda j: r[j + 1] - r[j])
        c, d = (r[i] + r[i + 1]) / 2, (r[i + 1] - r[i]) * .20
        het.append(max(((v, q) for q, v in AKSENTIT if abs(q - c) < d), default=(0, c))[1])
    return sorted(het)


def tasan(x, n):
    """Mitatut alukkeet tasan n kappaleena: ylimääräiset pois lopusta, puuttuvat tasavälein samalle matkalle."""
    x = list(x)
    return x[:n] if len(x) >= n else [float(q) for q in np.interp(np.linspace(0, len(x) - 1, n), range(len(x)), x)]


LYO = min(isot(T("kooda") - .3, T("kooda") + .5) or [T("kooda")], key=lambda q: abs(q - T("kooda")))                 # koodan ensimmäinen sointu = ensimmäinen lyönti
LASKU = [T("kooda_lasku"), *painot(T("kooda_lasku") + .5, T("kooda_huokaukset") - 1.2, 5)]                           # neljä leveää askelta alas ja kaksi nopeaa
HUOKAUKSET = alukkeet("kooda_huokaukset")
MURTO = painot(T("kooda_2") - .3, T("kooda_askeleet") + .1, 3)                                                       # toinen julistus: viimeinen lyönti irrottaa laudan
KASVOT = T("kooda_askeleet") + .28 * (T("kooda_basso_laskee") - T("kooda_askeleet"))                                  # lauta on pudonnut kuvasta
F_ = T("F_duuri")
BASSO = painot(T("kooda_basso_laskee") - .1, F_ - .2, 5)
HU_F = tasan(alukkeet("F_huokaukset"), 5)
VETO, _, KARMI = tasan(alukkeet("loppuisku"), 3)                                       # ovi lähtee, on puolimatkassa, osuu karmiin

OVEN_X = .10                                                                           # yhden halkeaman linja ovessa


def iskut_oveen():
    """Hänen lyöntinsä yhteen halkeamaan: koodan ensimmäinen sointu keskelle, laskun iskut siitä ylös ja alas, viimeiset ovenpieltä kohti."""
    p = [(OVEN_X, 1.22, .30), (OVEN_X + .01, 1.10, .42), (OVEN_X + .012, 1.42, .52), (OVEN_X + .015, .95, .50), (OVEN_X + .02, 1.60, .55), (OVEN_X + .05, 1.66, .34), (OVEN_X + .09, 1.50, .40)]
    return [(q, (x, z), w) for q, (x, z, w) in zip([LYO, *LASKU], p)]


def railon_valo(t):
    """Eteisen valo raossa: joku sytyttää lampun, kun lasku alkaa; ennen huokauksia hän astuu eteen, ja säde katkeaa hetkeksi."""
    te = T("kooda_huokaukset") - .9
    return .42 * float(S_(t, T("kooda_lasku"), T("kooda_lasku") + .3)) * (1 - .97 * float(S_(t, te, te + .12) * (1 - S_(t, te + 1.5, te + 2.4))))


def lyo_ovea(e, het, y=1.56, w=1.0, veto=.24):
    """Molemmat nyrkit samaan oveen, kädet hartioiden leveydellä ja kyynärpäät alhaalla. Oikea johtaa, vasen seuraa hiukan myöhemmin: kaksi kättä ei osu ihmisellä yhtä aikaa."""
    hakkaa_nyrkilla(e, "R", .19, y, het, w * np.ones(e.n), veto)
    hakkaa_nyrkilla(e, "L", -.27, y + .02, [q + .05 for q in het], w * np.ones(e.n), veto * .85)


def etusormi(h, o, koukku, p="R"):
    """Etusormi sulkeutuu muiden viereen: se taipuu oman suuntansa eikä rystysrivin ympäri, joten kärki ei jää nyrkistä sivulle."""
    j, C, m = h.luut, H.C, 1 if p == "L" else -1
    J = lambda n: np.asarray(j[n]["paa"], float)
    ny = lambda x: x / np.linalg.norm(x)
    e = np.array([koukku(q) for q in o.t])
    f3, siv = ny(J(f"finger3-2.{p}") - J(f"finger3-1.{p}")), J(f"finger2-1.{p}") - J(f"finger5-1.{p}")
    nor = ny(np.cross(siv, f3))
    a = h.arm.animation_data.action
    for k in (1, 2, 3):
        n = f"finger2-{k}.{p}"
        d = ny((J(f"finger2-{k + 1}.{p}") if k < 3 else np.asarray(j[n]["loppu"], float)) - J(n))
        suora = f3 if k == 1 else d
        ak = ny(np.cross(nor, suora))
        ak = ak * np.sign(ak @ siv)
        ku = -m * np.radians(np.minimum(e, .94) * (78 if k == 2 else 66 if k == 1 else 52) * M.sormien_porras(e, 3))
        R = M.kierto_akselista(np.tile(ak, (len(e), 1)), ku)
        if k == 1:                                                                        # tyvi suoristuu keskisormen suuntaiseksi sitä mukaa kuin sormi koukistuu
            x = np.cross(d, f3)
            R = R @ M.kierto_akselista(np.tile(ny(x), (len(e), 1)), math.asin(min(1.0, np.linalg.norm(x))) * (.45 + .55 * S_(e, .3, .9)))
        L_ = h.lepo[n]
        kv = np.array([H.Matrix((L_.T @ C @ r @ C.T @ L_).tolist()).to_quaternion() for r in R])
        polku = f'pose.bones["{n}"].rotation_quaternion'
        for i in range(4):
            fc = a.fcurves.find(polku, index=i)
            if fc:
                a.fcurves.remove(fc)
        h._kayra(a, polku, o.ruudut, kv)


NYRKKI = {(1, 1): (0.278, -0.037, -0.007), (1, 2): (0.487, 0.281, 0.328), (1, 3): (0.405, 0.231, 0.273),
          (2, 1): (0.587, -0.812, -0.527), (2, 2): (0.652, -0.75, -0.669), (2, 3): (0.326, -0.375, -0.334),
          (3, 1): (0.522, -0.698, -0.914), (3, 2): (0.555, -0.645, -0.833), (3, 3): (0.255, -0.298, -0.414),
          (4, 1): (0.363, -0.572, -0.971), (4, 2): (0.444, -0.524, -0.931), (4, 3): (0.222, -0.264, -0.564),
          (5, 1): (0.233, -0.328, -0.896), (5, 2): (0.302, -0.363, -0.899), (5, 3): (0.234, -0.283, -0.762)}      # avaimen ympärille sulkeutunut nyrkki, kiertovektorit nivelittäin (vasen käsi, lepoasennon akselit). Laskettu luista kapseleina: sormet vierekkäin, kärjet kämmenen pinnassa, avaimelle jää onkalo, peukalo sormien päällä


def nyrkki_kiinni(h, o, w, p="R"):
    """Käsi sulkeutuu avaimen ympärille siitä asennosta, jossa se on: w(t, s) 0..1 sormelle s (1 = peukalo)."""
    from mathutils import Quaternion
    m = 1 if p == "L" else -1
    a = h.arm.animation_data.action
    for (s, k), rv in NYRKKI.items():
        n = f"finger{s}-{k}.{p}"
        x = (np.array(rv) * [1, m, m]) @ H.C.T @ h.lepo[n]
        ku = float(np.linalg.norm(x))
        lop = Quaternion([math.cos(ku / 2), *map(float, math.sin(ku / 2) * x / ku)])
        polku = f'pose.bones["{n}"].rotation_quaternion'
        fc = [a.fcurves.find(polku, index=i) for i in range(4)]
        kv = [np.array(Quaternion([c.evaluate(float(r)) for c in fc]).normalized().slerp(lop, float(w(t, s)))) for r, t in zip(o.ruudut, o.t)]
        for c in fc:
            a.fcurves.remove(c)
        h._kayra(a, polku, o.ruudut, np.array(kv))


def nyrkit(h, o, puolet="LR", koukku=.95):
    """Nyrkit kiinni loppuun asti, etusormikin."""
    for p in puolet:
        etusormi(h, o, lambda t: koukku, p)


def k01(o):
    """KOODA. Nyrkki on jo koholla, kun kuva alkaa, ja ensimmäinen sointu on ensimmäinen lyönti: ovi pysäyttää hänet, ja katoksen lumi putoaa hänen takanaan valkoisena seinänä. Hän jää nyrkkiensä varaan ja nostaa päänsä: ovi ei vastaa."""
    t, k = LYO, T("kooda_kohotahti")
    ko = Koti(o, kuu=.62, valotus=1.15, iskut=iskut_oveen(), railon_valo=railon_valo, luisu=None)      # taivas on vielä pimeä; katon lumi lähtee vasta seuraavassa kuvassa
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.66, x=.02, a=2.4, nop=.4, rauha=.3)
    n = S_(o.t, t - .16, t + .01) * (1 - .45 * S_(o.t, t + .45, t + 1.3))                 # iskun jälkeen hän jää nyrkkiensä varaan, ei kimpoa irti
    e.L[:, 2] -= .11 * n
    nojaa(e, .04 + .22 * n)
    nojaa(e, .20 * S_(o.t, t + .15, t + .7) * (1 - S_(o.t, k - .65, k - .05)) - .22 * S_(o.t, k - .6, k), luut={"neck01": .3, "neck02": .6, "neck03": .85, "head": 1.0})
    lyo_ovea(e, [t], 1.55, veto=.27)
    e.katse(keho((0, .4, LAT + 1.6)), 1.0)
    DE.nayttele(o, h, e, .95)
    nyrkit(h, o)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0 - .3 * float(S_(q, t + .5, k)), "huuto": .75 * float(S_(q, t - .25, t) * (1 - S_(q, t + .45, t + 1.1))), "suru": .45}, raapays=False)
    a_ = DE.seuraa(o, h, (.9, -1.6, 2.0), (0, 0, 1.4), 44, .8, (.52, .68, 1.0), "Kuutamo")
    b_ = DE.seuraa(o, h, (-2.0, -2.0, 2.4), (0, 0, 1.4), 90, 1.0, (.50, .66, 1.0), "Kuun reuna")
    AL.vain(o, (a_, b_), h.osat)
    DE._ei_heijastu(o)
    r = np.random.default_rng(3)                                                          # katoksen lumi putoaa seinänä
    m = 900
    x = r.uniform(-1.6, 1.6, m)
    ME.PILVEN_VALO = .16
    ME.Pilvet(o, np.column_stack([t + r.uniform(.0, .25, m), x, -TA.KAT_Y - r.uniform(.0, .35, m), 2.85 + r.uniform(0, .25, m), r.normal(0, .5, m), r.normal(-.7, .5, m), r.normal(-1.0, .6, m), r.uniform(.16, .50, m), r.uniform(1.0, 2.2, m)]), tiheys=2.6, vokseli=.10, tuuli=(0, -.2), pyorre=.5, vajoaa=1.6)
    Rapina(o, [(t, 1.6)], n=1900)
    f = lambda q: .035 * math.exp(-max(q - t, 0) * 3.2) * math.sin((q - t) * 46) * (q >= t)
    a, g, fl = KUISTILTA
    o.kamera(lambda q, i: (a + [0, 0, f(q)], g + [0, 0, .06 + f(q)], fl), None, keinu=.3)


class Tulikettu:
    """Revontulten synty niin kuin vanha kansa sen kertoi: kettu juoksee hangen rajaa, häntä pyyhkii lunta, ja kipinät jäävät ilmaan. Matala vana, jonka kärki kulkee polkua hetkestä t0 hetkeen t1; kipinät nousevat, hidastuvat ja sammuvat."""
    def __init__(self, o, maa, polku, t0, t1, n=17000, siemen=5):
        import pinta as PP
        r = np.random.default_rng(siemen)
        P = np.asarray(polku, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        ota = lambda u: np.stack([np.interp(u * L[-1], L, P[:, j]) for j in (0, 1)], -1)
        self.v = lambda t: float(np.clip((t - t0) / (t1 - t0), 0, 1)) ** 1.25              # kiihtyy
        u = r.random(n)
        self.synty = t0 + (t1 - t0) * u ** .8 + r.exponential(.02, n)
        xy = ota(u) + r.normal(0, .10, (n, 2))
        self.p0 = np.column_stack([xy, maa(xy[:, 0], xy[:, 1]) + r.uniform(.02, .22, n)])
        d = ota(np.clip(u + .01, 0, 1)) - ota(np.clip(u - .01, 0, 1))
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        self.vel = np.column_stack([d * r.uniform(1.0, 7.0, n)[:, None] + r.normal(0, .5, (n, 2)), r.gamma(1.6, .75, n)])
        self.ika, self.koko = r.uniform(.35, 1.5, n), .0105 * r.lognormal(0, .45, n)
        m, s, ul = PY.uusi("Tulikettu")
        s.t.links.new(s.n("ShaderNodeEmission", {"Color": (.20, 1.0, .52), "Strength": 7.0}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new("tulikettu")
        me.vertices.add(n)
        me.attributes.new("koko", "FLOAT", "POINT")
        self.ob = bpy.data.objects.new("tulikettu", me)
        o.s.collection.objects.link(self.ob)
        PP.pallot(self.ob, m)
        self.ob.visible_diffuse = self.ob.visible_shadow = False
        v = self.valo = N.valo(o.s, (0, 0, 1), (0, 0, 0), 0, .8, (.20, 1.0, .52), "Tuliketun valo")      # vana valaisee hangen ja kuusten tyvet
        v.data.type = "POINT"
        v.data.shadow_soft_size = .5
        v.visible_glossy = False
        self.ota, self.maa, self.t0, self.t1 = ota, maa, t0, t1
        o.joka(self.paivita)

    def paivita(self, t, i):
        a = np.maximum(t - self.synty, 0)
        e = (1 - np.exp(-a * 2.4)) / 2.4
        q = self.p0 + self.vel * e[:, None] + np.column_stack([0 * a, 0 * a, -.10 * a * a])
        k = self.koko * np.clip(1 - a / self.ika, 0, 1) ** .6 * (t >= self.synty)
        self.ob.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.ob.data.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        self.ob.data.update(); self.ob.update_tag()
        self.ob.hide_render = not (k > 1e-5).any()
        x, y = self.ota(np.array([self.v(t)]))[0]
        w = float(S_(t, self.t0, self.t0 + .08) * (1 - S_(t, self.t1, self.t1 + .5)))
        self.valo.location = (x, y, float(self.maa(np.array([x]), np.array([y]))[0]) + .6)
        self.valo.data.energy, self.valo.hide_render = 900 * w, w < 1e-3


def k02(o):
    """KULLERVON KIROUS, koko osan huippu, rajattuna niin kuin Gallen-Kallela: puolikuva edestä, ja kaikki on siinä yhtä aikaa. Kohotahdilla hän on kääntynyt ovelta rappusille ja nyrkki nousee; hänen takanaan hangen rajaa pitkin juoksee tulikettu, matala kipinävana. Oktaavin huipulla nyrkki on ylhäällä, toinen käsi alhaalla takana, pää takana, tukka lentää, hän huutaa, ja koko taivas hänen takanaan syttyy ensimmäisen kerran. Kasvot pysyvät kuvassa patarumpuun asti; silloin katon lumi vyöryy hänen vierestään maahan."""
    ks, hu = T("kooda_kohotahti"), T("kooda_oktaavi")
    pa = T("kooda_patarumpu")
    ko = Koti(o, pilvi=.13, rev=lambda t: 3.2 * float(S_(t, hu - .10, hu + .10)) * (.62 + .38 * math.exp(-max(t - hu, 0) / 1.6)), kajo=2.2, luisu=pa - .38, kuu=.85, iskut=iskut_oveen(), railon_valo=railon_valo)
    h = mies(o, 2)
    su = 1.02                                                                            # selin järven taivaaseen, kasvot viistosti kameraan
    F0 = np.array([math.sin(su), -math.cos(su)])
    h.tuulessa(tuple(-F0), puuska=.15, voima=lambda t: .12 + 1.05 * S_(t, hu - o.t0 - .22, hu - o.t0 + .10) * (.45 + .55 * np.exp(-np.maximum(t - (hu - o.t0), 0) / 1.1)))      # ilma lyö vasten kasvoja, kun taivas syttyy
    A = AS.kaannos((-.05, ASKELMA[1]), PI - .7, su, o.t0 - .85, kesto=1.25)
    e = AS.Askellus(o, h, ko.maa, A, kumara=0.0, a=1.6, nop=.2, rauha=.6, kadet=.4)
    n = S_(o.t, o.t0 - .35, hu)
    va = .012 * np.sin(o.t * 21) * n                                                     # jännitys värisee käsivarressa
    F, S = np.stack([np.sin(e.suunta), 0 * e.suunta, np.cos(e.suunta)], 1), np.stack([np.cos(e.suunta), 0 * e.suunta, -np.sin(e.suunta)], 1)      # eteen, hänen vasemmalleen
    ax = -S
    e.kaanna({"spine05": .10, "spine04": .30, "spine03": .55, "spine02": .80, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": 1, "neck03": 1, "head": 1}, M.kierto_akselista(ax, .22 * n))
    e.kaanna({"neck01": .25, "neck02": .5, "neck03": .75, "head": 1.0}, M.kierto_akselista(ax, (.20 + .03 * np.sin(o.t * 9)) * n))
    ylos(e, F, S, n, va)
    DE.nayttele(o, h, e, .95, kangas=False)
    for p in "LR":
        nyrkki_kiinni(h, o, lambda q, s: 1.0, p)
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .8, "huuto": 1.0 * float(S_(t, hu - .30, hu)), "suru": .4}, raapays=False)
    Tulikettu(o, ko.maa.maa, [(-40, -9), (-27, -7), (-15, -3.2), (-7, 2.0), (-5, 7.9), (7, 7.9), (16, 4.4), (28, -2)], ks - .15, hu + .12)
    a = DE.seuraa(o, h, (2.6, -3.2, 2.0), (0, 0, 1.5), 78, .9, (.60, .80, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (-1.7, -1.3, 3.0), (0, 0, 1.6), 0, 1.4, (.30, 1.0, .62), "Taivaan valo")
    AL.vain(o, (a, b), h.osat)
    o.joka(lambda t, i: (setattr(b.data, "energy", 90 * float(S_(t, hu - .08, hu + .10))), setattr(b, "hide_render", t < hu - .08)))
    DE._ei_heijastu(o)
    jaljet(o, ko, None, TULOJALJET)
    f = lambda t: .02 * math.exp(-max(t - hu, 0) * 2.6) * math.sin((t - hu) * 40) * (t >= hu)
    w = lambda t: float(S_(t, ks, o.t1))                                                   # kamera painuu hitaasti häntä kohti: ilme on kuvan asia
    k0, k1, g0, g1 = np.array([4.20, -2.38, 1.22]), np.array([3.45, -2.30, 1.28]), np.array([0, -1.96, 1.92]), np.array([0, -1.90, 1.96])
    o.kamera(lambda t, i: (k0 + (k1 - k0) * w(t) + [0, 0, f(t)], g0 + (g1 - g0) * w(t) + [0, 0, f(t)], 43), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.25)


def ylos(e, F, S, n, vapina=0.0):
    """Kirouksen kädet (Gallen-Kallela 1899): oikea nyrkki viistosti ylös ja sivulle, vasen nyrkki alas ja taakse. Kumpikin rigin otteella ilmassa olevaan pisteeseen."""
    Y = np.array([0, 1.0, 0])
    P = e.P()
    r = P["upperarm01.R"] - S * .36 + F * .10 + Y * (.53 + vapina * np.ones(e.n))[:, None]
    l = P["upperarm01.L"] + S * .30 - F * .34 - Y * .44
    f, s = F[-1], S[-1]
    e.ote("R", "rystyt", r, -(f * .85 - s * .5), w=S_(n, 0, .40), kallistus=44)
    e.ote("L", "rystyt", l, -(s * .62 - f * .28 - Y * .74), w=S_(n, .1, 1), kallistus=-34, kyynar=s * .8 - f * .5 - Y * .3)


def k03(o):
    """Neljä raskasta askelta alas ja kaksi nopeaa: hänen olkansa yli oveen. Hän lyö yhdellä nyrkillä, vasen roikkuu voimattomana. Yksi halkeama pitenee joka iskulla, samaa muotoa kuin ensimmäinen railo. Raosta ohut valonsäde: sisällä on joku. Lopussa säde katkeaa, joku astui eteen, ja hän jähmettyy."""
    het = LASKU
    te = T("kooda_huokaukset") - .9
    ko = Koti(o, metsa=False, jarvi=False, iskut=iskut_oveen(), railon_valo=railon_valo, kuu=.55)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.64, x=-.10, a=1.6, nop=.5, rauha=.4)
    ryntaa(o, e, het, .10, .16)
    nojaa(e, .10 * S_(o.t, te - .1, te + .25), luut={"neck01": .4, "neck02": .7, "neck03": .9, "head": 1.2})
    hakkaa_nyrkilla(e, "R", .19, 1.56, het, np.ones(e.n), .31)
    e.kadet_irti("L")
    DE.nayttele(o, h, e, .95)
    nyrkit(h, o)
    HU.Huuru(o, h, vali=1.3, voima=.35)
    a = DE.seuraa(o, h, (2.0, -2.6, 2.4), (0, 0, 1.4), 70, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    t_ = N.valo(o.s, (2.4, -3.4, 3.0), (0, 0, LAT + 1.4), 26, 1.0, (.50, .66, 1.0), "Kuu oveen")
    t_.visible_glossy = False
    DE._ei_heijastu(o)
    PY.yoilma(o, keski=(0, -1.2, 1.9), koko=(2.4, 2.2, 2.4), tiheys=.016)                 # lumipöly, jossa säde piirtyy
    f = lambda q: sum(.012 * math.exp(-max(q - t, 0) * 5) * math.sin((q - t) * 48) * (q >= t) for t in het)
    o.kamera(lambda t, i: (np.array([1.02, -1.50, LAT + 1.62 + f(t)]), np.array([.02, -.10, LAT + 1.36 + f(t)]), 28), 4.0, lambda t, i: np.array([.1, 0, LAT + 1.3]), keinu=.5)


def k04(o):
    """Huokaukset: hän nojaa oveen kämmenellä, ohut valojuova posken yli. Jokaisella huokauksella hartiat putoavat ja huuru osuu puuhun. Taivas palaa hänen takanaan, eikä hän katso sitä."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=railon_valo, kuu=.5, rev=lambda t: 1.6, kajo=.5)
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.60, x=-.06, a=2.6, nop=.2, rauha=.7)
    hu = sum(S_(o.t, q - .22, q + .20) * (1 - S_(o.t, q + .40, q + .95)) * (.6 + .07 * j) for j, q in enumerate(HUOKAUKSET))
    nojaa(e, .24 + .045 * hu)
    e.L[:, 1] -= .015 * hu
    e.ote("R", "kammen", keho((.25, TA.OVI_Y, LAT + 1.42)), kierto=6, etaisyys=.006)
    e.kadet_irti("L")
    DE.nayttele(o, h, e, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .95})
    HU.Huuru(o, h, vali=1.17, voima=1.8)
    va = DE.seuraa(o, h, (.10, .62, 1.52), (0, 0, 1.50), 0, .10, KULTA, "Raosta")
    a = DE.seuraa(o, h, (1.8, -1.8, 2.2), (0, 0, 1.4), 50, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (va, a), h.osat)
    o.joka(lambda t, i: setattr(va.data, "energy", 2.6 * railon_valo(t)))
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (np.array([1.75, -.46, LAT + 1.44]), k[min(i, len(k) - 1)] + np.array([0, .05, -.05]), 46), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.3)


def k05(o):
    """Toinen julistus: vain ovenpieli. Iskut tulevat kuvan ulkopuolelta. Nimi tärähtää, ja viimeisellä iskulla pala katkeaa ja putoaa pois. Jäljelle jää raaka puu."""
    het, tm = MURTO, MURTO[-1]                                                         # viimeinen isku irrottaa laudan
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
    e.kadet_irti()
    DE.nayttele(o, h, e, .5, kangas=False)
    x = lambda t: float(S_(t, o.t0 + .15, o.t0 + 1.0))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .85 * (1 - x(t)), "kauhu": .50 * x(t), "suru": .30 + .45 * x(t)}, raapays=False)
    HU.Huuru(o, h, vali=1.2, voima=.7)
    a = DE.seuraa(o, h, (1.5, -.9, 2.1), (0, 0, 1.55), 24, .6, (.56, .70, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (.25, .55, 1.35), (0, 0, 1.52), .22, .12, KULTA, "Raosta")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (np.array([1.10, -.16, LAT + 1.36]), k[min(i, len(k) - 1)] + np.array([.03, .04, .00]), 58), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.08, .03, .03]), keinu=.35)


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


def avautuu(t):
    """Ovi aukeaa sisäpuolelta: salpa irtoaa juuri ennen F-duuria, ja raosta leviävä valo osuu sointuun."""
    return .20 * float(S_(t, F_ - .50, F_ - .02)) + .80 * float(S_(t, F_ - .10, F_ + 1.5))


def lukko_loppu(t):
    return ((.05, 1.0, .25), 1.6) if F_ - 1.05 < t < F_ + 6 else ((1.0, .05, .03), 1.0)


SEISOO = (-.28, -2.80)                                                                 # tässä hän seisoo portaiden juurella: valokaistan toinen puoli jää tyhjäksi, ja nimilauta on siinä


def _portailta():
    """Basso kävelee alas, ja hän sen mukana: kääntyy pois ovelta, tulee raput yksi kerrallaan ja pysähtyy lumelle laudan viereen."""
    b = BASSO
    x, y = SEISOO
    A = AS.kaannos((-.10, -.66), PI, 0.0, b[0] + 1.35, kesto=1.40)
    ase = [(-.12, -1.10, 0.0), *[(q, r, 0.0) for q, r in zip((-.14, -.18, -.22), ASKELMA[::-1])], (x, -2.46, 0.0), (x, y, 0.0), (x, y, 0.0)]
    het = [*np.linspace(b[0] + 3.10, b[-2], 5), b[-1], b[-1] + .75]
    return AS.jatkuu(A, ase, het, leveys=.115)


def k06(o):
    """Basso kävelee kohti kotisäveltä: pala putoaa lumeen kameran eteen, KULLERVO ylöspäin. Hän kääntyy selin oveen ja tulee raput alas basson askelin. F-duurissa, ilman iskua, ovi aukeaa hänen selkänsä takana, ja valo menee hänen ylitseen lumelle."""
    b = BASSO
    d0, P0_, _q = TA.palan_lento(**TA.PALA_ALKU)
    lev = int(np.flatnonzero(np.linalg.norm(P0_ - P0_[-1], axis=1) > .03).max()) + 1       # laudan lento on ohi tässä askeleessa
    tm = b[0] - d0 * lev                                                                  # ja se osuu lumeen otoksen ensimmäisellä iskulla
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=railon_valo, murtuu=tm, lumipeite=True, auki=avautuu, oven_valo=lambda t: .22 * float(S_(t, F_ - .30, F_ + .10)), lukko=lukko_loppu, kuu=.60, valotus=1.05)
    h = mies(o, 1)
    e = AS.Askellus(o, h, lumi(o, ko), _portailta(), kumara=.12, a=1.6, kadet=.8)
    pp = ko.ta.pala_paikka()
    alas = S_(o.t, b[0] + 2.2, b[0] + 3.2) * (1 - S_(o.t, F_ + .15, F_ + 1.0))            # hän katsoo nimeään, kunnes valo nostaa katseen
    e.katso(keho(pp) * alas[:, None] + (e.P()["head"] + kehoon_suunta(e.suunta, 4.0, -.35)) * (1 - alas)[:, None], .70 * np.maximum(alas, S_(o.t, F_ + .1, F_ + .8)))
    DE.nayttele(o, h, e, .45, kangas=False)
    a = DE.seuraa(o, h, (2.4, 3.0, 2.6), (0, 0, 1.2), 50, 1.2, (.50, .66, 1.0), "Kuutamo")
    c = DE.seuraa(o, h, (-1.2, -3.0, 1.9), (0, 0, 1.2), 26, 1.4, (.55, .70, 1.0), "Hangen heijaste")
    AL.vain(o, (a, c), h.osat)
    mitta = pala_lumeen(ko)                                                                # lento päättyi hangen yläpuolelle: viimeiset sentit lumen pintaan asti
    jaljet(o, ko, e)
    tl = b[0] + .03
    o.joka(lambda t, i: (setattr(mitta, "hide_render", t < tl - .03), setattr(ko.ta.pala, "hide_render", t >= tl - .03)))      # osuessaan lauta asettuu lumen pinnan mukaan
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 16, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    z, zg = (lambda t: float(S_(t, b[0] + .55, b[0] + 2.3))), (lambda t: float(S_(t, b[0] + .45, b[0] + 1.25)))      # katse nousee edellä, jotta hän on kuvassa kokonaan, kun kääntyy
    o.joka(lambda t, i: setattr(t_.data, "energy", 34 - 18 * z(t)))                        # nimi luetaan ensin, sitten kuva hämärtyy yöksi
    DE._ei_heijastu(o)
    varjovalo(o, lambda t: 5200 * float(S_(t, F_ - .22, F_ + .06)), hahmot=[*h.osat, mitta], ovi=ko.ta)
    k, g = np.array([-.72, -6.2, .72]), np.array([.10, 0, 1.12])
    k0, g0 = pp + np.array([-.02, -.42, .50]), pp + np.array([-.03, .19, .02])               # ensin nimi läheltä, sitten kamera perääntyy ja ovi tulee näkyviin
    hq = h.P["head"]
    o.kamera(lambda t, i: (k0 + (k - k0) * z(t), g0 + (g - g0) * zg(t), 36 - 11 * z(t)), 5.0, lambda t, i: pp * (1 - z(t)) + hq[min(i, len(hq) - 1)] * z(t), keinu=.2)


ULKONA = {"piha", "ymparys", "ymparys_kauka", "kuisti", "kuistin_valkoiset", "riekale", "karmi", "pala", "irtopala", "ovenpieli", "pielen_pala", "saleet"}


def varjovalo(o, teho, paikka=(0.0, 7.8, 4.45), hahmot=(), valaistavat=(), vain=None, ovi=None):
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
    for q in [ma, *hahmot, *([q for q in ovi.saranat.children_recursive if q.type == "MESH"] if ovi else [])]:      # myös ovilevy varjostaa: valokaista kapenee, kun ovi sulkeutuu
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


def sulkeutuu(t):
    """Ovi vedetään sisältä kiinni: lähtee loppuiskun ensimmäisellä lyönnillä ja on karmissa kolmannella, kovimmalla."""
    return 1 - min(1.0, max(0.0, (t - VETO + .02) / (KARMI - VETO + .02)) ** 1.35)


def _takaisin():
    """Hän huomaa varjon, kääntyy taloon päin ja tulee kohti: kaksi askelta lumella, raput yksi kerrallaan ja kuistille asti."""
    h1, h2, h3, h4, h5 = HU_F
    x, y = SEISOO
    A = AS.kaannos((x, y), 0.0, PI, h2 + .35, kesto=1.75, eka="L")
    ase = [(-.22, -2.52, PI), *[(q, r, PI) for q, r in zip((-.17, -.13, -.10), ASKELMA)], (-.08, -1.30, PI), (-.08, -1.30, PI)]
    return AS.jatkuu(A, ase, np.linspace(h3 + .95, h5 + .75, 6), leveys=.115)


ISA = (.19, .17)                                                                      # isä pysähtyy kynnykselle tähän: häntä ei näytetä, vain hänen varjonsa


def isan_varjo(o):
    """Isä tulee eteisen perältä lampun suunnasta ovelle, viisi askelta. Kamera ei näe häntä, mutta valo näkee: lähellä lamppua varjo on suuri ja pehmeä, ovella ihmisen muotoinen. Se pysähtyy kerran eikä liu'u."""
    h2 = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
    y0, n = 3.0, 5
    ase = [(ISA[0], y0 + (ISA[1] - y0) * (k + 1) / n, 0.0) for k in range(n)]
    A = AS.askeleet((ISA[0], y0), 0.0, [*ase, ase[-1]], [*np.linspace(o.t0 - .35, HU_F[0] + .55 * (HU_F[1] - HU_F[0]), n), HU_F[1] - .15])
    e2 = AS.Askellus(o, h2, lambda a, b: 0 * np.asarray(a, float) + LAT, A, kumara=.02, a=3.4, nop=.2, rauha=.9, kadet=.5)
    DE.nayttele(o, h2, e2, .3, kangas=False)
    for q in h2.osat:
        for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(q, a, False)
    return h2, e2


def k07(o):
    """ELOKUVAN YDIN, yksi otos isän silmin. Kamera kävelee pimeässä eteisessä kohti avointa ovea; ulkona valokaistassa Kullervo seisoo selin. Kävelijän varjo tulee kynnyksen yli lumelle, ensin suurena ja pehmeänä, tarkentuu ihmiseksi ja pysähtyy Kullervon varjon viereen, nimilaudan päälle: isä ja poika vierekkäin. Hän huomaa varjon, kääntyy hitaasti ja näkee, kenen se on: epäusko, toivo, melkein hymy. Hän tulee raput ylös. Loppuiskun kolmella lyönnillä ovi suljetaan hänen edestään, ja me jäämme pimeään sisäpuolelle."""
    h1, h2, h3, h4, h5 = HU_F
    A = _takaisin()
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), murtuu="poissa", lumipeite=True, auki=sulkeutuu, oven_valo=0.0, lukko=lukko_loppu, kuu=.34, valotus=1.0, rev=lambda t: 1.2 + .8 * float(S_(t, h2, h3 + 1)), kajo=.35)
    o.joka(lambda q, i: [setattr(v, "hide_render", True) for v in (ko.ta.oven_lamppu, ko.ta.oven_haja)])      # valo tulee yhdestä paikasta: kaukaa eteisen perältä
    pala = pala_lumeen(ko)
    h = mies(o, 2)
    e = AS.Askellus(o, h, lumi(o, ko), A, kumara=.05, a=2.2, nop=.15, rauha=.9, kadet=.5)
    isa, var = keho((.12, .30, LAT + 1.80)), keho((.34, -3.9, .1))
    al = S_(o.t, h2 - .30, h2 + .20) * (1 - S_(o.t, h2 + .75, h2 + 1.35))                  # ensin varjo lumella, sitten se, kenen varjo se on
    yl = S_(o.t, h2 + .85, h3 - .1)
    ka = var * (1 - yl)[:, None] + isa * yl[:, None]
    e.katso(ka, .55 * al + .80 * yl)
    e.katse(ka, np.maximum(al, yl))
    h.tuulessa((1.0, -.25), .42, puuska=.6)                                                    # järveltä käy tuuli: tukka lähtee kasvoilta sivulle, kun hän katsoo ovea
    DE.nayttele(o, h, e, .4)
    toi = lambda t: float(S_(t, h3 - .3, h3 + .9))
    la = lambda t: float(S_(t, VETO + .05, KARMI))
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .50 * (1 - .85 * toi(t)) + .6 * la(t), "toivo": 1.15 * toi(t)}, raapays=False)      # silmät auki ja kulmien sisäpäät ylhäällä: epäusko ja toivo. "ilo" siristäisi silmät ja näyttäisi omahyväiseltä
    huokaus(o, h, h1 - .3, voima=.8)                                                    # yksi henkäys kaukana; läheltä huuru peittäisi suun ja ilmeen
    h2_, e2 = isan_varjo(o)
    jaljet(o, ko, e, askelten_jaljet(_portailta()))
    palaa = lambda t: float(t < KARMI + .02)
    va_ = varjovalo(o, lambda t: 7600 * palaa(t), hahmot=[*h2_.osat, *h.osat, pala], ovi=ko.ta)
    va_.data.shadow_soft_size = .10
    for q in h.osat:
        va_.light_linking.receiver_collection.objects.unlink(q)
    ka_ = varjovalo(o, lambda t: (2100 - 900 * float(S_(t, h3 + .8, h5 + .5))) * palaa(t), hahmot=[*h2_.osat, *h.osat], vain=h.osat, ovi=ko.ta)
    ka_.data.shadow_soft_size = .30                                                      # isän varjon reuna on hänen kasvoillaan pehmeä
    b = DE.seuraa(o, h, (1.7, -1.9, 2.4), (0, 0, 1.5), 60, .8, (.48, .66, 1.0), "Kuun reuna")
    c = DE.seuraa(o, h, (.5, 2.4, 2.1), (0, 0, 1.45), 7, 1.4, (.62, .74, 1.0), "Taivaan kajo")
    AL.vain(o, (b, c), h.osat)
    vain_omat(o, h, (va_, ka_, b, c))
    DE._ei_heijastu(o)
    k, P2 = o.sile(h.P["head"], .9), o.sile(h2_.P["head"], .25)
    nou = lambda t: float(S_(t, h3 + .6, h5 + .9))                                        # kuva tiivistyy häneen sitä mukaa, kun hän nousee
    alas_ = lambda t: float(S_(t, h2 - .9, h2 + .3)) * (1 - float(S_(t, h2 + .9, h3 + .4)))    # hetki varjoille lumella
    def kam(t, i):
        i = min(i, len(k) - 1)
        p = P2[i]
        return np.array([.10 - .04 * nou(t), p[1] + .20, LAT + 1.66 - .06 * nou(t)]), k[i] + np.array([.18 * (1 - nou(t)), 0, -.62 * (1 - nou(t)) - .22 * alas_(t) + .0]), 24 + 6 * float(S_(t, h2, h3)) + 15 * nou(t)
    o.kamera(kam, 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.35)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 6.5 * float(S_(t, (VETO + KARMI) / 2, KARMI)) - 10.0 * float(t > KARMI)))      # valo loppuu oven mukana; ovi on kiinni: pimeää


# ---------- ovella ----------

OTSA = .150                                                                            # pään nivelestä oveen, kun otsa tai ohimo lepää ovessa (hiukset väliin)


def otsa_oveen(e, vali=OTSA, w=1.0):
    """Nojaa niin, että pää lepää ovessa: kulma ratkaistaan joka ruudulle, jalat ja polvet jäävät paikoilleen. w(n) = kuinka lähellä."""
    for _ in range(5):
        P = e.P()
        dz = (-(TA.OVI_Y - vali) - P["head"][:, 2]) * w                                    # kehon z = -y
        nojaa(e, np.clip(-dz / np.maximum(P["head"][:, 1] - P["spine05"][:, 1], .2), -.3, .3), luut={"spine05": .55, "spine04": .70, "spine03": .85, "spine02": .95, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": 1, "neck03": 1, "head": 1})
    return e


def paa(e, kaanto=0.0, alas=0.0, kallista=0.0):
    """Pään asento niskan nivelistä: kääntö sivulle, painuminen alas ja kallistus (rad, luku tai (n,))."""
    n = e.n
    x, y, z = (np.tile(q, (n, 1)) for q in ([-1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]))
    for ax, a in ((y, kaanto), (x, alas), (z, kallista)):
        e.kaanna({"neck01": .30, "neck02": .55, "neck03": .80, "head": 1.0}, M.kierto_akselista(ax, np.broadcast_to(a, (n,))))
    return e


POLVI, PAKIA = .078, .051                                                              # polvinivelen ja varpaan tyven korkeus lattiasta, kun ne lepäävät siinä
POLVET = -.150                                                                         # polvinivel ovesta: housut ja kangas mahtuvat väliin


def lysahtaa(e, w, istuu=.62):
    """Seisovasta polvilleen oven eteen: w(n) 0..1. Lantio putoaa, polvet kulkevat eteen ja alas lattian pintaan asti, päkiät jäävät maahan ja kantapää nousee. istuu = reisien kulma taakse (rad)."""
    P, n = e.P(), e.n
    w = np.broadcast_to(np.asarray(w, float), (n,))
    j = e.luut
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    l1 = float(np.linalg.norm(P["upperleg01.R"][0] - P["lowerleg01.R"][0]))
    l2 = float(np.linalg.norm(P["lowerleg01.R"][0] - P["foot.R"][0]))
    pz = -POLVET                                                                         # kehon z
    hy, hz = LAT + POLVI + l1 * math.cos(istuu), pz + l1 * math.sin(istuu)
    a = S_(w, 0, 1)
    e.L = e.L + np.column_stack([0 * a, a * (hy - lon[:, 1]), a * (hz - lon[:, 2])])
    ku = 1.12                                                                            # jalkaterän kierto, kun päkiä on maassa ja kantapää ylhäällä
    d = np.asarray(j["toe2-1.R"]["paa"]) - np.asarray(j["foot.R"]["paa"])
    pit, kor = math.hypot(d[0], d[2]), -d[1]
    ny = LAT + PAKIA + pit * math.sin(ku) + kor * math.cos(ku)                              # nilkan korkeus polvillaan
    nz = pz + math.sqrt(max(l2 ** 2 - (ny - LAT - POLVI) ** 2, .01))
    X = np.tile([-1.0, 0, 0], (n, 1))                                                     # kasvot oveen: + painaa varpaat alas
    for p, sg in (("L", -1), ("R", 1)):                                                   # oveen päin katsovan vasen on -x
        a0 = P[f"foot.{p}"]
        x1 = lon[:, 0] + sg * .105
        b = S_(w, .10, 1.0)
        koh = np.column_stack([a0[:, 0] + (x1 - a0[:, 0]) * b, a0[:, 1] + (ny - a0[:, 1]) * b, a0[:, 2] + (nz - a0[:, 2]) * b])
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], koh, np.ones(n), np.tile([sg * .10, -.30, -1.0], (n, 1)), tasan=True)
        R = M.kierto_akselista(X, ku * b)
        e.kaanna({f"foot.{p}": 1.0}, R)
        e.kaanna({l: .12 for l in e.G if l.startswith("toe") and l.endswith(p)}, R)
    return e


def ovea_vasten(o, h, ko, w=0.0, vaipuu=0.0, retkahdus=0.0, kaanto=-.62, y=-.50, x=.15):
    """Sama asento neljässä kuvassa: pää ovessa, kädet voimattomina sivuilla. Hän on oven oikeassa laidassa: valojuovasta jää näkyviin se puoli, jossa toinen seisoo. w = polvilleen 0..1, vaipuu = hartiat ja selkä antavat periksi, retkahdus = niska pettää."""
    e = ovella(o, h, ko.maa, y=y, x=x, a=2.9, nop=.05, rauha=1.0)
    n = e.n
    w, vaipuu, ret = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (w, vaipuu, retkahdus))
    lysahtaa(e, w)
    nojaa(e, .10 * vaipuu + .10 * w, luut={"spine03": .3, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .8, "neck03": .8, "head": .8})
    paa(e, kaanto, -.04 + .16 * vaipuu + .52 * ret, .10 + .14 * ret)
    otsa_oveen(e, OTSA + .018 * ret)
    e.rennot(PI, koukku=13.0 + 10.0 * float(np.max(w)))
    e.kadet_irti()
    for p, sg in (("L", 1), ("R", -1)):                                                   # polvillaan reidet ovat käsien tiellä: käsivarret roikkuvat niiden ulkopuolella
        e.kaanna({f"{l}.{p}": 1.0 for l in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")}, M.kierto_akselista(np.tile([0, 0, 1.0], (n, 1)), -sg * .085 * w))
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


def k08(o):
    """Suuri tauko. Ovi on kiinni, ja hän on väärällä puolella. Kasvot läheltä, ohimo ovea vasten. Silmät sulkeutuvat heti, kun hiljaisuus alkaa. Hän ei hengitä, eikä mikään liiku; tauon keskellä yksi pitkä uloshengitys."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=.0, murtuu="poissa", kuu=.5, valotus=1.05)
    h = mies(o, 2)
    te = o.t0 + .52 * (o.t1 - o.t0)
    e = ovea_vasten(o, h, ko, vaipuu=.8 * S_(o.t, te - .1, te + 1.3))
    e.katse(keho((1.6, -.50, LAT + 1.10)), 1.0)
    DE.nayttele(o, h, e, .45)
    h.ilmeile(o.ruudut, o.t, lambda t: {"kauhu": .30 * float(1 - S_(t, o.t0, o.t0 + .6)), "suru": .55 + .35 * float(S_(t, te, te + 1.0)), "kiinni": float(S_(t, o.t0 + .08, o.t0 + .50))}, raapays=False)
    huokaus(o, h, te, voima=.8)
    a = DE.seuraa(o, h, (1.5, -1.0, 2.0), (0, 0, 1.5), 40, .6, (.54, .69, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.5)
    o.kamera(lambda t, i: (np.array([1.22, -.62, LAT + 1.47]), k[0] + np.array([.02, .02, .00]), 62), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.09, .03, .02]), keinu=.10)


def k08b(o):
    """Ensimmäinen sointu: sama sivukuva kuin koputuksessa. Hän seisoo pää ovessa ja painuu soinnun aikana melkein huomaamatta. Huokauksella polvet pettävät, ja hän valuu ovea pitkin lankuille; sitten niska retkahtaa. Oven alla on yhä valoa."""
    h1 = T("loppuhuokaus_1")
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=.0, murtuu="poissa", kuu=.5, valotus=1.05)
    h = mies(o, 2)
    u = np.clip((o.t - h1 + .30) / 1.25, 0, 1)
    w = .06 * S_(o.t, o.t0 + .4, h1 - .3) + .94 * u ** 1.9 * (1 + .9 * (1 - u))             # kiihtyy kuin putoaminen, ovi jarruttaa
    ret = S_(o.t, h1 + .95, h1 + 1.45) - .14 * S_(o.t, h1 + 1.45, h1 + 1.85)
    e = ovea_vasten(o, h, ko, w, S_(o.t, o.t0, h1), ret)
    DE.nayttele(o, h, e, .45, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .95, "kiinni": 1.0}, raapays=False)
    huokaus(o, h, h1 + 1.0, voima=1.0)
    ku = DE.seuraa(o, h, (1.6, -2.4, 2.4), (0, 0, 1.0), 60, 1.2, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (ku,), h.osat)
    Valojuova(o, lambda t: .75, varjo_kynnyksella(9e9))
    DE._ei_heijastu(o)
    A, B, fl = SIVU
    s = lambda t: float(S_(t, h1 - .15, h1 + 1.7))
    o.kamera(lambda t, i: (A + [.30, -.32, -.10 - .42 * s(t)], B + [0, -.02, -.06 - .74 * s(t)], fl - 4 * s(t)), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.12)


def varjo_kynnyksella(lahto, kesto=1.1):
    """Yksi leveä varjo valojuovan näkyvän osan keskellä, paikallaan alusta asti. Hetkellä lahto hän astuu ovelta pois: varjo haalistuu paikaltaan kerran ja kokonaan. (Valojuova siirtäisi häipyvää varjoa sivulle; siirto kumotaan tässä.)"""
    def f(t):
        w = float(1 - S_(t, lahto, lahto + kesto))
        return [(x + .09 * (1 - w), w) for x in (-.285, -.165)]
    return f


def k09(o):
    """Toinen sointu: kynnys lattian tasalta. Hän on polvillaan, ja kämmenen päässä hänestä, oven toisella puolella, seisoo joku: valojuovassa on yksi leveä varjo, liikkumatta. Huokauksella se lähtee, kerran ja kokonaan, ja jäljelle jää pelkkä valo."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.45)
    h = mies(o, 2)
    e = ovea_vasten(o, h, ko, 1.0, 1.0, .86)
    DE.nayttele(o, h, e, .22, kangas=False)
    Valojuova(o, lambda t: .75, varjo_kynnyksella(tasan(alukkeet("loppuhuokaus_2"), 2)[0], 1.3))
    a = DE.seuraa(o, h, (-1.6, -1.4, 1.6), (0, 0, .3), 14, .9, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    A, B, f = KYNNYS
    o.kamera(lambda t, i: (A + [-.16, -.24, .08], B + [-.20, -.04, .06], 42), 4.0, lambda t, i: np.array([-.22, 0, LAT + .06]), keinu=.08)


def k10(o):
    """Kolmas sointu: laaja kuva pihalta. Suuri pimeä talo ja sen ovella polvillaan pieni ihminen; edessä lumessa hänen nimensä. Huokauksella valo oven alta sammuu: sisällä mentiin nukkumaan."""
    hk = T("loppuhuokaus_3")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=True, kuu=.50, valotus=1.05)
    h = mies(o, 1)
    e = ovea_vasten(o, h, ko, 1.0, 1.0, .86)
    DE.nayttele(o, h, e, .22, kangas=False)
    pp = ko.ta.pala_paikka()
    pala_lumeen(ko, .016)
    jaljet(o, ko, None, askelten_jaljet(_portailta()), askelten_jaljet(_takaisin()))
    Valojuova(o, lambda t: 1.5 * float(1 - S_(t, hk, hk + .10)), lambda t: [(0, 0.0), (0, 0.0)])
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 9, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    a = DE.seuraa(o, h, (-1.6, -3.0, 2.0), (0, 0, .5), 26, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (np.array([-1.5, -8.2 - .5 * S_(t, o.t0, o.t1), 1.25]), np.array([.22, 0, 1.55]), 27), None, keinu=.10)


# ---------- lähtö ----------

PIHALLA = (-1.0, -6.2)                                                                 # tässä hän katsoo avainta


def _lahto():
    """Hän on lähtenyt ovelta: raput alas ja laudan ohi pihalle. Askelten hetket ovat ennen loppukuviota, joten kuvissa näkyvät vain jäljet."""
    P_ = [(-.10, -1.18), *[(-.14, r) for r in ASKELMA[::-1]], *AS.polku([(-.16, -2.45), (-.55, -4.2), PIHALLA], 7)]
    t1 = T("loppukuvio") - 2.5
    return AS.askeleet((-.10, -.80), 0.0, [*P_, (*PIHALLA, 0.0)], t1 - .8 * np.arange(len(P_) + 1)[::-1])


POIS = -.34                                                                             # lähtösuunta: kameran ohi, ei sitä kohti


LOPPUVALO = 4.55                                                                       # sekuntia viimeisen soinnun alusta kuvan loppuun: sointu soi ensimmäiset, sitten palaa vain ikkuna


def _poispain(o):
    """Toisesta näppäyksestä hän kävelee: raskaita askelia viistosti kameran ohi ja pois talolta. Askelia on niin monta kuin aikaan mahtuu, eikä hän pysähdy ennen kuin kuva on musta."""
    t0, t1 = T("loppu_nappays_2") + .50, T("viimeinen") + LOPPUVALO + .4
    n = max(3, int(round((t1 - t0) / .80)))
    x, y = PIHALLA
    s, c = math.sin(POIS), math.cos(POIS)
    return AS.jatkuu(_lahto(), [(x + .56 * s * (k + 1), y - .56 * c * (k + 1), POIS * min(1, (k + 1) / 2)) for k in range(n)], np.linspace(t0, t1, n))


class Hiutale:
    """Yksi lumihiutale laskeutuu kämmenelle ja sulaa pisaraksi: iho on lämmin. Kulkee käden mukana."""
    def __init__(self, o, av, t0, siirto):
        m = N.aine("Hiutale", (.92, .95, 1.0), .25)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.6, .75, 1, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12
        V, F = [], []
        def tikku(a, b, w):
            a, b = np.array(a), np.array(b)
            d = (b - a) / np.linalg.norm(b - a)
            s, k = np.array([-d[1], d[0]]) * w, len(V)
            for q, z in ((a - s, 0), (a + s, 0), (b + s, 0), (b - s, 0)):
                V.append((z, *q))
            F.append((k, k + 1, k + 2, k + 3))
        for j in range(6):
            u = np.array([math.cos(j * PI / 3 + .2), math.sin(j * PI / 3 + .2)])
            tikku(u * 0, u * .0026, .00016)
            for r_ in (.0012, .0018):
                for sg in (-1, 1):
                    c, s = math.cos(sg * PI / 3), math.sin(sg * PI / 3)
                    tikku(u * r_, u * r_ + np.array([c * u[0] - s * u[1], s * u[0] + c * u[1]]) * .0009, .00012)
        self.h = PY.Q.verkko("hiutale", V, F, m)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=.0013)
        self.p = bpy.context.object
        v = N.aine("Sulanut pisara", (.75, .82, .90), .04)
        v.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .85
        self.p.data.materials.append(v)
        for q in self.p.data.polygons:
            q.use_smooth = True
        self.av, self.t0, self.siirto = av, t0, np.array(siirto, float)
        o.joka(self.paivita)

    def paivita(self, t, i):
        from mathutils import Matrix
        W = np.array(self.av.matrix_world)
        a = t - self.t0
        c = W[:3, 3] + W[:3, :3] @ self.siirto                                            # siirto avaimen akseleissa: x = kämmenestä ulos
        y = max(0.0, -a) * .16                                                            # leijuu alas käden päälle
        c = c + np.array([.05 * math.sin(a * 2.1) * min(1, y * 14), .03 * math.sin(a * 1.4 + 1) * min(1, y * 14), y])
        s = float(1 - S_(a, .45, 1.7))
        R = W[:3, :3]
        L_ = lambda k: Matrix([[*map(float, R[q] * k), float(c[q])] for q in range(3)] + [[0, 0, 0, 1]])
        self.h.matrix_world, self.p.matrix_world = L_(np.array([1, max(s, .01), max(s, .01)]) * 1.5), L_(np.array([.38, 1, 1]) * max(.01, 1 - s))
        self.h.hide_render, self.p.hide_render = s < .03 or a < -1.6, s > .97


def ruhjeet(h):
    """Rystyset ovat hakkaamisesta rikki: kuivunut veri nivelten päällä ja nyrkin syrjässä. Ihon oma rystyskartta kertoo paikan, kohina repii reunan."""
    for m in {s.material for s in h.ob.material_slots if s.material and s.material.name.startswith("Iho")}:
        nt = m.node_tree
        b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
        s = type(PY.uusi("Apu")[1])(nt)
        p = s.attr("lepo")
        w = s.m("MULTIPLY", s.ala(s.m("ADD", s.m("MULTIPLY", s.attr("rysty", "Fac"), s.m("SUBTRACT", 1, s.attr("kammen", "Fac"))), s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(p, 170, 4, .6), .5), 1.1)), .26, .46), s.attr("kasi", "Fac"))
        vanha = b.inputs["Base Color"].links[0].from_socket
        nt.links.new(s.vari(s.m("MULTIPLY", w, .80), vanha, (.17, .012, .010)), b.inputs["Base Color"])


def k10b(o):
    """Loppukuvio: hänen olkansa yli kämmenelle. Siinä on vanha avain, joka ei sovi enää mihinkään. Käsi vapisee vähän. Lumihiutale laskeutuu iholle ja sulaa. Näppäyksellä sormet sulkeutuvat avaimen yli, peukalo viimeisenä, ja avain jää nyrkin sisään. Vasta sitten käsi kääntyy hiukan, ja rikki lyödyt rystyset näkyvät."""
    n1 = T("loppu_nappays_1")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.46, valotus=1.05, lumipeite=True)
    h = mies(o, 2)
    e = AS.Askellus(o, h, lumi(o, ko), _lahto(), kumara=.05, a=2.2, nop=.15, rauha=.9)
    t = o.t
    ki = n1 + .95                                                                        # nyrkki on kiinni
    vap = .0011 * np.sin(t * 2 * PI * 7.3) * (.6 + .4 * np.sin(t * 1.7)) + .0007 * np.sin(t * 2 * PI * 9.1 + 1)      # fysiologinen vapina 7-9 Hz, alle kaksi milliä
    e.kammenelle("R", 0.0, 1.0, korkeus=(-.235 + vap + .006 * np.sin(t * 2 * PI / 4.2) - .012 * S_(t, n1 - .10, ki))[:, None], eteen=.31, sisaan=.13, kallista=12.0)
    P = e.P()
    ak = P["wrist.R"] - P["lowerarm01.R"]
    e.kaanna({"lowerarm02.R": .55, "wrist.R": 1.0}, M.kierto_akselista(ak, -KAANTO * S_(t, ki + .15, ki + 1.4)))
    ka = P["wrist.R"] + np.array([.06, 0, .1])
    e.katso(ka, .62)
    e.katse(ka, 1.0)
    elo = lambda q: .17 + .030 * math.sin(q * .9) + .018 * math.sin(q * 2.3 + 1) + .008 * math.sin(q * 41)      # sormet elävät
    DE.nayttele(o, h, e, (.35, elo), kangas=False)
    nyrkki_kiinni(h, o, lambda q, s: float(S_(q, ki - .50, ki + .25) if s == 1 else S_(q, n1 - .10 + .05 * (5 - s), ki - .30 + .05 * (5 - s))))      # pikkusormi ensin, peukalo viimeisenä
    ruhjeet(h)
    av = avain(o, h, siirto=AVAIN[0], kiinni=lambda q: float(q > ki + .25), kulma=AVAIN[1])      # poikittain kämmenen kuopassa sormien tyven alla: sormet sulkeutuvat sen yli, eikä mikään osa jää nyrkin ulkopuolelle
    for q in av.children:
        q.scale = (AVAIN[2],) * 3
    Hiutale(o, av, o.t0 + .42 * (n1 - o.t0), AVAIN[3])
    W, F1 = h.P["wrist.R"], h.P["finger3-1.R"]
    va = N.valo(o.s, (0, 0, 2), (0, 0, 1), 8, 1.0, (.80, .87, 1.0), "Kuu avaimessa")       # iso valo: pienestä sormien varjot näyttivät lialta sormenpäissä
    va.visible_glossy = False
    kes = lambda i: (W[min(i, len(W) - 1)] + F1[min(i, len(F1) - 1)]) / 2
    ks = o.sile((W + F1) / 2, .8)
    o.joka(lambda t, i: (setattr(va, "location", tuple(kes(i) + [-.75, .10, .85])), N.kohti(va, tuple(kes(i)))))
    a = DE.seuraa(o, h, (-2.2, -1.0, 1.8), (0, 0, 1.3), 18, 1.4, (.74, .83, 1.0), "Kuutamo")
    AL.vain(o, (va, a), [*h.osat, *av.children])
    DE._ei_heijastu(o)
    jaljet(o, ko, e)
    k = o.sile(h.P["head"], 1.6)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-.26, .04 - .05 * S_(t, o.t0, o.t1), .10]), ks[min(i, len(ks) - 1)] + np.array([.0, -.042, .0]), 50), 3.2, lambda t, i: kes(i), keinu=.2)


KAANTO = .45                                                                           # nyrkin kääntö sulkeutumisen jälkeen (rad): rystyset näkyviin, ranne ei väänny ympäri
AVAIN = ((.0130, -.0245, .004), (.978, .21), .74, (.001, -.026, .030))                     # avaimen siirto kämmenellä, suunta, koko; hiutaleen paikka avaimesta


def k11(o):
    """Toinen näppäys: hän kävelee pois talolta viistosti kameran ohi, pää painuksissa, avain nyrkissä. Viimeisellä soinnulla ikkunaan hänen takanaan syttyy valo. Hän ei näe sitä. Yö tummuu soinnun mukana, ja hiljaisuudessa palaa enää ikkuna. Sitten sekin sammuu."""
    n2, vi, lo = T("loppu_nappays_2"), T("viimeinen"), T("viimeinen", True)
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.50, valotus=1.05, lumipeite=True)
    h = mies(o, 2)
    e = AS.Askellus(o, h, lumi(o, ko), _poispain(o), kumara=.24, a=2.2, nop=.15, rauha=.8, kadet=.7)
    P = e.P()["head"]
    maa_ = P + np.array([math.sin(POIS) * .9 - .15, -1.15, math.cos(POIS) * .9])            # katse lumessa jalkojen edessä
    e.katso(maa_, .62)
    e.katse(maa_, 1.0)
    DE.nayttele(o, h, e, (.5, .93), kangas=False)
    nyrkki_kiinni(h, o, lambda q, s: 1.0)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": 1.0, "vakava": .3})
    ruhjeet(h)
    HU.Huuru(o, h, vali=2.6, voima=.5)
    a = DE.seuraa(o, h, (-2.4, -1.4, 1.9), (0, 0, 1.4), 26, .6, (.74, .83, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (1.7, 1.9, 2.3), (0, 0, 1.45), 150, .7, (.60, .74, 1.0), "Reunavalo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    pala_lumeen(ko, .016)
    jaljet(o, ko, e, askelten_jaljet(_portailta()), askelten_jaljet(_takaisin()))
    w = lambda t: float(S_(t, vi + .15, vi + .75))                                        # terävyys siirtyy ikkunaan, kun se syttyy
    x, y = PIHALLA
    hq = h.P["head"]
    o.kamera(lambda t, i: (np.array([x + .55, y - 5.9, 1.28]), np.array([x - .25, y, 1.55]), 36), 2.8, lambda t, i: hq[min(i, len(hq) - 1)] * (1 - w(t)) + np.array([2.6, 0, 2.0]) * w(t), keinu=.2)
    ko.ta.levita_led(lambda t: 1 + 3.5 * (1 - w(t)))
    muut = [(v.data, v.data.energy) for v in o.s.objects if v.type == "LIGHT" and not any(q in v.name.lower() for q in ("kkuna", "lukko", "lukon", "led"))]      # kuu ja taivas sammuvat, ikkunan valo jää
    nt, kerroin = o.s.world.node_tree, []
    for q in [q for q in nt.nodes if q.type in ("BACKGROUND", "VOLUME_SCATTER", "PRINCIPLED_VOLUME")]:
        so = q.inputs["Strength" if q.type == "BACKGROUND" else "Density"]
        k_ = nt.nodes.new("ShaderNodeMath")
        k_.operation, k_.inputs[0].default_value, k_.inputs[1].default_value = "MULTIPLY", so.default_value, 1.0
        if so.is_linked:
            nt.links.new(so.links[0].from_socket, k_.inputs[0])
        nt.links.new(k_.outputs[0], so)
        kerroin.append(k_.inputs[1])

    def tummuu(t, i):
        y = 1 - .985 * float(S_(t, vi + .75, lo + 1.1))
        for v, e_ in muut:
            v.energy = e_ * y
        for q in kerroin:
            q.default_value = y
        o.s.view_settings.exposure = o.valotus - 12.0 * max(0.0, min(1.0, (t - vi - 3.1) / 1.2)) ** 2
    o.joka(tummuu)


LISTA = [("k01", T("kooda") - .30, k01),
         ("k02", T("kooda_kohotahti") - .03, k02),
         ("k03", T("kooda_lasku") - .04, k03),
         ("k04", T("kooda_huokaukset"), k04),
         ("k05", T("kooda_2") - .09, k05),
         ("k05b", KASVOT, k05b),
         ("k06", T("kooda_basso_laskee"), k06),
         ("k07", T("F_huokaukset") + .35, k07),
         ("k08", T("suuri_tauko"), k08),
         ("k08b", T("sointu_1"), k08b),
         ("k09", T("sointu_2"), k09),
         ("k10", T("sointu_3"), k10),
         ("k10b", T("loppukuvio"), k10b),
         ("k11", T("loppu_nappays_2") - .04, k11)]
