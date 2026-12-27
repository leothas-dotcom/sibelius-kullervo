"""Miehen varjo pojan yllä ilman Blenderiä, oikeilla kehoilla: mitä varjo peittää ja milloin, ja koko tulo kuvasarjana kameroista. Katsotaan ennen renderöintiä.
.venv/Scripts/python.exe osa2/kohtaus2/varjo.py mittaa [t0 t1 väli]          taulukko: osa pojasta varjossa (0..1), koko kasvo, miehen paikka ja väli poikaan
.venv/Scripts/python.exe osa2/kohtaus2/varjo.py tarkista [ABC]               jalat, askelten hetket, kädet, rajaus ja paikka jokaisesta otoksesta
.venv/Scripts/python.exe osa2/kohtaus2/varjo.py kuva ulos.jpg E,G,H [väli]   kuvasarja kohtauksen kamerasta
.venv/Scripts/python.exe osa2/kohtaus2/varjo.py liike ulos.jpg A [n]         yhden otoksen poika arkkina kohtauksen kamerasta"""
import importlib.util
import math
import sys
import types
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "elokuva")]
import sovitus as SO

SO.KEHO = J / SO.KEHO; SO._lataa()
_s = importlib.util.spec_from_file_location("k2_liikkeet", J / "osa2/kohtaus2/liikkeet.py"); LI = importlib.util.module_from_spec(_s); _s.loader.exec_module(LI); OT, K, M = LI.OT, LI.K, LI.M
C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]); COS, SIN = math.cos(OT.KORKEUS), math.sin(OT.KORKEUS); PX = .005
HATTU = LI.hattu()


class Poika:
    """Pojan keho liikkuvana: kärjet joka ruudulta, osat lepoasennon korkeuden mukaan."""
    def __init__(self):
        k = K.lue_keho("poika8"); self.luut, pa = K.lue_luusto(k["v"].astype(float)); n = K.VARTALO_N; self.v = k["v"][:n].astype(float); F = k["tahot"][k["ryhma"] == "body"]; F = F[F.max(1) < n]; self.F = np.concatenate([F[:, [0, 1, 2]], F[F[:, 3] >= 0][:, [0, 2, 3]]])
        self.nimet = list(self.luut); W = np.zeros((n, len(self.nimet)), np.float32)
        for j, l in enumerate(self.nimet):
            for i, w in pa.get(l, []):
                if i < n: W[int(i), j] = w
        self.j = np.argsort(-W, 1)[:, :5]; self.w = np.take_along_axis(W, self.j, 1); self.w /= self.w.sum(1, keepdims=True) + 1e-9
        y, z, x = self.v[:, 1], self.v[:, 2], np.abs(self.v[:, 0]); L = self.luut; et = self._normaali(self.v)[:, 2] > .35; kasvo = (y > 1.165) & (y < 1.335) & (z > .075) & (x < .072) & et; vart = x < .20
        osa = lambda a, b, m=et: m & (y > a) & (y < b); si = L["eye.L"]["paa"][1]; po = L["lowerleg01.L"]["paa"][1]
        self.osat = dict(varpaat=(y < .05) & (z > .10), nilkat=osa(.05, .11), polvet=osa(po - .05, po + .05), reidet=osa(.50, .66), hartiat=osa(1.04, 1.12, et & vart & (x > .08)), leuka=kasvo & (y < 1.20), silmat=kasvo & (np.abs(y - si) < .015), paalaki=y > 1.35, kasvo=kasvo)
        self.vari = np.where((y[self.F].mean(1) > .30) & (y[self.F].mean(1) < .80) & (x[self.F].mean(1) < .3), 0, np.where((y[self.F].mean(1) < 1.13) & (y[self.F].mean(1) > .75) & (x[self.F].mean(1) < .33), 1, np.where((y[self.F].mean(1) > 1.29) | ((y[self.F].mean(1) > 1.2) & (z[self.F].mean(1) < .04)), 2, 3)))

    def _normaali(self, p):
        a, b, c = (p[self.F[:, i]] for i in range(3)); f = np.cross(b - a, c - a); n = np.zeros_like(p); [np.add.at(n, self.F[:, i], f) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

    def karjet(self, e, i):
        G = K.taydenna(self.luut, {l: g[i:i + 1] for l, g in e.G.items()}, 1); P = K.nivelet(self.luut, G, e.L[i:i + 1]); R = np.stack([G[l][0] for l in self.nimet]); T = np.stack([P[l][0] - G[l][0] @ self.luut[l]["paa"] for l in self.nimet])
        return (np.einsum("nk,nkab,nb->na", self.w, R[self.j], self.v) + np.einsum("nk,nka->na", self.w, T[self.j])) @ C.T


def mies_karjet(e, i):
    """Miehen verkot maailmassa: [(kärjet, tahot)], mukana hattu."""
    q = object.__new__(M.Esitys); q.__dict__.update(e.__dict__); q.G, q.L, q.n = {l: g[i:i + 1] for l, g in e.G.items()}, e.L[i:i + 1], 1; R, T = SO.matriisit(q); U = [(np.einsum("nk,nkab,nb->na", w, R[0][j], v) + np.einsum("nk,nka->na", w, T[0][j]), F) for _, v, j, w, F in SO.D["verkot"]]
    k = SO.IX["head"]; V, F = HATTU; return U + [(V @ C.T @ R[0, k].T + T[0, k], F)]


def siluetti(U, ym):
    """Miehen varjokuva auringosta katsottuna, hänen paikkansa ym kohdalla: maski, jossa x = sivu ja pysty = korkeus auringon säteitä vasten (m)."""
    m = np.zeros((640, 640), np.uint8)
    for p, F in U:
        u = np.stack([(p[:, 0] + 1.6) / PX, (p[:, 2] * COS - (p[:, 1] - ym) * SIN + 1.0) / PX], 1)
        for t in u[F if len(F) < 5000 else F[np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]) @ [0, COS, SIN] > 0]]: cv2.fillConvexPoly(m, (t * 16).astype(np.int32), 255, 8, 4)
    return m


