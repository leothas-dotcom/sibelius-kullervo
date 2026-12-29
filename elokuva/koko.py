"""koko.py ulos.mp4 [alku loppu]: koko elokuva yhdeksi videoksi siitä, mitä on valmiina. Ajat sekunteina musiikissa.
Jokaiselle hetkelle otetaan paras olemassa oleva kuva: valmis ruutu, sitten karkea ruutu, sitten pysäytyskuva (merkitään 'luonnos'). Mitään ei renderöidä, joten tämän voi ajaa milloin vain.
Lopullinen: CRF=17 ESIASETUS=medium AANI=320k koko.py ... Väri merkitään bt709:ksi, jotta se näkyy joka laitteessa samana kuin ruuduissa."""
import json
import os
import subprocess
import sys
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

import levytys as LV

sys.stdout.reconfigure(encoding="utf-8")
W = int(os.environ.get("LEVEYS", 1920))                                                    # LEVEYS=3840 KANSIO=4k: YouTube-versio 4K-ruuduista
E, H, FPS = Path("build/elokuva"), W // 2, 24                                               # koko elokuva samassa 2:1-kuvassa
# aikajana: jaksot järjestyksessä; jokaisella kansiot parhaasta huonoimpaan
JAKSOT = [("alku", ["alku7_filmi", "alku6_filmi"]), ("metsa", ["metsa3_filmi", "metsa2_filmi", "aalto2_filmi", "metsa2_luonnos_filmi", "aalto2b_filmi"]), ("harju", ["harju_filmi", "harju_luonnos_filmi"]),
          ("paluu", ["paluu_filmi", "paluu_luonnos_filmi"]), ("koti", ["koti_filmi", "koti_luonnos_filmi"])]
if LV.LEV != "kullervo1":                                                                      # uusi levytys: omat kansiot, vanhan elokuvan ruutuihin ei kosketa
    JAKSOT = [(j, [f"{LV.LEV}_{j}_filmi", f"{LV.LEV}_{j}_luonnos_filmi"]) for j, _ in JAKSOT]
KEHITA = os.environ.get("KEHITA") == "1"                                                       # filmikehitys vasta kokoamisessa: 4K:n kehitetyt välikuvat veisivät levyltä 45 Gt
if os.environ.get("KANSIO"):                                                                # vain tämän kierroksen ruudut, ei hiljaisia varakuvia pienemmästä koosta
    JAKSOT = [(j, [f"{LV.LEV}_{j}_{os.environ['KANSIO']}" + ("_filmi" if not KEHITA else "_soi" if j == "alku" else "")]) for j, _ in JAKSOT]
if os.environ.get("KARKEA"):                                                                # KARKEA=k2: vain tämän karkean kierroksen ruudut (alun valmiit otokset sellaisinaan)
    JAKSOT = [(j, [f"{q}_{j}_filmi" for q in os.environ["KARKEA"].split(",")] + (["alku6_filmi"] if j == "alku" else [])) for j, _ in JAKSOT]      # KARKEA=k3,k2: uusin kierros ensin, puuttuvat edellisestä
KARKEA = {f"{q}_{j}_filmi" for q in os.environ.get("KARKEA", "k2").split(",") for j in ("alku", "metsa", "harju", "paluu", "koti")} | {"aalto2b_filmi", "metsa2_luonnos_filmi", "harju_luonnos_filmi", "paluu_luonnos_filmi", "koti_luonnos_filmi"}
UUSITTU = {"aalto2_filmi": {"s01", "s02", "m01", "m02", "m06", "m09", "m09b", "m09c", "m14", "m16", "m16a", "m16b", "m17", "m20"}, "aalto2b_filmi": {"m16", "m14"}}     # vanhat ruudut, joita ei enää käytetä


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
    if n in UUSITTU.get(k, ()):
        return {}
    if k.startswith("kuvat"):
        return {int(f.stem.rsplit("_", 1)[1]) / 100: f for f in D.glob(f"osa*/{n}_*.jpg")}
    return {int(f.stem): f for f in (D / n).glob("[0-9]*.jpg")} if (D / n).exists() else {}


@lru_cache(None)
def kansio(n, m, ka):
    """Yksi otos tulee aina yhdestä kansiosta: ensimmäisestä, jossa se on kokonaan, muuten täydellisimmästä. Muuten kuva vaihtuisi kesken otoksen."""
    ka = [k for k in ka if ruudut(k, n)]
    osuus = [min(1.0, len(ruudut(k, n)) * (3 if k in KARKEA and k != "aalto2b_filmi" else 2 if k in KARKEA else 1) / max(m, 1)) for k in ka]
    for k, q in zip(ka, osuus):
        if q > .97:
            return k
    return ka[osuus.index(max(osuus))] if ka else None


def valitse(n, i, m, ka):
    """-> [(tiedosto, paino)], laji"""
    k = kansio(n, m, tuple(ka))
    if k is None:
        return [], "puuttuu"
    R = ruudut(k, n)
    for d in range(0, 4):                                                    # karkeassa videossa on vain joka kolmas ruutu
        for q in (i + d, i - d):                                              # joka toinen ruutu: näytetään seuraava eikä edellinen, jolloin isku osuu ruutuun ±42 ms eikä myöhästy 0-83 ms
            if q in R:
                return [(R[q], 1.0)], "karkea" if k in KARKEA else "valmis"
    e = min(R, key=lambda q: abs(q - i))
    return [(R[e], 1.0)], "vajaa"


