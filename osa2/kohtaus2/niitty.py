"""Kohtauksen 2 niitty ja koti, kaikki otokset, joiden maa on niitty: kesäniitty illalla, tallattu polku, harmaa hirsitalo kumpareella vastavalossa ja kuusimetsän reuna, josta poika tuli. Paikat, aurinko ja kamerat tulevat tiedostosta otokset.py.
nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera) = sama rajapinta kuin kohtaus1/maisema.py. ajassa(t) joka ruudussa: tuulenpuuskat ja juoksujälki heinässä, tikut ja lauta (kaikki leikki.py) ja pilvien hidas ajelehtiminen.
Talon varjo on oikea varjo: harja on suora viiva korkeudella HARJA_Z, ja sen reuna osuu polulla kohtaan OT.TALO["reuna"]. Aurinko on kesäisen pehmeä (AURINGON_KOKO), joten talon varjon reuna on polulla noin 0,8 metriä leveä.
Heinä on tuppaina: jokainen tupas on instanssi, jonka kallistus ja vaaleus lasketaan numpyllä, joten verkkoja ei lasketa uudestaan. Kuuset ovat I osan lumeton kuusi (elokuva/tykky.py, build/elokuva/puut/tykky.npz)."""
import importlib.util
import math
import pathlib
import sys

import bpy
import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")) if p not in sys.path]
import liikkeet as LI
import maisema as MS
import nayttamo as N
import paikat as Q
import rantavesi as RV
from solmut import uusi

if "k2_otokset" not in sys.modules: _s = importlib.util.spec_from_file_location("k2_otokset", J / "osa2/kohtaus2/otokset.py"); sys.modules["k2_otokset"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["k2_otokset"])
if "k2_leikki" not in sys.modules: _s = importlib.util.spec_from_file_location("k2_leikki", J / "osa2/kohtaus2/leikki.py"); sys.modules["k2_leikki"] = importlib.util.module_from_spec(_s); _s.loader.exec_module(sys.modules["k2_leikki"])
OT, LE = sys.modules["k2_otokset"], sys.modules["k2_leikki"]
AZ = -math.atan2(*OT.AURINKO["niitty"])                                                    # auringon suunta (0 = +y), sama merkki kuin rantavesi.AURINKO
HARJA_Z = (OT.TALO["y"] - OT.TALO["reuna"]) * math.tan(OT.KORKEUS)                         # noin 6 m niityn tason yläpuolella
AURINGON_KOKO, AURINGON_VARI = math.radians(1.3), (1.0, .79, .52)
VESI_Z, KIERTO = -1.15, math.radians(54)                                                 # järven pinta · kohtauksen 1 maailma käännettynä niin, että sen aurinko on täällä suoraan edessä: sama järvi ja sama harju jäävät vasemmalle
TALO_X, PIIPPU_X = (-8.6, 4.6), -7.6                                                       # piippu on niin sivulla, ettei sen varjo näy otoksessa E: siellä se näytti toiselta ihmiseltä
VAALEA = (.76, .74, .50)                                                                # heinän nurja puoli tuulessa
OLKI, JALJEN_HEHKU = (.80, .70, .37), .34                                               # kaatunut olki: vaalea, ja hehku pitää sen vaaleana myös pystyn heinän varjossa
UTU = (.66, .665, .60)
_T = dict(nurmet=[], umpeen=0.0)                                                         # umpeen: otoksessa K vanha polku on ruohon peitossa, jotta heinässä on vain yhdet jäljet
S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def maa(x, y):
    """Maan pinta: sopimuksen korkeus, vasemmalla rinne järveen (rantaviiva x noin -45). Talon takana maa laskee, joten kumpareen laki on niityn raja. Polulla ja pojan lähellä täsmälleen OT.korkeus."""
    x, y = np.asarray(x, float), np.asarray(y, float); u = S_(-x + 1.6 * np.sin(y * .11), 36, 52); z = OT.korkeus("niitty", x, y); z = z - S_(-x, 15, 34) * (np.maximum(z, 0) + .45) - 1.3 * S_(y, 58, 76); return z * (1 - u) + (VESI_Z - 1.2) * u


def heinan_korkeus(x, y):
    """Metriä: niityllä 30-40 cm, polulla ja sen reunoilla lyhyttä, talon pihapiirissä matalaa (talon varjon reuna piirtyy lyhyelle ruoholle suorana), laudan ympärillä tallattua ruohoa (leikkipaikka)."""
    d = OT.polku("niitty", x, y); return .035 + (.33 * (1 - .60 * S_(y, 4.0, 13.5)) + .05 * S_(y, 26, 40) - .14 * S_(-y, 11, 15)) * np.maximum(S_(d, .34, 1.25), _T["umpeen"]) * (1 - .82 * LE.leikkipaikka(x, y))


def nakyy(x, y, vara=.10):
    """Näkyykö maan kohta jossakin niityn otoksista (heinää kasvatetaan vain sinne)."""
    P = np.stack([x, y, maa(x, y) + .15], -1); ok = np.zeros(len(P), bool)
    for q in OT.OTOKSET.values():
        if q["maa"] != "niitty": continue
        c, k, mm = (np.array(a, float) for a in q["kamera"]); f = (k - c) / np.linalg.norm(k - c); o = np.cross(f, [0, 0, 1.0]); o /= np.linalg.norm(o); d = P - c; z = np.maximum(d @ f, 1e-3); s = float(mm) / 36; v = vara + .8 / z
        ok |= (d @ f > .3) & (np.abs(s * (d @ o) / z) < .5 + v) & (np.abs(s * (d @ np.cross(o, f)) / z) < .5 * q["koko"][1] / q["koko"][0] + v)
    return ok


