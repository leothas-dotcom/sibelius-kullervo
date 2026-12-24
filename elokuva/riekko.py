"""Riekko talvipuvussa: räjähtää lentoon hangen sisältä (kieppi) orkesterin iskulla. Kaikki on funktio ajasta.

    import riekko as RI
    RI.lahdot(o, maa, [dict(t=isku1, paikka=(1, 3), suunta=3.6), dict(t=isku2, paikka=(-1, 5), suunta=2.4, kaarre=.5)], puut=P)     # yhteiset paakut: halvin
    RI.Riekko(o, maa, t, (1, 3), 3.6)                                                                                           # yksi lintu

Suunta kuten hahmoilla: 0 lentää -y:hyn, kasvaa vastapäivään. Kehon akselisto: x vasen, u eteen, d selkään päin.
Siipi lyö yhden ruudun aikana neljänneskierroksen, joten suora nopeusvektori venyttäisi siiven. Siksi sulkimen ajalta lasketaan viisi asentoa (muotoavaimet), ja liike-epäterävyys piirtyy oikeaa kaarta pitkin."""
import math
import os

import bpy
import numpy as np

import liike as M
import metsa as ME
import nayttamo as N
import paikat as Q
import tunturi as TU
from otos import ISOT
from solmut import uusi

S_ = M.pehmea
VALK = np.array([.86, .87, .89])
MUSTA = np.array([.010, .010, .012])
OLKA = np.array([.040, .050, .026])
RANNE, KASI = .100, .152                                                             # siiven pituussuunnassa olasta, m
ASENTOJA = 5

_U = np.array([-.115, -.10, -.07, -.03, .01, .05, .085, .110, .130, .152, .172, .186])
_R = np.array([.008, .030, .051, .067, .073, .067, .051, .037, .0305, .0300, .023, .006])


def _r(u): return M.pchip(_U, _R, np.clip(u, _U[0], _U[-1]))
def _kesk(u): return .016 * S_(u, .06, .15) - .010 * np.exp(-((u - .01) / .06) ** 2)            # pää ylempänä, rinta ja vatsa pullottavat alas
def _yks(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def _sek(a, b, k): return a + (b - a) * k


# ---------- pinta ja verkko ----------

def m_riekko():
    """Yksi aine kaikille: väri pisteistä, sulat kuultavat vastavalossa läpi (lap), nokka ja silmä kiiltävät (kiil)."""
    m = bpy.data.materials.get("Riekko")
    if m:
        return m
    m, s, ul = uusi("Riekko")
    v, F = s.attr("vari"), lambda n: s.attr(n, "Fac")
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", .85, s.m("MULTIPLY", F("kiil"), .65)), "Specular IOR Level": .25})
    x = s.n("ShaderNodeMixShader", {0: F("lap"), 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})})
    ME.usva(s, ul, x)
    return m


def _ruudukko(ns, nw):
    s, w = np.meshgrid(np.linspace(0, 1, ns), np.linspace(-1, 1, nw), indexing="ij")
    a = np.arange(ns * nw).reshape(ns, nw)
    return s.ravel(), w.ravel(), np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)


def _muoto(s, tyvi=.5, karki=.70):
    """Sulan leveys: kärki pyöreä."""
    u = np.clip((s - karki) / (1 - karki), 0, 1)
    return (tyvi + (1 - tyvi) * S_(s, 0, .40)) * np.sqrt(np.maximum(1 - u ** 2.2, .002))


def _vaippa(P, sade, k=10):
    """Putki pisteitä pitkin (u- tai jalan suunta), poikkileikkaus kohtisuoraan."""
    P, sade = np.asarray(P, float), np.asarray(sade, float)
    t = _yks(np.gradient(P, axis=0))
    A = _yks(np.cross(t, [0, 0, 1.0]) + [1e-6, 0, 0])
    B = np.cross(t, A)
    f = np.linspace(0, 2 * np.pi, k, endpoint=False)
    V = (P[:, None] + sade[:, None, None] * (np.cos(f)[None, :, None] * A[:, None] + np.sin(f)[None, :, None] * B[:, None])).reshape(-1, 3)
    a = np.arange(len(P) * k).reshape(len(P), k)
    b = np.roll(a, -1, 1)
    return V, np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4)


