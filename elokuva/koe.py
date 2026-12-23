"""Pyörän ja ajoasennon koekuvat tyhjällä jäällä (ELOKUVA=koe)."""
import math
import numpy as np
import ajo as A
import hahmo as H
import jarvi as J
import liike as M
import nayttamo as N
import paikat as Q
import pyora as PY


def aja(o, h, tahti=1.3, st=0.0, **k):
    t = o.t
    th = (t - o.t0) * tahti * 2 * np.pi + .4
    s = th * A.R_PYORA * A.VALITYS
    X = np.stack([0 * t, 0 * t, -(s - s[0])], 1)
    m = A.Mitat(h.luut, h.pohja)
    e = A.Ajo(h.luut, t, th, s, X, np.full(len(t), math.pi), seisoo=st, mitat=m, **k)
    print(e.mittaus)
    return e


def _kuva(o, kulma, et, kork, koh, mm=50, st=0.0):
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = aja(o, h, st=st)
    p = PY.Pyora(e.m)
    p.esita(o, e, o.ruudut)
    h.esita(e, o.ruudut, .3)
    J.taivas(koitto=((.95, .45, .20), 1.6), teho=6)
    Q.taso("maa", -60, 60, -60, 60, 0, N.aine("Lumi", (.62, .68, .78), .6))
    N.valo(o.s, (-4, -3, 4), (0, 0, .9), 420, 2.0, (.75, .86, 1.0))
    N.valo(o.s, (4, 3, 2.5), (0, 0, .9), 300, 1.5, (1.0, .70, .42))
    c = lambda i: e.X[i] @ N.C.T
    a = math.radians(kulma)
    o.kamera(lambda t, i: (c(i) + np.array([et * math.cos(a), et * math.sin(a), kork]), c(i) + np.array(koh), mm), None, keinu=0)


def otokset():
    return [("sivu", 0, .8, lambda o: _kuva(o, 0, 4.3, .95, (0, .05, .86))), ("vasen", 0, .8, lambda o: _kuva(o, 180, 4.3, .95, (0, .05, .86))), ("viisto", 0, .8, lambda o: _kuva(o, 48, 3.6, 1.25, (0, .1, .95))),
            ("ote", 0, .8, lambda o: _kuva(o, 65, 1.05, 1.28, (.24, .36, 1.07))), ("poljin", 0, .8, lambda o: _kuva(o, 20, 1.15, .42, (0, -.02, .36))), ("seisoo", 0, .8, lambda o: _kuva(o, 0, 4.3, .95, (0, .05, .95), st=1.0)), ("etu", 0, .8, lambda o: _kuva(o, 90, 3.6, 1.1, (0, 0, .95)))]