# ---------- aineet ----------

def aine(nimi, vari, kuulto=0.0, utu=0.0, karheus=.9, kuultovari=(1.22, 1.18, .78), pystyssa=0.0, hehku=None):
    """Mattapinta. kuulto = osuus, joka läpäisee valon (heinä ja lehdet hehkuvat vastavalossa); utu = ilman harmaus 160 metrin päässä. Vetojen suunta (attribuutti suunta) kääntyy instanssin mukana.
    hehku(q) = kuinka paljon pinta näkyy omalla värillään myös varjossa (kaatunut heinä K-kuvassa).
    pystyssa = ruohoinen maa: matala aurinko osuu pystyihin korsiin eikä vaakasuoraan pintaan, joten pinnan normaali kallistuu aurinkoon. Siksi varjo piirtyy maahan selvästi."""
    mt, q, ul = uusi(nimi); P = q.n("ShaderNodeNewGeometry", ulos="Position"); v = vari(q, P); b = q.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karheus, "Specular IOR Level": .12, "Normal": q.v("NORMALIZE", q.v("ADD", q.n("ShaderNodeNewGeometry", ulos="Normal"), (-math.sin(AZ) * pystyssa, math.cos(AZ) * pystyssa, 0))) if pystyssa else None}).outputs[0]
    if kuulto: b = q.n("ShaderNodeMixShader", {0: kuulto, 1: b, 2: q.n("ShaderNodeBsdfTranslucent", {"Color": q.v("MULTIPLY", v, kuultovari)})}).outputs[0]
    if hehku: b = q.n("ShaderNodeAddShader", {0: b, 1: q.n("ShaderNodeEmission", {"Color": v, "Strength": hehku(q)})}).outputs[0]
    if utu: b = q.n("ShaderNodeMixShader", {0: q.ala(q.n("ShaderNodeCameraData", ulos="View Distance"), 25, 170, 0, utu), 1: b, 2: q.n("ShaderNodeEmission", {"Color": UTU})}).outputs[0]
    q.t.links.new(b, ul.inputs[0]); a = mt.node_tree.nodes.new("ShaderNodeOutputAOV"); a.aov_name = "suunta"; q.t.links.new(q.n("ShaderNodeVectorTransform", {"Vector": q.attr("suunta")}, vector_type="VECTOR", convert_from="OBJECT", convert_to="WORLD").outputs[0], a.inputs["Color"]); return mt


def tupaksen(q, nimi): return q.n("ShaderNodeAttribute", ulos="Fac", attribute_name=nimi, attribute_type="INSTANCER")


def m_heina():
    """Kullanvihreä: tyvi varjoinen, varsi vihreä, latvus kultainen. savy = laikku niityllä, vaal = tuulen puuska, jalki = kaatunut heinä: makaava olki on vaalea koko pituudeltaan."""
    def vari(q, P):
        k, s = q.attr("k", "Fac"), tupaksen(q, "savy"); v = q.vari(q.ala(k, .0, .60), (.120, .138, .062), q.vari(s, (.215, .250, .100), (.345, .330, .150))); v = q.vari(q.ala(k, .55, 1.05), v, q.vari(s, (.385, .385, .185), (.590, .495, .280)))
        v = q.vari(q.m("MULTIPLY", tupaksen(q, "vaal"), q.ala(k, .15, .85)), v, VAALEA); return q.vari(tupaksen(q, "jalki"), v, OLKI)
    return aine("Heina", vari, .44, hehku=lambda q: q.m("MULTIPLY", tupaksen(q, "jalki"), JALJEN_HEHKU))


# ---------- kappaleiden palat ----------

def liita(osat):
    """[(V, F, attribuutit)] yhdeksi verkoksi."""
    n, F = 0, []
    for v, f, _ in osat: F.append(np.asarray(f) + n); n += len(v)
    return np.concatenate([o[0] for o in osat]), np.concatenate(F), {k: np.concatenate([np.asarray(o[2][k], float) for o in osat]) for k in osat[0][2]}


def korret(r, n, sade, lev, pit=(.55, 1.0), taipuu=(.10, .55)):
    """n heinänkortta kolmioina: kaareutuva lehti, joka kapenee kärkeen. Yksikkökorkeus 1; k = osuus korren pituudesta."""
    p, a, L, w, tai = r.normal(0, sade * .5, (n, 2)), r.uniform(0, 6.283, n), r.uniform(*pit, n), lev * r.uniform(.7, 1.3, n), r.uniform(*taipuu, n); e, y = np.stack([np.cos(a), np.sin(a)], 1), np.stack([-np.sin(a), np.cos(a)], 1); V, K_ = [], []
    for t, le in ((0, .8), (.42, 1.0), (.78, .66)):
        c = np.column_stack([p + e * (tai * L * t * t)[:, None], L * (t - .30 * tai * t * t)])
        for g in (-1, 1): V.append(c + np.column_stack([y * (g * w * le)[:, None], 0 * L])); K_.append(np.full(n, t) * L)
    V.append(np.column_stack([p + e * (tai * L)[:, None], L * (1 - .30 * tai)])); K_.append(L); V, K_ = np.stack(V, 1), np.stack(K_, 1); F = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 6]])[None] + 7 * np.arange(n)[:, None, None]
    s = V[:, 6] - V[:, 0]; s /= np.linalg.norm(s, axis=1, keepdims=True); return V.reshape(-1, 3), F.reshape(-1, 3), dict(k=K_.ravel(), suunta=np.repeat(s, 7, 0))


