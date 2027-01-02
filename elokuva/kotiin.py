"""Versio 8, "Tule kotiin": kuvat, joita vanhassa elokuvassa ei ollut. Vain ne, jotka lukevat käsikirjoituksessa (docs/kasikirjoitus.md, tähdellä merkityt). Kukaan ei näyttele uutta: kuvat ovat paperia, teitä, kotipihaa ja ovea, tai vanha otos pienellä muutoksella.
Kokoaminen: elokuva/leikkaus.py. Ajo kuten muutkin jaksot: ELOKUVA=kotiin.
t02, t02b vanha ilmoitus · t01 järvi ja hän · t04 koti järven takana · t08 harjulta eteenpäin · t07, t07b oikotie · t09 peura katsoo · t12 näyttö 06:50 · t13 poika vedessä · t14 uni · t15n, t15a, t15 nimi ja mitat · t15b, t15c, t15d vanhat lähikuvat mittoineen · t16 uusi ilmoitus"""
import math
import os

import bpy
import numpy as np

import alku as AL
import demo as DE
import hahmo as H
import hanki as HK
import harju as HA
import harju_maa as HM
import huuru as HU
import ilmoitus as IM
import jarvi as J
import kesa as KE
import keho as K
import kotipiha as KP
import liike as M
import metsa as ME
import nayttamo as N
import paikat as Q
import pysakki as PS
import ranta as RA
import talo as TA
import tunturi as TU
from otos import T, irrotus, isku, tahti
from solmut import uusi

S_ = M.pehmea
PI = math.pi
keho = IM.keho


# ---------- 1. alku ----------

def t01(o):
    """Jäinen järvi iltahämärässä, oikea maailma ensimmäisestä ruudusta. Kamera liukuu järven yli, ja klarinetin alkaessa laiturin päässä erottuu mies ja pyörä. Sama kamera kuin vanhassa a01:ssä, ilman karttaa."""
    o.puukatto = 150000
    AL.ilta(o, maasto=dict(y0=-6800, y1=3700, x0=-5200, x1=5200))
    RA.maa(-20, 30, .16)
    RA.puusto(-100, 560, tiheys=.026)
    o.laituri = RA.laituri()
    J.jaa(J.m_jaa(None, None, .40))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = AL.seisoo_laiturilla(o, h)
    ka = np.tile(e.P()["head"].mean(0) + np.array([.3, .30, -9.0]), (o.n + 1, 1))
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    AL.iltatuuli(o, h)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .35, "vakava": .4})
    AL.pyora_laiturilla(o, o.laituri[1] - 5.2)
    HU.Huuru(o, h, voima=.6)
    ke = N.valo(o.s, (3.4, o.laituri[1] + 1.2, 3.0), (0, o.laituri[1] - 1, 1.9), 90, .9, (1.0, .66, .40), "Iltavalo")
    re = N.valo(o.s, (-2.6, o.laituri[1] - 4.2, 3.6), (0, o.laituri[1] - 1, 1.9), 150, .7, (.62, .78, 1.0), "Reunavalo")
    AL.vain(o, (ke, re), h.osat)
    DE._ei_heijastu(o)
    paa = np.array([.05, o.laituri[1] - 1.0, RA.LAITURI_Z + 1.62])
    kl = (T("teema_klarinetti") - o.t0) / (o.t1 - o.t0)                                        # klarinetin alkaessa hän on 30 metrin päässä
    u = np.array([0, .18, .36, .50, kl, .80, .92, 1.0])
    dd = np.log(np.array([760, 430, 215, 110, 46, 19.0, 9.6, 7.0]))
    zz = np.array([62, 34, 17.5, 9.4, 4.6, 2.9, 2.2, 2.0])
    xx = np.array([60, 48, 30, 18, 8.0, 3.4, 2.3, 2.05])

    def kam(t, i):
        a = np.array([np.clip((t - o.t0) / (o.t1 - o.t0), 0, 1)])
        d = math.exp(M.pchip(u, dd, a)[0])
        return np.array([paa[0] + M.pchip(u, xx, a)[0], paa[1] + d, M.pchip(u, zz, a)[0]]), paa + np.array([-.06 * min(1, 3 / d), 0, -.04 - .012 * d * S_(d, 20, 300)]), 27 + 16 * S_(a[0], .45, 1.0)
    o.kamera(kam, None, keinu=.15)


PAP_L, PAP_K = .420, .420 * 2480 / 3508                                                      # A3-arkki vaakana, m


def m_paperi(tiedosto):
    """Painettu arkki: kuva paperista sellaisenaan, himmeä pinta, takaa tuleva valo kuultaa vähän läpi."""
    m, s, ul = uusi("Ilmoitus " + tiedosto)
    q = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("arkilla")})
    im = bpy.data.images.load(str(Q.Path(__file__).resolve().parent.parent / "models" / "paperit" / f"{tiedosto}.png") if hasattr(Q, "Path") else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "paperit", f"{tiedosto}.png"), check_existing=True)
    k = s.n("ShaderNodeTexImage", {"Vector": s.n("ShaderNodeCombineXYZ", {0: q.outputs[0], 1: q.outputs[1]}).outputs[0]})
    k.image, k.extension, k.interpolation = im, "EXTEND", "Cubic"
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": k.outputs[0], "Roughness": .82, "Specular IOR Level": .18})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: .10, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": k.outputs[0]})}).outputs[0], ul.inputs[0])
    return m


