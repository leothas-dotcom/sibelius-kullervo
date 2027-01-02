"""Version 8 leikkaus: koko elokuva valmiista ruuduista käsikirjoituksen (docs/kasikirjoitus.md) järjestyksessä. Mitään ei renderöidä.
leikkaus.py ulos.mp4 [alku loppu]      koko elokuva tai väli elokuvan sekunteina (LEVEYS=960 oletus; 3840 = lopullinen, silloin CRF=16 ESIASETUS=medium AANI=320k)
leikkaus.py arkki ulos.jpg 0:10 0:14 …  ruudut niistä kohdista        leikkaus.py lista      leikkauslista aikoineen
leikkaus.py koko ulos.mp4 [osia]         lopullinen: kuva osissa rinnakkain, ääni yhtenä; LEVEYS=3840 CRF=16 ESIASETUS=medium AANI=320k. Jos ruutuja puuttuu, ei kokoa.
leikkaus.py puhelin ulos.mp4 mistä.mp4   960x480, alle 30 MiB
leikkaus.py katsomo kansio [suuret otokset]   arkit katsojatestiin: jokaisesta otoksesta vähintään yksi ruutu, kulmassa vain aika; alku, loppu ja nimetyt otokset suurina, jotta tekstit voi lukea
LISTA (leikkauslista.py): jokainen pala alkaa musiikin nimestä, ei luvusta, ja kestää seuraavan alkuun. Oletus: kuva on samassa musiikin kohdassa kuin alkuperäisessä elokuvassa, joten iskut ja askeleet pysyvät paikoillaan."""
import json
import os
import subprocess
import sys
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import levytys as LV

sys.stdout.reconfigure(encoding="utf-8")
W = int(os.environ.get("LEVEYS", 960))
H, FPS, E = W // 2, 24, Path("build/elokuva")
VANHAT = {j: [f"{LV.LEV}_{j}_v8", f"{LV.LEV}_{j}_4k" + ("_soi" if j == "alku" else "")] for j in ("alku", "metsa", "harju", "paluu", "koti")}     # v8 = sama otos, jossa vain näytön teksti on vaihtunut
UUDET = ["kotiin_4k", "kotiin_luonnos"]                                                          # uudet kuvat: lopullinen ensin, sitten karkea


@dataclass
class Pala:
    alku: float                                                                                 # musiikin aika, jossa pala alkaa
    otos: str
    kohta: float = None                                                                         # mistä otoksen kohdasta (sen omaa musiikin aikaa); None = samasta
    vauhti: float = 1.0
    rajaus: tuple = None                                                                        # (x, y, leveys) osuuksina tai pari näitä: kuva liikkuu ensimmäisestä toiseen
    savy: object = None                                                                         # f(t) -> (valotus, lämpö, kylläisyys)
    paalle: tuple = ()                                                                          # f(kuva BGR uint8, t) -> kuva, kehityksen jälkeen
    syy: str = ""                                                                               # mitä katsoja tässä tajuaa
    loppu: float = field(default=None)


@lru_cache(None)
def otokset():
    """{otos: (alku, loppu, kansiot)} vanhoista ja uusista listoista."""
    r = {}
    for j, ka in VANHAT.items():
        for k in ka[-1:]:
            f = E / k / "otokset.json"
            f = f if f.exists() else E / f"{LV.LEV}_{j}_4k" / "otokset.json"
            for n, a, b in json.load(open(f)):
                r[n] = (a, b, ka)
    for k in UUDET:
        if (E / k / "otokset.json").exists():
            for n, a, b in json.load(open(E / k / "otokset.json")):
                r.setdefault(n, (a, b, UUDET))
    return r


@lru_cache(None)
def ruudut(k, n):
    return {int(f.stem): f for f in (E / k / n).glob("[0-9]*.jpg")} if (E / k / n).exists() else {}


def tiedosto(n, i, m):
    """Otoksen n ruutu i: joka toinen on kuvattu, ja niistä näytetään seuraava (isku osuu ruutuun)."""
    for k in otokset()[n][2]:
        R = ruudut(k, n)
        if len(R) * 2 >= .9 * m or (k == UUDET[-1] and R):
            i = min(max(i, 0), max(R))
            for d in range(0, 4):
                for q in (i + d, i - d):
                    if q in R:
                        return R[q]
            return R[min(R, key=lambda q: abs(q - i))]
    return None


