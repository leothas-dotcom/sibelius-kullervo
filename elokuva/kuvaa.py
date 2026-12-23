"""Blenderissä: kuvaa.py -- <uloskansio> <otokset pilkuin> <LxK> <näytteet> <väli> [osuudet pilkuin = vain nämä kohdat 0..1]"""
import sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
import json, os
loki = open(ulos / os.environ.get("LOKI", "loki.txt"), "w", buffering=1)
import otokset as O
from otos import Otos
json.dump([[n, t0, t1] for n, t0, t1, _ in O.otokset()], open(ulos / "otokset.json", "w"))
koko = tuple(int(x) for x in a[2].split("x")); nayte, vali = int(a[3]), int(a[4])
osuudet = [float(x) for x in a[5].split(",")] if len(a) > 5 else None
virhe = False
omat = dict(x.split("@") for x in a[1].split(",") if "@" in x)          # esim. 18@0.02:0.1 = vain nämä kohdat tästä otoksesta
a[1] = ",".join(x.split("@")[0] for x in a[1].split(","))
for n, t0, t1, fn in O.otokset():
    if a[1] != "kaikki" and n not in a[1].split(","):
        continue
    try:
        t = time.time(); o = Otos(t0, t1, 24); fn(o)
        k = ulos / (n if osuudet is None else ""); k.mkdir(exist_ok=True)
        rak = time.time() - t
        if osuudet is None:
            o.renderoi(k, koko, nayte, vali)
        else:
            for q in ([float(x) for x in omat[n].split(':')] if n in omat else osuudet):
                i = min(o.n - 1, int(q * o.n)); o.renderoi(ulos, koko, nayte, vain=[i]); (ulos / f"{i:05d}.jpg").replace(ulos / f"{n}_{int(q * 100):02d}.jpg")
        print(f"otos {n} {t0:.2f}-{t1:.2f} rakennus {rak:.1f} s, yhteensä {time.time() - t:.1f} s", file=loki)
    except Exception:
        virhe = True; print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
print("VIRHE osassa" if virhe else "VALMIS", file=loki)
