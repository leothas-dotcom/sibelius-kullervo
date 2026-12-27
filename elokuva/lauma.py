"""Laukkaava porolauma: askel, joka ei liu'u, ja lauma, jossa jokainen juoksee itse, väistää muita ja kiertää puut.
Pelkkää numpyä: radat lasketaan etukäteen koko otokselle. Mittaus ilman renderöintiä: ./elokuva/aja.sh lauma.py build/elokuva/lauma_mit 200 m07,m16,m16b"""
import math

import numpy as np

ASKEL = 2.6                                                                          # laukka-askelen pituus täysikokoisella porolla, m
TUKI = 4.0                                                                           # tukivaiheen puolikas, laukan 24 näytteestä
S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
kulma = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
suunta = lambda a: np.stack([np.sin(a), -np.cos(a)], -1)                               # mallissa pää on -y:ssä


# ---------- askel ----------

def jalat(lepo):
    """Neljän jalan sorkat (verteksit) ja painot, joilla korjaus kulkee sorkasta ylös kylkeen. lepo: seisova asento, sorkat korkeudella 0."""
    x, y, z = lepo.T
    out = []
    for sx in (-1, 1):
        for etu in (True, False):
            m = (np.sign(x) == sx) & ((y < .3) == etu)
            out.append((np.flatnonzero(m & (z < .07)), m * np.clip((.75 - z) / .63, 0, 1) * np.clip(np.abs(x) / .08, 0, 1)))
    return out


def _tuki(L, s):
    """Tukivaiheen keskikohta näytteinä: sorkka on matalalla ja kulkee taaksepäin."""
    y, z = L[:, s, 1].mean(1), L[:, s, 2].min(1)
    w = np.maximum(np.roll(y, -1) - np.roll(y, 1), 0) * np.exp(-(z - z.min()) / .04)
    return (np.angle((w * np.exp(2j * np.pi * np.arange(24) / 24)).sum()) / 2 / np.pi * 24) % 24


def luonnollinen(L, lepo):
    """Tallenteen oma askelpituus: tukisorkkien keskivauhti kertaa koko askel."""
    v = []
    for s, _ in jalat(lepo):
        k, y = _tuki(L, s), L[:, s, 1].mean(1)
        j = np.arange(-3, 4) + int(round(k))
        v.append(np.polyfit(np.arange(7), y[j % 24], 1)[0])
    return float(np.mean(v)) * 24


def _heilahdus(u, e):
    """Tukivaiheen korjaus e (näytteinä u) jatkettuna heilahduksen yli: palaa pehmeästi seuraavaan tukeen. Palauttaa korjauksen ja heilahduksen osuuden 0..1."""
    j, f, m = np.argsort(u), np.interp, 24 - 2 * TUKI
    es, us = e[j], u[j]
    a, b = f(-TUKI, us, es), f(TUKI, us, es)
    da, db = .3 * (f(-TUKI + 1, us, es) - a), .3 * (b - f(TUKI - 1, us, es))                # osa kulmasta riittää, muuten jalka heilahtaa yli
    q = np.clip(np.where(u > 0, u - TUKI, u + 24 - TUKI) / m, 0, 1)
    h = (2 * q**3 - 3 * q**2 + 1) * b + (q**3 - 2 * q**2 + q) * m * db + (3 * q**2 - 2 * q**3) * a + (q**3 - q**2) * m * da
    return np.where(np.abs(u) <= TUKI, e, h), np.where(np.abs(u) <= TUKI, 0, q)


