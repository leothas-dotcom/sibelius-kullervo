"""Kohtauksen 2 liike ilman Blenderiä: poika oikealla kehollaan kohtauksen kamerasta puun, laudan ja tikkujen kanssa, ja mittaukset. Katsotaan ja mitataan aina ennen renderöintiä.
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py arkki ulos.jpg P [n] [alku loppu] [leveys]    otos kuvasarjana kamerasta; useampi otos: LP; rajaus on kamera-ajon rajaus (RAJAUS=0: koko taulu)
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py kartta ulos.jpg LPKTUOV                       reitit ylhäältä
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py tarkista BPKTUOWV                             jalat, askelten hetket, potkut, läpimenot, rajaus, piilossa pysyminen ja saumat
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py reitit                                        kirjoittaa reitit ja jäljet otokset.py:hyn todellisesta liikkeestä; aina kun liike muuttuu"""
import importlib.util
import math
import os
import sys
import types
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(J / "elokuva"), str(J / "osa2/kohtaus1")) if p not in sys.path]


def lataa(nimi):
    """Kohtauksen 2 moduuli samalla nimellä kuin kuvaus.py:ssä."""
    if "k2_" + nimi not in sys.modules: s = importlib.util.spec_from_file_location("k2_" + nimi, J / f"osa2/kohtaus2/{nimi}.py"); sys.modules["k2_" + nimi] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules["k2_" + nimi])
    return sys.modules["k2_" + nimi]


import puukko as PU                                                                       # noqa: E402
LI = lataa("liikkeet"); OT, K, M, LE = LI.OT, LI.K, LI.M, lataa("leikki"); C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]); COS, SIN = math.cos(OT.KORKEUS), math.sin(OT.KORKEUS); PALJE = .012      # vaatteen paksuus
VARIT = np.array([(70, 72, 84), (205, 222, 232), (120, 190, 225), (150, 185, 225)], float)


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


    def tuppi(self, e):
        """Isän puukko vyöllä koko liikkeen ajan niin kuin Blenderissä (puukko.heilunta): kehykset ja kiinnityskohdat. Housut = kehon pinta + 11 mm."""
        if not hasattr(self, "_vyo"):
            v, a = self.v, PU.KULMA; W = np.zeros((len(v), len(self.nimet)), np.float32); np.put_along_axis(W, self.j, self.w, 1); kasi = W[:, [i for i, l in enumerate(self.nimet) if l.startswith(("wrist", "finger", "metacarpal", "lowerarm", "upperarm"))]].sum(1) > .3; y0, ak = .779, .012; ku, r = np.arctan2(v[:, 0], v[:, 2] - ak), np.hypot(v[:, 0], v[:, 2] - ak); u = np.array([math.sin(a), 0, math.cos(a)]); m = (np.abs(np.angle(np.exp(1j * (ku - a)))) < .12) & (np.abs(v[:, 1] - y0) < .015) & ~kasi; al = np.flatnonzero((v[:, 1] > .40) & (v[:, 1] < .86) & (v[:, 0] < .02) & ~kasi); self._vyo = np.array([0, y0, ak]) + u * (float(r[m].max()) + .0115) - self.luut["root"]["paa"], u, al, v[al] + self._normaali(v)[al] * .011
        p0, u, al, vr = self._vyo; G = K.taydenna(self.luut, dict(e.G), e.n); P = K.nivelet(self.luut, G, e.L); V = np.zeros((e.n, len(al), 3)); R = G["root"]
        for q, l in enumerate(self.nimet):
            pa = (self.w[al] * (self.j[al] == q)).sum(1); m = np.flatnonzero(pa > 1e-4)
            if len(m): V[:, m] += pa[m][None, :, None] * (np.einsum("nij,mj->nmi", G[l], vr[m] - self.luut[l]["paa"]) + P[l][:, None])
        p = (np.einsum("nij,j->ni", R, p0) + P["root"]) @ C.T; return PU.heilunta(p, np.einsum("nij,j->ni", R, u) @ C.T, np.einsum("nij,j->ni", R, np.array([0, -1.0, 0])) @ C.T, V @ C.T)[0], p


def otos(nimi, fps=24): q = OT.OTOKSET[nimi]; return types.SimpleNamespace(t=q["t"][0] + np.arange(int(round((q["t"][1] - q["t"][0]) * fps)) + 1) / fps)


def ajo(nimi, t):
    """Kamera-ajon rajaus (keskikohta x, y ja leveys taulun osina) hetkellä t: sama pehmeä käyrä kuin kohtaus1/kokoa.py."""
    P = np.array(OT.OTOKSET[nimi]["ajo"], float)
    if len(P) == 2: u = np.clip((t - P[0, 0]) / (P[1, 0] - P[0, 0]), 0, 1); u = u * u * (3 - 2 * u); return P[0, 1:] * (1 - u) + P[1, 1:] * u
    return np.array([float(M.pchip(P[:, 0], P[:, j], np.array([np.clip(t, P[0, 0], P[-1, 0])]))[0]) for j in (1, 2, 3)])


