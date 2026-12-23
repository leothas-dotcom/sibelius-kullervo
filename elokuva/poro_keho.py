"""Poro kerran verkoksi: glb -> build/elokuva/porot/poro.npz (pinta, uv, väri, asennot ruuduittain). aja.sh poro_keho.py ulos 100
Malli: "Low Poly: Reindeer - Anim Test", best3deu (CC BY 4.0, Sketchfab)."""
import sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, numpy as np
import nayttamo as N
U = Path(sys.argv[sys.argv.index("--") + 1]); loki = open(U / "loki.txt", "w", buffering=1)
try:
    D = N.K.JUURI / "build/elokuva/porot"
    s = N.tyhjenna()
    bpy.ops.import_scene.gltf(filepath=str(D / "poro_best3deu.glb"))
    ob = next(o for o in s.objects if o.type == "MESH" and len(o.data.vertices) > 100)
    me = ob.data
    F = [list(p.vertices) for p in me.polygons]
    uvl = me.uv_layers.active.data
    uv = np.zeros((len(me.vertices), 2)); 
    for p in me.polygons:
        for li in p.loop_indices:
            uv[me.loops[li].vertex_index] = uvl[li].uv
    im = next((i for i in bpy.data.images if i.size[0] > 8), None)
    print("kuvat", [(i.name, tuple(i.size)) for i in bpy.data.images], "kolmioita", len(F), file=loki)
    px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], -1)[..., :3]
    R = np.arange(1, 701, 2); V = np.zeros((len(R), len(me.vertices), 3), np.float32)
    for k, f in enumerate(R):
        s.frame_set(int(f))
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        a = np.empty(len(me.vertices) * 3, np.float32); e.data.vertices.foreach_get("co", a)
        M = np.array(e.matrix_world); V[k] = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    lo = V.min((0, 1)); hi = V.max((0, 1)); print("rajat", lo.round(2), hi.round(2), file=loki)
    liike = np.abs(np.diff(V, axis=0)).mean((1, 2)); print("liike 20 ruudun välein", (liike[::10] * 1).round(3).tolist(), file=loki)
    # yhdistetään samassa paikassa olevat kärjet: turkin normaalit jatkuvat saumojen yli
    np.savez_compressed(D / "poro.npz", V=V, F=np.array(F, np.int32), uv=uv.astype(np.float32), kuva=px[::max(1, px.shape[0] // 1024), ::max(1, px.shape[1] // 1024)])
    print("VALMIS", V.shape, file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
