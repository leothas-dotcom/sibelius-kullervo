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


if __name__ == "__main__":
    out = {}
    for n, nimi, k in (("laukka", "Gallop", .8), ("kavely", "Walk", 1.0), ("laidun", "Eating", 1.15)):
        V, v = siirra(nimi, kaula=k)
        out[n], out[n + "_v"] = V, v / 40.0                             # metriä mallin puoliruutua kohti, sama mitta kuin tunturi.Tokka
        print(n, V.shape, "tukijalan vauhti %.3f m / näyte" % (v / 40))
    np.savez_compressed(D / "poro_liike.npz", **out)
