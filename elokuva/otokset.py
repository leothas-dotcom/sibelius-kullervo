"""Otosluettelo, 1–27 (0:00–3:00). Jokainen funktio rakentaa yhden otoksen; ajat tulevat ankkureista."""
import math

import bpy
import numpy as np

import hahmo as H
import liike as M
import nayttamo as N
import paikat as Q
from otos import Hahtuva, T, Voikukat, mh, puolinuotit, tahti

SINI = (.16, .22, .42)                    # sinisen hetken usva
KAVELY = "104_02"                         # tarkka kävely; puolinuotin tahtiin hidastettuna raskas
S = M.pehmea


def kavele(h, o, alku_s, paikka, suunta, ennen=1, liike=KAVELY, nopeus=None):
    """Kävely, jonka kannat osuvat puolinuoteille. paikka ja suunta Blenderissä: suunta 0 = -y, pi/2 = +x. alku_s vaihtaa vain aloitusjalan."""
    isk = puolinuotit(o.t0 - 2.5, o.t1 + 2)
    if o.t0 < 3:                                   # ennen ensimmäistä tahtia: sama askel jatkuu taaksepäin
        v = isk[1] - isk[0]
        isk = [isk[0] - v * k for k in (4, 3, 2, 1)] + isk
    return M.Kavely(h.luut, liike, isk, o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), siemen=int(o.t0) + 1, vasen_ensin=bool(int(alku_s) % 2))


def askelpaikat(h, e, o):
    """[(t, x, y)]: missä kanta osuu maahan (puolinuoteilla)."""
    P = e.P()
    out = []
    for t in puolinuotit(o.t0 + .02, o.t1):
        i = int(np.clip(round((t - o.t0) * N.FPS), 0, e.n - 1))
        p = min((P["foot.L"][i], P["foot.R"][i]), key=lambda q: q[1])
        f = P["toe2-1.L"][i] if P["foot.L"][i][1] <= P["foot.R"][i][1] else P["toe2-1.R"][i]
        out.append((t, (p[0] + f[0]) / 2, -(p[2] + f[2]) / 2))
    return out


def seuraa(h, nimi="spine03"):
    return h.P[nimi]


# ---------- paikat ----------

def tunneli(o, halk=None, lamput=True):
    usva = ((.050, .062, .085), .018)
    m_s = Q.m_pinta("TunneliSeina", "concrete_wall_008", 3.0, (.86, .92, 1.0), .85, marka=.35, halk=halk, taso_uv="yz", usva=usva, likaa=.6)
    m_k = Q.m_pinta("TunneliKatto", "concrete_wall_006", 3.0, (.8, .85, .9), .55, usva=usva)
    m_l = Q.m_pinta("TunneliLattia", "asphalt_04", 2.6, (.9, .95, 1.05), .55, marka=.8, latakot=.62, usva=usva)
    y0, y1 = -34, 34
    Q.verkko("seinaO", [(2.1, y0, 0), (2.1, y1, 0), (2.1, y1, 2.75), (2.1, y0, 2.75)], [(0, 1, 2, 3)], m_s)
    Q.verkko("seinaV", [(-2.1, y0, 0), (-2.1, y1, 0), (-2.1, y1, 2.75), (-2.1, y0, 2.75)], [(3, 2, 1, 0)], m_s)
    Q.taso("lattia", -2.1, 2.1, y0, y1, 0, m_l)
    Q.verkko("katto", [(-2.1, y0, 2.75), (2.1, y0, 2.75), (2.1, y1, 2.75), (-2.1, y1, 2.75)], [(3, 2, 1, 0)], m_k)
    met = Q.m_yks("Kaide", (.10, .11, .12), .4, .8, usva)
    Q.laatikot("viisteet", [(sx * 2.0, (y0 + y1) / 2, .11) for sx in (-1, 1)], [(.2, y1 - y0, .22)] * 2, m_k)
    Q.laatikot("johtokourut", [(sx * 2.03, (y0 + y1) / 2, 2.52) for sx in (-1, 1)], [(.10, y1 - y0, .07)] * 2, met)
    # päät: sininen hetki
    e = Q.m_valo("Paa", (.11, .19, .50), .75)
    for y in (y0, y1):
        Q.verkko(f"paa{y}", [(-2.1, y, 0), (2.1, y, 0), (2.1, y, 2.75), (-2.1, y, 2.75)], [(0, 1, 2, 3)], e)
    ll = []
    for i, y in enumerate(np.arange(-31.5, 32, 4.5)):
        l = Q.Lamppu(f"putki{i}", (0, y, 2.66), (.16, 1.25, .05), (1.0, .86, .62), 62, 11)
        Q.laatikot(f"kuori{i}", [(0, y, 2.715)], [(.26, 1.4, .07)], met)
        ll.append(l)
    N.valo(o.s, (0, y0 + .5, 1.4), (0, 0, 1.2), 160, 3.0, (.35, .5, 1.0))
    Q.taivas(teho=.4)
    return ll


def piha(o, halk=None, latakot=.24, valoja=.42, aamu=0.0, taloja=4, etela=False, asf="asphalt_02", usva_t=.0085):
    """Betonitalojen piha. Talot pohjoisessa (y = 38), lännessä ja idässä; keskellä asfalttiaukio."""
    uv = tuple(np.array([.050, .066, .125]) * (1 - aamu) + np.array([.30, .20, .13]) * aamu)
    usva = (uv, usva_t)
    Q.taivas(ala=(.012, .020, .055), horis=(.075, .095, .19), hehku=((.62, .22, .085), (-.55, 1), .30), pilvet=.7)
    m_a = Q.m_pinta("Asfaltti", asf, 3.2, (.82, .90, 1.06), .62, marka=.75, latakot=latakot, halk=halk, taso_uv="xy", usva=usva)
    Q.taso("maa", -90, 90, -60, 90, 0, m_a)
    bet = Q.m_pinta("Elementti", "precast_concrete_wall", 6.0, (.92, .95, 1.02), .62, marka=.15, usva=usva, likaa=.65)
    kar = Q.m_yks("Karmi", (.055, .058, .062), .45, usva=usva)
    kai = Q.m_yks("Parveke", (.10, .13, .17), .5, usva=usva)
    ik = Q.m_ikkunat(2.4, usva)
    tal = [Q.Talo("taloP", -6, 40, 0, 64, 8, bet, kar, ik, 1, valoja, m_kaide=kai)]
    if taloja > 1:
        tal.append(Q.Talo("taloL", -46, 6, math.pi / 2, 56, 7, bet, kar, ik, 2, valoja * .9, m_kaide=kai))
    if taloja > 2:
        tal.append(Q.Talo("taloI", 44, 10, -math.pi / 2, 58, 9, bet, kar, ik, 3, valoja, m_kaide=kai))
    if taloja > 3:
        tal.append(Q.Talo("taloKP", 62, 66, -.4, 58, 11, bet, kar, ik, 4, valoja * .8, m_kaide=kai))
        tal.append(Q.Talo("taloKL", -72, 74, .3, 58, 10, bet, kar, ik, 5, valoja * .8, m_kaide=kai))
    if etela:
        tal.append(Q.Talo("taloE", 4, -40, math.pi, 64, 8, bet, kar, ik, 7, valoja, m_kaide=kai))
    reu = Q.m_pinta("Reunakivi", "brushed_concrete", 2.0, kirkkaus=.55, usva=usva)
    Q.laatikot("reunat", [(-6, 31, .07), (-34, 6, .07), (32, 10, .07)], [(70, .16, .14), (.16, 50, .14), (.16, 50, .14)], reu)
    return tal, usva


def katuvalo(nimi, x, y, usva, kohti=0.0, teho=420, vari=(1.0, .72, .40), k=5.6):
    m = Q.m_yks(nimi + "_pylvas", (.07, .075, .08), .4, .7, usva)
    Q.putki(nimi + "_p", [(x, y, 0), (x, y, k - .2), (x + .15 * math.cos(kohti), y + .15 * math.sin(kohti), k), (x + 1.1 * math.cos(kohti), y + 1.1 * math.sin(kohti), k + .06)], .055, m)
    l = Q.Lamppu(nimi, (x + 1.35 * math.cos(kohti), y + 1.35 * math.sin(kohti), k + .03), (.60, .26, .07), vari, teho, 26, kulma=kohti, tyyppi="SPOT", keila=2.35)
    return l


def keinu_paikka(o, usva, x=0.0, y=0.0, k=2.25):
    """Keinuteline; palauttaa keinun kääntäjän fn(kulma) ja lavan keskikohdan levossa."""
    pu = Q.m_yks("Teline", (.30, .045, .030), .45, .3, usva)
    ke = Q.m_yks("Ketju", (.16, .165, .175), .35, .9, usva)
    ku = Q.m_yks("Istuin", (.020, .021, .023), .6, 0, usva)
    for sx in (-1.55, 1.55):
        for sy in (-1, 1):
            Q.putki(f"jalka{sx}{sy}", [(x + sx, y, k), (x + sx * 1.10, y + sy * .95, 0)], .045, pu)
    Q.putki("orsi", [(x - 1.75, y, k), (x + 1.75, y, k)], .050, pu)
    L = k - .50                                                 # ketjun pituus: istuin 50 cm maasta
    emp = bpy.data.objects.new("Keinu", None)
    o.s.collection.objects.link(emp)
    emp.location = (x, y, k)
    osat = []
    for sx in (-.235, .235):
        n = int(L / .040)
        ks, kk = [], []
        for i in range(n):
            ks.append((sx, 0, -(i + .5) * L / n))
            kk.append((.006, .020, L / n * 1.15) if i % 2 else (.020, .006, L / n * 1.15))
        osat.append(Q.laatikot(f"ketju{sx}", ks, kk, ke))
    osat.append(Q.laatikot("istuin", [(0, 0, -L)], [(.52, .17, .028)], ku, viiste=.008))
    for q in osat:
        q.parent = emp
    def aseta(a):
        emp.rotation_euler = (a, 0, 0)
    return aseta, emp, L


def istu_keinuun(h, o, kulma_t, x, y, k, L, suunta=0.0, kiinni=True):
    """Hän keinussa, joka on hänelle liian pieni: istuma-asento, kädet ketjuissa, sääret heilahtavat vauhdin mukana. kulma_t: (n,) keinun kulma (rad), + = eteen (-y)."""
    e = M.Esitys(h.luut, "13_04", [(o.t0, 3.0), (o.t1, 3.0 + (o.t1 - o.t0) * .55)], o.t, lukitse=False, kierto_alku=None)
    n = e.n
    # istuma: reidet vaakaan, sääret riippuvat, selkä melkein suora
    I = np.eye(3)
    ax = np.array([1.0, 0, 0])
    R = lambda a: M.kierto_akselista(np.tile(ax, (n, 1)), np.broadcast_to(np.asarray(a, float), (n,)))
    v = np.gradient(kulma_t) * N.FPS
    hid = M.gauss(v, .12 * N.FPS)
    for l in list(e.G):
        if l.startswith(("upperleg", "lowerleg", "foot", "toe", "pelvis", "root", "spine05")):
            e.G[l] = np.tile(I, (n, 1, 1))
    for p in "LR":
        for q in ("01", "02"):
            e.G[f"upperleg{q}.{p}"] = R(-1.40 - .05 * hid)
            e.G[f"lowerleg{q}.{p}"] = R(.42 - .30 * M.gauss(hid, .1 * N.FPS) + (.10 if p == "L" else -.05))
        e.G[f"foot.{p}"] = R(.52 - .20 * hid)
    P0 = {l: g for l, g in e.G.items()}
    ylos = R(.20 + .06 * hid)
    for l in ("spine04", "spine03", "spine02", "spine01"):
        e.G[l] = ylos
    for l in ("neck01", "neck02", "neck03", "head"):
        e.G[l] = R(.38 + .03 * np.sin(o.t * .7))
    for p, sg in (("L", 1), ("R", -1)):
        for l in ("clavicle", "shoulder01"):
            e.G[f"{l}.{p}"] = ylos
    # paikallisesti: istuin origossa (y ylös, z eteen), ripustus L ylempänä
    ko = h.v[:, 1].max() / 1.747
    lantio = h.luut["root"]["paa"]
    e.L[:] = np.array([0, .10 * ko + .02 - h.pohja, .02])
    kad = .50 * ko
    for p, sg in (("L", 1), ("R", -1)):
        if kiinni:
            e.kasi(p, np.array([sg * .222, kad, .055]), 1.0, kyynar=np.array([sg * .75, -.75, -.35]), kammen=((0, .35, .93), (-sg, 0, 0)))
    # koko nippu keinun mukana
    A = R(-kulma_t)
    for l in e.G:
        e.G[l] = A @ e.G[l]
    piv = np.array([0, L, 0])
    e.L = np.einsum("nij,nj->ni", A, e.L - piv) + piv
    e.L += np.array([x, k - L, -y])
    if suunta:
        S_ = M.Ry(np.array(suunta))
        for l in e.G:
            e.G[l] = S_ @ e.G[l]
    # pää tasaantuu
    for l, w in (("neck02", .3), ("head", .55)):
        T_ = np.tile(M.Ry(np.array(suunta)) @ np.eye(3), (n, 1, 1)) @ R(.32)
        Mx = e.G[l] * (1 - w) + T_ * w
        U, _, Vt = np.linalg.svd(Mx)
        e.G[l] = U @ Vt
    return e