class Arkki:
    """Seinään naulattu paperi: kulmissa naulat, niiden välissä paperi kupruilee, ja alakulma, josta naula puuttuu, elää tuulessa. keski = paikka seinällä (x, z). irti = mikä kulma on auki: (1, -1) = oikea alakulma."""
    def __init__(self, o, tiedosto, keski, y, kallistus=0.0, irti=None, kupru=.006, siemen=1, tuuli=1.0):
        nx, nz = 120, 84
        u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz), indexing="ij")
        x, z = (u - .5) * PAP_L, (v - .5) * PAP_K
        r = np.random.default_rng(siemen)
        a = np.arange(nx * nz).reshape(nx, nz)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        ko = lambda t: sum(k * np.sin(p * x * 9 + q * z * 11 + f + w * t) for k, p, q, f, w in ((.5, 1, .4, 1.1, .0), (.35, -.6, 1.2, 2.7, .0), (.25, 1.7, -.9, .4, 0)))
        kul = [(sx, sz) for sx in (-1, 1) for sz in (-1, 1) if (sx, sz) != irti]
        d = np.min([np.hypot(x - sx * (PAP_L / 2 - .016), z - sz * (PAP_K / 2 - .016)) for sx, sz in kul], 0)
        pito = S_(d, .012, .11)                                                                  # naulan kohdalla paperi on seinässä kiinni
        self.irti = irti
        ca, sa = math.cos(kallistus), math.sin(kallistus)

        def muoto(t):
            h = .0015 + kupru * pito * (1 + .5 * ko(0))
            if irti:
                s_ = ((u if irti[0] > 0 else 1 - u) * 1.15 + ((1 - v) if irti[1] < 0 else v) * .95 - 1.28).clip(0)                      # etäisyys taitelinjasta kulmaan päin
                pu = .55 + .20 * math.sin(t * 2.1 + 1) + .16 * math.sin(t * 3.7) + .10 * math.sin(t * 8.3 + 2) * (1 + math.sin(t * 1.3))
                h = h + tuuli * pu * .070 * (s_ / .8) ** 1.6 + .004 * np.sin(18 * s_ - t * 11) * s_ * tuuli
            X, Z = x * ca - z * sa, x * sa + z * ca
            return np.stack([keski[0] + X, y - h, keski[1] + Z], -1).reshape(-1, 3)
        self.ob = Q.verkko("ilmoitus_" + tiedosto, muoto(o.t0), F, m_paperi(tiedosto), dict(arkilla=np.stack([u, v, 0 * u], -1).reshape(-1, 3)), silea=True)
        if irti:
            def paiv(t, i):
                self.ob.data.vertices.foreach_set("co", muoto(t).astype(np.float32).ravel())
                self.ob.data.update()
            o.joka(paiv)
        mn = N.aine("Ruosteinen naula", (.085, .048, .030), .55, .6) if N.aine.__code__.co_argcount >= 4 else N.aine("Ruosteinen naula", (.085, .048, .030), .55)
        for sx, sz in kul:
            X, Z = sx * (PAP_L / 2 - .016), sz * (PAP_K / 2 - .016)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=.0052, location=(keski[0] + X * ca - Z * sa, y - .0035, keski[1] + X * sa + Z * ca))
            n = bpy.context.object
            n.scale = (1, .45, 1)
            n.data.materials.append(mn)
            for q in n.data.polygons:
                q.use_smooth = True


def seina(o, lunta=0.0):
    """Harmaantunut lautaseinä, johon ilmoitukset naulataan. Seinän pinta on y = 0, katsotaan suunnasta -y."""
    g = TA.Laudat("lautaseina", TA.m_puu("Harmaa seina", (.115, .108, .10), (.150, .130, .110), kulunut=.95, marka=.55, lika=.35), None, .003, 7)
    x, r = -1.5, np.random.default_rng(5)
    while x < 1.5:
        w = r.uniform(.135, .175)
        g.lisaa((x + w / 2, .014 + r.uniform(-.002, .002), 1.5), (w - .006, .026, 3.0))
        x += w
    g.valmis()
    Q.laatikot("seinan_tausta", [(0, .060, 1.5)], [(3.4, .03, 3.0)], N.aine("Pimea", (.006, .005, .004), .9))


def iltaseina(o, lammin=1.0):
    """Sama hämärä kuin laiturilla: matala lämmin valo oikealta pitkin seinää, sininen taivas vasemmalta."""
    J.taivas(**AL.ILTA)
    o.valotus = .25
    seina(o)
    N.valo(o.s, (1.75, -1.05, 1.62), (0, 0, 1.5), 40 * lammin, .22, (1.0, .66, .38), "Iltavalo")
    N.valo(o.s, (-1.3, -1.7, 2.2), (0, 0, 1.5), 36, 1.4, (.62, .76, 1.0), "Taivaan sini")
    N.valo(o.s, (.2, -2.2, 1.5), (0, 0, 1.5), 20, 1.6, (1.0, .92, .82), "Edesta")


KE_X, KE_Z = .0, 1.50                                                                          # ilmoituksen keskikohta seinällä
pap = lambda u, v: np.array([KE_X + (u - .5) * PAP_L, 0.0, KE_Z + (.5 - v) * PAP_K])              # kohta paperilla: u vasemmalta, v ylhäältä 0..1


def vanha_ilmoitus(o):
    iltaseina(o)
    Arkki(o, "vanha", (KE_X, KE_Z), -.002, kallistus=math.radians(-1.1), irti=(1, -1))


def t02(o):
    """Hiljaisuus ennen ensimmäistä säveltä: kesäinen valokuva, pieni poika kädet levällään. Kamera peruuttaa, ja kuvan päällä lukee KADONNUT."""
    vanha_ilmoitus(o)
    a = lambda t: float(S_(t, o.t0 + .25, o.t1 - .35))
    et = lambda lev: lev / 36 * 62
    c0, c1 = pap(.250, .560), pap(.50, .350)
    o.kamera(lambda t, i: ((c0 + (c1 - c0) * a(t)) + np.array([.004, -et(.125 + (.462 - .125) * a(t)), .0]), c0 + (c1 - c0) * a(t), 62), None, keinu=.10)


def t02b(o):
    """Hän on löytänyt ilmoituksen: nimi ja ikä, ja sitten katse laskeutuu siihen, mitä ei vielä ole nähty: TULE KOTIIN."""
    vanha_ilmoitus(o)
    a = lambda t: float(S_(t, o.t0 + .7, o.t0 + .7 + .42 * (o.t1 - o.t0)))
    c0, c1 = pap(.50, .46), pap(.50, .745)
    et = lambda lev: lev / 36 * 62
    o.kamera(lambda t, i: ((c0 + (c1 - c0) * a(t)) + np.array([.0, -et(.470 - .003 * (t - o.t0)), .0]), c0 + (c1 - c0) * a(t), 62), None, keinu=.12)


