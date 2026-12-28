"""Kasvorigin koe Blenderissä: Poika8 ja jokainen ARKit-muoto, silmän ja suun lähikuvat.  LAITE=CPU bash osa2/yksi.sh ../osa2/kohtaus1/rigikoe.py <ulos> <odotus_s> <sarja: kaikki|lahi|npz-tiedosto> [koko] [näytteet]
npz-tiedosto: nimet [k], paino [n, k] ja kuva [n] (tekstit): piirtää nuo painot."""
import os, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, nayttamo as N, poika8 as P8, kasvorigi as KR
    from mathutils import Vector
    t0 = time.time(); N.tyhjenna(); s = bpy.context.scene; koko, nay = int(a[2]) if len(a) > 2 else 300, int(a[3]) if len(a) > 3 else 12; h = P8.Poika8(); k = KR.Kasvot(h); r = k.r; print(f"poika {time.time() - t0:.1f} s", file=loki)
    N.renderi(s, (koko, koko), nay, liike=False); s.render.film_transparent = False; s.render.image_settings.file_format = "PNG"; s.cycles.use_denoising = True
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.60, .70, .80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    v = r.v; paa = np.array([0, v[14598:14742, 1].mean() - .018, .09]); B = lambda p: Vector((p[0], -p[2], p[1]))
    N.valo(s, tuple(B(paa + [-.9, .7, 1.3])), tuple(B(paa)), 22, .7, (1, .93, .84), "Paa"); N.valo(s, tuple(B(paa + [1.2, .1, 1.0])), tuple(B(paa)), 7, 1.0, (.80, .90, 1), "Tayte")
    kam = bpy.data.objects.new("K", bpy.data.cameras.new("K")); s.collection.objects.link(kam); s.camera = kam; kam.data.sensor_width = kam.data.sensor_height = 36
    def kuva(nimi, paino, kohta, yaw, leveys):
        k.aseta(paino); y = np.radians(yaw); p = np.asarray(kohta, float); e = 1.0; kam.location = B(p + e * np.array([np.sin(y), .03, np.cos(y)])); kam.rotation_euler = (B(p) - kam.location).to_track_quat("-Z", "Y").to_euler(); kam.data.lens = 36 * e / leveys; s.render.filepath = str(ulos / f"{nimi}.png"); bpy.ops.render.render(write_still=True); print(nimi, f"{time.time() - t0:.1f}", file=loki)
    LRx = lambda *n: {q + x: w_ for q, w_ in n for x in (("Left", "Right") if q + "Left" in r.ix else ("",))}; sil, suu = v[14598:14670].mean(0), (v[466] + v[557]) / 2
    if a[1] == "kaikki":
        kuva("00_neutral", {}, paa, 20, .20)
        for i, n in enumerate(r.nimet): kuva(f"{i + 1:02d}_{n}", {n: 1.0, **({"jawOpen": 1.0} if n == "mouthClose" else {})}, paa, 20, .20)
    elif a[1] == "lahi":
        for i, x in enumerate((0, .25, .5, .75, 1)): kuva(f"a{i}_rapays {x}", LRx(("eyeBlink", x)), sil, 15, .045)
        for i, (n, x) in enumerate((("siristys", LRx(("eyeSquint", 1))), ("siristys+rapays", LRx(("eyeSquint", 1), ("eyeBlink", 1))), ("silmat auki .6", LRx(("eyeWide", .6))), ("katse alas", LRx(("eyeLookDown", 1))), ("kulmat alas", LRx(("browDown", 1))))): kuva(f"b{i}_{n}", x, sil, 15, .045)
        for i, (n, x) in enumerate((("suu lepo", {}), ("hymy .5", LRx(("mouthSmile", .5), ("cheekSquint", .4))), ("suru", LRx(("mouthFrown", .8))), ("puristus", LRx(("mouthPress", 1))), ("hymy+raollaan", LRx(("mouthSmile", .6), ("jawOpen", .12))))): kuva(f"c{i}_{n}", x, suu, 20, .075)
    else:
        d = np.load(a[1]); [kuva(f"{i:02d}_{t}", {str(n): float(x) for n, x in zip(d["nimet"], d["paino"][i])}, paa, float(os.environ.get("KULMA", "20")), .20) for i, t in enumerate(d["kuva"])]
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