def askel(L, lepo, pituus=ASKEL, kierto=0.0):
    """Laukan 24 asentoa niin, että tukisorkka pysyy maassa paikallaan, kun poro kulkee pituus metriä ja kääntyy kierto radiaania askelta kohti."""
    L, c = L.copy(), pituus / 24
    for s, w in jalat(lepo):
        k0, y, z = _tuki(L, s), L[:, s, 1].mean(1), L[:, s, 2].min(1)
        xs = L[:, s, 0].mean()
        u = (np.arange(24) - k0 + 12) % 24 - 12                                        # näytteitä tukivaiheen keskeltä
        yk = np.interp(k0, np.arange(25), np.r_[y, y[0]])
        L[:, :, 0] += _heilahdus(u, kierto / 24 * u * yk)[0][:, None] * w                # kaarteessa jalat astuvat ristiin
        L[:, :, 1] += _heilahdus(u, yk + (c - kierto / 24 * xs) * u - y)[0][:, None] * w
        h, q = _heilahdus(u, -z)
        nos = np.maximum(np.sin(np.pi * q), 0)
        L[:, :, 2] += np.where(q > 0, np.maximum(h, .03 * nos - z) + .12 * nos ** .5, h)[:, None] * w      # heilahtava sorkka nousee hangesta
    return L


def taulut(L, lepo):
    """Asennot, joista mikä tahansa askel saadaan summana: perusaskel, lisä pituudelle (g - 1) ja lisä kaarteelle (rad / askel)."""
    a = askel(L, lepo)
    return a, (askel(L, lepo, ASKEL * 1.2) - a) / .2, askel(L, lepo, kierto=1.0) - a


# ---------- lauma ----------

def paikat(n, x0, x1, y0, y1, siemen, kork=1.0):
    """Lähtöpaikat: ydin tiheä, reunat harvat, välit poron mitoista. (x, y, suunta, asento, koko)"""
    r, pa = np.random.default_rng(siemen), []
    for _ in range(40000):
        if len(pa) == n:
            break
        u, w = r.beta(1.5, 1.3), r.beta(1.6, 1.6)
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * w
        if all(((x - q[0]) / 2.9) ** 2 + ((y - q[1]) / 1.45) ** 2 > 1 for q in pa):
            pa.append((x, y, math.pi / 2, 0, float(np.clip(r.normal(.98, .05), .86, 1.07)) * kork))
    return pa


def vara(puut):
    """Pienin sallittu etäisyys puun rungosta: lumisten oksien reuna ja poron kylki."""
    return np.maximum(.8, .155 * puut[:, 3] + .30)


def piilossa(X, puut, silma):
    """Onko piste kamerasta katsoen kuusen takana."""
    X = np.atleast_2d(X)
    d = X - silma
    u = ((puut[None, :, :2] - silma) * d[:, None]).sum(-1) / (d * d).sum(-1)[:, None]
    si = np.abs((puut[None, :, 0] - silma[0]) * d[:, None, 1] - (puut[None, :, 1] - silma[1]) * d[:, None, 0]) / np.hypot(*d.T)[:, None]
    return ((si < .15 * puut[:, 3]) & (u > .3) & (u < 1)).any(1)


def aukot(puut, y0, x0, x1, syva=11.0, silma=None):
    """Aukot metsän reunassa: suorat, jotka mahtuvat puiden välistä. [(suu, perä, vara reunoille)] väljimmästä alkaen."""
    eh, R = [], vara(puut)
    for x in np.arange(x0, x1, .5):
        for dx in np.arange(0, 15, 1.0):
            a, b = np.array([x, y0]), np.array([x + dx, y0 + syva])
            d = b - a
            u = np.clip(((puut[:, :2] - a) @ d) / (d @ d), 0, 1)
            eh.append((float((np.hypot(*(puut[:, :2] - a - u[:, None] * d).T) - R).min()), a, b))
    out = []
    for v, a, b in sorted(eh, key=lambda q: -q[0]):
        if v > .9 and all(abs(a[0] - c[0]) > 4.5 for c, _, _ in out):
            out.append((a, b, v))
    if silma is not None:                                                               # aukosta käännytään lähimpien kuusten taakse, pois näkyvistä
        gx, gy = np.meshgrid(np.arange(x0 - 5, x1 + 5, .8), np.arange(y0 + 3, y0 + 16, .8))
        G = np.column_stack([gx.ravel(), gy.ravel()])
        G = G[piilossa(G, puut, silma) & piilossa(G + [.8, 0], puut, silma) & ((np.hypot(G[:, None, 0] - puut[:, 0], G[:, None, 1] - puut[:, 1]) - R).min(1) > .4)]
        uusi = []
        for a, b, v in out:
            d = G - a
            u = np.clip(((puut[None, :, :2] - a) * d[:, None]).sum(-1) / (d * d).sum(-1)[:, None], 0, 1)
            va = (np.hypot(a[0] + u * d[:, :1] - puut[:, 0], a[1] + u * d[:, 1:] - puut[:, 1]) - R).min(1)
            k = np.hypot(*d.T) + np.where(va > .4, 0, 1e3) + 2 * np.abs(d[:, 0] / d[:, 1] - .5)
            j = int(np.argmin(k))
            uusi.append((a, G[j], min(v, va[j])) if k[j] < 900 else (a, b, v))
        out = uusi
    return out


