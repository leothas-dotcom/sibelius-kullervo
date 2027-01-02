"""Leikkauslistojen yhteiset apurit: pohjana julkaistu elokuva otos otokselta, vaihda() muuttaa yhden välin musiikin nimestä toiseen, paalle() lisää tekstin tai valon, savy() muuttaa valoa."""
import sys
from unittest.mock import MagicMock

for _m in ("bpy", "mathutils", "mathutils.noise", "mathutils.bvhtree", "mathutils.kdtree", "bmesh", "bpy_extras", "bpy_extras.object_utils", "gpu", "openvdb", "pyopenvdb"):
    sys.modules.setdefault(_m, MagicMock())                                                     # otoksen ajat lasketaan samoista nimistä kuin renderöidessä, ilman Blenderiä
import numpy as np
from PIL import Image

import leikkaus as K
import leikkaus_kuva as KU
from leikkaus import Pala
from otos import T, tahti

O = K.otokset()
A, B = (lambda n: O[n][0]), (lambda n: O[n][1])
NOLLA = A("t02") if "t02" in O else A("a00")
LISTA = [Pala(a, n) for n, (a, b, _) in O.items() if not n.startswith("t")]
LOPPU = T("viimeinen") + 14.5


def vaihda(a, b, palat):
    """Väli a–b saa uudet palat; sen jälkeen jatkuu se, mitä siinä oli."""
    p = max((q for q in LISTA if q.alku <= b + 1e-6), key=lambda q: q.alku)
    jatko = [] if abs(p.alku - b) < .03 else [Pala(b, p.otos, kohta=(p.alku if p.kohta is None else p.kohta) + (b - p.alku) * p.vauhti, vauhti=p.vauhti, rajaus=None, savy=p.savy, paalle=p.paalle)]
    LISTA[:] = [q for q in LISTA if not (a - .03 <= q.alku < b - .03)] + palat + jatko


def paalle(n, *f):
    for q in LISTA:
        if q.otos == n:
            q.paalle = (*q.paalle, *f)


def savy(n, f):
    for q in LISTA:
        if q.otos == n:
            q.savy = f


def teksti(a, b, rivit, varjo=.55, liuku=.45):
    """Teksti näkyy a–b."""
    return lambda x, t: KU.tekstit(x, rivit, KU.s01(t, a, a + liuku) * (1 - KU.s01(t, b - liuku, b)), varjo)


def kaannos(s, a, b, y=.925):
    return lambda x, t: KU.palkki(x, s, y, KU.s01(t, a, a + .35) * (1 - KU.s01(t, b - .25, b)))


def valo(n, voima=lambda t: 1.0, koko=1.0, juova=1.0):
    """Kodin ikkuna veden takana. Jos pala on rajattu, valo siirtyy kuvan mukana."""
    def f(x, t):
        p = next(q for q in reversed(sorted(LISTA, key=lambda q: q.alku)) if t >= q.alku - 1e-6)
        r = p.rajaus
        if r and isinstance(r[0], (tuple, list)):
            u = np.clip((t - p.alku) / max(p.loppu - p.alku, 1e-6), 0, 1)
            u = u * u * (3 - 2 * u)
            r = tuple(float(a + (b - a) * u) for a, b in zip(*r))
        i = ((p.alku if p.kohta is None else p.kohta) + (t - p.alku) * p.vauhti - A(n)) * K.FPS
        return KU.kodinvalo(x, n, i, voima(t), koko(t) if callable(koko) else koko, r, juova)
    return f
