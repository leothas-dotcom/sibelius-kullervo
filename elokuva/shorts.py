"""Kullervon Shortsit (Niko 30.12.2026): pystykuva 1080x1920 suoraan elokuvan 4K-kuvasta, 24 ruutua/s.
Ajat tulevat nimistä (annotations/, elokuvan otoslista), ei lukuina. Musiikki soi leikkaamatta tai pätkittäin ('jaksot'), ja kuva leikataan sen iskuihin.

    python elokuva/ilman_blenderia.py                    otoslista build/shorts/otokset.json (kerran)
    python elokuva/shorts.py arkki tuuba [poro ...]      koekuvat build/shorts/ark/
    python elokuva/shorts.py tee tuuba [poro ...]        valmis video runs/shorts_v2/ (noin 1 min)
Ruudun turva-alueet puhelimessa: teksti y 230-1450, alhaalla enintään 870 pistettä leveä (oikeassa reunassa ovat YouTuben napit)."""
import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "elokuva")
import levytys as LV

W, H, FPS = 1080, 1920, 24
FILMI, ALKU = "runs/elokuva_v7/Kullervo_4K.mp4", .75                                  # videon aika = musiikin aika + .75
VANHA, ULOS, TYO = Path("build/shorts/vanha/patkat"), Path("runs/shorts_v2"), Path("build/shorts")
A, I_, O = LV.data("ajat"), LV.data("iskut"), json.load(open(TYO / "otokset.json"))
VALKO, KELTA = (255, 252, 244), (255, 214, 64)


def T(n, loppu=False):
    return float(A["ajat"][n]["loppu" if loppu else "t"])


def tahti(x):
    k = f"{x:g}"
    return float(I_["puolitahdit"][k])


def otos(n, loppu=False):
    return O[n][1 if loppu else 0]


