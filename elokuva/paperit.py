"""Katoamisilmoitukset (versio 8, "Tule kotiin"): vanha, jonka hän löytää alussa, ja uusi, joka on lopussa samassa seinässä. Sama pohja, sama paikka joka sanalla: vain kuva, ikä ja viimeinen rivi vaihtuvat.
paperit.py vanha pojan_kuva.jpg   |   paperit.py uusi ovikameran_kuva.jpg      -> models/paperit/vanha.png, uusi.png (vaaka-A4, 300 dpi)
Kalevalan tuntomerkit (runo 31): "sinisukka äijön lapsi, hivus keltainen korea". Kylä on Äijölä, ja isä on Kalervo."""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

JUURI = Path(__file__).resolve().parent.parent
D = JUURI / "models" / "paperit"
W, H = 3508, 2480
F = "C:/Windows/Fonts/"
_r = np.random.default_rng(8)


def kohina(koko, n=4, siemen=0, w=W, h=H):
    """Pehmeä kohina 0..1 paperin kokoisena; koko = suurimman laikun koko pisteinä."""
    r, ulos, a, s = np.random.default_rng(siemen), 0, 1.0, 0
    for k in range(n):
        q = max(2, koko / 2 ** k)
        ulos = ulos + a * cv2.resize(r.random((int(h / q) + 3, int(w / q) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        s, a = s + a, a * .5
    return np.clip(ulos / s, 0, 1)


def valokuva(f, w, h, rajaus=None):
    x = Image.open(f).convert("RGB") if not isinstance(f, Image.Image) else f
    if rajaus:
        x = x.crop(tuple(int(q * x.size[i % 2]) for i, q in enumerate(rajaus)))
    k = max(w / x.width, h / x.height)
    x = x.resize((round(x.width * k), round(x.height * k)), Image.LANCZOS)
    a, b = (x.width - w) // 2, (x.height - h) // 2
    return x.crop((a, b, a + w, b + h))


def keltainen_tukka(x, kohta=(.503, .583), sade=(.036, .050)):
    """Kirkas ilta-aurinko vei pojan tukasta värin: vaalea, väritön kohta pään ympärillä saa keltaisen sävyn."""
    a = np.asarray(x).astype(np.float32) / 255
    h, w = a.shape[:2]
    v, u = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.hypot((u / w - kohta[0]) / sade[0], (v / h - kohta[1]) / sade[1])
    m = np.clip((1.15 - e) / .3, 0, 1)
    kasvot = np.clip(1.15 - np.hypot((u / w - .506) / .016, (v / h - .605) / .026), 0, .15) / .15
    ero = a[..., 0] - a[..., 2]
    m = m * np.clip((a.mean(2) - .30) / .25, 0, 1) * np.clip((.55 - np.abs(ero)) / .2, 0, 1) * (1 - kasvot)
    m = cv2.GaussianBlur(m, (0, 0), w / 900)[..., None]
    k = a * np.array([.97, .80, .42], np.float32)
    return Image.fromarray((np.clip(a * (1 - m) + k * m, 0, 1) * 255).astype(np.uint8))


def teksti(d, p, s, font, koko, vari, tiheys=0):
    f = ImageFont.truetype(F + font, koko)
    if not tiheys:
        d.text(p, s, font=f, fill=vari)
        return d.textlength(s, font=f)
    x = p[0]
    for c in s:
        d.text((x, p[1]), c, font=f, fill=vari)
        x += d.textlength(c, font=f) + tiheys
    return x - p[0]


def sovita(d, s, font, leveys, tiheys=0):
    """Kirjasimen koko, jolla teksti täyttää leveyden."""
    a = 100
    f = ImageFont.truetype(F + font, a)
    return int(a * (leveys - tiheys * (len(s) - 1)) / d.textlength(s, font=f))


KUVA = (1560, 1130)                                                                            # valokuvan koko
YLA = .70                                                                                       # näin suuri osa paperista näkyy, ennen kuin TULE KOTIIN paljastuu


def leve(d, s, y, h, vari, font="ariblk.ttf", m=150, vali=0):
    """Yksi sana koko paperin levyisenä, kirjainten korkeus täsmälleen h."""
    f = ImageFont.truetype(F + font, 400)
    b = d.textbbox((0, 0), s, font=f)
    x = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0)
    ImageDraw.Draw(x).text((4 - b[0], 4 - b[1]), s, font=f, fill=255)
    return x.resize((W - 2 * m, h), Image.LANCZOS), (m, y), vari


def pohja(kuva, ika, kertoo, tule, paikka, otsikot=("KADONNUT", "MISSING", "TULE KOTIIN"), puna=(176, 24, 20), musta=(26, 24, 24), valk=(250, 249, 245), harmaa=(86, 82, 78)):
    """Puhdas painettu ilmoitus: ylhäällä KADONNUT, keskellä kuva ja kuka, alhaalla TULE KOTIIN koko leveydeltä. Sama asia pienemmällä englanniksi, niin kuin oikeissa ilmoituksissa: elokuvaan ei tule tekstityksiä.
    ika, tule = (suomi, englanti), kertoo = [(suomi, englanti), ...]"""
    x = Image.new("RGB", (W, H), valk)
    d = ImageDraw.Draw(x)
    d.rectangle((90, 90, W - 90, 590), fill=puna)
    for s, y, h, v, m in ((otsikot[0], 138, 262, valk, 190), (otsikot[1], 452, 92, valk, 1180), (otsikot[2], 1822, 232, puna, 95)):
        k, p, v = leve(d, s, y, h, v, m=m)
        x.paste(Image.new("RGB", k.size, v), p, k)
    y0 = 650
    x.paste(kuva.resize(KUVA, Image.LANCZOS), (90, y0))
    d.rectangle((90, y0, 90 + KUVA[0], y0 + KUVA[1]), outline=musta, width=6)
    vx = 90 + KUVA[0] + 120
    vl = W - 95 - vx
    teksti(d, (vx, y0 - 60), "KULLERVO", "ariblk.ttf", sovita(d, "KULLERVO", "ariblk.ttf", vl), musta)
    teksti(d, (vx, y0 + 262), ika[0], "arialbd.ttf", 270, musta)
    teksti(d, (vx + 8, y0 + 548), ika[1], "arial.ttf", 122, harmaa)
    k = min(128, *(sovita(d, q, "arial.ttf", vl) for r in kertoo for q in r))
    for i, (a, b) in enumerate(kertoo):
        teksti(d, (vx, y0 + 738 + 212 * i), a, "arialbd.ttf", min(k, sovita(d, a, "arialbd.ttf", vl)), (44, 42, 40))
        teksti(d, (vx, y0 + 738 + 212 * i + 98), b, "arial.ttf", int(k * .92), harmaa)
    for r, y, k, v in ((tule[0], 2072, 142, musta), (tule[1], 2224, 112, harmaa), (paikka, 2352, 84, musta)):
        k = min(k, sovita(d, r, "arialbd.ttf", W - 560))                                          # alanurkissa ovat nastat
        d.text((W / 2, y), r, font=ImageFont.truetype(F + "arialbd.ttf", k), fill=v, anchor="ma")
    return x


def vanhenna(x):
    """Kaksitoista vuotta seinässä: kellastunut paperi, haalistunut muste, taitokset, vesirajat, tummat reunat."""
    a = np.asarray(x).astype(np.float32) / 255
    y = a.mean(2, keepdims=True)
    a = y + (a - y) * .84                                                                       # aurinko on haalistanut värit
    a = .13 + .87 * a                                                                           # ja musteen
    la = kohina(900, 5, 3)[..., None]
    pap = np.array([.97, .90, .735], np.float32) * (1 - .16 * la)
    a = a * pap * 1.04
    YY, XX = np.meshgrid(np.linspace(-1, 1, H), np.linspace(-1, 1, W), indexing="ij")
    re = np.clip((np.maximum(np.abs(XX) ** 9, np.abs(YY) ** 7) * .9 + (kohina(420, 4, 5) - .5) * .5), 0, 1)[..., None]
    a = a * (1 - .55 * re) + np.array([.30, .17, .06]) * .18 * re
    ve = kohina(760, 3, 9)                                                                        # vesirajat: laikkujen ruskeat reunat
    raja = np.exp(-((ve - .60) / .012) ** 2)[..., None]
    a = a * (1 - .075 * raja * np.array([.5, .9, 1.4])) * (1 - .045 * np.clip((ve - .60) / .02, 0, 1)[..., None] * np.array([.4, .8, 1.2]))
    for (v, k) in ((W * .5 + 14, 0), (H * .5 - 20, 1)):                                            # taitokset
        q = np.arange(W if k == 0 else H) - v
        vii = np.exp(-(q / 5.0) ** 2)
        var = np.exp(-((q - 14) / 16.0) ** 2)
        kul = (kohina(60, 3, 21 + k) > .40).astype(np.float32)
        f = lambda z: (z[None, :] if k == 0 else z[:, None]) * np.ones((H, W))
        a = a * (1 - .16 * f(var)[..., None]) + (.16 * f(vii) * kul)[..., None] * np.array([1, .92, .76])
    pi = (kohina(17, 2, 31) > .935).astype(np.float32)                                            # homepisteet
    a = a * (1 - .22 * cv2.GaussianBlur(pi, (0, 0), 2)[..., None] * np.array([.6, 1, 1.2]))
    a = a + (_r.random((H, W, 1)) - .5) * .035
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def tuore(x):
    a = np.asarray(x).astype(np.float32) / 255
    a = a * (1 - .035 * kohina(700, 4, 2)[..., None]) + (_r.random((H, W, 1)) - .5) * .012
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    laji, f = sys.argv[1], sys.argv[2]
    D.mkdir(parents=True, exist_ok=True)
    tuntomerkit = ("Keltainen tukka, siniset sukat.", "Yellow hair, blue socks.")
    if laji == "vanha":
        x = vanhenna(pohja(valokuva(keltainen_tukka(Image.open(f).convert("RGB")), *KUVA), ("8 vuotta", "8 years old"), [("Lähti peuran perään metsään.", "Followed a deer into the forest."), tuntomerkit],
                           ("Isä ja äiti odottavat.", "COME HOME. Mother and father are waiting."), "Kalervo, Äijölä, bussi 7"))
    elif laji == "vanha_en":                                                                   # vain pikkukuvaan: englanti isona
        x = vanhenna(pohja(valokuva(keltainen_tukka(Image.open(f).convert("RGB")), *KUVA), ("8 years old", "8 vuotta"), [("Followed a deer into the forest.", "Lähti peuran perään metsään."), tuntomerkit[::-1]],
                           ("Mother and father are waiting.", "TULE KOTIIN. Isä ja äiti odottavat."), "Kalervo, Äijölä, bus 7", otsikot=("MISSING", "KADONNUT", "COME HOME")))
    else:
        x = tuore(pohja(valokuva(f, *KUVA), ("20 vuotta", "20 years old"), [("Kävi ovellamme.", "Came to our door."), tuntomerkit],
                        ("Löysimme avaimesi. Emme tunteneet sinua.", "COME HOME. We found your key. We did not recognise you."), "Isä ja äiti, Äijölä, bussi 7"))
    x.save(D / f"{laji}.png")
    x.resize((W // 3, H // 3), Image.LANCZOS).save(JUURI / "build" / "v8" / "koe" / f"paperi_{laji}.jpg", quality=92)
    print("tehty", D / f"{laji}.png")
