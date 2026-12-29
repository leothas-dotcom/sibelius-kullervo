"""Lapinpöllö: höyhenet omina kortteinaan, siivissä olka ja ranne, pää kääntyy itsenäisesti. Kaikki on funktio ajasta, ja liike-epäterävyys tulee mitatusta nopeudesta.

    import pollo as PO
    p = PO.Pollo(o, PO.istuu((0, 0, 2.6), suunta=0.0, paa=lambda t: (.6 * S_(t, a, b), 0, 0)))
    p = PO.Pollo(o, PO.lentaa(rata, o.t0, o.t1, lahto=T("fis_urkupiste")))        # rata(t) -> (x, y, z)

Paikka on kynsien kohta orrella. Suunta kuten poroilla: 0 katsoo -y:hyn, kasvaa vastapäivään. Paikallinen kehon akselisto: x vasen, u pitkin kehoa eteen, d selkään päin."""
import math

import bpy
import numpy as np

import liike as M
import nayttamo as N
import paikat as Q
from otos import T
from solmut import uusi

S_ = M.pehmea
ISTUMA = 1.24                                                                         # kehon nousukulma istuessa
OLKA = np.array([.070, .215, .030])                                                   # x, u, d
LONKKA_U, LONKKA_D, JALKA = .100, -.030, .112
PAA_U, PAA_D = .346, -.026
SILMA = np.array([.0300, .0505, .0060])
SILMA_R = .0122

_U = np.array([-.07, -.03, .02, .06, .11, .17, .23, .28, .32, .355, .38])
_RX = np.array([.006, .038, .070, .096, .114, .121, .118, .108, .092, .064, .004])
_RD = np.array([.005, .032, .060, .086, .106, .112, .107, .093, .074, .050, .004])


def _rx(u): return M.pchip(_U, _RX, np.clip(u, _U[0], _U[-1]))
def _rd(u): return M.pchip(_U, _RD, np.clip(u, _U[0], _U[-1]))
def _yks(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def _sek(a, b, k): return a + (b - a) * k


# ---------- liikkeen tilat ----------

def istuu(paikka, suunta=0.0, paa=None, silma=None):
    """Istuu orrella. paa(t) -> (kierto, nyökkäys, kallistus)."""
    p = np.asarray(paikka, float)

    def tila(t):
        h = math.sin(t * 1.9)                                                         # hengitys
        return dict(paikka=p, suunta=suunta, nousu=ISTUMA + .010 * h, kallistus=0.0, levitys=0.0, isku=0.0, laajuus=0.0, paa=paa(t) if paa else (0.0, 0.0, 0.0), silma=silma(t) if silma else rapaytys(t), jalat=1.0, pyrsto=0.0)
    return tila


def rapaytys(t, vali=4.7):
    """Hidas räpäytys silloin tällöin: 0 = auki, 1 = kiinni."""
    x = (t % vali) - vali * .62
    return float(S_(x, 0, .10) * (1 - S_(x, .16, .34)))


def lentaa(rata, t0, t1, lahto=None, lasku=None, paa=None, taajuus=2.5, iskuja=4, liuku=1.7, suunta_alku=None, suunta_loppu=None, liukuu=None):
    """Lento rataa pitkin: suunta, kaarteen kallistus, siiveniskut ja liu'ut lasketaan radasta. lahto = hetki, jolloin kynnet irtoavat, lasku = hetki, jolloin ne tarttuvat (sitä ennen ja sen jälkeen istuu radan pisteessä). liukuu(t) -> 0..1 pakottaa liu'un."""
    dt = 1 / 48
    t = np.arange(t0 - .6, t1 + .6 + dt, dt)
    q = np.clip(t, -1e9 if lahto is None else lahto, 1e9 if lasku is None else lasku)
    P = np.array([rata(x) for x in q], float)
    v = M.gauss(np.gradient(P, dt, axis=0), .09 / dt)
    vh = np.hypot(v[:, 0], v[:, 1])
    ok = np.flatnonzero(vh > .5)
    if not len(ok):
        raise ValueError("lentaa: rata ei liiku, käytä istuu()")
    a = np.unwrap(np.arctan2(v[ok, 0], -v[ok, 1]))
    a = np.interp(np.arange(len(t)), ok, a)
    kiinni = np.zeros(len(t))                                                         # 1 = istuu
    if lahto is not None:
        kiinni = np.maximum(kiinni, 1 - S_(t, lahto - .10, lahto + .42))
        if suunta_alku is not None:
            e = a[ok[0]] - suunta_alku
            a = a - round(e / (2 * math.pi)) * 2 * math.pi
            a = _sek(suunta_alku, a, S_(t, lahto - .25, lahto + .35))
    if lasku is not None:
        kiinni = np.maximum(kiinni, S_(t, lasku - .55, lasku + .10))
        if suunta_loppu is not None:
            e = a[ok[-1]] - suunta_loppu
            a = a - round(e / (2 * math.pi)) * 2 * math.pi
            a = _sek(a, suunta_loppu, S_(t, lasku - .45, lasku + .25))
    a = M.gauss(a, .07 / dt)
    ka = np.clip(np.arctan(M.gauss(np.gradient(a, dt), .10 / dt) * vh / 9.81), -.85, .85) * (1 - kiinni)
    vz = v[:, 2] / np.maximum(np.linalg.norm(v, axis=1), 1.0)
    # iskujen voimakkuus: lähtö ja lasku räpytellen, muuten iskujakso ja pitkä liuku
    jak = iskuja / taajuus + liuku
    x = (t - (t0 if lahto is None else lahto)) % jak
    am = 1 - S_(x, iskuja / taajuus - .10, iskuja / taajuus + .15) * (1 - S_(x, jak - .22, jak))
    am = np.maximum(am, .95 * S_(vz, .10, .35))
    if liukuu is not None:
        am = am * (1 - np.array([float(liukuu(y)) for y in t]))
    lev = np.ones(len(t))
    if lahto is not None:
        am = np.maximum(am, 1.15 * (1 - S_(t, lahto + .7, lahto + 1.3))) * S_(t, lahto - .16, lahto + .04)
        lev *= S_(t, lahto - .34, lahto + .02)
    if lasku is not None:
        am = np.maximum(am, 1.05 * S_(t, lasku - .95, lasku - .55)) * (1 - S_(t, lasku - .02, lasku + .16))
        lev *= 1 - S_(t, lasku + .08, lasku + .62)
    alku = t0 if lahto is None else lahto
    vaihe = (t - alku) * taajuus
    nou = _sek(.10 + .55 * vz, ISTUMA, kiinni)
    jal = np.zeros(len(t))
    if lahto is not None:
        jal = np.maximum(jal, 1 - S_(t, lahto + .05, lahto + .6))
    if lasku is not None:
        jal = np.maximum(jal, S_(t, lasku - .75, lasku - .15))
    pyr = np.clip(.30 + .5 * np.abs(ka) + .55 * kiinni * lev, 0, 1) * lev
    heave = -.020 * am * np.cos(2 * math.pi * vaihe) * (1 - kiinni)
    sar = dict(suunta=a, nousu=nou, kallistus=ka, levitys=lev, laajuus=am, jalat=jal, pyrsto=pyr, vaihe=vaihe, hv=heave)

    def tila(tt):
        d = {k: float(np.interp(tt, t, y)) for k, y in sar.items()}
        p = np.asarray(rata(min(max(tt, -1e9 if lahto is None else lahto), 1e9 if lasku is None else lasku)), float) + [0, 0, d.pop("hv")]
        d["isku"] = d.pop("vaihe") % 1.0
        return dict(d, paikka=p, paa=paa(tt) if paa else (0.0, 0.0, 0.0), silma=0.0)
    return tila


# ---------- höyhen ----------

def m_hoyhen():
    """Höyhen: haituvat vinossa ruotoon nähden, reuna rispaantuu, juovat ja viirut. Väri pisteistä."""
    m, s, ul = uusi("Pollon hoyhen")
    F = lambda n: s.attr(n, "Fac")
    v, hs, w, L, sat = s.attr("vari"), F("hs"), F("hw"), F("pit"), F("sat")
    aw = s.m("ABSOLUTE", w)
    c = s.m("SUBTRACT", s.m("MULTIPLY", hs, L), s.m("MULTIPLY", aw, F("lev")))        # haituvan suunta, metrejä
    puoli = s.m("MULTIPLY", s.m("SIGN", w), 7.0)
    hv = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", c, 900.0), "Y": s.m("ADD", s.m("MULTIPLY", sat, 91.0), puoli), "Z": s.m("MULTIPLY", aw, 1.2)})
    ha = s.kohina(hv, 1.0, 3, .6)
    ti = s.kohina(s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", c, 260.0), "Y": s.m("ADD", s.m("MULTIPLY", sat, 47.0), puoli)}), 1.0, 2, .5)
    reuna = s.m("MINIMUM", s.m("SUBTRACT", 1, aw), s.m("MULTIPLY", s.m("SUBTRACT", 1, hs), 2.4))
    fr = F("fr")
    al = s.ala(s.m("SUBTRACT", reuna, s.m("MULTIPLY", fr, s.m("ADD", s.m("MULTIPLY", s.ala(ha, .30, .70), .7), s.m("MULTIPLY", s.ala(ti, .35, .65), .45)))), -.02, .06)
    # kuviot: poikkijuovat (ra) ja tumma keskiviiru (vi)
    P2 = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", s.m("MULTIPLY", hs, L), 60.0), "Y": s.m("MULTIPLY", w, .7), "Z": s.m("MULTIPLY", sat, 63.0)})
    vaa = s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P2, 1.0, 4, .65), .5), 3.4)
    juo = s.m("SINE", s.m("ADD", s.m("ADD", s.m("MULTIPLY", s.m("MULTIPLY", hs, L), F("tih")), s.m("MULTIPLY", aw, -.8)), s.m("ADD", vaa, s.m("MULTIPLY", sat, 2.0))))
    v = s.vari(s.m("MULTIPLY", F("ra"), s.ala(juo, -.25, .55)), v, s.v("MULTIPLY", v, (.30, .27, .25)))
    vii = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(s.m("ADD", aw, s.m("MULTIPLY", s.m("SUBTRACT", ha, .5), .5)), .10, .48)), s.ala(hs, .15, .5))
    v = s.vari(s.m("MULTIPLY", F("vi"), vii), v, (.050, .040, .034))
    v = s.vari(s.m("MULTIPLY", s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(aw, .015, .05)), s.ala(L, .07, .12)), .6), v, (.10, .075, .055))      # ruoto
    v = s.v("SCALE", v, sk=s.m("ADD", .68, s.m("MULTIPLY", ha, .64)))
    nor = s.kuoppa(ha, .35, .0012)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .82, "Specular IOR Level": .16, "Sheen Weight": .12, "Sheen Roughness": .5, "Sheen Tint": (.95, .92, .88, 1), "Normal": nor})
    x = s.n("ShaderNodeMixShader", {0: F("lap"), 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": s.v("MULTIPLY", v, (1.5, 1.3, 1.1))})})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: al, 1: s.n("ShaderNodeBsdfTransparent"), 2: x}).outputs[0], ul.inputs[0])
    return m


def m_silma():
    """Silmä: kirkkaankeltainen värikalvo, musta terä, märkä pinta. Säätö: hohto (pimeän himmeä keltainen piste)."""
    m, s, ul = uusi("Pollon silma")
    k, el = s.attr("ak", "Fac"), s.attr("el")
    sy = s.kohina(s.v("MULTIPLY", el, (1, 1, 1)), 7.0, 3, .6)
    ir = s.vari(s.ala(k, .42, .95), (.92, .56, .020), (.98, .70, .045))
    ir = s.v("SCALE", ir, sk=s.m("ADD", .72, s.m("MULTIPLY", sy, .5)))
    v = s.vari(s.ala(k, .375, .400), (.002, .002, .002), ir)
    v = s.vari(s.ala(k, .92, 1.06), v, (.010, .008, .006))
    kel = s.m("MULTIPLY", s.ala(k, .375, .400), s.m("SUBTRACT", 1, s.ala(k, .92, 1.02)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .28, "Specular IOR Level": .5, "Coat Weight": 1.0, "Coat Roughness": .075, "Coat IOR": 1.45, "Emission Color": (1.0, .62, .06, 1), "Emission Strength": s.m("MULTIPLY", kel, s.arvo("hohto", 0.0))})
    # valonlähteen kiilto: peilisuunta osuu lampun suuntaan (oikea heijastus olisi alle kuvapisteen kokoinen ja katoaisi kohinanpoistossa)
    ge = s.n("ShaderNodeNewGeometry")
    la = s.n("ShaderNodeCombineXYZ", {"X": s.arvo("lx"), "Y": s.arvo("ly"), "Z": s.arvo("lz")})
    he = s.v("REFLECT", s.v("SCALE", ge.outputs["Incoming"], sk=-1.0), ge.outputs["Normal"])
    os_ = s.v("DOT_PRODUCT", he, s.v("NORMALIZE", s.v("SUBTRACT", la, ge.outputs["Position"])))
    ki = s.n("ShaderNodeEmission", {"Color": (1.0, .93, .82), "Strength": s.m("MULTIPLY", s.ala(os_, math.cos(.21), math.cos(.13)), s.arvo("kiilto", 0.0))})
    s.t.links.new(s.n("ShaderNodeAddShader", {0: b, 1: ki}).outputs[0], ul.inputs[0])
    return m


def m_sarvi():
    m, s, ul = uusi("Pollon nokka")
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.attr("vari"), "Roughness": s.attr("kar", "Fac"), "Specular IOR Level": .4})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _ruudukko(ns, nw):
    """Kortin pisteet (s, w) ja neliöt."""
    s, w = np.meshgrid(np.linspace(0, 1, ns), np.linspace(-1, 1, nw), indexing="ij")
    a = np.arange(ns * nw).reshape(ns, nw)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    return s.ravel(), w.ravel(), F