def t05(o):
    """Yksi rivi ilmoituksesta: Lähti peuran perään metsään. Hän muistaa sen, kun poro katsoo häntä puiden välistä, ja lähtee silti."""
    vanha_ilmoitus(o)
    c = pap(.740, .603)
    lev = lambda t: .222 - .012 * float(S_(t, o.t0, o.t1))
    o.kamera(lambda t, i: (c + np.array([.0, -lev(t) / 36 * 62, .0]), c, 62), None, keinu=.10)


def lumivalli(ko):
    """Järveltä katsottuna tarkan pihan etureunan alla näkyi musta rako: reuna laskeutuu nyt rantaan hankena."""
    xa, xb, ya = -9.4, 10.4, -14.4

    def z(X, Y_):
        d = np.hypot(np.maximum(np.maximum(xa - X, X - xb), 0), np.maximum(ya - Y_, 0))
        r = np.asarray(TA.maan_korkeus(np.clip(X, xa + .05, xb - .05), np.maximum(Y_, ya + .05))[0], float)
        k = S_(d, .05, 2.7)
        e = np.minimum(np.minimum(X + 12.6, 13.6 - X), Y_ + 17.8 - .5 * HM.RA.kohina(X, X * 0, 1.6, 3, 22))      # ulkoreuna sukeltaa maan alle: valli ei lopu seinään
        return r * (1 - k) + np.asarray(ko.maa.maa(X, Y_), float) * k + .03 + .07 * np.sin(X * .9 + .6 * np.sin(Y_ * 1.3)) * k * (1 - k) * 4 + .05 * HM.RA.kohina(X, Y_, 1.1, 3, 21) - .45 * (1 - S_(e, 0, 1.3))
    HM._ruudukko("lumivalli", np.arange(-12.6, 13.61, .12), np.arange(-17.8, -13.75, .12), z, TA.m_kevatlumi("Lumivalli", True), lambda X, Y_: dict(lumi=np.ones(X.shape)))


def t04(o):
    """Hänen silmistään järven yli: sama punainen talo kuin valokuvassa, nyt lumisena iltahämärässä, ja oikeanpuoleisessa ikkunassa palaa valo. Välissä on vain jäätä."""
    lumivalli(KP.Koti(o, kuu=1.1, kajo=0, valotus=1.25))
    N.valo(o.s, (-34, -46, 15), (.5, 0, 2.5), 26000, 7, (1.0, .60, .46), "Iltarusko").visible_glossy = False
    a = lambda t: float(S_(t, o.t0 - .8, o.t1 + .8))
    o.kamera(lambda t, i: (np.array([2.0, -150 + 12 * a(t), 7.5]), np.array([.55, -20, .25]), 165), None, keinu=.25)


# ---------- 2. matkalla: mihin hän on menossa ----------

def kesa(o, auki=None, veto=lambda t: .45 + .25 * math.sin(t * 1.1), ruoho=None, **k):
    """Kotipiha alkukesän iltana ilman ketään. auki = oven asento ajan funktiona (None = auki niin kuin muistossa)."""
    vanha = TA.Talo
    if auki is not None:
        TA.Talo = lambda *a, **kw: vanha(*a, **{**kw, "auki": auki})
    try:
        return KE.Kesakoti(o, tippa=[], veto=veto, jarvi=k.pop("jarvi", False), valotus=k.pop("valotus", 1.15), putoava=None, **({"ruoho": ruoho} if ruoho else {}), **k)
    finally:
        TA.Talo = vanha


def LAT_():
    return TA.LAT


def t08(o):
    """Huippu ja lasku (alku.a08 ilman karttaa): harjun laki, koko järvi täynnä hänen jälkiään. Kun ylä-äänet sammuvat yksi kerrallaan, railojen valo himmenee, ja hän pienenee tielle: hän ei katso taakseen."""
    b = AL._iskut(o)
    w = AL.ilta(o)
    tl = T("huippu_laskee")
    AL.rannan(o, 318, 470, tark=.13)
    n1 = 1 - S_(o.t, T("teema_huippu") - .3, T("teema_huippu") + .8)
    h, e, p, v = AL.pyoraile(o, 336, b, kumara=.7, seisoo=.85 * n1, ilme=lambda t: {"ilo": .7}, tarkkuus=1)
    AL.valaise(o, h, p, teho=1.4)
    ox = lambda t: float(np.interp(t, o.t, e.X[:, 0]))
    vanhat = [o.t0 - 5.5 + .1 * i for i in range(13)]
    ra = AL.jarvi(o, vanhat + b, [150 + 14.5 * i for i in range(13)] + [ox(t) + 6 for t in b], x0=20, x1=640, hehku=2.2)
    k = AL._kehys(o, e, 1.2)
    tu = T("teema_huippu")
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    teho, au = bg.inputs[1].default_value, bpy.data.objects["Kajo"].data
    kajo = au.energy

    def hiipuu(t, i):
        x = float(1 - S_(t, tl + .4, o.t1 + .6))
        bg.inputs[1].default_value, au.energy = teho * (.50 + .50 * x), kajo * (.40 + .60 * x)
        DE._saada(ra, "hehkuteho", 2.2 * (.10 + .90 * x))
    o.joka(hiipuu)

    def kam(t, i):
        a = S_(t, o.t0 + .4, tu + 2.6)
        c = float(S_(t, tl - 1.5, o.t1 + 1.6))
        C = k(i, [-3.6 - 8.5 * a - 13.0 * c, -2.2 - 5.6 * a - .6 * c, 1.25 + 5.0 * a + 3.4 * c])
        return C, k(i, [5.0 + 21 * a + 6 * c, 7.0 + 34 * a - 19 * c, .95 - .7 * a]), 25
    o.kamera(AL._irti(o, kam, e=e, kauas=60, linja=4.5), None, keinu=.6)


def rata(P, n=400):
    """Pehmeä käyrä pisteiden kautta: (n, 2)."""
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    l = np.linspace(0, L[-1], n)
    return np.column_stack([M.pchip(L, P[:, k], l) for k in (0, 1)])


