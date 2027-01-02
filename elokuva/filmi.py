"""Filmilaboratorio: valmiit ruudut kehitetään kuin filmi. Ei vaadi uutta renderöintiä, joten ilmettä voi säätää minuuteissa.
filmi.py ruudut ulos [otos,otos...]   |   filmi.py kuva.jpg ulos.jpg metsa      (yksi kuva)
Kehitys: valojen pehmeä hehku ja lämmin reunus (halaatio), paikallinen kontrasti, värit aaltoa kohti, vinjetti, hieno rae. Mikään ei liiku eikä välky: ainoastaan rae elää."""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F

L = "cuda" if torch.cuda.is_available() else "cpu"
# varjot ja valot: sävy (lisätään), kontrasti, kylläisyys, hehku, halaatio, valotus
ILMEET = {
    "ilta": dict(varjo=(-.010, .000, .022), valo=(.030, .008, -.024), kontrasti=1.10, kylla=1.08, hehku=.16, hala=.10, valotus=1.00),
    "metsa": dict(varjo=(-.022, .008, .022), valo=(.030, .012, -.030), kontrasti=1.26, kylla=1.10, hehku=.18, hala=.12, valotus=.90),
    "yo": dict(varjo=(-.008, .003, .020), valo=(.034, .010, -.026), kontrasti=1.16, kylla=1.05, hehku=.22, hala=.16, valotus=1.08),
    "aamu": dict(varjo=(-.012, .004, .024), valo=(.030, .012, -.030), kontrasti=1.16, kylla=1.12, hehku=.26, hala=.10, valotus=.94),
    "jaa": dict(varjo=(-.010, .004, .018), valo=(.020, .010, -.014), kontrasti=1.16, kylla=1.10, hehku=.22, hala=.14, valotus=1.04),
    "kartta": dict(varjo=(0, 0, .004), valo=(.010, .004, -.006), kontrasti=1.04, kylla=1.05, hehku=.42, hala=.16, valotus=1.04),
}


UUDET = {"t02": "ilta", "t02b": "ilta", "t03": "ilta", "t05": "ilta", "t01": "ilta", "t04": "ilta", "t08": "ilta", "t07": "metsa", "t07b": "metsa", "t09": "metsa", "t06": "metsa", "t12": "yo", "t13": "aamu", "t14": "aamu", "t15a": "aamu", "t15n": "jaa", "t15": "jaa", "t15b": "jaa", "t15c": "jaa", "t15d": "jaa", "t16": "jaa"}      # version 8 uudet kuvat (kotiin.py): sama sävy kuin viereisissä vanhoissa


def ilme(n):
    if n in UUDET:
        return UUDET[n]
    if n[0] == "s" or n in ("p03b", "p04"):
        return "kartta"
    if n in ("y19", "y20", "y20b", "y21", "y22", "v01", "v01b", "p01", "p01b", "p02", "p02b", "p03", "p14", "p14k"):                   # aurinko ja kesämuisto
        return "aamu"
    return {"a": "ilta", "m": "metsa", "y": "yo", "p": "jaa", "d": "jaa", "k": "jaa"}.get(n[0], "ilta")


LIUKU = {}                                                                                                    # otos: (ilme, ilme, alku, loppu), jos sävy vaihtuu otoksen sisällä (osuudet otoksesta)


def ilmeet(n, osuus):
    """Otoksen filmisävy; siirtymäotoksissa kahden ilmeen välistä."""
    if n not in LIUKU:
        return ILMEET[ilme(n)]
    a, b, x, y = LIUKU[n]
    u = float(np.clip((osuus - x) / (y - x), 0, 1))
    u = u * u * (3 - 2 * u)
    s = lambda p, q: tuple(s(i, j) for i, j in zip(p, q)) if isinstance(p, tuple) else p * (1 - u) + q * u
    return {k: s(ILMEET[a][k], ILMEET[b][k]) for k in ILMEET[a]}


