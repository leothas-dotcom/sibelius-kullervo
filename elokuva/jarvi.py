"""Pielinen ja Koli jäällä: oikea maasto, metsä, musta jää halkeamineen, jäälautat, tähdet ja revontulet, joita orkesterin spektri liikuttaa."""
import math

import bpy
import numpy as np

import keho as K
import paikat as Q
from solmut import S, uusi

D = K.JUURI / "build" / "elokuva"
KOLI = np.array([15.0, 1965.0, 251.0])
YO = (.010, .020, .050)


def usvalla(s, ulos, b, vari=(.020, .036, .075), t=1 / 9000.0):
    Q._ulos(s, ulos, b, (vari, t))


def maasto(o, y1=8500, x0=-5600, x1=5600, y0=-1200):
    d = np.load(D / "maasto" / "koli.npz")
    x, y = d["x"], d["y"]
    ix, iy = np.flatnonzero((x > x0) & (x < x1)), np.flatnonzero((y > y0) & (y < y1))
    z, j, r = d["z"][np.ix_(ix, iy)], d["jarvi"][np.ix_(ix, iy)], d["ranta"][np.ix_(ix, iy)]
    x, y = x[ix], y[iy]
    n, m = z.shape
    rng = np.random.default_rng(2)
    zz = np.where(j, -3.0, np.maximum(z, .25) + .5 * np.clip(r / 30, 0, 1))
    X, Y = np.meshgrid(x, y, indexing="ij")
    V = np.stack([X, Y, zz], -1).reshape(-1, 3)
    a = np.arange(n * m).reshape(n, m)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    maa = ~(j[:-1, :-1] & j[1:, :-1] & j[1:, 1:] & j[:-1, 1:]).ravel()
    F = F[maa][:, ::-1]
    m_, s, ul = uusi("Vaara")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
    k = s.kohina(P, .012, 8, .6)
    lumi = s.vari(s.ala(k, .3, .7), (.52, .57, .68), (.72, .77, .86))
    kivi = s.vari(s.ala(s.kohina(P, .05, 8, .65), .3, .7), (.05, .05, .055), (.22, .21, .21))
    v = s.vari(s.ala(s.m("ADD", nz, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), .25)), .72, .84), kivi, lumi)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .85, "Specular IOR Level": .15})
    usvalla(s, ul, b)
    ob = Q.verkko("vaara", V, F, m_, silea=True)
    # metsä: pisteitä maalle, tiheys laskee etäisyyden mukaan
    gx, gy = np.gradient(z, 10.0)
    kal = np.hypot(gx, gy)
    et = np.hypot(X, Y)
    tih = np.where(~j & (r > 12) & (kal < 1.0), 1.0, 0) * np.interp(et, [0, 2500, 5000, 9000, 12000], [1.9, 1.7, 1.0, .45, .22])
    au = np.sin(X * .0041 + np.sin(Y * .0052) * 2) * np.sin(Y * .0047 + np.sin(X * .0031) * 2)
    tih = tih * (1 - .8 * np.clip((au - .55) / .2, 0, 1)) * (1 - .75 * np.clip((z - 225) / 20, 0, 1))
    kpl = rng.poisson(tih)
    i, k_ = np.nonzero(kpl)
    c = np.repeat(np.arange(len(i)), kpl[i, k_])
    i, k_ = i[c], k_[c]
    px, py = x[i] + rng.uniform(-5, 5, len(i)), y[k_] + rng.uniform(-5, 5, len(i))
    ko = np.clip(rng.normal(17, 4.5, len(i)), 6, 28) * np.interp(np.hypot(px, py), [0, 5000, 12000], [1, 1.12, 1.6]) * np.where(z[i, k_] > 200, .7, 1)
    P3 = np.stack([px, py, zz[i, k_] - .4], 1)
    mob, kie = metsa(P3, ko, rng)
    o.karsi = lambda kP, kS, puoli: karsi(mob, P3, ko, kie, kP, kS, puoli, getattr(o, "puukatto", None))
    return ob, len(i)


def karsi(ob, P, ko, kie, kP, kS, puoli, katto=None):
    """Jättää vain puut, jotka näkyvät otoksen kamerasta: kuva-alan sisällä eivätkä rinteen tai edempien puiden takana. Ruutu nopeutuu 8 s -> alle 1 s."""
    ok = np.zeros(len(P), bool)
    for c, d, h in zip(kP, kS, puoli):
        q = P - c
        az = np.arctan2(q[:, 0], q[:, 1]) - np.arctan2(d[0], d[1])
        az = (az + np.pi) % (2 * np.pi) - np.pi
        i = np.flatnonzero(np.abs(az) < h)
        r = np.hypot(q[i, 0], q[i, 1]) + 1e-3
        b = np.floor(az[i] / 8e-4).astype(np.int64)
        b -= b.min() if len(b) else 0
        n = np.lexsort((r, b))
        i, r, b = i[n], r[n], b[n]
        el = np.arctan2(q[i, 2] + .45 * ko[i], r) + b * 10.0
        yla = np.arctan2(q[i, 2] + ko[i], r) + b * 10.0
        m = np.maximum.accumulate(np.concatenate([[-9.0], el]))[:-1]
        ok[i[yla > m - 4e-4]] = True
    if katto and ok.sum() > katto:                                  # lennossa puita on liikaa: kaukaisia harvennetaan ja jäljelle jääviä kasvatetaan vastaavasti
        lahi = np.hypot(P[:, 0], P[:, 1]) < 1000
        kau = np.flatnonzero(ok & ~lahi)
        os_ = max(.05, (katto - (ok & lahi).sum()) / len(kau))
        ok[kau] = np.random.default_rng(4).random(len(kau)) < os_
        ko = np.where(lahi, ko, ko * min(1.35, os_ ** -.25))
    me = bpy.data.meshes.new("puupisteet")
    me.vertices.add(int(ok.sum()))
    me.vertices.foreach_set("co", P[ok].astype(np.float32).ravel())
    for k, x in (("koko", ko), ("kierto", kie)):
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(x[ok], np.float32))
    ob.data = me
    return int(ok.sum()), len(P)


def _kuusi(siemen, kerroksia=9, sivuja=9):
    """Luminen kuusi: porrastetut, repaleiset oksakerrokset ja runko. Korkeus 1."""
    r = np.random.default_rng(siemen)
    V, F, L = [], [], []
    for k in range(kerroksia):
        a = k / kerroksia
        z0, z1 = .10 + .86 * a, .10 + .86 * a + .20 * (1 - a * .55)
        R = .175 * (1 - a) ** .85 + .012
        n0 = len(V)
        for i in range(sivuja):
            t = 2 * np.pi * (i + .5 * (k % 2)) / sivuja + r.normal(0, .10)
            q = R * r.uniform(.72, 1.18)
            V.append([q * np.cos(t), q * np.sin(t), z0 - .035 * r.uniform(.3, 1.4)])
            L.append(1)
            t2 = t + np.pi / sivuja
            V.append([q * .52 * np.cos(t2), q * .52 * np.sin(t2), z0 + .025])
            L.append(0)
        V.append([0, 0, min(1.0, z1)])
        L.append(1)
        for i in range(2 * sivuja):
            F.append([n0 + i, n0 + (i + 1) % (2 * sivuja), n0 + 2 * sivuja])
    n0 = len(V)
    for i in range(4):
        t = np.pi / 2 * i
        V += [[.012 * np.cos(t), .012 * np.sin(t), 0], [.010 * np.cos(t), .010 * np.sin(t), .16]]
        L += [0, 0]
    for i in range(4):
        a, b = n0 + 2 * i, n0 + 2 * ((i + 1) % 4)
        F += [[a, b, b + 1], [a, b + 1, a + 1]]
    return np.array(V), np.array(F), np.array(L, float)