class _Malli:
    """Linnun osat lepoasennossa. Rakennetaan kerran, kaikki linnut käyttävät samaa."""
    def __init__(self):
        self.V, self.F, self.A, self.n, self.osa = [], [], [], 0, {}
        self.r = np.random.default_rng(5)
        self._keho(); self._siivet(); self._pyrsto(); self._jalat()
        self.V, self.F = np.vstack(self.V), np.vstack(self.F)
        self.A = {k: np.concatenate([a[k] for a in self.A]) for k in self.A[0]}
        self.ix = {k: np.concatenate([np.arange(a, b) for a, b in v]) for k, v in self.osa.items()}

    def lisaa(self, osa, V, F, vari=VALK, lap=.10, kiil=0.0):
        n = len(V)
        self.V.append(V); self.F.append(F + self.n)
        self.A.append(dict(vari=np.broadcast_to(np.asarray(vari, float), (n, 3)), lap=np.broadcast_to(np.asarray(lap, float), (n,)), kiil=np.full(n, kiil)))
        self.osa.setdefault(osa, []).append((self.n, self.n + n))
        self.n += n

    def _keho(self):
        r = self.r
        u = np.linspace(_U[0], _U[-1], 34)
        V, F = _vaippa(np.stack([0 * u, u, 0 * u], 1), np.ones(34), 24)
        R = _r(V[:, 1])
        V = np.stack([V[:, 0] * R, V[:, 1], V[:, 2] * R + _kesk(V[:, 1])], 1)
        self.lisaa("keho", V, F, VALK * .97)
        # höyhenpeite: limittäiset kortit pyrstöön päin, ääriviiva pehmeä
        n = 1500
        u, f = r.uniform(-.105, .150, n), r.uniform(0, 2 * np.pi, n)
        R, e = _r(u), .003
        dR = (_r(u + e) - _r(u - e)) / (2 * e)
        Nn = _yks(np.stack([np.sin(f), -dR, np.cos(f)], 1))
        P = np.stack([R * np.sin(f), u, R * np.cos(f) + _kesk(u)], 1) - Nn * .002
        D = _yks(np.stack([-dR * np.sin(f), -np.ones(n), -dR * np.cos(f)], 1) + r.normal(0, .16, (n, 3)))
        L = _sek(.036, .013, S_(u, .06, .13)) * r.uniform(.8, 1.2, n)
        s, w, F = _ruudukko(4, 3)
        si, no = np.cross(D, Nn), r.uniform(.02, .13, n)
        V = P[:, None] + D[:, None] * (L[:, None] * s)[..., None] + Nn[:, None] * (L[:, None] * s * no[:, None] * (1 - .6 * s))[..., None] + si[:, None] * (L[:, None] * .30 * w * _muoto(s))[..., None]
        V[..., 1] = np.maximum(V[..., 1], -.112)                                      # kortti myötäilee kehoa: takapuolikin on sileä eikä käpymäinen
        q = V - np.stack([0 * V[..., 1], V[..., 1], _kesk(V[..., 1])], -1)
        rr = np.hypot(q[..., 0], q[..., 2])
        k = np.minimum(1, (_r(V[..., 1]) + .0015 + .055 * L[:, None] * s) / np.maximum(rr, 1e-4))
        V[..., 0], V[..., 2] = q[..., 0] * k, q[..., 2] * k + _kesk(V[..., 1])
        self.lisaa("keho", V.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * len(s)).reshape(-1, 4), np.repeat(VALK * r.uniform(.96, 1.04, n)[:, None], len(s), 0), .30)
        # nokka: lyhyt, tanakka, musta; silmä musta helmi
        v = np.linspace(0, 1, 7)
        V, F = _vaippa(np.stack([0 * v, .178 + .021 * v, .013 - .008 * v ** 1.8], 1), .0085 * (1 - v ** 2) ** .6 + .0006, 10)
        self.lisaa("keho", V, F, MUSTA, 0, .6)
        for a in (-1, 1):
            q = np.linspace(-1, 1, 7)
            V, F = _vaippa(np.stack([a * (.0225 + .0055 * q), .163 + 0 * q, .022 + 0 * q], 1), .0060 * np.sqrt(np.maximum(1 - q ** 2, .001)), 10)
            self.lisaa("keho", V, F, MUSTA, 0, 1.0)

    def _siivet(self):
        """Sulat siiven tasossa: a olasta kärkeen, b etureunasta taakse (negatiivinen), h paksuus. Lyhyt, leveä ja pyöreä siipi, käsisulat erottuvat sormina."""
        rivit = []                                                                     # a, b, kulma, L, W, h, käsi
        for i in range(12):                                                            # kyynärsulat
            q = i / 11
            rivit.append((_sek(.004, RANNE, q), .004, _sek(-94, -84, q), .100, .0125, .000 - i * .00015, 0))
        for i, L in enumerate((.104, .110, .116, .122, .127, .130, .130, .126, .117, .102)):         # käsisulat, uloin lyhyempi: kärki pyöristyy
            q = i / 9
            rivit.append((_sek(RANNE, KASI, q), _sek(.008, .013, q), _sek(-80, -9, q ** .92), L, .0118 if i < 5 else .0098, -.0015 - i * .0002, 1))
        for h, L, W, n in ((.004, .056, .0110, 20), (.0068, .038, .0095, 24), (.0085, .024, .0080, 26), (-.0045, .046, .0110, 20)):
            for i in range(n):
                q = i / (n - 1)
                k = float(S_(q, .6, 1))
                rivit.append((q * KASI, .012 + .004 * k, _sek(-93, -26, k) + self.r.normal(0, 3), L * (1 - .15 * k), W, h, k))
        R = np.array(rivit)
        s, w, F = _ruudukko(7, 3)
        n, k = len(R), len(s)
        rep = lambda i: np.repeat(R[:, i], k)
        ss, ww = np.tile(s, n), np.tile(w, n)
        self.w = dict(a=rep(0), b=rep(1), th=np.radians(rep(2)), m=ss * rep(3), x=ww * rep(4) * _muoto(ss) - .12 * rep(4), h=rep(5) + .06 * ww * rep(4), k=rep(6), s=ss)
        pr = np.array([(-.045, .003), (-.018, .0085), (.004, .0085), (.014, .002), (.013, -.004), (-.004, -.0065), (-.045, -.003)])      # etureuna: luut ja lihas
        g = np.linspace(0, 1, 16)
        G, K = np.meshgrid(g, np.arange(len(pr)), indexing="ij")
        a = np.arange(G.size).reshape(G.shape)
        F2 = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        kap = 1 - .55 * S_(G.ravel(), .5, 1)
        nolla = np.zeros(G.size)
        w2 = dict(a=G.ravel() * (KASI + .008), b=.004 + pr[K.ravel(), 0] * kap, th=nolla - 1.6, m=nolla, x=nolla, h=pr[K.ravel(), 1] * kap, k=nolla, s=nolla)
        self.w = {q: np.concatenate([self.w[q], w2[q]]) for q in self.w}
        Fk = np.vstack([(F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4), F2 + n * k])
        sav = np.concatenate([np.repeat(self.r.uniform(.92, 1.04, n), k), nolla + 1])[:, None]
        lap = np.concatenate([np.full(n * k, .42), nolla + .12])
        for p in ("vas", "oik"):
            self.lisaa(p, np.zeros((len(sav), 3)), Fk, VALK * sav, lap)

    def siipi(self, p, laaj, liuku):
        """Vasen siipi kehon akselistossa. p = iskun vaihe (0 ylhäällä, .5 alhaalla), laaj = iskun laajuus 0..1, liuku 0..1 = jäykkä, kaareva liitoasento."""
        w, G = self.w, math.radians
        co_, si_ = math.cos(2 * math.pi * p), math.sin(2 * math.pi * p)
        alas, ylos = max(si_, 0) * laaj, max(-si_, 0) * laaj
        fl = .62 * ylos + .10 * liuku                                                  # nostossa ranne koukistuu ja käsisulat vetäytyvät
        th = w["th"] + (G(-86) - w["th"]) * fl * w["k"]
        kasi = np.maximum(w["a"] - RANNE, 0)
        a0 = np.minimum(w["a"], RANNE) * (1 - .22 * fl) + kasi * (1 - .5 * fl)
        b0 = w["b"] + .030 * fl * np.sin(np.pi * np.clip(w["a"] / KASI, 0, 1)) + .012 * alas * w["a"] / KASI
        A = a0 + np.cos(th) * w["m"] - np.sin(th) * w["x"]
        B = b0 + np.sin(th) * w["m"] + np.cos(th) * w["x"]
        r1 = G(18) + G(60) * laaj * co_ - liuku * G(12)
        r2 = r1 + G(34) * laaj * math.cos(2 * math.pi * p - 1.15) - G(20) * laaj * co_ - liuku * G(30)          # kärki laahaa; liu'ussa siipi kaartuu alas
        g = np.linspace(0, .32, 65)
        rr = r1 + (r2 - r1) * S_(g, .05, .24)
        kert = lambda f: np.concatenate([[0], np.cumsum(np.diff(g) * (f(rr)[1:] + f(rr)[:-1]) / 2)])
        ag = np.maximum(A, 0)
        ra = np.interp(ag, g, rr)
        ulk = np.clip(ag / .20, 0, 1)
        ta = np.minimum(B, 0)
        nn = w["h"] - 2.4 * ta ** 2 - .75 * si_ * laaj * ulk * ta + w["s"] ** 2 * w["k"] * (.030 * alas - .014 * ylos)       # kupera; jättöreuna antaa periksi; kärjet taipuvat
        x = np.interp(ag, g, kert(np.cos)) + np.minimum(A, 0) - np.sin(ra) * nn
        z = np.interp(ag, g, kert(np.sin)) + np.cos(ra) * nn
        ete = .035 * laaj * (si_ * .4 - co_ * .6) * ulk                               # lyönti kulkee myös takaa eteen
        V = np.stack([OLKA[0] + x, OLKA[1] + B + ete, OLKA[2] + z], 1)
        V[:, 0] = np.maximum(V[:, 0], .003)                                            # siivet eivät mene toistensa läpi selän yllä
        return V

    def _pyrsto(self):
        """Mustat reunasulat viuhkana, niiden päällä valkoiset keskisulat ja peitinhöyhenet."""
        s, w, F = _ruudukko(9, 3)
        j = np.r_[np.arange(12) - 5.5, -.9, 0, .9]
        L = np.r_[np.full(12, .122) - .0009 * np.abs(np.arange(12) - 5.5) ** 1.6, .092, .104, .092]
        W = np.r_[np.full(12, .0135), np.full(3, .0135)]
        k, n = len(s), 15
        va = np.where((np.arange(n)[:, None] < 12) & (s[None] < .97), 0, 1).reshape(-1)[:, None]
        self.t = dict(j=np.repeat(j, k), s=np.tile(s, n), m=np.tile(s, n) * np.repeat(L, k), x=(np.repeat(W, k) * np.tile(w * _muoto(s, .5, .82), n)), d=np.repeat(np.r_[-.0008 * np.abs(np.arange(12) - 5.5), .004, .0055, .004], k))
        self.lisaa("pyrsto", np.zeros((n * k, 3)), (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4), MUSTA * (1 - va) + VALK * va, .10 + .2 * va[:, 0])

    def pyrsto(self, au, no):
        t = self.t
        g = t["j"] * np.radians(_sek(2.2, 9.5, au))
        x = t["j"] * .0024 + np.sin(g) * t["m"] + np.cos(g) * t["x"]
        return np.stack([x, -.080 - np.cos(g) * t["m"] + np.sin(g) * t["x"], .004 + t["d"] - 1.6 * x ** 2 + no * t["m"]], 1)

    def _jalat(self):
        """Höyhenpeitteiset jalat: valkoiset töppöset. Origo lonkassa, jalka osoittaa -d."""
        for a in (-1, 1):
            z = np.linspace(0, .070, 7)
            V, F = _vaippa(np.stack([a * .022 + 0 * z, -.10 * z, -z], 1) + [0, 0, 1e-5], np.interp(z, [0, .03, .07], [.019, .013, .0085]), 9)
            self.lisaa("jalat", V, F)
            for q in (-.35, 0, .35):
                v = np.linspace(0, 1, 5)
                V, F = _vaippa(np.stack([a * .022 + math.sin(q) * .032 * v, -.007 + math.cos(q) * .032 * v, -.070 - .012 * v ** 2], 1), .0065 * np.sqrt(1.02 - v ** 2) + .001, 7)
                self.lisaa("jalat", V, F, VALK * .95)

    def asento(self, p, laaj, liuku, pyr, pyr_no, jal):
        """Kaikki pisteet kehon akselistossa. jal: 0 = vedetty vatsan alle, 1 = roikkuu ja potkaisee."""
        V = self.V.copy()
        w = self.siipi(p, laaj, liuku)
        V[self.ix["vas"]], V[self.ix["oik"]] = w, w * [-1, 1, 1]
        V[self.ix["pyrsto"]] = self.pyrsto(pyr, pyr_no)
        k = math.radians(_sek(84, 25, jal))
        J_ = self.V[self.ix["jalat"]]
        V[self.ix["jalat"]] = np.stack([J_[:, 0], -.030 + J_[:, 1] * math.cos(k) + J_[:, 2] * math.sin(k), -.040 - J_[:, 1] * math.sin(k) + J_[:, 2] * math.cos(k)], 1)
        return V


