"""Blenderissä: mittaa.py -- <uloskansio> <otokset pilkuin | kaikki>. Joka ruudulta kehon osat kapseleina toisiaan, maata, taloa ja kädessä olevaa esinettä vasten (lapaisy.Pikamittari), pahimmat ruudut tarkistetaan oikeista verkoista.
Loki: LÄPI <otos> ruutu <n> <osa> -> <osa> <syvyys mm>, lopussa kaikki pahin ensin. ruutu = kuvatiedoston numero. NOPEA=1: vain tämä ja asennot (5-8 s otosta kohti; koko jakso parissa minuutissa, kun JAA=1/3, 2/3 ja 3/3 ajetaan rinnakkain); ilman sitä lisäksi 9 kohtaa verkoista (lapaisy.raportti): vaatteet, vyötärö, ranne, pyörä."""
import importlib, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[sys.argv.index("--") + 1:]
ulos = Path(a[0]); ulos.mkdir(parents=True, exist_ok=True)
loki = open(ulos / os.environ.get("LOKI", "loki.txt"), "w", buffering=1)
import bpy
import numpy as np
import hahmo, lapaisy as Lp, jarvi
import levytys as LV_
JALKI = LV_.jalki(os.environ.get("ELOKUVA", "demo"))                  # leima otetaan heti: jos koodi muuttuu kesken mittauksen, tulos kuuluu vanhaan koodiin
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
# maa, jolla hän on, ja talon laudat talteen sitä mukaa kun otos rakennetaan
import askel, talo, tunturi
maat, talot = {}, []
def seuraa_maa(luokka, nimi, luut, maa):
    vanha = getattr(luokka, nimi)
    def f(*x, **k):
        q = vanha(*x, **k); maat[id(luut(x))] = maa(x)
        return q
    setattr(luokka, nimi, f)
seuraa_maa(tunturi, "maahan", lambda x: x[0].luut, lambda x: x[1])
seuraa_maa(askel.Askellus, "__init__", lambda x: x[2].luut, lambda x: x[3])
seuraa_maa(askel.Tallenne, "__init__", lambda x: x[2].luut, lambda x: x[3])
# käsin laskettu askellus merkitään: ensin haetaan tallenne, oma liike kelpaa vain, jos se on varmasti laadukas (Niko 27.12.2026). Paikallaan seisova Askellus ilman askelia on tallenne, se käy.
keksitty = {}
def laskettu(self, o, h, maa, A, *x, _v=askel.Askellus.__init__, **k):
    q = [s for s in A["askel"] if o.t0 - .2 < s[0] < o.t1 + .2]
    if q: keksitty[o] = len(q)
    return _v(self, o, h, maa, A, *x, **k)
askel.Askellus.__init__ = laskettu
import harju_maa
vanha_h = harju_maa.Harju.__init__
def harju_(self, *x, **k):                                    # pysäkillä hän istuu tai seisoo ilman maahan-kutsua: silti samalla harjulla
    vanha_h(self, *x, **k); maat["harju"] = self
harju_maa.Harju.__init__ = harju_
if hasattr(O, "seisoo_laiturilla"):
    import ranta
    seuraa_maa(O, "seisoo_laiturilla", lambda x: x[1].luut, lambda x: lambda a, b: 0 * np.asarray(a, float) + ranta.LAITURI_Z)
def laudat(self, _v=talo.Laudat.valmis):
    Lp.Talonpinnat.kaikki += [(self.nimi, q[0]) for q in self.osat]
    return _v(self)
talo.Laudat.valmis = laudat
def talo_(self, *x, _v=talo.Talo.__init__, **k):
    _v(self, *x, **k); talot.append(self)
