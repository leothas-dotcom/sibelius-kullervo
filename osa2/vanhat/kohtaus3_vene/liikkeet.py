"""Kohtauksen 3 liike: poika polulla, veneessä ja vieraalla rannalla. Asennot tulevat tallenteista sellaisinaan (otokset.py: liike); täällä ne asetetaan aikaan, veneen lattialle ja maan pinnalle, ja pää kääntyy katsomaan sitä, mitä otoksessa lukee.
esitys(nimi, o, h) -> Esitys, sama rajapinta kuin kohtaus2/liikkeet.py: o tarvitsee vain hetket o.t ja h luuston h.luut, joten toimii myös ilman Blenderiä (tarkistus.py).
VENEESSÄ vartalo pysyy melkein pystyssä ja vene kallistuu hänen allaan: jalkaterät seuraavat lattiaa (OT.vene_matriisi), polvet joustavat, ja lantio laskee vain sen verran, että alempi jalka yltää.
silmat(nimi, o, h, e) kääntää vain silmät (kala); kutsutaan ilmeen jälkeen, koska ilme asettaa silmät tallenteesta."""
import importlib.util
import json
import math
import pathlib
import sys
import types

import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]


def lataa(k, nimi):
    """Kohtauksen k moduuli omalla nimellään (k2_liikkeet, k3_otokset ...): kohtauksissa on samannimisiä tiedostoja."""
    m = f"k{k}_{nimi}"
    if m not in sys.modules: s = importlib.util.spec_from_file_location(m, J / f"osa2/kohtaus{k}/{nimi}.py"); sys.modules[m] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules[m])
    return sys.modules[m]


L2, OT = lataa(2, "liikkeet"), lataa(3, "otokset"); K, M, _p, Z, Y = L2.K, L2.M, L2._p, L2.Z, L2.Y
C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])                                    # kehon akselit (y ylös) -> maailma (z ylös)
MUKANA = dict(seisoo=.20, istuu=.65)                                                     # kuinka suuren osan veneen kallistuksesta vartalo ottaa
# mittalaitteen vakiovirhe pois (k2 nollaus): (polvet suoriksi, mihin pää keskimäärin osoittaa rad ylös). 77_02 on hahmon oma haara-asento: polvia ei kosketa
NOLLA = {"113_16": (True, 0.0), "143_25": (True, .04), "77_02": (False, -.05), "14_31": (False, -.04), "69_16": (True, -.05)}
RUNKO = ("spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head")
KASI = [f"{l}.{p}" for p in "LR" for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")]


def neljasosat(a, b):
    """Loitsun askelsyke (tahtikartan puolinuotit ja niiden puolivälit): naksut 120,73, 121,19, 126,2 ja 126,7 ovat täsmälleen siinä."""
    if not hasattr(neljasosat, "d"): neljasosat.d = np.array([x[0] for x in json.load(open(J / "annotations/ajat_berglund1970_osa2.json", encoding="utf8"))["puolinuotit"]])
    d = neljasosat.d; d = np.sort(np.r_[d, (d[1:] + d[:-1]) / 2]); return [float(x) for x in d[(d > a) & (d < b)]]


def pala(luut, nimi, tb, t, peili=False):
    """Seisova tai istuva pätkä omissa mitoissaan: kasvot eteen (+z), jalkojen keskikohta nollassa, pohjat lattialla. tb = tallenteen hetki joka ruudulle."""
    pit = len(K.lue_bvh(nimi)["R"]) / 120 - .03; e = M.Esitys(luut, nimi, [(0.0, 0.0), (1e3, 1e3)], np.clip(tb, .01, pit), lukitse=False, kierto_alku=0.0); e.t = np.asarray(t, float)
    if peili: F = np.diag([-1.0, 1, 1]); v = lambda l: l[:-1] + {"L": "R", "R": "L"}[l[-1]] if l[-2:] in (".L", ".R") else l; e.G = {v(l): F @ g @ F for l, g in e.G.items()}; e.L = e.L * [-1, 1, 1]
    f = (e.G["spine05"] @ Z).mean(0); R = M.Ry(np.array(-math.atan2(f[0], f[2]))); e.G = {l: R @ g for l, g in e.G.items()}; e.L = e.L @ R.T
    if nimi in NOLLA: L2.nollaus(e, *NOLLA[nimi])
    P = e.P(); e.L = e.L - np.r_[((P["foot.L"] + P["foot.R"]) / 2).mean(0)[0], np.mean([P["foot.L"][:, 1], P["foot.R"][:, 1]]) - luut["foot.L"]["paa"][1], ((P["foot.L"] + P["foot.R"]) / 2).mean(0)[2]]; return e


def kello(x, t):
    """Liikepalan (ks. OT) -> (tallenne, tallenteen hetki joka ruudulle, peilinä, mistä alkaa, liitos s)."""
    if x[0] == "seisoo": _, nimi, a, b = x[:4]; al = x[4] if len(x) > 4 else float(t[0]) - .3; d = b - a; u = ((t - al) / d) % 2; return nimi, a + d * np.where(u > 1, 2 - u, u), False, al, x[5] if len(x) > 5 else .35
    if x[0] == "keinuu":                                                                 # tallenteen painonsiirron ääripäät veneen kääntöpisteisiin; käännökset pyöristetään
        _, nimi, al, hetket = x[:4]; kk = [q for q in OT.KAANNOT if q >= al][:len(hetket)]; a = kk[0] - abs(hetket[1] - hetket[0]) if len(x) < 5 else x[4]; return nimi, M.gauss(np.interp(t, [a] + kk, [hetket[0] if len(x) < 5 else x[5]] + list(hetket)), 1.6), False, a, .4
    nimi, ka, peili, li = x; tb = np.interp(t, [q[0] for q in ka], [q[1] for q in ka]); return nimi, np.where(t < ka[0][0], ka[0][1] + t - ka[0][0], tb), peili, ka[0][0], li


def ketjuta(luut, osat, t):
    """Palat peräkkäin pehmein liitoksin. Kaikki ovat samalla lattialla kasvot samaan suuntaan, joten liitos ei liu'uta häntä mihinkään."""
    e = None
    for x in osat:
        nimi, tb, peili, a, li = kello(x, t)
        if a > t[-1] + li: continue
        f = pala(luut, nimi, tb, t, peili)
        if e is None: e = f; continue
        e.sekoita_asentoon(f, _p(a - li, a + li, t))
    return e


def _kompassi(su): return math.pi - np.radians(su)                                         # kompassi (0 = +y, 90 = +x) -> kehon kierto (0 = -y)


def jalka(e, p, nilkka, G):
    """Nilkka kohtaan (n, 3) ja jalkaterä asentoon G (n, 3, 3)."""
    e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nilkka, np.ones(e.n), e.G[f"upperleg01.{p}"] @ Z)
    for l in e.G:
        if l == f"foot.{p}" or l.startswith("toe") and l.endswith("." + p): e.G[l] = G.copy()


