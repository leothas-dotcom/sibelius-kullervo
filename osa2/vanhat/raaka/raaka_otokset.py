"""Raakaversion ohjaus: mitä poika tekee jokaisessa kuvassa, 0:00-14:02 (29.12.2026). Kamera, hetket ja paikat tulevat kohtausten 1-5 omista otoslistoista ja tiedostosta otoslista_6_14.json; tässä on vain liike (tallenteet omassa vauhdissaan), suunta ja kuvan omat lisät: roiskeet, vaahto, muta, ilme.
  python osa2/raaka_otokset.py arkki ulos.jpg k7 [kuvia/kuva] [leveys]        yhden kohtauksen (k7) tai kuvien (17,18,D14,a) liike arkkina
  python osa2/raaka_otokset.py ruudut k7 [prosessit] [leveys] [1 = vain puuttuvat]                  ruudut kansioon build/osa2/raaka, 12 kuvaa sekunnissa
  python osa2/raaka_otokset.py video ulos.mp4 [leveys] [crf]                   kaikki ruudut ja ääni yhteen
Suunta on kartan kulma (0 = +y eli järvi, 90 = +x eli tie) tai piste, jota kohti hän on. Yhtään musiikin aikaa ei ole lukuna: cue()."""
import math
import subprocess
import sys
import time
import types
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(J / "osa2"), str(J / "osa2/musiikki")]
import levy
import raaka_kartta as W
from cuet import cue, otoslista

c, LI, OT, ZW = cue, W.LI, W.OT, W.ZW; KAN = J / "build/osa2/raaka"; FPS = 12
S = "82_08"                                                                              # ainoa rauhallinen seisominen


# ---------- liikkeen sanasto ----------
def p(tal, a, b, kohti=None, kun=None, **x): return dict(laji="pala", tal=tal, a=a, b=b, kohti=kohti, kun=kun, **x)
def s(kohti=None, kun=None, tal=S, a=3.4, b=7.9, **x): return dict(laji="seisoo", tal=tal, a=a, b=b, kohti=kohti, kun=kun, **x)
def j(tal, a, b, reitti, kun=None, **x): return dict(laji="juoksu", tal=tal, a=a, b=b, reitti=reitti, kun=kun, **x)


MATKA = {"143_01": 4.6, "16_35": 2.2, "35_17": 2.43, "143_02": 3.5}                      # tallenteiden oma vauhti m/s (mitattu)
_suunta = lambda P, k: 180 - k if np.isscalar(k) else math.degrees(math.atan2(k[0] - P[0], -(k[1] - P[1])))


