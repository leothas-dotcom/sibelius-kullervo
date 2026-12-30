"""Porojen juoksu ja säikähdys oikean eläimen liiketallenteesta 1:1 (Niko 30.12.2026: "alkuperäiset otettu motion capturella"). Koira, AI4Animation / MANN (Zhang, Starke, Komura, Saito, SIGGRAPH 2018), CC BY-NC 4.0.
Jokaisen luun kääntymä eläimen omasta seisonnasta siirtyy poron luulle samassa vauhdissa. Mitään askelta, lukitusta tai väistöä ei lasketa: keho kulkee niin, että maassa oleva sorkka pysyy paikallaan (sama periaate kuin askel.Sellaisenaan).
Ajo projektin Pythonilla: python elokuva/juoksu.py -> porot/juoksu.npz (molemmat poromallit)."""
from functools import lru_cache
from pathlib import Path
import math
import re

import numpy as np

D = Path(__file__).resolve().parent.parent / "build" / "elokuva" / "porot"
FPS, KOKO = 60, 1.96                                                      # tallenteen tahti; poron ja koiran jalan pituuden suhde
# nimi: tallenne, alku ja loppu (s). kierros = laukka, joka jatkuu saumatta omasta samasta vaiheestaan
JAKSOT = dict(nousu=("D1_055_KAN01_001", 103.50, 104.46), kaannos=("D1_047z_KAN01_002", 10.98, 13.55), ponkaisu=("D1_061_KAN01_001", 28.72, 29.47),
              laukka1=("D1_010_KAN01_002", .10, 2.45), laukka2=("D1_010_KAN01_003", .75, 3.10), laukka3=("D1_010_KAN01_001", 7.05, 9.20))
LIITOS = dict(saikky=("nousu", "kaannos", 3, 13))                             # nousee takajaloilleen ja laskeutuu suoraan käännökseen ja laukkaan: toisen alkuruutu, yhteiset ruudut
KIERROT = ("laukka1", "laukka2", "laukka3")
_s = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def Rz(a):
    a = np.asarray(a, float)
    c, s, o = np.cos(a), np.sin(a), np.zeros_like(a)
    return np.moveaxis(np.array([[c, -s, o], [s, c, o], [o, o, o + 1]]), (0, 1), (-2, -1))


def _orto(R):
    U, _, V = np.linalg.svd(R)
    return U @ V


def lue(nimi):
    """BVH -> luiden nimet, kierrot (n, luu, 3, 3) ja nivelten paikat metreinä, z ylös."""
    T = (D / "koira" / (nimi + ".bvh")).read_text().split("MOTION")
    ni, van, off, kan, pino = [], [], [], [], []
    for r in T[0].splitlines():
        q = r.split()
        if not q:
            continue
        if q[0] in ("ROOT", "JOINT", "End"):
            ni.append(q[1] if q[0] != "End" else ni[pino[-1]] + "_end"), van.append(pino[-1] if pino else -1), off.append(None), kan.append([])
        elif q[0] == "{":
            pino.append(len(ni) - 1)
        elif q[0] == "}":
            pino.pop()
        elif q[0] == "OFFSET":
            off[pino[-1]] = np.array(q[1:4], float)
        elif q[0] == "CHANNELS":
            kan[pino[-1]] = q[2:]
    L = np.array([[float(x) for x in r.split()] for r in re.split(r"Frame Time:.*\n", T[1])[1].splitlines() if r.strip()])
    R, X, k = np.zeros((len(L), len(ni), 3, 3)), np.zeros((len(L), len(ni), 3)), 0
    for j, v in enumerate(van):
        M, p = np.tile(np.eye(3), (len(L), 1, 1)), np.tile(off[j], (len(L), 1))
        for q in kan[j]:
            if q[1:] == "position":
                p[:, "XYZ".index(q[0])] = L[:, k]
            else:
                a = np.radians(L[:, k])
                A = Rz(a)
                i = {"Z": [0, 1, 2], "X": [2, 0, 1], "Y": [1, 2, 0]}[q[0]]                    # sama kierto akselia vaihtaen
                M = M @ A[:, i][:, :, i]
            k += 1
        R[:, j], X[:, j] = (M, p) if v < 0 else (R[:, v] @ M, X[:, v] + np.einsum("nab,nb->na", R[:, v], p))
    C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    return ni, C @ R, X @ C.T / 100