def veneeseen(e, maa, paikka, suunta, tapa, haara=None):
    """Lattialla seisova tai tuhdolla istuva poika veneen mukaan. paikka = jalkojen keskikohta veneen omissa metreissä, suunta = kasvot keulasta oikealle asteina (180 = perään päin). haara = nilkkojen paikat, jos ne otetaan muusta palasta."""
    n, luut = e.n, e.luut; B = np.array([OT.vene_matriisi(float(x), maa) for x in e.t]); R, T = B[:, :3, :3], B[:, :3, 3]; kom = np.array([OT.vene(float(x), maa)[2] for x in e.t]) + suunta; su = np.unwrap(_kompassi(kom)); P = e.P()
    jal = haara or {p: (np.median(P[f"foot.{p}"], 0) * [1, 0, 1], float(np.arctan2(*np.median(e.G[f"foot.{p}"] @ Z, 0)[[0, 2]]))) for p in "LR"}
    r = math.radians(90 - suunta); Rk = C.T @ R @ np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1.0]]) @ C            # veneen lattia kehon akseleissa niin päin kuin hän seisoo
    lat = (T + np.einsum("nij,j->ni", R, np.array([paikka[0], paikka[1], OT.VENE["lattia"]]))) @ C                                        # lattian kohta jalkojen välissä
    pysty = M.Ry(su); m = MUKANA[tapa]; U, _, V = np.linalg.svd(pysty * (1 - m) + Rk * m); W = U @ V; e.G = {l: W @ g for l, g in e.G.items()}; e.L = lat + np.einsum("nij,nj->ni", W, e.L)
    koh = {p: lat + np.einsum("nij,j->ni", Rk, jal[p][0] + [0, luut[f"foot.{p}"]["paa"][1], 0]) for p in "LR"}; P = e.P(); oik = np.linalg.norm(P["lowerleg01.L"][0] - P["upperleg01.L"][0]) + np.linalg.norm(P["foot.L"][0] - P["lowerleg01.L"][0]); k = np.zeros(n)
    for p in "LR": d = P[f"upperleg01.{p}"] - koh[p]; k = np.minimum(k, np.sqrt(np.clip((.995 * oik) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, .01, None)) - d[:, 1])
    e.L[:, 1] += np.minimum(M.gauss(k, 2.0), k) if n > 12 else k
    for p in "LR": jalka(e, p, koh[p], Rk @ M.Ry(np.array(jal[p][1])))
    e.kompassi = kom; return e