_malli = None


# ---------- rata ----------

def _lento(maa, t0, paikka, suunta, nousu, kaarre, vauhti, kesto=3.2, dt=1 / 192):
    """Rata: räjähtävä nousu, vauhti puolessa sekunnissa, sitten loiveneva kaarto."""
    a = np.arange(0, kesto, dt)
    v = vauhti * (.34 + .66 * S_(a, -.10, .50))
    su = suunta + kaarre * np.maximum(a - .22, 0) * S_(a, .15, .7)
    k = np.radians(_sek(min(nousu + 12, 78), nousu, S_(a, 0, .22)) * (1 - S_(a, .35, 1.35)) + 9 * S_(a, .35, 1.35))
    vv = np.stack([np.cos(k) * np.sin(su), -np.cos(k) * np.cos(su), np.sin(k)], 1) * v[:, None]
    P = np.cumsum(vv * dt, 0) + [paikka[0], paikka[1], float(maa(*paikka)) + .20]
    return a, P, su, k, v


def _vali(P, a, puut):
    """Pienin vaakaväli puihin ensimmäisen 1,8 sekunnin aikana. Puun korkeus (4. sarake) antaa latvuksen leveyden lentokorkeudella."""
    P = P[(a < 1.8)][::6]
    d = np.hypot(P[:, None, 0] - puut[None, :, 0], P[:, None, 1] - puut[None, :, 1])
    if puut.shape[1] > 3:
        h = puut[None, :, 3]
        z = P[:, 2:3] - puut[None, :, 2]
        d = np.where(z > h, 9.0, np.minimum(d - h / 9 * .62 - .09 * np.clip(h - z, 0, None) + .8, d + .3))              # oksien säde mitattu tykkymallista; siipi mahtuu ohi, ja runkoon on aina 0,8 m
    return d.min()


