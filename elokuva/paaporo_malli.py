"""Pääporon valmis malli Blenderistä numeroiksi -> build/elokuva/porot/caribou.npz ja tekstuurit. aja.sh paaporo_malli.py <ulos> 200
Malli ja liikkeet: Mint, "Caribou" (mint.gg, CC0). Tästä otetaan sellaisinaan verkko, UV, painot, luuranko ja liikkeet (48 näytettä sekunnissa: jokaisen luun kierto lepoasennosta ja paikka)."""
import sys
import traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
import nayttamo as N

U = Path(sys.argv[sys.argv.index("--") + 1])
loki = open(U / "loki.txt", "w", buffering=1)
D = N.K.JUURI / "build/elokuva/porot"
try:
    s = N.tyhjenna()
    bpy.ops.import_scene.gltf(filepath=str(D / "mint_caribou_liike/caribou_animated.glb"))
    arm = next(o for o in s.objects if o.type == "ARMATURE")
    ob = next(o for o in s.objects if o.type == "MESH" and len(o.data.vertices) > 1000)
    for t in (arm.animation_data.nla_tracks if arm.animation_data else ()):
        t.mute = True
    luut = [b.name for b in arm.data.bones]
    A = np.array(arm.matrix_world)
    lepo = np.array([A @ np.array(arm.data.bones[n].matrix_local) for n in luut])
    me = ob.data
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    M = np.array(ob.matrix_world)
    V0 = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles()
    F, FL = np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", F)
    me.loop_triangles.foreach_get("loops", FL)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    W, g = np.zeros((len(V0), len(luut)), np.float32), {q.index: q.name for q in ob.vertex_groups}
    for x in me.vertices:
        for q in x.groups:
            if g[q.group] in luut:
                W[x.index, luut.index(g[q.group])] = q.weight
    ulos = dict(V0=V0, F=F.reshape(-1, 3), UV=uv.reshape(-1, 2)[FL].reshape(-1, 3, 2), W=W / np.maximum(W.sum(1, keepdims=True), 1e-6), luut=np.array(luut), paa=lepo[:, :3, 3],
                vanh=np.array([luut.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]))
    arm.animation_data_create()
    for a in bpy.data.actions:
        n = a.name.split(".")[0]
        if n not in ("Idle", "LookAround", "Walk", "Trot", "Run", "Eat", "Hit", "Attack", "Jump", "Call"):
            continue
        arm.animation_data.action = a
        if len(a.slots):
            arm.animation_data.action_slot = a.slots[0]
        R, X = [], []
        for t in np.arange(a.frame_range[0], a.frame_range[1] + .01, .5):
            s.frame_set(int(t), subframe=float(t % 1))
            G = np.array([A @ np.array(arm.pose.bones[q].matrix) for q in luut])
            R.append(G[:, :3, :3] @ np.linalg.inv(lepo[:, :3, :3]))
            X.append(G[:, :3, 3])
        ulos["R_" + n], ulos["X_" + n] = np.array(R, np.float32), np.array(X, np.float32)
        print(n, len(R), "näytettä", file=loki)
    dg = bpy.context.evaluated_depsgraph_get()                                                # tarkistus: numeroista laskettu asento on sama kuin Blenderin oma
    w = np.empty(len(V0) * 3)
    ob.evaluated_get(dg).data.vertices.foreach_get("co", w)
    w = w.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    i = -1
    q = sum(ulos["W"][:, j:j + 1] * ((V0 - ulos["paa"][j]) @ np.array(R[i])[j].T + np.array(X[i])[j]) for j in range(len(luut)))
    print("ero Blenderiin mm", round(1000 * float(np.linalg.norm(q - w, axis=1).max()), 2), file=loki)
    np.savez_compressed(D / "caribou.npz", **ulos)
    for k in bpy.data.images:
        if k.size[0]:
            k.filepath_raw, k.file_format = str(D / f"{k.name.lower()}.png"), "PNG"
            k.save()
            print(k.name, tuple(k.size), file=loki)
    print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