talo.Talo.__init__ = talo_
if os.environ.get("NOPEA"):                                  # rakennetaan vain se, mitä mitataan: ei ilmeitä, puita eikä vastarantaa; vaatteet ja laudan lento lasketaan kerran
    import copy, keho, metsa
    hahmo.Ihminen._ilmeet = hahmo.Ihminen.ilmeile = lambda *x, **k: None
    metsa.ei_pudotusta = harju_maa.rannat = lambda *x, **k: None
    def kerran(f, avain):
        muisti = {}
        def g(*x, **k):
            q = avain(*x, **k)
            if q not in muisti: muisti[q] = f(*x, **k)
            return copy.deepcopy(muisti[q])
        return g
    keho.lue_vaate = kerran(keho.lue_vaate, lambda kansio, v, painot: (str(kansio), len(v), round(float(v.sum()), 4)))
    talo.palan_lento = kerran(talo.palan_lento, lambda *x, **k: str((x, k)))
if os.environ.get("KUVA"):                                   # kangas lasketaan ruutu ruudulta: hyppivillä ruuduilla paita ja pää irtosivat toisistaan, vaikka oikeassa kuvassa ne ovat paikallaan
    import demo
    demo.nayttele = (lambda f: lambda o, h, e, kourat=.3, kangas=True, rulla=34: f(o, h, e, kourat, False, rulla))(demo.nayttele)
LAPI, t_otos = [], [0.0]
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
mitatut = []


def lapi(n, o):
    """Joka ruutu kapseleilla, pahin ruutu joka jaksosta oikeista verkoista. Hälytys jää voimaan vain, jos oikea verkkokin menee läpi."""
    mitatut.append(n)
    for h in tehdyt:
        if h.nimi == "Sukulainen" or not hasattr(h, "P"):                                  # isä on vain varjo
            continue
        ju = bpy.data.objects.get("avain")
        m = Lp.Pikamittari(o, h, Lp.Talonpinnat(talot[-1]) if talot else None, maat.get(id(h.luut), maat.get("harju")), [("avain", Lp.avaimen_pisteet(o, ju))] if ju else [])
        m.t_alku = t_otos[0]; t = time.time(); tehtavat = {}; V = m.aja(int(os.environ.get("VALI", "1"))); t1 = time.time()
        nahty, ko = {}, lambda p: [round(float(x), 2) for x in p]
        for (a_, b_), q in sorted(V.items(), key=lambda x: -max(y[1] for y in x[1])):
            J_ = sorted(Lp.jaksot(q), key=lambda x: (-x[4], -x[3]))
            for j, (e0, e1, i, d, ku) in enumerate(J_[:2]):                          # kaksi pahinta jaksoa joka parista
                r = {x[0]: x[1] for x in q}
                i = next((x for x in nahty if r.get(x, 0) > .92 * d and e0 <= x <= e1), i)      # jo laskettu ruutu kelpaa, jos vika on siinä melkein yhtä syvä
                nahty[i] = 1; tehtavat.setdefault(i, []).append((a_, b_, e0, e1, d, ku, len(J_) if j == 0 else 0))
        for i, L_ in tehtavat.items():
            for a_, b_, e0, e1, d, ku, kpl in L_:
                d2, p = m.tarkista(a_, b_, i) if os.environ.get("TARKKA", "1") == "1" else (d, None)
                LAPI.append((d2 > m.raja(a_, b_), ku, d2, n, i, a_, b_, e0, e1, d, None if p is None else ko(p), kpl))
        r5 = sorted({int(o.n * q) for q in (.05, .5, .95)})
        for i in sorted({int(o.n * q) for q in np.linspace(.02, .97, 9)}) if ju else ():      # esine pysyy kädessä: läpimenomittari ei huomannut, kun avain irtosi kämmeneltä ja leijui (29.12.2026)
            p_ = Lp.avaimen_pisteet(o, ju)(o.t[i], i)
            d = 0 if p_ is None else min(float(np.linalg.norm(p_ - (h.P[f"wrist.{p}"][i] + h.P[f"finger3-1.{p}"][i]) / 2, axis=1).min()) for p in "LR")
            if d > .05: LAPI.append((True, True, d, n, i, "avain", "irti kämmenestä", i, i, d, None, 1))
        if pyorat and n not in ("a01", "a02", "a02b"):                                     # pyörä kolmesta ruudusta: kädet kahvoissa, jalat polkimilla
            for i in r5:
                m._oikeat(i)
                for q in [h.ob, *h.vaatteet, *pyorat[-1].osat]: q.hide_viewport = False
                o.s.frame_set(int(o.ruudut[i]))                                              # piilossa ollut pyörä seuraa avainruutujaan vasta uudesta ruudusta
                for a_, _, b_, mm in (q for q in Lp.pyora(h, pyorat[-1]) if q[3] > 1000 * Lp.KOSKETUS):
                    LAPI.append((True, True, mm / 1000, n, i, a_, f"pyörän {b_}", i, i, mm / 1000, None, 1))
                for q in [h.ob, *h.vaatteet, *pyorat[-1].osat]: q.hide_viewport = True
        else:
            for a_, b_, i, d, p in Lp.esineet_lahella(m, r5):
                LAPI.append((True, m.kuvassa(p, i), d, n, i, a_, b_, i, i, d, ko(p), 1))
        print(f"MITTA {n}: {o.n} ruutua, kapselit {t1 - t:.1f} s, tarkistus {time.time() - t1:.1f} s, epäilyjä {sum(len(Lp.jaksot(q)) for q in V.values())}, neuleen väljyys kyljessä {1000 * m.k.valjyys:.0f} ja hihassa {1000 * m.k.hiha:.0f} mm, maa {type(m.maa).__name__}, rakennus {t - m.t_alku:.1f} s", file=loki)
    for p in pyorat:                                                                        # onko pyörä maassa: renkaat ja seisontatuki oikeaa maan verkkoa vasten (Niko 28.12.2026)
        G = Lp.pyora_maassa(o, p, sorted({int(o.n * q) for q in np.linspace(.02, .97, 9)}))
        print("PYÖRÄ", n, " ".join(f"{a_} {i}: {'EI MAATA' if g is None else f'{1000 * g:+.0f} mm'}" for a_, i, g, _ in G), file=loki)
        LAPI.extend((True, True, g, n, i, f"pyörän {a_}", "ilmassa", i, i, g, None, 1) for a_, i, g, et in G if g is not None and (g > .012 or g > .0015 * et))                # vika myös, jos rako näkyy kuvassa: 1,5 mm kameran etäisyyden metriä kohti (4K:ssa noin 9 pistettä)



