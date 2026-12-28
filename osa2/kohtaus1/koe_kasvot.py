"""Pojan kasvojen koekuvat: otoksen f paikka ja kuvakulma lähikuvana, liike tallenteesta, maalari kohtauksen 1 oma.
Blender:  LAITE=CPU bash osa2/yksi.sh ../osa2/kohtaus1/koe_kasvot.py <ulos> <odotus_s> tausta [näytteet]          maisema ilman poikaa kerran
          LAITE=CPU bash osa2/yksi.sh ../osa2/kohtaus1/koe_kasvot.py <ulos> <odotus_s> liike <näytteet> <nimi@alku:loppu[+nimi@alku:loppu][:väli]> ...   väli ruutuina (24/s); ilman väliä kuusi kuvaa; + = toinen tallenne jatkaa samassa rivissä; lepo = ilman ilmettä; VALO=kork,sivu,teho,kulma,heijaste
Python:   koe_kasvot.py <ulos> maalaa [N]     yhdistää maiseman ja pojan ja maalaa  (kuvat <ulos>/<pätkä>/m); tausta on kansiossa <ulos>/../tausta
          koe_kasvot.py <ulos> vertaa        sama liike lähteessä ja pojan valmiissa verkossa samoilla ruuduilla
          koe_kasvot.py <ulos> koosta <arkki.jpg> <nayte.mp4> [riveittäin kuvien numerot]"""
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))
from cuet import cue                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
import math
import os
import pathlib
import sys
import time
import traceback

J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
KOKO, OTOS, ALKU = (720, 720), "f", cue("kasvot_odottaa")
KAMERA = ((2.18, 4.54, 1.03), (2.854, 2.885, 1.047), 242)                                  # otoksen f paikka ja suunta, pidempi polttoväli: kasvot täyttävät kuvan
KATSO = (3.20, 6.6, .75)                                                                    # mihin hän katsoo: 32 astetta kameran ohi. Otoksessa f kulma on 46 astetta, ja silloin toinen silmä jää nenän taakse ja ilmeestä näkyy puolet
KORK, SIVU, TEHO, KULMA, HEIJASTE = 26, 50, .75, 9, 4.0                                   # lähikuvan aurinko: korkeus ja kulma kasvojen suunnasta (asteina), teho kohtauksen auringosta, valon koko asteina (pehmeä varjon raja), veden heijaste kasvoihin (sama valo kuin kuvaus.py:n "heijaste")


def rivi(x):
    """'nimi@a:b+nimi2@c:d[:väli]' -> ([(nimi, alku, loppu)], kesto s, väli tai None)."""
    P, vali = [], None
    for o in x.split("+"):
        n, _, q = o.partition("@"); q = [float(z) for z in q.split(":")] if q else [0, .04, 1]; P.append((n, q[0], q[1])); vali = int(q[2]) if len(q) > 2 else vali
    return P, sum(b - a for _, a, b in P), vali


def hetki(P, t):
    """Rivin hetki t -> (tallenne, sen oma aika, aika vaihdosta tähän tallenteeseen; rivin ensimmäisessä 9, koska sen vaihto on kuvan ulkopuolella)."""
    for j, (n, a, b) in enumerate(P):
        if t < b - a - 1e-6 or j == len(P) - 1: return n, a + t, t if j else 9.0
        t -= b - a


