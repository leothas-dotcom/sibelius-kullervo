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


def siirra(nimi, voima=1.0, kaula=1.0):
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
    n = len(S)
    nosto = (S[:, sn["Torso"], 2] - S0[sn["Torso"], 2]) * (31.0 / 2.0)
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


# ---------- säikähdys ----------
# Niko 29.12.2026: "pikkasen säpsähtää sillä tavalla, että sen etujalat vähän nousee ilmaan, mutta sittenhän se menee takaisin maahan ja sitten kääntyy". Ei loikkaa: valmiin hypyn lento näytti leijumiselta.
# Asennot ovat valmiista animaatioista (Quaternius, CC0): HitReact = pää nykäisee ylös ja paino siirtyy taakse, Gallop_Jumpin alku = etujalat koukkuun ja takajalat ponnistavat, Gallop = laukka. Itse lasketaan vain kääntyminen ja se, että sorkat ovat maassa.

_s = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
_kello = lambda x, a, b, c, d: _s(x, a, b) * (1 - _s(x, c, d))
NOUSU = (.05, .17, .20, .36)                                              # s: etujalat irti, ylhäällä, alaspäin, takaisin maassa
KOUKKU, KALLISTUS = .34, .115                                             # etujalkojen koukistus (osuus kohti hypyn alkua) ja etupään nousu (rad): sorkat käyvät noin 20 cm ilmassa
PONNISTUS, IRTI, LAUKKA = .44, .66, .78                                   # s: toinen painuminen ja ponnistus uuteen suuntaan, takasorkat irtoavat, laukan taulu jatkaa
MATALA = .30                                                              # kuinka paljon etupään noususta jää ponnistukseen
KAANNOS = (.42, .56, .95, 1.35)                                           # kääntymisen kiihdytys, tasainen vauhti ja hidastus: vasta, kun etujalat ovat käyneet maassa


def Rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _vali(A, B, u):
    """Kierto A:sta B:hen osuudella u."""
    D_ = A.T @ B
    k = np.array([D_[2, 1] - D_[1, 2], D_[0, 2] - D_[2, 0], D_[1, 0] - D_[0, 1]])
    s = np.linalg.norm(k)
    if s < 1e-9:
        return A
    k, a = k / s, np.arctan2(s, np.trace(D_) - 1) * u
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return A @ (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K)


class Luusto:
    """Poron luut metreinä samassa mitassa kuin tunturi.Tokka: verkon asennosta luiden kierrot ja takaisin."""
    def __init__(self, mitta, ka):
        self.V0, self.p, self.W, self.van = V0 / mitta - ka, paa / mitta - ka, W, van
        self.sovita_ = [np.flatnonzero(W[:, j] > .6) if (W[:, j] > .6).sum() > 5 else np.flatnonzero(W[:, j] > .15) for j in range(len(pn))]
        self.jalat = [[ix(f"{a}_{p}_{n}") for n in ("hip", "knee", "ankle", "toe")] for a in "FB" for p in "LR"]
        self.sorkka = [np.flatnonzero((W[:, j[3]] + W[:, j[2]] > .5) & (self.V0[:, 2] < .07)) for j in self.jalat]

    def sovita(self, v):
        R, X = np.tile(np.eye(3), (len(pn), 1, 1)), np.zeros((len(pn), 3))
        for j, q in enumerate(self.sovita_):
            if len(q) < 4:
                j2 = self.van[j]
                R[j], X[j] = (R[j2], X[j2] + R[j2] @ (self.p[j] - self.p[j2])) if j2 >= 0 else (np.eye(3), self.p[j])
                continue
            w = self.W[q, j][:, None]
            a, b = (self.V0[q] * w).sum(0) / w.sum(), (v[q] * w).sum(0) / w.sum()
            U, _, Vt = np.linalg.svd(((self.V0[q] - a) * w).T @ (v[q] - b))
            R[j] = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
            X[j] = b + R[j] @ (self.p[j] - a)
        return R, X

    def verkko(self, R, X):
        return sum(self.W[:, j:j + 1] * ((self.V0 - self.p[j]) @ R[j].T + X[j]) for j in range(len(pn)) if self.W[:, j].any())

    def valissa(self, A, B, w):
        """Asento verkkojen A ja B välissä nivel kerrallaan, joten pää ja jalat pysyvät mitoissaan."""
        (RA, XA), (RB, XB) = self.sovita(A), self.sovita(B)
        R, X = np.zeros_like(RA), np.zeros_like(XA)
        for j in range(len(pn)):
            v = self.van[j]
            R[j], X[j] = (_vali(RA[j], RB[j], w), XA[j] + (XB[j] - XA[j]) * w) if v < 0 else (R[v] @ _vali(RA[v].T @ RA[j], RB[v].T @ RB[j], w), X[v] + R[v] @ (self.p[j] - self.p[v]))
        return self.verkko(R, X) + (A - self.verkko(RA, XA)) * (1 - w) + (B - self.verkko(RB, XB)) * w


