"""Kohtauksen 3 mittaukset ja koearkit ilman Blenderiä.
.venv/Scripts/python.exe osa2/kohtaus3/tarkistus.py keinu [kuva.png]          basson keinun kääntöpisteet äänestä -> osa2/musiikki/keinu.json
.venv/Scripts/python.exe osa2/kohtaus3/tarkistus.py mittaa [3A,3B ...]        jalat, kädet, rajaus ja vilkutuksen hetket jokaisesta otoksesta
.venv/Scripts/python.exe osa2/kohtaus3/tarkistus.py arkki ulos.jpg 3C [n] [alku loppu]   otoksen liike arkkina sen kamerasta, vene laatikkomallina
.venv/Scripts/python.exe osa2/kohtaus3/tarkistus.py tuhto                    istuimen korkeus pojan omasta kehosta"""
import importlib.util
import json
import math
import sys
import types
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(J / "elokuva"),) if p not in sys.path]


# ---------- basson keinu äänestä ----------

HUOM = """Basson keinun kääntöpisteet äänestä (Berglund / Bournemouth 1970, II osa), mitattu 27.12.2026 (osa2/kohtaus3/tarkistus.py keinu). Lyönnin hetki = sävelen voima on noussut puoleen huipustaan kapealla kaistalla.
tritonus = Cis2:n lyönnit; G1 soi täsmälleen niiden välissä (g1). Cis-G on 0,46 s ja Cis-Cis 0,92 s: vene on laita alhaalla jokaisella Cis:llä ja menee suoran kautta jokaisella G:llä. Koko heilahdus edestakaisin kestää 1,85 s, mikä on suunnilleen 4,5 metrin soutuveneen oma keinunta (arvio 1,5-2 s); jos jokainen sävel olisi kääntöpiste, vene tärisisi 0,9 sekunnin jaksossa.
valissa = basson E2-lyönnit 138,6-141,3: keinu ei katkea tritonuksen ja kellon välissä. kello = Fis3-näppäykset, joka toinen oikealle, joka toinen vasemmalle.
tahdit = aallon pohja (tahdin alku) ja huippu (tahdin keskikohta) vuorotellen: kaari haettu sointikuvasta kosinina, josta seisovat sävelet on poistettu; nousun ja laskun arvio erikseen, ja väli tasoitettu niin, että peräkkäiset puolikkaat eivät nyi. mitattu = ennen tasoitusta.
varmuus: varma = lyönti nousee vähintään 20 dB, tai kaaren kaksi arviota ovat enintään 0,25 s päässä toisistaan; todennäköinen = 12-20 dB tai 0,25-0,6 s (aalto viipyy pohjalla, hetki on viipymisen keskellä); epävarma = ei erotu, hetki on naapurien väli.
tahtikartan (ajat_berglund1970_osa2.json) puolinuotit ovat 149,5-151,8 noin 0,1-0,5 s myöhässä: kello käy tasaisesti 0,90 s ja vasta viimeinen isku ennen 152,8 venyy 1,5 sekuntiin."""