def maahan(e, maa, tasoita=5):
    """Kävelijä rinteeseen: vartalo seuraa jalkojen alla olevaa maata ja kumpikin jalka laskeutuu omaan kohtaansa. Asento ja askel ovat tallenteesta."""
    P = e.P(); m = lambda x: np.asarray(OT.korkeus(maa, x[:, 0], -x[:, 2]), float); jal = {p: P[f"foot.{p}"].copy() for p in "LR"}; g = {p: m(jal[p] + (e.G[f"foot.{p}"] @ Z) * .06) for p in "LR"}; v = M.gauss(np.minimum(g["L"], g["R"]) * .5 + (g["L"] + g["R"]) * .25, tasoita); e.L[:, 1] += v - OT.JALKA
    for p in "LR": e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], jal[p] + np.stack([0 * v, M.gauss(g[p], 1.2) - OT.JALKA, 0 * v], 1), np.ones(e.n), e.G[f"upperleg01.{p}"] @ Z)
    return e


def kohde(k, t, maa):
    """Katseen kohde maailmassa: piste, ("vene", piste veneen metreissä), "koti", tai ("koti", t0) = se suunta veneeseen nähden, jossa koti oli hetkellä t0 (pää jää paikalleen, kun vene kääntyy)."""
    if k == "koti": return np.array(OT.KOTI)
    if k[0] == "vene": B = OT.vene_matriisi(t, maa); return B[:3, :3] @ np.array(k[1], float) + B[:3, 3]
    if k[0] == "koti": A, B = OT.vene_matriisi(k[1], maa), OT.vene_matriisi(t, maa); d = A[:3, :3].T @ (np.array(OT.KOTI) - A[:3, 3]); return B[:3, :3] @ (d / np.linalg.norm(d) * 40) + B[:3, 3]
    return np.array(k, float)


def katsoo(e, lista, maa, kesto=.55, kadet_mukana=True):
    """Pää (ja jyrkässä käännöksessä hartiat) kohteeseen. lista = [(hetki, kohde, voima[, kesto])]. Katso-toiminto kääntää päätä enintään 62 astetta; siitä yli jäävän osan ottaa rintakehä, enintään 22 astetta. Istuvan kädet jäävät syliin (kadet_mukana=False)."""
    t, T0 = e.t, float(e.t[0]); Q, w = np.zeros((e.n, 3)), np.zeros(e.n); P = e.P()
    for x in lista:
        a, k, v = x[:3]; ke = x[3] if len(x) > 3 else kesto; u = _p(a, a + ke, t) if a > T0 + .01 else np.ones(e.n); c = np.array([kohde(k, float(q), maa) for q in t]) @ C - P["head"]; c /= np.linalg.norm(c, axis=1, keepdims=True); Q, w = Q * (1 - u)[:, None] + c * u[:, None], w * (1 - u) + v * u
    f = e.G["spine05"] @ Z; ku = lambda a: np.arctan2(a[:, 0], a[:, 2]); ero = (ku(Q) - ku(f) + np.pi) % (2 * np.pi) - np.pi; r = M.gauss(np.sign(ero) * np.clip(np.abs(ero) - math.radians(48), 0, math.radians(30)) * .75 * np.clip(w, 0, 1), 3)
    if np.abs(r).max() > .01: e.kaanna({"spine04": .15, "spine03": .4, "spine02": .75, **{l: 1.0 for l in ("spine01", "neck01", "neck02", "neck03", "head", *(k for k in KASI if kadet_mukana or k.startswith(("clavicle", "shoulder"))))}}, M.kierto_akselista(np.tile(Y, (e.n, 1)), r))
    e.katso(e.P()["head"] + Q * 20, w); return e


