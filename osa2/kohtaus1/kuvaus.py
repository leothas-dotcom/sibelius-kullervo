"""Blenderissä yksi otos kohtauksesta 1 (otokset.py). -- <ulos> <otos a-p> <koon kerroin> <näytteet> [alku:loppu:väli tai i,i,i]"""
import math, os, pathlib, sys, time, traceback
J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")]
a = sys.argv[sys.argv.index("--") + 1:]; ulos = pathlib.Path(a[0]); ulos.mkdir(parents=True, exist_ok=True); loki = open(ulos / "loki.txt", "w", buffering=1)
RUUDUT = None if len(a) < 5 else range(*(int(x) for x in a[4].split(":"))) if ":" in a[4] else [int(x) for x in a[4].split(",")]
try:
    import bpy, numpy as np, poika8 as P8, liike as M, piirros, rantavesi as RV, maisema as MS, keho as K, otokset as OT, kasvot as IL, liikkeet as LI, joutsen as JO, nayttamo as NA; from otos import Otos
    nimi = a[1]; q = dict(OT.OTOKSET[nimi], **eval(os.environ.get("KOE", "{}"))); T0, T1 = q["t"]; koko = tuple(int(round(x * float(a[2]) / 2)) * 2 for x in q.get("koko", (960, 640)));      # a[2] = kerroin otoksen omaan kokoon
    if q.get("vedenalla"):                                                                # järven pohja on oma näyttämönsä: ei poikaa eikä rantaa (jarvenpohja.py)
        import jarvenpohja as JP
        t0 = time.time(); o = Otos(T0, T1 + .04, 24); f0, n = int(o.ruudut[0]), len(o.ruudut); hetki = JP.nayttamo(o, koko, int(a[3]), ulos, loki, q, T0)
        for i in RUUDUT or range(0, n, 2):
            if i < n and not (ulos / f"{i:05d}.npz").exists(): o.s.frame_set(f0 + i); hetki(T0 + i / 24); RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}")
        print(f"{time.time() - t0:.1f} s VALMIS", file=loki); sys.exit()
    luonnos = os.environ.get("LUONNOS") == "1"; t0 = time.time(); o = Otos(T0, T1 + .04, 24); n = len(o.ruudut); h = P8.Poika8()
    e = LI.esitys(q, o, h, lambda k, t: (*OT.rata(nimi, k)(t)[:2], .7)); paa = e.P()["head"].copy()
    mitat = [e.P()[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "foot.L", "foot.R")] + [e.G["head"][:, :, 2] * .25]; A = None
    if "ilme" in q: A, lisa = IL.kasvoille(h, e, o.t, q["ilme"]); mitat.append(lisa)
    idx = piirros.pida(np.concatenate(mitat, 1), 2, 6, q.get("kynnys", .03)); m0, m1 = 46, 2; h.esirulla(e, m0); toi = np.r_[np.arange(m0), np.full(m1, m0), np.arange(m0, m0 + n)]; e.G, e.L, e.n, m0 = {l: g[toi] for l, g in e.G.items()}, e.L[toi], len(toi), m0 + m1; e.t = e.t[-1] - (e.t[-1] - e.t[-2]) * np.arange(e.n)[::-1];      # m1: paita ehtii laskeutua ennen otosta
    jj = np.r_[np.arange(m0), m0 + idx]; f0 = int(o.ruudut[0]); ru = np.arange(f0 - m0, f0 + n); h.esita(e, ru, kourat=q["kourat"]); o.s.frame_start = int(ru[0]); print("piirroksia", len(set(idx[::2])), "/", n // 2, file=loki)
    f = J / f"build/osa2/poika/paita_{nimi}.npy"; nak = q.get("poika", True) and not luonnos; nak and h.laske_paita(int(ru[0]), int(ru[-1]), f, loki, liike_alku=f0); P8.numerot(h); kohdat = dict(jalka=np.stack([h.P["foot.L"][m0:], h.P["foot.R"][m0:]], 1), nyrkki=h.P["finger3-1.R"][m0:]); e.G, e.L = {l: g[jj] for l, g in e.G.items()}, e.L[jj]; h.esita(e, ru, kourat=q["kourat"], pidot=jj); print(f"paita {time.time() - t0:.1f} s", file=loki)
    if q.get("tyhja"): h.tyhjenna(o.ruudut, o.t, q["tyhja"])                              # hetki, josta alkaen puukko on poissa tupesta (True = koko otoksen)
    if q.get("marka"): h.kastu(o.ruudut, o.t, q["marka"])
    if A is not None: IL.avaimet(h, o.ruudut, {l: w[idx] for l, w in A.items()})
    if not q.get("poika", True):
        for x in h.osat: x.hide_render = x.hide_viewport = True
    if "aurinko_az" in q: RV.AURINKO = (math.radians(q["aurinko_az"]), RV.AURINKO[1])       # lähikuvan valo suunnitellaan kuvaan: aurinko tulee samalta puolelta kuvaa kuin edellisessä, mutta hänen takaansa
    k = MS.nayttamo(o, h, None, koko, int(a[3]), ulos, loki, q["kamera"], q.get("metsaa"))
    if q.get("aurinko"):                                                                  # lähikuvassa aurinko tulee ohuen pilven läpi: (teho, kulma asteina), suunta sama kuin koko kohtauksessa
        au = next(x for x in bpy.data.objects if x.type == "LIGHT" and x.data.type == "SUN"); au.data.energy *= q["aurinko"][0]; au.data.angle = math.radians(q["aurinko"][1])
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
        for i, (ni, ko, si) in enumerate((("Emo", .98, 1), ("Poikanen", .82, 7), ("Isa", 1.03, 4))):
            j = JO.Joutsen(o, OT.rata(nimi, i), nimi=ni, koko=ko, siemen=si, katse=katse(i), kaari=(.20, .40, .30)[i], paa=(1, 1.06, 1)[i], poikanen=i == 1)
            for x in j.osat[1:]: x.pass_index = 14 if i == 1 else 12
    MS.vesivalo(o, [x for x in bpy.data.objects if x.type in ("MESH", "CURVES") and x.pass_index in (*P8.HAHMO, 12, 14)])
    r = None if "heitto" not in q else int(round((q["heitto"][0] - .335 - T0) * 24)); np.savez(ulos / "kohdat.npz", irti=kohdat["nyrkki"][r] if r is not None else np.zeros(3), jalka=kohdat["jalka"], idx=idx)
    alku = 0
    for i in (RUUDUT or [i for x in q.get("ruudut", [(alku, n, 1 if "heitto" in q else 2)]) for i in range(*x)]):
        if i >= n or (ulos / f"{i:05d}.npz").exists(): continue
        o.s.frame_set(f0 + i); nak and h.aseta_paita(int(idx[i]))
        if q.get("kuoppa"): RV.sortuu(OT.SORTUMA if T0 + i / 24 > q["kuoppa"][0] - .15 else 0.0)
        k["aika"].default_value = T0 + i / 24 + 10; MS.pilvet_nousevat(T0 + i / 24); RV.kuvaa(o.s, koko, ulos, f"{i:05d}", f"{i:05d}")
        if A is not None: np.save(ulos / f"{i:05d}_viivat.npy", IL.viivat(h, o, koko))
    print(f"{time.time() - t0:.1f} s VALMIS", file=loki)
except Exception: print("VIRHE", traceback.format_exc(), file=loki)