def _aani(a, b, sr=4000):
    import soundfile as sf
    from scipy.signal import resample_poly
    x, f = sf.read(J / "build/berglund1970_osa2/soundtrack.wav", start=int(a * 48000), stop=int(b * 48000)); return resample_poly(x.mean(1), 1, f // sr), a + np.arange(len(x) // (f // sr) + 1) / sr


def _kaista(x, f0, w, lp=20, sr=4000):
    from scipy.signal import butter, hilbert, sosfiltfilt
    y = sosfiltfilt(butter(3, [f0 - w, f0 + w], "bandpass", fs=sr, output="sos"), x); return np.clip(sosfiltfilt(butter(2, lp, "lowpass", fs=sr, output="sos"), np.abs(hilbert(y))), 1e-7, None)


def lyonnit(savel, w, ohjeet, ik=.3, lp=20):
    """[(hetki, nousu dB)]: lähin voimahuippu ohjehetken ympärillä ja sen nousun puoliväli."""
    x, t = _aani(ohjeet[0] - 2, ohjeet[-1] + 2); e = _kaista(x, savel, w, lp); R = []
    for h in ohjeet:
        q = np.flatnonzero((t[:len(e)] > h - ik) & (t[:len(e)] < h + ik)); i = q[np.argmax(e[q])]; a = max(0, i - 1800); k = i
        while k > a and e[k] > e[i] / 2: k -= 1
        R.append((round(float(t[k]), 2), float(20 * np.log10(e[i] / e[a:i + 1].min()))))
    return R


def kaari():
    """Aallon pohjat ja huiput 152,6-176: [(hetki, ero nousun ja laskun arvion välillä)]."""
    import warnings
    import librosa
    from scipy.ndimage import gaussian_filter, median_filter
    warnings.simplefilter("ignore"); sr, H = 11025, 128; fs = sr / H; x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=sr, offset=150, duration=29); D = 20 * np.log10(np.abs(librosa.cqt(x, sr=sr, hop_length=H, fmin=librosa.note_to_hz("C2"), n_bins=108, bins_per_octave=36, filter_scale=.6)) + 1e-5); D = np.clip(D - np.percentile(D, 60), 0, 30)
    S = np.clip(D - median_filter(D, size=(1, int(1.1 * fs) | 1)), 0, None); S = gaussian_filter(S / (gaussian_filter(S.mean(0), fs)[None] + 1e-3), (1.5, 2)); T = {int(k): v for k, v in json.load(open(J / "annotations/ajat_berglund1970_osa2.json", encoding="utf8"))["tahdit"].items()}
    def arvo(ta, tb, pa, pb): q = np.arange(ta, tb, 1 / fs); p = pa + (pb - pa) * (1 - np.cos(np.pi * (q - ta) / (tb - ta))) / 2; return S[np.clip(((p - 36) * 3).round().astype(int), 0, 107), ((q - 150) * fs).astype(int)].mean()
    def hae(a, b, A, B): R = sorted(((arvo(ta, tb, pa, pb), ta, tb) for ta in np.arange(a - .45, a + .46, .05) for tb in np.arange(b - .45, b + .46, .05) if tb - ta > .8 for pa in A for pb in B), reverse=True)[:25]; return np.mean([r[1:] for r in R], 0)
    M = lambda k: (T[k] + T[k + 1]) / 2; matala, korkea = range(37, 46, 2), range(52, 66, 2); keski, yla = range(48, 56, 2), range(60, 70, 2); K = []                       # tahdista 57 aalto kulkee ylempänä (altot ja toiset viulut)
    for k in range(53, 62):
        A, B = (matala, korkea) if k < 57 else (keski, yla); al = T[k] + (.3 if 57 <= k < 60 else 0); K += [(al, M(k), A, B), (M(k), T[k + 1], B, A)] if k < 60 else [(T[k], M(k), B, A), (M(k), T[k + 1], A, B)]      # tahdeissa 60-61 aalto tulee ylhäältä alas
    v = np.array([hae(*q) for q in K[:-1]]);
    alku, loppu = np.r_[v[:, 0], np.nan], np.r_[np.nan, v[:, 1]]; return [(float(np.nanmean([a, b])), float(abs(a - b)) if np.isfinite(a + b) else .3) for a, b in zip(alku, loppu)]


