"""Näytösdemo, kooda 10:54,5-12:05: Kullervo Pielisen mustalla jäällä. Vain sellaista, minkä kone laskee itse oikein: ei otteita, ei esineitä käsissä."""
import math
import os

import bpy
import numpy as np

import hahmo as H
import jarvi as J
import liike as M
import nayttamo as N
import paikat as Q
from otos import ISOT
from otos import SYKE as _SYKE
from otos import T, mh, tahti

S_ = M.pehmea
SYKE = [q for q in _SYKE if T("syke_yksin") - .2 < q < T("syke", True) - 3.5]                            # bassojen näppäykset (analysis/iskut.py)
VALI = (SYKE[-1] - SYKE[0]) / (len(SYKE) - 1)
ASKEL = [SYKE[0] - VALI * k for k in range(14, 0, -1)] + SYKE + [SYKE[-1] + VALI * k for k in range(1, 60)]
def _isoja(a, b, vali=.6):
    """Isot iskut hetkien a ja b välissä datasta (analysis/iskut.py), väliä vähintään vali."""
    out = []
    for t, w in ISOT:
        if a <= t <= b and w >= .44 and (not out or t - out[-1] >= vali):
            out.append(t)
    return out


ISKUT = [T("kooda"), T("kooda_kohotahti"), T("kooda_oktaavi"), T("kooda_patarumpu")] + _isoja(T("kooda_lasku") - .1, T("kooda_h_pohja") - 1.2, 1.2)[:4]
JULISTUS2 = _isoja(T("kooda_2") - .15, T("F_duuri") - 1.3)
KAVELY = "104_02"
TAHDET = 3.0


def maailma(o, metsa=True, kajo=.55, teho_rev=1.0, kuu=.35, **k):
    J.taivas(koitto=((.95, .23, .055), kajo), **k)
    n = J.maasto(o)[1] if metsa else 0
    s = N.valo(o.s, (0, 0, 50), (0, 0, 0), kuu, 1, (.62, .76, 1.0), "Kuu")
    s.data.type, s.data.angle = "SUN", math.radians(1.2)
    s.data.energy = kuu
    s.rotation_euler = (math.radians(56), 0, math.radians(-38))
    rev = J.Revontulet(o, teho=teho_rev)
    o.joka(rev.paivita)
    return rev


def mies(o, tarkkuus=1, kangas=True):
    h = H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")
    return h


def nayttele(o, h, e, kourat=.3, kangas=True, rulla=34):
    """Liike ja kangas. Kankaan esirulla ajetaan ennen otoksen alkua (ruudut 1-rulla .. 0)."""
    if getattr(h, "nimi", "") != "Sukulainen":
        o.mies = h
        kangas = True                                                                       # paita on joka kohtauksessa samaa kangasta: jäykkänä se näytti ilmapallolta (Niko 29.12.2026: "miksi se ei ole sama kuin kaikissa muissa kohtauksissa?")
    if kangas:
        h.esirulla(e, rulla)
        r = np.arange(1 - rulla, o.n + 2)
        h.esita(e, r, kourat)
        h.kangas(int(r[0]), int(r[-1]), 6)
        o.esirulla = (int(r[0]), 0)
        for q in (h.P, h.Gb):                                                               # myös kierrot: muuten avain, hengitys ja tukka lukivat ne 34 ruutua väärästä hetkestä (29.12.2026: avain irtosi kämmeneltä)
            for k in q:
                q[k] = q[k][rulla:]
        h.f0 += rulla
        h.kaikki_f0 = float(r[0])
        H.iho_hihan_alta(h)
    else:
        h.esita(e, o.ruudut, kourat)
    return h


def varovainen(h, o, paikka=(0, 0), suunta=math.pi, kumara=.16):
    e = M.Kavely(h.luut, KAVELY, ASKEL, o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), kumara=kumara, siemen=3)
    return e


