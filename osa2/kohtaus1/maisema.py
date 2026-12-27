"""Kohtauksen 1 paikka = hyväksytty tyylikoe (osa2/koe/ranta.py): ikihonka, kanervakallio, sininen järvi, harju ja kumpupilvet. Poika seisoo rantavedessä kallion edessä; oikealla niemi, jonka takaa joutsenet tulevat.
Maailma siirretään niin, että pojan paikka on (-.32, .15) kuten otoksissa."""
import math
import pathlib

import bpy
import numpy as np

import nayttamo as N
import paikat as Q
import liikkeet as LI
import rantavesi as RV

J = pathlib.Path(__file__).resolve().parents[2]
POIKA = (1.3, None)                                                                      # x kokeen mitoissa; y haetaan rantaviivasta
NIEMI = ((9.5, 25.0), (13, 26.5), (17, 28), (22, 30), (28, 33))                           # kärki ensin, siirretyn maailman metreinä


def kopio(KR, ni, x, y, ko, k, z):
    """Sama honka toisessa paikassa, käännettynä ja eri kokoisena."""
    q0 = bpy.data.objects[ni]; q = bpy.data.objects.new(f"toinen_{ni}", q0.data); bpy.context.scene.collection.objects.link(q); a, b = KR.HONKA["x"], KR.HONKA["y"]; c, s = math.cos(k) * ko, math.sin(k) * ko
    q.rotation_euler.z = k; q.scale = (ko, ko, ko * 1.1); q.location = (x - (a * c - b * s), y - (a * s + b * c), z - KR.MAA_Z * ko * 1.1); q.pass_index = q0.pass_index; return q


def pilvet_nousevat(t):
    """Kumpupilvet kasvavat koko jousiston paisutuksessa 20,5-26,4 (tapahtumat.json) ja ovat laulussa täydet."""
    q = bpy.data.objects["pilvet"]; q.animation_data_clear(); u = min(1, max(0, (t - 20.5) / 5.9)); u = u * u * (3 - 2 * u); k = .42 + .78 * u; q.scale = (.86 + .20 * u, 1, k); q.location = (10 * t / 5, 0, 340 * (1 - k))


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera):
    KR, S = LI.ranta(); s = o.s; r = np.random.default_rng(6); RA = KR.RA; print("siirto", S, file=loki)
    ennen = set(bpy.data.objects); KR.valo(o); KR.honka(o); KR.kallio(o); KR.harju(o)
    for q in set(bpy.data.objects) - ennen:
        if q.name.split(".")[0] in ("honka", "neulaset", "kallio", "kivet", "kanerva"): q.location.x += S[0]; q.location.y += S[1]
    pi = KR.pilvet(o)
    for x, z, k in ((-2100, 1500, .80), (900, 2300, .62)):                                    # ylempi pilvikerros avauskuvaa varten
        q = bpy.data.objects.new("ylapilvet", pi.data); bpy.context.scene.collection.objects.link(q); q.scale = (k * (-1 if x > 0 else 1), k, k * .8); q.location = (x, 900, z); q.pass_index = pi.pass_index; q.visible_shadow = q.visible_diffuse = False
    RV.pohja_ja_kivet(KR); vb, aika = RV.vesi(KR)
    for x, yy, ko, k in ((-9.0, -21.0, 1.25, 1.0), (-3.2, -23.5, 1.1, 2.4), (3.4, -22.0, 1.3, 3.7), (9.5, -20.5, 1.2, 5.0), (-15.5, -19.0, 1.2, .3)):      # metsänreuna rannan takana: näkyy, kun hän katsoo taakseen
        for ni in ("honka", "neulaset"): kopio(KR, ni, x, yy, ko, k, KR.MAA_Z).visible_shadow = False
    # niemi: matala kallio ja muutama mänty
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    for x, yy in NIEMI:
        for _ in range(3):
            t = int(r.integers(97)); v = v0 * (1 + .35 * RA.kohina(v0[:, 0] * 1.4 + t, v0[:, 1] * 1.4 + v0[:, 2], 1.0, 2, t)[:, None]) * [r.uniform(1.8, 3.2), r.uniform(1.4, 2.2), r.uniform(.45, .95)] + [x + r.normal(0, .9), yy + r.normal(0, .7), .05]; V.append(v); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(v)
    KR.aseta_id(Q.verkko("niemi", np.concatenate(V), np.concatenate(F), bpy.data.materials["Kallio"], dict(suunta=np.concatenate(D)), silea=True), "kallio")
    for x, yy, ko, k in ((12.2, 27.2, .62, 1.1), (15.0, 28.6, .80, 3.0), (18.5, 30.0, .70, 4.6), (22.5, 31.5, .85, .4), (27.0, 34.0, .78, 2.2)):      # niemen männyt ovat samaa lajia kuin rannan honka
        for ni in ("honka", "neulaset"):
            kopio(KR, ni, x, yy, ko, k, .25)
    # renderi ja maalarin ohjeet
    N.renderi(s, koko, naytteet, liike=False); s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *kamera); s.camera.data.clip_end, s.camera.data.sensor_fit = 9000, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2])); return dict(aika=aika)
