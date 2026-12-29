"""Lumi, joka painuu. Hangen pinta väistää jokaista jalkaa ja sorkkaa: se on aina jalan alapuolella, ja painauma jää. Siksi mikään ei kävele pinnalla eikä mikään mene lumen läpi.
Kahlaaminen: askel painuu hankeen, jalka on nostettava reiästä ylös ja vietävä pinnan yli, vartalo tekee työtä."""
import math

import bpy
import numpy as np

import demo as DE
import liike as M
import nayttamo as N
import paikat as Q
import ranta as RA
import tunturi as TU

S_ = M.pehmea


def viivat(a, b, c, d, harva, tihea, lev=6.0):
    """Harvan ruudukon viivat a..b, jotka tihenevät välille c..d ja sen reunoille: harva maa voi silloin alkaa täsmälleen tarkan maan reunasta."""
    n = int(round(lev / tihea)) + 1
    return np.r_[np.arange(a, c - lev - harva / 2, harva), np.linspace(c - lev, c, n)[:-1], np.linspace(c, d, int(round((d - c) / tihea)) + 1), np.linspace(d, d + lev, n)[1:], np.arange(d + lev + harva, b, harva)]


class Hanki:
    """Tarkka hanki kuvan kohdalla. painajat: funktioita i -> [(x, y, z, sade_eteen, sade_sivulle, suunta)] (jalkapohjan alapinta). Painaumat kertyvät ruutu ruudulta."""
    def __init__(self, o, maa, mat, x0, x1, y0, y1, tark=.045, reuna=.045):
        self.o, self.x0, self.y0, self.d, self.reuna = o, x0, y0, tark, reuna
        xs, ys = np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark)
        self.X, self.Y = np.meshgrid(xs, ys, indexing="ij")
        self.Z0 = np.asarray(maa(self.X, self.Y), float)
        self.koh = 1 + .30 * RA.kohina(self.X, self.Y, .16, 2, 5)                            # rosoinen reuna: lumi murtuu eikä leikkaudu
        n, k = self.X.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        self.co = np.stack([self.X, self.Y, self.Z0], -1).astype(np.float32)
        self.ob = Q.verkko("hanki_lahi", self.co.reshape(-1, 3), F, mat, dict(tie=maa.tieosuus(self.X, self.Y).ravel()) if hasattr(maa, "tieosuus") else None, silea=True)
        self.painajat, self.vanhat, self.kehys = [], [], False
        self._alusta()
        o.joka(self.paivita)

    def reunaan(self, maa, xs, ys):
        """4K: tarkan maan reuna kulkee ympäröivän ruudukon viivoilla (xs, ys), joten väliin ei jää rakoa."""
        x, y = self.X[:, 0], self.Y[0]
        for i in (0, -1):
            self.Z0[i] = np.interp(y, ys, np.asarray(maa(np.full(len(ys), x[i]), ys), float))
            self.Z0[:, i] = np.interp(x, xs, np.asarray(maa(xs, np.full(len(xs), y[i])), float))
        self.kehys = True
        self._alusta()

    def _alusta(self):
        self.P, self.R, self.i = self.Z0.copy(), np.zeros_like(self.Z0), -1
        for q in self.vanhat:
            self.paina(*q)

    def lisaa(self, fn):
        self.painajat.append(fn)

    def jalki(self, lista):
        """Valmiit jäljet ennen otosta."""
        self.vanhat += list(lista)
        for q in lista:
            self.paina(*q)

    def paina(self, x, y, z, a, b, su):
        """Yksi painallus: pinta laskee jalan alle, seinämä on jyrkkä ja reunalle nousee pieni valli. su = suunta (0 = -y, kuten hahmoilla)."""
        s = max(a, b) * 2.1
        i0, i1 = int((x - s - self.x0) / self.d), int((x + s - self.x0) / self.d) + 2
        j0, j1 = int((y - s - self.y0) / self.d), int((y + s - self.y0) / self.d) + 2
        i0, j0 = max(i0, 0), max(j0, 0)
        if i1 <= i0 or j1 <= j0 or i0 >= self.X.shape[0] or j0 >= self.X.shape[1]:
            return
        w = (slice(i0, i1), slice(j0, j1))
        dx, dy = self.X[w] - x, self.Y[w] - y
        c, si = math.sin(su), -math.cos(su)
        r = np.sqrt(((dx * c + dy * si) / a) ** 2 + ((-dx * si + dy * c) / b) ** 2) * self.koh[w]
        syv = self.Z0[w] - z
        if syv.max() < .012:
            return
        u = np.clip((r - .82) / .34, 0, 1)
        koh = z + np.maximum(syv, 0) * u * u * (3 - 2 * u)
        self.P[w] = np.where(r < 1.16, np.minimum(self.P[w], koh), self.P[w])
        self.R[w] = np.maximum(self.R[w], self.reuna * np.clip(syv / .22, 0, 1) * np.exp(-((r - 1.42) / .26) ** 2))

    def paivita(self, t, i):
        if i < self.i:
            self._alusta()
        for k in range(self.i + 1, i + 1):
            for fn in self.painajat:
                for q in fn(k):
                    self.paina(*q)
        self.i = max(i, self.i)
        painunut = np.clip((self.Z0 - self.P) / .05, 0, 1)
        self.co[..., 2] = self.P + self.R * (1 - painunut)
        if self.kehys:
            for i in (0, -1):
                self.co[i, :, 2], self.co[:, i, 2] = self.Z0[i], self.Z0[:, i]
        self.ob.data.vertices.foreach_set("co", self.co.ravel())
        self.ob.data.update()


