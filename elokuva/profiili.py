"""Blenderissä: profiili.py -- <uloskansio> <otos> <LxK> <näytteet> [ruutuja]. Mihin ruudun renderöintiaika menee: vaiheet Cyclesin tilariveistä."""
import importlib, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
import bpy
O = importlib.import_module(os.environ.get("ELOKUVA", "demo"))
from otos import Otos
try:
    n, t0, t1, fn = next(x for x in O.otokset() if x[0] == a[1])
    o = Otos(t0, t1, 24); fn(o)
    exec(os.environ.get("KOE", ""))                                  # kokeiltava muutos ilman koodin muokkausta
    rivit = []
    bpy.app.handlers.render_stats.append(lambda *x: rivit.append((time.time(), str(x[0]))))
    K, R = tuple(int(x) for x in a[2].split("x")), int(a[4]) if len(a) > 4 else 3
    for k in range(R):
        i = o.n // 2 + k
        rivit.clear(); s = time.time()
        o.renderoi(ulos, K, int(a[3]), vain=[i])
        e = time.time(); v = {}
        ajat = [(s, "ruudun päivitys")] + rivit + [(e, "")]
        for (x, r), (y, _) in zip(ajat, ajat[1:]):
            r = r.split("|")[-1].strip() if "|" in r else r
            r = " ".join(w for w in r.split() if not any(c.isdigit() for c in w))[:60]
            v[r] = v.get(r, 0) + y - x
        print(f"{n} ruutu {i}: {e - s:.1f} s", {q: round(w, 2) for q, w in sorted(v.items(), key=lambda x: -x[1])[:9]}, file=loki)
    print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
