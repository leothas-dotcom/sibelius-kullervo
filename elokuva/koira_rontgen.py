"""Koiran liiketallenne poron sisällä: samat nivelet samassa kohdassa kuin elokuvan otoksessa m06 (metsa.m06, tunturi.Tokka._radat, juoksu.py).
Tallenne D1_055 (nousu) -> D1_047z (käännös ja laukka), AI4Animation, CC BY-NC 4.0. Mitään ei animoida: nivelet tulevat tallenteesta 1:1."""
import math
import sys

import cv2
import numpy as np

sys.path.insert(0, "elokuva")
import juoksu as JU
import levytys

T = lambda n: float(levytys.data("ajat")["ajat"][n]["t"])
S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
PORO_X, SUUNTA, KOKO, LISA = 1.82 + .05, -math.pi / 2, 1.02, 33                       # metsa.m06: pääporon paikka, suunta ja koko sekä ohjaus asteina
HARJA = [("Head_end", "Head"), ("Head", "Neck"), ("Neck", "Spine1"), ("Spine1", "Spine"), ("Spine", "Hips"), ("Hips", "Tail"), ("Tail", "Tail1"), ("Tail1", "Tail1_end")]


def _paikat(jakso):
    """Nivelet metreinä omassa suunnassa, lantio origossa, korkeus maasta."""
    tal, t0, t1 = JU.JAKSOT[jakso]
    ni, _, X, a = JU.koira(tal)
    i = np.arange(round(t0 * JU.FPS), min(round(t1 * JU.FPS) + 1, len(X)))
    z0 = np.percentile(np.stack([X[:, ni.index(q), 2] for q in JU.TASSUT], 1), 4)
    Y = X[i] - np.concatenate([X[i, :1, :2], np.full((len(i), 1, 1), z0)], 2)
    return ni, np.einsum("nab,nkb->nka", JU.Rz(-a[i]), Y) * JU.KOKO


def nivelet():
    ni, a = _paikat("nousu")
    _, b = _paikat("kaannos")
    _, _, alku, m = JU.LIITOS["saikky"]
    b = b[alku:]
    u = S_((np.arange(m) + 1) / (m + 1), 0, 1)[:, None, None]
    return ni, np.concatenate([a[:-m], a[-m:] * (1 - u) + b[:m] * u, b[m:]])


class Poro:
    def __init__(self, kesto=2.2, korkeus=0.0):
        self.ni, self.N = nivelet()
        self.li = JU.Liike(JU.data(), "paa", "saikky", JU.KIERROT[1])
        self.t0 = T("isku_h") + .02 - .04
        self.tr, self.X, self.A, _ = self.li.rata((PORO_X, 0), SUUNTA, lambda x: math.radians(LISA) * float(S_(x, .95, 1.65)), KOKO, kesto)
        import poro_liike as PL
        self.p0 = PL.Malli().p[0]
        self.z = korkeus

    def maailma(self, t):
        u = max(t - self.t0, 0)
        f = min(u * JU.FPS, len(self.N) - 1.001)
        i = int(f)
        J = self.N[i] * (1 - f + i) + self.N[i + 1] * (f - i)
        A = float(np.interp(u, self.tr, self.A))
        X = np.array([np.interp(u, self.tr, self.X[:, k]) for k in (0, 1)])
        J = J * KOKO
        J[:, 1] += self.p0[1] * KOKO
        J = J @ JU.Rz(A).T
        J[:, :2] += X
        J[:, 2] += self.z
        return J


def _keinu(t, t0, P, K, keinu):
    """Käsivaran pieni eläminen niin kuin otos.kamera laskee sen."""
    fa = np.random.default_rng(abs(int(t0 * 10))).uniform(0, 6.28, 9)
    h = lambda a, q: math.sin(t * .43 * q + fa[a]) * .5 + math.sin(t * .97 * q + fa[a + 1]) * .3 + math.sin(t * 1.71 * q + fa[a + 2]) * .2
    d = np.linalg.norm(K - P)
    return P + keinu * np.array([h(0, 1), h(3, 1), h(6, 1)]) * .010, K + keinu * np.array([h(1, 1.1), h(4, 1.1), h(5, 1.1)]) * .0042 * d


def kamera_m06(t, o):
    s = float(S_(t, T("isku_h") + .02, o["m06"][1]))
    return *_keinu(t, o["m06"][0], np.array([.35 + .25 * s, -5.6 - .4 * s, 1.05]), np.array([.75 + .4 * s, 0, 1.55 + .25 * s]), .5), 28


def kamera_m07(t, o):
    s = float(S_(t, o["m07"][0] - .2, o["m07"][1] + .2))
    return *_keinu(t, o["m07"][0], np.array([-.8 + 2.0 * s, -7.4, .95]), np.array([.2 + 2.6 * s, 3, 2.0]), 1.4), 27