def uneen(e, tb, w):
    """Pään painuminen ja nousu tallenteesta 22_03: vain selkä, niska ja pää, painolla w. Lantio, jalat ja istuminen jäävät ennalleen; käsivarret seuraavat hartioita. Hengitys on moottorin, koska tallenteessa nukkuva on melkein paikallaan."""
    q = pala(e.luut, "22_03", M.gauss(np.asarray(tb, float), 3), e.t); f = e.G["root"] @ Z; R = M.Ry(np.arctan2(f[:, 0], f[:, 2])); w = np.asarray(w, float)[:, None, None]
    for l in RUNKO + tuple(x for x in KASI if x.startswith(("clavicle", "shoulder"))): U, _, V = np.linalg.svd(e.G[l] * (1 - w) + (R @ q.G[l]) * w); e.G[l] = U @ V
    e._hengita(w[:, 0, 0]); return e


KYYNAR = .105                                                                            # kyynärpään nivel näin kaukana reisiluun linjasta, kun kyynärvarsi lepää reidellä (mitattu pojan omasta kehosta, tarkistus.py mittaa)


def reisilla(e, vara=KYYNAR, sivulle=.035):
    """Istuvan kyynärvarret lepäävät reisien päällä eivätkä niiden sisällä: pojan käsivarret ovat vartaloonsa nähden pitemmät kuin tallenteen ihmisellä. Olkavarsi kiertyy eteenpäin sen verran, että kyynärpää nousee reiden pintaan, ja koko käsivarsi pari astetta sivulle, jotta sylissä olevat kädet eivät ole toistensa sisällä. Kyynärvarren ja käden asento on tallenteen."""
    for p in "LR":
        e.kaanna({l: 1.0 for l in KASI if l.endswith("." + p) and l.startswith(("upperarm", "lowerarm", "wrist"))}, M.Ry(np.full(e.n, sivulle if p == "L" else -sivulle)))
        for _ in range(9):
            P = e.P(); H, E = P[f"upperleg01.{p}"], P[f"lowerarm01.{p}"]; d = P[f"lowerleg01.{p}"] - H; s = np.clip(((E - H) * d).sum(1) / (d * d).sum(1), 0, 1); v = E - H - s[:, None] * d; siv = np.linalg.norm(v * [1, 0, 1], axis=1); y = np.sqrt(np.clip(vara ** 2 - np.minimum(siv, vara) ** 2, 0, None)) - v[:, 1]; a = np.clip(y, 0, .1) / np.maximum(np.linalg.norm((E - P[f"upperarm01.{p}"]) * [1, 0, 1], axis=1), .07)
            if a.max() < .004: break
            a = M.gauss(np.max([np.r_[np.full(max(0, -q), a[0]), a[max(0, q):e.n + min(0, q)], np.full(max(0, q), a[-1])] for q in range(-12, 13, 3)], 0), 8) if e.n > 30 else a; x = P["upperleg01.L"] - P["upperleg01.R"]; e.kaanna({f"upperarm01.{p}": 1.0, f"upperarm02.{p}": 1.0}, M.kierto_akselista(x, -np.minimum(a, .35)))
    return e


def kavely(q, o, h):
    """Kävely tallenteesta, jokainen kannan osuma sykkeeseen. liike = ("kavely", tallenne, [tallenteen hetket: lähtö ja askeleet], (i, j), lähtöhetki tai None, askelväli tai None = loitsun askelsyke): kun askeleet loppuvat, jatketaan jaksosta i-j, joka toistaa itseään. etuaika: alamäessä maa on alempana, ja jalka osuisi muuten myöhässä."""
    t = np.asarray(o.t, float); _, nimi, ask, (i, j), al, vali = q["liike"]; T0, T1 = float(t[0]), float(t[-1]); a = al + .2 if al else T0 - 2.5; s = [x - q.get("etuaika", 0) for x in neljasosat(a, T1 + 2)] if vali is None else list(np.arange(a, T1 + 2, vali)); osat, r = [], 1 if al else i; ka = [(al, ask[0])] if al else []
    for x in s:
        ka.append((x, ask[r]))
        if r == j: osat.append((nimi, ka, False, .10 if osat else 0)); ka, r = [(x, ask[i])], i
        r += 1
    osat.append((nimi, ka, False, .10 if osat else 0)); e = L2.Ketju(h.luut, osat, t, float(_kompassi(q["hahmo"]["suunta"]))); L2.jalat_suoriksi(e, q.get("virhe", .06)); return L2.nollaus(e, False, q.get("nosto", -.06))