def liike(o, L, pk, loppu=None, juuri=None, katso=(), hengitys=1.0, kadet=.80):
    """Pojan liike kuvassa: palat peräkkäin. Paikka on kuvan 'poika' ensimmäisellä ruudulla, loppu = missä hän on viimeisellä, juuri = hetki, jolloin lantio on täsmälleen paikassa (istuminen)."""
    T0, T1 = o["t0"], o["t1"]; P = np.array(o["poika"], float); P0 = P.copy(); R_, t = [], T0; su = 180.0
    for n, q in enumerate(L):
        kun = q["kun"] if q["kun"] is not None else t; ek = n == 0; x = {k: v for k, v in q.items() if k not in ("laji", "tal", "a", "b", "kohti", "kun", "reitti", "asti")}
        if q.get("kohti") is not None: su = _suunta(P, q["kohti"])
        if q["laji"] == "seisoo":
            y = dict(tallenne=q["tal"], ajat=("seisoo", q["a"], q["b"], kun), suunta=su, li=.3, rauha=.15); y.update(polvet=True) if q["tal"] == S else None
            if not ek: y["alku"] = kun + .15
            R_.append(dict(y, **x)); t = kun + (q["b"] - q["a"])
        elif q["laji"] == "pala":
            d = abs(q["b"] - q["a"]); y = dict(tallenne=q["tal"], ajat=[(kun, q["a"]), (kun + d, q["b"]), (kun + d + 60, q["b"] + (.02 if q["b"] > q["a"] else -.02))], suunta=su, li=.16); y.update(alku=kun + .08) if not ek else None; R_.append(dict(y, **x)); t = kun + d
        else:
            X = [tuple(P)] + [np.array(a, float) for a in q["reitti"]]; X = np.array([np.array(a, float) for a in X]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; k = q["b"] - q["a"]; m = MATKA.get(q["tal"], 3.0) * k; asti = q.get("asti") or T1 + .2; u = 0.0; f = lambda v: np.array([np.interp(v, l, X[:, 0]), np.interp(v, l, X[:, 1])]) if v <= l[-1] else X[-1] + (X[-1] - X[-2]) / max(1e-6, l[-1] - l[-2]) * (v - l[-1]); i = 0
            while kun < asti and i < 40:
                a_, b_ = f(u), f(u + m); y = dict(tallenne=q["tal"], ajat=[(kun, q["a"]), (kun + k, q["b"])], suunta=_suunta(a_, b_), li=.06)
                if R_: y["alku"] = kun + .04
                R_.append(dict(y, **x)); kun += k; u += m; i += 1
            P = f(u); t = kun; su = R_[-1]["suunta"]
    R_[0]["paikka"] = tuple(P0); tt = T0 - 5 / 24 + np.arange(int(math.ceil((T1 - T0) * 24)) + 10) / 24; e = LI.Reitti(pk.luut, R_, tt, maa=(lambda x, y: W.kor(x, y)) if o.get("tasamaa") is None else (lambda x, y: np.full(np.broadcast(x, y).shape, o["tasamaa"]))); LI.kadet(e, kadet)
    if hengitys: LI.hengittaa(e, [(T0, hengitys, 1.0 + .35 * (hengitys > 1.5))])
    r = e.P()["root"]
    if loppu is not None: i = -8; e.L = e.L + np.array([loppu[0] - r[i, 0], 0, -loppu[1] - r[i, 2]])
    if o.get("paikallaan"): m_ = LI.M.gauss(r[:, [0, 2]] - r[5, [0, 2]], 7) * .92; e.L = e.L.copy(); e.L[:, [0, 2]] -= m_
    if juuri is not None: i = int(np.clip(round((juuri - tt[0]) * 24), 0, e.n - 1)); e.L = e.L + np.array([P0[0] - r[i, 0], 0, -P0[1] - r[i, 2]])
    if katso: LI.katsoo(e, [q if len(q) > 2 else (*q, .85) for q in katso])
    return e


# ---------- urat rinteessä ja niityllä ----------
_kaari = lambda x, y, r, a, b, l=1.0: np.array([(x + r * math.cos(u) * l, y + r * math.sin(u)) for u in np.linspace(a, b, 22)])
URA_ALAS = np.array([W.maelta(0, y) for y in np.linspace(.4, 19, 24)]); URA_REUNA = np.array([(-69, 33), (-75, 37), (-83, 44), (-88, 49), (-92, 51.5), (-94.3, 53.6)]); URA_TAKAISIN = np.array([(-94.3, 53.6), (-90, 54), (-83, 47), (-77, 39), (-73.5, 35.6)])
SOTKU = [URA_ALAS, URA_REUNA, URA_TAKAISIN, _kaari(-71.5, 37.5, 4.2, 0, 6.3), _kaari(-69.5, 40, 5.5, .8, 5.6, .8), _kaari(-74, 38, 3.2, 2, 7), np.array([(-66, 34), (-70, 39), (-76, 44.5), (-79, 45)]), np.array([(-64, 41), (-69, 41.5), (-74, 39), (-79, 36)]), np.array([(-73, 31), (-71.5, 37), (-71, 44), (-68, 49)]), np.array([(-66, 45), (-70, 43), (-75.6, 43.2)])]
URA_JARVELLE = np.array([(-75.7, 42.3), (-77.9, 49.7), (-80.9, 71.1), (-84.3, 90.3)])
OMAT = [np.array([q for _, q in OT.OTOKSET["P"]["reitti"]], float), np.array([(0, -12.4), (-.4, -10.5), (-.8, -8.4)]), np.array([(-.8, 1.3), (-1, -4), (-.4, -7.4)]), np.array([(.2, -7.7), (2.3, -8.9), (3.1, -10.4)])]
TOINEN = np.array([(-13, 42), (-9, 33), (-6.5, 22), (-4.5, 11), (-2.4, 1), (-1.0, -5.8), (.9, -7.1), (2.2, -8.4), (3.6, -9.3), (3.7, -10.9), (2.5, -11.4), (1.4, -10.6), (.1, -9.2), (-1.8, -6), (-3.6, 1), (-6, 10), (-8.6, 22), (-11, 33), (-14, 42)])
JAAKOT = W.LAUTA, W.MANTY
def kulku(X, t0, t1): l = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; u = np.linspace(0, l[-1], 900); return np.stack([t0 + (t1 - t0) * u / l[-1], np.interp(u, l, X[:, 0]), np.interp(u, l, X[:, 1])], 1)


huuto = lambda *n: (lambda t: "auki" if any(c(x) <= t < c(x) + .95 for x in n) else "kiinni")
RP = lambda x, y, dz=0.0: (x, y, ZW + dz)
def r(kun, x, y, voima=1.0, suunta=None, **k): return dict(t=kun, p=RP(x, y), voima=voima, suunta=suunta, **k)
PK = np.array(W.PUUKKO); JARVI, RANTA = (-24.5, 87.5), (-15.0, 71.5); SU = (-4.0, 96.0)


def ohjaus():
    """Kuvan numero (otoslista_6_14.json) -> liike L ja lisät."""
    k7 = [(-53, 92), (-48, 94.2), (-43, 96), (-36, 92), (-30, 88), (-26.5, 87), (-21.4, 83.6)]; vesi_ = dict(kadet=.80); O = {}
    # --- 6: rinne ---
    ist = dict(maassa=True); tk0 = dict(tupen_kulma=-1.15); KL = [(-75.6, 42.0, 1.5), (-76.6, 42.4, 1.2), (-75.4, 40.8, 1.0)]; O[0] = dict(**tk0, L=[p("114_11", 0, 2.4, 346, oma=(0.1, 3.6), **ist)], juuri=c("tuppi_kalervo"), lako=[(-68.6, 32.4, .75), (-68.1, 32.2, .5)], heilu=lambda t: .55 * math.exp(-1.6 * max(0, t - c("tuppi_heilahtaa"))) * math.sin(6.5 * (t - c("tuppi_heilahtaa"))) if t > c("tuppi_heilahtaa") else 0.0, tuppikuva=(.60, -22, .16, 46), urat=[URA_ALAS], valotus=1.15)
    O[1] = dict(**tk0, L=[p("114_11", 2.4, 3.6, 346, oma=(0.1, 3.6), **ist)], juuri=c("varjo_liukuu_rinteen_yli"), lako=[(-68.6, 32.4, .6)], urat=[URA_ALAS])
    O[2] = dict(valotus=1.35); O[3] = dict(L=[p("69_16", 0, 6.0, (-71.5, 34.8), oma=(.02, .2))], urat=[URA_ALAS]); O[4] = dict(L=[p("91_18", 2.5, 4.5, 346), s()], urat=[URA_ALAS]); O[5] = dict(L=[s(346)], urat=[URA_ALAS], tuuli=lambda t: 1.3 * float(1 - W.ss(c("tuuli_lakkaa"), c("tuuli_lakkaa", 1.0), t)))
    O[6] = dict(L=[p("142_05", 10, 17.1, 300, oma=(10, 10.6))], urat=[URA_ALAS], lako=[(-68.6, 32.4, .8)]); O[7] = dict(L=[p("91_18", 3.2, 8.5, (-66.9, 25.6))], urat=[URA_ALAS], kamera=((-67.0, 26.2, 15.95), (-68.25, 31.9, 14.35), 36), rajaus=((.5, .5, 1.0), (.5, .47, .84))); O[8] = dict(L=[p("142_14", 1.7, 4.8, (-95.6, 53.2))], urat=[URA_ALAS, URA_REUNA[:4]])
    O[9] = dict(L=[s(W.KORI), p("40_11", 6.0, 7.5, W.KORI, kun=c("askeleet_tihenevat"), oma=(6.0, 7.5))], urat=[URA_REUNA], katso=[(c("marjakori_pensaassa"), (*W.KORI, 10.0), .9)], vapaa=(-95.6, 52.2), lako=[(-95.9, 51.4, 1.3), (-96.7, 50.4, 1.2), (-97.4, 49.6, 1.0)])
    O[10] = dict(L=[p("139_12", .9, 3.9, 60, oma=(.9, 1.2))], urat=SOTKU[:3] + SOTKU[6:8]); O[11] = dict(L=[p("139_12", 3.9, 6.3, 300, oma=(3.9, 4.2))], urat=SOTKU)
    kv = dict(urat=SOTKU, tupen_kulma=.55, lako=KL); O[12] = dict(L=[p("143_18", .4, 1.7, 346, oma=(.4, 1.7)), s(tal="22_03", a=1.2, b=5.0)], juuri=c("istuu_kivelle", 2.2), **kv); O[13] = dict(L=[s(346, tal="22_03", a=1.2, b=5.0)], juuri=c("varjo_rinnalla"), **kv); O[14] = dict(L=[s(346, tal="22_03", a=1.2, b=5.0)], juuri=c("vesikasvi_tupessa"), tuppi="vita", tupen_nimi=False, tupen_kulma=-1.1, lako=KL + [(-74.7, 41.4, .8)], heilu=lambda t: .5 * math.exp(-1.5 * (t - c("vesikasvi_tupessa"))) * math.cos(6 * (t - c("vesikasvi_tupessa"))), urat=SOTKU, tuppikuva=(.62, -18, .16, 50), valotus=1.2)
    O[15] = dict(L=[p("22_03", 5.0, 6.2, 346, oma=(5.0, 6.2))], juuri=c("jarvi_valkkyy_alhaalla"), tuppi="vita", **kv); O[16] = dict(L=[p("143_18", 2.5, 3.4, 346, oma=(2.5, 3.4)), s()], tuppi="vita", **kv, tuuli=.25)
    # --- 7: järvelle ---
    O[17] = dict(L=[p("104_53", .7, 2.4, (-78.7, 51.5))], tuppi="vita", urat=SOTKU); O[18] = dict(kamera=((-83.2, 63.5, 9.35), (-80.0, 53.5, 10.53), 30), poika=(-78.4, 48.6), L=[p("104_08", .8, 2.7, (-81.6, 63.5)), j("143_01", 0, .9, [(-81.6, 62), (-83.0, 70)])], urat=SOTKU, ilme="hymy"); O[19] = dict(L=[j("143_01", 0, .9, [(-82.2, 91), (-84, 98)])], urat=[URA_JARVELLE[:3]], hengitys=2)
    O[20] = dict(L=[j("143_01", 0, .9, [(-84.5, 104), (-81, 113)])], raja=.8, hengitys=2, vapaa=(-83, 104)); O[21] = dict(L=[j("143_01", 0, .9, [(-83.5, 109.2), (-78, 105.5), (-73.6, 101.4)])], hengitys=2, vapaa=(-80, 107)); O[22] = dict(L=[j("143_01", 0, .9, [(-73, 99.2), (-68, 93.3), (-63, 87)])], hengitys=2)
    O[23] = dict(L=[j("16_35", 0, 1.3, [(-68, 93.6), (-64.6, 89.4)])], hengitys=2, katso=[(c("tanssi_uudestaan_vedenraja"), (-62, 97, ZW), .8)]); O[24] = dict(vare=1.7, kes=(-64, 97)); O[25] = dict(kamera=((-46.5, 90.5, .5), (-62, 86.4, 4.6), 26), L=[j("143_01", 0, .9, [(-60.4, 84.2), (-55, 90)], asti=c("torvet_ukkospilvi", .85)), p("16_45", 0, 1.05, (-55, 90.5)), j("143_01", 0, .9, [(-53, 92)])], hengitys=2)
    O[26] = dict(L=[j("16_35", 0, 1.3, k7)], hengitys=2); O[27] = dict(L=[j("16_35", 0, 1.3, [(-43, 96), (-36, 92)])], hengitys=2, katso=[(c("4.50a") if False else c("kolme_harppausta", -2.3), (-40, 98, ZW), .8)])
    har = [c("kolme_harppausta", n=n) for n in (1, 2, 3)]; hx = [(-40.7, 94.7), (-39.3, 93.9), (-37.9, 93.1)]; O[28] = dict(L=[j("16_35", 0, 1.3, k7[3:])], hengitys=2, roiskeet=[r(t, x, y, 2.1, n=130) for t, (x, y) in zip(har, hx)], renkaat=[(x, y, t, .03) for t, (x, y) in zip(har, hx)]); O[29] = dict(L=[j("16_35", 0, 1.3, k7[4:])], hengitys=2, laikut=lambda t: valahdys(t, (c("pohjassa_valahtaa", .1), c("pohjassa_valahtaa", 1.7))), rajaus=((.5, .62, .60), (.5, .5, 1.0)))
    O[31] = dict(L=[p("49_04", 1.1, 2.05, (-19.6, 83.0))], hengitys=0, tasamaa=ZW - .12); is_ = c("vesi_raiskyy"); O[32] = dict(L=[s((-19.2, 82.4))], poika=(-20.0, 83.1), nosto=[(is_, -1.2), (is_ + 1.0, -1.1), (is_ + 1.9, 0)], roiskeet=[r(is_, -20, 83.1, 3.4, n=190, kesto=2.4), r(is_ + .25, -19.8, 83.0, 2.2, n=120, kesto=2.0)], renkaat=[(-20, 83.1, is_ + .1, .05), (-20, 83.1, is_ + .7, .04), (-20, 83.1, is_ + 1.4, .03)], vaahdot=[(-20, 83.1, is_, 1.5, 3.4)])
    kp = [(c("vesi_raiskyy"), (*W.PUUKKO, -2.8), .75)]; h0, h1 = c("pohja_haviaa_jaloista"), c("vesi_leuassa"); LE = dict(vesiraja=1.135); O[33] = dict(L=[s(W.PUUKKO)], katso=kp, **LE, nosto=[(h0, 0), (h0 + .3, -.17), (h1 - .1, -.17), (h1 + .4, .0)], ilme=lambda t: "auki" if t < h1 else "kiinni", renkaat=[(-19.7, 83, h0 + .2, .02), (-19.7, 83, h1 + .1, .02)])
    O[34] = dict(L=[s(W.PUUKKO)], katso=kp, **LE); O[35] = dict(L=[s(W.PUUKKO)], poika=(-19.30, 82.80), kamera=((-20.75, 81.35, -1.72), (-19.35, 82.60, -2.30), 34), rajaus=((.5, .5, .96), (.5, .5, .90)), vesiraja=1.02, nosto=[(c("pohja_nakyy_selvasti"), .30), (c("ei_ylla_puukkoon", -.2), .30), (c("ei_ylla_puukkoon", 1.0), -.27), (c("pilven_varjo", -1.3), -.27), (c("pilven_varjo"), .22)], kes=W.PUUKKO, katso=(), hengitys=0); O[36] = dict(L=[s(W.PUUKKO)], katso=kp, **LE)
    O[37] = dict(L=[s((-18.6, 82.3))], hengitys=2.6, vesiraja=1.10); O[38] = dict(**LE, L=[p("40_11", 3.0, 4.0, W.PUUKKO, oma=(3.0, 4.0))], vare=.6); O[39] = dict(**LE, L=[s(JARVI)], laikut=lambda t: valolaikka(t))
    # --- 8: ukkonen ---
    a, b1, b2 = c("ukkonen_ensimmainen_sukellus"), c("potku_pohjaan_1"), c("potku_pohjaan_2"); K8 = (-20.4, 82.6); O[41] = dict(vesiraja=1.02, L=[p("16_09", 1.6, 2.2, W.PUUKKO, oma=(1.6, 2.2))], nosto=[(a, 0), (a + .35, -.05), (a + 1.0, -1.1)], roiskeet=[r(a + .45, *K8, .8), r(b1, *K8, 1.7, n=130), r(b2, *K8, 1.9, n=140)], renkaat=[(*K8, a + .5, .035), (*K8, b1, .04), (*K8, b1 + .5, .03), (*K8, b2, .04), (*K8, b2 + .5, .03)], vaahdot=[(*K8, b1, .8, 1.4), (*K8, b2, .9, 1.6)])
    q = c("paa_pintaan_ei_mitaan"); O[42] = dict(vesiraja=1.08, L=[p("111_06", 9.5, 10.4, W.PUUKKO, oma=(9.5, 10.4))], nosto=[(q, -.75), (q + .7, -.02), (q + 1.0, .04), (q + 1.6, 0)], renkaat=[(*K8, q + .15, .03), (*K8, q + .8, .025)], roiskeet=[r(q + .1, *K8, .5)], ilme="auki"); O[43] = dict(vesiraja=1.0, rajaus=((.5, .44, .66), (.5, .52, .60)), L=[s(W.PUUKKO)], poika=K8)
    q1 = c("huuto_yksi_sukellus"); O[44] = dict(vesiraja=1.02, L=[p("16_09", 1.6, 2.2, W.PUUKKO, oma=(1.6, 2.2))], nosto=[(q1, -.02), (q1 + .5, -1.2)], roiskeet=[r(q1, *K8, 2.4, n=170, kesto=1.8), r(c("5.48a"), *K8, 1.6), r(c("5.48a", .45), -20.1, 82.8, 1.5), r(c("5.48a", .9), *K8, 1.3)], renkaat=[(*K8, q1, .05), (*K8, q1 + .6, .04), (*K8, q1 + 1.2, .04)], vaahdot=[(*K8, q1, 1.2, 2.6)], muta=lambda t: .75 * float(W.ss(c("5.48a"), c("huuto_kaksi_muta"), t)))
    O[30] = dict(laikut=lambda t: helavalahdys(t, (c("nakee_puukon"), c("4.58b"), c("4.58a")))); O[123] = dict(valotus=1.5, laikut=lambda t: helavalahdys(t, (c("puukko_valahtaa"), c("puukko_valahtaa", .45)))); O[126] = dict(valotus=1.25, laikut=lambda t: helavalahdys(t, (c("valo_palaa_vaarasta_suunnasta"),))); O[45] = dict(muta=lambda t: float(W.ss(c("huuto_kaksi_muta", .1), c("paa_pintaan_haukkoo", -.35), t)))
    mu = lambda t: .85; q2 = c("paa_pintaan_haukkoo"); O[46] = dict(vesiraja=1.08, L=[p("111_06", 9.5, 10.4, W.PUUKKO, oma=(9.5, 10.4))], nosto=[(q2, -.75), (q2 + .6, 0), (q2 + .9, .05), (q2 + 1.5, 0)], renkaat=[(*K8, q2 + .1, .035), (*K8, q2 + .8, .025)], roiskeet=[r(q2 + .05, *K8, .7)], ilme=lambda t: "auki" if t < c("5.55a") else "kiinni", hengitys=3.0, muta=mu); O[47] = dict(vesiraja=.95, rajaus=((.5, .5, .72), (.5, .54, .66)), L=[s(W.PUUKKO)], poika=K8, muta=mu)
    O[48] = dict(vesiraja=1.05, L=[s((-18.6, 84))], poika=K8, muta=mu, katso=[(c("salama_kasvoihin", .3), (-19, 83.8, ZW), .7, .8)], ilme="suru"); O[49] = dict(vesiraja=0.98, L=[p("40_11", 3.0, 4.0, W.PUUKKO, oma=(3.0, 4.0))], muta=mu, vaahto=False); O[50] = dict(L=[p("142_01", 2.0, 4.6, (-20.6, 83.8))], muta=mu)
    A = [c(f"aalto_lyo_{n}") for n in (1, 2, 3)]; tak = tuple(-W.AALTO_SU); O[51] = dict(kamera=((-22.6, 78.0, .55), (-19, 81.8, -.55), 42), L=[p("142_01", 4.6, 7.2, (-21.5, 84.6))], muta=mu, roiskeet=[r(A[0], -19.2, 82.0, 2.2, tuple(W.AALTO_SU * 1.6), n=150)], vaahdot=[(-19, 81.6, A[0], 1.6, 1.7)]); O[52] = dict(L=[p("40_11", 6.0, 7.8, (-22, 85.2), kun=A[1] - .1, oma=(6.0, 7.5))], muta=mu, roiskeet=[r(A[1], -19.4, 82.0, 2.4, tuple(W.AALTO_SU * 1.8), n=160)], vaahdot=[(-19.2, 81.7, A[1], 1.7, 1.8)], ilme="auki")
    O[53] = dict(L=[p("40_11", 6.0, 7.8, (-22, 85.2), kun=A[2] - .1, oma=(6.0, 7.5)), s()], muta=mu, roiskeet=[r(A[2], -19.1, 81.8, 2.0, tuple(W.AALTO_SU * 1.6), n=140)], vaahdot=[(-18.9, 81.5, A[2], 1.7, 2.0)]); q3 = c("aalto_heittaa_matalaan"); O[54] = dict(L=[s((-21, 84.6)), p("143_18", 2.5, 2.6, (-18, 76), kun=q3 + 2.0, paikka=(-19.4, 78.4))], nosto=[(q3, 0), (q3 + .3, -1.6), (q3 + 3.0, -1.0), (c("6.21a", .3), -.22)], muta=mu, roiskeet=[r(q3 + .1, -18.4, 81, 3.6, tuple(W.AALTO_SU * 2.6), n=200, kesto=2.2)], vaahdot=[(-18.2, 80.9, q3 + .1, 2.6, 3.6), (-19.2, 78.8, q3 + .8, 3.0, 3.6)])
    q4 = c("vasket_huokaus_nousee"); Y = (-19.4, 78.4); O[55] = dict(L=[p("143_18", 2.5, 3.4, JARVI, oma=(2.5, 3.4)), s(), p("143_24", .8, 1.35, JARVI, kun=c("potkaisee_jarvea_1", -.55), oma=(.8, 1.3))], muta=mu, laikut=lambda t: valuu(t, Y, q4)); f1, f2, f3 = (c(f"potkaisee_jarvea_{n}") for n in (1, 2, 3)); d = np.array(JARVI) - Y; d /= np.hypot(*d); jal = tuple(np.array(Y) + d * .55); sj = tuple(d * 2.6)
    O[56] = dict(L=[p("143_24", 1.32, 1.8, JARVI, oma=(.8, 1.3)), s(), p("74_04", .6, 1.33, JARVI, kun=f2 - .73, oma=(.6, 1.2))], roiskeet=[r(f1, *jal, 2.6, sj, n=190, kesto=1.8)], vaahdot=[(*jal, f1, .8, 1.6)], muta=mu); O[57] = dict(L=[p("74_04", 1.33, 1.5, JARVI, oma=(.6, 1.2)), s(), p("143_24", .8, 1.32, JARVI, kun=f3 - .52, oma=(.8, 1.3))], roiskeet=[r(f2, *jal, 3.4, tuple(d * 3.4), n=230, kesto=2.2)], vaahdot=[(*jal, f2, 1.0, 1.8)], muta=mu)
    O[58] = dict(kamera=((-22.4, 81.6, -.15), (-19.4, 78.4, -.36), 80), L=[p("143_24", 1.32, 1.8, JARVI, oma=(.8, 1.3)), s()], roiskeet=[r(f3, *jal, 2.8, sj, n=200, kesto=1.8)], hengitys=2.8, muta=mu, ilme="suru", katso=[(c("6.33a"), (-30, 80, 0), .7, 1.2)]); O[59] = dict(rajaus=((.34, .50, .52), (.47, .5, .88)), L=[p("69_16", 0, 3.9, JARVI, oma=(.02, .2))], muta=mu); q5, q6 = c("kovin_isku_aalto_yli"), c("aalto_yli_toinen"); O[60] = dict(L=[s(RANTA)], muta=mu, ilme="suru")
    O[61] = dict(L=[s(RANTA)], muta=mu, nosto=[(q5, 0), (q5 + .25, -.3), (q5 + .7, -2.0)], roiskeet=[r(q5, -19.4, 78.8, 3.8, tuple(W.AALTO_SU * 2.8), n=230, kesto=2.4), r(q6, -20, 79.6, 3.8, tuple(W.AALTO_SU * 2.8), n=230, kesto=2.4)], vaahdot=[(-19.4, 78.4, q5, 3.2, 3.0), (-19, 77.6, q6, 3.6, 3.2)]); q7 = c("vaahto_tayttaa_kuvan"); O[62] = dict(L=[s(JARVI)], muta=mu, jalki=lambda K, I, Z, t: vaahtoverho(K, I, t, q7), vaahdot=[(-20.3, 77.2, q7, 3.4, 4.6)], roiskeet=[r(q7, -20, 77.4, 3.4, tuple(W.AALTO_SU * 2.2), n=200, kesto=2.0)])
    O[63] = dict(rajaus=((.5, .52, .66), (.5, .52, .66)), lako=[(-15.5, 66.6, 2.2), (-14.8, 65.2, 1.6), (-16.5, 68.5, 2)], L=[p("79_72", .7, 4.3, JARVI, oma=(.7, 1.2))]); ist2 = dict(maassa=True); O[65] = dict(L=[s(12, tal="82_05", a=10.2, b=13.4, **ist2)], juuri=c("tyyni_jarvi")); O[66] = dict(kamera=((-19.1, 77.7, -.42), (-20.4, 75.6, -.62), 62), L=[p("82_05", 11.8, 12.6, 12, oma=(7, 11.8), **ist2)], juuri=c("sapsahtaa_ja_kaantyy"), katso=[(c("sapsahtaa_ja_kaantyy", .1), (-12, 77, .5), .95, .45)], ilme="auki")
    iv = c("ikkunaan_syttyy_valo"); O[67] = dict(L=[p("113_08", 11.5, 11.55, 149, oma=(13.5, 15.2), **ist2), p("113_08", 11.5, 15.2, 149, kun=iv + .3, oma=(13.5, 15.2), **ist2)], juuri=c("7.10a") if False else c("sapsahtaa_ja_kaantyy", 1.2)); O[68] = dict(L=[s(149)], laikut=lambda t: tippuu(t, (-20.55, 75.5)), tuppikuva=(.78, 12, .10, 48), valotus=1.5)
    # --- 9: hän pyytää apua ---
    ju = lambda *R_: j("35_17", 0, 1.35, list(R_)); O[69] = dict(heina=.55, kamera=((-14.6, 66.2, 1.3), (-20, 74.5, .1), 55), L=[p("91_13", 3.6, 9.3, (-15.4, 66.6))], ilme=huuto("huuto_1_ei_mitaan")); O[70] = dict(L=[p("104_08", .8, 2.7, (-15.2, 64)), ju((-15.2, 64), (-14, 60))], hengitys=2); O[71] = dict(L=[p("104_56", .3, 2.7, (-10, 56)), s()], loppu=(-15.3, 64), ilme=huuto("huuto_2_mokille"), hengitys=2); O[72] = dict(L=[s((-13.6, 53))], ilme=huuto("huuto_3_valot_haneen"), hengitys=1.6)
    O[73] = dict(L=[s((-12, 55)), p("104_08", .8, 2.7, (-13.5, 60), kun=c("valot_ohi", 3.2)), ju((-14.2, 57), (-18, 53))], hengitys=1.6, katso=[(c("valot_ohi", 1.2), (-6, 61, .8), .8)]); O[74] = dict(L=[p("104_56", .3, 2.7, (-10, 60)), s()], loppu=(-20, 52), hengitys=2); O[75] = dict(rajaus=((.42, .50, .80), (.52, .53, .84)), L=[s((6, -2))]); O[76] = dict(L=[s((6, -2))], katso=[(c("8.01a"), (40, 5, 1), .8, 1.0)]); O[77] = dict(L=[p("104_53", .7, 2.4, (-8, 33)), ju((-8, 33))], hengitys=1.5)
    O[79] = dict(L=[ju((-8, 24))], hengitys=2.4); O[81] = dict(rajaus=((.40, .57, .80), (.58, .57, .80)), tuuli=1.7, kamera=((-30, 14, 8), (4, 32, .5), 27), L=[ju((-9, 28.5), (-2, 14))], hengitys=2); O[82] = dict(kamera=((-1.6, 14.4, 1.0), (-9, 28.5, 1.15), 80), L=[ju((-1.9, 15.2))], hengitys=2.6, ilme="auki"); O[83] = dict(kamera=((27, 8, .95), (42, 6, 1.2), 40), kes=(38, 5)); LL = [(.2, -8.0, 1.25), (.9, -9.3, .8), (-.9, -7.2, .7), (-.9, -9.1, .7)]; O[84] = dict(L=[ju((6, -2)) | dict(asti=c("auto_kaantyy_mutkassa", -.1)), p("104_56", .3, 2.7, (6.4, -2.6))], loppu=(5.5, -1.0), hengitys=2.6); O[85] = dict(lako=LL, L=[p("104_56", .3, 1.3, (7.4, -5))], loppu=(6, -2), katso=[(c("valo_osuu_lautaan", .05), (*W.LAUTA, .2), .9, .35)], hengitys=2.6)
    O[86] = dict(ei_autoa=True, lako=LL, valot=lambda t: [tikkuvalo(t, 0)]); O[87] = dict(ei_autoa=True, lako=LL, valot=lambda t: [tikkuvalo(t, 1)]); O[88] = dict(L=[p("40_10", 1.6, 2.6, W.LAUTA, oma=(1.6, 2.6))], hengitys=2); O[89] = dict(L=[s(W.LAUTA)], urat=OMAT + [TOINEN], tuuli=.15, korosta=True, lako=[(.2, -8, .9)]); O[90] = dict(kamera=((3.5, 4, 1.35), (8.5, -4.66, 1.0), 52), L=[p("69_16", 0, 1.2, W.LAUTA, oma=(.02, .2))], katso=[(c("viimeinen_tomays", .1), (*W.LAATIKKO, 1.1), .95, .5)])
    # --- 10: koti ja hiillos ---
    KO = W.KOTI; O[92] = dict(L=[p("91_13", 3.6, 10, (14.0, -11.0))], katso=[(c("kodin_ikkuna_klarinetti_alkaa"), (*KO, 2), .8)]); O[93] = dict(L=[p("104_08", .8, 1.9, (17.4, -18.6)), p("104_56", .9, 2.2, (17.4, -18.6))], ilme="hymy", vapaa=(16, -15)); O[95] = dict(L=[p("40_11", 6.0, 7.4, KO, oma=(6.0, 7.4))], poika=(15.7, -11.8)); O[96] = dict(L=[p("69_16", 0, 1.0, (15.2, -14), oma=(.02, .2))], ilme="suru", poika=(13.8, -11.1))
    O[97] = dict(L=[p("91_18", 2.5, 6.5, (-13, 45))], poika=(-12.6, 40)); O[98] = dict(L=[p("91_18", 2.5, 7.4, (-13.2, 51))], katso=[(c("kulkee_pihan_lapi"), (-6.5, 47, 1.4), .85)]); O[99] = dict(L=[s(W.NUOTIO), p("91_13", 3.6, 6.1, W.NUOTIO, kun=c("lahtee_hehkua_kohti"))]); O[100] = dict(L=[p("91_13", 3.6, 6.2, W.NUOTIO)]); O[101] = dict(L=[p("91_13", 3.6, 6.6, (-7.3, 81.2)), s(W.NUOTIO)], poika=(-7.0, 79.4))
    tk = (-14, 84.5); i0 = c("istuu_tukille"); tkk = dict(poika=(-6.32, 80.98)); O[103] = dict(kamera=((-9.8, 78.8, 1.25), (-.6, 95, -.2), 48), kes=(0, 95)); O[102] = dict(kamera=((-9.7, 84.5, .95), (-6.6, 81.5, .28), 33), L=[p("143_18", .6, 1.7, tk, oma=(.6, 1.7)), s(tal="22_03", a=1.2, b=5.0)], juuri=i0 + 2.0, laikut=lambda t: hoyry(t), **tkk); O[105] = dict(kamera=((-9.2, 77.5, 1.0), (-7.75, 82.1, .25), 28), L=[s(tk, tal="22_03", a=1.2, b=5.0), p("22_03", 5.0, 6.2, kun=c("liekki_leimahtaa"), oma=(1.2, 5.0))], juuri=c("liekki_nousee"), laikut=lambda t: hoyry(t), **tkk)
    O[107] = dict(L=[p("22_03", 6.15, 6.2, tk, oma=(1.2, 5.0))], juuri=c("tuijottaa_vetta"), **tkk); O[108] = dict(L=[s(tk, tal="22_03", a=1.2, b=5.0), p("143_18", 2.5, 3.4, tk, kun=c("nousee_tukilta"), oma=(2.5, 3.4))], juuri=c("katsoo_sarkalle"), katso=[(c("katsoo_sarkalle"), (*W.PUUKKO, ZW), .7)], **tkk); O[109] = dict(L=[s((-9, 84))], vapaa=(-6.9, 82.6)); O[110] = dict(L=[s((-14, 84))])
    # --- 11: tuli ---
    N = (-7.45, 82.35); p1, p2, v1, v2, v3, vk = (c(x) for x in ("potku_1_pieni", "potku_2_isompi_kasa", "viha_potku_1", "viha_potku_2", "viha_potku_3", "valli_kaatuu")); ruo = lambda *T_: (lambda t: [lentava_ruoko(t, x) for x in T_])
    O[111] = dict(L=[s(N), p("143_24", 3.6, 4.05, N, kun=p1 - .45, oma=(3.6, 4.0))]); O[112] = dict(L=[p("143_24", 4.05, 4.5, N, oma=(3.6, 4.0)), s((-14, 83.4))], lisat=ruo(p1), katso=[(p1 + .9, (*W.PUUKKO, ZW), .75, .8)]); O[114] = dict(kamera=((-3.0, 80.3, .95), (-6.2, 82.8, -.05), 30), lako=[(-4.4, 79.9, 1.6), (-5.2, 81, 1.4)], L=[p("143_24", 3.6, 4.5, (-6.7, 83.6), oma=(3.6, 4.0)), p("143_24", 3.6, 4.5, oma=(3.6, 4.0)), s(), p("143_24", .8, 1.32, N, kun=p2 - .52, oma=(.8, 1.3))], lisat=lambda t: [ruokokasa(t)])
    O[116] = dict(L=[s((-16, 84)), p("74_04", .6, 1.33, N, kun=v1 - .73, oma=(.6, 1.2))]); O[117] = dict(kamera=((-9.6, 80.9, .0), (-5.75, 83.35, .42), 32), L=[p("74_04", 1.33, 1.5, N, oma=(.6, 1.2)), s(), p("74_04", .6, 1.33, N, kun=v2 - .73, peili=True, oma=(.6, 1.2))], lisat=ruo(v1), hengitys=2.6, ilme="suru"); O[118] = dict(kamera=((-7.6, 86.9, .0), (-6.25, 83.1, .1), 40), poika=(-5.2, 83.7), L=[p("74_04", 1.33, 1.5, N, peili=True, oma=(.6, 1.2)), s(), p("74_04", .6, 1.33, N, kun=v3 - .73, oma=(.6, 1.2))], lisat=ruo(v2), hengitys=2.6, ilme="suru")
    O[119] = dict(L=[p("74_04", 1.33, 1.5, N, oma=(.6, 1.2)), s(), p("74_04", .6, 1.33, N, kun=vk - .73, peili=True, oma=(.6, 1.2))], lisat=ruo(v3, v3 + .25), ); O[120] = dict(paikallaan=True, poika=(-5.0, 83.8), L=[p("74_04", 1.33, 1.5, N, peili=True, oma=(.6, 1.2)), p("74_04", .6, 1.5, N, oma=(.6, 1.2)), p("74_04", .6, 1.5, N, peili=True, oma=(.6, 1.2)), s()], lisat=ruo(vk, vk + .9, vk + 1.9), hengitys=2.6)
    O[121] = dict(L=[s(N), p("40_11", 9.4, 10.4, kun=c("tuli_isompi_kuin_han", .9), oma=(9.4, 9.6))]); O[122] = dict(L=[p("40_10", 1.6, 3.0, W.PUUKKO, oma=(1.6, 3.0))], renkaat=[(-17.3, 80.8, c("syvan_reunalla", -.6), .014)]); O[124] = dict(L=[p("40_10", 2.95, 3.0, W.PUUKKO, oma=(1.6, 3.0))]); O[125] = dict(lako=[(-.8, 81.1, 1.8), (-2.4, 81.9, 1.6), (-4, 82.4, 1.5)], kamera=((-.4, 80.4, 1.15), (-6, 83.8, -.45), 28), L=[p("40_10", 2.95, 3.0, W.PUUKKO, oma=(1.6, 3.0))], rajaus=((.42, .5, .84), (.58, .5, .84)))
    O[127] = dict(L=[p("40_10", 2.95, 3.0, W.PUUKKO, oma=(1.6, 3.0)), p("142_16", 1.5, 2.8, (-19, 86), kun=c("valo_palaa_vaarasta_suunnasta", 2.4), oma=(1.5, 1.7))], katso=[(c("valo_palaa_vaarasta_suunnasta", 2.45), (-1, 97, .4), .95, .4)], ilme=lambda t: "auki" if t > c("valo_palaa_vaarasta_suunnasta", 2.5) else "kiinni"); O[128] = dict(L=[j("143_02", 0, .9, [SU])], hengitys=2); O[129] = dict(kes=(1, 100)); O[131] = dict(kes=(-1.2, 98.6), kamera=((-4.2, 95.6, .15), (-.9, 98.9, -.7), 70)); O[130] = dict(rajaus=((.52, .55, .72), (.40, .55, .72)), kamera=((-19, 96.5, .5), (-4.6, 92.6, -.3), 34), L=[j("143_02", 0, .9, [(-7, 93), SU])], hengitys=2)
    O[132] = dict(L=[p("143_25", 3.2, 4.6, (-1.6, 98.4), oma=(3.2, 4.6)), s()], hengitys=2); O[133] = dict(L=[s((-1.9, 97.8))], ilme="suru"); O[134] = dict(L=[s(W.TUPSU)])
    # --- 12: kaksi iskua ---
    u1 = c("isku_1_tupsu_leimahtaa"); kaa = (-4.9, 95.1); O[135] = dict(L=[s(W.TUPSU), p("90_18", .6, 1.3, W.TUPSU, kun=u1 + .3, oma=(.02, .3), maassa=(u1 + .7, u1 + 1.0))], roiskeet=[r(u1 + .85, *kaa, 2.2, (-1.2, -1.0), n=150)], vaahdot=[(*kaa, u1 + .85, .9, 1.6)], jalki=lambda K, I, Z, t: valahdysverho(I, t, u1), nosto=[(u1, 0), (u1 + .8, 0), (u1 + 1.2, -.25)], vaahto=False)
    O[137] = dict(tupen_kulma=-1.1, L=[p("140_09", 0, 2.1, W.TUPSU, oma=(1.8, 2.1), maassa=True)], juuri=c("7.10a") if False else c("viisi_kortta_kaatuu", 1.5), nosto=[(0, .40)], ilme="suru"); O[139] = dict(L=[p("56_02", 15.7, 16.6, (-14, 46), oma=(15.7, 16.0))]); O[141] = dict(L=[p("56_02", 16.6, 18.2, (-14, 46), oma=(15.7, 16.0))], ilme="suru"); O[142] = dict(L=[p("142_01", 2.0, 6.5, (-7.0, 104))])
    # --- 13: etsijä ---
    IS, m5 = 190, dict(maassa=True, oma=(7.0, 11.4)); t13 = c("keinuttaa_itseaan"); L13 = [(3.1, -10.8, 1.35), (2.9, -12.4, 1.3), (4.3, -11.8, 1.3), (2.6, -13.2, 1.3), (5.6, -12.8, 1.2)]; L_L = LL + [(-.9, -9.3, 1.0)]; O[143] = dict(lako=LL + [(-1.5, -5.8, 1.2), (-.6, -7, 1.0)], lisat=lambda t: [(W.R.pallo(3.13, -10.35, .46, .13, (150, 158, 166), .20, 8))]); O[145] = dict(kamera=((3.9, -11.8, .95), (11.0, -1.2, .8), 27)); O[146] = dict(lako=L_L); O[147] = dict(lako=LL); O[148] = dict(valotus=.42); O[144] = dict(lako=L13, L=[s(IS, tal="82_05", a=10.2, b=13.4, maassa=True)], juuri=t13); O[149] = dict(lako=L13, L=[p("82_05", 13.6, 14.8, IS, **m5)], juuri=c("kallistuu_valoon")); O[150] = dict(tuppikuva=(.56, -24, .10, 40), tupen_kulma=-1.15, lako=L13, L=[p("82_05", 14.78, 14.8, IS, **m5)], juuri=c("kallistuu_valoon", 4), valotus=1.7)
    O[151] = dict(lako=L13, L=[p("82_05", 14.8, 10.2, IS, **m5), p("82_05", 10.2, 13.8, kun=c("keinuu_viimeisen_kerran"), **m5)], juuri=c("painuu_takaisin")); O[153] = dict(lako=L13, L=[p("113_08", 11.5, 14.9, 320, oma=(13.5, 14.9), maassa=True), p("83_33", .9, 2.7, (1.9, -10.4), kun=c("yksi_askel", 3.4))], juuri=c("yksi_askel")); O[154] = dict(L=[s((18, -4))])
    # --- 14: aamu ---
    po = (-2.95, 96.6); kn = c("kasi_nousee", .6); O[155] = dict(L=[s((.5, 100))], rajaus=((.46, .5, .92), (.62, .56, .70))); O[156] = dict(L=[s((.5, 100))], katso=[(c("kaksi_joutsenta_kaukana"), (-1, 98.5, -.6), .7), (c("kaksi_joutsenta_kaukana", 1.8), (.5, 100, -.4), .7, 1.0), (c("kaksi_joutsenta_kaukana", 3.6), (-3, 101, -.4), .7, 1.0)], ilme="suru"); O[158] = dict(L=[s(po)]); O[159] = dict(rajaus=((.46, .58, .74), (.46, .58, .72)), L=[s(po), p("23_04", .04, .58, po, kun=kn, oma=(.1, .5))])
    kt = c("kaksi_askelta_taakse"); O[160] = dict(L=[p("23_04", .57, .58, po, oma=(.1, .5)), p("23_04", .58, .04, po, kun=kt, oma=(.1, .5)), p("40_11", 6.0, 7.8, po, kun=kt + .54, oma=(6.0, 7.5))], ilme="suru", katso=[(c("kasi_pysahtyy"), (*po, ZW + .2), .7)]); O[161] = dict(L=[s((-9, 96.6))], katso=[(c("loppusointu_1"), (-6, 96.4, ZW), .8), (c("loppusointu_1", 1.6), (-13, 96, ZW), .85, 1.6)])
    O[162] = dict(L=[p("113_16", .5, 1.6, W.PUUKKO, oma=(.5, .8))], katso=[(c("loppusointu_1", 4.4), (*W.PUUKKO, -2.6), .7, 1.0)]); q8 = c("loppusointu_3_sukellus"); O[164] = dict(L=[s(W.PUUKKO)], nosto=[(q8, 0), (q8 + .5, -.06), (q8 + 1.9, -1.0), (q8 + 3.4, -1.15)], renkaat=[(-17.35, 80.9, q8 + .5, .014), (-17.35, 80.9, q8 + 1.15, .016), (-17.35, 80.9, q8 + 1.8, .014)]); q9 = c("nousee_puukko_vyolla"); O[165] = dict(L=[s((-13.6, 78.8))], tuppi="puukko", nosto=[(q9, -.95), (q9 + .5, -.80), (q9 + 1.6, -.22), (q9 + 2.4, 0)], renkaat=[(-15.8, 82.2, q9 + .2, .014), (-15.8, 82.2, q9 + 1.0, .012)], laikut=lambda t: valuu(t, (-15.8, 82.2), q9 + .8, .35))
    O[166] = dict(L=[s((-13.6, 78.8))], tuppi="puukko"); O[167] = dict(L=[p("91_13", 3.6, 11.6, (17.2, -18.2))], tuppi="puukko"); return O


# ---------- pienet omat laikut ja kappaleet ----------
def valahdys(t, T_):
    """Puukon hela välähtää veden alla."""
    L = []
    for a in T_:
        u = t - a
        if 0 <= u < .7: k = math.sin(math.pi * u / .7); L.append((np.array([[W.PUUKKO[0], W.PUUKKO[1], ZW + .05]] * 2), np.array([.22, .7]), np.array([[2.4, 4.2, 5.0], [.5, .9, 1.1]]) * k, np.ones(2), np.ones(2, bool), np.array([1.0, .5])))
    return L


def helavalahdys(t, T_):
    """Messinkihela välähtää pohjassa: tähti, joka syttyy iskulla ja sammuu."""
    L = []; P_ = np.array([*W.PUUKKO, float(W.kor(*W.PUUKKO)) + .06])
    for a in T_:
        u = t - a
        if 0 <= u < .55: k = min(1, u / .08) * math.exp(-u * 4.5); L.append((np.array([P_, P_, P_]), np.array([.030, .10, .010]), np.array([[2.4, 3.8, 4.4], [.22, .40, .50], [1.4, 2.1, 2.5]]) * k, np.ones(3), np.ones(3, bool), np.array([1.0, 1.0, 14.0])))
    return L


def tikkuvalo(t, k):
    """Auton valo kulkee lautaa pitkin ja näyttää tikut yhden joka lyönnillä: ensin kirkas (8:35), sitten kellertävä (8:38)."""
    if k == 0: T_ = [c("8.35a", n=n) for n in range(1, 6)]; x = float(np.interp(t, [T_[0] - .1, *T_, c("8.36a"), c("8.36a", .8)], [1.35, .86, .72, .60, .48, .36, .30, -1.6])); vari = np.array([1.05, 1.0, .92])
    else: T_ = [c("toiset_viisi_tikkua", n=n) for n in range(1, 6)]; x = float(np.interp(t, [c("valo_laudan_toinen_paa"), c("valo_laudan_toinen_paa", .12), T_[0] - .02, *T_, c("8.39a", .2), c("8.39a", 1.0)], [-1.9, -.72, -.70, -.50, -.38, -.26, -.14, -.02, .05, 1.9])); vari = np.array([.36, .76, 1.05])
    p_ = np.array([9.0, -6.3, .95]); q = np.array([x if k == 0 else x, -8.0, .2]); d = q - p_; return dict(nimi="tikkuvalo", laji=2, p=p_, d=d / np.linalg.norm(d), vari=vari * 46, r0=1.0, ci=math.cos(math.radians(2.2)), co=math.cos(math.radians(3.6)), varjo=True, pysyva=False, kohti=(.2, -8.0, .2))


def valolaikka(t):
    """Viimeinen auringon läikkä kaukana järvellä: kutistuu ja sammuu, 5:23-5:27."""
    a = float(np.interp(t, [c("viimeinen_valolaikka"), c("viimeinen_valolaikka", 1.0), c("5.24a"), c("5.24a", .4), c("5.25a"), c("hiljaisuus_ennen_salamaa")], [1, 1, .62, .6, .35, 0])); g = np.random.default_rng(3).random((60, 3))
    return [(np.stack([-66 + (g[:, 0] - .5) * 34 * a, 142 + (g[:, 1] - .5) * 30 * a, np.full(60, ZW + .1)], 1), (.6 + 1.6 * g[:, 2]) * (.4 + a), np.tile([.18, .62, 1.1], (60, 1)) * min(1, a * 1.6), np.full(60, .55), np.ones(60, bool), np.full(60, .16))] if a > .01 else []


def valuu(t, P, t0, z0=.0):
    """Vesi valuu hänestä."""
    u = t - t0
    if u < 0 or u > 4: return []
    g = np.random.default_rng(5).random((60, 5)); f = (u * (1.2 + g[:, 0]) + g[:, 1]) % 1; n = int(60 * math.exp(-u * .7)); a = 6.3 * g[:, 2]; return [(np.stack([P[0] + .20 * np.cos(a), P[1] + .20 * np.sin(a), ZW + .05 + (.75 - .3 * g[:, 3]) * (1 - f ** 2)], 1)[:n], (.008 + .010 * g[:n, 4]), np.tile(W.tila(t)["amb"] * 2.2, (n, 1)), np.full(n, .8), np.zeros(n, bool), np.full(n, 2.6))] if n else []


def tippuu(t, P): f = (t * .9) % 1; z = float(W.kor(*P)); return [(np.array([[P[0] - .02, P[1], z + .58 * (1 - f * f)]]), np.array([.010]), np.array([[.3, .55, .8]]), np.array([.9]), np.zeros(1, bool), np.array([1.8]))]
def hoyry(t): return [W.savu((-6.35, 81.0, .75), .16, 1.0, t, 26, 11, W.tila(t)["amb"] * 1.6 + np.array([.01, .05, .12]), .07, (.1, .1), .22, 2.2)] if t > c("istuu_tukille", 1.5) else []


def lentava_ruoko(t, t0):
    """Potkaistu ruoko lentää tuleen."""
    u = t - t0; g = np.random.default_rng(int(t0) % 977).random((70, 6)); u = np.clip(u, 0, .62 + .2 * g[:, 0]); a = np.array([-6.35, 82.55, float(W.kor(-6.35, 82.55)) + .12]); d = np.array([W.NUOTIO[0] - a[0], W.NUOTIO[1] - a[1]]) * (.7 + .7 * g[:, 1:2]); x = a[None, :2] + d * (u / .7)[:, None] + (g[:, 2:4] - .5) * .5; z = a[2] + 2.3 * u * (.5 + g[:, 4]) - 4.2 * u * u + .1; z = np.maximum(z, a[2] - .05); k = 6.3 * g[:, 5] + 6 * u; l = .16 + .22 * g[:, 0]; e = np.stack([np.cos(k) * l, np.sin(k) * l, .35 * l * np.sin(2 * k)], 1); P = np.stack([x[:, 0], x[:, 1], z], 1); o = np.stack([-np.sin(k), np.cos(k), 0 * k], 1) * .010; on = t0 <= t < t0 + .80
    return np.stack([P - e - o, P + e, P - e + o + [0, 0, .008]], 1) if on else np.zeros((0, 3, 3)), np.tile(W.rgb(206, 186, 134), (70 if on else 0, 1)), .4


def ruokokasa(t):
    """Kasa, jonka hän työntää jalallaan kokoon 10:34-10:39."""
    u = float(W.ss(c("tyontaa_isompaa_kasaa", .3), c("potku_2_isompi_kasa", -1.4), t)); g = np.random.default_rng(17).random((900, 7)); n = int(120 + 780 * u); s_ = .25 + .35 * u; k = 6.3 * g[:, 0]; q = s_ * np.sqrt(g[:, 1]); x, y = -6.65 + q * np.cos(k), 83.0 + q * np.sin(k); z0 = float(W.kor(-6.65, 83.0)); z = z0 + .52 * u * (1 - g[:, 1]) * g[:, 2] + .05; a = 6.3 * g[:, 3]; l = .22 + .3 * g[:, 4]; e = np.stack([np.cos(a) * l, np.sin(a) * l, (g[:, 5] - .4) * .3], 1); P = np.stack([x, y, z], 1); o = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * .008; return np.stack([P - e - o, P + e, P - e + o + [0, 0, .008]], 1)[:n], (W.rgb(206, 186, 134) * (.6 + .6 * g[:, 6:7]))[:n], .4


def vaahtoverho(K, I, t, t0):
    """Vaahto täyttää koko kuvan 6:46 ja valuu alas pois, kunnes yksi korkea ääni jää."""
    u = t - t0; a = float(W.ss(c("rannassa_lapimarkana", 1.6), c("rannassa_lapimarkana", -.35), t)) * float(W.ss(-.05, .12, u)); h, w = K.k.h, K.k.w
    if a <= .003: return I
    y, x = np.mgrid[0:h, 0:w] / w; n = W.kohina(x * 7 + .8 * u, y * 7 - 1.1 * u, 1.6, 3) * .6 + .4 * W.kohina(x * 26, y * 26 - 3 * u, 1.3, 8); m = W.ss(1.18 - 1.5 * a, 1.5 - 1.5 * a, n * .55 + y * .9)[..., None]; v = (W.tila(t)["amb"] * 2.3) * (.72 + .5 * n[..., None]); return I * (1 - m) + v * m


def valahdysverho(I, t, t0): u = t - t0; a = float(np.exp(-max(0, u - .10) * 4.6)) if u >= 0 else 0; return I * (1 - .8 * a) + np.array([1.2, 2.6, 3.4]) * a


# ---------- koko lista ----------
def rajaus(teksti):
    """Kamera-ajo listan sanoista: rajaus liukuu taulun yli."""
    s_ = teksti.lower(); k = [.5, .5, .97, .5, .5, .97]
    if any(x in s_ for x in ("ei liuku", "paikallaan", "ei liiku", "kamera seisoo", "pysyy paikallaan", "eivät liiku")) and "rajaus liukuu" not in s_: return ((.5, .5, .98), (.5, .5, .98))
    if any(x in s_ for x in ("tiivistyy", "lähen", "lähemm", "peräänsä", "kohti ikkunaa", "ikkunaa kohti", "pistettä kohti")): k[2], k[5] = 1.0, .84
    if any(x in s_ for x in ("väljenee", "ulospäin", "aukeaa")): k[2], k[5] = .82, 1.0
    if "vasemmalle" in s_: k[0], k[3] = .54, .46
    if "oikealle" in s_: k[0], k[3] = .46, .54
    if any(x in s_ for x in ("ylös", "nousee")): k[1], k[4] = .53, .47
    if any(x in s_ for x in (" alas", "laskeutuu", "alaspäin")): k[1], k[4] = .47, .53
    if k[0] != .5 or k[1] != .5: k[2], k[5] = min(k[2], .90), min(k[5], .90)
    return (tuple(k[:3]), tuple(k[3:]))


def _k1_liike(nimi, pk):
    """Kohtauksen 1 liike sen omasta koodista ilman Blenderiä."""
    if "rantavesi" not in sys.modules: sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "elokuva")]; sys.modules["rantavesi"] = types.SimpleNamespace(pohja=lambda x, y: -.10 + .035 * np.sin(x * 1.3 + y) + np.where(y < -1.1, (-1.1 - y) * .15, 0) - np.clip(y - .8, 0, 40) * .055)
    import importlib.util
    if "k1_liikkeet" not in sys.modules: sp = importlib.util.spec_from_file_location("k1_liikkeet", J / "osa2/kohtaus1/liikkeet.py"); m = importlib.util.module_from_spec(sp); sys.modules["k1_liikkeet"] = m; sp.loader.exec_module(m); m.maa = sys.modules["rantavesi"].pohja
    O = W._k1(); q = O.OTOKSET[nimi]; t0, t1 = q["t"]; o = types.SimpleNamespace(t=t0 + np.arange(int(round((t1 - t0) * 24)) + 1) / 24)
    def lintu(k, t): x, y, su = O.rata(nimi, k)(t); return (x, y, .7)
    return sys.modules["k1_liikkeet"].esitys(q, o, types.SimpleNamespace(luut=pk.luut), lintu)


