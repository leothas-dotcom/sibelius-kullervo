"""Kohtaus 1 maalaukseksi: jokainen soitettu tapahtuma on kuvassa. Tyhjä pellava täyttyy vedoilla, kivi pomppii viisikon lyönneillä, renkaat leviävät, vesi keinuu basson mukana.
.venv/Scripts/python.exe osa2/kohtaus1/taulu.py <otos A-D> <ruudut> <ulos> [i,.. | alku:loppu:väli] [edellisen otoksen viimeinen taulu]"""
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import maalari as MA
import otokset1 as O
import paikat1 as P1
from maalari import S_, hx, kohina, sumea

LIIKKUVAT = (2, 6, 7, 8, 9, 10, 11, 12, 14, 15)
JARJ = [0, 2, 3, 4, 12, 14, 5, 13, 6, 7, 10, 8, 15, 9, 11]                                # kaukaa lähelle; 14 poikanen, 15 silmät
VEDOT = {k: v[0] for k, v in MA.VEDOT.items()}; VEDOT[14] = VEDOT[12]; VEDOT[15] = (4, 1.3, 2.8, .004, .15)
KAMERAT = {"A": P1.KAMERA_A, "C": P1.KAMERA_A}
_m = {}


def kanta(k):
    p, q = np.array(k[0], float), np.array(k[1], float); f = (q - p) / np.linalg.norm(q - p); o = np.cross(f, [0, 0, 1.0]); o /= np.linalg.norm(o); return p, o, np.cross(o, f), f


def kuvaan(k, X, W, H):
    """Maailman pisteet (n, 3) kuvan pisteiksi (x, y) ja etäisyydeksi."""
    p, o, u, f = kanta(k); d = np.asarray(X, float) - p; z = d @ f; s = k[2] / 36 * W; return np.stack([W / 2 + s * (d @ o) / z, H / 2 - s * (d @ u) / z], -1), z


# ---------- milloin mikin kohta kankaasta maalataan ----------