def pyoranjalki(o, maa, P, syv=.014):
    """Yhden pyörän ura lumessa pisteiden P kautta: kaksi rengasta lähes päällekkäin, ei ketään paikalla."""
    p = rata(P)
    n = np.gradient(p, axis=0)
    n = np.column_stack([-n[:, 1], n[:, 0]]) / np.linalg.norm(n, axis=1, keepdims=True)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    h = .016 * (np.sin(l * 2.1) + .5 * np.sin(l * 5.3))
    z = np.asarray(maa(p[:, 0], p[:, 1]), float) - syv * (.9 + .1 * np.sin(l * 1.7))
    o.hanki.jalki([("ura", np.column_stack([p, z])), ("ura", np.column_stack([p + n * h[:, None], z]))])


def hamara(haja, nakyva):
    """Taivaskuvan valo ja näkyvä taivas hämärämmäksi ja sinisemmäksi: (kertoimet)."""
    t = bpy.context.scene.world.node_tree
    for n, k in (("hajavalo", haja), ("nakyva", nakyva)):
        t.nodes[n].outputs[0].default_value *= k
    return t.nodes["hajavalo"].outputs[0], t.nodes["nakyva"].outputs[0]


def t07(o):
    """Silta: rantatie kaartaa oikealle, poispäin. Edessä, pienen metsätien päässä, kuultaa kodin valo, ja pyörän jälki jatkaa suoraan sitä kohti. Häntä ei näy, vain se, minkä hän päätti."""
    paa, sivu = rata([(-34, -25), (-9, -12), (0, -5.5), (10, -1.5), (34, 2.0), (90, 6)], 60), rata([(0, -5.5), (.5, 8), (-.4, 34), (0, 120)], 40)
    maa = ME.Maa([], (), tiet=[(paa, 2.7), (sivu, 1.55)])
    ME.valaistus(o, korkeus=7.0, aurinko=1.5, valotus=.25, vari=(1.0, .50, .42), taivas=.09)
    hamara(.62, .55)
    ME.maa_verkot(maa, -9, 9, -17, 14)
    P = ME.kuuset(maa, kiellot=[(-4, -15, 5.5)], linjat=[((-1, -9), (0, 20), 1.9), ((-5, -16), (-1, 4), 2.4), ((-4, -15), (0, 118), 1.5)], lisat=[(-4.4, 2.5, 11.5), (-5.6, 8.5, 13.0), (4.6, 5.5, 12.0), (-3.9, 15, 12.5), (4.2, 15, 12), (9.5, 6.5, 11)])
    ME.ei_pudotusta(o, maa, P)
    pyoranjalki(o, maa, [(-20, -18.6), (-8.5, -12.6), (-3.0, -8.4), (-.2, -4.6), (.35, 0), (.55, 8), (-.1, 20), (-.4, 34)])
    z = float(maa(0, 112))
    HM.valopiste(o, (-.1, 112, z + 1.9), teho=700, koko=.42)
    ME.Kiteet(o, (0, -6, 3), (9, 9, 3.4), n=1800, putoa=.14, varina=.10)

    def kam(t, i):
        q = float(S_(t, o.t0 + .12 * (o.t1 - o.t0), o.t1 + .8))
        K_ = np.array([-4.8 + 4.5 * q, -14.2 + 8.4 * q, 1.75 - .70 * q])
        g = S_(q, .0, .60)
        return K_, np.array([1.6, 3.0, .9]) * (1 - g) + np.array([.15, 20, 1.15]) * g, 30 + 2 * q
    o.kamera(kam, None, keinu=.3)


def t07b(o):
    """Basso palaa: yö metsätiellä muuttuu aamuksi. Kamera kulkee pyörän jälkeä pitkin ja pysähtyy generaalipaussiin täsmälleen siihen kuvaan, josta m01 alkaa: aurattu tie loppuu, ja hän seisoo lumen edessä."""
    maa = ME.Maa([], [(0, 4, 2.0)], tiet=[(np.array([[0.0, -75.0], [0.0, .6]]), 1.75)])
    su = ME.valaistus(o)
    ME.maa_verkot(maa, -6.5, 6.5, -47, 8)
    k0, k1 = np.array([.9, -12.2, .50]), np.array([.8, -11.2, .55])
    P = ME.kuuset(maa, kiellot=[(.9, -12, 3.0)], linjat=[((.9, -12), (0, 1), 2.0), ME.valotie(0, 0, 2.2), ((.7, -50), (.9, -12), .9), ME.valotie(0, -18, 2.0), ME.valotie(0, -30, 1.6)], lisat=[(-4.6, -5.6, 11.5), (5.9, -5.0, 9.0), (-5.6, 3.5, 13.0), (4.9, 4.6, 12.0)])
    ME.ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, PI + .15, (-.25, .0), rauha=.7, syv=-.008)
    e.katso(e.P()["head"] + np.array([.3, -.5, -5.0]), .8)
    DE.nayttele(o, h, e, .3, kangas=False)
    y = np.r_[np.linspace(-46, -15.0, 60)[:-1], np.linspace(-15.0, -1.3, 60)]
    p = ME.pyora_lumessa(o, maa, .835, -.431, PI - .35, .016, np.column_stack([.03 + .057 * np.maximum(np.minimum(y, -4.5) + 4.5 - 0, -1e9).clip(-1e9, 0) * 0 + .057 * np.maximum(y + 4.5, 0) ** 2 + .05 * np.sin(y * .55) * S_(-y, 2.0, 5.0), y]))
    HU.Huuru(o, h, vali=2.2, voima=1.5)
    ME.valaise(o, h, 420, 40, p.osat)
    ME.Kiteet(o, (0, -18, 3.5), (9, 22, 3.6), n=3600, putoa=.10, varina=.10)
    ha, na = hamara(1.0, 1.0)
    h0, n0, aur = ha.default_value, na.default_value, su.data.energy
    x = lambda t: float(S_(t, o.t0 + .5, o.t1 - .15))

    def aamu(t, i):
        q = x(t)
        su.data.energy = aur * q ** 1.6
        ha.default_value, na.default_value = h0 * (.13 + .87 * q ** 1.3), n0 * (.07 + .93 * q ** 1.6)
    o.joka(aamu)
    ease = lambda t: float(M.pchip(np.array([o.t0, o.t0 + .25 * (o.t1 - o.t0), o.t0 + .62 * (o.t1 - o.t0), o.t1 - .25, o.t1 + 9]), np.array([0, .26, .74, 1.0, 1.0]), np.array([t]))[0])

    def kam(t, i):
        q = ease(t)
        C = np.array([.45, -43.0, .78]) * (1 - q) + k0 * q
        return C, np.array([.1, C[1] + 14.2, .75]) * (1 - S_(q, .35, 1.0)) + np.array([.1, 2, 2.75]) * S_(q, .35, 1.0), 25
    o.kamera(kam, None, keinu=.12)