LUUT_T = ("root", "spine05", "spine03", "spine01", "neck01", "neck03", "head", *(f"{l}.{p}" for p in "LR" for l in ("clavicle", "shoulder01", "upperarm01", "lowerarm01", "wrist", "finger3-1", "finger3-3", "upperleg01", "lowerleg01", "foot", "toe2-1", "toe2-3")))


def asennot(n, o):
    """ASENNOT=1: liikkeen tiedosto otoksesta (ulos/<otos>.npz) tarkistusta varten (elokuva/tarkistus.py): luiden paikat joka ruudulla, maan korkeus niiden alla, mitkä näkyvät kuvassa, ja pyörän paikka."""
    kam = o.kam; piilo = [(q, q.hide_viewport) for q in o.s.objects]; pyo = pyorat[-1] if pyorat else None
    run = next((q for q in getattr(pyo, "osat", []) if q.parent is None), None) if pyo else None
    for q, _ in piilo: q.hide_viewport = q is not kam
    KM, KL, PY = [], [], []
    for i in range(o.n):
        o.s.frame_set(int(o.ruudut[i])); KM.append(np.array(kam.matrix_world)); KL.append(o.kL[min(i, len(o.kL) - 1)])
        if pyo is not None:
            q = getattr(pyo, "runko", None) or run; PY.append(list(q.matrix_world.translation) if q else [0, 0, 0])
    for q, v in piilo: q.hide_viewport = v
    KM, KL = np.array(KM), np.array(KL)
    for j, h in enumerate(tehdyt):
        if not hasattr(h, "P"): continue
        L = [l for l in LUUT_T if l in h.P]; P = np.stack([np.asarray(h.P[l])[:o.n] for l in L], 1).astype(np.float32); k = min(len(P), len(KM)); P = P[:k]
        q = np.einsum("nbi,nij->nbj", P - KM[:k, None, :3, 3], KM[:k, :3, :3]); z = np.minimum(q[..., 2], -1e-3)
        ku = (q[..., 2] < -.02) & (np.abs(q[..., 0] / z) < 18 / KL[:k, None] * 1.01) & (np.abs(q[..., 1] / z) < 9 / KL[:k, None] * 1.01)
        maa = maat.get(id(h.luut), maat.get("harju"))
        try: M_ = np.asarray(maa(P[..., 0].ravel().astype(float), P[..., 1].ravel().astype(float)), float).reshape(P.shape[:2]) if maa is not None else np.full(P.shape[:2], np.nan)
        except Exception: M_ = np.full(P.shape[:2], np.nan)
        G_ = lambda l: np.asarray(h.Gb[l])[-len(h.P[l]):][:k]; e_ = np.array([0, -1.0, 0]); s_ = np.einsum("nji,nj->ni", G_("head"), G_("eye.L") @ e_) if "eye.L" in h.Gb else np.tile(e_, (k, 1))      # pää: kallistus vaakatasosta; katse: silmä päähän nähden (ylös, sivulle), astetta
        KA = np.degrees(np.stack([np.arcsin((G_("head") @ e_)[:, 2]), np.arcsin(np.clip(s_[:, 2], -1, 1)), np.arctan2(s_[:, 0], -s_[:, 1])], 1)).astype(np.float32)
        np.savez_compressed(ulos / f"{n}{'' if getattr(h, 'nimi', '') != 'Sukulainen' else '_isa'}.npz", katse=KA, luut=np.array(L), P=P, maa=M_.astype(np.float32), kuvassa=ku, t=np.asarray(o.t[:k], float), koko=(np.abs(q[..., 2]) / KL[:k, None]).astype(np.float32), py=np.array(PY[:k], np.float32), kam=KM[:k].astype(np.float32), laskettu=keksitty.get(o, 0))
        print(f"ASENNOT {n} {getattr(h, 'nimi', '')} {k} ruutua", file=loki)


