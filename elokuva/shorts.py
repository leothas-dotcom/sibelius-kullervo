"""Kullervon Shortsit (Niko 30.12.2026): pystykuva 1080x1920 suoraan elokuvan 4K-kuvasta, 24 ruutua/s.
Ajat tulevat nimistä (annotations/, elokuvan otoslista), ei lukuina. Musiikki soi leikkaamatta tai pätkittäin ('jaksot'), ja kuva leikataan sen iskuihin.

    python elokuva/ilman_blenderia.py                    otoslista build/shorts/otokset.json (kerran)
    ./elokuva/vanhat_patkat.sh                           vain S1: piirretyn postikorttiversion pätkät git-historiasta
    python elokuva/shorts.py arkki S1 [S2 ...]           koekuvat build/shorts/ark/
    python elokuva/shorts.py tee S1 [S2 ...]             valmis video runs/shorts_v1/ (noin 1-3 min)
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
VANHA, ULOS, TYO = Path("build/shorts/vanha/patkat"), Path("runs/shorts_v1"), Path("build/shorts")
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

LOPPU = "+SIBELIUS\n*+KULLERVO\n-The whole film is on my channel"


def S1():
    """Postikortit: musiikki yhtenä jaksona loppupaisutuksesta E-duuriin (t. 279-301). Vanhat piirretyt kohtaukset vaihtuvat puolitahdeittain, ja jokaisella ketjun soinnulla vanha kuva muuttuu elokuvaksi."""
    a, b = tahti(279), otos("y19b", True)
    cr, k2, k3, k4, E = T("lautanen_1"), T("ketju_2"), T("ketju_3"), T("ketju_4"), T("E_duuri")
    K = [Kuva(a, .50, "laituri", .15), Kuva(tahti(280), .50, "juna", .1), Kuva(tahti(281), .60, "pysakki", .1), Kuva(tahti(281.5), .52, "tuuli", .3), Kuva(tahti(282), .48, "yo", .1),
         Kuva(tahti(282.5), .45, "ovi", .1), Kuva(tahti(283), .52, "kirjoittaa", .1), Kuva(cr, .79), Kuva(otos("y18"), (.49, .46)),
         Kuva(tahti(287), .52, "laituri2", .1), Kuva(k2, .47, kohta=otos("a02b", True) - (tahti(290) - k2) - .1), Kuva(tahti(290), .655, "tunturi", .1),
         Kuva(k3, (.62, .70), kohta=T("isku_h"), liuku=(.95, 1.6)), Kuva(k3 + otos("m07") - T("isku_h"), (.42, .58), kohta=otos("m07") + .5), Kuva(tahti(293), .44, "huuto", .1),
         Kuva(k4, .505, kohta=T("kooda_oktaavi")), Kuva(E, .66), Kuva(otos("y19b"), .50)]
    X = [(0, Teksti(a - .1, tahti(281) - .04, "I asked for postcards\n*from Finland.", y=235, nousu=0)), (0, Teksti(tahti(281), cr - .02, "The AI put a postcard\n*in every scene.", y=235, nousu=.06)),
         (0, Teksti(cr + .25, tahti(287) - .05, "It took a long time\n*to talk it out of that.")), (0, Teksti(k2, tahti(290) - .02, "The flat drawings\n*became landscapes.")),
         (0, Teksti(k3, tahti(293) - .02, "The landscapes got\n*light and weather.")), (0, Teksti(k4, E - .06, "And Kullervo\n*came to life.")),
         (0, Teksti(E + .22, otos("y19b") - .04, "The AI wrote the code.\n*I said what was wrong.")), (0, Teksti(otos("y19b") + .1, 1e9, LOPPU, y=440))]
    return Short("S1_postcards", [(a - .02, b, 0, .02, 0)], [K], X, loppuhaive=1.6)


def S2():
    """Miltä soitin näyttää: jokainen pätkä alkaa soittimen omasta alukkeesta ja soi alkuperäisessä synkronissa."""
    ku = I_["kutsut"]
    ky = min(ku, key=lambda q: abs(q[0] - T("kutsu_yksin")))                          # patarummun kutsu melkein ilman muita: hän koputtaa siihen
    J = [(ky[0] - .32, ky[2] + 1.45, 3, .03, .20), (T("c_teema_taysi") - .12, tahti(239) + 1.0, 7, .06, .30), (T("triangeli_3") - .10, T("triangeli_3") + 4.9, 9, .08, .30),
         (T("pizzicatot_yksin"), T("pizzicatot_yksin") + 4.35, 13, .02, .25), (T("A_jouset"), T("A_jouset") + 4.7, 2, .01, .16), (T("kooda") - .05, otos("k02", True) - .05, 0, .01, 0)]
    K = [[Kuva(J[0][0], .515)], [Kuva(J[1][0], .50)], [Kuva(J[2][0], .475)], [Kuva(J[3][0], .50)], [Kuva(J[4][0], (.38, .50))],
         [Kuva(J[5][0], .60), Kuva(otos("k02"), (.685, .505), liuku=(.25, 1.15))]]
    n = ("TIMPANI", "TUBA", "TRIANGLE", "PIZZICATO", "STRINGS", "FULL ORCHESTRA")
    X = [(j, Teksti(J[j][0], J[j][1] - .06, ("What does an orchestra\nlook like?\n*#" if j == 0 else "*#") + q, nousu=0 if j == 0 else .12, koko=84, y=1290 if j == 0 else 250 if q == "TRIANGLE" else 380)) for j, q in enumerate(n)]
    X[-1][1].b = T("kooda_oktaavi") + .9
    X.append((5, Teksti(T("kooda_oktaavi") + 1.05, 1e9, LOPPU, y=440)))
    return Short("S2_orchestra", J, K, X, loppuhaive=1.0)


def S3():
    """Poro onkin koira: isku ja säikähdys kahdesti, toisella kerralla näkyvät koiran liiketallenteen nivelet."""
    import koira_rontgen as KO
    a0, t = T("isku_h") - 1.95, T("isku_h")
    p, L = KO.Poro(korkeus=-.02), KO.Lauma(O)

    def sade(x, q, s, luut):
        """Röntgenkuva: elokuva pimenee ja luuranko syttyy."""
        v = float(S_(q, t - .06, t + .25))
        g = np.zeros((H, W, 3), np.float32)
        for ni, U, z, w in luut(q):
            if U[:, 0].max() > s - 60 and U[:, 0].min() < s + W + 60:
                g = np.maximum(g, w * KO.piirra((H, W), ni, U, z, siirto=(s, 0)))
        return np.clip(x * (1 - .52 * v) + 255 * v * g, 0, 255)

    def yksi(q):
        U, z = KO.kuvaan(p.maailma(q), KO.kamera_m06(q, O))
        yield p.ni, U, z, 1.0

    def kaikki(q):
        for j in range(len(L.pa)):
            U, z = KO.kuvaan(L.maailma(j, q), KO.kamera_m07(q, O))
            if (z > .8).all():
                yield L.ni, U, z, float(np.clip(1.35 - z.mean() / 22, .25, 1))
    J = [(a0, otos("m07", True), 9, .10, .04), (t - .04, T("kaiku_torvesta") + 5.2, 9, .0, 0)]
    K = [[Kuva(a0, .60), Kuva(otos("m06"), (.62, .70), liuku=(t + .95 - otos("m06"), t + 1.6 - otos("m06"))), Kuva(otos("m07"), (.44, .62))],
         [Kuva(J[1][0], (.62, .70), liuku=(.99, 1.64), paalle=lambda x, q, s: sade(x, q, s, yksi)), Kuva(otos("m07"), (.44, .62), paalle=lambda x, q, s: sade(x, q, s, kaikki)), Kuva(otos("m07b"), .47), Kuva(otos("m08"), .56)]]
    X = [(0, Teksti(a0, t - .02, "This reindeer\n*", koko=128, nousu=0)), (0, Teksti(t + .02, otos("m07", True) - .1, "This reindeer\n*is a dog.", koko=128, nousu=0)),
         (1, Teksti(t + .15, otos("m07") + .75, "Motion capture\n*of a real dog.", koko=112)), (1, Teksti(otos("m07") + .9, otos("m07", True) - .05, "The whole herd?\n*Dogs.", koko=112)),
         (1, Teksti(otos("m07b") + .1, otos("m08") + 1.5, "Nobody animated\n*a single step.", koko=112, y=240)), (1, Teksti(otos("m08") + 1.75, 1e9, LOPPU, y=480))]
    return Short("S3_reindeer", J, K, X, loppuhaive=1.8)


def S4():
    """Ensilevytys: kooda yhtenä jaksona hiljaisuudesta nimilaudan murtumiseen (Nikon toive 30.12.: Berglund ja kantalevytys mukaan)."""
    k = T("kooda")
    a, b = k - 2.75, T("kooda_askeleet") - .02
    K = [Kuva(a, .43), Kuva(otos("k01"), .60), Kuva(otos("k02"), (.685, .505), liuku=(.25, 1.15)), Kuva(otos("k03"), .43), Kuva(otos("k04"), .46), Kuva(otos("k05"), .57)]
    X = [(0, Teksti(a - .1, otos("k01"), "Sibelius was 26\n*when he wrote this.", koko=112, y=930, nousu=0)), (0, Teksti(T("kooda_lasku") + 1.1, T("kooda_lasku") + 4.6, "A year later\n*he withdrew it.", koko=112, y=1290)),
         (0, Teksti(T("kooda_lasku") + 4.85, otos("k04") - .1, "It was never played\nwhole again\n*in his lifetime.", y=1290)), (0, Teksti(otos("k04") + .1, otos("k04") + 3.75, "This is its very first\nrecording:\n*Bournemouth, 1970.", y=1355)),
         (0, Teksti(otos("k04") + 3.95, T("kooda_2") - .05, "Paavo Berglund recorded\nevery Sibelius symphony.\n*Three times.", koko=88, y=1355)), (0, Teksti(T("kooda_2") + .02, 1e9, LOPPU, y=1230, nousu=0))]
    return Short("S4_first_recording", [(a, b, 0, .15, 0)], [K], X, loppuhaive=1.5)


if __name__ == "__main__":
    tila, nimet = sys.argv[1], sys.argv[2:]
    for n in nimet:
        s = dict(S1=S1, S2=S2, S3=S3, S4=S4)[n]()
        s.arkki() if tila == "arkki" else s.tee()