def metsa(P, koko, rng):
    m, s, ul = uusi("Kuusi")
    nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
    sat = s.n("ShaderNodeObjectInfo", ulos="Random")
    kr = s.attr("karki", "Fac")
    lu = s.ala(s.m("ADD", s.m("MULTIPLY", s.m("ABSOLUTE", nz), .55), s.m("ADD", s.m("MULTIPLY", kr, .45), s.m("MULTIPLY", sat, .15))), .55, .95)
    v = s.vari(lu, s.vari(sat, (.006, .012, .010), (.014, .022, .016)), (.50, .56, .68))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .9, "Specular IOR Level": .1})
    usvalla(s, ul, b)
    col = bpy.data.collections.new("Kuuset")
    for i in range(5):
        V, F, L = _kuusi(i + 1)
        ob = Q.verkko(f"kuusi{i}", V, F, m, dict(karki=L))
        bpy.context.scene.collection.objects.unlink(ob)
        col.objects.link(ob)
    me = bpy.data.meshes.new("puupisteet")
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    kie = rng.uniform(0, 6.28, len(P))
    for k, x in (("koko", koko), ("kierto", kie)):
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(x, np.float32))
    ob = bpy.data.objects.new("metsa", me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new("Metsa", "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L = ng.nodes, ng.links
    i, u, mp, ip, ci = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput"), N_.new("GeometryNodeMeshToPoints"), N_.new("GeometryNodeInstanceOnPoints"), N_.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = col
    ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True
    ip.inputs["Pick Instance"].default_value = True
    ko, ki, cx = N_.new("GeometryNodeInputNamedAttribute"), N_.new("GeometryNodeInputNamedAttribute"), N_.new("ShaderNodeCombineXYZ")
    ko.data_type = ki.data_type = "FLOAT"
    ko.inputs[0].default_value, ki.inputs[0].default_value = "koko", "kierto"
    L.new(i.outputs[0], mp.inputs[0])
    L.new(mp.outputs[0], ip.inputs["Points"])
    L.new(ci.outputs[0], ip.inputs["Instance"])
    L.new(ki.outputs[0], cx.inputs["Z"])
    L.new(cx.outputs[0], ip.inputs["Rotation"])
    L.new(ko.outputs[0], ip.inputs["Scale"])
    L.new(ip.outputs[0], u.inputs[0])
    ob.modifiers.new("Metsa", "NODES").node_group = ng
    return ob, kie


def m_jaa(lahi=None, kauko=None, lumi=.42, nimi="Jaa", hehku=(1.0, .17, .025), lautta=False, raja=68.0):
    """Musta jää. lahi, kauko: paikat.Halkeamat (xy). Säädöt: aika, hehkuteho, lumi."""
    m, s, ul = uusi(nimi)
    P = s.attr("lepo") if lautta else s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    d = s.n("ShaderNodeCameraData", ulos="View Distance")
    # vanhat railot ja säröt jään sisällä: ohuita vaaleita viivoja kolmessa koossa
    var = s.v("ADD", P, s.v("SCALE", s.v("SUBTRACT", s.kohina(P, .16, 4, ulos="Color"), (.5, .5, .5)), sk=5.0))
    sar = 0.0
    for tih, lev, voi in ((.022, .0012, 1.0), (.11, .0030, .75), (.55, .0070, .42)):
        h = s.halkeama(var, tih)
        le = s.m("ADD", lev, s.m("MULTIPLY", d, 5e-7 / 1 * 1.0))
        sar = s.m("MAXIMUM", sar, s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(h, 0, le)), s.m("MULTIPLY", voi, s.ala(s.kohina(P, tih * 2.3, 3), .38, .60))))
    # tuulen kinostama lumi: pitkiä kielekkeitä
    tu = s.v("MULTIPLY", s.v("ADD", P, s.v("SCALE", s.kohina(P, .02, 3, ulos="Color"), sk=22.0)), (.050, .013, 1))
    lk = s.m("ADD", s.kohina(tu, 1.0, 9, .60), s.m("MULTIPLY", s.kohina(P, 1.7, 5, .6), .10))
    ls = s.arvo("lumi", lumi)
    ra = s.m("SUBTRACT", .86, s.m("MULTIPLY", ls, .60))
    lm = s.ala(lk, ra, s.m("ADD", ra, .035))
    kuura = s.m("MULTIPLY", s.ala(lk, s.m("SUBTRACT", ra, .16), ra), .30)
    kup = s.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 26}, "Distance", feature="F1")
    kupla = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(kup, .10, .16)), s.ala(s.kohina(P, .55, 4), .56, .66))
    v = s.vari(s.ala(s.kohina(P, .07, 5), .3, .7), (.0025, .0050, .0085), (.006, .0125, .018))
    v = s.vari(s.m("MULTIPLY", sar, .85), v, (.36, .47, .55))
    v = s.vari(s.m("MULTIPLY", kupla, .45), v, (.30, .40, .46))
    v = s.vari(kuura, v, (.42, .50, .58))
    v = s.vari(lm, v, (.70, .76, .86))
    ro = s.m("ADD", s.m("ADD", .035, s.m("MULTIPLY", s.ala(s.kohina(P, .4, 5), .35, .7), .05)), s.m("ADD", s.m("MULTIPLY", kuura, .9), s.m("MULTIPLY", lm, .8)), raja=True)
    kor = s.m("ADD", s.m("MULTIPLY", lm, 1.0), s.m("MULTIPLY", s.kohina(P, 9, 4, .6), s.m("ADD", .015, s.m("MULTIPLY", lm, .35))))
    nor = s.kuoppa(kor, .5, .05)
    nor = s.kuoppa(s.kohina(P, .6, 3), .035, .25, nor)
    em = 0.0
    aika, te = s.arvo("aika", 0.0), s.arvo("hehkuteho", 0.0)
    for hk, w in ((lahi, "l"), (kauko, "k")):
        if hk is None:
            continue
        u0, u1, v0, v1 = hk.a
        cu = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", s.m("SUBTRACT", k.outputs[0], u0), u1 - u0), "Y": s.m("DIVIDE", s.m("SUBTRACT", k.outputs[1], v0), v1 - v0)})
        hi = s.n("ShaderNodeTexImage", {"Vector": cu}, "Color", extension="CLIP", interpolation="Linear")
        hi.node.image = hk.kuva(nimi + w)
        q = s.n("ShaderNodeSeparateColor", {"Color": hi})
        kk = s.m("DIVIDE", s.m("SUBTRACT", aika, hk.t0), hk.t1 - hk.t0)
        ero = s.m("SUBTRACT", kk, q.outputs[1])                      # aika halkeamisesta
        c = s.m("MULTIPLY", q.outputs[0], s.m("MULTIPLY", s.ala(ero, 0, .0025), s.m("GREATER_THAN", q.outputs[0], .003)))
        if w == "k" and lahi is not None and raja > 0:                 # lähialueella vain tarkat railot
            r_ = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": k.outputs[0], "Y": k.outputs[1]}))
            c = s.m("MULTIPLY", c, s.ala(r_, raja * .5, raja))
        v = s.vari(s.ala(c, .02, .30), v, (.55, .66, .74))
        v = s.vari(s.ala(c, .45, .75), v, (.002, .004, .006))
        ro = s.m("MAXIMUM", ro, s.m("MULTIPLY", s.ala(c, .02, .3), .55))
        nor = s.kuoppa(s.m("SUBTRACT", 1, c), 1.0, .06 if w == "l" else .5, nor)
        tuore = s.m("EXPONENT", s.m("MULTIPLY", ero, -(hk.t1 - hk.t0) * .32))
        em = s.m("MAXIMUM", em, s.m("MULTIPLY", s.m("POWER", s.ala(c, .30, 1.0), 1.6), s.m("ADD", .22, s.m("MULTIPLY", tuore, .9))))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": ro, "IOR": 1.31, "Specular IOR Level": .5, "Normal": nor,
                                         "Emission Color": s.vari(s.ala(em, .3, 1.1), hehku, (1.0, .52, .18)) if lahi or kauko else hehku, "Emission Strength": s.m("MULTIPLY", em, te) if lahi or kauko else 0.0})
    usvalla(s, ul, b, t=1 / 14000.0)
    return m


