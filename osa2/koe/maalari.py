"""Maalausvaihe: Blender-ruudusta taulu. Halonen = pehmeät vedot ilman ääriviivoja. Gallen-Kallela = kylläinen väri, varjostusviivat ja tumma ääriviiva. Vaihto kulkee kuvan yli musiikin mukana (AIKA).
.venv/Scripts/python.exe osa2/koe/maalari.py ruudut ulos [i,i,... | alku:loppu:väli] [halonen|gallen]"""
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))
from cuet import cue                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numba as nb
import numpy as np

T0 = cue("rantaan_kahlaus", 1.2)
RUNKO_X = .285                                                                         # rungon keskikohta kuvassa
LIIKKUVAT = (2, 6, 7, 8, 9, 10, 11, 12)                                                  # pilvi, honka, neulaset, poika (iho, paita, housut, tukka), joutsenet: vedot kulkevat pinnan mukana
JARJ = [0, 2, 3, 4, 12, 5, 13, 6, 7, 10, 16, 17, 8, 9, 11]                                       # kaukaa lähelle
hx = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
# loitsun viisi hidasta ääntä, korkea huuto ja ryöppy alas (mitattu äänestä)
AIKA = dict(viisi=[cue("0.53b"), cue("laskee_kuusella", .66), cue("laskee_kuusella", 1.13), cue("laskee_kuusella", 1.6), cue("laskee_kuusella", 2.07)], huuto=cue("huuto_1"), ryoppy=cue("huuto_1", 1.2), loppu=cue("laskee_kuusella", n=14))
# id: (Halonen: pituus, leveys, tiheys, sävyvaihtelu, paksuus), (Gallen-Kallela: samat)
VEDOT = {0: ((36, 9, .9, .010, .22), (60, 12, .9, .006, .05)), 2: ((17, 6.5, 1.2, .018, .70), (18, 4.4, 1.5, .014, .08)), 3: ((9, 3.4, 1.6, .035, .45), (11, 2.2, 2.0, .045, .15)), 4: ((38, 4.2, 1.5, .020, .32), (70, 4.6, 1.5, .012, .05)),
         5: ((24, 6.5, 1.3, .045, .75), (26, 2.8, 1.9, .055, .15)), 6: ((20, 4.6, 1.6, .050, .75), (26, 2.4, 2.4, .070, .15)), 7: ((11, 4.4, 1.8, .045, .70), (10, 2.0, 2.4, .055, .12)), 8: ((6, 2.0, 2.6, .015, .30), (8, 1.4, 2.6, .025, .08)),
         9: ((13, 3.4, 2.0, .025, .70), (13, 1.8, 2.4, .035, .10)), 10: ((11, 3.0, 2.0, .030, .55), (12, 1.8, 2.4, .040, .10)), 11: ((8, 1.6, 2.6, .045, .60), (11, 1.4, 2.8, .055, .10)), 12: ((7, 1.7, 2.8, .010, .50), (9, 1.4, 2.8, .014, .08)), 13: ((12, 2.4, 1.8, .060, .60), (13, 1.6, 2.2, .060, .12))}


def harjakset(n=64, m=96, siemen=1899):
    b = np.random.default_rng(siemen).random((n, m))
    for _ in range(2):
        b = .2 * np.roll(b, 1, 1) + .6 * b + .2 * np.roll(b, -1, 1)
    return ((b - b.min(1, keepdims=True)) / np.ptp(b, axis=1)[:, None]).astype(np.float32)