def halli(o, halk=None, pilari=(0.0, 0.0), lamppuja=True, hajalla=()):
    """Parkkihalli: pilarit ruudukossa, matala katto palkkeineen, loisteputkia, peitetty auto."""
    usva = ((.030, .036, .040), .012)
    m_p = Q.m_pinta("Pilari", "brushed_concrete", 1.6, (.95, 1.0, 1.0), .75, halk=halk, taso_uv="xz", usva=usva, likaa=.5, bump=.8)
    m_b = Q.m_pinta("HalliBetoni", "concrete_wall_006", 3.2, (.9, .96, .98), .60, usva=usva, likaa=.6)
    def viivat(s, P, v):
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        m = s.m("PINGPONG", s.m("ADD", k.outputs[0], 1.25), 1.25)
        r = s.m("MULTIPLY", s.m("LESS_THAN", m, .055), s.m("LESS_THAN", s.m("ABSOLUTE", s.m("SUBTRACT", s.m("PINGPONG", s.m("ADD", k.outputs[1], 100), 8.0), 5.6)), 2.4))
        ku = s.ala(s.kohina(P, 9, 6, .7), .38, .62)
        return s.vari(s.m("MULTIPLY", s.m("MULTIPLY", r, ku), .8), v, (.62, .60, .52))
    m_l = Q.m_pinta("HalliLattia", "hangar_concrete_floor", 4.0, (.90, .96, .98), .55, marka=.35, latakot=.30, usva=usva, maalaus=viivat)
    Q.taso("lattia", -40, 40, -40, 40, 0, m_l)
    Q.verkko("katto", [(-40, -40, 2.75), (40, -40, 2.75), (40, 40, 2.75), (-40, 40, 2.75)], [(3, 2, 1, 0)], m_b)
    px = [(pilari[0] + 5 * i, pilari[1] + 8 * j) for i in range(-6, 7) for j in range(-4, 5)]
    muut = [p for p in px if p != tuple(pilari)]
    Q.laatikot("pilarit", [(x, y, 1.375) for x, y in muut], [(.46, .46, 2.75)], Q.m_pinta("Pilari2", "brushed_concrete", 1.6, (.95, 1.0, 1.0), .72, usva=usva, likaa=.5), viiste=.02)
    paap = Q.laatikot("paapilari", [(pilari[0], pilari[1], 1.375)], [(.46, .46, 2.75)], m_p, viiste=.02)
    Q.laatikot("palkit", [(0, pilari[1] + 8 * j, 2.58) for j in range(-4, 5)], [(80, .42, .36)], m_b)
    Q.laatikot("takaseina", [(0, 36, 1.4), (-36, 0, 1.4), (36, 0, 1.4)], [(80, .3, 2.8), (.3, 80, 2.8), (.3, 80, 2.8)], m_b)
    met = Q.m_yks("Putki", (.16, .17, .17), .4, .7, usva)
    for y in (pilari[1] - 2.2, pilari[1] + 2.6):
        Q.putki(f"putkikatto{y}", [(-38, y, 2.52), (38, y, 2.52)], .055, met)
    ll = []
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, y = pilari[0] + 2.5 + 5 * i, pilari[1] + 4 + 8 * j
            l = Q.Lamppu(f"put{i}_{j}", (x, y, 2.44), (1.45, .09, .06), (.78, 1.0, .92), 58, 12)
            Q.laatikot(f"kuo{i}_{j}", [(x, y, 2.50)], [(1.55, .16, .06)], met)
            l.xy = (x, y)
            ll.append(l)
    for p, k in (((pilari[0] - 7.3, pilari[1] + 9.5, 0), 1.62), ((pilari[0] + 7.6, pilari[1] + 4.6, 0), -1.5)):
        try:
            Q.malli("covered_car", p, k)
        except Exception as x:
            print("auto puuttuu", x)
    Q.taivas(teho=.15)
    return ll, m_p, usva, paap


def katto(o, halk=None, hetki=0.0):
    """Talon katto kaupungin yllä: kaide, ilmanvaihto, porrashuone ja ovi, kaukana kaupungin valot. hetki 0 = sininen hetki, 1 = yö ja punainen taivaanranta."""
    usva = (tuple(np.array([.052, .066, .125]) * (1 - hetki) + np.array([.055, .036, .045]) * hetki), .0032)
    Q.taivas(ala=tuple(np.array([.012, .020, .055]) * (1 - .4 * hetki)), horis=tuple(np.array([.085, .10, .19]) * (1 - hetki) + np.array([.11, .055, .06]) * hetki), hehku=((.95 + 1.2 * hetki, .30, .10), (.25, 1), .34), pilvet=.9)
    m_k = Q.m_pinta("Katto", "rough_concrete", 3.0, (.9, .95, 1.02), .52, marka=.6, latakot=.45, halk=halk, taso_uv="xy", usva=usva)
    Q.taso("kattopinta", -14, 14, -16, 8, 0, m_k)
    bet = Q.m_pinta("Kaidemuuri", "concrete_wall_008", 2.4, kirkkaus=.55, usva=usva)
    Q.laatikot("muuri", [(0, 8, -8), (-14, -4, -8), (14, -4, -8), (0, 8.0, .10), (-14, -4, .10), (14, -4, .10), (0, -16, .10)], [(28.4, .30, 16), (.3, 24, 16), (.3, 24, 16), (28.4, .34, .22), (.34, 24, .22), (.34, 24, .22), (28.4, .34, .22)], bet)
    met = Q.m_yks("Kaide", (.20, .21, .22), .35, .85, usva)
    kai = {}
    for z in (.62, 1.05):
        kai[z] = Q.putki(f"kaide{z}", np.stack([np.linspace(-14, 14, 561), np.full(561, 7.95), np.full(561, z)], 1), .024, met, 12)
    Q.laatikot("tolpat", [(x, y, .60) for y in (7.95, -15.95) for x in np.arange(-14, 14.1, 2.0)], [(.045, .045, .95)], met)
    for z in (.62, 1.05):
        Q.putki(f"kaideE{z}", [(-14, -15.95, z), (14, -15.95, z)], .024, met, 10)
    Q.laatikot("ilma", [(-7.5, 1.5, .55), (-9.4, 2.4, .35), (8.6, -1.0, .60)], [(1.5, 1.1, 1.1), (.8, .8, .7), (1.8, 1.2, 1.2)], met, viiste=.03)
    # kaupunki: talomassoja, joissa ikkunat varjostimella
    m, s, ul = Q.uusi("Kaupunki")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    sat = s.attr("sat", "Fac")
    vaaka = s.m("ADD", s.m("ADD", k.outputs[0], k.outputs[1]), s.m("MULTIPLY", sat, 37))
    cx, cz = s.m("DIVIDE", vaaka, 3.4), s.m("DIVIDE", k.outputs[2], 2.9)
    fx, fz = s.m("FRACT", cx), s.m("FRACT", cz)
    ruutu = s.m("MULTIPLY", s.m("MULTIPLY", s.m("GREATER_THAN", fx, .28), s.m("LESS_THAN", fx, .72)), s.m("MULTIPLY", s.m("GREATER_THAN", fz, .32), s.m("LESS_THAN", fz, .74)))
    hs = s.n("ShaderNodeTexWhiteNoise", {"Vector": s.n("ShaderNodeCombineXYZ", {"X": s.m("FLOOR", cx), "Y": s.m("FLOOR", cz), "Z": s.m("MULTIPLY", sat, 99)})}, None)
    pal = s.m("GREATER_THAN", hs.outputs["Value"], .60)
    se = s.m("LESS_THAN", s.m("ABSOLUTE", s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")), .5)
    iv = s.vari(hs.outputs["Color"], (1.0, .50, .18), (1.0, .80, .52))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.045, .050, .060), "Roughness": .8, "Emission Color": iv, "Emission Strength": s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", ruutu, pal), se), 2.6)})
    Q._ulos(s, ul, b, usva)
    r = np.random.default_rng(12)
    ke, kk, ku = [], [], []
    for i in range(760):
        a, d = r.uniform(-math.pi, math.pi), r.uniform(48, 620) ** 1.0
        x, y = d * math.sin(a), d * math.cos(a)
        h_ = r.choice([14, 17, 20, 26, 32], p=[.25, .3, .25, .14, .06])
        kunta = r.choice([0.0, 0.0, .5, -.35])
        ke.append((x, y, -24 + h_ / 2 - .010 * d))
        kk.append((r.uniform(16, 52), r.uniform(10, 14), h_))
        ku.append(kunta + r.choice([0, math.pi / 2]))
    Q.laatikot("kaupunki", ke, kk, m, ku)
    maa = Q.m_yks("Kaupunkimaa", (.012, .015, .022), .8, 0, usva)
    Q.taso("kaupunkimaa", -1200, 1200, -1200, 1200, -25, maa)
    va = Q.m_valo("Katuvalot", (1.0, .55, .20), 30)
    n = 900
    a, d = r.uniform(-math.pi, math.pi, n), r.uniform(40, 700, n)
    Q.laatikot("katuvalot", np.stack([d * np.sin(a), d * np.cos(a), np.full(n, -19.0)], 1), [(.5, .5, .3)], va)
    return kai, usva, met


# ---------- otokset ----------

def otos_01(o):
    """alku: käsi liukuu tunnelin seinää, sormenpäistä lähtee halkeamia."""
    h = H.Ihminen("aikuinen", 2)
    e = kavele(h, o, 14.0, (1.42, 4.0), 0.0)
    e.L[:, 0] = 1.33 + .55 * (e.L[:, 0] - M.gauss(e.L[:, 0], 40))
    P = e.P()
    kx = 2.1 - .030
    zz = 1.20 + .025 * np.sin(o.t * 1.3)
    olka = P["upperarm01.L"]
    koh = np.stack([np.full(e.n, kx - .055), zz, olka[:, 2] - .10 + .02 * np.sin(o.t * 2.1)], 1)
    e.kasi("L", koh, 1.0, kyynar=(.2, -1, -.25), kammen=((.05, .55, .83), (1, 0, 0)))
    h.esita(e, o.ruudut, kourat=(.10, .3))
    kasi = h.P["finger3-2.L"]
    hk = Q.Halkeamat(-9, 7, .1, 2.6, o.t0 - 2, o.t1 + 1, .0030, 3)
    r = np.random.default_rng(2)
    for i in range(6, e.n, 5):
        t = o.t[i]
        hk.isku(kasi[i, 1] + .02, kasi[i, 2] + r.uniform(-.02, .02), t + .05, 2, r.uniform(.10, .42), .0062, 1.6, suunta=r.choice([1.2, -1.2, .5, -.6]), hajonta=.5)
    for i in range(0, e.n - 4, 4):
        hk._piirra((kasi[i, 1], kasi[i, 2] + .006 * np.sin(i)), (kasi[i + 4, 1], kasi[i + 4, 2] + .006 * np.sin(i + 4)), .008, .008, o.t[i] + .04, o.t[i + 4] + .04)
    tunneli(o, hk)
    vl = N.valo(o.s, (0, 0, 0), (0, 0, 1), 16, .5, (1.0, .80, .56), "Kasivalo")
    def seuraa_valo(t, i):
        vl.location = kasi[i] + np.array([-.55, -.75, .75])
        N.kohti(vl, kasi[i] + np.array([0, .2, 0]))
    o.joka(seuraa_valo)
    o.joka(lambda t, i: _aika("TunneliSeina", t))
    loh = Q.Lohkareet("murut", N.aine("Muru", (.30, .30, .30), .9), 4)
    for i in range(10, e.n, 4):
        loh.isku(o.t[i], kasi[i] + np.array([.02, .03, -.01]), (-1, .2, 0), 7, .35, .0032, .7, ala=.012)
    loh.valmis()
    o.joka(lambda t, i: loh.paivita(t))
    km = o.sile(kasi, .5)
    def kam(t, i):
        a = S(t, o.t0, o.t1)
        return km[i] + np.array([-.235 - .10 * a, -.62 - .30 * a, .035 + .07 * a]), km[i] + np.array([-.03 - .05 * a, .10, .015 + .03 * a]), 40
    o.kamera(kam, 2.2, lambda t, i: km[i])
    himmenna(o, o.t0 + .1, o.t0 + 1.5, 0, 1)


def otos_02(o):
    """teema_klarinetti: kävelee tunnelissa kohti; oktaavilla katse nousee."""
    h = H.Ihminen("aikuinen", 1)
    e = kavele(h, o, 14.0, (.15, 8.5), 0.0)
    P = e.P()
    n1 = S(o.t, T("teema_oktaavi") - .35, T("teema_oktaavi") + .35)
    kam_y = P["root"][:, 2]
    e.katso(np.stack([P["head"][:, 0], .35 + 1.45 * n1, kam_y + 2.2 + 3.0 * n1], 1), .75)
    e.katse(np.stack([P["head"][:, 0] * 0, .3 + 1.5 * n1, kam_y + 2 + 5 * n1], 1), 1.0)
    h.esita(e, o.ruudut, kourat=.35)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": 1.0, "suru": .35 + .35 * S(t, T("klarinetti_laskee"), o.t1)})
    ll = tunneli(o)
    k = o.sile(h.P["spine03"], .7)
    def kam(t, i):
        a = S(t, o.t0, o.t1)
        d = 5.4 - 3.45 * a
        return np.array([-.35 + .35 * a, k[i, 1] - d, 1.05 + .40 * a]), np.array([k[i, 0] * .6, k[i, 1], 1.02 + .46 * a]), 38 + 10 * a
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][i])
    vilku = ll[3]
    o.joka(lambda t, i: vilku.saada(1.0 if math.sin(t * 31) * math.sin(t * 7.3) < .75 else .15))