def _rosoinen(L, r, askel=.45, voima=.085):
    """Murtoviivan (x, y, leveys, hetki) jokainen väli jaetaan ja kärkiä siirretään sivuun: railo mutkittelee kuin oikea särö, ei kuin viivoitin."""
    for _ in range(3):
        d = np.diff(L[:, :2], axis=0)
        pit = np.linalg.norm(d, axis=1)
        k = (L[1:] + L[:-1]) / 2
        siirto = np.where(pit > askel, r.normal(0, voima, len(d)) * pit, 0)
        k[:, :2] += np.stack([-d[:, 1], d[:, 0]], 1) / (pit[:, None] + 1e-9) * siirto[:, None]
        U = np.empty((2 * len(L) - 1, L.shape[1]))
        U[0::2], U[1::2] = L, k
        L = U
    return L


def railot(hk, hehku=(1.0, .17, .025), ohuin=.011, nimi="jaarailot"):
    """Railot nauhoina aivan jään pinnalla: viiva on ehjä miltä etäisyydeltä tahansa. Päärailo on leveä ja kirkas, haarat hiuksenohuita ja himmeitä. Säädöt kuten jäässä: aika, hehkuteho."""
    r = np.random.default_rng(4)
    W = max(x[0, 2] for x in hk.viivat)
    m, s, ul = uusi("Railo")
    aika, te = s.arvo("aika", 0.0), s.arvo("hehkuteho", 0.0)
    ika = s.m("SUBTRACT", aika, s.attr("hetki", "Fac"))
    c = s.m("SUBTRACT", 1.15, s.m("MULTIPLY", s.m("ABSOLUTE", s.attr("sivu", "Fac")), 1.15), raja=True)
    c = s.m("MULTIPLY", c, s.ala(ika, 0, .04))
    em = s.m("MULTIPLY", s.m("POWER", s.ala(c, .30, 1.0), 1.6), s.m("ADD", .22, s.m("MULTIPLY", s.m("EXPONENT", s.m("MULTIPLY", s.m("MAXIMUM", ika, 0), -.32)), .9)))
    em = s.m("MULTIPLY", em, s.attr("voima", "Fac"))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.ala(c, .45, .75), (.55, .66, .74), (.002, .004, .006)), "Roughness": .55, "IOR": 1.31,
                                         "Emission Color": s.vari(s.ala(em, .3, 1.1), hehku, (1.0, .52, .18)), "Emission Strength": s.m("MULTIPLY", em, te)})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: s.ala(c, .02, .30), 1: s.n("ShaderNodeBsdfTransparent"), 2: b}).outputs[0], ul.inputs[0])
    V, F, sivu, hetki, voima, matka, n = [], [], [], [], [], [], 0
    for j, L in enumerate(sorted((x for x in hk.viivat if len(x) > 1), key=lambda x: x[0, 2])):                     # leveimmät päällimmäisiksi
        L = _rosoinen(L, r)
        d = np.diff(L[:, :2], axis=0)
        kul = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        ta = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]])
        ta /= np.linalg.norm(ta, axis=1, keepdims=True) + 1e-9
        no = np.stack([-ta[:, 1], ta[:, 0]], 1)
        co = np.abs((ta[1:] * d).sum(1))
        w = np.maximum(ohuin, L[:, 2] * .62) / np.clip(np.r_[1, co], .6, 1) * r.uniform(.72, 1.2, len(L))
        w *= np.clip(kul / 5, .12, 1) * np.clip((kul[-1] - kul) / 5, .10, 1)                                        # molemmat päät suippenevat
        z = np.full(len(L), .004 + 1.5e-4 * j)
        V.append(np.stack([np.column_stack([L[:, :2] - no * w[:, None], z]), np.column_stack([L[:, :2] + no * w[:, None], z])], 1).reshape(-1, 3))
        i = n + 2 * np.arange(len(L) - 1)
        F.append(np.stack([i, i + 2, i + 3, i + 1], 1))
        sivu.append(np.tile([-1.0, 1.0], len(L)))
        hetki.append(np.repeat(L[:, 3], 2))
        voima.append(np.repeat(np.clip(L[:, 2] / W * 1.5, .22, 1) ** .7, 2))
        matka.append(np.repeat(L[:, 4], 2))
        n += 2 * len(L)
    ob = Q.verkko(nimi, np.concatenate(V), np.concatenate(F), m, dict(sivu=np.concatenate(sivu), hetki=np.concatenate(hetki), voima=np.concatenate(voima), matka=np.concatenate(matka)))
    ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False                                              # ei peilaudu jäähän omaksi kaksoiskuvakseen
    return m


def jaa(m, z=0.0, reika=None):
    """Jään pinta: reika = säde, jonka sisällä pinta puuttuu (lautat tilalla)."""
    if reika is None:
        return Q.taso("jaa", -15000, 15000, -9000, 16000, z, m)
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    V, F = [], []
    for r in (reika, reika * 1.5, 1500, 16000):
        V += np.stack([r * np.cos(a), r * np.sin(a), np.full(96, z)], 1).tolist()
    for k in range(3):
        for i in range(96):
            j = (i + 1) % 96
            F.append([k * 96 + i, (k + 1) * 96 + i, (k + 1) * 96 + j, k * 96 + j])
    return Q.verkko("jaa", V, F, m)


