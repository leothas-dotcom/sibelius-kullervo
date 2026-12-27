"""Pyöräily: pyörän mitat hänen luustostaan ja koko ajoasento pyörän omassa koordinaatistossa. Akselit kuten kehossa: x vasen, y ylös, z eteen; origo maassa keskiön alla.
Kädet lasketaan kahvoista (ote.npz), jalat polkimista, joten ote ja poljin eivät voi irrota. Renkaiden kierto = matka / säde, kammen kierto = matka / (säde * välitys)."""
import numpy as np

import keho as K
import liike as M
from otos import PUOLET, T

R_PYORA = .345                                                  # renkaan säde
KESKIO = np.array([0, .290, 0.0])
TAKA, ETU = np.array([0, R_PYORA, -.470]), np.array([0, R_PYORA, .640])
KAMPI, POLJIN_X, POLJIN_PAKS = .170, .142, .012                 # kammen pituus, polkimen keskikohta sivulla, polkimen puolipaksuus
VALITYS = 2.35                                                  # 40/17


KIERROS = 2 * np.pi * R_PYORA * VALITYS                         # metriä kammen kierrosta kohti
KIIHTYVYYS = .41                                                # lähtö, m/s2: seisten polkeva mies
ASKEL_T = .01


def _kulku():
    """Koko ajomatkan yksi nopeuskäyrä a02c:n alusta sillalle, leikkausten yli. Pyörällä on massa: v(t) syntyy kiihtyvyydestä eikä iskuista, eikä vauhti koskaan laske ja nouse edestakaisin.
    Lähtö kiihtyy tasaisesti ja asettuu matkavauhtiin A-kirjaimen jälkeen; mäen päältä huippunousuun vauhti nousee hitaasti. Matkavauhdit ovat ne, joilla poljin osuu puolinuottiin keskimäärin.
    Kampi kulkee renkaan mukana; rubaton ero iskuihin korjataan vain kammessa, usean sekunnin aikana. -> (ajat, matka m, kammen vaihe kierroksina, vauhti)"""
    S = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
    alku, A_, maki, nousu, lasku = T("puhallinpaisutus"), T("A_jouset"), T("A_hengahdys"), T("huippu_nousu"), T("huippu_laskee")
    b = np.array(sorted(PUOLET.values())); b = b[(b > A_ - .1) & (b < lasku + .1)]
    tahtiin = lambda t0, t1: (lambda q: KIERROS * .5 * (len(q) - 1) / (q[-1] - q[0]))(b[(b > t0 - .1) & (b < t1 + .1)])       # vauhti, jolla poljin osuu puolinuottiin
    v1 = tahtiin(A_, maki)
    v2 = max(v1, tahtiin(nousu, lasku))
    g = np.arange(alku - 3, T("torvi") + 1, ASKEL_T)
    integ = lambda y: np.concatenate([[0], np.cumsum((y[1:] + y[:-1]) / 2 * ASKEL_T)])
    dv = integ(KIIHTYVYYS * (1 - S(g, A_ - .8, A_ + 1.8)))
    v = np.maximum(v1 - dv[-1] + dv, .3) + (v2 - v1) * S(g, maki, nousu)
    s = integ(v)
    s -= np.interp(A_, g, s)
    ero = np.arange(len(b)) * .5 - np.interp(b, g, s / KIERROS)                         # kampi jäljessä tai edellä iskusta
    c = M.gauss(np.interp(g, b, ero), 2.2 / ASKEL_T)
    return g, s, s / KIERROS + c, v


KULKU = _kulku()


def matka(t):
    """Matka (m) A-kirjaimesta; pyörä, kamera ja kartta käyttävät samaa."""
    return np.interp(t, KULKU[0], KULKU[1])


def kampi(t):
    """Kammen kulma (rad): puolinuotilla toinen poljin on edessä vaakasuorassa."""
    return 2 * np.pi * np.interp(t, KULKU[0], KULKU[2]) + np.pi / 2


