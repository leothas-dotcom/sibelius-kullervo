r"""Kellotarkistus: soiko videon ääni samaa aikaa kuin build/<paketti>/soundtrack.wav (ajan totuus).
  .venv\Scripts\python.exe -I analysis\kellot.py build\mono1 runs\mono1\video.mp4 [--start 0]
Mittaa ristikorrelaatiolla (mono, 8 kHz) viiveen ikkunoittain: alku, keskikohta ja loppu. Tavoite 0 ms (raja 20 ms)."""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

def mono8k(path, start=0.0, dur=None):
    with tempfile.TemporaryDirectory() as d:
        o = Path(d) / "x.wav"
        cmd = ["ffmpeg", "-v", "error", "-y"] + (["-ss", str(start)] if start else []) + ["-i", str(path)] + (["-t", str(dur)] if dur else []) + ["-ar", "8000", "-ac", "1", str(o)]
        subprocess.run(cmd, check=True)
        return sf.read(o, dtype="float32")[0]

pk, video = Path(sys.argv[1]), Path(sys.argv[2])
start = float(sys.argv[sys.argv.index("--start") + 1]) if "--start" in sys.argv else 0.0
ref, vid = mono8k(pk / "soundtrack.wav", start), mono8k(video)
n = min(len(ref), len(vid)); print(f"kesto: ref {len(ref)/8000:.2f} s, video {len(vid)/8000:.2f} s")
bad = False
for name, a in [("alku", 0), ("keski", n // 2 - 8000 * 10), ("loppu", n - 8000 * 20)]:
    a = max(a, 0); w = slice(a, a + 8000 * 20)
    c = signal.correlate(ref[w], vid[w], mode="full", method="fft")
    lag = (np.argmax(c) - (len(vid[w]) - 1)) / 8000 * 1000
    print(f"{name:6s} viive {lag:+.1f} ms"); bad |= abs(lag) > 20
print("KELLOT: " + ("VIRHE" if bad else "OK"))
sys.exit(1 if bad else 0)
