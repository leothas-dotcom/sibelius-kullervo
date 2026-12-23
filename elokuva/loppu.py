"""Kolme sointua, kolme huokausta ja viimeiset tahdit, 12:05-12:54. Joka soinnulla osa maailmasta palaa kartaksi, kauimmaisesta alkaen; lopuksi jää piste ja reitti."""
import math

import bpy
import numpy as np

import alku as AL
import demo as DE
import digi as DG
import hahmo as H
import huuru as HU
import jarvi as J
import liike as M
import metsa as ME
import nayttamo as N
import saumat as SA
from otos import T
from solmut import S as Solmut

S_ = M.pehmea
SOINNUT, HUOK, TAUOT = ([T(f"{n}_{k}") for k in (1, 2, 3)] for n in ("sointu", "loppuhuokaus", "tauko"))


def _haipyva(m, nimi="hehkuva"):
    """Aine häipyy mustaan: säätö 1 = oikea, 0 = musta."""
    s = Solmut(m.node_tree)
    ul = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    a = ul.inputs[0].links[0].from_socket
    mx = s.n("ShaderNodeMixShader", {0: s.arvo(nimi, 1), 1: s.n("ShaderNodeEmission", {"Color": (.001, .0015, .003), "Strength": 1}), 2: a})
    s.t.links.new(mx.outputs[0], ul.inputs[0])


def _lautalla(o, tarkkuus):
    """Hän yksin lautalla. Ensimmäinen huokaus on kova: koko vartalo antaa periksi. Toinen: hartiat. Kolmas: vain huuru."""
    o.valotus = .55
    h = H.Ihminen("aikuinen", tarkkuus, asu="jaa", nimi="Kullervo")
    su = -.35
    e = M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .30)], o.t, suunta=su, rauha=.7)
    e.L[:, 1] += .06
    alas = sum(w * S_(o.t, t, t + .9) for t, w in zip(HUOK, (.20, .09, .03)))
    nyk = sum(w * S_(o.t, t - .30, t) * np.exp(-np.clip(o.t - t, 0, None) / .5) for t, w in zip(HUOK, (.12, .06, .02)))
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine05": .3, "spine04": .45, "spine03": .6, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.6, "head": 1.8}, M.kierto_akselista(ax, .10 + alas - nyk))
    e.katse(e.P()["head"] + (M.Ry(np.array(su)) @ np.array([.1, -1.3, 2.0])), 1.0)
    DE.nayttele(o, h, e, .2)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .9, "hapea": .4})
    P, d = h.P["oris05"] if "oris05" in h.P else h.P["head"], N.C @ (M.Ry(np.array(su)) @ np.array([0, -.25, 1.0]))
    r = []
    for t, w in zip(HUOK, (1.0, .75, .55)):
        if o.t0 - 3 < t < o.t1:
            p = P[int(np.clip(round((t - o.t0) * N.FPS), 0, len(P) - 1))]
            r += [(t + .05 * j, *(p + d * .05), *(d * (1.1 - .05 * j) * w + [.03 * math.sin(j * 2), 0, .03 * math.cos(j * 3)]), (.05 + .004 * j) * w ** .5, 2.6) for j in range(15)]
    if r:
        ME.PILVEN_VALO = .05
        ME.Pilvet(o, r, tiheys=2.0, vokseli=.025, pyorre=.05, vajoaa=-.06, tuuli=(.05, .02))
    return h


def _seis(o):
    """Oma kello: tauoilla aika seisoo, myös lumi."""
    dt = 1 / 48
    tt = np.arange(o.t0 - 1, o.t1 + 1, dt)
    v = np.ones(len(tt))
    for a, b in zip(TAUOT, SOINNUT[1:] + [T("loppukuvio")]):
        v *= 1 - S_(tt, a, a + .5) * (1 - S_(tt, b - .05, b + .5))
    c = o.t0 + np.cumsum(v) * dt
    return lambda t: float(np.interp(t, tt, c))