def _muoto(s, tyvi=.45, karki=.72):
    """Höyhenen leveys: tyvestä levenee, kärki pyöristyy."""
    u = np.clip((s - karki) / (1 - karki), 0, 1)
    return (tyvi + (1 - tyvi) * S_(s, 0, .40)) * np.sqrt(np.maximum(1 - u ** 2.2, .0016))


class _Joukko:
    """Kerää höyhenkortit ja kiinteät pinnat ryhmittäin yhteen verkkoon."""
    def __init__(self):
        self.P, self.F, self.A, self.n, self.r = [], [], [], 0, {}

    def lisaa(self, ryhma, P, F, **a):
        n = len(P)
        d = dict(vari=(.1, .1, .1), hs=0.0, hw=0.0, pit=.05, lev=.02, sat=0.0, ra=0.0, vi=0.0, fr=0.0, tih=300.0, lap=0.0)
        d.update(a)
        self.A.append({k: np.broadcast_to(np.asarray(v, float), (n, 3) if k == "vari" else (n,)).astype(np.float32) for k, v in d.items()})
        self.P.append(np.asarray(P, float)); self.F.append(np.asarray(F) + self.n)
        self.r.setdefault(ryhma, []).append((self.n, self.n + n))
        self.n += n

    def kortit(self, ryhma, P, D, Nn, L, W, r, vari, ns=4, nw=3, nosto=.2, kaarre=.25, kupu=.10, **a):
        """P juuret, D suunnat, Nn normaalit, L pituudet, W puolileveydet. vari: (n, 3) tai fn(pisteet) -> (n, 3)."""
        s, w, F = _ruudukko(ns, nw)
        n = len(P)
        D = _yks(D - Nn * (D * Nn).sum(-1, keepdims=True))
        si = np.cross(D, Nn)
        L, W, no = (np.broadcast_to(np.asarray(x, float), (n,))[:, None] for x in (L, W, nosto))
        V = P[:, None] + D[:, None] * (L * s * np.cos(no))[..., None] + Nn[:, None] * (L * (s * np.sin(no) - kaarre * no * 2 * s ** 2) - kupu * W * w ** 2 * 2)[..., None] + si[:, None] * (W * w * _muoto(s))[..., None]
        V = V.reshape(-1, 3)
        k = len(s)
        c = vari(V) if callable(vari) else np.repeat(np.broadcast_to(vari, (n, 3)), k, 0)
        sat = np.repeat(r.random(n), k)
        c = c * (.80 + .40 * sat)[:, None]
        a = {q: (np.repeat(x, k) if np.ndim(x) and len(x) == n else x) for q, x in a.items()}
        self.lisaa(ryhma, V, (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4), vari=c, hs=np.tile(s, n), hw=np.tile(w, n), pit=np.repeat(L[:, 0], k), lev=np.repeat(W[:, 0], k), sat=sat, **{**dict(fr=.55, lap=.16), **a})

    def indeksi(self, ryhma):
        return np.concatenate([np.arange(a, b) for a, b in self.r[ryhma]])


