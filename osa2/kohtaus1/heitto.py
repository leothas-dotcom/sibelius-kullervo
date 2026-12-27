"""Poika heittää leivän, koko liike tallenteesta. -- <ulos> <LxK> <näytteet> [alku:loppu:väli] (ruutuja 24/s, piirroksia joka toinen)"""
import math, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); osa = a[3] if len(a) > 3 else "0:132:2"; loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, nayttamo as N, poika8 as P8, liike as M, piirros, heittoaika as HA, rantavesi as RV; from otos import Otos
    koko = tuple(int(x) for x in a[1].split("x")); t0 = time.time(); o = Otos(HA.T0, HA.T1, 24); n = len(o.ruudut); h = P8.Poika8()
    e = M.Esitys(h.luut, HA.LIIKE, [(HA.T0, HA.T0 + HA.SIIRTO), (HA.T1, HA.T1 + HA.SIIRTO)], o.t, suunta=HA.SUUNTA, paikka=(0, 0), kierto_alku=0.0); P = e.P(); kes = (P["foot.L"] + P["foot.R"])[0] / 2; e.L = e.L - kes * [1, 0, 1] + np.array([HA.PAIKKA[0], -.135, -HA.PAIKKA[1]]); P = e.P()
    S = np.concatenate([P[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R")], 1); idx = piirros.pida(S, 2, 6, .03); print("piirroksia", len(set(idx[::2])), "ruutuja", n, file=loki)
    m0 = 46; h.esirulla(e, m0); f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=(.35, .95)); o.s.frame_start = int(ru[0]); h.laske_paita(int(ru[0]), int(ru[-1]), J / "build/osa2/poika/paita_heitto.npy", loki, liike_alku=f0); P8.numerot(h); print(f"paita {time.time() - t0:.1f} s, muotoja {len(h.muodot)}", file=loki)
    if len(a) > 4 and a[4] == "paita": print("VALMIS", file=loki); raise SystemExit
    k = RV.nayttamo(o, h, None, koko, int(a[2]), ulos, loki, HA.KAMERA); r = int(round((HA.IRTI - HA.T0) * 24)); irti = h.P["finger3-1.R"][m0 + r]
    np.savez(ulos / "kohdat.npz", irti=irti, jalka=np.stack([h.P["foot.L"][m0:], h.P["foot.R"][m0:]], 1), idx=idx, vesi=.0)
    for i in range(*(int(x) for x in osa.split(":"))):
        if i >= n or (ulos / f"{i:05d}.npz").exists(): continue
        j = int(idx[i]); o.s.frame_set(f0 + j); h.aseta_paita(j); k["aika"].default_value = i / 24; RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}"); print(i, j, file=loki)
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except SystemExit: pass
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
