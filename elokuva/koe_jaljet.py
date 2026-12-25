"""Koe: jalanjäljet pihan lumessa (jaljet.py). ELOKUVA=koe_jaljet. j1 = läheltä matalasta kulmasta, j2 = pihakuva, j3 = ylhäältä, j4 = rappusten juuri, j5 = kenkä kuopassa; r = ei puuteria (lumipeite=False), 0 = ilman jälkiä."""
import math
import time

import numpy as np

import harju_maa as HM
import koti as KT
import kooda as KD
import kotipiha as KO
import jaljet as JA
import liike as M
import nayttamo as N

REITTI = [(.15, -1.9), (.45, -3.2), (.75, -4.4), (.4, -6.5), (-.3, -9.5), (-1.0, -12.6)]
REITTI_LUMI = [(-1.6, -3.2), (-2.3, -4.6), (-2.6, -6.5), (-2.9, -9.5), (-3.2, -12.6)]          # paikka, jossa on lunta ilman puuteriakin


def nayttamo(o, peite=True, jaljet=True, kuu=.42, metsa=False):
    ko = KO.Koti(o, metsa=metsa, jarvi=False, iskut=KD.iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=peite, kuu=kuu, valotus=1.05)
    ra = REITTI if peite else REITTI_LUMI
    jl = None
    if jaljet:
        t = time.time()
        jl = JA.Jaljet(o, ko.maa, JA.jaljet_polusta(ra))
        jl.paivita(o.t0, 0)
        M.VIESTIT.append(f"jälkiä {len(jl.K)}, syvyys {min(jl.syv):.3f}-{max(jl.syv):.3f}, kärkiä {[len(p.x) for p in jl.paikat]}, aika {time.time() - t:.2f} s")
    return ko, jl, ra


def _piste(jl, y):
    return np.array(min(jl.K, key=lambda q: abs(q[1] - y))[:2])


def lahelta(peite, y=-5.2):
    def f(o):
        ko, jl, ra = nayttamo(o, peite)
        p = _piste(jl, y)
        z = float(jl.pinta(*p))
        k = np.array([p[0] + .55, p[1] - 1.35, z + .42])
        o.kamera(lambda t, i: (k, np.array([p[0], p[1] + .12, z]), 35), None, keinu=0)
    return f


def piha(peite, jaljet=True, metsa=True):
    def f(o):
        nayttamo(o, peite, jaljet, metsa=metsa)
        a, b, fl = KO.PIHA
        o.kamera(lambda t, i: (a, b, fl), None, keinu=0)
    return f


def ylhaalta(peite):
    def f(o):
        ko, jl, ra = nayttamo(o, peite)
        p = _piste(jl, -5.2)
        o.kamera(lambda t, i: (np.array([p[0] + .1, p[1] - .5, 1.9]), np.array([p[0], p[1] + .05, 0]), 40), None, keinu=0)
    return f


def portailta(o):
    nayttamo(o, True)
    o.kamera(lambda t, i: (np.array([-.10, -.30, 2.74]), np.array([.22, -6.6, .30]), 24), None, keinu=0)


def kenka(o):
    """Hän kävelee pihalle: kenkä painuu kuoppaan, jonka se itse tekee."""
    import demo as DE
    import tunturi as TU
    ko, _, ra = nayttamo(o, True, False)
    lm = JA.Lumimaa(o, ko.maa)
    h = KO.mies(o, 1)
    e = TU.maahan(M.Kavely(h.luut, "104_02", [o.t0 - 1.5 + .62 * k for k in range(12)], o.t, suunta=0.0, paikka=(.5, 3.4), kumara=.1, siemen=3, askelia=4, pituus=.80), lm, vara=0)
    DE.nayttele(o, h, e, .1, kangas=False)
    K = JA.jaljet_hahmosta(o, h)
    jl = JA.Jaljet(o, lm, K + JA.jaljet_polusta([(.3, -1.9), (.5, -3.2)]))
    M.VIESTIT.append("K " + " ".join(f"{q[5]}({q[0]:.2f},{q[1]:.2f} su {math.degrees(q[2]):.0f} t {q[3] - o.t0:.2f}..{q[4] - o.t0:.2f} syv {s:.3f})" for q, s in zip(jl.K, jl.syv)))
    for q in jl.K:                                                                         # kuinka kaukana kengän pohja on kuopan pohjasta keskellä tukivaihetta
        if q[3] > o.t0:
            i = min(int((.6 * q[3] + .4 * min(q[4], o.t1) - o.t0) * N.FPS), o.n)
            a, b = h.P[f"foot.{q[5]}"][i], h.P[f"toe2-1.{q[5]}"][i]
            M.VIESTIT.append(f"kenkä {q[5]} {i}: varvas {b[2] - .0302 - .0025 - float(lm(b[0], b[1])):+.3f} nilkka {a[2] - .0723 - .0025 - float(lm(a[0], a[1])):+.3f}")
    q = min((q for q in jl.K if q[3] > o.t0), key=lambda q: q[3])
    z = float(jl.pinta(q[0], q[1]))
    o.kamera(lambda t, i: (np.array([q[0] + 1.25, q[1] - .75, z + .40]), np.array([q[0], q[1], z + .05]), 40), None, keinu=0)


def kaista(o):
    nayttamo(o, True, kuu=.13)
    KD.varjovalo(o, 30000)
    o.kamera(lambda t, i: (np.array([-.10, -.30, 2.74]), np.array([.22, -6.6, .30]), 24), None, keinu=0)


def luisuu(o):
    """Katon lumi putoaa vanhojen jälkien päälle: jäljet laskevat uuteen pintaan eikä verkko hajoa."""
    ko = KO.Koti(o, metsa=False, jarvi=False, iskut=KD.iskut_oveen(), railon_valo=0.0, luisu=o.t0, kuu=.42, valotus=1.05)
    jl = JA.Jaljet(o, ko.maa, JA.jaljet_polusta([(-1.3, -2.4), (-2.3, -4.6), (-2.6, -6.5)]))
    o.kamera(lambda t, i: (np.array([-1.2, -6.8, 1.5]), np.array([-1.9, -3.4, 0]), 28), None, keinu=0)


def pihan_reuna(o):
    """Reitti pihan verkon yli ympäristön verkkoon: jälki jatkuu sauman yli."""
    ko = KO.Koti(o, metsa=False, jarvi=False, iskut=KD.iskut_oveen(), railon_valo=0.0, murtuu="poissa", lumipeite=True, kuu=.42, valotus=1.05)
    jl = JA.Jaljet(o, ko.maa, JA.jaljet_polusta([(-1.0, -11.0), (-1.3, -16.5)]))
    jl.paivita(o.t0, 0)
    M.VIESTIT.append(f"reuna {[(p.v.ob.name, len(p.x)) for p in jl.paikat]} syvyydet {[round(s, 3) for s in jl.syv]}")
    o.kamera(lambda t, i: (np.array([.3, -18.2, 1.9]), np.array([-1.2, -14.2, -.2]), 24), None, keinu=0)


LISTA = [("j8", pihan_reuna), ("j7", luisuu), ("j5", kenka), ("j6", kaista), ("j1", lahelta(True)), ("j1r", lahelta(False)), ("j2", piha(True)), ("j2r", piha(False)), ("j20", piha(True, False)), ("j3", ylhaalta(True)), ("j3r", ylhaalta(False)), ("j4", portailta)]


def otokset():
    t = KO.T("sointu_3")
    return [(n, t, t + 2.0, f) for n, f in LISTA]