def tuki(n, o, h, i, nay):
    """Koskettaako hän sitä, minkä päällä on: vartalon ja kenkien alin kohta sen pinnan yläpuolella, joka on suoraan alla (mm; + leijuu, - uppoaa). Istuessa mitataan pakarat ja jalat, seistessä kengät. Selän edestä mitataan matka oveen tai selkänojaan."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); P = {k: np.asarray(v)[min(i, len(v) - 1)] for k, v in h.P.items()}
    pi = lambda q: np.array([tuple(q.matrix_world @ v.co) for v in q.evaluated_get(dg).data.vertices])
    housut, kengat, neule = (np.concatenate([pi(q) for q in h.vaatteet if s_ in q.name]) for s_ in ("housut", "kengat", "neule"))
    hip = (P["upperleg01.L"] + P["upperleg01.R"]) / 2; YM = []
    for q in bpy.data.objects:
        if q.type != "MESH" or q in nay or not q.data.polygons or any(s_ in q.name for s_ in ("aukon_varjostin", "Sukulainen", "kartta", "taivas", "pilvi", "usva", "sumu", "ilma")): continue
        b = np.array([tuple(q.matrix_world @ Vector(c)) for c in q.bound_box]); a0, a1 = b.min(0), b.max(0)
        if (a0[:2] < hip[:2] + .9).all() and (a1[:2] > hip[:2] - .9).all() and a0[2] < hip[2] + .3 and a1[2] > hip[2] - 1.3 and len(q.data.polygons) < 400000:
            try: YM.append((q.name, BVHTree.FromObject(q, dg), q.matrix_world.inverted(), q.matrix_world.copy()))
            except Exception: pass
    def pinta(x, ylos=.22):                                                                # korkein ympäristön pinta pisteen x alla
        k = (-99.0, "")
        for nimi, t, mi, m in YM:
            d = (mi.to_3x3() @ Vector((0, 0, -1))).normalized(); r = t.ray_cast(mi @ Vector((float(x[0]), float(x[1]), float(x[2]) + ylos)), d)
            if r[0] is not None:
                z = float((m @ r[0])[2])
                if z > k[0]: k = (z, nimi)
        return k
    ulos_ = []
    polvi = np.degrees(np.arccos(np.clip(np.dot(P["lowerleg01.L"] - P["upperleg01.L"], P["foot.L"] - P["lowerleg01.L"]) / np.linalg.norm(P["lowerleg01.L"] - P["upperleg01.L"]) / np.linalg.norm(P["foot.L"] - P["lowerleg01.L"]), -1, 1)))
    istuu = polvi > 60 and abs(P["upperleg01.L"][2] - P["lowerleg01.L"][2]) < .32
    if istuu:
        for p in "LR":
            r_ = P[f"upperleg01.{p}"]; m_ = housut[np.linalg.norm(housut[:, :2] - r_[:2], axis=1) < .07]
            if len(m_):
                x = m_[m_[:, 2].argmin()]; z, nimi = pinta(x)
                for dx, dy in ((.03, 0), (-.03, 0), (0, .03), (0, -.03)):                    # penkin rimojen välissä säde menisi läpi lattiaan
                    z, nimi = max((z, nimi), pinta(x + [dx, dy, 0]))
                if z > -50: ulos_.append(f"istuin.{p} {1000 * (x[2] - z):+.0f} ({nimi})")
    for p in "LR":
        m_ = kengat[np.linalg.norm(kengat[:, :2] - P[f"foot.{p}"][:2], axis=1) < .20]; m_ = m_[np.linalg.norm(m_[:, :2] - P[f"foot.{p}"][:2], axis=1) <= np.linalg.norm(m_[:, :2] - P["foot.R" if p == "L" else "foot.L"][:2], axis=1)]
        if len(m_):
            x = m_[m_[:, 2].argmin()]; z, nimi = pinta(x, .12)
            if z > -50: ulos_.append(f"kenkä.{p} {1000 * (x[2] - z):+.0f} ({nimi})")
    if istuu:
        f = P["lowerleg01.L"] + P["lowerleg01.R"] - 2 * hip; f[2] = 0; f /= np.linalg.norm(f); sel = neule[(neule[:, 2] > hip[2] + .1) & (neule[:, 2] < hip[2] + .5)]; x = sel[(sel @ f).argmin()]; k = 9.0
        for nimi, t, mi, m in YM:
            d = (mi.to_3x3() @ Vector((-f).tolist())).normalized(); r = t.ray_cast(mi @ Vector((x + f * .25).tolist()), d)
            if r[0] is not None: k = min(k, float(np.linalg.norm(np.array(m @ r[0]) - x - f * .25)) - .25)
        if k < 1: ulos_.append(f"selkä {1000 * k:+.0f}")
    print(f"TUKI {n} {o.t[i]:.1f} {'istuu' if istuu else 'seisoo'} | " + " | ".join(ulos_), file=loki)


def kuvat(n, o):
    """KUVA=1: hänen vartalonsa ja molemmat kätensä lähikuvina joka otoksesta kohtauksen kameran suunnasta (ulos/<otos>_<0 koko, 1 vasen, 2 oikea käsi>_<nro>_<hetki>.png), ilman ympäristöä ja muutamassa sekunnissa. Niko 27.12.2026: "onko käsien asennot kunnossa muissakin kuvissa?" Katsotaan isona ennen renderöintiä (kadet.py kokoaa arkit)."""
    from mathutils import Matrix
    s, kam = o.s, o.kam; h = next((q for q in tehdyt if hasattr(q, "P") and getattr(q, "nimi", "") != "Sukulainen"), None)
    if h is None: return
    nay = {h.ob, *h.vaatteet, *h.osat, *(pyorat[-1].osat if pyorat else ())}; ju = bpy.data.objects.get("avain"); nay |= set(ju.children) if ju else set()
    for q in s.objects: q.hide_render = q not in nay
    h.ob.color = (.86, .56, .42, 1)
    for q in h.osat:
        if q is not h.ob: q.color = (.25, .42, .62, 1) if q in h.vaatteet else (.72, .62, .40, 1)
    s.render.engine = "BLENDER_WORKBENCH"; d = s.display.shading; d.light, d.color_type, d.show_cavity, d.show_shadows = "STUDIO", "OBJECT", True, True
    s.render.use_motion_blur = False; s.render.film_transparent = False; s.view_settings.view_transform = "Standard"; s.world = None; s.render.image_settings.file_format = "PNG"
    ca = bpy.data.cameras.new("tarkistus"); ko = bpy.data.objects.new("tarkistus", ca); s.collection.objects.link(ko); ca.type = "ORTHO"; ca.clip_start = .01
    ajat = [min(o.n - 1, int(o.n * q)) for q in ((.04, .35, .65, .96) if o.n > 30 else (.1, .8))]
    if os.environ.get("TUKI"): ajat = list(range(0, o.n, int(os.environ["TUKI"])))            # TUKI=12: vain tukirivit joka 12. ruudulta, ei kuvia
    for j_, i in enumerate(ajat):
        s.frame_set(int(o.ruudut[i]))
        for fn_ in o.paivitykset:
            try: fn_(o.t[i], i)
            except Exception: pass
        bpy.context.view_layer.update(); X = np.array(kam.matrix_world); P = {k: np.asarray(v)[min(i, len(v) - 1)] for k, v in h.P.items()}
        for q in s.objects:
            if q not in nay: q.hide_render = True
        try: tuki(n, o, h, i, nay)
        except Exception as ex: print("TUKI", n, "ei mitattu", repr(ex)[:120], file=loki)
        if os.environ.get("TUKI"): continue
        for r_, (koh, lev) in enumerate((((P["head"] + (P["foot.L"] + P["foot.R"]) / 2) / 2 + [0, 0, .06], 2.05), (P["wrist.L"] * .45 + P["finger3-1.L"] * .55, .34), (P["wrist.R"] * .45 + P["finger3-1.R"] * .55, .34))):
            su = koh - X[:3, 3]; su = su / np.linalg.norm(su); xx = np.cross(su, [0, 0, 1.0]); xx = xx / (np.linalg.norm(xx) + 1e-9); yy = np.cross(xx, su); m = np.column_stack([xx, yy, -su])
            ko.matrix_world = Matrix([[*map(float, m[b]), float((koh - su * (3.0 if lev > 1 else .45))[b])] for b in range(3)] + [[0, 0, 0, 1]]); ca.ortho_scale = lev; s.camera = ko
            s.render.resolution_x = s.render.resolution_y = 330; s.render.filepath = str(ulos / f"{n}_{r_}_{j_}_{o.t[i]:.1f}.png"); bpy.ops.render.render(write_still=True)
    print("KUVA", n, file=loki)


if os.environ.get("ASENNOT"):
    import levytys
    (ulos / "jalki.txt").write_text(f'{os.environ["ELOKUVA"]} {JALKI}')                    # millä koodilla liike on tehty
J1, J2 = (int(q) for q in os.environ.get("JAA", "1/1").split("/"))                      # JAA=2/3: joka kolmas otos, alkaen toisesta: kolme Blenderiä rinnakkain eri kansioihin
for n, t0, t1, fn in O.otokset()[J1 - 1::J2]:
    if a[1] != "kaikki" and n not in a[1].split(","):
        continue
    try:
        t_otos[0] = time.time(); tehdyt.clear(); pyorat.clear(); maat.clear(); talot.clear(); Lp.Talonpinnat.kaikki = []; o = Otos(t0, t1, 24); o.nimi_ = n
        if os.environ.get("PROFIILI") == "rakennus":
            import cProfile, io, pstats
            pr = cProfile.Profile(); pr.runcall(fn, o); b = io.StringIO(); pstats.Stats(pr, stream=b).sort_stats("cumtime").print_stats(60); print(b.getvalue(), file=loki); continue
        fn(o)
        if os.environ.get("KUVA"):
            kuvat(n, o); continue
        if os.environ.get("ASENNOT"):
            asennot(n, o)
            if os.environ.get("LAPI") == "1":                                                # ASENNOT=1 LAPI=1: liike ja läpimenot samalla rakentamisella
                lapi(n, o); continue
            print(f"LÄPIMENOJA EI MITATTU {n}: ASENNOT=1 mittaa vain liikkeen", file=loki)      # hiljaisuus ei ole hyväksyntä (27.12.2026: kädet olivat 8 cm reisien sisällä, eikä kukaan huomannut)
            continue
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
            print(n, "läpimenot:", viat or ("mitataan lopussa (LÄPI-rivit)" if os.environ.get("NOPEA") else "EI YHTÄÄN"), "| jalan liuku m/s (p90)", liuku, "| pään nykäys", round(float(nyk), 4), "|", "; ".join(kasi), "| kääntyy ° (½ s, koko)", ka, "PYÖRÄHDYS" if ka[0] > 100 or ka[1] > 200 else "", file=loki)
        if os.environ.get("PROFIILI"):
            import cProfile, io, pstats
            pr = cProfile.Profile(); pr.runcall(lapi, n, o); b = io.StringIO(); pstats.Stats(pr, stream=b).sort_stats("tottime").print_stats(18); print(b.getvalue(), file=loki)
        else:
            lapi(n, o)
    except Exception:
        print("OTOSVIRHE", n, traceback.format_exc(), file=loki)
for ok, ku, d2, n, i, a_, b_, e0, e1, d, p, kpl in sorted(LAPI, key=lambda q: (not q[0], not q[1], -q[2])):
    print(f"{'LÄPI' if ok else 'KARSITTU'} {n} ruutu {i} {a_} -> {b_} {1000 * d2:.0f} mm" + f" | ruudut {e0}-{e1}, kapseleista {1000 * d:.0f} mm{f', jaksoja {kpl}' if kpl > 1 else ''}{'' if ku else ', kuvan ulkopuolella'}{'' if p is None else f', kohdassa {p}'}", file=loki)
for o_, k_ in keksitty.items():
    print(f"TARKISTA LIIKE {getattr(o_, 'nimi_', '')} {o_.t0:.1f}-{o_.t1:.1f} s: {k_} käsin laskettua askelta: onko tälle tallenne (liike.Kavely, hanki.kahlaa, askel.Kaanto)", file=loki)
if mitatut and int(os.environ.get("VALI", "1")) == 1 and os.environ.get("TARKKA", "1") == "1":              # tulos talteen otos kerrallaan: koko.py ei anna videolle puhdasta nimeä ilman tätä (tarkistus.py: lapimenot)
    import json, levytys
    k_ = Path("build/elokuva/asennot/lapi"); k_.mkdir(parents=True, exist_ok=True)
    for n in mitatut:
        (k_ / f"{n}.json").write_text(json.dumps(dict(jalki=JALKI, viat=[[a_, b_, round(1000 * d2), i, e0, e1] for ok, ku, d2, m, i, a_, b_, e0, e1, *_ in LAPI if m == n and ok and ku]), ensure_ascii=False), encoding="utf-8")
print("VALMIS", file=loki)