def _kierra(maa, t0, paikka, suunta, nousu, kaarre, vauhti, puut, vara=.8):
    """Etsii pienimmän muutoksen suuntaan ja kaarteeseen, jolla rata väistää puut."""
    if puut is None or not len(puut):
        return _lento(maa, t0, paikka, suunta, nousu, kaarre, vauhti)
    pu = np.asarray(puut, float)
    pu = pu[np.hypot(pu[:, 0] - paikka[0], pu[:, 1] - paikka[1]) < 34]
    if not len(pu):
        return _lento(maa, t0, paikka, suunta, nousu, kaarre, vauhti)
    ehd = sorted(((abs(i) * .10 + abs(j) * .12, i * .09, j * .22) for i in range(-9, 10) for j in range(-6, 7)))
    paras = (-9e9, None)
    for _, ds, dk in ehd:
        L = _lento(maa, t0, paikka, suunta + ds, nousu, kaarre + dk, vauhti)
        d = _vali(L[1], L[0], pu)
        if d >= vara + .3:                                                             # siiven puolikas mukaan
            return L
        if d > paras[0]:
            paras = (d, L)
    print(f"riekko: puita ei voi väistää kokonaan, väli {paras[0]:.2f} m")
    return paras[1]


# ---------- riekko ----------

class Riekko:
    """Yksi lähtö. t = isku, paikka = (x, y) hangella, suunta = lentosuunta, nousu asteina, kaarre rad/s, puut = [(x, y, z, korkeus)].
    lumi=False: ei omaa pölyä (lahdot() tekee sen). terava: 1 = täysi liike-epäterävyys, 0 = pysäytetty; siivet sumenevat tämän verran, ruumis puolet vähemmän, jotta hahmo pysyy riekkona. liito = ensimmäisen liu'un alku sekunteina lähdöstä."""
    def __init__(self, o, maa, t, paikka, suunta, nousu=45, kaarre=0.0, vauhti=14.0, koko=1.0, puut=None, poly=1.0, siemen=0, lumi=True, terava=.55, liito=.80):
        global _malli
        _malli = _malli or _Malli()
        self.o, self.maa, self.koko, self.terava = o, maa, koko, terava
        i = int(np.argmin(np.abs(o.t - t)))
        self.t = float(o.t[i]) if o.t[0] <= t <= o.t[-1] else t                          # isku lähimpään ruutuun: hanki aukeaa ja lintu näkyy samassa kuvassa
        self.i, self.paikka, self.poly = i, paikka, poly
        self.z = float(maa(*paikka))
        r = np.random.default_rng(100 + siemen)
        self.siemen, self.taaj = siemen, 10.6 * r.uniform(.95, 1.05) / koko ** .3
        self.a, self.P, self.su, self.k, self.v = _kierra(maa, t, paikka, suunta, nousu, kaarre, vauhti, puut)
        self.suunta = float(self.su[0])
        om = M.gauss(np.gradient(self.su, self.a), 12)
        self.kal = np.clip(np.arctan(om * self.v / 9.81), -1.05, 1.05) * S_(self.a, .05, .4)
        a, l0 = self.a, liito + r.uniform(-.04, .04)                                     # lyöntisarja, liuku, lyöntisarja...
        x = np.where(a > l0, (a - l0) % .78, 9)
        self.liuku = M.gauss(np.where(x < .42, 1.0, 0.0), 7)
        self.laaj = (1 - .28 * S_(a, .3, .8)) * (1 - self.liuku)
        self.ob = Q.verkko("riekko", _malli.V, _malli.F, m_riekko(), _malli.A, silea=True)
        self._avaimet()
        self._kuoppa(r)
        if lumi:
            _lumet(o, maa, [self], siemen)
        o.joka(self.paivita)

    def _avaimet(self):
        """Muotoavaimet sulkimen ajalle: arvo juoksee joka ruudun ympärillä 0..40."""
        for j in range(ASENTOJA):
            self.ob.shape_key_add(name=f"a{j}", from_mix=False).interpolation = "KEY_LINEAR"
        k = self.ob.data.shape_keys
        k.use_relative = False
        ac = bpy.data.actions.new("Riekon suljin")
        k.animation_data_create().action = ac
        fc = ac.fcurves.new("eval_time")
        rr = [f for f in self.o.ruudut if -2 <= f - self.o.ruutu(self.t) < 3.2 * N.FPS]
        fc.keyframe_points.add(2 * len(rr))
        for n, f in enumerate(rr):
            for m, (df, y) in enumerate(((-.25, 0), (.25, 10 * (ASENTOJA - 1)))):
                q = fc.keyframe_points[2 * n + m]
                q.co, q.interpolation = (f + df, y), "LINEAR"
        if len(ac.slots):
            k.animation_data.action_slot = ac.slots[0]
        self.ob.cycles.use_deform_motion, self.ob.cycles.motion_steps = True, 2

    def _kuoppa(self, r):
        """Kieppi aukeaa: kuoppa lähtöruudussa, lähtösuuntaan loivempi, reuna epäsäännöllinen."""
        hk = getattr(self.o, "hanki", None)
        if hk is None:
            return
        x, y, su, z, k = *self.paikka, self.suunta, self.z, self.koko
        e = np.array([math.sin(su), -math.cos(su)])
        L = [(x, y, z - .20 * k, .125 * k, .115 * k, su), (x + .10 * e[0], y + .10 * e[1], z - .13 * k, .125 * k, .10 * k, su)]
        for _ in range(4):
            a, d = r.uniform(0, 6.28), r.uniform(.09, .13) * k
            L.append((x + d * math.cos(a), y + d * math.sin(a), z - r.uniform(.06, .13) * k, r.uniform(.06, .09) * k, r.uniform(.05, .08) * k, a))
        if self.t < self.o.t[0]:
            hk.jalki(L)
        elif self.t <= self.o.t[-1]:
            fn = lambda i: L if i == self.i else ()
            fn.alue = lambda: np.array([q[:2] for q in L])                             # verkko tihenee kuopan kohdalla
            hk.lisaa(fn)

    def _nyt(self, a, s=0.0):
        """Pisteet maailmassa, kun lähdöstä on a sekuntia. s = siipien aika edellä ruumista."""
        f = lambda y: float(np.interp(a, self.a, y))
        p = np.array([f(self.P[:, j]) for j in range(3)])
        if a < 0:
            p = p + np.array([0, 0, 2.0]) * a                                           # suljin auki jo ennen iskua: tulee hangesta ylös
        laaj, li, ka, su = f(self.laaj), f(self.liuku), f(self.kal), f(self.su)
        ny = f(self.k) + math.radians(14 * (1 - float(S_(a, .1, .7))) + 5)
        pyr = .55 + .45 * (1 - float(S_(a, .15, .6))) + .4 * abs(ka) * li
        vaihe = self.taaj * (a + s) + .02
        V = _malli.asento(vaihe, laaj, li, min(pyr, 1.0), .10 - .25 * (1 - float(S_(a, 0, .4))), 1 - float(S_(a, .06, .26)))
        fw, yl = np.array([math.sin(su), -math.cos(su), 0]), np.array([0, 0, 1.0])
        l = np.cross(yl, fw)
        Lb, Yb = l * math.cos(ka) - yl * math.sin(ka), yl * math.cos(ka) + l * math.sin(ka)
        U, D = fw * math.cos(ny) + Yb * math.sin(ny), Yb * math.cos(ny) - fw * math.sin(ny)
        p = p - D * .010 * laaj * math.cos(2 * math.pi * vaihe)                         # keho nykii siipien vastaliikkeenä
        return p + self.koko * (V @ np.stack([Lb, U, D]))

    def paikka_nyt(self, t):
        """Linnun keskipiste maailmassa (kameralle)."""
        a = max(t - self.t, 0)
        return np.array([np.interp(a, self.a, self.P[:, j]) for j in range(3)])

    def paivita(self, t, i=0):
        a = t - self.t
        self.ob.hide_render = not -.005 <= a < self.a[-1] - .05
        if self.ob.hide_render:
            return
        me = self.ob.data
        for j, b in enumerate(me.shape_keys.key_blocks):
            d = self.terava * (j / (ASENTOJA - 1) - .5) * .5 / N.FPS
            V = self._nyt(a + .45 * d, .55 * d).astype(np.float32).ravel()
            b.data.foreach_set("co", V)
            if j == ASENTOJA // 2:
                me.vertices.foreach_set("co", V)
        me.shape_keys.update_tag()
        me.update(); self.ob.update_tag()


