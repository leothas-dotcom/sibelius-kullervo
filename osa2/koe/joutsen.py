"""Laulujoutsen (Cygnus cygnus) uimassa. Mitat luettu valokuvista (build/osa2/viitteet/joutsen/, lahteet.md): suora pysty kaula, joka levenee vesirajassa rinnaksi, korkea kiilapää, suora otsan ja nokan linja, matala pitkä runko.

    import joutsen as JO
    j = JO.Joutsen(o, lambda t: (-2 + .25 * t, 12.0, -math.pi / 2))          # rata(t) -> (x, y, suunta); 0 = +y, kasvaa vastapäivään, -pi/2 = +x
    p = JO.Joutsen(o, rata, nimi="Poikanen", koko=.88, kaari=.5, paa=1.06, poikanen=True)      # harmaanruskea, vaalean punertava nokka, lyhyempi ja paksumpi kaula

Origo on vesirajassa rungon keskellä. Paikallinen akselisto: y eteen, x oikea, z ylös. koko=1: pituus vedessä 1,19 m ja päälaki .71 m. rata.kurotus(t), jos on: kaula + = kurottaa eteen, - = säpsähtää taakse. Kaikki liike on avainruutuina luurangossa (Vector-passi toimii)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "elokuva"))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import liike as M  # noqa: E402
import paikat as Q  # noqa: E402
from solmut import uusi  # noqa: E402

# mitat siluetista viidestä valokuvasta (28.12.2026), osuuksina pituudesta vesirajassa: päälaki .52-.74, selkä .19-.24, kaula sivulta tyvessä .11-.16, keskellä .065-.10, pää ja nokka .27-.29; vartalo takaa .57 x päälaen korkeus
# Runko: y, puolileveys, yläreuna, alareuna (siipien alla, pyrstö näkyy)
_R = np.array([[-.735, .000, .066, .058], [-.715, .046, .076, .046], [-.650, .086, .098, .022], [-.550, .116, .118, -.012], [-.415, .158, .152, -.055], [-.240, .192, .196, -.090], [-.070, .202, .212, -.112],
               [.075, .192, .200, -.118], [.190, .160, .172, -.112], [.280, .124, .128, -.104], [.370, .090, .060, -.095], [.440, .052, .000, -.080], [.475, .000, -.040, -.055]])
# siipien ulkopinta: selän korkein kohta on rungon keskellä, kärjet jäävät koholle pyrstön päälle
_S = np.array([[-.640, .052, .104, .058], [-.580, .092, .122, .030], [-.470, .143, .152, -.010], [-.345, .178, .184, -.050], [-.225, .198, .213, -.080], [-.100, .205, .227, -.100], [.015, .200, .224, -.110], [.110, .184, .206, -.110], [.190, .160, .178, -.105], [.265, .126, .134, -.100]])
# kaula: y, z, säde eteen ja taakse, säde sivulle. Leveä tyvi nousee rinnasta kartiona, ja niska jatkuu päälaeksi ilman kaulusta
_KA = np.array([[.335, -.085, .095, .088], [.374, -.020, .112, .100], [.372, .050, .110, .097], [.354, .110, .100, .087], [.336, .166, .0880, .0760], [.3240, .215, .0770, .0660], [.3160, .265, .0685, .0585], [.3120, .330, .0615, .0525],
                [.3100, .398, .0580, .0490], [.309, .460, .0560, .0475], [.308, .520, .0555, .0475], [.311, .565, .0550, .0490], [.320, .605, .048, .047]])
# pään höyhenpeite ja nokka: y, puolileveys, ylä, ala
PAA = np.array([0, .300, .620])
_P = np.array([[.2580, .000, .600, .590], [.263, .024, .628, .560], [.273, .037, .647, .540], [.290, .0465, .6635, .531], [.314, .0530, .6780, .530], [.340, .0550, .6845, .535], [.362, .0535, .6830, .542], [.382, .0490, .674, .549],
               [.400, .0425, .660, .554], [.416, .0370, .644, .559], [.432, .0300, .628, .564], [.446, .000, .600, .585]])
_N = np.array([[.395, .0300, .6540, .5630], [.415, .0362, .6440, .5645], [.435, .0345, .6325, .5655], [.455, .0320, .6210, .5660], [.475, .0302, .6095, .5655], [.495, .0293, .5985, .5645], [.512, .0293, .5890, .5630], [.527, .0285, .5805, .5610],
               [.538, .0255, .5740, .5590], [.546, .0170, .5680, .5570], [.5505, .000, .5610, .5580]])
SILMA = np.array([.0445, .370, .634])
PAAN_KOKO = 1.16                                                                         # pää nokkineen suhteessa runkoon (nivelestä), valokuvien mukaan
_LUUT = [("Runko", .02, .13), ("Kaula1", .13, .25), ("Kaula2", .25, .36), ("Kaula3", .36, .46), ("Kaula4", .46, .555), ("Paa", .555, .68)]
KAULA0, KAULA1, LYHYT = .10, .53, 1.0                                                    # poikasen kaula: tällä välillä korkeudet puristuvat LYHYT-kertaisiksi


def _lyhenna(z, poikanen):
    """Kaulan korkeus poikaselle: pää ja runko säilyvät, vain kaula lyhenee."""
    return z - (1 - LYHYT) * (np.clip(z, KAULA0, KAULA1) - KAULA0) if poikanen else np.asarray(z, float)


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


def _kaula(paksu=1.0, n=80, m=36):
    u, q = np.linspace(0, 1, len(_KA)), np.linspace(0, 1, n)
    y, z, r, rx = (M.pchip(u, _KA[:, k], q) for k in range(4))
    dy, dz = np.gradient(y), np.gradient(z)
    l = np.hypot(dy, dz)
    k = 1 + (paksu - 1) * M.pehmea(z, .08, .25)
    r, rx = r * k, rx * k
    r[0] = r[-1] = rx[0] = rx[-1] = 0
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]
    e = r[:, None] * np.cos(a)
    return _ruudukko(np.stack([rx[:, None] * np.sin(a), y[:, None] + e * (dz / l)[:, None], z[:, None] - e * (dy / l)[:, None]], -1))


def _nokka(n=70, m=40):
    """Leveä ja litteä alta, harja päältä; tehdään erikseen, koska kehon sulatus pyöristäisi reunat."""
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    y = _N[0, 0] + (_N[-1, 0] - _N[0, 0]) * s
    w, yl, al = (M.pchip(_N[:, 0], _N[:, k], y)[:, None] for k in (1, 2, 3))
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]
    c, kz = np.cos(a), al + (yl - al) * .30
    return _ruudukko(np.stack([w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85, np.broadcast_to(y[:, None], (n, m)), kz + np.where(c > 0, (yl - kz) * np.abs(c), -(kz - al) * np.abs(c) ** .55)], -1))


def _yhdista(osat):
    n, V, F = 0, [], []
    for v, f in osat:
        V.append(v); F.append(f + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)


def _siipi(p, y0, y1, a0, a1, sulkia, liuska, n=120, m=60):
    """Siiven ulkopinta puolella p (+1 oikea): etureuna uppoaa hartiaan, taka- ja alareuna kääntyvät sisään niin, että varjo piirtää ne."""
    u, v = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    kaari = np.sqrt(np.clip(1 - (2 * ((v * sulkia) % 1) - 1) ** 2, 0, 1))                          # sulan pyöreä kärki
    loppu = y1 + (y0 - y1) * liuska * v ** 1.6 - .016 * kaari
    y = y0 + (loppu - y0) * u
    a = a0 + (a1 - a0) * v * (.72 + .28 * M.pehmea(u, 0, .30))
    P = _soikio(_S, y, a)
    d = 1e-3
    N = np.cross(_soikio(_S, y, a + d) - P, _soikio(_S, y + d, a) - P)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    h = .003 * (kaari - .6) * M.pehmea(u, .45, .9) * M.pehmea(v, 0, .2) - .012 * np.exp(-(a / .10) ** 2) * M.pehmea(u, .1, .5)      # selän keskellä siipien väliin jää matala ura
    P = P + N * (h - .034 * (1 - M.pehmea(1 - u, 0, .050)) - .022 * (1 - M.pehmea(1 - v, 0, .16)) - .020 * (1 - M.pehmea(v, 0, .04)) - .030 * (1 - M.pehmea(u, 0, .14)))[..., None]
    P[..., 0] *= p
    V, F = _ruudukko(P, False)
    return V, F[:, ::-1] if p > 0 else F


def _hoyhen(nimi, poikanen):
    """Höyhenet ja nokka samassa: värirajat lasketaan lepoasennosta, joten ne ovat terävät eivätkä liu'u."""
    m, s, ul = uusi(nimi)
    x = s.n("ShaderNodeSeparateXYZ", {0: s.attr("lepo")})
    X, Y, Z = s.m("ABSOLUTE", x.outputs[0]), x.outputs[1], x.outputs[2]
    kiila = s.m("SUBTRACT", 1, s.m("DIVIDE", s.m("ABSOLUTE", s.m("SUBTRACT", Z, .634)), .016), raja=True)               # paljas iho kiilana kohti silmää
    alku = s.m("SUBTRACT", s.m("ADD", .402, s.m("MULTIPLY", s.m("SUBTRACT", .637, Z), .33)), s.m("MULTIPLY", kiila, .016))
    nokka = s.m("MULTIPLY", s.ala(s.m("SUBTRACT", Y, alku), -.001, .001), s.m("GREATER_THAN", Z, .50))
    raja = s.m("ADD", .468, s.m("MULTIPLY", X, 0.45 if poikanen else .95))                                                # musta kärki: harja mustuu ennen kylkiä
    musta = s.m("MAXIMUM", s.ala(s.m("SUBTRACT", Y, raja), -.0015, .0015), s.ala(s.m("SUBTRACT", s.m("SUBTRACT", .5905, s.m("MULTIPLY", Y, .038)), Z), -.0008, .0008))      # ja alanokka on musta suupielestä asti
    juova = s.kohina(s.v("MULTIPLY", s.attr("lepo"), (1.0, .22, 1.0)), 34, 3, .6)                                                                              # sulkien suuntaiset juovat, jotta vedoilla on mihin tarttua
    if poikanen:
        runko = s.vari(s.ala(juova, .36, .64), (.375, .31, .26), (.455, .385, .33))
        kaula = s.vari(s.ala(Z, .12, .50), (.45, .38, .325), (.33, .265, .215))
        vari = s.vari(s.m("MULTIPLY", s.ala(Z, .08, .20), s.ala(Y, .235, .275)), runko, kaula)
        vari = s.vari(s.ala(Z, .565, .672), vari, (.175, .135, .105))                                                   # päälaki tummin
        r = s.v("DISTANCE", s.n("ShaderNodeCombineXYZ", {"X": 0.0, "Y": Y, "Z": Z}), (0, float(SILMA[1]), float(SILMA[2])))
        vari = s.vari(s.m("MULTIPLY", s.ala(r, .0118, .0138, 1, 0), s.m("GREATER_THAN", X, .02)), vari, (.44, .39, .335))      # ohut vaalea silmärengas
        paljas = s.vari(s.ala(Y, .40, .47), (.78, .56, .34), (.82, .47, .39))                                             # tyvi kellertävä, edempänä punertava
    else:
        vari = s.vari(s.ala(juova, .36, .64), (.755, .765, .775), (.83, .84, .845))
        vari = s.vari(s.ala(Z, .28, .64), vari, (.82, .815, .79))
        paljas = (.84, .49, .05)
    vari = s.vari(nokka, vari, s.vari(musta, paljas, (.018, .016, .017)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": vari, "Roughness": s.ala(nokka, 0, 1, .75, .38), "Specular IOR Level": .3})
    s.kiinni(ul.inputs[0], b)
    return m


def m_valkea():
    """Aikuisen aine."""
    return _hoyhen("Joutsen", False)


def m_untuva():
    """Syksyisen poikasen aine: harmaanruskea, päälaki tummempi, nokka vaalean punertava ja kärki musta."""
    return _hoyhen("Joutsenpoika", True)


def _lepo(ob, poikanen):
    """Lepoasento talteen aikuisen mitoissa (väri ja painot lukevat sitä); vasta sitten poikasen kaula lyhenee."""
    n = len(ob.data.vertices)
    c = np.empty(n * 3, np.float32)
    ob.data.vertices.foreach_get("co", c)
    ob.data.attributes.new("lepo", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", c)
    c = c.reshape(-1, 3)
    if poikanen:
        q = c.copy(); q[:, 2] = _lyhenna(c[:, 2], True)
        ob.data.vertices.foreach_set("co", q.ravel()); ob.data.update()
    return c


def _sulata(V, F, lisa, mat, vokseli=.0055, sile=9):
    """Runko, kaula ja pää yhdeksi sileäksi pinnaksi; lisa (nokka) liitetään samaan kappaleeseen terävänä."""
    ob = Q.verkko("joutsen_raaka", V, F, None)
    r = ob.modifiers.new("r", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", vokseli, True
    q = ob.modifiers.new("s", "SMOOTH"); q.factor, q.iterations = .5, sile
    g = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(g))
    bpy.data.objects.remove(ob)
    c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c)
    al, ko = np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", al); me.polygons.foreach_get("loop_total", ko)
    k = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", k)
    assert (ko == 4).all(), "vokselipinnan pitää olla nelikulmioita"
    uus = Q.verkko("joutsen_keho", *_yhdista([(c.reshape(-1, 3), k[al[:, None] + np.arange(4)]), lisa]), mat, silea=True)
    bpy.data.meshes.remove(me)
    return uus


S_KAARI = (.26, .06, -.12, -.20, .0)                                                       # lepokaula valokuvasta poikanen_sivulta: alaosa nojaa hieman taakse, yläosa on pysty. Ei S-kaarta: se on kyhmyjoutsenen ja flamingon merkki


class Joutsen:
    """rata(t) -> (x, y, suunta). katse(t) -> pään kierto radiaaneina (+ = joutsenen vasemmalle) tai (kierto, nyökkäys); ilman sitä pää kääntyy silloin tällöin itse. vesi = vedenpinnan z. osat = kappaleet, osat[0] on luuranko. poikanen = harmaa nokkoineen, kaula lyhyempi ja paksumpi."""
    def __init__(self, o, rata, nimi="Joutsen", koko=1.0, siemen=1, katse=None, vesi=0.0, kaari=0.0, paa=1.0, poikanen=False):
        self.o, self.nimi, sc = o, nimi, o.s
        self.poikanen = poikanen
        mat = bpy.data.materials.get("Joutsenpoika" if poikanen else "Joutsen") or (m_untuva() if poikanen else m_valkea())
        keho = _sulata(*_yhdista([_umpi(_R, 100, 64), _kaula(1.0), _umpi(_P, 80, 40)]), _nokka(), mat)
        siivet = Q.verkko("joutsen_siivet", *_yhdista([_siipi(p, .250, -.600, .05, 1.50, 5, .22) for p in (1, -1)]), mat, silea=True)      # yksi sileä siipi puolellaan; porrastettu peitinhöyhen näytti tikkaukselta
        ms = bpy.data.materials.get("Joutsensilma") or self._silma()
        silmat = []
        for p in (-1, 1):
            c, r = SILMA * [p, 1, 1], .0100
            a, b = np.linspace(0, np.pi, 13)[:, None], np.linspace(0, 2 * np.pi, 20, endpoint=False)[None]
            silmat.append(_ruudukko(c + r * np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a) * np.ones_like(b)], -1)))
        silmat = Q.verkko("joutsen_silmat", *_yhdista(silmat), ms, silea=True)
        luu = self._luuranko(nimi, sc, poikanen)
        self.osat = [luu, keho, siivet, silmat]
        for ob, lj in ((keho, None), (siivet, "Runko"), (silmat, "Paa")):
            self._painot(ob, lj, luu, poikanen)
            ob.name = f"{nimi}_{ob.name.split('_')[1].split('.')[0]}"
        luu.scale = (koko,) * 3
        self.kaari = kaari                                                                # 0..1: 0 = suora ja valpas, 1 = rento, hieman taakse nojaava
        luu.pose.bones["Paa"].scale = (paa * PAAN_KOKO,) * 3                                          # pää suhteessa runkoon: poikasella 1.0-1.1, ei enempää
        self._liike(o, luu, rata, siemen, katse, vesi)

    @staticmethod
    def _silma():
        m, s, ul = uusi("Joutsensilma")
        s.kiinni(ul.inputs[0], s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.012, .009, .008), "Roughness": .15}))
        return m

    @staticmethod
    def _luuranko(nimi, sc, poikanen):
        d = bpy.data.armatures.new(nimi)
        ob = bpy.data.objects.new(nimi, d)
        sc.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        ed = None
        for n, a, b in _LUUT:
            e = d.edit_bones.new(n)
            e.head, e.tail, e.roll = (0, .310, float(_lyhenna(a, poikanen))), (0, .310, float(_lyhenna(b, poikanen))), 0
            e.parent, ed = ed, e
        bpy.ops.object.mode_set(mode="OBJECT")
        return ob

    @staticmethod
    def _painot(ob, luu_nimi, luu, poikanen):
        c = _lepo(ob, poikanen)
        W = np.zeros((len(c), len(_LUUT)))
        if luu_nimi:
            W[:, [q[0] for q in _LUUT].index(luu_nimi)] = 1
        else:
            r = np.array([q[1] for q in _LUUT[1:]])                                              # nivelten korkeudet
            le = np.array([.10, .11, .10, .09, .05])
            K = np.stack([M.pehmea(c[:, 2], a - w / 2, a + w / 2) for a, w in zip(r, le)], 1)
            K *= M.pehmea(c[:, 1], .175, .240)[:, None] ** (c[:, 2:3] < .30)                      # selkä ei seuraa kaulaa
            K = np.maximum(K, (M.pehmea(c[:, 1], .355, .39) * (c[:, 2] > .50))[:, None])          # nokka ja posket kulkevat kokonaan pään mukana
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
        ku = np.array([getattr(rata, "kurotus", lambda q: 0.0)(q) for q in t], float)            # kurotus eteen (+) tai säpsähdys taakse (-); pää pysyy vaakasuorassa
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
            ny = self.kaari * {"Kaula1": S_KAARI[0], "Kaula2": S_KAARI[1], "Kaula3": S_KAARI[2], "Kaula4": S_KAARI[3], "Paa": S_KAARI[4]}[n] - noja * kn - (a[:, 1] if n == "Paa" else 0) - (nyok * .8 if n == "Kaula1" else 0) - ku * {"Kaula1": .30, "Kaula2": .24, "Kaula3": .10, "Kaula4": .0, "Paa": -.56}[n]
            kayra(f'pose.bones["{n}"].rotation_euler', np.stack([ny, a[:, 0] * kk, sivu * ks], 1))
        luu.animation_data.action = A
        if len(A.slots):
            luu.animation_data.action_slot = A.slots[0]
        self.rata_xyz, self.kierto = R, a