# ---------- naama ----------

def _naaman_syvyys(x, z):
    """Naamakiekon pinta: kaksi matalaa kuppia silmien ympärillä ja harjanne keskellä."""
    ro = np.hypot(x / .101, (z + .001) / .099)
    re = np.hypot(np.abs(x) - SILMA[0], z - SILMA[2])
    y = .071 - .034 * ro ** 3 - .013 * np.exp(-(re / .026) ** 2) + .009 * np.exp(-(x / .011) ** 2) * S_(z, -.055, -.010) * (1 - S_(z, .010, .055))
    return y, ro, re


def _naaman_vari(V):
    x, z = V[:, 0], V[:, 2]
    _, ro, re = _naaman_syvyys(x, z)
    ax = np.abs(x)
    n = len(V)
    c = np.tile(np.array([.36, .335, .315]), (n, 1))
    kul = np.arctan2(z - SILMA[2], ax - SILMA[0])
    aalto = re + .0010 * np.sin(kul * 7) + .0006 * np.sin(kul * 17 + 1)
    ren = np.clip(np.cos(2 * np.pi * (aalto - .0205) / .0098) * 1.5 - .15, 0, 1) * S_(re, .015, .020) * (1 - .35 * S_(re, .05, .08))
    c = _sek(c, np.array([.052, .042, .036]), ren[:, None] * .90)
    med = S_(-np.cos(kul), .05, .65)                                                 # silmän sisäpuoli
    kaari = np.exp(-((re - .0200) / .0052) ** 2) * med
    c = _sek(c, np.array([.80, .77, .72]), np.clip(kaari * 1.5, 0, 1)[:, None])
    c = _sek(c, np.array([.030, .024, .020]), ((1 - S_(re, .0125, .0160)) * .9)[:, None])
    keski = np.exp(-(x / .0045) ** 2) * S_(z, .006, .018) * (1 - S_(z, .045, .07))
    c = _sek(c, np.array([.12, .095, .08]), (keski * .8)[:, None])
    parta = (1 - S_(ax, .008, .0135)) * (1 - S_(z, -.040, -.030)) * S_(z, -.074, -.064)
    c = _sek(c, np.array([.012, .010, .009]), parta[:, None])
    vk = np.abs(z - (-.052 - .62 * (ax - .014)))                                       # valkoiset viikset leuan alla
    vii = (1 - S_(vk, .004, .010)) * S_(ax, .012, .017) * (1 - S_(ax, .040, .056))
    c = _sek(c, np.array([.78, .75, .70]), vii[:, None])
    c = _sek(c, np.array([.060, .046, .038]), (S_(ro, .90, .985) * .9)[:, None])
    return c


def _paan_pinta(d):
    """Pään pinta suuntaan d: ellipsoidi, jonka etupuoli on naamakiekon tasalla."""
    d = _yks(d)
    P = d * np.array([.108, .098, .106])
    y, ro, _ = _naaman_syvyys(P[..., 0], P[..., 2])
    P[..., 1] = np.where((P[..., 1] > 0) & (ro < 1.05), np.minimum(P[..., 1], y - .002), P[..., 1])
    return P


# ---------- pöllö ----------

