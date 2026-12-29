"""Tyylikokeen kesäranta: ikihonka kalliolla, järvi, oikea Punkaharju, kumpupilvet. Näyttämö: kamera -y:ssä, katsoo +y:hyn, veden pinta z = 0."""
import math
import pathlib
import sys

JUURI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(JUURI / "elokuva"))
import bpy
import numpy as np

import nayttamo as N
import paikat as Q
import ranta as RA
from solmut import S, uusi

MAA_Z = 1.55                                                                            # kallion laki veden pinnasta
HONKA = dict(x=-1.55, y=0.0, z=MAA_Z, r=.33)
KAMERA = ((.35, -6.3, MAA_Z + 1.72), (.10, 20.0, MAA_Z + 1.72 + 1.95), 24)                 # paikka, kohde, polttoväli; maalari lukee saman
AURINKO = (math.radians(-104), math.radians(23))                                        # matala ilta-aurinko oikealta: poika ei jää hongan varjoon
ID = dict(taivas=0, pilvi=2, harju=3, vesi=4, kallio=5, honka=6, neulaset=7, kanerva=13)


def aseta_id(ob, nimi):
    ob.pass_index = ID[nimi] if isinstance(nimi, str) else nimi
    return ob


def aine(nimi, vari, karheus=.9, suunta=False):
    """Mattapinta. vari = väri tai funktio (S, sijainti) -> väri. suunta: vie attribuutin "suunta" kuvaan vetojen ohjeeksi."""
    m, s, ul = uusi(nimi)
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    v = vari(s, P) if callable(vari) else vari
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karheus, "Specular IOR Level": .15})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    if suunta:
        a = m.node_tree.nodes.new("ShaderNodeOutputAOV"); a.aov_name = "suunta"
        s.t.links.new(s.attr("suunta"), a.inputs["Color"])
    return m


# ---------- honka ----------

def putki(P, sade, sivuja=14, kyhmy=.10, siemen=0):
    """Mutkikas putki: kärjet, tahot ja kulkusuunta joka kärjelle."""
    P = np.asarray(P, float); r = np.random.default_rng(siemen)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross(T, [0, 0, 1.0]) if abs(T[0, 2]) < .8 else np.cross(T, [0, 1.0, 0])
    A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A)
    a = np.linspace(0, 2 * np.pi, sivuja, endpoint=False)
    k = 1 + kyhmy * RA.kohina(np.arange(len(P))[:, None] * .45 + siemen, np.cos(a)[None] * 1.2 + np.sin(a)[None] * 2.1, 1.0, 2, siemen)
    R = np.broadcast_to(np.asarray(sade, float), (len(P),))[:, None] * k
    V = P[:, None] + R[..., None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])
    i = np.arange(len(P) - 1)[:, None] * sivuja + np.arange(sivuja); j = np.arange(len(P) - 1)[:, None] * sivuja + (np.arange(sivuja) + 1) % sivuja
    return V.reshape(-1, 3), np.stack([i, j, j + sivuja, i + sivuja], -1).reshape(-1, 4), np.repeat(T, sivuja, 0)


def kaareva(r, p, d, L, n=14, mutka=.5, nousu=.25):
    """Vääntyvä oksa: suunta vaeltaa, kärki kääntyy ylös."""
    out, d = [np.array(p, float)], np.array(d, float); w = r.normal(0, 1, 3)
    for k in range(n):
        w = .72 * w + .70 * r.normal(0, 1, 3)
        d = d + w * mutka * .30 + np.array([0, 0, nousu * (k / n) * .5]); d /= np.linalg.norm(d)
        out.append(out[-1] + d * L / n)
    return np.array(out)


