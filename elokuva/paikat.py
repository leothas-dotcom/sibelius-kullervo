"""Yksi lähiö: pinnat, talot, tunneli, piha, leikkipuisto, käytävä, parkkihalli, katto. Akselit Blenderin: x oikea, y taakse, z ylös, metrejä."""
import math

import bpy
import numpy as np

import keho as K
import nayttamo as N
from solmut import uusi

PIN = K.JUURI / "build" / "elokuva" / "pinnat"


# ---------- geometria ----------

def verkko(nimi, V, F, mat, attr=None, silea=False):
    me = bpy.data.meshes.new(nimi)
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32))
    if silea:
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k, x in (attr or {}).items():
        x = np.asarray(x, np.float32)
        a = me.attributes.new(k, "FLOAT_VECTOR" if x.ndim == 2 else "FLOAT", "POINT")
        a.data.foreach_set("vector" if x.ndim == 2 else "value", x.ravel())
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(nimi, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


_K = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
_KF = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def laatikot(nimi, keski, koko, mat, kulma=None, sat=None, viiste=0.0):
    """Monta laatikkoa yhtenä kappaleena. kulma: kierto z-akselin ympäri."""
    keski, koko = np.atleast_2d(np.asarray(keski, float)), np.atleast_2d(np.asarray(koko, float))
    n = len(keski)
    koko = np.broadcast_to(koko, (n, 3))
    P = _K[None] * koko[:, None]
    if kulma is not None:
        k = np.broadcast_to(np.asarray(kulma, float), (n,))
        c, s = np.cos(k)[:, None], np.sin(k)[:, None]
        P = np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
    P = P + keski[:, None]
    F = (_KF[None] + np.arange(n)[:, None, None] * 8).reshape(-1, 4)
    r = np.random.default_rng(1).random(n) if sat is None else np.asarray(sat)
    ob = verkko(nimi, P.reshape(-1, 3), F, mat, dict(sat=np.repeat(r, 8)))
    if viiste:
        b = ob.modifiers.new("Viiste", "BEVEL")
        b.width, b.segments, b.limit_method = viiste, 2, "ANGLE"
    return ob


def putki(nimi, pisteet, sade, mat, sivuja=10):
    """Putki murtoviivaa pitkin."""
    P = np.asarray(pisteet, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    y = np.array([0, 0, 1.0]) if abs(T[0, 2]) < .9 else np.array([1.0, 0, 0])
    A = np.cross(T, y)
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    B = np.cross(T, A)
    a = np.linspace(0, 2 * np.pi, sivuja, endpoint=False)
    V = (P[:, None] + np.broadcast_to(np.asarray(sade, float), (len(P),))[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3)
    i = np.arange(len(P) - 1)[:, None] * sivuja + np.arange(sivuja)[None]
    j = np.arange(len(P) - 1)[:, None] * sivuja + (np.arange(sivuja)[None] + 1) % sivuja
    return verkko(nimi, V, np.stack([i, j, j + sivuja, i + sivuja], -1).reshape(-1, 4), mat, silea=True)


def taso(nimi, x0, x1, y0, y1, z, mat):
    return verkko(nimi, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat)


# ---------- halkeamat ----------

class Halkeamat:
    """Halkeamaverkko tasossa (u, v): jokaisella halkeamalla syntyhetki. Kuva: R = leveys (0..1), G = hetki (0..1 välillä t0..t1), B = etäisyyden häivytys."""
    def __init__(self, u0, u1, v0, v1, t0, t1, tark=.006, siemen=0, kuvana=True):
        """kuvana=False: railot jäävät vain viivoiksi (self.viivat), jotka jarvi.railot tekee geometriaksi. Laaja järvi tarvitsee sen: kuvan ruutu olisi viivaa leveämpi, ja viiva katkeilisi helminauhaksi."""
        self.a, self.kuvana, self.viivat = (u0, u1, v0, v1), kuvana, []
        self.t0, self.t1, self.tark = t0, t1, tark
        self.W, self.H = int((u1 - u0) / tark), int((v1 - v0) / tark)
        m = max(self.W, self.H)
        if m > 8192:
            self.tark = tark * m / 8192
            self.W, self.H = int((u1 - u0) / self.tark), int((v1 - v0) / self.tark)
        if kuvana:
            self.lev = np.zeros((self.H, self.W), np.float32)
            self.aika = np.ones((self.H, self.W), np.float32)
        self.r = np.random.default_rng(siemen)
        self.pisteet = []                                       # (u, v, t) kukkia varten

    def _piirra(self, p, q, w0, w1, ta, tb):
        if not self.kuvana:
            return
        T = self.tark
        a = np.array([(p[0] - self.a[0]) / T, (p[1] - self.a[2]) / T])
        b = np.array([(q[0] - self.a[0]) / T, (q[1] - self.a[2]) / T])
        r = max(w0, w1) / T + 2
        x0, x1 = int(max(0, min(a[0], b[0]) - r)), int(min(self.W, max(a[0], b[0]) + r + 1))
        y0, y1 = int(max(0, min(a[1], b[1]) - r)), int(min(self.H, max(a[1], b[1]) + r + 1))
        if x1 <= x0 or y1 <= y0:
            return
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        d = b - a
        s = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
        e = np.hypot(X - a[0] - s * d[0], Y - a[1] - s * d[1]) * T
        w = w0 + (w1 - w0) * s
        m = np.clip(1.15 - e / (w * .5 + .35 * T), 0, 1)
        o = self.lev[y0:y1, x0:x1]
        k = np.clip((ta + (tb - ta) * s - self.t0) / (self.t1 - self.t0), 0, 1)
        A = self.aika[y0:y1, x0:x1]
        # jo haljennut kohta pysyy haljenneena: varhaisin hetki voittaa
        A[:] = np.where(m > .02, np.where(o > .02, np.minimum(A, k), k), A)
        np.maximum(o, m, out=o)

    def isku(self, u, v, t, sateita=6, pituus=1.0, leveys=.010, nopeus=9.0, haaroja=.28, suunta=None, hajonta=np.pi, rengas=0, askel=1.0):
        """Säteittäiset, haarautuvat halkeamat pisteestä. nopeus m/s."""
        r = self.r
        a0 = r.uniform(0, 6.28)
        jono = []
        for i in range(sateita):
            a = a0 + 2 * np.pi * i / sateita + r.normal(0, .25) if suunta is None else suunta + r.uniform(-1, 1) * hajonta
            jono.append((np.array([u, v]), a, pituus * r.uniform(.45, 1.15), leveys * r.uniform(.6, 1.1), t, 0))
        while jono:
            p, a, L, w, ta, tas = jono.pop()
            pit, kuljettu, a_ = (.045 + .02 * r.random()) * askel, 0.0, a
            viiva = [(*p, w, ta, (ta - t) * nopeus)]                       # x, y, leveys, syntyhetki, matka iskukohdasta säröä pitkin
            while kuljettu < L:
                a_ += r.normal(0, .42) + (a - a_) * .35
                st = pit * r.uniform(.5, 1.5)
                q = p + st * np.array([np.cos(a_), np.sin(a_)])
                f0, f1 = 1 - kuljettu / L, 1 - (kuljettu + st) / L
                tb = ta + st / nopeus
                self._piirra(p, q, w * (.18 + .82 * f0), w * (.18 + .82 * max(0, f1)), ta, tb)
                viiva.append((*q, w * (.18 + .82 * max(0, f1)), tb, (tb - t) * nopeus))
                if r.random() < .16:
                    self.pisteet.append((*q, tb))
                if tas < 3 and r.random() < haaroja * st / (.06 * askel):
                    jono.append((q.copy(), a_ + r.choice([-1, 1]) * r.uniform(.45, 1.15), (L - kuljettu) * r.uniform(.25, .65), w * f0 * .62, tb, tas + 1))
                p, ta, kuljettu = q, tb, kuljettu + st
            self.viivat.append(np.array(viiva, float))
        for k in range(rengas):
            R = pituus * (.10 + .15 * k) * r.uniform(.8, 1.2)
            n = 26
            for i in range(n):
                if r.random() < .30:
                    continue
                b0, b1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n
                q0 = np.array([u, v]) + R * (1 + .10 * np.sin(b0 * 5 + k)) * np.array([np.cos(b0), np.sin(b0)])
                q1 = np.array([u, v]) + R * (1 + .10 * np.sin(b1 * 5 + k)) * np.array([np.cos(b1), np.sin(b1)])
                self._piirra(q0, q1, leveys * .55, leveys * .55, t + R / nopeus, t + R / nopeus)

    def kuva(self, nimi):
        im = bpy.data.images.new(nimi, self.W, self.H, float_buffer=True, is_data=True)
        a = np.ones((self.H, self.W, 4), np.float32)
        a[..., 0], a[..., 1], a[..., 2] = self.lev, self.aika, 0
        im.pixels.foreach_set(a.ravel())
        im.pack()
        return im


# ---------- pinnat ----------

def m_pinta(nimi, kuvat, koko=2.0, savy=(1, 1, 1), kirkkaus=1.0, karheus=1.0, bump=1.0, marka=0.0, latakot=0.0, halk=None, taso_uv="xy", likaa=.35, usva=None, maalaus=None, hehku_raoissa=0.0):
    """Poly Havenin pinta laatikkoprojektiolla maailman mitoissa. halk: Halkeamat (taso_uv kertoo, mitkä maailman akselit ovat u, v).
    marka 0..1: kosteus, latakot 0..1: lätäköiden osuus. usva: (väri, tiheys 1/m). Säätö: aika (musiikin sekunti)."""
    m, s, ulos = uusi(nimi)
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    uv = s.v("DIVIDE", P, (koko, koko, koko))
    d = PIN / kuvat
    def t(f, data):
        x = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", projection="BOX", projection_blend=.15)
        x.node.image = bpy.data.images.load(str(d / f), check_existing=True)
        if data:
            x.node.image.colorspace_settings.name = "Non-Color"
        return x
    v = s.v("MULTIPLY", t("diff.jpg", False), tuple(c * kirkkaus for c in savy))
    ro = s.m("MULTIPLY", s.n("ShaderNodeSeparateColor", {"Color": t("rough.jpg", True)}, "Red"), karheus)
    kork = s.n("ShaderNodeSeparateColor", {"Color": t("disp.jpg", True)}, "Red") if (d / "disp.jpg").exists() else s.kohina(P, 30, 6)
    iso = s.kohina(P, .23, 6, .6)
    v = s.vari(s.m("MULTIPLY", s.ala(iso, .35, .7), likaa), v, s.v("MULTIPLY", v, (.45, .44, .43)))
    if maalaus:
        v = maalaus(s, P, v)
    nor = s.kuoppa(kork, .55 * bump, .012 * koko / 2)
    if marka or latakot:
        lam = s.ala(s.m("ADD", s.kohina(P, .31, 5, .55), s.m("MULTIPLY", kork, .10)), .62 - .30 * latakot, .66 - .30 * latakot) if latakot else 0.0
        kostea = s.m("ADD", s.m("MULTIPLY", s.ala(s.kohina(P, .9, 6, .6), .2, .75), marka), lam, raja=True)
        v = s.vari(kostea, v, s.v("MULTIPLY", v, (.36, .37, .40)))
        ro = s.m("ADD", s.m("MULTIPLY", ro, s.m("SUBTRACT", 1, s.m("MULTIPLY", kostea, .72))), 0)
        if latakot:
            ro = s.m("ADD", s.m("MULTIPLY", ro, s.m("SUBTRACT", 1, lam)), s.m("MULTIPLY", lam, .015))
            tas = s.n("ShaderNodeNewGeometry", ulos="Normal")
            nor = s.v("NORMALIZE", s.v("ADD", s.v("SCALE", nor, sk=s.m("SUBTRACT", 1, s.m("MULTIPLY", lam, .97))), s.v("SCALE", tas, sk=s.m("MULTIPLY", lam, .97))))
    em = 0.0
    if halk is not None:
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        ak = {"x": k.outputs[0], "y": k.outputs[1], "z": k.outputs[2]}
        u0, u1, v0, v1 = halk.a
        cu = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("SUBTRACT", ak[taso_uv[0]], u0), u1 - u0), "Y": s.m("DIVIDE", s.m("SUBTRACT", ak[taso_uv[1]], v0), v1 - v0)})
        hi = s.n("ShaderNodeTexImage", {"Vector": cu}, "Color", extension="CLIP", interpolation="Linear")
        hi.node.image = halk.kuva(nimi + "_halk")
        hk = s.n("ShaderNodeSeparateColor", {"Color": hi})
        aika = s.arvo("aika", 0.0)
        kk = s.m("DIVIDE", s.m("SUBTRACT", aika, halk.t0), halk.t1 - halk.t0)
        nak = s.m("MULTIPLY", s.m("GREATER_THAN", kk, hk.outputs[1]), s.m("GREATER_THAN", hk.outputs[0], .001))
        kohti = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="True Normal")})
        kt = kohti.outputs[({"x", "y", "z"} - set(taso_uv)).pop().upper()]
        c = s.m("MULTIPLY", s.m("MULTIPLY", hk.outputs[0], nak), s.m("GREATER_THAN", s.m("ABSOLUTE", kt), .6))
        v = s.vari(s.ala(c, .12, .55), v, (.004, .004, .004))
        v = s.vari(s.m("MULTIPLY", s.m("MULTIPLY", s.ala(c, .02, .12), s.m("SUBTRACT", 1, s.ala(c, .12, .3))), .5), v, (.36, .35, .33))
        ro = s.m("MAXIMUM", ro, s.m("MULTIPLY", s.ala(c, .1, .4), .95))
        nor = s.kuoppa(s.m("SUBTRACT", 1, c), 1.0, .035, nor)
        if hehku_raoissa:
            em = s.m("MULTIPLY", s.ala(c, .3, .9), hehku_raoissa)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .45, "Normal": nor, "Emission Color": (1, .5, .2), "Emission Strength": em})
    _ulos(s, ulos, b, usva)
    return m


