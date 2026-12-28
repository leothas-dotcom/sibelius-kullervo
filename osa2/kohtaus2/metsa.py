"""Kohtaus 2, otokset A, B ja C: vanha kuusikko rannan ja niityn välissä (paikat otokset.py). Polku kulkee +x suuntaan, järvi on +y puolella, metsä loppuu x = 8,5.
Valo on juoni: aurinko on 10 asteessa niityn puolella ja pääsee poikaan vain kohdista AUKOT. Rungot arvotaan niin, ettei yksikään ole polulla, kameran ja pojan välissä eikä aukon valokäytävässä.
Muun varjostuksen tekee latvusto(): näkymätön lehvästö metsän reunan sisäpuolella. Jokaisesta sen ruudusta lasketaan, mihin kohtaan poikaa sen läpi kulkeva säde osuisi, joten aukon siirto muuttaa sekä puut että varjon."""
import importlib.util
import math
import pathlib
import sys

import bpy
import numpy as np

import liikkeet as LI1
import nayttamo as N
import paikat as Q
from solmut import S, uusi

J = pathlib.Path(__file__).resolve().parents[2]


def _lataa(nimi):
    if "k2_" + nimi not in sys.modules: s = importlib.util.spec_from_file_location("k2_" + nimi, J / f"osa2/kohtaus2/{nimi}.py"); m = importlib.util.module_from_spec(s); sys.modules["k2_" + nimi] = m; s.loader.exec_module(m)
    return sys.modules["k2_" + nimi]


OT = _lataa("otokset"); KR = LI1.ranta()[0]; RA = KR.RA
AUKOT = [(-2.42, -.90, 1.0), (.95, 1.56, 1.0), (3.12, 3.38, .40)]                          # valokaistat polulla (x0, x1, voima). Mitattu pojan liikkeestä (liikkeet.py): vartalon keskikohta on 57,3 kohdassa -2,39 ja 58,5 kohdassa -1,07 · seisoo 62,8-64,3 kohdassa 1,12-1,32 · 68,8 kohdassa 3,24, 69,9 kohdassa 3,59 ja jää 3,67:ään, joka on taas varjossa. Vartalo peittää noin 0,26 m kumpaankin suuntaan
AU, TAN = OT.AURINKO["metsa"], math.tan(OT.KORKEUS)
SISA_X, SISA_Y = 7.5, 11.8                                                                # latvusto on näillä tasoilla; reunapuut jäävät sen ulkopuolelle aurinkoon
VEDENPINTA, AURINGON_TEHO, KAJO, KIMMO = -.80, 3.6, 2.2, 60.0
A_RUNKO = (1.30, -.64, .115, .660)                                                        # runko, jonka taakse poika katoaa 59,2: x, y, paksuus ja missä kohdassa kuvaa (0..1) sen vasen reuna on; vain otoksessa A
ETU = [("B", -.19, -3.30, .13), ("B", 2.55, -1.90, .15), ("B", 4.60, -1.90, .17), ("C", 6.45, -2.70, .10), ("C", 7.65, -2.30, .15), ("C", 8.80, -3.20, .09)]      # etualan rungot: otos, mitä polun kohtaa runko peittää kamerasta katsottuna, y ja paksuus. B: hän pysähtyy kahden mustan väliin; C: ohi vilisevät, eivät työntöjen 71,1-71,9 kohdalla
LANSI = [(-10.3, -1.62, 1.1), (-9.1, 1.60, .95)]                                             # alaoksaiset kuuset polun kahta puolta rannassa: latvat sulkeutuvat polun yli
KELO, MANNYT = (6.35, 2.95), [(-4.3, 3.9), (-.75, 6.3), (4.9, 8.7), (-7.6, -3.1)]
REUNA = [(8.45, 9.9, 11.5), (6.3, 11.6, 9.5), (9.9, 13.2, 8.0), (12.8, 17.4, 11.0), (14.4, 19.0, 8.5), (18.8, 24.5, 12.0), (20.6, 26.0, 9.5), (25.5, 31.5, 11.0)]      # reunapuut: x, y, pituus; oksat maahan asti
PYSTY = [(7.85, 4.32, .80), (8.15, 5.85, 1.05), (7.75, 2.35, .95), (7.1, 8.3, 1.15)]                 # niityn reunan rungot aukkojen valokäytävien välissä: x, y, paksuus
KIVET = [(-5.6, 1.75, .42), (-3.4, -1.65, .30), (-.7, 2.5, .50), (.35, 2.9, .28), (4.9, 1.85, .38), (6.0, -1.25, .26), (-8.2, 1.9, .55), (2.4, 4.6, .34)]
MAAPUU = [(-3.6, 6.0), (-1.2, 6.9), (1.3, 7.5)]
_keinu, _otos = [], {}
pehmea = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


# ---------- maa ----------

