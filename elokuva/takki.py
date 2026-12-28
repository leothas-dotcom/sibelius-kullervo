"""Isän talvivaatteet, vain varjoa varten: puolipitkä takki, hihat, rukkaset, kaulus, talvihousut ja saappaat oikeana geometriana hänen luustonsa päällä joka ruudulla.
Syy (Niko 28.12.2026, k07): neuleinen hahmo venyi lumelle alieniksi, koska käsivarret roikkuivat irti kyljistä ja harallaan olevat sormet venyivät piikeiksi. Varjoa ei muotoilla: vaatteet ovat oikean kokoiset, lamppu ja kävely tekevät loput.

Käyttö (kooda.isan_varjo, k07):
    e2 = AS.Tallenne(...)
    TK.kasivarret_kylkiin(e2)            ennen DE.nayttele: hihat takin kylkiä vasten
    DE.nayttele(o, h2, e2, ...)
    vaatteet = TK.pue(o, h2, e2)         sen jälkeen: kaikki, mikä hänestä varjostaa. varjovalo(hahmot=[*vaatteet, ...]) eikä h2.osat
Laskenta on puhdasta numpya (muodot), joten varjon voi piirtää ilman Blenderiä sovitus.varjo(..., lisa=...).
Akselit: kehon (x vasemmalle, y ylös, z eteen), niin kuin keho.py ja liike.py."""
import math

import numpy as np

import liike as M

HELMA = .27                                                                            # helma lonkkanivelestä alas: reiden puoliväli, jolloin jalat näkyvät varjossa helman alta
HIHA = (.082, .078, .066)                                                              # hihan säde olkapäällä, kyynärpäässä ja ranteessa
NS = 40                                                                                # kärkiä renkaassa


