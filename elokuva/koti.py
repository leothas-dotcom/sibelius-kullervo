"""Koti: piha ja raput, avain, koputus ja hakkaaminen (laulu - katko). Paikka ja teot kotipiha.py:ssä; kesämuisto kesa.py, finaali kooda.py. Jakson koko lista on tässä: ELOKUVA=koti."""
from kotipiha import *


# ---------- piha ----------

def _tulo():
    """Koko tulo yhtenä askellistana, jotta kävely jatkuu leikkauksen yli: pihatie, pysähdys valon reunaan, portaille Fis-duurissa ja raput laulun noustessa."""
    s1, v, x = T("laulu_laskee") + 2.2, HA.tahti(376) - HA.tahti(375.5), .05
    Q_ = AS.polku(PIHATIE, 15)
    A = AS.askeleet(PIHATIE[0], .36 + PI, [*Q_, Q_[-1]], [s1 - (15 - k) * v for k in range(16)])
    R_ = AS.polku([PIHATIE[-1], (1.2, -4.4), (x, -2.50)], 8)                            # laulu nousee Fis-duuriin: hän uskaltaa valoon ja portaille asti
    A = AS.jatkuu(A, [*R_, (*R_[-1], PI)], np.linspace(T("laulu_fis"), T("laulu_nousu") - .20, 9))
    ylos = (isot(T("laulu_a") + 3, T("laulu_kaantyy") - 2) or [(T("laulu_a") + T("laulu_kaantyy")) / 2])[0]
    het = [T("laulu_nousu") + .95, T("laulu_a"), (T("laulu_a") + ylos) / 2]              # joka nousulla yksi rappunen, ja toinen jalka viereen
    A = AS.jatkuu(A, [q for y in ASKELMA for q in ((x, y), (x, y))] + [(x, -1.14), (x, -.80), (x, -.80)], [q for t in het for q in (t, t + .85)] + [ylos, ylos + .80, ylos + 1.45])
    return A, [*het, ylos]


def p06(o):
    """Torven laulu jousilla: koti. Ikkunan kultainen valo lumella, kuuset lumen painamina. Hän tulee pihalle, pysähtyy valon reunaan ja kävelee sitten sen läpi portaiden juurelle."""
    ko = Koti(o)
    h = mies(o, 1)
    A, _ = _tulo()
    e = AS.Askellus(o, h, lumi(o, ko, 1.5), A, kumara=.10)
    e.katso(keho(ko.ta.kohdat["iso"]), .85)
    DE.nayttele(o, h, e, .3, kangas=False)
    jaljet(o, ko, e)
    HU.Huuru(o, h, vali=2.2, voima=1.4)
    a = DE.seuraa(o, h, (1.0, 3.4, 1.9), (0, 0, 1.2), 40, 1.0, KULTA, "Ikkunasta")
    b = DE.seuraa(o, h, (-2.6, -2.4, 2.6), (0, 0, 1.2), 46, 1.4, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (a, b), h.osat)
    DE._ei_heijastu(o)
    k0, k1 = np.array([4.1, -17.6, 2.25]), np.array([3.5, -15.4, 2.35])                   # hänen takanaan: jäljet kulkevat kuvan etureunasta häneen ja taloon
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1 + 1), np.array([1.1, 0, 1.45]), 27), None, keinu=.35)


