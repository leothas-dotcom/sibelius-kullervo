"""Järven pohja, johon isän puukko putoaa (käsis 0:38). Sama rinne, samat vesikasvit, sama kamera ja sama puukon asento joka kerta, kun tarina palaa tänne; vain valo ja vesi muuttuvat.
Paikka on kohtauksen 1 mitoissa: hiekkareuna, jonka yli hän astui (otos e, rantavesi.KUOPPA), ja siitä alkava rinne. s = matka reunasta järvelle päin, b = matka reunaa pitkin kameraan päin.
Kamera on veden alla rinteen vieressä ja katsoo rinnettä pitkin: matala on vasemmalla, syvä oikealla, ja aurinko tulee oikealta ylhäältä pinnan läpi. Vesi on ruskeaa humusvettä: mitä kauempana, sitä enemmän vettä itseään näkyy."""
import math

import numpy as np

REUNA, SUUNTA, RINNE = (2.58, 2.50), math.radians(153.5), .74                             # hiekkareuna, mihin päin syvenee, rinteen jyrkkyys
N_ = np.array([math.sin(SUUNTA), -math.cos(SUUNTA)]); B_ = np.array([N_[1], -N_[0]])      # järvelle päin, ja reunaa pitkin kameraan päin
KOHTA = (1.42, .35)                                                                       # puukon lepopaikka (s, b)
VALO = np.array([.4625, .551, .695])                                                      # aurinko taittuneena pinnassa: 16 astetta ilmassa on vedessä 44 astetta


def kartalle(s, b): return REUNA[0] + s * N_[0] + b * B_[0], REUNA[1] + s * N_[1] + b * B_[1]


def pohja(s, b):
    """Pohjan korkeus: matala hiekka, pyöreä reuna, rinne ja syvän tasanne."""
    s, b = np.asarray(s, float), np.asarray(b, float); m = s + .07 * np.sin(1.9 * b + .6) + .03 * np.sin(5.3 * b); u = np.clip(m + .10, 0, None); lasku = np.where(u < .30, u * u / .60, u - .15); z = -.20 - RINNE * lasku; syva = -1.52 - .05 * np.clip(s - 1.6, 0, None); k = .16; return np.logaddexp(z / k, syva / k) * k


def normaali(s, b): d = .02; g = float(pohja(s + d, b) - pohja(s - d, b)) / (2 * d); n = np.array([-g * N_[0], -g * N_[1], 1.0]); return n / np.linalg.norm(n)


K = np.array([*kartalle(*KOHTA), float(pohja(*KOHTA))])
KAMERA = (tuple(float(x) for x in (*kartalle(KOHTA[0] + .16, KOHTA[1] + 1.14), K[2] + .45)), tuple(float(x) for x in (*kartalle(KOHTA[0] + .07, KOHTA[1] - .25), K[2] + .155)), 32)


# ---------- puukko ----------

PAINO, KARKI = .040, .121                                                                 # painopiste tupen suun mitasta kahvassa, ja siitä matka kärkeen


def puukon_paikka(t, osuu=1.30, makaa=1.80):
    """Puukko hetkellä t (sekunteja kuvan alusta): vajoaa kärki edellä rinnettä myötäillen, kärki osuu hiekkaan (osuu), ja kahva laskeutuu perässä (makaa). Palauttaa kehyksen (akselit x, y, z) ja painopisteen."""
    p_ = lambda a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1)); no = normaali(*KOHTA); g = math.atan2(-no[0] * N_[0] - no[1] * N_[1], no[2]); rinne = abs(g); lepo = rinne + .045                                       # terä painuu vähän hiekkaan
    ka = p_(osuu - .02, makaa); k = (rinne + .42 + .10 * math.sin(2.6 * t + .4) * (1 - ka)) * (1 - ka) + lepo * ka; a = np.array([N_[0] * math.cos(k), N_[1] * math.cos(k), -math.sin(k)]); Q = K + np.array([N_[0] * math.cos(rinne), N_[1] * math.cos(rinne), -math.sin(rinne)]) * (KARKI - .02) + no * .006
    e = max(osuu - t, 0.0); kes = Q - a * KARKI + np.array([-N_[0] * .235 + B_[0] * .030 * math.sin(2.2 * e), -N_[1] * .235 + B_[1] * .030 * math.sin(2.2 * e), .275]) * e; kes = kes + no * .010 * ka
    pyo = (.95 + .35 * math.sin(2.1 * t)) * (1 - ka) + .22 * ka; ylos = np.array([0, 0, 1.0]) - a * a[2]; ylos /= np.linalg.norm(ylos); si = np.cross(a, ylos); z = ylos * math.cos(pyo) + si * math.sin(pyo) * np.sign(si @ np.array([*B_, 0]) or 1); return np.stack([np.cross(a, z), a, z], -1), kes


