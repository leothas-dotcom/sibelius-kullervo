"""Harjusaari Pielisellä: kapea metsäinen harju järven keskellä, sen päällä luminen tie, reunassa laituri. Tie kulkee +x-suuntaan, järvi ja Koli ovat +y-puolella (vasemmalla ajosuuntaan nähden).
Kaikki korkeudet samasta funktiosta (korkeus), joten renkaat, puut ja kivet osuvat maahan."""
import math
import os

import bpy
import numpy as np

import paikat as Q
from solmut import uusi
from jarvi import usvalla

TARKKA = os.environ.get("TARKKA") == "1"                                                    # 4K-renderöinti; muuten kaikki ennallaan
X0, X1 = -130.0, 600.0
LAITURI_X, LAITURI_Z = 0.0, .66
S = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1))


def tie_y(x):
    x = np.asarray(x, float)
    return -15.5 + 4.2 * np.sin(x / 58) + 1.5 * np.sin(x / 23 + 1)


def tie_z(x):
    x = np.asarray(x, float)
    return 1.75 + .55 * np.sin(x / 47 + .4) + 4.6 * np.exp(-((x - 165) / 42) ** 2) + 8.0 * S(x, 330, 440)


_L = np.random.default_rng(77).random((256, 256))


def kohina(x, y, koko, n=3, siemen=0):
    """Pehmeä arvokohina -1..1."""
    out, a, s = 0.0, 1.0, 0.0
    for k in range(n):
        u, v = np.asarray(x) / koko * 2 ** k + 13.7 * (siemen + k), np.asarray(y) / koko * 2 ** k + 7.1 * (siemen + 2 * k)
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        g = lambda p, q: _L[p % 256, q % 256]
        out = out + a * ((g(i, j) * (1 - fu) + g(i + 1, j) * fu) * (1 - fv) + (g(i, j + 1) * (1 - fu) + g(i + 1, j + 1) * fu) * fv)
        s += a
        a *= .5
    return 2 * out / s - 1


