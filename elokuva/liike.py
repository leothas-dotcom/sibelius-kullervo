"""Liike musiikkiin: oikea tallennettu liike suoristetaan, venytetään musiikin iskuille, jalat lukitaan maahan ja käsi ohjataan kohteeseen.

Esitys = yhden otoksen liike keholle: G {luu: kierrot (n, 3, 3)}, L lantion paikka (n, 3), kehon akseleissa (y ylös, z eteen, metrejä).
"""
import numpy as np

import keho as K


VIESTIT = []                                                                          # rigin huomautukset otoksen rakentamisesta: kuvaa.py kirjoittaa ne lokiin


def sormien_porras(e, s):
    """Kuinka paljon sormi s (2 etusormi - 5 pikkusormi) taipuu muihin verrattuna: rennossa kädessä pikkusormi on selvästi koukummassa, nyrkissä erot katoavat."""
    return 1 + (.10 + .28 * (1 - np.clip(np.asarray(e) / .6, 0, 1))) * (s - 3)


def pchip(x, y, xq):
    """Monotoninen sileä käyrä pisteiden läpi (Fritsch–Carlson); jatkuu suoraan päiden yli."""
    x, y, xq = np.asarray(x, float), np.asarray(y, float), np.asarray(xq, float)
    if len(x) == 1:
        return y[0] + (xq - x[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.empty(len(x))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0
        else:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, xq) - 1, 0, len(h) - 1)
    t = (xq - x[i]) / h[i]
    r = (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    r = np.where(xq < x[0], y[0] + (xq - x[0]) * m[0], r)
    return np.where(xq > x[-1], y[-1] + (xq - x[-1]) * m[-1], r)


def gauss(x, s):
    if s <= 0:
        return x
    n = int(3 * s) + 1
    k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    y = np.concatenate([np.repeat(x[:1], n, 0), x, np.repeat(x[-1:], n, 0)])
    return np.apply_along_axis(lambda q: np.convolve(q, k, "valid"), 0, y) if x.ndim > 1 else np.convolve(y, k, "valid")


def Ry(a):
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(c), np.zeros_like(c)
    return np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)


def kierto_akselista(ax, a):
    ax = ax / (np.linalg.norm(ax, axis=-1, keepdims=True) + 1e-12)
    x, y, z = ax[..., 0], ax[..., 1], ax[..., 2]
    o = np.zeros_like(x)
    Kx = np.stack([np.stack([o, -z, y], -1), np.stack([z, o, -x], -1), np.stack([-y, x, o], -1)], -2)
    s, c = np.sin(a)[..., None, None], np.cos(a)[..., None, None]
    return np.eye(3) + s * Kx + (1 - c) * (Kx @ Kx)


def suunta_kierto(a, b):
    """Pienin kierto a -> b, vektoroituna (n, 3)."""
    a = a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
    b = b / (np.linalg.norm(b, axis=-1, keepdims=True) + 1e-12)
    v = np.cross(a, b)
    s = np.linalg.norm(v, axis=-1)
    return kierto_akselista(np.where(s[..., None] > 1e-9, v, np.array([1.0, 0, 0])), np.arctan2(s, (a * b).sum(-1)))


SUORA = .9982                                                                          # seisovan ihmisen polvi: jalan pituus lonkasta nilkkaan suoraksi venytetystä, noin 7 astetta taivetta


