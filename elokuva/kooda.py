"""Kooda ja loppu ovella. Otokset ajetaan jaksona ELOKUVA=koti.
Kaari: hän lyö ja kiroaa, taivas vastaa · hän rikkoo oman nimensä irti · ovi aukeaa ilman iskua, isän varjo asettuu hänen varjonsa viereen, ja ovi suljetaan · polvet pettävät · hän lähtee, eikä näe, että ikkunaan syttyy valo."""
from kotipiha import *
import keho as K
import takki as TK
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


NYRKKI = {(1, 1): (0.093, 0.128, -0.029), (1, 2): (0.598, 0.277, 0.346), (1, 3): (0.567, 0.485, 0.28),
          (2, 1): (1.044, -0.419, -0.639), (2, 2): (0.719, -1.251, -0.616), (2, 3): (0.376, -0.622, -0.454),
          (3, 1): (0.528, -0.561, -0.858), (3, 2): (0.633, -0.922, -1.205), (3, 3): (0.254, -0.469, -0.604),
          (4, 1): (0.304, -0.529, -1.014), (4, 2): (0.631, -0.593, -1.418), (4, 3): (0.259, -0.324, -0.672),
          (5, 1): (0.006, -0.525, -1.005), (5, 2): (0.419, -0.243, -1.569), (5, 3): (0.271, -0.2, -0.813)}      # avaimen ympärille puristunut nyrkki, kiertovektorit nivelittäin (vasen käsi, lepoasennon akselit). Laskettu ihon pinnasta: tyvinivelet suorassa kulmassa, keskijäsenet kämmenen suuntaisina, kärjet kämmentä vasten, peukalo etu- ja keskisormen päällä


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
        kv = [np.array(Quaternion([c.evaluate(float(r)) for c in fc]).normalized().slerp(lop, min(1.0, float(w(t, s))))) for r, t in zip(o.ruudut, o.t)]
        for c in fc:
            a.fcurves.remove(c)
        h._kayra(a, polku, o.ruudut, np.array(kv))


def nyrkit(h, o, puolet="LR", koukku=.95):
    """Nyrkit kiinni loppuun asti, etusormikin."""
    for p in puolet:
        etusormi(h, o, lambda t: koukku, p)


def _kiroukseen():
    """Ovelta rappusille yhtenä liikkeenä k01:n lopusta k02:een: hän työntyy irti ovesta, kääntyy oikean olkansa kautta ulospäin ja astuu portaille. Leikkaus on kesken askelen, ja viimeinen askel osuu oktaavin huippuun."""
    ks, hu = T("kooda_kohotahti"), T("kooda_oktaavi")
    d = hu - ks
    ase = [(.05, -.72, PI - .80), (.13, -.98, PI - 1.60), (.26, -1.24, 1.15), (.36, ASKELMA[2] - .02, 1.02), (*KIROUS, SUUNTA), (*KIROUS, SUUNTA)]
    return AS.askeleet((.02, -.66), PI, ase, [ks - .78, ks - .36, ks + .04 * d, ks + .52 * d, hu + .02, hu + .50], eka="R", leveys=.13)


SUUNTA = 1.02                                                                          # kirouksessa hän on selin järven taivaaseen, kasvot viistosti kameraan
KIROUS = (.44, ASKELMA[1] - .04)                                                          # ja seisoo keskimmäisellä askelmalla


def _taivaan_hetket():
    """Koodan taivas musiikin hetkistä: (verhojen syttyminen, säteiden pituus, koko taivaan kirkkaus)."""
    a, k, ok, pa, la, hu, j2, ba, F, lo = (T(n) for n in ("kooda", "kooda_kohotahti", "kooda_oktaavi", "kooda_patarumpu", "kooda_lasku", "kooda_huokaukset", "kooda_2", "kooda_basso_laskee", "F_duuri", "loppuisku"))
    sytty = [(a - .05, 7.5, 1.3), (a + .55, 4.6, 1.5), (k - .90, 4.6, 1.4), (k + .10, 4.8, 1.1), (k - .15, 4.2, 1.2), (ok - .30, 3.0, 1.0)]      # verho kerrallaan: (alku, kuinka nopeasti valo juoksee verhoa pitkin 100 km/s, kuinka kauan yksi kohta syttyy)
    sateet = [(a + 1.0, .08), (k - .45, .18), (k + .05, .30), (ok, .85), (ok + .85, 1.12), (pa, 1.0), (hu - 1.7, .9), (ba, .7)]                      # ensin matala tasainen kaari; säteet nousevat kohotahdilla ja yltävät pään päälle oktaavilla
    teho = [(a - .1, 0), (a + 1.3, .9), (k - .15, 1.25), (k + .55, 1.45), (ok, 1.75), (ok + .85, 2.2), (pa, 2.05), (la, 1.95), (hu - 1.7, 1.7), (j2, 1.4), (ba, .85), (F, .55), (lo, .9)]
    return sytty, sateet, teho


class KoodanTaivas(J.Taivaanpalo):
    """Koodan revontulet täyttävät koko taivaan joka suunnassa, johon kamerat katsovat, ja **syttyvät niin kuin oikeasti** (Niko 27.12.2026: "ne niinku vaan ilmestyy", "ei ne tolla tavalla syty", "ei ole koko taivaan revontulet"):
    ensimmäisestä soinnusta matala kaari järven yllä, valo juoksee sitä pitkin kumpaankin suuntaan, seuraava kaari syttyy sen yläpuolelle, kohotahdilla säteet nousevat, ja oktaavilla palaa kaikki pään päälle asti. Sen jälkeen taivas elää fraasin mukana ja rauhoittuu F-duuriin.
    Moottori on sama kuin ennen (jarvi.Taivaanpalo); täällä on vain koodan omat verhot ja syttyminen."""
    VERHOT = [([(12, -11), (5, -12.5), (-3, -12), (-9.5, -9), (-13, -3.5), (-13, 2.5), (-10.5, 8.5), (-5, 12), (4, 13)], 1.0, .44, .95, .75),                  # kaukana taivaanrannassa: näkyy myös kuvissa, joissa taivasta on vain kaistale
              ([(9, -6), (4, -7.4), (-1, -7.7), (-5, -6.1), (-7.3, -2.6), (-7.7, 1.6), (-6, 5.6), (-2, 8), (4, 9)], .95, .42, .60, .65),
              ([(7, -3.2), (3.5, -4.4), (.2, -4.6), (-2.7, -3.5), (-4.4, -1.1), (-4.6, 1.8), (-3.2, 4.4), (0, 5.4), (5, 5)], 1.0, .47, .62, .9),
              ([(5, -1.2), (2.4, -2.3), (0, -2.8), (-1.9, -2.0), (-2.7, -.3), (-2.4, 1.7), (-.8, 2.8), (1.5, 2.6), (4, 1.4)], .9, .50, .55, 1.1),
              ([(-2.6, -6.0), (-3.4, -3.4), (-5.6, -1.6), (-6.0, .6), (-3.7, 1.3), (-3.5, 3.4), (-6.5, 6.5)], .75, .45, .45, .8),
              ([(1.6, -1.6), (.2, -1.1), (-1.0, -.4), (-.6, .7), (.5, .6), (1.0, -.3), (2.6, .4)], .8, .4, .5, 1.0)]                                  # suoraan pään päällä: valaisee lumen

    def __init__(self, o, verhoja=6, teho=1.0, **k):
        self.sytty, self.sateet, _ = _taivaan_hetket()
        super().__init__(o, len(self.VERHOT), teho, **k)

    def _kartta(self, t):
        self._nro = iter(self.sytty)
        F = super()._kartta(t)
        F[1] *= float(np.interp(t, *zip(*self.sateet)))
        return F

    def _voima(self, L, L0, t):
        a, v, k = next(self._nro)
        x = (t - a - np.abs(L - L0) / v) / k                                              # syttymisen rintama kulkee verhoa pitkin; sen reuna on hetken kirkkaampi
        s = lambda y: np.clip(y, 0, 1) ** 2 * (3 - 2 * np.clip(y, 0, 1))
        return super()._voima(L, L0, t) * s(x) + (.55 * np.exp(-((x - .55) / .35) ** 2) * s(1.5 * x) if t < a + 6 else 0)