def _ulos(s, ulos, b, usva):
    if usva:
        ve, ti = usva
        cd = s.n("ShaderNodeCameraData", ulos="View Distance")
        f = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.m("EXPONENT", s.m("MULTIPLY", cd, -ti))), s.n("ShaderNodeLightPath", ulos="Is Camera Ray"))
        b = s.n("ShaderNodeMixShader", {0: f, 1: b, 2: s.n("ShaderNodeEmission", {"Color": ve, "Strength": 1.0})})
    s.t.links.new(b.outputs[0], ulos.inputs[0])


def m_yks(nimi, vari, karheus=.5, metalli=0.0, usva=None, kuoppa=0.0):
    m, s, ulos = uusi(nimi)
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.kohina(P, 6, 6, .6)
    v = s.vari(s.ala(k, .35, .7), tuple(c * .72 for c in vari), vari)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("ADD", karheus, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), .25)), "Metallic": metalli,
                                         "Normal": s.kuoppa(s.kohina(P, 90, 4), kuoppa, .003) if kuoppa else None})
    _ulos(s, ulos, b, usva)
    return m


def m_valo(nimi, vari, teho):
    """Hehkuva pinta. Säätö: teho."""
    m, s, ulos = uusi(nimi)
    t = s.arvo("teho", teho)
    s.t.links.new(s.n("ShaderNodeEmission", {"Color": vari, "Strength": t}).outputs[0], ulos.inputs[0])
    return m


