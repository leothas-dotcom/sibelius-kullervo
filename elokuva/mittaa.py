"""Blenderissä: mittaa.py -- <uloskansio> <otokset pilkuin>. Jokaisesta otoksesta 9 kohtaa: läpimenot (lapaisy.raportti), jalan liuku ja leijunta, pään nykäys, kääntymisnopeus."""
import importlib, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / os.environ.get("LOKI", "loki.txt"), "w", buffering=1)
import bpy
import numpy as np
import hahmo, lapaisy as Lp, jarvi
O = importlib.import_module(os.environ.get("ELOKUVA", "demo"))
from otos import Otos
oikea = hahmo.Ihminen.__init__
tehdyt = []
def seuraa(self, *x, **k):
    oikea(self, *x, **k); tehdyt.append(self)
hahmo.Ihminen.__init__ = seuraa
import pyora
pyorat, alku_p = [], pyora.Pyora.__init__
def seuraa_p(self, *x, **k):
    alku_p(self, *x, **k); pyorat.append(self)
pyora.Pyora.__init__ = seuraa_p
if os.environ.get("ELOKUVA") == "alku":                       # puut, ruoko ja kivet eivät vaikuta mittaukseen
    import ranta
    ranta.puusto = ranta.ruovikko = ranta.rantakivet = lambda *a, **k: None
jarvi.maasto = lambda *x, **k: (None, 0)                     # maisema ei vaikuta mittaukseen
if os.environ.get("ELOKUVA") in ("metsa", "tuisku"):          # metsä, pilvet, kiteet ja porot eivät vaikuta hänen kehonsa mittaukseen
    import metsa, tunturi
    class Tyhja:
        def __init__(self, *a, **k): self.p, self.ob = [], None
        def __getattr__(self, n): return lambda *a, **k: []
    metsa.Metsa = metsa.Pilvet = metsa.Kiteet = tunturi.Tuisku = Tyhja
    metsa.ei_pudotusta = lambda *a, **k: None
    metsa.maa_verkot = lambda *a, **k: setattr(metsa.NYKY, "hanki", Tyhja())
    import hanki
    hanki.Hanki = Tyhja
    hanki.tulojalki = hanki.pyoran_jaljet = lambda *a, **k: None
    if hasattr(O, "Syttyvat"): O.Syttyvat = Tyhja
