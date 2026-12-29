"""Metsän koekuvat ja valon mittaus. -- <ulos> kuvat A57.9,A59.1,B63.5 [leveys] [näytteet]   |   -- <ulos> mitta [x0:x1:väli]
kuvat: poika8 otoksen oikeassa liikkeessä (liikkeet.py) annetulla hetkellä; lokiin paidan ja ihon keskikirkkaus kuvassa. mitta: pojan kokoinen vaalea sijaiskappale reitillä, valoisuus paidan ja kasvojen kohdalla auringon puolelta katsottuna -> mitta.npz ja loki."""
import importlib.util, math, os, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)


def lataa(nimi):
    if "k2_" + nimi not in sys.modules: s = importlib.util.spec_from_file_location("k2_" + nimi, J / f"osa2/kohtaus2/{nimi}.py"); m = importlib.util.module_from_spec(s); sys.modules["k2_" + nimi] = m; s.loader.exec_module(m)
    return sys.modules["k2_" + nimi]


def kuvat(L, lev, nay):
    import bpy, numpy as np, poika8 as P8, rantavesi as RV, nayttamo as NA, types; from otos import Otos
    koko = (lev, lev * 2 // 3); o = Otos(0, (len(L) - 1) / 24 + .001, 24); h = P8.Poika8(); ME, LI = lataa("metsa"), lataa("liikkeet"); OT = ME.OT; e = None
    for i, (n, t) in enumerate(L):                                                       # jokainen koekuva on oma ruutunsa: asento otoksen liikkeestä juuri sillä hetkellä
        a_, b_ = OT.OTOKSET[n]["t"]; tt = np.arange(a_, b_ + .04, 1 / 24); q = LI.esitys(n, types.SimpleNamespace(t=tt), h); j = int(np.clip(round((t - a_) * 24), 0, len(tt) - 1))
        if e is None: e = q; G, La = {l: [] for l in q.G}, []
        [G[l].append(q.G[l][j]) for l in G]; La.append(q.L[j])
    e.G, e.L, e.n, e.t = {l: np.array(x) for l, x in G.items()}, np.array(La), len(L), np.asarray(o.t)
    ru = o.ruudut; h.esita(e, ru, kourat=.3); h.laske_paita(int(ru[0]), int(ru[-1]), None, loki, liike_alku=int(ru[0])); P8.numerot(h); t0 = time.time(); k = ME.nayttamo(o, h, None, koko, nay, ulos, loki, OT.OTOKSET[L[0][0]]["kamera"]); print(f"näyttämö {time.time() - t0:.1f} s", file=loki); c = o.s.camera
    for i, (n, t) in enumerate(L):
        kam = OT.OTOKSET[n]["kamera"]; o.s.frame_set(int(ru[i])); h.aseta_paita(i); ME.otokselle(n); c.location, c.data.lens = kam[0], kam[2]; NA.kohti(c, kam[1]); D = ulos / f"{n}{t}"; D.mkdir(exist_ok=True); k["aika"].default_value = t + 10; ME.ajassa(t); t1 = time.time(); RV.kuvaa(o.s, koko, ulos, "raaka", "ohjeet"); [(ulos / f).replace(D / f) for f in ("raaka.jpg", "ohjeet.npz")]; np.savez(D / "kamera.npz", p=np.array(kam[0]), k=np.array(kam[1]), mm=np.array(kam[2])); im = bpy.data.images.load(str(D / "raaka.jpg")); im.colorspace_settings.name = "Non-Color"; q = np.array(im.pixels[:]).reshape(koko[1], koko[0], 4)[::-1, :, :3] ** 2.2 @ [.3, .59, .11]; bpy.data.images.remove(im); E = np.load(D / "ohjeet.npz")["esi"]; print(n, t, f"{time.time() - t1:.1f} s", "kirkkaus:", {k: round(float(q[E == i].mean()), 3) for k, i in (("paita", 9), ("iho", 8), ("runko", 6), ("maa", 5), ("varvut", 13), ("vesi", 4), ("taivas", 0)) if (E == i).sum() > 20}, file=loki)


def mitta(x0, x1, dx):
    import bpy, numpy as np, nayttamo as NA; from otos import Otos
    o = Otos(0, .1, 24); ME = lataa("metsa"); OT = ME.OT; k = ME.nayttamo(o, None, None, (24, 60), 48, ulos, loki, OT.OTOKSET["B"]["kamera"]); sc = o.s; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.use_nodes = False; sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "32"
    m = NA.aine("Vaalea", (.8, .8, .8), 1.0); K_ = []
    for z, sk in ((.86, (.15, .13, .25)), (1.17, (.08, .09, .11)), (.36, (.10, .09, .34))): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=(0, 0, z)); b = bpy.context.object; b.scale = sk; b.data.materials.append(m); b.data.polygons.foreach_set("use_smooth", np.ones(len(b.data.polygons), bool)); K_.append((b, z))
    dg = bpy.context.evaluated_depsgraph_get(); su = np.array([*OT.AURINKO["metsa"], ME.TAN]); su /= np.linalg.norm(su)
    for x in np.arange(-3, 9.1, .25):                                                    # mikä todellinen puu on auringon ja pojan välissä (rinnan ja pään korkeudelta)
        E = []
        for z in (.9, 1.18):
            p = np.array([x, .10 * math.sin(.55 * x), z]) + su * .3
            for _ in range(9):
                osui, q, _, _, ob, _ = sc.ray_cast(dg, p, su)
                if not osui: break
                E.append(ob.name.split("_", 1)[-1] + "@{:.1f},{:.1f},{:.1f}".format(*q)); p = np.array(q) + su * .05
        print("säde x {:.2f}:".format(x), " ".join(E), file=loki)
    c = sc.camera; c.data.type, c.data.ortho_scale, c.data.sensor_fit = "ORTHO", .60, "VERTICAL"; R = []
    for x in sorted({round(float(q), 3) for q in np.arange(x0, x1 + 1e-6, dx)} | {q for q in (1.12, 1.24, 1.32, 3.07, 3.24, 3.37, 3.59, 3.67) if x0 < q < x1}):
        y = .10 * math.sin(.55 * x); v = [x]
        for b, z in K_: b.location = (x, y, z)
        for su in ((*OT.AURINKO["metsa"], 0), (0, -1, 0)):                                   # auringon puolelta ja otosten B ja C kameran puolelta
            c.location = (x + .9 * su[0], y + .9 * su[1], 1.0); NA.kohti(c, (x, y, 1.0)); sc.render.filepath = str(ulos / "m.exr"); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(ulos / "m.exr")); q = np.array(im.pixels[:]).reshape(60, 24, 4)[..., :3] @ [.3, .59, .11]; bpy.data.images.remove(im); v += [float(q[8:24, 9:15].mean()), float(q[44:51, 10:14].mean())]      # paita z .78-.94, kasvot z 1.14-1.21
        R.append(v); print("x {:5.2f}  aurinkoon päin: paita {:.3f} kasvot {:.3f}   kameraan päin: paita {:.3f} kasvot {:.3f}".format(*v), file=loki)
    R = np.array(R); np.savez(ulos / "mitta.npz", R=R); (ulos / "m.exr").unlink(); e = lambda a, b: (R[:, 0] >= a - 1e-6) & (R[:, 0] <= b + 1e-6)
    for ni, p, q in (("1. huuto", -2.2, -1.2), ("2. huuto", 1.12, 1.32), ("3. huuto", 3.24, 3.45), ("pysähtyy", 3.65, 3.70), ("niitty", 8.75, 11.5)):      # vertailu varjoon metrin sisällä kummallakin puolella
        if not e(p, q).any(): continue
        va = (e(p - 1.6, p - .55) | e(q + .55, q + 1.6)) & (R[:, 0] < 8) & np.array([not any(a - .3 < x < b + .3 for a, b, _ in ME.AUKOT) for x in R[:, 0]]); pe = np.median(R[va, 1:], 0); print(f"{ni} x {p}..{q}: kertaa lähivarjo (paita, kasvot auringosta; paita, kasvot kamerasta)", (R[e(p, q), 1:].mean(0) / pe).round(2), "pienin", (R[e(p, q), 1:].min(0) / pe).round(2), "suurin", (R[e(p, q), 1:].max(0) / pe).round(2), file=loki)


try:
    t = time.time(); L = [(q[0], float(q[1:])) for q in a[2].split(",")] if a[1] == "kuvat" else None
    kuvat(L, int(a[3]) if len(a) > 3 else 720, int(a[4]) if len(a) > 4 else 12) if L else mitta(*(float(q) for q in (a[2] if len(a) > 2 else "-8:10.5:.25").split(":")))
    print(f"{time.time() - t:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
