"""Blenderissä: kodinvalo.py -- <ulos.json> <moduuli:otos,otos> ...   Missä kohdassa valmista kuvaa kodin ikkuna näkyy veden takana: (x, y, näkyykö, etäisyys) otoksen ruuduille. Ei renderöi mitään.
Valo on yksi paikka maailmassa: alun järvellä Kolin rannassa, penkereellä sivulla veden takana. Kamera, rungot ja hän itse peittävät sen oikein, koska näkyvyys lasketaan säteellä."""
import importlib
import json
import math
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from otos import Otos

SUUNTA = {"alku": -5.0, "harju": float(os.environ.get("SUUNTA", -21))}                                                     # asteina +y:stä oikealle
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0])
ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
R, KOHTA, KAM = {}, {}, {}                                                                  # KAM = otoksen kamera joka neljännellä ruudulla: muun paikan voi laskea jälkikäteen ilman Blenderiä (leikkaus_kuva.projisoi)


def ranta(s, dg, suunta, alku):
    """Ensimmäinen kiinteä ranta vähintään 500 metrin päässä: siihen talo rakennetaan."""
    k = math.radians(suunta)
    p, d = Vector(alku), Vector((math.sin(k), math.cos(k), 0))
    for z in (1.2, 2.5, 4.0, 7.0, 12.0):
        q = s.ray_cast(dg, Vector((p.x, p.y, z)) + d * 500, d, distance=7000)
        if q[0]:
            return q[1] - d * 6 + Vector((0, 0, 1.5)), q[4].name
    return p + d * 1500 + Vector((0, 0, 3)), "arvio"


for q in a[1:]:
    mo, nimet = q.split(":")
    M = importlib.import_module(mo)
    for n, t0, t1, fn in M.otokset():
        if n not in nimet.split(","):
            continue
        try:
            o = Otos(t0, t1, 24)
            fn(o)
            s = o.s
            w = "alku" if mo in ("alku", "kotiin") else "kartta" if n == "s02" else mo
            out = []
            for i in range(0, o.n, 4):
                s.frame_set(int(o.ruudut[i]))
                for f in o.paivitykset:
                    f(o.t[i], i)
                dg = bpy.context.evaluated_depsgraph_get()
                if n == "s02" and w not in KOHTA:                                          # kartta: lähtöpaikka
                    import saumat as SA
                    q = SA.paikka(SA.matkalla(np.array([t0]))).ravel()
                    KOHTA[w] = Vector((float(q[0]), float(q[1]), 0.0))
                    print("reitin alku", q, file=loki)
                if w not in KOHTA:
                    KOHTA[w], mika = ranta(s, dg, SUUNTA.get(w, 0), (0, 0, 0))
                    print("valo", w, tuple(round(x, 1) for x in KOHTA[w]), mika, file=loki)
                L = KOHTA[w]
                KAM.setdefault(n, []).append([i, *(round(q, 6) for r in s.camera.matrix_world for q in r), s.camera.data.lens, s.camera.data.sensor_width, s.camera.data.shift_x, s.camera.data.shift_y])
                s.render.resolution_x, s.render.resolution_y = 960, 480
                c = world_to_camera_view(s, s.camera, L)
                k = s.camera.matrix_world.translation
                e = (L - k).length
                h = s.ray_cast(dg, k, (L - k).normalized(), distance=e - 40)
                out.append((i, round(c.x, 5), round(1 - c.y, 5), int(c.z > 0 and not h[0]), round(e, 1)))
            R[n] = out
            print(n, "kuvassa", sum(0 < x < 1 and 0 < y < 1 for _, x, y, _, _ in out), "näkyy", sum(v and 0 < x < 1 and 0 < y < 1 for _, x, y, v, _ in out), "/", len(out), out[0], out[-1], file=loki)
        except Exception:
            print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
json.dump(R, open(ulos / "valo.json", "w"))
json.dump(KAM, open(ulos / "kamerat.json", "w"))
print("VALMIS", file=loki)
