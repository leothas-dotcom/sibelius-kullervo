"""Filmin kasvot Kullervon kasvoille. Joka ruudusta pään asento poistetaan, ja noin 95 pisteen siirtymä neutraalista ratkaistaan hänen kasvolihastensa summaksi (ei-negatiivinen pienin neliösumma).
.venv/Scripts/python.exe osa2/kohtaus1/kasvosiirto.py  -> mocap/lihakset.npz (vaatii mocap/<pätkä>.npz ja k1/kasvo0/verkko.npz + pojan maamerkit poika.npz)"""
import math
import pathlib
import sys

import numpy as np

MO = pathlib.Path(__file__).resolve().parents[2] / "build/osa2/mocap"; K0 = pathlib.Path(__file__).resolve().parents[2] / "build/osa2/kasvo0"
VAKAA = [10, 151, 9, 8, 168, 6, 197, 195, 5, 127, 356, 234, 454, 103, 332, 162, 389, 21, 251]
KULMAT = [70, 63, 105, 66, 107, 336, 296, 334, 293, 300, 46, 53, 52, 65, 55, 285, 295, 282, 283, 276]
LUOMET = [33, 160, 159, 158, 133, 153, 145, 144, 161, 163, 246, 7, 157, 154, 263, 387, 386, 385, 362, 380, 374, 373, 388, 390, 466, 249, 384, 381]
SUU = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
MUUT = [50, 280, 205, 425, 117, 346, 48, 278, 64, 294, 98, 327, 152, 148, 377, 176, 400, 199]
PISTEET = KULMAT + LUOMET + SUU + MUUT; PAINO = np.array([1.2] * len(KULMAT) + [2.0] * len(LUOMET) + [1.5] * len(SUU) + [.7] * len(MUUT))
# pätkä: neutraali hetki filmissä, käytetty alue
PATKAT = dict(hammastys=(181.95, (182.0, 187.0)), ilo=(800.75, (800.55, 802.75)), suru=(601.7, (600.9, 606.2)), lampo=(None, (780.6, 785.4)))


def kohdista(A, B):
    """Samankaltaisuusmuunnos A -> B (n, 3): palauttaa s, R, t."""
    a, b = A.mean(0), B.mean(0); U, S, V = np.linalg.svd((B - b).T @ (A - a)); d = np.diag([1, 1, np.sign(np.linalg.det(U @ V))]); R = U @ d @ V; s = np.trace(np.diag(S) @ d) / ((A - a) ** 2).sum(); return s, R, b - s * R @ a


def ratkaise(G, h, w, kerrat=400):
    """min w'Gw/2 - h'w, 0 <= w <= 1,2."""
    a = 1 / np.linalg.eigvalsh(G)[-1]; y, v, t = w.copy(), w.copy(), 1.0
    for _ in range(kerrat):
        u = np.clip(y - a * (G @ y - h), 0, 1.2); t2 = (1 + math.sqrt(1 + 4 * t * t)) / 2; y = u + (t - 1) / t2 * (u - v); v, t = u, t2
    return v


