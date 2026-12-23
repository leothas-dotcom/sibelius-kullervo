import sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
loki = open(Path(a[0]) / "loki.txt", "w", buffering=1)
try:
    import numpy as np, bpy, jarvi as J, ranta as RA, alku as AL
    from otos import Otos
    J.maasto = lambda *x, **k: (None, 0)
    AL.DE.nayttele = lambda o, h, e, *x, **k: h.esita(e, o.ruudut)
    n, t0, t1, fn = next(x for x in AL.otokset() if x[0] == a[1]); o = Otos(t0, t1, 24); fn(o)
    i = o.n // 2; o.s.frame_set(int(o.ruudut[i])); [f(o.t[i], i) for f in o.paivitykset]
    p = o.kP[i]; print("kamera", p.round(2), "maa kameran alla", RA.korkeus(p[0], p[1])[0], "linssi", o.kL[i], file=loki)
    print("pyora", bpy.data.objects["pyora"].matrix_world.translation, file=loki)
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get(); q = o.kam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); print("suunta", q, "valotus", o.s.view_settings.exposure, file=loki)
    x = Vector(p); 
    for _ in range(5):
        h = o.s.ray_cast(dg, x, q); print("osuma", h[0], h[4].name if h[4] else None, (h[1] - Vector(p)).length if h[0] else None, file=loki)
        if not h[0]: break
        x = h[1] + q * .01
    print("lahin kohde", sorted((round((Vector(p) - ob.matrix_world.translation).length, 1), ob.name) for ob in o.s.objects if ob.type == "MESH")[:6], file=loki)
    print("VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