def hiutaleita(o, keski, ala, n=1400, koko=.0016, putoa=.10, tuuli=(.25, .05)):
    """Jääkiteitä ilmassa: hidas ajelehtiminen, valo saa ne kimaltamaan."""
    import pinta as PP
    r = np.random.default_rng(5)
    ala = np.asarray(ala, float)
    p0 = r.uniform(-1, 1, (n, 3)) * ala
    me = bpy.data.meshes.new("kiteet")
    me.vertices.add(n)
    a = me.attributes.new("koko", "FLOAT", "POINT")
    a.data.foreach_set("value", (koko * r.lognormal(0, .55, n)).astype(np.float32))
    ob = bpy.data.objects.new("kiteet", me)
    o.s.collection.objects.link(ob)
    m = N.aine("Kide", (.85, .92, 1.0), .15)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.6, .75, 1, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25
    PP.pallot(ob, m)
    f = r.uniform(0, 6.28, (n, 3))
    def paiv(t, i):
        a = t - o.t0
        q = p0 + np.array([tuuli[0], tuuli[1], -putoa]) * a + .10 * np.sin(t * .8 + f)
        q = (q + ala) % (2 * ala) - ala + (np.asarray(keski(i)) if callable(keski) else np.asarray(keski))
        q[:, 2] = np.maximum(q[:, 2], .01)
        me.vertices.foreach_set("co", q.astype(np.float32).ravel())
        me.update()
    o.joka(paiv)


def _ei_heijastu(o):
    """Apuvalot eivät näy jään peilissä."""
    for q in o.s.objects:
        if q.type == "LIGHT":
            q.visible_glossy = False


def seuraa(o, h, siirto, kohde, teho, koko, vari, nimi="Seurantavalo"):
    """Valo, joka kulkee hahmon mukana (siirto ja kohde hahmon juuresta)."""
    k = o.sile(h.P["root"], .9) * [1, 1, 0]
    v = N.valo(o.s, tuple(k[0] + siirto), tuple(k[0] + kohde), teho, koko, vari, nimi)
    o.joka(lambda t, i: setattr(v, "location", tuple(k[i] + np.asarray(siirto))))
    return v


def _saada(m, nimi, x):
    m.node_tree.nodes[nimi].outputs[0].default_value = float(x)


def railot_lahi(t, siemen=4, koko=70.0, iskuja=(), n1=22, n2=95, w2=.11):
    hk = Q.Halkeamat(-koko, koko, -koko, koko, t - 1, t + 16, 2 * koko / 8192, siemen)
    hk.isku(0, 0, t, 13, 3.4, .040, n1, haaroja=.30, rengas=3)
    hk.isku(0, 0, t, 11, koko * 1.25, w2, n2, haaroja=.16, askel=11)
    for a, (x, y), L in iskuja:
        hk.isku(x, y, a, 7, L, .09, 80, haaroja=.16, askel=9)
    return hk


def railot_kauko(t, siemen=6, iskuja=(), lev=1.0):
    hk = Q.Halkeamat(-2200, 2200, -900, 3500, t - 1, t + 16, .55, siemen)
    hk.isku(0, 0, t + .55, 8, 1700, 2.0 * lev, 900, haaroja=.14, askel=300)
    hk.isku(0, 0, t + .55, 5, 1500, 2.8 * lev, 950, haaroja=.18, askel=320, suunta=math.pi / 2, hajonta=.55)
    for a, (x, y), L in iskuja:
        hk.isku(x, y, a, 6, L * .6, 1.9 * lev, 900, haaroja=.16, askel=280)
    return hk


# ---------- otokset ----------

def d01(o):
    """Syke hiljenee: valtava musta järvi, Koli ja ihminen, joka kävelee varovasti sitä kohti."""
    o.valotus = 0.4
    h = mies(o)
    e = varovainen(h, o, (0, 0))
    nayttele(o, h, e, .35)
    rev = maailma(o, kajo=.75, teho_rev=1.5, kuu=.6)
    J.jaa(J.m_jaa(None, None, .36))
    k = o.sile(h.P["root"], 1.5)
    seuraa(o, h, (-3.5, 4.5, 3.6), (0, 0, 1.2), 160, 1.2, (.55, .74, 1.0))
    def kam(t, i):
        a = S_(t, o.t0 - 1.0, o.t1 + 1.0)
        return np.array([2.6 - 1.7 * a, k[i, 1] - 15.0 + 8.6 * a, 4.6 - 3.3 * a]), np.array([-.9 + .5 * a, k[i, 1] + 30, 3.0 + .4 * a]), 27
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.4)
    N.himmenna(o, o.t0 + .05, o.t0 + 1.1, 0, 1)


