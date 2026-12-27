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

_s = importlib.util.spec_from_file_location("k2_otokset", J / "osa2/kohtaus2/otokset.py"); OT = importlib.util.module_from_spec(_s); _s.loader.exec_module(OT)
AURINKO_TEHO = 8.5 / math.pi                                                             # maisema.AURINGON_TEHO kohtisuoralla pinnalla "val"-kerroksessa
LOITSU = [(53.4, .75), (59.3, .90), (65.0, 1.0)]                                          # junnaava sävelmä palaa kovempana: viiva vahvistuu joka kerralla


def viivan_voima(o, t):
    """Kuinka vahvana ääriviiva näkyy varjossa (0..1) ja kuinka vahvana pojassa valosta huolimatta."""
    if o in "ABC": v = 0.0; v = sum((b - a) * S_(t, x - .1, x + .35) for (x, b), a in zip(LOITSU, [0] + [q[1] for q in LOITSU])); return v, 0.0
    if o == "H": return .75, .85 * S_(t, 114.4, 115.6)                                       # matala loitsu 114,5 alkaa hänen kasvoillaan: viiva jää häneen
    return .70, 0.0


def varjo(D, i, E, nor, sk):
    """0 = täydessä auringossa, 1 = varjossa. Suora valo verrattuna siihen, mitä aurinko antaisi tällaiselle pinnalle; pehmennetty siveltimen kokoiseksi."""
    f = D / f"{i:05d}_valo.npz"
    if not f.exists(): return np.zeros(E.shape, np.float32), np.ones(E.shape, np.float32)
    d = np.load(f); v = d["val"].astype(np.float32); m = 1 - S_(v, .10 * AURINKO_TEHO, .34 * AURINKO_TEHO); m[np.isin(E, (0, 2, 3))] = 0; return sumea(m.astype(np.float32), 3.0 * sk), d["syv"].astype(np.float32)


def ruutu(o, D, i, raja):
    q = OT.OTOKSET[o]; t = q["t"][0] + i / 24; d = np.load(D / f"{i:05d}.npz"); E0 = d["esi"].astype(np.int32); sk = E0.shape[1] / 1440; nor = d["nor"].astype(np.float32) / 127; m, z = varjo(D, i, E0, nor, sk); v0, v1 = viivan_voima(o, t)
    def lisa(im, hg, B, E, R):
        V, om = MA.viivat(E, nor, z, sk, i // 8); poika = np.isin(om, (8, 9, 10, 11)); k = V * np.clip(v0 * m + v1 * poika, 0, 1) * np.array([1.0, 0, .75, .5, .6, .85, 1, .55, .55, 1, 1, .85, .9, .35] + [1] * 6, np.float32)[om]
        va = np.zeros((20, 3), np.float32) + hx("#2c211d"); va[3] = va[0] = hx("#1d2a2c"); va[4] = hx("#22384c"); va[7] = va[13] = hx("#22291f"); k = k[..., None].astype(np.float32); return im * (1 - k) + k * va[om]
    def savytys(P, E):                                                                    # varjo on viileää ja luettavaa, aurinko kermaa; kirkas paita ja iho eivät pala puhki
        g = (P @ np.array([.3, .59, .11], np.float32))[..., None]; a = m[..., None]; im = P * (1 - a) + a * (g + (P - g) * .90) * np.array([.94, 1.0, 1.05]); h_ = np.isin(E, (8, 9, 11))[..., None]; return np.where(h_ & (im > .76), .76 + .20 * np.tanh((im - .76) / .20), im)
    return MK.maalaa(D, f"{i:05d}", f"{i:05d}", lisa, None, raja[0], None, t, savytys)


def tee(a):
    o, D, U, i, raja = a; im = ruutu(o, D, i, raja); cv2.imwrite(str(U / f"{i:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); return i


if __name__ == "__main__":
    o, D, U, q = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; U.mkdir(parents=True, exist_ok=True); a = time.time(); L = [int(f.stem) for f in sorted(D.glob("0*.jpg"))]; R = L if q == "kaikki" else list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]; R = [i for i in R if (D / f"{i:05d}.jpg").exists() and not (q == "kaikki" and (U / f"{i:05d}.jpg").exists())]
    f = D / f"{L[0]:05d}.jpg"; C = cv2.imread(str(f))[..., ::-1].astype(np.float32) / 255; E = np.load(f.with_suffix(".npz"))["esi"].astype(np.int32); P = MK.paletti(C, E); sk = E.shape[1] / 1440; raja = (np.percentile(sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk), 97) + 1e-6,)
    with ProcessPoolExecutor(int(os.environ.get("N", 8))) as ex: list(ex.map(tee, [(o, D, U, i, raja) for i in R]))
    print(o, len(R), "ruutua", round(time.time() - a, 1), "s")
