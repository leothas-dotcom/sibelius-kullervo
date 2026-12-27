"""Kohtaus 1, "Leikkikaveri" (0:00-0:53,4): kuusitoista otosta. Suunnittelu 27.12.2026: kolme ohjaajaa (musiikki, tarina, elokuva), liikkeiden haku ja vertailu, tekijän päätös. Ajat musiikin sekunteja (tapahtumat.json).
Yksinäinen poika saa leikkikaverin, joutsenen poikasen, ja on niin onnellinen, että hyppää liian lähelle ja säikäyttää sen pois.
Hän heittää kiven -> niemen takaa tulee joutsenperhe -> hän astelee rannassa ja pysähtyy, ja poikanen tekee saman -> hän hyppii takaisin, ja se seuraa taas -> hän hymyilee -> laulu: hän hyppää veteen, eikä poikanen pelästy
-> hän matkii vuorostaan sitä, kädet siipinä -> hän hyppää aivan sen viereen -> vesi lentää sen päälle, ja se viedään pois -> hän kahlaa perään ja vilkuttaa -> kukaan ei käänny -> hän kääntää järvelle selkänsä.
liike = (tallenne, [(musiikin hetki, tallenteen hetki)...]) tai ("kavely", [askelten hetket]) tai ("seiso", None); suunta asteina (90 = oikealle, 180 = järvelle, 0 = rantaan); paikka = jalkojen paikka hetkellä "ankkuri" (oletus otoksen alku)
katso = [(hetki, kohde)]: kohde (x, y, z) tai joutsenen numero; heijaste = [(hetki, teho)]: auringon heijastus vedestä hänen kasvoilleen kameran alta; poika=False: hän ei ole kuvassa; ajo = rajaus ison taulun yli [(hetki, keskikohta x, y, leveys)] taulun osina."""
import math

import otokset1 as O

