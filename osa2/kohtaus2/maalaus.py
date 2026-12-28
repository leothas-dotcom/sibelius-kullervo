"""Kohtauksen 2 ruudut tauluiksi: auringossa pehmeä Halonen, varjossa Gallen-Kallelan tumma ääriviiva. Viiva syntyy vain sinne, mihin aurinko ei pääse, joten tyyli vaihtuu samassa maailmassa, kun hän kulkee varjosta valoon.
maalaus.py <otos> <ruudut> <ulos> <i,i | alku:loppu:väli | kaikki>"""
import importlib.util
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import maalaa_kuva as MK
import maalari as MA
from maalari import S_, hx, sumea

def _lataa(nimi, polku): s = importlib.util.spec_from_file_location(nimi, J / polku); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


OT = _lataa("k2_otokset", "osa2/kohtaus2/otokset.py"); M1 = _lataa("k1_maalaus", "osa2/kohtaus1/maalaus.py")
AURINKO_TEHO = dict(metsa=3.8 / math.pi, niitty=8.5 / math.pi)                                                             # maisema.AURINGON_TEHO kohtisuoralla pinnalla "val"-kerroksessa
LOITSU = [(53.4, .75), (59.3, .90), (65.0, 1.0)]                                          # junnaava sävelmä palaa kovempana: viiva vahvistuu joka kerralla


def viivan_voima(o, t):
    """Kuinka vahvana ääriviiva näkyy varjossa (0..1) ja kuinka vahvana pojassa valosta huolimatta."""
    if o in "ABC": v = sum((b - a) * S_(t, x - .1, x + .35) for (x, b), a in zip(LOITSU, [0] + [q[1] for q in LOITSU])); return v, 0.0
    return .60, 0.0


def pilvi(t, X):
    """Mollissa pilven varjo liukuu niityn yli (OT.PILVI): 0 = aurinko, 1 = varjo maailman pisteissä X (n, 2). Reuna kulkee 9 m/s ja on pari metriä pehmeä."""
    u = np.clip(X[..., 0] * .95 + X[..., 1] * .30, -45, 45) / 9.0; m = np.zeros(X.shape[:-1], np.float32)
    for a, b in OT.PILVI: m = np.maximum(m, S_(t - (a + u), -.28, .28) * (1 - S_(t - (b + u), -.28, .28)))
    return m.astype(np.float32)


def maailma(kam, z, H, W):
    """Kuvan pisteiden paikka maassa syvyyskerroksesta (z = etäisyys kameran suunnassa)."""
    p, k, mm = np.array(kam[0], float), np.array(kam[1], float), kam[2]; f = (k - p) / np.linalg.norm(k - p); o = np.cross(f, [0, 0, 1.0]); o /= np.linalg.norm(o); y = np.cross(o, f); s_ = mm / 36 * W
    a, b = (np.arange(W) + .5 - W / 2) / s_, (H / 2 - np.arange(H) - .5) / s_; d = np.minimum(z, 400.0); return np.stack([p[c] + d * (f[c] + a[None] * o[c] + b[:, None] * y[c]) for c in (0, 1)], -1)