def varjossa(m, p, ym):
    """Mitkä pisteistä p ovat varjossa; ym = miehen paikka polulla (aurinko on hänen takanaan)."""
    a, b = ((p[:, 0] + 1.6) / PX).astype(int), ((p[:, 2] * COS - (p[:, 1] - ym) * SIN + 1.0) / PX).astype(int); ok = (a >= 0) & (a < 640) & (b >= 0) & (b < 640) & (p[:, 1] < ym); r = np.zeros(len(p), bool); r[ok] = m[b[ok], a[ok]] > 0; return r


def otos(nimi, fps=24): q = OT.OTOKSET[nimi]; return types.SimpleNamespace(t=q["t"][0] + np.arange(int(round((q["t"][1] - q["t"][0]) * fps)) + 1) / fps)


def mittaa(t0=105.0, t1=117.0, vali=.1, tulosta=True):
    pk, r = Poika(), {}; h = types.SimpleNamespace(luut=pk.luut); osat = list(pk.osat); E = {}
    for t in np.arange(t0, t1 + 1e-6, vali):
        n = [x for x in "DEFGH" if OT.OTOKSET[x]["t"][0] <= t + 1e-6][-1]
        if n not in E: o = otos(n); E[n] = o, LI.esitys(n, o, h), LI.mies(o)
        o, e, em = E[n]; i = min(int(round((t - o.t[0]) * 24)), e.n - 1); p = pk.karjet(e, i); U = mies_karjet(em, i); ym = float(-em.L[i, 2]); s = siluetti(U, ym); v = varjossa(s, p, ym); A = np.concatenate([u for u, _ in U]); B = A[(A[:, 2] > .3) & (np.abs(A[:, 1]) < .5)]; pv = p[(p[:, 2] > .3)]
        vali_ = min([np.hypot(*(B[::7, :2] - x).T).min() for x in pv[::60, :2]]) if len(B) else 9.9; r[round(t, 2)] = dict({k: float(v[q].mean()) for k, q in pk.osat.items()}, mx=float(em.L[i, 0]), my=ym, vali=float(vali_), px=float(p[pk.osat["kasvo"], 0].mean()), pz=float(p[pk.osat["silmat"], 2].mean()), py=float(p[pk.osat["silmat"], 1].mean()))
    if tulosta:
        print("t      " + " ".join(f"{k[:7]:>7s}" for k in osat) + "   mies x,y      väli")
        for t, q in r.items(): print(f"{t:6.2f} " + " ".join(f"{q[k]:7.2f}" for k in osat) + f"   {q['mx']:+.2f} {q['my']:5.2f}   {q['vali']:.2f}")
    return r