def pinta(x, y, z=0.0):
    """Etäisyys (m) rungon pinnasta: tyvi levenee vähän."""
    p = OT.LASKUPUU; return np.hypot(np.asarray(x) - p["x"], np.asarray(y) - p["y"]) - p["r"] * (1 + .25 * np.exp(-np.maximum(np.asarray(z), 0) / .18))


def laudasta(p, t):
    """Pisteiden korkeus laudan yläpinnasta (m), ja mitkä niistä ovat laudan kohdalla."""
    q = OT.LAUTA; a, e, n = LE.lauta_asento(LE.lauta_kulma(t)); z0 = float(OT.korkeus("niitty", q["x"], q["y"])); d = np.stack([p[:, 0] - q["x"], p[:, 2] - z0], 1) - a; return d @ n - q["paksuus"], (np.abs(d @ e) < q["pituus"] / 2) & (np.abs(p[:, 1] - q["y"]) < q["leveys"] / 2), d @ n


def kivesta(p):
    """Pisteiden etäisyys (m, likimain) laudan alla olevan kiven pinnasta."""
    q = OT.LAUTA; a = LE.KIVI; r = np.sqrt((((p - [q["x"], q["y"], float(OT.korkeus("niitty", q["x"], q["y"]))]) / a) ** 2).sum(1)); return (r - 1) * float(a.min())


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




def _monikulmio(im, k, P, vari):
    u, z = k.uv(np.asarray(P, float))
    if z.min() > .05: cv2.fillPoly(im, [np.clip(u, -4000, 8000).astype(np.int32)], vari)


def _runko(im, k):
    p = OT.LASKUPUU; c = np.array([p["x"], p["y"]]); d = c - k.c[:2]; s = np.array([d[1], -d[0]]) / np.linalg.norm(d); _monikulmio(im, k, [[*(c + s * p["r"] * w), z] for w, z in ((-1.2, -.05), (-1, .4), (-1, 6), (1, 6), (1, .4), (1.2, -.05))], (62, 92, 128))


def _lauta(im, k, t):
    q = OT.LAUTA; a, e, n = LE.lauta_asento(LE.lauta_kulma(t)); f = lambda s, y, h: [q["x"] + a[0] + e[0] * s + n[0] * h, q["y"] + y, a[1] + e[1] * s + n[1] * h]; L, W, H = q["pituus"] / 2, q["leveys"] / 2, q["paksuus"]; u, _ = k.uv(np.array([[q["x"], q["y"], q["kivi"] * .5]])); r = q["kivi"] * .55 * k.k / np.linalg.norm(np.array([q["x"], q["y"], 0]) - k.c); cv2.circle(im, tuple(int(v) for v in np.clip(u[0], -4000, 8000)), int(r), (120, 120, 118), -1)
    for y in (-W, W): _monikulmio(im, k, [f(-L, y, 0), f(L, y, 0), f(L, y, H), f(-L, y, H)], (110, 130, 140))
    _monikulmio(im, k, [f(-L, -W, H), f(L, -W, H), f(L, W, H), f(-L, W, H)], (150, 172, 184))
    for j in range(10):
        x = LE.tikku(j, t)
        if x is not None: a, b = (x[0] + v * x[1][:, 0] * LE.TIKUT[j]["L"] / 2 for v in (-1, 1)); (u, z) = k.uv(np.array([a, b])); z.min() > .05 and cv2.line(im, *[tuple(int(v) for v in np.clip(w, -4000, 8000)) for w in u], (120, 205, 245), max(2, int(.022 * k.k / z.mean())), cv2.LINE_AA)