def lista():
    """Kaikki kuvat järjestyksessä: (nimi, t0, t1, kohtaus)."""
    O = W._k1(); L = [(f"a{x}" if False else x, *O.OTOKSET[x]["t"], 1) for x in "abcdefgh"]; y = [i for i, q in enumerate(L) if q[0] == "e"][0]; L[y] = ("e", L[y][1], c("puukko_jarven_pohjaan"), 1); L.insert(y + 1, ("pohja1", c("puukko_jarven_pohjaan"), c("kasvot_odottaa"), 1)); L[y - 1] = ("d", c("0.31a"), L[y - 1][2], 1); L.insert(y - 1, ("d0", c("lahtee_peraan"), c("0.31a"), 1)); L += [(n, OT.OTOKSET[n].get("nakyy", OT.OTOKSET[n]["t"][0]), OT.OTOKSET[n]["t"][1], 2 if n in "NABC" else 3 if n in "PK" else 4) for n in OT.JARJESTYS]; L += [(n, *OT.OTOKSET[n]["t"], 5) for n in OT.JARJESTYS5]; L += [(str(i), o["t0"], o["t1"], o["kohtaus"]) for i, o in enumerate(otoslista())]
    L = [q for q in L if q[2] - q[1] > .01]; L.sort(key=lambda q: q[1]); return [(n, a, L[i + 1][1] if i + 1 < len(L) else b, k) for i, (n, a, b, k) in enumerate(L)]


