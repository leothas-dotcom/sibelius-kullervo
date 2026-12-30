"""Kullervon Shortsit (Niko 30.12.2026): pystykuva 1080x1920 suoraan elokuvan 4K-kuvasta, 24 ruutua/s.
Ajat tulevat nimistä (annotations/, elokuvan otoslista), ei lukuina. Musiikki soi leikkaamatta tai pätkittäin ('jaksot'), ja kuva leikataan sen iskuihin.

    python elokuva/ilman_blenderia.py                    otoslista build/shorts/otokset.json (kerran)
    python elokuva/shorts.py arkki kosketus [hiljaa ...]      koekuvat build/shorts/ark/
    python elokuva/shorts.py tee kosketus [hiljaa ...]        valmis video runs/shorts_v3/ (noin 1 min)
    python elokuva/shorts.py sauma kooda_patarumpu:.5 kooda_lasku+5.2:.4     mistä mihin musiikin voi hypätä: sointi ja voima jatkuvat (alle .4 on hyvä)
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
VANHA, ULOS, TYO = Path("build/shorts/vanha/patkat"), Path("runs/shorts_v3"), Path("build/shorts")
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
    r = np.flatnonzero(va.max(1) > .5)                                                 # lasketaan vain riveille, joilla tekstiä tai sen varjoa on
    q = slice(int(r[0]), int(r[-1]) + 1)
    return q, np.asarray(m, np.float32)[q, :, None] / 255, np.asarray(c, np.float32)[q, :, ::-1].copy(), np.clip(va[q] / 255, 0, 1)[..., None]


class Teksti:
    def __init__(self, a, b, rivit, y=430, koko=100, nousu=.16):
        self.a, self.b, self.rivit, self.y, self.koko, self.nousu = a, b, tuple(rivit.split("\n")), y, koko, nousu

    def paalle(self, x, t):
        p = float((S_(t, self.a, self.a + self.nousu) if self.nousu else t >= self.a) * (1 - S_(t, self.b - .16, self.b)))
        if p <= 0:
            return x
        q, m, c, v = tekstikuva(self.rivit, self.y, self.koko)
        x = x if x.flags.writeable else x.copy()
        x[q] = np.clip(x[q] * (1 - .62 * v * p) * (1 - m * p) + c * m * p, 0, 255).astype(np.uint8)
        return x


# ---------- ääni ----------

def aani(jaksot, loppuhaive):
    """Jaksot peräkkäin levyn omasta tiedostosta. Jakso = (alku, loppu, vahvistus dB, alkuhäive s, loppuhäive s). Ei puristusta: vahvistus on tasainen tai liukuu hitaasti (alku dB, loppu dB)."""
    out = []
    for a, b, db, h0, h1 in jaksot:
        n = round((b - a) * FPS) * 2000                                               # 48000 / 24: jakso on täysiä ruutuja
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(a, 0):.6f}", "-i", str(LV.aani()), "-t", f"{n / 48000 + .05:.6f}", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout
        x = np.frombuffer(r, np.float32).reshape(-1, 2)[:n].copy()
        g = np.linspace(*db, n) if isinstance(db, tuple) else np.full(n, float(db))
        x = np.vstack([x, np.zeros((n - len(x), 2), np.float32)]) * (10 ** (g / 20))[:, None].astype(np.float32)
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
    if hu > .84:                                                                       # huippu -1,5 dB, jotta pakkaus ei leikkaa
        x *= .84 / hu
    return x, 20 * math.log10(max(hu, 1e-9))


def sauma(mista, mihin, sr=22050, h=256):
    """Hetki = nimi[+siirto]:haarukka. Tulostaa parhaat hypyt siirtoina nimistä: sama sointi (kroma) ja voima 0,35 s sauman molemmin puolin."""
    def hetki(q):
        q, d = q.split(":")
        n, _, e = q.partition("+")
        return n, T(n) + float(e or 0), float(d)

    def piirteet(a, b):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(a, 0):.4f}", "-i", str(LV.aani()), "-t", f"{b - a:.4f}", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
        x, w, f = np.frombuffer(r, np.float32), np.hanning(4096), np.fft.rfftfreq(4096, 1 / sr)
        ok = (f > 60) & (f < 4000)
        pc, C, V = np.round(12 * np.log2(f[ok] / 440)).astype(int) % 12, [], []
        for i in range((len(x) - 4096) // h):
            m = np.abs(np.fft.rfft(x[i * h:i * h + 4096] * w))[ok]
            c = np.bincount(pc, m, 12)
            C.append(c / (np.linalg.norm(c) + 1e-9))
            V.append(np.log(m[:600].reshape(-1, 20).mean(1) + 1e-4))
        return np.array(C), np.array(V), a + (np.arange(len(C)) * h + 2048) / sr
    (n1, a, da), (n2, b, db) = hetki(mista), hetki(mihin)
    (C1, V1, t1), (C2, V2, t2) = piirteet(a - da - .6, a + da + .6), piirteet(b - db - .6, b + db + .6)
    k, L = int(.35 * sr / h), []
    for i in np.flatnonzero(abs(t1 - a) <= da):
        for j in np.flatnonzero(abs(t2 - b) <= db):
            L.append((sum(1 - C1[i + u] @ C2[j + u] + .02 * np.abs(V1[i + u] - V2[j + u]).mean() for u in (-k, -k // 2, 0, k // 2, k)), t1[i] - T(n1), t2[j] - T(n2)))
    for e, x, y in sorted(L)[:240:60]:
        print(f"{e:.2f}  {n1} {x:+.2f}  ->  {n2} {y:+.2f}")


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
            t.a, t.b = t.a + s, min(t.b + s, self.alku[j + 1] - .02 if j + 1 < len(self.n) else 1e9)        # teksti ei jatku sauman yli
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
        return x if m >= 1 else np.clip(np.asarray(x, np.float32) * m, 0, 255).astype(np.uint8)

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
# Kolmas sarja (Niko 30.12.2026: "eihän nuo shortsit nyt yhtään selitä tuota juttua", "sen pitää jotenkin herättää mielenkiintoa"). Jokainen kertoo tuntemattomalle, kuka hän on,
# mitä hän haluaa ja mikä menee vikaan, ja jättää yhden kysymyksen auki. Ei soittimen nimeä asiana, ei tekotapaa. Yksi lause kuvaa kohti, leikkaus orkesterin iskuun.
# Aiemmat sarjat ovat gitissä: 4a816e9 (tekotapa) ja 9da989f (tuuba, jää, poro, pisarat).
AKS = [(q["t"], q["voima01"]) for q in LV.data("tapahtumat")["aksentit"]]


def isku(t, sade=.30):
    """Vahvin äänestä mitattu aksentti hetken t lähellä."""
    return max((q for q in AKS if abs(q[0] - t) < sade), key=lambda q: q[1], default=(t, 0))[0]


def kortti(a, b, rivit, y=330, koko=96, nousu=.18):
    return Teksti(a, b, rivit, y=y, koko=koko, nousu=nousu)


def kosketus():
    """Kaikki, mihin hän koskee, menee rikki: metsä, järvi, kotiovi ja lopulta oma nimi. Koodan iskut ja huokaukset; saumat haettu äänestä (sama sointi)."""
    L, S, H, T2 = isku(T("kooda")), T("kooda_lasku"), A["ajat"]["kooda_huokaukset"]["alukkeet"], T("kooda_2")
    p3, p4, p5 = (isku(S + q) for q in (5.28, 6.25, 7.25))                                # laskun raskaat askeleet
    basso, metsa, I2, I3 = T("kooda_basso_laskee"), isku(T("isku_h")), isku(T("kooda_kohotahti")), isku(T("kooda_oktaavi"))
    a, s1, s2, s3, s4, s5, s6, b = L - .60, isku(T("kooda_patarumpu")) - .15, p4 - .14, H[0] + 1.94, T2 - .97, basso - 1.85, basso - .34, basso + 2.9
    lauta, lumeen, hilja = T("kooda_askeleet") - .98, basso - 2.54, p5 + 1.24             # hilja = tauko ennen huokauksia: avain kämmenellä
    K1 = [Kuva(a, .53, kohta=otos("m05", True) - .60), Kuva(L, .525, kohta=metsa), Kuva(L + otos("m07") - metsa, .53, kohta=otos("m07")), Kuva(I2, .28, kohta=T("teema_huippu") + 2.33), Kuva(I3, .42, kohta=T("huippu_laskee") - .25)]
    K2 = [Kuva(s2, .33, kohta=otos("p05", True) - 1.22), Kuva(p5, .50, kohta=otos("p06") + 6.9), Kuva(hilja, .52, kohta=otos("p07c") + .3), Kuva(H[0] - .05, (.56, .60), kohta=otos("p07d") + 1.30, liuku=(.1, .9)), Kuva(H[0] + .98, .53, kohta=otos("p09l") + 1.1)]
    K3 = [Kuva(s4, .50, kohta=p3 - .97), Kuva(lauta, .60), Kuva(lumeen, .50, kohta=otos("k06"))]
    K4 = [Kuva(s6, .50, kohta=otos("k06") + s5 - lumeen), Kuva(basso, .56, kohta=T("loppu_nappays_1") - 1.7)]
    X = [(0, kortti(a - .1, L + 1.62, "Everything he touches\nbreaks.", y=370, koko=108, nousu=0)), (0, kortti(L + otos("m07") - metsa + .03, I2 - .03, "The forest.", koko=104, nousu=.06)), (0, kortti(I2 + .03, s1, "The lake.", koko=104, nousu=.06)),
         (1, kortti(s2 + .05, hilja - .05, "He only wants\nto go home.", nousu=.1)), (1, kortti(hilja + .04, H[0] - .08, "He still has the key.", y=250, nousu=.1)), (1, kortti(H[0], s3, "They changed the lock.", y=1390, nousu=.1)),
         (2, kortti(T2 - .55, lauta - .03, "So he breaks the door.", y=1390, nousu=.1)), (2, kortti(lauta + .05, lumeen - .02, "And his own name.", y=1390, nousu=.1)), (3, kortti(basso + .3, 1e9, "An old Finnish legend,\nin 2027.", y=1390, koko=80))]
    return Short("kosketus", [(a, s1, 0, .05, .012), (s2, s3, 0, .012, .015), (s4, s5, 0, .015, .015), (s6, b, 0, .015, 0)], [K1, K2, K3, K4], X, loppuhaive=.8, musta=0)


def hiljaa():
    """Yksi liian kova koputus, ja ovi menee rikki niin kuin kaikki muukin. Siksi hän koputtaa omaan kotioveensa aivan hiljaa. Joku on kotona, ja valo sammuu."""
    L, k = isku(T("kooda")), LV.data("iskut")["kutsut"][14][0]                            # 15. kutsu: patarumpu koputtaa yksin
    a, s1, s2, s4 = k - 1.52, k - .11, isku(T("kooda_kohotahti")) - .02, T("kaari_2_e") + .62
    I1 = L + 1.42
    s3, varjo, pimea = k + 2.05, T("kaari_2_e") + 1.85, T("kaari_2_e") + 3.45
    b = pimea + 2.60                                                                      # kuva k10 loppuu tähän
    K = [[Kuva(a, .50)], [Kuva(L, .50, kohta=isku(T("kooda_lasku") + 5.28) - .02), Kuva(I1, .60, kohta=T("kooda_askeleet") - .42)], [Kuva(s1, .50)], [Kuva(s4, .62, kohta=otos("p07b") + .3), Kuva(varjo, .42), Kuva(pimea, .50, kohta=T("loppuhuokaus_3") - 1.08)]]
    X = [(0, kortti(a - .1, s1, "One hard knock\nand the door breaks.", y=1380, koko=104, nousu=0)), (1, kortti(I1 - .02, s2, "Like everything\nhe touches.", y=1390, koko=104, nousu=.06)), (2, kortti(s1 + .03, s3, "So he knocks\nvery, very softly.", y=1380, koko=104, nousu=.08)),
         (3, kortti(s4 + .03, varjo - .05, "This is his own home.", y=1390, nousu=.08)), (3, kortti(varjo + .05, pimea - .05, "Somebody is home.")), (3, kortti(pimea + .1, 1e9, "They turn off the light.", y=250))]
    return Short("hiljaa", [(a, s1, 2, .04, .012), (L - .012, s2, 0, .004, .03), (s1, s3, 3, .012, .03), (s4, b, 2, .03, 0)], K, X, loppuhaive=.6, musta=0)


def varjo():
    """Hän hakkaa ovea, kukaan ei avaa. Silloin ovi aukeaa hänen selkänsä takana, isän varjo tulee lumelle, ja loppuiskulla ovi on taas kiinni."""
    a, s1, s2, s3 = T("huippu_h") - .05, T("juoksu_huipulle") + 5.04, T("katko") - .57, T("katko") + .95
    s4, s5, s6, b = T("F_duuri") - .05, T("F_huokaukset") + 2.17, T("loppuisku") - .10, T("loppuisku") + 2.5
    lukko, k7 = isku(a + 1.60, .25), otos("k07")
    K = [[Kuva(a, .47), Kuva(lukko, (.54, .60), kohta=otos("p07d") + .85, liuku=(.3, 1.5))], [Kuva(s2, .47)], [Kuva(s4, (.50, .46), kohta=k7, liuku=(.4, 3.0))], [Kuva(s6, .46, kohta=k7 + s5 - s4), Kuva(T("loppuisku"), .50, kohta=otos("k08") + 1.9)]]
    X = [(0, kortti(a - .1, lukko - .02, "He came home.", y=250, koko=108, nousu=0)), (0, kortti(lukko + .04, s1, "They changed the lock.", y=1390, nousu=.1)), (1, kortti(T("katko") + .02, 1e9, "Nobody opens.", y=330, nousu=.08)),
         (2, kortti(s4 + .08, s4 + 1.85, "Then the door opens.", y=250, nousu=.1)), (2, kortti(s4 + 1.95, 1e9, "It is his father.", y=250, nousu=.1)), (3, kortti(T("loppuisku") + .08, 1e9, "And closes again.", y=250, nousu=.08))]
    return Short("varjo", [(a, s1, 3, .03, .012), (s2, s3, 3, .012, .02), (s4, s5, 4, .02, .012), (s6, b, 3, .012, 0)], K, X, loppuhaive=.3, musta=0)


if __name__ == "__main__":
    tila, nimet = sys.argv[1], sys.argv[2:]
    if tila == "sauma":
        sauma(*nimet)
        nimet = []
    for n in nimet:
        s = globals()[n]()
        s.arkki() if tila == "arkki" else s.tee()