def jalat(e, luut, t, maa, upotus, mus=None):
    """Kengän tai jalan alin kohta maahan nähden, kannan osumat ja luisto: kuinka kauas hitaampi kohta (kanta tai päkiä) ehtii siirtyä yhden tuen aikana."""
    P, n = e.P(), e.n
    for p in "LR":
        nil, var = P[f"foot.{p}"], P[f"toe2-1.{p}"]; kan = nil + e.G[f"foot.{p}"] @ np.array([0, -luut[f"foot.{p}"]["paa"][1], -.045]); m = lambda x: np.asarray(OT.korkeus(maa, x[:, 0], -x[:, 2])); ilma = np.minimum(kan[:, 1] - m(kan), var[:, 1] - luut[f"toe2-1.{p}"]["paa"][1] - m(var)) + upotus
        v = [np.gradient(x[:, [0, 2]], axis=0) for x in (kan, var)]; w = [np.linalg.norm(x, axis=1) for x in v]; h = np.where((w[0] < w[1])[:, None], v[0], v[1]); ma = (ilma < .02) & (np.minimum(*w) * 24 < .22); J_, a = [], None
        for i in range(n + 1):
            if i < n and ma[i]: a = i if a is None else a
            elif a is not None:
                if i - a >= 3: J_.append((a, i))
                a = None
        liu = [np.linalg.norm(np.cumsum(h[a:b], 0), axis=1).max() for a, b in J_]; osu = [round(float(t[i]), 2) for i in range(1, n) if ilma[i] < .012 <= ilma[i - 1] and ilma[max(0, i - 9):i].max() > .03]
        print(f"  jalka {p}: osuu maahan " + (str({x: int(round(1000 * (x - mus[np.abs(mus - x).argmin()]))) for x in osu}) + " (ero lähimpään soitettuun ms)" if mus is not None else str(osu)) + f", korkeus tuettuna {1000 * ilma[ma].min() if ma.any() else 0:.0f}..{1000 * ilma[ma].max() if ma.any() else 0:.0f} mm, luisto enintään {1000 * max(liu, default=0):.0f} mm, alin {1000 * ilma.min():.0f} mm")