def p07(o):
    """Laulu kiipeää portaittain, ja hän kuistille: joka nousulla yksi rappunen, ja hän tuo toisen jalan viereen ennen kuin uskaltaa seuraavalle. Kasvot kohti ovea, valo kasvaa."""
    ko = Koti(o)
    h = mies(o, 2)
    t1 = T("laulu_kaantyy")
    A, het = _tulo()
    e = AS.Askellus(o, h, lumi(o, ko, 1.5), A, a=1.0, kadet=.55)
    nojaa(e, .05 * sum(np.exp(-((o.t - q + .25) / .35) ** 2) for q in het))
    n = keho(ko.ta.kohdat["viivat"])
    e.katso(keho((0, .4, LAT + 1.5)) * (1 - S_(o.t, t1 - .3, t1 + .8))[:, None] + n * S_(o.t, t1 - .3, t1 + .8)[:, None], .8)
    e.kadet_irti()
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .5 + .3 * S_(t, t1, t1 + 2), "suru": .3, "ilo": .25 * S_(t, t1 + .3, t1 + 1.5)})
    HU.Huuru(o, h, vali=2.2, voima=1.3)
    valaise(o, h, 3.2, 26)
    k = o.sile(h.P["head"], 1.0)
    alas = lambda t: float(1 - S_(t, het[0], het[2] + .6))                               # rapuissa kuva näkee koko miehen, kuistilla kasvot
    o.kamera(lambda t, i: (np.array([1.02, -.30, LAT + 1.30]) + np.array([.1, 0, .12]) * S_(t, o.t0, o.t1), k[min(i, len(k) - 1)] + np.array([.02, 0, -.05 - .46 * alas(t)]), 34 - 9 * alas(t)), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def p07b(o):
    """Kääntyy: ovenpielessä on vanha puukolla kaiverrettu nimi, puoliksi maalin alla. Hänen sormenpäänsä kulkevat sen yli."""
    ko = Koti(o, metsa=False, jarvi=False)
    h = mies(o, 2)
    vi, ni = ko.ta.kohdat["viivat"], ko.ta.kohdat["nimi"]
    e = ME.seisoo(o, h, ko.maa, PI - .42, (-.02, -.56), a=1.4, nop=.3, rauha=.7, syv=-.012)
    ylin = np.array([TA.PIELI_X, TA.PIELI_Y, LAT + 1.03])
    tk = T("laulu_c")
    w = S_(o.t, o.t0 - .6, o.t0 + .8)
    m = S_(o.t, o.t0 + .25 * (o.t1 - o.t0), o.t1 - .1)                                                      # sormenpäät kulkevat nimen yli kirjain kerrallaan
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


def p07c(o):
    """Ennen kuin laulu kirkastuu C-duuriin: hänen kämmenellään on vanha avain. Vain käsi ja avain, hän katsoo sitä."""
    ko = Koti(o, metsa=False, jarvi=False)
    h = mies(o, 2)
    pl = ko.ta.kohdat["peitelevy"]
    e = ME.seisoo(o, h, ko.maa, 1.96, (-.34, -.44), a=1.4 + o.t0 - T("laulu_kaantyy"), nop=.3, rauha=.7, syv=-.012)
    koh = keho(pl + np.array([-.185, -.17, .01])) + np.column_stack([0 * o.t, .012 * S_(o.t, o.t0, o.t1), 0 * o.t])
    e.kasi("L", koh, np.ones(e.n), kyynar=np.array([-.3, -.9, .25]), kammen=(np.array([.97, .02, -.05]), np.array([.02, 1.0, .22])), akselilla=True)
    e.katso(koh, .9)
    DE.nayttele(o, h, e, (.24, .3), kangas=False)
    avain(o, h, "L", siirto=(0, 0, .006))
    valaise(o, h, 5, 14)
    t = N.valo(o.s, (1.1, -1.7, LAT + 1.9), tuple(pl), 11, .30, (1.0, .74, .48), "Avaimen valo")
    t.visible_glossy = False
    kasi = o.sile((h.P["wrist.L"] + h.P["finger3-1.L"]) / 2 + [.02, 0, .02], .5)
    o.kamera(lambda q, i: (pl + np.array([-.08, -1.38, .50]), kasi[min(i, len(kasi) - 1)], 92), 4.0, lambda q, i: kasi[min(i, len(kasi) - 1)], keinu=.2)


def p07d(o):
    """laulu_c: hän vie avaimen lukkoon, ja kärki osuu teräslevyyn. Reikää ei enää ole. Kärki hakee sitä levyn pinnalta, uusi lukko palaa punaisena sen yläpuolella, ja käsi laskeutuu."""
    tc, L_ = T("laulu_c"), o.t1 - T("laulu_c")
    ko = Koti(o, metsa=False, jarvi=False, lukko=lambda t: ((1.0, .05, .03), 1.0 + (8.0 * math.exp(-(t - tc) / .25) if t >= tc else 0)))
    h = mies(o, 2)
    pl = ko.ta.kohdat["peitelevy"]
    e = ME.seisoo(o, h, ko.maa, 2.30, (-.02, -.50), a=1.4 + o.t0 - T("laulu_kaantyy"), nop=.3, rauha=.7, syv=-.012)
    nojaa(e, .27, su=2.30)                                                                # hän kumartuu katsomaan
    d = np.maximum(.085 * (1 - np.clip((o.t - o.t0 + .3) / (tc - o.t0 + .3), 0, 1) ** 1.6), .17 * S_(o.t, tc + .55 * L_, tc + .95 * L_))
    a, b = S_(o.t, tc + .14 * L_, tc + .28 * L_), S_(o.t, tc + .32 * L_, tc + .46 * L_)       # kärki raapii levyä: ylös, sitten alas
    las = S_(o.t, tc + .60 * L_, o.t1 + .3)
    su = np.array([.52, .80, -.28])
    karki = pl + np.array([0, -.0085, 0]) - su * d[:, None] + np.column_stack([-.004 * a + .008 * b, 0 * a, .018 * a - .040 * b - .05 * las])
    avain_lukkoon(e, "L", karki, su, (.55, -.10, -.80))
    e.katso(keho(pl), .8)
    e.kadet_irti("R")
    DE.nayttele(o, h, e, (KOURA, .3), kangas=False)
    kooda.nyrkit(h, o, "L", KOURA)
    avain(o, h, "L", sormissa=True)
    valaise(o, h, 5, 14)
    t = N.valo(o.s, (1.15, -1.1, LAT + 1.45), tuple(pl + [-.05, 0, 0]), 7.5, .30, (1.0, .74, .48), "Avaimen valo")
    t.visible_glossy = False
    u = lambda q: float(S_(q, tc + .15 * L_, tc + .75 * L_))                              # ensin avain ja levy, sitten kuva nousee niin, että uusi lukko näkyy
    o.kamera(lambda q, i: (pl + np.array([.44, -1.16, .36]), pl + np.array([-.05 + .06 * u(q), 0, .06 + .19 * u(q)]), 62 - 27 * u(q)), 4.0, lambda q, i: pl, keinu=.2)


# ---------- koputus ----------

def p08(o):
    """Paisutus on epäröintiä: käsi nousee koko ajan ja pysähtyy kämmenen päähän ovesta. Kolme koputusta patarummun kutsulla. Puhdas sivukuva, sama kuin poron luona."""
    ko = Koti(o, metsa=False)
    h = mies(o, 2)
    k = kutsut(o.t0, o.t1)[-1]
    e = ovella(o, h, ko.maa, y=-.56)
    w = S_(o.t, o.t0 + .5, T("h_urkupiste"))
    koputtaa(e, "R", .13, 1.38, k, w, 1.05, odotus=.11)
    e.katso(keho((.05, .1, LAT + 1.45)), .6)
    e.katse(keho((.05, .1, LAT + 1.42)), 1.0)
    DE.nayttele(o, h, e, (.52, lambda t: .25 + .70 * float(S_(t, T("h_urkupiste") - 1.6, T("h_urkupiste") - .2))))
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .35, "hellyys": .45})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    valaise(o, h, 7, 30)
    a, b, f = SIVU
    o.kamera(lambda t, i: (a + np.array([.55, 0, 0]) - np.array([1.15, 0, 0]) * S_(t, o.t0 - 1, k[0]), b + np.array([0, .10, .02]) * S_(t, o.t0 - 1, k[0]), f), 4.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.2)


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
    o.joka(lambda t, i: setattr(p.data, "energy", .05 + .5 * lukon_vilku(t)))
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
    e.katso(ka, .75 - .33 * n[:, 0])                                                       # pää painuu vain vähän, silmät tekevät loput: kasvot pysyvät näkyvissä
    e.katse(ka, 1.0)
    nojaa(e, -.05 * S_(o.t, T("kaari_1_huippu") - .5, T("kaari_1_huippu") + .8))
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": .25 * S_(t, o.t0 + .5, T("kaari_1_huippu")) * (1 - S_(t, td - 1, td + .5)), "hellyys": .5, "suru": .15 + .35 * S_(t, td, td + 1.5)})
    HU.Huuru(o, h, vali=2.4, voima=1.3)
    valaise(o, h, 16, 40)
    pu = DE.seuraa(o, h, (.42, .55, 1.28), (0, 0, 1.52), 0, .05, (1.0, .06, .03), "Lukon valo")
    AL.vain(o, (pu,), h.osat)
    o.joka(lambda t, i: setattr(pu.data, "energy", 1.0 + 15 * lukon_vilku(t)))
    k = o.sile(h.P["head"], 1.4)
    o.kamera(lambda t, i: (np.array([-.42, -.03, LAT + 1.60]), k[min(i, len(k) - 1)] + np.array([.06, 0, .035]), 30), 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.2)


