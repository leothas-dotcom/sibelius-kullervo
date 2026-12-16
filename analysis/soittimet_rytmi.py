"""Soitinryhmät (PANNs + spektri), rytmikuviot ja aksenttilajit. Ajo:
    .venv\\Scripts\\python.exe -I analysis\\soittimet_rytmi.py kullervo1 [--uusi]
Lukee build/<p>/soundtrack.wav, annotations/tapahtumat_<p>.json. Kirjoittaa:
    annotations/soitinryhmat_<p>.json (ryhmät + rytmikuviot), tapahtumat_<p>.json (lisää aksenteille soitinlajin), build/<p>/soitin.f32 + soitin.json
Välitulokset (raskaat, kerran): build/<p>/panns_kehykset.npz, build/<p>/soitin_piirteet.npz (--uusi laskee uudelleen).
Ei kosketa sävellaji/duuri-molli-analyysiin, visual/, docs/, vanhoihin annotations-tiedostoihin eikä melodia.*:aan.
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
FPS = 30
SR = 44100
HOP = 512
NFFT = 2048
RATE = SR / HOP  # ~86,13 Hz


def r(x, n=3):
    return round(float(x), n)


# ---------------------------------------------------------------- PANNs (välimuisti)
import shutil
LUOKAT = ["Orchestra", "Brass instrument", "French horn", "Trumpet", "Trombone", "Bowed string instrument", "String section",
          "Violin, fiddle", "Cello", "Double bass", "Pizzicato", "Flute", "Clarinet", "Wind instrument, woodwind instrument",
          "Timpani", "Bass drum", "Cymbal", "Gong", "Harp", "Percussion", "Drum roll", "Plucked string instrument", "Tubular bells",
          "Mallet percussion", "Harmonic"]

def panns_aja(p):
    out = ROOT / "build" / p / "panns_kehykset.npz"
    if out.exists():
        return
    import librosa, torch
    labels = Path.home() / "panns_data" / "class_labels_indices.csv"
    if not labels.exists():
        labels.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "models" / "panns" / "class_labels_indices.csv", labels)
    from panns_inference import SoundEventDetection, labels as audioset
    wav = ROOT / "build" / p / "soundtrack.wav"
    y, _ = librosa.load(str(wav), sr=32000, mono=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sed = SoundEventDetection(checkpoint_path=str(ROOT / "models" / "panns" / "Cnn14_DecisionLevelMax_mAP=0.385.pth"), device=dev)
    chunk, ctx = 32000 * 20, 32000
    parts = []
    for s in range(0, len(y), chunk):
        a, b = max(0, s - ctx), min(len(y), s + chunk + ctx)
        fw = sed.inference(y[None, a:b])[0]
        lo = (s - a) // 320
        parts.append(fw[lo:lo + (min(s + chunk, len(y)) - s) // 320])
    P = np.concatenate(parts)
    idx = [audioset.index(c) for c in LUOKAT]
    np.savez_compressed(out, P=P[:, idx].astype(np.float32), luokat=np.array(LUOKAT), fps=100)
    print("PANNs valmis", P.shape)


# ---------------------------------------------------------------- piirteet (raskas, välimuisti)
def piirteet(p, uusi=False):
    out = ROOT / "build" / p / "soitin_piirteet.npz"
    if out.exists() and not uusi:
        return dict(np.load(out))
    import librosa
    y, _ = librosa.load(str(ROOT / "build" / p / "soundtrack.wav"), sr=SR, mono=True)
    S = np.abs(librosa.stft(y, n_fft=NFFT, hop_length=HOP)).astype(np.float32)
    H, Pc = librosa.decompose.hpss(S, margin=3.0)  # harmoninen / lyövä komponentti
    f = librosa.fft_frequencies(sr=SR, n_fft=NFFT)
    rajat = [(40, 250), (250, 1500), (1500, 6000), (6000, 16000)]

    def kaistat(M):
        return np.stack([10 * np.log10((M[(f >= a) & (f < b)] ** 2).sum(0) + 1e-9) for a, b in rajat])
    Eall, Eh, Ep = kaistat(S), kaistat(H), kaistat(Pc)
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, n_fft=NFFT, lag=2, max_size=3)
    cent = (S * f[:, None]).sum(0) / (S.sum(0) + 1e-9)
    flat = librosa.feature.spectral_flatness(S=S)[0]
    n = min(Eall.shape[1], len(env))
    np.savez_compressed(out, Eall=Eall[:, :n], Eh=Eh[:, :n], Ep=Ep[:, :n], env=env[:n], cent=cent[:n], flat=flat[:n])
    return dict(np.load(out))


# ---------------------------------------------------------------- yleiset apurit
def tasoita(x, s):
    from scipy.ndimage import uniform_filter1d
    return uniform_filter1d(x, size=max(1, int(s)), mode="nearest")


def resample(x, rate_in, n_out, rate_out=FPS):
    t_out = np.arange(n_out) / rate_out
    return np.interp(t_out, np.arange(len(x)) / rate_in, x)


def hyst(x, fps, hi, lo, min_s=1.5, gap_s=1.0):
    """Hystereesi + aukkojen täyttö + minimikesto -> [(a_s, b_s)]."""
    on = False
    seg = []
    a = 0
    for i, v in enumerate(x):
        if not on and v >= hi:
            on, a = True, i
        elif on and v < lo:
            on = False
            seg.append([a, i])
    if on:
        seg.append([a, len(x)])
    m = []
    for s in seg:
        if m and (s[0] - m[-1][1]) / fps < gap_s:
            m[-1][1] = s[1]
        else:
            m.append(s)
    return [(a / fps, b / fps) for a, b in m if (b - a) / fps >= min_s]


# ---------------------------------------------------------------- A) soitinryhmät
RYHMAT = ["jouset_arco", "jouset_pizz", "puupuhaltimet", "kayratorvet", "muut_vasket", "patarummut"]


def panns_ryhmat(p, n):
    d = np.load(ROOT / "build" / p / "panns_kehykset.npz")
    P, L = d["P"], [str(x) for x in d["luokat"]]

    def g(*names):
        return np.max([P[:, L.index(c)] for c in names], axis=0)
    raw = {
        "jouset_arco": g("Bowed string instrument", "String section", "Violin, fiddle", "Cello", "Double bass"),
        "puupuhaltimet": g("Flute", "Clarinet", "Wind instrument, woodwind instrument"),
        "kayratorvet": g("French horn"),
        "muut_vasket": np.maximum(g("Trumpet", "Trombone"), np.clip(g("Brass instrument") - g("French horn"), 0, None)),
        "patarummut": g("Timpani", "Bass drum", "Cymbal", "Gong", "Drum roll", "Percussion"),
        "pizz_panns": g("Pizzicato", "Plucked string instrument"),
        "muut_vasket_raaka": g("Trumpet", "Trombone"),
        "torvi_raaka": g("French horn"),
    }
    return {k: resample(v, 100, n) for k, v in raw.items()}


def norm(x, floor, q=99):
    ref = max(np.percentile(x, q), floor)
    return np.clip(x / ref, 0, 1)


def ryhmakanavat_vanha(p, F, n):
    """Ensiversion kanavat (PANNs, p98-99-normalisointi). Käytetään vain aksenttien lajittelussa, jotta tapahtumat-tiedosto ei muutu."""
    pr = panns_ryhmat(p, n)
    # spektritukea 30 fps:ään
    Eall, Eh, Ep, env = F["Eall"], F["Eh"], F["Ep"], F["env"]
    rs = lambda a: resample(a, RATE, n)
    tot = 10 * np.log10((10 ** (Eall[:3] / 10)).sum(0) + 1e-9)
    kirkas = rs(Eall[2] - tot)                       # 1,5-6 kHz osuus dB
    kirkas_n = np.clip((kirkas + 25) / 15, 0, 1)      # -25 dB..-10 dB -> 0..1
    pehmea_vakaa = 1 - norm(rs(env), 1e-3, 90)
    ch = {}
    ch["jouset_arco"] = norm(pr["jouset_arco"], 0.10, 98)
    ch["puupuhaltimet"] = norm(pr["puupuhaltimet"], 0.06, 99)
    horn = norm(pr["kayratorvet"], 0.10, 98)
    # torvi: PANNsin torvi + pimeä ja vakaa spektri (jousten kirkas 1,5-6 kHz-osuus pienempi); tuki painotettu kevyesti
    ch["kayratorvet"] = np.clip(horn * (0.65 + 0.35 * (1 - kirkas_n) * (0.5 + 0.5 * pehmea_vakaa)), 0, 1)
    ch["muut_vasket"] = norm(pr["muut_vasket"], 0.06, 99)
    # pizzicato: lyövän komponentin (HPSS) keski/korkeat kaistat, nopea vaimeneminen -> tapahtumat
    ch["jouset_pizz"], pizz_ev = pizz_kanava(F, n, pr["pizz_panns"])
    # patarummut: PANNs + matalan lyövän komponentin tapahtumat
    pn = norm(pr["patarummut"], 0.05, 99.5)
    ch["patarummut"] = np.clip(np.maximum(np.where(pn > 0.4, pn, 0), np.where(perc_matala(F, n) > 0.95, 1.0, 0) * 0 + perc_matala(F, n) * (perc_matala(F, n) > 0.95)), 0, 1)
    return ch, pr, pizz_ev, kirkas_n


# ---- uudet kolme kanavaa: toimivat myös tuttissa (7.12.2026)
def logn(x, lo, hi):
    """PANNs-todennäköisyys log10-asteikolla: lo..hi -> 0..1. Orkesterin tuttissa todennäköisyydet ovat 1e-3..1e-2,
    joten lineaarinen p99-normalisointi nollasi ne; logaritminen asteikko säilyttää suhteellisen vaihtelun."""
    return np.clip((np.log10(np.asarray(x) + 1e-5) - lo) / (hi - lo), 0, 1)


def huippu_sileaksi(x, max_s=0.6, sm_s=0.5):
    from scipy.ndimage import maximum_filter1d
    return tasoita(maximum_filter1d(x, size=max(1, int(max_s * FPS)), mode="nearest"), sm_s * FPS)


def patarummut_kanava(p, F, n, pn_vanha, pizz, torvi):
    """Patarummut/matala isku. Menetelmä: matalan (40-250 Hz) ja alemman keskikaistan (250-1500 Hz, painotus 0,8) energian
    NOUSU dB:nä 6 kehyksen (~70 ms) yli, normalisoituna KONTEKSTIIN (z-arvo: nousu vs. 4 s mediaani ja MAD): iskun voimakkuus
    = suhteellinen erottuvuus, ei äänekkyys. Isku = nousu >= 6 dB ja z >= 1; täysi kun nousu >= 14 dB ja z >= 3,5.
    Iskusta 1,0 s häntä. Vaimennus: hiljaisuus (matala kaista < 8-16 dB), pizzicato- ja torvikanava (matala pizzicato ja
    torven sävelalut ovat myös matalia lyöviä alkuja). Lopuksi max vanhan vahvan ilmaisimen kanssa."""
    from scipy.signal import find_peaks
    from scipy.ndimage import median_filter

    def nousu(E, pre=6):
        o = np.zeros_like(E)
        for i in range(pre + 2, len(E)):
            o[i] = E[i] - E[i - pre - 2:i - 2].min()
        return o
    x = np.maximum(nousu(F["Eall"][0]), 0.8 * nousu(F["Eall"][1]))
    w = int(4 * RATE) // 3 * 3

    def lok(v):
        m = median_filter(v[::3], size=w // 3)
        return np.interp(np.arange(len(v)), np.arange(0, len(v), 3)[:len(m)], m)
    med = lok(x)
    mad = lok(np.abs(x - med))
    z = (x - med) / (mad * 1.48 + 1.0)
    st = np.clip((x - 6) / 8, 0, 1) * np.clip((z - 1.0) / 2.5, 0, 1)
    pk, _ = find_peaks(st, height=0.15, distance=int(0.08 * RATE))
    imp = np.zeros(n)
    for i in pk:
        j = int(i / RATE * FPS)
        if j < n:
            imp[j] = max(imp[j], st[i])
    out = np.zeros(n)
    v, tau = 0.0, 1.0 * FPS
    for i in range(n):
        v = max(imp[i], v * np.exp(-1 / tau))
        out[i] = v
    E0 = resample(F["Eall"][0], RATE, n)
    portti = np.clip((E0 - 8) / 8, 0, 1) * (1 - 0.8 * np.clip(np.maximum(pizz, torvi), 0, 1))
    return np.clip(np.maximum(out * portti, pn_vanha), 0, 1)


def ryhmakanavat(p, F, n):
    """Soitinryhmäkanavat 30 fps (0..1). jouset_arco, jouset_pizz, kayratorvet ennallaan; puupuhaltimet, muut_vasket,
    patarummut uusittu (log-PANNs, torvi-portti, matalan kaistan transientit)."""
    ch, pr, pizz_ev, kirkas_n = ryhmakanavat_vanha(p, F, n)
    ch_vanha = {k: v.copy() for k, v in ch.items()}
    # puupuhaltimet: log-asteikko, 0,6 s maksimi + tasoitus (SED on harva)
    tot = 10 * np.log10((10 ** (F["Eall"][:3] / 10)).sum(0) + 1e-9)
    kovuus = resample(tot, RATE, n)
    hiljainen = np.clip((kovuus - (np.percentile(kovuus, 99) - 42)) / 14, 0, 1)   # PANNs ei ole luotettava lähes hiljaisuudessa
    # torvisoolo sekoittuu PANNsissa klarinettiin/puhaltimiin: vaimennus torvikanavalla; lähes hiljaisuudessa PANNs epäluotettava
    ch["puupuhaltimet"] = huippu_sileaksi(logn(pr["puupuhaltimet"], -4.2, -2.0)) * (1 - 0.7 * ch["kayratorvet"]) * (0.4 + 0.6 * hiljainen)
    # muut vaskit: trumpetti/pasuuna log-asteikolla, portti = ylittävätkö ne torven (torvisoolo ei saa laukaista)
    tp = np.maximum(pr["muut_vasket_raaka"], 0)
    horn = pr["torvi_raaka"]
    d = np.log10(tp + 1e-5) - np.log10(horn + 1e-5)
    portti = np.clip((tasoita(d, 0.5 * FPS) + 0.9) / 0.9, 0, 1)
    ch["muut_vasket"] = huippu_sileaksi(logn(tp, -3.8, -1.8) * portti) * hiljainen
    ch["patarummut"] = patarummut_kanava(p, F, n, ch_vanha["patarummut"], ch["jouset_pizz"], ch["kayratorvet"])
    return ch, pr, pizz_ev, kirkas_n, ch_vanha


def lyovat_tapahtumat(F, kaista, rise_db, drop_db, drop_s=0.25, isol_s=0.12):
    """Lyövän komponentin tapahtumat kaistalla: nousu >= rise_db ja vaimeneminen >= drop_db drop_s:ssä. -> (aika, nousu, vaimeneminen)."""
    from scipy.signal import find_peaks
    E = F["Ep"][kaista]
    isol = int(isol_s * RATE)
    dr = int(drop_s * RATE)
    nousu = E[isol:] - E[:-isol]
    nousu = np.concatenate([np.zeros(isol), nousu])
    pk, _ = find_peaks(E, distance=int(0.06 * RATE), prominence=rise_db * 0.6)
    ev = []
    for i in pk:
        if i + dr >= len(E) or i < isol:
            continue
        pre = E[i - isol:i - 2].min() if i - 2 > i - isol else E[i - 1]
        post = E[i + dr]
        rise, drop = E[i] - pre, E[i] - post
        if rise >= rise_db and drop >= drop_db:
            ev.append((i / RATE, rise, drop))
    return ev


def pizz_kanava(F, n, pizz_panns):
    ev = lyovat_tapahtumat(F, 1, rise_db=5.0, drop_db=9.0)
    ev += lyovat_tapahtumat(F, 2, rise_db=5.0, drop_db=9.0)
    ev.sort()
    x = np.zeros(n)
    for t, rise, drop in ev:
        i = int(t * FPS)
        if i < n:
            x[i] += min(rise, 15) / 15
    tiheys = tasoita(x, 3 * FPS) * 3 * FPS            # painotettu tapahtumamäärä ~3 s
    kan = norm(tiheys, 1.0, 98) * 0.8 + 0.2 * norm(pizz_panns, 0.01, 99.5)
    return np.clip(kan, 0, 1), ev


def perc_matala(F, n):
    ev = [e for e in lyovat_tapahtumat(F, 0, rise_db=22.0, drop_db=12.0, drop_s=0.4)
          if F['Ep'][0][int(e[0] * RATE)] > F['Ep'][1][int(e[0] * RATE)] + 2]
    x = np.zeros(n)
    for t, rise, drop in ev:
        i = int(t * FPS)
        if i < n:
            x[i] = max(x[i], min(rise, 20) / 20)
    # lyhyt häntä (isku elää ~0,6 s)
    out = np.zeros(n)
    tau = 0.5 * FPS
    v = 0.0
    for i in range(n):
        v = max(x[i], v * np.exp(-1 / tau))
        out[i] = v
    return out


def ryhmajaksot(ch, hi=0.45, lo=0.25, min_s=1.5, gap_s=1.0):
    res = {}
    for k in RYHMAT:
        x = tasoita(ch[k], 0.7 * FPS)
        mh = 0.55 if k in ("jouset_pizz", "patarummut") else hi
        ml = 0.30 if k in ("jouset_pizz", "patarummut") else lo
        res[k] = [{"alku": r(a, 2), "loppu": r(b, 2), "keskitaso": r(x[int(a * FPS):int(b * FPS)].mean(), 2),
                   "huippu": r(x[int(a * FPS):int(b * FPS)].max(), 2)}
                  for a, b in hyst(x, FPS, mh, ml, min_s, gap_s)]
    return res


# ---------------------------------------------------------------- B) rytmi
def onsetit(F, kesto):
    """Rytmiset iskukohdat lokaalisesti normalisoidusta onset-käyrästä."""
    from scipy.signal import find_peaks
    from scipy.ndimage import percentile_filter
    env = F["env"].astype(np.float64)
    lok = percentile_filter(env[::4], 90, size=int(8 * RATE / 4))
    lok = np.interp(np.arange(len(env)), np.arange(0, len(env), 4)[:len(lok)], lok)
    en = env / (lok + 0.15 * np.percentile(env, 90) + 1e-6)
    pk, _ = find_peaks(en, height=0.9, distance=int(0.06 * RATE), prominence=0.30)
    return pk / RATE, en[pk], en



def autokorr_piirteet(en, beats, i, W0=2, W1=4):
    """Onset-käyrän autokorrelaatio iskun i ympäriltä; lagit iskun pituuden L murto-osina. -> dict"""
    nb = len(beats)
    a_, b_ = beats[max(0, i - W0)], beats[min(nb - 1, i + W1)]
    seg = en[int(a_ * RATE):int(b_ * RATE)].astype(float)
    L = float(np.median(np.diff(beats[max(0, i - W0):min(nb, i + W1 + 1)]))) * RATE
    if len(seg) < 3 * L or L < 8:
        return None
    seg = seg - seg.mean()
    ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
    ac = ac / (ac[0] + 1e-9)
    def v(frac):
        c = int(round(frac * L))
        w = max(1, int(round(0.06 * frac * L)))
        lo, hi = max(1, c - w), min(len(ac) - 1, c + w + 1)
        return float(ac[lo:hi].max()) if hi > lo else 0.0
    return dict(a1=v(1.0), a2=v(2.0), h=v(0.5), t=max(v(1 / 3), v(2 / 3)), q=max(v(0.25), 0.0), q3=v(0.75))

def rytmi(p, F, ev, kesto, ch):
    t_on, v_on, en = onsetit(F, kesto)
    beats = np.array(ev["iskut"], dtype=float)
    bars = np.array(ev["tahdin_alut"], dtype=float)
    nb = len(beats)
    # onsetien vaihe iskun sisällä
    bi = np.clip(np.searchsorted(beats, t_on, side="right") - 1, 0, nb - 2)
    ok = (t_on >= beats[0] - 0.05) & (t_on < beats[-1])
    blen = beats[bi + 1] - beats[bi]
    ph = np.where(ok, (t_on - beats[bi]) / blen, np.nan)
    ph = np.where(ph < -0.2, np.nan, ph)
    ph[(t_on < beats[0]) & (t_on >= beats[0] - 0.05)] = 0
    pos = np.round(np.nan_to_num(ph, nan=0) * 12).astype(int) % 12
    luokka = np.where(np.isnan(ph), -1,
                      np.where(pos == 0, 0, np.where(np.isin(pos, [3, 6, 9]), 1, np.where(np.isin(pos, [4, 8]), 2, 3))))
    # beat-synkroninen profiili (12 lokeroa/isku) onset-käyrästä
    prof = np.zeros((nb - 1, 12))
    for i in range(nb - 1):
        a, b = beats[i], beats[i + 1]
        ts = a + (np.arange(12) + 0.5) / 12 * (b - a)
        prof[i] = np.interp(ts * RATE, np.arange(len(en)), en)
    rows = []
    W = 2
    dens = np.zeros(nb - 1)
    for i in range(nb - 1):
        lo, hi = beats[max(0, i - W)], beats[min(nb - 1, i + W + 1)]
        m = (t_on >= lo) & (t_on < hi) & (luokka >= 0)
        nbeats = (min(nb - 1, i + W + 1) - max(0, i - W))
        c = np.bincount(luokka[m], minlength=4)
        n_on = len(luokka[m])
        d = n_on / max(nbeats, 1)
        dens[i] = d
        off = c[1] + c[2]
        acf = autokorr_piirteet(en, beats, i)
        if acf is None:
            tf, dot, per = 0.0, False, 0.0
        else:
            trip, hal = max(acf["t"], 0), max(acf["h"], 0)
            tf = float(trip / (trip + hal + 1e-9)) if max(trip, hal) > 0.12 else 0.0
            dot = bool(acf["q"] > 0.15 and acf["q"] > 1.5 * max(acf["h"], acf["t"], 0.01))
            per = float(np.clip(max(acf["a1"], acf["a2"]), 0, 1))
        onfrac = c[0] / n_on if n_on else 0.0
        rows.append(dict(d=d, tf=tf, dot=bool(dot), onfrac=onfrac, per=per, off=int(off), c=c, acf=acf))
    # kuvio per isku
    lab = []
    for w in rows:
        d, tf = w["d"], w["tf"]
        if d < 0.5:
            L = "pitkät sävelet, ei pulssia"
        elif d < 1.35:
            L = "harva pulssi: yksi isku per isku" if w["onfrac"] > 0.55 else "harvat epäsäännölliset iskut"
        elif w["dot"] and d < 4:
            L = "pisteellinen kuvio"
        elif tf > 0.55 and d >= 1.5 and w["off"] >= 3:
            L = "trioliaaltoilu" if w["per"] >= 0.25 else "trioli-jako, heikko jaksollisuus"
        elif d < 2.6:
            L = "tasainen kaksijako"
        elif d < 5.0:
            L = "tasainen nelijako"
        elif d < 9.0:
            L = "nopea figuraatio (kahdeksanjako tai tiheämpi)"
        else:
            L = "tremolo tai erittäin nopea figuraatio (erittelemätön)"
        lab.append(L)
    # tasoitus: enemmistö 5 iskun ikkunassa, sitten alle 3 s jaksot liitetään naapuriin
    lab_s = []
    for i in range(len(lab)):
        w = lab[max(0, i - 2):i + 3]
        lab_s.append(max(set(w), key=lambda q: (w.count(q), q == lab[i])))
    seg = []
    for i, L in enumerate(lab_s):
        if seg and seg[-1]["kuvio"] == L:
            seg[-1]["i1"] = i
        else:
            seg.append(dict(kuvio=L, i0=i, i1=i))
    def kesto_s(s):
        return beats[min(s["i1"] + 1, nb - 1)] - beats[s["i0"]]
    changed = True
    while changed and len(seg) > 1:
        changed = False
        for k, s in enumerate(seg):
            if kesto_s(s) < 3.0:
                if k == 0:
                    nx = seg[1]
                    nx["i0"] = s["i0"]
                elif k == len(seg) - 1:
                    seg[k - 1]["i1"] = s["i1"]
                else:
                    a_, b_ = seg[k - 1], seg[k + 1]
                    tgt = a_ if kesto_s(a_) >= kesto_s(b_) else b_
                    if tgt is a_:
                        a_["i1"] = s["i1"]
                    else:
                        b_["i0"] = s["i0"]
                del seg[k]
                # yhdistä samanniminen peräkkäiset
                m = []
                for q in seg:
                    if m and m[-1]["kuvio"] == q["kuvio"]:
                        m[-1]["i1"] = q["i1"]
                    else:
                        m.append(q)
                seg = m
                changed = True
                break
    jaksot = []
    for s in seg:
        a, b = beats[s["i0"]], beats[min(s["i1"] + 1, nb - 1)]
        idx = range(s["i0"], s["i1"] + 1)
        d = float(np.median([rows[i]["d"] for i in idx]))
        tf = float(np.mean([rows[i]["tf"] for i in idx]))
        per = float(np.mean([rows[i]["per"] for i in idx]))
        onf = float(np.mean([rows[i]["onfrac"] for i in idx]))
        osti = per >= 0.20 and d >= 0.9
        # synkooppi: osuus epäiskuista voimakkaista onseteista
        m = (t_on >= a) & (t_on < b) & (luokka >= 0)
        sync = float(np.mean((luokka[m] >= 1) & (v_on[m] > np.median(v_on)))) if m.sum() >= 4 else 0.0
        kuv = s["kuvio"]
        if osti and d >= 1.35:
            kuv += " (ostinato-ehdokas: kuvio toistuu iskusta toiseen, heikko)"
        # varmuus: kesto, onset-määrä, tempon luotettavuus
        n_on = int(m.sum())
        pul = 0.0
        vars_ = "hyvä" if (b - a) >= 8 and n_on >= 12 and per >= 0.45 else ("kohtalainen" if (b - a) >= 4 and n_on >= 5 else "heikko")
        if "pitkät" in kuv:
            vars_ = "kohtalainen" if (b - a) >= 4 else "heikko"
        jaksot.append({"alku": r(a, 2), "loppu": r(b, 2), "kuvio": kuv, "iskuja_per_isku": r(d, 2),
                       "trioli_osuus": r(tf, 2), "iskulla_osuus": r(onf, 2), "jaksollisuus": r(per, 2),
                       "ostinato": bool(osti), "synkooppi_osuus": r(sync, 2),
                       "tremolo_epailtava": bool(d >= 9.0), "varmuus": vars_})
    vaihdot = []
    for a_, b_ in zip(jaksot, jaksot[1:]):
        da, db = max(a_["iskuja_per_isku"], 0.2), max(b_["iskuja_per_isku"], 0.2)
        v = 0.5 * min(abs(np.log2(db / da)) / 2, 1) + 0.25 * (abs(a_["trioli_osuus"] - b_["trioli_osuus"]) > 0.3) \
            + 0.25 * (a_["ostinato"] != b_["ostinato"])
        vaihdot.append({"aika": b_["alku"], "mista": a_["kuvio"], "mihin": b_["kuvio"], "voima": r(np.clip(v + 0.15, 0, 1), 2),
                        "iskuja_per_isku": [a_["iskuja_per_isku"], b_["iskuja_per_isku"]]})
    return jaksot, vaihdot, dict(t_on=t_on, v_on=v_on, ph=ph, pos=pos, luokka=luokka, beats=beats, bars=bars, dens=dens, rows=rows)


def rytmikanavat(jaksot, vaihdot, n, beats, dens, rows):
    t = np.arange(n) / FPS
    bt = beats[:-1]
    d = np.interp(t, bt, dens)
    tiheys = np.clip(np.log2(1 + d) / np.log2(1 + 9.0), 0, 1)
    tf = np.interp(t, bt, [w["tf"] if w["off"] >= 3 else 0 for w in rows])
    per = np.interp(t, bt, [w["per"] if w["d"] >= 0.9 else 0 for w in rows])
    osti = np.zeros(n)
    for j in jaksot:
        a, b = int(j["alku"] * FPS), int(j["loppu"] * FPS)
        if j["ostinato"]:
            osti[a:b] = np.maximum(osti[a:b], np.clip(j["jaksollisuus"], 0, 1))
    osti = tasoita(osti, 0.5 * FPS)
    vaihto = np.zeros(n)
    tau = 0.9 * FPS
    imp = np.zeros(n)
    for v in vaihdot:
        i = int(v["aika"] * FPS)
        if i < n:
            imp[i] = max(imp[i], v["voima"])
    cur = 0.0
    for i in range(n):
        cur = max(imp[i], cur * np.exp(-1 / tau))
        vaihto[i] = cur
    return dict(rytmi_tiheys=tasoita(tiheys, 0.4 * FPS), rytmi_trioli=tasoita(np.clip(tf, 0, 1), 0.7 * FPS),
                rytmi_ostinato=osti, rytmi_vaihto=vaihto)


# ---------------------------------------------------------------- C) aksentit
def aksenttilajit(ev, F, ch, pr, R, jaksot):
    from scipy.signal import find_peaks
    Eall, Eh, Ep = F["Eall"], F["Eh"], F["Ep"]
    f = np.fft.rfftfreq(NFFT, 1 / SR)
    ak = ev["aksentit"]
    beats, bars = R["beats"], R["bars"]
    voimat = np.array([a.get("voima01", 0) for a in ak if a.get("selva")])
    p60 = float(np.percentile(voimat, 60))
    out = []
    sel_t = np.array([a["t"] for a in ak if a.get("selva")])
    nF = Eall.shape[1]
    for idx, a in enumerate(ak):
        if not a.get("selva"):
            continue
        t = a["t"]
        i = int(round(t * RATE))
        if i < 3 or i + int(0.4 * RATE) >= nF:
            continue
        pre = Eall[:, max(0, i - int(0.15 * RATE)):i - 1].mean(1)
        post = Eall[:, i:i + int(0.08 * RATE) + 1].max(1)
        rise = post - pre
        late = Eall[:, i + int(0.30 * RATE)]
        drop = post - late
        bandsr = rise
        n_bands = int((bandsr >= 3.5).sum())
        # rekisteri: nousun painopiste kaistojen keskitaajuuksilla (log)
        mids = np.log2(np.array([100, 620, 3000, 9000]))
        wts = np.clip(rise, 0, None) + 1e-6
        reg_c = float(2 ** (wts * mids).sum() / 1 if False else 2 ** ((wts * mids).sum() / wts.sum()))
        rek = "matala" if reg_c < 330 else ("keski" if reg_c < 1800 else "korkea")
        # vaimeneminen: lyövän komponentin osuus
        perc_share = float(Ep[1:3, i:i + int(0.08 * RATE) + 1].max() - Eh[1:3, i:i + int(0.08 * RATE) + 1].max())
        j = min(int(t * FPS), len(ch["jouset_arco"]) - 1)
        grp = {k: float(ch[k][j]) for k in RYHMAT}
        brass = max(grp["kayratorvet"], grp["muut_vasket"])
        v01 = a.get("voima01", 0)
        # laji
        if n_bands >= 4 and v01 >= 0.35:
            laji, varm = "tutti-isku", min(1.0, 0.5 + 0.1 * n_bands)
        elif drop[1] >= 5 and rek == "matala" and (grp["patarummut"] > 0.2 or (Ep[0, i:i + 8].max() - Ep[1, i:i + 8].max()) > 3):
            laji, varm = "patarumpu", 0.5 + 0.3 * (grp["patarummut"] > 0.25)
        elif drop[1] >= 6 and perc_share > -2 and rek != "matala" and n_bands <= 3:
            laji, varm = "pizzicato", 0.4 + 0.3 * (grp["jouset_pizz"] > 0.35)
        elif brass >= max(grp["jouset_arco"], grp["puupuhaltimet"]) and brass > 0.3:
            laji, varm = "vaski-sforzato", 0.35 + 0.4 * brass
        elif grp["puupuhaltimet"] >= grp["jouset_arco"] and grp["puupuhaltimet"] > 0.3:
            laji, varm = "puupuhallin", 0.3 + 0.4 * grp["puupuhaltimet"]
        else:
            laji, varm = "jousiaksentti", 0.3 + 0.4 * grp["jouset_arco"]
        # isku vs isku: vaihe
        k = int(np.clip(np.searchsorted(beats, t, side="right") - 1, 0, len(beats) - 2))
        bl = beats[k + 1] - beats[k]
        phase = (t - beats[k]) / bl if t >= beats[0] else 0.0
        dist = min(phase, 1 - phase) * bl
        iskulla = dist <= 0.1 * bl or dist <= 0.04
        tahdin = bool(len(bars) and np.min(np.abs(bars - t)) <= max(0.06, 0.1 * bl))
        sync = False
        if not iskulla and 0.2 <= phase <= 0.8 and v01 >= p60:
            near_beat = sel_t[(np.abs(sel_t - beats[k]) <= 0.12 * bl) | (np.abs(sel_t - beats[k + 1]) <= 0.12 * bl)]
            sync = len(near_beat) == 0
        out.append({"indeksi": idx, "t": a["t"], "laji": laji, "laji_varmuus": r(varm, 2), "rekisteri": rek,
                    "rekisteri_hz": r(reg_c, 0), "voima": r(v01, 3), "nousu_db": r(float(rise.max()), 1),
                    "vaimeneminen_db": r(float(drop[1]), 1), "kaistoja_nousi": n_bands,
                    "paikka": "iskulla" if iskulla else "iskujen_valissa", "tahdin_alku": tahdin,
                    "iskun_vaihe": r(phase, 2), "synkooppi": bool(sync),
                    "ryhmat": {k_: r(v_, 2) for k_, v_ in grp.items()}})
    return out


# ---------------------------------------------------------------- tarkistus tunnettuja kohtia vasten
def tarkistus(ch, ev_pizz, ev, aks_out):
    def ka(k, a, b):
        return float(ch[k][int(a * FPS):int(b * FPS)].mean())
    def muu(k, a, b):
        x = ch[k].copy()
        x[int(a * FPS):int(b * FPS)] = np.nan
        return float(np.nanmean(x))
    res = {}
    res["kayratorvi_teema3_89_115"] = {"sisalla": r(ka("kayratorvet", 89, 115), 2), "muualla_keskiarvo": r(muu("kayratorvet", 89, 115), 2)}
    res["pizz_388_413"] = {"sisalla": r(ka("jouset_pizz", 388, 413), 2), "muualla_keskiarvo": r(muu("jouset_pizz", 388, 413), 2)}
    res["vaskiteema_kertaus_438_470"] = {"torvet": r(ka("kayratorvet", 438, 470), 2), "muut_vasket": r(ka("muut_vasket", 438, 470), 2),
                                         "muualla_torvet": r(muu("kayratorvet", 438, 470), 2)}
    res["fff_673_711"] = {k: r(ka(k, 673, 711), 2) for k in RYHMAT}
    res["tutti_isku_119_122"] = {k: r(ka(k, 119, 122), 2) for k in RYHMAT}
    res["paaaihe_30_40"] = {k: r(ka(k, 30, 40), 2) for k in ("patarummut", "puupuhaltimet", "muut_vasket")}
    res["alku_klarinetit_7_16"] = {"puupuhaltimet": r(ka("puupuhaltimet", 7, 16), 2)}
    res["kooda_526_725"] = {k: r(ka(k, 526, 725), 2) for k in ("puupuhaltimet", "muut_vasket", "patarummut")}
    res["vastakohta_torvisoolo_93_105"] = {k: r(ka(k, 93, 105), 2) for k in RYHMAT}
    res["vastakohta_hiljainen_loppu_735_770"] = {k: r(ka(k, 735, 770), 2) for k in RYHMAT}
    return res



def kartta(p, ch, jaks, jaksot, vaihdot, rk, ev):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(ch["jouset_arco"])
    t = np.arange(n) / FPS
    kesto = n / FPS
    fig, ax = plt.subplots(len(RYHMAT) + 3, 1, figsize=(34, 14), sharex=True,
                           gridspec_kw={"height_ratios": [1] * len(RYHMAT) + [1, 1.3, 1]})
    vari = {"jouset_arco": "#3b6fb6", "jouset_pizz": "#2aa198", "puupuhaltimet": "#6a9f3a", "kayratorvet": "#c0392b",
            "muut_vasket": "#d68910", "patarummut": "#6c3483"}
    for a, k in zip(ax, RYHMAT):
        a.fill_between(t, 0, tasoita(ch[k], 0.5 * FPS), color=vari[k], alpha=0.55, lw=0)
        for s in jaks[k]:
            a.axvspan(s["alku"], s["loppu"], ymin=0.92, ymax=1, color=vari[k])
        a.set_ylim(0, 1)
        a.set_ylabel(k, rotation=0, ha="right", va="center", fontsize=11)
    for a in ax:
        for x0, x1, nm in [(89, 115, "torvi-teema"), (388, 413, "pizz"), (438, 470, "vaski-kertaus"), (673, 711, "fff")]:
            a.axvspan(x0, x1, color="#999", alpha=0.12, lw=0)
    ax[0].text(102, 1.05, "teema 3 (torvi)", ha="center", fontsize=9)
    ax[1].text(400, 1.05, "pizz 6:28-6:53", ha="center", fontsize=9)
    ax[2].text(454, 1.05, "vaskikertaus", ha="center", fontsize=9)
    ax[3].text(692, 1.05, "fff", ha="center", fontsize=9)
    a = ax[len(RYHMAT)]
    a.plot(t, rk["rytmi_tiheys"], color="k", lw=1)
    a.fill_between(t, 0, rk["rytmi_ostinato"], color="#e67e22", alpha=0.5, lw=0)
    a.plot(t, rk["rytmi_trioli"], color="#8e44ad", lw=1)
    a.set_ylabel("tiheys (musta)\nostinato (oranssi)\ntrioli (violetti)", rotation=0, ha="right", va="center", fontsize=10)
    a.set_ylim(0, 1)
    a = ax[len(RYHMAT) + 1]
    nimet = sorted({j["kuvio"].split(" (ostinato")[0] for j in jaksot})
    cm = plt.get_cmap("tab20")
    for j in jaksot:
        k = nimet.index(j["kuvio"].split(" (ostinato")[0])
        a.axvspan(j["alku"], j["loppu"], ymin=0.05 + 0.9 * k / max(len(nimet), 1), ymax=0.05 + 0.9 * (k + 1) / max(len(nimet), 1),
                  color=cm(k % 20), alpha=0.9 if j["varmuus"] != "heikko" else 0.45)
    for k, nm in enumerate(nimet):
        a.text(kesto + 4, 0.05 + 0.9 * (k + 0.5) / len(nimet), nm, fontsize=8, va="center", color=cm(k % 20))
    a.set_yticks([])
    a.set_ylabel("rytmikuvio", rotation=0, ha="right", va="center", fontsize=11)
    a = ax[len(RYHMAT) + 2]
    for v in vaihdot:
        a.vlines(v["aika"], 0, v["voima"], color="#c0392b", lw=2)
    a.set_ylim(0, 1)
    a.set_ylabel("vaihtokohdat\n(voima)", rotation=0, ha="right", va="center", fontsize=10)
    a.set_xlim(0, kesto)
    a.set_xticks(np.arange(0, kesto, 30))
    a.set_xlabel("aika s (soundtrack.wav)")
    fig.suptitle("Kullervo I: soitinryhmat (PANNs + HPSS), rytmikuviot, vaihtokohdat. Harmaa = tunnetut kohdat. Tyhja kaista = ei mitattu lasnaoloa.", fontsize=13)
    fig.tight_layout(rect=(0.06, 0, 0.86, 0.97))
    out = ROOT / "runs" / "soittimet" / "kartta.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=60)
    plt.close(fig)

# ---------------------------------------------------------------- kirjoitus
def kirjoita(p, ch, meta):
    names = list(ch.keys())
    n = len(ch[names[0]])
    M = np.stack([np.clip(ch[k], 0, 1) for k in names], 1).astype("<f4")
    (ROOT / "build" / p / "soitin.f32").write_bytes(M.tobytes())
    kuv = meta
    j = {"fps": FPS, "frames": n, "kesto_s": n / FPS, "kanavia": len(names),
         "kanavat": [{"nimi": k, "kuvaus": kuv[k], "min": 0, "max": 1} for k in names]}
    (ROOT / "build" / p / "soitin.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")


KUVAUS = {
    "jouset_arco": "jousten (arco) läsnäolo 0..1, PANNs Cnn14 SED (Bowed string/Violin/Cello/Double bass/String section) normalisoitu p98:aan; kohtalainen",
    "jouset_pizz": "pizzicato-tyyppisten lyövien tapahtumien (HPSS-lyövä komponentti, nopea vaimeneminen keski/korkea kaista) tiheys 3 s, + PANNs Pizzicato; heikko-kohtalainen",
    "puupuhaltimet": "puupuhaltimien läsnäolo 0..1: PANNs Flute/Clarinet/Woodwind log10-asteikolla (-4,2..-2,0), 0,6 s maksimi, vaimennus torvikanavalla ja hiljaisuudessa; heikko, lähes aina >0 (tutissa mallin todennäköisyydet ovat 1e-4), oboe/fagotti puuttuvat luokista",
    "kayratorvet": "käyrätorvien läsnäolo 0..1 (PANNs French horn + pimeän vakaan spektrin tuki); kohtalainen soolossa, heikko tutissa",
    "muut_vasket": "trumpetit ja pasuunat: PANNs Trumpet/Trombone log10-asteikolla (-3,8..-1,8) x portti (ylittävätkö ne French hornin; torvisoolo ei laukaise) x hiljaisuusportti; heikko-kohtalainen, torvi/pasuuna-erottelu tutissa arvaus",
    "patarummut": "matalan (40-1500 Hz) energian äkilliset nousut (>= 6 dB / 70 ms, z-arvo vs. 4 s konteksti) 1,0 s häntä, vaimennus hiljaisuudessa sekä pizz- ja torvikanavalla, max PANNs Timpani/Bass drum -vahva-ilmaisin; EI erota patarumpua matalasta iskusta yleensä; heikko",
    "rytmi_tiheys": "onsetien tiheys per isku (beat_this), log-asteikko 0..1 (1 = >= 9 per isku)",
    "rytmi_trioli": "trioli-osuus epäiskuista onseteista (0 tasajako, 1 trioli); heikko",
    "rytmi_ostinato": "ostinato läsnä: isku-profiilien toistuvuus (jaksollisuus) kun iskutiheys >= 0,9 per isku; kohtalainen",
    "rytmi_vaihto": "rytmikuvion vaihtokohta: pulssi 1 = suuri vaihto, 0,9 s vaimenemisaika",
}


# ---------------------------------------------------------------- triangeli, lautaset, pizz-vuorottelu (--lyomat)
# Ajo: .venv\Scripts\python.exe -I analysis\soittimet_rytmi.py kullervo1 --lyomat
# Lisää tapahtumat_<p>.json:iin avaimet `triangeli`, `lautaset`, `pizz_vuoro` (muut avaimet koskemattomia).
# Menetelmä (todennettu spektrogrammeilla runs/analyysi/lyomat/*.png, Spano/Atlanta-levytys):
#  - triangeli: kapeat pysyvät viivat 5,5-16 kHz. Viivasapluuna otetaan selvästä triangelitremolosta (TRI_REF) ja mitataan
#    kehyksittäin sapluunabinien taso miinus viereisten binien taso (dB). Jakso = pisteytys > 4 dB (hystereesi 2 dB).
#    Yksittäiset lyönnit jakson sisällä = 10-20 kHz -energian äkilliset nousut (>= 7 dB).
#  - lautaset: 10-20 kHz:n "laaksokynnys" (15. persentiili binien yli, eli harmonisten viivojen välinen kohina) nousee >= 28 dB
#    voimakkaasta kontekstista (ei hiljaisuudesta: tutti-sisääntulot hiljaisuuden jälkeen ovat harmonisia, eivät lautasia).
#  - pizz_vuoro: lyövä jäännös (spektri miinus 0,35 s mediaani) 1,2-5 kHz, huiput; luokka A = iskulla, B = iskujen välissä
#    (paikallinen vaihe, jakso P ~ 0,43 s). Rekisteri ei erottanut ryhmiä, joten luokka on VAIHE, ei soitinryhmä.
TRI_REF = (345.0, 351.5)      # selvä triangelitremolo tälle levytykselle (uudella levytyksellä tarkista spektrogrammista)
PIZZ_ALUE = (391.0, 420.0)   # E-duuripedaali alkaa lautasen (388,05) vaimennuttua; ennen sitä ei pizzicatoja


def _stft_piirteet(y, sr, sel, near, nf=8192, hop=1024, chunk_s=60):
    import librosa
    fps = sr / hop
    f = librosa.fft_frequencies(sr=sr, n_fft=nf)
    hi = (f > 9000) & (f < 19500)
    b1 = (f >= 10000) & (f < 20000)
    sc, E, V = [], [], []
    n = len(y)
    step = int(chunk_s * sr) // hop * hop
    for s0 in range(0, n, step):
        seg = y[s0:min(n, s0 + step + nf)]
        S = np.abs(librosa.stft(seg, n_fft=nf, hop_length=hop, center=False)).astype(np.float32)
        S = S[:, : step // hop] if s0 + step < n else S
        L = 20 * np.log10(S + 1e-9)
        sc.append(L[sel].mean(0) - L[near].mean(0))
        E.append(10 * np.log10((S[b1] ** 2).sum(0) + 1e-12))
        V.append(np.percentile(L[hi], 15, axis=0))
    t = (np.arange(sum(len(x) for x in E)) * hop + nf / 2) / sr   # kehyksen keskikohta
    return t, np.concatenate(sc), np.concatenate(E), np.concatenate(V), fps, f


def _tarkenna_isku(y, sr, t0, lo=6000, hi=20000, ikkuna=0.25, nf=1024, hop=128):
    """Tarkka alkuhetki: 6-20 kHz -energia ylittää 40 % nousustaan t0 +- ikkuna s:n sisällä."""
    import librosa
    a = max(0, int((t0 - ikkuna) * sr)); b = min(len(y), int((t0 + ikkuna) * sr))
    S = np.abs(librosa.stft(y[a:b], n_fft=nf, hop_length=hop, center=True))
    f = librosa.fft_frequencies(sr=sr, n_fft=nf)
    e = 10 * np.log10((S[(f >= lo) & (f < hi)] ** 2).sum(0) + 1e-12)
    base = float(np.median(e[: max(3, len(e) // 3)])); kp = int(np.argmax(e))
    # ensimmäinen kehys, joka ylittää 40 % noususta pohjatasosta huippuun (kestää hitaan alkeen, ei tartu kohinaan)
    nousu = e[:kp + 1] > base + 0.4 * (e[kp] - base)
    k = int(np.argmax(nousu)) if nousu.any() else kp
    return a / sr + k * hop / sr


def lyomat_tapahtumat(p):
    import soundfile as sf
    from scipy.ndimage import median_filter, binary_dilation, uniform_filter1d
    from scipy.signal import find_peaks
    import librosa
    wav = ROOT / "build" / p / "soundtrack.wav"
    y, sr = sf.read(str(wav), always_2d=True)
    y = y.mean(1).astype(np.float32)
    nf, hop = 8192, 1024
    f = librosa.fft_frequencies(sr=sr, n_fft=nf)
    # --- viivasapluuna selvästä triangelitremolosta
    a, b = int(TRI_REF[0] * sr), int(TRI_REF[1] * sr)
    S = np.abs(librosa.stft(y[a:b], n_fft=nf, hop_length=hop, center=False))
    M = (20 * np.log10(S + 1e-9)).mean(1)
    m = (f > 5500) & (f < 16000)
    sel = m & ((M - median_filter(M, size=41)) > 6)
    near = binary_dilation(sel, iterations=6) & m & ~binary_dilation(sel, iterations=2)
    t, sc, E, V, fps, f = _stft_piirteet(y, sr, sel, near, nf, hop)
    w = int(0.3 * fps)
    prevE = np.array([E[max(0, i - w):i].min() if i > 0 else E[0] for i in range(len(E))])
    riseE = np.array([E[i:i + 3].max() - prevE[i] for i in range(len(E))])
    prevV = np.array([V[max(0, i - w):i].min() if i > 0 else V[0] for i in range(len(V))])
    riseV = np.array([V[i:i + 4].max() - prevV[i] for i in range(len(V))])

    # --- triangeli: jaksot
    s = uniform_filter1d(sc, 5)
    on = False; jaksot = []
    for i, v in enumerate(s):
        if not on and v > 4:
            on = True; i0 = i
        elif on and v < 2:
            on = False; jaksot.append((i0, i))
    if on:
        jaksot.append((i0, len(s) - 1))
    jaksot = [(i0, i1) for i0, i1 in jaksot if t[i1] - t[i0] >= 1.5]
    tri = []
    for i0, i1 in jaksot:
        ta = t[i0]   # sapluunapisteytyksen nousu (kehys 21 ms); hidas alku, ei tarkennusta
        k = sc[i0:i1].mean()
        tri.append({"t": r(ta), "voima01": r(min(1.0, k / 15)), "varmuus": r(min(1.0, k / 10)), "jakso_loppu": r(t[i1]), "laji": "jakso"})
        # yksittäiset lyönnit jakson sisällä
        pk, _ = find_peaks(riseE[i0:i1], height=7, distance=int(0.3 * fps))
        for j in pk:
            tt = t[i0 + j]
            if tt - ta < 0.4:
                continue
            tt = _tarkenna_isku(y, sr, tt, lo=9000, hi=20000, ikkuna=0.15)
            tri.append({"t": r(tt), "voima01": r(min(1.0, riseE[i0 + j] / 22)), "varmuus": r(min(0.7, 0.3 + riseE[i0 + j] / 40)), "laji": "isku"})
    tri.sort(key=lambda x: x["t"])

    # --- lautaset
    laut = []
    pk, _ = find_peaks(riseV, height=28, distance=int(1.0 * fps))
    for i in pk:
        if prevE[i] < -8:          # hiljaisuudesta: ei lautanen (harmoninen tutti-sisääntulo)
            continue
        tt = _tarkenna_isku(y, sr, t[i], lo=6000, hi=20000, ikkuna=0.25)
        laut.append({"t": r(tt), "voima01": r(min(1.0, riseV[i] / 42)), "varmuus": r(0.9 if riseV[i] >= 32 else 0.75)})

    # --- pizz-vuorottelu
    pz = pizz_vuoro(y, sr, PIZZ_ALUE)
    return tri, laut, pz


def pizz_vuoro(y, sr, alue):
    import librosa
    from scipy.ndimage import median_filter
    from scipy.signal import find_peaks
    a, b = alue
    seg = y[int(max(0, a - 1) * sr): int((b + 1) * sr)]
    nf, hop = 2048, 256
    S = np.abs(librosa.stft(seg, n_fft=nf, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=nf); fps = sr / hop
    L = 20 * np.log10(S + 1e-9)
    R = np.maximum(L - median_filter(L, size=(1, int(0.35 * fps) | 1)), 0)
    t = max(0, a - 1) + np.arange(L.shape[1]) / fps
    hf = R[(f > 1200) & (f < 5000)].mean(0)
    pk, _ = find_peaks(hf, height=3.0, distance=int(0.15 * fps))
    pk = [i for i in pk if a <= t[i] <= b]
    if len(pk) < 8:
        return []
    ts = np.array([t[i] for i in pk]); hs = np.array([hf[i] for i in pk])
    dts = np.diff(ts); P = float(np.median(dts[(dts > 0.36) & (dts < 0.5)])) if ((dts > 0.36) & (dts < 0.5)).any() else 0.43
    out = []
    for k, tt in enumerate(ts):
        near = (np.abs(ts - tt) <= 3.0) & (hs >= 4.5)
        if near.sum() < 3:
            near = np.abs(ts - tt) <= 3.0
        ph = np.exp(2j * np.pi * ts[near] / P)
        ref = np.angle((ph * hs[near]).sum()) / (2 * np.pi) * P
        d = ((tt - ref) / P + 0.5) % 1 - 0.5            # -0,5..0,5 jaksoa
        out.append({"t": r(tt), "luokka": "A" if abs(d) < 0.25 else "B", "voima01": r(min(1.0, hs[k] / 8)), "varmuus": r(min(0.8, max(0.2, (hs[k] - 2.5) / 5)))})
    return out


def kirjoita_lyomat(p):
    tri, laut, pz = lyomat_tapahtumat(p)
    tp = ROOT / "annotations" / f"tapahtumat_{p}.json"
    ev = json.loads(tp.read_text(encoding="utf-8"))
    ev["triangeli"] = tri; ev["lautaset"] = laut; ev["pizz_vuoro"] = pz
    tp.write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding="utf-8")
    print("triangeli", len(tri), "(jaksoja", sum(1 for x in tri if x["laji"] == "jakso"), ") lautaset", len(laut), "pizz_vuoro", len(pz))
    for x in tri:
        if x["laji"] == "jakso":
            print("  jakso", x)
    for x in laut:
        print("  lautanen", x)


def main():
    p = next((a for a in sys.argv[1:] if not a.startswith("--")), "kullervo1")
    uusi = "--uusi" in sys.argv
    if "--lyomat" in sys.argv:
        kirjoita_lyomat(p)
        return
    panns_aja(p)
    ev = json.loads((ROOT / "annotations" / f"tapahtumat_{p}.json").read_text(encoding="utf-8"))
    F = piirteet(p, uusi)
    kesto = ev["kesto_s"]
    n = int(kesto * FPS)
    ch, pr, pizz_ev, _, ch_vanha = ryhmakanavat(p, F, n)
    jaks = ryhmajaksot(ch)
    jaksot, vaihdot, R = rytmi(p, F, ev, kesto, ch)
    rk = rytmikanavat(jaksot, vaihdot, n, R["beats"], R["dens"], R["rows"])
    aks = aksenttilajit(ev, F, ch_vanha, pr, R, jaksot)
    tark = tarkistus(ch, pizz_ev, ev, aks)
    # --- tiedostot
    ohje_s = ("Soitinryhmät: PANNs Cnn14 SED (koko miksistä, 32 kHz, 100 Hz kehykset; AudioSet-luokat ryhmiksi, ryhmän maksimi) "
              "normalisoituna ryhmän p98-99-arvoon (absoluuttiset todennäköisyydet ovat orkesterilla matalia, joten kanava on SUHTEELLINEN "
              "läsnäolo: 1 = ryhmän selkein kohta tässä äänitteessä). Tuki: HPSS-lyövä komponentti (pizzicato, patarummut: tapahtuma, jonka "
              "lyövä energia nousee >= 5-7 dB ja vaimenee >= 6-9 dB 0,25-0,4 s:ssa), 1,5-6 kHz-osuus ja onset-tasaisuus (torvi). "
              "Hystereesi 0,45/0,25 (pizz, patarummut 0,55/0,30), aukot < 1 s täytetään, minimikesto 1,5 s. "
              "Kantaja-jakso = ryhmä on selvästi läsnä, ei yksinoikeutta: useita ryhmiä voi soida yhtä aikaa. "
              "LUOTETTAVUUS: katso luotettavuus-kenttä. Mittaus ei ole kuuntelua. AudioSetissä ei ole oboe/fagotti-luokkia; PANNs on opetettu "
              "YouTube-klippeihin, ei orkesterisektioihin.")
    luot = {
        "jouset_arco": {"taso": "kohtalainen", "miksi": "Violin/Bowed string -luokat reagoivat johdonmukaisesti; jouset ovat lähes aina mukana, joten 'jouset' vs 'ei jousia' erottaa paremmin kuin 'jouset johtavat'."},
        "jouset_pizz": {"taso": "heikko", "miksi": "PANNs Pizzicato ei laukea juuri koskaan (max 0,02); tapahtumapohjainen HPSS-tunnistus ei erota pizzicatoa staccatosta tai puupuhaltimen artikulaatiosta."},
        "puupuhaltimet": {"taso": "heikko", "miksi": "huilu/klarinetti-luokat vain; oboe ja fagotti puuttuvat; tutissa mallin todennäköisyys on lähellä pohjaa, joten kanava on log-asteikolla lähes aina >0 eikä erota selvästi 'puhaltimet soivat' ja 'eivät soi'."},
        "kayratorvet": {"taso": "kohtalainen (soolo), heikko (tutti)", "miksi": "French horn -luokka löytää 89-115 s teeman; tutissa vaski sekoittuu muihin."},
        "muut_vasket": {"taso": "heikko-kohtalainen", "miksi": "Trumpet/Trombone-luokat ovat tutissa 1e-3..1e-2 (log-asteikko tekee ne näkyviksi); torvi vs. pasuuna/trumpetti erotetaan vain portilla (suhde PANNs-torviin), tutissa arvaus; vahvistamaton kuulemalla."},
        "patarummut": {"taso": "heikko (iskut, ei jatkuva)", "miksi": "Demucs-drums-stemmi on orkesterilla tyhjä (paitsi 388 s) ja PANNs Timpani/Bass drum on ~0 tutissa; kanava on kontekstiin suhteutettu matalan kaistan iskuilmaisin: patarumpu, bassoisku, matala pizz ja tutti-isku sekoittuvat, jatkuvaa rullaa ei tunnisteta."},
        "rytmi": {"taso": "kohtalainen", "miksi": "perustuu beat_this-iskuihin (tempo elää; rubaton aikana vaihe heittelee) ja onset-käyrään; tasajako/trioli-erottelu hyvä vain kun isku-ruudukko pitää."},
        "aksenttilajit": {"taso": "heikko-kohtalainen", "miksi": "laji johdetaan kaistojen noususta, vaimenemisesta ja ryhmäkanavista; tutti ja patarumpu luotettavimmat."},
    }
    ohje_s += (" RYTMI: beat_this-iskujen suhteen, onset-käyrän tiheys per isku + autokorrelaatio (jako 2/3/4, pisteellinen, ostinato-ehdokas); "
               "'isku' = beat_this-isku, ei välttämättä neljäsosa; luokittelu meluinen, erottuu käytännössä harva/kaksijako/nelijako. "
               "LUKU: jaksot[ryhmä] = ryhmä selvästi läsnä; rytmi_jaksot = kuvio, iskuja_per_isku, varmuus; rytmin_vaihdot = aika, mistä, mihin, voima. "
               "Aksenttien lajit: tapahtumat_<p>.json aksentit[indeksi].soitinlaji ym.")
    soit = {"_ohje": ohje_s, "luotettavuus": luot, "tarkistus": tark, "jaksot": jaks, "rytmi_jaksot": jaksot, "rytmin_vaihdot": vaihdot}
    (ROOT / "annotations" / f"soitinryhmat_{p}.json").write_text(json.dumps(soit, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    lj = Counter(a["laji"] for a in aks)
    tp = ROOT / "annotations" / f"tapahtumat_{p}.json"
    ev_nyt = json.loads(tp.read_text(encoding="utf-8"))
    bak = ROOT / "build" / p / "tapahtumat_ennen_soitinlajia.json"
    if not bak.exists():
        bak.write_bytes(tp.read_bytes())
    evl = json.loads(bak.read_text(encoding="utf-8"))   # aina puhtaasta varmuuskopiosta
    for k in ("triangeli", "lautaset", "pizz_vuoro"):     # --lyomat-avaimet säilyvät
        if k in ev_nyt:
            evl[k] = ev_nyt[k]
    n0 = len(evl["aksentit"])
    for x in aks:
        o = evl["aksentit"][x["indeksi"]]
        assert abs(o["t"] - x["t"]) < 1e-9
        o["soitinlaji"] = x["laji"]; o["soitinlaji_varmuus"] = x["laji_varmuus"]
        o["rekisteri"] = x["rekisteri"]; o["paikka"] = x["paikka"]; o["synkooppi"] = x["synkooppi"]
    assert len(evl["aksentit"]) == n0
    tp.write_text(json.dumps(evl, ensure_ascii=False, indent=1), encoding="utf-8")
    print("aksentteja ennen/jälkeen", n0, len(evl["aksentit"]), "lisätiedot", len(aks))
    kan = {k: ch[k] for k in RYHMAT}
    kan.update(rk)
    kirjoita(p, kan, KUVAUS)
    kartta(p, ch, jaks, jaksot, vaihdot, rk, ev)
    print("valmis:", p, "ryhmäjaksoja", {k: len(v) for k, v in jaks.items()}, "rytmijaksoja", len(jaksot), "vaihtoja", len(vaihdot), "aksentteja", len(aks))
    print(json.dumps(tark, ensure_ascii=False, indent=1))
    print(dict(lj))


if __name__ == "__main__":
    main()
