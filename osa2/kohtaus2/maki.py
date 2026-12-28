"""Mäki (käsiksen kohtaus 5): kalliolaki metsän yllä, ja sen edessä oikea järvimaa ilta-auringossa.
Maisema on Punkaharjun seudun oikea korkeusmalli (Maanmittauslaitos, build/elokuva/maasto/harju.npz) mäeltä (-1350, -3560) länsiluoteeseen, minne aurinko kesäiltana laskee. Näkymää on korotettu niin, että selät aukeavat kuin Edelfeltin Kaukolan harjulla.
Poika tulee -y-suunnasta ylämäkeä; laki on kohdassa (0, 0), z = 0; aurinko ja näkymä ovat +y-puolella. Sama rajapinta kuin niitty.py: nayttamo(...), ajassa(t)."""
import importlib.util
import math
import pathlib
import sys

import bpy
import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(J / "osa2/kohtaus1"), str(J / "osa2/koe"), str(J / "elokuva")) if p not in sys.path]
import liikkeet as LI
import maisema as MS
import nayttamo as N
import paikat as Q
import rantavesi as RV
from solmut import uusi


def _lataa(nimi):
    if f"k2_{nimi}" not in sys.modules: s = importlib.util.spec_from_file_location(f"k2_{nimi}", J / f"osa2/kohtaus2/{nimi}.py"); sys.modules[f"k2_{nimi}"] = importlib.util.module_from_spec(s); s.loader.exec_module(sys.modules[f"k2_{nimi}"])
    return sys.modules[f"k2_{nimi}"]


OT, NI = _lataa("otokset"), _lataa("niitty")
AZ = -math.atan2(*OT.AURINKO["maki"]); JARVI_Z, KOROTUS = -92.0, 2.1                      # järven pinta laelta katsottuna ja maaston korotus
PAIKKA, SUUNTA = (-1350.0, -3560.0), (-.866, .5)                                          # katselupaikka ja katselusuunta kartalla (itä, pohjoinen)
S_ = NI.S_


def maa(x, y): return OT.korkeus("maki", x, y)


def kartta(x, y):
    """Oikea maasto kohdassa (x, y) näkymän mitoissa: korkeus järvestä (m, korotettuna) ja etäisyys rantaan (m, maalla > 0). Kartan ulkopuolella kaukaisia selänteitä."""
    d = _k(); mx, my = PAIKKA[0] + x * SUUNTA[1] + y * SUUNTA[0], PAIKKA[1] - x * SUUNTA[0] + y * SUUNTA[1]; a, b = (mx - d["x"][0]) / 10, (my - d["y"][0]) / 10; ul = np.maximum.reduce([-a, a - (d["z"].shape[0] - 2), -b, b - (d["z"].shape[1] - 2), 0 * a]) * 10
    a, b = np.clip(a, 0, d["z"].shape[0] - 1.01), np.clip(b, 0, d["z"].shape[1] - 1.01); i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; f = lambda A: (A[i, j] * (1 - u) + A[i + 1, j] * u) * (1 - v) + (A[i, j + 1] * (1 - u) + A[i + 1, j + 1] * u) * v
    z, sd = f(d["z"]) * KOROTUS, f(d["sd"]); RA = d["RA"]; k = RA.kohina(mx, my, 1500, 3, 21) + .5 * RA.kohina(mx, my, 520, 2, 5) - .05; w = np.clip(ul / 400, 0, 1); return z * (1 - w) + w * np.maximum(k, 0) * 120, sd * (1 - w) + w * k * 400


def _k(_m={}):
    if not _m:
        d = np.load(J / "build/elokuva/maasto/harju.npz"); j = d["jarvi"]; n = 14; sd = np.where(j, -1.0, 1.0); m = (~j).copy(); s = m.astype(np.float32)
        for _ in range(n): e = np.pad(m, 1, mode="edge"); m = m & e[2:, 1:-1] & e[:-2, 1:-1] & e[1:-1, 2:] & e[1:-1, :-2]; s += m      # etäisyys rantaan kuvapisteinä ilman scipyä
        _m.update(z=d["z"], sd=np.where(j, -10.0, s * 10), x=d["x"], y=d["y"], RA=LI.ranta()[0].RA)
    return _m