def taivas_palaa(t):
    """Koko taivaan kirkkaus 0..2,2 hetkellä t; kirkkaampi haalistuisi valkoiseksi."""
    return float(np.interp(t, *zip(*_taivaan_hetket()[2])))


def palava_koti(o, kajo, **k):
    """Koti, jonka yllä palavat koodan revontulet. kajo = kuinka paljon taivas valaisee lunta, taloa ja häntä."""
    vanha, J.Taivaanpalo = J.Taivaanpalo, KoodanTaivas
    try:
        return Koti(o, rev=taivas_palaa, kajo=kajo, **k)
    finally:
        J.Taivaanpalo = vanha


def k01(o):
    """KOODA. Nyrkki on jo koholla, kun kuva alkaa, ja ensimmäinen sointu on ensimmäinen lyönti: ovi pysäyttää hänet, ja katoksen lumi putoaa hänen takanaan valkoisena seinänä. Hän jää nyrkkiensä varaan ja nostaa päänsä: ovi ei vastaa. Hän työntyy irti ja lähtee kääntymään ulospäin; liike jatkuu leikkauksen yli."""
    t, k = LYO, T("kooda_kohotahti")
    ko = palava_koti(o, .9, kuu=.62, valotus=1.15, iskut=iskut_oveen(), railon_valo=railon_valo, luisu=None)      # ensimmäisestä lyönnistä järven ylle syttyy matala kaari; katon lumi lähtee vasta seuraavassa kuvassa
    h = mies(o, 2)
    e = AS.Askellus(o, h, ko.maa, AS.askeleet((.02, -.66), PI, [(.02, -.66)], [o.t0 - 6]), kumara=.04, a=2.4, nop=.4, rauha=.4, kadet=.5)      # hän jää nojaamaan oveen; kääntyminen jää leikkauksen taakse
    P0 = {q: np.array(x) for q, x in e.P().items() if q.startswith("foot.")}
    ir = 0 * o.t                                                                         # nyrkit pysyvät ovessa leikkaukseen asti
    n = S_(o.t, t - .16, t + .01) * (1 - .45 * S_(o.t, t + .30, t + .80)) * (1 - ir)       # iskun jälkeen hän jää nyrkkiensä varaan, ei kimpoa irti
    e.L[:, 2] -= .11 * n
    nojaa(e, .04 * (1 - ir) + .22 * n)
    nojaa(e, .20 * S_(o.t, t + .12, t + .45) * (1 - S_(o.t, k - 1.20, k - .25)), luut={"neck01": .3, "neck02": .6, "neck03": .85, "head": 1.0})
    jalat_paikallaan(e, P0)
    lyo_ovea(e, [t], 1.55, w=1 - ir, veto=.27)
    e.katse(keho((0, .4, LAT + 1.6)), 1 - ir)
    DE.nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0 - .3 * float(S_(q, t + .5, k - 1.0) * (1 - S_(q, k - .6, k))), "huuto": .75 * float(S_(q, t - .25, t) * (1 - S_(q, t + .45, t + 1.1))), "suru": .45}, raapays=False)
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


H.ILMEET["tuska"] = H._LR("eyebrows-*-inner-up", 1.05) + H._LR("eyebrows-*-down", .55) + H._LR("eye-*-slit", .80) + H._LR("eye-*-closure", .26) + H._LR("nose-*-elevation", .35) + H._LR("nose-*-dilatation", .8) + [("mouth-open", 1.0), ("mouth-upward-retraction", .30), ("mouth-depression-retraction", .30), ("mouth-depression", .30)]      # huuto, joka sattuu: kulmien sisäpäät ylhäällä, silmät melkein kiinni, suu auki mutta hampaat eivät irvessä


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
        self.valo.data.energy, self.valo.hide_render = 300 * w, w < 1e-3                     # kirkkaampi leimautti kuusen yhden ruudun ajaksi


