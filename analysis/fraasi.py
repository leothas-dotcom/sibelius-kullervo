r"""Fraasin kaaret äänestä kuvan valoa varten: .venv\Scripts\python.exe analysis\fraasi.py kullervo1

Lukee   build/<levytys>/ohjaus (äänekkyys, keski- ja yläkaista), annotations/iskut_, ajat_ ja teemat_<levytys>.json
Kirjoittaa annotations/fraasi_<levytys>.json (GENEROITU, ei muokata käsin):
  kaaret  [alku, huippu, loppu, voima 0-1]: 2-6 s:n vedot peräkkäin. Rajat osuvat puolinuotille tai oppaan ankkuriin siellä, missä sointi notkahtaa
          tai melodian fraasi vaihtuu (dynaaminen ohjelmointi); huippu on kaaren soivin kohta tai oppaan nimeämä huippu.
Jousille ei ole omaa tasokanavaa (soitin.jouset_arco on läsnäolon todennäköisyys, ei voima), joten taso mitataan jousten sointialueelta."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter1d

J = Path(__file__).resolve().parent.parent
LYHIN, PISIN, TAVALLINEN = 2.0, 6.0, 4.0


def taso(n, s=.35):
    """Jousten sointialueen voima 0-1, tasoitettu niin, ettei yksittäinen lyönti näy. -> (kehyksiä sekunnissa, taso)"""
    o = json.load(open(J / "build" / n / "ohjaus.json", encoding="utf8"))
    x = np.fromfile(J / "build" / n / "ohjaus.f32", np.float32).reshape(-1, o["kanavia"]).astype(float)
    i = {k["nimi"]: q for q, k in enumerate(o["kanavat"])}
    return o["fps"], gaussian_filter1d(.5 * x[:, i["orkesteri_aanekkyys"]] + .25 * x[:, i["keski"]] + .25 * x[:, i["korkea"]], s * o["fps"])


def main(n):
    lue = lambda f: json.load(open(J / "annotations" / f"{f}_{n}.json", encoding="utf8"))
    fps, e = taso(n)
    loppu = (len(e) - 1) / fps
    A = lue("ajat")["ajat"]
    ank = sorted({v["t"] for v in A.values()})
    huiput = np.array([v["t"] for k, v in A.items() if "huippu" in k and not k.endswith(("nousu", "laskee"))])       # oppaan huipuissa kaari on ylimmillään, ei vaihdu
    melodia = np.array([[f["alku"], f["luotettavuus"]] for f in lue("teemat")["fraasit"]])
    i = np.arange(1, len(e) - 1)
    notkot = i[(e[i] < e[i - 1]) & (e[i] <= e[i + 1])] / fps
    rajat = [ank[0]]
    puolet = sorted(lue("iskut")["puolitahdit"].values())
    for t in sorted([*ank, *puolet, *notkot, *np.arange(puolet[-1] + 1, loppu, 1.0), loppu]):              # tahtikartan jälkeen rajat löytyvät notkahduksista (varalla sekunnin välein)
        if t - rajat[-1] > .12:
            rajat.append(t)
    r = np.array(rajat)
    h = int(1.6 * fps)
    notko = np.minimum(np.roll(maximum_filter1d(e, h), h // 2), np.roll(maximum_filter1d(e, h), -h // 2)) - e   # paljonko sointi on ympäristöään alempana
    hyva = 14 * np.interp(r, np.arange(len(e)) / fps, notko) + .5 * np.array([min(abs(t - a) for a in ank) < .05 for t in r])
    hyva += np.array([max(q * max(0, 1 - abs(t - a) / .5) for a, q in melodia) for t in r])
    hyva -= np.array([4 * (np.abs(huiput - t).min() < 1.2) for t in r])
    S, E = np.full(len(r), -1e9), np.zeros(len(r), int)
    S[0] = 0
    for k in range(1, len(r)):
        d = r[k] - r[:k]
        p = S[:k] + hyva[k] - 1.0 * (np.log(d / TAVALLINEN) / .4) ** 2 - 1e3 * ((d < LYHIN) | (d > PISIN))
        E[k] = int(p.argmax()); S[k] = p[E[k]]
    k, ketju = len(r) - 1, [len(r) - 1]
    while k:
        k = E[k]; ketju.append(k)
    b = r[ketju[::-1]]
    lo, hi = (gaussian_filter1d(f(e, fps * 24), fps * 3) for f in (minimum_filter1d, maximum_filter1d))
    kaaret = []
    for a, c in zip(b[:-1], b[1:]):
        u = np.linspace(.32, .70, 60)
        x = np.interp(a + u * (c - a), np.arange(len(e)) / fps, e)
        q = a + u * (c - a)
        h = float(q[int((x - .25 * (u - .5) ** 2 + .3 * (np.abs(q[:, None] - huiput - .4).min(1) < .4)).argmax())])
        j = int(h * fps)
        kaaret.append([round(float(a), 3), round(h, 3), round(float(c), 3), round(float(.35 + .65 * np.clip((e[j] - lo[j]) / (hi[j] - lo[j] + .05), 0, 1)), 2)])
    ulos = {"_ohje": "GENEROITU (analysis/fraasi.py), ei muokata käsin. kaaret: [alku s, huippu s, loppu s, voima 0-1].", "levytys": n}
    s = json.dumps(ulos, ensure_ascii=False, indent=1)[:-2] + ',\n "kaaret": [\n  ' + ",\n  ".join(map(json.dumps, kaaret)) + "\n ]\n}\n"
    (J / "annotations" / f"fraasi_{n}.json").write_text(s, encoding="utf8")
    d = np.diff(b)
    print(f"kaaria {len(d)}, pituus {d.min():.1f}-{d.max():.1f} s, keskimäärin {d.mean():.1f} s")
    return kaaret


if __name__ == "__main__":
    print(*[q for q in main(sys.argv[1] if len(sys.argv) > 1 else "kullervo1") if q[0] < 67], sep="\n")
