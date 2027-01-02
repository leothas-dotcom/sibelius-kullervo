"""Bussipysäkki talviyössä (aalto 3): katos, huurteinen lasi muistoineen, pistenäyttö, katulamppu, itseajava bussi ja otsalamppu.
Koneisto, ei kohtauksia: hetket ja kirkkaudet annetaan funktioina ajasta. Huurteen kuva: .venv/Scripts/python.exe elokuva/pysakki.py (syntyy itsestään, jos se puuttuu)."""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
HUURRE = JUURI / "build" / "elokuva" / "pysakki" / "huurre.png"
LA, KO = 1.30, 1.95                                                                   # huurrekuvan koko lasilla, m


def huurrekuva(W=3072, siemen=7):
    """Jääkukat: sulkamaisia kiteitä, jotka kasvavat lasin reunoilta ja pysähtyvät toisiinsa. R = sulat, G = sulan runko pehmeänä, B = etäisyys reunasta."""
    import cv2
    H = int(W * KO / LA)
    r = np.random.default_rng(siemen)
    A, B = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    q = 6                                                                             # varauskartan tarkkuus, px
    V = np.zeros((H // q + 2, W // q + 2), np.int32)
    siemenet = []
    for k in range(460):
        s = r.integers(0, 4) if k < 300 else 9
        x, y, a = {0: (r.uniform(0, W), H - 1, -90), 1: (0, r.uniform(0, H), 0), 2: (W - 1, r.uniform(0, H), 180), 3: (r.uniform(0, W), 0, 90)}.get(int(s), (r.uniform(0, W), r.uniform(0, H), r.uniform(0, 360)))
        siemenet.append((x, y, math.radians(a + r.normal(0, 30)), (r.lognormal(0, .5) * .24 if s < 9 else r.lognormal(0, .5) * .16) * W / LA, k + 1))
    vapaa = lambda x, y, n: 0 <= x < W and 0 <= y < H and V[int(y) // q, int(x) // q] in (0, n)

    def haara(x, y, a, L, taso, n, kaarre):
        """Runko kaartuu ja haarautuu harvakseltaan; jokainen haara on itsekin pieni sulka. Välit, pituudet ja kulmat vaihtelevat, joten kuvio on jäätä eikä höyhen."""
        askel, s, edel, vali = (9.0, 7.0, 5.0, 4.0)[taso], 0.0, (x, y), r.uniform(6, 30)
        while s < L:
            u = s / L
            kaarre += r.normal(0, (.00012, .0002, .0003, .0004)[taso])
            a += kaarre * askel + r.normal(0, (.02, .035, .05, .06)[taso])
            x, y = x + askel * math.cos(a), y + askel * math.sin(a)
            if not vapaa(x, y, n):
                break
            c = int((235, 200, 165, 125)[taso] * (1 - .5 * u) * r.uniform(.6, 1))
            cv2.line(A, (int(edel[0] * 16), int(edel[1] * 16)), (int(x * 16), int(y * 16)), c, max(1, int((4, 3, 2, 1)[taso] * (1 - .6 * u))), cv2.LINE_AA, 4)
            if taso < 2:
                cv2.circle(B, (int(x), int(y)), int(3 + L * .05 * (1 - u)), 170, -1)
            V[int(y) // q, int(x) // q] = n
            edel = (x, y)
            vali -= askel
            if taso < 3 and vali < 0:
                l2 = L * (.50, .34, .30)[taso] * (1 - .75 * u) * r.uniform(.25, 1.15)
                if l2 > 6:
                    p = r.choice([-1, 1])
                    haara(x, y, a + p * math.radians(r.normal(52, 9)), l2, taso + 1, n, -p * r.uniform(.0, .0030))
                vali = (30, 15, 8)[taso] * r.uniform(.4, 1.5)
            s += askel
    for x, y, a, L, n in siemenet:
        if vapaa(x, y, n):
            haara(x, y, a, L, 0, n, r.normal(0, .0011))
    B = cv2.GaussianBlur(np.maximum(B, (V > 0).repeat(q, 0).repeat(q, 1)[:H, :W].astype(np.uint8) * 200), (0, 0), 11)
    Y, X = np.mgrid[0:H, 0:W]
    d = np.minimum.reduce([X, W - 1 - X, Y, H - 1 - Y]) * LA / W
    C = (255 * np.clip(d / .5, 0, 1)).astype(np.uint8)
    HUURRE.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(HUURRE), np.dstack([C, B, A]))


if __name__ == "__main__" and "bpy" not in sys.modules:
    huurrekuva()
    sys.exit()

import bpy  # noqa: E402

import alku as AL  # noqa: E402
import demo as DE  # noqa: E402
import hahmo as H  # noqa: E402
import huuru as HU  # noqa: E402
import liike as M  # noqa: E402
import metsa as ME  # noqa: E402
import nayttamo as N  # noqa: E402
import paikat as Q  # noqa: E402
import tuisku as TS  # noqa: E402
from otos import T  # noqa: E402
from solmut import uusi  # noqa: E402

S_ = M.pehmea
LAMMIN = (1.0, .60, .27)                                                              # noin 2700 K
MERI = (1.0, .42, .045)                                                               # meripihka
PAIKKA, SUUNTA = (5.25, 0.0, 0.0), -math.pi / 2                                       # katoksen paikka tie()-näyttämöllä; aukko tielle (-x)
ajassa = lambda f: f if callable(f) else (lambda t: f)


def _maail(paikka, suunta):
    """Paikallinen -> maailma: x tien suuntaan, -y tielle päin, z ylös."""
    c, s = math.cos(suunta), math.sin(suunta)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    return lambda p: np.asarray(p, float) @ R.T + np.asarray(paikka, float)


def _tyhja(nimi, paikka=(0, 0, 0), kulma=0.0, isa=None):
    ob = bpy.data.objects.new(nimi, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler, ob.parent = tuple(paikka), (0, 0, kulma), isa
    return ob


def _polku(o, ob, P, R=None, ruudut=None):
    """Paikka (ja kierto) avainruutuina, jotta liike-epäterävyys on oikea."""
    a = bpy.data.actions.new(ob.name)
    ob.animation_data_create()
    H.Ihminen._kayra(a, "location", o.ruudut if ruudut is None else ruudut, np.asarray(P, float))
    if R is not None:
        ob.rotation_mode = "XYZ"
        H.Ihminen._kayra(a, "rotation_euler", o.ruudut if ruudut is None else ruudut, np.asarray(R, float))
    ob.animation_data.action = a
    if len(a.slots):
        ob.animation_data.action_slot = a.slots[0]


def _spot(o, nimi, vari, aste, pehmeys=.5, sade=.04, isa=None):
    d = bpy.data.lights.new(nimi, "SPOT")
    d.color, d.spot_size, d.spot_blend, d.shadow_soft_size, d.energy = vari, math.radians(aste), pehmeys, sade, 0
    ob = bpy.data.objects.new(nimi, d)
    o.s.collection.objects.link(ob)
    ob.parent = isa
    return ob


def sorvi(nimi, prof, mat, n=48, silea=True):
    """Pyörähdyskappale y-akselin ympäri. prof: [(säde, y)]."""
    p, a = np.asarray(prof, float), np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.stack([p[:, None, 0] * np.cos(a), np.broadcast_to(p[:, None, 1], (len(p), n)), p[:, None, 0] * np.sin(a)], -1).reshape(-1, 3)
    i = np.arange(len(p) - 1)[:, None] * n + np.arange(n)
    j = np.arange(len(p) - 1)[:, None] * n + (np.arange(n) + 1) % n
    return Q.verkko(nimi, V, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4), mat, silea=silea)


# ---------- lumi esineiden päällä ja ilmassa ----------

def m_pehmealumi():
    """Uusi puhdas lumi katolla ja penkillä: pehmeä, vain hieno jyvä."""
    m, s, ul = uusi("Pehmea lumi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    nor = s.kuoppa(s.kohina(P, 9, 5, .6), .22, .03)
    nor = s.kuoppa(s.kohina(P, 120, 4, .7), .30, .004, nor)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.ala(s.kohina(P, 3, 4), .3, .7), (.80, .84, .91), (.90, .92, .95)), "Roughness": .65, "Specular IOR Level": .35, "Subsurface Weight": .35, "Subsurface Radius": (.05, .08, .13), "Subsurface Scale": .3, "Normal": nor})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def lumipatja(nimi, x0, x1, y0, y1, z, paks, mat, tark=.02, yli=.03, kinos=.35, siemen=0):
    """Lumipatja levyn päällä: reunat pyöristyvät ja pullistuvat hieman yli, toinen pää on kinostunut paksummaksi."""
    import ranta as RA
    nx, ny = max(6, int((x1 - x0) / tark)), max(6, int((y1 - y0) / tark))
    g = lambda n: np.sin(np.linspace(-1, 1, n) * np.pi / 2) * .35 + np.linspace(-1, 1, n) * .65          # tiheämpi reunoilla
    U, W = np.meshgrid(g(nx), g(ny), indexing="ij")
    lx, ly = (x1 - x0) / 2, (y1 - y0) / 2
    r = min(paks * 1.15, .8 * min(lx, ly))
    dx, dy = np.clip((np.abs(U) * lx - lx + r) / r, 0, 1), np.clip((np.abs(W) * ly - ly + r) / r, 0, 1)
    d = np.clip(np.hypot(dx, dy), 0, 1)
    h = np.sqrt(np.clip(1 - d ** 2.4, 0, 1)) ** 1.0
    X, Y = (x0 + x1) / 2 + U * lx, (y0 + y1) / 2 + W * ly
    paksu = paks * (1 + kinos * U + .18 * RA.kohina(X * 1.0 + siemen * 3.7, Y, .8, 3, 7) + .05 * RA.kohina(X + siemen, Y, .16, 2, 5))
    pul = 1 + yli / min(lx, ly) * np.sin(np.clip(h, 0, 1) * np.pi) * d                                    # kylki pullistuu reunan yli
    X, Y = (x0 + x1) / 2 + U * lx * pul, (y0 + y1) / 2 + W * ly * pul
    V = np.stack([X, Y, z + h * paksu], -1).reshape(-1, 3)
    a = np.arange(nx * ny).reshape(nx, ny)
    return Q.verkko(nimi, V, np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4), mat, silea=True)


def kinos(nimi, x0, x1, y0, lev, kork, pohja, mat, tark=.03, siemen=0):
    """Kinos seinän vieressä: korkein seinää vasten, laskee loivasti maahan, reuna ja päät epäsäännölliset. pohja(x, y) = maan pinta. (Tasapaksu patja näytti pysäkin takana lumiputkelta, 28.12.2026.)"""
    import ranta as RA
    u = lambda q: (lambda k: k * k * (3 - 2 * k))(np.clip(q, 0, 1))
    xs, ys = np.arange(x0 - .3, x1 + .3 + tark, tark), np.arange(y0, y0 + lev * 1.45 + tark, tark)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    ko = lambda k, n=2, j=0: RA.kohina(xs + 3.7 * siemen, 0 * xs + j, k, n, 7)
    paa = u((xs - x0 + .3) / (.55 + .2 * ko(.5, 1, 4))) * u((x1 + .3 - xs) / (.75 + .2 * ko(.5, 1, 9)))
    w = lev * (.92 + .30 * ko(.95) + .10 * ko(.22, 2, 3)) * (.35 + .65 * paa)
    q = np.clip((Y - y0) / w[:, None], 0, 1)
    h = (kork * (.90 + .28 * ko(1.2, 2, 6)) * paa)[:, None] * (1 - q) ** 1.5 * (1 + .55 * q)
    h = h + np.minimum(h, .02) * (.5 * RA.kohina(X + siemen, Y, .17, 2, 5) + .25 * RA.kohina(X, Y + siemen, .06, 1, 2))
    gx, gy = np.linspace(xs[0], xs[-1], 15), np.linspace(ys[0], ys[-1], 5)                             # maan pinta harvasta ruudukosta: tasainen piennar
    Z = np.array([[pohja(a_, b_) for b_ in gy] for a_ in gx])
    Z = np.array([np.interp(xs, gx, Z[:, j]) for j in range(5)]).T
    Z = np.array([np.interp(ys, gy, r) for r in Z])
    a = np.arange(X.size).reshape(X.shape)
    return Q.verkko(nimi, np.stack([X, Y, Z - .02 + h], -1).reshape(-1, 3), np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4), mat, silea=True)


