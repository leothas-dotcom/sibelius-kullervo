"""Taivas ja ilma. Taivas on valokuvattu (Poly Haven, CC0) ja käännetty niin, että sen aurinko on siinä, mistä kuvan valo tulee. Ilma on oikea ohut usva, jossa valo ja varjot näkyvät kiiloina.
Pohja on rauhallinen: mikään tässä ei liiku eikä välky itsestään. Kirkastuminen tulee otoksesta, eli musiikista (saada)."""
import math

import bpy

import jarvi as J
import paikat as Q
from solmut import S, uusi

HDR = J.D / "taivaat" / "hdr"
# nimi: (tiedosto, auringon atsimuutti kuvassa asteina)
TAIVAAT = {"ilta": ("belfast_sunset_puresky", 39.6), "aamu": ("wasteland_clouds_puresky", 35.9), "kuu": ("qwantani_moon_noon_puresky", 36.1)}


def taivaskuva(nimi, aurinko, teho=.55, savy=(1, 1, 1), katto=6.0, nakyva=2.2, hajavari=(.66, .92, 1.20)):
    """Valokuvattu taivas. aurinko = auringon kulma kuten valon rotation_euler z (0 = +y). katto = kirkkain sallittu arvo: itse aurinko tulee omasta valostaan."""
    f, az = TAIVAAT[nimi]
    w = bpy.data.worlds.new("Taivas " + nimi)
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes.clear()
    s = S(w.node_tree)
    ul = w.node_tree.nodes.new("ShaderNodeOutputWorld")
    mp = s.n("ShaderNodeMapping", {"Vector": s.n("ShaderNodeTexCoord", ulos="Generated")})
    mp.inputs["Rotation"].default_value = (0, 0, -math.radians(az) - (math.pi / 2 + aurinko))
    t = s.n("ShaderNodeTexEnvironment", {"Vector": mp.outputs[0]})
    t.image = bpy.data.images.load(str(HDR / f"{f}.hdr"), check_existing=True)
    v = s.v("MULTIPLY", s.v("MINIMUM", t.outputs[0], (katto,) * 3), savy)
    lp = s.n("ShaderNodeLightPath", ulos="Is Camera Ray")                                   # taivas näkyy kirkkaampana kuin se valaisee: aurinko ja varjot johtavat kuvaa
    b = s.n("ShaderNodeBackground", {"Color": s.v("MULTIPLY", v, hajavari), "Strength": s.arvo("hajavalo", teho)})
    c = s.n("ShaderNodeBackground", {"Color": v, "Strength": s.arvo("nakyva", teho * nakyva)})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: lp, 1: b, 2: c}).outputs[0], ul.inputs[0])
    return w


def ilmaa(tiheys=.0035, koko=(150, 170, 26), keski=(0, 45), vari=(1.0, .97, .95), suunta=.55):
    """Ohut pakkasusva, jossa auringon ja torven valo piirtyy kiiloiksi. Säätö: tiheys."""
    m, s, ul = uusi("Ilma")
    s.t.links.new(s.n("ShaderNodeVolumeScatter", {"Color": vari, "Density": s.arvo("tiheys", tiheys), "Anisotropy": suunta}).outputs[0], ul.inputs["Volume"])
    o = Q.laatikot("ilma", [(0, 0, 0)], [(1, 1, 1)], m)
    o.location, o.scale = (keski[0], keski[1], koko[2] / 2 - 4), koko
    return m
