"""Tykkykuuset: lumen peittämä kuusi kasataan oksille painuneista lumipaakuista ja sulatetaan yhdeksi pinnaksi. Tekee mallit tiedostoon build/elokuva/puut/tykky.npz.
Ajo kerran: ./elokuva/aja.sh tykky.py build/elokuva/puut 300"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MALLEJA, KORKEUS = 6, 9.0


def paakut(siemen):
    """Lumipaakut yhdelle puulle: keskipiste, säteet (oksan suunta, sivu, pysty) ja oksan suunta. Metreinä, puu 9 m."""
    r = np.random.default_rng(100 + siemen)
    lev, taipuu, ta = r.uniform(1.25, 1.75), r.uniform(.1, .9), r.uniform(0, 6.28)
    P, S, A = [], [], []
    keski = lambda z: np.array([math.cos(ta), math.sin(ta)]) * taipuu * (z / KORKEUS) ** 4
    z = .35
    while z < KORKEUS - .5:
        u = z / KORKEUS
        L = lev * (1 - u) ** .72 * r.uniform(.82, 1.12) + .16
        n = max(4, int(round(4 + 5 * (1 - u))))
        a0 = r.uniform(0, 6.28)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + r.normal(0, .16)
            l = L * r.uniform(.62, 1.15)
            if r.random() < .10:                                                            # paikoin oksa on pudottanut lumensa: tumma kolo
                continue
            m = max(2, int(l / .30))
            for j in range(m):
                q = (j + .6) / m
                d = l * q
                c = keski(z)
                P.append([c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z + .10 - .55 * d * (.35 + q * .8) * (1 - .35 * u)])
                w = (.17 + .19 * (1 - u)) * (1.15 - .45 * q) * r.uniform(.8, 1.25)
                S.append([w * 1.35, w * r.uniform(.85, 1.15), w * r.uniform(.62, .85)])
                A.append(a)
        z += (.36 + .16 * (1 - u)) * r.uniform(.85, 1.15)
    for q in np.linspace(0, 1, 12):                                                         # latva: kapea, vähän kumartunut lumikynttilä
        zz = KORKEUS - 1.1 + 1.1 * q
        c = keski(zz)
        w = .21 * (1 - q) ** .6 + .07
        P.append([c[0], c[1], zz]); S.append([w, w, w * 1.3]); A.append(0.0)
    for k in range(9):                                                                      # juurella kinos
        a = 2 * math.pi * k / 9
        P.append([.75 * lev * math.cos(a), .75 * lev * math.sin(a), .02]); S.append([.62, .55, .30]); A.append(a)
    return np.array(P), np.array(S), np.array(A)


def sulata(P, S, A, vokseli=.055):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    b = bpy.context.object
    V0 = np.array([v.co for v in b.data.vertices])
    F0 = np.array([list(p.vertices) for p in b.data.polygons])
    c, s = np.cos(A), np.sin(A)
    V = V0[None] * S[:, None]
    V = np.stack([V[..., 0] * c[:, None] - V[..., 1] * s[:, None], V[..., 0] * s[:, None] + V[..., 1] * c[:, None], V[..., 2]], -1) + P[:, None]
    F = F0[None] + (np.arange(len(P)) * len(V0))[:, None, None]
    me = bpy.data.meshes.new("k")
    me.from_pydata(V.reshape(-1, 3).tolist(), [], F.reshape(-1, 3).tolist())
    ob = bpy.data.objects.new("k", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new("r", "REMESH"); m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", vokseli, True
    m = ob.modifiers.new("s", "SMOOTH"); m.factor, m.iterations = .5, 5
    for koko, voima, d in ((.45, .10, 2), (.13, .040, 2)):
        t = bpy.data.textures.new("t", "CLOUDS"); t.noise_scale, t.noise_depth = koko, d
        m = ob.modifiers.new("d", "DISPLACE"); m.texture, m.strength, m.mid_level, m.texture_coords = t, voima, .5, "LOCAL"
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", V)
    e.calc_loop_triangles()
    T = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", T)
    return V.reshape(-1, 3), T.reshape(-1, 3)


if __name__ == "__main__":
    ulos = Path(sys.argv[sys.argv.index("--") + 1])
    loki = open(ulos / "loki.txt", "w", buffering=1)
    try:
        d = {}
        for k in range(MALLEJA):
            t = time.time()
            P, S, A = paakut(k)
            V, F = sulata(P, S, A)
            d.update({f"V{k}": V, f"F{k}": F, f"P{k}": P.astype(np.float32), f"S{k}": S.astype(np.float32), f"A{k}": A.astype(np.float32)})
            print(k, "paakkuja", len(P), "pisteitä", len(V), "%.1f s" % (time.time() - t), file=loki)
        np.savez(ulos / "tykky.npz", **d)
        print("VALMIS", file=loki)
    except Exception as e:
        import traceback
        print("VIRHE", traceback.format_exc(), file=loki)
