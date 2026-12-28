"""Yksi renderöity kuva (raaka.jpg + ohjeet.npz) öljymaalaukseksi Halosen ja Edelfeltin tapaan: isot vedot taustassa, pienet kasvoissa ja käsissä. maalaa_kuva.py <kansio> <ulos.jpg>"""
import os
import sys
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import maalari as MA
import taulu as T
from maalari import S_, hx, kohina, sumea

# (pituus, leveys, tiheys, sävyvaihtelu, maalin paksuus) 1440 pisteen leveydelle
V = {0: (44, 12, 1.0, .012, .35), 2: (24, 8.5, 1.3, .010, .45), 3: (12, 4, 1.6, .03, .4), 4: (34, 5.0, 1.7, .030, .55), 5: (17, 6.5, 1.8, .045, .85), 6: (22, 6.0, 2.2, .040, .90), 7: (12, 4.2, 2.8, .040, .80), 13: (13, 2.6, 2.8, .045, .60), 8: (5, 1.6, 2.8, .008, .22), 9: (17, 3.6, 2.8, .016, .60), 10: (15, 4.0, 2.2, .025, .55), 11: (8, 1.5, 2.8, .028, .5), 12: (8, 2.2, 2.8, .010, .5), 14: (7, 2.0, 2.8, .012, .5)}

LAHI_IHO, LAHI_TUKKA = (26, 8.5, 2.8, .024, .38), (20, 2.7, 2.8, .038, .50); IHO = (.60, .93, .84, 6.5)               # kasvojen lähikuva: ihon ja tukan vedot; ihon muotokontrasti, puna, kelta ja valon puolen lämpö


def paletti(C, E):
    L = (C @ np.array([.30, .59, .11], np.float32))[..., None]; h = L + (C - L) * .92; h = .03 + .97 * np.clip(h, 0, 1.2) ** .90; m = (E == 8)[..., None]; h = np.where(m, h * np.array([1.02, .975, .985]), h)
    va = np.clip(1 - L / .40, 0, 1) ** 1.2 * np.where(np.isin(E, (0, 2, 3)), .40, .30)[..., None]; h = h * (1 - va) + va * np.array([.415, .420, .470]) * (.35 + 1.0 * L ** .5)      # varjo on viileää väriä, ei mustaa eikä violettia
    m = (E == 14)[..., None]; h = np.where(m, h * .70 + .30 * L ** .92 * np.array([.98, .97, .97]), h)      # poikanen: untuvan harmaa, vain aavistus lämpöä
    m = (E == 11)[..., None]; h = np.where(m, h * .74 + .26 * hx("#ecd9a0") * (.50 + .75 * L ** .6), h)
    m = (E == 9)[..., None]; ka_ = float(L[E == 9].mean()) if (E == 9).any() else .5; k = (L - ka_) * .80 + float(np.clip(.74 + .60 * (ka_ - .45), .68, .90)) + 1.0 * (L - cv2.GaussianBlur(L[..., 0], (0, 0), 9 * E.shape[1] / 1440)[..., None]) if (E == 9).any() else L; k = np.clip(k, .46, .97); h = np.where(m, k * (np.array([1.02, .985, .89]) * S_(k, .45, .85) + np.array([.97, .945, .90]) * (1 - S_(k, .45, .85))), h)      # paita: valossa kermaa, varjossa lämmintä harmaata, laskokset korostettuna
    m = (E == 4)[..., None]; y = np.linspace(0, 1, E.shape[0], dtype=np.float32)[:, None, None]; h = np.where(m, h * (1 + (np.array([1.035, 1.0, .93]) - 1) * S_(y, .60, 1.0)), h)      # matala vesi lämpimänä ruskeana
    va = S_(L, .60, .98) * (1 - .75 * np.isin(E, (0, 2, 4)))[..., None]; return np.clip(h * (1 + va * (np.array([1.03, 1.0, .92]) - 1)), 0, 1).astype(np.float32)


