"""Tunturi, 1:29-3:11: Saana, porotokka ja tuisku. Origo Tsahkaljärven jäällä Saanan edessä; +y osoittaa Saanalle (luoteeseen), +x koilliseen, z = 0 on jään pinta.
Maasto: Maanmittauslaitos, korkeusmalli 10 m (CC BY 4.0). Poro: best3deu (CC BY 4.0)."""
import math

import bpy
import numpy as np

import alku as AL
import demo as DE
import hahmo as H
import huuru as HU
import jarvi as J
import liike as M
import nayttamo as N
import paikat as Q
import ranta as RA
from otos import T, tahti
from solmut import uusi

D = J.D / "maasto" / "lappi"
E0, N0 = 257600.0, 7669000.0
R2 = math.sqrt(.5)
S_ = M.pehmea
def _korkeusmalli():
    f = D / "korkeus.npy"
    if not f.exists():
        raise FileNotFoundError("aja ensin: .venv/Scripts/python.exe elokuva/maasto.py lappi")
    return np.load(f)


class Maa:
    """Korkeus samasta funktiosta kaikille: maasto, porot ja hänen jalkansa. tasainen: [(x, y, säde)] = tallattu kohta."""
    def __init__(self, tasainen=()):
        self.F, self.tas = _korkeusmalli(), tasainen
        self.z0 = float(self._z(0.0, 0.0))

    def _z(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        e, n = E0 + R2 * (x - y), N0 + R2 * (x + y)
        r, c = np.clip((7686000 - n) / 10 - .5, 0, 2398.9), np.clip((e - 236000) / 10 - .5, 0, 4798.9)
        i, j = r.astype(int), c.astype(int)
        u, v, F = r - i, c - j, self.F
        return (F[i, j] * (1 - v) + F[i, j + 1] * v) * (1 - u) + (F[i + 1, j] * (1 - v) + F[i + 1, j + 1] * v) * u

    def __call__(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = self._z(x, y) - self.z0
        u, v = x * .94 + y * .34, -x * .34 + y * .94                                          # tuulen suunta: sastrugit ovat pitkiä tuulen mukaan
        a = .16 * RA.kohina(u / 5.0, v, 2.6, 3, 4) + .05 * RA.kohina(u / 3.0, v, .7, 2, 8) + .55 * RA.kohina(u / 2.2, v, 31, 2, 6)
        w = np.ones_like(a)
        for px, py, r in self.tas:
            w = w * S_(np.hypot(x - px, y - py), r * .5, r * 1.6)
        return z + a * w * .8


def m_tunturi():
    """Tuulen pieksemä lumi, jyrkänteissä kivi. Säädöt: kartta (korkeuskäyrien valo 0..1), rengas1..4 (säde m) ja valo1..4."""
    m, s, ul = uusi("Tunturi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
    d = s.n("ShaderNodeCameraData", ulos="View Distance")
    ko = s.kohina(P, .012, 8, .6)
    lumi = s.vari(s.ala(ko, .3, .7), (.60, .66, .78), (.80, .84, .92))
    kivi = s.vari(s.ala(s.kohina(P, .05, 8, .65), .3, .7), (.035, .036, .042), (.16, .155, .155))
    v = s.vari(s.ala(s.m("ADD", nz, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .03, 8, .7), .5), .42)), .60, .80), kivi, lumi)
    pit = s.v("MULTIPLY", P, (1.0, 1.0, 1.0))
    hi = s.m("ADD", s.kohina(pit, 9, 5, .6), s.m("MULTIPLY", s.kohina(P, 70, 3, .6), .4))
    nor = s.kuoppa(hi, .35, .03)
    kim = s.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 240}, "Color")
    kide = s.m("GREATER_THAN", s.n("ShaderNodeSeparateColor", {"Color": kim}, "Red"), .97)
    nor = s.v("NORMALIZE", s.v("ADD", nor, s.v("SCALE", s.v("SUBTRACT", kim, (.5, .5, .5)), sk=s.m("MULTIPLY", kide, 1.0))))
    # korkeuskäyrät: 25 m ja 100 m, viiva noin pikselin levyinen joka etäisyydellä
    ti = s.m("DIVIDE", s.m("SQRT", s.m("SUBTRACT", 1.0002, s.m("MULTIPLY", nz, nz))), s.m("MAXIMUM", nz, .2))
    def kayra(vali, pak):
        q = s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", s.m("ADD", k.outputs[2], vali * .5), vali)), .5))
        q = s.m("MULTIPLY", q, vali)
        return s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", q, s.m("MULTIPLY", s.m("MULTIPLY", s.m("MULTIPLY", d, .00075), pak), s.m("ADD", ti, .02))), .6, 1.5))
    ek = s.m("MULTIPLY", s.m("MAXIMUM", s.m("MULTIPLY", kayra(25.0, 1.5), .45), kayra(100.0, 2.8)), s.m("MULTIPLY", s.arvo("kartta", 0), s.ala(k.outputs[2], 8, 40)))
    # torven renkaat lumessa hänestä ulospäin
    r = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", k.outputs[0], s.arvo("rx", 0)), "Y": s.m("SUBTRACT", k.outputs[1], s.arvo("ry", 0))}))
    r = s.m("ADD", r, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .35, 4, .6), .5), s.m("MULTIPLY", r, .05)))
    er = 0
    for j in range(1, 5):
        ra = s.arvo(f"rengas{j}", 1)
        q = s.m("DIVIDE", s.m("SUBTRACT", r, ra), s.m("ADD", .035, s.m("MULTIPLY", d, .0022)))
        g = s.m("EXPONENT", s.m("MULTIPLY", s.m("MULTIPLY", q, q), -1))
        taka = s.m("MULTIPLY", s.m("LESS_THAN", r, ra), s.m("EXPONENT", s.m("DIVIDE", s.m("MINIMUM", s.m("SUBTRACT", r, ra), 0), s.m("ADD", .3, s.m("MULTIPLY", ra, .12)))))      # hehku jää hetkeksi renkaan sisäpuolelle; MINIMUM estää äärettömän kaukana (0 x ääretön sammuttaisi koko hehkun)
        er = s.m("ADD", er, s.m("MULTIPLY", s.m("ADD", g, s.m("MULTIPLY", taka, .10)), s.arvo(f"valo{j}", 0)))
    em = s.v("ADD", s.v("SCALE", (1.0, .62, .22), sk=ek), s.v("SCALE", (1.0, .56, .17), sk=er))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", .68, s.m("MULTIPLY", kide, .45)), "Specular IOR Level": .4, "Normal": nor, "Emission Color": em, "Emission Strength": 1.0})
    J.usvalla(s, ul, b, (.075, .085, .135), 1 / 14000.0)
    return m