def _suunta(ni, X):
    """Vartalon suunta niin, että 0 = -y (kuten poroilla), tasoitettuna 0,15 s yli."""
    d = X[:, ni.index("Neck")] - X[:, ni.index("Hips")]
    a = np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))
    k = np.hanning(11)[1:-1] / np.hanning(11)[1:-1].sum()
    return np.convolve(np.pad(a, 4, mode="reflect", reflect_type="odd"), k, "valid")


TASSUT = ("LeftHand_end", "RightHand_end", "LeftFoot_end", "RightFoot_end")


@lru_cache(None)
def koira(nimi):
    ni, R, X = lue(nimi)
    a = _suunta(ni, X)
    return ni, Rz(-a)[:, None] @ R, X, a


@lru_cache(None)
def lepo():
    """Koiran oma rauhallinen seisominen = nollakohta (luiden kierrot omassa suunnassaan)."""
    ni, R, X, a = koira("D1_001_KAN01_001")
    h = X[:, 0]
    v = np.hypot(*np.gradient(h[:, :2], axis=0).T) * FPS
    t = np.stack([X[:, ni.index(q), 1] for q in TASSUT], 1)
    e = np.einsum("nab,nb->na", Rz(-a), X[:, ni.index("LeftHand_end")] - X[:, ni.index("RightHand_end")])[:, 1]
    g = np.einsum("nab,nb->na", Rz(-a), X[:, ni.index("LeftFoot_end")] - X[:, ni.index("RightFoot_end")])[:, 1]
    m = (v < .04) & (h[:, 2] > .45) & (np.abs(e) < .08) & (np.abs(g) < .10)
    print("seisonnan ruutuja", int(m.sum()))
    return _orto(R[m].mean(0))


