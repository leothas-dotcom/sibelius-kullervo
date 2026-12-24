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
        self.painajat, self.vanhat = [], []
        self._alusta()
        o.joka(self.paivita)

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
        self.ob.data.vertices.foreach_set("co", self.co.ravel())
        self.ob.data.update()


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
    return lambda i: ulos[min(max(i, 0), n - 1)]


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
            z = float(to.maa(*q["X"][min(i, len(q["X"]) - 1)]))
            for r in ryh:
                c = w[r]
                if c[:, 2].min() < z - .01:
                    m = c.mean(0)
                    out.append((m[0], m[1], c[:, 2].min(), .085, .070, q["A"][min(i, len(q["A"]) - 1)]))
        return out
    return fn


def kahlaa(o, h, maa, askeleet, suunta, paikka, syv=.25, liike="104_02", askelia=4, pituus=.80, kumara=.22, tyo=1.35, siemen=3):
    """Raskas kävely hangessa. Kanta osuu pohjaan annetuilla hetkillä, jalka nostetaan reiästä pinnan yli, hartiat ja lantio heiluvat työn mukana."""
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
        koh = P[f"foot.{q}"] + np.array([0, 1.0, 0]) * ((syv + .07) * nosto[q])[:, None] - ete[None] * (.05 * nosto[q])[:, None]
        e._kaksi(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", [f"upperleg01.{q}", f"upperleg02.{q}"], [f"lowerleg01.{q}", f"lowerleg02.{q}"], [], koh, np.ones(n), np.tile(ete, (n, 1)))
    # kädet tasapainona: vähän irti kyljistä
    for q, sg in (("L", 1), ("R", -1)):
        e.kaanna({f"upperarm01.{q}": 1, f"upperarm02.{q}": 1, f"lowerarm01.{q}": .6, f"lowerarm02.{q}": .6, f"wrist.{q}": .5}, M.kierto_akselista(np.tile(ete, (n, 1)), sg * (.13 + .10 * M.gauss(nosto["R" if q == "L" else "L"], 3)) * tyo))
    e.nosto, e.syv = nosto, syv
    # aiemmat askeleet: jälki tulee kuvaan jostakin
    as_ = np.linalg.norm(e.L[-1, [0, 2]] - e.L[0, [0, 2]]) / max(1, sum(o.t0 <= q <= o.t1 for q in b))
    e.askel = float(np.clip(as_, .25, 1.4))
    return e


def polku_takana(e, suunta, syv=.25, n=16, leveys=.11):
    """Jäljet, jotka hän on jo tehnyt ennen otosta."""
    P = e.P()
    ete = M.Ry(np.array(suunta)) @ np.array([0, 0, 1.0])
    out = []
    for q in "LR":
        a = P[f"foot.{q}"][0]
        for k in range(1, n):
            p = a - ete * 2 * e.askel * k
            out.append((p[0] + .03 * math.sin(k * 5.1), -p[2] + .04 * math.cos(k * 3.7), p[1] - .085, .19, leveys, suunta + .1 * math.sin(k * 2.3)))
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
        lo.isku(t, (p[0], -p[2], z + .02), (0, 0, 1), int(60 * voima), 1.1 * voima, .009, .9, lattia=z - .02, ala=.16)
    lo.valmis()
    o.joka(lambda t, i: lo.paivita(t))
    if H_:
        ME.Pilvet(o, H_, tiheys=1.3, vokseli=.05, pyorre=.06, vajoaa=.35)
