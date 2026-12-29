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


KAANNOKSET = {"91_10": (12.95, 14.95), "91_35": (12.25, 13.75)}                           # oikean ihmisen puoli kierrosta vasemmalle: seisoo, katse ja pää edellä, vartalo perässä, kääntyy tukijalan päkiällä ja tuo toisen jalan yhdellä askeleella viereen


class Tallenne(M.Esitys):
    """Mikä tahansa pätkä oikeaa liiketallennetta kohtaukseen sellaisenaan: kävely, pysähdys, kääntyminen ja lähtö tulevat samasta ihmisestä eikä niitä koota paloista.
    kartta = [(musiikin hetki, tallenteen hetki), ...]: kohdat, joiden pitää osua yhteen. Väli 1:1 on tallenteen oma vauhti; seisoessa aikaa saa venyttää (hän hengittää ja paino vaihtuu), liikkeessä pidetään 0,8-1,1.
    kohta = tallenteen hetki, jolloin hän on paikassa (maailman x, y) ja kulkee tai katsoo suuntaan (0 = -y).
    Hyviä pätkiä (CMU): 91_10: 0-2,8 seisoo, 3-12,4 hidas väsynyt kävely (0,55 m/s), 12,5-14,9 puoli kierrosta vasemmalle, 15,2-16,2 seisoo, 16,4-24 kävelee pois · 15_02: 0,5-3,3 kävelee ja nousee kaksi 20 cm:n askelmaa (paluu alas on TAKAPERIN, ei käy) · 91_35: reippaampi kävely (0,9 m/s), kääntyy 12,3-13,7."""
    def __init__(self, o, h, maa, liike, kartta, paikka, suunta, kohta, kumara=0.0, elo=1.0, peili=False, askelma=None, haara=None):
        t = np.asarray(o.t, float)
        tb = M.pchip([q for q, _ in kartta], [q for _, q in kartta], t)
        nayta = np.linspace(kohta - .4, kohta + .4, 9)
        x = np.r_[kohta, nayta, tb]
        K_ = M.Esitys(h.luut, liike, [(0.0, 0.0), (1000.0, 1000.0)], x, lukitse=False, kierto_alku=0.0)
        if peili:
            K_ = _peilaa(K_)
        e = K_.G["spine05"] @ np.array([0, 0, 1.0])
        psi = float(np.arctan2(e[1:10, 0].mean(), e[1:10, 2].mean()))
        R = M.Ry(np.array(suunta - psi))
        self.luut, self.t, self.n, self.tb = h.luut, t, len(t), tb
        self.G = {l: R @ g[10:] for l, g in K_.G.items()}
        self.L = ((K_.L - K_.L[0]) * [1, 0, 1])[10:] @ R.T + np.array([paikka[0], 0, -paikka[1]]) + K_.L[10:, 1:2] * np.array([0, 1.0, 0])
        P0 = self.P()
        fps = 1 / np.median(np.diff(t)) if len(t) > 1 else 24.0
        mz = lambda q: np.asarray(maa(np.asarray(q[:, 0], float), -np.asarray(q[:, 2], float)), float).reshape(-1)
        lepo = {p: h.luut[f"toe2-1.{p}"]["paa"][1] for p in "LR"}
        jal, mj, poh = {}, {}, {}
        for p in "LR":
            v_, u = P0[f"toe2-1.{p}"], P0[f"foot.{p}"]
            vk = np.linalg.norm(np.gradient(M.gauss(v_[:, [0, 2]], 1.0), axis=0), axis=1) * fps if len(t) > 3 else np.zeros(len(t))
            nop = np.maximum(np.gradient(tb) * fps, .05) if len(t) > 3 else np.ones(len(t))                     # venytetyssä ajassa sama jalka näyttää hitaammalta
            alla = askelma(v_[:, 1] - lepo[p]) if askelma else np.zeros(len(t))                                  # tallenteen oma askelma jalan alla
            maassa = (v_[:, 1] - alla < lepo[p] + .03) & (vk < .22 * np.clip(nop, .3, 1.2))
            if haara is not None and len(t) > 3:                                          # paikallaan oleva jalka on maassa, vaikka tallenteessa sen kanta tai varpaat jäivät koholle ("jalkaterä jää omituisesti pystyyn"); nopeus tallenteen omassa ajassa, jotta venytetty askel ei näytä seisomiselta
                kan = (u + self.G[f"foot.{p}"] @ np.array([0, -h.luut[f"foot.{p}"]["paa"][1], -.06]))[:, 1]
                vn = np.linalg.norm(np.gradient(M.gauss(u, 1.0), axis=0), axis=1) * fps
                maassa |= (np.minimum(kan, v_[:, 1] - lepo[p]) < .05) & (np.maximum(vk, vn) < .14 * nop)
            jal[p], poh[p] = _lukko(u.copy(), self.G[f"foot.{p}"], maassa, h.luut, p), maassa
            if haara is not None:
                jal[p] = self._haarallaan(jal[p], maassa, p, haara)
            mj[p] = mz(jal[p] + self.G[f"foot.{p}"] @ (h.luut[f"toe2-1.{p}"]["paa"] - h.luut[f"foot.{p}"]["paa"]))
            kanta = mz(jal[p] + self.G[f"foot.{p}"] @ np.array([0, -h.luut[f"foot.{p}"]["paa"][1], -.05]))
            mj[p] = np.where(kanta > mj[p] + .05, kanta, mj[p]) - alla                                      # portaissa varpaat saavat olla reunan yli: jalka lepää sillä askelmalla, jolla kantapää on
        self.L[:, 1] += M.gauss(np.minimum(mj["L"], mj["R"]) * .5 + (mj["L"] + mj["R"]) * .25, .10 * fps) if len(t) > 3 else (mj["L"] + mj["R"]) / 2
        for p in "LR":
            koh = jal[p] + np.array([0, 1.0, 0]) * (M.gauss(mj[p], 1.2) if len(t) > 3 else mj[p])[:, None]
            f = {l: g.copy() for l, g in self.G.items() if l.endswith(f".{p}") and l.startswith(("foot", "toe"))}
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], koh, np.ones(self.n), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
            self.G.update(f)
        if kumara is not None and np.any(kumara):
            ax = np.einsum("nij,j->ni", self.G["spine05"], np.array([1.0, 0, 0]))
            self.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.5, "head": 1.6}, M.kierto_akselista(ax, np.broadcast_to(np.asarray(kumara, float) * M.KUMARA, (self.n,))))
        if elo and len(t) > 6:                                                                                    # kun aika on venytetty seisomiseen, hengitys ja pieni painonvaihto jatkuvat
            hidas = np.clip(1 - np.gradient(tb) * fps / .7, 0, 1)
            self._hengita(M.gauss(hidas, .3 * fps) * elo)
        fs = M.gauss((self.G["spine05"] @ np.array([0, 0, 1.0])), 3.0) if len(t) > 6 else self.G["spine05"] @ np.array([0, 0, 1.0])
        self.suunta = np.unwrap(np.arctan2(fs[:, 0], fs[:, 2]))
        self.kadet_irti()