def k02(o):
    """KULLERVON KIROUS, koko osan huippu: puolikuva edestä, ja kaikki on siinä yhtä aikaa. Kohotahdilla hän on kääntynyt ovelta rappusille; hänen takanaan hangen rajaa pitkin juoksee tulikettu, matala kipinävana. Oktaavin huipulla hän paiskaa kätensä auki taivasta vasten nyrkit puristettuina (sama ele kuin auringossa y19b, nyt raivona), pää takana, tukka lentää, hän huutaa, ja koko taivas hänen takanaan syttyy ensimmäisen kerran. Kasvot pysyvät kuvassa patarumpuun asti; silloin katon lumi vyöryy hänen vierestään maahan."""
    ks, hu = T("kooda_kohotahti"), T("kooda_oktaavi")
    pa = T("kooda_patarumpu")
    ko = palava_koti(o, .9, pilvi=.13, luisu=pa - .38, kuu=.85, iskut=iskut_oveen(), railon_valo=railon_valo)
    h = mies(o, 2)
    su = SUUNTA
    F0, V0 = np.array([math.sin(su), -math.cos(su)]), np.array([math.cos(su), math.sin(su)])      # eteen, hänen vasemmalleen
    h.tuulessa(tuple(.86 * V0 - .50 * F0), puuska=.16, ohenna=False, voima=lambda t: .30 + 1.95 * S_(t, hu - o.t0 - .30, hu - o.t0 + .15) * (.88 + .12 * np.exp(-np.maximum(t - (hu - o.t0), 0) / 1.1)))      # tuuli käy hänen oikealtaan: tukka lentää pois kasvoilta, kun taivas syttyy
    e = AS.Askellus(o, h, ko.maa, _kiroukseen(), kumara=0.0, a=1.6, nop=.2, rauha=.6, kadet=.4)
    # ylävartalo oikeasta riidasta (CMU 19_10): ihminen paiskaa kätensä auki ja ylös puolessa sekunnissa. Huippu oktaavilla; siitä ele jatkuu hitaasti. Laskettu nyrkki repi hartiat ja teki paidasta putken (Niko, katselu 6)
    e = HA.tallenteesta(e, h, "19_10", [(hu - .66, 11.62), (hu + .04, 12.26), (hu + 1.4, 12.33), (o.t1 + .5, 12.38)], S_(o.t, ks - .05, hu - .42), su, KIROUS)
    paa_taakse(e, su, o.t, S_(o.t, ks + .05, hu + .10), np.radians(27 + 7 * S_(o.t, hu, o.t1)))
    DE.nayttele(o, h, e, .95)                                                              # kangas päällä: ilman sitä neule on jäykkä putki
    H.kaula_kauluksen_alle(h)
    if H.TARKKA:                                                                           # 4K: lentävä tukka erottuu suortuviksi vain ilman liike-epäterävyyttä ja kahdeksalla näytteellä; kahdella se on huopaa
        h.hius.cycles.use_motion_blur = h.hius.cycles.use_deform_motion = False
    tukka_lentaa(h, o, .88 * V0 - .38 * F0, F0, lambda t: S_(t, hu - .30, hu + .20))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .7 * (1 - float(S_(t, hu - .35, hu + .05))), "tuska": float(S_(t, hu - .30, hu + .04)), "suru": .35}, raapays=False)
    Tulikettu(o, ko.maa.maa, [(-40, -9), (-27, -7), (-15, -3.2), (-7, 2.0), (-5, 7.9), (7, 7.9), (16, 4.4), (28, -2)], ks - .15, hu + .12)
    a = DE.seuraa(o, h, (2.6, -3.2, 2.0), (0, 0, 1.5), 78, .9, (.60, .80, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (-1.7, -1.3, 3.0), (0, 0, 1.6), 0, 1.4, (.30, 1.0, .62), "Taivaan valo")
    c = DE.seuraa(o, h, (1.9, -.7, 2.5), (.15, 0, 1.75), 0, 1.0, (.62, .95, .84), "Taivaan valo tukassa")      # lentävä tukka erottuu mustasta seinästä
    AL.vain(o, (a, b, c), h.osat)
    o.joka(lambda t, i: [setattr(q.data, "energy", w_ * (taivas_palaa(t) / 2.2) ** 1.5) for q, w_ in ((b, 90), (c, 17))])      # taivaan valo hänessä kasvaa taivaan mukana
    DE._ei_heijastu(o)
    jaljet(o, ko, None, TULOJALJET)
    f = lambda t: .02 * math.exp(-max(t - hu, 0) * 2.6) * math.sin((t - hu) * 40) * (t >= hu)
    w = lambda t: float(S_(t, ks, o.t1))                                                   # kamera painuu hitaasti häntä kohti: ilme on kuvan asia
    k0, k1, g0, g1 = np.array([4.05, -2.55, 1.26]), np.array([3.35, -2.42, 1.34]), np.array([.12, -1.80, 1.98]), np.array([.18, -1.88, 2.06])      # kauempana ja vähän sivummalta: molemmat kädet ja taivas mahtuvat kuvaan
    lumi_peittaa(o, k1, g1)
    o.kamera(lambda t, i: (k0 + (k1 - k0) * w(t) + [0, 0, f(t)], g0 + (g1 - g0) * w(t) + [0, 0, f(t)], 41), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.25)


def paa_taakse(e, su, t, w, nosto):
    """Pää kirouksessa: leuka ylös ja pysyy siellä, kasvot viistosti kameraan. Kulma määrätään maailmasta (nosto rad vaakatasosta), koska kävelyn oma niskan liike painoi sen muuten takaisin pystyyn."""
    y = su - .02 + .05 * np.sin(t * 2.3)                                                  # pieni elävä liike huudossa
    n = nosto + .018 * np.sin(t * 9) + .02 * np.sin(t * 3.1)
    f = np.stack([np.sin(y) * np.cos(n), np.sin(n), np.cos(y) * np.cos(n)], 1)
    s = np.stack([np.cos(y), 0 * y, -np.sin(y)], 1)
    k = np.cross(f, s)
    c = -.10                                                                             # kallistuu hiukan nyrkistä poispäin
    H0 = np.stack([s * np.cos(c) + k * np.sin(c), k * np.cos(c) - s * np.sin(c), f], 2)
    R = np.einsum("nij,nkj->nik", H0, e.G["head"])
    a = np.arccos(np.clip((R.trace(axis1=1, axis2=2) - 1) / 2, -1, 1))
    ax = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1)
    for l, q in (("neck01", .30), ("neck02", .55), ("neck03", .80), ("head", 1.0)):
        e.G[l] = M.kierto_akselista(ax, a * w * q) @ e.G[l]
    e.katse(e.P()["head"] + np.einsum("nij,j->ni", e.G["head"], [-.8, -.6, 6.0]))                # silmät kääntyvät pään mukana, nyrkkiä ja taivasta kohti: muuten niistä näkyy vain valkuainen


def tukka_lentaa(h, o, tuuli, eteen, w):
    """Myrskytuuli tukassa niin kuin maalauksessa: suortuvat irtoavat päästä ja lentävät vaakasuoraan tuulen mukana. tuuli, eteen = suunnat (x, y), w(t) 0..1. Kutsutaan esityksen jälkeen: otteet kirjoitetaan heilurin päälle, joten lähtö on tukan oma liike."""
    from mathutils import Quaternion
    a = h.arm.animation_data.action
    W = np.r_[np.asarray(tuuli, float), .16]
    W /= np.linalg.norm(W)
    Fe = np.r_[np.asarray(eteen, float), 0]
    f0 = h.Gb["head"] @ (H.C @ np.array([0, 0, 1.0]))
    L, n = h.hius_lepo, len(o.t)
    kv = lambda R: Quaternion(H.Matrix(R.tolist()).to_quaternion())
    ww = np.array([float(w(t)) for t in o.t])
    for t, (vahvuus, matka) in enumerate(((.34, .012), (.80, .055), (1.0, .115)), 1):
        for k in range(H.SEKTORIT):
            kul = 2 * math.pi * k / H.SEKTORIT
            ul = H.C @ np.array([math.sin(kul), 0, math.cos(kul)])
            nimi = f'pose.bones["hius{t}_{k}"]'
            fq = [a.fcurves.find(nimi + ".rotation_quaternion", index=i) for i in range(4)]
            fl = [a.fcurves.find(nimi + ".location", index=i) for i in range(3)]
            Q, S = [], []
            for i, (r, tt) in enumerate(zip(o.ruudut, o.t)):
                G = h.Gb["head"][i]
                u = G @ ul
                hf = np.array([*f0[i][:2], 0]) / (np.linalg.norm(f0[i][:2]) + 1e-9)          # pään suunta vaakatasossa
                vasta = max(0.0, -float(u @ W))                                         # tuulen puolella tukka painuu pään taakse, suojan puolella se lentää irti
                D = W * (1 - .85 * vasta) - hf * (1.1 * vasta) + np.array([0, 0, .10 * vasta])
                va = tt * 13.0 - t * 1.1 + k * 1.7                                          # aalto kulkee juuresta latvaan
                D = D + np.array([0, 0, 1.0]) * (.17 * math.sin(va) + .09 * math.sin(va * 1.9 + k)) + hf * .12 * math.sin(va * .7 + 2 * k)
                D /= np.linalg.norm(D)
                alas = G @ np.array([0, 0, -1.0])                                       # lepotukka roikkuu pään omaa alaspäin
                R = K_kierto(alas, D)
                q0 = Quaternion([f.evaluate(float(r)) for f in fq]).normalized()
                kohde = kv(L.T @ G @ L).slerp(kv(L.T @ R @ G @ L), vahvuus) if kv(L.T @ G @ L).dot(kv(L.T @ R @ G @ L)) >= 0 else kv(L.T @ G @ L).slerp(-kv(L.T @ R @ G @ L), vahvuus)
                if q0.dot(kohde) < 0:
                    kohde = -kohde
                x = q0.slerp(kohde, ww[i])
                Q.append(-x if Q and x.dot(Q[-1]) < 0 else x)
                S.append(np.array([f.evaluate(float(r)) for f in fl]) + (D * matka * ww[i]) @ L)
            for f in fq + fl:
                a.fcurves.remove(f)
            h._kayra(a, nimi + ".rotation_quaternion", o.ruudut, np.array([list(x) for x in Q]))
            h._kayra(a, nimi + ".location", o.ruudut, np.array(S))


def K_kierto(a, b):
    """Pienin kierto suunnasta a suuntaan b."""
    return H.K.pienin_kierto(np.asarray(a, float), np.asarray(b, float))


VALKEA = .55                                                                           # lumipilven oma hajavalo kohdassa, jossa se täyttää kuvan


