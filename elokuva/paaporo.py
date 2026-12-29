"""Pääporo: se yksi, jonka Kullervo kohtaa. Niko 29.12.2026: "otetaan tuo pääporo tuollaiseksi, millä on isot sarvet"; 30.12.: "Se piti olla vaan se ensimmäinen poro (...) muut porot piti olla niitä vanhoja poroja". TU.Tokka(..., paa=0): poro numero 0 on pääporo, muut entisiä.
Valmis malli luineen ja liikkeineen: Mint, "Caribou" (mint.gg, CC0), purettu tiedostolla paaporo_malli.py. Sellaisinaan: muoto, väri, luut ja liikkeet (Idle, Call, Walk). Säikähdys ja juoksu tulevat oikean eläimen liiketallenteesta (juoksu.py).
Itse lasketaan vain turkki mallin omista väreistä, silmä oikeiden valokuvien mukaan (mallissa on silmän paikalla pelkkä harmaa ryppy) ja se, että sorkat pysyvät maassa."""
import math

import bpy
import numpy as np

import jarvi as J
import paikat as Q
import poro_liike as PL
import tunturi as TU
from solmut import uusi

S_ = TU.S_
KAVELY = 1.075                                                            # m, jonka mallin oma kävely (Walk) kulkee yhdellä askelparilla
PAA_YLOS = .55                                                            # kuinka paljon Call-liikkeen pään nostosta: turpa hänen ojennetun kätensä korkeudella
_s, _kello = PL._s, PL._kello


class Malli(PL.Malli):
    """Valmis malli väreineen: mitkä kärjet ovat sarvea ja turkin väri."""
    def __init__(self):
        super().__init__()
        (x, y, zz), E = self.V0.T, self.E
        # sarvet: ruskea väri pään päällä, kasvatettuna kärjistä tyveen
        self.kuva = self._lue_kuva()
        c = np.zeros((len(self.V0), 3))
        for j in range(3):
            c += np.stack([np.bincount(self.F[:, j], q, len(self.V0)) for q in self.nayte(self.UV[:, j]).T], 1)
        c = c / np.bincount(self.F.ravel(), minlength=len(self.V0))[:, None]
        self.vari = self._silita(c, 3)
        c = c ** (1 / 2.2)
        kyl = (c[:, 0] - c[:, 2]) / c.max(1).clip(.02)
        self.sarvi = zz > 1.30
        A = np.concatenate([E, E[:, ::-1]])
        for _ in range(80):
            m = self.sarvi[A[:, 0]] & ~self.sarvi[A[:, 1]] & (kyl[A[:, 1]] > .17) & (zz[A[:, 1]] > 1.12) & ~((np.abs(x[A[:, 1]]) > .115) & (zz[A[:, 1]] < 1.225) & (y[A[:, 1]] > -.56))
            if not m.any():
                break
            self.sarvi[A[m, 1]] = True
        self.sarvi = (self.sarvi | (zz > 1.198) & (np.abs(x) > .062) & (y < -.44)) & ((zz > 1.178) | (y < -.64))      # tyvi: korvan yllä kaikki on sarvea, otsan pinta ei
        self.kalju = self.sarvi | (zz < .055)                                                     # sarvissa ja sorkissa ei ole karvaa

    def _lue_kuva(self):
        im = bpy.data.images.load(str(J.D / "porot" / "caribou_color.png"), check_existing=True)
        q = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(q)
        q = q.reshape(im.size[1], im.size[0], 4)[..., :3]
        return np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)                         # lineaariseksi, ensimmäinen rivi alareunassa niin kuin UV:ssä

    def nayte(self, uv):
        h, w = self.kuva.shape[:2]
        return self.kuva[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]

    def seisoo(self, t, u=None):
        """Seisoo rauhassa: jalat ja hengitys liikkeestä Idle, pää ylhäällä ja turpa ojossa liikkeestä Call. u = sekunteja siitä, kun se alkoi nostaa päätään; None = pää on jo ylhäällä."""
        a = self.asento("Idle", t % 3.19)
        if u is not None and u <= 0:
            return a
        c = .15 + (9.0 if u is None else u)
        pid = .90 + .33 * (1 - math.cos(2 * math.pi * t / 5.3))                                      # pitkä kohta, jossa pää on ylhäällä, hitaasti edestakaisin
        c = c if c < .75 else .75 + (pid - .75) * float(_s(c, .75, 1.6))
        return self.valissa(a, self.asento("Call", c), self.ylavartalo * PAA_YLOS * (1.0 if u is None else float(_s(u, 0, .15))))


