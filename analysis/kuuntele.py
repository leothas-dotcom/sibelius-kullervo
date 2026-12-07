r"""Cuejen tarkistus korvalla ja silmällä.

  .venv\Scripts\python.exe -I analysis\kuuntele.py mono1 mono2            klikkiraidat + kartat (runs/cuet/)
  .venv\Scripts\python.exe -I analysis\kuuntele.py mono1 --ikkunat 105,115,...   käsitarkistuksen kuvat (ei ilmaisimen merkintöjä)
  .venv\Scripts\python.exe -I analysis\kuuntele.py mono1 --arvioi runs/cuet/tarkistus/gt_mono1.json   tarkkuus/saanti

Klikkiraita runs/cuet/<p>_klikit.wav (48 kHz stereo): soundtrack -6 dB + vasemmalla/oikealla:
  aksentit     lyhyt klikki, sävelkorkeus kaistan mukaan (matala 220 Hz ... kirkas 3,5 kHz), voimakkuus voima01:n mukaan;
               laulun iskut oikealla, orkesterin vasemmalla, molemmat keskellä
  tempo        hiljainen puupalikka tempokäyrän tahdissa (vaihe = tempon integraali), vain kun pulssi > 0,35
  paisutukset  nouseva siniliuku (paisutus) / laskeva (hiipuminen) koko rampin ajan, hiljaa
  aallot       lyhyt sumisevan siniliu'un kaari (huippu = korkein), katkeava aalto päättyy napsaukseen
  pudotukset   matala 'tump'
  pyyhkaisyt   nopea liuku suunnan mukaan
Kartta runs/cuet/<p>_kartta_NN.png: 60 s / rivi, log-mel (miksi), stemmien äänekkyys, tapahtumat, tempo.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
KAISTA_HZ = {"matala": 220.0, "keski_matala": 440.0, "keski": 880.0, "korkea": 1760.0, "kirkas": 3520.0}
KAISTAVARI = {"matala": "#d62728", "keski_matala": "#ff7f0e", "keski": "#2ca02c", "korkea": "#1f77b4", "kirkas": "#9467bd"}


def lataa(p):
    ev = json.loads((ROOT / "annotations" / f"tapahtumat_{p}.json").read_text(encoding="utf-8"))
    meta = json.loads((ROOT / "build" / p / "ohjaus.json").read_text(encoding="utf-8"))
    F = np.fromfile(ROOT / "build" / p / "ohjaus.f32", dtype="<f4").reshape(meta["frames"], meta["kanavia"])
    idx = {k["nimi"]: i for i, k in enumerate(meta["kanavat"])}
    return ev, meta, F, idx


# ------------------------------------------------------------------------------------------------ klikkiraita
def klikkiraita(p, kaikki=False):
    """kaikki=False: vain selvät iskut (selva) + tempo, dynamiikka, aallot, pyyhkäisyt, triolit -> <p>_klikit.wav.
    kaikki=True: lisäksi kaikki muut tunnistetut iskut hiljaisina rasahduksina -> <p>_klikit_kaikki.wav."""
    ev, meta, F, idx = lataa(p)
    x, sr = sf.read(ROOT / "build" / p / "soundtrack.wav", dtype="float32", always_2d=True)
    n = len(x)
    out = 0.5 * x                                     # -6 dB
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)

    def lisaa(sig_, t, pan=0.0):
        i = int(round(t * sr))
        if i >= n or i + len(sig_) <= 0:
            return
        a, b = max(0, i), min(n, i + len(sig_))
        s = sig_[a - i:b - i]
        L[a:b] += s * np.sqrt(0.5 * (1 - pan))
        R[a:b] += s * np.sqrt(0.5 * (1 + pan))

    def klikki(f, amp, dur=0.035):
        tt = np.arange(int(dur * sr)) / sr
        env = np.exp(-tt / (dur / 5)) * np.minimum(1, tt / 0.0005)
        return (amp * env * np.sin(2 * np.pi * f * tt)).astype(np.float32)

    rng = np.random.default_rng(0)
    rasahdus = (0.025 * rng.standard_normal(int(0.004 * sr)) * np.hanning(int(0.004 * sr))).astype(np.float32)
    for h in ev["aksentit"]:
        pan = {"orkesteri": -0.6, "laulu": 0.6}.get(h.get("lahde"), 0.0)
        if h.get("selva", True):
            amp = 0.10 + 0.40 * float(h.get("voima01", min(h["voima"], 1.5) / 1.5))
            lisaa(klikki(KAISTA_HZ.get(h.get("kaista"), 880.0), amp), h["t"], pan)
        elif kaikki:
            lisaa(rasahdus, h["t"], pan)
    # triolit: kolme korkeaa tikkiä lyönnin kolmasosiin
    for e in ev.get("triolit", []):
        for b0 in e["iskut"]:
            d = (e["loppu"] - e["alku"]) / max(e["lyonteja"], 1)
            for k in range(3):
                lisaa(klikki(5000, 0.06, 0.01), b0 + k * d / 3, 0.0)
    # tempo: puupalikka, vaihe = tempon integraali (iskut/s), vain selkeässä pulssissa
    if "tempo" in idx:
        bpm = F[:, idx["tempo"]].astype(float)
        pul = F[:, idx["pulssi"]] if "pulssi" in idx else np.ones(len(bpm))
        ph = np.cumsum(bpm / 60.0 / meta["fps"])
        k = np.flatnonzero(np.diff(np.floor(ph)) > 0)
        tt = np.arange(int(0.02 * sr)) / sr
        blk = (0.06 * np.exp(-tt / 0.004) * np.sin(2 * np.pi * 1200 * tt)).astype(np.float32)
        for i in k:
            if pul[i] > 0.35:
                lisaa(blk, (i + 1) / meta["fps"], 0.0)

    def liuku(t0, t1, f0, f1, amp, pan=0.0, napsu=False):
        d = max(t1 - t0, 0.05)
        tt = np.arange(int(d * sr)) / sr
        f = f0 * (f1 / f0) ** (tt / d)
        ph = 2 * np.pi * np.cumsum(f) / sr
        env = np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / (0.003 if napsu else 0.08))
        lisaa((amp * env * np.sin(ph)).astype(np.float32), t0, pan)
        if napsu:
            lisaa(klikki(2500, 0.15, 0.015), t1, pan)

    for e in ev.get("paisutukset", []):
        liuku(e["alku"], e["huippu"], 150, 300, 0.05)
    for e in ev.get("hiipumiset", []):
        liuku(e["alku"], e["loppu"], 300, 150, 0.05)
    for e in ev.get("aallot", []):
        if e.get("kaista") not in ("kaikki", "korkea"):
            continue                       # vain orkesteri kokonaisuutena, viulukaista ja laulu (muut kaistat kartassa)
        pan = 0.6 if e["lahde"] == "laulu" else -0.6
        liuku(e["alku"], e["huippu"], 500, 750, 0.04, pan, napsu=e.get("katkeaa", False))
        if not e.get("katkeaa"):
            liuku(e["huippu"], e["loppu"], 750, 500, 0.03, pan)
    for e in ev.get("pudotukset", []):
        tt = np.arange(int(0.15 * sr)) / sr
        lisaa((0.3 * np.exp(-tt / 0.04) * np.sin(2 * np.pi * 70 * tt)).astype(np.float32), e["t"])
    for e in ev.get("pyyhkaisyt", []):
        up = e["suunta"].startswith("ylos")
        liuku(e["alku"], e["huippu"] if e["huippu"] > e["alku"] + 0.05 else e["loppu"], 1000 if up else 4000, 4000 if up else 1000, 0.05)
        if e["loppu"] > e["huippu"] + 0.05:
            liuku(e["huippu"], e["loppu"], 4000 if up else 1000, 1000 if up else 4000, 0.05)
    out[:, 0] += L
    out[:, 1] += R
    pk = np.abs(out).max()
    if pk > 0.99:
        out *= 0.99 / pk
    d = ROOT / "runs" / "cuet"
    d.mkdir(parents=True, exist_ok=True)
    nimi = f"{p}_klikit{'_kaikki' if kaikki else ''}.wav"
    sf.write(d / nimi, out, sr, subtype="PCM_16")
    print(f"{p}: runs/cuet/{nimi} ({n / sr:.1f} s)")


# ------------------------------------------------------------------------------------------------ kartta
def kartta(p, rivi_s=60.0):
    import librosa
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ev, meta, F, idx = lataa(p)
    mono, sr = sf.read(ROOT / "build" / p / "soundtrack.wav", dtype="float32", always_2d=True)
    mono = librosa.resample(mono.mean(1), orig_sr=sr, target_sr=22050)
    sr = 22050
    M = librosa.power_to_db(librosa.feature.melspectrogram(y=mono, sr=sr, n_fft=2048, hop_length=220, n_mels=128,
                                                           fmin=30, fmax=11000), ref=np.max)
    tM = np.arange(M.shape[1]) * 220 / sr
    tf = np.arange(meta["frames"]) / meta["fps"]
    kesto = meta["kesto_s"]
    d = ROOT / "runs" / "cuet"
    d.mkdir(parents=True, exist_ok=True)
    for r, a in enumerate(np.arange(0, kesto, rivi_s)):
        b = a + rivi_s
        fig, ax = plt.subplots(4, 1, figsize=(24, 11), sharex=True, gridspec_kw={"height_ratios": [3, 1.6, 1.6, 1.2]})
        m = (tM >= a) & (tM < b)
        ax[0].imshow(M[:, m], aspect="auto", origin="lower", extent=[a, min(b, tM[m][-1]), 0, 128], cmap="magma",
                     vmin=-80, vmax=0)
        ax[0].set_ylabel("log-mel (miksi)")
        for h in ev["aksentit"]:
            if a <= h["t"] < b:
                v = float(h.get("voima01", 0.5))
                y0 = {"orkesteri": 100, "laulu": 112, "molemmat": 106}.get(h.get("lahde"), 106)
                if h.get("selva", True):
                    ax[0].plot([h["t"], h["t"]], [y0, y0 + 4 + 12 * v], color=KAISTAVARI.get(h.get("kaista"), "w"), lw=0.8 + 2 * v)
                else:
                    ax[0].plot([h["t"], h["t"]], [y0, y0 + 3], color="0.75", lw=0.4)
        for e in ev.get("triolit", []):
            if e["loppu"] >= a and e["alku"] < b:
                ax[0].axvspan(e["alku"], e["loppu"], ymin=0.0, ymax=0.06, color="yellow", alpha=0.8)
        for e in ev.get("pyyhkaisyt", []):
            if e["loppu"] >= a and e["alku"] < b:
                ax[0].plot([e["alku"], e["huippu"], e["loppu"]], [20, 60, 20] if e["suunta"].startswith("ylos") else [60, 20, 60],
                           color="cyan", lw=2)
        for e in ev.get("pitkat", []):
            if e["loppu"] >= a and e["alku"] < b:
                y = (e["midi"] - 36) / 84 * 90 + 5
                ax[0].plot([e["alku"], e["loppu"]], [y, y], color="lime", lw=1.2, alpha=0.7)
        kk = (tf >= a) & (tf < b)
        for nimi, c in (("orkesteri_aanekkyys", "tab:orange"), ("laulu_aanekkyys", "tab:blue"), ("taso", "0.5")):
            if nimi in idx:
                ax[1].plot(tf[kk], F[kk, idx[nimi]], color=c, lw=1, label=nimi)
        for e in ev.get("paisutukset", []):
            if e["huippu"] >= a and e["alku"] < b:
                ax[1].annotate("", xy=(e["huippu"], e["taso1"]), xytext=(e["alku"], e["taso0"]),
                               arrowprops=dict(arrowstyle="->", color="red", lw=2))
        for e in ev.get("hiipumiset", []):
            if e["loppu"] >= a and e["alku"] < b:
                ax[1].annotate("", xy=(e["loppu"], e["taso1"]), xytext=(e["alku"], e["taso0"]),
                               arrowprops=dict(arrowstyle="->", color="purple", lw=2))
        for e in ev.get("pudotukset", []):
            if a <= e["t"] < b:
                ax[1].axvline(e["t"], color="black", lw=1.5, ls="--")
        ax[1].set_ylim(0, 1.05)
        ax[1].legend(loc="upper left", fontsize=7, ncol=3)
        ax[1].set_ylabel("äänekkyys")
        if "paisu" in idx:
            ax[2].plot(tf[kk], F[kk, idx["paisu"]], color="tab:red", lw=0.8, label="paisu")
            ax[2].plot(tf[kk], F[kk, idx["paisu_pitka"]], color="darkred", lw=1.6, label="paisu_pitka")
            ax[2].plot(tf[kk], F[kk, idx["tremolo"]], color="tab:green", lw=0.8, label="tremolo")
            ax[2].plot(tf[kk], F[kk, idx["tiheys"]] / 15, color="tab:gray", lw=0.8, label="tiheys/15")
        for e in ev.get("aallot", []):
            if e["loppu"] >= a and e["alku"] < b and e.get("kaista") in ("kaikki", "korkea"):
                y = (-0.9 if e.get("kaista") == "korkea" else -0.75) if e["lahde"] == "orkesteri" else -0.6
                ax[2].plot([e["alku"], e["huippu"], e["loppu"]], [y, y + 0.25, y + (0.25 if e.get("katkeaa") else 0)],
                           color="tab:orange" if e["lahde"] == "orkesteri" else "tab:blue", lw=1.5)
                if e.get("katkeaa"):
                    ax[2].plot([e["huippu"]], [y + 0.25], "kx", ms=5)
        ax[2].set_ylim(-1.05, 1.05)
        ax[2].axhline(0, color="k", lw=0.4)
        ax[2].legend(loc="upper left", fontsize=7, ncol=4)
        if "tempo" in idx:
            bpm = F[kk, idx["tempo"]]
            pul = F[kk, idx["pulssi"]]
            ax[3].plot(tf[kk], np.where(pul > 0.35, bpm, np.nan), color="k", lw=1.5, label="tempo (pulssi > 0,35)")
            ax[3].plot(tf[kk], np.where(pul <= 0.35, bpm, np.nan), color="0.7", lw=1, label="tempo (epävarma)")
            if "tempo_luotettava" in idx:
                lu = F[kk, idx["tempo_luotettava"]]
                ax[3].plot(tf[kk], np.where(lu > 0.5, bpm, np.nan), color="tab:green", lw=4, alpha=0.5, label="vahvistettu matalasta pulssista")
        isk = np.array(ev["iskut"])
        isk = isk[(isk >= a) & (isk < b)]
        if len(isk) > 1:
            ax[3].plot((isk[1:] + isk[:-1]) / 2, 60 / np.diff(isk), ".", color="tab:blue", ms=3, label="beat_this 60/IBI")
        for e in ev.get("kiihdytykset", []):
            if e["loppu"] >= a and e["alku"] < b:
                ax[3].annotate("", xy=(e["loppu"], e["bpm1"]), xytext=(e["alku"], e["bpm0"]),
                               arrowprops=dict(arrowstyle="->", color="red", lw=2))
        for e in ev.get("hidastukset", []):
            if e["loppu"] >= a and e["alku"] < b:
                ax[3].annotate("", xy=(e["loppu"], e["bpm1"]), xytext=(e["alku"], e["bpm0"]),
                               arrowprops=dict(arrowstyle="->", color="purple", lw=2))
        for e in ev.get("fermaatit", []):
            if e["loppu"] >= a and e["alku"] < b and e.get("soi"):
                ax[3].axvspan(e["alku"], e["loppu"], color="gold", alpha=0.3)
        ax[3].set_ylim(30, 170)
        ax[3].set_ylabel("bpm")
        ax[3].legend(loc="upper left", fontsize=7, ncol=3)
        ax[3].set_xlim(a, b)
        ax[3].set_xticks(np.arange(a, b + 0.01, 5))
        ax[3].set_xticks(np.arange(a, b, 1), minor=True)
        for x_ in ax:
            x_.grid(True, axis="x", which="major", color="w" if x_ is ax[0] else "0.8", lw=0.5)
        ax[0].set_title(f"{p} {a:.0f}-{b:.0f} s   selvät iskut: väri = kaista (pun matala, or keski_matala, vihr keski, sin korkea, vio kirkas),"
                        f" korkeus = voima01, ylin rivi laulu, harmaa = muu tunnistettu isku; syaani = pyyhkäisy; vihreä = pitkä ääni; keltainen = triolit", fontsize=9)
        fig.tight_layout()
        fig.savefig(d / f"{p}_kartta_{r:02d}.png", dpi=70)
        plt.close(fig)
    print(f"{p}: kartat runs/cuet/{p}_kartta_00..{r:02d}.png")


# ------------------------------------------------------------------------------------------------ käsitarkistus
def ikkunakuvat(p, alut, kesto=10.0):
    """Tarkistuskuva ilman ilmaisimen merkintöjä: orkesteri- ja laulustemmin spektrogrammi (5 ms hop) +
    orkesterin kaistaverhot (dB) + laulun verho. Kuvasta luetaan iskut silmällä (ei korvalla)."""
    import librosa
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import cuet
    st = {k: sf.read(ROOT / "build" / p / "stems" / f"{k}.wav", dtype="float32")[0] for k in ("vocals", "other", "bass", "drums")}
    orch = st["other"] + st["bass"] + st["drums"]
    voc = st["vocals"]
    SR = 44100
    d = ROOT / "runs" / "cuet" / "tarkistus"
    d.mkdir(parents=True, exist_ok=True)
    for a in alut:
        b = a + kesto
        i0, i1 = int(max(0, a - 0.2) * SR), int((b + 0.2) * SR)
        fig, ax = plt.subplots(4, 1, figsize=(22.4, 13), sharex=True, gridspec_kw={"height_ratios": [3, 1.6, 2, 1]})
        for k, (x, nimi) in enumerate(((orch, "orkesteri"), (voc, "laulu"))):
            seg = x[i0:i1]
            S = np.abs(librosa.stft(seg, n_fft=1024, hop_length=220))
            Sd = librosa.amplitude_to_db(S, ref=np.max)
            fr = librosa.fft_frequencies(sr=SR, n_fft=1024)
            t = max(0, a - 0.2) + np.arange(S.shape[1]) * 220 / SR
            sel = fr >= 30
            ax[k].pcolormesh(t, fr[sel], Sd[sel], shading="auto", cmap="magma", vmin=-70, vmax=0)
            ax[k].set_yscale("log")
            ax[k].set_ylim(30, 12000)
            ax[k].set_ylabel(nimi)
        tt = np.arange(i0, i1, 44) / SR
        for bi, (kn, lo, hi) in enumerate(cuet.KAISTAT):
            e = cuet.db(cuet.kaistaverho(orch[i0:i1], lo, hi, cuet.VERHO_IKKUNA_MS[bi]))
            te = max(0, a - 0.2) + np.arange(len(e)) / 1000
            ax[2].plot(te, e, color=KAISTAVARI[kn], lw=0.8, label=kn)
        ax[2].legend(loc="upper left", fontsize=8, ncol=5)
        ax[2].set_ylabel("orkesteri dB")
        lo_ = np.percentile(ax[2].get_lines()[0].get_ydata(), 5)
        ev_ = cuet.db(cuet.laajaverho(voc[i0:i1]))
        ax[3].plot(max(0, a - 0.2) + np.arange(len(ev_)) / 1000, ev_, color="tab:blue", lw=0.8)
        ax[3].set_ylabel("laulu dB")
        ax[3].set_xlim(a, b)
        ax[3].set_xticks(np.arange(a, b + 0.001, 0.5))
        ax[3].set_xticks(np.arange(a, b, 0.1), minor=True)
        for x_ in ax:
            x_.grid(True, axis="x", which="major", color="0.6", lw=0.6)
            x_.grid(True, axis="x", which="minor", color="0.85" if x_ in ax[2:] else "0.4", lw=0.3)
        ax[0].set_title(f"{p} {a:.1f}-{b:.1f} s (tarkistusikkuna, ei ilmaisimen merkintöjä)")
        fig.tight_layout()
        fig.savefig(d / f"gt_{p}_{a:06.1f}.png", dpi=70)
        plt.close(fig)
        print("kuva", d / f"gt_{p}_{a:06.1f}.png")


_STEMMIT = {}


def _stemmit(p):
    if p not in _STEMMIT:
        st = {k: sf.read(ROOT / "build" / p / "stems" / f"{k}.wav", dtype="float32")[0] for k in ("vocals", "other", "bass", "drums")}
        _STEMMIT[p] = {"o": st["other"] + st["bass"] + st["drums"], "v": st["vocals"]}
    return _STEMMIT[p]


def tarkenna_gt(p, gt, haku=0.12):
    """Silmällä luettu aika (+-10-150 ms) -> numeerinen alku lähteen omasta stemmistä, haku +-haku s:
    laulu: laajakaistaisen verhon (10 ms) kuoppa >= 6 dB ja sitä seuraava nousu; alku = ensimmäinen ylitys kuoppa + 3 dB.
    orkesteri: kaistan (1 ms verho) nousu >= 6 dB; alku = ensimmäinen 10 ms kestävä ylitys edeltävä mediaani + 3 dB.
    Kumpikin on 'polvi' (nousun alku), eri määritelmä kuin ilmaisimen nousun puoliväli. Ei osumaa -> None."""
    import cuet
    src = _stemmit(p)
    SR = 44100
    out = []
    for g in gt:
        x = src[g.get("l", "o")]
        t0 = g["t"]
        a0 = max(0.0, t0 - 0.5)
        seg = x[int(a0 * SR):int((t0 + 0.4) * SR)]
        best = None
        if g.get("l", "o") == "v":
            e = cuet.db(sum(cuet.kaistaverho(seg, lo, hi, 5) for _, lo, hi in cuet.KAISTAT))
            import scipy.ndimage as ndi
            e = ndi.uniform_filter1d(e, 10)
            for k in range(int((t0 - haku - a0) * 1000), int((t0 + haku - a0) * 1000)):
                if k < 60 or k + 60 >= len(e):
                    continue
                kuoppa = e[k - 60:k].min()
                post = e[k + 10:k + 50].mean()
                if post - kuoppa >= 6 and e[k] >= kuoppa + 3 and e[k - 1] < kuoppa + 3:
                    tk = a0 + k / 1000
                    if best is None or abs(tk - t0) < abs(best - t0):
                        best = tk
        else:
            paras = None
            for bi, (kn, lo, hi) in enumerate(cuet.KAISTAT):
                e = cuet.db(cuet.kaistaverho(seg, lo, hi, 5 if bi > 0 else 12))
                for k in range(int((t0 - haku - a0) * 1000), int((t0 + haku - a0) * 1000)):
                    if k < 100 or k + 60 >= len(e):
                        continue
                    pre = np.median(e[k - 100:k - 20])
                    if e[k - 1] <= pre + 3 < e[k] and (e[k:k + 10] > pre + 3).all() and e[k:k + 60].max() - pre >= 6:
                        tk = a0 + k / 1000
                        nous = e[k:k + 60].max() - pre
                        if paras is None or abs(tk - t0) + 0.002 * (paras[1] - nous) < abs(paras[0] - t0):
                            paras = (tk, nous)
            best = paras[0] if paras else None
        out.append({**g, "t_polvi": round(best, 3) if best is not None else None})
    return out


def arvioi(p, gt_path, tol=0.05, hits_path=None):
    """Saanti selvistä (A) iskuista, tarkkuus kaikista ilmaisimen iskuista (A tai B osuma = oikein). Pariutus numeeriseen
    alkuun (tarkenna_gt; jos ei löydy, silmäaikaan), ahne: A ensin, lähin <= tol. Ajoitusvirhe A:sta kahdella tavalla:
    silmäaikaan ja polveen (nousun alku: ilmaisimen puoliväli on sen jälkeen määritelmän mukaan)."""
    if hits_path:
        aks = json.loads(Path(hits_path).read_text(encoding="utf-8"))
    else:
        aks = lataa(p)[0]["aksentit"]
    gt = json.loads(Path(gt_path).read_text(encoding="utf-8"))
    rows, kaikki_err, kaikki_k = [], [], []
    tot = {"A": 0, "A_ok": 0, "B": 0, "B_ok": 0, "det": 0, "vaara": 0}
    for w in gt["ikkunat"]:
        a, b = w["alku"], w["alku"] + w.get("kesto", 10.0)
        g = tarkenna_gt(p, w["iskut"])
        det = [h for h in aks if a <= h["t"] < b]
        used = set()
        okA, err, miss, okB, errk = 0, [], [], 0, []
        for luokka in ("A", "B"):
            for x in sorted([x for x in g if x.get("k", "A") == luokka], key=lambda x: x["t"]):
                tref = x["t_polvi"] if x["t_polvi"] is not None else x["t"]
                cand = [(abs(h["t"] - tref), j) for j, h in enumerate(det) if j not in used and abs(h["t"] - tref) <= tol]
                if cand:
                    _, j = min(cand)
                    used.add(j)
                    if luokka == "A":
                        okA += 1
                        err.append(det[j]["t"] - x["t"])
                        if x["t_polvi"] is not None:
                            errk.append(det[j]["t"] - x["t_polvi"])
                    else:
                        okB += 1
                elif luokka == "A":
                    miss.append(round(x["t"], 2))
        nA = sum(1 for x in g if x.get("k", "A") == "A")
        nB = len(g) - nA
        false = [round(h["t"], 2) for j, h in enumerate(det) if j not in used]
        tot["A"] += nA; tot["A_ok"] += okA; tot["B"] += nB; tot["B_ok"] += okB; tot["det"] += len(det); tot["vaara"] += len(false)
        kaikki_err += err
        kaikki_k += errk
        e_ms = np.abs(np.array(err)) * 1000 if err else np.array([np.nan])
        rows.append({"ikkuna": f"{a:.0f}-{b:.0f}", "taso": w.get("taso", ""), "A": nA, "A_loytyi": okA, "B": nB, "B_loytyi": okB,
                     "ilmaisin": len(det), "vaarat": len(false), "puuttuvat_A": miss, "vaarat_t": false,
                     "virhe_med_ms": round(float(np.nanmedian(e_ms)), 1), "virhe_p95_ms": round(float(np.nanpercentile(e_ms, 95)), 1)})
    e = np.abs(np.array(kaikki_err)) * 1000
    yht = {"A": tot["A"], "A_loytyi": tot["A_ok"], "saanti_A": round(tot["A_ok"] / max(1, tot["A"]), 3),
           "B": tot["B"], "B_loytyi": tot["B_ok"], "ilmaisin": tot["det"], "vaarat": tot["vaara"],
           "tarkkuus": round(1 - tot["vaara"] / max(1, tot["det"]), 3),
           "virhe_med_ms": round(float(np.median(e)), 1) if len(e) else None,
           "virhe_p95_ms": round(float(np.percentile(e, 95)), 1) if len(e) else None,
           "virhe_etumerkki_med_ms": round(float(np.median(kaikki_err) * 1000), 1) if kaikki_err else None,
           "polvi_virhe_med_ms": round(float(np.median(np.abs(kaikki_k)) * 1000), 1) if kaikki_k else None,
           "polvi_virhe_p95_ms": round(float(np.percentile(np.abs(kaikki_k), 95) * 1000), 1) if kaikki_k else None,
           "polvi_etumerkki_med_ms": round(float(np.median(kaikki_k) * 1000), 1) if kaikki_k else None}
    return rows, yht


def opas(p):
    """Kuunteluoppaan nimeämät tapahtumat (runs/cuet/tarkistus/kuunteluopas_tapahtumat.json) -> löytyikö datasta, missä
    ajassa ja mistä listasta. Tulostaa taulukon ja kirjoittaa runs/cuet/tarkistus/kuunteluopas_tulos_<p>.txt."""
    ev, meta, F, idx = lataa(p)
    lista = json.loads((ROOT / "runs" / "cuet" / "tarkistus" / "kuunteluopas_tapahtumat.json").read_text(encoding="utf-8"))[p]
    vanha = ev.get("aksentit_v1", [])
    tf = np.arange(meta["frames"]) / meta["fps"]
    rivit = []

    def lahin(L, t, tol, ehto=lambda x: True, k="t"):
        c = [x for x in L if ehto(x) and abs(x[k] - t) <= tol]
        return min(c, key=lambda x: abs(x[k] - t)) if c else None

    def paallekkain(L, a, b, tol, k0="alku", k1="loppu"):
        b = a if b is None else b
        return [x for x in L if x[k0] <= b + tol and x[k1] >= a - tol]

    for nimi, laji, a, b, tol in lista:
        tulos, lahde = "EI", ""
        if laji in ("aksentti", "aksentti_laulu"):
            ehto = (lambda x: x.get("lahde") in ("laulu", "molemmat")) if laji == "aksentti_laulu" else (lambda x: True)
            h = lahin(ev["aksentit"], a, tol, ehto)
            o = lahin(vanha, a, tol)
            if h:
                tulos = f"{h['t']:.3f}"
                lahde = f"aksentit ({h['lahde']}, {h['kaista']}, {h['laji']}, voima01 {h['voima01']:.2f})"
            if o:
                lahde += f"; vanha {o['t']:.2f} voima {o['voima']:.2f}{' laulu' if o.get('laulu') else ''}"
        elif laji == "tauko_laulu":
            fr = ev["laulu_fraasit"]
            g = [(x["loppu"], y["alku"]) for x, y in zip(fr, fr[1:]) if abs(x["loppu"] - a) <= tol]
            if g:
                tulos, lahde = f"{g[0][0]:.2f}-{g[0][1]:.2f}", "laulu_fraasit (aukko)"
        elif laji in ("paisutus", "hiipuminen"):
            L = ev["paisutukset" if laji == "paisutus" else "hiipumiset"]
            k1 = "huippu" if laji == "paisutus" else "loppu"
            c = paallekkain(L, a, b, tol, "alku", k1)
            if c:
                e = max(c, key=lambda x: abs(x["muutos_db"]))
                tulos = f"{e['alku']:.2f}-{e[k1]:.2f}"
                lahde = f"{'paisutukset' if laji == 'paisutus' else 'hiipumiset'} ({e['lahde']}, {e['muutos_db']:+.1f} dB, taso {e['taso0']:.2f}->{e['taso1']:.2f})"
        elif laji == "pudotus":
            e = lahin(ev["pudotukset"], a, tol)
            if e:
                tulos, lahde = f"{e['t']:.2f}", f"pudotukset ({e['lahde']}, -{e['pudotus_db']:.0f} dB)"
            else:
                c = paallekkain(ev["hiipumiset"], a, a, tol)
                if c:
                    tulos, lahde = f"{c[0]['alku']:.2f}-{c[0]['loppu']:.2f}", "hiipumiset (ei äkillinen)"
        elif laji in ("kiihdytys", "hidastus"):
            L = ev["kiihdytykset" if laji == "kiihdytys" else "hidastukset"]
            c = paallekkain(L, a, b, tol)
            if c:
                e = max(c, key=lambda x: abs(x["muutos_pct"]))
                tulos = f"{e['alku']:.1f}-{e['loppu']:.1f}"
                lahde = f"{laji[:-1]}kset {e['bpm0']:.0f}->{e['bpm1']:.0f} bpm ({e['muutos_pct']:+.0f} %)"
        elif laji in ("aallot_orkesteri", "aallot_katkeaa"):
            c = [x for x in ev["aallot"] if a <= x["huippu"] <= b and x["lahde"] == "orkesteri"]
            k = [x for x in c if x.get("katkeaa")]
            if c:
                hh = np.array([x["huippu"] for x in c])
                jakso = float(np.median(np.diff(hh))) if len(hh) > 2 else float("nan")
                kaistat = sorted({x["kaista"] for x in c})
                tulos = f"{len(c)} aaltoa"
                lahde = f"aallot: katkeaa {len(k)}, mediaaniväli {jakso:.1f} s, kaistat {','.join(kaistat)}"
                if laji == "aallot_katkeaa" and not k:
                    tulos = "OSIN"
        elif laji == "pyyhkaisy":
            c = paallekkain(ev["pyyhkaisyt"], a, b, tol)
            if c:
                tulos = "; ".join(f"{x['alku']:.2f}/{x['huippu']:.2f}/{x['loppu']:.2f}" for x in c)
                lahde = "pyyhkaisyt " + ", ".join(f"{x['suunta']} {x['ala_midi']}-{x['yla_midi']}" for x in c)
        elif laji == "huippu":
            e = lahin(ev["huiput"], a, tol)
            if e:
                tulos, lahde = f"{e['t']:.2f}", f"huiput (taso {e['taso']:.2f})"
        elif laji == "hiljaisuus":
            c = paallekkain(ev["hiljaisuudet"], a, b, tol)
            if c:
                tulos, lahde = f"{c[0]['alku']:.2f}-{c[0]['loppu']:.2f}", "hiljaisuudet"
        elif laji == "sisaantulo":
            e = lahin(ev.get("sisaantulot", []), a, tol)
            h = lahin(ev["aksentit"], a, tol)
            if e:
                tulos, lahde = f"{e['t']:.2f}", f"sisaantulot ({e['kaista']}, hiljaa {e['hiljaa_s']} s)"
            elif h:
                tulos, lahde = f"{h['t']:.2f}", "aksentit"
        elif laji == "paisu":
            m = (tf >= a - tol) & (tf <= (b or a) + tol)
            v = F[m, idx["paisu"]]
            if len(v) and v.max() >= 0.5:
                tulos, lahde = f"{tf[m][np.argmax(v)]:.2f}", f"paisu-kanava max {v.max():.2f}"
        elif laji == "tiheys":
            m = (tf >= a) & (tf <= b)
            ti, tr = F[m, idx["tiheys"]].mean(), F[m, idx["tremolo"]].mean()
            tulos = f"tiheys {ti:.1f}/s"
            lahde = (f"koko teos mediaani {np.median(F[:, idx['tiheys']]):.1f}/s; tremolo {tr:.2f} "
                     f"(mediaani {np.median(F[:, idx['tremolo']]):.2f}) - ei erottele")
        loyty = tulos not in ("EI", "OSIN")
        rivit.append((nimi, a, b, laji, tulos, lahde, loyty))
    ulos = ROOT / "runs" / "cuet" / "tarkistus" / f"kuunteluopas_tulos_{p}.txt"
    with open(ulos, "w", encoding="utf-8") as f:
        f.write("| opas (s) | tapahtuma | löytyi | data (s) | lista/kanava |\n|---|---|---|---|---|\n")
        for nimi, a, b, laji, tulos, lahde, ok in rivit:
            aika = f"{a:g}" + (f"-{b:g}" if b is not None else "")
            f.write(f"| {aika} | {nimi} | {'kyllä' if ok else ('osin' if tulos == 'OSIN' else 'EI')} | {tulos if ok else '-'} | {lahde} |\n")
    n_ok = sum(r[6] for r in rivit)
    print(f"{p}: {n_ok}/{len(rivit)} oppaan tapahtumaa löytyi -> {ulos.relative_to(ROOT)}")
    for r in rivit:
        if not r[6]:
            print("   EI:", r[1], r[0], r[3], r[4], r[5])
    return rivit


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("paketit", nargs="+")
    ap.add_argument("--ikkunat", default=None, help="pilkuin erotetut alkuajat (s): tarkistuskuvat")
    ap.add_argument("--arvioi", default=None, help="gt-json: tarkkuus/saanti")
    ap.add_argument("--vain", default=None, help="klikit|kartta")
    ap.add_argument("--hits", default=None, help="arvioi tämä aksenttilista (json) tapahtumatiedoston sijaan")
    ap.add_argument("--opas", action="store_true", help="kuunteluoppaan tapahtumat vs data")
    a = ap.parse_args()
    for p in a.paketit:
        if a.opas:
            opas(p)
        elif a.ikkunat:
            ikkunakuvat(p, [float(x) for x in a.ikkunat.split(",")])
        elif a.arvioi:
            rows, yht = arvioi(p, a.arvioi, hits_path=a.hits)
            for r in rows:
                print(r)
            print("YHTEENSÄ", yht)
        else:
            if a.vain in (None, "klikit"):
                klikkiraita(p)
                klikkiraita(p, kaikki=True)
            if a.vain in (None, "kartta"):
                kartta(p)


if __name__ == "__main__":
    main()
