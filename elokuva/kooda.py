"""Kooda ja loppu ovella. Otokset ajetaan jaksona ELOKUVA=koti."""
from kotipiha import *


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
    jaljet(o, ko, None, TULOJALJET, askelten_jaljet(pihalle()))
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


LISTA = [("k01", T("kooda") - .02, k01),
         ("k02", T("kooda_kohotahti") - .03, k02),
         ("k03", T("kooda_lasku") - .04, k03),
         ("k04", T("kooda_huokaukset"), k04),
         ("k05", T("kooda_2") - .09, k05),
         ("k05b", murtuma()[-1], k05b),
         ("k06", T("kooda_basso_laskee"), k06),
         ("k07", T("F_huokaukset") + .5, k07),
         ("k08", T("suuri_tauko"), k08),
         ("k08b", T("sointu_1"), k08b),
         ("k09", T("sointu_2"), k09),
         ("k10", T("sointu_3"), k10),
         ("k10b", T("loppukuvio"), k10b),
         ("k11", T("loppu_nappays_2") - .04, k11)]
