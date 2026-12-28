"""Kohtauksen 1 ruudut videoksi äänen kanssa. Jokainen ruutu haetaan musiikin kellosta, joten leikkaukset eivät liu'u. Kamera-ajo on liuku ison taulun yli (otos["ajo"]): siveltimenvedot pysyvät maisemassa kiinni.
kokoa.py <ulos.mp4> [t0 t1]   |   kokoa.py arkki <kuva.jpg> <t0> <t1> <väli> [leveys]        kokoa.py tarkista <video.mp4> [alku]   |   LAHDE=r: raakaversio ilman maalausta   KOHTAUS=2 pelkkä kohtaus 2, KOHTAUS=12 molemmat yhteen menoon"""
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import importlib.util
import otokset as OT
from maalari import S_

KOHTAUS = os.environ.get("KOHTAUS", "1")
if "2" in KOHTAUS:                                                                       # kohtauksen 2 otokset ovat isoilla kirjaimilla ja ruudut kansiossa ruudut2
    _s = importlib.util.spec_from_file_location("otokset_2", J / "osa2/kohtaus2/otokset.py"); O2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(O2); OT.OTOKSET = {**OT.OTOKSET, **O2.OTOKSET}
    if KOHTAUS == "2": OT.JARJESTYS, OT.HILJAA, OT.NIMI_AIKA = O2.JARJESTYS, -OT.OTOKSET[O2.JARJESTYS[0]]["t"][0], None
    else: OT.JARJESTYS = OT.JARJESTYS + O2.JARJESTYS
R = lambda o: J / "build/osa2" / ("ruudut" if o.islower() else "ruudut2"); AANI = J / "build/berglund1970_osa2/soundtrack.wav"; LAHDE = os.environ.get("LAHDE", "m"); W, H = 960, 640; LOPPU = OT.OTOKSET[OT.JARJESTYS[-1]]["t"][1]; HILJAA = getattr(OT, "HILJAA", 0.0); _v = {}


def otos(t): return [o for o in OT.JARJESTYS if OT.OTOKSET[o].get("nakyy", OT.OTOKSET[o]["t"][0]) - 1e-6 <= t][-1]      # nakyy = otosta näytetään vasta siitä alkaen


def tiedosto(o, t):
    """Lähin valmis piirros ajan t kohdalla tai sitä ennen: piirrokset pidetään paikallaan (12 sekunnissa, heitoissa 24)."""
    D = R(o) / f"{LAHDE}{o}"
    if o not in _v: _v[o] = np.array(sorted(int(f.stem) for f in D.glob("0*.jpg")))
    i = int((t - OT.OTOKSET[o]["t"][0]) * 24 + 1e-3); k = _v[o]
    if not len(k): return None
    return D / f"{k[max(0, np.searchsorted(k, i, 'right') - 1)]:05d}.jpg"


def ajo(o, t):
    """Rajaus (keskikohta x, y ja leveys taulun osina) pehmeästi pisteestä toiseen."""
    P = OT.OTOKSET[o].get("ajo")
    if not P: return None
    P = np.array(P, float); i = int(np.clip(np.searchsorted(P[:, 0], t, "right") - 1, 0, len(P) - 2)); u = np.clip((t - P[i, 0]) / (P[i + 1, 0] - P[i, 0]), 0, 1)
    if len(P) == 2: u = u * u * (3 - 2 * u); return P[0, 1:] * (1 - u) + P[1, 1:] * u
    return np.array([float(OT._pchip(P[:, 0], P[:, j], np.array([t]))[0]) for j in (1, 2, 3)])