class Lautat:
    """Jäälautat: jokainen on oma jäykkä kappaleensa. Kallistus ja kohoilu niin pieniä ja raot niin leveitä, etteivät lautat osu toisiinsa."""
    PAKS, RAKO, KULMA = .42, .26, math.radians(9.5)

    def __init__(self, mat, m_syrja, sade=250, keskus=(0, 0), oma=1):
        d = np.load(D / "maasto" / "lautat.npz")
        n, P, c = d["n"], d["pisteet"], d["keski"]
        alku = np.concatenate([[0], np.cumsum(n)[:-1]])
        ok = np.flatnonzero(np.hypot(*c.T) < sade)
        r = np.random.default_rng(3)
        V, F3, F4, self.oma = [], [], [], []
        self.c = c[ok] + np.asarray(keskus)
        self.koko = np.empty(len(ok))
        kid = []
        for q, i in enumerate(ok):
            p = P[alku[i]:alku[i] + n[i]] - c[i]
            # sisennys raon verran: jokaista sivua siirretään sisään
            e = np.roll(p, -1, 0) - p
            nn = np.stack([e[:, 1], -e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-9)
            h = (nn * p).sum(1) - self.RAKO / 2
            u = []
            for a in range(len(p)):
                A = np.stack([nn[a - 1], nn[a]])
                if abs(np.linalg.det(A)) > .08:
                    u.append(np.linalg.solve(A, [h[a - 1], h[a]]))
            u = np.array(u)
            if len(u) < 3:
                u = p * .8
            self.koko[q] = np.linalg.norm(u, axis=1).max()
            # rosoinen reuna: sivut jaetaan ja kärkiä vedetään hieman sisään
            w = []
            for a in range(len(u)):
                p0, p1 = u[a], u[(a + 1) % len(u)]
                m_ = max(1, int(np.linalg.norm(p1 - p0) / 1.1))
                for t in range(m_):
                    x = p0 + (p1 - p0) * t / m_
                    w.append(x * (1 - r.uniform(0, .035)))
            w = np.array(w)
            k = len(w)
            n0 = len(V)
            V += np.column_stack([w, np.zeros(k)]).tolist() + np.column_stack([w * .985, np.full(k, -self.PAKS)]).tolist() + [[0, 0, 0]]
            for a in range(k):
                b = (a + 1) % k
                F3.append([n0 + a, n0 + b, n0 + 2 * k])
                F4.append([n0 + a, n0 + k + a, n0 + k + b, n0 + b])
            kid += [q] * (2 * k + 1)
        self.V0, self.kid = np.array(V), np.array(kid)
        self.n = len(ok)
        me = bpy.data.meshes.new("lautat")
        me.vertices.add(len(V))
        F3, F4 = np.array(F3, np.int32), np.array(F4, np.int32)
        me.loops.add(F3.size + F4.size)
        me.loops.foreach_set("vertex_index", np.concatenate([F3.ravel(), F4.ravel()]))
        me.polygons.add(len(F3) + len(F4))
        me.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(F3)) * 3, F3.size + np.arange(len(F4)) * 4]).astype(np.int32))
        me.polygons.foreach_set("material_index", np.concatenate([np.zeros(len(F3), np.int32), np.ones(len(F4), np.int32)]))
        a = me.attributes.new("lepo", "FLOAT_VECTOR", "POINT")
        le = self.V0.copy()
        le[:, :2] += self.c[self.kid]
        a.data.foreach_set("vector", le.astype(np.float32).ravel())
        me.materials.append(mat)
        me.materials.append(m_syrja)
        self.ob = bpy.data.objects.new("lautat", me)
        bpy.context.scene.collection.objects.link(self.ob)
        self.iskut = []
        self.r = r
        self.ax = r.normal(size=(self.n, 2))
        self.ax /= np.linalg.norm(self.ax, axis=1, keepdims=True)
        self.f = r.uniform(1.1, 2.0, self.n) * np.interp(self.koko, [1, 4, 12], [1.2, .85, .5])
        self.vaihe = r.uniform(0, 6.28, self.n)
        self.oma = int(np.argmin(np.hypot(*(self.c - np.asarray(keskus)).T)))
        self._asema(np.zeros(self.n), np.zeros(self.n), np.zeros((self.n, 2)))
        me.update(calc_edges=True)

    def isku(self, t, paikka=(0, 0), voima=1.0, nopeus=70.0, sade=140.0, jaa=.45):
        """Aalto lähtee paikasta; lautat kallistuvat poispäin ja jäävät osin vinoon (jaa)."""
        self.iskut.append((t, np.asarray(paikka, float), voima, nopeus, sade, jaa, self.r.uniform(.6, 1.2, self.n)))

    def _asema(self, kul, z, ax):
        c, s = np.cos(kul)[self.kid], np.sin(kul)[self.kid]
        a = np.column_stack([ax, np.zeros(self.n)])[self.kid]
        v = self.V0
        R = v * c[:, None] + np.cross(a, v) * s[:, None] + a * (a * v).sum(1, keepdims=True) * (1 - c)[:, None]
        R[:, :2] += self.c[self.kid]
        R[:, 2] += z[self.kid]
        self.ob.data.vertices.foreach_set("co", R.astype(np.float32).ravel())
        self.ob.data.update()

    def paivita(self, t, i=0):
        kx = np.zeros((self.n, 2))
        z = .012 * np.sin(t * 1.1 + self.vaihe) * (len(self.iskut) > 0 and t > self.iskut[0][0])
        for t0, p, v, no, sa, ja, sat in self.iskut:
            d = self.c - p
            e = np.hypot(*d.T)
            a = t - t0 - e / no
            on = a > 0
            a = np.clip(a, 0, None)
            am = v * sat * np.exp(-e / sa)
            w = 2 * np.pi * self.f
            y = np.exp(-a * 1.5) * np.sin(w * a) * .9 + ja * (1 - np.exp(-a * 3))
            suunta = np.stack([-d[:, 1], d[:, 0]], 1) / (e[:, None] + 1e-6) * .75 + self.ax * .55
            kx += (am * y * on)[:, None] * suunta * .20
            z = z + am * on * np.exp(-a * 1.9) * np.sin(w * a * .8) * .34
        kul = np.linalg.norm(kx, axis=1)
        ax = kx / (kul[:, None] + 1e-9)
        # suuret lautat kallistuvat vähemmän; yläraja takaa, ettei naapureihin osuta
        kul = self.KULMA * np.tanh(kul * np.interp(self.koko, [1, 5, 14], [1.0, .55, .16]) / self.KULMA)
        z = .06 + np.clip(z, -.30, .42)
        kul[self.oma], z[self.oma] = 0, .06
        self._asema(kul, z, ax)


