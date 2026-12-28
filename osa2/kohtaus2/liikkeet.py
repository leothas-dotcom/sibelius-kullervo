"""Kohtauksen 2 liike: yksi poika. Asennot tulevat tallenteista sellaisinaan; täällä ne vain asetetaan aikaan (otokset.py: liike), paikkaan ja maan pinnalle, ja pää kääntyy katsomaan sitä, mitä otoksessa lukee.
esitys(nimi, o, h) = pojan liike; toimii myös ilman Blenderiä: o tarvitsee vain hetket o.t ja h luuston h.luut (tikku.py piirtää ja mittaa).
A, C: Ketju ja PojanKavely (maalattu, ei muuteta). B, L, P, K, T, U, O, W, V: Reitti (liike = lista sanakirjoja). Otos, jolla on jatkaa = "P", kuuluu samaan yhtäjaksoiseen liikkeeseen kuin P: liike lasketaan koko matkalta ja otokseen leikataan siitä pala, joten asento, paikka ja askel jatkuvat leikkauksen yli."""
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
sys.path.insert(0, str(J / "osa2/musiikki"))
import levy
ASKELEET = levy.lue(levy.mitta("askeleet"))["nappaykset"]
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


# ---------- niityn otokset L, P, K, T, U, O, V: tallenteen pätkiä peräkkäin reitillä ----------

# Mittalaitteen vakiovirhe tallenteittain: hetket, joina ihminen katsoo suoraan eteensä, ja mihin pää silloin osoittaa (rad ylös). Pää korjataan koko pätkässä saman verran, joten liike jää
SUORA = {"09_01": (.02, 1.10, 0.0), "16_45": (.02, 1.00, 0.0), "35_17": (.02, 1.30, 0.0), "104_53": (1.0, 2.4, 0.0), "143_01": (.02, .78, 0.0), "143_36": (.5, 1.8, 0.0), "79_72": (.02, .45, 0.0), "113_16": (2.3, 5.6, 0.0), "40_10": (.02, .35, 0.0), "40_11": (.02, .35, 0.0), "74_04": (.02, .6, -.10), "74_10": (.2, .9, 0.0), "74_11": (.02, .8, 0.0), "143_03": (.02, .9, 0.0), "143_02": (1.1, 1.65, 0.0), "104_09": (2.4, 2.85, 0.0), "104_57": (2.4, 3.1, 0.0), "127_21": (1.7, 2.2, 0.0), "16_33": (.1, 2.3, 0.0), "91_18": (.02, 1.5, 0.0), "69_16": (.1, 7.5, 0.0), "82_08": (3.2, 8.1, 0.0), "143_25": (.02, .4, 0.0), "23_04": (.15, .7, 0.0), "111_33": (10.2, 12.2, 0.0), "142_01": (7.0, 11.0, -.05)}
_tieto = {}
_suunta = lambda g: np.arctan2((g @ Z)[..., 0], (g @ Z)[..., 2])
_kulma = lambda x: (x + np.pi) % (2 * np.pi) - np.pi


def tieto(luut, nimi):
    """Tallenteesta kerran, 60 kertaa sekunnissa: milloin kumpikin jalkapohja on maassa, pohjien korkeusvirhe ja pään vakiovirhe (kierto pään omissa akseleissa)."""
    if nimi not in _tieto:
        t = np.arange(.01, len(K.lue_bvh(nimi)["R"]) / 120 - .03, 1 / 60); e = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], t, lukitse=False, kierto_alku=0.0); P = e.P(); ma, vi = {}, {}; vauhti = np.linalg.norm(np.gradient(M.gauss(e.L * [1, 0, 1], 4), axis=0), axis=1) * 60
        for p in "LR": il = e._ilmaa(P, p); v = np.linalg.norm(np.gradient(M.gauss(P[f"toe2-1.{p}"], 1.0), axis=0), axis=1) * 60; ma[p] = (v < .45 + .22 * np.minimum(vauhti, 3)) & (il < np.percentile(il, 15) + .04); q = il[ma[p] & (v < .25)]; vi[p] = float(np.median(q)) if len(q) > 5 else 0.0
        if nimi not in SUORA: _tieto[nimi] = dict(t=t, ma=ma, virhe=vi, paa=np.eye(3)); return _tieto[nimi]      # makaa, istuu, kaatuu: pää niin kuin tallenteessa
        a, b, nosto = SUORA[nimi]; m = (t >= a) & (t <= b); U, _, V = np.linalg.svd((M.Ry(-_suunta(e.G["spine05"][m])) @ e.G["head"][m]).mean(0)); _tieto[nimi] = dict(t=t, ma=ma, virhe=vi, paa=(U @ V).T @ M.kierto_akselista(np.array([1.0, 0, 0]), np.array(-nosto)))
    return _tieto[nimi]


