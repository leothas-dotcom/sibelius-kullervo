"""Kohtauksen 2 liike: poika (A-H) ja mies, josta näkyy vain varjo. Asennot tulevat tallenteista sellaisinaan; täällä ne vain asetetaan aikaan (otokset.py: liike), paikkaan ja maan pinnalle, ja pää kääntyy katsomaan sitä, mitä otoksessa lukee.
esitys(nimi, o, h) = pojan liike, mies(o) = miehen liike, mies_nayttamolle(o) = mies Blenderiin niin, että hänestä näkyy vain varjo. Kaksi ensimmäistä toimivat myös ilman Blenderiä: o tarvitsee vain hetket o.t ja h luuston h.luut (varjo.py)."""
import importlib.util
import json
import math
import pathlib
import sys

import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(J / "osa2/kohtaus1"), str(J / "elokuva")) if p not in sys.path]
import keho as K
import liike as M
import poika8_muoto                                                                      # noqa: F401  (pojan mitat)

if "k2_otokset" not in sys.modules: _s = importlib.util.spec_from_file_location("k2_otokset", J / "osa2/kohtaus2/otokset.py"); sys.modules["k2_otokset"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["k2_otokset"])
OT = sys.modules["k2_otokset"]
ASKELEET = json.load(open(J / "osa2/musiikki/askeleet.json", encoding="utf8"))["nappaykset"]
Z, Y = np.array([0, 0, 1.0]), np.array([0, 1.0, 0])
_p = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1))


class Tasattu:
    """Tallenteissa toisen jalan pohja on 16-21 mm toista ylempänä (mittalaitteen virhe). Ilman tätä toinen jalka laahaa ja toinen potkaisee: hän ontuu (mitattu 27.12.2026). Kumpikin nilkka siirretään oman tukivaiheensa mediaanin verran ennen lukitusta."""
    def lukitse_jalat(self, liike):
        P = self.P()
        for p in "LR": il = self._ilmaa(P, p); d = np.zeros((self.n, 3)); d[:, 1] = -np.median(il[il < np.percentile(il, 40)]); self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], P[f"foot.{p}"] + d, np.ones(self.n), self.G[f"upperleg01.{p}"] @ Z)
        return super().lukitse_jalat(liike)


class Ketju(Tasattu, M.Esitys):
    """Tallenteen pätkiä peräkkäin omassa vauhdissaan. osat = [(tallenne, kartta [(musiikki, tallenne), ...], peilinä, liitos s)]: osa alkaa karttansa ensimmäisestä hetkestä ja vaihtuu edelliseen pehmeästi liitoksen aikana, kun jalat ovat samassa vaiheessa.
    Jokainen pätkä käännetään kulkemaan suoraan eteenpäin ja jatkaa siitä, missä edellinen on."""
    def __init__(self, luut, osat, t, suunta=0.0):
        self.luut, self.t = luut, np.asarray(t, float); self.n = n = len(self.t); self.G = None
        for nimi, ka, peili, li in osat:
            a = ka[0][0]; m = np.flatnonzero((self.t >= a - li) if self.G is not None else self.t > -9e9); pit = len(K.lue_bvh(nimi)["R"]) / 120 - .03
            if not len(m): continue
            tb = np.interp(self.t[m], [q[0] for q in ka], [q[1] for q in ka]); tb = np.where(self.t[m] < a, ka[0][1] + self.t[m] - a, tb); tb = np.clip(tb, .01, pit)
            e = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], tb, lukitse=False, kierto_alku=0.0)
            if peili: F = np.diag([-1.0, 1, 1]); v = lambda l: l[:-1] + {"L": "R", "R": "L"}[l[-1]] if l[-2:] in (".L", ".R") else l; e.G = {v(l): F @ g @ F for l, g in e.G.items()}; e.L = e.L * [-1, 1, 1]
            q = np.linspace(min(x[1] for x in ka), max(x[1] for x in ka), 60); u = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], q, lukitse=False, kierto_alku=0.0); d = u.L[-1] - u.L[0]; f = (u.G["spine05"] @ Z).mean(0); d = d if np.hypot(d[0], d[2]) > 1.0 else f      # kulkusuunta, seisovalla rinnan suunta
            R = M.Ry(np.array(-math.atan2(d[0] * (-1 if peili else 1), d[2]))); G, L = {l: R @ g for l, g in e.G.items()}, e.L @ R.T
            if self.G is None: self.G, self.L = {l: g.copy() for l, g in G.items()}, L * 1.0; continue
            i = int(np.searchsorted(self.t, a - 1e-6)); i = min(i, n - 1); k = i - m[0]; L = L + (self.L[i] - L[min(k, len(L) - 1)]) * [1, 0, 1]; w = _p(a - li, a + li, self.t[m]) if li else np.ones(len(m))
            for l in self.G: A = self.G[l][m] * (1 - w)[:, None, None] + G[l] * w[:, None, None]; U, _, V = np.linalg.svd(A); self.G[l][m] = U @ V
            self.L[m] = self.L[m] * (1 - w)[:, None] + L * w[:, None]
        S = M.Ry(np.array(suunta)); self.G = {l: S @ g for l, g in self.G.items()}; self.L = self.L @ S.T; self.lukitse_jalat(osat[0][0])