def d02(o):
    """Syke yksin: jalat mustalla jäällä, askel jokaisella näppäyksellä. Jää kantaa: vain ohut säie valoa askeleen alta."""
    o.valotus = 0.4
    h = mies(o)
    e = varovainen(h, o, (0, 0))
    nayttele(o, h, e, .35)
    rev = maailma(o, kajo=.8)
    hk = Q.Halkeamat(-7, 7, -4, 12, o.t0 - 1, o.t1 + 2, .0022, 8)
    P = h.P
    for t in SYKE:
        if o.t0 < t < o.t1:
            i = int(round((t - o.t0) * N.FPS))
            p = min((P["foot.L"][i], P["foot.R"][i]), key=lambda q: q[2])
            hk.isku(p[0], p[1] + .06, t + .02, 5, .85, .0065, 3.2, haaroja=.35)
    m = J.m_jaa(hk, None, .34)
    _saada(m, "hehkuteho", .55)
    J.jaa(m)
    o.joka(lambda t, i: _saada(m, "aika", t))
    seuraa(o, h, (-1.9, 1.5, 1.5), (0, 0, .35), 34, .7, (.52, .72, 1.0))
    seuraa(o, h, (1.7, -1.9, 1.2), (0, 0, .35), 15, .9, (1.0, .62, .36))
    k = o.sile(h.P["root"], .9)
    def kam(t, i):
        a = S_(t, o.t0 - 1, o.t1 + 1)
        return np.array([-.95 + .35 * a, k[i, 1] - 1.75 + .25 * a, .24 + .05 * a]), np.array([.22, k[i, 1] + .9, .36 + .16 * a]), 31
    _ei_heijastu(o)
    o.kamera(kam, 3.2, lambda t, i: k[i] * [1, 1, 0] + [0, -.1, .2], keinu=.5)


def d03(o):
    """Viimeiset näppäykset: kasvot. Hän pysähtyy, ja viha nousee ennen kuin mitään tapahtuu."""
    o.valotus = 0.25
    h = mies(o, 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .55)], o.t, suunta=.42)
    P = e.P()
    n1 = S_(o.t, o.t0 + 1.2, o.t1 - 1.2)
    e.katso(np.stack([P["head"][:, 0] * 0 + .5, .55 + .95 * n1, P["head"][:, 2] + 2.2], 1), .8)
    e.katse(np.stack([0 * n1 + .9, .35 + 1.25 * n1, P["head"][:, 2] + 3.0], 1), 1.0)
    nayttele(o, h, e, .5)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .55 * (1 - S_(t, o.t0 + 1.8, o.t1 - 1.4)), "vakava": .6, "viha": 1.05 * S_(t, o.t0 + 2.0, o.t1 - .4), "kiinni": math.exp(-((t - o.t0 - 1.5) / .06) ** 2)}, raapays=False)      # yksi räpäys, sitten tuijotus
    rev = maailma(o, kajo=.9)
    J.jaa(J.m_jaa())
    p = h.P["head"].mean(0)
    N.valo(o.s, tuple(p + [1.5, -.9, .55]), tuple(p), 26, 1.1, (1.0, .68, .45))
    N.valo(o.s, tuple(p + [-1.3, .7, .75]), tuple(p), 26, 1.3, (.42, .62, 1.0))
    N.valo(o.s, tuple(p + [-1.0, -1.9, .1]), tuple(p), 5, 1.6, (.50, .68, 1.0))
    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1)
        return p + np.array([.62 - .20 * a, -1.62 + .62 * a, .02 + .02 * a]), p + np.array([.03, 0, .045 + .02 * a]), 58
    o.kamera(kam, 2.0, lambda t, i: h.P["head"][i] + np.array([.03, -.09, .06]), keinu=.6)


