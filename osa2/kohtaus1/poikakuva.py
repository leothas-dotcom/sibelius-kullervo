"""Yksi kuva: poika nilkkoja myöten rantavedessä, kivi kädessä, matala vastavalo (Edelfelt 1884). -- <ulos> <LxK> <näytteet> <tila: koe|kuva> [heiton kohta s] [suunta]"""
import importlib.util, math, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, nayttamo as N, paikat as Q, poika8 as P8, liike as M, keho as K; from otos import Otos; from mathutils import Vector
    koko = tuple(int(x) for x in a[1].split("x")); tila = a[3]; tp = float(a[4]) if len(a) > 4 else 4.5; su = math.radians(float(a[5])) if len(a) > 5 else math.radians(140); t0 = time.time()
    o = Otos(0, .5, 24); h = P8.Poika8(); print("pituus", h.v[:K.VARTALO_N, 1].max(), f"{time.time() - t0:.1f} s", file=loki)
    liike = a[6] if len(a) > 6 else "124_12"; e = M.Esitys(h.luut, liike, [(0, tp), (.5, tp + .02)], o.t, suunta=su, paikka=(0, 0), kierto_alku=0.0); P = e.P(); kes = (P["foot.L"] + P["foot.R"])[0] / 2; e.L = e.L - kes * [1, 0, 1]; e.L[:, 1] -= .135 if tila == 'kuva' else 0      # nilkkoja myöten vedessä
    m0 = 46; h.esirulla(e, m0); f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + len(o.ruudut)); h.esita(e, ru, kourat=(.35, .95)); o.s.frame_start = int(ru[0]); print('esitetty', file=loki); h.laske_paita(int(ru[0]), int(ru[-1]), J / f"build/osa2/poika/paita_{liike}_{tp:.2f}_{math.degrees(su):.0f}_{tila}.npy", loki); P8.numerot(h); print(f"paita laskettu {time.time() - t0:.1f} s", file=loki); r_ = int(ru[-1])
    if tila == "koe":
        w = bpy.data.worlds.new("W"); o.s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .70, 1); l = N.valo(o.s, (0, 0, 5), (0, 0, 0), 1, 1, (1, .9, .75), "S"); l.data.type, l.data.energy = "SUN", 3; l.rotation_euler = (.9, 0, .6)
        s = o.s; s.render.engine = "CYCLES"; N.renderi(s, koko, int(a[2]), liike=False); s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "JPEG"
        for i, k in enumerate((0, 55, 125, 180, 250)):
            q = math.radians(k); N.kamera(s, (3.4 * math.sin(q), -3.4 * math.cos(q), 1.0), (0, 0, .70), 62); s.frame_set(r_); s.render.filepath = str(ulos / f"k{i}.jpg"); bpy.ops.render.render(write_still=True)
    if tila == "kuva":
        import rantavesi as RV; RV.nayttamo(o, h, r_, koko, int(a[2]), ulos, loki)
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