class Puuteri:
    """Puuterilumen hanki: harva verkko, joka tihenee jälkien kohdalla (jako kertaa) kameran lähellä. Jälki: kengän painallus pohjalla, vino seinämä, pyöristynyt yläreuna ja irtopaakkuja. Pinta on aina jalan ja renkaan alapuolella.
    Painajat palauttavat jalan painalluksia (x, y, z, a, b, suunta) tai nimettyjä jälkiä ("rengas", ...), ("kuoppa", ...), ("kasa", ...), ("ura", ...)."""
    LAATTA = 6                                                                            # tihennettävän palan koko harvoina ruutuina

    def __init__(self, o, maa, mat, x0, x1, y0, y1, tark=.045, jako=3, reuna=.022, lahella=18.0):
        self.o, self.maa, self.mat, self.x0, self.y0, self.f, self.reuna, self.lahella = o, maa, mat, x0, y0, jako, reuna, lahella
        self.X, self.Y = np.meshgrid(np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark), indexing="ij")
        self.dk, self.d = tark, tark / jako
        self.painajat, self.vanhat, self.i, self.I = [], [], -1, None
        self.kehys, self.reunat = None, None                                                 # kehys = (xs, ys): ympäröivän hangen viivat. Silloin reuna kulkee täsmälleen sen särmää pitkin, eikä väliin jää rakoa (metsa.maa_verkot)
        self.ob = bpy.data.objects.new("hanki_lahi", bpy.data.meshes.new("hanki_lahi"))
        bpy.context.scene.collection.objects.link(self.ob)
        o.joka(self.paivita)

    def lisaa(self, fn):
        self.painajat.append(fn)

    def jalki(self, lista):
        """Valmiit jäljet ennen otosta."""
        self.vanhat += list(lista)

    # ----- verkko -----
    def _tiheat(self):
        """Mitkä palat tihennetään: ne, joihin tulee jälki ja jotka ovat kameran lähellä."""
        n, k, c = self.X.shape[0] - 1, self.X.shape[1] - 1, self.LAATTA
        M_ = np.zeros((n // c + 1, k // c + 1), bool)
        P = [np.asarray(q[1], float)[:, :2] if q[0] == "ura" else np.array([[q[1], q[2]] if isinstance(q[0], str) else q[:2]], float) for q in self.vanhat]
        P += [np.asarray(fn.alue(), float) for fn in self.painajat if hasattr(fn, "alue")]
        if P:
            P = np.concatenate(P)
            K = getattr(self.o, "kP", None)
            if K is not None:
                j = np.unique(np.linspace(0, len(K) - 1, 7).astype(int))
                z = np.asarray(self.maa(P[:, 0], P[:, 1]), float)
                P = P[np.min([np.linalg.norm(np.column_stack([P, z]) - K[a], axis=1) * 28 / self.o.kL[a] for a in j], 0) < self.lahella]
            for dx in np.linspace(-.36, .36, 5):
                for dy in np.linspace(-.36, .36, 5):
                    a, b = np.floor((P[:, 0] + dx - self.x0) / self.dk / c).astype(int), np.floor((P[:, 1] + dy - self.y0) / self.dk / c).astype(int)
                    s = (a >= 0) & (b >= 0) & (a < M_.shape[0]) & (b < M_.shape[1])
                    M_[a[s], b[s]] = True
        return M_.repeat(c, 0).repeat(c, 1)[:n, :k]

    def _rakenna(self):
        C, f = self._tiheat(), self.f
        n, k = C.shape
        nur = lambda A: np.pad(A, ((0, 1), (0, 1))) | np.pad(A, ((1, 0), (0, 1))) | np.pad(A, ((0, 1), (1, 0))) | np.pad(A, ((1, 0), (1, 0)))      # ruudut -> niiden kulmat
        C2 = C.repeat(f, 0).repeat(f, 1)
        on = nur(C2)
        on[::f, ::f] = True
        self.I = I = np.full(on.shape, -1, np.int32)
        I[on] = np.arange(on.sum())
        i, j = np.nonzero(on)
        nelio = lambda i, j, w: np.stack([I[i, j], I[i + w, j], I[i + w, j + w], I[i, j + w]], -1)
        a, b = np.nonzero(~C)
        F = np.concatenate([nelio(*np.nonzero(C2), 1), nelio(a * f, b * f, f)])
        # tiheän ja harvan raja: välikärjet harvan ruudun reunaviivalle, joten rakoa ei synny
        H = np.pad(~C, 1)                                                                  # harvat ruudut, reunat mukana
        S = []
        for ak in (0, 1):
            p, q = (i, j) if ak == 0 else (j, i)
            s = np.flatnonzero((p % f > 0) & (q % f == 0))
            ci, cj = i[s] // f, j[s] // f
            r = H[ci + 1, cj + 1] | (H[ci + 1, cj] if ak == 0 else H[ci, cj + 1])
            s, ci, cj = s[r], ci[r], cj[r]
            S.append((s, I[ci * f, cj * f], I[(ci + 1) * f, cj * f] if ak == 0 else I[ci * f, (cj + 1) * f], (p[s] % f) / f))
        self.sauma = [np.concatenate(q) for q in zip(*S)]
        self.x, self.y = self.x0 + i * self.d, self.y0 + j * self.d
        self.Z00 = np.asarray(self.maa(self.x, self.y), float)
        if self.kehys is not None:
            xs, ys = self.kehys
            for r, u, v, rivi in ((i == 0, self.y, ys, lambda w: self.maa(np.full(len(w), self.x0), w)), (i == n * f, self.y, ys, lambda w: self.maa(np.full(len(w), self.x0 + n * f * self.d), w)),
                                  (j == 0, self.x, xs, lambda w: self.maa(w, np.full(len(w), self.y0))), (j == k * f, self.x, xs, lambda w: self.maa(w, np.full(len(w), self.y0 + k * f * self.d)))):
                w = v[(v > u.min() - 1) & (v < u.max() + 1)]
                self.Z00[r] = np.interp(u[r], w, np.asarray(rivi(w), float))
            self.reunat = np.flatnonzero((i == 0) | (i == n * f) | (j == 0) | (j == k * f))
        self.n1, self.n2 = RA.kohina(self.x, self.y, .085, 2, 5), RA.kohina(self.x, self.y, .03, 2, 9)
        self.co = np.stack([self.x, self.y, self.Z00], -1).astype(np.float32)
        ob = Q.verkko("hanki_lahi", self.co, F, self.mat, dict(tie=self.maa.tieosuus(self.x, self.y)) if hasattr(self.maa, "tieosuus") else None, silea=True)
        vanha, self.ob.data = self.ob.data, ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(vanha)
        self._paakut(np.flatnonzero(nur(C2)[on]))

    def _paakut(self, tih):
        """Irtopaakut: pieniä lumipaloja, jotka näkyvät vain siellä, missä jäljen reuna on noussut."""
        r = np.random.default_rng(8)
        self.pk = r.choice(tih, min(len(tih) // 45, 6000), replace=False) if len(tih) else tih
        n = len(self.pk)
        if not n:
            return
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        U, F = np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        d = r.normal(size=(n, 6, 3))
        d /= np.linalg.norm(d, axis=2, keepdims=True)
        s = 1 + np.einsum("nmk,nk->nm", np.exp((np.einsum("mc,nkc->nmk", U, d) - 1) * 4.0), r.uniform(-.40, .35, (n, 6)))
        self.pV = U[None] * s[..., None] * r.uniform(.65, 1.15, (n, 1, 3)) * np.minimum(.0065 * r.lognormal(0, .5, n), .016)[:, None, None]
        self.pp, self.pk_raja = r.uniform(-.5, .5, (n, 2)) * self.d, r.uniform(.25, 1.1, n)
        self.pob = Q.verkko("hanki_paakut", self.pV.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None] * len(U)).reshape(-1, 3), self.mat, dict(tie=np.repeat(self.maa.tieosuus(self.x[self.pk], self.y[self.pk]), len(U))) if hasattr(self.maa, "tieosuus") else None, silea=True)

    def _alusta(self):
        self.Z0, self.P, self.R, self.K, self.i = self.Z00.copy(), self.Z00.copy(), np.zeros_like(self.Z00), np.zeros_like(self.Z00), -1
        for q in self.vanhat:
            self.tee(q)
        self._merkitse_urat()

    def _merkitse_urat(self, lev=.021):
        """Renkaan ura attribuuttina "ura": aurattu tie on kova, joten sinne jää tummempi, tiivis viiva eikä juuri kuoppaa."""
        u = np.zeros(len(self.x), np.float32)
        for q in self.vanhat:
            if q[0] != "ura":
                continue
            ra = np.asarray(q[1], float)
            for A_, B_ in zip(ra[:-1], ra[1:]):
                k = self._ikkuna(min(A_[0], B_[0]) - .08, max(A_[0], B_[0]) + .08, min(A_[1], B_[1]) - .08, max(A_[1], B_[1]) + .08)
                ab = B_[:2] - A_[:2]
                t = np.clip(((self.x[k] - A_[0]) * ab[0] + (self.y[k] - A_[1]) * ab[1]) / (ab @ ab), 0, 1)
                d = np.hypot(self.x[k] - A_[0] - t * ab[0], self.y[k] - A_[1] - t * ab[1])
                u[k] = np.maximum(u[k], np.clip((lev + .010 - d) / .014, 0, 1) * np.clip(.78 + .5 * self.n1[k], .35, 1))
        if u.any():
            a = self.ob.data.attributes.get("ura") or self.ob.data.attributes.new("ura", "FLOAT", "POINT")
            a.data.foreach_set("value", u)

    # ----- jäljet -----
    def tee(self, q):
        getattr(self, "_" + q[0])(*q[1:]) if isinstance(q[0], str) else self.paina(*q)

    def _ikkuna(self, x0, x1, y0, y1):
        a, b = max(int((x0 - self.x0) / self.d), 0), max(int((y0 - self.y0) / self.d), 0)
        c, d = int((x1 - self.x0) / self.d) + 2, int((y1 - self.y0) / self.d) + 2
        s = self.I[a:max(c, 0), b:max(d, 0)]
        return s[s >= 0]

    def _paikallinen(self, x, y, su, s):
        """Kärjet ruudussa pisteen ympärillä: (indeksit, matka eteen, matka sivulle). su = suunta (0 = -y, kuten hahmoilla)."""
        k = self._ikkuna(x - s, x + s, y - s, y + s)
        dx, dy, c, si = self.x[k] - x, self.y[k] - y, math.sin(su), -math.cos(su)
        return k, dx * c + dy * si, dy * c - dx * si

    def _painu(self, k, d, pohja, w, valli):
        """Pinta laskee pohjaan, kun d < 0; siitä vino seinämä, joka loivenee pyöreäksi yläreunaksi matkalla w."""
        u = np.clip(d / w, 0, 1)
        koh = pohja + np.maximum(self.Z0[k] - pohja, 0) * (1 - (1 - u) ** 2.3)
        self.P[k] = np.where(u < 1, np.minimum(self.P[k], koh), self.P[k])
        self.R[k] = np.maximum(self.R[k], valli * np.exp(-((d - w - .012) / .032) ** 2) * np.clip(.55 + .9 * self.n1[k] + .3 * self.n2[k], .08, 1.25))

    def paina(self, x, y, z, a, b, su):
        """Yksi jalka: puolipituus a, puolileveys b. Kantapää ja päkiä painuvat syvimmälle."""
        k, p, q = self._paikallinen(x, y, su, a + .24)
        if not len(k):
            return
        syv = float((self.Z0[k] - z).max())
        if syv < .012:
            return
        b_ = b * (1 - .15 * np.exp(-((p + .02) / .05) ** 2)) if a > .15 else b
        d = np.hypot(np.maximum(np.abs(p) - (a - b), 0), q) - b_ + .025 + .010 * self.n1[k] + .005 * self.n2[k]
        pohja = z - .012 * np.exp(-((p - .45 * a) / (.36 * a)) ** 2 - (q / (.6 * b)) ** 2) - .014 * np.exp(-((p + .62 * a) / (.24 * a)) ** 2 - (q / (.5 * b)) ** 2) - .003 * (1 + self.n2[k])
        self._painu(k, d, pohja, .028 + .24 * min(syv, .35), self.reuna * min(syv / .20, 1))

    def _ura(self, rata, lev=.019):
        """Renkaan ura: rata [(x, y, pohjan z)]. Kapea ja siisti."""
        ra = np.asarray(rata, float)
        for A_, B_ in zip(ra[:-1], ra[1:]):
            k = self._ikkuna(min(A_[0], B_[0]) - .12, max(A_[0], B_[0]) + .12, min(A_[1], B_[1]) - .12, max(A_[1], B_[1]) + .12)
            ab = B_[:2] - A_[:2]
            u = np.clip(((self.x[k] - A_[0]) * ab[0] + (self.y[k] - A_[1]) * ab[1]) / (ab @ ab), 0, 1)
            d = np.hypot(self.x[k] - A_[0] - u * ab[0], self.y[k] - A_[1] - u * ab[1]) - lev + .0015 * self.n1[k]
            self._painu(k, d, A_[2] + u * (B_[2] - A_[2]), .020, self.reuna * .30)

    def _rengas(self, x, y, z, su, kall=0.0, sade=.345, lev=.023):
        """Rengas hangessa: pinta kulkee renkaan kaaren alla. z = renkaan alin kohta, kall = kallistus sivulle (m/m)."""
        k, p, q = self._paikallinen(x, y, su, sade)
        s = np.abs(p) < sade
        k, p, q = k[s], p[s], q[s]
        ko = sade - np.sqrt(sade ** 2 - p ** 2)
        self._painu(k, np.abs(q - kall * ko) - lev + .002 * self.n1[k], z - .004 + ko, .024, self.reuna * .30)

    def _kuoppa(self, x, y, z, su, pit, lev=.030):
        """Sutivan renkaan kaivama kuoppa: syvin renkaan alla, nousee taaksepäin matkalla pit."""
        k, p, q = self._paikallinen(x, y, su, pit + .12)
        s = (p < .06) & (p > -pit)
        k, u, q = k[s], np.clip(-p[s] / pit, 0, 1), q[s]
        self._painu(k, np.abs(q) - lev * (1 - .35 * u) + .007 * self.n1[k] + .004 * self.n2[k], z - .004 + (self.Z0[k] - z) * u ** 1.6, .045, self.reuna)

    def _kasa(self, x, y, h, a, b, su):
        """Lennähtänyt lumi kasana: nostaa pintaa."""
        k, p, q = self._paikallinen(x, y, su, 2.6 * max(a, b))
        g = h * np.exp(-(p / a) ** 2 - (q / b) ** 2) * np.clip(1 + .42 * self.n1[k] + .12 * self.n2[k], .3, 1.6)
        d = np.maximum(g - self.K[k], 0)
        self.K[k] += d
        self.Z0[k] += d
        self.P[k] = np.minimum(self.Z0[k], self.P[k] + 2.2 * d)                              # täyttää myös vanhan uran

    # ----- ruutu -----
    def paivita(self, t, i):
        if self.I is None:
            self._rakenna()
            self._alusta()
        if i < self.i:
            self._alusta()
        for k in range(self.i + 1, i + 1):
            for fn in self.painajat:
                for q in fn(k):
                    self.tee(q)
        self.i = max(i, self.i)
        nousu = self.R * (1 - np.clip((self.Z0 - self.P) / .05, 0, 1))
        z = self.P + nousu
        h, a, b, w = self.sauma
        z[h] = z[a] * (1 - w) + z[b] * w
        if self.reunat is not None:                                                         # jälki ei paina reunaa irti ympäröivästä hangesta
            z[self.reunat] = self.Z00[self.reunat]
        self.co[:, 2] = z
        self.ob.data.vertices.foreach_set("co", self.co.ravel())
        self.ob.data.update()
        if len(self.pk):
            k = self.pk
            s = np.clip((nousu[k] / self.reuna + self.K[k] / .03 - self.pk_raja) * 6, 0, 1)
            c = np.column_stack([self.x[k] + self.pp[:, 0], self.y[k] + self.pp[:, 1], z[k] + .0015])
            self.pob.data.vertices.foreach_set("co", (self.pV * s[:, None, None] + c[:, None]).astype(np.float32).ravel())
            self.pob.data.update()


def pyoran_jaljet(X, B, ohjaus, kuoppa=None):
    """Pyörän renkaat painajina: X, B, ohjaus = pyörän origo, asento (kehon akselit) ja ohjauskulma joka ruudulle. kuoppa(i) -> takana olevan kuopan pituus m."""
    import ajo as A
    X, B = np.asarray(X, float), np.asarray(B, float)
    Bo = B @ A.ohjauskierto(np.asarray(ohjaus, float))[0]

    def kosketus(napa, R):
        """Renkaan alin kohta, kulkusuunta ja kallistus navan paikasta ja akselin suunnasta."""
        n = R @ np.array([1.0, 0, 0])
        v = np.array([0, 1.0, 0]) - n * n[:, 1:2]
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        e = np.cross(n, v)
        return napa - A.R_PYORA * v, np.arctan2(e[:, 0], e[:, 2]), -n[:, 1]
    ta, su, kt = kosketus(X + B @ A.TAKA, B)
    et, se, ke = kosketus(X + B @ A.OHJ_P + Bo @ (A.ETU - A.OHJ_P), Bo)
    e = B @ np.array([0, 0, 1.0])

    def fn(i):
        i = min(max(i, 0), len(X) - 1)
        out = [("rengas", p[i][0], -p[i][2], p[i][1], s[i], k[i]) for p, s, k in ((ta, su, kt), (et, se, ke))]
        if kuoppa and kuoppa(i) > .05:
            out.append(("kuoppa", ta[i][0], -ta[i][2], ta[i][1], su[i], kuoppa(i)))
        return out
    fn.alue = lambda: np.concatenate([np.column_stack([p[:, 0] + e[:, 0] * s, -p[:, 2] - e[:, 2] * s]) for p in (ta, et) for s in (-.5, -.25, 0, .25)])
    fn.taka, fn.etu, fn.su = ta, et, su
    return fn


def kasautuu(jl, maara, koko):
    """Sutivan renkaan heittämä lumi kasana kuopan takana. maara(i) 0..1 kasvaa sutaisuista; koko = (korkeus, puolipituus, puolileveys)."""
    def fn(i):
        i = min(max(i, 0), len(jl.taka) - 1)
        m, p, su = maara(i), jl.taka[i], jl.su[i]
        s = .52 + .20 * m
        return [("kasa", p[0] - s * math.sin(su), -p[2] + s * math.cos(su), koko[0] * m, koko[1] * (.7 + .3 * m), koko[2], su)] if m > .02 else []
    fn.alue = lambda: np.concatenate([np.column_stack([jl.taka[:, 0] - s * np.sin(jl.su), -jl.taka[:, 2] + s * np.cos(jl.su)]) for s in (.4, .7, 1.0)])
    return fn


def tulojalki(maa, tulo, jl, heitto=.014, vali=.08):
    """Pyörän tulojälki: kummankin renkaan ura lähes päällekkäin. tulo = pisteet (x, y), jotka jatkuvat takarenkaan ja eturenkaan alle; ura on yhtä syvä kuin rengas siinä, missä pyörä nyt on."""
    ta, et = jl.taka[0], jl.etu[0]
    P = np.vstack([np.asarray(tulo, float), [ta[0], -ta[2]], [et[0], -et[2]]])
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    l = np.linspace(0, L[-1], max(3, int(L[-1] / vali)))
    p = np.column_stack([M.gauss(np.interp(l, L, P[:, k]) - np.interp(l, l[[0, -1]], P[[0, -1], k]), 3) + np.interp(l, l[[0, -1]], P[[0, -1], k]) for k in (0, 1)])
    sy = np.mean([float(maa(q[0], -q[2])) - q[1] for q in (ta, et)])
    n = np.gradient(p, axis=0)
    n = np.column_stack([-n[:, 1], n[:, 0]]) / np.linalg.norm(n, axis=1, keepdims=True)
    h = heitto * (np.sin(l * 2.1) + .5 * np.sin(l * 5.3)) * np.clip((L[-1] - l - 1.2) / .8, 0, 1)
    z = np.asarray(maa(p[:, 0], p[:, 1]), float) - sy * np.clip(.86 + .10 * np.sin(l * 1.7), 0, 1)
    return [("ura", np.column_stack([p, z])), ("ura", np.column_stack([p + n * h[:, None], z]))]


def kengat(h, e, n):
    """Hänen jalkansa painajina: kenkä ja sen yläpuolella oleva sääri. Luetaan esityksestä, joten pinta on aina jalan alla."""
    P = e.P()
    ulos = []
    for i in range(n):
        rivi = []
        for q in "LR":
            nil, var = P[f"foot.{q}"][i], P[f"toe2-1.{q}"][i]
            d = var - nil
            su = math.atan2(d[0], d[2])
            po = min(nil[1] - .085, var[1] - .022)                                           # pohjan alin kohta
            kx, kz = nil[0] + d[0] * .38, nil[2] + d[2] * .38
            rivi.append((kx, -kz, po, .185, .092, su))
        ulos.append(rivi)
    fn = lambda i: ulos[min(max(i, 0), n - 1)]
    fn.alue = lambda: np.array([q[:2] for rivi in ulos for q in rivi])
    return fn


def poron_jaljet(o, to, siemen=6):
    """Sorkat painajiksi, ja seisoville poroille jälki, jota pitkin ne tulivat."""
    r, lista = np.random.default_rng(siemen), []
    for q in to.p:
        a, x, y = q["A"][0] if "A" in q else q["a"], q["x"], q["y"]
        for k in range(1, 26):
            a2 = a + .5 * math.sin(k * .16 + x)
            x, y = x - .30 * math.sin(a2), y + .30 * math.cos(a2)
            s = .13 if k % 2 else -.13
            px, py = x + s * math.cos(a2) + r.normal(0, .03), y + s * math.sin(a2) + r.normal(0, .03)
            lista.append((px, py, float(to.maa(px, py)) - to.maa.uppo, .10, .075, a2))
    o.hanki.jalki(lista)
    o.hanki.lisaa(sorkat(to))


def sorkat(to):
    """Porojen sorkat painajina: neljä jalkaa jokaisesta porosta, luettuna samasta asennosta, joka piirretään."""
    v = to.V[0]
    ala = v[:, 2] < .10
    ryh = [np.flatnonzero(ala & (np.sign(v[:, 0]) == a) & ((v[:, 1] > v[ala, 1].mean()) == b)) for a in (-1, 1) for b in (False, True)]
    ryh = [r for r in ryh if len(r)]

    def fn(i):
        out = []
        hk = to.o.hanki
        for q in to.p:
            x, y = q["X"][min(i, len(q["X"]) - 1)]
            if not (hk.x0 - 1 < x < hk.X[-1, 0] + 1 and hk.y0 - 1 < y < hk.Y[0, -1] + 1):
                continue
            w = to.asento(q, i)
            for r in (q["malli"].m.sorkka if "malli" in q else ryh):
                c = w[r]
                m = c.mean(0)
                if c[:, 2].min() < float(to.maa(m[0], m[1])) - .01:                              # pinta juuri tämän sorkan kohdalla
                    out.append((m[0], m[1], c[:, 2].min(), .085, .070, q["A"][min(i, len(q["A"]) - 1)]))
        return out

    def alue():
        """Porojen kulkema alue hangen tihentämistä varten."""
        P = np.concatenate([np.asarray(q["X"], float)[::3, :2] for q in to.p] or [np.zeros((0, 2))])
        return np.concatenate([P + [a, b] for a in (-.5, 0, .5) for b in (-.5, 0, .5)])
    fn.alue = alue
    return fn


def kahlaa(o, h, maa, askeleet, suunta, paikka, syv=.25, liike="104_02", askelia=4, pituus=.80, kumara=.22, tyo=1.35, siemen=3, nosto=None):
    """Raskas kävely hangessa. Kanta osuu pohjaan annetuilla hetkillä, jalka nostetaan reiästä pinnan yli, hartiat ja lantio heiluvat työn mukana."""
    nosto_ = nosto                                                                        # None = hangen syvyydestä; pihan matalassa lumessa vain muutama sentti
    b = [q for q in askeleet if o.t0 - 6 < q < o.t1 + 6]
    e = M.Kavely(h.luut, liike, b, o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), kumara=kumara, siemen=siemen, askelia=askelia, pituus=pituus)
    TU.maahan(e, maa, vara=syv)
    n, R = e.n, M.Ry(np.array(suunta))
    ete, sivu = R @ np.array([0, 0, 1.0]), R @ np.array([1.0, 0, 0])
    P = e.P()
    # heiluriaika kummallekin jalalle: nilkka liikkuu
    nosto = {}
    for q in "LR":
        v = np.linalg.norm(np.gradient(M.gauss(P[f"foot.{q}"][:, [0, 2]], 1.5), axis=0), axis=1) * N.FPS
        il = v > .30 * max(v.max(), .4)
        u, i = np.zeros(n), 0
        while i < n:
            if il[i]:
                j = i
                while j < n and il[j]:
                    j += 1
                m = j - i
                alku, loppu = (0.0 if i > 0 else .35), (1.0 if j < n else .7)
                u[i:j] = np.sin(np.pi * np.linspace(alku, loppu, m)) ** .75
                i = j
            else:
                i += 1
        nosto[q] = M.gauss(u, 1.6)
    # keho tekee työtä: paino siirtyy tukijalalle, hartiat kiertyvät ja vartalo nousee jalan mukana
    puoli = M.gauss(nosto["L"] - nosto["R"], 3)
    e.L += sivu[None] * (-.045 * tyo * puoli)[:, None]
    e.L[:, 1] += .035 * tyo * M.gauss(np.maximum(nosto["L"], nosto["R"]), 4) - .02
    yla = {"spine04": .3, "spine03": .5, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .7, "neck02": .5, "neck03": .4, "head": .3}
    e.kaanna(yla, M.kierto_akselista(np.tile(ete, (n, 1)), .085 * tyo * puoli))
    e.kaanna(yla, M.kierto_akselista(np.tile([0, 1.0, 0], (n, 1)), -.10 * tyo * puoli))
    e.kaanna(yla, M.kierto_akselista(np.tile(sivu, (n, 1)), .07 * tyo * M.gauss(np.maximum(nosto["L"], nosto["R"]), 3)))
    for q in "LR":
        koh = P[f"foot.{q}"] + np.array([0, 1.0, 0]) * ((.70 * syv + .05 if nosto_ is None else nosto_) * nosto[q])[:, None] + ete[None] * ((.19 if nosto_ is None else .05) * nosto[q])[:, None]      # jalka nousee kuopasta polvi edellä, ei kantapää takana
        e._kaksi(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", [f"upperleg01.{q}", f"upperleg02.{q}"], [f"lowerleg01.{q}", f"lowerleg02.{q}"], [], koh, np.ones(n), np.tile(ete, (n, 1)))
        f = np.einsum("nij,j->ni", e.G[f"foot.{q}"], (lambda x: x / np.linalg.norm(x))(h.luut[f"toe2-1.{q}"]["paa"] - h.luut[f"foot.{q}"]["paa"]))
        tav = np.tile(ete * .94 - np.array([0, .34, 0]), (n, 1))                             # ilmassa jalkaterä lähes vaakaan: pohja ei näy taakse
        ku = np.arccos(np.clip((f * tav).sum(1), -1, 1)) * .75 * nosto[q]
        e.kaanna({f"foot.{q}": 1.0}, M.kierto_akselista(np.cross(f, tav), ku))
    # kädet tasapainona: vähän irti kyljistä. Uudessa ryhdissä käsivarret ovat jo kylkien vieressä (keho.KYLKI), joten lisää tarvitaan vain, kun jalka nousee
    vanha = 1.0 if M.K.ilman_nollakohtaa.pois else 0.0
    for q, sg in (("L", 1), ("R", -1)):
        e.kaanna({f"upperarm01.{q}": 1, f"upperarm02.{q}": 1, f"lowerarm01.{q}": .6, f"lowerarm02.{q}": .6, f"wrist.{q}": .5}, M.kierto_akselista(np.tile(ete, (n, 1)), sg * (.035 * vanha + (.030 + .025 * vanha) * M.gauss(nosto["R" if q == "L" else "L"], 3)) * tyo))
    e.kadet_irti()                                                                        # polvi nousee hangesta käden korkeudelle: käsi väistää
    e.nosto, e.syv = nosto, syv
    # aiemmat askeleet: jälki tulee kuvaan jostakin
    as_ = np.linalg.norm(e.L[-1, [0, 2]] - e.L[0, [0, 2]]) / max(1, sum(o.t0 <= q <= o.t1 for q in b))
    e.askel = float(np.clip(as_, .25, 1.4))
    return e


def polku_takana(e, suunta, syv=.25, n=16, leveys=.075, maa=None):
    """Jäljet, jotka hän on jo tehnyt ennen otosta. Lasketaan siitä, mihin jalka astuu ensimmäisen kerran: alussa toinen jalka on kesken askelen ilmassa, ja siitä mitattu jälki jäi hangen yläpuolelle (puolet jäljistä puuttui)."""
    P = e.P()
    ete = M.Ry(np.array(suunta)) @ np.array([0, 0, 1.0])
    out = []
    for q in "LR":
        u = np.asarray(getattr(e, "nosto", {}).get(q, np.zeros(1)), float)
        a = P[f"foot.{q}"][int(np.argmax(u < .02)) if (u < .02).any() else int(u.argmin())]
        for k in range(1, n):
            p = a - ete * 2 * e.askel * k
            x, y = p[0] + .03 * math.sin(k * 5.1), -p[2] + .04 * math.cos(k * 3.7)
            out.append((x, y, p[1] - .085 if maa is None else float(maa(x, y)) - syv * (1 - .12 * abs(math.sin(k * 1.7))), .155, leveys, suunta + .1 * math.sin(k * 2.3)))
    return out


def jono(rata, maa, syv, a=.10, b=.075, vali=.42, sivu=.13, siemen=3):
    """Valmis jälkijono rataa pitkin: [(x, y, z, a, b, suunta)]."""
    ra, r = np.asarray(rata, float), np.random.default_rng(siemen + int(abs(rata[0][0]) * 100) % 97)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ra, axis=0).T))])
    out = []
    for k, l in enumerate(np.arange(r.uniform(0, vali), L[-1], vali)):
        f = lambda q: np.array([np.interp(q, L, ra[:, 0]), np.interp(q, L, ra[:, 1])])
        d = f(l + .1) - f(l - .1)
        d /= np.linalg.norm(d) + 1e-9
        p = f(l) + np.array([-d[1], d[0]]) * ((sivu if k % 2 else -sivu) + r.normal(0, .02))
        out.append((p[0], p[1], float(maa(p[0], p[1])) - syv * r.uniform(.8, 1.1), a, b, math.atan2(d[0], -d[1])))
    return out