_LISTA = None


def otos(nimi, pk):
    """Kuvan kaikki tiedot Kuvaukselle."""
    global _LISTA
    _LISTA = _LISTA or lista(); n, t0, t1, koh = next(q for q in _LISTA if q[0] == nimi); q = dict(nimi=nimi, t0=t0, t1=t1)
    if nimi.isdigit():
        o = dict(otoslista()[int(nimi)]); k = o["kamera"]; x = dict(ohjaus().get(int(nimi), {})); q.update(kamera=(tuple(k["paikka"]), tuple(k["kohti"]), k["mm"]), poika=o["poika"], rajaus=rajaus(o["kamera_missa_ja_minne"])); L = x.pop("L", None); m = {a: x.pop(a) for a in ("loppu", "juuri", "katso", "hengitys", "kadet") if a in x}; q.update(x)
        if q["kamera"][0][:2] == (-20.3, 81): q.update(kamera=W.POHJAKUVA, rajaus=((.52, .58, .62), (.52, .58, .62)))
        if L: q["e"] = liike(dict(o, poika=q["poika"], t0=t0, t1=t1, tasamaa=q.get("tasamaa"), paikallaan=q.get("paikallaan")), L, pk, **m)
        elif q["poika"] is None: q.setdefault("kes", q["kamera"][1][:2])
        else: q["kes"] = q["poika"]; q["poika"] = None
        return q
    if nimi == "pohja1": q.update(kamera=W.POHJAKUVA, rajaus=((.52, .58, .62), (.52, .58, .62)), kes=W.PUUKKO); return q
    if nimi in "abcdefgh" or nimi == "d0":
        d0 = nimi == "d0"; nimi = nimi[0]; o = W._k1().OTOKSET[nimi]; f = lambda P: (*(float(v) for v in W.alusta(P[0], P[1])), P[2] + ZW); q.update(kamera=(f(o["kamera"][0]), f(o["kamera"][1]), o["kamera"][2]), muunna=(40, -20, 77, ZW), suhde=o["koko"][1] / o["koko"][0], rajaus=[a[1:] for a in o["ajo"]], rajaus_t=[a[0] for a in o["ajo"]], e=_k1_liike(nimi, pk), poika=tuple(float(v) for v in W.alusta(*o.get("paikka", (0, 0)))), tuuli=.4, ura=False); q["e"].L = q["e"].L.copy()
        q["syvyys"] = lambda t: float(np.interp(t, [c("vesi_liian_syvaa", -.1), c("vesi_liian_syvaa", .3), c("vesi_liian_syvaa", 1.2), c("vesi_liian_syvaa", 1.9), c("rantaan_kahlaus")], [.24, .74, .74, .24, .24])); q["ilme"] = {"f": "suru"}.get(nimi, "kiinni"); vs = c("vesi_liian_syvaa", .25); hp = tuple(float(v) for v in W.alusta(*W._k1().P3))
        if d0: q.update(tuppikuva=(1.05, 58, .16, 36), rajaus=((.5, .5, .98), (.5, .5, .90)), rajaus_t=None, suhde=2 / 3, tupen_nimi=False)
        if nimi == "e": q.update(roiskeet=[r(vs, *hp, 1.5, n=110)], renkaat=[(*hp, vs, .035), (*hp, vs + .5, .03)])
        if nimi == "c": pom = W._k1().pomput("c", W._k1().P1); X = [tuple(float(v) for v in W.alusta(a, b)) for _, a, b in pom]; q.update(roiskeet=[r(t, *x, .9, n=60) for (t, _, _), x in zip(pom, X)], renkaat=[(*x, t, .026) for (t, _, _), x in zip(pom, X)], lisat=lambda t: kivi_lentaa(t, pom, X))
        if nimi == "a": q.update(jalki_lopuksi=lambda I, t: nimiteksti(I, t))
        if nimi in "ab": q["lisat"] = lambda t, n=nimi: paaskyt(t, n)
        return q
    o = OT.OTOKSET[nimi]; q.update(kamera=o["kamera"], suhde=o["koko"][1] / o["koko"][0], rajaus=[a[1:] for a in o["ajo"]], rajaus_t=[a[0] for a in o["ajo"]], ilme={"D15": "hymy", "D16": "hymy", "D1": "hymy", "W": "suru"}.get(nimi, "kiinni")); q["rajaus_kayra"] = nimi
    MU = {"niitty": None, "metsa": (54, -5.0, -19.3, 0), "maki": (14, -64, 14, 16.3), "rinne": (14, -64, 14, 16.3)}; KA = {"niitty": lambda a, b: (a, b), "metsa": W.metsasta, "maki": W.maelta, "rinne": W.maelta}; maa = o["maa"]; g = KA[maa]; dz = MU[maa][3] if MU[maa] else 0; f = lambda P: (*(float(v) for v in g(P[0], P[1])), P[2] + dz)
    q.update(kamera=(f(o["kamera"][0]), f(o["kamera"][1]), o["kamera"][2]), muunna=MU[maa], oma_maa=maa, vanhat_kappaleet=o, linnut_kuvassa=OT.LINNUT.get(nimi), puuskat=maa == "niitty", lako=[(*(float(v) for v in g(a_, b_)), s_) for a_, b_, s_ in o.get("lako", ())])
    if maa == "niitty" and nimi not in ("K", "D15b"): q["lako"] += [(.2, -8.0, .95), (.8, -9.0, .5), (-.6, -7.4, .5)]
    if o.get("poika", True):
        e = q["e"] = LI.esitys(nimi, W.T.otos(nimi), types.SimpleNamespace(luut=pk.luut)); r_ = e.P()["root"]; q["poika"] = tuple(float(v) for v in g(float(np.median(r_[:, 0])), -float(np.median(r_[:, 2]))))
    else: q["kes"] = q["kamera"][1][:2]
    if nimi in ("K", "D15b"):
        q.update(kamera=W.YLHAALTA, suhde=2 / 3, rajaus=((.5, .5, 1), (.5, .5, 1)), rajaus_t=None, rajaus_kayra=None, tuuli=.3, kes=W.LAUTA)
        if nimi == "K": q.update(urat=OMAT[:2], ura=False)
        else: q.update(urat=OMAT, kulku=kulku(TOINEN[:13], t0 - .5, t1 + .4))
    if maa == "metsa": q["heina"] = .42
    if nimi in ("D19", "D20"): q["urat"] = [URA_ALAS]
    if nimi == "V": q["vapaa"] = (1.0, -9.5)
    return q


