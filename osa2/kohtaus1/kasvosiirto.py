"""Kasvopisteet Kullervon lihaksiksi (kutsutaan tiedostosta kasvokirjasto.py; vuoden 1950 filmi ei ole enää käytössä). Joka ruudusta poistetaan pään asento, ja noin 95 pisteen siirtymä neutraalista ratkaistaan hänen kasvolihastensa summaksi. Myös katse ja pään liike luetaan filmistä: mitään ilmettä ei koodata.
.venv/Scripts/python.exe osa2/kohtaus1/kasvosiirto.py  -> build/osa2/mocap/lihakset.npz"""
import math
import pathlib
import sys

import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(J / "elokuva")); MO = J / "build/osa2/mocap"; K0 = J / "build/osa2/kasvo0"
VAKAA = [10, 151, 9, 8, 168, 6, 197, 195, 5, 127, 356, 234, 454, 103, 332, 162, 389, 21, 251, 33, 263, 133, 362]
KULMAT = [70, 63, 105, 66, 107, 336, 296, 334, 293, 300, 46, 53, 52, 65, 55, 285, 295, 282, 283, 276]
LUOMET = [160, 159, 158, 153, 145, 144, 161, 163, 246, 7, 157, 154, 387, 386, 385, 380, 374, 373, 388, 390, 466, 249, 384, 381]
SUU = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
MUUT = [50, 280, 205, 425, 117, 346, 152, 148, 377, 176, 400, 199]
PISTEET = KULMAT + LUOMET + SUU + MUUT; PAINO = np.array([1.6] * len(KULMAT) + [3.0] * len(LUOMET) + [1.6] * len(SUU) + [.6] * len(MUUT))
# lihakset pareittain: vasen ja oikea yhdessä, jolloin yksittäisen pisteen virhe ei väännä kasvoja
YKSIKOT = {"luomi_kiinni": ["eye-left-closure", "eye-right-closure"], "luomi_auki": ["eye-left-opened-up", "eye-right-opened-up"], "siristys": ["eye-left-slit", "eye-right-slit"], "kulma_alas": ["eyebrows-left-down", "eyebrows-right-down"], "kulma_ylos": ["eyebrows-left-up", "eyebrows-right-up"], "kulma_sisa": ["eyebrows-left-inner-up", "eyebrows-right-inner-up"], "kulma_ulko": ["eyebrows-left-extern-up", "eyebrows-right-extern-up"],
           "suu_auki": ["mouth-open"], "suupielet": ["mouth-corner-puller"], "suu_alas": ["mouth-depression"], "suu_raollaan": ["mouth-parling"], "huulet_yhteen": ["mouth-compression"], "huulet_eteen": ["mouth-pursing"], "suu_leveaksi": ["mouth-retraction"], "ylahuuli": ["mouth-upward-retraction"], "suu_ylos": ["mouth-elevation"]}
# pätkä: neutraali hetki samasta kuvakulmasta, käytetty alue
EI = dict(hymy=("suu_ylos", "huulet_yhteen", "ylahuuli", "suu_alas", "suu_raollaan"))                    # nämä lihakset tekevät lapselle aikuisen poimut: hymy ratkaistaan suupielillä ja silmillä
PATKAT = dict(hammastys=(181.95, (182.0, 187.0)), suru=(602.05, (601.5, 606.15)), hymy=(412.75, (412.30, 414.50)))


def kohdista(A, B):
    a, b = A.mean(0), B.mean(0); U, S, V = np.linalg.svd((B - b).T @ (A - a)); d = np.diag([1, 1, np.sign(np.linalg.det(U @ V))]); R = U @ d @ V; s = np.trace(np.diag(S) @ d) / ((A - a) ** 2).sum(); return s, R, b - s * R @ a


def ratkaise(G, h, w, kerrat=500):
    a = 1 / np.linalg.eigvalsh(G)[-1]; y, v, t = w.copy(), w.copy(), 1.0
    for _ in range(kerrat): u = np.clip(y - a * (G @ y - h), 0, 1.1); t2 = (1 + math.sqrt(1 + 4 * t * t)) / 2; y = u + (t - 1) / t2 * (u - v); v, t = u, t2
    return v


def tasoita(X, s=1.1):
    g = np.exp(-.5 * (np.arange(-4, 5) / s) ** 2); g /= g.sum(); return np.apply_along_axis(lambda x: np.convolve(np.pad(x, 4, mode="edge"), g, "valid"), 0, X)


