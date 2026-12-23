"""Kullervon ulkonäkö: savinen iho, siniset sukat, kultaiset hiukset, silmät. Perustuu nayttamo.Kullervoon."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

import keho as K
import nayttamo as N
from solmut import uusi

TASOT = [(.0, 9.0, .9), (.22, 5.2, .55), (.42, 3.7, .42), (.58, 2.8, .36)]   # (roikunta, ominaistaajuus Hz, vaimennus) hiuksen juuresta kärkeen


def iho(savi=.62, silmat=False):
    m, s, ulos = uusi("Iho")
    p = s.attr("lepo")
    iso = s.kohina(p, 5.0, 7, .6, .4)
    keski = s.kohina(p, 23.0, 6, .6)
    hieno = s.kohina(p, 260.0, 3, .6)
    ihov = s.vari(s.ala(keski, .35, .7), (.47, .25, .165), (.60, .355, .25))
    # punakkuus: kyynärpäät, polvet, sormet, nenä, korvat
    ihov = s.vari(s.m("MULTIPLY", s.attr("puna", "Fac"), .55), ihov, (.50, .17, .12))
    maski = s.ala(s.m("ADD", s.m("ADD", s.m("MULTIPLY", iso, .75), s.m("MULTIPLY", keski, .35)), s.attr("savisuus", "Fac")), 1.16 - savi * .78, 1.30 - savi * .78)
    saviv = s.vari(s.ala(iso, .3, .75), (.150, .098, .072), (.285, .205, .150))
    saviv = s.vari(s.ala(hieno, .3, .8), saviv, (.36, .275, .21), "MIX")
    sarot = s.halkeama(s.v("ADD", p, s.v("SCALE", s.kohina(p, 30, 3, ulos="Color"), sk=.02)), 62)
    sarot2 = s.halkeama(p, 170)
    rako = s.m("MULTIPLY", s.m("SUBTRACT", 1.0, s.ala(sarot, .0, .055)), maski)
    v = s.vari(maski, ihov, saviv)
    v = s.vari(s.m("MULTIPLY", rako, .8), v, (.055, .030, .022))
    kork = s.m("ADD", s.m("MULTIPLY", s.m("SUBTRACT", s.ala(sarot, 0, .07), 1), s.m("MULTIPLY", maski, .9)),
               s.m("ADD", s.m("MULTIPLY", s.m("MULTIPLY", s.ala(sarot2, 0, .12), maski), .16), s.m("ADD", s.m("MULTIPLY", hieno, .10), s.m("MULTIPLY", maski, .5))))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("ADD", s.m("MULTIPLY", maski, .28), .50),
                                         "Subsurface Weight": s.m("MULTIPLY", s.m("SUBTRACT", 1, maski), .22), "Subsurface Radius": (.012, .004, .002), "Subsurface Scale": 1.0,
                                         "Specular IOR Level": s.m("SUBTRACT", .42, s.m("MULTIPLY", maski, .22)), "Normal": s.kuoppa(kork, .55, .0035)})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def silma():
    m, s, ulos = uusi("Silma")
    r = s.attr("silmaR", "Fac")
    sade = s.kohina(s.v("MULTIPLY", s.attr("lepo"), (400, 400, 400)), 1.0, 3)
    iiris = s.vari(s.ala(sade, .3, .7), (.045, .12, .20), (.16, .30, .40))
    iiris = s.vari(s.ala(r, .36, .43), iiris, (.01, .02, .035))
    v = s.vari(s.ala(r, .17, .19), (.002, .002, .003), iiris)
    v = s.vari(s.ala(r, .42, .47), v, (.56, .50, .47))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .04, "Specular IOR Level": .6, "Coat Weight": .6, "Coat Roughness": .02})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def sukka():
    m, s, ulos = uusi("Sinisukka")
    uv = s.n("ShaderNodeUVMap", ulos="UV")
    p = s.attr("lepo")
    kude = s.n("ShaderNodeTexWave", {"Vector": s.v("MULTIPLY", p, (1, 1, 1)), "Scale": 190, "Distortion": .6, "Detail": 2}, "Fac", bands_direction="Y")
    neulos = s.n("ShaderNodeTexWave", {"Vector": p, "Scale": 150, "Distortion": 1.2, "Detail": 2}, "Fac", bands_direction="DIAGONAL")
    nk = s.m("MULTIPLY", kude, neulos)
    iso = s.kohina(p, 7, 6)
    v = s.vari(s.ala(iso, .3, .7), (.012, .040, .120), (.030, .085, .205))
    v = s.vari(s.ala(nk, .1, .9), s.v("MULTIPLY", v, (.55, .55, .6)), v)
    # savea lahkeissa
    y = s.n("ShaderNodeSeparateXYZ", {"Vector": p}, "Y")
    tomu = s.m("MULTIPLY", s.ala(s.m("ADD", y, s.m("MULTIPLY", s.m("SUBTRACT", iso, .5), .5)), .50, .08), .72)
    v = s.vari(tomu, v, (.30, .22, .165))
    # rypyt: polvitaive, nilkka, nivunen
    ry = s.n("ShaderNodeTexWave", {"Vector": s.v("MULTIPLY", p, (.6, 1, .6)), "Scale": 9.0, "Distortion": 7, "Detail": 3, "Detail Scale": 1.4}, "Fac", bands_direction="Y")
    kork = s.m("ADD", s.m("MULTIPLY", nk, .10), s.m("MULTIPLY", s.m("MULTIPLY", ry, s.attr("ryppy", "Fac")), 1.0))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .88, "Sheen Weight": .35, "Sheen Roughness": .5, "Sheen Tint": (.35, .5, .9), "Specular IOR Level": .15,
                                         "Normal": s.kuoppa(kork, .8, .008)})
    s.t.links.new(b.outputs[0], ulos.inputs[0])
    return m


def kulta(hehku=0.0):
    m, s, ulos = uusi("Kultahius")
    sav = s.attr("sav", "Fac")
    v = s.vari(sav, (.62, .31, .055), (.90, .60, .17))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .34, "Metallic": .35, "Specular IOR Level": .7, "Sheen Weight": .3,
                                         "Emission Color": (1.0, .55, .13), "Emission Strength": hehku})
    b.name = "kulta"
    s.t.links.new(b.outputs[0], ulos.inputs[0])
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
    else:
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


class Hahmo(N.Kullervo):
    def __init__(self, tarkkuus=2, savi=.62, hiukset=1.0):
        super().__init__(tarkkuus)
        me = self.ob.data
        v = self.v[self.vanha]
        self._attr(me, "lepo", v, "FLOAT_VECTOR")
        y = v[:, 1]
        # savea eniten käsivarsissa, hartioilla ja jaloissa, vähiten kasvoilla
        kas = np.clip((y - 1.47) / .08, 0, 1) * np.clip((v[:, 2] - .02) / .05, 0, 1)
        ran = np.clip((np.abs(v[:, 0]) - .30) / .35, 0, 1)
        self._attr(me, "savisuus", .16 * ran + .30 * np.clip((.25 - y) / .25, 0, 1) - .20 * kas)
        ny = lambda n: self.luut[n]["paa"]
        puna = sum(np.exp(-((v - ny(n)) ** 2).sum(1) / r ** 2) for n, r in (("lowerarm01.L", .05), ("lowerarm01.R", .05), ("wrist.L", .09), ("wrist.R", .09)))
        nena = v[(np.abs(v[:, 0]) < .02) & (y > 1.5)]
        nena = nena[np.argmax(nena[:, 2])]
        self.nena = nena
        puna = puna + 1.1 * np.exp(-((v - nena) ** 2).sum(1) / .022 ** 2) + 1.0 * np.clip((np.abs(v[:, 0]) - .078) / .012, 0, 1) * (y > 1.52)
        self._attr(me, "puna", np.clip(puna, 0, 1))
        r = np.zeros(len(v))
        for p in "LR":
            c = self.luut[f"eye.{p}"]["paa"]
            i = np.unique(np.concatenate([np.array(q.vertices) for q, e in zip(me.polygons, self.silma) if e]))
            i = i[np.sign(v[i, 0]) == np.sign(c[0])]
            c = (v[i].min(0) + v[i].max(0)) / 2
            d = v[i] - c
            r[i] = np.arccos(np.clip(d[:, 2] / np.linalg.norm(d, axis=1), -1, 1))
        self._attr(me, "silmaR", r)
        self.m_iho, self.m_silma, self.m_sukka, self.m_kulta = iho(savi), silma(), sukka(), kulta()
        me.materials.append(self.m_iho)
        me.materials.append(self.m_silma)
        me.polygons.foreach_set("material_index", self.silma.astype(np.int32))
        self._sukat()
        self._hiusluut()
        h = np.load(K.KEHO / "hius.npz")
        n = int(len(h["S"]) * hiukset)
        self.hius = _suortuvat("Hius", h["S"][:n], .00023 / max(.2, hiukset) ** .5, self.m_kulta, len(TASOT), self.arm, h["sav"][:n])
        self.m_kulma = kulta()
        self.m_kulma.node_tree.nodes["kulta"].inputs["Metallic"].default_value = 0
        for so in self.m_kulma.node_tree.nodes:
            if so.type == "MIX":
                so.inputs[6].default_value, so.inputs[7].default_value = (.10, .045, .012, 1), (.26, .13, .04, 1)
        self.kulma = _suortuvat("Kulmat", h["kulma"], .00012, self.m_kulma, 1, self.arm, np.random.default_rng(1).random(len(h["kulma"])) * .4)
        self._aseta_lepo_solmut()

    @staticmethod
    def _attr(me, nimi, x, tyyppi="FLOAT"):
        a = me.attributes.new(nimi, tyyppi, "POINT")
        a.data.foreach_set("vector" if tyyppi == "FLOAT_VECTOR" else "value", np.asarray(x, np.float32).ravel())

    def _aseta_lepo_solmut(self):
        pass

    def _sukat(self):
        """Siniset sukat: kehon alaosan pinta 5 mm ulompana; kehon peitetty osa poistetaan, ettei iho tule läpi."""
        me = self.ob.data
        v = self.v[self.vanha]
        y = v[:, 1]
        yla, ala = 1.005, .085
        maski = (y < yla) & (y > ala) & (np.abs(v[:, 0]) < .30)
        polyt = [tuple(p.vertices) for p, e in zip(me.polygons, self.silma) if not e and all(maski[i] for i in p.vertices)]
        kay = np.unique(np.concatenate([np.array(p) for p in polyt]))
        uusi_i = -np.ones(len(v), int)
        uusi_i[kay] = np.arange(len(kay))
        nr = np.empty(len(v) * 3, np.float32)
        me.vertices.foreach_get("normal", nr)
        nr = nr.reshape(-1, 3)
        co = v @ N.C.T
        reuna = np.clip((y - (yla - .035)) / .015, 0, 1)
        x = co + nr * (.0055 + .004 * reuna)[:, None]
        sarmat = {}
        for p in polyt:
            for a, b in zip(p, p[1:] + p[:1]):
                e = (min(a, b), max(a, b))
                sarmat[e] = sarmat.get(e, 0) + 1
        reunat = np.unique([i for e, q in sarmat.items() if q == 1 for i in e])
        yl = reunat[y[reunat] > .8]
        x[yl, 2] = yla + .012 - .018 * np.clip(v[yl, 2] / .12, -1, 1)
        al = reunat[y[reunat] < .3]
        x[al, 2] = ala
        m2 = bpy.data.meshes.new("Sukat")
        m2.from_pydata([tuple(q) for q in x[kay]], [], [[int(uusi_i[i]) for i in p] for p in polyt])
        m2.polygons.foreach_set("use_smooth", np.ones(len(polyt), bool))
        self._attr(m2, "lepo", v[kay], "FLOAT_VECTOR")
        yk = y[kay]
        ry = np.exp(-((yk - .16) / .07) ** 2) * 1.0 + .6 * np.exp(-((yk - self.luut["lowerleg01.L"]["paa"][1]) / .075) ** 2) + .55 * np.exp(-((yk - .90) / .06) ** 2) + .10
        self._attr(m2, "ryppy", ry)
        m2.materials.append(self.m_sukka)
        o = bpy.data.objects.new("Sukat", m2)
        bpy.context.scene.collection.objects.link(o)
        for g in self.ob.vertex_groups:
            o.vertex_groups.new(name=g.name)
        for k, i in enumerate(kay):
            for g in me.vertices[int(i)].groups:
                o.vertex_groups[g.group].add([k], g.weight, "REPLACE")
        a = o.modifiers.new("Luusto", "ARMATURE")
        a.object, a.use_deform_preserve_volume = self.arm, True
        ss = o.modifiers.new("Pehmennys", "SUBSURF")
        ss.levels = ss.render_levels = 1
        t = o.modifiers.new("Paksuus", "SOLIDIFY")
        t.thickness, t.offset = .003, -1
        o.parent = self.arm
        self.sukat = o
        # piilotetaan peitetty iho
        syva = (y < yla - .03) & (y > ala + .03) & (np.abs(v[:, 0]) < .30)
        g = self.ob.vertex_groups.new(name="_piilo")
        g.add(np.flatnonzero(syva).tolist(), 1.0, "REPLACE")
        mm = self.ob.modifiers.new("Piilo", "MASK")
        mm.vertex_group, mm.invert_vertex_group = "_piilo", True
        self.piilo = mm

    def _hiusluut(self):
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        p = N.C @ self.luut["head"]["paa"]
        for t in range(len(TASOT)):
            b = self.arm.data.edit_bones.new(f"hius{t}")
            b.head, b.tail = tuple(p), tuple(p + np.array([0, 0, .1]))
        bpy.ops.object.mode_set(mode="OBJECT")
        self.hius_lepo = np.array(self.arm.data.bones["hius0"].matrix_local)[:3, :3]
        self.hius_paa = p

    def liiku(self, ruudut, G, lantio, paikka=(0, 0), suunta=0.0, kourat=.35, keskita=None, tuuli=None):
        super().liiku(ruudut, G, lantio, paikka, suunta, kourat, keskita)
        cs, sn = math.cos(suunta), math.sin(suunta)
        Y = np.array([[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]])
        P = K.nivelet(self.luut, {k: np.einsum("ij,njk->nik", Y, g) for k, g in G.items()}, self.lantio @ N.C)
        self.P = {k: p @ N.C.T for k, p in P.items()}
        paa = self.P["head"]
        H = np.einsum("ij,njk,kl->nil", N.C @ Y, G["head"], N.C.T)
        n = len(ruudut)
        kvH = [Matrix(h.tolist()).to_quaternion() for h in H]
        a = self.arm.animation_data.action
        ali = 6
        dt = (ruudut[1] - ruudut[0]) / N.FPS / ali if n > 1 else 1 / 144
        for t, (roik, taaj, vaim) in enumerate(TASOT):
            q = kvH[0].copy()
            tav0 = self._tavoite(H[0], kvH[0], roik)
            q = tav0.copy()
            om = np.zeros(3)
            kv = np.empty((n, 4))
            lk = (2 * math.pi * taaj)
            for i in range(n):
                tav = self._tavoite(H[i], kvH[i], roik)
                if t > 0 and i > 0:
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
                else:
                    q = tav.copy()
                R = np.array(q.to_matrix())
                loc = Matrix((self.hius_lepo.T @ R @ self.hius_lepo).tolist()).to_quaternion()
                kv[i] = loc
                if i and kv[i] @ kv[i - 1] < 0:
                    kv[i] = -kv[i]
            pb = self.arm.pose.bones[f"hius{t}"]
            pb.rotation_mode = "QUATERNION"
            self._kayra(a, f'pose.bones["hius{t}"].rotation_quaternion', ruudut, kv)
            self._kayra(a, f'pose.bones["hius{t}"].location', ruudut, (paa - self.hius_paa) @ self.hius_lepo)

    @staticmethod
    def _tavoite(H, q, roik):
        """Kärjet pyrkivät roikkumaan: kierto pystyyn (vain pään suunta säilyy) osuudella roik."""
        ylos = H @ np.array([0, 0, 1.0])
        a = K.pienin_kierto(ylos, np.array([0, 0, 1.0])) if ylos[2] > -.95 else np.eye(3)
        pysty = Matrix((a @ H).tolist()).to_quaternion()
        if pysty.dot(q) < 0:
            pysty = -pysty
        return q.slerp(pysty, roik)
