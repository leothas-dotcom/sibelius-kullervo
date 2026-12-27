"""Matala rantavesi vastavalossa: pyöreät rantakivet, pohja kuultaa läpi, aurinko matalalla järven päällä (Edelfelt 1884, Halonen 1891)."""
import importlib.util
import math
import pathlib

import bpy
import numpy as np

import nayttamo as N
import paikat as Q
from solmut import S, uusi

J = pathlib.Path(__file__).resolve().parents[2]
KAMERA = ((.10, -4.10, 1.22), (.20, .6, .66), 55)
AURINKO = (math.radians(-66), math.radians(20))                                          # vastavalo oikealta järven yli


def pohja(x, y): return -.10 + .035 * np.sin(x * 1.3 + y) + np.where(y < -1.1, (-1.1 - y) * .15, 0) - np.clip(y - .8, 0, 40) * .055


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera=None):
    sp = importlib.util.spec_from_file_location("kesaranta", J / "osa2/koe/ranta.py"); KR = importlib.util.module_from_spec(sp); sp.loader.exec_module(KR); s = o.s; r = np.random.default_rng(4); RA = KR.RA
    # taivas: vaalea hopea, hidas pilviharso, auringon puolella kerma
    w = bpy.data.worlds.new("Ilta"); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); k = S(w.node_tree); ul = w.node_tree.nodes.new("ShaderNodeOutputWorld"); g = k.n("ShaderNodeTexCoord", ulos="Generated"); z = k.n("ShaderNodeSeparateXYZ", {"Vector": g}, "Z")
    v = k.vari(k.ala(z, .0, .22), (.86, .80, .68), k.vari(k.ala(z, .10, .7), (.52, .66, .76), (.26, .44, .64))); pi = k.kohina(k.v("MULTIPLY", g, (1.0, 1.0, 5.0)), 2.4, 5, .6); v = k.vari(k.m("MULTIPLY", k.ala(pi, .48, .70), k.ala(z, .02, .16)), v, (.90, .86, .80)); k.t.links.new(k.n("ShaderNodeBackground", {"Color": v, "Strength": .72}).outputs[0], ul.inputs[0])
    a = N.valo(s, (0, 0, 40), (0, 0, 0), 1, 1, (1.0, .82, .56), "Aurinko"); a.data.type, a.data.energy, a.data.angle = "SUN", 9.5, math.radians(1.6); a.rotation_euler = (math.radians(-90) + AURINKO[1], 0, AURINKO[0])
    # pohja ja kivet
    X, Y = np.meshgrid(np.arange(-9, 9.01, .07), np.arange(-6, 16, .07), indexing="ij"); Z = pohja(X, Y) + .012 * RA.kohina(X, Y, .5, 3, 3); n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    ob = Q.verkko("pohja", np.stack([X, Y, Z], -1).reshape(-1, 3), F, KR.aine("Hiekka", lambda q, P: q.vari(q.ala(q.kohina(P, 3.2, 4, .6), .35, .65), (.26, .18, .095), (.62, .48, .29)), .95, True), dict(suunta=np.tile([1.0, 0, 0], (n * m, 1))), silea=True); KR.aseta_id(ob, "vesi")
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    isot = [(-1.35, .75, .34), (-1.95, 1.25, .50), (-1.0, 1.55, .20), (1.25, -.85, .27), (1.75, .35, .20), (.55, -1.75, .12), (-2.5, .1, .45), (2.6, 2.6, .30), (-1.5, -.55, .24), (-.95, -1.25, .17), (1.0, 2.6, .16)]; pienet = []
    for _ in range(420):
        x, y = r.uniform(-4, 4), r.uniform(-3.6, .9); q = np.clip((-1.05 - y - .30 * math.sin(x * 1.7) + np.clip(-x - .45, 0, 2) * .9) / .7, 0, 1)
        if r.random() < q * .95 + .02 and np.hypot(x, y) > .50: pienet.append((x, y, r.uniform(.04, .15) * (1 + .7 * (r.random() < .12))))
    for x, y, ko in isot + pienet:
        sk = r.uniform(.70, 1.30, 3) * [1.2, 1, .74]; t = r.integers(97); vv = v0 * (1 + .42 * RA.kohina(v0[:, 0] * 1.5 + t, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, int(t))[:, None]) * sk * ko; b = r.uniform(0, 6.3); vv = vv @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1]]) + [x, y, float(pohja(x, y)) + .22 * ko]
        V.append(vv); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(vv)
    def kivi(q, P):
        kk = q.kohina(P, 2.2, 4, .6); v = q.vari(q.ala(kk, .36, .64), (.17, .125, .105), (.50, .42, .34)); zz = q.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z"); return q.vari(q.ala(zz, .0, .045), q.v("MULTIPLY", v, (.42, .38, .36)), v)      # märkä raja vedenpinnassa
    kb = Q.verkko("rantakivet", np.concatenate(V), np.concatenate(F), KR.aine("Rantakivi", kivi, .75, True), dict(suunta=np.concatenate(D)), silea=True); KR.aseta_id(kb, "kallio")
    # vesi: matalassa läpikuultava ja ruskea, kauempana taivasta heijastava, aalloissa auringon kimallus
    mt, q, ul = uusi("Rantavesi"); P0 = q.n("ShaderNodeNewGeometry", ulos="Position"); aika = q.arvo("aika"); P = q.v("ADD", P0, q.n("ShaderNodeCombineXYZ", {"X": q.m("MULTIPLY", aika, .10), "Y": q.m("MULTIPLY", aika, -.16), "Z": q.m("MULTIPLY", aika, .22)})); aal = q.m("ADD", q.kohina(q.v("MULTIPLY", P, (.8, 1.9, 1)), 2.6, 3, .55), q.m("MULTIPLY", q.kohina(q.v("MULTIPLY", P, (.45, 1.2, 1)), .75, 2, .5), 2.2)); cd = q.n("ShaderNodeCameraData", ulos="View Distance"); no = q.kuoppa(aal, q.ala(cd, 4, 60, .42, .60), .06)
    fr = q.n("ShaderNodeFresnel", {"IOR": 1.45, "Normal": no}); y = q.n("ShaderNodeSeparateXYZ", {"Vector": P0}, "Y"); fa = q.m("MAXIMUM", fr, q.ala(y, 1.5, 9, 0, .80), raja=True) if False else q.m("MAXIMUM", fr, q.ala(y, .8, 5.5, 0, 1.0))
    lap = q.n("ShaderNodeBsdfTransparent", {"Color": (.80, .74, .60, 1)}); kil = q.n("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .09, "Normal": no}); fa = q.m("MULTIPLY", fa, q.ala(y, -2.6, 1.8, .42, 1.0)); q.t.links.new(q.n("ShaderNodeMixShader", {0: fa, 1: lap, 2: kil}).outputs[0], ul.inputs[0])
    vb = Q.verkko("rantavesi", [np.array(p, float) for p in ((-3000, -30, 0), (3000, -30, 0), (3000, 3200, 0), (-3000, 3200, 0))], [(0, 1, 2, 3)], mt); KR.aseta_id(vb, "vesi")
    hj = set(bpy.data.objects); KR.harju(o)
    for q in set(bpy.data.objects) - hj:                                                # kaukana ja matalana usvassa, eikä auringon edessä
        q.visible_shadow = False
        if q.name.startswith(("harju", "Kaukomannyt")): q.location.y += 620
    # renderi ja maalarin ohjeet
    N.renderi(s, koko, naytteet, liike=False); s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; kamera = kamera or KAMERA; N.kamera(s, *kamera); s.camera.data.clip_end = 9000; s.frame_set(ruutu if ruutu is not None else s.frame_current); vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2]))
    if ruutu is None: return dict(aika=mt.node_tree.nodes["aika"].outputs[0])
    kuvaa(s, koko, ulos, "raaka", "ohjeet"); print("kuva valmis", file=loki)


def kuvaa(s, koko, ulos, nimi, ohjeet):
    s.render.filepath = str(ulos / f"{nimi}.jpg"); bpy.ops.render.render(write_still=True); d = {}
    for ni in ("nor", "esi", "suu"):
        f = next(ulos.glob(ni + "_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1, :, :3]; d[ni] = x[..., 0].round().astype(np.uint8) if ni == "esi" else (np.clip(x, -1, 1) * 127).round().astype(np.int8); bpy.data.images.remove(im); f.unlink()
    np.savez_compressed(ulos / f"{ohjeet}.npz", **d)