def vertaa(U):
    """Lähde ja poika samoilla ruuduilla: samat MediaPipe-pisteet lähteen videosta ja pojan valmiista Blender-verkosta. Pään kulmat asteina, kasvojen liike promilleina kasvon leveydestä."""
    import numpy as np, kasvot as KA
    U = pathlib.Path(U); VAK = [10, 151, 9, 8, 168, 6, 197, 127, 356, 234, 454, 103, 332, 109, 338, 33, 263, 133, 362]; nimet = "suupieli ylös|suupieli ulos|poski ylös|alaluomi ylös|silmäaukko|kulman sisäpää|kulman ulkopää|suun korkeus".split("|")
    def kabsch(a, b): ca, cb = a.mean(0), b.mean(0); u, _, v = np.linalg.svd((b - cb).T @ (a - ca)); R = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v; return R, cb - R @ ca
    def piirteet(L): y = L[..., 1]; m = lambda *i: y[..., list(i)].mean(-1); nu = m(33, 133, 362, 263); return np.stack([m(61, 291), (L[..., 291, 0] - L[..., 61, 0]) / 2, m(205, 425, 50, 280), m(145, 153, 144, 374, 380, 373) - nu, m(159, 158, 160, 386, 385, 387) - m(145, 153, 144, 374, 380, 373), m(55, 107, 285, 336) - nu, m(70, 46, 300, 276) - nu, m(37, 0, 267) - m(84, 17, 314)], -1) * 1000
    F_ = [np.load(f) for D in sorted(p for p in U.iterdir() if p.is_dir() and p.name[0].isdigit() and "lepo" not in p.name) for f in sorted(D.glob("*_mitta.npz"))]
    for n in dict.fromkeys(str(f["nimi"]) for f in F_):
        F = [f for f in F_ if str(f["nimi"]) == n and float(f["alusta"]) > .6]                 # tallenteesta toiseen vaihtuva hetki ei kuulu kummallekaan
        q = np.load(KA.LIIKE / f"{n.lstrip('~')}.npz", allow_pickle=True); pe = [-1, 1, -1] if n[0] == "~" else [1, 1, 1]; T = np.array([float(f["t"]) for f in F]); P = np.array([f["p"] for f in F], float); r = KA.rigi(); z = np.load(KA.VASTAAVUUS); p0 = np.einsum("ij,ijk->ik", z["bar"], (r.v + r.siirto({}))[z["tri"]]); W = np.linalg.norm(p0[234] - p0[454]); Q = np.zeros_like(P); RR = []
        for i, p in enumerate(P): R, c = kabsch(p0[VAK], p[VAK]); Q[i] = (p - c) @ R - p0; RR.append(R)
        ota = lambda X: np.stack([np.interp(T, q["aika"], X[:, j]) for j in range(X.shape[1])], 1); S = ota(piirteet(q["pisteliike"].astype(float) / KA.LEVEYS)); B = piirteet(Q / W); k = ota(q["paa_kulmat"] - q["paa_perus"]) * pe; RR = np.array(RR); RL = KA.paan_kierto(k); E0 = RR[0] @ RL[0].T; ero = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", np.einsum("ij,njk->nik", E0, RL), RR) - 1) / 2, -1, 1)))
        print(f"{n}  {len(T)} piirrosta, {T[0]:.1f}-{T[-1]:.1f} s · pään asento poikkeaa lähteestä keskimäärin {ero.mean():.1f}, enintään {ero.max():.1f} astetta")
        for j, x in enumerate(nimet): a, b = S[:, j], B[:, j]; print(f"   {x:16s} lähteessä {np.ptp(a):5.0f}  pojalla {np.ptp(b):5.0f}  samassa tahdissa {np.corrcoef(a, b)[0, 1] if min(np.ptp(a), np.ptp(b)) > 4 else float('nan'):5.2f}")


