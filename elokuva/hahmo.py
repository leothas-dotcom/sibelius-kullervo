"""Kullervo aikuisena ja lapsena: keho, iho, vaatteet, hiukset, ja liikkeen (liike.Esitys) kirjoitus luustoon."""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import keho as K
import liike as M
import nayttamo as N
from solmut import uusi

VAATE = K.JUURI / "build" / "elokuva" / "vaate"
SYS = VAATE / "makehuman_system_assets_cc0"
C = N.C
TASOT = [(.0, 9.0, .9), (.22, 5.2, .55), (.42, 3.7, .42), (.58, 2.8, .36)]   # (roikunta, ominaistaajuus Hz, vaimennus) hiuksen juuresta kärkeen

ASUT = {
    "aikuinen": dict(iho=SYS / "skins/young_caucasian_male2/young_lightskinned_male_diffuse2.png", silma="blue_eye.png", lahje=.185, huivi=True, reppu=1.0, vaatteet=[
        ("housut", VAATE / "pants01_cc0/clothes/cortu_cargo_pants", "cargo_pants_diff.png", "cargo_pants_norm.png", dict(savy=(.55, .62, .82), karheus=.86)),
        ("huppari", VAATE / "shirts02_ccby/clothes/elvs_hooded_sweat_jacket1", "hoodietex1.png", "normalshoodie.png", dict(savy=(1.0, 1.0, 1.0), pohja=(.016, .085, .165), karheus=.80, untuva=.25)),
        ("kengat", SYS / "clothes/shoes01", "shoes01_diffuse.png", "shoes01_normal.png", dict(savy=(.80, .72, .62), karheus=.55, sukka=.115)),
    ]),
    "lapsi": dict(iho=SYS / "skins/young_caucasian_male/young_lightskinned_male_diffuse.png", silma="blue_eye.png", lahje=.165, huivi=False, reppu=.70, vaatteet=[
        ("housut", VAATE / "pants01_cc0/clothes/cortu_cargo_pants", "cargo_pants_diff.png", "cargo_pants_norm.png", dict(savy=(1.5, 1.25, .98), karheus=.88)),
        ("neule", VAATE / "shirts02_ccby/clothes/mindfront_knitted_sweater_01", None, None, dict(savy=(.15, .42, .72), karheus=.95, untuva=.6)),
        ("kengat", SYS / "clothes/shoes01", "shoes01_diffuse.png", "shoes01_normal.png", dict(savy=(.85, .78, .68), karheus=.6, sukka=.075)),
    ]),
}

ASUT["jaa"] = dict(ASUT["aikuinen"], huivi=False, reppu=0, lahje=.165, vaatteet=[
    ASUT["aikuinen"]["vaatteet"][0],
    ("neule", VAATE / "shirts02_ccby/clothes/mindfront_knitted_sweater_01", None, None, dict(savy=(1, 1, 1), pohja=(.016, .054, .108), karheus=.95, untuva=.35, alue=(.10, .52), kohouma=2.2)),
    ASUT["aikuinen"]["vaatteet"][2],
])

ASUT["pyora"] = dict(ASUT["jaa"], helma=.095)                      # pyöräillessä selkä kumartuu: helma pidempi

# kasvojen lihakset: (ilmeyksikkö, paino). L/R tarkoittaa molempia puolia.
_LR = lambda n, w: [(n.replace("*", p), w) for p in ("left", "right")]
ILMEET = {
    "vakava": _LR("eyebrows-*-down", .35) + [("mouth-compression", .20)],
    "suru": _LR("eyebrows-*-inner-up", 1.0) + _LR("eyebrows-*-down", .15) + [("mouth-depression", .75), ("mouth-compression", .15)] + _LR("eye-*-slit", .12),
    "viha": _LR("eyebrows-*-down", 1.15) + _LR("nose-*-elevation", .55) + _LR("nose-*-dilatation", .6) + [("nose-compression", .4), ("mouth-compression", .55), ("mouth-depression", .45)] + _LR("eye-*-slit", .30),
    "huuto": _LR("eyebrows-*-down", 1.0) + _LR("nose-*-elevation", .9) + _LR("nose-*-dilatation", .8) + [("mouth-open", .95), ("mouth-upward-retraction", .6), ("mouth-depression-retraction", .5), ("neck-platysma", .8)] + _LR("eye-*-slit", .5),
    "hapea": _LR("eyebrows-*-inner-up", .8) + _LR("eyebrows-*-down", .4) + [("mouth-compression", .75), ("mouth-depression", .35)] + _LR("eye-*-closure", .24),
    "hellyys": _LR("eyebrows-*-inner-up", .55) + [("mouth-corner-puller", .30), ("mouth-parling", .10)] + _LR("eye-*-slit", .15),
    "pelko": _LR("eyebrows-*-up", .7) + _LR("eyebrows-*-inner-up", .8) + _LR("eye-*-opened-up", .9) + [("mouth-parling", .45), ("mouth-open", .12)],
    "toivo": _LR("eyebrows-*-inner-up", 1.25) + _LR("eyebrows-*-up", .35) + _LR("eye-*-opened-up", .35) + [("mouth-parling", .40), ("mouth-corner-puller", .16), ("mouth-open", .06)],
    "kauhu": _LR("eyebrows-*-inner-up", 1.7) + _LR("eyebrows-*-up", .7) + _LR("eye-*-opened-up", 1.1) + [("mouth-parling", .55), ("mouth-open", .20), ("mouth-depression", .22)],
    "ilo": _LR("eyebrows-*-up", .3) + _LR("eye-*-slit", .4) + [("mouth-corner-puller", 1.0), ("mouth-open", .35), ("mouth-upward-retraction", .15)],
    "kiinni": _LR("eye-*-closure", 1.0),
}