class Esitys:
    def __init__(self, luut, liike, kartta, t, suorista=0.0, suunta=0.0, paikka=(0, 0), nopeus=1.0, lattialle=True, lukitse=True, kierto_alku=None, rauha=0.0):
        """liike: BVH:n nimi. kartta: [(musiikin s, liikkeen s), ...]. t: ruutujen musiikkiajat.
        suorista > 0: kulkusuunnan hidas kääntyily poistetaan (tasoitus sekunteina), hän kulkee suoraan. suunta: kulkusuunta (0 = +z)."""
        self.luut, self.t = luut, np.asarray(t, float)
        tb = pchip([a for a, _ in kartta], [b for _, b in kartta], self.t)
        self.tb = tb
        r = tb * 120.0 + 1
        G, L, _ = K.siirra(liike, luut, r, lattialle)
        n = len(r)
        b = K.lue_bvh(liike)
        N = len(b["R"])
        if suorista > 0 or kierto_alku is not None or True:
            # suunta koko liikkeestä 30 kertaa sekunnissa
            rr = np.arange(1, N - 1, 4.0)
            Gk, Lk, _ = K.siirra(liike, luut, rr, lattialle)
            e = Gk["spine05"] @ np.array([0, 0, 1.0])
            v = np.gradient(gauss(Lk, 12), axis=0)
            psi_e = np.unwrap(np.arctan2(e[:, 0], e[:, 2]))
            if suorista > 0:
                psi = gauss(psi_e, suorista * 30)
                vl = np.stack([np.cos(psi) * v[:, 0] - np.sin(psi) * v[:, 2], np.sin(psi) * v[:, 0] + np.cos(psi) * v[:, 2]], 1)     # sivu, eteen
                hieno = Lk - gauss(Lk, 12)
                hl = np.stack([np.cos(psi) * hieno[:, 0] - np.sin(psi) * hieno[:, 2], np.sin(psi) * hieno[:, 0] + np.cos(psi) * hieno[:, 2]], 1)
                rata = np.cumsum(vl, 0)
                rata[:, 0] -= gauss(rata[:, 0], suorista * 30)
                rata = rata + hl
                kul = np.interp(r, rr, psi)
                for l in G:
                    G[l] = Ry(-kul) @ G[l]
                L = np.stack([np.interp(r, rr, rata[:, 0]), L[:, 1], np.interp(r, rr, rata[:, 1])], 1)
            else:
                a0 = np.interp(r[0], rr, gauss(psi_e, 8)) if kierto_alku is None else kierto_alku
                R0 = Ry(np.array(-a0))
                for l in G:
                    G[l] = R0 @ G[l]
                L = L @ R0.T
        if rauha:                                                   # lähikuva suurentaa painonsiirrot tärinäksi: liike tasoitetaan (rauha sekunteina)
            fps = 1 / np.median(np.diff(self.t))
            for l in G:
                U, _, Vt = np.linalg.svd(gauss(G[l].reshape(n, 9), rauha * fps).reshape(n, 3, 3))
                G[l] = U @ Vt
            L = gauss(L, rauha * fps)
        L[:, 0] -= L[0, 0]
        L[:, 2] -= L[0, 2]
        S = Ry(np.array(suunta))
        for l in G:
            G[l] = S @ G[l]
        self.L = L @ S.T + np.array([paikka[0], 0, paikka[1]])
        self.G = G
        self.n = n
        if lukitse:
            self.lukitse_jalat(liike)

        if rauha and lukitse and liike in SEISOVAT:
            self._jalat_maahan()
            self._elava()

    def _jalat_maahan(self, ulos=.6):
        """Seisoo haarallaan ja vähän etukenossa niin kuin tallenteessa 77_02: se asento on hahmon olemus eikä sitä muuteta (Niko 27.12.2026: "sehän oli se koko olemus"). Vain jalkaterät: pohjat tasan maahan, varpaat vain vähän ulospäin (ulos = osuus tallenteen kulmasta)."""
        n, P = self.n, self.P()
        f = self.G["spine05"] @ np.array([0, 0, 1.0])
        su = float(np.arctan2(f[:, 0].mean(), f[:, 2].mean()))
        nil = {p: P[f"foot.{p}"] * [1, 0, 1] + [0, self.luut[f"foot.{p}"]["paa"][1], 0] for p in "LR"}
        # hän seisoo suorassa: lantio nousee niin korkealle, että suoremman jalan polvi taipuu vain muutaman asteen (ennen polvet jäivät 15-28 asteen koukkuun: "ankka", Niko 29.12.2026)
        oik = np.linalg.norm(P["lowerleg01.L"][0] - P["upperleg01.L"][0]) + np.linalg.norm(P["foot.L"][0] - P["lowerleg01.L"][0])
        vali = np.median(nil["L"] - nil["R"], 0) * [1, 0, 1]                                    # paino melkein tasan molemmilla jaloilla: tallenteessa toinen polvi jäi 25 asteen koukkuun, koska lantio oli toisen jalan päällä
        lon = np.median((P["upperleg01.L"] + P["upperleg01.R"]) / 2 - nil["R"], 0)
        siirto = vali * (.5 - float(lon @ vali) / float(vali @ vali)) * .75
        self.L = self.L + siirto
        P = self.P()
        k = np.min([np.sqrt(np.clip((SUORA * oik) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, .01, None)) - d[:, 1] for d in (P[f"upperleg01.{p}"] - nil[p] for p in "LR")], 0)
        self.L[:, 1] += gauss(k, 6.0) if n > 12 else k
        for p in "LR":
            z = self.G[f"foot.{p}"] @ np.array([0, 0, 1.0])
            k = np.arctan2(z[:, 0], z[:, 2]) - su
            k = float(np.median((k + np.pi) % (2 * np.pi) - np.pi)) * ulos
            J = np.tile(Ry(np.array(su + k)), (n, 1, 1))
            for l in self.G:
                if l == f"foot.{p}" or (l.startswith("toe") and l.endswith(f".{p}")):
                    self.G[l] = J.copy()
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil[p], np.ones(n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))

    def nollaa(self):
        """Seisovan tallenteen nollaus suoraan seisontaan. CMU:n tallenteissa polvet ovat 14-28 astetta koukussa kaikilla kuudella mitatulla ihmisellä, vaikka he vain seisovat, ja lantio on 10 cm nilkkojen edessä: mittalaitteen nollakohta on väärä, ja Kullervo näytti apinalta (Niko 27.12.2026).
        Liiketutkimuksessa sama korjataan mittaamalla ensin suora seisonta. Vain jalat ja lantion paikka muuttuvat; vartalo, pää, kädet ja liike ovat tallenteesta. Käytetään otoksissa, joissa hän seisoo rauhassa, ei haara-asentoon."""
        n, P = self.n, self.P()
        f = self.G["spine05"] @ np.array([0, 0, 1.0])
        su = float(np.arctan2(f[:, 0].mean(), f[:, 2].mean()))
        ete = np.array([np.sin(su), 0, np.cos(su)])
        nil = {p: P[f"foot.{p}"].copy() for p in "LR"}
        lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
        self.L = self.L - ete * (float(((lon - (nil["L"] + nil["R"]) / 2) @ ete).mean()) - .025)
        P = self.P()
        oik = np.linalg.norm(P["lowerleg01.L"][0] - P["upperleg01.L"][0]) + np.linalg.norm(P["foot.L"][0] - P["lowerleg01.L"][0])
        kork = []
        for p in "LR":
            d = P[f"upperleg01.{p}"] - nil[p]
            kork.append(np.sqrt(np.clip((.9955 * oik) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, .01, None)) - d[:, 1])
        k = np.minimum(*kork)
        self.L[:, 1] += gauss(k, 6.0) if n > 12 else k
        for p in "LR":
            z = self.G[f"foot.{p}"] @ np.array([0, 0, 1.0])
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil[p], np.ones(n), z * [1, 0, 1] + ete * .5, tasan=True)
        return self

    def _elava(self, maara=1.0):
        """Seisova ihminen ei ole patsas: paino vaihtuu hitaasti jalalta toiselle (3-6 s), lonkka laskee vapaan jalan puolelta ja hartiat vastaavat, hän hengittää. Jalat pysyvät maassa, liike on vain sivusuunnassa: matka oveen tai seinään ei muutu."""
        n, P = self.n, self.P()
        f = self.G["spine05"] @ np.array([0, 0, 1.0])
        su = np.arctan2(f[:, 0].mean(), f[:, 2].mean())
        siv, ete = np.array([np.cos(su), 0, -np.sin(su)]), np.array([np.sin(su), 0, np.cos(su)])
        v = painonvaihto(self.t) * maara
        nil = {p: P[f"foot.{p}"].copy() for p in "LR"}
        self.L = self.L + siv[None] * (.020 * v)[:, None] - np.stack([0 * v, .006 * np.abs(v), 0 * v], 1)
        kal = kierto_akselista(np.tile(ete, (n, 1)), np.radians(1.8) * v)
        self.kaanna({l: o for l, o in (("root", 1), ("pelvis.L", 1), ("pelvis.R", 1), ("spine05", 1), ("spine04", .5)) if l in self.G}, kal)
        yla = {"spine02": .5, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .5, "neck03": .3}
        self.kaanna(yla, kierto_akselista(np.tile(ete, (n, 1)), -np.radians(1.3) * v))
        for p in "LR":
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil[p], np.ones(n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
        self._hengita(maara)

    def _hengita(self, maara=1.0):
        """Hengitys nostaa rintaa ja hartioita 4,2 sekunnin välein, ja pää elää hiljaa. maara: luku tai (n,)."""
        t, n = self.t, self.n
        m = np.broadcast_to(np.asarray(maara, float), (n,))
        siv = self.G["spine01"] @ np.array([1.0, 0, 0])
        he = np.sin(2 * np.pi * t / 4.2) + .25 * np.sin(4 * np.pi * t / 4.2 + .8)
        self.kaanna({"spine02": .6, "spine01": 1, "clavicle.L": 1.6, "clavicle.R": 1.6, "shoulder01.L": 1.4, "shoulder01.R": 1.4, "neck01": .5}, kierto_akselista(siv, -np.radians(.75) * he * m))
        ele = lambda a, b, c: np.sin(t * a + c) * .6 + np.sin(t * b + 2.1 * c) * .4
        self.kaanna({"neck02": .4, "neck03": .7, "head": 1.0}, kierto_akselista(np.stack([.7 * ele(.61, 1.43, 1.0), ele(.47, 1.17, 2.3), .5 * ele(.38, .93, .4)], 1) + 1e-9, np.radians(1.5) * m * np.linalg.norm(np.stack([.7 * ele(.61, 1.43, 1.0), ele(.47, 1.17, 2.3), .5 * ele(.38, .93, .4)], 1), axis=1)))

    # ----- nivelet ja IK -----
    def P(self):
        return K.nivelet(self.luut, self.G, self.L)

    def suorista(self, suunta, kulma=5.5):
        """Tallenteen seisova asento nojaa eteen: koko keho kierretään nilkkojen ympäri taaksepäin (astetta), jalkaterät jäävät maahan."""
        P = self.P()
        piv = (P["foot.L"] + P["foot.R"]) / 2
        R = kierto_akselista(np.array([np.cos(suunta), 0, -np.sin(suunta)]), np.array(-np.radians(kulma)))
        for l in self.G:
            self.G[l] = self.G[l] if l.startswith(("foot", "toe")) else R @ self.G[l]
        self.L = piv + (self.L - piv) @ R.T
        return self

    def _kaksi(self, a, b, c, ketju_a, ketju_b, ketju_c, kohde, w, napa=None, tasan=False):
        """Kaksiluinen IK: a-b-c, kohde (n, 3), paino w (n,). ketju_*: luut, joita kierretään. Loppuosan (c) maailmankierto säilyy."""
        P = self.P()
        A, B, Cc = P[a], P[b], P[c]
        T = Cc + (kohde - Cc) * w[:, None]
        l1, l2 = np.linalg.norm(B - A, axis=1), np.linalg.norm(Cc - B, axis=1)
        d = T - A
        D = np.clip(np.linalg.norm(d, axis=1), 1e-3, (l1 + l2) * .999)
        u = d / np.linalg.norm(d, axis=1, keepdims=True)
        x = (l1 ** 2 - l2 ** 2 + D ** 2) / (2 * D)
        h = np.sqrt(np.clip(l1 ** 2 - x ** 2, 0, None))
        k = B - A if napa is None else (B - A) * (1 - w[:, None] * (1 if tasan else .85)) + napa * w[:, None] * (1 if tasan else .85) * l1[:, None]
        k = k - u * (k * u).sum(1, keepdims=True)
        k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
        B2 = A + u * x[:, None] + k * h[:, None]
        R1 = suunta_kierto(B - A, B2 - A)
        for l in ketju_a:
            self.G[l] = R1 @ self.G[l]
        R2 = suunta_kierto(np.einsum("nij,nj->ni", R1, Cc - B), A + u * D[:, None] - B2) @ R1
        for l in ketju_b:
            self.G[l] = R2 @ self.G[l]

    def _merkitse(self, p, w):
        """Muistiin, milloin kättä ohjataan: silloin rigi ei koske sormien koukistukseen."""
        self.ohjattu = getattr(self, "ohjattu", {})
        self.ohjattu[p] = np.maximum(self.ohjattu.get(p, np.zeros(self.n)), w)

    def kasi(self, p, kohde, w, kyynar=None, kammen=None, akselilla=False):
        """Ranne kohteeseen (kehon akseleissa). kammen: (sormien suunta, kämmenen normaali) maailmassa, jos käden asento määrätään."""
        w = np.broadcast_to(np.asarray(w, float), (self.n,)).copy()
        kohde = np.broadcast_to(np.asarray(kohde, float), (self.n, 3))
        napa = None if kyynar is None else np.broadcast_to(np.asarray(kyynar, float), (self.n, 3))
        self._merkitse(p, w)
        self._kaksi(f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}", [f"upperarm01.{p}", f"upperarm02.{p}"], [f"lowerarm01.{p}", f"lowerarm02.{p}"], [], kohde, w, napa)
        if kammen is not None:
            f, nn = (np.asarray(x, float) / np.linalg.norm(x) for x in kammen)
            nn = nn - f * (nn @ f)
            nn /= np.linalg.norm(nn)
            j = self.luut
            f0 = j[f"finger3-1.{p}"]["paa"] - j[f"wrist.{p}"]["paa"]
            s0 = j[f"finger2-1.{p}"]["paa"] - j[f"finger5-1.{p}"]["paa"]
            f0 /= np.linalg.norm(f0)
            n0 = np.cross(s0, f0) * (-1 if p == "L" else 1)          # kämmenen puoli
            n0 /= np.linalg.norm(n0)
            A0 = np.stack([f0, n0, np.cross(f0, n0)], 1)
            A1 = np.stack([f, nn, np.cross(f, nn)], 1)
            R = A1 @ A0.T
            self._sekoita(f"wrist.{p}", R, w)
            self._sekoita(f"lowerarm02.{p}", None, w, puoli=(f"lowerarm01.{p}", f"wrist.{p}", .5))
        else:                                                      # ranne suoraksi kyynärvarren jatkoksi
            self._sekoita(f"wrist.{p}", self.G[f"lowerarm02.{p}"], w * .85)
        if kammen is not None and akselilla:                       # kyynärvarsi kiertyy vain pituusakselinsa ympäri: hihansuu ei taitu, ja ranne pysyy kohdassaan
            j = self.luut
            ak = np.einsum("nij,j->ni", self.G[f"lowerarm01.{p}"], j[f"wrist.{p}"]["paa"] - j[f"lowerarm02.{p}"]["paa"])
            ak /= np.linalg.norm(ak, axis=1, keepdims=True)
            E = np.einsum("nij,nkj->nik", self.G[f"wrist.{p}"], self.G[f"lowerarm01.{p}"])
            si = (np.stack([E[:, 2, 1] - E[:, 1, 2], E[:, 0, 2] - E[:, 2, 0], E[:, 1, 0] - E[:, 0, 1]], 1) * ak).sum(1)
            ku = 2 * np.arctan2(si, 1 + np.trace(E, axis1=1, axis2=2))
            self.G[f"lowerarm02.{p}"] = kierto_akselista(ak, ku * .6 * w) @ self.G[f"lowerarm01.{p}"]
            self._kaksi(f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}", [f"upperarm01.{p}", f"upperarm02.{p}"], [f"lowerarm01.{p}", f"lowerarm02.{p}"], [], kohde, w, napa)

    def _kasi_mitat(self, p, kourat):
        """Käden lepoasento omissa akseleissaan: (sormien suunta f0, kämmenen normaali n0, {(sormi, nivel): paikka ranteesta}), kun sormet ovat koukussa niin kuin hahmo._sormet ne taivuttaa."""
        j = self.luut
        r0 = j[f"wrist.{p}"]["paa"]
        f0 = j[f"finger3-1.{p}"]["paa"] - r0
        s0 = j[f"finger2-1.{p}"]["paa"] - j[f"finger5-1.{p}"]["paa"]
        f0 = f0 / np.linalg.norm(f0)
        n0 = np.cross(s0, f0) * (-1 if p == "L" else 1)
        n0 /= np.linalg.norm(n0)
        ak = np.cross(f0, n0)
        ulos = {}
        for s in range(2, 6):
            q, R = j[f"finger{s}-1.{p}"]["paa"] - r0, np.eye(3)
            ulos[s, 1] = q
            for o in range(1, 4):
                L = j[f"finger{s}-{o}.{p}"]
                R = kierto_akselista(ak, np.array(np.radians(kourat * (78 if o == 2 else 60) * sormien_porras(kourat, s)))) @ R
                q = q + R @ (L["loppu"] - L["paa"] if o == 3 else j[f"finger{s}-{o + 1}.{p}"]["paa"] - L["paa"])
                ulos[s, o + 1] = q
        return f0, n0, ulos

    def ote(self, p, laji, kohta, normaali=(0, 0, 1.0), etaisyys=0.0, w=1.0, kourat=None, kallistus=0.0, kierto=0.0, kyynar=None, sormet=None, nojaa=False):
        """Käsi pinnalle niin kuin ihminen sen vie. laji: 'rystyt' = koputus etu- ja keskisormen rystysillä, 'syrja' = nyrkin pikkusormen puoli (hakkaaminen), 'kammen' = kämmen litteänä, 'sormet' = sormenpäät.
        kohta (n, 3) pinnalla ja normaali pinnasta ihmiseen päin (kehon akseleissa), etaisyys(n) irti pinnasta. kallistus(n) = käsi taakse vedossa (asteina), kierto = käden kierto pinnan tasossa (astetta, + = peukalon puolelle).
        Kosketuskohta lasketaan sormien nivelistä, ja kyynärpää etsitään: ranne lähes suorana, kyynärpää alhaalla ja kyljen vieressä. Palauttaa ranteen taivutuksen asteina joka ruudulle."""
        n = self.n
        koh = np.broadcast_to(np.asarray(kohta, float), (n, 3))
        N_ = np.asarray(normaali, float) / np.linalg.norm(normaali)
        d = np.broadcast_to(np.asarray(etaisyys, float), (n,))
        w = np.broadcast_to(np.asarray(w, float), (n,)).copy()
        ka = np.radians(np.broadcast_to(np.asarray(kallistus, float), (n,)))[:, None]
        D, Y = -N_, np.array([0, 1.0, 0])
        oik = np.cross(D, Y if sormet is None else np.asarray(sormet, float))                 # sormet = sormien suunta pinnan tasossa: lattialla on annettava, seinällä ylös
        oik /= np.linalg.norm(oik)
        ylos = np.cross(oik, D)
        sis = -oik if p == "R" else oik                                                     # kehon keskiviivaa kohti
        kr = {"rystyt": .95, "syrja": 1.1, "kammen": .10, "sormet": .30}[laji] if kourat is None else kourat
        f0, n0, S = self._kasi_mitat(p, kr)
        if laji == "rystyt":
            a = np.radians(40) + ka
            f = np.cos(a) * D + np.sin(a) * ylos
            nn = np.sin(a) * D - np.cos(a) * ylos
            nn = np.cos(np.radians(32)) * nn + np.sin(np.radians(32)) * sis
            c = (S[2, 2] + S[3, 2]) / 2
            paksu = .010
        elif laji == "syrja":
            a = np.radians(24) - ka
            f = np.sin(a) * D + np.cos(a) * ylos
            nn = np.tile(sis, (n, 1)) * .94 + .34 * (np.cos(a) * D - np.sin(a) * ylos)
            c = (S[5, 1] + S[5, 2]) / 2
            paksu = .014
        else:
            b = np.radians(kierto)
            v = np.cos(b) * ylos + np.sin(b) * sis
            a = np.radians((2 if nojaa else 10) if laji == "kammen" else 26) - ka * .5
            f = np.cos(a) * v + np.sin(a) * D
            nn = np.cos(a) * D - np.sin(a) * v
            c = S[3, 1] if nojaa else S[3, 4]                                               # sormenpäät pintaan; ranne jää irti, jolloin hihansuu ei painu pinnan sisään. nojaa = koko kämmen pinnassa, paino sen varassa
            paksu = .017 if nojaa else .009
        f, nn = (np.broadcast_to(q, (n, 3)) for q in (f, nn))
        f = f / np.linalg.norm(f, axis=1, keepdims=True)
        nn = nn - f * (nn * f).sum(1, keepdims=True)
        nn = nn / np.linalg.norm(nn, axis=1, keepdims=True)
        A0 = np.stack([f0, n0, np.cross(f0, n0)], 1)
        Rk = np.stack([f, nn, np.cross(f, nn)], 2) @ A0.T
        ranne = koh + N_ * (d + paksu)[:, None] - np.einsum("nij,j->ni", Rk, c)
        napa = None if kyynar is None else np.broadcast_to(np.asarray(kyynar, float), (n, 3))       # kyynär = kyynärpään suunta olasta, kun kuva vaatii sen näkyviin
        return self._asento(p, laji, ranne, f, Rk, w, taso=(koh, N_), napa=napa)

    def kammenelle(self, p, suunta, w=1.0, korkeus=-.30, eteen=.30, sisaan=.10, kaanto=35.0, kallista=14.0):
        """Hän katsoo jotain kämmenellään: kyynärpää kyljessä, kyynärvarsi eteen ja vähän ylös, kämmen ylöspäin rinnan alapuolella keskellä kehoa. suunta(n) = mihin hän on kasvot päin; korkeus ja eteen mitataan hartioiden keskikohdasta."""
        n = self.n
        w = np.broadcast_to(np.asarray(w, float), (n,)).copy()
        a = np.broadcast_to(np.asarray(suunta, float), (n,))
        ete, siv = np.stack([np.sin(a), 0 * a, np.cos(a)], 1), np.stack([np.cos(a), 0 * a, -np.sin(a)], 1)       # siv = hänen vasemmalleen
        Y = np.array([0, 1.0, 0])
        sis = siv if p == "R" else -siv
        P = self.P()
        kes = (P["upperarm01.L"] + P["upperarm01.R"]) / 2
        q, r = np.radians(kaanto), np.radians(kallista)
        f = (np.cos(q) * ete + np.sin(q) * sis) * np.cos(r) + Y * np.sin(r)
        nn = Y - f * (f @ Y)[:, None] - .22 * ete                                           # kämmen vähän kasvoja kohti
        nn = nn - f * (nn * f).sum(1, keepdims=True)
        nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        f0, n0, S = self._kasi_mitat(p, .2)
        Rk = np.stack([f, nn, np.cross(f, nn)], 2) @ np.stack([f0, n0, np.cross(f0, n0)], 1).T
        ranne = kes + Y * korkeus + ete * eteen - sis * sisaan
        return self._asento(p, "avain", ranne, f, Rk, w)

    def _hartia(self, p, ranne, w):
        """Kun käsi nousee, olkapää nousee ja työntyy eteen sen mukana: muuten hihan juuri jää selän taakse pussiksi."""
        P, Y = self.P(), np.array([0, 1.0, 0])
        A = P[f"upperarm01.{p}"]
        d = ranne - A
        d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
        ul = A - P[f"clavicle.{p}"]
        ul = ul / np.linalg.norm(ul, axis=1, keepdims=True)
        nousu = np.clip((d @ Y + .75) / 1.35, 0, 1)                                        # alhaalla 0, pään korkeudella 1
        ete = d - ul * (d * ul).sum(1, keepdims=True)
        ete[:, 1] = 0
        ete = ete / (np.linalg.norm(ete, axis=1, keepdims=True) + 1e-9)
        v = ete * .75 + Y * .85
        R = kierto_akselista(np.cross(ul, v), np.radians(19) * nousu * w)
        for l, o in ((f"clavicle.{p}", .6), (f"shoulder01.{p}", 1.0), (f"upperarm01.{p}", .5), (f"upperarm02.{p}", .5)):
            if l in self.G:
                M_ = np.eye(3) * (1 - o) + R * o
                U, _, V = np.linalg.svd(M_)
                self.G[l] = (U @ V) @ self.G[l]

    def _sarana(self, p, w):
        """Kyynärpää on sarana: olkavarsi kiertyy pituusakselinsa ympäri niin, että kyynärvarsi taittuu juuri siihen suuntaan, johon nivel oikeasti taipuu. Ilman tätä hiha vääntyy olkapäässä ja kyynärpäässä."""
        j = self.luut
        a, b, c = (j[f"{l}.{p}"]["paa"] for l in ("upperarm01", "lowerarm01", "wrist"))
        u0, f0 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        ak0 = np.cross(u0, f0)
        if np.linalg.norm(ak0) < .03:
            return
        ak0 /= np.linalg.norm(ak0)
        P = self.P()
        u = P[f"lowerarm01.{p}"] - P[f"upperarm01.{p}"]
        f = P[f"wrist.{p}"] - P[f"lowerarm01.{p}"]
        u, f = (q / np.linalg.norm(q, axis=1, keepdims=True) for q in (u, f))
        nB = np.cross(u, f)
        s = np.linalg.norm(nB, axis=1)
        nB = nB / (s[:, None] + 1e-9)
        nyt = self.G[f"upperarm02.{p}"] @ ak0
        nyt = nyt - u * (nyt * u).sum(1, keepdims=True)
        nyt /= np.linalg.norm(nyt, axis=1, keepdims=True) + 1e-9
        tau = np.arctan2((np.cross(nyt, nB) * u).sum(1), (nyt * nB).sum(1))
        tau = np.unwrap(tau) if self.n > 1 else tau
        tau = np.clip(gauss(tau, 2.0) if self.n > 8 else tau, -2.1, 2.1) * np.clip((s - .15) / .25, 0, 1) * w
        self.G[f"upperarm01.{p}"] = kierto_akselista(u, tau * .55) @ self.G[f"upperarm01.{p}"]
        self.G[f"upperarm02.{p}"] = kierto_akselista(u, tau) @ self.G[f"upperarm02.{p}"]
        K_ = suunta_kierto(self.G[f"upperarm02.{p}"] @ f0, f) @ self.G[f"upperarm02.{p}"]
        for l in ("lowerarm01", "lowerarm02"):
            M_ = self.G[f"{l}.{p}"] * (1 - w[:, None, None]) + K_ * w[:, None, None]
            U, _, V = np.linalg.svd(M_)
            self.G[f"{l}.{p}"] = U @ V
        self.kierrot = getattr(self, "kierrot", {})
        self.kierrot[p] = np.degrees(tau)

    def _ranne(self, p, Rk, w):
        """Käsi kääntyy asentoon Rk samaa kiertosuuntaa koko matkan ja sitä kautta, jossa ranne taittuu vähemmän. Suora sekoitus hyppäsi puolessa välissä toiselle puolelle."""
        l, j = f"wrist.{p}", self.luut
        G0 = self.G[l]
        D = np.einsum("nij,nkj->nik", np.broadcast_to(Rk, G0.shape), G0)
        ku = np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))
        ax = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1)
        pi = ku > np.pi - .05                                                               # lähellä puolta kierrosta akseli luetaan symmetrisestä osasta
        for i in np.flatnonzero(pi):
            q = np.linalg.eigh((D[i] + D[i].T) / 2)[1][:, -1]
            ax[i] = q * (1 if q @ ax[i] >= 0 else -1)
        ax = ax / (np.linalg.norm(ax, axis=1, keepdims=True) + 1e-12)
        for i in range(1, self.n):                                                          # sama suunta ruudusta toiseen
            if ax[i] @ ax[i - 1] < 0:
                ax[i], ku[i] = -ax[i], -ku[i]
            ku[i] += 2 * np.pi * np.round((ku[i - 1] - ku[i]) / (2 * np.pi))
        f0 = j[f"finger3-1.{p}"]["paa"] - j[l]["paa"]
        P = self.P()
        kv = P[l] - P[f"lowerarm01.{p}"]
        kv = kv / np.linalg.norm(kv, axis=1, keepdims=True)
        paras = None
        for k in (0, 1, -1):
            G = kierto_akselista(ax, (ku + 2 * np.pi * k) * w) @ G0
            v = np.einsum("nij,j->ni", G, f0 / np.linalg.norm(f0))
            h = np.degrees(np.arccos(np.clip((v * kv).sum(1), -1, 1))).max() + .02 * np.degrees(np.abs(ku + 2 * np.pi * k)).max()
            if paras is None or h < paras[0]:
                paras = (h, G)
        G = paras[1]                                                                        # matkalla (w < 1) ranne ei taitu yli 60 asteen: käsi odottaa kyynärvartta
        v = np.einsum("nij,j->ni", G, f0 / np.linalg.norm(f0))
        ra = np.arccos(np.clip((v * kv).sum(1), -1, 1))
        yli = np.maximum(0, ra - np.radians(60)) * (1 - np.clip((w - .9) / .1, 0, 1))
        self.G[l] = kierto_akselista(np.cross(v, kv), yli) @ G

    def rennot(self, suunta, heilu=0.0, w=1.0, koukku=13.0, puolet="LR"):
        """Vapaat kädet niin kuin ne oikeasti roikkuvat: olkavarsi alas, kyynärpää vähän koukussa, kämmen reittä kohti. heilu = {puoli: kulma(n) eteen (rad)}, kävellessä vastakkaisen jalan mukaan. Tallenteen kädet jäivät koukkuun vartalon eteen."""
        n, Y = self.n, np.array([0, 1.0, 0])
        a = np.broadcast_to(np.asarray(suunta, float), (n,))
        w = np.broadcast_to(np.asarray(w, float), (n,)).copy()
        ete, siv = np.stack([np.sin(a), 0 * a, np.cos(a)], 1), np.stack([np.cos(a), 0 * a, -np.sin(a)], 1)
        for p in puolet:
            h = np.broadcast_to(np.asarray(heilu.get(p, 0.0) if isinstance(heilu, dict) else heilu, float), (n,))
            ulk = siv * (1 if p == "L" else -1)
            P = self.P()
            A, B, C_ = (P[f"{l}.{p}"] for l in ("upperarm01", "lowerarm01", "wrist"))
            l1, l2 = np.linalg.norm(B - A, axis=1), np.linalg.norm(C_ - B, axis=1)
            suuntaan = lambda k, o: (-Y * (np.cos(k) * np.cos(o))[:, None] + ete * np.sin(k)[:, None] + ulk * np.sin(o)[:, None])
            q_ = 1.0 if p == "L" else -1.0                                                 # kädet eivät ole toistensa peilikuvia, ja ne elävät hengityksen mukana
            el = .022 * np.sin(self.t * .83 + 1.7 * q_) + .012 * np.sin(self.t * 1.9 + q_)
            k1, k2 = h - .02 - .035 * q_ + el, h * 1.15 + np.radians(koukku + 5.0 * q_) + .35 * np.maximum(h, 0) + 1.6 * el
            o1, o2 = np.radians(8.5 + 1.8 * q_) + .4 * el, np.radians(1.0 - 2.0 * q_) + .5 * el
            u, v = (q / np.linalg.norm(q, axis=1, keepdims=True) for q in (suuntaan(k1, o1), suuntaan(k2, o2)))
            f = suuntaan(k2 + .10, o2 - .06)
            f = f / np.linalg.norm(f, axis=1, keepdims=True)
            nn = -ulk * np.cos(np.radians(24)) - ete * np.sin(np.radians(24))
            nn = nn - f * (nn * f).sum(1, keepdims=True)
            nn = nn / np.linalg.norm(nn, axis=1, keepdims=True)
            f0, n0, _ = self._kasi_mitat(p, .45)
            Rk = np.stack([f, nn, np.cross(f, nn)], 2) @ np.stack([f0, n0, np.cross(f0, n0)], 1).T
            self._asento(p, "rento", A + u * l1[:, None] + v * l2[:, None], f, Rk, w, napa=u * l1[:, None])
        if np.min(w) > .99:
            self.kadet_irti(puolet)
        return self

    def kadet_irti(self, puolet="LR", w=1.0):
        """Vapaat kädet eivät kulje reiden eivätkä vartalon läpi: käsivarsi aukeaa olkapäästä sivulle juuri sen verran kuin tarvitaan."""
        n, j = self.n, self.luut
        for p in puolet:
            for _ in range(3):
                P = self.P()
                A = P[f"upperarm01.{p}"]
                x = P["upperleg01.L"] - P["upperleg01.R"] + .5 * (P["upperarm01.L"] - P["upperarm01.R"])
                x[:, 1] = 0
                ulk = x / np.linalg.norm(x, axis=1, keepdims=True) * (1 if p == "L" else -1)
                ete = np.cross(ulk, np.array([0, 1.0, 0])) * (1 if p == "L" else -1)
                ran, kyy = P[f"wrist.{p}"], P[f"lowerarm01.{p}"]
                f0 = j[f"finger3-1.{p}"]["paa"] - j[f"wrist.{p}"]["paa"]
                f = np.einsum("nij,j->ni", self.G[f"wrist.{p}"], f0 / np.linalg.norm(f0))
                hip, pol = P[f"upperleg01.{p}"], P[f"lowerleg01.{p}"]
                r_ = pol - hip
                kul = np.zeros(n)
                for piste in (ran, ran + f * .07 - ulk * .015, ran + f * .13 - ulk * .04):        # käsi ja reisi; sormet ovat koukussa reittä kohti
                    s = np.clip(((piste - hip) * r_).sum(1) / (r_ * r_).sum(1), -.15, 1.0)
                    d = piste - hip - s[:, None] * r_
                    lat = (d * ulk).sum(1)
                    R = .128 - .030 * np.clip(s, 0, 1)                                         # reisi ja kämmenen paksuus; 16 cm työnsi kädet irti kropasta kuin gorillalla (ihmisellä ranne on 13 cm lonkasta)
                    tar = np.sqrt(np.clip(R ** 2 - np.clip((d * d).sum(1) - lat ** 2, 0, None), 0, None)) - lat
                    kul = np.maximum(kul, np.clip(tar, 0, .2) / np.maximum(.25, (A - piste)[:, 1]))
                root, rin = P["spine05"], P["spine01"]
                for o in (.35, .75):                                                       # kyynärvarsi ja vartalo (neule mukana)
                    piste = kyy + (ran - kyy) * o
                    s = np.clip((piste - root)[:, 1] / (rin - root)[:, 1], -.4, 1.0)
                    d = piste - root - s[:, None] * (rin - root)
                    tar = .212 * np.sqrt(np.clip(1 - (((d * ete).sum(1) - .05) / .21) ** 2, 0, None)) - (d * ulk).sum(1)
                    kul = np.maximum(kul, np.clip(tar, 0, .2) / np.maximum(.2, (A - piste)[:, 1]))
                if kul.max() < .002:
                    break
                if n > 12:
                    y = np.max([np.r_[np.full(max(0, -q), kul[0]), kul[max(0, q):n + min(0, q)], np.full(max(0, q), kul[-1])] for q in range(-3, 4)], 0)
                    kul = gauss(y, 2.0)
                K_ = kierto_akselista(ete * (1 if p == "L" else -1), np.minimum(kul, .5) * w)
                for l in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
                    self.G[f"{l}.{p}"] = K_ @ self.G[f"{l}.{p}"]
        return self

    def _asento(self, p, laji, ranne, f, Rk, w, taso=None, napa=None):
        """Ranne paikkaan, käsi asentoon Rk (sormet suuntaan f) ja kyynärpää luonnolliseen kohtaan. taso = (piste, normaali): pinta, jonka läpi kyynärpää ei saa mennä. napa = kyynärpään suunta olasta, jos se tiedetään."""
        n, Y = self.n, np.array([0, 1.0, 0])
        if laji != "rento":
            self._merkitse(p, w)
        self._hartia(p, ranne, w)
        # kyynärpää: kierretään olka-ranne-akselin ympäri ja valitaan luonnollisin asento
        P = self.P()
        A = P[f"upperarm01.{p}"]
        l1 = np.linalg.norm(P[f"lowerarm01.{p}"] - A, axis=1)
        l2 = np.linalg.norm(P[f"wrist.{p}"] - P[f"lowerarm01.{p}"], axis=1)
        u = ranne - A
        L = np.linalg.norm(u, axis=1)
        u = u / L[:, None]
        L = np.clip(L, abs(l1 - l2) + .02, (l1 + l2) * .985)
        x = (l1 ** 2 - l2 ** 2 + L ** 2) / (2 * L)
        h = np.sqrt(np.clip(l1 ** 2 - x ** 2, 1e-6, None))
        e1 = -Y - u * (-Y * u).sum(1, keepdims=True)
        e1 = e1 / (np.linalg.norm(e1, axis=1, keepdims=True) + 1e-9)
        e2 = np.cross(u, e1)
        v = P["upperarm01.R"] - P["upperarm01.L"]                                         # hartialinja: ulospäin ja selän taakse
        ulk = v / np.linalg.norm(v, axis=1, keepdims=True) * (1 if p == "R" else -1)
        eteen = np.cross(ulk, Y) * (-1 if p == "R" else 1)
        fi = np.radians(np.arange(-110, 111, 5.0))
        E = (A + u * x[:, None])[:, None] + h[:, None, None] * (np.cos(fi)[None, :, None] * e1[:, None] + np.sin(fi)[None, :, None] * e2[:, None])
        g = ranne[:, None] - E
        g = g / np.linalg.norm(g, axis=2, keepdims=True)
        ran = np.degrees(np.arccos(np.clip((g * f[:, None]).sum(2), -1, 1)))
        q = E - A[:, None]
        siv, tak, yli = (q * ulk[:, None]).sum(2), -(q * eteen[:, None]).sum(2), q[..., 1]
        hinta = (ran / 38) ** 2 + (np.maximum(0, yli + .06) / .12) ** 2 + ((siv - .06) / .16) ** 2 + (np.maximum(0, tak - .10) / .12) ** 2
        if taso is not None:                                                                # hihan paksuus mukaan lukien
            vali = ((E - taso[0][:, None]) * taso[1]).sum(2)
            hinta = hinta + (np.maximum(0, .105 - vali) / .025) ** 2
        hinta = gauss(hinta, 3.0) if n > 8 else hinta
        k = np.degrees(fi)[hinta.argmin(1)]
        k = np.radians(gauss(k, 3.0) if n > 8 else k)[:, None]
        if napa is None:
            napa = np.cos(k) * e1 + np.sin(k) * e2
        else:
            napa = napa - u * (napa * u).sum(1, keepdims=True)
            napa = napa / (np.linalg.norm(napa, axis=1, keepdims=True) + 1e-9)
        ketju = (f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}", [f"upperarm01.{p}", f"upperarm02.{p}"], [f"lowerarm01.{p}", f"lowerarm02.{p}"], [])
        self._kaksi(*ketju, ranne, w, napa, tasan=True)
        self._sarana(p, w)
        self._ranne(p, Rk, w)
        j = self.luut                                                                       # kyynärvarsi kiertyy pituusakselinsa ympäri käden mukana
        ak = np.einsum("nij,j->ni", self.G[f"lowerarm01.{p}"], j[f"wrist.{p}"]["paa"] - j[f"lowerarm02.{p}"]["paa"])
        ak /= np.linalg.norm(ak, axis=1, keepdims=True)
        Er = np.einsum("nij,nkj->nik", self.G[f"wrist.{p}"], self.G[f"lowerarm01.{p}"])
        si = (np.stack([Er[:, 2, 1] - Er[:, 1, 2], Er[:, 0, 2] - Er[:, 2, 0], Er[:, 1, 0] - Er[:, 0, 1]], 1) * ak).sum(1)
        self.G[f"lowerarm02.{p}"] = kierto_akselista(ak, 2 * np.arctan2(si, 1 + np.trace(Er, axis1=1, axis2=2)) * .6 * w) @ self.G[f"lowerarm01.{p}"]
        self._kaksi(*ketju, ranne, w, napa, tasan=True)
        P = self.P()
        g = P[f"wrist.{p}"] - P[f"lowerarm01.{p}"]
        g = g / np.linalg.norm(g, axis=1, keepdims=True)
        t = np.degrees(np.arccos(np.clip((g * f).sum(1), -1, 1)))
        if (w > .9).any():
            m = w > .9
            VIESTIT.append(f"olkavarren kierto {np.abs(getattr(self, 'kierrot', {}).get(p, np.zeros(1))).max():.0f} astetta")
            VIESTIT.append(f"OTE {laji}.{p}: ranne enintään {t[m].max():.0f} astetta, ohi kohteesta {1000 * np.linalg.norm(P[f'wrist.{p}'] - ranne, axis=1)[m].max():.0f} mm, kyynärpää olkaa alempana vähintään {100 * (A - P[f'lowerarm01.{p}'])[m, 1].min():.0f} cm, sivulla enintään {100 * ((P[f'lowerarm01.{p}'] - A) * ulk).sum(1)[m].max():.0f} cm")
        return t

    def _sekoita(self, l, R, w, puoli=None):
        G = self.G[l]
        if puoli:
            a, b, t = puoli
            R = self.G[a] * (1 - t) + self.G[b] * t
        M = G * (1 - w[:, None, None]) + R * w[:, None, None]
        U, _, V = np.linalg.svd(M)
        self.G[l] = U @ V

    def kaanna(self, luut_osuus, R):
        """Lisää maailmankierto R (n, 3, 3) luille osuuksin {luu: osuus 0..1} (pää, niska, selkä)."""
        for l, o in luut_osuus.items():
            M = np.eye(3) * (1 - o) + R * o
            U, _, V = np.linalg.svd(M)
            if l in self.G:
                self.G[l] = (U @ V) @ self.G[l]

    def katso(self, kohde, w):
        """Pää kääntyy kohti kohdetta (enintään noin 60 astetta), kaula mukana."""
        w = np.broadcast_to(np.asarray(w, float), (self.n,))
        P = self.P()
        e = self.G["head"] @ np.array([0, 0, 1.0])
        k = np.broadcast_to(np.asarray(kohde, float), (self.n, 3)) - P["head"] - np.array([0, .07, 0])
        R = suunta_kierto(e, k)
        a = np.arccos(np.clip((R.trace(axis1=1, axis2=2) - 1) / 2, -1, 1))
        o = w * np.minimum(1, np.radians(62) / (a + 1e-6))
        ax = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1)
        for l, q in (("neck01", .25), ("neck02", .45), ("neck03", .65), ("head", 1.0)):
            self.G[l] = kierto_akselista(ax, a * o * q) @ self.G[l]

    def _sakkadit(self, koko=.030):
        """Silmien pienet hypyt: katse siirtyy 0,4-1,8 s välein parin asteen verran, kuten oikeilla silmillä."""
        if not hasattr(self, "_sak"):
            r = np.random.default_rng(int(abs(self.t[0]) * 11) + 5)
            x, out, t = np.zeros(3), np.zeros((self.n, 3)), self.t[0]
            seur = t + r.uniform(.3, 1.0)
            for i, q in enumerate(self.t):
                if q >= seur:
                    x = r.normal(0, koko, 3) * [1.0, .55, 1.0]
                    seur = q + r.uniform(.4, 1.8)
                out[i] = x
            self._sak = out
        return self._sak

    def katse(self, kohde, w=1.0):
        """Silmät kohteeseen (enintään 24 astetta pään suunnasta: siitä yli jää näkyviin vain valkuaista)."""
        w = np.broadcast_to(np.asarray(w, float), (self.n,))
        P = self.P()
        for p in "LR":
            H = self.G["head"]
            k = np.broadcast_to(np.asarray(kohde, float), (self.n, 3)) - P[f"eye.{p}"]
            k = k + self._sakkadit() * np.linalg.norm(k, axis=1, keepdims=True)
            e = H @ np.array([0, 0, 1.0])
            R = suunta_kierto(e, k)
            a = np.arccos(np.clip((R.trace(axis1=1, axis2=2) - 1) / 2, -1, 1))
            ax = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1)
            self.G[f"eye.{p}"] = kierto_akselista(ax, np.minimum(a, np.radians(24)) * w) @ H

    def lukitse_jalat(self, liike):
        """Tukijalan nilkka pysyy paikallaan: paikallaan olevat jaksot etsitään, nilkka keskiarvoon, polvi mukautuu."""
        P = self.P()
        fps = 1 / np.median(np.diff(self.t)) if self.n > 1 else 24
        # tukijalan pohja täsmälleen maassa: ensin koko keho oikealle korkeudelle, sitten jalka IK:lla
        ilma = {p: self._ilmaa(P, p) for p in "LR"}
        d0 = np.minimum(ilma["L"], ilma["R"])
        for p in "LR":                                              # molemmat jalat tukena: lantio laskee ylemmän jalan mukaan, toinen polvi joustaa
            q = np.linalg.norm(np.gradient(gauss(P[f"toe2-1.{p}"], 1.0), axis=0), axis=1) * fps if self.n > 3 else np.zeros(self.n)
            d0 = np.where((q < .10) & (ilma[p] < .035), np.maximum(d0, ilma[p]), d0)
        d0 = gauss(d0, 3.0) if self.n > 8 else d0
        self.L = self.L - np.stack([0 * d0, d0, 0 * d0], 1)
        P = self.P()
        for p in "LR":
            v = P[f"toe2-1.{p}"]
            nil = P[f"foot.{p}"]
            sp = np.linalg.norm(np.gradient(gauss(v, 1.0), axis=0), axis=1) * fps
            vauhti = np.linalg.norm(np.gradient(gauss(self.L, 6), axis=0), axis=1) * fps
            maassa = (sp < .12 + .42 * vauhti) & (v[:, 1] < self.luut[f"toe2-1.{p}"]["paa"][1] + .055)
            koh = nil.copy()
            w = np.zeros(self.n)
            i = 0
            while i < self.n:
                if maassa[i]:
                    j = i
                    while j < self.n and maassa[j]:
                        j += 1
                    if j - i >= 3:
                        # lukitaan varpaan tyvi: nilkka saa nousta kannan mukana
                        ero = v[i:j] - np.median(v[i:j], 0)
                        ero[:, 1] = self._ilmaa(P, p)[i:j]
                        koh[i:j] = nil[i:j] - ero
                        w[i:j] = 1
                    i = j
                else:
                    i += 1
            wk = np.clip(gauss(w, 1.6) * 1.0, 0, 1)
            # siirtymissä korjaus häipyy pehmeästi: jatketaan lähimmän lukitun korjauksen vektoria
            d = koh - nil
            ix = np.flatnonzero(w > 0)
            if len(ix) == 0:
                continue
            lahin = ix[np.abs(np.arange(self.n)[:, None] - ix[None]).argmin(1)]
            d = gauss(d[lahin], 1.2) * wk[:, None]
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil + d, np.ones(self.n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))      # polvi osoittaa aina reiden etupuolelle
        # kenkä ei uppoa: jos kanta tai päkiä jää pinnan alle, nilkkaa nostetaan juuri sen verran
        P = self.P()
        for p in "LR":
            c = np.clip(-self._ilmaa(P, p), 0, None)
            if c.max() > .0005:
                c = np.maximum(c, gauss(c, 1.2)) if self.n > 8 else c
                self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], P[f"foot.{p}"] + np.stack([0 * c, c, 0 * c], 1), np.ones(self.n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))

    def _ilmaa(self, P, p):
        """Kuinka paljon kengän alimman kohdan (kanta tai päkiä) alla on ilmaa, m."""
        n, v = self.luut[f"foot.{p}"]["paa"], self.luut[f"toe2-1.{p}"]["paa"]
        kanta = np.array([0, -n[1], -.045])                       # nilkasta kannan pohjaan lepoasennossa
        kp = P[f"foot.{p}"] + self.G[f"foot.{p}"] @ kanta
        return np.minimum(kp[:, 1], P[f"toe2-1.{p}"][:, 1] - v[1])

    def sekoita_asentoon(self, toinen, w):
        """Pehmeä siirtymä toiseen esitykseen (sama pituus): w 0 -> 1."""
        w = np.asarray(w, float)
        for l in self.G:
            M = self.G[l] * (1 - w[:, None, None]) + toinen.G[l] * w[:, None, None]
            U, _, V = np.linalg.svd(M)
            self.G[l] = U @ V
        self.L = self.L * (1 - w[:, None]) + toinen.L * w[:, None]