def _lyhin(a, b):
    """Lyhin kierto suunnasta a suuntaan b."""
    a, b = a / np.linalg.norm(a, axis=-1, keepdims=True), b / np.linalg.norm(b, axis=-1, keepdims=True)
    v, c = np.cross(a, b), (a * b).sum(-1)
    K = np.zeros((*v.shape[:-1], 3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]
    return np.eye(3) + K + K @ K / (1 + c)[..., None, None]


def kaannot(nimi):
    """Koiran luiden kääntymät omasta seisonnasta; F2 ja B2 = etu- ja takajalan kaksi ylintä luuta yhtenä (vanhan poromallin jalassa on yksi luu vähemmän)."""
    ni, R, X, a = koira(nimi)
    L = lepo()
    K = {q: R[:, j] @ L[j].T for j, q in enumerate(ni)}
    o = {q: np.array(v) for q, v in zip(ni, _offset(nimi))}
    for p in ("Left", "Right"):
        for u, (y, l, h, r) in dict(F2=("Arm", "ForeArm", "Hand", "Spine1"), B2=("UpLeg", "Leg", "Foot", "Hips")).items():
            s0 = L[ni.index(p + y)] @ o[p + l] + L[ni.index(p + l)] @ o[p + h]
            s = X[:, ni.index(p + h)] - X[:, ni.index(p + y)]
            s = np.einsum("nab,nb->na", Rz(-a), s)
            K[p + u] = K[r] @ _lyhin(np.broadcast_to(s0, s.shape), np.einsum("nba,nb->na", K[r], s))
    return K


@lru_cache(None)
def _offset(nimi):
    ni, R, X, _ = koira(nimi)
    T = (D / "koira" / (nimi + ".bvh")).read_text().split("MOTION")[0]
    return [tuple(float(x) / 100 for x in r.split()[1:4]) for r in T.splitlines() if r.strip().startswith("OFFSET")]


PEILI = np.diag([-1.0, 1, 1])


class Runko:
    """Poromallin luut metreinä: nimi -> koiran luu, josta kääntymä tulee."""
    def __init__(self, V0, p, van, W, kartta, sorkka, loppu=None):
        self.V0, self.p, self.van, self.W, self.kartta, self.sorkka, self.loppu = V0, p, van, W, kartta, sorkka, loppu
        self.on = [np.flatnonzero(W[:, j] > 0) for j in range(len(p))]

    def verkko(self, K, t, peili=False):
        R, X = [None] * len(self.p), np.zeros((len(self.p), 3))
        for j, v in enumerate(self.van):
            q = self.kartta[j]
            if peili and q:
                q = q.replace("Left", "#").replace("Right", "Left").replace("#", "Right")
            R[j] = (R[v] if v >= 0 else np.eye(3)) if q is None else PEILI @ K[q][t] @ PEILI if peili else K[q][t]
            X[j] = self.p[j] if v < 0 else X[v] + R[v] @ (self.p[j] - self.p[v])
        if self.loppu:
            return self.loppu(np.array(R), X)
        u = np.zeros_like(self.V0)
        for j, i in enumerate(self.on):
            u[i] += self.W[i, j][:, None] * ((self.V0[i] - self.p[j]) @ R[j].T + X[j])
        return u


def vanha():
    """Entiset porot (tunturi.Tokka): mitat kuten siellä, sorkat korkeudella 0."""
    import poro_liike as PL
    ka = np.array([PL.P["V"][..., 0].mean(), PL.P["V"][..., 1].mean(), PL.V0[:, 2].min()]) / np.array([43, 43, 1.0])
    ka[2] /= 43
    V0, p = PL.V0 / 43 - ka, PL.paa / 43 - ka
    vas = np.sign(p[PL.ix("F_L_hip")][0]) > 0                                       # mallin L-puoli on x > 0; koira katsoo -y:hyn, joten sen vasen puoli on x > 0
    P_ = {"L": "Left", "R": "Right"} if vas else {"L": "Right", "R": "Left"}
    kartta = []
    for q in PL.pn:
        k = None
        for a, b in (("root", "Spine"), ("F_spine", "Spine1"), ("B_spine", "Hips"), ("neck01", "Spine1"), ("neck02", "Neck"), ("neck03", "Neck"), ("neck04", "Head"), ("tail", "Tail")):
            k = b if q.startswith(a) else k
        m = re.match(r"([FB])_([LR])_(hip|knee|ankle|toe)", q)
        if m:
            k = P_[m[2]] + (("F2" if m[1] == "F" else "B2") if m[3] == "hip" else "Hand" if m[1] == "F" else "Foot")
        kartta.append(k)
    s = [np.flatnonzero((np.sign(V0[:, 0]) == a) & ((V0[:, 1] < .3) == etu) & (V0[:, 2] < .07)) for etu in (True, False) for a in (1, -1)]
    r = Runko(V0, p, PL.van, PL.W, kartta, s)
    r.kav = np.where((V0[:, 2] > 1.52) & (np.abs(V0[:, 0]) > .03), 1, .88)                    # solakammaksi niin kuin seisova poro (tunturi.Tokka)
    return r


def paaporo():
    import poro_liike as PL
    m = PL.Malli()
    N = dict(Hips="Hips", Spine="Spine", Chest="Spine1", Neck="Neck", Head="Head", Tail1="Tail")
    for p in ("Left", "Right"):
        N.update({f"Front{p}UpperLeg": p + "Arm", f"Front{p}LowerLeg": p + "ForeArm", f"Front{p}Foot": p + "Hand", f"Front{p}Toes": p + "Hand",
                  f"Hind{p}UpperLeg": p + "UpLeg", f"Hind{p}LowerLeg": p + "Leg", f"Hind{p}Foot": p + "Foot", f"Hind{p}Toes": p + "Foot"})
    def loppu(R, X):
        return m.verkko((np.stack([R[j] if v < 0 else R[v].T @ R[j] for j, v in enumerate(m.van)]), X[0]))
    r = Runko(m.V0, m.p, m.van, m.W, [N.get(q) for q in m.luut], m.sorkka, loppu)
    r.m = m
    return r


def jakso(r, nimi, peili=False):
    """Yksi jakso porolla: verkot omassa suunnassaan (sorkat maassa), sorkkien paikat ja kosketus, ilmalennon vauhti ja tallenteen suunta."""
    tal, t0, t1 = JAKSOT[nimi]
    ni, _, X, a = koira(tal)
    K, i = kaannot(tal), np.arange(round(t0 * FPS), min(round(t1 * FPS) + 1, len(X)))
    V = np.array([r.verkko(K, t, peili) for t in i])
    V[..., 0] *= getattr(r, "kav", 1)
    j = [ni.index(q) for q in TASSUT]
    if peili:
        j = [j[1], j[0], j[3], j[2]]
    zp = X[:, j, 2] - np.percentile(X[:, j, 2], 4, axis=0)
    vp = np.linalg.norm(np.gradient(X[:, j, :2], axis=0), axis=2) * FPS
    w = ((1 - _s(zp, .015, .05)) * (1 - _s(vp, .5, 1.6)))[i]                                # maassa: matalalla ja paikallaan
    S = np.stack([V[:, s].mean(1)[:, :2] for s in r.sorkka], 1)
    ala = np.stack([V[:, s, 2].min(1) for s in r.sorkka], 1)
    z = (w * -ala).sum(1) / np.maximum(w.sum(1), 1e-9)                                      # korkeus: maassa olevat sorkat pintaan, ilmassa koiran oma lentorata
    ilma = (KOKO * (X[i, 0, 2] - X[i, 0, 2].mean()))
    maassa = w.sum(1) > .35
    k = np.arange(len(i))
    z = np.where(maassa, z, ilma + np.interp(k, k[maassa], (z - ilma)[maassa]))
    z = np.convolve(np.pad(z, 3, "edge"), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), "valid")
    V[..., 2] += z[:, None]
    vf = np.gradient(X[:, 0, :2], axis=0)[i] * FPS * KOKO
    vf = np.einsum("nab,nb->na", Rz(-a[i])[:, :2, :2], vf)
    su = a[i] - a[i[0]]
    if peili:
        vf[:, 0] *= -1
        su = -su
    return dict(V=V.astype(np.float32), S=S, w=w, vf=vf, su=su)


