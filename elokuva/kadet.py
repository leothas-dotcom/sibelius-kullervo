"""kadet.py kansio ulos.jpg [otoksia rivillä] [otos,otos]: kokoaa mittarin KUVA=1-kuvat arkeiksi. Joka otos: ylhäällä koko vartalo, alla vasen ja oikea käsi läheltä, hetki kerrallaan.
Näin joka asento katsotaan isona ennen renderöintiä: NOPEA=1 KUVA=1 ELOKUVA=koti ./elokuva/aja.sh mittaa.py <kansio> 900 kaikki"""
import sys
from pathlib import Path

import cv2
import numpy as np

D, ulos, sar = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2
vain = sys.argv[4].split(",") if len(sys.argv) > 4 else None
S = {}
for f in D.rglob("*_[012]_[0-9]_*.png"):
    n, r, j, t = f.stem.split("_")
    if vain is None or n in vain:
        S.setdefault(n, {})[int(r), int(j)] = (float(t), f)
K = []
for n, q in sorted(S.items(), key=lambda x: min(v[0] for v in x[1].values())):
    m = max(j for _, j in q) + 1
    x = np.vstack([np.hstack([cv2.imread(str(q[r, j][1])) if (r, j) in q else np.zeros((330, 330, 3), np.uint8) for j in range(m)] + [np.zeros((330, 330, 3), np.uint8)] * (4 - m)) for r in range(3)])
    cv2.putText(x, f"{n} {q[0, 0][0]:.0f} s", (8, 26), 0, .8, (90, 220, 255), 2, cv2.LINE_AA)
    cv2.rectangle(x, (0, 0), (x.shape[1] - 1, x.shape[0] - 1), (90, 90, 90), 2)
    K.append(x)
riv = 2
for a in range(0, len(K), sar * riv):
    k = K[a:a + sar * riv]
    k += [np.zeros_like(k[0])] * (-len(k) % sar)
    y = np.vstack([np.hstack(k[i:i + sar]) for i in range(0, len(k), sar)])
    cv2.imwrite(str(ulos.with_name(f"{ulos.stem}_{a // (sar * riv)}{ulos.suffix}")), y, [1, 88])
print("otoksia", len(K), "arkkeja", -(-len(K) // (sar * riv)))
