"""Isän puukko, tuppi ja kannin: yksi malli koko II osaan (käsis 0:00 "isän puukko, aivan liian iso pojalle"). Aikuisen miehen puukko: kahva 11 cm visakoivua, terä 10,5 cm, helat messinkiä. Tuppi on ruskeaa nahkaa, siihen on poltettu isän nimi KALERVO, ja se riippuu vyöstä nahkaisessa kantimessa, joten se heiluu.
Messinkiä on vain puukossa: tyhjä tuppi ei kiillä.
Oma akselisto metreinä: x = vyön suuntaan (oikealla lonkalla taakse), y = alas, z = ulos lonkasta. Nolla on vyön ulkopinta kantimen kohdalla. Muoto ja heilunta lasketaan ilman Blenderiä (tikku.py mittaa samalla); kappaleet() tekee esineet Blenderiin."""
import math

import numpy as np

SUU, AKS = .070, .0205                                                                    # tupen suu näin paljon vyön alapuolella, tupen keskiviiva näin paljon vyön pinnasta ulos
KULMA = -math.radians(114)                                                                # paikka vyöllä: oikea takalonkka
NUMERO, HELA = 16, 17                                                                     # omat numerot maalarille: vedot eivät sekoitu housuihin, ja messinki saa aina kiillon
VARSI = .17                                                                               # heilurin pituus (hitausmomentti / massan matka vyöstä)
# (matka tupen suusta alas, puolileveys, puolipaksuus, siirto eteen)
TUPPI = [(-.001, .0190, .0150, 0), (.004, .0194, .0154, 0), (.009, .0186, .0146, 0), (.030, .0178, .0138, 0), (.050, .0172, .0131, 0), (.060, .0160, .0108, 0), (.069, .0151, .0086, .0002), (.100, .0145, .0079, .0008), (.130, .0132, .0071, .0020), (.155, .0111, .0061, .0036), (.170, .0088, .0052, .0049), (.178, .0062, .0042, .0056), (.1825, .0030, .0025, .0060)]
KAHVA = [(-.0660, .0121, .0097, 0), (-.052, .0127, .0102, 0), (-.030, .0138, .0110, 0), (-.006, .0131, .0104, 0), (.020, .0121, .0096, 0), (.046, .0114, .0091, 0)]
NIMI, NIMI_Y, NIMI_KORKEUS = "KALERVO", (.0720, .1470), .0130                             # nimi lukee ylhäältä alas terän kohdalla


def _kayra(P, vali=.0025):
    """Profiili tiheämmäksi pehmeänä (monotoninen kuutio)."""
    P = np.array(P, float); x = P[:, 0]; q = np.unique(np.r_[np.arange(x[0], x[-1], vali), x[-1]]); i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(x) - 2); h = np.diff(x); u = ((q - x[i]) / h[i])[:, None]; d = np.diff(P[:, 1:], axis=0) / h[:, None]; m = np.zeros_like(P[:, 1:]); m[0], m[-1] = d[0], d[-1]; a, b = d[:-1], d[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / (a + b + 1e-30), 0)
    return np.column_stack([q, (2 * u ** 3 - 3 * u * u + 1) * P[i, 1:] + (u ** 3 - 2 * u * u + u) * h[i, None] * m[i] + (-2 * u ** 3 + 3 * u * u) * P[i + 1, 1:] + (u ** 3 - u * u) * h[i, None] * m[i + 1]])


def pinta(R, n=32):
    """Pyöreä kappale renkaista (y, puolileveys, puolipaksuus, siirto eteen). Alaspäin kulkiessa pinta osoittaa ulos, ylöspäin kulkiessa sisään (tupen sisäseinä)."""
    f = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([np.stack([-s + a * np.cos(f), np.full(n, SUU + y), AKS + b * np.sin(f)], 1) for y, a, b, s in R]); j, k = np.arange(n), (np.arange(n) + 1) % n
    return V, np.concatenate([np.stack([q * n + j, (q + 1) * n + j, (q + 1) * n + k, q * n + k], 1) for q in range(len(R) - 1)])


