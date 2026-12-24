"""Jalanjäljet pihan kevätlumeen oikeana geometriana: kenkä painaa kuopan, reunalle pursuaa lunta ja kärjen eteen murenee paakkuja. Kuu varjostaa ne itse.
Jäljen kohdalta pihan verkosta ("piha", "ymparys") vaihdetaan ruudut tiheään paikkaan: sama aine, samat attribuutit ja samat normaalit, joten saumaa ei näy.
Kävely ja jälki lukevat saman pinnan: maa.pinta(x, y) = näkyvä lumi, maa.painuma(x, y) = kuinka syvälle kenkä painuu, maa.pohja(x, y) = niiden erotus eli mihin kenkä osuu."""
import math

import bpy
import numpy as np

import nayttamo as N
import paikat as Q
import ranta as RA
import talo as TA

RAPPUSET = -TA.KU_Y - 3 * TA.ETENEMA                                                      # alimman askelman etureuna
TARK, YLI = .0045, .13                                                                    # tiheän paikan ruutu ja sen reunus jäljen ympärillä
# hahmon kengän pohja (shoes01) mitattuna: osuus kannasta kärkeen, sisä- ja ulkoreuna pituusakselista, m
PITUUS = .267
_U = np.array([0, .012, .04, .125, .21, .29, .375, .46, .54, .625, .71, .79, .875, .96, .988, 1.0])
_SISA = np.array([.006, .022, .035, .0387, .039, .0388, .0413, .0452, .0497, .0528, .0553, .0551, .0534, .0440, .030, .014])
_ULKO = np.array([.006, .022, .035, .041, .042, .0433, .046, .048, .0494, .0495, .048, .0419, .0382, .0250, .010, -.004])
KENKA = np.column_stack([np.r_[(_U - .5) * PITUUS, ((_U - .5) * PITUUS)[::-1]], np.r_[_ULKO, -_SISA[::-1]]])       # (eteen, ulos)


