"""Kehon pinta numpyllä: pisteitä iholla mihin tahansa hetkeen, ja niistä juovat (liekki, vesi, tomu), kipinät ja irtokappaleet."""
import bpy
import numpy as np

import keho as K
import nayttamo as N


def kohina(p, siemen=0):
    """Halpa pehmeä 3D-vektorikohina (-1..1) sinisummista: p (..., 3) -> (..., 3)."""
    r = np.random.default_rng(siemen)
    out = np.zeros(p.shape)
    for k in range(4):
        A = r.normal(size=(3, 3)) * (1.0 + .75 * k)
        f = r.uniform(0, 6.28, 3)
        out += np.sin(p @ A.T + f) / (1 + .6 * k)
    return out / 2.2


class Pinta:
    """n siementä kehon pinnalla. paikat(f) antaa maailmanpaikat Blender-ruudulla f (liukuluku)."""
    def __init__(self, h, n, siemen=1, ehto=None, sormet=False):
        self.h = h
        v = h.v
        k = K.lue_keho()
        B = k["tahot"][k["ryhma"] == "body"]
        tri = np.concatenate([B[:, [0, 1, 2]], B[B[:, 3] >= 0][:, [0, 2, 3]]])
        fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
        A = np.linalg.norm(fn, axis=1)
        nimet = list(h.luut)
        W = np.zeros((len(v), len(nimet)), np.float32)
        _, painot = K.lue_luusto(v)
        for j, l in enumerate(nimet):
            if l in painot and painot[l]:
                i, w = np.array(painot[l]).T
                W[i.astype(int), j] = w
        W /= W.sum(1, keepdims=True) + 1e-9
        sj = np.array([("finger" in l) or ("metacarpal" in l) for l in nimet])
        paino = A.copy()
        if not sormet:
            paino *= W[tri][:, :, sj].sum((1, 2)) < .05
        if ehto is not None:
            paino *= ehto(v[tri].mean(1))
        r = np.random.default_rng(siemen)
        t = r.choice(len(tri), n, p=paino / paino.sum())
        a, b = r.random(n), r.random(n)
        s = a + b > 1
        a[s], b[s] = 1 - a[s], 1 - b[s]
        bc = np.stack([1 - a - b, a, b], 1)
        self.lepo = (v[tri[t]] * bc[..., None]).sum(1)
        self.nlepo = fn[t] / (A[t][:, None] + 1e-12)
        w = (W[tri[t]] * bc[..., None]).sum(1)
        self.j = np.argsort(-w, 1)[:, :4]
        self.w = np.take_along_axis(w, self.j, 1)
        self.w /= self.w.sum(1, keepdims=True)
        self.nimet = nimet
        self.n = n
        self.r = r.random(n)
        self.b = self.lepo @ N.C.T
        self.nb = self.nlepo @ N.C.T
        self.paat = np.array([N.C @ h.luut[l]["paa"] for l in nimet])
        self._M = None

    def _matriisit(self):
        if self._M is None or self._M[2] is not self.h.Gb:
            G = np.stack([self.h.Gb[l] for l in self.nimet], 1)
            P = np.stack([self.h.P[l] for l in self.nimet], 1)
            self._M = (G, P, self.h.Gb)
        return self._M[0], self._M[1]

    def paikat(self, f, normaalit=False):
        G, P = self._matriisit()
        x = np.clip(f - self.h.f0, 0, len(G) - 1.001)
        i = int(x)
        w = x - i
        g = G[i] * (1 - w) + G[i + 1] * w
        p = P[i] * (1 - w) + P[i + 1] * w
        t = p - np.einsum("jab,jb->ja", g, self.paat)
        M = (self.w[..., None, None] * g[self.j]).sum(1)
        T = (self.w[..., None] * t[self.j]).sum(1)
        q = np.einsum("nab,nb->na", M, self.b) + T
        if not normaalit:
            return q
        nn = np.einsum("nab,nb->na", M, self.nb)
        return q, nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)