def m_ikkunat(teho=2.2, usva=None):
    """Ikkunaruudut: attribuutit sat (väri), lit (palaako 0..1), iu/iv (paikka ruudussa). Verhot ja huone varjostettuna."""
    m, s, ulos = uusi("Ikkunat")
    sat, lit, u, v_ = (s.attr(k, "Fac") for k in ("sat", "lit", "iu", "iv"))
    lam = s.vari(s.ala(sat, .15, .85), (1.0, .50, .18), (1.0, .74, .42))
    lam = s.vari(s.m("GREATER_THAN", sat, .90), lam, (.42, .62, 1.0))
    ver = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", u, 9), "Y": s.m("MULTIPLY", sat, 50)})
    kang = s.m("ADD", .55, s.m("MULTIPLY", s.kohina(ver, 1.6, 3), .75))
    reuna = s.m("ABSOLUTE", s.m("SUBTRACT", s.m("MULTIPLY", u, 2), 1))
    sivu = s.ala(reuna, s.m("SUBTRACT", .95, s.m("MULTIPLY", s.n("ShaderNodeTexWhiteNoise", {"W": s.m("MULTIPLY", sat, 91)}, "Value", noise_dimensions="1D"), .8)), .98)
    huone = s.m("ADD", .40, s.m("MULTIPLY", s.ala(v_, .1, .95), .75))
    e = s.m("MULTIPLY", s.m("MULTIPLY", s.m("ADD", s.m("MULTIPLY", huone, s.m("SUBTRACT", 1, sivu)), s.m("MULTIPLY", s.m("MULTIPLY", kang, sivu), .75)), lit), teho)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.012, .015, .022), "Roughness": .06, "Specular IOR Level": .7, "Emission Color": lam, "Emission Strength": e})
    _ulos(s, ulos, b, usva)
    return m


