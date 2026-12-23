"""Blenderin puoli: Kullervo luustoineen, liikkeen kirjoitus avainruutuihin, renderin asetukset. Ajetaan Blenderin Pythonissa."""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keho as K  # noqa: E402

FPS = 24
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # MakeHuman -> Blender


def tyhjenna():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    return s


def renderi(s, koko=(1920, 1080), nayte=64, liike=True, suljin=0.5):
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    c = s.cycles
    c.device = "GPU"
    c.samples = nayte
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.denoiser = "OPTIX"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 3
    c.transmission_bounces = 6
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = koko
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = liike
    s.render.motion_blur_shutter = suljin
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 15


class Kullervo:
    def __init__(self, tarkkuus=1):
        k = K.lue_keho()
        self.v = k["v"].astype(float)
        self.luut, painot = K.lue_luusto(self.v)
        ryhma, tahot = k["ryhma"], k["tahot"]
        keep = (ryhma == "body") | (ryhma == "helper-l-eye") | (ryhma == "helper-r-eye")
        F = tahot[keep]
        kaytossa = np.unique(F[F >= 0])
        uusi = -np.ones(len(self.v), int)
        uusi[kaytossa] = np.arange(len(kaytossa))
        self.vanha = kaytossa
        me = bpy.data.meshes.new("Kullervo")
        faces = [[int(uusi[a]) for a in f if a >= 0] for f in F]
        me.from_pydata([tuple(p) for p in (self.v[kaytossa] @ C.T)], [], faces)
        uvl = me.uv_layers.new(name="UV")
        FU = k["tahot_uv"][keep]
        uvl.data.foreach_set("uv", k["vt"][np.concatenate([[a for a in f if a >= 0] for f in FU])].ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        self.silma = np.array([str(r).startswith("helper") for r in ryhma[keep]])
        self.ob = bpy.data.objects.new("Kullervo", me)
        bpy.context.scene.collection.objects.link(self.ob)
        # luusto
        arm = bpy.data.armatures.new("Luusto")
        self.arm = bpy.data.objects.new("Luusto", arm)
        bpy.context.scene.collection.objects.link(self.arm)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, d in self.luut.items():
            b = arm.edit_bones.new(n)
            b.head, b.tail = Vector(C @ d["paa"]), Vector(C @ d["loppu"])
            if d["vanh"]:
                b.parent = arm.edit_bones[d["vanh"]]
                b.use_connect = False
        bpy.ops.object.mode_set(mode="OBJECT")
        self.lepo = {n: np.array(arm.bones[n].matrix_local)[:3, :3] for n in self.luut}
        for n, w in painot.items():
            if n not in self.luut:
                continue
            g = self.ob.vertex_groups.new(name=n)
            for i, p in w:
                if uusi[i] >= 0:
                    g.add([int(uusi[i])], p, "REPLACE")
        m = self.ob.modifiers.new("Luusto", "ARMATURE")
        m.object = self.arm
        m.use_deform_preserve_volume = True
        self.ob.parent = self.arm
        ss = self.ob.modifiers.new("Pehmennys", "SUBSURF")
        ss.levels = ss.render_levels = tarkkuus

    def liiku(self, ruudut, G, lantio, paikka=(0, 0), suunta=0.0, kourat=0.35, keskita=None):
        """Kirjoittaa liikkeen avainruutuihin. ruudut: Blenderin ruudut; G, lantio: keho.siirra(); suunta radiaaneina pystyakselin ympäri."""
        cs, sn = math.cos(suunta), math.sin(suunta)
        Y = np.array([[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]])
        L = lantio.copy()
        o = keskita if keskita is not None else L[0].copy()
        L[:, 0] -= o[0]
        L[:, 2] -= o[2]
        L = L @ Y.T + np.array([paikka[0], 0, paikka[1]])
        n = len(ruudut)
        Gb = {l: np.einsum("ij,njk,kl->nil", C @ Y, g, C.T) for l, g in G.items()}
        Lb = L @ C.T
        self.lantio = Lb
        I = np.tile(np.eye(3), (n, 1, 1))
        a = bpy.data.actions.new("Liike")
        self.arm.animation_data_create()
        G_kaikki = {}
        for l, d in self.luut.items():
            q = d["vanh"]
            gp = G_kaikki[q] if q else I
            g = Gb.get(l, gp)
            G_kaikki[l] = g
            pb = self.arm.pose.bones[l]
            pb.rotation_mode = "QUATERNION"
            if l not in Gb:
                continue
            R = self.lepo[l]
            loc = np.einsum("ji,nkj,nkl,lm->nim", R, gp, g, R)      # R^T gp^T g R
            kv = np.array([Quaternion(Matrix(x.tolist()).to_quaternion()) for x in loc])
            for i in range(1, n):
                if kv[i] @ kv[i - 1] < 0:
                    kv[i] = -kv[i]
            self._kayra(a, f'pose.bones["{l}"].rotation_quaternion', ruudut, kv)
            if q is None:
                p = (Lb - C @ d["paa"]) @ R
                self._kayra(a, f'pose.bones["{l}"].location', ruudut, p)
        self.arm.animation_data.action = a
        if hasattr(a, "slots") and len(a.slots):
            self.arm.animation_data.action_slot = a.slots[0]
        self.kourat(kourat)

    @staticmethod
    def _kayra(a, polku, ruudut, arvot):
        for i in range(arvot.shape[1]):
            f = a.fcurves.new(polku, index=i)
            f.keyframe_points.add(len(ruudut))
            co = np.empty(2 * len(ruudut))
            co[0::2], co[1::2] = ruudut, arvot[:, i]
            f.keyframe_points.foreach_set("co", co)
            f.keyframe_points.foreach_set("interpolation", np.full(len(ruudut), 1))
            f.update()

    def kourat(self, e):
        """Sormien koukistus 0 (avoin) .. 1 (nyrkki); rennolla kädellä pikkusormi koukistuu eniten."""
        for p, m in (("L", 1), ("R", -1)):
            kam = Vector(C @ (self.luut[f"finger2-1.{p}"]["paa"] - self.luut[f"finger5-1.{p}"]["paa"])).normalized()
            for s in range(1, 6):
                for o in range(1, 4):
                    n = f"finger{s}-{o}.{p}"
                    if n not in self.luut:
                        continue
                    k = (e * (75 if o == 2 else 58) * (1 + .09 * (s - 3))) if s > 1 else e * (12 if o == 1 else 34)
                    pb = self.arm.pose.bones[n]
                    pb.rotation_mode = "QUATERNION"
                    ak = Matrix(self.lepo[n].tolist()).transposed() @ kam
                    if s == 1:
                        ak = Matrix(self.lepo[n].tolist()).transposed() @ Vector(C @ np.array([0, -m * 1.0, .3])).normalized()
                    pb.rotation_quaternion = Quaternion(ak, math.radians(-k * m if s > 1 else k * m * .5))


def kohti(ob, p, kallistus=0.0):
    d = Vector(p) - ob.location
    ob.rotation_euler = (d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), kallistus)).to_euler()


def kamera(s, paikka, kohde, pol=50, aukko=None):
    c = bpy.data.cameras.new("Kamera")
    c.lens = pol
    o = bpy.data.objects.new("Kamera", c)
    s.collection.objects.link(o)
    o.location = paikka
    kohti(o, kohde)
    if aukko:
        c.dof.use_dof = True
        c.dof.aperture_fstop = aukko
        c.dof.focus_distance = (Vector(kohde) - Vector(paikka)).length
    s.camera = o
    return o


def valo(s, paikka, kohde, teho, koko=1.0, vari=(1, 1, 1), nimi="Valo"):
    d = bpy.data.lights.new(nimi, "AREA")
    d.energy, d.size, d.color = teho, koko, vari
    o = bpy.data.objects.new(nimi, d)
    s.collection.objects.link(o)
    o.location = paikka
    kohti(o, kohde)
    return o


def aine(nimi, vari, karheus=.6, metalli=0.0, **muut):
    m = bpy.data.materials.new(nimi)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*vari, 1)
    b.inputs["Roughness"].default_value = karheus
    b.inputs["Metallic"].default_value = metalli
    for k, v in muut.items():
        b.inputs[k].default_value = v
    return m