def _kierros(q):
    """Laukan jakso, joka jatkuu alkuun samasta vaiheesta: sauma kohtaan, jossa asennot ovat lähimpänä, ja 0,1 s:n sulautus."""
    V, n, m = q["V"], len(q["V"]), 6
    A = V[:, ::7].reshape(n, -1)
    par = [(np.linalg.norm(A[b:b + m] - A[a_:a_ + m]) , a_, b) for a_ in range(0, 28) for b in range(max(a_ + 50, n - 40), n - m)]
    e, a_, b = min(par)
    out = {}
    for k in ("V", "S", "w", "vf"):
        x = np.asarray(q[k], float)
        y = x[a_:b].copy()
        u = ((np.arange(m) + 1) / (m + 1)).reshape(-1, *[1] * (x.ndim - 1))
        y[:m] = x[b:b + m] * (1 - u) + x[a_:a_ + m] * u                                     # loppu jatkuu alkuun
        out[k] = y.astype(np.float32)
    out["su"] = np.zeros(b - a_)
    print(f"   kierros {(b - a_) / FPS:.2f} s, sauman ero {e / math.sqrt(m * A.shape[1] / 3) * 100:.1f} cm")
    return out


def _liitos(a, b, alku, m):
    """Kaksi tallennetta peräkkäin: b alkaa jo, kun a:n etujalat laskeutuvat, joten väliin ei jää pysähdystä."""
    out, u = {}, _s((np.arange(m) + 1) / (m + 1), 0, 1)
    for k in ("V", "S", "w", "vf", "su"):
        x, y = np.asarray(a[k], float), np.asarray(b[k], float)[alku:]
        if k == "su":
            y = y - y[0] + x[-m]
        q = u.reshape(-1, *[1] * (x.ndim - 1))
        out[k] = np.concatenate([x[:-m], x[-m:] * (1 - q) + y[:m] * q, y[m:]]).astype(np.float32)
    return out


