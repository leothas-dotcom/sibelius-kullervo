"""Raakaversio ilman Blenderiä ja näytönohjainta (28.12.2026): mitä tahansa otosta oikeassa maastossa, oikealla keholla, heinällä, puilla ja auringon varjoilla, musiikin päälle. Tarkoitus on nähdä liike, kuvakoot, paikat ja ajoitus ennen kuin mitään maalataan.
  python osa2/raaka.py arkki ulos.jpg D1,D2 [kuvia/otos] [t0 t1]     liike arkkina
  python osa2/raaka.py video ulos.mp4 D1,D2,D3 [leveys]              liikkuva kuva ja ääni; laskee kuudella prosessilla
Otos on sama sanakirja kuin renderöinnissä (otokset.py). Lisäkentät: poika=False, hirvi=((x, y), suunta, pään kääntö), koivu=(x, y, [(hetki, taipuma)]), ura=True (heinä kaatuu hänen reitilleen), tuppi="tyhja"."""
import importlib.util
import math
import os
import subprocess
import sys
import types
from pathlib import Path

import cv2
import numpy as np
from numba import njit
from scipy.spatial import ConvexHull

J = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(J / "osa2/kohtaus2"), str(J / "osa2/kohtaus1"), str(J / "elokuva")]
import tikku as T
sys.path.insert(0, str(Path(__file__).resolve().parent / "musiikki"))
import levy

OT, LI, LE, C = T.OT, T.LI, T.LE, T.C
HEINA = dict(niitty=(.42, .78), rinne=(.55, .95), maki=(.10, .28), metsa=(.06, .16))      # heinän pituus (m)


@njit(cache=True, fastmath=True)
def _kolmiot(P, col, Z, I, lahi):
    """Kolmiot syvyyspuskuriin. P = (n, 3, 3): kuvapiste x, y ja 1/etäisyys (tai yhdensuuntaisessa kuvassa syvyys), I = väri."""
    H, W = Z.shape
    for n in range(len(P)):
        x0, y0, z0 = P[n, 0]; x1, y1, z1 = P[n, 1]; x2, y2, z2 = P[n, 2]
        a = max(0, int(min(x0, x1, x2))); b = min(W - 1, int(max(x0, x1, x2)) + 1); c = max(0, int(min(y0, y1, y2))); d = min(H - 1, int(max(y0, y1, y2)) + 1)
        D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if a > b or c > d or abs(D) < 1e-9: continue
        for y in range(c, d + 1):
            for x in range(a, b + 1):
                u = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (y + .5 - y0)) / D; v = ((x1 - x0) * (y + .5 - y0) - (x + .5 - x0) * (y1 - y0)) / D
                if u < 0 or v < 0 or u + v > 1: continue
                z = z0 + u * (z1 - z0) + v * (z2 - z0)
                if z > Z[y, x]:
                    Z[y, x] = z
                    if lahi: I[y, x, 0] = col[n, 0]; I[y, x, 1] = col[n, 1]; I[y, x, 2] = col[n, 2]


@njit(cache=True)
def _leikkaa(Q, col, raja):
    """Kameran takana olevat kolmion osat pois: Q = kameran koordinaatit (oikea, ylös, eteen)."""
    U = np.empty((len(Q) * 2, 3, 3)); K = np.empty((len(Q) * 2, 3)); m = 0; p = np.empty((4, 3))
    for n in range(len(Q)):
        k = 0
        for i in range(3):
            a, b = Q[n, i], Q[n, (i + 1) % 3]
            if a[2] >= raja: p[k] = a; k += 1
            if (a[2] >= raja) != (b[2] >= raja): s = (raja - a[2]) / (b[2] - a[2]); p[k] = a + s * (b - a); k += 1
        for i in range(1, k - 1): U[m, 0], U[m, 1], U[m, 2] = p[0], p[i], p[i + 1]; K[m] = col[n]; m += 1
    return U[:m], K[:m]