class Lumisade(ME.Kiteet):
    """Rauhallinen lumisade: hiutale näkyy vain, kun lamppu, ajovalo tai otsalamppu osuu siihen (oma = aavistus kajoa pimeässä)."""
    def __init__(self, o, keski, ala, n=5000, koko=.0034, putoa=.75, tuuli=(-.18, .08), oma=.010, siemen=5):
        super().__init__(o, keski, ala, n=n, koko=koko, putoa=putoa, tuuli=tuuli, siemen=siemen)
        for q in self.obs[0].modifiers[0].node_group.nodes:
            if q.type == "SET_MATERIAL":
                t = q.inputs["Material"].default_value.node_tree
                next(x for x in t.nodes if x.type == "EMISSION").inputs[1].default_value = oma
                d, li = next(x for x in t.nodes if x.type == "BSDF_DIFFUSE"), next(x for x in t.nodes if x.type == "ADD_SHADER")
                tr, mx = t.nodes.new("ShaderNodeBsdfTranslucent"), t.nodes.new("ShaderNodeMixShader")                # valo kulkee hiutaleen läpi: ei mustia palloja valoa vasten
                tr.inputs[0].default_value = (.92, .94, .97, 1)
                t.links.new(d.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], li.inputs[1])

    def paivita(self, t, i):
        super().paivita(t, i)
        me, n = self.obs[0].data, len(self.k)
        P, k = np.empty(n * 3, np.float32), np.empty(n, np.float32)
        me.vertices.foreach_get("co", P); me.attributes["koko"].data.foreach_get("value", k)
        if getattr(self.o, "kam", None):
            k *= S_(np.linalg.norm(P.reshape(-1, 3) - np.asarray(self.o.kam.location), axis=1), .8, 3.2)          # aivan linssin edessä ei isoja palloja
            for f in getattr(self.o, "sateensuojat", []):                                                      # katoksessa ja bussin sisällä ei sada
                k[f(P.reshape(-1, 3), t)] = 0
            me.attributes["koko"].data.foreach_set("value", k.astype(np.float32)); me.update()


def lumisade(o, keski, ala, **k):
    return Lumisade(o, keski, ala, **k)


def _suojaa(o, f):
    """f(P (n, 3), t) -> tosi, kun piste on katon alla: siellä ei ole hiutaleita."""
    o.sateensuojat = [*getattr(o, "sateensuojat", []), f]


def yoilma(o, keski=(3, 4, 4.0), koko=(26, 60, 10), tiheys=.0045):
    """Aavistus pakkasusvaa, jossa keilat piirtyvät. Tasainen tiheys = nopea; kuu ja apuvalot eivät näy siinä."""
    m, s, ul = uusi("Yoilma")
    s.t.links.new(s.n("ShaderNodeVolumeScatter", {"Color": (.94, .96, 1.0), "Density": tiheys, "Anisotropy": .30}).outputs[0], ul.inputs["Volume"])
    ob = Q.laatikot("yoilma", [keski], [koko], m)
    ob.visible_shadow = False
    for q in o.s.objects:
        if q.type == "LIGHT" and not q.get("keila"):
            q.data.volume_factor = 0
    return ob


# ---------- huurrelasi ----------

class Huurrelasi:
    """Karkaistu lasi, jossa on jääkukkia ja huurretta. Paikallisesti x = leveys, z = korkeus, y = lasin normaali; origo lasin keskellä.
    sulat: [dict(keski=(x, z), sade=luku tai f(t), kuva=polku tai f(t), leveys=muiston leveys m, syvyys=m lasin takana, teho=kirkkaus, kohta=(u, v) kuvan kohta keskellä)]. Kuva on oikein päin kummaltakin puolelta."""
    def __init__(self, o, keski, koko, kulma=0.0, paksuus=.010, huurre=1.0, sulat=(), siemen=0, nimi="lasi", isa=None):
        if not HUURRE.exists():
            subprocess.run([str(JUURI / ".venv" / "Scripts" / "python.exe"), str(Path(__file__).resolve())], check=True)
        self.o, self.sulat, self.koko, self._nyt = o, [dict(q) for q in sulat], koko, {}
        self.m = self._aine(huurre, siemen, koko)
        self.ob = Q.laatikot(nimi, [(0, 0, 0)], [(koko[0], paksuus, koko[1])], self.m, viiste=.0012)
        self.ob.location, self.ob.rotation_euler, self.ob.parent = tuple(keski), (0, 0, kulma), isa
        o.joka(self.paivita)

    def _aine(self, huurre, siemen, koko):
        m, s, ul = uusi("Huurrelasi")
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        osa = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        x, y, z = (osa.outputs[i] for i in range(3))
        no = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeTexCoord", ulos="Normal")})
        sivu = s.m("GREATER_THAN", s.m("ABSOLUTE", no.outputs[1]), .5)                                    # lasin levypinta; muu on hiottu reuna
        peili = -1 if siemen % 2 else 1
        uv = s.n("ShaderNodeCombineXYZ", {"X": s.m("ADD", s.m("DIVIDE", x, koko[0] * peili), .5), "Y": s.m("ADD", s.m("DIVIDE", z, koko[1]), .5)})
        kuva = bpy.data.images.load(str(HUURRE), check_existing=True)
        kuva.colorspace_settings.name = "Non-Color"
        h = s.n("ShaderNodeSeparateColor", {"Color": s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", image=kuva, extension="EXTEND")})
        sulka, runko, reuna = h.outputs[0], h.outputs[1], h.outputs[2]                                    # OpenCV:n kanavat: R = sulat
        P2 = s.v("MULTIPLY", P, (1, 0, 1))
        jyva = s.kohina(P2, 260, 4, .75)
        iso = s.kohina(s.v("ADD", P2, (siemen * 3.1, 0, 0)), 2.6, 5, .6)
        # lasiin jää jokaisessa kohdassa sen verran huurretta kuin paikka sallii: reunat umpeen, keskellä ohuempi
        pohja = s.m("ADD", s.m("MULTIPLY", s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(s.m("ADD", reuna, s.m("MULTIPLY", s.m("SUBTRACT", iso, .5), .7)), .0, .42)), s.ala(iso, .30, .62, .45, 1.0)), .52), s.m("MULTIPLY", s.ala(iso, .34, .72), .26))
        ha = s.m("MULTIPLY", pohja, s.ala(jyva, .25, .62, .45, 1.0))
        kuk = s.m("MULTIPLY", s.m("ADD", s.m("MULTIPLY", sulka, 1.0), s.m("MULTIPLY", runko, .22)), s.ala(s.m("ADD", iso, s.m("MULTIPLY", s.m("SUBTRACT", 1, reuna), .45)), .34, .66, .25, 1.0))
        pakkanen = s.m("MULTIPLY", s.m("ADD", ha, kuk), huurre, raja=True)
        inc = s.n("ShaderNodeVectorTransform", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Incoming")}, vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")
        ii = s.n("ShaderNodeSeparateXYZ", {"Vector": inc})
        puoli = s.m("SIGN", ii.outputs[1])
        sy = s.m("MAXIMUM", s.m("ABSOLUTE", ii.outputs[1]), .15)
        muisto, vesi_h, peitto = None, None, None
        valk = s.v("SUBTRACT", s.n("ShaderNodeTexWhiteNoise", {"Vector": s.v("SCALE", P, sk=9173.0)}, "Color"), (.5, .5, .5))
        for j, q in enumerate(self.sulat):
            r = s.arvo(f"r{j}", .1)
            cx, cz = q["keski"]
            dx, dz = s.m("SUBTRACT", x, cx), s.m("SUBTRACT", z, cz)
            # hengityksen muoto: epäsäännöllinen, hieman leveämpi kuin korkea, alareuna valuu
            v2 = s.n("ShaderNodeCombineXYZ", {"X": s.m("DIVIDE", dx, 1.22), "Y": s.m("MULTIPLY", dz, s.m("ADD", 1.0, s.m("MULTIPLY", s.m("SIGN", dz), .10)))})
            d = s.v("LENGTH", v2)
            pa = s.v("ADD", P2, (j * 5.3 + 1.7, 0, j * 2.1))
            d = s.m("ADD", d, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(pa, 7.5, 4, .55), .5), .13))
            d = s.m("ADD", d, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(pa, 55, 4, .65), .5), .030))
            ero = s.m("SUBTRACT", d, r)                                                                   # < 0 sulana
            kasvu = s.m("ADD", ero, s.m("MULTIPLY", s.m("SUBTRACT", s.m("ADD", s.m("MULTIPLY", sulka, .8), s.m("MULTIPLY", runko, .35)), .32), s.arvo(f"kide{j}", .05)))   # kiteet kurottavat edellä sisään
            jaa = s.ala(kasvu, -.012, .016)
            # pisarat sulan reunalla
            vo = s.n("ShaderNodeTexVoronoi", {"Vector": s.v("ADD", P2, (j * 1.3, 0, 0)), "Scale": 125, "Randomness": 1.0})
            koe = s.n("ShaderNodeSeparateColor", {"Color": vo.outputs["Color"]})
            vy = s.m("MULTIPLY", s.ala(ero, -.060, -.012), s.m("SUBTRACT", 1, jaa))
            sade = s.m("MULTIPLY", s.m("SUBTRACT", koe.outputs[0], s.m("SUBTRACT", 1.08, s.m("MULTIPLY", vy, .95))), .85, raja=True)
            pis = s.m("SUBTRACT", 1, s.m("DIVIDE", vo.outputs["Distance"], s.m("MAXIMUM", s.m("MULTIPLY", sade, .62), .0001)), raja=True)
            kupu = s.m("SQRT", pis)
            # muisto näkyy lasin läpi: kuva on lasin takana, joten se liukuu kameran mukana; huurteen läpi se hajoaa
            sv = q.get("syvyys", .35)
            hajoaa = s.m("ADD", s.m("MULTIPLY", s.ala(ero, -.03, .05), .16), .0015)
            ux = s.m("SUBTRACT", dx, s.m("MULTIPLY", s.m("DIVIDE", ii.outputs[0], sy), sv))
            uz = s.m("SUBTRACT", dz, s.m("MULTIPLY", s.m("DIVIDE", ii.outputs[2], sy), sv))
            le = q.get("leveys", 1.0)
            ku, kv = q.get("kohta", (.5, .5))
            taitto = s.m("MULTIPLY", kupu, .12)
            uu = s.m("ADD", s.m("MULTIPLY", s.m("DIVIDE", ux, le), s.m("MULTIPLY", puoli, -1)), ku)
            I = self._kuva(q, float(o_t(self.o)))
            kuvasuhde = I.size[0] / max(1, I.size[1])
            vv = s.m("ADD", s.m("MULTIPLY", uz, kuvasuhde / le), s.m("ADD", kv, taitto))
            koord = s.v("ADD", s.n("ShaderNodeCombineXYZ", {"X": uu, "Y": vv}), s.v("SCALE", valk, sk=hajoaa))
            tx = s.n("ShaderNodeTexImage", {"Vector": koord}, image=I, extension="EXTEND")
            tx.name = f"kuva{j}"
            nak = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(ero, .0, .13)), s.ala(r, .005, .06))            # huurteen läpi kajastaa vähän matkaa reunan yli
            teho = s.m("MULTIPLY", nak, s.m("MULTIPLY", s.m("SUBTRACT", 1, s.m("MULTIPLY", jaa, .72)), s.arvo(f"teho{j}", 1.0)))
            e = s.v("SCALE", s.v("POWER", tx.outputs[0], (1.15,) * 3), sk=teho)
            muisto = e if muisto is None else s.v("ADD", muisto, e)
            ok = s.m("MULTIPLY", s.m("SUBTRACT", 1, jaa), s.ala(r, .005, .05))
            peitto = ok if peitto is None else s.m("MAXIMUM", peitto, ok)
            kk = s.m("MULTIPLY", kupu, ok)
            vesi_h = kk if vesi_h is None else s.m("MAXIMUM", vesi_h, kk)
            pakkanen = s.m("ADD", s.m("MULTIPLY", pakkanen, jaa), s.m("MULTIPLY", s.m("MULTIPLY", s.ala(ero, .035, -.004), s.ala(ero, -.02, .004)), s.m("MULTIPLY", s.ala(jyva, .3, .6), .30)), raja=True)      # vasta jäätynyt reuna on paksumpi
        pakkanen = s.m("MULTIPLY", pakkanen, s.m("MAXIMUM", sivu, .6))
        nor = s.kuoppa(s.m("ADD", s.m("MULTIPLY", sulka, .9), s.m("MULTIPLY", jyva, .55)), .55, .0035)
        kirkas = s.v("ADD", s.v("SCALE", s.n("ShaderNodeNewGeometry", ulos="Normal"), sk=1.0), (0, 0, 0))
        if vesi_h is not None:
            kirkas = s.kuoppa(vesi_h, .8, .004)
        fre = s.n("ShaderNodeFresnel", {"IOR": 1.5, "Normal": kirkas})
        lapi = s.n("ShaderNodeBsdfTransparent", {"Color": s.vari(sivu, (.30, .52, .46), (.965, .985, .975))})
        lasi = s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", fre, .9), 1: lapi, 2: s.n("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1), "Roughness": .02, "Normal": kirkas})})
        if muisto is not None:
            em = s.n("ShaderNodeEmission", {"Color": muisto, "Strength": 1.0})
            sis = s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", fre, .55), 1: em, 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .03, "Normal": kirkas})})
            lasi = s.n("ShaderNodeMixShader", {0: peitto, 1: lasi, 2: sis})
        jaa_ = s.n("ShaderNodeMixShader", {0: .55, 1: s.n("ShaderNodeBsdfPrincipled", {"Base Color": (.70, .82, .97), "Roughness": .38, "Specular IOR Level": .6, "Normal": nor}), 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.68, .82, 1.0), "Normal": nor})})
        if muisto is not None:
            jaa_ = s.n("ShaderNodeAddShader", {0: jaa_, 1: s.n("ShaderNodeEmission", {"Color": muisto, "Strength": 1.0})})
        ka = s.n("ShaderNodeMixShader", {0: pakkanen, 1: lasi, 2: jaa_})
        varjo = s.n("ShaderNodeBsdfTransparent", {"Color": s.vari(pakkanen, (.93, .95, .95), (.55, .58, .62))})          # valo kulkee lasin läpi, huurre himmentää
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.n("ShaderNodeLightPath", ulos="Is Shadow Ray"), 1: ka, 2: varjo}).outputs[0], ul.inputs[0])
        return m

    def _kuva(self, q, t):
        p = q["kuva"](t) if callable(q["kuva"]) else q["kuva"]
        p = Path(p)
        return bpy.data.images.load(str(p if p.is_absolute() else JUURI / p), check_existing=True)

    def paivita(self, t, i):
        for j, q in enumerate(self.sulat):
            r = float(ajassa(q["sade"])(t))
            DE._saada(self.m, f"r{j}", r)
            DE._saada(self.m, f"kide{j}", q.get("kide", .10))
            DE._saada(self.m, f"teho{j}", float(ajassa(q.get("teho", .9))(t)))
            if callable(q["kuva"]):
                I, n = self._kuva(q, t), self.m.node_tree.nodes[f"kuva{j}"]
                if n.image != I:
                    v, n.image = n.image, I
                    if v is not None and v.users == 0:
                        bpy.data.images.remove(v)


