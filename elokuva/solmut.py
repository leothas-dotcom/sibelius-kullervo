"""Apuri varjostimien kirjoittamiseen: solmu(tree, 'ShaderNodeX', sisääntulot...)."""
import bpy


class S:
    """Lyhyt kirjoitusasu solmuverkoille. Arvo on luku, vektori, solmu (ensimmäinen ulostulo) tai pistoke."""
    def __init__(self, tree):
        self.t = tree

    def n(self, laji, sis=None, ulos=None, **om):
        x = self.t.nodes.new(laji)
        for k, v in om.items():
            setattr(x, k, v)
        for k, v in (sis or {}).items():
            self.kiinni(x.inputs[k], v)
        return x if ulos is None else x.outputs[ulos]

    def kiinni(self, p, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, p)
        elif isinstance(v, bpy.types.Node):
            self.t.links.new(v.outputs[0], p)
        elif v is not None:
            if hasattr(p, "default_value"):
                d = p.default_value
                if hasattr(d, "__len__") and not isinstance(v, str):
                    v = tuple(v) if hasattr(v, "__len__") else (v,) * len(d)
                    if len(v) == 3 and len(d) == 4:
                        v = (*v, 1)
                p.default_value = v

    def m(self, op, a, b=None, c=None, raja=False):
        x = self.t.nodes.new("ShaderNodeMath")
        x.operation, x.use_clamp = op, raja
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.kiinni(x.inputs[i], v)
        return x.outputs[0]

    def v(self, op, a, b=None, sk=None):
        x = self.t.nodes.new("ShaderNodeVectorMath")
        x.operation = op
        self.kiinni(x.inputs[0], a)
        if b is not None:
            self.kiinni(x.inputs[1], b)
        if sk is not None:
            self.kiinni(x.inputs[3], sk)
        return x.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else x.outputs[0]

    def ala(self, x, a, b, c=0.0, d=1.0):
        """Pehmeä kuvaus a..b -> c..d."""
        r = self.t.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        for i, v in zip(("Value", "From Min", "From Max", "To Min", "To Max"), (x, a, b, c, d)):
            self.kiinni(r.inputs[i], v)
        return r.outputs[0]

    def vari(self, t, a, b, tapa="MIX"):
        x = self.t.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", tapa
        self.kiinni(x.inputs[0], t)
        self.kiinni(x.inputs[6], a)
        self.kiinni(x.inputs[7], b)
        return x.outputs[2]

    def kohina(self, vek, taajuus, tarkkuus=6, karheus=.55, vaaristys=0.0, ulos="Fac"):
        return self.n("ShaderNodeTexNoise", {"Vector": vek, "Scale": taajuus, "Detail": tarkkuus, "Roughness": karheus, "Distortion": vaaristys}, ulos)

    def halkeama(self, vek, taajuus, epa=1.0):
        return self.n("ShaderNodeTexVoronoi", {"Vector": vek, "Scale": taajuus, "Randomness": epa}, "Distance", feature="DISTANCE_TO_EDGE")

    def arvo(self, nimi, x=0.0):
        """Nimetty säätö, jota otos muuttaa: materiaali.node_tree.nodes[nimi]."""
        n = self.t.nodes.new("ShaderNodeValue")
        n.name = nimi
        n.outputs[0].default_value = x
        return n.outputs[0]

    def attr(self, nimi, ulos="Vector"):
        return self.n("ShaderNodeAttribute", ulos=ulos, attribute_name=nimi)

    def kuoppa(self, korkeus, voima=.3, matka=.01, normaali=None):
        return self.n("ShaderNodeBump", {"Strength": voima, "Distance": matka, "Height": korkeus, "Normal": normaali}, "Normal")


def uusi(nimi):
    m = bpy.data.materials.new(nimi)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    s = S(m.node_tree)
    ulos = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    return m, s, ulos
