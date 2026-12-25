r"""Koeääni ennen kuin levyn oma ääni on saatavilla: vanha levytys venytetään tahti tahdilta uuden levytyksen aikoihin (WSOLA, sävelkorkeus ei muutu).
.venv\Scripts\python.exe analysis\koeaani.py kullervo1 berglund1970  ->  build/<uusi>/koeaani.wav   Vain kuvan ja musiikin yhteyden tarkistamiseen, ei julkaisuun."""
import json
import sys
from pathlib import Path

import numba
import numpy as np
import soundfile as sf

J = Path(__file__).resolve().parent.parent


@numba.njit(cache=True)
def wsola(x, kohta, N, H, V):
    """x (n, 2), kohta[k] = lukukohta näytteinä ulostulon ruudulle k; ikkuna N, askel H, haku ±V sovittaa vaiheen edelliseen."""
    K = len(kohta); y = np.zeros((K * H + N, 2)); w = .5 - .5 * np.cos(2 * np.pi * np.arange(N) / N); m = x[:, 0] + x[:, 1]; p = int(kohta[0])
    for k in range(K):
        t = int(kohta[k])
        if k:
            j, b, bi = p + H, -1e18, t                                   # luonnollinen jatko edelliselle palalle
            if abs(j - t) <= 2:
                bi = j
            elif j + N < len(m):
                for s in range(-V, V + 1, 4):
                    q = t + s
                    if q < 0 or q + N >= len(m):
                        continue
                    c, e = 0.0, 1e-9
                    for i in range(0, N, 8):
                        c += m[j + i] * m[q + i]; e += m[q + i] ** 2
                    c /= np.sqrt(e)
                    if c > b:
                        b, bi = c, q
            t = bi
        p = max(0, min(t, len(m) - N - 1))
        for i in range(N):
            y[k * H + i, 0] += w[i] * x[p + i, 0]; y[k * H + i, 1] += w[i] * x[p + i, 1]
    return y


def main(vanha, uusi):
    A, U = (json.load(open(J / "annotations" / f"ajat_{n}.json", encoding="utf8")) for n in (vanha, uusi))
    x, y = (np.array([q["ajat"][k]["t"] for k in A["ajat"]] + [q["tahdit"][k] for k in A["tahdit"]]) for q in (A, U))
    j = np.unique(x, return_index=True)[1]; x, y = x[j], y[j]
    ok = np.r_[True, np.diff(np.maximum.accumulate(y)) > .02]; x, y = x[ok], y[ok]
    a, sr = sf.read(J / "build" / vanha / "soundtrack.wav", dtype="float64", always_2d=True)
    kesto = json.load(open(J / "build" / uusi / "mitat.json"))["nayte"] / 48000
    H, N = 1024, 2048
    t = np.arange(int(kesto * sr / H)) * H / sr
    k = np.interp(t, np.r_[y[0] - x[0], y, y[-1] + len(a) / sr - x[-1]], np.r_[0, x, len(a) / sr])
    r = wsola(a[:, :2], np.clip(k * sr - N / 2, 0, len(a) - N - 1), N, H, 700)
    r[:int(max(0, y[0] - .25) * sr)] = 0
    sf.write(J / "build" / uusi / "koeaani.wav", (r / max(1, np.abs(r).max())).astype(np.float32), sr, subtype="PCM_16"); print("koeääni", round(len(r) / sr, 2), "s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
