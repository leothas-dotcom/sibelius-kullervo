"""Koe: koe_poika.py -- uloskansio [kuvat pilkuin: taka,sivu,kasi,jalat,arkki] [puoli]"""
import math
import pathlib
import sys
import traceback

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = pathlib.Path(a[0])
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import poika as PO
    import bpy
    import numpy as np
    from mathutils.bvhtree import BVHTree
    import liike as M
    import nayttamo as N
    import paikat as Q
    from otos import Otos
    o = Otos(20.0, 30.0, 24)
    ho = dict(x=0.0, y=0.0, z=.1, r=.38)
    pu = int(a[2]) if len(a) > 2 else 1
    h = PO.poika(o, ho, pu)
    for q in M.VIESTIT[-3:]:
        print(q, file=loki)
    print("olan ohitus mm", (h.ohi * 1000).round(1), file=loki)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=ho["r"], depth=8, location=(0, 0, 4))
    r = bpy.context.object
    r.data.materials.append(N.aine("Runko", (.30, .17, .10), .9))
    for f in r.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, ho["z"]))
    bpy.context.object.data.materials.append(N.aine("Maa", (.16, .19, .07), .9))
    w = bpy.data.worlds.new("W")
    o.s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.3
    L = bpy.data.lights.new("Aurinko", "SUN")
    L.energy, L.angle, L.color = 3.6, .03, (1, .80, .55)
    lo = bpy.data.objects.new("Aurinko", L)
    o.s.collection.objects.link(lo)
    lo.location = (-.75, 4, 2.0)
    N.kohti(lo, (0, 0, 0))

    def pinta(ob, dg):
        me = ob.evaluated_get(dg).to_mesh()
        V = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", V)
        W = np.array(ob.evaluated_get(dg).matrix_world)
        V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
        return V, [tuple(p.vertices) for p in me.polygons]
    lah = "L" if pu > 0 else "R"
    kau = "R" if pu > 0 else "L"
    for i in (0, 18, 54, 90, 126, 162, 239):                       # läpimenot: etäisyys rungon pinnasta ja maasta, vapaa käsi vaatteista
        o.s.frame_set(int(o.ruudut[i]))
        dg = bpy.context.evaluated_depsgraph_get()
        osat = {q: pinta(ob, dg) for q, ob in (("iho", h.ob), *((v.name.split("_")[-1], v) for v in h.vaatteet[:2]))}
        riv = []
        for q, (V, _) in osat.items():
            e = np.hypot(V[:, 0], V[:, 1]) - ho["r"]
            k = e.argmin()
            riv.append(f"{q}: runko {1000 * e[k]:.0f} mm korkeudella {V[k, 2] - ho['z']:.2f}, alin {1000 * (V[:, 2].min() - ho['z']):.0f} mm")
        V, F = osat["iho"]
        T, T2 = (BVHTree.FromPolygons(list(map(tuple, osat[q][0])), osat[q][1]) for q in ("neule", "housut"))
        e = np.hypot(V[:, 0], V[:, 1]) - ho["r"]
        for p in (lah, kau):
            W_, S_ = h.P[f"wrist.{p}"][i], h.P[f"finger3-1.{p}"][i]
            f = (S_ - W_) / np.linalg.norm(S_ - W_)
            m = np.linalg.norm(V - S_, axis=1) < .11
            s = (V - W_) @ f
            if p == lah:
                riv.append("kämmen (matka ranteesta: mm rungosta) " + " ".join(f"{100 * b:.0f}:{1000 * e[m & (s >= b) & (s < b + .02)].min():.0f}" for b in np.arange(-.02, .14, .02) if (m & (s >= b) & (s < b + .02)).any()))
            m &= s > .015
            tah = [x for x in F if all(m[list(x)])]
            NV, NF = osat["neule"]
            kau_ = np.linalg.norm(NV - W_, axis=1) > .05                                  # hihansuu on aina käden ympärillä: se ei ole läpimeno
            T = BVHTree.FromPolygons(list(map(tuple, NV)), [x for x in NF if all(kau_[list(x)])])
            K_ = BVHTree.FromPolygons(list(map(tuple, V)), tah)
            riv.append(f"käsi {p} leikkaa: paita {len(K_.overlap(T))}, housut {len(K_.overlap(T2))}")
        U = osat["neule"][0]
        y = U[:, 2] > .78 + ho["z"]
        j_ = V[:, 2] < .3 + ho["z"]
        riv.append(f"jalka rungosta {1000 * e[j_].min():.0f} mm")
        riv.append(f"olka rungosta {1000 * (np.hypot(U[y, 0], U[y, 1]) - ho['r']).min():.0f} mm")
        T = BVHTree.FromPolygons(list(map(tuple, osat["neule"][0])), osat["neule"][1])
        y = V[:, 2] > .85 + ho["z"]
        riv.append(f"pää rungosta {1000 * e[y].min():.0f} mm")
        S = T.overlap(T2)
        riv.append(f"housut leikkaavat paitaa {len(S)}")
        print(i, " | ".join(riv), file=loki)
    p1 = lambda q, i: h.P[q][i]
    for q in (f"wrist.{lah}", "foot.L", "foot.R", f"upperarm01.{lah}", "head", "pelvis.L"):
        print(q, "liike mm", (1000 * np.ptp(h.P[q], axis=0)).round(1), file=loki)
    c = N.kamera(o.s, (.45, -3.5, 1.2 + ho["z"]), (.3 * pu, 0, .62 + ho["z"]), 50)
    kasi, ty = np.array(p1(f"finger3-1.{lah}", 90)), ho["z"]
    KUVAT = {"taka": ((.45 * pu, -3.5, 1.2 + ty), (.3 * pu, 0, .62 + ty), 50, 90), "selka": ((.75 * pu, -1.9, 1.0 + ty), (.42 * pu, -.1, .66 + ty), 50, 126), "vino": ((1.9 * pu, -2.6, 1.1 + ty), (.35 * pu, 0, .60 + ty), 50, 90),
             "sivu": ((3.3 * pu, .5, .9 + ty), (.4 * pu, 0, .58 + ty), 50, 90), "eteen": ((1.3 * pu, 2.9, .9 + ty), (.35 * pu, 0, .60 + ty), 50, 90),
             "kasi": (tuple(kasi + [.30 * pu, .50, .12]), tuple(kasi), 50, 90), "kasi2": (tuple(kasi + [.05 * pu, .55, .25]), tuple(kasi), 50, 18), "jalat": ((1.0 * pu, -1.3, .5 + ty), (.42 * pu, 0, .16 + ty), 50, 90),
             "vapaa": ((1.5 * pu, -.9, .6 + ty), (.5 * pu, -.2, .45 + ty), 70, 54), "vapaa0": ((1.5 * pu, -.9, .6 + ty), (.5 * pu, -.2, .45 + ty), 70, 0), "a2": ((.75 * pu, -1.9, 1.0 + ty), (.42 * pu, -.1, .66 + ty), 50, 162), "a0": ((.45 * pu, -3.5, 1.2 + ty), (.3 * pu, 0, .62 + ty), 50, 18), "a1": ((.45 * pu, -3.5, 1.2 + ty), (.3 * pu, 0, .62 + ty), 50, 54)}
    for n in (a[1] if len(a) > 1 else "taka,vino,sivu,eteen,kasi,jalat").split(","):
        pa, ko, l, i = KUVAT[n]
        c.location, c.data.lens = pa, l
        N.kohti(c, ko)
        o.renderoi(ulos, (640, 480), 16, vain=[i])
        (ulos / f"{i:05d}.jpg").replace(ulos / f"{n}.jpg")
    print("VALMIS", file=loki)
except BaseException:
    print("VIRHE", traceback.format_exc(), file=loki)