SEISOVAT = ("77_02",)                                                                 # tallenteet, joissa seistään: niihin lisätään painonvaihto ja hengitys


def painonvaihto(t, siemen=3):
    """Seisovan painopiste -1 (oikealla) .. 1 (vasemmalla): vaihtuu 3-6 s välein, siirto kestää noin 1,5 s. Sama hetki antaa aina saman arvon, joten asento jatkuu leikkauksen yli."""
    t = np.asarray(t, float)
    r = np.random.default_rng(siemen)
    v, q, m, ed = 0 * t + .6, -20.0, 1.0, .6
    while q < t.max() + 2:
        q += r.uniform(3.0, 6.0)
        m = -m
        uus = m * r.uniform(.45, 1.0)
        u = np.clip((t - q) / 1.5, 0, 1)
        v, ed = v + (uus - ed) * u ** 3 * (10 - 15 * u + 6 * u * u), uus
    return v


def pehmea(t, a, b):
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


_ASK = {}


def askeleet(liike):
    """Kannan osuma maahan (s), vuorojalat: nilkan etenemisen pysähdys, suodatettu."""
    if liike in _ASK:
        return _ASK[liike]
    b = K.lue_bvh(liike)
    ix = {k: i for i, k in enumerate(b["nimet"])}
    fps = b["fps"]
    out = []
    H = gauss(b["P"][1:, 0].astype(float), 10)
    for p, n in (("L", "LeftFoot"), ("R", "RightFoot")):
        X = gauss(b["P"][1:, ix[n]].astype(float), 3)
        v = np.linalg.norm(np.gradient(X[:, [0, 2]], axis=0), axis=1) * fps
        ref = np.percentile(v, 92)
        al = v < .30 * ref
        i = 1
        while i < len(v) - 12:
            if al[i] and not al[i - 1] and al[i:i + 14].mean() > .9:
                out.append((i / fps, p))
                i += int(.35 * fps)
            i += 1
    _ASK[liike] = sorted(out)
    return _ASK[liike]