# ---------- 3. metsä: yksi jäi katsomaan ----------

def t06(o):
    """Pyörä odottaa siinä, mihin hän sen työnsi (metsa.m19 ilman häntä): matka kotiin jatkuisi tästä, ja hänen jälkensä vievät siitä metsään."""
    maa = ME.Maa([(np.array([[0.0, -40.0], [0.0, 60.0]]), 1.6)], [(0, 0, 2.5)])
    ME.valaistus(o, aurinko=11.0, korkeus=9.0, valotus=.80, koitto=((1.0, .46, .18), 2.2))
    bpy.data.objects["Aurinko"].rotation_euler[2] = math.radians(-14)
    ME.maa_verkot(maa, -6, 6, -7, 15, jako=4)
    P = ME.kuuset(maa, alue=(-70, 70, -12, 130), kiellot=[(.8, -5.5, 3.2)], linjat=[((.8, -5.5), (0, 25), 2.2)], lisat=[(-3.7, 2.4, 12), (3.9, 4.6, 12.5), (-3.8, 10.5, 12), (4.0, 13, 13)])
    ME.ei_pudotusta(o, maa, P)
    o.hanki.jalki(HK.jono(np.column_stack([.05 + .10 * np.sin(np.linspace(0, 7, 40)), np.linspace(-.4, 16, 40)]), maa, .24, .155, .075, .62, .13))
    y = np.linspace(-6.8, -.75, 40)
    py = ME.pyora_lumessa(o, maa, -.801, .428, math.pi + .85, .085, np.column_stack([1.15 - .80 * S_(y, -3.4, -.4) + .05 * np.sin(y * 1.3), y]))
    c = N.valo(o.s, (-2.2, -2.8, 2.2), (-.8, .4, .6), 60, 2.0, (.52, .70, 1.0), "Taivasvalo")
    AL.vain(o, (c,), py.osat)
    ME.Kiteet(o, (0, 2, 1.4), (3, 5, 1.8), n=1800, putoa=.22)
    a = lambda t: float(S_(t, o.t0 - .8, o.t1 + .8))
    o.kamera(lambda t, i: (np.array([.62 - .16 * a(t), -3.9 + .5 * a(t), .72]), np.array([-.52, .9, .66]), 40), None, keinu=.3)


def t09(o):
    """Välike, yksi näppäys tahdissa: kaikki muut pakenivat, mutta yksi poro on pysähtynyt puiden väliin ja katsoo häntä. Sama poro, jota hän melkein kosketti. Hänen silmistään, pitkällä linssillä."""
    maa = ME.Maa([(np.array([[0.0, -30.0], [0.0, 90.0]]), 1.7)], [(0, 0, 2.5)], nousu=.13)
    ME.valaistus(o, aurinko=7.4, korkeus=11, valotus=.80)
    ME.maa_verkot(maa, -4, 4, 8, 20)
    P = ME.kuuset(maa, alue=(-70, 70, -14, 130), kiellot=[(.5, -5, 6.5), (.35, 14.2, 2.2)], linjat=[((.3, -5), (.35, 14), 1.5), ME.valotie(.35, 14, 2.0, 60)], lisat=[(-3.3, 16.5, 11), (3.9, 17.2, 12), (-2.6, 21, 12), (1.6, 23.5, 13)])
    ME.ei_pudotusta(o, maa, P)
    to = TU.Tokka(o, maa, [(.35, 14.2, .10, 205, 1.02)], kamera=(.2, 6.0), karvaa=60000, paa=0)
    o.joka(to.paivita)
    TU.tokan_valo(o, to, (-3, 9, 4.5), (.35, 14.2, 1.2), 420)
    rv = N.valo(o.s, (3.0, 17.5, 3.2), (.35, 14.2, 1.3), 620, .9, (1.0, .58, .28), "Poron reuna")
    AL.vain(o, (rv,), TU.turkit(to))
    ME.kulta(o, (1.0, 17.0, 1.2), o.t0 - 2, teho=9000, sade=2.6, vaim=90)
    z = float(maa(.35, 14.2))
    tu = to.p[0]["malli"].turpa() - [0, .03, .03]
    ME.Pilvet(o, [(t0 + .06 * j, *tu, -.10, -.50, -.10, .055, 1.5) for t0 in np.arange(o.t0 + .35, o.t1, 2.1) for j in range(8)], vajoaa=-.05, tiheys=1.3, vokseli=.035, pyorre=.05, tuuli=(0, .05))
    ME.Kiteet(o, (.3, 8, z + 1.2), (2.6, 7, 1.6), n=1500, koko=.0018, putoa=.22, tuuli=(.05, 0))
    a = lambda t: float(S_(t, o.t0 - 1, o.t1 + 1))
    zk = float(maa(.1, -.5)) + 1.62
    o.kamera(lambda t, i: (np.array([.10, -.5 + .6 * a(t), zk]), np.array([.20, 14.2, z + 1.06]), 84), None, keinu=.5)


# ---------- 4. pysäkki ja penger ----------