def royhyt(r, n, sade):
    """Timotein ja nurmilauhan röyhyjä: ohut korsi ja pitkänomainen kultainen latva kahtena ristikkäisenä vinoneliönä."""
    osat = [korret(r, n, sade, .006, (.80, 1.0), (.05, .25))]; v = osat[0][0].reshape(-1, 7, 3)
    for ky in (0, 1):
        a, d = v[:, 6], v[:, 6] - v[:, 4]; d = d / np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(d, r.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True); L = r.uniform(.10, .20, (n, 1)); W = np.stack([a - d * .03, a + d * L * .45 + s * .019, a + d * L, a + d * L * .45 - s * .019], 1)
        osat.append((W.reshape(-1, 3), (np.array([[0, 1, 2], [0, 2, 3]])[None] + 4 * np.arange(n)[:, None, None]).reshape(-1, 3), dict(k=np.full(4 * n, 1.15), suunta=np.repeat(d, 4, 0))))
    return liita(osat)


def istuta(KR, nimi, P, koko, r, obs, numero, savy=None, jaykka=1.0, kall=.05):
    """Instanssit pisteisiin; muistaa kunkin tupaksen paikan, jotta ajassa(t) voi taivuttaa sen."""
    ki = r.uniform(0, 6.283, len(P)); ob = KR.RA.instanssit(nimi, P, koko, ki, obs, 0); x0, y0 = r.normal(0, kall, (2, len(P)))
    for k in ("savy", "vaal", "jalki"): ob.data.attributes.new(k, "FLOAT", "POINT")
    ob.data.attributes["savy"].data.foreach_set("value", np.asarray(np.zeros(len(P)) if savy is None else savy, np.float32)); [KR.aseta_id(q, numero) for q in [ob, *obs]]
    _T["nurmet"].append(dict(ob=ob, x=P[:, 0], y=P[:, 1], ki=ki, x0=x0, y0=y0, jaykka=jaykka, kaatuu=1 / max(jaykka, .5), viive=1.7 * KR.RA.kohina(P[:, 0], P[:, 1], 1.3, 2, 3), oma=r.uniform(.8, 1.2, len(P)))); return ob


# ---------- niitty ----------

def maaverkko(KR):
    """Maa: polun ympärillä tiheä, kauempana harva. Polku on tallattua kuivaa ruohoa ja multaa."""
    RA = KR.RA; ax = lambda *v: np.concatenate([np.arange(a, b, d) for a, b, d in v]); X, Y = np.meshgrid(ax((-150, -56, 4), (-56, -16, 1.2), (-16, -2.4, .4), (-2.4, 2.4, .08), (2.4, 16, .4), (16, 110, 1.6)), ax((-60, -21, 1.2), (-21, 17, .11), (17, 60, .5), (60, 190, 2.5)), indexing="ij"); n, m = X.shape; i = np.arange(n * m).reshape(n, m)
    d = OT.polku("niitty", X, Y); w = np.clip(1.15 - d / .42 + .30 * RA.kohina(X, Y, .5, 3, 4), 0, 1) * (1 - _T["umpeen"]); Z = maa(X, Y) + .012 * RA.kohina(X, Y, .35, 3, 9) * (d < 3)
    def vari(q, P):
        k, w = q.kohina(P, 1.1, 4, .6), q.attr("tallattu", "Fac"); v = q.vari(q.ala(q.kohina(P, .16, 3, .55), .35, .65), (.140, .160, .066), (.230, .222, .100)); v = q.vari(q.ala(k, .35, .70, 0, .5), v, (.300, .265, .135)); v = q.vari(q.attr("alla", "Fac"), v, (.115, .120, .060)); return q.vari(w, v, q.vari(q.ala(q.kohina(P, 3.4, 4, .65), .36, .62), (.165, .155, .085), (.310, .262, .165)))
    ob = Q.verkko("niityn maa", np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), aine("Niityn maa", vari, utu=.16, pystyssa=.34), dict(tallattu=w.ravel(), alla=np.clip(np.where(nakyy(X.ravel(), Y.ravel()) & (Y.ravel() < 30), 1.15 * (heinan_korkeus(X, Y).ravel() - .10) / .26, 0) + .7 * S_(-Y.ravel(), 12, 19), 0, 1), suunta=np.stack([.35 * np.sin(X * 2 + Y), 0 * X + 1, 0 * X], -1).reshape(-1, 3)), silea=True); return KR.aseta_id(ob, "kallio")


