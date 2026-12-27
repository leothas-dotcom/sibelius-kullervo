"""Kohtauksen 1 ruudut tauluiksi. Kivi paljastuu vedessä, tuuli kulkee laulussa, valo elää basson mukana.
maalaus.py <otos> <ruudut> <ulos> <i,i | alku:loppu:väli | kaikki>"""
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
    """Leviävä rengas pieninä, tiheinä vetoina, joiden voima vaihtelee pehmeästi kehää pitkin: vaalea harja ja tumma laakso, ei katkoviivaa."""
    a = t - tb; R = []; sk = W / 1440
    if a < 0 or a > ela: return R
    al = voima * (1 - S_(a, .35, ela))
    for q, (vari, le) in enumerate((("#dfe7ea", 1.0), ("#3f5a70", .88))):
        r = (.12 + 1.05 * a ** .70) * le * koko; n = int(36 + 60 * r); f = np.linspace(0, 2 * np.pi, n, endpoint=False) + .4 * s0; u = (np.sin(np.arange(n) * 12.9898 + 7 * s0 + q) * 43758.5453) % 1.0; rr = r * (1 + .025 * np.sin(5 * f + s0) + .018 * (u - .5)); P = lambda f: T.kuvaan(kam, np.stack([x + rr * np.cos(f), y + rr * np.sin(f), 0 * f], 1), W, H); (p, z), (p2, _) = P(f), P(f + .05); d = p2 - p
        L = np.linalg.norm(d, axis=1) * (np.pi / n) / .05 * (.7 + .6 * u); w = (2.0 if q == 0 else 2.2) * sk * np.clip(8 / z, .45, 1.7) * (.7 + .6 * u); vo = np.clip(.45 + .40 * np.sin(2 * f + 1.7 * s0) + .30 * np.sin(5 * f + s0), .05, 1); R.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, w, 0 * L, np.tile(hx(vari), (n, 1)), (.80 if q == 0 else .45) * al * vo, np.full(n, .45), (97 * s0 + np.arange(n)) % 997]))
    return R


def tipat(im, hg, S):
    """Pisarat pehmeinä pyöreinä täplinä (siveltimen kärki), ei suorakaiteina. Rivi: x, y, kulma, puolipituus, -, leveys, -, väri 3, peitto, ..."""
    H, W = im.shape[:2]
    for x, y, k, L, _, w, _, c0, c1, c2, al in S[:, :11]:
        a, b = max(L, w * .5), w * .5; r = int(a + 2.5); xi, yi = int(x), int(y)
        if al < .03 or xi < r or yi < r or xi >= W - r or yi >= H - r: continue
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); xx, yy = xx - (x - xi), yy - (y - yi); u, v = xx * math.cos(k) + yy * math.sin(k), -xx * math.sin(k) + yy * math.cos(k); d = np.sqrt((u / a) ** 2 + (v / b) ** 2); m = al * np.clip((1.0 - d) * b + .5, 0, 1); q = np.s_[yi - r:yi + r + 1, xi - r:xi + r + 1]
        im[q] = im[q] * (1 - m[..., None]) + m[..., None] * np.array([c0, c1, c2], np.float32) * (1 + .06 * np.clip(-v / b, -1, 1))[..., None]; hg[q] = np.maximum(hg[q], .8 * m)


def tapahtumat(o, D):
    """Renkaat vedessä [(hetki, x, y, koko, voima)] ja roiskeet [(hetki, x, y, koko)]: kiven hypyt, tasajalkahypyt ja askeleet, joissa jalka oikeasti painuu veteen."""
    k = np.load(D / "kohdat.npz"); q = OT.OTOKSET[o]; R, S = [], []; A = k["jalka"]; tt = q["t"][0] + np.arange(len(A)) / 24
    if "heitto" in q: R = [(t, x, y, 1.0 - .07 * j, 1.0) for j, (t, x, y) in enumerate(OT.pomput(o, k["irti"]))]
    if "heitto" in q: S = [(t, x, y, .50 - .04 * j) for j, (t, x, y) in enumerate(OT.pomput(o, k["irti"]))]
    if not q.get("poika", True): return k["irti"], R, S
    iso = [t for t, _ in q.get("roiskeet", ())]
    for t, ko in q.get("roiskeet", ()):
        i = int(np.clip(round((t - q["t"][0]) * 24) + 1, 0, len(A) - 1)); x, y = A[i].mean(0)[:2]; S.append((t, x, y, ko)); R += [(t, x, y, 1.9 * ko, 1.0), (t + .22, x, y, 1.4 * ko, .7)]
    for j in (0, 1):
        z = A[:, j, 2]; pohja = np.array([z[max(0, i - 14):i + 15].min() for i in range(len(z))]); ed = -9
        for i in range(2, len(z)):
            if z[i] - pohja[i] < .025 <= z[i - 1] - pohja[i - 1] and tt[i] - ed > .30 and pohja[i] < -.02 and all(abs(tt[i] - t) > .3 for t in iso):
                R.append((tt[i], A[i, j, 0], A[i, j, 1], .42, .60)); ed = tt[i]
                if q.get("askelroiskeet"): S.append((tt[i], A[i, j, 0], A[i, j, 1], .26))
    return k["irti"], R, S