def t13(o):
    """Näppäykset yksin: sama lätäkkö kuin harju.y20b, mutta siinä seisoo kahdeksanvuotias kädet levällään niin kuin ilmoituksen kuvassa. Leikkaus ottaa tästä vain peilikuvan: mies seisoo tiellä, ja vedestä katsoo poika."""
    maa, v, m = HA.aamulla(o, lahi=(-5, 5, -4, 9), tuuli=.03)
    h = H.Ihminen("lapsi", 2, asu="kotipoika", nimi="Kullervo")
    e = M.Esitys(h.luut, "113_23", [(o.t0 - 1, 5.35), (o.t1 + 1, 5.65)], o.t, suunta=.12, paikka=(0, -4.1), rauha=.5)
    e.L[:, 1] += float(maa(0, 4.1)) + .002
    e.katso(keho((.1, 1.2, .0)), .7)
    e.katse(keho((.1, 1.2, .0)), 1.0)
    h.esita(e, o.ruudut, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": 1.1, "hellyys": .3})
    HA.aamuvalo(o, h, 340, 150)
    p = h.P["head"].mean(0)
    f = N.valo(o.s, tuple(p + [-1.6, -3.4, -.2]), tuple(p - [0, 0, .45]), 260, 1.2, (1.0, .82, .62), "Pojan valo")
    AL.vain(o, (f,), h.osat)
    f.visible_glossy = False
    r = np.random.default_rng(9)
    z = float(maa(0, 0)) + .014
    D = [(t, r.uniform(-1.1, 1.1), r.uniform(-.7, 2.3), .45 + 1.3 * w) for t, w in HA.nappaykset(o.t0 - .3, o.t1, .24, .16)]
    HA.Lampi(o, (0, .95, z), (6.0, 6.0), D, tark=.011, syv=.0024)
    HA.Pisarat(o, D, np.array([z + 1.2] * len(D)), z)
    o.kamera(lambda t, i: (np.array([-.25 + .20 * S_(t, o.t0, o.t1), -1.65, .50]), np.array([.0, 1.15, 0.0]), 31), None, keinu=.2)


def aamubussi(fn):
    """Vanha otos sellaisenaan, mutta bussin mentyä taulussa on seuraava lähtö: 06:50."""
    def f(o):
        vanha = HA.rivit
        HA.rivit = lambda t: ("7 KOLI", "06:50") if t >= T("isku_fis") + .9 else vanha(t)
        try:
            fn(o)
        finally:
            HA.rivit = vanha
    f.__doc__ = fn.__doc__
    return f


# ---------- 5. bussissa: mitä hän toivoo ----------

def t14(o):
    """Lautanen ja laajennus: huuruun piirretty talo on kesäinen koti. Kamera kulkee rannasta polkua pitkin niin kuin lapsi juoksisi kotiin, kahdeksanvuotiaan silmien korkeudella, portaille ja avoimelle ovelle."""
    kesa(o, ruoho=dict(kamera=(.3, -9.0), sade=17.0, tiheys=48), valotus=1.10)
    ma = KE.Kesamaa()
    lp = lambda y: .45 * np.sin(y * .42) + .04 * y
    L_ = o.t1 - o.t0
    yy = lambda t: float(M.pchip(np.array([o.t0 - 9, o.t0, o.t0 + .22 * L_, o.t0 + .55 * L_, o.t0 + .85 * L_, o.t1, o.t1 + 9]), np.array([-17.4, -17.4, -15.2, -9.0, -4.3, -2.9, -2.9]), np.array([t]))[0])

    def kam(t, i):
        y = yy(t)
        x = .6 * lp(y) + .25
        zz = float(ma.maa(x, y)) + 1.16 + .55 * float(S_(y, -4.6, -2.9)) + .018 * math.sin((y + 20) * 4.1) * float(S_(y, -16.5, -14) * (1 - S_(y, -6, -4)))
        g = float(S_(y, -12, -3.2))
        return np.array([x, y, zz]), np.array([.55, 0, 1.75]) * (1 - g) + np.array([.03, .9, TA.LAT + 1.18]) * g, 30 + 2 * g
    o.kamera(kam, None, keinu=.35)


# ---------- 6. ovella ----------

MITAT = ((5, 1.232), (6, 1.285), (7, 1.335), (8, 1.382))                                          # ovenpieleen viilletyt pituudet lattiasta; viimeinen on kahdeksanvuotiaan
_LUVUT = {5: [(.85, 1, .12, 1), (.12, 1, .10, .56), (.10, .56, .62, .60), (.62, .60, .84, .34), (.84, .34, .60, .03), (.60, .03, .08, .08)],
          6: [(.75, 1, .28, .66), (.28, .66, .10, .28), (.10, .28, .42, 0), (.42, 0, .84, .24), (.84, .24, .62, .52), (.62, .52, .16, .40)],
          7: [(.08, 1, .88, 1), (.88, 1, .38, 0)],
          8: [(.50, .54, .18, .78), (.18, .78, .50, 1), (.50, 1, .80, .78), (.80, .78, .50, .54), (.50, .54, .10, .24), (.10, .24, .50, 0), (.50, 0, .90, .24), (.90, .24, .50, .54)]}


def mitat_ovenpieleen():
    """Ovenpielen nimi KULLERVO saa yläpuolelleen pituusmerkit: viiva ja ikä. Kutsutaan ennen kuin talo rakennetaan."""
    TA.PIELI_ALA = (-TA.PIELI_L / 2, TA.PIELI_L / 2, .70, 1.50)

    def merkit():
        px = .00016
        W_, H_ = int(TA.PIELI_L / px), int((TA.PIELI_ALA[3] - TA.PIELI_ALA[2]) / px)
        ura, r = np.zeros((H_, W_), np.float32), np.random.default_rng(12)
        TA._piirra(ura, TA.PIELI_ALA, TA._vedot("KULLERVO", -.041, TA.NIMI_Z, .0078, TA.NIMI_K, .0104, r, .06), .0021)
        for n, z in MITAT:
            TA._piirra(ura, TA.PIELI_ALA, [(-.052, z + r.normal(0, .0006), .004, z + r.normal(0, .0008))], .0021)
            TA._piirra(ura, TA.PIELI_ALA, [(.016 + a * .0125, z - .009 + b * .0205, .016 + c * .0125, z - .009 + d * .0205) for a, b, c, d in _LUVUT[n]], .0019)
        return TA._kuva("Pielen merkit", (ura, np.zeros_like(ura), np.zeros_like(ura)))
    TA._pielen_merkit = merkit


def _pieli(o, merkit=True):
    if merkit:
        mitat_ovenpieleen()
    ko = KP.Koti(o, metsa=False, jarvi=False)
    N.valo(o.s, (2.1, -.75, TA.LAT + 1.9), (TA.PIELI_X, TA.PIELI_Y, TA.LAT + 1.25), 15, .16, (1.0, .74, .48), "Kuistin valo").visible_glossy = False
    N.valo(o.s, (-.4, -2.0, TA.LAT + 1.2), (TA.PIELI_X, TA.PIELI_Y, TA.LAT + 1.25), 6.0, .8, (.62, .76, 1.0), "Taivas").visible_glossy = False
    return ko


NIMEN_KUVA = lambda z, dy=-.86: (np.array([TA.PIELI_X + .03, dy, TA.LAT + z + .012]), np.array([TA.PIELI_X + .005, TA.PIELI_Y, TA.LAT + z]))


def t15n(o):
    """Ovenpielessä on hänen nimensä, kulunut ja tumma."""
    _pieli(o, merkit=False)
    k, g = NIMEN_KUVA(1.126)
    o.kamera(lambda t, i: (k, g, 62), None, keinu=.10)


def t15a(o):
    """Sama nimi kesällä, juuri kaiverrettu: viillot ovat vielä vaaleaa puuta. Kaivertamista ei näytetä. Kun kuva avautuu, ovella on pienen pojan varjo, ja hän katsoo nimeään. Sitten isän varjo lankeaa koko oven yli ja jää siihen."""
    import inspect
    lahde = inspect.getsource(TA.m_pieli).replace("(.050, .034, .022)", "(.50, .27, .10)").replace(".05, .55, 0, .80)", ".03, .35, 0, 1.0)")
    vanha = TA.m_pieli
    exec(lahde, TA.__dict__)                                                                   # tuore puu viiltojen pohjalla vuosien lian tilalla
    ko = kesa(o, auki=lambda t: 0.0, valotus=1.05, aurinko=4.2)
    TA.m_pieli = vanha
    for ob in o.s.objects:
        if "kaspaikka" in ob.name.lower() or ob.name.startswith("vuorilauta"):
            ob.hide_render = ob.name.startswith("kaspaikka")
    fi, el = math.radians(20), math.radians(9)
    ko.aurinko.rotation_euler = (math.radians(-90) + el, 0, PI - fi)
    x_ = lambda varjo, d: varjo - d * math.tan(fi)                                               # missä seistään, jotta varjo osuu oven kohtaan varjo
    lattia = lambda a, b: 0 * np.asarray(a, float) + TA.LAT
    poika = H.Ihminen("lapsi", 1, asu="kotipoika", nimi="Kullervo")
    e = M.Esitys(poika.luut, "77_02", [(o.t0 - 1, .8), (o.t1 + 1, 2.6)], o.t, suunta=PI / 2 + .35, paikka=(x_(.30, .62), .62), rauha=.5)
    e.L[:, 1] += TA.LAT + .012
    e.rennot(PI / 2 + .35)
    e.katso(np.tile(keho((TA.PIELI_X, 0, TA.LAT + 1.14)), (e.n, 1)), .8)
    poika.esita(e, o.ruudut, .10)
    isa = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Sukulainen")
    kannat = np.array([8.88, 9.79, 10.75, 11.75, 12.70])                                         # sama oikean ihmisen kävely kuin kesän varjossa (kesa.IsanVarjo), omassa vauhdissaan
    perilla = o.t0 + 4.0
    with K.ilman_nollakohtaa():
        f = KE.AS.Tallenne(o, isa, lattia, "91_10", [*zip(perilla + kannat - 12.70, kannat), (perilla + 30, 12.84)], (x_(.10, 1.20), -1.20), PI, 12.80, peili=True, haara=lambda b: .08 * float(S_(b, 11.8, 12.4)))
    DE.nayttele(o, isa, f, .5, kangas=False)
    isa.osat.remove(isa.hius)
    isa.hius.hide_render = True
    isa.osat.append(KE.lyhyt_tukka(o, isa))
    for h in (poika, isa):
        for q in h.osat:
            for a_ in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                setattr(q, a_, False)
    k0, g0 = NIMEN_KUVA(1.126)
    k1, g1 = np.array([.26, -2.75, TA.LAT + 1.26]), np.array([.17, 0, TA.LAT + 1.17])
    u = lambda t: float(S_(t, o.t0 + .55, o.t0 + 1.9))
    o.kamera(lambda t, i: (k0 + (k1 - k0) * u(t), g0 + (g1 - g0) * u(t), 62 - 20 * u(t)), None, keinu=.12)


def t15(o):
    """Nyt: nimen yläpuolella ovat isän viiltämät mitat, 5, 6, 7, 8. Kamera nousee viivalta toiselle laulun noustessa, ja kahdeksikon jälkeen lauta on tyhjä: siihen se loppui."""
    _pieli(o)
    L_ = o.t1 - o.t0
    z = lambda t: float(M.pchip(np.array([o.t0 - 9, o.t0 + .06 * L_, o.t0 + .78 * L_, o.t1, o.t1 + 9]), np.array([1.126, 1.130, 1.415, 1.425, 1.425]), np.array([t]))[0])
    o.kamera(lambda t, i: (*NIMEN_KUVA(z(t)), 62), None, keinu=.10)


def merkkeineen(fn):
    """Vanha otos sellaisenaan, mutta ovenpielessä on pituusmerkit."""
    def f(o):
        mitat_ovenpieleen()
        fn(o)
    f.__doc__ = fn.__doc__
    return f


# ---------- 7. loppu ----------

def t16(o):
    """Hiljaisuus viimeisen sävelen jälkeen: sama seinä kuin alussa. Vanhan paperin päällä on uusi, ja siinä on ovikameran kuva hänestä. TULE KOTIIN. Emme tunteneet sinua."""
    J.taivas(**AL.ILTA)
    o.valotus = .25
    seina(o)
    Arkki(o, "vanha", (KE_X - .115, KE_Z - .075), -.002, kallistus=math.radians(-3.2), irti=(1, -1), tuuli=.0)
    Arkki(o, "uusi", (KE_X, KE_Z), -.011, kallistus=math.radians(.7), irti=None, kupru=.003, siemen=4)
    N.valo(o.s, (-1.6, -1.2, 1.9), (0, 0, 1.5), 42, .35, (.74, .84, 1.0), "Aamun sini")
    N.valo(o.s, (1.5, -1.8, 2.0), (0, 0, 1.5), 34, 1.2, (1.0, .84, .66), "Aamun kajo")
    N.valo(o.s, (.2, -2.2, 1.5), (0, 0, 1.5), 20, 1.6, (1.0, .96, .92), "Edesta")
    ME.NYKY, ME.PILVEN_VALO, ME.PILVEN_VARI = o, .085, (.46, .44, .72)
    ME.Kiteet(o, (0, -.45, 1.55), (.55, .30, .40), n=260, koko=.0016, putoa=.30, tuuli=(.05, 0))
    L_ = o.t1 - o.t0
    a = lambda t: float(S_(t, o.t0 + .6, o.t0 + .30 * L_))
    b = lambda t: float(S_(t, o.t0 + .42 * L_, o.t0 + .66 * L_))
    et = lambda lev: lev / 36 * 62
    c0, c1, c2 = pap(.250, .47), pap(.50, .350), pap(.50, .745)

    def kam(t, i):
        c = c0 + (c1 - c0) * a(t) + (c2 - c1) * b(t)
        return c + np.array([0, -et(.190 + (.462 - .190) * a(t) + .008 * b(t)), 0]), c, 62
    o.kamera(kam, None, keinu=.10)


def ilmoituksen_edessa(o, paperi, x, valo=34, ilta=.30):
    """Hän seisoo oman katoamisilmoituksensa edessä ja lukee sitä: tallenne 77_02 niin kuin laiturilla, sama iltatuuli, kädet rajautuvat pois."""
    iltaseina(o, ilta)
    Arkki(o, paperi, (x, 1.60), -.002, kallistus=math.radians(-1.1), irti=(1, -1), tuuli=.6)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    AL.iltatuuli(o, h)
    e = M.Esitys(h.luut, "77_02", [(o.t0, .8), (o.t1, .8 + .4 * (o.t1 - o.t0))], o.t, suunta=math.pi - .95, paikka=(-.285, .44), rauha=.35)
    e.rennot(math.pi - .95)
    e.katso(np.tile(np.array([.74, 1.42, .30]), (o.n + 1, 1)), .9)                             # luuston akselit: x, ylös, kohti kameraa
    e.katse(np.tile(np.array([.45, 1.50, .06]), (o.n + 1, 1)), 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .75, "vakava": .3})
    N.valo(o.s, (1.35, -1.5, 2.05), (-.15, -.42, 1.62), valo, .30, (1.0, .66, .32), "Iltavalo kasvoihin")


