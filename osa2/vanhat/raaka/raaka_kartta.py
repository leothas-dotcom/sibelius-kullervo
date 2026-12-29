"""Raakaversion maailma koko II osalle ilman Blenderiä (29.12.2026): kartta.json yhtenä maastona, vesi heijastuksineen, taivas, yövalot, tuli ja savu, auto, linnut, ruovikko. Kaikki on sama joka kohtauksessa, ja kaikki muuttuva on ajan funktio (tila musiikista): sama hetki näyttää joka kuvassa samalta.
Kuvat ja pojan liikkeet: raaka_otokset.py. Piirto, puut ja kappaleet: raaka.py. Mitat kartan metrejä (+y järvi, -y metsä), värit BGR, valo lineaarinen."""
import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit

J = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(J / "osa2"), str(J / "osa2/musiikki")]
import raaka as R
from cuet import cue

T, LI, K, M, OT = R.T, R.LI, R.LI.K, R.LI.M, R.OT
ZW = -1.15                                                                               # järven pinta
lin = lambda c: (np.asarray(c, float) / 255) ** 2.2
rgb = lambda r, g, b: lin((b, g, r))
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
pisteet = lambda P, t: np.array([np.interp(t, [p[0] for p in P], [p[j] for p in P]) for j in range(1, len(P[0]))])


# ---------- paikat (kartta.json) ----------
LAUTA, MANTY, KIVI, KELO = (.2, -8.0), (2.55, -10.05), (-75.6, 42.0), (-67.7, 16.2)
NUOTIO, TUKKI, PUUKKO, SARKAN_PAA, LAATIKKO, KORI = (-7.5, 82.3), (-6.4, 81.1), (-19.2, 82.4), (-21.4, 83.6), (14.5, -11.5), (-95.9, 51.4)
KOTI, IKKUNA_K = (70.0, -175.0), (69.35, -173.0)
POHJAKUVA = ((-20.45, 80.95, -1.52), (-19.2, 82.4, -2.62), 35)                            # sama kamera joka kerta: 0:38, 3:05, 4:57, 5:28, 5:50, 11:07, 11:14, 13:36
YLHAALTA = ((2.0, 42.0, 38.0), (.2, -8.0, 0.0), 28)                                      # niitty ylhäältä: 1:28, 2:41, 8:41
SARKKA = [(-60, 84), (-53, 92), (-43, 96), (-36, 92), (-30, 88), (-26.5, 87), (-21.4, 83.6)]
TIE = [(-14, 46), (-12.5, 54), (-10, 59.5), (-2, 62), (8, 63), (20, 62), (32, 60), (45, 54), (54, 46), (57, 34), (57, 22), (53, 12), (46, 6), (38, 2.5), (30, 0), (23, -2), (18.5, -5), (18.3, -9), (19, -14), (22, -21), (27, -30), (40, -55)]
KOTIPOLKU = [(14.9, -9.5), (17, -17.5), (26.6, -45), (47, -106), (69, -171)]
METSAPOLKU = [(-21, 72), (-27, 60), (-31, 40), (-31, 15), (-27, -8), (-18, -24), (-9, -25), (0, -12.4), (0, 8), (-2, 46)]
VALLI = ((-6.7, 83.2), (2.2, 94.1))
RUOVIKKO = [(2, 94), (13, 103), (4, 114), (-6, 104)]
_V = [(-1600, 260), (-400, 150), (-220, 150), (-160, 132), (-130, 121), (-112, 117), (-96, 113.5), (-88.2, 111.5), (-82, 107.5), (-77, 103), (-73, 98.2), (-68, 92.2), (-64, 87.2), (-60.6, 83.2), (-60.5, 76), (-60, 70), (-55, 50), (-50, 30), (-46, 10), (-42, 5), (-39, 6), (-36.5, 12), (-36, 25), (-36, 50), (-33, 60), (-29, 67), (-25, 70.5), (-22.7, 72.4), (-18.9, 75.7), (-15, 78.9), (-11.2, 82.1), (-9.3, 84.9), (-7.4, 87.2), (-4.5, 90.2), (-1, 93), (3, 92.6), (8, 95.5), (15, 102.5), (13.5, 110.5), (5, 117), (-5, 119.5), (-15, 118), (-21, 113), (-26, 106), (-29, 101.8), (-32, 103.5), (-33.5, 109), (-32, 117), (-27, 126), (-20, 140), (0, 165), (60, 210), (200, 300), (1600, 420), (1600, 1700), (-1600, 1700)]
_S = [(-1600, 270), (-400, 158), (-220, 157), (-160, 139), (-112, 124), (-90, 119), (-78, 109), (-68, 98.5), (-61.5, 89.2), (-53.5, 94.4), (-43, 98.4), (-35, 94.3), (-29.4, 90.4), (-25.8, 89.2), (-22.3, 86), (-21.6, 83.0), (-21.0, 81.2), (-19.9, 80.55), (-18.4, 80.7), (-16.9, 82.0), (-16.4, 84.5), (-16.5, 90), (-18, 96), (-22, 100.5), (-29, 98.8), (-35, 102.5), (-36.5, 110), (-35, 119), (-30, 129), (-22, 143), (0, 170), (60, 216), (200, 306), (1600, 428), (1600, 1700), (-1600, 1700)]


def _etaisyydet(x0, x1, y0, y1, h):
    """Ruudukko: (etäisyys veteen maalta, etäisyys rantaan vedestä, syvän sisään, särkästä)."""
    n, m = int((x1 - x0) / h) + 1, int((y1 - y0) / h) + 1; p = lambda P: np.round((np.array(P, float) - [x0, y0]) / h * 16).astype(np.int32); D = lambda q: cv2.distanceTransform(q, cv2.DIST_L2, 5) * h
    v, s, k = (np.zeros((m, n), np.uint8) for _ in range(3)); cv2.fillPoly(v, [p(_V)], 1, shift=4); cv2.fillPoly(s, [p(_S)], 1, shift=4); cv2.polylines(k, [p(SARKKA)], False, 1, 1, shift=4); return np.stack([D(1 - v), D(v), D(s), D(1 - k)], -1).astype(np.float32)


@lru_cache(1)
def _ruudut(): return (_etaisyydet(-175, 135, -60, 235, .25), (-175, -60, .25)), (_etaisyydet(-1600, 1600, -1600, 1700, 4.0), (-1600, -1600, 4.0))


@njit(cache=True, fastmath=True)
def _hae(A, B, x, y, a0, a1, ah, b0, b1, bh):
    """Neljä etäisyyttä ruudukoista: tarkka A lähellä, karkea B muualla."""
    n = len(x); Q = np.empty((n, 4))
    for i in range(n):
        ulk = x[i] < -174 or x[i] > 134 or y[i] < -59 or y[i] > 234; G, g0, g1, h = (B, b0, b1, bh) if ulk else (A, a0, a1, ah); u = min(max((x[i] - g0) / h, 0.0), G.shape[1] - 1.001); v = min(max((y[i] - g1) / h, 0.0), G.shape[0] - 1.001); j, k = int(u), int(v); u -= j; v -= k
        for q in range(4): Q[i, q] = (G[k, j, q] * (1 - u) + G[k, j + 1, q] * u) * (1 - v) + (G[k + 1, j, q] * (1 - u) + G[k + 1, j + 1, q] * u) * v
    return Q


def etaisyys(x, y):
    """(maalta veteen, vedestä rantaan, syvän sisään, särkästä) metreinä."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); s = x.shape; (A, (ax, ay, ah)), (B, (bx, by, bh)) = _ruudut(); q = _hae(A, B, x.ravel().copy(), y.ravel().copy(), float(ax), float(ay), ah, float(bx), float(by), bh); return tuple(q[:, i].reshape(s) for i in range(4))


metsasta = lambda x, y: (-5.0 + .588 * np.asarray(x, float) - .809 * np.asarray(y, float), -19.3 + .809 * np.asarray(x, float) + .588 * np.asarray(y, float))      # kohtauksen 2 metsän mitoista kartalle
maella = lambda x, y: (.9703 * (np.asarray(x, float) + 64) + .2419 * (np.asarray(y, float) - 14), -.2419 * (np.asarray(x, float) + 64) + .9703 * (np.asarray(y, float) - 14))
maelta = lambda x, y: (-64 + .9703 * np.asarray(x, float) - .2419 * np.asarray(y, float), 14 + .2419 * np.asarray(x, float) + .9703 * np.asarray(y, float))
alusta = lambda x, y: (-20 + .766 * np.asarray(x, float) - .643 * np.asarray(y, float), 77 + .643 * np.asarray(x, float) + .766 * np.asarray(y, float))      # alun rannan mitoista kartalle
kumpu = lambda x, y: .5 * np.sin(1.1 * x + .7 * y) + .3 * np.sin(2.3 * y - .8 * x + 1.7) + .2 * np.sin(3.1 * x + 2.2 * y + .6)


@njit(cache=True, fastmath=True)
def _viivalle(x, y, P):
    O = np.empty(len(x))
    for i in range(len(x)):
        d = 1e18
        for j in range(len(P) - 1):
            ux, uy = P[j + 1, 0] - P[j, 0], P[j + 1, 1] - P[j, 1]; s = min(1.0, max(0.0, ((x[i] - P[j, 0]) * ux + (y[i] - P[j, 1]) * uy) / (ux * ux + uy * uy + 1e-12))); dx, dy = x[i] - P[j, 0] - s * ux, y[i] - P[j, 1] - s * uy; d = min(d, dx * dx + dy * dy)
        O[i] = math.sqrt(d)
    return O


def viivalle(x, y, P): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return _viivalle(x.ravel().copy(), y.ravel().copy(), np.array(P, float)).reshape(x.shape)


def kor(x, y):
    """Maan ja järven pohjan korkeus. Mäki ja rinne samat kuin kohtauksessa 5, niitty tasainen, ranta ja pohja etäisyyksistä."""
    x, y = np.asarray(x, float), np.asarray(y, float); dm, dv, ds, dk = etaisyys(x, y); a, b = maella(x, y); p = lambda u, k=3.0: np.maximum(u, 0) ** 2 / (np.maximum(u, 0) + k)
    w = ss(2, 7, b); laki = -.17 * p(-b - 2.5) - .05 * p(np.abs(a) - 6) + (.16 * np.sin(.55 * a + .3 * b) * np.sin(.41 * b - .2 * a + 1) + .06 * np.sin(1.3 * a + 1.7 * b)) * np.clip(np.abs(a) / 2.5, .12, 1); rin = -.17 * (p(b, 4.0) - p(b - 98, 4.0)) + .10 * np.sin(.21 * a + .13 * b) * np.sin(.17 * b - .11 * a + 1) + .02 * kumpu(a, b)
    m = 16.3 + laki * (1 - w) + rin * w - .62 * p(a - 13) * (1 - ss(-4, 14, b)); m = m * ss(27, 20, a) - 3 * ss(20, 27, a); niitty = .05 * kumpu(x, y) * np.clip(viivalle(x, y, TIE) / 3 - .5, 0, 1) if x.size < 4e5 else .05 * kumpu(x, y)
    maa = np.minimum(np.maximum(m, niitty), ZW + 1.15 * (1 - np.exp(-dm / 4.5)) + .02 + .95 * np.maximum(dm - 3, 0) ** 1.35 + .02 * kumpu(3 * x, 3 * y))
    sy = np.minimum(.05 * dv + .5 * ss(1.2, 3.6, dv), .62) + 1.08 * ss(0, 1.5, ds) + .06 * np.clip(ds - 3, 0, 60); sy = np.minimum(sy, .12 + .52 * np.maximum(dk - .1, 0) ** 1.25); sy = sy + .012 * np.sin(5 * x + 2 * np.sin(1.3 * y)) * ss(.5, 2, dv)
    return np.where(dm > 0, maa, ZW - sy)


@njit(cache=True, fastmath=True)
def _kohina(N, x, y, f, siemen):
    n = len(x); S = np.zeros(n); OK_ = ((1.0, .55), (2.1, .3), (4.3, .15))
    for q in range(n):
        for o, a in OK_: u, v = (x[q] * f * o + 17.3 * siemen + 5 * o) % 256.0, (y[q] * f * o + 31.7 * siemen) % 256.0; i, j = min(255, int(u)), min(255, int(v)); u -= i; v -= j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); S[q] += a * ((N[j, i] * (1 - u) + N[j, i + 1] * u) * (1 - v) + (N[j + 1, i] * (1 - u) + N[j + 1, i + 1] * u) * v)
    return S


def kohina(x, y, f=1.0, siemen=0):
    """Pehmeä kohina 0..1 (kolme oktaavia) paikasta."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return _kohina(_kohina_(), x.ravel().copy(), y.ravel().copy(), float(f), float(siemen)).reshape(x.shape)


@lru_cache(1)
def _kohina_(): N = np.random.default_rng(3).random((257, 257)); N[-1], N[:, -1] = N[0], N[:, 0]; return N


def maan_vari(x, y, z, n):
    """Maan väri pisteittäin (lineaarinen): hiekka, niitty, kultainen rinne, metsän pohja, kallio, tie, piha ja järven pohja."""
    dm, dv, ds, dk = etaisyys(x, y); a, b = maella(x, y); k = kohina(x, y, .9)[:, None]; k2 = kohina(x, y, 5, 2)[:, None]; S = lambda q: np.asarray(q)[:, None]
    c = rgb(118, 122, 58) * (.7 + .6 * k); rin = S(ss(3, 9, b) * ss(30, 25, np.abs(a)) * ss(1.5, 4, z)); c = c * (1 - rin) + rgb(196, 160, 82) * (.7 + .6 * k) * rin
    me = S(metsaa(x, y)); c = c * (1 - me) + rgb(62, 66, 40) * (.6 + .8 * k) * me; ka = S(np.maximum(ss(.86, .72, n[:, 2]) * (z > .6), ss(9, 5, np.abs(a)) * ss(7, 4, b) * ss(-9, -5, b) * ss(.35, .55, kohina(x, y, .5, 4)))); c = c * (1 - ka) + rgb(142, 138, 130) * (.65 + .6 * k2) * ka
    ti = S(np.maximum.reduce([ss(1.7, 1.2, viivalle(x, y, TIE)), ss(5.5, 4, np.hypot((x + 14.5) / 1.2, (y - 46) / 1.6)), .75 * ss(.55, .35, viivalle(x, y, KOTIPOLKU)), .6 * ss(.5, .3, viivalle(x, y, METSAPOLKU)) * (z < 3)])); c = c * (1 - ti) + rgb(150, 136, 112) * (.75 + .4 * k2) * ti
    ur = S(ss(.16, .08, np.abs(viivalle(x, y, TIE[:4]) - .75)) * .5 * (y < 62)); c = c * (1 - ur * .6); hi = S(ss(3.4, 1.2, dm) * (z < 1.2)); c = c * (1 - hi) + rgb(176, 152, 112) * (.7 + .55 * k2) * hi; mar = S(ss(1.0, .2, dm) * (dm > 0) * (z < 0)); c = c * (1 - .45 * mar)
    poh = rgb(170, 146, 98) * (.62 + .5 * k2 + .22 * k) * (1 - S(ss(.3, 2, ds)) * .45); poh = np.where(k2 > .72, rgb(120, 112, 98) * .8, poh); return np.where(S(dm <= 0), poh, c)


# ---------- puut ----------
_aukot = [(0, -12.4, 2.4), (5.6, -17.2, 3.2), (2.55, -10.05, 3.6), (4.55, -14.9, 1.6), (14.5, -11.5, 2.4), (0, -16, 2.0)]


def metsaa(x, y):
    """Kuinka paljon tässä on metsää (0-1). Sama raja puille ja maan värille."""
    x, y = np.asarray(x, float), np.asarray(y, float); a, b = maella(x, y); dm, dv, ds, dk = etaisyys(x, y)
    m = ss(-12.4, -13.4, y) * ss(-78, -72, y) * ss(-38, -34, x); m = np.maximum(m, ss(47, 50, x) * ss(-14, -10, y)); m = np.maximum(m, ss(18, 24, x + .12 * (y - 60)) * ss(63, 67, y)); m = np.maximum(m, ss(-184, -188, y))
    m = np.maximum(m, .8 * ss(-27.5, -29, x) * ss(-39, -34, x) * ss(-14, -10, y) * ss(63, 58, y))                                                          # kaista perukan ja niityn välissä
    sa = 30 + 5 * np.sin(b * .09); maki = np.maximum(ss(sa, sa + 3, -a) * ss(-60, -50, b), np.maximum(ss(7.5, 10, np.abs(a) - .10 * np.abs(b + 14)) * ss(-3, -6, b), ss(-41, -45, b)) * ss(-62, -56, b)) * ss(.5, 3, np.where(b > 60, 5, 5)); m = np.maximum(m, maki * (a < 25))
    vyo = ss(5.5, 4, viivalle(x, y, [(-125, 92), (-108, 91), (-78, 93), (-64, 76), (-59, 69)])) * ss(3.0, 4.2, np.hypot(x + 82, y - 92)); m = np.maximum(m, vyo)
    m = m * ss(2.2, 3.2, viivalle(x, y, TIE)) * ss(1.7, 2.6, viivalle(x, y, KOTIPOLKU)) * ss(.8, 1.4, viivalle(x, y, METSAPOLKU)) * ss(1.5, 4, dm)
    for u, v, r in _aukot: m = m * ss(r, r + .6, np.hypot(x - u, y - v))
    return m


@lru_cache(1)
def puut():
    """(x, y, korkeus, laji) kaikki puut: kuuset metsästä, yksittäiset männyt ja koivut käsin. Sama siemen aina."""
    r = np.random.default_rng(5); h = 2.7; X, Y = np.meshgrid(np.arange(-150, 130, h), np.arange(-215, 140, h)); X = (X + (np.arange(len(X))[:, None] % 2) * h / 2 + r.uniform(-.9, .9, X.shape)).ravel(); Y = (Y + r.uniform(-.9, .9, Y.shape)).ravel(); m = r.random(len(X)) < metsaa(X, Y) * np.where((X > 46) & (X < 55), .55, .93); X, Y = X[m], Y[m]; vyo = viivalle(X, Y, [(-125, 92), (-108, 91), (-78, 93), (-64, 76), (-59, 69)]) < 7
    L = [np.stack([X, Y, np.where(vyo, r.uniform(12, 15, len(X)), r.uniform(8, 14, len(X))), np.zeros(len(X))], 1)]
    man = [(-26, 104.5, 11), (-23.5, 110, 13), (-27.5, 108.5, 12), (-19, 115, 13), (-15.5, 116, 11), (-27.6, 71.8, 13), (10, 71, 12), (1, 68.5, 12), (15, 66, 13), (*KELO, 5.0)]; koi = [(7.5, 55, 9), (10, 50, 8), (7, 44, 9), (25, 74, 11), (20, 82, 10), (12, 88, 9), (17, 92, 10), (-34, 62, 8)]
    return np.concatenate(L + [np.array([(*q, 1) for q in man], float), np.array([(*q, 2) for q in koi], float), np.array([(*(float(w) for w in metsasta(a, b)), 14, 3) for a, b in ((-2.80, 1.34), (3.95, 1.95))])])


@lru_cache(1)
def _puiden_z(): P = puut(); return kor(P[:, 0], P[:, 1]) - .1


def puu(x, y, h, laji, r, kaukana, z):
    """Yksi puu kolmioina: kuusi, mänty tai koivu."""
    if laji == 0:
        v = np.array([46, 70, 50]) * r.uniform(.75, 1.2); S = ((.10, .20, .42), (.32, .15, .38), (.56, .10, .44)) if kaukana else ((.07, .22, .26), (.20, .19, .25), (.34, .155, .24), (.48, .12, .24), (.62, .085, .22), (.76, .05, .24)); n = 6 if kaukana else 10
        L = [R.lierio(x, y, z, .015 * h, h * .25, (50, 62, 74), 6)] + [R.kartio(x, y, z + h * a, h * b * r.uniform(.9, 1.1), h * c, v * (.85 + .08 * j), n) for j, (a, b, c) in enumerate(S)]
        if not kaukana: L = [(q[0] + np.random.default_rng(int(1e3 * abs(x))).normal(0, .06, q[0].shape) * [1, 1, .5], q[1]) for q in L]
    elif laji == 3: v = np.array([46, 70, 50]); L = [R.lierio(x, y, z, .34, h * .7, (62, 82, 104), 18, .20)] + [R.kartio(x, y, z + h * a, h * b, h * d, v * (.9 + .07 * j), 12) for j, (a, b, d) in enumerate(((.26, .17, .22), (.38, .15, .22), (.50, .12, .22), (.62, .09, .22), (.76, .06, .24)))]
    elif laji == 1: k = r.uniform(-.5, .5, 2); L = [R.lierio(x, y, z, .16 + .01 * h, h * .85, (72, 104, 150), 9, .07, tuple(k))] + [R.pallo(x + k[0] * a + b, y + k[1] * a + c, z + h * a, h * d, (56, 92, 66), h * d * .55, 8) for a, b, c, d in ((.92, 0, 0, .13), (.82, 1.0, .5, .11), (.80, -1.1, -.3, .10), (.72, .5, -.9, .08), (.70, -.6, .9, .08))]
    else: L = [R.lierio(x, y, z, .14, h * .9, (214, 220, 222), 8, .04)] + [R.pallo(x + r.uniform(-.9, .9), y + r.uniform(-.9, .9), z + h * a, h * d, (70, 150, 120), h * d * 1.1, 7) for a, d in ((.85, .12), (.70, .16), (.58, .17), (.46, .14), (.62, .15))]
    return np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L])


# ---------- rakennukset ja esineet: jokainen palauttaa [(kolmiot, väri BGR 0-255)] ----------
def laatikko(x, y, z, a, b, h, vari, su=0.0, kal=0.0):
    """Suorakulmio pohjan keskeltä: a pituus (x), b leveys (y), h korkeus; su = kulma asteina vastapäivään."""
    p = np.array([(i * a / 2, j * b / 2, k * h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); c, s = math.cos(math.radians(su)), math.sin(math.radians(su)); p[:, 0] += kal * p[:, 2]; p = p @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, z]; F = np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)]); return p[F], np.tile(np.asarray(vari, float), (len(F), 1))


