"""Askeleet, jotka kulkevat: jokaisella askeleella on paikka maassa ja hetki musiikissa. Jalka pysyy siinä, mihin se on astunut, keho kulkee jalkojen mukana, ja sama lista tekee jalanjäljet.

    A = askeleet(alku=(x, y), suunta=PI, asemat=[(x, y[, suunta]), ...], hetket=[...], eka="R")     # viimeinen asema kahdesti = jalat vierekkäin
    e = Askellus(o, h, maa, A)          # e.jaljet -> jaljet.Jaljet
Suunta kuten muualla: 0 = kohti pihaa (-y), PI = kohti ovea. Askeleen pituus lasketaan paikoista ja kirjoitetaan lokiin (ASKEL): sitä ei voi valita erikseen, joten matka ja askel täsmäävät aina."""
import math

import numpy as np

import keho as K
import liike as M

PI = math.pi
S_ = M.pehmea
MAAILMA = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)                      # keho -> maailma


def kehoon(x, y, z):
    return np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), -np.asarray(y, float)), -1)


def _ete(su):
    return np.array([math.sin(su), -math.cos(su)])


def _vas(su):
    """Hänen vasemmalle puolelleen maailman tasossa."""
    return np.array([math.cos(su), math.sin(su)])


def askeleet(alku, suunta, asemat, hetket, eka="R", leveys=.105, lepo=.17, auki=.10):
    """Askellista: {"alku": {L, R}, "askel": [(t, puoli, x, y, suunta), ...]}. asemat = vartalon kohta kunkin askeleen jälkeen."""
    alku = np.asarray(alku, float)
    p_ = lambda c, su, p, w: (*(np.asarray(c, float) + _vas(su) * (w / 2 if p == "L" else -w / 2)), su + (auki if p == "L" else -auki))
    ulos = {"alku": {p: p_(alku, suunta, p, lepo) for p in "LR"}, "askel": []}
    c0, su, p = alku, suunta, eka
    for k, (a, t) in enumerate(zip(asemat, hetket)):
        c = np.asarray(a[:2], float)
        d = c - c0
        if len(a) > 2:
            su = a[2]
        elif np.hypot(*d) > .05:
            s1 = math.atan2(d[0], -d[1])
            su = su + (s1 - su + PI) % (2 * PI) - PI
        yht = k + 1 == len(asemat) and np.hypot(*d) < .06 or k + 1 < len(asemat) and np.hypot(*d) < .06
        ulos["askel"].append((float(t), p, *p_(c, su, p, lepo if yht else leveys)))
        c0, p = c, "L" if p == "R" else "R"
    return ulos


def jatkuu(A, asemat, hetket, eka=None, **k):
    """Askellistalle jatkoa siitä, mihin hän jäi: seisoo välissä ja lähtee taas."""
    tila = dict(A["alku"])
    for _, p, x, y, r in A["askel"]:
        tila[p] = (x, y, r)
    c, su = (np.array(tila["L"][:2]) + np.array(tila["R"][:2])) / 2, (tila["L"][2] + tila["R"][2]) / 2
    eka = eka or ("L" if A["askel"] and A["askel"][-1][1] == "R" else "R")
    return {"alku": A["alku"], "askel": A["askel"] + askeleet(c, su, asemat, hetket, eka, **k)["askel"]}