def honka(o, siemen=11, korkeus=5.9):
    """Kalliopetäjä: paksu, kiertyvä runko, matala leveä latvus. Runko vaihtuu harmaasta kultaan ja oranssiin. Palauttaa kappaleet; latva keinuu muotoavaimilla."""
    r = np.random.default_rng(siemen); h = HONKA
    z = np.linspace(-.5, 1, 40); u = np.clip(z, 0, 1)
    runko = np.column_stack([h["x"] + .55 * u ** 1.4 * np.sin(u * 3.4) + .10 * np.sin(u * 9), h["y"] + .30 * np.sin(u * 2.3) * u, h["z"] + np.where(z < 0, z * .6, u * korkeus * .82)])
    sade = h["r"] * (1 - .66 * u ** .9) + .20 * np.exp(-u * korkeus / .30) * (z > -.2)
    V, F, D, n0 = [], [], [], 0
    def lisaa(q):
        nonlocal n0
        V.append(q[0]); F.append(q[1] + n0); D.append(q[2]); n0 += len(q[0])
    lisaa(putki(runko, sade, 30, .10, 3))
    for k in range(1, 5):                                                                 # juuret kallion yli, ei pojan jalkojen alle
        a = k * 1.05 + .3; e = np.array([math.cos(a), math.sin(a), -.10]); p = kaareva(r, [h["x"], h["y"], h["z"] + .16], e, r.uniform(.9, 1.7), 12, .35, -.1)
        p[:, 2] = np.minimum(p[:, 2], maa(p[:, 0], p[:, 1]) + .06 * np.linspace(1.4, -.4, len(p))); lisaa(putki(p, np.linspace(.15, .035, len(p)), 10, .15, k))
    kimput = []
    oksat = [(.40, 2.7, 1.9), (.46, .35, 2.5), (.55, 3.6, 2.2), (.60, -.5, 2.3), (.67, 2.3, 2.4), (.72, .9, 2.0), (.78, 4.2, 1.8), (.83, -.2, 1.9), (.88, 2.9, 1.7), (.93, 1.4, 1.4), (.99, .2, 1.1), (1.0, 2.5, 1.2)]
    for k, (uu, a, L) in enumerate(oksat):
        p = np.array([np.interp(uu, u, runko[:, c]) for c in range(3)]); d = np.array([math.cos(a), math.sin(a) * .8, r.uniform(.05, .45)])
        q = kaareva(r, p, d, L, 16, .62, .5); lisaa(putki(q, np.linspace(.115 * (1.25 - .5 * uu), .030, len(q)), 10, .16, 20 + k))
        kimput += [(q[-1], .95), (q[13], .85), (q[10], .60)]
        for j in range(4):
            i = int(r.integers(6, 15)); w = kaareva(r, q[i], q[i] - q[i - 1] + r.normal(0, .10, 3) + [0, 0, .05], r.uniform(.45, 1.0), 9, .7, .8); lisaa(putki(w, np.linspace(.040, .012, len(w)), 7, .1, 60 + 7 * k + j))
            kimput += [(w[-1], r.uniform(.60, .85)), (w[5], r.uniform(.45, .65))]
    for uu, a, L in ((.30, 3.3, .9), (.36, 2.7, .7)):                     # kuivat luunvalkoiset oksat
        p = np.array([np.interp(uu, u, runko[:, c]) for c in range(3)]); q = kaareva(r, p, [math.cos(a), -.35, .1], L, 12, 1.0, .2); lisaa(putki(q, np.linspace(.040, .007, len(q)), 7, .1, 90))
    def vari(s, P):
        zz = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z"); kk = s.kohina(s.v("MULTIPLY", P, (3.0, 3.0, .9)), 1.6, 3, .55)
        a = s.vari(s.ala(kk, .40, .62), (.115, .070, .060), (.30, .20, .150)); y = s.vari(s.ala(kk, .38, .62), (.36, .105, .030), (.72, .29, .085))
        return s.vari(s.ala(s.m("ADD", zz, s.m("MULTIPLY", s.m("SUBTRACT", kk, .5), 1.6)), h["z"] + 1.3, h["z"] + 3.2), a, y)
    ob = Q.verkko("honka", np.concatenate(V), np.concatenate(F), aine("Honka", vari, .9, True), dict(suunta=np.concatenate(D)), silea=True)
    # neulaset: litteitä tuuheita pilviä oksien päissä, jokainen kasa pieniä lohkareita
    ico_v, ico_f = pallo(2); V, F, D, n0 = [], [], [], 0
    for c, k in kimput:
        for j in range(int(7 + 8 * k)):
            p = c + np.clip(r.normal(0, 1, 3), -1.25, 1.25) * np.array([.27, .23, .075]) * k; s_ = np.array([.20, .19, .115]) * k * r.uniform(.6, 1.2)
            v = ico_v * (1 + .30 * RA.kohina(ico_v[:, 0] * 2.4 + j, ico_v[:, 1] * 2.4 + ico_v[:, 2] * 1.7, 1.0, 2, j)[:, None]) * s_ + p
            V.append(v); F.append(ico_f + n0); D.append(np.tile([0, 0, 1.0], (len(v), 1)) * .3 + ico_v); n0 += len(v)
    V = np.concatenate(V)
    def nvari(s, P):
        nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
        return s.vari(s.ala(s.m("ADD", nz, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 3.5, 3, .6), .5), 1.2)), -.5, .8), (.022, .058, .036), (.215, .285, .085))
    nb = Q.verkko("neulaset", V, np.concatenate(F), aine("Neulaset", nvari, .95, True), dict(suunta=np.concatenate(D)), silea=True)
    for q in (ob, nb):
        keinuta(o, q, h, korkeus)
    return aseta_id(ob, "honka"), aseta_id(nb, "neulaset")