def _verkko(nimi, V, F, mat, attr=None):
    me = bpy.data.meshes.new(nimi)
    me.vertices.add(V)
    F = np.asarray(F, np.int32)
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1], dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k, x in (attr or {}).items():
        x = np.asarray(x, np.float32)
        a = me.attributes.new(k, "FLOAT_VECTOR" if x.ndim == 2 else "FLOAT", "POINT")
        a.data.foreach_set("vector" if x.ndim == 2 else "value", x.ravel())
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(nimi, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def _aseta(ob, co, attr=None):
    me = ob.data
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    for k, x in (attr or {}).items():
        a = me.attributes[k]
        a.data.foreach_set("vector" if a.data_type == "FLOAT_VECTOR" else "value", np.asarray(x, np.float32).ravel())
    me.update()


class Nauhat:
    """N nauhaa, K pistettä kukin, kameraa kohti kääntyvät. Attribuutit: ika 0..1 (pituus), leik -1..1 (poikki), voima, sat."""
    def __init__(self, nimi, n, k, mat, siemen=0):
        self.n, self.k = n, k
        i = np.arange(n * k * 2).reshape(n, k, 2)
        F = np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 1], i[:, 1:, 0]], -1).reshape(-1, 4)
        s = np.linspace(0, 1, k)
        r = np.random.default_rng(siemen).random(n)
        self.ob = _verkko(nimi, n * k * 2, F, mat, dict(ika=np.tile(np.repeat(s, 2), n), leik=np.tile([-1.0, 1.0], n * k), voima=np.ones(n * k * 2), sat=np.repeat(r, k * 2)))
        self.ob.visible_shadow = False

    def aseta(self, P, leveys, voima, kamera):
        """P (n, k, 3), leveys (n, k) metreinä, voima (n, k)."""
        T = np.gradient(P, axis=1)
        S = np.cross(T, P - kamera)
        S /= np.linalg.norm(S, axis=-1, keepdims=True) + 1e-9
        d = S * leveys[..., None] * .5
        V = np.stack([P - d, P + d], 2)
        _aseta(self.ob, V.reshape(-1, 3), dict(voima=np.repeat(voima[..., None], 2, -1).ravel()))


class Kipinat:
    """Iskuista syntyvät hiukkaset: ballistinen lento, ilmanvastus, kimmoke lattiasta. Piirretään nauhoina (kipinä) tai palloina (pisara, tomu)."""
    def __init__(self, nimi, mat, tapa="nauha", siemen=0):
        self.osat, self.nimi, self.mat, self.tapa, self.siemen = [], nimi, mat, tapa, siemen
        self.ob = None

    def lisaa(self, t, p, v, ika=1.2, koko=.004, vastus=1.4, paino=9.8, turbu=.0):
        n = len(p)
        r = np.random.default_rng(self.siemen + len(self.osat) * 7 + 1)
        self.osat.append(dict(t=np.full(n, float(t)) if np.isscalar(t) else np.asarray(t, float), p=np.asarray(p, float), v=np.asarray(v, float),
                              ika=ika * r.uniform(.35, 1.0, n) ** 1.0, koko=koko * r.lognormal(0, .45, n), c=np.full(n, float(vastus)), g=np.full(n, float(paino)),
                              tu=np.full(n, float(turbu)), s=r.random(n)))

    def valmis(self):
        if not self.osat:
            return
        self.d = {k: np.concatenate([o[k] for o in self.osat]) for k in self.osat[0]}
        n = len(self.d["t"])
        if self.tapa == "nauha":
            self.nau = Nauhat(self.nimi, n, 3, self.mat, self.siemen)
            self.ob = self.nau.ob
        else:
            me = bpy.data.meshes.new(self.nimi)
            me.vertices.add(n)
            for k, ty in (("koko", "FLOAT"), ("sat", "FLOAT"), ("ika", "FLOAT"), ("velocity", "FLOAT_VECTOR")):
                me.attributes.new(k, ty, "POINT")
            me.attributes["sat"].data.foreach_set("value", self.d["s"].astype(np.float32))
            self.ob = bpy.data.objects.new(self.nimi, me)
            bpy.context.scene.collection.objects.link(self.ob)
            pallot(self.ob, self.mat)

    def _paikka(self, t):
        d = self.d
        a = np.clip(t - d["t"], 0, None)[:, None]
        c, g = d["c"][:, None], d["g"][:, None]
        e = (1 - np.exp(-c * a)) / c
        vt = np.array([0, 0, -1.0]) * g / c
        p = d["p"] + (d["v"] - vt) * e + vt * a
        if d["tu"].any():
            p = p + kohina(d["p"] * 3 + a * .8 + d["s"][:, None] * 9, 3) * d["tu"][:, None] * a ** 1.1
        z = p[:, 2]
        alla = z < .004
        p[:, 2] = np.where(alla, np.abs(z) * .22 + .004, z)
        return p, a[:, 0]

    def paivita(self, t, kamera):
        if self.ob is None:
            return
        d = self.d
        p, a = self._paikka(t)
        elo = np.clip(1 - a / d["ika"], 0, 1) * (t >= d["t"])
        if self.tapa == "nauha":
            q = np.stack([p, self._paikka(t - .011)[0], self._paikka(t - .024)[0]], 1)
            self.nau.aseta(q, np.stack([d["koko"], d["koko"] * .8, d["koko"] * .2], 1) * (elo > 0)[:, None], np.stack([elo] * 3, 1), kamera)
        else:
            v = (self._paikka(t + .01)[0] - p) / .01 / N.FPS
            _aseta(self.ob, p, dict(koko=d["koko"] * np.clip(elo * 5, 0, 1), ika=1 - elo, velocity=v))


