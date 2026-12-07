# -*- coding: utf-8 -*-
r"""Kullervo I: täysi, tarkistettu cue-luettelo (kierros 2: dynamiikka ja aika).
Ajo: .venv\Scripts\python.exe -I analysis\cuet2.py   (deterministinen, siemen SEED)
Lukee: build/kullervo1/{soundtrack.wav,ohjaus.f32,ohjaus.json}, annotations/{tapahtumat,ankkurit}_kullervo1.json
Kirjoittaa: annotations/cuet_kullervo1.json, runs/analyysi/{klikit_A,klikit_dyn,klikit_tempo}.wav,
            cuekartta_1..6.png, raportti_cuet.md. Välimuisti: runs/analyysi/cuet2_cache.npz (poista = laskee uudelleen).
Mittaukset tehdään itse äänestä (oma STFT), ei putken kanavista; kanavia käytetään vain vertailuun."""
import json, os, sys, math, collections
import numpy as np, soundfile as sf, scipy.signal as ss, scipy.ndimage as ndi
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build", "kullervo1")
AN = os.path.join(ROOT, "annotations")
OUT = os.path.join(ROOT, "runs", "analyysi")
SEED = 20261206
FPS = 100                      # oma ruutunopeus (10 ms)
SR = 48000
HOP = SR // FPS
NF = 2048
BANDS = [(20, 150), (150, 500), (500, 2000), (2000, 6000), (6000, 20000)]
BNAME = ["matala", "keski_matala", "keski", "korkea", "kirkas"]
CACHE = os.path.join(OUT, "cuet2_cache.npz")