def nimiteksti(I, t):
    """Elokuvan nimi taivaalla alussa."""
    O = W._k1(); a, b, d, e = O.NIMI_AIKA; k = float(W.ss(a, b, t) * (1 - W.ss(d, e, t))); h, w = I.shape[:2]
    if k <= .01: return I
    from PIL import Image, ImageDraw, ImageFont
    m = Image.new("L", (w, h), 0); d_ = ImageDraw.Draw(m)
    for s_, koko, y, vali in O.NIMI:
        F = ImageFont.truetype("C:/Windows/Fonts/pala.ttf", int(koko * w / 1344 * 1.25)); va = vali * w / 1344; lev = sum(d_.textlength(x, font=F) + va for x in s_) - va; x = (w - lev) / 2
        for ch in s_: d_.text((x, h * .36 + (y - 128) / 896 * h), ch, font=F, fill=255, anchor="lm"); x += d_.textlength(ch, font=F) + va
    m = np.asarray(m, np.float32) / 255; va = cv2.GaussianBlur(m, (0, 0), w / 190)[..., None]; I = I * (1 - np.clip(va * 1.5, 0, 1) * k * .38); return (I * (1 - m[..., None] * k * .95) + np.array([238, 246, 250]) * m[..., None] * k * .95).astype(np.uint8)