def mokki(palaa):
    """Punainen mökki (x -8,6...4,6, y 47...53). Ikkuna, joka syttyy 7:13, on järven puolella ja päädyssä."""
    pu, va, ka = (52, 50, 128), (214, 220, 222), (58, 54, 54); L = [laatikko(-2, 50, -.2, 13.2, 6, 2.9, pu)]; k = np.array([(-9.2, 46.5, 2.6), (5.2, 46.5, 2.6), (5.2, 53.5, 2.6), (-9.2, 53.5, 2.6), (-9.2, 50, 4.7), (5.2, 50, 4.7)]); L.append((k[np.array([(0, 1, 5), (0, 5, 4), (3, 4, 5), (3, 5, 2)])], np.tile(ka, (4, 1)))); g = np.array([(-8.6, 47, 2.7), (-8.6, 53, 2.7), (-8.6, 50, 4.5), (4.6, 47, 2.7), (4.6, 53, 2.7), (4.6, 50, 4.5)]); L.append((g[np.array([(0, 1, 2), (3, 4, 5)])], np.tile(pu, (2, 1))))
    L += [laatikko(a, b, -.2, .22, .22, 2.9, va) for a in (-8.6, 4.6) for b in (47, 53)] + [laatikko(-4, 46.96, -.05, 1.0, .12, 2.0, (96, 104, 110)), laatikko(-4, 46.2, -.2, 1.8, 1.4, .22, (120, 130, 138)), laatikko(-3.65, 46.88, .95, .10, .06, .16, (170, 190, 200))]
    ik = [(-6.8, 53.04, 1.15, .10), (-1.0, 53.04, 1.15, .10), (-8.64, 50, .10, 1.15), (-7, 46.96, 1.15, .10), (1.2, 46.96, 1.15, .10)]
    for j, (x, y, a, b) in enumerate(ik): L += [laatikko(x, y, .85, a + (.2 if a > .5 else 0), b + (.2 if b > .5 else 0), 1.25, va), laatikko(x, y, .95, a + .03 + (.05 if a < .5 else 0), b + .03 + (.05 if b < .5 else 0), 1.05, (70, 150, 235) if palaa and j in (0, 2) else (96, 84, 70)), laatikko(x, y, .95, .16 if b > .5 else .06, .16 if a > .5 else .06, 1.05, va)]
    return L


def koti():
    """Untamon talo metsän takana: musta, yksi ikkuna polulle päin (ikkuna on oma valonsa)."""
    return [laatikko(KOTI[0], KOTI[1] - 3, -.2, 12, 6, 3.2, (40, 38, 38), 19), laatikko(KOTI[0], KOTI[1] - 3, 3.0, 13, 7, .6, (30, 30, 32), 19), laatikko(KOTI[0], KOTI[1] - 3, 3.6, 13, 3.4, .9, (30, 30, 32), 19)]


def auto_malli(x, y, su, luukku=False):
    """Vanha farmari. su = kulma, johon keula osoittaa (0 = +y, kasvaa kohti +x)."""
    z = float(kor(x, y)); k = 90 - su; f, s = np.array([math.sin(math.radians(su)), math.cos(math.radians(su))]), np.array([math.cos(math.radians(su)), -math.sin(math.radians(su))]); P = lambda a, b: (x + f[0] * a + s[0] * b, y + f[1] * a + s[1] * b); kori = (92, 84, 70)
    L = [laatikko(*P(0, 0), z + .28, 4.3, 1.65, .58, kori, k), laatikko(*P(-.55, 0), z + .86, 2.6, 1.45, .55, (60, 54, 48), k), laatikko(*P(-.55, 0), z + 1.38, 2.5, 1.45, .06, kori, k)] + [laatikko(*P(a, b), z, .62, .2, .62, (34, 34, 36), k) for a in (1.35, -1.35) for b in (.75, -.75)]
    if luukku: L.append(laatikko(*P(-2.15, 0), z + 1.4, .9, 1.4, .05, kori, k))
    return L


def postilaatikko():
    """Harmaa peltilaatikko tolpassa, horsma yli kasvaneena. Nimi on tarra (KALERVO)."""
    x, y = LAATIKKO; z = float(kor(x, y)); r = np.random.default_rng(2); L = [laatikko(x, y, z - .1, .10, .10, 1.05, (70, 84, 96), 40), laatikko(x, y, z + .95, .52, .30, .34, (112, 118, 118), -35), laatikko(x, y, z + 1.29, .56, .34, .04, (62, 84, 122), -35)]
    for j in range(9):
        a, b = x + r.uniform(-.55, .45), y + r.uniform(.0, .42) - .30; h = r.uniform(.9, 1.7); u, v = r.normal(0, .12, 2); L.append(R.lierio(a, b, z, .008, h, (64, 104, 92), 4, .005, (u, v))); L += [R.pallo(a + u * q, b + v * q, z + h * q, .035, (176, 84, 190) if q > .75 else (70, 124, 96), .05, 4) for q in (.4, .5, .6, .7, .78, .84, .90, .96)]
    return L


def lauta(tikut=0):
    """Lauta kiven päällä; tikut = montako tikkua on rivissä (0 = tikut hujan hajan heinässä)."""
    x, y = LAUTA; z = float(kor(x, y)); L = [R.pallo(x, y, z, .20, (128, 132, 138), .15), laatikko(x, y, z + .13, 1.25, .20, .03, (140, 164, 182), 0)]
    for j in range(tikut): u = -.55 + .22 * j if j < 5 else .0; L.append(laatikko(x - .50 + .111 * j, y, z + .162, .020, .19, .020, (128, 208, 240), 4 * math.sin(5 * j)))
    return L


def manty():
    """Iso mänty, sama kuin leikissä."""
    q = OT.LASKUPUU; z = float(kor(q["x"], q["y"])); return [R.lierio(q["x"], q["y"], z - .1, q["r"], 9, (74, 104, 150), 26, q["r"] * .7)] + [R.pallo(q["x"] + a, q["y"] + b, 9.6 + c, 1.9, (58, 100, 74), 1.2) for a, b, c in ((0, 0, .4), (1.7, .6, .8), (-1.5, .4, .4), (.3, -1.5, 1.6), (.2, 1.4, 1.2))] + [R.lierio(q["x"], q["y"], 6.4 + .7 * j, .07, .5, (70, 96, 136), 5, .03, (2.0 * math.cos(2.1 * j), 2.0 * math.sin(2.1 * j))) for j in range(4)]


def nuotio():
    """Kivikehä, hiiltyneet halot ja tukki, jolla mökkiläiset istuivat."""
    x, y = NUOTIO; r = np.random.default_rng(6); L = [R.pallo(x + .52 * math.cos(a), y + .52 * math.sin(a), float(kor(x, y)) + .03, r.uniform(.10, .15), (110, 116, 122), r.uniform(.08, .12), 6) for a in np.linspace(0, 5.75, 11)]; z = float(kor(x, y)); L += [laatikko(x + .1 * j - .1, y + .06 * j, z + .02, .62, .09, .09, (36, 36, 40), 50 * j) for j in range(4)]
    a, b = TUKKI; u = np.array([.74, .67]); c = np.array([a + .10, b - .12]); zt = float(kor(a, b)); n = 14; L.append(_tukki(c - u * 1.1, c + u * 1.1, zt + .17, .19, (96, 122, 148), n)); return L


def _tukki(p, q, z, r, vari, n=12):
    d = np.append(q - p, 0.0); d /= np.linalg.norm(d); s = np.cross(d, [0, 0, 1.0]); a = np.arange(n + 1) * 2 * math.pi / n; k = r * (np.cos(a)[:, None] * s + np.sin(a)[:, None] * [0, 0, 1.0]); A, B = k + [*p, z], k + [*q, z]; F = np.concatenate([np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1), np.stack([np.tile([*p, z], (n, 1)), A[1:], A[:-1]], 1), np.stack([np.tile([*q, z], (n, 1)), B[:-1], B[1:]], 1)]); return F, np.concatenate([np.tile(np.asarray(vari, float), (2 * n, 1)), np.tile((130, 170, 200.0), (2 * n, 1))])


def kori():
    """Marjakori vadelmapensaassa: harmaantunut tuohi, pensas kasvanut läpi."""
    x, y = KORI; z = float(kor(x, y)) + .30; r = np.random.default_rng(9); L = [R.lierio(x, y, z, .16, .20, (136, 170, 198), 14, .19)]; a = np.linspace(0, math.pi, 9); p = np.stack([x + .16 * np.cos(a), np.full(9, y), z + .17 + .17 * np.sin(a)], 1); L += [laatikko(*(p[i] + p[i + 1])[:2] / 2, (p[i, 2] + p[i + 1, 2]) / 2 - .02, .055, .02, .04, (126, 146, 160)) for i in range(8)]
    for j in range(46):
        a, b = r.uniform(-1.1, 1.1), r.uniform(-.55, .9)
        if .65 * a + .76 * b < .14 and j % 6: a, b = -a, abs(b) + .25 + .2 * r.random()
        h = r.uniform(.5, 1.25) * (1 if abs(a) > .24 or b > .1 else .8); u, v = r.normal(0, .18, 2); L.append(R.lierio(x + a, y + b, z - .35, .009, h, (70, 96, 110), 4, .004, (u, v))); L += [R.pallo(x + a + u * q + r.normal(0, .07), y + b + v * q + r.normal(0, .07), z - .35 + h * q, .065, (64, 128, 98), .03, 5) for q in (.5, .65, .8, .92, 1)]
    L += [R.pallo(x + a, y + b, z + c, .022, (52, 40, 190), .026, 6) for a, b, c in ((-.06, .16, .40), (.10, .17, .34), (.21, .10, .30), (-.22, .10, .27), (.02, .2, .28))]; return L


def joutsen(x, y, su, koko=1.0, harmaa=False, kaula=0.0, nukkuu=False, z=ZW):
    """Laulujoutsen: runko, siivet, kaula ja pää. su = kulku asteina (0 = +y, kohti +x), kaula = katse vasemmalle (astetta), nukkuu = kaula siiven alla."""
    c, s = math.cos(math.radians(su)), math.sin(math.radians(su)); va, no = ((150, 152, 156), (90, 96, 112)) if harmaa else ((236, 240, 243), (40, 186, 236)); L = [R.pallo(0, -.02, .10, .20, va, .16, 10), R.pallo(0, .22, .12, .16, va, .15, 8), R.pallo(0, -.30, .15, .13, va, .11, 8), R.pallo(.12, -.10, .18, .13, va, .13, 8), R.pallo(-.12, -.10, .18, .13, va, .13, 8)]; L = [(q[0] * [1, 1.75, 1], q[1]) for q in L]
    k = math.radians(kaula); P = [(0, .55, .16), (0, .66, .30), (0, .66, .46), (0, .62, .60), (0, .64, .72)] if not nukkuu else [(0, .55, .16), (.03, .62, .30), (.06, .50, .40), (.10, .28, .40), (.12, .08, .36)]
    for a, b in zip(P[:-1], P[1:]): a, b = np.array(a), np.array(b); L += [R.pallo(*(a + (b - a) * u), .050, va, .055, 7) for u in (0, .33, .66)]
    h = np.array(P[-1]); d = np.array([-math.sin(k), math.cos(k), 0]) if not nukkuu else np.array([0, -1.0, 0]); L += [R.pallo(*(h + d * .03), .058, va, .052, 8), R.pallo(*(h + d * .11 - [0, 0, .012]), .030, no, .024, 6), R.pallo(*(h + d * .16 - [0, 0, .02]), .020, (36, 36, 40), .016, 6)]
    X = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); return [((q[0] * koko) @ X + [x, y, z], q[1]) for q in L]


def puukko(paikka, su, nousu=0.0, kallistus=0.0, pituus=.30):
    """Isän puukko: visakahva, messinkihela, terä. Paikka on hela, su = mihin terä osoittaa."""
    c, s = math.cos(math.radians(su)), math.sin(math.radians(su)); n, m = math.cos(nousu), math.sin(nousu); f = np.array([s * n, c * n, m]); o = np.array([c, -s, 0.0]); o = o * math.cos(kallistus) + np.cross(f, o) * math.sin(kallistus); y = np.cross(o, f); p = np.asarray(paikka, float); L = []
    def kap(a, b, w, h, vari): q = np.array([p + f * u + o * (i * w) + y * (j * h) for u in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); F = np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7), (0, 2, 1), (0, 3, 2)]); return q[F], np.tile(np.asarray(vari, float), (12, 1))
    k = pituus; L += [kap(-.44 * k, -.05 * k, .021, .016, (72, 122, 172)), kap(-.48 * k, -.42 * k, .024, .018, (60, 176, 226)), kap(-.06 * k, .015 * k, .022, .017, (60, 186, 236))]; a, b, e = p + f * .015 * k + o * .017, p + f * .015 * k - o * .017, p + f * .56 * k - o * .012; L.append((np.array([[a, b, e], [b, a, e]]), np.tile((214, 220, 222.0), (2, 1)))); return L


def vidat(t, siemen=1, n=16, kes=(-19.02, 82.72), r=.34):
    """Vesikasvit puukon vieressä: nauhoja, jotka huojuvat hitaasti."""
    g = np.random.default_rng(siemen); L = []
    for j in range(n):
        x, y = kes[0] + g.normal(0, r * .55), kes[1] + g.normal(0, r * .45); z = float(kor(x, y)); h = g.uniform(.25, .75); su = g.uniform(0, 6.3); w = .017; o = np.array([math.cos(su), math.sin(su), 0]) * w; u = np.linspace(0, 1, 7); k = .10 * np.sin(1.1 * t + 2.2 * u + j) + .05 * np.sin(.6 * t + j); P = np.stack([x + k * u * 1.0 + .15 * u * u * math.cos(j), y + .5 * k * u + .12 * u * u * math.sin(2 * j), z + h * u], 1); w = (1 - u[:, None] * .75) * o
        A, B = P - w, P + w; F = np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]); L.append((F, np.tile(np.array([58, 128, 92.0]) * g.uniform(.7, 1.25), (len(F), 1))))
    return L


# ---------- ruoko: valli ja ruovikko. Syttymishetki on jokaisella korrella oma, kaikki samasta musiikista ----------
KORRET_5 = np.array([(-1.9 - .42 + .21 * j + .05 * math.sin(3 * j), 96.9 + .10 * math.cos(2 * j)) for j in range(5)])                 # palavat, katkeavat 11:44
MUSTAT_5 = np.array([(-6.4 - .55 + .27 * j, 96.6 + .16 * math.sin(2 * j)) for j in range(5)])                                          # mustat, 11:54
TUPSU = (-1.5, 98.6)


@lru_cache(1)
def ruo_ot():
    """Korret: x, y, pituus vedenpinnasta tai maasta, syttymishetki, laji (0 = ruovikko, 1 = valli, 2 = tupsu, 3 = viisi palavaa, 4 = viisi mustaa)."""
    r = np.random.default_rng(12); L = []; a, b = np.array(VALLI[0]), np.array(VALLI[1]); n = 5200; u = r.random(n); q = a + (b - a) * u[:, None] + np.stack([b[1] - a[1], a[0] - b[0]]) / 14.1 * r.normal(0, .42, n)[:, None]; L.append(np.stack([q[:, 0], q[:, 1], r.uniform(.5, 1.5, n), cue("liekki_lahtee_vallia_pitkin") + .2 + u ** .8 * (cue("vesi_musta_hiljaa") + .7 - cue("liekki_lahtee_vallia_pitkin")) + r.normal(0, .25, n), np.ones(n)], 1))
    P = np.array(RUOVIKKO, np.float32); n = 9000; x, y = r.uniform(-9.5, 14, n), r.uniform(92.5, 115, n); sis = np.array([cv2.pointPolygonTest(P, (float(i), float(j)), True) for i, j in zip(x, y)]); lansi = (viivalle(x, y, [(-8.2, 97.8), (-7.2, 102), (-5, 106)]) < .8); ok = (sis > -.6 + 1.2 * r.random(n)) | lansi; ok &= np.hypot(x + 4, y - 96) > 1.7; ok &= np.hypot(x - TUPSU[0], y - TUPSU[1]) > 1.0; x, y = x[ok], y[ok]
    e = np.hypot(x - .5, y - 95.5); t = np.interp(e, [0, 3.0, 3.1, 6.5, 6.6, 10.5, 10.6, 15, 22], [cue("valo_palaa_vaarasta_suunnasta"), cue("jattaa_puukon_ja_juoksee"), cue("tuli_etenee_1"), cue("kipinat_1", .6), cue("tuli_etenee_2"), cue("kipinat_2", .6), cue("tuli_etenee_3"), cue("huitoo_joutsenia_pois", 1.5), cue("kuumuus_pysayttaa")]); L.append(np.stack([x, y, r.uniform(1.1, 2.0, len(x)), t + r.normal(0, .35, len(x)), np.zeros(len(x))], 1))
    n = 130; k = r.uniform(0, 6.3, n); s = .42 * np.sqrt(r.random(n)); L.append(np.stack([TUPSU[0] + s * np.cos(k), TUPSU[1] + s * np.sin(k), r.uniform(1.0, 1.7, n), np.full(n, cue("isku_1_tupsu_leimahtaa")) + r.uniform(-.04, .06, n), np.full(n, 2.0)], 1))
    L.append(np.stack([*KORRET_5.T, [1.15, 1.3, 1.2, 1.35, 1.1], np.full(5, cue("kuumuus_pysayttaa")), np.full(5, 3.0)], 1)); L.append(np.stack([*MUSTAT_5.T, [.95, 1.15, .8, 1.25, 1.0], np.full(5, cue("tuli_etenee_3")), np.full(5, 4.0)], 1)); return np.concatenate(L)


KESTO = np.array([3.6, 3.2, 1.6, 60.0, 5.0])                                             # kuinka kauan korsi palaa (s), lajeittain


def ruoko_nyt(t, kamera, kohti=None, kasa=0.0):
    """Korret kolmioina hetkellä t: (kolmiot, väri, hehku). Palanut korsi on musta ja lyhyempi; kasa 0-1 = kuinka iso osa vallin päästä on potkittu tuleen."""
    Q = ruo_ot(); c = np.asarray(kamera[0], float); L = Q[:, 4].astype(int); d = np.hypot(Q[:, 0] - c[0], Q[:, 1] - c[1]); ok = (d > 1.9) | ((L >= 3) & (d > .6)); ok &= ~((L == 1) & (np.hypot(Q[:, 0] - VALLI[0][0], Q[:, 1] - VALLI[0][1]) < 2.2 * kasa + .15))
    if kohti is not None: k = np.asarray(kohti, float)[:2]; u = k - c[:2]; s = np.clip(((Q[:, 0] - c[0]) * u[0] + (Q[:, 1] - c[1]) * u[1]) / (u @ u + 1e-9), 0, 1.0); v = np.hypot(Q[:, 0] - c[0] - s * u[0], Q[:, 1] - c[1] - s * u[1]); ok &= (v > .10 + .16 * d / 3) | (L >= 2) | (s >= .97)
    Q, L, d = Q[ok], L[ok], d[ok]; n = len(Q); r = np.random.default_rng(1); g = r.random((len(ruo_ot()), 5))[ok]; pal = np.clip((t - Q[:, 3]) / KESTO[L], 0, 1.4); mus = ss(.25, 1.0, pal); teho = np.where((pal > 0) & (pal < 1), np.sin(np.pi * np.clip(pal, 0, 1)) ** .5, 0); teho = np.where((pal >= 1), .35 * np.exp(-(t - Q[:, 3] - KESTO[L]) / 5), teho); teho = np.where(L == 4, 0, teho)
    z = kor(Q[:, 0], Q[:, 1]); h = Q[:, 2] * (1 - .45 * mus * (g[:, 0] > .25)) * np.where(L == 1, 1 - .72 * mus, 1); vesi = z < ZW; poh = np.where(vesi, ZW - .25, z); vari = np.where((g[:, 1] < .5)[:, None], rgb(196, 176, 112), rgb(150, 150, 82)) * (.75 + .5 * g[:, 2:3]); vari = np.where((L == 1)[:, None], rgb(206, 186, 134) * (.7 + .5 * g[:, 2:3]), vari); vari = vari * (1 - mus[:, None]) + rgb(22, 21, 22) * mus[:, None]
    for j in range(5):                                                                    # viisi korsia katkeaa yksi joka lyönnillä
        m = np.flatnonzero(L == 3)
        if j < len(m): tk = cue("viisi_kortta_kaatuu", n=j + 1); h[m[j]] *= 1 if t < tk else .18; teho[m[j]] = (1.0 if t < tk else 0) * (t > Q[m[j], 3])
    w = (np.where(L == 1, .008, .009) + .0011 * d) * np.where(L >= 3, 2.0, 1); su = 6.3 * g[:, 3]; o = np.stack([np.cos(su), np.sin(su), 0 * su], 1) * w[:, None]; a = np.stack([Q[:, 0], Q[:, 1], poh], 1); tuuli = .05 * np.sin(1.7 * t + 1.1 * Q[:, 0] + .8 * Q[:, 1]) * (1 - .7 * mus)
    ka = np.where((L == 1)[:, None], np.stack([np.cos(6.3 * g[:, 4]), np.sin(6.3 * g[:, 4])], 1) * .75, np.stack([.10 * (g[:, 4] - .5) + tuuli, .10 * (g[:, 0] - .5) + .4 * tuuli], 1)); lep = np.where(L == 1, .20 + .55 * g[:, 0], 1.0); k = a + np.stack([ka[:, 0] * h, ka[:, 1] * h, h * lep + np.where(vesi, .25, .10 * (L == 1) + .22 * (L == 1) * g[:, 2])], 1); a[:, 2] += np.where(L == 1, .32 * g[:, 2], 0)
    V = [np.stack([a - o, a + o, k], 1)]; C = [vari]; leh = (L != 1) & (g[:, 1] < .75) & (mus < .6); m = np.flatnonzero(leh); p = a[m] + (k - a)[m] * (.45 + .3 * g[m, 0:1]); V.append(np.stack([p, p + o[m] * 2.2 + [0, 0, .03], p + np.stack([np.cos(su[m] + 1) * .28, np.sin(su[m] + 1) * .28, .16 + 0 * m], 1)], 1)); C.append(vari[m] * .9); V.append(np.stack([k[m] - [0, 0, .20] - o[m] * 2.4, k[m] - [0, 0, .20] + o[m] * 2.4, k[m] + [0, 0, .04]], 1)); C.append(rgb(120, 92, 70) * np.ones((len(m), 1)))
    he = teho[:, None] * np.array([.10, .55, 2.6]) * 1.4; return np.concatenate(V), np.concatenate(C), np.concatenate([he, he[m] * .6, he[m] * .6]), (np.stack([Q[:, 0], Q[:, 1], poh + h * .6], 1), teho * (L != 1) + teho * .8 * (L == 1), L)


