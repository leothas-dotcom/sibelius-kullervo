"""Pojan kasvorigi: ARKitin 52 muotoa (sama nimistö kuin kasvojen liiketallenteissa: BEAT, iPhone, MediaPipe) suoraan MakeHuman-verkolla.
Lähde: MakeHuman Community, asset pack "Faceunits 01", tekijä Mika Suominen, lisenssi CC0, https://static.makehumancommunity.org/assets/assetpacks/faceunits01.html
(zip: https://files.makehumancommunity.org/functional/faceunits01.zip, puretaan kansioon PAKETTI). Kärkien numerointi on sama hm08 (19158 kärkeä) kuin projektissa, ripset, hampaat, kieli ja silmät mukana.

.venv/Scripts/python.exe osa2/kohtaus1/kasvorigi.py [muoto]  -> build/osa2/kasvot2/arkit52.npz: nimet, D[52, 19158, 3] (m, pojan mitoissa, MakeHuman-akselit), lepo (huulet yhteen levossa) ja kosketusten tiedot.
Käyttö (sama koodi projektin Pythonissa ja Blenderissä, pelkkä numpy):
    r = Rigi();  d = r.siirto({"mouthSmileLeft": .5, "mouthSmileRight": .5});  kärjet = r.v + d          # d sisältää kosketukset: luomet eivät mene toistensa eivätkä silmän läpi, huulet eivät jätä rakoa
    k = Kasvot(h);  k.aseta(painot)       # Blender: Poika8:n iho, ripset, kulmat, silmät, hampaat ja kieli yhdestä painojoukosta; kutsutaan joka ruudulle ennen renderöintiä
Painot ovat tallenteen omat arvot 0-1. Katse tulee eyeLook-arvoista: silmämuna pyörii oikeasti, luomet seuraavat."""
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "elokuva"), str(J / "osa2/kohtaus1")]
import keho as K                                                                          # noqa: E402
import poika8_muoto                                                                       # noqa: E402,F401

PAKETTI = J / "build/osa2/kasvot2/rigi/paketti/pura/targets/faceunits"; ULOS = J / "build/osa2/kasvot2/arkit52.npz"
LR = lambda *n: [f"{x}{p}" for x in n for p in ("Left", "Right")]
NIMET = ["browInnerUp", *LR("browDown", "browOuterUp"), *LR("eyeBlink", "eyeWide", "eyeSquint", "eyeLookUp", "eyeLookDown", "eyeLookIn", "eyeLookOut"), "cheekPuff", *LR("cheekSquint", "noseSneer"),
         "jawOpen", "jawForward", "jawLeft", "jawRight", "mouthClose", "mouthFunnel", "mouthPucker", "mouthLeft", "mouthRight", *LR("mouthSmile", "mouthFrown", "mouthDimple", "mouthStretch", "mouthPress", "mouthLowerDown", "mouthUpperUp"),
         "mouthRollLower", "mouthRollUpper", "mouthShrugLower", "mouthShrugUpper", "tongueOut"]
SILMA = {"Left": (14598, 14670), "Right": (14670, 14742)}
LUOMIVARA, HUULIVARA = -.0002, -.0002                                                      # kosketuksessa pinnat painuvat hiukan toisiinsa (m)
RAKO = (.0009, .0030)                                                                      # huulten rako, joka suljetaan kokonaan / jätetään ennalleen (m)


# ---------- rakentaminen (projektin Python) ----------
def pohja():
    """Verkko, jolle muodot on tehty: base.obj metreinä."""
    return np.array([[float(a) for a in r.split()[1:4]] for r in open(K.KEHO / "base.obj") if r.startswith("v ")]) * .1


def lue_muodot():
    D = np.zeros((len(NIMET), 19158, 3))
    for i, n in enumerate(NIMET):
        for r in open(PAKETTI / f"{n}.target"):
            if r[0] != "#" and r.strip(): a = r.split(); D[i, int(a[0])] = [float(x) * .1 for x in a[1:4]]
    return D


