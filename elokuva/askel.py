"""Askeleet, jotka kulkevat: jokaisella askeleella on paikka maassa ja hetki musiikissa. Jalka pysyy siinä, mihin se on astunut, keho kulkee jalkojen päällä heilurina, ja sama lista tekee jalanjäljet.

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


VALI = .165                                                                            # nilkkojen vähin väli, kun jalat ovat vierekkäin


def askeleet(alku, suunta, asemat, hetket, eka="R", leveys=.105, lepo=.17, auki=.10):
    """Askellista: {"alku": {L, R}, "askel": [(t, puoli, x, y, suunta), ...]}. asemat = vartalon kohta kunkin askeleen jälkeen."""
    alku = np.asarray(alku, float)
    p_ = lambda c, su, p, w: (*(np.asarray(c, float) + _vas(su) * (w / 2 if p == "L" else -w / 2)), su + (auki if p == "L" else -auki))
    ulos = {"alku": {p: p_(alku, suunta, p, lepo) for p in "LR"}, "askel": []}
    c0, su, p, jalka = alku, suunta, eka, dict(ulos["alku"])
    for k, (a, t) in enumerate(zip(asemat, hetket)):
        c = np.asarray(a[:2], float)
        d = c - c0
        if len(a) > 2:
            su = a[2]
        elif np.hypot(*d) > .05:
            s1 = math.atan2(d[0], -d[1])
            su = su + (s1 - su + PI) % (2 * PI) - PI
        yht = k + 1 == len(asemat) and np.hypot(*d) < .06 or k + 1 < len(asemat) and np.hypot(*d) < .06
        x, y, r = p_(c, su, p, lepo if yht else leveys)
        m = jalka["R" if p == "L" else "L"]                                                # jalka ei astu toisen päälle, vaan omalle puolelleen
        e_, v_ = np.array([x - m[0], y - m[1]]), _vas((r + m[2]) / 2) * (1 if p == "L" else -1)
        la, pit = float(e_ @ v_), float(e_ @ np.array([v_[1], -v_[0]]))
        siirto = max(0.0, math.sqrt(max(0.0, VALI ** 2 - pit ** 2)) - la)
        jalka[p] = (x + v_[0] * siirto, y + v_[1] * siirto, r)
        ulos["askel"].append((float(t), p, *jalka[p]))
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


# Jalan oma liike heilahduksen aikana (0 = varpaat irti, 1 = kanta maahan), mitattu tallenteista 104_02 (heilahdus) ja 91_10 (kannan nousu hitaassa kävelyssä) askelten mediaanina: polvi, nilkka ja kantaisku tulevat näistä.
_W = np.array([-.55, -.4, -.3, -.2, -.1, 0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.1, 1.2, 1.3])
_KANTA = np.radians([0, 6, 12, 20, 30, 42, 52, 55, 51, 43, 31, 16, 1, -11, -19, -20, -12, -4, 0])      # + = kanta ylhäällä, - = varpaat ylhäällä
_VAPAA = np.array([0, 0, 0, 0, 0, 0, .040, .075, .088, .085, .064, .040, .024, .013, .005, 0, 0, 0, 0])      # pohjan alin kohta irti maasta, m
_MATKA = np.array([0, 0, 0, 0, 0, 0, .015, .08, .185, .31, .44, .585, .735, .87, .965, 1, 1, 1, 1])
TC = .31                                                                                # kehon oma heiluriaika: sqrt(lantion korkeus / g)


def kaannos(paikka, suunta0, suunta1, t0, kesto=1.15, eka=None):
    """Kääntyminen paikallaan pienin askelin: askellista, enintään 60 astetta jalkaa kohti. Sisäjalka avaa ensin. Lisätään listaan jatka(A, kaannos(...)); katse, pää ja hartiat lähtevät itse ennen jalkoja (Askellus)."""
    d = suunta1 - suunta0
    k = max(2, int(math.ceil(abs(d) / math.radians(50))))
    eka = eka or ("L" if d > 0 else "R")
    het = t0 + .30 + (kesto - .30) * np.arange(k + 1) / k
    return askeleet(paikka, suunta0, [(*paikka, suunta0 + d * (j + 1) / k) for j in range(k)] + [(*paikka, suunta1)], het, eka, leveys=.15)


def jatka(A, B):
    """Kaksi askellistaa peräkkäin: B alkaa siitä, mihin A jäi."""
    return {"alku": A["alku"], "askel": A["askel"] + B["askel"]}


class Askellus(M.Esitys):
    HEILAHDUS = .60                                                                    # jalka on ilmassa enintään näin kauan
    TALLENNE = "91_10"                                                                 # hidas kävely: lantion ja hartioiden vastakierto

    def __init__(self, o, h, maa, A, kumara=.08, a=1.4, nop=.3, rauha=.7, siemen=3, kadet=1.0, nosto=.055, painuu=None, raskas=1.0):
        """maa(x, y) -> korkeus. painuu(x, y) -> kuinka syvälle kenkä painuu (m). kadet: käsien heilunnan määrä. nosto: .055 = tallenteen mukaan, enemmän = jalka nousee korkeammalle.
        raskas: 1 = polvi joustaa painon alla, 0 = kevyt. Jalat tulevat askellistasta ja tallenteen heilahduksesta, lantio heilurista (paino on aina tukijalalla), ylävartalo tallenteesta."""
        self.luut, self.t = h.luut, np.asarray(o.t, float)
        t, n = self.t, len(self.t)
        self.n, j = n, h.luut
        fps = 1 / np.median(np.diff(t)) if n > 1 else 24.0
        J = lambda q: np.asarray(j[q]["paa"], float)
        al, ask = A["alku"], sorted(A["askel"])
        kork = lambda x, y: float(np.asarray(maa(np.array([x]), np.array([y]))).ravel()[0]) - (float(painuu(x, y)) if painuu else 0.0)
        for i, (tk, p, x, y, r) in enumerate(ask):                                         # rappua alas: kanta jää irti ylemmän askelman reunasta
            z0, e_ = kork(x, y), _ete(r)
            if kork(x - .17 * e_[0], y - .17 * e_[1]) > z0 + .05:
                ask[i] = (tk, p, x + .03 * e_[0], y + .03 * e_[1], r)
        hei, ts = self._heilahdukset(ask), [q[0] for q in ask]
        lumi = lambda x, y: float(np.asarray(maa.painuma(np.array([x]), np.array([y]))).ravel()[0]) if hasattr(maa, "painuma") else (float(painuu(x, y)) if painuu else 0.0)
        self.nilkka, self.pakia = J("foot.L")[1], J("toe2-1.L")[1]
        # --- ylävartalo: seisova tallenne, ja kävelevä tallenne samassa tahdissa kuin askeleet
        s = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * nop)], t, rauha=rauha).suorista(0.0, 2.5)
        W = np.zeros(n)
        if ts:
            eka = M.askeleet(self.TALLENNE)[M._askelikko(self.TALLENNE, h.luut, 4)[0][1]][1]       # kumpi jalka osuu jakson alussa
            iskut = [ts[0]]                                                               # sama jalka kahdesti = väliin jää tallenteen askel, muuten puolet vaihtuisivat
            for q, r in zip(ask[:-1], ask[1:]):
                iskut += ([(q[0] + r[0]) / 2] if q[1] == r[1] else []) + [r[0]]
            iskut = [ts[0] - 1.6, ts[0] - .8, *iskut, *(ts[-1] + .8 * np.arange(1, 4))]
            k_ = M.Kavely(h.luut, self.TALLENNE, iskut, t, 0.0, (0, 0), 4, 1.0, siemen, vasen_ensin=(ask[0][1] != eka), kumara=kumara + .08)      # hitaan tallenteen kävelijä on pystympi kuin hän
            pit = [np.hypot(q[2] - r[2], q[3] - r[3]) for q, r in zip(ask, self._edelliset(al, ask))]
            for tk, L_, d in zip(ts, pit, hei):
                W = np.maximum(W, S_(t, tk - d - .30, tk - .3 * d) * (1 - S_(t, tk + .10, tk + .75)) * min(1.0, .25 + .85 * L_))
        self.G = {}
        for l in s.G:
            if ts and l in k_.G:
                U, _, V = np.linalg.svd(s.G[l] * (1 - W)[:, None, None] + k_.G[l] * W[:, None, None])
                self.G[l] = U @ V
            else:
                self.G[l] = s.G[l].copy()
        # --- jalat: jalkaterän paikka, kulma ja irti olo joka ruudulle
        nil0, pak0 = J("foot.L") * [0, 1, 1], J("toe2-1.L") * [0, 1, 1]
        kes = (nil0 + pak0) / 2 * [0, 0, 1]                                                   # askelpaikka on jalan keskellä
        pk, kn = pak0, nil0 * [0, 0, 1] + [0, 0, -.045]                           # kierto päkiänivelen tai kannan ympäri

        def nilkaksi(X, su_, ku_):
            """Nilkka, kun jalkaterä on paikassa X ja kiertynyt ku_ verran päkiän (+) tai kannan (-) varassa."""
            Rj = M.Ry(su_)
            Rk = M.kierto_akselista(Rj @ np.array([1.0, 0, 0]), ku_) @ Rj
            piv = np.where((ku_ > 0)[:, None], pk, kn)
            return kehoon(*np.asarray(X, float).T) + np.einsum("nij,nj->ni", Rj, piv - kes) + np.einsum("nij,nj->ni", Rk, nil0 - piv)

        tila = {p: np.array(al[p], float) for p in "LR"}
        muu = []                                                                           # tukijalka kunkin askeleen aikana
        for q in ask:
            muu.append(tila["L" if q[1] == "R" else "R"].copy())
            tila[q[1]] = np.array(q[2:], float)

        KU, SU, IL, NIL, jalj, rappu = {}, {}, {}, {}, [], np.zeros(n)
        for p in "LR":
            omat = [(-1e9, *al[p], 0, None, 0)]                                              # viimeinen = kuinka monta heilahdusta ennen osumaa kanta alkaa nousta: rapulle ponnistetaan pitempään
            for q, d, m in zip(ask, hei, muu):
                if q[1] == p:
                    omat.append((q[0], *q[2:], d, m, 1 + .55 / (.60 if kork(*q[2:4]) > kork(*omat[-1][1:3]) + .05 else 1)))
            x, y, r = omat[0][1:4]
            X = np.tile([x, y, kork(x, y)], (n, 1))
            ku, su, il = np.zeros(n), np.full(n, float(r)), np.zeros(n)
            ni = nilkaksi(X, su, ku)
            for k, ((ta, xa, ya, ra, *_), (tb, xb, yb, rb, d, tuki, en)) in enumerate(zip(omat[:-1], omat[1:])):
                za, zb = kork(xa, ya), kork(xb, yb)
                ra2 = ra + (rb - ra + PI) % (2 * PI) - PI
                w = (t - tb) / d + 1                                                            # 0 = irti, 1 = kanta osuu
                seur = omat[k + 2][0] - omat[k + 2][4] * omat[k + 2][6] if k + 2 < len(omat) else 1e9         # seuraava kannan nousu
                m = (t >= max(tb - en * d, ta)) & (t < max(seur, tb))
                pi_, dz = math.hypot(xb - xa, yb - ya), zb - za
                ylos, alas = dz > .05, dz < -.05
                isku_ = 0.0 if ylos else min(1.0, max(0.0, (pi_ - .22) / .75))                     # lyhyt askel laskeutuu koko pohjalle
                poik = min(1.0, .42 + .62 * pi_)
                kk = np.interp(np.where(w < 0, w * .55 / (en - 1), w), _W, _KANTA)
                kk = np.where(kk > 0, kk * (poik if not (ylos or alas) else .95 if ylos else .55), kk * (isku_ if not alas else 0))
                if alas:                                                                        # rappua alas: päkiä edellä
                    kk = kk + math.radians(20) * S_(w, .55, .90) * (1 - S_(w, 1.0, 1.35))
                e_ = np.interp(w, _W, _MATKA)
                if ylos:                                                                       # ensin ylös, sitten eteen; portaan reuna jää varpaiden alle
                    e_, yl = S_(w, .22, .97), S_(w, .0, .58)
                elif alas:                                                                     # ensin eteen reunan yli, sitten alas
                    e_, yl = S_(w, .0, .64), S_(w, .50, 1.0)
                else:
                    yl = np.interp(w, _W, _MATKA)
                su_ = ra + (ra2 - ra) * S_(w, .05, .92)
                hanki = max(lumi(xa, ya), .6 * lumi(xb, yb))
                nou = np.interp(w, _W, _VAPAA) * (.3 if ylos else .5 if alas else min(1.0, .50 + .5 * pi_)) + (nosto - .055 + .9 * hanki + (.045 if ylos else .0)) * np.sin(PI * np.clip(w, 0, 1)) ** .8
                a_, b_ = np.array([xa, ya]), np.array([xb, yb])
                rata = a_ + (b_ - a_) * e_[:, None]
                if tuki is not None:                                           # jalka kiertää tukijalan, ei kulje sen läpi
                    f = (b_ - a_) / max(pi_, 1e-6)
                    c_ = tuki[:2] - a_
                    u_ = float(np.clip(c_ @ f, 0, pi_)) if pi_ > .03 else 0.0
                    v_ = a_ + f * u_ - tuki[:2]
                    vali, oma = float(np.hypot(*v_)), _vas(ra) * (1 if p == "L" else -1)
                    if vali < .155 and .02 < u_ < pi_ - .02:
                        si_ = np.array([-f[1], f[0]])
                        si_ = si_ * (np.sign(si_ @ (v_ if vali > .03 else oma)) or 1)
                        rata = rata + si_ * (.155 - vali) * (np.sin(PI * np.clip(w, 0, 1)) ** 2)[:, None]
                Xa, Xb = np.tile([xa, ya, za], (n, 1)), np.tile([xb, yb, zb], (n, 1))
                Na, Nb = nilkaksi(Xa, su_, kk), nilkaksi(Xb, su_, kk)
                N_ = Na + (Nb - Na) * e_[:, None]
                kaar = rata - (a_ + (b_ - a_) * e_[:, None])
                N_ = N_ + np.column_stack([kaar[:, 0], (yl - e_) * dz + nou, -kaar[:, 1]])
                if ylos or alas:
                    rappu = np.maximum(rappu, S_(t, tb - d - .5, tb - d) * (1 - S_(t, tb + .4, tb + .9)))
                ilm = (w > 0) & (w < 1)
                ni, ku, su = np.where(m[:, None], N_, ni), np.where(m, kk, ku), np.where(m, su_, su)
                il = np.where(m, S_(w, -.05, .22) * (1 - S_(w, .72, 1.0)) * ilm, il)
                jalj.append((xa, ya, ra, ta, tb - d + .02, p))
            jalj.append((*omat[-1][1:4], omat[-1][0], 1e9, p))
            KU[p], SU[p], IL[p], NIL[p] = ku, su, il, ni
        self.jaljet = [(x, y, math.atan2(-math.cos(r), math.sin(r)), ta, ti, p) for x, y, r, ta, ti, p in jalj]
        # --- suunta: jalkojen keskiarvo; hartiat ja pää katsovat edellä, joten käännös alkaa päästä ja päättyy jalkoihin
        tt = np.arange(t[0] - 3.5, t[-1] + 3.5, 1 / 96)
        su, hart, paa = self._suunnat(al, ask, hei, tt, t)
        # --- lantio: heiluri, jonka tukipiste on se jalka, jolla paino on. Paino siirtyy tukijalalle ennen kuin toinen irtoaa
        lx, ly = self._heiluri(al, ask, hei, tt, t, siemen)
        R = M.Ry(su)
        for l in self.G:
            self.G[l] = R @ self.G[l]
        Y_ = np.tile([0, 1.0, 0], (n, 1))
        self.kaanna({"spine04": .2, "spine03": .45, "spine02": .75, "spine01": 1, **{f"{l}.{p}": 1 for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist") for p in "LR"}, "neck01": 1, "neck02": 1, "neck03": 1, "head": 1}, M.kierto_akselista(Y_, hart - su))
        self.kaanna({"neck01": .2, "neck02": .45, "neck03": .7, "head": 1}, M.kierto_akselista(Y_, paa - hart))
        self._hengita(1 - .6 * W)
        # --- lantion korkeus: polvi joustaa painon alla; kumpikaan maassa oleva jalka ei veny yli mittansa
        F = np.column_stack([np.sin(su), 0 * su, np.cos(su)])
        self.L = np.column_stack([lx, 0 * lx, -ly]) - .045 * F      # lantio on jalkaterän keskikohtaa taempana, nilkan etupuolella (mitattu tallenteista)
        jal = {p: float(np.linalg.norm(J(f"lowerleg01.{p}") - J(f"upperleg01.{p}")) + np.linalg.norm(J(f"foot.{p}") - J(f"lowerleg01.{p}"))) for p in "LR"}
        suht = .9955 - .011 * raskas * W
        P = self.P()
        lonk = {p: P[f"upperleg01.{p}"] - self.L * [0, 1, 0] for p in "LR"}                   # lonkat, kun lantio on korkeudella 0

        def ylin(p, N_, ku):
            """Kuinka korkealla lantio voi olla, jotta jalka p ylettyy nilkkaan N_: tukijalka joustaa, takajalka ojentuu."""
            d2 = ((lonk[p] - N_)[:, [0, 2]] ** 2).sum(1)
            return N_[:, 1] + np.sqrt(np.clip((jal[p] * (suht + (.997 - suht) * np.clip(ku / .25, 0, 1))) ** 2 - d2, .04, None)) - lonk[p][:, 1]

        def pehmea_(y):                                                                   # nousu on pehmeä: keho lähtee ylös vasta, kun takajalka päästää
            if n < 7:
                return y
            ulos = []
            for w, sg in ((.06, .07), (.10, .13)):
                w = max(1, int(round(w * fps)))
                ulos.append(M.gauss(np.min([np.r_[np.full(max(0, -q), y[0]), y[max(0, q):n + min(0, q)], np.full(max(0, q), y[-1])] for q in range(-w, w + 1)], 0), sg * fps))
            return ulos[0] * (1 - rappu) + ulos[1] * rappu
        for p in "LR":
            Rj = M.Ry(SU[p])
            si = Rj @ np.array([1.0, 0, 0])
            self.G[f"foot.{p}"] = M.kierto_akselista(si, KU[p]) @ Rj
            for q in range(1, 6):                                                             # varpaat jäävät maahan, kun kanta nousee, ja seuraavat jalkaa ilmassa
                if f"toe{q}-1.{p}" in j:
                    self.G[f"toe{q}-1.{p}"] = M.kierto_akselista(si, KU[p] * np.where(KU[p] > 0, .75 * IL[p], 1.0)) @ Rj
        self.NIL = NIL
        y = pehmea_(np.minimum(*[ylin(p, NIL[p], KU[p]) + .30 * IL[p] for p in "LR"]))
        self.L[:, 1] = y
        P = self.P()
        for p in "LR":                                                                    # ilmassa oleva jalka pysyy ulottuvilla
            hip = P[f"upperleg01.{p}"]
            v = self.NIL[p] - hip
            k = np.minimum(1, jal[p] * .994 / np.linalg.norm(v, axis=1))
            self.NIL[p] = np.where(((IL[p] > 0) | (KU[p] > .3))[:, None], hip + v * k[:, None], self.NIL[p])
            napa = M.Ry(SU[p] * .6 + su * .4 + (.10 + .16 * IL[p]) * (1 if p == "L" else -1)) @ np.array([0, 0, 1.0])      # polvi vähän ulospäin: ohittaa toisen polven, ei kulje sen läpi
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], self.NIL[p], np.ones(n), napa, tasan=True)
        # --- raput ylös ja juoksu: vartalo nojaa eteen
        if n > 6:
            nop_ = M.gauss(np.hypot(np.gradient(lx), np.gradient(ly)), .20 * fps) * fps
            noja = np.clip(.40 * M.gauss(np.gradient(self.L[:, 1]), .22 * fps) * fps, -.02, .13) * rappu + .14 * np.clip(nop_ - 1.2, 0, 1)
            self.kaanna({"spine05": .25, "spine04": .45, "spine03": .65, "spine02": .85, "spine01": 1, "neck01": .9, "neck02": .75, "neck03": .6, "head": .45, **{f"{l}.{p}": 1 for l in ("clavicle", "shoulder01") for p in "LR"}}, M.kierto_akselista(M.Ry(hart) @ np.array([1.0, 0, 0]), noja))
        # --- kädet heiluvat vastakkaisen jalan mukaan, sen verran kuin askel on pitkä
        ero = M.gauss(((self.NIL["R"] - self.NIL["L"]) * F).sum(1), .09 * fps)
        nouse = sum(np.exp(-((t - tk + .12) / .26) ** 2) * (1 if p == "R" else -1) * .06 for tk, p, *_ in ask)      # lyhyessäkin askeleessa ja rapulla vastakkainen käsi liikahtaa
        self.rennot(hart, {"L": kadet * (.42 * ero + nouse), "R": -kadet * (.42 * ero + nouse)})
        P = self.P()
        ohi = max(np.where(IL[p] > 0, 0, np.linalg.norm(P[f"foot.{p}"] - self.NIL[p], axis=1)).max() for p in "LR") * 1000
        nak = [i for i, q in enumerate(ask) if t[0] - .3 < q[0] < t[-1] + .3]
        if nak:
            vapaat = [np.hypot(a_[2] - b_[2], a_[3] - b_[3]) for a_, b_ in zip(ask, self._muu(al, ask))]
            M.VIESTIT.append("ASKEL pituudet " + " ".join(f"{100 * vapaat[i]:.0f}" for i in nak) + f" cm, jalka ohi paikastaan enintään {ohi:.0f} mm, vauhti enintään {np.hypot(np.gradient(lx), np.gradient(ly)).max() * fps:.2f} m/s")
        self.suunta, self.xy = su, np.column_stack([lx, ly])

    @staticmethod
    def _suunnat(al, ask, hei, tt, t):
        """Lantion, hartioiden ja pään suunta (n,) jalkojen suunnista."""
        Q = {}
        for p in "LR":
            r = np.full(len(tt), float(al[p][2]))
            nyt = float(al[p][2])
            for (tk, q, _, _, rk), d in zip(ask, hei):
                if q == p:
                    uus = nyt + (rk - nyt + PI) % (2 * PI) - PI
                    r, nyt = r + (uus - nyt) * S_(tt, tk - d, tk), uus
            Q[p] = r
        ka = (Q["L"] + Q["R"]) / 2
        ota = lambda e, s: np.interp(t + e, tt, M.gauss(ka, s * 96))
        su = ota(.05, .13)
        hart = su + np.radians(32) * np.tanh((ota(.22, .15) - su) / np.radians(32))
        return su, hart, hart + np.radians(48) * np.tanh((ota(.50, .15) - hart) / np.radians(48))

    @staticmethod
    def _heiluri(al, ask, hei, tt, t, siemen):
        """Lantion rata (x, y). Tukipiste kulkee kannalta päkiälle ja vaihtaa jalkaa kaksoistuen aikana; keho on sen päällä kuin heiluri, joten lähtö, pysähdys ja sivusiirto syntyvät itsestään."""
        jalka = {p: np.tile(np.array(al[p][:2], float), (len(tt), 1)) for p in "LR"}
        for (tk, p, x, y, r), d in zip(ask, hei):
            m = tt >= tk - d * .5                                                            # ilmassa jalalla ei ole painoa: hetki on sama kuin mikä tahansa heilahduksen kohta
            jalka[p][m] = (x, y)
        va = M.painonvaihto(tt, siemen)
        K_ = [(-1e9, None)]                                                                   # (hetki, paino vasemmalla); None = seisoo, paino vaihtuu hitaasti jalalta toiselle
        for k, ((tk, p, *_), d) in enumerate(zip(ask, hei)):
            ed = ask[k - 1][0] if k else -1e9
            tuki = 0.0 if p == "L" else 1.0
            if tk - d - ed > 1.1:
                K_ += [(ed + .55, None)] if k else []
                K_ += [(tk - d - .50, None)]
            K_ += [(max(tk - d, ed + .02), tuki), (tk, tuki)]
        if ask:
            K_ += [(ask[-1][0] + .60, None)]
        seis = .5 + .17 * va
        W, h = np.empty(len(tt)), [q[0] for q in K_]
        i = np.clip(np.searchsorted(h, tt, "right") - 1, 0, len(K_) - 1)
        for q in np.unique(i):
            m = i == q
            a_ = seis[m] if K_[q][1] is None else K_[q][1]
            if q + 1 < len(K_):
                b_ = seis[m] if K_[q + 1][1] is None else K_[q + 1][1]
                u = S_(tt[m], h[q], max(h[q + 1], h[q] + .01)) if h[q] > -1e8 else 0.0
                W[m] = a_ * (1 - u) + b_ * u
            else:
                W[m] = a_
        Z = jalka["L"] * W[:, None] + jalka["R"] * (1 - W)[:, None]
        for (tk, p, x, y, r), d, (_, _, xe, ye, _) in zip(ask, hei, Askellus._edelliset(al, ask)):      # heilahduksen aikana paino rullaa kannalta päkiälle
            pit = min(1.0, math.hypot(x - xe, y - ye) / .9)
            u = np.clip((tt - tk + d) / d, 0, 1)
            m = (tt > tk - d - .12) & (tt < tk + .12)
            f = np.array([x - xe, y - ye]) / max(math.hypot(x - xe, y - ye), 1e-6)
            rul = .075 * pit * np.where(m, 2 * u - 1, 0) * S_(tt, tk - d - .12, tk - d) * (1 - S_(tt, tk, tk + .12))
            Z = Z + rul[:, None] * f
        k = np.arange(-int(5 * TC * 96), int(5 * TC * 96) + 1) / 96
        ker = np.exp(-np.abs(k) / TC)
        ker /= ker.sum()
        r_ = len(k) // 2
        C_ = np.column_stack([np.convolve(np.r_[np.full(r_, Z[0, q]), Z[:, q], np.full(r_, Z[-1, q])], ker, "valid") for q in (0, 1)])
        return tuple(np.interp(t, tt, M.gauss(C_[:, q], 4)) for q in (0, 1))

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