# ---------- maailma ----------

def taivas(ala=(.010, .016, .035), horis=(.060, .070, .105), hehku=None, teho=1.0, pilvet=.4, taustalle=None):
    """Taivas korkeuskulman mukaan. hehku: (väri, suunta (x, y), leveys). taustalle: kerroin vain kameralle näkyvälle taivaalle."""
    w = bpy.data.worlds.new("Taivas")
    bpy.context.scene.world = w
    w.use_nodes = True
    from solmut import S
    w.node_tree.nodes.clear()
    s = S(w.node_tree)
    ulos = w.node_tree.nodes.new("ShaderNodeOutputWorld")
    d = s.n("ShaderNodeTexCoord", ulos="Generated")
    z = s.n("ShaderNodeSeparateXYZ", {"Vector": d}).outputs[2]
    v = s.vari(s.m("POWER", s.ala(z, 0, .55), .6), horis, ala)
    if pilvet:
        q = s.v("DIVIDE", d, s.n("ShaderNodeCombineXYZ", {"X": s.m("ADD", s.m("ABSOLUTE", z), .12), "Y": s.m("ADD", s.m("ABSOLUTE", z), .12), "Z": 1.0}))
        pi = s.ala(s.kohina(s.v("MULTIPLY", q, (1, 1, 0)), 1.1, 8, .58, .4), .42, .75)
        v = s.vari(s.m("MULTIPLY", s.m("MULTIPLY", pi, pilvet), s.ala(z, .0, .10)), v, s.v("ADD", s.v("MULTIPLY", horis, (.8, .8, .85)), (.004, .004, .006)))
    if hehku:
        c, su, lev = hehku
        n = math.hypot(*su)
        k = s.v("DOT_PRODUCT", d, (su[0] / n, su[1] / n, 0))
        g = s.m("MULTIPLY", s.m("POWER", s.m("MAXIMUM", k, 0), 1 / max(.02, lev)), s.m("EXPONENT", s.m("MULTIPLY", s.m("ABSOLUTE", z), -7)))
        v = s.v("ADD", v, s.v("SCALE", c, sk=g))
    b = s.n("ShaderNodeBackground", {"Color": v, "Strength": teho})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return w