def _askelikko(liike, luut, askelia=4):
    """Suorin ja itseään parhaiten toistava pätkä: [(virhe, i, ajat)], jossa ajat = askelia + 1 peräkkäistä kannan osumaa."""
    a = askeleet(liike)
    r = np.arange(1, len(K.lue_bvh(liike)["R"]) - 1, 2.0)
    G, L, _ = K.siirra(liike, luut, r)
    P = K.nivelet(luut, G, L)
    e = G["spine05"] @ np.array([0, 0, 1.0])
    psi = np.unwrap(np.arctan2(e[:, 0], e[:, 2]))
    nim = ["foot.L", "foot.R", "lowerleg01.L", "lowerleg01.R", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "head", "spine01"]
    X = np.stack([np.einsum("nij,nj->ni", Ry(-psi), P[n] - P["root"]) for n in nim], 1)
    out = []
    for i in range(len(a) - askelia):
        q = a[i:i + askelia + 1]
        if any(q[j][1] == q[j + 1][1] for j in range(askelia)):
            continue
        t = np.array([x for x, _ in q])
        if np.diff(t).max() > 1.6 * np.median(np.diff(t)):
            continue
        ia, ib = (np.searchsorted(r / 120, x) for x in (t[0], t[-1]))
        if ib + 3 >= len(r):
            continue
        d = np.linalg.norm(X[ia] - X[ib], axis=1).mean() + np.linalg.norm((X[ia + 3] - X[ia]) - (X[ib + 3] - X[ib]), axis=1).mean() * 2
        ka = np.abs(gauss(psi, 20)[ia:ib] - np.linspace(psi[ia], psi[ib], ib - ia)).max() + .55 * abs(psi[ib] - psi[ia])
        mat = np.linalg.norm((L[ib] - L[ia])[[0, 2]])
        out.append((d + .30 * ka + (.5 if mat < .45 * askelia else 0), i, t, mat))
    return sorted(out, key=lambda x: x[0])