def laukkajono(rata, maa, syv=.15, siemen=0, askel=2.6):
    """Laukkaavan poron jäljet: neljä sorkkaa ryppäänä ja sitten pitkä väli, jokainen askel vähän erilainen. Tasavälinen jono näyttää pisteviivalta."""
    ra, r = np.asarray(rata, float), np.random.default_rng(siemen)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ra, axis=0).T))])
    f = lambda q: np.array([np.interp(q, L, ra[:, 0]), np.interp(q, L, ra[:, 1])])
    out, l, k = [], r.uniform(0, askel), r.uniform(.88, 1.10)
    while l < L[-1] - 1.6:
        for e, s in ((0, -.13), (.34, .10), (.98, -.08), (1.42, .12)):
            q = l + (e + r.normal(0, .07)) * k
            d = f(q + .1) - f(q - .1)
            d /= np.linalg.norm(d) + 1e-9
            p = f(q) + np.array([-d[1], d[0]]) * (s + r.normal(0, .045))
            out.append((p[0], p[1], float(maa(p[0], p[1])) - syv * r.uniform(.55, 1.15), .105 * r.uniform(.85, 1.25), .065 * r.uniform(.85, 1.15), math.atan2(d[0], -d[1]) + r.normal(0, .16)))
        l += askel * k * r.uniform(.88, 1.12)
    return out