# ---------- rakennukset ----------

class Talo:
    """Elementtitalo: paneelit, ikkunat karmeineen, parvekkeet, valaistut ruudut. Julkisivu paikallisesti -y-suuntaan; kulma kiertää talon."""
    def __init__(self, nimi, x, y, kulma, leveys, kerroksia, m_bet, m_karmi, m_ik, siemen=0, valoja=.45, parvekkeet=True, takaa=False, m_kaide=None):
        r = np.random.default_rng(siemen)
        c, s = math.cos(kulma), math.sin(kulma)
        kv, kh, syv = 3.2, 2.85, 11.0
        nx = int(leveys // kv)
        lev = nx * kv
        H = kerroksia * kh + 1.2
        def M(P):
            P = np.asarray(P, float)
            return np.stack([x + P[..., 0] * c - P[..., 1] * s, y + P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
        self.M, self.lev, self.H, self.nx, self.kv, self.kh, self.ker = M, lev, H, nx, kv, kh, kerroksia
        kpl_k, kpl_s = [[0, syv / 2, H / 2]], [[lev, syv, H]]
        # elementtien pykällys: ohuet paneelit, joiden välissä 2 cm sauma
        for i in range(nx):
            for j in range(kerroksia):
                cx, z0 = -lev / 2 + (i + .5) * kv, j * kh + 1.0
                iw, ih, izb = 1.75, 1.38, .92
                for (a, b, w, h) in ((cx, z0 + izb / 2 - .02, kv - .02, izb - .02), (cx, z0 + izb + ih + (kh - izb - ih) / 2, kv - .02, kh - izb - ih - .02),
                                     (cx - (kv + iw) / 4, z0 + izb + ih / 2, (kv - iw) / 2 - .01, ih), (cx + (kv + iw) / 4, z0 + izb + ih / 2, (kv - iw) / 2 - .01, ih)):
                    kpl_k.append([a, -.07, b])
                    kpl_s.append([w, .16, h])
        self.runko = laatikot(nimi + "_runko", M(kpl_k), kpl_s, m_bet, kulma)
        kk, ks, V, F, iu, iv, sa, li, self.ik = [], [], [], [], [], [], [], [], []
        for i in range(nx):
            for j in range(kerroksia):
                cx, zb = -lev / 2 + (i + .5) * kv, j * kh + 1.0 + .92
                for a, b, w, h in ((cx, zb + .03, 1.75, .06), (cx, zb + 1.35, 1.75, .06), (cx - .845, zb + .69, .06, 1.38), (cx + .845, zb + .69, .06, 1.38), (cx + .28, zb + .69, .06, 1.38)):
                    kk.append([a, -.03, b])
                    ks.append([w, .07, h])
                n = len(V)
                V += [[cx - .84, -.015, zb + .05], [cx + .84, -.015, zb + .05], [cx + .84, -.015, zb + 1.34], [cx - .84, -.015, zb + 1.34]]
                F.append([n, n + 1, n + 2, n + 3])
                iu += [0, 1, 1, 0]
                iv += [0, 0, 1, 1]
                sa += [r.random()] * 4
                li += [float(r.random() < valoja) * r.uniform(.45, 1.15)] * 4
                self.ik.append((i, j))
        self.karmit = laatikot(nimi + "_karmit", M(kk), ks, m_karmi, kulma)
        self.lasi = verkko(nimi + "_lasit", M(V), F, m_ik, dict(iu=iu, iv=iv, sat=sa, lit=li))
        self.lit = np.array(li, np.float32)
        if parvekkeet:
            pk, ps, bk, bs = [], [], [], []
            for i in range(1, nx, 3):
                for j in range(1, kerroksia):
                    cx, z0 = -lev / 2 + (i + .5) * kv, j * kh + 1.0
                    pk += [[cx, -.85, z0 - .08]]
                    ps += [[kv - .1, 1.55, .16]]
                    bk += [[cx, -1.58, z0 + .47], [cx - kv * .47, -.85, z0 + .47], [cx + kv * .47, -.85, z0 + .47]]
                    bs += [[kv - .1, .05, .82], [.05, 1.5, .82], [.05, 1.5, .82]]
            if pk:
                laatikot(nimi + "_parv", M(pk), ps, m_bet, kulma)
                laatikot(nimi + "_kaiteet", M(bk), bs, m_kaide or m_karmi, kulma)
        laatikot(nimi + "_rasys", M([[0, syv / 2 - .05, H + .12]]), [[lev + .3, syv + .4, .24]], m_karmi, kulma)

    def ikkuna(self, i, j):
        """Ruudun (sarake i, kerros j) järjestysnumero ja keskipiste maailmassa."""
        n = i * self.ker + j
        return n, self.M(np.array([-self.lev / 2 + (i + .5) * self.kv, -.05, j * self.kh + 1.0 + 1.6]))

    def valaise(self, arvot):
        """arvot: {ruudun numero: kirkkaus}."""
        for n, x in arvot.items():
            self.lit[4 * n:4 * n + 4] = x
        self.lasi.data.attributes["lit"].data.foreach_set("value", self.lit)
        self.lasi.data.update()


class Lamppu:
    """Valaisin, jolla on hehkuva pinta ja oikea valo. saada(k): kirkkaus 0..1+."""
    def __init__(self, nimi, paikka, koko, vari, teho, hehku, alas=True, kulma=0.0, tyyppi="AREA", keila=None):
        self.m = m_valo(nimi + "_m", vari, hehku)
        self.hehku, self.teho = hehku, teho
        self.pinta = laatikot(nimi, [paikka], [koko], self.m, kulma)
        d = bpy.data.lights.new(nimi, tyyppi)
        d.energy, d.color = teho, vari
        if tyyppi == "AREA":
            d.shape, d.size, d.size_y = "RECTANGLE", max(koko[0], .05), max(koko[1], .05)
        elif tyyppi == "SPOT":
            d.spot_size, d.spot_blend, d.shadow_soft_size = keila or 2.2, .6, .12
        else:
            d.shadow_soft_size = .08
        self.o = bpy.data.objects.new(nimi, d)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.location = (paikka[0], paikka[1], paikka[2] - koko[2] / 2 - .01)
        self.o.rotation_euler = (0, 0, kulma)

    def saada(self, k):
        self.m.node_tree.nodes["teho"].outputs[0].default_value = float(self.hehku * k)
        self.o.data.energy = float(self.teho * k)
        self.o.hide_render = k < 1e-3


def malli(nimi, paikka=(0, 0, 0), kulma=0.0, koko=1.0, objektit=None):
    """Poly Havenin valmis malli. Palauttaa uudet objektit."""
    p = PIN / nimi / f"{nimi}.blend"
    with bpy.data.libraries.load(str(p), link=False) as (a, b):
        b.objects = [o for o in a.objects if objektit is None or objektit(o)]
    out = []
    from mathutils import Matrix
    M = Matrix.Translation(paikka) @ Matrix.Rotation(kulma, 4, "Z") @ Matrix.Scale(koko, 4)
    for o in b.objects:
        if o is None:
            continue
        bpy.context.scene.collection.objects.link(o)
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
        out.append(o)
    return out


# ---------- pöly ja lohkareet ----------

def polypilvi(nimi, paikka, koko=2.0):
    """Tilavuus, jossa pöly pullahtaa. paivita(ikä s, voima)."""
    m, s, ulos = uusi(nimi)
    p = s.n("ShaderNodeTexCoord", ulos="Object")
    sa, ti, a = s.arvo("sade", .1), s.arvo("tiheys", 0), s.arvo("aika", 0)
    k = s.n("ShaderNodeTexNoise", {"Vector": s.v("ADD", p, s.n("ShaderNodeCombineXYZ", {"Z": s.m("MULTIPLY", a, -.10)})), "W": s.m("MULTIPLY", a, .25), "Scale": 2.6, "Detail": 5, "Roughness": .6}, "Fac", noise_dimensions="4D")
    r = s.v("LENGTH", p)
    d = s.ala(s.m("ADD", s.m("DIVIDE", r, sa), s.m("MULTIPLY", s.m("SUBTRACT", k, .5), 2.4)), 1.0, .15)
    v = s.n("ShaderNodeVolumePrincipled", {"Color": (.62, .60, .57), "Density": s.m("MULTIPLY", s.m("MULTIPLY", d, s.ala(k, .32, .68)), ti), "Anisotropy": .25})
    s.t.links.new(v.outputs[0], ulos.inputs["Volume"])
    o = laatikot(nimi, [(0, 0, 0)], [(2, 2, 2)], m)
    o.location, o.scale = paikka, (koko, koko, koko)
    def paivita(ika, voima=1.0, tiheys=3.0):
        n = m.node_tree.nodes
        x = max(ika, 0)
        n["sade"].outputs[0].default_value = .10 + .80 * (1 - math.exp(-x * 2.2)) * voima
        n["tiheys"].outputs[0].default_value = tiheys * voima * math.exp(-x / 2.4) * (1 - math.exp(-x * 25)) if ika > 0 else 0
        n["aika"].outputs[0].default_value = x
        o.hide_render = ika <= 0 or x > 9
    return paivita


class Lohkareet:
    """Iskusta irtoavat betonin palat: lento, kimmoke, asettuminen. Jokainen pala jäykkä. lumi=True: pyöreät, muhkuraiset paakut, joita ilma jarruttaa."""
    def __init__(self, nimi, mat, siemen=0, lumi=False):
        self.osat, self.nimi, self.mat, self.r, self.lumi = [], nimi, mat, np.random.default_rng(siemen), lumi

    def isku(self, t, paikka, suunta, n=60, nopeus=3.0, koko=.03, hajonta=.6, lattia=0.0, ala=.12):
        r = self.r
        d = np.asarray(suunta, float)
        v = d * nopeus * r.uniform(.25, 1.25, (n, 1)) + r.normal(0, hajonta * nopeus * .5, (n, 3)) + [0, 0, nopeus * .25]
        self.osat.append((np.full(n, t), np.asarray(paikka) + r.normal(0, ala, (n, 3)), v, koko * r.lognormal(0, .62, n), r.normal(size=(n, 3)), np.full(n, lattia)))

    def valmis(self):
        self.t, self.p, self.v, self.k, self.w, self.la = (np.concatenate([o[i] for o in self.osat]) for i in range(6))
        n, r = len(self.t), self.r
        if self.lumi:
            self.k = np.minimum(self.k, np.median(self.k) * 1.9)                              # iso paakku lähellä kameraa näyttäisi esineeltä
            self._paakut(n, r)
        else:
            self._sirut(n, r)
        self._lento(n, r)

    def _paakut(self, n, r):
        """Lumipaakku: pallo, jonka pinta on muhkurainen ja jota yksi suunta litistää."""
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        U, F = np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        d = r.normal(size=(n, 7, 3))
        d /= np.linalg.norm(d, axis=2, keepdims=True)
        c = np.einsum("mc,nkc->nmk", U, d)
        s = 1 + np.einsum("nmk,nk->nm", np.exp((c - 1) * 5.0), r.uniform(-.42, .38, (n, 7))) + r.normal(0, .035, (n, len(U)))
        V = U[None] * s[..., None] * r.uniform(.62, 1.12, (n, 1, 3))
        self.V0 = V * self.k[:, None, None]
        m = len(U)
        self.ob = verkko(self.nimi, self.V0.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3), self.mat, dict(sat=np.repeat(r.random(n), m)), silea=True)

    def _sirut(self, n, r):
        a = np.linspace(0, 2 * np.pi, 5, endpoint=False)
        V = []
        for i in range(n):
            rr, h = r.uniform(.6, 1.1, 5), r.uniform(.25, .55)
            V.append(np.concatenate([np.stack([np.cos(a) * rr, np.sin(a) * rr * .8, np.full(5, -h) + r.normal(0, .08, 5)], 1), np.stack([np.cos(a) * rr * .75, np.sin(a) * rr * .6, np.full(5, h) + r.normal(0, .12, 5)], 1)]))
        self.V0 = np.array(V) * self.k[:, None, None]
        F4 = np.array([[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)])
        F3 = np.array([[5, 6, 7, 7], [5, 7, 8, 8], [5, 8, 9, 9], [0, 2, 1, 1], [0, 3, 2, 2], [0, 4, 3, 3]])
        kol = np.concatenate([np.concatenate([F4[:, [0, 1, 2]], F4[:, [0, 2, 3]]]), F3[:, :3]])
        F = (kol[None] + np.arange(n)[:, None, None] * 10).reshape(-1, 3)
        self.ob = verkko(self.nimi, self.V0.reshape(-1, 3), F, self.mat, dict(sat=np.repeat(r.random(n), 10)))

    def _lento(self, n, r):
        """Lento lasketaan valmiiksi: kimmokkeet lattiasta."""
        self.dt, T = 1 / 96, 4.0
        ilma = np.clip(.012 / self.k, .5, 5.0)[:, None] if self.lumi else .25                   # kevyt lumi jarruuntuu ilmaan, pienin nopeimmin
        m = int(T / self.dt)
        P, A = np.empty((m, n, 3)), np.empty((m, n))
        p, v, ang, om = self.p.copy(), self.v.copy(), np.zeros(n), np.linalg.norm(self.w, axis=1) * r.uniform(3, 9, n)
        self.ax = self.w / np.linalg.norm(self.w, axis=1, keepdims=True)
        for i in range(m):
            P[i], A[i] = p, ang
            v[:, 2] -= 9.81 * self.dt
            v *= 1 - ilma * self.dt
            p = p + v * self.dt
            ang = ang + om * self.dt
            osuu = p[:, 2] < self.la + self.k * .4
            p[osuu, 2] = (self.la + self.k * .4)[osuu]
            v[osuu, 2] = np.where(np.abs(v[osuu, 2]) < .5, 0, -v[osuu, 2] * (.05 if self.lumi else .28))
            v[osuu, :2] *= .62
            om[osuu] *= .55
        self.P, self.A = P, A

    def paivita(self, t):
        from liike import kierto_akselista
        x = (t - self.t) / self.dt
        i = np.clip(x, 0, len(self.P) - 1).astype(int)
        j = np.arange(len(self.t))
        R = kierto_akselista(self.ax, self.A[i, j])
        V = np.einsum("nab,nmb->nma", R, self.V0) * (x >= 0)[:, None, None] + self.P[i, j][:, None]
        V[x < 0] = [0, 0, -50]
        self.ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.ob.data.update()