def _kehita(x, nimi, numero, lukko=threading.Lock()):
    import torch
    import filmi
    with lukko, torch.no_grad():
        y = torch.from_numpy(x[..., ::-1].copy()).to(filmi.L).permute(2, 0, 1)[None].float() / 255
        y = filmi.kehita(y, filmi.ilmeet(nimi, 0), [zlib.crc32(f"{nimi}{numero // 2 * 2:05d}".encode()) % 2 ** 31])[0]
        return (y.permute(1, 2, 0) * 255 + .5).to(torch.uint8).cpu().numpy()[..., ::-1]


def rajaa(x, r, u):
    if isinstance(r[0], (tuple, list)):
        u = u * u * (3 - 2 * u)
        r = tuple(a + (b - a) * u for a, b in zip(*r))
    h, w = x.shape[:2]
    cx, cy, k = (r[0] + r[2] / 2) * w, (r[1] + r[2] / 2) * h, 1 / r[2]
    M = np.array([[k, 0, w / 2 - k * cx], [0, k, h / 2 - k * cy]])
    return cv2.warpAffine(x, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def savyta(x, valotus=1.0, lampo=0.0, kylla=1.0):
    """Valon määrä, lämpö (+ kulta, - sininen) ja värien voima ennen filmikehitystä."""
    y = (x.astype(np.float32) / 255) ** 2.2 * np.array([1 - .55 * lampo, 1 - .06 * abs(lampo), 1 + .55 * lampo], np.float32) * valotus
    h = y @ np.array([.0722, .7152, .2126], np.float32)
    y = h[..., None] + (y - h[..., None]) * kylla
    return (np.clip(y, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)


@lru_cache(48 if W <= 1920 else 20)
def _valmis(f, raj, sav):
    x = cv2.imread(str(f))
    if x is None:
        raise OSError(f"ruutu ei aukea: {f}")
    if raj:
        x = rajaa(x, raj, 0)
    if x.shape[1] != W:
        x = cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA if x.shape[1] > W else cv2.INTER_CUBIC)
    if sav:
        x = savyta(x, *sav)
    return _kehita(x, f.parent.name, int(f.stem))


def ruutu(p, t):
    """Valmis ruutu musiikin ajasta t."""
    if p.otos == "musta":
        x = np.zeros((H, W, 3), np.uint8)
    else:
        a, b, _ = otokset()[p.otos]
        k = (p.alku if p.kohta is None else p.kohta) + (t - p.alku) * p.vauhti
        f = tiedosto(p.otos, round((k - a) * FPS), round((b - a) * FPS))
        if f is None:
            x = np.zeros((H, W, 3), np.uint8)
            cv2.putText(x, f"PUUTTUU {p.otos}", (W // 3, H // 2), cv2.FONT_HERSHEY_DUPLEX, W / 1400, (90, 90, 200), 1, cv2.LINE_AA)
        else:
            u, r = (t - p.alku) / max(p.loppu - p.alku, 1e-6), p.rajaus
            if r and isinstance(r[0], (tuple, list)):
                v = u * u * (3 - 2 * u)
                r = tuple(round(float(q + (s - q) * v), 5) for q, s in zip(*r))
            x = _valmis(f, tuple(r) if r else None, tuple(round(float(q), 3) for q in p.savy(t)) if p.savy else None)
    for g in p.paalle:
        x = g(x, t)
    return x


def leikkauslista():
    import importlib
    L = importlib.import_module(os.environ.get("LEIKKAUS", "leikkauslista"))
    P = sorted(L.LISTA, key=lambda p: p.alku)
    for a, b in zip(P, P[1:] + [None]):
        a.loppu = b.alku if b else L.LOPPU
    return P, L


def aanisuodin(hilj):
    """Ääni: hiljaisuus alkuun, ja nauhan kohina häivytetään lopussa, ettei se katkea kuuluvasti."""
    kesto = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(LV.aani())], capture_output=True, text=True).stdout)
    return f"afade=t=in:d=0.4,afade=t=out:st={kesto - 3.5:.3f}:d=3.4," + (f"adelay={round(hilj * 48000)}S:all=1," if hilj else "") + "apad"


