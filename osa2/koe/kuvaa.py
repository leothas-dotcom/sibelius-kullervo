"""Blenderissä: kuvaa.py -- <uloskansio> <LxK> <näytteet> [ruudut pilkuin | alku:loppu:väli] : kuva + vetojen ohjeet (normaali, liike, esine, syvyys, suunta) joka ruudusta."""
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))
from cuet import cue                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
import os, pathlib, sys, time, traceback
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "elokuva"))
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy
    from otos import Otos
    import nayttamo as N, ranta as R0, importlib.util
    sp = importlib.util.spec_from_file_location("kesaranta", pathlib.Path(__file__).with_name("ranta.py")); KR = importlib.util.module_from_spec(sp); sp.loader.exec_module(KR)
    T0, T1 = cue("rantaan_kahlaus", 1.2), cue("lahtee_etsimaan", 1.7)
    t = time.time(); o = Otos(T0, T1, 24); KR.nayttamo(o)
    for nimi, fn in (("poika", "lisaa_poika"), ("joutsen", "lisaa_joutsenet")):
        if os.environ.get("ILMAN") and nimi in os.environ["ILMAN"]: continue
        if (pathlib.Path(__file__).with_name("hahmot.py")).exists():
            import hahmot; getattr(hahmot, fn)(o, KR)
    koko = tuple(int(x) for x in a[1].split("x")); q = a[3] if len(a) > 3 else "0"
    ruudut = list(range(*(int(x) for x in q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]
    def asetus():
        s = o.s; v = s.view_layers[0]; s.render.use_motion_blur = False
        s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
        v.use_pass_normal = v.use_pass_vector = v.use_pass_object_index = v.use_pass_z = True
        if "suunta" not in v.aovs: x = v.aovs.add(); x.name = "suunta"; x.type = "COLOR"
        n = s.node_tree; n.nodes.clear(); r, u = n.nodes.new("CompositorNodeRLayers"), n.nodes.new("CompositorNodeComposite"); n.links.new(r.outputs["Image"], u.inputs[0])
        for p, ni in (("Normal", "nor"), ("Vector", "vek"), ("IndexOB", "esi"), ("Depth", "syv"), ("suunta", "suu")):
            f = n.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format = "OPEN_EXR"; f.format.color_depth = "16" if ni != "syv" else "32"; f.format.color_mode = "RGBA" if ni == "vek" else "RGB"; f.format.exr_codec = "ZIP"
            f.file_slots[0].path = ni + "_"; n.links.new(r.outputs[p], f.inputs[0])
        s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
    o.asetus = asetus
    print(f"rakennus {time.time() - t:.1f} s, ruutuja {o.n}", file=loki); t = time.time()
    import numpy as np
    def talteen(i):
        """OpenCV ei lue EXR:ää: ohjeet yhteen npz-tiedostoon."""
        d = {}
        for ni, k in (("nor", 3), ("vek", 4), ("esi", 1), ("syv", 1), ("suu", 3)):
            f = ulos / f"{ni}_{int(o.ruudut[i]):04d}.exr"; im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1, :, :k]
            d[ni] = x[..., 0].round().astype(np.uint8) if ni == "esi" else x[..., 0] if ni == "syv" else x.astype(np.float16); bpy.data.images.remove(im); f.unlink()
        np.savez(ulos / f"{i:05d}.npz", **d)
    for i in ruudut:
        if N.ehja(ulos / f"{i:05d}.jpg") and (ulos / f"{i:05d}.npz").exists(): continue
        (ulos / f"{i:05d}.jpg").unlink(missing_ok=True); o.renderoi(ulos, koko, int(a[2]), vain=[i], loki=loki); talteen(i)
    print(f"renderi {time.time() - t:.1f} s", file=loki); print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