def _lintu(P, v, t, s_, koko=.17):
    f = np.append(v[:2], v[2]); f = f / (np.linalg.norm(f) + 1e-6); o = np.array([f[1], -f[0], 0]); o /= np.linalg.norm(o) + 1e-6; k = math.sin(16 * t + s_) * .7 * (math.sin(2.1 * t + s_) > -.3) + .15; y = np.array([0, 0, 1.0]); T_ = []
    for i in (-1, 1): a = P + f * .02; b = P + o * i * koko * math.cos(k) + y * koko * math.sin(k) - f * koko * .55; T_.append([P + f * .05, b, P - f * .05])
    T_.append([P + f * .08, P - f * .06 + o * .018, P - f * .06 - o * .018]); T_ += [[P - f * .05, P - f * .17 + o * i * .035, P - f * .07 + o * i * .008] for i in (-1, 1)]; return np.array(T_)


def paaskyt(t, nimi):
    L = []
    for s_, X in W._k1().LINNUT.get(nimi, ()):
        A = np.array(X, float)
        if A[0, 0] <= t <= A[-1, 0]: g = lambda u: np.array([W.M.pchip(A[:, 0], A[:, i], np.array([np.clip(u, A[0, 0], A[-1, 0])]))[0] for i in (1, 2, 3)]); P, Q = g(t), g(t + .04); m = lambda q: np.array([*(float(v) for v in W.alusta(q[0], q[1])), q[2] + ZW]); a, b = m(P), m(Q); L.append((_lintu(a, b - a, t, s_), np.tile([52.0, 40, 34], (5, 1))))
    return L