class Pollo:
    """Lapinpöllö. tila(t) -> dict(paikka, suunta, nousu, kallistus, levitys, isku, laajuus, paa, silma[, jalat, pyrsto]). hohto = pimeässä hehkuvat silmät (0 = pois). kiilto = valonlähteen paikka (piste tai fn(t)), joka heijastuu silmistä."""
    def __init__(self, o, tila, nimi="Pollo", siemen=7, hohto=0.0, koko=1.0, tiheys=1.0, kiilto=None, kiillon_voima=22.0, jalkavali=.030):
        self.kiilto, self.kv, self.jv = kiilto, kiillon_voima, jalkavali                  # jalkaväli: tolpan päässä jalat ovat lähellä toisiaan
        self.o, self.tila, self.koko, self.r = o, tila, koko, np.random.default_rng(siemen)
        self.j = _Joukko()
        self._keho(tiheys); self._paa(tiheys); self._siivet(); self._pyrsto(); self._jalat()
        J_ = self.j
        self.rest = np.vstack(J_.P)
        at = {k: np.concatenate([a[k] for a in J_.A]) for k in J_.A[0]}
        self.ix = {k: J_.indeksi(k) for k in J_.r}
        F = np.vstack(J_.F)
        self._silmat(nimi); self._nokka(nimi)
        self.ob = Q.verkko(nimi, self.rest, F, m_hoyhen(), at, silea=True)
        self.osat = [self.ob, self.obs, self.obn]
        for ob in self.osat:
            ob.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")                # Cycles tekee tästä liike-epäterävyyden
        self.kolmioita = 2 * sum(len(ob.data.polygons) for ob in self.osat)
        self.ms.node_tree.nodes["hohto"].outputs[0].default_value = hohto
        assert self.kolmioita < 400000, self.kolmioita
        o.joka(self.paivita)
        self.paivita(o.t0, 0)

    def hohda(self, x):
        """Silmien himmeä keltainen hehku pimeässä."""
        self.ms.node_tree.nodes["hohto"].outputs[0].default_value = x

    # ----- rakenne -----

    def _keho(self, ti):
        J_, r = self.j, self.r
        u = np.linspace(-.068, .378, 40)
        f = np.linspace(0, 2 * np.pi, 36, endpoint=False)
        U, Fi = np.meshgrid(u, f, indexing="ij")
        V = np.stack([_rx(U) * np.sin(Fi), U, _rd(U) * np.cos(Fi)], -1).reshape(-1, 3)
        a = np.arange(40 * 36).reshape(40, 36)
        b = np.roll(a, -1, 1)
        J_.lisaa("keho", V * [.97, 1, .97], np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4), vari=(.10, .085, .072))
        # höyhenet tiheinä riveinä: jokainen pyrstöön päin
        P, D, Nn, sel = [], [], [], []
        for k, uu in enumerate(np.arange(-.058, .352, .0100 / math.sqrt(ti))):
            ke = 2 * np.pi * .5 * (_rx(uu) + _rd(uu))
            n = max(8, int(ke / .0115 * math.sqrt(ti)))
            fi = (np.arange(n) + .5 * (k % 2)) / n * 2 * np.pi + r.normal(0, .035, n)
            q = uu + r.normal(0, .0028, n)
            p = np.stack([_rx(q) * np.sin(fi), q, _rd(q) * np.cos(fi)], -1)
            e = .004
            tu = np.stack([(_rx(q + e) - _rx(q - e)) / (2 * e) * np.sin(fi), np.ones(n), (_rd(q + e) - _rd(q - e)) / (2 * e) * np.cos(fi)], -1)
            tf = np.stack([_rx(q) * np.cos(fi), np.zeros(n), -_rd(q) * np.sin(fi)], -1)
            nn = _yks(np.cross(tu, tf)); nn *= np.sign((nn * p * [1, 0, 1]).sum(-1, keepdims=True) + 1e-9)
            P.append(p); Nn.append(nn); D.append(-_yks(tu) + _yks(tf) * r.normal(0, .16, n)[:, None]); sel.append(np.cos(fi))
        P, D, Nn, sel = np.vstack(P), np.vstack(D), np.vstack(Nn), np.concatenate(sel)
        n = len(P)
        vat = S_(-sel, -.15, .45)                                                    # 1 = rinta ja vatsa
        c = _sek(np.array([.150, .125, .106]), np.array([.40, .365, .325]), vat[:, None])
        c = c * r.uniform(.72, 1.28, n)[:, None]
        vaal = (r.random(n) < .16 * (1 - vat))[:, None]
        c = np.where(vaal, np.array([.34, .31, .28]), c)
        pi = _sek(.040, .052, vat) * r.uniform(.85, 1.2, n) * _sek(1.0, .8, S_(P[:, 1], .26, .33))
        J_.kortit("keho", P - Nn * .002, D, Nn, pi, pi * .27, r, c, 5, 3, nosto=.17 + .05 * vat + r.normal(0, .03, n), kaarre=.30, vi=_sek(.35, .85, vat) * (r.random(n) < .75), ra=_sek(.62, .38, vat), tih=520.0, fr=.80)

        ju = [V[:, 1], np.repeat(P[:, 1], 15)]                                           # joka pisteen höyhenen juuri kehon akselilla, niskan kiertoa varten
        # untuva: ohuet haituvat pehmentävät ääriviivan
        i = r.choice(n, int(7000 * ti), p=(lambda x: x / x.sum())(_sek(.5, 1.2, vat) * (1.02 - S_(P[:, 1], .24, .31))))
        J_.kortit("keho", P[i] + r.normal(0, .004, (len(i), 3)), D[i] + r.normal(0, .28, (len(i), 3)), Nn[i], pi[i] * r.uniform(.5, .9, len(i)), .00015, r, c[i], 4, 2, nosto=.30 + r.normal(0, .10, len(i)), kaarre=.45, fr=0.0, lap=.3)
        self.juuri = np.concatenate([*ju, np.repeat(P[i, 1], 8)])

    def _niska(self, kierto):
        """Keho, kun pää on kääntynyt kierto rad: pöllön kaula on höyhenpuvun sisällä, joten höyhenet liukuvat kehon pintaa pitkin mukana, täysi kierto pään tasalla ja nolla hartioissa. Jokainen höyhen kiertyy kokonaisena juurensa mukana ja kallistuu hieman kierteen suuntaan. Kun pää on suorassa, keho on täsmälleen ennallaan."""
        V = self.rest[self.ix["keho"]]
        if abs(kierto) < 1e-6:
            return V
        u, a, b = self.juuri, .19, .335
        x = np.clip((u - a) / (b - a), 0, 1)
        vino = np.clip(kierto * 6 * x * (1 - x) / (b - a) * .5, -5.0, 5.0)                # rad metrillä: kallistus enintään noin 27 astetta, ettei höyhen veny
        k = kierto * x * x * (3 - 2 * x) + vino * (V[:, 1] - u)
        s, c, rx, rd = np.sin(k), np.cos(k), np.maximum(_rx(u), .01), np.maximum(_rd(u), .01)
        p, q = V[:, 0] / rx, V[:, 2] / rd
        t = 1 + .09 * min(abs(kierto) / .9, 1.0) * (1 - .75 * float(S_(abs(kierto), .9, 1.7))) * S_(u, .235, .315)                     # kääntyneen kaulan höyhenet pöyhistyvät naamakehän alle, joten pään reuna ei jää irti kehosta
        return np.stack([(p * c - q * s) * rx * t, V[:, 1], (q * c + p * s) * rd * t], 1)

    def _paa(self, ti):
        J_, r = self.j, self.r
        th, ph = np.meshgrid(np.linspace(0, np.pi, 40), np.linspace(0, 2 * np.pi, 64, endpoint=False), indexing="ij")
        P = _paan_pinta(np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3))
        a = np.arange(40 * 64).reshape(40, 64)
        b = np.roll(a, -1, 1)
        J_.lisaa("paa", P, np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4), vari=np.where((P[:, 1:2] > .03), .9, 1) * np.array([.10, .085, .072]))
        # pää ilman naamaa
        n = int(3300 * ti)
        i = np.arange(n) + .5
        z = 1 - 2 * i / n
        k = np.pi * (1 + 5 ** .5) * i
        d = np.stack([np.sqrt(1 - z * z) * np.cos(k), np.sqrt(1 - z * z) * np.sin(k), z], 1) + r.normal(0, .02, (n, 3))
        P = _yks(d) * np.array([.108, .098, .106])
        ro = _naaman_syvyys(P[:, 0], P[:, 2])[1]
        P = P[~((P[:, 1] > .030) & (ro < .985))]
        n = len(P)
        Nn = _yks(P / np.array([.108, .098, .106]) ** 2)
        taka = np.array([0, -1.0, 0]) + np.array([0, 0, -.9]) * S_(-P[:, 1], -.06, .07)[:, None] + r.normal(0, .10, (n, 3))
        c = np.array([.165, .140, .120]) * r.uniform(.75, 1.3, n)[:, None]
        c = np.where((r.random(n) < .22)[:, None], np.array([.34, .31, .28]), c)
        pi = .026 * r.uniform(.85, 1.2, n) * _sek(.75, 1.75, S_(-P[:, 1], -.02, .07))
        J_.kortit("paa", P - Nn * .002, taka, Nn, pi, pi * .27, r, c, 4, 3, nosto=_sek(.05, .20, S_(-P[:, 1], -.035, .02)) + r.normal(0, .03, n), kaarre=.30, ra=.75, vi=.25, tih=780.0, fr=.70)
        i = r.integers(0, n, int(4500 * ti))
        J_.kortit("paa", P[i] + r.normal(0, .003, (len(i), 3)), taka[i] + r.normal(0, .3, (len(i), 3)), Nn[i], pi[i] * r.uniform(.7, 1.1, len(i)), .00020, r, c[i] * 1.2, 4, 2, nosto=_sek(.15, .50, S_(-P[i, 1], -.035, .03)) + r.normal(0, .10, len(i)), kaarre=.45, fr=0.0, lap=.3)
        # naama: pieniä säteittäisiä höyheniä silmistä ulospäin
        n = int(9000 * ti)
        q = r.uniform(-1, 1, (n * 2, 2)) * [.104, .102]
        y, ro, re = _naaman_syvyys(q[:, 0], q[:, 1] - .001)
        q = q[(ro < 1.01) & (re > .0128) & ~((np.abs(q[:, 0]) < .0085) & (q[:, 1] - .001 < -.006) & (q[:, 1] - .001 > -.050))][:n]       # nokka jää näkyviin
        x, z = q[:, 0], q[:, 1] - .001
        q = self._naamasta(x, z, r)
        J_.kortit("paa", q[0], q[1], q[2], q[3], q[3] * .17, r, _naaman_vari, 4, 3, nosto=.16 + r.normal(0, .04, len(x)), kaarre=.10, fr=.75, lap=.08)
        i = r.integers(0, len(x), int(5000 * ti))
        J_.kortit("paa", q[0][i], q[1][i] + r.normal(0, .15, (len(i), 3)), q[2][i], q[3][i] * r.uniform(.8, 1.4, len(i)), .00018, r, _naaman_vari, 4, 2, nosto=.34 + r.normal(0, .08, len(i)), kaarre=.2, fr=0.0, lap=.2)
        # kehä: jäykät kaartuvat höyhenet naaman reunalla
        for sa, va, L in ((.94, (.12, .098, .082), .014), (.965, (.085, .068, .056), .015), (.985, (.11, .09, .076), .016)):
            k = r.uniform(0, 2 * np.pi, 330)
            sa = np.minimum(sa + r.normal(0, .012, 330), 1.035)
            x, z = .101 * sa * np.cos(k), -.001 + .099 * sa * np.sin(k)
            y = .098 * np.sqrt(np.maximum(1 - (x / .108) ** 2 - (z / .106) ** 2, 0)) 
            y = np.maximum(np.where(sa > 1, y, np.minimum(y + .02, _naaman_syvyys(x, z)[0])), .010 + .02 * (1.07 - sa) / .085)
            P = np.stack([x, y - .003, z], 1)
            ul = np.stack([np.cos(k), np.full(330, -.7 - 1.6 * S_(va[0], .09, .2)), np.sin(k)], 1)
            J_.kortit("paa", P, ul, _yks(np.stack([.55 * np.cos(k), np.ones(330), .55 * np.sin(k)], 1)), L * r.uniform(.75, 1.2, 330), .0036, r, np.array(va), 4, 3, nosto=.05 + r.normal(0, .04, 330), kaarre=.6, fr=.70, ra=.3, tih=700.0)

    @staticmethod
    def _naamasta(x, z, r):
        e = .001
        y, ro, re = _naaman_syvyys(x, z)
        gx = (_naaman_syvyys(x + e, z)[0] - _naaman_syvyys(x - e, z)[0]) / (2 * e)
        gz = (_naaman_syvyys(x, z + e)[0] - _naaman_syvyys(x, z - e)[0]) / (2 * e)
        Nn = _yks(np.stack([-gx, np.ones(len(x)), -gz], 1))
        s = np.where(x >= 0, 1.0, -1.0)
        dx, dz = x - s * SILMA[0], z - SILMA[2]
        ala = S_(-z, .036, .05) * (1 - S_(np.abs(x), .010, .03))                       # nokan alla parta roikkuu
        D = _yks(np.stack([dx, np.zeros(len(x)), dz], 1)) * (1 - ala[:, None]) + np.array([0, .2, -1.0]) * ala[:, None] + r.normal(0, .07, (len(x), 3))
        L = _sek(.0085, .0165, S_(re, .015, .070)) * r.uniform(.85, 1.2, len(x))
        return np.stack([x, y - .001, z], 1), D, Nn, L

    def _siivet(self):
        """Sulat ja peitinhöyhenet siiven tasossa: jokaisella paikka q siiven etureunalla (0 olka, .5 ranne, 1 kärki). Molemmat siivet samasta rakenteesta."""
        r, J_ = self.r, self.j
        rivit, vv = [], []                                                             # q, L, W, siirto etureunasta, korkeus tyvessä ja kärjessä, järjestys taitettuna, terävyys, vino, kulmalisä

        def sulka(q, L, W, off, h0, h1, ker, ter=0.0, vino=0.0, **c):
            rivit.append((q, L, W, off, h0, h1, ker, ter, vino)); vv.append(c)
        tumma, vaalea = np.array([.150, .122, .102]), np.array([.36, .325, .285])
        for i, q in enumerate(np.linspace(.03, .46, 17)):                              # hartia- ja kyynärsulat
            sulka(q, _sek(.165, .195, S_(q, 0, .2)), .029, .030, .003, .000, 1.0 - i / 27, 0, .18, vari=tumma * 1.15, ra=.80, tih=190.0, vi=0.0, fr=.16)
        KS = [.205, .220, .238, .256, .272, .284, .288, .280, .258, .215]
        for i, q in enumerate(np.linspace(.50, 1.0, 10)):                             # käsisulat, uloimmat kapenevat sormiksi
            sulka(q, KS[i], .027 if i < 5 else .025, .022, .003, .000, .37 - i / 27, .0 if i < 4 else .52, .30, vari=tumma * 1.1, ra=.85, tih=170.0, vi=0.0, fr=.13)
        for ylos, rv in ((1, ((.034, .088, .0165, .010, .0035, 32), (.022, .062, .0145, .0125, .007, 38), (.013, .046, .0130, .0135, .010, 44), (.004, .036, .0115, .0125, .012, 50), (-.004, .028, .0100, .008, .0115, 54))),
                         (-1, ((.036, .092, .0175, .009, .003, 30), (.022, .062, .0150, .011, .006, 36), (.008, .044, .0125, .0110, .009, 44), (-.003, .030, .0105, .006, .010, 50)))):
            for ri, (off, L, W, h0, h1, n) in enumerate(rv):
                for q in np.linspace(.0, 1.0, n):
                    q_ = np.clip(q + r.normal(0, .006), 0, 1)
                    k = (1 - .30 * S_(q_, .55, 1.0)) * r.uniform(.92, 1.1)
                    va = (tumma * r.uniform(.75, 1.25) if r.random() > .20 else vaalea) if ylos > 0 else vaalea * r.uniform(.85, 1.15)
                    sulka(q_, L * k, W * k, off * (1 - .35 * S_(q_, .6, 1)), ylos * h0, ylos * h1, (1.25 + ri * .14) if ylos > 0 else -.15 - .05 * ri, 0, 0, vari=va, ra=.62 if ylos > 0 else .30, tih=330.0, vi=.30 if ylos > 0 else .15, fr=.55)
        R = np.array(rivit)
        s, w, F = _ruudukko(10, 5)
        n, k = len(R), len(s)
        W_ = lambda a: np.repeat(a, k)
        q, L, W, off, h0, h1, ker, ter, vino = (W_(R[:, i]) for i in range(9))
        ss, ww = np.tile(s, n), np.tile(w, n)
        lev = W * _muoto(ss, .40, .80) * (1 - ter * S_(ss, .38, .62) * np.where(ww > 0, .55, .75))
        x = ww * lev - vino * lev * 1.0                                                # ulkohöyty kapeampi kuin sisähöyty
        self.w = dict(q=q, s=ss * L, x=x, off=off, h=_sek(h0, h1, S_(ss, 0, .75)) + .10 * x, ker=ker, kar=ss)
        sat = r.random(n)
        for p in ("vas", "oik"):
            at = {a: W_(np.array([v[a] for v in vv])) for a in ("ra", "tih", "vi", "fr")}
            J_.lisaa(p, np.zeros((n * k, 3)), (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4), vari=np.repeat(np.array([v["vari"] for v in vv]) * (.88 + .24 * sat[:, None]), k, 0) * _sek(1.25, .85, ss)[:, None], hs=ss, hw=ww, pit=L, lev=W, sat=W_(sat), lap=.22, **at)
        # siiven etureuna: ohut siipiprofiili luiden ympärillä
        m = 40
        pr = np.array([(.060, .0035), (.035, .0085), (.014, .0110), (.000, .0075), (-.0055, .0), (.000, -.0070), (.014, -.0095), (.035, -.0070), (.060, -.0025)])
        Qq, K = np.meshgrid(np.linspace(0, 1, m), np.arange(len(pr)), indexing="ij")
        a = np.arange(m * len(pr)).reshape(m, len(pr))
        F2 = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        kap = 1 - .55 * S_(Qq.ravel(), .5, 1)
        self.wi = dict(q=Qq.ravel(), s=np.zeros(Qq.size), x=np.zeros(Qq.size), off=pr[K.ravel(), 0] * kap, h=pr[K.ravel(), 1] * kap, ker=np.zeros(Qq.size) + .1, kar=np.zeros(Qq.size))
        for p in ("vas_i", "oik_i"):
            J_.lisaa(p, np.zeros((Qq.size, 3)), F2, vari=(.115, .095, .080))
        self.wk = {a: np.concatenate([self.w[a], self.wi[a]]) for a in self.w}

    def _siipi(self, lev, isku, laaj):
        """Siiven pisteet kehon akselistossa (vasen siipi; oikea on peilikuva)."""
        w = self.wk
        vf = 2 * math.pi * isku
        alas, ylo = max(0.0, math.sin(vf)), max(0.0, -math.sin(vf))                       # iskussa siipi suorana, nostossa ranne koukistuu
        e = lev * (1 - .20 * ylo * laaj)
        q, G = w["q"], math.radians
        sw_a, sw_l = _sek(G(76), G(4) + G(10) * ylo * laaj, e), _sek(.032, .275, e ** .9)
        wh_a, wh_l = _sek(G(-96), G(-7) - G(28) * ylo * laaj, e), _sek(.080, .098, e)
        d1 = np.array([math.cos(sw_a), math.sin(sw_a)]) * sw_l
        d2 = np.array([math.cos(wh_a), math.sin(wh_a)]) * wh_l
        k1, k2 = np.clip(q / .5, 0, 1), np.clip((q - .5) / .5, 0, 1)
        a = d1[0] * k1 + d2[0] * k2
        b = d1[1] * k1 + d2[1] * k2 + .010 * e * np.sin(np.pi * k1) * (k2 <= 0)
        thl = np.interp(q, [0, .25, .46, .60, .75, .88, 1.0], np.radians([-110, -95, -87, -72, -50, -30, -13]) - G(16) * ylo * laaj * np.array([0, 0, .2, .5, .8, 1, 1]))
        ths = np.radians(_sek(-93.0, -87.0, q))
        th = _sek(ths, thl, e)
        a = a + _sek(-.060, .014, q) * (1 - e)
        co, si = np.cos(th), np.sin(th)
        m = w["off"] + w["s"] * (1 - .16 * S_(q, .55, .9) * (1 - e))
        A, B = a + co * m - si * w["x"], b + si * m + co * w["x"]
        H = w["h"] * _sek(.45, 1, lev)
        # levällään: siipi taipuu olasta ja ranteesta, kärjet antavat periksi ilman painolle
        r1 = _sek(G(-62), G(6) + G(38) * laaj * math.cos(vf), lev)
        r2 = r1 - _sek(0, G(9), lev) + G(30) * laaj * math.cos(vf - 1.05) * lev - G(16) * laaj * math.cos(vf) * lev
        aw = d1[0]
        g = np.linspace(0, .85, 90)
        rr = r1 + (r2 - r1) * S_(g, aw - .09, aw + .12)
        X, Z = (np.concatenate([[0], np.cumsum((np.diff(g)) * (f(rr)[1:] + f(rr)[:-1]) / 2)]) for f in (np.cos, np.sin))
        ag = np.maximum(A, 0)
        ra = np.interp(ag, g, rr)
        x = np.interp(ag, g, X) + np.minimum(A, 0) * math.cos(r1)
        z = np.interp(ag, g, Z) + np.minimum(A, 0) * math.sin(r1)
        ulk = S_(ag, .20, .62)
        nn = H + .06 * B - .55 * np.minimum(B, 0) ** 2 + lev * w["kar"] ** 2 * ulk * (.030 + .055 * alas * laaj - .030 * ylo * laaj) - .42 * math.sin(vf) * laaj * ulk * np.minimum(B, 0) * lev
        auki = np.stack([OLKA[0] + x - np.sin(ra) * nn, OLKA[1] + B, OLKA[2] + z + np.cos(ra) * nn], 1)
        f = 1 - float(S_(lev, .04, .62))
        if f > 0:                                                                       # supussa: siipi kiertyy kylkeä vasten
            u = OLKA[1] + B
            fi = math.radians(66) + A / .112
            etu = S_(fi, math.radians(72), math.radians(100))                         # siiven etureuna jää rinnan höyhenten alle
            mm = _sek(.0085, .0015, etu) + (H * .5 + .0050 * w["ker"]) * _sek(1, .45, etu)
            hoi = S_(u, -.10, .10)
            fi = fi * _sek(.42, 1, hoi)                                                  # kärjet kokoontuvat pyrstön päälle
            mm = mm * (1 - S_(u, .19, .25)) - .006 * S_(u, .20, .27)                  # ranne jää hartian höyhenten alle
            sx, sd = np.maximum(_rx(u), _sek(.030, .060, hoi)) + mm, np.maximum(_rd(u), _sek(.030, .055, hoi)) + mm
            kiinni = np.stack([sx * np.sin(fi), u, sd * np.cos(fi)], 1)
            auki = auki + (kiinni - auki) * f
        # ei kehon läpi: piste työnnetään kehon höyhenpinnan ulkopuolelle
        u = auki[:, 1]
        me = _sek(.008 + .0030 * w["ker"], -.006, f)
        rx, rd = _rx(u) + me, _rd(u) + me
        sis = (u > -.07) & (u < .38)
        k = np.sqrt((auki[:, 0] / rx) ** 2 + (auki[:, 2] / rd) ** 2)
        k = np.where(sis & (k < 1), 1 + (1 / np.maximum(k, .2) - 1) * S_(k, .30, .62), 1.0)      # aivan tyvessä siipi jää kehon sisään, kuten olkanivel
        auki[:, 0] *= k; auki[:, 2] *= k
        auki[:, 0] = np.maximum(auki[:, 0], .004)                                        # siivet eivät ylitä selän keskiviivaa toistensa sisään
        return auki

    def _pyrsto(self):
        r, J_ = self.r, self.j
        s, w, F = _ruudukko(12, 5)
        j = np.arange(12) - 5.5
        k = len(s)
        L = .262 - .0011 * np.abs(j) ** 2.1
        self.t_ = dict(j=np.repeat(j, k), s=np.tile(s, 12), x=np.tile(w, 12) * .027 * _muoto(np.tile(s, 12), .45, .84), L=np.repeat(L, k))
        sat = np.repeat(r.random(12), k)
        J_.lisaa("pyrsto", np.zeros((12 * k, 3)), (F[None] + np.arange(12)[:, None, None] * k).reshape(-1, 4), vari=np.array([.155, .128, .108]) * (.9 + .2 * sat[:, None]), hs=np.tile(s, 12), hw=np.tile(w, 12), pit=np.repeat(L, k), lev=.027, sat=sat, ra=.80, tih=150.0, fr=.15, lap=.22)

    def _pyrsto_nyt(self, au, istuu_):
        t = self.t_
        g = t["j"] * _sek(math.radians(.9), math.radians(8.0), au)
        m = t["s"] * t["L"]
        sg = np.where(t["j"] > 0, 1.0, -1.0)
        x = t["j"] * _sek(.0022, .0042, au) + np.sin(g) * m + np.cos(g) * t["x"]
        u = .010 - np.cos(g) * m + np.sin(g) * t["x"]
        d = .012 - .0016 * np.abs(t["j"]) - .10 * t["x"] * sg - .9 * x ** 2 * _sek(2.5, .5, au) - .020 * t["s"] ** 2 * (1 - istuu_)
        return np.stack([x, u, d], 1)

    def _jalat(self):
        """Höyhenpeitteiset nilkat ja varpaat, mustat kynnet. Jalan origo on orren pinnassa, y eteen."""
        r, J_ = self.r, self.j
        self.kynnet = []
        for si in (-1, 1):
            keski = np.array([si * self.jv, 0.0, 0.0])
            z = np.linspace(.012, .115, 10)
            self._putki("jalka", np.stack([np.full(10, keski[0]) + si * (.042 - self.jv) * (z / .115), np.zeros(10) - .10 * (z - .012), z], 1), np.interp(z, [.012, .05, .115], [.0125, .017, .034]), (.36, .33, .295))
            for a, L in ((-.42, .036), (.10, .040), (.62, .034), (math.pi - .25, .026)):
                a = a * si if abs(a) < 1 else a
                v = np.linspace(0, 1, 7)
                d = np.array([math.sin(a), math.cos(a)])
                p = np.stack([keski[0] + d[0] * L * v, keski[1] + d[1] * L * v, .0105 + .006 * np.sin(np.pi * v * .9) - .010 * v ** 3], 1)
                self._putki("jalka", p, np.interp(v, [0, .5, 1], [.0105, .0088, .0060]), (.33, .30, .265))
                c = np.linspace(0, 1, 6)
                self.kynnet.append((np.stack([p[-1, 0] + d[0] * .015 * c, p[-1, 1] + d[1] * .015 * c, p[-1, 2] - .019 * c ** 1.6], 1), np.interp(c, [0, 1], [.0030, .0004])))
                n = 46
                vv, kk = r.uniform(0, 1, n), r.uniform(-1.9, 1.9, n)
                P = np.stack([np.interp(vv, v, p[:, i]) for i in range(3)], 1)
                sv = np.array([d[1], -d[0], 0])
                Nn = sv * np.sin(kk)[:, None] + np.array([0, 0, 1.0]) * np.cos(kk)[:, None]
                J_.kortit("jalka", P + Nn * .0055, np.tile([d[0], d[1], -.2], (n, 1)) + r.normal(0, .15, (n, 3)), Nn, .012, .0030, r, np.array([.40, .37, .33]), 4, 3, nosto=.25, fr=.75, ra=.4, tih=900.0)
            n = 420
            zz, kk = r.uniform(.010, .112, n), r.uniform(0, 6.28, n)
            Nn = np.stack([np.cos(kk), np.sin(kk), np.zeros(n)], 1)
            P = np.stack([keski[0] + si * (.042 - self.jv) * zz / .115, -.10 * (zz - .012), zz], 1) + Nn * np.interp(zz, [.012, .05, .115], [.0115, .016, .033])[:, None]
            J_.kortit("jalka", P, np.tile([0, 0, -1.0], (n, 1)) + r.normal(0, .12, (n, 3)), Nn, np.interp(zz, [0, .11], [.017, .036]), .0060, r, np.array([.42, .385, .345]), 4, 3, nosto=.24, fr=.75, ra=.45, tih=800.0)

    def _putki(self, ryhma, P, sade, vari, sivuja=10):
        V, F = _putkena(P, sade, sivuja)
        self.j.lisaa(ryhma, V, F, vari=vari)

    def _silmat(self, nimi):
        """Silmämunat ja luomet. Pallon napa katsoo eteen, joten terä on aina täsmälleen pyöreä."""
        th, ph = np.meshgrid(np.linspace(.0, 1.7, 30), np.linspace(0, 2 * np.pi, 40, endpoint=False), indexing="ij")
        d = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3)
        a = np.arange(th.size).reshape(th.shape); b = np.roll(a, -1, 1)
        F = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4)
        V, Fs, ak, el = [], [], [], []
        for k, s in enumerate((-1, 1)):
            c, q = math.cos(.10 * s), math.sin(.10 * s)
            dd = d @ np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]])
            V.append(dd * SILMA_R + SILMA * [s, 1, 1]); Fs.append(F + k * len(d)); ak.append(th.ravel()); el.append(d + k * 3)
        self.vs, self.ms = np.vstack(V), m_silma()
        self.obs = Q.verkko(nimi + " silmat", self.vs, np.vstack(Fs), self.ms, dict(ak=np.concatenate(ak), el=np.vstack(el)), silea=True)

    def _nokka(self, nimi):
        P, F, C, n = [], [], [], 0
        def lisaa(V, f, c, ry):
            nonlocal n
            P.append(V); F.append(f + n); C.append(np.broadcast_to(np.asarray(c, float), (len(V), 3))); self.nr.append((ry, n, n + len(V))); n += len(V)
        self.nr = []
        v = np.linspace(0, 1, 12)
        ka = np.stack([np.zeros(12), .060 + .037 * np.sin(v * 1.75), -.005 - .040 * v ** 1.2], 1)
        V, f = _putkena(ka, .0082 * (1 - v ** 1.7) ** .85 + .0004, 14)
        V[:, 0] *= .82
        lisaa(V, f, np.array([.58, .42, .12]), "paa")
        ka = np.stack([np.zeros(8), np.linspace(.054, .070, 8), np.linspace(-.022, -.030, 8)], 1)
        V, f = _putkena(ka, np.linspace(.0060, .0016, 8), 12)
        lisaa(V, f, np.array([.50, .34, .08]), "paa")
        for ka, sa in self.kynnet:
            V, f = _putkena(ka, sa, 8)
            lisaa(V, f, (.010, .009, .009), "jalka")
        # luomet: pallon kuoria, jotka kiertyvät silmän yli
        g, h = np.meshgrid(np.linspace(0, 1, 10), np.linspace(.05, np.pi - .05, 18), indexing="ij")
        a = np.arange(g.size).reshape(g.shape)
        f = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        self.luo = (g.ravel(), h.ravel())
        for s in (-1, 1):
            for yl in (1, -1):
                lisaa(np.zeros((g.size, 3)), f, (.10, .085, .075) if yl < 0 else (.26, .235, .21), f"luomi{s}{yl}")
        self.vn = np.vstack(P)
        self.obn = Q.verkko(nimi + " nokka", self.vn, np.vstack(F), m_sarvi(), dict(vari=np.vstack(C), kar=np.concatenate([np.full(b - a, .85 if ry.startswith('luomi') else .40) for ry, a, b in self.nr])), silea=True)

    # ----- asento -----

    def pisteet(self, t):
        """Kaikki pisteet maailmassa hetkellä t: höyhenet, silmät, nokka ja kynnet."""
        q = self.tila(t)
        su, no, ka = q["suunta"], q["nousu"], q.get("kallistus", 0.0)
        lev, laaj, isku = float(q.get("levitys", 0)), float(q.get("laajuus", 0)), float(q.get("isku", 0))
        jal, pyr = float(q.get("jalat", 1 - lev)), float(q.get("pyrsto", .35 * lev))
        yl = np.array([0, 0, 1.0])
        f = np.array([math.sin(su), -math.cos(su), 0])
        l = np.cross(yl, f)
        Lb, Yb = l * math.cos(ka) - yl * math.sin(ka), yl * math.cos(ka) + l * math.sin(ka)
        U, D = f * math.cos(no) + Yb * math.sin(no), Yb * math.cos(no) - f * math.sin(no)
        k = self.koko
        p0 = np.asarray(q["paikka"], float)
        lon = p0 + yl * JALKA * k
        Bk = np.stack([Lb, U, D])
        keho = lambda V: lon + k * ((V - [0, LONKKA_U, LONKKA_D]) @ Bk)
        out = np.empty_like(self.rest)
        ix = self.ix
        out[ix["keho"]] = keho(self._niska(q.get("paa", (0, 0, 0))[0]))
        w = self._siipi(lev, isku, laaj)
        n = len(self.w["q"])
        for a, s in (("vas", 1), ("oik", -1)):
            v = keho(w * [s, 1, 1])
            out[ix[a]], out[ix[a + "_i"]] = v[:n], v[n:]
        out[ix["pyrsto"]] = keho(self._pyrsto_nyt(pyr, 1 - lev))
        # pää: oma suuntansa, pysyy vaakasuorassa kehon alla tapahtuvasta liikkeestä huolimatta
        ki, ny, kl = q.get("paa", (0, 0, 0))
        sp = su + ki
        fp = np.array([math.sin(sp), -math.cos(sp), 0])
        lp = np.cross(yl, fp)
        fn, yn = fp * math.cos(ny) - yl * math.sin(ny), yl * math.cos(ny) + fp * math.sin(ny)
        kl = kl + .35 * ka
        ln, yn = lp * math.cos(kl) - yn * math.sin(kl), yn * math.cos(kl) + lp * math.sin(kl)
        Bp = np.stack([ln, fn, yn])
        cp = keho(np.array([0, PAA_U, PAA_D])) + k * yl * .010
        paa = lambda V: cp + k * (V @ Bp)
        out[ix["paa"]] = paa(self.rest[ix["paa"]])
        # jalat: orrella pystyssä, lennossa vedettynä pyrstön alle
        kv = _sek(1.75, 0.0, jal)
        Bj = np.stack([l, f * math.cos(kv) + yl * math.sin(kv) * -1, yl * math.cos(kv) + f * math.sin(kv)])
        nil = p0 * jal + (1 - jal) * (lon - k * (.100 * (yl * math.cos(kv) + f * math.sin(kv))) + k * U * -.01)
        jalka = lambda V: nil + k * (V @ Bj)
        out[ix["jalka"]] = jalka(self.rest[ix["jalka"]])
        vn = np.empty_like(self.vn)
        g, h = self.luo
        si = float(np.clip(q.get("silma", 0), 0, 1))
        for ry, a, b in self.nr:
            if ry == "paa":
                vn[a:b] = paa(self.vn[a:b])
            elif ry == "jalka":
                vn[a:b] = jalka(self.vn[a:b])
            else:
                s, y = (-1 if "-1" in ry[5:7] else 1), (-1 if ry.endswith("-1") else 1)
                raja = _sek(math.radians(42), math.radians(-34), si) if y > 0 else _sek(math.radians(-62), math.radians(-24), si)
                kul = _sek(math.radians(125) * y, raja, g)
                R = SILMA_R * 1.045
                v = np.stack([np.cos(h), np.sin(h) * np.cos(kul), np.sin(h) * np.sin(kul)], 1) * R + SILMA * [s, 1, 1]
                vn[a:b] = paa(v)
        return out, paa(self.vs), vn

    def paivita(self, t, i=0):
        if self.kiilto is not None:
            nn = self.ms.node_tree.nodes
            for a, x in zip(("lx", "ly", "lz", "kiilto"), (*(self.kiilto(t) if callable(self.kiilto) else self.kiilto), self.kv)):
                nn[a].outputs[0].default_value = float(x)
        dt = 1 / 192
        A, B, C_ = self.pisteet(t), self.pisteet(t - dt), self.pisteet(t + dt)
        for ob, a, b, c in zip(self.osat, A, B, C_):
            ob.data.vertices.foreach_set("co", a.astype(np.float32).ravel())
            ob.data.attributes["velocity"].data.foreach_set("vector", ((c - b) / (2 * dt)).astype(np.float32).ravel())
            ob.data.update()

    def paan_paikka(self, t):
        """Silmien välinen piste maailmassa, kameran tarkennukselle."""
        v = self.pisteet(t)[1]
        return v.mean(0)