@nb.njit(fastmath=True, cache=True)
def maalaa(im, hg, S, B):
    """Vedot järjestyksessä: x, y, kulma, pituus eteen, pituus taakse, leveys, kaari, r, g, b, peitto, paksuus, siemen (desimaaliosa .01-.99 = kaksi sävyä samassa siveltimessä, .5 = tasainen)."""
    H, W, _ = im.shape
    for q in range(S.shape[0]):
        x, y, an, Lp, Lm, w, cur, r, g, b, al, imp, sd_ = S[q]
        if al <= .01:
            continue
        c, s, sd = math.cos(an), math.sin(an), int(sd_); kk = (sd_ - sd - .5) * 1.6 if sd_ - sd > .01 else 0.; R = max(Lp, Lm) + w + abs(cur) + 2
        for j in range(max(0, int(y - R)), min(H, int(y + R) + 2)):
            for i in range(max(0, int(x - R)), min(W, int(x + R) + 2)):
                dx, dy = i - x, j - y; a_ = dx * c + dy * s; u = a_ / (Lp if a_ > 0 else Lm)
                if u < -1.05 or u > 1.05:
                    continue
                v = -dx * s + dy * c - cur * (u * u - .33)
                if v < -w or v > w:
                    continue
                v = v / (w * (1 - .50 * u * u))
                if v < -1. or v > 1.:
                    continue
                k = (v + 1) * 47.4; k0 = int(k); f = k - k0; h = B[sd % 64, k0] * (1 - f) + B[sd % 64, min(k0 + 1, 95)] * f
                a = 1.
                if u > .74 + .24 * h: a = max(0., 1 - (u - .74 - .24 * h) * 6)
                if u < -.90: a = max(0., 1 - (-.90 - u) * 8)
                av = abs(v)
                if av > .66: a *= max(0., 1 - (av - .66) * 3.0 * (1.2 - .5 * h))
                a *= max(0., 1 - max(0., u) * (.9 - h) * .55) * al
                if a <= .01:
                    continue
                t = .95 + .10 * h
                q0 = kk * v; q1, q2, q3 = t * (1 + 1.15 * q0), t * (1 + q0), t * (1 + .70 * q0)      # kahta maalia samassa siveltimessä: toinen reuna vaalea ja lämmin, toinen tumma ja viileä
                im[j, i, 0] = im[j, i, 0] * (1 - a) + a * r * q1; im[j, i, 1] = im[j, i, 1] * (1 - a) + a * g * q2; im[j, i, 2] = im[j, i, 2] * (1 - a) + a * b * q3
                hg[j, i] = hg[j, i] * (1 - .8 * a) + a * imp * (.35 + h * .8)


@nb.njit(fastmath=True, cache=True)
def ulottuvuus(E, X, Y, A, L, cid):
    """Kuinka pitkälle veto yltää saman esineen sisällä (eteen, taakse)."""
    H, W = E.shape; n = len(X); O = np.empty((n, 2), np.float32)
    for q in range(n):
        for k in range(2):
            c, s = math.cos(A[q]) * (1 - 2 * k), math.sin(A[q]) * (1 - 2 * k); d = 0.
            while d < L[q]:
                d += 1.5; i, j = int(X[q] + c * d + .5), int(Y[q] + s * d + .5)
                if i < 0 or j < 0 or i >= W or j >= H:
                    d = L[q]; break
                if E[j, i] != cid[q]:
                    d -= 1.0; break
            O[q, k] = max(1.2, min(d, L[q]))
    return O


def kangas(H, W, s):
    r = np.random.default_rng(3); y, x = np.mgrid[0:H, 0:W] / s
    k = .5 + .25 * np.sin(x * 1.9 + .7 * np.sin(y * .23)) + .25 * np.sin(y * 1.9 + .7 * np.sin(x * .19)); n = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 1.2 * s)
    return (k * .7 + .3 * (n - n.min()) / np.ptp(n)).astype(np.float32)