def nauha(P, leveys, paksuus):
    """Nahkakaistale polkua (y, z) pitkin."""
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); no = np.stack([-d[:, 1], d[:, 0]], 1) * paksuus / 2; l = leveys / 2; V = np.concatenate([np.array([[sx * l, *(p + sn * m)] for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for p, m in zip(P, no)]); j, k = np.arange(4), (np.arange(4) + 1) % 4
    F = np.concatenate([np.stack([q * 4 + j, q * 4 + k, (q + 1) * 4 + k, (q + 1) * 4 + j], 1) for q in range(len(P) - 1)] + [np.array([[3, 2, 1, 0]]), np.array([[0, 1, 2, 3]]) + 4 * (len(P) - 1)]); return V, F


def yhteen(*osat):
    V, F, c = [], [], 0
    for v, f in osat: V.append(v); F.append(f + c); c += len(v)
    return np.concatenate(V), np.concatenate(F)


def muoto():
    """{"tuppi", "kahva", "hela", "tera"}: (kärjet, tahot). Hela = perähela kahvan päässä ja etuhela terän juuressa; tupessa niistä näkyy perähela."""
    T = _kayra(TUPPI); u = np.linspace(.050, .0005, 14); si = np.array([(y, *(np.array([np.interp(y, T[:, 0], T[:, j]) for j in (1, 2)]) - .0028), 0) for y in u]); tyvi = [(.052, .0004, .0004, 0)]; reuna = [(-.0018, si[-1, 1] + .0009, si[-1, 2] + .0009, 0), (-.0020, si[-1, 1] + .0019, si[-1, 2] + .0019, 0)]
    kannin = nauha([(SUU + .034, AKS - .0148), (SUU + .020, AKS - .0152), (SUU + .004, .0060), (.045, .0056), (.020, .0053), (.0, .0051), (-.012, .0049), (-.0165, .0030), (-.0172, .0004), (-.0150, -.0016), (-.006, -.0022)], .0150, .0028)
    tuppi = yhteen(pinta(tyvi + [tuple(x) for x in si] + reuna + [tuple(x) for x in T] + [(.1838, .0004, .0004, .0061)]), kannin)
    kahva = pinta([(-.0662, .0004, .0004, 0)] + [tuple(x) for x in _kayra(KAHVA)] + [(.0462, .0004, .0004, 0)]); hela = yhteen(pinta([(-.0772, .0003, .0003, 0), (-.0770, .0022, .0020, 0), (-.0757, .0026, .0023, 0), (-.0755, .0080, .0063, 0), (-.0744, .0112, .0090, 0), (-.0726, .0129, .0104, 0), (-.0700, .0132, .0107, 0), (-.0672, .0131, .0106, 0), (-.0655, .0126, .0101, 0), (-.0652, .0118, .0094, 0)]), pinta([(.0452, .0110, .0088, 0), (.0456, .0121, .0097, 0), (.0480, .0123, .0098, 0), (.0530, .0119, .0094, 0), (.0560, .0112, .0086, 0), (.0568, .0004, .0004, 0)]))
    y = np.r_[np.linspace(.056, .126, 12), .126 + .035 * np.linspace(0, 1, 13)[1:]]; w = np.clip((y - .126) / .035, 0, 1); ha, te = np.full(len(y), .0088) - .0012 * w, -.0116 + .0192 * w ** 2.1; pa = .0019 * (1 - .72 * w); te = np.minimum(te, ha - .0004); V, m = [], len(y)      # selkä suora, terä kaartuu kärkeen
    for a, b, c, q in zip(y, ha, te, pa): k = b + (c - b) * .52; V += [[x, SUU + a, AKS + z] for x, z in ((b, q), (k, q * .96), (c, 0), (k, -q * .96), (b, -q))]
    j, k = np.arange(5), (np.arange(5) + 1) % 5; tera = np.array(V, float), np.concatenate([np.stack([q * 5 + j, q * 5 + k, (q + 1) * 5 + k, (q + 1) * 5 + j], 1) for q in range(m - 1)])
    return dict(tuppi=tuppi, kahva=kahva, hela=hela, tera=tera)


# ---------- isän nimi ----------

KIRJAIMET = {"K": (.60, [[(0, 0), (.02, 1)], [(.01, .42), (.56, 1)], [(.17, .56), (.60, 0)]]), "A": (.66, [[(0, 0), (.32, 1), (.66, 0)], [(.12, .34), (.54, .36)]]), "L": (.50, [[(.02, 1), (0, 0), (.50, .02)]]), "E": (.52, [[(.50, 1), (0, .98), (0, 0), (.52, .02)], [(0, .52), (.41, .53)]]),
             "R": (.58, [[(0, 0), (0, 1), (.30, 1), (.46, .93), (.52, .78), (.46, .62), (.30, .53), (0, .50)], [(.22, .51), (.58, 0)]]), "V": (.64, [[(0, 1), (.31, 0), (.64, 1)]]), "O": (.68, [[(.34 + .34 * math.cos(a), .5 + .5 * math.sin(a)) for a in np.linspace(.4, .4 + 2 * math.pi, 25)]])}


def nimikuva(nimi=NIMI, h=150, vali=.24, viiva=.062):
    """Poltettu nimi: 0 = nahka, 1 = musta poltinjälki. Kuva [ylös, lukusuunta], alin rivi ensin. Kirjaimet ovat käsin poltettuja: vähän vinossa, ja raudan pysähdyspaikoissa on tummempi täplä."""
    r = np.random.default_rng(7); lev = sum(KIRJAIMET[c][0] for c in nimi) + vali * (len(nimi) - 1); W, H = int(round(h * (lev + .2))), int(round(h * 1.2)); X, Y = np.meshgrid((np.arange(W) + .5) / h - .1, (np.arange(H) + .5) / h - .1); D = np.full(X.shape, 9.0); x0 = 0.0
    for c in nimi:
        b, V = KIRJAIMET[c]; k, dy, ko = math.radians(r.normal(0, 1.8)), r.normal(0, .018), 1 + r.normal(0, .025)
        for q in V:
            q = (np.array(q) - [b / 2, .5]) * ko @ np.array([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]]) + [x0 + b / 2, .5 + dy]
            for (ax, ay), (bx, by) in zip(q[:-1], q[1:]): dx, dy_ = bx - ax, by - ay; t = np.clip(((X - ax) * dx + (Y - ay) * dy_) / (dx * dx + dy_ * dy_ + 1e-12), 0, 1); D = np.minimum(D, np.hypot(X - ax - t * dx, Y - ay - t * dy_))
            for ax, ay in q[[0, -1]]: D = np.minimum(D, np.hypot(X - ax, Y - ay) - .018)
        x0 += b + vali
    u = np.clip((viiva + .022 - D) / .044, 0, 1); return (u * u * (3 - 2 * u)).astype(np.float32)


# ---------- paikka lonkalla ja heilunta ----------

def kehys(ulos, alas):
    """Akselit sarakkeina (x, y, z) suunnista ulos ja alas."""
    d = np.asarray(alas, float); d = d / np.linalg.norm(d, axis=-1, keepdims=True); u = np.asarray(ulos, float); u = u - d * (u * d).sum(-1, keepdims=True); u = u / np.linalg.norm(u, axis=-1, keepdims=True); return np.stack([np.cross(d, u), d, u], -1)


_T = _kayra(TUPPI)


def tarvittava_kulma(V, p, R, vara=.0015):
    """Kuinka paljon (rad) tupen pitää kääntyä ulos, ettei se mene housujen läpi. V = housujen kärjet, p = kiinnityskohta, R = kehys."""
    q = (V - p) @ R; y = q[:, 1] - SUU; m = (y > -.012) & (y < .186) & (np.abs(q[:, 0]) < .045)
    if not m.any(): return 0.0
    q, y = q[m], y[m]; a, b, s = (np.interp(y, _T[:, 0], _T[:, j]) for j in (1, 2, 3)); x = (q[:, 0] + s) / a; tausta = AKS - b * np.sqrt(np.clip(1 - np.clip(np.abs(x), 0, .92) ** 2, 0, 1)); pen = q[:, 2] - tausta + vara - 1.1 * np.maximum(np.abs(q[:, 0] + s) - .92 * a, 0); return max(float(np.arctan2(pen, q[:, 1]).max()), 0.0)


def heilunta(p, ulos, alas, V, fps=24, osat=10, vaimennus=1.7, hankaus=6.0):
    """Tuppi on heiluri: kiinnityskohta kulkee lantion mukana, painovoima vetää alas ja lonkka ja reisi pitävät sen ulkopuolellaan. Kaikki syöttö joka ruudulta maailman mitoissa (z ylös): p (n, 3), ulos (n, 3), alas (n, 3) = lantion oma alas, V (n, m, 3) = housujen kärjet lonkan seudulta. Palauttaa kehykset (n, 3, 3) ja kulman ulos lonkasta (n)."""
    n, h = len(p), 1 / fps / osat; g = np.array([0, 0, -9.81]); q = np.array([0, 0, -1.0]); R = kehys(ulos[0], q); k = tarvittava_kulma(V[0], p[0], R); q = q * math.cos(k) + R[:, 2] * math.sin(k); x = p[0] + VARSI * q; v = np.zeros(3); Rt, K = np.zeros((n, 3, 3)), np.zeros(n); ka = np.zeros(n)
    for i in range(n):
        for s in range(osat if i else 1):
            w = (s + 1) / osat if i else 1.0; j = max(i - 1, 0); pi, ui, Vi = p[j] * (1 - w) + p[i] * w, ulos[j] * (1 - w) + ulos[i] * w, V[j] * (1 - w) + V[i] * w
            if i: v = v * math.exp(-(hankaus if ka[j] > 0 else vaimennus) * h) + g * h; uusi = x + v * h
            else: uusi = x
            q = uusi - pi; q /= np.linalg.norm(q); R = kehys(ui, q); k = tarvittava_kulma(Vi, pi, R)
            if k > 0: q = q * math.cos(k) + R[:, 2] * math.sin(k); R = kehys(ui, q); ka[i] = k
            uusi = pi + VARSI * q; v = (uusi - x) / h if i else v
            if k > 0: v = v - R[:, 2] * max(v @ R[:, 2] - .25, 0)                              # reisi työntää, ei linkoa
            x = uusi
        Rt[i], K[i] = R, k
    w = np.array([.25, .5, .25]); q = np.pad(Rt[:, :, 1], ((1, 1), (0, 0)), mode="edge"); q = w[0] * q[:-2] + w[1] * q[1:-1] + w[2] * q[2:]; return kehys(ulos, q), ka


# ---------- Blender ----------

def aineet():
    """Nahka (nimi poltettuna), visakoivu, messinki ja teräs. Värit ovat kappaleen omissa mitoissa, joten ne kulkevat sen mukana."""
    import bpy
    from solmut import uusi
    U = {}
    def aine(nimi, tee):
        m, q, ul = uusi(nimi); P = q.n("ShaderNodeTexCoord", ulos="Object"); vari, lisat = tee(q, P); b = q.n("ShaderNodeBsdfPrincipled", {"Base Color": vari, **lisat}); q.t.links.new(b.outputs[0], ul.inputs[0]); U[nimi] = m
    def nahka(q, P):
        x = q.n("ShaderNodeSeparateXYZ", {"Vector": P}); y = q.m("SUBTRACT", x.outputs[1], SUU); v = q.vari(q.ala(q.kohina(P, 55, 4, .6), .30, .72), (.235, .115, .050), (.400, .215, .100)); v = q.vari(q.ala(q.kohina(P, 11, 3, .5), .50, .75, 0, .55), v, (.165, .078, .036))
        kuluma = q.ala(q.m("ABSOLUTE", x.outputs[0]), .0105, .0165, 0, .55); v = q.vari(q.m("MULTIPLY", kuluma, q.ala(y, .058, .070)), v, (.52, .315, .165))
        ura = 0.0
        for k in (.0105, .0140, .0560, .0600, .0640): u = q.ala(q.m("ABSOLUTE", q.m("SUBTRACT", y, k)), .0005, .0011, 1, 0); ura = u if ura == 0.0 else q.m("MAXIMUM", ura, u)
        v = q.vari(q.m("MULTIPLY", ura, .75), v, (.060, .028, .014)); im = nimikuva(); h_, w_ = im.shape; ku = bpy.data.images.new("KALERVO", w_, h_, alpha=False, float_buffer=True); ku.colorspace_settings.name = "Non-Color"; ku.pixels.foreach_set(np.repeat(im[..., None], 4, 2).astype(np.float32).ravel()); ku.update(); ku.pack()
        pit = NIMI_Y[1] - NIMI_Y[0]; ko = pit * h_ / w_; t = q.n("ShaderNodeTexImage", {"Vector": q.n("ShaderNodeCombineXYZ", {"X": q.m("DIVIDE", q.m("SUBTRACT", y, NIMI_Y[0]), pit), "Y": q.m("DIVIDE", q.m("SUBTRACT", ko / 2, q.m("ADD", x.outputs[0], .0015)), ko)})}); t.image, t.extension = ku, "CLIP"
        v = q.vari(q.m("MULTIPLY", t.outputs[0], q.ala(x.outputs[2], AKS + .001, AKS + .003, 0, .93)), v, (.020, .010, .007)); return v, {"Roughness": q.ala(q.kohina(P, 30, 3, .5), .3, .7, .42, .62), "Specular IOR Level": .35}
    def visa(q, P):
        s = q.v("MULTIPLY", P, (1, .45, 1)); v = q.vari(q.ala(q.kohina(s, 60, 4, .6), .3, .7), (.66, .40, .155), (.50, .270, .090)); v = q.vari(q.ala(q.kohina(s, 145, 3, .75), .575, .665), v, (.185, .080, .030)); return v, {"Roughness": .34, "Specular IOR Level": .5, "Coat Weight": .25, "Coat Roughness": .22}
    aine("Tuppinahka", nahka); aine("Visakoivu", visa); aine("Messinki", lambda q, P: (q.vari(q.ala(q.kohina(P, 90, 3, .6), .35, .75, 0, .5), (.90, .59, .15), (.62, .36, .09)), {"Metallic": 1.0, "Roughness": .24})); aine("Hiiliteras", lambda q, P: (q.vari(q.ala(q.kohina(P, 60, 4, .6), .35, .7), (.46, .48, .49), (.25, .26, .27)), {"Metallic": 1.0, "Roughness": .30})); return U


def kappaleet(nimi="Isän", osat=("tuppi", "kahva", "hela", "tera")):
    """Blenderin esineet {osa: kappale} omissa mitoissaan; paikka annetaan aseta():lla tai suoraan matrix_worldilla."""
    import paikat as Q
    A = aineet(); M = muoto(); U = {}
    for k in osat: ob = Q.verkko(f"{nimi}_{k}", *M[k], A[dict(tuppi="Tuppinahka", kahva="Visakoivu", hela="Messinki", tera="Hiiliteras")[k]], silea=k != "tera"); ob.pass_index = HELA if k == "hela" else NUMERO; U[k] = ob
    return U


def aseta(kappaleet_, ruudut, R, p):
    """Paikka ja asento avaimina joka ruudulle. R (n, 3, 3) kehykset ja p (n, 3) nollakohdat maailmassa."""
    from mathutils import Matrix
    ed = None; Q_ = []
    for r in R: q = Matrix(r.tolist()).to_quaternion(); q = -q if ed is not None and q.dot(ed) < 0 else q; ed = q.copy(); Q_.append(q)
    for ob in kappaleet_:
        ob.parent = None; ob.rotation_mode = "QUATERNION"; ob.animation_data_clear()
        for f, q, c in zip(ruudut, Q_, p): ob.location, ob.rotation_quaternion = tuple(float(a) for a in c), q; ob.keyframe_insert("location", frame=int(f)); ob.keyframe_insert("rotation_quaternion", frame=int(f))
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
