"""Maalauksen yhteiset apurit: kamera kuvan pisteiksi, piirtojärjestys ja kasvojen läpipiirretyt viivat."""
import cv2
import numpy as np

from maalari import hx, sumea

JARJ = [0, 2, 3, 4, 12, 14, 5, 13, 6, 7, 10, 16, 17, 8, 15, 9, 11]                            # kaukaa lähelle; 12 joutsenet, 14 poikanen, 16 puukko ja tuppi, 17 messinkihela
HAHMO = (8, 9, 10, 11, 16, 17)                                                                # poika: iho, paita, housut, tukka, puukko


def kanta(k):
    p, q = np.array(k[0], float), np.array(k[1], float); f = (q - p) / np.linalg.norm(q - p); o = np.cross(f, [0, 0, 1.0]); o /= np.linalg.norm(o); return p, o, np.cross(o, f), f


def kuvaan(k, X, W, H):
    """Maailman pisteet (n, 3) kuvan pisteiksi (x, y) ja etäisyydeksi."""
    p, o, u, f = kanta(k); d = np.asarray(X, float) - p; z = d @ f; z = np.where(z < .05, np.nan, z); s = float(k[2]) / 36 * W; return np.stack([W / 2 + s * (d @ o) / z, H / 2 - s * (d @ u) / z], -1), z


def kasvoviivat(im, V, sk, E):
    """Läpipiirretyt viivat: luomet, kulmat, nenä ja suu omista pisteistään. V = rivejä (viiva, x, y, leveys)."""
    H, W, _ = im.shape; n = 4; p = np.zeros((H * n, W * n), np.float32)
    for k in np.unique(V[:, 0]):
        q = V[V[:, 0] == k]
        if len(q) < 3: continue
        u = np.linspace(0, 1, len(q)); uu = np.linspace(0, 1, 60); X, Y, L = (np.interp(uu, u, sumea(q[:, c:c + 1].astype(np.float32), .6)[:, 0]) for c in (1, 2, 3)); L = L * np.sin(np.pi * np.clip(uu * .92 + .04, 0, 1)) ** .5
        for a in range(59): cv2.line(p, (int(X[a] * n), int(Y[a] * n)), (int(X[a + 1] * n), int(Y[a + 1] * n)), 1.0, max(1, int(round(L[a] * n))), cv2.LINE_AA)
    p = cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA)[..., None] * .80; return im * (1 - p) + p * hx("#5a3526")