def ruutu(nimi, pk, e, i, w=480, koko=1000):
    """Yksi ruutu kohtauksen kamerasta: maa, puu, lauta ja poika oikeassa syvyysjärjestyksessä, kamera-ajon rajauksella."""
    t = float(e.t[i]); k = Kuva(nimi, koko); p, ok = k.maahan(); d = OT.polku(k.maa, p[..., 0], p[..., 1]); ruoho = np.where(d[..., None] < .32, (150, 178, 196), (120, 185, 165)) * (1 - .07 * ((np.floor(p[..., 0]) + np.floor(p[..., 1])) % 2))[..., None]
    im = np.ascontiguousarray(np.clip(np.where(ok[..., None], ruoho, (232, 214, 196)), 0, 255).astype(np.uint8)); v = pk.karjet(e, i); niitty = k.maa == "niitty"; oma = np.linalg.norm(np.median(v, 0) - k.c); jarj = sorted([(np.hypot(OT.LASKUPUU["x"] - k.c[0], OT.LASKUPUU["y"] - k.c[1]), "puu"), (math.hypot(OT.LAUTA["x"] - k.c[0], OT.LAUTA["y"] - k.c[1]), "lauta"), (oma, "poika")] if niitty else [(oma, "poika")], reverse=True)
    for _, mika in jarj:
        if mika == "puu": _runko(im, k)
        elif mika == "lauta": _lauta(im, k, t)
        else:
            u, z = k.uv(v); n = pk._normaali(v); au = np.array([0, COS, SIN]) if niitty else np.array([OT.AURINKO["metsa"][0] * COS, OT.AURINKO["metsa"][1] * COS, SIN]); F = pk.F; c = VARIT[pk.vari] * (.50 + .55 * np.clip(n[F].mean(1) @ au, 0, 1))[:, None]; fz = z[F].mean(1); sivu = np.einsum("ij,ij->i", n[F].mean(1), v[F].mean(1) - k.c) < .02
            for a in np.argsort(-fz):
                if fz[a] > .05 and sivu[a]: cv2.fillConvexPoly(im, (np.clip(u[F[a]], -3000, 6000) * 8).astype(np.int32), tuple(np.clip(c[a], 0, 255).tolist()), 8, 3)
    if os.environ.get("RAJAUS") != "0" and "ajo" in OT.OTOKSET[nimi]: a = ajo(nimi, t); b = a[2] * k.w; h = b * 2 / 3; x0, y0 = np.clip(a[0] * k.w - b / 2, 0, max(0, k.w - b)), np.clip(a[1] * k.h - h / 2, 0, max(0, k.h - h)); im = im[int(y0):int(y0 + h), int(x0):int(x0 + b)]
    return cv2.resize(im, (w, int(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)


def arkki(ulos, nimet, n=12, alku=0.0, loppu=999.0, w=480, sar=4):
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); R = []
    for nimi in nimet:
        o = otos(nimi); e = LI.esitys(nimi, o, h); ii = np.unique(np.linspace(np.searchsorted(o.t, max(alku, o.t[0]) - 1e-6), np.searchsorted(o.t, min(loppu, o.t[-1]) - 1e-6), n).astype(int))
        for i in ii: im = ruutu(nimi, pk, e, i, w); cv2.putText(im, f"{nimi} {o.t[i]:.2f}", (8, 18), 0, .5, (0, 0, 200), 1, cv2.LINE_AA); R.append(im)
    hh = max(x.shape[0] for x in R); R = [np.vstack([x, np.full((hh - x.shape[0], x.shape[1], 3), 255, np.uint8)]) for x in R]; R += [R[0] * 0 + 255] * (-len(R) % sar); cv2.imwrite(str(ulos), np.vstack([np.hstack(R[j:j + sar]) for j in range(0, len(R), sar)]))


def kartta(ulos, nimet, s=70):
    """Reitit ylhäältä: jokaisen otoksen lantio, jalkojen tukikohdat, puu, lauta, puuskat ja kamerat."""
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); W, H = int(14 * s), int(20 * s); m = lambda x, y: (int((x + 7) * s), int((5.5 - y) * s)); im = np.full((H, W, 3), 245, np.uint8); va = [(40, 40, 200), (200, 90, 30), (30, 140, 30), (160, 40, 160), (0, 150, 200), (120, 120, 0), (90, 90, 90)]
    for y in range(-14, 6): cv2.line(im, m(-7, y), m(7, y), (225, 225, 225), 1); cv2.putText(im, str(y), m(-6.9, y), 0, .4, (150, 150, 150), 1)
    q = OT.LAUTA; cv2.rectangle(im, m(q["x"] - q["pituus"] / 2, q["y"] + q["leveys"] / 2), m(q["x"] + q["pituus"] / 2, q["y"] - q["leveys"] / 2), (90, 90, 90), 2); cv2.circle(im, m(OT.LASKUPUU["x"], OT.LASKUPUU["y"]), int(OT.LASKUPUU["r"] * s), (40, 90, 140), -1); [cv2.polylines(im, [np.array([m(*p) for p in x["reitti"]])], False, (220, 200, 150), 2, cv2.LINE_AA) for x in OT.TUULET]
    for j, nimi in enumerate(nimet):
        o = otos(nimi); e = LI.esitys(nimi, o, h); P = e.P(); r = P["root"]; cv2.polylines(im, [np.array([m(a, -b) for a, b in r[:, [0, 2]]])], False, va[j % 7], 2, cv2.LINE_AA)
        for i in range(0, e.n, 12): f = e.G["spine05"][i] @ LI.Z; cv2.arrowedLine(im, m(r[i, 0], -r[i, 2]), m(r[i, 0] + .25 * f[0], -r[i, 2] - .25 * f[2]), va[j % 7], 1, cv2.LINE_AA)
        for p, c in (("L", (0, 0, 255)), ("R", (255, 80, 0))): [cv2.circle(im, m(b[0], -b[2]), 3, c, -1) for _, _, b, _ in e.koko_tuet[p]]
        cv2.putText(im, f"{nimi} {o.t[0]:.1f}", m(r[0, 0] + .1, -r[0, 2]), 0, .5, va[j % 7], 1, cv2.LINE_AA)
    cv2.imwrite(str(ulos), im)