def mittoihin(D, b, v, sade=.028, k=350):
    """Muodot pohjaverkon päästä pojan päähän: joka kärjen ympäristön venymä (pään, silmäaukon ja suun koko ja suunta) mitataan pohjan ja pojan välillä, ja siirtymä muuttuu samalla venymällä."""
    from scipy.spatial import cKDTree
    m = np.flatnonzero(np.abs(D).max((0, 2)) > 0); s = np.linalg.norm(v[5399] - v[11998]) / np.linalg.norm(b[5399] - b[11998]); run = np.arange(K.VARTALO_N); run = run[b[run, 1] > b[m, 1].min() - .03]; et, j = cKDTree(b[run]).query(b[m], k); w = np.exp(-(et / sade) ** 2) + 1e-6
    X, Y = b[run][j], v[run][j]; X = X - (w[..., None] * X).sum(1, keepdims=True) / w.sum(1)[:, None, None]; Y = Y - (w[..., None] * Y).sum(1, keepdims=True) / w.sum(1)[:, None, None]; G = np.einsum("nk,nki,nkj->nij", w, X, X); H = np.einsum("nk,nki,nkj->nij", w, Y, X); la = .08 * np.trace(G, axis1=1, axis2=2)[:, None, None] * np.eye(3)
    A = np.linalg.solve(np.transpose(G + la, (0, 2, 1)), np.transpose(H + s * la, (0, 2, 1))).transpose(0, 2, 1); print("venymä (leveys, korkeus, syvyys): mediaani", np.median(A[:, [0, 1, 2], [0, 1, 2]], 0).round(3), "5-95 %", np.percentile(A[:, [0, 1, 2], [0, 1, 2]], [5, 95], 0).round(2).tolist())
    U = np.zeros_like(D); U[:, m] = np.einsum("nij,snj->sni", A, D[:, m]); return U


def naapurit():
    F = K.lue_keho("poika8"); F = F["tahot"][F["ryhma"] == "body"]; N = [set() for _ in range(K.VARTALO_N)]
    for f in F:
        f = [int(a) for a in f if a >= 0]
        for a, b in zip(f, f[1:] + f[:1]): N[a].add(b); N[b].add(a)
    return N, [[int(a) for a in f if a >= 0] for f in F]


def luomen_reunat(v, puoli, N):
    """Luomien reunat verkon omista renkaista: silmäkuopan pohjasta ulospäin 28 kärjen renkaat; ylä- ja alaluomen reuna on renkaan kapein kohta. Palauttaa ylä- ja alareunan kärjet sisänurkasta ulkonurkkaan ja luomialueen kärjet."""
    a, b = SILMA[puoli]; c = (v[a:b].min(0) + v[a:b].max(0)) / 2; S = {int(np.argmin(np.linalg.norm(v[:K.VARTALO_N] - (c - [0, 0, np.ptp(v[a:b, 2]) / 2]), axis=1)))}; kaikki, ren = set(S), [S]
    for _ in range(26): S = set().union(*(N[i] for i in S)) - kaikki; kaikki |= S; ren.append(S)
    jono = []
    for i in ren[19]:                                                                    # sarake: samaa verkon riviä pitkin renkaasta 15 renkaaseen 22
        s = [i]
        for q in range(18, 14, -1): s.insert(0, min(N[s[0]] & ren[q], key=lambda k: np.linalg.norm(v[k] - v[s[0]])))
        for q in range(20, 23): t = N[s[-1]] & ren[q]; s += [min(t, key=lambda k: np.linalg.norm(v[k] - v[s[-1]]))] if t else []
        jono.append(s)
    X = np.array([v[i] for i in ren[19]]); sis, ulk = X[np.argmin(np.abs(X[:, 0]))], X[np.argmax(np.abs(X[:, 0]))]; yla, ala = [], []
    ys, as_ = [], []
    for s in jono:
        p = v[s[4]]; t = (abs(p[0]) - abs(sis[0])) / (abs(ulk[0]) - abs(sis[0])); linja = sis[1] + (ulk[1] - sis[1]) * t
        if p[1] > linja: yla.append(min(s[1:7], key=lambda k: v[k, 1])); ys.append(s[1:7])
        else: ala.append(max(s[:5], key=lambda k: v[k, 1])); as_.append(s[:5])
    o1, o2 = np.argsort(np.abs(v[yla, 0])), np.argsort(np.abs(v[ala, 0])); return np.array(yla)[o1], np.array(ala)[o2], np.array(sorted(set().union(*ren[15:]))), c, np.array(ys)[o1], np.array(as_)[o2]