def korkeus(x, y, hieno=True):
    """Maan korkeus ja tien osuus (0..1)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d, z = y - tie_y(x), tie_z(x)
    ad = np.abs(d)
    tie = 1 - S(ad, 1.55, 1.95)
    h = np.where(d > 0, z - (z + 1.3) * S(d, 2.5, 9.5 + .55 * (z - 1.7) + 1.4 * kohina(x, 0 * x, 9, 2, 5)), z + 2.3 * S(-d, 2.6, 22) + 1.1 * kohina(x, y, 17, 3, 2) * S(-d, 3, 12) - (z + 5.0) * S(-d, 44, 70))
    h = h + (.34 + .16 * kohina(x, y, 3.1, 2, 3)) * np.exp(-((ad - 2.25) / .36) ** 2)
    h = h - .022 * np.exp(-((ad - .62) / .13) ** 2) * tie
    if hieno:
        ura = np.exp(-(d / .17) ** 2)                                                       # tästä pyörä kulkee: renkaiden tallaama kohta on tasainen ja rengas painuu siihen 3 mm (pienet kuopat jättivät renkaan 5 mm ilmaan, Niko 28.12.2026)
        h = h + (1 - tie) * (.10 * kohina(x, y, 1.7, 3, 7) + .030 * kohina(x, y, .42, 2, 9)) + tie * (.007 * kohina(x, y * 3, .5, 2, 11) * (1 - ura) + .003 * ura)
    # laiturin kohdalla penkka on tallattu
    lx = np.exp(-((x - LAITURI_X) / 1.3) ** 2)
    h = np.where((d > .5) & (d < 8), h * (1 - lx) + np.minimum(h, z - (z - LAITURI_Z + .05) * S(d, 1.6, 6.0)) * lx, h)
    w = S(x, X0, X0 + 70) * (1 - S(x, X1 - 70, X1))
    return -1.4 + (h + 1.4) * w, tie


def m_lumi():
    m, s, ul = uusi("Rantalumi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    ti = s.attr("tie", "Fac")
    d = Q.PIN / "snow_02"
    uv = s.v("DIVIDE", P, (1.6, 1.6, 1.6))
    def t(f, data=True):
        x = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", projection="BOX", projection_blend=.2)
        x.node.image = bpy.data.images.load(str(d / f), check_existing=True)
        if data:
            x.node.image.colorspace_settings.name = "Non-Color"
        return x
    kork = s.n("ShaderNodeSeparateColor", {"Color": t("disp.jpg")}, "Red")
    pit = s.v("MULTIPLY", P, (.35, 3.2, 1.0))                            # ajourien raidat kulkusuuntaan
    raita = s.kohina(pit, 2.2, 5, .6)
    lumi = s.vari(s.ala(s.kohina(P, .5, 5, .6), .3, .7), (.74, .79, .88), (.86, .88, .92))
    tie = s.vari(s.ala(raita, .38, .66), (.42, .47, .56), (.70, .74, .82))
    v = s.vari(ti, lumi, tie)
    kim = s.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 260}, "Color")
    kn = s.n("ShaderNodeSeparateColor", {"Color": kim}, "Red")
    kide = s.m("GREATER_THAN", kn, .965)                                 # yksittäisiä kiteitä, jotka välkkyvät katselukulman mukaan
    nor = s.kuoppa(s.m("ADD", kork, s.m("MULTIPLY", s.kohina(P, 38, 5, .65), .5)), s.vari(ti, (.55, .55, .55), (.28, .28, .28)), .020)
    nor = s.v("NORMALIZE", s.v("ADD", nor, s.v("SCALE", s.v("SUBTRACT", kim, (.5, .5, .5)), sk=s.m("MULTIPLY", kide, 1.1))))
    ro = s.m("SUBTRACT", s.m("SUBTRACT", .62, s.m("MULTIPLY", ti, s.ala(raita, .40, .62, .30, .05))), s.m("MULTIPLY", kide, .42))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "Specular IOR Level": .5, "Subsurface Weight": .35, "Subsurface Radius": (.04, .07, .12), "Subsurface Scale": .35, "Normal": nor})
    usvalla(s, ul, b)
    return m


def maa(x0, x1, tark=.09, y0=-30.0, y1=2.0):
    """Tarkka kaistale kuvan kohdalla ja karkea loppusaari."""
    m = m_lumi()
    def ruudukko(nimi, xs, ys, pois=None, kehys=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z, T = korkeus(X, Y)
        if kehys is not None:                                                             # reuna kulkee ympäröivän verkon särmää pitkin
            for i in (0, -1):
                Z[i] = np.interp(ys, kehys[1], korkeus(np.full(len(kehys[1]), xs[i]), kehys[1])[0])
                Z[:, i] = np.interp(xs, kehys[0], korkeus(kehys[0], np.full(len(kehys[0]), ys[i]))[0])
        n, k = X.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        kz = Z.ravel()[F].max(1)
        ok = kz > -.35
        if pois is not None:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            ok &= ~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))
        return Q.verkko(nimi, np.stack([X, Y, Z], -1).reshape(-1, 3), F[ok], m, dict(tie=T.ravel()), silea=True)
    if os.environ.get("TARKKA") == "1":                                                    # 4K: tarkan ja karkean maan limitys jätti tien pintaan mustia rakoja; nyt karkea alkaa täsmälleen tarkan reunasta (sama korjaus kuin metsa.maa_verkot)
        xs, ys = np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark)
        viivat = lambda a, b, c, d: np.r_[np.arange(a, c - 4.4, .6), np.linspace(c - 4, c, 27)[:-1], np.linspace(c, d, int(round((d - c) / .15)) + 1), np.linspace(d, d + 4, 27)[1:], np.arange(d + 4.6, b, .6)]
        XS, YS = viivat(X0, X1 + .6, xs[0], xs[-1]), viivat(-88, 6, ys[0], ys[-1])
        return ruudukko("ranta_tarkka", xs, ys, None, (XS, YS)), ruudukko("ranta", XS, YS, (xs[0], xs[-1], ys[0], ys[-1])), m
    a = ruudukko("ranta_tarkka", np.arange(x0, x1 + tark, tark), np.arange(y0, y1 + tark, tark))
    b = ruudukko("ranta", np.arange(X0, X1 + .6, .6), np.arange(-88, 6, .6), (x0 + .6, x1 - .6, y0 + .6, y1 - .6))
    return a, b, m


def instanssit(nimi, P, koko, kierto, obs, kall=None):
    """Kappaleet pisteisiin. obs: lista objekteja (origo juuressa)."""
    col = bpy.data.collections.new(nimi)
    for o in obs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        o.location, o.rotation_euler = (0, 0, 0), (0, 0, 0)
        col.objects.link(o)
    me = bpy.data.meshes.new(nimi)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    r = np.random.default_rng(len(P))
    for k, x in (("koko", koko), ("kierto", kierto), ("kax", r.normal(0, kall or 0, len(P))), ("kay", r.normal(0, kall or 0, len(P)))):
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(x, np.float32))
    ob = bpy.data.objects.new(nimi, me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(nimi, "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L = ng.nodes, ng.links
    i, u, mp, ip, ci, cx = (N_.new(q) for q in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodeInstanceOnPoints", "GeometryNodeCollectionInfo", "ShaderNodeCombineXYZ"))
    ci.inputs["Collection"].default_value = col
    ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True
    ip.inputs["Pick Instance"].default_value = True
    def at(n):
        a = N_.new("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs[0].default_value = n
        return a.outputs[0]
    L.new(i.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], ip.inputs["Points"]); L.new(ci.outputs[0], ip.inputs["Instance"])
    L.new(at("kax"), cx.inputs["X"]); L.new(at("kay"), cx.inputs["Y"]); L.new(at("kierto"), cx.inputs["Z"])
    L.new(cx.outputs[0], ip.inputs["Rotation"]); L.new(at("koko"), ip.inputs["Scale"]); L.new(ip.outputs[0], u.inputs[0])
    ob.modifiers.new(nimi, "NODES").node_group = ng
    return ob


def lumeta(m, raja=.35, maara=1.0):
    """Lisää valmiin mallin aineeseen lunta ylöspäin osoittaville pinnoille."""
    if m is None or not m.use_nodes or m.get("lumi"):
        return
    m["lumi"] = 1
    from solmut import S as _S
    s = _S(m.node_tree)
    for b in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
        nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
        P = s.n("ShaderNodeNewGeometry", ulos="Position")
        k = s.m("MULTIPLY", s.ala(s.m("ADD", s.m("ABSOLUTE", nz), s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 2.5, 5, .65), .5), 1.1)), raja, raja + .28), maara)
        for nimi, arvo in (("Base Color", (.80, .85, .93)), ("Roughness", (.7, .7, .7))):
            p = b.inputs[nimi]
            v = p.links[0].from_socket if p.is_linked else (tuple(p.default_value)[:3] if hasattr(p.default_value, "__len__") else (p.default_value,) * 3)
            s.kiinni(p, s.vari(k, v, arvo))


def _puumallit(nimi, valinta=None, lumi=True):
    import re
    k = re.compile(valinta) if valinta else None
    obs = [o for o in Q.malli(nimi, objektit=(lambda q: bool(k.search(q))) if k else None) if o.type == "MESH"]
    for o in obs:
        for m in o.data.materials:
            if lumi:                                                                        # kesäkuvissa oksilla ei ole lunta
                lumeta(m)
    return obs


def kasvusto(x0, x1, siemen=3, tiheys=.040, raja=4.6):
    """Kuuset ja männyt harjulla: tiheässä maan puolella, harvassa järven puolella niin, että järvi näkyy välistä."""
    r = np.random.default_rng(siemen)
    n = int((x1 - x0) * 60 * tiheys)
    x, y = r.uniform(x0, x1, n), r.uniform(-75, -20, n)
    d = y - tie_y(x)
    ok = d < -raja - 1.2 * r.random(n)                              # raja: kamerakäytävä tien ja metsän välissä
    x, y = x[ok], y[ok]
    # järven puolen yksittäiset puut
    xe = np.arange(x0 + 7, x1, 19.0) + r.uniform(-6, 6, len(np.arange(x0 + 7, x1, 19.0)))
    ye = tie_y(xe) + r.uniform(4.0, 5.6, len(xe))
    ok = np.abs(xe - LAITURI_X) > 9
    x, y = np.r_[x, xe[ok]], np.r_[y, ye[ok]]
    # vähimmäisväli
    pit = []
    for i in range(len(x)):
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > 2.3 ** 2 for j in pit[-60:]):
            pit.append(i)
    x, y = x[pit], y[pit]
    z = korkeus(x, y)[0]
    ok = z > .5
    return np.stack([x, y, z - .12], 1)[ok], r


def puusto(x0, x1, siemen=3, tiheys=.040, raja=4.6):
    P, r = kasvusto(x0, x1, siemen, tiheys, raja)
    manty = r.random(len(P)) < .30
    out = []
    for nimi, ok, kork in (("fir_tree_01", ~manty, 14.5), ("pine_tree_01", manty, 1.0)):
        obs = _puumallit(nimi, rf"^{nimi}_[a-z]_LOD1$")
        for o in obs:                                                  # korkeus yhtenäistetään 1 metriksi
            h = max(c[2] for c in o.bound_box)
            for v in o.data.vertices:
                v.co /= h
        n = int(ok.sum())
        out.append(instanssit("Puut " + nimi, P[ok] - [0, 0, .24], np.clip(r.normal(12.5, 3.2, n), 6, 19), r.uniform(0, 6.28, n), obs, .02))
    return out


def _royhy(V, F, K_, c0, kall, r, pit=.23, n=125):
    """4K: ruo'on röyhy on taipunut töyhtö, jossa on satakunta ohutta haaraa. Yhdeksän suorakaidetta näytti lähellä palikoilta tikussa."""
    su, w0 = r.uniform(0, 6.283), r.uniform(.05, .11)                                     # kumpaan suuntaan töyhtö nuokkuu ja kuinka paljon
    no = np.array([math.cos(su), math.sin(su), 0.0])
    akseli = lambda t: c0 + np.array([kall[0], kall[1], 1.0]) * pit * (t - .42) + no * w0 * np.maximum(t - .15, 0) ** 1.8 - np.array([0, 0, .03]) * np.maximum(t - .55, 0) ** 2
    def haara(a, d, l, w, k):
        """Kapeneva kaari pisteestä a suuntaan d, kärki painuu."""
        s = np.cross(d, r.normal(0, 1, 3))
        s /= np.linalg.norm(s) + 1e-9
        n0, P = len(V), [a + d * l * t - np.array([0, 0, l * .45 * t * t]) for t in (0, .5, 1.0)]
        for q_, x in zip((1.0, .8, .12), P):
            V.extend([x - s * w * q_, x + s * w * q_])
            K_.extend([k, k])
        F.extend([[n0, n0 + 1, n0 + 3, n0 + 2], [n0 + 2, n0 + 3, n0 + 5, n0 + 4]])
    for t in np.linspace(0, .94, 9):                                                          # töyhdön ranka
        haara(akseli(t), (akseli(t + .11) - akseli(t)) / np.linalg.norm(akseli(t + .11) - akseli(t)), pit * .12, .0013, .4)
    for t in np.sort(r.uniform(.0, 1.0, n)) ** .9:
        yl = akseli(t + .05) - akseli(t)
        yl /= np.linalg.norm(yl)
        d = yl * r.uniform(.75, 1.25) + no * r.uniform(.05, .65) + r.normal(0, .30, 3) * [1, 1, .3]
        haara(akseli(t), d / np.linalg.norm(d), (.080 * (1.05 - t) + .022) * r.uniform(.55, 1.15), r.uniform(.0009, .0017), r.uniform(.6, 1.0))


