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


ISOT = [(-1.95, 1.05, .34), (-2.55, 1.55, .50), (-1.9, 2.0, .20), (-2.9, .2, .45), (-2.2, -.45, .24), (-1.35, -1.55, .17), (5.9, .1, .30), (6.6, 1.0, .20), (5.2, -1.3, .27), (6.9, 3.2, .34), (-2.6, 2.9, .16)]      # rantakivet (x, y, säde): pojan leikkipaikka x -1..5 on auki


def pohja(x, y): return -.10 + .035 * np.sin(x * 1.3 + y) + np.where(y < -1.1, (-1.1 - y) * .15, 0) - np.clip(y - .8, 0, 40) * .055


def pohja_ja_kivet(KR):
    """Hiekkapohja, isot rantakivet ja pikkukivet vedenrajassa."""
    RA = KR.RA; r = np.random.default_rng(4)
    ax = lambda a, b, c, d: np.concatenate([np.arange(a, b, .6), np.arange(b, c, .07), np.arange(c, d, .6)]); X, Y = np.meshgrid(ax(-70, -9, 9, 70), ax(-12, -6, 16, 60), indexing="ij"); Z = pohja(X, Y) + .012 * RA.kohina(X, Y, .5, 3, 3); n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    ob = Q.verkko("pohja", np.stack([X, Y, Z], -1).reshape(-1, 3), F, KR.aine("Hiekka", lambda q, P: q.vari(q.ala(q.kohina(P, 3.2, 4, .6), .35, .65), (.26, .18, .095), (.62, .48, .29)), .95, True), dict(suunta=np.tile([1.0, 0, 0], (n * m, 1))), silea=True); KR.aseta_id(ob, "vesi")
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    pienet = []
    for _ in range(420):
        x, y = r.uniform(-4, 4), r.uniform(-3.6, .9); q = np.clip((-1.05 - y - .30 * math.sin(x * 1.7) + np.clip(-x - .45, 0, 2) * .9) / .7, 0, 1)
        if r.random() < q * .95 + .02 and (np.hypot(x, y) > .50 and not (-1.0 < x < 4.5 and y > -1.5)): pienet.append((x, y, r.uniform(.04, .15) * (1 + .7 * (r.random() < .12))))
    for x, y, ko in ISOT + pienet:
        sk = r.uniform(.70, 1.30, 3) * [1.2, 1, .74]; t = r.integers(97); vv = v0 * (1 + .42 * RA.kohina(v0[:, 0] * 1.5 + t, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, int(t))[:, None]) * sk * ko; b = r.uniform(0, 6.3); vv = vv @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1]]) + [x, y, float(pohja(x, y)) + .22 * ko]
        V.append(vv); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(vv)
    def kivi(q, P):
        kk = q.kohina(P, 2.2, 4, .6); v = q.vari(q.ala(kk, .36, .64), (.17, .125, .105), (.50, .42, .34)); zz = q.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z"); return q.vari(q.ala(zz, .0, .045), q.v("MULTIPLY", v, (.42, .38, .36)), v)      # märkä raja vedenpinnassa
    kb = Q.verkko("rantakivet", np.concatenate(V), np.concatenate(F), KR.aine("Rantakivi", kivi, .75, True), dict(suunta=np.concatenate(D)), silea=True); KR.aseta_id(kb, "kallio")
    return ob, kb


def vesi(KR):
    """Matalassa läpikuultava ja ruskea, kauempana taivasta heijastava ja sininen, aalloissa auringon kimallus. Palauttaa kappaleen ja ajan säätimen."""
    mt, q, ul = uusi("Rantavesi"); P0 = q.n("ShaderNodeNewGeometry", ulos="Position"); aika = q.arvo("aika"); P = q.v("ADD", P0, q.n("ShaderNodeCombineXYZ", {"X": q.m("MULTIPLY", aika, .10), "Y": q.m("MULTIPLY", aika, -.16), "Z": q.m("MULTIPLY", aika, .22)})); aal = q.m("ADD", q.kohina(q.v("MULTIPLY", P, (.8, 1.9, 1)), 2.6, 3, .55), q.m("MULTIPLY", q.kohina(q.v("MULTIPLY", P, (.45, 1.2, 1)), .75, 2, .5), 2.2)); cd = q.n("ShaderNodeCameraData", ulos="View Distance"); no = q.kuoppa(aal, q.ala(cd, 4, 60, .42, .60), .06)
    fr = q.n("ShaderNodeFresnel", {"IOR": 1.45, "Normal": no}); y = q.n("ShaderNodeSeparateXYZ", {"Vector": P0}, "Y"); fa = q.m("MAXIMUM", fr, q.ala(y, 1.0, 7.0, 0, 1.0))
    lap = q.n("ShaderNodeBsdfTransparent", {"Color": (.80, .74, .60, 1)}); kil = q.n("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .09, "Normal": no}); fa = q.m("MULTIPLY", fa, q.ala(y, -2.6, 1.8, .42, 1.0)); juo = q.ala(q.kohina(q.v("MULTIPLY", P0, (.10, 1, 1)), .045, 3, .5), .42, .60); sin = q.n("ShaderNodeBsdfDiffuse", {"Color": q.vari(juo, (.045, .150, .330), (.120, .270, .450)), "Normal": no}); kau = q.n("ShaderNodeMixShader", {0: q.ala(y, 3.0, 16.0, .0, .58), 1: q.n("ShaderNodeMixShader", {0: fa, 1: lap, 2: kil}), 2: sin}); q.t.links.new(kau.outputs[0], ul.inputs[0])
    vb = Q.verkko("rantavesi", [np.array(p, float) for p in ((-3000, -30, 0), (3000, -30, 0), (3000, 3200, 0), (-3000, 3200, 0))], [(0, 1, 2, 3)], mt); KR.aseta_id(vb, "vesi")
    return vb, mt.node_tree.nodes["aika"].outputs[0]


def kuvaa(s, koko, ulos, nimi, ohjeet):
    s.render.filepath = str(ulos / f"{nimi}.jpg"); bpy.ops.render.render(write_still=True); d = {}
    for ni in ("nor", "esi", "suu"):
        f = next(ulos.glob(ni + "_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1, :, :3]; d[ni] = x[..., 0].round().astype(np.uint8) if ni == "esi" else (np.clip(x, -1, 1) * 127).round().astype(np.int8); bpy.data.images.remove(im); f.unlink()
    np.savez_compressed(ulos / f"{ohjeet}.npz", **d)
