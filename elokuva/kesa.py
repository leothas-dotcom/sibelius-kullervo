"""Syke: talviyön pisara, kesämuisto ja osan hiljaisin kohta (syke - kooda). Otokset ajetaan jaksona ELOKUVA=koti."""
from kotipiha import *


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




def p14b(o):
    """Osan hiljaisin kohta, yksi leikkaamaton kuva kuistilta pihalle: oven reuna oikealla, pisara edessä. Hän lähtee oven edestä aivan kameran vierestä ja laskeutuu raput, askel näppäystä kohti; jäljet jäävät lumeen. Hän pysähtyy, kun viimeinen sävel sammuu, ja järven ylle nousee revontuli. Hän kääntyy, palaa portaiden juurelle ja katsoo ovea. Viimeisen näppäyksen jälkeen on hiljaista, ja siinä hän syöksyy ovelle."""
    ts, k = T("syke_yksin"), T("kooda")
    ko = Koti(o, kuu=.62, valotus=1.15, tipan_valo=2.5, rev=lambda t: 1.7 * float(S_(t, ts - 5, ts + 2)), kajo=.8)
    h = mies(o, 1)
    e = AS.Askellus(o, h, lumi(o, ko), pihalle(), kumara=.15, a=1.0, nop=.12, rauha=.95, kadet=.8, siemen=5)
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


LISTA = [("p13", T("syke"), p13),
         ("p14", T("syke_keski"), p14),
         ("p14b", T("syke_ohenee"), p14b)]
