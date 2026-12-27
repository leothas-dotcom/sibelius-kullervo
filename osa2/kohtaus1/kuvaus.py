"""Blenderissä yksi otos kohtauksesta 1 (otokset.py). -- <ulos> <otos a-n> <koon kerroin> <näytteet> [alku:loppu:väli]"""
import math, os, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, poika8 as P8, liike as M, piirros, rantavesi as RV, maisema as MS, keho as K, otokset as OT, ilmeet as IL, liikkeet as LI, joutsen as JO, nayttamo as NA; from otos import Otos
    nimi = a[1]; q = OT.OTOKSET[nimi]; T0, T1 = q["t"]; koko = tuple(int(round(x * float(a[2]) / 2)) * 2 for x in q.get("koko", (960, 640)));      # a[2] = kerroin otoksen omaan kokoon
    luonnos = os.environ.get("LUONNOS") == "1"; t0 = time.time(); o = Otos(T0, T1 + .04, 24); n = len(o.ruudut); h = P8.Poika8()
    e = LI.esitys(q, o, h, lambda k, t: (*OT.rata(nimi, k)(t)[:2], .7)); paa = e.P()["head"].copy()
    mitat = [e.P()[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R")] + [e.G["head"][:, :, 2] * .25]; A = None
    if "ilme" in q: A, lisa = IL.kasvoille(h, e, o.t, q["ilme"]); mitat.append(lisa)
    idx = piirros.pida(np.concatenate(mitat, 1), 2, 6, .03); m0, m1 = 46, 52; h.esirulla(e, m0); toi = np.r_[np.arange(m0), np.full(m1, m0), np.arange(m0, m0 + n)]; e.G, e.L, e.n, m0 = {l: g[toi] for l, g in e.G.items()}, e.L[toi], len(toi), m0 + m1; e.t = e.t[-1] - (e.t[-1] - e.t[-2]) * np.arange(e.n)[::-1];      # m1: paita ehtii laskeutua ennen otosta
    jj = np.r_[np.arange(m0), m0 + idx]; f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=q["kourat"]); o.s.frame_start = int(ru[0]); print("piirroksia", len(set(idx[::2])), "/", n // 2, file=loki)
    f = J / f"build/osa2/poika/paita_{nimi}.npy"; nak = q.get("poika", True) and not luonnos; nak and h.laske_paita(int(ru[0]), int(ru[-1]), f, loki, liike_alku=f0); P8.numerot(h); kohdat = dict(jalka=np.stack([h.P["foot.L"][m0:], h.P["foot.R"][m0:]], 1), nyrkki=h.P["finger3-1.R"][m0:]); e.G, e.L = {l: g[jj] for l, g in e.G.items()}, e.L[jj]; h.esita(e, ru, kourat=q["kourat"]); print(f"paita {time.time() - t0:.1f} s", file=loki)
    if A is not None: IL.avaimet(h, o.ruudut, {l: w[idx] for l, w in A.items()})
    if not q.get("poika", True):
        for x in h.osat: x.hide_render = x.hide_viewport = True
    k = MS.nayttamo(o, h, None, koko, int(a[3]), ulos, loki, q["kamera"])
    if q.get("heijaste"):                                                                 # järven kimallus valaisee kasvot alhaalta edestä
        c, kohde = q["kamera"][0], (*q["paikka"], 1.05); la = NA.valo(o.s, (c[0] * .75 + kohde[0] * .25 + .35, c[1] * .75 + kohde[1] * .25, .12), kohde, 1.0, 1.4, (1.0, .93, .80), "Heijaste"); la.visible_glossy = False; H_ = q["heijaste"]
        for ru_, t_ in zip(o.ruudut, o.t): la.data.energy = float(np.interp(t_, [x[0] for x in H_], [x[1] for x in H_])); la.data.keyframe_insert("energy", frame=int(ru_))
    if q.get("joutsenet"):
        def katse(i):
            """Pään kierto kohti poikaa tai eteen, pehmeästi vaihtuen (OT.KATSE); ilman ohjetta lintu katselee itse."""
            J_ = OT.KATSE.get(nimi, {}).get(i)
            if not J_: return None
            def kulma(kohde, t):
                if kohde is None: return 0.0
                x, y, s_ = OT.rata(nimi, i)(t); p = paa[int(np.clip(round((t - T0) * 24), 0, n - 1))]; return float(np.clip((math.atan2(-(p[0] - x), -p[2] - y) - s_ + math.pi) % (2 * math.pi) - math.pi, -2.1, 2.1))
            def f(t):
                w = 0.0
                for a_, kohde in J_: u = min(1, max(0, (t - a_) / .55)) if a_ > T0 else 1.0; u = u * u * (3 - 2 * u); w = w * (1 - u) + kulma(kohde, t) * u
                return w, 0.0
            return f
        for i, (ni, ko, si) in enumerate((("Emo", 1.25, 1), ("Poikanen", .88, 7), ("Isa", 1.25, 4))):
            j = JO.Joutsen(o, OT.rata(nimi, i), nimi=ni, koko=ko, siemen=si, katse=katse(i), kaari=(.25, .95, .35)[i], paa=(1, 1.28, 1)[i])
            for x in j.osat[1:]: x.pass_index = 14 if i == 1 else 12
            if i == 1:
                m = JO.m_valkea(); m.name = "Harmaa untuva"
                for nd in m.node_tree.nodes:
                    if nd.type == "BSDF_PRINCIPLED": l = nd.inputs["Base Color"].links[0]; s_ = l.from_socket; hu = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hu.inputs["Saturation"].default_value = .55; hu.inputs["Value"].default_value = .56; m.node_tree.links.new(s_, hu.inputs["Color"]); mu = m.node_tree.nodes.new("ShaderNodeMix"); mu.data_type, mu.blend_type = "RGBA", "MULTIPLY"; mu.inputs["Factor"].default_value = 1.0; mu.inputs["B"].default_value = (1.0, .87, .73, 1); m.node_tree.links.new(hu.outputs[0], mu.inputs["A"]); m.node_tree.links.new(mu.outputs["Result"], nd.inputs["Base Color"])
                for x in j.osat[1:3]: x.data.materials[0] = m
    r = None if "heitto" not in q else int(round((q["heitto"][0] - .335 - T0) * 24)); np.savez(ulos / "kohdat.npz", irti=kohdat["nyrkki"][r] if r is not None else np.zeros(3), jalka=kohdat["jalka"], idx=idx)
    alku = 4 if q.get("poika", True) and nimi != "a" else 0                              # kahdessa ensimmäisessä piirroksessa laskettu olkasauma on vielä auki: kokoaja pitää kolmatta
    for i in (range(*(int(x) for x in a[4].split(":"))) if len(a) > 4 else [i for x in q.get("ruudut", [(alku, n, 1 if "heitto" in q else 2)]) for i in range(*x)]):
        if i >= n or (ulos / f"{i:05d}.npz").exists(): continue
        o.s.frame_set(f0 + i); nak and h.aseta_paita(int(max(idx[i], min(26, n - 1) if q["liike"][0] == "seiso" else 9 if q.get("nollaa") else 0)))      # liikkumatta seisoessa kangas on aluksi jumissa olkapäällä; ensimmäinen liike vapauttaa sen
        k["aika"].default_value = T0 + i / 24 + 10; MS.pilvet_nousevat(T0 + i / 24); RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}")
        if A is not None: np.save(ulos / f"{i:05d}_viivat.npy", IL.viivat(h, o, koko))
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
