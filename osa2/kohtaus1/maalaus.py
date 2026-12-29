"""Kohtauksen 1 ruudut tauluiksi. Kivi paljastuu vedessä, tuuli kulkee laulussa, valo elää basson mukana.
maalaus.py <otos> <ruudut> <ulos> <i,i | alku:loppu:väli | kaikki>"""
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))
from cuet import cue, puolinuotti                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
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
import jarvenpohja as JP
import maalari as MA
import otokset as OT
import otokset1 as O
import taulu as T
import valo as VA
from maalari import S_, hx, kohina

AURINKO = (math.radians(-40), math.radians(16))                                          # sama kuin rantavesi.AURINKO (Blender-moduulia ei voi ladata tässä)

VETO = [None]                                                                           # vedessä olevien vetojen mitta valmiissa kuvassa: renkaat ja pisarat ovat yhtä vahvat, oli taulu kuinka iso tahansa
LAULU = O.LAULU; AALLOT = O.AALLOT; VASTAUKSET = [q[0] for q in O.VASTAUKSET]


def rengas(kam, t, tb, x, y, W, H, koko, voima, s0, ela=2.6):
    """Leviävä rengas pieninä, tiheinä vetoina, joiden voima vaihtelee pehmeästi kehää pitkin: vaalea harja ja tumma laakso, ei katkoviivaa."""
    a = t - tb; R = []; sk = VETO[0] or W / 1440
    if a < 0 or a > ela: return R
    al = voima * (1 - S_(a, .13 * ela, ela))
    if koko > 1.2: al = al * (1 - S_((.12 + 1.05 * a ** .70) * koko, 1.1, 2.2))                 # humpsahduksen iso rengas sulaa aallokkoon parin metrin päässä
    for q, (vari, le) in enumerate((("#f1f2ec", 1.0), ("#56636a", .88))):
        r = (.12 + 1.05 * a ** .70) * le * koko; n = int(16 + 62 * r); f = np.linspace(0, 2 * np.pi, n, endpoint=False) + .4 * s0; u = (np.sin(np.arange(n) * 12.9898 + 7 * s0 + q) * 43758.5453) % 1.0; rr = r * (1 + .025 * np.sin(5 * f + s0) + .018 * (u - .5)); P = lambda f: T.kuvaan(kam, np.stack([x + rr * np.cos(f), y + rr * np.sin(f), 0 * f], 1), W, H); (p, z), (p2, _) = P(f), P(f + .05); d = p2 - p
        L = np.linalg.norm(d, axis=1) * (np.pi / n) / .05 * (.7 + .6 * u); w = (2.0 if q == 0 else 2.2) * sk * np.clip(8 / z, .45, 1.7) * (.7 + .6 * u); vo = np.clip(.45 + .40 * np.sin(2 * f + 1.7 * s0) + .30 * np.sin(5 * f + s0), .05, 1); R.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, w, 0 * L, np.tile(hx(vari), (n, 1)), (.72 if q == 0 else .66) * al * vo, np.full(n, .45), (97 * s0 + np.arange(n)) % 997]))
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
    """Renkaat vedessä [(hetki, x, y, koko, voima, elinaika)] ja roiskeet [(hetki, x, y, koko)]. Vesi reagoi AINA, kun jalka liikkuu siinä (Niko 27.12.2026): sääri työntää pientä aaltoa joka piirroksessa, jalan osuma pintaan rengastaa ja roiskahtaa, nousu tiputtaa."""
    k = np.load(D / "kohdat.npz"); q = OT.OTOKSET[o]; R, S = [], []; A = k["jalka"]; tt = q["t"][0] + np.arange(len(A)) / 24
    if "heitto" in q: R = [(t, x, y, 1.0 * .84 ** j, 1.0 - .06 * j, 2.6) for j, (t, x, y) in enumerate(OT.pomput(o, k["irti"]))]; S = [(t, x, y, .52 * .80 ** j) for j, (t, x, y) in enumerate(OT.pomput(o, k["irti"]))]
    for _, P in getattr(OT, "LINNUT", {}).get(o, ()):                                    # pääsky hipaisee pintaa
        R += [(t, x, y, .34, .8, 2.0) for t, x, y, z in P if z < .09]; S += [(t, x, y, .10) for t, x, y, z in P if z < .09]
    if not q.get("poika", True): return k["irti"], R, S
    for t, ko in q.get("roiskeet", ()): i = int(np.clip(round((t - q["t"][0]) * 24) + 1, 0, len(A) - 1)); x, y = A[i].mean(0)[:2]; S.append((t, x, y, ko)); R += [(t, x, y, 1.9 * ko, 1.0, 2.6), (t + .22, x, y, 1.4 * ko, .7, 2.6)]
    for j in (0, 1):
        x, y, z = A[:, j].T; v = np.convolve(np.r_[0, np.hypot(np.diff(x), np.diff(y))] * 24, np.ones(3) / 3, "same"); vedessa = z < .03; ed = -9.0
        for i in range(1, len(z)):
            if vedessa[i] and v[i] > .10 and tt[i] - ed >= .11: R.append((tt[i], x[i], y[i], .13 + .11 * min(v[i], 1.6), .22 + .34 * min(v[i], 1.4), 1.15)); ed = tt[i]                          # sääri työntää vettä
            pohja = z[max(0, i - 14):i + 15].min()
            if pohja < -.02 and z[i] - pohja < .028 <= z[i - 1] - pohja: R.append((tt[i], x[i], y[i], .40, .70, 1.9)); S.append((tt[i], x[i], y[i], .11 + .06 * min(v[max(0, i - 3):i + 1].max(), 1.5)))      # jalka painuu
            if pohja < -.02 and vedessa[i - 1] and not vedessa[i]: S.append((tt[i], x[i], y[i], .07)); R.append((tt[i], x[i], y[i], .26, .5, 1.4))                                       # jalka nousee ja tiputtaa
        for t in np.arange(q["t"][0] + .37 * j, q["t"][1], 1.35):                          # seistessäkin nilkan ympärillä elää
            i = int(np.clip(round((t - q["t"][0]) * 24), 0, len(z) - 1))
            if vedessa[i] and v[i] < .10: R.append((t, x[i], y[i], .16, .26, 1.5))
    return k["irti"], R, S