def lumi_peittaa(o, k, g):
    """Katolta vyöryvä lumi tulee kameran eteen ylhäältä oikealta ja täyttää kuvan ennen otoksen loppua. k, g = kameran paikka ja kohde lopussa."""
    r = np.random.default_rng(12)
    d = (g - k) / np.linalg.norm(g - k)
    oik = np.cross(d, [0, 0, 1.0])
    oik /= np.linalg.norm(oik)
    yl = np.cross(oik, d)
    m, q = 420, o.t1 - .24                                                                # tässä hetkessä kuva on täynnä
    e_, x, y = r.uniform(.75, 1.9, m), r.uniform(-.75, .75, m), r.uniform(-.45, .50, m)
    lah = q - .42 + .34 * r.random(m) - .10 * (x + y)                                      # oikea yläkulma ensin
    v = -oik * 1.2 - np.array([0, 0, 2.6]) + r.normal(0, .3, (m, 3))
    maali = k + d * e_[:, None] + oik * (x * e_ * .8)[:, None] + yl * (y * e_ * .8)[:, None]
    a = np.maximum(q + .15 - lah, .05)
    p = maali - v * ((1 - np.exp(-1.6 * a)) / 1.6)[:, None]
    vanha, ME.PILVEN_VALO = ME.PILVEN_VALO, VALKEA
    ME.Pilvet(o, np.column_stack([lah, p, v, r.uniform(.22, .42, m), np.full(m, 3.0)]), tiheys=7.0, vokseli=.10, tuuli=(0, 0), pyorre=.12, vajoaa=.2)
    ME.PILVEN_VALO = vanha


def lumi_halvenee(o, k, g, het):
    """Sama lumipöly kuistilla: kuva alkaa sen läpi, ja ensimmäinen lyönti het puhaltaa sen hajalle."""
    r = np.random.default_rng(13)
    d = (g - k) / np.linalg.norm(g - k)
    oik = np.cross(d, [0, 0, 1.0])
    oik /= np.linalg.norm(oik)
    yl = np.cross(oik, d)
    m, alku = 420, o.t0 - 1.0
    e_, x, y = r.uniform(.45, 1.35, m), r.uniform(-.75, .75, m), r.uniform(-.45, .45, m)
    p = k + d * e_[:, None] + oik * (x * e_ * 1.4)[:, None] + yl * (y * e_ * 1.4)[:, None]
    elo = 1.0 + (het - o.t0) + .10 + r.gamma(2.2, .20, m)                                    # viimeiset hahtuvat painuvat lattiaan reilussa sekunnissa
    v = np.column_stack([r.normal(0, .10, m), r.normal(-.05, .10, m), r.normal(-.45, .15, m)])
    vanha, ME.PILVEN_VALO = ME.PILVEN_VALO, VALKEA
    ME.Pilvet(o, np.column_stack([np.full(m, alku), p - v * (1 - math.exp(-1.6)) / 1.6, v, r.uniform(.14, .30, m), elo]), tiheys=7.0, vokseli=.08, tuuli=(0, -.1), pyorre=.05, vajoaa=.35)
    ME.PILVEN_VALO = vanha


def k03(o):
    """Kattolumen pöly hälvenee ensimmäisellä lyönnillä. Neljä raskasta askelta alas ja kaksi nopeaa: hänen olkansa yli oveen. Hän lyö yhdellä nyrkillä, vasen roikkuu voimattomana. Yksi halkeama pitenee joka iskulla, samaa muotoa kuin ensimmäinen railo. Raosta ohut valonsäde: sisällä on joku. Lopussa säde katkeaa, joku astui eteen, ja hän jähmettyy."""
    het = LASKU
    te = T("kooda_huokaukset") - .9
    ko = palava_koti(o, .35, metsa=False, jarvi=False, iskut=iskut_oveen(), railon_valo=railon_valo, kuu=.55)      # taivas ei näy, mutta sen valo on seinällä ja hänen selässään
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.64, x=-.10, a=1.6, nop=.5, rauha=.4)
    ryntaa(o, e, het, .10, .16)
    nojaa(e, .10 * S_(o.t, te - .1, te + .25), luut={"neck01": .4, "neck02": .7, "neck03": .9, "head": 1.2})
    hakkaa_nyrkilla(e, "R", .19, 1.56, het, np.ones(e.n), .31)
    e.kadet_irti("L")
    DE.nayttele(o, h, e, .95)
    lumi_halvenee(o, np.array([1.02, -1.50, LAT + 1.62]), np.array([.02, -.10, LAT + 1.36]), het[0])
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
    ko = palava_koti(o, .30, metsa=False, iskut=iskut_oveen(), railon_valo=railon_valo, kuu=.5)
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
    ko = palava_koti(o, .30, metsa=False, iskut=iskut_oveen(), railon_valo=railon_valo, murtuu="poissa", kuu=.55, valotus=.25)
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


SEISOO = (-.28, -4.20)                                                                 # tässä hän pysähtyy pihalla: portaat ja nimilauta ovat jääneet taakse, ja valokaistan toinen puoli jää tyhjäksi


PYSAHTYY = (SEISOO[0], SEISOO[1] - .82)                                                 # tähän hän pysähtyy k06:ssa: kun kamera nostaa katseensa nimestä, ensimmäinen askel on jo lumella rappusten edessä


def hidas_kavely(o, h, maa):
    """k06: rappuset hän on tullut alas sillä aikaa, kun katsotaan hänen nimeään. Kun hän tulee näkyviin, hän on jo kävelyssä: hidas kävely, yksi pysähdys, ja siihen hän jää seisomaan. Hän ei lähde uudestaan.
    CMU 104_35 "slow walk" SELLAISENAAN ja omassa vauhdissaan (askel.Sellaisenaan): ei venytystä, ei kumarrusta, ei käsien siirtoa, ei jalkojen lukitusta. Päätetään ainoastaan, mistä kohdasta se alkaa: viimeinen jalka tulee toisen viereen basson neljännellä sävelellä.
    (Niko 29.12.2026: "liiketallenteet täytyy saada osumaan niihin musiikkeihin, eikä niin, että sä muokkaat sen liiketallennetta osumaan musiikkiin". Ennen askeleet oli venytetty basson säveliin, viimeinen neljäsosavauhtiin: "joku alieni olisi ottanut Kullervon valtaansa".)"""
    e = AS.Sellaisenaan(o, h, maa, "104_35", BASSO[3] - 7.77, PYSAHTYY, 0.0, 8.6, seisoo=8.45)         # tallenteen 7,77 s = viimeinen jalka viereen; 8,45 s = molemmat jalat maassa, paino tasan
    u = o.t - BASSO[1]                                                                          # kun hän tulee kuvan reunaan, oikea kenkä nousee juuri alimmalta rappuselta: 10 cm ylemmäs neljän ruudun ajaksi, jotta se on askelman päällä eikä sen sisällä
    nos = .10 * S_(u, -.58, -.42) * (1 - S_(u, -.29, -.13))
    P = e.P()
    e._kaksi("upperleg01.R", "lowerleg01.R", "foot.R", ["upperleg01.R", "upperleg02.R"], ["lowerleg01.R", "lowerleg02.R"], [], P["foot.R"] + np.array([0, 1.0, 0]) * nos[:, None], S_(nos, 0, .002), e.G["upperleg01.R"] @ np.array([0, 0, 1.0]))
    return e


def _pois_ovelta(o, h, maa):
    """k07 yhdestä tallenteesta (CMU 91_10): hän seisoo, kääntyy takaisin ja lähtee kohti ovea. Kääntyminen lähtee, kun toinen varjo tulee lumelle (HU_F[1])."""
    h1, h2, h3, h4, h5 = HU_F
    # hän seisoo tallenteen kohdassa 12,70-12,90, jossa molemmat jalat ovat maassa. 12,45-12,60 oli kesken askeleen: vasen jalka leijui 5 cm lumen yllä koko seisomisen ajan (Niko, katselu 6)
    kartta = [(o.t0 - .1, 12.80), (h2 + .10, 12.90), (h2 + 2.40, 14.90), (h4 + .95, 16.25), (KARMI + .1, 19.20)]
    haara = lambda b_: (.100 * float(S_(b_, 11.0, 11.6)) + .030 * float(S_(b_, 14.2, 14.8))) * float(1 - S_(b_, 16.3, 17.2))      # viimeiset askeleet, kääntyminen ja seisominen hänen omassa haara-asennossaan: nilkat 39 cm ja polvet 30 cm toisistaan niin kuin tallenteessa 77_02 (tämän tallenteen ihminen seisoo jalat yhdessä)
    e = AS.Tallenne(o, h, maa, "91_10", kartta, SEISOO, 0.0, 12.80, kumara=.10, haara=haara)
    return e


