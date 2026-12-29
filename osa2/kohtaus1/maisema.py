"""Kohtauksen 1 paikka = hyväksytty tyylikoe (osa2/koe/ranta.py): ikihonka, kanervakallio, järvi, harju ja kumpupilvet. Valo on pohjoinen ilta (Edelfelt 1879 ja 1884): matala aurinko viistosti vastassa, hopeinen taivas, hillityt värit. Poika seisoo rantavedessä kallion edessä; oikealla niemi, jonka takaa joutsenet tulevat.
Maailma siirretään niin, että pojan paikka on (-.32, .15) kuten otoksissa."""
import math
import pathlib

import bpy
import numpy as np

import nayttamo as N
import paikat as Q
import liikkeet as LI
import rantavesi as RV
from solmut import S, uusi

J = pathlib.Path(__file__).resolve().parents[2]
POIKA = (1.3, None)                                                                      # x kokeen mitoissa; y haetaan rantaviivasta
# värit mitattu Edelfeltin maalauksista 1879 ja 1884 ja ensimmäisestä vedoksesta (Lab: taivas L 82-88 C 2-8, vesi C alle 6, metsä L 37-41 C 5-8); luvut lineaarisia
TAIVAS_RANTA, TAIVAS_KESKI, TAIVAS_LAKI, TAIVAS_HUNTU, TAIVAS_AURINKO = (.70, .70, .64), (.53, .63, .68), (.395, .525, .605), (.74, .75, .73), (.87, .81, .68)
PILVI_VARJO, PILVI_KESKI, PILVI_VALO, AURINGON_TEHO = (.50, .515, .53), (.66, .67, .665), (.97, .92, .81), 7.4
AURINGON_KOKO, TAIVAAN_VALO = math.radians(4.0), 1.30                                     # kesäinen auer: aurinko on kuin iso pehmeä lamppu ja koko taivas valaisee varjot (Niko 28.12.2026)
SAVYT = (("Harju", (.20, .34, .52), (.22, .30, .36)), ("Harju", (.018, .050, .046), (.030, .048, .046)), ("Harju", (.070, .115, .055), (.075, .100, .062)), ("Neulaset", (.215, .285, .085), (.190, .215, .088)), ("Neulaset", (.022, .058, .036), (.028, .048, .034)),
         ("Honka", (.72, .29, .085), (.50, .265, .135)), ("Honka", (.36, .105, .030), (.27, .120, .065)), ("Kanerva", (.43, .16, .27), (.36, .165, .22)),
         ("Kallio", (.33, .27, .27), (.170, .160, .155)), ("Kallio", (.62, .53, .43), (.320, .292, .250)), ("Kallio", (.21, .22, .085), (.135, .145, .080)), ("Kivi", (.24, .20, .23), (.150, .140, .140)), ("Kivi", (.58, .47, .39), (.340, .305, .260)))
NIEMI = ((9.5, 25.0), (13, 26.5), (17, 28), (22, 30), (28, 33))                           # kärki ensin, siirretyn maailman metreinä


def kopio(KR, ni, x, y, ko, k, z):
    """Sama honka toisessa paikassa, käännettynä ja eri kokoisena."""
    q0 = bpy.data.objects[ni]; q = bpy.data.objects.new(f"toinen_{ni}", q0.data); bpy.context.scene.collection.objects.link(q); a, b = KR.HONKA["x"], KR.HONKA["y"]; c, s = math.cos(k) * ko, math.sin(k) * ko
    q.rotation_euler.z = k; q.scale = (ko, ko, ko * 1.1); q.location = (x - (a * c - b * s), y - (a * s + b * c), z - KR.MAA_Z * ko * 1.1); q.pass_index = q0.pass_index; return q


