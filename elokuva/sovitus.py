"""Asento Kullervon OIKEALLA vaatteisella keholla ilman Blenderiä: mikä menee minkä läpi ja miltä se näyttää, sekunneissa.
Syy: 27.12.2026 kesän istuminen sovitettiin arvatuilla säteillä, ja kyynärvarret olivat 8 cm reisien sisällä. Uusi asento mitataan ja katsotaan aina tällä ennen kuin se menee kohtaukseen, ja lopuksi Blenderissä (mittaa.py, LÄPI-rivit).

./elokuva/aja.sh sovitus.py build/elokuva/asennot/keho 100                      vie kehon mitat (kapselit ja verkot) tiedostoon; uudestaan vain, jos hahmo tai vaatteet muuttuvat
python elokuva/sovitus.py tallenne ulos.jpg 13_05@19.2:23.2 [istuin lattia]     tallenteen pätkä hänen kehollaan kolmesta suunnasta ja läpimenot; istuin ja lattia (m), jos hän istuu
python elokuva/sovitus.py varjo ulos.jpg                                        isän varjon tulo kesällä 0,1 s välein (kesa.IsanVarjo): varjo piirretään auki lampusta pinnalle ja sieltä kameraan ennen renderöintiä
Koodista: taulu(e) = {(osa, kohde): (syvyys m, ruutu)}, nayta(taulu), piirra(e, ruutu, kamera, kohde, mm), sovita_kasi(e, ruutu, puoli, toive) hakee käsivarren, joka koskettaa muttei mene läpi. e = liike.Esitys (AS.istuva, Kavely...)."""
import math
import pickle
import sys
from pathlib import Path

import numpy as np

KEHO = Path("build/elokuva/asennot/keho")
NS, NF = 14, 36                                                                        # lapaisy.Kapselit: säteiden ruudukko
KASI = ("sormet", "kämmen", "kyynärvarsi")
KOHTEET = ("reisi.L", "reisi.R", "sääri.L", "sääri.R", "vartalo")
VARI = dict(keho=(150, 185, 225), neule=(170, 105, 45), housut=(70, 66, 64), kengat=(60, 80, 110))


def vie(ulos):
    """Blenderissä: samat kapselit kuin lapaisy.Pikamittarissa ja verkot painoineen."""
    import bpy                                                                          # noqa: F401
    import kesa
    import lapaisy as Lp
    from otos import Otos
    h = kesa.mies(Otos(700.0, 700.5, 24), 2)
    k, U = Lp.Kapselit(h), []
    for ob in [h.ob, *h.vaatteet]:
        laji = ob.name.split("_", 1)[1]
        if laji not in VARI:
            continue
        v, w = np.empty(len(ob.data.vertices) * 3, np.float32), np.zeros((len(ob.data.vertices), len(k.luut)), np.float32)
        ob.data.vertices.foreach_get("co", v)
        g = [k.ix.get(q.name, k.ix["head"] if q.name in h.luut else -1) for q in ob.vertex_groups]
        for i, q in enumerate(ob.data.vertices):
            for x in q.groups:
                if x.group < len(g) and g[x.group] >= 0:
                    w[i, g[x.group]] += x.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        j = np.argsort(-w, 1)[:, :5]
        U.append((laji, v.reshape(-1, 3), j, np.take_along_axis(w, j, 1), np.array([(p.vertices[0], p.vertices[a], p.vertices[a + 1]) for p in ob.data.polygons for a in range(1, len(p.vertices) - 1)])))
    pickle.dump(dict(v=k.v, o=k.o, j=k.j, w=k.w, luut=k.luut, kaps=k.kaps, hiha=k.hiha, pohja=h.pohja, verkot=U), open(Path(ulos) / "keho.pkl", "wb"))


# ---------- ilman Blenderiä ----------

def _lataa():
    global D, IX, NRO, luut, hahmo, K, M, AS, C
    if "D" in globals():
        return
    import types
    from unittest.mock import MagicMock
    for m in ("bpy", "mathutils", "mathutils.bvhtree", "mathutils.kdtree", "bpy_extras", "bpy_extras.object_utils", "bmesh"):
        sys.modules.setdefault(m, MagicMock())
    import askel as AS
    import keho as K
    import liike as M
    D = pickle.load(open(KEHO / "keho.pkl", "rb"))
    luut = K.lue_luusto(K.lue_keho("aikuinen")["v"].astype(float))[0]
    hahmo = types.SimpleNamespace(luut=luut)                                             # kelpaa h:ksi: AS.istuva(o, hahmo, ...)
    C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])                                # kehon akselit -> Blender
    IX, NRO = {l: i for i, l in enumerate(D["luut"])}, {q: np.flatnonzero(D["o"] == q) for q in np.unique(D["o"])}


