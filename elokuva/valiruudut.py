"""Väliruudut: kuvattu on joka toinen ruutu, ja puuttuva lasketaan valmiiden väliin valmiilla kirjastolla (RIFE v4.6, rife-ncnn-vulkan, MIT). Niko 30.12.2026: "smoothimpi", maalattu tyyli säilyy.
python elokuva/valiruudut.py otoskansio [otoskansio ...]  -> parittomat ruudut 00001.jpg, 00003.jpg ... samoihin kansioihin. Otos kerrallaan, ei koskaan leikkauksen yli. koko.py ottaa ne itsestään."""
import shutil
import subprocess
import sys
from pathlib import Path

import cv2

J = Path(__file__).resolve().parent.parent
OHJ = J / "build/elokuva/rife/ohjelma/rife-ncnn-vulkan-20221029-windows/rife-ncnn-vulkan.exe"


def otos(k):
    k = Path(k)
    F = {int(f.stem): f for f in k.glob("[0-9]*.jpg") if f.stem.isdigit() and int(f.stem) % 2 == 0}
    ika = max(f.stat().st_mtime for f in F.values())
    parit = [i for i in sorted(F) if i + 2 in F and not ((g := k / f"{i + 1:05d}.jpg").exists() and g.stat().st_mtime >= ika)]
    if not parit:
        return 0
    T = J / "build/elokuva/rife/tyo" / f"{k.parent.name}_{k.name}"
    shutil.rmtree(T, ignore_errors=True)
    n = 0
    a = 0
    while a < len(parit):                                                   # enintään 40 ruudun palat: väliaikaiset png:t vievät 9 Mt ruudulta
        b = a + 1
        while b < len(parit) and parit[b] == parit[b - 1] + 2 and b - a < 40:
            b += 1
        q = parit[a:b] + [parit[b - 1] + 2]
        (T / "s").mkdir(parents=True), (T / "u").mkdir()
        for j, i in enumerate(q):
            shutil.copy(F[i], T / "s" / f"{j + 1:05d}.jpg")
        r = subprocess.run([str(OHJ), "-i", str(T / "s"), "-o", str(T / "u"), "-m", "rife-v4.6", "-f", "%05d.png", *(["-u"] if cv2.imread(str(F[q[0]])).shape[1] > 2000 else [])], cwd=OHJ.parent, capture_output=True, text=True)
        for j, i in enumerate(q[:-1]):                                      # tuloste 2j+1 = kuvattu ruutu j, 2j+2 = laskettu
            x = cv2.imread(str(T / "u" / f"{2 * j + 2:05d}.png"))
            if x is None:
                raise SystemExit(f"RIFE: ruutu puuttuu {k} {i + 1}\n{r.stderr[-600:]}")
            cv2.imwrite(str(k / f"{i + 1:05d}.jpg"), x, [cv2.IMWRITE_JPEG_QUALITY, 96])
            n += 1
        shutil.rmtree(T)
        a = b
    return n


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(Path(k).name, otos(k), "väliruutua", flush=True)