def kivi_lentaa(t, pom, X):
    """Kivi hyppii: heittokaari ja viisi hyppyä."""
    T_ = [c("kivi_hyppii", -.335)] + [a for a, _, _ in pom]; P = [np.array([*(float(v) for v in W.alusta(-.2, .4)), ZW + 1.0])] + [np.array([*x, ZW + .02]) for x in X]
    for i in range(len(T_) - 1):
        if T_[i] <= t < T_[i + 1]: u = (t - T_[i]) / (T_[i + 1] - T_[i]); q = P[i] * (1 - u) + P[i + 1] * u + [0, 0, (0 if i == 0 else 1.4 * (T_[i + 1] - T_[i]) * u * (1 - u))]; return [W.R.pallo(*q, .035, (90, 92, 96), .02, 6)]
    return []


def linnut_ruudulla(I, q, t):
    """Metsän pääskyt: paikat kuvan osina ja etäisyys (otokset.py: LINNUT)."""
    h, w = I.shape[:2]; k = q["kamera"][2] / 36 * w
    for s_, X in q["linnut_kuvassa"]:
        A = np.array(X, float)
        if not A[0, 0] <= t <= A[-1, 0]: continue
        g = lambda u: np.array([np.interp(u, A[:, 0], A[:, i]) for i in (1, 2, 3)]); a, b = g(t), g(t + .05); x, y, r_ = a[0] * w, a[1] * h, .17 / a[2] * k; d = (b - a)[:2] * [w, h]; d = d / (np.linalg.norm(d) + 1e-6); o = np.array([-d[1], d[0]]); f = math.sin(17 * t + s_); P = np.array([(x, y) + d * r_ * .5, (x, y) + o * r_ * (1.0 + .3 * f) - d * r_ * .6, (x, y) - d * r_ * .15, (x, y) - o * r_ * (1.0 + .3 * f) - d * r_ * .6]); cv2.fillPoly(I, [np.int32(P * 8)], (40, 36, 34), cv2.LINE_AA, 3)
    return I