def nopeus(t):
    return np.interp(t, KULKU[0], KULKU[3])


KAHVA_SADE = .0150


def _rx(a):
    c, s, o, i = np.cos(a), np.sin(a), 0 * np.asarray(a, float), 1 + 0 * np.asarray(a, float)
    return np.stack([np.stack([i, o, o], -1), np.stack([o, c, -s], -1), np.stack([o, s, c], -1)], -2)


def _rz(a):
    c, s, o, i = np.cos(a), np.sin(a), 0 * np.asarray(a, float), 1 + 0 * np.asarray(a, float)
    return np.stack([np.stack([c, -s, o], -1), np.stack([s, c, o], -1), np.stack([o, o, i], -1)], -2)


class Mitat:
    """Pyörän säädöt tälle ihmiselle: satula niin, että polvi jää 32 asteen koukkuun ala-asennossa; tanko niin, että kyynärpäät joustavat."""
    def __init__(self, luut, pohja=.0):
        J = lambda n: luut[n]["paa"]
        self.reisi, self.saari = np.linalg.norm(J("lowerleg01.L") - J("upperleg01.L")), np.linalg.norm(J("foot.L") - J("lowerleg01.L"))
        self.olka, self.kyyn = np.linalg.norm(J("lowerarm01.L") - J("upperarm01.L")), np.linalg.norm(J("wrist.L") - J("lowerarm01.L"))
        self.pohja = pohja
        a = np.radians(32)
        self.jalka = np.sqrt(self.reisi ** 2 + self.saari ** 2 + 2 * self.reisi * self.saari * np.cos(a))
        # kosketuskohta: päkiä polkimen keskellä; C = kosketuspiste lepoasennon jalassa (kengän pohjassa)
        self.C = np.array([J("toe2-1.L")[0] - .004, -pohja, J("toe2-1.L")[2] - .012])
        ala = self.nilkka(np.pi)[0]
        # satulaputken suunta 72 astetta: lonkka tälle suoralle niin, että etäisyys nilkkaan on self.jalka
        u = np.array([0, np.sin(np.radians(72)), -np.cos(np.radians(72))])
        s = np.linspace(.6, 1.0, 4001)
        H = KESKIO + s[:, None] * u
        d = np.sqrt((H[:, 1] - ala[1]) ** 2 + (H[:, 2] - ala[2]) ** 2)
        self.lonkka = H[np.argmin(np.abs(d - self.jalka))]
        self.satulasuunta = u
        self.satula = self.lonkka + np.array([0, -.098, -.035])     # istuinluut lonkan alla ja takana
        # tanko: kahvat hartioiden korkeuden alapuolella, käsivarsi 0.90 täydestä pituudesta
        self.kahva = np.array([.285, 1.065, .322])
        self.kammenkulma = -30.0
        self.kahva_a = np.array([np.cos(np.radians(24)), -.10, -np.sin(np.radians(24))])      # vasen kahva: ulos, vähän alas ja taakse
        self.kahva_a /= np.linalg.norm(self.kahva_a)

    def poljin(self, th):
        """Vasemman polkimen akseli, kun kampi on kulmassa th (0 = ylhäällä, kasvaa eteen)."""
        th = np.atleast_1d(np.asarray(th, float))
        return np.stack([np.full_like(th, POLJIN_X), KESKIO[1] + KAMPI * np.cos(th), KESKIO[2] + KAMPI * np.sin(th)], -1)

    @staticmethod
    def nilkkakulma(th):
        """Jalan kallistus (+ = varpaat alas): ala-asennossa pieni, takana noustessa suurin."""
        return np.radians(9.0) + np.radians(11.0) * np.cos(np.asarray(th, float) - np.radians(292))

    def nilkka(self, th):
        th = np.atleast_1d(np.asarray(th, float))
        R = _rx(self.nilkkakulma(th))
        import_ = np.array([.196, .072, .019])
        e = import_ - self.C + np.array([0, POLJIN_PAKS + .0075, 0])          # kengän pohja lepää polkimen kumilla
        return self.poljin(th) + np.einsum("nij,j->ni", R, e)