def vesi(o, z=-.16):
    m, s, ul = uusi("Vesi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    a = s.arvo("aika", 0)
    q = s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", a, .35), "Y": s.m("MULTIPLY", a, .22), "Z": s.m("MULTIPLY", a, .5)})
    h = s.m("ADD", s.kohina(s.v("ADD", P, q), .9, 4, .5), s.m("MULTIPLY", s.kohina(s.v("ADD", P, q), 4.5, 3), .22))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.002, .006, .009), "Roughness": .03, "IOR": 1.33, "Normal": s.kuoppa(h, .35, .22)})
    # raivon hehku jään alla: voimakkain hänen kohdallaan, elää veden mukana; säätö: hehku
    ph = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    r_ = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": ph.outputs[0], "Y": ph.outputs[1]}))
    he = s.m("MULTIPLY", s.arvo("hehku", 0), s.m("MULTIPLY", s.m("ADD", s.m("EXPONENT", s.m("MULTIPLY", r_, -1 / 26.0)), s.m("MULTIPLY", s.m("EXPONENT", s.m("MULTIPLY", r_, -1 / 110.0)), .28)), s.ala(h, .35, .85, .25, 1.25)))
    s.kiinni(b.inputs["Emission Color"], (1.0, .15, .022))
    s.kiinni(b.inputs["Emission Strength"], he)
    usvalla(s, ul, b, t=1 / 14000.0)
    o.joka(lambda t, i: setattr(m.node_tree.nodes["aika"].outputs[0], "default_value", float(t - o.t0)))
    return Q.taso("vesi", -420, 420, -420, 420, z, m)


def m_syrja(lautta=False):
    m, s, ul = uusi("Jaansyrja")
    P = s.attr("lepo") if lautta else s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.kohina(s.v("MULTIPLY", P, (3, 3, 14)), 1.0, 5, .6)
    v = s.vari(s.ala(k, .3, .7), (.06, .20, .27), (.42, .62, .70))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .22, "Specular IOR Level": .6, "Subsurface Weight": .3, "Subsurface Radius": (.05, .16, .22), "Normal": s.kuoppa(k, .6, .03)})
    usvalla(s, ul, b)
    return m


def taivas(koitto=((.90, .26, .07), .10), yo=YO, teho=1.0, tahdet=1.0):
    """Yötaivas: syvä sini, tähdet, lännessä Kolin takana viimeinen kajo. koitto: (väri, voima). Säädöt: kajo, vihrea."""
    w = bpy.data.worlds.new("Yo")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes.clear()
    s = S(w.node_tree)
    ul = w.node_tree.nodes.new("ShaderNodeOutputWorld")
    d = s.n("ShaderNodeTexCoord", ulos="Generated")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": d})
    z = s.m("ABSOLUTE", k.outputs[2])
    v = s.vari(s.m("POWER", s.ala(z, 0, .75), .55), tuple(c * 2.4 for c in yo), tuple(c * .32 for c in yo))
    c, vo = koitto
    ka = s.arvo("kajo", vo)
    g = s.m("MULTIPLY", s.m("POWER", s.m("MAXIMUM", s.m("ADD", s.m("MULTIPLY", k.outputs[1], .5), .5), 0), 7), s.m("EXPONENT", s.m("MULTIPLY", z, -8.5)))
    v = s.v("ADD", v, s.v("SCALE", c, sk=s.m("MULTIPLY", g, ka)))
    vi = s.arvo("vihrea", 0)
    v = s.v("ADD", v, s.v("SCALE", (.03, .55, .22), sk=s.m("MULTIPLY", vi, s.m("ADD", .10, s.m("MULTIPLY", s.m("EXPONENT", s.m("MULTIPLY", z, -2.0)), .25)))))
    for sc, r, te in ((170, .035, 5.0), (320, .045, 1.6)):
        n = s.n("ShaderNodeTexVoronoi", {"Vector": d, "Scale": sc}, None, feature="F1")
        kir = s.m("POWER", s.n("ShaderNodeSeparateColor", {"Color": n.outputs["Color"]}, "Red"), 9)
        ti = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(n.outputs["Distance"], 0, r)), s.m("MULTIPLY", kir, te * tahdet))
        v = s.v("ADD", v, s.v("SCALE", (.80, .90, 1.0), sk=s.m("MULTIPLY", ti, s.ala(z, .02, .25))))
    b = s.n("ShaderNodeBackground", {"Color": v, "Strength": teho})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return w


class Revontulet:
    """Verhot Kolin yllä. Jokainen säde on oma sävelensä: matalat etelässä (vasemmalla), korkeat pohjoisessa; kirkkaus = sävelen voima äänitteessä juuri nyt."""
    def __new__(cls, o, verhoja=5, teho=1.0, taivas=False, **k):
        """taivas=True: uusi ilme, koko taivas ja valo maisemaan (Taivaanpalo). Oletus on vanha, koska alun kuvat on hyväksytty sillä."""
        return Taivaanpalo(o, verhoja, teho, **k) if taivas else super().__new__(cls)

    def __init__(self, o, verhoja=5, teho=1.0, taivas=False):
        self.S = np.load(D / "spektri.npy", mmap_mode="r")
        self.o, self.v = o, []
        m, s, ul = uusi("Revontuli")
        ko, sa, om = s.attr("kor", "Fac"), s.attr("sae", "Fac"), s.attr("oma", "Fac")
        te, vi, vo = s.arvo("teho", teho), s.arvo("vihrea", 0.0), s.arvo("viha", 0.0)
        prof = s.m("MULTIPLY", s.m("MULTIPLY", s.ala(ko, 0, .05), s.m("EXPONENT", s.m("MULTIPLY", ko, -4.2))), s.m("POWER", s.m("SUBTRACT", 1, ko, raja=True), 2.2))
        a = s.vari(s.ala(ko, .02, .55), (.05, 1.0, .38), (.16, .10, .80))
        a = s.vari(vo, a, s.vari(s.ala(ko, .0, .40), (1.0, .20, .03), (.55, .01, .035)))
        a = s.vari(vi, a, s.vari(s.ala(ko, .1, .9), (.10, 1.0, .30), (.20, .85, .45)))
        e = s.m("MULTIPLY", s.m("MULTIPLY", prof, s.m("POWER", sa, 1.35)), s.m("MULTIPLY", te, om))
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": a, "Strength": e})}).outputs[0], ul.inputs[0])
        self.m = m
        r = np.random.default_rng(11)
        self.nu, self.nv = 900, 14
        i = np.arange(self.nu * self.nv).reshape(self.nu, self.nv)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        for q in range(verhoja):
            y = 7000 + 2600 * q
            u = np.linspace(-1, 1, self.nu)
            ob = Q.verkko(f"verho{q}", np.zeros((self.nu * self.nv, 3)), F, m, dict(kor=np.tile(np.linspace(0, 1, self.nv), self.nu), sae=np.zeros(self.nu * self.nv), oma=np.full(self.nu * self.nv, .55 ** abs(q - 1.2) + .10)), silea=True)
            ob.visible_diffuse = ob.visible_shadow = False
            self.v.append((ob, y, u, r.uniform(0, 6.28, 8), 1 + .10 * q))
        self.kohina = np.interp(np.linspace(0, 400, 40000), np.arange(401), r.random(401))

    def paivita(self, t, i=0):
        f = np.clip(t * 30, 0, len(self.S) - 2)
        k = int(f)
        # nyt ja hieman mennyttä: säde syttyy heti ja hiipuu puolessa sekunnissa
        nyt = np.max([self.S[max(0, k - j)] * math.exp(-j / 11) for j in range(0, 30)], 0)
        nyt = np.convolve(nyt, [.2, .6, .2], "same")
        for ob, y, u, fa, le in self.v:
            h = lambda a, b, c: np.sin(u * a + t * b + fa[c])
            x = u * 11500 * le + 900 * h(5.2, .05, 0) + 350 * h(13, -.09, 1)
            yy = y + 1500 * h(3.1, .035, 2) + 620 * h(8.3, -.06, 3) + 240 * h(21, .11, 4)
            bin_ = (u * .5 + .5 + .02 * h(9, .07, 5)) * (len(nyt) - 1) * .86 + 12
            s_ = np.interp(bin_, np.arange(len(nyt)), nyt)
            hieno = .55 + .45 * np.interp((u * 260 + t * .9 + fa[6] * 30) % 400, np.arange(401), np.r_[self.kohina[::100][:400], self.kohina[0]]) ** 1.5
            juo = .62 + .38 * np.sin(u * 420 + 3 * h(17, .2, 7) + t * .7)
            sae = (.05 + np.clip(s_, 0, 1.3)) * hieno * juo * np.clip(1.25 - np.abs(u) ** 6, 0, 1)
            z0 = 1500 + 260 * h(4.4, .06, 1)
            kor = np.full(self.nu, 5200.0) + 900 * h(2.2, .04, 3)
            v = np.linspace(0, 1, self.nv)
            V = np.stack([np.repeat(x, self.nv), np.repeat(yy, self.nv) + np.tile(v, self.nu) * 900, (z0[:, None] + kor[:, None] * v[None]).ravel()], 1)
            ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
            ob.data.attributes["sae"].data.foreach_set("value", np.repeat(sae, self.nv).astype(np.float32))
            ob.data.update()

    def saada(self, **k):
        for n, x in k.items():
            self.m.node_tree.nodes[n].outputs[0].default_value = float(x)


