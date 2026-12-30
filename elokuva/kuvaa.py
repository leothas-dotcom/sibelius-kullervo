"""Blenderissä: kuvaa.py -- <uloskansio> <otokset pilkuin> <LxK> <näytteet> <väli> [osuudet pilkuin = vain nämä kohdat 0..1]"""
import sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
import json, os
loki = open(ulos / os.environ.get("LOKI", "loki.txt"), "w", buffering=1)
import importlib
try:
    O = importlib.import_module(os.environ.get("ELOKUVA", "demo"))
except Exception:                                                # muuten Blender sulkeutuu hiljaa
    print("VIRHE osassa: otoslistaa ei voi ladata", traceback.format_exc(), file=loki); raise
from otos import Otos
json.dump([[n, t0, t1] for n, t0, t1, _ in O.otokset()], open(ulos / "otokset.json", "w"))
koko = tuple(int(x) for x in a[2].split("x")); nayte, vali = int(a[3]), int(a[4])
osuudet = [float(x) for x in a[5].split(",")] if len(a) > 5 else None
virhe = False
LAHI = os.environ.get("LAHI")                                    # suurennos: LAHI=wrist.L,0.6[,kulma asteina]
import hahmo as H_
hahmot, alku_ = [], H_.Ihminen.__init__
def init_(self, *x, **k):
    alku_(self, *x, **k); hahmot.append(self)
H_.Ihminen.__init__ = init_
def suurenna(o):
    import numpy as np
    q = LAHI.split(","); P = np.asarray(hahmot[-1].P[q[0]]); d = float(q[1]); a = np.radians(float(q[2]) if len(q) > 2 else 0)
    v = np.array([d * np.sin(a), -d * np.cos(a), d * .15])
    for ob in [x for x in o.s.objects if x.type == "CAMERA"]:
        o.s.collection.objects.unlink(ob)
    o.paivitykset.pop() if o.paivitykset else None
    o.kamera(lambda t, i: (P[i] + v, P[i], 50), None, keinu=0)
    import nayttamo as N_
    N_.valo(o.s, tuple(P[0] + v * 2 + [.4, 0, .6]), tuple(P[0]), 30, 1.5, (1, .95, .9))
omat = dict(x.split("@") for x in a[1].split(",") if "@" in x)          # esim. 18@0.02:0.1 = vain nämä kohdat tästä otoksesta
a[1] = ",".join(x.split("@")[0] for x in a[1].split(","))
for n, t0, t1, fn in O.otokset():
    if a[1] != "kaikki" and n not in a[1].split(","):
        continue
    if osuudet is not None and "KERROS" not in os.environ and os.environ.get("JATKA"):             # kuvat, jotka ovat jo tallessa, ohitetaan
        jo = lambda q: (ulos / f"{n}_{round(q * 1000):03d}.jpg").exists()
        omat[n] = ":".join(str(q) for q in ([float(x) for x in omat[n].split(":")] if n in omat else osuudet) if not jo(q))
        if not omat[n]:
            continue
    try:
        t = time.time(); o = Otos(t0, t1, 24); fn(o)
        o.s.cycles.use_auto_tile = False                          # 4K yhtenä laattana: laatoitus kirjoittaisi väliaikaisia tiedostoja C-levylle
        if LAHI: suurenna(o)
        for q_ in [x for x in os.environ.get("PIILO", "").split(",") if x]:             # vianhaku: kappaleet, joiden nimessä on tämä, piiloon
            for ob in o.s.objects:
                if q_.lower() in ob.name.lower(): ob.hide_render = True; print("piilossa", ob.name, file=loki)
        if os.environ.get("KERROS"):
            import valokerros
            if not valokerros.passiksi(o):
                print("ei railoja:", n, file=loki); continue
        k = ulos / (n if osuudet is None else ""); k.mkdir(exist_ok=True)
        rak = time.time() - t
        if osuudet is None:
            g, m = (int(x) for x in os.environ.get("OSA", "1/1").split("/"))       # OSA=2/3: otoksen keskimmäinen kolmannes, kun yksi otos jaetaan rinnakkaisille Blendereille
            r = list(range(0, o.n, vali)); r = r[len(r) * (g - 1) // m:len(r) * g // m]
            if os.environ.get("VAIN"):                                              # VAIN=1,3,5: vain nämä ruudut (yovahti.py, VALIT=1)
                import nayttamo as N_
                r = [i for i in map(int, os.environ["VAIN"].split(",")) if i < o.n and not N_.ehja(k / f"{i:05d}{getattr(o, 'paate', '.jpg')}")]
                if r:
                    o.renderoi(k, koko, nayte, 1, loki=loki, vain=r)
            else:
                o.renderoi(k, koko, nayte, vali, r[0], r[-1] + 1)
        else:
            for q in ([float(x) for x in omat[n].split(':')] if n in omat else osuudet):
                i = min(o.n - 1, int(q * o.n)); o.renderoi(ulos, koko, nayte, vain=[i]); pa = getattr(o, "paate", ".jpg"); (ulos / f"{i:05d}{pa}").replace(ulos / f"{n}_{round(q * 1000):03d}{pa}")
        import liike as _M
        for q in _M.VIESTIT: print(n, q, file=loki)
        _M.VIESTIT.clear()
        print(f"otos {n} {t0:.2f}-{t1:.2f} rakennus {rak:.1f} s, yhteensä {time.time() - t:.1f} s", file=loki)
    except Exception:
        virhe = True; print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
print("VIRHE osassa" if virhe else "VALMIS", file=loki)