V1 = O.VIISIKOT[1][1]                                                                    # viisi lyhyttä ääntä 6,6-7,2 = kiven viisi hyppyä; muille viisikoille ei tehdä mitään (Niko: balanssi)
IRTI = 6.72                                                                              # tallenteessa 111_33 käsi on nopein eli kivi irtoaa
_h = V1[0] - .335
HILJAA = 1.5
NIMI = [("KULLERVO", 74, 128, 26), ("II  Kullervon nuoruus", 25, 196, 5), ("Jean Sibelius, op. 7", 19, 232, 4)]
NIMI_AIKA = (-1.2, .2, 2.6, 3.7)
P1, P2, P3, P4, P5 = (-.32, .15), (1.25, .30), (-.90, .40), (2.47, 1.47), (4.32, 4.40)     # heitto · käveltyään oikealle · hypittyään takaisin · toisen hypyn alastulo · minne hän kahlasi perään
SUURI = ((1.9, -14.5, 5.6), (-1.0, 6.0, 6.3), 25)                                       # sama iso maisema kolmesti: 0:03 yksi poika, 0:26 leikki, 0:51 yksi poika
TAKAA = ((.95, -4.70, 2.15), (.45, 3.5, 1.10), 29)
OTOKSET = {
    "a": dict(t=(-1.5, 5.6), liike=("127_05", [(-1.6, .02), (4.0, .05), (5.7, 1.75)]), suunta=228, paikka=P1, ankkuri=5.55, ruudut=[(0, 90, 30), (90, 171, 2)], kamera=SUURI, kourat=(.35, .95), koko=(1344, 2100), ajo=[(-1.5, .5, .213, 1), (2.15, .5, .213, 1), (5.50, .43, .605, .76), (5.6, .43, .605, .76)]),
    "b": dict(t=(5.6, 8.5), liike=("111_33", [(5.5, IRTI + 5.5 - _h), (8.6, IRTI + 8.6 - _h)]), suunta=150, paikka=P1, kamera=TAKAA, kourat=(.35, .95), heitto=V1),
    "c": dict(t=(8.5, 11.6), liike=("seiso", None), suunta=160, paikka=P1, kamera=((1.6, 5.5, 1.20), (6.35, 26, 1.75), 88), kourat=.3, joutsenet=True, poika=False),
    "d": dict(t=(11.6, 14.4), liike=("seiso", None), suunta=158, paikka=P1, katso=[(11.6, (6.4, 25, .5))], kamera=((1.15, 1.05, 1.13), (-.40, .04, 1.09), 60), heijaste=[(11.6, 30)], kourat=.3, ilme=[(11.6, "hammastys", 182.0)]),
    "e": dict(t=(14.4, 17.5), liike=("16_33", [(14.4, .02), (17.6, 3.2)]), suunta=92, paikka=P1, katso=[(14.4, 1)], kamera=((1.15, -5.9, 2.35), (1.35, 3.6, .80), 30), kourat=.3, joutsenet=True),
    "f": dict(t=(17.5, 20.5), liike=("132_23", [(17.5, 3.4), (20.6, 6.5)]), suunta=268, paikka=P2, katso=[(17.5, 1)], kamera=((.75, -3.9, 1.35), (.65, 3.0, .72), 31), kourat=.3, joutsenet=True),
    "g": dict(t=(20.5, 23.4), liike=("seiso", None), suunta=170, paikka=P3, kamera=((-.80, .65, .46), (-.38, 4.1, .33), 42), kourat=.3, joutsenet=True, poika=False),
    "h": dict(t=(23.4, 26.4), liike=("seiso", None), suunta=168, paikka=P3, katso=[(23.4, (-.58, 1.85, .55))], kamera=((-.58, 1.88, .92), (-.91, .40, 1.09), 74), heijaste=[(23.4, 26), (25.2, 30), (26.2, 62)], kourat=.3, ilme=[(23.4, "hymy", 411.6)]),
    "i": dict(t=(26.4, 29.5), liike=("105_42", [(26.4, .89), (29.6, 4.09)]), suunta=112, paikka=P3, kamera=((1.55, -9.4, 3.55), (.05, 5.0, 2.95), 26), kourat=.3, joutsenet=True, koko=(1248, 832), ajo=[(26.4, .5, .5, 1), (29.5, .545, .56, .80)], roiskeet=[(28.2, 1.5)]),
    "j": dict(t=(29.5, 32.4), liike=("143_36", [(29.5, .4), (32.5, 3.4)]), suunta=100, paikka=(.34, .88), kamera=((6.05, 4.15, .62), (2.72, 1.40, .98), 34), kourat=.15, joutsenet=True, askelroiskeet=True),
    "k": dict(t=(32.4, 35.4), liike=("105_39", [(32.4, .14), (35.5, 3.24)]), suunta=104, paikka=P4, ankkuri=34.3, kamera=((2.80, -2.6, .72), (2.95, 2.6, .72), 32), kourat=.3, joutsenet=True, roiskeet=[(34.1, 1.35)]),
    "l": dict(t=(35.4, 38.1), liike=("seiso", None), suunta=150, paikka=P4, katso=[(35.4, (3.42, 1.95, .35)), (36.2, (5.2, 4.6, .7))], kamera=((3.17, 2.67, .94), (2.48, 1.46, 1.09), 72), heijaste=[(35.4, 58), (38.1, 24)], kourat=.3, ilme=[(35.4, "hymy", 414.0), (36.3, "hammastys", 182.0)]),
    "m": dict(t=(38.1, 41.2), liike=("kavely", [38.1 + .55 * k for k in range(-5, 12)]), suunta=146, paikka=P4, kamera=((2.60, -3.6, 2.10), (3.70, 5.0, 1.0), 29), kourat=.3, joutsenet=True, askelroiskeet=True),
    "n": dict(t=(41.2, 47.3), liike=("16_33", [(41.2, .02), (44.4, 3.22), (47.4, 6.0)]), suunta=148, paikka=P5, ankkuri=45.5, jatko=43.3, kamera=((6.50, 10.3, .50), (4.10, 3.5, .62), 40), kourat=.3, joutsenet=True),
    "o": dict(t=(47.3, 51.3), liike=("113_27", [(47.3, .02), (51.4, 4.1)]), suunta=157, paikka=P5, nollaa=True, katso=[(47.3, (7.6, 14.5, .6)), (49.3, (5.2, 6.6, 0))], kamera=((5.32, 6.85, 1.02), (4.33, 4.40, .93), 62), heijaste=[(47.3, 44), (51.3, 30)], kourat=.2, ilme=[(47.3, "hammastys", 182.0, .15), (49.1, "suru", 601.95)]),
    "p": dict(t=(51.3, 53.4), liike=("82_10", [(51.3, .02), (52.9, .75), (53.5, 1.35)]), suunta=150, paikka=P5, kamera=SUURI, kourat=.3, joutsenet=True, koko=(1344, 2100), ajo=[(51.3, .585, .615, .72), (53.4, .585, .615, .72)]),
}
JARJESTYS = "abcdefghijklmnop"
MATKAT = (3.6, 5.3, 6.7, 7.9, 8.8)                                                       # kiven hyppyjen matkat (m)

