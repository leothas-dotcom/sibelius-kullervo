"""Kohtauksen 1 ruudut tauluiksi. Kivi paljastuu vedessä, tuuli kulkee laulussa, valo elää basson mukana.
maalaus.py <otos> <ruudut> <ulos> <i,i | alku:loppu:väli>"""
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import maalaa_kuva as MK
import maalari as MA
import otokset as OT
import otokset1 as O
import taulu as T
from maalari import S_, hx, kohina

LAULU = O.LAULU; AALLOT = O.AALLOT; VASTAUKSET = [q[0] for q in O.VASTAUKSET]


def rengas(kam, t, tb, x, y, W, H, koko, voima, s0, ela=2.6):
    """Leviävä rengas katkonaisina vetoina, joista osa puuttuu: maalattu vihje renkaasta, ei piirretty viiva."""
    a = t - tb; R = []; sk = W / 1440
    if a < 0 or a > ela: return R
    al = voima * (1 - S_(a, .35, ela)); osa = lambda n, q: .15 + .85 * ((np.sin(np.arange(n) * 12.9898 + 7 * s0 + q) * 43758.5453) % 1.0 > .42) * ((np.sin(np.arange(n) * 78.233 + s0) * 12543.123) % 1.0)
    for q, (vari, le) in enumerate((("#ece8da", 1.0), ("#3f5a70", .84))):
        r = (.12 + 1.05 * a ** .70) * le * koko; n = int(14 + 20 * r); f = np.linspace(0, 2 * np.pi, n, endpoint=False) + .4 * s0; P = lambda f: T.kuvaan(kam, np.stack([x + r * np.cos(f), y + r * np.sin(f), 0 * f], 1), W, H); (p, z), (p2, _) = P(f), P(f + .08); d = p2 - p
        L = np.linalg.norm(d, axis=1) * (np.pi / n) / .08 * 1.15; w = (2.7 if q == 0 else 2.3) * sk * np.clip(9 / z, .6, 1.5) * (1.35 if a < .2 else 1); R.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, w, 0 * L, np.tile(hx(vari), (n, 1)), (.95 if q == 0 else .50) * al * osa(n, q), np.full(n, .5), (97 * s0 + np.arange(n)) % 997]))
    return R


def tapahtumat(o, D):
    """Kiven hypyt ja jalkojen renkaat [(hetki, x, y, koko, voima)]."""
    k = np.load(D / "kohdat.npz"); q = OT.OTOKSET[o]; R = [(t, x, y, 1.0 - .07 * j, 1.0) for j, (t, x, y) in enumerate(OT.pomput(o, k["irti"]))] if "heitto" in q else []; A = k["jalka"][k["idx"]]; tt = q["t"][0] + np.arange(len(A)) / 24
    for j in (0, 1):
        v = np.r_[0, np.linalg.norm(np.diff(A[:, j, :2], axis=0), axis=1)] * 24; v = np.convolve(v, np.ones(3) / 3, "same"); ed = -9
        for i in range(len(v)):
            if v[i] > .90 and tt[i] - ed > .70: R.append((tt[i], A[i, j, 0], A[i, j, 1], .34, .50)); ed = tt[i]
    return k["irti"], R