def _kohina3(r, n, ruutu, tasot=4):
    """Pehmeä kolmiulotteinen kohina 0..1 hilassa n; ruutu = karkeimman tason koko pisteinä."""
    ulos, a, su = 0.0, 1.0, 0.0
    for k in range(tasot):
        q = r.random([int(m * 2 ** k / ruutu) + 2 for m in n]).astype(np.float32)
        for ax, m in enumerate(n):
            u = np.arange(m) * 2 ** k / ruutu; i = np.minimum(u.astype(int), q.shape[ax] - 2); w = (u - i).astype(np.float32); w = (w * w * (3 - 2 * w)).reshape([-1 if j == ax else 1 for j in range(3)]); q = np.take(q, i, ax) * (1 - w) + np.take(q, i + 1, ax) * w
        ulos, su, a = ulos + a * q, su + a, a * .5
    return ulos / su


def pilvikuva(siemen, n=(360, 72, 170)):
    """Kumpupilvi oikeana sumuna: pallokasa, jonka reunat kohina syö pehmeiksi, ja auringon valo laskettuna sen läpi. Vastavalossa ohut reuna hohtaa ja ydin jää viileäksi. Palauttaa (valo 0..1, peitto 0..1) kuvina [z, x]; leveys 2,5 ja korkeus 1,15 pilven mittaa."""
    r = np.random.default_rng(siemen); X, Y, Z = (np.linspace(a, b, m, dtype=np.float32) for a, b, m in ((-1.25, 1.25, n[0]), (-.55, .55, n[1]), (0, 1.15, n[2]))); dx, dy, dz = X[1] - X[0], Y[1] - Y[0], Z[1] - Z[0]; s = np.full(n, -1.0, np.float32)
    P = [(np.array([a + r.normal(0, .06), r.normal(0, .08), b * r.uniform(.75, 1.2)]), c * r.uniform(.85, 1.12)) for a, b, c in ((-.78, .05, .15), (-.55, .14, .22), (-.32, .28, .26), (-.06, .32, .30), (.24, .42, .28), (.02, .60, .19), (.50, .26, .25), (.72, .09, .18), (.90, .04, .12))]
    for c, R in list(P):
        for _ in range(13): d = r.normal(0, 1, 3); d[2] = abs(d[2]) * .9 + .05; d /= np.linalg.norm(d); q = R * r.uniform(.22, .44); P.append((c + d * (R - .20 * q), q))
    for c, R in P:
        i = [slice(max(0, int(np.searchsorted(g, c[j] - R - .1))), int(np.searchsorted(g, c[j] + R + .1))) for j, g in enumerate((X, Y, Z))]; d = np.sqrt((X[i[0]] - c[0])[:, None, None] ** 2 + (Y[i[1]] - c[1])[None, :, None] ** 2 + (Z[i[2]] - c[2])[None, None] ** 2); s[tuple(i)] = np.maximum(s[tuple(i)], R - d)
    k = _kohina3(r, n, 46, 5) - .5; e = lambda q, a, b: np.clip((q - a) / (b - a), 0, 1); s = s - .5 * (1 - e(1.25 - np.abs(X), .03, .22))[:, None, None] - .4 * (1 - e(1.15 - Z, .02, .15)); f = s + .36 * k; u = np.clip((f + .030) / .10, 0, 1); rho = u * u * (3 - 2 * u); u = np.clip((Z[None, None] - .055 - .10 * k) / .09, 0, 1); rho = (rho * u * u * (3 - 2 * u)).astype(np.float32); rho[:, [0, -1]] = 0; rho[[0, -1]] = 0; rho[:, :, -1] = 0; SI = 15.0
    au = np.array([-math.sin(RV.AURINKO[0]) * math.cos(RV.AURINKO[1]), math.cos(RV.AURINKO[0]) * math.cos(RV.AURINKO[1]), math.sin(RV.AURINKO[1])]); ty, tz = au[1] / au[0] * dx / dy, au[2] / au[0] * dx / dz; m = SI * dx / au[0]; tau = np.zeros_like(rho)
    def siirra(q, t, ax): j = np.arange(q.shape[ax]) + t; i = np.clip(j.astype(int), 0, q.shape[ax] - 2); w = np.clip(j - i, 0, 1).astype(np.float32); return np.take(q, i, ax) * (1 - w if ax else (1 - w)[:, None]) + np.take(q, i + 1, ax) * (w if ax else w[:, None])
    for i in range(n[0] - 2, -1, -1): tau[i] = siirra(siirra(tau[i + 1] + m * rho[i + 1], ty, 0), tz, 1)
    yl = np.cumsum(rho[:, :, ::-1], 2)[:, :, ::-1] * SI * dz; S_ = .74 * np.exp(-tau) + .30 * np.exp(-.22 * tau) + .16 * np.exp(-.35 * yl); gx, gy, gz = np.gradient(f, dx, dy, dz); S_ = S_ + .24 * np.clip(-(.55 * gx - .45 * gy + .70 * gz) / np.sqrt(gx * gx + gy * gy + gz * gz + .02), -.6, 1); a = 1 - np.exp(-SI * 1.4 * dy * rho); T = np.concatenate([np.ones_like(a[:, :1]), np.cumprod(1 - a, 1)[:, :-1]], 1); al = (T * a).sum(1); return np.clip((T * a * S_).sum(1) / np.maximum(al, 1e-4), 0, 1).T, al.T