def keinu(kuva=None):
    ci = lyonnit(69.3, 7, [131.26, 132.16, 133.07, 133.99, 134.9, 135.82, 136.74, 137.66], .33); g = lyonnit(49, 8, [131.75, 132.7, 133.6, 134.5, 135.4, 136.35, 137.25]); e2 = lyonnit(82.4, 8, [138.57, 139.47, 140.39, 141.31]); f3 = lyonnit(185, 18, [142.23, 143.15, 144.05, 144.96, 145.88, 146.87, 147.72, 148.65, 149.55, 150.45, 151.35], .25, 30); fis2 = lyonnit(92.5, 8, [146.87], .25)
    varma = lambda db: "varma" if db >= 20 else "todennäköinen" if db >= 12 else "epävarma"; tri = [[t, varma(d)] for t, d in ci]; kel = [[t, varma(d)] for t, d in f3]
    tri[1] = [round((tri[0][0] + tri[2][0]) / 2, 2), "epävarma"]; tri[3][1] = "todennäköinen"         # toinen Cis on 15 dB heikompi ja sen nousu alkaa kahdesti; neljännessä on kaksi alkua
    kel[5] = [round((kel[5][0] + fis2[0][0]) / 2 - .04, 2), "todennäköinen"]                              # Fis3 alkaa pehmeästi: hetki Fis2:n ja D3:n lyönneistä
    kel[10][1] = "todennäköinen" if f3[10][1] < 25 else "varma"; q = kaari(); m = np.array([a for a, _ in q]); w = np.array([1 / (.10 + b) for _, b in q]); n = len(m); D2 = np.diff(np.eye(n), 2, 0); s = np.linalg.solve(np.diag(w) + .8 * D2.T @ D2, w * m)      # tasoitus: toinen erotus pieneksi, varmat hetket painavat enemmän
    vah = lambda b: "varma" if b <= .25 else "todennäköinen" if b <= .6 else "epävarma"
    ul = dict(huom=HUOM, tritonus=[a for a, _ in tri], valissa=[a for a, _ in e2], kello=[a for a, _ in kel], tahdit=[round(float(a), 2) for a in s], g1=[a for a, _ in g], mitattu=dict(tahdit=[round(float(a), 2) for a in m]), varmuus=dict(tritonus=[b for _, b in tri], valissa=[varma(d) for _, d in e2], kello=[b for _, b in kel], tahdit=[vah(b) for _, b in q]))
    r = json.dumps(ul, ensure_ascii=False, indent=1); import re; r = re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda z: "[" + re.sub(r"\s*\n\s*", " ", z.group(1)) + "]", r); open(J / "osa2/musiikki/keinu.json", "w", encoding="utf8", newline="\n").write(r + "\n")
    for k in ("tritonus", "valissa", "kello", "tahdit"): print(k, list(zip(ul[k], ul["varmuus"][k])), "välit", np.diff(ul[k]).round(2))
    print("tasoitus siirsi enintään", round(1000 * float(np.abs(s - m).max())), "ms")


# ---------- pojan keho, veneen laatikkomalli ja piirros ----------

def _lataa(k, nimi):
    m = f"k{k}_{nimi}"
    if m not in sys.modules: s = importlib.util.spec_from_file_location(m, J / f"osa2/kohtaus{k}/{nimi}.py"); sys.modules[m] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules[m])
    return sys.modules[m]


def valmistele():
    """Pojan oikea keho (kohtaus2/varjo.Poika) ja kohtauksen 3 liike."""
    global LI, OT, VA, PK, H
    if "PK" in globals(): return
    LI = _lataa(3, "liikkeet"); OT = LI.OT; VA = _lataa(2, "varjo"); PK = VA.Poika(); H = types.SimpleNamespace(luut=PK.luut)


def otos(nimi, fps=24): valmistele(); a, b = OT.OTOKSET[nimi]["t"]; return types.SimpleNamespace(t=a + np.arange(int(round((b - a) * fps)) + 1) / fps)


def rungon(x):
    """Veneen rungon puolileveys laidassa ja laidan korkeus kohdassa x (m keskeltä keulaan): soikea, molemmista päistä terävä, keula ja perä nousevat."""
    v = OT.VENE; u = np.clip(np.abs(np.asarray(x, float)) / (v["pituus"] / 2), 0, 1); return v["leveys"] / 2 * np.sqrt(np.clip(1 - u ** 2.3, 0, 1)), v["laita"] + .22 * u ** 2.6


