"""Valo ja varjo maalauksiin (Niko 28.12.2026: kuvat olivat latteita ja harmaita). Yhteinen kaikille kohtauksille; maalari kutsuu tätä ennen siveltimenvetoja.
Mitattu 12 viitemaalauksesta (tutkimus/suomalaisuus_valo_teemat.md luku 3): tummin L noin 12, värin voimakkuus 13 / 27 (keski / vahvin), valo lämmin ja varjo toista väriä. Omat kuvat ennen: L 21, 8 / 17, valo ja varjo samaa harmaanvihreää.
Aine vastaa valoon omalla tavallaan: heinä kuultaa vastavalossa ja sen tyvi on sinivihreä · metsässä valoa on vain läikkinä, ja muu on syvää vihreää ja sinistä · männyn runko on valon puolelta oranssi ja varjon puolelta violetti · kivi hiekanvärinen ja violetti · paita kermaa ja taivaansineä · iho pysyy lämpimänä varjossakin · vesi on tummempi siellä, missä se ei heijasta taivasta."""
import math

import cv2
import numpy as np

import taulu as T
from maalari import S_, kohina, sumea

# aine: (valon kerroin rgb, varjon kerroin rgb, värin voimistus). Numerot ranta.ID: 0 taivas 2 pilvi 3 harju 4 vesi 5 maa ja heinä 6 runko 7 neulaset 8 iho 9 paita 10 housut 11 tukka 12 joutsen 13 korret 14 poikanen
AINE = {0: ((1.02, 1.0, .97), (1, 1, 1), 1.10), 2: ((1.05, 1.0, .94), (.93, .95, 1.06), 1.12), 3: ((1.02, 1.0, .95), (.88, .95, 1.12), 1.45), 4: ((1.06, 1.06, 1.06), (.66, .72, .86), 1.12),
        5: ((1.06, 1.02, .97), (.74, .78, .98), 1.0), 6: ((1.08, .98, .86), (.74, .68, .82), 1.06), 7: ((1.07, 1.04, .86), (.64, .82, .86), 1.18), 8: ((1.08, 1.0, .92), (1.06, .96, .90), 1.0), 9: ((1.06, 1.0, .90), (.82, .86, 1.0), 1.0),
        10: ((1.10, 1.0, .88), (.66, .70, .92), 1.35), 11: ((1.20, 1.12, .90), (.90, .82, .70), .84), 12: ((1.05, 1.0, .91), (.90, .93, 1.0), 1.0), 13: ((1.04, 1.01, .98), (.66, .80, .82), .90), 14: ((1.08, 1.0, .90), (.78, .76, .84), 1.15), 16: ((1.22, 1.08, .90), (1.22, 1.08, .96), 1.18), 17: ((1.25, 1.08, .72), (1.20, 1.04, .72), 1.35)}
# paikka: (musta taso, joka vedetään alas; varjon syvyys; heinä = onko maa (5) heinää)
PAIKKA = dict(ranta=(.085, .95, False), metsa=(.020, .98, False), niitty=(.030, .93, True), maki=(.030, .95, False))
_t = {n: np.array([AINE.get(e, ((1, 1, 1), (1, 1, 1), 1.2))[k] for e in range(20)], np.float32) for k, n in enumerate(("valo", "varjo", "sat"))}
_t["varjo"] = _t["varjo"] + (1 - _t["varjo"]) * .30                                      # kesällä koko taivas valaisee varjon (Niko 28.12.2026: jyrkät varjot eivät näyttäneet kesältä)


def suunnat(kam, H, W):
    """Jokaisen kuvapisteen katsesuunta maailmassa (yksikkövektori kamerasta poispäin)."""
    p, o, u, f = T.kanta(kam); s = float(kam[2]) / 36 * W; x, y = (np.arange(W) + .5 - W / 2) / s, (H / 2 - np.arange(H) - .5) / s; d = f[None, None] + x[None, :, None] * o + y[:, None, None] * u; return (d / np.linalg.norm(d, axis=-1, keepdims=True)).astype(np.float32)


def aurinko(vaaka, korkeus): v = np.array([*vaaka, 0.0]) / np.hypot(*vaaka); return np.array([v[0] * math.cos(korkeus), v[1] * math.cos(korkeus), math.sin(korkeus)], np.float32)


