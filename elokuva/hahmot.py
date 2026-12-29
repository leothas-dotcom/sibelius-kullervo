"""Hahmo läheltä jokaisesta otoksesta sen oman kameran suunnasta, kangas laskettuna ruutu ruudulta, neutraalissa sivuvalossa ilman ympäristöä: poimut, kyttyrät, iho paidan läpi, lepäävät kädet ja lahkeet näkyvät.
Ajetaan aina, kun hahmon mallia, vaatteita tai ryhtiä muutetaan (29.12.2026: näin löytyivät niskan iho ja vyötärö helman läpi, joita mittari ei nähnyt). Noin 25 s otosta kohti prosessorilla:
  LAITE=CPU ./elokuva/aja.sh hahmot.py <kansio> 2400 koti p14,p14y,k08b .3:.75        (Blenderissä)
  python elokuva/hahmot.py arkki.jpg 7 <kansio>/*.jpg                                  (arkki, 7 kuvaa rivillä)"""
import importlib
import math
import os
import sys
import time
import traceback
from pathlib import Path


def arkki(ulos, rivilla, kuvat, w=366):
    from PIL import Image, ImageDraw
    K = []
    for f in kuvat:
        q = Image.open(f).convert("RGB")
        q = q.resize((w, round(w * q.size[1] / q.size[0])), Image.LANCZOS)
        ImageDraw.Draw(q).text((8, 6), Path(f).stem, fill=(255, 230, 60))
        K.append(q)
    h = K[0].size[1]
    A = Image.new("RGB", (rivilla * w, h * -(-len(K) // rivilla)))
    for i, q in enumerate(K):
        A.paste(q, (i % rivilla * w, i // rivilla * h))
    A.save(ulos, quality=90)


def tyhja_maisema(jakso):
    """Puut, taivas ja vastaranta eivät vaikuta hahmoon: jätetään rakentamatta."""
    import harju_maa
    import jarvi
    jarvi.maasto = lambda *x, **k: (None, 0)
    harju_maa.rannat = lambda *x, **k: None
    if jakso == "alku":
        import ranta
        ranta.puusto = ranta.ruovikko = ranta.rantakivet = lambda *x, **k: None
    if jakso == "metsa":
        import hanki
        import metsa
        import tunturi

        class Tyhja:
            def __init__(s, *x, **k): s.p, s.ob = [], None
            def __getattr__(s, n): return lambda *x, **k: []
        metsa.Metsa = metsa.Pilvet = metsa.Kiteet = tunturi.Tuisku = hanki.Hanki = Tyhja
        metsa.ei_pudotusta = hanki.tulojalki = hanki.pyoran_jaljet = lambda *x, **k: None
        metsa.maa_verkot = lambda *x, **k: setattr(metsa.NYKY, "hanki", Tyhja())


def kuvaa(ulos, n, t0, t1, fn, kohdat):
    import bpy
    import numpy as np
    from mathutils import Vector

    import nayttamo as N
    from otos import Otos
    o = Otos(t0, t1, 24)
    o.nimi_ = n
    fn(o)
    h, s, kam = o.mies, o.s, o.kam
    nay = {h.ob, *h.osat}
    for ob in s.objects:
        if ob not in nay:
            ob.hide_render = True
            ob.hide_viewport = ob.hide_viewport or ob.type == "MESH"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.32, .34, .37, 1), .75
    s.world = w
    li = bpy.data.lights.new("L", "SUN")
    li.energy, li.angle = 3.4, .05
    L = bpy.data.objects.new("L", li)
    c = bpy.data.cameras.new("K")
    c.lens = 70
    ka = bpy.data.objects.new("K", c)
    s.collection.objects.link(L)
    s.collection.objects.link(ka)
    N.renderi(s, (560, 720), 14, liike=False)
    s.use_nodes, s.view_settings.exposure, s.render.image_settings.file_format = False, .6, "JPEG"
    ed = getattr(o, "esirulla", (1, 0))[0] - 1
    for f in sorted(kohdat):
        i = min(o.n - 1, int(f * o.n))
        r = int(o.ruudut[i])
        for z in range(ed + 1, r + 1):                                                    # kangas lasketaan ruutu ruudulta
            s.frame_set(z)
        ed = r
        for x in h.osat:
            x.hide_render = False
        P = {k: np.asarray(v)[min(i, len(v) - 1)] for k, v in h.P.items()}
        p = P["spine03"] * .6 + P["spine05"] * .4 + [0, 0, .02]
        d = np.array(kam.matrix_world)[:3, 3] - p
        d /= np.linalg.norm(d)
        ka.location = Vector(p + d * 3.0)
        N.kohti(ka, Vector(p))
        s.camera = ka
        u = math.atan2(d[0], -d[1]) + 1.0
        L.rotation_euler = Vector((-math.sin(u), math.cos(u), -.7)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = str(ulos / f"{n}_{int(f * 1000):03d}.jpg")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__" and "--" not in sys.argv:
    arkki(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
elif __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    a = sys.argv[sys.argv.index("--") + 1:]
    U = Path(a[0])
    U.mkdir(parents=True, exist_ok=True)
    loki = open(U / "loki.txt", "w", buffering=1)
    try:
        os.environ["ELOKUVA"] = a[1]
        tyhja_maisema(a[1])
        for n, t0, t1, fn in importlib.import_module(a[1]).otokset():
            if n in a[2].split(","):
                t = time.time()
                try:
                    kuvaa(U, n, t0, t1, fn, [float(x) for x in a[3].split(":")])
                    print("valmis", n, f"{time.time() - t:.0f} s", file=loki)
                except Exception:
                    print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
        print("VALMIS", file=loki)
    except Exception:
        print("VIRHE", traceback.format_exc(), file=loki)