def otos_03(o):
    """teema_oboet: piha, sininen hetki; torven painoilla syttyy kolme lamppua."""
    h = H.Ihminen("aikuinen", 1, .6)
    e = kavele(h, o, 14.0, (-5.6, 4.6), math.pi / 2 - .06)
    h.esita(e, o.ruudut)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": 1.0})
    tal, usva = piha(o)
    ll = [katuvalo(f"kv{i}", x, y, usva, a, 900) for i, (x, y, a) in enumerate(((-7.2, 8.6, -1.35), (.8, 9.0, -1.5), (8.6, 8.6, -1.75)))]
    ajat = [tahti(13), tahti(15), tahti(17)]
    def lamput(t, i):
        for l, a in zip(ll, ajat):
            x = t - a
            l.saada(0 if x < 0 else (.55 if x < .05 else .15 if x < .10 else min(1, .5 + x * 1.2)))
    o.joka(lamput)
    N.valo(o.s, (-4, -6, 7), (0, 4, 0), 1100, 5.0, (.34, .48, 1.0), "Taivasvalo")
    k = o.sile(h.P["spine03"], 1.2)
    def kam(t, i):
        a = S(t, o.t0 - 2, o.t1 + 2)
        return np.array([k[i, 0] + 1.0 - .8 * a, -4.8 + .4 * a, 1.05 + .45 * a]), np.array([k[i, 0] + 1.9 - .9 * a, 12, 5.0 - .9 * a]), 24
    o.kamera(kam, 8.0, lambda t, i: k[i])


def otos_04(o):
    """puhallinpaisutus: pysähtyy ja katsoo valaistuja ikkunoita."""
    h = H.Ihminen("aikuinen", 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .7)], o.t, suunta=math.pi - .55, paikka=(0, 0))
    n1 = S(o.t, o.t0 + .4, o.t1 - .8)
    P = e.P()
    tala = mh(-6, 40, 11)
    e.katso(np.array([-4, 1.2, 10])[None] * (1 - n1[:, None]) * [1, 1, -1] + tala[None] * n1[:, None], .85)
    e.katse(tala, .9)
    h.esita(e, o.ruudut, kourat=.25)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": 1 - .8 * S(t, o.t0, o.t1), "hellyys": .9 * S(t, o.t0 + .8, o.t1), "suru": .45})
    tal, usva = piha(o, taloja=3, etela=True)
    lisaa(o, tal, o.t0 + .3, o.t1)
    katuvalo("kv", 3.8, 5.0, usva, -2.2, 520).saada(1)
    # ikkunoiden valo kasvoille
    v = N.valo(o.s, (-3.0, 5.0, 3.6), (0, 0, 1.6), 20, 3.0, (1.0, .68, .36), "Ikkunavalo")
    o.joka(lambda t, i: setattr(v.data, "energy", 70 + 260 * S(t, o.t0 + .3, o.t1)))
    p = h.P["head"].mean(0)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return p + np.array([-1.15 + .20 * a, 1.55 - .40 * a, -.10 - .06 * a]), p + np.array([.02, 0, .045]), 62
    o.kamera(kam, 2.0, lambda t, i: h.P["head"][i] + np.array([0, .07, .06]))


def otos_05(o):
    """A_jouset: ylhäältä; jokaisen askeleen alla asfaltti halkeaa."""
    h = H.Ihminen("aikuinen", 1, .7)
    e = kavele(h, o, 14.0, (-5.2, -3.2), math.pi / 2 + .42)
    h.esita(e, o.ruudut)
    hk = Q.Halkeamat(-13, 17, -11, 13, o.t0 - 1, o.t1 + 1, .0055, 8)
    ask = askelpaikat(h, e, o)
    for j, (t, x, y) in enumerate(ask):
        iso = 1.0 + .9 * S(t, T("A_kaari") - 1, T("A_kaari") + 2)
        hk.isku(x, y, t, 8, 1.9 * iso, .034, 7.5, haaroja=.30, rengas=2)
    piha(o, hk, latakot=.12, taloja=3)
    o.joka(lambda t, i: _aika("Asfaltti", t))
    N.valo(o.s, (-9, 10, 8.5), (0, 0, 0), 8500, 2.2, (1.0, .66, .34), "Viistovalo")
    N.valo(o.s, (6, -10, 14), (0, 0, 0), 5200, 6.0, (.34, .48, 1.0), "Taivasvalo")
    muru = askelmurut(o, ask, 26, .009)
    k = o.sile(h.P["root"], 1.0)
    def kam(t, i):
        a = S(t, o.t0 - 1, o.t1)
        b = S(t, T("A_kaari") - .5, o.t1 + .5)
        z = 3.9 + 1.3 * a + 5.2 * b
        return np.array([k[i, 0] - 1.2 + .6 * a, k[i, 1] - 3.3 - .8 * b, z]), np.array([k[i, 0] + .15, k[i, 1] + .35, 0.35]), 32
    o.kamera(kam, None)


def otos_06(o):
    """teema_jatko: matalalta hänen takanaan; halkeamasta nousee voikukka, hän kävelee pois."""
    h = H.Ihminen("aikuinen", 1, .7)
    e = kavele(h, o, 16.0, (.25, 1.2), math.pi - .05)
    h.esita(e, o.ruudut)
    hk = Q.Halkeamat(-3.2, 3.2, -1.2, 15, o.t0 - 4, o.t1 + 1, .0032, 5)
    hk.isku(-.12, -.18, o.t0 - 3, 8, 1.5, .020, 9, haaroja=.35, rengas=2)
    for t, x, y in [(o.t0 - 1.4, .35, .55)] + askelpaikat(h, e, o):
        hk.isku(x, y, t, 6, 1.1, .015, 7, rengas=1)
    tal, usva = piha(o, hk, latakot=.2, taloja=3, asf="asphalt_02")
    katuvalo("kv0", -5.5, 7.5, usva, -.4, 700).saada(1)
    katuvalo("kv1", 6.5, 15.5, usva, 3.4, 700).saada(1)
    N.valo(o.s, (.9, -1.3, .75), (-.1, -.1, .10), 62, .30, (1.0, .84, .62), "Kukkavalo")
    o.joka(lambda t, i: _aika("Asfaltti", t))
    kuk = Voikukat([(-.115, -.175, -.004, T("A_syoksy") + .9, 1.0), (.085, .02, -.004, T("A_juoksu_2"), .8), (-.31, .11, -.004, T("A_juoksu_2") + .45, .75)], 3, 3.4)
    o.joka(kuk.paivita)
    def kam(t, i):
        a = S(t, o.t0 - 1, o.t1 + 1)
        return np.array([-.30 + .10 * a, -.98 + .14 * a, .105 + .02 * a]), np.array([-.04, .4, .20]), 30
    kk = lambda t: S(t, T("A_syoksy") + 1.6, T("A_syoksy") + 3.0)
    o.kamera(kam, 1.6, lambda t, i: (1 - kk(t)) * h.P["spine03"][i] + kk(t) * np.array([-.11, -.17, .09]), keinu=.35)


def juna(o, y, t_alku, suunta=-1, v=19.0, vaunuja=4, usva=None, z=.55):
    """Lähijuna: valaistut ikkunat kiitävät ohi. t_alku: keula kohdassa x = 0."""
    kor = Q.m_yks("Junakori", (.10, .022, .020), .30, .4, usva)
    rai = Q.m_yks("Junaraita", (.42, .42, .40), .35, .2, usva)
    lasi = Q.m_valo("Junaikkunat", (1.0, .74, .42), 2.3)
    tumma = Q.m_yks("Junatumma", (.012, .013, .015), .2, 0, usva)
    emp = bpy.data.objects.new("Juna", None)
    o.s.collection.objects.link(emp)
    L, H_, W = 24.0, 3.3, 3.0
    osat = []
    ke, kk, ik, iq, ov, oq, al = [], [], [], [], [], [], []
    for n in range(vaunuja):
        x0 = n * (L + .7) + L / 2
        ke.append((x0, 0, z + H_ / 2)); kk.append((L, W, H_))
        for i in range(9):
            if i in (2, 6):
                ov.append((x0 - L / 2 + 1.6 + i * 2.6, -W / 2 - .012, z + 1.45)); oq.append((1.3, .03, 2.1))
            ik.append((x0 - L / 2 + 1.6 + i * 2.6, -W / 2 - .025, z + 1.85)); iq.append((.9 if i in (2, 6) else 2.0, .03, .95))
        al.append((x0, 0, z - .25))
    osat.append(Q.laatikot("kori", ke, kk, kor, viiste=.12))
    osat.append(Q.laatikot("raita", [(x, 0, z + .85) for x, _, _ in ke], [(L + .01, W + .03, .16)], rai))
    osat.append(Q.laatikot("junaovet", ov, oq, tumma))
    osat.append(Q.laatikot("junaikkunat", ik, iq, lasi))
    osat.append(Q.laatikot("alusta", al, [(L * .96, W * .8, .55)], tumma))
    for n in range(vaunuja):
        d = bpy.data.lights.new(f"junavalo{n}", "AREA")
        d.energy, d.color, d.shape, d.size, d.size_y = 520, (1.0, .78, .50), "RECTANGLE", 20, .9
        q = bpy.data.objects.new(f"junavalo{n}", d)
        o.s.collection.objects.link(q)
        q.location = (n * (L + .7) + L / 2, -W / 2 - .08, z + 1.85)
        q.rotation_euler = (math.pi / 2, 0, 0)
        osat.append(q)
    for q in osat:
        q.parent = emp
    a = bpy.data.actions.new("Juna")
    emp.animation_data_create()
    X = np.stack([-suunta * 0 + suunta * v * (o.t - t_alku), np.full(len(o.t), y), 0 * o.t], 1)
    H.Ihminen._kayra(a, "location", o.ruudut, X)
    emp.animation_data.action = a
    if len(a.slots):
        emp.animation_data.action_slot = a.slots[0]
    kis = Q.m_yks("Kisko", (.20, .20, .21), .3, .9, usva)
    Q.laatikot("kiskot", [(0, y - .72, .22), (0, y + .72, .22)], [(260, .07, .14)] * 2, kis)
    Q.laatikot("ratapenkka", [(0, y, .06)], [(260, 4.2, .20)], Q.m_pinta("Penkka", "concrete_debris", 2.0, kirkkaus=.35, usva=usva))