def o_t(o):
    return o.t0


# ---------- pistenäyttö ----------

_F = dict(zip("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖ-.: ", """3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E
7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 7D1212127D 3D4242423D 0808080808 0060600000 0036360000 0000000000""".split()))


def pisteet(teksti):
    """Teksti 5x7 pisteinä: taulukko (7, leveys), rivi 0 ylhäällä."""
    K = [[int(_F.get(c, _F[" "])[2 * i:2 * i + 2], 16) for i in range(5)] + [0] for c in teksti.upper()]
    k = np.array(K).ravel()[:-1]
    return (k[None] >> np.arange(7)[:, None]) & 1


class Pistetaulu:
    """Hehkuvat pisteet xz-tasossa, katsotaan suunnasta -y. sisalto(t) -> taulukko (rivit, sarakkeet) 0..1."""
    def __init__(self, o, rivit, sar, vali, sisalto, vari=MERI, teho=5.0, koko=.38, isa=None, paikka=(0, 0, 0), kulma=0.0):
        self.sis, self.k = sisalto, 10
        a = np.linspace(0, 2 * np.pi, self.k, endpoint=False)
        X, Z = np.meshgrid((np.arange(sar) - (sar - 1) / 2) * vali, ((rivit - 1) / 2 - np.arange(rivit)) * vali)
        c = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1)
        V = c[:, None] + koko * vali * np.stack([np.cos(a), 0 * a, np.sin(a)], 1)[None]
        m, s, ul = uusi("Piste")
        h = s.attr("hehku", "Fac")
        e = s.n("ShaderNodeEmission", {"Color": s.vari(s.ala(h, .3, 1.0), vari, tuple(min(1, x * 1.15 + .02) for x in vari)), "Strength": s.m("ADD", s.m("MULTIPLY", h, s.arvo("teho", teho)), .0)})
        s.t.links.new(s.n("ShaderNodeAddShader", {0: e, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.030, .024, .018)})}).outputs[0], ul.inputs[0])
        self.ob = Q.verkko("pisteet", V.reshape(-1, 3), np.arange(len(c) * self.k).reshape(-1, self.k), m, dict(hehku=np.zeros(len(c) * self.k)))
        self.ob.location, self.ob.rotation_euler, self.ob.parent, self.m = tuple(paikka), (0, 0, kulma), isa, m
        o.joka(self.paivita)

    def paivita(self, t, i):
        x = np.repeat(np.asarray(self.sis(t), np.float32).ravel(), self.k)
        self.ob.data.attributes["hehku"].data.foreach_set("value", x)
        self.ob.data.update(); self.ob.update_tag()


class Naytto:
    """Kaksipuolinen pistenäyttö. rivit(t) -> ("7 KOLI", "3 MIN"); piste(t) = vilkkuvan pisteen kirkkaus 0..1. x = leveys, katsotaan suunnista -y ja +y."""
    SAR, RIV = 39, 21

    def __init__(self, o, keski, kulma=0.0, rivit=("ÄIJÖLÄ", "3 MIN"), piste=0.0, teho=5.0, vali=.0118, valaisee=.5):
        self.rivit, self.piste = ajassa(rivit), ajassa(piste)
        L, K_ = (self.SAR + 5) * vali, (self.RIV + 5) * vali
        self.isa = _tyhja("naytto", keski, kulma)
        kuori, sis = N.aine("Nayton kuori", (.018, .020, .023), .42, .3), N.aine("Nayton pohja", (.004, .004, .005), .55)
        osat = [Q.laatikot("nayton_kuori", [(0, 0, K_ / 2 + .012), (0, 0, -K_ / 2 - .012), (L / 2 + .012, 0, 0), (-L / 2 - .012, 0, 0)], [(L + .048, .10, .024), (L + .048, .10, .024), (.024, .10, K_), (.024, .10, K_)], kuori, viiste=.004),
                Q.laatikot("nayton_pohja", [(0, 0, 0)], [(L, .070, K_)], sis)]
        for j, y in enumerate((-.0365, .0365)):
            Pistetaulu(o, self.RIV, self.SAR, vali, self.sisalto, teho=teho, isa=self.isa, paikka=(0, y, 0), kulma=math.pi * j)
        m, s, ul = uusi("Nayton lasi")
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", s.n("ShaderNodeFresnel", {"IOR": 1.45}), .30), 1: s.n("ShaderNodeBsdfTransparent"), 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .16})}).outputs[0], ul.inputs[0])
        osat += [Q.laatikot("nayton_lasi", [(0, -.044, 0), (0, .044, 0)], [(L, .003, K_)], m)]
        osat += [lumipatja("nayton_lumi", -L / 2 - .02, L / 2 + .02, -.05, .05, K_ / 2 + .024, .045, m_pehmealumi(), tark=.012, yli=.006, kinos=.2, siemen=4)]
        self.valot = []
        for y in (-.10, .10):
            v = N.valo(o.s, (0, y, 0), (0, y * 30, 0), 0, L * .8, MERI, "Nayton kajo")
            v.parent = self.isa
            self.valot.append(v)
        for q in osat:
            q.parent = self.isa
        self.koko = (L + .048, K_ + .048)
        o.joka(lambda t, i: [setattr(v.data, "energy", valaisee * (.6 + .4 * float(self.piste(t)))) for v in self.valot])

    def sisalto(self, t):
        A = np.zeros((self.RIV, self.SAR), np.float32)
        a, b = self.rivit(t)
        for r, x, oik in ((2, a, False), (12, b, True)):
            p = pisteet(x)[:, :self.SAR - 4]
            x0 = self.SAR - 2 - p.shape[1] if oik else 2
            A[r:r + 7, x0:x0 + p.shape[1]] = p
        A[17:19, 2:4] = float(self.piste(t))                                                               # vilkkuva piste vasemmassa alakulmassa
        return A


# ---------- pysäkki ----------

def _m_teras():
    m, s, ul = uusi("Katoksen teras")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    ku = s.m("MULTIPLY", s.ala(s.kohina(P, 14, 5, .65), .48, .74), s.ala(s.kohina(P, 170, 3, .7), .35, .65))                       # ohut kuura
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.m("MULTIPLY", ku, .55), (.030, .036, .042), (.60, .67, .76)), "Metallic": 0.0, "Roughness": s.ala(s.kohina(P, 30, 4), .3, .7, .32, .55), "Specular IOR Level": .5, "Normal": s.kuoppa(s.kohina(P, 200, 2), .08, .001)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


def _m_puu():
    m, s, ul = uusi("Penkin puu")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    sy = s.kohina(s.v("MULTIPLY", P, (3.0, 60, 60)), 1.0, 6, .6)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.ala(sy, .3, .7), (.085, .046, .022), (.23, .135, .066)), "Roughness": .55, "Normal": s.kuoppa(sy, .25, .002)})
    s.t.links.new(b.outputs[0], ul.inputs[0])
    return m