KUMARA = .45                                                                          # kuinka paljon otosten pyytämästä kumarruksesta jää: luvut on annettu ennen nollakohtaa, kun selkä nojasi taakse. Myrskyssä hän nojaa yhä tuuleen, tyynessä hän on ryhdikäs (Niko 29.12.2026)


class Kavely(Esitys):
    """Loputon suora kävely tallenteen parhaasta neljän askeleen jaksosta. Kannat osuvat hetkiin iskut."""
    N = 160

    def __init__(self, luut, liike, iskut, t, suunta=0.0, paikka=(0, 0), askelia=4, pituus=1.0, siemen=1, vasen_ensin=False, kumara=.09):
        self.luut, self.t = luut, np.asarray(t, float)
        self.n = len(self.t)
        self.virhe, _, ta, self.matka = _askelikko(liike, luut, askelia)[0]
        # jakso tasavälisenä vaiheena: askel k on vaiheessa k / askelia
        f = np.arange(self.N) / self.N
        tb = pchip(np.arange(askelia + 1) / askelia, ta, np.append(f, 1.0))
        G, L, _ = K.siirra(liike, luut, tb * 120 + 1)
        e = G["spine05"] @ np.array([0, 0, 1.0])
        psi = np.unwrap(np.arctan2(e[:, 0], e[:, 2]))
        d = L[-1] - L[0]
        kul = math_atan2(d[0], d[2])
        kaa = psi[-1] - psi[0]
        x = np.append(f, 1.0)
        R = Ry(-(kul + kaa * (x - .5)))
        y0 = L[0, 1]
        L = np.einsum("nij,nj->ni", np.tile(Ry(np.array(-kul)), (len(x), 1, 1)), L - L[0])
        for l in G:
            g = R @ G[l]
            # sauma kiinni: lopun ja alun ero jaetaan koko jaksolle
            E = g[0] @ g[-1].T
            v = np.array([E[2, 1] - E[1, 2], E[0, 2] - E[2, 0], E[1, 0] - E[0, 1]])
            k = np.arctan2(np.linalg.norm(v), np.trace(E) - 1)
            g = kierto_akselista(np.tile(v, (len(x), 1)), k * (x * x * (3 - 2 * x))) @ g if np.linalg.norm(v) > 1e-8 else g
            G[l] = g
        ete = L[:, 2]
        D = ete[-1]
        siv = L[:, 0] - x * L[-1, 0]
        yy = y0 + L[:, 1] - x * (L[-1, 1] - L[0, 1])
        # vaihe musiikista
        k = pchip(iskut, np.arange(len(iskut), dtype=float), self.t) + (1 if vasen_ensin else 0)
        ph = (k / askelia)
        q, z = np.floor(ph), (ph - np.floor(ph)) * self.N
        i0 = z.astype(int)
        w = z - i0
        def ota(A):
            return A[i0] * (1 - w).reshape((-1,) + (1,) * (A.ndim - 1)) + A[i0 + 1] * w.reshape((-1,) + (1,) * (A.ndim - 1))
        self.G = {}
        for l in G:
            U, _, V = np.linalg.svd(ota(G[l]))
            self.G[l] = U @ V
        fw = (ota(ete) + q * D) * pituus
        self.L = np.stack([ota(siv), ota(yy), fw - fw[0]], 1)
        if abs(pituus - 1) > .01:                                                          # lyhyempi askel: jalan oma rata lyhenee samassa suhteessa kuin matka, joten maassa oleva jalka pysyy paikallaan eikä liu'u
            P = self.P()
            oik = np.linalg.norm(P["lowerleg01.L"][0] - P["upperleg01.L"][0]) + np.linalg.norm(P["foot.L"][0] - P["lowerleg01.L"][0])
            koh, nousu = {}, []
            for p in "LR":
                lon, q = P[f"upperleg01.{p}"], P[f"foot.{p}"].copy()
                q[:, 2] = self.L[:, 2] + (q[:, 2] - self.L[:, 2]) * pituus
                d2 = ((lon - P[f"foot.{p}"]) ** 2).sum(1) - ((lon - q)[:, [0, 2]] ** 2).sum(1)            # polvi saa saman kulman kuin tallenteessa: lyhyellä askeleella keho kulkee ylempänä
                nousu.append(np.sqrt(np.clip(d2, .04, None)) - (lon - q)[:, 1])
                koh[p] = q
            self.L[:, 1] += gauss(np.minimum(*nousu), 2.0) if self.n > 6 else np.minimum(*nousu)
            P = self.P()
            for p in "LR":
                lon, q = P[f"upperleg01.{p}"], koh[p]
                q = lon + (q - lon) * np.minimum(1, .996 * oik / np.linalg.norm(q - lon, axis=1))[:, None]
                self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], q, np.ones(self.n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
        # pientä elämää: selkä ja pää eivät toista samaa jaksoa
        r = np.random.default_rng(siemen)
        fa = r.uniform(0, 6.28, 6)
        h = lambda j, o: np.sin(self.t * o + fa[j]) * .6 + np.sin(self.t * o * 2.3 + fa[j + 1]) * .4
        self.kaanna({"spine03": .3, "spine02": .6, "spine01": 1, "neck02": 1, "head": 1.2, "clavicle.L": 1, "clavicle.R": 1}, kierto_akselista(np.stack([h(0, .5), h(2, .37), 0 * self.t], 1) + 1e-9, .030 * np.ones(self.n)))
        ax = np.tile([1.0, 0, 0], (self.n, 1))
        self.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.5, "head": 1.6}, kierto_akselista(ax, np.full(self.n, kumara * KUMARA)))
        S = Ry(np.array(suunta))
        for l in self.G:
            self.G[l] = S @ self.G[l]
        self.L = self.L @ S.T + np.array([paikka[0], 0, paikka[1]])
        self.lukitse_jalat(liike)
        self.kadet_irti()


