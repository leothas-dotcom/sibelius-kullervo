"""Kullervo aikuisena ja lapsena: keho, iho, vaatteet, hiukset, ja liikkeen (liike.Esitys) kirjoitus luustoon."""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import keho as K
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

# kasvojen lihakset: (ilmeyksikkö, paino). L/R tarkoittaa molempia puolia.
_LR = lambda n, w: [(n.replace("*", p), w) for p in ("left", "right")]
ILMEET = {
    "vakava": _LR("eyebrows-*-down", .35) + [("mouth-compression", .20)],
    "suru": _LR("eyebrows-*-inner-up", 1.0) + _LR("eyebrows-*-down", .15) + [("mouth-depression", .75), ("mouth-compression", .15)] + _LR("eye-*-slit", .35),
    "viha": _LR("eyebrows-*-down", 1.15) + _LR("nose-*-elevation", .55) + _LR("nose-*-dilatation", .6) + [("nose-compression", .4), ("mouth-compression", .55), ("mouth-retraction", .35)] + _LR("eye-*-slit", .45),
    "huuto": _LR("eyebrows-*-down", 1.0) + _LR("nose-*-elevation", .9) + _LR("nose-*-dilatation", .8) + [("mouth-open", .95), ("mouth-upward-retraction", .6), ("mouth-depression-retraction", .5), ("neck-platysma", .8)] + _LR("eye-*-slit", .5),
    "hapea": _LR("eyebrows-*-inner-up", .8) + _LR("eyebrows-*-down", .4) + [("mouth-compression", .75), ("mouth-depression", .35)] + _LR("eye-*-closure", .38),
    "hellyys": _LR("eyebrows-*-inner-up", .55) + [("mouth-corner-puller", .30), ("mouth-parling", .10)] + _LR("eye-*-slit", .15),
    "pelko": _LR("eyebrows-*-up", .7) + _LR("eyebrows-*-inner-up", .8) + _LR("eye-*-opened-up", .9) + [("mouth-parling", .45), ("mouth-open", .12)],
    "ilo": _LR("eyebrows-*-up", .3) + _LR("eye-*-slit", .4) + [("mouth-corner-puller", 1.0), ("mouth-open", .35), ("mouth-upward-retraction", .15)],
    "kiinni": _LR("eye-*-closure", 1.0),
}


def kuva(p, data=False):
    im = bpy.data.images.load(str(p), check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def m_iho(tie, muoto):
    """Ihokuva, pinnanalainen valo, huokoset. Säädöt: marka 0..1, polya 0..1 (betonipöly)."""
    m, s, ulos = uusi("Iho")
    uv = s.n("ShaderNodeUVMap", ulos="UV")
    p = s.attr("lepo")
    t = s.n("ShaderNodeTexImage", {"Vector": uv}, "Color", interpolation="Cubic")
    t.node.image = kuva(tie)
    ma, po = s.arvo("marka", 0), s.arvo("polya", 0)
    v = s.vari(.5, t, s.v("MULTIPLY", t, (.97, .86, .82)))
    v = s.vari(s.m("MULTIPLY", s.attr("puna", "Fac"), .35), v, s.v("MULTIPLY", v, (1.0, .62, .56)))
    pm = s.m("MULTIPLY", s.ala(s.m("ADD", s.kohina(p, 9, 7, .65), s.m("MULTIPLY", s.kohina(p, 60, 4), .3)), .50, .78), po)
    v = s.vari(s.m("MULTIPLY", pm, .8), v, (.33, .32, .31))
    huo = s.m("ADD", s.kohina(p, 900, 2, .6), s.m("MULTIPLY", s.kohina(p, 260, 3, .6), .6))
    karh = s.m("ADD", s.m("SUBTRACT", s.m("ADD", .46, s.m("MULTIPLY", s.kohina(p, 40, 4), .14)), s.m("MULTIPLY", ma, .34)), s.m("MULTIPLY", pm, .3))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": karh, "Subsurface Weight": .16, "Subsurface Radius": (.010, .0036, .0018), "Subsurface Scale": 1.0,
                                         "Specular IOR Level": s.m("ADD", .42, s.m("MULTIPLY", ma, .25)), "Normal": s.kuoppa(huo, .22 if muoto == "aikuinen" else .10, .0012)})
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


