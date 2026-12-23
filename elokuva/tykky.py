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
    z = .30
    while z < KORKEUS - .45:                                                                # oksakiehkurat: jokainen oksa painuu, ja sen päällä on litteä lumityyny, joka murenee kärkeä kohti
        u = z / KORKEUS
        L = lev * (1 - u) ** .74 * r.uniform(.78, 1.12) + .15
        n = max(5, int(round(5 + 6 * (1 - u))))
        a0 = r.uniform(0, 6.28)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + r.normal(0, .18)
            l = L * r.uniform(.55, 1.18)
            if r.random() < .13:                                                            # paikoin oksa on pudottanut lumensa: tumma kolo, josta havut näkyvät
                continue
            m = max(3, int(l / .15))
            pai = r.uniform(.45, .80) * (1 - .35 * u)
            for j in range(m):
                q = (j + .5) / m
                d = l * q
                c = keski(z)
                zz = z + .12 - pai * d * (.30 + q * .75)
                w = (.115 + .125 * (1 - u)) * (1.18 - .62 * q) * r.uniform(.72, 1.25)
                si = r.normal(0, .055 + .07 * q, 2) * (1 + (1 - u))
                P.append([c[0] + math.cos(a) * d - math.sin(a) * si[0], c[1] + math.sin(a) * d + math.cos(a) * si[0], zz + si[1] * .5])
                S.append([w * r.uniform(1.0, 1.5), w * r.uniform(.8, 1.2), w * r.uniform(.42, .72)])
                A.append(a + r.normal(0, .3))
                if r.random() < .30:                                                        # tyynyn alta roikkuva kokkare
                    v = w * r.uniform(.45, .8)
                    P.append([P[-1][0] + r.normal(0, .05), P[-1][1] + r.normal(0, .05), zz - w * r.uniform(.5, 1.1)]); S.append([v, v * .9, v * r.uniform(.9, 1.5)]); A.append(a)
        z += (.27 + .11 * (1 - u)) * r.uniform(.85, 1.15)
    for q in np.linspace(.1, .9, 26):                                                       # runko sitoo tyynyt yhteen
        c = keski(q * KORKEUS)
        w = .20 + .42 * (1 - q)
        P.append([c[0], c[1], q * KORKEUS]); S.append([w, w, .30]); A.append(0.0)
    for q in np.linspace(0, 1, 12):                                                         # latva: kapea, vähän kumartunut lumikynttilä
        zz = KORKEUS - 1.1 + 1.1 * q
        c = keski(zz)
        w = .21 * (1 - q) ** .6 + .07
        P.append([c[0], c[1], zz]); S.append([w, w, w * 1.3]); A.append(0.0)
    for k in range(9):                                                                      # juurella kinos
        a = 2 * math.pi * k / 9
        P.append([.75 * lev * math.cos(a), .75 * lev * math.sin(a), .02]); S.append([.62, .55, .30]); A.append(a)
    return np.array(P), np.array(S), np.array(A)


def sulata(P, S, A, vokseli=.040):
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
    m = ob.modifiers.new("s", "SMOOTH"); m.factor, m.iterations = .5, 3
    for koko, voima, d in ((.50, .11, 2), (.17, .075, 2), (.065, .030, 1)):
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
