"""Koe: siirtyykö oikea liike kehoon uskottavasti? Neutraali savi, monta liikettä, yksi kuva kustakin."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, numpy as np
import nayttamo as N, keho as K
ulos = Path(sys.argv[sys.argv.index("--") + 1]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    s = N.tyhjenna(); N.renderi(s, (480, 480), 24, liike=False)
    k = N.Kullervo()
    k.ob.data.materials.append(N.aine("savi", (.42, .30, .23), .75))
    me = bpy.data.meshes.new("l"); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    l = bpy.data.objects.new("l", me); s.collection.objects.link(l); me.materials.append(N.aine("lattia", (.12, .12, .13), .5))
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .06, .08, 1)
    kam = N.kamera(s, (0, -6, 1.3), (0, 0, .95), 50)
    v = [N.valo(s, (3, -3, 4), (0, 0, 1), 450, 1.5), N.valo(s, (-3.5, 2.5, 3), (0, 0, 1), 500, 1.0, (.6, .75, 1))]
    otot = [("05_02", 1.5), ("05_02", 4), ("05_12", 5), ("05_18", 7), ("49_09", 7), ("49_10", 5), ("49_22", 5), ("91_14", 8), ("91_33", 8), ("56_03", 16),
            ("56_03", 34), ("17_08", 12), ("111_06", 1), ("90_16", 3), ("82_05", 8), ("81_05", 5)]
    t0 = time.time()
    for i, (b, t) in enumerate(otot):
        r = np.array([t * 120.0, t * 120.0 + 5])
        G, H, _ = K.siirra(b, k.luut, r)
        k.liiku([1, 2], G, H, keskita=H[0])
        s.frame_set(1)
        z = k.lantio[0][2]
        kam.location = (1.2, -4.3, 1.15); N.kohti(kam, (0, 0, max(.6, min(1.05, z))))
        s.render.filepath = str(ulos / f"{i:02d}_{b}_{t}.png")
        t1 = time.time(); bpy.ops.render.render(write_still=True)
        print(b, t, "lantio", np.round(k.lantio[0], 2), "aika %.1f" % (time.time() - t1), file=loki)
    print("VALMIS %.1f" % (time.time() - t0), file=loki)
except Exception:
    import traceback; print("VIRHE", traceback.format_exc(), file=loki)