def _maailma(o, sateet):
    """Yö, lautat ja Koli; sateet: [(sointu, säde)] = mistä lähtien maailma on karttaa."""
    rev = DE.maailma(o, kajo=.35, teho_rev=.5, kuu=.6, tahdet=2.0)
    la = DE._lautoilla(o, [(T("loppuisku") - 1, (0, 0), .8)] + [(t, (0, 0), w) for t, w in zip(HUOK, (.35, .12, .04))], (), 0, kauko=False)
    DG.KESKUS = (0.0, 0.0)
    kaikki = []
    for n, l in (("Vaara", "maa"), ("Kuusi", "puu"), ("Jaakauko", "vesi"), ("Vesi", "vesi"), ("Lauttajaa", "vesi"), ("Jaansyrja", "vesi")):
        if bpy.data.materials.get(n):
            DG.digitoi(bpy.data.materials[n], l)
            kaikki.append(n)
    bg = next(n for n in o.s.world.node_tree.nodes if n.type == "BACKGROUND")
    teho, kuu = bg.inputs[1].default_value, bpy.data.objects["Kuu"].data

    def paiv(t, i):
        R = 30000.0
        for q, r in sateet:
            R = math.exp(math.log(R) + (math.log(r) - math.log(R)) * S_(t, q - .04, q + 1.9))
        x = S_(math.log(R), math.log(200), math.log(9000))
        bg.inputs[1].default_value = teho * (.05 + .95 * x)
        kuu.energy = .6 * (.35 + .65 * x)
        rev.saada(teho=.5 * x)
        DG.saada(kaikki, rintama=R, aika=t * 1.2, kaynti=1.2, aalto=.55, pisteet=.6, reunahehku=.7 * math.exp(-min(abs(t - q) for q, _ in sateet) / 1.2))
    o.joka(paiv)
    return la


def k06(o):
    """Ensimmäinen sointu ja kova huokaus: kaukaa. Koli ja taivas palaavat kartaksi, hän painuu kokoon, ja lautta keinahtaa."""
    h = _lautalla(o, 1)
    _maailma(o, [(SOINNUT[0], 900), (SOINNUT[1], 130), (SOINNUT[2], 9)])
    v = N.valo(o.s, (3.0, 5.0, 2.6), (0, 0, 1.0), 130, .9, (1.0, .62, .36))
    w = N.valo(o.s, (-2.6, -4.0, 2.8), (0, 0, 1.0), 60, 2.0, (.46, .62, 1.0))
    AL.vain(o, (v, w), h.osat)
    DE._ei_heijastu(o)
    ME.Kiteet(o, (0, -1, 3), (7, 9, 3.6), n=1300, koko=.0062, putoa=.40, tuuli=(.05, 0), varina=.10, aika=_seis(o))
    o.kamera(lambda t, i: (np.array([1.9 - .5 * S_(t, o.t0, o.t1), -9.5 + 1.4 * S_(t, o.t0 - 1, o.t1), 1.7]), np.array([-.6, 14, 2.3]), 28), None, keinu=.2)


def k06b(o):
    """Toinen sointu: läheltä. Hartiat laskevat, järvi hänen takanaan on enää viivoja."""
    h = _lautalla(o, 2)
    _maailma(o, [(SOINNUT[0], 900), (SOINNUT[1], 130), (SOINNUT[2], 9)])
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.5, 1.8, .8]), tuple(c), 48, .9, (1.0, .62, .36)), N.valo(o.s, tuple(c + [-1.4, -1.7, .6]), tuple(c), 20, 1.6, (.46, .62, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.6)
    ME.Kiteet(o, c + [0, .6, .2], (2.4, 3, 1.8), n=700, koko=.0034, putoa=.34, tuuli=(.03, 0), varina=.08, aika=_seis(o))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.55 - .15 * S_(t, o.t0, o.t1), -2.2 + .25 * S_(t, o.t0, o.t1), .05]), k[min(i, len(k) - 1)] + np.array([.10, 0, -.10]), 44), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, -.09, .04]), keinu=.2)