def math_atan2(a, b):
    return float(np.arctan2(a, b))


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        a = askeleet(f)
        d = np.diff([x for x, _ in a])
        b = K.lue_bvh(f)
        print(f, "kesto %.1f" % (len(b["R"]) / 120), "askelia", len(a), "väli mediaani %.2f" % (np.median(d) if len(d) else 0), "vuoro", "".join(p for _, p in a)[:30])


def polvistu(e, su, tR, tL, t, askel=None, istuu=0.0):
    """Polvilleen niin kuin raskaasti kaatuva ihminen: oikea polvi maahan painolla tR(n), vasen painolla tL(n), kumpikin 0..1. askel (n) = vasen jalka astuu ensin eteen. istuu (n) = paino valuu kantapäille.
    Nilkat ovat maassa koko ajan, polvi osuu maahan lantion alle. Kutsutaan seisovalle asennolle ennen vaatteita."""
    n = e.n
    F, S = Ry(np.array(su)) @ np.array([0, 0, 1.0]), Ry(np.array(su)) @ np.array([1.0, 0, 0])
    Y = np.array([0, 1.0, 0])
    askel, tR, tL, istuu = (np.broadcast_to(np.asarray(x, float), (n,)) for x in (tR if askel is None else askel, tR, tL, istuu))
    P = e.P()
    aR, aL = P["foot.R"].copy(), P["foot.L"].copy()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    l1, l2 = (float(np.linalg.norm(P[a][0] - P[b][0])) for a, b in (("upperleg01.R", "lowerleg01.R"), ("lowerleg01.R", "foot.R")))
    lat = np.minimum(aR[:, 1], aL[:, 1])                                                    # nilkan korkeus seistessä
    polvi = lat - .02                                                                       # polvinivelen korkeus, kun polvi on maassa
    kaar = lambda w: np.sin(np.pi * np.clip(w, 0, 1))
    u = np.maximum(tR, tL)
    ede = (aR - lon) @ F                                                                    # oikea nilkka lantioon nähden kulkusuunnassa
    maali_e, maali_y = ede + l2 * .97, polvi + l1 * .985
    d = F[None] * ((.20 * askel * (1 - u) + u * (maali_e - .22 * istuu * l1))[:, None]) + Y[None] * ((-.05 * askel * (1 - u) + u * (maali_y - lon[:, 1] - .30 * istuu * l1))[:, None])
    e.L = e.L + d
    eteen = np.broadcast_to(F, (n, 3))
    RL = aR + ((aL - aR) @ S)[:, None] * S[None]                                             # vasen polvistuneena: oikean vieressä
    edessa = aL + F[None] * (.52 * askel)[:, None] + Y[None] * (.10 * kaar(askel))[:, None]
    kohde = {"R": aR + Y[None] * (.035 * tR)[:, None], "L": edessa * (1 - tL)[:, None] + (RL + Y * .035) * tL[:, None] + Y[None] * (.06 * kaar(tL))[:, None]}
    for p, w in (("R", tR), ("L", tL)):
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], kohde[p], np.ones(n), eteen - Y[None] * .25 * w[:, None])
        R = kierto_akselista(np.tile(S, (n, 1)), 1.05 * w)                                    # kantapää nousee, varpaat jäävät maahan
        luut = [l for l in e.G if l == f"foot.{p}"]
        e.kaanna({l: 1.0 for l in luut}, R)
        e.kaanna({l: .35 for l in e.G if l.startswith("toe") and l.endswith(p)}, R)
    return e