def linnut(im, hg, o, t, kam, W, H, lista=None, este=None):
    """Haarapääskyt muutamana siveltimen vetona: runko, taakse kaartuvat siivet ja haarapyrstö. Siivet lyövät noustessa ja ovat levällään liidossa; asento vaihtuu joka piirroksessa."""
    sk = W / 1440; tumma, vaalea = hx("#2a3342"), hx("#e9dfcf"); U = []
    for si, P in getattr(OT, "LINNUT", {}).get(o, ()) if lista is None else lista:         # lista ja este(x, y, etäisyys): kohtauksen 2 metsä käyttää samoja lintuja, ja ne jäävät runkojen taakse
        T_ = np.array([q[0] for q in P], float)
        if not T_[0] + .07 <= t <= T_[-1] - .07: continue
        f = lambda a: np.array([float(OT._pchip(T_, [q[j] for q in P], np.array([np.clip(a, T_[0], T_[-1])]))[0]) for j in (1, 2, 3)]); c, e = f(t), f(t + .06) - f(t - .06); vz = e[2] / .12; e = e / (np.linalg.norm(e) + 1e-6); sivu = np.cross(e, [0, 0, 1.0]); sivu /= np.linalg.norm(sivu) + 1e-6; kaarre = f(t + .15) - 2 * c + f(t - .15); kal = np.clip(kaarre @ sivu * 9, -.9, .9); ylos = np.cross(sivu, e); sivu, ylos = sivu * math.cos(kal) + ylos * math.sin(kal), ylos * math.cos(kal) - sivu * math.sin(kal)
        k = int(t * 12 + si); be = [.75, .15, -.45, .10][k % 4] if vz > .25 or k % 14 < 5 else .12; Q = []
        vali = lambda a, b, w, va, al=.96: Q.append((a, b, w, va, al))
        vali(c - e * .055, c + e * .060, .040, tumma); vali(c - e * .040 - ylos * .012, c + e * .040 - ylos * .012, .024, vaalea, .85)
        for g in (-1, 1):
            s_ = np.linspace(0, 1, 6); X = [c + e * (.015 + .030 * a - .115 * a * a) + g * sivu * .165 * a * math.cos(be * (.4 + .6 * a)) + ylos * .165 * a * math.sin(be * (.4 + .6 * a)) for a in s_]
            for a, b, u in zip(X[:-1], X[1:], s_): vali(a, b, .034 * (1 - .72 * u), tumma)
            vali(c - e * .055, c - e * .135 + g * sivu * .022, .008, tumma, .9)
        for a, b, w, va, al in Q:
            (p0, p1), z = T.kuvaan(kam, np.array([a, b]), W, H)
            if not np.isfinite([*p0, *p1]).all() or (este is not None and este(*((p0 + p1) / 2), z[0])): continue
            d = p1 - p0; mit = W * kam[2] / 36 / z[0]; U.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), np.hypot(*d) * .58 + .3 * sk, 0, max(w * mit, 1.1 * sk), 0, *va, al])
    if U: tipat(im, hg, np.array(U, np.float32))


