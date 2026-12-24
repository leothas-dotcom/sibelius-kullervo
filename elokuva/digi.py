"""Digitaalinen Koli: sama maasto kuin oikeassa kuvassa, mutta piirrettynä korkeuskäyrinä, ruutuina ja pisteinä. Rintama lähtee yhdestä pisteestä (hänestä), ja sen takana maailma on oikea."""
import math

import bpy
import numpy as np

from solmut import S as _S

KESKUS = (0.0, -1.0)


def digitoi(m, laji, pohja=0.0, mitta=1.0, voima=1.0, kauas=None, sivulta=False):
    """Lisää aineeseen digitaalisen puolen. laji: maa, vesi, puu. Säädöt: rintama (m), aika (s), kaynti (0..1 käyrät piirtyvät alhaalta ylös), aalto (0..1).
    pohja: tätä matalammalla (m) ei piirretä käyriä, jotta tasainen järvi ei täplity omasta kohinastaan.
    mitta: paikan mittakaava (1 = Koli, käyräväli 10 m; .05 = metsäaukio, käyräväli puoli metriä). voima: viivojen kirkkaus. kauas: matka (m), jolla viivat häipyvät. sivulta: kamera katsoo vaakasuoraan, jolloin pystypinnan viiva pysyy ohuena."""
    s = _S(m.node_tree)
    ul = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    alku = ul.inputs[0].links[0].from_socket
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.n("ShaderNodeSeparateXYZ", {"Vector": P})
    x, y, z = k.outputs[0], k.outputs[1], k.outputs[2]
    r = s.v("LENGTH", s.n("ShaderNodeCombineXYZ", {"X": s.m("SUBTRACT", x, KESKUS[0]), "Y": s.m("SUBTRACT", y, KESKUS[1])}))
    d = s.n("ShaderNodeCameraData", ulos="View Distance")
    ri, ai, ka, aa = s.arvo("rintama", 0), s.arvo("aika", 0), s.arvo("kaynti", 1), s.arvo("aalto", 0)
    reuna = s.m("ADD", r, s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, .010 / mitta, 4, .6), .5), s.m("MULTIPLY", ri, .16)))
    lev = s.m("ADD", 6 * mitta, s.m("MULTIPLY", ri, .10))
    f = s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", s.m("SUBTRACT", reuna, ri), lev), -1, 0))                 # 1 = oikea maailma
    hr = s.m("MULTIPLY", s.m("MULTIPLY", f, s.m("SUBTRACT", 1, f)), 4)                                    # rintaman hehkuva reuna
    hr = s.m("POWER", hr, s.arvo("reunakapea", 1))                                                        # 1 = leveä hehku, 14 = ohut valorengas
    w = s.m("MULTIPLY", d, .00075)                                                                        # viivan leveys: noin pikseli joka etäisyydellä
    himm = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(r, 4200 * mitta, 8200 * mitta)), s.m("EXPONENT", s.m("MULTIPLY", d, -1 / (kauas or 9000 * mitta))))      # mallin reunat häipyvät mustaan
    if laji == "maa":
        nz = s.n("ShaderNodeSeparateXYZ", {"Vector": s.n("ShaderNodeNewGeometry", ulos="Normal")}, "Z")
        ti = s.m("SQRT", s.m("SUBTRACT", 1.0002, s.m("MULTIPLY", nz, nz)))
        ti = ti if sivulta else s.m("DIVIDE", ti, s.m("MAXIMUM", nz, .2))        # jyrkkyys
        def kayra(vali, pak):
            q = s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", z, vali)), .5))
            q = s.m("MULTIPLY", s.m("SUBTRACT", .5, q), vali)                                             # etäisyys lähimpään käyrään, m
            le = s.m("MULTIPLY", s.m("MULTIPLY", w, pak), s.m("ADD", ti, .02))
            return s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", q, le), .6, 1.5))
        e = s.m("MAXIMUM", s.m("MULTIPLY", kayra(10.0 * mitta, 1.0), .42), kayra(50.0 * mitta, 1.7))
        # yli menevä pyyhkäisy kirkastaa juuri syttyneen
        kor = s.m("DIVIDE", z, 255 * mitta)
        ylh = s.m("SUBTRACT", 1, kor)                                                                 # käyrät syttyvät huipulta alaspäin
        nak = s.m("SUBTRACT", 1, s.ala(s.m("SUBTRACT", ylh, s.m("MULTIPLY", ka, 1.25)), -.10, .0))
        juuri = s.m("EXPONENT", s.m("MULTIPLY", s.m("ABSOLUTE", s.m("SUBTRACT", ylh, s.m("MULTIPLY", ka, 1.25))), -16))
        if pohja:
            e = s.m("MULTIPLY", e, s.ala(s.m("ABSOLUTE", z), pohja * .6, pohja))
        e = s.m("MULTIPLY", s.m("MULTIPLY", e, nak), s.m("ADD", 1, s.m("MULTIPLY", juuri, 3.0)))
        v = s.vari(s.ala(kor, .05, .95), (.05, .42, .62), (1.0, .62, .22))
        e = s.m("ADD", s.m("MULTIPLY", e, 1.9), s.m("MULTIPLY", s.m("MULTIPLY", s.m("SUBTRACT", 1, nz), nak), .050))
    elif laji == "vesi":
        def ruutu(vali, pak):
            q = [s.m("MULTIPLY", s.m("SUBTRACT", .5, s.m("ABSOLUTE", s.m("SUBTRACT", s.m("FRACT", s.m("DIVIDE", c, vali)), .5))), vali) for c in (x, y)]
            return [s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", c, s.m("MULTIPLY", w, pak)), .6, 1.6)) for c in q]
        a, b = ruutu(100.0, 1.0)
        a2, b2 = ruutu(100.0, 3.2)
        pis = s.m("MULTIPLY", a2, b2)                                                                      # pisteet ruutujen risteyksissä
        # aaltoileva kuvio: valo kulkee ruudukossa jousten kahdeksasosien tahdissa
        vai = s.m("SUBTRACT", s.m("MULTIPLY", s.m("ADD", s.m("MULTIPLY", x, .8), s.m("MULTIPLY", y, .6)), 2 * math.pi / 1500), ai)
        al = s.m("POWER", s.m("ADD", .5, s.m("MULTIPLY", s.m("SINE", vai), .5)), 3)
        e = s.m("MULTIPLY", s.m("ADD", s.m("MULTIPLY", s.m("MAXIMUM", a, b), .17), s.m("MULTIPLY", pis, s.m("ADD", .30, s.m("MULTIPLY", al, 4.0)))), aa)
        v = (.06, .46, .70)
    else:
        kr = s.attr("karki", "Fac")
        sat = s.n("ShaderNodeObjectInfo", ulos="Random")
        tu = s.m("POWER", s.m("ADD", .5, s.m("MULTIPLY", s.m("SINE", s.m("ADD", s.m("MULTIPLY", ai, .7), s.m("MULTIPLY", sat, 40))), .5)), 4)
        e = s.m("MULTIPLY", s.m("MULTIPLY", kr, s.m("ADD", .10, s.m("MULTIPLY", tu, .55))), s.arvo("pisteet", 0))
        v = s.vari(s.ala(z, 10, 240), (.10, .62, .60), (1.0, .70, .34))
    em = s.n("ShaderNodeEmission", {"Color": v, "Strength": s.m("MULTIPLY", s.m("MULTIPLY", e, himm), voima)})
    he = s.n("ShaderNodeEmission", {"Color": (.75, .95, 1.0), "Strength": s.m("MULTIPLY", hr, s.arvo("reunahehku", 1.2))})
    mx = s.n("ShaderNodeMixShader", {0: f, 1: em, 2: alku})
    s.t.links.new(s.n("ShaderNodeAddShader", {0: mx, 1: he}).outputs[0], ul.inputs[0])


def saada(nimet, **k):
    for n in nimet:
        m = bpy.data.materials.get(n)
        if m:
            for a, x in k.items():
                if a in m.node_tree.nodes:
                    m.node_tree.nodes[a].outputs[0].default_value = float(x)
