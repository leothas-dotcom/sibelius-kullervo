r"""Cuet: kaikki musiikin tapahtumat äänestä (iskut, tempo, dynamiikka, tekstuuri).

Kutsutaan putki.py:n lopussa (sama ajo) tai erikseen valmiista buildista ilman Demucsia:
  .venv\Scripts\python.exe -I analysis\putki.py mono1 --cuet      (lukee build/mono1/{soundtrack.wav, stems/})

Mitä tämä tekee (docs/tyokalut.md §3-§4):
  aksentit      monikaistainen iskuntunnistus: orkesteri- ja laulustemmi viidessä kaistassa (spektrivuo + energian nousu),
                HPSS-iskuosa, kokonaismiksi; yhdistetään, aika tarkennetaan nousun jyrkimpään kohtaan (1 ms verho).
  tempo         beat_this-iskuista jatkuvuuden mukaan (oktaavivirheet), ristiintarkistus onset-tempogrammilla.
  dynamiikka    K-painotettu äänekkyys (BS.1770-tyyppinen) miksistä ja stemmeistä: paisutukset/hiipumiset (3-30 s),
                aallot (0,5-3 s, katkeaa/purkautuu), pudotukset (subito).
  tekstuuri     tiheys, tremolo, pyyhkäisyt (CQT: uuden energian sävelkorkeusrata), pitkät äänet, sisääntulot,
                paksuus, artikulaatio, leveys (rekisterin ala).
Kaikki kynnykset ovat suhteellisia saman äänen omaan tasoon; aikoja ei kirjoiteta käsin.
"""
import json
import time

import numpy as np
import scipy.ndimage as ndi
import scipy.signal as sig

SR = 44100
HOP = 220                    # ~5 ms (200,45 Hz) iskuntunnistuksen ruudukko
FR = SR / HOP
FPS = 30
KAISTAT = [("matala", 20, 150), ("keski_matala", 150, 500), ("keski", 500, 2000), ("korkea", 2000, 6000),
           ("kirkas", 6000, 16000)]
KN = [k[0] for k in KAISTAT]
# karkea yhtä-äänekkyyspaino (dB) kaistoittain: matalat kuuluvat heikommin, 2-6 kHz herkimmin
KAISTA_PAINO = np.array([-8.0, -2.0, 0.0, 2.0, -2.0])
VERHO_IKKUNA_MS = [24, 12, 8, 5, 5]   # kaistaverhon tasoitus (Hann, ms), matala tarvitsee pidemmän
RAJA_NOUSU = 6.0     # dB: kaistaisku = kaistan nousu miksissä (ka [+10,+50] - ka [-70,-15] ms), kaistan osuus äänekkyydestä >= 20 %
RAJA_Q = 1.3         # kokonaisäänekkyyden (sonit) nousun suhde, joka riittää yksin
PRE_ALKU_MS = -70     # nousun vertailuikkunan alku (ms)
OSUUS_MIN = 0.2      # kaistaiskun kaistan osuus kokonaisäänekkyydestä
KAISTA_Z = 3.5       # kaistaiskulta vaadittu spektrivuon z (sama ryhmä)
Q_Z = 0.0            # äänekkyysnousulta vaadittu spektrivuon z
NMS_S = 0.04         # s: saman iskun eri kaistojen ehdokkaat yhdistetään (ketju), ketjun ala enintään KETJU_ALA
KETJU_ALA = 0.06
KETJU_OSUUS = 0.25   # ketjun aika = ensimmäinen, jonka voima >= 25 % vahvimmasta
RYHMA_VALI, RYHMA_ALA = 0.02, 0.04   # ehdokkaiden ryhmittely (s)
# KAIKKI-tason (aksentit) kynnykset: mikä tahansa riittää (selvä-taso ks. RAJA_*)
KAIKKI = {"q": 1.1, "rm": 3.0, "ro": 4.0, "zob": 3.0, "harja": 2, "zv": 5.0, "tap": 0.4, "tap_q": 1.03}
# SELVÄ-taso: logistinen malli, opetettu silmällä merkityillä selvillä iskuilla (runs/cuet/tarkistus/viritys_*.json ja
# gt_*.json, 2617 ehdokasta, 153 selvää); testattu tuoreilla ikkunoilla gt2_*.json, joita ei käytetty opetukseen.
# Piirteet: log Q, miksin kaistanousu, orkesterin kaistanousu, log1p orkesterin vuo z, log1p vuo z, harjoja, Tapiolan vuo,
# laulun kuoppa, laulu, orkesteri, log1p sonikasvu, kaistan osuus. p_isku >= P_SELVA -> selva (~3/s).
MALLI_W = [0.3099, 0.3353, 0.1305, 0.0884, 0.3083, -0.0104, 0.1445, 0.2178, 0.3591, 0.2043, 0.263, 0.1517, -3.7569]
MALLI_MU = [0.0834, 5.1897, 5.172, 1.7363, 2.0014, 3.039, 0.283, 5.7756, 0.214, 0.5713, 0.8574, 0.3942]
MALLI_SD = [0.1779, 4.2152, 3.7572, 0.984, 0.8727, 1.1485, 0.2656, 7.7672, 0.4101, 0.4949, 0.3501, 0.0557]
P_SELVA = 0.03


def p_isku(f):
    """Ehdokkaan piirteet (iskut(): _f) -> todennäköisyys, että se on selvä, kuultava isku (malli yllä)."""
    x = [np.log(max(f[0], 1e-3)), f[1], f[2], np.log1p(max(f[3], 0)), np.log1p(max(f[4], 0)), f[5], f[6], f[7], f[8], f[9],
         np.log1p(f[10]), f[11]]
    z = sum(w * (v - m) / s for w, v, m, s in zip(MALLI_W, x, MALLI_MU, MALLI_SD)) + MALLI_W[-1]
    return float(1 / (1 + np.exp(-z)))
AIKA_OSUUS = 0.25     # isku-aika = nousun alku: verho ylittää pre + max(3 dB, 25 % nousustaan)
LAULU_KUOPPA_DB = 8.0   # laulun isku vaatii laajakaistaisen kuopan (konsonantti/tauko) ennen nousua
# Viritys: runs/cuet/tarkistus/viritys_*.json (3 ikkunaa, ei testi-ikkunoita), ks. docs/tyokalut.md §4
KANAVAT = ["tempo", "tempo_muutos", "pulssi", "tempo_luotettava", "paisu", "paisu_pitka", "orkesteri_aanekkyys", "laulu_aanekkyys",
           "tiheys", "tremolo", "paksuus", "artikulaatio", "leveys"]


def log(*a):
    print(time.strftime("%H:%M:%S"), "[cuet]", *a, flush=True)


def db(x, eps=1e-12):
    return 10 * np.log10(np.maximum(x, eps))


def rnd(x, n=3):
    return round(float(x), n)


# ============================================================================ perussignaalit
def kaistaverho(x, lo, hi, ikkuna_ms):
    """Kaistanpäästö (Butterworth 4, nollavaihe) -> teho -> Hann-tasoitus -> 1 kHz näytteet (teho)."""
    nyq = SR / 2
    if hi >= nyq * 0.95:
        sos = sig.butter(4, lo, "highpass", fs=SR, output="sos")
    else:
        sos = sig.butter(4, [lo, hi], "bandpass", fs=SR, output="sos")
    y = sig.sosfiltfilt(sos, x.astype(np.float64))
    w = np.hanning(int(SR * ikkuna_ms / 1000) | 1)
    p = sig.oaconvolve(y * y, w / w.sum(), mode="same")
    idx = np.minimum(np.round(np.arange(0, len(x) / SR, 0.001) * SR).astype(int), len(x) - 1)
    return np.maximum(p[idx], 0)


def laajaverho(x, ikkuna_ms=10):
    w = np.hanning(int(SR * ikkuna_ms / 1000) | 1)
    p = sig.oaconvolve(x.astype(np.float64) ** 2, w / w.sum(), mode="same")
    idx = np.minimum(np.round(np.arange(0, len(x) / SR, 0.001) * SR).astype(int), len(x) - 1)
    return np.maximum(p[idx], 0)


