r"""Yksi komento äänestä ohjaustiedostoihin.

  .venv\Scripts\python.exe -I analysis\putki.py mono1 audio\vertailu\monologi1_FEBHj1JI9Eo.wav
  .venv\Scripts\python.exe -I analysis\putki.py mono2 <wav> [--start S] [--duration S] [--shifts 2] [--whisper]
  .venv\Scripts\python.exe -I analysis\putki.py mono1 --cuet      vain cue-vaihe valmiista buildista (ei Demucsia)

Tuottaa (ks. docs/tyokalut.md, sopimus):
  build/<paketti>/soundtrack.wav     videon ääni (48 kHz stereo, 24 bit) = ajan totuus
  build/<paketti>/ohjaus.f32         float32 LE, ruudut x kanavat, 30 fps
  build/<paketti>/ohjaus.json        fps, frames, kesto_s, kanavat[] (nimi, min, max, kuvaus)
  build/<paketti>/stems/*.wav        Demucs: vocals, other (=orkesteri), bass, drums
  annotations/tapahtumat_<paketti>.json   aksentit, iskut, tahdin_alut, laulu_fraasit, laulu_nuotit,
                                           hiljaisuudet, huiput, (whisper_sanat) + cuet.py:n listat
                                           (kiihdytykset, hidastukset, fermaatit, paisutukset, hiipumiset,
                                           aallot, pudotukset, pyyhkaisyt, pitkat, sisaantulot)
Cue-vaihe (analysis/cuet.py) korvaa aksentit monikaistaisella tunnistuksella ja lisää kanavat 28.. (tempo, ...).
Kohtaus lukee kaiken renderöinnin aikana; mitään aikoja ei kirjoiteta kohtauskoodiin. Kun ääni vaihtuu,
ajetaan tämä komento uudelleen.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import scipy.ndimage as ndi
import scipy.signal as sig

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))   # -I ei lisää skriptin kansiota
MODELS = ROOT / "models"
FPS = 30
SR = 44100
HOP = SR // FPS  # 1470 näytettä: ruutu i on keskitetty aikaan i/30 s


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def norm01(x, lo_p=1.0, hi_p=99.5):
    lo, hi = np.percentile(x, [lo_p, hi_p])
    return np.clip((x - lo) / max(hi - lo, 1e-9), 0, 1).astype(np.float32), float(lo), float(hi)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-7))


def frame_peak_resample(x100, nframes):
    """100 Hz -> 30 fps: suurin arvo ruudun ikkunassa [t-1/60, t+1/60]."""
    out = np.zeros(nframes, np.float32)
    for i in range(nframes):
        c = i / FPS * 100
        a, b = int(np.floor(c - 1.67)), int(np.ceil(c + 1.67)) + 1
        seg = x100[max(a, 0):max(b, 1)]
        out[i] = seg.max() if len(seg) else 0
    return out


def demucs_stems(mono44, shifts):
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    model = get_model("htdemucs_ft", repo=MODELS / "demucs")
    wav = torch.tensor(np.stack([mono44, mono44]), dtype=torch.float32)
    ref = wav.mean(0)
    mean, std = ref.mean(), ref.std()
    out = apply_model(model, ((wav - mean) / std)[None], device="cuda", shifts=shifts, split=True,
                      overlap=0.25, progress=False)[0]
    out = (out * std + mean).mean(1).cpu().numpy()
    names = list(model.sources)
    del model
    torch.cuda.empty_cache()
    return dict(zip(names, out))


def crepe_track(x, fmin, fmax):
    """torchcrepe full, 100 Hz. Palauttaa (f0 Hz, periodisuus 0..1)."""
    import librosa
    import torch
    import torchcrepe

    # täysin hiljaiset ruudut tuottavat NaN:n, joka tuhoaa koko Viterbi-polun: normalisoi ja lisää kohinapohja
    rng = np.random.default_rng(0)
    x = x / max(float(np.abs(x).max()), 1e-6) * 0.5
    x = (x + rng.normal(0, 1e-4, len(x))).astype(np.float32)
    audio = torch.tensor(librosa.resample(x, orig_sr=SR, target_sr=16000), dtype=torch.float32)[None].cuda()
    np.random.seed(0)  # torchcrepe dither -> toistettava
    pitch, per = torchcrepe.predict(audio, 16000, hop_length=160, fmin=fmin, fmax=fmax, model="full",
                                    decoder=torchcrepe.decode.viterbi, return_periodicity=True,
                                    batch_size=1024, device="cuda")
    per = torchcrepe.filter.median(per, 3)
    pitch = torchcrepe.filter.mean(pitch, 3)
    pitch, per = pitch[0].cpu().numpy(), per[0].cpu().numpy()
    bad = ~np.isfinite(pitch) | ~np.isfinite(per)
    torch.cuda.empty_cache()
    return np.where(bad, fmin, pitch), np.where(bad, 0.0, per)


def beats(mono44):
    from beat_this.inference import Audio2Beats
    import torch

    a2b = Audio2Beats(checkpoint_path=str(MODELS / "beat_this" / "final0.ckpt"), device="cuda", dbn=False)
    b, d = a2b(mono44, SR)
    del a2b
    torch.cuda.empty_cache()
    return np.asarray(b), np.asarray(d)


def midi_of(hz):
    return 69 + 12 * np.log2(np.maximum(hz, 1e-3) / 440.0)


def segments(mask, t, min_dur, max_gap):
    """Totuusmaskin jaksot [alku, loppu]; alle max_gap sekunnin aukot täytetään."""
    idx = np.flatnonzero(mask)
    segs = []
    for k in idx:
        if segs and t[k] - segs[-1][1] <= max_gap + 0.0101:
            segs[-1][1] = t[k]
        else:
            segs.append([t[k], t[k]])
    return [(a, b + 0.01) for a, b in segs if b + 0.01 - a >= min_dur]


def notes_from(midi, voiced, t100, min_dur=0.08):
    notes, start = [], None
    for k in range(len(midi) + 1):
        ok = k < len(midi) and voiced[k]
        if ok and start is not None and abs(midi[k] - np.median(midi[start:k])) > 0.7:
            ok = False
            cont = False
        else:
            cont = ok
        if start is not None and not cont:
            if t100[k - 1] - t100[start] + 0.01 >= min_dur:
                seg = slice(start, k)
                notes.append({"alku": round(float(t100[start]), 3), "loppu": round(float(t100[k - 1] + 0.01), 3),
                              "midi": int(round(float(np.median(midi[seg])))),
                              "midi_tarkka": round(float(np.median(midi[seg])), 2)})
            start = None
        if ok and start is None:
            start = k
    return notes


def whisper_words(vocals, path_wav):
    from faster_whisper import WhisperModel  # valinnainen (--whisper)

    import librosa
    audio16 = librosa.resample(vocals.astype(np.float32), orig_sr=SR, target_sr=16000)  # taulukko, ei tiedostoa (av-kirjasto ei avaa tiedostoa)
    def run(device, ctype):
        model = WhisperModel("large-v3", device=device, compute_type=ctype)
        segs, _ = model.transcribe(audio16, language="fi", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
        return [{"alku": round(float(w.start), 3), "loppu": round(float(w.end), 3), "sana": w.word.strip(),
                 "varmuus": round(float(w.probability), 3)} for s in segs for w in (s.words or [])]
    try:
        return run("cuda", "float16")
    except Exception as e:  # CTranslate2 vaatii CUDA 12 -kirjastot (cublas64_12.dll); varalla CPU
        log("whisper GPU ei toimi (", str(e)[:60], ") -> CPU int8")
        return run("cpu", "int8")


def cue_vaihe(paketti, out, mono, st, beats_, ch, ev, tlo, thi):
    """Lisää cuet.py:n kanavat (perään, vanhat 27 ennallaan) ja tapahtumalistat; aksentit korvataan uudella tunnistuksella
    (kentät t, voima, z, laulu säilyvät; lisäksi voima01, kaista, lahde, laji, nousu_db, vaimeneminen_db)."""
    import cuet
    n = len(next(iter(ch.values()))[0])
    # vanha aksenttilista (koko miksin onset-huiput) säilyy nimellä aksentit_v1: johdetut.py:n kuvakäsikirjoitussäännöt
    # on mitoitettu sille, joten johdetut hetket eivät muutu, kun aksentit paranee
    if "aksentit_v1" not in ev:
        if ev.get("aksentit") and "kaista" not in ev["aksentit"][0]:
            ev["aksentit_v1"] = ev["aksentit"]
        else:
            log("VAROITUS: aksentit_v1 puuttuu eikä vanhaa listaa ole; johdetut.py käyttää uutta listaa")
    cch, cev, rap = cuet.analysoi(mono, st, beats_, n, ch["taso"][0], tlo, thi, kirjaa=log)
    for k in cuet.KANAVAT:
        ch.pop(k, None)
    ch.update(cch)
    ev["aksentit"] = cev.pop("aksentit")
    ev.update(cev)
    if "aksentit_v1" in ev:            # järjestys: aksentit_v1 heti aksenttien jälkeen
        v1 = ev.pop("aksentit_v1")
        ev = {**{k: v for k, v in ev.items() if k != "iskut"}, "aksentit_v1": v1, "iskut": ev["iskut"]} if "iskut" in ev else {**ev, "aksentit_v1": v1}
    ev["_cuet"] = {"ohje": "aksentit ja cue-listat: analysis/cuet.py (docs/tyokalut.md §4)", **rap}
    return ch, ev


def kirjoita(out, paketti, ch, ev, meta_extra):
    names = list(ch)
    n = len(ch[names[0]][0])
    arr = np.stack([np.asarray(ch[k][0])[:n] for k in names], axis=1).astype("<f4")
    arr.tofile(out / "ohjaus.f32")
    meta = {"fps": FPS, "frames": int(n), **meta_extra, "kanavia": len(names),
            "asettelu": "float32 LE, rivi-ensin: arvo(ruutu i, kanava c) = f32[i * kanavia + c]; ruutu i = aika i/30 s soundtrack.wav:n alusta",
            "kanavat": [{"nimi": k, "min": ch[k][1], "max": ch[k][2], "kuvaus": ch[k][3]} for k in names]}
    (out / "ohjaus.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    (ROOT / "annotations" / f"tapahtumat_{paketti}.json").write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding="utf-8")


def vain_cuet(paketti):
    """Cue-vaihe valmiista buildista: soundtrack.wav ja stemmit luetaan levyltä, 27 peruskanavaa ja vanhat listat säilyvät."""
    out = ROOT / "build" / paketti
    ffmpeg("-i", out / "soundtrack.wav", "-ar", SR, "-ac", 1, "-c:a", "pcm_f32le", out / "mono44.wav")
    mono = sf.read(out / "mono44.wav", dtype="float32")[0]
    st = {k: sf.read(out / "stems" / f"{k}.wav", dtype="float32")[0] for k in ("vocals", "other", "bass", "drums")}
    meta = json.loads((out / "ohjaus.json").read_text(encoding="utf-8"))
    F = np.fromfile(out / "ohjaus.f32", dtype="<f4").reshape(meta["frames"], meta["kanavia"])
    ch = {k["nimi"]: (F[:, i].copy(), k["min"], k["max"], k["kuvaus"]) for i, k in enumerate(meta["kanavat"])}
    evp = ROOT / "annotations" / f"tapahtumat_{paketti}.json"
    ev = json.loads(evp.read_text(encoding="utf-8"))
    nt = meta.get("normalisointi", {})
    log(f"{paketti}: cue-vaihe ({meta['frames']} ruutua, {meta['kanavia']} kanavaa ennen)")
    ch, ev = cue_vaihe(paketti, out, mono, st, ev["iskut"], ch, ev, nt.get("taso_dB_p1"), nt.get("taso_dB_p995"))
    extra = {k: v for k, v in meta.items() if k not in ("fps", "frames", "kanavia", "asettelu", "kanavat")}
    kirjoita(out, paketti, ch, ev, extra)
    (out / "mono44.wav").unlink(missing_ok=True)
    log(f"valmis: {len(ch)} kanavaa, " + ", ".join(f"{k} {len(v)}" for k, v in ev.items() if isinstance(v, list)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("paketti", help="paketin nimi, esim. mono1")
    ap.add_argument("wav", type=Path, nargs="?")
    ap.add_argument("--cuet", action="store_true", help="vain cue-vaihe valmiista buildista (stemmit ja soundtrack.wav levyltä)")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--shifts", type=int, default=2, help="Demucs shifts (1 = nopeampi)")
    ap.add_argument("--whisper", action="store_true", help="sanat laulustemmistä (faster-whisper, valinnainen)")
    a = ap.parse_args()
    if a.cuet:
        return vain_cuet(a.paketti)
    if a.wav is None:
        ap.error("wav puuttuu (tai käytä --cuet)")
    import librosa

    out = ROOT / "build" / a.paketti
    (out / "stems").mkdir(parents=True, exist_ok=True)
    (ROOT / "annotations").mkdir(exist_ok=True)
    src = a.wav if a.wav.is_absolute() else ROOT / a.wav
    cut = (["-ss", a.start] if a.start else []) + (["-t", a.duration] if a.duration else [])
    # Ajan totuus: soundtrack.wav. Kaikki muu dekoodataan siitä samalla tavalla.
    ffmpeg("-i", src, *cut, "-ar", 48000, "-ac", 2, "-c:a", "pcm_s24le", out / "soundtrack.wav")
    ffmpeg("-i", out / "soundtrack.wav", "-ar", SR, "-ac", 1, "-c:a", "pcm_f32le", out / "mono44.wav")
    mono = sf.read(out / "mono44.wav", dtype="float32")[0]
    dur = len(mono) / SR
    n = int(np.ceil(dur * FPS))
    log(f"{a.paketti}: kesto {dur:.2f} s, {n} ruutua")

    log("Demucs htdemucs_ft (stemmit)")
    st = demucs_stems(mono, a.shifts)
    voc = st["vocals"]
    orch = st["other"] + st["bass"] + st["drums"]
    for k, v in st.items():
        sf.write(out / "stems" / f"{k}.wav", v, SR, subtype="FLOAT")

    log("beat_this")
    b, d = beats(mono)

    log("torchcrepe (laulu, basso)")
    f0v, perv = crepe_track(voc, 55.0, 700.0)     # basso/baritoni
    f0b, perb = crepe_track(st["bass"], 40.0, 300.0)
    t100 = np.arange(len(f0v)) / 100.0

    log("ominaisuudet")
    pad = (n + 1) * HOP

    def stft(x, nfft=4096):
        x = np.pad(x, (0, max(0, pad - len(x))))
        return np.abs(librosa.stft(x, n_fft=nfft, hop_length=HOP, center=True))[:, :n], librosa.fft_frequencies(sr=SR, n_fft=nfft)

    Smix, fr = stft(mono)
    Sorch, _ = stft(orch)
    Svoc, _ = stft(voc)

    def level(S):
        return db(np.sqrt((S ** 2).sum(0)) / 40.0)

    L_mix, L_voc, L_orch = level(Smix), level(Svoc), level(Sorch)
    taso, tlo, thi = norm01(L_mix)
    # laulu- ja orkesteritaso samalla asteikolla kuin kokonaistaso, jotta ne ovat vertailukelpoisia
    def on_mix_scale(L):
        return np.clip((L - tlo) / max(thi - tlo, 1e-9), 0, 1).astype(np.float32)
    laulu_taso, orkesteri_taso = on_mix_scale(L_voc), on_mix_scale(L_orch)

    edges = {"matala": (20, 150), "keski_matala": (150, 500), "keski": (500, 2000), "korkea": (2000, 6000), "kirkas": (6000, 20000)}
    bands = {}
    for k, (lo, hi) in edges.items():
        m = (fr >= lo) & (fr < hi)
        e = db(np.sqrt((Smix[m] ** 2).sum(0)) / 40.0)
        bands[k] = norm01(e)[0]

    cent = librosa.feature.spectral_centroid(S=Smix, freq=fr)[0]
    kirkkaus = norm01(np.log2(np.maximum(cent, 50)))[0]
    flat = librosa.feature.spectral_flatness(S=Sorch + 1e-9)[0]
    karheus = norm01(flat)[0]

    def onset100(x):
        return librosa.onset.onset_strength(y=x, sr=SR, hop_length=SR // 100, n_fft=2048, aggregate=np.median,
                                            fmax=8000)
    o_mix, o_voc = onset100(mono), onset100(voc)
    o_mix = o_mix[:len(t100)] if len(o_mix) >= len(t100) else np.pad(o_mix, (0, len(t100) - len(o_mix)))
    o_voc = o_voc[:len(t100)] if len(o_voc) >= len(t100) else np.pad(o_voc, (0, len(t100) - len(o_voc)))
    isku = frame_peak_resample(o_mix, n)
    isku = np.clip(isku / max(np.percentile(isku, 99.5), 1e-9), 0, 1).astype(np.float32)
    laulu_isku = frame_peak_resample(o_voc, n)
    laulu_isku = np.clip(laulu_isku / max(np.percentile(laulu_isku, 99.5), 1e-9), 0, 1).astype(np.float32)

    # laulun korkeus: MIDI, voiced-portti periodisuudesta ja laulustemmin tasosta
    midi_v = midi_of(f0v)
    voc_env100 = np.interp(t100, np.arange(n) / FPS, L_voc)
    voiced = (perv > 0.45) & (voc_env100 > np.percentile(L_voc, 95) - 40)
    voiced = ndi.binary_opening(voiced, iterations=2)
    voiced = ndi.binary_closing(voiced, iterations=3)
    soi100 = ndi.gaussian_filter1d(voiced.astype(np.float32), 2)
    tf = np.arange(n) / FPS
    laulu_soi = np.clip(np.interp(tf, t100, soi100), 0, 1).astype(np.float32)
    # f0 pidetään edellisessä äänekkäässä arvossa, kun ei soi (ei hyppyjä nollaan); soi-kanava kertoo, onko se totta
    midi_h = midi_v.copy()
    last = np.nan
    for k in range(len(midi_h)):
        if voiced[k]:
            last = midi_h[k]
        elif not np.isnan(last):
            midi_h[k] = last
    first = midi_h[np.argmax(voiced)] if voiced.any() else 48.0
    midi_h = np.where(np.arange(len(midi_h)) < (np.argmax(voiced) if voiced.any() else 0), first, midi_h)
    laulu_f0 = np.interp(tf, t100, ndi.median_filter(midi_h, 5)).astype(np.float32)
    midi_b = midi_of(f0b)
    vb = perb > 0.4
    lastb = np.nan
    for k in range(len(midi_b)):
        if vb[k]:
            lastb = midi_b[k]
        elif not np.isnan(lastb):
            midi_b[k] = lastb
    basso_f0 = np.interp(tf, t100, ndi.median_filter(midi_b, 5)).astype(np.float32)

    chroma = librosa.feature.chroma_stft(S=Sorch ** 2, sr=SR, n_chroma=12, tuning=0.0)[:, :n]
    chroma = chroma / np.maximum(chroma.max(0, keepdims=True), 1e-9)

    ch = {"taso": (taso, 0, 1, "kokonaisvoimakkuus (RMS dB, p1..p99,5 -> 0..1; normalisoitu tämän äänen yli)"),
          "laulu_taso": (laulu_taso, 0, 1, "laulustemmin taso kokonaistason asteikolla"),
          "orkesteri_taso": (orkesteri_taso, 0, 1, "orkesterin (vocals-stemmin ulkopuolinen) taso kokonaistason asteikolla")}
    for k, v in bands.items():
        ch[k] = (v, 0, 1, f"kaistaenergia {edges[k][0]}-{edges[k][1]} Hz (dB, p1..p99,5 -> 0..1)")
    ch["isku"] = (isku, 0, 1, "alkuvoima (onset strength, koko miksi), ruudun ikkunan huippu, p99,5 = 1")
    ch["laulu_isku"] = (laulu_isku, 0, 1, "alkuvoima laulustemmista")
    ch["kirkkaus"] = (kirkkaus, 0, 1, "spektrin painopiste (log2 Hz, normalisoitu)")
    ch["karheus"] = (karheus, 0, 1, "orkesterin spektrin litteys (0 sointuva, 1 kohinaa/rahinaa/tremoloa)")
    ch["laulu_f0"] = (laulu_f0, 20, 90, "laulun sävelkorkeus MIDI-numerona (69 = a1 440 Hz, 60 = c1; ei-soidessa edellinen arvo)")
    ch["laulu_soi"] = (laulu_soi, 0, 1, "laulu soi (voicing, 0..1, pehmennetty)")
    ch["basso_f0"] = (basso_f0, 20, 90, "bassostemmin sävelkorkeus MIDI (epävarma kun basso ei soi)")
    for i, nm in enumerate(["C", "Cis", "D", "Es", "E", "F", "Fis", "G", "As", "A", "B", "H"]):
        ch[f"chroma_{i}"] = (chroma[i].astype(np.float32), 0, 1, f"orkesterin sävelluokka {nm} (0 = C, 9 = A, 11 = H; suhteessa ruudun vahvimpaan)")

    log("tapahtumat")
    # aksentit 10 ms:n tarkkuudella: onset-voiman huiput, robusti z
    base = ndi.median_filter(o_mix, 101)
    mad = ndi.median_filter(np.abs(o_mix - base), 101) + 1e-6
    z = (o_mix - base) / (1.4826 * mad)
    pk, _ = sig.find_peaks(z, height=3.0, distance=8)
    ref = max(np.percentile(o_mix[pk], 95) if len(pk) else 1.0, 1e-9)
    aks = [{"t": round(float(t100[k]), 2), "voima": round(float(min(o_mix[k] / ref, 1.5)), 3), "z": round(float(z[k]), 1),
            "laulu": bool(o_voc[k] > 0.6 * np.percentile(o_voc, 95) and voiced[min(k + 5, len(voiced) - 1)])} for k in pk]
    taso100 = np.interp(t100, tf, taso)
    phr = segments(voiced, t100, 0.3, 0.35)
    fraasit = []
    for s, e in phr:
        sl = slice(int(s * 100), int(e * 100))
        fraasit.append({"alku": round(float(s), 2), "loppu": round(float(e), 2),
                        "f0_mediaani_midi": round(float(np.median(midi_v[sl][voiced[sl]])) if voiced[sl].any() else 0, 1),
                        "taso": round(float(laulu_taso[int(s * FPS):max(int(e * FPS), int(s * FPS) + 1)].mean()), 3)})
    quiet = segments(taso100 < 0.12, t100, 0.4, 0.0)
    sm = ndi.gaussian_filter1d(taso, 6)
    hk, pr = sig.find_peaks(sm, prominence=0.12, distance=FPS)
    huiput = [{"t": round(float(k / FPS), 2), "taso": round(float(sm[k]), 3), "korostus": round(float(p), 3)}
              for k, p in zip(hk, pr["prominences"])]
    ev = {"_ohje": "GENEROITU (analysis/putki.py). Ajat sekunteina soundtrack.wav:n alusta. Älä muokkaa käsin.",
          "paketti": a.paketti, "kesto_s": round(dur, 3),
          "aksentit": aks,
          "iskut": [round(float(x), 3) for x in b],
          "tahdin_alut": [round(float(x), 3) for x in d],
          "laulu_fraasit": fraasit,
          "laulu_nuotit": notes_from(midi_v, voiced, t100),
          "hiljaisuudet": [{"alku": round(float(s), 2), "loppu": round(float(e), 2)} for s, e in quiet],
          "huiput": huiput}
    if a.whisper:
        try:
            log("faster-whisper")
            ev["whisper_sanat"] = whisper_words(voc, out / "stems" / "vocals16.wav")
        except Exception as e:  # valinnainen
            ev["whisper_sanat"] = []
            ev["whisper_virhe"] = f"{type(e).__name__}: {e}"
            log("whisper epäonnistui:", ev["whisper_virhe"])
    log("cuet (iskut, tempo, dynamiikka, tekstuuri)")
    ch, ev = cue_vaihe(a.paketti, out, mono, st, b, ch, ev, tlo, thi)
    kirjoita(out, a.paketti, ch, ev, {"kesto_s": round(dur, 4),
                                     "normalisointi": {"taso_dB_p1": round(tlo, 2), "taso_dB_p995": round(thi, 2)},
                                     "lahde": str(src.name), "start_s": a.start})
    (out / "mono44.wav").unlink(missing_ok=True)
    log(f"valmis: {len(ch)} kanavaa, {len(ev['aksentit'])} aksenttia, {len(b)} iskua, {len(d)} tahdin alkua, "
        f"{len(fraasit)} fraasia, {len(ev['laulu_nuotit'])} nuottia, {len(quiet)} hiljaisuutta, {len(huiput)} huippua")


if __name__ == "__main__":
    main()
