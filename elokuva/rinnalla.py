"""rinnalla.py edellinen_video.mp4 ulos_kansio [otos ...] : jokaisen kohtauksen kasvot edellisestä versiosta ja uusista 4K-ruuduista päällekkäin, kolme hetkeä kohtausta kohti.
Ajetaan aina ennen kokoamista, kun jotain yhteistä (ryhti, tukka, kädet, valo) on muutettu: 29.12.2026 ryhdin korjaus nosti pään pystyyn myös surussa, eikä yksikään mittari huomannut, että tunne katosi.
Pään paikka tulee mittauksesta (ASENNOT=1 mittaa.py -> build/elokuva/asennot/<uusin>). Tulos: ulos/<otos>.jpg ja arkit ulos/_arkki<n>.jpg (ylhäällä vanha, alla uusi)."""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from levytys import LEV
B, JAKSOT, W, H, ALKU = Path("build/elokuva"), ("alku", "metsa", "harju", "paluu", "koti"), 3840, 1920, .75      # ALKU: videon nollahetki on 0,75 s ennen musiikin nollaa
LUT = (255 * (np.arange(256) / 255) ** .75).astype(np.uint8)


def rajaa(im, x, y, r, teksti):
    k = 150 / r
    g = LUT[cv2.warpAffine(im, np.float32([[k, 0, 150 - x * k], [0, k, 150 - y * k]]), (300, 300), flags=cv2.INTER_AREA if r > 150 else cv2.INTER_CUBIC, borderValue=(50, 50, 50))]
    return cv2.putText(g, teksti, (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA)


def otos(a):
    n, j, t0, m = a
    if n not in A:
        return None
    d = np.load(A[n], allow_pickle=True)
    h, R = [str(q) for q in d["luut"]].index("head"), []
    for u in (.12, .5, .88):
        i = 2 * min(int(u * m), (len(d["P"]) - 1) // 2)
        f, K = B / f"{LEV}_{j}_4k/{n}/{i:05d}.jpg", d["kam"][i]
        q = (d["P"][i, h] + [0, 0, .07] - K[:3, 3]) @ K[:3, :3]
        if not f.exists() or q[2] > -.05:
            continue
        s = W / 36 / d["koko"][i, h]                                                        # pistettä metriä kohti pään etäisyydellä
        x, y, r = W / 2 + q[0] * s, H / 2 - q[1] * s, .30 * s
        if not (-.3 * r < x < W + .3 * r and -.3 * r < y < H + .3 * r and r > 45):
            continue
        v = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0 + ALKU + i / 24 + .01:.3f}", "-i", VIDEO, "-frames:v", "1", "-vf", f"scale={W}:-2", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout
        e = cv2.imdecode(np.frombuffer(v, np.uint8), 1)
        e = e[(e.shape[0] - H) // 2:][:H]
        R.append(np.vstack([rajaa(e, x, y, r, f"{n} ennen {i}"), rajaa(cv2.imread(str(f)), x, y, r, f"{n} nyt {i}")]))
    if not R:
        return None
    x = np.hstack(R + [np.zeros((600, 300, 3), np.uint8)] * (3 - len(R)))
    cv2.imwrite(str(U / f"{n}.jpg"), x, [1, 90])
    return n, x


if __name__ == "__main__":
    VIDEO, U, V = sys.argv[1], Path(sys.argv[2]), set(sys.argv[3:])
    U.mkdir(parents=True, exist_ok=True)
    A = {Path(f).stem: f for f in sorted(glob.glob(str(B / "asennot/*/*/*.npz")), key=os.path.getmtime)}                                  # uusin mittaus voittaa
    O = [(n, j, x, len(range(0, round((y - x) * 24), 2))) for j in JAKSOT for n, x, y in json.load(open(B / f"{LEV}_{j}_filmi/otokset.json")) if not V or n in V]
    with ThreadPoolExecutor(4) as ex:
        T = [q for q in ex.map(otos, O) if q]
    for k, a in enumerate(range(0, len(T), 12)):
        r = [x for _, x in T[a:a + 12]]
        r += [np.zeros((600, 900, 3), np.uint8)] * (-len(r) % 4)
        cv2.imwrite(str(U / f"_arkki{k}.jpg"), cv2.resize(np.vstack([np.hstack(r[b:b + 4]) for b in range(0, len(r), 4)]), None, fx=.66, fy=.66, interpolation=cv2.INTER_AREA), [1, 88])
    print(len(T), "otosta:", " ".join(n for n, _ in T))