def maasto(o, maa, x0=-22, x1=22, y0=-14, y1=46, tark=.10):
    m = m_tunturi()
    def ruudukko(nimi, xs, ys, pois=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        n, k = X.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        if pois is not None:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            F = F[~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))]
        return Q.verkko(nimi, np.stack([X, Y, maa(X, Y)], -1).reshape(-1, 3), F, m, silea=True)
    ruudukko("tunturi_lahi", np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark))
    k = 1.0
    ruudukko("tunturi_keski", np.arange(-260, 260 + k, k), np.arange(-60, 700 + k, k), (x0 + k, x1 - k, y0 + k, y1 - k))
    ruudukko("tunturi", np.arange(-9000, 9001, 20), np.arange(-400, 15001, 20), (-240, 240, -40, 680))
    return m


# ---------- porot ----------

class Tokka:
    """Porot omina verkkoinaan: asennot mallin omasta tallenteesta, turkki lyhyinä karvoina lähimmille. paikat: (x, y, suunta, asento 0..349, koko)."""
    def __init__(self, o, maa, paikat, karvaa=26000, turkki=4, siemen=5):
        z = np.load(J.D / "porot" / "poro.npz")
        self.V, self.F, self.o, self.maa = z["V"] * (1.0 / 40.0), z["F"], o, maa                 # säkäkorkeus noin 1,1 m
        self.V = self.V - np.array([self.V[..., 0].mean(), self.V[..., 1].mean(), self.V[0, :, 2].min()])
        kuva, uv = z["kuva"], z["uv"]
        h, w = kuva.shape[:2]
        c = kuva[np.clip(((uv[:, 1] % 1) * h).astype(int), 0, h - 1), np.clip(((uv[:, 0] % 1) * w).astype(int), 0, w - 1)]
        har = c.mean(1, keepdims=True)
        self.c = np.clip((har + (c - har) * .55) * np.array([.80, .80, .86]), 0, 1) ** 1.25        # maalattu väri luonnollisemmaksi
        self.sarvi = (self.V[0, :, 2] > 1.52) & (np.abs(self.V[0, :, 0]) > .03)
        r = np.random.default_rng(siemen)
        self.p = [dict(x=x, y=y, a=a, k=k, s=s, savy=r.uniform(.62, 1.15)) for x, y, a, k, s in paikat]
        self.m, self.mk = self._aine("Poro", False), self._aine("Karva", True)
        kam = np.array([0.0, -8.0])
        j = np.argsort([np.hypot(q["x"] - kam[0], q["y"] - kam[1]) for q in self.p])
        for n_, i in enumerate(j):
            self._luo(self.p[i], n_, int(karvaa / (1 + n_ * .4)) if n_ < turkki else 0, r)

    def _aine(self, nimi, karva):
        m, s, ul = uusi(nimi)
        v = s.attr("vari", "Color")
        if not karva:
            k = s.kohina(s.n("ShaderNodeTexCoord", ulos="Object"), 26, 6, .65)
            v = s.vari(s.ala(k, .3, .7), s.v("SCALE", v, sk=.62), v)
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .75, "Specular IOR Level": .25, "Sheen Weight": .5, "Sheen Roughness": .4, "Sheen Tint": (.8, .85, 1.0, 1)})
        s.t.links.new(b.outputs[0], ul.inputs[0])
        return m

    def asento(self, q, i):
        t = (q["k"] + i * .5) % 349
        a = int(t)
        v = self.V[a] + (self.V[min(a + 1, 349)] - self.V[a]) * (t - a)
        c, s = math.cos(q["a"]), math.sin(q["a"])
        v = v * q["s"] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        return v + np.array([q["x"], q["y"], float(self.maa(q["x"], q["y"])) - .05])

    def _luo(self, q, n, karvaa, r):
        v = self.asento(q, 0)
        c = np.where(self.sarvi[:, None], np.array([.24, .19, .15]), self.c * q["savy"])
        ob = Q.verkko(f"poro{n}", v, self.F, self.m, silea=True)
        a = ob.data.color_attributes.new("vari", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
        md = ob.modifiers.new("Sileä", "SUBSURF")
        md.levels = md.render_levels = 1
        q["ob"] = ob
        if karvaa:
            tri = self.F[~self.sarvi[self.F].any(1)]
            A = np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=1)
            f = tri[r.choice(len(tri), karvaa, p=A / A.sum())]
            u = r.random((karvaa, 2))
            u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
            q["kar"] = (f, np.column_stack([1 - u.sum(1), u]), r.normal(0, .25, (karvaa, 3)), r.uniform(.6, 1.15, karvaa))
            cu = bpy.data.hair_curves.new(f"turkki{n}")
            cu.add_curves([4] * karvaa)
            ko = bpy.data.objects.new(f"turkki{n}", cu)
            bpy.context.scene.collection.objects.link(ko)
            cu.materials.append(self.mk)
            cu.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(np.array([.0016, .0014, .0010, .0002], np.float32), karvaa))
            cv = (c[f] * q["kar"][1][..., None]).sum(1) * r.uniform(.75, 1.2, (karvaa, 1))
            cu.attributes.new("vari", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.column_stack([cv, np.ones(karvaa)]).astype(np.float32).ravel())
            q["turkki"] = ko
            self._karvat(q, v)

    def _karvat(self, q, v):
        f, b, e, l = q["kar"]
        P = (v[f] * b[..., None]).sum(1)
        n = np.zeros_like(v)
        fn = np.cross(v[self.F[:, 1]] - v[self.F[:, 0]], v[self.F[:, 2]] - v[self.F[:, 0]])
        for k in range(3):
            np.add.at(n, self.F[:, k], fn)
        n = (n[f] * b[..., None]).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        c, s = math.cos(q["a"]), math.sin(q["a"])
        taka = np.array([-s, c, 0]) * -1.0
        taka = np.array([math.sin(q["a"]) * -1, math.cos(q["a"]), 0])                          # mallissa pää on -y:ssä: karva kallistuu +y:hyn, taaksepäin
        kau = np.clip((v[f[:, 0], 2] - v[:, 2].min()) / (1.1 * q["s"]), .25, 1)                 # jaloissa lyhyt, kaulassa pitkä karva
        L_ = (.045 * l * kau)[:, None] * q["s"]
        d = n * .75 + taka * .75 + np.array([0, 0, -.35]) + e
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        X = np.stack([P - n * .004, P + (n * .45 + d * .55) * L_ * .33, P + (n * .25 + d * .8) * L_ * .68, P + d * L_ - np.array([0, 0, .15]) * L_], 1)
        cu = q["turkki"].data
        cu.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel())
        cu.update_tag()

    def paivita(self, t, i):
        for q in self.p:
            v = self.asento(q, i)
            q["ob"].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            q["ob"].data.update()
            if "kar" in q:
                self._karvat(q, v)