def pala(luut, x, t):
    """Yksi pätkä tallennetta omassa vauhdissaan ja omassa suunnassaan (0 = +z): (esitys, {jalka: onko maassa}).
    x: tallenne · ajat = [(musiikki, tallenne), ...] tai ("seisoo", a, b, alku) = pätkä a-b edestakaisin · peili · oma = (a, b): tallenteen hetket, joiden välillä rinta osoittaa pätkän suuntaan (muuten kulkusuunta) · polvet = seisovan mittalaitevirhe pois · suorista = sama kävelevälle: lantio näin paljon (m) taakse ja ylös · rauha = paikallaan seisovan mittauskohinan tasoitus (s)."""
    nimi, ka = x["tallenne"], x["ajat"]; T = tieto(luut, nimi); pit = T["t"][-1]
    if ka[0] == "seisoo": _, a, b, al = ka; u = ((t - al) / (b - a)) % 2; tb, vali = a + (b - a) * np.where(u > 1, 2 - u, u), (a, b)
    else: q = np.array(ka, float); jyrkkyys = np.diff(q[:, 1]) / np.diff(q[:, 0]); tb = np.interp(t, q[:, 0], q[:, 1]) + np.minimum(t - q[0, 0], 0) * jyrkkyys[0] + np.maximum(t - q[-1, 0], 0) * jyrkkyys[-1]; vali = (q[:, 1].min(), q[:, 1].max())
    tb = np.clip(tb, .01, pit); e = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], tb, lukitse=False, kierto_alku=0.0, rauha=x.get("rauha", 0) if len(t) > 12 else 0); e.t = np.asarray(t, float); P = e.P(); ma = {p: np.interp(tb, T["t"], T["ma"][p].astype(float)) > .5 for p in "LR"}
    for p in "LR": nilkka(e, p, P[f"foot.{p}"] - np.array([0, T["virhe"][p], 0]))
    e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, e.G["head"] @ T["paa"] @ np.transpose(e.G["head"], (0, 2, 1)))
    if x.get("oma") or ka[0] == "seisoo": u = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], np.linspace(*x.get("oma", vali), 24), lukitse=False, kierto_alku=0.0); d = (u.G["spine05"] @ Z).mean(0)
    else: u = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], np.array(vali), lukitse=False, kierto_alku=0.0); d = u.L[-1] - u.L[0]
    R = M.Ry(np.array(-math.atan2(d[0], d[2]))); e.G = {l: R @ g for l, g in e.G.items()}; e.L = e.L @ R.T
    if x.get("peili"): F = np.diag([-1.0, 1, 1]); v = lambda l: l[:-1] + {"L": "R", "R": "L"}[l[-1]] if l[-2:] in (".L", ".R") else l; e.G = {v(l): F @ g @ F for l, g in e.G.items()}; e.L = e.L * [-1, 1, 1]; ma = {"L": ma["R"], "R": ma["L"]}
    if x.get("polvet"): e.nollaa()
    if "suorista" in x: jalat_suoriksi(e, x["suorista"])
    return e, ma


def nilkka(e, p, kohta): e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], kohta, np.ones(e.n), e.G[f"upperleg01.{p}"] @ Z)