class Paaporo(TU.Tokka):
    """Lauman yksi poro tällä mallilla. Turkki, silmät ja valo samoilla funktioilla kuin muilla."""
    MUNA = .70                                                                              # vain aukon kokoinen: laajempi kupu tuli silmän edessä ihon läpi
    LUOMI, LUOMEN_VARI = ((.032, .029), (-.0010, .0014, .0024, .0026, .0022, .0012, -.0016)), ((.20, .55), (.105, .086, .073))      # luomi on kapea, ja karva alkaa heti sen reunasta
    def __init__(self, to, q, nosto=None):
        self.to, self.o, self.maa, self.p, self.q, self.i, self.mk, self.nosto = to, to.o, to.maa, to.p, q, 0, to.mk, nosto
        m = self.m = Malli()
        q["savy"] = 1.0
        self.F, self.lp, self.n0, self.kalju = m.F, m.V0, len(m.V0), m.kalju
        self.paa = m.W[:, m.luut.index("Head")]
        self.pv = np.flatnonzero((self.paa > .95) & ~m.sarvi)
        self.sk = np.array([[.1005, -.603, 1.095], [-.1005, -.603, 1.095]])                        # mallin silmän paikka
        self.iho = []
        for k in (0, 1):
            w, e, y = self._silman_akselit(k)
            d = m.V0 - self.sk[k]
            i = np.flatnonzero((np.hypot(d @ e, d @ y) < .075) & (np.abs(d @ w) < .05) & ~m.sarvi)
            K = lambda a, b: np.stack([1 + 0 * a, a, b, a * a, a * b, b * b], -1)
            g = np.exp(-(np.hypot(d[i] @ e, d[i] @ y) / .05) ** 2)[:, None]
            self.iho.append((K, np.linalg.lstsq(np.concatenate([K(d[i] @ e, d[i] @ y) * g, .15 * np.diag([0, 0, 0, .02, .02, .02])]), np.r_[(d[i] @ w) * g[:, 0], np.zeros(6)], rcond=None)[0]))
            fi = np.linspace(0, 2 * math.pi, 24, endpoint=False)
            self.iho[k][1][0] = float(np.mean(self._ihon_korkeus(k, .0215 * np.cos(fi), .0172 * np.sin(fi))))      # muna luomiaukon reunan korkeudelle

    def _silman_suunta(self, k):
        d = np.array([.94 * (1 - 2 * k), -.32, -.06])
        return d / np.linalg.norm(d)

    def _ihon_korkeus(self, k, a, b):
        """Luomi istuu mallin omaan pintaan: säde silmän suunnasta joka kohtaan (toisen asteen pinta ei riitä, koska sarven tyvi alkaa heti silmän takaa)."""
        w, e, y = self._silman_akselit(k)
        T = self.m.V0[self.m.F[self._silman_seutu(k)]]
        E1, E2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        h = np.cross(-w, E2)
        de = (E1 * h).sum(1)
        de = np.where(np.abs(de) < 1e-12, 1e-12, de)
        z = np.empty(a.size)
        for i, (p, q) in enumerate(zip(a.ravel(), b.ravel())):
            s = self.sk[k] + p * e + q * y + .08 * w - T[:, 0]
            g = np.cross(s, E1)
            u, v, t = (s * h).sum(1) / de, (g @ -w) / de, (E2 * g).sum(1) / de
            ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
            z[i] = .08 - t[ok].min() if ok.any() else np.nan
        z = z.reshape(a.shape)
        kovera = self.iho[k][0](a, b) @ self.iho[k][1]
        z = np.where(np.isnan(z), kovera, z)
        return np.clip(z, kovera - .03, kovera + .012)

    def _silman_seutu(self, k):
        c = self.m.V0[self.m.F].mean(1) - self.sk[k]
        return np.flatnonzero((np.linalg.norm(c, axis=1) < .12) & (np.cross(self.m.V0[self.m.F[:, 1]] - self.m.V0[self.m.F[:, 0]], self.m.V0[self.m.F[:, 2]] - self.m.V0[self.m.F[:, 0]]) @ self._silman_suunta(k) > 0))

    # ---------- liike ----------

    def _seisoo(self, t):
        return self.m.seisoo(t, None if self.nosto is None else t - self.nosto)

    def asento(self, q, i):
        i, m = min(i, len(q["A"]) - 1), self.m
        t, w = self.o.t[min(i, len(self.o.t) - 1)], q["w"][i]
        if "liike" in q:                                                                      # juoksu ja säikähdys tallenteesta (juoksu.py)
            v = m.verkko(self._seisoo(t))
            v = self._juoksee(q, i, v) if q["u"][i] >= 0 else v
        elif w > 0:                                                                           # kävely: askel tulee matkasta
            v = m.verkko(m.valissa(self._seisoo(t), m.asento("Walk", (q["ph"][i] % 1) * (len(m.kl["Walk"][0]) - 1) / 48), w))
        else:
            v = m.verkko(self._seisoo(t))
        c, s, (x, y) = math.cos(q["A"][i]), math.sin(q["A"][i]), q["X"][i]
        return self._maassa(v * q["s"] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + np.array([x, y, 0]), x, y, q["A"][i], q["s"], q["v"][i])

    def turpa(self, i=0):
        return self.asento(self.q, i)[self.m.turpa]

    # ---------- pinta ----------

    def _pinta(self):
        """Iho turkin alla, jossa on aukot silmille, ja sarvet."""
        m, s, ul = uusi("Pääporo")
        uv = s.n("ShaderNodeUVMap", ulos="UV")
        t = s.n("ShaderNodeTexImage", {"Vector": uv}, None, interpolation="Cubic")
        t.image = bpy.data.images.load(str(J.D / "porot" / "caribou_color.png"), check_existing=True)
        sarvi, P = s.attr("sarvi", "Fac"), s.attr("lepo")
        k = s.kohina(P, 34, 5, .6)                                                             # sarvien väri mallista ilman tekstuurin kudottua kuviota; tilalle luun himmeä vaihtelu ja matalat uurteet
        sv = s.v("SCALE", s.attr("vari", "Color"), sk=s.ala(k, .3, .7, .62, .98))
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(sarvi, t.outputs[0], sv), "Roughness": s.ala(sarvi, 0, 1, .92, .60), "Specular IOR Level": s.ala(sarvi, 0, 1, .06, .28),
                                            "Normal": s.kuoppa(s.m("MULTIPLY", sarvi, s.kohina(P, 120, 4, .6)), .25, .004)})
        auki = None                                                                            # mallissa ei ole silmäaukkoa: iho pois luomien välistä
        for k in (0, 1):
            w, e, y = self._silman_akselit(k)
            q = s.v("SUBTRACT", P, tuple(self._silman_pinta(k)))
            r = s.m("ADD", s.m("POWER", s.m("DIVIDE", s.v("DOT_PRODUCT", q, tuple(e)), .0215 * 1.10), 2), s.m("POWER", s.m("DIVIDE", s.v("DOT_PRODUCT", q, tuple(y)), .0172 * 1.10), 2))
            r = s.m("MULTIPLY", s.m("LESS_THAN", r, 1.0), s.m("LESS_THAN", s.v("LENGTH", q), .05))
            auki = r if auki is None else s.m("MAXIMUM", auki, r)
        s.t.links.new(s.n("ShaderNodeMixShader", {0: auki, 1: b, 2: s.n("ShaderNodeBsdfTransparent")}).outputs[0], ul.inputs[0])
        return m

    def _parta(self, P):
        """Mallin oma parta (kiila kaulan alla): siihen pitkä riippuva karva."""
        x, y, z = np.abs(P[:, 0]), -P[:, 1], P[:, 2]
        return S_(y, .08, .24) * (1 - S_(y, .44, .56)) * S_(z, .50, .62) * (1 - S_(z, .84, 1.04)) * (1 - S_(x, .05, .17))

    def _paan_vari(self, P, c):
        """Silmän ympärys valokuvien mukaan: vaalea karvakehä, tumma juova etunurkasta ja luomen musta reuna. Muu väri on mallin."""
        c, d = np.array(c, float), self._silman_kehalla(P)
        def sek(w, v):
            c[:] = c * (1 - w[:, None]) + np.array(v) * w[:, None]
        sek(1 - S_(d, 2.6, 4.2), (.088, .072, .061))                                             # mallin ryppy piiloon ympäröivän karvan väriin
        sek(.35 * S_(d, 1.2, 1.5) * (1 - S_(d, 1.9, 2.9)), (.24, .205, .178))
        for k in (0, 1):
            _, e, y = self._silman_akselit(k)
            a, t = self._silman_pinta(k) + e * .024 - y * .002, (e * .72 - y * .69) / np.hypot(.72, .69)
            m = np.clip((P - a) @ t, 0, .034)
            sek(.88 * np.exp(-(np.linalg.norm(P - a - m[:, None] * t, axis=1) / (.0062 - .06 * m)) ** 2), (.026, .020, .017))
        sek(.97 * (1 - S_(d, 1.18, 1.38)), (.020, .015, .013))
        return c

    @staticmethod
    def _turkin_vari(c):
        """Mallin väristä turkin väri: karvat varjostavat toisiaan, joten tumma karva kirkkaammaksi; kaulan valkoinen talvikarvan sävyyn, lunta tummempi ja lämpimämpi."""
        vaalea = S_(c.mean(1), .14, .55)[:, None]
        return c * (np.array([1.62, 1.50, 1.36]) * (1 - vaalea) + np.array([.84, .80, .74]) * vaalea)

    def _luo(self, q, n, karvaa, r):
        m, v = self.m, self.asento(q, 0)
        ob = q["ob"] = Q.verkko("paaporo", v, m.F, self._pinta(), dict(sarvi=m.sarvi.astype(float), lepo=m.V0), silea=True)
        ob.data.color_attributes.new("vari", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([m.vari, np.ones(len(m.vari))]).astype(np.float32).ravel())
        ob.data.uv_layers.new(name="UVMap").data.foreach_set("uv", m.UV.astype(np.float32).ravel())
        md = ob.modifiers.new("Sileä", "SUBSURF")
        md.levels = md.render_levels = 1
        r, ohut = np.random.default_rng(4100), 1.0
        if TU.TARKKA:                                                                          # 4K: kahdeksankertainen määrä kolmasosan paksuisia karvoja, niin kuin muilla
            karvaa, ohut = 8 * karvaa, .34
        fi = np.flatnonzero(~m.kalju[m.F].any(1))
        T = m.V0[m.F[fi]]
        A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) * (1 + 1.2 * self._parta(T.mean(1)) + .8 * self.paa[m.F[fi]].mean(1))
        fi = fi[r.choice(len(fi), karvaa, p=A / A.sum())]
        u = r.random((karvaa, 2))
        u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
        b = np.column_stack([1 - u.sum(1), u])
        q["kar"] = (m.F[fi], b, r.normal(0, .25, (karvaa, 3)), r.uniform(.6, 1.15, karvaa))
        L0, paa = (m.V0[m.F[fi]] * b[..., None]).sum(1), (self.paa[m.F[fi]] * b).sum(1)
        c = self._turkin_vari(m.nayte((m.UV[fi] * b[..., None]).sum(1)))
        c, pa_, ds = self._paan_vari(L0, c), self._parta(L0), self._silman_kehalla(L0)
        pit = (.24 + .76 * S_(L0[:, 2], .30, .62)) * (1 - .80 * S_(paa, .25, .85)) * (1 - .45 * S_(-L0[:, 1], .70, .78)) * (.55 + .45 * S_(ds, 1.4, 3.6)) * (ds > 1.20)
        q["pit"], q["parta"] = pit + 1.5 * pa_, pa_
        q["turkki"] = self._karvaverkko(n, karvaa, c * r.uniform(.75, 1.2, (karvaa, 1)), ohut)
        self._karvat(q, v)
        for k in ("mm", "silmavalo"):                                                          # yksi silmävalo koko laumalle: se seuraa lähintä
            if hasattr(self.to, k):
                setattr(self, k, getattr(self.to, k))
        self._silmat(q, n)
        self.to.mm, self.to.silmavalo = self.mm, self.silmavalo