# ---------- tuisku ----------

class Tuisku:
    """Tuulen ajama lumi: hiutaleet ovat lyhyitä viiruja (matka sulkimen aikana), ja maan pinnassa juoksee matalia lumikäärmeitä. voima 0..1."""
    def __init__(self, o, maa, kam, tuuli=(9.0, 3.2, -.25), n=60000, voima=1.0, valo=.30, matala=70, siemen=3):
        self.o, self.maa, self.kam, self.w, self.voima = o, maa, kam, np.array(tuuli, float), voima if callable(voima) else (lambda t: voima)
        r = np.random.default_rng(siemen)
        self.r = r
        self.n, self.L = n, np.array([46.0, 64.0, 9.0])
        self.q = r.random((n, 3)) * [1, 1, 1]
        self.q[:, 2] = r.random(n) ** 2.6                                                       # suurin osa lentää lähellä maata
        self.f, self.koko, self.vv = r.uniform(0, 6.28, (n, 3)), .0019 * r.lognormal(0, .45, n), r.uniform(.65, 1.25, n)
        m, s, ul = uusi("Tuisku")
        u, w_ = s.attr("pit", "Fac"), s.attr("lev", "Fac")                                        # viiru häipyy päistään ja reunoiltaan
        a = s.m("MULTIPLY", s.attr("a", "Fac"), s.m("MULTIPLY", s.m("SUBTRACT", 1, s.m("MULTIPLY", u, u), raja=True), s.m("SUBTRACT", 1, s.m("MULTIPLY", w_, w_), raja=True)))
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": (.62, .72, .95), "Strength": valo}), 1: s.n("ShaderNodeBsdfTranslucent", {"Color": (.85, .88, .95)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        self.ob = Q.verkko("tuisku", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), m, dict(a=np.zeros(n * 4), pit=np.tile([-1.0, -1.0, 1.0, 1.0], n), lev=np.tile([-1.0, 1.0, 1.0, -1.0], n)))
        self.ob.visible_shadow = self.ob.visible_glossy = self.ob.visible_diffuse = False
        # lumikäärmeet: matalia nauhoja maan pinnalla, kuvio juoksee tuulen mukana
        m2, s, ul = uusi("Lumikaarme")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        su = self.w / np.linalg.norm(self.w)
        aj = s.arvo("aika", 0)
        u = s.v("DOT_PRODUCT", P, tuple(su))
        v = s.v("DOT_PRODUCT", P, (-su[1], su[0], 0))
        pp = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", s.m("SUBTRACT", u, s.m("MULTIPLY", aj, 8.5)), .10), "Y": s.m("MULTIPLY", v, .75), "Z": s.m("MULTIPLY", aj, .35)})
        k = s.ala(s.kohina(pp, 1.0, 6, .62), .46, .70)
        h = s.attr("h", "Fac")
        a = s.m("MULTIPLY", s.m("MULTIPLY", k, h), s.arvo("voima", .6))
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": (.55, .63, .85), "Strength": valo * .5}), 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.85, .88, .95)})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: a, 1: s.n("ShaderNodeBsdfTransparent"), 2: e}).outputs[0], ul.inputs[0])
        self.m2 = m2
        X, Y = np.meshgrid(np.linspace(-70, 70, 141), np.r_[np.linspace(-12, 40, 105), np.linspace(41, 260, 110)], indexing="ij")
        a_ = np.arange(X.size).reshape(X.shape)
        F = np.stack([a_[:-1, :-1], a_[1:, :-1], a_[1:, 1:], a_[:-1, 1:]], -1).reshape(-1, 4)
        for j, z in enumerate((.05, .15, .30, .52, .85)):
            ob = Q.verkko(f"lumikaarme{j}", np.stack([X, Y, maa(X, Y) + z + .0012 * np.maximum(Y, 0)], -1).reshape(-1, 3), F, m2, dict(h=np.full(X.size, (.80, .62, .46, .30, .17)[j])), silea=True)
            ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False
        o.joka(self.paivita)

    def paivita(self, t, i):
        vo = float(self.voima(t))
        c = np.asarray(self.kam(t, i)[0], float)
        keski = np.array([c[0], c[1] + self.L[1] * .5 - 1.5, 0])
        v = self.w[None] * self.vv[:, None] + np.stack([1.4 * np.sin(t * 2.1 + self.f[:, 0]), 1.0 * np.sin(t * 1.7 + self.f[:, 1]), .9 * np.sin(t * 2.6 + self.f[:, 2])], 1)
        P = self.q * self.L + self.w[None] * self.vv[:, None] * (t - self.o.t0)
        P = (P - keski + self.L / 2) % self.L + keski - self.L / 2                              # laatikko kulkee kameran mukana
        P[:, 2] = self.maa._z(P[:, 0], P[:, 1]) - self.maa.z0 + (self.q[:, 2] * self.L[2] + .25 * np.sin(t * 1.3 + self.f[:, 1]) * self.q[:, 2]) % self.L[2] + .02
        d = v / 70.0
        k = np.cross(d, P - c)
        k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
        et = np.linalg.norm(P - c, axis=1)
        w = np.maximum(self.koko, et * .00030)[:, None] * k
        V = np.stack([P - d / 2 - w, P - d / 2 + w, P + d / 2 + w, P + d / 2 - w], 1).reshape(-1, 3)
        a = S_(et, 1.2, 4.0) * (self.f[:, 0] / 6.28 < vo) * np.clip(self.koko / (et * .00030), .10, 1) * .62
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.attributes["a"].data.foreach_set("value", np.repeat(a, 4).astype(np.float32))
        self.ob.data.update()
        self.m2.node_tree.nodes["aika"].outputs[0].default_value = t
        self.m2.node_tree.nodes["voima"].outputs[0].default_value = .85 * vo