def maa(x, y):
    """Otosten yhteinen korkeus (polku täsmälleen sama) ja sen päälle mättäät, järven pohja sekä niitty, joka ei laske järveen vaan jatkuu."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = OT.korkeus("metsa", x, y); s = pehmea(y, 6, 14); syrja = pehmea(OT.polku("metsa", x, y), .5, 1.2) * pehmea(-x, -9.5, -7.5)
    z = z + .9 * s * pehmea(x, 9, 15) + syrja * (.055 * RA.kohina(x, y, .62, 2, 5) + .025 * RA.kohina(x, y, .2, 2, 9)); return z - 1.2 * pehmea(y - 1.2 * np.maximum(x - 9, 0), 12.6, 15.6) - 1.2 * pehmea(-x, 11.8, 14.8)


def aine(nimi, vari, karheus=.95, kuulto=0.0):
    """Mattapinta, joka vie vedon suunnan kuvaan käännettynä kopion mukana. kuulto = kuinka paljon valo paistaa läpi (neulaset, heinä)."""
    m, s, ul = uusi(nimi); v = vari(s, s.n("ShaderNodeNewGeometry", ulos="Position")); b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karheus, "Specular IOR Level": .12}).outputs[0]
    if kuulto: b = s.n("ShaderNodeMixShader", {0: kuulto, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": s.v("MULTIPLY", v, (1.4, 1.35, .95))})}).outputs[0]
    s.t.links.new(b, ul.inputs[0]); a = m.node_tree.nodes.new("ShaderNodeOutputAOV"); a.aov_name = "suunta"; s.t.links.new(s.n("ShaderNodeVectorTransform", {"Vector": s.attr("suunta")}, vector_type="VECTOR", convert_from="OBJECT", convert_to="WORLD").outputs[0], a.inputs["Color"]); return m


def _oma(s): return s.n("ShaderNodeObjectInfo", ulos="Random")


def _korkeudella(s): return s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Object")}, "Z")


def pohja():
    """Metsänpohja, polku ja niitty samasta verkosta: metsä omana kappaleenaan (vedot niin kuin kalliossa) ja niitty omanaan (vedot pystyyn niin kuin varvuissa)."""
    ax = lambda a, b, c, d: np.concatenate([np.arange(a, b, .8), np.arange(b, c, .085), np.arange(c, d, .8)]); X, Y = np.meshgrid(ax(-46, -13, 13, 80), ax(-16, -7.5, 15, 90), indexing="ij"); Z = maa(X, Y); n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    def metsanpohja(s, P):
        q = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, None); d = s.m("ABSOLUTE", s.m("SUBTRACT", q.outputs["Y"], s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", q.outputs["X"], .55)), .10))); k = s.kohina(P, 1.5, 4, .62); h = s.kohina(P, 9.0, 3, .6)
        sam = s.vari(s.ala(k, .34, .66), (.044, .055, .030), (.104, .118, .050)); sam = s.vari(s.m("MULTIPLY", s.ala(s.kohina(s.v("ADD", P, (7, 3, 0)), 1.7, 4, .65), .47, .60), .85), sam, s.vari(s.ala(h, .4, .6), (.070, .050, .034), (.150, .112, .070))); kar = s.vari(s.ala(h, .36, .64), (.090, .064, .044), (.185, .138, .094)); u = s.ala(s.m("ADD", d, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), .55)), .22, .52)
        return s.vari(s.ala(h, .55, .8, 0, .35), s.vari(u, kar, sam), (.050, .048, .030))
    def heina(s, P): q = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, None); d = s.m("ABSOLUTE", q.outputs["Y"]); k = s.kohina(P, .5, 4, .6); return s.vari(s.m("MULTIPLY", s.ala(d, .22, .50, 1, 0), s.ala(q.outputs["X"], 14, 20, 1, 0)), s.vari(s.ala(k, .35, .65), (.150, .165, .070), (.290, .255, .130)), (.260, .200, .135))
    kes = V[F].mean(1); niitty = kes[:, 0] > 8.85 + .55 * RA.kohina(kes[:, 1], 0 * kes[:, 1], 1.1, 3, 4); a = Q.verkko("metsanpohja", V, F[~niitty], aine("Metsanpohja", metsanpohja), dict(suunta=np.stack([np.ones_like(X), .35 * np.sin(X * 1.9 + Y), .2 * np.cos(Y * 2.3)], -1).reshape(-1, 3)), silea=True); b = Q.verkko("niityn_pohja", V, F[niitty], aine("Niitynpohja", heina), dict(suunta=np.tile([.25, 0, 1.0], (len(V), 1))), silea=True); KR.aseta_id(a, "kallio"); KR.aseta_id(b, "kanerva"); return a, b


# ---------- puut ----------

class Kasa:
    """Kerää nelikulmiot yhdeksi verkoksi: kärjet, suunnat ja laji (väri)."""
    def __init__(self): self.V, self.F, self.D, self.L, self.n = [], [], [], [], 0

    def lisaa(self, v, f, d, laji=0.0): v = np.asarray(v, float); self.V.append(v); self.F.append(np.asarray(f) + self.n); self.D.append(np.broadcast_to(d, v.shape)); self.L.append(np.full(len(v), float(laji))); self.n += len(v)

    def terat(self, a, b, lev, laji=0.0, r=None):
        """Suippoja lehtimäisiä nelikulmioita pisteistä a pisteisiin b; lev = puolileveys."""
        a, b = np.asarray(a, float), np.asarray(b, float); m = len(a)
        if not m: return
        d = b - a; s = np.cross(d, r.normal(0, 1, (m, 3)) * [1, 1, .35] + [0, 0, .8]); s *= (np.broadcast_to(lev, (m,)) / (np.linalg.norm(s, axis=1) + 1e-9))[:, None]; k = a + .42 * d; v = np.stack([a, k + s, b, k - s], 1).reshape(-1, 3); self.lisaa(v, np.arange(4 * m).reshape(m, 4), np.repeat(d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9), 4, 0), laji)

    def verkko(self, nimi, mat, tunnus): ob = Q.verkko(nimi, np.concatenate(self.V), np.concatenate(self.F), mat, dict(suunta=np.concatenate(self.D), laji=np.concatenate(self.L)), silea=nimi.startswith("runko")); KR.aseta_id(ob, tunnus); return ob


def elava_oksa(K_, r, p, a, L, riippu, tih, ko):
    """Kuusen oksa: lähtee vaakaan, painuu ja kääntyy kärjestä ylös; sivuoksat lyhenevät kärkeä kohti ja niistä riippuu kerppuja."""
    s = np.linspace(.08, 1, max(4, int(tih * L))); m = len(s); e, t, al = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, -1.0]); f = lambda s: p + e * (L * s)[:, None] - al * (-riippu * L * (1.25 * s - .80 * s * s))[:, None]; c = f(s); K_.terat(f(np.linspace(0, .85, 6)), f(np.linspace(.18, 1, 6)), .014 * ko, 2, r)
    for si in (-1, 1):
        lp = (.10 + .40 * L * (1 - s) ** .8) * r.uniform(.7, 1.2, m); k = c + (t * si * .80 + e * .55)[None] * lp[:, None] + al * (lp * r.uniform(.20, .60, m))[:, None]; K_.terat(c, k, .014 * ko, 0, r)
        for q in (.12, .34, .56, .78, .98):                                               # versot: kapeita, viistosti alas ja eteenpäin
            b = c + (k - c) * q
            for sg in (-1, 1): d = e * sg * .55 + t * si * .45 + al * r.uniform(.35, 1.1, (m, 1)) + r.normal(0, .18, (m, 3)); K_.terat(b, b + d * (ko * r.uniform(.09, .19, m) * np.minimum(1, .45 + lp * 2 / ko))[:, None], .0125 * ko, float(q > .9), r)

def kuusi(siemen, H, r0, elava, Lm=1.75, tih=8, ko=1.0, kuivat=.75):
    """Kuusi: suora runko ja tyvilaajentuma, kuolleet riippuvat alaoksat naavoineen, elävät oksat korkeudelta elava ylöspäin. Palauttaa (rungon verkko, neulasten verkko), tyvi origossa."""
    r = np.random.default_rng(siemen); R, E = Kasa(), Kasa(); z = np.concatenate([[-.35, -.12], np.linspace(0, .9, 9), np.linspace(1.2, H, 26)]) if H > 4 else np.linspace(-.1, H, 12); w = r.uniform(0, 6, 2); P = np.column_stack([.012 * H * np.sin(z * .23 + w[0]) - .012 * H * np.sin(w[0]), .012 * H * np.sin(z * .19 + w[1]) - .012 * H * np.sin(w[1]), z]); sa = r0 * (1 - .97 * np.clip(z / H, 0, 1)) ** .8 + .62 * r0 * np.exp(-np.maximum(z, 0) / .20) * (H > 4)
    R.lisaa(*KR.putki(P, sa, 16 if H > 4 else 6, .11, siemen)); kohta = lambda q: np.array([np.interp(q, z, P[:, 0]), np.interp(q, z, P[:, 1]), q])
    if H > 4:
        for k in range(5): a = k * 1.26 + r.uniform(-.3, .3); u = np.linspace(0, 1, 7)[:, None]; e = np.array([math.cos(a), math.sin(a), 0]); L = r.uniform(.45, .95); q = e * (r0 * .9 + L * u) + np.array([-e[1], e[0], 0]) * (.12 * np.sin(u * 4 + k)); q[:, 2] = .10 * (1 - u[:, 0]) ** 2 - .05 * u[:, 0] - .02; R.lisaa(*KR.putki(q, np.linspace(.055, .015, 7), 7, .15, k), laji=.5)
    for zz in (np.sort(r.uniform(kuivat, elava, int((elava - kuivat) * 7.5))) if kuivat else ()):      # kuolleet oksat: ohuita, riippuvia, haaraisia; naava roikkuu niistä
        a = r.uniform(0, 6.28); lyh = r.random() < .35; L = r.uniform(.07, .22) if lyh else r.uniform(.45, 1.5) * (.55 + .45 * zz / elava); q = KR.kaareva(r, kohta(zz) + .8 * r0 * np.array([math.cos(a), math.sin(a), 0]), [math.cos(a), math.sin(a), r.uniform(-.75, -.05)], L, 3 if lyh else 9, .30, r.uniform(-.2, .7)); R.lisaa(*KR.putki(q, np.linspace(r.uniform(.009, .017), .0028, len(q)), 5, .1, 3), laji=1)
        if lyh: continue
        for j in range(int(r.integers(2, 6))): i = int(r.integers(3, 9)); g = KR.kaareva(r, q[i], q[i] - q[i - 1] + r.normal(0, .07, 3) - [0, 0, .03], r.uniform(.12, .45), 5, .4, 0); R.lisaa(*KR.putki(g, np.linspace(.0050, .0018, len(g)), 4, .1, 3), laji=1); m = 6; b = g[r.integers(1, len(g), m)]; E.terat(b, b + np.column_stack([r.normal(0, .02, (m, 2)), -r.uniform(.06, .26, m)]), r.uniform(.0025, .006, m), 3, r)
        m = int(L * 22); b = q[r.integers(2, len(q), m)] + r.normal(0, .012, (m, 3)) * [1, 1, 0]; E.terat(b, b + np.column_stack([r.normal(0, .02, (m, 2)), -r.uniform(.06, .32, m)]), r.uniform(.0025, .0065, m), 3, r)
    zz = elava + .02 * H
    while zz < H * .985:
        u = (zz - elava) / (H - elava); a = r.uniform(0, 6.28); L = (Lm * (1 - u) ** .85 * min(1, .55 + 3.0 * u) + .10 * ko) * r.uniform(.72, 1.15); elava_oksa(E, r, kohta(zz), a, L, (.72 - .75 * u) * r.uniform(.7, 1.2), tih, ko); zz += .085 * ko * r.uniform(.6, 1.4) * (1 if H > 4 else .6)
    E.terat([kohta(H * .95)], [[*kohta(H)[:2], H * 1.02]], .04 * ko, 1, r); return R, E


def manty(siemen=5, H=17.0, r0=.19):
    """Mänty: korkea oksaton kilpikaarnainen runko, latvassa muutama litteä neulaspilvi."""
    r = np.random.default_rng(siemen); R, E = Kasa(), Kasa(); z = np.concatenate([[-.3], np.linspace(0, 1, 6), np.linspace(1.6, H, 24)]); P = np.column_stack([.22 * np.sin(z * .21), .18 * np.sin(z * .16 + .8) - .13, z]); R.lisaa(*KR.putki(P, r0 * (1 - .75 * np.clip(z / H, 0, 1)) + .35 * r0 * np.exp(-np.maximum(z, 0) / .25), 16, .09, siemen), laji=2)
    for k in range(16):
        zz = r.uniform(.68, 1.0) * H; a = r.uniform(0, 6.28); L = r.uniform(.8, 2.3); p = np.array([np.interp(zz, z, P[:, 0]), np.interp(zz, z, P[:, 1]), zz]); q = KR.kaareva(r, p, [math.cos(a), math.sin(a), .25], L, 9, .5, .5); R.lisaa(*KR.putki(q, np.linspace(.05, .015, len(q)), 6, .1, k), laji=2)
        for c in (q[-1], q[6], q[4]): m = 150; d = r.normal(0, 1, (m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); b = c + d * r.uniform(.1, 1, (m, 1)) * [.55, .55, .20]; E.terat(b, b + d * [.13, .13, .08] + [0, 0, .07], .035, 0, r)
    return R, E


def kelo(siemen=9, H=8.5, r0=.15):
    """Harmaa kelo: kuoreton, kiertynyt, latva katkennut, muutama paljas oksa."""
    r = np.random.default_rng(siemen); R = Kasa(); z = np.concatenate([[-.3], np.linspace(0, H, 30)]); P = np.column_stack([.20 * np.sin(z * .5) + .03 * z, .10 * np.sin(z * .7), z]); R.lisaa(*KR.putki(P, r0 * (1 - .62 * np.clip(z / H, 0, 1)) + .5 * r0 * np.exp(-np.maximum(z, 0) / .22), 14, .16, siemen), laji=3)
    for zz, a, L in ((1.9, .3, .7), (2.7, 3.3, 1.2), (3.3, 5.6, .9), (4.2, 2.6, 1.5), (5.0, .1, 1.3), (5.9, 3.9, 1.1), (6.7, 1.4, .8), (7.4, 4.9, .6)): p = np.array([np.interp(zz, z, P[:, 0]), np.interp(zz, z, P[:, 1]), zz]); q = KR.kaareva(r, p, [math.cos(a), math.sin(a), .2], L, 10, .8, .2); R.lisaa(*KR.putki(q, np.linspace(.035, .005, len(q)), 6, .15, 4), laji=3)
    return R, None


def m_kaarna():
    """Kaarna: 0 kuusi (harmaanruskea, hilseilevä, jäkälälaikkuja, tyvi sammalessa), 0.5 juuri, 1 kuollut oksa, 2 mänty, 3 kelo."""
    def f(s, P):
        l = s.attr("laji", "Fac"); o = s.n("ShaderNodeTexCoord", ulos="Object"); z = _korkeudella(s); hil = s.kohina(s.v("MULTIPLY", o, (1, 1, .45)), 30, 4, .68); iso = s.kohina(s.v("MULTIPLY", o, (1.3, 1.3, .35)), 2.1, 3, .55); ku = s.vari(s.ala(hil, .34, .66), (.066, .054, .046), (.200, .168, .140)); ku = s.vari(s.ala(s.kohina(o, 5.5, 4, .65), .56, .68, 0, .70), ku, (.235, .245, .205)); ku = s.v("MULTIPLY", ku, s.vari(iso, (.75, .75, .78), (1.2, 1.15, 1.08)))
        ku = s.vari(s.m("MULTIPLY", s.ala(s.m("ADD", z, s.m("MULTIPLY", s.m("SUBTRACT", iso, .5), 1.6)), .10, .75, 1, 0), .85), ku, (.070, .092, .032)); ma = s.vari(s.ala(s.kohina(s.v("MULTIPLY", o, (1, 1, .4)), 7, 3, .6), .40, .60), (.085, .055, .042), (.260, .160, .105)); ma = s.vari(s.ala(z, 4.5, 8.0), ma, (.42, .205, .095)); ke = s.vari(s.ala(s.kohina(s.v("MULTIPLY", o, (1, 1, .12)), 14, 3, .6), .38, .62), (.165, .160, .155), (.400, .385, .360))
        ku = s.vari(s.ala(l, .3, .45), ku, s.v("MULTIPLY", ku, (.55, .55, .58))); v = s.vari(s.ala(l, .8, .95), ku, (.120, .105, .085)); v = s.vari(s.ala(l, 1.4, 1.6), v, ma); v = s.vari(s.ala(l, 2.4, 2.6), v, ke); return s.v("MULTIPLY", s.v("MULTIPLY", v, s.vari(_oma(s), (.80, .80, .82), (1.18, 1.14, 1.10))), s.n("ShaderNodeObjectInfo", ulos="Color"))
    return aine("Kaarna", f)


def m_neulaset():
    """Neulaset: 0 vanhat, 1 vuosikasvut, 2 oksan ranka, 3 naava."""
    def f(s, P):
        l = s.attr("laji", "Fac"); k = s.kohina(P, 1.3, 3, .6); v = s.vari(s.ala(k, .34, .66), (.020, .037, .022), (.062, .088, .036)); v = s.vari(s.ala(l, .4, .6), v, (.098, .130, .046)); v = s.vari(s.ala(l, 1.4, 1.6), v, (.070, .052, .040)); v = s.vari(s.ala(l, 2.4, 2.6), v, s.vari(s.ala(k, .4, .6), (.130, .150, .110), (.225, .245, .185))); return s.v("MULTIPLY", v, s.vari(_oma(s), (.82, .84, .88), (1.2, 1.14, 1.0)))
    return aine("Kuusenneulaset", f, .95, .28)


def _jana(p, a, b):
    p, a, b = (np.asarray(q, float) for q in (p, a, b)); d = b - a; u = np.clip(((p - a) @ d) / (d @ d + 1e-9), 0, 1); return float(np.linalg.norm(p - a - d * u)), float(u)


def kaytavassa(x, y, r):
    """Seisooko puu valokäytävässä, jota pitkin aurinko tulee aukosta poikaan? Käytävä on säteen suuntainen kaista."""
    q = AU[1] * x - AU[0] * y; return any(AU[1] * a - r < q < AU[1] * b + r and AU[0] * x + AU[1] * y > AU[0] * a - .4 for a, b, _ in AUKOT)


def sallittu(x, y, r, pensas=0.0):
    """Runko (säde r, oksien ulottuma pensas) saa olla tässä: ei polulla, ei lähellä kameraa, ei pojan ja kameran välissä missään otoksessa, ei valokäytävässä."""
    if float(OT.polku("metsa", x, y)) < .62 + r + .7 * pensas or kaytavassa(x, y, r + .06 + 1.3 * pensas) or (y > 12.4 or x < -11.6): return False
    for o in "ABC":
        q = OT.OTOKSET[o]; c, k = np.array(q["kamera"][0][:2]), np.array(q["kamera"][1][:2]); d = np.array([x, y]) - c; f = (k - c) / np.linalg.norm(k - c); z = d @ f; si = abs(d[0] * f[1] - d[1] * f[0])
        if np.hypot(*d) < 1.0 + r + pensas or (0 < z < 2.6 and si < z * 18 / q["kamera"][2] + r + pensas) or (o == "B" and y < 0 < z and si < z * 18 / q["kamera"][2] + r + .3): return False      # B:n etualalla vain kaksi mustaa runkoa
        (t0, x0), (t1, x1) = q["reitti"]
        for u in np.linspace(0, 1, 15):
            e, v = _jana((x, y), c, (x0 + u * (x1 - x0), 0))
            if e < r + pensas + .30 and v < 1: return False
    c = OT.OTOKSET["B"]["kamera"][0]; nak = c[0] + (x - c[0]) * (-c[1]) / (y - c[1]) if y > .5 else 99                                       # B:n pitkät seisahdukset: runko ei kasva hänen päästään
    return not any(abs(nak - p) < .26 + r for p in (1.24, 3.67)) and _jana((x, y), MAAPUU[0], MAAPUU[1])[0] > .45 + r and _jana((x, y), MAAPUU[1], MAAPUU[2])[0] > .45 + r and all(np.hypot(x - a, y - b) > s + r + .1 for a, b, s in KIVET)


def sijoita(r):
    """Puiden paikat laskemalla: (laji, x, y, pituuskerroin, kierto)."""
    P = [("kelo", *KELO, 1, 2.0)] + [("manty", x, y, 1, 1.7 * i) for i, (x, y) in enumerate(MANNYT)] + [("etu", c[0] + (x - c[0]) * (y - c[1]) / -c[1], y, k / .15, 1.3 * i) for i, (n, x, y, k) in enumerate(ETU) for c in [OT.OTOKSET[n]["kamera"][0]]] + [(f"ranta{i}", x, y, k, 1.0 + i) for i, (x, y, k) in enumerate(LANSI)] + [(f"kuusi{i}", x, y, k, 1.9 * i) for i, (x, y, k) in enumerate(PYSTY)] + [(f"reuna{i % 2}", x, y, H / 11.0, 2.1 * i) for i, (x, y, H) in enumerate(REUNA)]; n0 = len(P)
    for _ in range(6000):
        if len(P) - n0 >= 30: break
        x, y = r.uniform(-11.6, 7.4), r.uniform(-7.5, 12.4); k = r.uniform(.72, 1.35)
        if all(np.hypot(x - q[1], y - q[2]) > (1.35 if r.random() < .3 else 2.0) for q in P) and sallittu(x, y, .16 * k) and (y < 6.5 or x > 2 or r.random() < .45): P.append((f"kuusi{int(r.integers(4))}", x, y, k, r.uniform(0, 6.28)))
    for _ in range(900):                                                                  # rantakuuset: oksat alempana, sulkevat taivaan; vasemmalla harvempi, jotta järvi välkkyy
        if len(P) - n0 >= 43: break
        x, y = r.uniform(-11, 8), r.uniform(9.3, 12.2)
        if r.random() < (.35 if x < 1 else 1) and sallittu(x, y, .2) and all(np.hypot(x - q[1], y - q[2]) > 1.5 for q in P): P.append((f"ranta{int(r.integers(2))}", x, y, r.uniform(.7, 1.15), r.uniform(0, 6.28)))
    for x0, x1, y0, y1, n in ((-11.5, -8.6, -7.0, 9.0, 7), (2.4, 7.2, 5.2, 10.5, 5)):     # alaoksaisia kuusia länsirantaan polun kahta puolta ja oikealle taustaan, jossa järvi peittyy
        for _ in range(900):
            if n <= 0: break
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if sallittu(x, y, .15, 1.0) and all(np.hypot(x - q[1], y - q[2]) > 1.25 for q in P): P.append((f"ranta{n % 2}", x, y, r.uniform(.75, 1.1), r.uniform(0, 6.28))); n -= 1
    n1 = len(P)
    for _ in range(9000):                                                                 # nuoret kuuset: oikealla tiheänä, jotta järvi peittyy, vasemmalla harvassa
        if len(P) - n1 >= 56: break
        x, y, k = r.uniform(-11.5, 8.2), r.uniform(-7.0, 12.0), r.uniform(.55, 1.45); w = 0 if y < 1.4 else .14 if x < 2.2 else .95 if y > 3.0 else .3
        if r.random() < w and sallittu(x, y, .03, .55 * k) and all(np.hypot(x - q[1], y - q[2]) > (.45 + .35 * k) for q in P): P.append((f"nare{int(r.integers(3))}", x, y, k, r.uniform(0, 6.28)))
    return P


def _tiella(q):
    """Kuinka moni kärki on pojan kulkutilassa tai kameran ja hänen päänsä välissä."""
    n = int(((OT.polku("metsa", q[:, 0], q[:, 1]) < .48) & (q[:, 2] < 1.65)).sum())
    for o in "ABC":
        c, k = (np.array(q_) for q_ in OT.OTOKSET[o]["kamera"][:2]); f = (k - c) / np.linalg.norm(k - c); z = (q - c) @ f; n += int(((z > .1) & (z < 2.8) & (np.linalg.norm(q - c - z[:, None] * f, axis=1) < z * 22 / OT.OTOKSET[o]["kamera"][2])).sum()); (_, x0), (_, x1) = OT.OTOKSET[o]["reitti"]
        for x in np.linspace(x0, x1, 9): d = np.array([x, 0, 1.05]) - c; u = np.clip((q - c) @ d / (d @ d), 0, 1); n += int(((np.linalg.norm(q - c - d * u[:, None], axis=1) < .22 * u + .04) & (u > .02) & (u < 1)).sum())
    return n


def _reuna_kuvaan(L, K_):
    """Siirtää otoksen A runkoa sivusuunnassa, kunnes sen vasen reuna on kuvassa kohdassa A_RUNKO[3]."""
    c, k, mm = OT.OTOKSET["A"]["kamera"]; f = np.array([k[0] - c[0], k[1] - c[1]]); f /= np.linalg.norm(f); o = np.array([f[1], -f[0]]); q = np.concatenate(K_.V); q = q[(q[:, 2] > .4) & (q[:, 2] < 1.7) & (np.hypot(q[:, 0], q[:, 1]) < .35)][:, :2] * L[0].scale[0]; g = L[0].rotation_euler.z; q = q @ np.array([[math.cos(g), math.sin(g)], [-math.sin(g), math.cos(g)]]) + np.array(L[0].location[:2]) - np.array(c[:2]); tav = (A_RUNKO[3] - .5) * 36 / mm; s = float(((q @ o) / (q @ f)).min()); d = (tav - s) * float(np.median(q @ f))
    for b in L: b.location.x += d * o[0]; b.location.y += d * o[1]


def puut(loki):
    mk, mn = m_kaarna(), m_neulaset(); M = {f"kuusi{i}": kuusi(40 + i, H, .15, e) for i, (H, e) in enumerate(((19, 5.2), (17, 4.4), (21, 6.0), (16, 3.7)))}; M |= {f"reuna{i}": kuusi(60 + i, 11, .13, .35, 2.1, 9, 1.0, 0) for i in range(2)} | {f"ranta{i}": kuusi(80 + i, 13, .13, 1.7, 1.9, 8, 1.0, .5) for i in range(2)} | {"etu": kuusi(90, 18, .15, 5.0, kuivat=2.5)}; M |= {f"nare{i}": kuusi(70 + i, 2.3, .022, .06, .80, 15, .42, 0) for i in range(3)}; M["manty"], M["kelo"] = manty(), kelo()
    V = {k: [K_.verkko(f"{n}_{k}", m, t) if K_ else None for K_, n, m, t in ((a, "runko", mk, "honka"), (b, "neulaset", mn, "neulaset"))] for k, (a, b) in M.items()}
    def kopio(laji, x, y, k, w, nimi="puu"):
        out = []; r = np.random.default_rng(int(abs(x * 991 + y * 313) * 10)); nar = laji.startswith("nare")
        for i, q in enumerate(V[laji]):
            if q is None: continue
            b = bpy.data.objects.new(f"{nimi}_{q.name}", q.data); bpy.context.scene.collection.objects.link(b); b.pass_index = q.pass_index; b.location = (x, y, float(maa(x, y)) - (0 if nar else .02)); b.scale = (k, k, k if nar or laji.startswith(("reuna", "ranta")) else .85 + .15 * k); b.rotation_euler = (r.normal(0, .012), r.normal(0, .012), w); out.append(b)
            if i: _keinu.append((b, tuple(b.rotation_euler), r.uniform(0, 6.28), .0060 if nar else .0022))
        return out
    P = sijoita(np.random.default_rng(12)); osuu = 0
    for i, (l, x, y, k, w) in enumerate(P):                                              # kuivat oksat käännetään niin, ettei yksikään ulotu polulle eikä kameran ja pojan pään väliin
        if not l.startswith(("kuusi", "ranta", "kelo")) or OT.polku("metsa", x, y) > 9: continue
        a, b = M[l]; q = np.concatenate([np.concatenate(K_.V)[np.isin(np.concatenate(K_.L), (1, 3) if l != "kelo" else (3,))] for K_ in (a, b) if K_]) * [k, k, .85 + .15 * k]; q = q[(q[:, 2] < 2.6)]; n = [_tiella(q @ np.array([[math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], [0, 0, 1]]) + [x, y, float(maa(x, y))]) for g in w + np.arange(16) * .3927]; P[i] = (l if min(n) < 3 or l == "kelo" else "etu", x, y, k, w + int(np.argmin(n)) * .3927); osuu += min(n) >= 3
    E = [kopio(*p) for p in P]; tummat = [c[0] + (x - c[0]) * (y - c[1]) / -c[1] for n, x, y, _ in ETU if n == "B" for c in [OT.OTOKSET["B"]["kamera"][0]]]
    for p, b in zip(P, E):
        if p[0] == "etu" and any(abs(p[1] - x) < 1e-6 for x in tummat): b[0].color = (.42, .42, .46, 1)      # kaksi mustaa runkoa
    kopio("etu", -2.75, 1.02, 1.55, 2.1)                                                    # N: iso kuusi, jota vasten hän laskee
    kopio("etu", 3.55, 1.05, 1.0, .6)                                                       # B: runko, jonka taakse hän katsoo
    _otos["A"] = kopio("etu", A_RUNKO[0], A_RUNKO[1], A_RUNKO[2] / .15, .6, "vain_A"); _reuna_kuvaan(_otos["A"], M["etu"][0])
    for q in V.values():
        for b in q:
            if b: bpy.data.objects.remove(b)
    print("puita", {k: sum(p[0].startswith(k) for p in P) for k in ("kuusi", "etu", "ranta", "manty", "kelo", "reuna", "nare")}, "oksat edestä pois vaihdettu", osuu, "lähin rungon pinta polun keskilinjasta m", round(min(float(OT.polku("metsa", p[1], p[2])) - .15 * p[3] for p in P if not p[0].startswith("nare")), 2), "otoksen A runko", [round(q, 2) for q in _otos["A"][0].location[:2]], "neliöitä", {k: (a.n // 4, b.n // 4 if b else 0) for k, (a, b) in M.items()}, file=loki); return P


# ---------- pienet asiat ----------

def aluskasvit(P):
    """Varvikko, niityn heinä, juuret polun poikki, sammaloituneet kivet ja maapuu."""
    r = np.random.default_rng(7)
    def tupsu(k, laji):
        K_ = Kasa()
        if laji == "varpu":
            for _ in range(9):
                b = np.array([*r.normal(0, .055, 2), -.02]); t = b + [*r.normal(0, .06, 2), r.uniform(.10, .24)]; K_.terat([b], [t], .004, 1, r); m = 9; u = r.uniform(.3, 1, m)[:, None]; c = b + (t - b) * u; K_.terat(c, c + r.normal(0, 1, (m, 3)) * [.028, .028, .014] + [0, 0, .008], r.uniform(.010, .017, m), 0, r)
        else: m = 30; b = np.column_stack([r.normal(0, .10, (m, 2)), np.full(m, -.03)]); h = r.uniform(.20, .50, m); K_.terat(b, b + np.column_stack([r.normal(.05, .10, m), r.normal(0, .09, m), h]), r.uniform(.003, .0065, m), (r.random() < .5) * 1.0, r)
        return K_
    mv = aine("Varvut", lambda s, P_: s.vari(s.ala(s.attr("laji", "Fac"), .4, .6), s.vari(s.ala(s.kohina(P_, .9, 3, .6), .36, .64), (.030, .058, .022), (.098, .128, .036)), (.085, .070, .042)), .9, .38); mh = aine("Heina", lambda s, P_: s.vari(s.ala(s.kohina(P_, .45, 3, .6), .36, .64), s.vari(s.attr("laji", "Fac"), (.150, .175, .070), (.255, .235, .115)), (.340, .295, .155)), .9, .50)
    x, y = r.uniform(-12.2, 8.9, 17000), r.uniform(-6.9, 12.8, 17000); tih = RA.kohina(x, y, 2.1, 3, 31); d = OT.polku("metsa", x, y); ok = (d > .50) & (r.random(len(x)) < np.clip(.60 + 1.1 * tih, .12, 1) * pehmea(d, .4, 1.1)); ok &= ~np.array([any(np.hypot(a - q[1], b - q[2]) < .22 for q in P) for a, b in zip(x, y)]); x, y = x[ok], y[ok]; ob = KR.aseta_id(RA.instanssit("Varvikko", np.column_stack([x, y, maa(x, y)]), r.uniform(.75, 1.5, len(x)), r.uniform(0, 6.28, len(x)), [KR.aseta_id(tupsu(k, "varpu").verkko(f"varpu{k}", mv, "kanerva"), "kanerva") for k in range(3)], .08), "kanerva")
    n = 26000; x, y = 8.75 + 26 * r.random(n) ** 1.7, r.uniform(-6.5, 30, n); d = OT.polku("metsa", x, y); ok = (d > .42) & (y < 12.6 + 1.2 * np.maximum(x - 9, 0)) & (np.hypot(x - 7, y + 6.2) > 1.5) & (r.random(n) < pehmea(x + .5 * RA.kohina(x, y, .8, 2, 3), 8.6, 9.6)); x, y = x[ok], y[ok]; he = KR.aseta_id(RA.instanssit("Niittyheina", np.column_stack([x, y, maa(x, y)]), r.uniform(.6, 1.15, len(x)), r.uniform(0, 6.28, len(x)), [KR.aseta_id(tupsu(k, "heina").verkko(f"heina{k}", mh, "kanerva"), "kanerva") for k in range(4)], .10), "kanerva")
    K_ = Kasa()
    for i, x0 in enumerate((-7.1, -5.3, -5.0, -3.2, -.55, .2, 2.25, 4.45, 4.75, 6.75)):           # juuret: polulla enintään 8 mm koholla, reunoilla enemmän, joten jalka ei uppoa puuhun
        yy = np.linspace(-1.1, 1.0 + .3 * (i % 3), 22) * (1 if i % 2 else -1); xx = x0 + .30 * yy * (-1) ** (i // 2) + .10 * np.sin(yy * 5 + i); sa = np.linspace(.040, .016, 22); d = OT.polku("metsa", xx, yy); K_.lisaa(*KR.putki(np.column_stack([xx, yy, maa(xx, yy) + .008 + .030 * pehmea(d, .38, .9) - sa]), sa, 8, .12, i), laji=.5)
    K_.verkko("runko_juuret", bpy.data.materials["Kaarna"], "honka"); K_ = Kasa(); q = np.array([np.interp(np.linspace(0, 2, 26), [0, 1, 2], [p[c] for p in MAAPUU]) for c in (0, 1)]).T; K_.lisaa(*KR.putki(np.column_stack([q, maa(q[:, 0], q[:, 1]) + .11]), np.linspace(.15, .10, 26), 14, .12, 2), laji=0); K_.verkko("runko_maapuu", bpy.data.materials["Kaarna"], "honka")
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    for i, (x, y, s) in enumerate(KIVET): v = v0 * (1 + .30 * RA.kohina(v0[:, 0] * 1.3 + 9 * i, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, i)[:, None]) * r.uniform(.8, 1.25, 3) * [1.15, 1, .72] * s + [x, y, float(maa(x, y)) + .16 * s]; V.append(v); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(v)
    def kivi(s, P_): nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z"); k = s.kohina(P_, 2.6, 4, .6); return s.vari(s.ala(s.m("ADD", nz, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), 1.6)), .25, .60), s.vari(s.ala(k, .36, .64), (.085, .082, .082), (.175, .165, .152)), s.vari(s.ala(k, .4, .6), (.058, .078, .028), (.120, .138, .044)))
    KR.aseta_id(Q.verkko("metsakivet", np.concatenate(V), np.concatenate(F), aine("Metsakivi", kivi), dict(suunta=np.concatenate(D)), silea=True), "kallio"); return ob, he


# ---------- järvi, vastaranta ja valo ----------

def jarvi():
    """Ilta-järvi: melkein taivaan väristä heijastusta, tuulen juovia. Palauttaa ajan säätimen (sama nimi kuin rantavesi.vesi)."""
    mt, q, ul = uusi("Metsajarvi"); P0 = q.n("ShaderNodeNewGeometry", ulos="Position"); aika = q.arvo("aika"); P = q.v("ADD", P0, q.n("ShaderNodeCombineXYZ", {"X": q.m("MULTIPLY", aika, .10), "Y": q.m("MULTIPLY", aika, -.16), "Z": q.m("MULTIPLY", aika, .22)})); cd = q.n("ShaderNodeCameraData", ulos="View Distance"); no = q.kuoppa(q.m("ADD", q.kohina(P, 2.2, 3, .55), q.m("MULTIPLY", q.kohina(P, .7, 2, .5), 2.2)), q.ala(cd, 10, 90, .35, .55), .05)
    juo = q.ala(q.kohina(q.v("MULTIPLY", P0, (.4, .4, 1)), .10, 3, .5), .42, .62); q.t.links.new(q.n("ShaderNodeMixShader", {0: q.ala(cd, 8, 40, .55, .92), 1: q.n("ShaderNodeBsdfDiffuse", {"Color": (.060, .055, .040)}), 2: q.n("ShaderNodeBsdfGlossy", {"Color": q.vari(juo, (.66, .71, .73), (.86, .87, .84)), "Roughness": .10, "Normal": no})}).outputs[0], ul.inputs[0])
    KR.aseta_id(Q.verkko("metsajarvi", [np.array(p, float) for p in ((-3500, -3500, VEDENPINTA), (3500, -3500, VEDENPINTA), (3500, 3500, VEDENPINTA), (-3500, 3500, VEDENPINTA))], [(0, 1, 2, 3)], mt), "vesi")
    for j, (R, h0, h1, v) in enumerate(((620, 9, 26, (.105, .140, .135)), (2300, 30, 105, (.300, .370, .400)))):      # vastaranta kahtena kerroksena: metsän sahalaita ja sininen selkä
        a = np.linspace(-1.9, 2.4, 2600); s = R * a; h = h0 + h1 * np.clip(.5 + .8 * RA.kohina(s, 0 * s + 7 * j, R * .55, 3, 3 + j), 0, 1) + (6 if j == 0 else 9) * np.abs(RA.kohina(s, 0 * s, 9.0 + 12 * j, 2, 8)); xy = np.column_stack([-R * np.sin(a), R * np.cos(a)]); n = len(a); V = np.concatenate([np.column_stack([xy, np.full(n, VEDENPINTA)]), np.column_stack([xy, h])]); i = np.arange(n - 1); m, k, ul = uusi(f"Vastaranta{j}"); k.t.links.new(k.n("ShaderNodeEmission", {"Color": v}).outputs[0], ul.inputs[0]); ob = Q.verkko(f"vastaranta{j}", V, np.stack([i, i + 1, i + 1 + n, i + n], 1), m); KR.aseta_id(ob, "harju"); ob.visible_shadow = ob.visible_diffuse = False
    return mt.node_tree.nodes["aika"].outputs[0]


def valo(o):
    """Taivas: kameralle ja veteen maalattu ilta, pinnoille viileän vihertävä kajo, joka tulee enimmäkseen järven puolelta ja ylhäältä. Aurinko lämmin, 10 astetta."""
    w = bpy.data.worlds.new("Metsan ilta"); o.s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); w.cycles.sampling_method = "NONE"; k = S(w.node_tree); ul = w.node_tree.nodes.new("ShaderNodeOutputWorld"); g = k.n("ShaderNodeTexCoord", ulos="Generated"); z = k.n("ShaderNodeSeparateXYZ", {"Vector": g}, "Z"); au = k.v("DOT_PRODUCT", g, (*AU, 0))
    v = k.vari(k.ala(z, .0, .24), (.74, .69, .57), k.vari(k.ala(z, .12, .78), (.56, .63, .65), (.40, .52, .60))); hu = k.kohina(k.v("MULTIPLY", g, (1.0, 1.0, 5.0)), 2.4, 5, .6); v = k.vari(k.m("MULTIPLY", k.ala(hu, .46, .72), k.ala(z, .02, .16, 0, .55)), v, (.78, .75, .68)); v = k.vari(k.m("MULTIPLY", k.ala(au, .30, 1.0, 0, .9), k.ala(z, .05, .65, 1.0, 0)), v, (.92, .80, .58)); lp = k.n("ShaderNodeLightPath")
    kajo = k.vari(k.ala(k.v("DOT_PRODUCT", g, (.35, .85, .45)), -.8, .9), (.42, .51, .49), (.98, 1.10, 1.02)); a = k.n("ShaderNodeBackground", {"Color": kajo, "Strength": KAJO}); b = k.n("ShaderNodeBackground", {"Color": v, "Strength": .92}); k.t.links.new(k.n("ShaderNodeMixShader", {0: lp.outputs["Is Diffuse Ray"], 1: b.outputs[0], 2: a.outputs[0]}).outputs[0], ul.inputs[0])
    s = N.valo(o.s, (0, 0, 40), (0, 0, 0), 1, 1, (1.0, .77, .48), "Aurinko"); s.data.type, s.data.energy, s.data.angle = "SUN", AURINGON_TEHO, math.radians(2.6); s.rotation_euler = (math.radians(-90) + OT.KORKEUS, 0, math.atan2(-AU[0], AU[1])); return s


def latvusto(ruutu=.035, korkea=11.0):
    """Näkymätön lehvästö, joka vain varjostaa. Jokaisen ruudun läpi kulkeva säde jatketaan polulle: jos se osuisi poikaan, ruutu on kiinni, paitsi aukoissa, joissa se on auki voimansa verran. Muualla lehvästö on harvaa, joten maahan ja runkoihin jää läikkiä."""
    V = []
    for taso in (0, 1, 2):
        ru = ruutu * (1, 2, 1)[taso]; s, z = np.meshgrid(*((np.arange(-9, SISA_Y, ru), np.arange(-1, korkea, ru)), (np.arange(-11.8, SISA_X, ru), np.arange(-1, korkea, ru)), (np.arange(.12, 1.1, ru), np.arange(-.2, 2.4, ru)))[taso], indexing="ij"); s, z = s.ravel(), z.ravel(); x, y = (np.full_like(s, SISA_X), s) if taso == 0 else (s, np.full_like(s, SISA_Y)) if taso == 1 else (np.full_like(s, 8.45), s); d = y / AU[1]; xb, zb = x - AU[0] * d, z - TAN * d      # säde polun keskilinjalla
        q = AU[1] * x - AU[0] * y; auki = RA.kohina(q, z, .62, 3, 17) + .35 * RA.kohina(q, z, .16, 2, 5) > .34; poika = (zb > -.30) & (zb < 1.72) & (y > -.25); auki &= ~poika
        for a, b, voima in AUKOT: k = poika & (xb > a) & (xb < b); auki |= k & ((voima >= .9) | ((((xb - a) / (b - a) * 2 + .10 * np.sin(z * 2.0)) % 1 < .75) & ((np.round(s / ru).astype(int) * 2 + np.round(z / ru).astype(int)) % 5 < 5 * voima - .01)))      # heikko aukko = kaksi himmeää pystyviirua
        auki |= (taso == 0) & (y > -1.3) & (y < .05) & (z < 2.6); e = np.array([ru / 2, 0, 0]) if taso == 1 else np.array([0, ru / 2, 0]); u = np.array([0, 0, ru / 2]); c = np.column_stack([x, y, z])[~auki]; V.append(np.stack([c - e - u, c + e - u, c + e + u, c - e + u], 1).reshape(-1, 3))
    V = np.concatenate(V); ob = Q.verkko("latvusto", V, np.arange(len(V)).reshape(-1, 4), aine("Latvusto", lambda s, P: (.02, .03, .02))); ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = False; return ob


def kiilat(voima=.013):
    """Hyvin ohut valokiila toisen huudon aukossa: kolme läpikuultavaa kalvoa säteen suunnassa metsän reunasta maahan. Näkyy vain otoksessa B, ei maalarin ohjeissa eikä varjosta."""
    m, s, ul = uusi("Valokiila"); g = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("suunta")}, None); u, w = g.outputs["X"], g.outputs["Y"]; k = s.kohina(s.v("MULTIPLY", s.attr("suunta"), (1.2, 7.0, 3.0)), 1.6, 3, .55); t = s.m("MULTIPLY", s.m("MULTIPLY", s.ala(w, 0, .30), s.ala(w, .62, 1.0, 1, 0)), s.m("MULTIPLY", s.m("MULTIPLY", s.ala(u, 0, .35), s.ala(u, .80, 1.0, 1, 0)), s.ala(k, .32, .66, .35, 1.0)))
    s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": (1.0, .84, .58), "Strength": s.m("MULTIPLY", t, voima)})}).outputs[0], ul.inputs[0]); V, D = [], []
    for a, b, _ in AUKOT[1:2]:
        for j in range(3):
            x0 = a + (b - a) * (j + .5) / 3; d0, d1 = -3.5, (SISA_X - x0) / AU[0]
            for d, z, uu, ww in ((d0, max(.05, TAN * d0 + .0), 0, 0), (d1, TAN * d1 - .1, 1, 0), (d1, TAN * d1 + 1.75, 1, 1), (d0, TAN * d0 + 1.75, 0, 1)): V.append((x0 + AU[0] * d, AU[1] * d, z)); D.append((uu, ww, a + .37 * j))
    ob = Q.verkko("valokiilat", V, np.arange(len(V)).reshape(-1, 4), m, dict(suunta=np.array(D, float))); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False; ob.pass_index = 0; _otos["B"] = [ob]; return ob


def kimmo(o, h):
    """Otoksessa B aurinko on hänen takanaan viistossa, joten kameraan näkyy vain valon reuna. Auringossa hohtava maa hänen vieressään heijastaa lämmintä valoa paitaan ja poskeen: yksi valo toisen ja heikko kolmannen aukon kohdalla. Ne osuvat vain häneen ja vain huutojen aikana (ajassa)."""
    c = bpy.data.collections.new("Poika_valossa"); [c.objects.link(q) for q in h.osat]; _otos["kimmo"] = []
    for i, x, teho in ((1, 1.25, KIMMO), (2, 3.40, .16 * KIMMO)): la = N.valo(o.s, (x - .55, -1.55, .15), (x, 0, .85), 0.0, 1.3, (1.0, .80, .53), f"Kimmo{i}"); la.visible_glossy = la.visible_camera = False; la.light_linking.receiver_collection = c; _otos["kimmo"].append((la, teho, OT.HUUDOT[i]))


# ---------- rajapinta ----------

def otokselle(nimi):
    """Otoksen A runko on vain otoksessa A, valokiila ja kimmovalo vain otoksessa B."""
    for n in "AB":
        for b in _otos[n]: b.hide_render = b.hide_viewport = nimi != n
    for la, _, _ in _otos.get("kimmo", ()): la.hide_render = nimi != "B"


def ajassa(t):
    """Oksat ja naava hengittävät hitaasti, enintään sentin verran; rungot, varjo ja valo pysyvät."""
    for la, teho, (a, b, c) in _otos.get("kimmo", ()): la.data.energy = teho * float(pehmea(t, a - .4, a + .1) * (1 - pehmea(t, b, c)))
    for b, (rx, ry, rz), f, m in _keinu: b.rotation_euler = (rx + m * math.sin(1.35 * t + f), ry + m * .7 * math.sin(1.02 * t + 1.7 * f), rz)


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera):
    s = o.s; _keinu.clear(); _otos.clear(); valo(o); h is not None and kimmo(o, h); pohja(); P = puut(loki); aluskasvit(P); aika = jarvi(); latvusto(); kiilat(); np.savez(ulos / "puut.npz", laji=[p[0] for p in P], xy=np.array([p[1:4] for p in P])); otokselle(next((n for n in "ABC" if np.allclose(OT.OTOKSET[n]["kamera"][0], kamera[0])), "B"))
    N.renderi(s, koko, naytteet, liike=False); s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces = 9, 3, 6, 8; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *kamera); s.camera.data.clip_end, s.camera.data.sensor_fit = 9000, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2])); return dict(aika=aika)
