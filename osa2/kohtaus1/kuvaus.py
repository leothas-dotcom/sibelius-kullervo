"""Blenderissä yksi otos kohtauksesta 1 (otokset.py). -- <ulos> <otos 1-6> <LxK> <näytteet> [alku:loppu:väli]"""
import math, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
try:
    import bpy, numpy as np, poika8 as P8, liike as M, piirros, rantavesi as RV, keho as K, otokset as OT, ilmeet as IL, joutsen as JO; from otos import Otos
    nimi = a[1]; q = OT.OTOKSET[nimi]; T0, T1 = q["t"]; koko = tuple(int(x) for x in a[2].split("x")); t0 = time.time(); o = Otos(T0, T1 + .04, 24); n = len(o.ruudut); h = P8.Poika8(); liike, kart = q["liike"]; su = math.radians(q["suunta"])
    if kart is None: a0, b0 = 2.25, len(K.lue_bvh(liike)["R"]) / 120 - .15; kart = [(T0 - .01 + j * (b0 - a0), b0 if j % 2 else a0) for j in range(int((T1 - T0) / (b0 - a0)) + 3)]      # rauhallinen osa tallenteen omassa vauhdissa edestakaisin
    e = M.Esitys(h.luut, liike, kart, o.t, suunta=su, paikka=(0, 0), kierto_alku=0.0 if liike == "111_33" else None)
    if liike == "113_16": e.nollaa()                                                      # tallenteen polvikulman nollakohta oikein (docs/palaute.md, Seisominen)
    if liike == "113_16":                                                                 # pää on koko tallenteen 24-33 astetta kallellaan, vaikka niska on suorassa: mittalaitteen nollakohta. Vakiovirhe pois, liike jää
        N = np.transpose(e.G["neck01"], (0, 2, 1)) @ e.G["head"]; U, _, V = np.linalg.svd(N.mean(0)); H = e.G["neck01"] @ N @ (U @ V).T; f = np.median(H[:, :, 2] @ np.array([0, 1.0, 0])); H = H @ M.kierto_akselista(np.tile(np.array([1.0, 0, 0]), (n, 1)), np.full(n, math.asin(f) - math.radians(q.get("katse", 0)))); e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H @ np.transpose(e.G["head"], (0, 2, 1)))
        r_ = np.degrees(np.arcsin(e.G["head"][:, 1, 0])), np.degrees(np.arcsin(e.G["head"][:, 1, 2])); print("pään kallistus", r_[0][::24].round(0).tolist(), "katse ylös", r_[1][::24].round(0).tolist(), file=loki)
    P = e.P(); kes = (P["foot.L"] + P["foot.R"])[0] / 2; e.L = e.L - kes * [1, 0, 1] + np.array([q["paikka"][0], -.135, -q["paikka"][1]]); mitat = [e.P()[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R")] + [e.G["head"][:, :, 2] * .25]; A = None
    if "ilme" in q: A, lisa = IL.kasvoille(h, e, o.t, q["ilme"]); mitat.append(lisa)
    idx = piirros.pida(np.concatenate(mitat, 1), 2, 6, .03); m0, m1 = 46, 26; h.esirulla(e, m0); toi = np.r_[np.arange(m0), np.full(m1, m0), np.arange(m0, m0 + n)]; e.G, e.L, e.n, m0 = {l: g[toi] for l, g in e.G.items()}, e.L[toi], len(toi), m0 + m1; e.t = e.t[-1] - (e.t[-1] - e.t[-2]) * np.arange(e.n)[::-1];      # m1: paita ehtii laskeutua ennen otosta
    jj = np.r_[np.arange(m0), m0 + idx]; f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=q["kourat"]); o.s.frame_start = int(ru[0]); print("piirroksia", len(set(idx[::2])), "/", n // 2, file=loki)
    f = J / f"build/osa2/poika/paita_{nimi}.npy"; h.laske_paita(int(ru[0]), int(ru[-1]), f, loki, liike_alku=f0); P8.numerot(h); kohdat = dict(jalka=np.stack([h.P["foot.L"][m0:], h.P["foot.R"][m0:]], 1), nyrkki=h.P["finger3-1.R"][m0:]); e.G, e.L = {l: g[jj] for l, g in e.G.items()}, e.L[jj]; h.esita(e, ru, kourat=q["kourat"]); print(f"paita {time.time() - t0:.1f} s", file=loki)
    if A is not None: IL.avaimet(h, o.ruudut, {l: w[idx] for l, w in A.items()})
    k = RV.nayttamo(o, h, None, koko, int(a[3]), ulos, loki, q["kamera"])
    if q.get("joutsenet"):
        for i, (ni, ko, si) in enumerate((("Emo", 1.25, 1), ("Poikanen", .80, 7), ("Isa", 1.25, 4))):
            j = JO.Joutsen(o, OT.rata(nimi, i), nimi=ni, koko=ko, siemen=si)
            for x in j.osat[1:]: x.pass_index = 14 if i == 1 else 12
            if i == 1:
                m = JO.m_valkea(); m.name = "Harmaa untuva"
                for nd in m.node_tree.nodes:
                    if nd.type == "BSDF_PRINCIPLED": l = nd.inputs["Base Color"].links[0]; s_ = l.from_socket; hu = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hu.inputs["Saturation"].default_value = .22; hu.inputs["Value"].default_value = .46; m.node_tree.links.new(s_, hu.inputs["Color"]); m.node_tree.links.new(hu.outputs[0], nd.inputs["Base Color"])
                for x in j.osat[1:3]: x.data.materials[0] = m
    r = None if "heitto" not in q else int(round((q["heitto"][0] - .335 - T0) * 24)); np.savez(ulos / "kohdat.npz", irti=kohdat["nyrkki"][r] if r is not None else np.zeros(3), jalka=kohdat["jalka"], idx=idx)
    for i in range(*(int(x) for x in (a[4] if len(a) > 4 else f"0:{n}:2").split(":"))):
        if i >= n or (ulos / f"{i:05d}.npz").exists(): continue
        o.s.frame_set(f0 + i); h.aseta_paita(int(idx[i]))
        k["aika"].default_value = T0 + i / 24; RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}")
        if A is not None: np.save(ulos / f"{i:05d}_viivat.npy", IL.viivat(h, o, koko))
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