def ruovikko(x0, x1, siemen=5):
    """Järviruoko jään reunassa: kellertävät korret ja röyhyt."""
    r = np.random.default_rng(siemen)
    m, s, ul = uusi("Ruoko")
    k = s.attr("k", "Fac")
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(k, (.30, .20, .085), (.42, .30, .17)), "Roughness": .8, "Subsurface Weight": .1})
    usvalla(s, ul, b)
    obs, r2 = [], np.random.default_rng(siemen + 900)                                       # oma arvonta röyhyille: korret pysyvät paikoillaan
    for q in range(4):
        V, F, K_ = [], [], []
        for _ in range(26):
            p = r.normal(0, .22, 2)
            h, kall, w = r.uniform(1.1, 1.9), r.normal(0, .16, 2), .0045
            a = r.uniform(0, np.pi)
            u = np.array([np.cos(a), np.sin(a), 0])
            n0 = len(V)
            for t in np.linspace(0, 1, 6):
                c = np.array([p[0] + kall[0] * t * t * h, p[1] + kall[1] * t * t * h, h * t])
                V += [c - u * w * (1.2 - .7 * t), c + u * w * (1.2 - .7 * t)]
                K_ += [0, 0]
            F += [[n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2] for i in range(5)]
            c0 = np.array([p[0] + kall[0] * h, p[1] + kall[1] * h, h])
            for j in range(9):                                                   # röyhy
                t = j / 9
                e = c0 + np.array([kall[0], kall[1], 1]) * .16 * (t - .5)
                su = r.normal(0, 1, 3) * [1, 1, .3]
                su = su / np.linalg.norm(su) * .05 * (1.1 - t)
                if TARKKA:
                    continue
                n0 = len(V)
                V += [e, e + su + [0, 0, .015], e + su * .9 + [0, 0, .03], e + [0, 0, .022]]
                K_ += [1] * 4
                F.append([n0, n0 + 1, n0 + 2, n0 + 3])
            if TARKKA:
                _royhy(V, F, K_, c0, kall, r2)
        obs.append(Q.verkko(f"ruoko{q}", np.array(V), np.array(F), m, dict(k=np.array(K_, float))))
    n = int((x1 - x0) * 2.4)
    x = r.uniform(x0, x1, n)
    ti = kohina(x, 0 * x, 13, 2, 21) > -.05
    x = x[ti & (np.abs(x - LAITURI_X) > 1.6)]
    y = np.empty_like(x)
    ys = np.linspace(-26, 4, 301)
    for i, q in enumerate(x):
        h = korkeus(np.full(301, q), ys, False)[0]
        j = np.flatnonzero(h > -.02)
        y[i] = ys[j[-1]] + r.normal(.35, .55)
    return instanssit("Ruovikko", np.stack([x, y, np.maximum(0, korkeus(x, y)[0]) - .02], 1), r.uniform(.75, 1.15, len(x)), r.uniform(0, 6.28, len(x)), obs)


