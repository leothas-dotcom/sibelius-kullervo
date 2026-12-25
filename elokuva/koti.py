"""Koti: tuloyö, avain, koputus ja hakkaaminen (laulu - katko). Paikka ja teot kotipiha.py:ssä; kesämuisto kesa.py, finaali kooda.py. Jakson koko lista on tässä: ELOKUVA=koti."""
from kotipiha import *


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


import kesa
import kooda

LISTA = [("p05", T("silta_huilu"), p05),
         ("p06", T("laulu"), p06),
         ("p07", T("laulu_nousu"), p07),
         ("p07b", T("laulu_kaantyy"), p07b),
         ("p07c", T("laulu_c") - 1.36, p07c),
         ("p08", T("pitka_paisutus"), p08),
         ("p09l", KUTSUT[0][2] + .75, p09l),
         ("p09a", KUTSUT[1][2] + .75, p09a),
         ("p09b", T("kaari_2"), p09b),
         ("p09c", T("kaari_3"), p09c),
         ("p10", T("vaisto"), p10),
         ("p11", T("nousu_kirkas"), p11),
         ("p12", T("juoksu_huipulle"), p12)]
LISTA += kesa.LISTA + kooda.LISTA
LOPPU = T("viimeinen") + 1.6


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
