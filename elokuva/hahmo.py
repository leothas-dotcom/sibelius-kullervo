"""Kullervo aikuisena ja lapsena: keho, iho, vaatteet, hiukset, ja liikkeen (liike.Esitys) kirjoitus luustoon."""
import math
import os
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
TARKKA = os.environ.get("TARKKA") == "1"                                                            # 4K-renderöinti; muuten kaikki ennallaan
SUORTUVIA, SUORTUVAN_SADE = .10, .00021                                                              # 4K: kuinka moni hius on näkyvä suortuva, ja sen säde metreinä kameran etäisyyden metriä kohti
C = N.C
TASOT = [(.0, 9.0, .9, 0), (.34, 2.9, .50, .26), (.68, 1.95, .42, .42), (.92, 1.40, .36, .58)]   # (roikunta, ominaistaajuus Hz, vaimennus, enimmäiskulma rad) hiuksen juuresta latvaan
SEKTORIT = 6                                                                          # tukka heiluu kuutena lohkona pään ympäri, kukin hieman omaan tahtiinsa
HIUSLUUT = ["hius0"] + [f"hius{t}_{k}" for t in range(1, len(TASOT)) for k in range(SEKTORIT)]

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
    ("neule", VAATE / "shirts02_ccby/clothes/mindfront_knitted_sweater_01", None, None, dict(savy=(.032, .125, .29), karheus=.95, untuva=.05, kohouma=1.0, rosoa=0)),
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
    "hellyys": _LR("eyebrows-*-inner-up", .55) + [("mouth-corner-puller", .24), ("mouth-parling", .04)] + _LR("eye-*-slit", .18),
    "pelko": _LR("eyebrows-*-up", .7) + _LR("eyebrows-*-inner-up", .8) + _LR("eye-*-opened-up", .9) + [("mouth-parling", .45), ("mouth-open", .12)],
    "toivo": _LR("eyebrows-*-inner-up", 1.25) + _LR("eyebrows-*-up", .35) + _LR("eye-*-opened-up", .35) + [("mouth-parling", .40), ("mouth-corner-puller", .16), ("mouth-open", .06)],
    "kauhu": _LR("eyebrows-*-inner-up", 1.7) + _LR("eyebrows-*-up", .7) + _LR("eye-*-opened-up", 1.1) + [("mouth-parling", .55), ("mouth-open", .20), ("mouth-depression", .22)],
    "ilo": _LR("eyebrows-*-up", .12) + _LR("eye-*-slit", .55) + [("mouth-corner-puller", .42), ("mouth-compression", .12)],      # hillitty: suu kiinni, suupielet vähän ylös, silmät mukana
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
    tie = K.KEHO / "kammen2.png"
    p2 = lambda nm: np.array([(J_(nm) - W) @ u, (J_(nm) - W) @ f])
    if not tie.exists():
        try:
            import cv2
        except ImportError:                                                                 # Blenderin Pythonissa ei ole cv2:ta: projektin oma Python piirtää kuvan
            import subprocess
            koodi = "import sys, types\nfor m in ('bpy', 'mathutils', 'nayttamo', 'solmut'):\n    q = types.ModuleType(m); q.__getattr__ = lambda n: None; sys.modules[m] = q\nsys.path.insert(0, sys.argv[1])\nimport hahmo as H\nH.kammenkuva(H.K.lue_luusto(H.K.lue_keho()['v'].astype(float))[0])"
            subprocess.run([str(K.JUURI / ".venv/Scripts/python.exe"), "-c", koodi, str(K.JUURI / "elokuva")], check=True)
            return tie, W, u, f, n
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
        for _ in range(60):                                                                  # hienot poikkiviivat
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
        puna += .55 * np.clip(g(11, .5) + g(26, .4), 0, 1) + .5 * np.clip((np.abs(X) - .026 * k) / (.016 * k), 0, 1)      # veri paistaa läpi laikkuina, ja kämmenen reunat punoittavat
        puna = np.clip(puna * (.8 + g(24, .25)), 0, 1)
        for _ in range(420):                                                                 # ihon hiusviivat: kämmen ei ole sileä missään kohdassa
            a, b, w = r.uniform(-48, 44), r.uniform(-6, 178), r.normal(0, .55) + (math.pi / 2 if r.random() < .35 else 0)
            l = r.uniform(2.5, 7)
            L_.append(viiva([(a, b), (a + l * math.cos(w), b + l * math.sin(w))], .16, r.uniform(.05, .15)))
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
    ka = s.attr("kasi", "Fac")                                                              # käsissä veri on lähellä pintaa: rystyset ja sormenpäät punaiset, iho laikukas, selässä haaleat suonet
    v = s.vari(s.m("MULTIPLY", s.m("MULTIPLY", s.ala(s.kohina(p, 55, 4, .6), .42, .68), ka), .38), v, s.v("MULTIPLY", v, (1.0, .72, .66)))
    v = s.vari(s.m("MULTIPLY", s.attr("rysty", "Fac"), .46), v, s.v("MULTIPLY", v, (1.0, .56, .50)))
    ky = s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("kynsi")}, None)                    # kynnen omat akselit: x poikki -1..1, y pituus 0..1 viimeistä niveltä pitkin, z kynnen puoli
    kx, kp = ky.outputs["X"], ky.outputs["Y"]
    ku = s.m("DIVIDE", s.m("SUBTRACT", kp, .74), .27)                                       # soikio: tyvi pyöreä, kärki sormenpäässä
    kr = s.m("ADD", s.m("POWER", s.m("ABSOLUTE", s.m("DIVIDE", kx, .74)), 2.6), s.m("POWER", s.m("ABSOLUTE", ku), 2.6))
    kyn = s.m("MULTIPLY", s.ala(kr, .80, 1.0, 1.0, 0.0), s.ala(ky.outputs["Z"], .05, .30))
    reu = s.m("MULTIPLY", s.m("MULTIPLY", s.ala(kr, .75, 1.0), s.ala(kr, 1.0, 1.5, 1.0, 0.0)), s.ala(ky.outputs["Z"], .05, .30))
    v = s.vari(s.m("MULTIPLY", reu, .45), v, s.v("MULTIPLY", v, (.74, .42, .36)))
    v = s.vari(s.m("MULTIPLY", kyn, .8), v, s.vari(s.ala(kp, .90, .95), (.70, .40, .33), (.72, .60, .50)))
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
        v = s.vari(s.m("MULTIPLY", pu, .70), v, s.v("MULTIPLY", v, (1.0, .60, .53)))
        v = s.vari(s.m("MULTIPLY", poi, .62), v, s.v("MULTIPLY", v, (.80, .46, .38)))
        ker = s.m("SUBTRACT", s.m("MULTIPLY", s.m("MULTIPLY", kv.outputs[2], kw), .16), poi)
    v = s.vari(s.m("MULTIPLY", s.attr("paanahka", "Fac"), .88), v, (.245, .170, .095))
    pm = s.m("MULTIPLY", s.ala(s.m("ADD", s.kohina(p, 9, 7, .65), s.m("MULTIPLY", s.kohina(p, 60, 4), .3)), .50, .78), po)
    v = s.vari(s.m("MULTIPLY", pm, .8), v, (.33, .32, .31))
    huo = s.m("ADD", s.kohina(p, 900, 2, .6), s.m("MULTIPLY", s.kohina(p, 260, 3, .6), .6))
    uurre = s.m("ABSOLUTE", s.m("SUBTRACT", s.kohina(p, 420, 2, .5), .5))                    # ihon ruudukko lähikuvassa: hienot uurteet solujen välissä
    ker = s.m("ADD", ker if ker is not None else 0.0, s.m("MULTIPLY", s.m("MULTIPLY", s.ala(uurre, .0, .10), ka), .10))
    ker = s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", ker, .05), s.m("SUBTRACT", 1.0, kyn)), s.m("SUBTRACT", s.m("MULTIPLY", kyn, .25), s.m("MULTIPLY", reu, .55)))
    karh = s.m("ADD", s.m("SUBTRACT", s.m("ADD", .46, s.m("MULTIPLY", s.kohina(p, 40, 4), .14)), s.m("MULTIPLY", ma, .34)), s.m("MULTIPLY", pm, .3))
    karh = s.m("SUBTRACT", karh, s.m("MULTIPLY", kyn, .16))
    huo = s.m("MULTIPLY", huo, s.m("SUBTRACT", 1.0, kyn))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karh, "Subsurface Weight": s.m("ADD", .16, s.m("MULTIPLY", ka, .22)), "Subsurface Radius": (.010, .0034, .0016), "Subsurface Scale": 1.0,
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


def m_vaate(nimi, diff, nor, savy=(1, 1, 1), karheus=.9, untuva=.2, sukka=None, pohja=None, alue=(.0, .12), kohouma=1.3, rosoa=.35):
    """Kangas kuvasta. rosoa = oma hieno karheus kuvan oman pinnan päällä; valmiilla neuleella 0. sukka: tämän korkeuden (m, lepoasento) yläpuolella pinta värjätään siniseksi villaksi. Säädöt: marka, polya."""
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
                                         "Sheen Weight": s.m("MULTIPLY", untuva, s.m("SUBTRACT", 1, nurja)), "Sheen Roughness": .45, "Normal": s.kuoppa(hieno, rosoa, .0016, n0) if rosoa else n0})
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
    kau = s.ala(s.n("ShaderNodeCameraData", ulos="View Distance"), *((4.8, 20.0) if TARKKA else (1.2, 5.0)))                 # kaukaa yksittäinen hius on kymmenesosa pikselistä: sen oma sävy ja kiilto häipyvät tukan pintaan, muuten ne välkkyvät
    sav = s.m("ADD", s.m("MULTIPLY", sav, s.m("SUBTRACT", 1.0, s.m("MULTIPLY", kau, .15))), s.m("MULTIPLY", kau, .075))
    v = s.vari(sav, (.47, .385, .240), (.93, .830, .610))      # vaalea blondi: lämmin valo teki kullankeltaisesta punertavan (Niko 27.12.)
    v = s.vari(s.ala(s.attr("kohta", "Fac"), .0, .55), s.v("MULTIPLY", v, (.56, .52, .47)), v)      # juuri on tummempi: tukka saa syvyyttä
    if TARKKA:                                                                              # 4K: yksittäinen hius on silti alle pisteen levyinen ja tasoittuisi villaksi; tukka näyttää tukalta, kun suortuvat (2-6 mm) erottuvat toisistaan. Keskiarvo ei muutu. Lähikuvassa hiukset riittävät
        ki = s.m("MULTIPLY", s.m("SUBTRACT", s.attr("kimppu", "Fac"), .5), s.m("MULTIPLY", s.ala(s.n("ShaderNodeCameraData", ulos="View Distance"), .7, 2.0), s.m("ADD", .60, s.m("MULTIPLY", s.attr("paksu", "Fac"), s.arvo("suortuva", .70)))))
        v = s.v("MINIMUM", s.v("SCALE", v, sk=s.m("ADD", 1.0, ki)), (.97, .93, .84))
    v = s.vari(ma, v, s.v("MULTIPLY", v, (.45, .42, .40)))
    # valo lasketaan enimmäkseen tukan omasta pinnasta eikä jokaisen hiuksen kyljestä: hius on kaukaa kymmenesosa pikselistä, ja kylkien kiilto välkkyi ruudusta toiseen, koska kohinanpoisto arvasi sen joka kerta uudestaan
    pinta = s.m("ADD", .50, s.m("MULTIPLY", kau, .40))
    ul = s.n("ShaderNodeVectorTransform", {"Vector": s.v("ADD", s.attr("ulos"), s.v("SCALE", s.attr("kal"), sk=.30))}, "Vector", vector_type="NORMAL", convert_from="OBJECT", convert_to="WORLD")
    no = s.v("NORMALIZE", s.v("ADD", s.v("SCALE", s.n("ShaderNodeNewGeometry", ulos="Normal"), sk=s.m("SUBTRACT", 1.0, pinta)), s.v("SCALE", ul, sk=pinta)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Normal": no, "Roughness": s.m("SUBTRACT", .52, s.m("MULTIPLY", ma, .30)), "Specular IOR Level": .42, "Sheen Weight": .15})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: .24, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": s.v("MULTIPLY", v, (1.02, .98, .90))})}).outputs[0], ulos.inputs[0])
    return m