def _s(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def _reunaan(p, q):
    """Etumerkillinen matka kengän ääriviivaan: sisällä negatiivinen."""
    A, B = KENKA, np.roll(KENKA, -1, 0)
    e, w = B - A, np.stack([p, q], -1)[:, None] - A
    u = np.clip((w * e).sum(-1) / (e * e).sum(-1), 0, 1)
    d = np.linalg.norm(w - e * u[..., None], axis=-1).min(1)
    ris = ((A[:, 1] > q[:, None]) != (B[:, 1] > q[:, None])) & (p[:, None] < e[:, 0] * (q[:, None] - A[:, 1]) / np.where(e[:, 1] == 0, 1e-12, e[:, 1]) + A[:, 0])
    return np.where(ris.sum(1) % 2 == 1, -d, d)


def _tiivis(mat, maara=.42):
    """Kengän tiivistämä märkä lumi on tummempaa ja kiiltävämpää. Attribuutti "tiivis" on vain jälkien paikassa, muualla aine ei muutu."""
    t = mat.node_tree
    if "tiivis" in t.nodes:
        return
    b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED")
    a = t.nodes.new("ShaderNodeAttribute")
    a.name, a.attribute_name = "tiivis", "tiivis"
    for nimi, tyyppi, k in (("Base Color", "ShaderNodeVectorMath", (1 - maara, 1 - .84 * maara, 1 - .62 * maara)), ("Roughness", "ShaderNodeMath", .72)):
        so = b.inputs[nimi]
        if not so.links:
            continue
        vanha = so.links[0].from_socket
        m, x = t.nodes.new(tyyppi), t.nodes.new("ShaderNodeMix")
        m.operation = "MULTIPLY"
        m.inputs[1].default_value = k
        t.links.new(vanha, m.inputs[0])
        x.data_type = "RGBA" if nimi == "Base Color" else "FLOAT"
        si = [q for q in x.inputs if q.enabled]
        t.links.new(a.outputs["Fac"], si[0]); t.links.new(vanha, si[1]); t.links.new(m.outputs[0], si[2])
        t.links.new(next(q for q in x.outputs if q.enabled), so)


class _Verkko:
    """Pihan verkko säännöllisenä ruudukkona: korkeus, lumi ja kaltevuus mistä tahansa pisteestä."""
    def __init__(self, ob):
        self.ob, me = ob, ob.data
        n = len(me.vertices)
        self.V = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", self.V)
        V = self.V.reshape(-1, 3)
        self.ny = int(np.argmax(V[:, 0] != V[0, 0]))
        self.nx = n // self.ny
        self.x, self.y = V[::self.ny, 0].astype(float), V[:self.ny, 1].astype(float)
        L = np.empty(n, np.float32)
        me.attributes["lumi"].data.foreach_get("value", L)
        self.lumi = L.reshape(self.nx, self.ny)
        self._pinta()

    def _pinta(self):
        self.Z = self.V.reshape(self.nx, self.ny, 3)[..., 2].astype(float)
        self.GX, self.GY = np.gradient(self.Z, self.x, self.y)

    def muuttui(self):
        """Onko pinta vaihtunut (katon lumi putosi)? Silloin jäljet lasketaan uuteen pintaan."""
        V = np.empty_like(self.V)
        self.ob.data.vertices.foreach_get("co", V)
        if np.array_equal(V, self.V):
            return False
        self.V = V
        L = np.empty(self.nx * self.ny, np.float32)
        self.ob.data.attributes["lumi"].data.foreach_get("value", L)
        self.lumi = L.reshape(self.nx, self.ny)
        self._pinta()
        return True

    def paino(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        i, j = (np.clip(np.searchsorted(a, b, "right") - 1, 0, len(a) - 2) for a, b in ((self.x, x), (self.y, y)))
        return i, j, (x - self.x[i]) / (self.x[i + 1] - self.x[i]), (y - self.y[j]) / (self.y[j + 1] - self.y[j])

    def lue(self, A, w, ulkona=None):
        i, j, u, v = w
        z = (A[i, j] * (1 - u) + A[i + 1, j] * u) * (1 - v) + (A[i, j + 1] * (1 - u) + A[i + 1, j + 1] * u) * v
        return z if ulkona is None else np.where((np.abs(u - .5) <= .5) & (np.abs(v - .5) <= .5), z, ulkona)

    def __call__(self, x, y):
        return self.lue(self.Z, self.paino(x, y), -9.0)


class Lumimaa:
    """Näkyvä pinta oikeista verkoista (myös katolta tullut puuteri ja kasa), ja kuinka syvälle kenkä siihen painuu. Kelpaa kävelylle maaksi: lm(x, y) = kengän pohja. Luo Koti-näyttämön jälkeen."""
    uppo = 0.0

    def __init__(self, o, maa):
        self.o, self.maa = o, maa
        for f in o.paivitykset:                                                            # pihan oma tila otoksen alkuun: kasa rappusten vieressä näkyy vasta sen jälkeen
            if "_piha.<locals>" in getattr(f, "__qualname__", ""):
                f(o.t0, 0)
        self.verkot = [_Verkko(bpy.data.objects[q]) for q in ("piha", "ymparys") if q in bpy.data.objects]

    def pinta(self, x, y):
        """Lumen pinta ennen jälkiä. Kuistilla ja rappusilla askelman pinta."""
        z = np.max([v(x, y) for v in self.verkot], 0)
        x, y = np.asarray(x, float), np.asarray(y, float)
        return np.where((y > RAPPUSET) & (np.abs(x) < TA.KU_X), np.maximum(z, self.maa(x, y)), z)

    def painuma(self, x, y):
        """Kengän painuma, m: 3-7 cm lumen paksuuden mukaan, nolla kuistilla, rappusilla ja sulassa maassa. Pehmeä funktio paikasta, ei riipu jäljistä."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        Z = np.stack([v(x, y) for v in self.verkot])
        L = np.stack([v.lue(v.lumi, v.paino(x, y)) for v in self.verkot])
        k = Z.argmax(0)[None]
        z, l = np.take_along_axis(Z, k, 0)[0], np.take_along_axis(L, k, 0)[0]
        re = _s(np.minimum(np.minimum(x + 10, 11 - x), y + 15), 0, 2.0)                    # pihan reuna on laskettu alas (talo._piha): lumi on siinä yhtä paksu
        paksu = np.where(k[0] == 0, (z + .25 * (1 - re)) / np.maximum(re, .25), .12)       # piha: maa on nollassa; sen ulkopuolella hanki on tasaisen paksu
        rapuilla = (np.abs(x) < 1.15) & (y > RAPPUSET - .02)
        return np.where(rapuilla, 0.0, np.clip(.68 * paksu, .0, .066) * _s(l, .40, .62) * _s(-y, .2, .5))

    def pohja(self, x, y):
        return self.pinta(x, y) - self.painuma(x, y)

    __call__ = pohja


def jaljet_polusta(pisteet, askel=.62, leveys=.17, t_osuma=-1e6, siemen=3):
    """Vanha kulkureitti (n, 2) -> K-lista. Askel vaihtelee vähän ja varpaat osoittavat ulospäin. Listan jäljet ovat valmiina, ellei t_osuma ole funktio askeleen numerosta."""
    ra = np.asarray(pisteet, float)
    r = np.random.default_rng(siemen + int(abs(float(ra.sum())) * 100) % 997)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(ra, axis=0).T))]
    f = lambda q: np.array([np.interp(q, L, ra[:, 0]), np.interp(q, L, ra[:, 1])])
    K, l, k = [], .12, 0
    while l < L[-1]:
        d = f(min(l + .25, L[-1])) - f(max(l - .25, 0))
        d /= np.linalg.norm(d) + 1e-9
        s = 1 if k % 2 == 0 else -1                                                        # +1 = vasen jalka, kulkusuunnasta vasemmalle
        p = f(l) + np.array([-d[1], d[0]]) * (s * leveys / 2 + r.normal(0, .010))
        t = t_osuma(k) if callable(t_osuma) else t_osuma
        K.append((p[0], p[1], math.atan2(d[1], d[0]) + s * .11 + r.normal(0, .035), t, t + .7, "L" if s > 0 else "R"))
        l += askel * (1 + r.normal(0, .045))
        k += 1
    return K


def jaljet_hahmosta(o, h, paikallaan=.22):
    """K-lista siitä, missä hahmon kengät oikeasti seisovat tässä otoksessa: jälki on aina kengän alla."""
    K, n = [], len(o.t)
    for p in "LR":
        F, T_ = np.asarray(h.P[f"foot.{p}"])[:n], np.asarray(h.P[f"toe2-1.{p}"])[:n]
        il = np.r_[False, np.linalg.norm(np.diff(F[:, :2], axis=0), axis=1) * N.FPS < paikallaan, False]
        vn, vv = (np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1)] * N.FPS for q in (F, T_))
        for i, j in zip(np.flatnonzero(il[1:] & ~il[:-1]), np.flatnonzero(~il[1:] & il[:-1])):
            j = min(j, n)
            if j - i > 3:
                a, d = F[i:j].mean(0), (T_ - F)[i:j].mean(0)
                c = a + .44 * d                                                            # nilkan ja varpaan tyven välistä pohjan keskelle
                while i > 0 and vn[i - 1] < .9:                                            # kanta on maassa ennen kuin nilkka pysähtyy, ja päkiä vielä, kun nilkka jo nousee
                    i -= 1
                while j < n and vv[j] < .35:
                    j += 1
                K.append((c[0], c[1], math.atan2(d[1], d[0]), o.t[i] if i > 1 else -1e6, o.t[j] if j < n else 1e9, p))
    return K


class _Paikka:
    """Yhden verkon tiheä paikka: vain ne ruudut, joihin jälki osuu. Vanhat ruudut poistetaan sen alta."""
    def __init__(self, v, K, muut):
        self.v, self.muut = v, muut
        jaa = lambda a, on: np.concatenate([np.linspace(p, q, max(1, int(math.ceil((q - p) / TARK))) if k else 1, endpoint=False) for p, q, k in zip(a[:-1], a[1:], on)] + [a[-1:]])
        R = PITUUS / 2 + YLI
        M_ = np.zeros((v.nx - 1, v.ny - 1), bool)
        for q in K:                                                                        # ruudut, joihin suunnattu laatikko osuu
            i0, i1 = np.searchsorted(v.x, (q[0] - R, q[0] + R))
            j0, j1 = np.searchsorted(v.y, (q[1] - R, q[1] + R))
            i, j = np.arange(max(i0 - 1, 0), min(i1, v.nx - 1)), np.arange(max(j0 - 1, 0), min(j1, v.ny - 1))
            if not len(i) or not len(j):
                continue
            X, Y = (v.x[i] + v.x[i + 1])[:, None] / 2 - q[0], (v.y[j] + v.y[j + 1])[None] / 2 - q[1]
            hx, hy = (v.x[i + 1] - v.x[i])[:, None] / 2, (v.y[j + 1] - v.y[j])[None] / 2
            c, s = math.cos(q[2]), math.sin(q[2])
            pu = abs(c) * hx + abs(s) * hy, abs(s) * hx + abs(c) * hy
            M_[np.ix_(i, j)] |= (np.abs(X * c + Y * s) < R + pu[0]) & (np.abs(Y * c - X * s) < .05 + YLI + pu[1])
        # vain siellä, missä tämä verkko on pinnassa tai jäljen syvyyden verran sen alla
        if muut:
            ylla = np.max([m(*np.meshgrid(v.x, v.y, indexing="ij")) for m in muut], 0) - v.Z > .10
            M_ &= ~(ylla[:-1, :-1] & ylla[1:, :-1] & ylla[1:, 1:] & ylla[:-1, 1:])
        F0 = np.empty(len(v.ob.data.polygons) * 4, np.int32)
        v.ob.data.loops.foreach_get("vertex_index", F0)
        F0 = F0.reshape(-1, 4)
        ol = np.zeros_like(M_)
        ol[F0[:, 0] // v.ny, F0[:, 0] % v.ny] = True
        M_ &= ol                                                                          # ei ruutuja, joita verkossa ei ole
        self.tyhja = not M_.any()
        if self.tyhja:
            return
        kx, ky = M_.any(1), M_.any(0)
        x, y = jaa(v.x, kx), jaa(v.y, ky)
        i, j = (np.clip(np.searchsorted(a, (b[:-1] + b[1:]) / 2) - 1, 0, len(a) - 2) for a, b in ((v.x, x), (v.y, y)))
        T_ = M_[np.ix_(i, j)]
        on = np.pad(T_, ((0, 1), (0, 1))) | np.pad(T_, ((1, 0), (0, 1))) | np.pad(T_, ((0, 1), (1, 0))) | np.pad(T_, ((1, 0), (1, 0)))
        kai = np.pad(T_, ((0, 1), (0, 1))) & np.pad(T_, ((1, 0), (0, 1))) & np.pad(T_, ((0, 1), (1, 0))) & np.pad(T_, ((1, 0), (1, 0)))
        I = np.full(on.shape, -1, np.int32)
        a, b = np.nonzero(on)
        I[a, b] = np.arange(len(a))
        self.gx, self.gy, self.I = x, y, I
        self.x, self.y, self.reunalla = x[a], y[b], ~kai[a, b]
        n0 = lambda q: np.where(q < 0, np.arange(len(a)), q)
        P_ = np.pad(I, 1, constant_values=-1)
        self.nb = [n0(P_[a + 1 + di, b + 1 + dj]) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        self.w = v.paino(self.x, self.y)
        a, b = np.nonzero(T_)
        F = np.stack([I[a, b], I[a + 1, b], I[a + 1, b + 1], I[a, b + 1]], -1)
        self.co = np.column_stack([self.x, self.y, 0 * self.x]).astype(np.float32)
        ob, mat = v.ob, v.ob.data.materials[0]
        self.ob = Q.verkko(ob.name + ".jaljet", self.co, F, mat, dict(lumi=v.lue(v.lumi, self.w), tiivis=0 * self.x), silea=True)      # nimen alku säilyy: varjovalo löytää sen samalla nimellä
        _tiivis(mat)
        uusi = Q.verkko("vaihto", v.V.reshape(-1, 3), F0[~M_[F0[:, 0] // v.ny, F0[:, 0] % v.ny]], mat, dict(lumi=v.lumi.ravel()), silea=True)
        vanha, ob.data = ob.data, uusi.data
        bpy.data.objects.remove(uusi)
        bpy.data.meshes.remove(vanha)
        self.ob.parent = ob.parent
        for q in (self.ob, ob):
            q.data.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT")
        self.pohjalle()

    def pohjalle(self):
        """Pinta ilman jälkiä ja normaalit, jotka jatkuvat sauman yli."""
        v = self.v
        self.z0 = v.lue(v.Z, self.w)
        self.sx, self.sy = v.lue(v.GX, self.w), v.lue(v.GY, self.w)
        self.muu = np.max([m(self.x, self.y) for m in self.muut], 0) if self.muut else np.full(len(self.x), -9.0)
        self.paalla = np.maximum(self.z0, self.muu)
        self.lumi = v.lue(v.lumi, self.w)
        self._normaalit(v.ob, v.GX.ravel(), v.GY.ravel())

    @staticmethod
    def _normaalit(ob, gx, gy):
        n = np.column_stack([-gx, -gy, np.ones(len(gx))])
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        ob.data.attributes["custom_normal"].data.foreach_set("vector", n.astype(np.float32).ravel())
        ob.data.update()

    def ikkuna(self, x, y, s):
        a, b = np.searchsorted(self.gx, (x - s, x + s)), np.searchsorted(self.gy, (y - s, y + s))
        k = self.I[a[0]:a[1], b[0]:b[1]]
        return k[(k >= 0)]

    def aseta(self, D, R):
        """D = kuopan syvyys pinnasta, R = noussut lumi."""
        z = np.minimum(self.z0, self.paalla - D) + np.where(self.z0 >= self.muu - .002, R, 0)
        z = np.where(self.reunalla, self.z0, z)
        self.z = z
        e, (r, l, u, d) = z - self.z0, self.nb
        self._z(z)
        self.ob.data.attributes["tiivis"].data.foreach_set("value", (_s(-e, .010, .034) * .9).astype(np.float32))
        self._normaalit(self.ob, self.sx + (e[r] - e[l]) / np.maximum(self.x[r] - self.x[l], 1e-6), self.sy + (e[u] - e[d]) / np.maximum(self.y[u] - self.y[d], 1e-6))

    def _z(self, z):
        self.co[:, 2] = z
        self.ob.data.vertices.foreach_set("co", self.co.ravel())


class Jaljet:
    """K = [(x, y, suunta, t_osuma, t_irti, 'L'/'R')]: kengän pohjan keskikohta maailmassa, suunta atan2(dy, dx). Luo ennen varjovaloa, jotta kaista osuu myös jälkiin."""
    PAINUU = .12

    def __init__(self, o, maa, K, lumi=None, paakkuja=22, siemen=4):
        self.o = o
        self.lm = lumi or (maa if isinstance(maa, Lumimaa) else Lumimaa(o, maa))
        K = [q for q in K if q[3] < o.t1 + .5]
        sy = [float(self.lm.painuma(q[0], q[1])) for q in K]
        self.K, self.syv = [q for q, s in zip(K, sy) if s > .014], [s for s in sy if s > .014]          # sulaan maahan ja rappusille ei tule jälkeä
        self.tila, self.paikat = None, []
        if not self.K:
            return
        V = self.lm.verkot
        self.paikat = [p for p in (_Paikka(v, self.K, [m for m in V if m is not v]) for v in V) if not p.tyhja]
        self._muodot()
        self._paakut(paakkuja, siemen)
        o.joka(self.paivita)

    def pinta(self, x, y):
        return self.lm.pinta(x, y)

    def painuma(self, x, y):
        return self.lm.painuma(x, y)

    def _muodot(self):
        """Jokaisen jäljen valmis muoto kussakin paikassa: (indeksit, syvyys, valli, muru, osuus kannasta kärkeen)."""
        self.muoto = []
        for (x, y, su, _, _, ja), syv in zip(self.K, self.syv):
            c, s, ul = math.cos(su), math.sin(su), 1 if ja == "L" else -1
            a, b = np.meshgrid(np.linspace(-.12, .12, 7), (-.03, 0, .03))
            a, b = a.ravel(), b.ravel()
            G = np.column_stack([a, b, np.ones(len(a))])
            t = np.linalg.lstsq(G, self.lm.pinta(x + a * c - b * s, y + a * s + b * c), rcond=None)[0]
            t[:2] = np.clip(t[:2], -.18, .18)                                              # jalkaterä myötäilee rinnettä mutta ei nyppylöitä
            rivi = []
            for pa in self.paikat:
                k = pa.ikkuna(x, y, PITUUS / 2 + YLI)
                dx, dy = pa.x[k] - x, pa.y[k] - y
                p, q = dx * c + dy * s, dy * c - dx * s
                u = p / PITUUS + .5
                n1, n2 = RA.kohina(pa.x[k], pa.y[k], .055, 2, 5), RA.kohina(pa.x[k], pa.y[k], .018, 2, 9)
                d = _reunaan(p, q * ul) - .005 + .012 * np.exp(-((u - .41) / .10) ** 2) + .004 * n1 + .004 * n2                    # kenkä mahtuu kuoppaan, reuna on rakeinen
                pohja = t[2] + t[0] * p + t[1] * q - syv - .005 * np.exp(-((u - .13) / .11) ** 2) - .004 * np.exp(-((u - .72) / .14) ** 2) + .30 * syv * np.exp(-((u - .41) / .085) ** 4) + .0022 * n2
                kuvio = np.where(np.abs(u - .41) > .11, np.cos(2 * np.pi * (p + .10 * np.abs(q) * np.sign(u - .41)) / .0185), 0)      # pohjan poikkiurat, kantalapun ja päkiän alla
                pohja = pohja + .0026 * np.clip(kuvio * 1.6, -1, 1) * _s(-d, .004, .014) * np.clip(1 + .9 * n1, .2, 1.4)
                syvyys = np.maximum(pa.paalla[k] - pohja, 0)
                w = np.maximum(.009 + .20 * syv + .006 * n1, .006)                         # märkä lumi seisoo lähes pystyssä, yläreuna murtuu
                D = syvyys * (1 - _s(d, 0, w)) + .10 * syv * np.exp(-(np.maximum(d, 0) / .035) ** 2) * (d > 0)      # ympärillä pinta painuu vähän mukana
                D = np.where(d > w, np.minimum(D, .10 * syv), D)
                et = _s(u, .55, 1.05)
                R = (.10 * syv + .17 * syv * et) * np.exp(-((d - w - .010) / .013) ** 2) * np.clip(.75 + 1.0 * n1 + .8 * n2, 0, 1.7)
                m = np.exp(-((p - PITUUS / 2 - .040) / .026) ** 2 - ((q * ul + .010) / .036) ** 2) * np.clip(.7 + .9 * n1 + 1.1 * n2, 0, 1.8) * .22 * syv      # kärki työntää lunta eteensä
                rei = _s(YLI - d, 0, .04)
                rivi.append((k, D * rei, R * rei, m * rei, u))
            self.muoto.append(rivi)

    def _paakut(self, n, siemen):
        """Irtopaakut jäljen reunalla, eniten kärjen edessä."""
        import bmesh
        self.pob = None
        r = np.random.default_rng(siemen)
        pa = max(self.paikat, key=lambda q: len(q.x))
        P, S, J = [], [], []
        for j, ((x, y, su, _, _, ja), syv) in enumerate(zip(self.K, self.syv)):
            c, s, ul = math.cos(su), math.sin(su), 1 if ja == "L" else -1
            i = r.integers(0, len(KENKA), n)
            e = r.random(n) < .5                                                           # puolet kulkusuuntaan
            kp = KENKA[i] * (1 + np.abs(r.normal(.10, .13, (n, 1))) * [1, 2.0])
            kp[e] = np.column_stack([PITUUS / 2 + .015 + r.exponential(.032, n), r.normal(-.008, .036, n)])[e]
            p, q = kp[:, 0], kp[:, 1] * ul
            P.append(np.column_stack([x + p * c - q * s, y + p * s + q * c]))
            S.append(np.clip(.0030 * r.lognormal(0, .55, n), .0014, .0095) * (.6 + .4 * syv / .06))
            J.append(np.full(n, j))
        if not n:
            return
        self.pp, self.pj = np.concatenate(P), np.concatenate(J)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        U, F = np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        m = len(self.pp)
        d = r.normal(size=(m, 6, 3))
        d /= np.linalg.norm(d, axis=2, keepdims=True)
        k = 1 + np.einsum("nmk,nk->nm", np.exp((np.einsum("mc,nkc->nmk", U, d) - 1) * 4.0), r.uniform(-.40, .35, (m, 6)))
        self.pr = np.concatenate(S)
        self.pV = U[None] * k[..., None] * r.uniform(.65, 1.2, (m, 1, 3)) * self.pr[:, None, None]
        self.pk = []
        for q in self.paikat:                                                              # lähin tiheä kärki, josta paakun korkeus luetaan
            i, j = (np.clip(np.searchsorted(g, a), 0, len(g) - 1) for g, a in ((q.gx, self.pp[:, 0]), (q.gy, self.pp[:, 1])))
            self.pk.append(q.I[i, j])
        self.pob = Q.verkko("piha.paakut", self.pV.reshape(-1, 3), (F[None] + np.arange(m)[:, None, None] * len(U)).reshape(-1, 3), pa.ob.data.materials[0], dict(lumi=np.ones(m * len(U))), silea=True)

    def paivita(self, t, i):
        muuttui = [p.v.muuttui() for p in self.paikat]
        if any(muuttui):                                                                   # katon lumi tuli pihalle
            for p in self.paikat:
                p.pohjalle()
            self._muodot()
        # kanta ensin, kärki .04 s perässä; kärjen eteen murenee, kun jalka ponnistaa irti
        a = np.array([np.clip((t - q[3]) / self.PAINUU, 0, 1.4) for q in self.K])
        b = np.array([float(_s(t, q[4] - .14, q[4] + .04)) for q in self.K])
        tila = (a.tobytes(), b.tobytes())
        if tila == self.tila and not any(muuttui):
            return
        self.tila = tila
        for n, pa in enumerate(self.paikat):
            D, R = np.zeros(len(pa.x)), np.zeros(len(pa.x))
            for rivi, a_, b_ in zip(self.muoto, a, b):
                if a_ <= 0:
                    continue
                k, d, v, m, u = rivi[n]
                s = _s(a_ - .33 * np.clip(u, 0, 1), 0, 1.0) if a_ < 1.4 else 1.0
                D[k], R[k] = np.maximum(D[k], d * s), np.maximum(R[k] * (1 - np.clip(d * s / .012, 0, 1)), v * s + m * b_)       # uusi jälki painaa vanhan vallin alleen
            pa.aseta(D, R)
        if self.pob is not None:
            z = np.max([np.where(k >= 0, p.z[k], -9) for k, p in zip(self.pk, self.paikat)], 0)
            s = np.where(np.arange(len(self.pj)) % 2 == 0, _s(a, .5, 1.3)[self.pj], b[self.pj]) * (z > -5)
            c = np.column_stack([self.pp, z + .35 * self.pr])
            self.pob.data.vertices.foreach_set("co", (self.pV * s[:, None, None] + c[:, None]).astype(np.float32).ravel())
            self.pob.data.update()
