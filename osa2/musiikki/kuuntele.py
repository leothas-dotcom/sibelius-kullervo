r"""Tarkka kuuntelukuva ja taulukko pätkästä: .venv\Scripts\python.exe osa2\musiikki\kuuntele.py alku loppu [ulos.png]
Kuvassa ylhäältä: sävelkorkeudet (nuottinimet, tahtiviivat), alukkeet, voimakkuus, koneen soitinarvio. Taulukossa puolen sekunnin välein voima, basso, korkein selvä sävel ja sointi; lisäksi jokainen selvä aluke."""
import json
import sys
from pathlib import Path

import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

J = Path(__file__).resolve().parents[2]; SR, H = 22050, 256
NIMET = "C Cis D Dis E F Fis G Gis A B H".split(); nimi = lambda m: f"{NIMET[int(round(m)) % 12]}{int(round(m)) // 12 - 1}"
VAL = [("jouset", ("Bowed string instrument", "String section")), ("viulu", ("Violin, fiddle",)), ("sello", ("Cello",)), ("basso", ("Double bass",)), ("näppäily", ("Pizzicato", "Plucked string instrument")), ("huilu", ("Flute",)), ("klarinetti", ("Clarinet",)), ("puupuhaltimet", ("Wind instrument, woodwind instrument",)), ("käyrätorvi", ("French horn",)), ("trumpetti", ("Trumpet",)), ("pasuuna", ("Trombone",)), ("vasket", ("Brass instrument",)), ("patarumpu", ("Timpani", "Drum roll"))]
_z = np.load(J / "build/berglund1970_osa2/panns_kehykset.npz"); _l = list(_z["luokat"]); Z = np.stack([_z["P"][:, [_l.index(c) for c in cc]].max(1) for _, cc in VAL]); Z = np.clip(Z / (np.percentile(Z, 99.3, axis=1, keepdims=True) + 1e-6), 0, 1)       # kukin soitin omaan huippuunsa verrattuna