def tuen_ympari(L, jal, ma, th):
    """Lantion rata, kun pätkä kääntyy kulman th(t) verran sen jalan ympäri, joka on maassa: tukijalka kiertyy päkiällä eikä liu'u. Ilmassa vain kulkusuunta kääntyy."""
    R = M.Ry(th); W = L.copy(); W[0] = R[0] @ L[0]
    for i in range(1, len(L)): w = [float(ma[p][i]) for p in "LR"]; f0, f1 = (sum(a * jal[p][k] for a, p in zip(w, "LR")) / sum(w) if sum(w) else L[k] for k in (i - 1, i)); W[i] = W[i - 1] + R[i] @ (L[i] - f1) - R[i - 1] @ (L[i - 1] - f0) + R[i] @ (f1 - f0)
    W[:, 1] = L[:, 1]; return W


_iho = {}


def _kehon_pinta(luut):
    """Joka viides vartalon kärki ja sen luupainot (ilman Blenderiä): sillä mitataan, mihin makaava tai istuva keho koskee."""
    if not _iho:
        k = K.lue_keho("poika8"); _, pa = K.lue_luusto(k["v"].astype(float)); n = K.VARTALO_N; v = k["v"][:n].astype(float)[::5]; ni = list(luut); W = np.zeros((n, len(ni)), np.float32)
        for j, l in enumerate(ni):
            for i, w in pa.get(l, []):
                if i < n: W[int(i), j] = w
        W = W[::5]; j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); _iho.update(v=v, j=j, w=w / (w.sum(1, keepdims=True) + 1e-9), ni=ni)
    return _iho


