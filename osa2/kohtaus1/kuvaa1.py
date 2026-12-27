"""Blenderissä: kuvaa1.py -- <uloskansio> <otos A-D> <LxK> <näytteet> [ruudut pilkuin | alku:loppu:väli]. Kuva ja vetojen ohjeet joka ruudusta, kasvoviivat lähikuvista."""
import importlib.util, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, nayttamo as N, paikat1 as P1, otokset1 as O1; from otos import Otos
    from bpy_extras.object_utils import world_to_camera_view as wc; from mathutils import Vector
    sp = importlib.util.spec_from_file_location("kesaranta", J / "osa2/koe/ranta.py"); KR = importlib.util.module_from_spec(sp); sp.loader.exec_module(KR); KR.HONKA.update(P1.HONKA)
    nimi = a[1]; T0, T1 = O1.OTOKSET[nimi]; t = time.time(); o = Otos(T0, T1 + .05, 24); lahi = nimi in "BD"; kamera = P1.KAMERA_A; h = None; kohdat = {}
    if lahi:
        import kasvo as KA, kasvosiirto as KS; kamera = KA.KAMERA_B
    KR.KAMERA = kamera; KR.nayttamo(o)
    if lahi:
        KA.tausta(o, KR); h = KA.nakyma(o, KR, *KS.esitys(nimi))
    else:
        import heittaja as HE; h = HE.heittaja(o, KR, O1.HEITOT); kohdat["irti"] = np.array([h.kivi_irti(q["irti"]) if T0 <= q["irti"] <= T1 else (P1.POIKA[0] + .4, P1.POIKA[1] + .4, 1.7) for q in O1.HEITOT], float)
    if nimi != "D":
        import joutsenperhe as JP; JP.perhe(o, KR); kohdat["viides"] = np.array(JP.viides(), float)[:2]
    np.savez(ulos / "kohdat.npz", **kohdat); np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2]))
    koko = tuple(int(x) for x in a[2].split("x")); q = a[4] if len(a) > 4 else "0"; ruudut = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]
    def asetus():
        s = o.s; v = s.view_layers[0]; s.render.use_motion_blur = False; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
        v.use_pass_normal = v.use_pass_vector = v.use_pass_object_index = True
        if "suunta" not in v.aovs: x = v.aovs.add(); x.name = "suunta"; x.type = "COLOR"
        n = s.node_tree; n.nodes.clear(); r, u = n.nodes.new("CompositorNodeRLayers"), n.nodes.new("CompositorNodeComposite"); n.links.new(r.outputs["Image"], u.inputs[0])
        for p, ni in (("Normal", "nor"), ("Vector", "vek"), ("IndexOB", "esi"), ("suunta", "suu")):
            f = n.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format = "OPEN_EXR"; f.format.color_depth = "16"; f.format.color_mode = "RGBA" if ni == "vek" else "RGB"; f.format.exr_codec = "ZIP"; f.file_slots[0].path = ni + "_"; n.links.new(r.outputs[p], f.inputs[0])
        s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
    o.asetus = asetus; print(f"rakennus {time.time() - t:.1f} s, ruutuja {o.n}", file=loki); t = time.time()
    def talteen(i):
        d = {}
        for ni, k in (("nor", 3), ("vek", 4), ("esi", 1), ("suu", 3)):
            f = ulos / f"{ni}_{int(o.ruudut[i]):04d}.exr"; im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1, :, :k]
            if ni == "esi": d[ni] = x[..., 0].round().astype(np.uint8)
            elif ni == "vek": d["vx"] = x[..., 2].astype(np.float16)                    # vain se, mitä maalaus lukee: ~2 Mt ruutu eikä 15
            else: d[ni] = (np.clip(x, -1, 1) * 127).round().astype(np.int8)
            bpy.data.images.remove(im); f.unlink()
        if lahi: d["viivat"] = KA.viivat(h, o, koko)
        np.savez_compressed(ulos / f"{i:05d}.npz", **d)
    for i in ruudut:
        if N.ehja(ulos / f"{i:05d}.jpg") and (ulos / f"{i:05d}.npz").exists(): continue
        (ulos / f"{i:05d}.jpg").unlink(missing_ok=True); o.renderoi(ulos, koko, int(a[3]), vain=[i], loki=loki); talteen(i)
    print(f"renderi {time.time() - t:.1f} s VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
