"""Käsis ja musiikki rinnakkain: mitä soi ja mitä näkyy samalla hetkellä. Ajetaan aina, kun käsis on kirjoitettu tai muuttunut:
  .venv/Scripts/python.exe osa2/musiikki/rinnan.py          -> build/osa2/rinnan/kohtausNN.txt ja luettelo isoista hetkistä, joilla ei ole omaa kuvaa
Iso hetki (paino 3) ilman kuvaa ei ole automaattisesti vika: se voi osua kuvaan, joka on jo käynnissä. Mutta jokainen katsotaan. Samalla näkyy, missä kohtauksen kovin paikka on ja mitä poika silloin tekee."""
import re
import sys
import numpy as np
import cuet
import levy

RAJA = .6; DT = 128 / 22050


def f(t): return f"{int(t) // 60}:{t % 60:05.2f}"


def main():
    sys.stdout.reconfigure(encoding="utf-8"); ulos = levy.JUURI / "build/osa2/rinnan"; ulos.mkdir(parents=True, exist_ok=True)
    db = np.load(levy.koonti("hetki.npz"))["voima"].astype(float); vo = lambda a: float(np.percentile(db[int(a / DT):int((a + .8) / DT) + 1], 90))
    s = (cuet.OSA2 / "KASIKIRJOITUS.md").read_text(encoding="utf8").split("\n---\n")[0]; T = sorted(cuet.E.values(), key=lambda x: x["t"]); C = [(cuet.aika_cuelle(c), c) for c in cuet.CUET]; ilman = []; iso = 0
    for n, nimi, a, b, c, d, teksti in re.findall(r"^## (\d+)\. (.*?) \((\d+):(\d+)–(\d+):(\d+)\)\n(.*?)(?=^## |\Z)", s, re.M | re.S):
        a, b = int(a) * 60 + int(b), int(c) * 60 + int(d); r = [f"# Kohtaus {n} {nimi} {f(a)}-{f(b)}", "", "## Käsis", teksti.strip(), "", "## Musiikki (paino 3 = jokainen salissa huomaa) ja tarinan hetki samalla rivillä"]; kov = (-99, 0)
        for x in T:
            h = cuet.hetki(x)
            if not a - .3 <= h < b - .3: continue
            q = [k["nimi"] for _, k in C if k["tapahtuma"] == x["id"]]; v = vo(h); kov = max(kov, (v, h)); iso += x["paino"] == 3
            if x["paino"] == 3 and min((abs(t - h) for t, _ in C), default=9) > RAJA: ilman.append((h, n, x))
            r.append(f"{f(h)} [{x['id']}] p{x['paino']} {v:.0f}dB {x['laji']}: {x['mita']} | {x.get('suhde', '')}" + (f"  <<< {', '.join(q)}" if q else ""))
        k = max((z for z in C if z[0] <= kov[1] + .3), key=lambda z: z[0])[1]; print(f"kohtaus {n:>2} kovimmillaan {f(kov[1])} ({kov[0]:.0f} dB): {k['teko'][:110]}"); (ulos / f"kohtaus{int(n):02d}.txt").write_text("\n".join(r), encoding="utf8")
    print(f"\nisoja hetkiä {iso}, ilman omaa kuvaa {len(ilman)}:"); [print(f" {f(h)} k{n} {x['id']} {x['mita'][:110]}") for h, n, x in ilman]


if __name__ == "__main__": main()