# ---------- ajo ----------
class Kuva(W.Kuvaus):
    """Kuvaus, jossa rajaus tulee otoksen omasta ajosta ja joka lisää nimen ja metsän linnut."""
    def ruutu(self, t, rajaa=True):
        I = super().ruutu(t, rajaa); q = self.q
        if q.get("linnut_kuvassa"): I = linnut_ruudulla(I, q, t)
        return q["jalki_lopuksi"](I, t) if "jalki_lopuksi" in q else I


def nimet(x):
    L = lista(); R_ = []
    for a in x.split(","): R_ += [q for q in L if (a.startswith("k") and a[1:].isdigit() and q[3] == int(a[1:])) or q[0] == a]
    return R_


def _tyo(a):
    nimi, F, w, hinta = a; cv2.setNumThreads(2); W.R._vaisto(); t0 = time.time()
    try:
        K = Kuva(otos(nimi, _pk()), _pk(), w)
        for f in F: cv2.imwrite(str(KAN / f"{f:05d}.jpg"), K.ruutu(f / FPS), [1, 93])
        return nimi, len(F), time.time() - t0, ""
    except Exception as e: import traceback; return nimi, 0, time.time() - t0, traceback.format_exc()[-900:]


_P = {}


def _pk():
    if "pk" not in _P: _P["pk"] = W.Poika()
    return _P["pk"]


def _arkkityo(a):
    nimi, T_, w = a; cv2.setNumThreads(2)
    try: K = Kuva(otos(nimi, _pk()), _pk(), w); return nimi, [(t, K.ruutu(t)) for t in T_], ""
    except Exception: import traceback; return nimi, [], traceback.format_exc()[-1200:]


def arkki(ulos, x, n=3, w=480, sar=6, pros=6):
    from multiprocessing import Pool
    N = nimet(x); A = [(q[0], [q[1] + (q[2] - q[1]) * u for u in np.linspace(.04, .96, int(n))], int(w)) for q in N]
    with Pool(min(int(pros), len(A))) as P: T_ = P.map(_arkkityo, A, chunksize=1)
    R_ = []
    for nimi, L, virhe in T_:
        if virhe: print("VIRHE", nimi, virhe)
        for t, im in L: im = im.copy(); s_ = f"{nimi} {int(max(0, t)) // 60}:{max(0, t) % 60:04.1f}"; cv2.putText(im, s_, (6, 18), 0, .5, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, s_, (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); R_.append(im)
    if R_: R_ += [R_[0] * 0 + 255] * (-len(R_) % sar); cv2.imwrite(ulos, np.vstack([np.hstack(R_[i:i + sar]) for i in range(0, len(R_), sar)]), [1, 86])


def ruudut(x, pros=4, w=960, jatka=0):
    from multiprocessing import Pool
    KAN.mkdir(parents=True, exist_ok=True); A = []
    for n, a, b, k in nimet(x): F = list(range(int(math.ceil(a * FPS - 1e-6)), int(math.ceil(b * FPS - 1e-6)))); m = max(1, round(len(F) / 45)); A += [(n, [int(v) for v in q], int(w), 0) for q in np.array_split(F, m) if len(q)]
    if jatka: A = [(n, [f for f in F if not (KAN / f"{f:05d}.jpg").exists()], w_, h) for n, F, w_, h in A]; A = [a for a in A if a[1]]
    A.sort(key=lambda a: -len(a[1])); t = time.time(); yht = 0
    with Pool(int(pros)) as P:
        for n, m, s_, v in P.imap_unordered(_tyo, A, chunksize=1): yht += m; print(f"{n} {m} ruutua {s_:.0f} s, yhteensä {yht} ({time.time() - t:.0f} s)" + (" VIRHE " + v if v else ""), flush=True)


def video(ulos, w=960, crf=20, aani="192k", t0=None, t1=None):
    L = lista(); a, b = int(math.ceil((t0 if t0 is not None else L[0][1]) * FPS)), int(math.floor((t1 if t1 is not None else L[-1][2]) * FPS)); puu = [f for f in range(a, b) if not (KAN / f"{f:05d}.jpg").exists()]; print("ruutuja", b - a, "puuttuu", len(puu), puu[:6]); T0 = a / FPS; lt = KAN / "lista.txt"; ed = None; R_ = []
    for f in range(a, b): n = f"{f:05d}.jpg"; ed = n if (KAN / n).exists() else ed; R_.append(f"file '{ed}'\nduration {1 / FPS:.6f}\n") if ed else None
    lt.write_text("".join(R_)); hil = max(0, -T0); ka = ["-itsoffset", f"{hil:.3f}"] if hil else ["-ss", f"{T0:.3f}"]; q = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lt), *ka, "-i", str(levy.aani()), "-map", "0:v", "-map", "1:a", "-r", "24", "-vf", f"scale={int(w)}:-2:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", aani, "-t", f"{(b - a) / FPS:.3f}", "-movflags", "+faststart", str(ulos)]); print("ffmpeg", q.returncode)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "arkki": arkki(a[1], a[2], *map(int, a[3:5]))
    if a[0] == "ruudut": ruudut(a[1], *map(int, a[2:5]))
    if a[0] == "video": video(a[1], *a[2:5])
    if a[0] == "lista": [print(n, f"{x:.2f}-{y:.2f}", "k", k) for n, x, y, k in lista()]