def m_vaate(nimi, diff, nor, savy=(1, 1, 1), karheus=.9, untuva=.2, sukka=None, pohja=None):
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
        v = s.v("SCALE", pohja, sk=s.ala(hv, .0, .12, .55, 1.7))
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
        n0 = s.n("ShaderNodeNormalMap", {"Color": nt, "Strength": 1.3}, "Normal")
    else:
        n0 = None
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": s.m("SUBTRACT", karheus, s.m("MULTIPLY", ma, .45)), "Specular IOR Level": s.m("ADD", .22, s.m("MULTIPLY", ma, .3)),
                                         "Sheen Weight": untuva, "Sheen Roughness": .45, "Normal": s.kuoppa(hieno, .35, .0016, n0)})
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


class Ihminen:
    def __init__(self, muoto="aikuinen", tarkkuus=1, hiukset=1.0, nimi=None):
        self.muoto, self.nimi = muoto, nimi or muoto
        k = K.lue_keho(muoto)
        self.v = k["v"].astype(float)
        self.luut, self.painot = K.lue_luusto(self.v)
        self._luusto()
        asu = ASUT[muoto]
        self.vaatteet, piilo = [], self._alla()
        self.materiaalit = {}
        for nimi_, kansio, d, n, om in asu["vaatteet"]:
            if d is None:
                kuvat = {p.name: p for p in Path(kansio).glob("*.png")}
                d = next((q for q in kuvat if "norm" not in q.lower() and "ao" not in q.lower() and "bump" not in q.lower() and "spec" not in q.lower()), None)
                n = next((q for q in kuvat if "norm" in q.lower()), None)
            if n and not (Path(kansio) / n).exists():
                n = None
            q = K.lue_vaate(kansio, self.v, self.painot)
            if nimi_ == "housut":
                self._lyhenna(q, asu["lahje"])
            if nimi_ == "neule":
                q["v"] = q["v"] + self._normaalit(q) * (.004 + .012 * np.clip((.78 - q["v"][:, 1]) / .25, 0, 1))[:, None]
            
            m = m_vaate(f"{self.nimi}_{nimi_}", Path(kansio) / d, Path(kansio) / n if n else None, **om)
            self.materiaalit[nimi_] = m
            self.vaatteet.append(self._osa(nimi_, q, m, tarkkuus))
        self.pohja = max(0.0, -min(q.min() for q in [np.array([v.co.z for v in o.data.vertices]) for o in self.vaatteet]))
        self._keho(k, asu, piilo, tarkkuus)
        for nimi_, kansio, m in (("silmat", SYS / "eyes/high-poly", m_silma(SYS / "eyes/materials" / asu["silma"])),
                                 ("hampaat", SYS / "teeth/teeth_base", m_kiilto("Hampaat", (.62, .58, .50), .25)),
                                 ("kieli", SYS / "tongue/tongue01", m_kiilto("Kieli", (.35, .10, .09), .3)),
                                 ("ripset", SYS / "eyelashes/eyelashes01", m_karva(SYS / "eyelashes/eyelashes01/eyelashes01.png", (.10, .055, .025))),
                                 ("kulmat", SYS / "eyebrows/eyebrow010", m_karva(SYS / "eyebrows/eyebrow010/eyebrow010.png", (.20, .105, .035)))):
            q = K.lue_vaate(kansio, self.v, self.painot)
            self.vaatteet.append(self._osa(nimi_, q, m, 0))
            self.kasvo_osat = getattr(self, "kasvo_osat", []) + [(self.vaatteet[-1], kansio)]
        if asu["huivi"]:
            self._huivi()
        if asu["reppu"]:
            self._reppu(asu["reppu"])
        self._ilmeet(k)
        h = np.load(K.KEHO / f"hius_{muoto}.npz")
        n = int(len(h["S"]) * hiukset)
        self.materiaalit["hius"] = m_hius()
        self.hius = _suortuvat(f"{self.nimi}_hius", h["S"][:n], (.00021 if muoto == "aikuinen" else .00017) / max(.2, hiukset) ** .5, self.materiaalit["hius"], len(TASOT), self.arm, h["sav"][:n])
        self.osat = [self.ob, self.hius, *self.vaatteet]

    # ----- rakennus -----
    @staticmethod
    def _normaalit(q):
        n = np.zeros_like(q["v"])
        for f in q["F"]:
            a, b, c = q["v"][f[0]], q["v"][f[1]], q["v"][f[2]]
            n[f] += np.cross(b - a, c - a)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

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
        out |= jalka & (v[:, 1] > (.20 if self.muoto == "aikuinen" else .23))
        kasi = np.array([l.startswith(("upperarm", "lowerarm")) for l in luu])
        ranne = np.minimum(*[np.linalg.norm(v - j[f"wrist.{p}"]["paa"], axis=1) for p in "LR"])
        out |= kasi & (ranne > .085 * ko)
        vart = np.array([l.startswith(("spine0", "breast", "clavicle", "shoulder")) for l in luu])
        aukko = (v[:, 2] > niska[2] - .02) & (np.abs(v[:, 0]) < .13 * ko) & (v[:, 1] > niska[1] - .27 * ko)
        out |= vart & (np.linalg.norm(v - niska, axis=1) > .14 * ko) & ~aukko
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
        self._luuta_pitkin(ob, tarkkuus)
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
        self.materiaalit["iho"] = m_iho(asu["iho"], self.muoto)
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

    def _huivi(self):
        """Harmaa villahuivi: kaksi kierrosta kaulan ympäri ja kaksi roikkuvaa päätä rinnalla."""
        ko = self.v[:K.VARTALO_N, 1].max() / 1.747
        nk = self.luut["neck01"]["paa"]
        r = np.random.default_rng(3)
        V, F, UV = [], [], []
        def nauha(kesk, sisa, lev, pak, m=14):
            """Litteä pehmeä putki: kesk (n, 3), sisa = suunta kaulasta ulos."""
            n0 = len(V)
            n = len(kesk)
            T = np.gradient(kesk, axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True)
            B = np.cross(T, sisa)
            B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
            O = np.cross(B, T)
            for i in range(n):
                for k in range(m):
                    a = 2 * np.pi * k / m
                    ry = 1 + .16 * np.sin(3 * a + i * .21) + .10 * np.sin(5 * a - i * .37)
                    V.append(kesk[i] + B[i] * np.cos(a) * lev[i] * ry + O[i] * np.sin(a) * pak[i] * ry)
                    UV.append((i / n * 9, k / m))
            for i in range(n - 1):
                for k in range(m):
                    F.append([n0 + i * m + k, n0 + i * m + (k + 1) % m, n0 + (i + 1) * m + (k + 1) % m, n0 + (i + 1) * m + k])
        for kier, (R, yy, kal) in enumerate(((.103, .008, .030), (.120, -.024, .046))):
            a = np.linspace(0, 2 * np.pi * 1.04, 64) + kier * 1.3
            e = np.stack([np.sin(a), np.zeros(64), np.cos(a)], 1)
            c = nk + np.array([0, yy, .012]) * ko + e * np.array([R * 1.02, 0, R * .96]) * ko
            c[:, 1] += (-kal * np.cos(a) + .008 * np.sin(2 * a + kier)) * ko
            nauha(c, e, np.full(64, .034 * ko) * (1 + .12 * np.sin(a * 3 + kier)), np.full(64, .019 * ko))
        vv = self.v[:K.VARTALO_N]
        for sx, y1, a0 in ((.052, -.34, .0), (-.020, -.27, .4)):
            n = 34
            s = np.linspace(0, 1, n)
            x = nk[0] + (sx + .012 * np.sin(s * 3 + a0)) * ko
            y = nk[1] + (-.055 + y1 * s) * ko
            z = np.array([vv[(np.abs(vv[:, 0] - xi) < .04 * ko) & (np.abs(vv[:, 1] - yi) < .03 * ko), 2].max() for xi, yi in zip(x, y)])
            z = np.convolve(np.pad(z, 4, mode="edge"), np.ones(9) / 9, "valid") + .034 * ko + .030 * ko * (1 - s) ** 3
            nauha(np.stack([x, y, z], 1), np.tile([0, 0, 1.0], (n, 1)), np.full(n, .047 * ko) * (1 + .1 * s), np.full(n, .0085 * ko))
        P = np.array(V)
        j, w, nimet = self._lahipainot(P, {"spine01", "spine02", "neck01", "clavicle.L", "clavicle.R", "spine03"})
        m, s, ulos = uusi("Huivi")
        uv = s.n("ShaderNodeUVMap", ulos="UV")
        ne = s.n("ShaderNodeTexWave", {"Vector": uv, "Scale": 7.0, "Distortion": 1.2, "Detail": 2}, "Fac", bands_direction="X")
        n2 = s.n("ShaderNodeTexWave", {"Vector": s.v("MULTIPLY", uv, (1, 9, 1)), "Scale": 2.0, "Distortion": 1.5, "Detail": 2}, "Fac", bands_direction="Y")
        hie = s.kohina(s.attr("lepo"), 380, 3, .7)
        v = s.vari(s.m("MULTIPLY", ne, n2), (.115, .118, .125), (.29, .29, .30))
        b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .95, "Sheen Weight": .7, "Sheen Roughness": .4, "Specular IOR Level": .1,
                                             "Normal": s.kuoppa(s.m("ADD", s.m("MULTIPLY", ne, n2), s.m("MULTIPLY", hie, .5)), .8, .004)})
        s.t.links.new(b.outputs[0], ulos.inputs[0])
        self.materiaalit["huivi"] = m
        self.vaatteet.append(self._osa("huivi", dict(v=P, F=F, FU=F, vt=np.array(UV), j=j, w=w, nimet=nimet), m, 1))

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
        c = np.array([0, yk, zs - d * .92 - .030 * ko])
        sakki(c, w, h, d)
        sakki(c + np.array([0, -h * .42, -d * .80]), w * .72, h * .40, d * .50)                    # tasku
        sakki(c + np.array([0, h * .70, -d * .10]), w * 1.03, h * .36, d * 1.08, e=.5)              # läppä
        n_sakki = len(V)
        for sx in (-1, 1):                                                                          # hihnat
            pis = []
            for q in np.linspace(0, 1, 30):
                a = np.interp(q, [0, .35, .62, 1], [0, 1, 2, 3])
                y = np.interp(a, [0, 1, 2, 3], [yk + h * .55, self.luut["shoulder01.L"]["paa"][1] + .06 * ko, self.luut["shoulder01.L"]["paa"][1] - .05 * ko, yk - h * .45])
                x = sx * np.interp(a, [0, 1, 2, 3], [.075, .108, .122, .150]) * ko
                eteen = q > .35
                lah = vv[(np.abs(vv[:, 0] - x) < .03 * ko) & (np.abs(vv[:, 1] - y) < .035 * ko)]
                z = (lah[:, 2].max() + .026 * ko if eteen else lah[:, 2].min() - .024 * ko) if len(lah) else 0
                if abs(q - .35) < .08:
                    z = np.interp(q, [.27, .43], [zs * .3, 0.06 * ko])
                    y = self.luut["shoulder01.L"]["paa"][1] + .088 * ko
                pis.append([x, y, z])
            pis = np.array(pis)
            for _ in range(5):
                pis[1:-1] = (pis[:-2] + 2 * pis[1:-1] + pis[2:]) / 4
            T = np.gradient(pis, axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True)
            ul = pis - np.array([0, self.luut["spine01"]["paa"][1], self.luut["spine01"]["paa"][2]])
            ul[:, 0] = 0
            S = np.cross(T, ul)
            S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
            O = np.cross(S, T)
            n0 = len(V)
            for i in range(len(pis)):
                for (u, o) in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                    V.append(pis[i] + S[i] * u * .021 * ko + O[i] * (o * .009 - .002) * ko * np.sign((O[i] * ul[i]).sum() + 1e-9))
                    UV.append((i / 6, .5 + .1 * u))
            for i in range(len(pis) - 1):
                for a in range(4):
                    F.append([n0 + 4 * i + a, n0 + 4 * i + (a + 1) % 4, n0 + 4 * i + 4 + (a + 1) % 4, n0 + 4 * i + 4 + a])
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
        for l, d in self.luut.items():
            q = d["vanh"]
            g, gp = self.Gb[l], self.Gb[q] if q else I
            if q is not None and (l not in e.G or np.abs(g - gp).max() < 1e-9):
                continue
            R = self.lepo[l]
            loc = np.einsum("ji,nkj,nkl,lm->nim", R, gp, g, R)
            self._kvkayra(a, l, ruudut, loc)
            if q is None:
                self._kayra(a, f'pose.bones["{l}"].location', ruudut, (self.P[l] - C @ d["paa"]) @ R)
        self._hiukset(a, ruudut)
        self._sormet(a, ruudut, e.t, kourat)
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

    def _sormet(self, a, ruudut, t, kourat):
        for ip, p in enumerate("LR"):
            k = kourat[ip] if isinstance(kourat, (tuple, list)) else kourat
            e = np.array([k(x) for x in t]) if callable(k) else np.full(len(t), float(k))
            harvat = slice(None) if callable(k) else slice(0, 1)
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
                        k_ = -m * np.radians(e * (78 if o == 2 else 60) * (1 + .10 * (s - 3)))
                    else:
                        k_ = m * np.radians(e * (10 if o == 1 else 32))
                    kv = np.stack([np.cos(k_ / 2), *(np.sin(k_ / 2) * ak[i] for i in range(3))], 1)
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