def S_(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


# ---------- kuvan lähteet ----------

def _putki(tied, ruutu, n, x0, w, lev, kor):
    """n peräkkäistä ruutua alkaen numerosta ruutu, sarakkeet x0..x0+w."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(ruutu - .5, 0) / FPS:.5f}", "-i", str(tied), "-frames:v", str(n), "-vf", f"crop={w}:{kor}:{x0}:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE, bufsize=10 ** 8)
    for _ in range(n):
        b = p.stdout.read(w * kor * 3)
        if len(b) < w * kor * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(kor, w, 3)
    p.stdout.close()
    p.wait()


class Kuva:
    """Yksi leikkaus: alkaa musiikin hetkestä t. x = ikkunan keskikohta (alku, loppu) osuutena kuvan leveydestä. lahde: None = elokuva; nimi = vanhan version pätkä.
    kohta = lähteen aika leikkauksen alussa (None = sama hetki kuin musiikissa, eli elokuvan oma synkroni)."""
    def __init__(self, t, x=(.5, .5), lahde=None, kohta=None, liuku=None, paalle=None):
        self.t, self.x, self.lahde, self.kohta, self.liuku, self.paalle = t, x if isinstance(x, tuple) else (x, x), lahde, kohta, liuku, paalle

    def ruudut(self, n, askel=1):
        """n ruutua (numero, kuva 1080x1920)."""
        lev, kor = (3840, 1920) if self.lahde is None else (3414, 1920)
        t0 = self.t if self.kohta is None else self.kohta
        r0 = round((t0 + ALKU) * FPS) if self.lahde is None else round(t0 * FPS)
        a, b = sorted(q * lev - W / 2 for q in self.x)
        a0, b0 = int(np.clip(math.floor(a), 0, lev - W)), int(np.clip(math.ceil(b), 0, lev - W)) + W
        a0 -= a0 % 2
        w = min(b0 - a0 + 2 - (b0 - a0) % 2, lev - a0)
        w -= w % 2
        T0, T1 = self.liuku or (0, n / FPS)
        for k, x in enumerate(_putki(FILMI if self.lahde is None else VANHA / f"{self.lahde}.mp4", r0, n, a0, w, lev, kor)):
            u = float(S_(k / FPS, T0, T1)) if self.x[0] != self.x[1] else 0
            s = float(np.clip((self.x[0] + (self.x[1] - self.x[0]) * u) * lev - W / 2, 0, lev - W)) - a0
            if abs(s - round(s)) < .02:
                y = x[:, int(round(s)):int(round(s)) + W].copy()
            else:
                y = cv2.warpAffine(x, np.float32([[1, 0, -s], [0, 1, 0]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if self.paalle:
                y = self.paalle(y, t0 + k / FPS, s + a0)
            yield y


# ---------- tekstit ----------

@lru_cache(None)
def kirjasin(s, v="Bold SemiCondensed"):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s)
    f.set_variation_by_name(v)
    return f


@lru_cache(None)
def tekstikuva(rivit, y, koko):
    """RGBA-kuva: rivit keskitettynä kohdan y ympärille. Rivin alku '*' = keltainen, '-' = pieni. Pehmeä tumma varjo erottaa tekstin kuvasta."""
    osat, k = [], 0
    for r in rivit:
        v, s = (KELTA if r[0] == "*" else VALKO), koko
        if r[0] == "-":
            s = 60
        if r[0] == "+":
            s = 176
        if r[:2] == "*+":
            s = 198
        if r[:2] == "*#":
            s = 132
        f = kirjasin(s)
        osat.append((r.lstrip("*-+#"), v, f, s, k))
        k += int(s * 1.14)
    m, c = Image.new("L", (W, H), 0), Image.new("RGB", (W, H), (0, 0, 0))
    dm, dc = ImageDraw.Draw(m), ImageDraw.Draw(c)
    for t, v, f, s, dy in osat:
        w = dm.textlength(t, font=f)
        assert w <= W - 110, f"rivi liian leveä ({w:.0f}): {t}"
        q = ((W - w) / 2, y - k / 2 + dy)
        dm.text(q, t, font=f, fill=255)
        dc.text(q, t, font=f, fill=v, stroke_width=2, stroke_fill=v)
    va = np.maximum(np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32) * 1.7, np.asarray(m.filter(ImageFilter.GaussianBlur(26)), np.float32) * 1.9)
    return np.asarray(m, np.float32)[..., None] / 255, np.asarray(c, np.float32)[..., ::-1].copy(), np.clip(va / 255, 0, 1)[..., None]


class Teksti:
    def __init__(self, a, b, rivit, y=430, koko=100, nousu=.16):
        self.a, self.b, self.rivit, self.y, self.koko, self.nousu = a, b, tuple(rivit.split("\n")), y, koko, nousu

    def paalle(self, x, t):
        p = float(S_(t, self.a, self.a + self.nousu) * (1 - S_(t, self.b - .16, self.b))) if self.nousu else float(self.a <= t < self.b)
        if p <= 0:
            return x
        m, c, v = tekstikuva(self.rivit, self.y, self.koko)
        x = x * (1 - .62 * v * p)
        return x * (1 - m * p) + c * m * p


# ---------- ääni ----------

def aani(jaksot, loppuhaive):
    """Jaksot peräkkäin levyn omasta tiedostosta. Jakso = (alku, loppu, vahvistus dB, alkuhäive s, loppuhäive s). Vain tasainen vahvistus, ei puristusta."""
    out = []
    for a, b, db, h0, h1 in jaksot:
        n = round((b - a) * FPS) * 2000                                               # 48000 / 24: jakso on täysiä ruutuja
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(a, 0):.6f}", "-i", str(LV.aani()), "-t", f"{n / 48000 + .05:.6f}", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout
        x = np.frombuffer(r, np.float32).reshape(-1, 2)[:n].copy()
        x = np.vstack([x, np.zeros((n - len(x), 2), np.float32)]) * 10 ** (db / 20)
        for h, s in ((h0, slice(None)), (h1, slice(None, None, -1))):
            k = int(h * 48000)
            if k:
                x[s][:k] *= (np.sin(np.linspace(0, math.pi / 2, k)) ** 2)[:, None]
        out.append(x)
    x = np.concatenate(out)
    k = int(loppuhaive * 48000)
    if k:
        x[-k:] *= (np.cos(np.linspace(0, math.pi / 2, k)) ** 1.5)[:, None]
    hu = np.abs(x).max()
    if hu > .89:                                                                       # huippu -1 dB, jotta pakkaus ei leikkaa
        x *= .89 / hu
    return x, 20 * math.log10(max(hu, 1e-9))


# ---------- kokoaminen ----------

class Short:
    """jaksot: [(alku, loppu, dB, häive alussa, häive lopussa)] musiikin aikaa; kuvat: jaksoittain [Kuva...]; tekstit: [(jakson numero, Teksti)] musiikin aikaa."""
    def __init__(self, nimi, jaksot, kuvat, tekstit, loppuhaive=1.2, musta=.35):
        self.nimi, self.jaksot, self.kuvat, self.loppuhaive, self.musta = nimi, jaksot, kuvat, loppuhaive, musta
        self.n = [round((b - a) * FPS) for a, b, *_ in jaksot]
        self.alku = np.concatenate([[0], np.cumsum(self.n)]) / FPS
        self.N = sum(self.n)
        self.tekstit = []
        for j, t in tekstit:
            s = self.alku[j] - jaksot[j][0]
            t.a, t.b = t.a + s, t.b + s
            self.tekstit.append(t)

    def leikkaukset(self):
        """[(ensimmäinen ruutu, ruutuja, Kuva)]"""
        out, k0 = [], 0
        for (a, b, *_), n, K in zip(self.jaksot, self.n, self.kuvat):
            r = [int(np.clip(round((q.t - a) * FPS), 0, n)) for q in K] + [n]
            for q, i, j in zip(K, r, r[1:]):
                if j > i:
                    if q.kohta is None:
                        q.t = a + i / FPS
                    out.append((k0 + i, j - i, q))
            k0 += n
        return out

    def viimeistele(self, x, k):
        t = k / FPS
        for q in self.tekstit:
            x = q.paalle(x, t)
        m = 1 - S_(t, self.N / FPS - self.musta, self.N / FPS - .02) if self.musta else 1
        return np.clip(np.asarray(x, np.float32) * m, 0, 255).astype(np.uint8)

    def arkki(self, vali=.75, sar=10):
        L = self.leikkaukset()

        def yksi(l):
            k0, n, q = l
            ot = sorted({min(int(v * FPS), n - 1) for v in np.arange(.12, n / FPS, vali)} | {0})
            return [(k0 + i, self.viimeistele(x, k0 + i)) for i, x in enumerate(q.ruudut(n)) if i in ot]
        with ThreadPoolExecutor(4) as e:
            R = [r for L_ in e.map(yksi, L) for r in L_]
        I = []
        for k, x in R:
            y = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA)
            cv2.putText(y, f"{k / FPS:.2f}", (6, 472), 0, .55, (0, 255, 255), 2)
            I.append(y)
        while len(I) % sar:
            I.append(I[-1] * 0)
        p = TYO / "ark" / f"{self.nimi}_arkki.jpg"
        p.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(p), cv2.vconcat([cv2.hconcat(I[i:i + sar]) for i in range(0, len(I), sar)]), [1, 86])
        print(self.nimi, f"{self.N / FPS:.2f} s, {len(L)} leikkausta ->", p)

    def tee(self):
        x, hu = aani(self.jaksot, self.loppuhaive)
        wav = TYO / f"{self.nimi}.f32"
        x.astype(np.float32).tofile(wav)
        ulos = ULOS / f"{self.nimi}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", str(wav),
                              "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M", "-bufsize", "24M", "-threads", "6",
                              "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "384k", "-movflags", "+faststart", str(ulos)], stdin=subprocess.PIPE)
        tehty = 0
        for k0, n, q in self.leikkaukset():
            assert k0 == tehty, (k0, tehty)
            for i, y in enumerate(q.ruudut(n)):
                p.stdin.write(self.viimeistele(y, k0 + i).tobytes())
                tehty += 1
            assert tehty == k0 + n, f"{self.nimi}: lähteestä puuttui ruutuja kohdassa {k0 / FPS:.2f} ({q.lahde})"
        p.stdin.close()
        p.wait()
        wav.unlink()
        print(self.nimi, f"valmis: {tehty / FPS:.2f} s, äänen huippu {hu:.1f} dB, {ulos.stat().st_size / 1e6:.1f} Mt")


# ---------- aiheet ----------
# Toinen sarja (Niko 30.12.2026: "nämä nykyiset pois, uudet paremmat sisään"). Yksi soitin, yksi ilmiö, yksi otos: orkesteri liikuttaa Suomen talvea.
# Ei tekotapaa, ei tekoälyä, ei kasvoja lähellä, ei loppukorttia. Ensimmäisessä ruudussa tapahtuu jo jotain. Ensimmäinen sarja (S1-S4) on gitissä: 4a816e9.

def rauha(a, b, rivit, y=330, koko=84, nousu=.25):
    return Teksti(a, b, rivit, y=y, koko=koko, nousu=nousu)


def tuuba():
    """Tuuban jokainen sävel sytyttää katulampun, ja viimeiselle laskeutuu pöllö."""
    a, b = T("c_teema_taysi") - .10, otos("y14") + 4.3
    K = [Kuva(a, .55), Kuva(otos("y14"), .60)]
    X = [(0, rauha(a - .1, a + 3.4, "Every note\nlights a lamp.", y=1130, nousu=0)), (0, rauha(a + 4.6, otos("y14") - .1, "Wait for the owl.", y=1130))]
    return Short("tuuba", [(a, b, 8, .03, 0)], [K], X, loppuhaive=.8, musta=0)


def poro():
    """Yksi isku: lumi putoaa kuusista, poro nousee takajaloilleen ja koko lauma lähtee."""
    a, b = T("isku_h") - .75, otos("m07b") - .02
    K = [Kuva(a, .655), Kuva(otos("m07"), .52)]
    X = [(0, rauha(a - .1, T("isku_h"), "One hit\nfrom the orchestra.", y=330, nousu=0)), (0, rauha(otos("m07") + .5, 1e9, "And the whole\nforest runs.", y=330))]
    return Short("poro", [(a, b, 6, .05, 0)], [K], X, loppuhaive=.5, musta=0)


def jaa():
    """Kiihkeä huippu: jään railot soivat jousten ja vaskien mukana, kunnes koko järvi on valossa."""
    a, b = T("teema_huippu") - .04, T("silta_patarumpu") - 1.55
    X = [(0, rauha(a - .1, a + 3.6, "Watch the ice\nfollow the orchestra.", y=330, nousu=0))]
    return Short("jaa", [(a, b, 0, .02, 0)], [[Kuva(a, .28)]], X, loppuhaive=.5, musta=0)


def ovi():
    """Hän hakkaa kotiovea orkesterin iskuihin. Katkolla valot sammuvat, ja vasta silloin kerrotaan miksi kukaan ei avaa."""
    a, kr, b = otos("p12"), T("lautanen_4"), otos("p12", True) - .10
    ulos, sisaan = kr + 1.50, T("katko") - 3.08                                    # pauhun sisällä samaa sointia: sauma haettu äänestä (sointi ja alukkeet), 12 ms:n häive
    X = [(0, rauha(a - .1, a + 4.0, "He walked across Finland\nto get home.", y=1385, nousu=0)), (1, rauha(T("katko") + .12, 1e9, "They changed the lock.", y=560, nousu=.12))]
    return Short("ovi", [(a, ulos, 0, .02, .012), (sisaan, b, 0, .012, 0)], [[Kuva(a, .47)], [Kuva(sisaan, .47)]], X, loppuhaive=.8, musta=0)


def pisarat():
    """Jokainen näpätty sävel on pisara peilityynessä vedessä."""
    a, b = T("pizzicatot_yksin") - .02, otos("y20b", True) - .02
    X = [(0, rauha(a - .1, a + 4.0, "Every plucked string\nis a drop of water.", y=1330, nousu=0))]
    return Short("pisarat", [(a, b, 14, .02, 0)], [[Kuva(a, .50)]], X, loppuhaive=.8, musta=0)


def triangeli():
    """Lumimyrsky lakkaa triangeliin, ja tähdet syttyvät."""
    a, b = T("O_juoksu") - .02, otos("y15b", True) - .3
    X = [(0, rauha(a - .1, a + 3.9, "One small bell\nstops the storm.", y=1330, nousu=0))]
    return Short("triangeli", [(a, b, 5, .03, 0)], [[Kuva(a, .60)]], X, loppuhaive=1.0, musta=0)


if __name__ == "__main__":
    tila, nimet = sys.argv[1], sys.argv[2:]
    for n in nimet:
        s = globals()[n]()
        s.arkki() if tila == "arkki" else s.tee()