def _elo(x, t, siemen, _taulu={}):
    """Pehmeä kohina 0..1, joka elää ajassa: sama hetki antaa aina saman kuvan, joten rinnakkaiset Blenderit sopivat yhteen."""
    T_ = _taulu.setdefault(siemen, np.random.default_rng(900 + siemen).random((256, 256), np.float32))
    i, j = np.floor(x).astype(np.int64), int(math.floor(t))
    a, b = (x - i).astype(np.float32), t - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    r = T_[j % 256] * (1 - b) + T_[(j + 1) % 256] * b
    return r[i % 256] * (1 - a) + r[(i + 1) % 256] * a


class Taivaanpalo:
    """Koko taivaan revontulet maailman valona: näkyvät joka suuntaan, peilaavat jäästä ja valaisevat lumen ilman omaa lamppua.
    Verhot ovat ohuita levyjä, joiden jalanjälki on kartalla (yksikkö 100 km, katsoja origossa, x oikealle, y eteen), ja jokainen katseen suunta summaa valon oikeasti ilman läpi. Siksi poimun reuna kirkastuu,
    säteet yhtyvät katsojan yllä koronaksi ja verho kapenee horisonttiin itsestään. Kartta on napakoordinaateissa (suunta, ln etäisyys): silloin korkeussumma on pelkkä juokseva summa eikä maksa mitään."""
    NA, NS, S0, S1 = 3072, 720, -3.2, 2.93
    KALLISTUS = (.05, -.20)                                                            # säteet kaatuvat magneettikentän mukaan
    # polku kartalla, voima, keskikohdan paikka polulla (iskun aalto lähtee siitä), poimujen koko, säteiden pituus
    VERHOT = [([(10, 7.5), (5.6, 4.9), (3.1, 3.6), (1.3, 2.9), (-.4, 2.7), (-1.7, 1.9), (-.8, .6), (.5, -.6), (.3, -2.4), (-1.6, -4.0), (-1.0, -6.2), (3.0, -10)], 1.0, .27, .50, 1.0),
              ([(-13, 5), (-7.5, 7), (-3.5, 5.4), (0, 6.6), (3.4, 8.4), (6.0, 6.8), (9.5, 6.4), (13, 3)], .70, .5, .50, .35),
              ([(12, -7), (7.0, -5.6), (3.6, -4.4), (.8, -4.9), (-3.0, -6.6), (-7.5, -5.6), (-13, -6)], .80, .5, .50, .6),
              ([(-10, 1.5), (-5.2, .6), (-3.4, -1.0), (-4.2, -3.0), (-8.0, -5.0)], .55, .4, .40, .8),
              ([(9.5, .5), (4.8, -.4), (3.2, -1.8), (4.0, -3.6), (8.0, -6.0)], .55, .4, .40, .8)]
    VIHREA, VIOLETTI, PUNA = np.array([(.035, .92, .44), (.17, .10, .95), (.75, .08, .38)], np.float32)

    def __init__(self, o, verhoja=5, teho=1.0, kajo=2.2, tahdet=1.0):
        import json
        from otos import ISOT
        self.S = np.load(D / "spektri.npy", mmap_mode="r")
        f = K.JUURI / "annotations" / "fraasi_kullervo1.json"
        self.kaaret = np.array(json.load(open(f, encoding="utf8"))["kaaret"], float)
        self.isot, self.verhot = ISOT, [(np.array(p, float), *q) for p, *q in self.VERHOT[:verhoja]]
        self.t, self.tehty = None, None
        self.im = bpy.data.images.new("Revontulikartta", self.NA, self.NS, float_buffer=True, alpha=False)
        self.im.colorspace_settings.name = "Non-Color"
        self.px = np.ones((self.NS, self.NA, 4), np.float32)
        self._solmut(teho, kajo, tahdet)

    def _solmut(self, teho, kajo, tahdet):
        w = bpy.context.scene.world
        s = S(w.node_tree)
        ul = next(n for n in w.node_tree.nodes if n.type == "OUTPUT_WORLD")
        vanha = ul.inputs[0].links[0].from_socket
        d = s.n("ShaderNodeTexCoord", ulos="Generated")
        k = s.n("ShaderNodeSeparateXYZ", {"Vector": d})
        z = s.m("MAXIMUM", k.outputs[2], .012)
        x, y = (s.m("SUBTRACT", s.m("DIVIDE", k.outputs[i], z), self.KALLISTUS[i]) for i in (0, 1))
        r = s.m("SQRT", s.m("ADD", s.m("MULTIPLY", x, x), s.m("MULTIPLY", y, y)))
        uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("ADD", s.m("DIVIDE", s.m("ARCTAN2", x, y), 2 * math.pi), .5), "Y": s.m("DIVIDE", s.m("SUBTRACT", s.m("LOGARITHM", r, math.e), self.S0), self.S1 - self.S0)})
        # suunta kiertää ympäri, etäisyys ei: y pidetään kartan sisällä, ettei zeniitti vuoda horisonttiin
        q = s.n("ShaderNodeSeparateXYZ", {"Vector": uv})
        uv = s.n("ShaderNodeCombineXYZ", {"X": q.outputs[0], "Y": s.m("MINIMUM", s.m("MAXIMUM", q.outputs[1], .001), .999)})
        c = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=self.im, extension="REPEAT", interpolation="Linear")
        self.kuvasolmu = c.node
        te, vi, vo = s.arvo("revontuli_teho", teho), s.arvo("revontuli_vihrea", 0), s.arvo("revontuli_viha", 0)
        lu = s.v("DOT_PRODUCT", c, (.35, .55, .35))
        c = s.vari(vi, c, s.v("SCALE", (.12, 1.0, .32), sk=lu))
        c = s.vari(vo, c, s.v("SCALE", s.vari(s.ala(k.outputs[2], .1, .6), (1.0, .20, .03), (.60, .02, .04)), sk=s.m("MULTIPLY", lu, 1.3)))
        c = s.v("SCALE", c, sk=s.m("MULTIPLY", te, s.ala(k.outputs[2], .015, .13)))
        c = s.v("SCALE", c, sk=s.m("DIVIDE", 1, s.m("ADD", 1, s.m("MULTIPLY", s.v("DOT_PRODUCT", c, (.35, .55, .35)), .80))))      # pehmeä yläraja: kirkkainkin poimu säilyttää värinsä
        # tähdet: harvat ja pienet; verhon alla ne hukkuvat valoon niin kuin oikeasti
        for sc, sa, vo_ in ((75, .030, 3.2), (170, .050, 1.1)):
            n = s.n("ShaderNodeTexVoronoi", {"Vector": d, "Scale": sc}, None, feature="F1")
            kir = s.m("POWER", s.n("ShaderNodeSeparateColor", {"Color": n.outputs["Color"]}, "Red"), 5)
            c = s.v("ADD", c, s.v("SCALE", (.80, .90, 1.0), sk=s.m("MULTIPLY", s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(n.outputs["Distance"], 0, sa)), s.ala(k.outputs[2], .06, .35)), s.m("MULTIPLY", kir, vo_ * tahdet))))
        # taivaanrannan usva hohtaa samaa vihreää
        c = s.v("ADD", c, s.v("SCALE", (.012, .26, .24), sk=s.m("MULTIPLY", s.m("MULTIPLY", s.m("SUBTRACT", te, s.m("MULTIPLY", s.m("MULTIPLY", te, te), .10)), .045), s.m("EXPONENT", s.m("MULTIPLY", s.m("MAXIMUM", k.outputs[2], 0), -7.0)))))
        lp = s.n("ShaderNodeLightPath")
        nak = s.m("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
        b = s.n("ShaderNodeBackground", {"Color": c, "Strength": s.m("ADD", nak, s.m("MULTIPLY", s.m("SUBTRACT", 1, nak), kajo))})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: vanha, 1: b}).outputs[0], ul.inputs[0])
        w.cycles.sampling_method, w.cycles.sample_map_resolution = "MANUAL", 256
        n = w.node_tree.nodes
        self.arvot = {a: n["revontuli_" + a].outputs[0] for a in ("teho", "vihrea", "viha")}

    # ---------- musiikki ----------

    def fraasi(self, t):
        """Jousen veto 0..1: nousee kaaren alusta huippuun ja laskee loppuun."""
        a, h, b, v = self.kaaret.T
        x = np.clip(np.where(t < h, (t - a) / np.maximum(h - a, .1), (b - t) / np.maximum(b - h, .1)), 0, 1)
        return float(np.max(x * x * (3 - 2 * x) * v))

    def _voima(self, L, L0, t):
        """Valo verhon kohdassa L: rauhallinen pohja, fraasi, soiva sävel ja iskun aalto, joka lähtee kohdasta L0 kumpaankin suuntaan."""
        i = int(np.clip(t * 30, 0, len(self.S) - 1))
        sa = np.asarray(self.S[max(0, i - 24):i + 1]).mean(0)                              # lähes sekunnin keskiarvo: sävel siirtää valoa, ei välky
        sa = np.convolve(sa, np.hanning(41) / np.hanning(41).sum(), "same")
        sa = np.interp(np.abs(((L * .055 + .15) % 2) - 1) * 215, np.arange(len(sa)), sa)
        g = .50 + .38 * self.fraasi(t) + .55 * np.clip(sa, 0, 1)
        d = np.abs(L - L0)
        for h, w in self.isot:
            if not -.1 < t - h < 5:
                continue
            a = t - h - d / 5.5 + .04
            g = g + 1.15 * w * np.where(a > 0, (1 - np.exp(-np.maximum(a, 0) / .05)) * np.exp(-np.maximum(a, 0) / .85), 0) * np.exp(-d / 9)
        return g

    # ---------- verhot ----------

    @staticmethod
    def _polku(p, u):
        """Catmull-Rom pisteiden läpi, u 0..1."""
        n = len(p) - 1
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        x = np.clip(u, 0, 1 - 1e-9) * n
        i = x.astype(int)
        f = (x - i)[:, None]
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

    def _verho(self, q, p, poimu, u, t):
        """Poimuileva jalanjälki: isot mutkat vaeltavat hitaasti, pienet laskokset kiertyvät niiden päällä."""
        X = self._polku(p, u)
        d = np.gradient(X, axis=0)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]
        ta = d / (np.hypot(*d.T)[:, None] + 1e-9)
        no = np.column_stack([-ta[:, 1], ta[:, 0]])
        n = lambda f, v, k: _elo(L * f + 40 + t * v, t * abs(v) * 1.3 + 9 * k, 10 * q + k) - .5
        vilkas = np.clip(2.6 * (n(.55, .03, 5) + .5) - .5, .25, 1.35)                                       # laskoksia ryppäinä, välissä sileää
        si = poimu * (2.4 * n(.42, .020, 0) + vilkas * (1.5 * n(1.3, -.045, 1) + .62 * n(3.4, .09, 2) + .16 * n(8.0, -.15, 6)))
        ta_ = poimu * vilkas * (1.7 * n(1.1, .035, 3) + 1.0 * n(3.0, -.07, 4) + .10 * n(8.0, .13, 7))
        return X + no * si[:, None] + ta * ta_[:, None], L

    def _kartta(self, t):
        """Verhojen jalanjäljet napakartalle: (matala vihreä, korkeat säteet)."""
        NA, NS = self.NA, self.NS
        da, ds = 2 * math.pi / NA, (self.S1 - self.S0) / NS
        F = np.zeros((2, NS * NA))
        for q, (p, voima, u0, poimu, pituus) in enumerate(self.verhot):
            # näytteet tasavälein kartan kuvapisteinä: ensin karkea polku, sitten tiheys sen mukaan
            u = np.linspace(0, 1, 3000)
            X, _ = self._verho(q, p, poimu, u, t)
            dl = np.hypot(*np.diff(X, axis=0).T)
            m = np.r_[0, np.cumsum(dl / np.maximum(np.hypot(*X[1:].T), .05) / da + 1e-4)]
            u = np.interp(np.arange(0, m[-1], .8), m, u)
            X, L = self._verho(q, p, poimu, u, t)
            dX = np.gradient(X, axis=0)
            pit = np.hypot(*dX.T)
            no = np.column_stack([-dX[:, 1], dX[:, 0]]) / (pit[:, None] + 1e-9)
            n = lambda f, v, k: _elo(L * f + 60 + t * v, t * .22 + 7 * k, 10 * q + k)
            laik = np.clip(2.5 * n(.33, .015, 5) * (.5 + n(.8, -.03, 6)) - .50, .03, None)                      # verho kirkastuu ja haipuu pitkin matkaansa
            elo = np.clip(2.2 * n(.7, .05, 7) - .55, 0, 1)                                                   # missä säteitä on ja missä verho on sileä
            sade = .45 * n(3.3, .10, 8) + .33 * n(9.0, -.16, 9) + .22 * n(23.0, .22, 4)
            sade = np.clip(.5 + (sade - .5) * 2.4, 0, 1.3) ** 1.4
            g = voima * laik * self._voima(L, L[-1] * u0, t) * np.minimum(1, 7 * np.minimum(u, 1 - u)) ** 1.5
            ma, ko = g * (1 - .62 * elo * (1 - sade)), pituus * g * (.24 + .30 * elo + 1.0 * elo * (sade - .3))
            le = .030 + .05 * (1 - elo)
            lahi = np.hypot(*X.T) < 1.6
            for v, k in ((~lahi, 13), (lahi, 31)):
                if not v.any():
                    continue
                c = ((np.arange(k)[None] + np.arange(len(L))[v][:, None] * .618034 % 1) / k - .5) * 4.6          # verhon paksuus: rivit limittäin, ettei synny raitoja
                w = np.exp(-.5 * c * c)
                w /= w.sum(1, keepdims=True)
                Y = X[v][:, None] + no[v][:, None] * (c * le[v][:, None])[..., None]
                r = np.hypot(Y[..., 0], Y[..., 1]) + 1e-6
                a = (np.arctan2(Y[..., 0], Y[..., 1]) / da + NA / 2 - .5).ravel()
                b = ((np.log(r) - self.S0) / ds - .5).ravel()
                ok = (b >= 0) & (b < NS - 1)
                pa = (pit[v][:, None] * w / np.maximum(r, .03) ** 2 / (da * ds)).ravel()[ok]
                a, b = a[ok], b[ok]
                ia, ib = np.floor(a).astype(np.int64), b.astype(np.int64)
                fa, fb = a - ia, b - ib
                x = [np.broadcast_to(z[v][:, None], (int(v.sum()), k)).ravel()[ok] * pa for z in (ma, ko)]
                for j, wj in ((0, 1 - fa), (1, fa)):
                    for l, wl in ((0, 1 - fb), (1, fb)):
                        al = int(ib.min() + l) * NA                                        # vain ne rivit, joilla verho kulkee
                        I = (ib + l) * NA + (ia + j) % NA - al
                        for h in (0, 1):
                            y = np.bincount(I, x[h] * wj * wl)
                            F[h, al:al + len(y)] += y
        F = F.reshape(2, NS, NA).astype(np.float32)
        F = .5 * F + .25 * (np.roll(F, 1, 2) + np.roll(F, -1, 2))
        F[:, 1:-1] = .5 * F[:, 1:-1] + .25 * (F[:, 2:] + F[:, :-2])
        z = int((math.log(.7) - self.S0) / ds)                                           # lähellä zeniittiä näytteet harvenevat ja verho on muutenkin leveä: pehmennys poistaa kudoksen
        for q in (9, 14, 21):
            F[:, :z] = (np.roll(F[:, :z], q, 2) + F[:, :z] + np.roll(F[:, :z], -q, 2) + np.roll(F[:, :z], q // 2, 2) + np.roll(F[:, :z], -(q // 2), 2)) / 5
        return F

    def kuva(self, t):
        """Taivaan kirkkaus kartalla (NS, NA, 3)."""
        ma, ko = self._kartta(t)
        NS, NA = self.NS, self.NA
        ds = (self.S1 - self.S0) / NS
        # korkeusprofiilit h^-a: juokseva summa ylhäältä alas; kahden erotus nousee vähitellen (väri vaihtuu korkeuden mukana, ei rajana)
        ra = lambda a: math.exp(-(a - 1) * ds)
        k = np.array([ra(6.0), ra(3.3), ra(2.6), ra(5.2), ra(1.9), ra(4.2)], np.float32)
        e, G = np.zeros((6, NA), np.float32), np.stack([ma, ko], 1)[:, [0, 1, 1, 1, 1, 1]]
        sav = np.array([1.0 * self.VIHREA, .26 * self.VIHREA, .60 * self.VIOLETTI, -.60 * self.VIOLETTI, .11 * self.PUNA, -.11 * self.PUNA], np.float32)
        ul = np.empty((NS, NA, 3), np.float32)
        s = self.S0 + (np.arange(NS) + .5) * ds
        ilma = ds * np.sqrt(1 + np.exp(2 * s)) * np.exp(-.055 * np.exp(s))                          # matka verhon läpi ja ilman himmennys horisontissa
        for j in range(NS - 1, -1, -1):
            e *= k[:, None]
            e += G[j]
            ul[j] = (e.T @ sav) * ilma[j]
        # hajahehku: sama valo pehmeänä verhojen ympärillä
        q = 16
        pi = ul.reshape(NS // q, q, NA // q, q, 3).mean((1, 3))
        for x, (n, le) in enumerate(((NS // q, 3.2), (NA // q, 5.0))):
            d = np.arange(n * q)[:, None] / q - np.arange(n)[None] - .5 + .5 / q
            if x:
                d = (d + n / 2) % n - n / 2
            w = np.exp(-.5 * (d / le) ** 2) + .25 * np.exp(-.5 * (d / (3 * le)) ** 2)
            w = (w / w.sum(1, keepdims=True)).astype(np.float32)
            pi = np.einsum("ab,b...->a...", w, pi, optimize=True) if x == 0 else np.einsum("cb,abk->ack", w, pi, optimize=True)
        return ul + .15 * pi

    # ---------- rajapinta ----------

    def _laske(self):
        if self.t is not None and self.tehty != self.t and self.arvot["teho"].default_value > 1e-4:
            self.px[..., :3] = self.kuva(self.t) * self.VALO
            # joka ruudulle uusi kuva: Cycles pitää sarjarenderissä saman nimisen kuvan muistissa, jolloin verhot jäivät paikalleen (tai kokonaan näkymättä)
            uusi_, vanha = bpy.data.images.new("Revontulikartta", self.NA, self.NS, float_buffer=True, alpha=False), self.im
            uusi_.colorspace_settings.name = "Non-Color"
            uusi_.pixels.foreach_set(self.px.ravel())
            uusi_.update()
            self.im = self.kuvasolmu.image = uusi_
            bpy.data.images.remove(vanha)
            self.tehty = self.t

    VALO = .30

    def paivita(self, t, i=0):
        self.t = float(t)
        self._laske()

    def saada(self, **k):
        for n, x in k.items():
            self.arvot[n].default_value = float(x)
        self._laske()