class PojanKavely(Tasattu, M.Kavely):
    """Sama kävely kuin I osassa, mutta käsien väistö tehdään myöhemmin pojan mitoilla (kadet), ja jakso = kuinka mones tallenteen itseään toistavista pätkistä kävellään."""
    def __init__(self, luut, liike, *a, jakso=0, **k):
        alkup = M._askelikko; M._askelikko = lambda l, lu, n=4: alkup(l, lu, n)[jakso:jakso + 1]
        try: super().__init__(luut, liike, *a, **k)
        finally: M._askelikko = alkup
    def kadet_irti(self, *a, **k): return self


def kadet(e, koko=.80):
    """Vapaat kädet eivät mene kylkien eivätkä reisien sisään. Sama moottorin väistö kuin aikuisella (liike.kadet_irti), mutta se on mitoitettu aikuisen villapaidalle: poika suurennetaan laskun ajaksi aikuisen kokoiseksi, joten kädet jäävät hänellä yhtä lähelle kylkiä. Kulma on ainoa, mikä muuttuu."""
    q = object.__new__(M.Esitys); q.__dict__.update(e.__dict__); q.luut = {l: dict(d, paa=d["paa"] / koko, loppu=d["loppu"] / koko) for l, d in e.luut.items()}; q.L = e.L / koko; q.G = dict(e.G); q.kadet_irti(); e.G = q.G; return e


def lantio_edessa(e, a, b):
    """Kuinka paljon (m) lantio on nilkkojen edessä, kun hän seisoo hetkien a ja b välissä. Oikealla ihmisellä noin 2,5 cm; loput on mittalaitteen vakiovirhettä."""
    m = (e.t >= a) & (e.t <= b); P = e.P(); f = (e.G["spine05"][m] @ Z).mean(0) * [1, 0, 1]; f /= np.linalg.norm(f); return float((((P["upperleg01.L"] + P["upperleg01.R"] - P["foot.L"] - P["foot.R"])[m] / 2) @ f).mean())


def jalat_suoriksi(e, taakse=0.0, osuus=.75, raja=.985):
    """Kävelevän tallenteen sama vakiovirhe kuin nollaa(): lantio on taakse (m) verran liian edessä ja polvet koko ajan liikaa koukussa. Lantio siirtyy taakse ja nousee sen verran, että kantava jalka melkein suoristuu; jalkaterät pysyvät täsmälleen paikoillaan."""
    P = e.P(); jal = {p: P[f"foot.{p}"].copy() for p in "LR"}; f = M.gauss((e.G["spine05"] @ Z) * [1, 0, 1], 6); e.L = e.L - f / np.linalg.norm(f, axis=1, keepdims=True) * taakse; P = e.P(); oik = np.linalg.norm(P["lowerleg01.L"][0] - P["upperleg01.L"][0]) + np.linalg.norm(P["foot.L"][0] - P["lowerleg01.L"][0]); k = []
    for p in "LR": d = P[f"upperleg01.{p}"] - jal[p]; k.append(np.sqrt(np.clip((raja * oik) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, .01, None)) - d[:, 1])
    k = np.clip(np.minimum(*k), 0, None); k = np.min([np.r_[np.full(max(0, -q), k[0]), k[max(0, q):e.n + min(0, q)], np.full(max(0, q), k[-1])] for q in range(-2, 3)], 0); e.L[:, 1] += osuus * M.gauss(k, 2.5)
    for p in "LR": e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], jal[p], np.ones(e.n), e.G[f"upperleg01.{p}"] @ Z)
    return e


def edestakaisin(nimi, t0, t1, a, b):
    """Seisova pätkä a-b omassa vauhdissaan edestakaisin koko otoksen ajan (tallennetta ei venytetä)."""
    d = b - a; return (nimi, [(t0 - .3 + j * d, b if j % 2 else a) for j in range(int((t1 - t0 + .6) / d) + 2)], False, 0)