class Pysakki:
    """Katos, merkki, katulamppu, penkki, roskis ja näyttö. paikka = katoksen lattian keskipiste, suunta = kierto (0: aukko -y:hyn; tie on aukon puolella).
    Luettavaa: M(p) paikallinen -> maailma, merkin_paa, penkki (istumapaikka), istuin_z, lasit[nimi].ob, lamppu, lampun_paikka, naytto.
    sulat: {"taka0" | "taka1" | "taka2" | "vasen" | "oikea": [sulat]} (ks. Huurrelasi). lampun_teho(t) 0..1."""
    L, S, K_ = 3.6, 1.5, 2.40

    def __init__(self, o, paikka=PAIKKA, suunta=SUUNTA, sulat=None, huurre=.85, lampun_teho=1.0, rivit=("ÄIJÖLÄ", "3 MIN"), piste=0.0, lampun_valo=2600, katosvalo=9.0, lamppu=(-2.55, -1.05), merkki=(-4.1, -1.15), maa=None):
        self.o, self.M, self.paikka, self.suunta, sulat = o, _maail(paikka, suunta), np.asarray(paikka, float), suunta, sulat or {}
        self.isa = _tyhja("pysakki", paikka, suunta)
        self.maa_z = lambda x, y: 0.0 if maa is None else float(np.asarray(maa(*self.M((x, y, 0))[:2]), float))      # maan pinta: tie on pysäkillä 5 cm laatan nollakohdan alapuolella, ja lumikasat leijuivat (28.12.2026)
        te, be, pu, lu = _m_teras(), Q.m_yks("Betonilaatta", (.24, .25, .27), .85, kuoppa=.3), _m_puu(), m_pehmealumi()
        L, S, K_ = self.L, self.S, self.K_
        a, osat, z0 = .055, [], .10
        X = [-L / 2 + .06, -L / 6, L / 6, L / 2 - .06]
        yt, ye = S / 2 - .06, -S / 2 + .30
        osat += [Q.laatikot("laatta", [(0, 0, z0 / 2 - .04)], [(L + .5, S + .45, z0 + .08)], be, viiste=.012)]
        kk = K_ - .16
        P_ = [(x, yt, z0 + (kk - z0) / 2) for x in X] + [(x, ye, z0 + (kk - z0) / 2) for x in (X[0], X[-1])]
        osat += [Q.laatikot("pylvaat", P_, [(a, a, kk - z0)], te, viiste=.006)]
        osat += [Q.laatikot("palkit", [(0, yt, kk - .03), (0, yt, .26), (0, ye, kk - .03), (X[0], (yt + ye) / 2, kk - .03), (X[-1], (yt + ye) / 2, kk - .03), (X[0], (yt + ye) / 2, .26), (X[-1], (yt + ye) / 2, .26)],
                            [(L - .12, .04, .06), (L - .12, .035, .035), (L - .12, .04, .06), (.04, yt - ye, .06), (.04, yt - ye, .06), (.035, yt - ye, .035), (.035, yt - ye, .035)], te, viiste=.004)]
        osat += [Q.laatikot("katto", [(0, -.06, kk + .05)], [(L + .22, S + .26, .10)], te, viiste=.018)]
        osat += [Q.laatikot("alakatto", [(0, -.06, kk - .004)], [(L + .04, S + .10, .012)], N.aine("Alakatto", (.20, .21, .22), .7))]
        osat += [lumipatja("katon_lumi", -L / 2 - .10, L / 2 + .10, -S / 2 - .18, S / 2 + .06, kk + .10, .21, lu, siemen=1)]
        # katoksen oma himmeä valonauha: kasvot erottuvat katon varjossa
        self.m_nauha = Q.m_valo("Katosvalo_m", LAMMIN, 3.0)
        osat += [Q.laatikot("katosvalo", [(-.2, .02, kk - .016)], [(1.6, .035, .012)], self.m_nauha)]
        kv = self.katosvalo = N.valo(o.s, (-.2, .02, kk - .03), (-.2, .02, 0), katosvalo, 1.0, LAMMIN, "Katosvalo")
        kv.data.shape, kv.data.size, kv.data.size_y, kv.data.volume_factor, kv.parent = "RECTANGLE", 1.6, .06, 0, self.isa
        _suojaa(o, lambda P, t: (lambda q: (np.abs(q[:, 0]) < L / 2 + .12) & (np.abs(q[:, 1] + .06) < S / 2 + .14) & (q[:, 2] < K_ + .3))(self.paikallinen(P)))
        # lasit
        lk, lz = kk - .06 - .285, .285 + (kk - .06 - .285) / 2
        self.lasit = {}
        for j in range(3):
            w = X[j + 1] - X[j] - a - .012
            self.lasit[f"taka{j}"] = Huurrelasi(o, ((X[j] + X[j + 1]) / 2, yt, lz), (w, lk), 0, huurre=huurre, sulat=sulat.get(f"taka{j}", ()), siemen=j, nimi=f"lasi_taka{j}", isa=self.isa)
        for n_, x, s_ in (("vasen", X[0], 5), ("oikea", X[-1], 6)):
            self.lasit[n_] = Huurrelasi(o, (x, (yt + ye) / 2, lz), (yt - ye - a - .012, lk), math.pi / 2, huurre=huurre, sulat=sulat.get(n_, ()), siemen=s_, nimi=f"lasi_{n_}", isa=self.isa)
        # lunta lasien alareunalla ulkopuolella ja laatalla
        osat += [kinos("alalumi", -L / 2 + .02, L / 2 - .02, yt + .030, .78, .40, self.maa_z, lu, siemen=2)]
        osat += [lumipatja("laatan_lumi", -L / 2 - .2, L / 2 + .2, -S / 2 - .20, -S / 2 + .42, z0 - .006, .016, lu, yli=.0, kinos=.6, siemen=3)]
        # penkki: rimat, sivulle jätetty paikka roskikselle
        self.istuin_z = z0 + .46
        by, bx, bl = yt - .34, -.22, 2.1
        osat += [Q.laatikot("rimat", [(bx, by + d, self.istuin_z - .016) for d in (-.165, -.055, .055, .165)], [(bl, .092, .032)], pu, viiste=.006)]
        osat += [Q.laatikot("penkin_jalat", [(bx + d, by, (self.istuin_z - .032 + z0) / 2) for d in (-.85, 0, .85)] + [(bx + d, by, self.istuin_z - .045) for d in (-.85, 0, .85)], [(.04, .04, self.istuin_z - .032 - z0)] * 3 + [(.04, .40, .026)] * 3, te, viiste=.004)]
        self.penkki = self.M((bx, by, self.istuin_z))
        # roskis
        rx, ry = X[-1] - .30, yt - .28
        osat += [Q.laatikot("roskis", [(rx, ry, z0 + .43), (rx, ry, z0 + .80)], [(.30, .28, .62), (.33, .31, .035)], N.aine("Roskis", (.030, .055, .045), .5), viiste=.02),
                 Q.laatikot("roskiksen_aukko", [(rx, ry - .139, z0 + .66)], [(.20, .01, .075)], N.aine("Aukko", (.003, .003, .003), .9), viiste=.004),
                 Q.laatikot("roskiksen_jalka", [(rx, ry, z0 + .06)], [(.12, .12, .13)], te)]
        # aikataulu vasemman päädyn lasissa
        m, s, ul = uusi("Aikataulu")
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        o3 = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        riv = s.m("GREATER_THAN", s.m("FRACT", s.m("MULTIPLY", o3.outputs[2], 62)), .55)
        sana = s.m("GREATER_THAN", s.kohina(s.n("ShaderNodeCombineXYZ", {"X": s.m("MULTIPLY", o3.outputs[1], 85), "Y": s.m("FLOOR", s.m("MULTIPLY", o3.outputs[2], 62))}), 1.0, 1), .52)
        s.t.links.new(s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(s.m("MULTIPLY", s.m("MULTIPLY", riv, sana), .8), (.78, .79, .78), (.06, .07, .09)), "Roughness": .25}).outputs[0], ul.inputs[0])
        q = Q.laatikot("aikataulu", [(0, 0, 0)], [(.006, .30, .42)], m)
        q.location = (X[0] + .016, (yt + ye) / 2 + .05, 1.52)
        osat += [q, Q.laatikot("aikataulun_kehys", [(X[0] + .012, (yt + ye) / 2 + .05, 1.52)], [(.010, .335, .455)], te, viiste=.003)]
        # merkki ja lamppu
        osat += self._merkki(merkki, te, lu)
        osat += self._lamppu(lamppu, lampun_valo, ajassa(lampun_teho))
        for q in osat:
            q.parent = self.isa
        self.osat = osat
        self.naytto = Naytto(o, self.M((X[-1], ye - .36, kk - .20)), suunta + math.pi / 2, rivit, piste)
        t_ = Q.laatikot("nayton_varsi", [(X[-1], ye - .18, kk + .0), (X[-1], ye - .36, kk - .03)], [(.035, .50, .035), (.03, .03, .05)], te)
        t_.parent = self.isa

    def paikallinen(self, P):
        """Maailma -> paikallinen."""
        c, s = math.cos(self.suunta), math.sin(self.suunta)
        return (np.asarray(P, float) - self.paikka) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

    KILPI_K = (.80, .34)                                                                                       # kilven leveys ja korkeus, m (letterbox, 2,35:1)

    def _merkki(self, p, te, lu, lumi=True, puoli=-1):
        """Suomalainen linja-autopysäkin merkki E6 lippuna: kilpi on kiinni tolpan päässä toisesta reunastaan ja koko kilpi on tolpan yhdellä puolella (puoli: -1 = tielle päin, 1 = tiestä poispäin). Kuva katsoo tien suuntaan molempiin suuntiin (x-normaali). merkin_paa = tolpan pää, jolla pöllö istuu."""
        x, y = p
        W, K = Pysakki.KILPI_K
        kel, mus, tak = N.aine("Merkin keltainen", (.83, .47, .012), .35), N.aine("Merkin musta", (.012, .012, .013), .4), N.aine("Merkin tausta", (.42, .43, .44), .45, .3)
        si, Z, y0 = N.aine("Sinkki", (.36, .38, .40), .45, .8), 2.565 - K / 2, .105                              # y0 = kiinnityslevyn leveys tolpasta kilven reunaan
        yc = y + puoli * (y0 + W / 2)
        self.merkin_paa = self.M((x, y, 2.6))
        self.merkin_keski = self.M((x, yc, Z))
        ulos = [Q.putki("merkin_tolppa", [(x, y, -.2), (x, y, 1.2), (x, y, 2.59)], .030, si, 20), Q.putki("tolpan_hattu", [(x, y, 2.575), (x, y, 2.597), (x, y, 2.600)], [.034, .034, .001], N.aine("Hattu", (.02, .02, .022), .6), 20)]
        ulos += [Q.laatikot("merkki_pohja", [(x, y + puoli * (y0 + W) / 2, Z)], [(.010, y0 + W, K)], tak, viiste=.002)]      # yksi levy: kiinnityskaista tolpan kyljessä, loput kilven taustana
        zk = (Z - K * .30, Z + K * .30)
        ulos += [Q.laatikot("merkin_panta", [(x, y, z) for z in zk], [(.072, .072, .030)] * 2, si, viiste=.008), Q.laatikot("merkin_pultti", [(x, y + puoli * .070, z) for z in zk], [(.030, .018, .018)] * 2, si, viiste=.003)]
        for sg in (1, -1):
            P = lambda uv, d: [(x + sg * (.0055 + d), yc + sg * u, Z + v) for u, v in uv]                      # u = katsojasta oikealle, joten bussi on oikein päin kummaltakin puolelta
            mk = lambda uvs, mat, d: Q.verkko("merkki", [q for uv in uvs for q in P(uv, d)], np.arange(sum(map(len, uvs))).reshape(len(uvs), -1), mat)

            def levy(w, h, r, u=0.0, v=0.0):
                a_ = [(cu, cv, q) for cu, cv, q0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for q in np.linspace(q0, q0 + 1, 7) * np.pi / 2]
                return [(u + cu * (w / 2 - r) + r * math.cos(q), v + cv * (h / 2 - r) + r * math.sin(q)) for cu, cv, q in a_]
            pyora = lambda r: [[(c + r * math.cos(q), -.074 + r * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 28, endpoint=False)] for c in (-.172, .150)]
            ulos += [mk([levy(W, K, .030)], kel, 0), mk([levy(W - .028, K - .028, .026)], mus, .0012), mk([levy(W - .072, K - .072, .014)], kel, .0024),
                     mk([[(-.290, -.074), (.290, -.074), (.290, .096), (-.262, .096), (-.290, .000)]], mus, .0036),                         # bussin kylki, viisto keula vasemmalla
                     mk([[(-.272, .008), (-.196, .008), (-.182, .084), (-.250, .084)]] + [[(u, .022), (u + .100, .022), (u + .100, .084), (u, .084)] for u in (-.166, -.054, .058, .176)], kel, .0048),
                     mk(pyora(.050), kel, .0048), mk(pyora(.038), mus, .0060)]
        if not lumi:
            return ulos
        ya, yb = sorted((y + puoli * .045, y + puoli * (y0 + W + .004)))
        ulos += [lumipatja("merkin_lumi", x - .026, x + .026, ya, yb, Z + K / 2, .028, lu, tark=.010, yli=.004, kinos=.3, siemen=6)]
        ulos += [lumipatja("tolpan_kinos", x - .22, x + .22, y - .2, y + .2, self.maa_z(x, y) - .015, .095 - self.maa_z(x, y), lu, siemen=8)]
        return ulos

    def _lamppu(self, p, teho, k):
        o, (x, y) = self.o, p
        si, ku = N.aine("Lampputolppa", (.20, .21, .22), .5, .7), N.aine("Valaisimen kuori", (.05, .055, .06), .4, .4)
        a = np.linspace(0, math.pi / 2, 9)
        kaari = [(x, y - .55 + .55 * math.cos(q), 5.95 + .55 * math.sin(q)) for q in a]
        P = [(x, y, -.2), (x, y, .9), (x, y, .95), (x, y, 4), *kaari, (x, y - 1.25, 6.54)]
        ulos = [Q.putki("lampputolppa", P, np.r_[.075, .075, .058, .045, np.full(len(kaari), .036), .030], si, 20)]
        c = np.array([x, y - 1.50, 6.53])
        ulos += [Q.laatikot("valaisin", [c], [(.27, .62, .085)], ku, viiste=.035)]
        self.m_lamppu = Q.m_valo("Lampun_m", LAMMIN, 40)
        ulos += [Q.laatikot("lampun_lasi", [c - [0, 0, .044]], [(.20, .46, .012)], self.m_lamppu, viiste=.005)]
        ulos += [lumipatja("lampun_lumi", x - .14, x + .14, y - 1.80, y - 1.20, 6.565, .10, m_pehmealumi(), kinos=.2, siemen=9)]
        ulos += [lumipatja("lampun_kinos", x - .3, x + .3, y - .3, y + .3, self.maa_z(x, y) - .015, .165 - self.maa_z(x, y), m_pehmealumi(), siemen=10)]
        self.lampun_paikka = self.M(c - [0, 0, .06])
        v = self.lamppu = _spot(o, "Katulamppu", LAMMIN, 138, .85, .11)
        v["keila"] = 1
        v.location = self.lampun_paikka
        N.kohti(v, self.M(c + [-.55, .55, -6.5]))                                                         # keila hieman katokselle päin
        v.visible_glossy = False
        self.lampun_kirkkaus = k
        o.joka(lambda t, i: (setattr(v.data, "energy", teho * float(k(t))), DE._saada(self.m_lamppu, "teho", 40 * float(k(t)))))
        return ulos


class Merkki:
    """Pelkkä keltainen linja-autopysäkin kilpi tolpassaan (sama kuin katoksella): paikka = tolpan juuri; puoli = 1: penkereen länsireunalla kilpi osoittaa tielle päin ja erottuu taivasta vasten irti aurauskepistä. Kilpi katsoo tien suuntaan molempiin suuntiin."""
    def __init__(self, o, paikka, suunta=SUUNTA, lumi=False, puoli=1):
        paikka = np.asarray(paikka, float) - [0, 0, .15]                                                     # pientareella tolppa on lyhyempi: koko kilpi mahtuu kuvaan hänen päänsä yläpuolelle
        self.M, self.isa, self.maa_z = _maail(paikka, suunta), _tyhja("merkki", paikka, suunta), lambda x, y: 0.0
        self.osat = Pysakki._merkki(self, (0.0, 0.0), None, m_pehmealumi(), lumi, puoli)
        for q in self.osat:
            q.parent = self.isa


# ---------- bussi ----------

