"""Heiton ruudut tauluiksi: kivi lentää, viisi hyppyä viuluviisikon lyönneillä, renkaat leviävät, vesi keinuu basson mukana, laskeva vastaus tuo valon veteen.
heitto_maalaus.py <ruudut> <ulos> [i,i | alku:loppu:väli]"""
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import heittoaika as HA
import maalaa_kuva as MK
import maalari as MA
import otokset1 as O
import taulu as T
from maalari import S_, hx

VASTAUS = O.VASTAUKSET[0][0]


def rengas(t, tb, x, y, W, H, koko, voima, s0, ela=2.6):
    """Leviävä rengas katkonaisina vetoina, joista osa puuttuu: maalattu vihje renkaasta, ei piirretty viiva."""
    a = t - tb; R = []; sk = W / 1440
    if a < 0 or a > ela: return R
    al = voima * (1 - S_(a, .35, ela)); osa = lambda n, q: .15 + .85 * ((np.sin(np.arange(n) * 12.9898 + 7 * s0 + q) * 43758.5453) % 1.0 > .42) * ((np.sin(np.arange(n) * 78.233 + s0) * 12543.123) % 1.0)
    for q, (vari, le) in enumerate((("#ece8da", 1.0), ("#3f5a70", .84))):
        r = (.12 + 1.05 * a ** .70) * le * koko; n = int(14 + 20 * r); f = np.linspace(0, 2 * np.pi, n, endpoint=False) + .4 * s0; P = lambda f: T.kuvaan(HA.KAMERA, np.stack([x + r * np.cos(f), y + r * np.sin(f), 0 * f], 1), W, H); (p, z), (p2, _) = P(f), P(f + .08); d = p2 - p
        L = np.linalg.norm(d, axis=1) * (np.pi / n) / .08 * 1.15; w = (2.7 if q == 0 else 2.3) * sk * np.clip(9 / z, .6, 1.5) * (1.35 if a < .2 else 1); R.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, w, 0 * L, np.tile(hx(vari), (n, 1)), (.95 if q == 0 else .50) * al * osa(n, q), np.full(n, .5), (97 * s0 + np.arange(n)) % 997]))
    return R


def tapahtumat(D):
    """Kiven hypyt ja jalkojen renkaat [(hetki, x, y, koko, voima)]."""
    k = np.load(D / "kohdat.npz"); R = [(t, x, y, 1.0 - .07 * j, 1.0) for j, (t, x, y) in enumerate(HA.pomput(k["irti"]))]; A = k["jalka"][k["idx"]]; tt = HA.T0 + np.arange(len(A)) / 24
    for j in (0, 1):                                                                       # säären ympärille rengas, kun jalka liikkuu vedessä
        v = np.r_[0, np.linalg.norm(np.diff(A[:, j, :2], axis=0), axis=1)] * 24; v = np.convolve(v, np.ones(3) / 3, "same"); ed = -9
        for i in range(len(v)):
            if v[i] > .90 and tt[i] - ed > .70: R.append((tt[i], A[i, j, 0], A[i, j, 1], .34, .50)); ed = tt[i]
    return k["irti"], R


def ruutu(D, i, raja):
    t = HA.T0 + i / 24; irti, TA = tapahtumat(D)
    def lisa(im, hg, B, E):
        H, W = E.shape; sk = W / 1440; S = sum((rengas(t, tb, x, y, W, H, ko, vo, 3 + j) for j, (tb, x, y, ko, vo) in enumerate(TA)), []); K = []
        if S:
            S = np.concatenate(S).astype(np.float32); S = S[(S[:, 0] > 1) & (S[:, 1] > 1) & (S[:, 0] < W - 2) & (S[:, 1] < H - 2)]; S = S[E[S[:, 1].astype(int), S[:, 0].astype(int)] == 4]; ed = im.copy(); MA.maalaa(im, hg, S, B); im = np.where((E == 4)[..., None], im, ed)
        PO = HA.pomput(irti); ku = lambda q: T.kuvaan(HA.KAMERA, q, W, H)[0]
        for j, (tb, x, y) in enumerate(PO):                                                # roiske jokaisella lyönnillä
            a = t - tb
            if 0 <= a + .01 < .30:
                for g in (-1.0, .2, 1.1):
                    kor = (.27 - .07 * abs(g)) * (1 - .08 * j) * math.sin(math.pi * min(1, (a + .06) / .36)); p0, p1 = ku([(x + .07 * g, y, .0), (x + .20 * g + .06, y, kor + .03)]); d = p1 - p0; K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), np.hypot(*d) * .6, np.hypot(*d) * .6, 2.6 * sk, 0, *hx("#f4f1e6"), .75, .6, 40 + j])
        R = [(HA.IRTI, *irti)] + [(tb, x, y, 0.0) for tb, x, y in PO]
        for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(R[:-1], R[1:]):
            if za > .1: continue                                                          # kivi on ollut nyrkissä: se nähdään vasta, kun se osuu veteen
            if ta <= t < tb:
                q = lambda u: (xa + (xb - xa) * u, ya + (yb - ya) * u, za * (1 - u) + zb * u + 4 * u * (1 - u) * (.10 if za > .1 else .26)); u = (t - ta) / (tb - ta); p0, p1 = ku([q(max(0, u - .30)), q(u)]); d = p1 - p0; L = max(3.2 * sk, np.hypot(*d) * .22); K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), L, L, 3.0 * sk, 0, *hx("#4a4540"), .85, .5, 5])
        if K: K = np.array(K, np.float32); ed = im.copy(); MA.maalaa(im, hg, K, B); im = np.where(np.isin(E, (0, 3, 4))[..., None], im, ed)
        return im
    def savy(x, y, e, r):
        u = (t - 2.5) / .984; v = np.where(r > .5, u % 2, (u + 1) % 2); r2 = (r * 7919) % 1.0; k = (r2 < .22) * .11 * np.exp(-1.5 * v) * S_(v, 0, .12)                   # basson keinu: joukko vetoja kirkastuu joka lyönnillä
        yy = (y / (640 * raja[1])); a = t - VASTAUS; aal = .26 + .24 * np.clip(a / 1.1, 0, 1.2); k = k + (a > 0) * (r2 > .45) * .20 * S_(a, 0, .5) * np.exp(-((yy - aal) / .10) ** 2)                                                    # vastaus: valo tulee veden yli häntä kohti
        return ((e == 4) * k)[:, None] * np.array([1.0, .93, .74])
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, savy, raja[0])


def tee(a):
    D, U, i, raja = a; im = ruutu(D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    D, U, q = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; U.mkdir(parents=True, exist_ok=True); a = time.time(); R = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = [i for i in R if (D / f"{i:05d}.npz").exists()]
    C = cv2.imread(str(D / f"{R[0]:05d}.jpg"))[..., ::-1].astype(np.float32) / 255; E = np.load(D / f"{R[0]:05d}.npz")["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; y = MA.sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); raja = (float(np.percentile(y, 97)), E.shape[0] / 640)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(D, U, i, raja) for i in R]))
    print(len(R), "ruutua", round(time.time() - a, 1), "s")