def nollaus(e, polvet=True, nosto=0.0, osa=None):
    """Mittalaitteen vakiovirhe pois, liike jää: pää on tallenteissa 113, 142 ja 91 vakiokulman verran vinossa kaulaan nähden, ja polvet ovat koukussa (polvet=True seisovalle, ("kavely", a, b) kävelevälle, joka seisoo hetkien a ja b välissä, tai ("kavely", virhe m), False = ei kosketa). nosto = mihin pää keskimäärin osoittaa (rad ylös). Sama korjaus kuin kohtauksessa 1."""
    if isinstance(polvet, tuple): jalat_suoriksi(e, max(0, lantio_edessa(e, *polvet[1:]) - .025) if len(polvet) > 2 else polvet[1])
    elif polvet: e.nollaa()
    n = e.n; N = np.transpose(e.G["neck01"], (0, 2, 1)) @ e.G["head"]; U, _, V = np.linalg.svd(N[osa if osa is not None else slice(None)].mean(0)); H = e.G["neck01"] @ N @ (U @ V).T; f = np.median(H[:, :, 2] @ Y)
    H = H @ M.kierto_akselista(np.tile(np.array([1.0, 0, 0]), (n, 1)), np.full(n, math.asin(f) - nosto)); e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H @ np.transpose(e.G["head"], (0, 2, 1))); return e


def tulija(t):
    """Miehen kasvojen paikka hetkellä t (x, y, z): sinne poika katsoo."""
    x, y = OT.mies_xy(t); return x, y, 1.66 + float(OT.korkeus("niitty", x, y))


def esitys(nimi, o, h):
    """Pojan liike otoksessa nimi (OT.OTOKSET[nimi]["liike"])."""
    q = OT.OTOKSET[nimi]; t = np.asarray(o.t, float); su = math.radians(q["suunta"]); T0, T1 = float(t[0]), float(t[-1])
    if q["liike"][0] == "kavely":                                                        # jokainen kannan osuma basson näppäykseen
        _, nimi_, a, b, pit, jakso = q["liike"]; is_ = [x["t"] for x in ASKELEET if a < x["t"] < b]; e = PojanKavely(h.luut, nimi_, is_, t, suunta=su, askelia=4, pituus=pit, kumara=q.get("kumara", .02), siemen=3, vasen_ensin=q.get("vasen", False), jakso=jakso)
    else: e = Ketju(h.luut, [edestakaisin(x[1], T0, T1, *x[2:4]) if x[0] == "seisoo" else x for x in q["liike"]], t, su)
    if "nolla" in q: nollaus(e, *q["nolla"])
    kadet(e, q.get("kadet", .80))
    th, (px, py) = q["ankkuri"]; P = e.P(); i = int(np.clip(round((th - T0) * 24), 0, e.n - 1)); kes = (P["foot.L"] + P["foot.R"])[i] / 2 if q.get("jaloista", True) else P["root"][i]; e.L = e.L - kes * [1, 0, 1] + np.array([px, 0, -py])
    r = e.P()["root"]; e.L[:, 1] += M.gauss(np.asarray(OT.korkeus(q["maa"], r[:, 0], -r[:, 2]), float), 7) - OT.JALKA
    if q.get("katso"):
        Q, W = np.zeros((e.n, 3)), np.zeros(e.n)
        for a, kohde, voima in q["katso"]:
            u = _p(a, a + .55, t) if a > T0 + .01 else np.ones(e.n); c = np.array([tulija(x) if kohde == "tulija" else kohde for x in t], float); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1); Q, W = Q * (1 - u)[:, None] + c * u[:, None], W * (1 - u) + voima * u
        e.katso(Q, W)
    return e


# ---------- mies: vain varjo ----------

def mies_luut(): return K.lue_luusto(K.lue_keho("aikuinen")["v"].astype(float))[0]


