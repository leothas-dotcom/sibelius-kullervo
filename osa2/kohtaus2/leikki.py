"""Kohtauksen 2 leikkikalut ja luonto niityllä: lauta kiven päällä, kymmenen tikkua, iso honka, jota vasten hän laskee, kapeat tuulenpuuskat ja hänen juoksujälkensä heinässä. Paikat ja hetket tulevat tiedostosta otokset.py.
nayttamo(o, KR, otos, loki) = kappaleet Blenderiin, ajassa(t) = niiden asennot hetkellä t. heinassa(d, t) = kuinka tupakset kallistuvat, vaalenevat ja kaatuvat (niitty.ajassa kutsuu). Kaikki lasketaan ajasta: sama hetki antaa aina saman kuvan, joten otokset voi renderöidä missä järjestyksessä tahansa.
Heitto on oikea heittoliike: lähtönopeus lasketaan siitä, milloin ja mihin tikku putoaa. Toisella potkulla viisi putoaa heti (KVINTOLIT[2]) ja viisi jää hongan alimpaan oksaan kuvan yläpuolelle ja putoaa siitä myöhemmin (KVINTOLIT[3]): muuten niiden pitäisi lentää 19 metrin korkeuteen.
.venv/Scripts/python.exe osa2/kohtaus2/leikki.py <kuva.jpg> = heitot ja tarkistus ilman Blenderiä."""
import importlib.util
import math
import pathlib
import sys
import types

import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]
if "k2_otokset" not in sys.modules: _s = importlib.util.spec_from_file_location("k2_otokset", J / "osa2/kohtaus2/otokset.py"); sys.modules["k2_otokset"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["k2_otokset"])
OT = sys.modules["k2_otokset"]
S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
G, LK, TK = 9.81, OT.LAUTA, OT.TIKKU
KIVI = np.array([.13, .17, LK["kivi"]])                                                     # kiven puoliakselit: kapea laudan suunnassa, joten lauta keinuu sen päällä eikä lepää
LOVI, LOVEN_SYV, LOVEN_LEV = -.530 + .046 * np.arange(10), .007, .013                       # kymmenen lovea laudan matalassa päässä: tikut pysyvät rivissä, ja tyhjä rivi näkyy
OKSA = np.array([.45, -9.0, 5.4])                                                         # hongan alin oksa, johon viisi tikkua jää
VAIHTO = OT.OTOKSET["T"]["t"][0] - .01                                                     # leikkauksessa K -> T hän on kerännyt tikut ja kääntänyt laudan takaisin
ENNEN = OT.OTOKSET["P"]["t"][0] - 1.4                                                    # hetki, jolloin heinä on vielä koskematta: jälki alkaa vasta tämän jälkeen
_T = dict(tikut=[], lauta=None)


# ---------- reitit ----------

class Reitti:
    """Sileä käyrä pisteiden kautta. s = matka alusta, X = pisteet, T = kulkusuunta."""
    def __init__(self, P, n=14):
        P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.arange(n)[:, None] / n
        X = np.vstack([.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]])
        X = X[np.r_[True, np.hypot(*np.diff(X, axis=0).T) > 1e-6]]; self.X = X; self.s = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; self.L = float(self.s[-1]); T = np.gradient(X, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)

    def lahin(self, x, y, vara):
        """Pisteet, jotka ovat alle vara (m) reitistä: (indeksit, matka, etäisyys vasemmalle, suunta)."""
        a, b = self.X.min(0) - vara, self.X.max(0) + vara; i = np.flatnonzero((x > a[0]) & (x < b[0]) & (y > a[1]) & (y < b[1])); P = np.column_stack([x[i], y[i]]); A, B = self.X[:-1], self.X[1:]; e = B - A; l2 = (e * e).sum(1); s, d, k = np.zeros(len(i)), np.zeros(len(i)), np.zeros(len(i), int)
        for j in range(0, len(i), 4000):
            q = P[j:j + 4000, None] - A[None]; u = np.clip((q * e[None]).sum(-1) / l2, 0, 1); w = q - u[..., None] * e[None]; r = np.hypot(w[..., 0], w[..., 1]); m = r.argmin(1); n = np.arange(len(m)); s[j:j + 4000] = self.s[m] + u[n, m] * np.sqrt(l2[m]); d[j:j + 4000] = np.sign(e[m, 0] * w[n, m, 1] - e[m, 1] * w[n, m, 0]) * r[n, m]; k[j:j + 4000] = m
        ok = np.abs(d) < vara; return i[ok], s[ok], d[ok], self.T[k[ok]]


PUUSKAT = [Reitti(q["reitti"]) for q in OT.TUULET]