# ---------- maailman tila ajan funktiona ----------
def _tila():
    """(hetki, auringon teho, suunta, korkeus astetta, taivaan valo BGR, horisontti BGR, laki BGR, valotus). Välit liukuvat."""
    iltap, pilvi, ukko, haam, yo, aamu = [(1.00, .74, .52), (1.00, .90, .66), (.86, .62, .36)], [(.62, .55, .48), (.86, .78, .68), (.62, .56, .48)], [(.15, .125, .11), (.20, .17, .15), (.10, .085, .075)], [(.20, .135, .10), (.36, .25, .24), (.15, .09, .055)], [(.060, .036, .023), (.085, .053, .040), (.028, .015, .008)], [(.50, .42, .38), (.80, .72, .68), (.44, .34, .27)]
    matala = [(1.00, .78, .60), (.70, .86, 1.00), (.86, .62, .38)]; c = cue; lam = lambda q, u: [tuple(np.array(x) * u) for x in q]
    return [(-9.0, 1, 0, 14, *iltap, .92), (c("rantaan_kahlaus"), 1, 0, 13, *iltap, .92), (c("pilvi_auringon_eteen", .8), .15, 0, 13, *pilvi, .9), (c("laskee_kuusella"), .2, 0, 13, *pilvi, .95), (c("laskee_kuusella", 1.5), 1, 0, 12, *iltap, .92), (c("alkaa_naurattaa"), 1, 0, 9, *iltap, .92), (c("tuppi_kalervo"), 1, 6, 7, *matala, .92), (c("varjo_liukuu_rinteen_yli"), 1, 7, 6.5, *matala, .92), (c("varjo_liukuu_rinteen_yli", 2.8), .9, 8, 6.5, *pilvi, .84), (c("varjo_liukuu_rinteen_yli", 3.6), .0, 8, 6.5, *pilvi, .84), (c("alkaa_etsia", -.6), .0, 9, 6.2, *pilvi, .84), (c("alkaa_etsia", 1.6), .95, 9, 6, *matala, .92),
            (c("istuu_kivelle"), .95, 11, 4.6, *lam(matala, .85), .95), (c("aurinko_kasvoissa", .6), .95, 12, 3.7, *lam(matala, .75), 1.0), (c("vesikasvi_tupessa"), .9, 13, 3.2, *lam(matala, .7), 1.08), (c("rannalle_aurinkoon"), .95, 15, 3.4, *lam(matala, .72), 1.0), (c("pilven_varjo"), .9, 17, 3.0, *lam(matala, .62), 1.0), (c("vetaa_henkea", -.4), .85, 17, 3.0, *lam(matala, .60), 1.0), (c("vetaa_henkea", .3), .95, 17, 2.8, *lam(matala, .55), 1.0), (c("pilvi_peittaa_auringon"), .8, 18, 2.6, *lam(matala, .50), 1.0), (c("pilvi_peittaa_auringon", 1.8), 0, 18, 2.5, *lam(ukko, 1.5), 1.1), (c("hiljaisuus_ennen_salamaa"), 0, 18, 2, *ukko, 1.25), (c("rannassa_lapimarkana"), 0, 20, -1, *ukko, 1.35), (c("itkee_selin", 4), 0, 20, -2, *lam(haam, .75), 1.5),
            (c("tyyni_jarvi"), 0, 20, -3, *haam, 1.5), (c("huuto_1_ei_mitaan"), 0, 20, -4, *lam(haam, .62), 1.9), (c("tie_kiertaa_niityn"), 0, 20, -5, *lam(yo, 1.6), 2.2), (c("lahtee_niitylle"), 0, 20, -6, *lam(yo, 1.35), 2.5), (c("tyhja_piha"), 0, 20, -7, *lam(yo, 1.1), 2.9), (c("potku_1_pieni"), 0, 20, -8, *yo, 2.9), (c("kahlaa_pimeaan"), 0, 20, -9, *yo, 3.0), (c("pimeaa", 1.9), 0, 20, -9, *yo, 3.0), (c("aamu_ranta"), 0, 160, -2, *aamu, 1.15), (c("loppusointu_5_aurinko"), 0, 160, 3, *aamu, 1.12), (c("loppusointu_5_aurinko", 1.8), .75, 160, 5.5, *aamu, 1.08), (c("kavelee_kotiin"), .75, 160, 6, *aamu, 1.05), (900, .75, 160, 7, *aamu, 1.05)]


_T = None


def tila(t):
    global _T
    if _T is None: L = _tila(); X = np.array([q[0] for q in L], float); Y = np.array([[*q[1:4], *q[4], *q[5], *q[6], q[7]] for q in L], float); _T = X, Y
    X, Y = _T; i = int(np.clip(np.searchsorted(X, t, "right") - 1, 0, len(X) - 2)); u = float(np.clip((t - X[i]) / (X[i + 1] - X[i]), 0, 1)); y = Y[i] * (1 - u) + Y[i + 1] * u; a, k = math.radians(y[1]), math.radians(y[2])
    return dict(teho=y[0], suunta=np.array([math.sin(a) * math.cos(k), math.cos(a) * math.cos(k), math.sin(k)]), alt=y[2], az=y[1], amb=y[3:6], hor=y[6:9], laki=y[9:12], valotus=y[12])


def salama(t):
    """Salaman valo 0-1: kalevantulet 5:28 värisevät soinnun ajan, muut iskut sammuvat nopeasti."""
    s = 0.0
    a, b = cue("salama_pohja_nakyy"), cue("hiljaisuus_ennen_ukkosta")
    if a <= t < b + .5: s = (.55 + .35 * math.sin(19 * t) * math.sin(7.3 * t) + .10 * math.sin(41 * t)) * (1 - ss(b - 1.5, b + .4, t))
    for n, si, v, k in (("ukkonen_ensimmainen_sukellus", .25, .7, .5), ("huuto_kaksi_muta", 0, 1, .7), ("salama_kasvoihin", 0, 1, .8), ("pelkkaa_sameaa", 0, .6, .4), ("kovin_isku_aalto_yli", 0, .5, .4), ("aalto_yli_toinen", 0, 1, .6)):
        u = t - cue(n, si)
        if 0 <= u < 3: s = max(s, v * math.exp(-u / k) * (1 if u > .16 or u < .08 else .35))
    return float(np.clip(s, 0, 1))


def pilvi(t):
    """Ukkospilven koko 0-1: reuna 4:23, puolet taivaasta 4:43, koko taivas 5:21, poissa 7:00."""
    c = cue; return float(np.interp(t, [c("pilven_reuna", -1), c("pilven_reuna"), c("rannalle_aurinkoon"), c("torvet_ukkospilvi"), c("vesi_raiskyy"), c("pilven_varjo"), c("pilvi_peittaa_auringon", 1.5), c("itkee_selin"), c("itkee_selin", 7), c("tyyni_jarvi", 1)], [0, .12, .20, .48, .60, .72, 1, 1, .5, 0]))


def aallokko(t):
    """Aaltojen korkeus (m)."""
    c = cue; return float(np.interp(t, [c("tuppi_kalervo"), c("pilven_varjo"), c("hiljaisuus_ennen_salamaa"), c("paa_pintaan_ei_mitaan", 5), c("basso_lukittuu_aallokko"), c("ei_lahde_rantaan"), c("aalto_lyo_3"), c("vasket_huokaus_nousee"), c("viulut_kiipeavat_aalto_nousee"), c("vaahto_tayttaa_kuvan"), c("rannassa_lapimarkana", 3), c("itkee_selin", 4), c("tyyni_jarvi")], [.012, .012, .008, .03, .07, .16, .22, .15, .22, .26, .12, .05, .0]))


AALTO_SU = np.array([math.sin(math.radians(140)), math.cos(math.radians(140))])            # isot aallot tulevat suunnasta 320 rantaan päin


def isot_aallot(t):
    """Yksittäiset isot aallot: (harjan paikka kulkusuunnassa puukon suhteen m, korkeus m). Aalto on pojan kohdalla iskulla."""
    L = []
    for n, h, p in (("aalto_lyo_1", .95, 1.0), ("aalto_lyo_2", 1.0, 1.0), ("aalto_lyo_3", .9, 1.2), ("aalto_heittaa_matalaan", 1.5, 1.4), ("kovin_isku_aalto_yli", 1.9, 3.6), ("aalto_yli_toinen", 1.7, 3.6), ("vaahto_tayttaa_kuvan", 1.6, 4.6)):
        u = t - cue(n)
        if -4.5 < u < 2.2: L.append((p + 2.3 * u, h * float(ss(-4.5, -.3, u)) * float(1 - ss(.15, 1.6, u))))
    return L


def tuli(t):
    """Nuotion teho 0-1+ ja punaisen hiilloksen teho: (liekki, hiillos). Askelmat käsiksestä."""
    c = cue; hi = np.interp(t, [c("istuu_tukille", -40), c("perilla_hiilloksella"), c("perilla_hiilloksella", 2.5), c("istuu_tukille"), c("tuijottaa_vetta"), c("nousee_tukilta"), c("hiillos_kirkastuu"), c("valo_kuivaan_ruokoon"), c("viimeiset_punaiset_pisteet"), c("viimeiset_punaiset_pisteet", 5), c("potku_1_pieni"), c("ruoko_palanut_loppuun"), c("kasa_romahtaa"), c("vesi_musta_hiljaa"), c("isku_1_tupsu_leimahtaa"), c("kahlaa_pimeaan")], [.55, .55, .75, .60, .50, .42, .55, 1.0, .42, .22, .20, .45, .9, .6, .3, .12])
    li = np.interp(t, [c("liekki_nousee"), c("liekki_nousee", .9), c("valo_rantaveteen"), c("liekki_leimahtaa", -.2), c("liekki_leimahtaa", .5), c("pohja_nakyy", .6), c("hiillos_himmenee", .5), c("potku_1_pieni"), c("potku_1_pieni", 1.2), c("potku_1_pieni", 2.5), c("potku_1_pieni", 5), c("pohja_nakyy_hiekkaa"), c("pohja_nakyy_hiekkaa", 2.8), c("ruoko_palanut_loppuun"), c("ruoko_palanut_loppuun", .5), c("potku_2_isompi_kasa"), c("potku_2_isompi_kasa", .8), c("emo_heraa"), c("viha_potku_1"), c("viha_potku_1", .9), c("viha_potku_2"), c("viha_potku_2", .8), c("viha_potku_3"), c("viha_potku_3", .7), c("valli_kaatuu"), c("valli_kaatuu", 1.6), c("tuli_isompi_kuin_han"), c("kipinaryoppy"), c("kasa_romahtaa"), c("kasa_romahtaa", .8), c("vesi_musta_hiljaa"), c("tuli_etenee_1")], [0, .30, .28, .20, .55, .55, 0, 0, .12, .18, .14, .26, .34, .24, 0, 0, .48, .50, .42, .72, .62, .88, .78, 1.05, 1.05, 1.9, 2.1, 2.2, 1.7, .25, .06, 0])
    return float(li), float(hi)


def auto(t):
    """Auton paikka, keulan suunta (0 = +y, kohti +x), valot 0-1. None, kun autoa ei ole näkyvissä."""
    c = cue; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(TIE, float), axis=0).T))]; P = np.array(TIE, float); w = lambda x, y: float(s[np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y))])
    if t < c("lahtee_valoa_kohti", -40): return (-14, 46), 0.0, 0.0, True
    if t < c("laatikko_ruostunut_kiinni", 4):
        ka = [(c("ikkuna_pimenee_auton_valot", 2.0), 0), (c("huuto_3_valot_haneen"), 4.5), (c("valot_ohi", 1.1), 12.5), (c("valot_ohi", 3.5), 20), (c("auto_mokin_taakse"), w(8, 63) + 4), (c("tie_kiertaa_niityn"), w(32, 60) - 3), (c("seisoo"), w(54, 46) - 2), (c("valot_metsassa_1"), w(54, 46) + 8), (c("poika_juoksee_2"), w(57, 34) + 2), (c("valot_metsassa_2"), w(57, 22) - 6), (c("juoksu_heinan_lapi"), w(57, 22) + 3), (c("lahempana_2"), w(46, 6) - 5), (c("lahempana_2", 2.5), w(46, 6) + 1), (c("lahempana_3"), w(38, 2.5)), (c("auto_kaantyy_mutkassa"), w(23, -2)), (c("valo_osuu_lautaan"), w(18.5, -5) - 1.5), (c("auto_ajaa_selan_takaa"), w(18.3, -9) - 1), (c("niitty_ylhaalta_toiset_jaljet"), w(18.3, -9) + 1.5), (c("postilaatikko_takavaloissa"), w(19, -14) + .5), (c("laatikko_ruostunut_kiinni"), w(22, -21)), (c("laatikko_ruostunut_kiinni", 3.5), w(27, -30) + 12)]
        m = float(np.interp(t, [q[0] for q in ka], [q[1] for q in ka])); f = lambda u: np.array([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]); a, b = f(m - 1.6 if m > 1.6 else 0), f(m + 1.6); p = f(m); su = math.degrees(math.atan2(*(b - a)))
        if m < 3: su *= m / 3
        if c("auto_kaantyy_mutkassa", -.6) < t < c("auto_ajaa_selan_takaa", .2): h_ = pisteet([(c("auto_kaantyy_mutkassa", -.6), 4, -1), (c("auto_kaantyy_mutkassa", .3), 6, -2), (c("valo_osuu_lautaan"), 1.2, -7.4), (c("valo_laudan_toinen_paa", 1.6), -.6, -8.6), (c("auto_ajaa_selan_takaa", .2), 6, -16)], t); k_ = math.degrees(math.atan2(h_[0] - p[0], h_[1] - p[1])); w_ = float(ss(c("auto_kaantyy_mutkassa", -.6), c("auto_kaantyy_mutkassa", 0), t) * ss(c("auto_ajaa_selan_takaa", .2), c("auto_ajaa_selan_takaa", -.6), t)); su = su + ((k_ - su + 180) % 360 - 180) * w_
        va = float(t >= c("ikkuna_pimenee_auton_valot")) * float(1 - ss(c("laatikko_ruostunut_kiinni", 1.2), c("laatikko_ruostunut_kiinni", 3), t)); return tuple(p), su, va, False
    if c("tuli_isompi_kuin_han", -1) < t < c("syvan_reunalla", 1): return (40, -55), -45.0, 1.0, False
    if c("isku_2_auton_valot") <= t < c("hiljaisuus_2", .6): return (-14, 46), 11.0 + 34 * float(ss(c("kasi_vajoaa"), c("hiljaisuus_2"), t)) + 6 * float(ss(c("viisi_mustaa_kortta"), c("kasi_vajoaa"), t)) - 8, float(1 - ss(c("kasi_vajoaa", .4), c("hiljaisuus_2"), t)), False
    if c("mannyn_takana") <= t < c("pimeaa", 2):
        if t < c("auton_valot_mutkassa"): return (18, -4.5), -95.0, 0.0, False
        u = float(ss(c("valot_poispain"), c("pimeaa", -.6), t)); p = pisteet([(0, 18, -4.5), (.35, 18.2, -7), (.6, 18.8, -13), (1, 24, -25)], u); return tuple(p), -95.0 - 115 * float(ss(0, .5, u)), float(1 - ss(.75, 1, u)), False
    return None


def taskulamppu(t):
    """Etsijän lamppu: (paikka, mihin osoittaa, teho). Kantajaa ei näytetä missään."""
    c = cue; ka = [(c("valo_niityn_yli", -4), 17, -3.5, 1.0, 14, -2.5, 0), (c("valo_niityn_yli"), 16, -3.6, 1.0, 12.5, -3.2, 0), (c("valo_niityn_yli", 2.6), 12.5, -3.2, 1.0, 8.5, -2.5, 0), (c("valo_niityn_yli", 3.8), 11.5, -3.2, 1.0, 9.5, .5, 0), (c("valo_osuu_lautaan_k13", -.6), 5.5, -4.6, 1.0, 2.2, -6.0, 0), (c("valo_osuu_lautaan_k13", .3), 3.6, -5.2, 1.0, .5, -8, .1), (c("valo_kohti_mantya"), 2.4, -5.4, 1.0, .2, -8, .1), (c("valo_kohti_mantya", 3.2), .2, -6.6, 1.0, 1.3, -8.7, 0), (c("valo_mantyyn", -.3), .1, -7.4, 1.0, 2.2, -9.7, .1), (c("valo_mantyyn", 1.8), .1, -7.5, 1.05, 2.5, -10, 1.7), (c("painuu_takaisin"), .2, -7.4, 1.05, 2.5, -10, 1.5), (c("valo_kaantyy_pois"), .2, -7.4, 1.05, 2.5, -10, 1.3), (c("valo_kaantyy_pois", 1.4), 1.2, -6.2, 1.0, 5.5, -5.5, 0), (c("yksi_askel"), 4.5, -5.2, 1.0, 9, -4.5, 0), (c("yksi_askel", 4.8), 16, -4, 1.0, 18, -4, .3), (c("yksi_askel", 5.6), 17, -4, 1.0, 18, -4, .6)]
    q = pisteet(ka, t); te = float(ss(c("valo_niityn_yli", -.4), c("valo_niityn_yli", .4), t) * (1 - ss(c("yksi_askel", 4.6), c("yksi_askel", 5.5), t))); return q[:3], q[3:], te


# ---------- taivas ----------
def taivas(D, t):
    """Taivaan valo suunnassa D (N, 3): kajo, kumpupilvet, ukkospilvi ja salama. Lineaarinen BGR."""
    q = tila(t); z = np.clip(D[:, 2], 0, 1); hh = np.sqrt(z)[:, None]; I = q["hor"] * (1 - hh) + q["laki"] * hh; az = np.degrees(np.arctan2(D[:, 0], D[:, 1])); s = np.clip(D @ q["suunta"], -1, 1); yo = q["alt"] < 0
    if q["teho"] > .02 and q["alt"] > 0: u = np.clip((s - .80) / .20, 0, 1)[:, None]; I = I + q["teho"] * (u ** 3 * np.array([.18, .52, 1.0]) * .9 + np.clip((s - .9985) / .0009, 0, 1)[:, None] * np.array([4, 9, 14.0]) * (pilvi(t) < .9))
    if yo or q["alt"] < 3.5: d = np.abs((az - q["az"] + 180) % 360 - 180); k = np.exp(-(d / 48) ** 2) * np.exp(-z * 9); I = I + (k * float(np.clip(1.4 + q["alt"] * .13, .22, 1.2)))[:, None] * (np.array([.13, .20, .42]) if q["az"] < 90 else np.array([.34, .46, .62])) * q["hor"].mean() * 3.2
    r = 1 / np.maximum(D[:, 2] + .06, .03); x, y = D[:, 0] * r, D[:, 1] * r; ku = kohina(x + .006 * t, y, .8, 1) * .75 + .25 * kohina(x, y, 3, 2); m = (ss(.50, .68, ku) * ss(.015, .10, D[:, 2]) * ss(.95, .4, D[:, 2]) * .8 * (1 - .75 * yo))[:, None]; kir = (q["hor"] * 1.05 + (q["teho"] * np.clip(.55 + .45 * s, 0, 1))[:, None] * np.array([.35, .45, .55])); I = I * (1 - m) + (kir * (1.15 - .55 * ss(.6, .85, ku)[:, None])) * m
    p = pilvi(t)
    if p > 0:                                                                             # pilvi nousee mäen takaa (suunta -90) ja leviää auringon eteen; alla jää vaalea raita suuntaan -40
        el = np.degrees(np.arcsin(np.clip(D[:, 2], -1, 1))); d = np.abs((az + 95 + 180) % 360 - 180); re = 6 * (kohina(az * .07, el * .10, 1, 5) - .5); kork = (8 + 95 * p) * np.clip(1 - (d / (55 + 170 * p)) ** 2, 0, 1); m = ss(-1.5, 2.5, kork - el + re)[:, None] if p < 1 else np.ones((len(D), 1)); mu = kohina(x * .6 + .01 * t, y * .6, 1.2, 7)[:, None]; tum = np.array([.135, .088, .066]) * (.55 + .9 * mu) * (1.9 if p < .95 else 1.0); rei = (np.exp(-((kork - el + re) / 3.0) ** 2) * q["teho"])[:, None] * np.array([.3, .45, .62]); I = I * (1 - m) + (tum + rei) * m
        if p > .9: ra = (np.exp(-((az + 40) / 42) ** 2) * ss(5.5, 1.0, el + 2 * re * .3) * ss(-1, .3, el))[:, None]; I = I + ra * np.array([.40, .38, .34]) * (.75 + .25 * math.sin(.7 * t))
        sa = salama(t)
        if sa > 0: d = np.exp(-((az + 40) / 55) ** 2 - ((el - 28) / 26) ** 2)[:, None]; I = I + sa * (np.array([1.5, 1.25, 1.12]) * (.25 + d * (.4 + 1.4 * mu)))
    return I.astype(np.float32)


# ---------- numba: piirto indekseinä, valo, aallot, laikut ----------
@njit(cache=True, fastmath=True)
def _indeksit(P, nro, Z, I):
    H, W = Z.shape
    for n in range(len(P)):
        x0, y0, z0 = P[n, 0]; x1, y1, z1 = P[n, 1]; x2, y2, z2 = P[n, 2]; a = max(0, int(min(x0, x1, x2))); b = min(W - 1, int(max(x0, x1, x2)) + 1); c = max(0, int(min(y0, y1, y2))); d = min(H - 1, int(max(y0, y1, y2)) + 1); D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if a > b or c > d or abs(D) < 1e-9: continue
        iD = 1 / D
        for y in range(c, d + 1):
            for x in range(a, b + 1):
                u = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (y + .5 - y0)) * iD; v = ((x1 - x0) * (y + .5 - y0) - (x + .5 - x0) * (y1 - y0)) * iD
                if u < 0 or v < 0 or u + v > 1: continue
                z = z0 + u * (z1 - z0) + v * (z2 - z0)
                if z > Z[y, x]: Z[y, x] = z; I[y, x] = nro[n]