# ---------- valon verkko pinnasta ----------

def valoverkko(t, n=512, pala=2.6, syvyys=1.15, siemen=5):
    """Auringon valoverkko hiekalla: laineiden taittamat säteet lasketaan pinnasta alas ja kerätään ruudukkoon (keskiarvo 1). Kuvio jatkuu saumatta, joten sitä voi toistaa."""
    r = np.random.default_rng(siemen); x = np.arange(n) / n * pala; X, Y = np.meshgrid(x, x, indexing="ij"); hx, hy = np.zeros((n, n)), np.zeros((n, n))
    for _ in range(46):
        kx, ky = r.integers(-9, 10), r.integers(-9, 10)
        if kx == ky == 0: continue
        q = 2 * np.pi / pala; k = q * math.hypot(kx, ky); a = .0105 / (1 + (k / 9) ** 1.7) * r.uniform(.4, 1.3); f = q * (kx * X + ky * Y) - math.sqrt(9.81 * k + 7e-5 * k ** 3) * .55 * t + r.uniform(0, 6.3); s = -a * np.sin(f); hx += s * q * kx; hy += s * q * ky
    u, v = ((X - .25 * syvyys * hx) / pala * n) % n, ((Y - .25 * syvyys * hy) / pala * n) % n; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; D = np.zeros(n * n)
    for di, dj, w in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b)): D += np.bincount((((i + di) % n) * n + (j + dj) % n).ravel(), w.ravel(), n * n)
    D = D.reshape(n, n)
    for _ in range(7): D = (np.roll(D, 1, 0) + 2 * D + np.roll(D, -1, 0)) / 4; D = (np.roll(D, 1, 1) + 2 * D + np.roll(D, -1, 1)) / 4
    return np.clip(D, 0, 5).astype(np.float32)


# ---------- vesikasvit ----------

def vidat(siemen=3):
    """Ahvenvitoja: varsi, jossa soikeat, aaltoilevat lehdet vuorotellen. Palauttaa kärjet, tahot, osuuden juuresta latvaan, varren numeron, lehden reunan ja vedon suunnan."""
    r = np.random.default_rng(siemen); V, F, H, M, L, D, c = [], [], [], [], [], [], 0
    paikat = [(.42, -.30, .82), (.52, -.12, .70), (.36, -.46, .95), (.62, -.34, .88), (.47, -.58, .74), (.70, -.56, 1.0), (.30, -.66, .66), (.58, -.80, .90), (.80, -.20, .60), (.40, -.92, .78), (.15, -.95, .50), (.92, -.75, .86), (.235, -.12, .62), (.215, -.30, .78), (.33, -.06, .56), (.30, -.22, .90), (.19, -.46, .70), (-.55, -1.15, .34), (-.62, -.95, .28), (-.48, -1.35, .38)]
    for m, (ds, db, kor) in enumerate(paikat):
        s, b = KOHTA[0] + ds, KOHTA[1] + db; x0, y0 = kartalle(s, b); z0 = float(pohja(s, b)) - .01; kor = min(kor, -z0 - .10); k = np.linspace(0, 1, 15); nk = r.uniform(0, 6.3); ta = .05 + .09 * r.random(); C = np.stack([x0 + ta * kor * k ** 1.6 * math.cos(nk) + .012 * np.sin(7 * k + nk), y0 + ta * kor * k ** 1.6 * math.sin(nk) + .012 * np.cos(6 * k + nk), z0 + kor * k * (1 - .04 * k)], 1)
        f = np.arange(5) * 2 * np.pi / 5; R = .0029 * (1 - .55 * k); V.append((C[:, None] + np.stack([np.cos(f), np.sin(f), 0 * f], 1)[None] * R[:, None, None]).reshape(-1, 3)); i = np.arange(14)[:, None] * 5; j = np.arange(5)[None]; F.append((np.stack([i + j, i + (j + 1) % 5, i + 5 + (j + 1) % 5, i + 5 + j], -1).reshape(-1, 4)) + c); H.append(np.repeat(k, 5)); M.append(np.full(75, m)); L.append(np.zeros(75)); D.append(np.tile([0, 0, 1.0], (75, 1))); c += 75
        nl = int(kor / .029); a = r.uniform(0, 6.3)
        for q in range(2, nl):
            u = (q + r.uniform(-.25, .25)) / nl; p = np.array([np.interp(u, k, C[:, w]) for w in range(3)]); a += math.pi + r.normal(0, .35); pi_ = r.uniform(.046, .072) * (1 - .38 * u); le = pi_ * r.uniform(.40, .54); ul = np.array([math.cos(a), math.sin(a), r.uniform(.15, .75)]); ul /= np.linalg.norm(ul); si = np.cross(ul, [0, 0, 1.0]); si /= np.linalg.norm(si); no = np.cross(si, ul); g = np.linspace(0, 1, 7); h = np.array([-1, 0, 1.0]); vaihe = r.uniform(0, 6.3)
            P = np.stack([p + ul * pi_ * x - np.array([0, 0, 1.0]) * pi_ * .30 * x * x + si * y * le * math.sin(math.pi * min(x * .92 + .07, 1)) ** .75 + no * (.10 * pi_ * abs(y) + .05 * pi_ * y * math.sin(9 * x + vaihe)) for x in g for y in h]); i = np.arange(6)[:, None] * 3; j = np.arange(2)[None]; V.append(P); F.append(np.stack([i + j, i + j + 1, i + j + 4, i + j + 3], -1).reshape(-1, 4) + c); H.append(np.full(21, u)); M.append(np.full(21, m)); L.append(np.tile(np.abs(h), 7) * .5 + .5); D.append(np.tile(ul, (21, 1))); c += 21
    return tuple(np.concatenate(x) for x in (V, F, H, M, L, D))