def lahtee(e, q, o, h):
    """Ennen kävelyä e hän seisoo ja kääntyy (omat tallenteensa). ennen = (seisominen, sen suunta, käännös, lähtöhetki): käännös alkaa siitä, missä hän seisoo, ja kävely siitä, mihin käännös jäi."""
    t = e.t; seisoo, su0, kaannos, al = q["ennen"]; jk = lambda x, i: (lambda P: (P["foot.L"][i] + P["foot.R"][i]) / 2 * [1, 0, 1])(x.P()); S = []
    for x in (seisoo, kaannos):
        nimi, tb, pe, a, li = kello(x, t); f = pala(h.luut, nimi, tb, t, pe); i = int(np.clip(np.searchsorted(t, a), 0, e.n - 1)); z = f.G["spine05"][i] @ Z; R = M.Ry(np.array(float(_kompassi(su0)) - math.atan2(z[0], z[2]))); f.G = {l: R @ g for l, g in f.G.items()}; f.L = f.L @ R.T; f.L = f.L - jk(f, i) + (jk(S[0], i) if S else np.array([q["hahmo"]["paikka"][0], 0, -q["hahmo"]["paikka"][1]])); S.append(f)
    s = S[0]; s.sekoita_asentoon(S[1], _p(a - li, a + li, t)); i = int(np.searchsorted(t, al)); e.L = e.L - (e.L[i] - s.L[i]) * [1, 0, 1]; s.sekoita_asentoon(e, _p(al - .22, al + .28, t)); e.G, e.L = s.G, s.L; e.lukitse_jalat(q["liike"][1]); return e


def esitys(nimi, o, h):
    """Pojan liike otoksessa nimi."""
    q = OT.OTOKSET[nimi]; t = np.array([OT.hetki(nimi, x) for x in o.t]); ha = q["hahmo"]; maa = q["maa"]; o = types.SimpleNamespace(t=t)
    if ha["tapa"] == "kavelee":
        e = kavely(q, o, h)
        if "ennen" in q: lahtee(e, q, o, h)
        else: i = int(np.clip(round((ha["hetki"] - t[0]) * 24), 0, e.n - 1)); e.L = e.L - e.P()["root"][i] * [1, 0, 1] + np.array([ha["paikka"][0], 0, -ha["paikka"][1]])
        maahan(e, maa); L2.kadet(e, q.get("kadet", .80))
    else:
        e = ketjuta(h.luut, q["liike"], t); haara = None
        if "haara" in q: x = pala(h.luut, q["haara"][0], np.linspace(q["haara"][1], q["haara"][1] + .5, 14), np.arange(14) / 24, q["haara"][2]); P = x.P(); haara = {p: (P[f"foot.{p}"].mean(0) * [1, 0, 1], float(np.arctan2(*(x.G[f"foot.{p}"] @ Z).mean(0)[[0, 2]]))) for p in "LR"}
        veneeseen(e, maa, ha["paikka"], ha["suunta"], ha["tapa"], haara)
        if "uni" in q: U = np.array(q["uni"], float); uneen(e, np.interp(t, U[:, 0], U[:, 1]), np.interp(t, U[:, 0], U[:, 2]))
        if ha["tapa"] == "seisoo": L2.kadet(e, q.get("kadet", .80))
    if q.get("katso"): katsoo(e, q["katso"], maa, kadet_mukana=ha["tapa"] == "seisoo")
    if ha["tapa"] == "istuu": reisilla(e, q.get("kyynar", KYYNAR))
    return e


def silmat(nimi, o, h, e):
    """Vain silmät kääntyvät (OT: silmat = [(hetki, kohde, voima)]): kutsutaan ilmeen jälkeen. Suunta sekoittuu ilmeen omaan katseeseen."""
    q = OT.OTOKSET[nimi].get("silmat")
    if not q: return e
    t = np.array([OT.hetki(nimi, x) for x in o.t]); n = len(t); Q, w = np.zeros((e.n, 3)), np.zeros(e.n); t = np.r_[np.full(e.n - n, t[0]), t] if e.n > n else t; maa = OT.OTOKSET[nimi]["maa"]
    for a, k, v in q: u = _p(a, a + .12, t); c = np.array([kohde(k, float(x), maa) for x in t]) @ C; Q, w = Q * (1 - u)[:, None] + c * u[:, None], w * (1 - u) + v * u
    alku = {p: e.G.get(f"eye.{p}", e.G["head"]).copy() for p in "LR"}; e.katse(Q, 1.0)
    for p in "LR": U, _, V = np.linalg.svd(alku[p] * (1 - w)[:, None, None] + e.G[f"eye.{p}"] * w[:, None, None]); e.G[f"eye.{p}"] = U @ V
    return e