# emo, poikanen, isä: [(hetki, x, y)] tai [(hetki, x, y, suunta asteina)]. Laskeva lause on aina joutsenet: ne ilmestyvät 8,5, tulevat luo 20,5, lähtevät 44,2
JOUTSENET = {
    "c": ([(7.3, 7.7, 28.3), (8.5, 6.75, 27.4), (11.6, 4.15, 25.2), (13, 3.2, 24.0)], [(9.0, 8.0, 28.6), (10.2, 7.0, 27.7), (13, 4.6, 25.8), (14, 3.9, 25.0)], [(8.1, 7.9, 28.5), (9.35, 6.9, 27.6), (12.4, 4.3, 25.4), (14, 3.2, 24.0)]),
    "e": ([(14.0, 5.0, 8.8), (17.6, 4.7, 8.4)], [(14.0, 1.55, 5.2, 100), (16.2, 1.60, 5.15, 95), (17.3, 2.85, 5.00, 92), (17.7, 2.95, 5.00, 92)], [(14.0, 6.6, 9.3), (17.6, 6.3, 8.9)]),
    "f": ([(17.4, 4.7, 8.4), (20.6, 4.2, 7.7)], [(17.4, 2.95, 4.95, 92), (19.2, 3.00, 4.90, 100), (19.8, 2.80, 4.55, 220), (20.7, 1.85, 4.20, 262)], [(17.4, 6.3, 8.9), (20.6, 5.8, 8.2)]),
    "g": ([(20.4, 2.0, 7.6), (23.5, 1.3, 5.3)], [(20.4, .15, 4.60, 330), (21.6, -.32, 3.10, 345), (22.4, -.47, 2.45, 352), (23.6, -.50, 2.32, 356)], [(20.4, 3.6, 8.0), (23.5, 2.9, 6.0)]),
    "i": ([(26.3, 1.9, 4.9), (29.6, 3.6, 5.2)], [(26.3, .15, 2.45), (29.6, 2.60, 3.10)], [(26.3, 3.4, 5.4), (29.6, 5.1, 5.7)]),
    "j": ([(29.4, 7.4, 6.6), (32.5, 7.2, 6.0)], [(29.4, 4.37, 3.38, 292), (32.5, 4.30, 3.32, 300)], [(29.4, 8.6, 7.4), (32.5, 8.5, 7.0)]),
    "k": ([(32.3, 5.5, 5.2), (34.1, 5.1, 4.4), (35.5, 4.85, 3.9)], [(32.3, 3.75, 2.55, 325), (33.6, 3.50, 2.00, 300), (34.12, 3.48, 1.98, 292), (34.6, 3.75, 2.25, 130), (35.5, 4.55, 3.05, 138)], [(32.3, 6.9, 5.9), (35.5, 6.3, 5.0)]),
    "m": ([(38.0, 5.4, 6.2), (41.3, 6.3, 9.2)], [(38.0, 4.6, 5.2), (39.8, 5.2, 6.8), (41.3, 5.4, 7.6)], [(38.0, 6.8, 6.5), (41.3, 7.6, 9.3)]),
    "n": ([(41.0, 8.2, 10.1, 290), (43.6, 7.4, 8.8, 270), (45.2, 5.7, 7.85, 265), (46.4, 4.5, 8.1, 200), (47.5, 4.7, 9.4, 150)], [(41.0, 5.32, 8.55, 120), (44.4, 5.47, 8.65, 125), (46.0, 5.32, 9.10, 165), (47.5, 5.52, 10.4, 160)], [(41.0, 9.2, 12.0), (47.5, 8.7, 14.0)]),
    "p": ([(51.2, 6.4, 15.0), (53.5, 7.1, 17.0)], [(51.2, 7.3, 14.7), (53.5, 8.0, 16.7)], [(51.2, 8.2, 15.0), (53.5, 8.9, 17.0)]),
}
# minne lintu katsoo: [(hetki alkaen, kohde)]; "poika" = pojan pää, None = eteen
KATSE = {"c": {0: [(11.0, "poika")]}, "e": {1: [(14.0, "poika")], 0: [(15.0, "poika")]}, "f": {1: [(17.0, "poika")]}, "g": {1: [(20.0, None), (22.3, "poika")]}, "i": {1: [(26.0, "poika")]}, "j": {1: [(29.0, "poika")]}, "k": {1: [(32.0, "poika"), (34.2, None)]},
         "m": {1: [(38.0, None), (40.1, "poika")]}, "n": {1: [(41.0, "poika"), (45.3, None)], 0: [(41.0, None)]}}