class Bussi:
    """Itseajava matalalattiabussi, 12 x 2,55 x 3,1 m. rata(t) -> (x, y, suunta) tai (x, y, z, suunta): keskipiste ja ajosuunta (0 = +x). Paikallisesti +x eteen.
    Säädöt: teho (ajovalot), sisa (sisävalo 0..1), poly (lumipöly), kaukaa(t) 0..1 (kaukovalot, ks. _kaukaa), keinu(t) (ajovalojen kirkkaus kaukaa), ovi(t) 0..1 = etuovi aukeaa: lehdet työntyvät ulos ja liukuvat sivuille, aukko on oikea. Attribuutit: isa, ajovalot, takavalot."""
    PIT, LEV, KORK = 12.0, 2.55, 3.05
    AKS = (3.35, -2.75)
    OVI_X = 4.55                                                                                         # etuoven keskikohta, oikea kylki (-y)

    def __init__(self, o, rata, teho=1500, sisa=1.0, poly=1.0, linja="7 ÄIJÖLÄ", maa=None, kaukaa=None, keinu=1.0, ovi=None):
        self.o = o
        f = lambda t: (lambda q: (q[0], q[1], 0.0, q[2]) if len(q) == 3 else tuple(q))(tuple(float(x) for x in rata(t)))
        self.rata = f
        X = np.array([f(t) for t in o.t])
        self.isa, R = _tyhja("bussi"), np.column_stack([0 * X[:, 3], 0 * X[:, 3], np.unwrap(X[:, 3])])
        if maa is not None:
            X[:, 2], R[:, 0], R[:, 1] = self._tielle(X, maa)
        _polku(o, self.isa, X[:, :3], R)
        self.osat = [self._kori(ovi is not None), *self._sisus(sisa), *self._pyorat(X)]
        if ovi is not None:
            self.osat += self._ovi(ajassa(ovi))
        self.osat.append(Q.laatikot("b_pohja", [(4.95, 0, .235), (.30, 0, .225), (-4.7, 0, .235)], [(1.75, 2.16, .17), (4.6, 2.20, .19), (2.1, 2.16, .17)], N.aine("Bussin pohja", (.012, .013, .015), .8), viiste=.03))      # alustan helma: ilman sitä bussi näytti leijuvan
        v = Pistetaulu(o, 9, 40, .026, lambda t: self._linja(linja if pisteet(linja).shape[1] <= 38 else linja.split(" ", 1)[1]), teho=6.0, paikka=(self._nokka(2.62) - .16, 0, 2.62), kulma=math.pi / 2, koko=.40)
        w = Pistetaulu(o, 9, 11 if len(linja.split()[0]) > 1 else 7, .030, lambda t: np.pad(pisteet(linja.split()[0]), 1), teho=5.0, paikka=(-5.985, 0, 2.30), kulma=-math.pi / 2, koko=.40)      # linjan numero perässä
        self.osat += [v.ob, w.ob]
        self.ajovalot, self.takavalot = [], []
        for y in (-.88, .88):
            s_ = _spot(o, "Ajovalo", (.90, .95, 1.0), 52, .75, .05, self.isa)
            s_["keila"] = 1
            s_.location = (6.12, y, .74)
            N.kohti(s_, (30, y * 1.6, -.75))
            s_.data.energy, s_.visible_glossy = teho, False
            self.ajovalot.append(s_)
            t_ = N.valo(o.s, (-6.12, y * 1.25, 1.35), (-12, y * 1.4, .4), 16, .5, (1.0, .035, .02), "Takavalo")
            t_.parent, t_["keila"], t_.visible_glossy = self.isa, 1, False
            self.takavalot.append(t_)
        if kaukaa is not None:
            self.osat += self._kaukaa(ajassa(kaukaa), ajassa(keinu))
        for q in self.osat:
            q.parent = self.isa

        def sisalla(P, t):
            x, y, z, a = f(t)
            d = P[:, :2] - [x, y]
            return (np.abs(d[:, 0] * math.cos(a) + d[:, 1] * math.sin(a)) < 6.4) & (np.abs(-d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)) < 1.36) & (P[:, 2] - z < 3.3)
        _suojaa(o, sisalla)
        if poly:
            self._poly(poly, maa)

    def _tielle(self, X, maa):
        """Bussi lepää neljällä renkaallaan: tie viettää sivulle, ja kori kallistuu sen mukana (28.12.2026: vaakasuorassa vasemmat renkaat olivat 3-4 cm ilmassa). Palauttaa (korkeus, kallistus, nokan nousu)."""
        c, s = np.cos(X[:, 3]), np.sin(X[:, 3])
        P = [(a, b) for a in self.AKS for b in (-1.09, 1.09)]
        Z = np.stack([np.asarray(maa(X[:, 0] + a * c - b * s, X[:, 1] + a * s + b * c), float) for a, b in P])
        z, p, r = np.linalg.lstsq(np.array([(1.0, a, b) for a, b in P]), Z, rcond=None)[0]
        sile = lambda q: M.gauss(q, 5) if len(q) > 16 else q
        return X[:, 2] + sile(z - X[:, 2]), np.arctan(sile(r)), -np.arctan(sile(p))

    def _kaukaa(self, k, keinu):
        """Kaukaa bussin tunnistaa valojen paikoista: oranssi kilpi leveänä ylhäällä, äärivalot katon kulmissa, ajovalot matalalla ja leveällä."""
        kilpi, aari, ajo = Q.m_valo("Kilven_tausta", (1.0, .27, .02), 0), Q.m_valo("Aarivalo", (1.0, .80, .52), 0), Q.m_valo("Kaukovalo", (.90, .95, 1.0), 0)
        self.o.joka(lambda t, i: [DE._saada(m, "teho", w * float(k(t)) * v) for m, w, v in ((kilpi, 3.0, 1), (aari, 9, 1), (ajo, 26, float(keinu(t))))])
        x = float(self._nokka(2.62))
        ulos = [Q.laatikot("b_kilpi", [(x - .20, 0, 2.62)], [(.02, 1.70, .27)], kilpi),
                Q.laatikot("b_aarivalot", [(float(self._nokka(2.86)) + .01, y, 2.88) for y in (-.86, .86)], [(.05, .15, .07)], aari),
                Q.laatikot("b_kaukovalot", [(6.0, y, .745) for y in (-.86, .86)], [(.06, .40, .13)], ajo)]
        for q in ulos:
            q.visible_diffuse = q.visible_shadow = False
        return ulos

    @staticmethod
    def _nokka(z):
        """Keulan x korkeudella z: tuulilasi kallistuu taakse, puskuri kaartuu alta."""
        z = np.asarray(z, float)
        return 6.0 - .34 * np.clip((z - .85) / 2.2, 0, 1) ** 1.5 - .10 * np.clip((.55 - z) / .3, 0, 1) ** 2

    @staticmethod
    def _linja(x):
        A, p = np.zeros((9, 40), np.float32), pisteet(x)[:, :38]
        k = (40 - p.shape[1]) // 2
        A[1:8, k:k + p.shape[1]] = p
        return A

    def _ovi(self, f):
        """Etuoven kaksi lehteä: ensin ulos kyljestä, sitten kumpikin omalle puolelleen. Kiinni ollessa ovi on kyljen pinnassa (_m_kori)."""
        ke, la = N.aine("Oven kehys", (.012, .013, .015), .35), uusi("Oven lasi")
        m, s, ul = la
        s.t.links.new(s.n("ShaderNodeMixShader", {0: s.m("MULTIPLY", s.n("ShaderNodeFresnel", {"IOR": 1.45}), .8), 1: s.n("ShaderNodeBsdfTransparent", {"Color": (.44, .47, .48)}), 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .04})}).outputs[0], ul.inputs[0])
        ulos, L, z0, z1, kor = [], .60, .40, 2.44, self.isa
        for sg in (-1, 1):
            c = (z0 + z1) / 2
            leh = _tyhja("b_ovi", isa=kor)
            for q in (Q.laatikot("b_ovi_kehys", [(-L / 2 + .025, 0, c), (L / 2 - .025, 0, c), (0, 0, z0 + .05), (0, 0, z1 - .035)], [(.05, .035, z1 - z0), (.05, .035, z1 - z0), (L, .035, .10), (L, .035, .07)], ke, viiste=.006),
                      Q.laatikot("b_ovi_lasi", [(0, 0, c)], [(L - .08, .008, z1 - z0 - .14)], m),
                      Q.putki("b_ovi_kahva", [(-sg * (L / 2 - .07), .05, 1.0), (-sg * (L / 2 - .07), .05, 1.2), (-sg * (L / 2 - .07), .05, 1.45)], .013, N.aine("Tanko", (.80, .42, .03), .35), 10)):
                q.parent = leh
                ulos.append(q)

            def p(t, i, leh=leh, sg=sg):
                x = float(f(t))
                leh.location = (self.OVI_X + sg * (L / 2 + (L + .02) * float(S_(x, .22, 1.0))), -1.262 - .085 * float(S_(x, 0, .30)), 0)
                for q in leh.children:
                    q.hide_render = x < .004
            self.o.joka(p)
        self.o.joka(lambda t, i: DE._saada(self.m_kori, "ovi", 1.0 if float(f(t)) >= .004 else 0.0))
        return ulos

    def _kori(self, ovi=False):
        r0 = .30                                                                                         # katon pyöristys
        Z = np.r_[np.linspace(.27, self.KORK - r0, 60), self.KORK - r0 + r0 * np.sin(np.linspace(0, np.pi / 2, 12))[1:]]
        sis = np.r_[np.zeros(60), r0 * (1 - np.cos(np.linspace(0, np.pi / 2, 12)))[1:]]                    # paljonko ulkoreuna vetäytyy katolla
        R_ = []
        for z, d in zip(Z, sis):
            w = 1.275 - .055 * np.clip((z - .9) / 1.9, 0, 1) ** 1.5 - .02 * np.clip((.6 - z) / .33, 0, 1) - d
            xe, xt = self._nokka(z) - d, -6.0 + .05 * np.clip((z - 1.2) / 1.8, 0, 1) + d
            re, rt = max(.46 - d, .10), max(.20 - d * .4, .06)
            k = np.linspace(0, np.pi / 2, 14)
            ov = np.column_stack([xe - re + re * np.sin(k), -(w - re) - re * np.cos(k)])                    # oikea etukulma
            ta = np.column_stack([xt + rt - rt * np.sin(k), (w - rt) + rt * np.cos(k)])                      # vasen takakulma
            suo = lambda a, b, n: np.linspace(a, b, n + 2)[1:-1]
            R_.append(np.vstack([ov, suo(ov[-1], ov[-1] * [1, -1], 12), ov[::-1] * [1, -1], suo(ov[0] * [1, -1], ta[0], 40), ta, suo(ta[-1], ta[-1] * [1, -1], 12), ta[::-1] * [1, -1], suo(ta[0] * [1, -1], ov[0], 40)]))
        n = len(R_[0])
        R_.append(np.column_stack([R_[-1][:, 0], 0 * R_[-1][:, 1]]))                                       # katto umpeen
        Z = np.r_[Z, self.KORK + .015]
        V = np.concatenate([np.column_stack([q, np.full(n, z)]) for q, z in zip(R_, Z)])
        i = np.arange(len(Z) - 1)[:, None] * n + np.arange(n)
        j = np.arange(len(Z) - 1)[:, None] * n + (np.arange(n) + 1) % n
        return Q.verkko("bussin_kori", V, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4), self._m_kori(ovi), silea=True)

    def _m_kori(self, ovi=False):
        m, s, ul = uusi("Bussin kori")
        P = s.n("ShaderNodeTexCoord", ulos="Object")
        o3 = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
        x, y, z = (o3.outputs[i] for i in range(3))
        ay = s.m("ABSOLUTE", y)
        J_, TAI = (lambda *a: _ketju(s, "MULTIPLY", a)), (lambda *a: _ketju(s, "MAXIMUM", a))
        vali = lambda v, a, b, e=.004: J_(s.ala(v, a - e, a + e), s.ala(v, b + e, b - e))
        sivulla, keula, pera = s.ala(ay, 1.12, 1.14), s.ala(x, 5.10, 5.12), s.ala(x, -5.86, -5.88)
        # ikkunat: yhtenäinen tumma nauha kyljessä, saumat ruutujen välissä; keula kokonaan lasia; ovet lattiasta asti oikealla
        ruutu = s.m("PINGPONG", s.m("ADD", x, 40.0), .74)
        sauma = s.ala(ruutu, .030, .022)
        nauha = J_(vali(z, .98, 2.44), vali(x, -5.45, 6.2))
        ovet = _ketju(s, "MAXIMUM", [J_(vali(x, c - .62, c + .62), vali(z, .40, 2.44), s.ala(y, -1.0, -1.02)) for c in (4.55, .30)])
        ovisauma = _ketju(s, "MAXIMUM", [J_(TAI(vali(x, c - .66, c - .60), vali(x, c - .018, c + .018), vali(x, c + .60, c + .66)), vali(z, .36, 2.46), s.ala(y, -1.0, -1.02)) for c in (4.55, .30)])
        tuulilasi = J_(keula, vali(z, .96, 2.80))
        takalasi = J_(pera, vali(z, 1.55, 2.45), s.ala(ay, .98, .96))
        lasia = TAI(J_(TAI(nauha, ovet), s.m("SUBTRACT", 1, J_(TAI(sauma, ovisauma), s.m("SUBTRACT", 1, keula)))), tuulilasi)
        # kaaret
        kaari = _ketju(s, "MAXIMUM", [J_(s.ala(s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", x, c), "Y": s.m("SUBTRACT", z, .48)})), .585, .575), sivulla) for c in self.AKS])
        lista = J_(s.ala(s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", x, self.AKS[0]), "Y": s.m("SUBTRACT", z, .48)})), .64, .625), sivulla)
        lista = TAI(lista, J_(s.ala(s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", x, self.AKS[1]), "Y": s.m("SUBTRACT", z, .48)})), .64, .625), sivulla))
        # maali: vaalea hopeanharmaa, tumma helma ja katon reuna; alhaalla ja perässä kuivunutta loskaa ja lunta
        tumma = TAI(s.ala(z, .42, .40), J_(pera, vali(z, .55, .80)), J_(TAI(nauha, vali(z, 2.44, 2.56)), s.m("SUBTRACT", 1, pera)), takalasi, lista, J_(keula, vali(z, .50, .66), s.ala(ay, .62, .60)), J_(keula, vali(z, .88, 2.86)))
        maali = s.vari(tumma, s.vari(vali(z, .62, .70), (.42, .46, .50), (.018, .13, .20)), (.010, .011, .013))
        lk = s.kohina(s.v("MULTIPLY", P, (1.2, 2.5, 2.5)), 1.6, 6, .68)
        loska = J_(s.ala(s.m("ADD", lk, s.m("MULTIPLY", s.m("SUBTRACT", .95, z), .55)), .50, .78), s.m("SUBTRACT", 1, s.m("MULTIPLY", keula, .55)), .75)
        loska = TAI(loska, J_(pera, s.ala(s.m("ADD", lk, s.m("MULTIPLY", s.m("SUBTRACT", 1.45, z), .42)), .42, .86), .80), s.m("MULTIPLY", s.ala(z, 2.98, 3.03), .9))
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.vari(loska, maali, (.56, .60, .67)), "Roughness": s.m("ADD", .28, s.m("MULTIPLY", loska, .45)), "Coat Weight": s.m("SUBTRACT", .8, s.m("MULTIPLY", loska, .8)), "Coat Roughness": .06})
        fre = s.n("ShaderNodeFresnel", {"IOR": 1.52})
        lasi = s.n("ShaderNodeMixShader", {0: fre, 1: s.n("ShaderNodeBsdfTransparent", {"Color": s.vari(keula, (.31, .33, .34), (.60, .64, .65))}), 2: s.n("ShaderNodeBsdfGlossy", {"Roughness": .03})})
        hu = J_(lasia, s.ala(z, 1.25, .98), .10)                                                                            # ohut tasainen huuru lasien alareunassa; läikikäs huurre näytti vaahdolta
        lasi = s.n("ShaderNodeMixShader", {0: hu, 1: lasi, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.7, .75, .8)})})
        x_ = s.n("ShaderNodeMixShader", {0: lasia, 1: b, 2: lasi})
        # valot pinnassa: kapeat LED-nauhat
        etu = J_(keula, vali(z, .715, .775), s.ala(ay, .62, .63))
        paiva = J_(keula, vali(z, .815, .830), s.ala(ay, .30, .31))
        taka = J_(pera, TAI(J_(vali(z, .85, 2.05), vali(ay, 1.06, 1.125)), J_(vali(z, 2.62, 2.645), s.ala(ay, .5, .49))))
        e = s.v("ADD", s.v("ADD", s.v("SCALE", (.88, .94, 1.0), sk=s.m("MULTIPLY", etu, 26)), s.v("SCALE", (.85, .93, 1.0), sk=s.m("MULTIPLY", paiva, 9))), s.v("SCALE", (1.0, .020, .012), sk=s.m("MULTIPLY", taka, 9)))
        x_ = s.n("ShaderNodeMixShader", {0: TAI(etu, paiva, taka), 1: x_, 2: s.n("ShaderNodeEmission", {"Color": e, "Strength": 1.0})})
        if ovi:                                                                                          # avoimen oven kohdalla kyljessä on reikä
            kaari = TAI(kaari, J_(vali(x, self.OVI_X - .60, self.OVI_X + .60), vali(z, .37, 2.44), s.ala(y, -1.0, -1.02), s.arvo("ovi", 0.0)))
        s.t.links.new(s.n("ShaderNodeMixShader", {0: kaari, 1: x_, 2: s.n("ShaderNodeBsdfTransparent")}).outputs[0], ul.inputs[0])
        self.m_kori = m
        return m

    def _sisus(self, sisa):
        o, ulos = self.o, []
        lat, har, kel = N.aine("Bussin lattia", (.055, .058, .065), .6), N.aine("Bussin seina", (.42, .43, .44), .6), N.aine("Tanko", (.80, .42, .03), .35)
        ulos += [Q.laatikot("b_lattia", [(-.1, 0, .32)], [(11.4, 2.40, .06)], lat), Q.laatikot("b_katto", [(-.35, 0, 2.60)], [(10.8, 2.30, .05)], har), Q.laatikot("b_perä", [(-5.55, 0, 1.4)], [(.5, 2.35, 2.2)], har),
                 Q.laatikot("b_alusta", [(0, 0, .30)], [(11.0, 1.55, .20)], N.aine("Alusta", (.006, .006, .007), .9))]
        led = Q.m_valo("Sisavalo", (1.0, .90, .76), 5.0 * sisa)
        ulos += [Q.laatikot("b_led", [(-.3, y, 2.568) for y in (-.62, .62)], [(10.2, .07, .012)], led)]
        # penkit ovat samat kuin bussin sisäkohtauksessa (huurulasi.BussinSisus): tumma kuvioitu plyysi, musta kuori, keltainen kädensija. Turkoosit tasaväriset laatikot näyttivät lasin läpi akvaariolta.
        import huurulasi as HL
        ply, kuori = HL._m_kangas(), HL._m_muovi("Tumma muovi", (.030, .032, .036), .45, .4)
        ist, noj, kuo, jal, kah = [], [], [], [], []
        for x in np.arange(-4.7, 3.0, .80):
            for y in (-.92, -.49, .49, .92):
                if y < 0 and abs(x - .30) < 1.0:                                                            # oven kohta vapaana
                    continue
                L = .35 + (.12 if x < -1.6 else 0.0)
                ist.append(HL._pehmuste((x + .10, y, L + .425), (.44, .41, .10), .042, painuma=.014))
                noj.append(HL._pehmuste((x - .195, y, L + .80), (.080, .41, .66), .038, kaari=.022))
                kuo.append(HL._pehmuste((x - .232, y, L + .78), (.040, .415, .69), .018, kaari=.022))
                jal.append((x + .06, y, L + .19))
                if abs(y) < .6:
                    s_ = np.sign(y)
                    kah.append([(x - .285, y - s_ * .19, L + 1.02), (x - .285, y - s_ * .20, L + 1.14), (x - .285, y - s_ * .10, L + 1.185), (x - .285, y + s_ * .03, L + 1.17), (x - .285, y + s_ * .06, L + 1.10)])
        ulos += [HL._yhdessa("b_istuimet", ist, ply), HL._yhdessa("b_nojat", noj, ply), HL._yhdessa("b_nojat_kuoret", kuo, kuori), Q.laatikot("b_istuinjalat", jal, [(.05, .28, .38)], kuori, viiste=.012)]
        ulos += [Q.putki(f"b_nojat_kahva{k}", q, .0125, kel, 10) for k, q in enumerate(kah)]
        ulos += [Q.laatikot("b_linjakotelo", [(float(self._nokka(2.62)) - .24, 0, 2.62)], [(.02, 1.75, .32)], kuori)]                                                        # linjakilven tausta: numerot eivät näy peilikuvana bussin läpi
        for k, (x, y) in enumerate([(3.6, -.62), (3.6, .62), (1.2, -.62), (-.6, -.62), (1.2, .30), (-2.2, .30), (-2.2, -.30), (4.9, .5)]):
            ulos += [Q.putki(f"b_tanko{k}", [(x, y, .35), (x, y, 1.4), (x, y, 2.57)], .017, kel, 10)]
        ulos += [Q.putki(f"b_kaide{y}", [(-4.8, y, 2.18), (0, y, 2.18), (4.6, y, 2.18)], .015, kel, 10) for y in (-.34, .34)]
        self.sisavalot = []
        for x in (-3.8, -.3, 3.2):
            v = N.valo(o.s, (x, 0, 2.52), (x, 0, 0), 85 * sisa, 1.0, (1.0, .90, .76), "Bussin sisavalo")
            v.data.shape, v.data.size, v.data.size_y, v.parent, v.visible_glossy = "RECTANGLE", 3.2, 1.4, self.isa, False
            v.data.volume_factor = 0
            self.sisavalot.append(v)
        # katolla akut ja ilmastointi, keulassa anturit
        ulos += [Q.laatikot("b_akut", [(-1.6, 0, 3.13), (2.6, 0, 3.11)], [(4.6, 1.75, .22), (1.9, 1.6, .18)], N.aine("Akkukotelo", (.30, .33, .36), .5), viiste=.07),
                 lumipatja("b_lumi", -3.8, .6, -.80, .80, 3.235, .045, m_pehmealumi(), tark=.05)]
        ulos += [Q.laatikot("b_anturit", [(5.40, 1.20, 2.74), (5.40, -1.20, 2.74), (5.38, 0, 3.05)], [(.16, .12, .13), (.16, .12, .13), (.20, .26, .10)], N.aine("Anturi", (.006, .007, .009), .15), viiste=.035)]
        return ulos

    def _pyorat(self, X):
        o, ulos = self.o, []
        ren, van, mus = Q.m_yks("Rengas", (.030, .031, .034), .85, kuoppa=.4), Q.m_yks("Vanne", (.34, .35, .37), .45, .6), N.aine("Pyorakotelo", (.004, .004, .005), .95)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(X[:, :2], axis=0).T))]
        for a in self.AKS:
            for sg in (-1, 1):
                r_ = _tyhja("b_pyora", isa=self.isa)
                _polku(o, r_, np.tile([a, sg * 1.09, .48], (len(d), 1)), np.column_stack([0 * d, d / .48, 0 * d]))
                R = sorvi("b_rengas", [(.29, .15), (.40, .152), (.452, .145), (.474, .120), (.48, .08), (.48, -.10), (.45, -.14), (.29, -.14)], ren)
                W = sorvi("b_vanne", [(.0, .100), (.10, .100), (.105, .055), (.21, .035), (.255, .06), (.285, .13), (.295, .135)], van)
                n = 10
                k = np.arange(n) * 2 * np.pi / n
                B = Q.laatikot("b_mutterit", [(.155 * math.cos(q), .052, .155 * math.sin(q)) for q in k], [(.03, .03, .03)], van, viiste=.008)
                for q in (R, W, B):
                    q.parent = r_
                    if sg < 0:
                        q.rotation_euler = (0, 0, math.pi)
                an = np.linspace(-.36, np.pi + .36, 26)
                V = np.array([(a + .60 * math.cos(q), y, .48 + .60 * math.sin(q)) for y in (sg * 1.235, sg * .78) for q in an])
                i = np.arange(25)
                ulos += [Q.verkko("b_kotelo", V, np.stack([i, i + 1, i + 27, i + 26], 1), mus, silea=True), Q.laatikot("b_kotelon_pera", [(a, sg * .77, .75)], [(1.2, .02, .75)], mus)]
        return ulos

    def _poly(self, voima, maa, vali=.045, siemen=8):
        """Renkaiden ja perän imun nostama lumi: matala, pyörteinen vana, joka jää ilmaan."""
        o, r, H_ = self.o, np.random.default_rng(siemen), []
        for t in np.arange(o.t0 - 2.4, o.t1, vali):
            a, b = np.array(self.rata(t)), np.array(self.rata(t + .04))
            v = (b[:2] - a[:2]) / .04
            nop = float(np.hypot(*v))
            if nop < 2:
                continue
            c, s = math.cos(a[3]), math.sin(a[3])
            for _ in range(3):
                x, y = -6.2 + r.uniform(-.3, .5), r.choice([-1, 1]) * r.uniform(.3, 1.35)
                z = (a[2] if maa is None else float(maa(a[0], a[1]))) + r.uniform(.12, .5)                 # maa(x, y) on jo tien korkeus: sitä ei lasketa kahdesti
                si = r.normal(0, .8) + np.sign(y) * .7
                H_.append((t, a[0] + c * x - s * y, a[1] + s * x + c * y, z, v[0] * .30 - s * si, v[1] * .30 + c * si, r.uniform(.3, 1.3), r.uniform(.30, .62) * min(1.2, nop / 12), r.uniform(1.6, 3.4)))
        if H_:
            self.pilvi = ME.Pilvet(o, H_, tiheys=2.4 * voima, vokseli=.15, tuuli=(-.3, .2), pyorre=.42, vajoaa=.10)


def _ketju(s, op, a):
    a = list(a)
    x = a[0]
    for q in a[1:]:
        x = s.m(op, x, q)
    return x


# ---------- otsalamppu ----------

class Otsalamppu:
    """Nauha ja lamppu Kullervon otsalla: seuraa pään luuta. sytytys(t) 0..1. Kutsutaan nayttele-kutsun jälkeen. valo = SPOT.
    nauha: painaa hiukset päätä vasten ja istuu otsalla kumarassakin (kaikissa otoksissa). aito: keila on oikean lampun, kirkas ydin, joka häipyy pehmeästi laajaan hajavaloon (myrsky); yömetsän keila on Nikon kehuma ja pysyy ennallaan."""
    def __init__(self, o, h, sytytys=1.0, teho=1000, aste=30, alas=9.0, kireys=50, aito=False, nauha=True):               # kireys: monesko sadasosa hiuksista jää nauhan alle. Kaukaa 50 (löysä nauha näyttää lakin lipalta), lähikuvassa 78
        self.o = o
        n, C = len(o.t), N.C
        paa, sil = h.luut["head"]["paa"], (h.luut["eye.L"]["paa"] + h.luut["eye.R"]["paa"]) / 2
        v = np.asarray(h.v[:H.K.VARTALO_N], float)
        z0 = sil[1] + .062 * h.ko                                                                         # otsan keskikohta
        kes = np.array([0, z0, paa[2] + .01])
        a = np.linspace(-np.pi, np.pi, 72, endpoint=False)
        kall = -.22                                                                                       # nauha nousee hieman taakse päin
        w = v[(np.abs(v[:, 1] - z0 - kall * 0) < .10) & (np.linalg.norm(v[:, [0, 2]] - kes[[0, 2]], axis=1) < .16)]
        d = w - kes
        w = d[np.abs(d[:, 1] - (.10 - d[:, 2]) * .12) < .012]
        kul, sa = np.arctan2(w[:, 0], w[:, 2]), np.hypot(w[:, 0], w[:, 2])
        R = np.array([np.max(sa[np.abs((kul - q + np.pi) % (2 * np.pi) - np.pi) < .16], initial=.07) for q in a])
        S_h = np.load(H.K.KEHO / f"hius_{h.muoto}.npz")["S"].reshape(-1, 3) - kes                            # nauha kulkee hiusten päällä: säde hiuksista, ei ihosta
        S_h = S_h[np.abs(S_h[:, 1] - (.10 - S_h[:, 2]) * .12) < .012]
        kh, rh = np.arctan2(S_h[:, 0], S_h[:, 2]), np.hypot(S_h[:, 0], S_h[:, 2])
        iho = np.real(np.fft.ifft(np.fft.fft(R) * (np.abs(np.fft.fftfreq(72, 1 / 72)) < 5)))
        for j, q in enumerate(a if not nauha else ()):
            w = rh[np.abs((kh - q + np.pi) % (2 * np.pi) - np.pi) < .16]
            R[j] = max(R[j] + .004, np.percentile(w, kireys) if len(w) > 20 else 0)                      # nauha painaa hiukset kasaan: uloimmat suortuvat jäävät sen päälle
        R = np.real(np.fft.ifft(np.fft.fft(R) * (np.abs(np.fft.fftfreq(72, 1 / 72)) < 5))) + .001             # sileä nauha
        Z = lambda q, r: (.10 - r * np.cos(q)) * .12
        if nauha:
            R = iho + .0035 + .0045 * (1 - np.exp(-(a / .7) ** 2))                                       # otsalla ihoa vasten, muualla ohut hiuskerros alla
            R = R - (R - iho + .005) * M.pehmea(np.abs(a), .62, 1.15)                                    # ohimolta taakse nauha on kokonaan tukan alla: hiusten välistä pilkistävä pätkä näytti mustalta raolta
            self._paina_hiukset(h, kes, a, iho, R, Z)
        P = []
        for dr, dz in ((0, -.0095), (.0020, -.0095), (.0020, .0095), (0, .0095)):
            P.append(np.stack([(R + dr) * np.sin(a), Z(a, R) + dz, (R + dr) * np.cos(a)], 1))
        V = np.stack(P, 1).reshape(-1, 3) + kes - paa
        i = np.arange(72)[:, None] * 4 + np.arange(4)
        j = ((np.arange(72) + 1) % 72)[:, None] * 4 + np.arange(4)
        k = lambda q: np.roll(q, -1, 1)
        self.isa = _tyhja("otsalamppu")
        Pp, G = np.asarray(h.P["head"])[-n:], np.asarray(h.Gb["head"])[-n:]
        from mathutils import Matrix
        E, ed = [], None
        for g in G:
            e = Matrix(g.tolist()).to_euler("XYZ", ed) if ed else Matrix(g.tolist()).to_euler("XYZ")
            ed = e
            E.append(tuple(e))
        _polku(o, self.isa, Pp, E)
        na = Q.verkko("otsanauha", V @ C.T, np.stack([i, j, k(j), k(i)], -1)[(np.abs(a + np.pi / 72) < 1.62) | (not nauha)].reshape(-1, 4), N.aine("Otsanauha", (.018, .020, .024), .9), silea=False)
        r0 = float(R[np.argmin(np.abs(a))])
        e0 = (np.array([0, Z(0, r0) + .002, r0]) + kes - paa) @ C.T                                         # otsan pinta, Blenderin akselein
        mu, ha = N.aine("Lampun runko", (.020, .021, .024), .38), N.aine("Lampun reunus", (.55, .57, .60), .25, .9)
        ru = Q.laatikot("otsalampun_runko", [(0, -.012, 0)], [(.058, .024, .038)], mu, viiste=.008)
        ku = sorvi("otsalampun_kaulus", [(.0, -.022), (.0165, -.022), (.0170, -.042), (.0150, -.0425), (.0135, -.036), (.0, -.034)], ha, 32)
        self.m = Q.m_valo("Otsalampun_linssi", (.94, .97, 1.0), 0)
        li = sorvi("otsalampun_linssi", [(.0, -.0415), (.007, -.0411), (.0134, -.0395)], self.m, 32)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.0115)
        ku2 = bpy.context.object                                                                             # linssin kupu: valopiste erottuu myös sivulta
        ku2.data.materials.append(self.m)
        ku2.data.transform(__import__("mathutils").Matrix.Translation((0, -.040, 0)))
        for q in (ru, ku, li, ku2):
            q.location, q.rotation_euler = tuple(e0), (math.radians(alas), 0, 0)
        self.valo = _spot(o, "Otsalampun keila", (.93, .96, 1.0), aste, .55, .012, self.isa)
        self.valo["keila"] = 1
        self.valo.visible_glossy = False
        self.valo.location = tuple(e0 + [0, -.047, -.008])
        N.kohti(self.valo, e0 + np.array([0, -1.0, -math.tan(math.radians(alas)) - .008]))
        self.haja = _spot(o, "Otsalampun haja", (.93, .96, 1.0), 95, 1.0, .02, self.isa)                      # linssin heikko laaja valo lähilumelle
        self.haja.location, self.haja.rotation_euler, self.haja.visible_glossy = self.valo.location, self.valo.rotation_euler, False
        if aito:
            self._pehmea_keila()
        self.osat = [na, ru, ku, li, ku2]
        for q in self.osat:
            q.parent = self.isa
        f = ajassa(sytytys)
        o.joka(lambda t, i: (setattr(self.valo.data, "energy", teho * float(f(t))), setattr(self.haja.data, "energy", teho * (.03 if aito else .07) * float(f(t))), DE._saada(self.m, "teho", 45 * float(f(t)))))

    def _pehmea_keila(self):
        """Valon jakauma kulman mukaan: ydin, sen kehä ja laaja haja. Ei reunaa missään."""
        d = self.valo.data
        d.spot_size, d.spot_blend, d.use_nodes = math.radians(104), 1.0, True
        t = d.node_tree
        em = next(n for n in t.nodes if n.type == "EMISSION")
        n = lambda op, x, y=None: (lambda q: (setattr(q, "operation", op), [t.links.new(v, q.inputs[j]) if hasattr(v, "links") else setattr(q.inputs[j], "default_value", v) for j, v in enumerate((x, y)) if v is not None], q.outputs[0])[-1])(t.nodes.new("ShaderNodeMath"))
        xy = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Normal"], xy.inputs[0])
        k = n("MULTIPLY", n("ARCCOSINE", n("MINIMUM", n("ABSOLUTE", xy.outputs["Z"]), 1.0)), 180 / math.pi)
        osat = [n("MULTIPLY", n("EXPONENT", n("MULTIPLY", n("POWER", n("DIVIDE", k, s), 2.0), -1.0)), w) for s, w in self.JAKAUMA]
        t.links.new(n("ADD", n("ADD", osat[0], osat[1]), osat[2]), em.inputs["Strength"])

    JAKAUMA = ((5.5, .74), (12.0, .21), (27.0, .05))                                                        # (kulma asteina, osuus)

    @staticmethod
    def _paina_hiukset(h, kes, a, iho, R, Z):
        """Nauha puristaa hiukset päätä vasten: sen kohdalla suortuva on ihon ja nauhan välissä, ylä- ja alapuolella se pullistuu takaisin. Tyvi nauhaan asti ei heilu."""
        me = h.hius.data
        n = len(me.vertices)
        V = np.empty(n * 3)
        me.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3) @ N.C - kes
        q, r = np.arctan2(V[:, 0], V[:, 2]), np.hypot(V[:, 0], V[:, 2])
        jak = lambda A: np.interp(q, np.r_[a, np.pi], np.r_[A, A[0]])
        ih, ra = jak(iho), jak(R)
        dz = V[:, 1] - Z(q, ra)
        lisa = .036 * M.pehmea(np.abs(dz), .008, .050)                                                    # tilaa nauhan ylä- ja alapuolella
        tila = np.maximum(ra - .0015 - ih, .001) + lisa
        x = np.clip(r - ih, 0, None)
        kv = (np.abs(dz) < .050) & (x > 0)
        m = next(i for i in range(2, 60) if len(me.edges) == n - n // i and n % i == 0)                       # pisteitä suortuvassa
        osuus = np.interp(np.abs(q[m // 2::m][:n // m]), [.7, 1.3, 2.2], [.03, .45, .85])                   # otsalla nauha näkyy, takana tukka valuu sen yli
        vapaa = np.repeat(np.random.default_rng(8).random(n // m) < osuus, m)                                   # osa suortuvista valuu nauhan yli: muuten sen yläpuoli on yksi lätty kuin baskeri
        x = np.where(vapaa, np.maximum(x, ra - ih + .004 + .010 * np.repeat(np.random.default_rng(9).random(n // m), m)) * kv, x)
        uusi_r = np.where(kv & ~vapaa, ih + tila * (1 - np.exp(-x / tila)), np.where(kv & vapaa, ih + x, r))
        taka = M.pehmea(np.abs(q), .95, 1.5)
        uusi_r = uusi_r * (1 - taka) + r * taka
        V[:, 0] *= uusi_r / np.maximum(r, 1e-6)
        V[:, 2] *= uusi_r / np.maximum(r, 1e-6)
        rk, nk = np.random.default_rng(12), n // m                                                          # nauhan yläpuolella tukka pullistuu tupsuina, jokainen eri verran: sileänä se näytti uimalakilta
        qs = q.reshape(-1, m)[np.arange(nk), np.abs(dz.reshape(-1, m)).argmin(1)]                             # missä kohdassa päätä suortuva kohtaa nauhan
        tup = sum(w * np.sin(k * qs + rk.uniform(0, 6.28)) for k, w in ((5, .30), (11, .40), (19, .30)))
        kohouma = np.repeat(.010 + .009 * tup + .007 * rk.random(nk) ** 2, m) * M.pehmea(dz, .008, .040) * (1 - .75 * M.pehmea(dz, .055, .130))
        su_ = V - [0, -.02, 0]
        V += su_ / np.linalg.norm(su_, axis=1, keepdims=True) * np.maximum(kohouma, 0)[:, None]
        me.vertices.foreach_set("co", ((V + kes) @ N.C.T).astype(np.float32).ravel())
        kiin = (np.exp(-(dz / .022) ** 2) * (r < ra + .06) * ~vapaa * (1 - taka)).reshape(-1, m)
        kiin = np.maximum.accumulate(kiin[:, ::-1], 1)[:, ::-1]                                              # tyvestä nauhaan asti
        for j in range(1, m):
            kiin[:, j] = np.maximum(kiin[:, j], kiin[:, j - 1] - 1.6 / m)
        kiin *= 1 - .65 * M.pehmea(dz, .012, .050).reshape(-1, m)                                              # ja elää liikkeen mukana: vain nauhan kohta on kiinni
        import hahmo
        W = np.zeros((n, len(hahmo.HIUSLUUT)), np.float32)
        nimet = [hahmo.HIUSLUUT.index(g.name) for g in h.hius.vertex_groups]
        for v in me.vertices:
            for g in v.groups:
                W[v.index, nimet[g.group]] = g.weight
        kiin = kiin.ravel()[:, None]
        W *= 1 - kiin
        W[:, :1] += kiin
        hahmo.painota_hiukset(h.hius, W)
        me.update()

    def ohita(self, kohteet):
        """Keila ei osu näihin (esim. hengityshuuru)."""
        c = bpy.data.collections.new("Keila ohittaa")
        for q in kohteet:
            c.objects.link(q)
        for q in c.collection_objects:
            q.light_linking.link_state = "EXCLUDE"
        self.valo.light_linking.receiver_collection = self.haja.light_linking.receiver_collection = c

    def lumeen(self, *tuiskut, voima=1.0):
        """Hiutale syttyy vain keilan sisällä: lisähehku lasketaan lampun paikasta ja suunnasta joka ruudulla. Muuten tuisku pysyy ennallaan."""
        for T_ in tuiskut:
            me, m = T_.ob.data, T_.ob.data.materials[0]
            at = me.attributes.new("keila", "FLOAT", "POINT")
            t = m.node_tree
            lis = next(q for q in t.nodes if q.type == "ADD_SHADER")
            va, em, yh = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeAddShader")
            va.attribute_name, em.inputs["Color"].default_value = "keila", (.93, .96, 1.0, 1)
            t.links.new(va.outputs["Fac"], em.inputs["Strength"])
            kohteet = [x.to_socket for x in lis.outputs[0].links]
            t.links.new(lis.outputs[0], yh.inputs[0]); t.links.new(em.outputs[0], yh.inputs[1])
            for x in kohteet:
                t.links.new(yh.outputs[0], x)

            def p(aika, i, me=me, at=at):
                M_ = np.array(self.valo.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)
                V = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", V)
                d = V.reshape(-1, 4, 3).mean(1) - M_[:3, 3]
                e = np.linalg.norm(d, axis=1) + 1e-6
                k = np.degrees(np.arccos(np.clip(d @ (-M_[:3, 2]) / e, -1, 1)))
                kirk = sum(w * np.exp(-(k / s) ** 2) for s, w in self.JAKAUMA) * (k < 52)
                L = voima * .0016 * self.valo.data.energy * kirk / np.maximum(e, .45) ** 2
                at.data.foreach_set("value", np.repeat(np.minimum(L, 6.0), 4).astype(np.float32))
                me.update()
            self.o.joka(p)


# ---------- näyttämö ----------

TIET = [(np.array([[0.0, -200.0], [0.0, 260.0]]), 3.3), (np.array([[3.4, -8.5], [3.4, 8.5]]), 1.7), (np.array([[5.3, -3.2], [5.3, 3.2]]), 1.75)]


def tie(o, lahi=(-6.5, 10, -16, 44), siemen=5, tiheys=.055, vapaa=1.9, kiellot=(), linjat=(), lisat=(), kuu=.16, usva=1 / 62.0, metsaa=True, **k):
    """Yöllinen aurattu tie +y-suuntaan metsän läpi, pysäkkisyvennys oikealla (x noin 3-7, y -8..8). Asettaa yövalon, palauttaa maan. Katos: Pysakki(o) oletuspaikalle."""
    TS.yo(o, kuu=kuu, usva=usva, **k)
    maa = ME.Maa([], [], tiet=TIET, tz=0.0)
    ME.maa_verkot(maa, *lahi, tark=.055)
    if metsaa:
        P = ME.kuuset(maa, alue=(-38, 42, lahi[2] - 24, lahi[3] + 60), siemen=siemen, vapaa=vapaa, tiheys=tiheys, kiellot=[(6.5, 0, 4.2), (5.0, 3.6, 3.0), *kiellot], linjat=linjat, lisat=lisat)
        ME.ei_pudotusta(o, maa, P)
    return maa


def istuu(o, h, penkki, suunta, istuin_z, a=.8, rauha=.9, noja=.16, jalat=(.40, .33)):
    """Hän istuu penkillä kädet reisillä. penkki = (x, y), suunta kuten hahmoilla (0 = -y). Palauttaa esityksen (katso ja katse toimivat)."""
    n = len(o.t)
    e = M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * .25)], o.t, suunta=suunta, paikka=(penkki[0], -penkki[1]), rauha=rauha, lukitse=False)
    ete, siv = np.array([math.sin(suunta), 0, math.cos(suunta)]), np.array([math.cos(suunta), 0, -math.sin(suunta)])
    y = np.array([0, 1.0, 0])
    P = e.P()
    lon = (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    e.L = e.L + np.column_stack([penkki[0] - lon[:, 0], istuin_z + .105 - lon[:, 1], -penkki[1] - lon[:, 2]]) - ete * .02
    # selkä hieman eteen, niska suoristaa katseen
    for l, q in (("root", .3), ("spine05", .5), ("spine04", .8), ("spine03", 1.0), ("spine02", 1.2), ("spine01", 1.3), ("neck01", 1.0), ("neck02", .6), ("neck03", .3), ("head", .15)):
        e.G[l] = M.kierto_akselista(np.tile(siv, (n, 1)), np.full(n, noja * q)) @ e.G[l]
    for p in "LR":
        for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"):
            e.G[f"{l}.{p}"] = M.kierto_akselista(np.tile(siv, (n, 1)), np.full(n, noja * 1.3)) @ e.G[f"{l}.{p}"]
    lattia = h.luut["foot.L"]["paa"][1] + .10 + .012                                                         # nilkka laatan (0,10 m) päällä
    for (p, sg), j in zip((("L", 1), ("R", -1)), jalat):
        A = e.P()[f"upperleg01.{p}"]
        ko = A * [1, 0, 1] + ete * j + siv * sg * .045 + y * lattia
        e.G[f"foot.{p}"] = np.tile(M.Ry(np.array(suunta + sg * .16)), (n, 1, 1))
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], ko, np.ones(n), np.tile(ete + y * .55 + siv * sg * .10, (n, 1)))
    P = e.P()
    for p, sg in (("L", 1), ("R", -1)):                                                                      # kämmen lepää reiden päällä: kohta ja normaali reidestä itsestään
        r, po = P[f"upperleg01.{p}"], P[f"lowerleg01.{p}"]
        u = (po - r).mean(0)
        u /= np.linalg.norm(u)
        nv = y - u * (y @ u) - siv * sg * .12
        nv /= np.linalg.norm(nv)
        e.ote(p, "kammen", r + (po - r) * .86 + nv * .140 + siv * sg * .012, nv, sormet=u - siv * sg * .16, nojaa=True, kourat=.16, kyynar=siv * sg * .32 - y * .92 - ete * .25)
    return e


# ---------- koeotokset ----------

MUISTOT = ("build/elokuva/aalto2_filmi/m02/00100.jpg", "build/elokuva/alku5v/a02b/00080.jpg")


def _kohde(p):
    """Maailman piste hahmon katseen akseleihin."""
    return np.array([p[0], p[2], -p[1]])


def x01(o):
    """Laaja: tie järven paikalla, lamppu auringon paikalla. Hän istuu katoksessa, profiili tielle."""
    maa = tie(o, kiellot=[(1, -13, 5)])
    ps = Pysakki(o, sulat={"taka1": [dict(keski=(.05, .1), sade=.0, kuva=MUISTOT[0])]})
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = istuu(o, h, ps.penkki[:2] + [0, .35], -math.pi / 2, ps.istuin_z)
    e.katso(_kohde((-6, 6, 1.0)), .5)
    DE.nayttele(o, h, e, .35, kangas=False)
    HU.Huuru(o, h, vali=2.6, voima=1.3)
    v = N.valo(o.s, (2.2, -3.0, 3.0), tuple(ps.penkki + [0, 0, .5]), 26, 1.0, (.50, .66, 1.0), "Kuutamo")
    AL.vain(o, (v,), h.osat)
    DE._ei_heijastu(o)
    lumisade(o, (2.6, 0, 3.4), (7, 11, 3.6), n=9000)
    yoilma(o)
    o.kamera(lambda t, i: (np.array([.15, -9.6 + .5 * S_(t, o.t0, o.t1), 1.65]), np.array([3.0, 10, 3.9]), 26), None, keinu=.3)


def x02(o):
    """Huurrelasi läheltä katoksen sisältä: toinen muisto auki, toinen jäätymässä umpeen."""
    maa = tie(o, lahi=(-3, 11, -7, 7), metsaa=True)
    u = lambda t: (t - o.t0) / (o.t1 - o.t0)
    ps = Pysakki(o, sulat={"taka1": [dict(keski=(-.20, .27), sade=lambda t: .150 * S_(u(t), -.1, .25), kuva=MUISTOT[0], leveys=.95, syvyys=.30, kohta=(.40, .47)),
                                     dict(keski=(.27, .14), sade=lambda t: .165 - .20 * S_(u(t), .15, 1.05), kuva=MUISTOT[1], leveys=1.0, syvyys=.30, kohta=(.5, .45))]})
    DE._ei_heijastu(o)
    lumisade(o, (6, 0, 2.5), (4, 5, 3.0), n=3000)
    k, g = ps.M((.10, -.12, 1.52)), ps.M((.02, .69, 1.49))
    v = N.valo(o.s, tuple(ps.M((-.9, -.9, 2.0))), tuple(g), 2.2, .6, (.62, .74, 1.0), "Tayte")
    v.visible_glossy = False
    o.kamera(lambda t, i: (k, g, 30), 4.0, None, keinu=.3)


def _ajaa(o, v=15.0, osuus=.38):
    tm = o.t0 + osuus * (o.t1 - o.t0)
    return lambda t: (1.55, v * (t - tm), math.pi / 2)


def x03(o):
    """Bussi ohittaa pysäkin: takaa. Punaiset valot loittonevat, lumi pyörii perässä."""
    maa = tie(o, lahi=(-6, 10, -14, 52), kiellot=[(4, -12, 5)])
    ps = Pysakki(o)
    b = Bussi(o, _ajaa(o), maa=maa)
    DE._ei_heijastu(o)
    lumisade(o, (2.6, 2, 3.2), (7, 13, 3.4), n=9000)
    yoilma(o, koko=(26, 90, 10), keski=(3, 25, 4))
    o.kamera(lambda t, i: (np.array([4.3, -9.0, 1.55]), np.array([2.2, 8, 1.75]), 28), None, keinu=.8)


def x03b(o):
    """Bussi ohittaa pysäkin: edestä, ajovalot lumisateessa."""
    maa = tie(o, lahi=(-6, 10, -52, 14), kiellot=[(4, 11, 5)])
    ps = Pysakki(o)
    b = Bussi(o, _ajaa(o, osuus=.62), maa=maa)
    DE._ei_heijastu(o)
    lumisade(o, (2.6, -2, 3.2), (7, 13, 3.4), n=9000)
    yoilma(o, koko=(26, 90, 10), keski=(3, -25, 4))
    o.kamera(lambda t, i: (np.array([-1.9, 10.5, 1.45]), np.array([1.6, -8, 1.6]), 30), None, keinu=.8)


def x04(o):
    """Näyttö ja merkki läheltä, piste vilkkuu."""
    maa = tie(o, lahi=(-6, 10, -8, 20))
    ps = Pysakki(o, rivit=lambda t: ("7 KOLI", "3 MIN" if t < (o.t0 + o.t1) / 2 else "1 MIN"), piste=lambda t: .5 + .5 * math.sin(t * 4))
    DE._ei_heijastu(o)
    lumisade(o, (4, 1, 2.6), (3, 4, 2.4), n=2200, koko=.0026)
    c, m = ps.M((1.74, -.81, 2.04)), ps.merkin_keski
    o.kamera(lambda t, i: (np.array([3.2, -3.9, 1.72]), (c * .62 + m * .38), 42), 4.0, lambda t, i: c, keinu=.2)


def x05(o):
    """Otsalamppu metsän reunassa: keila runkojen välissä lumisateessa."""
    maa = tie(o, lahi=(-12, 5, -6, 20), kuu=.10, kiellot=[(-6.5, 5, 2.6), (-3.4, -1.0, 3.0)], linjat=[((-6.0, 3), (-9.0, 13), 2.3), ((-2.6, 1.5), (-9.5, 11), 2.0)])
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = ME.seisoo(o, h, maa, math.pi + .35, (-5.6, 3.2), a=1.0, rauha=.7)
    e.katso(_kohde((-9.0, 14, 2.6)), .9)
    DE.nayttele(o, h, e, .35, kangas=False)
    HU.Huuru(o, h, vali=2.4, voima=1.4)
    Otsalamppu(o, h, sytytys=lambda t: S_(t, o.t0 + .3, o.t0 + .36))
    r = DE.seuraa(o, h, (2.4, -1.4, 2.8), (0, 0, 1.1), 40, 1.2, (.48, .64, 1.0), "Kuutamo")
    AL.vain(o, (r,), h.osat)
    DE._ei_heijastu(o)
    lumisade(o, (-6.6, 7, 2.2), (3.2, 5, 1.8), n=9000, koko=.0024)
    yoilma(o, keski=(-6, 12, 4), koko=(26, 40, 10), tiheys=.010)
    o.kamera(lambda t, i: (np.array([-2.7, .2, 1.70]), np.array([-7.2, 8, 1.85]), 30), None, keinu=.4)


LISTA = [("x01", T("muisto_huilu"), x01), ("x02", T("muisto_oboe"), x02), ("x04", T("hakkaus"), x04), ("x05", T("fis_urkupiste"), x05), ("x03b", T("nousu_fis"), x03b), ("x03", T("isku_fis"), x03)]
LOPPU = T("c_isku")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], min(t[i + 1], t[i] + 5.0), f) for i, (n, _, f) in enumerate(LISTA)]