def utu(q, v, a=500, b=9000, voima=.90):
    """Kesäillan auer: kauempana maa vaalenee ja sinertyy, auringon puolella lämpenee."""
    cd = q.n("ShaderNodeCameraData", ulos="View Distance"); P = q.n("ShaderNodeNewGeometry", ulos="Position"); sx = q.n("ShaderNodeSeparateXYZ", {"Vector": P}, None); la = q.ala(q.m("DIVIDE", sx.outputs["X"], q.m("MAXIMUM", sx.outputs["Y"], 1.0)), -.75, .32); ilma = q.vari(la, (.300, .400, .490), (.640, .600, .520)); return q.vari(q.m("MULTIPLY", q.m("POWER", q.ala(cd, a, b), .62), voima), v, ilma)


def kaukomaa(KR, loki):
    """Metsäiset saaret ja niemet oikeasta kartasta; puut ovat samaa kaukopuuta kuin kohtauksen 1 vastarannalla."""
    RA = KR.RA; ax = lambda *v: np.concatenate([np.arange(a, b, d) for a, b, d in v]); X, Y = np.meshgrid(ax((-7600, -2600, 70), (-2600, 2600, 22), (2600, 7600, 70)), ax((90, 2600, 18), (2600, 9500, 60)), indexing="ij"); h, sd = kartta(X, Y); n, k = X.shape; i = np.arange(n * k).reshape(n, k); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); ok = (sd.ravel()[F] > 0).any(1)
    lat = 16 * S_(sd, 4, 26) * (.75 + .5 * (RA.kohina(X, Y, 60, 3, 4) * .5 + .5)) * S_(Y, 2300, 3400); Z = np.where(sd > 0, h * np.clip(sd / 30, 0, 1) + lat, -3) + JARVI_Z
    m = NI.aine("Kaukomaa", lambda q, P: utu(q, q.vari(q.ala(q.kohina(P, .020, 4, .65), .35, .65), (.020, .040, .026), (.075, .100, .046))), karheus=1.0); KR.aseta_id(Q.verkko("kaukomaa", np.stack([X, Y, Z], -1).reshape(-1, 3), F[ok], m, dict(suunta=np.tile([0, 0, 1.0], (n * k, 1))), silea=True), "harju").visible_shadow = False
    r = np.random.default_rng(8); x, y = r.uniform(-2600, 2600, 260000), 110 + 3000 * r.random(260000) ** 1.15; vain = np.abs(x) < y * .80 + 60; x, y = x[vain], y[vain]; h, sd = kartta(x, y); ok = sd > 5; x, y, h, sd = (q[ok] for q in (x, y, h, sd)); v0, f0 = KR.pallo(1); mallit = []
    for q in range(4):
        V, F, c = [], [], 0
        for j in range(5): u = j / 4; v = v0 * [.17 * (1.15 - .85 * u), .17 * (1.15 - .85 * u), .13] * r.uniform(.8, 1.2, 3) + [r.normal(0, .02), 0, .22 + .70 * u]; V.append(v); F.append(f0 + c); c += len(v)
        mallit.append(KR.aseta_id(Q.verkko(f"kaukopuu{q}", np.concatenate(V), np.concatenate(F), m, dict(suunta=np.tile([0, 0, 1.0], (c, 1)))), "harju"))
    ob = RA.instanssit("Kaukopuut", np.column_stack([x, y, h * np.clip(sd / 30, 0, 1) + JARVI_Z - 1]), r.uniform(12, 21, len(x)), r.uniform(0, 6.28, len(x)), mallit, .05); KR.aseta_id(ob, "harju"); ob.visible_shadow = False; print("kaukopuita", len(x), file=loki)


def selka(KR):
    """Järven selkä ylhäältä: laineet ovat kuvapistettä pienempiä, joten ne ovat pinnan karheutta ja tuulen juovia. Auringon silta syntyy heijastuksesta."""
    mt, q, ul = uusi("Selka"); P = q.n("ShaderNodeNewGeometry", ulos="Position"); juo = q.ala(q.kohina(q.v("MULTIPLY", P, (.35, 1.0, 1)), .0045, 4, .6), .40, .62); no = q.kuoppa(q.kohina(q.v("MULTIPLY", P, (.6, 1.4, 1)), .09, 3, .6), .22, 1.2)
    b = q.n("ShaderNodeBsdfPrincipled", {"Base Color": q.vari(juo, (.030, .050, .060), (.055, .080, .090)), "Roughness": q.ala(juo, 0, 1, .16, .30), "Specular IOR Level": .60, "IOR": 1.333, "Normal": no}); q.t.links.new(b.outputs[0], ul.inputs[0]); return KR.aseta_id(Q.verkko("selka", [np.array(p, float) for p in ((-9000, 20, JARVI_Z), (9000, 20, JARVI_Z), (9000, 14000, JARVI_Z), (-9000, 14000, JARVI_Z))], [(0, 1, 2, 3)], mt), "vesi")


