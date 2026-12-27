"""Reitit ylhäältä ennen kuvaamista: poika, joutsenet, kivet ja kameran näkökulma jokaisesta otoksesta. -- <ulos>   ; sitten .venv python osa2/kohtaus1/kartta.py piirra <ulos> <kuva>"""
import math, pathlib, sys, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
import numpy as np, otokset as OT
if len(sys.argv) > 1 and sys.argv[1] == "piirra":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    D = pathlib.Path(sys.argv[2]); d = np.load(D / "reitit.npz"); O_ = [o for o in OT.JARJESTYS if OT.OTOKSET[o].get("poika", True)]; fig, ax = plt.subplots(3, math.ceil(len(O_) / 3), figsize=(25, 15)); X, Y, Z = d["X"], d["Y"], d["Z"]
    for a, o in zip(ax.ravel(), O_):
        q = OT.OTOKSET[o]; c = q["paikka"]; a.contourf(X, Y, Z, [-9, -.3, -.15, 0, .3, 9], colors=["#4a76a8", "#7ba0c0", "#a9c0c8", "#d8cba8", "#b9aeb0"]); [a.add_patch(plt.Circle((x, y), r * 1.1, color="#6b5a50")) for x, y, r in d["kivet"]]
        for s, v in (("L", "r"), ("R", "m")): a.plot(*d[f"{o}_{s}"][:, :2].T, v, lw=.8)
        a.plot(*d[f"{o}_paa"][:, :2].T, "k", lw=2); a.plot(*d[f"{o}_paa"][0, :2], "go"); a.plot(*d[f"{o}_paa"][-1, :2], "rs"); t = np.linspace(*q["t"], 40)
        for k, v in zip(range(3 if q.get("joutsenet") else 0), ("w", "#444", "w")): r = np.array([OT.rata(o, k)(u) for u in t]); a.plot(r[:, 0], r[:, 1], v, lw=3); a.plot(*r[-1, :2], "^", color=v, ms=9)
        (kx, ky, kz), (tx, ty, _), mm = q["kamera"]; w = math.atan2(ty - ky, tx - kx)
        for g in (-1, 1): b = w + g * math.atan(18 / mm); a.plot([kx, kx + 14 * math.cos(b)], [ky, ky + 14 * math.sin(b)], "y-", lw=1.2)
        a.set_xlim(c[0] - 4.5, c[0] + 5.5); a.set_ylim(c[1] - 4, c[1] + 6); a.set_aspect("equal"); a.set_title(f"{o} {q['t']} {q['liike'][0]}")
        J_ = np.minimum(*[np.array([np.hypot(*(d[f"{o}_{s}"][:, None, :2] - d["kivet"][None, :, :2]).transpose(2, 0, 1)) - d["kivet"][None, :, 2] * 1.25]).min() for s in "LR"]); L = [round(float(min(np.hypot(*(d[f"{o}_paa"][i, :2] - np.array(OT.rata(o, k)(q["t"][0] + i / 24)[:2]))) for i in range(len(d[f"{o}_paa"])))), 2) for k in range(3 if q.get("joutsenet") else 0)]
        fL, fR = d[f"{o}_L"], d[f"{o}_R"]; print(o, "jalka-kivi", round(float(J_), 2), "poika-linnut", L, "alku", d[f"{o}_paa"][0].round(2), "loppu", d[f"{o}_paa"][-1].round(2), "nilkka alin/ylin", round(float(min(fL[:, 2].min(), fR[:, 2].min())), 2), round(float(np.minimum(fL[:, 2], fR[:, 2]).max()), 2))
    plt.tight_layout(); plt.savefig(sys.argv[3], dpi=62); sys.exit()
ulos = pathlib.Path(sys.argv[sys.argv.index("--") + 1]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import poika8 as P8, liikkeet as LI, rantavesi as RV; from otos import Otos
    h = P8.Poika8(); d = {}
    for nimi in OT.JARJESTYS:
        q = OT.OTOKSET[nimi]
        if not q.get("poika", True): continue
        o = Otos(q["t"][0], q["t"][1] + .04, 24); e = LI.esitys(q, o, h, lambda k, t: (*OT.rata(nimi, k)(t)[:2], .7)); P = e.P()
        for a, b in (("foot.L", "L"), ("foot.R", "R"), ("head", "paa")): d[f"{nimi}_{b}"] = np.stack([P[a][:, 0], -P[a][:, 2], P[a][:, 1]], 1)
        print(nimi, "ok", file=loki)
    X, Y = np.meshgrid(np.arange(-8, 10, .12), np.arange(-7, 12, .12)); np.savez(ulos / "reitit.npz", X=X, Y=Y, Z=LI.maa(X, Y), kivet=np.array(RV.ISOT), **d); print("VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