class Sellaisenaan(M.Esitys):
    """Oikea kävely luu luulta sellaisenaan ja omassa vauhdissaan: aikaa ei venytetä, eikä yhteenkään niveleen kosketa. Kone laskee vain, mitä rataa keho kulkee, jotta kenkä, joka on maassa, pysyy paikallaan (vieriminen kannalta varpaille) ja maan pinnassa.
    Syy (Niko 29.12.2026, k06: "joku alieni olisi ottanut Kullervon valtaansa ja liikuttaa sen jalkoja"): jalkojen lukitus IK:lla jätti seisovan polven 20 asteen koukkuun ja nykäisi sitä askelten välissä 5 -> 48 astetta, ja venytetty aika teki pysähdyksestä hidastetun.
    alku = musiikin hetki, jolloin tallenne on kohdassa 0 (ainoa asia, joka valitaan musiikin mukaan). kohta = tallenteen hetki, jolloin hän on paikassa (x, y) ja katsoo suuntaan (0 = -y). seisoo = tallenteen hetki, jolloin hän on pysähtynyt: siitä eteenpäin aika hidastuu, hän jää siihen seisomaan ja hengittää."""
    HZ = 120
    HUOJUNTA = {"104_35": (.044, .434, 7.15, 7.75)}                                        # nilkan etäisyys kehon keskiviivasta: a + b * tallenteen etäisyys (m); häviää viimeisen askeleen aikana. Sama kulma leveämmällä lantiolla heilutti kehoa 14-17 cm askelta kohti, tallenteen ihmisellä 4-10 cm: "ankka"

    @staticmethod
    def _jalat_sivulle(G, z, kul):
        """Jalat kiertyvät lonkasta sivusuunnassa: kul = {"L": (n,), "R": (n,)} rad sisäänpäin, z (n, 3) kulkusuunta. Jalkaterä pysyy tasan, polvi ei muutu."""
        for q, m in (("L", 1), ("R", -1)):
            R = M.kierto_akselista(z, -m * kul[q])
            for l in G:
                if l.startswith(("upperleg", "lowerleg")) and l.endswith(f".{q}"):
                    G[l] = R @ G[l]

    def _huojunta(self, K_, x, a, b, h0, h1):
        f = M.gauss(K_.G["spine05"] @ np.array([0, 0, 1.0]), .5 * self.HZ) * [1, 0, 1]
        z = f / np.linalg.norm(f, axis=1, keepdims=True)
        siv, P, kul = np.stack([z[:, 2], 0 * x, -z[:, 0]], 1), K_.P(), {}                      # siv = vasemmalle
        u = np.clip((x - h0) / (h1 - h0), 0, 1)
        w = 1 - u * u * (3 - 2 * u)
        for q, m in (("L", 1), ("R", -1)):
            nil, lon = P[f"foot.{q}"], P[f"upperleg01.{q}"]
            d, s = ((nil - P["root"]) * siv).sum(1) * m, ((nil - lon) * siv).sum(1) * m
            Lv = lon[:, 1] - nil[:, 1]
            kul[q] = np.arctan(s / Lv) - np.arctan((s + (a + b * d - d) * w) / Lv)
        self._jalat_sivulle(K_.G, z, kul)
        return z, kul

    def __init__(self, o, h, maa, liike, alku, paikka, suunta, kohta, seisoo=None, vara=.02, elo=1.0, jaksot=None):
        """jaksot = [(musiikin hetki, tallenteen alku, tallenteen loppu), ...]: pätkät 1:1 tästä hetkestä alkaen, ja niiden välissä hän seisoo siinä, mihin pysähtyi (sama tallenne, aika lähes seis). Käytä vain, kun hän tallenteessakin seisoo pätkien rajoilla."""
        t, j = np.asarray(o.t, float), h.luut
        tb = t - alku
        if jaksot:
            x = np.arange(t[0] - .1, t[-1] + .1, .01)
            v = np.zeros(len(x))
            for m, a, b in jaksot:
                v = np.maximum(v, np.clip((x - m) / .25 + .5, 0, 1) * np.clip((m + b - a - x) / .25 + .5, 0, 1))
            tb = jaksot[0][1] + np.cumsum(.01 * v * v * (3 - 2 * v))
            tb = np.interp(t, x, tb - np.interp(jaksot[0][0], x, tb) + jaksot[0][1] + .02 * (x - jaksot[0][0]) * 0)
        if seisoo is not None:
            u = np.arange(0, max(float(tb.max()) - seisoo, 0) + .02, .01)
            q = np.clip(u / .5, 0, 1)
            tb = np.where(tb > seisoo, seisoo + np.interp(tb - seisoo, u, np.cumsum(.01 * (1 - .97 * q * q * (3 - 2 * q)))), tb)
        self.luut, self.t, self.n, self.tb = j, t, len(t), tb
        # koko pätkä tiheästi: rata lasketaan 120 kertaa sekunnissa, ruudut poimitaan siitä
        x = np.arange(min(tb.min(), kohta) - .3, max(tb.max(), kohta) + .3, 1 / self.HZ)
        K_ = M.Esitys(j, liike, [(0.0, 0.0), (1000.0, 1000.0)], x, lukitse=False, kierto_alku=0.0)
        e = K_.G["spine05"] @ np.array([0, 0, 1.0])
        m = np.abs(x - kohta) < .4
        R = M.Ry(np.array(suunta - float(np.arctan2(e[m, 0].mean(), e[m, 2].mean()))))
        K_.G = {l: R @ g for l, g in K_.G.items()}
        K_.L = K_.L * 0
        ka_ = self._huojunta(K_, x, *self.HUOJUNTA[liike]) if liike in self.HUOJUNTA and not K.ilman_nollakohtaa.pois else None
        P, G_ = K_.P(), K.taydenna(j, K_.G, len(x))
        # mikä kohta kengästä on maassa, luetaan tallenteesta itsestään: siellä se on paikallaan (kanta iskussa, sitten koko pohja, lopuksi päkiä)
        b = K.lue_bvh(liike)
        ix = {q: k for k, q in enumerate(b["nimet"])}
        kok = np.linalg.norm(j["upperleg01.L"]["paa"] - j["lowerleg01.L"]["paa"]) + np.linalg.norm(j["lowerleg01.L"]["paa"] - j["foot.L"]["paa"])
        B0 = b["P"][0]
        kok /= np.linalg.norm(B0[ix["LeftUpLeg"]] - B0[ix["LeftLeg"]]) + np.linalg.norm(B0[ix["LeftLeg"]] - B0[ix["LeftFoot"]])
        r = np.clip(x * b["fps"] + 1, 1, len(b["P"]) - 1.001)
        S, w = [], []
        for p, puoli in (("L", "Left"), ("R", "Right")):
            nil, pak = j[f"foot.{p}"]["paa"], j[f"toe2-1.{p}"]["paa"]
            for luu, juuri, k in (("Foot", "foot", np.array([0, -nil[1], -.045])), ("ToeBase", "toe2-1", np.array([0, -pak[1], 0]))):
                q = np.stack([np.interp(r, np.arange(len(b["P"])), b["P"][:, ix[puoli + luu], c]) for c in range(3)], 1) * kok
                vq = np.linalg.norm(np.gradient(M.gauss(q, .02 * self.HZ), axis=0), axis=1) * self.HZ
                S.append(P[f"{juuri}.{p}"] + G_[f"foot.{p}"] @ k)
                w.append(np.clip((.42 - vq) / .30, 0, 1))
        S, w = np.stack(S, 1), M.gauss(np.stack(w, 1), .015 * self.HZ) + 1e-6                        # (hetki, kohta, 3) lantion suhteen: kanta ja päkiä, vasen ja oikea
        w /= w.sum(1, keepdims=True)
        y = S[..., 1]
        v = -(np.gradient(S, axis=0) * w[..., None]).sum(1)                                  # keho kulkee niin, että maassa oleva kohta pysyy paikallaan
        L = np.cumsum(M.gauss(v, .02 * self.HZ), 0) * [1, 0, 1]
        i0 = int(np.argmin(np.abs(x - kohta)))
        L += np.array([paikka[0], 0, -paikka[1]]) - L[i0]
        mz = np.asarray(maa((L[:, None, 0] + S[..., 0]).ravel(), -(L[:, None, 2] + S[..., 2]).ravel()), float).reshape(y.shape)
        L[:, 1] = M.gauss(((mz - y) * w).sum(1), .05 * self.HZ) - vara
        ota = lambda A: np.stack([np.interp(tb, x, A[:, k]) for k in range(A.shape[1])], 1)
        self.L = ota(L)
        E = M.Esitys(j, liike, [(0.0, 0.0), (1000.0, 1000.0)], tb, lukitse=False, kierto_alku=0.0)
        self.G = {l: R @ g for l, g in E.G.items()}
        if ka_ is not None:
            self._jalat_sivulle(self.G, ota(ka_[0]), {q: np.interp(tb, x, v) for q, v in ka_[1].items()})
        self.maassa = {p: np.interp(tb, x, w[:, 2 * k:2 * k + 2].sum(1)) for k, p in enumerate("LR")}
        if elo and self.n > 6:
            fps = 1 / np.median(np.diff(t))
            self._hengita(M.gauss(np.clip(1 - np.gradient(tb) * fps / .7, 0, 1), .3 * fps) * elo)
        f = M.gauss(self.G["spine05"] @ np.array([0, 0, 1.0]), 3.0) if self.n > 6 else self.G["spine05"] @ np.array([0, 0, 1.0])
        self.suunta = np.unwrap(np.arctan2(f[:, 0], f[:, 2]))


