"""Pojan liike otoksessa: tallenne sellaisenaan, paikka rannalla, maan korkeus jalkojen alla ja katse. Käyttävät kuvaus.py (kuvat) ja kartta.py (reitit ylhäältä)."""
import importlib.util
import math
import pathlib

import numpy as np

import keho as K
import liike as M
import rantavesi as RV

J = pathlib.Path(__file__).resolve().parents[2]
_k = {}


def ranta():
    """Tyylikokeen ranta-moduuli (KR) ja siirto, jolla pojan heittopaikka on (-.32, .15)."""
    if not _k:
        sp = importlib.util.spec_from_file_location("kesaranta", J / "osa2/koe/ranta.py"); KR = importlib.util.module_from_spec(sp); sp.loader.exec_module(KR); KR.HONKA.update(x=-1.75, y=3.7)
        y = np.arange(3, 12, .01); by = float(y[np.argmax(KR.maa(np.full_like(y, 1.3), y) < -.12)]) + 1.25; _k["KR"], _k["S"] = KR, (-1.62, .15 - by)
    return _k["KR"], _k["S"]


def maa(x, y):
    KR, S = ranta(); return np.maximum(RV.pohja(x, y), KR.maa(np.asarray(x) - S[0], np.asarray(y) - S[1]))


def seiso(o, h, su):
    """Rauhallinen seisonta 113_16: osa 2,25-5,7 s omassa vauhdissa edestakaisin, polvien ja pään nollakohta korjattu (mittalaitteen vakiovirhe: pää 24-33 astetta kallellaan, vaikka niska on suorassa)."""
    a0, b0 = 2.25, len(K.lue_bvh("113_16")["R"]) / 120 - .15; T0, T1 = float(o.t[0]), float(o.t[-1]); ka = [(T0 - .01 + j * (b0 - a0), b0 if j % 2 else a0) for j in range(int((T1 - T0) / (b0 - a0)) + 3)]
    e = M.Esitys(h.luut, "113_16", ka, o.t, suunta=su, paikka=(0, 0)); return nollaus(e)


def nollaus(e):
    """Henkilön 113 tallenteissa polvet ja pää ovat vakiovirheen verran vinossa: virhe pois, liike jää."""
    e.nollaa(); n = e.n; N = np.transpose(e.G["neck01"], (0, 2, 1)) @ e.G["head"]; U, _, V = np.linalg.svd(N.mean(0)); H = e.G["neck01"] @ N @ (U @ V).T; f = np.median(H[:, :, 2] @ np.array([0, 1.0, 0])); H = H @ M.kierto_akselista(np.tile(np.array([1.0, 0, 0]), (n, 1)), np.full(n, math.asin(f)))
    e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H @ np.transpose(e.G["head"], (0, 2, 1))); return e


def esitys(q, o, h, linnut=None):
    """linnut(k, t) -> (x, y, z) joutsenen pää, jos hän katsoo lintua."""
    nimi, ka = q["liike"]; su = math.radians(q["suunta"]); T0 = q["t"][0]
    if nimi == "seiso": e = seiso(o, h, su)
    elif nimi == "kavely":                                                               # 104_02: raskas kävely, sama kuin I osan lumimetsässä (Niko kehui)
        e = M.Kavely(h.luut, "104_02", ka, o.t, suunta=su, paikka=(0, 0), kumara=.12, siemen=3, askelia=4, pituus=.95); P = e.P(); y = np.minimum(P["foot.L"][:, 1], P["foot.R"][:, 1]); e.L[:, 1] += h.luut["foot.L"]["paa"][1] - M.gauss(np.array([y[max(0, i - 8):i + 9].min() for i in range(e.n)]), 4)
    else:
        pit = len(K.lue_bvh(nimi)["R"]) / 120 - .03; ka = [(a, min(b, pit - .002 * (len(ka) - i))) for i, (a, b) in enumerate(ka)]
        e = M.Esitys(h.luut, nimi, ka, o.t, suunta=su, paikka=(0, 0), kierto_alku=0.0 if nimi == "111_33" else None)
        if q.get("nollaa"): nollaus(e)
    if q.get("jatko"):                                                                    # tallenteen loputtua hän jää seisomaan 113_16:n mukaan: pehmeä vaihto 0,7 s
        u = np.clip((np.asarray(o.t) - q["jatko"]) / .7, 0, 1); u = u * u * (3 - 2 * u); e2 = seiso(o, h, su); f = lambda E_: math.atan2(*(E_.G["spine05"][:, :, 2].mean(0)[[0, 2]])); k_ = int(np.argmax(u > 0)); g1 = e.G["spine05"][k_][:, 2]; R = M.Ry(np.array(math.atan2(g1[0], g1[2]) - f(e2)))
        for l in e.G: A = e.G[l] * (1 - u)[:, None, None] + (R @ e2.G[l]) * u[:, None, None]; U, _, V = np.linalg.svd(A); e.G[l] = U @ V
        e.L[:, 1] = e.L[:, 1] * (1 - u) + e2.L[:, 1] * u
    P = e.P(); i = int(np.clip(round((q.get("ankkuri", T0) - T0) * 24), 0, e.n - 1)); kes = (P["foot.L"] + P["foot.R"])[i] / 2; e.L = e.L - kes * [1, 0, 1] + np.array([q["paikka"][0], 0, -q["paikka"][1]])
    P = e.P(); x, z = P["root"][:, 0] if "root" in P else e.L[:, 0], P["root"][:, 2] if "root" in P else e.L[:, 2]; e.L[:, 1] += M.gauss(maa(x, -z), 7) - .026
    if q.get("katso"):
        Q, W = np.zeros((e.n, 3)), np.zeros(e.n)
        for a, kohde in q["katso"]:
            u = np.clip((np.asarray(o.t) - a) / .45, 0, 1); u = (u * u * (3 - 2 * u))[:, None] if a > T0 + .01 else (np.asarray(o.t) >= a - 1)[:, None].astype(float)
            c = np.array([linnut(kohde, t) if isinstance(kohde, int) else kohde for t in o.t], float); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1); Q, W = Q * (1 - u) + c * u, np.maximum(W, u[:, 0])
        e.katso(Q, .85 * W)
    return e