def sumea(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def kohina(H, W, koko, siemen):
    r = np.random.default_rng(siemen); n = cv2.resize(r.normal(0, 1, (int(H / koko) + 3, int(W / koko) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); return n


def lue(D, i):
    C = cv2.imread(str(D / f"{i:05d}.jpg"))[..., ::-1].astype(np.float32) / 255; d = np.load(D / f"{i:05d}.npz"); f = lambda n: d[n].astype(np.float32)
    E = d["esi"].copy(); tu = cv2.morphologyEx((E == 11).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); E[(tu > 0) & (E == 8)] = 11      # päänahka hiusten välistä on tukkaa
    return C, E.astype(np.int32), f("nor"), f("vek"), f("syv"), f("suu")


def kamera():
    p, k = np.array([.35, -6.3, 3.27]), np.array([.10, 20.0, 5.22]); f = (k - p) / np.linalg.norm(k - p); o = np.cross(f, [0, 0, 1.0]); o /= np.linalg.norm(o); return o, np.cross(o, f)


def suunnat(E, nor, suu, sk):
    """Vetojen kulma joka pisteessä: esineen oma suunta, muuten muodon ympäri."""
    oi, yl = kamera(); H, W = E.shape
    d = np.stack([suu @ oi, -(suu @ yl)], -1); nn = np.stack([nor @ oi, -(nor @ yl)], -1); ym = np.stack([-nn[..., 1], nn[..., 0]], -1)
    v = np.zeros((H, W, 2), np.float32); v[..., 0] = 1
    for i in (3, 5, 6, 7, 13): v[E == i] = d[E == i]
    for i in (2, 8, 12): v[E == i] = ym[E == i]
    v[E == 4] = (1, 0); v[E == 0] = (.95, -.30)
    for i in (9, 10, 11, 16, 17): v[E == i] = (ym * .5 + np.array([0, 1.0]) * np.sign(ym[..., 1:2] + 1e-6))[E == i]
    v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-6; a = np.arctan2(v[..., 1], v[..., 0]); c, s = sumea(np.cos(2 * a).astype(np.float32), 2.2 * sk), sumea(np.sin(2 * a).astype(np.float32), 2.2 * sk)
    a = .5 * np.arctan2(s, c); return a + .22 * kohina(H, W, 46 * sk, 5) * np.isin(E, (0, 5, 7, 13)) + .035 * kohina(H, W, 60 * sk, 6)


def varit(C, E):
    """Sama kuva kahdella paletilla."""
    L = (C @ np.array([.30, .59, .11], np.float32))[..., None]
    h = L + (C - L) * .80; h = .10 + .93 * h ** .82                                       # Halonen: valoisa, maitoinen
    va = np.clip(1 - L / .52, 0, 1) ** 1.1 * np.where(np.isin(E, (7, 13, 11)), .42, np.where(np.isin(E, (6, 8, 9)), .62, 1.0))[..., None]; h = h * (1 - .42 * va) + .42 * va * np.array([.52, .50, .68]) * (.45 + .9 * L ** .5); h = h * (1 + .07 * S_(L, .55, .95) * (np.array([1.0, .96, .86]) - .93) / .07)
    for i, c, k in ((4, "#a9c4d2", .48), (0, "#c3d6da", .50), (3, "#6f8c93", .34), (7, "#6d8a52", .30), (13, "#9a9a5c", .16), (11, "#e6cf94", .45), (12, "#fbf7ec", .40)):
        m = (E == i)[..., None]; h = np.where(m, h * (1 - k) + k * hx(c) * (.62 + .72 * L ** .7), h)
    g = L + (C - L) * 1.28; g = np.clip(g, 0, 1.2)                                        # Gallen-Kallela: kylläinen, tummempi, lämmin
    q = 7.0; gl = np.clip(L * 1.02, 0, 1); po = (np.floor(gl * q) + S_(gl * q - np.floor(gl * q), .30, .70)) / q; g = g * (po / (L + 1e-3)) ** .75
    g = g * np.array([1.02, .97, .88]) + np.array([.018, .008, 0]); g = np.where(L < .30, g * .86 + .14 * hx("#4a3326"), g)
    for i, c, k in ((4, "#2c62ac", .50), (0, "#5f93bd", .42), (3, "#274a52", .42), (7, "#3d5a34", .22), (5, "#a08a6d", .30), (11, "#e0b552", .50)):
        m = (E == i)[..., None]; g = np.where(m, g * (1 - k) + k * hx(c) * (.55 + .95 * L ** .8), g)
    return np.clip(h, 0, 1).astype(np.float32), np.clip(g, 0, 1).astype(np.float32)


def viivat(E, nor, z, sk, vaihe):
    """Ääriviivat: esineiden rajat vahvimpina, muotojen sisäiset rajat ohuempina. Palauttaa (peitto, paksu reuna, esine jonka viiva se on)."""
    H, W = E.shape; e = np.zeros((H, W), np.float32); sis = np.zeros((H, W), np.float32); oma = np.zeros((H, W), np.int32); jar = np.zeros(20, np.int32)
    for k, i in enumerate(JARJ): jar[i] = k
    lz = np.log(np.clip(z, .1, 2e4)); kan = cv2.dilate((E == 13).astype(np.uint8), np.ones((int(9 * sk) | 1,) * 2, np.uint8))
    for dy, dx in ((0, 1), (1, 0)):
        a, b = E[:H - dy, :W - dx], E[dy:, dx:]; m = a != b; m &= (a != 13) & (b != 13)
        e[:H - dy, :W - dx][m] = 1; o = np.where(jar[a] > jar[b], a, b); oma[:H - dy, :W - dx][m] = o[m]
        nd = 1 - (nor[:H - dy, :W - dx] * nor[dy:, dx:]).sum(-1); zd = np.abs(lz[:H - dy, :W - dx] - lz[dy:, dx:])
        s = (a == b) & (((zd > .010) & np.isin(a, (6, 7, 9, 10, 12)) | (zd > .035) & (a == 5) & (kan[:H - dy, :W - dx] == 0)) | ((zd > .045) & (a == 2)) | ((nd > .30) & (a == 6)) | ((nd > .24) & np.isin(a, (9, 10, 12))) | ((nd > .5) & (a == 5) & (kan[:H - dy, :W - dx] == 0)))
        sis[:H - dy, :W - dx][s] = 1; oma[:H - dy, :W - dx][s & (oma[:H - dy, :W - dx] == 0)] = a[s & (oma[:H - dy, :W - dx] == 0)]
    wx, wy = (kohina(H, W, 26 * sk, 100 + vaihe + k) * .75 * sk for k in (0, 50)); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))      # käden pieni epävarmuus, vaihtuu kolmesti sekunnissa
    vir = lambda q: cv2.remap(q, X + wx, Y + wy, cv2.INTER_LINEAR)
    pa = .5 + .5 * np.tanh(kohina(H, W, 70 * sk, 9))
    ohut = lambda q, w: S_(sumea(vir(q), .85 * w) * 2.6 * w, .30, .85)
    v = ohut(e, 1.5 * sk) * (1 - pa) + ohut(e, 2.7 * sk) * pa
    k = np.ones((int(7 * sk) | 1,) * 2, np.uint8); om = cv2.dilate(oma.astype(np.uint8), k); hah = sumea(np.isin(om, (8, 9, 10, 11, 12, 16, 17)).astype(np.float32), 1.5 * sk)      # hahmoilla ohut viiva
    v = v * (1 - hah) + ohut(e, 1.05 * sk) * hah; v2 = ohut(sis, .95 * sk) * (.55 + .35 * pa) * (1 - .45 * hah)
    v = v * (1 - .95 * sumea(kan.astype(np.float32), 3 * sk) * np.isin(om, (4, 5, 13, 0, 3)))
    return np.maximum(v, v2).astype(np.float32), om


def paljastus(E, om, H, W):
    """Hetki, jolloin viiva kulkee pisteen yli, ja hetki, jolloin pinta sen perässä vaihtuu."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H; a = AIKA["viisi"]; hu, ry, lo = AIKA["huuto"], AIKA["ryoppy"], AIKA["loppu"]
    R = np.full((H, W), 99., np.float32); tyvi, ylin = .88, .50
    runko = np.isin(om, (6,)); vas = x < RUNKO_X
    ala = (y > ylin); u = np.clip((tyvi - y) / (tyvi - ylin), 0, 1)
    R = np.where(runko & ala & vas, a[0] + .40 * u, R); R = np.where(runko & ala & ~vas, a[1] + .40 * u, R)
    R = np.where(np.isin(om, (8, 9, 10, 11)), a[2] + .38 * np.clip((y - .60) / .28, 0, 1), R)
    kal = np.isin(om, (5, 13)); R = np.where(kal & (x < .45), a[3] + .42 * np.abs(x - .30) / .30, R); R = np.where(kal & (x >= .45), a[4] + .5 * (x - .45) / .55, R)
    lat = np.isin(om, (6, 7)) & ~(runko & ala); R = np.where(lat, hu + .95 * np.clip((ylin - y) / ylin, 0, 1) ** .8 + .10 * np.abs(x - .33), R)
    muu = np.isin(om, (0, 2, 3, 4, 12)); R = np.where(muu, ry + (lo - ry) * (.62 * np.clip(y / .85, 0, 1) + .38 * np.abs(x - .33)), R)
    return R


def ruutu(D, i, tila=None, _m={}):
    C, E, nor, vek, z, suu = lue(D, i); H, W = E.shape; sk = W / 1440; t = T0 + i / 24
    if "B" not in _m: _m["B"] = harjakset(); _m["K"] = kangas(H, W, sk)
    A = suunnat(E, nor, suu, sk); hC, gC = varit(C, E); vaihe = i // 8
    V, om = viivat(E, nor, z, sk, vaihe)
    Rv, Rp = paljastus(E, om, H, W), paljastus(E, np.where(E == 11, 11, E), H, W)
    if tila == "halonen": Rv, Rp = Rv + 1e4, Rp + 1e4
    if tila == "gallen": Rv, Rp = Rv - 1e4, Rp - 1e4
    gp = S_(t - Rp, .10, .75)                                                             # 0 Halonen, 1 Gallen-Kallela
    di = cv2.distanceTransform((np.abs(cv2.Laplacian(E.astype(np.float32), cv2.CV_32F)) < .5).astype(np.uint8), cv2.DIST_L2, 3)
    P = pisteet(D, i, H, W, sk)
    im = np.where(gp[..., None] > .5, gC, hC); im = sumea(im, 2.2 * sk); K = _m["K"]; lin = hx("#a98f6f"); pe = (.86 + .10 * (1 - K))[..., None]; im = (im * pe + lin * (1 - pe)).astype(np.float32); hg = np.zeros((H, W), np.float32)
    x, y, ker, sd, pid = P; xi, yi = np.clip(x, 0, W - 1).astype(int), np.clip(y, 0, H - 1).astype(int); e = E[yi, xi]; ok = (x > 0) & (y > 0) & (x < W) & (y < H) & ((pid < 0) & ~np.isin(e, LIIKKUVAT) | (pid == e))
    x, y, ker, sd, e, xi, yi = (q[ok] for q in (x, y, ker, sd, e, xi, yi)); g = gp[yi, xi]; r = lambda k: ((np.sin(sd * (12.9898 + k * 7.1) + k) * 43758.5453) % 1.0)
    T = np.zeros((20, 2, 5), np.float32)
    for q, (a, b) in VEDOT.items(): T[q] = a, b
    gk = (g > r(9) * .8 + .1).astype(int); p = T[e, gk]; koko = np.array([1.55, 1.0, .62])[ker]; L = p[:, 0] * sk * koko * (.7 + .6 * r(1)); w = p[:, 1] * sk * koko * (.75 + .5 * r(2))
    ti = np.array([.34, .75, 1.0])[ker] * p[:, 2] / 2.8; ok = r(3) < ti
    x, y, ker, sd, e, xi, yi, g, gk, p, L, w = (q[ok] for q in (x, y, ker, sd, e, xi, yi, g, gk, p, L, w))
    an = A[yi, xi] + (r(4) - .5) * np.where(gk == 1, .10, .30) + np.where((r(5) > .5), 0, np.pi); w = np.minimum(w, di[yi, xi] * .9 + 1.0 * sk)
    U = ulottuvuus(E, x.astype(np.float32), y.astype(np.float32), an.astype(np.float32), L.astype(np.float32), e)
    c = np.zeros((len(x), 3), np.float32); n = 0
    for f in (-.5, 0, .5):
        a = np.clip((x + np.cos(an) * (U[:, 0] if f > 0 else U[:, 1]) * f), 0, W - 1).astype(int); b = np.clip((y + np.sin(an) * (U[:, 0] if f > 0 else U[:, 1]) * f), 0, H - 1).astype(int); s = (E[b, a] == e)[:, None]; c += np.where(gk[:, None] == 1, gC[b, a], hC[b, a]) * s; n = n + s
    c /= np.maximum(n, 1); j = p[:, 3:4]; c = c + j * 2.0 * (r(6)[:, None] - .5) * 1.6 + j * 1.3 * (np.stack([r(7), r(8), 1 - r(7)], 1) - .5)
    ha = (gk == 1) & (r(5) > .62) & np.isin(e, (3, 5, 6, 7, 9, 10, 11, 13)); c = np.where(ha[:, None], c * np.where(r(6) > .5, 1.10, .84)[:, None], c)                      # varjostusviivat
    jar = np.zeros(20); jar[JARJ] = np.arange(len(JARJ)); o = np.argsort(jar[e] * 10 + ker + .9 * r(0), kind="stable")
    S = np.column_stack([x, y, an, U[:, 0], U[:, 1], w, (r(10) - .5) * L * np.where(gk == 1, .05, .16), np.clip(c, 0, 1), np.where(gk == 1, .80, .90), p[:, 4], sd % 9973]).astype(np.float32)[o]
    maalaa(im, hg, S, _m["B"])
    vari = np.zeros((20, 3), np.float32) + hx("#33211b"); vari[2] = hx("#5c78a3"); vari[3] = hx("#16282e"); vari[4] = hx("#1b3557"); vari[12] = hx("#3b4664"); vari[0] = hx("#16282e"); vari[13] = hx("#4a2a26")
    pv = V * S_(t - Rv, 0, .10) * np.array([1.0, 0, .75, .8, .7, .92, 1, .9, .55, 1, 1, .85, .9, .5] + [1] * 6)[om]; pv = pv[..., None]; im = im * (1 - pv) + pv * vari[om]
    hk = hg * (1 - .65 * gp) + .20 * K * (1 - .4 * np.clip(hg, 0, 1)) + .06 * pv[..., 0]; hk = sumea(hk.astype(np.float32), .8 * sk); v = (cv2.Sobel(hk, cv2.CV_32F, 1, 0, ksize=3) * .62 + cv2.Sobel(hk, cv2.CV_32F, 0, 1, ksize=3) * .78) * .13
    im = im * (1 + np.clip(v, -.22, .24))[..., None]
    return np.clip(reunus(im, K, H, W, sk), 0, 1)


def reunus(im, K, H, W, sk, _r={}):
    """Taulun reuna: maali loppuu kesken, ja pellava jää näkyviin."""
    if "m" not in _r:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)); _r["m"] = S_(d + 2.2 * sk * kohina(H, W, 90 * sk, 1) + 1.6 * sk * kohina(H, W, 14 * sk, 2), 15 * sk, 18 * sk)[..., None]
    p = hx("#b59c7a") * (.80 + .34 * K)[..., None]; return im * _r["m"] + p * (1 - _r["m"])


def pisteet(D, i, H, W, sk, _p={}):
    """Vetojen paikat: liikkumattomille pinnoille samat joka ruudussa, liikkuville pinnan mukana kulkevat (rata.npz, tee_radat)."""
    if "s" not in _p:
        r = np.random.default_rng(12); n = int(H * W / 20); _p["s"] = (r.uniform(0, W, n), r.uniform(0, H, n), r.choice(3, n, p=[.16, .36, .48]), r.integers(0, 10 ** 6, n).astype(float), np.full(n, -1))
        f = D / "rata.npz"; _p["r"] = dict(np.load(f)) if f.exists() else None
    s = _p["s"]
    if _p["r"] is None:
        E = lue(D, i)[1]; r = np.random.default_rng(13); n = int(H * W / 14); x, y = r.uniform(0, W, n), r.uniform(0, H, n); e = E[y.astype(int), x.astype(int)]; ok = np.isin(e, LIIKKUVAT); m = (x[ok], y[ok], r.choice(3, n, p=[.14, .34, .52])[ok], r.integers(0, 10 ** 6, n)[ok].astype(float), e[ok])
    else:
        q = _p["r"]; k = int(np.searchsorted(q["i"], i)); m = (q["X"][k], q["Y"][k], q["ker"], q["sd"], np.where(q["elossa"][k], q["e"], -9))
    return [np.concatenate([a, b]) for a, b in zip(s, m)]


def tee_radat(D, ruudut):
    """Liikkuvien pintojen vedot kuljetetaan ruudusta toiseen Blenderin liikevektoreilla; paljastuneeseen kohtaan syntyy uusia."""
    r = np.random.default_rng(13); X = Y = None; XX, YY, EE = [], [], []; ker = sd = e = None; edel = None
    for i in ruudut:
        C, E, nor, vek, z, suu = lue(D, i); H, W = E.shape
        if X is None:
            n = int(H * W / 14); X, Y = r.uniform(0, W, n), r.uniform(0, H, n); e = E[Y.astype(int), X.astype(int)]; ok = np.isin(e, LIIKKUVAT); X, Y, e = X[ok], Y[ok], e[ok]; n = len(X); ker = r.choice(3, n, p=[.14, .34, .52]); sd = r.integers(0, 10 ** 6, n).astype(float)
        else:
            k = i - edel[0]; ve = edel[1]; a, b = np.clip(X, 0, W - 1).astype(int), np.clip(Y, 0, H - 1).astype(int); oik = edel[2][b, a] == e; X = X - np.where(oik, ve[b, a, 2] * k, 0)                     # pystyliike puuttuu tallenteesta (alfakanava); tässä otoksessa se on alle pikselin
            n = int(H * W / 14); x, y = r.uniform(0, W, n), r.uniform(0, H, n); q = E[y.astype(int), x.astype(int)]; ok = np.isin(q, LIIKKUVAT) & (edel[2][y.astype(int), x.astype(int)] != q); x, y, q = x[ok], y[ok], q[ok]; m = len(x)
            for T in (XX, YY): [T.__setitem__(j, np.r_[T[j], np.full(m, -99.)]) for j in range(len(T))]
            X, Y, e, ker, sd = np.r_[X, x], np.r_[Y, y], np.r_[e, q], np.r_[ker, r.choice(3, m, p=[.14, .34, .52])], np.r_[sd, r.integers(0, 10 ** 6, m).astype(float)]
        XX.append(X.copy()); YY.append(Y.copy()); edel = (i, vek, E)
    X, Y = np.array(XX, np.float32), np.array(YY, np.float32); np.savez(D / "rata.npz", i=np.array(ruudut), X=X, Y=Y, elossa=X > -50, e=e, ker=ker, sd=sd); return X.shape


def tee(a):
    D, U, i, tila = a; cv2.imwrite(str(U / f"{i:05d}.jpg"), (ruutu(D, i, tila)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    import time
    D, U = Path(sys.argv[1]), Path(sys.argv[2]); U.mkdir(parents=True, exist_ok=True); q = sys.argv[3] if len(sys.argv) > 3 else "0"; tila = sys.argv[4] if len(sys.argv) > 4 else None
    R = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; a = time.time()
    if len(R) > 8 and not (D / "rata.npz").exists(): print("radat", tee_radat(D, R), round(time.time() - a), "s")
    if len(R) < 3: [tee((D, U, i, tila)) for i in R]
    else:
        with ProcessPoolExecutor(int(os.environ.get("N", 6))) as ex: list(ex.map(tee, [(D, U, i, tila) for i in R if not (U / f"{i:05d}.jpg").exists()]))
    print(len(R), "ruutua", round(time.time() - a, 1), "s")