def patka(a, b, ulos=None, out=sys.stdout):
    v = 1.0; x, _ = librosa.load(J / "build/berglund1970_osa2/soundtrack.wav", sr=SR, offset=max(0, a - v), duration=b - a + 2 * v); t0 = max(0, a - v); B = 36; n = 7 * B
    C = np.abs(librosa.cqt(x, sr=SR, hop_length=H, fmin=librosa.note_to_hz("C1"), n_bins=n, bins_per_octave=B, sparsity=.01)); D = librosa.amplitude_to_db(C, ref=.05, amin=1e-5, top_db=None); tt = t0 + np.arange(C.shape[1]) * H / SR
    o = np.maximum(D[:, 3:] - D[:, :-3], 0).clip(0, 25)[(D[:, 3:] > np.percentile(D, 55)).any(1)].mean(0); o = np.r_[0, 0, o, 0]; o = o - np.convolve(o, np.ones(41) / 41, 'same'); o = np.maximum(o, 0) / (np.percentile(o, 98) + 1e-6); p = librosa.util.peak_pick(o, pre_max=6, post_max=6, pre_avg=20, post_avg=20, delta=.22, wait=7); r = 20 * np.log10(librosa.feature.rms(y=x, frame_length=2048, hop_length=H)[0] + 1e-7); sc = librosa.feature.spectral_centroid(y=x, sr=SR, hop_length=H)[0]
    S = C[::1]; puoli = np.stack([S[max(0, 3 * k - 1):3 * k + 2].max(0) for k in range(n // 3)]); harm = puoli.copy()
    for q, w in ((12, .5), (19, .33), (24, .25)): harm[:-q] += w * puoli[q:]; harm[q:] -= .55 * w * puoli[:-q]                                             # yläsävelet perussävelelle
    tahdit = json.load(open(J / "annotations/ajat_berglund1970_osa2.json", encoding="utf8")).get("tahdit", {}); tahdit = {int(k): float(z) for k, z in (tahdit.items() if isinstance(tahdit, dict) else enumerate(tahdit, 1)) if z is not None}
    print(f"# {a}-{b} s. Alukkeet (aika, voimakkuus suhteessa pätkän huippuihin):"); print(" ".join(f"{tt[i]:.2f}({o[i]:.1f})" for i in p if a <= tt[i] < b)); print("# aika | voima dB | muutos | kirkkaus Hz | basso | korkein selvä | vahvimmat sävelet | tahti | koneen soitinarvio")
    ed = None
    for t in np.arange(a, b, .5):
        k = (tt >= t) & (tt < t + .5); m = harm[:, k].mean(1); m[:0] = 0; huiput = [i for i in range(1, len(m) - 1) if m[i] > m[i - 1] and m[i] >= m[i + 1] and m[i] > .16 * m.max()]; va = sorted(huiput, key=lambda i: -m[i])[:6]; ma = [i for i in huiput if i < 28]; db = r[k].mean(); th = [q for q, z in tahdit.items() if z <= t + .25]
        print(f"{t:.1f} | {db:.0f} | {'' if ed is None else f'{db - ed:+.0f}'} | {sc[k].mean():.0f} | {nimi(24 + min(ma)) if ma else '-'} | {nimi(24 + max(huiput)) if huiput else '-'} | {' '.join(nimi(24 + i) for i in sorted(va))} | {max(th) if th else ''} | {' '.join(f'{VAL[i][0]} {w:.1f}' for i, w in sorted(enumerate(Z[:, int(t * 100):int(t * 100) + 50].mean(1)), key=lambda q: -q[1])[:3] if w > .25)}"); ed = db
    if ulos:
        f, ax = plt.subplots(4, 1, figsize=(19, 12.5), sharex=True, gridspec_kw=dict(height_ratios=[8, 1, 1.6, 2.2], hspace=.05)); ax[0].imshow(D, origin="lower", aspect="auto", extent=(tt[0], tt[-1], 24 - .33, 24 + n / 3 - .33), cmap="magma", vmin=np.percentile(D, 35), vmax=np.percentile(D, 99.8))
        ax[0].set_yticks([m for m in range(24, 108) if m % 12 in (0, 2, 4, 5, 7, 9, 11)], [nimi(m) for m in range(24, 108) if m % 12 in (0, 2, 4, 5, 7, 9, 11)], fontsize=6.5); ax[0].set_xlim(a, b); ax[0].set_ylim(26, 104)
        for m in range(24, 108, 12): ax[0].axhline(m - .5, color="w", lw=.3, alpha=.5)
        for q, z in tahdit.items():
            if a <= z <= b: ax[0].axvline(z, color="cyan", lw=.7, alpha=.7); ax[0].text(z + .02, 102.5, f"t.{q}", color="cyan", fontsize=8)
        ax[1].plot(tt, o, "k", lw=.8); ax[1].plot(tt[p], o[p], "r.", ms=5); ax[1].set_ylabel("aluke"); ax[1].set_ylim(0, 3); ax[2].plot(tt, r, "b", lw=1); ax[2].set_ylabel("dB"); ax[2].grid(alpha=.4)
        q = Z[:, int(a * 100):int(b * 100)]; ax[3].imshow(q, aspect="auto", extent=(a, b, len(q), 0), cmap="viridis", vmin=0, vmax=1); ax[3].set_yticks(np.arange(len(q)) + .5, [k for k, _ in VAL], fontsize=7); ax[3].set_xticks(np.arange(a, b + .01, .5 if b - a <= 14 else 1)); ax[3].tick_params(axis="x", labelsize=8, rotation=45); f.savefig(ulos, dpi=88, bbox_inches="tight"); plt.close(f)


if __name__ == "__main__":
    if sys.argv[1] == "kaikki":                                                          # kaikki <kansio> <askel> [osa/osia]: koko osa kuvina ja taulukoina
        import contextlib; K = Path(sys.argv[2]); st = float(sys.argv[3]); k, n = (int(q) for q in (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/")); K.mkdir(parents=True, exist_ok=True)
        for j, a in enumerate(np.arange(0, 842, st)):
            if j % n == k and not (K / f"{int(a):03d}.txt").exists():
                with open(K / f"{int(a):03d}.txt", "w", encoding="utf8") as f, contextlib.redirect_stdout(f): patka(float(a), float(min(842.4, a + st)), str(K / f"{int(a):03d}.png"))
    else: patka(float(sys.argv[1]), float(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
