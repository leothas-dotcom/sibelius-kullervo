"""hartiat.py loki.txt[,loki.txt...] ulos.jpg [kuvia otosta kohti]: hartioiden ja kauluksen lähikuvat lopullisista ruuduista arkiksi, kaikki otokset kerralla.
Paikat tulevat mittarista (KUVASSA=1 mittaa.py). Näin löytyivät 25.12. neuleen läpi tulleet ihoviillot, joita ei näe koko kuvasta."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

import levytys as LV

E = Path("build/elokuva")
KA = {j: f"{LV.LEV}_{j}_luonnos" for j in ("alku", "metsa", "harju", "paluu", "koti")}
OT = {n: k for k in KA.values() if (E / k / "otokset.json").exists() for n, *_ in json.load(open(E / k / "otokset.json"))}
R, m, K = {}, int(sys.argv[3]) if len(sys.argv) > 3 else 12, []
for f in sys.argv[1].split(","):
    for l in open(f, encoding="utf8"):
        if l.startswith("KUVASSA"):
            n, i, u, v, z, u2, v2 = json.loads(l[8:])
            if z > 0 and -.05 < u < 1.05 and -.1 < v < 1.05:
                R.setdefault(n, []).append((i, u, v, float(np.hypot((u2 - u) * 1920, (v2 - v) * 960))))
S = 158
for n, l in R.items():
    l = [q for q in l if q[3] > 14]                                      # kauempaa viilto ei näy
    if not l:
        continue
    for i, u, v, d in [l[j] for j in np.unique(np.linspace(0, len(l) - 1, m).round().astype(int))]:
        f = E / OT[n] / n / f"{i:05d}.jpg"
        x = cv2.imread(str(f))
        if x is None:
            continue
        m_ = x.shape[1] / 1920                                               # mitat ovat 1920 pisteen leveydelle, ruudut voivat olla pienempiä
        r = int(max(24 * m_, 1.75 * d * m_))
        cx, cy = int(u * x.shape[1]), int(x.shape[0] / 2 + (-(v - .5) * 960 + .55 * d) * m_)
        x = cv2.copyMakeBorder(x, r, r, r, r, cv2.BORDER_CONSTANT)[max(0, cy):cy + 2 * r, max(0, cx):cx + 2 * r]
        if min(x.shape[:2]) < 8:
            continue
        x = cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA if 2 * r > S else cv2.INTER_CUBIC).astype(np.float32)
        x = np.clip(x * min(3.0, 105 / max(12, x.mean())), 0, 255).astype(np.uint8)
        cv2.putText(x, f"{n} {i}", (3, 11), 0, .38, (90, 220, 255), 1, cv2.LINE_AA)
        K.append(x)
u, sar, riv = Path(sys.argv[2]), 12, 13
for a in range(0, len(K), sar * riv):
    q = K[a:a + sar * riv]
    q += [np.zeros_like(q[0])] * (-len(q) % sar)
    cv2.imwrite(str(u.with_name(f"{u.stem}_{a // (sar * riv) + 1}{u.suffix}")), np.vstack([np.hstack(q[b:b + sar]) for b in range(0, len(q), sar)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("lähikuvia", len(K), "arkkeja", -(-len(K) // (sar * riv)))