def laki(KR, loki):
    """Silokallio, varvikko kallion koloissa ja kelottunut mänty reunassa; sivuilla ja alarinteessä kuusikko."""
    RA = KR.RA; ax = lambda *v: np.concatenate([np.arange(a, b, d) for a, b, d in v]); X, Y = np.meshgrid(ax((-60, -14, 1.2), (-14, -5, .3), (-5, 5, .09), (5, 14, .3), (14, 60.1, 1.2)), ax((-60, -34, 1.2), (-34, -8, .16), (-8, 9, .09), (9, 20, .3), (20, 90, 1.6)), indexing="ij"); Z = maa(X, Y); n, k = X.shape; i = np.arange(n * k).reshape(n, k); gx = np.gradient(Z, axis=0)
    def vari(s, P):
        k1, k2 = s.kohina(P, .55, 4, .6), s.kohina(s.v("ADD", P, (4, 9, 0)), 1.1, 4, .6); v = s.vari(s.ala(k1, .36, .64), (.245, .205, .195), (.470, .405, .330)); v = s.vari(s.m("MULTIPLY", s.ala(k2, .50, .64), .85), v, (.170, .175, .075)); return v
    KR.aseta_id(Q.verkko("laki", np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), KR.aine("Laki", vari, .9, True), dict(suunta=np.stack([np.ones_like(Z), .3 * np.sin(X * .5 + Y * .3), gx], -1).reshape(-1, 3)), silea=True), "kallio")
    r = np.random.default_rng(14); mv = NI.aine("Lakivarvut", lambda q, P: q.vari(q.ala(q.kohina(P, .8, 3, .6), .36, .64), (.060, .075, .028), (.190, .150, .070)), .30); m2 = NI.aine("Lakiheina", lambda q, P: q.vari(q.ala(q.kohina(P, .6, 3, .6), .36, .64), (.200, .190, .080), (.360, .310, .160)), .45); M = []
    for j in range(4):
        nn = 26 if j < 2 else 18; a = np.column_stack([r.normal(0, .10, (nn, 2)), np.full(nn, -.02)]); h = r.uniform(.10, .22, nn) if j < 2 else r.uniform(.18, .42, nn); d = np.column_stack([r.normal(0, .06, (nn, 2)) + [.02, 0], h]); s = np.cross(d, r.normal(0, 1, (nn, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True); s *= (.012 if j < 2 else .005); V = np.stack([a, a + .45 * d + s, a + d, a + .45 * d - s], 1).reshape(-1, 3); M.append(KR.aseta_id(Q.verkko(f"lakitupas{j}", V, np.arange(4 * nn).reshape(nn, 4), mv if j < 2 else m2, dict(suunta=np.repeat(d / np.linalg.norm(d, axis=1, keepdims=True), 4, 0))), "kanerva"))
    x, y = r.uniform(-13, 13, 26000), r.uniform(-34, 10, 26000); ti = RA.kohina(x, y, 2.4, 3, 51); d = OT.polku("maki", x, y); ok = (ti > .02 + .28 * (d < .55)) & (d > .22) & (r.random(len(x)) < .85); x, y = x[ok], y[ok]; ob = RA.instanssit("Lakikasvit", np.column_stack([x, y, maa(x, y)]), r.uniform(.7, 1.4, len(x)), r.uniform(0, 6.28, len(x)), M, .10); KR.aseta_id(ob, "kanerva")
    v0, f0 = KR.pallo(3); V, F, D, c = [], [], [], 0
    for x, y, s in ((-4.6, 2.2, .75), (-5.8, .4, .5), (4.9, 1.6, .55), (6.6, -1.2, .8), (-3.4, 5.6, .35), (3.2, 6.6, .42), (-6.5, -9.0, .7), (4.2, -13.0, .6), (-3.8, -18.5, .55)): t = int(abs(x * 9 + y)) % 97; v = v0 * (1 + .22 * RA.kohina(v0[:, 0] * 1.3 + t, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, t)[:, None]) * r.uniform(.75, 1.25, 3) * [1.25, 1, .62] * s + [x, y, float(maa(x, y)) + .08 * s]; V.append(v); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(v)
    KR.aseta_id(Q.verkko("lakikivet", np.concatenate(V), np.concatenate(F), bpy.data.materials["Laki"], dict(suunta=np.concatenate(D)), silea=True), "kallio")
    q = OT.KELO; vanhat = (dict(KR.HONKA), KR.maa); KR.HONKA.update(x=q["x"], y=q["y"], z=float(maa(q["x"], q["y"])), r=q["r"]); KR.maa = maa
    try: KR.honka(_ILMAN, siemen=q["siemen"], korkeus=q["korkeus"])
    finally: KR.HONKA.update(vanhat[0]); KR.maa = vanhat[1]
    mt = NI.aine("Kuusi", lambda q_, P: q_.vari(q_.attr("puu", "Fac"), q_.vari(q_.ala(q_.kohina(P, .9, 3, .6), .3, .7), (.027, .046, .028), (.064, .086, .041)), (.036, .034, .029)), utu=.10, karheus=1.0); P = []
    x, y = r.uniform(-58, 58, 5200), r.uniform(-58, 85, 5200); sivu = (np.abs(x) > 7.5 + .10 * np.abs(y + 14)) & (y < -3); alas = (y > 16) & (maa(x, y) < -9.5); taka = (y < -41) & (np.abs(x) < 40); ok = sivu | alas | taka; x, y = x[ok], y[ok]; o = []
    for a in range(len(x)):
        if all((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 > 2.1 ** 2 for b in o[-900:]): o.append(a)
    x, y = x[o], y[o]; NI.kuuset(KR, r, np.column_stack([x, y, maa(x, y) - .2]), r.uniform(1.0, 1.7, len(x)) * np.where(y > 10, .80, 1.0), "Metsanreuna", mt, "neulaset"); print("kuusia", len(x), file=loki)


def taivas(o, KR):
    """Kohtauksen 1 taivas ja kumpupilvet; aurinko on vaalea kiekko matalalla näkymän yllä."""
    vanha = RV.AURINKO; RV.AURINKO = (AZ, OT.KORKEUS); a = MS.valo(o); a.data.angle, a.data.color = math.radians(2.5), (1.0, .76, .48); q = MS.S(o.s.world.node_tree); bg = next(n for n in q.t.nodes if n.type == "BACKGROUND"); v = bg.inputs["Color"].links[0].from_socket
    su = np.array([-math.sin(AZ) * math.cos(OT.KORKEUS), math.cos(AZ) * math.cos(OT.KORKEUS), math.sin(OT.KORKEUS)]); k = q.m("ARCCOSINE", q.m("MINIMUM", q.v("DOT_PRODUCT", q.n("ShaderNodeTexCoord", ulos="Generated"), tuple(su)), 1.0)); q.t.links.new(q.vari(q.ala(k, .02, .50, .78, 0), v, (.93, .80, .56)), bg.inputs["Color"])
    a_ = np.arange(48) * 2 * math.pi / 48; e = np.cross(su, [0, 0, 1.0]); e /= np.linalg.norm(e); mt, k_, ul = uusi("Auringon kiekko"); k_.t.links.new(k_.n("ShaderNodeEmission", {"Color": (1.0, .955, .80)}).outputs[0], ul.inputs[0]); c = np.array([0, 0, 1.5])
    ki = Q.verkko("auringon kiekko", np.vstack([c + su * 8500, c + su * 8500 + 8500 * math.tan(math.radians(.75)) * (np.cos(a_)[:, None] * e + np.sin(a_)[:, None] * np.cross(e, su))]), np.array([[0, 1 + n, 1 + (n + 1) % 48] for n in range(48)]), mt); KR.aseta_id(ki, "pilvi"); ki.visible_shadow = ki.visible_diffuse = ki.visible_glossy = False
    RV.AURINKO = (math.radians(-25), OT.KORKEUS); em = MS.pilvet(KR); em.rotation_euler.z = AZ - math.radians(4); em.location.z = -40; RV.AURINKO = vanha; return a


_ILMAN = None


class _Aika: default_value = 0.0


def ajassa(t): pass


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera):
    global _ILMAN
    KR, _ = LI.ranta(); s = o.s; _ILMAN = o; taivas(o, KR); selka(KR); kaukomaa(KR, loki); laki(KR, loki); vanhat, MS.SAVYT = MS.SAVYT, tuple(q for q in MS.SAVYT if q[0] in bpy.data.materials); MS.hillitse(loki); MS.SAVYT = vanhat
    N.renderi(s, koko, naytteet, liike=False); s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces = 9, 3, 6, 8; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *kamera); s.camera.data.clip_end, s.camera.data.sensor_fit = 20000, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2])); return dict(aika=_Aika())