def keinuta(o, ob, h, korkeus, jakso=3.0, maara=.075):
    """Tuuli hongassa: taipuma kasvaa korkeuden neliönä, jaksona kehtolaulun tahti."""
    n = len(ob.data.vertices); co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    w = np.clip((co[:, 2] - h["z"] - .8) / (korkeus - .8), 0, 1.2) ** 2
    ob.shape_key_add(name="Basis"); k = ob.shape_key_add(name="keinu"); c = co.copy(); c[:, 0] += w; c[:, 2] -= .10 * w * (co[:, 0] - h["x"])
    k.data.foreach_set("co", c.astype(np.float32).ravel()); k.slider_min, k.slider_max = -1, 1
    for i in range(0, len(o.ruudut), 3):
        t = o.t[i]; k.value = maara * (math.sin(2 * math.pi * (t - o.t0) / jakso) + .3 * math.sin(2 * math.pi * (t - o.t0) / 1.37 + 1)); k.keyframe_insert("value", frame=int(o.ruudut[i]))


def pallo(n):
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1.0); b.verts.ensure_lookup_table()
    v, f = np.array([q.co[:] for q in b.verts]), np.array([[q.index for q in t.verts] for t in b.faces]); b.free()
    return v, f


# ---------- maa ja kivet ----------