def polku(pisteet, n):
    """n tasavälistä kohtaa murtoviivalla (pehmeät kulmat); viimeinen on päätepiste."""
    P = np.asarray(pisteet, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    u = np.linspace(0, L[-1], 240)
    Q = np.column_stack([M.gauss(np.interp(u, L, P[:, j]), 10) for j in (0, 1)])
    Q[0], Q[-1] = P[0], P[-1]
    v = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    return [(float(np.interp(s, v, Q[:, 0])), float(np.interp(s, v, Q[:, 1]))) for s in np.linspace(0, v[-1], n + 1)[1:]]


class Askellus(M.Esitys):
    HEILAHDUS = .60                                                                    # jalka on ilmassa enintään näin kauan

    def __init__(self, o, h, maa, A, kumara=.08, a=1.4, nop=.3, rauha=.7, siemen=3, kadet=1.0, nosto=.055, painuu=None):
        """maa(x, y) -> korkeus. painuu(x, y) -> kuinka syvälle kenkä painuu (m). kadet: käsien heilunnan määrä."""
        self.luut, self.t = h.luut, np.asarray(o.t, float)
        t, n = self.t, len(self.t)
        self.n, j = n, h.luut
        J = lambda q: np.asarray(j[q]["paa"], float)
        al, ask = A["alku"], sorted(A["askel"])
        kork = lambda x, y: float(np.asarray(maa(np.array([x]), np.array([y]))).ravel()[0]) - (float(painuu(x, y)) if painuu else 0.0)
        self.nilkka, self.pakia = J("foot.L")[1], J("toe2-1.L")[1]
        # --- ylävartalo: tallenteesta, samassa tahdissa kuin askeleet
        import harju  # noqa: F401  (samat apurit)
        nolla = type("M", (), dict(uppo=0.0, __call__=lambda q, x, y: 0 * np.asarray(x, float)))()
        import metsa as ME
        s = ME.seisoo(o, h, nolla, 0.0, (0, 0), a=a, nop=nop, rauha=rauha, syv=0.0).suorista(0.0, 3.0)
        ts = [q[0] for q in ask]
        W = np.zeros(n)
        if len(ts) >= 1:
            iskut = [ts[0] - 1.3, ts[0] - .65, *ts, ts[-1] + .7, ts[-1] + 1.4, ts[-1] + 2.1]
            eka = next(p for x, p in M.askeleet("104_02"))
            i0 = next(i for x, i, *_ in [M._askelikko("104_02", h.luut, 4)[0]])
            eka = M.askeleet("104_02")[i0][1]                                             # kumpi jalka osuu jakson alussa
            k_ = M.Kavely(h.luut, "104_02", iskut, t, 0.0, (0, 0), 4, 1.0, siemen, vasen_ensin=(ask[0][1] != eka), kumara=kumara)
            pit = [np.hypot(q[2] - r[2], q[3] - r[3]) for q, r in zip(ask, [al["R" if ask[0][1] == "L" else "L"], *ask[:-1]] if False else self._edelliset(al, ask))]
            for (tk, *_), L_, d in zip(ask, pit, self._heilahdukset(ask)):
                W = np.maximum(W, S_(t, tk - d - .25, tk - d + .15) * (1 - S_(t, tk + .15, tk + .60)) * min(1.0, .30 + .9 * L_ / 1.2))
        self.G = {}
        for l in s.G:
            if len(ts) >= 1 and l in k_.G:
                U, _, V = np.linalg.svd(s.G[l] * (1 - W)[:, None, None] + k_.G[l] * W[:, None, None])
                self.G[l] = U @ V
            else:
                self.G[l] = s.G[l].copy()
        # --- jalat: paikka ja asento joka ruudulle
        B, KU, SU, IL = {}, {}, {}, {}                                                   # IL = jalka ilmassa 0..1
        jalj = []
        for p in "LR":
            omat = [(-1e9, *al[p])] + [(q[0], *q[2:]) for q in ask if q[1] == p]
            muut = [q[0] for q in ask if q[1] != p]
            d_ = dict(zip([q[0] for q in ask], self._heilahdukset(ask)))
            X = np.empty((n, 3))
            ku, su, il = np.zeros(n), np.empty(n), np.zeros(n)
            x, y, r = omat[0][1:]
            X[:] = (x, y, kork(x, y))
            su[:] = r
            for (ta, xa, ya, ra), (tb, xb, yb, rb) in zip(omat[:-1], omat[1:]):
                d = d_[tb]
                za, zb = kork(xa, ya), kork(xb, yb)
                u = np.clip((t - (tb - d)) / d, 0, 1)
                m = t >= tb - d
                e_ = u ** 3 * (10 - 15 * u + 6 * u * u)                                      # jalka lähtee ja laskeutuu pysähtyneenä
                e_ = .85 * e_ + .15 * np.sin(u * PI / 2)
                yl = S_(u, 0, .55) if zb > za + .05 else S_(u, .50, 1.0) if zb < za - .05 else S_(u, .15, .9)      # portaalle noustaan ensin, alas laskeudutaan lopuksi
                pi_ = math.hypot(xb - xa, yb - ya)
                no = (nosto * min(1, .45 + pi_ / 1.1) + .035 * (abs(zb - za) > .05)) * np.sin(PI * u ** .85) ** 1.3
                zz = za + (zb - za) * yl + no
                X[m] = np.column_stack([xa + (xb - xa) * e_, ya + (yb - ya) * e_, zz])[m]
                ra2 = ra + (rb - ra + PI) % (2 * PI) - PI
                su[m] = (ra + (ra2 - ra) * S_(u, .05, .9))[m]
                iso = min(1.0, pi_ / 1.15) * (.35 if zb < za - .05 else 1.0) if zb < za + .05 else .85      # portaalle ponnistetaan päkiällä
                # kantapää nousee ennen irtoamista, varpaat ylös ennen osumaa
                ku = np.maximum(ku, 0) + 0
                ir = tb - d
                il = np.maximum(il, S_(t, ir - .02, ir + .3 * d) * (1 - S_(t, tb - .3 * d, tb)))
                ku += np.radians(46) * iso * S_(t, ir - .30 * min(1, d / .5), ir + .05) * (1 - S_(t, ir + .05, ir + d * .55))
                ku -= np.radians(17) * iso * S_(t, tb - d * .40, tb - .02) * (1 - S_(t, tb + .01, tb + .12))
                jalj.append((xa, ya, ra, ta, ir + .02, p))
            jalj.append((omat[-1][1], omat[-1][2], omat[-1][3], omat[-1][0], 1e9, p))
            B[p], KU[p], SU[p], IL[p] = X, ku, su, il
        self.jaljet = [(x, y, math.atan2(-math.cos(r - (.0)), math.sin(r)), ta, ti, p) for x, y, r, ta, ti, p in jalj]
        # --- lantio: jalkojen välissä, paino siirtyy tukijalan päälle
        tila = {p: np.array(al[p]) for p in "LR"}
        solmut = [(t[0] - 30, *(tila["L"][:2] + tila["R"][:2]) / 2, (tila["L"][2] + tila["R"][2]) / 2)]
        ed_t = None
        for (tk, p, x, y, r), d in zip(ask, self._heilahdukset(ask)):
            c = (tila["L"] + tila["R"]) / 2
            alku_ = tk - d
            if ed_t is None or alku_ - ed_t > .45:                                           # hän seisoi: paino lähtee liikkeelle juuri ennen jalkaa
                if ed_t is not None:
                    solmut.append((ed_t + .32, *c))
                solmut.append((alku_ - .12, *c))
            tila[p] = np.array([x, y, r])
            c = (tila["L"] + tila["R"]) / 2
            solmut.append((tk + .03, *c))
            ed_t = tk
        solmut.append(((ed_t if ed_t is not None else t[0]) + .40, *((tila["L"] + tila["R"]) / 2)))
        solmut.append((t[-1] + 40, *((tila["L"] + tila["R"]) / 2)))
        Q = np.array(solmut)
        Q = Q[np.r_[True, np.diff(Q[:, 0]) > 1e-3]]
        fps = 1 / np.median(np.diff(t))
        lx, ly, su = (M.gauss(M.pchip(Q[:, 0], Q[:, k], t), .075 * fps) for k in (1, 2, 3))
        for (tk, p, x, y, r), d in zip(ask, self._heilahdukset(ask)):                         # tukijalan puolelle
            u = np.clip((t - (tk - d - .10)) / (d + .20), 0, 1)
            v = _vas(r) * (-1 if p == "L" else 1) * .030 * (1 + .6 * (d > .5))
            lx, ly = lx + v[0] * np.sin(PI * u) ** 2, ly + v[1] * np.sin(PI * u) ** 2
        R = M.Ry(su)
        for l in self.G:
            self.G[l] = R @ self.G[l]
        # nilkan paikka: kanta nousee päkiän varassa, varpaat nousevat kannan varassa
        nil0, pak0 = J("foot.L") * [0, 1, 1], J("toe2-1.L") * [0, 1, 1]
        kes = (nil0 + pak0) / 2 * [0, 0, 1]                                                   # askelpaikka on jalan keskellä
        self.NIL = {}
        for p in "LR":
            Rj = M.Ry(SU[p])
            si = Rj @ np.array([1.0, 0, 0])
            Rk = M.kierto_akselista(si, KU[p]) @ Rj
            maa_ = kehoon(B[p][:, 0], B[p][:, 1], B[p][:, 2])
            piv = np.where((KU[p] > 0)[:, None], pak0 * [0, 0, 1], (nil0 * [0, 0, 1]) + [0, 0, -.045])      # kierto päkiän tai kannan ympäri
            pv = maa_ + np.einsum("nij,nj->ni", Rj, piv - kes)
            self.NIL[p] = pv + np.einsum("nij,nj->ni", Rk, nil0 - piv)
            self.G[f"foot.{p}"] = Rk
            for q in range(1, 6):                                                             # varpaat jäävät maahan, kun kanta nousee
                if f"toe{q}-1.{p}" in j:
                    self.G[f"toe{q}-1.{p}"] = M.kierto_akselista(si, KU[p] * np.where(KU[p] > 0, .30, 1.0)) @ Rj
        # lantion korkeus: niin ylhäällä kuin molemmat jalat ylettyvät
        self.L = np.column_stack([lx, 0 * lx, -ly])
        P = self.P()
        jal = {p: float(np.linalg.norm(J(f"lowerleg01.{p}") - J(f"upperleg01.{p}")) + np.linalg.norm(J(f"foot.{p}") - J(f"lowerleg01.{p}"))) for p in "LR"}
        for _ in range(2):
            P = self.P()
            yla = []
            for p in "LR":
                hip = P[f"upperleg01.{p}"]
                d2 = ((hip - self.NIL[p])[:, [0, 2]] ** 2).sum(1)
                yla.append(self.NIL[p][:, 1] + np.sqrt(np.clip((jal[p] * .9965) ** 2 - d2, .2, None)) - (hip[:, 1] - self.L[:, 1]) + .30 * IL[p])      # ilmassa oleva jalka ei vedä kehoa alas: juoksussa takajalka jää jälkeen
            y = np.minimum(*yla)
            if n > 6:                                                                     # nousu on pehmeä: keho lähtee ylös vasta, kun takajalka päästää, ja kiihtyy tasaisesti
                w = max(1, int(round(.15 * fps)))
                y = M.gauss(np.min([np.r_[np.full(max(0, -q), y[0]), y[max(0, q):n + min(0, q)], np.full(max(0, q), y[-1])] for q in range(-w, w + 1)], 0), .095 * fps)
            self.L[:, 1] = y - .004
        P = self.P()
        for p in "LR":                                                                    # ilmassa oleva jalka pysyy ulottuvilla
            hip = P[f"upperleg01.{p}"]
            v = self.NIL[p] - hip
            l = np.linalg.norm(v, axis=1)
            k = np.minimum(1, jal[p] * .992 / l)
            self.NIL[p] = np.where((IL[p] > 0)[:, None], hip + v * k[:, None], self.NIL[p])
        for p in "LR":
            koh = self.NIL[p]
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], koh, np.ones(n), M.Ry(SU[p] * .6 + su * .4) @ np.array([0, 0, 1.0]), tasan=True)
        # kädet heiluvat vastakkaisen jalan mukaan, sen verran kuin askel on pitkä
        F = np.column_stack([np.sin(su), 0 * su, np.cos(su)])
        ero = M.gauss(((self.NIL["R"] - self.NIL["L"]) * F).sum(1), .06 * fps)
        nouse = sum(np.exp(-((t - tk + .12) / .22) ** 2) * (1 if p == "R" else -1) * .10 for tk, p, *_ in ask)      # lyhyessäkin askeleessa ja rapulla vastakkainen käsi liikahtaa
        self.rennot(su, {"L": kadet * (.52 * ero + nouse), "R": -kadet * (.52 * ero + nouse)})
        P = self.P()
        ohi = max(np.linalg.norm(P[f"foot.{p}"] - self.NIL[p], axis=1).max() for p in "LR") * 1000
        nak = [i for i, q in enumerate(ask) if t[0] - .3 < q[0] < t[-1] + .3]
        if nak:
            vapaat = [np.hypot(a_[2] - b_[2], a_[3] - b_[3]) / 1 for a_, b_ in zip(ask, self._muu(al, ask))]
            M.VIESTIT.append("ASKEL pituudet " + " ".join(f"{100 * vapaat[i]:.0f}" for i in nak) + f" cm, jalka ohi paikastaan enintään {ohi:.0f} mm, vauhti enintään {np.hypot(np.gradient(lx), np.gradient(ly)).max() * fps:.2f} m/s")
        self.suunta, self.xy = su, np.column_stack([lx, ly])

    @staticmethod
    def _heilahdukset(ask):
        t = [q[0] for q in ask]
        k = lambda d: min(Askellus.HEILAHDUS, .74 * d) if d > .42 else min(.31, 1.35 * d)       # juoksussa jalka irtoaa ennen kuin toinen osuu
        return [k(b - a) if a is not None else Askellus.HEILAHDUS for a, b in zip([None, *t[:-1]], t)]

    @staticmethod
    def _edelliset(al, ask):
        """Saman jalan edellinen paikka joka askeleelle (jalan oma matka)."""
        ed, ulos = {p: (0, p, *al[p]) for p in "LR"}, []
        for q in ask:
            ulos.append(ed[q[1]])
            ed[q[1]] = q
        return ulos

    @staticmethod
    def _muu(al, ask):
        """Toisen jalan paikka askeleen hetkellä: askelen pituus."""
        ed, ulos = {p: (0, p, *al[p]) for p in "LR"}, []
        for q in ask:
            ulos.append(ed["L" if q[1] == "R" else "R"])
            ed[q[1]] = q
        return ulos
