"""Matala rantavesi vastavalossa: pyöreät rantakivet, pohja kuultaa läpi, aurinko matalalla järven päällä (Edelfelt 1884, Halonen 1891)."""
import importlib.util
import math
import os
import pathlib

import bpy
import numpy as np

import nayttamo as N
import paikat as Q
from solmut import S, uusi

J = pathlib.Path(__file__).resolve().parents[2]
KAMERA = ((.10, -4.10, 1.22), (.20, .6, .66), 55)
AURINKO = (math.radians(-40), math.radians(16))                                          # matala vastavalo oikealta järven yli; maisema.valo ja pilvet lukevat saman


ISOT = [(-1.95, 1.05, .34), (-2.55, 1.55, .50), (-1.9, 2.0, .20), (-2.9, .2, .45), (-2.2, -.45, .24), (-1.35, -1.55, .17), (5.9, .1, .30), (5.2, -1.3, .27), (-2.6, 2.9, .16)]      # rantakivet (x, y, säde): pojan leikkipaikka x -1..5 on auki


KUOPPA, SORTUMA = None, 0.0                                                              # (x, y, suunta asteina, syvyys): paikka, jossa pohja loppuu askelen alta (otos e, käsis 0:36). Hiekkareuna sortuu hänen painostaan: se siirtyy SORTUMA metriä taaksepäin


def pohja(x, y):
    z = -.10 + .035 * np.sin(x * 1.3 + y) + np.where(y < -1.1, (-1.1 - y) * .15, 0) - np.clip(y - .8, 0, 40) * .055
    if KUOPPA is None: return z
    x0, y0, k, syv = KUOPPA; k = math.radians(k); a, b = SORTUMA + (x - x0) * math.sin(k) - (y - y0) * math.cos(k), (x - x0) * math.cos(k) + (y - y0) * math.sin(k); u = np.clip((a + .06) / .12, 0, 1) * np.clip((2.3 - a) / .9, 0, 1) * np.clip((1.5 - np.abs(b)) / .8, 0, 1); return z - syv * u * u * (3 - 2 * u)


def sortuu(maara):
    """Hiekkapohja uuteen muotoon, kun reuna sortuu."""
    global SORTUMA
    if maara == SORTUMA: return
    vanha = _pohja["z"]; SORTUMA = maara; uusi = pohja(_pohja["X"], _pohja["Y"]); _pohja["z"] = uusi; me = bpy.data.objects["pohja"].data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co[2::3] += (uusi - vanha).ravel(); me.vertices.foreach_set("co", co); me.update()


_pohja = {}


def pohja_ja_kivet(KR):
    """Hiekkapohja, isot rantakivet ja pikkukivet vedenrajassa."""
    RA = KR.RA; r = np.random.default_rng(4)
    ax = lambda a, b, c, d: np.concatenate([np.arange(a, b, .6), np.arange(b, c, .07), np.arange(c, d, .6)]); X, Y = np.meshgrid(ax(-70, -9, 9, 70), ax(-12, -6, 16, 60), indexing="ij"); _pohja.update(X=X, Y=Y, z=pohja(X, Y)); Z = _pohja["z"] + .012 * RA.kohina(X, Y, .5, 3, 3); n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    ob = Q.verkko("pohja", np.stack([X, Y, Z], -1).reshape(-1, 3), F, KR.aine("Hiekka", lambda q, P: q.vari(q.ala(q.kohina(P, 3.2, 4, .6), .35, .65), (.26, .18, .095), (.56, .435, .275)), .95, True), dict(suunta=np.tile([1.0, 0, 0], (n * m, 1))), silea=True); KR.aseta_id(ob, "vesi")
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    pienet = []
    for _ in range(420):
        x, y = r.uniform(-4, 4), r.uniform(-3.6, .9); q = np.clip((-1.05 - y - .30 * math.sin(x * 1.7) + np.clip(-x - .45, 0, 2) * .9) / .7, 0, 1)
        if r.random() < q * .95 + .02 and (np.hypot(x, y) > .50 and not (-1.0 < x < 4.5 and y > -1.5)): pienet.append((x, y, r.uniform(.04, .15) * (1 + .7 * (r.random() < .12))))
    for x, y, ko in ISOT + pienet:
        sk = r.uniform(.70, 1.30, 3) * [1.2, 1, .74]; t = r.integers(97); vv = v0 * (1 + .42 * RA.kohina(v0[:, 0] * 1.5 + t, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, int(t))[:, None]) * sk * ko; b = r.uniform(0, 6.3); vv = vv @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1]]) + [x, y, float(pohja(x, y)) + .22 * ko]
        V.append(vv); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(vv)
    def kivi(q, P):
        kk = q.kohina(P, 2.2, 4, .6); v = q.vari(q.ala(kk, .36, .64), (.15, .120, .102), (.48, .415, .335)); zz = q.n("ShaderNodeSeparateXYZ", {"Vector": P}, "Z"); return q.vari(q.ala(zz, .0, .045), q.v("MULTIPLY", v, (.42, .38, .36)), v)      # märkä raja vedenpinnassa
    kb = Q.verkko("rantakivet", np.concatenate(V), np.concatenate(F), KR.aine("Rantakivi", kivi, .75, True), dict(suunta=np.concatenate(D)), silea=True); KR.aseta_id(kb, "kallio")
    return ob, kb