class _Poly(ME.Pilvet):
    """Yhden lähdön puuteripilvi: samat rivit kuin Pilvissä, mutta ilma jarruttaa nopeasti ja pilvi harvenee kasvaessaan (ei hajoa palloiksi). Piilossa ennen lähtöä ja sekunnin jälkeen, joten se maksaa vain näkyessään."""
    def __init__(self, o, rivit, t, tiheys, **k):
        self.t, self.ti = t, tiheys
        super().__init__(o, rivit, tiheys=tiheys, **k)
        if getattr(self, "ob", None) is None:                                               # mittarissa pilviä ei rakenneta
            return
        self.arvo = self.ob.modifiers[0].node_group.nodes["Set Material"].inputs["Material"].default_value.node_tree.nodes["tiheys"].outputs[0]

    def paivita(self, t, i):
        R, a0 = self.R, t - self.t
        self.ob.hide_render = not -.03 <= a0 < 1.15
        if self.ob.hide_render:
            return
        a = np.maximum(t - R[:, 0], 0)
        q = R[:, 1:4] + R[:, 4:7] * ((1 - np.exp(-4.5 * a)) / 4.5)[:, None] + (self.py * a)[:, None] * np.sin(self.f + a[:, None] * 2)
        q[:, 2] -= self.vaj * np.maximum(a - .15, 0)
        q[:, :2] += self.tu * a[:, None]
        sa = R[:, 7] * (.50 + 1.5 * (1 - np.exp(-a / .45))) * (t >= R[:, 0])
        self.arvo.default_value = self.ti * math.exp(-max(a0, 0) / .17) * (1 - float(S_(a0, .75, 1.12)))
        me = self.ob.data
        me.vertices.foreach_set("co", q.astype(np.float32).ravel())
        me.attributes["sade"].data.foreach_set("value", sa.astype(np.float32))
        me.update(); self.ob.update_tag()