def otos_07(o):
    """basso_askeltaa: vastavirtaan; juna kiitää toiseen suuntaan, hän kävelee omaansa."""
    h = H.Ihminen("aikuinen", 1)
    e = kavele(h, o, 22.0, (-6.0, 25.0), math.pi / 2)
    e.katse(mh(60, 25, 1.2), .9)
    h.esita(e, o.ruudut, kourat=.8)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": 1.2, "viha": .1 + .25 * S(t, o.t0, o.t1)})
    tal, usva = piha(o, taloja=3, usva_t=.006)
    juna(o, 30.5, o.t0 + .55, -1, 19.0, 5, usva)
    N.valo(o.s, (-2, 19, 5), (0, 25, 1), 520, 3.0, (.40, .54, 1.0))
    k = o.sile(h.P["spine03"], .9)
    def kam(t, i):
        a = S(t, o.t0 - 1, o.t1 + 1)
        return np.array([k[i, 0] + 1.3 - 1.0 * a, k[i, 1] - 4.7 + 1.1 * a, 1.20 + .12 * a]), np.array([k[i, 0] + .25, k[i, 1], 1.20 + .10 * a]), 40
    o.kamera(kam, 2.6, lambda t, i: h.P["spine03"][i])


def otos_08(o):
    """huippu_nousu ja teema_huippu: katolla, kaupunki avautuu hänen takaansa."""
    h = H.Ihminen("aikuinen", 1)
    t_h = T("teema_huippu")
    e = kavele(h, o, 14.0, (0.0, 1.2), math.pi)
    # kävely hidastuu ja pysähtyy kaiteelle huipulla
    y = e.L[:, 2].copy()
    seis = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .6)], o.t, suunta=math.pi)
    i0 = int((t_h - o.t0 + .6) * N.FPS)
    seis.L[:, [0, 2]] += e.L[i0, [0, 2]] - seis.L[i0, [0, 2]]
    e.sekoita_asentoon(seis, S(o.t, t_h - .3, t_h + .9))
    P = e.P()
    n1 = S(o.t, t_h - .6, t_h + 1.2)
    e.katso(mh(0, 200, 6), .6 * n1)
    h.esita(e, o.ruudut)
    katto(o)
    tuuli(o, h)
    N.valo(o.s, (4, 1, 5), (0, 5, 1), 240, 1.5, (.55, .68, 1.0))
    k = o.sile(h.P["spine03"], .9)
    def kam(t, i):
        a = S(t, o.t0 - .5, t_h + .8)
        b = S(t, t_h, o.t1 + 1)
        return np.array([.55 - .35 * a, k[i, 1] - 3.2 - 1.3 * b, .75 + 1.35 * a + 1.5 * b]), np.array([.05, k[i, 1] + 12, 1.1 + .35 * a - .3 * b]), 27
    o.kamera(kam, 5.6, lambda t, i: k[i] + np.array([0, 6 * S(t, t_h, t_h + 2), 0]))


def otos_09(o):
    """huippu_laskee: edestä, tuuli hiuksissa; katse painuu."""
    h = H.Ihminen("aikuinen", 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 3.0), (o.t1, 3.0 + (o.t1 - o.t0) * .6)], o.t, suunta=math.pi + .25, paikka=(0, -7.25))
    n1 = S(o.t, o.t0 + 1.0, o.t1 - .5)
    P = e.P()
    e.katso(mh(0, 60, 3) * (1 - n1[:, None]) + mh(-.5, 9.5, -4) * n1[:, None], .8)
    e.katse(mh(0, 60, 0) * (1 - n1[:, None]) + mh(-.4, 9.5, -6) * n1[:, None], 1.0)
    for p, sx in (("L", -1), ("R", 1)):
        e.kasi(p, mh(-sx * -.36 if p == "R" else -.36, 7.93, 1.085) if False else mh((.36 if p == "R" else -.36), 7.90, 1.10), 1.0, kyynar=((.6 if p == "R" else -.6), -.7, .4), kammen=((0, -.25, -1), (0, -1, 0)))
    h.esita(e, o.ruudut, kourat=.72)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .8, "suru": .25 + .75 * S(t, o.t0 + 1, o.t1)})
    katto(o)
    tuuli(o, h)
    N.valo(o.s, (-2.6, 10.5, 3.2), (0, 7.2, 1.5), 120, 2.0, (.60, .72, 1.0))
    N.valo(o.s, (3.2, 4.0, 2.6), (0, 7.2, 1.5), 200, .8, (1.0, .52, .26))
    p = h.P["head"].mean(0)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return p + np.array([-.85 + .30 * a, 2.25 - .55 * a, -.02 + .05 * a]), p + np.array([.02, 0, -.06 - .05 * a]), 58
    o.kamera(kam, 2.0, lambda t, i: h.P["head"][i] + np.array([0, .08, .05]))


def otos_10(o):
    """silta: kaide vääntyy otteessa; hän katsoo käsiään."""
    h = H.Ihminen("aikuinen", 2)
    ir = T("silta_lasku")
    e = M.Esitys(h.luut, "77_02", [(o.t0, 6.0), (o.t1, 6.0 + (o.t1 - o.t0) * .6)], o.t, suunta=math.pi, paikka=(0, -7.18))
    w = 1 - S(o.t, ir - .1, ir + 1.0)
    lyt = lambda t: .10 * S(t, T("silta_patarumpu") + .0, T("silta_patarumpu") + .22) + .07 * S(t, tahti(54), tahti(54) + .2)
    pai = np.array([lyt(t) for t in o.t])
    for p, sx in (("L", -1), ("R", 1)):
        rail = np.stack([np.full(e.n, sx * .21), 1.095 - pai, np.full(e.n, -7.91)], 1)
        rin = e.P()["spine01"] + np.array([sx * .13, -.20, -.36])
        koh = rail * w[:, None] + rin * (1 - w[:, None])
        e.kasi(p, koh, 1.0, kyynar=(sx * .6, -.8, .3))
        f = np.array([[sx * -.10, -.25, -1.0]]) * w[:, None] + np.array([[-sx * .55, .72, -.55]]) * (1 - w[:, None])
        # kämmenen asento: ote -> kämmen ylös kasvoja kohti
        A = M.Esitys.__new__(M.Esitys)
        e.kasi(p, koh, w, kammen=((0, -.25, -1), (0, -1, 0)))
        e.kasi(p, koh, 1 - w, kammen=((-sx * .40, .55, -.70), (0, .62, .78)))
    P = e.P()
    kes = (P["wrist.L"] + P["wrist.R"]) / 2
    e.katso(kes + np.array([0, .16, -.10]), .52)
    e.katse(kes + np.array([0, 0, -.06]), 1.0)
    h.esita(e, o.ruudut, kourat=lambda t: .80 - .62 * S(t, ir - .1, ir + .9) + .05 * math.sin(t * 23) * S(t, ir + 1, ir + 2))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .55 * S(t, o.t0 + .1, o.t0 + .8) * (1 - S(t, ir - .6, ir + .5)), "vakava": .5, "hapea": S(t, ir, ir + 1.4)})
    kai, usva, met = katto(o)
    tuuli(o, h, .6)
    ob = kai[1.05]
    n = len(ob.data.vertices)
    V0 = np.empty(n * 3, np.float32)
    ob.data.vertices.foreach_get("co", V0)
    V0 = V0.reshape(-1, 3)
    def vaanna(t, i):
        V = V0.copy()
        d = lyt(t)
        g = np.exp(-((np.abs(V[:, 0]) - .21) / .17) ** 2) + .55 * np.exp(-(V[:, 0] / .45) ** 2)
        V[:, 2] -= d * np.minimum(g, 1.05)
        V[:, 1] += d * .35 * np.minimum(g, 1)
        ob.data.vertices.foreach_set("co", V.ravel())
        ob.data.update()
    o.joka(vaanna)
    N.valo(o.s, (-2.2, 9.6, 2.9), (0, 7.4, 1.2), 110, 1.6, (.62, .74, 1.0))
    N.valo(o.s, (2.6, 4.6, 2.4), (0, 7.2, 1.3), 170, .7, (1.0, .52, .26))
    p = np.array([0, 7.5, 1.08])
    pp = h.P["head"].mean(0)
    def kam(t, i):
        a = S(t, ir - .3, ir + 1.8)
        q = np.array([-1.25, 9.05, 1.42]) * (1 - a) + (pp + np.array([-.72, 1.55, -.16])) * a
        return q, p * (1 - a) + (pp + np.array([0, .10, -.17])) * a, 48 + 4 * a
    o.kamera(kam, 2.2, lambda t, i: (1 - S(t, ir, ir + 1.5)) * np.array([0, 7.9, 1.08]) + S(t, ir, ir + 1.5) * (h.P["head"][i] + np.array([0, .08, .05])))


def otos_11(o):
    """silta_basso: jumiutunut ovi; se antaa periksi."""
    h = H.Ihminen("aikuinen", 1)
    auki = T("silta_tyonto", True)
    e = M.Esitys(h.luut, "81_05", [(o.t0, 2.6), (T("silta_aksentti"), 3.5), (T("silta_tyonto"), 4.2), (auki, 4.6), (o.t1, 5.6)], o.t)
    usva = ((.045, .055, .095), .012)
    P = e.P()
    ir = int((T("silta_aksentti") - o.t0) * N.FPS)
    d = P["spine01"][ir] - P["root"][ir]                              # työnnön suunta = vartalon nojan suunta
    R = M.Ry(np.array(math.pi / 2 - math.atan2(d[0], d[2])))
    for l in e.G:
        e.G[l] = R @ e.G[l]
    e.L = e.L @ R.T
    P = e.P()
    e.kaanna({"spine04": .3, "spine03": .6, "spine02": .9, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1, "neck02": 1, "neck03": 1, "head": 1}, M.kierto_akselista(np.tile([0, 0, 1.0], (e.n, 1)), np.full(e.n, .42)))
    P = e.P()
    kx, kz = P["spine01"][ir, 0] + .56, P["spine01"][ir, 2]
    w = S(o.t, T("silta_aksentti") - .35, T("silta_aksentti")) * (1 - S(o.t, auki + .02, auki + .25))
    for p, s_ in (("L", -1), ("R", 1)):
        koh = np.stack([np.full(e.n, kx - .055), np.full(e.n, 1.22 + .03 * s_), np.full(e.n, kz + s_ * .17)], 1)
        e.kasi(p, koh, w, kyynar=(-.2, -.75, s_ * .6), kammen=((.05, 1, -.12 * s_), (1, 0, 0)))
    e.katso(np.array([kx + 1, 1.15, kz]), .6)
    h.esita(e, o.ruudut, kourat=.05)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .6, "viha": .3 + .9 * S(t, T("silta_aksentti") - .3, T("silta_tyonto")) + .3 * S(t, T("silta_tyonto"), auki)})
    y0 = -kz
    hk = Q.Halkeamat(y0 - 3, y0 + 3, 0, 3, o.t0, o.t1 + .5, .0035, 9)
    for t, L in ((T("silta_aksentti"), .7), (tahti(63), .5), (T("silta_tyonto"), 1.1), (auki - .25, 1.6)):
        for q in ((y0 - .56, 2.0), (y0 + .56, 1.9), (y0 - .56, .5), (y0 + .56, .6)):
            hk.isku(*q, t, 5, L, .012, 6)
    Q.taivas(ala=(.010, .016, .045), horis=(.07, .085, .16), hehku=((.8, .28, .10), (-1, .3), .4))
    m_s = Q.m_pinta("Porrashuone", "concrete_wall_008", 2.6, (.9, .95, 1.0), .62, marka=.4, halk=hk, taso_uv="yz", usva=usva)
    m_k = Q.m_pinta("KattoP", "rough_concrete", 3.0, (.9, .95, 1.02), .5, marka=.6, latakot=.4, usva=usva)
    Q.taso("maa", -20, 20, -20, 20, 0, m_k)
    X = kx + .16
    Q.laatikot("seina", [(X, y0 - 2.05, 1.5), (X, y0 + 2.05, 1.5), (X, y0, 2.62)], [(.3, 3.1, 3.0), (.3, 3.1, 3.0), (.3, 1.0, .76)], m_s)
    Q.laatikot("sisus", [(X + 2.2, y0, 1.3)], [(4, 3, 2.9)], N.aine("Musta", (.001, .001, .001), 1))
    ov_m = Q.m_pinta("Teräsovi", "rusty_metal_02", 2.0, (.55, .75, 1.0), .5, usva=usva)
    piv = bpy.data.objects.new("Sarana", None)
    o.s.collection.objects.link(piv)
    piv.location = (kx + .02, y0 + .49, 0)
    ov = Q.laatikot("teräsovi", [(0, -.49, 1.11)], [(.05, .97, 2.2)], ov_m, viiste=.006)
    li = Q.laatikot("ovilistat", [(-.03, -.49, .35), (-.03, -.49, 1.9)], [(.03, .8, .05)] * 2, ov_m)
    ov.parent = li.parent = piv
    def ovi(t, i):
        tar = .004 * math.sin(t * 55) * S(t, T("silta_tyonto"), auki) + .010 * S(t, T("silta_aksentti") - .02, T("silta_aksentti") + .08)
        piv.rotation_euler = (0, 0, tar + 1.9 * S(t, auki, auki + .38) ** .7)
        _aika("Porrashuone", t)
    o.joka(ovi)
    loh = Q.Lohkareet("murut", N.aine("Muru", (.28, .28, .28), .9), 5)
    for t, n in ((T("silta_aksentti"), 40), (T("silta_tyonto"), 50), (auki, 160)):
        for q in ((y0 - .5, 2.1), (y0 + .5, 2.0)):
            loh.isku(t, (kx - .02, *q), (-1, 0, 0), n, 1.2 if n < 100 else 2.6, .010, .7, ala=.10)
    loh.valmis()
    o.joka(lambda t, i: loh.paivita(t))
    N.valo(o.s, (kx - 1.6, y0 - 3.4, 3.1), (kx - .5, y0, 1.2), 260, .8, (1.0, .66, .36))
    N.valo(o.s, (kx - 4.5, y0 + 2.8, 3.0), (kx - .5, y0, 1.2), 200, 2.0, (.45, .6, 1.0))
    def kam(t, i):
        a = S(t, o.t0 - .5, auki)
        return np.array([kx - 1.25 + .35 * a, y0 - 3.55 + .75 * a, 1.25 + .05 * a]), np.array([kx - .52 + .12 * a, y0, 1.18 + .06 * a]), 42
    o.kamera(kam, 2.8, lambda t, i: np.array([kx - .45, y0 - .12, 1.4]))
    himmenna(o, auki + .12, o.t1 - .05, 1, 0)


