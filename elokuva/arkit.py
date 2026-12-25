"""arkit.py kansio [t0 t1 väli]: koko elokuva arkkeina (30 kuvaa arkilla, aika jokaisen kulmassa) samoista ruuduista kuin koko.py. Kriitikoille ja omaan katseluun.
ISO=1: 16 isompaa kuvaa arkilla. Viimeinen läpikäynti ennen lopullista tehdään näillä 1,5 s välein: pienistä ei näe tynkäkättä eikä kattoon jäänyttä kiekkoa."""
import os
import sys
from pathlib import Path

import cv2
import numpy as np

A = sys.argv[1:]
sys.argv = ["koko.py"]
sys.path.insert(0, str(Path(__file__).parent))
import koko  # noqa: E402

ulos, t0, t1, vali = Path(A[0]), float(A[1]) if len(A) > 1 else 0.0, float(A[2]) if len(A) > 2 else koko.aanen_kesto(), float(A[3]) if len(A) > 3 else 1.0
ulos.mkdir(parents=True, exist_ok=True)
J = koko.janat()
w, h, sar, riv = (640, 320, 4, 4) if os.environ.get("ISO") else (384, 192, 5, 6)
hetket = np.arange(t0, t1, vali)
for a in range(0, len(hetket), sar * riv):
    K = np.zeros((h * riv, w * sar, 3), np.uint8)
    for n, t in enumerate(hetket[a:a + sar * riv]):
        o = next(((n_, x, y, k) for n_, x, y, _, k in J if x - .02 <= t < y), None)
        q = koko.valitse(o[0], round((t - o[1]) * koko.FPS), round((o[2] - o[1]) * koko.FPS), o[3]) if o else ([], "puuttuu")
        x = cv2.resize(koko.lue(q[0][0][0]), (w, h), interpolation=cv2.INTER_AREA) if q[0] else np.zeros((h, w, 3), np.uint8)
        cv2.putText(x, f"{int(t // 60)}:{t % 60:04.1f} {o[0] if o else ''}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (90, 220, 255), 1, cv2.LINE_AA)
        K[(n // sar) * h:(n // sar + 1) * h, (n % sar) * w:(n % sar + 1) * w] = x
    f = ulos / f"arkki_{int(hetket[a]):03d}.jpg"
    cv2.imwrite(str(f), K, [cv2.IMWRITE_JPEG_QUALITY, 88])
print("arkkeja", len(range(0, len(hetket), sar * riv)))