def _polkaisu(o, t, x=0.0, y=0.0, suunta=.30, ennen=.55, hidas=.28):
    """Raskas polkaisu oikeasta marssiaskeleesta: kanta osuu jäähän hetkellä t, sen jälkeen aika hidastuu."""
    h = mies(o)
    a = [q for q in M.askeleet("91_19") if q[0] > 4][3]
    e = M.Esitys(h.luut, "91_19", [(t - ennen, a[0] - ennen * .9), (t, a[0] + .02), (t + .30, a[0] + .055), (t + 6.0, a[0] + .085)], o.t, suunta=suunta)
    ax = np.tile(M.Ry(np.array(suunta)) @ np.array([1.0, 0, 0]), (e.n, 1))
    n1 = S_(o.t, t - .25, t + .06)
    e.kaanna({"spine03": .3, "spine02": .6, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .7, "neck02": .4, "neck03": .2, "head": .1}, M.kierto_akselista(ax, .40 * n1))
    P = e.P()
    R = M.Ry(np.array(suunta))
    # jalka nousee korkealle ennen iskua ja putoaa kiihtyen niin, että kanta osuu jäähän täsmälleen iskulla
    j = a[1]
    nos = S_(o.t, t - .55, t - .20) * np.where(o.t < t - .20, 1.0, np.clip(1 - ((o.t - (t - .20)) / .20) ** 2, 0, 1))
    koh = P[f"foot.{j}"] + nos[:, None] * (np.array([0, .34, 0]) + R @ np.array([0, 0, .16]))
    e._kaksi(f"upperleg01.{j}", f"lowerleg01.{j}", f"foot.{j}", [f"upperleg01.{j}", f"upperleg02.{j}"], [f"lowerleg01.{j}", f"lowerleg02.{j}"], [], koh, np.ones(e.n), np.tile(R @ np.array([0, 0, 1.0]), (e.n, 1)))
    P = e.P()
    for q, sg in (("L", 1), ("R", -1)):
        e.kasi(q, P[f"upperarm01.{q}"] + R @ np.array([sg * .30, -.40, -.10]), S_(o.t, t - .30, t + .05), kyynar=R @ np.array([sg * .8, .1, -.6]))
    P = e.P()
    i = int(np.clip(round((t - o.t0) * N.FPS), 0, e.n - 1))
    p = min((P["foot.L"][i], P["foot.R"][i]), key=lambda q: q[1])
    e.L += np.array([x - p[0], 0, -y - p[2]])
    return h, e


def d04(o):
    """Kooda iskee: hän polkaisee, ja jää repeää hänen altaan joka suuntaan."""
    t = T("kooda") + .03
    h, e = _polkaisu(o, t)
    nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1 - S_(q, t - .25, t) + S_(q, t + 1.4, t + 2.4), "huuto": S_(q, t - .20, t + .06) * (1 - S_(q, t + 1.6, t + 2.6))}, raapays=False)
    rev = maailma(o, kajo=.75, teho_rev=1.5)
    o.joka(lambda q, i: rev.saada(viha=S_(q, t - .03, t + .20), teho=.45 + 1.05 * S_(q, t - .03, t + .15)))      # taivas syttyy iskusta
    hk = railot_lahi(t, iskuja=[(T("kooda_kohotahti"), (0, 0), 60)], n1=8.5, n2=36)
    m = J.m_jaa(hk, railot_kauko(t, lev=.6), .30)
    _saada(m, "hehkuteho", 4.0)
    J.jaa(m)
    o.joka(lambda q, i: _saada(m, "aika", q))
    loh = Q.Lohkareet("jaansirut", J.m_syrja(), 4)
    loh.isku(t, (0, 0, .02), (0, 0, 1), 520, 3.6, .018, .95, ala=.30)
    loh.isku(t, (0, 0, .02), (0, 0, 1), 900, 5.2, .006, .95, ala=.35)
    loh.valmis()
    o.joka(lambda q, i: loh.paivita(t + (q - t) * .62))
    v = N.valo(o.s, (0, 0, .25), (0, 0, 2), 0, 1.4, (1.0, .34, .10), "Railovalo")
    v.visible_camera = False
    o.joka(lambda q, i: setattr(v.data, "energy", 46 * math.exp(-max(q - t, 0) * 1.1) * (q >= t - .02)))
    N.valo(o.s, (-4, -5, 4.0), (0, 0, 1.0), 230, 2.0, (.50, .68, 1.0), "Taivasvalo")
    N.valo(o.s, (1.2, -3.2, 1.2), (0, 0, 1.4), 70, 1.0, (1.0, .50, .22), "Kasvovalo")
    f = lambda q: .045 * math.exp(-max(q - t, 0) * 5) * math.sin((q - t) * 46) * (q >= t)
    def kam(q, i):
        a = S_(q, t - .2, o.t1 + .4)
        return np.array([-1.5 + .3 * a, -3.7 - 3.6 * a, .55 + 3.5 * a + f(q)]), np.array([.0, .5 + 2.0 * a, 1.05 - .55 * a + f(q) * .4]), 26
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.5)