def rantakivet(x0, x1, siemen=8):
    r = np.random.default_rng(siemen)
    obs = [o for n in ("boulder_01", "namaqualand_boulder_02") for o in _puumallit(n)]
    n = int((x1 - x0) / 2.6)
    x = r.uniform(x0, x1, n)
    x = x[np.abs(x - LAITURI_X) > 2.4]
    ys = np.linspace(-26, 4, 301)
    y = np.array([ys[np.flatnonzero(korkeus(np.full(301, q), ys, False)[0] > .12)[-1]] for q in x]) + r.normal(0, .5, len(x))
    return instanssit("Rantakivet", np.stack([x, y, korkeus(x, y)[0] - .10], 1), r.lognormal(-.9, .45, len(x)), r.uniform(0, 6.28, len(x)), obs, .12)


def laituri(pituus=15.0):
    """Lankkulaituri rannasta järvelle (+y). Palauttaa nokan y:n."""
    r = np.random.default_rng(12)
    y0 = float(tie_y(LAITURI_X)) + 5.0
    y1 = y0 + pituus
    puu = Q.m_pinta("Laiturilankku", "weathered_planks", 1.3, savy=(.62, .58, .55), kirkkaus=.75, bump=1.2)
    tumma = Q.m_pinta("Laiturin palkki", "weathered_planks", 1.0, savy=(.34, .31, .29), kirkkaus=.7)
    lumi = bpy.data.materials.get("Rantalumi") or m_lumi()
    y = np.arange(y0, y1, .134)
    n = len(y)
    kes = np.stack([LAITURI_X + r.normal(0, .010, n), y + .061, LAITURI_Z - .016 + r.normal(0, .0018, n)], 1)
    Q.laatikot("lankut", kes, np.stack([np.full(n, 1.72) + r.normal(0, .014, n), np.full(n, .121), np.full(n, .032)], 1), puu, r.normal(0, .006, n), viiste=.004)
    Q.laatikot("palkit", [[LAITURI_X + sx, (y0 + y1) / 2, LAITURI_Z - .10] for sx in (-.70, .70)], [[.095, pituus - .10, .135]] * 2, tumma)
    py = np.arange(y0 + .5, y1 + .1, 2.55)
    py[-1] = y1 - .16
    for q in py:
        for sx in (-.90, .90):
            hk = LAITURI_Z + (.52 if q == py[-1] else .16 + .05 * r.random())
            Q.putki("paalu", [[LAITURI_X + sx, q, -1.0], [LAITURI_X + sx + r.normal(0, .008), q, hk]], .076, tumma, 14)
            z = np.linspace(0, 1, 8)                                             # lumilakki
            Q.putki("lumilakki", [[LAITURI_X + sx, q, hk - .004 + .062 * t] for t in z], .086 * np.sqrt(np.clip(1 - z ** 2.4, 1e-4, 1)), lumi, 14)
    Q.laatikot("poikkipuut", [[LAITURI_X, q, LAITURI_Z - .205] for q in py], [[1.94, .085, .11]] * len(py), tumma)
    # lumi lankuilla: ohut kerros reunoilla, keskellä tallattu
    xs, ys_ = np.arange(-.86, .861, .02), np.arange(y0 - .4, y1, .02)
    X, Y = np.meshgrid(xs, ys_, indexing="ij")
    kerros = .010 + .030 * np.clip(.10 + np.abs(X / .86) ** 2.2 + .55 * kohina(X * 1.4, Y, .8, 3, 31), 0, 1.4)      # ohut lumi kauttaaltaan, reunoilla paksumpi
    rako = np.abs(((Y - y0) % .134) - .1275) < .007
    kerros = np.where(rako, kerros * .25 - .012, kerros)
    k = X.shape
    a = np.arange(k[0] * k[1]).reshape(k)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    ok = kerros.ravel()[F].max(1) > .0015
    Q.verkko("laiturilumi", np.stack([X + LAITURI_X, Y, LAITURI_Z + kerros], -1).reshape(-1, 3), F[ok], lumi, dict(tie=np.zeros(X.size)), silea=True)
    return y0, y1