def istuva(o, h, tallenne, kartta, paikka, suunta, istuin, lattia, kohta=None):
    """Istuva ihminen tallenteesta sellaisenaan: selkä, pää, kädet ja jalkojen asento ovat oikean ihmisen (Niko 27.12.2026: asennot motion capturesta, ei koodata). Laskettu istuminen näytti hiipparilta ja sormet kynsiltä.
    kartta = [(musiikin hetki, tallenteen hetki)]. paikka = (x, y) lantio, suunta 0 = -y, istuin = istuinpinnan korkeus, lattia = korkeus, jolla kengät ovat. Vain korkeus sovitetaan paikkaan: lantio istuimelle ja pohjat lattialle. Kädet jäävät niin kuin tallenteessa: jalkojen päälle ne laskee kasivarret_lepaamaan.
    Hyviä pätkiä (CMU): 13_04 4,5-6,7 matala istuin, kyynärvarret reisillä, kädet roikkuvat · 14_31 3,0-6,5 sama ryhdikkäämpänä · 13_05 18,5-23,5 kädet yhdessä (menevät toistensa läpi) · 82_05 maassa: 8,0-9,6 käsi kasvoilla, 9,8-10,8 käsi putoaa, 11-12,6 kyynärvarret polvilla."""
    a = kartta[0][1] if kohta is None else kohta
    p = M.Esitys(h.luut, tallenne, [(0.0, 0.0), (1000.0, 1000.0)], np.linspace(a - .3, a + .3, 7), lukitse=False, kierto_alku=0.0)
    f = p.G["spine05"] @ np.array([0, 0, 1.0])
    psi = float(np.arctan2(f[:, 0].mean(), f[:, 2].mean()))
    P = p.P()
    lon0 = (P["upperleg01.L"] + P["upperleg01.R"]).mean(0) / 2
    e = M.Esitys(h.luut, tallenne, kartta, o.t, lukitse=False, kierto_alku=psi, suunta=suunta, rauha=.12)
    P = e.P()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    e.L = e.L + np.array([paikka[0], istuin + (.088 if istuin - lattia > .15 else min(.115, float(lon0[1]) + .015) - .045), -paikka[1]]) - lon.mean(0)
    P, z = e.P(), lattia + h.luut["foot.L"]["paa"][1] + .004
    for q in "LR":
        n0 = P[f"foot.{q}"].mean(0)
        g = e.G[f"foot.{q}"] @ np.array([0, 0, 1.0])
        k = float(np.arctan2(g[:, 0].mean(), g[:, 2].mean()))
        for l in e.G:
            if l == f"foot.{q}" or (l.startswith("toe") and l.endswith(f".{q}")):
                e.G[l] = np.tile(M.Ry(np.array(k)), (e.n, 1, 1))
        e._kaksi(f"upperleg01.{q}", f"lowerleg01.{q}", f"foot.{q}", [f"upperleg01.{q}", f"upperleg02.{q}"], [f"lowerleg01.{q}", f"lowerleg02.{q}"], [], np.tile([n0[0], z, n0[2]], (e.n, 1)), np.ones(e.n), e.G[f"upperleg01.{q}"] @ np.array([0, 0, 1.0]))
    e._hengita()
    return e