def k06c(o):
    """Kolmas sointu: ylhäältä. Vain hänen lauttansa on enää oikea. Yksi huuru."""
    h = _lautalla(o, 1)
    _maailma(o, [(SOINNUT[0], 900), (SOINNUT[1], 130), (SOINNUT[2], 9)])
    v = N.valo(o.s, (1.6, 2.4, 5.0), (0, 0, .8), 210, .9, (1.0, .70, .46))
    AL.vain(o, (v,), [*h.osat, *[q for q in o.s.objects if q.type == "MESH" and q.data.materials and q.data.materials[0] and q.data.materials[0].name in ("Lauttajaa", "Jaansyrja")]])
    DE._ei_heijastu(o)
    ME.Kiteet(o, (0, 0, 6), (8, 7, 6), n=700, koko=.0075, putoa=.34, tuuli=(.03, 0), varina=.08, aika=_seis(o))

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .3)
        return np.array([.8, -5.0 - 5.0 * a, 7.0 + 21 * a]), np.array([.0, .8, 0]), 30
    o.kamera(kam, None, keinu=.15)


def k07(o):
    """Viimeiset tahdit: vain piste ja reitti, koko matka yhtenä viivana. Reitti sammuu alusta loppuun, viimeisenä piste."""
    o.valotus = .1
    SA.musta(o)
    k = SA.Kartta(o)
    tn1, tn2, tv = T("loppu_nappays_1"), T("loppu_nappays_2"), T("viimeinen")
    k.aseta(1, 0)
    o.joka(lambda t, i: DE._saada(k.m, "teho", 1.1 * (1 - S_(t, tn1, tn2 + 2)) * S_(t, o.t0 - .2, o.t0 + 1.2)))
    r = np.array([(-420, -1900), (-250, -1200), (120, -500), (60, 250), (-380, 700), (-200, 1350), (300, 1750), (520, 1100), (260, 480), (-120, 60), (-520, -420), (-300, -900), (0, -1150)], float)
    s_ = np.linspace(0, len(r) - 1, 1400)
    P = np.column_stack([M.gauss(np.interp(s_, np.arange(len(r)), r[:, j]), 28) for j in (0, 1)])
    P += r[-1] - P[-1]
    # reitti sammuu alusta loppuun kahden näppäyksen aikana
    n = len(P)
    raja = lambda t: float(np.interp(t, [o.t0 + 1.0, tn1, tn2, tv - .3], [-60, n * .10, n * .62, n + 40]))
    SA.Pisteet(o, k, n, lambda t: P, lambda t: 1.0 * S_(np.arange(n) - raja(t), 0, 50), (1.0, .62, .25), 3.2, nimi="Koko reitti")
    pu = lambda t: 1 + .8 * sum(math.exp(-max(t - q, 0) / .35) * (t >= q - .02) for q in (T("loppukuvio"), tn1, tn2, tv))
    SA.Pisteet(o, k, 1, lambda t: P[-1:], lambda t: np.array([4.2 * pu(t) * (1 - S_(t, tv + .9, tv + 3.2))]), (1.0, .84, .62), 26.0, nimi="Hän")

    def kam(t, i):
        a = S_(t, o.t0 - 1, tv + 2)
        return np.array([0, -2350 + 650 * a, 3300 - 1500 * a]), np.array([0, -60 - 1000 * a, 60]), 27
    o.kamera(kam, None, keinu=.05)


LISTA = [("k06", SOINNUT[0], k06), ("k06b", SOINNUT[1], k06b), ("k06c", SOINNUT[2], k06c), ("k07", T("loppukuvio"), k07)]
LOPPU = 774.0 if T("viimeinen") > 774 else T("viimeinen") + 9.5


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
