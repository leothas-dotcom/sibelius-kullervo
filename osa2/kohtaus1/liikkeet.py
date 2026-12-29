"""Pojan liike otoksessa: tallenne sellaisenaan, paikka rannalla, maan korkeus jalkojen alla ja katse. Käyttävät kuvaus.py (kuvat) ja kartta.py (reitit ylhäältä)."""
import importlib.util
import math
import pathlib
import sys

import numpy as np

import keho as K
import liike as M
import rantavesi as RV

J = pathlib.Path(__file__).resolve().parents[2]
_k = {}


def _reitit():
    """Kohtauksen 2 liikemoduuli (Reitti: tallenteen pätkiä peräkkäin, jalat lukittuina maahan) omalla nimellään."""
    if "k2_liikkeet" not in sys.modules: sp = importlib.util.spec_from_file_location("k2_liikkeet", J / "osa2/kohtaus2/liikkeet.py"); m = importlib.util.module_from_spec(sp); sys.modules["k2_liikkeet"] = m; sp.loader.exec_module(m)
    return sys.modules["k2_liikkeet"]


def ranta():
    """Tyylikokeen ranta-moduuli (KR) ja siirto, jolla pojan heittopaikka on (-.32, .15)."""
    if not _k:
        sp = importlib.util.spec_from_file_location("kesaranta", J / "osa2/koe/ranta.py"); KR = importlib.util.module_from_spec(sp); sp.loader.exec_module(KR); KR.HONKA.update(x=-1.75, y=3.7)
        y = np.arange(3, 12, .01); by = float(y[np.argmax(KR.maa(np.full_like(y, 1.3), y) < -.12)]) + 1.25; _k["KR"], _k["S"] = KR, (-1.62, .15 - by)
    return _k["KR"], _k["S"]


def maa(x, y):
    KR, S = ranta(); return np.maximum(RV.pohja(x, y), KR.maa(np.asarray(x) - S[0], np.asarray(y) - S[1]))


def seiso(o, h, su):
    """Rauhallinen seisonta 82_08: ihminen seisoo viisi sekuntia lähes liikkumatta (ranne 2 cm, enintään 7 cm/s), omassa vauhdissa edestakaisin.
    28.12.2026 asti tässä oli 113_16, joka onkin tallenne "olankohautus": hartiat ja kädet nytkähtivät joka kolmas sekunti, ja Niko näki sen käsien tärinänä."""
    a0, b0 = 3.4, 7.9; T0, T1 = float(o.t[0]), float(o.t[-1]); ka = [(T0 - .01 + j * (b0 - a0), b0 if j % 2 else a0) for j in range(int((T1 - T0) / (b0 - a0)) + 3)]
    e = M.Esitys(h.luut, "82_08", ka, o.t, suunta=su, paikka=(0, 0), rauha=.15); return nollaus(e)


def nollaus(e):
    """Seisovissa tallenteissa polvet ja pää ovat vakiovirheen verran vinossa: virhe pois, liike jää."""
    e.nollaa(); n = e.n; N = np.transpose(e.G["neck01"], (0, 2, 1)) @ e.G["head"]; U, _, V = np.linalg.svd(N.mean(0)); H = e.G["neck01"] @ N @ (U @ V).T; f = np.median(H[:, :, 2] @ np.array([0, 1.0, 0])); H = H @ M.kierto_akselista(np.tile(np.array([1.0, 0, 0]), (n, 1)), np.full(n, math.asin(f)))
    e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H @ np.transpose(e.G["head"], (0, 2, 1))); return e


def reitilla(q, o, h, pohja=None):
    """Tallenteen pätkät q["palat"] peräkkäin (kohtaus2/liikkeet.py: Reitti), jalat lukittuina rannan pohjaan. pohja = liike, jota ne jatkavat hetkestä q["vaihto"][0]: ensimmäinen pätkä on sama tallenne samassa kohdassa ja samaan suuntaan, joten vaihto ei näy."""
    L2 = _reitit(); palat = [dict(x) for x in q["palat"]]; t = np.asarray(o.t, float); tee = lambda: L2.Reitti(h.luut, palat, t, lambda x, y: maa(x, y) - .026 + L2.OT.JALKA)
    if pohja is not None:
        X = np.array(palat[0]["ajat"], float); a, b = np.clip(np.searchsorted(t, np.interp(palat[0]["oma"], X[:, 1], X[:, 0])), 0, len(t) - 1); d = (pohja.G["spine05"][a:b + 1] @ L2.Z).mean(0); palat[0]["suunta"] = math.degrees(math.atan2(d[0], d[2]))
        k = int(np.searchsorted(t, q["vaihto"][0])); P0, P = pohja.P(), tee().P(); d = sum(P0[f"toe2-1.{p}"][k] - P[f"toe2-1.{p}"][k] for p in "LR") / 2; palat[0]["siirto"] = (d[0], -d[2])
    return L2.kadet(tee(), .86)