RUNKO = (-1.0, .56, .42)                                                               # rungon keskiviiva perästä turpaan ja kahden kyljen yhteinen paksuus, m
VALI, TYONTO, JARRU = .50, 7.0, .6                                                                # tätä lähempänä kyljet työntyvät erilleen, m ja 1/s


def rungot(X, A, s):
    """Joka parin lyhin väli rungosta runkoon (kapseleina) ja sen suunta j -> i. Luku alle nollan = poro menee toisen läpi."""
    u = np.linspace(RUNKO[0], RUNKO[1], 7)
    P = X[:, None] + (u[:, None] * suunta(A)[:, None]) * s[:, None, None]                    # (n, 7, 2)
    E = P[:, None, :, None] - P[None, :, None, :]                                           # (n, n, 7, 7, 2)
    d = np.sqrt((E ** 2).sum(-1)).reshape(len(X), len(X), -1)
    k = d.argmin(-1)
    dm = np.take_along_axis(d, k[..., None], -1)[..., 0]
    N_ = np.take_along_axis(E.reshape(len(X), len(X), -1, 2), k[..., None, None], 2)[:, :, 0] / np.maximum(dm, 1e-6)[..., None]
    return dm - RUNKO[2] + np.eye(len(X)) * 99, N_


def juokse(t, pa, sykkeet, puut=None, saikky=None, siemen=5, pito=0.0):
    """Lauman radat. t: ruutujen hetket; pa: lähtöpaikat; sykkeet: hetket, joille laukka-askel osuu; saikky = (hetki, aukot): johtaja säikähtää ja säikähdys leviää.
    Palauttaa joka porolle X, A, v, ph (askelia), K (kallistus), ts (oma säikähdyshetki)."""
    r, n, p = np.random.default_rng(siemen), len(pa), 4
    dt = (t[1] - t[0]) / p
    tt = t[0] + dt * np.arange((len(t) - 1) * p + 1)
    syk = np.gradient(np.interp(tt, sykkeet, np.arange(len(sykkeet))), dt)                 # askelia sekunnissa
    syk = np.clip(syk, .9 * np.median(syk[:len(syk) // 3]), 1.08 * np.median(syk[:len(syk) // 3]))      # fermaatin venyttämä tahti ei hidasta laukkaa
    k = max(int(.15 / dt), 1)
    syk = np.convolve(np.pad(syk, k, "edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    X, A, s = np.array([q[:2] for q in pa], float), np.array([q[2] for q in pa], float), np.array([q[4] for q in pa])
    v, om, X0 = ASKEL * s * syk[0], np.zeros(n), X.copy()
    ts, maali, vai = np.full(n, 1e9), np.zeros((n, 2, 2)), np.zeros(n, int)
    if saikky:
        joht = int(np.argmax(X[:, 0] + .25 * X[:, 1]))
        d = np.hypot(*(X - X[joht]).T)
        ts = saikky[0] + np.clip(.72 * d / d.max() + r.normal(.06, .09, n), .04, .92)
        ts[joht] = saikky[0]
        kuorma = np.zeros(len(saikky[1]))
        for i in np.argsort(ts):                                                         # kukin valitsee aukon, johon se ehtii kaartaa; täyteen ei tungeta
            e = X[i] + suunta(A[i]) * v[i] * max(ts[i] - t[0], 0)                            # missä se on, kun se säikähtää
            hin = [abs(a[0] - e[0] - 2.5 - .45 * (a[1] - e[1])) + .55 * kuorma[j] + abs(r.normal(0, 1.5)) for j, (a, _, _) in enumerate(saikky[1])]
            j = int(np.argmin(hin))
            kuorma[j] += 1
            a, b, va = saikky[1][j]
            maali[i] = np.array([a, b]) + [r.uniform(-1, 1) * min(va, 1.4), 0]
    kaar, rohk, vir = r.uniform(1.3, 2.1, n), r.uniform(1.12, 1.38, n), r.uniform(0, 6.28, (n, 2))      # oma kaarre, oma vauhti, oma mutkittelu
    R = vara(puut) if puut is not None else None
    ulos = [X.copy()]
    for j in range(1, len(tt)):
        q = tt[j]
        h, sv = suunta(A), np.stack([np.cos(A), np.sin(A)], -1)                             # eteen ja sivulle (kulman kasvun puolelle)
        toivo = math.pi / 2 + .07 * np.sin(q * 1.1 + vir[:, 0]) + .05 * np.sin(q * 2.3 + vir[:, 1]) - pito * (X[:, 1] - X0[:, 1])
        w = S_(q, ts, ts + .12)
        if saikky:
            M_ = maali[np.arange(n), np.minimum(vai, 1)] - X
            vai = np.where((vai < 1) & (w > 0) & ((np.hypot(*M_.T) < 3.0) | (M_[:, 1] < .6)), 1, vai)
            M_ = maali[np.arange(n), vai] - X
            pa_ = np.arctan2(M_[:, 0], -M_[:, 1])
            pa_ = np.where((vai == 1) & (M_[:, 1] < 2.0), A, pa_)
            toivo = toivo + w * kulma(pa_ - toivo)
        D = X[None] - X[:, None]                                                           # i -> j
        et, si = (D * h[:, None]).sum(-1), (D * sv[:, None]).sum(-1)
        ell = np.sqrt((et / 2.7) ** 2 + (si / 1.35) ** 2) + np.eye(n) * 9
        lah = np.clip(1.45 - ell, 0, 1)
        vaisto = -(np.sign(si) * lah * 1.1).sum(1)
        esta = (np.clip(1.4 - ell, 0, 1) * (et > .4) * (np.abs(si) < 1.0)).max(1)            # joku on aivan edessä: hidastaa
        if puut is not None:
            Q = puut[None, :, :2] - X[:, None]
            qe, qs = (Q * h[:, None]).sum(-1), (Q * sv[:, None]).sum(-1)
            uh = (qe > -.5) & (qe < 9) & (np.abs(qs) < R + .7)
            pai = uh * (1 - np.clip(qe, 0, 9) / 9) * (1 - np.abs(qs) / (R + .7) * .5)
            b = pai.argmax(1)
            i_ = np.arange(n)
            vaisto = vaisto - np.where(qs[i_, b] >= 0, 1, -1) * pai[i_, b] * 3.2
        dr, Nr = rungot(X, A, s)
        jono = (np.clip((1.6 - dr) / 1.6, 0, 1) * np.clip(-(Nr * h[:, None]).sum(-1), 0, 1)).max(1) * w        # aukossa takana tuleva antaa edellä menevälle tilaa
        oma = np.clip(3.2 * kulma(toivo - A) + 1.6 * vaisto, -kaar, kaar)
        om += (oma - om) * min(dt / .13, 1)
        A = A + om * dt
        vt = ASKEL * s * syk[j] * (1 + w * (rohk - 1)) * (1 - .25 * esta) * (1 - JARRU * jono) * (1 - .10 * np.abs(om) / 2.1)
        v += np.clip(vt - v, -9 * dt, 6 * dt)
        X = X + suunta(A) * v[:, None] * dt
        d = np.hypot(D[..., 0], D[..., 1]) + np.eye(n) * 99                                 # viimeinen vara: kylki kylkeä vasten siirtyy sivuun
        X = X - (np.where(ell < .92, (.92 - ell) * 2.2, 0)[..., None] * D / d[..., None]).sum(1) * dt * 3
        X = X - (np.maximum(1.30 - d, 0)[..., None] * D / d[..., None]).sum(1) * min(10 * dt, .4)
        dr, Nr = rungot(X, A, s)                                                           # rungot eivät mene toistensa läpi: kylki työntää kylkeä sivulle ennen kosketusta
        X = X + (np.maximum(VALI - dr, 0)[..., None] * Nr).sum(1) * min(TYONTO * dt, .5)
        if puut is not None:
            Q = X[:, None] - puut[None, :, :2]
            d = np.hypot(Q[..., 0], Q[..., 1])
            X = X + (np.maximum(R + .25 - d, 0) / d)[..., None].clip(0, .5).__mul__(Q).sum(1) * min(12 * dt, 1)
        ulos.append(X.copy())
    X = np.array(ulos)
    m = int(.10 / dt)                                                                    # pieni tasoitus, sitten suunta ja vauhti kuljetusta matkasta
    ker = np.hanning(2 * m + 3)[1:-1]
    ker /= ker.sum()
    jat = np.concatenate([X[:1] - (X[1:2] - X[:1]) * np.arange(m, 0, -1)[:, None, None], X, X[-1:] + (X[-1:] - X[-2:-1]) * np.arange(1, m + 1)[:, None, None]])
    X = np.stack([[np.convolve(jat[:, i, a], ker, "valid") for a in (0, 1)] for i in range(n)]).transpose(2, 0, 1)
    V = np.gradient(X, dt, axis=0)
    vv, AA = np.hypot(V[..., 0], V[..., 1]), np.unwrap(np.arctan2(V[..., 0], -V[..., 1]), axis=0)
    v0 = ASKEL * s * syk[:, None]
    g = np.sqrt(np.clip(vv / v0, .5, 1.6))                                                 # kiihtyessä askel pitenee ja tihenee yhtä aikaa
    rate = vv / (ASKEL * s * g)
    ph = np.vstack([np.zeros(n), np.cumsum((rate[1:] + rate[:-1]) / 2 * dt, 0)])
    ph += float(np.interp(tt[0], sykkeet, np.arange(len(sykkeet)))) % 1 + r.normal(0, .13, n)     # askel osuu neljäsosille, jokainen vähän omalla tavallaan
    kie = np.clip(np.gradient(AA, dt, axis=0) / np.maximum(rate, .5), -1, 1)                   # kääntyy näin paljon askelta kohti
    K = np.clip(.45 * np.arctan(vv * np.gradient(AA, dt, axis=0) / 9.81), -.30, .30)
    m = max(int(.08 / dt), 1)
    K = np.stack([np.convolve(np.pad(K[:, i], m, "edge"), np.ones(2 * m + 1) / (2 * m + 1), "valid") for i in range(n)], 1)
    return [dict(X=X[::p, i], A=AA[::p, i], v=vv[::p, i], ph=ph[::p, i], g=g[::p, i], K=K[::p, i], kie=kie[::p, i], ts=ts[i]) for i in range(n)]


# ---------- mittaus ----------

def mittaa(t, rad, koot, puut, L=None, lepo=None, silma=np.array([.4, -5.5])):
    """Luvut: puut, välit, tukisorkan liuku, kääntymisen alun hajonta."""
    X = np.stack([q["X"] for q in rad], 1)
    out, raja = {}, .012                                                                 # sorkka on maassa, kun se on alle 12 mm pohjasta
    if puut is not None:
        d = np.hypot(X[:, :, None, 0] - puut[:, 0], X[:, :, None, 1] - puut[:, 1])
        out["puuhun m"], out["oksiin m"] = float(d.min()), float((d - .155 * puut[:, 3]).min())
    d = np.hypot(X[:, :, None, 0] - X[:, None, :, 0], X[:, :, None, 1] - X[:, None, :, 1]) + np.eye(X.shape[1]) * 99
    out["väli m"] = float(d.min())
    dr = np.stack([rungot(q, a, np.asarray(koot, float))[0] for q, a in zip(X, np.stack([q["A"] for q in rad], 1))])
    out["runkojen väli m"], out["pareja läpi"], out["pariruutuja läpi"] = round(float(dr.min()), 2), int((dr < 0).any(0).sum() // 2), int((dr < 0).sum() // 2)
    out["vauhti m/s"] = [round(float(q), 1) for q in np.percentile([q["v"] for q in rad], (5, 50, 95))]
    out["askelia/s"] = round(float(np.median([np.diff(q["ph"]).mean() / (t[1] - t[0]) for q in rad])), 2)
    alku = []
    for q in rad:
        if q["ts"] < 1e8:
            i0 = int(np.searchsorted(t, min(x["ts"] for x in rad)))
            w = np.flatnonzero(np.abs(np.gradient(q["A"], t))[i0:] > .6)
            if len(w):
                alku.append(t[i0 + w[0]])
    if alku:
        out["metsässä lopussa"] = round(float((X[-1, :, 1] > 65).mean()), 2)
        out["puiden takana lopussa"] = round(float(piilossa(X[-1], puut, silma).mean()), 2)
        out["kääntymisen alut s"], out["kääntyviä"] = round(float(np.ptp(alku)), 2), len(alku)
    if L is not None:
        liu, tt = [], np.arange(t[0], t[-1], 1 / 240)
        sor = [s for s, _ in jalat(lepo)]
        for q, s in zip(rad, koot):
            f = lambda k: np.interp(tt, t, q[k])
            A, ph, g = f("A"), f("ph") % 1 * 24, f("g")
            xy = np.stack([np.interp(tt, t, q["X"][:, a]) for a in (0, 1)], -1)
            i, u = ph.astype(int) % 24, (ph % 1)[:, None]
            for so in sor:
                T_ = [np.concatenate([a[:, so].mean(1), (a[:, so, 2].min(1) if a is L[0] else 0 * a[:, 0, 0])[:, None]], 1) for a in L]
                T_ = [a[i] * (1 - u) + a[(i + 1) % 24] * u for a in T_]
                c = T_[0] + T_[1] * (g - 1)[:, None] + T_[2] * f("kie")[:, None]
                w = xy + s * np.stack([c[:, 0] * np.cos(A) - c[:, 1] * np.sin(A), c[:, 0] * np.sin(A) + c[:, 1] * np.cos(A)], -1)
                no = np.hypot(*np.diff(w, axis=0).T) * 240
                liu.append(no[c[:-1, 3] < raja])
        out["liuku p50 p90 m/s"] = [round(float(q), 2) for q in np.percentile(np.concatenate(liu), (50, 90))]
    return out


if __name__ == "__main__":                                                            # Blenderissä: rakentaa otoksen, ei renderöi
    import sys
    import traceback
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    a = sys.argv[sys.argv.index("--") + 1:]
    loki = open(Path(a[0]) / "loki.txt", "w", buffering=1)
    try:
        import metsa as W
        import nayttamo as N
        import otos as O
        import tunturi as TU
        lista = {n: (t0, t1, f) for n, t0, t1, f in W.otokset()}
        muisti, vanha, puut = {}, TU.Tokka.__init__, W.kuuset

        def talteen(self, o, maa, *b, **k):
            vanha(self, o, maa, *b, **k)
            muisti["to"] = self

        def kuuset(*b, **k):
            muisti["P"] = puut(*b, **k)
            return muisti["P"]
        TU.Tokka.__init__, W.kuuset = talteen, kuuset
        for n in a[1].split(","):
            t0, t1, f = lista[n]
            o = O.Otos(t0, t1, N.FPS)
            f(o)
            to = muisti["to"]
            print(n, mittaa(o.t, to.p, [q["s"] for q in to.p], muisti["P"], to.askel, to.lepo), file=loki)
        print("VALMIS", file=loki)
    except Exception:
        print("VIRHE", traceback.format_exc(), file=loki)