def mies(o, luut=None):
    """Miehen kävely tallenteesta 104_02 omassa vauhdissaan, tasaisesti OT.MIES_V. Hän kulkee reittiä OT.mies_xy: ensin suoraan polkua, lopussa pojan ympäri. Sama hetki antaa aina saman asennon, joten varjo jatkuu leikkausten yli. Asento lasketaan koko matkalta ja otokseen leikataan siitä pala."""
    t = np.asarray(o.t, float); n0, n1 = int(max(0, t[0] - 87) * 24), int(max(0, 119 - t[-1]) * 24); tt = np.r_[t[0] - np.arange(n0, 0, -1) / 24, t, t[-1] + np.arange(1, n1 + 1) / 24]; luut = luut or mies_luut()
    D = M._askelikko("104_02", luut, 4)[0][3] / 4; dt = D / OT.MIES_V; is_ = OT.MIES_ASKEL + np.arange(-60, 60) * dt; e = M.Kavely(luut, "104_02", list(is_), tt, suunta=0.0, askelia=4, pituus=1.0, kumara=.03, siemen=5)
    e.L[:, 2] += OT.MIES_V * (tt.mean() - OT.MIES_T0) - e.L[:, 2].mean()                    # z = kuljettu matka hetkestä MIES_T0
    e.L[:, 0] -= e.L[:, 0].mean()                                                        # kaartuva reitti: koko keho ja molemmat jalat viedään polun kaarelle. Maassa oleva jalka pysyy yhdessä kohdassa myös kaarteessa, joten hän ei liu'u
    def kaari(z):
        S = np.clip(z, OT.RATA["s"][0], OT.RATA["s"][-1]); x, y = np.interp(S, OT.RATA["s"], OT.RATA["x"]), np.interp(S, OT.RATA["s"], OT.RATA["y"]); return x, y, np.interp(S, OT.RATA["s"], OT.RATA["su"])
    def viedaan(p): x, y, a = kaari(p[:, 2]); return np.stack([x + p[:, 0] * np.cos(a), p[:, 1], -y - p[:, 0] * np.sin(a)], 1), a
    P = e.P(); jalat = {p: viedaan(P[f"foot.{p}"]) for p in "LR"}; e.L, a = viedaan(e.L); a = M.gauss(a, 4); lepo = {l: g for l, g in e.G.items()}; e.G = {l: M.Ry(a) @ g for l, g in e.G.items()}
    for p in "LR":
        ko, b = jalat[p]; e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], ko, np.ones(e.n), e.G[f"upperleg01.{p}"] @ Z)
        for l in e.G:
            if l == f"foot.{p}" or l.startswith("toe") and l.endswith(p): e.G[l] = M.Ry(b) @ lepo[l]
    e.L[:, 1] += M.gauss(np.asarray(OT.korkeus("niitty", e.L[:, 0], -e.L[:, 2]), float), 7); m = slice(n0, n0 + len(t)); e.G, e.L, e.t, e.n = {l: g[m] for l, g in e.G.items()}, e.L[m], t, len(t); return e


def hattu():
    """Leveälierinen huopahattu ja sen alla paksu, niskaan leikattu tukka pään omissa lepomitoissa (kehon akselit): (kärjet, tahot). Vain varjoa varten; tukka on vähän päätä leveämpi, jotta pojan kasvot peittyvät."""
    pa = mies_luut()["head"]["paa"]; n = 32; a = np.linspace(0, 2 * np.pi, n, endpoint=False); R = [(.02, .190), (.080, .186), (.100, .165), (.106, .085), (.150, .080), (OT.HATTU, .066), (OT.HATTU, .060), (.108, .072), (.110, .02), (.108, -.06), (.098, -.115), (.02, -.12)]
    V = np.concatenate([np.stack([r * .96 * np.sin(a), np.full(n, y), .010 + r * 1.05 * np.cos(a)], 1) for r, y in R]) + pa; F = np.array([q for k in range(len(R) - 1) for b in range(n) for q in ((k * n + b, k * n + (b + 1) % n, (k + 1) * n + (b + 1) % n), (k * n + b, (k + 1) * n + (b + 1) % n, (k + 1) * n + b))] + [(0, b, b + 1) for b in range(1, n - 1)]); return V, F


def mies_nayttamolle(o):
    """Mies Blenderiin: aikuisen keho (sama kuin I osan Kullervo) ja hattu, kävely mies(o). Kamera, heijastukset ja epäsuora valo eivät näe häntä, vain hänen varjonsa lankeaa. Palauttaa (hahmo, hattu)."""
    import bpy
    import hahmo as H
    import nayttamo as N
    import paikat as Q
    h = H.Ihminen("aikuinen", 1, hiukset=.01, asu="jaa", nimi="Mies"); h.esita(mies(o, h.luut), o.ruudut, kourat=.35); V, F = hattu(); ob = Q.verkko("Mies_hattu", V @ H.C.T, F, N.aine("Hattu", (.05, .05, .05), .9)); ob.vertex_groups.new(name="head").add(list(range(len(V))), 1.0, "REPLACE"); h._luuta_pitkin(ob, 0)
    h.hius.hide_render = h.hius.hide_viewport = True; h.osat = [q for q in h.osat if q is not h.hius] + [ob]
    for q in h.osat:
        q.visible_shadow = True
        for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"): setattr(q, a, False)
    return h, ob