def rakenna(muoto="poika8", ulos=ULOS):
    from kasvokuva import pehmenna
    v = K.lue_keho(muoto)["v"].astype(float); b = pohja(); R0 = lue_muodot(); D = mittoihin(R0, b, v); ix = {n: i for i, n in enumerate(NIMET)}; N, F = naapurit(); d = dict(nimet=np.array(NIMET), v=v)
    for p in SILMA:                                                                       # katse: kuinka monta astetta silmämuna kääntyy, kun arvo on 1
        a, e = SILMA[p]; X = b[a:e] - (b[a:e].min(0) + b[a:e].max(0)) / 2; r = []
        for n in ("eyeLookUp", "eyeLookDown", "eyeLookIn", "eyeLookOut"): Y = X + R0[ix[n + p], a:e]; Y = Y - Y.mean(0) + X.mean(0); U, _, Vt = np.linalg.svd(Y.T @ X); M = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt; f = M @ [0, 0, 1.0]; r.append([np.degrees(np.arctan2(f[0], f[2])), np.degrees(np.arcsin(-f[1]))]); D[ix[n + p], a:e] = 0
        d[f"katse{p}"] = np.array(r); print("katse", p, "(sivulle, alas) asteina: ylös, alas, sisään, ulos", np.array(r).round(1).tolist())
        yla, ala, alue, c, ys, as2 = luomen_reunat(v, p, N); d.update({f"ylaS{p}": ys, f"alaS{p}": as2, f"yla{p}": yla, f"ala{p}": ala, f"kes{p}": c}); et = np.linalg.norm(v - c, axis=1); B = D[ix[f"eyeBlink{p}"]]; x = np.abs(v[:, 0]); dy = -B[yla, 1]; kr = np.clip(-B[:, 1] / np.maximum(np.interp(x, np.abs(v[yla, 0]), np.maximum(dy, 1e-4)), .001), 0, 1); d[f"nosto{p}"] = np.flatnonzero(kr > .01); d[f"nostoW{p}"] = kr[kr > .01]
        lu = alue[(et[alue] < .0235)]; d[f"luomi{p}"] = lu; print("luomet", p, "yläreuna", len(yla), "alareuna", len(ala), "aukko mm", ((v[yla, 1] - np.interp(np.abs(v[yla, 0]), np.abs(v[ala, 0]), v[ala, 1])) * 1000).round(1).tolist())
        kh = K.lue_keho("poika8"); la = "lr"[p == "Right"]; W, kk = [], []                                       # ripset: ala- ja yläripset verkon omista ryhmistä, tyvi sidotaan lähimpään saman luomen ihoon
        for o_, rivi in ((1, ala), (2, yla)):
            i = np.unique(kh["tahot"][kh["ryhma"] == f"helper-{la}-eyelashes-{o_}"]); i = i[i >= 0]; raja = (np.interp(np.abs(v[lu, 0]), np.abs(v[ala, 0]), v[ala, 1]) + np.interp(np.abs(v[lu, 0]), np.abs(v[yla, 0]), v[yla, 1])) / 2; oma = (v[lu, 1] > raja) == (o_ == 2); re = np.array([np.linalg.norm(v[rivi] - v[a_], axis=1).min() for a_ in lu]) < .0016
            e = np.where(oma & re, ((v[i][:, None] - v[lu][None]) ** 2).sum(-1), 9.0); w = np.exp(-(e - e.min(1, keepdims=True)) / .0012 ** 2) * (e < 8); W.append(w / w.sum(1, keepdims=True)); kk.append(i)
        d[f"ripsetN{p}"] = len(kk[0]); d[f"ripset{p}"], d[f"ripsetW{p}"] = np.concatenate(kk), np.concatenate(W).astype(np.float32)
    # silmämunan säde katseen suunnasta mitattuna (sarveiskalvo on pullollaan)
    q = K.lue_vaate(J / "build/elokuva/vaate/makehuman_system_assets_cc0/eyes/high-poly", v, K.lue_luusto(v)[1])["v"]; q = q[q[:, 0] > 0]; c = (q.min(0) + q.max(0)) / 2; d["munakes"] = np.array([c, c * [-1, 1, 1]]); X = q - c; r = np.linalg.norm(X, axis=1); th = np.degrees(np.arccos(X[:, 2] / (r + 1e-12))); as_ = np.arange(0, 181, 6.0); d["muna"] = np.stack([as_, [r[(np.abs(th - a) < 6)].max() if (np.abs(th - a) < 6).any() else np.median(r) for a in as_]]); print("silmän säde mm", (d["muna"][1][:10] * 1000).round(2))
    for i, p in enumerate(SILMA): lu = d[f"luomi{p}"]; X = v[lu] - d["munakes"][i]; r = np.linalg.norm(X, axis=1); th = np.degrees(np.arccos(X[:, 2] / r)); d[f"vali{p}"] = np.minimum(r - np.interp(th, *d["muna"]), .0006)
    # huulet: pehmennetyn pinnan reunapisteet, joten rako on sama kuin renderöidyssä kuvassa
    suu = (v[466] + v[557]) / 2; sk = v[7435, 0] / .02514; J_ = D[ix["jawOpen"]]; lah = np.flatnonzero((np.linalg.norm((v[:K.VARTALO_N] - suu) * [.55, 1, 1], axis=1) < .030)); u = -np.ones(len(v), int); u[lah] = np.arange(len(lah)); Fs = [[int(u[a]) for a in f] for f in F if all(u[a] >= 0 for a in f)]; S, _ = pehmenna(Fs, len(lah)); S = S.toarray(); P = S @ v[lah]; kyn = np.interp(np.abs(v[:, 0]) / sk, [0, .008, .014, .020], [.0150, .0145, .0125, .0117]); al = np.clip((-J_[:, 1] - kyn) / .002 + .5, 0, 1); osuus = S @ al[lah]
    edessa = P[:, 2] - suu[2] > np.interp(np.abs(P[:, 0]) / sk, [0, .012, .020, .026], [-.00515, -.00815, -.01465, -.02065]); xs = np.linspace(-.0205, .0205, 42) * sk; Y, A = [], []
    for x in xs:
        k = np.flatnonzero((np.abs(P[:, 0] - x) < .0011) & edessa & (np.abs(P[:, 1] - suu[1]) < .02)); y_, a_ = k[osuus[k] < .5], k[osuus[k] >= .5]
        if len(y_) and len(a_): Y.append(sorted(y_, key=lambda i: P[i, 1])[:6]); A.append(sorted(a_, key=lambda i: -P[i, 1])[:6])
    ok = [i for i in range(len(Y)) if len(Y[i]) == 6 and len(A[i]) == 6]; Y, A = np.array([Y[i] for i in ok]), np.array([A[i] for i in ok]); k_ = np.unique(np.r_[Y.ravel(), A.ravel()]); u2 = {a: i for i, a in enumerate(k_)}; d.update(suuK=lah, suuS=S[k_].astype(np.float32), suuY=np.vectorize(u2.get)(Y), suuA=np.vectorize(u2.get)(A)); print("huulten sarakkeita", len(Y), "x mm", (P[Y[:, 0], 0][[0, -1]] * 1000).round(1))
    ry, ra = P[Y[:, 0]], P[A[:, 0]]; et = lambda R: np.sqrt((((v[lah][:, None] - R[None]) * [.8, 1, 1]) ** 2).sum(-1)).min(1); fall = lambda e: np.exp(-(e / .0065) ** 2); d["huuliY"], d["huuliA"] = fall(et(ry)) * (1 - al[lah]), fall(et(ra)) * al[lah]
    ha = np.arange(14992, 15128); hv = v[ha]; d["hampaat"] = ha; d["hampaatD"] = np.stack([-.12 * hv[:, 0], 0 * hv[:, 0], -.0015 + 0 * hv[:, 0]], 1); print("hampaat x", np.abs(hv[:, 0]).max(), "suupieli x", np.abs(v[[7435, 712], 0]))      # lapsen hammaskaari on kapeampi: hampaat eivät näy suupielestä
    d["D"] = D.astype(np.float32); d["lepo"] = np.zeros((len(v), 3), np.float32); np.savez_compressed(ulos, **d); r = Rigi(ulos)
    for p in SILMA:                                                                       # räpäytys: arvo 1 = luomet täsmälleen yhdessä, ei alaluomen yli
        i = ix[f"eyeBlink{p}"]; yla = d[f"yla{p}"]; xy = np.abs(v[yla, 0]); W_ = np.linspace(.3, 1, 71); nolla = np.zeros_like(v); G = np.array([(lambda U, L: U[:, 1] - r._kohdalla(U, L))(r._reuna(D[i] * w_, d[f"ylaS{p}"], -1), r._reuna(nolla, d[f"alaS{p}"], 1)) for w_ in W_]) - LUOMIVARA; s = np.array([W_[np.argmax(g <= 0)] if (g <= 0).any() else 1.0 for g in G.T]); ok = (G[0] > .0015) & (-D[i, yla, 1] > .004); s = np.interp(xy, xy[ok], s[ok]); s = np.convolve(np.pad(s, 2, mode="edge"), [.1, .2, .4, .2, .1], "valid"); print("räpäytyksen matka", p, "kerroin", s.round(2).tolist())
        k = np.clip(-D[i, :, 1] / .002, 0, 1); D[i] *= (1 + (np.interp(np.abs(v[:, 0]), np.abs(v[yla, 0]), s) - 1) * k)[:, None]
    d["D"] = D.astype(np.float32); d["lepo"] = r.siirto({}).astype(np.float32); print("huulet levossa: siirtymä enintään mm", (np.abs(d["lepo"]).max() * 1000).round(2)); np.savez_compressed(ulos, **d); return d