def _lumet(o, maa, linnut, siemen=0):
    """Pöly ja paakut kaikille lähdöille. Terävä alku, sammuu alle sekunnissa."""
    r = np.random.default_rng(40 + siemen)
    lo = None
    for q in linnut:
        if q.poly <= 0 or not o.t[0] - 1.5 < q.t <= o.t[-1]:
            continue
        H_ = []
        (x, y), z, k, t = q.paikka, q.z, q.poly, q.t - .012
        e = np.array([math.sin(q.suunta), -math.cos(q.suunta)])
        for _ in range(int(95 * k)):                                                    # purkaus: keila ylös ja lentosuuntaan
            a, u, h = r.uniform(0, 6.28), r.uniform(.15, 1), r.uniform(0, 1) ** .7
            s = np.array([math.cos(a), math.sin(a)])
            H_.append((t - r.uniform(0, .05), *(np.array([x, y]) + s * .13 * r.random()), z + .02 + .16 * h, *(s * r.gamma(2.2, .80) * (1 - .55 * h) + e * 2.6 * h), .4 + 4.6 * h * u, r.uniform(.08, .21) * (1 - .25 * h), r.uniform(.35, .95)))
        for _ in range(int(40 * k)):                                                    # siipien vana: lumi seuraa lintua metrin verran
            a = r.uniform(.0, .11)
            p = q.paikka_nyt(q.t + a)
            v = (q.paikka_nyt(q.t + a + .02) - p) / .02
            H_.append((q.t + a, *(p + r.normal(0, .07, 3)), *(v * r.uniform(.05, .28) + r.normal(0, .5, 3)), r.uniform(.06, .12), r.uniform(.3, .7)))
        _Poly(o, H_, q.t, 15.0, vokseli=.035, pyorre=.12, vajoaa=.25, siemen=6 + q.siemen)
        lo = lo or Q.Lohkareet("riekon lumi", TU.lumipala(), siemen, lumi=True)
        lo.isku(q.t - .02, (x, y, z + .03), (e[0] * .45, e[1] * .45, .85), int(260 * k), 3.6, .0042, .8, lattia=z - .005, ala=.10)
        lo.isku(q.t - .02, (x, y, z + .03), (0, 0, .5), int(110 * k), 1.5, .0075, 1.5, lattia=z - .008, ala=.13)
    if lo:
        lo.valmis()
        o.joka(lambda t, i: lo.paivita(t))