def t03(o):
    """Hän on löytänyt ilmoituksen: sama keltainen tukka kuin pojalla kuvassa. Siksi hän menee laiturin päähän katsomaan järven yli."""
    ilmoituksen_edessa(o, "vanha", .165, 26, .34)
    a = lambda t: float(S_(t, o.t0 - .6, o.t1 + .6))
    o.kamera(lambda t, i: (np.array([.012 * a(t), -2.05, 1.60]), np.array([.012 * a(t), 0, 1.592]), 82 + 7 * a(t)), None, keinu=.10)


def juliste(o):
    """Sama pikkukuvaan, englanti isona. Ei elokuvaan."""
    ilmoituksen_edessa(o, "vanha_en", .170)
    o.kamera(lambda t, i: (np.array([.0, -2.05, 1.615]), np.array([.0, 0, 1.612]), 87), None, keinu=0)


def _vanha(moduuli, nimi):
    """(alku, loppu, funktio) vanhasta otoslistasta."""
    return next((a, b, f) for n, a, b, f in moduuli.otokset() if n == nimi)


def otokset():
    import koti
    kl, s16 = tahti(7.5), T("viimeinen") + 3.0
    y12, y20b, p07a, p07d, p09l, k05 = _vanha(HA, "y12"), _vanha(HA, "y20b"), _vanha(koti, "p07a"), _vanha(koti, "p07d"), _vanha(koti, "p09l"), _vanha(koti, "k05")
    L = [("t02", -AL.HILJAA, T("alku"), t02), ("t01", T("alku"), kl, t01), ("t02b", kl, T("klarinetti_laskee"), t02b), ("t03", tahti(7), tahti(8.5) + .4, t03), ("t05", tahti(117), tahti(118) + .2, t05), ("t06", *_vanha(ME, "m09c")[:2], t06), ("t04", T("klarinetti_laskee"), T("teema_oboet"), t04), ("t08", T("huippu_nousu"), T("silta"), t08),
         ("t07", T("silta"), T("silta_basso"), t07), ("t07b", T("silta_basso"), _vanha(ME, "m01")[0], t07b), ("t09", tahti_ennen(T("isku_3"), 2), T("isku_3") - .28, t09), ("t12", y12[0], y12[1], aamubussi(y12[2])),
         ("t13", y20b[0], y20b[1], t13), ("t14", T("lautanen_3"), _vanha(__import__("paluu"), "p04b")[0], t14), ("t15n", T("laulu_nousu"), T("laulu_nousu") + 1.6, t15n), ("t15a", T("laulu_nousu") + 1.6, p07a[0], t15a), ("t15", p07a[0], T("laulu_kaantyy"), t15),
         ("t15b", p07d[0], p07d[1], merkkeineen(p07d[2])), ("t15c", p09l[0], p09l[1], merkkeineen(p09l[2])), ("t15d", k05[0], k05[1], merkkeineen(k05[2])), ("t16", s16, s16 + 11.5, t16), ("juliste", s16 + 11.5, s16 + 13.0, juliste)]
    r = lambda x: round(x * N.FPS) / N.FPS
    return [(n, r(a), r(b), f) for n, a, b, f in L]


def tahti_ennen(t, n):
    """Tahtiviiva n tahtia ennen hetkeä t."""
    import otos
    V = sorted(v for v in otos.TAHDIT.values() if v < t - .2)
    return V[-n]