def roiske(kam, t, t0, x, y, koko, W, H, s0, este):
    """Vesi: kaulus nousee sormina, siitä irtoaa pisaroita ja pintaan jää vaahtoa. Kaikki putoaa painovoiman mukaan. Lyhyitä, erikokoisia siveltimen töpäyksiä. este(px, py, etäisyys) -> pisara jää pojan taakse."""
    a = t - t0; sk = W / 1440
    if a < -.02 or a > 1.5: return []
    r = np.random.default_rng(int(1000 * t0) % 9973 + s0); a = max(a, .02); k = .60 + .40 * min(koko, 1.3); so = r.uniform(0, 2 * np.pi, int(9 + 7 * koko)); sv = r.uniform(.55, 1.15, len(so)); U = []
    def lisaa(f, vr, vz, r0, lev, piko, al, sin):
        """f kulma, vr ja vz nopeudet, lev siveltimen leveys (m), piko pituus leveyksinä, al peitto, sin = kuinka moni on sinisen puolella"""
        rr, z = r0 + vr * a, vz * a - 4.9 * a * a; n = len(f); X = np.stack([x + rr * np.cos(f), y + rr * np.sin(f), z], 1); h = .02; X2 = np.stack([x + (rr + vr * h) * np.cos(f), y + (rr + vr * h) * np.sin(f), z + (vz - 9.8 * a) * h], 1); (p, d), (p2, _) = T.kuvaan(kam, X, W, H), T.kuvaan(kam, X2, W, H); v = p2 - p; mit = W * kam[2] / 36 / d
        w = np.clip(lev * mit, 1.0 * sk, 16 * sk); L = w * piko; u = r.random(n); va = np.where((u < .55)[:, None], hx("#fbf9f1"), np.where((u < 1 - sin)[:, None], hx("#dde8ee"), hx("#9fbdd3"))); ok = (z > -.012) & np.isfinite(p).all(1) & (p[:, 0] > 1) & (p[:, 1] > 1) & (p[:, 0] < W - 2) & (p[:, 1] < H - 2)
        S = np.column_stack([p, np.arctan2(v[:, 1], v[:, 0]) + r.normal(0, .25, n), L, L, w, 0 * L, va, al, np.full(n, .7), (s0 * 131 + np.arange(n) + len(U) * 400) % 997])[ok]; U.append(S[~este(S[:, 0].astype(int), S[:, 1].astype(int), d[ok])])
    n = int(150 * koko); i = r.integers(0, len(so), n); q = r.random(n) ** .8                  # sormet: pohja hidas ja leveä, kärki nopea ja kapea
    lisaa(so[i] + r.normal(0, .10, n), (.45 + .75 * q) * sv[i] * k, (.5 + 2.5 * q) * sv[i] * k, .09, (.030 - .018 * q) * r.uniform(.7, 1.3, n), r.uniform(.7, 1.5, n), np.clip(.95 - .75 * a - .25 * q * r.random(n), .0, .95), .30)
    n = int(230 * koko); i = r.integers(0, len(so), n)                                       # pisarat: enimmäkseen pieniä, muutama iso
    lisaa(so[i] + r.normal(0, .30, n), r.uniform(.3, 2.3, n) * k, r.uniform(1.0, 3.9, n) * r.uniform(.6, 1.0, n) * k, .10, .005 + .011 * r.random(n) ** 3, r.uniform(.5, 1.1, n), np.clip(.95 - .45 * a, .2, .95) * r.uniform(.6, 1, n), .25)
    n = int(90 * koko); f = r.uniform(0, 2 * np.pi, n); R_ = (.12 + .55 * min(1, a / .8) ** .6 * k) * r.uniform(.25, 1.05, n) ** .7                        # vaahto pinnassa
    X = np.stack([x + R_ * np.cos(f), y + R_ * np.sin(f), 0 * f], 1); p, d = T.kuvaan(kam, X, W, H); mit = W * kam[2] / 36 / d; ok = np.isfinite(p).all(1) & (p[:, 0] > 1) & (p[:, 1] > 1) & (p[:, 0] < W - 2) & (p[:, 1] < H - 2); w = np.clip(.011 * mit * r.uniform(.6, 1.5, n), 1.0 * sk, 7 * sk); L = w * r.uniform(1.2, 3.0, n)
    S = np.column_stack([p, r.normal(0, .12, n), L, L, w, 0 * L, np.where((r.random(n) < .6)[:, None], hx("#f3f3ec"), hx("#b9cfde")), np.clip(.75 * (1 - a / 1.45), 0, 1) * r.uniform(.5, 1, n), np.full(n, .5), (s0 * 77 + np.arange(n)) % 997])[ok]; U.insert(0, S[~este(S[:, 0].astype(int), S[:, 1].astype(int), d[ok])]); return U


