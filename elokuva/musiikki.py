"""Musiikki kuvaa varten: äänen spektri (revontuli), kanavat, ankkurit ja iskut.

Kaikki ajat ovat sekunteja soundtrack.wav:n alusta. Kanavat ovat 30 kertaa sekunnissa.
Levytyksen vaihtuessa ajetaan sama putki uudelle äänitteelle; täällä ei ole kovakoodattuja sekunteja.
"""
import json
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
DATA = JUURI / "build" / "kullervo1"
VALI = JUURI / "build" / "elokuva"
FPS = 30
MIDI0 = 28.0          # revontulen matalin sävel (E1)
OSIA = 3              # osaa puolisävelaskelta kohti
OKT = 7               # oktaavia


def laske_spektri():
    """VQT 30 kuvaa/s: sr 15360, hop 512. Tulos 0..1, sävelet erottuvat taustasta."""
    import librosa
    ulos = VALI / "spektri.npy"
    if ulos.exists():
        return np.load(ulos)
    y, _ = librosa.load(DATA / "soundtrack.wav", sr=15360, mono=True)
    n = 12 * OSIA * OKT
    C = np.abs(librosa.vqt(y, sr=15360, hop_length=512, fmin=librosa.midi_to_hz(MIDI0),
                           n_bins=n, bins_per_octave=12 * OSIA, gamma=12))
    dB = librosa.amplitude_to_db(C, ref=np.percentile(C, 99.9))
    # taajuuspainotus: ylärekisteri on luonnostaan heikompi, nostetaan 3,5 dB/oktaavi keskialueen yli
    okt = np.arange(n) / (12 * OSIA)
    dB = dB + np.clip(okt - 2.0, 0, None)[:, None] * 4.0
    taso = np.clip((dB + 58) / 58, 0, 1.15)
    # paikallinen kontrasti: vähennetään ±4 puolisävelaskeleen mediaani, jotta sävelet ovat säteitä eivätkä mattoa
    from scipy.ndimage import median_filter, gaussian_filter1d
    pohja = median_filter(taso, size=(8 * OSIA + 1, 1), mode="nearest")
    huippu = np.clip(taso - pohja, 0, None)
    S = taso ** 2.2 * 0.35 + huippu * taso * 3.0
    S = gaussian_filter1d(S, 0.6, axis=0)
    S = np.clip(S, 0, 2).T.astype(np.float32)      # (ruutu, sävel)
    VALI.mkdir(parents=True, exist_ok=True)
    np.save(ulos, S)
    return S


class Musiikki:
    def __init__(self):
        o = json.load(open(DATA / "ohjaus.json", encoding="utf8"))
        self.o = np.fromfile(DATA / "ohjaus.f32", np.float32).reshape(-1, o["kanavia"])
        self.o_n = {k["nimi"]: i for i, k in enumerate(o["kanavat"])}
        s = json.load(open(DATA / "soitin.json", encoding="utf8"))
        self.s = np.fromfile(DATA / "soitin.f32", np.float32).reshape(-1, s["kanavia"])
        self.s_n = {k["nimi"]: i for i, k in enumerate(s["kanavat"])}
        a = json.load(open(JUURI / "annotations" / "ajat_kullervo1.json", encoding="utf8"))
        self.ajat, self.tahdit = a["ajat"], {int(k): v for k, v in a["tahdit"].items()}
        self.kesto = o["kesto_s"]
        self.spektri = laske_spektri()
        self._sile = {}

    def t(self, nimi, loppu=False):
        a = self.ajat[nimi]
        return a["loppu"] if loppu else a["t"]

    def _kanava(self, nimi):
        return self.o[:, self.o_n[nimi]] if nimi in self.o_n else self.s[:, self.s_n[nimi]]

    def sile(self, nimi, nousu=0.05, lasku=0.35):
        """Kanava seuraajalla, joka nousee nopeasti ja laskee hitaasti (voima ja kitka)."""
        k = (nimi, nousu, lasku)
        if k not in self._sile:
            x = self._kanava(nimi).astype(np.float64)
            a, b = 1 - np.exp(-1 / (FPS * nousu)), 1 - np.exp(-1 / (FPS * lasku))
            y = np.empty_like(x)
            v = x[0]
            for i, xi in enumerate(x):
                v += (xi - v) * (a if xi > v else b)
                y[i] = v
            self._sile[k] = y
        return self._sile[k]

    def arvo(self, nimi, t, nousu=0.05, lasku=0.35):
        y = self.sile(nimi, nousu, lasku)
        x = np.clip(t * FPS, 0, len(y) - 1.001)
        i = int(x)
        return float(y[i] + (y[i + 1] - y[i]) * (x - i))


if __name__ == "__main__":
    S = laske_spektri()
    print(S.shape, S.mean(), np.percentile(S, [50, 90, 99, 99.9]))