def vene_viivat():
    """Laatikkomalli veneen omissa metreissä: [(pisteet (n, 3), laji)]; laji = kylki, laita, tuhto tai lattia."""
    v = OT.VENE; X = np.linspace(-v["pituus"] / 2, v["pituus"] / 2, 25); b, z = rungon(X); U = []
    for k in range(24):
        for s in (1, -1): U.append((np.array([[X[k], s * b[k], z[k]], [X[k + 1], s * b[k + 1], z[k + 1]], [X[k + 1], s * b[k + 1] * .55, -v["uppouma"]], [X[k], s * b[k] * .55, -v["uppouma"]]]), "kylki"))
    for x, l, z0 in ((v["tuhto"]["x"], v["tuhto"]["leveys"], v["tuhto"]["korkeus"]), (-1.45, .22, v["tuhto"]["korkeus"]), (1.35, .20, v["tuhto"]["korkeus"])): b_ = float(rungon(x)[0]) * .93; U.append((np.array([[x - l / 2, -b_, z0], [x + l / 2, -b_, z0], [x + l / 2, b_, z0], [x - l / 2, b_, z0]]), "tuhto"))
    for x0 in np.arange(-1.7, 1.7, .425): b0, b1 = (float(rungon(q)[0]) * .62 for q in (x0, x0 + .425)); U.append((np.array([[x0, -b0, v["lattia"]], [x0 + .425, -b1, v["lattia"]], [x0 + .425, b1, v["lattia"]], [x0, b0, v["lattia"]]]), "lattia"))
    return U


SAVY = dict(kylki=(70, 92, 120), tuhto=(95, 130, 165), lattia=(60, 80, 105))


_TAUSTA = {}


