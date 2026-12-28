"""Kullervon tukka: suortuvat lepoasennossa. Lasketaan kerran projektin Pythonilla -> build/elokuva/keho/hius_<muoto>.npz. Aikuisen tukka on oikea, aitohiuksista mitattu malli (tee_oikea), jonka lähdetiedosto on kansiossa models/ct2hair/."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import keho as K

def tee(muoto="aikuinen", n=15000, m=12, siemen=4):
    k = K.lue_keho(muoto)
    mk = k["v"][:K.VARTALO_N, 1].max() / 1.747 if muoto == "lapsi" else 1.0
    kp = .80 if muoto == "lapsi" else 1.0
    v = k["v"].astype(float)
    luut, painot = K.lue_luusto(v)
    B = k["tahot"][k["ryhma"] == "body"]
    tri = np.concatenate([B[:, [0, 1, 2]], B[B[:, 3] >= 0][:, [0, 2, 3]]])
    nr = np.zeros_like(v)
    fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
    for i in range(3):
        np.add.at(nr, tri[:, i], fn)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12
    w = np.zeros(len(v))
    for i, p in painot["head"]:
        w[i] = p
    paa = w > .5
    top = v[paa & (np.arange(len(v)) < K.VARTALO_N), 1].max()
    kv = v[paa & (np.arange(len(v)) < K.VARTALO_N)]
    C = np.array([0, top - .105 * kp, (kv[:, 2].min() + kv[:, 2].max()) / 2 - .012])
    print("päälaki", top, "keskus", C, "z-ala", v[paa][:, 2].min(), v[paa][:, 2].max())
    c = v[tri].mean(1)
    d = (c - C)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    # hiusraja: otsalla korkealla, ohimolla mutka, niskassa alhaalla
    fz, sx = d[:, 2], np.abs(d[:, 0])
    raja = np.interp(fz, [-1, -.45, .05, .35, .62, .86, 1], [-.62, -.52, -.12, .22, .50, .60, .62])
    raja += .05 * np.sin(sx * 9)
    ok = (d[:, 1] > raja) & (w[tri].min(1) > .35)
    A = np.linalg.norm(fn, axis=1) * ok
    rng = np.random.default_rng(siemen)
    def juuret(q):
        t = rng.choice(len(tri), q, p=A / A.sum())
        a, b = rng.random(q), rng.random(q)
        s = a + b > 1
        a[s], b[s] = 1 - a[s], 1 - b[s]
        bc = np.stack([1 - a - b, a, b], 1)
        return (v[tri[t]] * bc[..., None]).sum(1), (nr[tri[t]] * bc[..., None]).sum(1)
    iho = np.arange(len(v)) < K.VARTALO_N
    puu = cKDTree(v[iho])
    nh = nr[iho]
    vh = v[iho]
    def kasvata(p, n0, L, epa, ylh, eteen):
        q = len(p)
        x = p + n0 * .001
        side = np.sign(p[:, 0] + rng.normal(0, .006, q))
        lap = muoto == "lapsi"
        # jakaus oikealla: päälaki kampautuu eteen ja hänen vasemmalle puolelleen, sivut alas ja taakse
        ylos = np.stack([.62 + .25 * rng.normal(0, 1, q), np.full(q, .30), .55 + 1.1 * eteen], 1)
        alas = np.stack([side * .25, np.full(q, -.9), np.full(q, -.35)], 1)
        k = ylh[:, None]
        d = n0 * (.42 + .36 * ylh)[:, None] + ylos * k + alas * (1 - k)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        ulos = [p.copy()]
        kih = rng.normal(0, 1, (q, 3)) * epa
        for i in range(1, m):
            s = i / (m - 1)
            g = np.array([0, -1.0, 0])
            gp_ = (.05 + .19 * s) * (1.25 if lap else 1.0) * (1 + .5 * eteen[:, None])
            r0, i0 = puu.query(x)
            ns = nh[i0]
            d = d - ns * np.clip((d * ns).sum(1), -1, 1)[:, None] * np.where(r0 < .02, .30, .06)[:, None]
            d = d * (1 - gp_) + g * gp_ + kih * (.085 if lap else .088)
            d += (.07 if lap else .06) * np.stack([np.sin(s * 7 + kih[:, 0] * 6), 0 * s + 0 * kih[:, 0], np.cos(s * 6 + kih[:, 1] * 6)], 1) * s
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            x = x + d * (L / (m - 1))[:, None]
            r, ix = puu.query(x)
            syv = ((x - vh[ix]) * nh[ix]).sum(1)
            var = (.002 + (.006 + .012 * ylh) * min(1, s * 2) + .003 * np.abs(kih[:, 2])) * kp
            tyonto = np.where(r < .05, np.clip(var - syv, 0, .03), 0)
            x = x + nh[ix] * tyonto[:, None]
            ulos.append(x.copy())
        return np.stack(ulos, 1)
    ng = 520
    ko = kp
    def pituus(p, q):
        d = (p - C) / (np.linalg.norm(p - C, axis=1, keepdims=True) + 1e-9)
        ylh = np.clip((d[:, 1] - .15) / .6, 0, 1)                      # päälaki pitkä, sivut ja niska lyhyet
        eteen = np.clip((d[:, 2] - .1) / .6, 0, 1) * ylh
        L = .024 + .060 * ylh + .014 * eteen
        if muoto == "lapsi":
            L = .050 + .055 * ylh + .010 * eteen
        return L * rng.uniform(.75 if muoto == "lapsi" else .58, 1.15, q) * (.85 if muoto == "lapsi" else 1.0), ylh, eteen
    gp, gn = juuret(ng)
    GL, gy, ge = pituus(gp, ng)
    G = kasvata(gp, gn, GL, 1.0, gy, ge)
    p, n0 = juuret(n)
    L0, y0, e0 = pituus(p, n)
    gi = cKDTree(gp).query(p, k=3)[1][np.arange(n), rng.choice(3, n, p=[.7, .2, .1])]
    S = kasvata(p, n0, (GL[gi] * .75 + L0 * .25) * rng.uniform(.85, 1.08, n), .6, y0, e0)
    s = np.linspace(0, 1, m)[None, :, None]
    lev = rng.normal(0, 1, (n, 1, 3)) * (.0045 if muoto == "lapsi" else .0055)
    kohde = G[gi] + (p - gp[gi])[:, None] * (1 - s) ** 1.2 + lev * np.sin(np.pi * np.clip(s * .92, 0, 1)) ** .7
    k_ = np.clip(s * 2.0, 0, 1) ** 1.2 * (rng.uniform(.55, .98, (n, 1, 1)) if muoto == "lapsi" else rng.uniform(.52, .97, (n, 1, 1)))      # löyhät tupsut: tiukat tupsut olivat olkea
    S = S * (1 - k_) + kohde * k_
    S[:, 0] = p
    # irtohiukset
    irti = rng.random(n) < .035
    S[irti] += (rng.normal(0, .006, (irti.sum(), 1, 3)) * s ** 1.4)
    # kulmakarvat
    def kulma(q=260):
        silma = {p_: luut[f"eye.{p_}"]["paa"] for p_ in "LR"}
        P = []
        for p_ in "LR":
            e = silma[p_]
            sg = np.sign(e[0])
            for _ in range(q):
                u = rng.random()
                x = e[0] + sg * (-.018 + u * .044)
                y = e[1] + .0215 + .0045 * np.sin(u * 2.6) - .006 * max(0, u - .7) / .3 + rng.normal(0, .0013) * (1.2 - u * .7)
                near = vh[(np.abs(vh[:, 0] - x) < .012) & (np.abs(vh[:, 1] - y) < .010)]
                z = near[:, 2].max() if len(near) else e[2] + .02
                a = np.array([x, y, z - .0005])
                dd = np.array([sg * (.75 + .3 * u), .55 * (1 - u) - .12, .22])
                dd /= np.linalg.norm(dd)
                L = rng.uniform(.0045, .008)
                P.append([a, a + dd * L * .55, a + dd * L + np.array([0, -.0008, -.0012])])
        return np.array(P)
    sav = rng.random(n) if muoto == "lapsi" else np.clip(.78 * rng.random(ng)[gi] + .22 * rng.random(n), 0, 1)      # sävy vaihtuu tupsuittain: joka hiuksella oma sävy oli pikselin kokoista kohinaa, joka välkkyi liikkeessä
    np.savez(K.KEHO / f"hius_{muoto}.npz", S=S.astype(np.float32), sav=sav.astype(np.float32), kulma=kulma().astype(np.float32))
    print("suortuvia", S.shape, "alin", S[..., 1].min())

def _pohja(muoto):
    """Pää, päänahan kolmiot ja hiusraja: sama kuin lyhyessä tukassa."""
    k = K.lue_keho(muoto)
    v = k["v"].astype(float)
    luut, painot = K.lue_luusto(v)
    B = k["tahot"][k["ryhma"] == "body"]
    tri = np.concatenate([B[:, [0, 1, 2]], B[B[:, 3] >= 0][:, [0, 2, 3]]])
    fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
    nr = np.zeros_like(v)
    for i in range(3):
        np.add.at(nr, tri[:, i], fn)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12
    w = np.zeros(len(v))
    for i, p in painot["head"]:
        w[i] = p
    kv = v[(w > .5) & (np.arange(len(v)) < K.VARTALO_N)]
    top = kv[:, 1].max()
    return k, v, luut, tri, fn, nr, w, np.array([0, top - .105, (kv[:, 2].min() + kv[:, 2].max()) / 2 - .012])


def tee_pitka(n=30000, m=14, siemen=4, ng=520, ylaraja=1.503):
    """Kaulaan ulottuva tukka, jakaus oikealla: Gallen-Kallelan Kullervo (Kullervon kirous, 1899), jota Niko pyysi 25.12.2026. ylaraja = korkeus, johon latvat päättyvät (olkapää 1,45, leuka 1,515).
    Joka suortuva kampautuu jakaukselta sivulle tai päälaelta taakse, laskeutuu päätä pitkin ja putoaa korvien alta vapaana. vap = kuinka vapaasti kohta heiluu (0 = kiinni päänahassa, 1 = latva)."""
    k, v, luut, tri, fn, nr, w, C = _pohja("aikuinen")
    rng = np.random.default_rng(siemen)
    d = v[tri].mean(1) - C
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    fz, sx = d[:, 2], np.abs(d[:, 0])
    raja = np.interp(fz, [-1, -.45, .05, .35, .62, .86, 1], [-.62, -.52, -.12, .22, .50, .60, .62]) + .05 * np.sin(sx * 9)
    A = np.linalg.norm(fn, axis=1) * ((d[:, 1] > raja) & (w[tri].min(1) > .35))
    k_t = v[tri].mean(1)
    A *= 1 + 1.6 * np.exp(-(np.linalg.norm(k_t - C - np.array([-.012, .074, -.052]), axis=1) / .030) ** 2) + .9 * np.exp(-((k_t[:, 0] + .028) / .014) ** 2) * (k_t[:, 2] > C[2] - .05) * (k_t[:, 1] > C[1])      # päälaella ja jakauksella hiukset lähtevät eri suuntiin: tiheämpään, ettei päänahka paista
    reuna = np.clip((d[:, 1] - raja) / .17, 0, 1)                                    # hiusraja harvenee otsalla: tiheä reuna teki siitä peruukin
    A *= np.where(fz > .30, .10 + .90 * reuna ** 1.3, 1.0)
    vh, nh = v[:K.VARTALO_N], nr[:K.VARTALO_N]
    puu = cKDTree(vh)
    JAK, LAKI = -.028, C + np.array([-.012, .074, -.052])
    def juuret(q):
        t = rng.choice(len(tri), q, p=A / A.sum())
        a, b = rng.random(q), rng.random(q)
        s = a + b > 1
        a[s], b[s] = 1 - a[s], 1 - b[s]
        bc = np.stack([1 - a - b, a, b], 1)
        return (v[tri[t]] * bc[..., None]).sum(1), (nr[tri[t]] * bc[..., None]).sum(1)
    pe = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    def ominaisuudet(p):
        q = len(p)
        r = p - C
        puoli = np.where(p[:, 0] + rng.normal(0, .003, q) > JAK, 1.0, -1.0)
        otsa = (r[:, 2] > .066) & (np.abs(p[:, 0]) < .058)
        lyhyt = otsa & (rng.random(q) < np.where(puoli > 0, .48, .18))                                    # muutama suortuva otsalle, loput sivuun: kasvot jäävät auki
        kerros = np.clip(pe(r[:, 1], -.02, .09) * .75 + .25 * rng.random(q), 0, 1)     # päälaen hiukset ovat päällimmäisinä
        return puoli, lyhyt, kerros
    def kasvata(p, n0, puoli, lyhyt, kerros, loppu, L, kih, askel=.008):
        q, r = len(p), p - C
        f = pe(r[:, 2], -.045, .015)
        oik = puoli < 0                                                              # jakauksen kapeampi puoli (hänen oikea) on korvan takana, leveä puoli putoaa poskelle: kasvot eivät ole tukan kehyksessä kuin kypärässä
        eteen = np.stack([puoli, .10 + 0 * f, np.where(oik, -.95, np.interp(r[:, 2], [0, .06, .10], [-.35, -.22, -.05]))], 1)
        taakse = p - LAKI
        taakse -= n0 * (taakse * n0).sum(1)[:, None]
        taakse /= np.linalg.norm(taakse, axis=1, keepdims=True) + .012
        d = eteen * f[:, None] + taakse * (1 - f)[:, None]
        d[lyhyt] = np.stack([puoli[lyhyt] * 1.35, 0 * r[lyhyt, 0] - .02, 0 * r[lyhyt, 0] + .30], 1)
        d -= n0 * (d * n0).sum(1)[:, None]
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        d += n0 * (.10 + .30 * np.exp(-((p[:, 0] - JAK) / .022) ** 2) * f)[:, None]
        x, X = p + n0 * .001, [p.copy()]
        for i in range(56):
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            yl = np.clip((x[:, 1] - C[1] + .01) / .085, 0, 1)
            g = (.26 - .215 * yl) * np.where(lyhyt, 1.4, 1.0)
            r0, i0 = puu.query(x)
            ns = nh[i0]
            d -= ns * (d * ns).sum(1)[:, None] * np.where(r0 < .030, .34 * yl + .10, .03)[:, None]          # päätä pitkin, korvien alta vapaana
            d = d * (1 - g[:, None]) + np.array([0, -1.0, 0]) * g[:, None] + kih * .030
            eri = np.stack([np.clip(np.abs(x[:, 0]) - np.interp(x[:, 1], [1.53, 1.62], [.071, .089]), 0, .05) * np.sign(x[:, 0]), 0 * g, np.clip(x[:, 2] - C[2] - np.where(lyhyt, .125, np.interp(x[:, 1], [1.60, 1.69], [.022, .075]) - np.where(oik, .034, 0)), 0, .05) + np.clip(x[:, 2] - C[2] + .118, -.05, 0)], 1)
            d -= eri * 14.0                                                    # tukka pysyy pään ympärillä: sivut korvien kohdalla, ei kasvojen edessä
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            x = x + d * askel
            r1, i1 = puu.query(x)
            syv = ((x - vh[i1]) * nh[i1]).sum(1)
            kaulus = pe(-x[:, 1], -1.535, -1.505) * .013                       # neuleen kaulus kaulan ympärillä
            var = (.0015 + .0075 * kerros) * min(1.0, (i + 1) / 5) + kaulus
            x = x + nh[i1] * np.where(r1 < .05, np.clip(var - syv, 0, .012), 0)[:, None]
            X.append(x.copy())
        X = np.stack(X, 1)
        s = np.concatenate([np.zeros((q, 1)), np.linalg.norm(np.diff(X, axis=1), axis=2).cumsum(1)], 1)
        ali = X[:, :, 1] < loppu[:, None]
        ix = np.where(ali.any(1), ali.argmax(1), X.shape[1] - 1)
        S = np.minimum(np.where(lyhyt, L, np.inf), s[np.arange(q), ix])
        out = np.empty((q, m, 3))
        for j in range(m):                                                         # tasavälein omaan pituuteensa asti
            t = S * j / (m - 1)
            h = np.clip((s < t[:, None]).sum(1), 1, s.shape[1] - 1)
            a, b = s[np.arange(q), h - 1], s[np.arange(q), h]
            u = np.clip((t - a) / np.maximum(b - a, 1e-9), 0, 1)[:, None]
            out[:, j] = X[np.arange(q), h - 1] * (1 - u) + X[np.arange(q), h] * u
        return out, S
    loppu = lambda p, haj: ylaraja + .034 * np.clip((p[:, 2] - C[2] + .03) / .09, 0, 1) + rng.normal(0, haj, len(p))
    gp, gn = juuret(ng)
    gu, gl, gk = ominaisuudet(gp)
    G, GS = kasvata(gp, gn, gu, gl, gk, loppu(gp, .013) + np.where(rng.random(ng) < .60, rng.uniform(.01, .095, ng), 0), rng.uniform(.045, .150, ng), np.clip(rng.normal(0, 1, (ng, 3)), -1.3, 1.3))
    # laine: tupsu kerrallaan, vapaassa osassa enemmän
    s = np.linspace(0, 1, m)
    ark = GS[:, None] * s
    va = np.clip((ark - .03) / .16, 0, 1)
    f1, a1 = rng.uniform(0, 6.283, (ng, 2)), rng.uniform(.003, .013, (ng, 2)) * np.where(gl, .4, 1)[:, None]
    la = rng.uniform(.085, .15, (ng, 1))
    for i in range(2):
        akseli = np.array([1.0, 0, 0]) if i == 0 else np.array([0, 0, 1.0])
        G += (a1[:, i, None] * va * (np.sin(ark / la * 6.283 + f1[:, i, None]) - np.sin(f1[:, i, None])))[..., None] * akseli
    p, n0 = juuret(n)
    pu, ly, ke = ominaisuudet(p)
    ehd = cKDTree(gp).query(p, k=9)[1]
    sama = (gu[ehd] == pu[:, None]) & (gl[ehd] == ly[:, None])
    pist = np.where(sama, 0, 100) + np.arange(9)[None] + rng.choice([0, 2.0, 4.0], (n, 9))
    gi = ehd[np.arange(n), pist.argmin(1)]
    ly, ke = gl[gi], .6 * gk[gi] + .4 * ke
    S, SS = kasvata(p, n0, gu[gi], ly, ke, G[gi, -1, 1] + rng.normal(0, .010, n), GS[gi] * rng.uniform(.75, 1.08, n), np.clip(rng.normal(0, .6, (n, 3)), -1, 1))
    s = s[None, :, None]
    lev = rng.normal(0, 1, (n, 1, 3)) * .0038
    kohde = G[gi] + (p - gp[gi])[:, None] * (1 - s) ** 1.3 + lev * np.sin(np.pi * np.clip(s * .80, 0, 1)) ** .7
    k_ = np.clip(s * 2.2, 0, 1) ** 1.2 * rng.uniform(.72, 1.0, (n, 1, 1))
    S = S * (1 - k_) + kohde * k_
    S[:, 0] = p
    irti = rng.random(n) < .045
    S[irti] += rng.normal(0, .012, (irti.sum(), 1, 3)) * s ** 1.4
    # latvat eivät ole kaulan eivätkä kauluksen sisällä
    for _ in range(2):
        r, i = puu.query(S[:, 2:].reshape(-1, 3))
        x = S[:, 2:].reshape(-1, 3)
        var = .003 + pe(-x[:, 1], -1.535, -1.505) * .013
        x = x + nh[i] * np.where(r < .05, np.clip(var - ((x - vh[i]) * nh[i]).sum(1), 0, .02), 0)[:, None]
        S[:, 2:] = x.reshape(n, m - 2, 3)
    ark = np.concatenate([np.zeros((n, 1)), np.linalg.norm(np.diff(S, axis=1), axis=2).cumsum(1)], 1)
    vap = np.clip((ark - .045) / .20, 0, 1)
    sav = np.clip((.78 * rng.random(ng)[gi] + .22 * rng.random(n)) * (.55 + .45 * ke), 0, 1)      # alemmat hiukset ovat tummempia
    kal = rng.normal(0, 1, (ng, 3))[gi]                                          # joka tupsu kääntyy valoon omalla tavallaan
    vanha = np.load(K.KEHO / "hius_aikuinen.npz")
    np.savez(K.KEHO / "hius_aikuinen.npz", S=S.astype(np.float32), sav=sav.astype(np.float32), vap=vap.astype(np.float32), kal=kal.astype(np.float32), kulma=vanha["kulma"])
    print("pitkä tukka", S.shape, "pituus", np.percentile(ark[:, -1], [5, 50, 95]).round(3), "alin", np.percentile(S[..., 1].min(1), [1, 50]).round(3))


def lue_ct(tiedosto, m=32):
    """CT2Hair-suortuvat (Shen ym. 2023): n, sitten joka hiukselle pisteiden määrä ja 7 lukua pisteelle (x, y, z millimetreinä, x ylös). Palauttaa tasavälisinä (n, m, 3)."""
    a = np.fromfile(tiedosto, np.int32)
    x, i, S, s = a.view(np.float32), 1, [], np.linspace(0, 1, m)
    for _ in range(int(a[0])):
        k = int(a[i])
        q = x[i + 1:i + 1 + 7 * k].reshape(k, 7)[:, :3].astype(float)
        i += 1 + 7 * k
        if k >= 5 and np.isfinite(q).all():
            d = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
            if d[-1] > 5:
                S.append(np.stack([np.interp(s * d[-1], d, q[:, c]) for c in range(3)], 1))
    return np.array(S)


def _asento(R0, A):
    """Vieraan tukan juuret R0 (mm, x ylös) meidän päänahkaan A (m): lähimmät pisteet molempiin suuntiin, 24 alkusuuntaa. Palauttaa muunnoksen (3x3, siirto)."""
    r = np.random.default_rng(0)
    P, Q = R0[r.choice(len(R0), 6000, replace=False)] / 1000, A[r.choice(len(A), 6000, replace=False)]
    tq, par, u = cKDTree(Q), None, np.array([1.0, 0, 0])
    for th in np.radians(np.arange(0, 360, 15)):
        f = np.array([0, np.cos(th), np.sin(th)])
        T = np.stack([np.cross(u, f), u, f])
        b = Q.mean(0) - (P @ T.T).mean(0)
        for _ in range(60):
            Y = P @ T.T + b
            (d1, i1), (d2, i2) = tq.query(Y), cKDTree(Y).query(Q)
            a, q, w = np.concatenate([P, P[i2]]), np.concatenate([Q[i1], Q]), np.concatenate([1 / (d1 + .004), 1 / (d2 + .004)])[:, None]
            w /= w.sum()
            ca, cq = (a * w).sum(0), (q * w).sum(0)
            U, S, Vt = np.linalg.svd(((a - ca) * w).T @ (q - cq))
            D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
            ko = float(np.clip(np.trace(np.diag(S) @ D) / ((a - ca) ** 2 * w).sum(), .82, 1.18))
            T = ko * Vt.T @ D @ U.T
            b = cq - T @ ca
        Y = P @ T.T + b
        e = (tq.query(Y)[0] ** 2).mean() ** .5 + (cKDTree(Y).query(Q)[0] ** 2).mean() ** .5
        if par is None or e < par[0]:
            par = (e, T, b)
    return par[1:]


def _tasavalein(S, m):
    d = np.concatenate([np.zeros((len(S), 1)), np.linalg.norm(np.diff(S, axis=1), axis=2).cumsum(1)], 1)
    L, out, r = d[:, -1], np.empty((len(S), m, 3)), np.arange(len(S))
    for j in range(m):
        t = L * j / (m - 1)
        h = np.clip((d < t[:, None]).sum(1), 1, S.shape[1] - 1)
        a, b = d[r, h - 1], d[r, h]
        u = np.clip((t - a) / np.maximum(b - a, 1e-9), 0, 1)[:, None]
        out[:, j] = S[r, h - 1] * (1 - u) + S[r, h] * u
    return out, L


def otsa_puhtaaksi(S, raja=7):
    """Yksinäinen hius otsan iholla näytti lähikuvassa arvelta (4K, 28.12.2026): sen paikalle tulee kopio viereisestä hiuksesta, joka kulkee muiden mukana. Palauttaa jokaiselle hiukselle, kenen muodon se saa."""
    n, m = S.shape[:2]
    e = (S[..., 2] > .105) & (S[..., 1] > 1.63) & (S[..., 1] < 1.718) & (np.abs(S[..., 0]) < .065)
    oma = np.repeat(np.arange(n), m)
    yksin = np.array([len(set(oma[q])) <= 3 for q in cKDTree(S.reshape(-1, 3)).query_ball_point(S[e], .004)])
    maara = np.bincount(np.argwhere(e)[yksin, 0], minlength=n)
    kenen, hyvat, pois = np.arange(n), np.flatnonzero(maara == 0), np.flatnonzero(maara >= raja)
    kenen[pois] = hyvat[cKDTree(S[hyvat, 0]).query(S[pois, 0])[1]]
    return kenen


def tee_oikea(lahde="models/ct2hair/Blowout.bin", suora=.55, sekaisin=.018, taakse=-4.0, m=18, siemen=4, ala=1.462):
    """Oikea tukka hius hiukselta (Niko 28.12.2026: "ei comb overia (...) joku valmis miehen pitkän tukan malli, joka sopii Gallen-Kallelan tyyliin").
    Lähde: CT2Hair, aitohiustukka "Blowout" tietokonetomografiasta (Shen ym. 2023, Meta, CC BY-NC 4.0, github.com/facebookresearch/CT2Hair). Malli muodolle: Kullervon kirous (1899): jakaus keskellä, otsa auki, isot loivat suortuvat, latvat ulospäin, vähän sekaisin.
    Juuret ovat samat kuin tee_pitka-tukassa. suora = kiharan loivennus, sekaisin = tupsujen poikkeama (m), taakse = kallistus asteina."""
    r, tied = np.random.default_rng(siemen), K.KEHO / "hius_aikuinen.npz"
    vanha = np.load(tied)
    juuri, kulma = vanha["S"][:, 0].astype(float), vanha["kulma"]
    n = len(juuri)
    k, v, luut, tri, fn, nr, w, _ = _pohja("aikuinen")
    vh, nh = v[:K.VARTALO_N], nr[:K.VARTALO_N]
    puu, pk = cKDTree(vh), vh[(vh[:, 1] > 1.6) & (np.abs(vh[:, 0]) < .1)]
    C = np.array([0, vh[:, 1].max() - .105, (pk[:, 2].min() + pk[:, 2].max()) / 2 - .012])
    pe = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    Q = lue_ct(lahde)
    T, b = _asento(Q[:, 0], juuri)
    a_ = np.radians(taakse)
    Q = ((Q / 1000) @ T.T + b - C) @ np.array([[1, 0, 0], [0, np.cos(a_), np.sin(a_)], [0, -np.sin(a_), np.cos(a_)]]).T + C
    Q = Q[np.linalg.norm(np.diff(Q, axis=1), axis=2).sum(1) > .05]                             # lyhyet alushiukset pois
    d, i = cKDTree(Q[:, 0]).query(juuri, k=5)
    p = 1 / (d + .002)
    q = Q[i[np.arange(n), ((p / p.sum(1, keepdims=True)).cumsum(1) > r.random((n, 1))).argmax(1)]]
    S = q + (juuri - q[:, 0])[:, None]
    s, loiva = np.linspace(0, 1, S.shape[1]), S.copy()
    for _ in range(60):
        loiva[:, 1:-1] = .5 * loiva[:, 1:-1] + .25 * (loiva[:, :-2] + loiva[:, 2:])
    S = S * (1 - suora) + loiva * suora
    # kasvot auki: hiukset siirtyvät silmien ja poskien edestä sivuun ja ohimolta silmän taakse, joten ilme näkyy myös sivulta. Muutama ohut suortuva saa jäädä
    puoli = np.where(S[:, 8:24, 0].mean(1) > 0, 1.0, -1.0)
    h = (np.floor(q[:, 20] / .022).astype(np.int64) * [73856093, 19349663, 83492791]).sum(1) & 0xFFFFFFFF
    vapaa = (((h ^ (h >> 13)) * 0x45D9F3B) & 0xFFFF) / 0xFFFF < .035
    x, y, z = S[..., 0], S[..., 1], S[..., 2]
    lev = np.interp(y, [1.48, 1.53, 1.58, 1.625, 1.655, 1.69, 1.72], [.050, .060, .066, .064, .052, .026, 0.0]) * np.where(vapaa, .62, 1.0)[:, None]
    dx = np.maximum(lev - x * puoli[:, None], 0) * pe(z, C[2] + .030, C[2] + .062)
    S[..., 0] += gaussian_filter1d(dx, 2.2, axis=1, mode="nearest") * pe(s, 0, .16) * puoli[:, None]
    zr = np.interp(y, [1.48, 1.53, 1.56, 1.59, 1.62, 1.64, 1.66, 1.68, 1.70], [.088, .090, .094, .098, .103, .110, .128, .150, .30]) + (np.where(puoli < 0, .010, 0) + np.where(vapaa, .022, 0) + r.normal(0, .004, n))[:, None]
    S[..., 2] -= gaussian_filter1d(np.maximum(S[..., 2] - zr, 0), 2.0, axis=1, mode="nearest") * pe(s, 0, .14)
    # sekaisin: tupsut kääntyvät hieman eri suuntiin, vierekkäiset hiukset yhdessä
    fa, ks, mi = r.uniform(0, 6.283, (3, 3)), np.array([[95, 40, 20], [-30, 80, 60], [50, -55, 85.0]]), S[:, 14].copy()
    for c in range(3):
        S[..., c] += sekaisin * np.sin(mi @ ks[c] + fa[c, 0])[:, None] * pe(s, .15, 1.0) * [1.0, .5, .8][c]
    # ei pään, korvien eikä kaulan sisään: koko loppuhius siirtyy mukana, joten suortuva ei taitu
    kerros = r.random(n) * .7 + .3 * pe(juuri[:, 1], C[1] - .02, C[1] + .09)
    for _ in range(3):
        siir = np.zeros((n, 3))
        for j in range(1, S.shape[1]):
            S[:, j] += siir
            dd, ii = puu.query(S[:, j])
            var = (.0015 + .0085 * kerros) * min(1, j / 5) + pe(-S[:, j, 1], -1.535, -1.505) * .013
            t = np.where(dd < .05, np.clip(var - ((S[:, j] - vh[ii]) * nh[ii]).sum(1), 0, .03), 0)[:, None] * nh[ii]
            S[:, j] += t
            siir = siir * .80 + t * .80
    yli = S[..., 1] < (ala + r.normal(0, .010, n))[:, None]                                    # latvat eivät mene olkapäiden alle
    loppu = np.maximum(np.where(yli.any(1), yli.argmax(1), S.shape[1]), 6)
    for j in np.unique(loppu[loppu < S.shape[1]]):
        S[loppu == j] = _tasavalein(S[loppu == j][:, :j], S.shape[1])[0]
    S, L = _tasavalein(S, m)
    vap = np.clip((np.linspace(0, 1, m) * L[:, None] - .045) / .20, 0, 1)
    pi = np.concatenate([S[:, int(m * .35)], S[:, int(m * .7)], S[:, -1] * .7], 1)
    tu = cKDTree(pi[r.choice(n, 620, replace=False)]).query(pi)[1]                             # tupsut: sävy ja valoon kääntyminen
    sav = np.clip((.70 * r.random(620)[tu] + .30 * r.random(n)) * (.55 + .45 * kerros), 0, 1)
    kal, o = r.normal(0, 1, (620, 3))[tu], otsa_puhtaaksi(S)
    np.savez(tied, S=S[o].astype(np.float32), sav=sav[o].astype(np.float32), vap=vap[o].astype(np.float32), kal=kal[o].astype(np.float32), kulma=kulma)
    print("oikea tukka", S.shape, "pituus", np.percentile(L, [5, 50, 95]).round(3), "alin", np.percentile(S[..., 1].min(1), [1, 50]).round(3))


if __name__ == "__main__":
    import sys
    m_ = sys.argv[1:] or ["aikuinen", "lapsi"]
    if "aikuinen" in m_:
        tee("aikuinen", n=2000, m=11)                 # kulmakarvat
        tee_pitka()                                    # juuret
        tee_oikea()
    if "lapsi" in m_:
        tee("lapsi", n=15000, siemen=6)
