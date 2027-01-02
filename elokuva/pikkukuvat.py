"""YouTuben pikkukuvat valmiista 4K-elokuvasta (Niko 30.12.2026). Ei Blenderiä: ruutu, rajaus, filmimäinen valo, nimi kuten elokuvan alussa.
    python elokuva/ilman_blenderia.py    otoslista (kerran)
    python elokuva/pikkukuvat.py         runs/thumbnail_v2/1_koti.jpg, 2_aamu.jpg, 3_jaa.jpg
    LEVEYS=3840 python elokuva/pikkukuvat.py v8      version 8: runs/elokuva_v8/1_ilmoitus.jpg, 2_tuntematon.jpg, 3_koti.jpg
Opit raadista: 3D-kasvot näyttävät lastenanimaatiolta tai tekoälyltä, joten hän näkyy pienenä ja takaa. Hehkuva ikkuna, jäljet, aito rajaus ilman sileää kattoa.
Nimi on kuvassa ja tarina otsikossa, ei samaa kahdesti."""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "elokuva")
if sys.argv[1:] != ["v8"]:
    from shorts import ALKU, FILMI, T, otos

W, H, ULOS = 2560, 1440, "runs/thumbnail_v2"
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
LUMA = np.array([.2126, .7152, .0722], np.float32)


def ruutu(t, x0, y0, lev):
    """Musiikin hetki t, rajaus 16:9 vasemmasta yläkulmasta (x0, y0) leveydellä lev 4K-kuvan pisteinä."""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t + ALKU:.3f}", "-i", FILMI, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = Image.fromarray(np.frombuffer(b, np.uint8).reshape(1920, 3840, 3))
    return im.crop((x0, y0, x0 + lev, y0 + round(lev * 9 / 16))).resize((W, H), Image.LANCZOS)


def filmi(im, valo, gamma, sini, hehku, rae, kontrasti, reuna):
    """Hillitty sininen, lämmin valo vuotaa ympärilleen, huiput rullaavat, rae ja tummat reunat."""
    a = np.power(np.asarray(im, np.float32) / 255 * valo, gamma)
    Y = (a @ LUMA)[..., None]
    lam = np.clip((a[..., :1] - a[..., 2:3]) * 4 + .5, 0, 1)
    a = Y + (a - Y) * (sini + (1.12 - sini) * lam)
    k = np.clip(a - .62, 0, None) * lam
    a = a + sum(cv2.GaussianBlur(k, (0, 0), s) * w for s, w in ((10, .5), (34, .35), (90, .25))) * hehku * 2.2 * np.array([1.25, .9, .55], np.float32)
    a = np.where(a > .78, .78 + .22 * (1 - np.exp(-(a - .78) / .22)), a)
    a = .012 + (.4 + (a - .4) * kontrasti) * .988
    a *= (1 - reuna * np.clip(((xx / W - .5) ** 2 * 1.1 + (yy / H - .5) ** 2 * 1.3) * 2.2 - .2, 0, 1))[..., None]
    g = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) * 1.9
    a += (g * rae * (1 - np.abs(a @ LUMA - .45)) * .8)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).filter(ImageFilter.UnsharpMask(1.4, 35, 2))


def tumma(im, m, v):
    m = np.clip(m, 0, 1)
    return Image.fromarray(np.uint8(np.asarray(im, np.float32) * (1 - v * m * m * (3 - 2 * m))[..., None]))


def nimi(im, y, koko, harva, x=None, s="KULLERVO"):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", koko)
    f.set_variation_by_axes([330, 100])
    t = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(t)
    x = (W - sum(d.textlength(c, font=f) + harva for c in s) + harva) / 2 if x is None else x
    for c in s:
        d.text((x, y), c, font=f, fill=255)
        x += d.textlength(c, font=f) + harva
    a, m = np.asarray(im, np.float32), np.asarray(t, np.float32)[..., None] / 255
    v = np.clip(np.asarray(t.filter(ImageFilter.GaussianBlur(22)), np.float32)[..., None] / 255 * 1.6, 0, 1)
    a = a * (1 - v) + np.array([3, 6, 12], np.float32) * v
    return Image.fromarray(np.uint8(a * (1 - m) + np.array([244, 240, 230], np.float32) * m))


def koti():
    k = filmi(ruutu(otos("p06", True) - 1.07, 1130, 600, 2050), 1.42, .92, .70, .38, .026, 1.08, .34)
    return nimi(tumma(k, np.clip((yy - 747) / 480, 0, 1) * np.clip((xx - 1013) / 693, 0, 1), .52), 1016, 178, 44, 1260)


def aamu():
    return filmi(ruutu(otos("y21") + .34, 500, 40, 3200), 1.06, .95, 1.0, .22, .018, 1.12, .22)


def jaa():
    return nimi(tumma(filmi(ruutu(T("huippu_laskee") + 1.09, 0, 0, 3412), 1.12, .94, 1.05, .16, .018, 1.14, .25), 1 - yy / 440, .35), 64, 186, 58)


def versio8():
    """Version 8 pikkukuvat suoraan leikkauksesta (LEVEYS=3840): 1 hän ja hänen oma ilmoituksensa (kotiin.juliste, oma kuva), 2 ovikamera, 3 koti järven takana. Teksti on kuvassa itsessään, ei sen päällä."""
    import leikkaus as K
    import leikkaus_kuva as KU
    KU.KAMERA.update(ovi="", kuka="KULLERVO, 8", iso="UNKNOWN", pieni="TUNTEMATON", ei=("No match", "Ei sama henkilö"))
    P, _ = K.leikkauslista()

    def kohta(s, x0, y0, lev):
        t = s + P[0].alku
        im = Image.fromarray(K.ruutu(next(p for p in reversed(P) if t >= p.alku - 1e-6), t)[..., ::-1])
        return im.crop((x0, y0, x0 + lev, y0 + round(lev * 9 / 16))).resize((W, H), Image.LANCZOS)
    os.makedirs("runs/elokuva_v8", exist_ok=True)
    j = sorted(K.Path("build/elokuva/kotiin_juliste/juliste").glob("*.jpg"))
    if j:
        filmi(Image.open(j[0]).convert("RGB").resize((W, H), Image.LANCZOS), .95, 1.02, 1.03, .10, .016, 1.12, .46).save("runs/elokuva_v8/1_ilmoitus.jpg", quality=91, subsampling=0)
    filmi(kohta(630.6, 427, 0, 3413), .84, 1.02, 1.0, .10, .010, 1.12, .24).save("runs/elokuva_v8/2_tuntematon.jpg", quality=91, subsampling=0)
    filmi(kohta(30.3, 560, 230, 2600), 1.25, .92, 1.0, .36, .018, 1.10, .26).save("runs/elokuva_v8/3_koti.jpg", quality=91, subsampling=0)


if __name__ == "__main__" and sys.argv[1:] == ["v8"]:
    versio8()
elif __name__ == "__main__":
    os.makedirs(ULOS, exist_ok=True)
    for n, f in (("1_koti", koti), ("2_aamu", aamu), ("3_jaa", jaa)):
        f().save(f"{ULOS}/{n}.jpg", quality=91, subsampling=0)
        print(n)
