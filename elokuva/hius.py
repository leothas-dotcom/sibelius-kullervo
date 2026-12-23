"""Kultaiset hiukset: suortuvat lepoasennossa. Lasketaan kerran projektin Pythonilla -> build/elokuva/keho/hius.npz."""
import numpy as np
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
        d = n0 * (.42 + .35 * ylh)[:, None] + ylos * k + alas * (1 - k)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        ulos = [p.copy()]
        kih = rng.normal(0, 1, (q, 3)) * epa
        for i in range(1, m):
            s = i / (m - 1)
            g = np.array([0, -1.0, 0])
            gp_ = (.05 + .17 * s) * (1.25 if lap else 1.0) * (1 + .5 * eteen[:, None])
            r0, i0 = puu.query(x)
            ns = nh[i0]
            d = d - ns * np.clip((d * ns).sum(1), -1, 1)[:, None] * np.where(r0 < .02, .30, .06)[:, None]
            d = d * (1 - gp_) + g * gp_ + kih * .085
            d += .07 * np.stack([np.sin(s * 7 + kih[:, 0] * 6), 0 * s + 0 * kih[:, 0], np.cos(s * 6 + kih[:, 1] * 6)], 1) * s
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
        L = .022 + .058 * ylh + .040 * eteen
        if muoto == "lapsi":
            L = .050 + .055 * ylh + .010 * eteen
        return L * rng.uniform(.75, 1.15, q) * (.85 if muoto == "lapsi" else 1.0), ylh, eteen
    gp, gn = juuret(ng)
    GL, gy, ge = pituus(gp, ng)
    G = kasvata(gp, gn, GL, 1.0, gy, ge)
    p, n0 = juuret(n)
    L0, y0, e0 = pituus(p, n)
    gi = cKDTree(gp).query(p, k=3)[1][np.arange(n), rng.choice(3, n, p=[.7, .2, .1])]
    S = kasvata(p, n0, (GL[gi] * .75 + L0 * .25) * rng.uniform(.85, 1.08, n), .6, y0, e0)
    s = np.linspace(0, 1, m)[None, :, None]
    lev = rng.normal(0, 1, (n, 1, 3)) * .0045
    kohde = G[gi] + (p - gp[gi])[:, None] * (1 - s) ** 1.2 + lev * np.sin(np.pi * np.clip(s * .92, 0, 1)) ** .7
    k_ = np.clip(s * 2.0, 0, 1) ** 1.2 * rng.uniform(.55, .98, (n, 1, 1))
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
    np.savez(K.KEHO / f"hius_{muoto}.npz", S=S.astype(np.float32), sav=rng.random(n).astype(np.float32), kulma=kulma().astype(np.float32))
    print("suortuvia", S.shape, "alin", S[..., 1].min())

if __name__ == "__main__":
    tee("aikuinen", n=17000)
    tee("lapsi", n=15000, siemen=6)