def jalki(h=None, loki=None):
    """Hänen juoksemansa reitti ja hetket: (Reitti, matkat, ajat). Jos otoksella P on liike, reitti luetaan siitä, joten jälki on täsmälleen siellä, missä hän juoksee; muuten OT.JALKI."""
    if "jalki" in _T: return _T["jalki"]
    alku, r = [(0, -12.4)], OT.OTOKSET["P"]["reitti"]
    try:
        LI = sys.modules.get("k2_liikkeet")
        if LI is None or h is None or "liike" not in OT.OTOKSET["P"]: raise LookupError("otoksella P ei ole vielä liikettä")
        t = np.arange(r[0][0], OT.OTOKSET["P"]["t"][1] + .04, 1 / 24); p = LI.esitys("P", types.SimpleNamespace(t=t), h).P()["root"]; X = np.column_stack([p[:, 0], -p[:, 2]]); ka = np.exp(-.5 * (np.arange(-9, 10) / 4) ** 2); X = np.stack([np.convolve(np.pad(X[:, c], 9, "edge"), ka / ka.sum(), "valid") for c in (0, 1)], 1); oma = [0]
        for i in range(1, len(X)):
            if np.hypot(*(X[i] - X[oma[-1]])) > .30: oma.append(i)
        R = Reitti(np.vstack([alku, X[oma]])); i0 = Reitti(np.vstack([alku, X[oma][:1]])).L; s = np.r_[0, i0 + np.r_[0, np.cumsum(np.hypot(*np.diff(X[oma], axis=0).T))]]; s *= R.L / s[-1]; a = np.r_[ENNEN, t[oma]]; lahde = "liikkeestä"
    except Exception as e:
        R = Reitti(OT.JALKI); s, a, m = [0.0], [ENNEN], 0.0
        for ti, q in r: k = np.flatnonzero(R.s >= m); m = float(R.s[k[np.hypot(*(R.X[k] - q).T).argmin()]]); s.append(max(m, s[-1] + 1e-3)); a.append(ti)
        lahde = f"OT.JALKI ({e})"
    if loki: print("jälki", lahde, f"{R.L:.1f} m", file=loki)
    _T["jalki"] = (R, np.array(s), np.array(a)); return _T["jalki"]


# ---------- heinä: leikkipaikka, puuskat ja jälki ----------

JALKI = dict(lev=.24, reuna=.50, makaa=1.33, nojaa=1.0, valo=1.0, reunan_valo=.45, linssi=False)       # puolileveys, nojaavan reunan leveys, kallistukset (rad), oljen vaaleus (niitty.nayttamo: täysi vain kaukaa, otoksessa K) ja reunan osuus siitä; linssi = jätetäänkö kameran _LEIKKI edusta pystyyn

def _aalto(x, y): return .5 * np.sin(2.3 * x + 1.1 * y) + .5 * np.sin(1.7 * y - 2.9 * x + 1.3)


def leikkipaikka(x, y):
    """0-1: tässä on leikitty koko kesä, joten heinä on matalaa ruohoa laudan ympärillä ja puulle asti. Reuna on epätasainen."""
    x, y = np.asarray(x, float), np.asarray(y, float); m = 0.0
    for a, b, rx, ry in ((-.20, -7.7, 1.95, 1.85), (-.95, -6.7, 1.15, 1.15), (1.55, -9.0, 1.35, 1.25)): m = np.maximum(m, 1 - S_(np.hypot((x - a) / rx, (y - b) / ry) + .10 * _aalto(x, y), .80, 1.12))
    return m


def lepo(t):
    """Kuinka paljon heinä elää ilman puuskaa (rad). Neljännen ryöpyn jäätyä kesken mikään ei liiku (K), lopussa vain vähän."""
    return .018 if t < OT.OTOKSET["P"]["t"][1] else .003 if t < OT.OTOKSET["K"]["t"][1] else .010