# ---------- mittaukset ----------

def jalat(e, luut, t, maa, mus=None):
    """Kannan osumat musiikkiin, tukijalan luisto (kuinka kauas kannan ja päkiän hitaampi kohta siirtyy yhden tuen aikana), korkeus maasta tuettuna ja syvin kohta."""
    P, n = e.P(), e.n; ul = {}
    for p in "LR":
        nil, var = P[f"foot.{p}"], P[f"toe2-1.{p}"]; kan = nil + e.G[f"foot.{p}"] @ np.array([0, -luut[f"foot.{p}"]["paa"][1], -.045]); m = lambda x: np.asarray(OT.korkeus(maa, x[:, 0], -x[:, 2])); ilma = np.minimum(kan[:, 1] - m(kan), var[:, 1] - luut[f"toe2-1.{p}"]["paa"][1] - m(var)) + OT.JALKA; laud = np.zeros(n, bool)
        if maa == "niitty": q = OT.LAUTA; laud = (np.abs(var[:, 0] - q["x"]) < q["pituus"] / 2 + .05) & (np.abs(-var[:, 2] - q["y"]) < q["leveys"] / 2 + .05); ilma = np.where(laud & (ilma < .06), ilma - q["paksuus"] - .004, ilma)
        v = [np.gradient(x[:, [0, 2]], axis=0) for x in (kan, var)]; w = [np.linalg.norm(x, axis=1) for x in v]; h = np.where((w[0] < w[1])[:, None], v[0], v[1]); ma = (ilma < .02) & (np.minimum(*w) * 24 < .30); J_, a = [], None
        for i in range(n + 1):
            if i < n and ma[i]: a = i if a is None else a
            elif a is not None:
                if i - a >= 3: J_.append((a, i))
                a = None
        liu = [np.linalg.norm(np.cumsum(h[a:b], 0), axis=1).max() for a, b in J_]; osu = [round(float(t[i]), 2) for i in range(1, n) if ilma[i] < .012 <= ilma[i - 1] and ilma[max(0, i - 9):i].max() > .025]; ul[p] = (ma, ilma, osu)
        print(f"  jalka {p}: osuu maahan " + (str({x: int(round(1000 * (x - mus[np.abs(mus - x).argmin()]))) for x in osu}) + " (ero lähimpään soitettuun ms)" if mus is not None else str(osu)) + f", korkeus tuettuna {1000 * ilma[ma].min() if ma.any() else 0:.0f}..{1000 * ilma[ma].max() if ma.any() else 0:.0f} mm, luisto enintään {1000 * max(liu, default=0):.0f} mm, alin {1000 * ilma.min():.0f} mm")
    return ul


def nakyvyys(nimi, pk, e, i):
    """Kuinka suuri osa hänen kehonsa kärjistä ei ole rungon takana kamerasta katsottuna, ja kuinka leveä kaistale paidasta näkyy (m)."""
    k = Kuva(nimi, 1000); v = pk.karjet(e, i); p = OT.LASKUPUU; c = np.array([p["x"], p["y"]]) - k.c[:2]; D = np.linalg.norm(c); c = c / D; s = np.array([c[1], -c[0]]); d = v[:, :2] - k.c[:2]; syv, siv = d @ c, d @ s / np.maximum(d @ c, .1); raja = np.tan(np.arcsin(p["r"] / D)); vapaa = (np.abs(siv) > raja) | (syv < D); paita = (v[:, 2] > .72) & (v[:, 2] < 1.08) & vapaa; return float(vapaa.mean()), float((np.abs(siv[paita]) - raja).max() * np.median(syv)) if paita.any() else 0.0, float(np.sign(siv[vapaa].mean())) if vapaa.any() else 0.0, float(vapaa[pk.osat["kasvo"]].mean())