def synty_1(E, H, W):
    """0:00-0:02,4 ei soi mitään: paljas pellava. 0:02,5 koko sointu turpoaa kohinasta puolessa sekunnissa, kaikki äänet yhtä aikaa: niin myös koko kuva. Muualla pellavaa ei näy, koska sille ei ole syytä musiikissa (Niko 27.12.2026)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); n = kohina(H, W, 90 * W / 1440, 31); return (2.52 + .30 * np.clip(.5 + .28 * n, 0, 1)).astype(np.float32)


def ruutu(o, D, i, raja):
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; irti, TA = tapahtumat(o, D); kam = q["kamera"]; joutsenet = [OT.rata(o, k)(t) for k in range(3)] if q.get("joutsenet") else []
    def lisa(im, hg, B, E, R):
        H, W = E.shape; sk = W / 1440; S = sum((rengas(kam, t, tb, x, y, W, H, ko, vo, 3 + j) for j, (tb, x, y, ko, vo) in enumerate(TA)), []); K = []
        for j, (x, y, su) in enumerate(joutsenet):                                        # vana: kaksi viistoa vetojonoa linnun perässä
            for g in (-1, 1):
                u = np.linspace(.3, 2.6, 13); X = np.stack([x + math.sin(su) * u + g * math.cos(su) * u * .33, y - math.cos(su) * u + g * math.sin(su) * u * .33, 0 * u], 1); p, z = T.kuvaan(kam, X, W, H); d = np.gradient(p, axis=0); L = np.linalg.norm(d, axis=1) * .62; S.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, 2.1 * sk * np.clip(9 / z, .5, 1.6), 0 * L, np.tile(hx("#e6e3d8"), (13, 1)), .55 * (1 - u / 2.7), np.full(13, .4), np.arange(13) + 31 * j]))
        if S:
            S = np.concatenate(S).astype(np.float32); S = S[np.isfinite(S).all(1)]; S = S[(S[:, 0] > 1) & (S[:, 1] > 1) & (S[:, 0] < W - 2) & (S[:, 1] < H - 2)]; b, a = S[:, 1].astype(int), S[:, 0].astype(int); S = S[(E[b, a] == 4) & (True if R is None else R[b, a] < t)]; ed = im.copy(); MA.maalaa(im, hg, S, B); im = np.where((E == 4)[..., None], im, ed)
        if "heitto" in q:
            PO = OT.pomput(o, irti); ku = lambda x: T.kuvaan(kam, x, W, H)[0]
            for j, (tb, x, y) in enumerate(PO):
                a = t - tb
                if 0 <= a + .01 < .30:
                    for g in (-1.0, .2, 1.1): kor = (.27 - .07 * abs(g)) * (1 - .08 * j) * math.sin(math.pi * min(1, (a + .06) / .36)); p0, p1 = ku([(x + .07 * g, y, .0), (x + .20 * g + .06, y, kor + .03)]); d = p1 - p0; K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), np.hypot(*d) * .6, np.hypot(*d) * .6, 2.6 * sk, 0, *hx("#f4f1e6"), .75, .6, 40 + j])
            for (ta, xa, ya), (tb, xb, yb) in zip(PO[:-1], PO[1:]):                        # kivi on ollut nyrkissä: se nähdään vasta vedessä
                if ta <= t < tb: u = (t - ta) / (tb - ta); f = lambda u: (xa + (xb - xa) * u, ya + (yb - ya) * u, 4 * u * (1 - u) * .26); p0, p1 = ku([f(max(0, u - .3)), f(u)]); d = p1 - p0; L = max(3.2 * sk, np.hypot(*d) * .22); K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), L, L, 3.0 * sk, 0, *hx("#4a4540"), .85, .5, 5])
            if K: ed = im.copy(); MA.maalaa(im, hg, np.array(K, np.float32), B); im = np.where(np.isin(E, (0, 3, 4))[..., None], im, ed)
        return im
    def savy(x, y, e, r):
        H = 640 * raja[1]; u = (t - 2.5) / .984; v = np.where(r > .5, u % 2, (u + 1) % 2); r2 = (r * 7919) % 1.0; k = (r2 < .22) * .10 * np.exp(-1.5 * v) * S_(v, 0, .12)       # basson keinu
        for tb in AALLOT:                                                                 # laulussa tuuli kulkee veden yli kaukaa lähelle kerran tahdissa
            a = t - tb
            if -.4 < a < 2.2: k = k + (r2 > .35) * .13 * np.exp(-((y / H - (.26 + .34 * a)) / .11) ** 2) * S_(a, -.4, .2)
        return ((e == 4) * k)[:, None] * np.array([1.0, .95, .80])
    def savytys(P, E):                                                                    # ennen laulua kesä on vasta aavistus, laulussa värit aukeavat, lopussa ne kylmenevät
        g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; k = 1 + (-.24 + .32 * S_(t, LAULU[0] - .6, LAULU[0] + 1.2)) - .30 * S_(t, 44.3, 51.0); va = np.array([1.0, 1.0, 1.0]) + np.array([.018, .006, -.022]) * S_(t, LAULU[0] - .6, LAULU[0] + 1.2) * (1 - S_(t, 43.5, 49.0)) + np.array([-.035, -.005, .03]) * S_(t, 46.0, 52.0); va = va - .05 * (S_(t, 16.2, 17.0) * (1 - S_(t, 19.8, 21.0)))      # 0:16,4 sointu tummuu, pilvi käy auringon edessä
        k = np.where((E == 8)[..., None], k * (1 - .24 * S_(t, LAULU[0] - .6, LAULU[0] + 1.2) * (1 - S_(t, 44.3, 51.0))), k).astype(np.float32)      # iho ei saa oranssia laulun lämmössä
        return (g + (P - g) * k) * va
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, savy, raja[0], synty_1 if o == "1" and t < 3.6 else None, t, savytys)


def tee(a):
    o, D, U, i, raja = a; im = ruutu(o, D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    o, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; U.mkdir(parents=True, exist_ok=True); a = time.time(); R = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = [i for i in R if (D / f"{i:05d}.npz").exists() and not (U / f"{i:05d}.jpg").exists()]
    f = sorted(D.glob("0*.jpg"))[0]; C = cv2.imread(str(f))[..., ::-1].astype(np.float32) / 255; E = np.load(f.with_suffix(".npz"))["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; y = MA.sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); raja = (float(np.percentile(y, 97)), E.shape[0] / 640)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(o, D, U, i, raja) for i in R]))
    print(o, len(R), "ruutua", round(time.time() - a, 1), "s")