class Meriaika:
    """Sama rajapinta kuin solmun aika-arvolla: default_value = sekunnit. Aallot kulkevat hitaammin kuin luonnossa, jotta siveltimenvedot ehtivät levätä (mitattu: täysi vauhti muutti vettä kaksi kertaa enemmän kuin hyväksytty vedos)."""
    HIDAS = (.60, .38)

    def __init__(self, *m): self.m = m
    default_value = property(lambda self: self.m[0].time, lambda self, t: [setattr(x, "time", float(t) * k) for x, k in zip(self.m, self.HIDAS)])


def jarvivesi(KR, kamera, aallonkorkeus=.0115, vare=.0030):
    """Vesi Blenderin valmiilla aaltomallilla (Ocean-muunnin, Tessendorfin tuuliaallot) ja oikealla vedellä (Glass, taitekerroin 1,333): Cycles laskee heijastuksen, taittumisen ja sen, miten humuspitoinen vesi tummuu syvetessään. Mitään läikkää, juovaa tai kimallusta ei piirretä itse (Niko 28.12.2026).
    Verkko tihenee kameraa kohti; kaukana, missä laine on kuvapistettä pienempi, sama aallokko on pinnan karheutena. aallonkorkeus = pinnan keskipoikkeama metreinä, vare = lyhyen tuulenväreen (toinen aaltomalli päällä). Palauttaa kappaleen ja ajan säätimen."""
    cx, cy = kamera[0][0], kamera[0][1]; g = [0.0]
    while g[-1] < 3300: g.append(g[-1] + max(.032, .0115 * g[-1]))
    g = np.array(g); a = np.concatenate([-g[:0:-1], g]); xs, ys = cx + a, cy + a; xs, ys = xs[np.abs(xs) < 3000], ys[(ys > -30) & (ys < 3200)]; X, Y = np.meshgrid(xs, ys, indexing="ij"); n, m = X.shape; i = np.arange(n * m, dtype=np.int32).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    mt, q, ul = uusi("Jarvivesi"); r = q.n("ShaderNodeCameraData", ulos="View Distance"); lasi = q.n("ShaderNodeBsdfGlass", {"Color": (1, 1, 1, 1), "IOR": 1.333, "Roughness": q.ala(r, 6, 120, .02, .16)}); lapi = q.n("ShaderNodeBsdfTransparent", {"Color": (.93, .93, .90, 1)}); q.t.links.new(q.n("ShaderNodeMixShader", {0: q.n("ShaderNodeLightPath", ulos="Is Shadow Ray"), 1: lasi, 2: lapi}).outputs[0], ul.inputs[0]); q.t.links.new(q.n("ShaderNodeVolumeAbsorption", {"Color": (.56, .62, .38, 1), "Density": 3.0}).outputs[0], ul.inputs["Volume"])
    vb = Q.verkko("rantavesi", np.stack([X, Y, 0 * X], -1).reshape(-1, 3), F, mt, silea=True); KR.aseta_id(vb, "vesi"); w = vb.modifiers.new("Aallot", "OCEAN"); w.geometry_mode, w.spatial_size, w.resolution, w.viewport_resolution, w.depth, w.wind_velocity, w.wave_scale_min, w.wave_scale, w.choppiness, w.wave_alignment, w.wave_direction, w.damping, w.random_seed = "DISPLACE", 37, 24, 24, 3.0, 1.75, .01, 1.0, .9, .35, math.radians(250), .25, 4
    v = vb.modifiers.new("Vare", "OCEAN"); v.geometry_mode, v.spatial_size, v.resolution, v.viewport_resolution, v.depth, v.wind_velocity, v.wave_scale_min, v.wave_scale, v.choppiness, v.wave_alignment, v.wave_direction, v.damping, v.random_seed = "DISPLACE", 11, 20, 20, 3.0, .85, .005, 0.0, .5, .25, math.radians(265), .15, 9
    lahi = np.ix_(np.abs(xs - cx) < 9, np.abs(ys - cy) < 9)
    def keskipoikkeama():
        bpy.context.view_layer.update(); e = vb.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; z = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", z); return max(float(z[2::3].reshape(n, m)[lahi].std()), 1e-6)
    k1 = aallonkorkeus / keskipoikkeama(); w.wave_scale, v.wave_scale = 0.0, 1.0; k2 = vare / keskipoikkeama(); w.wave_scale, v.wave_scale = k1, k2; Q.verkko("syvanne", [np.array(p, float) for p in ((-3000, -30, -3.4), (3000, -30, -3.4), (3000, 3200, -3.4), (-3000, 3200, -3.4))], [(0, 1, 2, 3)], KR.aine("Muta", lambda q, P: (.05, .045, .03, 1), .95, True))
    print("vesi", n * m, "pistettä, korjauskerroin", w.wave_scale, flush=True)
    if os.environ.get("KAUST") == "1":
        vb.cycles.is_caustics_caster = True; bpy.data.objects["pohja"].cycles.is_caustics_receiver = True
        for x in bpy.data.objects:
            if x.type == "LIGHT": x.data.cycles.is_caustics_light = True
        q.t.links.new(lasi.outputs[0], ul.inputs[0])
    return vb, Meriaika(w, v)