def tarkista(nimet="BPKTUOWV"):
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); v0 = pk.v; W = np.zeros((len(v0), len(pk.nimet)), np.float32); np.put_along_axis(W, pk.j, pk.w, 1); osuus = lambda *a: W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(a)]].sum(1); kasi = {p: np.flatnonzero((W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(("wrist", "metacarpal", "finger", "lowerarm02")) and l.endswith("." + p)]].sum(1) > .6))[::4] for p in "LR"}; saari = {p: np.flatnonzero(W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(("lowerleg", "foot", "toe")) and l.endswith("." + p)]].sum(1) > .6)[::3] for p in "LR"}; runko = np.flatnonzero(osuus("spine", "pelvis", "upperleg", "root") > .7); edell = None
    for nimi in nimet:
        q = OT.OTOKSET[nimi]; o = otos(nimi); e = LI.esitys(nimi, o, h); P = e.P(); r, n = np.stack([P["root"][:, 0], -P["root"][:, 2]], 1), e.n; su = np.degrees(LI._suunta(e.G["spine05"])) % 360; v = np.linalg.norm(np.gradient(r, axis=0), axis=1) * 24
        print(f"== {nimi} {o.t[0]}-{o.t[-1]:.2f}  lantio alussa ({r[0, 0]:+.2f}, {r[0, 1]:+.2f}) lopussa ({r[-1, 0]:+.2f}, {r[-1, 1]:+.2f}), rinta alussa {su[0]:.0f} lopussa {su[-1]:.0f} astetta, vauhti enintään {v.max():.1f} m/s")
        mus = np.array(sorted([x["t"] for x in LI.ASKELEET] + OT.TYONNOT + OT.RYOPYT + OT.NAPPAYKSET + OT.POTKUT + OT.VASTAUKSET + OT.KUMAHDUKSET)); jalat(e, pk.luut, o.t, q["maa"], mus)
        ra = [float(np.degrees(np.arccos(np.clip((np.trace(np.einsum("nij,nik->njk", e.G[l][:-1], e.G[l][1:]), axis1=1, axis2=2) - 1) / 2, -1, 1))).max()) for l in ("spine01", "head", "lowerleg01.L", "lowerleg01.R", "upperarm01.L", "upperarm01.R")]; jj = max(float(np.linalg.norm(np.diff(P[l], 2, axis=0), axis=1).max()) for l in ("root", "head")); print("  suurin kierto ruudussa (rinta, pää, sääret, olkavarret):", " ".join(f"{x:.0f}" for x in ra), f"astetta; lantion ja pään nykäys enintään {1000 * jj:.0f} mm/ruutu2")
        al, kau, paikka, puu, puup, la, lap, saa, ki = 9, 0, None, 9, 0, 9, 0, 9, 9
        for i in range(0, n, 2):
            x = pk.karjet(e, i)
            if i % 4 == 0:
                nn = pk._normaali(x); T = cKDTree(x[runko])
                for p in "LR": d, j = T.query(x[kasi[p]]); s = ((x[kasi[p]] - x[runko][j]) * nn[runko][j]).sum(1); d = np.where(s < 0, -d, d) - PALJE; al, paikka = (float(d.min()), (p, round(float(o.t[i]), 2))) if d.min() < al else (al, paikka); kau = max(kau, float(np.hypot(*(P[f"wrist.{p}"][i] - P[f"upperleg01.{p}"][i])[[0, 2]])))
                saa = min(saa, float(cKDTree(x[saari["L"]]).query(x[saari["R"]])[0].min()))
            if q["maa"] != "niitty": continue
            ki = min(ki, float(kivesta(x[::3]).min())); d = pinta(x[::3, 0], x[::3, 1], x[::3, 2]).min(); puu, puup = (d, float(o.t[i])) if d < puu else (puu, puup); y, m, al_ = laudasta(x[::3], float(o.t[i])); m &= al_ > -.25
            if m.any() and y[m].min() < la: la, lap = float(y[m].min()), float(o.t[i])
        print(f"  kädet: lähin kohta vartaloon {1000 * al:.0f} mm ({paikka}), ranne lonkasta enintään {100 * kau:.0f} cm; sääret toisistaan vähintään {1000 * saa:.0f} mm" + (f"; rungon pinnasta vähintään {100 * puu:.0f} cm ({puup:.2f}); laudan yläpintaan {100 * la:+.1f} cm ({lap:.2f}); kivestä vähintään {100 * ki:.0f} cm" if q["maa"] == "niitty" else ""))
        k = Kuva(nimi, 1000); ulk, na = [], []
        for i in range(0, n, 4):
            u, z = k.uv(pk.karjet(e, i)[::9]); u = u / [k.w, k.h]; c = ajo(nimi, o.t[i]); f = (u - c[:2]) / [c[2], c[2] * (k.w * 2 / 3) / k.h] + .5; ulk.append(((f[:, 0] < 0) | (f[:, 0] > 1) | (f[:, 1] < 0) | (f[:, 1] > 1)).mean())
            if nimi in "UOWV": na.append((round(float(o.t[i]), 1), *nakyvyys(nimi, pk, e, i)))
        print(f"  rajauksen ulkopuolella enintään {100 * max(ulk):.0f} % (keskimäärin {100 * np.mean(ulk):.0f} %)")
        if na: print("  näkyy rungon takaa (% kehosta, kasvoista):", " ".join(f"{a}:{100 * b:.0f},{100 * d:.0f}{'o' if s > 0 else 'v'}" for a, b, c, s, d in na), "| paitaa näkyvissä lopussa", f"{100 * na[-1][2]:.0f} cm")
        if q.get("jatkaa") and edell is not None and edell[0] == q["jatkaa"]: P0 = edell[1]; print(f"  sauma {edell[0]} -> {nimi}: nivelet siirtyvät enintään {1000 * max(np.linalg.norm(P[l][0] - P0[l]) for l in P):.0f} mm")
        edell = (nimi, {l: P[l][-1] for l in P})


