"""Nopea kasvokuva ilman Blenderiä (numba): pään verkko kerran pehmennettynä kuten renderissä, oikeat ihokuvat, silmät, ripset, kulmat ja hampaat. Kasvorigin tarkistamiseen: kuva sekunnin osissa.
Käyttö: import kasvokuva as KK; p = KK.Paa("poika8"); im = p.kuva(siirto, yaw=25, koko=420)   (siirto = kaikkien kärkien siirtymät metreinä tai None)"""
import math
import sys
from pathlib import Path

import cv2
import numba as nb
import numpy as np
import scipy.sparse as sp

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "elokuva"), str(J / "osa2/kohtaus1")]
import keho as K                                                                          # noqa: E402
import poika8_muoto                                                                       # noqa: E402,F401

SYS = J / "build/elokuva/vaate/makehuman_system_assets_cc0"
OSAT = {"silmat": ("eyes/high-poly", "eyes/materials/blue_eye.png"), "hampaat": ("teeth/teeth_base", (.80, .76, .68)), "kieli": ("tongue/tongue01", (.72, .36, .34)), "ripset": ("eyelashes/eyelashes01", "eyelashes/eyelashes01/eyelashes01.png"), "kulmat": ("eyebrows/eyebrow010", "eyebrows/eyebrow010/eyebrow010.png")}


def pehmenna(F, n):
    """Catmull-Clark kerran: harva matriisi S (uudet kärjet = S @ vanhat) ja uudet neliöt. F: lista tahoja."""
    E = {}; nf = len(F); FE = []
    for i, f in enumerate(F):
        r = []
        for a, b in zip(f, f[1:] + f[:1]): e = E.setdefault((min(a, b), max(a, b)), [len(E), []]); e[1].append(i); r.append(e[0])
        FE.append(r)
    ek = list(E); et = [E[k][1] for k in ek]; ne = len(ek); I, Jx, W = [], [], []; lis = lambda i, j, w: (I.append(i), Jx.append(j), W.append(w))
    for i, f in enumerate(F): [lis(n + i, a, 1 / len(f)) for a in f]
    for i, (a, b) in enumerate(ek):
        t = et[i]
        if len(t) == 2: lis(n + nf + i, a, .25); lis(n + nf + i, b, .25); [lis(n + nf + i, q, .25 / len(F[k])) for k in t for q in F[k]]
        else: lis(n + nf + i, a, .5); lis(n + nf + i, b, .5)
    vf, ve = [[] for _ in range(n)], [[] for _ in range(n)]
    for i, f in enumerate(F): [vf[a].append(i) for a in f]
    for i, (a, b) in enumerate(ek): ve[a].append(i); ve[b].append(i)
    for a in range(n):
        re = [i for i in ve[a] if len(et[i]) != 2]
        if not vf[a]: lis(a, a, 1.0); continue
        if re:
            lis(a, a, .75 if len(re) == 2 else 1.0)
            if len(re) == 2: [lis(a, q, .125) for i in re for q in ek[i] if q != a]
            continue
        m = len(vf[a]); lis(a, a, (m - 3) / m + 1.0 / m)
        for i in ve[a]: lis(a, ek[i][0] if ek[i][1] == a else ek[i][1], 1 / (m * m))
        for i in vf[a]: [lis(a, q, 1 / (m * m * len(F[i]))) for q in F[i]]
    S = sp.csr_matrix((W, (I, Jx)), (n + nf + ne, n)); Q = [[a, n + nf + FE[i][k], n + i, n + nf + FE[i][k - 1]] for i, f in enumerate(F) for k, a in enumerate(f)]
    return S, np.array(Q, np.int64)