# ---------- käyttö (projektin Python ja Blender) ----------
def _kierto(sivu, alas):
    a, b = np.radians(sivu), np.radians(alas); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]) @ np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])


class Rigi:
    def __init__(self, tie=ULOS): d = np.load(tie); self.d = {k: d[k] for k in d.files}; self.nimet = [str(n) for n in self.d["nimet"]]; self.ix = {n: i for i, n in enumerate(self.nimet)}; self.v = self.d["v"]; self.akt = np.flatnonzero(np.abs(self.d["D"]).max((0, 2)) > 0); self.Da = self.d["D"][:, self.akt].astype(float)

    def painot(self, w):
        """Sanakirja tai 52 arvon rivi (järjestys NIMET) riviksi."""
        if isinstance(w, dict): x = np.zeros(len(self.nimet)); [x.__setitem__(self.ix[n], a) for n, a in w.items()]; return x
        return np.asarray(w, float)

    def katse(self, w):
        """Silmämunien suunta asteina {puoli: (sivulle, alas)} eyeLook-arvoista."""
        w = self.painot(w); return {p: sum(w[self.ix[n + p]] * a for n, a in zip(("eyeLookUp", "eyeLookDown", "eyeLookIn", "eyeLookOut"), self.d[f"katse{p}"])) for p in SILMA}

    def katseeksi(self, w, katse):
        """Katse annettuna asteina (sivulle = hänen vasemmalleen +, alas +) tai {puoli: (sivulle, alas)}: korvaa eyeLook-arvot, luomet seuraavat samalla. Muotojen oma arvo 1 on vain 15 astetta sivulle ja 10-11 ylös ja alas."""
        w = self.painot(w).copy()
        for p in SILMA:
            s, a = katse[p] if isinstance(katse, dict) else katse; q = self.d[f"katse{p}"]
            for n, x in zip(("eyeLookUp", "eyeLookDown", "eyeLookIn", "eyeLookOut"), (a / q[0][1], a / q[1][1], s / q[2][0], s / q[3][0])): w[self.ix[n + p]] = max(0.0, x)
        return w

    def siirto(self, w, kosketus=True):
        """Kaikkien 19158 kärjen siirtymä (m). kosketus=False: pelkkä muotojen summa ja lepoasennon korjaus."""
        w = self.painot(w).copy()
        for p in SILMA: w[self.ix[f"eyeWide{p}"]] *= 1 - min(1, w[self.ix[f"eyeBlink{p}"]])                      # räpäytys sulkee silmän aina loppuun asti
        d = np.zeros((len(self.v), 3)); k = np.flatnonzero(w); d[self.akt] = np.tensordot(w[k], self.Da[k], 1) if len(k) else 0.0
        if not kosketus: return d + self.d["lepo"]
        for i, p in enumerate(SILMA): self._luomet(d, p, i, self.katse(w)[p])
        self._huulet(d, w); d[self.d["hampaat"]] += self.d["hampaatD"]; return d

    def _luomet(self, d, p, i, katse):
        q, v = self.d, self.v; yla, ala = q[f"yla{p}"], q[f"ala{p}"]; L = self._reuna(d, q[f"alaS{p}"], 1); U = self._reuna(d, q[f"ylaS{p}"], -1); lepo = v[yla, 1] - np.interp(np.abs(v[yla, 0]), np.abs(v[ala, 0]), v[ala, 1])
        h = np.maximum(LUOMIVARA + self._kohdalla(U, L) - U[:, 1], 0) * np.clip(lepo / .002, 0, 1)                    # yläluomi pysähtyy alaluomeen, missä se kulloinkin on
        if h.max() > 0: n = q[f"nosto{p}"]; d[n, 1] += np.interp(np.abs(v[n, 0]), np.abs(v[yla, 0]), h) * q[f"nostoW{p}"]
        lu = q[f"luomi{p}"]; f = _kierto(*katse) @ [0, 0, 1.0]
        for _ in range(2): X = v[lu] + d[lu] - q["munakes"][i]; r = np.linalg.norm(X, axis=1); th = np.degrees(np.arccos(np.clip(X @ f / r, -1, 1))); yli = np.maximum(np.interp(th, *q["muna"]) + q[f"vali{p}"] - r, 0); d[lu] += X / r[:, None] * yli[:, None]      # luomi liukuu silmän pinnalla
        k = q[f"ripset{p}"]; tyvi = q[f"ripsetW{p}"] @ d[lu]; nolla = np.zeros_like(d); n2 = int(q[f"ripsetN{p}"])                        # ripsen tyvi pysyy luomen näkyvässä reunassa
        for sa, m, me in ((q[f"alaS{p}"], slice(0, n2), 1), (q[f"ylaS{p}"], slice(n2, None), -1)): R0, R1 = self._reuna(nolla, sa, me), self._reuna(d, sa, me); x = np.abs(v[k[m], 0]); tyvi[m, 1] = np.interp(x, np.maximum.accumulate(np.abs(R0[:, 0])), R1[:, 1] - R0[:, 1])
        e = d[k] - tyvi; d[k] = tyvi + .35 * e * np.minimum(1, .003 / (np.linalg.norm(e, axis=1) + 1e-9))[:, None]

    def _reuna(self, d, S, me):
        """Luomen näkyvä reuna: joka sarakkeen ylin (me=1) tai alin (me=-1) kärki."""
        P = self.v[S] + d[S]; j = (me * P[..., 1]).argmax(1); return P[np.arange(len(S)), j]

    @staticmethod
    def _kohdalla(U, L): o = np.argsort(np.abs(L[:, 0])); return np.interp(np.abs(U[:, 0]), np.abs(L[o, 0]), L[o, 1])

    def _huulet(self, d, w):
        q = self.d; lah = q["suuK"]; P = q["suuS"] @ (self.v[lah] + d[lah]); Y, A = P[q["suuY"]], P[q["suuA"]]; yy, ya = Y[..., 1].min(1), A[..., 1].max(1); xy, xa = np.take_along_axis(Y[..., 0], Y[..., 1].argmin(1)[:, None], 1)[:, 0], np.take_along_axis(A[..., 0], A[..., 1].argmax(1)[:, None], 1)[:, 0]
        a = lambda *n: np.mean([w[self.ix[x]] for x in n]); pu = np.clip(max(a("mouthPressLeft", "mouthPressRight"), a("mouthRollLower", "mouthRollUpper"), a("mouthShrugLower")) * 2, 0, 1) * np.clip(1 - (a("jawOpen") - a("mouthClose")) / .12, 0, 1); r0, r1 = RAKO[0] + .0025 * pu, RAKO[1] + .0035 * pu      # puristus tarkoittaa, että huulet ovat yhdessä
        o = np.argsort(xa); g = yy - np.interp(xy, xa[o], ya[o]) - HUULIVARA; t = np.clip((g - r0) / (r1 - r0), 0, 1); t = t * t * (3 - 2 * t); c = np.clip(g - g * t, -.004, .004); c = np.convolve(np.pad(c, 2, mode="edge"), [.1, .2, .4, .2, .1], "valid")
        x0 = self.v[lah, 0]; xl = (q["suuS"] @ self.v[lah])[q["suuY"][:, 0], 0]; o = np.argsort(xl); cv = np.interp(x0, xl[o], c[o]); d[lah, 1] += cv * (.6 * q["huuliA"] - .4 * q["huuliY"])