def kuva(t):
    o = otos(max(t, OT.OTOKSET[OT.JARJESTYS[0]]["t"][0])); f = tiedosto(o, max(t, OT.OTOKSET[o]["t"][0]))
    if f is None: im = np.zeros((H, W, 3), np.uint8); cv2.putText(im, f"{o} puuttuu", (40, 320), 0, 1, (255, 255, 255), 2); return o, im
    if _v.get("tiedosto") != f: _v["tiedosto"], _v["kuva"] = f, cv2.imread(str(f))
    im = _v["kuva"]; h, w = im.shape[:2]; a = ajo(o, t)
    if a is not None: k = a[2] * w / W; x0, y0 = a[0] * w - k * W / 2, a[1] * h - k * H / 2; x0, y0 = np.clip(x0, 0, max(0, w - k * W)), np.clip(y0, 0, max(0, h - k * H)); im = cv2.warpAffine(im, np.array([[k, 0, x0], [0, k, y0]], np.float32), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    elif (w, h) != (W, H): im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if w > W else cv2.INTER_CUBIC)
    return o, nimi(im, t)


def nimi(im, t):
    """Esittelyruutu: nimi maalattuna taivaalle (OT.NIMI = [(teksti, koko, y, väli)], OT.NIMI_AIKA = (syttyy, on, alkaa sammua, pois))."""
    q = getattr(OT, "NIMI_AIKA", None)
    if not q or not q[0] < t < q[3]: return im
    if "nimi" not in _v:
        m = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(m)
        for te, ko, y, va in OT.NIMI:
            f = ImageFont.truetype("C:/Windows/Fonts/segoeuil.ttf", ko * 2); le = [d.textlength(c, font=f) + va * 2 for c in te]; x = W - (sum(le) - va * 2) / 2
            for c, l in zip(te, le): d.text((x, y * 2), c, font=f, fill=255, anchor="lm"); x += l
        _v["nimi"] = cv2.resize(np.array(m), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    a = float(S_(t, q[0], q[1]) * (1 - S_(t, q[2], q[3]))); return (im * (1 - a * _v["nimi"]) + np.array([74, 64, 54]) * a * _v["nimi"]).astype(np.uint8)


def kasis():
    """Portti: jokaisella otoksella on rivi käsikirjoituksessa (KASIKIRJOITUS.md), sama alkuhetki ja kaikki ruudut täynnä, ja valo jatkuu leikkauksen yli. Palauttaa puutteet."""
    R_ = {}; V = []
    for r in (J / "osa2/KASIKIRJOITUS.md").read_text(encoding="utf8").split("## Käsis", 1)[1].split("\n## ", 1)[0].splitlines():
        x = [q.strip() for q in r.strip().strip("|").split("|")]
        if len(x) == 7 and len(x[0]) == 1: R_[x[0]] = x
    ed = None
    for o in OT.JARJESTYS:
        t = OT.OTOKSET[o].get("nakyy", OT.OTOKSET[o]["t"][0]); x = R_.get(o)
        if x is None: V.append(f"{o}: ei riviä käsiksessä"); ed = None; continue
        if abs(float(x[1]) - t) > .05: V.append(f"{o}: käsis {x[1]}, otoslista {t}")
        if not all(x): V.append(f"{o}: tyhjä ruutu")
        alku, loppu = ("varjo" if x[5].startswith("varjo") else "aurinko"), ("varjo" if "varjoon" in x[5] or x[5].endswith("varjo") else "aurinko")
        if ed and ed[1] != alku and not ed[2]: V.append(f"{ed[0]} -> {o}: valo vaihtuu leikkauksessa ({ed[1]} -> {alku}), sano syy käsiksessä")
        ed = (o, loppu, "valo:" in x[4])
    return V


def tarkista(video, t0):
    """Valmiista videosta: osuuko jokainen leikkaus otoslistan hetkeen, onko ääni samassa kohdassa kuin levytys, ja puuttuuko ruutuja (musta tai puolikas jono). Hetket musiikin aikaa; t0 = videon alku."""
    raw = lambda *x: subprocess.run(["ffmpeg", "-v", "error", *x, "-"], capture_output=True).stdout; f = np.frombuffer(raw("-i", video, "-vf", "scale=48:32,format=gray", "-f", "rawvideo"), np.uint8).reshape(-1, 32, 48).astype(np.float32); d = np.abs(np.diff(f, axis=0)).mean((1, 2))
    for o in OT.JARJESTYS[1:]:
        a = OT.OTOKSET[o].get("nakyy", OT.OTOKSET[o]["t"][0])
        if not t0 < a < t0 + len(f) / 24 - .1: continue
        k = int(round((a - t0) * 24)); j = max(0, k - 8) + int(d[max(0, k - 8):k + 8].argmax()) + 1; print(f"{o}: leikkaus {a:.2f}, videossa {t0 + j / 24:.2f} ({round((j - k) / 24 * 1000):+d} ms), muutos {d[j - 1]:.0f}")
    print("ruutuja", len(f), "mustia", int((f.mean((1, 2)) < 4).sum()), "| otosten ruudut:", " ".join(f"{o}{len(list((R(o) / (LAHDE + o)).glob('0*.jpg')))}" for o in OT.JARJESTYS))
    s0 = max(0, t0); x, y = (np.frombuffer(raw(*q, "-ac", "1", "-ar", "8000", "-f", "s16le"), np.int16).astype(np.float32) for q in (("-ss", str(s0 - t0), "-i", video), ("-ss", str(s0), "-t", str(len(f) / 24 - (s0 - t0)), "-i", str(AANI)))); n = min(len(x), len(y)); c = np.fft.irfft(np.fft.rfft(x[:n], 2 * n) * np.conj(np.fft.rfft(y[:n], 2 * n))); j = int(c.argmax()); print("ääni", f"{(j if j < n else j - 2 * n) / 8:+.1f} ms, samankaltaisuus {c.max() / (np.linalg.norm(x[:n]) * np.linalg.norm(y[:n])):.3f}")


if __name__ == "__main__":
    PUUTE = kasis(); print("käsis kunnossa" if not PUUTE else "KÄSIS: " + " · ".join(PUUTE))
    if sys.argv[1] == "kasis": sys.exit()
    if PUUTE and sys.argv[1].endswith(".mp4"): sys.argv[1] = sys.argv[1][:-4] + "_EI_KASISTA.mp4"
    if sys.argv[1] == "tarkista": tarkista(sys.argv[2], -HILJAA if len(sys.argv) < 4 else float(sys.argv[3])); sys.exit()
    if sys.argv[1] == "arkki":
        a, b, v = map(float, sys.argv[3:6]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 480; A = []
        for t in np.arange(a, b, v): o, im = kuva(t); im = cv2.resize(im, (w, w * 2 // 3), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{o} {t:.2f}", (10, 22), 0, .55, (0, 0, 220), 2); A.append(im)
        n = 1920 // w; A += [A[0] * 0] * (-len(A) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(A[i:i + n]) for i in range(0, len(A), n)])); sys.exit()
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (-HILJAA, LOPPU); n = round((t1 - t0) * 24); s0 = max(0, t0); vii = int(round(max(0, -t0) * 1000))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-ss", str(s0), "-t", str(t1 - s0), "-i", str(AANI), "-filter_complex", (f"[1:a]asplit[a][b];[a]atrim=0:{vii / 1000},areverse,asetpts=PTS-STARTPTS,afade=t=in:d=0.5[c];[c][b]concat=n=2:v=0:a=1," if vii else "[1:a]") + f"afade=t=out:st={t1 - t0 - .6}:d=0.6[u]", "-map", "0:v", "-map", "[u]",      # hiljaisuus ennen musiikkia on levyn omaa kohinaa
        "-t", str(t1 - t0), "-c:v", "libx264", "-crf", os.environ.get("CRF", "20"), "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(kuva(t0 + k / 24)[1].tobytes())
    p.stdin.close(); print(n, "ruutua", round(t1 - t0, 2), "s, ffmpeg", p.wait())