def _pchip(X, Y, x):
    """Monotoninen kuutiokäyrä (Fritsch-Carlson): ei ylity pisteiden välissä. Ilman scipyä, koska Blenderissä sitä ei ole."""
    import numpy as np
    X, Y, x = np.asarray(X, float), np.asarray(Y, float), np.clip(x, X[0], X[-1]); h, d = np.diff(X), np.diff(Y) / np.diff(X); m = np.zeros(len(X))
    if len(X) == 2: m[:] = d[0]
    else:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0; m[1:-1][ok] = ((w1 + w2)[ok]) / (w1[ok] / d[:-1][ok] + w2[ok] / d[1:][ok])
        m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(X, x, "right") - 1, 0, len(X) - 2); u = (x - X[i]) / h[i]; return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u * u) * Y[i + 1] + (u ** 3 - u * u) * h[i] * m[i + 1]


def _tasoita(x, s):
    import numpy as np
    r = int(4 * s); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); return np.convolve(np.pad(x, r, mode="edge"), k / k.sum(), "valid")


def _kulku(P):
    """Pehmeä rata. Suunta vauhdista, tai annetuista suunnista (asteet kuten pojalla), jolloin lintu voi pysähtyä eikä koskaan napsahda."""
    import numpy as np
    T = np.array([p[0] for p in P], float); g = np.arange(T[0], T[-1] + .02, .02); x, y = (_tasoita(_pchip(T, [p[i] for p in P], g), 8) for i in (1, 2)); vx, vy = np.gradient(x, .02), np.gradient(y, .02)
    if len(P[0]) > 3: su = _pchip(T, np.unwrap(np.radians([p[3] for p in P])), g); s = np.unwrap(np.arctan2(-np.sin(su), -np.cos(su)))
    else: s = np.unwrap(np.arctan2(-vx, vy)); ok = np.hypot(vx, vy) > .08; s = np.interp(g, g[ok], s[ok]) if ok.any() else s
    s = _tasoita(s, 10); return lambda t: (float(np.interp(t, g, x)), float(np.interp(t, g, y)), float(np.interp(t, g, s)))


_r = {}


def rata(o, k):
    if (o, k) not in _r: _r[o, k] = _kulku(JOUTSENET[o][k])
    return _r[o, k]


def pomput(o, irti):
    """Kiven viisi hyppyä niemeä kohti [(t, x, y)]."""
    u = math.radians(157); return [(t, irti[0] + math.sin(u) * m, irti[1] - math.cos(u) * m) for t, m in zip(V1, MATKAT)]
