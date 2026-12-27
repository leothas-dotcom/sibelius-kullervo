"""Kasvot lähikuvassa: hämmästys, ilo ja suru läpipiirrettynä filmistä (kasvosiirto.py). Lihakset, katse ja pään liike ovat kaikki tallenteesta. -- <ulos> <LxK> <näytteet> [alku:loppu:väli]"""
import math, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
import numpy as np

SUUNTA, KORKO = math.radians(58), 1.35                                                   # kasvot oikealle, kolme neljäsosaa kameraan; piirretty ilme on hieman suurempi kuin filmattu
KAMERA = ((.10, -2.05, 1.18), (.13, 0.0, 1.085), 82)
# (elokuvan hetki, pätkä, filmin hetki): väliin pehmeä vaihto. Pätkän sisällä filmin oma vauhti.
JAKSOT = [(0.0, "hammastys", 182.0), (3.9, "ilo", 801.40), (6.6, "suru", 601.95)]; KESTO = 10.8
VIIVAT = [([33, 246, 161, 160, 159, 158, 157, 173, 133], 1.5), ([263, 466, 388, 387, 386, 385, 384, 398, 362], 1.5), ([70, 63, 105, 66, 107], 1.3), ([300, 293, 334, 296, 336], 1.3), ([78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], 1.3), ([78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308], .7), ([98, 97, 2, 326, 327], .6)]


def tila(t):
    """Lihakset {yksikkö: 0..1}, pää (nyökkäys, kääntö, kallistus) ja katse (sivulle, alas) asteina hetkellä t."""
    from kasvosiirto import MO, YKSIKOT; d = tila.__dict__.setdefault("d", dict(np.load(MO / "lihakset.npz")))
    def pat(n, f):
        T = d[f"{n}_t"]; f = f if f <= T[-1] else T[-1] - abs((f - T[-1]) % 1.0 - .5) * (.5 if n == "ilo" else .9); i = int(np.clip(np.searchsorted(T, f), 0, len(T) - 1)); return np.r_[d[f"{n}_w"][i], d[f"{n}_kul"][i], d[f"{n}_kat"][i]]      # loppuun ehtinyt pätkä elää viimeisen puolen sekunnin sisällä
    k = max(i for i, j in enumerate(JAKSOT) if t >= j[0]); a, n, f = JAKSOT[k]; x = pat(n, f + t - a)
    if k and t - a < .45: e = JAKSOT[k - 1]; u = (t - a) / .45; u = u * u * (3 - 2 * u); x = pat(e[1], e[2] + t - e[0]) * (1 - u) + x * u
    return {l: min(1.05, KORKO * float(w)) for n, w in zip(d["nimet"], x[:-5]) for l in YKSIKOT[str(n)]}, x[-5:-2], x[-2:]


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
    try:
        import bpy, poika8 as P8, poika as PO, liike as M, piirros, rantavesi as RV; from otos import Otos; from bpy_extras.object_utils import world_to_camera_view as wc
        koko = tuple(int(x) for x in a[1].split("x")); t0 = time.time(); o = Otos(0, KESTO, 24); n = len(o.ruudut); h = P8.Poika8()
        e = M.Esitys(h.luut, "111_33", [(0, 10.2), (KESTO, 10.21)], o.t, suunta=SUUNTA, paikka=(0, 0), kierto_alku=0.0); P = e.P(); kes = (P["foot.L"] + P["foot.R"])[0] / 2; e.L = e.L - kes * [1, 0, 1] - np.array([0, .135, 0]); T = [tila(t) for t in o.t]
        A = {l: np.array([x[0].get(l, 0) for x in T]) for l in h.yksikot}; kul, kat = np.radians([x[1] for x in T]), np.radians([x[2] for x in T]); I = np.tile(np.eye(3), (n, 1, 1)); ax = lambda v, x: M.kierto_akselista(np.tile(np.array(v, float), (n, 1)), x)
        H0 = e.G["head"].copy(); R = H0 @ ax((0, 1, 0), kul[:, 1]) @ ax((1, 0, 0), kul[:, 0]) @ ax((0, 0, 1), kul[:, 2]) @ np.transpose(H0, (0, 2, 1)); e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, R)      # filmin pään liike pojan pään omissa akseleissa
        for p in "LR": e.G[f"eye.{p}"] = e.G["head"] @ ax((0, 1, 0), kat[:, 0]) @ ax((1, 0, 0), kat[:, 1])
        idx = piirros.pida(np.concatenate([np.array(list(A.values())).T * .30, kul * .8, kat * .5], 1), 2, 6, .030); print("piirroksia", len(set(idx[::2])), "/", n // 2, file=loki); e.G = {l: g[idx] for l, g in e.G.items()}
        m0 = 46; h.esirulla(e, m0); f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=.3); o.s.frame_start = int(ru[0]); h.laske_paita(int(ru[0]), f0 + 16, J / "build/osa2/poika/paita_seisoo.npy", loki); P8.numerot(h); print(f"paita {time.time() - t0:.1f} s", file=loki)
        for ob in h.kasvot:
            sk = ob.data.shape_keys
            for kb in sk.key_blocks[1:]: kb.value = 0.0
            ac = bpy.data.actions.new(ob.name + "_ilme"); sk.animation_data_create()
            for l, w in A.items():
                if l in sk.key_blocks and w.max() > 1e-4: h._kayra(ac, f'key_blocks["{l}"].value', o.ruudut, w[idx][:, None], yksi=True)
            sk.animation_data.action = ac
            if hasattr(ac, "slots") and len(ac.slots): sk.animation_data.action_slot = ac.slots[0]
        k = RV.nayttamo(o, h, None, koko, int(a[2]), ulos, loki, KAMERA); d = np.load(J / "build/osa2/mocap/lihakset.npz")["pohja"]; vk = np.searchsorted(h.kay, d)
        def viivat():
            ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); mw = ev.matrix_world; f = lambda i: wc(o.s, o.s.camera, mw @ me.vertices[int(vk[i])].co); x, y = f(10), f(152); mi = math.hypot((x.x - y.x) * koko[0], (x.y - y.y) * koko[1]) / 260; r = [[q, f(i).x * koko[0], (1 - f(i).y) * koko[1], max(.5, lev * mi)] for q, (V, lev) in enumerate(VIIVAT) for i in V]; ev.to_mesh_clear(); return np.array(r, np.float32)
        for i in range(*(int(x) for x in (a[3] if len(a) > 3 else f"0:{n}:2").split(":"))):
            if i >= n or (ulos / f"{i:05d}.npz").exists(): continue
            o.s.frame_set(f0 + i); k["aika"].default_value = i / 24; RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}"); np.save(ulos / f"{i:05d}_viivat.npy", viivat())
        print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
    except Exception: print("VIRHE", traceback.format_exc(), file=loki)


if __name__ == "__main__": main()