def lepaa_maassa(e, paino, kor, painuma=.006):
    """Makaava, istuva tai kaatunut: koko keho kallistuu maan pinnan suuntaan ja laskeutuu niin, että sen alin kohta painuu heinään painuman verran. paino (0-1) = milloin hän on maassa; muulloin jalat hoitavat korkeuden."""
    m = np.flatnonzero(paino > .001)
    if not len(m): return e
    P = e.P(); r = P["root"]; d = .5; kx, kz = (kor(r[:, 0] + d, r[:, 2]) - kor(r[:, 0] - d, r[:, 2])) / (2 * d), (kor(r[:, 0], r[:, 2] + d) - kor(r[:, 0], r[:, 2] - d)) / (2 * d); n = np.stack([-M.gauss(kx, 6), np.ones(e.n), -M.gauss(kz, 6)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); ak = np.cross(np.tile(Y, (e.n, 1)), n); s = np.linalg.norm(ak, axis=1); R = M.kierto_akselista(ak / (s[:, None] + 1e-9), np.arcsin(np.clip(s, 0, 1)) * paino)
    e.G = {l: R @ g for l, g in e.G.items()}; b = _kehon_pinta(e.luut); P = K.nivelet(e.luut, K.taydenna(e.luut, dict(e.G), e.n), e.L); G = K.taydenna(e.luut, dict(e.G), e.n); vali = np.zeros(e.n)
    for i in m: Ri = np.stack([G[l][i] for l in b["ni"]]); Ti = np.stack([P[l][i] - G[l][i] @ e.luut[l]["paa"] for l in b["ni"]]); v = np.einsum("nk,nkab,nb->na", b["w"], Ri[b["j"]], b["v"]) + np.einsum("nk,nka->na", b["w"], Ti[b["j"]]); vali[i] = float((v[:, 1] - kor(v[:, 0], v[:, 2])).min())
    k = np.interp(np.arange(e.n), m, vali[m]); k = np.minimum(M.gauss(k, 1.5), k + .004); e.L = e.L.copy(); e.L[:, 1] -= (k + painuma) * paino; return e


class Reitti(M.Esitys):
    """Tallenteen pätkiä peräkkäin niityllä. Jokaisella pätkällä on suunta (0 = -y, 90 = +x, 180 = +y). kaarre = (alku, loppu): pätkä alkaa siitä, mihin rinta edellisessä jäi, ja kääntyy sinä aikana omaan suuntaansa tukijalkansa ympäri. Pätkä jatkaa edellisen tukijalan kohdalta.
    kierto = [(hetki, astetta), ...]: kaarre juoksun aikana suunnan lisäksi. siirto = (x, y): seuraava askel osuu näin paljon sivuun. irti = (alku, loppu): jalkoja ei lukita, kun hän vaihtaa asentoa rungon takana piilossa.
    paikka = jalkojen keskikohta: ensimmäisellä pätkällä, ja myöhemmin vain, kun hän on piilossa. ankkuri = (hetki, jalka, paikka): koko rata siirretään niin, että päkiä on silloin täsmälleen siinä (potku). Jalat lukitaan maahan vasta lopuksi askel kerrallaan, joten hypyssä keho saa olla ilmassa."""
    def __init__(self, luut, palat, t, maa="niitty", ankkuri=None, alusta=()):
        self.luut, self.t = luut, np.asarray(t, float); n = self.n = len(self.t); self.G, self.maa = None, maa; self.lepo = np.zeros(n)      # lepo: pätkä, jossa maassa=True (makaa, istuu, kaatuu)
        for x in palat:
            li, a = x.get("li", .12), x["alku"] if "alku" in x else float(self.t[0]); m = np.arange(n) if self.G is None else np.flatnonzero(self.t >= a - li)
            if not len(m): continue
            tt, su = self.t[m], math.radians(x["suunta"])
            if x["tallenne"] == "kavely": e = PojanKavely(luut, x["mista"], x["ajat"], tt, suunta=0.0, askelia=4, pituus=x.get("pituus", .78), kumara=.02, siemen=3, vasen_ensin=x.get("vasen", False), jakso=x.get("jakso", 0)); jalat_suoriksi(e, .06); P = e.P(); ma = {p: np.linalg.norm(np.gradient(P[f"toe2-1.{p}"], axis=0), axis=1) * 24 < .35 for p in "LR"}
            else: e, ma = pala(luut, x, tt)
            P = e.P(); k = int(np.clip(np.searchsorted(tt, a - 1e-6), 0, len(tt) - 1)); i, th = m[k], np.full(len(m), su)
            if self.G is not None and "kaarre" in x: th = su + _kulma(_suunta(self.G["spine05"][i]) - _suunta(e.G["spine05"][k]) - su) * (1 - _p(*x["kaarre"], tt))
            if "kierto" in x: q = np.array(x["kierto"], float); th = th + np.radians(sum((q[j + 1, 1] - q[j, 1]) * _p(q[j, 0], q[j + 1, 0], tt) for j in range(len(q) - 1)) + q[0, 1])
            if x.get("maassa"): ma = {p: np.zeros(len(tt), bool) for p in "LR"}
            if "irti" in x: ma = {p: ma[p] & ~((tt > x["irti"][0]) & (tt < x["irti"][1])) for p in "LR"}
            e.L = tuen_ympari(e.L, {p: P[f"toe2-1.{p}"] for p in "LR"}, ma, th); R = M.Ry(th); e.G = {l: R @ g for l, g in e.G.items()}; P = e.P()
            if "paikka" in x:
                if self.G is not None and ankkuri: self._ankkuri(*ankkuri); ankkuri = None
                e.L = e.L - (P["foot.L"] + P["foot.R"])[k] / 2 * [1, 0, 1] + np.array([x["paikka"][0], 0, -x["paikka"][1]])
            elif self.G is not None: P0 = self.P(); w = {p: .02 + float(self.ma[p][i] > .5 and ma[p][k]) for p in "LR"}; e.L = e.L + sum(w[p] * (P0[f"toe2-1.{p}"][i] - P[f"toe2-1.{p}"][k]) for p in "LR") / sum(w.values()) * [1, 0, 1]
            if "siirto" in x: e.L = e.L + np.array([x["siirto"][0], 0, -x["siirto"][1]])
            if self.G is None: self.G, self.L, self.ma = e.G, e.L, {p: ma[p].astype(float) for p in "LR"}; self.lepo[:] = float(bool(x.get("maassa"))); continue
            w = _p(a - li, a + li, tt)
            for l in self.G: U, _, V = np.linalg.svd(self.G[l][m] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None]); self.G[l][m] = U @ V
            self.L[m] = self.L[m] * (1 - w)[:, None] + e.L * w[:, None]; mw = _p(x["maassa"][0], x["maassa"][1], tt) if isinstance(x.get("maassa"), tuple) else w; self.lepo[m] = self.lepo[m] * (1 - w) + mw * bool(x.get("maassa"))
            for p in "LR": self.ma[p][m] = self.ma[p][m] * (1 - w) + ma[p] * w
        if ankkuri: self._ankkuri(*ankkuri)
        self.askeleet(alusta); lepaa_maassa(self, self.lepo, lambda x, z: np.asarray(maa(x, -z) if callable(maa) else OT.korkeus(maa, x, -z), float))

    def _ankkuri(self, th, p, kohta): i = int(np.abs(self.t - th).argmin()); self.L = self.L + np.array([kohta[0], 0, -kohta[1]]) - self.P()[f"toe2-1.{p}"][i] * [1, 0, 1]

    def askeleet(self, alusta=()):
        """Jokainen askel paikalleen: kun jalka on maassa, varpaan tyvi pysyy yhdessä kohdassa ja pohja maan pinnassa. Askelten välissä korjaus liukuu edellisestä seuraavaan, joten jalka ei nykäise. alusta = [(alku, loppu, jalka, korkeus, kallistus)]: jalka on laudan päällä."""
        for t0, t1, p, _, kulma in alusta:                                                  # jalkaterä laudan kallistukseen niin pitkäksi aikaa kuin se painaa lautaa
            R = M.kierto_akselista(np.tile(Z, (self.n, 1)), math.radians(kulma) * _p(t0 + .03, t0 + .09, self.t) * (1 - _p(t1 - .10, t1, self.t))); self.G.update({l: R @ g for l, g in self.G.items() if l == f"foot.{p}" or l.startswith("toe") and l.endswith("." + p)})
        n = self.n; P = self.P(); kor = lambda v: np.asarray(self.maa(v[..., 0], -v[..., 2]) if callable(self.maa) else OT.korkeus(self.maa, v[..., 0], -v[..., 2]), float) - OT.JALKA; il = {p: self._ilmaa(P, p) for p in "LR"}; self.tuet = {}; c, g = np.full(n, np.nan), np.full(n, np.nan)
        def silta(x): ok = np.flatnonzero(np.isfinite(x)); return np.interp(np.arange(n), ok, x[ok]) if len(ok) else np.zeros(n)
        for p in "LR":
            o, v = [], P[f"toe2-1.{p}"]
            for a, b in np.flatnonzero(np.diff(np.r_[0, self.ma[p] > .5, 0])).reshape(-1, 2):
                if o and a - o[-1][1] <= 2 and np.linalg.norm((v[a] - v[o[-1][1] - 1])[[0, 2]]) < .03: o[-1][1] = b
                elif b - a >= 2: o.append([a, b])
            self.tuet[p] = [(a, b, np.median(v[a:b], 0), next((k for t0, t1, q, k, _ in alusta if q == p and self.t[a] < t1 and self.t[b - 1] > t0), 0.0)) for a, b in o]
            for a, b, q, k in self.tuet[p]: c[a:b] = np.fmax(c[a:b], il[p][a:b]); g[a:b] = np.fmin(g[a:b], kor(q) + k / 2)
        self.L[:, 1] += M.gauss(silta(g), 4) - M.gauss(silta(c), 1.6); P = self.P()
        for p in "LR":
            if not self.tuet[p]: continue
            v, ilm, d = P[f"toe2-1.{p}"], self._ilmaa(P, p), np.full((n, 3), np.nan)
            for a, b, q, k in self.tuet[p]: d[a:b] = q - v[a:b]; d[a:b, 1] = kor(q) + k - ilm[a:b]
            ok = np.flatnonzero(np.isfinite(d[:, 0]))
            for a, b in zip(ok[:-1], ok[1:]):
                if b - a > 1: u = np.arange(1, b - a) / (b - a); u = (u * u * (3 - 2 * u))[:, None]; d[a + 1:b] = d[a] * (1 - u) + d[b] * u
            d[:ok[0]], d[ok[-1] + 1:] = d[ok[0]], d[ok[-1]]; nilkka(self, p, P[f"foot.{p}"] + d)
        P = self.P()
        for p in "LR":                                                                    # pohja ei mene maan läpi askelten välissäkään
            lauta = sum(k * _p(t0 + .05, t0 + .10, self.t) * (1 - _p(t1 - .10, t1 - .04, self.t)) for t0, t1, q, k, _ in alusta if q == p); c = np.clip(kor(P[f"toe2-1.{p}"]) + lauta - self._ilmaa(P, p), 0, None)
            if c.max() > .0005: nilkka(self, p, P[f"foot.{p}"] + np.stack([0 * c, np.maximum(c, M.gauss(c, 1.0)), 0 * c], 1))


