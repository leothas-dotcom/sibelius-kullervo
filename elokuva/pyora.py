"""Polkupyörä: kaikki mitat ajo.py:stä. Rakenne: juuri (paikka, suunta, kallistus) -> runko, ohjaus (haarukka, etupyörä, tanko, lamppu), takapyörä, kampi, polkimet, ketju."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

import ajo as A
import liike as M
import paikat as Q
from nayttamo import C
from solmut import uusi

TARKKA = os.environ.get("TARKKA") == "1"                                                    # 4K-renderöinti; muuten kaikki ennallaan


def _aine(nimi, vari, karheus, metalli=0.0, lakka=0.0, kohouma=0.0, taaj=900):
    m, s, ul = uusi(nimi)
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    k = s.kohina(P, taaj, 3, .6)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.ala(s.kohina(P, 14, 5, .6), .35, .75), tuple(np.array(vari) * .82), vari), "Roughness": s.ala(k, .3, .7, karheus * .85, karheus * 1.15), "Metallic": metalli, "Coat Weight": lakka, "Coat Roughness": .08,
                                         "Normal": s.kuoppa(k, kohouma, .0006) if kohouma else None})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _kayra3(P, n=40):
    """Catmull-Rom pisteiden läpi."""
    P = np.asarray(P, float)
    E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(E) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = E[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def _putki(P, r, sivuja=16, kiinni=False):
    """Putken kärjet ja tahot (kehon akselit). r luku tai taulukko."""
    P = np.asarray(P, float)
    n = len(P)
    r = np.broadcast_to(np.asarray(r, float), (n,))
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if kiinni else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros((n, 3))
    u = np.array([1.0, 0, 0]) if abs(T[0, 0]) < .8 else np.array([0, 1.0, 0])
    for i in range(n):
        u = u - T[i] * (u @ T[i])
        u /= np.linalg.norm(u)
        N[i] = u
    B = np.cross(T, N)
    a = np.linspace(0, 2 * np.pi, sivuja, endpoint=False)
    V = (P[:, None] + r[:, None, None] * (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)
    F = []
    for i in range(n if kiinni else n - 1):
        j = (i + 1) % n
        for q in range(sivuja):
            w = (q + 1) % sivuja
            F.append((i * sivuja + q, i * sivuja + w, j * sivuja + w, j * sivuja + q))
    if not kiinni:
        for e, s in ((0, -1), (n - 1, 1)):
            k = len(V)
            V = np.vstack([V, P[e]])
            for q in range(sivuja):
                w = (q + 1) % sivuja
                F.append((e * sivuja + q, e * sivuja + w, k, k) if s > 0 else (e * sivuja + w, e * sivuja + q, k, k))
    return V, F


def _kasaa(osat):
    V, F, n = [], [], 0
    for v, f in osat:
        V.append(np.asarray(v, float))
        F += [tuple(q + n for q in t) for t in f]
        n += len(v)
    return np.vstack(V), F


def _laatikko(kes, puolet, R=np.eye(3), viiste=0):
    K_ = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * puolet
    return K_ @ R.T + kes, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _levy(yz, x, paks):
    """Tasainen levy: ääriviiva (y, z) ja paksuus sivusuunnassa."""
    n = len(yz)
    V = np.concatenate([np.column_stack([np.full(n, x + s * paks / 2), yz]) for s in (-1, 1)])
    return V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]


def _lenkki(jako=.0127):
    """4K: oikea ketjun lenkki: kaksi kahdeksikon muotoista kylkilevyä, tapit molemmissa päissä ja rulla niiden välissä. Laatikot näyttivät lähikuvassa palikoilta."""
    r, c, a = .0042, jako / 2, np.linspace(-1.95, 1.95, 11)
    paa = np.column_stack([r * np.sin(a), c + r * np.cos(a)])
    yz = np.vstack([paa, [[.0029, 0]], paa[::-1] * [1, -1], [[-.0029, 0]]])
    O = [_levy(yz, sx * .0032, .0010) for sx in (1, -1)]
    O += [_putki([[-.0044, 0, z], [.0044, 0, z]], .0019, 10) for z in (c, -c)]
    return _kasaa(O + [_putki([[-.0021, 0, c], [.0021, 0, c]], .0038, 14)])


def _rengas(R, r, x=0.0, n=96, sivuja=14, litis=1.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V, F = _putki(np.stack([np.full(n, x), R * np.cos(a), R * np.sin(a)], 1), r, sivuja, True)
    if litis != 1:
        V[:, 0] = x + (V[:, 0] - x) * litis
    return V, F


def _kaarilevy(R, a0, a1, lev, n=60, kaari=.012):
    """Lokasuoja: kaareva peltikaista renkaan ympärillä (kulmat ylhäältä eteenpäin)."""
    a = np.linspace(a0, a1, n)
    u = np.linspace(-1, 1, 9)
    V = np.array([[lev * x, (R - kaari * x * x + d) * math.cos(t), (R - kaari * x * x + d) * math.sin(t)] for d in (0, .0014) for t in a for x in u])
    F, w = [], len(u)
    for k in (0, 1):
        o = k * n * w
        for i in range(n - 1):
            for j in range(w - 1):
                q = (o + i * w + j, o + i * w + j + 1, o + (i + 1) * w + j + 1, o + (i + 1) * w + j)
                F.append(q if k else q[::-1])
    return V, F


def _kuori(P):
    """Pisteiden kupera kuori vastapäivään: indeksit."""
    I = sorted(range(len(P)), key=lambda i: tuple(P[i]))
    r = []
    for J in (I, I[::-1]):
        q = []
        for i in J:
            while len(q) > 1 and np.cross(P[q[-1]] - P[q[-2]], P[i] - P[q[-1]]) <= 0:
                q.pop()
            q.append(i)
        r += q[:-1]
    return r


def lenkin_suunta(p):
    """Ketjun lenkkien suunnat paikoista. 4K: naapurien välinen suunta, jolloin lenkkien päät osuvat mutkassakin samaan tappiin."""
    if TARKKA:
        return np.vstack([p[1:2] - p[:1], p[2:] - p[:-2], p[-1:] - p[-2:-1]])
    return np.vstack([p[1:] - p[:-1], p[-1:] - p[-2:-1]])


class Pyora:
    def __init__(self, mitat, vari=(.30, .012, .010)):
        self.m = m = mitat
        self.osat = []
        A_ = dict(maali=_aine("Pyoran maali", vari, .28, 0, .9), kromi=_aine("Kromi", (.62, .63, .65), .18, 1.0), kumi=_aine("Kumi", (.018, .017, .016), .75, 0, 0, .5), sivu=_aine("Renkaan kylki", (.52, .43, .30), .7),
                  nahka=_aine("Nahka", (.145, .062, .026), .5, 0, .1, .4, 500), musta=_aine("Musta metalli", (.03, .03, .032), .4, .8), pelti=_aine("Lokasuoja", vari, .3, 0, .9))
        self.juuri = bpy.data.objects.new("pyora", None)
        bpy.context.scene.collection.objects.link(self.juuri)
        self.ohjaus = self._tyhja("ohjaus", self.juuri, A.OHJ_P)
        self.taka, self.etu = self._tyhja("takapyora", self.juuri, A.TAKA), self._tyhja("etupyora", self.ohjaus, A.ETU, A.OHJ_P)
        self.kampi = self._tyhja("kampi", self.juuri, A.KESKIO)
        # --- runko ---
        ak = lambda y: A.OHJ_P + A.OHJ_A * ((y - A.OHJ_P[1]) / A.OHJ_A[1])            # ohjausakselin piste korkeudella y
        sat = lambda s: A.KESKIO + m.satulasuunta * s
        KL, YL, AL = sat(.555), ak(.862), ak(.752)
        O = [_putki([A.KESKIO, sat(.60)], .0143), _putki([KL - m.satulasuunta * .012, YL - A.OHJ_A * .02], .0135), _putki([AL + A.OHJ_A * .012, A.KESKIO], .0158), _putki([ak(.728), ak(.886)], .0182),
             _putki([A.KESKIO + [-.036, 0, 0], A.KESKIO + [.036, 0, 0]], .0205)]
        for sg in (1, -1):
            O.append(_putki(_kayra3([A.KESKIO + [sg * .020, 0, -.016], A.KESKIO + [sg * .034, .012, -.16], A.TAKA + [sg * .058, 0, .015]], 8), np.interp(np.linspace(0, 1, 17), [0, 1], [.0098, .0068])))
            O.append(_putki(_kayra3([KL + [sg * .013, 0, 0], KL * .55 + A.TAKA * .45 + [sg * .040, .02, 0], A.TAKA + [sg * .058, .010, .003]], 8), .0066))
            if TARKKA:                                                                      # takahaarukan pää: pyöristetty levy akselin ympärillä, ja akselissa mutteri
                yz = np.concatenate([np.array(k_) + r_ * np.column_stack([np.cos(q_), np.sin(q_)]) for k_, r_ in (((0, 0), .0150), ((.013, .007), .0085), ((.0, .021), .0080)) for q_ in [np.linspace(0, 2 * np.pi, 40, endpoint=False)]])
                yz = yz[_kuori(yz)]
                v_, f_ = _levy(yz + A.TAKA[1:], A.TAKA[0] + sg * .058, .0056)
                O.append((v_, f_))
            else:
                O.append(_laatikko(A.TAKA + [sg * .058, .0, .004], [.0028, .017, .020]))
        self._osa("runko", _kasaa(O), A_["maali"], self.juuri)
        # helat: muhvit, satulatolppa, keskiön laakerit
        O = [_putki([sat(.560), sat(np.linalg.norm(m.satula - A.KESKIO) - .045)], .0125), _putki([sat(.560), sat(.606)], .0172), _putki([ak(.722), ak(.734)], .0205), _putki([ak(.880), ak(.894)], .0205)]
        O += [_putki([A.TAKA + [-.072, 0, 0], A.TAKA + [.072, 0, 0]], .0055), _putki([A.KESKIO + [-.062, 0, 0], A.KESKIO + [.062, 0, 0]], .009)]
        if TARKKA:
            O += [_putki([A.TAKA + [sg * .0608, 0, 0], A.TAKA + [sg * x_, 0, 0]], r_, n_) for sg in (1, -1) for x_, r_, n_ in ((.0622, .0112, 24), (.0690, .0092, 6))]
        self._osa("helat", _kasaa(O), A_["kromi"], self.juuri)
        self._satula(A_)
        # --- ohjaus ---
        kr = ak(.722)
        O = [_putki([kr + [-.052, 0, 0], kr + [.052, 0, 0]], .0125)]
        for sg in (1, -1):
            O.append(_putki(_kayra3([kr + [sg * .050, .004, 0], kr * .45 + A.ETU * .55 + [sg * .054, 0, -.022], A.ETU + [sg * .056, .10, -.030], A.ETU + [sg * .056, 0, 0]], 12), np.interp(np.linspace(0, 1, 37), [0, 1], [.0125, .0068])))
        self._osa("haarukka", _kasaa(O), A_["maali"], self.ohjaus, A.OHJ_P)
        ka, a_ = m.kahva, m.kahva_a
        stem = ak(.985)
        puristin = np.array([0, 1.000, stem[2] + .075])
        O = [_putki([ak(.890), stem], .0112), _putki(_kayra3([stem - A.OHJ_A * .012, stem + [0, .010, .030], puristin], 8), .0115), _putki([puristin + [-.022, 0, 0], puristin + [.022, 0, 0]], .0172)]
        puol = [puristin, puristin + [.070, .003, .008], [.150, 1.030, puristin[2] + .012], ka - a_ * .092, ka - a_ * .060, ka, ka + a_ * .066]
        puol = _kayra3(puol, 10)
        tanko = np.vstack([(puol * [-1, 1, 1])[::-1][:-1], puol])
        O.append(_putki(tanko, .0111))
        O += [_putki([A.ETU + [-.070, 0, 0], A.ETU + [.070, 0, 0]], .0055)]
        self._osa("tanko", _kasaa(O), A_["kromi"], self.ohjaus, A.OHJ_P)
        O = []
        for sg in (1, -1):
            S = [sg, 1, 1]
            u = np.linspace(-.062, .070, 45)
            O.append(_putki([(ka + a_ * q) * S for q in u], A.KAHVA_SADE - .0006 * (np.sin(u * 900) > 0) + np.where(np.abs(u - .004) > .0635, .0012, 0)))
        self._osa("kahvat", _kasaa(O), A_["kumi"], self.ohjaus, A.OHJ_P)
        # lamppu ja kello
        self.lamppu_p = kr + np.array([0, .070, .105])
        n_ = 28
        a = np.linspace(0, np.pi / 2, 10)
        prof = [(-.055 * math.cos(x) + .0, .036 * math.sin(x)) for x in a] + [(.012, .0385), (.016, .0385)]
        self._osa("lampun kuori", _putki([self.lamppu_p + [0, 0, z] for z, _ in prof], [max(r, .0006) for _, r in prof], n_), A_["kromi"], self.ohjaus, A.OHJ_P)
        self._osa("lampun varsi", _putki([kr + [0, .0, .008], kr + [0, .035, .055], self.lamppu_p + [0, -.030, -.020]], .005), A_["musta"], self.ohjaus, A.OHJ_P)
        ml, s, ul = uusi("Lampun lasi")
        teho = s.arvo("teho", 0)
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.8, .78, .7), "Roughness": .15, "Coat Weight": 1.0, "Emission Color": (1, .80, .52), "Emission Strength": teho})
        s.t.links.new(b.outputs[0], ul.inputs[0])
        self.lasi = ml
        self._osa("lampun lasi", _putki([self.lamppu_p + [0, 0, .0150], self.lamppu_p + [0, 0, .0185]], [.0345, .030], n_), ml, self.ohjaus, A.OHJ_P)
        L = bpy.data.lights.new("Pyoran valo", "SPOT")
        L.spot_size, L.spot_blend, L.shadow_soft_size, L.color, L.energy = math.radians(46), .75, .03, (1.0, .80, .55), 0
        lo = bpy.data.objects.new("Pyoran valo", L)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = self.ohjaus
        lo.location = C @ (self.lamppu_p + [0, 0, .035] - A.OHJ_P)
        d = C @ np.array([0, -.16, 1.0])
        from mathutils import Vector
        lo.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
        self.valo = L
        # --- pyörät ---
        for ob, taka in ((self.taka, 1), (self.etu, 0)):
            self._pyora(ob, A_, taka)
        # lokasuojat (pellit runkoon ja ohjaukseen)
        V, F = _kaarilevy(.372, math.radians(-90), math.radians(28), .027)
        self._osa("takalokasuoja", (V + A.TAKA, F), A_["pelti"], self.juuri)
        V, F = _kaarilevy(.372, math.radians(-88), math.radians(28), .027)
        self._osa("etulokasuoja", (V + A.ETU, F), A_["pelti"], self.ohjaus, A.OHJ_P)
        O = []
        for kes, ks in ((A.TAKA, (-84, -48)), (A.ETU, (-80,))):
            for q in ks:
                e = kes + [0, .366 * math.cos(math.radians(q)), .366 * math.sin(math.radians(q))]
                for sg in (1, -1):
                    O.append(((kes + [sg * .062, 0, 0], e + [sg * .025, 0, 0]), kes is A.ETU))
        self._osa("tuet", _kasaa([_putki(p, .0019, 8) for p, e in O if not e]), A_["kromi"], self.juuri)
        self._osa("etutuet", _kasaa([_putki(p, .0019, 8) for p, e in O if e]), A_["kromi"], self.ohjaus, A.OHJ_P)
        # --- kampi, eturatas, polkimet ---
        self.r1, self.r2, self.kx = 40 * .0127 / (2 * np.pi), 17 * .0127 / (2 * np.pi), -.046
        O = [self._ratas(self.r1, 40, self.kx, .0022)]
        for k in range(5):
            t = 2 * np.pi * k / 5 + .3
            O.append(_putki([[self.kx, 0, 0], [self.kx, self.r1 * .86 * math.cos(t), self.r1 * .86 * math.sin(t)]], .0052, 8))
        for sg, va in ((1, 0), (-1, np.pi)):
            e = np.array([0, math.cos(va), math.sin(va)]) * A.KAMPI
            O.append(_putki([[sg * .060, 0, 0], [sg * .066, 0, 0] + e * .5, [sg * .072, 0, 0] + e], [.0135, .0100, .0118], 14))
            O.append(_putki([[sg * .064, 0, 0] + e, [sg * (A.POLJIN_X + .050), 0, 0] + e], .0052, 10))
        self._osa("kammet", _kasaa(O), A_["kromi"], self.kampi)
        self.polkimet = []
        for sg, nimi in ((1, "L"), (-1, "R")):
            p = self._tyhja(f"poljin{nimi}", self.juuri, [0, 0, 0])
            p.location = (0, 0, 0)
            O = [_laatikko([0, 0, sz * .034], [.047, A.POLJIN_PAKS * .92, .010]) for sz in (1, -1)]
            self._osa("polkimen kumit", _kasaa(O), A_["kumi"], p)
            O = [_putki([[-.050, 0, 0], [.050, 0, 0]], .0085, 12)] + [_laatikko([sx * .0485, 0, 0], [.0018, A.POLJIN_PAKS * .75, .046]) for sx in (1, -1)]
            self._osa("polkimen runko", _kasaa(O), A_["kromi"], p)
            self.polkimet.append(p)
        self._ketju(A_)

    # ----- osat -----
    def _tyhja(self, nimi, vanhempi, paikka, vp=None):
        o = bpy.data.objects.new(nimi, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = vanhempi
        o.location = C @ (np.asarray(paikka, float) - (0 if vp is None else np.asarray(vp, float)))
        return o

    def _osa(self, nimi, VF, mat, vanhempi, origo=None):
        V, F = VF
        V = np.asarray(V, float) - (0 if origo is None else np.asarray(origo, float))
        me = bpy.data.meshes.new(nimi)
        me.from_pydata([tuple(p) for p in V @ C.T], [], [t if t[2] != t[3] else t[:3] for t in F])
        me.validate()
        me.shade_smooth()
        ob = bpy.data.objects.new(nimi, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(mat)
        k = ob.modifiers.new("Reunat", "EDGE_SPLIT")
        k.split_angle = math.radians(38)
        ob.parent = vanhempi
        self.osat.append(ob)
        return ob

    def _ratas(self, r, z, x, paks):
        """Hammasratas: kehä ja hampaat."""
        n = z * 4
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ru = r + np.tile([-.0035, .0010, .0042, .0010], z)
        V = np.vstack([np.stack([np.full(n, x + s * paks), q * np.cos(a), q * np.sin(a)], 1) for s in (-.5, .5) for q in (ru, np.full(n, r * .80))])
        F = []
        for i in range(n):
            j = (i + 1) % n
            F += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
        return V, F

    def _pyora(self, ob, A_, taka):
        self._osa("rengas", _rengas(.3275, .0175, n=128), A_["kumi"], ob)
        self._osa("kylki", _rengas(.3225, .0168, n=128, litis=1.10), A_["sivu"], ob)
        self._osa("vanne", _rengas(.3040, .0110, n=128, litis=1.25), A_["kromi"], ob)
        nr = .030 if taka else .019
        O = [_putki([[-.040, 0, 0], [-.034, 0, 0], [-.030, 0, 0], [.030, 0, 0], [.034, 0, 0], [.040, 0, 0]], [nr * .5, nr * 1.25, nr * .85, nr * .85, nr * 1.25, nr * .5], 20)]
        r = np.random.default_rng(3)
        for i in range(36):
            sg = 1 if i % 2 else -1
            t = 2 * np.pi * i / 36
            kaanto = (1 if i % 4 < 2 else -1) * np.radians(62)
            O.append(_putki([[sg * .033, nr * 1.15 * math.cos(t + kaanto), nr * 1.15 * math.sin(t + kaanto)], [sg * .004, .296 * math.cos(t), .296 * math.sin(t)]], .00115, 6))
        O.append(_putki([[0, .283, 0], [0, .325 - .03, 0]], .0022, 6))
        self._osa("napa ja pinnat", _kasaa(O), A_["kromi"], ob)
        if taka:
            self._osa("takaratas", self._ratas(17 * .0127 / (2 * np.pi), 17, -.046, .0022), A_["musta"], ob)

    def _satula(self, A_):
        """Leveä nahkasatula: muoto profiilista (leveys ja korkeus pituuden mukaan)."""
        m = self.m
        z = np.linspace(-.135, .150, 34)
        lev = np.interp(z, [-.135, -.120, -.085, -.03, .03, .09, .135, .150], [.050, .082, .096, .080, .044, .026, .021, .010])
        kor = np.interp(z, [-.135, -.10, -.04, .04, .11, .150], [.006, .012, .002, -.004, .002, -.008])
        V, F, w = [], [], 21
        u = np.linspace(-1, 1, w)
        for i in range(len(z)):
            for x in u:
                V.append([lev[i] * np.sin(x * np.pi / 2) * 1.0, kor[i] - .050 * (1 - np.cos(x * np.pi / 2)) ** 1.25 * (lev[i] / .096) ** .35 - .004 * (abs(x) < .12), z[i]])
        for i in range(len(z) - 1):
            for j in range(w - 1):
                F.append((i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1))
        ob = self._osa("satula", (np.array(V) + m.satula, F), A_["nahka"], self.juuri)
        p = ob.modifiers.new("Paksuus", "SOLIDIFY")
        p.thickness, p.offset = .006, -1
        self.satula = ob
        O = []
        for sg in (1, -1):
            O.append(_putki(_kayra3([m.satula + [sg * .014, -.030, .125], m.satula + [sg * .020, -.052, .05], m.satula + [sg * .024, -.052, -.05], m.satula + [sg * .048, -.026, -.115]], 8), .0035, 8))
            ko = m.satula + np.array([sg * .050, -.030, -.092])
            q = np.linspace(0, 6 * 2 * np.pi, 120)
            O.append(_putki(np.stack([ko[0] + .013 * np.cos(q), ko[1] - .042 * q / q[-1], ko[2] + .013 * np.sin(q)], 1), .0021, 6))
        O.append(_putki([m.satula + [-.050, -.075, -.092], m.satula + [.050, -.075, -.092]], .004, 8))
        O.append(_putki([m.satula + [0, -.075, -.092], m.satula + [0, -.058, -.02]], .005, 8))
        O.append(_putki([m.satula + [-.03, -.056, -.018], m.satula + [.03, -.056, -.018]], .0105, 12))
        self._osa("satulan jouset", _kasaa(O), A_["kromi"], self.juuri)

    ketju_irti = None                                                       # t -> (valahdus m, maan korkeus): ketju on pudonnut eturattaalta

    def _ketju(self, A_):
        """Lenkit kulkevat rataspolkua pitkin; siirtymä = kammen kierto * rattaan säde."""
        c1, c2 = A.KESKIO, A.TAKA
        d = c2 - c1
        D = np.hypot(d[1], d[2])
        phi = math.atan2(d[1], -d[2])                                       # taakse vievän suoran nousu
        be = math.asin((self.r1 - self.r2) / D)
        e = np.array([0, d[1], d[2]]) / D
        nor = np.array([0, e[2], -e[1]]) * (-1 if e[2] > 0 else 1)
        nor = nor if nor[1] > 0 else -nor                                    # ylöspäin
        ylos, alas = nor * math.cos(be) - e * math.sin(be) * -1 * -1, None
        t1 = lambda s: (nor * s * math.cos(be) + e * math.sin(be) * 1)
        # ylätangentti rattaalta 1 rattaalle 2, puolikaari takana, alatangentti, puolikaari edessä
        a, b = c1 + t1(1) * self.r1, c2 + t1(1) * self.r2
        c, f = c2 + t1(-1) * self.r2, c1 + t1(-1) * self.r1
        P = [a + (b - a) * q for q in np.linspace(0, 1, 40, endpoint=False)]
        def kaari(k, r, u, v, suunta):
            w0, w1 = math.atan2(u[1], u[2]), math.atan2(v[1], v[2])
            while suunta * (w1 - w0) < 0:
                w1 += suunta * 2 * np.pi
            return [k + np.array([0, math.sin(w), math.cos(w)]) * r for w in np.linspace(w0, w1, 40, endpoint=False)]
        s_ = 1 if np.cross(t1(1), e)[0] < 0 else -1
        P += kaari(c2, self.r2, t1(1), t1(-1), 1)
        P += [c + (f - c) * q for q in np.linspace(0, 1, 40, endpoint=False)]
        P += kaari(c1, self.r1, t1(-1), t1(1), 1)
        P = np.array(P + [P[0]])
        P[:, 0] = self.kx
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.kp, self.ks, self.kn = P, s, int(round(s[-1] / .0127))
        jako = s[-1] / self.kn
        U = np.concatenate([_laatikko([sx * .0032, 0, 0], [.0006, .0036, .0072])[0] for sx in (1, -1)] + [_laatikko([0, 0, .5 * .0127], [.0030, .0032, .0032])[0]])
        self.kl, self.kj = U, jako
        F = []
        for k in range(self.kn * 3):
            F += [tuple(q + 8 * k for q in t) for t in _laatikko([0, 0, 0], [1, 1, 1])[1]]
        if TARKKA:
            U, F1 = _lenkki()
            self.kl, F = np.asarray(U), [tuple(q + len(U) * k for q in t) for k in range(self.kn) for t in F1]
        self.ketju = self._osa("ketju", (self._ketjun_paikat(0.0), F), A_["musta"], self.juuri)

    def _ketjun_paikat(self, siirto, irto=0.0, maa=.012):
        """irto (m): kuinka paljon eturattaalta pudonnut ketju on valahtanut; takana se jää rattaalle, edessä se kasautuu maahan."""
        q = (np.arange(self.kn) * self.kj - siirto) % self.ks[-1]

        def f(x):
            p = np.stack([np.interp(x % self.ks[-1], self.ks, self.kp[:, i]) for i in range(3)], 1)
            if irto > 0:
                z0, z1 = A.TAKA[2], A.KESKIO[2]
                w = np.clip((p[:, 2] - z0) / (z1 - z0), 0, 1.2)
                p[:, 1] = np.maximum(p[:, 1] - 1.7 * w ** .8 * irto, np.minimum(p[:, 1], maa + .006 * (1 + np.sin(x * 61)) * (w > .1)))
                p[:, 2] = z0 + (p[:, 2] - z0) * (1 - .42 * min(irto / .30, 1) * w)
                p[:, 0] += .030 * min(irto / .30, 1) * w * np.sin(x * 17)
            return p
        return self._lenkit(f(q), f(q + .004) - f(q - .004))

    def _lenkit(self, p, e):
        """Lenkkien kärjet: p = lenkkien paikat, e = lenkin suunta."""
        e = e / np.linalg.norm(e, axis=1, keepdims=True)
        n = np.cross(e, [1.0, 0, 0])
        lev = np.where(np.arange(self.kn) % 2, 1.0, .72)
        L = self.kl
        return (p[:, None] + L[None, :, 0:1] * np.array([1.0, 0, 0]) * lev[:, None, None] + L[None, :, 1:2] * n[:, None] * np.where(np.arange(self.kn) % 2, 1.0, self.lenkin_vyotaro)[:, None, None] + L[None, :, 2:3] * e[:, None]).reshape(-1, 3)

    lenkin_vyotaro = 1.0                                                    # joka toisen lenkin korkeus: lähikuvassa alle 1, jotta ketju näyttää lenkeiltä eikä vaijerilta
    ketju_poikki = None                                                     # t -> (paikat, suunnat): ketju on katkennut (katkaise)

    def katkaise(self, hetki, t, kampi, maa, kohta=.23, siemen=4):
        """Ketju katkeaa hetkellä `hetki` ylhäältä vetävältä puolelta (kohta = matka eturattaan laelta taakse) ja putoaa omalla painollaan: lenkit ovat massoja, joiden väli ei veny, ratas ja lumi (korkeus maa pyörän koordinaatistossa) ottavat vastaan.
        Takarattaalle jäänyt osa pysyy hampaissa, joten molemmat päät jäävät roikkumaan ja loppu makaa hangella."""
        n, dt, C1, C2 = self.kn, 1 / 960, A.KESKIO, A.TAKA
        ka = np.interp(hetki, t, kampi)
        q = (np.arange(n) * self.kj - ka * self.r1) % self.ks[-1]
        jar = np.argsort((q - kohta) % self.ks[-1])                          # katkenneesta päästä taakse, takarattaan ympäri, alas ja eturattaan ympäri toiseen päähän
        q = q[jar]
        p = np.stack([np.interp(q, self.ks, self.kp[:, i]) for i in range(3)], 1)
        r = np.random.default_rng(siemen)
        kiinni = (np.hypot(p[:, 1] - C2[1], p[:, 2] - C2[2]) < self.r2 + .002) & (p[:, 2] < C2[2] + .012)
        a, b = np.flatnonzero(kiinni)[[0, -1]]
        s = np.arange(n) * self.kj
        v = np.zeros((n, 3))
        w = np.clip(1 - s / (a * self.kj), 0, 1)[:, None]                     # jännitys laukeaa: takapää sinkoaa taakse ja ylös, etupää eteen rattaan yli
        v += w ** 1.5 * [-.5, 2.3, -2.6]
        w = np.clip(1 - (s[-1] - s) / .30, 0, 1)[:, None]
        v += w ** 1.2 * [-.10, 1.5, 2.4]
        v[:, 0] += r.normal(0, .05, n)
        v[kiinni] = 0
        vapaa = np.where(kiinni, 0.0, 1.0)
        # sivulle: ylhäältä putoava pää menee takahaarukan putken ulkopuolelta, ei sen läpi
        sivu = np.where(np.arange(n) < a, -.036 * np.clip((a - np.arange(n)) * self.kj / .05, 0, 1), 0.0)
        mutka = -.045 + .040 * np.sin(np.linspace(0, 15, n)) + .012 * np.sin(np.linspace(0, 41, n))      # hangella ketju makaa mutkilla
        ed, X, m = p - v * dt, [], int(math.ceil((t[-1] - hetki + .1) / dt))
        par = [np.arange(0, n - 1, 2), np.arange(1, n - 1, 2)]
        for k in range(m):
            X.append(p.copy()) if k % 8 == 0 else None
            u = (p - ed) * .9985
            maassa = p[:, 1] < maa + .0065
            u[maassa] *= [.90, .5, .90]                                       # lumi jarruttaa heti
            u[:, 1] -= 9.81 * dt * dt
            ed, p = p, p + u * vapaa[:, None]
            x0 = np.where(np.arange(n) < a, self.kx + sivu * min(k * dt / .05, 1), np.where(p[:, 2] < -.075, self.kx + mutka * np.clip((C1[1] - p[:, 1]) / .18, 0, 1), self.kx))
            p[:, 0] += (x0 - p[:, 0]) * .03 * vapaa
            for _ in range(24):
                for i in par:
                    d = p[i + 1] - p[i]
                    L = np.linalg.norm(d, axis=1)
                    wa, wb = vapaa[i], vapaa[i + 1]
                    g = (d * ((L - self.kj) / L / np.maximum(wa + wb, 1e-9))[:, None])
                    p[i] += g * wa[:, None]
                    p[i + 1] -= g * wb[:, None]
                y, z = p[:, 1] - C1[1], p[:, 2] - C1[2]
                L = np.hypot(y, z)
                k_ = np.where((L < self.r1) & (vapaa > 0), self.r1 / np.maximum(L, 1e-6), 1.0)
                p[:, 1], p[:, 2] = C1[1] + y * k_, C1[2] + z * k_
                p[:, 1] = np.maximum(p[:, 1], maa + .004)
        X = np.array(X)

        def paikat(t_):
            if t_ < hetki:
                return None
            j = min((t_ - hetki) / dt / 8, len(X) - 1.001)
            i = int(j)
            q = X[i] * (1 - j + i) + X[i + 1] * (j - i)
            return q, lenkin_suunta(q)
        self.ketju_poikki, self.ketju_X = paikat, X
        return X

    NOJA = -.10                                                       # seisontatuellaan pyörä kallistuu tukensa puolelle (vasemmalle)

    def tuki(self, maassa=0.0):
        """Seisontatuki alhaalla vasemmalla. Sen jalka lepää maassa silloin, kun pyörä on kallistunut kulman NOJA verran; maassa = kuinka paljon ylempänä (+) maa on tuen kuin renkaiden kohdalla."""
        y = lambda x: x * math.tan(-self.NOJA) + maassa + .0085
        O = [_putki([A.KESKIO + [.03, -.035, -.055], [.175, y(.175), -.075]], .0075, 10), _putki([[.168, y(.168), -.075], [.205, y(.205), -.075]], .0085, 10)]
        self._osa("seisontatuki", _kasaa(O), bpy.data.materials["Kromi"], self.juuri)

    @classmethod
    def seisova(cls, o, x, y, kulma, pinta, painuu=.004):
        """Pyörä seisontatuellaan: molemmat renkaat ja tuen jalka lasketaan maan oikeaan pintaan, ja pyörä nojaa tukeensa. pinta(x, y) = maan korkeus, painuu = kuinka syvälle lumeen tai kuraan ne vajoavat, (x, y) = missä satula ja ohjaustanko ovat; renkaat ovat siitä 9 cm tuen vastakkaisella puolella.
        Niko 28.12.2026: pysäkillä pyörä leijui 8 cm ilmassa, koska korkeus oli arvattu luku. Se myös nojasi tuestaan poispäin."""
        import liike as M
        from hahmo import K
        luut, _ = K.lue_luusto(K.lue_keho("aikuinen")["v"].astype(float))
        p, n, e = cls(A.Mitat(luut, .012)), len(o.t), type("E", (), {})()
        c, s = math.cos(kulma), math.sin(kulma)
        x, y = x + .9 * math.sin(cls.NOJA) * c, y + .9 * math.sin(cls.NOJA) * s
        z = lambda sivu, eteen: float(np.asarray(pinta(x + sivu * c + eteen * s, y + sivu * s - eteen * c), float))
        zt, ze, zs = z(0, A.TAKA[2]), z(0, A.ETU[2]), z(.187, -.075)
        vali = A.ETU[2] - A.TAKA[2]
        z0 = zt - (ze - zt) * A.TAKA[2] / vali
        e.t, e.kampi, e.matka, e.ohjaus = o.t, np.full(n, .9), np.zeros(n), np.full(n, -.22)
        e.X = np.tile([x, z0 - painuu, -y], (n, 1))
        e.B = np.tile(M.Ry(np.array(kulma)) @ A._rx(np.array(-math.atan2(ze - zt, vali))) @ A._rz(np.array(cls.NOJA)), (n, 1, 1))
        p.esita(o, e, o.ruudut)
        p.tuki(zs - z0 - (ze - zt) * -.075 / vali)
        p.asento = e
        return p

    # ----- liike -----
    def esita(self, o, e, ruudut):
        """e: ajo.Ajo. Kaikki kierrot avainkehyksinä, joten liike-epäterävyys lasketaan oikein."""
        from hahmo import Ihminen
        n = len(ruudut)

        def aja(ob, **k):
            a = bpy.data.actions.new(ob.name)
            ob.animation_data_create()
            for polku, v in k.items():
                Ihminen._kayra(a, polku, ruudut, np.asarray(v, float))
            ob.animation_data.action = a
            if len(a.slots):
                ob.animation_data.action_slot = a.slots[0]

        def kvat(R):
            out, ed = [], None
            for r in R:
                q = Matrix((C @ r @ C.T).tolist()).to_quaternion()
                if ed is not None and q.dot(ed) < 0:
                    q = -q
                ed = q
                out.append(list(q))
            return np.array(out)
        self.juuri.rotation_mode = self.ohjaus.rotation_mode = "QUATERNION"
        aja(self.juuri, location=e.X @ C.T, rotation_quaternion=kvat(e.B))
        aja(self.ohjaus, rotation_quaternion=kvat(A.ohjauskierto(e.ohjaus)[0]))
        nolla = np.zeros(n)
        w = e.matka / A.R_PYORA
        for ob, x in ((self.taka, w), (self.etu, w), (self.kampi, e.kampi)):
            aja(ob, rotation_euler=np.stack([x, nolla, nolla], 1))
        for ob, sg, va in zip(self.polkimet, (1, -1), (0, np.pi)):
            P = self.m.poljin(e.kampi + va) * [sg, 1, 1]
            aja(ob, location=P @ C.T, rotation_euler=np.stack([self.m.nilkkakulma(e.kampi + va), nolla, nolla], 1))
        vauhti = np.gradient(e.matka, e.t) if n > 1 else np.zeros(n)

        def paiv(t, i):
            po = self.ketju_poikki(t) if self.ketju_poikki else None
            V = (self._lenkit(*po) if po else self._ketjun_paikat(e.kampi[i] * self.r1, *(self.ketju_irti(t) if self.ketju_irti else ()))) @ C.T
            self.ketju.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
            self.ketju.data.update()
            x = float(np.clip(vauhti[i] / 6.0, 0, 1.5))                          # dynamo: valo kirkastuu vauhdin mukaan
            x *= getattr(self, "dynamo", 1)                                       # dynamo = 0: päivänvalossa lamppu ei saa tehdä läiskää lumelle
            self.valo.energy = 260 * x ** 1.6
            self.lasi.node_tree.nodes["teho"].outputs[0].default_value = 30 * x ** 1.6
        o.joka(paiv)