def lahdon_jaljet():
    """Jäljet portailta siihen, mihin hän pysähtyi."""
    return JL.jaljet_polusta([(-.20, -2.30), (-.30, -3.2), SEISOO], askel=.55)


def paluun_jaljet():
    """Jäljet takaisin ovelle: ne kulkevat lähtöjälkien vieressä."""
    return JL.jaljet_polusta([(SEISOO[0] + .26, SEISOO[1] + .2), (.10, -3.1), (.02, -2.30)], askel=.55, siemen=7)


def k06(o):
    """Basso kävelee kohti kotisäveltä: pala putoaa lumeen kameran eteen, KULLERVO ylöspäin. Kun katse nousee nimestä, hän on jo pihalla ja kävelee sen ohi hitaasti, omaa vauhtiaan. F-duurissa, ilman iskua, ovi aukeaa hänen selkänsä takana, ja valo menee hänen ylitseen lumelle."""
    b = BASSO
    d0, P0_, _q = TA.palan_lento(**TA.PALA_ALKU)
    lev = int(np.flatnonzero(np.linalg.norm(P0_ - P0_[-1], axis=1) > .03).max()) + 1       # laudan lento on ohi tässä askeleessa
    tm = b[0] - d0 * lev                                                                  # ja se osuu lumeen otoksen ensimmäisellä iskulla
    ko = palava_koti(o, .35, iskut=iskut_oveen(), railon_valo=railon_valo, murtuu=tm, lumipeite=True, auki=avautuu, oven_valo=lambda t: .22 * float(S_(t, F_ - .30, F_ + .10)), lukko=lukko_loppu, kuu=.60, valotus=1.05)
    h = mies(o, 1)
    e = hidas_kavely(o, h, lumi(o, ko))
    pp = ko.ta.pala_paikka()
    nimi = S_(o.t, b[1] - .4, b[1] + .1) * (1 - S_(o.t, b[1] + .85, b[2] + .10))              # hän vilkaisee nimeään, kun kulkee sen ohi, mutta ei käänny sen perään
    ylos = S_(o.t, F_ + .15, F_ + 1.0)                                                      # sitten katse on lumessa hänen edessään, kunnes valo nostaa sen
    paa = e.P()["head"]
    ete = lambda w, k: paa + kehoon_suunta(e.suunta, w, k)
    e.katso(keho(pp) * nimi[:, None] + (ete(1.7, -1.30) * (1 - ylos)[:, None] + ete(4.0, -.35) * ylos[:, None]) * (1 - nimi)[:, None], .62 * nimi + (.55 * (1 - ylos) + .70 * ylos) * (1 - nimi))
    DE.nayttele(o, h, e, .45)                                                             # kangas päällä niin kuin kotiin kävellessä (koti.p06, p07): jäykkä paita näytti ilmapallolta (Niko 29.12.2026)
    a = DE.seuraa(o, h, (2.4, 3.0, 2.6), (0, 0, 1.2), 50, 1.2, (.50, .66, 1.0), "Kuutamo")
    c = DE.seuraa(o, h, (-1.2, -3.0, 1.9), (0, 0, 1.2), 26, 1.4, (.55, .70, 1.0), "Hangen heijaste")
    AL.vain(o, (a, c), h.osat)
    mitta = pala_lumeen(ko)                                                                # lento päättyi hangen yläpuolelle: viimeiset sentit lumen pintaan asti
    kavelyn_jaljet(o, ko, h)
    pois = {q: q.hide_render for q in h.osat}
    o.joka(lambda t, i: [setattr(q, "hide_render", x or t < b[1] - .60) for q, x in pois.items()])      # sitä ennen hän on rappusilla kuvan ulkopuolella; tästä alkaen vasen jalka on jo lumessa, eikä jäljessä ole hetkeäkään ilman jalkaa
    tl = b[0] + .03
    o.joka(lambda t, i: (setattr(mitta, "hide_render", t < tl - .03), setattr(ko.ta.pala, "hide_render", t >= tl - .03)))      # osuessaan lauta asettuu lumen pinnan mukaan
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 16, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    AL.vain(o, (t_,), [mitta, *[q for q in o.s.objects if q.type == "MESH" and q.name.split(".")[0] in ("piha", "ymparys", "jaljet")]])      # nimen lamppu ei osu häneen, kun hän kävelee sen ohi
    z, zg = (lambda t: float(S_(t, b[1] - .42, b[1] + 1.70))), (lambda t: float(S_(t, b[1] - .52, b[1] + .55)))      # nimi luetaan ensin rauhassa; katse nousee basson toisella sävelellä, ensin jalat, sitten hän
    o.joka(lambda t, i: setattr(t_.data, "energy", 34 - 20 * z(t)))                        # nimi luetaan ensin, sitten kuva hämärtyy yöksi
    DE._ei_heijastu(o)
    varjovalo(o, lambda t: 5200 * float(S_(t, F_ - .22, F_ + .06)), hahmot=[*h.osat, mitta], ovi=ko.ta)
    k, g = np.array([-1.0, -8.52, .98]), np.array([-.02, 0, 1.20])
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


ISA = (.05, .17)                                                                      # isä pysähtyy kynnykselle tähän: häntä ei näytetä, vain hänen varjonsa
ISAN_LAMPPU = (-.50, 7.8, 4.10)                                                         # eteisen perällä vähän sivussa: valokaista kääntyy Kullervon viereen, ja koko isä mahtuu siihen reunoineen


def isan_varjo(o):
    """Isä tulee eteisen perältä lampun suunnasta ovelle ja pysähtyy: iso, tuttu mies talvitakissa ja rukkasissa (takki.py). Kamera ei näe häntä, mutta valo näkee. Varjoa ei muotoilla: vaatteet, lamppu ja kävely ovat oikeat, sama tallenne kuin kesäillan varjossa (kesa.IsanVarjo), jonka Niko hyväksyi.
    (Ennen varjon heitti neuleinen hahmo: kädet roikkuivat irti kyljistä ja sormet venyivät lumella piikeiksi: "alien kädet", Niko, katselu 10.)"""
    h2 = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
    with K.ilman_nollakohtaa():                                                            # varjo pysyy täsmälleen ennallaan
        e2 = AS.Tallenne(o, h2, lambda a, b: 0 * np.asarray(a, float) + LAT, "91_10", [(HU_F[1] - 3.1, 9.6), (HU_F[1], 12.70), (KARMI + 2, 12.84)], ISA, 0.0, 12.80, haara=lambda b: .16 * float(S_(b, 11.8, 12.4)))
    TK.kasivarret_kylkiin(e2, ISAN_ILMA)
    DE.nayttele(o, h2, e2, .3, kangas=False)
    TK.pue(o, h2, e2)                                                                      # h2.osat on nyt se, mikä varjostaa
    return h2, e2


ISAN_ILMA = -.050                                                                        # hihat viisi senttiä topatun takin kyljen sisällä: varjossa ei ole rakoa eikä käsi erotu piikkinä


