"""Blenderissä: kosketus.py -- <uloskansio> <moduuli> <otos> [väli]. Joka ruudulta: käsien, polvien ja kenkien alin piste tien pinnasta (cm), ranteen taivutus (astetta), otsalampun paikka ja kulma pään suhteen."""
import importlib, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy
    import numpy as np
    import hahmo, harju_maa, pysakki, lapaisy as Lp
    from otos import Otos
    O = importlib.import_module(a[1])
    hah, maat, lamput = [], [], []

    def kerää(luokka, lista):
        alku = luokka.__init__
        def f(self, *x, **k):
            alku(self, *x, **k); lista.append(self)
        luokka.__init__ = f
    kerää(hahmo.Ihminen, hah); kerää(harju_maa.Penger, maat); kerää(pysakki.Otsalamppu, lamput)
    for n in ("jarvi", "kivet"):                                   # maisema ei vaikuta mittaukseen
        setattr(harju_maa, n, lambda *x, **k: None)
    n, t0, t1, fn = next(x for x in O.otokset() if x[0] == a[2])
    o = Otos(t0, t1, 24); fn(o)
    h, maa = hah[0], maat[0]
    d = {q.name.split("_", 1)[1]: q for q in h.vaatteet}
    vali = int(a[3]) if len(a) > 3 else 12
    nimet = [g.name for g in h.ob.vertex_groups]
    print("ruutu  aika   | käsi L R | polvi L R | kenkä L R (cm, + = ilmassa) | ranne L R ° | lamppu päästä: siirtymä mm, kierto ° | lampun etäisyys otsan ihosta mm | hihansuu L R | sormenpäät peukalosta (cm)", file=loki)
    lepo = None
    for f in range(o.esirulla[0] if hasattr(o, "esirulla") else 1, o.n + 1):
        o.s.frame_set(f)
        if f < 1 or ((f - 1) % vali and f != o.n):
            continue
        i = f - 1
        dg = bpy.context.evaluated_depsgraph_get()
        P = {k: np.asarray(v)[i] for k, v in h.P.items()}
        ali = lambda V: round(100 * float((V[:, 2] - np.asarray(maa(V[:, 0], V[:, 1]))).min()), 1) if len(V) else None
        K, _, T = Lp._puu(h.ob, dg)
        ho, ke, ne = (Lp._puu(d[k], dg)[0] for k in ("housut", "kengat", "neule"))
        kasi, polvi, kenka, ranne, hiha, sormi = [], [], [], [], [], []
        ko = o.n + 1
        G = lambda l: np.asarray(h.Gb[l])[-ko:][i]
        for p in "LR":
            r, s = P[f"wrist.{p}"], P[f"finger3-1.{p}"]
            e = (s - r) / np.linalg.norm(s - r)
            m = (np.linalg.norm(K - r, axis=1) < .24) & ((K - r) @ e > -.01)
            kasi.append(ali(K[m]))
            hiha.append(ali(ne[np.linalg.norm(ne - r, axis=1) < .16]))
            sormi.append([ali(K[np.linalg.norm(K - P[f'finger{j}-3.{p}'], axis=1) < .022]) for j in (1, 2, 3, 4, 5)])
            polvi.append(ali(ho[np.linalg.norm(ho - P[f"lowerleg01.{p}"], axis=1) < .13]))
            kenka.append(ali(ke[np.linalg.norm(ke - P[f"foot.{p}"], axis=1) < .26]))
            y = r - P[f"lowerarm01.{p}"]
            f0 = hahmo.C @ (h.luut[f"finger3-1.{p}"]["paa"] - h.luut[f"wrist.{p}"]["paa"])
            ranne.append(int(np.degrees(np.arccos(np.clip(e @ y / np.linalg.norm(y), -1, 1)))))
        riv = ""
        if lamput:
            L = lamput[0]
            pb = np.array(h.arm.evaluated_get(dg).matrix_world @ h.arm.evaluated_get(dg).pose.bones["head"].matrix)
            M0 = np.array(L.isa.evaluated_get(dg).matrix_world)
            S = np.linalg.inv(pb) @ M0
            lepo = S if lepo is None else lepo
            D = np.linalg.inv(lepo) @ S
            run = next(q for q in L.osat if "runko" in q.name)
            c = np.array(run.evaluated_get(dg).matrix_world.translation)
            riv = f"{1000 * np.linalg.norm(D[:3, 3]):.1f} {np.degrees(np.arccos(np.clip((np.trace(D[:3, :3]) - 1) / 2, -1, 1))):.2f} | {1000 * T.find_nearest(c.tolist())[3]:.1f} | luu-tyhjä {1000 * np.linalg.norm(pb[:3, 3] - M0[:3, 3]):.0f}"
        print(f"{f:4d} {o.t[i]:7.2f} | {kasi} | {polvi} | {kenka} | {ranne} | {riv} | hiha {hiha} sormenpäät {sormi}", file=loki)
    print("VALMIS", file=loki)
except Exception:
    print("VIRHE", traceback.format_exc(), file=loki)