SELKA = {"spine05": .40, "spine04": .65, "spine03": .85, "neck01": .9, "neck02": .7, "neck03": .5, "head": .25}


def oikaise(e, aste):
    """Istuva vartalo nousee etukumarasta aste astetta, pää kallistuu takaisin, joten katse pysyy. Kullervon polvet ovat matalalla rapulla ylempänä kuin tallenteen ihmisen jakkaralla: samalla kumarruksella kyynärvarret painuvat reisien sisään."""
    P = e.P()
    x = (P["upperleg01.L"] - P["upperleg01.R"]) * [1, 0, 1]
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    R = {q: M.kierto_akselista(x, np.full(e.n, -math.radians(aste) * q)) for q in {1.0, *SELKA.values()}}
    for l in e.G:
        if l.startswith(("spine", "neck", "head", "clavicle", "shoulder", "upperarm", "lowerarm", "wrist", "finger", "metacarpal")):
            e.G[l] = R[SELKA.get(l, 1.0)] @ e.G[l]
    return e


def rennot_hartiat(e, h):
    """Hartiat laskeutuvat alas ja pää nousee vaakatasoon: solisluun, olkapään, niskan ja pään asento selkään nähden rennolta istujalta (RENTO) hänen omassa vauhdissaan. Selkä, käsivarsien suunta ja kädet jäävät tallenteesta e.
    Kun ihminen nojaa painonsa käsiin, hartiat nousevat; Kullervolla se näytti siltä, että ne ovat korvissa (Niko, katselu 12)."""
    n, a, b = RENTO
    x = M.Esitys(h.luut, n, edestakaisin(e.t, a, b, 3.1), e.t, lukitse=False, rauha=.12)
    G, X = K.taydenna(h.luut, e.G, e.n), K.taydenna(h.luut, x.G, x.n)
    for l in ("neck01", "neck02", "neck03", "head", *(f"{q}.{p}" for p in "LR" for q in ("clavicle", "shoulder01"))):
        v = h.luut[l]["vanh"]
        e.G[l] = G[l] = G[v] @ np.swapaxes(X[v], 1, 2) @ X[l]
    return e


