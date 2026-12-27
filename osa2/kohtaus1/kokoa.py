"""Kohtauksen 1 maalatut ruudut videoksi äänen kanssa. Jokainen ruutu haetaan musiikin kellosta, joten leikkaukset eivät liu'u.
kokoa.py <ulos.mp4>   |   kokoa.py arkki <kuva.jpg> <t0> <t1> <väli> [leveys]"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import otokset as OT

R = J / "build/osa2/ruudut"; AANI = J / "build/berglund1970_osa2/soundtrack.wav"; LOPPU = OT.OTOKSET[OT.JARJESTYS[-1]]["t"][1]


def ruutu(t):
    """Kaksi ensimmäistä piirrosta jää pois: kankaan laskussa olkasauma on niissä vielä auki, joten kolmatta pidetään."""
    o = [o for o in OT.JARJESTYS if OT.OTOKSET[o].get("alkaa", OT.OTOKSET[o]["t"][0]) - 1e-6 <= t][-1]; return o, R / f"m{o}" / f"{max(4, 2 * int((t - OT.OTOKSET[o]['t'][0]) * 12 + 1e-6)):05d}.jpg"


if __name__ == "__main__":
    if sys.argv[1] == "arkki":
        a, b, v = map(float, sys.argv[3:6]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 480; A = []
        for t in np.arange(a, b, v):
            o, f = ruutu(t); im = cv2.imread(str(f)); im = np.zeros((640, 960, 3), np.uint8) if im is None else im; im = cv2.resize(im, (w, w * 2 // 3), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{o} {t:.2f}", (12, 26), 0, .6, (0, 0, 200), 2); A.append(im)
        n = 1920 // w; A += [A[0] * 0] * (-len(A) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(A[i:i + n]) for i in range(0, len(A), n)])); sys.exit()
    LOPPU = float(sys.argv[2]) if len(sys.argv) > 2 else LOPPU                              # lyhyempi pätkä katsottavaksi
    F = [ruutu(n / 12)[1] for n in range(int(LOPPU * 12))]; puuttuu = [f for f in F if not f.exists()]
    if puuttuu: sys.exit(f"VAJAA: {len(puuttuu)} ruutua puuttuu, esim. {puuttuu[0]}")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", "12", "-i", "-", "-t", str(LOPPU), "-i", str(AANI), "-af", f"afade=t=out:st={LOPPU - .8}:d=0.8", "-r", "24", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    for f in F: p.stdin.write(f.read_bytes())
    p.stdin.close(); print(len(F), "ruutua", LOPPU, "s, ffmpeg", p.wait())
