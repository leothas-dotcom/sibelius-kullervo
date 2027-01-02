"""Kuvan päälle tulevat asiat uudessa leikkauksessa (leikkaus.py): alkutekstit, nimi, ovikameran kuva, huuruun piirretty talo. Kaikki samassa ohuessa kirjasimessa kuin vanha nimiruutu. Kuvat ovat BGR uint8, leveys mikä tahansa."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

F = "C:/Windows/Fonts/"
LUMI = (255, 246, 230)                                                                          # tekstin väri RGB: lämmin valkoinen


@lru_cache(None)
def fontti(nimi, koko):
    return ImageFont.truetype(F + nimi, koko)


def s01(x, a, b):
    u = float(np.clip((x - a) / (b - a), 0, 1))
    return u * u * (3 - 2 * u)


@lru_cache(64)
def tekstikuva(W, H, rivit, varjo=.55):
    """(peite, varjo) 0..1. rivit: ((teksti, kirjasin, koko / H, y / H, harvennus[, x / W, tasaus]), ...), y = rivin keskikohta; tasaus "v" = alkaa x:stä, "o" = päättyy x:ään, muuten keskitetty."""
    x = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(x)
    for s, nimi, koko, y, vali, *muu in rivit:
        f = fontti(nimi, max(8, int(koko * H)))
        va = vali * koko * H
        L = sum(d.textlength(c, font=f) + va for c in s) - va
        px = (W - L) / 2 if not muu else muu[0] * W - (L if muu[1] == "o" else 0)
        for c in s:
            d.text((px, y * H), c, font=f, fill=255, anchor="lm")
            px += d.textlength(c, font=f) + va
    a = np.asarray(x, np.float32) / 255
    v = cv2.GaussianBlur(a, (0, 0), H * .012) * 1.5 + cv2.GaussianBlur(a, (0, 0), H * .035) * (1.6 if varjo <= 1 else 3.2)
    return a[..., None], np.clip(v * varjo, 0, .72 if varjo <= 1 else .90)[..., None]


def tekstit(x, rivit, voima, varjo=.55):
    """Kirkas ohut teksti, jonka takana kuva tummenee pehmeästi: luettava myös puhelimessa."""
    if voima <= 0:
        return x
    H, W = x.shape[:2]
    a, v = tekstikuva(W, H, rivit, varjo)
    y = x.astype(np.float32) * (1 - v * voima)
    y = y * (1 - a * voima) + np.array(LUMI[::-1], np.float32) * a * voima
    return np.clip(y, 0, 255).astype(np.uint8)


def lause(suomi, englanti, y=.80):
    """Alun lause: suomi isona, englanti sen alla."""
    return ((suomi, "segoeui.ttf", .072, y, .008), (englanti, "segoeui.ttf", .052, y + .090, .008))


def kaksi_rivia(s1, s2, e1, e2, y=.60):
    """Pidempi lause kahdella rivillä: suomi isona, englanti sen alla."""
    return ((s1, "segoeui.ttf", .070, y, .006), (s2, "segoeui.ttf", .070, y + .092, .006), (e1, "segoeui.ttf", .050, y + .200, .008), (e2, "segoeui.ttf", .050, y + .268, .008))


def nimet(iso, pieni, x, tasaus, y=.27, yla=None, koko=.056, vali=.20):
    """Alkutekstit pyöräilyn päällä: nimi harvennettuna, sen alla pieni rivi; x ja tasaus sen mukaan, kummalla puolella kuvaa on tyhjää."""
    r = [(iso, "segoeui.ttf", koko, y, vali, x, tasaus), (pieni, "segoeui.ttf", .042, y + .078, .05, x, tasaus)]
    return tuple(([(yla, "segoeui.ttf", .036, y - .068, .05, x, tasaus)] if yla else []) + r)


NIMI = (("KULLERVO", "segoeuil.ttf", .150, .150, .52), ("Jean Sibelius, op. 7   ·   I Johdanto", "segoeuil.ttf", .042, .268, .12))


# ---------- ovikamera ----------

_kartat = {}


def _linssi(W, H, k=.20, zoom=1.0, keski=(.5, .5)):
    """Ovikameran laajakulma: reunat kaartuvat."""
    q = (W, H, k, round(zoom, 4), keski)
    if q not in _kartat:
        _kartat.clear()
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = (x / W - .5) * 2, (y / H - .5) * 2 * H / W
        r2 = u * u + v * v
        m = (1 + k * r2) / (1 + k * .55) / zoom
        _kartat[q] = ((u * m / 2 + keski[0]) * W).astype(np.float32), ((v * m * W / H / 2 + keski[1]) * H).astype(np.float32)
    return _kartat[q]


def kamerakuva(x, zoom=1.0, keski=(.5, .5), siemen=0):
    """Halvan ovikameran kuva: laajakulma, vähän värejä, matala tarkkuus, juovat, kohina."""
    H, W = x.shape[:2]
    mx, my = _linssi(W, H, zoom=zoom, keski=keski)
    y = cv2.remap(x, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    p = cv2.resize(y, (1120, 560), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    h = p @ np.array([.114, .587, .299], np.float32)
    p = h[..., None] + (p - h[..., None]) * .30
    p = np.clip(p * 1.45, 0, 1) ** .80 * np.array([1.00, .99, .90], np.float32)
    r = np.random.default_rng(siemen)
    p = p + r.normal(0, .020, (560, 1120, 1)).astype(np.float32)
    p[::3] *= .93
    p = np.clip(p - .25 * (cv2.GaussianBlur(p, (0, 0), 2.2) - p), 0, 1)
    y = cv2.resize((p * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    v, u = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    vin = 1 - .55 * np.clip((u ** 2 * .9 + v ** 2 * .75) ** 1.6, 0, 1)
    return np.clip(y * vin[..., None], 0, 255).astype(np.uint8)


PUNA, VALK = (255, 74, 58), (236, 242, 244)


KAMERA = dict(ovi="ULKO-OVI", kuka="KULLERVO, 8 v.", iso="TUNTEMATON", pieni="UNKNOWN", ei=("Ei sama henkilö", "No match"))      # pikkukuvaan englanti isona: pikkukuvat.py


def ovikamera(x, aika, poika, kasvot, vaihe, kello="18.42.07", siemen=0):
    """x = valmis ruutu (p09c). kasvot = (x, y, leveys) osuuksina ovikameran kuvassa. vaihe: 0 = vain kuva, 0..1 kehys löytää kasvot, 1..2 vertaa pojan valokuvaan, 2.. = TUNTEMATON."""
    H, W = x.shape[:2]
    y = kamerakuva(x, siemen=siemen)
    im = Image.fromarray(y[..., ::-1]).convert("RGBA")
    yl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(yl)
    f = lambda n, k: fontti(n, int(k * H))
    d.text((.035 * W, .060 * H), KAMERA["ovi"], font=f("segoeuib.ttf", .042), fill=(*VALK, 235), anchor="lm")
    d.text((.035 * W, .112 * H), kello, font=f("segoeui.ttf", .042), fill=(*VALK, 215), anchor="lm")
    if int(aika * 2) % 2 == 0:
        d.ellipse((.965 * W - .012 * H, .060 * H - .012 * H, .965 * W + .012 * H, .060 * H + .012 * H), fill=(*PUNA, 255))
    vali = s01(vaihe, .0, .6)
    tulos = vaihe >= 2
    va = PUNA if tulos else VALK
    if vaihe > 0:
        kx, ky, kw = kasvot
        le = kw * (1.9 - .9 * vali)
        a, b, c, e = (kx - le / 2) * W, ky * H - le * W * .62, (kx + le / 2) * W, ky * H + le * W * .62
        pi, pa = .030 * W, max(2, int(.0055 * H))
        for px, py, sx, sy in ((a, b, 1, 1), (c, b, -1, 1), (a, e, 1, -1), (c, e, -1, -1)):
            d.line((px, py, px + sx * pi, py), fill=(*va, 255), width=pa)
            d.line((px, py, px, py + sy * pi), fill=(*va, 255), width=pa)
        if vaihe >= 1:
            o_ = s01(vaihe, 1.0, 1.25)
            pw, ph = int(.215 * W), int(.215 * W * 1130 / 1560)
            qx, qy = int(.755 * W), int(.20 * H)
            d.rectangle((qx - .012 * W, qy - .012 * W, qx + pw + .012 * W, qy + ph + (.195 if tulos else .085) * H), fill=(6, 9, 14, int(165 * o_)))      # tumma pohja: teksti ei huku kuistin tolppaan
            pk = poika.resize((pw, ph), Image.LANCZOS).convert("RGBA")
            pk.putalpha(int(255 * o_))
            yl.paste(pk, (qx, qy))
            d.rectangle((qx, qy, qx + pw, qy + ph), outline=(*va, int(255 * o_)), width=pa)
            d.text((qx, qy + ph + .040 * H), KAMERA["kuka"], font=f("segoeuib.ttf", .050), fill=(*VALK, int(245 * o_)), anchor="lm")
            d.line((c, ky * H, qx, qy + ph / 2), fill=(*va, int(190 * o_)), width=max(1, pa // 2))
        if tulos:
            te = f("segoeuib.ttf", .115)
            tl = d.textlength(KAMERA["iso"], font=te)
            bx, by = W / 2 - tl / 2, .845 * H
            d.rectangle((bx - .030 * W, by - .080 * H, bx + tl + .030 * W, by + .118 * H), fill=(196, 30, 22, 235))
            d.text((W / 2, by - .008 * H), KAMERA["iso"], font=te, fill=(255, 250, 244, 255), anchor="mm")
            d.text((W / 2, by + .078 * H), KAMERA["pieni"], font=f("segoeuib.ttf", .052), fill=(255, 250, 244, 235), anchor="mm")
            d.text((qx, qy + ph + .100 * H), KAMERA["ei"][0], font=f("segoeui.ttf", .046), fill=(*PUNA, 255), anchor="lm")
            d.text((qx, qy + ph + .152 * H), KAMERA["ei"][1], font=f("segoeui.ttf", .040), fill=(*PUNA, 235), anchor="lm")
    return np.asarray(Image.alpha_composite(im, yl).convert("RGB"))[..., ::-1].copy()


# ---------- kodin valo järven takana ----------

@lru_cache(None)
def _valot():
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parent.parent / "annotations" / "kodinvalo.json"
    return json.load(open(f)) if f.exists() else {}


def kodinvalo(x, otos, ruutu, voima=1.0, koko=1.0, rajaus=None, juova=1.0):
    """Ikkunan valo kohtaan, jonka kodinvalo.py on laskenut: pieni lämmin piste, pehmeä hehku ja juova veteen tai jäähän sen alla (kartalla juova=0)."""
    V = _valot().get(otos)
    if not V or voima <= .01:
        return x
    a = np.array(V, float)
    u, v, n = (float(np.interp(ruutu, a[:, 0], a[:, k])) for k in (1, 2, 3))
    n *= voima
    if rajaus:
        u, v, koko = (u - rajaus[0]) / rajaus[2], (v - rajaus[1]) / rajaus[2], koko / rajaus[2] ** .5
    H, W = x.shape[:2]
    if n < .02 or not (-.02 < u < 1.02 and -.02 < v < 1.02):
        return x
    r = H * .0042 * koko
    R = int(r * 26)
    cx, cy = u * W, v * H
    x0, x1, y0, y1 = max(0, int(cx) - R), min(W, int(cx) + R), max(0, int(cy) - R), min(H, int(cy) + R)
    if x1 <= x0 or y1 <= y0:
        return x
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot(xx - cx, yy - cy)
    g = 1.25 * np.exp(-(d / r) ** 2) + .30 * np.exp(-(d / (3.2 * r)) ** 1.5) + (.09 if juova else .035) * np.exp(-d / ((7 if juova else 4) * r))
    al = yy - cy - 1.6 * r
    g += .38 * juova * np.exp(-((xx - cx) / (1.1 * r)) ** 2) * np.clip(al / r, 0, 1) * np.exp(-np.clip(al, 0, None) / (9 * r)) * (.65 + .35 * np.sin(al / r * 1.9))
    g *= np.clip(1 - (d / R) ** 2, 0, 1)
    y = x.copy()
    q = (y[y0:y1, x0:x1].astype(np.float32) / 255) ** 2.2 + g[..., None] * np.array([.16, .52, 1.0], np.float32) * n
    y[y0:y1, x0:x1] = (np.clip(q, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    return y


def rivi_esiin(x, y0, y1, muu=.30, reuna=.07):
    """Vain rivit y0–y1 (osuuksina) jäävät valoon: katse menee siihen, minkä hän muistaa."""
    H, W = x.shape[:2]
    y = np.arange(H, dtype=np.float32) / H
    m = muu + (1 - muu) * np.clip((y - y0) / reuna + 1, 0, 1) * np.clip((y1 - y) / reuna + 1, 0, 1)
    return (((x.astype(np.float32) / 255) ** 2.2 * m[:, None, None]) ** (1 / 2.2) * 255 + .5).astype(np.uint8)


def palkki(x, s, y, voima):
    """Englanninkielinen käännös tummalla pohjalla: luettava myös vaalean paperin päällä ja puhelimessa."""
    if voima <= .01:
        return x
    H, W = x.shape[:2]
    f = fontti("segoeui.ttf", int(.056 * H))
    im = Image.fromarray(x[..., ::-1]).convert("RGBA")
    yl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(yl)
    L = d.textlength(s, font=f)
    d.rounded_rectangle((W / 2 - L / 2 - .03 * H, y * H - .046 * H, W / 2 + L / 2 + .03 * H, y * H + .046 * H), radius=int(.014 * H), fill=(8, 10, 14, int(190 * voima)))
    d.text((W / 2, y * H), s, font=f, fill=(*LUMI, int(255 * voima)), anchor="mm")
    return np.asarray(Image.alpha_composite(im, yl).convert("RGB"))[..., ::-1].copy()
