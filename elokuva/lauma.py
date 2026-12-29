"""Laukkaava porolauma: jokainen poro juoksee tallenteen laukkaa omassa vauhdissaan (juoksu.py), väistää muita ja kiertää puut kääntymällä. Mitään ei työnnetä sivuun eikä askelta venytetä.
Pelkkää numpyä: radat lasketaan etukäteen koko otokselle. Mittaus ilman renderöintiä: ./elokuva/aja.sh lauma.py build/elokuva/lauma_mit 200 m07,m16,m16b"""
import math

import numpy as np

S_ = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
kulma = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
suunta = lambda a: np.stack([np.sin(a), -np.cos(a)], -1)                               # mallissa pää on -y:ssä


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


def juokse(t, pa, puut=None, saikky=None, siemen=5, pito=0.0):
    """Lauman radat. t: ruutujen hetket; pa: lähtöpaikat; saikky = (hetki, aukot): johtaja säikähtää ja säikähdys leviää.
    Vauhti tulee jokaisen omasta tallenteesta, ja kääntyessä keho kiertyy maassa olevan sorkan varassa. Palauttaa joka porolle X, A, v, liike, u (aika omassa tallenteessaan) ja ts (oma säikähdyshetki)."""
    import juoksu as JU
    r, n, p = np.random.default_rng(siemen), len(pa), 4
    dt = (t[1] - t[0]) / p
    tt = t[0] + dt * np.arange((len(t) - 1) * p + 1)
    X, A, s = np.array([q[:2] for q in pa], float), np.array([q[2] for q in pa], float), np.array([q[4] for q in pa])
    li = [JU.Liike(JU.data(), "vanha", None, JU.KIERROT[r.integers(len(JU.KIERROT))] + ("P" if r.random() < .5 else ""), int(r.integers(200))) for _ in range(n)]
    oh = [q.ohjattu(k) for q, k in zip(li, s)]
    f0 = r.uniform(0, 60, n)
    om, X0 = np.zeros(n), X.copy()
    v = np.array([np.hypot(*o[:, :2].mean(0)) for o in oh])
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
    kaar, vir = r.uniform(1.3, 2.1, n), r.uniform(0, 6.28, (n, 2))                         # oma kaarre ja oma mutkittelu
    R = vara(puut) if puut is not None else None
    Xt, At, vt = [X.copy()], [A.copy()], [v.copy()]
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
        ell = np.sqrt((et / 3.0) ** 2 + (si / 1.55) ** 2) + np.eye(n) * 9
        vaisto = -(np.sign(si) * np.clip(1.5 - ell, 0, 1) * 1.2).sum(1)
        if puut is not None:
            Q = puut[None, :, :2] - X[:, None]
            qe, qs = (Q * h[:, None]).sum(-1), (Q * sv[:, None]).sum(-1)
            uh = (qe > -.5) & (qe < 9) & (np.abs(qs) < R + .7)
            pai = uh * (1 - np.clip(qe, 0, 9) / 9) * (1 - np.abs(qs) / (R + .7) * .5)
            b = pai.argmax(1)
            i_ = np.arange(n)
            vaisto = vaisto - np.where(qs[i_, b] >= 0, 1, -1) * pai[i_, b] * 3.2
        oma = np.clip(3.2 * kulma(toivo - A) + 1.6 * vaisto, -kaar, kaar)
        om += (oma - om) * min(dt / .13, 1)
        A = A + om * dt
        o = np.array([k[int(f + (q - t[0]) * JU.FPS) % len(k)] for k, f in zip(oh, f0)])
        u = o[:, :2] - om[:, None] * np.stack([-o[:, 3], o[:, 2]], 1)                       # kääntyy tukisorkan varassa
        V = np.stack([np.cos(A) * u[:, 0] - np.sin(A) * u[:, 1], np.sin(A) * u[:, 0] + np.cos(A) * u[:, 1]], 1)
        X = X + V * dt
        Xt.append(X.copy()), At.append(A.copy()), vt.append(np.hypot(*V.T))
    Xt, At, vt = np.array(Xt)[::p], np.array(At)[::p], np.array(vt)[::p]
    return [dict(X=Xt[:, i], A=At[:, i], v=vt[:, i], liike=li[i], u=f0[i] / JU.FPS + t - t[0], ts=ts[i]) for i in range(n)]


# ---------- mittaus ----------

def mittaa(t, rad, koot, puut, silma=np.array([.4, -5.5])):
    """Luvut: puut, välit, kääntymisen alun hajonta."""
    X = np.stack([q["X"] for q in rad], 1)
    out = {}
    if puut is not None:
        d = np.hypot(X[:, :, None, 0] - puut[:, 0], X[:, :, None, 1] - puut[:, 1])
        out["puuhun m"], out["oksiin m"] = float(d.min()), float((d - .155 * puut[:, 3]).min())
    d = np.hypot(X[:, :, None, 0] - X[:, None, :, 0], X[:, :, None, 1] - X[:, None, :, 1]) + np.eye(X.shape[1]) * 99
    out["väli m"] = float(d.min())
    dr = np.stack([rungot(q, a, np.asarray(koot, float))[0] for q, a in zip(X, np.stack([q["A"] for q in rad], 1))])
    out["runkojen väli m"], out["pareja läpi"], out["pariruutuja läpi"] = round(float(dr.min()), 2), int((dr < 0).any(0).sum() // 2), int((dr < 0).sum() // 2)
    out["vauhti m/s"] = [round(float(q), 1) for q in np.percentile([q["v"] for q in rad], (5, 50, 95))]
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
            np.savez(Path(a[0]) / f"{n}.npz", P=muisti["P"], t=o.t)                              # lauman siemenen haku ilman Blenderiä
            print(n, mittaa(o.t, to.p, [q["s"] for q in to.p], muisti["P"]), file=loki)
        print("VALMIS", file=loki)
    except Exception:
        print("VIRHE", traceback.format_exc(), file=loki)