def mmss(t):
    return "%d:%04.1f" % (int(t // 60), t - 60 * int(t // 60))


def load_mono():
    y, sr = sf.read(os.path.join(B, "soundtrack.wav"), dtype="float32", always_2d=True)
    assert sr == SR
    return y.mean(1)


def features():
    """Oma analyysi 100 fps: kaistaenergiat (dB), äänekkyys, flux, matalan kaistan verho, AM-käyrät."""
    if os.path.exists(CACHE):
        z = np.load(CACHE)
        d = {k: z[k] for k in z.files}
        if "flux2" in d:
            return d
        import librosa
        y = load_mono()
        T = int(d["T"])
        f2 = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, n_fft=NF, n_mels=128, fmax=8000, lag=2, max_size=3)
        f2 = np.pad(f2, (0, max(0, T - len(f2))))[:T]
        d["flux2"] = f2.astype(np.float32)
        np.savez_compressed(CACHE, **d)
        return d
    import librosa
    y = load_mono()
    n = len(y)
    T = n // HOP + 1
    ypad = np.pad(y, (NF // 2, NF // 2), mode="reflect")
    f = np.fft.rfftfreq(NF, 1 / SR)
    # K-painotuksen kaltainen paino: ylipäästö ~60 Hz, +4 dB hyllyn yli 2 kHz
    wk = (f ** 2 / (f ** 2 + 60.0 ** 2)) ** 2 * (1 + 1.5 * (f > 2000))
    win = np.hanning(NF + 1)[:-1].astype(np.float32)
    P = np.zeros((5, T), np.float64)
    Lp = np.zeros(T)
    flux = np.zeros(T)
    prevlog = None
    CH = 4000
    for s in range(0, T, CH):
        e = min(T, s + CH)
        idx = (np.arange(s, e)[:, None] * HOP + np.arange(NF)[None, :])
        fr = ypad[idx] * win
        S = np.abs(np.fft.rfft(fr, axis=1)) ** 2 / (win ** 2).sum()
        for b, (lo, hi) in enumerate(BANDS):
            m = (f >= lo) & (f < hi)
            P[b, s:e] = S[:, m].sum(1)
        Lp[s:e] = (S * wk[None]).sum(1)
        lg = np.log1p(1000 * np.sqrt(S))   # log-kompressoitu amplitudi
        lg = np.concatenate([prevlog[None], lg]) if prevlog is not None else np.concatenate([lg[:1], lg])
        d = np.maximum(lg[1:] - lg[:-1], 0)
        flux[s:e] = d.mean(1)
        prevlog = lg[-1]
    # matala kaista 20-150 Hz erikseen (hyvä taajuuserottelu): alinäytteistys 3 kHz
    y3 = ss.resample_poly(y, 1, 16)
    sos = ss.butter(4, [20, 150], btype="band", fs=3000, output="sos")
    low = ss.sosfiltfilt(sos, y3)
    env_low = np.abs(ss.hilbert(low))
    env_low = ndi.uniform_filter1d(env_low, 9)             # ~3 ms.. 
    t3 = np.arange(len(y3)) / 3000.0
    tt = np.arange(T) / FPS
    lowE = np.interp(tt, t3, env_low)
    # 100 fps pyöristys kaistalle 0 (parempi matala): teho 170 ms ikkunassa
    low_pow = ss.fftconvolve(low ** 2, np.hanning(513) / np.hanning(513).sum(), mode="same")
    P[0] = np.interp(tt, t3, low_pow) * 3000.0 / 1 + 1e-18
    # AM: keskikaistan (800-4000 Hz) verho 100 fps
    # lasketaan välimuotoisen STFT:n kaistasummasta uudelleen: käytä P[2] ja P[3]
    f2 = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, n_fft=NF, n_mels=128, fmax=8000, lag=2, max_size=3)
    f2 = np.pad(f2, (0, max(0, T - len(f2))))[:T]
    out = dict(P=P, Lp=Lp, flux=flux, lowE=lowE, T=np.array(T), flux2=f2.astype(np.float32))
    np.savez_compressed(CACHE, **out)
    return out


# ---------------------------------------------------------------- konteksti
def db10(x):
    return 10 * np.log10(np.maximum(x, 1e-12))


def sw_max(a, n):
    """max ikkunassa [i, i+n-1] (aikasuunnassa eteen), a 1-D tai (k,T)"""
    pad = [(0, 0)] * (a.ndim - 1) + [(0, n - 1)]
    return np.lib.stride_tricks.sliding_window_view(np.pad(a, pad, constant_values=-999), n, axis=-1).max(-1)


class C:  # yksinkertainen kontekstiolio
    pass


def build_ctx():
    c = C()
    F = features()
    c.P = F["P"]
    c.T = c.P.shape[1]
    c.dur = c.T / FPS
    c.t = np.arange(c.T) / FPS
    fl = np.percentile(c.P, 0.5, axis=1)[:, None]
    c.Pc = np.maximum(c.P, fl)
    c.Pdb = db10(c.Pc)
    c.Ptot = c.Pc.sum(0)
    c.cs = np.concatenate([np.zeros((5, 1)), np.cumsum(c.Pc, 1)], 1)
    c.cst = np.concatenate([[0], np.cumsum(c.Ptot)])
    Lp = np.maximum(F["Lp"], 1e-9)
    c.Lp = Lp
    c.Lf = db10(ndi.uniform_filter1d(Lp, 6))      # 60 ms
    c.Ls = db10(ndi.uniform_filter1d(Lp, 40))     # 0.4 s
    c.L1 = db10(ndi.uniform_filter1d(Lp, 100))    # 1 s
    c.Lp1, c.Lp995 = np.percentile(c.Ls, [1, 99.5])
    c.flux = F["flux"]
    c.flux2 = F["flux2"].astype(float)
    c.y = None
    # vertailukanavat (30 fps), vain vertailuun / piirtoon
    J = json.load(open(os.path.join(B, "ohjaus.json"), encoding="utf-8"))
    names = [k["nimi"] for k in J["kanavat"]]
    O = np.fromfile(os.path.join(B, "ohjaus.f32"), dtype="<f4").reshape(-1, J["kanavia"])
    c.ch = lambda n: O[:, names.index(n)]
    c.ch_t = np.arange(O.shape[0]) / 30.0
    c.D = json.load(open(os.path.join(AN, "tapahtumat_kullervo1.json"), encoding="utf-8"))
    c.JK = json.load(open(os.path.join(AN, "ankkurit_kullervo1.json"), encoding="utf-8"))
    c.jak = [(j["id"], j["alku_s"], j["loppu_s"], j["nimi"]) for j in c.JK["jaksot"]]
    c.jak_a = np.array([j[1] for j in c.jak])
    c.rng = np.random.default_rng(SEED)
    return c


def x01(c, Ldb):
    return np.clip((np.asarray(Ldb) - c.Lp1) / (c.Lp995 - c.Lp1), 0, 1)


def jakso_of(c, t):
    k = int(np.searchsorted(c.jak_a, t, side="right") - 1)
    return c.jak[max(0, min(k, len(c.jak) - 1))][0]


def idx(c, t):
    return int(min(max(round(t * FPS), 0), c.T - 1))


def pre_mean(c, i, a=35, b=10):
    i0 = max(i - a, 0)
    i1 = max(i - b, i0 + 1)
    return (c.cs[:, i1] - c.cs[:, i0]) / (i1 - i0), (c.cst[i1] - c.cst[i0]) / (i1 - i0)


def tun(c):
    """tason merkintä (mitattu taso, ei partituurin merkintä)"""
    pass


def merkki(x):
    return "pp" if x < 0.25 else "p" if x < 0.40 else "mp" if x < 0.55 else "mf" if x < 0.70 else "f" if x < 0.85 else "ff"


# ---------------------------------------------------------------- aksenttien oma mittaus
def accent_feats(c, tlist):
    """Jokaiselle ajalle: kaistoittaiset nousut dB (5), kokonaisnousu RT, kaistojen lkm (nousu>=3 dB),
    flux-suhde (huippu +-60 ms / mediaani +-1 s), matalan osuus, profiili (matala/keski/korkea)."""
    if not hasattr(c, "_pm"):
        c._pm = sw_max(c.Pdb, 13)                        # [i, i+12]
        c._ptm = sw_max(db10(c.Ptot), 13)
        c._pd = sw_max(c.Pdb, 5)
        c._fl = sw_max(c.flux, 13)
    t = np.asarray(tlist, float)
    n = len(t)
    R = np.zeros((n, 5)); RT = np.zeros(n); FR = np.zeros(n)
    for k in range(n):
        i = idx(c, t[k])
        pre, pt = pre_mean(c, i)
        R[k] = c._pm[:, i] - db10(pre)
        RT[k] = c._ptm[i] - db10(pt)
        lo = max(i - 3, 0)
        fpk = c.flux[lo:i + 13].max()
        med = np.median(c.flux[max(i - 100, 0):i + 101]) + 1e-9
        FR[k] = fpk / med
    Rp = np.maximum(R, 0)
    s = Rp.sum(1) + 1e-9
    prof = np.stack([(Rp[:, 0] + Rp[:, 1]) / s, Rp[:, 2] / s, (Rp[:, 3] + Rp[:, 4]) / s], 1)
    return dict(R=R, RT=RT, nb=(R >= 3).sum(1), FR=FR, low=Rp[:, 0] / s, prof=prof)


def onset_strong(af):
    return (af["RT"] >= 6) | (af["R"].max(1) >= 9)


def onset_hit(af):
    """kuultava isku: kokonaisnousu >= 3,5 dB tai jokin kaista nousee >= 6 dB (nousu 0..+120 ms, ennen 100-350 ms)"""
    return (af["RT"] >= 3.5) | (af["R"].max(1) >= 6)


# ---------------------------------------------------------------- 1. laaduntarkistus
def get_y(c):
    if c.y is None:
        c.y = load_mono()
    return c.y


def midi_hz(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12.0)


def salience_rank(c, t, midi, nfft=None):
    """Sävelen 'midi' sijoitus (0..1, 1 = vahvin) ympäröivien +-12 puolisävelaskeleen joukossa hetkellä t.
    Energia = amplitudi perus- + 2. + 3. osasävelellä (+-0,5 pks)."""
    y = get_y(c)
    if nfft is None:
        nfft = 16384 if midi < 60 else 8192 if midi < 80 else 4096
    s0 = int(t * SR) - nfft // 2
    seg = np.zeros(nfft, np.float32)
    a = max(s0, 0)
    b = min(s0 + nfft, len(y))
    if b <= a:
        return 0.0
    seg[a - s0:b - s0] = y[a:b]
    S = np.abs(np.fft.rfft(seg * np.hanning(nfft)))
    f = np.fft.rfftfreq(nfft, 1 / SR)
    ms = np.arange(midi - 12, midi + 13)
    e = np.zeros(len(ms))
    for k, m in enumerate(ms):
        for h, w in ((1, 1.0), (2, 0.6), (3, 0.4)):
            fc = midi_hz(m) * h
            lo = fc * 2 ** (-0.5 / 12)
            hi = fc * 2 ** (0.5 / 12)
            sel = (f >= lo) & (f <= hi)
            if sel.any() and hi < SR / 2:
                e[k] += w * S[sel].max()
    r = e[12]
    return float((e < r).sum()) / (len(e) - 1)


def quality(c):
    """Pistokoe (15 satunnaista/lista, siemen) + kokolistatarkistus + satunnaisaikojen perustaso."""
    D = c.D
    rng = np.random.default_rng(SEED + 1)
    res = {}
    c.qflags = {}
    A = D["aksentit"]
    tA = np.array([a["t"] for a in A])
    selA = np.array([a["selva"] for a in A])
    afA = accent_feats(c, tA)
    hitA = onset_hit(afA)
    trand = rng.uniform(1, c.dur - 1, 3000)
    afR = accent_feats(c, trand)
    base_onset = float(onset_hit(afR).mean())
    base_strong = float(onset_strong(afR).mean())
    c.afA, c.tA, c.selA, c.hitA = afA, tA, selA, hitA

    def pick(n, k=15):
        return sorted(rng.choice(n, min(k, n), replace=False).tolist())

    def rec(name, n, idxs, hits, full=None, base=None, note="", extra=None):
        h = int(sum(bool(x) for x in hits))
        r = dict(n=n, pistokoe_n=len(idxs), pistokoe_osuma=h, osuma_pistokoe=round(h / max(len(idxs), 1), 2),
                 osuma_kaikki=None if full is None else round(float(full), 3), perustaso_satunnainen=base, huomio=note)
        if extra:
            r.update(extra)
        res[name] = r

    for nm, m in (("aksentit_selva", selA), ("aksentit_ei_selva", ~selA)):
        ii = np.where(m)[0]
        pk = [ii[j] for j in pick(len(ii))]
        rec(nm, int(m.sum()), pk, [hitA[k] for k in pk], hitA[ii].mean(), round(base_onset, 3),
            "isku = kokonaisnousu >=3,5 dB tai jokin kaista >=6 dB (0..+120 ms vs. 100-350 ms ennen); vahva = >=6 dB / kaista >=9 dB",
            extra=dict(osuma_vahva_kaikki=round(float(onset_strong(afA)[ii].mean()), 3), perustaso_vahva=round(base_strong, 3)))
    for nm in ("iskut", "tahdin_alut"):
        tl = np.array(D[nm])
        af = accent_feats(c, tl)
        h = onset_hit(af)
        pk = pick(len(tl))
        rec(nm, len(tl), pk, [h[k] for k in pk], h.mean(), round(base_onset, 3),
            "osuma = isku osuu kuultavaan alkuun (kuten yllä); puuttuva alku ei ole vielä virhe (hiljainen/legato pulssi)",
            extra=dict(osuma_vahva_kaikki=round(float(onset_strong(af).mean()), 3), perustaso_vahva=round(base_strong, 3)))
        if nm == "iskut":
            ibi = np.diff(tl)
            res[nm]["ibi_mediaani_s"] = round(float(np.median(ibi)), 3)
            res[nm]["ibi_p10_p90"] = [round(float(np.percentile(ibi, 10)), 2), round(float(np.percentile(ibi, 90)), 2)]

    for nm, sign in (("paisutukset", 1), ("hiipumiset", -1)):
        L = D[nm]

        def test(e, sign=sign):
            a = e["alku"]
            b = e["huippu"] if "huippu" in e else e["loppu"]
            ia, ib = idx(c, a), idx(c, b)
            if ib - ia < 20:
                return False
            seg = c.L1[ia:ib + 1]
            d = sign * (c.Ls[ib] - c.Ls[ia])
            rho = spearmanr(np.arange(len(seg)), sign * seg)[0]
            return bool(d >= max(3.0, 0.6 * abs(e["muutos_db"])) and rho >= 0.5)
        pk = pick(len(L))
        full = np.mean([test(e) for e in L])
        rec(nm, len(L), pk, [test(L[k]) for k in pk], full, None,
            "osuma = oman aanekkyyskayran muutos >= max(3 dB, 0,6 x ilmoitettu) ja monotoninen (Spearman >= 0,5)")

    L = D["aallot"]
    bmap = {"matala": 0, "keski_matala": 1, "keski": 2, "korkea": 3, "kirkas": 4}

    def wtest(e):
        ser = db10(c.Ptot) if e["kaista"] == "kaikki" else c.Pdb[bmap[e["kaista"]]]
        ia, ip, ib = idx(c, e["alku"]), idx(c, e["huippu"]), idx(c, e["loppu"])
        w = 5
        top = ser[max(ip - 3, 0):ip + 4].max()
        return bool((top - ser[max(ia - w, 0):ia + 1].mean() >= 2.0) and (top - ser[ib:ib + w + 1].mean() >= 1.0))
    orch = [k for k, e in enumerate(L) if e["lahde"] == "orkesteri"]
    pk = [orch[j] for j in pick(len(orch))]
    rec("aallot", len(L), pk, [wtest(L[k]) for k in pk], np.mean([wtest(L[k]) for k in orch]), None,
        "osuma = kaistan huippu >=2 dB alun ja >=1 dB lopun yli; %d aaltoa on laulustemmasta (ei tulkita)" % (len(L) - len(orch)),
        dict(n_laulu_lahde=len(L) - len(orch)))

    L = D["pudotukset"]

    def dtest(e):
        i = idx(c, e["t"])
        a = c.Lf[max(i - 50, 0):max(i - 5, 1)].mean()
        b = c.Lf[i + 5:i + 60].mean()
        return bool((a - b) >= max(6.0, 0.6 * e["pudotus_db"]))
    c.qflags["pudotukset"] = [dtest(e) for e in L]
    pk = pick(len(L))
    rec("pudotukset", len(L), pk, [dtest(L[k]) for k in pk], np.mean([dtest(e) for e in L]), None,
        "osuma = taso (0,5 s ennen vs jalkeen) putoaa >= max(6 dB, 0,6 x ilmoitettu); 6 kpl, kaikki tarkistettu")

    L = D["fermaatit"]
    ibt = np.array(D["iskut"])

    def ftest(e):
        ia, ib = idx(c, e["alku"] + 0.15), idx(c, e["loppu"] - 0.1)
        if e["kesto"] < 0.8 or ib <= ia:
            return False
        fl_in = c.flux[ia:ib].max()
        med = np.median(c.flux[max(ia - 400, 0):ia + 400]) + 1e-9
        nobeat = not ((ibt > e["alku"] + 0.15) & (ibt < e["loppu"] - 0.1)).any()
        return bool(nobeat and fl_in < 3.0 * med)
    c.qflags["fermaatit"] = [ftest(e) for e in L]
    pk = pick(len(L))
    rec("fermaatit", len(L), pk, [ftest(L[k]) for k in pk], np.mean([ftest(e) for e in L]), None,
        "osuma = kesto >= 0,8 s, ei iskua eika uutta flux-huippua (>3x mediaani) sisalla")

    L = D["pyyhkaisyt"]

    def sweep_dir(t0, t1, lo_m, hi_m):
        """Hallitseva taajuus (STFT 4096, 15 ms askel) rajattuna sweepin savelalueeseen: Spearman ajan suhteen."""
        y = get_y(c)
        ts = np.arange(t0 - 0.03, t1 + 0.03, 0.015)
        f = np.fft.rfftfreq(4096, 1 / SR)
        m = (f >= midi_hz(lo_m - 2)) & (f <= midi_hz(hi_m + 2))
        fm = f[m]
        pk = []
        for t in ts:
            s0 = int(t * SR) - 2048
            seg = np.zeros(4096, np.float32)
            a_, b_ = max(s0, 0), min(s0 + 4096, len(y))
            if b_ <= a_:
                pk.append(np.nan); continue
            seg[a_ - s0:b_ - s0] = y[a_:b_]
            S = np.abs(np.fft.rfft(seg * np.hanning(4096)))[m]
            pk.append(np.log2(fm[np.argmax(S)]))
        pk = np.array(pk)
        ok = ~np.isnan(pk)
        if ok.sum() < 5:
            return 0.0
        return float(spearmanr(ts[ok], pk[ok])[0])

    def ptest(e):
        r = sweep_dir(e["alku"], e["huippu"], e["ala_midi"], e["yla_midi"])
        return bool((r >= 0.6) if e["suunta"] == "ylos" else (r <= -0.6))
    pk = pick(len(L))
    rb = np.random.default_rng(SEED + 3)
    bl = []
    for e in L:
        t0 = float(rb.uniform(5, c.dur - 5))
        r = sweep_dir(t0, t0 + (e["huippu"] - e["alku"]), e["ala_midi"], e["yla_midi"])
        bl.append(abs(r) >= 0.6)
    rec("pyyhkaisyt", len(L), pk, [ptest(L[k]) for k in pk], np.mean([ptest(e) for e in L]), round(float(np.mean(bl)), 2),
        "osuma = hallitseva taajuus (savelalueella) etenee ilmoitettuun suuntaan, |Spearman| >= 0,6; 9 kpl, kaikki tarkistettu; perustaso = satunnainen ikkuna")

    L = D["pitkat"]

    def ltest(e):
        ts = [e["alku"] + 0.3, 0.5 * (e["alku"] + e["loppu"]), e["loppu"] - 0.3]
        ok = [salience_rank(c, t, e["midi"]) >= 0.88 for t in ts]
        return sum(ok) >= 2
    pk = pick(len(L))
    rb = np.random.default_rng(SEED + 2)
    bl = []
    for k in pk:
        e = dict(L[k])
        e["midi"] = int(rb.integers(36, 88))
        bl.append(ltest(e))
    rec("pitkat", len(L), pk, [ltest(L[k]) for k in pk], None, round(float(np.mean(bl)), 2),
        "osuma = savel top-3 (+-12 pks) >=2/3 mittauskohdassa; perustaso = sama testi vaaralla savelkorkeudella")

    L = D["sisaantulot"]

    def stest(e):
        b = bmap[e["kaista"]]
        i = idx(c, e["t"])
        before = c.Pdb[b][max(i - 150, 0):max(i - 30, 1)].mean()
        after = c.Pdb[b][i + 10:i + 80].mean()
        return bool((after - before) >= 6.0)
    c.qflags["sisaantulot"] = [stest(e) for e in L]
    rec("sisaantulot", len(L), list(range(len(L))), [stest(e) for e in L], np.mean([stest(e) for e in L]), None,
        "osuma = kaistan taso +0,1..0,8 s jalkeen >= 6 dB yli edeltavan 1,5 s keskiarvon; 14 kpl, kaikki tarkistettu")

    L = D["triolit"]

    def ttest(e):
        if e["lyonteja"] < 3:
            return False
        ts = np.array(e["iskut"])
        return bool(onset_hit(accent_feats(c, ts)).mean() >= 0.6)
    n_short = sum(1 for e in L if e["lyonteja"] < 3)
    rec("triolit", len(L), list(range(len(L))), [ttest(e) for e in L], np.mean([ttest(e) for e in L]), None,
        "osuma = >=3 lyontia ja >=60 %% niista todellisia alkuja; %d/%d listan kohdasta on vain 1-2 lyontia" % (n_short, len(L)))

    L = D["hiljaisuudet"]

    def htest(e):
        a = idx(c, e["alku"])
        b = max(idx(c, e["loppu"]), a + 1)
        ref = np.median(c.Ls[max(a - 300, 0):max(a - 20, 1)]) if a > 40 else c.Lp995
        m = c.Lf[a:b].mean()
        return bool((m <= ref - 15) or (m <= c.Lp1 + 4))
    pk = pick(len(L))
    rec("hiljaisuudet", len(L), pk, [htest(L[k]) for k in pk], np.mean([htest(e) for e in L]), None,
        "osuma = taso >=15 dB alle edeltavan 3 s mediaanin tai lahella koko aanitteen minimia")

    L = D["huiput"]

    def utest(e):
        i = idx(c, e["t"])
        w = 200
        seg = c.L1[max(i - w, 0):i + w]
        return bool(c.L1[i] >= seg.max() - 1.0)
    pk = pick(len(L))
    rec("huiput", len(L), pk, [utest(L[k]) for k in pk], np.mean([utest(e) for e in L]), None,
        "osuma = 1 s aanekkyys on paikallinen maksimi +-2 s sisalla (+-1 dB)")
    c.quality_res = res
    return res


# ---------------------------------------------------------------- 3. dynamiikka
def alt_extrema(x, prom):
    """vuorottelevat huiput/laaksot (prominenssi prom); palauttaa [(i, 'p'|'t')]"""
    pk, _ = ss.find_peaks(x, prominence=prom)
    tr, _ = ss.find_peaks(-x, prominence=prom)
    ext = sorted([(int(i), "p") for i in pk] + [(int(i), "t") for i in tr])
    out = []
    for i, k in ext:
        if out and out[-1][1] == k:
            j, _ = out[-1]
            if (k == "p" and x[i] > x[j]) or (k == "t" and x[i] < x[j]):
                out[-1] = (i, k)
        else:
            out.append((i, k))
    if out:
        i0, k0 = out[0]
        if i0 > 0:
            out.insert(0, (0, "t" if k0 == "p" else "p"))
        i1, k1 = out[-1]
        if i1 < len(x) - 1:
            out.append((len(x) - 1, "t" if k1 == "p" else "p"))
    return out


def hairpin_segments(x, prom, dmin, ddb):
    ext = alt_extrema(x, prom)
    segs = []
    for (i, ki), (j, kj) in zip(ext[:-1], ext[1:]):
        dur = (j - i) / FPS
        d = x[j] - x[i]
        if dur >= dmin and abs(d) >= ddb:
            segs.append((i, j, d))
    return segs


def dynamics(c):
    out = []
    # suuret kaaret (>= 15 s): ~3 s tasoitus, prominenssi 3 dB, muutos >= 5 dB
    Lg = ndi.gaussian_filter1d(c.L1, 150)
    arcs = hairpin_segments(Lg, 3.0, 15.0, 5.0)
    # pienet aallot: 0,4 s tasoitus, prominenssi 2,5 dB, 1,5..15 s
    Lw = ndi.gaussian_filter1d(c.L1, 35)
    waves = hairpin_segments(Lw, 2.0, 1.5, 3.0)
    waves = [w for w in waves if (w[1] - w[0]) / FPS <= 15.0]

    def mk(i, j, kind, ser):
        # hienosäätö: tarkka alku/loppu alkuperäisestä (0,4 s) käyrästä +-0,5 s
        Ls = c.Ls
        d = Ls[j] - Ls[i]
        a = max(0, i - 50); b = min(c.T, i + 51)
        i2 = a + (int(np.argmin(Ls[a:b])) if d > 0 else int(np.argmax(Ls[a:b])))
        a = max(0, j - 50); b = min(c.T, j + 51)
        j2 = a + (int(np.argmax(Ls[a:b])) if d > 0 else int(np.argmin(Ls[a:b])))
        if j2 <= i2:
            i2, j2 = i, j
        dd = Ls[j2] - Ls[i2]
        dur = (j2 - i2) / FPS
        return dict(alku=round(i2 / FPS, 2), loppu=round(j2 / FPS, 2), db0=round(float(Ls[i2]), 1), db1=round(float(Ls[j2]), 1),
                    muutos_db=round(float(dd), 1), kesto=round(dur, 2), jyrkkyys_db_s=round(float(dd / dur), 2),
                    taso0=round(float(x01(c, Ls[i2])), 3), taso1=round(float(x01(c, Ls[j2])), 3), suunta="cresc" if dd > 0 else "dim")
    for (i, j, d) in arcs:
        e = mk(i, j, "kaari", Lg)
        e["luokka"] = "kaari"
        out.append(e)
    for (i, j, d) in waves:
        e = mk(i, j, "aalto", Lw)
        e["luokka"] = "aalto"
        out.append(e)
    # kaari-id aalloille
    arcs_l = [e for e in out if e["luokka"] == "kaari"]
    for e in out:
        if e["luokka"] == "aalto":
            m = (e["alku"] + e["loppu"]) / 2
            e["kaari"] = next((("%.1f-%.1f" % (a["alku"], a["loppu"])) for a in arcs_l if a["alku"] <= m <= a["loppu"]), None)
    return sorted(out, key=lambda e: (e["alku"], e["luokka"]))


def subito(c):
    """|dL| >= 8 dB 0,5 s:ssa, molempiin suuntiin. pre = [t-0,4, t-0,05], post = [t+0,5, t+0,9]."""
    Lf = c.Lf
    n = c.T
    cs = np.concatenate([[0], np.cumsum(c.Lf)])

    def mean(a, b):
        a = np.clip(a, 0, n - 1); b = np.clip(b, 1, n)
        return (cs[b] - cs[a]) / np.maximum(b - a, 1)
    ii = np.arange(n)
    pre = mean(ii - 40, ii - 5)
    post = mean(ii + 50, ii + 90)
    D = post - pre
    out = []
    for sign, nm in ((1, "subito_f"), (-1, "subito_p")):
        d = sign * D
        pk, _ = ss.find_peaks(d, height=8.0, distance=60)
        for i in pk:
            # siirtymä toteutuu 0,5 s:ssa: 6 dB jo [t, t+0,5]; tasoa pidetään (post-minimi)
            seg = Lf[i:i + 50]
            seg_pre = Lf[max(i - 40, 0):i - 5 + 1] if i > 5 else Lf[:1]
            reach = sign * ((seg.max() if sign > 0 else seg.min()) - pre[i])
            if reach < 6.0:
                continue
            hold = Lf[min(i + 50, n - 1):min(i + 90, n)]
            held = (hold.min() >= post[i] - 4) if sign > 0 else (hold.max() <= post[i] + 4)
            prehold = (seg_pre.min() >= pre[i] - 4) if sign < 0 else True
            if not (held and prehold):
                continue
            # tarkka hetki: suurin |dL/dt| ikkunassa +-0,4 s (60 ms:n tasoituksella)
            a = max(i - 40, 1); b = min(i + 40, n - 1)
            g = sign * (Lf[a + 3:b + 3] - Lf[a - 1:b - 1])[:b - a]
            t = (a + int(np.argmax(g))) / FPS
            l0, l1 = float(pre[i]), float(post[i])
            out.append(dict(t=round(t, 2), laji=nm, muutos_db=round(l1 - l0, 1), taso0=round(float(x01(c, l0)), 3),
                            taso1=round(float(x01(c, l1)), 3), db0=round(l0, 1), db1=round(l1, 1)))
    return sorted(out, key=lambda e: e["t"])


def plateaus(c):
    """Tasanteet: >= 5 s jakso, jossa 1 s tasoitettu taso vaihtelee <= 4 dB; luokitus keskitason mukaan."""
    x = c.L1
    n = c.T
    out = []
    s = 0
    step = 25
    while s < n - 500:
        e = s + 500
        seg = x[s:e]
        if seg.max() - seg.min() <= 4.0:
            while e < n and x[s:e + step].max() - x[s:e + step].min() <= 4.0:
                e += step
            out.append((s, min(e, n)))
            s = e
        else:
            s += step
    res = []
    for s, e in out:
        lv = float(np.median(x[s:e]))
        xx = float(x01(c, lv))
        res.append(dict(alku=round(s / FPS, 2), loppu=round(e / FPS, 2), db=round(lv, 1), taso=round(xx, 3), merkki=merkki(xx),
                        vaihtelu_db=round(float(x[s:e].max() - x[s:e].min()), 1)))
    return res


def pauses(c):
    """Tauot: 60 ms taso >= 18 dB alle edeltävän (t-2,5..t-0,5 s) mediaanin, >= 0,25 s; hiljaisuus: taso lähellä minimiä."""
    Lf = c.Lf
    n = c.T
    ref = ndi.median_filter(c.Ls, size=200, mode="nearest")
    ref = np.concatenate([np.full(100, ref[0]), ref[:-100]])    # viive 1 s -> ikkuna ~ [t-2, t-0]
    rel = Lf < ref - 18.0
    ab = Lf < c.Lp1 + 4.0
    res = []
    for m, nm in ((rel & ~ab, "tauko"), (ab, "hiljaisuus")):
        lab, k = ndi.label(m)
        for q in range(1, k + 1):
            ii = np.where(lab == q)[0]
            res.append([ii[0], ii[-1], nm])
    # yhdistä < 0,12 s aukot samanlajisten välillä
    res.sort()
    merged = []
    for a, b, nm in res:
        if merged and merged[-1][2] == nm and a - merged[-1][1] <= 12:
            merged[-1][1] = b
        else:
            merged.append([a, b, nm])
    out = []
    for a, b, nm in merged:
        d = (b - a + 1) / FPS
        if d >= 0.25:
            out.append(dict(alku=round(a / FPS, 2), loppu=round((b + 1) / FPS, 2), pituus_s=round(d, 2), laji=nm,
                            db=round(float(Lf[a:b + 1].mean()), 1), edeltava_db=round(float(ref[a]), 1)))
    return out


# ---------------------------------------------------------------- 2. aksenttien luokittelu
def nms(t, score, mask, win):
    ids = np.where(mask)[0]
    ids = ids[np.argsort(-score[ids], kind="stable")]
    keep = []
    for k in ids:
        if all(abs(t[k] - t[j]) > win for j in keep):
            keep.append(int(k))
    return np.array(sorted(keep), dtype=int)


def classify_accents(c, subitos):
    A = c.D["aksentit"]
    af = c.afA
    t = c.tA
    RT, nb, R = af["RT"], af["nb"], af["R"]
    sel = c.selA
    n = len(A)
    env = np.zeros(n)
    for k in range(n):
        lo = np.searchsorted(t, t[k] - 2.5)
        hi = np.searchsorted(t, t[k] + 2.5)
        m = np.ones(hi - lo, bool)
        m[k - lo] = False
        env[k] = np.percentile(RT[lo:hi][m], 75) if m.sum() > 3 else 0.0
    ex = RT - env
    # A: rakenteellinen isku
    vp = np.array([a["voima01"] for a in A])
    mx = R.max(1)
    mA = (nb >= 4) & (((RT >= 7.5) & (ex >= 3.0)) | (mx >= 20.0) | (sel & (vp >= 0.95) & (RT >= 3.0)))
    kA = list(nms(t, RT + mx / 10.0, mA, 0.4))
    # + äkilliset tutti-alut: subito_f, jonka kohdalla (+-0,35 s) on aksentti (valitaan suurin nousu), >= 4 kaistaa
    for s in subitos:
        if s["laji"] != "subito_f":
            continue
        cand = np.where((np.abs(t - s["t"]) <= 0.35))[0]
        if len(cand) == 0:
            continue
        k = int(cand[np.argmax(RT[cand])])
        if nb[k] >= 3 and RT[k] >= 3.0 and all(abs(t[k] - t[j]) > 0.4 for j in kA):
            kA.append(k)
    kA = sorted(set(kA))
    isA = np.zeros(n, bool)
    isA[kA] = True
    # B: selvä fraasin aksentti
    mB = sel & ~isA & (((RT >= 4.0) & (nb >= 3)) | (RT >= 5.5) | ((ex >= 3.0) & (RT >= 3.5)) | ((vp >= 0.85) & (nb >= 3)))
    for j in kA:   # ei B:tä heti A:n vieressä
        mB &= ~(np.abs(t - t[j]) <= 0.4)
    kB = list(nms(t, RT, mB, 0.15))
    isB = np.zeros(n, bool)
    isB[kB] = True

    def cue(k, lev):
        a = A[k]
        prof = af["prof"][k]
        names = ["matala", "keski", "korkea"]
        dom = names[int(np.argmax(prof))]
        low = float(af["low"][k])
        tyyppi = ""
        if prof[0] >= 0.5 and (R[k, 0] >= 6 or R[k, 1] >= 6):
            tyyppi = "matala isku (patarumpu/vaski/basso -ehdokas)"
        elif R[k, 4] >= 15 and R[k, 3] >= 10:
            tyyppi = "terävä korkea isku (symbaali/triangeli -ehdokas)"
        elif nb[k] >= 4:
            tyyppi = "koko orkesterin isku"
        elif prof[2] >= 0.5:
            tyyppi = "korkea isku"
        return dict(t=round(float(t[k]), 3), voima01=round(float(np.clip(RT[k] / 12.0, 0, 1)), 3), jakso=jakso_of(c, t[k]),
                    kaista=dom, kaistaprofiili=dict(matala=round(float(prof[0]), 2), keski=round(float(prof[1]), 2), korkea=round(float(prof[2]), 2)),
                    nousu_db=round(float(RT[k]), 1), maxkaista_db=round(float(mx[k]), 1), kaistoja=int(nb[k]), ymparisto_ylitys_db=round(float(ex[k]), 1),
                    matala_osuus=round(low, 2), tyyppi=tyyppi, putki_laji=a["laji"], putki_voima01=a["voima01"], taso=lev)
    cA = [cue(k, "A") for k in kA]
    cB = [cue(k, "B") for k in kB]
    # C: loput selvät+muut -> vain tiheys (kpl/s, 1 s Gauss)
    isC = ~isA & ~isB
    dens = np.zeros(c.T)
    for k in np.where(isC & (RT >= 1.5))[0]:
        dens[idx(c, t[k])] += 1.0
    dens = ndi.gaussian_filter1d(dens, 50) * FPS
    c.accent_dens = dens
    c.accent_counts = dict(A=len(kA), B=len(kB), C=int(isC.sum()), C_RT15=int((isC & (RT >= 1.5)).sum()), yht=n)
    return cA, cB


# ---------------------------------------------------------------- 4. tempo
def own_tempogram(c, prior_w=0.3):
    """Oma ACF-tempogrammi (ikkuna 6 s, askel 1 s) log-mel-fluxista + Viterbi (jatkuvuus, oktaaviprioriteetti 60-130 bpm)."""
    f = c.flux2 - ndi.uniform_filter1d(c.flux2, 100)
    f = np.maximum(f, 0)
    N = int(c.dur) + 1
    W = 600
    grid = np.geomspace(50, 180, 72)
    lags = 6000.0 / grid
    E = np.zeros((N, len(grid)))
    for k in range(N):
        a = int(k * FPS - W // 2)
        seg = np.zeros(W)
        lo, hi = max(a, 0), min(a + W, c.T)
        if hi > lo:
            seg[lo - a:hi - a] = f[lo:hi]
        seg = seg - seg.mean() if seg.std() > 0 else seg
        if seg.std() < 1e-6:
            continue
        F_ = np.fft.rfft(seg * np.hanning(W), 2 * W)
        ac = np.fft.irfft(np.abs(F_) ** 2)[:W]
        ac = ac / (ac[0] + 1e-12)
        ac = ac / np.maximum((W - np.arange(W)) / W, 0.2)   # harhan korjaus
        e = np.interp(lags, np.arange(W), ac) + 0.5 * np.interp(2 * lags, np.arange(W), ac)
        E[k] = e
    Emax = E.max(1, keepdims=True) + 1e-9
    emis = E / Emax
    prior = -prior_w * (np.log2(grid / 95.0) / 0.45) ** 2 / 2
    lam = 0.06
    sc = np.zeros_like(emis)
    bp = np.zeros(emis.shape, int)
    sc[0] = emis[0] + prior
    gi = np.arange(len(grid))
    for k in range(1, N):
        cost = sc[k - 1][None, :] - lam * np.abs(gi[:, None] - gi[None, :])
        bp[k] = cost.argmax(1)
        sc[k] = emis[k] + prior + cost.max(1)
    path = np.zeros(N, int)
    path[-1] = sc[-1].argmax()
    for k in range(N - 1, 0, -1):
        path[k - 1] = bp[k, path[k]]
    bpm = grid[path]
    strength = emis[np.arange(N), path]
    # puuttuva (kvanttimaton) ruutu = hiljaisuus: vahvuus 0
    return dict(t=np.arange(N, dtype=float), bpm=bpm, vahvuus=strength, E=E)


def fold_beats(c, acf):
    ib = np.array(c.D["iskut"])
    ibi = np.diff(ib)
    tm = 0.5 * (ib[:-1] + ib[1:])
    raw = 60.0 / ibi
    ref = np.interp(tm, acf["t"], acf["bpm"])
    cand = raw[:, None] * 2.0 ** np.arange(-2, 3)[None, :]
    d = np.abs(np.log(cand / ref[:, None]))
    k = d.argmin(1)
    best = cand[np.arange(len(raw)), k]
    ok = d[np.arange(len(raw)), k] <= 0.15
    return tm, np.where(ok, best, np.nan), raw, ok, ref


def tempo_curve(c, acf):
    acf0 = own_tempogram(c, prior_w=0.0)
    tm, fb, raw, ok, ref = fold_beats(c, acf)
    N = len(acf["t"])
    bpm_b = np.full(N, np.nan)
    cv = np.full(N, np.nan)
    nb = np.zeros(N, int)
    for k in range(N):
        m = (np.abs(tm - k) <= 3.0) & ~np.isnan(fb)
        nb[k] = int(m.sum())
        if m.sum() >= 3:
            v = fb[m]
            bpm_b[k] = np.median(v)
            cv[k] = 1.4826 * np.median(np.abs(np.log(v) - np.median(np.log(v))))
    pip = np.interp(acf["t"], c.ch_t, c.ch("tempo"))
    pul = np.interp(acf["t"], c.ch_t, c.ch("pulssi"))
    lu = np.interp(acf["t"], c.ch_t, c.ch("tempo_luotettava"))
    ratio = bpm_b / acf["bpm"]
    grade = np.zeros(N, int)
    agree = np.abs(ratio - 1)
    g2 = (agree <= 0.05) & (np.abs(bpm_b / acf0["bpm"] - 1) <= 0.06) & (cv <= 0.08) & (acf["vahvuus"] >= 0.5) & (nb >= 4)
    g1 = (agree <= 0.09) & (cv <= 0.15) & (nb >= 3) & ~g2
    grade[g1] = 1
    grade[g2] = 2
    c.tempo = dict(t=acf["t"], acf=acf["bpm"], vahvuus=acf["vahvuus"], beats=bpm_b, cv=cv, nb=nb, putki=pip, pulssi=pul,
                   putki_luot=lu, grade=grade, tm=tm, fb=fb, raw=raw, ok=ok, acf0=acf0["bpm"],
                   suora_ibi_osuus=float((np.abs(np.log(raw / ref)) <= 0.08).mean()))
    return c.tempo


def tempo_events(c):
    """Accelerandot/ritardandot omasta kayrasta; putken listojen tarkistus; fermaatit; tempoton valit."""
    T_ = c.tempo
    t = T_["t"]
    b = T_["beats"].copy()
    g = T_["grade"]
    N = len(t)
    good = g >= 1
    # interpoloi <= 3 s aukot, muuten nan
    x = np.where(good, np.log(b), np.nan)
    ok = ~np.isnan(x)
    xi = np.interp(t, t[ok], x[ok]) if ok.sum() > 2 else np.zeros(N)
    # nan-alueet yli 3 s pidempiä: maskaa
    mask = np.ones(N, bool)
    lab, k = ndi.label(~ok)
    for q in range(1, k + 1):
        ii = np.where(lab == q)[0]
        if len(ii) > 3:
            mask[ii] = False
    xs = ndi.gaussian_filter1d(xi, 2.0)
    out = []
    # segmentit kunkin kelvollisen jakson sisällä
    lab, k = ndi.label(mask)
    for q in range(1, k + 1):
        ii = np.where(lab == q)[0]
        if len(ii) < 6:
            continue
        seg = xs[ii]
        ext = alt_extrema(seg, 0.025)
        for (i, ki), (j, kj) in zip(ext[:-1], ext[1:]):
            dur = j - i
            d = seg[j] - seg[i]
            if dur >= 4 and abs(np.expm1(d)) >= 0.04:
                a, bb = ii[i], ii[j]
                gm = g[a:bb + 1]
                share = float((gm >= 1).mean())
                share2 = float((gm == 2).mean())
                out.append(dict(alku=float(t[a]), loppu=float(t[bb]), bpm0=round(float(np.exp(seg[i])), 1), bpm1=round(float(np.exp(seg[j])), 1),
                                muutos_pct=round(float(np.expm1(d) * 100), 1), laji="accelerando" if d > 0 else "ritardando",
                                luotettava_osuus=round(share, 2), mitattu_osuus=round(share2, 2)))
    return out


def tempo_check_pipeline(c, own):
    """Putken kiihdytykset/hidastukset oman tempokayran valossa."""
    T_ = c.tempo
    res = {}
    for nm, sign in (("kiihdytykset", 1), ("hidastukset", -1)):
        L = c.D[nm]
        rows = []
        for e in L:
            a, b = e["alku"], e["loppu"]
            w = max(1.5, 0.25 * (b - a))
            ta = (T_["t"] >= a - 0.5) & (T_["t"] <= a + w) & (T_["grade"] >= 1)
            tb = (T_["t"] >= b - w) & (T_["t"] <= b + 0.5) & (T_["grade"] >= 1)
            if ta.sum() < 1 or tb.sum() < 1:
                rows.append(dict(e=e, tulos="ei_mitattavissa"))
                continue
            v0, v1 = np.median(T_["beats"][ta]), np.median(T_["beats"][tb])
            d = v1 / v0 - 1
            claimed = e["muutos_pct"] / 100.0
            ok = (np.sign(d) == sign) and abs(d) >= 0.5 * abs(claimed) * 0.5 and abs(d) >= 0.02
            rows.append(dict(e=e, oma_bpm0=round(float(v0), 1), oma_bpm1=round(float(v1), 1), oma_pct=round(float(d * 100), 1),
                             tulos="vahvistui" if ok else "ei_vahvistunut"))
        res[nm] = rows
    return res


def section_tempo(c):
    T_ = c.tempo
    rows = []
    for (jid, a, b, nm) in c.jak:
        m = (T_["t"] >= a) & (T_["t"] < b)
        g = T_["grade"][m]
        v = T_["beats"][m]
        vv = v[(g >= 1) & ~np.isnan(v)]
        n = int(m.sum())
        r = dict(jakso=jid, alku=a, loppu=b, mitattu_osuus=round(float((g == 2).mean()), 2), kelvollinen_osuus=round(float((g >= 1).mean()), 2))
        if len(vv) >= 3:
            r.update(bpm_mediaani=round(float(np.median(vv)), 1), bpm_p10=round(float(np.percentile(vv, 10)), 1),
                     bpm_p90=round(float(np.percentile(vv, 90)), 1))
            r["tasanne"] = bool(np.percentile(vv, 90) / np.percentile(vv, 10) <= 1.10)
        else:
            r.update(bpm_mediaani=None)
        va = T_["acf"][m]
        r["acf_mediaani"] = round(float(np.median(va)), 1)
        rows.append(r)
    return rows


def expo_recap(c):
    T_ = c.tempo
    t = T_["t"]
    a0, a1 = 29.6, 188.9
    r0, r1 = 437.8, 614.9
    out = dict(ekspositio=[a0, a1], kertaus=[r0, r1], kesto_ekspositio=round(a1 - a0, 1), kesto_kertaus=round(r1 - r0, 1),
               kestosuhde=round((r1 - r0) / (a1 - a0), 3))
    bars = np.array(c.D["tahdin_alut"])
    beats = np.array(c.D["iskut"])
    ne = int(((bars >= a0) & (bars < a1)).sum()); nr = int(((bars >= r0) & (bars < r1)).sum())
    be = int(((beats >= a0) & (beats < a1)).sum()); br = int(((beats >= r0) & (beats < r1)).sum())
    out.update(tahteja_ekspositio=ne, tahteja_kertaus=nr, iskuja_ekspositio=be, iskuja_kertaus=br)
    pairs = []
    for s in np.arange(a0, a1, 1.0):
        sr = r0 + (s - a0) * (r1 - r0) / (a1 - a0)
        ie, ir = int(round(s)), int(round(sr))
        if ie < len(t) and ir < len(t) and T_["grade"][ie] >= 1 and T_["grade"][ir] >= 1:
            pairs.append((s, T_["beats"][ie], T_["beats"][ir]))
    pairs = np.array(pairs)
    if len(pairs) >= 10:
        out["vertailtavia_sekunteja"] = int(len(pairs))
        out["bpm_suhde_kertaus_per_ekspositio_mediaani"] = round(float(np.median(pairs[:, 2] / pairs[:, 1])), 3)
        out["korrelaatio"] = round(float(np.corrcoef(pairs[:, 1], pairs[:, 2])[0, 1]), 2)
        thirds = []
        edges = np.linspace(a0, a1, 4)
        for i in range(3):
            m = (pairs[:, 0] >= edges[i]) & (pairs[:, 0] < edges[i + 1])
            if m.sum() >= 4:
                thirds.append(dict(ekspositio=[round(edges[i], 1), round(edges[i + 1], 1)], bpm_e=round(float(np.median(pairs[m, 1])), 1),
                                   bpm_r=round(float(np.median(pairs[m, 2])), 1), n=int(m.sum())))
        out["kolmannekset"] = thirds
    else:
        out["vertailtavia_sekunteja"] = int(len(pairs))
    return out


# ---------------------------------------------------------------- 5. tekstuuri
def am_index(env, fps=FPS, win_s=2.0, hop_s=0.5, f1=5.0, f2=14.0, rel=51):
    """Amplitudimodulaation indeksi verhosta. syvyys = RMS-modulaatio f1..f2 Hz (suhteessa 0,5 s keskiarvoon);
    jaksollisuus = spektrihuippu / naapurikaistojen (+-1,5..4 Hz) keskiarvo (kohina ~1-3, aito jaksollinen >>5).
    indeksi = min(syvyys/0,2,1) x clip((jaksollisuus-4)/8, 0, 1). Palauttaa (aika, indeksi, taajuus, syvyys, jaksollisuus)."""
    e = env / (ndi.uniform_filter1d(env, rel) + 1e-12) - 1.0
    W = int(win_s * fps)
    H = int(hop_s * fps)
    hw = np.hanning(W)
    NZ = W * 4
    f = np.fft.rfftfreq(NZ, 1.0 / fps)
    band = (f >= f1) & (f <= f2)
    ts, idxs, frq, dep, per = [], [], [], [], []
    for a in range(0, len(e) - W, H):
        seg = e[a:a + W] * hw
        S = np.abs(np.fft.rfft(seg, NZ)) ** 2 / (hw ** 2).sum()
        k = np.where(band)[0][np.argmax(S[band])]
        fp = f[k]
        nb_ = ((f >= fp - 4.0) & (f <= fp - 1.5)) | ((f >= fp + 1.5) & (f <= fp + 4.0))
        nb_ &= (f >= 1.0) & (f <= 28.0)
        peakiness = S[k] / (S[nb_].mean() + 1e-12)
        depth = np.sqrt(2.0 * S[band].sum() * (f[1] - f[0]))
        ts.append((a + W / 2) / fps)
        dep.append(depth)
        per.append(peakiness)
        frq.append(fp)
        idxs.append(min(depth / 0.2, 1.0) * float(np.clip((peakiness - 4.0) / 8.0, 0, 1)))
    return np.array(ts), np.array(idxs), np.array(frq), np.array(dep), np.array(per)


def am_validation():
    """Syntettinen kontrolli: 500-4000 Hz kohina; toinen puoli moduloitu 9 Hz, syvyys 0,5; kolmas puoli moduloimaton."""
    rng = np.random.default_rng(SEED + 7)
    n = SR * 30
    x = rng.standard_normal(n)
    sos = ss.butter(4, [500, 4000], btype="band", fs=SR, output="sos")
    x = ss.sosfilt(sos, x)
    tt = np.arange(n) / SR
    mod = np.where((tt >= 10) & (tt < 20), 1 + 0.5 * np.sin(2 * np.pi * 9 * tt), 1.0)
    y = (x * mod).astype(np.float32)
    ypad = np.pad(y, (NF // 2, NF // 2), mode="reflect")
    T = n // HOP
    win = np.hanning(NF + 1)[:-1]
    f = np.fft.rfftfreq(NF, 1 / SR)
    m = (f >= 500) & (f < 6000)
    env = np.zeros(T)
    for s in range(0, T, 3000):
        e_ = min(T, s + 3000)
        ii = np.arange(s, e_)[:, None] * HOP + np.arange(NF)[None, :]
        S = np.abs(np.fft.rfft(ypad[ii] * win, axis=1)) ** 2
        env[s:e_] = np.sqrt(S[:, m].sum(1))
    ts, ix, fr, dp, pr = am_index(env)
    a = ix[(ts > 11) & (ts < 19)]
    b = ix[(ts < 9) | (ts > 21)]
    return dict(indeksi_moduloitu_mediaani=round(float(np.median(a)), 2), indeksi_vakaa_mediaani=round(float(np.median(b)), 2),
                taajuus_moduloitu_Hz=round(float(np.median(fr[(ts > 11) & (ts < 19)])), 1))


def step_events(c, ser, th=8.0, pre=(-2.0, -0.5), post=(0.5, 2.5), dist=3.0):
    """Askeleet sarjassa (dB, 100 fps): |keskiarvo(post) - keskiarvo(pre)| >= th ja taso pysyy (post-minimi/-maksimi)."""
    n = len(ser)
    cs = np.concatenate([[0], np.cumsum(ser)])

    def mean(a, b):
        a = np.clip(a, 0, n - 1)
        b = np.clip(b, 1, n)
        return (cs[b] - cs[a]) / np.maximum(b - a, 1)
    ii = np.arange(n)
    pa = mean(ii + int(pre[0] * FPS), ii + int(pre[1] * FPS))
    po = mean(ii + int(post[0] * FPS), ii + int(post[1] * FPS))
    D = po - pa
    out = []
    for sign, nm in ((1, "sisaan"), (-1, "pois")):
        pk, _ = ss.find_peaks(sign * D, height=th, distance=int(dist * FPS))
        for i in pk:
            # tarkka hetki: suurin muutosnopeus +-1 s (0,3 s tasoitus)
            sm = ndi.uniform_filter1d(ser, 30)
            a = max(i - 100, 3)
            b = min(i + 100, n - 4)
            g = sign * (sm[a + 3:b + 3] - sm[a - 3:b - 3])
            t = (a + int(np.argmax(g))) / FPS
            out.append(dict(t=round(t, 2), suunta=nm, muutos_db=round(float(D[i]), 1), db0=round(float(pa[i]), 1), db1=round(float(po[i]), 1)))
    return sorted(out, key=lambda e: e["t"])


def texture(c, af_all):
    res = {}
    Ps = ndi.uniform_filter1d(c.Pc, 30, axis=1)
    low = db10(Ps[0])
    mid = db10(Ps[1] + Ps[2])
    high = db10(Ps[3] + Ps[4])
    tot = db10(Ps.sum(0))
    # normalisoitu taso (0..1) piirtoon
    def n01(x):
        lo, hi = np.percentile(x, [5, 99.5])
        return np.clip((x - lo) / (hi - lo), 0, 1)
    c.tx = dict(low=n01(low), high=n01(high), mid=n01(mid))
    res["matala_askeleet"] = step_events(c, low, 8.0)
    res["korkea_askeleet"] = step_events(c, high, 8.0)
    tot_steps = step_events(c, tot, 6.0)
    for L_, nm in ((res["matala_askeleet"], "matala"), (res["korkea_askeleet"], "korkea")):
        for e in L_:
            # onko koko orkesteri samaan suuntaan >= 5 dB (silloin ei erityisesti rekisteri)
            near = [x for x in tot_steps if abs(x["t"] - e["t"]) <= 1.5 and x["suunta"] == e["suunta"]]
            e["koko_orkesteri_muutos_db"] = round(max([abs(x["muutos_db"]) for x in near], default=0.0), 1)
            e["spesifi"] = bool(abs(e["muutos_db"]) - e["koko_orkesteri_muutos_db"] >= 3.0)
    # matala- ja korkea-rekisterin jaksot (hystereesi) -> sisään/pois-rajat
    def presence(ser, nm):
        ll_ = ndi.uniform_filter1d(ser, 70)
        q10, q99 = np.percentile(ser, [10, 99])
        thr_on_ = q10 + 0.35 * (q99 - q10)
        thr_off_ = thr_on_ - 2.5
        on_ = np.zeros(c.T, bool)
        st = False
        for i in range(c.T):
            if not st and ll_[i] >= thr_on_:
                st = True
            elif st and ll_[i] < thr_off_:
                st = False
            on_[i] = st
        on_ = ndi.binary_closing(on_, np.ones(100, bool))
        on_ = ndi.binary_opening(on_, np.ones(150, bool))
        lab_, k_ = ndi.label(on_)
        sg = [(int(np.where(lab_ == q)[0][0]), int(np.where(lab_ == q)[0][-1])) for q in range(1, k_ + 1)]
        rj = []
        for a_, b_ in sg:
            if a_ > 30:
                d0 = float(ser[max(a_ - 150, 0):max(a_ - 30, 1)].mean()); d1 = float(ser[a_ + 30:a_ + 150].mean())
                rj.append(dict(laji=nm + "_sisaan", t=round(a_ / FPS, 2), db0=round(d0, 1), db1=round(d1, 1), muutos_db=round(d1 - d0, 1)))
            if b_ < c.T - 30:
                d0 = float(ser[max(b_ - 150, 0):max(b_ - 30, 1)].mean()); d1 = float(ser[b_ + 30:b_ + 150].mean())
                rj.append(dict(laji=nm + "_pois", t=round((b_ + 1) / FPS, 2), db0=round(d0, 1), db1=round(d1, 1), muutos_db=round(d1 - d0, 1)))
        return sg, ll_, thr_on_, thr_off_, rj
    segs, ll, thr_on, thr_off, res["matala_rajat"] = presence(low, "matala")
    res["matala_jaksot"] = [dict(alku=round(a / FPS, 2), loppu=round((b + 1) / FPS, 2)) for a, b in segs]
    res["matala_kynnys_db"] = [round(float(thr_on), 1), round(float(thr_off), 1)]
    hsegs, _, hon, hoff, res["korkea_rajat"] = presence(high, "korkea")
    res["korkea_jaksot"] = [dict(alku=round(a / FPS, 2), loppu=round((b + 1) / FPS, 2)) for a, b in hsegs]
    res["korkea_kynnys_db"] = [round(float(hon), 1), round(float(hoff), 1)]
    # matalan verhon AM (pärinä)
    lowE = features()["lowE"].astype(float)
    ts, ix, fr, dp, pr = am_index(lowE, win_s=1.5, hop_s=0.5, f1=6.0, f2=18.0)
    # alle 150 Hz verho: 20 ms tasoitus riittää
    c.tx["low_am_t"], c.tx["low_am"], c.tx["low_am_f"], c.tx["low_am_depth"] = ts, ix, fr, dp
    res["parina_ehdokkaat"] = []
    res["urkupiste_ehdokkaat"] = []
    for a, b in segs:
        m = (ts >= a / FPS) & (ts <= b / FPS)
        if m.sum() == 0:
            continue
        lvl = ll[a:b + 1]
        # pärinä: >= 3 peräkkäistä ikkunaa (1,5 s) AM-indeksi >= 0,3
        hit = (ix[m] >= 0.3)
        lab2, k2 = ndi.label(hit)
        for q in range(1, k2 + 1):
            jj = np.where(lab2 == q)[0]
            if len(jj) >= 3:
                tt0 = ts[m][jj[0]] - 0.75
                tt1 = ts[m][jj[-1]] + 0.75
                res["parina_ehdokkaat"].append(dict(alku=round(max(tt0, a / FPS), 2), loppu=round(min(tt1, (b + 1) / FPS), 2),
                                                    am_indeksi=round(float(ix[m][jj].mean()), 2), taajuus_hz=round(float(np.median(fr[m][jj])), 1),
                                                    taso_db=round(float(lvl.mean()), 1)))
        # urkupiste: >= 6 s, matalan taso vakaa (<= 4 dB) ja AM pieni
        if (b - a) / FPS >= 6.0 and (lvl.max() - lvl.min()) <= 4.0 and np.median(ix[m]) < 0.2:
            res["urkupiste_ehdokkaat"].append(dict(alku=round(a / FPS, 2), loppu=round((b + 1) / FPS, 2), vaihtelu_db=round(float(lvl.max() - lvl.min()), 1),
                                                   taso_db=round(float(lvl.mean()), 1), am_mediaani=round(float(np.median(ix[m])), 2)))
    # keskikaistan tremolo / ostinato
    env = np.sqrt(c.Pc[2] + c.Pc[3])
    ts, ix, fr, dp, pr = am_index(env, win_s=2.0, hop_s=0.5, f1=5.0, f2=14.0)
    c.tx["trem_t"], c.tx["trem"], c.tx["trem_f"] = ts, ix, fr
    pip = np.interp(ts, c.ch_t, c.ch("tremolo"))
    res["tremolo_vertailu_putken_kanavaan_r"] = round(float(np.corrcoef(ix, pip)[0, 1]), 2)
    hit = ix >= 0.35
    lab, k = ndi.label(ndi.binary_closing(hit, np.ones(3, bool)))
    res["tremolo_ehdokkaat"] = []
    for q in range(1, k + 1):
        jj = np.where(lab == q)[0]
        if len(jj) >= 4:    # >= ~3 s
            f_ = fr[jj]
            stab = float(np.std(f_) / np.mean(f_))
            res["tremolo_ehdokkaat"].append(dict(alku=round(float(ts[jj[0]] - 1.0), 2), loppu=round(float(ts[jj[-1]] + 1.0), 2),
                                                 indeksi=round(float(ix[jj].mean()), 2), taajuus_hz=round(float(np.median(f_)), 1),
                                                 taajuus_vakaus=round(stab, 2), jaksollisuus=round(float(np.median(pr[jj])), 1)))
    res["am_validointi"] = am_validation()

    # pizzicato-ehdokkaat: kaikista putken iskuista oman mittauksen mukaan
    t = c.tA
    Pm = db10(c.Pc[1] + c.Pc[2] + c.Pc[3])
    csm = np.concatenate([[0], np.cumsum(c.Pc[1] + c.Pc[2] + c.Pc[3])])
    pm8 = sw_max(Pm, 9)
    n = len(t)
    pizz = []
    for k in range(n):
        i = idx(c, t[k])
        if i < 60 or i + 45 >= c.T:
            continue
        pre = db10((csm[i - 10] - csm[i - 35]) / 25)
        pk = pm8[i]
        rise = pk - pre
        if rise < 5.0:
            continue
        j = int(np.argmax(Pm[i:i + 9])) + i
        dec = Pm[j] - Pm[j + 25:j + 41].mean() if j + 41 < c.T else 0
        bg = float(x01(c, c.L1[max(i - 50, 0)]))
        if dec >= 6.0 and bg <= 0.6:
            pizz.append(dict(k=k, t=float(t[k]), rise=float(rise), dec=float(dec), bg=bg, nb=int(af_all["nb"][k])))
    # NMS 0,12 s
    pizz.sort(key=lambda e: -e["rise"])
    keep = []
    for e in pizz:
        if all(abs(e["t"] - q["t"]) > 0.12 for q in keep):
            keep.append(e)
    keep.sort(key=lambda e: e["t"])
    # ryhmät: >= 4 osumaa 3 s sisällä
    for i, e in enumerate(keep):
        near = sum(1 for q in keep if abs(q["t"] - e["t"]) <= 1.5)
        e["ryhma_n"] = near
    res["pizz_ehdokkaat"] = keep
    # symbaali/triangeli-ehdokkaat
    R = af_all["R"]
    P34 = db10(c.Pc[3] + c.Pc[4])
    cs34 = np.concatenate([[0], np.cumsum(c.Pc[3] + c.Pc[4])])
    cym = []
    for k in range(n):
        if not (R[k, 4] >= 8 and R[k, 3] >= 6 and (R[k, 4] - R[k, 0]) >= 3):
            continue
        i = idx(c, t[k])
        if i < 60 or i + 320 >= c.T:
            continue
        pre = db10((cs34[i - 10] - cs34[i - 35]) / 25)
        j = i
        ring = 0.0
        for q in range(i + 8, min(i + 320, c.T)):
            if P34[q] < pre + 3:
                ring = (q - i) / FPS
                break
        else:
            ring = 3.0
        cym.append(dict(k=k, t=float(t[k]), r4=float(R[k, 4]), r3=float(R[k, 3]), r0=float(R[k, 0]), ring=ring, nb=int(af_all["nb"][k])))
    cym.sort(key=lambda e: -e["r4"])
    kc = []
    for e in cym:
        if all(abs(e["t"] - q["t"]) > 0.4 for q in kc):
            kc.append(e)
    kc.sort(key=lambda e: e["t"])
    res["korkea_isku_ehdokkaat"] = kc
    return res


# ---------------------------------------------------------------- 6. cue-luettelo
LAJIT = collections.OrderedDict([
    ("aksentti_A", ("Rakenteellinen isku (>=4 kaistaa nousee >=3 dB) JOKO kokonaisnousu >=7,5 dB ja >=3 dB yli ympäristön (+-2,5 s p75), TAI jokin kaista >=20 dB (esim. symbaali), TAI putken voima >=0,95 + nousu >=3 dB; sekä tutti-alut (subito_f). "
                    "Soitinta ei voi päätellä; 'tyyppi' kertoo vain kaistaprofiilin.", "mitattu (isku ja sen voima); soitin ei erotettavissa")),
    ("aksentti_B", ("Selvä fraasin aksentti: putken 'selva' + oma nousu >=4 dB (>=3 kaistaa) tai >=5,5 dB tai >=3 dB yli ympäristön.", "mitattu/todennäköinen")),
    ("cresc_kaari", ("Suuri crescendo-kaari >=15 s (tasoitettu äänekkyys, prominenssi 3 dB, muutos >=5 dB).", "mitattu")),
    ("dim_kaari", ("Suuri diminuendo-kaari >=15 s.", "mitattu")),
    ("cresc_aalto", ("Pieni crescendo-aalto 1,5-15 s, muutos >=3 dB.", "mitattu (>=5 dB) / todennäköinen")),
    ("dim_aalto", ("Pieni diminuendo-aalto 1,5-15 s, muutos >=3 dB.", "mitattu (>=5 dB) / todennäköinen")),
    ("subito_f", ("Äkillinen nousu >=8 dB alle 0,5 s:ssa (taso pysyy).", "mitattu")),
    ("subito_p", ("Äkillinen pudotus >=8 dB alle 0,5 s:ssa (edeltävä taso pysyi).", "mitattu")),
    ("tasanne_ff", ("Tasanne (>=5 s, vaihtelu <=4 dB), taso ff-luokka (normalisoitu >=0,85).", "mitattu")),
    ("tasanne_pp", ("Tasanne, taso p/pp (normalisoitu <0,40).", "mitattu")),
    ("tasanne", ("Tasanne, keskitason (mp/mf/f).", "mitattu")),
    ("tauko", ("Suhteellinen tauko: 60 ms taso >=18 dB alle edeltävän 2 s mediaanin, >=0,25 s.", "mitattu")),
    ("hiljaisuus", ("Lähes täysi hiljaisuus (taso lähellä äänitteen minimiä), >=0,25 s.", "mitattu")),
    ("pudotus", ("Putken 'pudotukset' (6 kpl), tarkistettu omasta äänekkyydestä (6/6).", "mitattu")),
    ("fermaatti", ("Putken 'fermaatit', jotka oma tarkistus vahvisti (kesto >=0,8 s, ei uutta alkua).", "mitattu (pitkä pito/pysähdys; fermaatti-merkintää ei voi erottaa rubatosta)")),
    ("accelerando", ("Tempon nousu >=4 % >=4 s oman tempokäyrän mukaan (beat_this-iskut + oma ACF-tempogrammi).", "todennäköinen/ehdokas (ks. tempo_epavarma)")),
    ("ritardando", ("Tempon lasku >=4 % >=4 s.", "todennäköinen/ehdokas")),
    ("tempo_epavarma", ("Väli, jolla tempoa ei voi mitata luotettavasti (iskut ja oma ACF eivät täsmää).", "mitattu (epävarmuus)")),
    ("sisaantulo", ("Putken 'sisaantulot' (kaista tulee hiljaisuudesta), oma tarkistus >=6 dB.", "mitattu")),
    ("matala_sisaan", ("Matala rekisteri (20-150 Hz) tulee sisään (hystereesikynnys); soitinta ei voi päätellä.", "mitattu (kaistaenergia)")),
    ("matala_pois", ("Matala rekisteri poistuu.", "mitattu (kaistaenergia)")),
    ("matala_askel", ("Matalan kaistan äkillinen muutos >=8 dB (1,5 s vs 2 s); 'spesifi' = enemmän kuin koko orkesterin muutos.", "mitattu")),
    ("korkea_sisaan", ("Korkea rekisteri (2 kHz+) tulee sisään (hystereesikynnys).", "mitattu (kaistaenergia)")),
    ("korkea_pois", ("Korkea rekisteri poistuu.", "mitattu (kaistaenergia)")),
    ("korkea_askel", ("2 kHz+ -kaistan äkillinen muutos >=8 dB; huilut/viulujen yläääni/symbaalit eivät erotu.", "mitattu (kaista); soitin ehdokas")),
    ("parina_ehdokas", ("Matalan kaistan jatkuva energia + 6-18 Hz amplitudimodulaatio (patarumpupärinä / basson tremolo -ehdokas).", "ehdokas")),
    ("urkupiste_ehdokas", ("Pitkä (>=6 s) vakaa matala energia ilman modulaatiota (urkupiste / pitkä bassosävel -ehdokas).", "ehdokas")),
    ("korkea_isku_ehdokas", ("Lyhyt laajakaistainen korkea isku, jossa 6-20 kHz nousee >=8 dB ja enemmän kuin matala (symbaali/triangeli -ehdokas).", "ehdokas")),
    ("pizz_ehdokas", ("Lyhyt isku keskikaistalla (>=5 dB), >=6 dB vaimeneminen 0,25-0,4 s:ssa, hiljainen tausta (pizz/harppu -ehdokas).", "ehdokas")),
    ("tremolo_ehdokas", ("Keskikaistan (0,5-6 kHz) jaksollinen 5-14 Hz amplitudimodulaatio (tremolo/ostinato/trilli -ehdokas); oma mittari validoitu synteettisellä kohinalla.", "todennäköinen/ehdokas")),
    ("pintarytmi_tiheys", ("Jakso, jossa C-tason pintarytmin (heikot aksentit) tiheys on suuri (>= p75, >=3 s).", "ehdokas")),
    # --- uudet lajit (7.12.2026, cue-aukkojen täyttö): oma numerointi, vanhat id:t ja ajat ennallaan; luettelossa vanhojen PERÄSSÄ
    ("fraasi_alku", ("Melodialinjan fraasin alku (teemat_kullervo1.json fraasit: melodia.f32 + taso/pitkä sävel -rajat); voima01 = fraasin luotettavuus. Pistemäinen.", "todennäköinen (luotettavuus >=0,3) / ehdokas")),
    ("harmonia_vaihto", ("Sävelkorkeuden/harmonian vaihdos: kroma-uutuus (1 s ennen vs 1 s jälkeen, kosinietäisyys, tasoitettu 0,4 s), huippu >= p80 ja >= 0,10, väli >= 1,5 s. Pistemäinen; ei erota sointua.", "mitattu (kromamuutos); sointu ei nimetty")),
    ("taso_askel", ("Tason askel: 1 s keskiarvo jälkeen vs ennen >= 2,5 dB (huippu, väli >= 1,5 s); suunta merkitty. Pienempi kuin subito (8 dB).", "mitattu")),
    ("melodia_huippu", ("Fraasin melodian korkein sävel (teemat_kullervo1.json fraasit: huippu_aika, huippu_midi); voima01 = korkeus (C3..C6 -> 0..1). Pistemäinen.", "todennäköinen (luotettavuus >=0,3) / ehdokas")),
])


def uudet_cuet(c):
    """Uudet pistemäiset cuet (fraasi_alku, harmonia_vaihto, taso_askel, melodia_huippu). Palauttaa listan, jonka build_cues liittää
    vanhojen PERÄÄN omalla numeroinnillaan (vanhat id:t ja ajat eivät muutu)."""
    out = []

    def mk(laji, t, voima, varmuus, peruste, **extra):
        e = collections.OrderedDict(laji=laji, t=round(float(t), 3), voima01=round(float(np.clip(voima, 0, 1)), 3), jakso=jakso_of(c, float(t)),
                                    kaista="kaikki", varmuus=varmuus, peruste=peruste)
        e.update(extra)
        out.append(e)
    # --- harmonia_vaihto: kroma-uutuus
    import librosa
    kc = os.path.join(OUT, "cuet2_kroma_cache.npz")
    if os.path.exists(kc):
        z = np.load(kc)
        ch, sr, hop = z["chroma"], float(z["sr"]), int(z["hop"])
    else:
        y = librosa.load(os.path.join(B, "soundtrack.wav"), sr=22050, mono=True)[0]
        tu = float(librosa.estimate_tuning(y=y, sr=22050))
        hop, sr = 512, 22050.0
        ch = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=hop, tuning=tu, n_octaves=6, fmin=librosa.note_to_hz("C1"))
        np.savez_compressed(kc, chroma=ch, sr=sr, hop=hop)
    fs = sr / hop
    X = ndi.uniform_filter1d(ch.astype(float), max(int(0.4 * fs), 1), axis=1)
    X = X / (np.linalg.norm(X, axis=0, keepdims=True) + 1e-9)
    w = int(round(1.0 * fs)); n = X.shape[1]
    cs = np.concatenate([np.zeros((12, 1)), np.cumsum(X, 1)], 1)
    nov = np.zeros(n)
    for i in range(w, n - w):
        a = (cs[:, i] - cs[:, i - w]) / w; b = (cs[:, i + w] - cs[:, i]) / w
        nov[i] = 1 - float(a @ b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
    thr = max(float(np.percentile(nov[w:n - w], 80)), 0.10)
    pk, pr = ss.find_peaks(nov, height=thr, distance=int(1.5 * fs), prominence=0.03)
    thr_hi = float(np.percentile(nov[w:n - w], 95))
    for i in pk:
        t = i / fs
        if c.L1[idx(c, t)] < c.Lp1 + 3:      # lähes hiljaisuus: kroma ei kerro mitään
            continue
        v = "mitattu" if nov[i] >= thr_hi else "todennäköinen"
        mk("harmonia_vaihto", t, nov[i] / max(thr_hi * 1.5, 1e-9), v, "kroma-uutuus %.3f (kynnys %.3f, p95 %.3f): sävelkorkeus/harmonia vaihtuu" % (nov[i], thr, thr_hi), kroma_uutuus=round(float(nov[i]), 4))
    # --- taso_askel: 1 s keskiarvo jälkeen vs ennen
    W = 100
    cp = np.concatenate([[0.0], np.cumsum(c.Lp)])
    d = np.zeros(c.T)
    for i in range(W, c.T - W):
        d[i] = db10((cp[i + W] - cp[i]) / W) - db10((cp[i] - cp[i - W]) / W)
    pk, _ = ss.find_peaks(np.abs(d), height=2.5, distance=int(1.5 * FPS))
    for i in pk:
        v = "mitattu" if abs(d[i]) >= 4 else "todennäköinen"
        mk("taso_askel", i / FPS, abs(d[i]) / 8.0, v, "taso 1 s ennen -> 1 s jälkeen %+.1f dB (%s)" % (d[i], "nousu" if d[i] > 0 else "lasku"), muutos_db=round(float(d[i]), 2))
    # --- fraasi_alku + melodia_huippu: melodialinjan fraasit (teemat.py -> teemat_kullervo1.json)
    TJ = json.load(open(os.path.join(AN, "teemat_kullervo1.json"), encoding="utf-8"))
    for f in TJ["fraasit"]:
        luot = float(f.get("luotettavuus") or 0)
        v = "todennäköinen" if luot >= 0.3 else "ehdokas"
        if f["alku"] > 0.5:
            mk("fraasi_alku", f["alku"], luot, v, "fraasi %s alkaa (%s -> %s, %.1f s, raja %s); luotettavuus %.2f" % (f["id"], f.get("alkusavel"), f.get("loppusavel"), f["kesto"], f.get("raja_alussa"), luot),
               fraasi=f["id"], alkusavel=f.get("alkusavel"), luotettavuus=luot)
        if f.get("huippu_aika") is not None and f.get("huippu_midi") is not None:
            mk("melodia_huippu", f["huippu_aika"], (float(f["huippu_midi"]) - 48.0) / 36.0, v, "fraasin %s korkein sävel %s (midi %.0f); luotettavuus %.2f" % (f["id"], f.get("huippu_savel"), f["huippu_midi"], luot),
               fraasi=f["id"], savel=f.get("huippu_savel"), luotettavuus=luot)
    out.sort(key=lambda e: (e["t"], e["laji"]))
    cnt = collections.Counter()
    res = []
    for e in out:
        cnt[e["laji"]] += 1
        d_ = collections.OrderedDict(id="%s_%03d" % (e["laji"], cnt[e["laji"]]))
        d_.update(e)
        res.append(d_)
    return res


def build_cues(c, parts):
    cues = []

    def add(laji, t=None, alku=None, loppu=None, voima=0.0, kaista="kaikki", varmuus="mitattu", peruste="", **extra):
        e = dict(laji=laji)
        if t is not None:
            e["t"] = round(float(t), 3)
            ref = float(t)
        else:
            e["alku"] = round(float(alku), 2)
            e["loppu"] = round(float(loppu), 2)
            ref = float(alku)
        e["voima01"] = round(float(np.clip(voima, 0, 1)), 3)
        e["jakso"] = jakso_of(c, ref)
        e["kaista"] = kaista
        e["varmuus"] = varmuus
        e["peruste"] = peruste
        e.update(extra)
        cues.append(e)

    # aksentit
    for a in parts["A"]:
        v = "mitattu" if (a["nousu_db"] >= 8 or a["maxkaista_db"] >= 20) else "todennäköinen"
        add("aksentti_A", t=a["t"], voima=a["voima01"], kaista=a["kaista"], varmuus=v,
            peruste="kokonaisnousu %.1f dB, voimakkain kaista +%.0f dB, %d kaistaa, +%.1f dB yli ympäristön, matalan osuus %.0f %%; %s" % (a["nousu_db"], a["maxkaista_db"], a["kaistoja"], a["ymparisto_ylitys_db"], 100 * a["matala_osuus"], a["tyyppi"] or "koko orkesterin isku"),
            kaistaprofiili=a["kaistaprofiili"], nousu_db=a["nousu_db"], kaistoja=a["kaistoja"], tyyppi=a["tyyppi"], putki_laji=a["putki_laji"])
    for a in parts["B"]:
        v = "mitattu" if a["nousu_db"] >= 6 else "todennäköinen"
        add("aksentti_B", t=a["t"], voima=a["voima01"], kaista=a["kaista"], varmuus=v,
            peruste="nousu %.1f dB, %d kaistaa, +%.1f dB yli ympäristön" % (a["nousu_db"], a["kaistoja"], a["ymparisto_ylitys_db"]),
            kaistaprofiili=a["kaistaprofiili"], nousu_db=a["nousu_db"], kaistoja=a["kaistoja"], tyyppi=a["tyyppi"], putki_laji=a["putki_laji"])
    # dynamiikka
    for e in parts["dyn"]:
        arc = e["luokka"] == "kaari"
        laji = ("cresc_" if e["suunta"] == "cresc" else "dim_") + ("kaari" if arc else "aalto")
        v = "mitattu" if (arc or abs(e["muutos_db"]) >= 5) else "todennäköinen"
        extra = dict(taso0=e["taso0"], taso1=e["taso1"], db0=e["db0"], db1=e["db1"], muutos_db=e["muutos_db"],
                     jyrkkyys_db_s=e["jyrkkyys_db_s"], merkki0=merkki(e["taso0"]), merkki1=merkki(e["taso1"]))
        if not arc:
            extra["kaari"] = e.get("kaari")
        add(laji, alku=e["alku"], loppu=e["loppu"], voima=abs(e["muutos_db"]) / 30.0, varmuus=v,
            peruste="%s %.1f s: %.1f -> %.1f dB (%+.1f dB, %+.2f dB/s), taso %.2f -> %.2f" % (laji, e["kesto"], e["db0"], e["db1"], e["muutos_db"], e["jyrkkyys_db_s"], e["taso0"], e["taso1"]), **extra)
    for e in parts["subito"]:
        add(e["laji"], t=e["t"], voima=abs(e["muutos_db"]) / 30.0, varmuus="mitattu",
            peruste="%+.1f dB alle 0,5 s: taso %.2f -> %.2f" % (e["muutos_db"], e["taso0"], e["taso1"]),
            taso0=e["taso0"], taso1=e["taso1"], muutos_db=e["muutos_db"])
    for e in parts["plateaus"]:
        laji = "tasanne_ff" if e["merkki"] == "ff" else "tasanne_pp" if e["merkki"] in ("pp", "p") else "tasanne"
        add(laji, alku=e["alku"], loppu=e["loppu"], voima=e["taso"], varmuus="mitattu",
            peruste="taso %.1f dB (normalisoitu %.2f, ~%s), vaihtelu %.1f dB, %.1f s" % (e["db"], e["taso"], e["merkki"], e["vaihtelu_db"], e["loppu"] - e["alku"]),
            taso=e["taso"], merkki=e["merkki"], db=e["db"])
    for e in parts["pauses"]:
        add(e["laji"], alku=e["alku"], loppu=e["loppu"], voima=e["pituus_s"] / 3.0, varmuus="mitattu",
            peruste="pituus %.2f s, taso %.1f dB (edeltävä %.1f dB)" % (e["pituus_s"], e["db"], e["edeltava_db"]), pituus_s=e["pituus_s"])
    # putken luettelot (vahvistetut)
    for e in parts["pudotukset_ok"]:
        add("pudotus", t=e["t"], voima=e["pudotus_db"] / 30.0, varmuus="mitattu",
            peruste="putken pudotus %.1f dB (%.2f -> %.2f); oma tarkistus vahvisti" % (e["pudotus_db"], e["taso0"], e["taso1"]), taso0=e["taso0"], taso1=e["taso1"])
    for e in parts["fermaatit_ok"]:
        add("fermaatti", alku=e["alku"], loppu=e["loppu"], voima=e["kesto"] / 4.0, varmuus="mitattu",
            peruste="kesto %.2f s, suhde %.2f, %s; ei uutta alkua sisällä" % (e["kesto"], e["suhde"], "soi (pito)" if e["soi"] else "ei soi (tauko)"), kesto=e["kesto"], soi=bool(e["soi"]))
    for e in parts["sisaantulot_ok"]:
        add("sisaantulo", t=e["t"], voima=min(e["hiljaa_s"] / 20.0, 1.0), kaista=e["kaista"], varmuus="mitattu",
            peruste="kaista %s tulee sisään %.1f s hiljaisuuden jälkeen, taso %.1f dB" % (e["kaista"], e["hiljaa_s"], e["taso_db"]))
    # tempo
    for e in parts["tempo_ev"]:
        if e["mitattu_osuus"] >= 0.7 and abs(e["muutos_pct"]) >= 8:
            v = "mitattu"
        elif e["luotettava_osuus"] >= 0.7:
            v = "todennäköinen"
        else:
            v = "ehdokas"
        add(e["laji"], alku=e["alku"], loppu=e["loppu"], voima=abs(e["muutos_pct"]) / 15.0, varmuus=v,
            peruste="%s %.0f -> %.0f bpm (%+.1f %%), luotettava %.0f %%, mitattu %.0f %% sekunneista%s" % (e["laji"], e["bpm0"], e["bpm1"], e["muutos_pct"], 100 * e["luotettava_osuus"], 100 * e["mitattu_osuus"],
                                                                                                       "; putken vastine: " + e["putken_vastine"] if e.get("putken_vastine") else "; putki ei listaa"),
            bpm0=e["bpm0"], bpm1=e["bpm1"], muutos_pct=e["muutos_pct"])
    for e in parts["tempo_pipe_extra"]:
        add(e["laji"], alku=e["alku"], loppu=e["loppu"], voima=abs(e["muutos_pct"]) / 15.0, varmuus=e.get("varm", "ehdokas"),
            peruste="vain putken lista (%.0f -> %.0f bpm, %+.1f %%); oma tempokäyrä: %s" % (e["bpm0"], e["bpm1"], e["muutos_pct"], e["tulos"]),
            bpm0=e["bpm0"], bpm1=e["bpm1"], muutos_pct=e["muutos_pct"])
    for e in parts["tempo_gaps"]:
        add("tempo_epavarma", alku=e[0], loppu=e[1], voima=0.0, varmuus="mitattu", peruste="iskut/ACF eivät täsmää (>=6 s), tempo ei mitattavissa")
    # tekstuuri
    for e in parts["tx"]["matala_rajat"]:
        add(e["laji"], t=e["t"], voima=min(abs(e["muutos_db"]) / 20.0, 1.0), kaista="matala", varmuus="mitattu",
            peruste="matala-kaista %s kynnyksen yli (%.1f / %.1f dB); taso 1 s ennen -> jälkeen %.1f -> %.1f dB (%+.1f dB)" % ("nousee" if "sisaan" in e["laji"] else "laskee", *parts["tx"]["matala_kynnys_db"], e["db0"], e["db1"], e["muutos_db"]),
            muutos_db=e["muutos_db"])
    for e in parts["tx"]["matala_askeleet"]:
        add("matala_askel", t=e["t"], voima=min(abs(e["muutos_db"]) / 20.0, 1.0), kaista="matala", varmuus="mitattu",
            peruste="matala %+.1f dB (%.1f -> %.1f), koko orkesteri %.1f dB samaan suuntaan, %s" % (e["muutos_db"], e["db0"], e["db1"], e["koko_orkesteri_muutos_db"], "matalalle ominainen" if e["spesifi"] else "koko orkesterin muutos"),
            suunta=e["suunta"], spesifi=e["spesifi"], muutos_db=e["muutos_db"])
    for e in parts["tx"]["korkea_rajat"]:
        add(e["laji"], t=e["t"], voima=min(abs(e["muutos_db"]) / 20.0, 1.0), kaista="korkea", varmuus="mitattu",
            peruste="2 kHz+ -kaista %s kynnyksen yli; taso %.1f -> %.1f dB (%+.1f dB)" % ("nousee" if "sisaan" in e["laji"] else "laskee", e["db0"], e["db1"], e["muutos_db"]),
            muutos_db=e["muutos_db"])
    for e in parts["tx"]["korkea_askeleet"]:
        add("korkea_askel", t=e["t"], voima=min(abs(e["muutos_db"]) / 20.0, 1.0), kaista="korkea", varmuus="mitattu",
            peruste="2 kHz+ %+.1f dB (%.1f -> %.1f), koko orkesteri %.1f dB samaan suuntaan, %s" % (e["muutos_db"], e["db0"], e["db1"], e["koko_orkesteri_muutos_db"], "korkealle ominainen" if e["spesifi"] else "koko orkesterin muutos"),
            suunta=e["suunta"], spesifi=e["spesifi"], muutos_db=e["muutos_db"])
    for e in parts["tx"]["parina_ehdokkaat"]:
        add("parina_ehdokas", alku=e["alku"], loppu=e["loppu"], voima=e["am_indeksi"], kaista="matala", varmuus="ehdokas",
            peruste="AM-indeksi %.2f, modulaatio %.1f Hz, matalan taso %.1f dB; ei erota patarumpua bassosta" % (e["am_indeksi"], e["taajuus_hz"], e["taso_db"]), am_indeksi=e["am_indeksi"], taajuus_hz=e["taajuus_hz"])
    for e in parts["tx"]["urkupiste_ehdokkaat"]:
        add("urkupiste_ehdokas", alku=e["alku"], loppu=e["loppu"], voima=0.5, kaista="matala", varmuus="ehdokas",
            peruste="matala taso vakaa (%.1f dB vaihtelu), AM-mediaani %.2f, %.1f s" % (e["vaihtelu_db"], e["am_mediaani"], e["loppu"] - e["alku"]))
    for e in parts["tx"]["korkea_isku_ehdokkaat"]:
        tyyppi = "symbaali-tyyppinen (laajakaistainen, pitkä kaiku)" if (e["ring"] >= 1.0 and e["nb"] >= 4) else "triangeli/kapea korkea isku"
        add("korkea_isku_ehdokas", t=e["t"], voima=min(e["r4"] / 20.0, 1.0), kaista="kirkas", varmuus="ehdokas",
            peruste="6-20 kHz +%.1f dB, 2-6 kHz +%.1f dB, matala +%.1f dB, kaiku %.1f s, %d kaistaa: %s" % (e["r4"], e["r3"], e["r0"], e["ring"], e["nb"], tyyppi), tyyppi=tyyppi)
    for e in parts["tx"]["pizz_ehdokkaat"]:
        add("pizz_ehdokas", t=e["t"], voima=min(e["rise"] / 15.0, 1.0), kaista="keski", varmuus="ehdokas",
            peruste="keskikaista +%.1f dB, vaimenee %.1f dB 0,25-0,4 s:ssa, tausta taso %.2f, ryhmässä %d (±1,5 s)" % (e["rise"], e["dec"], e["bg"], e["ryhma_n"]), ryhma_n=e["ryhma_n"])
    for e in parts["tx"]["tremolo_ehdokkaat"]:
        v = "todennäköinen" if (e["indeksi"] >= 0.5 and e["taajuus_vakaus"] <= 0.15) else "ehdokas"
        add("tremolo_ehdokas", alku=e["alku"], loppu=e["loppu"], voima=e["indeksi"], kaista="keski", varmuus=v,
            peruste="AM-indeksi %.2f, %.1f Hz (vakaus %.2f), jaksollisuus %.1f; ei erota tremoloa/trilliä/ostinatoa" % (e["indeksi"], e["taajuus_hz"], e["taajuus_vakaus"], e["jaksollisuus"]),
            indeksi=e["indeksi"], taajuus_hz=e["taajuus_hz"])
    for e in parts["pintarytmi"]:
        add("pintarytmi_tiheys", alku=e["alku"], loppu=e["loppu"], voima=min(e["tiheys"] / 12.0, 1.0), varmuus="ehdokas",
            peruste="C-tason aksentteja keskimäärin %.1f /s (>= p75 %.1f)" % (e["tiheys"], parts["dens_p75"]), tiheys=e["tiheys"])
    # järjestys + id
    cues.sort(key=lambda e: (e.get("t", e.get("alku")), e["laji"]))
    cnt = collections.Counter()
    for e in cues:
        cnt[e["laji"]] += 1
        e["id"] = "%s_%03d" % (e["laji"], cnt[e["laji"]])
    # id ensin
    out = []
    for e in cues:
        d = collections.OrderedDict()
        d["id"] = e.pop("id")
        for k in ("laji", "t", "alku", "loppu", "voima01", "jakso", "kaista", "varmuus", "peruste"):
            if k in e:
                d[k] = e.pop(k)
        d.update(e)
        out.append(d)
    out.extend(uudet_cuet(c))      # uudet lajit vanhojen perässä (vanhat id:t ja ajat ennallaan)
    return out


def boundaries(c, segs, name):
    """Hystereesijaksojen reunat -> sisään/pois -cuet; muutos = taso 1 s jälkeen vs 1 s ennen."""
    pass


# ---------------------------------------------------------------- koonti
def analyse(c):
    D = c.D
    q = quality(c)
    sub = subito(c)
    dyn = dynamics(c)
    pl = plateaus(c)
    pa = pauses(c)
    cA, cB = classify_accents(c, sub)
    # tempo
    acf = own_tempogram(c)
    tempo_curve(c, acf)
    tev = tempo_events(c)
    chk = tempo_check_pipeline(c, tev)
    extra = []
    for nm, laji in (("kiihdytykset", "accelerando"), ("hidastukset", "ritardando")):
        rows = chk[nm]
        n_ok = sum(1 for r in rows if r["tulos"] == "vahvistui")
        n_na = sum(1 for r in rows if r["tulos"] == "ei_mitattavissa")
        q[nm] = dict(n=len(rows), pistokoe_n=len(rows), pistokoe_osuma=n_ok, osuma_pistokoe=round(n_ok / len(rows), 2), osuma_kaikki=round(n_ok / len(rows), 3),
                     perustaso_satunnainen=None, ei_mitattavissa=n_na,
                     huomio="osuma = oma tempokäyrä (beat_this + ACF) näyttää saman suunnan (>=2 % ja >=25 % ilmoitetusta); ei_mitattavissa = ei kelvollista tempoa reunoilla; kaikki 10 tarkistettu")
        for r in rows:
            e = r["e"]
            ov = [x for x in tev if x["laji"] == laji and min(x["loppu"], e["loppu"]) - max(x["alku"], e["alku"]) >= 0.3 * (e["loppu"] - e["alku"])]
            for x in ov:
                x["putken_vastine"] = ("%s%.0f-%.0f s" % (x.get("putken_vastine", "") + ", " if x.get("putken_vastine") else "", e["alku"], e["loppu"]))
            if not ov:
                extra.append(dict(laji=laji, alku=e["alku"], loppu=e["loppu"], bpm0=e["bpm0"], bpm1=e["bpm1"], muutos_pct=e["muutos_pct"],
                                  tulos={"vahvistui": "vahvistui (oma %+.1f %%)" % r.get("oma_pct", 0), "ei_vahvistunut": "ei vahvistunut (oma %+.1f %%)" % r.get("oma_pct", 0),
                                         "ei_mitattavissa": "ei mitattavissa"}[r["tulos"]],
                                  varm="todennäköinen" if r["tulos"] == "vahvistui" else "ehdokas"))
    # tempoton välit (>= 6 s grade 0)
    g0 = c.tempo["grade"] == 0
    lab, k = ndi.label(g0)
    gaps = []
    for qq in range(1, k + 1):
        ii = np.where(lab == qq)[0]
        if len(ii) >= 6:
            gaps.append((float(c.tempo["t"][ii[0]]), float(c.tempo["t"][ii[-1]] + 1)))
    stempo = section_tempo(c)
    er = expo_recap(c)
    tx = texture(c, c.afA)
    dens = c.accent_dens
    thr = float(np.percentile(dens, 75))
    lab, k = ndi.label(dens >= thr)
    pr = []
    for qq in range(1, k + 1):
        ii = np.where(lab == qq)[0]
        if len(ii) >= 300:
            pr.append(dict(alku=round(ii[0] / FPS, 2), loppu=round((ii[-1] + 1) / FPS, 2), tiheys=round(float(dens[ii].mean()), 1)))
    parts = dict(A=cA, B=cB, dyn=dyn, subito=sub, plateaus=pl, pauses=pa, tempo_ev=tev, tempo_pipe_extra=extra, tempo_gaps=gaps, tx=tx,
                 pintarytmi=pr, dens_p75=thr,
                 pudotukset_ok=[e for e, f in zip(D["pudotukset"], c.qflags["pudotukset"]) if f],
                 fermaatit_ok=[e for e, f in zip(D["fermaatit"], c.qflags["fermaatit"]) if f],
                 sisaantulot_ok=[e for e, f in zip(D["sisaantulot"], c.qflags["sisaantulot"]) if f])
    cues = build_cues(c, parts)
    c.parts = parts
    c.cues = cues
    c.stempo, c.expo_recap = stempo, er
    return cues, q


def curves(c):
    """2 Hz käyrät JSONiin (kuvan ajoituksen apuna)."""
    t = np.arange(0, c.dur, 0.5)
    ii = np.minimum((t * FPS).astype(int), c.T - 1)
    Tm = c.tempo
    tt = np.minimum(np.round(t).astype(int), len(Tm["t"]) - 1)
    return dict(
        aika_s=[round(float(x), 2) for x in t],
        aanekkyys01=[round(float(x), 3) for x in x01(c, c.L1[ii])],
        matala01=[round(float(x), 3) for x in c.tx["low"][ii]],
        korkea01=[round(float(x), 3) for x in c.tx["high"][ii]],
        tempo_bpm=[None if np.isnan(Tm["beats"][k]) else round(float(Tm["beats"][k]), 1) for k in tt],
        tempo_acf_bpm=[round(float(Tm["acf"][k]), 1) for k in tt],
        tempo_luotettavuus=[int(Tm["grade"][k]) for k in tt],
        pintarytmi_tiheys=[round(float(x), 2) for x in c.accent_dens[ii]],
        kuvaus="aanekkyys01: oma K-tyyppinen 1 s taso normalisoituna p1..p99,5 -> 0..1; matala01/korkea01: kaistan taso normalisoituna p5..p99,5; "
               "tempo_bpm: beat_this-iskuista (+-3 s mediaani, oktaavi oman ACF:n mukaan), null = ei mitattavissa; luotettavuus 0 ei/1 todennäköinen/2 mitattu")


def write_json(c, cues, q):
    cnt = collections.Counter(e["laji"] for e in cues)
    vm = collections.defaultdict(collections.Counter)
    for e in cues:
        vm[e["laji"]][e["varmuus"]] += 1
    lajit = collections.OrderedDict()
    for k, (kuv, luot) in LAJIT.items():
        lajit[k] = dict(kuvaus=kuv, luotettavuus=luot, n=int(cnt.get(k, 0)), varmuus_jakauma=dict(vm.get(k, {})))
    doc = collections.OrderedDict()
    doc["levytys"] = c.JK["levytys"]
    doc["menetelma"] = ("Oma STFT (2048/10 ms, 5 kaistaa + 3 kHz:n alinäytteistetty 20-150 Hz) soundtrack.wav:sta; putken listat vain vertailuun ja pistokokeeseen "
                        "(siemen %d). Skripti analysis/cuet2.py. Ajat sekunteina soundtrack.wav:n alusta." % SEED)
    doc["lajit"] = lajit
    doc["cuet"] = cues
    doc["laatu"] = q
    doc["tempo"] = dict(jaksoittain=c.stempo, ekspositio_vs_kertaus=c.expo_recap,
                        luotettavuus=dict(mitattu_osuus=round(float((c.tempo["grade"] == 2).mean()), 3), todennakoinen_osuus=round(float((c.tempo["grade"] == 1).mean()), 3),
                                          ei_mitattavissa_osuus=round(float((c.tempo["grade"] == 0).mean()), 3),
                                          putken_tempo_luotettava_osuus=round(float((c.tempo["putki_luot"] > 0.5).mean()), 3),
                                          iskujen_IBI_suoraan_ACF_tempossa=round(c.tempo["suora_ibi_osuus"], 3)))
    doc["tekstuuri"] = dict(matala_jaksot=c.parts["tx"]["matala_jaksot"], korkea_jaksot=c.parts["tx"]["korkea_jaksot"],
                            matala_kynnys_db=c.parts["tx"]["matala_kynnys_db"], korkea_kynnys_db=c.parts["tx"]["korkea_kynnys_db"],
                            tremolo_vertailu_putken_kanavaan_r=c.parts["tx"]["tremolo_vertailu_putken_kanavaan_r"], am_validointi=c.parts["tx"]["am_validointi"])
    doc["aksenttimaarat"] = c.accent_counts
    doc["kayrat"] = curves(c)

    def clean(o):
        if isinstance(o, dict):
            return collections.OrderedDict((k, clean(v)) for k, v in o.items())
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if (isinstance(o, float) and math.isnan(o)) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return o
    with open(os.path.join(AN, "cuet_kullervo1.json"), "w", encoding="utf-8") as f:
        json.dump(clean(doc), f, ensure_ascii=False, indent=1)
    return doc


# ---------------------------------------------------------------- 7. kuuntelutarkistus (klikit)
def _click(freq, dur=0.03, sr=SR, amp=1.0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    return (amp * np.sin(2 * np.pi * freq * t) * np.exp(-t / (dur / 4)) * np.hanning(2 * n)[n:]).astype(np.float32) if False else \
        (amp * np.sin(2 * np.pi * freq * t) * np.exp(-t / (dur / 3))).astype(np.float32)


def _chirp(f0, f1, dur=0.35, sr=SR):
    n = int(dur * sr)
    t = np.arange(n) / sr
    ph = 2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur))
    env = np.minimum(1, np.minimum(t / 0.02, (dur - t) / 0.05))
    return (np.sin(ph) * env).astype(np.float32)


def write_clicks(c, cues):
    y, sr = sf.read(os.path.join(B, "soundtrack.wav"), dtype="float32", always_2d=True)
    peak = float(np.abs(y).max())
    amp = peak * 10 ** (-12 / 20)

    def mix(name, events):
        z = y.copy()
        for t, sig in events:
            i = int(round(t * SR))
            if i < 0 or i >= len(z):
                continue
            seg = sig[:len(z) - i]
            z[i:i + len(seg)] += (amp * seg)[:, None]
        m = float(np.abs(z).max())
        if m > 0.98:
            z = z * (0.98 / m)
        sf.write(os.path.join(OUT, name), z, SR, subtype="PCM_24")
        return len(events)
    ck = _click(1800, 0.04)
    nA = mix("klikit_A.wav", [(e["t"], ck) for e in cues if e["laji"] == "aksentti_A"])
    up, dn = _chirp(500, 1800), _chirp(1800, 500)
    ev = []
    for e in cues:
        if e["laji"].startswith("cresc_"):
            sig = up if e["laji"].endswith("aalto") else np.concatenate([up, np.zeros(int(0.1 * SR), np.float32), up])
            ev.append((e["alku"], sig))
        elif e["laji"].startswith("dim_"):
            sig = dn if e["laji"].endswith("aalto") else np.concatenate([dn, np.zeros(int(0.1 * SR), np.float32), dn])
            ev.append((e["alku"], sig))
    nD = mix("klikit_dyn.wav", ev)
    bars = set(round(x, 2) for x in c.D["tahdin_alut"])
    ev = []
    for t in c.D["iskut"]:
        ev.append((t, _click(2800, 0.04, amp=1.0) if round(t, 2) in bars else _click(1000, 0.03, amp=0.8)))
    nT = mix("klikit_tempo.wav", ev)
    return dict(klikit_A=nA, klikit_dyn=nD, klikit_tempo=nT, musiikin_huippu=round(peak, 3), klikin_huippu=round(amp, 3))


# ---------------------------------------------------------------- 8. kuvat
def plots(c, cues):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ncol = {"A": "#c0392b", "B": "#e08e0b", "cresc": "#d95f02", "dim": "#1f78b4"}
    Tm = c.tempo
    tt = np.arange(c.T) / FPS
    lev = x01(c, c.L1)
    nwin = 6
    W = c.dur / nwin
    A = [e for e in cues if e["laji"] == "aksentti_A"]
    Bc = [e for e in cues if e["laji"] == "aksentti_B"]
    hp = [e for e in cues if e["laji"][:6] in ("cresc_", "dim_ka", "dim_aa")]
    hp = [e for e in cues if e["laji"].startswith(("cresc_", "dim_"))]
    sub = [e for e in cues if e["laji"].startswith("subito")]
    mlow = [e for e in cues if e["laji"] in ("matala_sisaan", "matala_pois")]
    mhigh = [e for e in cues if e["laji"] in ("korkea_sisaan", "korkea_pois")]
    cym = [e for e in cues if e["laji"] == "korkea_isku_ehdokas"]
    fer = [e for e in cues if e["laji"] == "fermaatti"]
    out = []
    for w in range(nwin):
        a, b = w * W, (w + 1) * W
        fig, ax = plt.subplots(3, 1, figsize=(24, 10), dpi=100, sharex=True, gridspec_kw=dict(height_ratios=[3.4, 1.7, 2.0], hspace=0.08))
        for x in ax:
            x.set_xlim(a, b)
            x.grid(True, color="#dddddd", lw=0.5)
            for (jid, ja, jb, nm) in c.jak:
                if a <= ja <= b:
                    x.axvline(ja, color="#555555", lw=0.9, ls="--")
        # --- äänekkyys
        x0 = ax[0]
        m = (tt >= a) & (tt <= b)
        x0.plot(tt[m], lev[m], color="#222222", lw=1.6, label="äänekkyys 1 s (0..1)")
        for e in hp:
            if e["loppu"] < a or e["alku"] > b:
                continue
            col = ncol["cresc"] if e["laji"].startswith("cresc") else ncol["dim"]
            big = e["laji"].endswith("kaari")
            if big:
                x0.axvspan(e["alku"], e["loppu"], ymin=0.93, ymax=1.0, color=col, alpha=0.9)
            else:
                x0.axvspan(e["alku"], e["loppu"], ymin=0.0, ymax=0.9, color=col, alpha=0.13)
        for e in sub:
            if a <= e["t"] <= b:
                x0.plot([e["t"]], [1.045], marker="^" if e["laji"] == "subito_f" else "v", color="#6a3d9a", ms=8, clip_on=False)
        for e in Bc:
            if a <= e["t"] <= b:
                x0.axvline(e["t"], ymin=0.0, ymax=0.18 + 0.4 * e["voima01"], color=ncol["B"], lw=0.8, alpha=0.8)
        for e in A:
            if a <= e["t"] <= b:
                x0.axvline(e["t"], color=ncol["A"], lw=1.8)
        for e in fer:
            if e["alku"] <= b and e["loppu"] >= a:
                x0.axvspan(e["alku"], e["loppu"], ymin=0.0, ymax=0.04, color="#33a02c")
        for (jid, ja, jb, nm) in c.jak:
            if a <= ja <= b:
                x0.text(ja + 0.2, 1.10, "%s %s" % (mmss(ja), nm.split("(")[0].strip()), rotation=0, fontsize=9, va="bottom", clip_on=False)
        x0.set_ylim(0, 1.0)
        x0.set_ylabel("äänekkyys 0..1")
        from matplotlib.lines import Line2D
        from matplotlib.patches import Patch
        x0.legend(handles=[Line2D([0], [0], color="#222222", lw=1.6, label="äänekkyys (1 s)"), Line2D([0], [0], color=ncol["A"], lw=1.8, label="A-aksentti"),
                           Line2D([0], [0], color=ncol["B"], lw=1, label="B-aksentti (korkeus ~ voima)"), Patch(color=ncol["cresc"], alpha=0.4, label="crescendo (ylä = kaari >=15 s)"),
                           Patch(color=ncol["dim"], alpha=0.4, label="diminuendo"), Line2D([0], [0], marker="^", color="#6a3d9a", lw=0, label="subito f (ylös) / p (alas)"),
                           Patch(color="#33a02c", label="fermaatti/pito")], loc="lower right", ncol=4, fontsize=9, framealpha=0.9)
        # --- tempo
        x1 = ax[1]
        tsec = Tm["t"]
        mm = (tsec >= a - 1) & (tsec <= b + 1)
        g = Tm["grade"]
        x1.plot(tsec[mm], Tm["acf"][mm], color="#999999", lw=1.0, label="oma ACF-tempo")
        for gv, col, lab in ((2, "#1b7837", "iskut: mitattu"), (1, "#e08e0b", "iskut: todennäköinen")):
            mk = mm & (g == gv) & ~np.isnan(Tm["beats"])
            x1.scatter(tsec[mk], Tm["beats"][mk], s=18, color=col, label=lab, zorder=3)
        x1.scatter(tsec[mm & (g == 0)], Tm["acf"][mm & (g == 0)], s=10, marker="x", color="#b2182b", label="ei mitattavissa", zorder=3)
        for e in cues:
            if e["laji"] in ("accelerando", "ritardando") and e["loppu"] >= a and e["alku"] <= b:
                x1.axvspan(e["alku"], e["loppu"], color=ncol["cresc"] if e["laji"] == "accelerando" else ncol["dim"], alpha=0.10)
        x1.set_ylim(55, 125)
        x1.set_ylabel("tempo bpm")
        x1.legend(loc="upper right", ncol=5, fontsize=9, framealpha=0.9)
        # --- tekstuuri
        x2 = ax[2]
        x2.plot(tt[m], c.tx["low"][m], color="#7b3294", lw=1.3, label="matala 20-150 Hz")
        x2.plot(tt[m], c.tx["high"][m] * 0.999, color="#008837", lw=1.3, label="korkea 2 kHz+")
        tm_ = c.tx["trem_t"]
        mt = (tm_ >= a) & (tm_ <= b)
        x2.fill_between(tm_[mt], 0, c.tx["trem"][mt] * 0.35, color="#e08e0b", alpha=0.6, step="mid", label="AM 5-14 Hz (tremolo-ehdokas, korkeus 0..0,35)")
        for e in mlow:
            if a <= e["t"] <= b:
                x2.plot([e["t"]], [1.04], marker="^" if "sisaan" in e["laji"] else "v", color="#7b3294", ms=7, clip_on=False)
        for e in mhigh:
            if a <= e["t"] <= b:
                x2.plot([e["t"]], [1.12], marker="^" if "sisaan" in e["laji"] else "v", color="#008837", ms=7, clip_on=False)
        for e in cym:
            if a <= e["t"] <= b:
                x2.axvline(e["t"], ymin=0.0, ymax=0.12, color="#333333", lw=1.2)
        x2.set_ylim(0, 1.0)
        x2.set_ylabel("rekisteri 0..1")
        x2.legend(loc="lower right", ncol=3, fontsize=9, framealpha=0.9)
        xt = np.arange(np.ceil(a / 10) * 10, b, 10)
        x2.set_xticks(xt)
        x2.set_xticklabels([mmss(v) for v in xt])
        fig.suptitle("Kullervo I: cuekartta %d/%d, %s - %s  (A-aksentteja %d, B %d)" % (w + 1, nwin, mmss(a), mmss(b),
                     sum(1 for e in A if a <= e["t"] <= b), sum(1 for e in Bc if a <= e["t"] <= b)), fontsize=14, y=0.995)
        fig.subplots_adjust(left=0.04, right=0.995, top=0.915, bottom=0.05)
        fn = os.path.join(OUT, "cuekartta_%d.png" % (w + 1))
        fig.savefig(fn, dpi=100)
        plt.close(fig)
        out.append(fn)
    return out


# ---------------------------------------------------------------- 9. raportti
def write_report(c, cues, q, ck, doc):
    L = []
    cnt = collections.Counter(e["laji"] for e in cues)
    gr = c.tempo["grade"]
    L.append("# Kullervo I: cue-luettelo (kierros 2, dynamiikka ja aika)")
    L.append("Lähde: %s. Oma STFT-mittaus soundtrack.wav:sta (skripti analysis/cuet2.py, siemen %d); luettelo annotations/cuet_kullervo1.json (%d cueta, id:t pysyviä)." % (c.JK["levytys"].split("(")[0].strip(), SEED, len(cues)))
    L.append("Oma äänekkyys vs. putken orkesteri_aanekkyys: r=%.3f (mittaus vahvistaa kanavan)." % ck["r_kanava"])
    L.append("")
    L.append("## Lajit ja määrät (varmuus: mitattu / todennäköinen / ehdokas)")
    grp = [("Aksentit", ["aksentti_A", "aksentti_B"]), ("Dynamiikka", ["cresc_kaari", "dim_kaari", "cresc_aalto", "dim_aalto", "subito_f", "subito_p"]),
           ("Tasanteet, tauot", ["tasanne_ff", "tasanne_pp", "tasanne", "tauko", "hiljaisuus", "pudotus", "fermaatti"]),
           ("Tempo", ["accelerando", "ritardando", "tempo_epavarma"]),
           ("Rekisteri", ["matala_sisaan", "matala_pois", "matala_askel", "korkea_sisaan", "korkea_pois", "korkea_askel", "sisaantulo"]),
           ("Ehdokkaat", ["parina_ehdokas", "urkupiste_ehdokas", "korkea_isku_ehdokas", "pizz_ehdokas", "tremolo_ehdokas", "pintarytmi_tiheys"])]
    for nm, ls in grp:
        parts_ = []
        for k in ls:
            vm = collections.Counter(e["varmuus"] for e in cues if e["laji"] == k)
            parts_.append("%s %d (%s)" % (k, cnt[k], "/".join(str(vm.get(v, 0)) for v in ("mitattu", "todennäköinen", "ehdokas"))))
        L.append("- %s: %s" % (nm, "; ".join(parts_)))
    ac = c.accent_counts
    L.append("- Aksentit: putken %d -> A %d, B %d, C %d (vain tiheyskäyränä; C-osa yli 1,5 dB: %d). Arvio A 30-80 täyttyy, B 200-500 täyttyy." % (ac["yht"], ac["A"], ac["B"], ac["C"], ac["C_RT15"]))
    L.append("")
    L.append("## Putken raakalistojen luotettavuus (pistokoe 15 satunnaista, siemen; kokolista suluissa)")
    names = [("aksentit_selva", "aksentit selva"), ("aksentit_ei_selva", "aksentit ei-selva"), ("iskut", "iskut (beat_this)"), ("tahdin_alut", "tahdin alut"),
             ("paisutukset", "paisutukset"), ("hiipumiset", "hiipumiset"), ("aallot", "aallot"), ("pudotukset", "pudotukset"), ("fermaatit", "fermaatit"),
             ("pyyhkaisyt", "pyyhkäisyt"), ("pitkat", "pitkät sävelet"), ("sisaantulot", "sisääntulot"), ("triolit", "triolit"), ("hiljaisuudet", "hiljaisuudet"),
             ("huiput", "huiput"), ("kiihdytykset", "kiihdytykset"), ("hidastukset", "hidastukset")]
    row = []
    for k, nm in names:
        r = q[k]
        s = "%s %d/%d" % (nm, r["pistokoe_osuma"], r["pistokoe_n"])
        if r.get("osuma_kaikki") is not None:
            s += " (%.0f %%)" % (100 * r["osuma_kaikki"])
        if r.get("perustaso_satunnainen") is not None:
            s += " [satunn. %.0f %%]" % (100 * r["perustaso_satunnainen"])
        row.append(s)
    for i in range(0, len(row), 3):
        L.append("- " + "; ".join(row[i:i + 3]))
    L.append("- Epäluotettavaa: aksenttien pää (ei-selva %.0f %% vs satunnainen %.0f %%: kohinaa), pyyhkäisyt (sattuman tasolla), triolit (%d/%d kohdasta 1-2 lyöntiä), hiipumiset (23/35 on laulustemmasta, jota orkesterissa ei ole) ja paisutukset (vain 65 %%, osa lyhyitä/ei-monotonisia), tempo hiljaisissa kohdissa, putken tremolo-kanava (r=%.2f omaan AM-mittaan)." %
             (100 * q["aksentit_ei_selva"]["osuma_kaikki"], 100 * q["aksentit_ei_selva"]["perustaso_satunnainen"], sum(1 for e in c.D["triolit"] if e["lyonteja"] < 3), len(c.D["triolit"]), doc_tx_r(c)))
    L.append("- Iskujen (beat_this) kuultava-alku-osuma %.0f %% vs satunnainen %.0f %%: pulssi on usein legato/hiljainen eikä näy onsetina; tempo perustuu iskuväleihin, ei äänen alkuihin." % (100 * q["iskut"]["osuma_kaikki"], 100 * q["iskut"]["perustaso_satunnainen"]))
    L.append("")
    L.append("## Tempo")
    tl = doc["tempo"]["luotettavuus"]
    L.append("- Tempo mitattu (iskut + 2 ACF-polkua täsmäävät) %.0f %% sekunneista, todennäköinen %.0f %%, ei mitattavissa %.0f %% (putken oma tempo_luotettava %.0f %%). Alue pääosin 85-100 bpm; %d tempoton väliä >=6 s (cue tempo_epavarma)." %
             (100 * tl["mitattu_osuus"], 100 * tl["todennakoinen_osuus"], 100 * tl["ei_mitattavissa_osuus"], 100 * tl["putken_tempo_luotettava_osuus"], cnt["tempo_epavarma"]))
    er = c.expo_recap
    L.append("- Ekspositio %.0f s vs kertaus %.0f s (kertaus %.0f %% pidempi); tahteja %d vs %d, iskuja %d vs %d; kertauksen tempo / ekspositio mediaani x%.2f (bpm-korrelaatio %.2f). Kertauksen lopussa (9:00-10:15) tempo ~%.0f bpm vs ekspositiossa ~%.0f: suhde ei ole oktaavi, joten kyse voi olla pulssitason vaihdosta; todennäköinen, ei varma." %
             (er["kesto_ekspositio"], er["kesto_kertaus"], 100 * (er["kestosuhde"] - 1), er["tahteja_ekspositio"], er["tahteja_kertaus"], er["iskuja_ekspositio"], er["iskuja_kertaus"],
              er.get("bpm_suhde_kertaus_per_ekspositio_mediaani", float("nan")), er.get("korrelaatio", float("nan")),
              (er.get("kolmannekset") or [{}])[-1].get("bpm_r", float("nan")), (er.get("kolmannekset") or [{}])[-1].get("bpm_e", float("nan"))))
    L.append("- Putken kiihdytykset vahvistui %d/10, hidastukset %d/10 (loput ei vahvistunut tai ei mitattavissa). Ei mitattavissa mm. 0:00-0:09, 1:31-1:40 ja 1:46-1:59 (sivuteema), 10:35-11:15 (kooda 1), 12:01-12:54 (loppu)." % (q["kiihdytykset"]["pistokoe_osuma"], q["hidastukset"]["pistokoe_osuma"]))
    L.append("")
    L.append("## Jaksoittain (A/B-aksentit, suurin paisutus/hiipuminen, subito, tempo mediaani [mitattu-osuus]); alun +57 dB sisältää äänitteen alun digitaalisen hiljaisuuden")
    st = {r["jakso"]: r for r in c.stempo}
    for (jid, a, b, nm) in c.jak:
        inj = [e for e in cues if ((e.get("t", e.get("alku")) >= a) and (e.get("t", e.get("alku")) < b))]
        nA = sum(1 for e in inj if e["laji"] == "aksentti_A")
        nB = sum(1 for e in inj if e["laji"] == "aksentti_B")
        hp = [e for e in inj if e["laji"].startswith(("cresc_", "dim_"))]
        big = max(hp, key=lambda e: abs(e["muutos_db"])) if hp else None
        ns = sum(1 for e in inj if e["laji"].startswith("subito"))
        r = st[jid]
        tp = "%.0f bpm [%.0f %%]" % (r["bpm_mediaani"], 100 * r["mitattu_osuus"]) if r.get("bpm_mediaani") else "tempo ei mitattavissa"
        bs = ("%s %+.0f dB %s-%s" % ("cresc" if big["laji"].startswith("cresc") else "dim", big["muutos_db"], mmss(big["alku"]), mmss(big["loppu"]))) if big else "-"
        L.append("- %s %s-%s: A%d B%d; %s; subito %d; %s" % (jid, mmss(a), mmss(b), nA, nB, bs, ns, tp))
    L.append("")
    L.append("## Löydöt kuvan ajoitukselle")
    pa = [e for e in cues if e["laji"] in ("hiljaisuus", "tauko") and e["alku"] > 600]
    L.append("- Rakenteelliset iskut (A) painottuvat alkuun, kehittelyyn ja koodaan; kertauksen huipennus on tiheä ff-tekstuuri, jossa yksittäiset aksentit eivät nouse esiin (vain symbaalityyppiset 6-20 kHz -iskut: esim. %s)." %
             ", ".join(mmss(e["t"]) for e in [x for x in cues if x["laji"] == "aksentti_A" and "symbaali" in x.get("tyyppi", "")][:5]))
    L.append("- Subito-nousut kooda 2:ssa (%s +50 dB) ja loppuhiljaisuudessa; dynamiikan kaaret: %d suurta (>=15 s), pienet aallot %d." % (mmss(next((e["t"] for e in cues if e["laji"] == "subito_f" and e["t"] > 670), 0)), cnt["cresc_kaari"] + cnt["dim_kaari"], cnt["cresc_aalto"] + cnt["dim_aalto"]))
    L.append("")
    L.append("## Mitä EI voi mitata tästä äänitteestä")
    for s in ["Soittimet (patarumpu, vaski, pizzicato, huilu, symbaali): vain kaistaprofiili ja nopeus; kaikki soitinväitteet ovat ehdokkaita.",
              "Partituurin dynamiikkamerkit (pp..ff, sf, fp): mitataan vain äänite- ja miksaustaso; äänitteen kompressio (YouTube) litistää ff-huiput.",
              "Yksittäiset aksentit tutti-ff-kohdissa (kertauksen huipennus, kooda): nousu hukkuu, A/B aliedustettu.",
              "Tempo hiljaisissa/legato-kohdissa (sivuteema, kooda 1, loppu) ja rubaton erottaminen fermaatista; metrinen tahtilaji ei ole mitattu.",
              "Tremolo vs trilli vs ostinato; urkupisteen soitin; patarumpupärinä vs bassotremolo.",
              "Tekstuurin 'sisääntulo' soittimittain (yksittäisen soittimen alku peittyy muiden alle).",
              "Äänen kello: ajat ovat soundtrack.wav:n ajassa; muu levytys vaatii uuden ajon.",
              "Kuuntelutarkistus (klikit) on tekemättä: A %d, dyn %d, tempo %d klikkiä; vasta muusikon korva varmistaa." % (ck["klikit_A"], ck["klikit_dyn"], ck["klikit_tempo"])]:
        L.append("- " + s)
    assert len(L) <= 80, len(L)
    with open(os.path.join(OUT, "raportti_cuet.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return len(L)


def doc_tx_r(c):
    return c.parts["tx"]["tremolo_vertailu_putken_kanavaan_r"]


def main():
    c = build_ctx()
    cues, q = analyse(c)
    doc = write_json(c, cues, q)
    ck = write_clicks(c, cues)
    ck["r_kanava"] = float(np.corrcoef(np.interp(c.ch_t, c.t, c.Ls), c.ch("orkesteri_aanekkyys"))[0, 1])
    plots(c, cues)
    n = write_report(c, cues, q, ck, doc)
    print("cueja", len(cues), "raportti rivejä", n, ck)


if __name__ == "__main__":
    main()