def d05(o):
    """Oktaavin huippu: ylhäältä, railot juoksevat järven yli Kolille ja taivas syttyy."""
    t = T("kooda") + .03
    h, e = _polkaisu(o, t)
    nayttele(o, h, e, .95, kangas=False)
    rev = maailma(o, kajo=.85, teho_rev=2.0)
    rev.saada(viha=1.0)
    t2 = T("kooda_oktaavi")
    m = J.m_jaa(railot_lahi(t, iskuja=[(t2, (0, 0), 70)], n1=8.5, n2=36, w2=.42), railot_kauko(t, lev=.55, iskuja=[(t2, (260, 700), 1500), (t2 + .1, (-420, 1100), 1700), (T("kooda_patarumpu"), (300, 1500), 1500)]), .34, raja=30.0)
    _saada(m, "hehkuteho", 5.0)
    J.jaa(m)
    o.joka(lambda q, i: _saada(m, "aika", q))
    def kam(q, i):
        a = S_(q, o.t0 - .3, o.t1 + .6)
        return np.array([-14 + 10 * a, -46 - 190 * a, 27 + 133 * a]), np.array([4, 125 + 520 * a, 0]), 21
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.2)


def _lautoilla(o, iskut, hehkut=(), pohja=0.0, lumi=.34, suojaraja=250, kauko=True):
    """Järvi lauttoina. iskut: (aika, paikka, voima); hehkut: (aika, voima) = raivon hehku jään alla syttyy iskusta ja hiipuu."""
    m = J.m_jaa(None, None, lumi, "Lauttajaa", lautta=True)
    la = J.Lautat(m, J.m_syrja(True), suojaraja)
    for t, p, v in iskut:
        la.isku(t, p, v)
    o.joka(la.paivita)
    J.vesi(o)
    ve = bpy.data.materials["Vesi"]
    o.joka(lambda q, i: _saada(ve, "hehku", .50 * pohja + .50 * sum(v * S_(q, t - .05, t + .07) * math.exp(-max(q - t - .07, 0) * 1.3) for t, v in hehkut)))
    J.jaa(J.m_jaa(None, railot_kauko(T("kooda") - 6) if kauko else None, .36, "Jaakauko"), .02, suojaraja + 6)
    mm = bpy.data.materials["Jaakauko"]
    _saada(mm, "aika", 700)
    if kauko:
        _saada(mm, "hehkuteho", 3.0)
    return la


def d06(o):
    """Neljä askelta alas: joka iskulla lautat nousevat ja kallistuvat hänen ympärillään, ja niiden välistä hehkuu."""
    h = mies(o)
    e = M.Esitys(h.luut, "77_02", [(o.t0, .6), (o.t1, .6 + (o.t1 - o.t0) * .55)], o.t, suunta=.25)
    ax = np.tile([1.0, 0, 0], (e.n, 1))
    b = ISKUT[4:]
    jy = sum(S_(o.t, t - .16, t + .07) * np.exp(-np.clip(o.t - t - .07, 0, None) * 2.6) for t in b)      # vartalo joustaa iskuun, ei hyppää
    e.kaanna({"spine03": .3, "spine02": .6, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .6, "neck03": .4, "head": .3}, M.kierto_akselista(ax, .08 + .16 * jy))
    e.L[:, 1] += .06
    nayttele(o, h, e, .95)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0})
    rev = maailma(o, kajo=.85, teho_rev=1.8)
    rev.saada(viha=1.0)
    _lautoilla(o, [(o.t0 - 3.0, (0, 0), .5)] + [(t, (0, 0), v) for t, v in zip(b, (1.0, 1.1, 1.2, 1.35))], [(t, v) for t, v in zip(b, (7, 8, 9, 11))], 2.2)
    N.valo(o.s, (-3.5, -5, 3.4), (0, 0, 1.0), 230, 1.6, (.52, .70, 1.0), "Taivasvalo")
    f = lambda q: sum(.030 * math.exp(-(q - t) * 6) * math.sin((q - t) * 44) for t in b if q >= t)
    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + .5)
        return np.array([4.3 - 2.6 * a, -6.6 - 1.2 * a, 2.5 + .7 * a + f(q)]), np.array([-.5 + .3 * a, 2, 1.05 + f(q) * .4]), 24
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.5)