# ---------- otokset ----------

def tokan_paikat(n=46, siemen=8):
    r = np.random.default_rng(siemen)
    out = [(2.3, 9.5, .55, 262, 1.0), (-3.6, 13.5, -.75, 120, .93), (5.6, 15.0, 1.9, 60, 1.05), (-.6, 19.5, .25, 205, .9)]
    while len(out) < n:
        y = 17 + 75 * r.random() ** 1.3
        x = r.normal(0, .42) * (y * .75 + 6)
        if all(math.hypot(x - q[0], y - q[1]) > 2.3 for q in out):
            out.append((x, y, r.choice([1.45, -1.6, .3, 2.4]) + r.normal(0, .45), r.uniform(0, 349), r.uniform(.78, 1.08)))
    return out


def t03(o):
    """Torven laulu: hän kävelee tokkaa kohti. Joka torven sävelestä leviää kultainen rengas lumeen."""
    o.valotus = .35
    J.taivas(koitto=((1.0, .43, .18), 1.55), teho=2.6, tahdet=.4)
    a = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, (1.0, .60, .40), "Kajo")
    a.data.type, a.data.angle, a.data.energy = "SUN", math.radians(20), 1.7
    a.rotation_euler = (math.radians(-81), 0, math.radians(-26))
    maa = Maa([(-1.0, 0.0, 7.0), (-1.0, 4.0, 5.0)])
    m = maasto(o, maa)
    to = Tokka(o, maa, tokan_paikat())
    o.joka(to.paivita)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    b = [tahti(k / 2) for k in range(2, 700)]
    b = [q for q in b if o.t0 - 2 < q < o.t1 + 2]
    e = M.Kavely(h.luut, "08_01", b, o.t, suunta=math.pi, paikka=(-1.0, 1.2), kumara=.10, siemen=3)
    e.L[:, 1] += .03
    DE.nayttele(o, h, e, .35)
    HU.Huuru(o, h, voima=1.4)
    v = N.valo(o.s, (4.5, 7, 4.5), (-1, 0, 1), 420, 2.5, (1.0, .66, .42), "Reunavalo")
    AL.vain(o, (v,), h.osat)
    t_ = N.valo(o.s, (-7, -7, 6), (0, 14, .6), 900, 5, (.50, .68, 1.0), "Taivaanvalo")             # viileä täyte kameran puolelta: turkki erottuu
    AL.vain(o, (t_,), [q["ob"] for q in to.p] + [q["turkki"] for q in to.p if "turkki" in q] + list(h.osat))
    P = o.sile(h.P["root"], .8)
    sov = [T("torvi"), T("torvi_toisto"), T("torvi_painuu"), T("torvi_nousu"), T("torvi_huippu"), T("torvi_haipuu")]

    def renkaat(t, i):
        n = [q for q in sov if q <= t][-4:]
        for j in range(4):
            q = t - n[j] if j < len(n) else -1
            DE._saada(m, f"rengas{j + 1}", .5 + 9.0 * max(q, 0) ** .92)
            DE._saada(m, f"valo{j + 1}", 0 if q < 0 else 3.2 * math.exp(-q / 2.6))
        DE._saada(m, "rx", P[min(i, len(P) - 1), 0])
        DE._saada(m, "ry", P[min(i, len(P) - 1), 1])
        DE._saada(m, "kartta", .75)
    o.joka(renkaat)

    def kam(t, i):
        a = S_(t, o.t0 - 1, o.t1 + 1)
        p = P[min(i, len(P) - 1)]
        return np.array([p[0] + 1.35 + .5 * a, p[1] - 4.9 - .6 * a, 1.05 + .35 * a]), np.array([p[0] + .75, p[1] + 20, 2.55]), 30
    Tuisku(o, maa, kam, voima=.8)
    o.kamera(kam, None, keinu=.7)


LISTA = [("t03", T("torvi"), t03)]
LOPPU = T("torvi_nousu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
