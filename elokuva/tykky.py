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


def oksat(r, lev):
    """Kuusen oksakiehkurat maasta latvaan: [(z, suunta, pituus, painuma)]."""
    out, z = [], .18
    while z < KORKEUS - .30:
        u = z / KORKEUS
        L = lev * (1 - u) ** .80 * r.uniform(.84, 1.10) + .12
        n = max(5, int(round(5 + 7 * (1 - u))))
        a0 = r.uniform(0, 6.28)
        for k in range(n):
            out.append((z + r.normal(0, .04), a0 + 2 * math.pi * k / n + r.normal(0, .14), L * r.uniform(.70, 1.12), r.uniform(.42, .72) * (1 - .30 * u)))
        z += (.24 + .10 * (1 - u)) * r.uniform(.88, 1.12)
    return out


def oksan_piste(z, a, l, pai, q, keski):
    d = l * q
    c = keski(z)
    return np.array([c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z + .10 * d - pai * d * (.25 + q * .75)])


def malli(siemen):
    """Yksi kuusi: lumipaakut (keski, säteet, suunta) ja havut (kolmiot). Metreinä, puu 9 m."""
    r = np.random.default_rng(100 + siemen)
    lev, taipuu, ta = r.uniform(1.30, 1.75), r.uniform(.1, .7), r.uniform(0, 6.28)
    keski = lambda z: np.array([math.cos(ta), math.sin(ta)]) * taipuu * (z / KORKEUS) ** 4
    P, S, A, H, K = [], [], [], [], []
    ok = oksat(r, lev)

    def neula(p, d, l, w, k):
        s = np.cross(d, r.normal(0, 1, 3))
        s /= np.linalg.norm(s) + 1e-9
        H.append([p - s * w, p + s * w, p + d * l]); K.append(k)
    for z, a, l, pai in ok:
        u = z / KORKEUS
        su, si = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        lunta = r.random() > .10                                                            # joka kymmenes oksa on jo pudottanut lumensa
        # puuosa: oksa kahtena litteänä kolmiona
        p0, p1 = oksan_piste(z, a, l, pai, .0, keski), oksan_piste(z, a, l, pai, .97, keski)
        for e in (si, np.array([0, 0, 1.0])):
            H.append([p0 - e * .016, p0 + e * .016, p1]); K.append(1.0)
        # sivuvarvut ja neulaset: tiheintä kärjessä ja oksan alapinnalla
        for q in np.r_[r.uniform(.28, 1.0, 7), .97]:
            b = oksan_piste(z, a, l, pai, q, keski)
            for sg in (-1, 1):
                v = su * r.uniform(.5, .9) + si * sg * r.uniform(.5, .9) * (q < .96) + np.array([0, 0, r.uniform(-.45, .0)])
                v /= np.linalg.norm(v)
                lt = (.13 + .30 * l * (1.15 - q)) * r.uniform(.7, 1.15)
                for t in np.linspace(.05, 1, max(7, int(lt / .0105))):
                    m = v * .55 + r.normal(0, .55, 3) + np.array([0, 0, -.10])
                    neula(b + v * lt * t, m / np.linalg.norm(m), r.uniform(.026, .046), .0030, 0.0)
        if not lunta:
            continue
        m = max(4, int(l / .115))
        for j in range(m):
            q = (j + .5) / m * .97
            p = oksan_piste(z, a, l, pai, q, keski)
            w = (.095 + .100 * (1 - u)) * (1.20 - .62 * q) * r.uniform(.78, 1.20)
            P.append(p + si * r.normal(0, .030 + .10 * q * l * .5) + [0, 0, .050 + .25 * w]); S.append([w * r.uniform(1.1, 1.5), w * r.uniform(.9, 1.3), w * r.uniform(.50, .74)]); A.append(a + r.normal(0, .25))
    tyynyja = len(P)                                                                        # vain oksien tyynyt putoavat paakkuina
    for q in np.linspace(.02, .97, 90):                                                     # sisus: lumi on pakkautunut runkoa vasten, joten puun läpi ei näe
        z = q * KORKEUS
        L = lev * (1 - q) ** .80 + .10
        for a in r.uniform(0, 6.28) + np.arange(6) * 1.047:
            c = keski(z)
            d = L * .36
            P.append([c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z - .12 * L]); S.append([L * .30 + .03, L * .30 + .03, .17]); A.append(a)
    for q in np.linspace(0, 1, 12):                                                         # latva: kapea, vähän kumartunut lumikynttilä
        zz = KORKEUS - .95 + .95 * q
        c = keski(zz)
        w = .13 * (1 - q) ** .6 + .045
        P.append([c[0], c[1], zz]); S.append([w, w, w * 1.4]); A.append(0.0)
    for k in range(14):                                                                     # juurella kinos
        a = 2 * math.pi * k / 14
        d = lev * r.uniform(.55, .95)
        P.append([d * math.cos(a), d * math.sin(a), -.05]); S.append([.62, .50, .24]); A.append(a)
    return (np.array(P), np.array(S), np.array(A)), np.array(H, np.float32), np.repeat(np.array(K, np.float32), 3), tyynyja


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
    for koko, voima, d in ((.40, .05, 2), (.14, .050, 2), (.055, .024, 1)):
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
            (P, S, A), H, K, m = malli(k)
            V, F = sulata(P, S, A)
            d.update({f"V{k}": V, f"F{k}": F, f"P{k}": P.astype(np.float32), f"S{k}": S.astype(np.float32), f"A{k}": A.astype(np.float32), f"H{k}": H, f"K{k}": K})
            d.update({f"P{k}": P[:m].astype(np.float32), f"S{k}": S[:m].astype(np.float32), f"A{k}": A[:m].astype(np.float32)})
            print(k, "paakkuja", len(P), "pisteitä", len(V), "neulasia", len(H), "%.1f s" % (time.time() - t), file=loki)
        np.savez(ulos / "tykky.npz", **d)
        print("VALMIS", file=loki)
    except Exception as e:
        import traceback
        print("VIRHE", traceback.format_exc(), file=loki)
