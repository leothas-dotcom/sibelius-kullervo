"""Luut ja painot porosta sekä laukan, kävelyn ja laidunnuksen luuasennot toisesta mallista -> porot/luut.npz. aja.sh poro_luut.py ulos 100
Liike: Quaternius, Ultimate Animated Animals (CC0). poro_liike.py siirtää sen poron luustolle."""
import json, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, numpy as np
import nayttamo as N
U = Path(sys.argv[sys.argv.index("--") + 1]); loki = open(U / "loki.txt", "w", buffering=1)
D = N.K.JUURI / "build/elokuva/porot"
try:
    ulos = {}
    s = N.tyhjenna()
    bpy.ops.import_scene.gltf(filepath=str(D / "poro_best3deu.glb"))
    arm = next(o for o in s.objects if o.type == "ARMATURE"); ob = next(o for o in s.objects if o.type == "MESH" and len(o.data.vertices) > 100)
    s.frame_set(1); bpy.context.view_layer.update()
    nim = [b.name for b in arm.pose.bones]
    M = np.array(arm.matrix_world)
    ulos["p_nimet"] = np.array(nim); ulos["p_vanhempi"] = np.array([nim.index(b.parent.name) if b.parent else -1 for b in arm.pose.bones])
    ulos["p_paa"] = np.array([list(arm.matrix_world @ b.head) for b in arm.pose.bones])
    W = np.zeros((len(ob.data.vertices), len(nim)), np.float32)
    g = {q.index: q.name for q in ob.vertex_groups}
    for v in ob.data.vertices:
        for q in v.groups:
            if g[q.group] in nim: W[v.index, nim.index(g[q.group])] = q.weight
    ulos["p_painot"] = W / np.maximum(W.sum(1, keepdims=True), 1e-6)
    for n, p, h in zip(nim, ulos["p_vanhempi"], ulos["p_paa"]): print("poro", n, p, h.round(1), file=loki)
    s = N.tyhjenna()
    bpy.ops.import_scene.gltf(filepath=str(D / "stag_quaternius.glb"))
    arm = next(o for o in s.objects if o.type == "ARMATURE")
    nim = [b.name for b in arm.data.bones]; ulos["s_nimet"] = np.array(nim)
    f = lambda pb: np.array([[list(arm.matrix_world @ b.head), list(arm.matrix_world @ b.tail)] for b in pb])
    ulos["s_lepo"] = np.array([[list(arm.matrix_world @ b.head_local), list(arm.matrix_world @ b.tail_local)] for b in arm.data.bones])
    for n, h in zip(nim, ulos["s_lepo"]): print("stag", n, h.round(2).tolist(), file=loki)
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks: t.mute = True
    for l in ("Gallop", "Walk", "Eating", "Idle", "Idle_HitReact_Left", "Gallop_Jump"):
        a = bpy.data.actions[l]; arm.animation_data.action = a
        if len(a.slots): arm.animation_data.action_slot = a.slots[0]
        q = np.arange(a.frame_range[0], a.frame_range[1] + .01, .5 if l != "Eating" else 2); X = []
        for t in q:
            s.frame_set(int(t), subframe=float(t % 1)); X.append(f([arm.pose.bones[n] for n in nim]))
        ulos["s_" + l] = np.array(X); print(l, ulos["s_" + l].shape, file=loki)
    np.savez_compressed(D / "luut.npz", **ulos); print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
