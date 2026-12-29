"""Blenderin puoli: tyhjä näyttämö, renderin asetukset, kamera, valot. Ajetaan Blenderin Pythonissa."""
import math
import os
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
    c.device = os.environ.get("LAITE", "GPU")                 # LAITE=CPU: koekuva, kun näytönohjain on varattu
    c.samples = nayte
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.denoiser = "OPTIX" if c.device == "GPU" else "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = 6
    c.volume_bounces = 0
    c.volume_step_rate, c.volume_max_steps = 3.0, 96               # lumipilvet: karkeampi askel, kohinanpoisto hoitaa loput
    c.transparent_max_bounces = 28                                # huuru, revontulet ja neulaset ovat läpinäkyviä kerroksia
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    if os.environ.get("HUIPPU") == "1":                         # vertailuvedos parhaalla laadulla (Niko 29.12.2026): puhdas valo, ei karkean tyylin elävää kohinaa. Elokuvan ajoihin ei vaikuta
        c.adaptive_threshold, c.denoiser, c.denoising_prefilter = .008, "OPENIMAGEDENOISE", "ACCURATE"
        c.denoising_use_gpu = c.device == "GPU"
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 10, 5, 6, 10
        c.volume_step_rate, c.volume_max_steps, c.transparent_max_bounces = 1.0, 512, 64
        c.sample_clamp_indirect = 12
    s.render.use_persistent_data = True
    for m in bpy.data.materials:                                  # hehkuvat pinnat (usva, käyrät, kiteet) näkyvät mutta eivät valaise: muuten jokainen puu olisi valonlähde ja ruutu maksaisi yli sekunnin turhaan
        m.cycles.emission_sampling = "NONE"
    s.render.resolution_x, s.render.resolution_y = koko
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = liike
    s.render.motion_blur_shutter = suljin
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 15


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
    if nimi in ("Viistovalo", "Taivasvalo", "Lampun kajo", "Tayte"):       # apuvalo ei heijastu lätäköistä neliönä
        o.visible_glossy = False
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


def kompositio(s, koko):
    """Valojen hehku, kevyt vinjetti ja linssin pieni väriero."""
    s.use_nodes = True
    t = s.node_tree
    t.nodes.clear()
    r, u = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite")
    g = t.nodes.new("CompositorNodeGlare")
    g.glare_type = "BLOOM"
    for k, v in (("Threshold", 1.1), ("Strength", .38), ("Size", .62), ("Saturation", .9)):
        if k in g.inputs:
            g.inputs[k].default_value = v
    g.quality = "HIGH"
    l = t.nodes.new("CompositorNodeLensdist")
    l.inputs["Dispersion"].default_value = .006
    e = t.nodes.new("CompositorNodeEllipseMask")
    for k, v in (("Size", (.98, .98)),):
        if k in e.inputs:
            e.inputs[k].default_value = v
    if hasattr(e, "mask_width"):
        try:
            e.mask_width, e.mask_height = .98, .98
        except Exception:
            pass
    b = t.nodes.new("CompositorNodeBlur")
    try:
        b.size_x = b.size_y = int(koko[0] * .22)
        b.filter_type = "FAST_GAUSS"
    except Exception:
        pass
    if "Size" in b.inputs:
        try:
            b.inputs["Size"].default_value = (koko[0] * .22,) * 2
        except Exception:
            b.inputs["Size"].default_value = 1.0
    m = t.nodes.new("CompositorNodeMixRGB")
    m.blend_type = "MULTIPLY"
    m.inputs[0].default_value = .42
    t.links.new(r.outputs["Image"], g.inputs[0])
    t.links.new(g.outputs[0], l.inputs[0])
    t.links.new(l.outputs[0], m.inputs[1])
    t.links.new(e.outputs[0], b.inputs[0])
    t.links.new(b.outputs[0], m.inputs[2])
    t.links.new(m.outputs[0], u.inputs[0])
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 97


def himmenna(o, a, b, x0, x1):
    """Koko kuvan valotus hetkestä a hetkeen b (0 = musta, 1 = täysi)."""
    def f(t, i):
        x = min(1.0, max(0.0, (t - a) / (b - a)))
        k = x0 + (x1 - x0) * x * x * (3 - 2 * x)
        o.s.view_settings.exposure = getattr(o, "valotus", 0) + (0 if k > .999 else max(-14, math.log2(max(k, 1e-4))))
    o.joka(f)


def ehja(f):
    """Onko ruutu tallessa kokonaan: kesken katkennut jpg päättyy ilman loppumerkkiä ja tehdään uudestaan."""
    if not f.exists() or f.stat().st_size < 1000:
        return False
    if f.suffix != ".jpg":
        return True
    with open(f, "rb") as q:
        q.seek(-2, 2)
        return q.read() == b"\xff\xd9"