def linnut(im, hg, o, t, z):
    """Huudolla parvi lehahtaa latvasta ja nousee, syöksyllä se kaartaa alas ja katoaa puiden taakse (OT.LINNUT, OT.HUUDOT). Jokaisella linnulla on oma ratansa ja siiveniskunsa; vain se, mikä on yli 13 metrin päässä, jää niiden taakse."""
    H, W = im.shape[:2]; tumma, vaalea = hx("#23282c"), hx("#8d8f8a"); U = []
    for q in OT.LINNUT.get(o, ()):
        a, b, c = OT.HUUDOT[q["huuto"]]; r = np.random.default_rng(41 + q["huuto"])
        for k in range(q["n"]):
            vi, sx, sy, ko, va = r.uniform(0, .22), r.normal(0, .036), r.normal(0, .036), r.uniform(.8, 1.2), r.uniform(0, 6); P0, P1, P2 = (np.array(x) for x in (q["lahto"], q["kaarto"], q["pohja"])); P0, P1, P2 = P0 + [sx * .7, sy * .7], P1 + [sx * 1.6, sy], P2 + [sx * .8, sy * 1.2]
            def rata(t_):
                u = np.clip((t_ - a - vi * .6) / (b - a), 0, 1); w = np.clip((t_ - b - vi) / (c - b + .12), 0, 1.35); n1 = P0 + (P1 - P0) * (1 - (1 - u) ** 2) + np.array([.022 * math.sin(5 * u + va), -.030 * math.sin(math.pi * u)]) * [1, 1]
                return n1 if w <= 0 else P1 + (P2 - P1) * w ** 1.25 + np.array([.05 * math.sin(math.pi * min(w, 1)), -.012 * math.sin(math.pi * min(w, 1))])
            if t < a + vi * .6 or t > c + .30 + vi: continue
            p, e = rata(t) * [W, H], (rata(t + .04) - rata(t - .04)) * [W, H]; L = float(np.hypot(*e)); e = e / L if L > .4 else np.array([1.0, -.2]); no = np.array([-e[1], e[0]]); no = no if no[1] < 0 else -no; s_ = W * .0185 * ko; syoksy = t > b + vi; lyo = math.sin(2 * math.pi * 7.5 * t + va) if not syoksy else -.55
            Q = [(p - e * s_ * .55, p + e * s_ * .55, s_ * .34, tumma)]
            for g in (-1, 1):
                kar = p + no * s_ * (.95 * lyo + .10) + e * s_ * (-.25 if not syoksy else -.75) + e * g * s_ * .28; Q += [(p + e * s_ * .12, (p + kar) / 2 + no * s_ * .10, s_ * .26, tumma), ((p + kar) / 2 + no * s_ * .10, kar, s_ * .15, tumma)]
            for x, y, w_, v_ in Q:
                d = y - x; U.append([*((x + y) / 2), math.atan2(d[1], d[0]), np.hypot(*d) * .56 + .4, 0, max(w_, 1.3), 0, *v_, .93])
    if not U: return im
    ed = im.copy(); M1.tipat(im, hg, np.array(U, np.float32)); kauk = cv2.GaussianBlur((z > 13).astype(np.float32), (0, 0), .8)[..., None]; return ed * (1 - kauk) + im * kauk


def tasoita(x, m, s):
    """Pehmennys vain maskin m sisällä: reunan yli ei vuoda mitään."""
    m = m.astype(np.float32); return sumea(x * m, s) / np.maximum(sumea(m, s), 1e-3)


def varjo(D, i, E, nor, sk, teho):
    """0 = täydessä auringossa, 1 = varjossa. Suora valo verrattuna siihen, mitä aurinko antaisi tällaiselle pinnalle; pehmennetty siveltimen kokoiseksi. Heinän omat pienet varjot eivät ole varjoa, ja hiuksissa valoa ei mitata: ne ovat varjossa silloin, kun ihokin on."""
    f = D / f"{i:05d}_valo.npz"
    if not f.exists(): return np.zeros(E.shape, np.float32), np.ones(E.shape, np.float32)
    d = np.load(f); v = d["val"].astype(np.float32); m = (1 - S_(v, .10 * teho, .34 * teho)).astype(np.float32); m[np.isin(E, (0, 2, 3))] = 0; maa = np.isin(E, (5, 13)); iho = np.isin(E, (8, 9)); u = sumea(m, 3.0 * sk); u = np.where(maa, S_(tasoita(m, maa, 9 * sk), .52, .88), u)
    if iho.any(): u = np.where(E == 11, tasoita(m, iho, 14 * sk), u)
    return u.astype(np.float32), d["syv"].astype(np.float32)