def kasi(e, h, t, p, nimi, ajat, pois):
    """Yksi käsivarsi toisesta tallenteesta rintakehään nähden, muu keho kohtauksen omasta: edellisessä otoksessa kohotettu käsi laskee leikkauksen yli. pois = (alku, loppu): milloin käsi on taas oman tallenteensa varassa."""
    L2 = _reitit(); x, _ = L2.pala(h.luut, dict(tallenne=nimi, ajat=ajat), t); w = 1 - L2._p(*pois, t); R = e.G["spine01"] @ np.transpose(x.G["spine01"], (0, 2, 1))
    for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"): l = f"{l}.{p}"; U, _, V = np.linalg.svd(e.G[l] * (1 - w)[:, None, None] + (R @ x.G[l]) * w[:, None, None]); e.G[l] = U @ V


def esitys(q, o, h, linnut=None):
    """linnut(k, t) -> (x, y, z) joutsenen pää, jos hän katsoo lintua. kuoppa = (hetki, jalka, syvyys): pohja loppuu juuri sen askelen alta. Askelen paikka haetaan ensin tasaisella pohjalla, ja reuna tulee sen eteen (rantavesi.KUOPPA, sama pohja Blenderissä)."""
    if q.get("kuoppa"):
        t0, p, syv = q["kuoppa"]; RV.KUOPPA, RV.SORTUMA = None, 0.0; P = _esitys(q, o, h, linnut).P(); i = int(np.argmin(np.abs(np.asarray(o.t) - t0))); v, a = P[f"toe2-1.{p}"][i], P["root"][max(i - 24, 0)]; k = math.atan2(v[0] - a[0], v[2] - a[2]); RV.KUOPPA = (float(v[0] - .17 * math.sin(k)), float(-v[2] + .17 * math.cos(k)), math.degrees(k), syv)
    return _esitys(q, o, h, linnut)


def _esitys(q, o, h, linnut):
    nimi, ka = q["liike"]; su = math.radians(q["suunta"]); T0 = q["t"][0]
    if nimi == "palat": e = reitilla(q, o, h)
    elif nimi == "seiso": e = seiso(o, h, su)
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
    if nimi != "palat":
        P = e.P(); i = int(np.clip(round((q.get("ankkuri", T0) - T0) * 24), 0, e.n - 1)); kes = (P["foot.L"] + P["foot.R"])[i] / 2; e.L = e.L - kes * [1, 0, 1] + np.array([q["paikka"][0], 0, -q["paikka"][1]])
        P = e.P(); x, z = P["root"][:, 0] if "root" in P else e.L[:, 0], P["root"][:, 2] if "root" in P else e.L[:, 2]; e.L[:, 1] += M.gauss(maa(x, -z), 7) - .026
        if nimi != "111_33": _reitit().kadet(e, .86)                                     # vapaat kädet kylkien ja paidan ulkopuolelle: tämä puuttui kohtauksesta 1, ja kädet olivat paidan ja housujen sisällä. Heittoon ei kosketa
        if "palat" in q:
            r = reitilla(q, o, h, e); u = np.clip((np.asarray(o.t) - q["vaihto"][0]) / (q["vaihto"][1] - q["vaihto"][0]), 0, 1); u = u * u * (3 - 2 * u); e.sekoita_asentoon(r, u)
    if "kasi" in q: kasi(e, h, np.asarray(o.t, float), *q["kasi"]); _reitit().kadet(e, .86)
    if q.get("katso"):
        Q, W = np.zeros((e.n, 3)), np.zeros(e.n)
        for a, kohde, *ke in q["katso"]:                                                  # kolmas luku: kuinka kauan katse siirtyy (s)
            u = np.clip((np.asarray(o.t) - a) / (ke[0] if ke else .45), 0, 1); u = (u * u * (3 - 2 * u))[:, None] if a > T0 + .01 else (np.asarray(o.t) >= a - 1)[:, None].astype(float)
            if kohde is None: W = W * (1 - u[:, 0]); continue                                  # pää niin kuin tallenteessa
            c = np.array([linnut(kohde, t) if isinstance(kohde, int) else kohde for t in o.t], float); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1); Q, W = Q * (1 - u) + c * u, np.maximum(W, u[:, 0])
        e.katso(Q, .85 * W)
    return e