def poyhy(o, e, hetket, maa, voima=1.0, siemen=5):
    """Pieni lumi, joka lentää jalan osuessa hankeen, ja paakut, jotka vyöryvät reiän reunalta."""
    import metsa as ME
    r, P, H_ = np.random.default_rng(siemen), e.P(), []
    lo = Q.Lohkareet("askellumi", TU.lumipala(), siemen, lumi=True)
    for t in hetket:
        if not o.t0 - .02 <= t < o.t1:
            continue
        i = int(np.clip(round((t - o.t0) * N.FPS), 0, e.n - 1))
        q = min("LR", key=lambda q: P[f"foot.{q}"][i][1] + e.nosto[q][min(i, e.n - 1)])
        p = P[f"foot.{q}"][i]
        z = float(maa(p[0], -p[2]))
        for _ in range(int(16 * voima)):
            a = r.uniform(0, 6.28)
            H_.append((t + r.uniform(-.02, .05), p[0] + .12 * math.cos(a), -p[2] + .12 * math.sin(a), z + .02, .8 * math.cos(a) * voima, .8 * math.sin(a) * voima, r.uniform(.1, .7) * voima, r.uniform(.05, .12) * voima, r.uniform(.4, 1.0)))
        lo.isku(t, (p[0], -p[2], z + .02), (0, 0, 1), int(20 * voima), 1.1 * voima, .0055, .9, lattia=z - .02, ala=.16)
    lo.valmis()
    o.joka(lambda t, i: lo.paivita(t))
    if H_:
        ME.Pilvet(o, H_, tiheys=1.3, vokseli=.05, pyorre=.06, vajoaa=.35)