def puuska(i, t):
    """Tuulenpuuskan i (OT.TUULET) kärki hetkellä t: sitä hän katsoo ja sen perässä hän juoksee."""
    q = OT.TUULET[i]; X = np.array(q["reitti"], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; m = np.clip(q["v"] * (np.asarray(t, float) - q["t"]), 0, s[-1] * q.get("sammuu", 1.0)); return np.stack([np.interp(m, s, X[:, 0]), np.interp(m, s, X[:, 1]), np.full(np.shape(m), .85)], -1)


def katsoo(e, lista, raja=58):
    """Pää kohteeseen, ja jyrkässä käännöksessä hartiat mukaan: pää kääntyy enintään raja astetta, siitä yli jäävästä rintakehä ottaa enintään 26. lista = [(hetki, kohde, voima[, kesto])]: kohde on piste, ("puuska", i) tai None = pää niin kuin tallenteessa.
    Suunnat lasketaan kulmina rintaan nähden: katse siirtyy kohteesta toiseen lyhintä tietä ihmisen vauhtia, ja kun puuska menee hänen taakseen, pää jää siihen suuntaan eikä pyörähdä toista kautta."""
    t, T0, H = e.t, float(e.t[0]), e.P()["head"] + np.array([0, .07, 0]); f0 = _suunta(e.G["spine05"]); sivu, ylos, w = np.zeros(e.n), np.zeros(e.n), np.zeros(e.n); ylin = math.radians(raja + 32)
    for a, k, v, *ke in lista:
        u = _p(a, a + (ke[0] if ke else .5), t) if a > T0 + .01 else np.ones(e.n)
        if k is None: w = w * (1 - u); continue
        c = puuska(k[1], t) if k[0] == "puuska" else np.tile(np.array(k, float), (e.n, 1)); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) - H; i = int(np.searchsorted(t, a)); y = _kulma(np.arctan2(c[:, 0], c[:, 2]) - f0); y[i:] = np.unwrap(y[i:]); y, p = np.clip(y, -ylin, ylin), np.arctan2(c[:, 1], np.hypot(c[:, 0], c[:, 2]))
        vapaa = w < 1e-6; sivu, ylos = np.where(vapaa, y, sivu * (1 - u) + y * u), np.where(vapaa, p, ylos * (1 - u) + p * u); w = w * (1 - u) + v * u
    sivu, ylos = M.gauss(sivu, 3), np.clip(M.gauss(ylos, 3), -math.radians(35), math.radians(20)); r = M.gauss(np.sign(sivu) * np.clip(np.abs(sivu) - math.radians(raja - 14), 0, math.radians(35)) * .75 * np.clip(w, 0, 1), 4)
    if np.abs(r).max() > .01: e.kaanna({"spine04": .15, "spine03": .4, "spine02": .75, **{l: 1.0 for l in e.G if l.startswith(("spine01", "neck", "head", "clavicle", "shoulder", "upperarm", "lowerarm", "wrist"))}}, M.kierto_akselista(np.tile(Y, (e.n, 1)), r))
    q = f0 + r + np.clip(sivu - r, -math.radians(raja), math.radians(raja)); e.katso(e.P()["head"] + np.array([0, .07, 0]) + 20 * np.stack([np.sin(q) * np.cos(ylos), np.sin(ylos), np.cos(q) * np.cos(ylos)], 1), w); return e