def d07(o):
    """Huokaukset H:n päällä: kasvot vihan keskellä; takana järvi hajoaa."""
    h = mies(o, 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 3.6), (o.t1, 3.6 + (o.t1 - o.t0) * .42)], o.t, suunta=-.30)
    e.L[:, 1] += .06
    P = e.P()
    n1 = S_(o.t, o.t0 + 1.6, o.t0 + 3.6)
    e.katso(np.stack([-.8 + 1.1 * n1, 1.35 - .55 * n1, P["head"][:, 2] + 2.5], 1), .75)
    e.katse(np.stack([-.9 + 1.3 * n1, 1.45 - .95 * n1, P["head"][:, 2] + 2.8], 1), 1.0)
    nayttele(o, h, e, .8)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": 1.0 - .55 * S_(q, o.t0 + 2.2, o.t1 - .4), "pelko": .5 * S_(q, o.t0 + 2.4, o.t1 - .3), "suru": .45 * S_(q, o.t0 + 2.8, o.t1)})
    rev = maailma(o, kajo=.95, teho_rev=1.6)
    rev.saada(viha=1.0)
    b = [T("kooda_huokaukset") + k * (T("kooda_huokaukset", True) - T("kooda_huokaukset")) / 5 for k in range(5)]
    _lautoilla(o, [(o.t0 - 4, (0, 0), 1.0)] + [(t, (0, 14), 1.0) for t in b], [(t, 7) for t in b], 2.5)
    p = h.P["head"].mean(0)
    N.valo(o.s, tuple(p + [-1.6, .9, .3]), tuple(p), 85, .7, (1.0, .40, .13))
    N.valo(o.s, tuple(p + [1.4, -1.0, .7]), tuple(p), 30, .9, (.50, .70, 1.0))
    N.valo(o.s, tuple(p + [-.8, -1.8, -.1]), tuple(p), 7, 1.6, (1.0, .62, .40))
    hiutaleita(o, tuple(p), (1.6, 1.6, 1.0), 900, .0013, .35, (.9, .2))
    f = lambda q: sum(.008 * math.exp(-(q - t) * 5) * math.sin((q - t) * 40) for t in b if q >= t)
    k = o.sile(h.P["head"], 1.1)
    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + .5)
        return k[i] + np.array([-.40 + .52 * a, -1.38 + .34 * a, -.08 + .07 * a + f(q)]), k[i] + np.array([.0, 0, .045 + f(q) * .5]), 52
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][i] + np.array([0, -.09, .06]), keinu=1.2)


def d07b(o):
    """Huokaukset jatkuvat: matalalta lauttojen yli, aalto toisensa jälkeen kohti häntä; hän seisoo keskellä eikä pääse pois."""
    h = mies(o)
    e = M.Esitys(h.luut, "77_02", [(o.t0, .4), (o.t1, .4 + (o.t1 - o.t0) * .5)], o.t, suunta=.9)
    e.L[:, 1] += .06
    nayttele(o, h, e, .8)
    rev = maailma(o, kajo=.95, teho_rev=1.8)
    rev.saada(viha=1.0)
    b = _huokaukset()
    _lautoilla(o, [(b[0] - 4, (0, 0), 1.0)] + [(t, (0, 0), 1.15) for t in b], [(t, 9) for t in b], 2.5)
    N.valo(o.s, (4.5, -4, 3.6), (0, 0, 1.0), 260, 1.4, (.52, .70, 1.0), "Taivasvalo")
    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + .5)
        return np.array([-7.5 + 2.6 * a, -7.0 - 1.6 * a, 2.0 + .9 * a]), np.array([1.4 - 1.0 * a, 3.0, 1.7]), 26
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.6)