RENTO = ("14_31", 4.0, 5.2)                                                            # rento istuja (CMU): sama ihminen kuin bussipysäkin penkillä


def edestakaisin(t, a, b, kesto):
    """[(musiikin hetki, tallenteen hetki)]: tallenteen pätkä a-b edestakaisin, yksi suunta kesto sekuntia. Hetket tulevat musiikin omasta kellosta, joten liike jatkuu samana leikkausten yli."""
    k0, k1 = int(np.floor(t[0] / kesto)) - 1, int(np.ceil(t[-1] / kesto)) + 1
    return [(k * kesto, (a, b)[k % 2]) for k in range(k0, k1 + 1)]


def rento_vartalo(e, h, aste=0.0, hetki=None):
    """Selkä, niska ja hartiat rennolta istujalta tallenteen omassa vauhdissa: olkapäät 13 cm niskan tyven alapuolella niin kuin seistessä. Maassa istuvalla (82_05) ne olivat 1 cm eli korvissa (Niko, katselu 12). Käsivarsien suunta jää tallenteesta e.
    aste = selkä näin paljon pystympään, hetki = pysäytetty tallenteen hetki (lepoasento, johon kädet jäävät: kadet_lepaavat)."""
    n, a, b = RENTO
    kartta = edestakaisin(e.t, a, b, 3.1) if hetki is None else [(e.t[0] - 1, hetki), (e.t[-1] + 1, hetki)]
    x = M.Esitys(h.luut, n, kartta, e.t, lukitse=False, kierto_alku=0.0, rauha=.12)
    f = lambda G: float(np.arctan2(G[:, 0, 2].mean(), G[:, 2, 2].mean()))
    Y = M.Ry(np.array(f(e.G["root"]) - f(x.G["root"])))
    for l in e.G:
        if l.startswith(("spine", "neck", "head", "clavicle", "shoulder")):
            e.G[l] = Y @ x.G[l]
    kadet = {l: g.copy() for l, g in e.G.items() if l.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))}
    oikaise(e, aste)
    if hetki is None:
        e._hengita()
    e.G.update(kadet)
    return e


def _suunta(alas, sivulle, sg):
    """Yksikkösuunta kehon akseleissa: alas ja sivulle (astetta), ihminen katsoo +z. sg = 1 vasen, -1 oikea."""
    a, b = math.radians(alas), math.radians(sivulle)
    return np.array([[math.cos(a) * math.sin(b) * sg, -math.sin(a), math.cos(a) * math.cos(b)]])


def kasivarret_lepaamaan(e, kulmat):
    """Käsivarret tallenteen asennosta siihen lähimpään asentoon, jossa kyynärvarsi ja käsi lepäävät jalan päällä: Kullervon mitat ovat eri kuin tallenteen ihmisen. Kierto on sama koko otoksen, joten liike on tallenteen.
    kulmat = {"L": (tallenteen suunta, sovitettu suunta, ranne)}: olkavarsi alas ja sivulle, kyynärvarsi alas ja sivulle (astetta); ranne = käsi roikkuu näin monta astetta alaspäin kyynärvarresta niin kuin rento käsi.
    Haettu housujen oikeasta pinnasta Blenderissä (muokkaimineen), ei arvattu: sovitus.py:n karkeat reidet ovat 2-3 cm liian paksut, ja niitä vasten sovitetut kädet jäivät leijumaan (29.12.2026)."""
    for p, (a, b, ranne) in kulmat.items():
        su = lambda x, y, sg=1 if p == "L" else -1: _suunta(x, y, sg)
        R1 = M.suunta_kierto(su(*a[:2]), su(*b[:2]))[0]
        R2 = M.suunta_kierto(su(*a[2:]) @ R1.T, su(*b[2:]))[0] @ R1
        u = su(*b[2:])[0]
        R3 = M.kierto_akselista(np.cross(u, [0, -1.0, 0])[None], np.array([math.radians(ranne)]))[0]
        for l in e.G:
            if l.endswith("." + p) and l.startswith("upperarm"):
                e.G[l] = R1 @ e.G[l]
            elif l.endswith("." + p) and l.startswith("lowerarm"):
                e.G[l] = R2 @ e.G[l]
            elif l.endswith("." + p) and l.startswith(("wrist", "finger", "metacarpal")):
                e.G[l] = R3 @ R2 @ e.G[l]
    return e


