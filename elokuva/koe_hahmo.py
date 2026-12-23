"""Hahmokoe: kasvot, puolikuva ja koko keho kolmessa asennossa."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, numpy as np
import nayttamo as N, keho as K, hahmo as H
ulos = Path(sys.argv[sys.argv.index("--") + 1]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    s = N.tyhjenna(); N.renderi(s, (900, 900), 48, liike=False)
    t0 = time.time(); k = H.Hahmo(savi=.8); print("rakennus %.1f" % (time.time() - t0), file=loki)
    me = bpy.data.meshes.new("l"); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    l = bpy.data.objects.new("l", me); s.collection.objects.link(l); me.materials.append(N.aine("lattia", (.05, .045, .045), .45))
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .016, .026, 1)
    kam = N.kamera(s, (0, -6, 1.3), (0, 0, .95), 85)
    v = [N.valo(s, (2.6, -2.6, 3.2), (0, 0, 1.2), 260, 1.2, (1, .86, .70)), N.valo(s, (-2.8, 2.4, 2.6), (0, 0, 1.2), 420, .8, (.45, .62, 1)), N.valo(s, (2.2, 2.8, 2.2), (0, 0, 1.3), 160, .6, (1, .6, .3))]
    for i, (b, t, su, osa) in enumerate([("05_02", 1.2, .3, "kasvot"), ("56_03", 16, .2, "puoli"), ("49_09", 7, 0, "koko"), ("49_10", 5, .3, "koko"), ("05_02", 4, -.3, "puoli"), ("91_14", 8, 2.9, "kasvot")]):
        r = np.arange(t * 120.0 - 100, t * 120.0 + 1, 5)
        G, L, _ = K.siirra(b, k.luut, r)
        n = len(r); k.liiku(np.arange(1, n + 1), G, L, suunta=su, keskita=L[-1])
        s.frame_set(n)
        p = k.P["head"][-1]; q = k.lantio[-1]
        if osa == "kasvot": kam.location = p + np.array([.35, -1.5, .10]); N.kohti(kam, p + np.array([0, 0, .06]))
        elif osa == "puoli": kam.location = np.array([.9, -3.6, 1.5]); N.kohti(kam, (p + q) / 2 + np.array([0, 0, .1]))
        else: kam.location = np.array([1.2, -6.2, 1.1]); N.kohti(kam, (0, 0, .95))
        s.render.filepath = str(ulos / f"{i}_{b}_{osa}.png")
        t1 = time.time(); bpy.ops.render.render(write_still=True); print(b, osa, "%.1f s" % (time.time() - t1), file=loki)
    print("VALMIS", file=loki)
except Exception:
    import traceback; print("VIRHE", traceback.format_exc(), file=loki)
