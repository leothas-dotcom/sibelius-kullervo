"""Katoamisilmoituksen poika (versio 8, "Tule kotiin"): Kullervo kahdeksanvuotiaana kotipihalla kesällä, kädet levällään niin kuin aikuisena auringonnousussa (y19b). Sama sininen villapaita, sama keltainen tukka.
Yksi pysäytyskuva valmiista kesäkodista (kesa.Kesakoti), asento suoraan liiketallenteesta 113_23. Ilmoituksen paperin tekee elokuva/paperit.py.
Ajo: S=1 P=1280 ELOKUVA=ilmoitus ./elokuva/kokeile.sh ulos.jpg 1280x1280 32 0.5 i1"""
import math

import numpy as np

import alku as AL
import demo as DE
import hahmo as H
import kesa as KE
import liike as M
import nayttamo as N
import talo as TA
from otos import T

H.ASUT["kotipoika"] = dict(H.ASUT["lapsi"], reppu=0, vaatteet=[(q[0], q[1], q[2], q[3], dict(q[4], savy=(.040, .150, .34))) if q[0] == "neule" else q for q in H.ASUT["lapsi"]["vaatteet"]])
keho = lambda p: np.array([p[0], p[2], -p[1]], float)


def i1(o):
    KE.Kesakoti(o, tippa=[], veto=.3, jarvi=False, valotus=1.15, putoava=None)
    h = H.Ihminen("lapsi", 2, asu="kotipoika", nimi="Kullervo")
    pa, su = (.35, -3.35), .12
    e = M.Esitys(h.luut, "113_23", [(o.t0 - 1, 5.5), (o.t1 + 1, 5.52)], o.t, suunta=su, paikka=(pa[0], -pa[1]), rauha=.5)
    e.L[:, 1] += .012
    k = np.array([.62, -7.9, 1.10])
    e.katso(keho(k), .8)
    e.katse(keho(k), 1.0)
    h.esita(e, o.ruudut, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": 1.25, "hellyys": .2})
    p = h.P["head"].mean(0)
    import kotipiha as KP
    import paikat as Q
    from mathutils import Matrix
    n, r = h.P["neck01"].mean(0), h.P["spine02"].mean(0)                                       # kotiavain narussa kaulassa: sama avain kuin aikuisen kämmenellä (koti.p07c)
    a = np.array([r[0], r[1] - .150, r[2] + .015])
    av = KP._avaimen_osat()
    av.matrix_world = Matrix.Translation(tuple(a)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(2.0, 4) if False else Matrix.Translation(tuple(a)) @ Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(1.9, 4)
    u = np.linspace(0, 1, 30)
    for sg in (-1, 1):
        Q.putki("avaimen naru", np.stack([a[0] + sg * .062 * u ** .8, a[1] + .055 * u ** 2, a[2] + .02 + (n[2] + .012 - a[2] - .02) * u], 1), .0028, N.aine("Naru", (.42, .05, .04), .9), 8)
    v = (N.valo(o.s, tuple(p + [-1.8, -2.2, .9]), tuple(p - [0, 0, .2]), 34, 1.0, (1.0, .80, .58)), N.valo(o.s, tuple(p + [2.0, -1.8, .6]), tuple(p - [0, 0, .2]), 14, 1.6, (.75, .85, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    M.VIESTIT.append(f"pää {np.round(p, 3)}")
    o.kamera(lambda t, i: (k, np.array([.28, -2.0, 1.30]), 42), None, keinu=0)


def otokset():
    return [("i1", T("syke") + .02, T("syke") + 2.0, i1)]