def lahdot(o, maa, lista, puut=None, **k):
    """Monta lähtöä samaan otokseen: lista = [dict(t=, paikka=, suunta=, ...)] Riekon parametreilla, k = yhteiset. Paakut ovat yhteinen verkko, pöly oma pilvi joka lähdölle."""
    L = [Riekko(o, maa, **{**dict(puut=puut, siemen=n), **k, **q, "lumi": False}) for n, q in enumerate(lista)]
    _lumet(o, maa, L)
    return L


# ---------- koeotokset ----------

def x01(o):
    """Sama kuva kuin elokuvassa (metsa.m11) ilman Kullervoa: kamera neljän metrin päässä kyljestä, yksi lähtö, yksi kuoppa."""
    maa = ME.Maa(ME.SUORA, [(0, 0, 5.0)])
    ME.valaistus(o, aurinko=9.0)
    ME.maa_verkot(maa, -6, 9, -7, 11)
    P = ME.kuuset(maa, alue=(-60, 70, -40, 90), kiellot=[(-3.7, .6, 3.0)], linjat=[((-3.7, .6), (6, .6), 2.8), ME.valotie(0, 0, 2.6)], lisat=[(5.8, 3.8, 12), (6.2, -3.6, 12), (7.4, .6, 11.5)])
    ME.ei_pudotusta(o, maa, P, paljaana=True)
    lahdot(o, maa, [dict(t=o.t0 + .25, paikka=(-.30, .95), suunta=math.pi - .75, nousu=33, kaarre=.3, vauhti=12, liito=.36)], puut=P)
    o.kamera(lambda t, i: (np.array([-3.9, .15, .92]), np.array([.2, .62, 1.02]), 27), None, keinu=.5)


