"""Koko levytyksen tarkistus silmällä: .venv\\Scripts\\python.exe analysis\\tarkista.py berglund1970 [alku loppu [s/kaista]]

Piirtää build/<levytys>/tarkistus/kaista_*.png: sointikuva, äänen omat alukkeet (musta käyrä) ja päälle kaikki hetket, joita elokuva käyttää:
valkoinen viiva + numero = tahti, keltainen + nimi = oppaan ankkuri, punainen pallo = isot (koko = voima), vihreä = näppäykset, syaani = syke, magenta = patarummun kutsut.
Viivan pitää osua käyrän nousuun. Jokainen uusi levytys käydään näin läpi kokonaan ennen renderöintiä (Niko 27.12.2026: "joka ikinen aksentti")."""
import json, os, sys
import numpy as np, soundfile as sf, librosa
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

lev = sys.argv[1]
a0, a1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, 1e9)
PIT = float(sys.argv[4]) if len(sys.argv) > 4 else 24.0
lue = lambda n: json.load(open(f"annotations/{n}_{lev}.json", encoding="utf-8"))
A, I = lue("ajat"), lue("iskut")
info = sf.info(f"build/{lev}/soundtrack.wav"); a1 = min(a1, info.duration)
y, sr = sf.read(f"build/{lev}/soundtrack.wav", start=int(max(a0 - 1, 0) * info.samplerate), stop=int(min(a1 + 1, info.duration) * info.samplerate), dtype="float32")
o0 = max(a0 - 1, 0); y = librosa.resample(y.mean(1), orig_sr=sr, target_sr=22050, res_type="polyphase"); sr = 22050
S = np.log1p(300 * (lambda M: M / np.percentile(M, 99.7))(librosa.feature.melspectrogram(y=y, sr=sr, n_fft=1024, hop_length=110, n_mels=110, fmin=45, fmax=9000, power=1.0)))
d = np.r_[np.zeros(3), np.maximum(S[:, 3:] - np.maximum.reduce([S, np.roll(S, 1, 0), np.roll(S, -1, 0)])[:, :-3], 0).sum(0)]
hop = 110 / sr
ULOS = f"build/{lev}/tarkistus"; os.makedirs(ULOS, exist_ok=True)
K = int(np.ceil((a1 - a0) / PIT)); SIV = 4
for s in range(0, K, SIV):
    n = min(SIV, K - s); f, ax = plt.subplots(n, 1, figsize=(20, 3.9 * n), squeeze=False)
    for r in range(n):
        q, t0 = ax[r][0], a0 + (s + r) * PIT; t1 = t0 + PIT
        i0, i1 = int((t0 - o0) / hop), int((t1 - o0) / hop); X = S[:, i0:i1]; D = d[i0:i1]
        if X.shape[1] < 5: continue
        te = t0 + np.arange(X.shape[1]) * hop
        q.imshow(X, origin="lower", aspect="auto", extent=(t0, te[-1], 0, 110), cmap="magma", vmax=np.percentile(X, 99.8))
        q.plot(te, -32 + 30 * D / (np.percentile(D, 99.7) + 1e-6), "k", lw=.7)
        for k, v in A["tahdit"].items():
            if t0 <= v < t1: q.plot([v, v], [-32, 110], c="w", lw=.8); q.plot([v, v], [-32, 0], c="tab:blue", lw=.8); q.text(v, 111, k, fontsize=7)
        for j, (k, v) in enumerate((k, v["t"]) for k, v in sorted(A["ajat"].items(), key=lambda z: z[1]["t"])):
            if t0 <= v < t1: q.plot([v, v], [-32, 110], c="gold", lw=1.1, ls="--"); q.text(v + .03, 100 - 8 * (j % 5), k, fontsize=7, c="w")
        for v, w in I["isot"]:
            if t0 <= v < t1: q.plot(v, -34, "o", c="r", ms=2 + 7 * w, clip_on=False)
        for nimi, c in (("nappaykset", "lime"), ("syke", "c")):
            for v in I.get(nimi, []):
                v = v[0] if isinstance(v, list) else v
                if t0 <= v < t1: q.plot([v, v], [-32, 12], c=c, lw=1.2)
        for kol in I.get("kutsut", []):
            for v in kol:
                if t0 <= v < t1: q.plot([v, v], [-32, 12], c="m", lw=1.2)
        q.set_xlim(t0, t1); q.set_ylim(-38, 116); q.set_yticks([]); q.set_xticks(np.arange(np.ceil(t0), t1 + .01, 1)); q.set_xticklabels([f"{int(x)//60}:{int(x)%60:02d}" if int(x) % 2 == 0 else "" for x in np.arange(np.ceil(t0), t1 + .01, 1)], fontsize=7); q.tick_params(length=2)
    plt.subplots_adjust(left=.005, right=.995, top=.985, bottom=.02, hspace=.16); plt.savefig(f"{ULOS}/kaista_{int(a0 + s * PIT):03d}.png", dpi=90); plt.close(f)
print(lev, K, "kaistaa ->", ULOS)