def hengittaa(e, lista):
    """Rinta ja hartiat elävät hengityksen mukana. lista = [(hetki, määrä, tahti)]: 1 = rauhallinen, noin neljä sekuntia; juoksun jälkeen syvempi ja yli kaksi kertaa nopeampi."""
    q = np.array(lista or [(0, .8, 1.0)], float); t = e.t; v = np.interp(t, q[:, 0], q[:, 2]); e.t = t[0] + np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))]; e._hengita(np.interp(t, q[:, 0], q[:, 1])); e.t = t


def _jakso(nimi):
    """Samaan yhtäjaksoiseen liikkeeseen kuuluvat otokset järjestyksessä: ensimmäinen ja kaikki, jotka jatkavat sitä."""
    while "jatkaa" in OT.OTOKSET[nimi]: nimi = OT.OTOKSET[nimi]["jatkaa"]
    o = [nimi]
    while True:
        s = [k for k, q in OT.OTOKSET.items() if q.get("jatkaa") == o[-1]]
        if not s: return o
        o.append(s[0])


_jaksot = {}


def _niitylla(nimi, t, luut):
    """Koko jakson liike lasketaan kerran, ruutuväli 1/24 s sen otoksen hetkistä, jossa tapahtuu eniten; muut otokset luetaan samasta liikkeestä. Siksi asento ja paikka ovat leikkauksen molemmin puolin täsmälleen samat."""
    J_ = _jakso(nimi); av = (J_[0], round(float(luut["head"]["paa"][1]), 5))
    if av not in _jaksot:
        O = [OT.OTOKSET[k] for k in J_]; koko = lambda k: [x for q in O for x in q.get(k, [])]; t0 = max(O, key=lambda q: len(q.get("liike", [])))["t"][0]; tt = t0 + np.arange(math.floor((O[0]["t"][0] - t0) * 24) - 13, math.ceil((O[-1]["t"][1] - t0) * 24) + 4) / 24
        e = Reitti(luut, koko("liike"), tt, O[0]["maa"], next((q["ankkuri"] for q in O if "ankkuri" in q), None), koko("alusta")); kadet(e, O[0].get("kadet", .78)); hengittaa(e, koko("hengitys")); lista = koko("katso"); _jaksot[av] = katsoo(e, lista) if lista else e
    k = _jaksot[av]; e = object.__new__(M.Esitys); e.luut, e.t, e.n = luut, t, len(t); x = np.clip((t - k.t[0]) * 24, 0, k.n - 1.001); x = np.where(np.abs(x - np.round(x)) < 1e-3, np.round(x), x); i = np.minimum(x.astype(int), k.n - 2); w = x - i; e.koko_t, e.koko_tuet = k.t, k.tuet
    e.L = k.L[i] * (1 - w)[:, None] + k.L[i + 1] * w[:, None]; e.G = {}
    for l, g in k.G.items(): U, _, V = np.linalg.svd(g[i] * (1 - w)[:, None, None] + g[i + 1] * w[:, None, None]); e.G[l] = U @ V
    return e