class Kamera:
    def __init__(self, kamera, w, h): (ka, ko, mm) = kamera; self.w, self.h = w, h; self.c = np.array(ka, float); f = np.array(ko, float) - self.c; self.f = f / np.linalg.norm(f); s = np.cross(self.f, [0, 0, 1.0]); self.s = s / np.linalg.norm(s); self.y = np.cross(self.s, self.f); self.k = mm / 36 * w; self.R = np.stack([self.s, self.y, self.f])
    def piirra(self, V, col, Z, I):
        if not len(V): return
        Q = (V - self.c) @ self.R.T; ok = Q[..., 2].max(1) > .05; Q, col = Q[ok], col[ok]; x = np.abs(Q[..., 0]).min(1) < Q[..., 2].max(1) * self.w / self.k; U, K = _leikkaa(Q[x], col[x].astype(float), .05); P = np.stack([self.w / 2 + U[..., 0] / U[..., 2] * self.k, self.h / 2 - U[..., 1] / U[..., 2] * self.k, 1 / U[..., 2]], -1); P = np.clip(P, -1e7, 1e7); _kolmiot(P, K, Z, I, True)
    def paikat(self, Z): a, b = np.meshgrid(np.arange(self.w) + .5, np.arange(self.h) + .5); e = 1 / np.maximum(Z, 1e-6); return self.c + e[..., None] * (self.f + self.s * ((a - self.w / 2) / self.k)[..., None] - self.y * ((b - self.h / 2) / self.k)[..., None])


class Varjo:
    """Auringon puolelta katsottu syvyyskuva r metrin säteellä keskikohdasta."""
    def __init__(self, au, kes, r=16, n=1500): self.a = np.asarray(au, float) / np.linalg.norm(au); s = np.cross(self.a, [0, 0, 1.0]); self.s = s / np.linalg.norm(s); self.y = np.cross(self.s, self.a); self.R = np.stack([self.s, self.y, self.a]); self.o, self.n, self.k = np.asarray(kes, float), n, n / 2 / r; self.Z = np.full((n, n), -1e9)
    def _p(self, P): q = (P - self.o) @ self.R.T; q[..., :2] = q[..., :2] * self.k + self.n / 2; return q
    def lisaa(self, V):
        if len(V): _kolmiot(self._p(V), np.zeros((len(V), 3)), self.Z, np.zeros((1, 1, 3)), False)
    def testi(self, P): q = self._p(P); x, y = np.clip(q[..., 0].astype(int), 0, self.n - 1), np.clip(q[..., 1].astype(int), 0, self.n - 1); sis = (q[..., 0] > 0) & (q[..., 0] < self.n) & (q[..., 1] > 0) & (q[..., 1] < self.n); return sis & (self.Z[y, x] > q[..., 2] + .06)


def aurinko(maa): k = OT.KORKEUS; a = OT.AURINKO.get(maa, (0, 1)); return np.array([a[0] * math.cos(k), a[1] * math.cos(k), math.sin(k)])


def valaise(V, vari, au, taus=.52):
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; d = n @ au; return np.asarray(vari, float) * (taus + .10 * n[:, 2:3]) * [1.10, 1.0, .92] , np.clip(d, 0, 1)[:, None] * np.asarray(vari, float) * [.62, .80, 1.0] * .75


def kartio(x, y, z, r, h, vari, n=9, kallistus=(0, 0)): a = np.arange(n + 1) * 2 * math.pi / n; p = np.stack([x + r * np.cos(a), y + r * np.sin(a), np.full(n + 1, z)], 1); k = np.array([x + kallistus[0], y + kallistus[1], z + h]); return np.stack([p[:-1], p[1:], np.tile(k, (n, 1))], 1), np.tile(vari, (n, 1))


def lierio(x, y, z, r, h, vari, n=12, r2=None, kallistus=(0, 0)):
    a = np.arange(n + 1) * 2 * math.pi / n; r2 = r if r2 is None else r2; p = np.stack([x + r * np.cos(a), y + r * np.sin(a), np.full(n + 1, z)], 1); q = np.stack([x + kallistus[0] + r2 * np.cos(a), y + kallistus[1] + r2 * np.sin(a), np.full(n + 1, z + h)], 1); return np.concatenate([np.stack([p[:-1], p[1:], q[1:]], 1), np.stack([p[:-1], q[1:], q[:-1]], 1)]), np.tile(vari, (2 * n, 1))


