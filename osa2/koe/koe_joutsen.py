"""Koe: kaksi joutsenta tummansinisellä vedellä. -- <uloskansio> [näkymät pilkuin]"""
import math, pathlib, sys, time, traceback
T0 = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(T0.parent), str(T0.parents[2] / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]
ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy
    import numpy as np
    import nayttamo as N
    import paikat as Q
    from otos import Otos
    import joutsen as JO
    t = time.time()
    o = Otos(20.0, 30.0, 24)
    e = -math.pi / 2                                                                       # +x
    j1 = JO.Joutsen(o, lambda q: (-1.2 + .25 * (q - 20), 0.0, e), siemen=1)
    j2 = JO.Joutsen(o, lambda q: (.75 + .25 * (q - 20), 1.1, e - .15), nimi="Joutsen2", siemen=4, koko=.96)
    print(f"rakennus {time.time() - t:.1f} s, kärkiä {[len(x.data.vertices) for x in j1.osat[1:]]}", file=loki)
    w = bpy.data.worlds.new("W"); o.s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .42, .62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    l = bpy.data.lights.new("Aurinko", "SUN"); l.energy, l.color, l.angle = 4.5, (1, .84, .62), .02
    lo = bpy.data.objects.new("Aurinko", l); o.s.collection.objects.link(lo); lo.location = (-6, -7, 3.6); N.kohti(lo, (0, 0, 0))
    Q.taso("vesi", -80, 80, -40, 120, 0, N.aine("Vesi", (.006, .018, .055), .08))
    N.renderi(o.s, (640, 480), 16, liike=False)
    o.s.view_settings.look = "AgX - Base Contrast"
    o.s.render.image_settings.file_format = "JPEG"; o.s.render.image_settings.quality = 95
    N_ = {"profiili": ((-1.0, -6.0, .75), (-1.0, 0, .30), 85, 1), "viisto": ((3.4, -4.6, 1.0), (-.1, .4, .25), 62, 60), "kaukaa": ((0, -25, 1.7), (0, 0, .3), 110, 120),
          "takaa": ((-4.6, -3.6, 1.2), (-.3, .3, .2), 70, 200), "paa": ((.5, -2.6, .85), (-.80, 0, .55), 95, 30), "liike": None}
    k1 = np.argsort(j1.kierto[:, 0]); k2 = np.argsort(j2.kierto[:, 0])
    print("pään kierto", np.round([j1.kierto[k1[0], 0], j1.kierto[k1[-1], 0], j2.kierto[k2[0], 0], j2.kierto[k2[-1], 0]], 2), file=loki)
    for nm, j, r, y in (("kaanto1", j1, k1[0], 0), ("kaanto2", j1, k1[-1], 0), ("kaanto3", j2, k2[0], 1.1), ("kaanto4", j2, k2[-1], 1.1)):
        x = j.rata_xyz[r, 0]; N_[nm] = ((x + .9, y - 3.6, 1.0), (x, y, .32), 85, int(r) + 1)
    for n in (a[1].split(",") if len(a) > 1 else ["profiili", "viisto", "kaukaa"]):
        t = time.time()
        if n == "liike":                                                                   # Vector-passi: joutsenen liike pikseleinä
            p, k, m, r = N_["profiili"]
            c = N.kamera(o.s, p, k, m); o.s.frame_set(60)
            o.s.view_layers[0].use_pass_vector = True
            o.s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
            o.s.render.filepath = str(ulos / "liike.exr"); bpy.ops.render.render(write_still=True)
            import OpenImageIO as oi
            I = oi.ImageInput.open(str(ulos / "liike.exr")); s = I.spec(); X = I.read_image("float"); ch = list(s.channelnames)
            for q in [q for q in ch if "Vector" in q]:
                v = X[..., ch.index(q)]; print(q, "min max", float(v.min()), float(v.max()), "nollasta poikkeavia", int((abs(v) > .05).sum()), file=loki)
            continue
        p, k, m, r = N_[n]
        N.kamera(o.s, p, k, m); o.s.frame_set(r)
        o.s.render.filepath = str(ulos / f"{n}.jpg"); bpy.ops.render.render(write_still=True)
        print(n, f"{time.time() - t:.1f} s", file=loki)
    print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