def _putkena(P, sade, sivuja):
    """Putki murtoviivaa pitkin: pisteet ja neliöt. Päät jäävät toisen kappaleen sisään tai kapenevat kärjeksi."""
    P = np.asarray(P, float)
    T_ = _yks(np.gradient(P, axis=0))
    y = np.array([0, 0, 1.0]) if abs(T_[0, 2]) < .8 else np.array([0, 1.0, 0])
    A = _yks(np.cross(T_, y)); B = np.cross(T_, A)
    a = np.linspace(0, 2 * np.pi, sivuja, endpoint=False)
    s = np.broadcast_to(np.asarray(sade, float), (len(P),))
    V = (P[:, None] + s[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3)
    i = np.arange(len(P) * sivuja).reshape(len(P), sivuja); j = np.roll(i, -1, 1)
    F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    return V, F


# ---------- koeotokset ----------

def _yotausta(o):
    import tuisku as TS
    TS.yo(o, kuu=.10, valotus=.9)
    maa = TS.tiemetsa(o, -14, 30)
    return maa


def _merkki(z, m=None, x=0.0, y=0.0):
    """Tolppa, jonka päässä pöllö istuu."""
    m = m or N.aine("Tolppa", (.30, .31, .33), .38, .9)
    Q.putki("tolppa", [(x, y, -.6), (x, y, z * .5), (x, y, z - .004)], .030, m, 24)
    Q.laatikot("tolpan hattu", [(x, y, z - .012)], [(.074, .074, .022)], m, viiste=.006)


def _katulamppu(o, kohde, teho=230):
    """Lämmin lamppu ylhäältä sivusta ja lumesta takaisin heijastuva hajavalo."""
    c = np.asarray(kohde, float)
    a = N.valo(o.s, tuple(c + [1.9, -1.5, 2.3]), tuple(c), teho, .28, (1.0, .66, .34), "Katulamppu")
    b = N.valo(o.s, tuple(c + [-.5, -2.2, -1.6]), tuple(c), teho * .10, 2.2, (1.0, .72, .46), "Tayte")
    d = N.valo(o.s, tuple(c + [-1.6, 2.2, 1.2]), tuple(c), teho * .42, 1.2, (.46, .62, 1.0), "Kuutamo")
    b.visible_glossy = d.visible_glossy = False
    return a, b, d


def x01(o):
    """Istuu pysäkkimerkin päällä lampun valossa: katsoo pois, kääntää päänsä katsojaan ja kallistaa."""
    import metsa as ME
    _yotausta(o)
    _merkki(2.55)
    k = lambda x: o.t0 + (o.t1 - o.t0) * x
    paa = lambda t: (2.4 * (1 - S_(t, k(.10), k(.38))) + .10, .10 * S_(t, k(.3), k(.5)), .55 * S_(t, k(.60), k(.78)))
    Pollo(o, istuu((0, 0, 2.55), .30, paa), kiilto=(1.9, -1.5, 5.1))
    _katulamppu(o, (0, 0, 2.8))
    ME.Kiteet(o, (0, 0, 2.8), (3, 3, 1.8), n=1500, putoa=.5)
    o.kamera(lambda t, i: (np.array([.35, -2.3, 2.62]), np.array([0, 0, 2.74]), 70), 2.8, lambda t, i: np.array([.02, -.12, 2.85]), keinu=.3)


def x02(o):
    """Lähtee lentoon tolpasta ja liukuu kameran ohi valokeilassa lumisateessa."""
    import metsa as ME
    _yotausta(o)
    _merkki(2.55, y=4.0)
    k = lambda x: o.t0 + (o.t1 - o.t0) * x
    la = k(.12)

    def rata(t):
        a = max(t - la, 0)
        m = 5.4 * (a - .55 * (1 - math.exp(-a / .55)))                                     # kiihtyy lentovauhtiin
        return np.array([.55 * math.sin(m * .42), 4.0 - m, 2.55 - .75 * float(S_(m, .3, 3.5)) + .55 * float(S_(m, 4.5, 10))])
    Pollo(o, lentaa(rata, o.t0, o.t1, lahto=la, suunta_alku=0.0, liukuu=lambda t: S_(t, la + 1.15, la + 1.35)), kiilto=(.1, -3.4, 1.75))
    kam = lambda t, i: (np.array([1.15, -1.2, 1.55]), rata(t) + np.array([0, 0, .20]), float(np.clip(13 * np.linalg.norm(rata(t) - [1.15, -1.2, 1.55]), 26, 110)))
    d = bpy.data.lights.new("Otsalamppu", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 900, (1.0, .90, .74), math.radians(50), .7, .03
    v = bpy.data.objects.new("Otsalamppu", d)
    o.s.collection.objects.link(v)
    v.location, v.visible_glossy = (.1, -3.4, 1.75), False
    o.joka(lambda t, i: N.kohti(v, tuple(rata(t) + [0, 0, .15])))
    ME.Kiteet(o, (0, 1, 2.0), (3.5, 5, 2.0), n=5000, putoa=.8)
    o.kamera(kam, None, keinu=.5)


def _paivatausta(o):
    import metsa as ME
    import tuisku as TS
    maa = ME.Maa(ME.SUORA, [(0, 0, 4.4)])
    TS.paiva(o)
    ME.maa_verkot(maa, -8, 8, -8, 16)
    return maa


def x03(o):
    """Aurinko: liukuu valkoisen hangen yli ja laskeutuu viitan päähän."""
    _paivatausta(o)
    _merkki(1.75, N.aine("Viitta", (.55, .12, .02), .5))
    k = lambda x: o.t0 + (o.t1 - o.t0) * x
    lo = k(.62)

    def rata(t):
        a = max(lo - t, 0)
        m = 5.0 * (a - .60 * (1 - math.exp(-a / .60)))                                     # jarruttaa pysähdyksiin
        return np.array([.35 * m, .85 * m, 1.75 - .30 * math.exp(-((m - 1.3) / .8) ** 2) + .9 * float(S_(m, 1.5, 9))])
    Pollo(o, lentaa(rata, o.t0, o.t1, lasku=lo, suunta_loppu=.25, paa=lambda t: (0, 0, .4 * S_(t, k(.85), k(.95)))))
    o.kamera(lambda t, i: (np.array([-2.3, -2.4, 1.75]), np.array([.12, 0, 2.02]) * .6 + (rata(t) + [0, 0, .25]) * .4 if t > lo else rata(t) + [0, 0, .25], float(np.clip(13 * np.linalg.norm(rata(t) - [-2.3, -2.4, 1.75]), 40, 110))), None, keinu=.4)


def x04(o):
    """Lähikuva naamasta lampun valossa: räpäytys ja kallistus."""
    _yotausta(o)
    _merkki(2.55)
    k = lambda x: o.t0 + (o.t1 - o.t0) * x
    Pollo(o, istuu((0, 0, 2.55), 0.0, lambda t: (.22 * (1 - S_(t, k(.2), k(.4))), .06, .45 * S_(t, k(.55), k(.75))), lambda t: S_(t, k(.86), k(.90))), kiilto=(1.9, -1.5, 5.2))
    _katulamppu(o, (0, 0, 2.9))
    o.kamera(lambda t, i: (np.array([.10, -1.25, 2.93]), np.array([0, -.1, 2.90]), 85), 4.0, lambda t, i: np.array([.03, -.145, 2.92]), keinu=.2)


def _malli(o, tila, kam):
    """Tarkistuskuva: harmaa tausta, pehmeä valo, kamera kiertää otoksen aikana."""
    w = bpy.data.worlds.new("Harmaa"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.20, .23, .28, 1)
    o.s.world, o.valotus = w, .3
    N.valo(o.s, (2.5, -2.0, 5.5), (0, 0, 2.5), 260, 1.2, (1, .95, .88))
    Pollo(o, tila)
    o.kamera(kam, None, keinu=0)


def x05(o):
    """Tarkistus: istuva pöllö joka puolelta."""
    _merkki(2.5)
    k = lambda t: 2 * math.pi * (t - o.t0) / (o.t1 - o.t0)
    _malli(o, istuu((0, 0, 2.5)), lambda t, i: (np.array([1.9 * math.sin(k(t)), -1.9 * math.cos(k(t)), 2.85]), np.array([0, .03, 2.62]), 62))


def x06(o):
    """Tarkistus: lentävä pöllö joka puolelta, iskun vaiheet."""
    k = lambda t: 2 * math.pi * (t - o.t0) / (o.t1 - o.t0)
    tila = lambda t: dict(paikka=(0, 0, 2.5), suunta=0.0, nousu=.1, kallistus=0.0, levitys=1.0, isku=(t - o.t0) * 2.5 % 1, laajuus=float(S_(t, o.t0 + .5 * (o.t1 - o.t0), o.t0 + .55 * (o.t1 - o.t0))), paa=(0, 0, 0), silma=0.0, jalat=0.0, pyrsto=.45)
    _malli(o, tila, lambda t, i: (np.array([2.6 * math.sin(k(t) * 2), -2.6 * math.cos(k(t) * 2), 2.62 + 1.5 * math.sin(k(t) * 2 + .9)]), np.array([0, .05, 2.6]), 56))


LISTA = [("x01", "K_kaanon", "askellus", x01), ("x02", "fis_urkupiste", "kaanon_fis_2", x02), ("x03", "S_teema", "puupuhaltimet_yksin", x03), ("x04", "hakkaus", "askellus_2", x04),
         ("x05", "K_kaanon", "askellus", x05), ("x06", "fis_urkupiste", "kaanon_fis_2", x06)]


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    return [(n, r(T(a)), r(T(b)), f) for n, a, b, f in LISTA]