def keinuva(o, a0, huippu_t, jakso, vaimennus=0.0, alku=None):
    """Keinun kulma: huippu takana hetkellä huippu_t, jakso sekunteina."""
    x = -a0 * np.cos(2 * np.pi * (o.t - huippu_t) / jakso)
    return x * np.exp(-vaimennus * np.clip(o.t - (alku if alku is not None else o.t0), 0, None))


def puisto(o, valo=1.0, valoja=.38):
    tal, usva = piha(o, latakot=.15, valoja=valoja, taloja=3, usva_t=.0100)
    hie = Q.m_pinta("Hiekka", "playground_sand", 2.4, (.80, .84, .95), .42, marka=.3, usva=usva)
    Q.verkko("hiekka", [(5.2 * math.cos(a), 4.2 * math.sin(a), .012) for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)], np.array([[0, i, i + 1] for i in range(1, 47)]), hie)
    l = katuvalo("puistolamppu", 3.3, 1.7, usva, 3.75, 760 * valo, (1.0, .80, .52), 4.4)
    l.saada(1)
    return tal, usva, l


JAKSO = None


def otos_12(o):
    """pysahdys_1: pimeä leikkipuisto, tyhjä keinu melkein pysähdyksissä."""
    tal, usva, l = puisto(o)
    aseta, emp, L = keinu_paikka(o, usva)
    kul = keinuva(o, .055, o.t0, tahti(72) - tahti(70), .16)
    o.joka(lambda t, i: aseta(-kul[i]))
    l2 = l
    o.joka(lambda t, i: l2.saada(S(t, o.t0 + .25, o.t0 + .35) * (.25 if .55 < t - o.t0 < .68 else 1)))
    def kam(t, i):
        a = S(t, o.t0 - 1, o.t1 + 1)
        return np.array([-2.6 + .5 * a, -6.6 + .9 * a, 1.05]), np.array([.2, 1.5, 1.35]), 32
    o.kamera(kam, 3.5, lambda t, i: np.array([0, 0, .6]), keinu=.6)


def otos_13(o):
    """torvi: hän keinuu yksin; keinun jakso on teeman kaksi tahtia."""
    h = H.Ihminen("aikuinen", 1)
    tal, usva, l = puisto(o)
    aseta, emp, L = keinu_paikka(o, usva)
    j = (T("torvi_nousu") - T("torvi")) / 3
    kul = keinuva(o, .42, T("torvi"), j)
    kul = kul * (1 + .16 * S(o.t, T("torvi_nousu"), T("torvi_huippu")))
    e = istu_keinuun(h, o, kul, 0, 0, 2.25, L)
    h.esita(e, o.ruudut, kourat=.78)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .4, "suru": .55})
    o.joka(lambda t, i: aseta(-kul[i]))
    N.valo(o.s, (-3.4, -3.6, 3.0), (0, 0, 1.0), 120, 1.6, (1.0, .72, .42), "Lampun kajo")
    def kam(t, i):
        a = S(t, o.t0 - 1, o.t1 + 1)
        return np.array([-3.1 + 1.3 * a, -6.3 + 1.7 * a, .95 + .1 * a]), np.array([.15, 1.2, 1.40 - .20 * a]), 32 + 5 * a
    o.kamera(kam, 3.2, lambda t, i: np.array([0, 0, 1.1]), keinu=.6)


def otos_14(o):
    """torvi_huippu: läheltä, kasvot, ikkunat takana epäterävinä."""
    h = H.Ihminen("aikuinen", 2)
    tal, usva, l = puisto(o)
    aseta, emp, L = keinu_paikka(o, usva)
    j = (T("torvi_nousu") - T("torvi")) / 3
    kul = keinuva(o, .30, T("torvi_huippu"), j, .10)
    e = istu_keinuun(h, o, kul, 0, 0, 2.25, L)
    n1 = S(o.t, o.t0 + .5, o.t0 + 2.0)
    e.katso(mh(6, -18, 9), .55 * n1)
    e.katse(mh(6, -18, 11), n1)
    h.esita(e, o.ruudut, kourat=.78)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .75, "hellyys": .5 * S(t, o.t0 + .8, o.t0 + 2.5)})
    o.joka(lambda t, i: aseta(-kul[i]))
    N.valo(o.s, (-1.8, -3.4, 1.9), (0, 0, 1.0), 26, 1.6, (1.0, .70, .40))
    k = o.sile(h.P["head"], .55)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return np.array([-.95 + .25 * a, -2.05 + .35 * a, 1.18]) + (k[i] - k.mean(0)) * .55, k[i] + np.array([.03, 0, .02]), 58
    o.kamera(kam, 2.0, lambda t, i: h.P["head"][i] + np.array([0, -.05, .04]), keinu=.7)


def otos_15(o):
    """torvi_painot: neljä painoa, neljä ikkunaa sammuu; hän selin keinussa."""
    h = H.Ihminen("aikuinen", 1)
    tal, usva, l = puisto(o, valoja=0.0)
    aseta, emp, L = keinu_paikka(o, usva)
    j = (T("torvi_nousu") - T("torvi")) / 3
    kul = keinuva(o, .16, T("torvi_painot"), j, .34)
    e = istu_keinuun(h, o, kul, 0, 0, 2.25, L)
    for g in e.G:
        e.G[g] = M.Ry(np.array(math.pi)) @ e.G[g]
    e.L[:, 2] *= -1
    e.katso(mh(-6, 40, 12), .35)
    h.esita(e, o.ruudut, kourat=.78)
    o.joka(lambda t, i: aseta(kul[i]))
    ta = tal[0]
    ruudut = [(8, 4), (11, 3), (9, 2), (7, 5)]
    ajat = [tahti(b) for b in (82, 83, 84, 85)]
    def ikkunat(t, i):
        ta.valaise({ta.ikkuna(*r)[0]: 1.25 * (1 - S(t, a - .02, a + .10)) for r, a in zip(ruudut, ajat)})
    o.joka(ikkunat)
    c = ta.ikkuna(9, 3)[1]
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return np.array([1.25 - .45 * a, -4.3 + .35 * a, 1.15]), np.array([c[0] * .10 - .35, 9, 2.85]), 32
    o.kamera(kam, 5.0, lambda t, i: np.array([0, 2.5, 1.0]), keinu=.5)


KUKKA = np.array([.0, .0, .0])


def _kurkota(o, t_kosketus, tarkkuus, kesto_ennen):
    """Hän on kyykyssä kukan edessä ja ojentaa oikean käden; sormenpäät ovat kukassa hetkellä t_kosketus."""
    h = H.Ihminen("aikuinen", tarkkuus)
    e = M.Esitys(h.luut, "77_08", [(o.t0, 2.78), (o.t1, 2.78 + (o.t1 - o.t0) * .03)], o.t, lukitse=False)
    f0 = e.G["spine05"][0] @ np.array([0, 0, 1.0])
    R = M.Ry(np.array(-math.atan2(f0[0], f0[2])))
    for l in e.G:
        e.G[l] = R @ e.G[l]
    e.L = e.L @ R.T
    P = e.P()
    e.kaanna({"spine03": .5, "spine02": .8, "spine01": 1.0, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1}, M.kierto_akselista(np.tile([1.0, 0, 0], (e.n, 1)), np.full(e.n, .16)))
    P = e.P()
    e.L += np.array([.13 - P["spine01"][0, 0], 0, -.36 - P["spine01"][0, 2]])
    kohde = np.array([0, .185, .0])                        # hahtuvapallon keskus kehon akseleissa
    a = S(o.t, t_kosketus - kesto_ennen, t_kosketus) ** 1.0
    alku = np.array([-.26, .30, -.26])
    vap = .0022 * np.sin(o.t * 27)[:, None] * np.array([1, .6, .3]) * S(o.t, t_kosketus - 2.2, t_kosketus - .4)[:, None]
    ranne = alku * (1 - a[:, None]) + (kohde + np.array([-.085, .035, -.150])) * a[:, None] + vap
    e.kasi("R", ranne, 1.0, kyynar=(-.8, -.35, -.5), kammen=((.42, -.12, .90), (.55, -.75, -.30)))
    e.kasi("L", np.array([.36, .28, -.12]), 1.0, kyynar=(.8, .1, -.5), kammen=((-.1, -.5, .8), (0, -.8, -.5)))
    P = e.P()
    e.katso(np.tile(kohde, (e.n, 1)), .9)
    e.katse(np.tile(kohde, (e.n, 1)), 1.0)
    return h, e


def _kukkapaikka(o, latakko=.1):
    hk = Q.Halkeamat(-2.2, 2.2, -2.2, 2.2, 0, 1, .0014, 21)
    hk.isku(0, 0, 0, 8, 1.3, .016, 99, haaroja=.36, rengas=2)
    tal, usva = piha(o, hk, latakot=latakko, taloja=3, valoja=.30, usva_t=.010)
    _aika("Asfaltti", 2)
    hv = Hahtuva((0, 0, -.002), .185, .026)
    # kukan oma valo: puiston lamppu takaviistosta
    N.valo(o.s, (.75, .95, .85), (0, 0, .17), 46, .16, (1.0, .78, .48), "Lamppu takaa")
    N.valo(o.s, (-1.3, -1.3, 1.0), (0, .3, .45), 26, 1.0, (.45, .60, 1.0), "Tayte")
    return hv, usva


def otos_16(o):
    """pysahdys_2: hahtuvapallo halkeamassa; hän ojentaa kätensä hyvin hitaasti."""
    h, e = _kurkota(o, T("isku_h"), 2, 4.6)
    h.esita(e, o.ruudut, kourat=(.35, .22))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": S(t, o.t0, o.t0 + 2.5), "suru": .35})
    hv, usva = _kukkapaikka(o)
    o.joka(hv.paivita)
    def kam(t, i):
        a = S(t, o.t0 - .8, o.t1 + .8)
        return np.array([-.42 + .10 * a, -.86 + .22 * a, .23]), np.array([.02, .2, .335 - .045 * a]), 31 + 5 * a
    o.kamera(kam, 2.2, lambda t, i: hv.c, keinu=.35)