def pallo(x, y, z, r, vari, rz=None, n=8):
    a, b = np.meshgrid(np.arange(n + 1) * 2 * math.pi / n, np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 1)); p = np.stack([x + r * np.cos(b) * np.cos(a), y + r * np.cos(b) * np.sin(a), z + (rz or r) * np.sin(b)], -1); f = np.concatenate([np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:]], -2), np.stack([p[:-1, :-1], p[1:, 1:], p[1:, :-1]], -2)]).reshape(-1, 3, 3); return f, np.tile(vari, (len(f), 1))


def kuusi(x, y, z, h, r): v = np.array([46, 74, 52]) * r.uniform(.8, 1.2); L = [lierio(x, y, z, .10 * h / 7, h * .2, (50, 62, 74), 7)] + [kartio(x, y, z + h * a, h * b, h * c, v * (1 + .10 * j)) for j, (a, b, c) in enumerate(((.10, .21, .42), (.32, .16, .38), (.56, .11, .44)))]; return np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L])


def puut(maa):
    """Puiden paikat: (x, y, korkeus). Sama siemen joka otoksessa, joten metsä on sama kuvasta toiseen."""
    r = np.random.default_rng(5); L = []
    if maa == "niitty":
        for x, y in zip(r.uniform(-60, 60, 900), r.uniform(-46, -12.8, 900)):
            if all((x - a) ** 2 + (y - b) ** 2 > 2.2 ** 2 for a, b, _ in L) and not any(math.hypot(x - a, y - b) < s for a, b, s in getattr(OT, "AUKOT", ())): L.append((x, y, r.uniform(7, 13)))
    elif maa == "maki":
        for x, y in zip(r.uniform(-50, 50, 1500), r.uniform(-58, 60, 1500)):
            if ((abs(x) > 7.5 + .10 * abs(y + 14) and y < -3) or (y < -41 and abs(x) < 40) or (y > 16 and OT.korkeus(maa, x, y) < -9.5)) and all((x - a) ** 2 + (y - b) ** 2 > 2.3 ** 2 for a, b, _ in L): L.append((x, y, r.uniform(6, 11) * (.8 if y > 10 else 1)))
    elif maa == "rinne":
        for x, y in zip(r.uniform(-90, 90, 2600), r.uniform(-34, 118, 2600)):
            if ((abs(x) > 30 + 6 * math.sin(y * .09) and y < 84) or 84 < y < 104 or y < -22) and all((x - a) ** 2 + (y - b) ** 2 > 2.5 ** 2 for a, b, _ in L): L.append((x, y, r.uniform(7, 12)))
    return L