def heinassa(d, t):
    """Tuppaiden kallistus (ax, ay: suunta ja kulma radiaaneina), vaaleus tuulessa (0-1) ja jälki (0-1) hetkellä t. Puuska juoksee reittiään kuin joku juoksisi heinässä: korret painuvat sen edestä eteenpäin ja sivuille, nurja vaalea puoli näkyy, ja ne nousevat perässä takaisin. Jälki jää: keskeltä korret makaavat kulkusuuntaan, reunoilla ne nojaavat poispäin."""
    n = len(d["x"]); b = lepo(t) * (np.sin(2.1 * t + .55 * d["x"] + .35 * d["y"]) + .6 * np.sin(3.4 * t - .8 * d["x"] + 1.3 * d["y"])); ax, ay, va, ja = .7 * b, b.copy(), np.zeros(n), np.zeros(n)
    if "puuskat" not in d:
        d["puuskat"] = [R.lahin(d["x"], d["y"], 2.2 * q["lev"]) for R, q in zip(PUUSKAT, OT.TUULET)]; R, s, a = jalki(); i, si, di, ti = R.lahin(d["x"], d["y"], 1.3); lev = JALKI['lev'] + .035 * np.sin(2.1 * si) + .02 * np.sin(5.3 * si + 1); e = np.abs(di); w = d["oma"][i] * 7.0 % 1.0 - .5; ma = 1 - .55 * leikkipaikka(d["x"][i], d["y"][i]); ma = ma if not JALKI["linssi"] else ma * S_(np.hypot(d["x"][i] - OT._LEIKKI[0][0], d["y"][i] - OT._LEIKKI[0][1]), 1.9, 3.1)      # matalassa ruohossa jälki näkyy vähän, eikä otoksissa L ja U aivan linssin edessä ollenkaan
        d["jalki"] = (i, np.interp(si, s, a), ma * (1 - S_(e, lev - .03, lev + .05)), ma * (1 - S_(e, lev, lev + JALKI['reuna'])), ti + np.column_stack([-ti[:, 1], ti[:, 0]]) * (.50 * w + .85 * np.sign(di) * S_(e, .08, .30))[:, None])
    for q, R, (i, s, dd, T) in zip(OT.TUULET, PUUSKAT, d["puuskat"]):
        u = t - q["t"]
        if u < -.2 or u > R.L / q["v"] + 2.5 or not len(i): continue
        if "sammuu" in q: S = q["sammuu"] * R.L; f, vo = S * (1 - math.exp(-q["v"] * max(u, 0) / S)), float(1 - S_(u, .55, 1.55))      # hidastuu ja hiipuu kesken matkan
        else: f, vo = q["v"] * u, 1.0
        e = f - s + .8 * (d["viive"][i] / 1.7); g = S_(e, -.60, .25) * (1 - S_(e, .3, 4.6)) - .14 * np.exp(-((e - 5.2) / .8) ** 2); k = np.exp(-1.1 * ((dd - .10 * np.sin(2.6 * s)) / q["lev"]) ** 2) * (1 + .14 * np.cos(5.6 * s)) * S_(s, -.2, 1.0) * (1 if "sammuu" in q else 1 - S_(s, R.L - 2.5, R.L)) * vo; th = 1.15 * g * k * d["oma"][i]
        v = T + np.column_stack([-T[:, 1], T[:, 0]]) * (.6 * np.sign(dd) * S_(np.abs(dd), .05, .6))[:, None]; v /= np.linalg.norm(v, axis=1, keepdims=True); ax[i] += th * v[:, 0]; ay[i] += th * v[:, 1]; va[i] += np.clip(1.15 * g * k, 0, 1); ja[i] = np.maximum(ja[i], .90 * np.clip(g * k, 0, 1))
    i, ai, ydin, reuna, v = d["jalki"]
    if t > ENNEN and len(i):
        a = S_(t - ai, -.04, .22); th = a * (JALKI['makaa'] * ydin + JALKI['nojaa'] * reuna * (1 - ydin)); v = v / np.linalg.norm(v, axis=1, keepdims=True); j = d["kaatuu"]; ax[i] = ax[i] * (1 - a * reuna) + j * th * v[:, 0]; ay[i] = ay[i] * (1 - a * reuna) + j * th * v[:, 1]; ja[i] = np.maximum(ja[i], a * JALKI['valo'] * (ydin + JALKI['reunan_valo'] * reuna * (1 - ydin)))
    return ax * d["jaykka"], ay * d["jaykka"], np.clip(va, 0, 1), ja




# ---------- lauta ----------

def _tuki(a):
    """Kiven kosketuskohta, kun lauta on kulmassa a (+ = -x-pää alhaalla): ellipsin piste, jonka tangentti on laudan suunta."""
    s, c = math.sin(a), math.cos(a); h = math.hypot(KIVI[0] * s, KIVI[2] * c); return np.array([-KIVI[0] ** 2 * s / h, KIVI[2] ** 2 * c / h])


def lauta_asento(a):
    """Laudan alapinnan keskikohta (x, z kiven keskeltä), laudan suunta (-x-päästä +x-päähän) ja normaali. Lauta vierii kiven päällä liukumatta."""
    e, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); return _tuki(a) + e * (KIVI[0] ** 2 / KIVI[2]) * a, e, n


def _kallistus():
    """Kulma, jossa matala pää koskee maata."""
    a, b = .1, .6
    for _ in range(30): m = (a + b) / 2; p, e, _n = lauta_asento(m); a, b = (m, b) if (p - e * LK["pituus"] / 2)[1] > .004 else (a, m)
    return a


KULMA = _kallistus()


def lauta_kulma(t):
    """Laudan kulma: levossa -x-pää alhaalla. Potkussa ylhäällä oleva pää painuu jalan alla maahan 0,11 sekunnissa: käyrä on mitattu hänen jalkapohjastaan (tallenne 74_04), joten lauta ei nouse jalan läpi. Se jää siihen, ja T-otoksessa lauta on taas alkuasennossaan."""
    if VAIHTO <= t < OT.POTKUT[1]: return KULMA
    return KULMA * float(np.interp(t - (OT.POTKUT[0] if t < VAIHTO else OT.POTKUT[1]), (0, .035, .045, .075, .085, .110), (1, .38, .28, -.62, -.80, -1)))