def _yks(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _taso(v):
    return _yks(v * np.array([1.0, 0, 1.0]))


def _akselit(P):
    """Hartioiden ja lantion leveyssuunta (vasemmalle) ja eteenpäin, vaakatasossa."""
    xh, xl = _taso(P["upperarm01.L"] - P["upperarm01.R"]), _taso(P["upperleg01.L"] - P["upperleg01.R"])
    return xh, xl


def _runko(P):
    """Takin renkaat kaulasta helmaan: (keskikohta, leveyssuunta, puolileveys, puolisyvyys)."""
    xh, xl = _akselit(P)
    nis, har, lon = P["neck01"], (P["upperarm01.L"] + P["upperarm01.R"]) / 2, (P["upperleg01.L"] + P["upperleg01.R"]) / 2
    leveys = np.linalg.norm(P["upperarm01.L"] - P["upperarm01.R"], axis=1).mean() / 2
    y = np.array([0, 1.0, 0])
    r = []
    ylos = nis * .8 + har * .2                                                           # kaulan juuri: selän ja rinnan keskellä
    for k, w, d in ((.045, .070, .075), (.022, .100, .090), (.000, .150, .108)):              # kaulalta hartialle viistosti: epäkäslihas ja takin toppaus
        r.append((ylos + k * y, xh, w, d))
    har = har * .8 + ylos * .2
    for u, w, d in ((.0, leveys + .034, .128), (.14, leveys + .030, .148), (.34, .205, .156), (.60, .200, .152), (.82, .208, .154), (1.0, .216, .158)):      # u = hartioista lonkkaan
        c = har * (1 - u) + lon * u
        r.append((np.stack([c[:, 0], np.minimum(c[:, 1], (ylos - .045 * y)[:, 1]), c[:, 2]], -1), _yks(xh * (1 - u) + xl * u), w, d))
    return r, lon, xl


def _rengas(c, x, w, d, pot=2.5):
    """Pyöristetty soikio: n ruutua, NS kärkeä."""
    a = np.linspace(0, 2 * math.pi, NS, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    r = (np.abs(ca) ** pot + np.abs(sa) ** pot) ** (-1 / pot)
    z = np.cross(x, np.array([0, 1.0, 0]))
    return c[:, None] + (r * ca * w)[None, :, None] * x[:, None] + (r * sa * d)[None, :, None] * z[:, None]


def _helma(P, lon, xl, osuudet=(.25, .5, .75, 1.0)):
    """Helma roikkuu lantiolta ja antaa periksi askeleelle: etummainen reisi työntää sitä eteen, taaempi taakse. Kangas tulee hiukan jäljessä."""
    a = np.linspace(0, 2 * math.pi, NS, endpoint=False)
    z = np.cross(xl, np.array([0, 1.0, 0]))
    su = np.cos(a)[None, :, None] * xl[:, None] + np.sin(a)[None, :, None] * z[:, None]
    out = []
    for u in osuudet:
        al = HELMA * u
        c = lon - np.array([0, al, 0])
        R = _rengas(c, xl, .216 + .008 * u, .156, 2.4)
        r = np.linalg.norm(R - c[:, None], axis=2)
        for p in "LR":
            h, k = P[f"upperleg01.{p}"], P[f"lowerleg01.{p}"]
            q = h + (k - h) * np.clip(al / np.maximum((h - k)[:, 1], .15), 0, 1.0)[:, None]
            r = np.maximum(r, ((q - c)[:, None] * su).sum(2) + .092)                         # reisi, housut ja takin paksuus
        if len(r) > 6:
            v = r.copy()
            v[2:] = r[:-2]                                                               # kaksi ruutua jäljessä
            r = np.maximum(M.gauss(v, 2.0), r - .025)
        out.append(c[:, None] + r[..., None] * su)
    return out


def _putki(pisteet, sateet, ylos=None, lit=None, pyorea=(True, True)):
    """Putki murtoviivan ympärille, päät pyöristettyinä. lit = litteys toiseen suuntaan (rukkanen)."""
    X, R, Lt = list(pisteet), list(sateet), list(lit or [1.0] * len(sateet))
    n = len(X[0])
    d = [_yks(X[min(i + 1, len(X) - 1)] - X[max(i - 1, 0)]) for i in range(len(X))]
    ap = np.broadcast_to(np.array([0, 0, 1.0]) if ylos is None else ylos, (n, 3))
    paa = lambda i, s: [(X[i] + s * d[i] * R[i] * Lt[i] * math.sin(b), d[i], R[i] * math.cos(b), Lt[i]) for b in np.radians([30, 58, 80, 89.5])]
    renk = (paa(0, -1)[::-1] if pyorea[0] else []) + [(X[i], d[i], R[i], Lt[i]) for i in range(len(X))] + (paa(-1, 1) if pyorea[1] else [])
    a = np.linspace(0, 2 * math.pi, NS, endpoint=False)
    out = []
    for c, dd, r, l in renk:
        s = _yks(np.cross(dd, ap))
        t = np.cross(s, dd)
        out.append(c[:, None] + r * (np.cos(a)[None, :, None] * l * s[:, None] + np.sin(a)[None, :, None] * t[:, None]))
    return out


def _pinta(renk):
    """Renkaat verkoksi, päissä kannet: (V (n, m, 3), F (nelikulmiot))."""
    V = np.concatenate(renk, 1)
    k = len(renk)
    F = [(i * NS + j, i * NS + (j + 1) % NS, (i + 1) * NS + (j + 1) % NS, (i + 1) * NS + j) for i in range(k - 1) for j in range(NS)]
    for i in (0, k - 1):
        F += [(i * NS + j, i * NS + j + 1, i * NS + NS - 2 - j, i * NS + NS - 1 - j) for j in range(NS // 2 - 1)]
    return V, np.array(F, np.int32)


def muodot(P):
    """{nimi: (V (n ruutua, m, 3) kehon akseleissa, F)}. P = nivelet {luu: (n, 3)}."""
    r, lon, xl = _runko(P)
    out = {"takki": _pinta([_rengas(*q) for q in r] + _helma(P, lon, xl))}
    # kaulus pystyssä kaulan ympärillä, leuan alla
    k0, k1 = P["neck01"], P["neck01"] + .040 * _yks(P["head"] - P["neck01"])
    out["kaulus"] = _pinta(_putki([k0 - .03 * _yks(k1 - k0), k0 + .4 * (k1 - k0), k1], [.080, .070, .064], pyorea=(False, False)))
    for p in "LR":
        S, E, W, f = P[f"upperarm01.{p}"], P[f"lowerarm01.{p}"], P[f"wrist.{p}"], P[f"finger3-1.{p}"]
        olka = S + np.array([0, .028, 0])                                                   # talvitakin hartia on topattu: leveä ja melkein suora
        out[f"hiha.{p}"] = _pinta(_putki([olka, S + .5 * (E - S), E, E + .5 * (W - E), W], [HIHA[0], .084, HIHA[1], .072, HIHA[2]]))
        kasi = _yks(_yks(f - W) + .8 * _yks(W - E))                                         # rukkanen jatkaa hihaa: ei yhtään sormea
        etu = _taso(P["upperleg01.L"] - P["upperleg01.R"])
        out[f"rukkanen.{p}"] = _pinta(_putki([W - .03 * kasi, W + .05 * kasi, W + .115 * kasi], [.056, .060, .054], ylos=etu, lit=[.92, .84, .80]))      # kämmen reittä kohti: leveys kulkusuuntaan
        H, K_, A, T = (P[f"{q}.{p}"] for q in ("upperleg01", "lowerleg01", "foot", "toe2-1"))
        out[f"lahje.{p}"] = _pinta(_putki([H, K_, K_ + .55 * (A - K_), A + .04 * _yks(K_ - A)], [.092, .072, .068, .062]))
        out[f"saapas.{p}"] = _pinta(_putki([A + .13 * _yks(K_ - A), A, A * .5 + T * .5, T + .03 * _yks(T - A)], [.066, .062, .055, .046]))
    return out


def kasivarret_kylkiin(e, ilma=-.020):
    """Käsivarret olkapäästä lähemmäs kylkiä juuri niin paljon, että hiha koskettaa takkia (2 cm toppaukseen painuneena). Muu liike, myös käsien heilunta eteen ja taakse, on tallenteen. Palauttaa suurimmat käännökset asteina."""
    kulmat = {}
    for p, sg in (("L", 1), ("R", -1)):
        yht = 0.0
        for _ in range(3):
            P = e.P()
            r, lon, xl = _runko(P)
            S, W = (P[f"{q}.{p}"] for q in ("upperarm01", "wrist"))
            ulk = sg * xl
            sis = ((W - lon) * ulk).sum(1)                                               # ranne nyt keskiviivasta; kyynärpää on sisempänä ja painuu takin toppaukseen
            tar = (.216 + HIHA[2] + ilma - sis) / np.maximum((S - W)[:, 1], .15)
            if len(tar) > 6:
                tar = M.gauss(tar, 2.0)
            tar = np.clip(tar, -.35, .35)
            K_ = M.kierto_akselista(np.cross(ulk, np.array([0, 1.0, 0])), tar)
            # suunta tarkistetaan: ranteen pitää liikkua ulospäin, kun tar > 0
            m = (np.einsum("nij,nj->ni", K_, W - S) - (W - S))
            if float(((m * ulk).sum(1) * np.sign(tar)).mean()) < 0:
                K_ = np.swapaxes(K_, 1, 2)
            for l in e.G:
                if l.endswith("." + p) and l.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")):
                    e.G[l] = K_ @ e.G[l]
            yht = yht + tar
        kulmat[p] = float(np.degrees(yht[np.argmax(np.abs(yht))]))
    return kulmat


def pue(o, h, e):
    """Kappaleet, jotka tekevät isän varjon: pää omasta kehosta, lyhyt tukka (sama kuin kesällä), takki, rukkaset, housut ja saappaat. Kameralle näkymättömiä. Kutsutaan DE.nayttelen jälkeen; h.osat vaihtuu näihin."""
    import hahmo as H
    import kesa as KE
    import nayttamo as N
    import paikat as Q
    # hänestä itsestään jää varjoon pää ja kaula: keho ilman käsiä, ei neuletta, ei pitkää tukkaa
    g = h.ob.vertex_groups.new(name="_paa")
    luut = {q.index for q in h.ob.vertex_groups if q.name.startswith(("head", "neck", "jaw", "special", "eye", "oris", "levator", "risorius", "orbicularis", "temporalis", "oculi", "tongue"))}
    g.add([v.index for v in h.ob.data.vertices if sum(x.weight for x in v.groups if x.group in luut) > .4], 1.0, "REPLACE")
    m = h.ob.modifiers.new("Vain pää", "MASK")
    m.vertex_group = "_paa"
    for q in h.osat:
        q.hide_render = q is not h.ob
    ma, ob = N.aine("Takki varjoon", (.05, .05, .05), .95), []
    for nimi, (V, F) in muodot({k: v @ H.C for k, v in h.P.items()}).items():                # h.P on jo Blenderin akseleissa
        V = (V @ H.C.T).astype(np.float32)
        q = Q.verkko("isan_" + nimi, V[0], F, ma, silea=True)

        def f(t, i, q=q, V=V):
            q.data.vertices.foreach_set("co", V[min(i, len(V) - 1)].ravel())
            q.data.update()
        o.joka(f)
        ob.append(q)
    h.osat = [h.ob, KE.lyhyt_tukka(o, h), *ob]
    for q in h.osat:
        for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            setattr(q, a, False)
    return list(h.osat)