def _huokaukset():
    a, c = T("kooda_huokaukset"), T("kooda_huokaukset", True)
    return [a + k * (c - a) / 5 for k in range(5)]


def _julistus(o, hehku=1.0):
    h = mies(o)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .5)], o.t, suunta=.25)
    e.L[:, 1] += .06
    nayttele(o, h, e, .7)
    rev = maailma(o, kajo=1.0, teho_rev=2.0)
    rev.saada(viha=1.0)
    _lautoilla(o, [(JULISTUS2[0] - 5, (0, 0), 1.0)] + [(t, (0, 0), 1.0 + .06 * k) for k, t in enumerate(JULISTUS2)], [(t, (12 + k) * hehku) for k, t in enumerate(JULISTUS2)], 4.0 * hehku)
    return h


def d08(o):
    """Toinen julistus: kaarto hänen ympärillään, joka iskusta hehkuva aalto järven poikki."""
    _julistus(o)
    N.valo(o.s, (-6, -9, 7), (0, 0, 1), 900, 2.0, (.55, .74, 1.0), "Taivasvalo")
    def kam(q, i):
        a = S_(q, o.t0 - .5, o.t1 + .5)
        k = -.80 + .75 * a
        d = 10.5 + 9.5 * a
        return np.array([d * math.sin(k), -d * math.cos(k), 4.2 + 6.5 * a]), np.array([0, 5 + 10 * a, 1.8]), 24
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.3)


def d08b(o):
    """Matala basso: suoraan ylhäältä. Hän on pieni musta piste pitkän varjonsa päässä, ja koko järvi hehkuu säteinä hänestä."""
    _julistus(o, .26)
    v = N.valo(o.s, (-9, 5.5, 3.6), (0, 0, .8), 1500, .35, (.60, .78, 1.0), "Taivasvalo")
    def kam(q, i):
        a = S_(q, o.t0 - .8, o.t1 + .5)
        k = .35 - .45 * a
        z = 9 + 25 * a
        return np.array([.62 * z * math.sin(k), -.62 * z * math.cos(k), z]), np.array([0, 0, 0]), 26
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.2)


def d09(o):
    """F-duuri: vihreä taivas. Viha on poissa; hän katsoo käsiään ja sitten sitä, mitä teki."""
    h = mies(o, 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, .8), (o.t1, .8 + (o.t1 - o.t0) * .45)], o.t, suunta=.30)
    e.L[:, 1] += .06
    P = e.P()
    n1 = S_(o.t, o.t0 + .4, o.t0 + 2.2) * (1 - S_(o.t, o.t0 + 5.2, o.t0 + 7.0))
    Ry = M.Ry(np.array(.30))
    for p, sg in (("L", 1), ("R", -1)):
        koh = P["spine01"] + Ry @ np.array([sg * .13, -.22, .34])
        e.kasi(p, koh, n1, kyynar=Ry @ np.array([sg * .55, -.8, -.2]), kammen=(Ry @ np.array([-sg * .30, .35, .85]), Ry @ np.array([0, .85, -.45])))
    P = e.P()
    kes = (P["wrist.L"] + P["wrist.R"]) / 2 + Ry @ np.array([0, .02, .06])
    n2 = S_(o.t, o.t0 + 5.0, o.t0 + 7.2)[:, None]
    yl = np.array([1.6, 2.6, 4.0])[None]
    ka = kes * (1 - n2) + yl * n2
    e.katso(ka, .40)
    e.katse(ka, 1.0)
    nayttele(o, h, e, lambda t: .85 - .70 * S_(t, o.t0 + .5, o.t0 + 2.4))
    h.ilmeile(o.ruudut, o.t, lambda q: {"hapea": S_(q, o.t0, o.t0 + 1.8) * (1 - .6 * S_(q, o.t0 + 5.5, o.t0 + 7.5)), "suru": .7 * S_(q, o.t0 + 1.5, o.t0 + 4), "hellyys": .4 * S_(q, o.t0 + 6, o.t0 + 8)})
    rev = maailma(o, kajo=.12, teho_rev=2.2)
    rev.saada(vihrea=1.0)
    w = o.s.world
    w.node_tree.nodes["vihrea"].outputs[0].default_value = .055
    _lautoilla(o, [(o.t0 - 7, (0, 0), 1.3)], [(o.t0 - 1.2, 9)], 0, kauko=False)
    p = h.P["spine01"].mean(0)
    b = list(np.linspace(T("F_huokaukset"), T("F_huokaukset", True) - 1.0, 7))                                    # huokaus seitsemän kertaa (opas)
    v = N.valo(o.s, tuple(p + [-1.4, 1.5, 1.6]), tuple(p), 90, 1.0, (.22, 1.0, .46))
    N.valo(o.s, tuple(p + [.5, -1.6, -.75]), tuple(p + [0, 0, .28]), 9, .8, (1.0, .84, .66))        # heijastus jäästä kasvoihin
    v2 = N.valo(o.s, tuple(p + [1.8, -1.6, 1.7]), tuple(p + [0, 0, .1]), 60, 1.4, (.80, .98, .86))
    o.joka(lambda q, i: setattr(v2.data, "energy", 62 + 34 * sum(math.exp(-((q - t - .25) / .30) ** 2) for t in b)))
    k = o.sile(h.P["head"], 1.2)
    def kam(q, i):
        a = S_(q, o.t0 + 3.6, o.t1 + .4)
        c = p * (1 - a) + (k[i] + np.array([0, 0, .02])) * a
        return c + np.array([.80 - .48 * a, -2.20 + 1.05 * a, .02 - .05 * a]), c + np.array([0, 0, .03]), 44
    o.kamera(kam, 2.4, lambda t, i: h.P["head"][i] + np.array([0, -.08, .04]), keinu=.8)