PILVET = ((1250, 4600, 330, 640), (2350, 5200, 420, 480), (240, 5400, 470, 420), (-1650, 5000, 400, 560), (-2700, 5600, 520, 420), (3300, 5000, 380, 360))      # samat paikat ja koot kuin tyylikokeessa: x, y, alareunan korkeus, mitta


def pilvet(KR):
    """Kumpupilvet: jokaisella oma laskettu kuvansa pystyssä taivaanrannassa. Alempi rivi ja kaksi ylempää samoista kuvista; kaikki samassa tuulessa ("pilvet" = yhteinen siirto)."""
    em = bpy.data.objects.new("pilvet", None); bpy.context.scene.collection.objects.link(em); M, R_ = [], []
    for j in range(len(PILVET)):
        v, al = pilvikuva(31 + j); h, w = v.shape; im = bpy.data.images.new(f"pilvi{j}", w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.stack([v, v, v, al], -1).astype(np.float32).ravel()); im.update(); im.pack()
        mt, q, ul = uusi(f"Pilvi{j}"); g = q.n("ShaderNodeSeparateXYZ", {"Vector": q.n("ShaderNodeTexCoord", ulos="Generated")}); t = q.n("ShaderNodeTexImage", {"Vector": q.n("ShaderNodeCombineXYZ", {"X": g.outputs["X"], "Y": g.outputs["Z"]})}); t.image, t.extension = im, "CLIP"
        c = q.vari(q.ala(t.outputs[0], .10, .52), PILVI_VARJO, PILVI_KESKI); c = q.vari(q.ala(t.outputs[0], .50, 1.02), c, PILVI_VALO); q.t.links.new(q.n("ShaderNodeMixShader", {0: t.outputs[1], 1: q.n("ShaderNodeBsdfTransparent"), 2: q.n("ShaderNodeEmission", {"Color": c, "Strength": 1.0})}).outputs[0], ul.inputs[0]); M.append(mt)
        a = al.astype(np.float32) * (.6 + .4 * v)                                        # pinnan suunta kuvasta: vedot kiertävät pilven muotoa niin kuin ennenkin
        for ax in (0, 1):
            for _ in range(3): a = np.stack([np.roll(a, d, ax) for d in range(-7, 8)]).mean(0)
        nz, nx = 29, 61; gz, gx = np.gradient(a); u, w_ = np.meshgrid(np.linspace(0, w - 1, nx).astype(int), np.linspace(0, h - 1, nz).astype(int)); no = np.stack([-gx[w_, u] * 40, np.full(u.shape, -1.0), -gz[w_, u] * 40], -1).reshape(-1, 3); no /= np.linalg.norm(no, axis=1, keepdims=True); i = np.arange(nx * nz).reshape(nz, nx)
        R_.append((np.stack([u / (w - 1) * 2.5 - 1.25, 0 * u, w_ / (h - 1) * 1.15], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), no))
    for ox, oy, oz, k, si in ((0, 0, 0, 1, 1), (-2100, 900, 1500, .80, 1), (900, 900, 2300, .62, -1)):
        for j, (x, y, z, L) in enumerate(PILVET):
            i = (j + (0 if k == 1 else 2 if ox < 0 else 4)) % len(PILVET); (V, F, no), L = R_[i], L * k; ob = Q.verkko("pilvi", V * L + [ox + si * x * k, oy + y * k, oz + z * k * (.8 if oz else 1)], F, M[i], silea=True); ob.data.normals_split_custom_set_from_vertices(no); KR.aseta_id(ob, "pilvi"); ob.visible_shadow = ob.visible_diffuse = False; ob.parent = em
    return em