def kokoa_osissa(ulos, n, T0, LOPPU, P):
    puuttuu = sorted({p.otos for p in P if p.loppu - p.alku > .05 and p.otos != "musta" and (p.otos not in otokset() or tiedosto(p.otos, 0, round((otokset()[p.otos][1] - otokset()[p.otos][0]) * FPS)) is None)})
    if puuttuu:
        sys.exit(f"VAJAA: {puuttuu}")
    D, N = Path("build/elokuva/osat"), round((LOPPU - T0) * FPS)
    D.mkdir(parents=True, exist_ok=True)
    r = [round(N * i / n) for i in range(n + 1)]
    L = [subprocess.Popen([sys.executable, __file__, str(D / f"{i}.mp4"), repr(r[i] / FPS), repr(r[i + 1] / FPS)], env={**os.environ, "VAINKUVA": "1"}) for i in range(n)]
    if any([q.wait() for q in L]):
        sys.exit("jokin osa kaatui")
    (D / "lista.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(n)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(D / "lista.txt"), "-i", str(LV.aani()), "-map", "0:v", "-map", "1:a", "-t", f"{N / FPS:.4f}", "-c:v", "copy", "-c:a", "aac", "-b:a", os.environ.get("AANI", "192k"), "-ar", "48000",
                    "-af", "aresample=48000," + aanisuodin(max(0.0, -T0)), "-movflags", "+faststart", ulos], check=True)
    m = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames,duration", "-of", "csv=p=0", ulos], capture_output=True, text=True).stdout.strip()
    print("koottu", ulos, "kesto ja ruudut:", m, "piti olla", round(N / FPS, 3), N)
    for f in D.glob("*"):
        f.unlink()


def puhelimeen(ulos, mista):
    kesto = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mista], capture_output=True, text=True).stdout)
    k = int((29.2 * 1048576 * 8 / kesto - 97000) / 1000)
    y = ["-c:v", "libx264", "-preset", "slow", "-b:v", f"{k}k", "-pix_fmt", "yuv420p", "-vf", "scale=960:480:flags=area"]
    loki = str(Path(ulos).with_suffix(""))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mista, *y, "-pass", "1", "-passlogfile", loki, "-an", "-f", "null", "-"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mista, *y, "-pass", "2", "-passlogfile", loki, "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", ulos], check=True)
    for f in Path(ulos).parent.glob(Path(loki).name + "-*.log*"):
        f.unlink()
    print("koottu", ulos, round(Path(ulos).stat().st_size / 1048576, 1), "MiB")