def kuva(p, data=False):
    im = bpy.data.images.load(str(p), check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def kammenkuva(luut, koko=2048):
    """Kämmenen viivat, sormien nivelpoimut ja punoitus kuvaksi. Tasokuva kämmenen omissa akseleissa: u = etusormen puolelle, v = sormia kohti ranteesta (m); vasen ja oikea ovat peilikuvia. Palauttaa (kuva, ranne, u-akseli, v-akseli, kämmenen normaali) lepoasennossa."""
    J_ = lambda n: np.asarray(luut[f"{n}.L"]["paa"], float)
    W = J_("wrist")
    si, f = J_("finger2-1") - J_("finger5-1"), J_("finger3-1") - W
    f /= np.linalg.norm(f)
    n = np.cross(si, f)
    n /= np.linalg.norm(n)
    u = np.cross(f, n)
    if (J_("finger1-3") - W) @ u < 0:
        u = -u
    kaya = J_("finger3-3") - J_("finger3-1")                                               # sormet taipuvat kämmenen puolelle: siitä normaalin suunta
    n = n * (1 if kaya @ n > 0 else -1)
    tie = K.KEHO / "kammen.png"
    p2 = lambda nm: np.array([(J_(nm) - W) @ u, (J_(nm) - W) @ f])
    if not tie.exists():
        import cv2
        X, Y = np.meshgrid((np.arange(koko) + .5) / koko * .24 - .12, .22 - (np.arange(koko) + .5) / koko * .24)
        r = np.random.default_rng(3)
        g = lambda k, s: cv2.resize(r.normal(0, 1, (k, k)).astype(np.float32), (koko, koko), interpolation=cv2.INTER_CUBIC) * s
        k = (p2("finger3-1")[1]) / .100                                                     # kämmenen mitta suhteessa 10 cm:n kämmeneen

        def viiva(P, lev, voima, paat=.25):
            """Murtoviiva kuvaan pehmeänä uurteena: päät ohenevat, viiva elää hiukan."""
            from scipy.interpolate import PchipInterpolator as I_
            P = np.asarray(P, float) * .001 * k
            t, q = np.linspace(0, 1, len(P)), np.linspace(0, 1, 120)
            Q_ = np.column_stack([(I_(t, P[:, c])(q) if len(P) > 2 else np.interp(q, t, P[:, c])) for c in (0, 1)]) + np.cumsum(r.normal(0, .00003, (120, 2)), 0)
            px = np.column_stack([(Q_[:, 0] + .12) / .24 * koko, (.22 - Q_[:, 1]) / .24 * koko])
            sig = lev * .001 / .24 * koko * .7
            a, b = np.maximum(px.min(0) - 5 * sig - 2, 0).astype(int), np.minimum(px.max(0) + 5 * sig + 3, koko).astype(int)
            ku = np.zeros((b[1] - a[1], b[0] - a[0]), np.float32)
            for n1, n2, qa in zip(px[:-1] - a, px[1:] - a, q):
                cv2.line(ku, tuple(int(x * 16) for x in n1), tuple(int(x * 16) for x in n2), float(np.clip(min(qa, 1 - qa) / paat, .15, 1)), max(1, int(round(sig))), cv2.LINE_8, 4)
            ku = cv2.GaussianBlur(ku, (0, 0), sig)
            o = np.zeros((koko, koko), np.float32)
            o[a[1]:b[1], a[0]:b[0]] = voima * np.clip(ku / max(np.percentile(ku[ku > 0], 97), 1e-6), 0, 1)
            return o
        L_ = [viiva([(40, 78), (24, 74), (11, 58), (5, 38), (8, 18), (15, 5)], .75, 1.0), viiva([(40, 79), (22, 74), (2, 64), (-18, 53), (-31, 44)], .65, .85), viiva([(-44, 70), (-26, 74), (-6, 79), (9, 87), (16, 97)], .70, .9),
              viiva([(-3, 10), (-2, 34), (1, 60), (2, 78)], .45, .35), viiva([(-27, -3), (0, -5), (26, -2)], .55, .6), viiva([(-26, 3), (0, 1), (25, 4)], .40, .35)]
        for _ in range(26):                                                                  # hienot poikkiviivat
            a, b, w = r.uniform(-34, 30), r.uniform(12, 88), r.uniform(-.9, .9)
            l = r.uniform(5, 13)
            L_.append(viiva([(a, b), (a + l * math.cos(w), b + l * math.sin(w))], .28, r.uniform(.12, .30)))
        puna = np.zeros(X.shape)
        for s in range(1, 6):
            N1, N2, N3 = (p2(f"finger{s}-{o}") / k * 1000 for o in (1, 2, 3))
            for (A, B), oss in (((N1, N2), (.42, 1.0)), ((N2, N3), (1.0,))) if s > 1 else (((N1, N2), (1.0,)), ((N2, N3), (1.0,))):
                e = (B - A) / np.linalg.norm(B - A)
                si_ = np.array([-e[1], e[0]])
                for os_ in oss:
                    c = A + (B - A) * os_
                    for dd, vo in ((-.9, .8), (.9, .55)):
                        L_.append(viiva([c + e * dd - si_ * 9, c + e * (dd - .8), c + e * dd + si_ * 9], .42, vo, .2))
            e = (N3 - N2) / np.linalg.norm(N3 - N2)
            t = (N3 + e * 15) * .001 * k
            puna += np.exp(-((X - t[0]) ** 2 + (Y - t[1]) ** 2) / .0085 ** 2)                 # sormenpäät
        for (a, b), s_ in (((25, 32), 17), ((-28, 30), 15), ((-30, 80), 9), ((-8, 90), 9), ((14, 92), 9)):   # tyynyt
            puna += .75 * np.exp(-((X - a * .001 * k) ** 2 + (Y - b * .001 * k) ** 2) / (s_ * .001) ** 2)
        puna = np.clip(puna * (.8 + g(24, .25)), 0, 1)
        poimu = np.clip(1 - np.prod([1 - np.clip(q, 0, 1) for q in L_], 0), 0, 1)
        hieno = np.clip(.5 + g(700, .22), 0, 1)
        cv2.imwrite(str(tie), (np.stack([hieno, puna, poimu], -1) * 255).astype(np.uint8))    # B, G, R
    return tie, W, u, f, n


def m_iho(tie, muoto, kam=None):
    """Ihokuva, pinnanalainen valo, huokoset. Säädöt: marka 0..1, polya 0..1 (betonipöly)."""
    m, s, ulos = uusi("Iho")
    uv = s.n("ShaderNodeUVMap", ulos="UV")
    p = s.attr("lepo")
    t = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", interpolation="Cubic")
    t.node.image = kuva(tie)
    ma, po = s.arvo("marka", 0), s.arvo("polya", 0)
    v = s.vari(.5, t, s.v("MULTIPLY", t, (.97, .86, .82)))
    v = s.vari(s.m("MULTIPLY", s.attr("puna", "Fac"), .35), v, s.v("MULTIPLY", v, (1.0, .62, .56)))
    ker = None
    if kam:                                                                                 # kämmenen viivat, nivelpoimut ja punoitus
        x = s.n("ShaderNodeSeparateXYZ", {"Vector": p}, None)
        pp = s.n("ShaderNodeCombineXYZ", {"X": s.m("ABSOLUTE", x.outputs["X"]), "Y": x.outputs["Y"], "Z": x.outputs["Z"]})
        d = s.v("SUBTRACT", pp, tuple(kam[1]))
        kt = s.n("ShaderNodeTexImage", {"Vector": s.n("ShaderNodeCombineXYZ", {"X": s.m("ADD", s.m("DIVIDE", s.v("DOT_PRODUCT", d, tuple(kam[2])), .24), .5), "Y": s.m("ADD", s.m("DIVIDE", s.v("DOT_PRODUCT", d, tuple(kam[3])), .24), .02 / .24)})}, None, interpolation="Cubic")
        kt.image, kt.extension = kuva(kam[0], True), "CLIP"
        kv = s.n("ShaderNodeSeparateColor", {"Color": kt.outputs["Color"]}, None)
        kw = s.attr("kammen", "Fac")
        poi, pu = s.m("MULTIPLY", s.m("MULTIPLY", kv.outputs[0], kw), .62), s.m("MULTIPLY", kv.outputs[1], kw)
        v = s.vari(s.m("MULTIPLY", pu, .55), v, s.v("MULTIPLY", v, (1.0, .70, .64)))
        v = s.vari(s.m("MULTIPLY", poi, .62), v, s.v("MULTIPLY", v, (.70, .42, .36)))
        ker = s.m("SUBTRACT", s.m("MULTIPLY", s.m("MULTIPLY", kv.outputs[2], kw), .16), poi)
    v = s.vari(s.m("MULTIPLY", s.attr("paanahka", "Fac"), .88), v, (.150, .080, .024))
    pm = s.m("MULTIPLY", s.ala(s.m("ADD", s.kohina(p, 9, 7, .65), s.m("MULTIPLY", s.kohina(p, 60, 4), .3)), .50, .78), po)
    v = s.vari(s.m("MULTIPLY", pm, .8), v, (.33, .32, .31))
    huo = s.m("ADD", s.kohina(p, 900, 2, .6), s.m("MULTIPLY", s.kohina(p, 260, 3, .6), .6))
    karh = s.m("ADD", s.m("SUBTRACT", s.m("ADD", .46, s.m("MULTIPLY", s.kohina(p, 40, 4), .14)), s.m("MULTIPLY", ma, .34)), s.m("MULTIPLY", pm, .3))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karh, "Subsurface Weight": .16, "Subsurface Radius": (.010, .0036, .0018), "Subsurface Scale": 1.0,
                                         "Specular IOR Level": s.m("ADD", .42, s.m("MULTIPLY", ma, .25)), "Normal": s.kuoppa(huo, .22 if muoto == "aikuinen" else .10, .0012, s.kuoppa(ker, .55, .0011) if ker is not None else None)})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def m_silma(tie):
    m, s, ulos = uusi("Silma")
    t = s.n("ShaderNodeTexImage", {"Vector": s.n("ShaderNodeUVMap", ulos="UV")}, None)
    t.image = kuva(tie)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": s.v("MULTIPLY", t.outputs["Color"], (.62, .64, .70)), "Roughness": .06, "Specular IOR Level": .6, "Coat Weight": .8, "Coat Roughness": .015})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: t.outputs["Alpha"], 1: s.n("ShaderNodeBsdfTransparent"), 2: b}).outputs[0], ulos.inputs[0])
    return m


def m_karva(tie, vari):
    m, s, ulos = uusi("Karva")
    t = s.n("ShaderNodeTexImage", {"Vector": s.n("ShaderNodeUVMap", ulos="UV")}, None)
    t.image = kuva(tie)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": vari, "Roughness": .6})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: t.outputs["Alpha"], 1: s.n("ShaderNodeBsdfTransparent"), 2: b}).outputs[0], ulos.inputs[0])
    return m


def m_kiilto(nimi, vari, karheus):
    m = N.aine(nimi, vari, karheus)
    return m


def m_vaate(nimi, diff, nor, savy=(1, 1, 1), karheus=.9, untuva=.2, sukka=None, pohja=None, alue=(.0, .12), kohouma=1.3):
    """Kangas kuvasta. sukka: tämän korkeuden (m, lepoasento) yläpuolella pinta värjätään siniseksi villaksi. Säädöt: marka, polya."""
    m, s, ulos = uusi(nimi)
    uv = s.n("ShaderNodeUVMap", ulos="UV")
    p = s.attr("lepo")
    ma, po = s.arvo("marka", 0), s.arvo("polya", 0)
    t = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color")
    t.node.image = kuva(diff)
    v = s.v("MULTIPLY", t, savy)
    if pohja:                                              # kuvasta vain valoisuusvaihtelu, väri annetaan
        hv = s.n("ShaderNodeRGBToBW", {"Color": t}, "Val")
        v = s.v("SCALE", pohja, sk=s.ala(hv, *alue, .45, 1.6))
    hieno = s.kohina(p, 420, 3, .7)
    if sukka:
        y = s.n("ShaderNodeSeparateXYZ", {"Vector": p}, "Y")
        o = s.ala(y, sukka - .004, sukka + .004)
        rib = s.m("GREATER_THAN", s.m("SINE", s.m("MULTIPLY", y, 420)), .15)
        v = s.vari(o, v, s.vari(rib, (.012, .050, .23), (.050, .175, .55)))
    v = s.vari(s.ala(s.kohina(p, 7, 6, .6), .35, .7), s.v("MULTIPLY", v, (.80, .80, .82)), v)
    pm = s.m("MULTIPLY", s.ala(s.m("ADD", s.kohina(p, 6, 7, .65), s.m("MULTIPLY", s.kohina(p, 70, 4), .3)), .46, .80), po)
    v = s.vari(s.m("MULTIPLY", pm, .85), v, (.30, .295, .29))
    v = s.vari(ma, v, s.v("MULTIPLY", v, (.42, .42, .45)))
    if nor:
        nt = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color")
        nt.node.image = kuva(nor, True)
        n0 = s.n("ShaderNodeNormalMap", {"Color": nt, "Strength": kohouma}, "Normal")
    else:
        n0 = None
    nurja = s.n("ShaderNodeNewGeometry", ulos="Backfacing")                          # hihan sisäpuoli on varjossa eikä kiillä nukkaa: muuten hihansuu näyttää valkoiselta
    v = s.vari(nurja, v, s.v("MULTIPLY", v, (.22, .22, .25)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", karheus, s.m("MULTIPLY", ma, .45)), "Specular IOR Level": s.m("ADD", .22, s.m("MULTIPLY", ma, .3)),
                                         "Sheen Weight": s.m("MULTIPLY", untuva, s.m("SUBTRACT", 1, nurja)), "Sheen Roughness": .45, "Normal": s.kuoppa(hieno, .35, .0016, n0)})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def m_neule(nimi, pohja=(.016, .046, .088), untuva=.16, silmukka=.0052):
    """Neulottu villapaita: tiheä resori ja silmukat lasketaan kohdista (attribuutit ymp_v, ymp_h, hiha), ei kuvasta. Valmis kuva toi leveät uurteet, jotka näyttivät lommoilta."""
    m, s, ulos = uusi(nimi)
    p, ma, po = s.attr("lepo"), s.arvo("marka", 0), s.arvo("polya", 0)
    tpi = 2 * math.pi

    def kuvio(attr, kylki, tih):
        """Resorin korkeus 0..1 ja silmukat: attribuutti = (cos, sin, matka). tih = kylkiä koko ympäryksellä."""
        x = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr(attr)}, None)
        u = s.m("MULTIPLY", s.m("ARCTAN2", x.outputs["Y"], x.outputs["X"]), tih / tpi)
        f = s.m("SUBTRACT", s.m("FRACT", s.m("ADD", u, .5)), .5)                             # -0,5..0,5 kyljen poikki
        a = s.m("ABSOLUTE", f)
        r = s.m("SQRT", s.m("SUBTRACT", 1.0, s.m("MULTIPLY", s.m("MULTIPLY", a, a), 3.4), raja=True))      # pyöreä kylki, kapea väli
        w = s.m("ADD", s.m("DIVIDE", x.outputs["Z"], silmukka), s.m("MULTIPLY", a, 1.3))     # silmukat ovat V:n muotoisia
        g = s.m("ADD", .5, s.m("MULTIPLY", s.m("SINE", s.m("MULTIPLY", w, tpi)), .5))
        return r, g
    rv, gv = kuvio("ymp_v", 0, 112.0)
    rh, gh = kuvio("ymp_h", 0, 40.0)
    hi = s.ala(s.attr("hiha", "Fac"), .47, .53)
    r, g = s.vari(hi, rv, rh), s.vari(hi, gv, gh)
    bw = lambda c: s.n("ShaderNodeSeparateColor", {"Color": c}, None).outputs[0]
    r, g = bw(r), bw(g)
    sauma = s.ala(s.m("ABSOLUTE", s.m("SUBTRACT", s.attr("hiha", "Fac"), .5)), .0, .05)      # raglansauma hihan ja vartalon välissä
    nyppy = s.kohina(p, 700, 3, .7)
    kork = s.m("ADD", s.m("ADD", s.m("MULTIPLY", r, .72), s.m("MULTIPLY", g, .15)), s.m("ADD", s.m("MULTIPLY", nyppy, .16), s.m("MULTIPLY", sauma, .22)))
    lanka = s.vari(s.ala(s.kohina(p, 160, 4, .7), .30, .72), s.v("SCALE", pohja, sk=.78), s.v("SCALE", pohja, sk=1.25))      # meleerattu lanka
    v = s.vari(s.m("SUBTRACT", 1.0, r), lanka, s.v("SCALE", pohja, sk=.42))
    v = s.vari(s.ala(s.kohina(p, 5, 4, .5), .35, .7), s.v("MULTIPLY", v, (.88, .88, .90)), v)
    pm = s.m("MULTIPLY", s.ala(s.m("ADD", s.kohina(p, 6, 7, .65), s.m("MULTIPLY", s.kohina(p, 70, 4), .3)), .46, .80), po)
    v = s.vari(s.m("MULTIPLY", pm, .85), v, (.30, .295, .29))
    v = s.vari(ma, v, s.v("MULTIPLY", v, (.42, .42, .45)))
    nurja = s.n("ShaderNodeNewGeometry", ulos="Backfacing")
    v = s.vari(nurja, v, s.v("MULTIPLY", v, (.22, .22, .25)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", .95, s.m("MULTIPLY", ma, .45)), "Specular IOR Level": s.m("ADD", .18, s.m("MULTIPLY", ma, .3)),
                                         "Sheen Weight": s.m("MULTIPLY", untuva, s.m("SUBTRACT", 1, nurja)), "Sheen Roughness": .5, "Normal": s.kuoppa(kork, .75, .0024)})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def m_hius():
    """Keltainen, vähän takkuinen tukka. Säätö: marka."""
    m, s, ulos = uusi("Hius")
    sav, ma = s.attr("sav", "Fac"), s.arvo("marka", 0)
    v = s.vari(sav, (.43, .235, .065), (.84, .60, .25))
    v = s.vari(ma, v, s.v("MULTIPLY", v, (.45, .42, .40)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", .40, s.m("MULTIPLY", ma, .22)), "Specular IOR Level": .65, "Sheen Weight": .15})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: .24, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": s.v("MULTIPLY", v, (1.1, .95, .8))})}).outputs[0], ulos.inputs[0])
    return m