# ---------- tikut ----------

def _kierto(e, a): e = np.asarray(e, float) / np.linalg.norm(e); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def _akseli(R):
    """Kiertomatriisi akseliksi ja kulmaksi."""
    a = math.acos(float(np.clip((np.trace(R) - 1) / 2, -1, 1))); v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); return (v / np.linalg.norm(v), a) if np.linalg.norm(v) > 1e-8 else (np.array([0, 0, 1.0]), 0.0)


def _tikut():
    r = np.random.default_rng(1892); return [dict(L=TK["pituus"] * r.uniform(.86, 1.14), r=TK["r"] * r.uniform(.85, 1.15), su=r.normal(0, .035), ka=r.uniform(0, 6.28), siemen=100 + j) for j in range(10)]


TIKUT = _tikut()


def rivissa(j, a=None):
    """Tikku j lovessaan: paikka ja kierto (oma pituussuunta = x)."""
    q = TIKUT[j]; p, e, n = lauta_asento(KULMA if a is None else a); b = math.atan2(LOVEN_SYV, LOVEN_LEV); x = p + e * LOVI[j] + n * (LK["paksuus"] - LOVEN_SYV + q["r"] * 1.10 / math.cos(b)); X = np.array([e[0], 0, e[1]]); Z = np.array([n[0], 0, n[1]]); Y = np.array([0, 1.0, 0]); pit = Y * math.cos(q["su"]) + X * math.sin(q["su"]); si = np.cross(Z, pit)
    return np.array([LK["x"] + x[0], LK["y"] + .012 * math.sin(3 * j), x[1]]), np.column_stack([pit, si, Z]) @ _kierto((1, 0, 0), q["ka"])


def _pojan_reitti(otos): r = OT.OTOKSET[otos]["reitti"]; return lambda t: np.array([np.interp(t, [q[0] for q in r], [q[1][c] for q in r]) for c in (0, 1)])


def _laudan_takana(p, c):
    """Peittääkö potkaistu lauta tai sen kivi maassa olevan pisteen p kamerasta c."""
    u = np.linspace(.3, .99, 80)[:, None]; X = np.array(c) * (1 - u) + np.array([*p, .05]) * u; dx, dy = X[:, 0] - LK["x"], X[:, 1] - LK["y"]; q, e, _n = lauta_asento(-KULMA); z = q[1] + (dx - q[0]) * e[1] / e[0]
    return bool(((np.abs(dx) < LK["pituus"] / 2 + .08) & (np.abs(dy) < LK["leveys"] / 2 + .08) & (np.abs(X[:, 2] - z - .015) < .05) | (np.hypot(dx / .27, dy / .30) < 1) & (X[:, 2] < .19)).any())


def putoamispaikat(siemen, k, alueet, kamera):
    """Paikat maassa potkulle k: 0,6-1,8 m laudasta, ei laudan päällä, ei pojan tiellä, ei hänen lävitseen lentäen, ei laudan takana piilossa eikä liian lähellä kameraa. Jokainen uusi paikka on arvotuista se, joka on kauimpana muista: kymmenen tikkua näkyy kymmenenä.
    Ehdot, jotka riippuvat hänen reitistään, löystyvät vähitellen, jos reitti muuttuu niin, ettei paikkoja löydy."""
    r = np.random.default_rng(siemen); P = []; otos = "LU"[k]; poika = _pojan_reitti(otos); tie = np.array([poika(t) for t in np.arange(*OT.OTOKSET[otos]["t"], .1)]); u = np.linspace(.12, 1, 11)[:, None]; hanen = np.array([poika(OT.POTKUT[k] + 1.15 * x) for x in u[:, 0]]); alku = np.array([LK["x"] - .30, LK["y"]])
    while len(P) < 10:
        (x0, x1), (y0, y1) = alueet[0 if len(P) < 5 else 1]; n = 4000; Q = np.column_stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n)]); d = np.hypot(Q[:, 0] - LK["x"], Q[:, 1] - LK["y"]); la = np.hypot(np.maximum(np.abs(Q[:, 0] - LK["x"]) - LK["pituus"] / 2, 0), np.maximum(np.abs(Q[:, 1] - LK["y"]) - LK["leveys"] / 2, 0))
        Q = Q[(d > .6) & (d < 1.8) & (la > .24) & (np.hypot(*(Q - np.array(kamera[0][:2])).T) > 2.30) & (leikkipaikka(*Q.T) > .55)]; tiesta = np.hypot(*(tie[None] - Q[:, None]).transpose(2, 0, 1)).min(1); hanesta = np.hypot(*((1 - u) * alku + u * Q[:, None] - hanen).transpose(2, 0, 1)).min(1)
        for loysa in (1, .85, .7, .5, 0):
            E = [p for p in Q[(tiesta > .42 * loysa) & (hanesta > .50 * loysa)][:60] if loysa < .6 or not _laudan_takana(p, kamera[0])]
            if len(E) >= 8: break
        P.append(max(E, key=lambda p: min([np.hypot(*(p - q)) for q in P], default=0)))
    return np.array(P)