class Kasvot:
    """Blender: painot Poika8:n kasvoille. Yksi muotoavain 'arkit' joka kasvo-osalla, kärjet lasketaan samalla Rigi-koodilla kuin tarkistuskuvat."""
    OSAT = {"keho": None, "silmat": "eyes/high-poly", "hampaat": "teeth/teeth_base", "kieli": "tongue/tongue01", "ripset": "eyelashes/eyelashes01", "kulmat": "eyebrows/eyebrow010"}

    def __init__(self, h, tie=ULOS):
        self.r, self.h, self.osat = Rigi(tie), h, []; assert np.abs(self.r.v - h.v).max() < 1e-4, "arkit52.npz on laskettu toiselle vartalolle: aja kasvorigi.py uudestaan"
        for ob in h.kasvot:
            n = ob.name.split("_")[-1]; sk = ob.data.shape_keys or ob.shape_key_add(name="Basis", from_mix=False).id_data
            for kb in sk.key_blocks[1:]: kb.value = 0.0
            kb = ob.shape_key_add(name="arkit", from_mix=False); kb.value = 1.0; co = np.empty(len(kb.data) * 3, np.float32); sk.key_blocks[0].data.foreach_get("co", co); self.osat.append((n, kb, co.reshape(-1, 3).astype(float), None if n == "keho" else self._sidos(self.OSAT[n])))

    def _sidos(self, kansio):
        """Osan kiinnitys kehon kärkiin: (I, W), siirtymä = summa W * d[I]."""
        V, tila = [], ""
        for x in open(next((J / "build/elokuva/vaate/makehuman_system_assets_cc0" / kansio).glob("*.mhclo")), encoding="utf8", errors="replace"):
            a = x.split()
            if not a or a[0][0] == "#": continue
            if a[0] in ("verts", "delete_verts"): tila = a[0]
            elif not a[0][0].isalpha() and tila == "verts": V.append([float(z) for z in a])
        return np.array([[int(z) for z in q[:3]] if len(q) >= 9 else [int(q[0])] * 3 for q in V]), np.array([q[3:6] if len(q) >= 9 else [1.0, 0, 0] for q in V])

    def aseta(self, w, d=None):
        import hahmo as H
        d = self.r.siirto(w) if d is None else d; ka = self.r.katse(w)
        for n, kb, co, si in self.osat:
            if n == "keho": e = d[self.h.kay]
            else: e = (d[si[0]] * si[1][..., None]).sum(1)
            if n == "silmat":
                X = co @ H.C
                for i, p in enumerate(SILMA): m = X[:, 0] > 0 if i == 0 else X[:, 0] <= 0; c = self.r.d["munakes"][i]; e[m] = (X[m] - c) @ _kierto(*ka[p]).T + c - X[m]
            kb.data.foreach_set("co", (co + e @ H.C.T).astype(np.float32).ravel())
        [ob.data.update() for ob in self.h.kasvot]


if __name__ == "__main__": rakenna(*sys.argv[1:2])