def pojan_kuva(s, ulos, nimi, D):
    """Yksi ruutu: väri ja peitto (png) sekä maalarin ohjeet (npz)."""
    import bpy, numpy as np
    s.render.filepath = str(D / f"{nimi}.png"); bpy.ops.render.render(write_still=True); d = {}; W, H = KOKO
    for ni in ("nor", "esi", "suu"):
        f = next(ulos.glob(ni + "_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(H, W, 4)[::-1, :, :3]; d[ni] = x[..., 0].round().astype(np.uint8) if ni == "esi" else (np.clip(x, -1, 1) * 127).round().astype(np.int8); bpy.data.images.remove(im); f.unlink()
    np.savez_compressed(D / f"poika_{nimi}.npz", **d)


def blender(a):
    ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
    try:
        import bpy, numpy as np, poika8 as P8, piirros, rantavesi as RV, maisema as MS, otokset as OT, kasvot as KA, liikkeet as LI, nayttamo as N; from otos import Otos
        t0 = time.time(); q0 = OT.OTOKSET[OTOS]
        if a[1] == "tausta":
            o = Otos(ALKU, ALKU + .04, 24); k = MS.nayttamo(o, None, None, KOKO, int(a[2]) if len(a) > 2 else 16, ulos, loki, KAMERA); o.s.frame_set(1); k["aika"].default_value = ALKU + 10; MS.pilvet_nousevat(ALKU); RV.kuvaa(o.s, KOKO, ulos, "tausta", "tausta"); print(f"{time.time() - t0:.1f} s VALMIS", file=loki); return
        nay = int(a[2]); patkat = [rivi(x) for x in a[3:]]; ALUT = np.cumsum([0] + [kesto + .8 for _, kesto, _ in patkat])
        o = Otos(ALKU, ALKU + ALUT[-1] + .1, 24); h = P8.Poika8(); print(f"poika {time.time() - t0:.1f} s", file=loki); q = dict(q0, t=(ALKU, ALKU + float(ALUT[-1]) + .1), liike=("seiso", None), katso=[(ALKU, KATSO)]); e = LI.esitys(q, o, h, None); su = e.G["head"][0][:, 2].copy(); n = len(o.ruudut)
        J_ = []                                                                              # rivien väliin 0,7 s, jossa vaihto tapahtuu: sitä ei kuvata
        for i, ((P, _, _), z) in enumerate(zip(patkat, ALUT)):
            z = ALKU + float(z) + (.7 if i else 0)
            for j, (x, p0, p1) in enumerate(P): e_ = .7 if i and j == 0 else 0; J_.append((z - e_, "tyyni" if x == "lepo" else x, p0 - e_)); z += p1 - p0
        A, lisa = KA.kasvoille(h, e, o.t, J_)
        for i in [i for i, (P, _, _) in enumerate(patkat) if P[0][0] == "lepo"]: j = (o.t >= ALKU + ALUT[i]) & (o.t < ALKU + ALUT[i + 1]); [A[k_].__setitem__(j, 0) for k_ in A]
        mitat = [e.P()["head"], e.G["head"][:, :, 2] * .25, lisa]; idx = piirros.pida(np.concatenate(mitat, 1), 2, 6, .03); m0 = 48; h.esirulla(e, m0); f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n)
        jj = np.r_[np.arange(m0), m0 + idx]; e.G, e.L = {l: g[jj] for l, g in e.G.items()}, e.L[jj]; h.esita(e, ru, kourat=.3); s = o.s; s.frame_start = int(ru[0]); P8.numerot(h); KA.avaimet(h, o.ruudut, {l: w[idx] for l, w in A.items()}); print(f"liike {time.time() - t0:.1f} s", file=loki)
        # valo: kohtauksen taivas, matala pehmeä aurinko hänen sivultaan kameran vastakkaiselta puolelta, rannan lämmin heijaste
        va = [float(x) for x in os.environ.get("VALO", f"{KORK},{SIVU},{TEHO},{KULMA},{HEIJASTE}").split(",")]; au = MS.valo(o); ks = math.atan2(su[0], su[2]); au.data.energy, au.data.angle = MS.AURINGON_TEHO * va[2], math.radians(va[3])
        r = np.array(KAMERA[0]) - np.array(KAMERA[1]); kk = math.atan2(r[0], -r[1]); si = -1 if math.sin(kk - ks) > 0 else 1; az = ks + si * math.radians(va[1]); au.rotation_euler = (math.radians(-90) + math.radians(va[0]), 0, math.pi + az - math.pi); print("kasvot", round(math.degrees(ks)), "kamera", round(math.degrees(kk)), "aurinko", round(math.degrees(az)), file=loki)
        d_ = np.array([math.sin(az) * math.cos(math.radians(va[0])), -math.cos(az) * math.cos(math.radians(va[0])), math.sin(math.radians(va[0]))]); from mathutils import Vector; au.rotation_euler = Vector(d_).to_track_quat("Z", "Y").to_euler()
        c, kohde = KAMERA[0], (*q0["paikka"], 1.05); la = N.valo(s, (c[0] * .75 + kohde[0] * .25 + .35, c[1] * .75 + kohde[1] * .25, .12), kohde, va[4], 1.4, (1.0, .93, .80), "Heijaste"); la.visible_glossy = False
        import paikat as Q; g = Q.verkko("ranta", [np.array(p, float) for p in ((-30, -30, .0), (30, -30, .0), (30, 30, .0), (-30, 30, .0))], [(0, 1, 2, 3)], N.aine("Ranta", (.36, .31, .24), .9)); g.visible_camera = False
        N.renderi(s, KOKO, nay, liike=False); s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; s.render.film_transparent = True; N.kamera(s, *KAMERA); s.camera.data.sensor_fit = "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
        s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
        for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
            f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
        s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
        for i, (P, kesto, vali) in enumerate(patkat):
            D = ulos / f"{i}_{P[0][0].replace('~', 'p')}"; D.mkdir(exist_ok=True); m = int(round(kesto * 24)); i0 = int(round((ALUT[i] + (.7 if i else 0)) * 24)); kuvat = range(0, m, vali) if vali else [int(round(z)) for z in np.linspace(0, m - 1, 6)]
            for k in kuvat:
                j = int(idx[i0 + k]); F = D / f"ohje_{k:05d}.npz"
                if F.exists(): continue
                s.frame_set(f0 + j); ed = [w for w in D.glob("ohje_*.npz") if int(np.load(w)["piirros"]) == j]
                if ed: np.savez(F, piirros=j, kuva=str(np.load(ed[0])["kuva"])); continue      # sama piirros on jo kuvattu
                pojan_kuva(s, ulos, f"{k:05d}", D); np.save(D / f"{k:05d}_viivat.npy", KA.viivat(h, o, KOKO)); x, tx, alusta = hetki(P, (j - i0) / 24); np.savez(D / f"{k:05d}_mitta.npz", p=KA.pisteet(h), t=tx, nimi=x, alusta=alusta); np.savez(F, piirros=j, kuva=f"{k:05d}"); print(x, k, f"{time.time() - t0:.1f}", file=loki)
        print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
    except Exception: print("VIRHE", traceback.format_exc(), file=loki)


def _yksi(x):
    import cv2, numpy as np, maalaus as MA, otokset as OT
    D, k, raja, T = x; OT.OTOKSET[OTOS] = dict(OT.OTOKSET[OTOS], kamera=KAMERA, koko=KOKO, ajo=None); im = MA.ruutu(OTOS, D, k, raja); cv2.imwrite(str(D / f"m/{k:05d}.jpg"), (im[..., ::-1] * 255 + .5).astype(np.uint8), [1, 95]); return k


def maalaa(U, n=8):
    import cv2, numpy as np, maalaa_kuva as MK, maalari as M_
    from concurrent.futures import ProcessPoolExecutor
    U = pathlib.Path(U); tj, to = cv2.imread(str(U.parent / "tausta/tausta.jpg")).astype(np.float32), np.load(U.parent / "tausta/tausta.npz"); T = []
    tj = cv2.GaussianBlur(tj, (0, 0), 3.2)                                                 # pitkän polttovälin syväterävyys: ranta kasvojen takana on pehmeä
    for D in sorted(p for p in U.iterdir() if p.is_dir()):
        (D / "m").mkdir(exist_ok=True); np.savez(D / "kamera.npz", p=np.array(KAMERA[0]), k=np.array(KAMERA[1]), mm=np.array(KAMERA[2])); np.savez(D / "kohdat.npz", irti=np.zeros(3), jalka=np.tile(np.array([2.9, 2.8, 0.0]), (400, 2, 1)), idx=np.arange(400)); raja = None
        for f in sorted(D.glob("poika_*.npz")):
            k = f.stem[6:]; c = cv2.imread(str(D / f"{k}.png"), -1).astype(np.float32); al = c[..., 3:] / 255; cv2.imwrite(str(D / f"{k}.jpg"), np.clip(c[..., :3] * al + tj * (1 - al), 0, 255).astype(np.uint8), [1, 97]); d = np.load(f); m = d["esi"] > 0; np.savez_compressed(D / f"{k}.npz", **{q: np.where(m if q == "esi" else m[..., None], d[q], to[q]) for q in ("esi", "nor", "suu")})
            if raja is None: C = cv2.imread(str(D / f"{k}.jpg"))[..., ::-1].astype(np.float32) / 255; E = np.load(D / f"{k}.npz")["esi"].astype(np.int32); P = MK.paletti(C, E); sk = KOKO[0] / 1440; y = M_.sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); raja = (float(np.percentile(y, 97)), KOKO[1] / 640)
            if not (D / f"m/{k}.jpg").exists(): T.append((D, int(k), raja, 0))
    with ProcessPoolExecutor(n) as ex: print(len(list(ex.map(_yksi, T))), "maalattu")


