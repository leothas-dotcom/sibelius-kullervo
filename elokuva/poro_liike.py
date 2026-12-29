"""Laukka, kävely ja laidunnus poron omalle luustolle -> porot/poro_liike.npz (projektin Pythonilla, poro_keho.py:n ja poro_luut.py:n jälkeen).
Jokaisen jalan luun kääntymä lepoasennosta siirretään sellaisenaan, joten mallien eri mittasuhteet eivät haittaa. Mitat ja akselit kuten poro.npz: pää on -y:ssä."""
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent.parent / "build" / "elokuva" / "porot"
L, P = np.load(D / "luut.npz"), np.load(D / "poro.npz")
pn, van, paa, W, V0 = [str(x) for x in L["p_nimet"]], L["p_vanhempi"], L["p_paa"], L["p_painot"], P["V"][0]
sn = {str(x): i for i, x in enumerate(L["s_nimet"])}
ix = lambda a: next(i for i, x in enumerate(pn) if x.startswith(a))


def Rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def kulmat(nimi, voima=1.0, kaula=1.0):
    """Jokaisen luun kääntymä lepoasennosta sivulta katsottuna (rad) ja rungon nousu (m)."""
    S, S0 = L["s_" + nimi][:, :, 0], L["s_lepo"][:, 0]
    kul = lambda X, a, b: np.unwrap(np.arctan2(X[..., sn[b], 2] - X[..., sn[a], 2], X[..., sn[b], 1] - X[..., sn[a], 1]))
    def ero(a, b):                                                    # luun kääntymä sivulta katsottuna
        q = kul(S, a, b) - kul(S0[None], a, b)
        return (q - 2 * np.pi * np.round(q.mean() / 2 / np.pi)) * voima
    A = {}
    for p in "LR":
        A[f"F_{p}_hip"], A[f"F_{p}_knee"], A[f"F_{p}_ankle"] = ero(f"FrontUpperLeg.{p}", f"FrontLowerLeg.{p}"), ero(f"FrontLowerLeg.{p}", f"IKFrontLeg.{p}"), ero(f"IKFrontLeg.{p}", f"FF.{p}")
        A[f"B_{p}_hip"], A[f"B_{p}_knee"], A[f"B_{p}_ankle"] = ero(f"BackLeg.{p}", f"BackLowerLeg.{p}"), ero(f"BackLowerLeg.{p}", f"IKBackLeg.{p}"), ero(f"IKBackLeg.{p}", f"FFB.{p}")
    vart = ero("Neck1", "Back")
    A["root"], A["F_spine"], A["B_spine"] = vart, ero("Neck1", "Torso"), ero("Torso", "Back")
    ka = ero("Neck1", "Head") * kaula
    for k, w in ((1, .35), (2, .65), (3, 1.0), (4, 1.0)):
        A[f"neck0{k}"] = vart * (1 - w) + ka * w
    return A, (S[:, sn["Torso"], 2] - S0[sn["Torso"], 2]) * (31.0 / 2.0)


def siirra(nimi, voima=1.0, kaula=1.0):
    """Liike poron luille."""
    A, nosto = kulmat(nimi, voima, kaula)
    n = len(nosto)
    ulos = np.zeros((n, *V0.shape), np.float32)
    kav = []
    for t in range(n):
        R, X = [None] * len(pn), np.zeros((len(pn), 3))
        for j, q in enumerate(pn):
            k = next((a for a in A if q.startswith(a)), None)
            v = van[j]
            R[j] = Rx(A[k][t]) if k else (R[v] if v >= 0 else np.eye(3))
            X[j] = paa[j] if v < 0 else X[v] + R[v] @ (paa[j] - paa[v])
            if q.startswith("root"):
                X[j] = paa[j] + [0, 0, nosto[t]]
        ulos[t] = sum(W[:, j:j + 1] * ((V0 - paa[j]) @ R[j].T + X[j]) for j in range(len(pn)) if W[:, j].any())
        kav.append([X[ix(f"{a}_{p}_toe")] for a in "FB" for p in "LR"])
    kav = np.array(kav)
    ulos[..., 2] -= np.percentile(ulos[..., 2].min(1), 20)              # kavio maassa tukivaiheessa
    vy = np.gradient(kav[..., 1], axis=0)
    maassa = kav[..., 2] < np.percentile(kav[..., 2], 25)
    return ulos, float(np.median(vy[maassa]))


