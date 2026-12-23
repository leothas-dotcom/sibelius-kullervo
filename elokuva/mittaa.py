"""Blenderissä: mittaa.py -- <uloskansio> <otokset pilkuin>. Jokaisesta otoksesta 9 kohtaa: läpimenot (lapaisy.raportti), jalan liuku ja leijunta, pään nykäys."""
import importlib, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / os.environ.get("LOKI", "loki.txt"), "w", buffering=1)
import numpy as np
import hahmo, lapaisy as Lp, jarvi
O = importlib.import_module(os.environ.get("ELOKUVA", "demo"))
from otos import Otos
oikea = hahmo.Ihminen.__init__
tehdyt = []
def seuraa(self, *x, **k):
    oikea(self, *x, **k); tehdyt.append(self)
hahmo.Ihminen.__init__ = seuraa
jarvi.maasto = lambda *x, **k: (None, 0)                     # maisema ei vaikuta mittaukseen
for n, t0, t1, fn in O.otokset():
    if a[1] != "kaikki" and n not in a[1].split(","):
        continue
    try:
        tehdyt.clear(); o = Otos(t0, t1, 24); fn(o)
        e0 = getattr(o, "esirulla", (1, 0))[0]
        kohdat = {int(o.n * q) + 1 for q in (.0, .1, .2, .35, .5, .65, .8, .9, .99)}
        viat = []
        kangas = hasattr(o, "esirulla")
        for f in range(e0 if kangas else 1, o.n + 1):
            if kangas or f in kohdat:
                o.s.frame_set(f)
            if f in kohdat:
                for h in tehdyt:
                    for v in Lp.raportti(h, None):
                        viat.append((f, *v))
        for h in tehdyt:
            H = np.asarray(h.P["head"]); nyk = np.abs(np.diff(H, 3, axis=0)).max() if len(H) > 4 else 0
            liuku = []
            for p in "LR":
                X = np.asarray(h.P[f"toe2-1.{p}"]); m = X[1:, 2] < X[:, 2].min() + .015; s = np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1) * 24
                liuku.append(round(float(np.percentile(s[m], 90)) if m.any() else 0, 2))
            print(n, "läpimenot:", viat or "EI YHTÄÄN", "| jalan liuku m/s (p90)", liuku, "| pään nykäys", round(float(nyk), 4), file=loki)
    except Exception:
        print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
print("VALMIS", file=loki)
