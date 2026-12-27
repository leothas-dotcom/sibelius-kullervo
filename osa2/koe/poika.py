"""Pieni Kullervo (noin kuusi vuotta) nojaa honkaan ja katsoo järvelle: poika(o, honka, puoli, suunta) -> hahmo.Ihminen."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "elokuva"))
import numpy as np

import hahmo as H
import liike as M
from solmut import uusi

LAHJE = .205                                                       # lahkeen suu polven alla (m, lepoasento)
HELMA = .425                                                       # paidan helma reisien puolivälissä
OLKA = .050                                                        # olkanivelestä paidan pintaan
KEINU, JAKSO = 1.5, 3.0                                            # astetta nilkoista, sekuntia
NOJA = 6.5                                                         # astetta runkoa kohti
KASI = (.020, -12.0, .03)                                          # kämmen kuorella: irti pinnasta (m), kallistus sormia kohti, sormien koukku
Y = np.array([0, 1.0, 0])

_l = H.ASUT["lapsi"]
H.ASUT["paimen"] = dict(_l, lahje=LAHJE, reppu=0, helma=.070, vaatteet=[q for q in _l["vaatteet"] if q[0] != "kengat"])


def keho(p):
    """Blenderin piste tai suunta -> kehon akselit."""
    return np.array([p[0], p[2], -p[1]], float)


def m_pellava(nimi, vari, tumma, lapi=.12, laskos=0.0):
    """Yksivärinen kudottu kangas: iso haalea vaihtelu, nurja puoli varjossa."""
    m, s, ulos = uusi(nimi)
    p = s.attr("lepo")
    v = s.vari(s.ala(s.kohina(p, 9, 3, .5), .3, .7), tumma, vari)
    nurja = s.n("ShaderNodeNewGeometry", ulos="Backfacing")
    v = s.vari(nurja, v, s.v("MULTIPLY", v, (.40, .37, .34)))
    b = {"Base Color": v, "Roughness": .92, "Specular IOR Level": .15, "Sheen Weight": .12}
    if laskos:                                                     # isot pystylaskokset vartalossa, vinot renkaat hihassa
        yv, yh = s.attr("ymp_v"), s.attr("ymp_h")
        kv, kh = s.kohina(s.v("MULTIPLY", yv, (2.0, 2.0, 4.0)), 1.0, 1, .4), s.kohina(s.v("MULTIPLY", yh, (.8, .8, 20.0)), 1.0, 1, .4)
        jyrk = lambda x: s.ala(s.m("ABSOLUTE", s.m("SUBTRACT", x, .5)), 0.0, .16)
        hi = s.ala(s.attr("hiha", "Fac"), .45, .60)
        b["Normal"] = s.kuoppa(s.m("ADD", s.m("MULTIPLY", jyrk(kv), s.m("SUBTRACT", 1.0, hi)), s.m("MULTIPLY", jyrk(kh), s.m("MULTIPLY", hi, .55))), 1.0, laskos)
    b = s.n("ShaderNodeBsdfPrincipled", b)
    s.t.links.new(s.n("ShaderNodeMixShader", {0: lapi, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})}).outputs[0], ulos.inputs[0])
    return m


def m_olki():
    """Oljenvaalea tukka; valo lasketaan enimmäkseen tukan omasta pinnasta niin kuin moottorin tukassa."""
    m, s, ulos = uusi("Olki")
    v = s.vari(s.attr("sav", "Fac"), (.78, .56, .28), (1.0, .85, .53))
    v = s.vari(s.ala(s.attr("kohta", "Fac"), .0, .5), s.v("MULTIPLY", v, (.66, .58, .48)), v)
    ul = s.n("ShaderNodeVectorTransform", {"Vector": s.attr("ulos")}, "Vector", vector_type="NORMAL", convert_from="OBJECT", convert_to="WORLD")
    no = s.v("NORMALIZE", s.v("ADD", s.v("SCALE", s.n("ShaderNodeNewGeometry", ulos="Normal"), sk=.35), s.v("SCALE", ul, sk=.65)))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Normal": no, "Roughness": .55, "Specular IOR Level": .3, "Sheen Weight": .1})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: .38, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})}).outputs[0], ulos.inputs[0])
    return m


def _lyhyt(S, osa=.68):
    """Hiuksesta jää tyvi: lyhyeksi leikattu pörröinen tukka."""
    m = S.shape[1]
    q = np.linspace(0, (m - 1) * osa, m)
    i = np.minimum(q.astype(int), m - 2)
    w = (q - i).reshape((1, m) + (1,) * (S.ndim - 2))
    return S[:, i] * (1 - w) + S[:, i + 1] * w


class Poika(H.Ihminen):
    """Moottorin lapsi talonpojan vaatteissa: väljä pellavapaita, polvihousut, paljaat jalat."""
    def __init__(self, nimi="poika", puoli=1):
        self.puoli = puoli                                         # runko on hänen vasemmallaan (+1) tai oikeallaan (-1)
        suortuvat = H._suortuvat
        H._suortuvat = lambda n, S, *x, **k: suortuvat(n, _lyhyt(S), *x, **dict(k, vap=None if k.get("vap") is None else _lyhyt(k["vap"])))
        try:
            super().__init__("lapsi", nimi=nimi, asu="paimen")
        finally:
            H._suortuvat = suortuvat
        for osa, m in (("neule", m_pellava("Pellava", (.80, .74, .60), (.67, .61, .48), laskos=.0085)), ("housut", m_pellava("Sarka", (.200, .130, .078), (.140, .092, .058), 0.0))):
            ob = next(q for q in self.vaatteet if q.name.endswith(osa))
            ob.data.materials[0] = m
            self.materiaalit[osa] = m
        self.materiaalit["hius"] = self.hius.data.materials[0] = m_olki()
        for q in self.hius.modifiers["Kayrat"].node_group.nodes:
            if q.type == "SET_MATERIAL":
                q.inputs["Material"].default_value = self.materiaalit["hius"]
        self._poimut(next(q for q in self.vaatteet if q.name.endswith("neule")))   # moottorin poimut kyynärtaipeeseen, kainaloon ja helmaan

    def _alla(self):
        """Sääret ja jalkaterät ovat paljaat."""
        return {i for i in super()._alla() if self.v[i, 1] > LAHJE + .045}

    def _lyhenna(self, q, y):
        """Lahkeen suu on väljä putki polven alla."""
        super()._lyhenna(q, y)
        v = q["v"]
        x = np.clip((y + .13 - v[:, 1]) / .13, 0, 1)
        q["v"] = v + self._normaalit(q) * [1, 0, 1] * (.002 * x * x * (3 - 2 * x))[:, None]

    def _kaulus(self, q, vara=.0075, nousu=.016):
        """Matala väljä pääntie."""
        super()._kaulus(q, .017, -.014)

    def _resori(self, q, vara=.0075, pituus=.085):
        """Neuleesta paita: hihansuu väljempi, hiha ja helma riippuvat, isot pystylaskokset."""
        super()._resori(q, .020, .05)
        v, ko = q["v"].copy(), self.ko
        vart = np.clip((.235 * ko - np.abs(v[:, 0])) / (.03 * ko), 0, 1) * (v[:, 1] < 1.30 * ko)
        y0, y1 = v[vart > .5, 1].min(), 1.05 * ko
        x = np.clip((y1 - v[:, 1]) / (y1 - y0), 0, 1) * vart
        v[:, 1] -= (y0 - HELMA) * x ** 1.2
        a = np.arctan2(v[:, 0], v[:, 2] - .005)
        kor = np.clip((1.30 * ko - v[:, 1]) / (.45 * ko), 0, 1)                         # laskokset lähtevät hartiakaarrokkeesta ja syvenevät helmaan
        lask = .55 * np.cos(8 * a + .8 + 1.2 * kor) + .3 * np.cos(13 * a + 2.1 - 1.5 * kor) + .3 * np.cos(5 * a - .6)
        r = (.014 * x + .007 * kor + (.004 + .015 * kor) * lask * kor + .005 * x)
        lit = np.clip(np.sin(a) * self.puoli * 1.6 - .3, 0, 1)                           # runkoa vasten paita on litistynyt
        r = (r * (1 - .85 * lit) - .010 * lit * x) * vart
        v[:, 0] += np.sin(a) * r
        v[:, 2] += np.cos(a) * r
        s, et, luu = self._hihalla(v)                              # hiha: väljä putki, joka kapenee ranteeseen
        s = s / ko
        w = np.clip((s - .04) / .08, 0, 1) * np.clip((.50 - s) / .08, 0, 1) * (1 - vart)
        v = luu + (v - luu) * (1 + w * (.010 + .0055 * np.sin(s * 75 + 2.5 * np.sin(v[:, 2] * 40))) / (et + 1e-6))[:, None]
        q["v"] = v


class Seiso(M.Esitys):
    """Tallenteen seisonta ilman moottorin omaa painonvaihtoa: keinunta tulee täältä."""
    def _elava(self, maara=1.0):
        pass


def _vie(e, l, R):
    for q in l:
        if q in e.G:
            e.G[q] = R @ e.G[q]


def asento(h, o, honka, puoli, suunta, siirto):
    """Nojaava asento, kun jalkojen keskikohta on siirto (kehon x, z). Palauttaa (esitys, olkanivelen ero kohteesta)."""
    lah, kau = ("L", "R") if puoli > 0 else ("R", "L")
    a = math.pi - suunta
    e = Seiso(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .06)], o.t, suunta=a, paikka=(0, 0), rauha=.9).suorista(a, 4.0)
    n = e.n
    ete, siv = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    P = e.P()
    kes = (P["foot.L"] + P["foot.R"]) / 2
    e.L = e.L - kes * [1, 0, 1] + np.array([siirto[0], 0, siirto[1]])
    nor = lambda f: np.array([puoli * math.cos(f), 0, -math.sin(f)])                  # kuoren normaali kulmassa f sivulta järvelle päin
    c = keho((honka["x"], honka["y"], 0))
    fo, fk = math.radians(-30), math.radians(4)
    u = -siv if puoli < 0 else siv                                                      # runkoa kohti hänen omassa sivusuunnassaan
    lev = {lah: 1, kau: -1}
    j = h.luut
    nil, jalka = {}, {}
    for p in "LR":                                                                       # jalkaterät litteinä lepoasennosta: kapea seisonta, vapaa jalka vähän edessä
        nil[p] = np.tile(np.array([siirto[0], j[f"foot.{p}"]["paa"][1], siirto[1]]) + u * .058 * lev[p] + ete * (.045 if p == lah else -.01), (n, 1))
        k = j[f"toe2-1.{p}"]["paa"] - j[f"foot.{p}"]["paa"]
        jalka[p] = M.Ry(np.array(a + (.24 if p == "L" else -.24) - math.atan2(k[0], k[2])))
    ke = np.sin(2 * np.pi * (o.t - o.t0) / JAKSO)
    piv = (nil["L"] + nil["R"]) / 2 * [1, 0, 1]
    ak = np.cross(Y, u)
    R = M.kierto_akselista(np.tile(ak, (n, 1)), np.radians(NOJA + KEINU * ke)) @ M.kierto_akselista(np.tile(np.cross(Y, ete), (n, 1)), np.radians(.5 * np.sin(2 * np.pi * (o.t - o.t0) / JAKSO - .9)))
    _vie(e, [l for l in e.G if not l.startswith(("foot", "toe"))], R)
    e.L = piv + np.einsum("nij,nj->ni", R, e.L - piv) - u * .020 - Y * .009              # paino ulommalla jalalla: lonkka ulos, runko matalammalla
    e.kaanna({"root": 1, "pelvis.L": 1, "pelvis.R": 1, "spine05": .8, "spine04": .3}, M.kierto_akselista(np.tile(ak, (n, 1)), np.full(n, np.radians(4.0))))
    P = e.P()
    d = P[f"upperleg01.{kau}"] - nil[kau]                                                # tukijalka lähes suorana
    l = sum(np.linalg.norm(j[f"{x}.{kau}"]["paa"] - j[f"{y}.{kau}"]["paa"]) for x, y in (("lowerleg01", "upperleg01"), ("foot", "lowerleg01"))) * .985
    e.L = e.L + Y * (np.sqrt(np.maximum(l * l - (d[:, [0, 2]] ** 2).sum(1), 1e-6)) - d[:, 1]).min()
    e._hengita(.8)
    olka = c + nor(fo) * (honka["r"] + OLKA)
    ylos = ["spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head", "eye.L", "eye.R"] + [f"{l}.{p}" for p in "LR" for l in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")]

    pk = np.tile(c + nor(fk) * honka["r"] + Y * .735, (n, 1))
    tan = np.cross(nor(fk), Y)
    tan = tan * (1 if tan @ ete > 0 else -1)
    for kerta in range(4):                                                               # vartalo joustaa vyötäröstä niin, että olkapää pysyy kuorella, kun käsi on paikallaan
        G0 = dict(e.G)
        e.ote(lah, "kammen", pk, nor(fk), KASI[0], 1.0, kourat=KASI[2], kallistus=KASI[1], sormet=tuple(Y * .85 + tan * .5), kyynar=-Y * .9 + nor(fo) * .30 - ete * .25, nojaa=True)
        if kerta == 3:
            break
        P = e.P()
        q, s = P[f"upperarm01.{lah}"], P["spine03"]
        d = (olka - q) * [1, 0, 1]
        d = d - d.mean(0)
        e.G = G0
        _vie(e, ylos, M.kierto_akselista(np.cross(np.tile(Y, (n, 1)), d) + 1e-12, np.linalg.norm(d, axis=1) / (q - s)[:, 1]))
    e.rennot(a, w=.985, puolet=kau)
    _vie(e, [f"{l}.{kau}" for l in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")], M.kierto_akselista(np.tile(np.cross(-Y, -u), (n, 1)), np.radians(20.0 - 3.0 * ke)) @ M.kierto_akselista(np.tile(np.cross(-Y, ete), (n, 1)), np.full(n, np.radians(5.0))))
    e.katso(e.P()["head"].mean(0) + ete * 14 - Y * .3, .85)
    e.kaanna({"neck01": .25, "neck02": .5, "neck03": .75, "head": 1.0}, M.kierto_akselista(np.tile(ak, (n, 1)), np.radians(-3.0 + 5.0 * ke)))
    e.katse(e.P()["head"].mean(0) + ete * 14 - Y * .3)
    for p in "LR":
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], nil[p], np.ones(n), e.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
        for l in [l for l in e.G if l.startswith(("foot", "toe")) and l.endswith("." + p)]:
            e.G[l] = np.tile(jalka[p], (n, 1, 1))
    return e, (olka - e.P()[f"upperarm01.{lah}"]).mean(0)[[0, 2]]


def poika(o, honka, puoli=1, suunta=0.0):
    """honka = dict(x, y, z, r); puoli +1 = rungon +x-puolella; suunta (rad) kääntää häntä järveltä oikealle. Palauttaa hahmo.Ihmisen."""
    h = Poika(puoli=puoli)
    s = np.array([honka["x"] + puoli * .6, -honka["y"]])
    for _ in range(3):
        e, d = asento(h, o, honka, puoli, suunta, s)
        s = s + d
    e, d = asento(h, o, honka, puoli, suunta, s)
    e.L[:, 1] += honka["z"]
    h.ohi = d
    h.tuulessa((.4, 1.0), .07)
    h.esita(e, o.ruudut, kourat=(KASI[2], .42) if puoli > 0 else (.42, KASI[2]))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .35})
    return h
