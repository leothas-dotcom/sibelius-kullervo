"""Laulujoutsen uimassa: suora pysty kaula, kiilamainen pää, keltamusta nokka, siivet sileinä selällä.

    import joutsen as JO
    j = JO.Joutsen(o, lambda t: (-2 + .25 * t, 12.0, -math.pi / 2))          # rata(t) -> (x, y, suunta); 0 = +y, kasvaa vastapäivään, -pi/2 = +x

Origo on vesirajassa rungon keskellä. Paikallinen akselisto: y eteen, x oikea, z ylös. Kaikki liike on avainruutuina luurangossa (Vector-passi toimii)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "elokuva"))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import liike as M  # noqa: E402
import paikat as Q  # noqa: E402
from solmut import uusi  # noqa: E402

# runko: y, puolileveys, yläreuna, alareuna
_R = np.array([[-.640, .000, .092, .080], [-.610, .036, .104, .070], [-.520, .078, .138, .040], [-.400, .128, .188, -.010], [-.250, .176, .236, -.065], [-.050, .206, .262, -.100],
               [.150, .200, .246, -.110], [.280, .168, .205, -.100], [.380, .112, .150, -.070], [.435, .055, .090, -.020], [.455, .000, .040, .030]])
# kaula: y, z, säde
_KA = np.array([[.230, .030, .105], [.262, .110, .096], [.292, .190, .074], [.306, .270, .054], [.306, .360, .042], [.300, .460, .036], [.294, .550, .033], [.292, .620, .0325], [.302, .668, .031]])
# pää ja nokka: y pään keskeltä, puolileveys, ylä, ala
PAA = np.array([0, .300, .668])
_P = np.array([[-.047, .000, .004, .000], [-.040, .018, .022, -.018], [-.018, .031, .035, -.032], [.012, .0325, .038, -.033], [.042, .027, .030, -.029], [.066, .0205, .018, -.025], [.095, .0175, .005, -.0270],
               [.130, .0170, -.004, -.0290], [.158, .0165, -.009, -.0310], [.176, .0120, -.013, -.0310], [.184, .000, -.021, -.0230]])
SILMA = np.array([.0285, .028, .011])
_LUUT = [("Runko", .02, .15), ("Kaula1", .15, .29), ("Kaula2", .29, .42), ("Kaula3", .42, .54), ("Kaula4", .54, .640), ("Paa", .640, .72)]


def _soikio(T, y, a):
    """Poikkileikkaus kulmassa a (0 = ylhäällä) kohdassa y."""
    w, yl, al = (M.pchip(T[:, 0], T[:, k], np.clip(y, T[0, 0], T[-1, 0])) for k in (1, 2, 3))
    kz = al + (yl - al) * .46
    c = np.cos(a)
    return np.stack(np.broadcast_arrays(w * np.sin(a), y, kz + np.where(c > 0, yl - kz, kz - al) * c), -1)


def _ruudukko(V, kiinni=True):
    n, m = V.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if kiinni else m - 1), indexing="ij")
    k = (j + 1) % m
    return V.reshape(-1, 3), np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k], -1).reshape(-1, 4)


def _umpi(T, n=60, m=32):
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    y = T[0, 0] + (T[-1, 0] - T[0, 0]) * s
    return _ruudukko(_soikio(T, y[:, None], np.linspace(0, 2 * np.pi, m, endpoint=False)[None]))


def _kaula(n=60, m=28):
    u, q = np.linspace(0, 1, len(_KA)), np.linspace(0, 1, n)
    y, z, r = (M.pchip(u, _KA[:, k], q) for k in range(3))
    dy, dz = np.gradient(y), np.gradient(z)
    l = np.hypot(dy, dz)
    r = r.copy(); r[0] = r[-1] = 0
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]
    e = 1.08 * r[:, None] * np.cos(a)
    return _ruudukko(np.stack([.94 * r[:, None] * np.sin(a), y[:, None] + e * (dz / l)[:, None], z[:, None] - e * (dy / l)[:, None]], -1))


def _yhdista(osat):
    n, V, F = 0, [], []
    for v, f in osat:
        V.append(v); F.append(f + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)


def _siipi(p, y0, y1, a0, a1, nosto, sulkia, liuska, n=110, m=54):
    """Yksi höyhenkerros rungon pinnalla puolella p (+1 oikea): etureuna uppoaa runkoon, taka- ja alareuna ovat selvä porras."""
    u, v = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    k = v * sulkia
    kaari = np.sqrt(np.clip(1 - (2 * (k % 1) - 1) ** 2, 0, 1))                                    # sulan pyöreä kärki
    loppu = y1 + (y0 - y1) * liuska * (v * 1.0) ** 1.6 - .030 * kaari
    y = y0 + (loppu - y0) * u
    a = a0 + (a1 - a0) * v * (.72 + .28 * M.pehmea(u, 0, .30))
    P = _soikio(_R, y, a)
    d = 1e-3
    N = np.cross(_soikio(_R, y, a + d) - P, _soikio(_R, y + d, a) - P)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    h = nosto * M.pehmea(u, .0, .45) * (.55 + .45 * u) * (.3 + .7 * M.pehmea(v, 0, .4))                # selän päällä porras on matala
    h = h + .0045 * (kaari - .6) * M.pehmea(u, .35, .8) * M.pehmea(v, 0, .2)                                         # sulkien harjat takaosassa
    reuna = np.minimum(M.pehmea(1 - u, 0, .018), M.pehmea(1 - v, 0, .045)) * M.pehmea(v, -.02, .03) * M.pehmea(u, 0, .12)
    P = P + N * (-.012 + (h + .012) * reuna)[..., None]
    P[..., 0] *= p
    V, F = _ruudukko(P, False)
    return V, F[:, ::-1] if p > 0 else F


def m_valkea():
    """Valkea höyhen ja nokka samassa: värirajat lasketaan lepoasennosta, joten ne ovat terävät eivätkä liu'u."""
    m, s, ul = uusi("Joutsen")
    x = s.n("ShaderNodeSeparateXYZ", {0: s.attr("lepo")})
    X, Y, Z = s.m("ABSOLUTE", x.outputs[0]), s.m("SUBTRACT", x.outputs[1], PAA[1]), s.m("SUBTRACT", x.outputs[2], PAA[2])
    karki = s.m("SUBTRACT", 1, s.m("DIVIDE", s.m("ABSOLUTE", s.m("SUBTRACT", Z, .004)), .017), raja=True)       # keltainen kiila kohti silmää
    alku = s.m("SUBTRACT", .064, s.m("MULTIPLY", karki, .026))
    paassa = s.m("GREATER_THAN", Z, -.06)
    nokka = s.m("MULTIPLY", s.ala(s.m("SUBTRACT", Y, alku), -.001, .001), paassa)
    raja = s.m("ADD", .114, s.m("MULTIPLY", s.m("SUBTRACT", X, .008), 2.4))                      # keltainen jatkuu kylkeä pitkin eteen, harja mustuu aiemmin
    musta = s.ala(s.m("SUBTRACT", Y, raja), -.0015, .0015)
    lammin = s.ala(x.outputs[2], .30, .66)
    valkea = s.vari(lammin, (.86, .835, .775), (.84, .775, .65))
    vari = s.vari(nokka, valkea, s.vari(musta, (.90, .53, .035), (.018, .016, .017)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": vari, "Roughness": s.ala(nokka, 0, 1, .75, .38), "Specular IOR Level": .3})
    s.kiinni(ul.inputs[0], b)
    return m


def _lepo(ob):
    n = len(ob.data.vertices)
    c = np.empty(n * 3, np.float32)
    ob.data.vertices.foreach_get("co", c)
    ob.data.attributes.new("lepo", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", c)
    return c.reshape(-1, 3)


def _sulata(V, F, mat, vokseli=.0055, sile=7):
    """Runko, kaula ja pää yhdeksi sileäksi pinnaksi."""
    ob = Q.verkko("joutsen_raaka", V, F, None)
    r = ob.modifiers.new("r", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", vokseli, True
    q = ob.modifiers.new("s", "SMOOTH"); q.factor, q.iterations = .5, sile
    g = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(g))
    bpy.data.objects.remove(ob)
    me.materials.clear(); me.materials.append(mat)
    uus = bpy.data.objects.new("joutsen_keho", me)
    bpy.context.scene.collection.objects.link(uus)
    return uus


S_KAARI = (.62, .30, -.62, -.72, .42)                                                      # kaulan taitto taakse ja takaisin eteen, pää vaakaan


class Joutsen:
    """rata(t) -> (x, y, suunta). katse(t) -> pään kierto radiaaneina (+ = joutsenen vasemmalle) tai (kierto, nyökkäys); ilman sitä pää kääntyy silloin tällöin itse. vesi = vedenpinnan z. osat = kappaleet, osat[0] on luuranko."""
    def __init__(self, o, rata, nimi="Joutsen", koko=1.0, siemen=1, katse=None, vesi=0.0, kaari=0.0, paa=1.0):
        self.o, self.nimi, sc = o, nimi, o.s
        mat = bpy.data.materials.get("Joutsen") or m_valkea()
        keho = _sulata(*_yhdista([_umpi(_R, 90, 56), _kaula(), _umpi(_P + [PAA[1], 0, PAA[2], PAA[2]], 70, 32)]), mat)
        kerrokset = [_siipi(p, *k) for p in (1, -1) for k in (
            (.300, -.560, .05, 1.62, .020, 4, .30),                                              # siipi: pitkät sulat pyrstön yli
            (.290, -.250, .09, 1.40, .030, 5, .34),                                              # isot peitinhöyhenet
            (.280, -.020, .14, 1.15, .037, 5, .38))]                                             # hartia
        siivet = Q.verkko("joutsen_siivet", *_yhdista(kerrokset), mat, silea=True)
        ms = bpy.data.materials.get("Joutsensilma") or self._silma()
        silmat = []
        for p in (-1, 1):
            c, r = PAA + SILMA * [p, 1, 1], .0062
            a, b = np.linspace(0, np.pi, 13)[:, None], np.linspace(0, 2 * np.pi, 20, endpoint=False)[None]
            silmat.append(_ruudukko(c + r * np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a) * np.ones_like(b)], -1)))
        silmat = Q.verkko("joutsen_silmat", *_yhdista(silmat), ms, silea=True)
        luu = self._luuranko(nimi, sc)
        self.osat = [luu, keho, siivet, silmat]
        for ob, lj in ((keho, None), (siivet, "Runko"), (silmat, "Paa")):
            self._painot(ob, lj, luu)
            ob.name = f"{nimi}_{ob.name.split('_')[1].split('.')[0]}"
        luu.scale = (koko,) * 3
        self.kaari = kaari                                                                # kaulan S-kaari 0..1: 0 = suora ja valpas, 1 = lepokaula
        luu.pose.bones["Paa"].scale = (paa,) * 3                                          # poikasella on isompi pää vartaloon nähden
        self._liike(o, luu, rata, siemen, katse, vesi)

    @staticmethod
    def _silma():
        m, s, ul = uusi("Joutsensilma")
        s.kiinni(ul.inputs[0], s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.012, .009, .008), "Roughness": .15}))
        return m

    @staticmethod
    def _luuranko(nimi, sc):
        d = bpy.data.armatures.new(nimi)
        ob = bpy.data.objects.new(nimi, d)
        sc.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        ed = None
        for n, a, b in _LUUT:
            e = d.edit_bones.new(n)
            e.head, e.tail, e.roll = (0, .300, a), (0, .300, b), 0
            e.parent, ed = ed, e
        bpy.ops.object.mode_set(mode="OBJECT")
        return ob

    @staticmethod
    def _painot(ob, luu_nimi, luu):
        c = _lepo(ob)
        W = np.zeros((len(c), len(_LUUT)))
        if luu_nimi:
            W[:, [q[0] for q in _LUUT].index(luu_nimi)] = 1
        else:
            r = np.array([q[1] for q in _LUUT[1:]])                                              # nivelten korkeudet
            le = np.array([.10, .10, .10, .09, .035])
            K = np.stack([M.pehmea(c[:, 2], a - w / 2, a + w / 2) for a, w in zip(r, le)], 1)
            K *= M.pehmea(c[:, 1], .14, .27)[:, None] ** (c[:, 2:3] < .30)                       # selkä ei seuraa kaulaa
            K = np.concatenate([np.ones((len(c), 1)), K, np.zeros((len(c), 1))], 1)
            W = np.clip(K[:, :-1] - K[:, 1:], 0, 1)
        for j, (n, _, _) in enumerate(_LUUT):
            g = ob.vertex_groups.new(name=n)
            q = np.round(W[:, j], 2)
            for x in np.unique(q[q > 0]):
                g.add(np.flatnonzero(q == x).tolist(), float(x), "REPLACE")
        ob.parent = luu
        m = ob.modifiers.new("Luut", "ARMATURE")
        m.object = luu

    @staticmethod
    def _itse(t, siemen):
        """Rauhallinen katselu: pää kääntyy, viipyy ja palaa; saman siemenen katse on aina sama."""
        r = np.random.default_rng(siemen)
        x, h, s = np.zeros(len(t)), -r.uniform(0, 3.0), r.choice([-1, 1])
        h += 6 * math.floor(t[0] / 6)
        while h < t[-1]:
            k, v, u = r.uniform(.9, 1.3), r.uniform(1.0, 2.2), r.uniform(.22, .48) * s
            x += u * (M.pehmea(t, h, h + k) - M.pehmea(t, h + k + v, h + 2 * k + v + .3))
            h += 2 * k + v + r.uniform(1.2, 2.8)
            s = -s if r.random() < .6 else s
        return x

    def _liike(self, o, luu, rata, siemen, katse, vesi):
        t, f = o.t, np.random.default_rng(siemen + 50).uniform(0, 6.28, 6)
        R = np.array([rata(q)[:3] for q in t], float)
        R[:, 2] = np.unwrap(R[:, 2])
        kei = .0035 * np.sin(1.75 * t + f[0]) + .0018 * np.sin(2.9 * t + f[1])                   # laineella keinuminen
        nyok = .008 * np.sin(1.75 * t + f[0] + 1.2) + .004 * np.sin(1.1 * t + f[2])
        kall = .010 * np.sin(1.25 * t + f[3])
        if katse:
            a = np.array([(list(np.atleast_1d(katse(q))) + [0.0])[:2] for q in t], float)
        else:
            a = np.stack([self._itse(t, siemen), .035 * np.sin(.8 * t + f[4])], 1)
        noja = .022 * np.sin(1.75 * t + f[0] - .6) + .018 * np.sin(.63 * t + f[5])               # kaula elää polkaisujen mukana
        sivu = .020 * np.sin(.71 * t + f[2]) - .05 * a[:, 0]
        A = bpy.data.actions.new(self.nimi + "_liike")
        luu.rotation_mode = "XYZ"
        luu.animation_data_create()

        def kayra(polku, X):
            for i in range(X.shape[1]):
                q = A.fcurves.new(polku, index=i)
                q.keyframe_points.add(len(t))
                c = np.empty(2 * len(t))
                c[0::2], c[1::2] = o.ruudut, X[:, i]
                q.keyframe_points.foreach_set("co", c)
                q.keyframe_points.foreach_set("interpolation", np.full(len(t), 1))
                q.update()
        kayra("location", np.stack([R[:, 0], R[:, 1], vesi + kei], 1))
        kayra("rotation_euler", np.stack([nyok, kall, R[:, 2]], 1))
        # pystyluun akselit: X = oikea, Y = ylös (kierto), Z = taakse
        for n, kn, kk, ks, py in (("Kaula1", .45, .00, .4, .4), ("Kaula2", .35, .08, .3, .3), ("Kaula3", .20, .16, .2, .2), ("Kaula4", .0, .22, .1, .1), ("Paa", -.9, .54, -.7, -.8)):
            luu.pose.bones[n].rotation_mode = "XYZ"
            ny = self.kaari * {"Kaula1": S_KAARI[0], "Kaula2": S_KAARI[1], "Kaula3": S_KAARI[2], "Kaula4": S_KAARI[3], "Paa": S_KAARI[4]}[n] - noja * kn - (a[:, 1] if n == "Paa" else 0) - (nyok * .8 if n == "Kaula1" else 0)
            kayra(f'pose.bones["{n}"].rotation_euler', np.stack([ny, a[:, 0] * kk, sivu * ks], 1))
        luu.animation_data.action = A
        if len(A.slots):
            luu.animation_data.action_slot = A.slots[0]
        self.rata_xyz, self.kierto = R, a