def yksi_varjo(tulo, lahto, x=-.10, kesto=.95):
    """Joku tulee oven taakse ja lähtee: yksi leveä pehmeä varjo tummuu paikallaan kerran ja haalistuu kerran. (Valojuova siirtäisi tulevaa varjoa sivulta; siirto kumotaan, jotta mikään ei liu'u.)"""
    def f(t):
        w = float(S_(t, tulo, tulo + kesto) * (1 - S_(t, lahto, lahto + kesto)))
        return [(x + d + .09 * (1 - w), w) for d in (-.055, .055)]
    return f


def p09b(o):
    """Toinen kaari: kynnys lattian tasalta. Kutsut tässä kuvassa järjestyksessä: hän koputtaa, hän koputtaa kovempaa, valojuovaan tulee varjo (joku seisoo oven takana ja kuuntelee), varjo lähtee. Ovi ei aukea, ja lopuksi lähtee hänkin: kengät kulkevat kuvasta ikkunaa kohti."""
    K_ = kutsut(o.t0, o.t1 - 1.5)
    ka, kb, tulo, lahto = (K_[min(j, len(K_) - 1)] for j in range(4))
    iskut = [(q, .5) for q in ka] + [(q, 1.0) for q in kb]
    ko = Koti(o, metsa=False, tarina=lambda t: tarahdys(t, iskut, .10))
    h = mies(o, 2)
    A = AS.askeleet((-.05, -.52), PI, [(.12, -.60, 2.2), (.60, -.70, PI / 2), (1.10, -.75, PI / 2)], [o.t1 - 1.45, o.t1 - .72, o.t1 + .06], eka="R")
    e = AS.Askellus(o, h, ko.maa, A, a=1.2, rauha=1.0)
    koputtaa(e, "R", .10, 1.40, ka, S_(o.t, o.t0 - 1.5, o.t0 - .8) * (1 - S_(o.t, ka[2] + 1.0, ka[2] + 1.3)), .8)
    koputtaa(e, "R", .10, 1.40, kb, S_(o.t, ka[2] + .3, ka[2] + .9) * (1 - S_(o.t, kb[2] + .5, kb[2] + 1.6)), 1.15)
    DE.nayttele(o, h, e, (.3, .9), kangas=False)
    Valojuova(o, lambda t: 1.0 + .25 * tarahdys(t, iskut, .10), yksi_varjo(tulo[0], lahto[0]))
    valaise(o, h, 9, 14)
    a, b, f = KYNNYS
    o.kamera(lambda t, i: (a, b, f), 4.0, lambda t, i: np.array([.1, 0, LAT + .04]), keinu=.12)