def painota_hiukset(ob, W):
    """Luiden painot suortuvan pisteille kerralla: W = (pisteet, HIUSLUUT)."""
    W = np.round(W * 25) / 25
    ob.vertex_groups.clear()
    for j, nimi in enumerate(HIUSLUUT):
        g = ob.vertex_groups.new(name=nimi)
        for arvo in np.unique(W[:, j]):
            if arvo > 0:
                g.add(np.flatnonzero(W[:, j] == arvo).tolist(), float(arvo), "REPLACE")


def _vaista(ng, geo, esteet):
    """Tukka ei mene neuleen eikä kasvojen läpi: joka ruudulla pinnan sisään jäänyt hiuksen kohta siirretään pinnan päälle (vali = etäisyys pinnasta, vap = kuinka vapaa kohta on)."""
    L, nn = ng.links, ng.nodes
    def ero(op, *x):
        q = nn.new("ShaderNodeVectorMath"); q.operation = op
        for i, v in enumerate(x):
            L.new(v, q.inputs[i])
        return q
    def luku(op, x, y=None, z=None):
        q = nn.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((x, y, z)):
            if v is not None:
                (L.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v))
        return q.outputs[0]
    auki = lambda ss, nimi: next(q for q in ss if q.name == nimi and q.enabled)
    at = {}
    for a in ("vali", "vap"):
        q = nn.new("GeometryNodeInputNamedAttribute"); q.data_type = "FLOAT"; q.inputs[0].default_value = a; at[a] = auki(q.outputs, "Attribute")
    vara = nn.new("ShaderNodeMapRange"); vara.interpolation_type = "SMOOTHSTEP"
    L.new(at["vap"], vara.inputs[0]); vara.inputs[1].default_value, vara.inputs[2].default_value = .02, .22
    for ob, kerroin in esteet:
        oi, pr, sa, no, fd, po, se = (nn.new(x) for x in ("GeometryNodeObjectInfo", "GeometryNodeProximity", "GeometryNodeSampleNearestSurface", "GeometryNodeInputNormal", "GeometryNodeFieldOnDomain", "GeometryNodeInputPosition", "GeometryNodeSetPosition"))
        oi.transform_space = "RELATIVE"; oi.inputs["Object"].default_value = ob
        pr.target_element, sa.data_type, fd.data_type, fd.domain = "FACES", "FLOAT_VECTOR", "FLOAT_VECTOR", "POINT"
        L.new(oi.outputs["Geometry"], pr.inputs[0]); L.new(oi.outputs["Geometry"], sa.inputs[0])
        L.new(no.outputs[0], next(q for q in fd.inputs if q.enabled)); L.new(next(q for q in fd.outputs if q.enabled), auki(sa.inputs, "Value"))
        n_ = ero("NORMALIZE", auki(sa.outputs, "Value")).outputs[0]
        syv = ero("DOT_PRODUCT", ero("SUBTRACT", po.outputs[0], pr.outputs["Position"]).outputs[0], n_).outputs["Value"]
        tyonto = luku("MULTIPLY", luku("MULTIPLY", luku("MAXIMUM", luku("SUBTRACT", luku("MULTIPLY", at["vali"], kerroin), syv), 0.0), vara.outputs[0]), luku("LESS_THAN", pr.outputs["Distance"], .09))
        sk = nn.new("ShaderNodeVectorMath"); sk.operation = "SCALE"
        L.new(n_, sk.inputs[0]); L.new(tyonto, sk.inputs["Scale"])
        L.new(geo, se.inputs["Geometry"]); L.new(sk.outputs[0], se.inputs["Offset"]); L.new(luku("GREATER_THAN", at["vap"], .12), se.inputs["Selection"])
        geo = se.outputs[0]
    return geo


def _suuntaiset(S, osuus, siemen=7):
    """Mitkä hiukset ovat näkyviä suortuvia: joka paikasta ne, jotka kulkevat samaan suuntaan kuin naapurinsa eivätkä taitu. Umpimähkään valitut risteilivät päälaella kuin tikut (4K, 28.12.2026).
    Palauttaa (valitut, paksuuskerroin 0..1: poikkeava suortuva jää ohueksi)."""
    n, m, _ = S.shape
    d = np.diff(S, axis=1)
    P = np.linalg.norm(d, axis=2)
    u, c = d / np.maximum(P, 1e-9)[..., None], (S[:, 1:] + S[:, :-1]) / 2
    q = np.floor(c / .007).astype(np.int64)
    q -= q.reshape(-1, 3).min(0)
    D = q.reshape(-1, 3).max(0) + 1
    ix = (q[..., 0] * D[1] + q[..., 1]) * D[2] + q[..., 2]
    w = np.stack([np.bincount(ix.ravel(), (u[..., i] * P).ravel(), minlength=int(D.prod())) for i in range(3)], 1)        # hiusten keskimääräinen suunta 7 mm:n kuutiossa
    w /= np.maximum(np.linalg.norm(w, axis=1), 1e-12)[:, None]
    ero = np.where(P > .002, np.degrees(np.arccos(np.clip((u * w[ix]).sum(2), -1, 1))), 0)[:, 1:11].max(1)
    taite = np.where((P[:, 1:] > .003) & (P[:, :-1] > .003), np.degrees(np.arccos(np.clip((u[:, 1:] * u[:, :-1]).sum(2), -1, 1))), 0)[:, 1:11].max(1)
    piste = np.maximum(ero / 28, taite / 24) + np.random.default_rng(siemen).random(n) * .5
    so = np.floor(S[:, int(m * .45)] / .02).astype(np.int64)                                  # parhaat jokaisesta 2 cm:n palasta: suortuvia on tasaisesti koko päässä
    so -= so.min(0)
    so = (so[:, 0] * (so[:, 1].max() + 1) + so[:, 1]) * (so[:, 2].max() + 1) + so[:, 2]
    j = np.lexsort((piste, so))
    alku = np.r_[0, np.flatnonzero(np.diff(so[j])) + 1]
    kpl = np.diff(np.r_[alku, n])
    valitut = np.zeros(n, bool)
    valitut[j] = np.arange(n) - np.repeat(alku, kpl) < np.repeat(kpl, kpl) * osuus
    return valitut, np.clip((46 - np.maximum(ero, taite)) / 18, 0, 1)