def tarkista(nimet="ABCDEFGH"):
    """Mitat jokaisesta otoksesta: jalat maassa, askelten hetket, kädet irti vartalosta, paikka alussa ja lopussa, pysyykö hän rajauksessa."""
    from scipy.spatial import cKDTree
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); v0 = pk.v; W = np.zeros((len(v0), len(pk.nimet)), np.float32); np.put_along_axis(W, pk.j, pk.w, 1); osuus = lambda *a: W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(a)]].sum(1); kasi = {p: np.flatnonzero((W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(("wrist", "metacarpal", "finger", "lowerarm02")) and l.endswith("." + p)]].sum(1) > .6))[::4] for p in "LR"}; runko = np.flatnonzero(osuus("spine", "pelvis", "upperleg", "root") > .7); PALJE = .012      # vaatteen paksuus
    for nimi in nimet:
        q = OT.OTOKSET[nimi]; o = otos(nimi); e = LI.esitys(nimi, o, h); P = e.P(); r, n = np.stack([P["root"][:, 0], -P["root"][:, 2]], 1), e.n; print(f"== {nimi} {o.t[0]}-{o.t[-1]:.2f}  lantio alussa ({r[0, 0]:+.2f}, {r[0, 1]:+.2f}) lopussa ({r[-1, 0]:+.2f}, {r[-1, 1]:+.2f}), suunta alussa {math.degrees(math.atan2(*(e.G['spine05'][0] @ LI.Z)[[0, 2]])):.0f} lopussa {math.degrees(math.atan2(*(e.G['spine05'][-1] @ LI.Z)[[0, 2]])):.0f}")
        mus = np.array([x["t"] for x in LI.ASKELEET] if nimi in "AB" else OT.TYONNOT if nimi == "C" else OT.RYOPYT + OT.NAPPAYSPARIT); jalat(e, pk.luut, o.t, q["maa"], OT.JALKA, mus)
        if nimi in "EFGH": m = LI.mies(o); print("  mies:"); jalat(m, m.luut, o.t, "niitty", 0.0)
        al, kau, paikka = 9, 0, None
        for i in range(0, n, 4):
            x = pk.karjet(e, i); nn = pk._normaali(x); T = cKDTree(x[runko])
            for p in "LR": d, j = T.query(x[kasi[p]]); s = ((x[kasi[p]] - x[runko][j]) * nn[runko][j]).sum(1); d = np.where(s < 0, -d, d) - PALJE; al, paikka = (float(d.min()), (p, round(float(o.t[i]), 2))) if d.min() < al else (al, paikka); kau = max(kau, float(np.hypot(*(P[f"wrist.{p}"][i] - P[f"upperleg01.{p}"][i])[[0, 2]])))
        k = Kuva(nimi, 1000); aj = np.array(q.get("ajo", [(o.t[0], .5, .5, 1), (o.t[-1], .5, .5, 1)]), float); ulk = 0
        for i in range(0, n, 6): u, z = k.uv(pk.karjet(e, i)[::9]); u = u / [k.w, k.h]; c = [np.interp(o.t[i], aj[:, 0], aj[:, j]) for j in (1, 2, 3)]; f = (u - c[:2]) / c[2] + .5; ulk = max(ulk, float(((f[:, 0] < 0) | (f[:, 0] > 1) | (f[:, 1] < 0)).mean()))
        print(f"  kädet: lähin kohta vartaloon {1000 * al:.0f} mm ({paikka}), ranne lonkasta enintään {100 * kau:.0f} cm; rajauksen ulkopuolella (sivut ja yläreuna) enintään {100 * ulk:.0f} %")


# ---------- piirros ----------

class Kuva:
    def __init__(self, nimi, w=480):
        q = OT.OTOKSET[nimi]; (ka, ko, mm), W, H = q["kamera"], *q["koko"]; self.w, self.h = w, int(w * H / W); self.c = np.array(ka, float); f = np.array(ko, float) - self.c; self.f = f / np.linalg.norm(f); s = np.cross(self.f, [0, 0, 1.0]); self.s = s / np.linalg.norm(s); self.y = np.cross(self.s, self.f); self.k = mm / 36 * w; self.maa = q["maa"]; self.im = np.full((self.h, self.w, 3), 235.0)
    def uv(self, p): d = p - self.c; z = d @ self.f; return np.stack([self.w / 2 + d @ self.s / np.maximum(z, 1e-3) * self.k, self.h / 2 - d @ self.y / np.maximum(z, 1e-3) * self.k], -1), z
    def maahan(self):
        """Maan piste jokaisen kuvapisteen alla (tasainen maa z = 0 ja aaltoilu kerran korjattuna)."""
        a, b = np.meshgrid(np.arange(self.w) + .5, np.arange(self.h) + .5); d = self.f + self.s * ((a - self.w / 2) / self.k)[..., None] - self.y * ((b - self.h / 2) / self.k)[..., None]; u = np.where(d[..., 2] < -1e-3, -self.c[2] / np.minimum(d[..., 2], -1e-3), np.inf)
        for _ in range(4): p = self.c + d * np.where(np.isfinite(u), u, 0)[..., None]; z = OT.korkeus(self.maa, p[..., 0], p[..., 1]); u = np.where(np.isfinite(u), (z - self.c[2]) / np.minimum(d[..., 2], -1e-3), u)
        return self.c + d * np.where(np.isfinite(u), u, 0)[..., None], np.isfinite(u) & (u < 90)


VARIT = np.array([(70, 72, 84), (205, 222, 232), (120, 190, 225), (150, 185, 225)], float)


