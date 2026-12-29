"""Poika ja joutsenet tyylikokeen rannalle. Esineen numero kertoo maalarille, mikä pinta on kyseessä."""
import math

import joutsen as JO
import poika as PO


def lisaa_poika(o, R):
    h = PO.poika(o, dict(x=R.HONKA["x"] + .10, y=R.HONKA["y"] + .01, z=R.MAA_Z, r=.335), puoli=1, suunta=.10)
    for q in h.osat:
        q.pass_index = 9 if q.name.endswith("neule") else 10 if q.name.endswith("housut") else 11 if q.name.endswith("hius") else 8
    return h


def lisaa_joutsenet(o, R):
    for n, (x, y, k, s) in enumerate(((4.9, 12.6, 1.30, 1), (7.3, 14.6, 1.25, 4))):
        j = JO.Joutsen(o, lambda t, x=x, y=y, n=n: (x - .25 * (t - o.t0), y + .02 * (t - o.t0), math.pi / 2 - .10 * n), nimi=f"Joutsen{n}", siemen=s, koko=k)
        for q in j.osat[1:]: q.pass_index = 12