def koosta(U, arkki, video, hetket=None):
    """Arkki (rivi = ilme, kuusi ruutua ajassa) ja liikkuva näyte (24/s, piirrokset pidetään paikallaan niin kuin elokuvassa). hetket = kuvien järjestysnumerot riveittäin, muuten tasavälein."""
    import subprocess, cv2, numpy as np
    U = pathlib.Path(U); R = []; p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{KOKO[0]}x{KOKO[1]}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)], stdin=subprocess.PIPE)
    for r, D in enumerate(sorted(x for x in U.iterdir() if x.is_dir())):
        O = sorted(D.glob("ohje_*.npz")); kuva = lambda i: cv2.imread(str(D / "m" / f"{np.load(O[i])['kuva']}.jpg")); I = hetket[r] if hetket else [int(round(x)) for x in np.linspace(0, len(O) - 1, 6)]
        R.append(np.hstack([np.pad(cv2.resize(kuva(i)[50:710, 60:720], (480, 480), interpolation=cv2.INTER_AREA), ((6, 6), (6, 6), (0, 0)), constant_values=245) for i in I])); vali = int(O[1].stem[5:]) - int(O[0].stem[5:])
        for i in range(len(O)): [p.stdin.write(kuva(i).tobytes()) for _ in range(vali)]
    p.stdin.close(); p.wait(); cv2.imwrite(str(arkki), np.vstack(R), [1, 94])


if __name__ == "__main__":
    if "--" in sys.argv: blender(sys.argv[sys.argv.index("--") + 1:])
    elif sys.argv[2] == "vertaa": vertaa(sys.argv[1])
    elif sys.argv[2] == "maalaa": maalaa(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
    elif sys.argv[2] == "koosta": koosta(sys.argv[1], sys.argv[3], sys.argv[4], eval(sys.argv[5]) if len(sys.argv) > 5 else None)