def ruutu(o, D, i, raja):
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; irti, TA, RO = tapahtumat(o, D); kam = q["kamera"]; joutsenet = [OT.rata(o, k)(t) for k in range(3)] if q.get("joutsenet") else []; ed_ = [OT.rata(o, k)(t - .5) for k in range(3)] if joutsenet else []; vauhti = [math.hypot(a[0] - b[0], a[1] - b[1]) * 2 for a, b in zip(joutsenet, ed_)]
    jalat = np.load(D / "kohdat.npz")["jalka"]; oma = np.linalg.norm(np.array([*jalat[min(i, len(jalat) - 1)].mean(0)[:2], .6]) - np.array(kam[0])); Hk = np.load(D / f"{i:05d}.npz")["esi"].shape[0]
    def lisa(im, hg, B, E, R):
        H, W = E.shape; sk = W / 1440; S = sum((rengas(kam, t, tb, x, y, W, H, ko, vo, 3 + j) for j, (tb, x, y, ko, vo) in enumerate(TA)), []); K = []
        for j in range(len(joutsenet)):                                                   # vana: linnun oikeaa kulkureittiä pitkin aukeavat pienet laineet
            ta = np.linspace(.22, 2.4, 26); Q_ = np.array([OT.rata(o, j)(t - a) for a in ta]); v_ = np.gradient(Q_[:, :2], axis=0) / -(ta[1] - ta[0]); vv = np.hypot(*v_.T); no = np.stack([-v_[:, 1], v_[:, 0]], 1) / (vv[:, None] + 1e-6)
            for g in (-1, 1):
                X = np.column_stack([Q_[:, :2] + g * no * (.10 + .26 * ta * np.minimum(vv, 1))[:, None], 0 * ta]); p, z = T.kuvaan(kam, X, W, H); d = np.gradient(p, axis=0); L = np.linalg.norm(d, axis=1) * .55; S.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, 1.9 * sk * np.clip(8 / z, .45, 1.6), 0 * L, np.tile(hx("#dfe6e8"), (26, 1)), .50 * np.clip((vv - .12) / .5, 0, 1) * (1 - ta / 2.5), np.full(26, .4), np.arange(26) + 31 * j]))
        if S:
            S = np.concatenate(S).astype(np.float32); S = S[np.isfinite(S).all(1)]; S = S[(S[:, 0] > 1) & (S[:, 1] > 1) & (S[:, 0] < W - 2) & (S[:, 1] < H - 2)]; b, a = S[:, 1].astype(int), S[:, 0].astype(int); S = S[(E[b, a] == 4) & (True if R is None else R[b, a] < t)]; ed = im.copy(); tipat(im, hg, S); im = np.where((E == 4)[..., None], im, ed)
        if "heitto" in q:
            PO = OT.pomput(o, irti); ku = lambda x: T.kuvaan(kam, x, W, H)[0]
            for (ta, xa, ya), (tb, xb, yb) in zip(PO[:-1], PO[1:]):                        # kivi on ollut nyrkissä: se nähdään vasta vedessä
                if ta <= t < tb: u = (t - ta) / (tb - ta); f = lambda u: (xa + (xb - xa) * u, ya + (yb - ya) * u, 4 * u * (1 - u) * .26); p0, p1 = ku([f(max(0, u - .3)), f(u)]); d = p1 - p0; L = max(3.2 * sk, np.hypot(*d) * .22); K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), L, L, 3.0 * sk, 0, *hx("#4a4540"), .85, .5, 5])
            if K: ed = im.copy(); MA.maalaa(im, hg, np.array(K, np.float32), B); im = np.where(np.isin(E, (0, 3, 4))[..., None], im, ed)
        este = lambda a, b, d: np.isin(E[b, a], (8, 9, 10, 11)) & (d > oma + .05); K = sum((roiske(kam, t, tb, x, y, ko, W, H, 3 + j, este) for j, (tb, x, y, ko) in enumerate(RO)), [])
        if K:
            K = np.concatenate(K).astype(np.float32)
            if len(K): tipat(im, hg, K)
        return im
    def savy(x, y, e, r):
        H = Hk; u = (t - 2.5) / .984; v = np.where(r > .5, u % 2, (u + 1) % 2); r2 = (r * 7919) % 1.0; k = (r2 < .22) * .10 * np.exp(-1.5 * v) * S_(v, 0, .12)       # basson keinu
        for tb in AALLOT:                                                                 # laulussa tuuli kulkee veden yli kaukaa lähelle kerran tahdissa
            a = t - tb
            if -.4 < a < 2.2: k = k + (r2 > .35) * .13 * np.exp(-((y / H - (.26 + .34 * a)) / .11) ** 2) * S_(a, -.4, .2)
        return ((e == 4) * k)[:, None] * np.array([1.0, .95, .80])
    def savytys(P, E):                                                                    # värit aukeavat laulussa täyteen kesään ja sammuvat 35,5-38 yläsävelten mukana; 51,3 outo sointu tuo kohtauksen ainoan pilven varjon
        H, W = E.shape; g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; la = S_(t, LAULU[0] - 1.1, LAULU[0] + .5) * (1 - S_(t, 35.5, 38.1)); k = 1 - .10 + .20 * la - .12 * S_(t, 47.3, 51.5); va = np.array([1.0, 1.0, 1.0]) * (1 + .03 * la) + np.array([.022, .008, -.024]) * la + np.array([-.030, -.006, .022]) * S_(t, 36.5, 50.0)
        k = np.where((E == 8)[..., None], k * (1 - .16 * la), k).astype(np.float32); im = (g + (P - g) * k) * np.where(np.isin(E, (8, 9))[..., None], 1 + (va - 1) * .35, va)      # iho ja paita eivät kellastu
        im = np.where((E == 8)[..., None], np.where(im > .74, .74 + .235 * np.tanh((im - .74) / .235), im), im)      # kirkas iho ei pala puhki
        if t > 51.0:                                                                      # varjo nousee rannalta hänen ylitseen ja pysähtyy: joutsenet jäävät aurinkoon
            y, x = np.mgrid[0:H, 0:W].astype(np.float32); reuna = 1.02 - .397 * S_(t, 51.1, 52.6) + .004 * np.sin(11 * x / W) + .003 * np.sin(29 * x / W + 1); m = S_(y / H - reuna, -.012, .016) * (E != 0) * (E != 2); im = im * (1 - m[..., None] * np.array([.50, .43, .30]))
        return im
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, savy, raja[0], None, t, savytys)


def tee(a):
    o, D, U, i, raja = a; im = ruutu(o, D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    o, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; U.mkdir(parents=True, exist_ok=True); a = time.time(); R = [] if q == "kaikki" else list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = sorted(int(f.stem) for f in D.glob("0*.npz")) if q == "kaikki" else R; R = [i for i in R if (D / f"{i:05d}.npz").exists() and not (U / f"{i:05d}.jpg").exists()]
    f = sorted(D.glob("0*.jpg"))[0]; C = cv2.imread(str(f))[..., ::-1].astype(np.float32) / 255; E = np.load(f.with_suffix(".npz"))["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; y = MA.sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); raja = (float(np.percentile(y, 97)), E.shape[0] / 640)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(o, D, U, i, raja) for i in R]))
    print(o, len(R), "ruutua", round(time.time() - a, 1), "s")