def heinikko(KR, loki):
    r = np.random.default_rng(21); RA = KR.RA; mt = m_heina(); _T["nurmet"].clear()
    heinat = lambda ni, n, sade, lev: [Q.verkko(f"{ni}{j}", *(lambda q: (q[0], q[1], mt, q[2]))(liita([korret(r, n, sade, lev), royhyt(r, n // (5 if j % 3 else 3), sade)]))) for j in range(8)]
    n = 92 * 68 * 30; x, y = r.uniform(-46, 46, n), r.uniform(-20, 48, n); ti = 6.5 + 23.5 * (1 - S_(np.abs(x), 6, 15)) * (1 - S_(y, 11, 21)) * (1 - S_(-y, 9, 13)); ok = r.random(n) < ti / 30; x, y, ti = x[ok], y[ok], 1 - ti[ok] / 30      # lähellä tiheä, kauempana harvempia ja isompia tuppaita
    d = OT.polku("niitty", x, y); talo = (x > TALO_X[0] - .6) & (x < TALO_X[1] + .6) & (np.abs(y - OT.TALO["y"]) < 4); ok = nakyy(x, y) & ((d > .40) | (_T["umpeen"] > 0)) & (x > -43) & ~talo & (r.random(len(x)) < np.maximum(.25 + .75 * S_(d, .4, 1.0), _T["umpeen"])); x, y, ti = x[ok], y[ok], ti[ok]
    la = RA.kohina(x, y, 5.5, 3, 12); ko = heinan_korkeus(x, y) * (1 + .22 * la) * r.uniform(.82, 1.18, len(x)) * (1 + .30 * ti); sa = np.clip(.5 + .75 * RA.kohina(x, y, 9.0, 3, 31) + r.normal(0, .14, len(x)), 0, 1); n1 = len(x); P = np.column_stack([x, y, maa(x, y) - .01]); [istuta(KR, ni, P[m], ko[m], r, obs, "kallio", sa[m], 1.0, .07) for ni, m, obs in (("Niitty", ti < .5, heinat("heina", 34, .30, .0125)), ("Kaukoniitty", ti >= .5, heinat("kaukoheina", 90, .80, .020)))]
    # matala ruoho tuppaiden alla talon puolella ja polun reunoissa: maa ei paista läpi
    mallit = [Q.verkko(f"nurmi{j}", *(lambda q: (q[0], q[1], mt, q[2]))(korret(r, 22, 1.5, .034, (.5, 1.0), (.2, .9)))) for j in range(5)]; n = 56000; x, y = r.uniform(-12, 12, n), r.uniform(-20, 24, n); d = OT.polku("niitty", x, y); w = np.maximum(np.maximum(S_(y, 5, 11), 1 - S_(d, .9, 2.0)), LE.leikkipaikka(x, y)); w = np.maximum(w, _T["umpeen"] * (d < 1.2)); ok = nakyy(x, y) & ((d > .42) | (_T["umpeen"] > 0)) & (r.random(n) < w); x, y = x[ok], y[ok]
    sa = np.clip(.45 + .75 * RA.kohina(x, y, 9.0, 3, 31) + r.normal(0, .14, len(x)), 0, 1); istuta(KR, "Nurmi", np.column_stack([x, y, maa(x, y) - .005]), np.minimum(heinan_korkeus(x, y), .15) * r.uniform(.55, .95, len(x)), r, mallit, "kanerva", sa, .6, .08); n1 += len(x)
    # polku: lyhyt tallattu ruoho, keskellä harvinta; varpaat ja varjon kärki näkyvät
    mallit = [Q.verkko(f"polkuruoho{j}", *(lambda q: (q[0], q[1], mt, q[2]))(korret(r, 16, 1.7, .055, (.45, 1.0), (.3, 1.1)))) for j in range(5)]
    n = 30000; y = r.uniform(-20, 34, n); x = r.normal(0, .42, n); d = OT.polku("niitty", x, y); ok = nakyy(x, y) & (r.random(n) < (.10 + .90 * S_(d, .10, .42)) * (1 - _T["umpeen"])); x, y, d = x[ok], y[ok], d[ok]; istuta(KR, "Polkuruoho", np.column_stack([x, y, maa(x, y) - .004]), (.030 + .055 * S_(d, .2, .55)) * r.uniform(.6, 1.3, len(x)), r, mallit, "kallio", r.uniform(.3, 1, len(x)), .25, .1); n2 = len(x)
    # päivänkakkarat ja puna-apila laikkuina
    def kvari(q, P): l = q.attr("k", "Fac"); v = q.vari(q.ala(l, .5, .6), (.10, .14, .035), (.80, .79, .72)); v = q.vari(q.ala(l, 1.5, 1.6), v, (.66, .43, .06)); return q.vari(q.ala(l, 2.5, 2.6), v, (.40, .20, .24))
    mk = aine("Niitynkukat", kvari, .25, kuultovari=(1.0, 1.0, .95)); v0, f0 = KR.pallo(1); kakkara, apila = [], []
    for j in range(4):
        V, F, A = korret(r, 1, .02, .010, (.95, 1.0), (.05, .3)); p = V[6]; e = np.array([r.normal(0, .35), r.normal(0, .35), 1.0]); e /= np.linalg.norm(e); s = np.cross(e, [1.0, 0, 0]); s /= np.linalg.norm(s); u = np.cross(e, s); a = np.arange(16) * 2 * np.pi / 16
        ke = lambda R, h, l, n=16: (np.vstack([p + e * h, p + R[:, None] * (np.cos(a)[:, None] * s + np.sin(a)[:, None] * u)]), np.array([[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]), dict(k=np.full(n + 1, l), suunta=np.tile(u, (n + 1, 1)))); A["k"] = 0 * A["k"]
        kakkara.append(Q.verkko(f"kakkara{j}", *(lambda q: (q[0], q[1], mk, q[2]))(liita([(V, F, A), ke(.072 * np.where(np.arange(16) % 2, 1, .72), .004, 1.0), ke(np.full(16, .022), .016, 2.0)]))))
        V, F, A = korret(r, 5, .16, .016, (.45, .8), (.1, .5)); A["k"] = 0 * A["k"]; apila.append(Q.verkko(f"apila{j}", *(lambda q: (q[0], q[1], mk, q[2]))(liita([(V, F, A)] + [(v0 * [.036, .036, .040] + V[7 * i + 6], f0, dict(k=np.full(len(v0), 3.0), suunta=np.tile([0, 0, 1.0], (len(v0), 1)))) for i in range(5)]))))
    for ni, ob, n, s_, ra, kk in (("Kakkarat", kakkara, 15000, 44, .24, 1.12), ("Apilat", apila, 9000, 71, .30, .95)):
        x, y = r.uniform(-24, 24, n), r.uniform(-11, 30, n); d = OT.polku("niitty", x, y); ok = (d > .75) & (RA.kohina(x, y, 3.2, 3, s_) + r.normal(0, .10, n) > ra) & nakyy(x, y); x, y = x[ok], y[ok]; istuta(KR, ni, np.column_stack([x, y, maa(x, y) - .01]), heinan_korkeus(x, y) * r.uniform(.85, 1.15, len(x)) * kk, r, ob, "kanerva", None, .9, .10); print(ni, len(x), file=loki)
    print("heinätuppaita", n1, "polulla", n2, file=loki)


def ajassa(t):
    """Joka ruudussa: kapeat puuskat juoksevat heinässä kuin joku, jälki painuu hänen perässään ja jää, muuten heinä elää vain vähän (leikki.heinassa). Sitten lauta ja tikut, ja pilvet ajelehtivat."""
    for d in _T["nurmet"]:
        ax, ay, va, ja = LE.heinassa(d, t); c, s = np.cos(d["ki"]), np.sin(d["ki"]); uusi_ = np.stack([d["x0"] - ay * c + ax * s, d["y0"] + ay * s + ax * c, va, ja]).astype(np.float32)      # kallistus suuntaan (ax, ay) = kierto akselin (-ay, ax) ympäri, tupaksen omissa akseleissa
        if "nyt" in d and np.abs(uusi_ - d["nyt"]).max() < .005: continue                 # alle parin millimetrin liikettä ei viedä Blenderiin: tyynellä niityllä instansseja ei rakenneta joka ruudussa uudestaan
        for k, v in zip(("kax", "kay", "vaal", "jalki"), uusi_): d["ob"].data.attributes[k].data.foreach_set("value", v)
        d["ob"].data.update(); d["nyt"] = uusi_
    LE.ajassa(t)
    if "pilvet" in bpy.data.objects: MS.pilvet_nousevat(t)


# ---------- talo ----------

def laatikko(x0, x1, y0, y1, z0, z1, d):
    """Kulmikas kappale, tahot erikseen (terävät särmät); d = vetojen suunta."""
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); return c[f].reshape(-1, 3), np.arange(24).reshape(6, 4), dict(suunta=np.tile(np.array(d, float), (24, 1)))


def talo(KR, nimi, x0, x1, y, z0, harja, puoli, seina, aineet, ovi=None, ikkunat=(), kuisti=False, piippu=None):
    """Hirsitalo: harja x-suuntaan korkeudella harja, hirret nurkissa ristissä, jyrkkä päreinen katto. puoli = puolikas syvyys, seina = seinän korkeus."""
    r = np.random.default_rng(len(nimi)); hirsi, pare, tumma, kivi = aineet; H_, z1, zs = [], z0 + seina, harja - .10; n = int(round(seina / .21)); d = seina / n; k = (zs - z1) / puoli
    for i in range(n):
        z = z0 + (i + .5) * d
        for (a, b), su in ((((x0 - .24, y - puoli), (x1 + .24, y - puoli)), 0), (((x0 - .24, y + puoli), (x1 + .24, y + puoli)), 0), (((x0, y - puoli - .24), (x0, y + puoli + .24)), 1), (((x1, y - puoli - .24), (x1, y + puoli + .24)), 1)):
            P = np.linspace([*a, z + su * d * .5], [*b, z + su * d * .5], 9) + r.normal(0, .008, (9, 3)); v, f, t = KR.putki(P, d * .53, 8, .05, i + 7 * su); H_.append((v, f, dict(suunta=t)))
    V, F, A = liita(H_); osat = [Q.verkko(nimi + " hirret", V, F, hirsi, A, silea=True)]; paa = []
    for x in (x0, x1): v = np.array([[x, y - puoli, z1], [x, y + puoli, z1], [x, y, zs], [x, y, zs]], float); paa.append((v, np.array([[0, 1, 2, 3]]), dict(suunta=np.tile([0, 0, 1.0], (4, 1)))))      # päätykolmio pystylaudasta
    paa.append(laatikko(x0 + .1, x1 - .1, y - puoli + .1, y + puoli - .1, z0, z1, (1, 0, 0))); V, F, A = liita(paa); osat.append(Q.verkko(nimi + " paadyt", V, F, hirsi, A))
    ka, ul, ka_x = [], puoli + .55, .42                                                    # katto: kaksi lapetta, harja täsmälleen korkeudella harja
    for g in (-1, 1): P = np.array([[y, harja], [y + g * ul, harja - k * ul], [y + g * ul, harja - k * ul - .13], [y, harja - .16]]); v = np.array([[x, *p] for x in (x0 - ka_x, x1 + ka_x) for p in P], float); f = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [0, 3, 2, 1], [4, 5, 6, 7], [0, 4, 7, 3]]); ka.append((v[f].reshape(-1, 3), np.arange(24).reshape(6, 4), dict(suunta=np.tile([0, g / math.hypot(1, k), -k / math.hypot(1, k)], (24, 1)))))
    if kuisti: a, b, c = kuisti; v = np.array([[a, y - puoli, z1 - .02], [b, y - puoli, z1 - .02], [b, y - puoli - c, z1 - .42], [a, y - puoli - c, z1 - .42]]); ka.append((np.vstack([v, v - [0, 0, .1]]), np.array([[0, 1, 2, 3], [7, 6, 5, 4], [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5], [0, 1, 5, 4]]), dict(suunta=np.tile([0, -1.0, -.4], (8, 1)))))
    V, F, A = liita(ka); osat.append(Q.verkko(nimi + " katto", V, F, pare, A)); mu = [laatikko(ovi[0], ovi[1], y - puoli - .14, y - puoli, z0, z0 + 1.75, (0, 0, 1))] if ovi else []; mu += [laatikko(a - .32, a + .32, y - puoli - .14, y - puoli, z0 + .85, z0 + 1.55, (0, 0, 1)) for a in ikkunat]
    if kuisti: mu += [laatikko(x - .06, x + .06, y - puoli - c + .06, y - puoli - c + .18, z0 - .3, z1 - .45, (0, 0, 1)) for x in (a + .12, b - .12)]
    if mu: V, F, A = liita(mu); osat.append(Q.verkko(nimi + " aukot", V, F, tumma, A))
    ki = [laatikko(x0 - .05, x1 + .05, y - puoli - .06, y + puoli + .06, z0 - .8, z0, (1, 0, 0))] + ([laatikko(piippu - .45, piippu + .45, y - .32, y + .32, harja - .6, harja + .62, (1, 0, 0)), laatikko(piippu - .52, piippu + .52, y - .39, y + .39, harja + .50, harja + .62, (1, 0, 0))] if piippu is not None else [])
    V, F, A = liita(ki); osat.append(Q.verkko(nimi + " kivi", V, F, kivi, A)); [KR.aseta_id(q, "harju") for q in osat]; return osat


def koti(KR):
    """Tupa, kuisti ja piippu, vieressä aitta. Ilta-aurinko on suoraan takana, joten pihan puoli on viileässä varjossa. Maalarille talo on "harju": pienet hillityt vedot, koska se on kuvassa pieni."""
    hirsi = aine("Harmaa hirsi", lambda q, P: q.vari(q.ala(q.kohina(q.v("MULTIPLY", P, (.35, 1, 6)), 2.2, 4, .6), .3, .7), (.105, .098, .092), (.215, .198, .178)), utu=.10); pare = aine("Paree", lambda q, P: q.vari(q.ala(q.kohina(q.v("MULTIPLY", P, (3.2, .7, .7)), 2.0, 4, .65), .3, .7), (.120, .110, .100), (.245, .222, .192)), utu=.10)
    tumma = aine("Ovi ja ikkuna", lambda q, P: (.045, .042, .044), utu=.10); kivi = aine("Kivijalka", lambda q, P: q.vari(q.ala(q.kohina(P, 1.8, 4, .6), .35, .65), (.150, .140, .135), (.300, .275, .245)), utu=.10); A = (hirsi, pare, tumma, kivi); y = OT.TALO["y"]
    talo(KR, "tupa", *TALO_X, y, 1.88, HARJA_Z, 2.65, 1.98, A, ovi=(-.45, .45), ikkunat=(-6.6, -2.4, 2.9), kuisti=(-1.15, 1.15, 1.5), piippu=PIIPPU_X); talo(KR, "aitta", 9.4, 12.8, y + 2.5, 1.85, 4.72, 1.65, 1.62, A, ovi=(10.7, 11.5))


# ---------- puut ----------

def kuuset(KR, r, P, koko, nimi, mt, numero, malleja=(0, 2, 3, 5)):
    """I osan lumeton kuusi (9 m) instansseina."""
    f = J / "build/elokuva/puut/tykky.npz"; obs = []
    for j in malleja:
        me = f"kuusi{j}"
        if me not in bpy.data.meshes:
            d = np.load(f); V, k = d[f"H{j}"].reshape(-1, 3), np.maximum(d[f"K{j}"], 0); s = V * [1, 1, 0]; s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-3; s = s * [1, 1, 0] - [0, 0, .75]; q = Q.verkko(me, V, np.arange(len(V)).reshape(-1, 3), mt, dict(puu=k, suunta=np.where(k[:, None] > .5, [0, 0, 1.0], s))); bpy.data.meshes[q.data.name].name = me; q.data.use_fake_user = True; bpy.data.objects.remove(q)
        q = bpy.data.objects.new(f"{nimi}{j}", bpy.data.meshes[me]); bpy.context.scene.collection.objects.link(q); obs.append(KR.aseta_id(q, numero))
    ob = KR.RA.instanssit(nimi, np.asarray(P, float), koko, r.uniform(0, 6.283, len(P)), obs, .02); ob.visible_shadow = nimi == "Metsanreuna"; return KR.aseta_id(ob, numero)


def metsa(KR, loki):
    """Kolme reunaa: takana tumma kuusikko, josta poika tuli (polku katoaa sen aukkoon), oikealla niityn reuna ja talon takana etäinen metsä vastavalossa. Vain takareuna varjostaa, ja sen varjo lankeaa poispäin."""
    r = np.random.default_rng(33); mt = aine("Kuusi", lambda q, P: q.vari(q.attr("puu", "Fac"), q.vari(q.ala(q.kohina(P, .9, 3, .6), .3, .7), (.027, .046, .028), (.064, .086, .041)), (.036, .034, .029)), utu=.30, karheus=1.0); c = OT.OTOKSET["P"]["kamera"][0]
    x, y = r.uniform(-46, 48, 1000), -12.6 - 17 * r.random(1000) ** 1.3; ok = np.abs(x) > np.where(y > -23, 2.3 + .10 * (-12.6 - y), 0); ok &= (np.abs(x - c[0]) > np.maximum((y - c[1]) * .74 + 3.6, 3.4)) | (y < c[1] - 4.5); x, y = x[ok], y[ok]; o = []
    for i in range(len(x)):
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > 2.0 ** 2 for j in o): o.append(i)
    x, y = x[o], y[o]; ko = r.uniform(1.25, 1.95, len(x)) * np.where(y > -15, .82, 1.0); kuuset(KR, r, np.column_stack([x, y, maa(x, y) - .15]), ko, "Metsanreuna", mt, "neulaset"); n1 = len(x)
    L = np.array([(-40, 124), (0, 113), (28, 108), (47, 92), (52, 60), (50, 20), (49, -14)], float); m = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; ulos = lambda q, d: (lambda p, e: (p[0] - e[1] * d, p[1] + e[0] * d))([np.interp(q, m, L[:, c]) for c in (0, 1)], (lambda a, b: np.array([a, b]) / np.hypot(a, b))(*[np.interp(q + 4, m, L[:, c]) - np.interp(q - 4, m, L[:, c]) for c in (0, 1)]))
    for ni, (X, Y), z0, z1, nu in (("metsan tausta", (np.linspace(-75, 75, 151), np.full(151, -31.5)), 18.0, 23.0, "neulaset"), ("kaukometsan tausta", ulos(np.linspace(4, m[-1] - 4, 200), 21.0), 6.5, 9.5, "neulaset")):      # metsän sisus: puiden välistä ei näy taivasta
        z = maa(X, Y); n = len(X); V = np.concatenate([np.stack([X, Y, z - 1], -1), np.stack([X, Y, z + r.uniform(z0, z1, n)], -1)]); i = np.arange(n - 1); q = KR.aseta_id(Q.verkko(ni, V, np.stack([i, i + 1, i + 1 + n, i + n], -1), aine(ni, lambda q, P: (.016, .025, .017), utu=.26 if ni[0] == "k" else 0.0), dict(suunta=np.tile([0, 0, 1.0], (2 * n, 1)))), nu); q.visible_shadow = False
    x, y = ulos(r.uniform(4, m[-1] - 4, 620), 20 * r.random(620) ** 1.3); kuuset(KR, r, np.column_stack([x, y, maa(x, y) - .2]), r.uniform(1.0, 1.85, len(x)), "Kaukometsa", mt, "neulaset"); print("kuusia", n1, len(x), file=loki)


def lehvasto(r, P, koko):
    """Lehdet pisteisiin P: pieniä vinoneliöitä eri asennoissa."""
    n = len(P); e = r.normal(0, 1, (n, 3)) - [0, 0, .5]; e /= np.linalg.norm(e, axis=1, keepdims=True); s = np.cross(e, r.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True); L = r.uniform(.7, 1.3, (n, 1)) * koko; return np.stack([P, P + e * L * .5 + s * L * .42, P + e * L, P + e * L * .5 - s * L * .42], 1).reshape(-1, 3), np.arange(4 * n).reshape(n, 4)


def lehtipuut(KR, loki):
    """Muutama koivu talon ympärillä (eivät varjosta: niityllä on vain talon varjo) ja pajupensaita metsän reunassa."""
    r = np.random.default_rng(5); tuohi = aine("Tuohi", lambda q, P: q.vari(q.ala(q.kohina(q.v("MULTIPLY", P, (2, 2, 9)), 1.0, 3, .6), .54, .62), (.56, .53, .47), (.060, .052, .045)), utu=.10); lehti = aine("Koivunlehti", lambda q, P: q.vari(q.ala(q.kohina(P, .8, 3, .6), .3, .7), (.048, .072, .026), (.110, .130, .048)), .36, .14); mallit = []
    for j, H_ in enumerate((10.5, 8.6)):
        z = np.linspace(-.3, H_, 16); R = np.column_stack([.35 * np.sin(z * .4 + j * 2), .25 * np.sin(z * .55 + j), z]); osat = [KR.putki(R, .013 * H_ * (1 - z / H_ * .92) + .01, 10, .06, j)]; L = []
        for k in range(44):
            u = r.uniform(.22, .99); p = np.array([np.interp(u * H_, z, R[:, c]) for c in range(3)]); a = r.uniform(0, 6.283); l = H_ * (.27 * (1 - u) ** .6 + .05) * r.uniform(.7, 1.15); q = KR.kaareva(r, p, [math.cos(a), math.sin(a), .75], l, 9, .45, -.5); osat.append(KR.putki(q, np.linspace(.035 * (1.2 - u), .008, len(q)), 5, .05, k)); i = r.integers(3, 10, int(95 + 120 * l)); L.append(q[i] + r.normal(0, 1, (len(i), 3)) * [.20, .20, .16] - np.array([0, 0, 1.0]) * r.uniform(0, .75, (len(i), 1)))
        V, F, A = liita([(v, f, dict(suunta=t)) for v, f, t in osat]); a = Q.verkko(f"koivunrunko{j}", V, F, tuohi, A, silea=True); V, F = lehvasto(r, np.concatenate(L), .15); b = Q.verkko(f"koivunlehdet{j}", V, F, lehti, dict(suunta=np.tile([.15, 0, -1.0], (len(V), 1)))); mallit.append((a, b)); [bpy.context.scene.collection.objects.unlink(q) for q in (a, b)]
    for j, (x, y, ko, k) in enumerate(((-13.2, 52.5, 1.0, .3), (-16.4, 47.0, .92, 2.0), (-11.6, 57.5, .85, 4.1), (7.0, 56.0, .95, 1.2), (15.6, 50.0, 1.05, 3.3), (18.3, 55.0, .9, 5.2))):
        for q0, ni in zip(mallit[j % 2], ("honka", "neulaset")): q = bpy.data.objects.new(f"koivu{j}", q0.data); bpy.context.scene.collection.objects.link(q); q.location, q.rotation_euler.z, q.scale = (x, y, float(maa(x, y))), k, (ko,) * 3; q.visible_shadow = False; KR.aseta_id(q, ni)
    paju = aine("Pensas", lambda q, P: q.vari(q.ala(q.kohina(P, 1.1, 3, .6), .3, .7), (.050, .070, .030), (.120, .132, .052)), .30, .2); obs = []
    for j in range(3): v0, _ = KR.pallo(3); i = r.integers(0, len(v0), 5200); c = r.normal(0, 1, (9, 3)) * [.62, .55, .22] + [0, 0, .85]; P = c[r.integers(0, 9, 5200)] + v0[i] * r.uniform(.25, .52, (5200, 1)) * [1, 1, 1.1]; V, F = lehvasto(r, P[P[:, 2] > .05], .11); obs.append(Q.verkko(f"pensas{j}", V, F, paju, dict(suunta=np.tile([.1, 0, 1.0], (len(V), 1)))))
    P = np.array([(-6.4, -11.2, .95), (-8.3, -12.0, 1.25), (-13.5, -11.6, 1.1), (6.9, -11.6, 1.05), (9.0, -11.0, .8), (15.5, -12.0, 1.3), (-20.0, -11.0, 1.2), (-41.5, 6, 1.3), (-42, 21, 1.5), (-41, 39, 1.2)]); ob = KR.RA.instanssit("Pensaat", np.column_stack([P[:, :2], maa(P[:, 0], P[:, 1]) - .05]), P[:, 2], r.uniform(0, 6.283, len(P)), obs, .05); KR.aseta_id(ob, "neulaset"); [KR.aseta_id(q, "neulaset") for q in obs]


# ---------- taivas, järvi ja kokoaminen ----------

def taivas(o, KR):
    """Kohtauksen 1 taivas: lämmin puoli on nyt suoraan talon takana. Aurinko näkyy vaaleana kiekkona udun läpi, ja samat kumpupilvet ovat sen molemmin puolin."""
    vanha = RV.AURINKO; RV.AURINKO = (AZ, OT.KORKEUS); a = MS.valo(o); a.data.angle, a.data.color = AURINGON_KOKO, AURINGON_VARI; q = MS.S(o.s.world.node_tree); bg = next(n for n in q.t.nodes if n.type == "BACKGROUND"); v = bg.inputs["Color"].links[0].from_socket
    su = np.array([-math.sin(AZ) * math.cos(OT.KORKEUS), math.cos(AZ) * math.cos(OT.KORKEUS), math.sin(OT.KORKEUS)]); k = q.m("ARCCOSINE", q.m("MINIMUM", q.v("DOT_PRODUCT", q.n("ShaderNodeTexCoord", ulos="Generated"), tuple(su)), 1.0)); q.t.links.new(q.vari(q.ala(k, .02, .36, .70, 0), v, (.90, .81, .62)), bg.inputs["Color"])
    c = np.array(OT.OTOKSET["P"]["kamera"][0]); a_ = np.arange(48) * 2 * math.pi / 48; e = np.cross(su, [0, 0, 1.0]); e /= np.linalg.norm(e); mt, k_, ul = uusi("Auringon kiekko"); k_.t.links.new(k_.n("ShaderNodeEmission", {"Color": (1.0, .955, .80)}).outputs[0], ul.inputs[0])
    ki = Q.verkko("auringon kiekko", np.vstack([c + su * 7500, c + su * 7500 + 7500 * math.tan(math.radians(.85)) * (np.cos(a_)[:, None] * e + np.sin(a_)[:, None] * np.cross(e, su))]), np.array([[0, 1 + n, 1 + (n + 1) % 48] for n in range(48)]), mt); KR.aseta_id(ki, "pilvi"); ki.visible_shadow = ki.visible_diffuse = ki.visible_glossy = False
    RV.AURINKO = (math.radians(-25), OT.KORKEUS); em = MS.pilvet(KR); em.rotation_euler.z = math.radians(-7.9); RV.AURINKO = vanha; return a                     # pilvikuva tarvitsee auringon sivulta: sama vastavalo, joka jättää reunan hohtamaan


def jarvi(o, KR):
    """Kohtauksen 1 järvi ja harju vasemmalla, käännettynä niin kuin ne ovat aurinkoon nähden."""
    ennen = set(bpy.data.objects); KR.harju(o)
    for q in set(bpy.data.objects) - ennen:
        if q.name.split(".")[0] in ("harju", "Kaukomannyt"): q.rotation_euler.z, q.location.z, q.visible_shadow = KIERTO, VESI_Z, False
    vb, aika = RV.vesi(KR); vb.location.z = VESI_Z; return aika


def otos(t, kamera):
    """Otoksen nimi kamerasta; kun kahdella on sama kamera, hetki ratkaisee."""
    ni = [k for k, q in OT.OTOKSET.items() if q["maa"] == "niitty" and q["kamera"] == kamera]; return min(ni, key=lambda k: abs(np.clip(t, *OT.OTOKSET[k]["t"]) - t), default=None)


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera):
    KR, _ = LI.ranta(); s = o.s; taivas(o, KR); aika = jarvi(o, KR); vanhat, MS.SAVYT = MS.SAVYT, tuple(q for q in MS.SAVYT if q[0] in bpy.data.materials); MS.hillitse(loki); MS.SAVYT = vanhat
    ni = otos(float(o.t[0]), kamera); _T["umpeen"] = .80 if ni == "K" else 0.0; LE.JALKI.update(valo=1.0 if ni == "K" else .40, linssi=ni in ("L", "U")); LE.jalki(h, loki); maaverkko(KR); heinikko(KR, loki); koti(KR); metsa(KR, loki); lehtipuut(KR, loki); LE.nayttamo(o, KR, ni, loki)
    N.renderi(s, koko, naytteet, liike=False); s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces = 9, 3, 6, 8; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *kamera); s.camera.data.clip_end, s.camera.data.sensor_fit = 9000, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2])); ajassa(float(o.t[0])); return dict(aika=aika)