def esteet(maa):
    """Rungot ja kivet, joiden läpi hän ei saa mennä: (nimi, x, y, säde, korkein kohta). Metsän puut luetaan viimeisestä renderöinnistä (puut.npz)."""
    E = []
    if maa == "metsa":
        f = sorted((J / "build/osa2/ruudut2").glob("*/puut.npz"), key=lambda q: q.stat().st_mtime)
        if f: d = np.load(f[-1]); E += [(str(l), x, y, (.024 if str(l).startswith("nare") else .15) * k * 1.10, 99) for l, (x, y, k) in zip(d["laji"], d["xy"])]
        E += [("laskukuusi", -2.75, 1.02, .15 * 1.55 * 1.10, 99), ("katsomispuu", 3.55, 1.05, .15 * 1.10, 99)]
    if maa == "niitty": q = OT.LASKUPUU; E.append(("piilopuu", q["x"], q["y"], q["r"], 99))
    if maa == "niitty": E.append(("hirvi", OT.HIRVI["x"], OT.HIRVI["y"], 1.1, 2.2))
    if maa == "rinne": q = OT.KIVI; E.append(("kivi", q["x"], q["y"], q["r"] * .8, q["h"] - .05))
    if maa == "maki": q = OT.KELO; E.append(("mäen mänty", q["x"], q["y"], q["r"] * 1.15, 99)); E += [("kivi", x, y, r, h) for x, y, r, h in getattr(OT, "MAEN_KIVET", ())]
    return E


class Kosketus:
    """Käsi vartaloa, reisiä ja päätä vasten sekä tuppi lonkkaa ja käsiä vasten koko ehjästä pinnasta (mm, miinus = sisällä; vaatteen 12 mm mukana). Sama mittaus otoksille (valit) ja paljaille tallenteille (tallenteet)."""
    NM = ("pää", "vartalo", "reisi", "jalka")
    def __init__(self, pk):
        W = np.zeros((len(pk.v), len(pk.nimet)), np.float32); np.put_along_axis(W, pk.j, pk.w, 1); W /= W.sum(1, keepdims=True); y = pk.v[:, 1]; ry = lambda *a: W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(a)]].sum(1); self.pk, X = pk, PU.muoto(); self.tu = np.concatenate([X["tuppi"][0][15 * 32::5], X["kahva"][0][::5], X["hela"][0][:320:4]])
        self.kasi = {q: np.flatnonzero(ry("wrist." + q, "finger", "metacarpal") * (pk.v[:, 0] * (1 if q == "L" else -1) > 0) > .5) for q in "LR"}; self.kasiv = ry("wrist", "finger", "metacarpal", "lowerarm", "upperarm", "shoulder", "clavicle") > .25; self.runko = np.flatnonzero(~self.kasiv); self.osa = np.where(y >= 1.08, 0, np.where(y > .72, 1, np.where(y > .38, 2, 3))); self.tul = {}
    def _mitta(self, v, nn, p, ma, luokka, ko, nimet, t):
        dk, jk = cKDTree(v[ma]).query(p, k=9); jk = ma[jk]; dd, jj = dk[:, 0], jk[:, 0]; sis = (((p[:, None] - v[jk]) * nn[jk]).sum(-1) < 0).mean(1) > .6; d = (np.where(sis, -dd, dd) - ko[jj]) * 1000; lu = luokka[jj]      # sisällä vain, jos useimmat lähikärjet sanovat niin: yksi korvan tai suun sisäpinnan kärki käänsi etumerkin
        for k in np.unique(lu): self.tul[nimet[k]] = min(self.tul.get(nimet[k], (1e9, 0)), (float(d[lu == k].min()), t))
    def tuppi(self, e, i):
        """Puukon ja tupen pinnan pisteet ruudussa i."""
        if getattr(self, "_e", None) is not e: self._e, self._h = e, self.pk.tuppi(e)
        return self.tu @ self._h[0][i].T + self._h[1][i]
    def lisaa(self, e, i, v, juuri, t):
        nn = self.pk._normaali(v); self._mitta(v, nn, self.tuppi(e, i), np.arange(len(v)), self.kasiv.astype(int), np.where(self.kasiv, 0.0, .008), ("tuppi-lonkka", "tuppi-käsi"), t)
        for p in "LR": self._mitta(v, nn, v[self.kasi[p]], self.runko, self.osa, np.where(self.osa == 0, 0.0, .012), [f"käsi{p}-{q}" for q in self.NM], t)
    def viat(self, raja=-4): return {n: x for n, x in self.tul.items() if x[0] < raja}


