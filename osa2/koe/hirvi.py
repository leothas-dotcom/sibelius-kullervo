"""Hirvilehmä (kohtaus 5, 2:10-2:18): seisoo kuusten välissä ja katsoo häntä. Lähtökohta on I osan mitattu poron keho (build/elokuva/porot/poro.npz, lähde docs/VISIO.md:n kiitoksissa), joka muotoillaan hirven mittoihin:
sarvet pois, pitkä pää ja riippuva turpa, säkäkyttyrä, pitkät jalat, lyhyt häntä, isot korvat, leukaparta. Säkäkorkeus 1,85 m. Hirvi seisoo koko ajan paikallaan: vain pää kääntyy.
hirvi(kaanto) -> kärjet (m, x sivulle, -y eteenpäin, z ylös, sorkat z = 0), kolmiot, vari (0 tumma karva .. 1 vaaleat sääret). Katselu ilman Blenderiä: python osa2/koe/hirvi.py ulos.jpg"""
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]
SAKA = 1.85


def S(x, a, b): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def _korva(p, puoli, F0):
    """Lehden muotoinen, vähän kuperaksi taittuva korva: pituus 12, leveys 2,4 (poron mitoissa)."""
    t = np.linspace(0, 1, 9); lev = 2.4 * np.sin(np.pi * np.clip(t, .04, .985) ** .72) ** .8 + .25; suunta = np.array([puoli * .80, .28, .62]); suunta /= np.linalg.norm(suunta); sivu = np.cross(suunta, [0, 1.0, 0]); sivu /= np.linalg.norm(sivu); taus = np.cross(sivu, suunta)
    V = []
    for k, w in zip(t, lev):
        for a in np.linspace(-1, 1, 5): V.append(p + suunta * 12 * k + sivu * w * a + taus * (.9 * (a * a - 1) * (1 - .5 * k)) * np.sign(taus[1] or 1))
    i = np.arange(8)[:, None] * 5 + np.arange(4)[None]; a, b, c, d = (i + F0).ravel(), (i + 1 + F0).ravel(), (i + 6 + F0).ravel(), (i + 5 + F0).ravel(); return np.array(V), np.r_[np.c_[a, b, c], np.c_[a, c, d]]


def hirvi(kaanto=22.0):
    d = np.load(J / "build/elokuva/porot/poro.npz"); V, F = d["V"][0].astype(float), d["F"].astype(int)
    F = F[(V[F][:, :, 2] < 60.5).all(1)]; kay = np.unique(F); uusi = np.full(len(V), -1); uusi[kay] = np.arange(len(kay)); V, F = V[kay], uusi[F]            # sarvet pois
    x, y, z = V.T.copy(); paa = V[(y < -8) & (z > 52)]; tyvi = np.array([np.abs(paa[:, 0]).max() * .62, paa[:, 1].max() + 1.0, paa[:, 2].max() - 1.2])
    y = np.where(y > 44, 44 + (y - 44) * .35, y)                                           # lyhyt häntä
    turpa = np.clip(-13 - y, 0, None); y = y - .55 * turpa; z = z - .34 * turpa            # pitkä pää, riippuva turpa
    z = z - .22 * np.clip(2 - y, 0, 40); lisa = -.22 * np.clip(2 - tyvi[1], 0, 40)         # pää matalammalla kuin porolla
    z = z + 7.5 * np.exp(-((y - 6) / 8.5) ** 2) * S(z, 34, 50)                             # säkäkyttyrä
    rinta = (np.abs(x) < 2.2) & (z > 12); z = np.where(rinta, np.maximum(z, 24 + (z - 24) * .35) + 24 * .62, np.where(z < 24, z * 1.62, z + 24 * .62)); lisa += 24 * .62      # pitkät jalat; rinnan alle ei jää piikkiä
    pk = S(turpa, 4, 9); ky = z[turpa > 4].mean() if (turpa > 4).any() else 0; x = x * (1 + .42 * pk); z = z + (z - ky) * .30 * pk - .9 * pk      # leveä, riippuva turpa
    V = np.c_[x, y, z]; n = len(V); tyvi[2] += lisa
    for p in (1, -1): v, f = _korva(tyvi * [p, 1, 1], p, len(V)); V, F = np.r_[V, v], np.r_[F, f]
    th = np.radians(kaanto) * S(-V[:, 1], 2, 17); c, s = np.cos(th), np.sin(th); y0 = -2.0; X, Y = V[:, 0], V[:, 1] - y0; V = np.c_[X * c - Y * s, X * s + Y * c + y0, V[:, 2]]      # pää kääntyy häntä kohti
    saka = V[(np.abs(V[:, 1] - 6) < 5)][:, 2].max(); k = SAKA / (saka - V[:, 2].min()); V = (V - [0, 10, V[:, 2].min()]) * k
    return V, F, 1 - S(V[:, 2], .55, .95)


def piirra(V, F, atsi, koko=(620, 620), tausta=(150, 175, 170), vari=None):
    """Yksinkertainen varjostettu kuva suoraan kolmioista (kaukaisin ensin)."""
    import cv2
    a = np.radians(atsi); R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); W = V @ R.T; m = koko[1] / 2.7; P = np.c_[W[:, 0] * m + koko[0] / 2, koko[1] - 40 - W[:, 2] * m]; N = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N *= -np.sign(N[:, 1:2]); va = np.clip(N @ np.array([-.45, -.55, .70]), 0, 1) * .8 + .25
    I = np.full((koko[1], koko[0], 3), tausta, np.uint8); va_ = np.zeros(len(F)) if vari is None else vari[F].mean(1)
    for i in np.argsort(-W[F][:, :, 1].mean(1)): q = np.array([34, 48, 66]) * (1 - va_[i]) + np.array([120, 138, 150]) * va_[i]; cv2.fillConvexPoly(I, np.round(P[F[i]] * 8).astype(int), tuple(float(b) for b in np.clip(q * va[i] * 1.5, 0, 255)), cv2.LINE_AA, 3)
    return I


if __name__ == "__main__":
    import cv2
    V, F, c = hirvi(); print("hirvi:", len(V), "kärkeä, korkeus", V[:, 2].max().round(2), "pituus", np.ptp(V[:, 1]).round(2)); cv2.imwrite(sys.argv[1], np.hstack([piirra(V, F, a, vari=c) for a in (90, 60, 25, 0)]))