def pilvet_nousevat(t):
    """Pilvet eivät nouse eivätkä kasva: täysi muoto koko ajan, vain hidas ajelehtiminen tuulessa 2 m/s (noin aste minuutissa). Nimi säilyy, koska kuvaus.py kutsuu tätä joka ruudussa."""
    bpy.data.objects["pilvet"].location = (2.0 * t, 0, 0)


def valo(o):
    """Pohjoinen ilta: matala lämmin aurinko viistosti vastassa järven takana (RV.AURINKO), hopeinen taivas, jossa auringon puoli on kermaa ja laki vaalean hopeansininen."""
    w = bpy.data.worlds.new("Pohjoinen ilta"); o.s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); k = S(w.node_tree); ul = w.node_tree.nodes.new("ShaderNodeOutputWorld"); g = k.n("ShaderNodeTexCoord", ulos="Generated"); z = k.n("ShaderNodeSeparateXYZ", {"Vector": g}, "Z"); az = RV.AURINKO[0]
    v = k.vari(k.ala(z, .0, .24), TAIVAS_RANTA, k.vari(k.ala(z, .12, .78), TAIVAS_KESKI, TAIVAS_LAKI)); hu = k.kohina(k.v("MULTIPLY", g, (1.0, 1.0, 5.0)), 2.4, 5, .6); v = k.vari(k.m("MULTIPLY", k.ala(hu, .46, .72), k.ala(z, .02, .16, 0, .55)), v, TAIVAS_HUNTU)
    v = k.vari(k.m("MULTIPLY", k.ala(k.v("DOT_PRODUCT", g, (-math.sin(az), math.cos(az), 0)), .35, 1.0, 0, .85), k.ala(z, .05, .60, 1.0, 0)), v, TAIVAS_AURINKO); lp = k.n("ShaderNodeLightPath"); nak = k.m("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]); k.t.links.new(k.n("ShaderNodeBackground", {"Color": v, "Strength": k.ala(nak, 0, 1, TAIVAAN_VALO, 1.0)}).outputs[0], ul.inputs[0])
    a = N.valo(o.s, (0, 0, 40), (0, 0, 0), 1, 1, (1.0, .80, .54), "Aurinko"); a.data.type, a.data.energy, a.data.angle = "SUN", AURINGON_TEHO, AURINGON_KOKO; a.rotation_euler = (math.radians(-90) + RV.AURINKO[1], 0, az); return a


def hillitse(loki):
    """Tyylikokeen aineet pohjoiseen valoon: sama maisema, mutta kobolttinen ja kirkkaanvihreä pois."""
    for ni, vanha, uusi_ in SAVYT:
        k = [p for nd in bpy.data.materials[ni].node_tree.nodes for p in nd.inputs if p.type == "RGBA" and np.allclose(p.default_value[:3], vanha, atol=1e-3)]; print("sävy", ni, len(k), file=loki)
        for p in k: p.default_value = (*uusi_, 1)


def vesivalo(o, kohteet):
    """Auringon heijastus veden pinnasta hänen kasvoihinsa ja joutseniin alhaalta (Edelfeltin rantakuvien pehmeä alavalo). Cycles laskee suoran valon ja kimmokkeet itse, mutta tämä yksi polku (aurinko - aaltoileva pinta - iho) on sille liian kohinainen, joten se on peilattu aurinko: suunta peilikuva, voima veden heijastuskerroin tässä kulmassa, reuna laineiden verran pehmeä."""
    c = math.cos(math.pi / 2 - RV.AURINKO[1]); f = .02 + .98 * (1 - c) ** 5; a = N.valo(o.s, (0, 0, -40), (0, 0, 0), 1, 1, (1.0, .84, .62), "Vesivalo"); a.data.type, a.data.energy, a.data.angle = "SUN", AURINGON_TEHO * f, math.radians(24); a.rotation_euler = (math.radians(-90) - RV.AURINKO[1], 0, RV.AURINKO[0]); a.visible_glossy = False
    ko = bpy.data.collections.new("Vesivalon kohteet"); [ko.objects.link(x) for x in kohteet]; a.light_linking.receiver_collection = ko; a.light_linking.blocker_collection = ko; return a


def lisametsa(KR):
    """Sama vastarannan metsä oikealle siihen suuntaan, jota alkuperäinen kuva ei näe (otos k katsoo rantaa pitkin): ilman tätä metsä loppui pystysuoraan reunaan."""
    r = np.random.default_rng(28); y = 200 + 1700 * r.random(60000) ** 1.3; x = y * .85 + 40 + r.random(60000) * (y * 2.4 + 300); h, sd = KR._harju["kart"](x, y); ok = (sd > 4) & ((sd < 90) | (r.random(len(x)) < .5)) & (x < 2150); x, y, h, sd = (q[ok] for q in (x, y, h, sd))
    mallit = []
    for q in KR._harju["mallit"]: k = bpy.data.objects.new(q.name + "_lisa", q.data); bpy.context.scene.collection.objects.link(k); k.pass_index = q.pass_index; mallit.append(k)
    mt = KR.RA.instanssit("Lisametsa", np.column_stack([x, y, h * np.clip(sd / 25, 0, 1) - .5]), np.clip(r.normal(18, 3.8, len(x)), 9, 27), r.uniform(0, 6.28, len(x)), mallit, .03); KR.aseta_id(mt, "harju"); mt.visible_shadow = False; print("lisämetsä", len(x), "puuta", flush=True)


def nayttamo(o, h, ruutu, koko, naytteet, ulos, loki, kamera, metsaa=False):
    KR, SI = LI.ranta(); s = o.s; r = np.random.default_rng(6); RA = KR.RA; print("siirto", SI, file=loki)
    ennen = set(bpy.data.objects); valo(o); KR.honka(o); KR.kallio(o); KR.harju(o)
    for q in set(bpy.data.objects) - ennen:
        if q.name.split(".")[0] in ("honka", "neulaset", "kallio", "kivet", "kanerva"): q.location.x += SI[0]; q.location.y += SI[1]
        if q.name.split(".")[0] in ("harju", "Kaukomannyt"): q.visible_shadow = False             # vastavalossa vastarannan varjo ei saa yltää järven yli
    if metsaa: lisametsa(KR)
    pilvet(KR); hillitse(loki)
    RV.pohja_ja_kivet(KR); vb, aika = RV.jarvivesi(KR, kamera)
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
    N.renderi(s, koko, naytteet, liike=False); s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces = 9, 3, 6, 8; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *kamera); s.camera.data.clip_end, s.camera.data.sensor_fit = 9000, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_vector = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; t = s.node_tree; t.nodes.clear(); rl, cp = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")):
        f = t.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; t.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; np.savez(ulos / "kamera.npz", p=np.array(kamera[0]), k=np.array(kamera[1]), mm=np.array(kamera[2])); return dict(aika=aika)