def p09c(o):
    """Kolmas kaari, kirkkain: ikkuna sisältä päin. Hän kumartuu lasiin kiinni ja etsii silmillään sisältä jotakuta: vasemmalta, oikealta. Kun väri tummuu, kutsun kolme lyöntiä sammuttaa kolme lamppua, ja kasvot jäävät siniseen. Hän vetäytyy ja palaa ovelle."""
    ko = Koti(o, metsa=False)
    bpy.data.objects["lasi_iso"].hide_render = True                                       # lampun heijastus lasissa näytti kuviolta hänen rinnassaan
    x0, l, kk, za = TA.IKKUNAT["iso"]
    h = mies(o, 2)
    ks, tp, hu = kutsu_alkaen(T("kaari_tummuu")), T("kaari_4"), T("kaari_huippu")
    maa = type("M", (), dict(uppo=0.0, __call__=lambda s, x, y: 0 * np.asarray(x, float) + .28))()   # kinos ikkunan alla
    # hän tulee ikkunalle kuistin vierestä ja palaa sinne: kuvan oikealta puolelta sisään ja samaa tietä ulos
    A = AS.askeleet((x0 - 1.10, -.50), PI / 2, [(x0 - .55, -.47), (x0 - .10, -.43, 2.5), (x0 - .03, -.40, PI), (x0 - .03, -.40, PI)], [o.t0 + .55, o.t0 + 1.2, o.t0 + 1.8, o.t0 + 2.35], eka="L")
    A = AS.jatkuu(A, [(x0 - .10, -.44, 4.2), (x0 - .55, -.48, 1.5 * PI), (x0 - 1.10, -.50, 1.5 * PI)], [o.t1 - 1.75, o.t1 - 1.05, o.t1 - .40])
    e = AS.Askellus(o, h, maa, A, a=1.6, nop=.25, rauha=.7, kadet=.6)
    n1, n2 = o.t0 + .55 * (hu - o.t0), tp - .3
    w = S_(o.t, n1, n1 + 1.3) * (1 - S_(o.t, n2, n2 + 1.0))                              # hän kumartuu melkein lasiin kiinni nähdäkseen sisään
    P0 = {k: np.array(x) for k, x in e.P().items() if k.startswith("foot.")}
    e.L[:, 2] -= .05 * w
    nojaa(e, .20 * w)
    jalat_paikallaan(e, P0)
    n = S_(o.t, tp - .3, tp + 1.1)[:, None]
    hae = -.9 * S_(o.t, n1 + 1.3, n1 + 1.8) + 1.9 * S_(o.t, hu - .3, hu + .3) - 1.0 * S_(o.t, ks[0], ks[0] + .4)      # katse hakee huoneesta: vasen, oikea, sammuva lamppu
    ka = (keho((x0 - .1, 2.4, za + .48)) + np.column_stack([hae, 0 * hae, 0 * hae])) * (1 - n) + keho((x0 - 4.0, -1.5, 1.2)) * n
    e.katso(keho((x0 - .1, 2.4, za + .48)) * (1 - n) + .30 * np.column_stack([hae, 0 * hae, 0 * hae]) + keho((x0 - 4.0, -1.5, 1.2)) * n, .85)
    e.katse(ka, 1.0)
    e.kadet_irti("LR")
    h.tuulessa((-.8, .3), .30, puuska=.6)                                                      # tuuli järveltä: tukka elää, vaikka hän on hiljaa
    DE.nayttele(o, h, e, .16)
    h.ilmeile(o.ruudut, o.t, lambda t: {"toivo": .75 * float(S_(t, n1, hu) * (1 - S_(t, ks[0], ks[2] + .4))), "suru": .30 + .55 * float(S_(t, ks[0], ks[2] + 1.0))})
    HU.Huuru(o, h, vali=2.6, voima=.25)
    a = DE.seuraa(o, h, (-.9, 1.6, 1.7), (0, 0, 1.5), 0, .5, KULTA, "Huoneesta")
    b = DE.seuraa(o, h, (1.4, -2.0, 2.2), (0, 0, 1.4), 40, 1.0, (.44, .60, 1.0), "Kuutamo")
    c = DE.seuraa(o, h, (-1.0, 2.0, 2.0), (0, 0, 1.5), 15, 1.0, (.36, .52, 1.0), "Sininen")
    AL.vain(o, (a, b, c), h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: (setattr(a.data, "energy", 6 * ikkunavalo(t)), setattr(o.s.view_settings, "exposure", o.valotus - 1.15 * ikkunavalo(t))))      # silmä tottuu huoneen valoon ja sitten pimeään
    k = o.sile(h.P["head"], 1.6)
    o.kamera(lambda t, i: (np.array([x0 - .08, 1.55 - .35 * S_(t, o.t0 - 1, hu), za + .52]), np.array([x0 - .01, 0, za + .50 - .07 * S_(t, o.t0 - 1, hu)]), 40 + 10 * S_(t, o.t0 + 1, hu)), 4.0, lambda t, i: k[min(i, len(k) - 1)], keinu=.2)


