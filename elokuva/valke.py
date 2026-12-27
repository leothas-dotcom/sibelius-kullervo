"""valke.py [kansio ...]: jokainen ruutu, joka välähtää. Ruutu tai sen osa poikkeaa molemmista naapureistaan, vaikka naapurit ovat keskenään samat (varjo yhden ruudun ajan, musta laatikko, esine väärässä paikassa).
Ajetaan aina valmiille ruuduille ennen kokoamista: kuvasarja-arkista yhden ruudun vika ei näy (Niko 27.12.2026: isän jalkojen varjo välkkyi, enkä huomannut)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import levytys as LV

E = Path("build/elokuva")


def otos(p):
    f = sorted(Path(p).glob("[0-9]*.jpg"))
    if len(f) < 6:
        return p, []
    X = np.stack([cv2.resize(cv2.imread(str(q)), (240, 120), interpolation=cv2.INTER_AREA) for q in f]).astype(np.float32).mean(3)
    B = X.reshape(len(X), 12, 10, 24, 10).mean((2, 4))                                       # 12 x 24 ruutua, kukin 10 x 10 pistettä
    n = np.stack([B[:-4], B[1:-3], B[3:-1], B[4:]])                                          # kaksi ruutua ennen ja kaksi jälkeen ovat keskenään samat, keskimmäinen ei
    poik = np.abs(B[2:-2] - np.median(n, 0)) - 2.0 * (n.max(0) - n.min(0))
    pohja = 5.0
    k = (poik > pohja).sum((1, 2))
    yksin = lambda i: all(k[j] * 3 < k[i] for j in (i - 1, i + 1) if 0 <= j < len(k))       # naapureissa ei samaa: liikkuva esine tai leikkaava runko näkyy usealla ruudulla peräkkäin
    return p, [(f[i + 2].stem, int(k[i]), round(float(poik[i].max()), 1)) for i in np.flatnonzero(k >= 4) if yksin(i)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    K = [Path(q) for q in sys.argv[1:]] or [E / f"{LV.LEV}_{j}_luonnos" for j in ("alku", "metsa", "harju", "paluu", "koti")]
    P = [str(k / s) for k in K for s, *_ in json.load(open(k / "otokset.json")) if (k / s).is_dir()]
    with ProcessPoolExecutor(10) as ex:
        R = [r for r in ex.map(otos, P, chunksize=2)]
    for p, v in R:
        if v:
            print(f"{Path(p).name:5s} {len(v):3d} välähdystä:", " ".join(f"{a}({n}, {d})" for a, n, d in v[:14]))
    print(len(P), "otosta,", sum(bool(v) for _, v in R), "otoksessa välähdyksiä")