def _suortuvat(nimi, S, sade, mat, tasot, arm, sav=None, karki=.25):
    """Käyrät luuston mukana: verkko, jossa on vain särmiä -> armature -> geometriasolmut -> käyrä."""
    n, m, _ = S.shape
    me = bpy.data.meshes.new(nimi)
    i = np.arange(n * m).reshape(n, m)
    e = np.stack([i[:, :-1].ravel(), i[:, 1:].ravel()], 1)
    me.from_pydata([], [], [])
    me.vertices.add(n * m)
    me.vertices.foreach_set("co", (S.reshape(-1, 3) @ N.C.T).ravel())
    me.edges.add(len(e))
    me.edges.foreach_set("vertices", e.ravel())
    a = me.attributes.new("sade", "FLOAT", "POINT")
    prof = np.interp(np.linspace(0, 1, m), [0, .1, .6, 1], [.8, 1, .8, karki])
    a.data.foreach_set("value", (np.tile(prof, n) * sade).astype(np.float32))
    a = me.attributes.new("sav", "FLOAT", "POINT")
    a.data.foreach_set("value", np.repeat(sav if sav is not None else np.zeros(n), m).astype(np.float32))
    me.update()
    ob = bpy.data.objects.new(nimi, me)
    bpy.context.scene.collection.objects.link(ob)
    s = np.tile(np.linspace(0, 1, m), n)
    if tasot > 1:
        x = np.clip(s * 1.05, 0, 1) * (tasot - 1)
        for t in range(tasot):
            w = np.clip(1 - np.abs(x - t), 0, 1)
            g = ob.vertex_groups.new(name=f"hius{t}")
            for arvo in np.unique(np.round(w, 4)):
                if arvo > 0:
                    g.add(np.flatnonzero(np.abs(w - arvo) < 1e-4).tolist(), float(arvo), "REPLACE")
    elif tasot == 1:
        ob.vertex_groups.new(name="head").add(list(range(n * m)), 1.0, "REPLACE")
    ob.modifiers.new("Luusto", "ARMATURE").object = arm
    ob.parent = arm
    ng = bpy.data.node_groups.new(nimi, "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    L, nn = ng.links, ng.nodes
    i0, o0 = nn.new("NodeGroupInput"), nn.new("NodeGroupOutput")
    mc, sr, sm, na = nn.new("GeometryNodeMeshToCurve"), nn.new("GeometryNodeSetCurveRadius"), nn.new("GeometryNodeSetMaterial"), nn.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    na.inputs[0].default_value = "sade"
    sm.inputs["Material"].default_value = mat
    ym, cm, ss = nn.new("GeometryNodeCurvePrimitiveCircle"), nn.new("GeometryNodeCurveToMesh"), nn.new("GeometryNodeSetShadeSmooth")
    ym.inputs["Resolution"].default_value, ym.inputs["Radius"].default_value = 3, 1.0
    L.new(i0.outputs[0], mc.inputs[0])
    L.new(mc.outputs[0], sr.inputs["Curve"])
    L.new(na.outputs[0], sr.inputs["Radius"])
    L.new(sr.outputs[0], cm.inputs["Curve"])
    L.new(ym.outputs[0], cm.inputs["Profile Curve"])
    if "Scale" in cm.inputs:
        L.new(na.outputs[0], cm.inputs["Scale"])
    L.new(cm.outputs[0], ss.inputs[0])
    L.new(ss.outputs[0], sm.inputs[0])
    L.new(sm.outputs[0], o0.inputs[0])
    ob.modifiers.new("Kayrat", "NODES").node_group = ng
    me.materials.append(mat)
    return ob


def K_Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


PEUKALO = ((.252, .332, .257), (.307, -.171, .047), (.276, .115, .164))      # nyrkin peukalo: kiertovektorit nivelittäin (vasen, lepoasennon akselit)


class Ihminen:
    def __init__(self, muoto="aikuinen", tarkkuus=1, hiukset=1.0, nimi=None, asu=None):
        self.muoto, self.nimi = muoto, nimi or muoto
        k = K.lue_keho(muoto)
        self.v = k["v"].astype(float)
        self.ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        self.luut, self.painot = K.lue_luusto(self.v)
        self._luusto()
        asu = ASUT[asu or muoto]
        self.vaatteet, piilo = [], self._alla()
        self.materiaalit = {}
        for nimi_, kansio, d, n, om in asu["vaatteet"]:
            if d is None:
                kuvat = {p.name: p for p in Path(kansio).glob("*.png")}
                d = next((q for q in kuvat if "norm" not in q.lower() and "nrm" not in q.lower() and "ao" not in q.lower() and "bump" not in q.lower() and "spec" not in q.lower()), None)
                n = next((q for q in kuvat if "norm" in q.lower() or "nrm" in q.lower()), None)
            if n and not (Path(kansio) / n).exists():
                n = None
            q = K.lue_vaate(kansio, self.v, self.painot)
            if nimi_ == "housut":
                self._lyhenna(q, asu["lahje"])
                self._leikkaa(q, lambda c: c[:, 1] < self.luut["spine05"]["paa"][1] + .045 * self.ko)
                yy = q["v"][:, 1] / self.ko                          # vyötärö kapenee neuleen alla: kangas ja housut eivät voi osua toisiinsa
                x = np.clip((yy - .885) / .07, 0, 1)
                q["v"] = q["v"] - self._normaalit(q) * (.022 * self.ko * x * x * (3 - 2 * x))[:, None]
            if nimi_ == "huppari":
                nk = self.luut["neck01"]["paa"]
                self._leikkaa(q, lambda c: (c[:, 1] < nk[1] + .022 * self.ko - .30 * np.clip(c[:, 2] - nk[2], 0, .1)) & (np.linalg.norm((c - nk)[:, [0, 2]], axis=1) + 9 * (c[:, 1] < nk[1] - .10 * self.ko) > .062 * self.ko))
            if nimi_ == "neule":
                yy = q["v"][:, 1] / self.ko
                y0 = yy.min()
                q["v"][:, 1] -= asu.get("helma", .055) * self.ko * np.clip((y0 + .16 - yy) / .16, 0, 1) * (np.abs(q["v"][:, 0]) < .30 * self.ko)      # helma pidemmäksi, vyötärö varmasti peittoon
                yy = q["v"][:, 1] / self.ko
                q["v"] = q["v"] + self._normaalit(q) * self.ko * (lambda x_: np.interp(yy, [.84, 1.05, 1.25, 1.42, 1.50], [.042, .036, .018, .009, .005]) * (1 - x_) + .007 * x_)(np.clip((np.abs(q["v"][:, 0]) / self.ko - .21) / .07, 0, 1))[:, None]
                self._tasoita(q)
                self._resori(q)
                self._kaulus(q)
                piilo |= set(np.flatnonzero(self._kauluksen_alla(q) > .024 * self.ko).tolist())
                self._neulekuvio(q)

            m = m_neule(f"{self.nimi}_neule", **({"pohja": om["pohja"]} if "pohja" in om else {})) if nimi_ == "neule" else m_vaate(f"{self.nimi}_{nimi_}", Path(kansio) / d, Path(kansio) / n if n else None, **om)
            self.materiaalit[nimi_] = m
            self.vaatteet.append(self._osa(nimi_, q, m, tarkkuus))
        self.pohja = max(0.0, -min(q.min() for q in [np.array([v.co.z for v in o.data.vertices]) for o in self.vaatteet]))
        self._keho(k, asu, piilo, tarkkuus)
        ne = next((o for o in self.vaatteet if o.name.endswith("_neule")), None)
        if ne and "_kaulus" in ne.vertex_groups:                                        # kaulus väistää kaulaa: leuan noustessa kurkun iho työntyi reunan yli
            w = ne.modifiers.new("Kaulus", "SHRINKWRAP")
            w.target, w.wrap_method, w.wrap_mode, w.offset, w.vertex_group = self.ob, "NEAREST_SURFACEPOINT", "OUTSIDE", .0035, "_kaulus"
            while "Pehmennys" in ne.modifiers and ne.modifiers.find("Kaulus") > ne.modifiers.find("Pehmennys"):
                with bpy.context.temp_override(object=ne):
                    bpy.ops.object.modifier_move_up(modifier="Kaulus")
        for nimi_, kansio, m in (("silmat", SYS / "eyes/high-poly", m_silma(SYS / "eyes/materials" / asu["silma"])),
                                 ("hampaat", SYS / "teeth/teeth_base", m_kiilto("Hampaat", (.27, .235, .185), .45)),
                                 ("kieli", SYS / "tongue/tongue01", m_kiilto("Kieli", (.35, .10, .09), .3)),
                                 ("ripset", SYS / "eyelashes/eyelashes01", m_karva(SYS / "eyelashes/eyelashes01/eyelashes01.png", (.10, .055, .025))),
                                 ("kulmat", SYS / "eyebrows/eyebrow010", m_karva(SYS / "eyebrows/eyebrow010/eyebrow010.png", (.20, .105, .035)))):
            q = K.lue_vaate(kansio, self.v, self.painot)
            self.vaatteet.append(self._osa(nimi_, q, m, 0))
            self.kasvo_osat = getattr(self, "kasvo_osat", []) + [(self.vaatteet[-1], kansio)]
        if asu["reppu"]:
            self._reppu(asu["reppu"])
        self._ilmeet(k)
        h = np.load(K.KEHO / f"hius_{muoto}.npz")
        n = int(len(h["S"]) * hiukset)
        self.materiaalit["hius"] = m_hius()
        self.hius = _suortuvat(f"{self.nimi}_hius", h["S"][:n], (.00021 if muoto == "aikuinen" else .00017) / max(.2, hiukset) ** .5, self.materiaalit["hius"], len(TASOT), self.arm, h["sav"][:n])
        self.osat = [self.ob, self.hius, *self.vaatteet]

    # ----- rakennus -----
    def _tasoita(self, q, kierroksia=14):
        """Valmiin mallin omat poimut ja muhkurat pois: verkko siloitetaan kutistamatta (Taubin), reunat pysyvät, ja kangas jää aina irti ihosta."""
        n = len(q["v"])
        E = {}
        for f in q["F"]:
            for a, b in zip(f, f[1:] + f[:1]):
                E[min(a, b), max(a, b)] = E.get((min(a, b), max(a, b)), 0) + 1
        e, kerta = np.array(list(E)), np.array(list(E.values()))
        reuna = np.zeros(n, bool)
        reuna[e[kerta == 1].ravel()] = True
        for lam in (.55, -.57) * kierroksia:
            S, k = np.zeros((n, 3)), np.zeros(n)
            for a, b in ((0, 1), (1, 0)):
                ok = ~reuna[e[:, a]] | (kerta == 1)                                          # reunan kärki seuraa vain reunaa
                np.add.at(S, e[ok, a], q["v"][e[ok, b]])
                np.add.at(k, e[ok, a], 1)
            q["v"] = q["v"] + lam * (S / np.maximum(k, 1)[:, None] - q["v"])

    def _kaulus(self, q, vara=.0075, nousu=.016):
        """Kaulus istuu kaulaa vasten ja nousee vähän: muuten sen ja kaulan väliin jää musta rako, josta näkee paidan sisään."""
        k, ko = K.VARTALO_N, self.ko
        A = self.luut["neck01"]["paa"]
        a = self.luut["head"]["paa"] - A
        a = a / np.linalg.norm(a)
        I = self.v[:k] - A
        sI = I @ a
        rI = np.linalg.norm(I - sI[:, None] * a, axis=1)
        ok = (rI < .13 * ko) & (sI > -.09 * ko) & (sI < .09 * ko)
        I, sI = I[ok], sI[ok]
        v = q["v"] - A
        s = v @ a
        d = v - s[:, None] * a
        rv = np.linalg.norm(d, axis=1)
        m = np.clip((s + .050 * ko) / (.045 * ko), 0, 1) * np.clip((.125 * ko - rv) / (.03 * ko), 0, 1)
        m = m * m * (3 - 2 * m)
        for i in np.flatnonzero(m > 0):
            si = s[i] + nousu * ko * m[i]
            g = np.exp(-((sI - si) / (.008 * ko)) ** 2) + 1e-9
            c = (I * g[:, None]).sum(0) / g.sum()
            c = c - (c @ a) * a
            e = d[i] - c
            l = np.linalg.norm(e) + 1e-9
            R = I - sI[:, None] * a - c
            rR = np.linalg.norm(R, axis=1)
            h = g * np.exp(((R @ e) / (rR * l + 1e-9) - 1) / .05)
            kohde = (rR * h).sum() / h.sum() + vara * ko
            v[i] = c + si * a + e / l * (l + (kohde - l) * m[i])
        q["v"] = v + A

    def _kauluksen_alla(self, q):
        """Kuinka syvällä kauluksen reunan alla kehon kärki on (m). Neuleen alla ei ole ihoa kuin kaistale kauluksen sisällä: käden noustessa hartian iho työntyi neuleen läpi viiltona."""
        ko, n = self.ko, len(self.v)
        A = self.luut["neck01"]["paa"]
        a = self.luut["head"]["paa"] - A
        a = a / np.linalg.norm(a)
        e1 = np.cross(a, [0, 0, 1.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(a, e1)
        E = {}
        for f in q["F"]:
            for x, y in zip(f, f[1:] + f[:1]):
                E[min(x, y), max(x, y)] = E.get((min(x, y), max(x, y)), 0) + 1
        r = q["v"][np.unique([k for k, m in E.items() if m == 1])] - A
        r = r[(np.linalg.norm(r - (r @ a)[:, None] * a, axis=1) < .13 * ko) & (np.abs(r @ a) < .12 * ko)]
        kul = np.arctan2(r @ e2, r @ e1)
        i = np.argsort(kul)
        kul, reuna = kul[i], (r @ a)[i]

        def syvyys(v):
            d = v - A
            s = np.interp(np.arctan2(d @ e2, d @ e1), kul, reuna, period=2 * np.pi) - d @ a
            return np.where((np.linalg.norm(d - (d @ a)[:, None] * a, axis=1) < .24 * ko) & (d @ a > -.20 * ko), s, -1.0)      # hartiat ja kaula; muusta huolehtii _alla
        y = syvyys(q["v"])
        q["kaulus"] = np.where(y > -.004 * ko, np.clip((.022 * ko - y) / (.010 * ko), 0, 1), 0)      # reunasta 12 mm täysi ote, 22 mm kohdalla nolla
        s = syvyys(self.v)
        s[K.VARTALO_N:] = -1
        return s[:n]

    def _neulekuvio(self, q):
        """Neuleen suunnat joka kärkeen: kulma ja matka vartalon ja hihan ympäri. Varjostin tekee niistä resorin, joten kyljet kulkevat vartaloa ja hihaa pitkin eivätkä veny."""
        v, j, ko = q["v"], self.luut, self.ko
        c0, c1 = j["spine05"]["paa"], j["neck01"]["paa"]
        z = np.interp(v[:, 1], [c0[1], j["spine01"]["paa"][1], c1[1]], [c0[2] + .01, .02 * ko, c1[2]])
        kul = np.arctan2(v[:, 0], v[:, 2] - z)
        q["ymp_v"] = np.column_stack([np.cos(kul), np.sin(kul), v[:, 1]])
        H_, paino = np.zeros((len(v), 3)), np.zeros(len(v))
        for p in "LR":
            A = np.array([j[f"{n}.{p}"]["paa"] for n in ("shoulder01", "upperarm01", "lowerarm01", "wrist")])
            m = v[:, 0] > 0 if p == "L" else v[:, 0] <= 0
            pit, matka = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))], None
            paras = np.full(len(v), 9.0)
            for i in range(3):
                d = A[i + 1] - A[i]
                l = np.linalg.norm(d)
                d = d / l
                t = (v - A[i]) @ d
                t = np.clip(t, 0 if i else -.2, l if i < 2 else l + .1)
                r = v - A[i] - t[:, None] * d
                et = np.linalg.norm(r, axis=1)
                e1 = np.array([0, 0, 1.0]) - d * d[2]
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(d, e1)
                ok = m & (et < paras)
                k = np.arctan2(r @ e2, r @ e1)
                H_[ok] = np.column_stack([np.cos(k), np.sin(k), pit[i] + t])[ok]
                paras = np.where(ok, et, paras)
            # raglansauma: kainalosta kaulukseen
            ka, kn = np.array([.175, 1.30]) * ko, np.array([.075, c1[1] / ko + .005]) * ko
            x, y = np.abs(v[:, 0]), v[:, 1]
            n_ = np.array([kn[1] - ka[1], ka[0] - kn[0]])
            n_ = n_ / np.linalg.norm(n_)
            et = (np.column_stack([x, y]) - ka) @ n_
            et = np.where(y < ka[1], x - ka[0] - .35 * (ka[1] - y), et)
            paino = np.where(m, .5 + np.clip(et / (.12 * ko), -.5, .5), paino)
        q["ymp_h"], q["hiha"] = H_, paino

    def _resori(self, q, vara=.0075, pituus=.085):
        """Hihansuu kapenee ranteeseen niin kuin neuleen resori: muuten se on leveä tyhjä putki, josta käsi törröttää."""
        k, j, ko = K.VARTALO_N, self.luut, self.ko
        for p in "LR":
            W = j[f"wrist.{p}"]["paa"]
            a = W - j[f"lowerarm02.{p}"]["paa"]
            a = a / np.linalg.norm(a)
            e1 = np.cross(a, [0, 1.0, 0])
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(a, e1)
            luut_ = [n for n in self.painot if n.endswith(f".{p}") and n.startswith(("lowerarm", "wrist", "metacarpal"))]
            w = np.zeros(k)
            for n in luut_:
                for i, x in self.painot[n]:
                    if i < k:
                        w[i] += x
            I = self.v[:k][w > .7] - W                                                      # käsivarren iho ilman sormia
            sI = I @ a
            v = q["v"] - W
            s = v @ a
            lah = (np.linalg.norm(v - s[:, None] * a, axis=1) < .11 * ko) & (s > -.20 * ko) & (s < .10 * ko)
            if not lah.any():
                continue
            paa, juuri, loppu = s[lah].max(), -.10 * ko, .010 * ko                         # hiha päättyy ranteen taipeeseen eikä kämmenselän päälle: taipuva käsi työntyisi sen läpi
            if paa > loppu:
                uusi_s = np.where(s > juuri, juuri + (s - juuri) * (loppu - juuri) / (paa - juuri), s)
                v[lah] += ((uusi_s - s)[:, None] * a)[lah]
                s, paa = v @ a, loppu
            nr = [q["nimet"].index(f"{n}.{p}") for n in ("lowerarm02", "wrist")] if all(f"{n}.{p}" in q["nimet"] for n in ("lowerarm02", "wrist")) else None
            if nr:                                                                          # resori kulkee kyynärvarren mukana ja vain puolittain käden
                u = .45 * np.clip((s + .030 * ko) / (.040 * ko), 0, 1)
                for i in np.flatnonzero(lah & (s > -.045 * ko)):
                    q["j"][i], q["w"][i] = 0, 0
                    q["j"][i][:2], q["w"][i][:2] = nr, (1 - u[i], u[i])
            m = np.clip((s - (paa - pituus * ko)) / (.6 * pituus * ko), 0, 1)
            m = m * m * (3 - 2 * m) * lah
            for i in np.flatnonzero(m > 0):
                g = np.exp(-((sI - s[i]) / (.010 * ko)) ** 2) + 1e-9
                c = (I * g[:, None]).sum(0) / g.sum()                                       # ihon poikkileikkauksen keskikohta
                c = c - (c @ a - s[i]) * a
                d = v[i] - c
                r = np.linalg.norm(d) + 1e-9
                R = I - c - ((I - c) @ a)[:, None] * a
                rI = np.linalg.norm(R, axis=1)
                ku = (R @ d) / (rI * r + 1e-9)
                h = g * np.exp((ku - 1) / .06)
                kohde = (rI * h).sum() / h.sum() + vara * ko
                v[i] = c + d / r * (r + (kohde - r) * m[i])
            q["v"] = v + W

    @staticmethod
    def _normaalit(q):
        n = np.zeros_like(q["v"])
        for f in q["F"]:
            a, b, c = q["v"][f[0]], q["v"][f[1]], q["v"][f[2]]
            n[f] += np.cross(b - a, c - a)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

    @staticmethod
    def _leikkaa(q, ehto):
        """Jättää tahot, joiden keskipiste täyttää ehdon, ja poistaa irralliset kärjet."""
        c = np.array([q["v"][f].mean(0) for f in q["F"]])
        ok = np.flatnonzero(ehto(c))
        q["F"], q["FU"] = [q["F"][i] for i in ok], [q["FU"][i] for i in ok]
        kay = np.unique(np.concatenate([np.array(f) for f in q["F"]]))
        u = -np.ones(len(q["v"]), int)
        u[kay] = np.arange(len(kay))
        q["v"], q["j"], q["w"] = q["v"][kay], q["j"][kay], q["w"][kay]
        q["F"] = [[int(u[a]) for a in f] for f in q["F"]]

    @staticmethod
    def _lyhenna(q, y):
        """Lahkeet poikki korkeudelta y (lepoasento): alapuoliset tahot pois, reuna suoraksi."""
        ok = [i for i, f in enumerate(q["F"]) if q["v"][f, 1].max() > y]
        q["F"], q["FU"] = [q["F"][i] for i in ok], [q["FU"][i] for i in ok]
        q["v"][:, 1] = np.maximum(q["v"][:, 1], y)

    def _alla(self):
        """Kehon kärjet, jotka jäävät aina vaatteen alle, luiden mukaan: jalat, vartalo ja käsivarret; kaula, V-aukko, ranteet ja nilkat jäävät."""
        v, j = self.v[:K.VARTALO_N], self.luut
        nimet = list(self.painot)
        W = np.zeros((len(v), len(nimet)))
        for i, l in enumerate(nimet):
            for a, p in self.painot[l]:
                if a < len(v):
                    W[a, i] = p
        luu = np.array(nimet)[W.argmax(1)]
        ko = v[:, 1].max() / 1.747
        niska = j["neck01"]["paa"]
        out = np.zeros(len(v), bool)
        jalka = np.array([l.startswith(("upperleg", "lowerleg", "pelvis", "root", "spine05")) for l in luu])
        out |= jalka | (v[:, 1] < .30 * ko)
        kasi = np.array([l.startswith(("upperarm", "lowerarm")) for l in luu])
        ranne = np.minimum(*[np.linalg.norm(v - j[f"wrist.{p}"]["paa"], axis=1) for p in "LR"])
        out |= kasi & (ranne > .085 * ko)
        vart = np.array([l.startswith(("spine0", "breast", "clavicle", "shoulder")) for l in luu])
        aukko = (v[:, 2] > niska[2] - .02) & (np.abs(v[:, 0]) < .13 * ko) & (v[:, 1] > niska[1] - .27 * ko)
        out |= (vart | (np.abs(v[:, 0]) < .2 * ko)) & (v[:, 1] < niska[1] - .035 * ko)
        out |= vart & (np.hypot(v[:, 0] - niska[0], v[:, 2] - niska[2]) > .080 * ko) & (v[:, 1] < niska[1] + .03 * ko)      # hartian kukkula: käden noustessa iho tuli neuleen läpi
        return set(np.flatnonzero(out).tolist())

    def _luusto(self):
        arm = bpy.data.armatures.new(f"{self.nimi}_luut")
        self.arm = bpy.data.objects.new(f"{self.nimi}_luut", arm)
        bpy.context.scene.collection.objects.link(self.arm)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, d in self.luut.items():
            b = arm.edit_bones.new(n)
            b.head, b.tail = Vector(C @ d["paa"]), Vector(C @ d["loppu"])
            if d["vanh"]:
                b.parent = arm.edit_bones[d["vanh"]]
        p = C @ self.luut["head"]["paa"]
        for t in range(len(TASOT)):
            b = arm.edit_bones.new(f"hius{t}")
            b.head, b.tail = tuple(p), tuple(p + np.array([0, 0, .1]))
        bpy.ops.object.mode_set(mode="OBJECT")
        self.lepo = {n: np.array(arm.bones[n].matrix_local)[:3, :3] for n in self.luut}
        self.hius_lepo = np.array(arm.bones["hius0"].matrix_local)[:3, :3]
        self.hius_paa = p

    @staticmethod
    def _attr(me, nimi, x, tyyppi="FLOAT"):
        a = me.attributes.new(nimi, tyyppi, "POINT")
        a.data.foreach_set("vector" if tyyppi == "FLOAT_VECTOR" else "value", np.asarray(x, np.float32).ravel())

    def _luuta_pitkin(self, ob, tarkkuus):
        a = ob.modifiers.new("Luusto", "ARMATURE")
        a.object, a.use_deform_preserve_volume = self.arm, True
        ob.parent = self.arm
        if tarkkuus:
            s = ob.modifiers.new("Pehmennys", "SUBSURF")
            s.levels = s.render_levels = tarkkuus

    def _osa(self, nimi, q, mat, tarkkuus):
        me = bpy.data.meshes.new(f"{self.nimi}_{nimi}")
        me.from_pydata([tuple(p) for p in q["v"] @ C.T], [], q["F"])
        uvl = me.uv_layers.new(name="UV")
        if len(q["vt"]):
            uvl.data.foreach_set("uv", q["vt"][np.concatenate([np.array(f) for f in q["FU"]])].astype(np.float32).ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(q["F"]), bool))
        self._attr(me, "lepo", q["v"], "FLOAT_VECTOR")
        for n_ in ("ymp_v", "ymp_h"):
            if n_ in q:
                self._attr(me, n_, q[n_], "FLOAT_VECTOR")
        if "hiha" in q:
            self._attr(me, "hiha", q["hiha"])
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"{self.nimi}_{nimi}", me)
        bpy.context.scene.collection.objects.link(ob)
        g = {}
        for i in range(len(q["v"])):
            for j, w in zip(q["j"][i], q["w"][i]):
                if w > .004:
                    g.setdefault(j, []).append((i, float(w)))
        for j, l in g.items():
            vg = ob.vertex_groups.new(name=q["nimet"][j])
            for i, w in l:
                vg.add([i], w, "REPLACE")
        if "kaulus" in q:
            g_ = ob.vertex_groups.new(name="_kaulus")
            for i in np.flatnonzero(q["kaulus"] > .01):
                g_.add([int(i)], float(q["kaulus"][i]), "REPLACE")
        self._luuta_pitkin(ob, tarkkuus)
        if nimi == "neule":                                                                # neule laskeutuu hartioilta ja kainaloista pehmeästi: tilavuutta säilyttävä taivutus teki hartioista pallot
            import os
            ob.modifiers["Luusto"].use_deform_preserve_volume = os.environ.get("NDQ", "0") == "1"
            if os.environ.get("NCS", "1") == "1":
                c = ob.modifiers.new("Laskos", "CORRECTIVE_SMOOTH")
                c.factor, c.iterations, c.smooth_type, c.rest_source = .5, int(os.environ.get("NIT", "8")), "LENGTH_WEIGHTED", "ORCO"
                while ob.modifiers.find("Laskos") > ob.modifiers.find("Luusto") + 1:
                    with bpy.context.temp_override(object=ob):
                        bpy.ops.object.modifier_move_up(modifier="Laskos")
        return ob

    def _keho(self, k, asu, piilo, tarkkuus):
        F = k["tahot"][k["ryhma"] == "body"]
        FU = k["tahot_uv"][k["ryhma"] == "body"]
        P = np.zeros(len(self.v) + 1, bool)
        P[[i for i in piilo if i < len(self.v)]] = True
        ok = ~(P[F] | (F < 0)).all(1)
        ok = ~np.array([all(P[a] for a in f if a >= 0) for f in F])
        F, FU = F[ok], FU[ok]
        kay = np.unique(F[F >= 0])
        self.kay = kay
        u = -np.ones(len(self.v), int)
        u[kay] = np.arange(len(kay))
        v = self.v[kay]
        me = bpy.data.meshes.new(f"{self.nimi}_keho")
        me.from_pydata([tuple(p) for p in v @ C.T], [], [[int(u[a]) for a in f if a >= 0] for f in F])
        uvl = me.uv_layers.new(name="UV")
        uvl.data.foreach_set("uv", k["vt"][np.concatenate([[a for a in f if a >= 0] for f in FU])].ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        self._attr(me, "lepo", v, "FLOAT_VECTOR")
        ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        q = 0
        for p in "LR":
            for n, r in ((f"finger1-2.{p}", .02), (f"finger2-1.{p}", .022), (f"finger3-1.{p}", .022), (f"finger4-1.{p}", .022), (f"finger5-1.{p}", .02)):
                q = q + np.exp(-((v - self.luut[n]["paa"]) ** 2).sum(1) / (r * ko) ** 2)
        paa = self.v[:K.VARTALO_N]
        nena = paa[(np.abs(paa[:, 0]) < .02) & (paa[:, 1] > .86 * paa[:, 1].max())]
        nena = nena[np.argmax(nena[:, 2])]
        q = q + 1.0 * np.exp(-((v - nena) ** 2).sum(1) / (.024 * ko) ** 2) + (.8 if self.muoto == "lapsi" else .35) * sum(np.exp(-((v - (nena + np.array([sx * .043, .008, -.02]) * ko)) ** 2).sum(1) / (.022 * ko) ** 2) for sx in (-1, 1))
        self._attr(me, "puna", np.clip(q, 0, 1))
        kam = kammenkuva(self.luut) if self.muoto == "aikuinen" else None
        if kam:                                                                             # kämmenen puoli: lepoasennon normaali, vain kädessä
            nr = np.zeros((len(self.v), 3))
            T_ = k["tahot"][k["ryhma"] == "body"]
            a_, b_, c_ = (self.v[T_[:, q]] for q in (0, 1, 2))
            nn = np.cross(b_ - a_, c_ - a_)
            for q in (0, 1, 2):
                np.add.at(nr, T_[:, q], nn)
            nr = nr[kay] / (np.linalg.norm(nr[kay], axis=1, keepdims=True) + 1e-12)
            pe = np.where(v[:, :1] < 0, -1.0, 1.0) * np.array([1.0, 0, 0]) + np.array([0, 1.0, 1.0])
            x = np.clip(((nr * pe) @ kam[4] - .05) / .45, 0, 1)
            et = ((v * pe) - kam[1]) @ kam[3]
            si_ = np.linalg.norm((v * pe) - kam[1], axis=1)
            self._attr(me, "kammen", x * x * (3 - 2 * x) * np.clip((et + .016) / .010, 0, 1) * (si_ < .24))
        S = np.load(K.KEHO / f"hius_{self.muoto}.npz")["S"][:, 0]                                # päänahka hiusten juurien kohdalla hiusten väriseksi: muuten se kuultaa kaljuna laikkuna läpi
        ln = np.zeros(len(v))
        for i in np.flatnonzero(v[:, 1] > self.luut["head"]["paa"][1]):
            ln[i] = np.clip((((S - v[i]) ** 2).sum(1) < (.013 * ko) ** 2).sum() / 10.0, 0, 1)
        self._attr(me, "paanahka", ln)
        self.materiaalit["iho"] = m_iho(asu["iho"], self.muoto, kam)
        me.materials.append(self.materiaalit["iho"])
        self.ob = bpy.data.objects.new(f"{self.nimi}_keho", me)
        bpy.context.scene.collection.objects.link(self.ob)
        for n, w in self.painot.items():
            if n in self.luut:
                g = self.ob.vertex_groups.new(name=n)
                for i, p in w:
                    if u[i] >= 0:
                        g.add([int(u[i])], p, "REPLACE")
        self._luuta_pitkin(self.ob, tarkkuus)

    def saada(self, nimi, x):
        """Säätö (marka, polya) kaikkiin materiaaleihin, joissa se on."""
        for m in self.materiaalit.values():
            n = m.node_tree.nodes.get(nimi)
            if n:
                n.outputs[0].default_value = float(x)

    # ----- vaatteet oikeana kankaana -----
    def kangas(self, alku, loppu, laatu=6):
        """Takki lasketaan kankaana kehon, housujen ja repun päälle ruudut alku..loppu (esirulla lepoasennosta mukana)."""
        d = {o.name.split("_", 1)[1]: o for o in self.vaatteet}
        takki = d.get("huppari") or d.get("neule")
        # törmäyspinta: koko keho hieman paksunnettuna, jalat housujen paksuudella
        me = bpy.data.meshes.new(self.nimi + "_tormays")
        k = K.lue_keho(self.muoto)
        F = k["tahot"][k["ryhma"] == "body"]
        v = self.v[:K.VARTALO_N]
        me.from_pydata([tuple(p) for p in v @ C.T], [], [[int(a) for a in f if a >= 0] for f in F if max(f) < K.VARTALO_N])
        me.update()
        nr = np.empty(len(v) * 3, np.float32)
        me.vertices.foreach_get("normal", nr)
        y = v[:, 1] / self.ko
        paks = np.interp(y, [.0, .55, .72, .90, 1.02, 1.2, 1.5], [.012, .013, .022, .022, .016, .005, .003])
        me.vertices.foreach_set("co", (v @ C.T + nr.reshape(-1, 3) * paks[:, None]).astype(np.float32).ravel())
        tor = bpy.data.objects.new(self.nimi + "_tormays", me)
        bpy.context.scene.collection.objects.link(tor)
        for n, w in self.painot.items():
            if n in self.luut:
                g = tor.vertex_groups.new(name=n)
                for i, p in w:
                    if i < len(v):
                        g.add([i], p, "REPLACE")
        self._luuta_pitkin(tor, 0)
        tor.hide_render = True
        self.tor = tor
        for o, ulko in ((tor, .004), (d.get("reppu"), .003)):
            if o:
                c = o.modifiers.new("Tormays", "COLLISION")
                c.settings.thickness_outer, c.settings.thickness_inner, c.settings.cloth_friction = ulko, .02, 12
        # kiinni: olkapäiden harja ja niska; muu vapaata
        co = np.empty(len(takki.data.vertices) * 3, np.float32)
        takki.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        nk = C @ self.luut["neck01"]["paa"]
        r = np.linalg.norm((co - nk)[:, :2], axis=1)
        pin = np.clip(1 - (r - .085 * self.ko) / (.05 * self.ko), 0, 1) * (co[:, 2] > nk[2] - .10 * self.ko)
        # hihansuut pysyvät ranteessa
        for p in "LR":
            q = C @ self.luut[f"wrist.{p}"]["paa"]
            pin = np.maximum(pin, .85 * np.clip(1 - (np.linalg.norm(co - q, axis=1) - .045 * self.ko) / (.03 * self.ko), 0, 1))
        # hihat kulkevat luuston mukana (sama painotus kuin iholla, joten käsi ei voi karata hihasta); vapaana vain vartalo ja helma
        x_ = np.abs(co[:, 0]) / self.ko
        x0 = np.interp(co[:, 2] / self.ko, [1.20, 1.32], [.215, .150])                        # lantiolla helma pysyy vapaana
        pin = np.maximum(pin, np.clip((x_ - x0) / .055, 0, 1))
        # vartalo seuraa kehoa pehmeästi ja helma tiukemmin: neule elää mutta ei nouse eikä jätä vyötäröä paljaaksi
        zh = co[:, 2] / self.ko
        pin = np.maximum(pin, np.interp(zh, [zh.min() + .02, zh.min() + .14], [.62, .34]))
        g = takki.vertex_groups.new(name="_kiinni")
        for i in np.flatnonzero(pin > .01):
            g.add([int(i)], float(pin[i]), "REPLACE")
        m = takki.modifiers.new("Kangas", "CLOTH")
        while takki.modifiers.find("Kangas") > takki.modifiers.find("Luusto") + 1:
            with bpy.context.temp_override(object=takki):
                bpy.ops.object.modifier_move_up(modifier="Kangas")
        c = m.settings
        c.quality, c.mass, c.air_damping = laatu, .35, 1.5
        c.tension_stiffness, c.compression_stiffness = 22, 9
        c.shear_stiffness, c.bending_stiffness = 6, .35
        c.tension_damping = c.compression_damping = c.shear_damping = 12
        c.bending_damping = .8
        c.vertex_group_mass, c.pin_stiffness = "_kiinni", 4.0
        c.time_scale = 1.0
        x = m.collision_settings
        x.collision_quality, x.distance_min, x.use_self_collision = 3, .005, False
        m.point_cache.frame_start, m.point_cache.frame_end = alku, loppu
        takki.cycles.use_motion_blur, takki.cycles.use_deform_motion = True, False      # kangas lasketaan kokonaisille ruuduille; sumennus vain hahmon kulusta
        # laskettu kangas painuu rinnan alta teräväksi poikkisaumaksi: rinnus ja selkä silitetään laskun jälkeen
        gs = takki.vertex_groups.new(name="_silea")
        wv = np.clip((.185 - np.abs(co[:, 0]) / self.ko) / .05, 0, 1) * np.clip((zh - zh.min() - .02) / .06, 0, 1) * np.clip((1.40 - zh) / .08, 0, 1)
        for i in np.flatnonzero(wv > .01):
            gs.add([int(i)], float(wv[i]), "REPLACE")
        si = takki.modifiers.new("Siloitus", "SMOOTH")
        si.factor, si.iterations, si.vertex_group = .5, 9, "_silea"
        while takki.modifiers.find("Siloitus") > takki.modifiers.find("Kangas") + 1:
            with bpy.context.temp_override(object=takki):
                bpy.ops.object.modifier_move_up(modifier="Siloitus")
        self.takki = takki

    # ----- huivi ja reppu -----
    def _lahipainot(self, P, rajaa=None):
        """Luupainot lähimmästä kehon kärjestä (P kehon akseleissa)."""
        v = self.v[:K.VARTALO_N]
        nimet = list(self.painot)
        if not hasattr(self, "_W"):
            self._W = np.zeros((len(v), len(nimet)), np.float32)
            for i, l in enumerate(nimet):
                for a, p in self.painot[l]:
                    if a < len(v):
                        self._W[a, i] = p
        W = self._W.copy()
        if rajaa:
            ok = np.array([l in rajaa for l in nimet])
            W[:, ~ok] = 0
        ix = np.array([np.argmin(((v - p) ** 2).sum(1) + 9 * (W.sum(1) < .2)) for p in P])
        w = W[ix]
        j = np.argsort(-w, 1)[:, :4]
        q = np.take_along_axis(w, j, 1)
        return j, q / (q.sum(1, keepdims=True) + 1e-9), nimet

    def _reppu(self, koko):
        """Okrankeltainen reppu: pyöristetty säkki, läppä, tasku ja kaksi olkahihnaa, jotka myötäilevät olkapäitä."""
        ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        vv = self.v[:K.VARTALO_N]
        sel = vv[(np.abs(vv[:, 0]) < .05 * ko) & (np.abs(vv[:, 1] - self.luut["spine02"]["paa"][1]) < .08 * ko)]
        zs = sel[:, 2].min()
        yk = self.luut["spine02"]["paa"][1] - .015 * ko
        k = koko if koko < 1 else 1.0
        w, h, d = .155 * (ko if koko >= 1 else ko * 1.30), .215 * (ko if koko >= 1 else ko * 1.30), .080 * (ko if koko >= 1 else ko * 1.30)
        V, F, UV = [], [], []
        def sakki(c, w, h, d, nu=28, nv=18, e=.42):
            n0 = len(V)
            for i in range(nv + 1):
                t = -np.pi / 2 + np.pi * i / nv
                for jn in range(nu):
                    a = 2 * np.pi * jn / nu
                    sg = lambda x, p: np.sign(x) * abs(x) ** p
                    V.append(c + np.array([w * sg(np.cos(t), e) * sg(np.cos(a), e), h * sg(np.sin(t), e * 1.1), d * sg(np.cos(t), e) * sg(np.sin(a), e * 1.2)]))
                    UV.append((jn / nu, i / nv))
            for i in range(nv):
                for jn in range(nu):
                    F.append([n0 + i * nu + jn, n0 + i * nu + (jn + 1) % nu, n0 + (i + 1) * nu + (jn + 1) % nu, n0 + (i + 1) * nu + jn])
        c = np.array([0, yk, zs - d * .92 - .040 * ko])
        sakki(c, w, h, d)
        sakki(c + np.array([0, -h * .42, -d * .80]), w * .72, h * .40, d * .50)                    # tasku
        sakki(c + np.array([0, h * .70, -d * .10]), w * 1.03, h * .36, d * 1.08, e=.5)              # läppä
        n_sakki = len(V)
        self.hihna_rata, self.hihna_ulos, self.hihna_sivu, self.hihna_luu = [], [], [], []
        for sx in (-1, 1):                                                                          # hihnat
            # selästä olan yli rinnalle, siitä kylkeä pitkin kainalon alta takaisin repun alareunaan
            pis = []
            ol = self.luut["shoulder01.L"]["paa"]
            for q in np.linspace(0, 1, 44):
                if q < .52:
                    a = q / .52
                    x = sx * np.interp(a, [0, .45, 1], [.078, .105, .122]) * ko
                    y = np.interp(a, [0, .30, .50, .70, 1], [yk + h * .62, ol[1] + .045 * ko, ol[1] + .075 * ko, ol[1] + .035 * ko, ol[1] - .10 * ko])
                    z = np.interp(a, [0, .30, .50, .70, 1], [zs - .01, zs * .55, .010 * ko, .075 * ko, .110 * ko])
                else:
                    a = (q - .52) / .48
                    fi = np.radians(np.interp(a, [0, .35, .7, 1], [47, 72, 112, 142]))
                    y = np.interp(a, [0, .5, 1], [ol[1] - .10 * ko, yk - h * .30, yk - h * .62])
                    x, z = sx * .165 * ko * np.sin(fi), .150 * ko * np.cos(fi) + .01
                pis.append([x, y, z])
            pis = np.array(pis)
            for _ in range(5):
                pis[1:-1] = (pis[:-2] + 2 * pis[1:-1] + pis[2:]) / 4
            T = np.gradient(pis, axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True)
            kesk_ = np.stack([.55 * pis[:, 0] * (pis[:, 1] > ol[1] - .06 * ko), np.minimum(pis[:, 1], ol[1] - .02 * ko), np.zeros(len(pis))], 1)
            ul = pis - kesk_
            S = np.cross(T, ul)
            S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
            ul /= np.linalg.norm(ul, axis=1, keepdims=True) + 1e-9
            self.hihna_rata.append(pis @ C.T)
            self.hihna_ulos.append(ul @ C.T)
            self.hihna_sivu.append(S @ C.T)
            self.hihna_luu.append(np.exp(-((np.linspace(0, 1, len(pis)) - .38) / .3) ** 2))
        P = np.array(V)
        j, w_, nimet = self._lahipainot(P, {"spine01", "spine02", "clavicle.L", "clavicle.R", "shoulder01.L", "shoulder01.R", "spine03"})
        i2 = nimet.index("spine02")
        j[:n_sakki, 0], w_[:n_sakki] = i2, [1, 0, 0, 0]
        m, s, ulos = uusi("Reppu")
        p = s.attr("lepo")
        uv = s.n("ShaderNodeUVMap", ulos="UV")
        kan = s.m("MULTIPLY", s.n("ShaderNodeTexWave", {"Vector": p, "Scale": 260, "Distortion": .4}, "Fac", bands_direction="X"), s.n("ShaderNodeTexWave", {"Vector": p, "Scale": 260, "Distortion": .4}, "Fac", bands_direction="Y"))
        kul = s.kohina(p, 16, 6, .65)
        ma, po = s.arvo("marka", 0), s.arvo("polya", 0)
        v = s.vari(s.ala(kul, .3, .75), (.40, .185, .022), (.66, .36, .065))
        v = s.vari(s.m("MULTIPLY", s.ala(kul, .45, .8), po), v, (.32, .30, .28))
        v = s.vari(ma, v, s.v("MULTIPLY", v, (.5, .48, .45)))
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .82, "Sheen Weight": .2, "Specular IOR Level": .25, "Normal": s.kuoppa(s.m("ADD", s.m("MULTIPLY", kan, .35), s.kohina(p, 38, 5)), .55, .006)})
        s.t.links.new(b.outputs[0], ulos.inputs[0])
        self.materiaalit["reppu"] = m
        self.reppu = self._osa("reppu", dict(v=P, F=F, FU=F, vt=np.array(UV), j=j, w=w_, nimet=nimet), m, 1)
        self.vaatteet.append(self.reppu)

    # ----- ilmeet -----
    def _ilmeet(self, k):
        """Jokainen kasvolihas muotoavaimeksi: iho, ripset, kulmat ja silmät liikkuvat yhdessä."""
        self.yksikot = {}
        ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        lap = self.v[:K.VARTALO_N, 1]
        paan_koko = (self.luut["head"]["loppu"] - self.luut["head"]["paa"])
        for f in sorted(K.KEHO.glob("ilme_*.target")):
            d = np.zeros_like(self.v)
            for r in open(f):
                if r[0] != "#" and r.strip():
                    a = r.split()
                    d[int(a[0])] = [float(x) * .1 for x in a[1:4]]
            if self.muoto == "lapsi":
                d *= .82
            self.yksikot[f.stem[5:]] = d
        obt = [(self.ob, None)] + self.kasvo_osat
        for ob, kansio in obt:
            pohja = self.v[self.kay] if kansio is None else K.lue_vaate(kansio, self.v, self.painot)["v"]
            ob.shape_key_add(name="Basis", from_mix=False)
            for n, d in self.yksikot.items():
                uusi_ = (self.v + d)[self.kay] if kansio is None else K.lue_vaate(kansio, self.v + d, self.painot)["v"]
                e = uusi_ - pohja
                if np.abs(e).max() < 2e-5:
                    continue
                sk = ob.shape_key_add(name=n, from_mix=False)
                sk.slider_max, sk.slider_min = 2.0, -1.0
                sk.data.foreach_set("co", ((pohja + e) @ C.T).astype(np.float32).ravel())
        self.kasvot = [ob for ob, _ in obt]

    def ilmeile(self, ruudut, t, ilme, raaputus=1, raapays=True):
        """ilme: funktio t -> {ilmeen nimi: 0..1}. Räpäytykset lisätään itsestään (3-5 s välein), paitsi raapays=False."""
        P = {n: np.zeros(len(t)) for n in self.yksikot}
        for i, x in enumerate(t):
            for nimi, w in ilme(x).items():
                for y, p in ILMEET[nimi]:
                    P[y][i] += w * p
        if raapays:
            r = np.random.default_rng(int(abs(t[0]) * 10) + raaputus)
            x = t[0] + r.uniform(.6, 2.2)
            while x < t[-1]:
                k = np.clip(1 - np.abs((t - x) / np.where(t < x, .07, .13)), 0, 1)
                for y in ("eye-left-closure", "eye-right-closure"):
                    P[y] = np.maximum(P[y], k * 1.0)
                x += r.uniform(2.4, 5.2)
        # elävä ilme: lihakset eivät ole koskaan täysin paikallaan eivätkä täysin symmetrisiä, ja hengitys näkyy sieraimissa ja huulissa
        q = np.random.default_rng(int(abs(t[0]) * 7) + 3)
        ko = lambda ta, vo: vo * sum(np.sin(t * ta * z + q.uniform(0, 6.28)) / z ** .5 for z in (1.0, 1.73, 2.9)) / 1.9
        for n in P:
            if n.startswith(("eyebrows", "mouth", "nose")):
                P[n] = P[n] * (1 + ko(1.5, .16) + (.07 if "left" in n else -.05 if "right" in n else 0))
        he = .5 + .5 * np.sin(t * 2 * np.pi / 2.7)
        for n, x in (("eyebrows-left-down", ko(.9, .07)), ("eyebrows-right-down", ko(.8, .07)), ("eyebrows-left-inner-up", ko(.7, .06)), ("eyebrows-right-inner-up", ko(.75, .06)),
                     ("nose-left-dilatation", .16 * he), ("nose-right-dilatation", .16 * he), ("mouth-parling", .05 * he + ko(1.1, .02))):
            if n in P:
                P[n] = np.maximum(P[n] + x, 0)
        for ob in self.kasvot:
            sk = ob.data.shape_keys
            for kb in sk.key_blocks[1:]:
                kb.value = 0.0
            a = bpy.data.actions.new(ob.name + "_ilme")
            sk.animation_data_create()
            for n in P:
                if n in sk.key_blocks and np.abs(P[n]).max() > 1e-4:
                    self._kayra(a, f'key_blocks["{n}"].value', ruudut, P[n][:, None], yksi=True)
            sk.animation_data.action = a
            if hasattr(a, "slots") and len(a.slots):
                sk.animation_data.action_slot = a.slots[0]

    # ----- liike -----
    def esirulla(self, e, m=34):
        """Lisää alkuun m ruutua, joissa hän siirtyy lepoasennosta ensimmäiseen asentoon: kangas asettuu ilman läpimenoa."""
        T = K.taydenna(self.luut, e.G, e.n)
        f = e.G["spine05"][0] @ np.array([0, 0, 1.0])
        Y = K_Ry(math.atan2(f[0], f[2]))
        w = np.linspace(0, 1, m + 1)[:-1]
        w = np.clip((w - .12) / .70, 0, 1)
        w = w * w * (3 - 2 * w)
        G = {}
        for l in e.G:
            A = Y[None] * (1 - w)[:, None, None] + e.G[l][:1] * w[:, None, None]
            U, _, V = np.linalg.svd(A)
            G[l] = np.concatenate([U @ V, e.G[l]])
        h0 = self.luut["root"]["paa"][1]
        L0 = e.L[0]
        L = np.stack([np.full(m, L0[0]), h0 * (1 - w) + L0[1] * w, np.full(m, L0[2])], 1)
        e.G, e.L, e.n = G, np.concatenate([L, e.L]), e.n + m
        dt = e.t[1] - e.t[0]
        e.t = np.concatenate([e.t[0] - dt * np.arange(m, 0, -1), e.t])
        return e

    def esita(self, e, ruudut, kourat=.3):
        """e: liike.Esitys. ruudut: Blenderin ruudut. kourat: sormien koukistus, luku tai (vasen, oikea) tai funktio t -> luku."""
        L = e.L + np.array([0, self.pohja, 0])
        G = K.taydenna(self.luut, e.G, len(ruudut))
        P = K.nivelet(self.luut, G, L)
        self.P = {k: p @ C.T for k, p in P.items()}
        self.Gb = {l: np.einsum("ij,njk,kl->nil", C, G[l], C.T) for l in self.luut}
        self.f0 = float(ruudut[0])
        n = len(ruudut)
        I = np.tile(np.eye(3), (n, 1, 1))
        a = bpy.data.actions.new(f"{self.nimi}_liike")
        self.arm.animation_data_create()
        # kantaja: koko hahmo kulkee luurangon paikan mukana, joten myös kankaan liike-epäterävyys seuraa häntä eikä maailmaa
        self.kantaja = self.P["root"] - self.P["root"][0] * 0 - (C @ self.luut["root"]["paa"])
        self._kayra(a, "location", ruudut, self.kantaja)
        for l, d in self.luut.items():
            q = d["vanh"]
            g, gp = self.Gb[l], self.Gb[q] if q else I
            if q is not None and (l not in e.G or np.abs(g - gp).max() < 1e-9):
                continue
            R = self.lepo[l]
            loc = np.einsum("ji,nkj,nkl,lm->nim", R, gp, g, R)
            self._kvkayra(a, l, ruudut, loc)
            if q is None:
                self._kayra(a, f'pose.bones["{l}"].location', ruudut, (self.P[l] - self.kantaja - C @ d["paa"]) @ R)
        self._hiukset(a, ruudut)
        self._sormet(a, ruudut, e.t, kourat, getattr(e, "ohjattu", {}))
        for nimi_, rv in getattr(e, "sormet", {}).items():            # laskettu ote (ote.py): kiinteät nivelkulmat
            rv = self.lepo[nimi_].T @ (C @ np.asarray(rv, float))
            ku = np.linalg.norm(rv) + 1e-12
            polku = f'pose.bones["{nimi_}"].rotation_quaternion'
            for i in range(4):
                fc = a.fcurves.find(polku, index=i)
                if fc:
                    a.fcurves.remove(fc)
            self.arm.pose.bones[nimi_].rotation_mode = "QUATERNION"
            self._kayra(a, polku, np.asarray(ruudut)[:1], np.concatenate([[np.cos(ku / 2)], np.sin(ku / 2) * rv / ku])[None])
        self.arm.animation_data.action = a
        if hasattr(a, "slots") and len(a.slots):
            self.arm.animation_data.action_slot = a.slots[0]

    def _kvkayra(self, a, l, ruudut, R):
        kv = np.array([Matrix(x.tolist()).to_quaternion() for x in R])
        for i in range(1, len(kv)):
            if kv[i] @ kv[i - 1] < 0:
                kv[i] = -kv[i]
        self.arm.pose.bones[l].rotation_mode = "QUATERNION"
        self._kayra(a, f'pose.bones["{l}"].rotation_quaternion', ruudut, kv)

    @staticmethod
    def _kayra(a, polku, ruudut, arvot, yksi=False):
        for i in range(arvot.shape[1]):
            f = a.fcurves.new(polku) if yksi else a.fcurves.new(polku, index=i)
            f.keyframe_points.add(len(ruudut))
            co = np.empty(2 * len(ruudut))
            co[0::2], co[1::2] = ruudut, arvot[:, i]
            f.keyframe_points.foreach_set("co", co)
            f.keyframe_points.foreach_set("interpolation", np.full(len(ruudut), 1))
            f.update()

    def _sormet(self, a, ruudut, t, kourat, ohjattu={}):
        for ip, p in enumerate("LR"):
            k = kourat[ip] if isinstance(kourat, (tuple, list)) else kourat
            e = np.array([k(x) for x in t]) if callable(k) else np.full(len(t), float(k))
            oh = np.asarray(ohjattu.get(p, np.zeros(1)), float)                              # vapaana roikkuva käsi on puoliksi koukussa; ohjattu käsi (ote, kasi) pysyy niin kuin otos määrää
            oh = np.concatenate([np.full(max(0, len(e) - len(oh)), oh[0]), oh])[-len(e):]
            vapaa = np.maximum(e, .50)
            e = e + (vapaa - e) * (1 - oh)
            harvat = slice(None) if callable(k) or np.ptp(e) > 1e-6 else slice(0, 1)
            m = 1 if p == "L" else -1
            j = self.luut
            sivu = j[f"finger2-1.{p}"]["paa"] - j[f"finger5-1.{p}"]["paa"]
            for s in range(1, 6):
                for o in range(1, 4):
                    n = f"finger{s}-{o}.{p}"
                    if n not in j:
                        continue
                    ak = sivu if s > 1 else np.array([0, -m * 1.0, .45])
                    ak = self.lepo[n].T @ (C @ (ak / np.linalg.norm(ak)))
                    if s > 1:
                        k_ = -m * np.radians(e * (78 if o == 2 else 60) * M.sormien_porras(e, s))
                    else:
                        k_ = m * np.radians(e * (10 if o == 1 else 32))
                    kv = np.stack([np.cos(k_ / 2), *(np.sin(k_ / 2) * ak[i] for i in range(3))], 1)
                    if s == 1:                   # nyrkissä peukalo taittuu sormien päälle (kulmat laskettu luuston mitoista)
                        rv = np.array(PEUKALO[o - 1]) * [1, m, m]
                        rv = self.lepo[n].T @ (C @ rv)
                        x = np.clip((e - .55) / .40, 0, 1)
                        x = np.maximum(x, .34 + .22 * np.clip((e - .30) / .20, 0, 1)) if not getattr(self, "harallaan", False) else x      # rento käsi: peukalo etusormen vieressä, ei pihtiotteessa sitä vastapäätä; litteälläkin kämmenellä se on lähellä
                        x = (x * x * (3 - 2 * x))[:, None]
                        rv = ak[None] * k_[:, None] * (1 - x) + rv[None] * x
                        ku = np.linalg.norm(rv, axis=1, keepdims=True) + 1e-9
                        kv = np.concatenate([np.cos(ku / 2), np.sin(ku / 2) * rv / ku], 1)
                    if o == 1 and s in (2, 4, 5):                  # rento käsi: sormet ovat vierekkäin, eivät harallaan niin kuin mallin lepoasennossa
                        f0 = j[f"finger3-1.{p}"]["paa"] - j[f"wrist.{p}"]["paa"]
                        nk = np.cross(sivu, f0) * -m
                        nk = self.lepo[n].T @ (C @ (nk / np.linalg.norm(nk)))
                        ad = 0 * e if getattr(self, "harallaan", False) else m * np.radians({2: -10.5, 4: 6.5, 5: 11.0}[s]) * (1 - .35 * np.clip(e / .8, 0, 1)) / 2      # mitattu lepoasennosta: sormet harottavat 14, 10 ja 8 astetta
                        w2, v2 = np.cos(ad), np.sin(ad)[:, None] * nk
                        w1, v1 = kv[:, 0], kv[:, 1:]
                        kv = np.column_stack([w1 * w2 - (v1 * v2).sum(1), w1[:, None] * v2 + w2[:, None] * v1 + np.cross(v1, v2)])
                    self.arm.pose.bones[n].rotation_mode = "QUATERNION"
                    self._kayra(a, f'pose.bones["{n}"].rotation_quaternion', np.asarray(ruudut)[harvat], kv[harvat])

    def _hiukset(self, a, ruudut):
        paa, H = self.P["head"], self.Gb["head"]
        n, ali = len(ruudut), 6
        kvH = [Matrix(h.tolist()).to_quaternion() for h in H]
        dt = 1 / N.FPS / ali
        for t, (roik, taaj, vaim) in enumerate(TASOT):
            q, om, lk = self._tavoite(H[0], kvH[0], roik), np.zeros(3), 2 * math.pi * taaj
            R = np.empty((n, 3, 3))
            for i in range(n):
                tav = self._tavoite(H[i], kvH[i], roik)
                if t == 0:
                    q = tav
                elif i:
                    for _ in range(ali):
                        e = tav @ q.inverted()
                        if e.w < 0:
                            e = -e
                        ax, an = e.to_axis_angle()
                        om += (np.array(ax) * an * lk * lk - 2 * vaim * lk * om) * dt
                        w = np.linalg.norm(om)
                        if w > 1e-6:
                            q = Quaternion(tuple(om / w), float(w * dt)) @ q
                            q.normalize()
                R[i] = self.hius_lepo.T @ np.array(q.to_matrix()) @ self.hius_lepo
            self._kvkayra(a, f"hius{t}", ruudut, R)
            self._kayra(a, f'pose.bones["hius{t}"].location', ruudut, (paa - self.kantaja - self.hius_paa) @ self.hius_lepo)

    @staticmethod
    def _tavoite(H, q, roik):
        """Kärjet pyrkivät roikkumaan: kierto pystyyn (vain pään suunta säilyy) osuudella roik."""
        ylos = H @ np.array([0, 0, 1.0])
        a = K.pienin_kierto(ylos, np.array([0, 0, 1.0])) if ylos[2] > -.95 else np.eye(3)
        pysty = Matrix((a @ H).tolist()).to_quaternion()
        if pysty.dot(q) < 0:
            pysty = -pysty
        return q.slerp(pysty, roik)