def _heitot():
    """Molempien potkujen radat: lähtö laudalta, ensimmäinen kosketus täsmälleen sovitulla hetkellä, pieni pomppu ja lepoasento."""
    U = []; r = np.random.default_rng(7); lento = [1.05, 1.26, 1.12, 1.23, 1.08, 1.19, 1.04, 1.16, 1.10, 1.24]
    for k, (otos, kam, alueet) in enumerate((("L", OT._LEIKKI, [((-1.6, 1.4), (-9.6, -6.4))] * 2), ("U", OT.OTOKSET["V"]["kamera"], [((-1.5, .85), (-8.9, -6.6)), ((-.7, 1.35), (-9.7, -7.2))]))):
        t0 = OT.POTKUT[k] + .085; P = putoamispaikat((5, 23)[k], k, alueet, kam); osuma = [OT.POTKUT[0] + x for x in lento] if k == 0 else [*OT.KVINTOLIT[2], *OT.KVINTOLIT[3]]; jarj = r.permutation(5)
        for j in range(10):
            p0, R0 = rivissa(j, lauta_kulma(t0)); i = j if k == 0 else int(jarj[j]) if j < 5 else 5 + int(jarj[j - 5]); x, y = P[i]; polulla = float(OT.polku("niitty", x, y)) < .38; an = r.uniform(0, math.pi); R1 = _kierto((0, 0, 1), an) @ _kierto((0, 1, 0), r.normal(0, .02 if polulla else .09)); z = float(OT.korkeus("niitty", x, y)) + TIKUT[j]["r"] + (.006 if polulla else .032)
            t1 = osuma[i]; oksalla = k == 1 and i >= 5; suu = np.array([x, y]) - (OKSA[:2] if oksalla else p0[:2]); suu = suu / (np.linalg.norm(suu) + 1e-6); loppu = np.array([x, y, z]); osu = loppu - [*suu * r.uniform(.05, .12), 0]; osu[2] = float(OT.korkeus("niitty", *osu[:2])) + TIKUT[j]["r"] + (.006 if polulla else .028); m = _kierto((0, 0, 1), r.uniform(-.5, .5)) @ np.array([1.0, 0, 0]) * r.choice([-1, 1])
            q = dict(j=j, t0=t0, t1=t1, p0=p0, R0=R0, p1=osu, R1=_kierto((0, 0, 1), r.uniform(-.5, .5)) @ R1 @ _kierto((0, 1, 0), r.uniform(-.25, .25)), p2=loppu, R2=R1, m=m, kier=int(r.integers(1, 4)), hop=r.uniform(.035, .06) * (1.5 if oksalla else 1))
            if oksalla: o = np.array([osu[0], osu[1], OKSA[2] + r.uniform(-.25, .35)]) - [*suu * .25, 0]; v = math.sqrt(2 * G * (o[2] + .15 - p0[2])); q.update(oksa=o, nousu=v / G, irti=t1 - math.sqrt(2 * (o[2] - osu[2]) / G), Ro=_kierto((0, 0, 1), r.uniform(0, 6)) @ _kierto((0, 1, 0), r.uniform(-.6, .6)))
            U.append(q)
    return U


def _lento(p0, p1, T, u): v = (p1 - p0) / T; v[2] += G * T / 2; return p0 + v * u - np.array([0, 0, G * u * u / 2])


def _kaannos(R0, R1, s, m, k): e, a = _akseli(R1 @ R0.T); return _kierto(m, 2 * math.pi * k * s) @ _kierto(e, a * s) @ R0


HEITOT = _heitot()


def heitto(q, t):
    """Yksi heitetty tikku hetkellä t >= lähtö. Se alkaa pyöriä vasta 0,05 s lähdön jälkeen, kun se on irti laudasta."""
    if "oksa" in q and t < q["irti"]:
        u = min(t - q["t0"], q["nousu"]); s = max(0, u - .05) / (q["nousu"] - .05); return _lento(q["p0"], q["oksa"], q["nousu"], u), _kaannos(q["R0"], q["Ro"], s, q["m"], 2)
    if t < q["t1"]:
        p0, R0, a, k = (q["oksa"], q["Ro"], q["irti"], 1) if "oksa" in q else (q["p0"], q["R0"], q["t0"], q["kier"]); T = q["t1"] - a; return _lento(p0, q["p1"], T, t - a), _kaannos(R0, q["R1"], max(0, t - a - .05) / (T - .05), q["m"], k)
    T = 2 * math.sqrt(2 * q["hop"] / G); u = min(1.0, (t - q["t1"]) / T); p = q["p1"] + (q["p2"] - q["p1"]) * u; p[2] += 4 * q["hop"] * u * (1 - u); return p, _kaannos(q["R1"], q["R2"], float(S_(u, 0, 1)), q["m"], 0)