def k07(o):
    """ELOKUVAN YDIN, yksi otos isän silmin. Kamera kävelee pimeässä eteisessä kohti avointa ovea; ulkona valokaistassa Kullervo seisoo selin. Kävelijän varjo tulee kynnyksen yli lumelle, ensin suurena ja pehmeänä, tarkentuu ihmiseksi ja pysähtyy Kullervon varjon viereen, nimilaudan päälle: isä ja poika vierekkäin. Hän huomaa varjon, kääntyy hitaasti ja näkee, kenen se on: epäusko, toivo, melkein hymy. Hän tulee raput ylös. Loppuiskun kolmella lyönnillä ovi suljetaan hänen edestään, ja me jäämme pimeään sisäpuolelle."""
    h1, h2, h3, h4, h5 = HU_F
    ko = palava_koti(o, .16, metsa=False, iskut=iskut_oveen(), murtuu="poissa", lumipeite=True, auki=sulkeutuu, oven_valo=0.0, lukko=lukko_loppu, kuu=.34, valotus=1.0)
    o.joka(lambda q, i: [setattr(v, "hide_render", True) for v in (ko.ta.oven_lamppu, ko.ta.oven_haja)])      # valo tulee yhdestä paikasta: kaukaa eteisen perältä
    pala = pala_lumeen(ko)
    h = mies(o, 2)
    e = _pois_ovelta(o, h, lumi(o, ko))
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
    kavelyn_jaljet(o, ko, h, lahdon_jaljet())
    palaa = lambda t: float(t < KARMI + .02)
    va_ = varjovalo(o, lambda t: 7600 * palaa(t), ISAN_LAMPPU, hahmot=[*h2_.osat, *h.osat, pala], ovi=ko.ta)
    va_.data.shadow_soft_size = .06
    for q in h.osat:
        va_.light_linking.receiver_collection.objects.unlink(q)
    ka_ = varjovalo(o, lambda t: (2100 - 900 * float(S_(t, h3 + .8, h5 + .5))) * palaa(t), ISAN_LAMPPU, hahmot=[*h2_.osat, *h.osat], vain=h.osat, ovi=ko.ta)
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
        return np.array([.10 - .04 * nou(t), p[1] + .20, LAT + 1.66 - .06 * nou(t)]), k[i] + np.array([.18 * (1 - nou(t)), 0, -.62 * (1 - nou(t)) - .30 * alas_(t) + .0]), 24 + 6 * float(S_(t, h2, h3)) + 38 * nou(t)
    o.kamera(kam, 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.35)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 6.5 * float(S_(t, (VETO + KARMI) / 2, KARMI)) - 10.0 * float(t > KARMI)))      # valo loppuu oven mukana; ovi on kiinni: pimeää


# ---------- ovella ----------

LOPUN_KADET = {"L": ((30.1, 19.8, 28.4, -39.8), (9.4, 29.8, 21.6, -33.5), 22), "R": ((28.7, 30.6, 34.1, -44.0), (1.5, 40.9, 19.5, -36.9), 23)}      # askel.kasivarret_lepaamaan: kyynärvarret lepäävät polvien päällä (0-2 mm housujen oikeasta pinnasta), kädet roikkuvat niiden yli


def ovea_vasten(o, h, al=1.0):
    """Hän istuu kuistilla suljetun oven edessä, polvet koukussa ja kyynärvarret rentoina niiden yli: oikea ihminen istuu maassa (CMU 82_05, 11,7-12,4 s, ks. askel.istuva). Kädet eivät koske mihinkään eivätkä tee mitään; vain pää ja katse kertovat.
    al (n,) tai luku: 0 = hän vahtii oikealle alas, sinne missä valo tulee oven alta lankuille, 1 = hän on painanut päänsä. (Ennen tässä oli saman tallenteen käsi kasvoilla: sormi meni otsasta läpi, eikä eleellä ollut syytä; Niko, katselu 10.)"""
    def istuu(o, kartta, hetki=None):
        e = AS.istuva(o, h, "82_05", kartta, ISTUU, -.06, LAT, LAT, kohta=12.0)
        AS.rento_vartalo(e, h, 22, hetki)                                                  # selkä ovea vasten ja hartiat alhaalla: tallenteen ihminen istui kasassa, hartiat korvissa ja reidet 12 cm vartalon sisällä (Niko, katselu 12)
        return AS.kasivarret_lepaamaan(e, LOPUN_KADET)
    e = istuu(o, AS.edestakaisin(o.t, 11.80, 12.25, 3.7))
    al = np.broadcast_to(np.asarray(al, float), (len(o.t),))
    if al.min() < 1:
        e.katso(keho((.10, -2.2, LAT + .55)), 1 - al)                                         # tallenteen ihminen katsoo vasemmalle: ensin suoraan eteen, sitten valoon
        e.katso(keho((-.85, -.85, LAT + .34)), .85 * (1 - al))                             # pää kääntyy valoon, silmät tekevät lopun: alemmas katsoessa leuka painui olkapäähän
    e.katso(keho((.17, -.95, LAT - .30)), .95 * al)
    e.katse(keho(VALO_LANKUILLA) * (1 - al)[:, None] + keho((.17, -.80, LAT)) * al[:, None], 1.0)
    return AS.kadet_lepaavat(e, istuu(AS.hetkessa(o.t[0]), [(o.t[0] - 1, 12.0), (o.t[0] + 1, 12.0)], 4.5))


VALO_LANKUILLA = (-.44, -.24, LAT + .01)                                               # hänen oikealla puolellaan: tähän valo lankeaa oven alta
ISTUU = (.24, -.19)                                                                    # oven oikealla puolella: valojuovasta jää näkyviin se puoli, jossa toinen seisoo


def huokaus(o, h, t, n=240, voima=1.0):
    """Yksi pitkä uloshengitys: huuru lähtee suusta ja leviää."""
    r1 = np.random.default_rng(8)
    i = int(np.clip((t - o.t0) * N.FPS, 0, o.n - 1))
    p, d = h.P["head"][i], h.Gb["head"][i] @ np.array([0, -1.0, 0])
    s_ = p + d * .125 + np.array([0, 0, -.005])
    P = np.column_stack([t + r1.uniform(0, .9, n), *(s_[k] + r1.normal(0, .012, n) for k in range(3)), *(d[k] * r1.uniform(.25, .6, n) + r1.normal(0, .06, n) for k in range(3)), r1.uniform(.05, .13, n) * voima, r1.uniform(1.2, 2.6, n)])
    ME.PILVEN_VALO = .10
    ME.Pilvet(o, P, tiheys=.8, vokseli=.04, tuuli=(0, -.05), pyorre=.35, vajoaa=-.03)


SILMAT = 1.1                                                                           # luomet kokonaan kiinni


def luomet(h):
    """Suljettu luomi on samaa ihoa kuin poski: auki olevan silmän tumma luomipoimu venyisi muuten koko silmän päälle, ja kiinni oleva silmä näyttäisi kaukaa tummalta avoimelta."""
    me = h.ob.data
    n = len(me.vertices)
    le, uv, vi = np.empty(n * 3, np.float32), np.empty(len(me.loops) * 2, np.float32), np.empty(len(me.loops), np.int32)
    me.attributes["lepo"].data.foreach_get("vector", le)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.loops.foreach_get("vertex_index", vi)
    le, uv = le.reshape(-1, 3), uv.reshape(-1, 2)
    e = np.asarray(h.luut["eye.R"]["paa"], float)
    poski = np.linalg.norm(le[vi] - (e + [np.sign(e[0]) * .012, -.034, .010]), axis=1).argsort()[:40]
    for m in {q.material for q in h.ob.material_slots if q.material and q.material.name.startswith("Iho")}:
        nt = m.node_tree
        im = next(q for q in nt.nodes if q.type == "TEX_IMAGE").image
        W_, H_ = im.size
        px = np.empty(W_ * H_ * im.channels, np.float32)
        im.pixels.foreach_get(px)
        c = px.reshape(H_, W_, -1)[np.clip((uv[poski, 1] % 1 * H_).astype(int), 0, H_ - 1), np.clip((uv[poski, 0] % 1 * W_).astype(int), 0, W_ - 1), :3].mean(0)
        c = np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) if im.colorspace_settings.name == "sRGB" else c
        b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
        s = type(PY.uusi("Apu")[1])(nt)
        x = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("lepo")}, None)
        d = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", s.m("ABSOLUTE", x.outputs["X"]), abs(float(e[0]))), "Y": s.m("SUBTRACT", x.outputs["Y"], float(e[1])), "Z": 0.0}))
        vanha = b.inputs["Base Color"].links[0].from_socket
        nt.links.new(s.vari(s.m("MULTIPLY", s.ala(d, .016, .023, 1.0, 0.0), .92), vanha, tuple(float(q) for q in c * [.97, .90, .87])), b.inputs["Base Color"])


