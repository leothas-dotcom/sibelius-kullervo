"""Blenderissä: kaikkien jaksojen otokset ja ajat -> otokset_kaikki.json"""
import sys, json, importlib, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]; loki = open(Path(a[0]) / "loki.txt", "w", buffering=1); out = {}
for m in ("alku", "metsa", "harju", "paluu", "koti"):
    try: out[m] = [(n, t0, t1) for n, t0, t1, _ in importlib.import_module(m).otokset()]
    except Exception: print("OTOSVIRHE", m, traceback.format_exc(), file=loki)
json.dump(out, open(Path(a[0]) / "otokset_kaikki.json", "w")); print("VALMIS", {k: len(v) for k, v in out.items()}, file=loki)