class Ajo(M.Esitys):
    """kampi, matka, kallistus, ohjaus, suunta, nousu: taulukot ruuduille t (rad, m). paikka: (n, 3) pyörän origo maailmassa (kehon akseleissa). seisoo, kumara: 0..1."""
    def __init__(self, luut, t, kampi, matka, paikka, suunta, kallistus=0.0, nousu=0.0, ohjaus=0.0, seisoo=0.0, kumara=.4, mitat=None, elo=1.0, siemen=1):
        self.luut, self.t, self.n = luut, np.asarray(t, float), len(t)
        n = self.n
        f = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).copy()
        self.kampi, self.matka, self.kallistus, self.nousu, self.ohjaus, st, ku = f(kampi), f(matka), f(kallistus), f(nousu), f(ohjaus), f(seisoo), f(kumara)
        self.suunta, self.X = f(suunta), np.asarray(paikka, float)
        self.m = m = mitat or Mitat(luut)
        th = self.kampi
        I = np.tile(np.eye(3), (n, 1, 1))
        J = lambda q: luut[q]["paa"]
        # lantio: istuu satulassa; keinuu hieman polkemisen mukana (painuu sille puolelle, jonka jalka on alhaalla)
        r = np.random.default_rng(siemen)
        fa = r.uniform(0, 6.28, 6)
        h = lambda j, o: np.sin(self.t * o + fa[j]) * .6 + np.sin(self.t * o * 2.3 + fa[j + 1]) * .4
        roll = np.radians(1.6 + 3.0 * st) * np.cos(th)                              # + = vasen puoli ylös (vasen poljin ylhäällä)
        yaw = np.radians(1.5 + 2.0 * st) * np.sin(th)
        keno = np.radians(12 + 14 * ku + 10 * st)
        ist = m.lonkka + np.array([0, 0, 0])
        sei = np.array([0, m.lonkka[1] + .022, -.075])
        H = ist * (1 - st[:, None]) + sei * st[:, None] + np.stack([-.012 * np.cos(th) * (1 + 1.6 * st), .004 * np.cos(2 * th) * (1 + 5 * st), 0 * th], 1)
        Rl = M.Ry(yaw) @ _rz(roll) @ _rx(keno * .55)
        G = {q: I.copy() for q in ("root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head")}
        G["root"] = G["spine05"] = Rl
        for q, a, b in (("spine04", .70, .75), ("spine03", .95, .50), ("spine02", 1.20, .28), ("spine01", 1.40, .10)):
            G[q] = M.Ry(yaw * b) @ _rz(roll * b + elo * .010 * h(0, .5)) @ _rx(keno * a + elo * .012 * h(2, .43))
        ylos = 1.40 * keno
        for q, a in (("neck01", .85), ("neck02", .55), ("neck03", .25), ("head", .02)):
            G[q] = _rz(elo * .012 * h(1, .6)) @ _rx(ylos * a + np.radians(3) + elo * .014 * h(3, .37))
        for p in "LR":
            for q in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
                G[f"{q}.{p}"] = G["spine01"].copy()
            for q in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot"):
                G[f"{q}.{p}"] = Rl.copy()
        self.G = G
        # juuren paikka lonkkien keskikohdasta
        kesk = (J("upperleg01.L") + J("upperleg01.R")) / 2 - J("root")
        self.L = H - np.einsum("nij,j->ni", Rl, kesk)
        # jalat: nilkka polkimesta, polvi eteen ja vähän ulos
        for p, sg, va in (("L", 1, 0.0), ("R", -1, np.pi)):
            A = m.nilkka(th + va) * [sg, 1, 1]
            Rf = _rx(m.nilkkakulma(th + va))
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], A, np.ones(n), np.tile([sg * .10, .15, 1.0], (n, 1)))
            self.G[f"foot.{p}"] = Rf
        self._kadet()
        # maailmaan: pyörän kallistus, nousukulma ja suunta kiertävät koko ryhmää kosketuspisteen ympäri
        self.B = M.Ry(self.suunta) @ _rx(-self.nousu) @ _rz(self.kallistus)
        for q in self.G:
            self.G[q] = self.B @ self.G[q]
        self.L = self.X + np.einsum("nij,nj->ni", self.B, self.L)

    # ----- kädet -----
    def _kadet(self):
        d = np.load(K.KEHO / "ote.npz")
        m, n = self.m, self.n
        # käden runko lepoasennossa: akseli ulospäin (peukalosta pikkusormeen), kämmenen normaali
        a0 = -d["akseli"] / np.linalg.norm(d["akseli"])                              # etusormi -> pikkusormi = kahvalla sisältä ulos
        k0 = d["kammen"] - a0 * (d["kammen"] @ a0)
        k0 /= np.linalg.norm(k0)
        A0 = np.stack([a0, k0, np.cross(a0, k0)], 1)
        self.sormet = {}
        for p, sg in (("L", 1), ("R", -1)):
            S = np.array([sg, 1, 1.0])
            a1 = m.kahva_a.copy()
            al = np.array([0, -np.cos(np.radians(m.kammenkulma)), np.sin(np.radians(m.kammenkulma))])     # kämmen lepää kahvan päällä
            k1 = al - a1 * (al @ a1)
            k1 /= np.linalg.norm(k1)
            A1 = np.stack([a1, k1, np.cross(a1, k1)], 1)
            Rk = A1 @ A0.T                                                          # vasen käsi: lepo -> kahvalla
            ra = m.kahva + Rk @ (d["ranne"] - d["keski"])                           # ranteen paikka kahvasta
            if sg < 0:
                X = np.diag([-1.0, 1, 1])
                Rk, ra = X @ Rk @ X, ra * S
            # ohjaus kiertää tankoa ohjausakselin ympäri
            Ro, Po = ohjauskierto(self.ohjaus)
            R = Ro @ Rk
            koh = Po + np.einsum("nij,nj->ni", Ro, np.broadcast_to(ra, (n, 3)) - Po)
            self._kaksi(f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}", [f"upperarm01.{p}", f"upperarm02.{p}"], [f"lowerarm01.{p}", f"lowerarm02.{p}"], [], koh, np.ones(n), np.tile([sg * .75, -.8, -.35], (n, 1)))
            self.G[f"wrist.{p}"] = R
            # kyynärvarren kierto (pronaatio): vain kierto varren oman akselin ympäri, joten ranne pysyy täsmälleen paikallaan
            v0 = self.luut[f"wrist.{p}"]["paa"] - self.luut[f"lowerarm01.{p}"]["paa"]
            v0 = v0 / np.linalg.norm(v0)
            tw = kiertyma(np.einsum("nji,njk->nik", self.G[f"lowerarm01.{p}"], R), v0)
            self.kiertymat = getattr(self, "kiertymat", {})
            self.kiertymat[p] = np.degrees(tw)
            self.G[f"lowerarm02.{p}"] = self.G[f"lowerarm01.{p}"] @ M.kierto_akselista(np.tile(v0, (n, 1)), tw * .6)
            for q, rv in zip(d["nimet"], d["rv"]):
                self.sormet[str(q)[:-1] + p] = rv * [1, sg, sg]
        self.tarkista()

    def tarkista(self):
        """Osuuko IK perille: suurin ero kahvassa ja polkimessa, mm; polvien ja kyynärpäiden kulmat."""
        P = self.P()
        d = np.load(K.KEHO / "ote.npz")
        m, out = self.m, {}
        for p, sg, va in (("L", 1, 0.0), ("R", -1, np.pi)):
            A = m.nilkka(self.kampi + va) * [sg, 1, 1]
            out[f"poljin_{p}"] = 1000 * np.linalg.norm(P[f"foot.{p}"] - A, axis=1).max()
            Ro, Po = ohjauskierto(self.ohjaus)
            X = np.diag([sg, 1.0, 1])
            kes = P[f"wrist.{p}"] + np.einsum("nij,j->ni", self.G[f"wrist.{p}"], X @ (d["keski"] - d["ranne"]))
            koh = Po + np.einsum("nij,nj->ni", Ro, np.broadcast_to(m.kahva * [sg, 1, 1], (self.n, 3)) - Po)
            out[f"kahva_{p}"] = 1000 * np.linalg.norm(kes - koh, axis=1).max()
            ku = lambda a, b, c: np.degrees(np.pi - np.arccos(np.clip(((P[a] - P[b]) * (P[c] - P[b])).sum(1) / np.linalg.norm(P[a] - P[b], axis=1) / np.linalg.norm(P[c] - P[b], axis=1), -1, 1)))
            q = ku(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}")
            out[f"polvi_{p}"] = (q.min(), q.max())
            q = ku(f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}")
            out[f"kyynar_{p}"] = (q.min(), q.max())
            v0 = self.luut[f"wrist.{p}"]["paa"] - self.luut[f"lowerarm01.{p}"]["paa"]
            v0 = v0 / np.linalg.norm(v0)
            va_ = P[f"wrist.{p}"] - P[f"lowerarm01.{p}"]
            va_ = va_ / np.linalg.norm(va_, axis=1, keepdims=True)
            out[f"ranteen taipuma_{p}"] = np.degrees(np.arccos(np.clip(((self.G[f"wrist.{p}"] @ v0) * va_).sum(1), -1, 1))).max()
            out[f"pronaatio_{p}"] = (self.kiertymat[p].min(), self.kiertymat[p].max())
        self.mittaus = out
        return out