def huojuu(V, H, M, t):
    """Kasvit huojuvat hitaasti aallon mukana, latva eniten."""
    a = H ** 1.5; f = 1.5 * t + .9 * np.sin(M * 2.4) ; d = .028 * a * np.sin(f) + .010 * a * np.sin(2.3 * t + M); return V + np.stack([d * N_[0], d * N_[1], -.15 * np.abs(d)], 1)


# ---------- Blender ----------

def nayttamo(o, koko, naytteet, ulos, loki, q, t0):
    """Koko kuva: rinne, kasvit, kivet, puukko, vesi ja valo. Palauttaa funktion, joka asettaa hetken t."""
    import bpy
    import liikkeet as LI
    import nayttamo as N
    import paikat as Q
    import puukko as PU
    from solmut import S, uusi
    KR = LI.ranta()[0]; RA = KR.RA; s = o.s; r = np.random.default_rng(8)
    def vesivari(k, suunta):
        """Veden oma väri katsesuunnassa: kultaista auringon puolella ylhäällä, tummanvihreää syvällä."""
        z = k.n("ShaderNodeSeparateXYZ", {"Vector": suunta}, "Z"); au = k.v("DOT_PRODUCT", suunta, tuple(float(x) for x in VALO)); v = k.vari(k.ala(z, -.55, .30), (.020, .030, .020), (.128, .150, .082)); return k.vari(k.m("MULTIPLY", k.ala(au, .05, .95, 0, .85), k.ala(z, -.35, .20)), v, (.60, .59, .34))
    def vedessa(m, tiheys=.46):
        """Aine veden alla: matkan päässä siihen sekoittuu vettä."""
        nt = m.node_tree; k = S(nt); ul = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); so = ul.inputs[0].links[0].from_socket; d = k.n("ShaderNodeCameraData", ulos="View Distance"); f = k.m("SUBTRACT", 1.0, k.m("EXPONENT", k.m("MULTIPLY", d, -tiheys))); inc = k.v("MULTIPLY", k.n("ShaderNodeNewGeometry", ulos="Incoming"), (-1, -1, -1)); nakyy = k.n("ShaderNodeLightPath", ulos="Is Camera Ray")
        nt.links.new(k.n("ShaderNodeMixShader", {0: k.m("MULTIPLY", f, nakyy), 1: so, 2: k.n("ShaderNodeEmission", {"Color": vesivari(k, inc), "Strength": 1.0})}).outputs[0], ul.inputs[0]); return m
    # hiekkarinne
    ax = lambda a, b, h: np.arange(a, b, h); Sx = np.concatenate([ax(-3, -.6, .12), ax(-.6, 2.4, .022), ax(2.4, 9, .2)]); Bx = np.concatenate([ax(-6, -1.6, .10), ax(-1.6, 1.3, .022), ax(1.3, 3, .1)]); X, Y = np.meshgrid(Sx, Bx, indexing="ij"); n, m = X.shape; ax_, ay_ = kartalle(X, Y); lev = np.clip((X + .1) / .5, 0, 1); Z = pohja(X, Y) + .013 * RA.kohina(X, Y, .22, 3, 3) + .0035 * np.sin(68 * X + 2.4 * np.sin(5 * Y) + 1.5 * RA.kohina(X, Y, .3, 2, 5)) * (1 - .55 * lev)
    i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); d = np.gradient(Z, axis=0) / np.gradient(Sx)[:, None]; su = np.stack([np.full(X.shape, N_[0]), np.full(X.shape, N_[1]), d], -1).reshape(-1, 3)
    def hiekka(k, P): v = k.vari(k.ala(k.kohina(P, 7.0, 4, .6), .34, .66), (.29, .215, .125), (.54, .440, .300)); v = k.vari(k.ala(k.kohina(P, 2.2, 3, .55), .50, .74, 0, .60), v, (.150, .115, .060)); return k.vari(k.ala(k.kohina(P, 90, 2, .5), .60, .74, 0, .35), v, (.66, .57, .42))
    ob = Q.verkko("pohjarinne", np.stack([ax_, ay_, Z], -1).reshape(-1, 3), F, vedessa(KR.aine("Pohjahiekka", hiekka, .95, True)), dict(suunta=su), silea=True); KR.aseta_id(ob, "kallio")
    # pikkukivet ja muutama uponnut oksa
    v0, f0 = KR.pallo(2); V, F, D, c = [], [], [], 0
    for _ in range(46):
        a, b = r.uniform(-.5, 2.3), r.uniform(-1.7, .9); ko = r.uniform(.010, .030) * (1 + 1.5 * (r.random() < .12))
        if math.hypot(a - KOHTA[0], b - KOHTA[1]) < .22: continue
        x, y = kartalle(a, b); t = int(r.integers(97)); vv = v0 * (1 + .35 * RA.kohina(v0[:, 0] * 1.5 + t, v0[:, 1] * 1.3 + v0[:, 2], 1.0, 2, t)[:, None]) * [ko * r.uniform(.8, 1.3), ko * r.uniform(.8, 1.3), ko * .62] + [x, y, float(pohja(a, b)) + .2 * ko]; V.append(vv); F.append(f0 + c); D.append(np.cross(v0, [0, 0, 1.0]) + 1e-3); c += len(vv)
    KR.aseta_id(Q.verkko("pohjakivet", np.concatenate(V), np.concatenate(F), vedessa(KR.aine("Pohjakivi", lambda k, P: k.vari(k.ala(k.kohina(P, 9, 3, .6), .35, .65), (.13, .105, .080), (.36, .30, .22)), .85, True)), dict(suunta=np.concatenate(D)), silea=True), "kallio")
    # ahvenvidat: valo kuultaa lehtien läpi
    VV, VF, H, M, L, VS = vidat(); mt, k, ul = uusi("Ahvenvita"); re = k.attr("reuna", "Fac"); P = k.n("ShaderNodeNewGeometry", ulos="Position"); v = k.vari(k.ala(k.kohina(P, 9, 3, .5), .35, .65), (.085, .110, .026), (.190, .175, .048)); v = k.vari(k.ala(k.attr("osuus", "Fac"), .35, 1.0, 0, .55), v, (.300, .255, .070)); v = k.vari(k.ala(re, 0, .4, .5, 0), v, (.20, .12, .045)); b = k.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .5, "Specular IOR Level": .25})
    k.t.links.new(k.n("ShaderNodeMixShader", {0: k.m("MULTIPLY", .55, k.ala(re, 0, .4)), 1: b, 2: k.n("ShaderNodeBsdfTranslucent", {"Color": k.v("MULTIPLY", v, (2.1, 1.9, 1.0))})}).outputs[0], ul.inputs[0]); a = mt.node_tree.nodes.new("ShaderNodeOutputAOV"); a.aov_name = "suunta"; mt.node_tree.links.new(k.attr("suunta"), a.inputs["Color"]); vita = Q.verkko("ahvenvita", VV, VF, vedessa(mt), dict(osuus=H, reuna=L, suunta=VS), silea=True); KR.aseta_id(vita, "neulaset")
    # puukko
    PK = PU.kappaleet("Pohja", ("kahva", "hela", "tera")); [vedessa(x, .30) for x in {ob.data.materials[0] for ob in PK.values()}]
    # vesi, valo ja valoverkko
    w = bpy.data.worlds.new("Vesi"); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); k = S(w.node_tree); g = k.n("ShaderNodeTexCoord", ulos="Generated"); ul = w.node_tree.nodes.new("ShaderNodeOutputWorld"); k.t.links.new(k.n("ShaderNodeBackground", {"Color": vesivari(k, g), "Strength": k.ala(k.n("ShaderNodeLightPath", ulos="Is Camera Ray"), 0, 1, q.get("hamara", 1.25), 1.0)}).outputs[0], ul.inputs[0])
    au = N.valo(s, tuple(float(x) for x in K + VALO * 20), tuple(float(x) for x in K), 1, 1, (1.0, .93, .70), "Aurinko vedessa"); au.data.type, au.data.energy, au.data.angle = "SUN", q.get("teho", 7.5), math.radians(1.2)
    kuva = bpy.data.images.new("valoverkko", 512, 512, alpha=False, float_buffer=True); kuva.colorspace_settings.name = "Non-Color"; mt, k, ul = uusi("Valoverkko"); t = k.n("ShaderNodeTexImage", {"Vector": k.v("MULTIPLY", k.n("ShaderNodeNewGeometry", ulos="Position"), (1 / 2.6, 1 / 2.6, 0))}); t.image, t.extension = kuva, "REPEAT"; k.t.links.new(k.n("ShaderNodeBsdfTransparent", {"Color": k.v("ADD", k.v("MULTIPLY", t.outputs[0], (.66, .66, .66)), (.34, .34, .34))}).outputs[0], ul.inputs[0]); pi_ = Q.verkko("pinta", [np.array(p, float) for p in ((-20, -20, 0), (26, -20, 0), (26, 28, 0), (-20, 28, 0))], [(0, 1, 2, 3)], mt); pi_.visible_camera = pi_.visible_glossy = pi_.visible_diffuse = False
    # renderi ja maalarin ohjeet samalla tavalla kuin maisema.nayttamo
    N.renderi(s, koko, naytteet, liike=False); s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.transparent_max_bounces = 6, 2, 8; s.view_settings.view_transform, s.view_settings.look = "Standard", "None"; N.kamera(s, *q["kamera"]); s.camera.data.clip_start, s.camera.data.clip_end, s.camera.data.sensor_fit = .02, 200, "HORIZONTAL"; vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_object_index = True; x = vl.aovs.add(); x.name = "suunta"; x.type = "COLOR"
    s.use_nodes = True; nt = s.node_tree; nt.nodes.clear(); rl, cp = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], cp.inputs[0])
    for pn, ni in (("Normal", "nor"), ("IndexOB", "esi"), ("suunta", "suu")): f = nt.nodes.new("CompositorNodeOutputFile"); f.base_path = str(ulos); f.format.file_format, f.format.color_depth, f.format.color_mode, f.format.exr_codec = "OPEN_EXR", "16", "RGB", "ZIP"; f.file_slots[0].path = ni + "_"; nt.links.new(rl.outputs[pn], f.inputs[0])
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97; ka = q["kamera"]; np.savez(ulos / "kamera.npz", p=np.array(ka[0]), k=np.array(ka[1]), mm=np.array(ka[2]))
    from mathutils import Matrix
    def hetki(t):
        R, kes = puukon_paikka(t - t0); p = kes - R @ np.array([0, PU.SUU + PAINO, PU.AKS]); A = np.eye(4); A[:3, :3], A[:3, 3] = R, p
        for ob_ in PK.values(): ob_.matrix_world = Matrix(A.tolist())
        vita.data.vertices.foreach_set("co", huojuu(VV, H, M, t).astype(np.float32).ravel()); vita.data.update(); im = valoverkko(t); kuva.pixels.foreach_set(np.repeat(im.T[..., None], 4, 2).astype(np.float32).ravel()); kuva.update()
    return hetki
