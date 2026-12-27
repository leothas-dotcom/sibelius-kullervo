"""Niityn koekuvat ja mittaukset (niitty.py). -- <ulos> <leveys> <näytteet> <D77 E90.5 ...>
Jokaisesta kuvasta oma kansio <ulos>/<nimi> (raaka.jpg, ohjeet.npz, kamera.npz), jonka maalaa_kuva.py maalaa. Poika seisoo reitillään (seisonta 113_16) ja miehen sijaisena on 1,80 m korkea hahmo, josta näkyy vain varjo.
Lokiin: talon varjon reuna polulla säteillä mitattuna, muisti ja kuvien ajat."""
import math, os, pathlib, subprocess, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)


def mies(KR, Q):
    """Sijainen: pää, vartalo, kädet ja jalat kapseleina, 1,80 m."""
    import numpy as np
    osat = []
    for p, q, r0, r1 in (((0, 0, 1.52), (0, 0, 1.70), .095, .10), ((0, 0, 1.42), (0, 0, .95), .19, .16), ((-.10, 0, .92), (-.13, .05, .05), .085, .055), ((.10, 0, .92), (.13, -.05, .05), .085, .055), ((-.20, 0, 1.42), (-.29, 0, .80), .055, .042), ((.20, 0, 1.42), (.29, 0, .80), .055, .042)):
        u = np.linspace(0, 1, 9); s = np.interp(u, [0, .08, .92, 1], [.3, 1, 1, .3]) * (r0 + (r1 - r0) * u); v, f, _ = KR.putki(np.array(p) + (np.array(q) - p) * u[:, None], s, 12, 0); osat.append((v, f, {}))
    n, F = 0, []
    for v, f, _ in osat: F.append(f + n); n += len(v)
    V = np.concatenate([o[0] for o in osat]); V[:, 2] *= 1.80 / V[:, 2].max(); return Q.verkko("mies", V, np.concatenate(F), None)


def muisti(): return int("".join(c for c in subprocess.run(["tasklist", "/FI", f"PID eq {os.getpid()}", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="ignore").stdout.split('","')[-1] if c.isdigit())) / 1048576


def varjon_reuna(bpy, NI, x):
    """Kohta, jossa talo alkaa peittää auringon maan pinnalta katsottuna (muut esineet ohitetaan)."""
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get(); su = Vector((0, math.cos(NI.OT.KORKEUS), math.sin(NI.OT.KORKEUS)))
    def varjossa(y):
        p = Vector((x, y, float(NI.maa(x, y)) + .005))
        for _ in range(4000):
            ok, k, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, p, su)
            if not ok: return False
            if ob.name.startswith(("tupa", "aitta")): return True
            p = k + su * .002
        return False
    y0, y1 = 5.0, 22.0
    for _ in range(16): m = (y0 + y1) / 2; y0, y1 = (y0, m) if varjossa(m) else (m, y1)
    return (y0 + y1) / 2


try:
    import importlib.util
    import bpy, numpy as np, poika8 as P8, liikkeet as LI, liike as M, rantavesi as RV, nayttamo as N, paikat as Q; from otos import Otos
    sp = importlib.util.spec_from_file_location("k2_niitty", J / "osa2/kohtaus2/niitty.py"); NI = importlib.util.module_from_spec(sp); sys.modules["k2_niitty"] = NI; sp.loader.exec_module(NI); OT = NI.OT
    kuvat = [(x, x[0], float(x[1:])) for x in a[3:]]; t0 = time.time(); o = Otos(0.0, len(kuvat) / 24, 24); h = P8.Poika8(); KR, _s = LI.ranta()
    paikka = []
    for _x, ni, t in kuvat: r = OT.OTOKSET[ni]["reitti"]; y = float(np.interp(t, [q[0] for q in r], [q[1] for q in r])); paikka.append((0.0, y))
    paikka += [paikka[-1]] * (len(o.ruudut) - len(paikka)); paikka = np.array(paikka); e = LI.seiso(o, h, math.pi); P = e.P(); kes = (P["foot.L"] + P["foot.R"]) / 2; e.L = e.L - kes * [1, 0, 1] + np.column_stack([paikka[:, 0], np.asarray(OT.korkeus("niitty", *paikka.T)) - OT.JALKA, -paikka[:, 1]])
    ru = o.ruudut; h.esita(e, ru, kourat=.3); o.s.frame_start = int(ru[0]); h.laske_paita(int(ru[0]), int(ru[-1]), None, loki, liike_alku=int(ru[0])); P8.numerot(h); print(f"poika {time.time() - t0:.1f} s", file=loki)
    mi = mies(KR, Q); mi.visible_camera = False; lev, nay = int(a[1]), int(a[2]); NI.nayttamo(o, h, None, (lev, lev * 2 // 3), nay, ulos, loki, OT.OTOKSET[kuvat[0][1]]["kamera"]); print(f"näyttämö {time.time() - t0:.1f} s", file=loki)
    print("talon varjon reuna:", {x: round(varjon_reuna(bpy, NI, x), 2) for x in (-6.0, NI.PIIPPU_X, 0.0, 3.5, 4.8, 5.4)}, file=loki)
    for i, (nimi, ni, t) in enumerate(kuvat):
        q = OT.OTOKSET[ni]; D = ulos / nimi; D.mkdir(exist_ok=True); koko = (int(round(lev * q["koko"][0] / 1440 / 2)) * 2, int(round(lev * q["koko"][1] / 1440 / 2)) * 2); o.s.render.resolution_x, o.s.render.resolution_y = koko; bpy.data.objects.remove(o.s.camera); N.kamera(o.s, *q["kamera"]); o.s.camera.data.clip_end, o.s.camera.data.sensor_fit = 9000, "HORIZONTAL"
        for n in o.s.node_tree.nodes:
            if n.type == "OUTPUT_FILE": n.base_path = str(D)
        o.s.frame_set(int(ru[i])); h.aseta_paita(i); x, y = OT.mies_xy(t); mi.location = (x, y, float(NI.maa(x, y))); t1 = time.time(); NI.ajassa(t); t2 = time.time(); np.savez(D / "kamera.npz", p=np.array(q["kamera"][0]), k=np.array(q["kamera"][1]), mm=np.array(q["kamera"][2]))
        RV.kuvaa(o.s, koko, D, "raaka", "ohjeet"); print(nimi, koko, f"tuuli {t2 - t1:.2f} s, kuva {time.time() - t2:.1f} s, muisti {muisti():.2f} Gt", file=loki)
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