def tarkat(D, nimi, H, W):
    """Silmien (ripset mukana) ja huulten välin peitteet (kasvot.viivat) sekä silmien valopisteet: pehmeäreunaiset (silmät, suu, valopisteet). None, jos otoksessa ei ole kasvodataa."""
    f = D / f"{nimi}_viivat.npy"; R = np.load(f) if f.exists() else np.zeros((0, 4)); m = np.zeros((3, H, W), np.float32)
    if len(R) < 20 or R.shape[1] != 5: return None                                         # vanhat läpipiirretyt viivat eivät ole tätä tietoa
    for q in R[R[:, 0] >= 3]:                                                              # siveltimen täplä heijastuksen kohdassa, luomen reunan leikkaamana
        p, a = np.zeros((2, H, W), np.float32); cv2.fillPoly(a, (R[R[:, 0] == q[0] - 3][:, 1:3] * 16).round().astype(np.int32)[None], 1.0, cv2.LINE_AA, 4); cv2.ellipse(p, ((q[1] * 1.0, q[2] * 1.0), (max(1.8, 1.55 * q[3]), max(2.0, 1.9 * q[3])), 20), 1.0, -1, cv2.LINE_AA); m[2] = np.maximum(m[2], p * a * q[4])
    for k in (0, 1, 2):
        q = R[R[:, 0] == k]; mm = float(q[0, 3]); X = (q[:, 1:3] * 16).round().astype(np.int32)[None]
        if k < 2: cv2.fillPoly(m[0], X, 1.0, cv2.LINE_AA, 4); cv2.polylines(m[0], X, True, 1.0, max(1, int(round(3.4 * mm))), cv2.LINE_AA, 4)
        else: cv2.fillPoly(m[1], X, 1.0, cv2.LINE_AA, 4); cv2.polylines(m[1], X, True, .9, max(1, int(round(1.6 * mm))), cv2.LINE_AA, 4)
    return [cv2.GaussianBlur(np.clip(x, 0, 1), (0, 0), s)[..., None] for x, s in zip(m, (max(.6, .7 * mm), max(.6, .7 * mm), .45))]


def lapsen_iho(P, E):
    """Ihon väri lähikuvassa pohjoisen lapsen ihoksi (Ankerin lapsimuotokuvat: otsa L 75-78, a 2-7, b 13-21, poski a 7-26). Renderin iho on ihokuvan ja ilta-auringon takia vähän oranssimpi. Poskien ja nenän puna jää, huulet rauhoittuvat, ja kasvojen muoto (posket, hymypoimut, silmäkulmat) piirtyy vahvemmin, koska vedot pehmentävät sitä."""
    q = cv2.cvtColor(P.astype(np.float32), cv2.COLOR_RGB2LAB); L, a, b = q[..., 0], q[..., 1], q[..., 2]; k = S_(L, 25, 50); m = (E == 8).astype(np.float32); s = 30 * E.shape[1] / 1440; La = cv2.GaussianBlur(L * m, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3); L2 = L - 2.0 + IHO[0] * np.clip(L - La, -14, 10) * k
    va = S_(L, 66, 90); a2 = a * IHO[1]; a2 = np.where(a2 > 20, 20 + (a2 - 20) * .60, a2) + IHO[3] * va; b2 = b * IHO[2] * (1 - .24 * va); q = np.stack([L2, a + (a2 - a) * k, b + (b2 - b) * k], -1).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None] * (E == 8)[..., None]; return (P * (1 - m) + m * np.clip(cv2.cvtColor(q, cv2.COLOR_LAB2RGB), 0, 1)).astype(np.float32)