def esitys(nimi, o, h):
    """Pojan liike otoksessa nimi (OT.OTOKSET[nimi]["liike"])."""
    q = OT.OTOKSET[nimi]; t = np.asarray(o.t, float)
    if q["maa"] == "niitty" or "jatkaa" in q or isinstance(q["liike"][0], dict): return _niitylla(nimi, t, h.luut)
    su = math.radians(q["suunta"]); T0, T1 = float(t[0]), float(t[-1])
    if q["liike"][0] == "kavely":                                                        # jokainen kannan osuma basson näppäykseen
        _, nimi_, a, b, pit, jakso = q["liike"]; is_ = [x["t"] for x in ASKELEET if a < x["t"] < b]; e = PojanKavely(h.luut, nimi_, is_, t, suunta=su, askelia=4, pituus=pit, kumara=q.get("kumara", .02), siemen=3, vasen_ensin=q.get("vasen", False), jakso=jakso)
    else: e = Ketju(h.luut, [edestakaisin(x[1], T0, T1, *x[2:4]) if x[0] == "seisoo" else x for x in q["liike"]], t, su)
    if "nolla" in q: nollaus(e, *q["nolla"])
    kadet(e, q.get("kadet", .80))
    th, (px, py) = q["ankkuri"]; P = e.P(); i = int(np.clip(round((th - T0) * 24), 0, e.n - 1)); kes = (P["foot.L"] + P["foot.R"])[i] / 2 if q.get("jaloista", True) else P["root"][i]; e.L = e.L - kes * [1, 0, 1] + np.array([px, 0, -py])
    r = e.P()["root"]; e.L[:, 1] += M.gauss(np.asarray(OT.korkeus(q["maa"], r[:, 0], -r[:, 2]), float), 7) - OT.JALKA; return e