def x03(o):
    """Kolme lähtöä peräkkäin paikallaan pysyvään kameraan: kuopat, pöly ja väistö."""
    maa = ME.Maa(ME.SUORA, [(0, 0, 4.5)])
    ME.valaistus(o, aurinko=9.0)
    ME.maa_verkot(maa, -5, 5, -4, 9)
    P = ME.kuuset(maa, alue=(-60, 60, -14, 100), kiellot=[(0, -3.0, 3.0)], linjat=[((0, -3), (0, 3), 2.2), ME.valotie(0, 0, 2.2)], lisat=[(-4.4, 7.2, 11), (3.6, 8.0, 12)])
    ME.ei_pudotusta(o, maa, P, paljaana=True)
    if not os.environ.get("TYHJA"):                                                    # TYHJA=1: sama kuva ilman lintuja, ajan mittaamiseen
        lahdot(o, maa, [dict(t=o.t0 + .25, paikka=(.7, .4), suunta=4.5, kaarre=-.4), dict(t=o.t0 + .67, paikka=(-.9, 1.5), suunta=2.2, nousu=50), dict(t=o.t0 + 1.09, paikka=(.1, 3.0), suunta=3.7, kaarre=.5)], puut=P)
    o.kamera(lambda t, i: (np.array([0, -3.0, 1.45]), np.array([0, 1.6, .95]), 24), None, keinu=.3)


def x02(o):
    """Tarkistus: pysäytetty lintu harmaalla, kamera kiertää, iskun vaiheet ja liuku."""
    w = bpy.data.worlds.new("Harmaa"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .12, .16, 1)
    o.s.world, o.valotus = w, .3
    N.valo(o.s, (1.5, -1.2, 3.5), (0, 0, 1), 60, .6, (1, .95, .88))
    ri = Riekko(o, lambda x, y: 0.0, o.t0, (0, 0), 0.0, lumi=False, terava=0)
    ri._kuoppa = None
    n = o.n
    def tila(a, s=0.0):
        q = a * N.FPS / n
        V = _malli.asento(q * 4, 1.0 if q < .75 else 0.0, 0.0 if q < .75 else 1.0, .7 if q < .5 else .25, 0, 1.0 if q < .2 else 0.0)
        return V * [-1, -1, 1] + [0, 0, 1.0]
    ri._nyt = tila
    g = lambda i: 2 * math.pi * i / n * 1.5 + .6
    o.kamera(lambda t, i: (np.array([1.25 * math.sin(g(i)), -1.25 * math.cos(g(i)), 1.0 + .5 * math.sin(g(i) * 1.7)]), np.array([0, 0, 1.0]), 50), None, keinu=0)


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = min(q[0] for q in ISOT if q[0] > 136.0)
    return [("x01", r(t - .25), r(t - .25) + 1.75, x01), ("x02", r(t), r(t) + 2.0, x02), ("x03", r(t - .25), r(t - .25) + 1.75, x03)]