def otos_17(o):
    """isku_h: kukka hajoaa sormiin täsmälleen iskulla."""
    t0 = T("isku_h")
    h, e = _kurkota(o, t0 - .02, 2, .5)
    # säpsähdys: käsi vetäytyy
    P = e.P()
    pako = S(o.t, t0 + .10, t0 + .55)
    e.kasi("R", P["wrist.R"] + pako[:, None] * np.array([-.10, .13, -.16]), 1.0)
    h.esita(e, o.ruudut, kourat=(.35, lambda t: .22 - .15 * S(t, t0, t0 + .12)) if False else .22)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": 1 - S(t, t0, t0 + .15), "pelko": S(t, t0 + .02, t0 + .2) * (1 - S(t, t0 + .7, t0 + 1.4)), "hapea": S(t, t0 + .6, t0 + 1.3)}, raapays=False)
    hv, usva = _kukkapaikka(o)
    hv.hajota(t0, 1.0, (.15, -.45, .75), 1.5, .035)
    o.joka(hv.paivita)
    v = N.valo(o.s, (.5, 1.0, .9), (0, 0, .2), 0, .3, (1.0, .80, .55), "Iskuvalo")
    o.joka(lambda t, i: setattr(v.data, "energy", 55 * math.exp(-max(t - t0, 0) * 5)))
    def kam(t, i):
        a = S(t, o.t0 - .3, o.t1 + .2)
        return np.array([-.32 - .05 * a, -.64 - .08 * a, .23]), np.array([.02, .2, .30 + .12 * a]), 36
    o.kamera(kam, 2.8, lambda t, i: hv.c + np.array([0, .16 * a_(t, t0), .10 * a_(t, t0)]), keinu=.35)


def a_(t, t0):
    return float(S(t, t0 + .5, t0 + 1.3))


LYONTI = "14_02"


def iskukartta(o, iskut, liike, osumat):
    """Aikakartta, jossa liikkeen osumahetket osuvat musiikin iskuihin."""
    return [(o.t0 - 1.0, osumat[0] - 1.0 - (iskut[0] - o.t0) * 1.0)] * 0 + list(zip(iskut, osumat))


def osumahetki(liike, t_nopeus, kasi="R"):
    """Käden suurin ojennus nopeushuipun jälkeen."""
    import keho as K
    b = K.lue_bvh(liike)
    ix = {k: i for i, k in enumerate(b["nimet"])}
    p = "Right" if kasi == "R" else "Left"
    d = np.linalg.norm(b["P"][1:, ix[p + "Hand"]] - b["P"][1:, ix[p + "Shoulder"]], axis=1)
    i = int(t_nopeus * 120)
    return (i + int(np.argmax(d[i - 4:i + 36])) - 4) / 120


def lyo(o, h, lyonnit, hk_koko=1.0, suunta=0.0, pilari=.23, ennen=1.2, jalkeen=None, kaanto=None):
    """lyonnit: [(musiikin t, liikkeen nopeushuippu, käsi, voima)]. Pilarin etupinta on y = -pilari; mies seisoo sen edessä (-y) ja lyö +y-suuntaan."""
    os = [osumahetki(LYONTI, b, k) for _, b, k, _ in lyonnit]
    kar = [(lyonnit[0][0] - ennen, os[0] - ennen)] + [(t, a) for (t, *_), a in zip(lyonnit, os)]
    if jalkeen:
        kar += [(lyonnit[-1][0] + a, os[-1] + b) for a, b in jalkeen]
    else:
        kar += [(lyonnit[-1][0] + 1.0, os[-1] + .9)]
    e = M.Esitys(h.luut, LYONTI, kar, o.t, suunta=0, lukitse=True)
    # lyönnin suunta -> +y (kehon -z)
    ii = [int(np.clip(round((t - o.t0) * N.FPS), 0, e.n - 1)) for t, *_ in lyonnit]
    P = e.P()
    d = np.mean([P[f"wrist.{k}"][i] - P["spine03"][i] for i, (_, _, k, _) in zip(ii, lyonnit)], 0)
    a = math.atan2(d[0], d[2])
    R = M.Ry(np.array(math.pi - a + suunta))
    for l in e.G:
        e.G[l] = R @ e.G[l]
    e.L = e.L @ R.T
    P = e.P()
    ran = np.array([P[f"wrist.{k}"][i] for i, (_, _, k, _) in zip(ii, lyonnit)])
    e.L += np.array([-ran[:, 0].mean(), 0, (pilari + .10) - np.median(ran[:, 2])])
    P = e.P()
    osuma = []
    for i, (t, _, k, v) in zip(ii, lyonnit):
        r = P[f"wrist.{k}"][i]
        x, z = float(np.clip(r[0], -.15, .15)), float(np.clip(r[1], 1.0, 1.65))
        w = np.exp(-((o.t - t) / .075) ** 2)
        e.kasi(k, np.array([x, z, pilari + .085]), w)
        osuma.append((t, x, z, v))
    e.katso(np.array([0, 1.35, 0]), .5)
    return e, osuma


def polta(o, osuma, pilari=.23, m_pil="Pilari", siemen=1, rako=1.0, lohko=1.0):
    """Lyönnin jäljet: halkeamat, lohkareet, pöly. Kutsutaan ennen hallin rakentamista: palauttaa Halkeamat."""
    hk = Q.Halkeamat(-.6, .6, 0, 2.8, o.t0 - 1, o.t1 + 1, .0016, siemen)
    for t, x, z, v in osuma:
        hk.isku(x, z, t, 9, .55 * v * rako, .013, 11, haaroja=.35, rengas=3)
    return hk


def jaljet(o, osuma, pilari=.23, siemen=1, maara=1.0, pilvia=True):
    m = Q.m_pinta("Lohkare", "brushed_concrete", .7, (.95, 1.0, 1.0), .75)
    loh = Q.Lohkareet("lohkareet", m, siemen)
    pil = []
    for j, (t, x, z, v) in enumerate(osuma):
        loh.isku(t, (x, -pilari - .02, z), (0, -1, .1), int(90 * v * maara), 2.7 * v, .016, .75, ala=.05)
        loh.isku(t, (x, -pilari - .02, z), (0, -1, .0), int(160 * v * maara), 3.6 * v, .0055, .9, ala=.05)
        if pilvia:
            pil.append((t, v, Q.polypilvi(f"poly{j}", (x, -pilari - .25, z), .95)))
    loh.valmis()
    def paiv(t, i):
        loh.paivita(t)
        for a, v, f in pil:
            f(t - a, v, 5.0)
        _aika("Pilari", t)
    o.joka(paiv)
    return loh


def tarina(o, osuma, voima=.012):
    """Isku tuntuu kamerassa: hyvin lyhyt, suunnattu nykäys."""
    def f(t):
        return sum(v * voima * math.exp(-(t - a) * 11) * math.sin((t - a) * 52) for a, _, _, v in osuma if t >= a)
    return f


def otos_18(o):
    """viulut_syoksy: nyrkki osuu pilariin täsmälleen juoksun alussa, sitten hidastus."""
    h = H.Ihminen("aikuinen", 1)
    t0 = T("viulut_syoksy")
    e, os = lyo(o, h, [(t0 + .02, 14.93, "R", 1.35)], jalkeen=[(.10, .10), (1.35, .36), (2.6, 1.0), (5.0, 2.6)])
    h.esita(e, o.ruudut, kourat=(.95, 1.0))
    h.ilmeile(o.ruudut, o.t, lambda t: {"huuto": 1 - S(t, t0 + 1.0, t0 + 2.6), "viha": .8 * S(t, t0 + 1.0, t0 + 2.2)}, raapays=False)
    hk = polta(o, os, rako=1.5)
    ll, m, usva, _ = halli(o, hk)
    jaljet(o, os, maara=1.8)
    va = N.valo(o.s, (1.6, -2.6, 2.4), (0, -.4, 1.4), 120, .6, (.80, 1.0, .94))
    N.valo(o.s, (-2.6, 1.4, 2.3), (0, -.6, 1.4), 260, .5, (1.0, .50, .22))
    f = tarina(o, os, .03)
    def kam(t, i):
        a = S(t, o.t0, o.t1)
        return np.array([-1.75 - .30 * a, -1.35 - .75 * a, 1.42 - .05 * a + f(t)]), np.array([-.02 - .12 * a, -.52 - .25 * a, 1.44 - .06 * a + f(t) * .4]), 34
    o.kamera(kam, 2.4, lambda t, i: np.array([-.10, -.45, 1.45]))


def otos_19(o):
    """kaiku_torvesta: pöly laskeutuu; hän seisoo ja katsoo kättään."""
    h = H.Ihminen("aikuinen", 2)
    e = M.Esitys(h.luut, "77_02", [(o.t0, 2.0), (o.t1, 2.0 + (o.t1 - o.t0) * .6)], o.t, suunta=2.5, paikka=(-.75, 1.15))
    P = e.P()
    y = T("kaiku_ylempana")
    n1 = S(o.t, o.t0 + 1.2, o.t0 + 3.2)
    koh = P["spine01"] + np.array([.10, -.22, -.30]) + np.stack([0 * o.t, .004 * np.sin(o.t * 26) * n1, 0 * o.t], 1)
    e.kasi("R", koh, n1, kyynar=(.3, -.9, .3), kammen=((-.35, .55, -.72), (.0, .70, .70)))
    P = e.P()
    e.katso(P["wrist.R"] + np.array([0, .03, 0]), .85 * n1)
    e.katse(P["wrist.R"] + np.array([0, .04, 0]), 1.0)
    h.esita(e, o.ruudut, kourat=lambda t: .95 - .78 * S(t, o.t0 + 1.6, o.t0 + 4.2) + .04 * math.sin(t * 24))
    h.saada("polya", .38)
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .7 * (1 - S(t, o.t0, o.t0 + 2.0)), "hapea": S(t, o.t0 + 1.4, o.t0 + 4), "suru": .5 * S(t, y, y + 2)})
    hk = Q.Halkeamat(-.6, .6, 0, 2.8, 0, 1, .0016, 1)
    hk.isku(0, 1.42, 0, 9, .85, .013, 99, haaroja=.35, rengas=3)
    ll, m, usva, _ = halli(o, hk)
    _aika("Pilari", 2)
    leiju(o, (-.6, -1.0, 1.3), (2.6, 2.6, 1.3), 1500)
    pil = Q.polypilvi("poly", (0, -.6, 1.2), 1.5)
    o.joka(lambda t, i: pil(t - o.t0 + 1.8, 1.0, 1.3))
    lohkarekasa(o, (0, -.6), 170)
    N.valo(o.s, (-2.9, -2.4, 2.4), (-.7, -1.1, 1.4), 90, .5, (.80, 1.0, .94))
    N.valo(o.s, (1.9, .7, 2.3), (-.6, -1.1, 1.4), 200, .4, (1.0, .52, .24))
    p = h.P["head"].mean(0)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1)
        return p + np.array([.95 - 1.55 * a, 1.75 - .25 * a, -.12 - .02 * a]) * (1.32 - .42 * a), p + np.array([.0, .10, -.17 + .05 * a]), 46
    o.kamera(kam, 2.2, lambda t, i: h.P["head"][i] + np.array([0, .06, .02]))


def _iskusarja(o, iskut, kuvakulma, lamput=(), siemen=2, lyhyt=False):
    h = H.Ihminen("aikuinen", 1)
    e, os = lyo(o, h, iskut)
    h.esita(e, o.ruudut, kourat=1.0)
    h.saada("polya", .30)
    def ilme(t):
        l = max([math.exp(-abs(t - a) * (5 if t < a else 2.2)) for a, *_ in os] + [0])
        return {"viha": 1.0 - .7 * l, "huuto": .95 * l}
    h.ilmeile(o.ruudut, o.t, ilme, raapays=False)
    hk = polta(o, os, siemen=siemen, rako=1.1)
    ll, m, usva, _ = halli(o, hk)
    jaljet(o, os, siemen=siemen, maara=.9)
    N.valo(o.s, (1.8, -2.4, 2.4), (0, -.4, 1.4), 110, .5, (.80, 1.0, .94))
    N.valo(o.s, (-2.6, 1.6, 2.3), (0, -.6, 1.4), 240, .4, (1.0, .50, .22))
    # iskut saavat putket sammumaan: lähimmät ensin
    jarj = sorted(ll, key=lambda l: abs(l.xy[0]) + abs(l.xy[1] - 6) * .7)
    def valot(t, i):
        for j, l in enumerate(ll):
            v = 1.0
            for a, *_ in os:
                x = t - a
                if 0 <= x < .5:
                    v = min(v, .25 + .75 * abs(math.sin(x * 47 + j)) if x < .22 else 1)
            l.saada(v)
        for (a, l) in zip(lamput, jarj):
            if t >= a:
                l.saada(0 if t - a > .06 else 2.5)
    o.joka(valot)
    if lamput:
        kip = kipinat(o, [(a, (l.xy[0], l.xy[1], 2.4)) for a, l in zip(lamput, jarj)])
    f = tarina(o, os, .022)
    o.kamera(lambda t, i: kuvakulma(t, i, f, h), 2.8, lambda t, i: h.P["spine01"][i])


