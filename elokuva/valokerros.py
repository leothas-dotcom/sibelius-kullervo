"""Railojen valokerros: sama otos, mutta kuvassa on vain railot mittatietona. Kaikki muu peittää ne mustana, joten valo jää hänen, puiden ja penkan taakse.
R = railon peitto, G = peitto x matka iskukohdasta (0..MATKA m), B = peitto x tuoreus. soi.py tekee tästä musiikin mukana elävän valon.
Ajo: KERROS=1 ELOKUVA=alku ./elokuva/luonnos.sh ... (ruudut .png)"""
import bpy

from solmut import S

MATKA = 260.0
TURHAT = ("metsa", "vaara", "huuru", "jaa.", "kiteet")                 # eivät voi peittää railoja tai kuuluvat niiden taakse


def passiksi(o):
    r = [q for q in o.s.objects if q.name.startswith("jaarailot")]
    if not r:
        return False
    for q in list(o.s.objects):
        if q in r or q.type == "CAMERA":
            continue
        if q.type == "LIGHT" or q.name == "jaa" or q.name.startswith(TURHAT):
            q.hide_render = True
        else:
            q.is_holdout = True
    m = r[0].data.materials[0]
    s = S(m.node_tree)
    n = m.node_tree.nodes
    ul = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    ika = s.m("SUBTRACT", n["aika"].outputs[0], s.attr("hetki", "Fac"))
    c = s.m("SUBTRACT", 1.15, s.m("MULTIPLY", s.m("ABSOLUTE", s.attr("sivu", "Fac")), 1.15), raja=True)
    p = s.m("MULTIPLY", s.m("MULTIPLY", s.ala(c, .20, .85), s.ala(ika, 0, .04)), s.attr("voima", "Fac"))
    g = s.m("DIVIDE", s.attr("matka", "Fac"), MATKA, raja=True)
    b = s.m("EXPONENT", s.m("MULTIPLY", s.m("MAXIMUM", ika, 0), -.8))
    v = s.n("ShaderNodeCombineColor", {"Red": p, "Green": s.m("MULTIPLY", p, g), "Blue": s.m("MULTIPLY", p, b)})
    s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": v, "Strength": 1.0})}).outputs[0], ul.inputs[0])

    def asetus():
        q = o.s
        q.use_nodes = False
        q.render.film_transparent = True
        c_ = q.cycles
        c_.use_denoising, c_.use_adaptive_sampling, c_.samples = False, False, 24
        c_.max_bounces = c_.diffuse_bounces = c_.glossy_bounces = c_.transmission_bounces = 0
        q.view_settings.view_transform, q.view_settings.look, q.view_settings.exposure = "Raw", "None", 0
        q.render.image_settings.file_format, q.render.image_settings.color_mode, q.render.image_settings.color_depth = "PNG", "RGB", "16"
        if q.world and q.world.use_nodes:
            for x in q.world.node_tree.nodes:
                if x.type == "BACKGROUND":
                    x.inputs[1].default_value = 0
    o.asetus, o.paate = asetus, ".png"
    return True