@nb.njit(cache=True, fastmath=True)
def _piirra(P, N, U, T, Z, C, tex, vari, alfa, valo, ambi, terav, kaanna):
    H, W = Z.shape; th, tw = tex.shape[:2]
    for q in range(len(T)):
        a, b, c = T[q]; x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; ala = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ala) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2))), min(H, int(max(y0, y1, y2)) + 2)):
            for x in range(max(0, int(min(x0, x1, x2))), min(W, int(max(x0, x1, x2)) + 2)):
                w2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / ala; w1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / ala; w0 = 1 - w1 - w2
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6: continue
                z = w0 * P[a, 2] + w1 * P[b, 2] + w2 * P[c, 2]
                if z <= Z[y, x]: continue
                n0 = w0 * N[a] + w1 * N[b] + w2 * N[c]; n0 = n0 / (math.sqrt((n0 * n0).sum()) + 1e-12)
                if kaanna and n0[2] < 0: n0 = -n0
                if vari[0] < 0 or alfa:
                    u = (w0 * U[q, 0, 0] + w1 * U[q, 1, 0] + w2 * U[q, 2, 0]) % 1.0 * tw - .5; v = (1 - (w0 * U[q, 0, 1] + w1 * U[q, 1, 1] + w2 * U[q, 2, 1]) % 1.0) * th - .5; iu, iv = int(math.floor(u)), int(math.floor(v)); fu, fv = u - iu, v - iv
                    t = (tex[iv % th, iu % tw] * (1 - fu) + tex[iv % th, (iu + 1) % tw] * fu) * (1 - fv) + (tex[(iv + 1) % th, iu % tw] * (1 - fu) + tex[(iv + 1) % th, (iu + 1) % tw] * fu) * fv
                else: t = np.ones(4, tex.dtype)
                al = t[3] if alfa else 1.0
                if al < .02: continue
                li = ambi * (.62 + .38 * n0[1]); sp_ = 0.0
                for k in range(len(valo)):
                    d = n0[0] * valo[k, 0] + n0[1] * valo[k, 1] + n0[2] * valo[k, 2]; li += valo[k, 3] * max(0.0, (d + .25) / 1.25)
                    h2 = valo[k, 2] + 1; nh = (n0[0] * valo[k, 0] + n0[1] * valo[k, 1] + n0[2] * h2) / math.sqrt(valo[k, 0] ** 2 + valo[k, 1] ** 2 + h2 * h2); sp_ += valo[k, 3] * max(0.0, nh) ** 60 * terav
                for k in range(3):
                    p = t[k] if vari[0] < 0 else vari[k]; C[y, x, k] = C[y, x, k] * (1 - al) + al * (p * li + sp_)
                if al > .5: Z[y, x] = z