def _suortuvat(nimi, S, sade, mat, tasot, arm, sav=None, karki=.25, vap=None, keskus=None, esteet=(), kal=None):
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
    a = me.attributes.new("kohta", "FLOAT", "POINT")
    a.data.foreach_set("value", np.tile(np.linspace(0, 1, m), n).astype(np.float32))
    if TARKKA and tasot > 1:
        kp = S[:, int(m * .55)]                                                              # vierekkäiset hiukset puolivälissä matkaa = sama suortuva koko matkan
        def solu(k, siemen):
            c = np.floor(kp / k + np.random.default_rng(siemen).random(3)).astype(np.int64)
            h = (c * np.array([73856093, 19349663, 83492791])).sum(1) & 0xFFFFFFFF
            h = ((h ^ (h >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
            return ((h ^ (h >> 16)) & 0xFFFFFF) / 0xFFFFFF
        r = np.random.default_rng(7)
        pk, ohut = _suuntaiset(S, SUORTUVIA)                                                 # joka kymmenes hius paksunee etäisyyden mukaan noin pisteen levyiseksi: se on se suortuva, jonka katsoja näkee
        et = np.interp(S[:, :, 2].max(1) - S[:, 0, 2].mean(), [.06, .10], [1, .15])          # otsan ja kasvojen edessä kasvavat: tuulessa ne lentävät silmien yli ja jäävät ohuiksi (tuulessa)
        pit = np.interp(np.linspace(0, 1, m), [0, .1, .6, 1], [.6, 1, 1, .15])                     # suortuva ohenee latvaan
        ki = np.where(pk, r.random(n), .55 * solu(.0022, 1) + .45 * solu(.0060, 2))
        for nimi_, arvo in (("kimppu", np.repeat(ki, m)), ("paksu", ((pk * ohut)[:, None] * pit).ravel()), ("edessa", np.repeat(et, m))):
            a = me.attributes.new(nimi_, "FLOAT", "POINT")
            a.data.foreach_set("value", np.asarray(arvo, np.float32))
    me.update()
    ob = bpy.data.objects.new(nimi, me)
    bpy.context.scene.collection.objects.link(ob)
    s = np.tile(np.linspace(0, 1, m), n)
    if tasot > 1:
        va = s if vap is None else np.asarray(vap, float).ravel()                  # vapaan osan pituus ratkaisee, kuinka paljon kohta heiluu
        x = np.clip(va * 1.05, 0, 1) * (tasot - 1)
        q = np.repeat(np.arctan2(S[:, -1, 0] - keskus[0], S[:, -1, 2] - keskus[2]), m) / (2 * math.pi) * SEKTORIT % SEKTORIT
        W = np.zeros((n * m, len(HIUSLUUT)))
        W[:, 0] = np.clip(1 - x, 0, 1)
        for t in range(1, tasot):
            w = np.clip(1 - np.abs(x - t), 0, 1)
            for k in range(SEKTORIT):
                W[:, 1 + (t - 1) * SEKTORIT + k] = w * np.clip(1 - np.abs((q - k + SEKTORIT / 2) % SEKTORIT - SEKTORIT / 2), 0, 1)
        painota_hiukset(ob, W)
        for nimi_, arvo in (("vap", va), ("vali", .003 + .011 * np.repeat(np.random.default_rng(3).random(n), m))):      # hiukset lepäävät olkapäällä eri korkeuksilla: muuten ne painuisivat yhdeksi pinnaksi
            at = me.attributes.new(nimi_, "FLOAT", "POINT")
            at.data.foreach_set("value", np.asarray(arvo, np.float32))
        if kal is not None:
            at = me.attributes.new("kal", "FLOAT_VECTOR", "POINT")
            at.data.foreach_set("vector", np.repeat(np.asarray(kal, float) @ C.T, m, 0).astype(np.float32).ravel())
    elif tasot == 1:
        ob.vertex_groups.new(name="head").add(list(range(n * m)), 1.0, "REPLACE")
    ob.modifiers.new("Luusto", "ARMATURE").object = arm
    ob.parent = arm
    ng = bpy.data.node_groups.new(nimi, "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    L, nn = ng.links, ng.nodes
    i0, o0 = nn.new("NodeGroupInput"), nn.new("NodeGroupOutput")
    alku = _vaista(ng, i0.outputs[0], esteet) if tasot > 1 and esteet else i0.outputs[0]
    mc, sr, sm, na = nn.new("GeometryNodeMeshToCurve"), nn.new("GeometryNodeSetCurveRadius"), nn.new("GeometryNodeSetMaterial"), nn.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    na.inputs[0].default_value = "sade"
    sm.inputs["Material"].default_value = mat
    ym, cm, ss = nn.new("GeometryNodeCurvePrimitiveCircle"), nn.new("GeometryNodeCurveToMesh"), nn.new("GeometryNodeSetShadeSmooth")
    ym.inputs["Resolution"].default_value, ym.inputs["Radius"].default_value = 3, 1.0
    if tasot > 1:                                                    # suunta tukan keskeltä ulos, joka ruudulla uudestaan
        po, ka, er, no, ta = (nn.new(x) for x in ("GeometryNodeInputPosition", "GeometryNodeAttributeStatistic", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "GeometryNodeStoreNamedAttribute"))
        ka.data_type, er.operation, no.operation, ta.data_type = "FLOAT_VECTOR", "SUBTRACT", "NORMALIZE", "FLOAT_VECTOR"
        ta.inputs["Name"].default_value = "ulos"
        L.new(alku, ka.inputs["Geometry"])
        L.new(po.outputs[0], next(q for q in ka.inputs if q.name == "Attribute" and q.enabled))
        L.new(po.outputs[0], er.inputs[0])
        L.new(next(q for q in ka.outputs if q.name == "Mean" and q.enabled), er.inputs[1])
        L.new(er.outputs[0], no.inputs[0])
        L.new(alku, ta.inputs["Geometry"])
        L.new(no.outputs[0], next(q for q in ta.inputs if q.name == "Value" and q.enabled))
        L.new(ta.outputs[0], mc.inputs[0])
    else:
        L.new(i0.outputs[0], mc.inputs[0])
    L.new(mc.outputs[0], sr.inputs["Curve"])
    L.new(na.outputs[0], sr.inputs["Radius"])
    L.new(sr.outputs[0], cm.inputs["Curve"])
    L.new(ym.outputs[0], cm.inputs["Profile Curve"])
    if "Scale" in cm.inputs:
        L.new(na.outputs[0], cm.inputs["Scale"])
        if TARKKA and tasot > 1:                                                             # suortuvan säde kasvaa kameran etäisyyden mukana: 4K-pisteen puolikas on noin .00016 x etäisyys
            ak, oi, vd, pa = nn.new("GeometryNodeInputActiveCamera"), nn.new("GeometryNodeObjectInfo"), nn.new("ShaderNodeVectorMath"), nn.new("GeometryNodeInputNamedAttribute")
            oi.transform_space, vd.operation, pa.data_type = "RELATIVE", "DISTANCE", "FLOAT"
            pa.inputs[0].default_value = "paksu"
            L.new(ak.outputs[0], oi.inputs["Object"])
            L.new(oi.outputs["Location"], vd.inputs[0])
            L.new(next(q for q in ka.outputs if q.name == "Mean" and q.enabled), vd.inputs[1])
            def mt(op, x, y):
                q = nn.new("ShaderNodeMath")
                q.operation = op
                for i_, w in enumerate((x, y)):
                    (L.new(w, q.inputs[i_]) if hasattr(w, "links") else setattr(q.inputs[i_], "default_value", w))
                return q.outputs[0]
            kr = mt("MULTIPLY", next(q for q in vd.outputs if q.name == "Value" and q.enabled), SUORTUVAN_SADE / .000125)
            kr.node.name = "suortuvan säde"
            kr = mt("ADD", 1.0, mt("MULTIPLY", mt("SUBTRACT", mt("MAXIMUM", kr, 1.0), 1.0), next(q for q in pa.outputs if q.name == "Attribute" and q.enabled)))
            L.new(mt("MULTIPLY", na.outputs[0], kr), cm.inputs["Scale"])
    L.new(cm.outputs[0], ss.inputs[0])
    L.new(ss.outputs[0], sm.inputs[0])
    L.new(sm.outputs[0], o0.inputs[0])
    k_ = ob.modifiers.new("Kayrat", "NODES")
    k_.node_group, k_.show_viewport = ng, False                                   # suortuvat lasketaan vain renderissä: kankaan esirulla ja mittarit eivät tarvitse niitä
    me.materials.append(mat)
    return ob


def K_Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


NYRKKI = {(1, 1): (0.278, -0.037, -0.007), (1, 2): (0.487, 0.281, 0.328), (1, 3): (0.405, 0.231, 0.273),
          (2, 1): (0.587, -0.812, -0.527), (2, 2): (0.652, -0.75, -0.669), (2, 3): (0.326, -0.375, -0.334),
          (3, 1): (0.522, -0.698, -0.914), (3, 2): (0.555, -0.645, -0.833), (3, 3): (0.255, -0.298, -0.414),
          (4, 1): (0.363, -0.572, -0.971), (4, 2): (0.444, -0.524, -0.931), (4, 3): (0.222, -0.264, -0.564),
          (5, 1): (0.233, -0.328, -0.896), (5, 2): (0.302, -0.363, -0.899), (5, 3): (0.234, -0.283, -0.762)}      # kiinni puristettu nyrkki luiden mitoista (sormi, nivel): kiertovektorit lepoasennosta, vasen käsi. Sormet vierekkäin, kärjet kämmenessä, peukalo päällä
VIERESSA = {1: -20.0, 2: -17.5, 4: 10.0, 5: 17.5}                                         # rento käsi: tyvinivelten kierto kämmenen tasossa, jolla sormet ovat vierekkäin ja peukalo etusormen vieressä (astetta; mitattu mallin lepoasennosta)
PEUKALO = ((.252, .332, .257), (.307, -.171, .047), (.276, .115, .164))      # nyrkin peukalo: kiertovektorit nivelittäin (vasen, lepoasennon akselit)


class Ihminen:
    def __init__(self, muoto="aikuinen", tarkkuus=1, hiukset=1.0, nimi=None, asu=None):
        self.muoto, self.nimi = muoto, nimi or muoto
        k = K.lue_keho(muoto)
        self.v = k["v"].astype(float)
        self.ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        # Kullervon villapaita on valmis neule täysin sellaisenaan (Mindfront, Knitted Sweater 01): oma muoto, oma pinta ja Blenderin kangaslaskenta. **Siihen ei lisätä omia kerroksia** (Niko 29.12.2026): levennys, piirretyt poimut, oma helma ja oma kaulus
        # pilasivat sen viikoksi. Jos paita ei kelpaa, vaihdetaan malli. Vanhat kerrokset jäävät vain isän varjolle, joka on hyväksytty eikä saa muuttua, ja lapselle (II osa).
        self.valmis_neule = muoto == "aikuinen" and self.nimi != "Sukulainen"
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
                self._lyhenna(q, asu["lahje"], self.valmis_neule)
                if not self.valmis_neule:                                                    # Kullervolla on valmiit housut kokonaisina: katkaistu ja kuristettu vyötärö näytti kuminauhalta heti, kun paita oli oikean mittainen (Niko 29.12.2026)
                    self._leikkaa(q, lambda c: c[:, 1] < self.luut["spine05"]["paa"][1] + .045 * self.ko)
                yy = q["v"][:, 1] / self.ko                          # vyötärö kapenee neuleen alla: kangas ja housut eivät voi osua toisiinsa
                x = np.clip((yy - .885) / .07, 0, 1)
                q["v"] = q["v"] - self._normaalit(q) * ((.008 if self.valmis_neule else .022) * self.ko * x * x * (3 - 2 * x))[:, None]      # valmis malli on vyötäröllä sentin irti ihosta: 8 mm tuo sen iholle, ja paita mahtuu päälle
            if nimi_ == "huppari":
                nk = self.luut["neck01"]["paa"]
                self._leikkaa(q, lambda c: (c[:, 1] < nk[1] + .022 * self.ko - .30 * np.clip(c[:, 2] - nk[2], 0, .1)) & (np.linalg.norm((c - nk)[:, [0, 2]], axis=1) + 9 * (c[:, 1] < nk[1] - .10 * self.ko) > .062 * self.ko))
            valmis = nimi_ == "neule" and self.valmis_neule
            if nimi_ == "neule" and not valmis:
                yy = q["v"][:, 1] / self.ko
                y0 = yy.min()
                q["v"][:, 1] -= asu.get("helma", .070) * self.ko * np.clip((y0 + .16 - yy) / .16, 0, 1) * (np.abs(q["v"][:, 0]) < .30 * self.ko)      # helma pidemmäksi, vyötärö varmasti peittoon
                yy = q["v"][:, 1] / self.ko
                q["v"] = q["v"] + self._normaalit(q) * self.ko * (lambda x_: np.interp(yy, [.84, 1.05, 1.25, 1.42, 1.50], [.042, .036, .018, .009, .005]) * (1 - x_) + .007 * x_)(np.clip((np.abs(q["v"][:, 0]) / self.ko - .21) / .07, 0, 1))[:, None]
                self._tasoita(q)
                if muoto == "aikuinen":
                    self._istuvuus(q)
                self._resori(q)
                self._kaulus(q)
                piilo |= set(np.flatnonzero(self._kauluksen_alla(q) > .024 * self.ko).tolist())
                self._neulekuvio(q)
            elif valmis:                                                                      # paitaan ei kosketa: vain iho jätetään sen alta pois. Kun kädet nousivat, hartian iho tuli kauluksen alta neuleen läpi (p10, 29.12.2026)
                piilo |= set(np.flatnonzero(self._kauluksen_alla(q) > .010 * self.ko).tolist())      # ja kaulus väistää kaulaa vain siinä, missä iho muuten tulisi sen läpi (Kaulus-muokkain): pään painuessa niskaa pilkisti neliönä (y17)
            m = m_neule(f"{self.nimi}_neule", **({"pohja": om["pohja"]} if "pohja" in om else {})) if nimi_ == "neule" and not valmis else m_vaate(f"{self.nimi}_{nimi_}", Path(kansio) / d, Path(kansio) / n if n else None, **om)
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
        hs = next((o for o in self.vaatteet if o.name.endswith("_housut")), None)
        if ne and hs and self.valmis_neule:                                              # helma väistää housuja samalla tavalla: polvillaan ja istuessa vyötärö tuli helman läpi (y19b). Muualla paita on ennallaan
            co = np.array([v.co for v in ne.data.vertices]) / self.ko
            x = np.clip((co[np.abs(co[:, 0]) < .25, 2].min() + .15 - co[:, 2]) / .05, 0, 1) * (np.abs(co[:, 0]) < .25)
            g_ = ne.vertex_groups.new(name="_helma")
            for i in np.flatnonzero(x > .01):
                g_.add([int(i)], float(x[i]), "REPLACE")
            w = ne.modifiers.new("Helma", "SHRINKWRAP")
            w.target, w.wrap_method, w.wrap_mode, w.offset, w.vertex_group = hs, "NEAREST_SURFACEPOINT", "OUTSIDE", .006, "_helma"
            while "Pehmennys" in ne.modifiers and ne.modifiers.find("Helma") > ne.modifiers.find("Pehmennys"):
                with bpy.context.temp_override(object=ne):
                    bpy.ops.object.modifier_move_up(modifier="Helma")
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
        self.hius = _suortuvat(f"{self.nimi}_hius", h["S"][:n], (.000125 if muoto == "aikuinen" else .00017) / max(.2, hiukset) ** .5, self.materiaalit["hius"], len(TASOT), self.arm, h["sav"][:n],
                               vap=h["vap"][:n] if "vap" in h else None, kal=h["kal"][:n] if "kal" in h else None, keskus=self.luut["head"]["paa"] + self.hius_kesk, esteet=[(self._este(), .55)] + [(q, 1.0) for q in self.vaatteet if q.name.endswith("neule")])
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

    def _hihalla(self, v):
        """Missä kohdassa hihaa kärki on: (matka olkanivelestä käsivartta pitkin, etäisyys luusta, lähin piste luulla)."""
        j = self.luut
        matka, et, luu = np.zeros(len(v)), np.full(len(v), 9.0), v.copy()
        for p in "LR":
            A = [j[f"{n}.{p}"]["paa"] for n in ("upperarm01", "lowerarm01", "wrist")]
            m = v[:, 0] > 0 if p == "L" else v[:, 0] <= 0
            s0 = 0.0
            for i in range(2):
                d = A[i + 1] - A[i]
                l = np.linalg.norm(d)
                d = d / l
                t = np.clip((v - A[i]) @ d, -.10 if i == 0 else 0, l if i == 0 else l + .06)
                c = A[i] + t[:, None] * d
                r = np.linalg.norm(v - c, axis=1)
                ok = m & (r < et)
                matka[ok], et[ok], luu[ok] = (s0 + t)[ok], r[ok], c[ok]
                s0 += l
        return matka, et, luu

    def _istuvuus(self, q):
        """Vartalonmyötäisestä puserosta villapaita: harteilta suora linja olkapäälle, hiha samanpaksuinen putki eikä hauiksen muotoinen, ja rinnus sekä selkä putoavat rinnasta ja lapaluista suoraan alas. Näin lihakset eivät piirry kankaaseen."""
        ko, j = self.ko, self.luut
        v = q["v"]
        W = np.zeros(len(v))                                                                # osuus, jolla kärki kuuluu käsivarteen
        for k, n in enumerate(q["nimet"]):
            if n.startswith(("upperarm", "lowerarm", "wrist", "metacarpal", "finger")):
                W += (q["w"] * (q["j"] == k)).sum(1)
        # vartalo: säde kulman ja korkeuden mukaan
        c0, c1 = j["spine05"]["paa"], j["neck01"]["paa"]
        E = {}
        for f in q["F"]:
            for a, b in zip(f, f[1:] + f[:1]):
                E[min(a, b), max(a, b)] = E.get((min(a, b), max(a, b)), 0) + 1
        re = np.unique([k for k, n in E.items() if n == 1])
        re = re[(np.abs(v[re, 0]) < .30 * ko) & (v[re, 1] < 1.10 * ko)]                       # helman reuna: tasainen, takaa vähän pidempi, jotta se lepää lantiolla
        ku_ = np.arctan2(v[re, 0], v[re, 2] - c0[2])
        jr = np.argsort(ku_)
        kaikki = np.arctan2(v[:, 0], v[:, 2] - c0[2])
        hy = np.interp(kaikki, ku_[jr], v[re, 1][jr], period=2 * np.pi)
        tavoite = v[re, 1].mean() - .012 * ko + .022 * ko * np.cos(kaikki)
        x = np.clip(1 - (v[:, 1] - hy) / (.22 * ko), 0, 1) * (W < .3)
        v = v.copy()
        v[:, 1] += (tavoite - hy) * x * x * (3 - 2 * x)
        z0 = np.interp(v[:, 1], [c0[1], j["spine01"]["paa"][1], c1[1]], [c0[2] + .01, .02 * ko, c1[2]])
        kul, r = np.arctan2(v[:, 0], v[:, 2] - z0), np.hypot(v[:, 0], v[:, 2] - z0)
        va = np.clip(1 - W * 2.5, 0, 1)
        KU, KO = np.arange(72) * 2 * np.pi / 72, np.arange(v[:, 1].min(), 1.46 * ko, .012)
        ok = va > .3
        dk = np.angle(np.exp(1j * (KU[:, None] - kul[ok])))
        g = np.exp(-(dk / .16) ** 2)[:, None] * np.exp(-((KO[:, None] - v[ok, 1]) / (.018 * ko)) ** 2)[None] * va[ok] + 1e-12
        R = (g * r[ok]).sum(2) / g.sum(2)                                                   # (kulma, korkeus)
        sil = lambda X, s, ak: np.apply_along_axis(lambda x: np.convolve(np.pad(x, 12, mode="wrap" if ak == 0 else "edge"), np.exp(-(np.arange(-12, 13) / s) ** 2) / np.exp(-(np.arange(-12, 13) / s) ** 2).sum(), "valid"), ak, X)
        Q_ = np.maximum(R, sil(R, 5.0, 0))                                                  # kangas ei seuraa rintalihasten väliä eikä selkärangan uraa
        for k in range(len(KO) - 2, -1, -1):
            Q_[:, k] = np.maximum(Q_[:, k], Q_[:, k + 1] - .70 * .012)                       # riippuu ylemmästä kohdasta
        Q_ = sil(sil(Q_, 3.0, 0), 3.5, 1)
        i, u = np.floor(kul / (2 * np.pi) * 72).astype(int), kul / (2 * np.pi) * 72 % 1
        f = np.clip((v[:, 1] - KO[0]) / .012, 0, len(KO) - 1.001)
        k, w = f.astype(int), f % 1
        ota = lambda a: Q_[a % 72, k] * (1 - w) + Q_[a % 72, k + 1] * w
        kohde = ota(i) * (1 - u) + ota(i + 1) * u
        m = va * np.clip((1.42 * ko - v[:, 1]) / (.10 * ko), 0, 1)
        I = self.v[:K.VARTALO_N]
        I = I[(np.abs(I[:, 0]) < .22 * ko) & (np.abs(I[:, 1] - KO[0]) < .24 * ko)]
        zi = np.interp(I[:, 1], [c0[1], c1[1]], [c0[2] + .01, c1[2]])
        ki, ri = np.arctan2(I[:, 0], I[:, 2] - zi), np.hypot(I[:, 0], I[:, 2] - zi)
        iho = np.zeros(len(v))
        for a_ in np.flatnonzero((va > .3) & (v[:, 1] < KO[0] + .20 * ko)):                  # lantion säde samassa suunnassa ja korkeudessa
            g_ = np.exp(-(np.angle(np.exp(1j * (ki - kul[a_]))) / .24) ** 2 - ((I[:, 1] - v[a_, 1]) / (.022 * ko)) ** 2) + 1e-12
            iho[a_] = ((g_ * ri ** 16).sum() / g_.sum()) ** (1 / 16)                         # uloin kohta: kangas kulkee pakaroiden ja reisien välin yli
        hel = np.clip((tavoite + .175 * ko - v[:, 1]) / (.150 * ko), 0, 1)             # helman resori ottaa kiinni lantioon, ja kangas lepää sen päällä
        hel = hel * hel * (3 - 2 * hel) * (iho > 0)
        kohde = kohde + (np.minimum(kohde, iho + .016 * ko) - kohde) * hel
        uusi_r = r + (kohde - r) * m
        v = v.copy()
        v[:, 0] *= uusi_r / (r + 1e-9)
        v[:, 2] = z0 + (v[:, 2] - z0) * uusi_r / (r + 1e-9)
        # hiha: putki luun ympärillä
        s, et, luu = self._hihalla(v)
        s = s / ko
        S_, R_ = [-.10, .0, .05, .10, .16, .25, .34, .42, .52], [.044, .046, .049, .051, .050, .047, .048, .046, .042]
        w = np.clip((s + .05) / .10, 0, 1) * np.clip(W * 1.5, 0, 1)
        rr = np.interp(s, S_, R_) * ko
        uusi_r = et + (rr + .25 * (et - rr) - et) * w
        v = luu + (v - luu) * (uusi_r / (et + 1e-9))[:, None]
        # hartialinja: lihaksen kumpu pois kaulan ja olkapään väliltä
        x, ol = np.abs(v[:, 0]) / ko, j["upperarm01.L"]["paa"]
        lasku = np.interp(x, [.085, .13, .17, .21, .25, .30], [0, .002, .004, .006, .008, .006]) * ko
        v[:, 1] -= lasku * np.clip((v[:, 1] - ol[1]) / (.045 * ko), 0, 1)
        q["v"] = v

    def _poimut(self, ob):
        """Villapaidan poimut geometriana: kyynärtaipeessa sitä syvemmät, mitä enemmän käsi on koukussa, hihansuun yläpuolella kasaan painuneet renkaat, kainalosta lähtevät vedot ja helman päällä lepäävä kangas. Kuvio on kiinni kankaassa (attribuutit ymp_v, ymp_h), joten se ei ui."""
        ng = bpy.data.node_groups.new("Poimut", "GeometryNodeTree")
        ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
        self._koukku_id = [ng.interface.new_socket(f"koukku_{p}", in_out="INPUT", socket_type="NodeSocketFloat").identifier for p in "LR"]
        ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        L_, nn, ko = ng.links, ng.nodes, self.ko
        i0, o0 = nn.new("NodeGroupInput"), nn.new("NodeGroupOutput")

        def kytke(so, x):
            if hasattr(x, "is_output"):
                L_.new(x, so)
            else:
                so.default_value = x

        def m_(op, a, b=0.0):
            n = nn.new("ShaderNodeMath")
            n.operation = op
            kytke(n.inputs[0], a)
            kytke(n.inputs[1], b)
            return n.outputs[0]

        def attr(nimi, t="FLOAT"):
            n = nn.new("GeometryNodeInputNamedAttribute")
            n.data_type = t
            n.inputs[0].default_value = nimi
            return n.outputs[0]

        def osat_(x):
            n = nn.new("ShaderNodeSeparateXYZ")
            L_.new(x, n.inputs[0])
            return n.outputs

        def ala(x, a, b, c=0.0, d=1.0):
            n = nn.new("ShaderNodeMapRange")
            n.interpolation_type = "SMOOTHSTEP"
            for k, y in enumerate((x, a, b, c, d)):
                kytke(n.inputs[k], y)
            return n.outputs[0]

        def kumpu(x, c, lev):                                                               # 1 kohdassa c, 0 etäisyydellä lev
            return ala(m_("ABSOLUTE", m_("SUBTRACT", x, c)), 0.0, lev, 1.0, 0.0)

        def poimu(x, y, z, siemen):
            """Pyöreitä harjanteita ja kapeita laaksoja, 0..1."""
            c, n = nn.new("ShaderNodeCombineXYZ"), nn.new("ShaderNodeTexNoise")
            for k, q in enumerate((x, y, m_("ADD", z, siemen))):
                kytke(c.inputs[k], q)
            L_.new(c.outputs[0], n.inputs["Vector"])
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 1.0, 1.0, .4
            return ala(m_("ABSOLUTE", m_("SUBTRACT", fak(n), .5)), -.02, .20)
        fak = lambda n: next(q for q in n.outputs if q.name in ("Fac", "Factor", "Value"))
        h, r = osat_(attr("ymp_h", "FLOAT_VECTOR")), osat_(attr("ymp_v", "FLOAT_VECTOR"))
        hi, x = ala(attr("hiha"), .45, .75), osat_(attr("lepo", "FLOAT_VECTOR"))
        s = m_("DIVIDE", h[2], ko)
        ky, ra = self._hihamitat
        kou = nn.new("GeometryNodeSwitch")
        kou.input_type = "FLOAT"
        L_.new(m_("GREATER_THAN", x[0], 0.0), kou.inputs[0])
        L_.new(i0.outputs[2], kou.inputs[1])
        L_.new(i0.outputs[1], kou.inputs[2])
        kou = kou.outputs[0]
        # hiha: renkaat, jotka kiertävät käsivartta vinosti
        vino = m_("ADD", s, m_("MULTIPLY", h[1], .022))
        f1 = poimu(m_("MULTIPLY", h[0], .9), m_("MULTIPLY", h[1], .9), m_("MULTIPLY", vino, 17.0), 3.0)
        f2 = poimu(m_("MULTIPLY", h[0], .8), m_("MULTIPLY", h[1], .8), m_("MULTIPLY", vino, 27.0), 11.0)
        taive = ala(h[0], -.55, .75)                                                       # taipeen puoli (lepoasennossa eteen)
        a_ky = m_("MULTIPLY", kumpu(s, ky, .105), m_("ADD", .007, m_("MULTIPLY", kou, m_("ADD", .004, m_("MULTIPLY", taive, .007)))))
        a_ra = m_("MULTIPLY", kumpu(s, ra - .115, .080), .0090)
        a_ol = m_("MULTIPLY", kumpu(s, .20, .14), .0080)
        d1 = m_("MULTIPLY", m_("SUBTRACT", f1, .55), m_("ADD", a_ky, a_ol))
        d2 = m_("MULTIPLY", m_("SUBTRACT", f2, .45), a_ra)
        hiha = m_("MULTIPLY", m_("ADD", d1, d2), hi)
        # vartalo: kainalosta säteittäin, helman päällä vaakaan
        ax, ay = m_("DIVIDE", m_("ABSOLUTE", x[0]), ko), m_("DIVIDE", x[1], ko)
        dx, dy = m_("SUBTRACT", .165, ax), m_("SUBTRACT", 1.315, ay)
        ka = m_("ARCTAN2", dy, dx)
        et = m_("SQRT", m_("ADD", m_("MULTIPLY", dx, dx), m_("MULTIPLY", dy, dy)))
        puoli = m_("ADD", m_("MULTIPLY", m_("SIGN", x[0]), 4.0), m_("MULTIPLY", m_("SIGN", x[2]), 9.0))
        f3 = poimu(m_("MULTIPLY", ka, 3.6), m_("MULTIPLY", et, 5.0), puoli, 21.0)
        a_ka = m_("MULTIPLY", m_("MULTIPLY", ala(et, .035, .10), ala(et, .12, .26, 1.0, 0.0)), m_("ADD", .0030, m_("MULTIPLY", .0055, ala(x[2], .0, -.05))))                 # rinnassa vain 3 mm: syvemmät säteittäiset vedot piirsivät rintaan pussit (Niko 27.12.2026); selässä ennallaan
        a_ka = m_("MULTIPLY", a_ka, m_("MULTIPLY", ala(ax, .01, .07), ala(m_("ABSOLUTE", x[2]), .01, .05)))      # puolikkaiden rajalla nolla: muuten keskelle rintaa repeää kuoppa
        f4 = poimu(m_("MULTIPLY", r[0], 1.5), m_("MULTIPLY", r[1], 1.5), m_("MULTIPLY", m_("ADD", ay, m_("MULTIPLY", r[0], .02)), 15.0), 31.0)
        a_he = m_("MULTIPLY", kumpu(ay, self._helma_y / ko + .13, .13), .0110)
        vart = m_("MULTIPLY", m_("ADD", m_("MULTIPLY", m_("SUBTRACT", f3, .5), a_ka), m_("MULTIPLY", m_("SUBTRACT", f4, .4), a_he)), m_("SUBTRACT", 1.0, hi))
        sp, no, ve = nn.new("GeometryNodeSetPosition"), nn.new("GeometryNodeInputNormal"), nn.new("ShaderNodeVectorMath")
        ve.operation = "SCALE"
        L_.new(no.outputs[0], ve.inputs[0])
        L_.new(m_("MULTIPLY", m_("ADD", hiha, vart), ko), ve.inputs["Scale"])
        L_.new(i0.outputs[0], sp.inputs["Geometry"])
        L_.new(ve.outputs[0], sp.inputs["Offset"])
        L_.new(sp.outputs[0], o0.inputs[0])
        mo = ob.modifiers.new("Poimut", "NODES")
        mo.node_group = ng
        for k in self._koukku_id:
            mo[k] = .2
        self.neule = ob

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
        self._hihamitat, self._helma_y = (pit[2] / ko, pit[3] / ko), v[:, 1].min()               # kyynärpää ja ranne hihaa pitkin, helma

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
    def _lyhenna(q, y, saareen=False):
        """Lahkeet poikki korkeudelta y (lepoasento): alapuoliset tahot pois, reuna suoraksi. saareen: lahkeen suu seuraa säärtä. Ennen se jäi kiinni jalkaterään, ja kun nilkka taipui, lahje venyi piikiksi (29.12.2026)."""
        if saareen:
            v, ala = q["v"], np.flatnonzero(q["v"][:, 1] < y)
            yla = np.flatnonzero(q["v"][:, 1] >= y)
            for i in ala:
                sama = yla[(np.sign(v[yla, 0]) == np.sign(v[i, 0])) & (v[yla, 1] < y + .25)]
                k = sama[np.argmin(np.hypot(v[sama, 0] - v[i, 0], v[sama, 2] - v[i, 2]) + .5 * (v[sama, 1] - y))]
                q["j"][i], q["w"][i] = q["j"][k], q["w"][k]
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
        kk = self.v[:K.VARTALO_N]                                      # hiukset kiertyvät kallon keskipisteen ympäri: niskanivelen ympäri kierretty tukka nousi pystyyn, kun pää painui
        kk = kk[(kk[:, 1] > self.luut["head"]["paa"][1]) & (np.abs(kk[:, 0]) < .09 * self.ko)]
        self.hius_kesk = np.array([0, kk[:, 1].max() - .105 * self.ko, (kk[:, 2].min() + kk[:, 2].max()) / 2 - .012]) - self.luut["head"]["paa"]
        p = C @ (self.luut["head"]["paa"] + self.hius_kesk)
        for t in HIUSLUUT:
            b = arm.edit_bones.new(t)
            b.head, b.tail = tuple(p), tuple(p + np.array([0, 0, .1]))
        bpy.ops.object.mode_set(mode="OBJECT")
        self.lepo = {n: np.array(arm.bones[n].matrix_local)[:3, :3] for n in self.luut}
        self.hius_lepo = np.array(arm.bones["hius0"].matrix_local)[:3, :3]
        self.hius_paa = p

    @staticmethod
    def _attr(me, nimi, x, tyyppi="FLOAT"):
        a = me.attributes.new(nimi, tyyppi, "POINT")
        a.data.foreach_set("vector" if tyyppi == "FLOAT_VECTOR" else "value", np.asarray(x, np.float32).ravel())

    def _este(self):
        """Pään, kaulan ja hartioiden karkea pinta, jota tukka väistää."""
        k = K.lue_keho(self.muoto)
        v, r = self.v[:K.VARTALO_N], 1.36 * self.ko
        F = [[int(a) for a in f if a >= 0] for f in k["tahot"][k["ryhma"] == "body"]]
        F = [f for f in F if max(f) < K.VARTALO_N and v[f, 1].min() > r]
        kay = np.unique(np.concatenate([np.array(f) for f in F]))
        uusi_ = {int(a): i for i, a in enumerate(kay)}
        me = bpy.data.meshes.new(self.nimi + "_este")
        me.from_pydata([tuple(p) for p in v[kay] @ C.T], [], [[uusi_[a] for a in f] for f in F])
        me.update()
        ob = bpy.data.objects.new(self.nimi + "_este", me)
        bpy.context.scene.collection.objects.link(ob)
        for n, w in self.painot.items():
            if n in self.luut:
                g = ob.vertex_groups.new(name=n)
                for i, p in w:
                    if i in uusi_:
                        g.add([uusi_[i]], p, "REPLACE")
        self._luuta_pitkin(ob, 0)
        ob.hide_render = True
        return ob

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
        self._luuta_pitkin(ob, 2 if nimi == "neule" and tarkkuus else tarkkuus)              # neuleen poimut tarvitsevat tiheän verkon
        if nimi == "neule":                                                                # neule laskeutuu hartioilta ja kainaloista pehmeästi: tilavuutta säilyttävä taivutus teki hartioista pallot
            import os
            ob.modifiers["Luusto"].use_deform_preserve_volume = os.environ.get("NDQ", "0") == "1"
            if os.environ.get("NCS", "1") == "1":
                c = ob.modifiers.new("Laskos", "CORRECTIVE_SMOOTH")
                c.factor, c.iterations, c.smooth_type, c.rest_source = .5, int(os.environ.get("NIT", "14")), "LENGTH_WEIGHTED", "ORCO"
                while ob.modifiers.find("Laskos") > ob.modifiers.find("Luusto") + 1:
                    with bpy.context.temp_override(object=ob):
                        bpy.ops.object.modifier_move_up(modifier="Laskos")
            if self.muoto == "aikuinen" and not self.valmis_neule:
                self._poimut(ob)
            elif self.valmis_neule:
                self.neule, self._koukku_id = ob, []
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
        ry, ks = 0.0, 0.0
        for p in "LR":
            W_ = self.luut[f"wrist.{p}"]["paa"]
            for f_ in range(1, 6):
                a_, b_, c_ = (self.luut[f"finger{f_}-{o_}.{p}"] for o_ in (1, 2, 3))
                for x_, r_, w_ in ((a_["paa"], .012, 1.0 if f_ > 1 else .4), (b_["paa"], .009, .8), (c_["paa"], .007, .6), (c_["loppu"], .010, 1.0)):
                    ry = ry + w_ * np.exp(-((v - x_) ** 2).sum(1) / (r_ * ko) ** 2)
            ks = np.maximum(ks, np.clip((.215 * ko - np.linalg.norm(v - (W_ + .5 * (self.luut[f"finger3-1.{p}"]["paa"] - W_)), axis=1)) / (.10 * ko), 0, 1))
        self._attr(me, "rysty", np.clip(ry, 0, 1))
        self._attr(me, "kasi", ks)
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
            KY = np.tile([9.0, 9.0, 0.0], (len(v), 1))                                          # kynnet: paikka jokaisen sormenpään omissa akseleissa
            for p in "LR":
                pk = np.array([1.0 if p == "L" else -1.0, 1, 1])
                for f_ in range(1, 6):
                    J2, J3 = (self.luut[f"finger{f_}-{o_}.{p}"]["paa"] for o_ in (2, 3))
                    kk = self.luut[f"finger{f_}-3.{p}"]["loppu"]
                    a_ = (kk - J3) / np.linalg.norm(kk - J3)
                    se = -kam[4] * pk if f_ > 1 else (J3 - J2) / np.linalg.norm(J3 - J2) - a_          # selkäpuoli: peukalolla taipumisen vastainen suunta
                    se = se - a_ * (se @ a_)
                    se = se / np.linalg.norm(se)
                    d_ = v - J3
                    t_ = d_ @ a_
                    rr = d_ - t_[:, None] * a_
                    ok = (np.linalg.norm(rr, axis=1) < .016 * ko) & (t_ > -.004) & (t_ < np.linalg.norm(kk - J3) + .012)
                    if ok.any():
                        po = np.cross(a_, se)
                        lev, pit_ = np.percentile(np.abs(rr[ok] @ po), 95), t_[ok].max()
                        KY[ok] = np.column_stack([rr[ok] @ po / lev, t_[ok] / pit_, nr[ok] @ se])
            self._attr(me, "kynsi", KY, "FLOAT_VECTOR")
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
        paks = np.interp(y, [.0, .55, .72, .90, 1.02, 1.2, 1.5], [.012, .013, .006, .004, .007, .004, .002] if self.valmis_neule else [.012, .013, .020, .014, .012, .004, .002])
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
        pin = np.maximum(pin, np.interp(zh, [zh.min() + .02, zh.min() + .14], [float(q) for q in __import__('os').environ.get('HELMA', '.92,.34').split(',')] if self.valmis_neule else [.62, .34]))
        g = takki.vertex_groups.new(name="_kiinni")
        for i in np.flatnonzero(pin > .01):
            g.add([int(i)], float(pin[i]), "REPLACE")
        m = takki.modifiers.new("Kangas", "CLOTH")
        while takki.modifiers.find("Kangas") > takki.modifiers.find("Luusto") + 1:
            with bpy.context.temp_override(object=takki):
                bpy.ops.object.modifier_move_up(modifier="Kangas")
        c = m.settings
        c.quality, c.mass, c.air_damping = laatu, .35, .3 if self.valmis_neule else 1.5             # iso ilmanvastus jättää kankaan kävelijästä jälkeen ja vääntää sen vinoon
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
        if TARKKA and self.muoto == "aikuinen":
            self._suun_sisus(k)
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

    def _suun_sisus(self, k, kavennus=.18):
        """4K: suun sisäpinta tuli huudossa posken läpi molemmissa suupielissä punaisena läiskänä (960-kuvassa pari pistettä, 4K:ssa 10 x 25). Sisäpinta kapenee, kun suu aukeaa, eikä levene suupielten mukana. Sisäpinta = kärjet, joiden tahot ovat ihokuvassa suun punaista."""
        im = next(n.image for n in self.materiaalit["iho"].node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.name)
        W, H_ = im.size
        px = np.empty(W * H_ * 4, np.float32)
        im.pixels.foreach_get(px)
        px, F, U, vt = px.reshape(H_, W, 4), k["tahot"], k["tahot_uv"], k["vt"]
        ok = np.array([str(g) == "body" for g in k["ryhma"]])
        ok &= self.v[F[:, 0], 1] > self.v[F[ok][:, 0], 1].max() - .30 * self.ko
        F, U = F[ok], U[ok]
        nelio = F[:, 3] >= 0
        T_, Tu = (np.concatenate([a[:, [0, 1, 2]], a[nelio][:, [0, 2, 3]]]) for a in (F, U))
        uv = vt[Tu].mean(1)
        c = px[(uv[:, 1] * H_).astype(int).clip(0, H_ - 1), (uv[:, 0] * W).astype(int).clip(0, W - 1)]
        au = self.yksikot["mouth-open"]
        liik = np.flatnonzero(np.abs(au).max(1) > 1e-5)
        suu = self.v[liik[self.v[liik, 2].argmax()]]
        pun = (c[:, 0] - c[:, 1] > .294) & (np.linalg.norm(self.v[T_].mean(1) - suu, axis=1) < .11)
        s_ = np.setdiff1d(np.unique(T_[pun]), np.unique(T_[~pun]))
        x = self.v[s_, 0]
        for n, d in self.yksikot.items():
            if n.startswith("mouth"):
                d[s_, 0] *= np.where(d[s_, 0] * x > 0, 0.0, 1.0)
        au[s_, 0] -= kavennus * x
        M.VIESTIT.append(f"suun sisäpinta {len(s_)} kärkeä")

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
        if getattr(self, "neule", None):                             # kyynärpään koukku ohjaa hihan poimuja
            b = bpy.data.actions.new(f"{self.nimi}_poimut")
            self.neule.animation_data_create()
            for p, k in zip("LR", self._koukku_id):
                o_, k_, r_ = (self.P[f"{n}.{p}"] for n in ("upperarm01", "lowerarm01", "wrist"))
                u_, w_ = k_ - o_, r_ - k_
                x = np.degrees(np.arccos(np.clip((u_ * w_).sum(1) / (np.linalg.norm(u_, axis=1) * np.linalg.norm(w_, axis=1)), -1, 1)))
                self._kayra(b, f'modifiers["Poimut"]["{k}"]', ruudut, np.clip((x - 10) / 90, 0, 1)[:, None], yksi=True)
            self.neule.animation_data.action = b
            if hasattr(b, "slots") and len(b.slots):
                self.neule.animation_data.action_slot = b.slots[0]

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
            pu = np.clip((e - .45) / .20, 0, 1)
            vapaa = e * pu * pu * (3 - 2 * pu) + .20 * (1 - pu * pu * (3 - 2 * pu))                 # rento käsi roikkuu lähes auki (mallin sormissa on lepoasennossa jo 20 asteen taive); nyrkki vain, kun otos pyytää sitä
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
                        k_ = -m * np.radians(e * (78 if o == 2 else 60) * M.sormien_porras(e, s) * (1 + (1 - oh) * np.clip((.62 - e) / .12, 0, 1) * (-.22, .22, -.36)[o - 1]))      # vapaa käsi: loiva kaari, jossa keskinivel taipuu eniten ja kärki vähiten, ei puolinyrkki
                    else:
                        k_ = m * np.radians(e * (10 if o == 1 else 32))
                    kv = np.stack([np.cos(k_ / 2), *(np.sin(k_ / 2) * ak[i] for i in range(3))], 1)
                    if s == 1:                   # nyrkissä peukalo taittuu sormien päälle (kulmat laskettu luuston mitoista)
                        rv = np.array(PEUKALO[o - 1]) * [1, m, m]
                        rv = self.lepo[n].T @ (C @ rv)
                        x = np.clip((e - .55) / .40, 0, 1)
                        x = np.maximum(x, .34 + .22 * np.clip((np.maximum(e, .48 * (1 - oh)) - .30) / .20, 0, 1)) if not getattr(self, "harallaan", False) else x      # rento käsi: peukalo etusormen vieressä, ei pihtiotteessa sitä vastapäätä; litteälläkin kämmenellä se on lähellä
                        x = (x * x * (3 - 2 * x))[:, None]
                        rv = ak[None] * k_[:, None] * (1 - x) + rv[None] * x
                        ku = np.linalg.norm(rv, axis=1, keepdims=True) + 1e-9
                        kv = np.concatenate([np.cos(ku / 2), np.sin(ku / 2) * rv / ku], 1)
                    if o == 1 and s in (1, 2, 4, 5):               # rento käsi: sormet ovat vierekkäin, eivät harallaan niin kuin mallin lepoasennossa
                        f0 = j[f"finger3-1.{p}"]["paa"] - j[f"wrist.{p}"]["paa"]
                        nk = np.cross(sivu, f0) * -m
                        nk = self.lepo[n].T @ (C @ (nk / np.linalg.norm(nk)))
                        va = (1 - oh) * np.clip((.70 - e) / .20, 0, 1)                      # vapaana roikkuva käsi: sormet kiinni toisissaan ja peukalo etusormen kyljessä niin kuin levossa olevalla kädellä (Niko 29.12.2026: "3 kertaa liian isot"; harottava käsi näyttää isolta)
                        ad = 0 * e if getattr(self, "harallaan", False) else m * np.radians({1: 0.0, 2: -10.5, 4: 6.5, 5: 11.0}[s] * (1 - va) + VIERESSA[s] * va) * (1 - .35 * np.clip(e / .8, 0, 1)) / 2      # mitattu lepoasennosta: sormet harottavat 14, 10 ja 8 astetta
                        w2, v2 = np.cos(ad), np.sin(ad)[:, None] * nk
                        w1, v1 = kv[:, 0], kv[:, 1:]
                        kv = np.column_stack([w1 * w2 - (v1 * v2).sum(1), w1[:, None] * v2 + w2[:, None] * v1 + np.cross(v1, v2)])
                    if (s, o) in NYRKKI and e.max() > .78:       # nyrkki sulkeutuu loppuun asti: jokainen sormi kämmeneen ja peukalo niiden päälle
                        rv = self.lepo[n].T @ (C @ (np.array(NYRKKI[s, o]) * [1, m, m]))
                        ku = np.linalg.norm(rv)
                        lop = np.r_[np.cos(ku / 2), np.sin(ku / 2) * rv / ku]
                        w_ = np.clip((e - .78) / .15, 0, 1)
                        w_ = (w_ * w_ * (3 - 2 * w_))[:, None]
                        kv = kv * np.where(kv @ lop < 0, -1, 1)[:, None]
                        kv = kv * (1 - w_) + lop * w_
                        kv /= np.linalg.norm(kv, axis=1, keepdims=True)
                    self.arm.pose.bones[n].rotation_mode = "QUATERNION"
                    self._kayra(a, f'pose.bones["{n}"].rotation_quaternion', np.asarray(ruudut)[harvat], kv[harvat])

    def tuulessa(self, suunta, voima=.5, puuska=.45, siemen=2, ohenna=True):
        """Tuuli tukkaan: suunta = mihin tuuli puhaltaa (x, y), voima painovoiman osina (.1 henkäys, .5 tuulinen, 1.5 myrsky; myös funktio sekunneista otoksen alusta). Kutsutaan ennen esitystä. ohenna=False: suortuvat pysyvät, vaikka tuuli on kova (tukka lentää kasvoista poispäin)."""
        d = np.array([suunta[0], suunta[1], 0.0]) / max(1e-9, math.hypot(suunta[0], suunta[1]))
        si = np.array([-d[1], d[0], .35])
        r = np.random.default_rng(siemen).uniform(0, 6.283, 6)
        def f(t):
            v = voima(t) if callable(voima) else voima + 0 * t
            pu = .5 * np.sin(2.1 * t + r[0]) + .3 * np.sin(4.7 * t + r[1]) + .2 * np.sin(9.1 * t + r[2])
            sv = .6 * np.sin(3.3 * t + r[3]) + .4 * np.sin(7.3 * t + r[4])
            return (v * (1 + puuska * pu))[:, None] * d + (v * puuska * .55 * sv)[:, None] * si
        self.tuuli = f
        if TARKKA and ohenna and "edessa" in self.hius.data.attributes:                                  # paksu suortuva näyttäisi tikulta silmän päällä
            at = self.hius.data.attributes
            e, x, k = (np.empty(len(self.hius.data.vertices), np.float32) for _ in range(3))
            for nimi, q in (("edessa", e), ("paksu", x), ("kimppu", k)):
                at[nimi].data.foreach_get("value", q)
            huippu = float(np.max(voima(np.linspace(0, 12, 60)))) if callable(voima) else float(voima)
            e = 1 - (1 - e) * np.float32(np.interp(huippu, [.6, 1.3], [0, 1]))                     # vain kovassa tuulessa; kevyt tuuli ei vie tukkaa silmille
            at["paksu"].data.foreach_set("value", x * e)
            at["kimppu"].data.foreach_set("value", np.where(x > 0, .5 + (k - .5) * e, k))

    def _hiukset(self, a, ruudut):
        """Tukka on heiluri: latvat hakeutuvat sinne, minne painovoima, pään kiihtyvyys ja tuuli niitä vetävät, ja ylittävät kohtansa ennen kuin asettuvat."""
        H = self.Gb["head"]
        paa = self.P["head"] + H @ (C @ self.hius_kesk)
        n, ali = len(ruudut), 6
        dt = 1 / N.FPS / ali
        kvH = [Matrix(h.tolist()).to_quaternion() for h in H]
        yd = np.exp(-.5 * (np.arange(-6, 7) / 1.6) ** 2); yd /= yd.sum()
        sil = np.stack([np.convolve(np.pad(paa[:, i], 6, mode="reflect", reflect_type="odd") if n > 7 else np.pad(paa[:, i], 6, mode="edge"), yd, "valid") for i in range(3)], 1)
        ki = np.gradient(np.gradient(sil, axis=0), axis=0) * N.FPS ** 2 / 9.81 if n > 3 else 0 * paa
        ki *= np.minimum(1, 1.1 / (np.linalg.norm(ki, axis=1, keepdims=True) + 1e-9))
        veto = np.array([0, 0, -1.0]) - .8 * ki
        if getattr(self, "ajossa", False) and n > 3:                                            # pyörän selässä tukka lentää taakse: ilmavirta kasvaa vauhdin neliönä
            v_ = np.gradient(sil, axis=0) * N.FPS
            veto = veto - .017 * np.linalg.norm(v_, axis=1, keepdims=True) * v_
        if getattr(self, "tuuli", None):
            veto = veto + self.tuuli(np.asarray(ruudut, float) / N.FPS)
        veto[:, 2] = np.minimum(veto[:, 2], -.25)
        z = np.array([0, 0, 1.0])
        kul = np.arange(SEKTORIT) / SEKTORIT * 2 * math.pi
        ulos = np.stack([np.sin(kul), 0 * kul, np.cos(kul)], 1) @ C.T
        etu = .30 + .70 * (.5 - .5 * np.cos(kul)) ** .8                                         # kasvojen puolella hiukset ovat korvien takana: ne eivät valahda silmille, kun pää painuu
        tavo = [[None] * n for _ in range(SEKTORIT)]
        for i in range(n):
            ylos = H[i] @ z
            pysty = (K.pienin_kierto(ylos, z) if ylos[2] > -.95 else np.eye(3)) @ H[i]
            py = Matrix(pysty.tolist()).to_quaternion()
            py = -py if py.dot(kvH[i]) < 0 else py
            for k in range(SEKTORIT):
                u = pysty @ ulos[k]
                v = veto[i].copy()
                v[:2] -= .8 * min(0.0, float(v[:2] @ u[:2])) * u[:2]                    # päätä kohti tukka ei pääse: se painuu vain vasten
                q = Matrix(K.pienin_kierto(-z, v / np.linalg.norm(v)).tolist()).to_quaternion() @ kvH[i].slerp(py, float(etu[k]))
                tavo[k][i] = -q if q.dot(kvH[i]) < 0 else q
        siir = (paa - self.kantaja - self.hius_paa) @ self.hius_lepo
        def talteen(nimi, R):
            self._kvkayra(a, nimi, ruudut, R)
            self._kayra(a, f'pose.bones["{nimi}"].location', ruudut, siir)
        talteen("hius0", np.stack([self.hius_lepo.T @ np.array(q.to_matrix()) @ self.hius_lepo for q in kvH]))
        for t, (roik, taaj, vaim, raja) in enumerate(TASOT):
            for k in range(SEKTORIT if t else 0):
                lk = 2 * math.pi * taaj * (1 + .11 * math.sin(2.4 * k + t))
                q, om, R = kvH[0].slerp(tavo[k][0], roik), np.zeros(3), np.empty((n, 3, 3))
                ed = q
                for i in range(n):
                    tav = kvH[i].slerp(tavo[k][i], roik)
                    for j in range(ali if i else 0):
                        e = ed.slerp(tav, (j + 1) / ali) @ q.inverted()
                        e = -e if e.w < 0 else e
                        ax, an = e.to_axis_angle()
                        om += (np.array(ax) * an * lk * lk - 2 * vaim * lk * om) * dt
                        w = np.linalg.norm(om)
                        if w > 1e-6:
                            q = Quaternion(tuple(om / w), float(w * dt)) @ q
                            q.normalize()
                        e = tav @ q.inverted()                                                   # tukka ei irtoa päälaelta kovassakaan nykäyksessä
                        e = -e if e.w < 0 else e
                        ax, an = e.to_axis_angle()
                        if an > raja:
                            q, om = Quaternion(ax, -raja) @ tav, om * .5
                    ed = tav
                    R[i] = self.hius_lepo.T @ np.array(q.to_matrix()) @ self.hius_lepo
                talteen(f"hius{t}_{k}", R)


def iho_hihan_alta(h):
    """Käsivarren iho hihan alla jätetään piirtämättä (jokaisessa kangasotoksessa, demo.nayttele). Kangas lasketaan kokonaisille ruuduille, mutta iholla on liike-epäterävyys: kun kädet lentävät ylös, iho ehti kahdessa ruudussa hihan ulkopuolelle. Hihansuun alle jää sentti ihoa, ja ranne on siinä hiukan ohuempi: 3,5 sentin kaistale kuulsi hihan läpi, kun käsi heilahti (4K, 29.12.2026).
    h.ranne_syvalle = True ennen esitystä: otokset, joissa kamera näkee hihan sisään (a04 ja muu pyöräily, y02b, y18, y18b, m08b, m09b). Sentin kaistale loppui silloin näkyviin ja hihansuussa oli musta aukko."""
    ob, j = h.ob, h.luut
    if ob.vertex_groups.get("_hihan_alla"):
        return
    syv, kaista, KAISTA = getattr(h, "ranne_syvalle", False), {}, .060
    co = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    co, alla = co.reshape(-1, 3), np.zeros(len(ob.data.vertices), bool)
    alku = co.copy()
    for p in "LR":
        W, E, S = (C @ np.asarray(j[f"{l}.{p}"]["paa"], float) for l in ("wrist", "lowerarm01", "upperarm01"))
        for a, b, x0, x1, r in ((W, E, .010, 1.0, .075), (E, S, 0.0, .80, .095)):          # kyynärvarsi sentin ranteesta kyynärpäähän, olkavarsi melkein hartiaan
            L = np.linalg.norm(b - a)
            t = (co - a) @ (b - a) / L
            alla |= (t > x0) & (t < x1 * L) & (np.linalg.norm(co - a - t[:, None] * (b - a) / L, axis=1) < r)
        L = np.linalg.norm(E - W)                                                             # ranne ohenee hihansuun kohdalta 14 % ja palaa kämmeneen mennessä omaan paksuuteensa
        t = (co - W) @ (E - W) / L
        r = co - W - t[:, None] * (E - W) / L
        lah = (np.linalg.norm(r, axis=1) < .075) * (t < .30)
        w = np.clip((t if syv else t + .022) / (.045 if syv else .020), 0, 1) * lah              # syvälle näkyvä ranne ohenee vasta hihan sisällä
        co -= ((.30 if syv else .14) * w * w * (3 - 2 * w))[:, None] * r
        if syv:
            kaista[p] = np.where((t > -.010) & lah & (t < KAISTA), np.clip((t + .010) / (KAISTA + .010), .01, 1), 0)
    for avain in ([ob.data.shape_keys.key_blocks] if ob.data.shape_keys else []):
        for q in avain:
            v = np.empty(len(co) * 3, np.float32)
            q.data.foreach_get("co", v)
            q.data.foreach_set("co", (v + (co - alku).ravel()).astype(np.float32))
    ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
    ob.data.update()
    if syv:                                                                                   # hihan nurja puoli on samaa lankaa: varjossa tummansininen, ei musta
        for q in [q for m in h.neule.data.materials if m and m.node_tree for q in m.node_tree.nodes if q.type == "VECT_MATH" and q.operation == "MULTIPLY"]:
            if np.allclose(q.inputs[1].default_value[:], (.22, .22, .25), atol=1e-4): q.inputs[1].default_value = (.85, .85, .90)
    for p, x in kaista.items():                                                               # ranteen kaistale hihan sisällä: 6,5 cm hihansuusta, kun käsi on rauhassa, ja puoli senttiä, kun se lentää. Leikkauskohta vaihtuu vain ruutujen välissä, joten liike-epäterävyys säilyy
        alla &= ~(x > 0)
        gp = ob.vertex_groups.new(name=f"_kaista_{p}")
        for i in np.flatnonzero(x > 0): gp.add([int(i)], float(x[i]), "REPLACE")
        m = ob.modifiers.new(f"Kaista {p}", "MASK")
        m.vertex_group, m.invert_vertex_group, m.use_smooth = gp.name, True, True
        P = np.asarray(h.P[f"wrist.{p}"], float) - np.asarray(h.P["root"], float)
        v = np.linalg.norm(np.gradient(P, axis=0), axis=1)                                    # m ruudussa vartaloon nähden: koko hahmon kulku (myös pyörällä) sumentaa hihan samalla tavalla kuin käden
        for i, y in enumerate((.006 + .059 * np.clip((.030 - v) / .015, 0, 1)) / (KAISTA + .010)):
            m.threshold = float(y)
            m.keyframe_insert("threshold", frame=i + .5)
        for c in ob.animation_data.action.fcurves:
            if c.data_path == f'modifiers["{m.name}"].threshold':
                for k in c.keyframe_points: k.interpolation = "CONSTANT"
    g = ob.vertex_groups.new(name="_hihan_alla")
    g.add([int(i) for i in np.flatnonzero(alla)], 1.0, "REPLACE")
    m = ob.modifiers.new("Hihan alla", "MASK")
    m.vertex_group, m.invert_vertex_group = "_hihan_alla", True
    M.VIESTIT.append(f"hihan alla {int(alla.sum())} / {len(alla)} kärkeä, korkein {co[alla][:, 2].max():.2f} m, lähin pää {np.abs(co[alla][:, 0]).min():.2f} m keskiviivasta")


def kaula_kauluksen_alle(h, syv=.007):
    """Otoksiin, joissa pää on takakenossa (k02 huuto, y19b kädet aurinkoa kohti): kaulan etuosa pullistui kauluksen reunan yli pieneksi ihonväriseksi läpäksi (erottuu 4K:ssa). Kauluksen kohdalla kaulan ihoa vedetään sisäänpäin; reunan yläpuolella mikään ei muutu."""
    pe = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    ob, j = h.ob, h.luut
    ne = next(q for q in h.vaatteet if q.name.endswith("neule"))

    def lue(kohde):
        co = np.empty(len(kohde) * 3, np.float32)
        kohde.foreach_get("co", co)
        return co.reshape(-1, 3)
    al, yl = (C @ np.asarray(j[l]["paa"], float) for l in ("neck01", "head"))
    ak = (yl - al) / np.linalg.norm(yl - al)
    et = C @ np.array([0, 0, 1.0])
    et = et - ak * (et @ ak)
    et /= np.linalg.norm(et)
    si = np.cross(ak, et)

    def osat(P):
        t = (P - al) @ ak
        r = P - al - t[:, None] * ak
        return t, r, np.linalg.norm(r, axis=1), (np.arctan2(r @ si, r @ et) / (2 * np.pi) * 32).astype(int) % 32
    tn, _, dn, kn = osat(lue(ne.data.vertices))
    lahi = (dn < .10) & (tn > -.08) & (tn < .16)
    reuna = np.array([tn[lahi & (kn == q)].max() if (lahi & (kn == q)).any() else np.nan for q in range(32)])
    reuna = np.where(np.isnan(reuna), np.nanmedian(reuna), reuna)
    V = lue(ob.data.vertices)
    tv, rv, dv, kv = osat(V)
    w = pe(reuna[kv] + .008 - tv, 0, .014) * pe(tv - reuna[kv] + .10, 0, .03) * (dv < .105)
    siirto = (-rv / np.maximum(dv, 1e-6)[:, None] * (syv * w)[:, None]).astype(np.float32)
    ob.data.vertices.foreach_set("co", (V + siirto).ravel())
    if ob.data.shape_keys:                                                                # ilmeet ovat muotoavaimia: sama siirto kaikkiin
        for a in ob.data.shape_keys.key_blocks:
            a.data.foreach_set("co", (lue(a.data) + siirto).ravel())
    M.VIESTIT.append(f"kaula kauluksen alla: {int((w > .5).sum())} kärkeä, reuna {reuna.min() * 100:.1f}..{reuna.max() * 100:.1f} cm kaulan juuresta")


def kantapaa_kengassa(h, taite=(-.180, -.120), nilkka=(.098, .155)):
    """Otoksiin, joissa nilkka on jyrkässä kulmassa ja kengät näkyvät (y18, y18b, y19): vaatteen omissa painoissa kengän kantaosasta puolet seurasi säärtä ja neljännes varpaita, joten kenkä venyi kumina ja sukan kantapää irtosi siitä. Tässä kenkä seuraa jalkaterää ja taipuu vain päkiästä (taite: eteen, m), ja sukka seuraa jalkaterää kengän reunaan asti ja vasta siitä ylöspäin säärtä (nilkka: korkeus, m).
    Kutsutaan ennen esitystä; muiden otosten kengät pysyvät ennallaan."""
    pe = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    ob = next(q for q in h.vaatteet if q.name.endswith("kengat"))
    from mathutils.bvhtree import BVHTree
    me, n = ob.data, len(ob.data.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) / h.ko
    osa = np.arange(n)                                                                    # irralliset kappaleet: kaksi kenkää ja kaksi sukkaa
    r = np.array([tuple(e.vertices) for e in me.edges])
    while True:
        q = osa.copy()
        np.minimum.at(q, r[:, 0], osa[r[:, 1]])
        np.minimum.at(q, r[:, 1], osa[r[:, 0]])
        q = q[q]
        if (q == osa).all():
            break
        osa = q
    sukka = np.zeros(n, bool)
    for k in np.unique(osa):
        sukka[osa == k] = co[osa == k, 2].max() > .15                                      # sukan varsi nousee nilkan yli
    puu = BVHTree.FromPolygons((co * h.ko).tolist(), [tuple(q.vertices) for q in me.polygons if not sukka[q.vertices[0]]])
    for i in np.flatnonzero(sukka & (co[:, 1] > 0) & (co[:, 2] > .05) & (co[:, 2] < .096)):      # sukan kantapää kiinni kantaosaan: väliä jää 1,5 mm
        x, _, _, d = puu.find_nearest(Vector((co[i] * h.ko).tolist()))
        me.vertices[i].co += (x - me.vertices[i].co) * (max(0.0, 1 - .0015 / max(d, 1e-6)) * float(pe(co[i, 1], 0, .015)) * float(pe(co[i, 2], .05, .062)))
    ob.vertex_groups.clear()
    for p, puoli in (("L", co[:, 0] > 0), ("R", co[:, 0] < 0)):
        saari = pe(co[:, 2], *nilkka) * sukka
        varvas = (1 - pe(co[:, 1], *taite)) * ~sukka
        for l, w in ((f"foot.{p}", 1 - saari - varvas), (f"lowerleg02.{p}", saari), (f"toe5-1.{p}", varvas)):
            g = ob.vertex_groups.new(name=l)
            for i in np.flatnonzero(puoli & (w > .001)):
                g.add([int(i)], float(w[i]), "REPLACE")