def roiske(kam, t, t0, x, y, koko, W, H, s0, este):
    """Vesi: kaulus nousee sormina, siitä irtoaa pisaroita ja pintaan jää vaahtoa. Kaikki putoaa painovoiman mukaan. Lyhyitä, erikokoisia siveltimen töpäyksiä. este(px, py, etäisyys) -> pisara jää pojan taakse."""
    a = t - t0; sk = VETO[0] or W / 1440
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


def _raaka(D, i, _m={}):
    """Renderöity kuva ennen maalausta (0-1)."""
    if _m.get("k") != (str(D), i): _m.update(k=(str(D), i), c=cv2.imread(str(D / f"{i:05d}.jpg"))[..., ::-1].astype(np.float32) / 255)
    return _m["c"]


def ruutu(o, D, i, raja):
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; irti, TA, RO = tapahtumat(o, D); kam = q["kamera"]; joutsenet = [OT.rata(o, k)(t) for k in range(3)] if q.get("joutsenet") else []; ed_ = [OT.rata(o, k)(t - .5) for k in range(3)] if joutsenet else []; vauhti = [math.hypot(a[0] - b[0], a[1] - b[1]) * 2 for a, b in zip(joutsenet, ed_)]
    jalat = np.load(D / "kohdat.npz")["jalka"]; oma = np.linalg.norm(np.array([*jalat[min(i, len(jalat) - 1)].mean(0)[:2], .6]) - np.array(kam[0])); Hk, Wk = np.load(D / f"{i:05d}.npz")["esi"].shape
    H_ = q.get("ajo"); VETO[0] = 1.15 / 1.5 * Wk / 960 * (float(np.interp(t, [x[0] for x in H_], [x[3] for x in H_])) if H_ else 1.0)
    def lisa(im, hg, B, E, R):
        H, W = E.shape; sk = W / 1440; S = sum((rengas(kam, t, tb, x, y, W, H, ko, vo, 3 + j, el) for j, (tb, x, y, ko, vo, el) in enumerate(TA) if 0 <= t - tb <= el), []); K = []
        for j in range(len(joutsenet)):                                                   # vana: linnun oikeaa kulkureittiä pitkin aukeavat pienet laineet
            ta = np.linspace(.16, 1.15, 16); ha = np.modf(np.sin((np.arange(16) + 31 * j) * 12.9898) * 43758.5453)[0] % 1 > .40; Q_ = np.array([OT.rata(o, j)(t - a) for a in ta]); v_ = np.gradient(Q_[:, :2], axis=0) / -(ta[1] - ta[0]); vv = np.hypot(*v_.T); no = np.stack([-v_[:, 1], v_[:, 0]], 1) / (vv[:, None] + 1e-6)
            for g in (-1, 1):
                X = np.column_stack([Q_[:, :2] + g * no * (.13 + .30 * ta * np.minimum(vv, 1))[:, None], 0 * ta]); p, z = T.kuvaan(kam, X, W, H); d = np.gradient(p, axis=0); L = np.linalg.norm(d, axis=1) * .42; S.append(np.column_stack([p, np.arctan2(d[:, 1], d[:, 0]), L, L, 1.9 * sk * np.clip(8 / z, .45, 1.6), 0 * L, np.tile(hx("#f2f2ec" if g > 0 else "#5d6a70"), (16, 1)), ha * .42 * np.clip((vv - .12) / .5, 0, 1) * (1 - ta / 1.2), np.full(16, .4), np.arange(16) + 31 * j]))
        if S:
            S = np.concatenate(S).astype(np.float32); S = S[np.isfinite(S).all(1)]; S = S[(S[:, 0] > 1) & (S[:, 1] > 1) & (S[:, 0] < W - 2) & (S[:, 1] < H - 2)]; b, a = S[:, 1].astype(int), S[:, 0].astype(int); S = S[(E[b, a] == 4) & (True if R is None else R[b, a] < t)]; ed = im.copy(); tipat(im, hg, S); im = np.where((E == 4)[..., None], im, ed)
        if "heitto" in q:
            PO = OT.pomput(o, irti); ku = lambda x: T.kuvaan(kam, x, W, H)[0]
            for j_, ((ta, xa, ya), (tb, xb, yb)) in enumerate(zip(PO[:-1], PO[1:])):                        # kivi on ollut nyrkissä: se nähdään vasta vedessä
                if ta <= t < tb: u = (t - ta) / (tb - ta); f = lambda u: (xa + (xb - xa) * u, ya + (yb - ya) * u, 4 * u * (1 - u) * .34 * .66 ** j_); p0, p1 = ku([f(max(0, u - .3)), f(u)]); d = p1 - p0; L = max(3.2 * sk, np.hypot(*d) * .22); K.append([*((p0 + p1) / 2), math.atan2(d[1], d[0]), L, L, 3.0 * sk, 0, *hx("#4a4540"), .85, .5, 5])
            if K: ed = im.copy(); MA.maalaa(im, hg, np.array(K, np.float32), B); im = np.where(np.isin(E, (0, 3, 4))[..., None], im, ed)
        este = lambda a, b, d: np.isin(E[b, a], T.HAHMO) & (d > oma + .05); K = sum((roiske(kam, t, tb, x, y, ko, W, H, 3 + j, este) for j, (tb, x, y, ko) in enumerate(RO)), [])
        if K:
            K = np.concatenate(K).astype(np.float32)
            if len(K): tipat(im, hg, K)
        ki = E == 17                                                                      # messinkihela kiiltää joka kuvassa: vaalea töpäys sen kirkkaimmassa kohdassa. Siitä puukon tunnistaa, ja kiilto puuttuu, kun tuppi on tyhjä
        if ki.sum() > 1: C_ = cv2.GaussianBlur(_raaka(D, i) @ np.array([.3, .59, .11], np.float32), (0, 0), .8) * ki; b, a = np.unravel_index(int(C_.argmax()), C_.shape); r = max(1.15 * sk, .20 * math.sqrt(ki.sum())); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); m = (.92 * np.exp(-(((xx - a) / (1.5 * r)) ** 2 + ((yy - b) / r) ** 2) ** 1.5))[..., None] * cv2.GaussianBlur(ki.astype(np.float32), (0, 0), .9)[..., None].clip(0, .5) * 2; im = im * (1 - m) + m * np.array([1.0, .94, .66], np.float32)
        linnut(im, hg, o, t, kam, W, H); return im
    def savy(x, y, e, r):
        H = Hk; u = puolinuotti(t); v = np.where(r > .5, u % 2, (u + 1) % 2); r2 = (r * 7919) % 1.0; k = (r2 < .22) * .10 * np.exp(-1.5 * v) * S_(v, 0, .12)       # basson keinu
        for tb in AALLOT:                                                                 # laulussa tuuli kulkee veden yli kaukaa lähelle kerran tahdissa
            a = t - tb
            if -.4 < a < 2.2: k = k + (r2 > .35) * .08 * np.exp(-((y / H - (.26 + .34 * a)) / .11) ** 2) * S_(a, -.4, .2)
        return ((e == 4) * k)[:, None] * np.array([1.0, .95, .80])
    def savytys(P, E):                                                                    # värit aukeavat laulussa täyteen kesään ja sammuvat 35,5-38 yläsävelten mukana; 51,3 outo sointu tuo kohtauksen ainoan pilven varjon
        H, W = E.shape; g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; la = S_(t, LAULU[0] - 1.1, LAULU[0] + .5) * (1 - S_(t, cue("0.34b", .9), cue("0.38a"))); k = 1 + .10 * la - .08 * S_(t, cue("0.47a"), cue("pilvi_auringon_eteen", .2)); va = np.array([1.0, 1.0, 1.0]) * (1 + .03 * la) + np.array([.014, .006, -.012]) * la + np.array([-.014, -.003, .010]) * S_(t, cue("vesi_liian_syvaa", .5), cue("rantaan_kahlaus", 1))
        k = np.where((E == 8)[..., None], k * (1 - .16 * la), k).astype(np.float32); im = (g + (P - g) * k) * np.where(np.isin(E, (8, 9))[..., None], 1 + (va - 1) * .35, va)      # iho ja paita eivät kellastu
        if q.get("housut"): g = (im @ np.array([.3, .59, .11], np.float32))[..., None]; im = np.where((E == 10)[..., None], (g + (im - g) * .45) * q["housut"] * np.array([1.05, 1.0, .97]) + np.array([.032, .028, .025]), im)      # läheltä tumman kankaan sävyt saavat erottua
        im = np.where((E == 8)[..., None], np.where(im > .74, .74 + .235 * np.tanh((im - .74) / .235), im), im)      # kirkas iho ei pala puhki
        if OT.OTOKSET[o].get("rantaan"): im = np.clip((im - .56) * 1.16 + .535, 0, 1); g = (im @ np.array([.3, .59, .11], np.float32))[..., None]; im = (g + (im - g) * .84) * np.array([.985, 1.0, 1.03])                  # järveltä rantaan katsottaessa aurinko on selän takana: hiukan lisää kontrastia
        if t > cue("rantaan_kahlaus", 2):                                                                      # varjo nousee rannalta hänen ylitseen ja pysähtyy: joutsenet jäävät aurinkoon
            y, x = np.mgrid[0:H, 0:W].astype(np.float32); reuna = 1.02 - .397 * S_(t, cue("rantaan_kahlaus", 2.1), cue("pilvi_auringon_eteen", 1.3)) + .004 * np.sin(11 * x / W) + .003 * np.sin(29 * x / W + 1); m = S_(y / H - reuna, -.012, .016) * (E != 0) * (E != 2); im = im * (1 - m[..., None] * np.array([.30, .27, .21]))
        return im
    az = math.radians(q["aurinko_az"]) if "aurinko_az" in q else AURINKO[0]
    def valo(P, C, E, nor): return VA.valaise(P, C, E, nor, kam, VA.aurinko((-math.sin(az), math.cos(az)), AURINKO[1]), "ranta", t=t)
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, savy, raja[0], None, t, savytys, valo if os.environ.get("VALO") != "0" else None, [((5,), "kivi", None), ((6,), "runko", None), ((4,), "vesi", None), ((0,), "taivas", None)], vedot=q.get("vedot"))