def kadet_lepaavat(e, lepo, puolet="LR"):
    """Kädet pysyvät siinä, missä ne lepäävät (lepo = sama asento yhdellä hetkellä), vaikka hartiat elävät, hän säpsähtää tai vartalo kääntyy: ranne ja sormet paikallaan, kyynärpää antaa periksi. Lepäävä käsi, joka liukuu tai nousee, näyttää huitomiselta (Niko, katselu 12)."""
    for l in e.G:                                                                            # istuvan lantio ja jalat ovat paikallaan: ennen ne asettuivat joka otoksessa sentin eri kohtaan, ja lepäävä käsi oli toisessa ilmassa ja toisessa housujen sisällä
        if l.startswith(("root", "pelvis", "upperleg", "lowerleg", "foot", "toe")):
            e.G[l] = np.repeat(lepo.G[l][:1], e.n, 0)
    e.L = np.repeat(lepo.L[:1], e.n, 0)
    R = lepo.P()
    for p in puolet:
        S, E, W = (R[f"{l}.{p}"][0] for l in ("upperarm01", "lowerarm01", "wrist"))
        k = E - (S + W) / 2
        e._kaksi(f"upperarm01.{p}", f"lowerarm01.{p}", f"wrist.{p}", [f"upperarm01.{p}", f"upperarm02.{p}"], [f"lowerarm01.{p}", f"lowerarm02.{p}"], [], np.tile(W, (e.n, 1)), np.ones(e.n), np.tile(k / np.linalg.norm(k), (e.n, 1)), tasan=True)
        for l in e.G:
            if l.endswith("." + p) and l.startswith(("wrist", "finger", "metacarpal")):
                e.G[l] = np.repeat(lepo.G[l][:1], e.n, 0)
    return e


def hetkessa(t):
    """Kolme ruutua samaa hetkeä: lepoasennon laskemiseen."""
    import types
    return types.SimpleNamespace(t=t + np.arange(3) / 24, t0=t, t1=t + .1, n=3)


def _tallenne_haarallaan(self, jal, maassa, p, haara):
    """Hahmon olemus on haara-asento (Niko): jalka laskeutuu haara(tallenteen hetki) metriä ulommas kuin tallenteen ihmisellä. Siirto muuttuu vain jalan ollessa ilmassa, joten tukijalka ei liu'u, ja suunta on se, mihin hän jalan laskiessaan oli päin.
    Samalla jalkaterä lasketaan tasan maahan, kun se on siinä pitkään: tallenteessa taaempi jalka jäi kääntymisen jälkeen varpailleen."""
    n, sg = self.n, 1.0 if p == "L" else -1.0
    f = self.G["spine05"] @ np.array([0, 0, 1.0])
    psi = np.unwrap(np.arctan2(f[:, 0], f[:, 2]))
    siv = np.stack([np.cos(psi), 0 * psi, -np.sin(psi)], 1) * sg
    m = np.array([float(haara(q)) for q in self.tb])
    fps = 1 / np.median(np.diff(self.t))
    ix, ar, tasa, i = [], [], np.zeros(n), 0
    while i < n:
        if maassa[i]:
            j = i
            while j + 1 < n and maassa[j + 1]:
                j += 1
            k = min(j, i + 2)
            ix += [i, j] if j > i else [i]
            ar += [siv[k] * m[k]] * (2 if j > i else 1)
            if (j - i) / fps > .55:
                tasa[i:j + 1] = 1
            i = j + 1
        else:
            i += 1
    if not ix:
        return jal
    s_ = np.stack([np.interp(np.arange(n), ix, np.array(ar)[:, c]) for c in range(3)], 1)
    w = M.gauss(tasa, .09 * fps)[:, None, None]
    g = self.G[f"foot.{p}"]
    z = g @ np.array([0, 0, 1.0])
    y = M.Ry(np.unwrap(np.arctan2(z[:, 0], z[:, 2])))
    for l in list(self.G):
        if l == f"foot.{p}" or (l.startswith("toe") and l.endswith(f".{p}")):
            U, _, V = np.linalg.svd(self.G[l] * (1 - w) + y * w)
            self.G[l] = U @ V
    jal = jal.copy()
    jal[:, 1] += (self.luut[f"foot.{p}"]["paa"][1] - jal[:, 1]) * w[:, 0, 0]                # tasaisen jalan nilkka on lepokorkeudella: muuten pohja jäi varpailla seisovan nilkan korkeudelle ilmaan tai upposi
    return jal + M.gauss(s_, 1.0)


Tallenne._haarallaan = _tallenne_haarallaan