def ruutu(o, D, i, raja):
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; d = np.load(D / f"{i:05d}.npz"); E0 = d["esi"].astype(np.int32); sk = E0.shape[1] / 1440; nor = d["nor"].astype(np.float32) / 127; m, z = varjo(D, i, E0, nor, sk, AURINKO_TEHO[q["maa"]]); vv = 2 ** (-OT.VALOTUS.get(o, 0) / 2.2); v0, v1 = viivan_voima(o, t)
    valossa = 1.0 if q["maa"] == "niitty" or t > 73.6 else 0.0                                                                         # kuinka valossa hän on renderöidyssä kuvassa (0 metsän varjo, 1 aurinkoläikkä): maalari säätää paidan aina samaan kirkkauteen, joten ero palautetaan
    if o == "C": valossa = .22 + .78 * float(S_(t, 73.15, 73.85))                          # juostessa rinta kääntyy askelen tahdissa: ruudusta mitattu valo vilkkuisi, joten metsästä niitylle valo vaihtuu kerran
    elif q["maa"] == "metsa" and (E0 == 9).sum() > 150: valossa = float(np.clip((np.median((cv2.imread(str(D / f"{i:05d}.jpg"))[..., ::-1].astype(np.float32) / 255 @ np.array([.3, .59, .11], np.float32))[E0 == 9]) - .54) / .20, 0, 1))
    def lisa(im, hg, B, E, R):
        V, om = MA.viivat(E, nor, z, sk, i // 8); poika = np.isin(om, (8, 9, 10, 11)); k = V * np.clip(v0 * m + v1 * poika + .55 * (om == 10) + .45 * ((om == 3) & (z < 90)), 0, 1) * np.array([1.0, 0, .75, .8, .6, .85 if q["maa"] == "metsa" else .10, 1, .55, .55, .9, 1, .20, .9, .35 if q["maa"] == "metsa" else .05] + [1] * 6, np.float32)[om]
        va = np.zeros((20, 3), np.float32) + hx("#2c211d"); va[3] = va[0] = hx("#1d2a2c"); va[4] = hx("#22384c"); va[7] = va[13] = hx("#22291f"); k = k[..., None].astype(np.float32); im = linnut((im * (1 - k) + k * va[om]).astype(np.float32), hg, o, t, z); return im
    def savytys(P, E):                                                                    # varjo on viileää ja luettavaa, aurinko kermaa; kirkas paita ja iho eivät pala puhki
        if q["maa"] == "metsa": P = np.clip(P, 0, 1) ** .90                                # metsän varjo on luettava, ei musta
        P = np.where((E == 11)[..., None], P * (valossa * np.array([1.05, 1.0, .87]) + (1 - valossa) * np.array([.86, .82, .76])), P).astype(np.float32)      # pellavatukka on lämmin eikä harmaa
        if q["maa"] == "metsa": P = np.where((E == 9)[..., None], P * ((.60 + .40 * valossa) * (valossa * np.array([1.05, 1.0, .90]) + (1 - valossa) * np.array([.96, 1.0, 1.04]))), np.where((E == 8)[..., None], P * (1 + valossa * np.array([.10, .05, -.03])), P)).astype(np.float32)
        if o in "AB" and valossa > .01:                                                   # sama aurinkoläikkä osuu myös maahan hänen jalkojensa ympärillä
            hy, hx_ = np.where(np.isin(E, (8, 9, 10, 11))); ko = hy.max() - hy.min() + 1; y_, x_ = np.mgrid[0:E.shape[0], 0:E.shape[1]].astype(np.float32); lo = np.exp(-((x_ - np.median(hx_)) / (.95 * ko)) ** 2 - ((y_ - hy.max()) / (.24 * ko)) ** 2) * np.isin(E, (5, 13)); P = P * (1 + valossa * lo[..., None] * np.array([.75, .55, .20], np.float32))
        if (E == 10).any():                                                              # housut: taaempi lahje tummuu etummaisen vieressä, jotta kaksi lahjetta erottuu
            ho = E == 10; e_ = z - tasoita(z, ho, 11 * sk); P = P * (1 - ho * np.clip(e_ / .045, 0, 1) * .55 + ho * np.clip(-e_ / .06, 0, 1) * .10)[..., None].astype(np.float32)
        h_ = np.isin(E, (8, 9, 10, 11))[..., None]; P = P * np.where(h_, vv ** .30, vv).astype(np.float32); g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; a = m[..., None]; im = P * (1 - a) + a * (g + (P - g) * .90) * np.where(h_, np.array([.96, 1.0, 1.04]), np.array([.94, 1.0, 1.05])).astype(np.float32); im = np.where(h_ & (im > .76), .76 + .20 * np.tanh((im - .76) / .20), im)
        if q["maa"] == "niitty": c = pilvi(t, maailma(q["kamera"], z, *E.shape))[..., None] * ~np.isin(E, (0, 2))[..., None]; k_ = .85 + .45 * float(S_(t, OT.PUOLISAVEL - .12, OT.PUOLISAVEL + .25)) if o == "V" else 1.0; im = im * (1 - c * k_ * np.array([.40, .345, .245], np.float32))      # molli: sininen on viimeinen, joka himmenee
        return im
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, None, raja[0], None, t, savytys)


def tee(a):
    o, D, U, i, raja = a; im = ruutu(o, D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    o, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; U.mkdir(parents=True, exist_ok=True); a = time.time(); L = [int(f.stem) for f in sorted(D.glob("0*.jpg"))]; R = L if q == "kaikki" else list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = [i for i in R if (D / f"{i:05d}.jpg").exists() and not (q == "kaikki" and (U / f"{i:05d}.jpg").exists())]
    f = D / f"{L[0]:05d}.jpg"; C = cv2.imread(str(f))[..., ::-1].astype(np.float32) / 255; E = np.load(f.with_suffix(".npz"))["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; raja = (np.percentile(sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk), 97) + 1e-6,)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(o, D, U, i, raja) for i in R]))
    print(o, len(R), "ruutua", round(time.time() - a, 1), "s")