def otos_20(o):
    """isku_2 ja vastaiskut: lyönti jokaisella vastaiskulla."""
    b = [tahti(x) for x in (102.5, 103.5, 104.5, 105.5)]
    isk = [(T("isku_2") + .03, 5.61, "R", .8), (b[0], 6.53, "R", 1.0), (b[1], 8.40, "R", 1.15)]
    isk = [q for q in isk if q[0] < o.t1 - .1]
    def kk(t, i, f, h):
        a = S(t, o.t0, o.t1)
        return np.array([2.15 - .35 * a, -1.75 + .2 * a, 1.02 + f(t)]), np.array([.0, -.55, 1.34 + f(t) * .4]), 30
    _iskusarja(o, isk, kk)


def otos_21(o):
    """kolme_aksenttia ja jankutus: toiselta puolelta, kiinni kasvoissa."""
    b = [tahti(x) for x in (104.5, 105.5, 106.5, 107.5)]
    b = [x for x in b if o.t0 + .15 < x < o.t1 - .1]
    lah = [(18.53, "R"), (20.93, "R"), (23.44, "R"), (25.68, "R")]
    isk = [(t, a, k, 1.0) for t, (a, k) in zip(b, lah)]
    def kk(t, i, f, h):
        a = S(t, o.t0, o.t1)
        return np.array([-1.35 + .1 * a, -.70 - .25 * a, 1.50 + f(t)]), np.array([.02, -.85, 1.47 + f(t) * .4]), 38
    _iskusarja(o, isk, kk, siemen=3)


def otos_22(o):
    """viisi_iskua: kaukaa; jokaisella iskulla särkyy lamppu, pimeys lähestyy."""
    b = [T("viisi_iskua") + i * (tahti(110) - tahti(108.5)) / 3 for i in range(5)]
    b = [x for x in b if x < o.t1]
    lah = [(5.61, "R"), (6.53, "R"), (8.40, "R")]
    isk = [(b[0], 5.61, "R", 1.0), (b[2], 6.53, "R", 1.1)] + ([(b[4], 8.40, "R", 1.3)] if len(b) > 4 else [])
    def kk(t, i, f, h):
        a = S(t, o.t0, o.t1)
        return np.array([-1.9 + .4 * a, -7.6 + 1.0 * a, 1.25 + f(t)]), np.array([.35, 1, 1.35 + f(t) * .5]), 27
    _iskusarja(o, isk, kk, lamput=b, siemen=4)


def otos_23(o):
    """valike: istuu pilaria vasten; yksi lamppu heiluu, valo käy hänen ylitseen kerran tahdissa."""
    h = H.Ihminen("aikuinen", 1)
    e = M.Esitys(h.luut, "82_05", [(o.t0, 6.0), (o.t1, 6.0 + (o.t1 - o.t0) * .55)], o.t, lukitse=False)
    P = e.P()
    d = P["spine01"][0] - P["root"][0]
    f0 = e.G["spine05"][0] @ np.array([0, 0, 1.0])
    a = math.atan2(f0[0], f0[2])
    R = M.Ry(np.array(-a + .12))
    for l in e.G:
        e.G[l] = R @ e.G[l]
    e.L = e.L @ R.T
    P = e.P()
    e.L += np.array([-P["root"][0, 0] + .02, 0, .23 + .24 - P["root"][0, 2]])
    e.katso(np.array([.1, 0, 1.6]), .35)
    h.esita(e, o.ruudut, kourat=.35)
    h.saada("polya", .48)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hapea": .9, "suru": .4})
    hk = Q.Halkeamat(-.6, .6, 0, 2.8, 0, 1, .0016, 4)
    for q in ((0, 1.35), (.08, 1.5), (-.07, 1.2)):
        hk.isku(*q, 0, 9, .8, .013, 99, haaroja=.35, rengas=3)
    ll, m, usva, _ = halli(o, hk)
    _aika("Pilari", 2)
    for l in ll:
        l.saada(.0 if abs(l.xy[1]) < 14 else .5)
    lohkarekasa(o, (0, -.8), 240)
    leiju(o, (0, -1.0, 1.0), (2.4, 2.2, 1.1), 1100)
    js = tahti(112) - tahti(111)
    m2 = Q.m_yks("Riippu", (.1, .1, .1), .5, .5)
    emp = bpy.data.objects.new("Heiluri", None)
    o.s.collection.objects.link(emp)
    emp.location = (.35, -1.9, 2.70)
    lam = Q.Lamppu("heiluva", (0, 0, -.75), (1.2, .09, .06), (.80, 1.0, .92), 95, 16)
    osat = [lam.pinta, lam.o, Q.laatikot("hkuori", [(0, 0, -.69)], [(1.3, .16, .06)], m2), Q.laatikot("hjohto", [(.5, 0, -.35), (-.5, 0, -.35)], [(.008, .008, .70)] * 2, m2)]
    for q in osat:
        q.parent = emp
    sam = T("valike_katko")
    def heilu(t, i):
        k = .42 * math.exp(-(t - o.t0) * .12) * math.cos(2 * math.pi * (t - T("valike_syke")) / js / 1.0)
        emp.rotation_euler = (k, k * .25, 0)
        lam.saada((.85 + .15 * math.sin(t * 40)) * (1 - S(t, sam - .15, sam)))
    o.joka(heilu)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return np.array([-1.0 + .25 * a, -3.9 + .8 * a, .62]), np.array([.05, -.4, .72]), 36
    o.kamera(kam, 2.6, lambda t, i: h.P["head"][i])


def otos_24(o):
    """isku_3: vielä yksi purkaus; pilari murtuu."""
    h = H.Ihminen("aikuinen", 1)
    b = [T("isku_3") + .03, tahti(115.5), tahti(116.5)]
    e, os = lyo(o, h, [(b[0], 18.53, "R", 1.4), (b[1] + .0, 19.35, "R", 0.0)][:1], jalkeen=[(.10, .10), (.9, .5), (2.9, 2.0)])
    os = [(t, x, z, v) for t, x, z, v in os] + [(b[1], .02, 1.75, 1.2), (b[2], -.03, 1.05, 1.5)]
    h.esita(e, o.ruudut, kourat=1.0)
    h.saada("polya", .48)
    h.ilmeile(o.ruudut, o.t, lambda t: {"huuto": 1 - S(t, b[1], b[1] + .8), "viha": S(t, b[1], b[1] + .6)}, raapays=False)
    hk = polta(o, os, siemen=5, rako=2.4)
    ll, m, usva, _ = halli(o, hk)
    jaljet(o, os, siemen=5, maara=2.6)
    for l in ll:
        l.saada(.0 if abs(l.xy[1]) < 3 else .8)
    N.valo(o.s, (2.0, 2.4, 2.3), (0, -.6, 1.4), 420, .5, (1.0, .55, .26))
    N.valo(o.s, (-2.2, -2.2, 2.4), (0, -.6, 1.4), 110, .6, (.80, 1.0, .94))
    f = tarina(o, os, .04)
    def kam(t, i):
        a = S(t, o.t0, o.t1)
        return np.array([-2.5 - .3 * a, -2.3 - .5 * a, .55 + f(t)]), np.array([.0, -.35, 1.45 + f(t) * .5]), 26
    o.kamera(kam, 3.5, lambda t, i: np.array([-.1, -.5, 1.4]))


def otos_25(o):
    """fis_huokaukset: istuu kasvot käsissä; huokaukset näkyvät hartioissa."""
    h = H.Ihminen("aikuinen", 1)
    e = M.Esitys(h.luut, "22_03", [(o.t0, 2.5), (o.t1, 2.5 + (o.t1 - o.t0) * .5)], o.t, lukitse=False)
    f0 = e.G["spine05"][0] @ np.array([0, 0, 1.0])
    R = M.Ry(np.array(-math.atan2(f0[0], f0[2]) + .35))
    for l in e.G:
        e.G[l] = R @ e.G[l]
    e.L = e.L @ R.T
    P = e.P()
    e.L += np.array([-P["root"][0, 0], 0, 1.05 - P["root"][0, 2]])
    P = e.P()
    ax = R @ np.array([1.0, 0, 0])
    b = [tahti(x) for x in range(117, 123)]
    hen = sum(np.exp(-((o.t - x - .35) / .38) ** 2) for x in b)
    nojaa = M.kierto_akselista(np.tile(ax, (e.n, 1)), .30 + .055 * hen)
    e.kaanna({"spine03": .5, "spine02": .8, "spine01": 1.0, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.1, "neck02": 1.2, "neck03": 1.3, "head": 1.4, "eye.L": 1.4, "eye.R": 1.4}, nojaa)
    P = e.P()
    ed = R @ np.array([0, 0, 1.0])
    for p, sg in (("L", 1), ("R", -1)):
        kas = P["head"] + np.einsum("nij,j->ni", e.G["head"], np.array([sg * .062, .015, .150]))
        e.kasi(p, kas, 1.0, kyynar=R @ np.array([sg * .35, -1, .25]), kammen=(R @ np.array([-sg * .12, .97, -.22]), R @ np.array([-sg * .25, .1, -1.0])))
    h.esita(e, o.ruudut, kourat=.22)
    h.saada("polya", .48)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": 1.0, "kiinni": .8}, raapays=False)
    z0 = float(h.P["root"][0, 2]) - .13
    ll, m, usva, _ = halli(o, None, pilari=(.6, .6))
    Q.laatikot("koroke", [(0, -1.02, z0 / 2)], [(1.5, .46, z0)], Q.m_pinta("Koroke", "brushed_concrete", 1.2, kirkkaus=.6, usva=usva), viiste=.015)
    for l in ll:
        l.saada(.0 if abs(l.xy[1]) < 9 else .55)
    lohkarekasa(o, (.4, -1.6), 220)
    leiju(o, (0, -1.6, 1.0), (2.4, 2.0, 1.1), 1200)
    v = N.valo(o.s, (1.5, .9, 2.5), (0, -1.1, .9), 300, .35, (1.0, .62, .32))
    N.valo(o.s, (-2.6, -2.6, 2.0), (0, -1.0, .8), 34, 1.2, (.55, .75, 1.0))
    p = h.P["spine01"].mean(0)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return np.array([-1.25 + .55 * a, -4.0 + .85 * a, .92]), p + np.array([.0, 0, -.18 + .06 * a]), 44
    o.kamera(kam, 2.2, lambda t, i: h.P["spine01"][i])


def otos_26(o):
    """kasvu_h: nousee ja kävelee ramppia valoa kohti; valo kasvaa musiikin mukana."""
    h = H.Ihminen("aikuinen", 1)
    e = kavele(h, o, 14.0, (0.0, -6.5), math.pi)
    h.esita(e, o.ruudut, kourat=lambda t: .35 + .55 * S(t, o.t0, o.t1))
    h.saada("polya", .38)
    ll, m, usva, _ = halli(o, None, pilari=(2.5, 2.0))
    for l in ll:
        l.saada(.0 if l.xy[1] < 8 else .25)
    # aukko päässä: kaupungin yö ja vastavalo
    pm = Q.m_valo("Aukko", (1.0, .46, .17), 2.0)
    Q.laatikot("aukko", [(0, 17.5, 1.35)], [(4.7, .1, 2.7)], pm)
    v = N.valo(o.s, (0, 17.2, 1.5), (0, 0, 1.0), 900, 3.6, (1.0, .50, .20))
    v2 = N.valo(o.s, (0, -12, 2.4), (0, 0, 1.2), 26, 2.0, (.5, .7, 1.0))
    leiju(o, (0, 5, 1.2), (3, 9, 1.3), 2200)
    def valo(t, i):
        k = .25 + 1.05 * S(t, o.t0, o.t1) + .55 * S(t, T("kasvu_fis"), o.t1)
        v.data.energy = 1500 * k
        pm.node_tree.nodes["teho"].outputs[0].default_value = 2.6 * k
    o.joka(valo)
    k = o.sile(h.P["spine03"], .8)
    def kam(t, i):
        a = S(t, o.t0 - .5, o.t1 + .5)
        return np.array([-.55 + .45 * a, k[i, 1] - 3.6 + .9 * a, .62 + .25 * a]), np.array([.05, k[i, 1] + 6, 1.35]), 30
    o.kamera(kam, 3.2, lambda t, i: h.P["spine01"][i])