class Kuva:
    """Yksi ruutu otoksen omasta kamerasta (OT.kamera_nyt), kallistus mukana."""
    def __init__(self, nimi, t, w=480):
        W, Hh = OT.OTOKSET[nimi]["koko"]; ka, ko, mm, y = OT.kamera_nyt(nimi, t); self.w, self.h, self.c = w, int(w * Hh / W), ka; f = ko - ka; self.f = f / np.linalg.norm(f); s = np.cross(self.f, y); self.s = s / np.linalg.norm(s); self.y = np.cross(self.s, self.f); self.k = mm / 36 * w; self.maa = OT.OTOKSET[nimi]["maa"]
    def uv(self, p): d = p - self.c; z = d @ self.f; return np.stack([self.w / 2 + d @ self.s / np.maximum(z, 1e-3) * self.k, self.h / 2 - d @ self.y / np.maximum(z, 1e-3) * self.k], -1), z
    def tausta(self):
        """Vesi, maa ja taivas; ruudukko metrin välein. Neljäsosan tarkkuudella; paikallaan pysyvän kameran tausta lasketaan kerran."""
        import cv2
        av = tuple(np.r_[self.c, self.f, self.y, self.w].round(5))
        if av not in _TAUSTA: _TAUSTA.clear(); _TAUSTA[av] = cv2.resize(self._tausta(), (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        return _TAUSTA[av].copy()
    def _tausta(self):
        a, b = np.meshgrid(np.arange(2, self.w, 4) + .0, np.arange(2, self.h, 4) + .0); d = self.f + self.s * ((a - self.w / 2) / self.k)[..., None] - self.y * ((b - self.h / 2) / self.k)[..., None]; v = OT.PINTA[self.maa]; al = d[..., 2] < -1e-3; u = np.where(al, (v - self.c[2]) / np.minimum(d[..., 2], -1e-3), 0); p = self.c + d * u[..., None]; im = np.where(al[..., None], np.array([188, 176, 160.0]) - 10 * ((np.floor(p[..., 0] / 2) + np.floor(p[..., 1] / 2)) % 2)[..., None], (232, 222, 208))
        if self.maa != "selka":                                                               # maan pinta askeltamalla säde vedenpinnan yläpuolelta
            s = np.geomspace(.4, 80, 90); osui = np.zeros(al.shape, bool); koh = np.zeros(al.shape + (2,))
            for q in s: x = self.c + d * q; m = OT.korkeus(self.maa, x[..., 0], x[..., 1]); uus = ~osui & (x[..., 2] < m) & (m > v); koh[uus] = x[uus][:, :2]; osui |= uus
            im = np.where(osui[..., None], np.array([150, 188, 190.0]) - 9 * ((np.floor(koh[..., 0]) + np.floor(koh[..., 1])) % 2)[..., None], im)
        return np.ascontiguousarray(np.clip(im, 0, 255).astype(np.uint8))


def ruutu(nimi, e, i, t, w=480, rajaa=True):
    """Poika oikealla kehollaan ja veneen laatikkomalli samassa syvyysjärjestyksessä, rajattuna niin kuin katsoja sen näkee (ajo)."""
    import cv2
    t = OT.hetki(nimi, t); k = Kuva(nimi, t, w); im = k.tausta(); v = PK.karjet(e, i); n = PK._normaali(v); u, z = k.uv(v); F = PK.F; c = VA.VARIT[PK.vari] * (.62 + .42 * np.clip(n[F].mean(1) @ (-k.f * .6 + k.y * .7), 0, 1))[:, None]; nak = np.einsum("ij,ij->i", n[F].mean(1), v[F].mean(1) - k.c) < .02; O = [(float(z[F[a]].mean()), u[F[a]], c[a], None) for a in np.flatnonzero(nak & (z[F].min(1) > .05))]
    B = OT.vene_matriisi(t, k.maa)
    for p, laji in vene_viivat():
        q = p @ B[:3, :3].T + B[:3, 3]; uu, zz = k.uv(q)
        if zz.min() > .12: O.append((float(zz.mean()), uu, SAVY[laji], (40, 50, 70)))
    for _, uu, va, vi in sorted(O, key=lambda x: -x[0]):
        pt = (np.clip(uu, -6000, 9000) * 8).astype(np.int32); cv2.fillConvexPoly(im, pt, tuple(float(x) for x in np.clip(va, 0, 255)), 8, 3)
        if vi: cv2.polylines(im, [pt], True, vi, 1, 8, 3)
    aj = OT.OTOKSET[nimi].get("ajo")
    if aj and rajaa: aj = np.array(aj, float); x, y, l = (np.interp(t, aj[:, 0], aj[:, j]) for j in (1, 2, 3)); x0, y0 = np.clip([(x - l / 2) * k.w, (y - l / 2) * k.h], 0, [k.w * (1 - l), k.h * (1 - l)]); im = cv2.warpAffine(im, np.array([[l, 0, x0], [0, l, y0]], np.float32), (k.w, k.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    return im


def arkki(ulos, nimet, n=12, alku=None, loppu=None, w=480, sar=4):
    import cv2
    R = []
    for nimi in nimet:
        o = otos(nimi); e = LI.esitys(nimi, o, H); a, b = max(o.t[0], alku or 0), min(o.t[-1], loppu or 999)
        for i in np.unique(np.round((np.linspace(a, b, n) - o.t[0]) * 24).astype(int)): im = cv2.resize(ruutu(nimi, e, i, o.t[i], 2 * w), (w, int(w * OT.OTOKSET[nimi]["koko"][1] / OT.OTOKSET[nimi]["koko"][0])), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{nimi} {o.t[i]:.2f}  kall {OT.kallistus(OT.hetki(nimi, o.t[i])):+.1f}", (8, 18), 0, .5, (0, 0, 200), 1, cv2.LINE_AA); R.append(im)
    hh = max(x.shape[0] for x in R); R = [np.vstack([x, np.full((hh - x.shape[0], x.shape[1], 3), 255, np.uint8)]) for x in R]; R += [R[0] * 0 + 255] * (-len(R) % sar); cv2.imwrite(str(ulos), np.vstack([np.hstack(R[j:j + sar]) for j in range(0, len(R), sar)]))


def tuhto():
    """Pojan takapuolen alin kohta lattiasta, kun hän istuu tallenteen 14_31 mukaan: siihen tuhdon yläpinta."""
    o = otos("3I"); e = LI.esitys("3I", o, H); r = []
    for i in range(0, e.n, 12):
        B = np.linalg.inv(OT.vene_matriisi(OT.hetki("3I", o.t[i]), "selka")); x = PK.karjet(e, i); x = x @ B[:3, :3].T + B[:3, 3]; l = (e.P()["upperleg01.L"][i] + e.P()["upperleg01.R"][i]) / 2 @ LI.C.T; l = B[:3, :3] @ l + B[:3, 3]; m = (np.abs(x[:, 0] - l[0]) < .10) & (np.abs(x[:, 1] - l[1]) < .14); r.append((l[0], x[m, 2].min(), np.percentile(x[(np.abs(x[:, 0] - l[0] - .05) < .05) & (np.abs(x[:, 1] - l[1]) < .14), 2], 1)))
    r = np.array(r); print("lonkka veneessä x", r[:, 0].round(3).min(), r[:, 0].round(3).max(), " alin kohta lonkan alla", r[:, 1].round(3).min(), r[:, 1].round(3).max(), " reiden alapinta 5 cm edempänä", r[:, 2].round(3).min(), " -> tuhto", OT.VENE["tuhto"])


# ---------- mitat ----------

def _osat():
    W = np.zeros((len(PK.v), len(PK.nimet)), np.float32); np.put_along_axis(W, PK.j, PK.w, 1); os_ = lambda f: W[:, [i for i, l in enumerate(PK.nimet) if f(l)]].sum(1)
    kasi = {p: np.flatnonzero(os_(lambda l: l.startswith(("wrist", "metacarpal", "finger", "lowerarm")) and l.endswith("." + p)) > .6)[::3] for p in "LR"}; return kasi, np.flatnonzero(os_(lambda l: l.startswith(("spine", "pelvis", "upperleg", "lowerleg", "root"))) > .7), {p: np.flatnonzero((os_(lambda l: l.startswith(("foot", "toe")) and l.endswith("." + p)) > .6) & (PK.v[:, 1] < .012)) for p in "LR"}, np.flatnonzero(os_(lambda l: l.startswith(("head", "upperarm", "lowerarm", "wrist", "finger", "metacarpal", "spine", "upperleg", "lowerleg"))) > .5)[::7]


def _laita():
    """Rungon sisäpinta (venemalli.py, jos se on): f(x, z) = puolileveys veneen omissa metreissä."""
    try: L = _lataa(3, "venemalli").pinta(); y0 = L[len(L) // 2, :, 1]; return lambda x, z: np.array([np.interp(q, L[:, i, 2], L[:, i, 0]) for q, i in zip(z, np.abs(y0[None] - x[:, None]).argmin(1))])
    except Exception as e_: print("venemalli puuttuu, laatikkomalli:", e_); return lambda x, z: rungon(x)[0] * (.55 + .45 * np.clip((z + OT.VENE["uppouma"]) / (OT.VENE["laita"] + OT.VENE["uppouma"]), 0, 1))


def _aaripaat(x, t, kynnys):
    """Käyrän ääripäiden hetket, kun heilahdus on vähintään kynnys."""
    from scipy.signal import find_peaks
    return np.sort(np.r_[t[find_peaks(x, prominence=kynnys)[0]], t[find_peaks(-x, prominence=kynnys)[0]]])


def mittaa(nimet=None):
    """Jokaisesta otoksesta: jalkapohjat lattiassa tai maassa, kädet irti vartalosta ja veneestä, pysyykö hän rajauksessa, painonsiirto ja vilkutus musiikkiin."""
    from scipy.spatial import cKDTree
    valmistele(); kasi, runko, pohja, keho = _osat(); laita = _laita()
    for nimi in nimet or OT.JARJESTYS:
        q = OT.OTOKSET[nimi]; o = otos(nimi); e = LI.esitys(nimi, o, H); P = e.P(); ha = q["hahmo"]; ven = ha["tapa"] != "kavelee"; t = np.array([OT.hetki(nimi, x) for x in o.t]); K_ = {p: [] for p in "LR"}; kv, kt, lv, ulk, kd = [9, 0], 9, [9, 0], [0, 0], [9, np.flatnonzero(PK.v[:, 1] > PK.luut["head"]["paa"][1] - .01), 0]; aj = np.array(q.get("ajo", [(t[0], .5, .5, 1), (t[-1], .5, .5, 1)]), float)
        va = 3 if ven else 1                                                              # kävelyssä joka ruutu, jotta askeleen hetki on tarkka
        for i in range(0, e.n, va):
            x = PK.karjet(e, i); nn = PK._normaali(x); T = cKDTree(x[runko]); B = np.linalg.inv(OT.vene_matriisi(t[i], q["maa"])); w = x @ B[:3, :3].T + B[:3, 3]
            for p in "LR":
                po = x[pohja[p]]; K_[p].append((w[pohja[p], 2] - OT.VENE["lattia"]) if ven else po[:, 2] - OT.korkeus(q["maa"], po[:, 0], po[:, 1])); d, j = T.query(x[kasi[p]]); s = ((x[kasi[p]] - x[runko][j]) * nn[runko][j]).sum(1); d = float(np.where((s < 0) & (d < .07), -d, d).min())           # kaukana pinnasta normaali ei kerro mitään
                if d < kv[0]: kv = [d, t[i]]
                if ven:
                    y = w[kasi[p]]; y = y[(y[:, 2] < OT.VENE["laita"] + .02) & (np.abs(y[:, 0]) < 1.3)]
                    if len(y): d = float((laita(y[:, 0], np.minimum(y[:, 2], OT.VENE["laita"])) - np.abs(y[:, 1])).min()); lv = [d, t[i]] if d < lv[0] else lv
            if kd[1] is not None: pa = x[kd[1]]; pn = nn[kd[1]]; ka = np.r_[x[kasi["L"]], x[kasi["R"]]]; d, j = cKDTree(pa).query(ka); s = ((ka - pa[j]) * pn[j]).sum(1); d = float(np.where((s < 0) & (d < .07), -d, d).min()); kd[0], kd[2] = (d, t[i]) if d < kd[0] else (kd[0], kd[2])
            d, j = cKDTree(x[kasi["L"]]).query(x[kasi["R"]]); s = ((x[kasi["R"]] - x[kasi["L"]][j]) * nn[kasi["L"]][j]).sum(1); kt = min(kt, float(np.where(s < 0, -d, d).min())); k = Kuva(nimi, t[i], 1000); u, z = k.uv(x[keho]); u = u / [k.w, k.h]; c = [np.interp(t[i], aj[:, 0], aj[:, a]) for a in (1, 2, 3)]; f = (u - c[:2]) / c[2] + .5; m = float(((f[:, 0] < 0) | (f[:, 0] > 1) | (f[:, 1] < 0)).mean()); ulk = [m, t[i]] if m > ulk[0] else ulk
        print(f"== {nimi} {ha['tapa']}")
        for p in "LR":
            a = np.array(K_[p]) * 1000
            if ven: print(f"  jalka {p}: pohja lattiasta {a.min():.0f}..{a.max():.0f} mm")
            else: al = a.min(1); print(f"  jalka {p}: pohjan alin kohta maasta {al.min():.0f} mm alimmillaan, tukivaiheessa {np.percentile(al[al < 25], 5) if (al < 25).any() else np.nan:.0f}..{np.percentile(al[al < 25], 95) if (al < 25).any() else np.nan:.0f} mm")
        print(f"  kädet: vartaloon {1000 * kv[0]:.0f} mm ({kv[1]:.2f}), päähän {1000 * kd[0]:.0f} mm ({kd[2]:.2f}), toisiinsa {1000 * kt:.0f} mm" + (f", laitaan {1000 * lv[0]:.0f} mm ({lv[1]:.2f})" if ven and lv[0] < 9 else "") + f"; rajauksen ulkopuolella enintään {100 * ulk[0]:.0f} % ({ulk[1]:.2f})")
        if any(x[0] == "keinuu" for x in q["liike"] if isinstance(x, tuple)):
            si = np.array([(LI.C @ (r - j_))[:2] @ (np.linalg.inv(OT.vene_matriisi(a, q["maa"]))[1, :2]) for a, r, j_ in zip(t, P["root"], (P["foot.L"] + P["foot.R"]) / 2)]); al = next(x for x in q["liike"] if x[0] == "keinuu")[2]; A = _aaripaat(si, t, .015); A = A[A > al]; KK = np.array(OT.KAANNOT); print("  painonsiirron ääripäät kääntöpisteisiin (ms):", {round(float(a), 2): int(round(1000 * (a - KK[np.abs(KK - a).argmin()]))) for a in A}, f"laajuus {100 * np.ptp(si[t > al]):.0f} cm")
        if any(x[0] == "143_25" for x in q["liike"] if isinstance(x, tuple)):
            for p in "RL": y = P[f"wrist.{p}"][:, 1] - P["upperarm01.L"][:, 1]; yl = np.flatnonzero((y[1:] > 0) & (y[:-1] <= 0)); al_ = np.flatnonzero((y[1:] <= 0) & (y[:-1] > 0)); print(f"  vilkutus {p}: nousee olkapään yli {t[yl + 1].round(2).tolist()}, ylimmillään {[round(float(x), 2) for x in _aaripaat(y, t, .06) if np.interp(x, t, y) > .05]}, laskee olkapään ali {t[al_ + 1].round(2).tolist()}")
        if not ven:
            ask = {p: [] for p in "LR"}; kos = {p: [round(float(t[i] - (.012 - a[i]) / (a[i - 1] - a[i]) / 24), 2) for i in range(1, len(a)) if a[i] < .012 <= a[i - 1] and a[max(0, i - 9):i].max() > .035] for p, a in ((p, np.array(K_[p]).min(1)) for p in "LR")}; nel = np.array(LI.neljasosat(t[0] - 1, t[-1] + 1)); print("  jalkapohja maahan (ms askelsykkeeseen):", {x: int(round(1000 * (x - nel[np.abs(nel - x).argmin()]))) for x in sorted(kos["L"] + kos["R"])})
            for p in "LR": v = np.linalg.norm(np.gradient(LI.M.gauss(P[f"foot.{p}"], 1)[:, [0, 2]], axis=0), axis=1) * 24; ask[p] = [i for i in range(2, e.n) if v[i] < .25 <= v[i - 1] and v[max(0, i - 7):i].max() > .8]; sei = v < .12; liu = max((np.linalg.norm(P[f"toe2-1.{p}"][b] - P[f"toe2-1.{p}"][a]) for a, b in _jaksot(sei)), default=0); print(f"  askel {p}: maahan {[round(float(t[i]), 2) for i in ask[p]]}, luisto tuen aikana enintään {1000 * liu:.0f} mm")


def _jaksot(m):
    r = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(a, b - 1) for a, b in zip(r[::2], r[1::2]) if b - a > 3]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "keinu": keinu(*a[1:])
    elif a[0] == "tuhto": tuhto()
    elif a[0] == "arkki": arkki(a[1], a[2].split(","), int(a[3]) if len(a) > 3 else 12, *(float(x) for x in a[4:6]))
    elif a[0] == "mittaa": mittaa(a[1].split(",") if len(a) > 1 else None)