@njit(cache=True, fastmath=True)
def _projisoi(V, c, R_, w, h, k, raja, lev):
    """Kolmiot kuvapisteiksi: leikataan kameran takaa, ja kuvan ulkopuoliset jätetään pois."""
    n = len(V); U = np.empty((2 * n, 3, 3)); N = np.empty(2 * n, np.int64); m = 0; Q = np.empty((3, 3)); p = np.empty((4, 3))
    for i in range(n):
        ok = False
        for j in range(3):
            a, b, e = V[i, j, 0] - c[0], V[i, j, 1] - c[1], V[i, j, 2] - c[2]
            for q in range(3): Q[j, q] = a * R_[q, 0] + b * R_[q, 1] + e * R_[q, 2]
            ok = ok or Q[j, 2] > raja
        if not ok: continue
        s = 0
        for j in range(3):
            g = (j + 1) % 3
            if Q[j, 2] >= raja: p[s] = Q[j]; s += 1
            if (Q[j, 2] >= raja) != (Q[g, 2] >= raja): u = (raja - Q[j, 2]) / (Q[g, 2] - Q[j, 2]); p[s] = Q[j] + u * (Q[g] - Q[j]); s += 1
        for j in range(s): z = p[j, 2]; p[j, 0] = w / 2 + p[j, 0] / z * k; p[j, 1] = h / 2 - p[j, 1] / z * k; p[j, 2] = 1 / z
        x0 = p[:s, 0].min(); x1 = p[:s, 0].max(); y0 = p[:s, 1].min(); y1 = p[:s, 1].max()
        if x1 < -lev or x0 > w + lev or y1 < -lev or y0 > h + lev: continue
        for j in range(1, s - 1): U[m, 0] = p[0]; U[m, 1] = p[j]; U[m, 2] = p[j + 1]; N[m] = i; m += 1
    return np.clip(U[:m], -1e6, 1e6), N[:m]


@njit(cache=True, fastmath=True)
def _valo(P, N, A, L, silma, laji, p, d, vari, r0, ci, co, vis):
    """Yhden valon osuus pisteissä. laji 0 = aurinko (p = suunta valoon), 1 = piste, 2 = keila. L = läpikuultavuus (heinä, lehdet, tukka)."""
    n = len(P); O = np.zeros((n, 3), np.float32)
    for i in range(n):
        if vis[i] <= 0: continue
        if laji == 0: lx, ly, lz = p[0], p[1], p[2]; at = 1.0
        else:
            lx, ly, lz = p[0] - P[i, 0], p[1] - P[i, 1], p[2] - P[i, 2]; e2 = lx * lx + ly * ly + lz * lz; e = math.sqrt(e2) + 1e-9; lx /= e; ly /= e; lz /= e; at = 1 / (e2 + r0 * r0)
            if laji == 2:
                q = -(lx * d[0] + ly * d[1] + lz * d[2]); u = min(1.0, max(0.0, (q - co) / (ci - co))); at *= u * u * (3 - 2 * u)
                if at <= 0: continue
        nl = N[i, 0] * lx + N[i, 1] * ly + N[i, 2] * lz; f = max(0.0, nl * .9 + .1)
        if L[i] > 0: vx, vy, vz = P[i, 0] - silma[0], P[i, 1] - silma[1], P[i, 2] - silma[2]; v = math.sqrt(vx * vx + vy * vy + vz * vz) + 1e-9; k = max(0.0, (vx * lx + vy * ly + vz * lz) / v); f = f * (1 - L[i]) + L[i] * (.30 + .35 * abs(nl) + 1.0 * k * k * k)
        g = f * at * vis[i]
        for j in range(3): O[i, j] = A[i, j] * vari[j] * g
    return O


@njit(cache=True, fastmath=True)
def _aallot(X, Y, E, t, amp, vare, dirs, lam, w8, siv, ren, keu, iso, isu, puro):
    """Aallon korkeus ja kaltevuus: aallokko, väre, renkaat (x, y, ikä, voima), yksittäiset isot aallot."""
    n = len(X); H, GX, GY = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)
    for i in range(n):
        x, y = X[i], Y[i]; h = gx = gy = 0.0
        for j in range(len(lam)):
            k = 6.2832 / lam[j]; a = (amp if lam[j] > .9 else vare) * w8[j]; f = math.exp(-(E[i] * siv / lam[j]) ** 2 * 1.5)
            if f < .02: continue
            ph = k * (dirs[j, 0] * x + dirs[j, 1] * y) - math.sqrt(9.8 * k) * t + 1.7 * j; s, c = math.sin(ph), math.cos(ph); h += a * f * s; gx += a * f * k * c * dirs[j, 0]; gy += a * f * k * c * dirs[j, 1]
        for j in range(len(ren)):
            dx, dy = x - ren[j, 0], y - ren[j, 1]; r = math.sqrt(dx * dx + dy * dy) + 1e-6; ika = ren[j, 2]; u = r - .75 * ika
            if u > .5 or u < -2.4 or r > 9: continue
            a = ren[j, 3] * math.exp(-ika * .55) * math.exp(-(u + .5) ** 2 / .9) / (1 + .35 * r); k = 15.0; s, c = math.sin(k * u), math.cos(k * u); h += a * s; gx += a * k * c * dx / r; gy += a * k * c * dy / r
        q = (x - keu[0]) * isu[0] + (y - keu[1]) * isu[1]
        for j in range(len(iso)):
            u = q - iso[j, 0]; b = .95 if u < 0 else .42; a = iso[j, 1] * (1 + .12 * math.sin(.9 * (x * isu[1] - y * isu[0]))); e = math.exp(-(u / b) ** 2); h += a * e; g = a * e * (-2 * u / (b * b)); gx += g * isu[0]; gy += g * isu[1]
        H[i], GX[i], GY[i] = h, gx, gy
    return H, GX, GY


@njit(cache=True, fastmath=True)
def _laikut(I, Z, U, r, col, al, lis, kork):
    """Pehmeät laikut syvyyden kanssa: savu ja vaahto peittävät (lis 0), liekit ja kipinät lisäävät valoa (lis 1). kork = kuinka paljon korkeampi kuin leveä."""
    H, W, _ = I.shape
    for i in range(len(U)):
        x, y, z = U[i]
        if z <= 0 or r[i] < .3: continue
        ry = r[i] * kork[i]; a = max(0, int(x - r[i])); b = min(W - 1, int(x + r[i]) + 1); c = max(0, int(y - ry)); d = min(H - 1, int(y + ry) + 1)
        for v in range(c, d + 1):
            for u in range(a, b + 1):
                if Z[v, u] > z: continue
                q = ((u + .5 - x) / r[i]) ** 2 + ((v + .5 - y) / ry) ** 2
                if q >= 1: continue
                k = (1 - q) ** 2 * al[i]
                if lis[i]:
                    for j in range(3): I[v, u, j] += col[i, j] * k
                else:
                    for j in range(3): I[v, u, j] += (col[i, j] - I[v, u, j]) * k


# ---------- kuva ----------
class VarjoP:
    """Lampusta katsottu syvyyskuva (perspektiivi): mikä on lampun ja pisteen välissä. Kaikki, mikä on alle puolen metrin päässä lampusta, on lampun omaa runkoa."""
    def __init__(self, p, kohti, fov=100, n=900, lahi=.5): self.k = R.Kamera((p, kohti, 18 / math.tan(math.radians(fov / 2))), n, n); self.lahi = lahi; self.Z = np.full((n, n), 1e-9); self.I = np.zeros((n, n), np.int64); self.n = n
    def lisaa(self, V): U, N = _projisoi(V, self.k.c, self.k.R, self.n, self.n, self.k.k, self.lahi, 0.0); _indeksit(U, N, self.Z, self.I)
    def kopio(self): q = object.__new__(VarjoP); q.__dict__.update(self.__dict__); q.Z, q.I = self.Z.copy(), self.I.copy(); return q
    def testi(self, P):
        Q = (P - self.k.c) @ self.k.R.T; z = np.maximum(Q[:, 2], 1e-6); x, y = self.n / 2 + Q[:, 0] / z * self.k.k, self.n / 2 - Q[:, 1] / z * self.k.k; ok = (Q[:, 2] > .05) & (x > 1) & (x < self.n - 2) & (y > 1) & (y < self.n - 2); xi, yi = np.where(ok, x, 0).astype(int), np.where(ok, y, 0).astype(int); e = 1 / self.Z[yi, xi]; return ok & (e < z - .05 - .012 * z)


class VarjoA(R.Varjo):
    """Auringon varjokuva; bias kasvaa, kun aurinko on matalalla."""
    def lisaa(self, V):
        if len(V): q = self._p(V); I = np.zeros(self.Z.shape, np.int64); _indeksit(q, np.zeros(len(q), np.int64), self.Z, I)
    def testi(self, P): q = self._p(P); x, y = q[:, 0].astype(int), q[:, 1].astype(int); ok = (x >= 0) & (x < self.n) & (y >= 0) & (y < self.n); return ok & (self.Z[np.clip(y, 0, self.n - 1), np.clip(x, 0, self.n - 1)] > q[:, 2] + .10)


@njit(cache=True, fastmath=True)
def _paikat(Z, m, c, f, s, y, kk):
    """Kuvan pisteiden paikat maailmassa, vain merkityt pisteet."""
    H, W = Z.shape; n = 0
    for i in range(H):
        for j in range(W): n += m[i, j]
    P = np.empty((n, 3)); k = 0
    for i in range(H):
        for j in range(W):
            if m[i, j]:
                e = 1 / Z[i, j]; a, b = (j + .5 - W / 2) / kk, -(i + .5 - H / 2) / kk
                for q in range(3): P[k, q] = c[q] + e * (f[q] + s[q] * a + y[q] * b)
                k += 1
    return P


@njit(cache=True, fastmath=True)
def _normaalit(V):
    N = np.empty((len(V), 3))
    for i in range(len(V)):
        a0, a1, a2 = V[i, 1, 0] - V[i, 0, 0], V[i, 1, 1] - V[i, 0, 1], V[i, 1, 2] - V[i, 0, 2]; b0, b1, b2 = V[i, 2, 0] - V[i, 0, 0], V[i, 2, 1] - V[i, 0, 1], V[i, 2, 2] - V[i, 0, 2]; x, y, z = a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0; l = math.sqrt(x * x + y * y + z * z) + 1e-12; N[i, 0], N[i, 1], N[i, 2] = x / l, y / l, z / l
    return N


class Pinta:
    """Kuvan pisteiden paikka, normaali, väri, läpikuultavuus ja oma hehku. peili=True: sama maailma järven pinnan alta katsottuna eli heijastus."""
    def __init__(self, k, peili=False): self.k, self.peili = k, peili; h, w = k.h, k.w; self.Z = np.full((h, w), 1e-7); self.I = np.full((h, w), -1, np.int64); self.osat = []; self.n = 0
    def lisaa(self, V, C, L=0.0, E=None, N=None, maa=False):
        if not len(V): return
        V = np.asarray(V, float); n = _normaalit(V) if N is None else np.broadcast_to(np.asarray(N, float) / np.linalg.norm(N), (len(V), 3))
        W = V * [1, 1, -1] + [0, 0, 2 * ZW] if self.peili else V; U, nro = _projisoi(W, self.k.c, self.k.R, self.k.w, self.k.h, self.k.k, .06, 0.0); _indeksit(U, nro + self.n, self.Z, self.I); self.osat.append((n, np.broadcast_to(C, (len(V), 3)), np.broadcast_to(np.asarray(L, float), (len(V),)), np.zeros((len(V), 3)) if E is None else np.broadcast_to(E, (len(V), 3)), np.full(len(V), 1 if maa else 2 if N is not None else 0))); self.n += len(V)
    def valmis(self, kuvio=True):
        """Indeksit pisteiden arvoiksi: vain ne pisteet, joissa on jotain."""
        self.m = self.I >= 0; i = self.I[self.m]; N, C, L, E, G = (np.concatenate([o[j] for o in self.osat]) if self.osat else np.zeros((0, 3)) for j in range(5)); P = _paikat(self.Z, self.m, self.k.c, self.k.f, self.k.s, self.k.y, float(self.k.k))
        if self.peili: P = P * [1, 1, -1] + [0, 0, 2 * ZW]
        n = N[i]; v = P - self.k.c; n = np.where(((np.einsum("ij,ij->i", n, v) > 0) & (G[i] != 2))[:, None], -n, n); g = G[i] == 1; c = C[i].astype(np.float32).copy()
        if g.any(): q = P[g]; e = .12; nx, ny = (kor(q[:, 0] - e, q[:, 1]) - kor(q[:, 0] + e, q[:, 1])) / (2 * e), (kor(q[:, 0], q[:, 1] - e) - kor(q[:, 0], q[:, 1] + e)) / (2 * e); u = np.stack([nx, ny, np.ones(len(q))], 1); u /= np.linalg.norm(u, axis=1, keepdims=True); n = n.copy(); n[g] = u; c[g] = maan_vari(q[:, 0], q[:, 1], q[:, 2], u)
        ei = ~g
        if kuvio and ei.any(): q = P[ei]; c[ei] *= (.74 + .52 * kohina((q[:, 0] + .6 * q[:, 1]) * 5.0, q[:, 2] * 2.2, 1.0, 6))[:, None]
        self.P, self.N, self.A, self.L, self.E = P.astype(np.float32), n.astype(np.float32), c, L[i].astype(np.float32), E[i].astype(np.float32); return self


# ---------- laikut: tuli, savu, kipinät, roiskeet. Jokainen palauttaa (paikat, säteet, värit, peitto, lisäävä, korkeus) ----------
def _sat(n, siemen): return np.random.default_rng(siemen).random((n, 8))


def liekit(p, lev, kork, t, n=70, siemen=0, teho=1.0):
    """Tuli: nousevia laikkuja, valkokeltaisesta punaiseen."""
    g = _sat(n, siemen); f = (t * (1.1 + .9 * g[:, 0]) / max(.6, kork ** .5) + g[:, 1]) % 1; a = 6.3 * g[:, 2]; s = lev * np.sqrt(g[:, 3]) * (1 - .75 * f); x = p[0] + s * np.cos(a) + .10 * lev * np.sin(7 * t + 9 * g[:, 4] + 4 * f); y = p[1] + s * np.sin(a) + .10 * lev * np.cos(6 * t + 9 * g[:, 5]); z = p[2] + kork * f ** .85 * (.55 + .6 * g[:, 6] * (1 - np.sqrt(g[:, 3]) * .5)); r = lev * (.42 * (1 - f) ** .7 + .06) * (.7 + .6 * g[:, 7])
    u = f[:, None]; c = (np.array([.05, .42, 1.30]) * (1 - u) ** 1.7 + np.array([.004, .10, .85]) * u) * teho / (1 + .35 * kork) * (.55 + .75 * g[:, 4:5]); return np.stack([x, y, z], 1), r * .82, c, .42 * (1 - f) ** .8 * np.minimum(1, 8 * f + .4), np.ones(n, bool), 1.35 + .5 * g[:, 0]


def savu(p, lev, kork, t, n=60, siemen=0, vari=(.10, .10, .10), peitto=.10, tuuli=(.25, 0), nopeus=.16, kasvu=2.6):
    g = _sat(n, siemen + 50); f = (t * nopeus * (.7 + .6 * g[:, 0]) + g[:, 1]) % 1; a = 6.3 * g[:, 2]; s = lev * (g[:, 3] ** .5) * (.6 + kasvu * .5 * f); x = p[0] + s * np.cos(a) + tuuli[0] * kork * f ** 1.4 + .2 * lev * np.sin(.7 * t + 6 * g[:, 4]); y = p[1] + s * np.sin(a) + tuuli[1] * kork * f ** 1.4; z = p[2] + kork * f; r = lev * (.55 + kasvu * f) * (.7 + .6 * g[:, 5])
    c = np.asarray(vari, float) * (.75 + .5 * g[:, 6:7]); return np.stack([x, y, z], 1), r, c, peitto * np.minimum(1, 5 * f) * (1 - f) ** .7, np.zeros(n, bool), np.ones(n)


def kipinat(p, lev, kork, t, n=60, siemen=0, tuuli=(.3, 0), teho=1.0):
    g = _sat(n, siemen + 90); f = (t * (.35 + .4 * g[:, 0]) + g[:, 1]) % 1; a = 6.3 * g[:, 2]; s = lev * g[:, 3] * (1 + 1.5 * f); x = p[0] + s * np.cos(a) + tuuli[0] * kork * f ** 1.5 + .25 * np.sin(5 * t * g[:, 4] + 9 * g[:, 5]) * f; y = p[1] + s * np.sin(a) + tuuli[1] * kork * f ** 1.5 + .25 * np.cos(4 * t * g[:, 4] + 7 * g[:, 6]) * f; return np.stack([x, y, p[2] + kork * f * (.5 + .7 * g[:, 7])], 1), .018 + .016 * g[:, 0], np.array([.3, 1.6, 4.5]) * teho * (1 - .6 * f[:, None]), 1 - f ** 3, np.ones(n, bool), np.ones(n)


def roiske(p, ika, voima=1.0, suunta=None, n=70, siemen=0, vari=(1, 1, 1), kesto=1.5):
    """Vesi lentää: pisarat heittoratana. suunta = (x, y) työntää sivulle, voima = nousunopeus noin 3 m/s kertaa voima."""
    if not 0 <= ika < kesto * max(1, voima ** .7) + .3: return None
    g = _sat(int(2.4 * n * max(1, voima)), siemen + 7); a = 6.3 * g[:, 0]; ku = 1.15 * g[:, 2] ** .8; no = 3.6 * voima ** .72 * (.25 + .75 * np.sqrt(g[:, 1])); v0 = no * np.cos(ku); sv = no * np.sin(ku) * .75; d = np.zeros(2) if suunta is None else np.asarray(suunta, float); vx, vy = sv * np.cos(a) + d[0] * (.4 + g[:, 3]), sv * np.sin(a) + d[1] * (.4 + g[:, 3]); z = p[2] + v0 * ika - 4.9 * ika ** 2; ok = z > ZW - .05
    return np.stack([p[0] + .12 * voima * np.cos(a) + vx * ika, p[1] + .12 * voima * np.sin(a) + vy * ika, z], 1)[ok], ((.007 + .030 * g[:, 4] ** 4) * voima ** .35 * (1 + .9 * ika))[ok], np.tile(np.asarray(vari, float), (int(ok.sum()), 1)), (.85 * np.ones(len(g)) * max(0, 1 - ika / (kesto * max(1, voima ** .7) + .3)) ** .5)[ok], np.zeros(int(ok.sum()), bool), np.full(int(ok.sum()), 1.3)


def yhteen(L):
    L = [q for q in L if q is not None and len(q[0])]
    return tuple(np.concatenate([q[j] for q in L]) for j in range(6)) if L else None