def pohjaruutu(o, D, i, raja):
    """Kuva veden alta (jarvenpohja.py). Valo lankeaa pinnasta leveinä, tuskin näkyvinä säteinä, ja kun puukon kärki osuu pohjaan, siitä nousee pieni hiekkapilvi, joka vajoaa takaisin."""
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; kam = q["kamera"]
    def savytys(P, E):
        H, W = E.shape; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x, y = x / W, y / W; u = x * math.cos(.62) + y * math.sin(.62); v = -x * math.sin(.62) + y * math.cos(.62); s = sum(a * np.sin(f * u + p + w * t) for a, f, p, w in ((.5, 17, 1.0, .35), (.35, 29, 2.2, -.28), (.25, 47, .3, .5))); s = np.clip(s, 0, 1) * S_(v, .55, -.35) * S_(x, .25, .95); k = np.where(E == 0, .16, np.where(E == 5, .05, 0)) * s; P = P + k[..., None] * np.array([1.0, .97, .62], np.float32) * (.35 + P)
        g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; r = np.hypot(x - .5, (y - H / W / 2) * 1.2); P = g + (P - g) * np.where(np.isin(E, (16, 17)), 1.20, 1.06)[..., None]; P = np.clip((P - .42) * 1.20 + .40, 0, 1); sy = S_(x + .35 * (H / W - y), .55, 1.15) * np.isin(E, (0, 5, 7)); return P * (1 - .24 * S_(r, .30, .68))[..., None] * (1 - sy[..., None] * np.array([.24, .13, .20], np.float32))      # syvän puoli tummuu vihreäksi
    def lisa(im, hg, B, E, R):
        H, W = E.shape; a = t - q["osuu"]
        if not 0 < a < 2.6: return im
        r = np.random.default_rng(17); n = 150; f = r.uniform(0, 2 * np.pi, n); v = r.random(n); no = JP.normaali(*JP.KOHTA); ti = np.array([JP.N_[0], JP.N_[1], 0]) * .115; e = 1 - math.exp(-2.4 * a); d = (.015 + .13 * v ** .6 * e); X = JP.K + ti + np.stack([d * np.cos(f), d * np.sin(f) * .8, .004 + .085 * e * (1 - v) * np.exp(-.35 * a)], 1) + np.array([0, 0, 1.0]) * (d * np.cos(f) * JP.N_[0] + d * np.sin(f) * .8 * JP.N_[1])[:, None] * -JP.RINNE; p, z = T.kuvaan(kam, X, W, H); m = W * kam[2] / 36 / z; w = np.clip((.010 + .030 * v * e) * m, 2, 60); al = .20 * S_(a, 0, .18) * (1 - S_(a, .9, 2.6)) * (1 - .55 * v); L = w * r.uniform(1.0, 1.7, n)
        S = np.column_stack([p, r.normal(-.4, .5, n), L, L, w, 0 * L, np.where((r.random(n) < .5)[:, None], hx("#d8c8a0"), hx("#bba87e")), al]).astype(np.float32); ed = im.copy(); tipat(im, hg, S[np.isfinite(S).all(1)]); return np.where(np.isin(E, (16, 17))[..., None], .45 * im + .55 * ed, im)
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, None, raja[0], None, t, savytys, None, [((5,), "hiekka", None), ((7,), "vesikasvi", None), ((0,), "syvyys", None)], vedot={16: (12, 3.0, 2.8, .010, .5), 17: (8, 2.6, 2.8, .010, .5)})


def tee(a):
    o, D, U, i, raja = a; im = (pohjaruutu if OT.OTOKSET[o].get("vedenalla") else ruutu)(o, D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    o, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; U.mkdir(parents=True, exist_ok=True); a = time.time(); R = [] if q == "kaikki" else list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = sorted(int(f.stem) for f in D.glob("0*.npz")) if q == "kaikki" else R; R = [i for i in R if (D / f"{i:05d}.npz").exists() and not (U / f"{i:05d}.jpg").exists()]
    f = sorted(D.glob("0*.jpg"))[0]; C = cv2.imread(str(f))[..., ::-1].astype(np.float32) / 255; E = np.load(f.with_suffix(".npz"))["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; y = MA.sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); raja = (float(np.percentile(y, 97)), E.shape[0] / 640)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(o, D, U, i, raja) for i in R]))
    print(o, len(R), "ruutua", round(time.time() - a, 1), "s")