def riviin(j, t):
    """Otos T: tikku putoaa kuvan yläreunan takaa loveensa täsmälleen kvintolin sävelellä, pomppaa kaksi kertaa ja asettuu. Ennen sitä sitä ei näy."""
    t1 = [*OT.KVINTOLIT[0], *OT.KVINTOLIT[1]][j]; p, R = rivissa(j); u = t - t1; r = np.random.default_rng(50 + j); h0, h1, h2 = .85 + r.uniform(0, .1), .024, .005; v = r.normal(0, .16); w = r.normal(0, .10)
    if u < -math.sqrt(2 * h0 / G): return None
    T1, T2 = 2 * math.sqrt(2 * h1 / G), 2 * math.sqrt(2 * h2 / G)
    if u < 0: return p + [0, 0, h0 - .5 * G * (u + math.sqrt(2 * h0 / G)) ** 2], _kierto((1, 0, 0), v * (1 - 3 * u)) @ _kierto((0, 0, 1), w * (1 - 4 * u)) @ R      # laskeutuu toinen pää edellä
    if u < T1: s = u / T1; return p + [0, 0, 4 * h1 * s * (1 - s) + abs(v) * TIKUT[j]["L"] * .5 * (1 - s)], _kierto((1, 0, 0), v * math.cos(math.pi * s) * (1 - s)) @ _kierto((0, 0, 1), w * (1 - s)) @ R
    s = min(1.0, (u - T1) / T2); return p + [0, 0, 4 * h2 * s * (1 - s)], R


def tikku(j, t):
    """Tikun j paikka ja kierto hetkellä t, tai None, kun sitä ei näy."""
    if VAIHTO <= t < OT.OTOKSET["U"]["t"][0]: return riviin(j, t)
    k = 0 if t < VAIHTO else 1; q = HEITOT[10 * k + j]; return rivissa(j, lauta_kulma(t)) if t < q["t0"] else heitto(q, t)


# ---------- Blender ----------

def _aine(nimi, tumma, vaalea, venytys, taajuus):
    """Mattapinta, jonka juovat kulkevat kappaleen omaa x-akselia pitkin."""
    NI = sys.modules["k2_niitty"]; return NI.aine(nimi, lambda q, P: q.vari(q.ala(q.kohina(q.v("MULTIPLY", q.n("ShaderNodeTexCoord", ulos="Object"), venytys), taajuus, 4, .6), .32, .68), tumma, vaalea))


def _lauta(KR, Q, lahella):
    """Vanha lauta, origo alapinnan keskellä: loviprofiili pitkin, reunat vähän kuluneet. Kivi sen alla."""
    r = np.random.default_rng(3); L, W, H = LK["pituus"], LK["leveys"], LK["paksuus"]; u = [-L / 2, *np.linspace(-L / 2 + .02, L / 2 - .02, 24)]; u = [x for x in u if min(abs(x - LOVI)) > LOVEN_LEV + .004] + [x for l in LOVI for x in (l - LOVEN_LEV, l, l + LOVEN_LEV)] + [L / 2]; u = np.array(sorted(u)); n = len(u); sy = np.where(np.abs(u[:, None] - LOVI).min(1) < 1e-6, LOVEN_SYV, 0); le = W / 2 + .004 * np.sin(5 * u + 1) + r.normal(0, .0015, n)
    V = np.stack([np.column_stack([u, -le, H - sy]), np.column_stack([u, le, H - sy]), np.column_stack([u, le - .004, 0 * u]), np.column_stack([u, .004 - le, 0 * u])], 1).reshape(-1, 3); F = [[4 * i + a, 4 * i + 4 + a, 4 * i + 4 + (a + 1) % 4, 4 * i + (a + 1) % 4] for i in range(n - 1) for a in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]
    ob = Q.verkko("lauta", V[np.array(F)].reshape(-1, 3), np.arange(4 * len(F)).reshape(-1, 4), _aine("Vanha lauta", (.165, .155, .140), (.345, .325, .290), (1.2, 26, 26), 1.0), dict(suunta=np.tile([1.0, 0, 0], (4 * len(F), 1)))); KR.aseta_id(ob, "honka" if lahella else "harju")
    v0, f0 = KR.pallo(4); u = v0.copy(); ala = 1 - S_(u[:, 2], .35, .80); ko = KR.RA.kohina(v0[:, 0] * 1.5 + 4, v0[:, 1] * 1.5 + v0[:, 2] * 1.3, 1.0, 3, 9)      # laki kantaa laudan, alempana kivi levenee ja on lohkoinen: ei pallo
    v = u * KIVI * (1 + ala[:, None] * np.array([.62, .30, 0]) * (1 + .45 * ko[:, None])) * (1 - .16 * np.abs(ko)[:, None] * ala[:, None]); v[:, 2] = np.where(v[:, 2] > 0, v[:, 2], v[:, 2] * .4); yla = np.array([min((_tuki(b)[1] + math.tan(b) * (x - _tuki(b)[0])) for b in (KULMA, -KULMA)) for x in v[:, 0]]) - .004; v[:, 2] = np.minimum(v[:, 2], np.maximum(yla, 0) + .004 * (np.abs(v[:, 0]) < .02))      # laudan alle jää aina tilaa molemmissa asennoissa
    ki = Q.verkko("laudan kivi", v + [LK["x"], LK["y"], float(OT.korkeus("niitty", LK["x"], LK["y"]))], f0, _aine("Laudan kivi", (.105, .100, .098), (.265, .245, .215), (1, 1, 1), 14.0), dict(suunta=np.cross(v0, [0, 0, 1.0]) + 1e-3), silea=True); KR.aseta_id(ki, "kallio"); return ob