# ---------- poika ----------
class Poika(R.T.Poika):
    """Sama keho kuin kohtauksissa 1-5; tukka, paita ja housut ovat lepoasennossa ihon päällä. Kasvoissa vain silmät, kulmat ja suu: tunteen lukee pään asennosta."""
    def __init__(self):
        super().__init__(); n = len(self.v); N = self._normaali(self.v); osuus = np.zeros((n, 4)); lkm = np.zeros(n)
        for i in range(3): np.add.at(osuus, (self.F[:, i], self.vari), 1); np.add.at(lkm, self.F[:, i], 1)
        o = osuus / np.maximum(lkm, 1)[:, None]; x, y, z = self.v.T; tukka = o[:, 2] * ss(1.20, 1.30, y); r = np.random.default_rng(4); self.v = self.v + N * (.014 * o[:, 1] * ss(1.13, 1.09, y) + .010 * o[:, 0])[:, None] + N * (tukka * (.018 + .010 * np.sin(38 * x + 9 * y) * np.sin(31 * z + 5 * y)))[:, None]; self.kasi = (np.abs(x[self.F]).mean(1) > .27) & (self.vari != 1); self.naama = (self.vari == 3) & (y[self.F].mean(1) > 1.12)
        e = self.luut["eye.L"]["paa"]; pin = lambda a, b: float(z[(np.abs(x - a) < .012) & (np.abs(y - b) < .012)].max()) if ((np.abs(x - a) < .012) & (np.abs(y - b) < .012)).any() else .13; self.pin = pin; self.ey = float(e[1]); self.ex = float(e[0]); self.kasvot = {i: self._kasvo(i) for i in ("kiinni", "auki", "hymy", "suru", "alas")}
        tf = np.flatnonzero((self.vari == 2) & (y[self.F].mean(1) > 1.21)); g = np.random.default_rng(8); q_ = g.choice(tf, 760); a_ = self.v[self.F[q_]].mean(1); n_ = N[self.F[q_]].mean(1); al_ = np.array([0, -1.0, 0]) - n_ * (n_ @ np.array([0, -1.0, 0]))[:, None] + g.normal(0, .42, (760, 3)); al_ /= np.linalg.norm(al_, axis=1, keepdims=True); o_ = np.cross(n_, al_); o_ /= np.linalg.norm(o_, axis=1, keepdims=True) + 1e-9; pi_ = g.uniform(.03, .062, (760, 1)); self.suortuvat = np.stack([a_ - o_ * .0075, a_ + o_ * .0075, a_ + al_ * pi_ + n_ * g.uniform(.001, .013, (760, 1))], 1); ed = self.suortuvat[:, :, 2].max(1) > .055; self.suortuvat[ed, 2, 1] = np.maximum(self.suortuvat[ed, 2, 1], self.ey + .024 + g.uniform(0, .02, int(ed.sum()))); self.suovari = g.uniform(.72, 1.25, (760, 1))
        ym = []; m = np.abs(y - .748) < .02
        for a in np.linspace(0, 2 * math.pi, 25): k = np.abs((np.arctan2(z[m] + .01, x[m]) - a + math.pi) % (2 * math.pi) - math.pi) < .25; q = np.hypot(x[m][k & (np.abs(x[m]) < .2)], z[m][k & (np.abs(x[m]) < .2)] + .01); s = (q.max() if len(q) else .11) + .010; ym.append((s * math.cos(a), s * math.sin(a) - .01))
        ym = np.array(ym); A, B = np.stack([ym[:, 0], np.full(25, .730), ym[:, 1]], 1), np.stack([ym[:, 0], np.full(25, .764), ym[:, 1]], 1); self.vyo = np.concatenate([np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)])
        tu, pu = R.tuppi_verkko(); s0 = np.array([-.135, .745, -.080]); self.tuppi, self.puukko = ((q - s0) * [1.05, 1.75, 1.5] + s0 - [.002, 0, 0] for q in (tu, pu)); g = np.random.default_rng(3); self.vita = np.array([[[-.150 + .006 * j, .755, -.11 + .012 * j], [-.150 + .006 * j, .755, -.095 + .012 * j], [-.178 - .012 * j, .50 + .05 * j, -.13 + .03 * j]] for j in range(4)])

    def _kasvo(self, i):
        L = []; ey, ex = self.ey, self.ex
        def lap(x, y, a, b, vari, kal=0.0, n=8, taso=0.0):
            z = self.pin(x, y) + .0035 + taso; k = np.arange(n + 1) * 2 * math.pi / n; p = np.stack([x + a * np.cos(k) * math.cos(kal) - b * np.sin(k) * math.sin(kal), y + a * np.cos(k) * math.sin(kal) + b * np.sin(k) * math.cos(kal), np.full(n + 1, z)], 1); L.append((np.stack([np.tile([x, y, z + .001], (n, 1)), p[:-1], p[1:]], 1), np.tile(vari, (n, 1))))
        for s in (-1, 1):
            if i != "alas": lap(s * ex, ey - .004, .0118, .0064, (206, 212, 216)); lap(s * ex, ey - .004, .0066, .0064, (66, 54, 46), 0.0, 8, .0022)
            else: lap(s * ex, ey - .008, .0125, .0026, (70, 78, 104))
            lap(s * ex, ey + .019, .0130, .0019, (104, 146, 182), s * (-.22 if i in ("suru", "auki", "alas") else .06))
        su = ey - .075; lap(0, su, *{"kiinni": (.017, .0028), "auki": (.014, .0145), "hymy": (.021, .0036), "suru": (.016, .0030), "alas": (.016, .0028)}[i], (74, 78, 150) if i != "auki" else (40, 34, 74)); return np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L])

    def nyt(self, e, i, ilme="kiinni", tuppi="tyhja", noki=0.0, marka=0.0, tu_heilu=0.0):
        """Hänen kaikki kolmionsa ruudulla i: [(kolmiot, väri lineaarisena, läpikuultavuus)]."""
        V = self.karjet(e, i)[self.F]; C = lin(R.T.VARIT)[self.vari] * 1.0; C[self.vari == 1] = rgb(236, 234, 228) * (1 - .28 * marka); C[self.vari == 2] = rgb(222, 188, 122) * (1 - .45 * marka); C[self.vari == 0] = rgb(84, 74, 66) * (1 - .4 * marka); C[self.vari == 3] = rgb(204, 146, 114)
        if noki: C[self.kasi] = C[self.kasi] * (1 - noki) + rgb(24, 22, 22) * noki; C[self.vari == 1] *= 1 - .62 * noki; C[self.vari == 2] *= 1 - .55 * noki; C[self.naama] *= 1 - .35 * noki
        L = np.where(self.vari == 2, .45, np.where(self.vari == 1, .15, 0.0)); O = [(V, C, L)]; P = {l: p[i] for l, p in e.P().items() if l in ("root", "head")} if not hasattr(e, "_pp") else {l: e._pp[l][i] for l in ("root", "head")}
        f = lambda x, l: ((x - self.luut[l]["paa"]) @ e.G[l][i].T + P[l]) @ T.C.T; q = self.kasvot[ilme]; O.append((f(q[0], "head"), lin(q[1]) * (1 - .3 * noki), 0.0)); O.append((f(self.suortuvat, "head"), rgb(222, 188, 122) * (1 - .45 * marka) * (1 - .55 * noki) * self.suovari, .45)); O.append((f(self.vyo, "root"), np.tile(rgb(92, 62, 40), (len(self.vyo), 1)), 0.0)); k = tu_heilu; X = np.array([[1, 0, 0], [0, math.cos(k), -math.sin(k)], [0, math.sin(k), math.cos(k)]]); s0 = np.array([-.135, .745, -.080]); tk = lambda q: (q - s0) @ X.T + s0
        O.append((f(tk(self.tuppi), "root"), np.tile(rgb(112, 72, 42) * (1 - .3 * marka), (len(self.tuppi), 1)), 0.0))
        if tuppi == "puukko": y = self.puukko[:, :, 1].mean(1); O.append((f(tk(self.puukko), "root"), np.where((y < .772)[:, None], rgb(240, 190, 64) * 1.3, rgb(168, 112, 58)), 0.0))
        if tuppi == "vita": O.append((f(tk(self.vita), "root"), np.tile(rgb(70, 170, 60), (len(self.vita), 1)), .3))
        self.tuppikulmat = f(tk(np.array([[-.183, .722, -.105], [-.183, .722, -.062], [-.180, .575, -.062], [-.180, .575, -.105]])), "root"); return O


