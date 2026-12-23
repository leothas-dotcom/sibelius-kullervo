"""Ruudut + ääni videoksi: kokoa.py kansio ulos.mp4 väli"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
D, ulos, vali = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
J = Path(__file__).resolve().parent.parent
aja = json.load(open(D / "otokset.json"))
lista, puuttuu, alku, tyhjat = [], 0, None, []
for n, t0, t1 in aja:
    k = D / n
    m = int(round((t1 - t0) * 24))
    if not k.exists():
        tyhjat.append(n)
        continue
    if alku is None:
        alku = t0
    edel = None
    for i in range(0, m, vali):
        f = k / f"{i:05d}.jpg"
        if not f.exists():
            puuttuu += 1
            f = edel
        if f is None:
            continue
        edel = f
        kesto = (min(m, i + vali) - i) / 24
        lista.append(f"file '{f.resolve().as_posix()}'\nduration {kesto:.6f}")
    loppu = t1
(D / "lista.txt").write_text("\n".join(lista) + "\n")
kesto = loppu - alku
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(D / "lista.txt"), "-ss", f"{max(0, alku)}", "-t", f"{kesto}", "-i", str(J / "build/kullervo1/soundtrack.wav"),
       "-map", "0:v", "-map", "1:a", "-r", "24", "-c:v", "libx264", "-crf", sys.argv[4] if len(sys.argv) > 4 else "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
       "-af", (f"afade=t=in:d=0.12,adelay={round(-alku * 48000)}S:all=1," if alku < 0 else "") + f"afade=t=out:st={kesto - .35:.3f}:d=0.35", "-t", f"{kesto}", "-movflags", "+faststart", ulos]
subprocess.run(cmd, check=True)
print("koottu", ulos, "kesto %.2f" % kesto, "ruutuja", len(lista), "puuttuu", puuttuu)
if puuttuu or tyhjat:                                          # vajaa video ei saa näyttää valmiilta
    sys.exit(f"VAJAA: {puuttuu} ruutua puuttuu, otokset ilman ruutuja: {tyhjat or 'ei yhtään'}")