def otos_27(o):
    """huippu_tutti, pasuunat, H_sekstolit: katolla suurena; laatta halkeaa säteinä hänen altaan."""
    h = H.Ihminen("aikuinen", 1)
    tp, ts = T("pasuunat"), T("H_sekstolit")
    e = kavele(h, o, 14.0, (0, 2.2), 0.0)
    seis = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .6)], o.t, suunta=0.0)
    i0 = int((tp - o.t0) * N.FPS)
    P, P2 = e.P(), seis.P()
    seis.L[:, [0, 2]] += e.L[i0, [0, 2]] - seis.L[i0, [0, 2]]
    e.sekoita_asentoon(seis, S(o.t, tp - .45, tp + .35))
    x0, y0 = e.L[-1, 0], -e.L[-1, 2]
    # rinta aukeaa, pää nousee, kädet irti kyljistä
    n1 = S(o.t, tp - .1, tp + 1.0)
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .8, "neck03": .8, "head": .8}, M.kierto_akselista(np.tile([1.0, 0, 0], (e.n, 1)), -.16 * n1))
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):
        e.kasi(p, P[f"upperarm01.{p}"] + np.array([sg * .30, -.47, .06]), .9 * n1, kyynar=(sg * .5, 0, -.8))
    e.katse(mh(x0, -30, 3.2), 1.0)
    h.esita(e, o.ruudut, kourat=lambda t: .3 + .65 * S(t, tp - .3, tp + .1))
    h.saada("polya", .30)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": 1.2, "viha": .35 + .45 * S(t, ts, ts + .3)})
    hk = Q.Halkeamat(-9, 9, -11, 7, o.t0 - 1, o.t1 + 1, .0040, 11)
    hk.isku(x0, y0, tp, 15, 5.5, .036, 7.5, haaroja=.34, rengas=4)
    b = [ts + (T("H_sekstolit", True) - ts) * q for q in np.linspace(0, 1, 9)[:-1]]
    r = np.random.default_rng(3)
    for t in b:
        a = r.uniform(0, 6.28)
        hk.isku(x0 + 2.2 * math.cos(a), y0 + 2.2 * math.sin(a), t, 6, 2.6, .024, 10, haaroja=.3)
    katto(o, hk, 1.0)
    o.joka(lambda t, i: _aika("Katto", t))
    m = Q.m_pinta("Laatta", "rough_concrete", .9, kirkkaus=.6)
    loh = Q.Lohkareet("lohkareet", m, 6)
    loh.isku(tp, (x0, y0, .04), (0, 0, 1), 260, 1.9, .017, .9, ala=.45)
    for t in b:
        a = r.uniform(0, 6.28)
        loh.isku(t, (x0 + 1.3 * math.cos(a), y0 + 1.3 * math.sin(a), .03), (0, 0, 1), 70, 2.1, .013, .9, ala=.35)
    loh.valmis()
    o.joka(lambda t, i: loh.paivita(t))
    pil = [(tp, Q.polypilvi("pk", (x0, y0, .25), 2.2)), (ts, Q.polypilvi("pk2", (x0, y0 + .3, .5), 2.8))]
    o.joka(lambda t, i: [f(t - a, 1.2, 1.1) for a, f in pil])
    tuuli(o, h, 1.6)
    N.valo(o.s, (x0 - 3.2, y0 - 4.5, 2.2), (x0, y0, 1.3), 260, 1.4, (.62, .74, 1.0))
    v = N.valo(o.s, (x0 + 2.4, y0 + 4.2, 1.6), (x0, y0, 1.2), 700, 1.0, (1.0, .42, .16))
    o.joka(lambda t, i: setattr(v.data, "energy", 700 + 1300 * S(t, tp - .1, tp + .15) + 500 * S(t, ts, ts + .1) * (.6 + .4 * math.sin(t * 58))))
    f = lambda t: .05 * math.exp(-max(t - tp, 0) * 6) * math.sin((t - tp) * 48) * (t >= tp) + .010 * S(t, ts, ts + .1) * math.sin(t * 61)
    def kam(t, i):
        a = S(t, o.t0 - .3, o.t1 + .6)
        k = -.55 + .95 * a
        d = 3.9 - .7 * S(t, tp - .5, tp + 1.5) + 1.3 * S(t, ts - .2, o.t1)
        return np.array([x0 + d * math.sin(k), y0 - d * math.cos(k), .26 + .10 * a + f(t)]), np.array([x0, y0, 1.22 + f(t) * .4]), 28
    o.kamera(kam, 5.0, lambda t, i: h.P["spine01"][i])


# ---------- yhteisiä pikkuasioita ----------

def _aika(mat, t):
    m = bpy.data.materials.get(mat)
    if m and "aika" in m.node_tree.nodes:
        m.node_tree.nodes["aika"].outputs[0].default_value = float(t)


def himmenna(o, a, b, x0, x1):
    """Koko kuvan valoisuus (kameran valotus) hetkestä a hetkeen b."""
    def f(t, i):
        k = x0 + (x1 - x0) * float(S(t, a, b))
        o.s.view_settings.exposure = 0 if k > .999 else max(-14, math.log2(max(k, 1e-4)))
    o.joka(f)


def lisaa(o, tal, a, b):
    """Ikkunoita syttyy hetkestä a hetkeen b."""
    r = np.random.default_rng(9)
    for q in tal:
        n = len(q.lit) // 4
        pim = [i for i in range(n) if q.lit[4 * i] == 0]
        r.shuffle(pim)
        q._syt = [(a + (b - a) * (j / max(1, len(pim))) ** .7, i, r.uniform(.5, 1.2)) for j, i in enumerate(pim[:int(len(pim) * .75)])]
    def f(t, i):
        for q in tal:
            q.valaise({i_: k * float(S(t, x, x + .15)) for x, i_, k in q._syt if t > x})
    o.joka(f)


def askelmurut(o, ask, n, koko):
    loh = Q.Lohkareet("askelmurut", N.aine("Asfalttimuru", (.05, .05, .055), .8), 3)
    for t, x, y in ask:
        loh.isku(t, (x, y, .02), (0, 0, 1), n, 1.0, koko, 1.0, ala=.14)
    loh.valmis()
    o.joka(lambda t, i: loh.paivita(t))


def leiju(o, keski, ala, n):
    """Ilmassa leijuva hieno pöly, joka näkyy vastavalossa."""
    r = np.random.default_rng(5)
    p0 = np.asarray(keski) + r.uniform(-1, 1, (n, 3)) * np.asarray(ala)
    me = bpy.data.meshes.new("leiju")
    me.vertices.add(n)
    a = me.attributes.new("koko", "FLOAT", "POINT")
    a.data.foreach_set("value", (.0011 * r.lognormal(0, .5, n)).astype(np.float32))
    ob = bpy.data.objects.new("leiju", me)
    o.s.collection.objects.link(ob)
    import pinta as PP
    PP.pallot(ob, N.aine("Leijupoly", (.75, .72, .68), .9))
    f = r.uniform(0, 6.28, (n, 3))
    def paiv(t, i):
        p = p0 + np.stack([.10 * np.sin(t * .31 + f[:, 0]), .10 * np.cos(t * .27 + f[:, 1]), .06 * np.sin(t * .22 + f[:, 2]) - .035 * (t - o.t0)], 1)
        p[:, 2] = np.maximum(p[:, 2], .01)
        me.vertices.foreach_set("co", p.astype(np.float32).ravel())
        me.update()
    o.joka(paiv)


def lohkarekasa(o, xy, n):
    """Lattialle jo pudonneita lohkareita."""
    loh = Q.Lohkareet("kasa", Q.m_pinta("Kasa", "brushed_concrete", .7, (.95, 1, 1), .7), 8)
    loh.isku(-10.0, (xy[0], xy[1], .4), (0, -.3, 0), n, .9, .018, 1.0, ala=.30)
    loh.isku(-10.0, (xy[0], xy[1], .4), (0, -.3, 0), n * 2, 1.3, .0055, 1.0, ala=.40)
    loh.valmis()
    loh.paivita(0)


def kipinat(o, tap):
    """Särkyvä putki: kipinäsuihku ja lasinsirut."""
    import pinta as PP
    m, s, ul = Q.uusi("Kipina")
    v, l = s.attr("voima", "Fac"), s.attr("leik", "Fac")
    e = s.m("MULTIPLY", s.m("MULTIPLY", s.m("POWER", v, 1.3), s.m("SUBTRACT", 1, s.m("MULTIPLY", l, l), raja=True)), 60)
    s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": (1.0, .62, .28), "Strength": e})}).outputs[0], ul.inputs[0])
    k = PP.Kipinat("kipinat", m, "nauha", 3)
    r = np.random.default_rng(4)
    for t, p in tap:
        q = np.asarray(p) + np.stack([r.uniform(-.7, .7, 260), r.normal(0, .03, 260), np.zeros(260)], 1)
        k.lisaa(t, q, r.normal(0, 1.5, (260, 3)) + [0, 0, -.4], 1.3, .006, .8, 9.0)
    k.valmis()
    o.joka(lambda t, i: k.paivita(t, o.kP[i]))
    return k


def tuuli(o, h, voima=1.0):
    """Tuuli hiuksissa: hiusluihin lisätään puuskainen kierto."""
    a = h.arm.animation_data.action
    from mathutils import Quaternion
    for t_, w in ((1, .10), (2, .20), (3, .30)):
        polku = f'pose.bones["hius{t_}"].rotation_quaternion'
        fc = [a.fcurves.find(polku, index=i) for i in range(4)]
        if not all(fc):
            continue
        n = len(o.ruudut)
        kv = np.empty((n, 4))
        for i, f in enumerate(fc):
            co = np.empty(n * 2)
            f.keyframe_points.foreach_get("co", co)
            kv[:, i] = co[1::2]
        R = h.hius_lepo
        for i, t in enumerate(o.t):
            p = voima * w * (.65 + .5 * math.sin(t * 1.7 + t_ * .5) + .35 * math.sin(t * 4.3 + t_ * .8) + .2 * math.sin(t * 9.1 + t_))
            ax = R.T @ np.array([.35, 1.0, .0]) / np.linalg.norm([.35, 1.0, 0])
            kv[i] = Quaternion(tuple(ax), p) @ Quaternion(kv[i])
        for i, f in enumerate(fc):
            co = np.empty(n * 2)
            co[0::2], co[1::2] = o.ruudut, kv[:, i]
            f.keyframe_points.foreach_set("co", co)
            f.update()


# (tunnus, alkuankkuri tai aika, rakentaja). Otos kestää seuraavan alkuun.
LISTA = [
    ("01", 0.0, otos_01), ("02", T("teema_klarinetti"), otos_02), ("03", T("teema_oboet"), otos_03), ("04", T("puhallinpaisutus"), otos_04),
    ("05", T("A_jouset"), otos_05), ("06", T("A_syoksy"), otos_06), ("07", T("basso_askeltaa"), otos_07), ("08", T("huippu_nousu"), otos_08),
    ("09", T("huippu_laskee"), otos_09), ("10", T("silta_patarumpu"), otos_10), ("11", T("silta_basso"), otos_11), ("12", T("pysahdys_1"), otos_12),
    ("13", T("torvi"), otos_13), ("14", T("torvi_huippu"), otos_14), ("15", T("torvi_painot"), otos_15), ("16", T("pysahdys_2"), otos_16),
    ("17", T("isku_h"), otos_17), ("18", T("viulut_syoksy"), otos_18), ("19", T("kaiku_torvesta"), otos_19), ("20", T("isku_2"), otos_20),
    ("21", tahti(104) - .12, otos_21), ("22", T("viisi_iskua") - .15, otos_22), ("23", tahti(110), otos_23), ("24", T("isku_3"), otos_24),
    ("25", T("fis_huokaukset"), otos_25), ("26", T("kasvu_h"), otos_26), ("27", T("huippu_tutti"), otos_27),
]
LOPPU = T("triangeli_1")


def otokset():
    """[(tunnus, t0, t1, fn)]: rajat pyöristetty ruutuihin, jotta leikkaus on täsmälleen iskulla eikä ruutuja puutu."""
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