def d10(o):
    """Loppuisku ja hiljaisuus: hän yksin lautallaan keskellä mustaa järveä."""
    o.valotus = 0.55
    h = mies(o)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 5.2), (o.t1, 5.2 + (o.t1 - o.t0) * .36)], o.t, suunta=math.pi - .2)
    e.L[:, 1] += .06
    n1 = S_(o.t, o.t0 + .6, o.t0 + 3.0)
    e.kaanna({"spine02": .3, "spine01": .6, "clavicle.L": .6, "clavicle.R": .6, "shoulder01.L": .6, "shoulder01.R": .6, "neck01": .8, "neck02": 1.1, "neck03": 1.3, "head": 1.5}, M.kierto_akselista(np.tile([-1.0, 0, 0], (e.n, 1)), .26 * n1))
    nayttele(o, h, e, .15)
    rev = maailma(o, kajo=.35, teho_rev=1.0, kuu=.6, tahdet=TAHDET)
    la = _lautoilla(o, [(o.t0 - 9, (0, 0), 1.2), (o.t0 + .02, (0, 0), 1.6)], (), 0, kauko=False)
    o.joka(lambda q, i: rev.saada(vihrea=1 - S_(q, o.t0, o.t0 + .5), teho=2.4 * math.exp(-(q - o.t0) * 1.1) + .30))
    N.valo(o.s, (3.0, 6.0, 2.2), (0, 0, 1.0), 110, .8, (1.0, .56, .28))
    f = lambda q: .05 * math.exp(-(q - o.t0) * 5) * math.sin((q - o.t0) * 42)
    def kam(q, i):
        a = S_(q, o.t0 - .2, o.t1 + 1.5)
        return np.array([1.6 + 1.0 * a, -10.5 - 7 * a, 1.9 + 1.7 * a + f(q)]), np.array([-.9, 14, 2.5 + .7 * a + f(q) * .3]), 28
    _ei_heijastu(o)
    o.kamera(kam, None, keinu=.3)
    N.himmenna(o, o.t1 - 1.6, o.t1 - .1, 1, 0)


LISTA = [("d01", T("syke_viimeinen_aani"), d01), ("d02", T("syke_yksin"), d02), ("d03", T("syke", True) - 5.85, d03), ("d04", T("kooda") - .60, d04), ("d05", T("kooda_oktaavi"), d05), ("d06", T("kooda_lasku") - .05, d06),
         ("d07", T("kooda_h_pohja"), d07), ("d07b", _huokaukset()[2] - .04, d07b), ("d08", T("kooda_2") - .08, d08), ("d08b", T("kooda_basso_laskee"), d08b), ("d09", T("F_duuri"), d09), ("d10", T("loppuisku"), d10)]
LOPPU = T("sointu_1")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