def heittovarjo(kam, E, D, s, jalat, z=0.0):
    """Pojan varjo maahan tai matalan veden pohjaan: sama ääriviiva kuin kuvassa, venytettynä auringosta poispäin. jalat = kantapäiden keskikohta (x, y) maailmassa. 0-1."""
    H, W = E.shape; hahmo = np.isin(E, T.HAHMO).astype(np.float32)
    if hahmo.sum() < 60 or s[2] <= .02: return np.zeros((H, W), np.float32)
    p = np.array(kam[0], float); t = (z - p[2]) / np.minimum(D[..., 2], -1e-4); X = p[0] + t * D[..., 0] - jalat[0]; Y = p[1] + t * D[..., 1] - jalat[1]; h = -s[:2] / np.hypot(*s[:2]); a, b = X * h[0] + Y * h[1], -X * h[1] + Y * h[0]; kork = a * s[2] / np.hypot(*s[:2])
    o = T.kanta(kam)[1]; puoli = np.sign(-h[1] * o[0] + h[0] * o[1]) or 1.0; J = np.array([[*jalat, z + kk] for kk in (0.0, 1.0)], float); (q0, q1), zz = T.kuvaan(kam, J, W, H); m = abs(q1[1] - q0[1]); u = (q0[0] + puoli * b * m).astype(np.float32); v = (q0[1] - kork * m).astype(np.float32); ok = (a > -.05) & (kork < 1.7) & (D[..., 2] < -.004) & np.isin(E, (4, 5, 13))
    r = cv2.remap(hahmo, u, v, cv2.INTER_LINEAR, borderValue=0) * ok; return cv2.GaussianBlur(r, (0, 0), 1.6 * W / 1440).astype(np.float32) * np.clip(1.15 - kork / 2.2, .35, 1)


def kaarna(P, nor, X, siemen=11, voima=1.0):
    """Männyn kilpikaarna, sama jokaiselle isolle rungolle (Niko 28.12.2026: puut saavat olla eri näköisiä, mutta kaarnaa ei keksitä joka kohtaukseen uudestaan): pitkänomaiset levyt, tummat halkeamat, alhaalla paksut ja harmaanruskeat, ylhäällä ohuet ja oranssit. Kiinni rungossa, ei kuvassa. P (n, 3), nor (n, 3), X = pisteiden paikat maailmassa; siemen vaihtelee kuviota."""
    v = X[:, 2]; k0 = np.arctan2(nor[:, 1], nor[:, 0]) / (2 * np.pi) + .5; h = lambda i, j, k, N: np.modf(np.abs(np.sin((i % N) * 12.9898 + j * 78.233 + k * 37.719 + siemen) * 43758.5453))[0]
    def levyt(N, kork, mutka):
        """Rungon ympäri N levyä, levyn korkeus kork (m). Palauttaa etäisyyden levyn reunaan ja levyn oman arvon 0-1."""
        u = k0 * N; u = u + mutka * (.30 * np.sin(v * 7 + siemen) + .16 * np.sin(v * 17 + 1.3) + .07 * np.sin(v * 61 + 5 * u) + .05 * np.sin(v * 127 + 2)); w = v / kork + mutka * (.10 * np.sin(u * 7 + 1) + .05 * np.sin(u * 19)); i0, j0 = np.floor(u).astype(int), np.floor(w).astype(int); d1, d2, id_ = np.full(len(v), 9.0), np.full(len(v), 9.0), np.zeros(len(v))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                i, j = i0 + a, j0 + b; d = np.hypot(i + .5 + .84 * (h(i, j, 1, N) - .5) - u, j + .5 + .84 * (h(i, j, 2, N) - .5) - w); uusi = d < d1; d2 = np.where(uusi, d1, np.minimum(d2, d)); id_ = np.where(uusi, h(i, j, 3, N), id_); d1 = np.where(uusi, d, d1)
        return d2 - d1, id_
    r1, id_ = levyt(15, .62, 1.0); r2, i2 = levyt(52, .30, .8)
    ylos = S_(v, 1.2, 4.2); rako = np.maximum((1 - S_(r1, .0, .20)) * (.42 - .26 * ylos), (1 - S_(r2, .0, .22)) * .13) * voima; savy = 1 + .50 * (.75 * id_ + .45 * i2 - .6)[:, None] * np.array([.30, .24, .16]) ; return (P * savy * (1 - rako[:, None] * np.array([.92, 1.0, 1.0]))).astype(np.float32)