SELKA = ("root", "pelvis.L", "pelvis.R", "spine05", "spine04", "spine03", "spine02", "spine01", "clavicle.L", "clavicle.R", "shoulder01.L", "shoulder01.R", "neck01", "neck02", "neck03", "head")


def kumarrus(luut, liike, ajat):
    """Selän liike oikeasta tallenteesta: {luu: kumarrus eteen (rad)} tallenteen hetkillä ajat (s). Nikamat eivät liiku yhtä aikaa: noustessa lantio lähtee ensin ja pää tulee viimeisenä, laskeutuessa selkä painuu ja oikenee taas."""
    G, _, _ = K.siirra(liike, luut, np.asarray(ajat, float) * 120 + 1)
    f = G["root"] @ np.array([0, 0, 1.0])
    f[:, 1] = 0
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    ulos = {}
    for l in SELKA:
        if l in G:
            u = G[l] @ np.array([0, 1.0, 0])
            ulos[l] = np.unwrap(np.arctan2((u * f).sum(1), u[:, 1]))
    return ulos


# Oikeista tallenteista mitatut ajoitukset (sekuntia tallenteessa -> 0..1). Käsin tehdyt käyrät näyttivät töpöttelyltä ja kyykkyyn putoamiselta.
POLVISTUU = np.array([[.20, 0], [.30, .02], [.40, .05], [.50, .08], [.60, .15], [.70, .23], [.80, .35], [.90, .47], [1.00, .58], [1.10, .64], [1.20, .69], [1.30, .76], [1.40, .85], [1.50, .92], [1.60, .96], [1.80, 1.0]])      # 23_03: lantion lasku, kun mies polvistuu toisen viereen
