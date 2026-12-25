"""Otoksen runko: aika, kamera avainruutuina, joka ruudun päivitykset, voikukat, renderi."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import keho as K
import levytys as LV
import liike as M
import nayttamo as N
import paikat as Q

_a = LV.data("ajat")
AJAT, TAHDIT = _a["ajat"], {int(k): v for k, v in _a["tahdit"].items()}
_i = LV.data("iskut")                       # analysis/iskut.py: iskut äänestä, ei koodista
PUOLET, ISOT = {float(k): v for k, v in _i["puolitahdit"].items()}, _i["isot"]
SYKE, KUTSUT = _i.get("syke", []), _i.get("kutsut", [])                                                      # bassojen näppäykset ja patarummun kutsut


def T(nimi, loppu=False):
    return AJAT[nimi]["loppu" if loppu else "t"]


def alukkeet(nimi):
    """Äänestä mitatut alukkeet jakson sisällä (loppuiskun kolme iskua, huokaukset): ele OSUU näihin, ei ala niistä."""
    return AJAT[nimi]["alukkeet"]


def irrotus(nimi):
    """Katkon todellinen alku: hetki, jolla orkesteri irrottaa (analysis/iskut.py), ei seuraava tahtiviiva."""
    return _i.get("irrotukset", {}).get(nimi, T(nimi))


def tahti(x):
    """Tahdin (murto-osin) aika sekunteina."""
    if float(x) in PUOLET:
        return PUOLET[float(x)]
    i = int(math.floor(x))
    a, b = TAHDIT[i], TAHDIT.get(i + 1, TAHDIT[i] + 1.36)
    return a + (b - a) * (x - i)


def puolinuotit(t0, t1):
    out = [q for n in sorted(TAHDIT) for q in (tahti(n), tahti(n + .5))]
    return [q for q in out if t0 <= q <= t1]


def isku(a, b):
    """Vahvin äänestä mitattu isku tahtien a ja b välissä."""
    return max((q for q in ISOT if tahti(a) + .1 < q[0] < tahti(b) - .1), key=lambda q: q[1], default=(tahti((a + b) / 2), 0))[0]             # pehmeässä levytyksessä iskua ei aina ole: silloin välin puoliväli


def mh(x, y, z=0.0):
    """Blenderin piste -> kehon akselit."""
    return np.array([x, z, -y])


class Otos:
    def __init__(self, t0, t1, fps, ennen=.0):
        self.t0, self.t1, self.fps = t0, t1, fps
        self.n = int(round((t1 - t0) * N.FPS))
        self.ruudut = np.arange(1, self.n + 2)
        self.t = t0 + (self.ruudut - 1) / N.FPS
        self.s = N.tyhjenna()
        self.paivitykset, self.kam_fn, self.kohina_v = [], None, 1.0

    def ruutu(self, t):
        return 1 + (t - self.t0) * N.FPS

    def joka(self, fn):
        self.paivitykset.append(fn)

    def sile(self, x, s=.5):
        """Aikasarjan (n, k) tasoitus sekunteina."""
        return M.gauss(np.asarray(x, float), s * N.FPS)

    def kamera(self, fn, aukko=None, tarkennus=None, keinu=1.0):
        """fn(t, i) -> (paikka, kohde, polttoväli). tarkennus(t, i) -> piste. keinu: käsivaran pieni eläminen."""
        c = bpy.data.cameras.new("Kamera")
        o = bpy.data.objects.new("Kamera", c)
        self.s.collection.objects.link(o)
        self.s.camera = o
        c.clip_start, c.clip_end = .05, 60000
        P, R, L, D = [], [], [], []
        edel = None
        r = np.random.default_rng(abs(int(self.t0 * 10)))
        fa = r.uniform(0, 6.28, 9)
        for i, t in enumerate(self.t):
            p, k, l = fn(t, i)
            p, k = np.asarray(p, float), np.asarray(k, float)
            h = lambda a, q: math.sin(t * .43 * q + fa[a]) * .5 + math.sin(t * .97 * q + fa[a + 1]) * .3 + math.sin(t * 1.71 * q + fa[a + 2]) * .2
            d = np.linalg.norm(k - p)
            p = p + keinu * np.array([h(0, 1), h(3, 1), h(6, 1)]) * .010
            k = k + keinu * np.array([h(1, 1.1), h(4, 1.1), h(5, 1.1)]) * .0042 * d
            q = Vector(k - p).to_track_quat("-Z", "Y")
            if edel is not None and q.dot(edel) < 0:
                q = -q
            edel = q
            P.append(p)
            R.append(list(q))
            L.append(l)
            f = tarkennus(t, i) if tarkennus else k
            D.append(np.linalg.norm(np.asarray(f) - p))
        o.rotation_mode = "QUATERNION"
        a = bpy.data.actions.new("Kameraliike")
        o.animation_data_create()
        from hahmo import Ihminen
        Ihminen._kayra(a, "location", self.ruudut, np.array(P))
        Ihminen._kayra(a, "rotation_quaternion", self.ruudut, np.array(R))
        o.animation_data.action = a
        if len(a.slots):
            o.animation_data.action_slot = a.slots[0]
        self.kP, self.kL, self.kD, self.kam = np.array(P), L, D, o
        if hasattr(self, "karsi"):
            S = np.array([list(Quaternion(q) @ Vector((0, 0, -1))) for q in R])
            j = np.unique(np.linspace(0, len(P) - 1, 7).astype(int))
            self.puita = self.karsi(self.kP[j], S[j], [math.atan(18.0 / L[a] * 1.05) + .05 for a in j])
        if aukko:
            c.dof.use_dof = True
            c.dof.aperture_fstop = aukko
        def paiv(t, i):
            c.lens = L[i]
            if aukko:
                c.dof.focus_distance = D[i]
        self.joka(paiv)

    def renderoi(self, kansio, koko, nayte, valista=1, alku=0, loppu=None, loki=None, liike=True, vain=None):
        N.renderi(self.s, koko, nayte, liike=liike)
        N.kompositio(self.s, koko)
        self.s.view_settings.exposure = getattr(self, "valotus", 0)
        if getattr(self, "asetus", None):                          # valokerros: omat asetukset (valokerros.py)
            self.asetus()
        import time
        if getattr(self, "esirulla", None):                       # kangas lasketaan järjestyksessä alusta
            for q in range(self.esirulla[0], self.esirulla[1] + 1):
                self.s.frame_set(q)
        ruudut = vain if vain is not None else range(alku, self.n if loppu is None else loppu, valista)
        for i in ruudut:
            f = kansio / f"{i:05d}{getattr(self, 'paate', '.jpg')}"
            if vain is None and N.ehja(f):
                continue                                          # kankaan välivaiheet lasketaan seuraavan puuttuvan ruudun kohdalla
            t1 = time.time()
            if getattr(self, "esirulla", None):
                for q in range(getattr(self, "_edel", 0) + 1, int(self.ruudut[i])):
                    self.s.frame_set(q)
                self._edel = int(self.ruudut[i])
            self.s.frame_set(int(self.ruudut[i]))
            for fn in self.paivitykset:
                fn(self.t[i], i)
            osa = f.with_name(f"osa_{os.getpid()}{f.suffix}")             # ruutu saa oikean nimensä vasta valmiina: katkennut ajo ei jätä puolikasta ruutua, ja jatkaminen on turvallista
            self.s.render.filepath = str(osa)
            bpy.ops.render.render(write_still=True)
            os.replace(osa, f)
            if loki:
                print(f"{i} {time.time() - t1:.2f}", file=loki)


class Voikukat:
    """Voikukkia halkeamissa: oikea malli (Poly Haven), jokaisella syntyhetki; varsi nousee ja kukka aukeaa. pisteet: (x, y, z, t, koko)."""
    def __init__(self, pisteet, siemen=0, kesto=2.6):
        obs = [o for o in Q.malli("dandelion_01") if o.type == "MESH"]
        self.obs, self.p, self.kesto = [], pisteet, kesto
        r = np.random.default_rng(siemen)
        self.mallit = obs
        for o in obs:
            o.hide_render = True
        keltaiset = [o for o in obs if o.name.startswith(("dandelion_01_a_LOD0", "dandelion_01_b_LOD0"))]
        for k, (x, y, z, t, ko) in enumerate(pisteet):
            m = keltaiset[int(r.integers(0, len(keltaiset)))]
            q = m.copy()
            q.hide_render = False
            bpy.context.scene.collection.objects.link(q)
            b = np.array(m.bound_box)
            self.obs.append((q, np.array([x, y, z]), t, ko, r.uniform(0, 6.28), np.array([b[:, 0].mean(), b[:, 1].mean(), b[:, 2].min()]), r.uniform(-.12, .12, 2)))

    @staticmethod
    def _korkeus(o):
        b = np.array(o.bound_box)
        return b[:, 2].max() - b[:, 2].min()

    def paivita(self, t, i=0):
        from mathutils import Matrix
        for q, p, t0, ko, k, c, ka in self.obs:
            x = np.clip((t - t0) / self.kesto, 0, 1)
            if x <= 0:
                q.hide_render = True
                continue
            q.hide_render = False
            e = 1 - (1 - x) ** 3
            e = e * (1 + .10 * math.sin(x * math.pi) * (1 - x))
            s = ko * max(.02, e)
            h = ko * max(.02, x * x * (3 - 2 * x))
            tu = .035 * math.sin(t * 1.9 + k * 3) + .02 * math.sin(t * 3.1 + k)
            q.matrix_world = Matrix.Translation(tuple(p)) @ Matrix.Rotation(ka[0] + tu, 4, "X") @ Matrix.Rotation(ka[1] + tu * .6, 4, "Y") @ Matrix.Rotation(k, 4, "Z") @ Matrix.Diagonal((s, s, h, 1)) @ Matrix.Translation(tuple(-c))


class Hahtuva:
    """Voikukan hahtuvapallo: varsi, mykerö ja 190 siementä haiveneen. hajota(t, i) päästää siemenet ilmaan; ne leijuvat."""
    def __init__(self, paikka, korkeus=.17, sade=.024, siemen=1, n=190):
        from solmut import uusi
        r = np.random.default_rng(siemen)
        self.r, self.n = r, n
        m, s, ul = uusi("Hahtuva")
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.86, .85, .82), "Roughness": .5, "Specular IOR Level": .6, "Sheen Weight": .3})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: .5, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.95, .93, .88)})}).outputs[0], ul.inputs[0])
        mv = Q.m_yks("Varsi", (.14, .17, .05), .5)
        ms = Q.m_yks("Siemen", (.12, .07, .03), .6)
        self.c = np.asarray(paikka, float) + [0, 0, korkeus]
        z = np.linspace(0, 1, 12)
        Q.putki("varsi", np.stack([paikka[0] + .010 * np.sin(z * 2.2) - .010 * math.sin(2.2), paikka[1] + .004 * np.sin(z * 3) - .004 * math.sin(3), paikka[2] + z * korkeus], 1), .0017, mv, 8)
        i = np.arange(n) + .5
        th, ph = np.arccos(1 - 2 * i / n * .93), np.pi * (1 + 5 ** .5) * i
        self.d = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], 1)
        Q.laatikot("mykero", [self.c], [(.010, .010, .009)], ms, viiste=.004)
        # yhden siemenen malli +z-suuntaan: varsi ja 24 haiventa sateenvarjona; kolmisivuiset putket
        V, F = [], []
        def lanka(p, q, a, e):
            u = (q - p) / (np.linalg.norm(q - p) + 1e-12)
            x = np.cross(u, [1, 0, 0] if abs(u[0]) < .8 else [0, 1, 0])
            x /= np.linalg.norm(x)
            y = np.cross(u, x)
            n0 = len(V)
            for c, w in ((p, a), (q, e)):
                for k in range(3):
                    V.append(c + w * (math.cos(2.0944 * k) * x + math.sin(2.0944 * k) * y))
            for k in range(3):
                F.append([n0 + k, n0 + (k + 1) % 3, n0 + 3 + (k + 1) % 3, n0 + 3 + k])
        L = sade * .52
        lanka(np.array([0, 0, .004]), np.array([0, 0, .0072]), .00045, .0003)
        lanka(np.array([0, 0, .0072]), np.array([0, 0, L]), .00010, .00008)
        for k in range(24):
            a = 2 * np.pi * k / 24 + r.uniform(-.1, .1)
            e = r.uniform(.85, 1.1)
            q = np.array([math.cos(a) * .0088 * e, math.sin(a) * .0088 * e, L + .0068 * e])
            lanka(np.array([0, 0, L]), q, .000085, .00004)
        self.mv, F = np.array(V), np.array(F)
        k = len(V)
        self.ob = Q.verkko("siemenet", np.zeros((n * k, 3)), (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4), m)
        x = np.cross(self.d, np.where(np.abs(self.d[:, :1]) < .8, [[1.0, 0, 0]], [[0, 1.0, 0]]))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        self.R0 = np.stack([x, np.cross(self.d, x), self.d], -1)
        self.t = np.full(n, np.inf)
        self.v = np.zeros((n, 3))
        self.f = r.uniform(0, 6.28, (n, 3))
        self.tuuli = np.array([.12, .05, .06])

    def hajota(self, t, osuus=1.0, suunta=(0, 0, 0), voima=1.0, levia=.10):
        i = np.flatnonzero(np.isinf(self.t))
        i = self.r.permutation(i)[:int(len(i) * osuus)]
        self.t[i] = t + self.r.exponential(levia, len(i)) * .6
        self.v[i] = (self.d[i] * self.r.uniform(.5, 1.6, (len(i), 1)) + np.asarray(suunta) + self.r.normal(0, .25, (len(i), 3))) * voima

    def paivita(self, t, i=0):
        a = np.clip(t - self.t, 0, None)
        a = np.where(np.isfinite(a), a, 0)[:, None]
        c = 5.0
        p = self.c + self.v * (1 - np.exp(-c * a)) / c + self.tuuli * a * (1 - np.exp(-a))
        w = .055 * a ** .8
        p = p + w * np.stack([np.sin(a[:, 0] * 1.7 + self.f[:, 0]), np.sin(a[:, 0] * 1.4 + self.f[:, 1]), .6 * np.sin(a[:, 0] * 1.1 + self.f[:, 2]) - .4], 1)
        ylos = np.array([0, 0, 1.0])
        k = np.clip(a / 1.2, 0, 1)
        tav = self.d * (1 - k) + (ylos + .35 * np.sin(self.f + a * 1.6)) * k + 1e-6
        tav /= np.linalg.norm(tav, axis=1, keepdims=True)
        R = M.suunta_kierto(self.d, tav) @ self.R0
        tar = .02 * np.sin(t * 9 + self.f)
        V = np.einsum("nab,mb->nma", R, self.mv) + (p + tar * .02)[:, None]
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.update()