_s = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
_kello = lambda x, a, b, c, d: _s(x, a, b) * (1 - _s(x, c, d))


# ---------- pääporon malli ----------

def _kierto(A, B, w):
    """Nivelten kierrot A:sta B:hen, kukin osuudella w."""
    D = np.einsum("nba,nbc->nac", A, B)
    k = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1)
    s = np.linalg.norm(k, axis=1)
    a, k = np.arctan2(s, np.trace(D, axis1=1, axis2=2) - 1) * w, k / np.maximum(s, 1e-9)[:, None]
    K = np.zeros_like(D)
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]
    return A @ (np.eye(3) + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * K @ K)


class Malli:
    """Pääporon valmis malli (Mint, "Caribou"): verkko, painot, luut ja liikkeet numeroina. Asento = (nivelten kierrot, lantion paikka); pää on -y:ssä ja mitat metrejä niin kuin tunturi.Tokassa. Pinta ja väri: paaporo.py."""
    def __init__(self):
        z = np.load(D / "caribou.npz")
        _, i, inv = np.unique(np.round(z["V0"], 5), axis=0, return_index=True, return_inverse=True)            # UV-saumojen kaksoiskärjet yhteen
        self.V0, self.W, self.F, self.UV = z["V0"][i].astype(float), z["W"][i].astype(float), inv.ravel()[z["F"]].astype(np.int32), z["UV"]
        self.luut, self.p, self.van = [str(x) for x in z["luut"]], z["paa"], z["vanh"]
        self.kl = {}
        for k in z.files:
            if k.startswith("R_"):
                R = z[k].astype(float)
                self.kl[k[2:]] = (np.stack([R[:, j] if v < 0 else np.swapaxes(R[:, v], 1, 2) @ R[:, j] for j, v in enumerate(self.van)], 1), z["X_" + k[2:]][:, 0].astype(float))
        x, y, zz = self.V0.T
        kallo = (_s(-y, .43, .55) * _s(zz, .80, .90))[:, None]                                       # kallo on jäykkä: mallin painoissa kuono taipui kaulan mukana (pään osuus vain 0,6) ja silmän iho venyi
        self.W = self.W * (1 - kallo) + np.eye(len(self.luut))[self.luut.index("Head")] * kallo
        self._vartalon_painot()
        self.sorkka = [np.flatnonzero((zz < .05) & (np.sign(x) == a) & ((y < .2) == etu)) for etu in (True, False) for a in (1, -1)]
        self.osa = lambda *n: np.array([float(any(q in l for q in n)) for l in self.luut])
        self.ylavartalo, self.etujalat = self.osa("Spine", "Chest", "Neck", "Head"), self.osa("Front")
        E = np.unique(np.sort(np.concatenate([self.F[:, [0, 1]], self.F[:, [1, 2]], self.F[:, [2, 0]]]), 1), axis=0)
        self.E, self.aste = E, np.bincount(E.ravel(), minlength=len(self.V0))[:, None]
        self.pehmea = np.clip(1 - self.W @ self.osa("Head", "Foot", "Toes"), 0, 1)[:, None]                 # kyljet ja lavat: ryppyjen silitys (delta mush)
        self.ero = self.V0 - self._silita(self.V0)
        self.turpa = int(self.V0[:, 1].argmin())

    def _vartalon_painot(self):
        """Kylki ja vatsa kuuluvat vartaloon: mallin painoissa ne seurasivat reittä, sääriä ja häntää, joten juoksussa kylki painui kuopalle. Jalan luu vaikuttaa vain oman reitensä kohdalla."""
        ix, W, (x, y, z) = self.luut.index, self.W, self.V0.T
        pois = np.zeros(len(W))
        for etu in ("Front", "Hind"):
            for sg, puoli in ((1, "Left"), (-1, "Right")):
                u, l, f, t = (ix(etu + puoli + n) for n in ("UpperLeg", "LowerLeg", "Foot", "Toes"))
                a, b = self.p[u][1:], self.p[l][1:]
                q = np.column_stack([y, z])
                k = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                d = np.linalg.norm(q - a - k[:, None] * (b - a), axis=1)                        # etäisyys reisiluusta sivulta katsottuna
                ylos = _s(z, b[1] + .02, b[1] + .12)                                            # sääri ei vaikuta polven yläpuolelle
                for n in (l, f, t):
                    W[:, u] += W[:, n] * ylos
                    W[:, n] *= 1 - ylos
                g = _s(d, .11, .23) * _s(z, b[1] - .04, b[1] + .04) + (np.sign(x) != sg) * (np.abs(x) > .04)
                g = np.clip(g, 0, 1)
                pois += W[:, u] * g
                W[:, u] *= 1 - g
        for n in ("Tail1", "Tail2", "Tail3"):
            g = 1 - _s(y, .60, .68)
            pois += W[:, ix(n)] * g
            W[:, ix(n)] *= 1 - g
        lan, rin = _s(y, .22, .52), 1 - _s(y, -.08, .20)
        for n, w in (("Hips", lan), ("Chest", rin), ("Spine", 1 - lan - rin)):
            W[:, ix(n)] += pois * np.clip(w, 0, 1)
        self.W = W / W.sum(1, keepdims=True)

    def _silita(self, q, n=22):
        a, b = self.E.T
        for _ in range(n):
            q = .5 * q + .5 * np.stack([np.bincount(a, q[b, k], len(q)) + np.bincount(b, q[a, k], len(q)) for k in range(3)], 1) / self.aste
        return q

    def asento(self, nimi, t):
        """Mallin oma liike hetkellä t (s), 48 näytettä sekunnissa."""
        R, X = self.kl[nimi]
        f = min(max(t * 48, 0), len(R) - 1.001)
        k = int(f)
        return _kierto(R[k], R[k + 1], np.full(len(self.luut), f - k)), X[k] + (X[k + 1] - X[k]) * (f - k)

    def valissa(self, a, b, w):
        """Asento a:n ja b:n välissä nivel kerrallaan; w = luku tai osuus joka luulle."""
        w = np.broadcast_to(np.asarray(w, float), (len(self.luut),))
        return _kierto(a[0], b[0], w), a[1] + (b[1] - a[1]) * w[0]

    def paalle(self, a, nimi, t):
        """Liike asennon a päälle: jokainen nivel kääntyy saman verran kuin liikkeessä sen alusta."""
        (R0, X0), (R, X) = self.asento(nimi, 0), self.asento(nimi, t)
        return a[0] @ np.swapaxes(R0, 1, 2) @ R, a[1] + X - X0

    def verkko(self, a):
        R, X = np.empty((len(self.luut), 3, 3)), np.empty((len(self.luut), 3))
        for j, v in enumerate(self.van):
            R[j], X[j] = (a[0][j], a[1]) if v < 0 else (R[v] @ a[0][j], X[v] + R[v] @ (self.p[j] - self.p[v]))
        M = np.tensordot(self.W, R, (1, 0))
        q = np.einsum("vab,vb->va", M, self.V0) + self.W @ (X - np.einsum("jab,jb->ja", R, self.p))
        return q + self.pehmea * (self._silita(q) + np.einsum("vab,vb->va", M, self.ero) - q)


if __name__ == "__main__":
    out = {}
    for n, nimi, k in (("laukka", "Gallop", .8), ("kavely", "Walk", 1.0), ("laidun", "Eating", 1.15)):
        V, v = siirra(nimi, kaula=k)
        out[n], out[n + "_v"] = V, v / 40.0                             # metriä mallin puoliruutua kohti, sama mitta kuin tunturi.Tokka
        print(n, V.shape, "tukijalan vauhti %.3f m / näyte" % (v / 40))
    np.savez_compressed(D / "poro_liike.npz", **out)
