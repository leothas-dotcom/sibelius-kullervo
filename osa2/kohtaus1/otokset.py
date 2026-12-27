"""Kohtaus 1, "Näkikö kukaan?" (EHDOTUS.md 4a): seitsemän otosta. Ajat musiikin sekunteja (tapahtumat.json, viisikot). Liikkeet tallenteista sellaisinaan, ilmeet filmistä.
liike = (tallenne, [(musiikin hetki, tallenteen hetki)...]); suunta = kulkusuunta asteina (90 = oikealle, 180 = järvelle); ilme = [(hetki, filmin pätkä, filmin hetki)]; alkaa = leikkaus, jos otos on renderöity sitä aikaisemmasta.
Leikkausten syyt musiikissa (tapahtumat.json): 8,5 laskeva lause · 11,6 e-mollin varjo · 26,4 laulu aukeaa · 31,3 basson H paisuu toisen kerran · 38,1 basso palaa Fis:iin ja avauksen hankaus sen päälle · 49,0 sointi vajoaa."""
import math

import otokset1 as O

V1, V2 = O.VIISIKOT[1][1], O.VIISIKOT[5][1]                                              # heittojen viisi lyöntiä: 6,6-7,2 ja 42,3-42,9
IRTI = 6.72                                                                              # tallenteessa 111_33 käsi on nopein eli kivi irtoaa
_h = lambda v: v[0] - .335
LAAJA = ((.10, -4.10, 1.22), (.46, .59, .70), 41)
OTOKSET = {
    "1": dict(t=(0.0, 8.4), liike=("111_33", [(0.0, 3.2), (2.6, 3.21), (2.6 + (_h(V1) - 2.6), IRTI), (8.4, IRTI + 8.4 - _h(V1))]), suunta=143, paikka=(-.32, .15), kamera=LAAJA, kourat=(.35, .95), heitto=V1),
    "2": dict(t=(8.4, 11.6), liike=("40_10", [(8.4, 3.0), (12.3, 6.9)]), suunta=112, paikka=(-.22, .10), kamera=((.30, -2.60, 1.22), (.02, .30, 1.00), 60), kourat=.3),
    "3": dict(t=(10.9, 26.4), alkaa=11.6, liike=("113_16", None), suunta=150, paikka=(-.32, .15), kamera=LAAJA, kourat=.3, joutsenet=True),
    "4": dict(t=(26.4, 31.3), liike=("113_16", None), suunta=78, paikka=(-.12, .10), katse=-5, kamera=((.80, -2.95, 1.15), (.78, .30, .90), 46), kourat=.3, joutsenet=True, ilme=[(26.4, "hammastys", 182.2)]),      # sommitelma: Gallen-Kallela, Poika ja varis
    "7": dict(t=(31.3, 38.2), liike=("113_16", None), suunta=66, paikka=(-.12, .10), katse=-7, kamera=((.34, -1.95, 1.17), (.30, .10, 1.05), 60), kourat=.3, joutsenet=True, ilme=[(31.3, "hammastys", 186.6), (31.7, "hymy", 412.35)]),
    "5": dict(t=(38.2, 50.0), liike=("111_33", [(38.2, IRTI - (_h(V2) - 38.2)), (47.3, IRTI + 47.3 - _h(V2)), (50.1, IRTI + 45.3 - _h(V2))]), suunta=143, paikka=(-.32, .15), kamera=LAAJA, kourat=(.35, .95), heitto=V2, joutsenet=True),
    "6": dict(t=(49.0, 53.4), liike=("113_16", None), suunta=58, paikka=(0, 0), kamera=((.10, -2.05, 1.18), (.13, 0.0, 1.085), 82), kourat=.3, ilme=[(49.0, "suru", 601.75)]),
}
MATKAT = (5.2, 7.5, 9.6, 11.4, 12.9)                                                     # kiven hyppyjen matkat (m)


def _kulku(P):
    """Pehmeä rata pisteistä [(t, x, y)]: monotoninen Hermite, suunta kulkusuunnasta."""
    import numpy as np
    T, X = np.array([p[0] for p in P], float), np.array([p[1:] for p in P], float); d = np.gradient(X, T, axis=0)
    def f(t):
        t = min(max(t, T[0]), T[-1]); i = min(int(np.searchsorted(T, t, "right")) - 1, len(T) - 2); h = T[i + 1] - T[i]; u = (t - T[i]) / h; a, b, c, e = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
        return a * X[i] + b * h * d[i] + c * X[i + 1] + e * h * d[i + 1]
    def r(t):
        p, q = f(t - .25), f(t + .25); v = q - p; return (*map(float, f(t)), math.atan2(-v[0], v[1]))
    return r


# emo, poikanen, isä: hiljaisuudessa ne tulevat oikealta, laulussa emo ui aivan hänen eteensä, katsoo ja kääntyy; heiton jälkeen vanhemmat ottavat poikasen väliinsä
JOUTSENET = {
    "3": ([(10.5, 6.6, 13.2), (16, 4.4, 12.4), (20.5, 3.3, 11.0), (23.5, 2.5, 8.4), (26.8, 1.7, 5.6)], [(10.5, 8.0, 13.9), (16, 5.8, 13.1), (20.5, 4.6, 12.0), (23.5, 3.7, 9.8), (26.8, 2.8, 7.2)], [(10.5, 9.6, 13.3), (16, 7.4, 12.7), (20.5, 6.1, 11.7), (23.5, 5.2, 9.7), (26.8, 4.3, 7.4)]),
    "4": ([(26, 2.35, 1.35), (29, 1.50, 1.00), (32, 1.02, .98), (34.2, 1.00, 1.45), (36.2, 1.55, 1.85), (39, 2.9, 2.4)], [(26, 3.65, 1.60), (29, 2.70, 1.30), (32, 2.15, 1.20), (34.2, 2.15, 1.35), (36.2, 2.65, 1.60), (39, 3.95, 1.95)], [(26, 5.1, 2.3), (29, 4.1, 2.2), (32, 3.45, 2.2), (34.2, 3.4, 2.4), (36.2, 3.9, 2.7), (39, 5.2, 3.1)]),
    "5": ([(38, 2.4, 5.6), (42.8, 4.4, 8.6), (44.4, 4.7, 9.4), (47, 5.9, 11.4), (50.5, 9.6, 13.2)], [(38, 1.1, 5.0), (42.8, 3.1, 7.9), (43.7, 3.9, 8.0), (45, 4.8, 8.7), (47, 6.5, 10.2), (50.5, 10.1, 12.0)], [(38, -.3, 4.6), (42.8, 1.6, 7.3), (44.8, 3.4, 7.7), (47, 6.4, 8.9), (50.5, 10.4, 10.7)]),
}


def rata(o, k): return _kulku(JOUTSENET["4" if o == "7" else o][k])


def pomput(o, irti):
    """Viisi hyppyä [(t, x, y)]. Ensimmäinen heitto lähtee vapaalle vedelle, toisen viides hyppy osuu poikasen viereen."""
    v = OTOKSET[o]["heitto"]
    if o == "1": u = math.radians(157); return [(t, irti[0] + math.sin(u) * m, irti[1] - math.cos(u) * m) for t, m in zip(v, MATKAT)]
    x, y, _ = rata("5", 1)(v[-1]); x, y = x - .15, y - .55; m = math.hypot(x - irti[0], y - irti[1]); u = ((x - irti[0]) / m, (y - irti[1]) / m); return [(t, irti[0] + u[0] * m * k, irti[1] + u[1] * m * k) for t, k in zip(v, (.42, .60, .76, .89, 1.0))]


JARJESTYS = "1234756"