for n, t0, t1, fn in O.otokset():
    if a[1] != "kaikki" and n not in a[1].split(","):
        continue
    try:
        tehdyt.clear(); pyorat.clear(); o = Otos(t0, t1, 24); fn(o)
        e0 = getattr(o, "esirulla", (1, 0))[0]
        kohdat = {int(o.n * q) + 1 for q in (.0, .1, .2, .35, .5, .65, .8, .9, .99)}
        viat = []
        kangas = hasattr(o, "esirulla")
        if os.environ.get("KUVASSA"):                                                    # KUVASSA=1: missä niska on kuvassa joka 6. ruudulla (hartiat.py leikkaa niistä lähikuvat)
            import json
            from bpy_extras.object_utils import world_to_camera_view as WC
            from mathutils import Vector
            o.s.render.resolution_x, o.s.render.resolution_y = 1920, 960
            for h in tehdyt[-1:]:
                for i in range(0, o.n, 6):
                    if not getattr(o, "esirulla", None): o.s.frame_set(int(o.ruudut[i]))
                    for fn_ in o.paivitykset: fn_(o.t[i], i)
                    bpy.context.view_layer.update()
                    A, B = (WC(o.s, o.s.camera, Vector(np.asarray(h.P[l])[i].tolist())) for l in ("neck01", "head"))
                    print("KUVASSA", json.dumps([n, i, A.x, A.y, A.z, B.x, B.y]), file=loki)
            continue
        for f in range(e0 if kangas else 1, o.n + 1) if not os.environ.get("NOPEA") else ():                 # NOPEA=1: vain asennot luista, ei läpimenoja (sekunteja otokselta)
            if kangas or f in kohdat:
                o.s.frame_set(f)
            if f in kohdat:
                for h in tehdyt:
                    if os.environ.get("ELOKUVA") == "koti" and n[0] in "pk" and n not in ("p05", "p06", "p09c", "k06", "k07", "k08"):          # suljettu ovi ja ovenpieli ovat tasossa: mikään hänestä ei saa mennä niiden läpi
                        import bpy, talo as TA
                        dg = bpy.context.evaluated_depsgraph_get()
                        for ob in h.osat:
                            if ob.type != "MESH": continue
                            me = ob.evaluated_get(dg).data
                            V = np.empty(len(me.vertices) * 3, np.float32)
                            me.vertices.foreach_get("co", V)
                            V = V.reshape(-1, 3) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
                            q = V[(np.abs(V[:, 0]) < .61) & (V[:, 2] > TA.LAT) & (V[:, 2] < TA.LAT + 2.0) & (V[:, 1] > -.9)]
                            if len(q) and q[:, 1].max() > TA.OVI_Y + .006:
                                viat.append((f, "OVEN LÄPI", ob.name, int((q[:, 1] > TA.OVI_Y + .006).sum()), f"{1000 * (q[:, 1].max() - TA.OVI_Y):.0f} mm", min(h.P, key=lambda l: np.linalg.norm(np.asarray(h.P[l])[min(f - 1, len(h.P[l]) - 1)] - q[q[:, 1].argmax()])), [round(float(x), 2) for x in q[q[:, 1].argmax()]]))
                    for v in Lp.raportti(h, None) + (Lp.pyora(h, pyorat[-1]) if pyorat and n not in ('a01', 'a02', 'a02b') else []):
                        viat.append((f, *v))
        for h in tehdyt:
            H = np.asarray(h.P["head"]); nyk = np.abs(np.diff(H, 3, axis=0)).max() if len(H) > 4 else 0
            liuku = []
            for p in "LR":
                X = np.asarray(h.P[f"toe2-1.{p}"]); m = X[1:, 2] < X[:, 2].min() + .015; s = np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1) * 24
                liuku.append(round(float(np.percentile(s[m], 90)) if m.any() else 0, 2))
            kasi = []
            for p in "LR":                                                                          # ranne ja kyynärpää: ihmisen rajoissa joka ruudulla
                Pw, Pe, Ps, Pf = (np.asarray(h.P[f"{l}.{p}"]) for l in ("wrist", "lowerarm01", "upperarm01", "finger3-1"))
                kul = lambda u, v: np.degrees(np.arccos(np.clip((u * v).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) + 1e-9), -1, 1)))
                ra, ky = kul(Pw - Pe, Pf - Pw), kul(Pe - Ps, Pw - Pe)
                kasi.append(f"{p}: ranne {ra.max():.0f} kyynär {ky.min():.0f}-{ky.max():.0f}" + (f" KÄSI VÄÄRIN ruutu {int(ra.argmax())}" if np.percentile(ra, 95) > 58 or ky.max() > 152 else "") + (f" NYKÄISY yli 80 astetta ruuduissa {np.flatnonzero(ra > 80)[[0, -1]].tolist()}" if (ra > 80).any() else ""))
            d = np.asarray(h.P["upperarm01.L"])[:, :2] - np.asarray(h.P["upperarm01.R"])[:, :2]
            su = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k = min(12, len(su) - 1)                  # hartiat: suurin kääntyminen puolessa sekunnissa ja koko otoksessa
            ka = (int(np.degrees(np.abs(su[k:] - su[:-k]).max())), int(np.degrees(np.ptp(su)))) if k > 0 else (0, 0)
            R_ = np.asarray(h.P["root"]); su_ = np.degrees(su + 0.0)                                  # jatkuvuus: missä hän on ja minne päin, otoksen alussa ja lopussa (verrataan edelliseen otokseen)
            print(f"PAIKKA {n} {getattr(h, 'nimi', '')} t {t0:.2f}-{t1:.2f} alku {R_[0, 0]:.2f} {R_[0, 1]:.2f} z {R_[0, 2]:.2f} suunta {su_[0]:.0f} loppu {R_[-1, 0]:.2f} {R_[-1, 1]:.2f} z {R_[-1, 2]:.2f} suunta {su_[-1]:.0f}", file=loki)
            print(n, "läpimenot:", viat or "EI YHTÄÄN", "| jalan liuku m/s (p90)", liuku, "| pään nykäys", round(float(nyk), 4), "|", "; ".join(kasi), "| kääntyy ° (½ s, koko)", ka, "PYÖRÄHDYS" if ka[0] > 100 or ka[1] > 200 else "", file=loki)
    except Exception:
        print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
print("VALMIS", file=loki)