def laske():
    m = np.load(K0 / "verkko.npz"); q = np.load(MO / "poika.npz"); uv, no, w = m["uv"], m["no"], m["w"]; L = q["L"][0][:, :2]; nak = np.einsum("ij,ij->i", no, m["kam"] - w) > 0
    px = np.stack([uv[:, 0], 1 - uv[:, 1]], 1); idx = np.array([int(np.argmin(np.hypot(*(px - l).T) + 9 * ~nak + .002 * np.maximum(uv[:, 2] - uv[nak, 2].min(), 0))) for l in L[:468]]); print("vastaavuuden etäisyys (kuvan leveydestä): mediaani", np.median(np.hypot(*(px[idx] - L[:468]).T)).round(4), "suurin", np.hypot(*(px[idx] - L[:468]).T).max().round(4))
    lev = np.linalg.norm(w[idx[234]] - w[idx[454]]); D = m["D"][:, idx[PISTEET]] / lev; A = np.stack([D[..., 0], -D[..., 2], D[..., 1]], -1); z = np.array([1, 1, .25]); W = np.sqrt(PAINO)[:, None] * z; A = (A * W).reshape(len(A), -1).T
    ni = [str(x) for x in m["nimet"]]; reg = np.array([.010 if ("closure" in n or "slit" in n) else .02 for n in ni]); pois = np.array([n.startswith("neck") for n in ni]); A[:, pois] = 0; ulos = dict(idx=idx, nimet=np.array(ni))
    for p, (t0, (ta, tb)) in PATKAT.items():
        f = np.load(MO / f"{p}.npz"); t = f["t"]; P = f["L"][:, :468] * [640, 480, 640]; k = (t >= ta - .1) & (t <= tb + .1)
        if t0 is None: ref = np.median(P[k], 0)
        else: j = np.abs(t - t0) < .07; ref = np.median(P[j], 0)
        le = np.linalg.norm(ref[234] - ref[454]); Q = []; kul = []
        for x in P[k]:
            s, R, tr = kohdista(x[VAKAA], ref[VAKAA]); Q.append((s * (R @ x.T).T + tr - ref)[PISTEET] / le); R = R.T; kul.append([math.degrees(math.asin(np.clip(-R[1, 2], -1, 1))), math.degrees(math.atan2(R[0, 2], R[2, 2])), math.degrees(math.atan2(R[1, 0], R[1, 1]))])
        Q = np.array(Q); g = np.exp(-.5 * (np.arange(-3, 4) / 1.1) ** 2); g /= g.sum(); Q = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3, mode="edge"), g, "valid"), 0, Q); kul = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3, mode="edge"), g, "valid"), 0, np.array(kul))
        G = A.T @ A; tau = np.median(np.diag(G)[~pois]); G0 = G + np.diag(reg * tau * 4 + 1e-9); w = np.zeros(len(ni)); X = []; virhe = []
        for d in Q:
            d = (d * W).ravel(); w = ratkaise(G0 + .15 * tau * np.eye(len(ni)), A.T @ d + .15 * tau * w, w); X.append(w); virhe.append(1 - ((A @ w - d) ** 2).sum() / ((d ** 2).sum() + 1e-9))
        X = np.array(X); ulos.update({f"{p}_t": t[k], f"{p}_w": X.astype(np.float32), f"{p}_kul": kul.astype(np.float32)}); o = np.argsort(-X.max(0))[:9]; print("##", p, len(X), "selitetty osuus liikkeestä", round(float(np.median(virhe)), 2), "pään kulmat", kul.min(0).round(0), kul.max(0).round(0)); [print("   ", ni[i], " ".join(f"{v:.2f}" for v in X[::max(1, len(X) // 10), i])) for i in o]
    np.savez_compressed(MO / "lihakset.npz", **ulos)


_d = {}


def _pat(p, t):
    """Pätkän lihakset ja pään kulmat hetkellä t (filmin aikaa)."""
    d = _d or _d.update(np.load(MO / "lihakset.npz")) or _d; T = d[f"{p}_t"]; i = int(np.clip(np.searchsorted(T, t), 0, len(T) - 1)); return d[f"{p}_w"][i], d[f"{p}_kul"][i]


def _tila(nimi, t):
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
    if nimi == "B":                                                                       # hämmästys, sitten ilo basson aallolla 31,3; hymy jää ja elää
        a, ka = _pat("hammastys", min(187.0, 182.0 + (t - 26.3))); b, kb = _pat("ilo", min(802.6, 800.75 + max(0, t - 31.0) * .95)); l, kl = _pat("lampo", 780.6 + (t - 33.5) % 4.6) if t > 33.5 else (0 * a, 0 * ka); u = s(31.0, 31.6)
        return np.clip(a * (1 - u) + (b + .8 * l * s(33.5, 34.2)) * u, 0, 1.2), ka * (1 - u) * .8 + (kb * .45 + kl * .8) * u
    a, ka = _pat("suru", min(606.1, 601.2 + (t - 48.5))); return a, ka * np.array([.75, .5, .5])


def esitys(nimi):
    """(lihakset(t), paa(t), katse(t)) otokselle: B = hämmästys ja ilo, D = suru."""
    _pat("suru", 0); ni = [str(x) for x in _d["nimet"]]
    def katse(t):
        if nimi == "B": u = min(1, max(0, (t - 26.3) / 11.9)); return np.array([2.6 - 4.6 * u, 7.6, .45])
        u = min(1, max(0, (t - 50.6) / .8)); u = u * u * (3 - 2 * u); return np.array([-6.0, 15.0, .3]) * (1 - u) + np.array([.2, 6.9, 0.0]) * u
    return (lambda t: dict(zip(ni, map(float, _tila(nimi, t)[0])))), (lambda t: _tila(nimi, t)[1]), katse


if __name__ == "__main__": laske()