def k08(o):
    """Suuri tauko: ovi on kiinni, eikä mikään liiku. Koko talo pihalta: hän seisoo yhä pihalla siinä, mihin hän ehti, pienenä selin meihin ja kasvot suljettuun oveen. Tauon keskellä yksi pitkä uloshengitys."""
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=True, kuu=.50, valotus=1.05)
    h = mies(o, 1)
    te = o.t0 + .50 * (o.t1 - o.t0)
    e = AS.Tallenne(o, h, lumi(o, ko), "91_10", [(o.t0 - .1, 15.55), (o.t1 + .1, 16.05)], (SEISOO[0] + .28, SEISOO[1] + 1.38), PI, 15.6, kumara=.10 + .10 * S_(o.t, te, te + 1.6), haara=lambda b: .10)      # sama tallenne, sama ihminen: seisoo käännyttyään
    DE.nayttele(o, h, e, .3, kangas=False)
    pala_lumeen(ko, .016)
    jaljet(o, ko, None, lahdon_jaljet(), paluun_jaljet()[:3])
    huokaus(o, h, te, voima=1.2)
    a = DE.seuraa(o, h, (-1.6, -3.0, 2.0), (0, 0, 1.0), 40, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    auki = lambda t: float(S_(t, o.t0 - .05, o.t0 + 1.4))                                      # silmä tottuu pimeään: valo loppui oven mukana
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus - 3.0 * (1 - auki(t))))
    o.kamera(lambda t, i: (np.array([-1.5, -9.6 - .3 * S_(t, o.t0, o.t1), 1.35]), np.array([.10, 0, 1.55]), 27), None, keinu=.08)