class Kaanto(M.Esitys):
    """Kääntyminen paikallaan OIKEASTA liiketallenteesta. Korvaa kaannos-listan: pienet askeleet paikallaan olivat töpöttelyä, "ei kukaan ihminen käänny noin" (Niko 27.12.2026).
    paikka = missä hän seisoo ennen kääntymistä (maailman x, y), su0 -> su1 suunnat (0 = -y), t0 = hetki, jolloin katse lähtee, nop 1 = tallenteen vauhti (koko kääntyminen noin 2,2 s, siitä vartalo 1,1 s), .8 = väsynyt.
    Sopii 100-200 asteen käännöksiin kumpaankin suuntaan. Pienempi kuin noin 75 astetta tehdään ilman askelia: katse, pää ja hartiat (kierra). Ennen ja jälkeen hän seisoo omassa tallenteessaan (paino vaihtuu, hengittää), jalat täsmälleen siinä, missä käännös alkaa ja loppuu."""
    def __init__(self, o, h, maa, paikka, su0, su1, t0, nop=.9, tallenne="91_10", a=1.6, seiso=.25, rauha=.8, kumara=.05, elo=1.0):
        t = np.asarray(o.t, float)
        d = float(su1 - su0)
        a0, a1 = KAANNOKSET[tallenne]
        t1 = t0 + (a1 - a0) / nop
        K_ = M.Esitys(h.luut, tallenne, [(t0 - 60, a0 - 1e-3), (t0, a0), (t1, a1), (t1 + 60, a1 + 1e-3)], np.r_[min(t0, t[0]) - 1, t], lukitse=False)      # ensimmäinen ruutu on aina ennen käännöstä: suunta ja paikka siitä, vaikka otos alkaisi kesken
        K_.G, K_.L = {l: g[1:] for l, g in K_.G.items()}, K_.L[1:] - K_.L[0] * [1, 0, 1]
        kaikki = M.Esitys(h.luut, tallenne, [(0, a0), (1, a1)], np.linspace(0, 1, 60), lukitse=False)
        psi = lambda G: (lambda e: np.unwrap(np.arctan2(e[:, 0], e[:, 2])))(G["spine05"] @ np.array([0, 0, 1.0]))
        q = psi(kaikki.G)
        koko = float(q[-1] - q[0])                                                       # tallenteen oma kääntymiskulma (vasemmalle, +)
        peili = d * koko < 0
        if peili:                                                                          # oikealle: sama liike peilikuvana
            K_ = _peilaa(K_)
        q = np.interp(t, np.interp(np.linspace(0, 1, 60), [0, 1], [t0, t1]), (q - q[0]) / koko)      # osuus 0..1
        lisa = (abs(d) - abs(koko)) * np.sign(d) * q                                      # puuttuva tai liika kulma jaetaan koko käännökselle
        R = M.Ry(lisa + su0)
        self.luut, self.t, self.n = h.luut, t, len(t)
        self.G = {l: R @ g for l, g in K_.G.items()}
        ero = np.einsum("nij,nj->ni", M.Ry(np.full(len(t), su0)), K_.L * [1, 0, 1])
        self.L = ero + np.array([paikka[0], 0, -paikka[1]]) + np.array([0, 1.0, 0]) * K_.L[:, 1:2]
        # seisominen ennen ja jälkeen: sama tallenne kuin muualla, sekoitetaan pehmeästi
        w = M.pehmea(t, t0 - .25, t0 + .30) * (1 - M.pehmea(t, t1 - .45, t1 + .35))
        P0 = self.P()
        jal = {p: (P0[f"foot.{p}"].copy(), self.G[f"foot.{p}"].copy()) for p in "LR"}
        for su, p_, maski in ((su0, np.array([paikka[0], -paikka[1]]), t < (t0 + t1) / 2), (su1, np.array([paikka[0], -paikka[1]]) + (ero[np.argmax(t >= t1)] if (t >= t1).any() else ero[-1])[[0, 2]], t >= (t0 + t1) / 2)):
            if not maski.any() or elo <= 0:
                continue
            S = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * seiso)], t, suunta=float(su), paikka=(float(p_[0]), float(p_[1])), rauha=rauha)
            v = ((1 - w) * maski)[:, None]
            v = np.where(maski[:, None], v, 0)
            ma = S.L + (np.array([p_[0], 0, p_[1]]) - S.L[len(t) // 2 if maski.all() else (0 if su == su0 else -1)]) * [1, 0, 1]
            self.L = self.L * (1 - v) + ma * v
            for l in self.G:
                if l in S.G:
                    U, _, V = np.linalg.svd(self.G[l] * (1 - v[..., None]) + S.G[l] * v[..., None])
                    self.G[l] = U @ V
        # maan korkeus, sitten jalat tallenteen omille paikoille: tukijalka kiertyy päkiällä, ei liu'u
        z = np.array([float(np.asarray(maa(np.array([x]), np.array([y]))).ravel()[0]) for x, y in zip(self.L[:, 0], -self.L[:, 2])])
        self.L[:, 1] += z
        for p in "LR":
            koh, G_ = jal[p]
            koh = koh + np.array([0, 1.0, 0]) * z[:, None]
            pk_ = P0[f"toe2-1.{p}"]
            fps = 1 / np.median(np.diff(t)) if len(t) > 1 else 24.0
            vk = np.linalg.norm(np.gradient(M.gauss(pk_[:, [0, 2]], 1.0), axis=0), axis=1) * fps if len(t) > 3 else np.zeros(len(t))
            maassa = (pk_[:, 1] < h.luut[f"toe2-1.{p}"]["paa"][1] + .03) & (vk < .22)            # jalka, joka vaihtaa paikkaa hipoen maata, ei ole tukijalka
            koh = _lukko(koh, G_, maassa, h.luut, p)
            self._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], koh, np.ones(len(t)), self.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
            for l in self.G:                                                               # jalkaterä ja varpaat tallenteesta
                if l.endswith(f".{p}") and l.startswith(("foot", "toe")):
                    self.G[l] = R @ K_.G[l]
        if kumara:
            ax = np.einsum("nij,j->ni", self.G["spine05"], np.array([1.0, 0, 0]))
            self.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.5, "head": 1.6}, M.kierto_akselista(ax, np.full(self.n, kumara * M.KUMARA)))
        self.suunta = np.interp(t, [t0, t1], [0, 1]) * 0 + su0 + d * q
        self.t0, self.t1 = t0, t1
        self.kadet_irti()