def valit(nimet):
    """Meneekö hän minkään läpi: oikea keho joka toisesta ruudusta puita, kiviä ja maata vasten. Tukan paksuus 35 mm ja vaatteen 12 mm lasketaan mukaan. Ajetaan aina ennen renderöintiä (Niko 28.12.2026: mikään ei mene toisen asian läpi)."""
    pk = Poika(); h = types.SimpleNamespace(luut=pk.luut); paksu = np.where(pk.v[:, 1] > 1.24, .035, PALJE); kaikki = True; ala = (pk.v[:, 1] > .40) & (pk.v[:, 1] < .86) & (np.abs(pk.v[:, 0]) < .19); kasi = pk.v[:, 1] < 0; W = np.zeros((len(pk.v), len(pk.nimet)), np.float32); np.put_along_axis(W, pk.j, pk.w, 1); kasi = W[:, [i for i, l in enumerate(pk.nimet) if l.startswith(("wrist", "finger", "metacarpal", "lowerarm"))]].sum(1) > .5
    for ni in (nimet.split(",") if "," in nimet or nimet in OT.OTOKSET else nimet):
        k1 = ni.islower()                                                                 # pienet kirjaimet = kohtaus 1, sama mittaus rannalla
        if k1:
            from unittest.mock import MagicMock; [sys.modules.setdefault(x, MagicMock()) for x in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree")]      # maan muoto lasketaan ilman Blenderiä
            sys.path.insert(0, str(J / "osa2/koe")); import liikkeet as L1, otokset as O1
        q = (O1 if k1 else OT).OTOKSET[ni]
        if not q.get("poika", True): continue
        maa_ = (lambda x, y: L1.maa(x, y)) if k1 else (lambda x, y: OT.korkeus(q["maa"], x, y)); a, b = q.get("nakyy", q["t"][0]), q["t"][1]; o = types.SimpleNamespace(t=q["t"][0] + np.arange(int(round((q["t"][1] - q["t"][0]) * 24)) + 1) / 24); e = L1.esitys(q, o, h, lambda k, t: (*O1.rata(ni, k)(t)[:2], .7)) if k1 else LI.esitys(ni, o, h); E = [] if k1 else esteet(q["maa"]); lah, maassa, tup = (9.0, "-", 0.0), (9.0, 0.0), (9.0, 0.0, ""); syva = (9.0, 0.0); KO = Kosketus(pk); juuri = e.P()["root"]
        for i in range(0, e.n, 2):
            if o.t[i] < a - .01: continue
            if k1 and q.get("kuoppa"): L1.RV.SORTUMA = O1.SORTUMA if o.t[i] > q["kuoppa"][0] - .15 else 0.0
            v = pk.karjet(e, i)
            for nm, x, y, r, z1 in E:
                if abs(v[:, 0].mean() - x) > 1.6 or abs(v[:, 1].mean() - y) > 1.6: continue
                z = v[:, 2] - float(maa_(x, y)); d = np.hypot(v[:, 0] - x, v[:, 1] - y) - r * (1 + .30 * np.exp(-np.maximum(z, 0) / .22) * (z1 > 9)) - paksu; d = np.where(z < z1, d, 9.0)
                if d.min() < lah[0]: lah = (float(d.min()), nm, float(o.t[i]))
            if i % 4 == 0:
                KO.lisaa(e, i, v, juuri[i], float(o.t[i]))
                w_ = KO.tuppi(e, i); KO.tul["tuppi-maa"] = min(KO.tul.get("tuppi-maa", (1e9, 0)), (float((w_[:, 2] - np.asarray(maa_(w_[:, 0], w_[:, 1]))).min()) * 1000 + 18, float(o.t[i])))      # heinä ja sammal antavat 18 mm periksi
            po = np.asarray(maa_(v[:, 0], v[:, 1])); g_ = v[:, 2] - po
            if k1: ve = po < -.06; syva = min(syva, (float(g_[ve].min()), float(o.t[i]))) if ve.any() else syva; g_ = np.where(ve, 9.0, g_)      # veden alla pehmeä hiekkapohja antaa periksi: enintään 6 cm
            maassa = min(maassa, (float(g_.min()), float(o.t[i])))
        ok = lah[0] > .015 and maassa[0] > -.025 and not KO.viat() and syva[0] > -.06; kaikki &= ok; print(f"{ni}: lähin este {lah[1]} " + (f"{1000 * lah[0]:.0f} mm ({lah[2]:.2f})" if lah[0] < 9 else "kaukana") + (f", hiekkapohjassa {1000 * syva[0]:.0f} mm ({syva[1]:.2f})" if syva[0] < 9 else "") + f", syvin kohta maassa {1000 * maassa[0]:.0f} mm ({maassa[1]:.2f}), " + ("; ".join(f"{n} {d:.0f} mm ({h:.2f})" for n, (d, h) in KO.viat().items()) or "kädet ja tuppi irti") + ("" if ok else "   <-- MENEE LÄPI"))
    print("kaikki irti" if kaikki else "KORJATTAVAA"); return kaikki


def tallenteet(kohtaus=None, osa="1/1", koko=.86, lista=None):
    """Kohtausten 5-14 tallenteet (osa2/liikkeet_5_14.py) hänen omalla kehollaan, kädet moottorin väistöllä niin kuin otoksissa (liikkeet.kadet). Ilman paikkaa: maa ja esteet mitataan otoksesta (valit)."""
    s = importlib.util.spec_from_file_location("l514", J / "osa2/liikkeet_5_14.py"); L = importlib.util.module_from_spec(s); s.loader.exec_module(L); pk = Poika(); a_, b_ = map(int, osa.split("/"))
    for k, aika, mita, nimi, t0, t1, peili, _ in lista or [r for r in L.LIIKKEET if kohtaus is None or r[0] == int(kohtaus)][a_ - 1::b_]:
        t = np.arange(t0, t1 + .001, 1 / 24); pit = len(K.lue_bvh(nimi)["R"]) / 120 - .03; e = M.Esitys(pk.luut, nimi, [(0.0, 0.0), (1e3, 1e3)], np.clip(t, .01, pit), lukitse=False, kierto_alku=0.0)
        if peili: F = np.diag([-1.0, 1, 1]); vv = lambda l: l[:-1] + {"L": "R", "R": "L"}[l[-1]] if l[-2:] in (".L", ".R") else l; e.G = {vv(l): F @ g @ F for l, g in e.G.items()}; e.L = e.L * [-1, 1, 1]
        LI.kadet(e, float(koko)); P = e.P()["root"]; KO = Kosketus(pk)
        for i in range(0, e.n, 2): KO.lisaa(e, i, pk.karjet(e, i), P[i], float(t[i]))
        d, n = min((d, n) for n, (d, h) in KO.tul.items()); print(f"{k:2d} " + "{:10s}".format(aika if isinstance(aika, str) else ", ".join(f"{int(q) // 60}:{int(q) % 60:02d}" for q in np.atleast_1d(aika))) + f" {nimi} {t0}-{t1} {mita[:44]:44s} | " + ("; ".join(f"{n} {d:.0f} mm @{h:.2f}" for n, (d, h) in KO.viat().items()) or f"ok, lähin {n} {d:.0f} mm"), flush=True)


def reitit(otokset="LPKTUOWV"):
    """Kirjoittaa otokset.py:hyn lantion todelliset paikat reitin hetkiin ja jäljet (JALKI) liikkeestä: ajetaan aina, kun jonkin otoksen liike muuttuu. Hetket ovat otoksessa cueina, eikä niihin kosketa."""
    import re
    f = J / "osa2/kohtaus2/otokset.py"; s = f.read_text(encoding="utf8"); h = types.SimpleNamespace(luut=Poika().luut); paikat = lambda n, t: (lambda P: np.c_[P[:, 0], -P[:, 2]])(LI.esitys(n, types.SimpleNamespace(t=np.array(t, float)), h).P()["root"])
    for n in otokset:
        X = iter(paikat(n, [q[0] for q in OT.OTOKSET[n]["reitti"]])); a = s.index("reitti=[", s.index(f'    "{n}": dict(')); b = s.index("))]", a) + 3; uusi = re.sub(r"(cue\([^()]*\), )\(-?[\d.]+, -?[\d.]+\)", lambda m: m[1] + "({:.2f}, {:.2f})".format(*next(X)), s[a:b]); s = s[:a] + uusi + s[b:]
    X = paikat("P", np.arange(*OT.OTOKSET["P"]["t"], 1 / 24)); o = [X[0]]; [o.append(x) for x in X if np.hypot(*(x - o[-1])) > .8]; a = s.index("JALKI = ["); b = s.index("]", a); f.write_text(s[:a] + "JALKI = [(0, -12.4), " + ", ".join(f"({x:.2f}, {y:.2f})" for x, y in o + [X[-1]]) + s[b:], encoding="utf8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "valit": sys.exit(0 if valit(a[1]) else 1)
    if a[0] == "koe": tallenteet(lista=[(0, "koe", "", *(x.split("@")[0], *map(float, x.split("@")[1].split(":"))), False, "") for x in a[1:]]); sys.exit()      # koe 113_08@7.4:11.4 ...: minkä tahansa tallenteen mittaus
    if a[0] == "tallenteet": tallenteet(*(None if x == "-" else x for x in a[1:])); sys.exit()
    if a[0] == "tarkista": tarkista(a[1] if len(a) > 1 else "LPKTUOV")
    elif a[0] == "reitit": reitit()
    elif a[0] == "kartta": kartta(a[1], a[2])
    else: arkki(a[1], a[2], int(a[3]) if len(a) > 3 else 12, *(float(x) for x in a[4:6]), **(dict(w=int(a[6]), sar=int(a[7]) if len(a) > 7 else 4) if len(a) > 6 else {}))