def ruutu(nimi, pk, e, em, i, w=480):
    k = Kuva(nimi, w); p, ok = k.maahan(); d = OT.polku(k.maa, p[..., 0], p[..., 1]); ruoho = np.where(d[..., None] < .32, (150, 178, 196), (120, 185, 165)) * (1 - .07 * ((np.floor(p[..., 0]) + np.floor(p[..., 1])) % 2))[..., None]; va = np.zeros(ok.shape, bool); s = None
    if em is not None:
        U, ym = mies_karjet(em, i), float(-em.L[i, 2]); s = siluetti(U, ym); q = p[ok]; r = varjossa(s, q, ym) | (q[:, 1] > OT.TALO["reuna"]); va[ok] = r
    k.im = np.where(ok[..., None], ruoho * np.where(va, .52, 1.0)[..., None], (232, 214, 196)); v = pk.karjet(e, i); u, z = k.uv(v); n = pk._normaali(v); au = np.array([0, COS, SIN]) if k.maa == "niitty" else np.array([OT.AURINKO["metsa"][0] * COS, OT.AURINKO["metsa"][1] * COS, SIN]); vs = varjossa(s, v, ym) if s is not None else np.zeros(len(v), bool)
    F = pk.F; val = np.clip(n[F].mean(1) @ au, 0, 1) * (1 - vs[F].mean(1)); c = VARIT[pk.vari] * (.50 + .55 * val)[:, None]; fz = z[F].mean(1); im = np.ascontiguousarray(np.clip(k.im, 0, 255).astype(np.uint8)); sivu = np.einsum("ij,ij->i", n[F].mean(1), v[F].mean(1) - k.c) < .02
    for a in np.argsort(-fz):
        if fz[a] > .05 and sivu[a]: cv2.fillConvexPoly(im, (np.clip(u[F[a]], -3000, 6000) * 8).astype(np.int32), tuple(np.clip(c[a], 0, 255).tolist()), 8, 3)
    mv = 0.0
    if em is not None:                                                                    # näkyisikö mies kuvassa: laatikko punaisella (häntä ei renderöidä)
        A = np.concatenate([x for x, _ in U]); u, z = k.uv(A); mv = float(((z > .1) & (u[:, 0] > 0) & (u[:, 0] < k.w) & (u[:, 1] > 0) & (u[:, 1] < k.h)).mean())
        if mv > 0: a, b = u[z > .1].min(0), u[z > .1].max(0); cv2.rectangle(im, tuple(int(x) for x in np.clip(a, -9, 2000)), tuple(int(x) for x in np.clip(b, -9, 2000)), (60, 60, 230), 1)
    return im, mv


def arkki(ulos, nimet, vali=None, n=None, w=480, sar=4, alku=None, loppu=None):
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); R = []
    for nimi in nimet:
        o = otos(nimi); e = LI.esitys(nimi, o, h); em = LI.mies(o) if nimi in "EFGH" else None; ii = np.unique(np.round(np.arange(max(o.t[0], alku or 0) - o.t[0], min(o.t[-1], loppu or 999) - o.t[0] + 1e-6, vali) * 24 if vali else np.linspace(0, len(o.t) - 1, n)).astype(int))
        for i in ii: im, mv = ruutu(nimi, pk, e, em, i, w); cv2.putText(im, f"{nimi} {o.t[i]:.2f}" + (f"  mies kuvassa {100 * mv:.0f} %" if mv else ""), (8, 18), 0, .5, (0, 0, 200), 1, cv2.LINE_AA); R.append(im)
    hh = max(x.shape[0] for x in R); R = [np.vstack([x, np.full((hh - x.shape[0], x.shape[1], 3), 255, np.uint8)]) for x in R]; R += [R[0] * 0 + 255] * (-len(R) % sar); cv2.imwrite(str(ulos), np.vstack([np.hstack(R[j:j + sar]) for j in range(0, len(R), sar)]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "mittaa": mittaa(*map(float, a[1:]))
    elif a[0] == "tarkista": tarkista(a[1] if len(a) > 1 else "ABCDEFGH")
    elif a[0] == "kuva": arkki(a[1], a[2].split(","), float(a[3]) if len(a) > 3 else .5, alku=float(a[4]) if len(a) > 4 else None, loppu=float(a[5]) if len(a) > 5 else None)
    else: arkki(a[1], a[2].split(","), n=int(a[3]) if len(a) > 3 else 12)
