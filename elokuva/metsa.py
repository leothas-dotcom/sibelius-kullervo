"""Lumimetsä, 1:29-3:30 (aalto 2): tykkylumen peittämä kuusimetsä tunturin alla. Origo aukiolla, +y vie ylämäkeen auringon puolelle. Polku on tasaista (z = 0), jotta jalat osuvat maahan."""
import math
import os

import bpy
import numpy as np

import alku as AL
import demo as DE
import digi as DG
import hahmo as H
import hanki as HK
import huuru as HU
import ilma as IL
import jarvi as J
import lauma as LA
import liike as M
import nayttamo as N
import paikat as Q
import ranta as RA
import tunturi as TU
from otos import ISOT, T, irrotus, tahti
from solmut import uusi

S_ = M.pehmea
PUU = J.D / "puut" / os.environ.get("TYKKY", "tykky2.npz")                                      # TYKKY = toinen mallitiedosto koetta varten
KORK = 9.0                                                                            # tykkymallin korkeus, m
AUR = math.radians(-62)                                                              # auringon suunta: +y:stä oikealle


# ---------- maa ----------

class Maa:
    """Yksi korkeusfunktio kaikelle. polut: [(pisteet (n, 2), puolileveys)] tallattua, tasaista polkua; aukiot: [(x, y, säde)]."""
    def __init__(self, polut=(), aukiot=((0, 0, 5.0),), rinne=.06, nousu=0.0, tiet=(), tz=-.42):
        self.polut, self.aukiot, self.rinne, self.z0 = [(np.asarray(p, float), w) for p, w in polut], aukiot, rinne, 0.0
        self.uppo, self.tiet, self.tz = .15, [(np.asarray(p, float), w) for p, w in tiet], tz         # aurattu tie on hangen pintaa alempana, reunoilla vallit
        self.nousu = nousu                                                              # koko rinteen kaltevuus +y-suuntaan

    def etaisyys(self, x, y, vain_tiet=False):
        """Etäisyys lähimmän polun, tien tai aukion reunasta (negatiivinen = sen päällä)."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = np.full(np.broadcast(x, y).shape, 1e9)
        for p, w in self.tiet if vain_tiet else [*self.polut, *self.tiet]:
            for a, b in zip(p[:-1], p[1:]):
                ab = b - a
                u = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1)
                d = np.minimum(d, np.hypot(x - a[0] - u * ab[0], y - a[1] - u * ab[1]) - w)
        for ax, ay, r in () if vain_tiet else self.aukiot:
            d = np.minimum(d, np.hypot(x - ax, y - ay) - r)
        return d

    def __call__(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = self.etaisyys(x, y)
        w = S_(d, -.25, 3.2)
        kumpu = .34 + .42 * RA.kohina(x, y, 6.5, 3, 4) + .10 * RA.kohina(x, y, 1.3, 2, 8)
        iso = S_(d, 4, 70) * (self.rinne * np.maximum(y, -30) * S_(y, -10, 60) + 5.0 * RA.kohina(x, y, 60, 2, 11) + 2.6 + .05 * np.abs(x))
        z = self.nousu * y + .018 * RA.kohina(x, y, .5, 2, 3) + w * np.maximum(kumpu, -.05) + iso
        if self.tiet:
            t = self.etaisyys(x, y, True)
            tie = 1 - S_(t, -.02, .34)
            valli = (.26 + .16 * RA.kohina(x, y, 1.1, 3, 6)) * np.exp(-((t - .52) / .30) ** 2)
            ura = -.022 * np.exp(-((t + 1.05) / .10) ** 2) - .022 * np.exp(-((t + .32) / .10) ** 2)
            pohja = self.tz + self.nousu * y + .010 * RA.kohina(x, y, .7, 3, 9) + ura
            z = (z + self.tz + .42) * (1 - tie) + pohja * tie + valli
        return z

    def tieosuus(self, x, y):
        return 1 - S_(self.etaisyys(x, y, True), -.12, .12) if self.tiet else np.zeros(np.broadcast(x, y).shape)

    def _z(self, x, y):
        return self(x, y)


def m_hanki():
    """Koskematon hanki: pehmeä sinertävä varjo, kiteitä. Säädöt: ei ole. Korkeuskäyriä ei koskaan ole kohtauksessa."""
    m, s, ul = uusi("Hanki maa")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    lumi = s.vari(s.ala(s.kohina(P, .5, 5, .6), .3, .7), (.76, .80, .88), (.88, .90, .93))
    kim = s.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 260}, "Color")
    kide = s.m("MULTIPLY", s.m("GREATER_THAN", s.n("ShaderNodeSeparateColor", {"Color": kim}, "Red"), .985), .35)      # hanki ei kimalla itsestään: vain aavistus kiteitä
    aal = s.kohina(s.v("MULTIPLY", P, (.55, 2.1, 1.0)), 1.6, 5, .55)                         # tuulen matalat aallot
    nor = s.kuoppa(aal, .30, .10)
    nor = s.kuoppa(s.m("ADD", s.kohina(P, 6, 6, .66), s.m("MULTIPLY", s.kohina(P, 42, 5, .7), .45)), .50, .030, nor)
    tie = s.attr("tie", "Fac")                                                              # aurattu tie: tiivis, harmaampi ja kiiltävämpi
    lumi = s.vari(tie, lumi, s.vari(s.ala(s.kohina(P, 1.6, 6, .65), .35, .68), (.40, .45, .54), (.66, .70, .78)))
    lumi = s.vari(s.m("MULTIPLY", s.m("MULTIPLY", s.attr("ura", "Fac"), tie), .80), lumi, (.20, .235, .30))      # pyörän renkaan jälki tiellä (hanki.Puuteri)
    nor = s.v("NORMALIZE", s.v("ADD", nor, s.v("SCALE", s.v("SUBTRACT", kim, (.5, .5, .5)), sk=s.m("MULTIPLY", kide, 1.1))))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": lumi, "Roughness": s.m("SUBTRACT", s.m("SUBTRACT", .62, s.m("MULTIPLY", tie, .20)), s.m("MULTIPLY", kide, .42)), "Specular IOR Level": .45, "Subsurface Weight": .35, "Subsurface Radius": (.05, .08, .13), "Subsurface Scale": .4, "Normal": nor})
    usva(s, ul, b)
    return m


USVA = ((.20, .165, .215), 1 / 250.0)                                                   # pakkasusva: kaukaiset puut häipyvät ruskoon, joten metsällä on syvyys


AURINKO_NYT = [AUR, .09, .55]                                                         # suunta, korkeus ja kajon voima: valaistus asettaa


def usva(s, ul, b):
    ve = s.v("ADD", USVA[0], IL.kajo(s, *AURINKO_NYT[:2], voima=AURINKO_NYT[2])) if AURINKO_NYT[2] else USVA[0]
    J.usvalla(s, ul, b, ve, USVA[1])


NYKY = None                                                                          # otos, jota rakennetaan (valaistus asettaa)


def maa_verkot(maa, x0, x1, y0, y1, tark=.05, jako=3):
    m = m_hanki()
    def ruudukko(nimi, xs, ys, pois=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        n, k = X.shape
        a = np.arange(n * k).reshape(n, k)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        if pois is not None:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            F = F[~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))]
        return Q.verkko(nimi, np.stack([X, Y, maa(X, Y)], -1).reshape(-1, 3), F, m, dict(tie=maa.tieosuus(X, Y).ravel()), silea=True)
    NYKY.hanki = la = HK.Puuteri(NYKY, maa, m, x0, x1, y0, y1, min(tark, .055), jako)
    if os.environ.get("TARKKA") == "1":
        # 4K: harvan ja tiheän hangen limitys jätti niiden väliin mustia rakoja (ohuita "risuja" lumella). Nyt harva hanki alkaa täsmälleen tiheän reunasta ja on reunan lähellä 20 cm:n ruuduissa
        def viivat(a, b, c, d):
            return np.r_[np.arange(a, c - 6.4, .8), np.linspace(c - 6, c, 31)[:-1], np.linspace(c, d, int(round((d - c) / .2)) + 1), np.linspace(d, d + 6, 31)[1:], np.arange(d + 6.8, b, .8)]
        a, b, c, d = la.X[0, 0], la.X[-1, 0], la.Y[0, 0], la.Y[0, -1]
        xs, ys = viivat(-170, 170.1, a, b), viivat(-70, 420.1, c, d)
        la.kehys = xs, ys
        ruudukko("hanki", xs, ys, (a, b, c, d))
        return m
    ruudukko("hanki", np.arange(-170, 170.1, .8), np.arange(-70, 420.1, .8), (x0 + .8, x1 - .8, y0 + .8, y1 - .8))
    return m


# ---------- puut ----------

VYORY = .70                                                                                  # näin monta sekuntia lumen lähtö kulkee latvasta alaoksille


def m_tykky(vyoryy=False):
    """Kuusen lumi. vyoryy: peite katoaa latvasta alaspäin sitä mukaa kuin paakut lähtevät (puun oma hetki attribuutissa tp, korkeus attribuutissa zz)."""
    m, s, ul = uusi("Tykky")
    P = s.n("ShaderNodeTexCoord", ulos="Object")
    # rosoinen, tuulen puhaltama lumi: suuret kokkareet, murtunut kuori ja jyvät; kolot jäävät sinisiksi
    mur = s.halkeama(s.v("ADD", P, s.v("SCALE", s.v("SUBTRACT", s.kohina(P, 6, 3, ulos="Color"), (.5, .5, .5)), sk=.22)), 7.5)
    h1 = s.m("ADD", s.kohina(P, 7, 6, .66), s.m("MULTIPLY", s.ala(mur, 0, .16), .16))
    nor = s.kuoppa(h1, .62, .055)
    nor = s.kuoppa(s.m("ADD", s.kohina(P, 34, 5, .7), s.m("MULTIPLY", s.kohina(P, 130, 3, .7), .55)), .50, .012, nor)
    kolo = s.ala(s.n("ShaderNodeNewGeometry", ulos="Pointiness"), .44, .53)
    v = s.vari(s.m("MULTIPLY", kolo, s.ala(s.kohina(P, 2.4, 5, .65), .25, .6)), (.56, .63, .80), (.90, .91, .94))
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .62, "Specular IOR Level": .4, "Subsurface Weight": .30, "Subsurface Radius": (.05, .07, .12), "Subsurface Scale": .5, "Normal": nor})
    usva(s, ul, b)
    if vyoryy:
        tp = s.attr("tp", "Fac")
        tp.node.attribute_type = "INSTANCER"
        osa = s.m("DIVIDE", s.m("SUBTRACT", s.arvo("aika", -1e6), tp), VYORY)                  # 0..1: kuinka pitkällä vyöry on tässä puussa
        raja = s.m("SUBTRACT", 1.04, s.m("MULTIPLY", s.m("MINIMUM", s.m("MAXIMUM", osa, 0), 1.2), 1.12))
        ylla = s.m("GREATER_THAN", s.m("ADD", s.attr("zz", "Fac"), s.m("MULTIPLY", s.m("SUBTRACT", s.kohina(P, 2.6, 5, .7), .5), .22)), raja)
        ylla = s.m("MULTIPLY", ylla, s.m("GREATER_THAN", osa, 0))
        vanha = ul.inputs[0].links[0].from_socket
        s.t.links.new(s.n("ShaderNodeMixShader", {0: ylla, 1: vanha, 2: s.n("ShaderNodeBsdfTransparent")}).outputs[0], ul.inputs[0])
    return m


def m_havu(kesa=False):
    """Havut: tumma, kylmä vihreä, kärjissä kuuraa. Puuosa ruskea. kesa: ei kuuraa, uudet vaaleat vuosikasvut."""
    m, s, ul = uusi("Havu")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    vih = s.vari(s.ala(s.kohina(P, 3.0, 4, .6), .3, .7), *(((.016, .046, .012), (.052, .105, .022)) if kesa else ((.012, .030, .020), (.034, .058, .034))))
    kuura = s.m("MULTIPLY", s.ala(s.kohina(P, 9.0, 4, .7), .46, .66), .30 if kesa else .55)
    puu = (.060, .042, .032)
    if os.environ.get("TARKKA") == "1":                                                      # 4K: rungossa näkyy kaarnan pystyjuova, ei tasainen ruskea putki
        ka = s.kohina(s.v("MULTIPLY", P, (17, 17, 3.2)), 1.0, 5, .66)
        puu = s.vari(s.ala(ka, .36, .64), (.024, .017, .014), (.098, .072, .056))
    v = s.vari(s.attr("puu", "Fac"), s.vari(kuura, vih, (.115, .190, .034) if kesa else (.62, .68, .74)), puu)
    v = v if kesa else s.vari(s.m("MULTIPLY", s.attr("puu", "Fac"), -1, raja=True), v, (.80, .84, .90))      # puu < 0: oksalle jäänyt lumi
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .62, "Specular IOR Level": .30})
    mx = s.n("ShaderNodeMixShader", {0: .22, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.10, .16, .07)})})
    usva(s, ul, mx)
    return m


def kuuset(maa, alue=(-75, 75, -45, 170), tiheys=.052, siemen=4, vapaa=2.1, kiellot=(), linjat=(), lisat=()):
    """Puiden paikat: (x, y, z, korkeus). vapaa: matka polun reunasta. kiellot: [(x, y, säde)], esim. kameran paikka."""
    r = np.random.default_rng(siemen)
    n = int((alue[1] - alue[0]) * (alue[3] - alue[2]) * tiheys)
    x, y = r.uniform(alue[0], alue[1], n), r.uniform(alue[2], alue[3], n)
    k = np.clip(r.normal(8.2, 2.3, n), 2.6, 13.5)
    d = maa.etaisyys(x, y)
    ok = (d > vapaa) & (RA.kohina(x, y, 13, 2, 40) > -.42)                             # paikoin pieniä aukkoja
    for ax, ay, ar in kiellot:
        ok &= np.hypot(x - ax, y - ay) > ar
    for (ax, ay), (bx, by), w in linjat:                                                  # näköyhteys kamerasta kohteeseen
        u = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        ok &= np.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)) > w
    for ax, ay, ak in lisat:
        ok &= np.hypot(x - ax, y - ay) > .2 * (k + ak)
    x, y, k = x[ok], y[ok], k[ok]
    pit, ruutu = [], {}
    for i in np.argsort(-k):                                                             # isot ensin, pienet väleihin
        c = (int(x[i] // 3), int(y[i] // 3))
        lah = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in ruutu.get((c[0] + a, c[1] + b), ())]
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > (.17 * (k[i] + k[j])) ** 2 for j in lah):
            pit.append(i)
            ruutu.setdefault(c, []).append(i)
    x, y, k = x[pit], y[pit], k[pit]
    if len(lisat):
        x, y, k = (np.r_[q, [a[c] for a in lisat]] for c, q in enumerate((x, y, k)))
    return np.column_stack([x, y, maa(x, y) - .12, k])


def _neulasiksi(H, K, siemen, m=5):
    """4K (TARKKA=1): havutupsu on kahden sentin levyinen viuhkakolmio, joka näyttäisi lehdeltä. Se jaetaan viideksi ohueksi neulaseksi; peitto ja väri pysyvät samoina. H (n, 3, 3), K (3n) = 1 puuta, 0 havua, alle 0 lunta."""
    r, kt = np.random.default_rng(siemen), K.reshape(-1, 3)[:, 0]
    ha = kt < .5
    a, b, c = H[ha, 0], H[ha, 1], H[ha, 2]
    u = ((np.arange(m) + .5) / m - .5)[None, :, None]
    kes, lev = ((a + b) / 2)[:, None], (b - a)[:, None]
    kanta = kes + lev * u
    karki = c[:, None] + lev * u * 2.6 + (c[:, None] - kes) * r.uniform(-.28, .08, (len(a), m, 1))
    N_ = np.stack([kanta - lev * .11, kanta + lev * .11, karki], 2).reshape(-1, 3, 3)
    return np.concatenate([H[~ha], N_]).astype(np.float32), np.concatenate([np.repeat(kt[~ha], 3), np.repeat(kt[ha], 3 * m)]).astype(np.float32)


def _rungotta(me):
    """Poistaa puumallista rungon pinnat (aineen nimessä "trunk"); oksat ja neulaset jäävät."""
    import bmesh
    k = {i for i, a in enumerate(me.materials) if "trunk" in a.name}
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in k], context="FACES")
    b.to_mesh(me)
    b.free()


class Metsa:
    """Kuuset lumineen. pudotus(i) = hetki, jolloin puu i pudottaa lumensa (inf = ei koskaan). Ennen: valkoinen tykkykuusi. Jälkeen: tumma kuusi, ja lumi on putoavina paakkuina ja pölynä."""
    def __init__(self, o, maa, P, pudotus=None, lahella=34.0, kamera=(0, 0), poly_n=9000, siemen=2, tuuli=(.35, .15), kesto=6.0, tiheys=1.15, vokseli=.22, kesa=False):
        self.kesto, self.tiheys, self.vokseli = kesto, tiheys, vokseli
        self.o, self.maa, self.P = o, maa, P
        z = np.load(PUU)
        self.z = {k: z[k] for k in z.files}
        n = len(P)
        r = np.random.default_rng(siemen)
        self.kierto, self.laji = r.uniform(0, 6.28, n), r.integers(0, 6, n)
        self.tp = np.full(n, np.inf) if pudotus is None else np.asarray(pudotus, float)
        ko = P[:, 3] / KORK
        vy = bool((np.isfinite(self.tp) & (self.tp > o.t0 - 2)).any())
        self.ml, self.mv = m_tykky(), m_tykky(True) if vy else None
        self.mh = m_havu(kesa)
        self.lumet = []
        for k in range(6):
            j = np.flatnonzero(self.laji == k)
            ob = Q.verkko(f"tykky{k}", self.z[f"V{k}"], self.z[f"F{k}"], self.mv or self.ml, dict(zz=np.clip(self.z[f"V{k}"][:, 2] / KORK, 0, 1)), silea=True)
            g = RA.instanssit(f"Tykyt{k}", P[j, :3], np.where(self.tp[j] <= o.t0, 0, ko[j]), self.kierto[j], [ob])
            at = g.data.attributes.new("tp", "FLOAT", "POINT")
            at.data.foreach_set("value", np.clip(self.tp[j], -1e5, 1e5).astype(np.float32))
            self.lumet.append((g, j, ko[j]))
            H, K_ = self.z[f"H{k}"], self.z[f"K{k}"]                                           # oksat ja havut: samat ennen iskua ja sen jälkeen
            if os.environ.get("TARKKA") == "1":
                H, K_ = _neulasiksi(H, K_, 40 + k)
            hv = Q.verkko(f"havut{k}", H.reshape(-1, 3), np.arange(len(H) * 3).reshape(-1, 3), self.mh, dict(puu=K_))
            RA.instanssit(f"Havut{k}", P[j, :3], ko[j], self.kierto[j], [hv])
        obs = RA._puumallit("fir_tree_01", r"^fir_tree_01_[a-z]_LOD1$", lumi=not kesa)
        for q in obs:
            V = np.empty(len(q.data.vertices) * 3, np.float32)
            q.data.vertices.foreach_get("co", V)
            V = V.reshape(-1, 3)
            h = V[:, 2].max()
            ke = V[(V[:, 2] > .02 * h) & (V[:, 2] < .10 * h)][:, :2].mean(0)                # runko keskelle, latva suoraan sen yläpuolelle
            la = V[V[:, 2] > .93 * h][:, :2].mean(0)
            V[:, :2] -= ke + (la - ke) * (V[:, 2:] / h)
            w = np.percentile(np.hypot(V[:, 0], V[:, 1]), 97)
            print("kuusi", q.name, "keski", ke.round(2), "latva", la.round(2), "leveys", (w / h).round(3))
            V *= np.array([1.30 / KORK / (w / h), 1.30 / KORK / (w / h), .975]) / h          # havujen kärjet pistävät lumityynyjen välistä
            q.data.vertices.foreach_set("co", V.ravel())
            if os.environ.get("TARKKA") == "1":                                              # 4K: mallin oma runko on kymmenen senttiä sivussa havujen rungosta, joten puulla oli kaksi runkoa vierekkäin ja toinen näkyi mustana raitana
                _rungotta(q.data)
            q.data.update()
        RA.instanssit("Puut paljaat", P[:, :3], P[:, 3], self.kierto, obs, .0)
        self.pa = None
        if np.isfinite(self.tp).any():
            self._pudotus(np.asarray(kamera, float), lahella, poly_n, r, np.asarray(tuuli, float))
        o.joka(self.paivita)

    def _pudotus(self, kam, lahella, poly_n, r, tuuli):
        """Paakut ja pöly valmiiksi: jokaisella oma lähtöpaikka, hetki ja vauhti."""
        P, z = self.P, self.z
        d = np.hypot(P[:, 0] - kam[0], P[:, 1] - kam[1])
        j = np.flatnonzero(np.isfinite(self.tp) & (d < lahella) & (self.tp > self.o.t0 - 8))
        A, B, C, D, E, G = [], [], [], [], [], []
        for i in j:
            k, s, a = self.laji[i], P[i, 3] / KORK, self.kierto[i]
            c, si = math.cos(a), math.sin(a)
            q = z[f"P{k}"] * s
            q = np.column_stack([q[:, 0] * c - q[:, 1] * si, q[:, 0] * si + q[:, 1] * c, q[:, 2]]) + P[i, :3]
            sk = z[f"S{k}"] * s
            kp = 5 if d[i] < 20 else 3 if d[i] < 32 else 1                                    # lähellä jokainen paakku hajoaa moneksi: murenee eikä kupli
            q = np.repeat(q, kp, 0) + r.normal(0, .55, (len(q) * kp, 3)) * np.repeat(sk, kp, 0) * (kp > 1)
            sk = np.repeat(sk, kp, 0) * (r.lognormal(-1.05, .42, (len(q), 1)).clip(.12, .75) if kp > 1 else 1)      # murut ja lohkareet sekaisin, ei tasakokoisia palloja
           
            zz = np.repeat(z[f"P{k}"][:, 2], kp)
            ulos = q[:, :2] - P[i, :2]
            m = len(q)
            t0 = self.tp[i] + VYORY * np.clip((1.02 - zz / KORK) / 1.12, 0, 1) + r.normal(0, .035, m)      # latva lähtee ensin ja vie alemmat mennessään: paakku syntyy siihen, mistä peite juuri katosi
            A.append(q); B.append(sk); C.append(t0)
            D.append(np.column_stack([ulos * r.uniform(.6, 1.6, (m, 1)) + r.normal(0, .35, (m, 2)), r.uniform(-1.2, .2, m)]))
            E.append(np.full(m, float(P[i, 2]))); G.append(t0 - .02)
        if not A:
            return
        self.pa, self.ps, self.pt, self.pv, self.pz = (np.concatenate(x) for x in (A, B, C, D, E))
        m, self.ph = len(self.pa), np.concatenate(G)
        self.pf = r.uniform(0, 6.28, (m, 3))
        # paakku: rosoinen lumipallo
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
        b = bpy.context.object
        V = np.array([v.co for v in b.data.vertices])
        F = np.array([list(p.vertices) for p in b.data.polygons])
        bpy.data.objects.remove(b)
        V = V * (.85 + .85 * RA.kohina(V[:, 0] * 2.6 + 9, V[:, 1] * 2.6 + V[:, 2] * 3.7, 1.0, 4, 5))[:, None]
        ob = Q.verkko("paakku", V, F, self.ml, silea=True)
        self.pg = RA.instanssit("Paakut", self.pa, np.zeros(m), self.pf[:, 2], [ob])
        # pöly: hieno lumi, joka irtoaa paakuista ja jää leijumaan
        w = np.minimum(1.0, (12.0 / np.maximum(d[j], 6)) ** 1.0)
        ln = np.repeat(np.arange(len(j)), (poly_n * w).astype(int))
        n = len(ln)
        ka = np.concatenate([[0], np.cumsum([len(x) for x in A])])
        i = (ka[ln] + r.random(n) * (ka[ln + 1] - ka[ln])).astype(int)
        self.qa = self.pa[i] + r.normal(0, 1, (n, 3)) * np.maximum(self.ps[i], .12)
        self.qt = self.pt[i] + r.exponential(.16, n)
        self.qv = self.pv[i] * .8 + r.normal(0, .55, (n, 3)) + [0, 0, -1.4]
        self.qs = r.uniform(.25, 1.25, n) ** 1.5                                          # vajoamisnopeus m/s
        self.qf = r.uniform(0, 6.28, (n, 3))
        self.qk = .0052 * r.lognormal(0, .5, n) * np.clip(d[j][ln] / 12, .8, 2.2)
        self.qz = self.pz[i]
        self.tu = tuuli
        import pinta as PP
        mm, s, ul = uusi("Lumipoly")
        e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfDiffuse", {"Color": (.90, .91, .94)}), 1: s.n("ShaderNodeEmission", {"Color": (.60, .62, .85), "Strength": .05})})
        s.t.links.new(s.n("ShaderNodeMixShader", {0: .55, 1: e, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": (.92, .92, .94)})}).outputs[0], ul.inputs[0])
        me = bpy.data.meshes.new("poly")
        me.vertices.add(n)
        me.attributes.new("koko", "FLOAT", "POINT")
        self.po = bpy.data.objects.new("poly", me)
        bpy.context.scene.collection.objects.link(self.po)
        PP.pallot(self.po, mm)
        self.po.visible_diffuse = False
        # pilvi: sama lumi hienompana, aitona tilavuutena
        ns = np.maximum(26, (240 * w).astype(int))
        ln = np.repeat(np.arange(len(j)), ns)
        i = (ka[ln] + r.random(len(ln)) * (ka[ln + 1] - ka[ln])).astype(int)
        n2 = len(ln)
        self.pilvi = Pilvet(self.o, np.column_stack([self.pt[i] + r.uniform(-.02, .40, n2), self.pa[i], self.pv[i] * .7 + r.normal(0, .28, (n2, 3)) + [0, 0, -2.2], r.uniform(.26, .60, n2), r.uniform(.5, 1.3, n2) * self.kesto]),
                            pohja=self.pz[i], vajoaa=r.uniform(.10, .75, n2), tuuli=self.tu, tiheys=self.tiheys, vokseli=self.vokseli)
        print("paakkuja", m, "pölyhiukkasia", n, "pilven pisteitä", n2)

    def paivita(self, t, i):
        if self.pa is None and not np.isfinite(self.tp).any():
            return
        for g, j, ko in self.lumet:
            g.data.attributes["koko"].data.foreach_set("value", np.where(self.tp[j] + VYORY * 1.1 <= t, 0, ko).astype(np.float32))
            g.data.update(); g.update_tag()
        if self.mv:
            self.mv.node_tree.nodes["aika"].outputs[0].default_value = t
        if self.pa is None:
            return
        a = np.maximum(t - self.pt, 0)
        vt = 7.5                                                                         # ilmanvastus: rajanopeus
        z = -vt * vt / 9.81 * np.log(np.cosh(np.minimum(9.81 * a / vt, 50)))
        p = self.pa + np.column_stack([self.pv[:, :2] * ((1 - np.exp(-1.3 * a)) / 1.3)[:, None], z + self.pv[:, 2] * (1 - np.exp(-2 * a)) / 2])
        el = np.clip(a / .95, 0, 1)                                                       # paakku murenee pudotessaan
        k = self.ps.mean(1) * (1.0 - .72 * el ** .6) * (p[:, 2] > self.pz - .1)
        k = np.where(t < self.ph, 0, k)
        me = self.pg.data
        me.vertices.foreach_set("co", p.astype(np.float32).ravel())
        me.attributes["koko"].data.foreach_set("value", k.astype(np.float32))
        for nimi, s in (("kax", 0), ("kay", 1)):
            me.attributes[nimi].data.foreach_set("value", (self.pf[:, s] + a * (2 + self.pf[:, s])).astype(np.float32))
        me.update(); self.pg.update_tag()
        a = np.maximum(t - self.qt, 0)
        c = 2.4
        q = self.qa + self.qv * ((1 - np.exp(-c * a)) / c)[:, None]
        q[:, 2] -= self.qs * np.maximum(a - .25, 0)
        q[:, :2] += self.tu * (a * S_(a, .3, 2.5))[:, None]
        w = .34 * np.minimum(a, 3.0) ** .8
        q += w[:, None] * np.stack([np.sin(a * 1.3 + self.qf[:, 0] + q[:, 2] * .9) + .5 * np.sin(q[:, 1] * 2.1 + a), np.sin(a * 1.1 + self.qf[:, 1] + q[:, 2] * .7) + .5 * np.sin(q[:, 0] * 1.9 - a), .55 * np.sin(a * .9 + self.qf[:, 2])], 1)
        kk = self.qk * (t >= self.qt) * (q[:, 2] > self.qz + .02)
        me = self.po.data
        me.vertices.foreach_set("co", q.astype(np.float32).ravel())
        me.attributes["koko"].data.foreach_set("value", kk.astype(np.float32))
        me.update(); self.po.update_tag()


PILVEN_VARI = (.46, .44, .72)
PILVEN_VALO = .085                                                                    # taivaan hajavalo pilven sisällä; yöllä paljon pienempi


def _pilvi(n, vokseli=.22):
    """Lumipilvi: pisteistä tehty tilavuus, jonka läpi aurinko paistaa. Attribuutti sade = pisteen säde."""
    m, s, ul = uusi("Lumipilvi")
    P = s.n("ShaderNodeNewGeometry", ulos="Position")
    k = s.m("MULTIPLY", s.ala(s.kohina(P, .95 * (.22 / vokseli) ** .85, 6, .66), .36, .62), s.ala(s.kohina(P, 3.1 * (.22 / vokseli) ** .7, 5, .68), .40, .60))                    # pienessä pöllähdyksessä myös kuvio on pieni
    d = s.m("MULTIPLY", s.m("MULTIPLY", s.attr("density", "Fac"), k), s.arvo("tiheys", 1.0))
    s.t.links.new(s.n("ShaderNodeVolumePrincipled", {"Color": (.94, .95, .98), "Density": d, "Anisotropy": .45, "Emission Color": (*PILVEN_VARI, 1), "Emission Strength": s.m("MULTIPLY", d, PILVEN_VALO)}).outputs[0], ul.inputs["Volume"])
    me = bpy.data.meshes.new("pilvi")
    me.vertices.add(n)
    me.attributes.new("sade", "FLOAT", "POINT")
    ob = bpy.data.objects.new("pilvi", me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new("Pilvi", "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L = ng.nodes, ng.links
    i, u, mp, na, pv, sm = (N_.new(q) for q in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodeInputNamedAttribute", "GeometryNodePointsToVolume", "GeometryNodeSetMaterial"))
    na.data_type = "FLOAT"; na.inputs[0].default_value = "sade"
    try:
        pv.resolution_mode = "VOXEL_SIZE"
    except Exception:
        pv.inputs["Resolution Mode"].default_value = "Size"
    pv.inputs["Voxel Size"].default_value, pv.inputs["Density"].default_value = vokseli, 1.0
    sm.inputs["Material"].default_value = m
    L.new(i.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], pv.inputs["Points"]); L.new(na.outputs[0], pv.inputs["Radius"])
    L.new(pv.outputs[0], sm.inputs[0]); L.new(sm.outputs[0], u.inputs[0])
    ob.modifiers.new("Pilvi", "NODES").node_group = ng
    return ob, m


class Pilvet:
    """Lumipöly aitona tilavuutena. rivit: [t0, x, y, z, vx, vy, vz, säde, elo]. aika(t): oma kello (fermaatissa aika seisoo)."""
    def __init__(self, o, rivit, pohja=None, vajoaa=.15, tuuli=(.3, .1), tiheys=1.0, vokseli=.20, pyorre=.5, aika=None, siemen=6):
        self.R = np.asarray(rivit, float).reshape(-1, 9)
        n = len(self.R)
        self.f = np.random.default_rng(siemen).uniform(0, 6.28, (n, 3))
        self.pohja, self.vaj, self.tu, self.py, self.aika = pohja, vajoaa, np.asarray(tuuli, float), pyorre, aika or (lambda t: t)
        self.ob, m = _pilvi(n, vokseli)
        DE._saada(m, "tiheys", tiheys)
        o.joka(self.paivita)

    def paivita(self, t, i):
        R, t = self.R, self.aika(t)
        a = np.maximum(t - R[:, 0], 0)
        el = np.clip(a / R[:, 8], 0, 1)
        q = R[:, 1:4] + R[:, 4:7] * ((1 - np.exp(-1.6 * a)) / 1.6)[:, None]
        q[:, 2] -= self.vaj * np.maximum(a - .4, 0)
        q[:, :2] += self.tu * (a * S_(a, .2, 2.0))[:, None]
        q += (self.py * np.minimum(a, 4) ** .8)[:, None] * np.sin(self.f + a[:, None] * [.7, .8, .6])
        if self.pohja is not None:
            q[:, 2] = np.maximum(q[:, 2], self.pohja + .30)
        sa = R[:, 7] * (.42 + .95 * (1 - np.exp(-a / .8))) * np.sqrt(1 - el) * (t >= R[:, 0]) * (el < 1)
        me = self.ob.data
        me.vertices.foreach_set("co", q.astype(np.float32).ravel())
        me.attributes["sade"].data.foreach_set("value", sa.astype(np.float32))
        me.update(); self.ob.update_tag()
        self.ob.hide_render = not (sa > .02).any()


class Kiteet:
    """Lumi ja jääkiteet ilmassa. valke(t) 0..1 = kuinka paljon ne kimaltavat (triangeli, näppäykset); aika(t) = oma kello, fermaatissa se seisoo. maara(t) 0..1 = kuinka suuri osa kiteistä on ilmassa."""
    def __init__(self, o, keski, ala, n=2500, koko=.0022, putoa=.35, tuuli=(.15, .05), valke=lambda t: 0.0, aika=None, vari=(1.0, .80, .52), siemen=5, varina=.0, teho=7.0, maara=None):
        import pinta as PP
        r = np.random.default_rng(siemen)
        self.o, self.keski, self.ala, self.v, self.valke, self.aika = o, keski, np.asarray(ala, float), np.array([tuuli[0], tuuli[1], -putoa]), valke, aika or (lambda t: t)
        self.p0, self.f = r.uniform(-1, 1, (n, 3)) * self.ala, r.uniform(0, 6.28, (n, 3))
        self.k, self.nop, self.varina = koko * r.lognormal(0, .45, n), r.uniform(.7, 1.4, n), varina
        self.maara, self.arpa = maara, r.random(n)
        self.obs = []
        for nimi, em in (("Hiutale", .10), ("Valke", teho)):
            m, s, ul = uusi(nimi)
            e = s.n("ShaderNodeEmission", {"Color": (.72, .76, 1.0) if nimi == "Hiutale" else vari, "Strength": em})
            ad = s.n("ShaderNodeAddShader", {0: e, 1: s.n("ShaderNodeBsdfDiffuse", {"Color": (.9, .92, .96)})})
            if os.environ.get("TARKKA") == "1":                                                        # 4K: hiutale on usean pisteen kokoinen, ja kova reuna tekisi siitä kiekon
                ad = s.n("ShaderNodeMixShader", {0: s.m("POWER", s.m("SUBTRACT", 1, s.n("ShaderNodeLayerWeight", {"Blend": .5}, "Facing"), raja=True), 1.6), 1: s.n("ShaderNodeBsdfTransparent"), 2: ad})
            s.t.links.new(ad.outputs[0], ul.inputs[0])
            me = bpy.data.meshes.new(nimi)
            me.vertices.add(n)
            me.attributes.new("koko", "FLOAT", "POINT")
            ob = bpy.data.objects.new(nimi, me)
            o.s.collection.objects.link(ob)
            PP.pallot(ob, m)
            ob.visible_diffuse = ob.visible_shadow = False
            self.obs.append(ob)
        o.joka(self.paivita)

    def paivita(self, t, i):
        u = self.aika(t)
        a = u - self.o.t0
        q = self.p0 + self.v * (a * self.nop)[:, None] + (.12 + self.varina) * np.sin(u * 1.1 * (1 + 3 * self.varina) + self.f)
        q = (q + self.ala) % (2 * self.ala) - self.ala + np.asarray(self.keski(t, i) if callable(self.keski) else self.keski, float)
        d = np.linalg.norm(q - np.asarray(self.o.kam.location), axis=1) if getattr(self.o, "kam", None) else np.full(len(q), 8.0)
        k = np.clip(self.k, d * .00028, d * .0024) * S_(d, .5, 1.5)                               # yläraja: iso hiutale lähellä kameraa näyttäisi lentävältä pallolta
        if self.maara:
            k = k * np.clip((float(self.maara(t)) - self.arpa) * 12 + .5, 0, 1)
        w = float(self.valke(t))
        val = np.maximum(0, np.sin(u * 5.0 * self.nop + self.f[:, 0] * 7)) ** 14 * w                 # kukin kide välähtää omalla hetkellään, kun se kääntyy valoon
        for ob, kk in zip(self.obs, (k, k * 1.1 * (val > .05) * np.sqrt(val) * S_(d, 1.6, 3.6))):
            ob.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
            ob.data.attributes["koko"].data.foreach_set("value", kk.astype(np.float32))
            ob.data.update(); ob.update_tag()


# ---------- valo ----------

def valaistus(o, korkeus=8.5, aurinko=7.0, vari=(1.0, .50, .22), teho=3.0, koitto=((1.0, .42, .22), 1.35), valotus=.55, tahdet=.10, kulma=None, ilma=.0024, taivas=.17, taivasnimi="ilta"):
    """Kaamoksen reuna: aurinko juuri horisontin yllä puiden takana, varjot sinisiä."""
    global NYKY
    global PILVEN_VALO, PILVEN_VARI
    NYKY, o.valotus, PILVEN_VALO, PILVEN_VARI = o, valotus, .085, (.46, .44, .72)
    k = AUR if kulma is None else kulma
    if os.environ.get("VANHA"):
        J.taivas(koitto=koitto, teho=teho, tahdet=tahdet, yo=(.026, .036, .085))
    else:
        IL.taivaskuva(taivasnimi, k, taivas, (1.0, .97, .96) if taivasnimi == "ilta" else (1.08, 1.0, .92))
        AURINKO_NYT[:] = [k, math.radians(korkeus), .55 if ilma else 0.0]
        aurinko, valotus = aurinko * 1.9, valotus + .10
    a = N.valo(o.s, (0, 0, 50), (0, 0, 0), 1, 1, vari, "Aurinko")
    a.data.type, a.data.angle, a.data.energy = "SUN", math.radians(2.2), aurinko
    a.rotation_euler = (math.radians(-90 + korkeus), 0, k)
    return a


KIILA = .055                                                                         # valokiilan tiheys


def kulta(o, kohde, hetki, teho=16000, sade=2.6, vaim=9.0, nousu=.35, nimi="Kulta"):
    """Torven sävel: matala kultainen valo osuu yhteen paikkaan metsässä ja jää siihen hehkumaan."""
    k = np.asarray(kohde, float)
    su = np.array([-math.sin(AUR), math.cos(AUR), 0.0])
    p = k + su * 9.5 + [0, 0, 9.5]
    d = bpy.data.lights.new(nimi, "SPOT")
    d.color, d.spot_blend, d.shadow_soft_size = (1.0, .56, .20), .9, .5
    d.spot_size = 2 * math.atan(sade / 13.4)
    ob = bpy.data.objects.new(nimi, d)
    o.s.collection.objects.link(ob)
    ob.location = p
    N.kohti(ob, k)
    voima = lambda t: S_(t, hetki - .04, hetki + nousu) * (.45 + .55 * math.exp(-max(t - hetki - nousu, 0) / vaim))
    # valokiila: ohut usva keilan sisällä, näkyy vain torven sävelen ajan
    m, s, ul = uusi(nimi + " kiila")
    Pn = s.n("ShaderNodeTexCoord", ulos="Object")
    r_ = s.v("LENGTH", s.v("MULTIPLY", Pn, (1, 1, 0)))
    z_ = s.n("ShaderNodeSeparateXYZ", {"Vector": Pn}, "Z")
    re = s.m("SUBTRACT", 1, s.ala(s.m("DIVIDE", r_, s.m("MAXIMUM", s.m("MULTIPLY", z_, -1), .02)), .35, 1.0))
    tih = s.m("MULTIPLY", s.m("MULTIPLY", re, s.m("ADD", .55, s.m("MULTIPLY", s.kohina(s.n("ShaderNodeNewGeometry", ulos="Position"), .55, 4, .6), .9))), s.arvo("kiila", 0))
    s.t.links.new(s.n("ShaderNodeVolumeScatter", {"Color": (1, .95, .88), "Density": tih, "Anisotropy": .35}).outputs[0], ul.inputs["Volume"])
    L_ = float(np.linalg.norm(p - k)) * 1.04
    kul = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    V = np.vstack([[0, 0, 0], np.column_stack([np.cos(kul), np.sin(kul), np.full(24, -1.0)])])
    F = [(0, 1 + i, 1 + (i + 1) % 24, 0) for i in range(24)] + [(25, 1 + (i + 1) % 24, 1 + i, 25) for i in range(24)]
    V = np.vstack([V, [0, 0, -1.0]])
    ke = Q.verkko(nimi + " kiila", V, [f[:3] for f in F], m)
    ke.location, ke.rotation_euler = ob.location, ob.rotation_euler
    ke.scale = (sade * 1.02, sade * 1.02, L_)
    ke.visible_shadow = False
    o.joka(lambda t, i: (setattr(d, "energy", teho * voima(t)), DE._saada(m, "kiila", KIILA * voima(t)), setattr(ke, "hide_render", voima(t) < .01)))
    return ob


def valaise(o, h, takaa=260, edesta=30, muut=()):
    TU.valot(o, h, takaa, edesta, muut)


def pyora_lumessa(o, maa, x, y, kulma, painuu=.004, tulo=None):
    """Hänen pyöränsä seisontatuella maan pinnalla (pyora.Pyora.seisova). painuu = kuinka syvällä lumessa se on. tulo = pisteet (x, y), joiden kautta se työnnettiin paikalleen: renkaiden ura jää hankeen."""
    import pyora as PY
    p = PY.Pyora.seisova(o, x, y, kulma, maa, painuu)
    if tulo is not None:
        e = p.asento
        jl = HK.pyoran_jaljet(e.X, e.B, e.ohjaus)
        o.hanki.jalki(HK.tulojalki(o.hanki.maa, tulo, jl))
        ta = e.X[0] + e.B[0] @ np.array([.187, .187 * math.tan(-p.NOJA), -.075])
        o.hanki.jalki([(ta[0], -ta[2], ta[1] + .003, .065, .055, kulma + math.pi / 2)])                 # seisontatuen painama kuoppa
        o.hanki.lisaa(jl)
    return p


def _tukka(o, h):
    """Sama tuuli, joka nostaa lumen, tarttuu tukkaan: metsässä vain henkäys, huipulla koko voima, laukan auringossa se tyyntyy."""
    if not getattr(h, "tuuli", None):
        h.tuulessa((-.92, -.38), lambda s: np.array([.05 + 1.35 * myrsky(o.t0 + q) * (1 - .85 * float(S_(o.t0 + q, T("laukka"), T("laukka") + 3))) for q in np.atleast_1d(s)]))


def seisoo(o, h, maa, suunta, paikka=(0, 0), a=.8, nop=.4, rauha=.5, syv=None):
    """Hän seisoo hangessa: jalat ovat painuneet lumeen. Jäällä ja tiellä ei painuta."""
    syv = (.20 if getattr(maa, "uppo", 0) else 0.0) if syv is None else syv
    e = TU.maahan(M.Esitys(h.luut, "77_02", [(o.t0, a), (o.t1, a + (o.t1 - o.t0) * nop)], o.t, suunta=suunta, paikka=(paikka[0], -paikka[1]), rauha=rauha), maa, vara=syv)
    e.kadet_irti()                                                                        # kädet roikkuvat niin kuin tallenteen ihmisellä; laskettu asento (rennot) näytti gorillalta (Niko 27.12.2026)
    _tukka(o, h)
    if getattr(o, "hanki", None) and syv > .05:
        o.hanki.lisaa(HK.kengat(h, e, len(o.t)))
    return e


def kahlaa(o, h, maa, askeleet, suunta, paikka, syv=.25, takana=True, poyhy=1.0, **k):
    """Raskas kävely umpihangessa: jäljet jäävät, lumi pöllähtää joka askelella."""
    e = HK.kahlaa(o, h, maa, askeleet, suunta, paikka, syv=syv, **k)
    _tukka(o, h)
    if takana:
        o.hanki.jalki(HK.polku_takana(e, suunta, syv, maa=maa))
    o.hanki.lisaa(HK.kengat(h, e, len(o.t)))
    if poyhy:
        HK.poyhy(o, e, askeleet, maa, poyhy)
    return e


def paa_painuksissa(e, h, liike):
    """Suru: niska ja pää suoraan tallenteesta ilman ryhdin korjausta, vartalo pysyy ryhdikkäänä. Ryhti nosti pään pystyyn, ja alas suunnattu katse jäi tuijottamaan (m19, m19b; Niko oli hyväksynyt painuneen pään versiossa 5)."""
    for l, a in M.K.nollakohta(liike, h.luut).items():
        if l.startswith(("neck", "head")):
            e.G[l] = e.G[l] @ M.K._rx(-a)
    return e


def valotie(x, y, w=2.6, L=48, kulma=None):
    """Puuton linja auringon suuntaan: aurinko osuu tähän kohtaan ja varjot näkyvät."""
    k = AUR if kulma is None else kulma
    return ((x, y), (x - L * math.sin(k), y + L * math.cos(k)), w)


# ---------- otokset ----------

SUORA = [(np.array([[0.0, -40.0], [0.0, 70.0]]), 1.0)]
POIKKI = [(np.array([[-9.0, 0.0], [9.0, 0.0]]), 1.3)]


AUKIO = 15.0                                                                                # näin kauas aukiosta isku yltää: nämä puut paljastuvat kerran, kauempana metsä on yhä valkoinen


def aukiolla(P, keskus=(0, 0), sade=AUKIO):
    return np.hypot(P[:, 0] - keskus[0], P[:, 1] - keskus[1]) < sade


def aukion_metsa(o, maa, P, keskus=(0, 0), sade=AUKIO):
    """Metsä iskun jälkeen: aukion puut paljaina, kauempana ehjät. Lumi ei palaa yhteenkään puuhun."""
    return Metsa(o, maa, P, np.where(aukiolla(P, keskus, sade), -np.inf, np.inf))


def ei_pudotusta(o, maa, P, paljaana=False, kesa=False):
    return Metsa(o, maa, P, np.full(len(P), -np.inf if paljaana or kesa else np.inf), kesa=kesa)


def m01(o):
    """Generaalipaussi: orkesteri irrottaa, ja samalla ruudulla kartta on poissa. Aurattu tie päättyy lumeen. Hän ja pyörä pieninä valtavien kuusten juurella, vain hengitys liikkuu. Hän nostaa katseensa puihin."""
    maa = Maa([], [(0, 4, 2.0)], tiet=[(np.array([[0.0, -45.0], [0.0, .6]]), 1.75)])
    valaistus(o)
    maa_verkot(maa, -13, 13, -14, 18)
    k0, k1 = np.array([.9, -12.2, .50]), np.array([.8, -11.2, .55])
    P = kuuset(maa, kiellot=[(.9, -12, 3.0)], linjat=[((.9, -12), (0, 1), 2.0), valotie(0, 0, 2.2)], lisat=[(-4.6, -5.6, 11.5), (5.9, -5.0, 9.0), (-5.6, 3.5, 13.0), (4.9, 4.6, 12.0)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi + .15, (-.25, .0), rauha=.7, syv=-.008)
    n1 = S_(o.t, o.t0 + 1.2, o.t0 + 3.2)[:, None]
    e.katso(e.P()["head"] + np.array([.3, -.5, -5.0]) * (1 - n1) + np.array([.6, 1.9, -5.0]) * n1, .8)
    DE.nayttele(o, h, e, .3, kangas=False)
    y = np.linspace(-15.0, -1.3, 60)                                                      # hän ajoi tänne aurattua tietä: kapea ura tulee kameran vierestä pyörän alle
    p = pyora_lumessa(o, maa, .835, -.431, math.pi - .35, .016, np.column_stack([.03 + .057 * np.maximum(y + 4.5, 0) ** 2 + .05 * np.sin(y * .55) * S_(-y, 2.0, 5.0), y]))
    HU.Huuru(o, h, vali=2.2, voima=1.5)
    valaise(o, h, 420, 40, p.osat)
    Kiteet(o, (0, -4, 3.5), (9, 9, 3.6), n=2600, putoa=.10, varina=.10)
    o.kamera(lambda t, i: (k0 + (k1 - k0) * S_(t, o.t0 - 1, o.t1 + 1), np.array([.1, 2, 2.75]), 25), None, keinu=.12)


POROT_SYVALLA = [(-2.4, 13.5, 1.5, 262, 1.0), (3.4, 16.5, -1.2, 120, .96), (-.5, 20.5, .4, 205, 1.04), (5.6, 22.0, 1.9, 60, .95), (-6.0, 19.0, -1.0, 236, 1.0)]


def torven_savelet():
    """Torven laulun sävelet: pitkä ylhäällä (viisi neljäsosaa), lyhyempi alhaalla (kolme)."""
    return [T("torvi"), tahti(71.25), T("torvi_toisto"), tahti(73.25), T("torvi_painuu")]


def _torvimetsa(o):
    maa = Maa([], [(0, 3, 1.6), (0, 17, 6.0)], tiet=[(np.array([[0.0, -45.0], [0.0, .6]]), 1.75)])
    valaistus(o, aurinko=3.2)
    return maa


def m02(o):
    """Torvi: kultainen valo osuu syvällä metsässä poron selkään. Joka sävelellä seuraava poro tulee esiin puiden välistä."""
    maa = _torvimetsa(o)
    maa_verkot(maa, -10, 10, -4.5, 26)
    P = kuuset(maa, kiellot=[(.9, -3.4, 2.6)], linjat=[((.9, -3.4), (q[0], q[1]), 1.5) for q in POROT_SYVALLA] + [valotie(0, 17, 5.0)], lisat=[(-4.4, 5.6, 11), (4.9, 7.2, 12)])
    ei_pudotusta(o, maa, P)
    to = TU.Tokka(o, maa, POROT_SYVALLA, kamera=(0, 0), turkki=5, karvaa=22000, paa=0)
    o.joka(to.paivita)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (-.55, 0), a=1.2, rauha=.6, syv=.02)
    s_ = torven_savelet()
    ko = [np.array(q[:2]) for q in POROT_SYVALLA]
    kk = [ko[0] + sum(S_(t, s_[j] + .15, s_[j] + 1.0) * (ko[j] - ko[j - 1]) for j in range(1, 5)) for t in o.t]
    ka = np.array([[q[0], 1.0, -q[1]] for q in kk])
    e.katso(np.vstack([ka, ka[-1:]])[:e.n], .8)
    DE.nayttele(o, h, e, .25)
    HU.Huuru(o, h, vali=2.4, voima=1.4)
    valaise(o, h, 240, 24)
    TU.tokan_valo(o, to, (-5, 3, 6), (0, 17, .8), 900)
    for q, t in zip(POROT_SYVALLA, s_):
        kulta(o, (q[0], q[1], .9), t)
    Kiteet(o, (0, 8, 3.0), (8, 11, 3.2), n=2600, putoa=.12, varina=.05)
    o.kamera(lambda t, i: (np.array([.95 - .15 * S_(t, o.t0, o.t1), -3.5 + .5 * S_(t, o.t0 - 1, o.t1 + 1), 1.35]), np.array([.35, 14, 1.35]), 34), 4.0, lambda t, i: np.array([0, 13.0, 1.2]), keinu=.25)


def m02b(o):
    """Torvi painuu: kultainen valo ehtii hänen kasvoilleen. Hän näkee ne."""
    maa = _torvimetsa(o)
    maa_verkot(maa, -9, 9, -16, 5)
    P = kuuset(maa, alue=(-60, 60, -110, 12), kiellot=[(.5, 1.6, 2.4)], linjat=[((.5, 1.6), (0, 0), 1.2)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (0, 0), a=1.2, rauha=.9, syv=.02)
    ka = e.P()["head"] + np.array([.5, -.12, -6.0])
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .25)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .35 + .5 * S_(t, o.t0 + .3, o.t0 + 1.6), "suru": .25})
    HU.Huuru(o, h, vali=2.2, voima=1.4)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.9, 2.0, .5]), tuple(c), 10, .5, (1.0, .56, .20), "Kasvokulta"), N.valo(o.s, tuple(c + [-1.6, 1.4, .7]), tuple(c), 14, 1.8, (.50, .66, 1.0)), N.valo(o.s, tuple(c + [-.9, -1.9, 1.0]), tuple(c), 34, .8, (1.0, .60, .34)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: setattr(v[0].data, "energy", 4 + 62 * S_(t, o.t0, o.t0 + .5)))
    k = o.sile(h.P["head"], 1.4)
    Kiteet(o, c + [0, -2, 0], (3, 4, 2), n=900, koko=.0014, putoa=.12, varina=.04)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.62 - .10 * S_(t, o.t0, o.t1), 1.62, .02]), k[min(i, len(k) - 1)] + np.array([.10, 0, .02]), 56), 2.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.25)


def m03(o):
    """Torvi nousee: hän kävelee puiden välissä, kamera edellä. Kultainen valo hänen reitillään."""
    maa = Maa(SUORA, [(0, 0, .5)])
    valaistus(o, aurinko=5.0)
    maa_verkot(maa, -6, 6, -16, 6)
    P = kuuset(maa, alue=(-60, 60, -110, 26), vapaa=1.5, linjat=[((.9, 5), (0, -6), 1.6), valotie(0, -3, 2.2)], lisat=[(-3.1, -1.0, 10.5), (3.3, -3.4, 11.5), (-3.3, -6.5, 12), (3.0, 1.0, 8.5)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (0, -4.0))
    ka = e.P()["head"] + np.array([.4, -.25, -7.0])
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .25)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .7, "suru": .2})
    HU.Huuru(o, h, vali=1.9, voima=1.3)
    k = o.sile(h.P["root"], .9)
    ed = DE.seuraa(o, h, (1.8, 3.4, 2.0), (0, 0, 1.4), 60, 1.2, (1.0, .60, .30), "Kulta edestä")
    ta = DE.seuraa(o, h, (-2.2, -3.2, 3.0), (0, 0, 1.2), 190, 1.6, (.55, .70, 1.0), "Reuna")
    AL.vain(o, (ed, ta), h.osat)
    DE._ei_heijastu(o)
    Kiteet(o, (0, 0, 2), (5, 8, 2.4), n=1500, putoa=.2)

    def kam(t, i):
        p = k[min(i, len(k) - 1)]
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return np.array([.95 - .5 * a, p[1] + 3.5 - .5 * a, 1.15]), np.array([p[0] + .05, p[1], .74 + .06 * a]), 28
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.7)


def m03b(o):
    """Torven huippu: poro nostaa päänsä. Hän tulee puiden välistä sen takana."""
    maa = Maa(SUORA, [(0, 5.5, 4.0)])
    valaistus(o, aurinko=5.0)
    maa_verkot(maa, -7, 7, -13, 9)
    P = kuuset(maa, alue=(-60, 60, -110, 26), kiellot=[(.4, 10.6, 2.6)], linjat=[((.4, 10.6), (0, -7), 1.7), valotie(0, 3, 3.6)], lisat=[(-3.0, -3.4, 12), (3.2, -5.0, 11), (4.6, 0, 9.5), (-4.9, 1.2, 10)])
    ei_pudotusta(o, maa, P)
    pa = [(1.75, 5.3, -.42, 268, 1.0), (-2.05, 4.4, .60, 236, 1.03), (3.6, 1.6, -1.1, 95, .95), (-4.2, 6.8, 1.2, 170, .9)]
    to = TU.Tokka(o, maa, pa, kamera=(0, 11), turkki=4, karvaa=36000, paa=0, nosto=T("torvi_huippu") - .05)
    o.joka(to.paivita)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (0, -4.6))
    ka = np.tile([.9, 1.35, -8.5], (e.n, 1))
    e.katso(ka, .5)
    e.katse(ka, 1.0)
    P0 = e.P()
    n1 = S_(o.t, T("torvi_haipuu") - .6, T("torvi_haipuu") + 1.6)
    e.kasi("R", P0["upperarm01.R"] + np.array([.10, -.16, -.46]), .85 * n1, kyynar=np.array([.5, -.8, .1]), kammen=((0, .10, -1.0), (0, -1.0, -.1)))
    DE.nayttele(o, h, e, .2)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .75, "suru": .25})
    HU.Huuru(o, h, voima=.6)                                                              # edestä kuvattuna huuru peitti suun
    a = DE.seuraa(o, h, (2.0, 4.6, 2.4), (0, 0, 1.3), 170, 1.6, (1.0, .60, .30), "Kasvovalo")
    b = DE.seuraa(o, h, (-3.0, -3.5, 3.4), (0, 0, 1.2), 200, 2.0, (.50, .68, 1.0), "Taustavalo")
    AL.vain(o, (a, b), h.osat)
    for q, t in ((pa[0], T("torvi_huippu")), (pa[1], tahti(79.25)), (pa[2], T("torvi_haipuu"))):
        kulta(o, (q[0], q[1], 1.1), t, teho=5000, sade=2.0)
    DE._ei_heijastu(o)
    Kiteet(o, (0, 2, 2), (5, 8, 2.4), n=1500, putoa=.2)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([.45 - .5 * a, 10.6 - 1.2 * a, 1.42 + .05 * a]), np.array([-.05, 0, .82 + .10 * a]), 42 + 6 * a
    o.kamera(kam, 2.8, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.5)


def _kohtaaminen(o, turkki=3, siemen=9):
    """Aukio, jolla poro on häntä vastapäätä. Metsä seisoo takana valkoisena seinänä."""
    maa = Maa(POIKKI, [(0, 0, 3.0)])
    valaistus(o, aurinko=8.0, korkeus=13, valotus=.95)
    maa_verkot(maa, -8, 8, -5, 7)
    P = kuuset(maa, alue=(-70, 70, -12, 120), siemen=siemen, kiellot=[(0, -4, 4.4)], linjat=[((0, -5), (0, 3), 3.0), valotie(.6, 0, 3.0)], lisat=[(-5.0, 6.2, 11.5), (-.9, 7.6, 12.5), (4.4, 6.6, 10.5), (8.8, 5.2, 12)])
    pa = [(TU.PORO_X, 0, -math.pi / 2, 268, 1.02), (6.4, 3.0, 2.0, 60, .95), (-6.8, 4.4, .5, 205, 1.0), (5.7, 5.0, -1.2, 120, .9)]      # samat paikat kuin iskulla (m06)
    to = TU.Tokka(o, maa, pa, kamera=(1.0, -5.0), turkki=turkki, karvaa=60000, paa=0)
    o.joka(to.paivita)
    return maa, P, to


def m04(o):
    """Torven neljä painoa: neljä varovaista askelta. Käsi aukeaa. Poro odottaa."""
    maa, P, to = _kohtaaminen(o)
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi / 2, (-2.35, 0), kumara=.16, pituus=.72)
    e.katso(np.tile([1.1, 1.35, 0], (e.n, 1)), .4)
    P0 = e.P()
    e.kasi("R", P0["upperarm01.R"] + np.array([.42, -.18, .02]), .9 * S_(o.t, o.t0 - .3, tahti(83.2)), kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .05, 0), (0, -1.0, .1)))
    DE.nayttele(o, h, e, .15)
    HU.Huuru(o, h, voima=1.2)
    valaise(o, h, 330, 40)
    TU.tokan_valo(o, to, (4, -5, 3.5), (2, 0, .8), 260)
    rv = N.valo(o.s, (4.6, 4.2, 3.4), (1.6, 0, 1.0), 420, .8, (1.0, .56, .24), 'Poron reuna')
    AL.vain(o, (rv,), TU.turkit(to))
    for k in (82, 83, 84, 85):
        kulta(o, (TU.PORO_X + .3, .2, 1.0), tahti(k), teho=5000, sade=2.0, vaim=1.1, nousu=.12)
    Kiteet(o, (0, 1, 2), (6, 5, 2.2), n=1300, putoa=.15)

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([-.35 + .25 * a, -5.4 + .8 * a, .75 + .25 * a]), np.array([-.10 + .20 * a, 0, 1.00 + .05 * a]), 34
    o.kamera(kam, 4.0, lambda t, i: np.array([0, 0, 1.0]), keinu=.35)


def m05(o):
    """Toinen pysähdys: käsi ja turpa, metri välissä. Kahden hengityksen huuru, mikään muu ei liiku."""
    maa, P, to = _kohtaaminen(o)
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi / 2, (.02, 0), a=1.4, nop=.27, rauha=.9, syv=.22)
    ka = np.tile([1.25, 1.40, 0], (e.n, 1))
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    P0 = e.P()
    n1 = S_(o.t, o.t0 - .5, o.t1 - .3)
    e.kasi("R", P0["upperarm01.R"] + np.array([.42, -.14, .04]) + np.array([.09, .05, 0]) * n1[:, None], .95, kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .12, 0), (0, -1.0, .15)))
    DE.nayttele(o, h, e, .10)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8, "ilo": .35 * S_(t, o.t0 + 1.5, o.t1 - .5)})
    HU.Huuru(o, h, vali=2.3, voima=1.4)
    v = (N.valo(o.s, (2.6, 3.0, 2.8), (.7, 0, 1.4), 330, .9, (1.0, .58, .28)), N.valo(o.s, (.6, -3.4, 2.4), (.5, 0, 1.4), 60, 2.2, (.55, .74, 1.0)))
    AL.vain(o, v, [*h.osat, *TU.turkit(to)])
    DE._ei_heijastu(o)
    for q in ((-3.2, 5.6, 2.6), (2.6, 7.2, 3.0), (5.2, 6.2, 2.0)):                             # valoa taustan puihin
        kulta(o, q, o.t0 - 3, teho=5200, sade=2.2, vaim=60)
    tu = to.p[0]["malli"].turpa() - [.03, 0, .03]
    Pilvet(o, [(t0 + .06 * j, *tu, -.55, .02 * j - .08, -.10, .055, 1.5) for t0 in np.arange(o.t0 + .6, o.t1, 2.1) for j in range(8)], vajoaa=-.05, tiheys=1.3, vokseli=.035, pyorre=.05, tuuli=(0, .05))      # poron hengitys

    def kam(t, i):
        a = S_(t, o.t0 - .5, o.t1 + .5)
        return np.array([.82, -3.78 + .48 * a, 1.29]), np.array([.85 - .02 * a, 0, 1.29]), 44              # niin kaukaa, että pääporon isot sarvet mahtuvat kuvaan
    Kiteet(o, (.5, 1, 1.6), (3, 3, 1.6), n=700, koko=.0014, putoa=.05, tuuli=(.03, 0))
    o.kamera(kam, 2.4, lambda t, i: np.array([.4, 0, 1.4]), keinu=.2)


def _isku_hetki():
    return T("isku_h") + .02


def m06(o):
    """ISKU: hän ei tee mitään. Käsi on yhä ojossa, kun ääni halkaisee metsän: poro säikähtää ja ryntää pois, ja puut heidän takanaan päästävät lumensa yksi kerrallaan. Hän vain hätkähtää."""
    t = _isku_hetki()
    maa = Maa(POIKKI, [(0, 0, 3.0), (6, 2, 4.5)])
    valaistus(o, aurinko=8.0, korkeus=13, valotus=.95)
    maa_verkot(maa, -8, 12, -5, 9)
    lis = [(-5.0, 6.2, 11.5), (-.9, 7.6, 12.5), (4.4, 8.6, 10.5), (13.2, 8.2, 12), (-2.9, 9.8, 11), (2.0, 11.5, 12), (8.4, 14.5, 11)]
    P = kuuset(maa, alue=(-60, 60, -14, 110), siemen=9, kiellot=[(0, -5, 5.0)], linjat=[((0, -6), (0, 3), 3.6), valotie(.6, 0, 3.0)], lisat=lis)
    d = np.hypot(P[:, 0] - .3, P[:, 1])
    r = np.random.default_rng(8)
    yla = np.clip((1.05 + .42 * (P[:, 1] + 5.6) - P[:, 2]) / P[:, 3], 0, 1.02)                       # puun korkeus kuvan yläreunan kohdalla (osuutena): vyöry alkaa latvasta, ja se on lähipuissa kuvan yläpuolella
    ennen = VYORY * np.clip((1.02 - yla) / 1.12, 0, 1)                                           # niin paljon aiemmin, että lumi lähtee kuvan yläreunasta täsmälleen iskulla
    Metsa(o, maa, P, np.where(aukiolla(P), t - ennen + np.maximum(d - 7.6, 0) / 16.0 + r.uniform(0, .08, len(P)), np.inf), kamera=(0, -6), lahella=42, poly_n=11000)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    su = math.pi / 2
    e = seisoo(o, h, maa, su, (.02, 0), a=1.4 + .27 * (o.t0 - T("pysahdys_2")), nop=.27, rauha=.9, syv=.22)
    P0 = e.P()
    n1 = np.exp(-np.clip(o.t - t - .10, 0, None) / .55) * S_(o.t, t + .02, t + .16)                 # hätkähdys: hartiat nousevat, paino taakse, käsi jää
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine03": .5, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .7, "neck02": .5, "neck03": .3, "head": .2}, M.kierto_akselista(ax, -.10 * n1))
    e.kasi("R", P0["upperarm01.R"] + np.array([.51, -.09, .04]) + np.array([-.13, .03, 0]) * n1[:, None], .95, kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .12, 0), (0, -1.0, .15)))
    e.katso(np.tile([2.4, 1.35, 0], (e.n, 1)), .5)
    o.hanki.jalki(HK.jono([(-6, -3.4), (-2.3, -1.3), (-.25, -.06)], maa, .25, .155, .075, .55, .13))   # samaa reittiä kuin m08:ssa: vasemmasta alakulmasta
    DE.nayttele(o, h, e, .10)
    pa = [(TU.PORO_X + .05, 0, -math.pi / 2, 268, 1.02), (6.4, 3.0, 2.0, 60, .95), (5.7, 5.0, -1.2, 120, .9), (8.2, 1.2, 1.4, 205, 1.0), (9.6, 3.8, .6, 20, .97)]
    to = TU.Tokka(o, maa, pa, pako=(t - .04, [("saikky", 33, 0), ("ponkaisu", 2, .04), ("kaannos", 14, .10), ("ponkaisu", 0, .04), ("ponkaisu", 80, .20)]), kamera=(0, -6), turkki=4, karvaa=40000, paa=0)
    o.joka(to.paivita)
    kaviopoly(o, to, vali=.06, koko=1.1, vokseli=.07, tiheys=.8)
    valaise(o, h, 330, 44)
    TU.tokan_valo(o, to, (4, -5, 3.5), (2, 0, .8), 260)
    o.kamera(lambda q, i: (np.array([.35 + .25 * S_(q, t, o.t1), -5.6 - .4 * S_(q, t, o.t1), 1.05]), np.array([.75 + .4 * S_(q, t, o.t1), 0, 1.55 + .25 * S_(q, t, o.t1)]), 28), None, keinu=.5)


def m07b(o):
    """Viulujen pitkä sävel: hänen kasvonsa. Hän näkee, mitä teki. Käsi on yhä ojossa."""
    maa = Maa(POIKKI, [(0, 0, 3.4)])
    valaistus(o, aurinko=7.0, korkeus=13)
    maa_verkot(maa, -6, 6, -5, 6)
    P = kuuset(maa, alue=(-80, 10, -50, 60), siemen=9, kiellot=[(1.6, -1.0, 3.0)], linjat=[((1.8, -1.0), (0, 0), 1.6)])
    d = np.hypot(P[:, 0], P[:, 1])
    Metsa(o, maa, P, np.where(aukiolla(P, sade=42), _isku_hetki() + 1.6 + .05 * d, np.inf), kamera=(1.6, -1), lahella=40, poly_n=6000)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = math.pi / 2
    e = seisoo(o, h, maa, su, (0, 0), a=1.4, nop=.3, rauha=.5)
    P0 = e.P()
    n1 = 1 - S_(o.t, o.t0 + .35, o.t1 + .3)
    e.kasi("R", P0["upperarm01.R"] + np.array([.40, -.16, .02]), .95 * n1, kyynar=np.array([-.1, -.8, .5]), kammen=((1.0, .05, 0), (0, -1.0, .1)))
    ka = e.P()["head"] + np.array([5.0, -.1, -.9])
    e.katso(ka, .7)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda q: {"suru": .35 + .6 * S_(q, o.t0 + .2, o.t1), "hapea": .8 * S_(q, o.t0 + .3, o.t1)})
    HU.Huuru(o, h, vali=1.1, voima=1.6)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.6, 1.9, .7]), tuple(c), 80, .8, (1.0, .58, .28)), N.valo(o.s, tuple(c + [1.4, -1.6, .5]), tuple(c), 24, 1.6, (.52, .70, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    r = np.random.default_rng(5)
    n = 120
    Pilvet(o, np.column_stack([o.t0 - r.uniform(.3, 2.0, n), r.normal(-1.5, 2.4, n), r.normal(1.0, 2.0, n), r.uniform(.3, 3.5, n), r.normal(0, .4, n), r.normal(0, .4, n), 0 * r.random(n), r.uniform(.4, .9, n), r.uniform(3, 6, n)]), tiheys=.55, vokseli=.14, vajoaa=.5)
    Kiteet(o, c + [0, 0, .2], (2.0, 2.0, 1.4), n=2600, koko=.0024, putoa=.9, tuuli=(.15, 0))
    k = o.sile(h.P["head"], 1.0)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([1.45 - .15 * S_(t, o.t0, o.t1), -1.10, .02]), k[min(i, len(k) - 1)] + np.array([0, 0, -.03]), 46), 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.08, -.03, .03]), keinu=.6)


def ohi(o, P, n, x0, x1, y0, y1, siemen=3, kork=1.0, kaarre=None, pito=0.0, juoksu=1, vain=None):
    """Tokka, joka laukkaa +x-suuntaan (lauma.py): tallenteen laukka 1:1, vauhti tulee siitä. kaarre = hetki, jolloin johtaja säikähtää ja lauma kaartaa metsän aukkoihin. P: puut, jotka kierretään."""
    pa = LA.paikat(n, x0, x1, y0, y1, siemen, kork)                                          # siemenet ja vain (mitkä porot jäävät) on haettu niin, ettei kukaan mene toisen eikä oksien läpi (lauma.py mittaa)
    return [pa[i] for i in vain] if vain else pa, dict(puut=P, pito=pito, saikky=(kaarre, LA.aukot(P, 64.0, -24, 46, silma=np.array([.4, -5.5]))) if kaarre else None, siemen=juoksu)


def m07(o):
    """Viulujen syöksy: porot ryntäävät puiden välistä lumipilven läpi, kuvan poikki aurinkoa vasten. Puut ovat paljaina, ja niiden lumi leijuu yhä pölynä."""
    t = _isku_hetki()
    maa = Maa([(np.array([[-60.0, 1.5], [60.0, 1.5]]), 3.4)], [(0, 0, 4)])
    valaistus(o, aurinko=8.0)
    bpy.data.objects['Aurinko'].rotation_euler[2] = math.radians(-77)                       # aurinko paistaa pitkin aukkoa: porojen varjot juoksevat niiden rinnalla
    maa_verkot(maa, -14, 14, -5, 8)
    P = kuuset(maa, alue=(-75, 75, -12, 120), siemen=7, vapaa=1.2, kiellot=[(0, -7.5, 5.0)], lisat=[(-5.2, 7.4, 12.5), (4.6, 7.0, 13), (.4, 9.6, 12), (10.4, 7.8, 12), (-10.5, 8.2, 11)])
    r = np.random.default_rng(3)
    aukion_metsa(o, maa, P, (0, 3))                                                        # aukion puut paljastuivat jo iskulla: vain lumipöly leijuu yhä
    n = 520
    x, y = r.uniform(-15, 15, n), r.uniform(2.5, 19, n)
    Pilvet(o, np.column_stack([o.t0 - r.uniform(.4, 2.4, n), x, y, maa(x, y) + r.uniform(.3, 7.0, n) * r.uniform(.25, 1, n), r.normal(.3, .3, n), r.normal(0, .25, n), 0 * x, r.uniform(1.0, 2.0, n), r.uniform(5, 11, n)]), vajoaa=r.uniform(.2, .6, n), tiheys=.11, vokseli=.24, tuuli=(.25, .05))
    pa, la = ohi(o, P, 32, -34, 1, -1.4, 4.0, pito=.05, juoksu=1)
    to = TU.Tokka(o, maa, pa, laukka=la, kamera=(0, -7), turkki=6, karvaa=20000, paa=30)                        # pääporo kulkee lauman mukana kuvan poikki
    o.joka(to.paivita)
    TU.tokan_valo(o, to, (0, -9, 5), (0, 2, .8), 500)
    DE._ei_heijastu(o)
    kaviopoly(o, to, koko=2.4, vokseli=.17)
    o.kamera(lambda q, i: (np.array([-.8 + 2.0 * S_(q, o.t0 - .2, o.t1 + .2), -7.4, .95]), np.array([.2 + 2.6 * S_(q, o.t0 - .2, o.t1 + .2), 3, 2.0]), 27), None, keinu=1.4)


def kaviopoly(o, to, vali=.11, tiheys=1.3, aika=None, koko=1.0, vokseli=.13):
    H_ = np.array(to.polyt(o, vali=vali))
    if len(H_):
        Pilvet(o, np.column_stack([H_[:, :7], H_[:, 7] * koko, H_[:, 8]]), tiheys=tiheys, vokseli=vokseli, pyorre=.2, aika=aika)


def luminen(h):
    """Lunta hartioilla ja hihoilla: vaatteiden ylöspäin osoittavat pinnat."""
    for q in h.osat:
        for m in getattr(q.data, "materials", []):
            if m and not any(x in m.name.lower() for x in ("iho", "silm", "hius", "suu", "hamp", "kieli", "skin", "ripsi", "kulma")):
                RA.lumeta(m, .30, .92)


def _paljas(o, maa, P, hetki=None, **k):
    """Metsä iskun jälkeen: puut mustina, pöly leijuu yhä valossa."""
    t = _isku_hetki() if hetki is None else hetki
    d = np.hypot(P[:, 0], P[:, 1])
    return Metsa(o, maa, P, np.maximum(t + .01 + np.maximum(d - 4, 0) / 75.0, o.t0 - 7.5), **k)


def m08(o):
    """Torven aihe korkealla, outo tyyneys: puut ovat paljaat, ja nyt aurinko pääsee metsään. Pöly leijuu valossa. Hän seisoo keskellä."""
    maa = Maa(SUORA, [(0, 0, 5.0)])
    valaistus(o, aurinko=9.0)
    maa_verkot(maa, -9, 9, -9, 10)
    P = kuuset(maa, alue=(-70, 70, -14, 130), kiellot=[(-2.2, -8.5, 3.0)], linjat=[((-2.4, -8.6), (0, 0), 1.9), valotie(0, 0, 2.4)], lisat=[(3.4, 5.2, 11), (6.2, 2.6, 12), (-4.6, 4.8, 12.5), (5.8, 9.5, 12)])
    r = np.random.default_rng(12)
    aukion_metsa(o, maa, P)
    n = 900
    x, y = r.uniform(-16, 18, n), r.uniform(-6, 34, n)
    Pilvet(o, np.column_stack([o.t0 - r.uniform(1.0, 5.0, n), x, y, maa(x, y) + r.uniform(.3, 6.5, n) * r.uniform(.2, 1, n), 0 * x, 0 * x, 0 * x, r.uniform(.7, 1.5, n), r.uniform(9, 17, n)]), vajoaa=r.uniform(.05, .30, n), tiheys=.20, vokseli=.24, tuuli=(-.14, .05))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi - .5, (0, 0), rauha=.6)
    e.katso(e.P()["head"] + np.array([1.2, 1.4, -5.0]), .7)
    o.hanki.reuna = .042                                                                    # murtunut lumi jäljen reunalla: ilman sitä jäljet hukkuvat varjossa leijuvaan lumipölyyn
    o.hanki.jalki(HK.jono([(-6.4, -4.6), (-2.5, -1.7), (-.25, -.12)], maa, .28, .17, .10, .58, .13))    # hänen omat jälkensä vasemmasta alakulmasta hänen luokseen: samalta tasalta tulevat jäljet eivät erottuneet varjossa lainkaan. Lauman jäljet ovat puista pudonneen lumen puoliksi peittämät
    x = np.linspace(-9, 9, 40)
    for j, y0 in enumerate((1.7, 2.3, 2.9, 3.6, 4.4)):
        o.hanki.jalki(HK.laukkajono(np.column_stack([x, y0 + .25 * np.sin(x * .35 + j)]), maa, .10, 30 + j))
    DE.nayttele(o, h, e, .2, kangas=False)
    HU.Huuru(o, h, voima=1.3)
    valaise(o, h, 300, 30)
    Kiteet(o, (0, 0, 3), (8, 9, 3.4), n=3000, putoa=.25)
    o.kamera(lambda t, i: (np.array([-2.4 + .9 * S_(t, o.t0 - 1, o.t1 + 1), -8.8, 1.15 + .25 * S_(t, o.t0 - 1, o.t1 + 1)]), np.array([.7, 4, 2.7]), 27), None, keinu=.2)


def m08b(o):
    """Sama aihe ylempää: hän katsoo kättään."""
    maa = Maa(SUORA, [(0, 0, 5.0)])
    valaistus(o, aurinko=8.0)
    maa_verkot(maa, -6, 6, -6, 9)
    P = kuuset(maa, alue=(-60, 60, -20, 100), kiellot=[(-1.4, -2.4, 3.2)], linjat=[((-1.4, -2.4), (0, 0), 1.6)])
    aukion_metsa(o, maa, P, sade=42)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = .5
    e = seisoo(o, h, maa, su, (0, 0), rauha=.7)
    R = M.Ry(np.array(su))
    P0 = e.P()
    n1 = S_(o.t, o.t0 - .2, o.t0 + 1.5)
    e.kasi("R", P0["spine01"] + R @ np.array([-.13, -.12, .36]), n1, kyynar=R @ np.array([-.55, -.8, -.2]), kammen=(R @ np.array([.25, .45, .75]), R @ np.array([0, .75, -.60])))
    P1 = e.P()
    ka = P1["wrist.R"] + R @ np.array([.03, .06, .08])
    ka = ka[-1] + (ka - ka[-1]) * (.15 + .85 * n1[:, None]) + R @ np.array([0, .10, .10])      # pää odottaa kättä sen tulevassa paikassa: leuka ei painu kaulukseen
    e.katso(ka, .55)
    e.katse(P1["wrist.R"] * n1[:, None] + ka * (1 - n1[:, None]), 1.0)
    h.ranne_syvalle = True
    DE.nayttele(o, h, e, lambda t: .12 + .5 * S_(t, o.t1 - 1.4, o.t1))
    h.ilmeile(o.ruudut, o.t, lambda t: {"hapea": .8, "suru": .55})
    HU.Huuru(o, h, voima=1.1)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.6, 1.9, .9]), tuple(c), 80, .9, (1.0, .60, .32)), N.valo(o.s, tuple(c + [-1.4, -1.8, .6]), tuple(c), 24, 1.8, (.52, .70, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    Kiteet(o, c + [0, 2, 0], (3, 4, 2), n=1100, koko=.0014, putoa=.22)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-.30 + .25 * S_(t, o.t0, o.t1), -1.95 + .30 * S_(t, o.t0, o.t1), .06]), k[min(i, len(k) - 1)] + np.array([.03, 0, -.13]), 47), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.03, -.09, .02]), keinu=.3)


def _vihametsa(o, kiellot, linjat, lisat=()):
    """Metsä, joka on jo pudottanut lumensa: tummat, havuiset kuuset."""
    maa = Maa([(np.array([[0.0, -30.0], [0.0, 30.0]]), 2.0)], [(0, 0, 6.0)])
    valaistus(o, aurinko=7.0, vari=(1.0, .44, .18), koitto=((1.0, .32, .14), 1.2), teho=2.4)
    maa_verkot(maa, -8, 8, -9, 9)
    aukion_metsa(o, maa, kuuset(maa, alue=(-70, 70, -60, 110), kiellot=kiellot, linjat=linjat, lisat=lisat), sade=42)
    return maa


# ---------- riekko ----------

def _aukio(o, verkko, kiellot, linjat, lisat=(), aurinko=7.5, **k):
    """Sama aukio, jolla porot olivat: puut ovat paljaina säikähdyksen jäljiltä, eikä lumi palaa niihin."""
    maa = Maa(SUORA, [(0, 0, 7.0)])
    valaistus(o, **{**dict(aurinko=aurinko, vari=(1.0, .46, .20), koitto=((1.0, .34, .15), 1.3), teho=2.6, valotus=.78), **k})
    maa_verkot(maa, *verkko)
    P = kuuset(maa, alue=(-70, 70, -70, 110), kiellot=kiellot, linjat=linjat, lisat=lisat)
    aukion_metsa(o, maa, P)
    return maa, P


def _ryntaa(o, h, maa, askeleet, loppu, ts, syv=.22, **k):
    """Kiivas kahlaus tokan perään (+y), joka pysähtyy hetkellä ts kohtaan loppu. Jäljet painuvat lopullisesta liikkeestä."""
    su = math.pi
    e = HK.kahlaa(o, h, maa, askeleet, su, (0, 0), syv=syv, **k)
    s = TU.maahan(M.Esitys(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .3)], o.t, suunta=su, paikka=(0, 0), rauha=.6), maa, vara=syv)
    w = 1 - S_(o.t, ts - .55, ts + .15)
    kor = lambda q: np.asarray(maa(q.L[:, 0], -q.L[:, 2]), float)
    y = (e.L[:, 1] - kor(e)) * w + (s.L[:, 1] - kor(s)) * (1 - w)
    for l in e.G:
        U, _, V = np.linalg.svd(s.G[l] * (1 - w)[:, None, None] + e.G[l] * w[:, None, None])
        e.G[l] = U @ V
    q = np.cumsum(np.r_[0, np.linalg.norm(np.diff(e.L[:, [0, 2]], axis=0), axis=1)] * w)
    p = np.column_stack([np.full(e.n, float(loppu[0])), loppu[1] - (q[-1] - q)])
    e.L = np.column_stack([p[:, 0], y + M.gauss(np.asarray(maa(p[:, 0], p[:, 1]), float), 4), -p[:, 1]])
    return e


def _hatkahdys(e, t, puoli=0, voima=1.0):
    """Säpsähdys hetkellä t: vartalo väistää, kädet nousevat vähän kyljistä, polvet antavat periksi. puoli: +1 = säikähdys tulee hänen oikealta."""
    n = voima * S_(e.t, t - .01, t + .13) * (1 - S_(e.t, t + .30, t + 1.10))
    ete, siv = np.tile([0, 0, -1.0], (e.n, 1)), np.tile([-1.0, 0, 0], (e.n, 1))             # hän katsoo +y-suuntaan (kehon akseleissa -z); siv = vasemmalle
    yla = {"spine04": .3, "spine03": .5, "spine02": .8, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": .8, "neck02": .7, "neck03": .6, "head": .5}
    e.kaanna(yla, M.kierto_akselista(siv, -.20 * n))
    e.kaanna(yla, M.kierto_akselista(ete, -.17 * puoli * n))
    for q, sg in (("L", 1), ("R", -1)):
        e.kaanna({f"upperarm01.{q}": 1, f"upperarm02.{q}": 1, f"lowerarm01.{q}": 1, f"lowerarm02.{q}": 1, f"wrist.{q}": .8}, M.kierto_akselista(ete, sg * .34 * n))
        e.kaanna({f"lowerarm01.{q}": 1, f"lowerarm02.{q}": 1, f"wrist.{q}": 1}, M.kierto_akselista(siv, -.55 * n))
    e.L[:, 1] -= .045 * n
    e.L[:, 2] += .05 * n


def _katse_lintuun(e, lahdot_, w=.7, muuten=None):
    """Pää kääntyy jokaisen linnun perään ja palaa."""
    P = e.P()["head"]
    ka = P + (np.array([.1, -.35, -5.0]) if muuten is None else muuten)
    for t, L in lahdot_:
        n = (S_(e.t, t + .06, t + .28) * (1 - S_(e.t, t + .75, t + 1.35)))[:, None]
        q = np.stack([L.paikka_nyt(min(x, t + .7)) for x in e.t])
        ka = ka * (1 - n) + np.column_stack([q[:, 0], q[:, 2], -q[:, 1]]) * n
    e.katso(ka, w)
    e.katse(ka, 1.0)


def _pois(o, h, y0, alue, kiellot, linjat, lisat, jarjestys, raja, verkko, kamera, hetket, paljaat=(), viive=.0, lahella=26.0, **k):
    """Viha pidätettynä: hän kävelee pois metsän läpi, eikä mikään hänessä riehu. Joka iskulla se kuusi, jonka ohi hän juuri kulkee, päästää lumensa. jarjestys: monesko lisat-puu putoaa milläkin iskulla (hetket). paljaat: lisat-puut, jotka ovat jo pudottaneet. raja: tätä taaempana (y) puut ovat jo pudottaneet lumensa."""
    maa = Maa([(np.array([[0.0, -60.0], [0.0, 60.0]]), .9)], [])
    valaistus(o, **{**dict(aurinko=7.0, vari=(1.0, .46, .20), koitto=((1.0, .34, .15), 1.3), teho=2.6, valotus=.74), **k})
    maa_verkot(maa, *verkko)
    P = kuuset(maa, alue=alue, vapaa=1.5, siemen=13, kiellot=kiellot, linjat=linjat, lisat=lisat)
    tp = np.where(P[:, 1] < raja, -np.inf, np.inf)
    tp[len(P) - len(lisat):] = np.inf
    for j in paljaat:
        tp[len(P) - len(lisat) + j] = -np.inf
    for j, t in zip(jarjestys, hetket):
        tp[len(P) - len(lisat) + j] = t + viive
    Metsa(o, maa, P, tp, kamera=kamera, lahella=lahella, poly_n=26000, kesto=3.0, tiheys=.75, vokseli=.13, tuuli=(-.35, -.25))
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (0, y0), syv=.22, kumara=.30, tyo=.75, pituus=.84, poyhy=.7)
    return maa, e


def m09(o):
    """Toinen sysäys: hän kääntää selkänsä ja lähtee. Askel on raskas mutta hiljainen. Jokaisella iskulla kuusi hänen vierellään päästää lumensa: mitä lähellä hän kulkee, se karisee."""
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    lis = [(3.3, 2.2, 11.5), (-3.4, 4.0, 12), (3.5, 6.0, 12.5), (-3.5, 8.4, 12), (3.4, 11.0, 13), (-3.7, 13.6, 13), (-3.6, .6, 12), (4.3, -.4, 12)]
    I = [T("isku_2"), *[t for t, w in TU.isot(T("isku_2") + .4, o.t1 - .2, .8)][:2]]
    maa, e = _pois(o, h, -.6, (-60, 60, -14, 100), [(-.9, -6.2, 3.4)], [((-.9, -6.2), (0, 14), 1.7), valotie(0, 2.5, 1.8)], lis, (0, 1, 2), 1.5, (-6, 6, -8, 13), (-.9, -6.2), I, paljaat=(6, 7))
    DE.nayttele(o, h, e, .55)
    HU.Huuru(o, h, vali=1.4, voima=1.5)
    valaise(o, h, 420, 40)
    k = o.sile(h.P["root"], 1.2)

    def kam(q, i):
        p, a = k[min(i, len(k) - 1)], S_(q, o.t0 - .4, o.t1 + .4)
        return np.array([-1.0 + .3 * a, p[1] - 5.0 - .5 * a, .85]), np.array([.15, p[1] + 5, 2.05]), 28
    o.kamera(kam, None, keinu=.6)


def m09b(o):
    """Hänen kasvonsa kävellessä: leuka kireänä, katse maassa, huuru. Takana metsä on jo paljas, vain kolme puuta on vielä valkoisina. Kolmella aksentilla nekin antavat periksi, eikä hän käänny katsomaan."""
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    lis = [(-3.3, -3.9, 11.5), (3.4, -4.6, 12), (-3.7, -6.6, 12.5), (3.6, -7.6, 12.5), (3.3, -1.6, 11), (-3.5, -1.0, 13), (-4.2, -9.6, 12), (3.9, -10.8, 12)]
    I = sorted(t for t, w in sorted(TU.isot(T("kolme_aksenttia") - .25, T("kolme_aksenttia") + 2.6, .45), key=lambda q: -q[1])[:3])         # kolme vahvinta aksentin kohdalta
    maa, e = _pois(o, h, -.8, (-60, 60, -80, 16), [(.4, 7.5, 3.0)], [((.4, 8.5), (0, -14), 1.7)], lis, (0, 1, 2), 40, (-6, 6, -10, 11), (.4, 6.5), I, paljaat=(3, 4, 5, 6, 7), aurinko=6.0)
    ka = e.P()["head"] + np.array([.10, -.62, -3.0])
    e.katso(ka, .6)
    e.katse(ka, 1.0)
    h.ranne_syvalle = True
    DE.nayttele(o, h, e, .6)
    h.ilmeile(o.ruudut, o.t, lambda q: {"viha": .42, "suru": .45, "vakava": .4}, raapays=False)
    HU.Huuru(o, h, vali=1.4, voima=1.6)
    b = DE.seuraa(o, h, (1.7, 3.2, 1.7), (0, 0, 1.4), 74, .9, (1.0, .60, .32), "Valo edestä")
    c = DE.seuraa(o, h, (-2.6, -2.4, 2.8), (0, 0, 1.2), 190, 1.6, (.55, .70, 1.0), "Reuna")
    AL.vain(o, (b, c), h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["root"], .9)

    def kam(q, i):
        p, a = k[min(i, len(k) - 1)], S_(q, o.t0 - .4, o.t1 + .4)
        return p + np.array([.75 - .5 * a, 3.1 - .4 * a, .50]), p + np.array([0, 0, .36 + .08 * a]), 38
    o.kamera(kam, 3.0, lambda q, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.8)


def m09c(o):
    """Jankutus ja viisi iskua: ylhäältä hän on pieni, ja hänen takanaan metsä on paljas ja edessä valkoinen. Lumi putoaa puu puulta hänen reittiään pitkin. Viimeisellä iskulla valkoinen peittää hänet."""
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    lis = [(3.4, 1.4, 12), (-3.4, 2.6, 11.5), (3.3, 4.4, 12.5), (-3.3, 6.0, 12), (3.0, 7.8, 12.5), (-3.0, 9.8, 12), (3.5, 12.0, 12), (-3.6, -.6, 12), (5.6, -2.6, 12)]
    I = [t for t, w in TU.isot(T("viisi_iskua") - .1, o.t1 + .1, .55)][:5]
    maa, e = _pois(o, h, .4, (-60, 60, -14, 90), [(1.2, -7.5, 4.5)], [((1.2, -8), (0, 9), 1.9), valotie(0, 3, 2.0)], lis, (0, 1, 2, 3, 4), .0, (-7, 7, -7, 14), (1.2, -8), I, paljaat=(7, 8))
    DE.nayttele(o, h, e, .55, kangas=False)
    valaise(o, h, 420, 40)
    k = o.sile(h.P["root"], 1.4)

    def kam(q, i):
        p, a = k[min(i, len(k) - 1)], S_(q, o.t0 - .3, o.t1 + .3)
        return np.array([1.5 - .4 * a, p[1] - 8.0, 5.6 + .8 * a]), np.array([.1, p[1] + 2.6, 1.0]), 29
    o.kamera(kam, None, keinu=.5)


def m10(o):
    """Välike: voima valuu pois. Kasvot, lumi laskeutuu, hengitys tasaantuu."""
    maa = _vihametsa(o, [(0, -2, 3.0)], [((0, -2), (0, 0), 1.6)])
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, .35, (0, 0), a=2.0, rauha=.8)
    P0 = e.P()
    n1 = S_(o.t, o.t0 + 3.2, o.t0 + 5.4)[:, None]
    ka = P0["head"] + np.array([.7, -1.6, 1.9]) * (1 - n1) + np.array([1.2, -.2, 3.2]) * n1
    e.katso(ka, .8)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, lambda t: .8 - .6 * S_(t, o.t0, o.t0 + 3))
    h.ilmeile(o.ruudut, o.t, lambda t: {"viha": .7 * (1 - S_(t, o.t0, o.t0 + 2.2)), "suru": .8 * S_(t, o.t0 + 1.2, o.t0 + 3.4), "hapea": .4})
    HU.Huuru(o, h, vali=1.9, voima=1.6)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.7, 1.9, .8]), tuple(c), 74, .9, (1.0, .58, .30)), N.valo(o.s, tuple(c + [-1.4, -1.6, .8]), tuple(c), 26, 1.6, (.52, .70, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    r = np.random.default_rng(4)
    Pilvet(o, [(o.t0 - r.uniform(.3, 1.6), r.normal(0, 2.2), r.uniform(.4, 5), r.uniform(.4, 2.6), 0, 0, .2, r.uniform(.4, .8), r.uniform(3.0, 6.5)) for _ in range(90)], tiheys=.8, vokseli=.12, vajoaa=.30)
    Kiteet(o, c + [0, .4, .2], (2.4, 2.6, 1.6), n=2200, koko=.0017, putoa=.45, tuuli=(.10, 0))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([-.10 + .25 * S_(t, o.t0, o.t1), -1.65 + .22 * S_(t, o.t0, o.t1), .03]), k[min(i, len(k) - 1)] + np.array([.02, 0, .01]), 56), 2.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([.02, -.09, .04]), keinu=.3)


def m11(o):
    """Kolmas sysäys: hän on pysähtynyt eikä uskalla liikkua. Silti riekko räjähtää lumesta aivan hänen jalkansa vierestä: elokuvan ainoa lintu metsässä, viimeinen, joka oli vielä jäänyt. Vastaiskulla hän vajoaa hankeen. Jäljellä ovat vain porojen jäljet, jotka vievät pois."""
    import riekko as RI
    v = TU.isot(T("isku_3") + .3, o.t1, .5)                                                 # vastaisku ja viimeinen: levytyksen omat iskut, varalla tahdin puoliväli
    I = [T("isku_3"), v[0][0] if v else T("isku_3") + .7, v[-1][0] if len(v) > 1 else T("isku_3") + 1.9]
    maa, P = _aukio(o, (-6, 9, -7, 11), [(-3.7, .6, 3.0)], [((-3.7, .6), (6, .6), 2.8), valotie(0, 0, 2.6)], [(5.8, 3.8, 12), (6.2, -3.6, 12), (7.4, .6, 11.5)])
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (0, 0), a=1.6, nop=.45, rauha=.6, syv=.22)
    y = np.linspace(1.2, 40, 40)
    for x0, f in ((-1.0, 0), (-.2, 2), (.7, 4), (1.5, 1)):                                   # tokan jäljet vievät pois
        o.hanki.jalki(HK.jono(np.column_stack([x0 + .22 * np.sin(y * .3 + f), y]), maa, .16))
    L = RI.lahdot(o, maa, [dict(t=I[0], paikka=(-.75, .85), suunta=math.pi / 2 + .22, nousu=20, kaarre=.10, vauhti=5.4, liito=.60, koko=1.15)], puut=P)
    _hatkahdys(e, I[0], +1, .62)
    va = S_(o.t, I[1] - .05, I[1] + .35)                                                    # vastaisku: paino pettää, hän vajoaa ja jää siihen
    e.L[:, 1] -= .07 * va
    n = S_(o.t, I[-1] - .2, I[-1] + .6)[:, None]
    P0 = e.P()["head"]
    _katse_lintuun(e, [(I[0], L[0])], .7, np.array([.1, -1.5, -3.2]) * (1 - n) + np.array([.0, -.75, -6.0]) * n)
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1.4, "clavicle.R": 1.4, "shoulder01.L": 1.2, "shoulder01.R": 1.2, "neck01": 1, "neck02": 1, "neck03": 1, "head": 1}, M.kierto_akselista(np.tile([-1.0, 0, 0], (e.n, 1)), .14 * va))
    o.hanki.jalki(HK.jono(np.column_stack([.06 * np.sin(np.linspace(0, 5, 30)), np.linspace(-14, -.35, 30)]), maa, .22, .155, .075, .70, .12))
    DE.nayttele(o, h, e, .4)
    HU.Huuru(o, h, vali=1.4, voima=1.5)
    valaise(o, h, 420, 50)
    o.kamera(lambda q, i: (np.array([-3.9 + .2 * S_(q, o.t0, o.t1), .15, .92]), np.array([.2, .62, 1.02]), 27), None, keinu=.5)


def jaljet(maa, radat, siemen=4, vali=.62, sivu=.13, koko=(.10, .065)):
    """Jäljet ratoja pitkin: matalia sinisiä painaumia lumessa. radat: [(n, 2) pisteitä]."""
    r, V = np.random.default_rng(siemen), []
    kul = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    for ra in radat:
        ra = np.asarray(ra, float)
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ra, axis=0).T))])
        for k, l in enumerate(np.arange(r.uniform(0, vali), L[-1], vali)):
            p = np.array([np.interp(l, L, ra[:, 0]), np.interp(l, L, ra[:, 1])])
            q = np.array([np.interp(l + .1, L, ra[:, 0]), np.interp(l + .1, L, ra[:, 1])]) - np.array([np.interp(l - .1, L, ra[:, 0]), np.interp(l - .1, L, ra[:, 1])])
            h = q / (np.linalg.norm(q) + 1e-9)
            si = np.array([-h[1], h[0]])
            p = p + si * ((sivu if k % 2 else -sivu) + r.normal(0, .02)) + h * r.normal(0, .05)
            u = p[None] + np.cos(kul)[:, None] * h * koko[0] + np.sin(kul)[:, None] * si * koko[1]
            V.append(np.column_stack([u, np.asarray(maa(u[:, 0], u[:, 1]), float) + .014]))
    m = N.aine("Jalki", (.20, .24, .40), .9)
    n = len(V)
    ob = Q.verkko("jaljet", np.concatenate(V), np.arange(n * 9).reshape(n, 9), m)
    ob.visible_shadow = False
    return ob


def m12(o):
    """Huokaukset: porojen jäljet vievät ylämäkeen, missä metsä on vielä ehjä. Hän lähtee niiden perään, askel joka näppäyksellä."""
    maa = Maa([(np.array([[0.0, -30.0], [0.0, 90.0]]), 1.7)], [(0, 0, 2.5)], nousu=.13)
    valaistus(o, aurinko=7.4, korkeus=11, valotus=.80)
    maa_verkot(maa, -5, 5, -6, 27)                                                          # tarkka hanki poron reitin päähän asti: sen sorkat painuvat lumeen
    P = kuuset(maa, alue=(-70, 70, -14, 130), kiellot=[(.5, -5, 6.5)], linjat=[((.5, -5), (0, 16), 2.0), valotie(0, 2, 2.0, 60), valotie(0, 8, 2.4, 60)], lisat=[(-4.4, 7.4, 11), (4.6, 8.2, 12), (-3.9, 13, 12), (3.8, 15.5, 12.5), (-3.6, 21, 13)])
    Metsa(o, maa, P, np.where(P[:, 1] < 9.0, -np.inf, np.inf))
    y = np.linspace(-9, 70, 60)
    r = np.random.default_rng(5)
    for ra in [np.column_stack([k * .42 + .25 * np.sin(y * .13 + f) + .12 * np.sin(y * .5 + 2 * f), y]) for k, f in zip((-2.8, -1.6, 1.5, 2.6), r.uniform(0, 6, 4))]:
        o.hanki.jalki(HK.jono(ra, maa, .16))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (0, -.6), kumara=.24, takana=False)
    DE.nayttele(o, h, e, .35)
    import tuisku as Y
    to = Y.kavelija(o, maa, [(.30, 14.6), (.42, 17.5), (.62, 21.0), (1.0, 25.0)], [q for q in TU.puolet(1) if o.t0 - 2 < q < o.t1 + 6], o.t1 + 2.5, kamera=(0, 0), karvaa=30000, paa=0)      # sama isosarvinen puiden välisessä aukossa: se kävelee mäkeä ylös hänen edellään
    TU.tokan_valo(o, to, (-3, 10, 5), (0, 20, .8), 700)
    kulta(o, (1.0, 18.0, .9), o.t0 - 2, teho=12000, sade=3.0, vaim=90)
    HU.Huuru(o, h, vali=2.7, voima=1.4)
    valaise(o, h, 380, 36)
    k = o.sile(h.P["root"], 1.2)
    Kiteet(o, (0, 3, 2.5), (6, 9, 3), n=1800, putoa=.16)

    def kam(t, i):
        a = S_(t, o.t0 - 1, o.t1 + 1)
        return np.array([.62 - .25 * a, -5.3 + 1.0 * a, .42 + .10 * a]), np.array([.05, 8, 2.15 + .25 * a]), 28
    latvapoly(o, P[P[:, 1] >= 9.0], T("fis_huokaukset") + .58 * (T("kasvu_h") - T("fis_huokaukset")), kaukana=70.0, tiheys=1.4, vokseli=.4, nopeus=.7, maara=2.6)      # puuska tarttuu ylämäen lumisiin latvoihin ennen kuin se on hänen kohdallaan
    pyry(o, maa, kam, (-8.5, -3.3, -.5), verho=4.5, n=220000, valo=.60, koko=1.5, ala=(36, 44, 9))
    o.kamera(kam, None, keinu=.35)


def m13(o):
    """Kasvu: hän kiipeää metsänrajaa kohti. Edestä: valo hänen kasvoillaan kasvaa basson mukana."""
    maa = Maa([(np.array([[0.0, -60.0], [0.0, 30.0]]), 1.6)], [(0, 0, 2.0)], nousu=.16)
    valaistus(o, aurinko=3.6, korkeus=11)
    maa_verkot(maa, -6, 6, -16, 4)
    P = kuuset(maa, alue=(-70, 70, -130, 7), tiheys=.045, vapaa=1.4, kiellot=[(1, 5, 3.6)], linjat=[((.8, 6), (0, -8), 1.9)], lisat=[(-3.4, -7.0, 10), (3.9, -9.0, 11)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (0, -4.6), kumara=.34)
    ka = e.P()["head"] + np.array([.3, 1.1, -5.0])
    e.katso(ka, .7)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .5)
    h.ilmeile(o.ruudut, o.t, lambda t: {"vakava": .6 * (1 - S_(t, o.t0 + 3, o.t1)), "suru": .3 * (1 - S_(t, o.t0 + 2, o.t1 - 2)), "ilo": .35 * S_(t, o.t1 - 3, o.t1)})
    HU.Huuru(o, h, vali=1.9, voima=.55)
    b = DE.seuraa(o, h, (1.7, 3.6, 1.6), (0, 0, 1.4), 60, .9, (1.0, .58, .26), "Valo edestä")
    c = DE.seuraa(o, h, (-2.6, -2.4, 2.8), (0, 0, 1.2), 200, 1.6, (.55, .70, 1.0), "Reuna")
    AL.vain(o, (b, c), h.osat)
    DE._ei_heijastu(o)
    o.joka(lambda t, i: setattr(b.data, "energy", 10 + 26 * S_(t, T("kasvu_h"), T("kasvu_fis")) + 95 * S_(t, T("kasvu_fis"), o.t1)))
    k = o.sile(h.P["root"], .9)
    Kiteet(o, lambda t, i: k[min(i, len(k) - 1)] + [0, 0, 1], (4, 6, 2.6), n=2600, putoa=.3, tuuli=(-.8, -.9), varina=.05)

    def kam(t, i):
        p = k[min(i, len(k) - 1)]
        a = S_(t, o.t0 - .4, o.t1 + .4)
        return p + np.array([.95 - .7 * a, 3.6 - .9 * a, .55 - .15 * a]), p + np.array([0, 0, .16 + .22 * a]), 34
    latvapoly(o, P, o.t0 - 2.2, kaukana=60.0, silma=(1.0, 2.0), tiheys=1.3, vokseli=.4, nopeus=.7, lahin=9.0, maara=1.7)
    pyry(o, maa, kam, (-10.5, -4.0, -.45), verho=5.0, n=220000, valo=.60, koko=1.5, ala=(36, 44, 9))                                                     # sama vastatuuli kuin huipulla ja tukassa
    o.kamera(kam, 3.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)], keinu=.9)


class Laki(Maa):
    """Tunturin laki, jolta metsä laskee laaksoon ja nousee taas kaukana."""
    def __call__(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = Maa.__call__(self, x, np.minimum(y, 0) * .2) * S_(-y, -6, 4) + .25 * RA.kohina(x, y, 7, 3, 4) * S_(np.hypot(x, y), 3.5, 8)
        lasku = S_(np.hypot(x * .55, np.maximum(y, 0)), 4, 150)
        return z - 58 * lasku + 13 * RA.kohina(x, y, 120, 3, 15) * S_(y, 25, 190) + 34 * S_(y, 330, 900) * (1 + .5 * RA.kohina(x, y, 330, 2, 9))


def _laki(o, alue=(-420, 420, 9, 900), tiheys=.024, lisat=(), **k):
    maa = Laki([], [(0, 0, 3.0)])
    valaistus(o, **{**dict(korkeus=6.5, aurinko=9.0, koitto=((1.0, .46, .20), 2.0), teho=2.8), **k})
    m = m_hanki()

    def ruudukko(nimi, xs, ys, f, mat, pois=None):
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        n, q = X.shape
        a = np.arange(n * q).reshape(n, q)
        F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        if pois:
            cx, cy = X.ravel()[F].mean(1), Y.ravel()[F].mean(1)
            F = F[~((cx > pois[0]) & (cx < pois[1]) & (cy > pois[2]) & (cy < pois[3]))]
        Q.verkko(nimi, np.stack([X, Y, f(X, Y)], -1).reshape(-1, 3), F, mat, silea=True)
    NYKY.hanki = HK.Puuteri(NYKY, maa, m, -16, 16, -14, 22, .045)
    ruudukko("laakso", np.arange(-700, 701, 2.5), np.arange(-40, 1701, 2.5), maa, m, (-13.5, 13.5, -11.5, 19.5))
    tu = TU.Maa()                                                                       # Saana ja sen naapurit oikeasta korkeusmallista, ilman käyriä
    ruudukko("tunturit", np.arange(-7000, 7001, 25), np.arange(1650, 9500, 25), lambda x, y: tu._z(x + 700, y + 300) - tu.z0 - 45, TU.m_tunturi())
    P = kuuset(maa, alue=alue, tiheys=tiheys, vapaa=7.0, siemen=11, lisat=lisat)
    return maa, P


def myrsky(t):
    """Myrskyn voima 0..1 äänitteen voimakkuuden mukaan (RMS): ensin hiljaisuus, sitten jouset ja bassot kasvavat viidessä sekunnissa ennen kasvua (-33 -> -18 dB), taso kantaa koko kasvun ja nousee huippuun.
    Ensimmäiset viirut ja puuskat näkyvät siis jo huokausten loppupuolella, eikä voima hyppää missään leikkauksessa."""
    f, k = T("fis_huokaukset"), T("kasvu_h")
    a = f + .58 * (k - f)
    return float(M.pchip(np.array([a, f + .85 * (k - f), k, T("kasvu_fis"), T("huippu_tutti"), T("pasuunat"), T("H_sekstolit"), T("laukka")]), np.array([.0, .07, .20, .33, .50, .58, .80, 1.0]), np.array([np.clip(t, a, T("laukka"))]))[0])


def puuska(t):
    """Tuulenpuuskat ennen huippua: voima aaltoilee kahden tahdin välein, ja huipulla tuuli on jo tasainen."""
    return 1 - .35 * (1 - S_(t, T("kasvu_fis"), T("huippu_tutti"))) * (.5 + .5 * math.cos(2 * math.pi * (t - T("kasvu_h")) / (tahti(130) - tahti(128)) + math.pi))


def latvapoly(o, P, t0, kaukana=135.0, silma=(0.0, -6.0), tiheys=.50, vokseli=.5, nopeus=1.0, siemen=6, lahin=0.0, maara=1.0):
    """Lumi irtoaa puista sitä mukaa kuin tuuli yltyy: hyvin vähän huokausten lopussa, kaikista latvoista huipulla."""
    d = np.hypot(P[:, 0] - silma[0], P[:, 1] - silma[1])
    r, H_ = np.random.default_rng(siemen), []
    for i in np.flatnonzero((d < kaukana) & (d > lahin)):
        n = int((46 if d[i] < 50 else 22) * max(o.t1 - t0, 0) / 6.8) + 1
        q = np.sort(r.uniform(t0, o.t1, n))
        w = np.minimum(np.array([myrsky(x) for x in q]) * maara, 1)
        ok = r.random(n) < w
        q, w, n = q[ok], w[ok], int(ok.sum())
        if n:
            H_.append(np.column_stack([q, P[i, 0] + r.normal(0, .3, n), P[i, 1] + r.normal(0, .3, n), P[i, 2] + P[i, 3] * r.uniform(.55, 1.0, n), r.normal(-5, 1, n) * w * nopeus, r.normal(-2, .6, n) * w * nopeus, r.uniform(.2, 1.4, n) * nopeus, r.uniform(.9, 2.0, n) * (.35 + .65 * w) * (1 + d[i] / 130), r.uniform(1.0, 2.2, n)]))
    if H_:
        Pilvet(o, np.concatenate(H_), tiheys=tiheys, vokseli=vokseli, tuuli=(-7.5 * nopeus, -3.0 * nopeus), pyorre=.9)


SEKSTOLIT = [tahti(n + k / 4) for n in range(132, 134) for k in range(4)]                   # kuusi nopeaa säveltä jokaisella neljäsosalla


def sekstoli(t):
    """Jousten sekstolit näkyviin: jokainen neljäsosa on yksi puuska, joka heittää lumen ilmaan ja päästää irti."""
    return max([math.exp(-max(t - q, 0) / .16) * float(S_(t, q - .05, q + .03)) for q in SEKSTOLIT if q > T("H_sekstolit") - .1] or [0.0])


class Viirut(TU.Tuisku):
    """Tuisku, jonka lumilaatikko on siellä, minne kamera katsoo. TU.Tuisku olettaa kameran katsovan +y-suuntaan: vastakkaiseen suuntaan katsovassa kuvassa (m13) ei näkynyt yhtään viirua, ja siksi myrsky tuli yllätyksenä."""
    def __init__(self, o, maa, kam, koko=1.0, ala=None, **k):
        self.et = 1.0 if kam(o.t0, 0)[1][1] >= kam(o.t0, 0)[0][1] else -1.0
        super().__init__(o, _Peili(maa) if self.et < 0 else maa, self._peilaa(kam) if self.et < 0 else kam, **{**k, "tuuli": (k["tuuli"][0], self.et * k["tuuli"][1], k["tuuli"][2])})
        self.koko = self.koko * koko
        self.L = self.L if ala is None else np.array(ala, float)                         # pienempi laatikko = tiheämpi lumi lähellä kameraa
        if self.et < 0:
            self.ob.scale[1] = -1                                                       # lasketaan peilattuna y:n suhteen ja käännetään takaisin

    @staticmethod
    def _peilaa(kam):
        m = np.array([1.0, -1.0, 1.0])
        return lambda t, i: (np.asarray(kam(t, i)[0], float) * m, np.asarray(kam(t, i)[1], float) * m, kam(t, i)[2])


class _Peili:
    """Maa y-akselin suhteen peilattuna (Viirut)."""
    def __init__(self, maa):
        self.maa, self.z0 = maa, maa.z0

    def _z(self, x, y):
        return self.maa._z(x, -y)

    def __call__(self, x, y):
        return self.maa(x, -np.asarray(y, float))


def pyry(o, maa, kam, tuuli, verho=1.0, n=60000, valo=.30, peite=lambda t: 1.0, vari=(.80, .66, .66), edessa=1.0, ylhaalla=1.0, **k):
    """Päivänvalon pyry: viirut ja lumiverhot (tuisku.py), joiden voima on myrsky(t). ylhaalla < 1: verho ohenee kuvan yläreunaa kohti tähän osaan, joten kaukainen tunturi näkyy sen läpi."""
    import tuisku as Y
    Viirut(o, maa, kam, tuuli=tuuli, voima=lambda t: puuska(t) * myrsky(t) ** .8 * (.82 + .18 * (t < T("H_sekstolit"))) + .30 * sekstoli(t), n=n, valo=valo, maassa=1.5, **k)
    if verho:
        L = Y.Lumiverho(o, maa, kam, tuuli, lambda t: puuska(t) * myrsky(t) ** 1.3 * (.70 + .30 * (t < T("H_sekstolit"))) * peite(t) + .45 * sekstoli(t), verho, vari=vari, valo=.34)
        if edessa < 1:                                                                      # sakeassa pyryssä hänen edestään kiitävä verho harmaannuttaisi hänet välkkyen: siellä se on vielä ohuempi
            def ohenna(t, i):
                c, g = (np.asarray(q, float) for q in kam(t, i)[:2])
                ed = float((o.mies.P["root"][min(i, len(o.mies.P["root"]) - 1)] - c) @ (g - c) / np.linalg.norm(g - c))
                a = L.ob.data.attributes["al"].data
                q = np.empty(len(a), np.float32)
                a.foreach_get("value", q)
                a.foreach_set("value", q * np.repeat(edessa + (1 - edessa) * S_(L.d - ed, -.2, 1.0), 4).astype(np.float32))
                L.ob.data.update()
            o.joka(ohenna)
        if ylhaalla < 1:
            # verhon tasot ulottuvat 2,7 kertaa kuvan yli: kuvan alareunassa 1, yläreunassa ylhaalla
            w = np.array([(1 + ylhaalla) / 2 + (1 - ylhaalla) / .74 * q for q in (1, 1, -1, -1)], np.float32)
            def liuku(t, i):
                a = L.ob.data.attributes["al"].data
                q = np.empty(len(a), np.float32)
                a.foreach_get("value", q)
                a.foreach_set("value", q * np.tile(w, len(a) // 4))
                L.ob.data.update()
            o.joka(liuku)


def m14(o):
    """Huippu: metsä loppuu, ja maisema avautuu: Saana ja tuhannet lumiset puut. Yksi pitkä kuva, jossa myrsky nousee: ensin hanki savuaa, sitten latvat. Saana on kuvan aihe: se näkyy myrskyn läpi alusta loppuun (Niko 27.12.2026)."""
    lis = [(-13.5, 12, 11), (12.5, 10, 12), (-9.5, 19, 9), (16, 17, 11)]
    global USVA
    vanha, USVA = USVA, ((.19, .175, .235), 1 / 120.0)                                      # lentävä lumi on ilmassa jo leikkauksessa: laakso häipyy siihen, ja aurinko on pilven takana niin kuin edellisessä kuvassa
    maa, P = _laki(o, alue=(-420, 420, 26, 900), lisat=lis, aurinko=3.0)
    ei_pudotusta(o, maa, P)
    USVA = vanha
    nt = bpy.data.materials["Tunturi"].node_tree                                            # Saana on myrskypilven varjossa: sininen hahmo valoisaa taivasta vasten. Auringon valaisemana se oli taivaan värinen
    b_ = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    va = nt.nodes.new("ShaderNodeVectorMath")
    va.operation, va.inputs[1].default_value = "MULTIPLY", (.30, .38, .58)
    nt.links.new(b_.links[0].from_socket, va.inputs[0])
    nt.links.new(va.outputs[0], b_)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    su = math.pi - .1
    e = seisoo(o, h, maa, su, (0, 0), a=3.0, nop=.5, rauha=.4, syv=.14)
    t1, t2 = T("pasuunat"), T("H_sekstolit")
    o.hanki.jalki(HK.jono(np.column_stack([.1 * np.sin(np.linspace(0, 6, 30)), np.linspace(-13, -.4, 30)]), maa, .17, .155, .075, .60, .13))
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    yla = {"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.2, "neck02": 1.4, "neck03": 1.5, "head": 1.7}
    e.kaanna(yla, M.kierto_akselista(ax, -.11 * S_(o.t, t1 - .6, t1 + .6) * (1 - S_(o.t, t2 - .8, t2 + .6)) + .16 * S_(o.t, t2 - .6, o.t1)))        # rinta avautuu, sitten hän nojaa tuuleen
    e.kadet_irti()
    DE.nayttele(o, h, e, lambda t: .6 * (1 - S_(t, t1 - .5, t1 + .3)) + .4 * S_(t, t2, o.t1))
    HU.Huuru(o, h, vali=1.6, voima=1.5)
    valaise(o, h, 420, 40)
    k_ = P[:, 0] / np.maximum(P[:, 1] + 6, 1)
    latvapoly(o, P[(k_ < -.42) | (k_ > .22)], o.t0 - 2.2)                                                            # latvat savuavat jo leikkauksessa niin kuin edellisessä kuvassa
    Kiteet(o, (0, 4, 3), (9, 12, 4), n=2600, putoa=.15, tuuli=(-.6, -.3))

    def kam(t, i):
        a, b = S_(t, o.t0 - .5, t1 + 1.6), S_(t, t2 - 1.0, o.t1 + .6)
        return np.array([1.3 - 1.5 * a, -4.2 - 4.0 * a + 2.2 * b, 1.5 + 2.9 * a - 1.3 * b]), np.array([-.2 - .4 * a, 60, 1.0 - 11.5 * a + 3.0 * b]), 23
    # huipulla yhtä sakea kuin edellisen kuvan lopussa, siitä tasaisesti ylöspäin: laaja kuva tarvitsee saman verhon ja yhtä tiheät viirut kuin lähikuva
    pyry(o, maa, kam, (-13.0, -5.0, -.4), verho=5.0, n=260000, valo=.60, koko=1.6, ala=(40, 40, 9), vari=(.60, .62, .78), edessa=.22, ylhaalla=.12, peite=lambda t: 1.9 - 1.1 * float(S_(t, T("huippu_tutti"), T("H_sekstolit"))))
    o.joka(lambda t, i: setattr(o.s.view_settings, "exposure", o.valotus + .30 * float(S_(t, t2 + .6, o.t1))))      # lopussa vaalenee, mutta Saana ei katoa
    o.kamera(kam, None, keinu=.5)


def _aapa(o, lahi=(-9, 9, -8, 10), siemen=7, **k):
    """Tunturin reuna, josta metsä laskee aukealle: tokan laukka näkyy kaukana alhaalla. Aukea on y = 34..64, ja se on 7 metriä hänen alapuolellaan."""
    class Rinne(Maa):
        def __call__(self, x, y):
            x, y = np.asarray(x, float), np.asarray(y, float)
            return Maa.__call__(self, x, y) - 7.0 * S_(y, 3, 34) + 9.0 * S_(y, 68, 150)
    maa = Rinne([(np.array([[-150.0, 49.0], [150.0, 49.0]]), 15.0), (np.array([[0.0, -30.0], [0.0, 34.0]]), 1.0)], [(0, 0, 3.0)])
    valaistus(o, **{**dict(aurinko=9.5, koitto=((1.0, .48, .20), 1.9), korkeus=11, valotus=.80), **k})
    maa_verkot(maa, *lahi)
    lis = [(-6.4, 5.5, 11), (7.2, 7.0, 12), (-9.5, 14, 10), (11, 16, 11)]
    lis += [(18.8, 71.1, 10.4), (-6.9, 69.7, 9.5), (14.1, 66.9, 12.0), (34.2, 70.4, 9.4), (27.7, 70.8, 11.7)]      # aukean takareuna: näiden taakse tokka katoaa
    P = kuuset(maa, alue=(-150, 150, -20, 190), siemen=siemen, vapaa=1.5, kiellot=[(.5, -6.0, 5.0)], linjat=[((.5, -6.0), (x, 49), 2.2 + abs(x) * .05) for x in range(-34, 35, 6)] + [valotie(0, 0, 2.2)], lisat=lis)
    ei_pudotusta(o, maa, P)
    maa.P = P                                                                           # lauma kiertää nämä puut
    return maa


def _kaukana(o, maa, n=46, x0=-52, x1=8, y0=42, y1=59, siemen=12, kaarre=None, kamera=(0, -6), **k):
    """Tokka laukkaa aukean poikki vasemmalta oikealle. kaarre = hetki, jolloin johtaja säikähtää, ja säikähdys leviää porosta toiseen."""
    pa, la = ohi(o, maa.P, n, x0, x1, y0, y1, siemen=siemen, kaarre=kaarre, **k)
    to = TU.Tokka(o, maa, pa, laukka=la, kamera=kamera, turkki=0)
    o.joka(to.paivita)
    kaviopoly(o, to, vali=.16, koko=3.4, vokseli=.24, tiheys=1.5)
    tri = TU.isot(o.t0 - .3, o.t1, .4)
    valke = lambda t: .35 + .65 * max([w * math.exp(-max(t - q, 0) / .30) for q, w in tri if t >= q - .02] or [0])
    Kiteet(o, lambda t, i: [float(np.mean([q["X"][min(i, len(q["X"]) - 1), 0] for q in to.p])), 48, -4.0], (34, 12, 3.4), n=9000, koko=.010, putoa=.35, tuuli=(-.5, 0), valke=valke)      # triangeli: tokan nostattama lumi välähtää auringossa
    return to


def m16(o):
    """Triangeli ja laukka: myrsky väistyy kuin verho, ja kaukana alhaalla koko tokka laukkaa auringossa aukean poikki. Hän seisoo rinteen reunalla ja näkee sen."""
    maa = _aapa(o)
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (-.9, .4), a=3.4, nop=.6, rauha=.6)
    o.hanki.jalki(HK.jono(np.column_stack([-.9 + .1 * np.sin(np.linspace(0, 6, 30)), np.linspace(-13, 0, 30)]), maa, .17, .155, .075, .60, .13))      # hän on tullut metsästä samaan tapaan kuin huipulla (m14)
    to = _kaukana(o, maa)
    ke = np.array([[np.mean([q["X"][min(i, len(q["X"]) - 1), 0] for q in to.p]) * .5, -4.5, -48.0] for i in range(len(o.t))])
    e.katso(np.vstack([ke, ke[-1:]])[:e.n], .8)
    DE.nayttele(o, h, e, .25)
    HU.Huuru(o, h, vali=1.5, voima=1.5)
    valaise(o, h, 480, 40)

    def kam(t, i):
        a = S_(t, o.t0 - .3, o.t1 + .5)
        return np.array([.7 - .4 * a, -5.4 + .7 * a, 1.75 + .1 * a]), np.array([1.0 + 1.5 * a, 49, -3.4]), 33
    import tuisku as Y
    vo = lambda t: 1 - S_(t, o.t0 - .25, o.t0 + 1.5)
    TU.Tuisku(o, maa, kam, tuuli=(-11.0, -4.0, -.4), voima=lambda t: .34 + .6 * vo(t), n=80000, valo=.55, maassa=1.1)
    Y.Lumiverho(o, maa, kam, (-11.0, -4.0, -.4), vo, 1.25, vari=(.84, .68, .64), valo=.36)
    # triangeli: ilma hänen ympärillään täyttyy kiteistä, jotka välähtävät lyönneillä
    tri = TU.isot(o.t0 - .3, o.t1, .4)
    vk = lambda t: S_(t, o.t0 - .1, o.t0 + .5) * (.06 + .94 * max([w * math.exp(-max(t - q, 0) / .28) for q, w in tri if t >= q - .02] or [0]))
    Kiteet(o, lambda t, i: [float(kam(t, i)[0][0]) + .6, float(kam(t, i)[0][1]) + 7.5, float(kam(t, i)[0][2]) + .3], (7.0, 6.0, 3.0), n=9000, koko=.0021, putoa=.22, tuuli=(-.5, -.1), valke=vk, vari=(1.0, .84, .58), teho=19.0)
    o.kamera(kam, None, keinu=.8)


def m16a(o):
    """Hänen kasvonsa: hän seuraa tokkaa katseellaan, ja hetkeksi hänelle tulee hyvä olla."""
    maa = Maa(SUORA, [(0, 0, 3.0)])
    valaistus(o, aurinko=4.2, korkeus=12, valotus=.72)
    maa_verkot(maa, -6, 6, -12, 5)
    P = kuuset(maa, alue=(-60, 60, -110, 10), kiellot=[(.8, 2.2, 2.6)], linjat=[((.8, 2.2), (0, 0), 1.3)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (0, 0), a=1.2, rauha=.9)
    n1 = S_(o.t, o.t0 - .4, o.t1 + .3)[:, None]
    ka = e.P()["head"] + np.array([-1.0, -.35, -6.0]) * (1 - n1) + np.array([1.9, -.35, -6.0]) * n1
    e.katso(ka, .75)
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .25)
    h.ilmeile(o.ruudut, o.t, lambda t: {"hellyys": .8, "ilo": .10 + .24 * S_(t, o.t0, o.t0 + .9)})
    HU.Huuru(o, h, vali=1.6, voima=.6)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.9, 2.0, .6]), tuple(c), 22, .6, (1.0, .60, .28), "Kasvokulta"), N.valo(o.s, tuple(c + [-1.6, 1.4, .7]), tuple(c), 14, 1.8, (.50, .66, 1.0)), N.valo(o.s, tuple(c + [-.9, -1.9, 1.0]), tuple(c), 24, .8, (1.0, .62, .36)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    Kiteet(o, c + [0, -2, 0], (3, 4, 2), n=1100, koko=.0014, putoa=.16, tuuli=(-.3, 0))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.55 - .10 * S_(t, o.t0, o.t1), 1.66, .02]), k[min(i, len(k) - 1)] + np.array([.08, 0, .01]), 54), 2.0, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, .09, .03]), keinu=.35)


def m16b(o):
    """Puupuhaltimet: hän lähtee alas rinnettä niiden perään, askel kerrallaan syvässä lumessa. Kaukana tokka säikähtää, kaartaa poro kerrallaan metsän aukkoihin ja katoaa puiden taakse."""
    maa = _aapa(o, lahi=(-8, 8, -8, 12))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    b = [q for q in TU.puolet(2)]
    e = kahlaa(o, h, maa, TU.puolet(1), math.pi, (-.3, .2), syv=.24, kumara=.26, pituus=.86)
    DE.nayttele(o, h, e, .25)
    to = _kaukana(o, maa, n=38, x0=-30, x1=14, y0=43, y1=62.3, siemen=7, juoksu=0, kaarre=o.t0 + .45, vain=[1, 2, 3, 4, 7, 8, 11, 13, 14, 16, 17, 20, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35])
    HU.Huuru(o, h, vali=1.3, voima=1.5)
    valaise(o, h, 480, 40)
    k = o.sile(h.P["root"], 1.2)

    def kam(t, i):
        p, a = k[min(i, len(k) - 1)], S_(t, o.t0 - .3, o.t1 + .3)
        return np.array([1.15 - .3 * a, p[1] - 4.4 - .5 * a, p[2] + .75 + .1 * a]), np.array([4.0 + 3.0 * a, 49, -3.2]), 36
    TU.Tuisku(o, maa, kam, tuuli=(-6.0, -2.0, -.4), voima=.30, n=80000, valo=.55, maassa=1.1)
    # triangeli: ilma hänen ympärillään täyttyy kiteistä, jotka välähtävät lyönneillä
    tri = TU.isot(o.t0 - .3, o.t1, .4)
    vk = lambda t: S_(t, o.t0 - .1, o.t0 + .5) * (.06 + .94 * max([w * math.exp(-max(t - q, 0) / .28) for q, w in tri if t >= q - .02] or [0]))
    Kiteet(o, lambda t, i: [float(kam(t, i)[0][0]) + .6, float(kam(t, i)[0][1]) + 7.5, float(kam(t, i)[0][2]) + .3], (7.0, 6.0, 3.0), n=9000, koko=.0021, putoa=.22, tuuli=(-.5, -.1), valke=vk, vari=(1.0, .84, .58), teho=19.0)
    o.kamera(kam, None, keinu=.8)


def m17(o):
    """Fermaatti: laukka katkeaa kesken, ja kaikki seisoo. Ylhäältä: hänen yksinäiset jälkensä tulevat tokan leveän uran reunalle ja loppuvat siihen. Kiteet ovat pysähtyneet ilmaan."""
    maa = Maa([(np.array([[-40.0, 2.6], [8.0, 2.6], [40, 13]]), 3.6)], [(0, 0, 5)])
    valaistus(o, aurinko=10.0, korkeus=13, valotus=.6)
    maa_verkot(maa, -20, 20, -14, 14, tark=.055)
    P = kuuset(maa, alue=(-50, 50, -45, 45), siemen=7, vapaa=1.0)
    ei_pudotusta(o, maa, P)
    r, ra = np.random.default_rng(2), []
    x = np.linspace(-24, 24, 70)
    for j in range(17):                                                                     # jokainen poro omaa rataansa: tiheintä keskellä, ja radat risteävät
        y0 = 1.15 + 4.3 * r.beta(1.7, 1.9)
        ra.append(np.column_stack([x, y0 + r.uniform(.10, .30) * np.sin(x * r.uniform(.25, .5) + r.uniform(0, 6)) + r.normal(0, .012) * x + .030 * np.maximum(x + 1.0, 0) ** 1.75]))
    for j, q in enumerate(ra):
        o.hanki.jalki(HK.laukkajono(q, maa, .15, j))
    y = np.linspace(-16, -.35, 30)
    o.hanki.jalki(HK.jono(np.column_stack([-.030 * (y + .35) ** 2 * .25, y]), maa, .20, .155, .075, .66, .13))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = seisoo(o, h, maa, math.pi, (0, 0), a=1.0, nop=.3, rauha=.6, syv=.16)
    DE.nayttele(o, h, e, .3, kangas=False)
    valaise(o, h, 520, 40)
    seis = lambda t: o.t0
    Kiteet(o, (0, 0, 6.5), (9, 6, 5.5), n=5000, koko=.0030, putoa=.2, aika=seis, valke=lambda t: .9)
    o.kamera(lambda t, i: (np.array([.6, -1.2, 14.6 + .5 * S_(t, o.t0, o.t1 + 1)]), np.array([.9, .35, 0]), 27), None, keinu=.1)


def _katse_ymparille(o, h, maa, su):
    e = seisoo(o, h, maa, su, (0, 0), a=1.2, rauha=.8)
    P = e.P()
    R = M.Ry(np.array(su))
    s1 = S_(o.t, o.t0 + .8, o.t0 + 2.2)
    s2 = S_(o.t, o.t0 + 3.0, o.t0 + 4.6)
    ka = P["head"] + (R @ np.array([1.6, 0, 3.0])) * (1 - s1)[:, None] + (R @ np.array([-1.5, .1, 3.0])) * (s1 - s2)[:, None] + (R @ np.array([.1, -.9, 3.0])) * s2[:, None]
    e.katso(ka, .85)
    e.katse(ka, 1.0)
    return e


def m18(o):
    """Hiljainen lautanen: kiteet lähtevät yhtä aikaa hitaasti putoamaan. Huilu ja fagotti: hän katsoo ympärilleen, ensin toiselle puolelle, sitten toiselle."""
    maa = Maa(SUORA, [(0, 0, 5)])
    valaistus(o, aurinko=7.0)
    maa_verkot(maa, -6, 6, -4, 9)
    P = kuuset(maa, alue=(-60, 60, -10, 110), kiellot=[(0, -2.4, 3.0)], linjat=[((0, -2.4), (0, 0), 1.6)], lisat=[(-4.4, 6.0, 12), (3.9, 7.5, 12.5)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    e = _katse_ymparille(o, h, maa, .15)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"ilo": .5 * (1 - S_(t, o.t0 + .2, o.t0 + 1.8)), "suru": .8 * S_(t, o.t0 + 1.2, o.t0 + 4.2), "vakava": .3})
    HU.Huuru(o, h, vali=2.6, voima=.7)
    c = h.P["head"].mean(0)
    v = (N.valo(o.s, tuple(c + [1.7, 1.9, .8]), tuple(c), 90, .9, (1.0, .58, .28)), N.valo(o.s, tuple(c + [-1.4, -1.7, .7]), tuple(c), 26, 1.7, (.52, .70, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    aika = lambda t: o.t0 + max(0, t - o.t0) * S_(t, o.t0, o.t0 + 1.2)
    Kiteet(o, c + [0, 1.2, .4], (3.2, 4.0, 2.2), n=2600, koko=.0020, putoa=.32, tuuli=(.05, 0), aika=aika, valke=lambda t: .9 * (1 - .75 * S_(t, o.t0 + .5, o.t0 + 4)))
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.35 - .25 * S_(t, o.t0, o.t1), -2.05 + .25 * S_(t, o.t0, o.t1), -.02]), k[min(i, len(k) - 1)] + np.array([0, 0, .0]), 50), 2.4, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, -.09, .04]), keinu=.3)


def m19(o):
    """Sellot: hän kävelee takaisin omia jälkiään, aurinko selän takana. Pitkä varjo edellä."""
    maa = Maa([(np.array([[0.0, -40.0], [0.0, 60.0]]), 1.6)], [(0, 0, 2.5)])
    valaistus(o, aurinko=11.0, korkeus=9.0, valotus=.85, koitto=((1.0, .46, .18), 2.2))
    bpy.data.objects["Aurinko"].rotation_euler[2] = math.radians(-14)                       # aurinko suoraan polun päässä
    maa_verkot(maa, -6, 6, -7, 15, jako=4)
    P = kuuset(maa, alue=(-70, 70, -12, 130), kiellot=[(.8, -5.5, 3.2)], linjat=[((.8, -5.5), (0, 25), 2.2)], lisat=[(-3.7, 2.4, 12), (3.9, 4.6, 12.5), (-3.8, 10.5, 12), (4.0, 13, 13)])
    ei_pudotusta(o, maa, P)
    o.hanki.jalki(HK.jono(np.column_stack([.05 + .10 * np.sin(np.linspace(0, 7, 40)), np.linspace(-8, 16, 40)]), maa, .24, .155, .075, .62, .13))
    h = H.Ihminen("aikuinen", 1, asu="jaa", nimi="Kullervo")
    e = paa_painuksissa(kahlaa(o, h, maa, TU.puolet(1), 0.0, (0, 4.2), kumara=.28), h, "104_02")
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .8})
    HU.Huuru(o, h, vali=2.1, voima=1.5)
    y = np.linspace(-6.8, -.75, 40)
    py = pyora_lumessa(o, maa, -.801, .428, math.pi + .85, .085, np.column_stack([1.15 - .80 * S_(y, -3.4, -.4) + .05 * np.sin(y * 1.3), y]))      # pyörä odottaa siinä, mihin hän sen työnsi: ura tulee etualalta sen luo
    c = DE.seuraa(o, h, (-1.8, -3.4, 2.2), (0, 0, 1.2), 60, 2.0, (.52, .70, 1.0), "Taivasvalo")
    AL.vain(o, (c,), [*h.osat, *py.osat])
    DE._ei_heijastu(o)
    Kiteet(o, (0, 3, 2), (5, 8, 2.6), n=2200, putoa=.22)
    o.kamera(lambda t, i: (np.array([.85 - .3 * S_(t, o.t0, o.t1), -4.4, .75]), np.array([0, 6, 1.45]), 32), None, keinu=.3)


def m19b(o):
    """Kaksi huokausta: hartiat laskevat, kaksi huurua."""
    maa = Maa(SUORA, [(0, 0, 4)])
    valaistus(o, aurinko=9.0)
    maa_verkot(maa, -6, 6, -4, 9)
    P = kuuset(maa, alue=(-60, 60, -10, 110), siemen=6, kiellot=[(0, -2.4, 3.0)], linjat=[((0, -2.4), (0, 0), 1.6)])
    ei_pudotusta(o, maa, P)
    h = H.Ihminen("aikuinen", 2, asu="jaa", nimi="Kullervo")
    su = -.45
    e = paa_painuksissa(seisoo(o, h, maa, su, (0, 0), a=2.2, rauha=.9), h, "77_02")
    hu = [T("huokaus_a"), T("huokaus_b")]
    n = sum(S_(o.t, t - .28, t) * np.exp(-np.clip(o.t - t, 0, None) / .9) for t in hu)
    va = sum(S_(o.t, t, t + 1.0) for t in hu) * .5
    ax = np.tile(M.Ry(np.array(su)) @ np.array([1.0, 0, 0]), (e.n, 1))
    e.kaanna({"spine03": .4, "spine02": .7, "spine01": 1, "clavicle.L": 1, "clavicle.R": 1, "shoulder01.L": 1, "shoulder01.R": 1, "neck01": 1.3, "neck02": 1.6, "neck03": 1.8, "head": 2.0}, M.kierto_akselista(ax, -.055 * n + .13 * va))
    ka = e.P()["head"] + (M.Ry(np.array(su)) @ np.array([.2, -1.0, 2.0]))
    e.katse(ka, 1.0)
    DE.nayttele(o, h, e, .3)
    h.ilmeile(o.ruudut, o.t, lambda t: {"suru": .9, "hapea": .3})
    c = h.P["head"].mean(0)
    su_ = h.P["oris05"] if "oris05" in h.P else h.P["head"]
    d = N.C @ (M.Ry(np.array(su)) @ np.array([0, -.12, 1.0]))
    H_ = []
    for t in hu:
        p = su_[int(np.clip(round((t - o.t0) * N.FPS), 0, len(su_) - 1))]
        for j in range(13):
            H_.append((t + .045 * j, *(p + d * .05), *(d * (1.05 - .05 * j) + [.03 * math.sin(j * 2), 0, .03 * math.cos(j * 3)]), .045 + .004 * j, 2.0))
    Pilvet(o, H_, tiheys=2.2, vokseli=.022, pyorre=.05, vajoaa=-.07, tuuli=(.05, .02))
    v = (N.valo(o.s, tuple(c + [1.7, 1.9, .8]), tuple(c), 90, .9, (1.0, .58, .28)), N.valo(o.s, tuple(c + [-1.4, -1.7, .7]), tuple(c), 24, 1.7, (.52, .70, 1.0)))
    AL.vain(o, v, h.osat)
    DE._ei_heijastu(o)
    k = o.sile(h.P["head"], 1.4)
    Kiteet(o, c + [0, 1.2, .2], (3, 4, 2), n=900, koko=.0014, putoa=.2)
    o.kamera(lambda t, i: (k[min(i, len(k) - 1)] + np.array([.25 - .1 * S_(t, o.t0, o.t1), -1.75, .0]), k[min(i, len(k) - 1)] + np.array([.10, 0, -.02]), 52), 2.2, lambda t, i: h.P["head"][min(i, len(h.P["head"]) - 1)] + np.array([0, -.09, .04]), keinu=.25)


def m20(o):
    """Nikottelu: pyörä on juuttunut hankeen. Takapyörä sutii joka purskauksella, lumi lentää ja pyörä vajoaa syvemmälle. Viides purskaus on jo lähikuvassa (m20b), jossa ketju katkeaa."""
    import ajo as A
    import pyora as PY
    maa = Maa([], [], tiet=[(np.array([[-60.0, -1.1], [60.0, -1.1]]), 3.3)], tz=0.0)
    valaistus(o, aurinko=5.0, valotus=.8)
    maa_verkot(maa, -6, 9, -4, 7, jako=4)
    P = kuuset(maa, alue=(-60, 60, -10, 110), siemen=6, kiellot=[(-.6, -3.0, 3.2)], linjat=[((-.6, -3), (0, 0), 1.7), valotie(0, 0, 2.6)], lisat=[(-4.4, 5.6, 11.5), (3.4, 6.2, 12)])
    ei_pudotusta(o, maa, P)
    pu = [tahti(150 + .5 * k) for k in range(7)]
    t = o.t
    ph = sum(.42 * S_(t, q - .10, q + .13) for q in pu)
    s_ = ph * 2 * np.pi * A.R_PYORA * A.VALITYS
    th = 2 * np.pi * (ph + .05)
    x = .10 * sum(S_(t, q, q + .18) - .75 * S_(t, q + .2, q + .55) for q in pu)                                              # nytkähtää, valahtaa takaisin
    n = len(t)
    h = H.Ihminen("aikuinen", 1, asu="pyora", nimi="Kullervo")
    m = A.Mitat(h.luut, h.pohja)
    up = .115
    ku = sum(S_(t, q, q + .2) for q in pu) / 7                                              # kuoppa syvenee sutaisu sutaisulta, ja takapyörä vajoaa sen mukana
    X = np.stack([x, -up - .050 * ku, 0 * x], 1)
    ny = sum(np.exp(-np.clip(t - q, 0, None) / .14) * (t >= q - .03) for q in pu)
    e = A.Ajo(h.luut, t, th, s_, X, np.full(n, math.pi / 2), kallistus=.05 * np.sin(np.pi * np.interp(t, pu, np.arange(7))), nousu=.045 * ku, ohjaus=.10 * np.sin(np.pi * np.interp(t, pu, np.arange(7)) + .5), seisoo=.9 - .35 * S_(t, pu[6] + .05, pu[6] + .5), kumara=.8, mitat=m)
    w = S_(t, pu[6] + .22, pu[6] + .75)
    e.katso(np.stack([X[:, 0] - .25, np.full(n, .15), np.full(n, .25)], 1), .8 * w)                  # katse putoaa ketjuun
    p = PY.Pyora(m)
    p.dynamo = 0
    p.esita(o, e, o.ruudut)
    jl = HK.pyoran_jaljet(e.X, e.B, e.ohjaus, lambda i: .26 + .30 * ku[i] if ku[i] > .02 else 0)
    y = np.linspace(-6.2, -1.0, 40)
    ky = lambda y: 1.05 * S_(-y, .8, 4.6) + .06 * np.sin(y * 1.6) * S_(-y, .9, 2.0)               # loiva kaarre, joka näkyy pyörän takana
    o.hanki.jalki(HK.tulojalki(maa, np.column_stack([y, ky(y)]), jl))
    o.hanki.jalki(HK.jono(np.column_stack([y + .85, ky(y + .85) + .50]), maa, .13, .155, .075, .62, .12))      # hän talutti pyörän tähän
    o.hanki.lisaa(jl)
    o.hanki.lisaa(HK.kasautuu(jl, lambda i: ku[i], (.075, .22, .13)))                            # lennähtänyt lumi kuopan takana
    o.hanki.lisaa(HK.kengat(h, e, n))
    DE.nayttele(o, h, e, .3, True, 34)
    HU.Huuru(o, h, vali=1.0, voima=1.2)
    valaise(o, h, 420, 60, p.osat)
    r, H_ = np.random.default_rng(3), []
    for k, q in enumerate(pu):
        xx = float(np.interp(q, t, x)) - .52
        for _ in range(60):
            u = r.uniform(.2, 1)
            H_.append((q + r.uniform(0, .20), xx + r.normal(-.05, .05), r.normal(0, .05), .05, -4.2 * u, r.normal(0, .5), 3.0 * u * r.uniform(.4, 1), r.uniform(.05, .15), r.uniform(.5, 1.3)))
    Pilvet(o, H_, tiheys=2.4, vokseli=.05, pyorre=.12, vajoaa=.9)
    lo = Q.Lohkareet("lumilohkareet", TU.lumipala(), 4, lumi=True)
    for q in pu:
        lo.isku(q, (float(np.interp(q, t, x)) - .55, 0, .04), (-.8, 0, .6), 320, 4.4, .005, .35, ala=.05)
    lo.valmis()
    o.joka(lambda q, i: lo.paivita(q))
    Kiteet(o, (0, 2, 1.6), (4, 5, 2), n=1200, putoa=.2)

    loppu = LOPPU                                                                            # kamera kulkee samaa vauhtia kuin silloin, kun otos jatkui muistoon asti

    def kam(q, i):
        a = S_(q, o.t0 - .3, loppu)
        return np.array([-1.75 + .5 * a, -3.05, 1.42 + .08 * a]), np.array([-.22 + .30 * a, 0, .70 + .05 * a - .05 * S_(q, pu[6] + .1, loppu)]), 27      # ylempää: rengasura ja sutaisujen kuoppa näkyvät
    o.kamera(kam, None, keinu=.8)


def m20b(o):
    """Ketju katkeaa. Matalalta lumen rajasta: eturatas, kampi, kenkä ja ketju. Purskauksella takapyörä vielä sutii, sitten hän painaa koko painollaan, ja puupuhaltimien iskulla (152 1/2) ketju poikki: päät sinkoavat, jalka putoaa pohjaan, ketju valahtaa hangelle.
    Viimeisellä purskauksella poljin vain heilahtaa tyhjää. Päivä sammuu mustaan, josta pysäkki alkaa."""
    import ajo as A
    import pyora as PY
    maa = Maa([], [], tiet=[(np.array([[-60.0, -1.1], [60.0, -1.1]]), 3.3)], tz=0.0)
    valaistus(o, aurinko=5.0, valotus=.8)
    maa_verkot(maa, -6, 9, -4, 7, jako=4)
    P = kuuset(maa, alue=(-60, 60, -10, 110), siemen=6, kiellot=[(-.6, -3.0, 3.2)], linjat=[((-.6, -3), (0, 0), 1.7), valotie(0, 0, 2.6)], lisat=[(-4.4, 5.6, 11.5), (3.4, 6.2, 12)])
    ei_pudotusta(o, maa, P)
    a, k, l = tahti(152), tahti(152.5), tahti(153)                                           # purskaus, katkeaminen, viimeinen purskaus
    t, n = o.t, len(o.t)
    # oikea kampi asteina ylhäältä eteenpäin: nytkähtää purskauksella, puristuu kohti iskua, putoaa pohjaan, heilahtaa tyhjää
    veto = 18 + 34 * S_(t, a - .10, a + .13) + 20 * S_(t, a + .25, k) ** 1.5
    u = np.clip(t - k, 0, None)
    w = np.clip(t - l, 0, None)
    putoaa = 108 * (1 - np.exp(-(u / .085) ** 2)) + 9 * np.sin(u * 17) * np.exp(-u / .16) * (u > .12) - 26 * np.sin(np.pi * np.clip(w / .55, 0, 1)) ** 2
    th = np.radians(veto + putoaa) - np.pi
    s_ = np.radians(veto) * A.R_PYORA * A.VALITYS                                             # takapyörä kulkee ketjun mukana, katkenneen jälkeen se seisoo
    up = .10
    x = .05 * (S_(t, a, a + .18) - .75 * S_(t, a + .2, a + .5)) + .015 * S_(t, k, k + .08)
    h = H.Ihminen("aikuinen", 1, asu="pyora", nimi="Kullervo")
    m = A.Mitat(h.luut, h.pohja)
    e = A.Ajo(h.luut, t, th, s_, np.stack([x, np.full(n, -up), 0 * x], 1), np.full(n, math.pi / 2), seisoo=.9 - .35 * S_(t, k + .02, k + .4), kumara=.8, mitat=m)
    p = PY.Pyora(m)
    p.dynamo = 0
    p.katkaise(k, t, e.kampi, up)
    p.lenkin_vyotaro = .94 if PY.TARKKA else .55
    p.ketju.data.materials[0] = PY._aine("Ketju lahella", (.035, .032, .030), .42, .6)
    putoava = p.ketju_poikki

    def lumella(q):
        """Pudonnut ketju lepää hangen todellisella pinnalla (renkaan ura ja sen reuna), ei uppoa siihen."""
        po = putoava(q)
        if po is None:
            return None
        c, dx = o.hanki.co, float(np.interp(q, t, x))
        c = c[(np.abs(c[:, 0]) < 1.0) & (np.abs(c[:, 1] + .1) < .35)]
        X = po[0].copy()
        d = np.hypot(X[:, 2:3] + dx - c[:, 0], X[:, 0:1] - c[:, 1])
        X[:, 1] = np.maximum(X[:, 1], M.gauss(np.maximum(np.where(d < .025, c[:, 2], -9).max(1), c[d.argmin(1), 2])[:, None], 1.5)[:, 0] + up + .003)
        return X, PY.lenkin_suunta(X)
    p.ketju_poikki = lumella
    p.esita(o, e, o.ruudut)
    jl = HK.pyoran_jaljet(e.X, e.B, e.ohjaus)
    y = np.linspace(-2.9, -1.0, 24)
    o.hanki.jalki(HK.tulojalki(maa, np.column_stack([y, 0 * y]), jl))
    o.hanki.lisaa(jl)
    o.hanki.lisaa(HK.kengat(h, e, n))
    DE.nayttele(o, h, e, .3, True, 34)
    valaise(o, h, 420, 60, p.osat)
    b = N.valo(o.s, (-.75, -1.3, .75), (-.12, 0, .15), 9, .5, (1.0, .80, .60), "Ketjun valo")     # lämmin kiilto ketjuun ja rattaaseen, ei lumeen
    AL.vain(o, (b,), [*h.osat, *p.osat])
    r, H_ = np.random.default_rng(3), []
    for _ in range(60):
        q = r.uniform(.2, 1)
        H_.append((a + r.uniform(0, .20), -.52 + r.normal(-.05, .05), r.normal(0, .05), .05, -4.2 * q, r.normal(0, .5), 3.0 * q * r.uniform(.4, 1), r.uniform(.05, .15), r.uniform(.5, 1.3)))
    for _ in range(26):                                                                     # ketju osuu lumeen
        H_.append((k + .20 + r.uniform(0, .14), r.uniform(-.36, .10), -.05 + r.normal(0, .02), .01, r.normal(0, .25), r.normal(-.15, .2), r.uniform(.2, .8), r.uniform(.012, .035), r.uniform(.3, .7)))
    Pilvet(o, H_, tiheys=2.0, vokseli=.022, pyorre=.10, vajoaa=.9)
    Kiteet(o, (0, 1, .8), (2, 3, 1), n=500, putoa=.2)

    def kam(q, i):
        z = S_(q, k + .1, o.t1)
        return np.array([.10 - .06 * z, -1.16, .30]), np.array([-.13 - .03 * z, 0, .175 - .045 * z]), 43
    ve = o.valotus
    o.joka(lambda q, i: setattr(o.s.view_settings, "exposure", ve - 11.0 * float(S_(q, max(l + .40, o.t1 - 1.2), o.t1 - .08)) ** 1.6))      # päivä sammuu mustaan
    o.kamera(kam, 5.6, lambda q, i: np.array([-.12, -.05, .15]), keinu=.35)


import saumat as SA                                                                  # noqa: E402

LISTA = [("s02", T("silta"), SA.s02), ("m01", irrotus("pysahdys_1"), m01), ("m02", T("torvi"), m02), ("m02b", T("torvi_painuu"), m02b), ("m03", T("torvi_nousu"), m03), ("m03b", T("torvi_huippu"), m03b), ("m04", T("torvi_painot"), m04), ("m05", T("pysahdys_2"), m05),
         ("m06", T("isku_h") - .35, m06), ("m07", T("viulut_syoksy"), m07), ("m07b", tahti(93), m07b), ("m08", T("kaiku_torvesta"), m08), ("m08b", T("kaiku_ylempana"), m08b), ("m09", T("isku_2") - .05, m09), ("m09b", T("kolme_aksenttia") - .1, m09b), ("m09c", T("jankutus"), m09c),
         ("m10", T("valike"), m10), ("m11", T("isku_3") - .30, m11), ("m12", T("fis_huokaukset"), m12), ("m13", T("kasvu_h"), m13), ("m14", T("huippu_tutti"), m14),
         ("m16", T("laukka"), m16), ("m16a", tahti(136), m16a), ("m16b", T("laukka_puupuhaltimet"), m16b), ("m17", irrotus("fermaatti"), m17), ("m18", T("lautanen_hiljaa"), m18), ("m19", T("I_sellot"), m19), ("m19b", T("huokaus_a") - .30, m19b), ("m20", T("nikottelu") - .08, m20), ("m20b", tahti(152) - .08, m20b)]
LOPPU = T("muisto_huilu")


def otokset():
    r = lambda x: round(x * N.FPS) / N.FPS
    t = [r(a) for _, a, _ in LISTA] + [r(LOPPU)]
    return [(n, t[i], t[i + 1], f) for i, (n, _, f) in enumerate(LISTA)]
