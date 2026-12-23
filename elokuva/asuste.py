"""Huivi ja repun hihnat rakennetaan joka ruudussa valmiin takin pinnan PÄÄLLE: pinta mitataan säteillä ulkoa, asuste asetetaan sen ulkopuolelle.
Läpimeno ei ole mahdollinen, koska asusteen sisäpinta on aina mitatun pinnan ulkopuolella."""
import bpy
import numpy as np
from mathutils import Vector

import lapaisy as Lp
import paikat as Q


def _sade(puut, ulkoa, suunta, matka):
    """Ensimmäinen osuma ulkoa sisään kaikista pinnoista: etäisyys tai None."""
    d = None
    for T in puut:
        h = T.ray_cast(ulkoa, suunta, matka)
        if h[0] is not None and (d is None or h[3] < d):
            d = h[3]
    return d


def _tasoita(x, n, kehana=True):
    """Pehmennys, joka ei koskaan mene mitatun pinnan alle: ensin paikallinen maksimi, sitten keskiarvo."""
    y = x.copy()
    for ax in range(x.ndim):
        for k in range(1, n + 1):
            y = np.maximum(y, np.maximum(np.roll(x, k, ax), np.roll(x, -k, ax))) if (kehana and ax == 0) else y
    k = np.ones(2 * n + 1) / (2 * n + 1)
    def yksi(v):
        p = np.concatenate([v[-n:], v, v[:n]]) if kehana else np.pad(v, n, mode="edge")
        return np.convolve(p, k, "valid")
    return np.maximum(x, np.apply_along_axis(yksi, 0, y))