def kiertyma(R, a):
    """Kierron R osuus akselin a ympäri, rad (swing-twist)."""
    w = 1 + np.trace(R, axis1=1, axis2=2)
    v = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1)
    return 2 * np.arctan2(v @ a, w)


# ohjausakseli: emäputki 68 astetta, kulkee etuhaarukan kautta
OHJ_A = np.array([0, np.sin(np.radians(68)), -np.cos(np.radians(68))])
OHJ_P = ETU + np.array([0, 0, -.055])                            # akselin piste (haarukan etujättö 55 mm)


def ohjauskierto(a):
    a = np.atleast_1d(np.asarray(a, float))
    return M.kierto_akselista(np.tile(OHJ_A, (len(a), 1)), a), OHJ_P


if __name__ == "__main__":
    v = K.lue_keho("aikuinen")["v"].astype(float)
    luut, _ = K.lue_luusto(v)
    m = Mitat(luut, .012)
    print("satula", np.round(m.satula, 3), "lonkka", np.round(m.lonkka, 3), "jalka", round(m.jalka, 3))
    t = np.arange(0, 4, 1 / 24)
    for st in (0, 1):
        e = Ajo(luut, t, t * 5, t * 5 * R_PYORA * VALITYS, np.zeros((len(t), 3)), 0.0, seisoo=st, ohjaus=.08 * np.sin(t * 3), mitat=m)
        print("seisoo" if st else "istuu", {k: (round(float(x), 2) if np.isscalar(x) else tuple(round(float(y)) for y in x)) for k, x in e.mittaus.items()})
        P = e.P()
        print("  hartia", np.round(P["upperarm01.L"][0], 3), "ranne", np.round(P["wrist.L"][0], 3), "pää", np.round(P["head"][0], 3), "polvi ylhäällä", np.round(P["lowerleg01.L"][np.argmin(np.abs(np.cos(t * 5) - 1))], 3))