def maa(x, y):
    """Silokallio: laella tasainen, laskee pehmeinä portaina veteen."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    ranta = 4.6 + 1.5 * np.sin(x * .33 + 1.2) + .8 * np.sin(x * .81)
    k = np.clip((ranta - y) / 5.2, -1, 1)
    z = MAA_Z * np.where(k > 0, 1 - (1 - np.clip(k, 0, 1)) ** 2.2, k * .9)
    z = z + .16 * RA.kohina(x, y, 2.6, 3, 5) * np.clip(k * 2, 0, 1) + .05 * RA.kohina(x, y, .7, 2, 8) + .10 * np.clip((np.abs(x) - 4) / 4, 0, 2)
    d = np.hypot(x - HONKA["x"] - .5, y - HONKA["y"])
    return z + (MAA_Z - z) * np.exp(-(d / 1.5) ** 4)


def kallio(o):
    X, Y = np.meshgrid(np.arange(-16, 16.1, .09), np.arange(-9.5, 9.5, .09), indexing="ij"); Z = maa(X, Y); n, k = X.shape
    a = np.arange(n * k).reshape(n, k); F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    gx, gy = np.gradient(Z, .09); D = np.stack([np.ones_like(Z), .25 * np.sin(X * .6 + Y), gx], -1).reshape(-1, 3)
    def vari(s, P):
        k1, k2 = s.kohina(P, .55, 4, .6), s.kohina(s.v("ADD", P, (4, 9, 0)), 1.1, 4, .6)
        v = s.vari(s.ala(k1, .36, .64), (.33, .27, .27), (.62, .53, .43)); v = s.vari(s.m("MULTIPLY", s.ala(k2, .55, .66), .8), v, (.21, .22, .085))
        zz = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z"); return s.vari(s.ala(zz, .05, .22, .75, 0), v, (.10, .075, .07))
    ob = Q.verkko("kallio", np.stack([X, Y, Z], -1).reshape(-1, 3), F, aine("Kallio", vari, .85, True), dict(suunta=D), silea=True); aseta_id(ob, "kallio")
    r = np.random.default_rng(4); v0, f0 = pallo(3); V, F, D, n0 = [], [], [], 0
    for x, y, s_ in ((3.4, 3.7, .55), (3.7, 4.6, .45), (5.6, 2.6, .95), (-4.6, 3.4, .8), (-5.6, 1.2, .6), (1.5, 5.4, .30), (4.7, 5.6, .35), (-3.4, 5.0, .4), (6.9, 4.2, .5), (0.6, 5.9, .22)):
        k = r.uniform(.7, 1.3, 3) * [1.25, 1, .62]; v = v0 * (1 + .16 * RA.kohina(v0[:, 0] * 1.3 + x, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, int(x * 9) % 97)[:, None]) * k * s_ + [x, y, float(maa(x, y)) + .10 * s_]
        V.append(v); F.append(f0 + n0); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); n0 += len(v)
    kb = Q.verkko("kivet", np.concatenate(V), np.concatenate(F), aine("Kivi", lambda s, P: s.vari(s.ala(s.kohina(P, 1.4, 4, .6), .36, .64), (.24, .20, .23), (.58, .47, .39)), .8, True), dict(suunta=np.concatenate(D)), silea=True)
    aseta_id(kb, "kallio")
    # kanerva ja heinä: pystyjä tupsuja kallion koloissa
    V, F, C_, n0 = [], [], [], 0
    x, y = r.uniform(-9, 9, 9000), r.uniform(-6.5, 4.5, 9000)
    ok = (RA.kohina(x, y, 1.7, 3, 51) > .12) & (np.hypot(x - HONKA["x"] - .5, y) > .95) & (maa(x, y) > .35); x, y = x[ok], y[ok]
    for a, b in zip(x, y):
        z = float(maa(a, b)); lj = RA.kohina(np.array(a), np.array(b), 2.3, 2, 77) > .0
        for _ in range(5):
            h_, w = (r.uniform(.07, .17), .014) if lj else (r.uniform(.12, .30), .008); p = np.array([a, b, z - .02]) + [*r.normal(0, .07, 2), 0]; d = np.array([*r.normal(0, .28, 2), 1]) * h_; s_ = np.array([w, r.normal(0, w), 0])
            V += [p - s_, p + s_, p + d]; F.append((n0, n0 + 1, n0 + 2)); C_ += [float(lj)] * 3; n0 += 3
    m = aine("Kanerva", lambda s, P: s.vari(s.attr("laji", "Fac"), s.vari(s.ala(s.kohina(P, 1.2, 3), .4, .6), (.16, .20, .045), (.44, .36, .10)), s.vari(s.ala(s.kohina(P, 5, 3), .4, .6), (.17, .055, .10), (.43, .16, .27))), .95, True)
    kn = Q.verkko("kanerva", V, F, m, dict(laji=np.array(C_), suunta=np.tile([0, 0, 1.0], (len(V), 1)))); aseta_id(kn, "kanerva")
    return ob, kb, kn


# ---------- järvi, harju, taivas ----------

def vesi(o):
    m, s, ul = uusi("Jarvi")
    P, aika = s.n("ShaderNodeNewGeometry", ulos="Position"), s.arvo("aika")
    li = s.v("ADD", s.v("MULTIPLY", P, (.55, 1.0, 1)), s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", aika, .22), "Y": s.m("MULTIPLY", aika, -.10), "Z": s.m("MULTIPLY", aika, .25)}))
    cd = s.n("ShaderNodeCameraData", ulos="View Distance")
    aal = s.m("ADD", s.kohina(li, 1.5, 3, .5), s.m("MULTIPLY", s.kohina(li, .32, 2, .5), 2.0))
    nor = s.kuoppa(aal, s.ala(cd, 12, 300, .34, .10), .09)
    juova = s.ala(s.kohina(s.v("MULTIPLY", P, (.10, 1, 1)), .045, 3, .5), .42, .60)
    pohja = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(juova, (.020, .105, .300), (.075, .215, .430)), "Roughness": .18, "Specular IOR Level": .55, "IOR": 1.33, "Normal": nor})
    s.t.links.new(pohja.outputs[0], ul.inputs[0])
    v = [np.array(q, float) for q in ((-3000, 1, 0), (3000, 1, 0), (3000, 3200, 0), (-3000, 3200, 0))]
    ob = aseta_id(Q.verkko("jarvi", v, [(0, 1, 2, 3)], m), "vesi")
    o.joka(lambda t, i: setattr(m.node_tree.nodes["aika"].outputs[0], "default_value", t - o.t0 + 10))
    return ob


_harju = {}                                                                               # kart = maaston korkeus ja etäisyys rantaan, mallit = kaukomännyt: maisema.lisametsa jatkaa samaa metsää


def harju(o, paikka=(-560.0, -330.0), suunta=math.radians(46), korotus=3.2):
    """Punkaharjun oikea maasto lounaisrannalta katsottuna, metsä päällä. paikka ja suunta harjun omassa kartassa (harju_maa.py)."""
    d = np.load(JUURI / "build/elokuva/harju/pohja.npz"); ca, sa = math.cos(suunta), math.sin(suunta)
    def kart(x, y):
        hx, hy = paikka[0] + x * ca + y * sa, paikka[1] - x * sa + y * ca
        e, n = d["o"][0] + hx * d["ri"][0] + hy * d["su"][0], d["o"][1] + hx * d["ri"][1] + hy * d["su"][1]
        a, b = np.clip((e - d["kx"][0]) / 10, 0, d["kz"].shape[0] - 1.01), np.clip((n - d["ky"][0]) / 10, 0, d["kz"].shape[1] - 1.01); i, j = a.astype(int), b.astype(int); a, b = a - i, b - j
        f = lambda A: (A[i, j] * (1 - a) + A[i + 1, j] * a) * (1 - b) + (A[i, j + 1] * (1 - a) + A[i + 1, j + 1] * a) * b
        return f(d["kz"]) * korotus, f(d["ksd"])
    X, Y = np.meshgrid(np.arange(-2200, 2201, 14.0), np.arange(260, 3000, 14.0), indexing="ij"); h, sd = kart(X, Y); n, k = X.shape; _harju["kart"] = kart
    a = np.arange(n * k).reshape(n, k); F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4); ok = (sd.ravel()[F] > 0).any(1)
    def vari(s, P):
        cd = s.n("ShaderNodeCameraData", ulos="View Distance"); v = s.vari(s.ala(s.kohina(P, .035, 4, .6), .35, .65), (.018, .050, .046), (.070, .115, .055))
        return s.vari(s.ala(cd, 500, 2600, .10, .86), v, (.20, .34, .52))
    m = aine("Harju", vari, .95, True)
    ob = aseta_id(Q.verkko("harju", np.stack([X, Y, np.where(sd > 0, h * np.clip(sd / 25, 0, 1), -2)], -1).reshape(-1, 3), F[ok], m, dict(suunta=np.tile([0, 0, 1.0], (n * k, 1))), silea=True), "harju")
    r = np.random.default_rng(8); x, y = r.uniform(-1900, 1900, 110000), 260 + 2500 * r.random(110000) ** 1.3; h, sd = kart(x, y)
    ok = (sd > 4) & ((sd < 90) | (r.random(len(x)) < .7)) & (np.abs(x) < y * .85 + 60); x, y, h, sd = (q[ok] for q in (x, y, h, sd))
    v0, f0 = pallo(1); mallit = []
    for q in range(4):
        V, F, n0 = [], [], 0
        for j in range(5):
            u = j / 4; v = v0 * [.17 * (1.1 - .6 * abs(u - .35)), .17, .12] * r.uniform(.8, 1.2, 3) + [r.normal(0, .03), 0, .45 + .47 * u]; V.append(v); F.append(f0 + n0); n0 += len(v)
        V.append(np.array([[-.012, 0, 0], [.012, 0, 0], [0, 0, .7]])); F.append(np.array([[n0, n0 + 1, n0 + 2]])); V, F = np.concatenate(V), np.concatenate(F)
        mallit.append(aseta_id(Q.verkko(f"kaukomanty{q}", V, F, m, dict(suunta=np.tile([0, 0, 1.0], (len(V), 1)))), "harju"))
    _harju["mallit"] = mallit; mt = RA.instanssit("Kaukomannyt", np.column_stack([x, y, h * np.clip(sd / 25, 0, 1) - .5]), np.clip(r.normal(19, 3.5, len(x)), 11, 28), r.uniform(0, 6.28, len(x)), mallit, .03); aseta_id(mt, "harju")
    return ob


def pilvet(o):
    """Kumpupilvet kasoina palloja: valo ja varjo lasketaan auringon suunnasta omaan väriin, jotta pilvi on kermaa ja siniliilaa eikä harmaata."""
    r = np.random.default_rng(21); v0, f0 = pallo(3); V, F, n0 = [], [], 0; su = np.array([-math.sin(AURINKO[0]) * math.cos(AURINKO[1]), math.cos(AURINKO[0]) * math.cos(AURINKO[1]) * .6 - .5, math.sin(AURINKO[1]) + .45]); su /= np.linalg.norm(su)
    for cx, y, z0, L in ((1250, 4600, 330, 640), (2350, 5200, 420, 480), (240, 5400, 470, 420), (-1650, 5000, 400, 560), (-2700, 5600, 520, 420), (3300, 5000, 380, 360)):
        isot = [(np.array([cx + a * L, y + r.normal(0, .12 * L), z0 + b * L]), c * L) for a, b, c in ((-.62, .10, .20), (-.34, .20, .27), (-.05, .30, .33), (.22, .52, .29), (.05, .74, .22), (.42, .22, .27), (.70, .09, .19))]
        kaikki = list(isot)
        for c, R_ in isot:
            for j in range(16):
                d = r.normal(0, 1, 3); d[2] = abs(d[2]) * .9 + .05; d[1] = -abs(d[1]); d /= np.linalg.norm(d); q = R_ * r.uniform(.22, .46); kaikki.append((c + d * (R_ - .25 * q), q))
        for j, (p, s_) in enumerate(kaikki):
            v = v0 * (1 + .13 * RA.kohina(v0[:, 0] * 2 + j, v0[:, 1] * 2 + v0[:, 2] * 1.6, 1.0, 3, j)[:, None]) * s_ * [1.10, 1, .92] + p; v[:, 2] = np.maximum(v[:, 2], z0 - .02 * L + .05 * (v[:, 2] - z0))
            V.append(v); F.append(f0 + n0); n0 += len(v)
    m, s, ul = uusi("Pilvi"); nn = s.n("ShaderNodeNewGeometry", ulos="Normal"); P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.m("ADD", s.v("DOT_PRODUCT", nn, tuple(su)), s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .006, 4, .6), .5), .9)); zz = s.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z")
    v = s.vari(s.ala(k, -.55, .55), (.36, .42, .60), (1.0, .93, .80)); v = s.vari(s.ala(zz, 330, 720, .55, 0), v, (.50, .55, .70))
    s.t.links.new(s.n("ShaderNodeEmission", {"Color": v, "Strength": 1.0}).outputs[0], ul.inputs[0])
    ob = aseta_id(Q.verkko("pilvet", np.concatenate(V), np.concatenate(F), m, silea=True), "pilvi"); ob.visible_shadow = ob.visible_diffuse = False
    ob.keyframe_insert("location", frame=int(o.ruudut[0])); ob.location = (55, 0, 10); ob.keyframe_insert("location", frame=int(o.ruudut[-1]))
    return ob


def valo(o):
    w = bpy.data.worlds.new("Kesataivas"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); s = S(w.node_tree); ul = w.node_tree.nodes.new("ShaderNodeOutputWorld")
    z = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Generated")}, "Z")
    v = s.vari(s.ala(z, .0, .16), (.70, .78, .80), s.vari(s.ala(z, .08, .60), (.33, .55, .80), (.085, .255, .58)))
    s.t.links.new(s.n("ShaderNodeBackground", {"Color": v, "Strength": 1.0}).outputs[0], ul.inputs[0])
    a = N.valo(o.s, (0, 0, 40), (0, 0, 0), 1, 1, (1.0, .80, .55), "Aurinko"); a.data.type, a.data.energy, a.data.angle = "SUN", 4.2, math.radians(3)
    a.rotation_euler = (math.radians(-90) + AURINKO[1], 0, AURINKO[0])
    return a


def nayttamo(o):
    valo(o); honka(o); kallio(o); vesi(o); harju(o); pilvet(o)
    o.valotus = .0
    o.kamera(lambda t, i: (np.array(KAMERA[0]), np.array(KAMERA[1]), KAMERA[2]), None, keinu=0)
