"""koko.py ulos.mp4 [alku loppu]: koko elokuva yhdeksi videoksi siitä, mitä on valmiina. Ajat sekunteina musiikissa.
Jokaiselle hetkelle otetaan paras olemassa oleva kuva: valmis ruutu, sitten karkea ruutu, sitten pysäytyskuva (merkitään 'luonnos'). Mitään ei renderöidä, joten tämän voi ajaa milloin vain."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
E, W, H, FPS = Path("build/elokuva"), 1920, 1080, 24
# aikajana: jaksot järjestyksessä; jokaisella kansiot parhaasta huonoimpaan
JAKSOT = [("alku", ["alku_filmi", "alku5v"]), ("metsa", ["aalto2_filmi", "aalto2b_filmi"]), ("tuisku", ["aalto3_filmi", "kuvat_filmi/tuisku"]), ("paluu", ["aalto4_filmi", "kuvat_filmi/paluu"]), ("demo", ["demo_filmi", "demo3"]), ("loppu", ["loppu_filmi", "kuvat_filmi/loppu"])]
KARKEA = {"aalto2b_filmi"}


def lista(ka):
    """Ensimmäinen kansio, jossa on otoslista, määrää jakson otokset."""
    for k in ka:
        if (E / k / "otokset.json").exists():
            return json.load(open(E / k / "otokset.json"))
    return []


def janat():
    """[(otos, t0, t1, jakso, kansiot)]: seuraavan jakson alku katkaisee edellisen."""
    r = []
    for j, ka in JAKSOT:
        L = lista(ka)
        if L:
            a = L[0][1]
            r = [(n, x, min(y, a), q, k) for n, x, y, q, k in r if x < a - .02]
            r += [(n, x, y, j, ka) for n, x, y in L]
    return r


@lru_cache(None)
def ruudut(k, n):
    """{ruudun numero: tiedosto}; pysäytyskuville numero on niiden kohta otoksessa."""
    D = E / k
    if k.startswith("kuvat"):
        return {int(f.stem.rsplit("_", 1)[1]) / 100: f for f in D.glob(f"osa*/{n}_*.jpg")}
    return {int(f.stem): f for f in (D / n).glob("[0-9]*.jpg")} if (D / n).exists() else {}


def valitse(n, i, m, ka):
    """-> [(tiedosto, paino)], laji"""
    for k in ka:
        R = ruudut(k, n)
        if not R:
            continue
        if k.startswith("kuvat"):
            o = sorted(R)
            p = (i + .5) / m
            j = min(range(len(o)), key=lambda q: abs(o[q] - p))
            rajat = [(o[q] + o[q + 1]) / 2 for q in range(len(o) - 1)]
            v = 5.0 / m                                                      # ristikuva puolen sekunnin aikana
            for q, r in enumerate(rajat):
                if abs(p - r) < v:
                    w = (p - r + v) / (2 * v)
                    return [(R[o[q]], 1 - w), (R[o[q + 1]], w)], "luonnos"
            return [(R[o[j]], 1.0)], "luonnos"
        for d in range(0, 3):                                                # karkeassa videossa on vain joka toinen ruutu
            if i - d in R:
                return [(R[i - d], 1.0)], "karkea" if k in KARKEA else "valmis"
    return [], "puuttuu"


@lru_cache(64)
def lue(f):
    x = cv2.imread(str(f))
    h, w = x.shape[:2]
    if w == 640:                                                             # karkea 16:9 rajataan samaan kuvasuhteeseen kuin valmis jakso
        x = x[(h - w // 2) // 2:(h + w // 2) // 2]
        h = x.shape[0]
    k = min(W / w, H / h)
    x = cv2.resize(x, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    y = np.zeros((H, W, 3), np.uint8)
    a, b = (H - x.shape[0]) // 2, (W - x.shape[1]) // 2
    y[a:a + x.shape[0], b:b + x.shape[1]] = x
    return y


def kuva(q):
    v, laji = q
    if not v:
        return np.zeros((H, W, 3), np.uint8)
    x = lue(v[0][0]) if len(v) == 1 else cv2.addWeighted(lue(v[0][0]), v[0][1], lue(v[1][0]), v[1][1], 0)
    if laji != "valmis":
        x = x.copy()
        cv2.putText(x, laji, (W - 150, H - 22), cv2.FONT_HERSHEY_DUPLEX, .7, (150, 150, 150), 1, cv2.LINE_AA)
    return x


if __name__ == "__main__":
    J = janat()
    ulos, t0, t1 = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else J[0][1], float(sys.argv[3]) if len(sys.argv) > 3 else J[-1][2]
    ty, tila = [], {}
    nykyinen = 0
    for f in range(round(t0 * FPS), round(t1 * FPS)):
        t = f / FPS + 1e-4
        while nykyinen < len(J) - 1 and t >= J[nykyinen][2]:
            nykyinen += 1
        n, a, b, j, ka = J[nykyinen]
        q = valitse(n, round((t - 1e-4 - a) * FPS), round((b - a) * FPS), ka) if a - .02 <= t < b + .02 else ([], "puuttuu")
        ty.append(q)
        tila.setdefault((j, q[1]), []).append(f / FPS)
    for (j, l), x in tila.items():
        print(f"{j:7s} {l:8s} {len(x) / FPS:6.1f} s   {int(x[0] // 60)}:{x[0] % 60:04.1f}-{int(x[-1] // 60)}:{x[-1] % 60:04.1f}")
    kesto, hilj = (round(t1 * FPS) - round(t0 * FPS)) / FPS, max(0, -t0)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", f"{max(0, t0)}", "-t", f"{kesto}", "-i", "build/kullervo1/soundtrack.wav", "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-af", (f"adelay={round(hilj * 48000)}S:all=1," if hilj else "") + f"afade=t=out:st={kesto - .35:.3f}:d=0.35", "-t", f"{kesto}", "-movflags", "+faststart", ulos], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(8) as ex:                                        # luetaan etukäteen, mutta enintään 48 ruutua muistissa
        jono = []
        for q in ty:
            jono.append(ex.submit(kuva, q))
            if len(jono) >= 48:
                p.stdin.write(jono.pop(0).result().tobytes())
        for x in jono:
            p.stdin.write(x.result().tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg kaatui")
    print("koottu", ulos, f"{kesto:.2f} s")