def synty(otos, E, H, W):
    """Hetki (s), jolloin piste maalataan. A: kangas täyttyy musiikin mukana. Muut otokset maalataan edellisen taulun päälle puolessa sekunnissa."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H; n = kohina(H, W, 60 * W / 1440, 31)
    if otos != "A":
        t0 = O.OTOKSET[otos][0]; return t0 - .05 + .45 * np.clip(np.hypot(x - .5, (y - .5) * .7) / .6, 0, 1) + .05 * n
    v, va, lau = O.VIISIKOT, O.VASTAUKSET, O.LAULU[0]; R = np.full((H, W), lau - .6, np.float32); vesi = np.isin(E, (4, 12, 14))
    px, py = P1.POIKA; (q,), _ = kuvaan(P1.KAMERA_A, [(px, py, 1.6)], W, H); d = np.hypot(x - q[0] / W, (y - q[1] / H) * H / W)
    nauha = vesi & (np.abs(y - .765 + .010 * n) < .070)                                    # ensimmäinen pitkä ääni: yksi veto vettä kankaan poikki
    R = np.where(vesi, va[0][0] + 2.6 + 2.2 * np.abs(x - .55) + .15 * n, R)
    R = np.where(vesi & (y < .70), va[0][0] + 1.0 + .9 * x, R)                             # vastauksen toinen ääni: vesi vastarannan alla
    R = np.where(nauha, v[0][0] + .95 * x + .03 * n, R)
    maa = np.isin(E, (5, 13)); R = np.where(maa, np.where(d < .20, 4.45 + 4.6 * d, v[2][0] + 3.6 * np.clip((d - .20) / .5, 0, 1) + .12 * n), R)      # toinen: ranta hänen jalkojensa alla, sitten muu ranta
    R = np.where(np.isin(E, (8, 9, 10, 11, 15)), 4.55 + .5 * np.clip((y - .62) / .25, 0, 1), R)                                            # poika ennen toista heittoa
    R = np.where(E == 3, va[0][0] + .75 * np.abs(x - .05), R)                               # laskeva vastaus: vastaranta
    ta = E == 0; R = np.where(ta, va[1][0] + .3 + 3.6 * np.clip((.57 - y) / .57, 0, 1) ** .9 + .22 * n, R); R = np.where(ta & (y > .49), va[0][0] + 1.9 + .7 * x + .1 * n, R)
    R = np.where(E == 6, va[1][0] + .2 + 2.4 * np.clip((.86 - y) / .86, 0, 1), R); R = np.where(E == 7, va[1][0] + 2.4 + 2.3 * np.clip((.55 - y) / .55, 0, 1) + .2 * n, R)
    return np.where(E == 2, lau - 1.6 + .9 * np.abs(x - .75), R).astype(np.float32)


# ---------- vedet: renkaat, kivi, roiskeet ----------

def renkaat(otos, t, W, H, viides, irti):
    """Lisävedot veden päälle: (vedot, kivet). Rengas = lyhyitä vetoja ympyrällä: vaalea harja ja tumma sisäreuna. Kivi = pieni tumma veto."""
    k = KAMERAT.get(otos)
    if k is None: return np.zeros((0, 13), np.float32), np.zeros((0, 13), np.float32)
    S, K = [], []; sk = W / 1440
    for h, he in enumerate(O.HEITOT):
        if not (he["irti"] - .1 < t < he["irti"] + 6): continue
        PO = O.pomput(h, viides=viides); al = irti[h] if irti is not None else (P1.POIKA[0] + .45, P1.POIKA[1] + .3, 1.85)
        for j, (tb, x, y) in enumerate(PO):
            a = t - tb
            if a < -.02: continue
            ela = 3.6; voi = (1 - S_(a, .9, ela)) * (1 - .06 * j)
            for q, (vari, le) in enumerate((("#fffdf2", 1.0), ("#2f5a86", .84))):
                r = (.30 + 1.25 * max(a, 0) ** .72) * le; n = int(20 + 16 * r); f = np.linspace(0, 2 * np.pi, n, endpoint=False) + .3 * j
                X = np.stack([x + r * np.cos(f), y + r * np.sin(f), 0 * f], 1); p, z = kuvaan(k, X, W, H); p2, _ = kuvaan(k, np.stack([x + r * np.cos(f + .1), y + r * np.sin(f + .1), 0 * f], 1), W, H); d = p2 - p
                L = np.linalg.norm(d, axis=1) * (np.pi / n) / .1 * 1.25; s = 97 * j + 13 * h + np.arange(n)
                w = np.full(n, (2.5 if q == 0 else 2.0) * sk * (1.5 if a < .25 else 1)) * np.clip(15 / z, .7, 1.4); c = hx(vari)
                S.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, w, 0 * L, np.tile(c, (n, 1)), np.full(n, (.95 if q == 0 else .62) * voi), np.full(n, .5), s % 997]))
            if a < .30:                                                                 # roiske: kolme pystyä vetoa
                for g in (-1, 0, 1):
                    kor = (.55 - .12 * abs(g)) * (1 - .06 * j) * math.sin(math.pi * min(1, (a + .07) / .37)); (p0, p1), z = kuvaan(k, [(x + .10 * g, y, .02), (x + .22 * g, y, kor + .05)], W, H); d = p1 - p0; m = (p0 + p1) / 2
                    K.append([*m, math.atan2(d[1], d[0]), np.hypot(*d) * .6, np.hypot(*d) * .6, 2.4 * sk, 0, *hx("#fffef6"), .95, .6, 40 + g + 7 * j])
        R = [(he["irti"], *al)] + [(tb, x, y, 0.0) for tb, x, y in PO]
        for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(R[:-1], R[1:]):
            if ta <= t < tb:
                u = (t - ta) / (tb - ta); ko = .10 + .9 * (tb - ta) if za > .1 else .32
                q = lambda u: (xa + (xb - xa) * u, ya + (yb - ya) * u, za * (1 - u) + zb * u + ko * 4 * u * (1 - u) * (.35 if za > .1 else 1))
                (p0, p1), z = kuvaan(k, [q(max(0, u - .22)), q(u)], W, H); d = p1 - p0; m = (p0 + p1) / 2; L = max(3.2 * sk, np.hypot(*d) * .55); K.append([*m, math.atan2(d[1], d[0]), L, L, 2.6 * sk, 0, *hx("#2b2430"), .95, .6, 5])
    f = lambda A: np.array(np.concatenate(A) if A and np.ndim(A[0]) == 2 else A, np.float32).reshape(-1, 13)
    return f(S), f(K)


# ---------- taulu ----------

def lue(D, i, tukka):
    C = cv2.imread(str(D / f"{i:05d}.jpg"))[..., ::-1].astype(np.float32) / 255; d = np.load(D / f"{i:05d}.npz"); E = d["esi"].astype(np.int32)
    if tukka: k = cv2.morphologyEx((E == 11).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); E[(k > 0) & (E == 8)] = 11                                  # päänahka hiusten välistä on tukkaa
    return C, E, d["nor"].astype(np.float32) / 127, d["suu"].astype(np.float32) / 127, d


def pisteet(D, i, H, W, E):
    sk = W / 1440; tih = 1 / sk ** 2
    if "s" not in _m:
        r = np.random.default_rng(12); n = int(H * W / 20 * tih); _m["s"] = (r.uniform(0, W, n), r.uniform(0, H, n), r.choice(3, n, p=[.16, .36, .48]), r.integers(0, 10 ** 6, n).astype(float), np.full(n, -1)); f = D / "rata.npz"; _m["r"] = dict(np.load(f)) if f.exists() else None
    s = _m["s"]
    if _m["r"] is None:
        r = np.random.default_rng(13); n = int(H * W / 14 * tih); x, y = r.uniform(0, W, n), r.uniform(0, H, n); e = E[y.astype(int), x.astype(int)]; ok = np.isin(e, LIIKKUVAT); m = (x[ok], y[ok], r.choice(3, n, p=[.14, .34, .52])[ok], r.integers(0, 10 ** 6, n)[ok].astype(float), e[ok])
    else:
        q = _m["r"]; k = int(np.searchsorted(q["i"], i)); m = (q["X"][k], q["Y"][k], q["ker"], q["sd"], np.where(q["elossa"][k], q["e"], -9))
    return [np.concatenate([a, b]) for a, b in zip(s, m)]


def tee_radat(D, ruudut):
    r = np.random.default_rng(13); X = Y = None; XX, YY = [], []; edel = None; valinta = lambda n: r.choice(3, n, p=[.14, .34, .52])
    for i in ruudut:
        d = np.load(D / f"{i:05d}.npz"); E, vek = d["esi"].astype(np.int32), d["vx"].astype(np.float32); H, W = E.shape; n = int(H * W / 14 * (1440 / W) ** 2); x, y = r.uniform(0, W, n), r.uniform(0, H, n); q = E[y.astype(int), x.astype(int)]; ok = np.isin(q, LIIKKUVAT)
        if X is not None:
            a, b = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int); oik = edel[2][b, a] == e; X = X - np.where(oik, edel[1][b, a] * (i - edel[0]), 0); ok &= edel[2][y.astype(int), x.astype(int)] != q; m = int(ok.sum())
            for T in (XX, YY): T[:] = [np.r_[t, np.full(m, -99., np.float32)] for t in T]
            X, Y, e, ker, sd = np.r_[X, x[ok]], np.r_[Y, y[ok]], np.r_[e, q[ok]], np.r_[ker, valinta(m)], np.r_[sd, r.integers(0, 10 ** 6, m).astype(float)]
        else: X, Y, e = x[ok], y[ok], q[ok]; ker, sd = valinta(len(X)), r.integers(0, 10 ** 6, len(X)).astype(float)
        XX.append(X.astype(np.float32)); YY.append(Y.astype(np.float32)); edel = (i, vek, E)
    X, Y = np.array(XX), np.array(YY); np.savez(D / "rata.npz", i=np.array(ruudut), X=X, Y=Y, elossa=X > -50, e=e, ker=ker, sd=sd); return X.shape


def ruutu(otos, D, i, edel):
    """Yksi piirros. Pohja on pellava tai edellinen taulu; veto ilmestyy, kun sen hetki on tullut."""
    t = O.OTOKSET[otos][0] + i / 24; C, E, nor, suu, lis = lue(D, i, otos in "AC"); H, W = E.shape; sk = W / 1440
    if "B" not in _m: _m["B"] = MA.harjakset(); _m["K"] = MA.kangas(H, W, sk)
    K = _m["K"]; kk = KAMERAT.get(otos) or tuple(np.array(q) for q in np.load(D / "kamera.npz").values()); _, oi, yl, _ = kanta(kk); MA.kamera = lambda: (oi, yl)
    E8 = np.where(E == 14, 12, np.where(E == 15, 8, E)); A = MA.suunnat(E8, nor, suu, sk); hC, _ = MA.varit(C, E8)
    if otos == "A":                                                                       # ennen laulua kesä on vasta aavistus: värit avautuvat vasta 0:26
        g = (hC @ np.array([.3, .59, .11], np.float32))[..., None]; a = .30 * (1 - S_(t, O.LAULU[0] - 2.5, O.LAULU[0])); hC = (hC * (1 - a) + a * (g * .75 + .25) * np.array([.97, 1.0, 1.04])).astype(np.float32)
    elif otos in "BC":
        g = (hC @ np.array([.3, .59, .11], np.float32))[..., None]; a = .16 * (1 - S_(t, 43.0, 49.0)); hC = np.clip(g + (hC - g) * (1 + a), 0, 1) * np.array([1 + .25 * a, 1 + .06 * a, 1 - .15 * a]); hC = np.clip(hC, 0, 1).astype(np.float32)
    else: g = (hC @ np.array([.3, .59, .11], np.float32))[..., None]; hC = (hC * .88 + .12 * g * np.array([.94, 1.0, 1.10])).astype(np.float32)
    R = synty(otos, E, H, W); di = cv2.distanceTransform((np.abs(cv2.Laplacian(E.astype(np.float32), cv2.CV_32F)) < .5).astype(np.uint8), cv2.DIST_L2, 3); lin = hx("#b59c7a") * (.80 + .34 * K)[..., None]
    x, y, ker, sd, pid = pisteet(D, i, H, W, E); xi, yi = np.clip(x, 0, W - 1).astype(int), np.clip(y, 0, H - 1).astype(int); e = E[yi, xi]; r = lambda k: ((np.sin(sd * (12.9898 + k * 7.1) + k) * 43758.5453) % 1.0)
    ok = (x > 0) & (y > 0) & (x < W) & (y < H) & ((pid < 0) & ~np.isin(e, LIIKKUVAT) | (pid == e)) & (R[yi, xi] + .22 * (r(11) - .4) < t)
    if edel is not None: po = cv2.imread(edel)[..., ::-1].astype(np.float32) / 255
    else: po = lin
    pe = (.86 + .10 * (1 - K))[..., None]; al = sumea(hC, 2.2 * sk) * pe + hx("#a98f6f") * (1 - pe); m = S_(t - R - .10, 0, .30)[..., None] * (.94 if otos == "A" else 1); im = (al * m + po * (1 - m)).astype(np.float32); hg = np.zeros((H, W), np.float32)
    T = np.zeros((20, 5), np.float32)
    for q, a in VEDOT.items(): T[q] = a
    p = T[e]; koko = np.array([1.55, 1.0, .62])[ker]; L = p[:, 0] * sk * koko * (.7 + .6 * r(1)); w = p[:, 1] * sk * koko * (.75 + .5 * r(2)); ok &= r(3) < np.array([.34, .75, 1.0])[ker] * p[:, 2] / 2.8
    x, y, ker, sd, e, xi, yi, p, L, w = (q[ok] for q in (x, y, ker, sd, e, xi, yi, p, L, w))
    an = A[yi, xi] + (r(4) - .5) * .30 + np.where(r(5) > .5, 0, np.pi); w = np.minimum(w, di[yi, xi] * .9 + 1.0 * sk)
    U = MA.ulottuvuus(E, x.astype(np.float32), y.astype(np.float32), an.astype(np.float32), L.astype(np.float32), e); c = np.zeros((len(x), 3), np.float32); n = 0
    for f in (-.5, 0, .5):
        a = np.clip(x + np.cos(an) * np.where(f > 0, U[:, 0], U[:, 1]) * f, 0, W - 1).astype(int); b = np.clip(y + np.sin(an) * np.where(f > 0, U[:, 0], U[:, 1]) * f, 0, H - 1).astype(int); s = (E[b, a] == e)[:, None]; c += hC[b, a] * s; n = n + s
    c /= np.maximum(n, 1); j = p[:, 3:4]; c = c + j * 3.2 * (r(6)[:, None] - .5) + j * 1.3 * (np.stack([r(7), r(8), 1 - r(7)], 1) - .5)
    va = e == 4                                                                          # basson keinu: joka lyönnillä (0,98 s) joukko vaakavetoja kirkastuu ja hiipuu
    u = (t - 2.5) / .984; v = np.where(r(12) > .5, u % 2, (u + 1) % 2); c = c + (va * (r(13) < .30) * .15 * np.exp(-1.6 * v) * S_(v, 0, .12))[:, None] * np.array([1, 1, .92])
    jar = np.zeros(20); jar[JARJ] = np.arange(len(JARJ)); o = np.argsort(jar[e] * 10 + ker + .9 * r(0), kind="stable"); S = np.column_stack([x, y, an, U[:, 0], U[:, 1], w, (r(10) - .5) * L * .16, np.clip(c, 0, 1), np.full(len(x), .90), p[:, 4], sd % 9973]).astype(np.float32)[o]
    lisa = np.load(D / "kohdat.npz", allow_pickle=True) if (D / "kohdat.npz").exists() else {}; SR, SK = renkaat(otos, t, W, H, lisa["viides"] if "viides" in lisa else None, lisa["irti"] if "irti" in lisa else None)
    raja = np.searchsorted(jar[e][o], jar[4], side="right"); MA.maalaa(im, hg, S[:raja], _m["B"])
    if len(SR):
        q = (SR[:, 0] > 1) & (SR[:, 1] > 1) & (SR[:, 0] < W - 2) & (SR[:, 1] < H - 2); SR = SR[q]; SR = SR[E[SR[:, 1].astype(int), SR[:, 0].astype(int)] == 4]; SR = SR[R[SR[:, 1].astype(int), SR[:, 0].astype(int)] < t]
        ed = im.copy(); MA.maalaa(im, hg, SR, _m["B"]); im = np.where((E == 4)[..., None], im, ed)
    MA.maalaa(im, hg, S[raja:], _m["B"])
    if len(SK): ed = im.copy(); MA.maalaa(im, hg, SK, _m["B"]); im = np.where(np.isin(E, (0, 3, 4, 12, 14))[..., None], im, ed)      # kivi ja roiske jäävät rannan taakse
    if "viivat" in lis: im = kasvoviivat(im, lis["viivat"], sk, E)
    hk = hg + .20 * K * (1 - .4 * np.clip(hg, 0, 1)); hk = sumea(hk.astype(np.float32), .8 * sk); v = (cv2.Sobel(hk, cv2.CV_32F, 1, 0, ksize=3) * .62 + cv2.Sobel(hk, cv2.CV_32F, 0, 1, ksize=3) * .78) * .13
    im = im * (1 + np.clip(v, -.22, .24))[..., None]; return np.clip(MA.reunus(im, K, H, W, sk), 0, 1)


def kasvoviivat(im, V, sk, E):
    """Läpipiirretyt viivat: luomet, kulmat, nenä ja suu omista pisteistään. V = rivejä (viiva, x, y, leveys)."""
    H, W, _ = im.shape; n = 4; p = np.zeros((H * n, W * n), np.float32)
    for k in np.unique(V[:, 0]):
        q = V[V[:, 0] == k]
        if len(q) < 3: continue
        u = np.linspace(0, 1, len(q)); uu = np.linspace(0, 1, 60); X, Y, L = (np.interp(uu, u, sumea(q[:, c:c + 1].astype(np.float32), .6)[:, 0]) for c in (1, 2, 3)); L = L * np.sin(np.pi * np.clip(uu * .92 + .04, 0, 1)) ** .5
        for a in range(59): cv2.line(p, (int(X[a] * n), int(Y[a] * n)), (int(X[a + 1] * n), int(Y[a + 1] * n)), 1.0, max(1, int(round(L[a] * n))), cv2.LINE_AA)
    p = cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA)[..., None] * .80; return im * (1 - p) + p * hx("#5a3526")


def tee(a):
    otos, D, U, i, edel = a; f = U / f"{i:05d}.jpg"; cv2.imwrite(str(f), (ruutu(otos, D, i, edel)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    otos, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; edel = sys.argv[5] if len(sys.argv) > 5 else None; U.mkdir(parents=True, exist_ok=True); a = time.time()
    R = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]
    if len(R) > 8 and not (D / "rata.npz").exists(): print("radat", tee_radat(D, R), round(time.time() - a), "s")
    with ProcessPoolExecutor(int(os.environ.get("N", 6))) as ex: list(ex.map(tee, [(otos, D, U, i, edel) for i in R if not (U / f"{i:05d}.jpg").exists()]))
    print(len(R), "ruutua", round(time.time() - a, 1), "s")
