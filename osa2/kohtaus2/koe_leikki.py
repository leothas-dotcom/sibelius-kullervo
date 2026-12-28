"""Niityn koekuvat: leikkikalut, puuskat ja jälki (leikki.py, niitty.py). -- <ulos> <koon kerroin> <näytteet> <K88 T89.5 ...>
Kaikki kuvat yhdellä Blenderillä. Tulos on kansiossa <ulos>/<otos>/ samoilla nimillä kuin kuvaus.py:llä, joten maalaus.py <otos> <ulos>/<otos> <maalatut> kaikki maalaa ne. Poika on sijainen: seisonta 113_16 otoksen reitillä (OIKEA=1: otoksen oikea liike liikkeet.py:stä).
Lokiin: kuvien ajat, muisti ja LASKE=1: kuinka monta pistettä kustakin tikusta näkyy."""
import ast, importlib.util, math, os, pathlib, subprocess, sys, time, traceback, types
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1, encoding="utf8")
_k = ast.parse((J / "osa2/kohtaus2/kuvaus.py").read_text(encoding="utf8")); exec(compile(ast.Module([n for n in _k.body if isinstance(n, ast.FunctionDef)], []), "kuvaus.py", "exec"))      # lataa, ohjeet, talteen: samat kuin oikeassa kuvauksessa


def muisti(): return int("".join(c for c in subprocess.run(["tasklist", "/FI", f"PID eq {os.getpid()}", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="ignore").stdout.split('","')[-1] if c.isdigit())) / 1048576


def poika(o, h, kuvat, LI):
    """Koekuvien asennot peräkkäisiin ruutuihin."""
    import numpy as np
    import liikkeet as L1
    e = L1.seiso(o, h, math.pi); P = e.P(); kes = (P["foot.L"] + P["foot.R"]) / 2; paikka = []
    for ni, t in kuvat: r = OT.OTOKSET[ni]["reitti"]; paikka.append([np.interp(t, [q[0] for q in r], [q[1][c] for q in r]) for c in (0, 1)])
    paikka = np.array(paikka + [paikka[-1]] * (e.n - len(paikka))); e.L = e.L - kes * [1, 0, 1] + np.column_stack([paikka[:, 0], np.asarray(OT.korkeus("niitty", *paikka.T)) - OT.JALKA, -paikka[:, 1]])
    for i, (ni, t) in enumerate(kuvat if os.environ.get("OIKEA") == "1" else []):
        if not {"liike", "jatkaa"} & set(OT.OTOKSET[ni]): continue
        T0, T1 = OT.OTOKSET[ni]["t"]; tt = np.arange(T0, T1 + .04, 1 / 24); q = LI.esitys(ni, types.SimpleNamespace(t=tt), h); j = int(np.clip(round((t - T0) * 24), 0, len(tt) - 1)); e.L[i] = q.L[j]
        for l in e.G: e.G[l][i] = q.G[l][j]
    return e


try:
    import bpy, numpy as np, poika8 as P8, rantavesi as RV, nayttamo as N; from otos import Otos
    OT, LI, NI = lataa("otokset"), lataa("liikkeet"), lataa("niitty"); LE = NI.LE; ke, nay = float(a[1]), int(a[2]); kuvat = [(x[0], float(x[1:])) for x in a[3:]]; t0 = time.time(); o = Otos(0.0, len(kuvat) / 24, 24); h = P8.Poika8(); e = poika(o, h, kuvat, LI); ru = o.ruudut; h.esita(e, ru, kourat=.3); o.s.frame_start = int(ru[0]); h.laske_paita(int(ru[0]), int(ru[-1]), None, loki, liike_alku=int(ru[0])); P8.numerot(h); print(f"poika {time.time() - t0:.1f} s", file=loki)
    NI.nayttamo(o, h, None, (600, 400), nay, ulos, loki, OT.OTOKSET[kuvat[0][0]]["kamera"]); ohjeet(o.s, ulos); print(f"näyttämö {time.time() - t0:.1f} s", file=loki)
    if os.environ.get("LASKE") == "1": [setattr(x, "pass_index", 100 + j) for j, x in enumerate(LE._T["tikut"])]      # mittaus: jokaisella tikulla oma numero (ei maalata)
    muunnos = os.environ.get("KOKEILE", "").split("||")                                    # vertailu samalla näyttämöllä: ennen kuvaa i ajettava muutos, erottimena ||
    for i, (ni, t) in enumerate(kuvat):
        nimi = None
        if i < len(muunnos) and muunnos[i]: exec(muunnos[i]); nimi = f"{i:05d}"
        q = OT.OTOKSET[ni]; D = ulos / ni; D.mkdir(exist_ok=True); koko = tuple(int(round(x * ke / 2)) * 2 for x in q["koko"]); s = o.s; s.render.resolution_x, s.render.resolution_y = koko; bpy.data.objects.remove(s.camera); N.kamera(s, *q["kamera"]); s.camera.data.clip_end, s.camera.data.sensor_fit = 9000, "HORIZONTAL"; s.view_settings.exposure = OT.VALOTUS.get(ni, 0); nimi = nimi or f"{round((t - q['t'][0]) * 24):05d}"
        for n in s.node_tree.nodes:
            if n.type == "OUTPUT_FILE": n.base_path = str(D)
        s.frame_set(int(ru[i])); h.aseta_paita(i); NI.ajassa(t); np.savez(D / "kamera.npz", p=np.array(q["kamera"][0]), k=np.array(q["kamera"][1]), mm=np.array(q["kamera"][2])); t1 = time.time(); RV.kuvaa(s, koko, D, nimi, nimi); talteen(D, koko, nimi); E = np.load(D / f"{nimi}.npz")["esi"]; print(ni, t, koko, f"{time.time() - t1:.1f} s, muisti {muisti():.1f} Gt", f"tikkujen pisteet {[int((E == 100 + j).sum()) for j in range(10)]}" if os.environ.get("LASKE") == "1" else "", file=loki)
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