def valaise(P, C, E, nor, kam, s, paikka, val=None, teho=1.0, z=None, jalat=None, laikut=0.0, pilvi=None, t=0.0, maa_z=0.0):
    """P = maalarin väri (ennen vetoja), C = renderöity kuva, nor = pinnan suunta, s = suunta aurinkoon, val = auringon suora valo renderistä (kohtaus 2), pilvi = 0-1 pilven varjo. Palauttaa valaistun värin."""
    H, W = E.shape; sk = W / 1440; g = np.array([.30, .59, .11], np.float32); musta, syva, on_heina = PAIKKA[paikka]; D = suunnat(kam, H, W); ns = (nor @ s).astype(np.float32); nv = np.abs((nor * D).sum(-1)); bl = np.clip(D @ s, 0, 1); e = np.where((E == 5) & on_heina, 13, E); taivas = np.isin(e, (0, 2))
    P = (P * .62 + np.clip(C, 0, 1) * .38) if paikka != "ranta" else P * .58 + np.clip(C, 0, 1) * .42; L = P @ g
    if val is not None: maa = np.isin(e, (5, 13)); k = np.where(maa, S_(val, .0, .42 * teho), S_(val, .0, .80 * teho)).astype(np.float32); lit = np.where(maa, .35 * k + .65 * sumea(k, 7 * sk), sumea(k, 2.6 * sk))
    else: med = np.ones(20, np.float32); [med.__setitem__(q, max(np.median(L[E == q]), .05)) for q in np.unique(E)]; lit = sumea((S_(ns, -.30, .65) * S_(L / med[E], .40, 1.15)).astype(np.float32), 2.2 * sk)
    lit = np.where(np.isin(e, (0, 2, 3)), .5 + .5 * S_(L, .55, .9), np.where((e == 4), np.where(paikka == "ranta", 1.0, S_(L, .38, .72)), lit)).astype(np.float32); va = np.zeros((H, W), np.float32)
    if jalat is not None: va = heittovarjo(kam, E, D, s, jalat, maa_z) * (1.0 if val is None else np.maximum(lit, .5)); lit = lit * (1 - va)
    if pilvi is not None: lit = lit * (1 - .30 * pilvi)
    if laikut > 0 and z is not None:                                                        # metsä: aurinko pääsee latvuston aukoista läikkinä maahan ja rungoille
        p = np.array(kam[0], float); f = T.kanta(kam)[3]; et = z / np.maximum(D @ f.astype(np.float32), .05); X = p + et[..., None] * D; h_ = s[:2] / np.hypot(*s[:2]); a = X[..., :2] @ h_ - X[..., 2] * np.hypot(*s[:2]) / s[2]; b = -X[..., 0] * h_[1] + X[..., 1] * h_[0]
        n = np.sin(2.1 * b + .6 * np.sin(.5 * a)) + .8 * np.sin(3.7 * b + 1.3 + .5 * np.sin(.31 * a + 2)) + .9 * np.sin(.55 * a + 1.2 * np.sin(.9 * b)); la = (S_(n, 1.10, 1.65) * np.isin(e, (5, 6, 7, 13)) * S_(et, 40, 22) * np.where(e == 6, S_(ns, -.10, .35), 1) * laikut).astype(np.float32); lit = np.maximum(lit, la); P = P * (1 + 1.9 * la[..., None])
    if paikka == "niitty" and (e == 6).sum() > 400 and z is not None: f = T.kanta(kam)[3].astype(np.float32); r6 = e == 6; P = P.copy(); P[r6] = kaarna(P[r6], nor[r6], np.array(kam[0], float) + (z[r6] / np.maximum(D[r6] @ f, .05))[:, None] * D[r6], voima=.45 if kam[2] > 60 else 1.0)
    L = P @ g; mu = musta * np.where(e == 8, .45, np.where(np.isin(e, (11, 16, 17)), .3, np.where(e == 4, .22, 1))); Lu = np.where(taivas, np.clip((L - musta * .35) / (1 - musta * .35), 0, 1), np.clip((L - mu) / (1 - mu), 0, 1) ** .96); P = P * (np.maximum(Lu, .012) / np.maximum(L, .02))[..., None]
    k = lit[..., None]; va_ = _t["varjo"][e] * np.where(taivas, 1, syva)[..., None]; P = P * (k * _t["valo"][e] * 1.06 + (1 - k) * va_) * (1 - .38 * va[..., None] * np.array([1.0, .92, .72], np.float32))
    reuna = (1 + .9 * (e == 11)) * S_(1 - nv, .50, .92) * S_(ns, -.25, .35) * bl * np.isin(e, (6, *T.HAHMO, 12, 14)); kuulto = bl ** 2 * S_(L, .20, .50) * (e == 13) * lit                       # vastavalon reuna, ja heinä joka päästää valon läpi
    tv = (e == 0)[..., None] * S_(D[..., 2], .02, .42)[..., None] * (1 - .55 * bl[..., None] ** 2); P = P * (1 + tv * (np.array([.84, .95, 1.03], np.float32) - 1))
    if pilvi is not None: reuna, kuulto = reuna * (1 - pilvi), kuulto * (1 - pilvi)
    P = P + reuna[..., None] * np.array([.42, .33, .17], np.float32) + kuulto[..., None] * P * np.array([.30, .26, .10], np.float32); L = (P @ g)[..., None]; P = L + (P - L) * _t["sat"][e][..., None]; kir = np.maximum(P.max(-1, keepdims=True), 1e-3); P = np.where(kir > .86, P * (.86 + .12 * np.tanh((kir - .86) / .12)) / kir, P)
    kehra = (np.isin(e, (0, 2)) & (C[..., 0] > .985))[..., None] * S_(C.min(-1), .86, .90)[..., None]; P = P * (1 - kehra) + kehra * np.array([1.0, .985, .92], np.float32)      # auringon kehrä pysyy kuvan kirkkaimpana
    return np.clip(P, 0, 1).astype(np.float32)