def _tikku(KR, Q, q, mt):
    """Kuorittu vaalea oksa: vähän käyrä, päät veitsellä katkaistut."""
    x = np.linspace(-.5, .5, 9) * q["L"]; r = np.random.default_rng(q["siemen"]); P = np.column_stack([x, .035 * q["L"] * (4 * (x / q["L"]) ** 2 - .33) * r.uniform(-1, 1), .010 * q["L"] * np.sin(9 * x / q["L"] + r.uniform(0, 6))]); s = q["r"] * np.linspace(1.08, .86, 9) * (1 + .05 * r.normal(0, 1, 9)); v, f, T = KR.putki(P, s, 12, .05, q["siemen"]); n = len(v); V = np.vstack([v, P[[0, -1]]]); F = [list(a) for a in f] + [[(k + 1) % 12, k, n, n] for k in range(12)] + [[n - 12 + k, n - 12 + (k + 1) % 12, n + 1, n + 1] for k in range(12)]
    V, F = V[np.array(F)].reshape(-1, 3), np.arange(4 * len(F)).reshape(-1, 4); ob = Q.verkko("tikku", V, F, mt, dict(suunta=np.tile([1.0, 0, 0], (len(V), 1)))); ob.rotation_mode = "QUATERNION"; return ob


def laskupuu(o, KR, loki):
    """Kohtauksen 1 ikihonka vanhempana ja suurempana: sama runko, kaarna ja neulaset, ensimmäiset oksat vasta viiden metrin korkeudella."""
    q, vanhat = OT.LASKUPUU, (dict(KR.HONKA), KR.maa); z = float(OT.korkeus("niitty", q["x"], q["y"])); KR.HONKA.update(x=q["x"], y=q["y"], z=z, r=q["r"]); KR.maa = lambda x, y: OT.korkeus("niitty", x, y)
    try: obs = KR.honka(o, siemen=11, korkeus=q["korkeus"])
    finally: KR.HONKA.clear(); KR.HONKA.update(vanhat[0]); KR.maa = vanhat[1]
    for ob, ni in zip(obs, ("laskupuu", "laskupuun neulaset")):
        ob.name = ni; import maisema as MS
        for p in [p for nd in ob.data.materials[0].node_tree.nodes for p in nd.inputs if p.type == "RGBA"]:      # samat hillityt sävyt kuin kohtauksessa 1 (maisema.hillitse)
            for _m, vanha, uusi_ in MS.SAVYT:
                if np.allclose(p.default_value[:3], vanha, atol=1e-3): p.default_value = (*uusi_, 1); break
        for kb in ob.data.shape_keys.key_blocks:                                          # oksat pitenevät puun kokoon, runko ei paksune
            co = np.empty(3 * len(ob.data.vertices), np.float32); kb.data.foreach_get("co", co); co = co.reshape(-1, 3); d = co[:, :2] - [q["x"], q["y"]]; e = np.hypot(*d.T); k = 1 + .55 * np.clip(e - .75, 0, None) / np.maximum(e, .1) * S_(co[:, 2], 3.0, 5.0); co[:, :2] = [q["x"], q["y"]] + d * k[:, None]; kb.data.foreach_set("co", co.ravel())
        ob.data.update()
    print("laskupuu", [round(float(x), 2) for x in obs[1].dimensions], file=loki); return obs


def nayttamo(o, KR, otos, loki):
    """Lauta, kivi, tikut ja laskupuu Blenderiin. Maalarin numerot kokeiltiin (6, 9, 12): kaukaa ja ilmassa tikku on ehyt veto numerolla 6 (honka) ja lauta 3 (harju), lähikuvassa T tikku erottuu laudasta numerolla 12, kun lauta on 6."""
    import paikat as Q
    _T["lauta"] = _lauta(KR, Q, otos == "T"); _T["lauta"].rotation_mode = "XYZ"; mt = _aine("Kuorittu oksa", (.640, .520, .340), (.930, .840, .640), (2.5, 60, 60), 1.0); _T["tikut"] = [KR.aseta_id(_tikku(KR, Q, q, mt), 12 if otos == "T" else "honka") for q in TIKUT]; laskupuu(o, KR, loki); ajassa(float(o.t[0]))