def vesi(KR):
    """Matalassa läpikuultava ja ruskea, kauempana pelkkä taivaan heijastus (Edelfelt: vesi on melkein taivaan väristä, ei sinistä maalia), tuulen juovat hiukan tummempina, aalloissa auringon kimallus. Palauttaa kappaleen ja ajan säätimen."""
    mt, q, ul = uusi("Rantavesi"); P0 = q.n("ShaderNodeNewGeometry", ulos="Position"); aika = q.arvo("aika"); P = q.v("ADD", P0, q.n("ShaderNodeCombineXYZ", {"X": q.m("MULTIPLY", aika, .10), "Y": q.m("MULTIPLY", aika, -.16), "Z": q.m("MULTIPLY", aika, .22)})); aal = q.m("ADD", q.kohina(q.v("MULTIPLY", P, (.8, 1.9, 1)), 2.6, 3, .55), q.m("MULTIPLY", q.kohina(q.v("MULTIPLY", P, (.45, 1.2, 1)), .75, 2, .5), 2.2)); cd = q.n("ShaderNodeCameraData", ulos="View Distance"); no = q.kuoppa(aal, q.ala(cd, 4, 60, .42, .60), .06)
    fr = q.n("ShaderNodeFresnel", {"IOR": 1.45, "Normal": no}); y = q.n("ShaderNodeSeparateXYZ", {"Vector": P0}, "Y"); fa = q.m("MAXIMUM", fr, q.ala(y, 1.0, 7.0, 0, 1.0))
    juo = q.ala(q.kohina(q.v("MULTIPLY", P0, (.10, 1, 1)), .045, 3, .5), .42, .60); lap = q.n("ShaderNodeBsdfTransparent", {"Color": (.80, .74, .60, 1)}); kil = q.n("ShaderNodeBsdfGlossy", {"Color": q.vari(juo, (.84, .89, .92), (1.0, 1.0, .98)), "Roughness": .09, "Normal": no}); fa = q.m("MULTIPLY", fa, q.ala(y, -2.6, 1.8, .42, 1.0)); q.t.links.new(q.n("ShaderNodeMixShader", {0: fa, 1: lap, 2: kil}).outputs[0], ul.inputs[0])
    vb = Q.verkko("rantavesi", [np.array(p, float) for p in ((-3000, -30, 0), (3000, -30, 0), (3000, 3200, 0), (-3000, 3200, 0))], [(0, 1, 2, 3)], mt); KR.aseta_id(vb, "vesi")
    return vb, mt.node_tree.nodes["aika"].outputs[0]


def kuvaa(s, koko, ulos, nimi, ohjeet):
    s.render.filepath = str(ulos / f"{nimi}.jpg"); bpy.ops.render.render(write_still=True); d = {}
    for ni in ("nor", "esi", "suu"):
        f = next(ulos.glob(ni + "_*.exr")); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = "Non-Color"; x = np.empty(koko[0] * koko[1] * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(koko[1], koko[0], 4)[::-1, :, :3]; d[ni] = x[..., 0].round().astype(np.uint8) if ni == "esi" else (np.clip(x, -1, 1) * 127).round().astype(np.int8); bpy.data.images.remove(im); f.unlink()
    np.savez_compressed(ulos / f"{ohjeet}.npz", **d)