# ---------- ajo tiellä ----------

def reitti(x_alku, s):
    """Matka s (m, taulukko) tietä pitkin kohdasta x_alku. Palauttaa Ajo-luokan suureet: paikka (kehon akselit), suunta, nousu, kaarevuus."""
    xs = np.arange(x_alku - 30, x_alku + float(np.max(s)) + 60, .05)
    ys, zs = tie_y(xs), tie_z(xs)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    L -= np.interp(x_alku, xs, L)
    f = lambda q, A: np.interp(q, L, A)
    s = np.asarray(s, float)
    a, b = -.470, .640                                                          # taka- ja etupyörän kosketus keskiöstä
    za, zb = f(s + a, zs), f(s + b, zs)
    nousu = np.arctan2(zb - za, b - a)
    z = za + (zb - za) * (-a) / (b - a)
    dx, dy = f(s + b, xs) - f(s + a, xs), f(s + b, ys) - f(s + a, ys)
    suunta = np.unwrap(np.arctan2(dx, -dy))                                      # Blenderin (dx, dy) = kehon (dx, -dy)
    d2 = np.unwrap(np.arctan2(f(s + 1.5, ys) - f(s - 1.5, ys), f(s + 1.5, xs) - f(s - 1.5, xs)))
    kap = (np.unwrap(np.arctan2(np.gradient(ys, xs), 1.0)))
    kaari = np.interp(s, L, np.gradient(kap, L))                                 # + = vasempaan
    X = np.stack([f(s, xs), z, -f(s, ys)], 1)
    return X, suunta, nousu, kaari
