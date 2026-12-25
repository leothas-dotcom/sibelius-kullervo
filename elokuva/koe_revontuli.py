"""Revontulten koekuvat oikeissa otoksissa (ELOKUVA=koe_revontuli): p12, k02, jarvi (ovelta järvelle), zen (suoraan ylös). VANHA_REV=1 = entinen ilme samassa kuvassa."""
import math
import os

import numpy as np

import jarvi as J
import koti as KT
import kooda as KD
import kotipiha as KO

_R = J.Revontulet
J.Revontulet = lambda o, **k: _R(o, **{**k, "taivas": not os.environ.get("VANHA_REV")})


def _jarvelle(o, suunta, kork, mm, teho=2.6, a=(.6, -1.2, KO.LAT + 1.62)):
    KO.Koti(o, iskut=KD.iskut_oveen(), rev=lambda t: teho, kuu=.40, murtuu="poissa", lumipeite=True)
    a = np.array(a)
    d = np.array([math.sin(math.radians(suunta)), math.cos(math.radians(suunta)), math.tan(math.radians(kork))])
    o.kamera(lambda t, i: (a, a + 10 * d, mm), None, keinu=0)


def otokset():
    L = {n: (n, a, b, f) for n, a, b, f in KT.otokset()}
    k = L["k02"]
    return [L["p12"], k, L["k07"], L["k10"], L["k11"], ("jarvi", k[1], k[2], lambda o: _jarvelle(o, 176, 9, 24)), ("jalava", k[1], k[2], lambda o: _jarvelle(o, 200, 14, 18)), ("zen", k[1], k[2], lambda o: _jarvelle(o, 190, 55, 14, a=(-3, -9, 1.6))), ("jsammuu", k[1], k[2], lambda o: _jarvelle(o, 176, 9, 24, 0.0))]