def p10(o):
    """Kutsu yksin: kolme hiljaista koputusta ja odotus, pää painuksissa. Viimeinen kutsu ei enää lopu, vaan koputus kasvaa hakkaamiseksi, kun orkesteri tulee päälle. Hän koputtaa ja lyö oikealla kädellä, vasen kämmen nojaa oveen rinnan korkeudella koko ajan. Yksi kuva viistosti takaa, niin että molemmat kädet näkyvät ovea vasten."""
    ka, kb, lm = KUTSUT[-2], KUTSUT[-1], T("lapimurto_ylhaalla")
    iso = lyonnit(lm - .1, o.t1 + .1, .80)
    kaikki = [(q, .3) for q in ka] + [(q, .55) for q in kb] + iso
    ko = Koti(o, metsa=False, jarvi=False, tarina=lambda t: tarahdys(t, kaikki))
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.63, a=1.2, nop=.6, rauha=.5)
    nl = S_(o.t, kb[2] + .02, iso[0][0] - .18)
    ryntaa(o, e, iso, .10, .15, .16, yhdella=True)
    nojaa(e, .16 * (1 - S_(o.t, kb[0] - .8, kb[0])) * S_(o.t, o.t0 - .5, o.t0 + .5), luut={"neck01": .4, "neck02": .7, "neck03": .9, "head": 1.4})
    koputtaa(e, "R", .13, 1.40, ka, S_(o.t, ka[0] - 1.3, ka[0] - .5), .7)
    koputtaa(e, "R", .13, 1.42, kb, S_(o.t, ka[2] + .5, kb[0] - .6), 1.3, odotus=.03)
    hakkaa_nyrkilla(e, "R", .24, 1.50, [q for q, _ in iso], nl, .40, sivu=.26)            # koputus kasvaa hakkaamiseksi: veto olkapään yli sivulle ja taakse
    e.ote("L", "kammen", keho((-.27, TA.OVI_Y, LAT + 1.50)), kierto=8, etaisyys=.006, kyynar=(.45, -.9, .25))      # paino on vasemman kämmenen varassa
    DE.nayttele(o, h, e, (.12, .95), kangas=False)
    valaise(o, h, 34, 60)
    o.kamera(lambda t, i: (np.array([2.25, -1.36, LAT + 1.58]) + np.array([-.12, .06, 0]) * S_(t, o.t0, o.t1), np.array([.02, -.26, LAT + 1.36]), 40), 5.0, lambda t, i: h.P["neck03"][min(i, len(h.P["head"]) - 1)], keinu=.4)