def kadet_irti_reisista(e, aste):
    """Kullervon reidet ovat paksummat kuin tallenteen ihmisen: käsivarret aukeavat olkapäästä muutaman asteen, etteivät sormet mene reisien läpi. Muuten liike on tallenteen."""
    z = e.G["spine05"] @ np.array([0, 0, 1.0])
    for p, sg in (("L", 1), ("R", -1)):
        e.kaanna({f"{l}.{p}": 1 for l in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")}, M.kierto_akselista(z, np.full(e.n, sg * math.radians(aste))))
    return e


def _lukko(koh, G, maassa, luut, p):
    """Tukijalan päkiä pysyy paikallaan niin kauan kuin jalka on maassa: nilkka kiertää päkiää."""
    v = luut[f"toe2-1.{p}"]["paa"] - luut[f"foot.{p}"]["paa"]
    pak = koh + np.einsum("nij,j->ni", G, v)
    ero, w, i, n = np.zeros_like(koh), np.zeros(len(koh)), 0, len(koh)
    while i < n:
        if maassa[i]:
            j = i
            while j < n and maassa[j]:
                j += 1
            ero[i:j] = np.median(pak[i:j], 0) - pak[i:j]
            w[i:j] = 1
            i = j
        else:
            i += 1
    ero[:, 1] = 0
    ix = np.flatnonzero(w > 0)
    if len(ix) in (0, n):
        return koh + ero
    e = np.stack([np.interp(np.arange(n), ix, ero[ix, k]) for k in range(3)], 1)
    return koh + M.gauss(e, 1.2)


def _peilaa(e):
    """Liike peilikuvana: vasen ja oikea vaihtuvat."""
    F = np.diag([-1.0, 1, 1])
    vaihda = lambda l: l[:-1] + {"L": "R", "R": "L"}[l[-1]] if l.endswith((".L", ".R")) else l
    e.G = {vaihda(l): F @ g @ F for l, g in e.G.items()}
    e.L = e.L * [-1, 1, 1]
    return e


def kierra(e, kulma, su=None):
    """Alle 75 asteen kääntyminen ilman askelia: kulma(t) radiaaneina (n,) jakautuu niin, että silmät ja pää ovat edellä, hartiat ja vyötärö seuraavat ja lantio vain vähän; jalat pysyvät. Anna kulma sileänä käyränä; pää on noin 0,25 s edellä, lantio 0,2 s perässä."""
    fps = 1 / np.median(np.diff(e.t)) if e.n > 1 else 24.0
    vii = lambda s: np.interp(e.t + s, e.t, kulma)
    y = np.tile([0, 1.0, 0], (e.n, 1))
    P = e.P()
    jal = {p: P[f"foot.{p}"].copy() for p in "LR"}
    lan = .22 * vii(-.20)
    hart = .60 * vii(-.05)
    paa = 1.0 * vii(.25)
    R = M.kierto_akselista(y, lan)
    for l in e.G:
        if not l.startswith(("foot", "toe")):
            e.G[l] = R @ e.G[l]
    osat = [("spine05", .12), ("spine04", .22), ("spine03", .25), ("spine02", .23), ("spine01", .18)]
    kert, s = {}, 0
    for l, o_ in osat:
        s += o_
        kert[l] = s
    kert.update({l: 1.0 for l in ("clavicle.L", "clavicle.R", "shoulder01.L", "shoulder01.R", "neck01", "neck02", "neck03", "head")})
    e.kaanna(kert, M.kierto_akselista(y, hart - lan))
    e.kaanna({"neck01": .25, "neck02": .5, "neck03": .75, "head": 1.0}, M.kierto_akselista(y, np.clip(paa - hart, -1.05, 1.05)))
    for p in "LR":
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], jal[p], np.ones(e.n), e.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
    e.kadet_irti()
    return e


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
        s = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * nop)], t, rauha=rauha)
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