class Liike:
    """Yhden poron liike hetkestä 0 (s): jaksot peräkkäin ja lopuksi laukka niin pitkään kuin tarvitaan. lisa(t) = ohjaus (rad): kääntyy tallennetta enemmän tai vähemmän, tukisorkan varassa."""
    def __init__(self, data, malli, alku, kierros, vaihe=None):
        self.d = lambda k, a: data[f"{malli}_{k}_{a}"]
        self.a, self.k = alku, kierros
        self.nk = len(self.d(kierros, "su"))
        self.na = len(self.d(alku, "su")) if alku else 0
        self.SU = 7                                                                        # sulautuksen pituus ruutuina
        if alku and vaihe is None:                                                          # laukka jatkuu siitä vaiheesta, johon alku päättyi
            A, B = self.d(alku, "V")[-self.SU:, ::7], self.d(kierros, "V")[:, ::7]
            vaihe = min(range(self.nk), key=lambda j: float(np.linalg.norm(A - B[(j + np.arange(self.SU)) % self.nk]))) - (self.na - self.SU)
        self.vaihe = vaihe or 0

    def _painot(self, f):
        w = float(_s(f, self.na - self.SU, self.na - 1)) if self.na else 1.0
        return w

    def _ota(self, a, f):
        """Arvo ruudulla f (murtoluku)."""
        def n(k, f, kiertaa):
            x, i = self.d(k, a), int(math.floor(f))
            m = len(x)
            i0, i1 = (i % m, (i + 1) % m) if kiertaa else (min(max(i, 0), m - 1), min(max(i + 1, 0), m - 1))
            return x[i0] + (x[i1].astype(float) - x[i0]) * (f - i)
        w = self._painot(f)
        o = 0
        if w < 1:
            o = o + (1 - w) * n(self.a, f, False)
        if w > 0:
            o = o + w * n(self.k, f + self.vaihe, True)
        return o

    def verkko(self, t):
        return self._ota("V", t * FPS)

    def suunta(self, t):
        return float(np.interp(t * FPS, np.arange(self.na), self.d(self.a, "su"))) if self.na else 0.0

    def ohjattu(self, koko):
        """Laukka ruuduittain laumalle (lauma.juokse): kehon vauhti omassa suunnassaan ja piste, jonka varassa se kääntyy."""
        S, w, vf = (np.roll(self.d(self.k, a), -self.vaihe, 0) * k for a, k in (("S", koko), ("w", 1), ("vf", koko)))
        dS, W, e = (np.roll(S, -1, 0) - np.roll(S, 1, 0)) / 2 * FPS, w.sum(1), .25
        il = e * np.clip(1 - W, 0, 1)
        n = (W + il)[:, None]
        q = np.concatenate([((w[..., None] * -dS).sum(1) + il[:, None] * vf) / n, (w[..., None] * S).sum(1) / n], 1)
        return .1 * np.roll(q, 2, 0) + .2 * np.roll(q, 1, 0) + .4 * q + .2 * np.roll(q, -1, 0) + .1 * np.roll(q, -2, 0)

    def rata(self, X0, A0, lisa, koko, kesto, dt=1 / FPS):
        """Paikka, suunta ja vauhti: keho kulkee maassa olevien sorkkien varassa."""
        n = int(math.ceil(max(kesto, .1) / dt)) + 2
        t = np.arange(n) * dt
        A = A0 + np.array([self.suunta(x) for x in t]) + np.array([lisa(x) for x in t])
        S, w, vf = (np.array([self._ota(k, x * FPS) for x in t]) for k in ("S", "w", "vf"))
        P = np.einsum("nab,nkb->nka", Rz(A)[:, :2, :2], S * koko)
        v = -np.gradient(P, dt, axis=0)
        e = .25
        V = ((w[..., None] * v).sum(1) + e * np.einsum("nab,nb->na", Rz(A)[:, :2, :2], vf * koko) * np.clip(1 - w.sum(1) / 1.0, .0, 1)[:, None]) / np.maximum(w.sum(1) + e * np.clip(1 - w.sum(1), 0, 1), 1e-3)[:, None]
        V = np.stack([np.convolve(np.pad(V[:, k], 2, "edge"), [.1, .2, .4, .2, .1], "valid") for k in (0, 1)], 1)
        X = np.asarray(X0, float) + np.vstack([[0, 0], np.cumsum((V[1:] + V[:-1]) / 2 * dt, 0)])
        return t, X, A, np.hypot(*V.T)


@lru_cache(None)
def data():
    z = np.load(D / "juoksu.npz")
    return {k: z[k] for k in z.files}


def tee():
    out = {}
    for m, r in (("vanha", vanha()), ("paa", paaporo())):
        jo = {}
        for n in JAKSOT:
            for pe in ((False, True) if n not in KIERROT or m == "vanha" else (False,)):
                q = jakso(r, n, pe)
                if n in KIERROT:
                    q = _kierros(q)
                v = np.hypot(*q["vf"].T)
                print(m, n, "peilattuna" if pe else "", f"{len(q['su']) / FPS:.2f} s, vauhti {v.min():.1f}-{v.max():.1f} m/s, kääntyy {math.degrees(q['su'][-1]):.0f} astetta, matalin kohta {100 * q['V'][..., 2].min(1).min():.0f}..{100 * q['V'][..., 2].min(1).max():.0f} cm")
                jo[n, pe] = q
                for k, x in q.items():
                    out[f"{m}_{n}{'P' if pe else ''}_{k}"] = np.asarray(x, np.float32)
        for n, (a, b, alku, ma) in LIITOS.items():
            for pe in (False, True):
                for k, x in _liitos(jo[a, pe], jo[b, pe], alku, ma).items():
                    out[f"{m}_{n}{'P' if pe else ''}_{k}"] = x
    np.savez(D / "juoksu.npz", **out)


if __name__ == "__main__":
    tee()