def k08b(o):
    """Ensimmäinen sointu: aikaa on kulunut. Hän istuu suljetun oven edessä ja vahtii oven alta tulevaa valoa: tuleeko joku. Kukaan ei tule. Huokauksella hän luovuttaa: katse irtoaa valosta, pää kääntyy pois ja painuu, ja huuru lähtee.
    Vasta tauossa, kun hän ei enää katso, joku astuu valoon oven toisella puolella. Me näemme sen, hän ei."""
    h1 = T("loppuhuokaus_1")
    ko = Koti(o, metsa=False, jarvi=False, iskut=iskut_oveen(), railon_valo=.0, murtuu="poissa", kuu=.8, valotus=1.15)
    h = mies(o, 2)
    al = S_(o.t, h1 - .05, h1 + 1.9)
    e = ovea_vasten(o, h, al)
    DE.nayttele(o, h, e, .3, kangas=False)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .55 + .40 * float(S_(t, h1, h1 + 1.4)), "toivo": .55 * float(1 - S_(t, h1 - .3, h1 + .9)), "kiinni": SILMAT * float(S_(t, h1 + .9, h1 + 1.8))}, raapays=False)
    luomet(h)
    huokaus(o, h, h1 + .1, voima=1.0)
    tulee = .5 * (T("tauko_1") + o.t1) - .55                                                   # tauon keskellä
    Valojuova(o, lambda t: .75, varjo_kynnyksella(9e9, tulo=tulee))
    a = DE.seuraa(o, h, (-2.5, -3.2, 2.2), (0, 0, .55), 84, 1.2, (.48, .64, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (2.1, -.9, 1.35), (0, 0, .62), 42, .7, (.46, .62, 1.0), "Kuun reuna")
    c = N.valo(o.s, (-.36, -.10, LAT + .03), (.20, -.50, LAT + .66), 4.2, .22, KULTA, "Valo lankuilta")      # oven alta tuleva valo heijastuu lankuista hänen kasvoilleen
    c.visible_glossy = False
    AL.vain(o, (a, b, c), h.osat)
    DE._ei_heijastu(o)
    u = lambda t: float(S_(t, o.t0 - 1, o.t1 + 1))
    k = o.sile(h.P["head"], 1.2)
    o.kamera(lambda t, i: (np.array([-1.34 + .10 * u(t), -2.36 + .22 * u(t), LAT + .56]), np.array([.03, -.30, LAT + .43]) + .25 * (k[min(i, len(k) - 1)] - k[0]), 46), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.12)


def varjo_kynnyksella(lahto, kesto=1.1, tulo=-9e9):
    """Yksi leveä varjo valojuovan näkyvän osan keskellä. Hetkellä tulo joku astuu ovelle (oletus: hän on ollut siinä alusta asti), hetkellä lahto hän astuu pois: varjo tummuu ja haalistuu paikallaan, kerran ja kokonaan. (Valojuova siirtäisi häipyvää varjoa sivulle; siirto kumotaan tässä.)"""
    def f(t):
        w = float(1 - S_(t, lahto, lahto + kesto)) * float(S_(t, tulo, tulo + .75))
        return [(x + .09 * (1 - w), w) for x in (-.285, -.165)]
    return f


def k09(o):
    """Toinen sointu: kynnys lattian tasalta. Hän istuu selin oveen, ja hänen takanaan, oven toisella puolella, seisoo joku: valojuovassa on yksi leveä varjo. Hän ei näe sitä. Huokauksella se lähtee, kerran ja kokonaan, ja jäljelle jää pelkkä valo."""
    ko = Koti(o, metsa=False, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.45)
    h = mies(o, 2)
    e = ovea_vasten(o, h)
    DE.nayttele(o, h, e, .3, kangas=False)
    Valojuova(o, lambda t: .75, varjo_kynnyksella(tasan(alukkeet("loppuhuokaus_2"), 2)[0], 1.3))
    a = DE.seuraa(o, h, (-1.6, -1.4, 1.6), (0, 0, .3), 14, .9, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    A, B, f = KYNNYS
    o.kamera(lambda t, i: (A + [-.16, -.24, .08], B + [-.20, -.04, .06], 42), 4.0, lambda t, i: np.array([-.22, 0, LAT + .06]), keinu=.08)


def k10(o):
    """Kolmas sointu: laaja kuva pihalta. Suuri pimeä talo ja sen ovella pieni istuva ihminen; edessä lumessa hänen nimensä. Huokauksella valo oven alta sammuu: sisällä mentiin nukkumaan."""
    hk = T("loppuhuokaus_3")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=True, kuu=.50, valotus=1.05)
    h = mies(o, 1)
    e = ovea_vasten(o, h)
    DE.nayttele(o, h, e, .3, kangas=False)
    pp = ko.ta.pala_paikka()
    pala_lumeen(ko, .016)
    jaljet(o, ko, None, lahdon_jaljet(), paluun_jaljet())
    Valojuova(o, lambda t: 1.5 * float(1 - S_(t, hk, hk + .10)), lambda t: [(0, 0.0), (0, 0.0)])
    t_ = N.valo(o.s, tuple(pp + [-.9, -1.3, 1.5]), tuple(pp), 9, .5, (.55, .70, 1.0), "Kuu nimeen")
    t_.visible_glossy = False
    a = DE.seuraa(o, h, (-1.6, -3.0, 2.0), (0, 0, .5), 26, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (a,), h.osat)
    DE._ei_heijastu(o)
    o.kamera(lambda t, i: (np.array([-1.5, -8.2 - .5 * S_(t, o.t0, o.t1), 1.25]), np.array([.22, 0, 1.55]), 27), None, keinu=.10)


# ---------- lähtö ----------

PIHALLA = (-1.0, -6.2)                                                                 # tästä hän lähtee


def _lahto():
    """Hän on lähtenyt ovelta: raput alas, nimilaudan luo, johon hän jätti avaimen, ja siitä pihalle. Askelten hetket ovat ennen loppukuviota, joten kuvissa näkyvät vain jäljet."""
    P_ = [(-.10, -1.18), *[(-.10, r) for r in ASKELMA[::-1]], *AS.polku([(-.04, -2.45), (.12, -3.30), (-.42, -4.6), PIHALLA], 8)]
    t1 = T("loppukuvio") - 2.5
    return AS.askeleet((-.10, -.80), 0.0, [*P_, (*PIHALLA, 0.0)], t1 - .8 * np.arange(len(P_) + 1)[::-1])


POIS = -.34                                                                             # lähtösuunta: kameran ohi, ei sitä kohti


LOPPUVALO = 4.55                                                                       # sekuntia viimeisen soinnun alusta kuvan loppuun: sointu soi ensimmäiset, sitten palaa vain ikkuna


def _poispain(o):
    """Toisesta näppäyksestä hän kävelee pois: väsynyt, hidas kävely (CMU 91_10 "SlowWalk", sama ihminen kuin k07:ssä) omassa vauhdissaan, viistosti kameran ohi, eikä hän pysähdy ennen kuin kuva on musta."""
    n2 = T("loppu_nappays_2")
    return n2 + .05 + 1.03 * np.arange(-3, int((o.t1 - n2) / 1.03) + 5)


class Hiutale:
    """Yksi lumihiutale laskeutuu avaimelle hetkellä t0 ja jää siihen: rauta on kylmä. siirto = kohta avaimen akseleissa, koko = kerroin (1 = 5 mm)."""
    def __init__(self, o, av, t0, siirto, koko=2.2):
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
        self.av, self.t0, self.siirto, self.koko = av, t0, np.array(siirto, float), koko
        o.joka(self.paivita)

    def paivita(self, t, i):
        from mathutils import Matrix
        W = np.array(self.av.matrix_world)
        a = t - self.t0
        c = W[:3, 3] + W[:3, :3] @ self.siirto                                            # siirto avaimen akseleissa: x = kämmenestä ulos
        y = max(0.0, -a) * .16                                                            # leijuu alas käden päälle
        c = c + np.array([.05 * math.sin(a * 2.1) * min(1, y * 14), .03 * math.sin(a * 1.4 + 1) * min(1, y * 14), y])
        R = W[:3, :3]
        L_ = lambda k: Matrix([[*map(float, R[q] * k), float(c[q])] for q in range(3)] + [[0, 0, 0, 1]])
        self.h.matrix_world = L_(self.koko)
        self.h.hide_render = a < -2.4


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
    """Loppukuvio: nimilauta lumessa niin kuin k06:n alussa, mutta nyt sen päällä on vanha avain. Hän on jättänyt molemmat, avaimen ja nimensä, ja jäljet vievät laudan vierestä pois. Häntä ei näytetä: teko kerrotaan jäljestään.
    Kuun valo nousee ja laskee sävelen mukana (E, Fis, G, Fis, E), ja ensimmäisellä näppäyksellä lumihiutale laskeutuu avaimelle. (Avainta kämmenellä katsotaan vain kerran, ovella: "miksi tuota avainta katsotaan niin kuin kahdesti?", Niko, katselu 10.)"""
    n1, n2 = T("loppu_nappays_1"), T("loppu_nappays_2")
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.50, valotus=1.05, lumipeite=True)
    q = pala_lumeen(ko, .016)
    W = np.array(q.matrix_world)
    lev, yl, pit = W[:3, 0], -W[:3, 1], W[:3, 2]                                          # laudan leveys, ylöspäin, pituus nimen puoleen päähän
    pinta = lambda x, z: W[:3, 3] + yl * TA.PIELI_P / 2 + lev * x + pit * z
    av = avain_pinnalla(pinta(-.020, .062), yl, lev * .52 - pit)
    Hiutale(o, av, n1, [.0042, -.0215, .0006])
    jaljet(o, ko, None, lahdon_jaljet(), paluun_jaljet(), askelten_jaljet(_lahto()))
    c = pinta(0, .070)
    v = N.valo(o.s, tuple(c + [-.95, -.55, .80]), tuple(c), 20, .30, (.52, .68, 1.0), "Kuu nimeen")
    w = N.valo(o.s, tuple(c + [.60, .95, .45]), tuple(c), 5, .25, (.70, .80, 1.0), "Reuna avaimeen")
    v.visible_glossy = False
    kaari = lambda t: float(S_(t, o.t0 - .3, n1) * (1 - S_(t, n1 + .4, n2 + .3)))              # sävel nousee ja palaa
    o.joka(lambda t, i: (setattr(v.data, "energy", 4.2 + 4.6 * kaari(t)), setattr(w.data, "energy", 2.0 + 3.0 * kaari(t))))
    DE._ei_heijastu(o)
    u = lambda t: float(S_(t, o.t0 - 1.5, o.t1 + 1.5))
    o.kamera(lambda t, i: (c + np.array([-.10, -.46, .50]) * (1.06 - .12 * u(t)), c + [-.055, -.010, 0], 42), 4.0, lambda t, i: c, keinu=.06)


def k11(o):
    """Toinen näppäys: hän kävelee pois talolta viistosti kameran ohi, pää painuksissa, kädet tyhjinä. Viimeisellä soinnulla ikkunaan hänen takanaan syttyy valo. Hän ei näe sitä. Yö tummuu soinnun mukana, ja hiljaisuudessa palaa enää ikkuna. Sitten sekin sammuu."""
    n2, vi, lo = T("loppu_nappays_2"), T("viimeinen"), T("viimeinen", True)
    ko = Koti(o, iskut=iskut_oveen(), railon_valo=0.0, murtuu="poissa", kuu=.50, valotus=1.05, lumipeite=True)
    h = mies(o, 2)
    e = kavelee_maata(o, h, ko, PIHALLA, POIS, _poispain(o), liike="91_10", kumara=.14)
    P = e.P()["head"]
    maa_ = P + np.array([math.sin(POIS) * .9 - .15, -1.15, math.cos(POIS) * .9])            # katse lumessa jalkojen edessä
    e.katso(maa_, .50)
    e.katse(maa_, 1.0)
    DE.nayttele(o, h, e, .3)                                                               # kädet ovat tyhjät: avain jäi laudalle
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": 1.0, "vakava": .3})
    ruhjeet(h)
    HU.Huuru(o, h, vali=2.6, voima=.5)
    a = DE.seuraa(o, h, (-2.4, -1.4, 1.9), (0, 0, 1.4), 26, .6, (.74, .83, 1.0), "Kuutamo")
    b = DE.seuraa(o, h, (1.7, 1.9, 2.3), (0, 0, 1.45), 150, .7, (.60, .74, 1.0), "Reunavalo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    pala_lumeen(ko, .016)
    kavelyn_jaljet(o, ko, h, lahdon_jaljet(), paluun_jaljet(), askelten_jaljet(_lahto()))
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