def matriisit(e):
    _lataa()
    G = K.taydenna(luut, e.G, e.n)
    P = K.nivelet(luut, G, e.L + np.array([0, D["pohja"], 0]))
    R = np.stack([np.einsum("ij,njk,kl->nil", C, G[l], C.T) for l in D["luut"]], 1)
    return R, np.stack([P[l] @ C.T for l in D["luut"]], 1) - np.einsum("nlij,lj->nli", R, np.array([luut[l]["paa"] for l in D["luut"]]) @ C.T)


def _pisteet(R, T, i, osa):
    ix = NRO[osa]
    w, j = D["w"][ix], D["j"][ix]
    return np.einsum("nk,nkab,nb->na", w, R[i][j], D["v"][ix]) + np.einsum("nk,nka->na", w, T[i][j])


def _syvyys(R, T, i, X, kohde):
    """Kuinka syvällä pisteet X ovat osan sisällä (m); negatiivinen = ilmaa."""
    paras = np.full(len(X), -1.0)
    for osa, luu, a, d, e, f, L, Ra, _ in D["kaps"]:
        if osa == kohde:
            q = (X - T[i, IX[luu]]) @ R[i, IX[luu]] - a
            s = q @ d / L
            m = np.flatnonzero((s >= 0) & (s < 1) & ((q * q).sum(1) < (L + .30) ** 2))
            x, y = q[m] @ e, q[m] @ f
            paras[m] = np.maximum(paras[m], Ra[(s[m] * NS).astype(int), ((np.arctan2(y, x) + np.pi) / (2 * np.pi) * NF).astype(int) % NF] - np.hypot(x, y))
    return paras


def _parit():
    v = {"L": "R", "R": "L"}
    return [(f"{a}.{p}", k) for p in "LR" for a in KASI for k in KOHTEET] + [(f"{a}.{p}", f"{b}.{v[p]}") for p in "LR" for a in KASI for b in KASI]


def taulu(e, ruudut=None):
    """Kädet reisiä, sääriä, vartaloa ja toisiaan vasten: {(osa, kohde): (syvin m, ruutu)}. Hiha (8 mm) antaa periksi, iho ei."""
    R, T = matriisit(e)
    out = {}
    for i in range(e.n) if ruudut is None else ruudut:
        X = {f"{a}.{p}": _pisteet(R, T, i, f"{a}.{p}") for a in KASI for p in "LR"}
        for a, b in _parit():
            d = float(_syvyys(R, T, i, X[a], b).max())
            if d > out.get((a, b), (-9,))[0]:
                out[a, b] = (d, i)
    return out


def nayta(t, raja=0.0):
    r = [f"{a} -> {b} {1000 * d:.0f} mm (ruutu {i})" for (a, b), (d, i) in sorted(t.items(), key=lambda q: -q[1][0]) if d > raja]
    print("LÄPI: " + "; ".join(r) if r else "Mikään ei mene läpi.")