def p11(o):
    """Kirkas nousu: sivulta läheltä, hän lyö koko vartalolla: vetää taakse, hartiat kiertyvät, paino menee oveen. Sama kuva kuin koputuksessa, mutta lähempänä. Katoksen reunalta varisee lunta."""
    het = lyonnit(o.t0 - .1, o.t1 + .15, .56)
    ko = Koti(o, metsa=False, tarina=lambda t: tarahdys(t, het))
    h = mies(o, 2)
    e = ovella(o, h, ko.maa, y=-.62, a=2.0, nop=.6, rauha=.4)
    ryntaa(o, e, het, .13, .19, .24, yhdella=True)
    hakkaa_nyrkilla(e, "R", .24, 1.52, [q for q, _ in het], np.ones(e.n), .44, sivu=.28)                 # sama käsi kuin edellisessä kuvassa, nyt koko voimalla
    e.ote("L", "kammen", keho((-.27, TA.OVI_Y, LAT + 1.50)), kierto=8, etaisyys=.006, kyynar=(.45, -.9, .25))
    e.katse(keho((0, .3, LAT + 1.5)), 1.0)
    DE.nayttele(o, h, e, (.12, .95))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .80 + .25 * S_(t, o.t0, o.t1), "huuto": .45 * max([math.exp(-max(t - q, 0) / .22) * (t >= q - .10) for q, _ in het] or [0.0]), "suru": .20}, raapays=False)
    HU.Huuru(o, h, vali=1.0, voima=1.6)
    Rapina(o, [(q + .05, .35 * w) for q, w in het])
    valaise(o, h, 9, 40)
    a, b, f = SIVU
    o.kamera(lambda t, i: (a + np.array([-.45, -.04, .02]), b + np.array([0, .02, .03]), f), 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.7)