def maalaa(D, nimi="raaka", ohjeet="ohjeet", lisa=None, savy=None, yks_raja=None, synty=None, t=0.0, savytys=None):
    """Taulu yhdestä ruudusta. Vetojen paikat ja arvonnat ovat samat joka ruudussa, joten lepäävä kuva ei elä. savy(x, y, e, r) -> lisävalo vedoille, lisa(im, hg, B, E, K) -> renkaat ja kivi vetojen päälle."""
    C = cv2.imread(str(D / f"{nimi}.jpg"))[..., ::-1].astype(np.float32) / 255; d = np.load(D / f"{ohjeet}.npz"); E = d["esi"].astype(np.int32); lahi = (E == 8).mean() > .025; k = cv2.morphologyEx((E == 11).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); E[(k > 0) & (E == 8) & (not lahi)] = 11      # kaukaa päänahka on tukkaa, lähikuvassa hiukset saavat harveta otsalle
    H, W = E.shape; sk = W / 1440; ka = np.load(D / "kamera.npz"); _, oi, yl, _ = T.kanta((ka["p"], ka["k"], ka["mm"])); MA.kamera = lambda: (oi, yl); K, B = MA.kangas(H, W, sk), MA.harjakset(); A = MA.suunnat(np.where(E == 14, 12, E), d["nor"].astype(np.float32) / 127, d["suu"].astype(np.float32) / 127, sk); P = paletti(C, E); P = P if savytys is None else np.clip(savytys(P, E), 0, 1).astype(np.float32); ta = tarkat(D, nimi, H, W) if lahi else None; P = P if ta is None else lapsen_iho(P, E)
    R = None if synty is None else synty(E, H, W); pellava = hx("#b59c7a") * (.80 + .34 * K)[..., None]
    di = cv2.distanceTransform((np.abs(cv2.Laplacian(E.astype(np.float32), cv2.CV_32F)) < .5).astype(np.uint8), cv2.DIST_L2, 3); r0 = np.random.default_rng(12); Pg = cv2.GaussianBlur(P, (0, 0), 1.6 * sk); yks = sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); yks = yks / (yks_raja or np.percentile(yks, 97) + 1e-6)
    lin = hx("#a98f6f"); im = (sumea(P, 2.0 * sk) * .93 + lin * .07).astype(np.float32); im = im if R is None else (lambda m: (im * m + pellava * (1 - m)).astype(np.float32))(S_(t - R - .10, 0, .30)[..., None] * .95); hg = np.zeros((H, W), np.float32); TT = np.zeros((20, 5), np.float32)
    for q, a in V.items(): TT[q] = a
    if ta is not None:                                                                    # lähikuva: poski, otsa ja kaula näkyvillä siveltimenvedoilla kuin muu taulu, mutta vedot pienenevät ja renderin piirto säilyy siellä, missä kasvossa on muotoa (kulmat, luomet, nenä, huulet, hymypoimut)
        TT[8], TT[11] = LAHI_IHO, LAHI_TUKKA; d8 = np.abs(P - cv2.GaussianBlur(P, (0, 0), 14 * sk)).mean(-1) * (E == 8); d8 = np.clip(sumea(d8.astype(np.float32), 4 * sk) / .020 - .15, 0, 1)
    jar = np.zeros(20); jar[T.JARJ] = np.arange(len(T.JARJ))
    for ker, (n, ko) in enumerate(((.05, 1.7), (.11, 1.0), (.20, .58))):                    # iso, keski, pieni: pienet vedot vain sinne, missä kuvassa on yksityiskohtia
        N = int(n * 1440 * 960); x, y = r0.uniform(1, W - 2, N), r0.uniform(1, H - 2, N); u, g = r0.random((N, 6)), r0.normal(0, 1, (N, 7)); xi, yi = x.astype(int), y.astype(int); e = E[yi, xi]; p = TT[e]; hahmo = np.isin(e, (8, 9, 10, 11, 12, 14))
        ok = u[:, 0] < p[:, 2] / 2.8 * (1 if ker < 2 else np.clip(.15 + yks[yi, xi] * 1.3 + .5 * hahmo, 0, 1)); ok = ok if R is None else ok & (R[yi, xi] + .22 * (u[:, 5] - .4) < t); x, y, xi, yi, e, p, u, g = (q[ok] for q in (x, y, xi, yi, e, p, u, g)); m = len(x)
        L = p[:, 0] * sk * ko * (.7 + .6 * u[:, 1]); w = np.minimum(p[:, 1] * sk * ko * (.75 + .5 * u[:, 2]), di[yi, xi] * .9 + .9 * sk); L = L * np.clip(1.25 - .7 * yks[yi, xi], .45, 1.2); pi_ = 1.0 if ta is None else np.where(e == 8, np.clip(1.1 - .95 * d8[yi, xi], .22, 1), 1.0); L, w = L * pi_, w * pi_; L = np.where(np.isin(e, (8, 9, 10, 12, 14)), np.minimum(L, di[yi, xi] * 1.6 + 2.5 * sk), L); an = A[yi, xi] + .13 * g[:, 0] + np.where(u[:, 3] > .5, 0, np.pi)
        U = MA.ulottuvuus(E, x.astype(np.float32), y.astype(np.float32), an.astype(np.float32), L.astype(np.float32), e.astype(np.int64)); c = Pg[yi, xi] * .6 + P[yi, xi] * .4; c = c + p[:, 3:4] * (.8 * g[:, 1:2] + .35 * g[:, 2:5])
        if savy is not None: c = c + savy(x, y, e, u[:, 4])
        o = np.argsort(jar[e], kind="stable"); S = np.column_stack([x, y, an, U[:, 0], U[:, 1], w, .06 * g[:, 5] * L, np.clip(c, 0, 1), np.full(m, .90), p[:, 4], np.floor(u[:, 5] * 9973)]).astype(np.float32)[o]; MA.maalaa(im, hg, S, B)
    m = sumea((E == 8).astype(np.float32), .8 * sk)[..., None] * ((.70 if ta is None else .05 + .80 * d8[..., None]) if lahi else .55) * (1.0 if R is None else (R < t)[..., None]); im = (im * (1 - m) + m * P).astype(np.float32)                    # kasvojen ja käsien piirteet säilyvät; kun silmät ja suu tunnetaan, sileä iho on maalattua ja tarkkuus jää piirteisiin
    if ta is not None:                                                                    # silmät ja huulten väli tarkkoina: katse kantaa ilmeen. Mustuainen syvenee, iiris jää vaaleaksi, valopiste on siveltimen täplä, suun sisus on tummanpunainen eikä musta
        iho = (E == 8)[..., None]; si, su = ta[0] * iho, ta[1] * iho; Lu = (C @ np.array([.30, .59, .11], np.float32))[..., None]; Q = P * np.clip(Lu / .20, .25, 1) ** .55; Q = np.where(Q > .72, .72 + .14 * np.tanh((Q - .72) / .14), Q); im = im * (1 - si) + si * Q; va = np.clip(ta[2], 0, 1); im = im * (1 - va) + va * np.array([.985, .965, .91])
        im = (im * (1 - su) + su * np.maximum(P * np.array([1.0, .97, .94]), np.array([.325, .135, .115]) + .9 * P * np.array([.9, .55, .50]) * np.clip(1 - Lu / .30, 0, 1))).astype(np.float32); hg = hg * (1 - .8 * np.maximum(si, su)[..., 0])
    if lisa is not None: im = lisa(im, hg, B, E, R)
    hk = hg + .20 * K * (1 - .4 * np.clip(hg, 0, 1)); hk = sumea(hk.astype(np.float32), .8 * sk); v = (cv2.Sobel(hk, cv2.CV_32F, 1, 0, ksize=3) * .62 + cv2.Sobel(hk, cv2.CV_32F, 0, 1, ksize=3) * .78) * .12; im = im * (1 + np.clip(v, -.2, .22))[..., None]; return np.clip(im, 0, 1)


if __name__ == "__main__":
    a = maalaa(Path(sys.argv[1])); cv2.imwrite(sys.argv[2], (a[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