def kello(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


if __name__ == "__main__":
    P, L = leikkauslista()
    T0 = P[0].alku                                                                              # elokuvan nolla musiikin ajassa
    pala = lambda t: next(p for p in reversed(P) if t >= p.alku - 1e-6)
    if sys.argv[1] == "lista":
        for p in P:
            n = otokset().get(p.otos)
            on = p.otos == "musta" or (n and tiedosto(p.otos, 0, round((n[1] - n[0]) * FPS)) is not None)
            print(f"{kello(p.alku - T0):>8s} {p.loppu - p.alku:5.2f} s  {p.otos:6s} {'' if on else 'PUUTTUU '}{'siirretty ' if p.kohta is not None else ''}{'rajattu ' if p.rajaus else ''}{p.syy}")
        sys.exit()
    if sys.argv[1] == "arkki":
        K = []
        for s in sys.argv[3:]:
            m, q = (s.split(":") if ":" in s else (0, s))
            t = int(m) * 60 + float(q)
            x = cv2.resize(ruutu(pala(t + T0), t + T0), (640, 320), interpolation=cv2.INTER_AREA)
            for c, v in (((0, 0, 0), 4), ((255, 255, 255), 1)):
                cv2.putText(x, s, (8, 22), 0, .62, c, v, cv2.LINE_AA)
            K.append(x)
        while len(K) % 4:
            K.append(np.zeros_like(K[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(K[i:i + 4]) for i in range(0, len(K), 4)]), [1, 90])
        sys.exit()
    if sys.argv[1] == "katsomo":
        D = Path(sys.argv[2])
        D.mkdir(parents=True, exist_ok=True)
        for f in D.glob("*.jpg"):
            f.unlink()
        suuret, S = set(sys.argv[3:]) | {P[-1].otos, next(p.otos for p in reversed(P) if p.loppu - p.alku > .1)}, []
        for p in P:
            d = p.loppu - p.alku
            if d > .05:
                iso = p.alku - T0 < 34 or p.otos in suuret
                n = max(1, round(d / (1.7 if iso else 3.0)))
                S += [(p.alku + d * (i + .5) / n, iso) for i in range(n)]

        def yksi(q):
            t, iso = q
            k = (800, 400) if iso else (480, 240)
            x = cv2.resize(ruutu(pala(t), t), k, interpolation=cv2.INTER_AREA)
            for c, v in (((0, 0, 0), 3), ((255, 255, 255), 1)):
                cv2.putText(x, kello(t - T0)[:-1], (6, 17), 0, .5, c, v, cv2.LINE_AA)
            return x
        with ThreadPoolExecutor(6) as ex:
            R = list(ex.map(yksi, S))
        i = k = 0
        while i < len(S):
            iso = S[i][1]
            s, r = (2, 4) if iso else (4, 4)
            j = i
            while j < len(S) and S[j][1] == iso and j - i < s * r:
                j += 1
            a = R[i:j] + [np.zeros_like(R[i])] * (-(j - i) % s)
            k += 1
            cv2.imwrite(str(D / f"{k:02d}.jpg"), np.vstack([np.hstack(a[q:q + s]) for q in range(0, len(a), s)]), [1, 88])
            i = j
        print(len(S), "ruutua", k, "arkkia")
        sys.exit()
    if sys.argv[1] == "koko":
        sys.exit(kokoa_osissa(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3, T0, L.LOPPU, P))
    if sys.argv[1] == "puhelin":
        sys.exit(puhelimeen(sys.argv[2], sys.argv[3]))
    ulos, a, b = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, float(sys.argv[3]) if len(sys.argv) > 3 else L.LOPPU - T0
    n0, n1 = round(a * FPS), round(b * FPS)
    pieni = [] if not os.environ.get("PIENI") else ["-map", "0:v", "-vf", "scale=960:480:flags=area:out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", os.environ["PIENI"]]      # samalla pieni kopio puhelinversiota varten
    if os.environ.get("KOODEKKI") == "nvenc":                                                    # 4K: näytönohjain pakkaa; prosessorilla koko elokuva veisi yli tunnin
        pakkaus = ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", os.environ.get("CRF", "17"), "-b:v", "0", "-maxrate", "110M", "-bufsize", "220M", "-profile:v", "high", "-bf", "3", "-g", "48"]
    else:
        pakkaus = ["-c:v", "libx264", "-crf", os.environ.get("CRF", "21"), "-preset", os.environ.get("ESIASETUS", "veryfast")]
    hilj = max(0.0, -T0 - a)                                                                     # hiljaisuus ennen levyn alkua
    af = aanisuodin(hilj) if a + T0 <= 0 else "apad"
    aania = [] if os.environ.get("VAINKUVA") else ["-ss", f"{max(0.0, a + T0):.4f}", "-i", str(LV.aani())]
    koodi = [] if not aania else ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", os.environ.get("AANI", "192k"), "-af", af]
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *aania, "-t", f"{(n1 - n0) / FPS:.4f}",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", *pakkaus, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          *koodi, "-movflags", "+faststart", ulos, *pieni], stdin=subprocess.PIPE)

    def putkeen(x):
        m = memoryview(np.ascontiguousarray(x)).cast("B")
        for k in range(0, len(m), 1 << 20):
            q.stdin.write(m[k:k + (1 << 20)])
    eteen = 64 if W <= 1920 else 16
    with ThreadPoolExecutor(8) as ex:
        jono = []
        for f in range(n0, n1):
            t = f / FPS + 1e-4 + T0
            jono.append(ex.submit(ruutu, pala(t), t))
            if len(jono) >= eteen:
                putkeen(jono.pop(0).result())
        for x in jono:
            putkeen(x.result())
    q.stdin.close()
    if q.wait():
        sys.exit("ffmpeg kaatui")
    print("koottu", ulos, f"{(n1 - n0) / FPS:.2f} s")