def _kehita(x, f, vuoro=threading.Lock()):
    """Ruutu filmikehityksen läpi samoilla sävyillä kuin filmi.py; yksi kerrallaan, jotta näytönohjaimen muisti riittää. Laskettu väliruutu (valiruudut.py) saa saman rakeen kuin edellinen kuvattu: maalausjälki elää yhtä rauhallisesti kuin ennen."""
    import torch
    import filmi
    with vuoro:
        y = torch.from_numpy(x[..., ::-1].copy()).to(filmi.L).permute(2, 0, 1)[None].float() / 255
        y = filmi.kehita(y, filmi.ilmeet(f.parent.name, 0), [zlib.crc32(f"{f.parent.name}{int(f.stem) // 2 * 2:05d}".encode()) % 2 ** 31])[0]
        return (y.permute(1, 2, 0) * 255 + .5).to(torch.uint8).cpu().numpy()[..., ::-1]


@lru_cache(64 if W <= 1920 else 24)
def lue(f):
    x = cv2.imread(str(f))
    if KEHITA:
        x = _kehita(x, f)
    h, w = x.shape[:2]
    if h > w // 2:                                                           # 16:9 (alku ja kooda) rajataan samaan kuvasuhteeseen kuin muu elokuva
        x = x[(h - w // 2) // 2:(h + w // 2) // 2]
    k = W / w
    return x if k == 1 else cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def kuva(q):
    v, laji = q
    if not v:
        return np.zeros((H, W, 3), np.uint8)
    x = lue(v[0][0]) if len(v) == 1 else cv2.addWeighted(lue(v[0][0]), v[0][1], lue(v[1][0]), v[1][1], 0)
    if laji != "valmis" and os.environ.get("MERKIT", "1") == "1":                 # MERKIT=0: katseluversio ilman sanaa "karkea"
        x = x.copy()
        cv2.putText(x, laji, (W - 150, H - 22), cv2.FONT_HERSHEY_DUPLEX, .7, (150, 150, 150), 1, cv2.LINE_AA)
    return x


def aanen_kesto():
    """Video kestää äänen loppuun: viimeisen kuvan jälkeen on mustaa."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(LV.aani())], capture_output=True, text=True)
    return float(r.stdout)


if __name__ == "__main__":
    J = janat()
    ulos, t0, t1 = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else J[0][1], float(sys.argv[3]) if len(sys.argv) > 3 else aanen_kesto()
    if not LV.LEIMA.exists() or LV.LEIMA.read_text().strip() != LV.jalki():                                      # docs/palaute.md: Niko näkee vain tarkistetun version
        ulos = str(Path(ulos).with_name(Path(ulos).stem + "_TARKISTAMATTA" + Path(ulos).suffix)); print("TARKISTAMATTA: koodi on muuttunut viimeisen läpimenneen tarkistuksen jälkeen (elokuva/tarkistus.py)")
    import tarkistus
    pu, vi = tarkistus.lapimenot([(q[0], q[3]) for q in J], LV.jalki)
    if pu or vi:
        print(f"LÄPIMENOT: mittaamatta {len(pu)} otosta {' '.join(pu[:12])}; vikoja {len(vi)}: " + "; ".join(f"{q[0]} {q[1]} -> {q[2]} {q[3]} mm" for q in vi[:8]))
        if "TARKISTAMATTA" not in ulos:
            ulos = str(Path(ulos).with_name(Path(ulos).stem + "_TARKISTAMATTA" + Path(ulos).suffix))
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
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", f"{max(0, t0)}", "-t", f"{kesto}", "-i", str(LV.aani()), "-map", "0:v", "-map", "1:a",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", os.environ.get("CRF", "20"), "-preset", os.environ.get("ESIASETUS", "veryfast"), "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", os.environ.get("AANI", "256k"), "-af", (f"adelay={round(hilj * 48000)}S:all=1," if hilj else "") + f"afade=t=out:st={kesto - .35:.3f}:d=0.35", "-t", f"{kesto}", "-movflags", "+faststart", ulos], stdin=subprocess.PIPE)
    def putkeen(x):                                                              # megatavu kerrallaan: 22 Mt:n kirjoitus putkeen kaatui, kun keskusmuisti oli vähissä (28.12.2026)
        b = memoryview(np.ascontiguousarray(x)).cast("B")
        for k in range(0, len(b), 1 << 20):
            p.stdin.write(b[k:k + (1 << 20)])
    eteen = 48 if W <= 1920 else 20
    with ThreadPoolExecutor(8) as ex:                                        # luetaan etukäteen, mutta enintään 48 ruutua muistissa (4K: 20)
        jono = []
        for q in ty:
            jono.append(ex.submit(kuva, q))
            if len(jono) >= eteen:
                putkeen(jono.pop(0).result())
        for x in jono:
            putkeen(x.result())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg kaatui")
    print("koottu", ulos, f"{kesto:.2f} s")