class Paa:
    def __init__(self, muoto="poika8", v=None, iho="skins/young_caucasian_male/young_lightskinned_male_diffuse.png", taso=1):
        k = K.lue_keho("poika8" if v is not None else muoto); self.v = (k["v"] if v is None else v).astype(float); self.luut, painot = K.lue_luusto(self.v); y0 = self.luut["neck01"]["paa"][1] - .02 * self.v[:K.VARTALO_N, 1].max()
        F, FU = k["tahot"][k["ryhma"] == "body"], k["tahot_uv"][k["ryhma"] == "body"]; ok = np.array([self.v[f[f >= 0], 1].max() > y0 and np.abs(self.v[f[f >= 0], 0]).max() < .13 for f in F]); F, FU = F[ok], FU[ok]; self.kay = np.unique(F[F >= 0]); u = -np.ones(len(self.v), int); u[self.kay] = np.arange(len(self.kay))
        self.osat = [self._osa("iho", [[int(u[a]) for a in f if a >= 0] for f in F], [[int(a) for a in f if a >= 0] for f in FU], k["vt"], self._kuva(SYS / iho), None, taso, sp.csr_matrix((np.ones(len(self.kay)), (np.arange(len(self.kay)), self.kay)), (len(self.kay), len(self.v))), 0)]
        for n, (kan, tie) in OSAT.items():
            q = K.lue_vaate(SYS / kan, self.v, painot); M, D = self._sidos(SYS / kan); D = q["v"] - M @ self.v
            self.osat.append(self._osa(n, q["F"], q["FU"], q["vt"], self._kuva(SYS / tie) if isinstance(tie, str) else np.ones((1, 1, 4), np.float32), None if isinstance(tie, str) else tie, 0, M, D))
        self.kes = np.array([0, self.v[14598:14742, 1].mean() - .018, self.luut["head"]["paa"][2]]); self.lev = np.ptp(self.v[self.kay][self.v[self.kay, 1] > self.kes[1] - .02, 0]); self.siemen = np.load(K.KEHO / f"hius_{muoto}.npz")["S"] if (K.KEHO / f"hius_{muoto}.npz").exists() and v is None else None

    @staticmethod
    def _kuva(p): im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED); im = im if im.shape[2] == 4 else np.dstack([im, np.full(im.shape[:2], 255, im.dtype)]); im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if im.shape[0] > 2048 else im; return (cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255) ** np.array([2.2, 2.2, 2.2, 1], np.float32)

    def _sidos(self, kansio):
        """Vaatteen (.mhclo) kiinnitys kehon kärkiin harvana matriisina: siirtymä on silloin lineaarinen."""
        V, tila = [], ""
        for r in open(next(Path(kansio).glob("*.mhclo")), encoding="utf8", errors="replace"):
            a = r.split()
            if not a or a[0][0] == "#": continue
            if a[0] in ("verts", "delete_verts"): tila = a[0]
            elif not a[0][0].isalpha() and tila == "verts": V.append([float(x) for x in a])
        I = [([int(q[0]), int(q[1]), int(q[2])], q[3:6]) if len(q) >= 9 else ([int(q[0])], [1.0]) for q in V]; return sp.csr_matrix(([w for _, W in I for w in W], ([i for i, (k, _) in enumerate(I) for _ in k], [j for k, _ in I for j in k])), (len(V), len(self.v))), None

    def _osa(self, nimi, F, FU, vt, tex, vari, taso, M, D):
        for _ in range(taso):
            n = M.shape[0]; S, Q = pehmenna(F, n); UU = np.concatenate([(lambda u: np.stack([u, (u + np.roll(u, -1, 0)) / 2, np.repeat(u.mean(0)[None], len(u), 0), (u + np.roll(u, 1, 0)) / 2], 1))(vt[np.array(f)]) for f in FU]); M = S @ M; D = S @ D if not np.isscalar(D) else D; F = Q.tolist(); vt, FU = UU.reshape(-1, 2), np.arange(len(Q) * 4).reshape(-1, 4).tolist()
        T, TU = [], []
        for f, g in zip(F, FU):
            for i in range(1, len(f) - 1): T.append([f[0], f[i], f[i + 1]]); TU.append([g[0], g[i], g[i + 1]])
        return dict(nimi=nimi, M=M.tocsr(), D=D, T=np.array(T), U=np.asarray(vt, float)[np.array(TU)], tex=tex, vari=np.array(vari if vari else (-1, -1, -1), float))

    def kuva(self, siirto=None, yaw=0, pitch=0, koko=420, zoom=1.0, kohta=None, katse=None, tukka=True, valo=((-.45, .45, .77, .55), (.75, .15, .65, .30)), ambi=.42, pohja=(.62, .66, .70), silmat=True, katse2=None):
        """katse = (sivulle, alas) asteina: silmämunat pyörivät omien keskipisteidensä ympäri. katse2 = {"Left": (..), "Right": (..)} (kasvorigi.Rigi.katse)."""
        katse2 = katse2 or (None if katse is None else dict(Left=katse, Right=katse))
        s2 = 2; n = koko * s2; v = self.v if siirto is None else self.v + siirto; a, b = math.radians(yaw), math.radians(pitch); R = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        ke = self.kes if kohta is None else np.asarray(kohta); sk = n * .74 / self.lev * zoom; Z, C = np.full((n, n), -1e9), np.ones((n, n, 3)) * np.array(pohja) ** 2.2; et = self.lev * 6; va = np.array([[*(np.array(x[:3]) / np.linalg.norm(x[:3])), x[3]] for x in valo]); self.n_osat = {}
        for o in self.osat:
            if o["nimi"] == "silmat" and not silmat: continue
            P = o["M"] @ v + o["D"]
            if o["nimi"] == "silmat" and katse2:
                for m, pu in ((P[:, 0] > 0, "Left"), (P[:, 0] <= 0, "Right")): c = (P[m].min(0) + P[m].max(0)) / 2; ka, kb = np.radians(katse2[pu]); P[m] = c + (P[m] - c) @ (np.array([[math.cos(ka), 0, math.sin(ka)], [0, 1, 0], [-math.sin(ka), 0, math.cos(ka)]]) @ np.array([[1, 0, 0], [0, math.cos(kb), -math.sin(kb)], [0, math.sin(kb), math.cos(kb)]])).T
            T = o["T"]; nn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P); [np.add.at(N, T[:, i], nn) for i in range(3)]; Q = (P - ke) @ R.T; pe = et / (et - Q[:, 2]); X = np.column_stack([n / 2 + Q[:, 0] * pe * sk, n / 2 - Q[:, 1] * pe * sk, Q[:, 2]])
            karva = o["nimi"] in ("ripset", "kulmat"); va_ = np.array({"ripset": (.05, .035, .025), "kulmat": (.17, .10, .05)}[o["nimi"]]) if karva else o["vari"]
            if karva: X[:, 2] += .0006
            _piirra(X, N @ R.T, o["U"], T, Z, C, o["tex"].astype(np.float64), va_, karva or o["nimi"] == "silmat", va, ambi, {"silmat": .9, "iho": .05, "hampaat": .2, "kieli": .1}.get(o["nimi"], 0.0), karva)
            if o["nimi"] == "iho" and tukka and self.siemen is not None: self._tukka(C, Z, R, ke, sk, et, n)
        im = np.clip(C, 0, 1) ** (1 / 2.2); return (cv2.resize(im, (koko, koko), interpolation=cv2.INTER_AREA)[..., ::-1] * 255).astype(np.uint8)

    def _tukka(self, C, Z, R, ke, sk, et, n):
        S = self.siemen; r = np.random.default_rng(1); Q = (S - ke) @ R.T; pe = et / (et - Q[..., 2]); X, Y = n / 2 + Q[..., 0] * pe * sk, n / 2 - Q[..., 1] * pe * sk; jar = np.argsort(Q[:, -1, 2]); im = C.astype(np.float32).copy(); sav = r.uniform(.55, 1.0, len(S))
        for i in jar:
            x, y = X[i], Y[i]; a, b = int(np.clip(x[-1], 0, n - 1)), int(np.clip(y[-1], 0, n - 1))
            if Z[b, a] > Q[i, -1, 2] + .002: continue
            for k in range(len(x) - 1): cv2.line(im, (int(x[k]), int(y[k])), (int(x[k + 1]), int(y[k + 1])), tuple(float(q) for q in np.array([.72, .56, .30]) * sav[i] * (.55 + .08 * k)), 1 if n < 700 else 2)
        C[:] = im


def arkki(kuvat, nimet, sar, f=.5):
    r = []
    for i in range(0, len(kuvat), sar):
        x = [cv2.putText(cv2.putText(k.copy(), str(t), (6, k.shape[0] - 8), 0, f, (0, 0, 0), 3, 16), str(t), (6, k.shape[0] - 8), 0, f, (255, 255, 255), 1, 16) for k, t in zip(kuvat[i:i + sar], nimet[i:i + sar])]; x += [np.zeros_like(x[0])] * (sar - len(x)); r.append(np.hstack(x))
    return np.vstack(r)