# ---------- tekstit pintaan ----------
@lru_cache(8)
def teksti(s, vari=(24, 26, 30), kierto=False):
    im = np.zeros((90, 420, 4), np.uint8); w = cv2.getTextSize(s, cv2.FONT_HERSHEY_TRIPLEX, 2.1, 5)[0][0]; m = np.zeros((90, 420), np.uint8); cv2.putText(m, s, ((420 - w) // 2, 68), cv2.FONT_HERSHEY_TRIPLEX, 2.1, 255, 5, cv2.LINE_AA); im[..., :3] = vari; im[..., 3] = m; return np.rot90(im, int(kierto)).copy() if kierto else im


@lru_cache(1)
def ukot():
    """Kaarnaan raaputettu sotajoukko: tikku-ukkoja miekkoineen ja keihäineen (hänen vanhat piirroksensa)."""
    im = np.zeros((420, 560, 4), np.uint8); im[..., :3] = (30, 44, 66); m = np.zeros((420, 560), np.uint8); r = np.random.default_rng(5)
    def v(a, b, p=4): cv2.line(m, tuple(int(q) for q in a), tuple(int(q) for q in b), 255, p, cv2.LINE_AA)
    for j in range(9):
        x, y = 60 + (j % 5) * 108 + (54 if j > 4 else 0) + r.integers(-10, 10), 118 + 200 * (j // 5) + r.integers(-12, 12); k = r.uniform(.85, 1.15); cv2.circle(m, (int(x), int(y - 52 * k)), int(13 * k), 255, 4, cv2.LINE_AA); v((x, y - 38 * k), (x, y + 14 * k)); v((x, y + 14 * k), (x - 17 * k, y + 56 * k)); v((x, y + 14 * k), (x + 17 * k, y + 56 * k)); v((x, y - 22 * k), (x + 32 * k, y - 34 * k)); v((x, y - 22 * k), (x - 24 * k, y + 2 * k))
        if j % 2: v((x + 32 * k, y - 96 * k), (x + 32 * k, y + 44 * k), 3); v((x + 32 * k, y - 104 * k), (x + 24 * k, y - 84 * k), 3); v((x + 32 * k, y - 104 * k), (x + 40 * k, y - 84 * k), 3)
        else: v((x + 32 * k, y - 34 * k), (x + 50 * k, y - 84 * k), 4); v((x + 27 * k, y - 46 * k), (x + 45 * k, y - 40 * k), 3)
    im[..., 3] = m; return im


def tarra(I, Z, k, nurkat, im, kirkkaus=1.0):
    """Teksti nelikulmioon (vasen ylä, oikea ylä, oikea ala, vasen ala), kun se on näkyvissä ja kameraan päin."""
    Q = (np.asarray(nurkat, float) - k.c) @ k.R.T
    if Q[:, 2].min() < .05: return
    P = np.stack([k.w / 2 + Q[:, 0] / Q[:, 2] * k.k, k.h / 2 - Q[:, 1] / Q[:, 2] * k.k], 1); al = (P[1, 0] - P[0, 0]) * (P[3, 1] - P[0, 1]) - (P[1, 1] - P[0, 1]) * (P[3, 0] - P[0, 0])
    if al < 12 or P.max(0)[0] < 0 or P.max(0)[1] < 0 or P.min(0)[0] > k.w or P.min(0)[1] > k.h: return
    h, w = im.shape[:2]; X = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(P)); m = cv2.warpPerspective(im[..., 3], X, (k.w, k.h), flags=cv2.INTER_AREA).astype(np.float32) / 255; z = 1 / Q[:, 2].mean(); m *= Z < z * 1.06 + .02; I[:] = I * (1 - m[..., None]) + lin(im[0, 0, :3]) * kirkkaus * m[..., None]


# ---------- kuvaus: yksi kuva alusta loppuun ----------
def maaverkko(k, kes):
    """Maan pinta säteittäin kamerasta: tarkin lähellä ja siellä, minne katsotaan."""
    f = k.f; suu = math.atan2(f[0], f[1]); fov = math.atan(k.w / 2 / k.k) + .12; ylos = abs(f[2]) > .55 or k.c[2] > 9
    th = np.linspace(-math.pi, math.pi, 420) if ylos else suu + np.linspace(-fov * 1.15, fov * 1.15, 300); d = max(2.0, math.hypot(kes[0] - k.c[0], kes[1] - k.c[1])); r = np.unique(np.concatenate([np.geomspace(.004 if ylos else .15, 2600, 230), np.linspace(max(.2, d - 6), d + 6, 60), np.linspace(.2, 1.4 * d, 60)])); X, Y = k.c[0] + r[:, None] * np.sin(th), k.c[1] + r[:, None] * np.cos(th); Z = kor(X, Y)
    p = np.stack([X, Y, Z], -1); return np.concatenate([np.stack([p[:-1, :-1], p[1:, :-1], p[1:, 1:]], -2).reshape(-1, 3, 3), np.stack([p[:-1, :-1], p[1:, 1:], p[:-1, 1:]], -2).reshape(-1, 3, 3)])


def heina(k, kes, n=80000, urat=(), lako=(), pituus=1.0, siemen=8, polku=None):
    """Heinänkorret siellä, minne kamera näkee: (kolmiot, värit, pituudet, paikat, ajat jolloin hän kulkee yli)."""
    r = np.random.default_rng(siemen); f = k.f; suu = math.atan2(f[0], f[1]); fov = math.atan(k.w / 2 / k.k) + .06; d = math.hypot(kes[0] - k.c[0], kes[1] - k.c[1]); korkea = k.c[2] - float(kor(*k.c[:2]))
    if korkea > 9 or f[2] < -.8: m = max(8, .62 * k.w / k.k * np.linalg.norm(np.array([*kes, float(kor(*kes))]) - k.c)); x, y = kes[0] + r.uniform(-m, m, n), kes[1] + r.uniform(-m, m, n)
    else: a = n * 3 // 5; q = np.exp(r.uniform(math.log(.7), math.log(min(80, max(22, 1.8 * d))), a)); th = suu + r.uniform(-fov, fov, a); s = min(14, max(4, .55 * d)) * np.sqrt(r.random(n - a)); u = r.uniform(0, 6.3, n - a); x, y = np.r_[k.c[0] + q * np.sin(th), kes[0] + s * np.cos(u)], np.r_[k.c[1] + q * np.cos(th), kes[1] + s * np.sin(u)]
    dm, dv, _, _ = etaisyys(x, y); a_, b_ = maella(x, y); z = kor(x, y); me = metsaa(x, y); rin = (np.abs(a_) < 31) & (b_ > 5) & (z > .8); e = np.sqrt((x - k.c[0]) ** 2 + (y - k.c[1]) ** 2 + (z - k.c[2]) ** 2)
    ok = (dm > 1.6 + 1.6 * r.random(n)) & (e > .9) & (viivalle(x, y, TIE) > 1.6) & (np.hypot((x + 14.5) / 1.2, (y - 46) / 1.6) > 4.6) & (viivalle(x, y, KOTIPOLKU) > .42) & ~((x > -8.8) & (x < 4.8) & (y > 46.4) & (y < 53.6)) & ~((np.abs(a_) < 7) & (np.abs(b_) < 5.5) & (z > 12)) & (np.hypot(x - NUOTIO[0] + .6, y - NUOTIO[1] - .4) > 2.0 + .4 * np.sin(5 * np.arctan2(y - NUOTIO[1], x - NUOTIO[0]))) & (viivalle(x, y, METSAPOLKU) > .38)
    jy = np.hypot(kor(x + .4, y) - kor(x - .4, y), kor(x, y + .4) - kor(x, y - .4)) / .8; ok &= jy < .52
    h = np.where(rin, r.uniform(.55, .95, n), r.uniform(.40, .78, n)); h = np.where(me > .4, h * .28, h) * np.clip(dm / 9, .3, 1) * pituus
    h = h * (np.clip((e - 1.0) / 3.2, .22, 1) if korkea < 1.25 else 1)
    for u in urat: h = np.where(viivalle(x, y, u) < .27, h * .16, h)
    for u, v, s in lako: h = h * np.clip((np.hypot(x - u, y - v) - s) / .25, .10, 1)
    x, y, z, h, e, rin, me = (q[ok] for q in (x, y, z, h, e, rin, me)); n = len(x); g = r.uniform(0, 6.3, n); w = .006 + .00105 * e; lt = r.normal(0, .15, (n, 2)) * h[:, None] + np.array([.05, .03]); V = np.stack([np.stack([x - w * np.cos(g), y - w * np.sin(g), z - .02], 1), np.stack([x + w * np.cos(g), y + w * np.sin(g), z - .02], 1), np.stack([x + lt[:, 0], y + lt[:, 1], z + h], 1)], 1)
    C = np.where(rin[:, None], rgb(222, 180, 92), np.where((r.random(n) < .35)[:, None], rgb(186, 172, 96), rgb(136, 150, 70))) * r.uniform(.6, 1.2, (n, 1)); C = np.where(me[:, None] > .4, rgb(82, 104, 52) * r.uniform(.6, 1.1, (n, 1)), C); T_ = np.full(n, 1e9)
    if polku is not None and len(polku): from scipy.spatial import cKDTree; dd, j = cKDTree(polku[:, 1:3]).query(np.stack([x, y], 1)); T_ = np.where(dd < .26, polku[j, 0], 1e9)
    return V, C, h, T_


def puskurit(k, puskurit_=(), kohti=None, raja=2.4):
    """Puut, jotka ovat kuvassa eivätkä kameran ja kohteen välissä."""
    P = puut(); c = k.c; d = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); f = np.stack([P[:, 0] - c[0], P[:, 1] - c[1]], 1) @ (k.f[:2] / max(1e-6, np.hypot(*k.f[:2]))); ok = (d > np.where(P[:, 3] == 0, .8 + .30 * P[:, 2], 1.0)) & ((f > -6) | (d < 30))
    if kohti is not None: u = np.array(kohti, float)[:2] - c[:2]; s = np.clip(((P[:, 0] - c[0]) * u[0] + (P[:, 1] - c[1]) * u[1]) / (u @ u + 1e-9), 0, 1); v = np.hypot(P[:, 0] - c[0] - s * u[0], P[:, 1] - c[1] - s * u[1]); ok &= v > np.minimum(raja, .5 + .25 * P[:, 2]) * np.where(P[:, 3] == 0, 1, np.where(P[:, 3] == 3, 0, .4))
    L = []
    zz = _puiden_z()
    for i in np.flatnonzero(ok): L.append(puu(*P[i, :3], int(P[i, 3]), np.random.default_rng(int(i)), d[i] > 45, zz[i]))
    return (np.concatenate([q[0] for q in L]), lin(np.concatenate([q[1] for q in L]))) if L else (np.zeros((0, 3, 3)), np.zeros((0, 3)))


def kaukomaa(kes):
    g = []
    for x, y, r, h in ((-560, 900, 420, 26), (260, 1250, 560, 32), (-1150, 700, 420, 30), (-160, 1900, 900, 44), (900, 900, 420, 30), (-1500, 1600, 800, 50)): V, C = R.pallo(x, y, ZW - 2, r, (104, 104, 80), h, 24); V = V * 1.0; g.append((V, lin(C)))
    return np.concatenate([q[0] for q in g]), np.concatenate([q[1] for q in g])


_d = np.random.default_rng(21); LAM = np.array([5.2, 3.1, 1.9, 1.15, .62, .37, .21, .12]); W8 = np.array([.55, .38, .26, .16, .9, .55, .30, .16]); _a = np.radians(140 + _d.uniform(-42, 42, 8)); DIRS = np.stack([np.sin(_a), np.cos(_a)], 1)


def poimi(I, x, y):
    """Kuvan väri pisteistä (x, y): remap tuhannen pisteen riveinä, koska yksi rivi saa olla enintään 32 767 pistettä."""
    n = len(x); m = -(-n // 1000) * 1000; a, b = (np.resize(np.float32(q), m).reshape(-1, 1000) for q in (x, y)); return cv2.remap(I, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, I.shape[2])[:n]


def kuwahara(I, r=3):
    """Maalarin sivellin: jokainen piste saa tasaisimman neljänneksen värin."""
    G = I.mean(-1); n = r + 1; h, w = G.shape; J_ = cv2.copyMakeBorder(I, r, r, r, r, cv2.BORDER_REFLECT); K_ = cv2.copyMakeBorder(G, r, r, r, r, cv2.BORDER_REFLECT); m = cv2.boxFilter(J_, -1, (n, n), anchor=(0, 0), borderType=cv2.BORDER_REFLECT); a = cv2.boxFilter(K_, -1, (n, n), anchor=(0, 0), borderType=cv2.BORDER_REFLECT); b = cv2.boxFilter(K_ * K_, -1, (n, n), anchor=(0, 0), borderType=cv2.BORDER_REFLECT); v = b - a * a
    paras = None
    for dy, dx in ((0, 0), (0, r), (r, 0), (r, r)):
        vv, mm = v[dy:dy + h, dx:dx + w], m[dy:dy + h, dx:dx + w]
        if paras is None: paras, ulos = vv.copy(), mm.copy()
        else: q = vv < paras; paras[q] = vv[q]; ulos[q] = mm[q]
    return ulos


def ura_nauha(X, lev, vaalea=False):
    """Painunut ura nauhana maan yllä (vain kuviin, jotka katsotaan ylhäältä)."""
    X = np.asarray(X, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; u = np.linspace(0, l[-1], max(3, int(l[-1] / .5))); x, y = np.interp(u, l, X[:, 0]), np.interp(u, l, X[:, 1]); d = np.stack([np.gradient(x), np.gradient(y)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; w = lev * (1 + .25 * np.sin(1.7 * u))[:, None]; o = np.stack([-d[:, 1], d[:, 0]], 1) * w; z = kor(x, y) + .42; A, B = np.stack([x + o[:, 0], y + o[:, 1], z], 1), np.stack([x - o[:, 0], y - o[:, 1], z], 1); V = np.concatenate([np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)]); return V, np.tile(rgb(236, 226, 160) if vaalea else rgb(206, 196, 122), (len(V), 1)), .3, None, (0, 0, 1)


def _ajo(T_, A, t):
    """Kamera-ajo ison taulun yli: pehmeä käyrä annettujen hetkien kautta."""
    T_ = np.asarray(T_, float); return np.array([float(M.pchip(T_, A[:, j], np.array([np.clip(t, T_[0], T_[-1])]))[0]) for j in range(3)])


class Kuvaus:
    """Yksi kuva. q: t0, t1, kamera, rajaus=((x, y, leveys) alku, loppu), e = pojan liike (tai None), muunna = (kierto, x, y, z) liikkeen omista mitoista kartalle, sekä otoksen lisät (raaka_otokset.py)."""
    def __init__(self, q, pk, w=960):
        self.q, self.pk = q, pk; ra = q.get("rajaus", ((.5, .5, 1.0), (.5, .5, .95))); self.ra = np.array(ra, float); W = int(round(w / min(1.0, self.ra[:, 2].min()) / 4) * 4); self.W = min(W, int(1.75 * w)); self.k = k = R.Kamera(q["kamera"], self.W, int(self.W * q.get("suhde", 2 / 3) / 2) * 2); self.ulos = w; self.pohja = k.c[2] < ZW; e = q.get("e"); t0 = q["t0"]
        if q.get("tuppikuva") and e is not None:
            et_, ku_, yl_, mm_ = q["tuppikuva"]; i_ = e.n // 2; pk.nyt(e, i_, tu_heilu=q.get("tupen_kulma", 0.0)); K_ = pk.tuppikulmat.mean(0); g_ = e.G["root"][i_]; o_ = T.C @ (g_ @ np.array([-1.0, 0, 0])); b_ = T.C @ (g_ @ np.array([0, 0, -1.0])); mk_ = math.radians((q.get("muunna") or (0,))[0]); kr_ = np.array([[math.cos(mk_), -math.sin(mk_), 0], [math.sin(mk_), math.cos(mk_), 0], [0, 0, 1]]); o_, b_ = (kr_ @ np.array([a[0], a[1], 0]) / (np.hypot(a[0], a[1]) + 1e-9) for a in (o_, b_)); K_ = self._kartalle(K_, i_) + [0, 0, float(self._nosto(float(e.t[i_]))) if q.get("vesiraja") or q.get("syvyys") else 0]; q["kamera"] = (tuple(K_ + et_ * (math.cos(math.radians(ku_)) * o_ + math.sin(math.radians(ku_)) * b_) + [0, 0, yl_]), tuple(K_), mm_); self.k = k = R.Kamera(q["kamera"], self.W, int(self.W * q.get("suhde", 2 / 3) / 2) * 2)
        self.kes = np.array(q["kes"], float) if "kes" in q else np.array(q["poika"], float) if q.get("poika") is not None else np.array(q["kamera"][1][:2], float); self.G, self.H = Pinta(k), None; G = self.G; self.cache, self.varjot = {}, {}; self.lisa = []; tt = tila((q["t0"] + q["t1"]) / 2); self.kiinteat = []
        vanha = q.get("vanha")
        if vanha: self._vanha(vanha)
        else:
            maa = maaverkko(k, self.kes); G.lisaa(maa, np.array([.1, .1, .1]), 0.0, maa=True); V = []; self.korjaus = None
            if q.get("oma_maa") and e is not None: r_ = e.P()["root"]; m_ = q.get("muunna") or (0, 0, 0, 0); X_, Y_ = self._kartalle(np.stack([r_[:, 0], -r_[:, 2], r_[:, 1]], 1), None)[:, :2].T; self.korjaus = M.gauss(kor(X_, Y_) - m_[3] - np.asarray(OT.korkeus(q["oma_maa"], r_[:, 0], -r_[:, 2]), float), 4)
            if not self.pohja:
                PV, PC = puskurit(k, kohti=q.get("vapaa", self.kes), raja=q.get("raja", 2.4)); V.append((PV, PC, .35)); V.append((*kaukomaa(k.c), 0.0)); esi = [mokki(False), koti(), nuotio(), postilaatikko(), manty(), kori(), lauta(10) if t0 > cue("valo_osuu_lautaan", -8) else [], [R.pallo(*KIVI, float(kor(*KIVI)) + .02, .62, (140, 146, 154), .44, 14)]] + ([[R.pallo(*alusta(a, b), ZW - .02, s, (128, 134, 142), .8 * s, 9) for a, b, s in ((-1.95, 1.05, .34), (-2.55, 1.55, .50), (-1.9, 2.0, .20), (-2.9, .2, .45), (-2.2, -.45, .24), (5.9, .1, .30), (5.2, -1.3, .27), (-3.6, -1.6, .85), (-4.6, -.9, 1.0), (-3.2, -2.9, .7))]])
                for o in esi:
                    if not o: continue
                    c = np.mean([p[0].reshape(-1, 3).mean(0) for p in o], 0)
                    if np.linalg.norm(c - k.c) < (230 if o is esi[0] or o is esi[1] else 90): V.append((np.concatenate([p[0] for p in o]), lin(np.concatenate([p[1] for p in o])), 0.0))
                self.ruoko_elaa = cue("liekki_lahtee_vallia_pitkin") - .5 < q["t1"] and t0 < cue("kahlaa_pimeaan", 5); self.ruoko_nakyy = np.linalg.norm(k.c[:2] - [0, 98]) < 90
                if self.ruoko_nakyy and not self.ruoko_elaa: a = ruoko_nyt(t0, q["kamera"], q.get("vapaa", self.kes), kasa=self._kasa(t0)); V.append((a[0], a[1], .5)); V[-1] = (a[0], np.concatenate([a[1]]), .5)
            else: self.ruoko_elaa = self.ruoko_nakyy = False
            if not self.pohja and np.linalg.norm(k.c - [*PUUKKO, -2.8]) < 16 and cue("kasvot_odottaa") < t0 < cue("loppusointu_3_sukellus"): o_ = puukko((*PUUKKO, float(kor(*PUUKKO)) + .045), 205, .04) + vidat(t0); V.append((np.concatenate([a[0] for a in o_]), lin(np.concatenate([a[1] for a in o_])), .3))
            for a in q.get("kiinteat", ()): V.append((a[0], lin(a[1]) if a[1].max() > 3 else a[1], 0.0))
            for a in V: G.lisaa(*a); self.kiinteat.append(a)
            self.maa = maa; polku = q.get("kulku")
            if e is not None and q.get("ura", True): p = self._reitti(e); polku = np.stack([e.t[::2], p[::2, 0], p[::2, 1]], 1)
            self.H = heina(k, self.kes, 90000, q.get("urat", ()), q.get("lako", ()), q.get("heina", 1.0), polku=polku) if not self.pohja and q.get("heina", 1.0) > 0 else None
            if self.H is not None and len(self.H[0]) < 40: self.H = None
        if q.get("puuskat"): self.puuskat = [(i, np.array(p_["reitti"], float), p_) for i, p_ in enumerate(OT.TUULET)]
        self.tuuli = q.get("tuuli", lambda t: .5)
        if not callable(self.tuuli): v_ = self.tuuli; self.tuuli = lambda t: v_
        self.elava_heina = self.H is not None and (max(self.tuuli(t0), self.tuuli(q["t1"])) > .02 or (self.H[3] < 1e8).any())
        if self.H is not None and not self.elava_heina: G.lisaa(self.H[0], self.H[1], .75, N=(0, -.25, 1))
        G.valmis(); self.M = None; h_, w_ = k.h, k.w; a, b = np.meshgrid(np.arange(w_) + .5, np.arange(h_) + .5); self.D = (k.f + k.s * ((a - w_ / 2) / k.k)[..., None] - k.y * ((b - h_ / 2) / k.k)[..., None]).astype(np.float32); self.Dn = self.D / np.linalg.norm(self.D, axis=-1, keepdims=True); self.vetta = not vanha and not self.pohja and k.c[2] > ZW and (self.D[..., 2] < 0).any()
        if self.vetta:
            s = (ZW - k.c[2]) / np.minimum(self.D[..., 2], -1e-6); self.s0 = np.where(self.D[..., 2] < -1e-5, s, 1e9); nak = self.s0 < 1 / G.Z; self.vetta = bool(nak.mean() > .0005) or pilvi(q["t1"]) > .9
        if self.vetta: self.M = Pinta(k, True); [self.M.lisaa(*a) for a in self.kiinteat]; self.M.lisaa(maa[maa[:, :, 2].min(1) > ZW - .15], np.array([.1, .1, .1]), 0.0, maa=True); self.M.valmis()
        self.renkaat = self._renkaat() if e is not None else np.zeros((0, 4)); self._taivas()

    # --- pojan paikka ---
    def _reitti(self, e): r = e.P()["root"]; P = np.stack([r[:, 0], -r[:, 2], r[:, 1]], 1); return self._kartalle(P, None)
    def _kartalle(self, P, i):
        m = self.q.get("muunna")
        if m is None: Q = np.asarray(P, float).copy()
        else: c, s = math.cos(math.radians(m[0])), math.sin(math.radians(m[0])); Q = np.stack([m[1] + c * P[..., 0] - s * P[..., 1], m[2] + s * P[..., 0] + c * P[..., 1], P[..., 2] + m[3]], -1)
        return Q
    def _kavelyheilu(self, e, i): L_ = e.L; v_ = float(np.linalg.norm((L_[min(e.n - 1, i + 3)] - L_[max(0, i - 3)])[[0, 2]]) * 4); return .16 * min(1.6, v_) * math.sin(2 * math.pi * 1.7 * float(e.t[i])) + .10 * min(1.5, v_)
    def _nosto(self, t):
        n = self.q.get("nosto"); sy = self.q.get("syvyys"); e = self.q.get("e")
        if getattr(self, "korjaus", None) is not None: return float(np.interp(t, e.t, self.korjaus))
        vr = self.q.get("vesiraja")
        if vr is not None:
            if not hasattr(self, "_vr"): P_ = e.P(); z_ = np.minimum(P_["foot.L"][:, 1], P_["foot.R"][:, 1]); self._vr = ZW - vr - (float(np.median(z_)) - .055)
            return self._vr + (float(np.interp(t, [a for a, _ in n], [b for _, b in n])) if n else 0.0)
        if sy: r = self._reitti(e); i = int(np.clip(round((t - e.t[0]) * 24), 0, e.n - 1)); x, y = r[i, :2]; oma = -.10 - .055 * max(0, float(-math.sin(math.radians(40)) * (x + 20) + math.cos(math.radians(40)) * (y - 77)) - .8); return -min(ZW - float(kor(x, y)), sy(t)) - oma
        return float(np.interp(t, [a for a, _ in n], [b for _, b in n])) if n else 0.0
    def _vanhat_kappaleet(self, t):
        """Lauta, tikut, nuori koivu ja hirvi samasta koodista kuin kohtauksissa 3-5 (raaka.Otos.liikkuvat)."""
        if not hasattr(self, "_vo"): o = self._vo = object.__new__(R.Otos); o.q = {a: b for a, b in self.q["vanhat_kappaleet"].items() if a not in ("irti", "lento")}; o.e = None; o.UB = None; o.maa = o.q["maa"]; o.pk = self.pk; o.o = None
        import types
        self._vo.o = types.SimpleNamespace(t=[t]); V, C = self._vo.liikkuvat(0)
        if not len(V): return []
        return [(self._kartalle(V.reshape(-1, 3), 0).reshape(-1, 3, 3), lin(np.clip(C, 0, 255)), .2)]
    def _kasa(self, t): return float(np.interp(t, [cue("potku_1_pieni"), cue("potku_2_isompi_kasa"), cue("viha_potku_1"), cue("viha_potku_3"), cue("valli_kaatuu"), cue("valli_kaatuu", 1.5)], [.1, .3, .45, .7, .8, 1.0]))

    def _renkaat(self):
        """Vesi reagoi aina, kun jalka liikkuu siinä: rengas joka askeleesta, seisovasta heikko."""
        e = self.q["e"]; P = e.P(); L = []; e._pp = P
        for p in "LR":
            v = P[f"foot.{p}"]; V = self._kartalle(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), None); va = np.linalg.norm(np.gradient(V[:, :2], axis=0), axis=1) * 24; pohja = kor(V[:, 0], V[:, 1]); vii = -9
            for i in range(0, e.n, 2):
                if pohja[i] < ZW - .05 and e.t[i] - vii > (.30 if va[i] > .5 else 1.9): L.append((V[i, 0], V[i, 1], e.t[i], .012 * min(1.6, .35 + va[i]))); vii = e.t[i]
        return np.array(L).reshape(-1, 4)

    # --- vanhat kohtaukset 2-5: oma maasto ja omat mitat ---
    def _vanha(self, nimi):
        from types import SimpleNamespace as NS
        q = OT.OTOKSET[nimi]; o = self.o = object.__new__(R.Otos); o.q, o.nimi, o.pk, o.w, o.h, o.k, o.o, o.maa = q, nimi, self.pk, self.k.w, self.k.h, self.k, T.otos(nimi), q["maa"]; o.au = R.aurinko(o.maa); o.e = LI.esitys(nimi, o.o, NS(luut=self.pk.luut)) if q.get("poika", True) else None; o.P = o.e.P()["root"] if o.e is not None else None; o.UB = None
        kes = np.array([np.median(o.P[:, 0]), -np.median(o.P[:, 2])]) if o.e is not None else np.array(q["kamera"][1][:2], float); self.kes = kes; V, C, B, KB, jarvi = R.maailma(o.maa, kes, self.k, q.get("lako", ())); C = lin(np.clip(C, 0, 255)); KB = lin(np.clip(KB, 0, 255)); self.G.lisaa(V, C); self.kiinteat.append((V, C, 0.0)); h = B[:, 2, 2] - B[:, 0, 2]; T_ = np.full(len(B), 1e9)
        if o.P is not None and o.maa != "metsa": from scipy.spatial import cKDTree; d, j = cKDTree(np.stack([o.P[::2, 0], -o.P[::2, 2]], 1)).query(B[:, 0, :2]); T_ = np.where(d < .26, o.o.t[::2][np.minimum(j, len(o.o.t[::2]) - 1)], 1e9)
        self.H = B, KB, h, T_; self.ruoko_elaa = self.ruoko_nakyy = False; self.kierto = {"metsa": 54, "maki": 14, "rinne": 14}.get(o.maa, 0); self.q["e"] = o.e
        if o.maa == "niitty": self.puuskat = [(i, np.array(p["reitti"], float), p) for i, p in enumerate(OT.TUULET)]
    def _suunnat(self, D):
        """Oman maaston suunnat kartan suunniksi (taivas ja aurinko ovat samat kaikille)."""
        k = getattr(self, "kierto", 0)
        if not k: return D
        c, s = math.cos(math.radians(k)), math.sin(math.radians(k)); return np.stack([c * D[..., 0] - s * D[..., 1], s * D[..., 0] + c * D[..., 1], D[..., 2]], -1)
    def _auringon_suunta(self, t):
        if getattr(self, "o", None) is not None: return self.o.au
        return tila(t)["suunta"]

    def _taivas(self):
        self.tt = None; h, w = self.k.h, self.k.w; self.pien = 3; self.Dp = self._suunnat(self.Dn[::3, ::3].reshape(-1, 3)); m = self.Dn * [1, 1, -1]; self.Dm = self._suunnat(m[::3, ::3].reshape(-1, 3))
    def taivaskuva(self, t):
        T_ = tila(t); av = (round(T_["teho"], 2), round(float(T_["amb"].sum()), 2), round(pilvi(t), 2), round(salama(t), 2), round(T_["alt"], 1), int(t / 3))
        if self.tt is None or self.tt[0] != av:
            h, w = self.k.h, self.k.w; f = lambda D: cv2.resize(taivas(D, t).reshape(len(range(0, h, 3)), len(range(0, w, 3)), 3), (w, h), interpolation=cv2.INTER_LINEAR); self.tt = av, f(self.Dp), f(self.Dm) if self.vetta else None
        return self.tt[1], self.tt[2]

    # --- valot ---
    def valot(self, t):
        T_ = tila(t); L = []; q = self.q; vv = 1 / T_["valotus"]
        if T_["teho"] > .01: ku = np.array([.40, .68, 1.0]) if T_["alt"] > 8 else np.array([.26, .56, 1.0]) if T_["az"] < 90 else np.array([.55, .78, 1.0]); L.append(dict(nimi="aurinko", laji=0, p=self._auringon_suunta(t), vari=ku * 2.3 * T_["teho"] * (1 if T_["alt"] > 6 else .85), varjo=True, pysyva=True))
        if getattr(self, "o", None) is not None: return L
        s = salama(t)
        if s > .01: a = np.array([-.48, .57, .66]); L.append(dict(nimi="salama", laji=0, p=a / np.linalg.norm(a), vari=np.array([1.35, 1.15, 1.0]) * 1.9 * s, varjo=True, pysyva=True))
        li, hi = tuli(t); z = float(kor(*NUOTIO)); val = .88 + .12 * math.sin(11 * t) * math.sin(6.1 * t + 1)
        if t > cue("tyhja_piha") and t < cue("mannyn_takana") and np.linalg.norm(self.kes - NUOTIO) < 70:
            if hi > .02: L.append(dict(nimi="hiillos", laji=1, p=np.array([*NUOTIO, z + .32]), vari=np.array([.018, .15, .62]) * .95 * hi * (.92 + .08 * math.sin(5 * t)), r0=.55, varjo=True, pysyva=True))
            if li > .02: L.append(dict(nimi="liekki", laji=1, p=np.array([NUOTIO[0] + .15, NUOTIO[1], z + .55 + .35 * min(li, 1.5)]), vari=np.array([.07, .44, 1.55]) * 6.5 * li ** 1.15 * val, r0=.7, varjo=True, pysyva=True))
        if self.ruoko_elaa or (self.pohja and cue("valo_palaa_vaarasta_suunnasta") <= t < cue("jattaa_puukon_ja_juoksee")):
            P, teho, laji = self._ruoko(t)[3]; s_ = teho.sum()
            for j, (nimi, m) in enumerate((("valli", laji == 1), ("ruovikko", laji == 0), ("tupsu", laji >= 2))):
                w = teho * m; s_ = w.sum()
                if s_ > .5: c = (P * w[:, None]).sum(0) / s_; vo = {"valli": .035, "ruovikko": .055, "tupsu": .16}[nimi]; L.append(dict(nimi=nimi, laji=1, p=c + [0, 0, .5], vari=np.array([.07, .43, 1.65]) * min(60, vo * s_) * val, r0=1.5 if nimi != "tupsu" else .8, varjo=nimi == "tupsu", pysyva=False))
        if cue("ikkunaan_syttyy_valo") <= t < cue("ikkuna_pimenee_auton_valot"): v = float(ss(0, .15, t - cue("ikkunaan_syttyy_valo"))); L += [dict(nimi="ikkuna", laji=2, p=np.array([-6.8, 53.4, 1.5]), d=np.array([-.45, .89, -.07]), vari=np.array([.16, .62, 1.3]) * 26 * v, r0=1.2, ci=.62, co=.05, varjo=True, pysyva=True, kohti=self.kes)]
        a = auto(t) if not q.get("ei_autoa") else None
        if a and a[2] > .01:
            (x, y), su, te, _ = a; z = float(kor(x, y)); su = math.radians(su); f, o = np.array([math.sin(su), math.cos(su), 0]), np.array([math.cos(su), -math.sin(su), 0]); d = f + [0, 0, -.035]; d /= np.linalg.norm(d)
            if np.linalg.norm(self.kes - [x, y]) < 130: L += [dict(nimi=f"ajovalo{j}", laji=2, p=np.array([x, y, z + .68]) + f * 2.2 + o * s * .62, d=d, vari=np.array(c) * 62 * te, r0=2.2, ci=.965, co=.80, varjo=True, pysyva=False, jaa="auto") for j, (s, c) in enumerate(((-1, (1.05, 1.0, .92)), (1, (.36, .76, 1.05))))] + [dict(nimi="takavalo", laji=1, p=np.array([x, y, z + .75]) - f * 2.35, vari=np.array([.015, .03, 1.0]) * (1.1 if t < cue("viimeinen_tomays", -.4) else 34) * te, r0=.9, varjo=False, pysyva=False)]
        p, k, te = taskulamppu(t)
        if te > .01: d = k - p; L.append(dict(nimi="lamppu", laji=2, p=p, d=d / np.linalg.norm(d), vari=np.array([.42, .82, 1.15]) * 17 * te, r0=1.0, ci=.965, co=.86, varjo=True, pysyva=False, kohti=k))
        return L + q.get("valot", lambda t: [])(t)

    def _ruoko(self, t):
        if getattr(self, "_rt", None) != t: self._rt, self._rq = t, ruoko_nyt(t, self.q["kamera"], self.q.get("vapaa", self.kes), self._kasa(t))
        return self._rq

    def _varjo(self, l, elavat):
        """Varjokuva valosta: kiinteät kerran, liikkuvat joka ruudulla."""
        if l["laji"] == 0:
            av = (l["nimi"], round(float(l["p"][0]), 2), round(float(l["p"][2]), 2))
            if av not in self.varjot:
                zk = float(kor(*self.kes)) if getattr(self, "o", None) is None else float(OT.korkeus(self.o.maa, *self.kes)); d = np.linalg.norm(self.k.c - [*self.kes, zk]); r = float(np.clip(1.1 * d, 16, 85)); v = VarjoA(l["p"], np.array([*self.kes, zk]), r, 2400); [v.lisaa(a[0]) for a in self.kiinteat]
                self.varjot = {k: x for k, x in self.varjot.items() if k[0] != l["nimi"]}; self.varjot[av] = v
            v = self.varjot[av]; e = None
            if len(elavat): c = elavat.reshape(-1, 3).mean(0); s = float(np.clip(np.abs(elavat.reshape(-1, 3) - c).max() * 1.05, .8, 12)); e = VarjoA(l["p"], c, s, 800); e.lisaa(elavat)
            return v, e
        av = l.get("jaa", l["nimi"]) if l["pysyva"] else None; kohti = np.array(l.get("kohti", self.kes), float)
        if len(kohti) == 2: kohti = np.array([*kohti, float(kor(*kohti)) + .5])
        if l["laji"] == 2 and "kohti" not in l: kohti = l["p"] + l["d"] * 10
        if av is None or av not in self.varjot:
            v = VarjoP(l["p"], kohti, 100 if l["laji"] == 1 else 74, 800, .5 if l["nimi"] != "ikkuna" else .2)
            for a in self.kiinteat:
                c = a[0][:, 0]; m = np.abs(c - l["p"]).max(1) < 60; v.lisaa(a[0][m] if m.sum() < len(m) else a[0])
            if av is not None: self.varjot[av] = v
        else: v = self.varjot[av]
        if len(elavat) and np.linalg.norm(elavat[0, 0] - l["p"]) < 70: v = v.kopio(); v.lisaa(elavat)
        return v, None

    def _valaise(self, G, t, valot, varjot, oma=False, elavat=0):
        """Pintaan osuva valo. Kiinteän pinnan ja pysyvän valon osuus lasketaan kerran ja skaalataan."""
        T_ = tila(t); s = salama(t); amb = (T_["amb"] * (1.55 if oma else 1.25) + s * np.array([.5, .42, .38]) * .5).astype(np.float32); I = G.A * amb * (.62 + .38 * G.N[:, 2:3]) + G.E
        for l, (v, e) in zip(valot, varjot):
            av = (l["nimi"], id(G)); laji = l["laji"]; p, d = np.asarray(l["p"], float), np.asarray(l.get("d", (0, 0, -1.0)), float); a = dict(r0=l.get("r0", 1.0), ci=l.get("ci", 1.0), co=l.get("co", 0.0)); r_ = None if laji == 0 else 45
            if oma or not l["pysyva"]:
                vis = np.ones(len(G.P), np.float32); m = np.ones(len(G.P), bool) if laji == 0 else (np.abs(G.P - p.astype(np.float32)).max(1) < 60); vis[~m] = 0
                if v is not None and m.any(): vis[m] = 1 - v.testi(G.P[m] + (G.N[m] * .04)).astype(np.float32)
                if laji == 0 and l["nimi"] == "aurinko" and getattr(self, "o", None) is None:
                    pv_ = pilvenvarjo(t, G.P); vis = vis * pv_.astype(np.float32) if pv_ is not None else vis
                if e is not None: vis *= 1 - e.testi(G.P + G.N * .04).astype(np.float32)
                I += _valo(G.P, G.N, G.A, G.L, self.k.c, laji, p, d, np.asarray(l["vari"], float), a["r0"], a["ci"], a["co"], vis); continue
            if av not in self.cache or (laji == 0 and np.abs(self.cache[av][1] - p).max() > .012): vis = 1 - v.testi(G.P + G.N * .04).astype(np.float32) if v is not None else np.ones(len(G.P), np.float32); self.cache[av] = _valo(G.P, G.N, G.A, G.L, self.k.c, laji, p, d, np.ones(3), a["r0"], a["ci"], a["co"], vis), p.copy()
            X = self.cache[av][0] * np.asarray(l["vari"], np.float32)
            if laji == 0 and l["nimi"] == "aurinko" and getattr(self, "o", None) is None: pv_ = pilvenvarjo(t, G.P); X = X * pv_[:, None] if pv_ is not None else X
            if elavat is not None:                                                        # pojan varjo kiinteällä pinnalla
                c, sade = elavat; m = (np.abs(G.P - c).max(1) < sade + (14 if laji == 0 else 9)); m = np.flatnonzero(m)
                if len(m): x = (e if e is not None else v).testi(G.P[m] + G.N[m] * .04) if (e is not None or v is not None) else np.zeros(len(m), bool); X[m] *= 1 - x[:, None].astype(np.float32)
            I += X
        return I

    # --- liikkuvat ---
    def liikkuvat(self, t):
        q = self.q; L = []; e = q.get("e"); self.poikaV = np.zeros((0, 3, 3)); self.tarrat = []
        if getattr(self, "o", None) is not None:
            i = int(np.clip(round((t - self.o.o.t[0]) * 24), 0, len(self.o.o.t) - 1)); o = self.o; pk, o.pk = self.pk, self.pk; oe, o.e = o.e, None; o.maa_, qq = o.maa, o.q; o.q = {a: b for a, b in qq.items() if a not in ("irti", "lento")}; V, K_ = o.liikkuvat(i); o.e, o.q = oe, qq
            if len(V): L.append((V, lin(np.clip(K_, 0, 255)), .3))
            if oe is not None: O = pk.nyt(oe, i, q.get("ilme", "kiinni"), "tyhja", 0, .25); L += O; self.poikaV = O[0][0]
            return L
        if e is not None:
            i = int(np.clip(round((t - e.t[0]) * 24), 0, e.n - 1)); il = q.get("ilme", "kiinni"); il = il(t) if callable(il) else il; O = self.pk.nyt(e, i, il, q.get("tuppi", "tyhja") if t >= cue("vesi_liian_syvaa", .8) else "puukko", noki(t), marka(t), q.get("heilu", lambda t: 0.0)(t) + (q["tupen_kulma"] if "tupen_kulma" in q else self._kavelyheilu(e, i))); dz = np.array([0, 0, self._nosto(t)]); O = [(O[0][0][self.pk.v[self.pk.F][:, :, 1].max(1) < .60], O[0][1][self.pk.v[self.pk.F][:, :, 1].max(1) < .60], 0.0)] if q.get("vain_jalat") else O; m = [(self._kartalle(V, i) + dz, C, l) for V, C, l in O]; L += m; self.poikaV = m[0][0]
            if self.q.get("tupen_nimi", True): self.tarrat.append((self._kartalle(self.pk.tuppikulmat, i) + dz, teksti("KALERVO", (26, 34, 48), -1 if q.get("tupen_kulma", 0) < -.3 else 1), .5))
        if q.get("vanhat_kappaleet") is not None: L += self._vanhat_kappaleet(t)
        for a in q.get("lisat", lambda t: [])(t): L.append(a if len(a) > 2 else (a[0], lin(a[1]), 0.0))
        if self.pohja:
            u = np.interp(t, [cue("puukko_jarven_pohjaan", -.3), cue("puukko_jarven_pohjaan", 1.5)], [0, 1]); k = u * u * (3 - 2 * u); kei = .07 * math.exp(-max(0, t - cue("puukko_keinahtaa")) * 1.1) * math.sin(3.2 * (t - cue("puukko_keinahtaa"))) if t > cue("puukko_keinahtaa") and t < cue("katsoo_hitaasti_taakseen") else 0; zp = float(kor(*PUUKKO)) + .045
            if q.get("puukko", True) and t < cue("loppusointu_3_sukellus", 2): p = puukko((PUUKKO[0] - .55 * (1 - k), PUUKKO[1] - .75 * (1 - k), zp + 1.0 * (1 - k)), 205 - 90 * (1 - k), .9 * (1 - k) + .04, kei + 1.6 * (1 - k)); L += [(a, lin(b), 0.0) for a, b in p]
            V = vidat(t); L.append((np.concatenate([a for a, _ in V]), lin(np.concatenate([b for _, b in V])), .5)); return L
        if self.k.c[2] - float(kor(*self.k.c[:2])) > 9:
            ku_ = q.get("kulku"); U_ = [np.asarray(x) for x in q.get("urat", ())] + ([ku_[ku_[:, 0] <= t][:, 1:][::6]] if ku_ is not None and (ku_[:, 0] <= t).sum() > 14 else [])
            for j_, X_ in enumerate(U_): L.append(ura_nauha(X_, .30, j_ == len(U_) - 1 and q.get("korosta", False)))
        a = auto(t)
        if a and np.linalg.norm(self.k.c[:2] - a[0]) > 3.4:
            V = auto_malli(a[0][0], a[0][1], a[1], a[3]); L.append((np.concatenate([x[0] for x in V]), lin(np.concatenate([x[1] for x in V])), 0.0))
        if self.ruoko_elaa and self.ruoko_nakyy: V, C, E, _ = self._ruoko(t); L.append((V, C, .5, E))
        for x, y, su, kw in linnut(t): V = joutsen(x, y, su, **kw); L.append((np.concatenate([a_[0] for a_ in V]), lin(np.concatenate([a_[1] for a_ in V])), .35))
        if cue("ikkunaan_syttyy_valo") <= t < cue("ikkuna_pimenee_auton_valot"):
            for (x, y, a_, b_) in ((-6.8, 53.17, 1.12, .02), (-8.78, 50, .02, 1.12)):
                for i in (-1, 1):
                    for j in (0, 1): V, C = laatikko(x + i * .29 * (a_ > .5), y + i * .29 * (b_ > .5), .98 + .53 * j, .50 if a_ > .5 else .02, .50 if b_ > .5 else .02, .47, (1, 1, 1)); L.append((V, C * 0, 0.0, np.tile([.5, 1.7, 3.0], (len(V), 1))))
        w = kodin_ikkuna(t)
        if w > .01: L += _ikkuna_kodissa(t, w)
        return L

    def laikut(self, t):
        q = self.q; L = [f for f in q.get("laikut", lambda t: [])(t)]
        if getattr(self, "o", None) is not None or self.pohja: return yhteen(L)
        li, hi = tuli(t); p = np.array([*NUOTIO, float(kor(*NUOTIO)) + .05]); d = np.linalg.norm(self.k.c - p); T_ = tila(t); va = T_["amb"] * .55 + T_["teho"] * np.array([.16, .22, .26])
        if d < 130:
            if cue("tyhja_piha") < t < cue("mannyn_takana"):
                g = _sat(46, 3); a = 6.3 * g[:, 0]; s = .42 * np.sqrt(g[:, 1]) * (1 + .8 * min(1, li)); n = int(46 * np.clip(hi * 1.3 + .04, 0, 1)); L.append((np.stack([p[0] + s * np.cos(a), p[1] + s * np.sin(a), p[2] + .05 + .05 * g[:, 2]], 1)[:n], (.028 + .040 * g[:n, 3]), np.array([.012, .10, 1.15]) * (hi * (.55 + .45 * np.sin(2.3 * t + 9 * g[:n, 4])))[:, None], .75 * np.ones(n), np.ones(n, bool), .8 * np.ones(n)))
                if li > .02: L.append(liekit(p, .30 + .55 * min(1.7, li), .35 + 1.45 * li, t, int(60 + 70 * li), 1, 1.0))
                if li > .5: L.append(kipinat(p + [0, 0, .5], .5 + .4 * li, 2.2 + 2.6 * li + 4 * float(ss(0, .5, t - cue("kipinaryoppy")) * ss(3.5, 1.5, t - cue("kipinaryoppy"))), t, int(40 * li + 190 * float(ss(-.1, .4, t - cue("kipinaryoppy")) * ss(4, 1.5, t - cue("kipinaryoppy")))), 5, (-.35, .25) if t > cue("kipinaryoppy", -1) else (.12, .05)))
                if li > .3: L.append(savu(p + [0, 0, 1.2 + li], .7, 5 + 3 * li, t, 46, 6, np.array([.05, .10, .20]) * min(1.5, li) + va * .5, .13, (.35, .35)))
            L.append(savu(p + [0, 0, .2], .16, 5.5, t, 34, 4, va * 1.4 + np.array([.004, .02, .06]) * hi, .10 if t < cue("ikkuna_pimenee_auton_valot") else .07 if t < cue("liekki_nousee") else .03, (.12, .10), .10, 3.2)) if not (cue("rannassa_lapimarkana", -60) < t < cue("tyyni_jarvi")) and t < cue("mannyn_takana") else None
        if self.ruoko_elaa and self.ruoko_nakyy:
            P, teho, laji = self._ruoko(t)[3]; m = np.flatnonzero((teho > .3) & (laji != 3)); r = np.random.default_rng(int(t * 12)); hidas = np.random.default_rng(5)
            if len(m):
                n = min(420, len(m)); i = hidas.choice(m, n, replace=len(m) < n); g = hidas.random((n, 6)); f = (t * (1.3 + g[:, 0]) + g[:, 1]) % 1; ko = np.where(laji[i] == 1, .9, 1.7) * teho[i]; L.append((P[i] + np.stack([.35 * f + .12 * np.sin(7 * t + 9 * g[:, 2]), .10 * np.sin(6 * t + 9 * g[:, 3]), ko * f - .35], 1), (.34 * (1 - f) ** .6 + .06) * (.7 + .7 * g[:, 4]) * np.clip(teho[i], .4, 1), np.array([.12, .70, 1.7]) * (1 - f[:, None]) ** 1.4 + np.array([.008, .15, 1.05]) * f[:, None], .42 * (1 - f) ** .7, np.ones(n, bool), 1.4 + g[:, 5]))
                c = P[m].mean(0); s = float(np.clip(len(m) / 900, .15, 1.4)); L.append(savu(c + [0, 0, 1.6], 2.6, 9, t, 80, 8, np.array([.045, .10, .20]) * s + va * .6, .16, (.45, .15), .13, 1.6)); L.append(kipinat(c + [0, 0, .8], 2.5, 5.5, t, int(120 * min(1, s)), 9, (.6, .2)))
        s = savuseina(t)
        if s > .01 and np.linalg.norm(self.k.c[:2] - [-6, 103]) < 60:
            g = _sat(190, 14); x = -13 + 20 * g[:, 0] + .8 * np.sin(.12 * t + 6 * g[:, 1]); y = 105.2 + 7 * g[:, 2] + .5 * np.sin(.10 * t + 5 * g[:, 3]); va_ = T_["amb"] * 1.15 + T_["laki"] * .6 + np.array([.004, .022, .07]) * float(1 - ss(cue("kaksi_joutsenta_savusta"), cue("kahlaa_pimeaan"), t)); L.append((np.stack([x, y, ZW + .15 + 4.8 * g[:, 4] ** 1.3], 1), 1.3 + 1.5 * g[:, 5], np.tile(va_, (190, 1)) * (.8 + .4 * g[:, 6:7]), s * .42 * np.ones(190), np.zeros(190, bool), .8 * np.ones(190)))
        a = auto(t)
        if a and a[2] > .01:                                                              # lyhdyt itse ja niiden valo savussa
            (x, y), su, te, _ = a; su_ = math.radians(su); f, o = np.array([math.sin(su_), math.cos(su_), 0]), np.array([math.cos(su_), -math.sin(su_), 0]); z = float(kor(x, y)) + .68; v = self.k.c - np.array([x, y, z]); e_ = np.linalg.norm(v); et = float(np.clip((v / e_) @ f, 0, 1)); tk = float(np.clip(-(v / e_) @ f, 0, 1)); L_ = [np.array([x, y, z]) + f * 2.25 + o * s_ * .62 for s_ in (-1, 1)]; k_ = max(.10, .0035 * e_); te = te * (.45 if t > cue("isku_2_auton_valot", -1) and t < cue("mannyn_takana") else 1)
            for p_, c_ in zip(L_, ((3.2, 3.1, 2.9), (1.0, 2.4, 3.3))): L.append((np.array([p_, p_, p_]), np.array([k_ * 1.1, k_ * 3.4, k_ * 9]), np.array([c_, np.array(c_) * .35, np.array(c_) * .07]) * te * (.12 + et ** 3 * 2.0), np.ones(3), np.ones(3, bool), np.ones(3)))
            L.append((np.array([np.array([x, y, z + .06]) - f * 2.2 + o * s_ * .66 for s_ in (-1, 1)] * 2), np.array([k_, k_, k_ * 4, k_ * 4]), np.array([[.02, .04, 2.6]] * 2 + [[.004, .008, .4]] * 2) * te * tk ** .5, np.ones(4), np.ones(4, bool), np.ones(4)))
            if cue("auto_mokin_taakse", 1) < t < cue("lahempana_2", -.4): vi = float(np.clip(.25 + 1.3 * kohina(x * 1.0, y * 1.0, 1.1, 5) - .25 + .4 * math.sin(2.3 * x + 2.9 * y), .05, 1.2)); kor_ = k_ > .24 or self.k.c[2] > 15; q_ = np.array([x, y, z + (8.5 if self.k.c[2] > 15 else 1.2)]); u_ = self.k.c - q_; q_ = q_ + u_ / np.linalg.norm(u_) * (0 if self.k.c[2] > 15 else 11); L.append((np.array([q_, q_, q_]), np.array([.007, .022, .060]) * e_ * self.k.w / self.k.k * (1.3 if self.k.c[2] > 15 else 1), np.array([[2.6, 3.0, 3.1], [.35, .55, .62], [.05, .10, .12]]) * vi, np.ones(3), np.ones(3, bool), np.ones(3)))
            if t < cue("hiljaisuus_2", 1) and t > cue("isku_2_auton_valot", -.1): g = _sat(260, 15); x_ = -14 + 22 * g[:, 0] - 3; y_ = 83 + 11 * g[:, 1]; d_ = np.stack([x_ - x, y_ - y], 1); d_ /= np.linalg.norm(d_, axis=1, keepdims=True); w_ = ss(.955, .99, d_ @ f[:2]); L.append((np.stack([x_, y_, ZW + .1 + 3.6 * g[:, 2]], 1), 1.2 + 1.2 * g[:, 3], (np.array([.95, 1.05, 1.02]) * .30 * te * (.16 + .84 * w_[:, None]) + T_["amb"]) * (.8 + .4 * g[:, 4:5]), .34 * np.ones(260), np.zeros(260, bool), .8 * np.ones(260)))
        if kodin_ikkuna(t) > .01 and np.linalg.norm(self.k.c[:2] - KOTI) > 60: ka_ = 1 - float(np.clip(1.25 - abs(varjo_ikkunassa(t)) * .9, 0, 1)); f_ = np.array([-.3256, .9455, 0]); P_ = np.array([KOTI[0], KOTI[1] - 3, float(kor(*KOTI)) + 1.75]) + f_ * 3.4; e_ = np.linalg.norm(self.k.c - P_); L.append((np.array([P_, P_]), np.array([.45 + .0045 * e_, .9 + .016 * e_]), np.array([[.35, 1.25, 2.3], [.03, .13, .26]]) * (.10 + .90 * ka_) * (1 if e_ > 60 else .35), np.ones(2), np.ones(2, bool), np.ones(2)))
        p_, k_, te = taskulamppu(t)
        if te > .01: v = self.k.c - p_; e_ = np.linalg.norm(v); d_ = (k_ - p_) / np.linalg.norm(k_ - p_); et = float(np.clip((v / e_) @ d_, 0, 1)); L.append((np.array([p_, p_]), np.array([.05 + .003 * e_, .16 + .010 * e_]), np.array([[1.6, 3.0, 4.2], [.10, .20, .28]]) * te * (.25 + et ** 2), np.ones(2), np.ones(2, bool), np.ones(2)))
        if self.vetta and len(self.renkaat):                                              # juoksu vedessä: pisarat joka askeleesta
            for x, y, tr, v in self.renkaat:
                if v > .011 and 0 <= t - tr < .8: L.append(roiske((x, y, ZW), t - tr, min(.62, v * 34), n=46, siemen=int(tr * 24) % 997, vari=self._vesivari(t), kesto=.7))
        for r_ in q.get("roiskeet", ()):
            u = t - r_["t"]
            if 0 <= u < 4: L.append(roiske(r_["p"], u, r_.get("voima", 1), r_.get("suunta"), r_.get("n", 90), int(r_["t"] * 7) % 991, self._vesivari(t) * r_.get("kirkkaus", 1), r_.get("kesto", 1.5)))
        return yhteen(L)

    def _vesivari(self, t): T_ = tila(t); li = tuli(t)[0]; return T_["amb"] * 1.9 + T_["teho"] * np.array([.55, .85, 1.05]) + salama(t) * np.array([.8, .75, .7]) + np.array([.05, .3, .8]) * min(1, li) * .5 + (np.array([.05, .32, .85]) * .5 if cue("valo_palaa_vaarasta_suunnasta") < t < cue("kuumuus_pysayttaa", 3) else 0) + (np.array([.5, .55, .55]) if self.q.get("vaalea_vesi") else 0)

    def _vesi(self, I, Z, Mi, t, Tm):
        """Järven pinta: heijastus aaltojen mukaan, pohja kuultaa läpi, auringon silta, vaahto."""
        k = self.k; amp = aallokko(t) * self.q.get("aalto", 1.0); iso = np.array([(a, h) for a, h in isot_aallot(t)] or np.zeros((0, 2)), float).reshape(-1, 2); meri = amp > .045 or len(iso); ren = self.renkaat; ren = ren[(ren[:, 2] <= t) & (t - ren[:, 2] < 6)] if len(ren) else ren; ren = np.concatenate([ren, np.array([r for r in self.q.get("renkaat", ())], float).reshape(-1, 4)]); ren = ren[(ren[:, 2] <= t) & (t - ren[:, 2] < 9)].copy(); ren[:, 2] = t - ren[:, 2]; vare = float(np.clip(.0028 + .03 * amp, .0012, .006)) * self.q.get("vare", 1.0); siv = 1 / k.k
        aalto = lambda X, Y, E: _aallot(X.astype(float), Y.astype(float), E.astype(float), t, amp, vare, DIRS, LAM, W8, 1.0, ren, np.array(PUUKKO, float), iso, AALTO_SU, 0.0)
        if meri:
            f = k.f; suu = math.atan2(f[0], f[1]); fov = math.atan(k.w / 2 / k.k) * 1.25 + .1; th = suu + np.linspace(-fov, fov, 260) if f[2] > -.7 else np.linspace(-math.pi, math.pi, 420); r = np.geomspace(.25 if f[2] > -.7 else .01, 900, 260); X, Y = k.c[0] + r[:, None] * np.sin(th), k.c[1] + r[:, None] * np.cos(th); H, _, _ = aalto(X.ravel(), Y.ravel(), np.repeat(r * .012, len(th))); H = H.reshape(X.shape); dv = self._dv_ if getattr(self, "_dv_", None) is not None and self._dv_.shape == X.shape else etaisyys(X, Y)[1]; self._dv_ = dv; H = H * ss(-1, 3.0, dv + 1.2 * (dv > 0)); p = np.stack([X, Y, ZW + H], -1); V = np.concatenate([np.stack([p[:-1, :-1], p[1:, :-1], p[1:, 1:]], -2).reshape(-1, 3, 3), np.stack([p[:-1, :-1], p[1:, 1:], p[:-1, 1:]], -2).reshape(-1, 3, 3)]); Zw = np.full(Z.shape, 1e-7); U, nro = _projisoi(V, k.c, k.R, k.w, k.h, k.k, .06, 0.0); _indeksit(U, nro, Zw, np.zeros(Z.shape, np.int64)); s = np.where(Zw > 2e-7, 1 / Zw, 1e9)
        else: s = self.s0
        m = s < 1 / Z; m &= s < 5e3
        if not m.any(): return I
        yi, xi = np.nonzero(m); s = s[m]; D = self.D[m]; X = k.c + s[:, None] * D; e = s * siv * np.minimum(5, np.sqrt(np.maximum(1, s / max(.15, abs(k.c[2] - ZW))))); H, gx, gy = aalto(X[:, 0], X[:, 1], e); N = np.stack([-gx, -gy, np.ones_like(gx)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); v = self.Dn[m]; vn = np.einsum("ij,ij->i", v, N); N = np.where(vn[:, None] > -.02, N + v * (-.02 - vn)[:, None], N); vn = np.minimum(vn, -.02); rr = v - 2 * vn[:, None] * N; F = np.clip(.02 + .98 * (1 - np.abs(vn)) ** 5, 0, 1)[:, None]
        sy = np.clip(1 / Z[m] - s, 0, 60) * np.linalg.norm(D, axis=1); gs, gf = gx * k.s[0] + gy * k.s[1], gx * k.f[0] + gy * k.f[1]; ku = 1 + float(np.clip(amp * 3, 0, 1)); dx, dy = np.clip(-gs * 1.4 * k.k * np.abs(vn) ** .5, -80, 80), np.clip(gf * 2.0 * k.k, -160, 160); R_ = poimi(Mi, xi + dx, yi + dy)
        B = poimi(I.astype(np.float32), xi + np.clip(gs * 200 / (1 + s), -5, 5), yi + np.clip(gf * 200 / (1 + s), -5, 5)); T_ = tila(t); mu = self.q.get("muta", lambda t: 0.0)(t); mu = (mu * np.exp(-(((X[:, 0] - PUUKKO[0] - .5) ** 2 + (X[:, 1] - PUUKKO[1] + .8) ** 2) / 30.0) ** 1.5))[:, None] if mu > 0 else 0.0; pim = float(ss(.74, 1.0, pilvi(t))) * (1 - .8 * salama(t)); yo_ = float(ss(cue("huuto_1_ei_mitaan"), cue("tie_kiertaa_niityn"), t)) * (t < cue("mannyn_takana")); pim = max(pim, yo_ * (1 - min(1.0, 2.2 * tuli(t)[0] + (.8 if cue("valo_palaa_vaarasta_suunnasta") < t < cue("kuumuus_pysayttaa", 3) else 0)))); ab = np.exp(-sy[:, None] * (np.array([.85, .50, .42]) * (1 + 3.2 * pim) + 3.0 * mu)) * (1 - .55 * pim); haj = (T_["amb"] * np.array([.10, .17, .13]) + salama(t) * .05) * (1 - mu) + mu * T_["amb"] * np.array([.12, .26, .40]) * 1.5; W = B * ab + haj * (1 - ab); O = R_ * F + W * (1 - F)
        if T_["teho"] > .02: su = self._auringon_suunta(t); q = np.clip(rr @ su, 0, 1); n = 1 / (1 / 1500 + .00025 * np.minimum(e / .04, 6)); O = O + (T_["teho"] * 34 * q ** n * (n / 1500) ** .5 * (F[:, 0] * .8 + .2))[:, None] * np.array([.34, .70, 1.0])
        if self.q.get("vaahto", True) and (amp > .05 or len(iso) or self.q.get("vaahdot")):                                                    # rantaviiva, aallon harjat ja murtuva aalto
            dv = etaisyys(X[:, 0], X[:, 1])[1]; ko = kohina(X[:, 0] + .4 * t, X[:, 1], 3.2, 3); va = np.zeros(len(X)); Hi = H.copy()
            for a, h in iso: u = (X[:, 0] - PUUKKO[0]) * AALTO_SU[0] + (X[:, 1] - PUUKKO[1]) * AALTO_SU[1] - a; Hi = Hi - h * (1 + .12 * np.sin(.9 * (X[:, 0] * AALTO_SU[1] - X[:, 1] * AALTO_SU[0]))) * np.exp(-(u / np.where(u < 0, .95, .42)) ** 2)
            if amp > .05: va = np.maximum(va, ss(.62, 1.05, Hi / (amp * 1.25) + .8 * (ko - .5)) * min(1, amp * 5)); va = np.maximum(va, ss(2.6 + 5 * amp, .2, dv + 2.2 * ko + .8 * math.sin(1.1 * t)) * min(1, amp * 6))
            for a, h in iso:
                u = (X[:, 0] - PUUKKO[0]) * AALTO_SU[0] + (X[:, 1] - PUUKKO[1]) * AALTO_SU[1] - a; sv_ = X[:, 0] * AALTO_SU[1] - X[:, 1] * AALTO_SU[0]; k3 = kohina(sv_ * 2.6, u * .55 + 3 * a, 1.0, 9); mur = float(ss(2.0, 4.6, a) if h > 1.4 else ss(.5, 2.4, a)) * min(1, h * 1.2)
                harja = np.exp(-((u - .10) / (.16 + .10 * mur)) ** 2) * (.35 + 1.0 * k3); etu = mur * ss(1.35 + .5 * k3, .9 * k3, u) * ss(-.25, .05, u); taka = mur * np.exp(-np.maximum(-u, 0) / 1.3) * (u < 0) * ss(.42, .70, k3 + .25 * mur); va = np.maximum(va, np.clip(np.maximum(np.maximum(ss(.38, .72, harja), etu), .8 * taka), 0, 1)); la = np.exp(-(u / .62) ** 2) * min(1, h) * (1 - mur * .6); O = O + (la[:, None] * T_["amb"] * np.array([.35, .75, .42]))
            for x, y, tv, sa, ke in self.q.get("vaahdot", ()):
                u = t - tv
                if 0 <= u < ke: r = sa * (.35 + .65 * float(ss(0, 1.1, u))); va = np.maximum(va, ss(.18, .6, np.exp(-((X[:, 0] - x) ** 2 + (X[:, 1] - y) ** 2) / r ** 2) * (1 - u / ke) ** .6 + .6 * (ko - .5)))
            va = (va * .92)[:, None]; O = O * (1 - va) + (self._vesivari(t) * (.42 + .62 * ko[:, None])) * va
        I = I.copy(); I[m] = O; Z[m] = 1 / s; self.vesi_maski = m; return I

    def ruutu(self, t, rajaa=True):
        k, q = self.k, self.q; T_ = tila(t); G = self.G; h, w = k.h, k.w; El = self.liikkuvat(t); X = Pinta(k); X.Z = G.Z.copy()
        if self.H is not None and self.elava_heina:
            V, C, hh, tp = self.H; V = V.copy(); tu = self.tuuli(t); a = V[:, 0, 0] * .55 + V[:, 0, 1] * .35; V[:, 2, 0] += hh * tu * (.16 * np.sin(1.9 * t - a) + .07 * np.sin(4.3 * t + 3 * a)); V[:, 2, 1] += hh * tu * (-.12 * np.sin(1.9 * t - a + .6)); V[:, 2, 2] -= hh * tu * .06 * (1 + np.sin(1.9 * t - a)); C = C * (1 + .22 * tu * np.sin(1.9 * t - a))[:, None]
            m = tp <= t
            if m.any(): d = V[m]; u = np.clip((t - tp[m]) / .22, 0, 1)[:, None]; g = d[:, 2] - d[:, 0]; d[:, 2] = d[:, 2] * (1 - u) + (d[:, 0] + g * [1.6, 1.6, .16] + [0, 0, .03]) * u; V[m] = d; C = C.copy(); C[m] *= 1.22
            for i, P_, p_ in getattr(self, "puuskat", ()):                                  # tuulenpuuskan ura: painuu ja nousee takaisin
                if p_["t"] - .5 < t < p_["t"] + 9:
                    c = LI.puuska(i, t)[:2]; c1 = LI.puuska(i, t - .9)[:2]; e = c1 - c; s_ = np.clip(((V[:, 0, :2] - c) @ e) / (e @ e + 1e-6), 0, 1); d_ = np.hypot(*(V[:, 0, :2] - c - s_[:, None] * e).T); pa = ss(.42, .15, d_) * (1 - .8 * s_) * float(np.hypot(*e) > .05); V[:, 2, 2] -= hh * .8 * pa; V[:, 2, :2] -= (e / (np.hypot(*e) + 1e-6)) * (hh * .7 * pa)[:, None]; C = C * (1 + .35 * pa[:, None])
            X.lisaa(V, C, .75, N=(0, -.25, 1))
        for a in El: X.lisaa(*a)
        X.valmis(False); valot = self.valot(t); pv = self.poikaV; varjot = [self._varjo(l, pv) if l.get("varjo") else (None, None) for l in valot]; el = (pv.reshape(-1, 3).mean(0), 1.2) if len(pv) else None; va = tuple(l.get("jaa") for l in valot)
        I = np.zeros((h, w, 3), np.float32); tai, tam = self.taivaskuva(t); I[:] = tai; I[G.m] = self._valaise(G, t, valot, varjot, elavat=el)
        if X.m.any(): I[X.m] = self._valaise(X, t, valot, varjot, True)
        Z = X.Z; self.X = X
        for n_, im, ki in self.tarrat: tarra(I, Z, k, n_, im, float(T_["amb"].mean() * ki))
        if not self.pohja and getattr(self, "o", None) is None and np.hypot(k.c[0] - 1.3, k.c[1] + 8.5) < 1.2: d_ = np.array([-.627, .779, 0]); o_ = np.array([-.779, -.627, 0]); c_ = np.array([*MANTY, 1.12]) + d_ * (OT.LASKUPUU["r"] + .012); tarra(I, Z, k, [c_ - o_ * .235 + [0, 0, .21], c_ + o_ * .235 + [0, 0, .21], c_ + o_ * .235 - [0, 0, .21], c_ - o_ * .235 - [0, 0, .21]], ukot(), .05)
        if not self.pohja and getattr(self, "o", None) is None: tarra(I, Z, k, _laatikon_nimi(), teksti("KALERVO", (34, 34, 38)), float(T_["amb"].mean() * .4))
        ut = 1 - np.exp(-(1 / np.maximum(Z, 1e-6)) / q.get("utu", 1500)); ut = np.where(Z > 1.1e-7, ut, 0)[..., None].astype(np.float32); I = I * (1 - ut) + (T_["hor"] * .9).astype(np.float32) * ut; La = self.laikut(t)
        if self.vetta:
            Mi = tam.copy(); M_ = self.M; Mi[M_.m] = self._valaise(M_, t, valot, varjot, elavat=None); Y = Pinta(k, True); Y.Z = M_.Z.copy(); [Y.lisaa(*a) for a in El if len(a[0]) and a[0][:, :, 2].max() > ZW]; Y.valmis(False)
            if Y.m.any(): yv = Y.P[:, 2] > ZW - .02; Mi[Y.m] = np.where(yv[:, None], self._valaise(Y, t, valot, varjot, True), Mi[Y.m])
            if La is not None: self._piirra_laikut(Mi, Y.Z, La, True)
            I = self._vesi(I, Z, Mi, t, tam)
        if self.pohja: I = self._veden_alla(I, Z, t)
        if La is not None: I = I.astype(np.float32); self._piirra_laikut(I, Z, La)
        f = q.get("jalki"); I = f(self, I, Z, t) if f else I
        lo = np.maximum(cv2.GaussianBlur(cv2.resize(I.astype(np.float32), (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), w / 260), 0); I = I + cv2.resize(np.minimum(lo, 3.0), (w, h)) * .10; ex = T_["valotus"] * q.get("valotus", 1.0) * self._himmennin(t); I = 1 - cv2.exp((-np.maximum(I, 0) * ex * 1.55).astype(np.float32)); I = cv2.pow(np.clip(I, 0, 1).astype(np.float32), 1 / 2.2); g = I.mean(-1, keepdims=True); I = g + (I - g) * 1.06; I = np.clip(I * 1.04 - .012, 0, 1)
        I = kuwahara(I.astype(np.float32), max(2, round(w / 420)))
        if q.get("musta"): I = I * q["musta"](t)
        if rajaa:
            u = float(ss(q["t0"], q["t1"], t)) if not q.get("tasainen") else np.clip((t - q["t0"]) / (q["t1"] - q["t0"]), 0, 1); a = T.ajo(q["rajaus_kayra"], t) if q.get("rajaus_kayra") else _ajo(q["rajaus_t"], self.ra, t) if q.get("rajaus_t") else self.ra[0] * (1 - u) + self.ra[-1] * u; b = a[2] * w; c = b * 2 / 3; x0, y0 = np.clip(a[0] * w - b / 2, 0, w - b), np.clip(a[1] * h - c / 2, 0, h - c); s = self.ulos / b; I = cv2.warpAffine(I, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (self.ulos, self.ulos * 2 // 3), flags=cv2.INTER_LINEAR if s > .8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        return (np.clip(I, 0, 1) * 255).astype(np.uint8)

    def _himmennin(self, t):
        """Valotus pienenee tulen lähellä niin kuin silmän: yö mustenee ja liekki ei pala puhki."""
        if getattr(self, "o", None) is not None or not cue("tyhja_piha") < t < cue("mannyn_takana"): return 1.0
        li = tuli(t)[0]; d = np.linalg.norm(self.k.c[:2] - NUOTIO); a = li * float(ss(24, 6, d)) * 1.15; ru = 0.0
        if self.ruoko_elaa and self.ruoko_nakyy: P, te, laji = self._ruoko(t)[3]; m = te > .3; ru = float(np.clip((te[m] / (4 + ((P[m] - self.k.c) ** 2).sum(1))).sum() / 26, 0, 1.6)) if m.any() else 0.0
        return 1 / (1 + a + ru)

    def _piirra_laikut(self, I, Z, L, peili=False):
        P, r, c, a, li, ko = L; P = P * [1, 1, -1] + [0, 0, 2 * ZW] if peili else P; k = self.k; Q = (P - k.c) @ k.R.T; z = Q[:, 2]; ok = z > .12
        if not ok.any(): return
        o = np.argsort(-z[ok]); g = lambda x: np.asarray(x)[ok][o]; z = g(z); Q = g(Q); U = np.stack([k.w / 2 + Q[:, 0] / z * k.k, k.h / 2 - Q[:, 1] / z * k.k, 1 / z], 1); rp = g(r) / z * k.k; pi = np.maximum(rp, .75); _laikut(I, Z, U, np.minimum(pi, .6 * k.w), g(c).astype(np.float64), g(a) * np.minimum(1, (rp / .75) ** 1.5) * ss(.1, .9, z), g(li), g(ko).astype(float))

    def _veden_alla(self, I, Z, t):
        """Pohjakuva: vihertävä vesi, valojuovat pohjalla ja muta."""
        T_ = tila(t); d = np.linalg.norm(self.D, axis=-1) / np.maximum(Z, 1e-6); d = np.minimum(d, 60)[..., None]; P = self.k.paikat(np.maximum(Z, 1e-3)); x, y = P[..., 0], P[..., 1]; v = lambda a: (1 - np.abs(np.sin(a))) ** 3; w = v(3.1 * x + 1.9 * y + 1.1 * np.sin(2.3 * y + .8 * t) + .7 * t) + v(-2.2 * x + 3.4 * y + 1.2 * np.sin(2.6 * x - .7 * t) - .5 * t); te = min(1, T_["teho"] + 1.2 * salama(t) + (.8 if cue("puukko_valahtaa", -1) < t < cue("jattaa_puukon_ja_juoksee") and not cue("vesi_musta_hiljaa") <= t < cue("valo_palaa_vaarasta_suunnasta") else 0)); I = I * (.75 + (1.0 * te * w)[..., None] * np.exp(-np.maximum(d - 3, 0) * .3))
        q = self.q; va = q.get("vesi_vari", (np.array([.20, .55, .38]) * (T_["teho"] * .42 + T_["amb"].mean() * .75) + salama(t) * np.array([.42, .46, .32]) * .5)); va = va(t) if callable(va) else va; ab = np.exp(-d * np.array([.42, .20, .27])); I = I * ab + va * (1 - ab) * (1.15 - .5 * np.linspace(0, 1, self.k.h))[:, None, None]; mu = q.get("muta", lambda t: 0.0)(t)
        if mu > 0: n = kohina(x * 1.0 + .3 * t, y - .2 * t, 1.6, 4) * .6 + .4 * kohina(np.arange(self.k.w)[None] / self.k.w * 6 - 1.1 * t, np.arange(self.k.h)[:, None] / self.k.w * 6, 1, 6); m = ss(.95, .55, np.arange(self.k.w)[None] / self.k.w * 1.15 + .35 * (n - .5) + 1.25 * (1 - mu))[..., None]; I = I * (1 - m) + np.array([.10, .20, .28]) * (T_["amb"].mean() * 2.2 + salama(t) * .8) * (.6 + .8 * n[..., None]) * m
        return I.astype(np.float32)


# ---------- pieniä ajan funktioita ----------
def pilvenvarjo(t, P):
    """Pilven varjon reuna, joka liukuu maan yli: rinnettä ylös 2:59 ja järven yli häntä kohti 5:15. Palauttaa auringon osuuden pisteittäin tai None."""
    a, b = cue("varjo_liukuu_rinteen_yli"), cue("pilven_varjo")
    if a <= t < a + 4.2: y = maella(P[:, 0], P[:, 1])[1]; r = 78 - 30 * (t - a); return ss(r - 2.5, r + 2.5, r * 2 - y).astype(np.float32)
    if b <= t < cue("vetaa_henkea", .2): r = -78 + 56 * min(1.0, (t - b) / (cue("5.17a") - b)); return ss(r - 1.5, r + 1.5, P[:, 0] + .10 * (P[:, 1] - 90)).astype(np.float32)
    return None


noki = lambda t: float(ss(cue("kuumuus_pysayttaa", -1), cue("kuumuus_pysayttaa"), t) * .45 + .55 * ss(cue("isku_1_tupsu_leimahtaa"), cue("viisi_kortta_kaatuu"), t)) if t < cue("nousee_puukko_vyolla", -1) else 0.0
marka = lambda t: float(ss(cue("vesi_raiskyy"), cue("vesi_raiskyy", .5), t) * (1 - .8 * ss(cue("istuu_tukille"), cue("valo_kuivaan_ruokoon", 60), t))) if t < cue("isku_1_tupsu_leimahtaa") else 1.0 - .4 * float(ss(cue("mannyn_takana"), cue("valo_kaantyy_pois"), t)) if t < cue("kavelee_kotiin") else .25
savuseina = lambda t: float(ss(cue("huitoo_joutsenia_pois"), cue("kuumuus_pysayttaa"), t) * .7 + .3 * ss(cue("viisi_kortta_kaatuu"), cue("kaksi_joutsenta_savusta"), t)) if t < cue("mannyn_takana") else 0.0


def kodin_ikkuna(t):
    """Kodin ikkunan valo 0-1 (8:48-9:01); varjo tulee kahdesti."""
    if not cue("laatikko_ruostunut_kiinni") - 40 < t < cue("kodin_ikkuna_sammuu"): return 0.0
    return 1.0


def varjo_ikkunassa(t):
    """Kuinka paljon varjo peittää ikkunasta: (peitto 0-1, sivu -1...1)."""
    a, b, c = cue("varjo_ikkunassa"), cue("varjo_menee_ohi"), cue("varjo_tulee_takaisin")
    if t < a: return -2.2
    if t < b: return -.05 + .10 * (t - a)
    if t < c: return min(2.4, .1 + 3.4 * (t - b))
    return .06


def _ikkuna_kodissa(t, w):
    f = np.array([math.sin(math.radians(-19)), math.cos(math.radians(-19)), 0]); s = np.array([f[1], -f[0], 0.0]); c = np.array([KOTI[0], KOTI[1] - 3, 0.0]) + f * 3.03; z0 = float(kor(*KOTI)); L = []; q = lambda a, b, h0, h1, o: (lambda p: np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]]))([c + s * a + f * o + [0, 0, z0 + h0], c + s * b + f * o + [0, 0, z0 + h0], c + s * b + f * o + [0, 0, z0 + h1], c + s * a + f * o + [0, 0, z0 + h1]])
    e = np.tile(np.array([.45, 1.5, 2.6]) * w, (2, 1)); L.append((q(-.75, .75, 1.05, 2.45, .02), np.zeros((2, 3)), 0.0, e)); m = np.zeros((2, 3)); L += [(q(-.03, .03, 1.05, 2.45, .05), m, 0.0), (q(-.75, .75, 1.72, 1.78, .05), m, 0.0)]
    x = varjo_ikkunassa(t); k = [(-.62, 0), (-.60, .75), (-.44, .98), (-.20, 1.05), (-.19, 1.13), (-.24, 1.26), (-.20, 1.40), (0, 1.47), (.20, 1.40), (.24, 1.26), (.19, 1.13), (.20, 1.05), (.44, .98), (.60, .75), (.62, 0)]; P = [np.clip(x + a, -.75, .75) for a, _ in k]; H = [1.05 + b * .95 for _, b in k]
    if max(P) - min(P) > .02: v = [c + s * a + f * .035 + [0, 0, z0 + b] for a, b in zip(P, H)]; o = c + s * float(np.clip(x, -.75, .75)) + f * .035 + [0, 0, z0 + 1.05]; L.append((np.array([[o, a, b] for a, b in zip(v[:-1], v[1:])]), np.full((len(v) - 1, 3), .004), 0.0))
    return L


def _laatikon_nimi():
    """Postilaatikon tien puoleinen kylki."""
    x, y = LAATIKKO; z = float(kor(x, y)); a = math.radians(-35); u, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); c = np.array([x, y, z + 1.13]) + n * .156; return [c - u * -.21 + [0, 0, .055], c + u * -.21 + [0, 0, .055], c + u * -.21 - [0, 0, .055], c - u * -.21 - [0, 0, .055]]


def linnut(t):
    """Joutsenperhe jokaisella hetkellä: [(x, y, suunta, ominaisuudet)]. Kohtauksen 1 reitit ovat kohtauksen omasta koodista."""
    c = cue; L = []
    if t < c("laskee_kuusella", .4):
        O = _k1()
        if t >= c("paaskyt_yli", 5.5):
            for i in range(3): x, y, su = O.rata("c", i)(t); X, Y = alusta(x, y); L.append((float(X), float(Y), -math.degrees(su) - 40, dict(harmaa=i == 1, koko=(1.0, .72, 1.05)[i])))
        return L
    if c("perilla_hiilloksella") - 20 < t < c("emo_heraa"): return [(-.35, 95.7, 60, dict(nukkuu=True)), (1.9, 96.4, 115, dict(nukkuu=True, koko=1.05)), (.75, 94.7, -146 if t > c("poikanen_katsoo", .4) else 60, dict(harmaa=True, koko=.78, nukkuu=t < c("poikanen_katsoo", .5), kaula=0))]
    if c("emo_heraa") <= t < c("huitoo_joutsenia_pois", 6.2):
        u = np.interp(t, [c("emo_heraa"), c("emo_heraa", .8), c("viha_potku_1"), c("valkoista_savussa", -1), c("huitoo_joutsenia_pois"), c("joutsenet_vetaytyvat"), c("huitoo_joutsenia_pois", 6)], [0, 0, 1.6, 2.2, 2.2, 2.4, 6.0]); w = float(ss(c("valkoista_savussa", -6), c("valkoista_savussa", -2), t)); a, b = np.array([.35, 95.6]), np.array([-2.0, 98.6]) ; d1, d2 = np.array([.75, .66]), np.array([.35, .94]); f = lambda i: (a + d1 * (u - .7 * i)) * (1 - w) + (np.array([-1.2, 98.4]) + np.array([.9, .5]) * i + d2 * max(0, u - 2.2)) * w; su = 49 * (1 - w) + (200 if t < c("joutsenet_vetaytyvat") else 20) * w
        return [(*f(0), su, {}), (*f(1), su + 10, dict(koko=1.05))] + ([(*f(2), su, dict(harmaa=True, koko=.72))] if w < .5 else [])
    if c("kaksi_joutsenta_savusta") <= t < c("isku_2_auton_valot"): u = t - c("kaksi_joutsenta_savusta"); return [(-4.7 - .80 * u, 104.2 - .92 * u, -139, {}), (-3.7 - .80 * u, 105.9 - .92 * u, -139, dict(koko=1.05))]
    if t >= c("aamu_ranta"):
        if t < c("loppusointu_1"): u = t - c("aamu_ranta"); L += [(-31 + .16 * u, 100.5 - .05 * u, 100, {}), (-32.8 + .16 * u, 101.6 - .05 * u, 105, dict(koko=1.05))]
        elif t < c("loppusointu_5_aurinko"): u = t - c("loppusointu_1"); L += [(-26 + .8 * u, 96.5 - .1 * u, 95, {}), (-27.5 + .8 * u, 97.6 - .1 * u, 95, dict(koko=1.05))]
        else: u = t - c("loppusointu_5_aurinko"); L += [(-13.8 - .22 * u, 96.4 + .05 * u, -75, {}), (-12.4 - .22 * u, 97.6 + .05 * u, -75, dict(koko=1.05)), (-14.9 - .22 * u, 95.6 + .05 * u, -75, dict(harmaa=True, koko=.72))]
        if t < c("loppusointu_5_aurinko"): p = pisteet([(c("jotain_harmaata", -1), 2.5, 101.5), (c("jotain_harmaata", 2.5), .8, 100.6), (c("jotain_harmaata", 4.2), .2, 99.2), (c("poikanen_eteen"), -1.6, 97.6), (c("poikanen_eteen", 1.8), -2.95, 96.6), (c("loppusointu_1"), -3.05, 96.55), (c("loppusointu_1", 1.2), -4.0, 96.55), (c("loppusointu_1", 4), -8.0, 96.2), (c("puukko_kirkkaassa_vedessa"), -13, 95.6)], t); q = pisteet([(c("jotain_harmaata", -1), 2.5, 101.5), (c("jotain_harmaata", 2.5), .8, 100.6), (c("jotain_harmaata", 4.2), .2, 99.2), (c("poikanen_eteen"), -1.6, 97.6), (c("poikanen_eteen", 1.8), -2.95, 96.6), (c("loppusointu_1"), -3.05, 96.55), (c("loppusointu_1", 1.2), -4.0, 96.55), (c("loppusointu_1", 4), -8.0, 96.2), (c("puukko_kirkkaassa_vedessa"), -13, 95.6)], t + .4); d = q - p; L.append((*p, math.degrees(math.atan2(*d)) if np.hypot(*d) > .02 else -115, dict(harmaa=True, koko=.72)))
    return L


@lru_cache(1)
def _k1():
    import importlib.util
    s = importlib.util.spec_from_file_location("k1_otokset", J / "osa2/kohtaus1/otokset.py"); sys.path.insert(0, str(J / "osa2/kohtaus1")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