class Saikahdys:
    """Yhden poron säikähdys seisovasta asennosta laukkaan: rata(u) = paikka, kulma, vauhti sekä laukan vaihe, pituus ja kaarre; verkko(u) = asento, u = sekunteja säikähdyksestä."""
    def __init__(self, L, klipit, seisoo, laukka, x0, a0, a2, koko, kav, vau, askel, kesto):
        """klipit: (HitReact, Gallop_Jump) verkkoina 48 näytettä sekunnissa; seisoo: verkko, josta lähdetään; laukka(vaihe, pituus, kaarre) = laukan taulu; kav = Tokan kavennus sivusuunnassa; vau = pakenevan vauhti, m/s; askel = laukka-askelen pituus, m."""
        self.L, self.sap, self.hyp, self.seisoo = L, *klipit, seisoo
        dt = .01
        u = self.u = np.arange(0, max(kesto, LAUKKA) + 2 * dt, dt)
        k0, k1, k2, k3 = KAANNOS
        om = _s(u, k0, k1) * (1 - _s(u, k2, k3))
        osa = lambda x: np.r_[0, np.cumsum((x[1:] + x[:-1]) / 2)] * dt
        koko_om = (k1 - k0) / 2 + (k2 - k1) + (k3 - k2) / 2
        om = om * (a2 - a0) / koko_om                                                          # tasainen kulmanopeus: massalla on hitaus
        self.A = a0 + osa(om)
        self.V = 2.3 + (vau - 2.3) * _s(u, IRTI, IRTI + 1.1)                                       # vauhti ponnistuksen jälkeen
        self.g = np.clip(np.sqrt(np.clip(self.V / (askel * koko * 2.9), .4, 1.6)), .60, None)
        ph = osa(self.V / (askel * koko * self.g))
        self.ph = ph - np.interp(LAUKKA, u, ph)
        self.K = np.clip(om / (self.V / (askel * koko * self.g)), -1.3, 1.3)                      # kaarre askelta kohti: tukisorkka pysyy paikallaan, vaikka keho kääntyy
        self.g0 = laukka(0.0, float(np.interp(LAUKKA, u, self.g)), float(np.interp(LAUKKA, u, self.K)))
        n = int(np.searchsorted(u, IRTI))
        taka = np.array([np.mean([v[s].mean(0) for s in L.sorkka[2:]], 0) for v in map(self.verkko, u[:n + 1])]) * [kav * koko, koko, 0]
        X = np.zeros((len(u), 2))
        napa = np.asarray(x0, float) + (Rz(a0) @ taka[0])[:2]
        for i in range(n + 1):                                                                 # takasorkat maassa: keho kulkee niiden varassa
            X[i] = napa - (Rz(self.A[i]) @ taka[i])[:2]
        w = _s(u, IRTI, IRTI + .12)[:, None]
        V = (X[n] - X[n - 4]) / (4 * dt) * (1 - w) + np.stack([np.sin(self.A), -np.cos(self.A)], 1) * self.V[:, None] * w
        for i in range(n + 1, len(u)):
            X[i] = X[i - 1] + (V[i] + V[i - 1]) / 2 * dt
        self.X, self.v = X, np.where(u < IRTI, 0, self.V)

    def rata(self, u):
        f = lambda a: float(np.interp(u, self.u, a))
        return [f(self.X[:, 0]), f(self.X[:, 1])], f(self.A), f(self.v), f(self.ph), f(self.g), f(self.K)

    @staticmethod
    def _nayte(C, t):
        f = min(max(t * 48, 0), len(C) - 1.001)
        return C[int(f)] * (1 - f % 1) + C[int(f) + 1] * (f % 1)

    def _maahan(self, v):
        return v - [0, 0, min(v[s][:, 2].min() for s in self.L.sorkka)]

    def _kallista(self, v, a):
        """Koko eläin kallistuu jäykkänä takasorkkiensa ympäri: a > 0 = etupää nousee."""
        n = np.mean([v[s].mean(0) for s in self.L.sorkka[2:]], 0)
        return (v - n) @ Rx(-a).T + n

    def verkko(self, u):
        k = float(_kello(u, *NOUSU))
        v = self._maahan(self._nayte(self.sap, u))
        if u < .12:
            v = self._maahan(self.L.valissa(self.seisoo, v, float(_s(u, -.02, .12))))
        if k > 0:                                                                              # säpsähdys: etujalat koukistuvat ja käyvät ilmassa, takajalat pysyvät maassa
            v = self._maahan(self._kallista(self.L.valissa(v, self._nayte(self.hyp, .31), KOUKKU * k), KALLISTUS * k))
        w = float(_s(u, PONNISTUS - .06, PONNISTUS + .06))
        if w > 0:                                                                              # ponnistus uuteen suuntaan: hypyn alku ennen kuin takasorkat irtoavat
            h = self._nayte(self.hyp, .20 + max(u - PONNISTUS, 0))
            kh = np.array([h[self.L.sovita_[ix(n)]].mean(0) for n in ("F_L_hip", "F_R_hip", "B_L_hip", "B_R_hip")])
            d = kh[:2].mean(0) - kh[2:].mean(0)
            v = v * (1 - w) + self._maahan(self._kallista(h, -(1 - MATALA) * max(np.arctan2(d[2], -d[1]), 0))) * w
        w = float(_s(u, LAUKKA - .12, LAUKKA))
        return v * (1 - w) + self.g0 * w


if __name__ == "__main__":
    out = {}
    for n, nimi, k in (("laukka", "Gallop", .8), ("kavely", "Walk", 1.0), ("laidun", "Eating", 1.15), ("sapsahdys", "Idle_HitReact_Left", 1.0), ("hyppy", "Gallop_Jump", 1.0)):
        V, v = siirra(nimi, kaula=k)
        out[n], out[n + "_v"] = V, v / 40.0                             # metriä mallin puoliruutua kohti, sama mitta kuin tunturi.Tokka
        print(n, V.shape, "tukijalan vauhti %.3f m / näyte" % (v / 40))
    np.savez_compressed(D / "poro_liike.npz", **out)