def ajassa(t):
    from mathutils import Matrix
    if _T["lauta"] is None: return
    a = lauta_kulma(t); p, _e, _n = lauta_asento(a); _T["lauta"].location, _T["lauta"].rotation_euler = (LK["x"] + p[0], LK["y"], float(OT.korkeus("niitty", LK["x"], LK["y"])) + p[1]), (0, -a, 0)
    for j, ob in enumerate(_T["tikut"]):
        q = tikku(j, t)
        if q is None: ob.location = (0, 0, -40); continue
        ob.location, ob.rotation_quaternion = q[0], Matrix(q[1].tolist()).to_quaternion()


# ---------- tarkistus ilman Blenderiä ----------

def tarkista(kuva):
    import cv2
    print("laudan kulma", round(math.degrees(KULMA), 1), "astetta; pää maassa, toinen", round(float((lauta_asento(KULMA)[0] + lauta_asento(KULMA)[1] * LK["pituus"] / 2)[1]), 3), "m"); im = np.full((900, 1800, 3), 245, np.uint8)
    for k, (otos, ku, ox) in enumerate((("L", OT.POTKUT[0], 0), ("U", OT.POTKUT[1], 900))):
        poika = _pojan_reitti(otos); m = lambda x, y: (int(ox + 450 + (x - .3) * 200), int(300 - (y + 8.2) * 150)); vari = [(40, 40, 200), (200, 90, 30)]; vali = 9.0; huiput = []
        for q in HEITOT[10 * k:10 * k + 10]:
            X = np.array([heitto(q, t)[0] for t in np.arange(q["t0"], q["t1"] + .3, 1 / 48)]); T = np.arange(q["t0"], q["t1"] + .3, 1 / 48); huiput.append(X[:, 2].max()); vali = min(vali, min(np.hypot(*(x[:2] - poika(t))) for x, t in zip(X, T) if x[2] < 1.35)); c = vari["oksa" in q]
            for x in X[::2]: cv2.circle(im, m(*x[:2]), 1, c, -1); cv2.circle(im, (int(ox + 450 + (x[0] - .3) * 200), int(880 - x[2] * 85)), 1, c, -1)
            R = q["R2"][:, 0] * TIKUT[q["j"]]["L"] / 2; cv2.line(im, m(*(q["p2"] - R)[:2]), m(*(q["p2"] + R)[:2]), c, 3); a, b = heitto(q, q["t1"] - 1e-6)[0], heitto(q, q["t1"])[0]; assert np.linalg.norm(a - b) < 1e-3, "hyppy kosketuksessa"
        cv2.rectangle(im, m(LK["x"] - LK["pituus"] / 2, LK["y"] + LK["leveys"] / 2), m(LK["x"] + LK["pituus"] / 2, LK["y"] - LK["leveys"] / 2), (90, 90, 90), 2); [cv2.circle(im, m(*poika(t)), 3, (0, 150, 0), -1) for t in np.arange(*OT.OTOKSET[otos]["t"], .1)]; cv2.circle(im, m(OT.LASKUPUU["x"], OT.LASKUPUU["y"]), int(200 * OT.LASKUPUU["r"]), (30, 60, 120), 3); print(otos, "huiput m", np.round(huiput, 2), "| lähin etäisyys pojasta alle 1,35 m korkeudella", round(vali, 2), "m | osumat s", [round(q["t1"], 3) for q in HEITOT[10 * k:10 * k + 10]])
    for j in range(10):                                                                  # rivi: ei hyppyjä, ja osuma täsmälleen sävelellä
        T = np.arange(OT.OTOKSET["T"]["t"][0], OT.OTOKSET["T"]["t"][1], 1 / 240); X = [riviin(j, t) for t in T]; z = np.array([np.nan if x is None else x[0][2] for x in X]); i = int(np.nanargmin(np.where(T < [*OT.KVINTOLIT[0], *OT.KVINTOLIT[1]][j] + .01, z, 9))); assert abs(T[i] - [*OT.KVINTOLIT[0], *OT.KVINTOLIT[1]][j]) < .012, (j, T[i])
    R, s, a = jalki(); d = np.hypot(np.maximum(np.abs(R.X[:, 0] - LK["x"]) - LK["pituus"] / 2, 0), np.maximum(np.abs(R.X[:, 1] - LK["y"]) - LK["leveys"] / 2, 0)); print("rivi osuu sävelille | jälki", round(R.L, 1), "m, lähimmillään", round(float(d.min()), 2), "m laudasta |", [round(q.L, 1) for q in PUUSKAT], "m puuskat"); cv2.imwrite(kuva, im)


if __name__ == "__main__": tarkista(sys.argv[1])