def pallot(ob, mat):
    """Pisteet palloiksi (Cycles piirtää pistepilven aitoina palloina); säde attribuutista koko."""
    ng = bpy.data.node_groups.new(ob.name, "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nn, L = ng.nodes, ng.links
    i, o, mp, na, sm = nn.new("NodeGroupInput"), nn.new("NodeGroupOutput"), nn.new("GeometryNodeMeshToPoints"), nn.new("GeometryNodeInputNamedAttribute"), nn.new("GeometryNodeSetMaterial")
    na.data_type = "FLOAT"
    na.inputs[0].default_value = "koko"
    sm.inputs["Material"].default_value = mat
    L.new(i.outputs[0], mp.inputs[0])
    L.new(na.outputs[0], mp.inputs["Radius"])
    L.new(mp.outputs[0], sm.inputs[0])
    L.new(sm.outputs[0], o.inputs[0])
    ob.modifiers.new("Pallot", "NODES").node_group = ng


class Kappaleet:
    """Kappaleita kehon pinnalla (kivi, sulka, levy, tuohi). Jokainen kulkee juurensa mukana jäykästi; irrotus(t, i) päästää ne lentoon."""
    def __init__(self, nimi, pinta, malli_v, malli_f, koko, mat, suunta="normaali", siemen=0, upotus=0.0):
        self.p, self.mv, self.nimi = pinta, np.asarray(malli_v, float), nimi
        n, m = pinta.n, len(malli_v)
        r = np.random.default_rng(siemen)
        F = (np.asarray(malli_f)[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, np.asarray(malli_f).shape[1])
        self.koko = np.asarray(koko, float) if np.ndim(koko) else np.full(n, koko)
        nb = pinta.nb
        if suunta == "alas":                       # malli: pituus +x, leveys y, paksuus z -> pituus valuu alas pintaa pitkin
            a = np.tile([0, 0, -1.0], (n, 1)) + r.normal(0, .22, (n, 3))
            a -= nb * (a * nb).sum(1, keepdims=True)
        else:
            a = np.cross(nb, r.normal(size=(n, 3)))
        a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
        self.R0 = np.stack([a, np.cross(nb, a), nb], -1)           # sarakkeet
        self.upotus = upotus
        lep = np.einsum("nab,mb->nma", self.R0, self.mv) * self.koko[:, None, None] + pinta.b[:, None]
        self.ob = _verkko(nimi, n * m, F, mat, dict(sat=np.repeat(r.random(n), m), lepo=lep.reshape(-1, 3), kasvu=np.ones(n * m)))
        self.t_irti = np.full(n, np.inf)
        self.v0 = np.zeros((n, 3))
        self.w0 = r.normal(size=(n, 3))
        self.kerr = np.ones(n)
        self.vastus, self.paino, self.turbu, self.pyori = 1.0, 9.8, 0.0, 6.0
        self.lattia = .01
        self.fps = N.FPS

    def irrota(self, i, t, v):
        self.t_irti[i] = t
        self.v0[i] = v

    def _kierto(self, f):
        G, P = self.p._matriisit()
        x = np.clip(f - self.p.h.f0, 0, len(G) - 1.001)
        k = int(x)
        g = G[k] * (1 - (x - k)) + G[k + 1] * (x - k)
        return (self.p.w[..., None, None] * g[self.p.j]).sum(1)

    def paivita(self, t, f_ajasta, kasvu=None):
        """t = musiikin aika; f_ajasta(t) -> ruutu."""
        n = self.p.n
        q = self.p.paikat(f_ajasta(t))
        R = self._kierto(f_ajasta(t)) @ self.R0
        irti = t > self.t_irti
        if irti.any():
            for ti in np.unique(self.t_irti[irti]):
                i = np.flatnonzero(self.t_irti == ti)
                q[i] = self.p.paikat(f_ajasta(ti))[i]
                R[i] = (self._kierto(f_ajasta(ti)) @ self.R0)[i]
            i = np.flatnonzero(irti)
            a = (t - self.t_irti[i])[:, None]
            c = self.vastus
            vt = np.array([0, 0, -self.paino / c])
            q[i] += (self.v0[i] - vt) * (1 - np.exp(-c * a)) / c + vt * a
            if self.turbu:
                q[i] += kohina(q[i] * 1.3 + self.w0[i] * 3 + a * .5, 5) * self.turbu * a ** 1.2 / (1 + .5 * a)
            maassa = q[i, 2] < self.lattia
            q[i, 2] = np.maximum(q[i, 2], self.lattia)
            w = self.w0[i] * self.pyori
            an = np.linalg.norm(w, axis=1) * (1 - np.exp(-c * a[:, 0])) / c * np.where(maassa, .9, 1)
            ax = w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-9)
            Kx = np.zeros((len(i), 3, 3))
            Kx[:, 0, 1], Kx[:, 0, 2], Kx[:, 1, 0], Kx[:, 1, 2], Kx[:, 2, 0], Kx[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]
            S = np.sin(an)[:, None, None]
            R[i] = (np.eye(3) + S * Kx + (1 - np.cos(an))[:, None, None] * Kx @ Kx) @ R[i]
        k = (self.koko * self.kerr * (kasvu if kasvu is not None else 1))[:, None, None]
        V = np.einsum("nab,mb->nma", R, self.mv + np.array([0, 0, -self.upotus])) * k + q[:, None]
        _aseta(self.ob, V.reshape(-1, 3))