def sumenna(x, s):
    """Nopea Gaussin sumennus: isot säteet pienennetyssä kuvassa."""
    p = max(1, int(s // 6))
    y = F.avg_pool2d(x, p) if p > 1 else x
    s = s / p
    r = int(3 * s) + 1
    k = torch.exp(-.5 * (torch.arange(-r, r + 1, device=x.device, dtype=x.dtype) / s) ** 2)
    k = (k / k.sum()).view(1, 1, 1, -1)
    y = F.conv2d(F.pad(y.view(-1, 1, *y.shape[2:]), (r, r, 0, 0), mode="replicate"), k)
    y = F.conv2d(F.pad(y, (0, 0, r, r), mode="replicate"), k.transpose(2, 3))
    y = y.view(x.shape[0], x.shape[1], *y.shape[2:])
    return F.interpolate(y, x.shape[2:], mode="bilinear", align_corners=False) if p > 1 else y


@torch.no_grad()
def kehita(x, q, siemen):
    """x: (n, 3, h, w) RGB 0-1."""
    sk = x.shape[3] / 1920
    w = torch.tensor([.2126, .7152, .0722], device=x.device).view(1, 3, 1, 1)
    li = x.clamp(0, 1) ** 2.2 * q["valotus"]
    y = (li * w).sum(1, keepdim=True)
    kir = li * ((y - .42) / .5).clamp(0, 1) ** 1.5
    he = sumenna(kir, 10 * sk) * .5 + sumenna(kir, 36 * sk) * .32 + sumenna(kir, 110 * sk) * .18
    li = li + q["hehku"] * he * (1 - li).clamp(0, 1)
    ha = (sumenna((kir * w).sum(1, keepdim=True), 15 * sk) - (kir * w).sum(1, keepdim=True) * .6).clamp(0, 1)
    li = li + q["hala"] * ha * torch.tensor([1.0, .34, .10], device=x.device).view(1, 3, 1, 1)
    v = li.clamp(1e-5, 4) ** (1 / 2.2)
    y = (v * w).sum(1, keepdim=True)
    # paikallinen kontrasti: muodot erottuvat, reunoihin ei synny haloa
    pa = sumenna(y, 42 * sk)
    v = v * (1 + .30 * (y - pa).clamp(-.14, .14) / (y + .12))
    # filmin käyrä: pehmeä varpa ja olka
    k = q["kontrasti"]
    v = v.clamp(0, 1.6)
    v = torch.where(v < .42, .42 * (v / .42) ** k, 1 - (1 - .42) * ((1.05 - v).clamp(0) / (1.05 - .42)) ** (1.0 + .55 * (k - 1)) + .0)
    y = (v * w).sum(1, keepdim=True)
    v = y + (v - y) * (q["kylla"] + .10 * (1 - ((v - y).abs().amax(1, keepdim=True) * 4).clamp(0, 1)))
    s, h = (1 - y / .55).clamp(0, 1) ** 1.2, ((y - .45) / .55).clamp(0, 1)
    t = lambda c: torch.tensor(c, device=x.device, dtype=x.dtype).view(1, 3, 1, 1)
    v = v + t(q["varjo"]) * 1.6 * s * (y * 8).clamp(0, 1) + t(q["valo"]) * 1.4 * h
    # vinjetti
    H, W = x.shape[2:]
    yy, xx = torch.meshgrid(torch.linspace(-1, 1, H, device=x.device), torch.linspace(-1, 1, W, device=x.device), indexing="ij")
    v = v * (1 - .16 * ((xx ** 2 * .8 + yy ** 2 * .6) ** 1.3).clamp(0, 1))
    # terävyys ja rae: suhteessa kuvaan samat kaikissa ko'oissa. Hyväksytty ilme on 960 pisteen kuvasta, joten rae tehdään aina siinä koossa ja suurennetaan (Niko 27.12.2026: karkea tyyli on lopullinen tyyli)
    v = v + .35 * (v - sumenna(v, max(.8 * max(1.0, W / 960), 1.1 * sk)))
    out = []
    pw = min(W, 960)
    for i in range(v.shape[0]):
        g = torch.Generator(device=x.device).manual_seed(int(siemen[i]))
        r = torch.randn((1, 1, H * pw // W, pw), generator=g, device=x.device)
        r = sumenna(r, .7) * 1.9
        if pw < W:
            r = F.interpolate(r, (H, W), mode="bicubic", align_corners=False)
        yl = (v[i:i + 1] * w).sum(1, keepdim=True)
        out.append(v[i:i + 1] + r * .0085 * (1 - (2 * yl - .8).abs().clamp(0, 1) * .7))
    return torch.cat(out).clamp(0, 1)


def lue(f):
    return torch.from_numpy(cv2.imread(str(f))[..., ::-1].copy()).to(L).permute(2, 0, 1)[None].float() / 255


def _virta(a, b):
    g = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    return cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(a), g(b), None)


def vakaa(ff, i, s=.035):
    """Ruutu, josta värinä on poissa: kohinanpoisto arvaa hiukset ja oksat joka ruudulla vähän eri tavalla. Naapuriruudut (±2) siirretään liikkeen mukana päälle ja keskiarvoistetaan vain siellä, missä ne ovat samaa kuvaa (ero < s). Välke putoaa kolmasosaan, terävyys säilyy."""
    a = cv2.imread(str(ff[i]))
    h, w = a.shape[:2]
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    af = a.astype(np.float32) / 255
    ka, pa = af.copy(), np.ones((h, w), np.float32)
    for k in (-2, -1, 1, 2):
        if 0 <= i + k < len(ff):
            b = cv2.imread(str(ff[i + k])); v = _virta(a, b)
            q = cv2.remap(b.astype(np.float32) / 255, X + v[..., 0], Y + v[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            p = np.exp(-(cv2.GaussianBlur(np.abs(q - af).max(2), (0, 0), 1.6) / s) ** 2) * (1.0 if abs(k) == 1 else .7)
            ka += q * p[..., None]; pa += p
    return torch.from_numpy((ka / pa[..., None]).clip(0, 1)[..., ::-1].copy()).to(L).permute(2, 0, 1)[None]


def kirjoita(f, x):
    cv2.imwrite(str(f), (x.permute(1, 2, 0).cpu().numpy()[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])


if __name__ == "__main__":
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    if a.is_file():
        kirjoita(b, kehita(lue(a), ILMEET[sys.argv[3]], [1])[0])
        sys.exit()
    b.mkdir(parents=True, exist_ok=True)
    shutil.copy(a / "otokset.json", b / "otokset.json")
    kuvat = [f for f in sorted(a.glob("osa*/*_[0-9]*.jpg")) if not f.name.startswith("osa_")]       # luonnoskuvat (luonnoskuvat.sh): osaN/otos_kohta.jpg
    for f in kuvat:
        g = b / f.parent.name / f.name
        if g.exists() and g.stat().st_mtime > f.stat().st_mtime:
            continue
        g.parent.mkdir(exist_ok=True)
        kirjoita(g, kehita(lue(f), ILMEET[ilme(f.stem.rsplit("_", 1)[0])], [1])[0])
    if kuvat:
        print("kehitetty", len(kuvat), "kuvaa")
        sys.exit()
    vain = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    n = 0
    for nm, *_ in json.load(open(a / "otokset.json")):
        if not (a / nm).is_dir() or (vain and nm not in vain):
            continue
        (b / nm).mkdir(exist_ok=True)
        kaikki = sorted((a / nm).glob("[0-9]*.jpg"))
        vali = len(kaikki) > 1 and int(kaikki[1].stem) - int(kaikki[0].stem)                             # karkeassa (joka toinen ruutu) ei tasoiteta
        ff = [f for f in kaikki if vain or not (b / nm / f.name).exists() or (b / nm / f.name).stat().st_mtime < f.stat().st_mtime]      # vain uudet ruudut
        er = 1 if nm in LIUKU or (kaikki and cv2.imread(str(kaikki[0])).shape[1] > 1920) else 4                      # iso kuva yksi kerrallaan: neljä täyttäisi näytönohjaimen muistin
        loppu = max(1, int(kaikki[-1].stem)) if kaikki else 1
        for i in range(0, len(ff), er):
            with ThreadPoolExecutor(4) as ex:
                x4 = list(ex.map(lambda f: vakaa(kaikki, kaikki.index(f)) if vali == 1 else lue(f), ff[i:i + er]))
            o = kehita(torch.cat(x4), ilmeet(nm, int(ff[i].stem) / loppu), [hash((nm, int(f.stem))) % 2 ** 31 for f in ff[i:i + er]])
            for f, x in zip(ff[i:i + er], o):
                kirjoita(b / nm / f.name, x)
            n += len(o)
    print("kehitetty", n, "ruutua")