def maailma(maa, kes, kuva, lako=()):
    """Pysyvä maisema kolmioina: (kärjet, värit). kes = missä kuva tapahtuu, heinä on tiheintä siellä."""
    r = np.random.default_rng(7); kor = lambda x, y: np.asarray(OT.korkeus(maa, x, y), float); L = []; ax = np.unique(np.concatenate([np.arange(-16, 16, .25), np.arange(-60, 60, 1.0), np.arange(-160, 161, 5.0)]))
    x, y = np.meshgrid(kes[0] + ax, kes[1] + ax, indexing="ij"); z = kor(x, y); p = np.stack([x, y, z], -1); d = OT.polku(maa, x, y); koh = .5 + .5 * np.sin(1.7 * x + .9 * y) * np.sin(1.1 * y - .6 * x)
    v = {"niitty": np.array([92, 158, 170]), "rinne": np.array([84, 168, 196]), "maki": np.array([132, 158, 176]), "metsa": np.array([70, 104, 104])}[maa] * (.88 + .20 * koh[..., None]); v = np.where((d < .32)[..., None] & (maa != "rinne"), np.array([140, 172, 192]), v); f = np.concatenate([np.stack([p[:-1, :-1], p[1:, :-1], p[1:, 1:]], -2).reshape(-1, 3, 3), np.stack([p[:-1, :-1], p[1:, 1:], p[:-1, 1:]], -2).reshape(-1, 3, 3)]); vf = v[:-1, :-1].reshape(-1, 3); L.append((f, np.concatenate([vf, vf])))
    for a, b, h in puut(maa):
        u = np.clip(((a - kuva.c[0]) * (kes[0] - kuva.c[0]) + (b - kuva.c[1]) * (kes[1] - kuva.c[1])) / max(1e-6, float(((np.array(kes) - kuva.c[:2]) ** 2).sum())), 0, 1); vali = math.hypot(a - kuva.c[0] - u * (kes[0] - kuva.c[0]), b - kuva.c[1] - u * (kes[1] - kuva.c[1]))
        if math.hypot(a - kes[0], b - kes[1]) < 75 and vali > 2.6: L.append(kuusi(a, b, float(kor(a, b)) - .1, h, r))
    if maa == "niitty":
        q = OT.LASKUPUU; z0 = float(kor(q["x"], q["y"])); L += [lierio(q["x"], q["y"], z0 - .1, q["r"], 9, (74, 104, 150), 18, q["r"] * .7)] + [pallo(q["x"] + a, q["y"] + b, 10.5 + c, 1.8, (58, 100, 74)) for a, b, c in ((0, 0, 0), (1.6, .6, .8), (-1.4, .4, .4), (.3, -1.4, 1.5))]
        L.append(pallo(OT.LAUTA["x"], OT.LAUTA["y"], float(kor(OT.LAUTA["x"], OT.LAUTA["y"])), .20, (128, 132, 138), .15))
    if maa == "maki":
        q = OT.KELO; L += [lierio(q["x"], q["y"], float(kor(q["x"], q["y"])) - .1, q["r"], 4.6, (90, 116, 150), 14, q["r"] * .6)] + [pallo(q["x"] + a, q["y"], 5.4 + c, 1.3, (58, 100, 74), .8) for a, c in ((0, 0), (1.2, .5), (-1.1, .3))]
        L += [pallo(a, b, float(kor(a, b)), s, (142, 150, 160), s * .6) for a, b, s in ((-4.6, 2.2, .75), (-5.8, .4, .5), (4.9, 1.6, .55), (6.6, -1.2, .8), (-6.5, -9.0, .7), (4.2, -13.0, .6), (-3.8, -18.5, .55))]
    if maa == "rinne": q = OT.KIVI; L.append(pallo(q["x"], q["y"], float(kor(q["x"], q["y"])) + q["h"] - q["r"] * .7, q["r"], (140, 146, 154), q["r"] * .7, 12))
    V, K = (np.concatenate([q[j] for q in L]) for j in (0, 1)); jarvi = {"maki": -92.0, "rinne": float(kor(0, 100)) - 1.2}.get(maa)
    if jarvi is not None:                                                                 # järvi, saaret ja vastaranta
        g = np.r_[0, 6, 14, 26, 45, 75, 120, 200, 340, 600, 1100, 2000, 3800, 7000, 9000]; x, y = np.meshgrid(np.r_[-g[:0:-1], g].astype(float), g + (20.0 if maa == "maki" else 100.0), indexing="ij"); p = np.stack([x, y, np.full(x.shape, jarvi)], -1); f = np.concatenate([np.stack([p[:-1, :-1], p[1:, :-1], p[1:, 1:]], -2).reshape(-1, 3, 3), np.stack([p[:-1, :-1], p[1:, 1:], p[:-1, 1:]], -2).reshape(-1, 3, 3)]); V = np.concatenate([V, f]); K = np.concatenate([K, np.tile([206, 196, 176], (len(f), 1))]); s = 1 if maa == "maki" else .35
        for x0, y0, rx, h in ((-900, 1500, 700, 46), (700, 2100, 900, 52), (-300, 3200, 1500, 60), (1700, 1300, 500, 40), (-2100, 2600, 1100, 60)): q = pallo(x0 * s, y0 * s, jarvi, rx * s, (120, 118, 88), h * s, 16); V, K = np.concatenate([V, q[0]]), np.concatenate([K, q[1]])
    a, b = HEINA[maa]; n = 90000 if maa in ("niitty", "rinne") else 30000; rr = 24 * np.sqrt(r.random(n)); ku = r.uniform(0, 2 * math.pi, n); x, y = kes[0] + rr * np.cos(ku), kes[1] + rr * np.sin(ku); k2 = np.array(kuva.c[:2]); x[::2], y[::2] = k2[0] + rr[::2] * .7 * np.cos(ku[::2]), k2[1] + rr[::2] * .7 * np.sin(ku[::2])
    ok = np.hypot(x - k2[0], y - k2[1]) > .55; ok &= (OT.polku(maa, x, y) > .38) if maa != "rinne" else True
    if maa == "niitty": ok &= (y > -13.2) & (np.hypot((x - OT.LAUTA["x"]) / 1.2, y - OT.LAUTA["y"]) > .62)
    if maa == "rinne": ok &= np.abs(y) < 200
    x, y = x[ok], y[ok]; n = len(x); h = r.uniform(a, b, n); h = h * np.min([np.ones(n)] + [np.clip((np.hypot(x - u, y - v) - s) / .25, .12, 1) for u, v, s in lako], 0); g = r.uniform(0, 2 * math.pi, n); w = .010 + .0016 * np.hypot(x - k2[0], y - k2[1]); z = kor(x, y); lt = r.normal(0, .16, (n, 2)) * h[:, None] + [.05, .03]
    B = np.stack([np.stack([x - w * np.cos(g), y - w * np.sin(g), z], 1), np.stack([x + w * np.cos(g), y + w * np.sin(g), z], 1), np.stack([x + lt[:, 0], y + lt[:, 1], z + h], 1)], 1); hv = {"niitty": (96, 176, 182), "rinne": (90, 190, 222), "maki": (92, 140, 150), "metsa": (60, 110, 96)}[maa]; return V, K, B, np.array(hv) * r.uniform(.72, 1.18, (n, 1)), jarvi