def p12(o):
    """Juoksu huipulle ja pauhu: kamera vetäytyy, ja näkyviin tulee iso musta talo, katolla ja kuusissa talven lumi, ja pieni mies kuistin lampun alla. Lautasella hänen lyöntinsä varistavat lumen: ensin räystäs, sitten kaikki pihan kuuset, renkaana talosta poispäin. Koko metsä vastaa, ovi ei. Katkossa lamppu sammuu, ja jäljelle jäävät tähdet."""
    la, ka = T("lautanen_4"), irrotus("katko")
    het = lyonnit(o.t0 - .1, ka - .2, .66)
    a, b, f = PIHA
    c, d, g = TAIVAS
    ko, h, e = pihalta(o, het, pudotus=lambda P: la + .10 + np.maximum(np.hypot(P[:, 0], P[:, 1]) - 9, 0) / 9, vyory=1.5, pilvi=.26, kamera=a[:2])
    jaljet(o, ko, None, TULOJALJET)
    Rapina(o, [(q + .05, .30 * w) for q, w in het], koko=.0045)
    Rapina(o, [(la, 1.0), (la + .22, .5)], x=(TA.X0 - .3, TA.X1 + .3), y=-TA.ULKO - .03, z=TA.RAY_Z + .04, n=8000, koko=.0055, siemen=8, vauhti=2.4)
    ta = HA.Tahdet(o, lambda t: .35 + .65 * float(S_(t, ka + .1, ka + 1.2)), n=9000)
    ta.k = ta.k * .55
    a0, b0 = np.array([-1.7, -4.4, 1.75]), np.array([.1, 0, LAT + 1.5])
    w = lambda t: float(S_(t, o.t0 - .6, la + .3))
    y = lambda t: .75 * float(S_(t, la - .6, la + 5.5))
    o.kamera(lambda t, i: (a0 + (a - a0) * w(t) + (c - a) * y(t), b0 + (b - b0) * w(t) + (d - b) * y(t), 33 + (f - 33) * w(t) + (g - f) * y(t)), None, keinu=.3)
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus + .45 * float(S_(t, ka + .1, ka + 1.4))))


import kesa
import kooda

KOPUTUS = kutsu_alkaen(T("h_urkupiste"))                                                # hänen ensimmäinen koputuksensa; seuraavaan kutsuun vastaa lukko
LISTA = [("p06", T("laulu"), p06),
         ("p07", T("laulu_nousu"), p07),
         ("p07b", T("laulu_kaantyy"), p07b),
         ("p07c", T("laulu_kaantyy") + .45 * (T("laulu_c") - T("laulu_kaantyy")), p07c),
         ("p07d", T("laulu_kaantyy") + .80 * (T("laulu_c") - T("laulu_kaantyy")), p07d),
         ("p08", T("pitka_paisutus"), p08),
         ("p09l", KOPUTUS[2] + .75, p09l),
         ("p09a", kutsu_alkaen(KOPUTUS[2] + .75)[2] + .75, p09a),
         ("p09b", T("kaari_2"), p09b),
         ("p09c", T("kaari_3"), p09c),
         ("p10", T("vaisto"), p10),
         ("p11", T("nousu_kirkas"), p11),
         ("p12", T("juoksu_huipulle"), p12)]
LISTA += kesa.LISTA + kooda.LISTA
LOPPUVALO = kooda.LOPPUVALO
LOPPU = T("viimeinen") + LOPPUVALO                                                       # viimeinen sointu loppuu, mutta ikkunassa palaa valo vielä hetken hiljaisuudessa


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