def piirra(e, i, kamera, kohde, mm=40, koko=(420, 420)):
    """Oikea verkko kuvaksi: kamera ja kohde maailman koordinaatteina."""
    import cv2
    R, T = matriisit(e)
    W, H = koko
    kam, koh = np.array(kamera, float), np.array(kohde, float)
    f = (koh - kam) / np.linalg.norm(koh - kam)
    s = np.cross(f, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    y, X, V = np.cross(s, f), [], []
    for laji, v, j, w, F in D["verkot"]:
        p = np.einsum("nk,nkab,nb->na", w, R[i][j], v) + np.einsum("nk,nka->na", w, T[i][j])
        F = F[(np.linalg.norm(p[F] - p[np.roll(F, 1, 1)], axis=2).max(1) < .34) & (w.sum(1) > .5)[F].all(1)]                       # kehon apupisteet, joilla ei ole luuta, eivät kuulu kuvaan
        X.append(p[F]); V.append(np.tile(np.array(VARI[laji], float), (len(F), 1)))
    X, V = np.concatenate(X), np.concatenate(V)
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    q = X - kam
    z = q @ f
    u = np.stack([(q @ s) / np.maximum(z, .05) * mm / 36 * W + W / 2, H / 2 - (q @ y) / np.maximum(z, .05) * mm / 36 * W], -1)
    va = .45 + .44 * np.abs(n @ (np.array([-.4, -.6, .7]) / 1.005)) + .15 * np.maximum(0, -(n @ f))
    im = np.full((H, W, 3), 236, np.uint8)
    for a in np.argsort(-z.mean(1)):
        if z[a].min() > .05:
            cv2.fillConvexPoly(im, (np.clip(u[a], -2000, 4000) * 8).astype(np.int32), tuple(np.minimum(255, V[a] * va[a]).tolist()), 8, 3)
    return im


def sovita_kasi(e, i, p, toive, paino=(.3, 1, 6, 3), kosketa=True, varo_toista=True):
    """Yhden ruudun käsivarsi puolelle p: toive = (olkavarsi alas, sivulle, kyynärvarsi alas, sivulle) asteina. Hakee lähimmän asennon, jossa mikään ei mene läpi ja kyynärvarsi lepää (4 mm ilmaa).
    Palauttaa (kulmat, pahin läpimeno m, kyynärpää, ranne) kehon akseleissa; kosketuskohta viedään moottoriin (askel.POLVILLA)."""
    from scipy.optimize import minimize
    _lataa()
    sg, v = (1, "R") if p == "L" else (-1, "L")
    P = {l: x[i] for l, x in e.P().items()}
    S, E0, W0 = (P[f"{l}.{p}"] for l in ("upperarm01", "lowerarm01", "wrist"))
    su = lambda a, b: np.array([math.cos(a) * math.sin(b), -math.sin(a), math.cos(a) * math.cos(b)])
    x0 = np.radians(np.array(toive, float))

    def tee(x):
        q = object.__new__(M.Esitys)
        q.__dict__.update(e.__dict__)
        q.G, q.L, q.n = {l: g[i:i + 1].copy() for l, g in e.G.items()}, e.L[i:i + 1].copy(), 1
        E = S + np.linalg.norm(E0 - S) * su(x[0], sg * x[1])
        W = E + np.linalg.norm(W0 - E0) * su(x[2], sg * x[3])
        R1 = M.suunta_kierto((E0 - S)[None], (E - S)[None])
        R2 = M.suunta_kierto(np.einsum("nij,j->ni", R1, W0 - E0), (W - E)[None]) @ R1
        for l in q.G:
            if l.endswith("." + p) and l.startswith("upperarm"):
                q.G[l] = R1 @ q.G[l]
            elif l.endswith("." + p) and l.startswith(("lowerarm", "wrist", "finger", "metacarpal")):
                q.G[l] = R2 @ q.G[l]
        return q, E, W

    def hinta(x, kaikki=False):
        q, E, W = tee(x)
        R, T = matriisit(q)
        X = {a: _pisteet(R, T, 0, a) for a in [f"{a}.{q_}" for a in KASI for q_ in (p + v if varo_toista else p)]}
        h, kok, mx = 0.0, -1.0, -1.0
        for a, Y in X.items():
            for b in ([*KOHTEET, *([f"{c}.{v}" for c in KASI] if varo_toista else [])] if a.endswith(p) else [f"{c}.{p}" for c in KASI]):
                m = float(_syvyys(R, T, 0, Y, b).max())
                vara = .004 if a.startswith("kyyn") and b in KOHTEET else .012
                h, mx = h + max(0, m + vara) ** 2 * 4e4 + max(0, m + .002) * 30, max(mx, m)
                if a == f"kyynärvarsi.{p}" and b in KOHTEET[:4]:
                    kok = max(kok, m)
        h += (max(0, -.004 - kok) ** 2 * 2e3 if kosketa else 0) + .02 * sum(w * (a - b) ** 2 for w, a, b in zip(paino, x, x0))
        return (mx, E, W) if kaikki else h
    al = [x0 + np.array(q) for q in ((0, 0, 0, 0), (-.25, 0, .1, 0), (.2, .1, .2, -.1), (0, .3, 0, .2))]
    r = min((minimize(hinta, a, method="Nelder-Mead", options=dict(maxiter=320, xatol=2e-3, fatol=1e-5, initial_simplex=np.vstack([a, *(a + np.eye(4)[j] * .12 for j in range(4))]))) for a in al), key=lambda q: q.fun)
    return (np.degrees(r.x), *hinta(r.x, True))


def varjo(e, i, lamppu, pinnat, kamera, kohde, mm, koko=(960, 480), sade=.3, lisa=()):
    """Varjo niin kuin se syntyy: oikea keho, lamppu (paikka ja varjostimen säde) ja tasot, joille varjo lankeaa, kameran näkemänä. pinnat = [(neljä nurkkaa, (b, g, r)), ...], lähin viimeisenä; lisa = [(pisteet, tahot)] maailmassa, esim. tukka."""
    import cv2
    R, T = matriisit(e)
    W, H = koko
    L, kam, koh = (np.array(q, float) for q in (lamppu, kamera, kohde))
    f = (koh - kam) / np.linalg.norm(koh - kam)
    s = np.cross(f, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    y = np.cross(s, f)
    kuvaan = lambda q: np.stack([((q - kam) @ s) / ((q - kam) @ f) * mm / 36 * W + W / 2, H / 2 - ((q - kam) @ y) / ((q - kam) @ f) * mm / 36 * W], -1)
    K = [(np.einsum("nk,nkab,nb->na", w, R[i][j], v) + np.einsum("nk,nka->na", w, T[i][j]), F) for _, v, j, w, F in D["verkot"]] + list(lisa)
    im = np.full((H, W, 3), 205.0)
    for nurkat, vari in pinnat:
        N_ = np.array(nurkat, float)
        n = np.cross(N_[1] - N_[0], N_[2] - N_[0])
        m, pinta = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(pinta, (kuvaan(N_) * 8).astype(np.int32), 255, cv2.LINE_AA, 3)
        for p, F in K:
            c = ((N_[0] - L) @ n) / np.where(np.abs((p - L) @ n) < 1e-6, 1e-6, (p - L) @ n)
            q = L + (p - L) * c[:, None]
            ok = (c > 1) & ((q - kam) @ f > .15)
            u = np.clip(kuvaan(np.where(ok[:, None], q, koh)), -4000, 4000)
            for t in F[ok[F].all(1)]:
                cv2.fillConvexPoly(m, (u[t] * 8).astype(np.int32), 255, 8, 3)
        c = K[0][0].mean(0)
        a, b = np.linalg.norm(c - L), np.linalg.norm(N_.mean(0) - c)                      # puolivarjo levenee, kun hän on kaukana pinnasta
        m = cv2.GaussianBlur(m, (0, 0), max(.6, sade * b / a * mm / 36 * W / np.linalg.norm(N_.mean(0) - kam) * .5)) / 255.0
        o = (pinta / 255.0)[..., None]
        im = im * (1 - o) + np.array(vari, float) * (1 - .84 * m[..., None]) * o
    return im.astype(np.uint8)


def isan_varjo(ulos, vali=.1):
    """Kesän isän varjon koko tulo samoilla luvuilla kuin kohtauksessa: katsotaan liikkeenä, ei vain loppuasentona (Niko 27.12.2026)."""
    import types

    import cv2
    _lataa()
    import kesa as KE
    I, L, (hu, aa) = KE.IsanVarjo, KE.LAT, (KE.T("syke_huokaus"), KE.T("syke_aalto"))
    het = KE.lyonteja(hu - .5, aa - .2)[-5:]
    t = np.arange(het[0] - .5, het[-1] + .5, 1 / 24)
    o = types.SimpleNamespace(t=t, t0=t[0], t1=t[-1])
    e = AS.Tallenne(o, hahmo, lambda a, b: 0 * np.asarray(a, float) + L, "91_10", [*zip(het, [8.88, 9.79, 10.75, 11.75, 12.70][-len(het):]), (het[-1] + 30, 12.84)], I.SEISOO, I.KATSE, 12.80, peili=True, haara=lambda b: .08 * float(KE.S_(b, 11.8, 12.4)))
    x, y0, y1 = I.LEVY[0], I.LEVY[1] + .475, I.LEVY[1] - .475
    pinnat = [([(x, 0, L), (x, -1.35, L), (.46, -1.35, L), (.46, 0, L)], (120, 150, 175)), ([(x, y0, L + .03), (x, y1, L + .03), (x, y1, L + 2.08), (x, y0, L + 2.08)], (62, 140, 72))]
    lam = (*(I.LEVY[:2] - I.SUUNTA * I.ETAISYYS), I.LEVY[2] + I.KALTEVUUS * I.ETAISYYS)
    a, q = np.linspace(-math.pi / 2, math.pi / 2, 13)[:, None], np.linspace(0, 2 * math.pi, 24, endpoint=False)[None]
    V = np.stack([.096 * np.cos(a) * np.sin(q), .100 + .112 * np.sin(a) + 0 * q, .004 + .104 * np.cos(a) * np.cos(q)], -1).reshape(-1, 3) @ C.T          # kesa.lyhyt_tukka
    F = np.array([(k * 24 + b, k * 24 + (b + 1) % 24, (k + 1) * 24 + (b + 1) % 24) for k in range(12) for b in range(24)] + [(k * 24 + b, (k + 1) * 24 + (b + 1) % 24, (k + 1) * 24 + b) for k in range(12) for b in range(24)])
    r = []
    for i in range(0, e.n, max(1, round(vali * 24))):
        k = varjo(e, i, lam, pinnat, KE.KUVA_K[0] + np.array([-.10, .06, -.02]), KE.KUVA_K[1], 26.5, sade=I.SADE, lisa=[(V + C @ e.P()["head"][i], F)])[:, 420:620]
        cv2.putText(k, f"{t[i] - het[-1]:+.1f} s", (24, 16), 0, .42, (0, 0, 200), 1, cv2.LINE_AA)
        r.append(k)
    while len(r) % 11:
        r.append(r[0] * 0 + 255)
    cv2.imwrite(ulos, np.vstack([np.hstack(r[j:j + 11]) for j in range(0, len(r), 11)]))


def tallenne(ulos, nimi, a, b, istuin=None, lattia=0.0, n=6):
    """Tallenteen pätkä hänen kehollaan: edestä, sivulta ja etuviistosta."""
    import types

    import cv2
    _lataa()
    t = np.linspace(a, b, max(n, int((b - a) * 12)))
    o = types.SimpleNamespace(t=t, t0=a, t1=b)
    if istuin is not None:
        e = AS.istuva(o, hahmo, nimi, [(a, a), (b, b)], (0, 0), 0.0, istuin, lattia, kohta=(a + b) / 2, reisille=False)
    else:
        e = M.Esitys(luut, nimi, [(a, a), (b, b)], t, lukitse=False)
    nayta(taulu(e, range(0, e.n, 2)), .004)
    rivit = []
    for i in np.linspace(0, e.n - 1, n).astype(int):
        P = {k: v[i] for k, v in e.P().items()}
        c = C @ ((P["head"] + P["foot.L"] + P["foot.R"]) / 3 + [0, .05, 0])
        f = e.G["spine05"][i] @ np.array([0, 0, 1.0])
        k = math.atan2(f[0], f[2])
        r = []
        for su in (0, math.pi / 2, .7):
            d = np.array([math.sin(k + su), -math.cos(k + su), .12])
            r.append(piirra(e, i, c + 4 * d, c, 62, (320, 400)))
        cv2.putText(r[0], f"{nimi} {t[i]:.1f}", (6, 18), 0, .5, (0, 0, 200), 1, cv2.LINE_AA)
        rivit.append(np.vstack(r))
    cv2.imwrite(ulos, np.hstack(rivit))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if "--" in sys.argv:                                                                # Blenderissä
        import os
        import traceback
        ulos = Path(sys.argv[sys.argv.index("--") + 1])
        ulos.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("ELOKUVA", "koti")
        with open(ulos / "loki.txt", "w", buffering=1) as loki:
            try:
                vie(ulos)
                print("VALMIS", file=loki)
            except Exception:
                print("VIRHE", traceback.format_exc(), file=loki)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        if sys.argv[1] == "varjo":
            isan_varjo(sys.argv[2])
            sys.exit()
        n, _, r = sys.argv[3].partition("@")
        tallenne(sys.argv[2], n, *map(float, r.split(":")), *map(float, sys.argv[4:6]))