_OMA = {}


def tuppi_verkko():
    if "tuppi" not in _OMA: v = np.load(J / "build/osa2/poika/tuppi.npz")["v"]; f = lambda q: q[ConvexHull(q).simplices]; _OMA["tuppi"] = f(v[:144]), f(v[144:])
    return _OMA["tuppi"]


def hirvi_verkko(kaanto):
    if kaanto not in _OMA: s = importlib.util.spec_from_file_location("hirvi_", J / "osa2/koe/hirvi.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); V, F, c = m.hirvi(kaanto); _OMA[kaanto] = V[F], (np.array([38, 52, 70]) * (1 - c[:, None]) + np.array([128, 146, 158]) * c[:, None])[F].mean(1)
    return _OMA[kaanto]


class Otos:
    """Yksi otos: pysyvä maisema piirretään kerran, poika, hirvi ja koivu joka ruudulla sen päälle samaan syvyyteen."""
    def __init__(self, nimi, pk, leveys=960):
        q = self.q = OT.OTOKSET[nimi]; self.nimi, self.pk = nimi, pk; W, H = q.get("koko", (1248, 832)); aj = np.array(q.get("ajo", [(0, .5, .5, 1.0)]), float); self.w = int(leveys / aj[:, 3].min()); self.w = min(self.w, 1360); self.h = int(self.w * H / W); self.k = Kamera(q["kamera"], self.w, self.h); self.o = T.otos(nimi); self.maa = q["maa"]; self.au = aurinko(self.maa)
        self.e = LI.esitys(nimi, self.o, types.SimpleNamespace(luut=pk.luut)) if q.get("poika", True) else None; self.P = self.e.P()["root"] if self.e is not None else None
        kes = np.array([np.median(self.P[:, 0]), -np.median(self.P[:, 2])]) if self.e is not None else np.array(q["kamera"][1][:2], float); V, K, B, KB, self.jarvi = maailma(self.maa, kes, self.k, q.get("lako", ()))
        if q.get("ura") and self.e is not None: R = np.stack([self.P[::2, 0], -self.P[::2, 2]], 1); from scipy.spatial import cKDTree as KD; d, j = KD(R).query(B[:, 0, :2]); self.uh = np.where(d < .30, self.o.t[::2][j], 1e9); self.UB, self.UK = B[self.uh < 1e8], KB[self.uh < 1e8]; self.uh = self.uh[self.uh < 1e8]; B, KB = B[d >= .30], KB[d >= .30]
        else: self.UB = None
        a, d = valaise(V, K, self.au); ab = KB * .62 * [1.05, 1.0, .95]; db = KB * [.62, .80, 1.0] * .42; self.vs = Varjo(self.au, np.array([*kes, float(OT.korkeus(self.maa, *kes))]), 22, 2200); lah = np.hypot(*(V[:, :, :2].mean(1) - kes).T) < 45; self.vs.lisaa(V[lah]); self.vs.lisaa(B)
        self.Z0 = np.full((self.h, self.w), 1e-7); A, D = np.zeros((self.h, self.w, 3)), np.zeros((self.h, self.w, 3)); Z2 = self.Z0.copy(); X, XC = np.concatenate([V, B]), (np.concatenate([a, ab]), np.concatenate([d, db])); self.k.piirra(X, XC[0], self.Z0, A); self.k.piirra(X, XC[1], Z2, D); self.A0, self.D0 = A, D; self.PP = self.k.paikat(self.Z0); self.D0 = D * np.where(self.vs.testi(self.PP), 0, 1)[..., None]
        yy = (self.PP - self.k.c); yy = yy / np.linalg.norm(yy, axis=-1, keepdims=True); s = yy @ self.au; kor = np.clip(yy[..., 2], 0, 1); self.taivas = np.array([214, 206, 186]) * (1 - kor[..., None] * .9) + np.array([176, 150, 118]) * kor[..., None] * .9 + np.clip((s - .90) / .10, 0, 1)[..., None] ** 2 * np.array([60, 110, 150]); self.ulkona = self.Z0 < 1e-5; self.utu = (1 - np.exp(-(1 / np.maximum(self.Z0, 1e-6)) / 900))[..., None].astype(np.float32); self.taivas, self.PP, self.A0, self.D0 = (q.astype(np.float32) for q in (self.taivas, self.PP, self.A0, self.D0))

    def liikkuvat(self, i):
        t = float(self.o.t[i]); q = self.q; V, K = [], []
        if self.e is not None:
            v = self.pk.karjet(self.e, i); V.append(v[self.pk.F]); K.append(T.VARIT[self.pk.vari]); tu, pu = tuppi_verkko(); G = self.e.G["root"][i]; f = lambda x: ((x - self.pk.luut["root"]["paa"]) @ G.T + self.P[i]) @ C.T; V.append(f(tu)); K.append(np.tile([40, 56, 84], (len(tu), 1)))
            if q.get("tuppi") != "tyhja" and t < q.get("irti", 1e9): V.append(f(pu)); K.append(np.tile([90, 170, 215], (len(pu), 1)))
        if "hirvi" in q: (x, y), su, ka = q["hirvi"]; hv, hk = hirvi_verkko(ka); a = math.radians(su); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); V.append(hv @ R.T + [x, y, float(OT.korkeus(self.maa, x, y)) - .03]); K.append(hk)
        if "lento" in q and q["lento"][0] <= t <= q["lento"][1]:                          # puukko lentää kaaressa ja välähtelee
            t0, t1, a, b, h = q["lento"]; u = (t - t0) / (t1 - t0); x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; z = float(OT.korkeus(self.maa, x, y)) + a[2] * (1 - u) + 4 * h * u * (1 - u); w = 17 * t; s = np.array([.2 * math.sin(w), math.cos(w), math.sin(w)]) * .17; v = np.array([0, -math.sin(w), math.cos(w)]) * .045; c = np.array([x, y, z]); V.append(np.array([[c - s, c + v, c + s], [c - s, c - v, c + s]])); K.append(np.tile([230, 250, 255] if math.sin(2 * w) > -.2 else [90, 170, 215], (2, 1)) * 1.6)
        if "koivu" in q:
            x, y, liike = q["koivu"]; L = np.array(liike, float); b = float(np.interp(t, L[:, 0], L[:, 1])); z = float(OT.korkeus(self.maa, x, y))
            for j in range(5): h0, h1 = j * .62, (j + 1) * .62; s = lambda h: b * (h / 3.1) ** 1.35; p = lierio(x + s(h0), y, z + h0, .035 - .005 * j, .62, (222, 226, 228), 7, .030 - .005 * j, (s(h1) - s(h0), 0)); V.append(p[0]); K.append(p[1]); [(V.append(u[0]), K.append(u[1])) for u in [pallo(x + s(h1) + .22 * math.cos(2.4 * j + n), y + .22 * math.sin(2.4 * j + n), z + h1, .30 - .03 * j, (64, 150, 128), .20, 6) for n in (0, 2.1, 4.2)] if j > 0]
        if self.maa == "niitty":
            L_ = OT.LAUTA; a, e, n = LE.lauta_asento(LE.lauta_kulma(t)); z0 = float(OT.korkeus("niitty", L_["x"], L_["y"])); f = lambda s, w, h: [L_["x"] + a[0] + e[0] * s + n[0] * h, L_["y"] + w, z0 + a[1] + e[1] * s + n[1] * h]; A_, B_, H_ = L_["pituus"] / 2, L_["leveys"] / 2, L_["paksuus"]; p = np.array([f(s, w, h) for h in (0, H_) for s, w in ((-A_, -B_), (A_, -B_), (A_, B_), (-A_, B_))]); F = np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)]); V.append(p[F]); K.append(np.tile([140, 168, 186], (len(F), 1)))
            for j in range(10):
                x = LE.tikku(j, t)
                if x is not None: u = np.asarray(x[1])[:, 0] * LE.TIKUT[j]["L"] / 2; w = np.cross(u, [0, 0, 1.0]); w = w / (np.linalg.norm(w) + 1e-9) * .013; c = np.asarray(x[0]); V.append(np.array([[c - u - w, c + u - w, c + u + w], [c - u - w, c + u + w, c - u + w], [c - u + [0, 0, .014], c + u + [0, 0, .014], c + u - [0, 0, .010]]])); K.append(np.tile([120, 205, 245], (3, 1)))
        if self.UB is not None:                                                           # hänen uransa: heinä on pystyssä, kunnes hän on siinä, ja kaatuu sitten
            m = self.uh > t; V.append(self.UB[m]); K.append(self.UK[m] * .92); d = self.UB[~m].copy()
            if len(d): s = (d[:, 2] - d[:, 0]) * [1, 1, 0]; ku = np.clip((t - self.uh[~m]) / .25, 0, 1)[:, None]; d[:, 2] = d[:, 2] * (1 - ku) + (d[:, 0] + s * 1.5 + [0, .45, .06]) * ku; V.append(d); K.append(self.UK[~m] * 1.18)
        return (np.concatenate(V), np.concatenate(K).astype(float)) if V else (np.zeros((0, 3, 3)), np.zeros((0, 3)))

    def ruutu(self, i, leveys=960, rajaa=True):
        t = float(self.o.t[i]); V, K = self.liikkuvat(i); Z, A, D = self.Z0.copy(), self.A0.astype(float), self.D0.astype(float)
        if len(V):
            a, d = valaise(V, K, self.au); kes = V[: len(self.pk.F)].reshape(-1, 3).mean(0) if self.e is not None else V.reshape(-1, 3).mean(0); va = Varjo(self.au, kes, 9, 1300); va.lisaa(V); Z1, Z2 = Z.copy(), Z.copy(); self.k.piirra(V, a, Z1, A); D1 = np.full_like(D, -1.0); self.k.piirra(V, d, Z2, D1); uusi = D1[..., 0] >= 0; PP = np.where(uusi[..., None], self.k.paikat(Z1), self.PP); lah = np.linalg.norm(PP - kes, axis=-1) < 40; s = np.zeros(uusi.shape, bool); s[lah] = va.testi(PP[lah] + self.au * .05); s[uusi] |= self.vs.testi(PP[uusi] + self.au * .10); D = np.where(uusi[..., None], D1, D) * np.where(s, 0, 1)[..., None]; Z = Z1
        I = A + D * 1.25; utu = np.where(Z > self.Z0 * 1.0001, 0, 1)[..., None] * self.utu; I = I * (1 - utu) + self.taivas * utu; I = np.where((self.ulkona & (Z <= self.Z0))[..., None], self.taivas, I); I = np.clip(I, 0, 255).astype(np.uint8)
        if rajaa and "ajo" in self.q: a = T.ajo(self.nimi, t); b = a[2] * self.w; h = b * 2 / 3; x0, y0 = np.clip(a[0] * self.w - b / 2, 0, max(0, self.w - b)), np.clip(a[1] * self.h - h / 2, 0, max(0, self.h - h)); I = I[int(y0):int(y0 + h), int(x0):int(x0 + b)]
        return cv2.resize(I, (leveys, leveys * 2 // 3), interpolation=cv2.INTER_AREA)


def vapaa_muisti():
    """Vapaa keskusmuisti (Gt) Windowsilta."""
    import ctypes
    class M_(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("k", ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in "abcdefg"]
    x = M_(); x.n = ctypes.sizeof(M_); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(x)); return x.b / 2 ** 30


def _vaisto():
    """Renderöinnillä on etusija: matala prioriteetti, ja uusi pala alkaa vasta, kun muistia on vapaana 5 Gt (28.12.2026: kuusi laskijaa vei muistin ja katkaisi kaksi 4K-otosta)."""
    import ctypes, time
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    while vapaa_muisti() < 5: time.sleep(5)


def _tyo(a):
    nimi, ii, w, kan = a; cv2.setNumThreads(1); _vaisto(); s = Otos(nimi, T.Poika(), w)
    for i in ii: im = s.ruutu(i, w); cv2.imwrite(f"{kan}/{nimi}_{i:05d}.jpg", im, [1, 90])
    return len(ii)


def nimet(x): return x.split(",") if "," in x or x in OT.OTOKSET else list(x)


def arkki(ulos, otokset, n=8, t0=-1e9, t1=1e9, w=480, sar=4):
    _vaisto(); pk, R = T.Poika(), []
    for nimi in nimet(otokset):
        s = Otos(nimi, pk, w * 2); a, b = np.searchsorted(s.o.t, [max(t0, s.o.t[0]) - 1e-6, min(t1, s.o.t[-1]) - 1e-6])
        for i in np.unique(np.linspace(a, min(b, len(s.o.t) - 1), int(n)).astype(int)): im = s.ruutu(i, w); cv2.putText(im, f"{nimi} {s.o.t[i]:.2f}", (8, 20), 0, .55, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, f"{nimi} {s.o.t[i]:.2f}", (8, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); R.append(im)
    R += [R[0] * 0 + 255] * (-len(R) % sar); cv2.imwrite(ulos, np.vstack([np.hstack(R[j:j + sar]) for j in range(0, len(R), sar)]), [1, 88])


def video(ulos, otokset, w=960, prosesseja=3):
    """12 kuvaa sekunnissa niin kuin maalatussakin. Kunkin otoksen ruudut näkyvät sen alusta seuraavan otoksen alkuun."""
    from multiprocessing import Pool
    N = nimet(otokset); kan = J / "build/osa2/raaka"; kan.mkdir(parents=True, exist_ok=True); [f.unlink() for n in N for f in kan.glob(f"{n}_*.jpg")]; A = []; T0, T1 = OT.OTOKSET[N[0]]["t"][0], OT.OTOKSET[N[-1]]["t"][1]
    for n in N: k = len(T.otos(n).t); p = np.arange(0, k, 2); m = max(1, len(p) // 26); A += [(n, [int(x) for x in q], int(w), str(kan)) for q in np.array_split(p, m)]
    prosesseja = int(np.clip((vapaa_muisti() - 6) / 1.2, 1, min(int(prosesseja), 3))); print("laskijoita", prosesseja, flush=True)
    with Pool(prosesseja) as P: P.map(_tyo, A, chunksize=1)
    lista = kan / "lista.txt"; fr = int(round((T1 - T0) * 12)); alut = np.array([OT.OTOKSET[n]["t"][0] for n in N]); R = []
    for j in range(fr): t = T0 + j / 12; n = N[int(np.searchsorted(alut, t + 1e-6, "right")) - 1]; F = sorted(int(f.stem.split("_")[-1]) for f in kan.glob(f"{n}_*.jpg")) if not R or R[-1][0] != n else R[-1][2]; i = min(F, key=lambda x: abs(x / 24 - (t - OT.OTOKSET[n]["t"][0]))); R.append((n, i, F))
    lista.write_text("".join(f"file '{n}_{i:05d}.jpg'\nduration {1 / 12:.6f}\n" for n, i, _ in R)); r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-ss", str(T0), "-t", str(T1 - T0), "-i", str(levy.aani()), "-r", "24", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(ulos)]); print(fr, "ruutua", round(T1 - T0, 2), "s, ffmpeg", r.returncode)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "arkki": arkki(a[1], a[2], *map(float, a[3:6]))
    if a[0] == "video": video(a[1], a[2], *map(int, a[3:5]))