def laske():
    import keho as K, poika8_muoto                                                         # noqa: F401  (rekisteröi pojan mitat)
    m = np.load(K0 / "verkko.npz"); q = np.load(MO / "poika.npz"); uv, no, w = m["uv"], m["no"], m["w"]; L = q["L"][0][:468, :2]; nak = np.einsum("ij,ij->i", no, m["kam"] - w) > 0; px = np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    vi = np.array([int(np.argmin(np.hypot(*(px - l).T) + 9 * ~nak + .002 * np.maximum(uv[:, 2] - uv[nak, 2].min(), 0))) for l in L]); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); vl = K.lue_keho("lapsi")["v"][:K.VARTALO_N] @ C.T; po = m["pohja"][vi]; pohja = np.array([int(np.argmin(((vl - p) ** 2).sum(1))) for p in po]); print("vastaavuus runkoverkkoon, suurin ero mm", (np.sqrt(((vl[pohja] - po) ** 2).sum(1)).max() * 1000).round(3))
    v8 = K.lue_keho("poika8")["v"]; lev = np.linalg.norm(v8[pohja[234]] - v8[pohja[454]]); D = {}
    for f in K.KEHO.glob("ilme_*.target"):
        d = np.zeros_like(v8)
        for r in open(f):
            if r[0] != "#" and r.strip(): a = r.split(); d[int(a[0])] = [float(x) * .1 for x in a[1:4]]
        D[f.stem[5:]] = d[pohja[PISTEET]] / lev
    ni = list(YKSIKOT); A = np.stack([sum(D[n] for n in YKSIKOT[k]) for k in ni]); A = np.stack([A[..., 0], -A[..., 1], -A[..., 2]], -1); z = np.array([1, 1, .20]); W = np.sqrt(PAINO)[:, None] * z; A = (A * W).reshape(len(A), -1).T; G = A.T @ A; tau = np.median(np.diag(G)); reg = np.array([.02 if k.startswith("luomi") else .05 for k in ni]); G0 = G + np.diag(reg * tau * 4); ulos = dict(pohja=pohja, nimet=np.array(ni))
    for p, (t0, (ta, tb)) in PATKAT.items():
        f = np.load(MO / f"{p}.npz"); t = f["t"]; P = f["L"] * [640, 480, 640]; k = (t >= ta - .1) & (t <= tb + .1); ref = np.median(P[np.abs(t - t0) < .09], 0); le = np.linalg.norm(ref[234] - ref[454]); Q, kul, kat = [], [], []; e = lambda x, a, b, i: ((x[i] - (x[a] + x[b]) / 2) / np.linalg.norm(x[a] - x[b]))[:2]
        for x in P[k]:
            s, R, tr = kohdista(x[VAKAA], ref[VAKAA]); y = s * (R @ x.T).T + tr; Q.append((y[:468] - ref[:468])[PISTEET] / le); R = R.T; kul.append([math.degrees(math.asin(np.clip(-R[1, 2], -1, 1))), math.degrees(math.atan2(R[0, 2], R[2, 2])), math.degrees(math.atan2(R[1, 0], R[1, 1]))]); kat.append(((e(y, 33, 133, 468) + e(y, 362, 263, 473)) / 2 - (e(ref, 33, 133, 468) + e(ref, 362, 263, 473)) / 2) * 105)
        est = np.array([k_ not in EI.get(p, ()) for k_ in ni]); Q, kul, kat = tasoita(np.array(Q)), tasoita(np.array(kul), 1.6), tasoita(np.array(kat), .7); X = []; ww = np.zeros(len(ni)); vi_ = []
        for d in Q: d = (d * W).ravel(); Ae = A * est; ww = ratkaise(Ae.T @ Ae + np.diag(reg * tau * 4) + .12 * tau * np.eye(len(ni)), Ae.T @ d + .12 * tau * ww, ww); X.append(ww); vi_.append(1 - ((A @ ww - d) ** 2).sum() / ((d ** 2).sum() + 1e-9))
        X = np.array(X); ulos.update({f"{p}_t": t[k], f"{p}_w": X.astype(np.float32), f"{p}_kul": kul.astype(np.float32), f"{p}_kat": kat.astype(np.float32)}); print("##", p, len(X), "selitetty", round(float(np.median(vi_)), 2), "pää (nyökkäys, kääntö, kallistus)", kul[::max(1, len(X) // 6)].round(0).tolist(), "katse", kat[::max(1, len(X) // 6)].round(0).tolist())
        for i in np.argsort(-X.max(0))[:9]: print("   ", f"{ni[i]:14s}", " ".join(f"{v:.2f}" for v in X[::max(1, len(X) // 11), i]))
    np.savez_compressed(MO / "lihakset.npz", **ulos)


if __name__ == "__main__": laske()