class Asusteet:
    def __init__(self, h, huivi=True, hihnat=True):
        self.h = h
        self.osat = []
        d = {o.name.split("_", 1)[1]: o for o in h.vaatteet}
        self.takki = d.get("huppari") or d.get("neule")
        self.hu = self.hi = None
        if hihnat and hasattr(h, "hihna_rata"):
            n = len(h.hihna_rata[0])
            i = np.arange(2 * n * 6).reshape(2, n, 6)
            F = np.stack([i[:, :-1], np.roll(i, -1, 2)[:, :-1], np.roll(i, -1, 2)[:, 1:], i[:, 1:]], -1).reshape(-1, 4)
            self.hi = Q.verkko(h.nimi + "_hihnat", np.zeros((2 * n * 6, 3)), F, h.materiaalit["reppu"], dict(lepo=np.random.default_rng(1).random((2 * n * 6, 3)) * .1), silea=True)
            self.osat.append(self.hi)
        if huivi:
            self.na, self.nk = 96, 16
            F = []
            for w in range(2):
                i = w * self.na * self.nk + np.arange(self.na * self.nk).reshape(self.na, self.nk)
                a, b = np.roll(i, -1, 0), np.roll(i, -1, 1)
                F.append(np.stack([i, a, np.roll(a, -1, 1), b], -1).reshape(-1, 4))
            self.nt, self.ns = 40, 14
            for w in range(2):
                i = 2 * self.na * self.nk + w * self.nt * self.ns + np.arange(self.nt * self.ns).reshape(self.nt, self.ns)
                b = np.roll(i, -1, 1)
                F.append(np.stack([i[:-1], i[1:], b[1:], b[:-1]], -1).reshape(-1, 4))
            nv = 2 * self.na * self.nk + 2 * self.nt * self.ns
            uv = np.zeros((nv, 3))
            uv[:2 * self.na * self.nk, 0] = np.tile(np.repeat(np.arange(self.na) / self.na * 9, self.nk), 2)
            uv[:2 * self.na * self.nk, 1] = np.tile(np.arange(self.nk) / self.nk, 2 * self.na)
            uv[2 * self.na * self.nk:, 0] = np.tile(np.repeat(np.arange(self.nt) / self.nt * 4, self.ns), 2)
            uv[2 * self.na * self.nk:, 1] = np.tile(np.arange(self.ns) / self.ns, 2 * self.nt)
            self.hu = Q.verkko(h.nimi + "_huivi", np.zeros((nv, 3)), np.concatenate(F), self._huivimat(), dict(hu=uv), silea=True)
            s = self.hu.modifiers.new("Pehmennys", "SUBSURF")
            s.levels = s.render_levels = 1
            self.osat.append(self.hu)

    @staticmethod
    def _huivimat():
        from solmut import uusi
        m, s, ulos = uusi("Huivivilla")
        uv = s.attr("hu")
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": uv})
        rib = s.m("ABSOLUTE", s.m("SINE", s.m("MULTIPLY", k.outputs[1], 100)))
        sil = s.m("ABSOLUTE", s.m("SINE", s.m("ADD", s.m("MULTIPLY", k.outputs[0], 95), s.m("MULTIPLY", rib, 1.1))))
        ne = s.m("MULTIPLY", s.m("POWER", rib, .6), s.m("ADD", .45, s.m("MULTIPLY", sil, .55)))
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        v = s.vari(ne, (.085, .088, .095), (.33, .33, .34))
        v = s.vari(s.m("MULTIPLY", s.ala(s.kohina(uv, 3.1, 4), .4, .7), .35), v, (.20, .20, .215))
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .95, "Sheen Weight": .8, "Sheen Roughness": .35, "Specular IOR Level": .1, "Normal": s.kuoppa(ne, .9, .0035)})
        s.t.links.new(b.outputs[0], ulos.inputs[0])
        return m

    def paivita(self, i):
        """i = ruudun järjestysnumero h.P-taulukossa. Kutsutaan sen jälkeen, kun kangas on laskettu tälle ruudulle."""
        dg = bpy.context.evaluated_depsgraph_get()
        h = self.h
        takki = Lp._puu(self.takki, dg)[2]
        tor = Lp._puu(h.tor, dg)[2]
        G = {l: h.Gb[l][i] for l in ("spine01", "spine02", "neck01", "neck02", "head")}
        P = {l: h.P[l][i] for l in G}
        ko = h.ko
        puut = [takki, tor]
        if self.hi:
            V = []
            for rata, ulos_, sivu, luu in zip(h.hihna_rata, h.hihna_ulos, h.hihna_sivu, h.hihna_luu):
                L0 = h.luut
                p, o, s = [], [], []
                for q, u, z, w in zip(rata, ulos_, sivu, luu):            # w: osuus olkapään mukana
                    a = P["spine01"] + G["spine01"] @ (q - self._b(L0["spine01"]["paa"]))
                    c = P["spine02"] + G["spine02"] @ (q - self._b(L0["spine02"]["paa"]))
                    p.append(a * w + c * (1 - w)); o.append(G["spine01"] @ u); s.append(G["spine01"] @ z)
                p, o, s = np.array(p), np.array(o), np.array(s)
                R = np.zeros((len(p), 5))
                for k in range(len(p)):
                    for j, x in enumerate(np.linspace(-1, 1, 5)):
                        b = p[k] + s[k] * x * .021 * ko
                        d = _sade([takki], Vector(b + o[k] * .10), Vector(-o[k]), .20)
                        R[k, j] = min(.10 - d, .045) if d is not None else np.nan
                for j in range(5):
                    m = np.isnan(R[:, j])
                    if m.all():
                        R[:, j] = 0
                    elif m.any():
                        R[m, j] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), R[~m, j])
                R = _tasoita(R, 2, False)
                mx = R.max(1)
                for k in range(len(p)):
                    e = lambda x, kor: p[k] + s[k] * x * .021 * ko + o[k] * kor
                    V += [e(-1, R[k, 0] + .002), e(0, R[k, 2] + .002), e(1, R[k, 4] + .002), e(1, max(R[k, 4], mx[k] - .004) + .010), e(0, mx[k] + .011), e(-1, max(R[k, 0], mx[k] - .004) + .010)]
            self.hi.data.vertices.foreach_set("co", np.array(V, np.float32).ravel())
            self.hi.data.update()
            dg = bpy.context.evaluated_depsgraph_get()
            puut.append(Lp._puu(self.hi, dg)[2])
        if self.hu:
            self._huivi(puut, G, P, ko)

    @staticmethod
    def _b(p):
        return np.array([p[0], -p[2], p[1]])

    def _huivi(self, puut, G, P, ko):
        ak = P["neck02"] - P["neck01"]
        ak = ak / np.linalg.norm(ak) * .55 + np.array([0, 0, 1.0]) * .45
        ak /= np.linalg.norm(ak)
        ed = G["spine01"] @ np.array([0, -1.0, 0])
        ed -= ak * (ed @ ak)
        ed /= np.linalg.norm(ed)
        si = np.cross(ak, ed)
        c0 = P["neck01"] + ak * .010 * ko
        leuka = P["head"] + G["head"] @ np.array([0, -.105, -.028]) * ko         # leuan kärki
        a = np.linspace(0, 2 * np.pi, self.na, endpoint=False)
        U = np.cos(a)[:, None] * ed + np.sin(a)[:, None] * si
        hl = (leuka - c0) @ ak - .020 * ko                                        # huivin yläreuna jää leuan alle
        V = []
        bvh = list(puut)
        from mathutils.bvhtree import BVHTree
        for w in range(2):
            lev, pak = (.040 * ko, .021 * ko) if w == 0 else (.046 * ko, .025 * ko)
            nosto = (.030 if w == 0 else -.012) * ko
            kesk = nosto + (-.026 - .014 * w) * np.cos(a) * ko + .006 * np.sin(2 * a + 1.7 * w) * ko
            kesk = np.where(np.cos(a) > .1, np.minimum(kesk, hl - lev), kesk)
            m = 9
            hh = np.linspace(-1, 1, m)
            R = np.full((self.na, m), np.nan)
            for i in range(self.na):
                for j in range(m):
                    b = c0 + ak * (kesk[i] + hh[j] * lev * .95)
                    d = _sade(bvh, Vector(b + U[i] * .24), Vector(-U[i]), .24)
                    if d is not None:
                        R[i, j] = .24 - d
            R = np.where(np.isnan(R), np.nanmin(R), R)
            R = _tasoita(R, 3)
            sis = np.maximum(R.max(1, keepdims=True) * .55 + R * .45, R) + .003
            pts = []
            r = np.random.default_rng(4 + w)
            f = r.uniform(0, 6.28, 4)
            for i in range(self.na):
                rin = []
                poimu = .0045 * ko * np.array([np.sin(3 * x * 3.14 + a[i] * 2 + f[0]) + .6 * np.sin(5 * x * 3.14 - a[i] * 3 + f[1]) for x in hh])
                for j in range(m):                                          # ulkopinta alhaalta ylös
                    t = pak * max(0.0, 1 - hh[j] ** 4) ** .5
                    rin.append(c0 + ak * (kesk[i] + hh[j] * lev) + U[i] * (sis[i, j] + max(.002, t + poimu[j] * (1 - hh[j] ** 2))))
                for j in range(m - 2, 0, -1):                              # sisäpinta ylhäältä alas
                    rin.append(c0 + ak * (kesk[i] + hh[j] * lev * .97) + U[i] * sis[i, j])
                pts.append(rin)
            pts = np.array(pts)
            ix = np.round(np.linspace(0, pts.shape[1], self.nk, endpoint=False)).astype(int)
            pts = pts[:, ix]
            n0 = len(V)
            V += pts.reshape(-1, 3).tolist()
            i_ = np.arange(self.na * self.nk).reshape(self.na, self.nk)
            a_, b_ = np.roll(i_, -1, 0), np.roll(i_, -1, 1)
            bvh.append(BVHTree.FromPolygons(pts.reshape(-1, 3).tolist(), np.stack([i_, a_, np.roll(a_, -1, 1), b_], -1).reshape(-1, 4).tolist()))
        # roikkuvat päät: laskeutuvat rintaa pitkin painovoiman suuntaan, pinta mitataan edestä
        alas = np.array([0, 0, -1.0])
        for w, (sx, pit) in enumerate(((.050, .36), (-.018, .29))):
            alku = c0 + ed * .10 * ko + si * (-sx) * ko + ak * (-.040) * ko
            rv = []
            for k in range(self.nt):
                s = k / (self.nt - 1)
                keski = alku + alas * pit * s * ko + si * .010 * np.sin(s * 3 + w) * ko
                R = []
                for x in np.linspace(-1, 1, 7):
                    b = keski + si * x * .046 * ko
                    d = _sade(bvh, Vector(b + ed * .22), Vector(-ed), .42)
                    R.append(.22 - d if d is not None else -.02)
                rv.append((keski, R))
            R = np.array([r_ for _, r_ in rv])
            R = _tasoita(R, 3, False)
            pts = []
            for k, (keski, _) in enumerate(rv):
                x = np.linspace(-1, 1, 7)
                laskos = .006 * ko * np.sin(x * 5 + k * .10 + w) * min(1, k / 8)
                ete = [keski + si * q * .046 * ko + ed * (max(R[k, j], R[k].max() * .5 + R[k, j] * .5) + .013 * ko * (1 - .5 * q * q) + max(0, laskos[j])) for j, q in enumerate(x)]
                taa = [keski + si * q * .045 * ko + ed * (R[k, j] + .0025) for j, q in enumerate(x)][::-1]
                pts.append(ete + taa)
            pts = np.array(pts)
            V += pts.reshape(-1, 3).tolist()
            i_ = np.arange(self.nt * self.ns).reshape(self.nt, self.ns)
            b_ = np.roll(i_, -1, 1)
            bvh.append(BVHTree.FromPolygons(pts.reshape(-1, 3).tolist(), np.stack([i_[:-1], i_[1:], b_[1:], b_[:-1]], -1).reshape(-1, 4).tolist()))
        self.hu.data.vertices.foreach_set("co", np.array(V, np.float32).ravel())
        self.hu.data.update()