class Lauma:
    """Otoksen m07 laukkaava lauma: jokaisen poron oma koiran laukka omasta vaiheestaan (metsa.m07, lauma.juokse, juoksu._kierros)."""
    def __init__(self, o):
        import ilman_blenderia                                                  # noqa: F401 (korvaa bpy:n)
        import lauma as LA
        import metsa as W
        maa = W.Maa([(np.array([[-60.0, 1.5], [60.0, 1.5]]), 3.4)], [(0, 0, 4)])
        P = W.kuuset(maa, alue=(-75, 75, -12, 120), siemen=7, vapaa=1.2, kiellot=[(0, -7.5, 5.0)], lisat=[(-5.2, 7.4, 12.5), (4.6, 7.0, 13), (.4, 9.6, 12), (10.4, 7.8, 12), (-10.5, 8.2, 11)])
        self.pa, la = W.ohi(None, P, 32, -34, 1, -1.4, 4.0, pito=.05, juoksu=1)
        t0, t1 = o["m07"]
        self.t = t0 + np.arange(int(round((t1 - t0) * 24)) + 1) / 24
        self.r, self.maa = LA.juokse(self.t, self.pa, **la), maa
        r = JU.vanha()
        self.p0 = r.p[r.kartta.index("Hips")]
        self.K = {}
        for n in JU.KIERROT:
            q = JU.jakso(r, n, False)
            V, k, m = q["V"], len(q["V"]), 6
            A = V[:, ::7].reshape(k, -1)
            _, a, b = min((np.linalg.norm(A[b:b + m] - A[a:a + m]), a, b) for a in range(0, 28) for b in range(max(a + 50, k - 40), k - m))
            ni, N = _paikat(n)
            y, u = N[a:b].copy(), ((np.arange(m) + 1) / (m + 1))[:, None, None]
            y[:m] = N[b:b + m] * (1 - u) + N[a:a + m] * u
            self.K[n] = y
        self.ni = ni

    def maailma(self, j, t):
        q, s = self.r[j], self.pa[j][4]
        i = np.clip((t - self.t[0]) * 24, 0, len(self.t) - 1.001)
        g = lambda x: x[int(i)] * (1 - i % 1) + x[int(i) + 1] * (i % 1)
        li = q["liike"]
        N = self.K[li.k.rstrip("P")]
        f = (g(np.asarray(q["u"], float)) * JU.FPS + li.vaihe) % len(N)
        J = N[int(f)] * (1 - f % 1) + N[(int(f) + 1) % len(N)] * (f % 1)
        J = J * s * (np.array([-1.0, 1, 1]) if li.k.endswith("P") else 1)
        J[:, 1] += self.p0[1] * s
        J = J @ JU.Rz(g(np.asarray(q["A"], float))).T
        J[:, :2] += g(np.asarray(q["X"], float))
        J[:, 2] += float(self.maa(J[0, 0], J[0, 1])) - .12
        return J


def kuvaan(J, kam, w=3840, h=1920):
    P, K, l = kam
    e = (K - P) / np.linalg.norm(K - P)
    o = np.cross(e, [0, 0, 1.0]); o /= np.linalg.norm(o)
    y = np.cross(o, e)
    q = J - P
    z = q @ e
    return np.stack([w / 2 + q @ o / z * l / 36 * w, h / 2 - q @ y / z * l / 36 * w], 1), z


def piirra(koko, ni, U, z, skaala=1.0, vari=(255, 214, 120), kulta=(90, 200, 255), siirto=(0, 0)):
    """Hehkuva luuranko mustalle (BGR, float 0-1): turkoosit luut ja kultaiset nivelet niin kuin elokuvan kartalla."""
    im = np.zeros((*koko, 3), np.float32)
    van = {}
    p = lambda j: (int(round((U[j, 0] - siirto[0]) * skaala * 8)), int(round((U[j, 1] - siirto[1]) * skaala * 8)))
    r = lambda j, m: max(int(round(m * 5.6 / z[j] * skaala)), 1)
    for a, b in LUUT(ni):
        cv2.line(im, p(a), p(b), tuple(c / 255 for c in vari), r(a, 11), cv2.LINE_AA, 3)
    for j in range(len(ni)):
        cv2.circle(im, p(j), r(j, 15) * 8, tuple(c / 255 for c in kulta), -1, cv2.LINE_AA, 3)
    g = cv2.GaussianBlur(im, (0, 0), 9 * skaala) * .9 + cv2.GaussianBlur(im, (0, 0), 30 * skaala) * .9
    return np.clip(im + g, 0, 1)


def LUUT(ni):
    if not hasattr(LUUT, "x"):
        T_ = (JU.D / "koira" / "D1_055_KAN01_001.bvh").read_text().split("MOTION")[0]
        n, van, pino, out = 0, None, [], []
        for r in T_.splitlines():
            q = r.split()
            if not q:
                continue
            if q[0] in ("ROOT", "JOINT", "End"):
                if pino:
                    out.append((n, pino[-1]))
                van = n; n += 1
            elif q[0] == "{":
                pino.append(van)
            elif q[0] == "}":
                pino.pop()
        LUUT.x = out
    return LUUT.x