def k_paino(x):
    """BS.1770 K-painotus (high shelf +4 dB @1,5 kHz, ylipäästö 38 Hz) mille tahansa näytetaajuudelle."""
    fs = SR
    G, Q, fc = 4.0, 1 / np.sqrt(2), 1500.0
    A = 10 ** (G / 40)
    w0 = 2 * np.pi * fc / fs
    al = np.sin(w0) / (2 * Q)
    c = np.cos(w0)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
         A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c),
         (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    y = sig.lfilter(b, a, x.astype(np.float64))
    fc, Q = 38.0, 0.5
    w0 = 2 * np.pi * fc / fs
    al = np.sin(w0) / (2 * Q)
    c = np.cos(w0)
    b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    return sig.lfilter(b, a, y)


def aanekkyys(xk, ikkuna_s, rate=100):
    """K-painotetun signaalin keskineliö liukuvassa ikkunassa (keskitetty), LUFS-tyyppinen dB, `rate` Hz."""
    cs = np.concatenate([[0.0], np.cumsum(xk * xk)])
    n = len(xk)
    t = np.arange(0, n / SR, 1 / rate)
    c = np.round(t * SR).astype(int)
    h = int(ikkuna_s * SR / 2)
    a, b = np.clip(c - h, 0, n), np.clip(c + h, 0, n)
    ms = (cs[b] - cs[a]) / np.maximum(b - a, 1)
    return -0.691 + 10 * np.log10(np.maximum(ms, 1e-14))


def ruudut(n):
    return np.arange(n) / FPS


# ============================================================================ spektrivuo
def kehykset(x, n_fft, hop):
    xp = np.pad(x.astype(np.float32), (n_fft // 2, n_fft // 2 + hop))
    v = np.lib.stride_tricks.sliding_window_view(xp, n_fft)[::hop]
    n = 1 + len(x) // hop
    return v[:n]


def superflux(x, n_fft=2048, lag=2, chunk=3000, ali_kaistat=None):
    """SuperFlux-tyyppinen vuo viidessä kaistassa (log1p-pakkaus, taajuuden max-suodin 3 binin yli, viive 2 ruutua).
    Palauttaa (vuo [5, N], kaistateho dB [5, N]) HOP-ruudukossa; ali_kaistat=[(lo,hi)...] -> myös niiden dB-verhot."""
    F = kehykset(x, n_fft, HOP)
    N = len(F)
    win = np.hanning(n_fft + 1)[:-1].astype(np.float32)
    fr = np.fft.rfftfreq(n_fft, 1 / SR)
    norm = win.sum() / 2
    masks = [(fr >= lo) & (fr < hi) for _, lo, hi in KAISTAT]
    sub = [(fr >= lo) & (fr < hi) for lo, hi in (ali_kaistat or [])]
    vuo = np.zeros((5, N), np.float32)
    teho = np.zeros((5, N), np.float32)
    subdb = np.zeros((len(sub), N), np.float32)
    prev = None
    for i0 in range(0, N, chunk):
        i1 = min(N, i0 + chunk)
        M = np.abs(np.fft.rfft(F[i0:i1] * win, axis=1)).astype(np.float32) / norm
        P = M * M
        for b, m in enumerate(masks):
            teho[b, i0:i1] = db(P[:, m].sum(1))
        for b, m in enumerate(sub):
            subdb[b, i0:i1] = db(P[:, m].sum(1))
        Lg = np.log1p(1000.0 * M)
        full = Lg if prev is None else np.concatenate([prev, Lg])
        mf = ndi.maximum_filter1d(full, 3, axis=1)
        off = 0 if prev is None else len(prev)
        d = np.zeros_like(Lg)
        j0 = max(0, lag - off)            # ensimmäiset `lag` ruutua ilman edeltäjää jäävät nolliksi
        d[j0:] = np.maximum(full[off + j0:] - mf[off + j0 - lag:off + len(Lg) - lag], 0)
        for b, m in enumerate(masks):
            vuo[b, i0:i1] = d[:, m].sum(1)
        prev = Lg[-lag:]
    return vuo, teho, subdb


def hpss_vuo(x, n_fft=2048, hop=441, chunk_s=60.0, olap_s=2.0):
    """Orkesterin iskuosa (HPSS, librosa) -> laajakaistainen log-vuo, 100 Hz -> interpoloitu HOP-ruudukkoon."""
    import librosa
    N100 = 1 + len(x) // hop
    out = np.zeros(N100, np.float32)
    fr = librosa.fft_frequencies(sr=SR, n_fft=n_fft)
    m = (fr >= 40) & (fr < 16000)
    step = int(chunk_s * SR)
    ol = int(olap_s * SR)
    for s0 in range(0, len(x), step):
        a, b = max(0, s0 - ol), min(len(x), s0 + step + ol)
        S = np.abs(librosa.stft(x[a:b].astype(np.float32), n_fft=n_fft, hop_length=hop))
        _, P = librosa.decompose.hpss(S, kernel_size=(31, 31), margin=1.0)
        Lg = np.log1p(1000.0 * P / (n_fft / 4))
        d = np.maximum(Lg[:, 1:] - Lg[:, :-1], 0)[m].sum(0)
        d = np.concatenate([[0], d])
        f0 = a // hop
        j0, j1 = (s0 - a) // hop, (min(len(x), s0 + step) - a) // hop
        out[f0 + j0:f0 + j1] = d[j0:j1][:max(0, min(j1, N100 - f0) - j0)]
    t100 = np.arange(N100) * hop / SR
    return np.interp(np.arange(1 + len(x) // HOP) * HOP / SR, t100, out).astype(np.float32)


# ============================================================================ huipunpoiminta
def liukuva_mediaani(x, w):
    return ndi.median_filter(x, size=int(w) | 1, mode="nearest")


def robusti_z(x, w):
    med = liukuva_mediaani(x, w)
    mad = liukuva_mediaani(np.abs(x - med), w)
    lattia = 0.25 * np.median(mad[mad > 0]) if np.any(mad > 0) else 1e-6
    return (x - med) / (1.4826 * np.maximum(mad, lattia) + 1e-9)


def poimi(o, lam=3.0, w_s=1.0, vali_s=0.03):
    """Huiput, joiden robusti z (±w_s/2 mediaani/MAD) >= lam ja jotka ovat paikallisia maksimeja."""
    z = robusti_z(o, w_s * FR)
    pk, _ = sig.find_peaks(o, distance=max(1, int(vali_s * FR)))
    pk = pk[z[pk] >= lam]
    return pk, z[pk]


# ============================================================================ iskut
class Verhot:
    """Kaistaverhot 1 kHz (dB) miksistä ja stemmeistä + laajakaistainen miksi."""

    def __init__(self, mix, orch, voc, drums):
        self.v = {}
        for nimi, x in (("mix", mix), ("orch", orch), ("voc", voc), ("drums", drums)):
            self.v[nimi] = np.stack([db(kaistaverho(x, lo, hi, VERHO_IKKUNA_MS[i]))
                                     for i, (_, lo, hi) in enumerate(KAISTAT)])
        self.laaja = db(laajaverho(mix))
        self.ref = float(np.percentile(self.laaja, 99.5))   # 0 dBr = miksin p99,5 (10 ms)
        self.n = self.laaja.shape[0]

    def laajakaista(self, nimi):
        """Stemmin laajakaistainen verho (dB) kaistojen summasta, 10 ms tasoitus (välimuistissa)."""
        if not hasattr(self, "_laaja_st"):
            self._laaja_st = {}
        if nimi not in self._laaja_st:
            e = 10 * np.log10(np.sum(10 ** (self.v[nimi] / 10), 0) + 1e-12)
            self._laaja_st[nimi] = ndi.uniform_filter1d(e, 10)
        return self._laaja_st[nimi]

    def ikk(self, nimi, b, t, a_ms, b_ms, f):
        i0 = int(np.clip(round(t * 1000 + a_ms), 0, self.n - 1))
        i1 = int(np.clip(round(t * 1000 + b_ms), i0 + 1, self.n))
        return f(self.v[nimi][b, i0:i1])


def sones(dbr, w):
    """Karkea kaistakohtainen äänekkyys: 0 dBr ~ 90 fonia (forte), 2^((fon-40)/10) sonia."""
    return 2.0 ** ((dbr + 90.0 + w - 40.0) / 10.0)


def liukuva_ka(e, a_ms, b_ms):
    """Keskiarvo ikkunassa [t+a_ms, t+b_ms] jokaiselle 1 kHz:n näytteelle."""
    cs = np.concatenate([[0.0], np.cumsum(e, dtype=np.float64)])
    i = np.arange(len(e))
    x0 = np.clip(i + a_ms, 0, len(e))
    x1 = np.clip(i + b_ms, 1, len(e))
    return (cs[x1] - cs[x0]) / np.maximum(x1 - x0, 1)


def nousu_1k(e):
    """Energian nousu dB: keskiarvo [+10, +50] ms - keskiarvo [-70, -15] ms (1 kHz verhosta). Palauttaa (nousu, jälkitaso)."""
    post = liukuva_ka(e, 10, 50)
    return post - liukuva_ka(e, PRE_ALKU_MS, -15), post


def harjaonsetit(C, hop, raja_db=6.0):
    """Sävelharjojen (CQT-puolisävelet, orkesteristemmi) energian nousut: bini on spektrin paikallinen huippu, enintään
    30 dB ruudun vahvimman alla, ja nousee >= raja_db (+23 ms vs edeltävän 46 ms:n minimi). Ei vaadi kestoa (näppäilyt
    vaimenevat). Palauttaa [(t, midi, nousu_db, taso_rel_db, vaimeneminen_db)]; vaimeneminen = huippu - taso 200 ms myöhemmin.
    Menetelmä: Sibelius-Tapiola korvat.py (nuottien alut omilta osasäveliltä), tässä harjoittain ilman nuottilistaa."""
    rate = SR / hop
    S = C.reshape(C.shape[0] // 2, 2, -1).sum(1)
    Ld = ndi.uniform_filter1d(20 * np.log10(S + 1e-9), 2, axis=1)
    top = ndi.maximum_filter1d(Ld.max(0), int(0.3 * rate))
    n = Ld.shape[1]
    a = 4
    past = ndi.minimum_filter1d(Ld, 9, axis=1, origin=4)
    rise = np.full_like(Ld, -99.0)
    rise[:, 8:n - a] = Ld[:, 8 + a:] - past[:, 8:n - a]
    peakf = (Ld >= np.roll(Ld, 1, 0)) & (Ld >= np.roll(Ld, -1, 0))
    d200 = int(0.2 * rate)
    out = []
    for k in range(Ld.shape[0]):
        pk, pr = sig.find_peaks(rise[k], height=raja_db, distance=int(0.06 * rate))
        for t, h in zip(pk, pr["peak_heights"]):
            j = min(n - 1, t + a)
            if Ld[k, j] < top[j] - 30 or not peakf[k, j]:
                continue
            hu = Ld[k, j:min(n, j + int(0.05 * rate))].max()
            out.append((t / rate, k + 36, float(h), float(Ld[k, j] - top[j]), float(hu - Ld[k, min(n - 1, j + d200)])))
    out.sort()
    return out


def tapiola_vuo(x, hop=HOP, nfft=2048):
    """Sibelius-Tapiola korvat.py --alut: puristettu teho (log1p 1e4 S) -> positiivinen vuo kolmella kaistalla; huiput,
    joiden korkeus pohjan (mediaani 0,5 s) yli on > 0,22 x paikallinen huippu (2 s): herkkyys seuraa dynamiikkaa, joten
    hiljaisten jaksojen alut löytyvät. Lisäksi pitkä ikkuna (nfft 8192) pehmeille sisääntuloille. Palauttaa [(t, kaista, arvo)]."""
    out = []
    for nf, kaistat in ((nfft, {0: (55.0, 260.0), 1: (260.0, 1050.0), 2: (1050.0, 5000.0)}), (8192, {3: (40.0, 1050.0)})):
        F = kehykset(x, nf, hop)
        win = np.hanning(nf + 1)[:-1].astype(np.float32)
        fr = np.fft.rfftfreq(nf, 1 / SR)
        masks = {k: (fr >= lo) & (fr < hi) for k, (lo, hi) in kaistat.items()}
        acc = {k: np.zeros(len(F), np.float32) for k in kaistat}
        prev = None
        for i0 in range(0, len(F), 2000):
            i1 = min(len(F), i0 + 2000)
            P = (np.abs(np.fft.rfft(F[i0:i1] * win, axis=1)) / (win.sum() / 2)) ** 2
            for k, m in masks.items():
                Lk = np.log1p(1e4 * P[:, m])
                full = Lk if prev is None else np.concatenate([prev[k], Lk])
                d = np.maximum(full[1:] - full[:-1], 0).sum(1)
                acc[k][i0:i1] = d[-(i1 - i0):] if prev is not None else np.concatenate([[0.0], d])
            prev = {k: np.log1p(1e4 * P[-1:, m]) for k, m in masks.items()}
        fs = SR / hop
        for k, f in acc.items():
            f = ndi.gaussian_filter1d(f, 1.0)
            base = ndi.median_filter(f, size=int(fs * 0.5) | 1)
            dev = ndi.maximum_filter1d(f, size=int(fs * 2.0) | 1) + 1e-9
            pk, _ = sig.find_peaks(f, distance=max(2, int(fs * 0.05)))
            lim = 0.02 * np.percentile(f, 99.5)
            for i in pk:
                if f[i] - base[i] > 0.22 * dev[i] and f[i] > lim:
                    out.append((i / fs, k, float((f[i] - base[i]) / dev[i])))
    return sorted(out)


def iskut(V, vuot, hpss, harjat=None, tvuo=None):
    """Kaksitasoinen monikaistainen iskuntunnistus (26.11. 2. kierros).
    Ehdokkaat: energian nousu kaistoittain (orkesteri, laulu, miksi; 1 kHz verhot), SuperFlux-vuo kaistoittain (orkesteri,
    miksi), laulun vuo, HPSS-iskuosan vuo, sävelharjojen nousut (CQT-harjat, `harjaonsetit`) ja Tapiolan kaistavuo
    (`tapiola_vuo`, myös pitkä ikkuna). Ryhmittely 25/50 ms.
    KAIKKI (aksentit): jokin näyttö iskusta kuuluvalla tasolla: miksin kaistanousu >= 3 dB, tai kokonaisäänekkyyden suhde
    >= 1,1, tai orkesterin kaistan nousu >= 4 dB ja saman kaistan vuo z >= 3 tai >= 2 harjaa nousee, tai vuo z >= 5, tai
    laulun tavu (kuoppa >= 5 dB). SELVA: tiukat säännöt (1. kierros): Q >= 1,3, kaistaisku, matala isku, transientti, vuo+Q,
    ja laulussa kuoppa >= 8 dB. Ketju < 50 ms = yksi isku."""
    N = vuot["orch"][0].shape[1]
    ehd = []   # (t, lähde, kaista, ilmaisin, arvo)
    R = {}
    for st in ("orch", "voc", "mix"):
        R[st] = []
        for b in range(5):
            r, post = nousu_1k(V.v[st][b])
            R[st].append((r, post))
            ok = post - V.ref >= -65
            raja = {"orch": 4.0, "voc": 5.0, "mix": 3.0}[st]
            pk, pr = sig.find_peaks(np.where(ok, r, 0), height=raja, distance=40)
            ehd += [(k / 1000.0, st, b, "nousu", float(h)) for k, h in zip(pk, pr["peak_heights"])]
    for st in ("orch", "mix"):
        vuo, _ = vuot[st]
        for b in range(5):
            pk, z = poimi(vuo[b], lam=3.0)
            ehd += [(k / FR, st, b, "vuo", float(zz)) for k, zz in zip(pk, z)]
    vv, _ = vuot["voc"]
    pk, z = poimi(vv[1:5].sum(0), lam=3.0)
    ehd += [(k / FR, "voc", 2, "vuo", float(zz)) for k, zz in zip(pk, z)]
    pk, z = poimi(hpss, lam=3.0)
    ehd += [(k / FR, "perc", 2, "vuo", float(zz)) for k, zz in zip(pk, z)]
    for t, midi, nous, taso, vaim in (harjat or []):
        b = 0 if midi < 51 else (1 if midi < 71 else (2 if midi < 95 else 3))
        ehd.append((t, "harja", b, "harja", nous))
    for t, k, v in (tvuo or []):
        ehd.append((t, "tapiola", k, "tapiola", v))
    ehd.sort()
    log(f"ehdokkaita {len(ehd)}")
    ryhmat, cur = [], []
    for e in ehd:
        if cur and e[0] - cur[-1][0] <= RYHMA_VALI and e[0] - cur[0][0] <= RYHMA_ALA:
            cur.append(e)
        else:
            if cur:
                ryhmat.append(cur)
            cur = [e]
    if cur:
        ryhmat.append(cur)

    Sb = np.stack([sones(V.v["mix"][b] - V.ref, KAISTA_PAINO[b]) for b in range(5)])
    S = Sb.sum(0)
    Spost = liukuva_ka(S, 10, 50)
    Q = Spost / np.maximum(liukuva_ka(S, PRE_ALKU_MS, -15), 1e-9)
    osuus = np.stack([liukuva_ka(Sb[b], 10, 50) for b in range(5)]) / np.maximum(Spost, 1e-9)
    D = ndi.maximum_filter1d(np.log(np.maximum(Q, 1e-3)), 10)[::10]
    Dz = robusti_z(D, 400)
    kuuluva = sones(np.full(1, -65.0), 0.0)[0]
    hits = []
    for g in ryhmat:
        tc = float(np.median([e[0] for e in g]))
        i = int(round(tc * 1000))
        lo, hi = max(0, i - 20), min(V.n, i + 21)
        if Spost[lo:hi].max() < kuuluva:
            continue
        q = float(Q[lo:hi].max())
        rm = np.array([R["mix"][b][0][lo:hi].max() for b in range(5)])
        pm = np.array([R["mix"][b][1][lo:hi].max() for b in range(5)]) - V.ref
        ro = np.array([R["orch"][b][0][lo:hi].max() for b in range(5)])
        sh = osuus[:, lo:hi].max(1)
        zv = max([e[4] for e in g if e[3] == "vuo"] or [0.0])
        zob = np.zeros(5)
        for e in g:
            if e[1] == "orch" and e[3] == "vuo":
                zob[e[2]] = max(zob[e[2]], e[4])
        nharja = len({e[2] for e in g if e[3] == "harja"}) + (len([e for e in g if e[3] == "harja"]) > 2)
        tap = max([e[4] for e in g if e[3] == "tapiola"] or [0.0])
        # selvä (1. kierroksen säännöt)
        kaistaisku = bool(np.any((rm >= RAJA_NOUSU) & (sh >= OSUUS_MIN)))
        zmat = max(zob[0], zob[1])
        matala = bool(max(rm[0], rm[1]) >= RAJA_NOUSU + 2 and zmat >= 3.0)
        transientti = zv >= 15.0 and q >= 1.05
        selva = ((q >= RAJA_Q and zv >= Q_Z) or (kaistaisku and zv >= KAISTA_Z) or (zv >= 6.0 and q >= 1 + (RAJA_Q - 1) / 2)
                 or matala or transientti)
        # kaikki: mikä tahansa näyttö iskusta kuuluvalla tasolla
        kuuluvat = pm >= -65
        K = KAIKKI
        kaikki = (selva or q >= K["q"] or bool(np.any((rm >= K["rm"]) & kuuluvat)) or bool(np.any((ro >= K["ro"]) & (zob >= K["zob"])))
                  or nharja >= K["harja"] or zv >= K["zv"] or (tap >= K["tap"] and q >= K["tap_q"]))
        h = piirteet(V, R, tc)
        if h is None:
            continue
        if h["lahde"] == "laulu":
            selva = selva and h["_kuoppa"] >= LAULU_KUOPPA_DB
            kaikki = kaikki and h["_kuoppa"] >= LAULU_KUOPPA_DB - 3
        elif not kaikki:
            continue
        if not kaikki:
            continue
        h["selva"] = bool(selva)
        h["z"] = rnd(Dz[min(int(round(h["t"] * 100)), len(Dz) - 1)], 1)
        h["_f"] = [q, float(rm.max()), float(ro.max()), float(zob.max()), zv, float(nharja), tap, float(h["_kuoppa"]),
                   float(h["lahde"] == "laulu"), float(h["lahde"] == "orkesteri"), float(h["_s"]), float(sh.max()),
                   float(max(zob[0], zob[1])), float(max(ro[0], ro[1]))]
        hits.append(h)
    # ketju < NMS_S = yksi isku; aika = ketjun ensimmäinen, jonka voima >= 40 % vahvimmasta; selvä, jos yksikin on selvä
    hits.sort(key=lambda h: h["t"])
    keep, ketju = [], []
    for h in hits + [None]:
        if h is not None and ketju and h["t"] - ketju[-1]["t"] < NMS_S and h["t"] - ketju[0]["t"] < KETJU_ALA:
            ketju.append(h)
            continue
        if ketju:
            smax = max(x["_s"] for x in ketju)
            eka = next(x for x in ketju if x["_s"] >= KETJU_OSUUS * smax)
            vahvin = max(ketju, key=lambda x: x["_s"])
            f = np.max(np.array([x["_f"] for x in ketju]), 0).tolist()
            keep.append({**vahvin, "t": eka["t"], "_s": smax, "selva": any(x["selva"] for x in ketju), "_f": f})
        ketju = [h] if h is not None else []
    for h in keep:
        h["sääntö_selva"] = h["selva"]
        h["p_isku"] = rnd(p_isku(h["_f"]), 3)
        # (kokeiltu 2. kierroksella: lisäsääntö matalan kaistan vuo z >= 8 ja nousu >= 4 dB nosti tiheyttä 3,1 -> 3,5/s
        # mutta tuoreiden ikkunoiden saanti ei muuttunut; ei käytössä)
        h["selva"] = bool(h["p_isku"] >= P_SELVA)
    s_sel = np.array([h["_s"] for h in keep if h["selva"]] or [1.0])
    s_all = np.array([h["_s"] for h in keep] or [1.0])
    p95, p995 = max(np.percentile(s_sel, 95), 1e-9), max(np.percentile(s_all, 99.5), 1e-9)
    for h in keep:
        h["voima"] = rnd(min(h["_s"] / p95, 1.5))           # 1 = selvien iskujen p95 (vanha mittakaava)
        h["voima01"] = rnd(min(h["_s"] / p995, 1.0))
        h.pop("_kuoppa", None)
        h.pop("_f", None)
        h.pop("sääntö_selva", None)
    return keep


def piirteet(V, R, tc):
    """Iskun piirteet ja tarkennettu aika. Aika = nousun alku: merkittävissä kaistoissa (nousu >= max(3 dB, puolet
    suurimmasta), taso <= 20 dB vahvimman alla) viimeinen kohta ennen huippua, jossa verho on alle
    pre + max(3 dB, 0,25 x nousu); aikaisin kaista."""
    i = int(round(tc * 1000))
    lo, hi = max(0, i - 20), min(V.n, i + 21)
    j = lo + int(np.argmax(np.max(np.stack([R["mix"][b][0][lo:hi] for b in range(5)]), 0)))

    def tasot(st):
        pre = np.array([liukuva_ka_piste(V.v[st][b], j, -70, -15) for b in range(5)]) - V.ref
        post = np.array([liukuva_ka_piste(V.v[st][b], j, 10, 50) for b in range(5)]) - V.ref
        return pre, post

    prem, postm = tasot("mix")
    preo, posto = tasot("orch")
    prev_, postv = tasot("voc")
    pred, postd = tasot("drums")
    rm = postm - prem

    def dN(pre, post):
        return np.maximum(sones(post, KAISTA_PAINO) - sones(pre, KAISTA_PAINO), 0)

    Nm, No, Nv, Nd = dN(prem, postm), dN(preo, posto), dN(prev_, postv), dN(pred, postd)
    osuus_v = Nv.sum() / max(Nv.sum() + No.sum(), 1e-9)
    if Nm.sum() <= 0 and No.sum() <= 0 and Nv.sum() <= 0:
        return None
    lahde = "laulu" if osuus_v >= 0.7 else ("orkesteri" if osuus_v <= 0.3 else "molemmat")
    stemmi = "voc" if lahde == "laulu" else ("orch" if lahde == "orkesteri" else "mix")
    E = V.laajakaista("voc")
    kuoppa = liukuva_ka_piste(E, j, 10, 50) - float(E[max(0, j - 150):max(1, j - 5)].min())
    rs = {"voc": postv - prev_, "orch": posto - preo, "mix": rm}[stemmi]
    postx = {"voc": postv, "orch": posto, "mix": postm}[stemmi]
    kb = int(np.argmax(Nm)) if Nm.sum() > 0 else int(np.argmax(rs))
    ehd = []
    rmax = rs.max()
    for b in range(5):
        if rs[b] >= max(3.0, 0.5 * rmax) and postx[b] >= postx.max() - 20:
            e = V.v[stemmi][b]
            pre = liukuva_ka_piste(e, j, -70, -15)
            a0, a1 = max(1, j - 10), min(V.n, j + 60)
            kp = a0 + int(np.argmax(e[a0:a1]))
            raja = pre + max(3.0, AIKA_OSUUS * (e[kp] - pre))
            k = kp
            while k > max(1, j - 60) and e[k - 1] >= raja:
                k -= 1
            ehd.append(k / 1000.0)
    t = min(ehd) if ehd else j / 1000.0
    b0 = int(np.argmax(rs))
    e = V.v[stemmi][b0]
    k = int(round(t * 1000))
    hu = e[k:min(k + 80, V.n)].max()
    vaim = float(hu - e[min(k + 250, V.n - 1)])
    nousevia = int(((posto - preo) >= 6).sum())
    rumpu_osuus = Nd.sum() / max(No.sum(), 1e-9)
    if lahde == "laulu":
        laji = "isku"
    elif rumpu_osuus >= 0.5 and kb in (0, 1):
        laji = "rumpu"
    elif nousevia >= 3 and vaim < 6:
        laji = "sointu"
    elif vaim >= 10 and kb in (1, 2, 3):
        laji = "pizz/harppu"
    else:
        laji = "isku"
    # voima: miksin äänekkyyden kasvu; peitetylle orkesteri-iskulle puolet orkesteristemmin kasvusta (kuuluu heikosti)
    s = float(np.sqrt(max(Nm.sum(), 0.25 * No.sum(), 0.25 * Nv.sum())))
    return {"t": rnd(t), "voima": 0.0, "voima01": 0.0, "z": 0.0, "laulu": bool(osuus_v > 0.5),
            "kaista": KN[kb], "lahde": lahde, "laji": laji, "selva": False,
            "nousu_db": rnd(rm[kb], 1), "vaimeneminen_db": rnd(vaim, 1), "_s": s, "_kuoppa": kuoppa}


def liukuva_ka_piste(e, j, a_ms, b_ms):
    x0, x1 = int(np.clip(j + a_ms, 0, len(e) - 1)), int(np.clip(j + b_ms, 1, len(e)))
    return float(np.mean(e[x0:max(x1, x0 + 1)]))


# ============================================================================ tempo
def tempokayra(beats, n, kesto):
    """beat_this-iskut -> (bpm [n], pulssi [n], oktaavikerroin per iskuväli).
    Oktaavivirheet jatkuvuudella: iskuvälin tempo taitetaan (x 1/2, 1, 2) lähimmäksi liukuvaa mediaania (9 väliä, 3 kierrosta);
    taittamisen jälkeen yli 15 % mediaanista poikkeavat välit (ylimääräiset/puuttuvat iskut) hylätään."""
    b = np.asarray(beats, float)
    tf = ruudut(n)
    if len(b) < 6:
        return np.full(n, 60.0, np.float32), np.zeros(n, np.float32), np.ones(0)
    ibi = np.diff(b)
    tm = (b[:-1] + b[1:]) / 2
    l = np.log(60.0 / ibi)
    ok = ibi < 2.5
    ref = np.full(len(l), np.median(l[ok]))
    kert = np.zeros(len(l))
    for _ in range(3):
        kert = np.round((ref - l) / np.log(2)).clip(-1, 1)
        lf = l + kert * np.log(2)
        v = ok & (np.abs(lf - ref) < np.log(1.6))
        ref = ndi.median_filter(np.where(v, lf, np.interp(tm, tm[v], lf[v]) if v.any() else lf), 9, mode="nearest")
    lf = l + kert * np.log(2)
    v = ok & (np.abs(lf - ref) < np.log(1.15))
    resid = np.abs(lf - ref)
    sm = ndi.median_filter(np.where(v, lf, np.interp(tm, tm[v], lf[v])), 5, mode="nearest")
    bpm = np.exp(np.interp(tf, tm[v], sm[v]))
    bpm = ndi.gaussian_filter1d(bpm, 0.75 * FPS)
    # pulssi: hyväksyttyjä iskuvälejä +-1,5 s:ssa suhteessa odotettuun määrään, ja niiden säännöllisyys
    cnt = np.zeros(n)
    rr = np.zeros(n)
    for k in np.flatnonzero(v):
        i = int(round(tm[k] * FPS))
        if 0 <= i < n:
            cnt[i] += 1
            rr[i] += resid[k]
    w = int(1.5 * FPS)
    ker = np.ones(2 * w + 1)
    c = np.convolve(cnt, ker, "same")
    rs = np.convolve(rr, ker, "same") / np.maximum(c, 1)
    odotettu = 3.0 * bpm / 60.0
    pulssi = np.clip(c / np.maximum(odotettu * 0.8, 1), 0, 1) * np.exp(-(rs / 0.08) ** 2)
    pulssi = ndi.gaussian_filter1d(pulssi, 0.3 * FPS)
    return bpm.astype(np.float32), pulssi.astype(np.float32), 2.0 ** kert


def tempo_tapahtumat(bpm, pulssi, raja=0.4):
    """Kiihdytykset/hidastukset: log-tempon ääriarvot (korostus >= 6 %), kesto >= 2 s, vain jaksoissa joissa pulssi >= raja
    (vapaissa kohdissa käyrä on interpoloitu, ei tapahtumia)."""
    kiih, hid = [], []
    lab, nl = ndi.label(ndi.binary_closing(pulssi >= raja, structure=np.ones(int(0.5 * FPS))))
    pr = np.log(1.06)
    for j in range(1, nl + 1):
        ii = np.flatnonzero(lab == j)
        if len(ii) < 2 * FPS:
            continue
        i0, i1 = ii[0], ii[-1]
        lt = ndi.gaussian_filter1d(np.log(np.maximum(bpm[i0:i1 + 1], 1)), 1.0 * FPS)
        hi, _ = sig.find_peaks(lt, prominence=pr)
        lo, _ = sig.find_peaks(-lt, prominence=pr)
        ext = sorted([(int(i), +1) for i in hi] + [(int(i), -1) for i in lo])
        a0, a1 = int(np.argmin(lt)), int(np.argmax(lt))
        if not ext:
            ext = sorted([(a0, -1), (a1, +1)]) if abs(lt[a1] - lt[a0]) >= pr else []
        if ext and ext[0][0] > 0:
            ext.insert(0, (0, -ext[0][1]))
        if ext and ext[-1][0] < len(lt) - 1:
            ext.append((len(lt) - 1, -ext[-1][1]))
        for (e0, s0), (e1, s1) in zip(ext, ext[1:]):
            d = lt[e1] - lt[e0]
            if s0 == s1 or abs(d) < pr or np.sign(d) != s1:
                continue
            f = (lt[e0:e1 + 1] - lt[e0]) / d
            a = e0 + int(np.argmax(f >= 0.1))
            b = e0 + int(np.argmax(f >= 0.9))
            if (b - a) / FPS < 2.0 or abs(lt[b] - lt[a]) < pr * 0.8:
                continue
            e = {"alku": rnd((i0 + a) / FPS, 2), "loppu": rnd((i0 + b) / FPS, 2), "bpm0": rnd(np.exp(lt[a]), 1),
                 "bpm1": rnd(np.exp(lt[b]), 1), "muutos_pct": rnd(100 * (np.exp(lt[b] - lt[a]) - 1), 1),
                 "varmuus": rnd(float(np.mean(pulssi[i0 + a:i0 + b + 1])), 2)}
            (kiih if d > 0 else hid).append(e)
    return kiih, hid


def triolit(onset100, beats, z_raja=2.0):
    """Triolikuviot iskuruudukkoa vasten: orkesterin onset-verhon (100 Hz, 1 s:n keskiarvo poistettu) autokorrelaatio
    -1..+1,5 s iskun ympärillä; triolisuus = ka(AC(d/3), AC(2d/3)) - ka(AC(d/2), AC(d/4)), d = iskuväli. Robusti z koko teoksen
    yli; z >= z_raja peräkkäisillä lyönneillä = triolijakso. Palauttaa [{alku, loppu, lyonteja, z_max, iskut: [lyönnit]}]."""
    b = np.asarray(beats, float)
    o = onset100 - np.convolve(onset100, np.ones(51) / 51, "same")
    sc = np.full(max(len(b) - 1, 0), np.nan)
    for k in range(len(b) - 1):
        d = b[k + 1] - b[k]
        c = int(b[k] * 100)
        w = o[max(0, c - 100):c + 150]
        if not 0.3 <= d <= 1.5 or len(w) < 200:
            continue
        w = (w - w.mean()) / (w.std() + 1e-9)

        def ac(lag):
            L = int(round(lag * 100))
            return float(np.mean(w[:-L] * w[L:])) if L > 0 else 1.0
        sc[k] = 0.5 * (ac(d / 3) + ac(2 * d / 3)) - 0.5 * (ac(d / 2) + ac(d / 4))
    med = np.nanmedian(sc)
    z = (sc - med) / (1.4826 * np.nanmedian(np.abs(sc - med)) + 1e-9)
    out = []
    for k in np.flatnonzero(np.nan_to_num(z, nan=-9) >= z_raja):
        if out and abs(out[-1]["loppu"] - b[k]) < 1e-6:
            out[-1]["loppu"] = rnd(b[k + 1], 3)
            out[-1]["lyonteja"] += 1
            out[-1]["z_max"] = max(out[-1]["z_max"], rnd(z[k], 1))
            out[-1]["iskut"].append(rnd(b[k], 3))
        else:
            out.append({"alku": rnd(b[k], 3), "loppu": rnd(b[k + 1], 3), "lyonteja": 1, "z_max": rnd(z[k], 1), "iskut": [rnd(b[k], 3)]})
    return out


def tempo_luotettavuus(hits, bpm, pulssi, n, ikkuna=2.0):
    """Tempokäyrän tarkistus matalan pulssin iskuväleistä (sellojen/kontrabassojen kahdeksasosat): matalien orkesteri-
    iskujen (kaista matala/keski_matala) iskuvälien mediaani +-2 s; käyrä luotettava, kun 60/IOI on 8 %:n päässä
    käyrästä tai sen kerrannaisesta (1/2, 2/3, 1, 3/2, 2) ja pulssi >= 0,4. Palauttaa (0/1-kanava, matalan pulssin tempo)."""
    tl = np.array(sorted(h["t"] for h in hits if h["lahde"] != "laulu" and h["kaista"] in ("matala", "keski_matala")
                         and h.get("p_isku", 0.0) >= 0.01))
    tf = ruudut(n)
    luot = np.zeros(n, np.float32)
    mt = np.full(n, np.nan, np.float32)
    if len(tl) < 4:
        return luot, mt
    ioi = np.diff(tl)
    tm = (tl[1:] + tl[:-1]) / 2
    ok = (ioi > 0.12) & (ioi < 1.5)
    for i in range(0, n, 3):
        m = ok & (np.abs(tm - tf[i]) <= ikkuna)
        if m.sum() < 4:
            continue
        v = float(np.median(ioi[m]))
        mt[i:i + 3] = 60.0 / v
        r = (60.0 / v) / max(bpm[i], 1)
        if pulssi[i] >= 0.4 and any(abs(np.log(r / q)) < np.log(1.08) for q in (0.5, 2 / 3, 1.0, 1.5, 2.0)):
            luot[i:i + 3] = 1.0
    return luot, mt


def fermaatit(beats, taso, n):
    b = np.asarray(beats, float)
    if len(b) < 6:
        return []
    ibi = np.diff(b)
    med = ndi.median_filter(ibi, 9, mode="nearest")
    out = []
    for k in np.flatnonzero(ibi > 1.6 * med):
        a, e = b[k], b[k + 1]
        i0, i1 = int(a * FPS), min(int(e * FPS), n - 1)
        soi = float(np.mean(taso[i0:i1 + 1])) if i1 > i0 else 0.0
        out.append({"alku": rnd(a, 2), "loppu": rnd(e, 2), "kesto": rnd(e - a, 2), "suhde": rnd(ibi[k] / med[k], 2),
                    "soi": bool(soi >= 0.2), "taso": rnd(soi, 2)})
    return out


def tempogrammi_tarkistus(onset100, bpm, pulssi):
    """Osuus ruuduista (pulssi > 0,5), joissa tempogrammin (autokorrelaatio, 6 s) vahvin paikallinen huippu 40-200 bpm
    on 6 %:n päässä käyrästä tai sen metrisestä kerrannaisesta (1/2, 2/3, 1, 3/2, 2)."""
    import librosa
    tg = librosa.feature.tempogram(onset_envelope=onset100, sr=SR, hop_length=441, win_length=600)
    bp = librosa.tempo_frequencies(tg.shape[0], sr=SR, hop_length=441)
    m = (bp >= 40) & (bp <= 200)
    bpm_m = bp[m]
    tf = ruudut(len(bpm))
    hits, tot, vahva = 0, 0, 0
    for i in range(0, len(bpm), 3):
        if pulssi[i] < 0.5:
            continue
        j = min(int(round(tf[i] * 100)), tg.shape[1] - 1)
        col = tg[m, j]
        pk, _ = sig.find_peaks(col)
        if not len(pk):
            continue
        top = bpm_m[pk[np.argmax(col[pk])]]
        r = top / bpm[i]
        tot += 1
        if any(abs(np.log(r / q)) < np.log(1.06) for q in (0.5, 2 / 3, 1.0, 1.5, 2.0)):
            hits += 1
        arvo = np.interp(np.log(bpm[i]), np.log(bpm_m[::-1]), col[::-1])
        vahva += float(np.mean(col[pk] <= arvo + 1e-9))      # käyrän tempon sijoitus tempogrammin huippujen joukossa
    return hits / max(tot, 1), tot, vahva / max(tot, 1)


def rampit(L, rate, lahde, tason, soi_raja, min_s=3.0, max_s=30.0, pr_db=4.0, min_db=5.0):
    """Pitkät paisutukset ja hiipumiset tasoitetusta äänekkyydestä (dB, rate Hz). Ääriarvot (korostus >= pr_db, alku ja
    loppu mukana), alku = 10 %, huippu/loppu = 95 % muutoksesta. Paisutuksen alussa lähteen on soitava (>= soi_raja):
    hiljaisuudesta alkava nousu on sisääntulo, ei crescendo; hiipuminen saa päättyä hiljaisuuteen."""
    Ls = ndi.gaussian_filter1d(L, 1.0 * rate)
    hi, _ = sig.find_peaks(Ls, prominence=pr_db)
    lo, _ = sig.find_peaks(-Ls, prominence=pr_db)
    ext = sorted([(int(i), +1) for i in hi] + [(int(i), -1) for i in lo])
    if ext and ext[0][0] > 0:
        ext.insert(0, (0, -ext[0][1]))
    if ext and ext[-1][0] < len(Ls) - 1:
        ext.append((len(Ls) - 1, -ext[-1][1]))
    pa, hii = [], []
    for (i0, s0), (i1, s1) in zip(ext, ext[1:]):
        if s0 == s1:
            continue
        d = Ls[i1] - Ls[i0]
        if abs(d) < min_db:
            continue
        f = (Ls[i0:i1 + 1] - Ls[i0]) / d
        a = i0 + int(np.argmax(f >= 0.1))
        b = i0 + int(np.argmax(f >= 0.95))
        hiljaa = False
        if d > 0:
            soi = np.flatnonzero(Ls[a:b + 1] >= soi_raja)   # alku = ensimmäinen kohta, jossa lähde soi
            if not len(soi):
                continue
            hiljaa = soi[0] > 0          # nousu alkaa hiljaisuudesta: sisääntulo, joka kasvaa (kuvalle myös paisutus)
            a = a + int(soi[0])
            if Ls[b] - Ls[a] < min_db:
                continue
        dur = (b - a) / rate
        if dur < (1.5 if hiljaa else min_s) or dur > max_s:
            continue
        e = {"alku": rnd(a / rate, 2), "taso0": rnd(tason(Ls[a]), 3), "taso1": rnd(tason(Ls[b]), 3),
             "muutos_db": rnd(Ls[b] - Ls[a], 1), "kaltevuus": rnd((Ls[b] - Ls[a]) / dur, 2), "lahde": lahde}
        if d > 0:
            pa.append({"alku": e["alku"], "huippu": rnd(b / rate, 2), **{k: v for k, v in e.items() if k != "alku"},
                       "hiljaisuudesta": bool(hiljaa)})
        else:
            hii.append({"alku": e["alku"], "loppu": rnd(b / rate, 2), **{k: v for k, v in e.items() if k != "alku"}})
    return pa, hii


def yhdista_paallekkaiset(lista, avain_loppu):
    """Saman ilmiön eri lähteistä: päällekkäisyys > 50 % lyhyemmästä -> yksi tapahtuma, lahteet-lista. Ensisijainen lähde
    (ajat ja lahde): kokonais > orkesteri > laulu, jos sen muutos >= 70 % suurimmasta."""
    pri = {"kokonais": 0, "orkesteri": 1, "laulu": 2}
    ryhmat = []
    for e in sorted(lista, key=lambda e: -abs(e["muutos_db"])):
        a, b = e["alku"], e[avain_loppu]
        for g in ryhmat:
            o = g[0]
            ov = min(b, o[avain_loppu]) - max(a, o["alku"])
            if ov > 0.5 * min(b - a, o[avain_loppu] - o["alku"]):
                g.append(e)
                break
        else:
            ryhmat.append([e])
    out = []
    for g in ryhmat:
        mx = max(abs(x["muutos_db"]) for x in g)
        ehd = [x for x in g if abs(x["muutos_db"]) >= 0.7 * mx]
        valittu = min(ehd, key=lambda x: pri.get(x["lahde"], 9))
        lahteet = []
        for x in sorted(g, key=lambda x: pri.get(x["lahde"], 9)):
            if x["lahde"] not in lahteet:
                lahteet.append(x["lahde"])
        out.append({**valittu, "lahteet": lahteet})
    return sorted(out, key=lambda e: e["alku"])


def aallot(L, rate, lahde, kaista, min_db=3.0):
    """Lyhyet aallot 0,5-3 s: minimi -> huippu -> minimi; nousu ei saa olla yksi isku (<= 60 % yhdessä 30 ms:ssa).
    katkeaa = taso putoaa > 6 dB 150 ms:ssa huipun jälkeen."""
    Ls = ndi.gaussian_filter1d(L, 0.06 * rate)
    pk, pp = sig.find_peaks(Ls, prominence=min_db, distance=int(0.25 * rate))
    mn, _ = sig.find_peaks(-Ls, distance=int(0.1 * rate))
    out = []
    j30 = max(1, int(0.03 * rate))
    for p in pk:
        a_c = mn[mn < p]
        b_c = mn[mn > p]
        if not len(a_c):
            continue
        a = int(a_c[-1])
        b = int(b_c[0]) if len(b_c) else len(Ls) - 1
        nous = Ls[p] - Ls[a]
        if nous < min_db:
            continue
        rt = (p - a) / rate
        if rt < 0.3 or rt > 2.5:
            continue
        # nousun alku: 10 % kohta (minimi voi olla kaukana tasaisessa pohjassa)
        f = (Ls[a:p + 1] - Ls[a]) / nous
        a = a + int(np.argmax(f >= 0.1))
        rt = (p - a) / rate
        if rt < 0.3:
            continue
        hyppy = np.max(Ls[a + j30:p + 1] - Ls[a:p + 1 - j30]) if p - a > j30 else nous
        if hyppy > 0.6 * nous:
            continue
        i150 = min(len(Ls) - 1, p + int(0.15 * rate))
        katk = bool(Ls[p] - Ls[p:i150 + 1].min() > 6.0)
        # loppu: taso laskee alle (huippu - 0,7 * nousu) tai seuraava minimi, enintään 3 s alusta
        lim = Ls[p] - 0.7 * nous
        tail = Ls[p:b + 1]
        k = np.flatnonzero(tail <= lim)
        e_ = p + (int(k[0]) if len(k) else len(tail) - 1)
        e_ = min(e_, a + int(3.0 * rate))
        if (e_ - a) / rate < 0.5:
            continue
        out.append({"alku": rnd(a / rate, 2), "huippu": rnd(p / rate, 2), "loppu": rnd(e_ / rate, 2),
                    "syvyys": rnd(nous, 1), "lahde": lahde, "kaista": kaista, "katkeaa": katk})
    return out


def kaista_aallot(e1k, lahde, kaista, rate=100):
    """Aallot yhden kaistan verhosta (1 kHz dB; viulut: korkea 2-6 kHz): verho tasoitetaan Gauss 0,1 s (nuotit
    yhdistyvät), Gauss 0,08 s, huiput korostus >= 5 dB ja >= 0,5 s välein; alku = edeltävä minimi (<= 2,5 s), nousu >= 0,3 s.
    katkeaa = 30 ms:n verho putoaa >= 6 dB 0,2 s:ssa huipusta (crescendo ilman loppuvetoa, katkaistu);
    muuten purkautuu, loppu = taso alle huippu - 0,7 x syvyys."""
    e = ndi.uniform_filter1d(e1k, 30)[::int(1000 / rate)]
    Ls = ndi.gaussian_filter1d(e, 0.08 * rate)
    pk, _ = sig.find_peaks(Ls, prominence=5.0, distance=int(0.5 * rate))
    out = []
    for p_ in pk:
        a0 = max(0, p_ - int(2.5 * rate))
        a = a0 + int(np.argmin(Ls[a0:p_]))
        syv = Ls[p_] - Ls[a]
        if (p_ - a) / rate < 0.3 or syv < 6:
            continue
        hp_ = int(np.argmax(e[max(0, p_ - 15):p_ + 16])) + max(0, p_ - 15)     # terävä huippu 30 ms:n verhosta
        katk = bool(e[hp_] - e[hp_:hp_ + int(0.2 * rate) + 1].min() >= 6.0)
        lim = Ls[p_] - 0.7 * syv
        k = np.flatnonzero(Ls[p_:p_ + int(3 * rate)] <= lim)
        lo = p_ + (int(k[0]) if len(k) else int(1.0 * rate))
        out.append({"alku": rnd(a / rate, 2), "huippu": rnd(hp_ / rate, 2), "loppu": rnd(min(lo, len(Ls) - 1) / rate, 2),
                    "syvyys": rnd(syv, 1), "lahde": lahde, "kaista": kaista, "katkeaa": katk,
                    "pudotus_200ms_db": rnd(e[hp_] - e[hp_:hp_ + int(0.2 * rate) + 1].min(), 1)})
    return out


def yhdista_aallot(lista):
    lista = sorted(lista, key=lambda e: -e["syvyys"])
    out = []
    for e in lista:
        if any(abs(e["huippu"] - o["huippu"]) < 0.25 and e["lahde"] == o["lahde"] and e["kaista"] == o["kaista"] for o in out):
            continue
        out.append(e)
    return sorted(out, key=lambda e: e["alku"])


def pudotukset(L, rate, lahde, tason, kova):
    """Äkilliset pudotukset: [t-0,4, t-0,05] keskiarvo - [t+0,1, t+0,6] keskiarvo >= 10 dB kovasta tasosta,
    eikä taso palaa 0,8 s:ssa (max < ennen - 6 dB)."""
    Ls = ndi.gaussian_filter1d(L, 0.02 * rate)
    cs = np.concatenate([[0], np.cumsum(Ls)])
    n = len(Ls)

    def ka(a, b):
        a, b = np.clip(a, 0, n), np.clip(b, 1, n)
        return (cs[b] - cs[a]) / np.maximum(b - a, 1)

    i = np.arange(n)
    pre = ka(i - int(0.4 * rate), i - int(0.05 * rate))
    post = ka(i + int(0.1 * rate), i + int(0.6 * rate))
    d = pre - post
    pk, _ = sig.find_peaks(d, height=10.0, distance=int(1.0 * rate))
    out = []
    mx = ndi.maximum_filter1d(Ls, int(0.7 * rate), origin=-int(0.35 * rate) + 1)
    for p in pk:
        if pre[p] < kova:
            continue
        a = min(n - 1, p + int(0.1 * rate))
        if mx[a] > pre[p] - 6:
            continue
        w0, w1 = max(1, p - int(0.2 * rate)), min(n - 1, p + int(0.3 * rate))
        sl = np.diff(Ls[w0 - 1:w1 + 1])
        t = (w0 + int(np.argmin(sl))) / rate
        out.append({"t": rnd(t, 2), "taso0": rnd(tason(pre[p]), 3), "taso1": rnd(tason(post[p]), 3),
                    "pudotus_db": rnd(d[p], 1), "lahde": lahde})
    return out


# ============================================================================ tekstuuri
def tremolo_kanava(subdb, n):
    """4-12 Hz amplitudimodulaation syvyys (dB-verhon RMS) ja jaksollisuus ali-kaistoissa; max aktiivisista."""
    M, N = subdb.shape
    W = 128   # 0,64 s
    win = np.hanning(W)
    f = np.fft.rfftfreq(W, 1 / FR)
    band = (f >= 4) & (f <= 12)
    ref = (f >= 1) & (f <= 30)
    out = np.zeros(n, np.float32)
    tf = ruudut(n)
    cen = np.clip(np.round(tf * FR).astype(int), W // 2, N - W // 2 - 1)
    idx = cen[:, None] + np.arange(-W // 2, W // 2)[None, :]
    top = subdb.max(0)
    summa = np.zeros(n, np.float32)
    lkm = np.zeros(n, np.float32)
    for m in range(M):
        seg = subdb[m][idx]                              # [n, W]
        act = subdb[m][cen] >= top[cen] - 20
        seg = seg - seg.mean(1, keepdims=True)
        X = np.abs(np.fft.rfft(seg * win, axis=1)) ** 2
        tot = X[:, ref].mean(1) + 1e-9
        pk = X[:, band].max(1) / tot
        rms = np.sqrt(2 * X[:, band].sum(1)) / np.sqrt((win ** 2).sum() * W) * np.sqrt(2)
        v = rms * np.clip((pk - 3.0) / 5.0, 0, 1)      # vain jaksollinen modulaatio (huippu >= 3 x keskitaso)
        summa += v * act
        lkm += act
    out = ndi.gaussian_filter1d(summa / np.maximum(lkm, 1), 0.1 * FPS)   # keskiarvo aktiivisista kaistoista
    return np.clip(out / max(np.percentile(out, 99.5), 1e-9), 0, 1).astype(np.float32)


def cqt_orkesteri(orch):
    import librosa
    hop = 256
    C = np.abs(librosa.cqt(orch.astype(np.float32), sr=SR, hop_length=hop, fmin=librosa.note_to_hz("C2"),
                           n_bins=7 * 24, bins_per_octave=24))
    return C, hop


def syntymat(C, hop):
    """Sävelten synnyt orkesterin CQT:stä (puolisävelet C2..): bini nousee >= 10 dB 23 ms:ssa edeltävän 46 ms:n minimistä,
    on spektrin paikallinen huippu, enintään 24 dB ruudun vahvimman alla ja kestää 150 ms (ei pudotusta > 12 dB).
    Samanaikaisista (<= 15 ms) jää matalin (yläsävelet). Palauttaa [(t, midi)]."""
    rate = SR / hop
    S = C.reshape(C.shape[0] // 2, 2, -1).sum(1)
    Ld = ndi.uniform_filter1d(20 * np.log10(S + 1e-9), 3, axis=1)
    top = ndi.maximum_filter1d(Ld.max(0), int(0.3 * rate))
    a, s = 4, int(0.15 * rate)
    n = Ld.shape[1]
    past = ndi.minimum_filter1d(Ld, 9, axis=1, origin=4)
    rise = np.full_like(Ld, -99.0)
    rise[:, 8:n - a] = Ld[:, 8 + a:] - past[:, 8:n - a]
    peakf = (Ld >= np.roll(Ld, 1, 0)) & (Ld >= np.roll(Ld, -1, 0))
    out = []
    for k in range(Ld.shape[0]):
        pk, _ = sig.find_peaks(rise[k], height=10.0, distance=int(0.1 * rate))
        for t in pk:
            j = min(n - 1, t + a)
            if Ld[k, j] < top[j] - 24 or not peakf[k, j]:
                continue
            seg = Ld[k, j:j + s]
            if len(seg) < s or seg.min() < Ld[k, j] - 12:
                continue
            out.append((t / rate, k + 36))
    out.sort()
    res = []
    for b in out:
        if res and b[0] - res[-1][0] <= 0.015:
            if b[1] < res[-1][1]:
                res[-1] = b
            continue
        res.append(b)
    return res


def _ajot(B, maxgap, minn, minspan, suunnat=(1, -1)):
    """Pisimmät yksisuuntaiset ketjut: seuraava synty 20 ms..maxgap edellisestä, askel 1-7 puolisävelaskelta samaan suuntaan."""
    n = len(B)
    runs = []
    for s in suunnat:
        L = [1] * n
        P = [-1] * n
        for i in range(n):
            for j in range(i - 1, -1, -1):
                dt = B[i][0] - B[j][0]
                if dt > maxgap:
                    break
                if dt < 0.02:
                    continue
                d = s * (B[i][1] - B[j][1])
                if 1 <= d <= 7 and L[j] + 1 > L[i]:
                    L[i] = L[j] + 1
                    P[i] = j
        used = set()
        for i in sorted(range(n), key=lambda i: -L[i]):
            if L[i] < minn or i in used:
                continue
            ch = [i]
            while P[ch[-1]] >= 0:
                ch.append(P[ch[-1]])
            ch = ch[::-1]
            if any(c in used for c in ch):
                continue
            if abs(B[ch[-1]][1] - B[ch[0]][1]) < minspan:
                continue
            used.update(ch)
            runs.append((B[ch[0]][0], B[ch[-1]][0], s, B[ch[0]][1], B[ch[-1]][1], len(ch), [B[c] for c in ch]))
    return sorted(runs, key=lambda r: r[:6])


def pyyhkaisyt(C, hop, maxgap=0.2, minn=8, minspan=14, nolla=40, p_raja=0.05):
    """Pyyhkäisyt (arpeggiot, juoksut, glissandot): sävelten syntyjen yksisuuntainen ketju (>= 7 säveltä, >= 14 puolisävel-
    askelta, väli <= 0,2 s). Jokaiselle ketjulle paikallinen nollamalli: syntyjen sävelet sekoitetaan +-3 s:n ikkunassa
    (ajat säilyvät) 20 kertaa; p = osuus sekoituksista, joissa syntyy yhtä pitkä ketju. Mukaan vain p <= 0,1.
    Ylös + alas <= 0,5 s välein = aalto (alku, huippu, loppu)."""
    B = syntymat(C, hop)
    if len(B) < minn:
        return [], B
    runs = _ajot(B, maxgap, minn, minspan)
    rng = np.random.default_rng(0)
    tB = np.array([b[0] for b in B])
    kB = np.array([b[1] for b in B])
    hyv = []
    for r in runs:
        ii = np.flatnonzero((tB >= r[0] - 3.0) & (tB <= r[1] + 3.0))
        yli = 0
        for _ in range(nolla):
            k2 = rng.permutation(kB[ii])
            Bs = [(tB[i], int(k)) for i, k in zip(ii, k2)]
            if any(x[5] >= r[5] and abs(x[4] - x[3]) >= abs(r[4] - r[3]) for x in _ajot(Bs, maxgap, r[5], minspan, (r[2],))):
                yli += 1
        p = yli / nolla
        if p <= p_raja:
            hyv.append((*r[:6], p, r[6]))
    hyv.sort(key=lambda r: r[:7])
    out, used = [], set()
    for k, (a, b, s, k0, k1, nn, p, sav) in enumerate(hyv):
        if k in used:
            continue
        nxt = hyv[k + 1] if k + 1 < len(hyv) else None
        if nxt and nxt[2] == -s and 0 <= nxt[0] - b <= 0.5:
            used.add(k + 1)
            out.append({"alku": rnd(a, 2), "huippu": rnd(b, 2), "loppu": rnd(nxt[1], 2),
                        "suunta": "ylos-alas" if s > 0 else "alas-ylos", "ala_midi": int(min(k0, nxt[4])),
                        "yla_midi": int(max(k1, nxt[3])), "savelia": nn + nxt[5], "p": rnd(max(p, nxt[6]), 2), "lahde": "orkesteri",
                        "savelet": [[rnd(t_, 3), int(m_)] for t_, m_ in sav + nxt[7]]})
        else:
            out.append({"alku": rnd(a, 2), "huippu": rnd(b if s > 0 else a, 2), "loppu": rnd(b, 2),
                        "suunta": "ylos" if s > 0 else "alas", "ala_midi": int(min(k0, k1)), "yla_midi": int(max(k0, k1)),
                        "savelia": nn, "p": rnd(p, 2), "lahde": "orkesteri", "savelet": [[rnd(t_, 3), int(m_)] for t_, m_ in sav]})
    return out, B


SAVELET = ["C", "Cis", "D", "Es", "E", "F", "Fis", "G", "As", "A", "B", "H"]


def pitkat_aanet(C, hop):
    """Pidetyt orkesteriäänet > 2 s: puolisävelbini on spektrin paikallinen huippu, enintään 15 dB ruudun vahvimman
    alla; aukot <= 0,15 s täytetään; yläsävelet (oktaavi, duodesimi, 2 oktaavia) pudotetaan."""
    rate = SR / hop
    S = C.reshape(C.shape[0] // 2, 2, -1).sum(1)          # puolisävelet C2..
    Ld = 20 * np.log10(np.maximum(S, 1e-9))
    top = Ld.max(0)
    floor = np.percentile(top, 99.5) - 50
    pk = (Ld >= np.roll(Ld, 1, 0)) & (Ld >= np.roll(Ld, -1, 0)) & (Ld >= top[None, :] - 15) & (Ld >= floor)
    segs = []
    for k in range(S.shape[0]):
        m = ndi.binary_closing(pk[k], structure=np.ones(int(0.15 * rate) | 1))
        m = ndi.binary_opening(m, structure=np.ones(5))
        lab, n = ndi.label(m)
        for j in range(1, n + 1):
            ii = np.flatnonzero(lab == j)
            if (ii[-1] - ii[0]) / rate >= 2.0:
                segs.append([k, ii[0], ii[-1], float(np.mean(Ld[k, ii]))])
    keep = []
    for s in segs:
        k, a, b, lv = s
        harm = False
        for o in segs:
            if o[0] in (k - 12, k - 19, k - 24) and min(b, o[2]) - max(a, o[1]) > 0.7 * (b - a) and o[3] >= lv - 6:
                harm = True
                break
        if not harm:
            keep.append(s)
    out = []
    ref = np.percentile(top, 99.5)
    for k, a, b, lv in sorted(keep, key=lambda s: s[1]):
        midi = 36 + k
        out.append({"alku": rnd(a / rate, 2), "loppu": rnd(b / rate, 2), "kesto": rnd((b - a) / rate, 2), "midi": int(midi),
                    "savel": f"{SAVELET[midi % 12]}{midi // 12 - 1}", "taso_db": rnd(lv - ref, 1)})
    return out


def sisaantulot(V, rate=100):
    """Orkesterin kaista nousee hiljaisuudesta: kaista ollut hiljaa >= 0,3 s ja nousee >= 10 dB kynnyksen yli >= 0,3 s:ksi.
    Hiljaa = alle max(kaistan p10 + 6 dB, miksin ref - 55 dB)."""
    out = []
    step = int(1000 / rate)
    for b in range(5):
        e = ndi.uniform_filter1d(V.v["orch"][b], 50)[::step]
        thr = max(np.percentile(e, 10) + 6, V.ref - 55)
        hiljaa = e < thr
        aktiivi = e >= thr + 10
        lab, n = ndi.label(hiljaa)
        for j in range(1, n + 1):
            ii = np.flatnonzero(lab == j)
            if (ii[-1] - ii[0] + 1) / rate < 0.3:
                continue
            k = ii[-1] + 1
            win = aktiivi[k:k + int(0.2 * rate)]
            if not win.any():
                continue
            k2 = k + int(np.argmax(win))
            if aktiivi[k2:k2 + int(0.3 * rate)].mean() < 0.8:
                continue
            seg = e[max(0, k - 5):k2 + 5]
            t = (max(0, k - 5) + int(np.argmax(np.diff(seg)))) / rate if len(seg) > 1 else k / rate
            out.append({"t": rnd(t, 2), "kaista": KN[b], "hiljaa_s": rnd((ii[-1] - ii[0] + 1) / rate, 2),
                        "taso_db": rnd(float(np.max(e[k2:k2 + int(0.3 * rate)])) - V.ref, 1)})
    return sorted(out, key=lambda e: e["t"])


def paksuus_leveys(C, hop, n):
    """paksuus: aktiivisten puolioktaaviryhmien (14) ja spektrihuippujen osuus; leveys: energian 10-90 % rekisteriala."""
    rate = SR / hop
    S = C.reshape(C.shape[0] // 2, 2, -1).sum(1)
    Ld = 20 * np.log10(np.maximum(S, 1e-9))
    top = Ld.max(0)
    floor = np.percentile(top, 99.5) - 55
    g = Ld[:84].reshape(14, 6, -1).max(1)
    act = ((g >= top[None, :] - 24) & (g >= floor)).sum(0) / 14.0
    pk = ((Ld >= np.roll(Ld, 1, 0)) & (Ld >= np.roll(Ld, -1, 0)) & (Ld >= top[None, :] - 30) & (Ld >= floor)).sum(0)
    paks = 0.5 * act + 0.5 * np.clip(pk / 30.0, 0, 1)
    P = S ** 2
    cum = np.cumsum(P, 0) / np.maximum(P.sum(0, keepdims=True), 1e-18)
    p10 = np.argmax(cum >= 0.1, 0)
    p90 = np.argmax(cum >= 0.9, 0)
    lev = np.clip((p90 - p10) / 12.0 / 5.0, 0, 1) * (top >= floor)
    tc = np.arange(S.shape[1]) / rate
    tf = ruudut(n)
    paks = np.interp(tf, tc, ndi.gaussian_filter1d(paks * (top >= floor), 0.3 * rate))
    lev = np.interp(tf, tc, ndi.gaussian_filter1d(lev.astype(float), 0.3 * rate))
    return paks.astype(np.float32), lev.astype(np.float32)


def artikulaatio_kanava(V, hits, n):
    """0 legato ... 1 staccato/pizz: iskujen vaimeneminen 250 ms:ssa (painotettu voimalla) ja verhon laaksojen syvyys."""
    tf = ruudut(n)
    dec = np.zeros(n)
    wsum = np.zeros(n)
    for h in hits:
        if h["lahde"] == "laulu":
            continue
        i = int(round(h["t"] * FPS))
        a, b = max(0, i - 22), min(n, i + 23)
        w = max(h["voima01"], 0.05)
        dec[a:b] += w * np.clip(h["vaimeneminen_db"] / 15.0, 0, 1)
        wsum[a:b] += w
    dterm = dec / np.maximum(wsum, 1e-9)
    e = ndi.uniform_filter1d(V.v["orch"].max(0), 20)[::10]          # 100 Hz, dB
    mx = ndi.maximum_filter1d(e, 31)
    valley = np.clip((mx - e) / 15.0, 0, 1)
    valley = ndi.uniform_filter1d(valley, 50)
    loud = e >= V.ref - 50
    t100 = np.arange(len(e)) / 100
    vt = np.interp(tf, t100, valley * loud)
    art = np.clip(0.6 * dterm + 0.4 * vt, 0, 1)
    return ndi.gaussian_filter1d(art, 0.25 * FPS).astype(np.float32)


# ============================================================================ pääfunktio
def analysoi(mix, stems, beats, n, taso, tlo, thi, kirjaa=log):
    """mix = mono 44,1 kHz, stems = {'vocals','other','bass','drums'}, beats = beat_this-iskut (s), n = ruutuja,
    taso = nykyinen taso-kanava (hiljaisuus/fermaatti), (tlo, thi) = taso-kanavan dB-normalisointi.
    Palauttaa (kanavat {nimi: (arvot, min, max, kuvaus)}, tapahtumat {lista: [...]}, raportti {})."""
    import librosa
    voc = stems["vocals"]
    orch = stems["other"] + stems["bass"] + stems["drums"]
    drums = stems["drums"]
    kesto = len(mix) / SR
    rap = {}
    kirjaa("kaistaverhot (1 kHz)")
    V = Verhot(mix, orch, voc, drums)
    kirjaa("superflux (mix, orkesteri, laulu)")
    ali = [(250 * 2 ** (k / 2), 250 * 2 ** ((k + 1) / 2)) for k in range(10)]
    vuot = {}
    for nimi, x in (("mix", mix), ("orch", orch), ("voc", voc)):
        vuo, teho, sub = superflux(x, ali_kaistat=ali if nimi == "orch" else None)
        vuot[nimi] = (vuo, teho)
        if nimi == "orch":
            subdb = sub
    kirjaa("HPSS-iskuosa (orkesteri)")
    hp = hpss_vuo(orch)
    kirjaa("CQT (orkesteri), sävelharjat, Tapiolan kaistavuo")
    C, hop = cqt_orkesteri(orch)
    harjat = harjaonsetit(C, hop)
    tvuo = tapiola_vuo(orch)
    kirjaa("iskut")
    hits = iskut(V, vuot, hp, harjat, tvuo)

    tf = ruudut(n)
    # ------------------------------------------------ äänekkyys
    kirjaa("äänekkyys (K-painotus)")
    Lk = {nimi: aanekkyys(k_paino(x), 0.4) for nimi, x in (("mix", mix), ("orch", orch), ("voc", voc))}
    Lf = {nimi: aanekkyys(k_paino(x), 0.05) for nimi, x in (("mix", mix), ("orch", orch), ("voc", voc))}
    Lb = {}
    for b, (kn, lo, hi) in enumerate(KAISTAT):
        if b == 0:
            continue
        e = V.v["orch"][b]
        Lb[kn] = ndi.uniform_filter1d(e, 50)[::10]          # 100 Hz, dB (50 ms)
    lo_, hi_ = np.percentile(Lk["mix"], [1, 99.5])

    def tason(L):
        return float(np.clip((L - lo_) / max(hi_ - lo_, 1e-9), 0, 1))

    t100 = np.arange(len(Lk["mix"])) / 100.0
    ork_a = np.clip((np.interp(tf, t100, Lk["orch"]) - lo_) / (hi_ - lo_), 0, 1).astype(np.float32)
    lau_a = np.clip((np.interp(tf, t100, Lk["voc"]) - lo_) / (hi_ - lo_), 0, 1).astype(np.float32)
    L2 = aanekkyys(k_paino(mix), 0.2)
    dL = np.gradient(ndi.gaussian_filter1d(L2, 0.2 * 100)) * 100          # dB/s
    paisu = np.interp(tf, t100, dL)
    paisu = np.clip(paisu / max(np.percentile(np.abs(paisu), 99), 1e-9), -1, 1).astype(np.float32)
    dLp = np.gradient(ndi.gaussian_filter1d(Lk["mix"], 1.5 * 100)) * 100
    paisu_p = np.interp(tf, t100, dLp)
    paisu_p = np.clip(paisu_p / max(np.percentile(np.abs(paisu_p), 99), 1e-9), -1, 1).astype(np.float32)

    kirjaa("paisutukset, aallot, pudotukset")
    pa_all, hi_all = [], []
    for nimi, lah in (("mix", "kokonais"), ("orch", "orkesteri"), ("voc", "laulu")):
        soi_raja = max(float(np.percentile(Lk[nimi], 10)) + 6, hi_ - 40)
        p_, h_ = rampit(Lk[nimi], 100, lah, tason, soi_raja)
        pa_all += p_
        hi_all += h_
    paisutukset = yhdista_paallekkaiset(pa_all, "huippu")
    hiipumiset = yhdista_paallekkaiset(hi_all, "loppu")
    aa = aallot(Lf["orch"], 100, "orkesteri", "kaikki") + aallot(Lf["voc"], 100, "laulu", "kaikki")
    for kn, L in Lb.items():
        if kn in ("korkea", "kirkas"):
            continue
        aa += aallot(L, 100, "orkesteri", kn, min_db=4.0)
    # viulukaista (korkea 2-6 kHz) ja kirkas omalla aaltomittarillaan (nuotit yhdistetty, katkeaminen terävästä verhosta)
    aa += kaista_aallot(V.v["orch"][3], "orkesteri", "korkea") + kaista_aallot(V.v["orch"][4], "orkesteri", "kirkas")
    aallot_ = yhdista_aallot(aa)
    kova = float(np.percentile(Lf["mix"], 40))
    pud = pudotukset(Lf["mix"], 100, "kokonais", tason, kova) + \
        pudotukset(Lf["orch"], 100, "orkesteri", tason, float(np.percentile(Lf["orch"], 40)))
    pud.sort(key=lambda e: e["t"])
    pud2 = []
    for e in pud:
        if pud2 and abs(e["t"] - pud2[-1]["t"]) < 0.5:
            if e["pudotus_db"] > pud2[-1]["pudotus_db"]:
                pud2[-1] = e
            continue
        pud2.append(e)

    # ------------------------------------------------ tempo
    kirjaa("tempo")
    bpm, pulssi, kert = tempokayra(beats, n, kesto)
    kiih, hid = tempo_tapahtumat(bpm, pulssi)
    muutos = np.gradient(np.log(np.maximum(bpm, 1))) * FPS * 100
    muutos = ndi.gaussian_filter1d(muutos, 1.0 * FPS).astype(np.float32)
    ferm = fermaatit(beats, taso, n)
    luot, matala_tempo = tempo_luotettavuus(hits, bpm, pulssi, n)
    rap["tempo_luotettava_osuus"] = rnd(float(luot.mean()), 3)
    rap["tempo_luotettava_pulssissa"] = rnd(float(luot[pulssi >= 0.4].mean()) if (pulssi >= 0.4).any() else 0.0, 3)
    o100 = librosa.onset.onset_strength(y=orch.astype(np.float32), sr=SR, hop_length=441, n_fft=2048, aggregate=np.mean)
    osuus, nt, vahva = tempogrammi_tarkistus(o100, bpm, pulssi)
    tri = triolit(o100, beats)
    rap["tempogrammi_yhtapitavyys"] = rnd(osuus, 3)
    rap["tempogrammi_kayran_sijoitus"] = rnd(vahva, 3)
    rap["tempogrammi_ruutuja"] = nt
    rap["iskutaso_taitot"] = int(np.sum(kert != 1.0)) if len(kert) else 0
    rap["iskuvaleja"] = int(len(kert))

    # ------------------------------------------------ tekstuuri
    kirjaa("tekstuuri (tiheys, tremolo, CQT: pyyhkäisyt, pitkät, paksuus, leveys)")
    ht = np.array([h["t"] for h in hits])
    tih = np.zeros(n)
    for t in ht:
        i = int(round(t * FPS))
        if 0 <= i < n:
            tih[i] += 1
    tiheys = (ndi.gaussian_filter1d(tih, 0.5 * FPS) * FPS).astype(np.float32)
    trem = tremolo_kanava(subdb, n)
    pyy, _ = pyyhkaisyt(C, hop)
    pit = pitkat_aanet(C, hop)
    paks, lev = paksuus_leveys(C, hop, n)
    sis = sisaantulot(V)
    art = artikulaatio_kanava(V, hits, n)

    for h in hits:
        h.pop("_s", None)
    ch = {
        "tempo": (bpm, 30, 200, "tempo bpm (beat_this-iskut, oktaavivirheet jatkuvuudella, tasoitus 0,75 s); vapaissa kohdissa interpoloitu, ks. pulssi"),
        "tempo_muutos": (muutos, -20, 20, "tempon muutosnopeus %/s (d ln bpm/dt, tasoitus ~2 s); + kiihtyy, - hidastuu"),
        "pulssi": (pulssi, 0, 1, "pulssin selkeys 0..1 (iskuja tiheästi ja säännöllisesti +-1,5 s); alle 0,35 tempo epävarma"),
        "paisu": (paisu, -1, 1, "äänekkyyden muutos (K-paino, miksi, d/dt tasoitus 0,4 s), +-1 = p99 |dL/dt|; + paisuu, - hiipuu"),
        "paisu_pitka": (paisu_p, -1, 1, "pitkä paisunta (sama, tasoitus 3 s)"),
        "orkesteri_aanekkyys": (ork_a, 0, 1, "orkesterin K-painotettu äänekkyys 0,4 s (miksin LUFS p1..p99,5 -asteikolla)"),
        "laulu_aanekkyys": (lau_a, 0, 1, "laulun K-painotettu äänekkyys 0,4 s (samalla asteikolla)"),
        "tiheys": (tiheys, 0, 15, "iskutiheys 1/s (aksentit, Gauss 0,5 s)"),
        "tremolo": (trem, 0, 1, "jaksollinen 4-12 Hz amplitudimodulaatio orkesterin 250-8000 Hz:n puolioktaaveissa (tremolo/trilli/nopea toisto); syvyys x jaksollisuus, p99,5 = 1"),
        "paksuus": (paks, 0, 1, "orkestraation paksuus: aktiiviset puolioktaavit (14) ja spektrihuiput (30) orkesteristemmissä"),
        "artikulaatio": (art, 0, 1, "0 legato .. 1 staccato/pizz: iskujen vaimeneminen 250 ms:ssa + verhon laaksot"),
        "leveys": (lev, 0, 1, "rekisterin ala: orkesterin energian 10-90 % väli oktaaveina / 5"),
        "tempo_luotettava": (luot, 0, 1, "1 = tempokäyrä vahvistettu matalan pulssin (sellot/kontrabassot) iskuväleistä ja pulssi >= 0,4; 0 = ei vahvistusta"),
    }
    ev = {"aksentit": hits, "kiihdytykset": kiih, "hidastukset": hid, "fermaatit": ferm, "triolit": tri,
          "paisutukset": paisutukset, "hiipumiset": hiipumiset, "aallot": aallot_, "pudotukset": pud2,
          "pyyhkaisyt": pyy, "pitkat": pit, "sisaantulot": sis}
    rap["normalisointi_aanekkyys_LUFS"] = [rnd(lo_, 2), rnd(hi_, 2)]
    return ch, ev, rap
