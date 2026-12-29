"""Blenderissä yksi otos kohtauksesta 2 (otokset.py). -- <ulos> <otos> <koon kerroin> <näytteet> [alku:loppu:väli]
Sama ketju kuin kohtauksessa 1 (kohtaus1/kuvaus.py): tallenne -> piirrokset pidetään -> paita -> renderöinti ja maalarin ohjeet. Lisäksi kaksi ohjetta: auringon suora valo ("val") ja syvyys ("syv"), joista maalari tietää, missä on varjo."""
import importlib.util, math, os, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)


def lataa(nimi):
    """Kohtauksen 2 moduuli omalla nimellään (k2_otokset ...): kohtauksessa 1 on samannimisiä tiedostoja."""
    if "k2_" + nimi not in sys.modules: s = importlib.util.spec_from_file_location("k2_" + nimi, J / f"osa2/kohtaus2/{nimi}.py"); m = importlib.util.module_from_spec(s); sys.modules["k2_" + nimi] = m; s.loader.exec_module(m)
    return sys.modules["k2_" + nimi]


def ohjeet(s, ulos):
    """Kaksi lisäkerrosta: auringon ja taivaan suora valo ilman pinnan väriä, ja etäisyys kamerasta."""
    vl = s.view_layers[0]; vl.use_pass_diffuse_direct = vl.use_pass_z = True; t = s.node_tree; rl = next(n for n in t.nodes if n.type == "R_LAYERS")
    for pn, ni in (("DiffDir", "val"), ("Depth", "syv")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])


def talteen(ulos, koko, nimi):
    import bpy, numpy as np
    d = {}
    for ni in ("val", "syv"):
        f = next(ulos.glob(ni + "_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1]; d[ni] = (x[..., :3] @ np.array([.3, .59, .11], np.float32) if ni == "val" else np.minimum(x[..., 0], 6e4)).astype(np.float16); bpy.data.images.remove(im); f.unlink()
    np.savez_compressed(ulos / f"{nimi}_valo.npz", **d)


try:
    import bpy, numpy as np, poika8 as P8, piirros, rantavesi as RV, kasvot as IL, nayttamo as NA; from otos import Otos
    OT, LI = lataa("otokset"), lataa("liikkeet"); nimi = a[1]; q = dict(OT.OTOKSET[nimi], **eval(os.environ.get("KOE", "{}"))); T0, T1 = q["t"]; koko = tuple(int(round(x * float(a[2]) / 2)) * 2 for x in q["koko"]); MA = lataa(q["maa"])
    luonnos = os.environ.get("LUONNOS") == "1"; t0 = time.time(); o = Otos(T0, T1 + .04, 24); n = len(o.ruudut); h = P8.Poika8(); e = LI.esitys(nimi, o, h)
    mitat = [e.P()[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R")] + [e.G["head"][:, :, 2] * .25]; A = None
    if "ilme" in q: A, lisa = IL.kasvoille(h, e, o.t, q["ilme"]); mitat.append(lisa)
    idx = piirros.pida(np.concatenate(mitat, 1), 2, 6, q.get("kynnys", .03)); m0, m1 = 46, 2; h.esirulla(e, m0); toi = np.r_[np.arange(m0), np.full(m1, m0), np.arange(m0, m0 + n)]; e.G, e.L, e.n, m0 = {l: g[toi] for l, g in e.G.items()}, e.L[toi], len(toi), m0 + m1; e.t = e.t[-1] - (e.t[-1] - e.t[-2]) * np.arange(e.n)[::-1]
    jj = np.r_[np.arange(m0), m0 + idx]; f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=q.get("kourat", .3)); o.s.frame_start = int(ru[0]); print("piirroksia", len(set(idx[::2])), "/", n // 2, file=loki)
    nak = not luonnos; nak and h.laske_paita(int(ru[0]), int(ru[-1]), J / f"build/osa2/poika/paita_{nimi}2.npy", loki, liike_alku=f0); P8.numerot(h); jalka = np.stack([h.P["foot.L"][m0:], h.P["foot.R"][m0:]], 1); e.G, e.L = {l: g[jj] for l, g in e.G.items()}, e.L[jj]; h.esita(e, ru, kourat=q.get("kourat", .3), pidot=jj); h.tyhjenna(o.ruudut, o.t, True)      # puukko on järven pohjassa 0:38-13:42, joten tuppi on tyhjä
    if A is not None and q.get("silmat_kiinni"): A["eyeBlinkLeft"][:] = A["eyeBlinkRight"][:] = 1.0
    if A is not None: IL.avaimet(h, o.ruudut, {l: w[idx] for l, w in A.items()})
    k = MA.nayttamo(o, h, None, koko, int(a[3]), ulos, loki, q["kamera"]); ohjeet(o.s, ulos)
    if q.get("aurinko"): au = next(x for x in bpy.data.objects if x.type == "LIGHT" and x.data.type == "SUN"); au.data.energy *= q["aurinko"][0]; au.data.angle = math.radians(q["aurinko"][1])      # lähikuva: pehmeä valo
    if q.get("heijaste"): c, kohde = q["kamera"][:2]; la = NA.valo(o.s, (c[0] + .5, c[1] + .3, c[2] + .7), kohde, q["heijaste"][0][1], 1.4, (.93, .97, 1.0), "Heijaste"); la.visible_glossy = False
    o.s.view_settings.exposure = OT.VALOTUS.get(nimi, 0); np.savez(ulos / "kohdat.npz", jalka=jalka, idx=idx)
    for i in (range(*(int(x) for x in a[4].split(":"))) if len(a) > 4 else [i for x in q.get("ruudut", [(0, n, 2)]) for i in range(*x)]):
        if i >= n or (ulos / f"{i:05d}_valo.npz").exists(): continue
        o.s.frame_set(f0 + i); nak and h.aseta_paita(int(idx[i])); t = T0 + i / 24
        if k.get("aika") is not None: k["aika"].default_value = t + 10
        MA.ajassa(t); RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}")
        if A is not None: np.save(ulos / f"{i:05d}_viivat.npy", IL.viivat(h, o, koko))
        talteen(ulos, koko, f"{i:05d}")
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
