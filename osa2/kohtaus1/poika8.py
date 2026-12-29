"""Kullervo noin kahdeksanvuotiaana. Malli maalauksista (KUVA.md): laiha ja pitkäraajainen, lyhyt vaalennut tukka, polviin kääritty lahje, paljaat jalat.
Pellavapaita on housuissa niin kuin Halosen Poika rannalla -kuvassa (27.12.2026 asti se oli kankaana laskettu pitkä paita, joka pullisti olkapäät, pussitti takamuksen ja repesi).
Laskokset muotoillaan kerran, kun hahmo rakennetaan (muotoile, pari sekuntia), ja paita kulkee sen jälkeen luuston mukana kuten housut. Kangasta ei lasketa missään, joten paita ei voi revetä, jäädä jumiin eikä valua käsivarren läpi. Iho paidan ja housujen alla on poistettu."""
import math
import pathlib
import sys

import bpy
import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/koe"), str(J / "elokuva")]
import hahmo as H
import keho as K
import liike as M
import poika as PO
import puukko as PU
import solmut

C, NIMI = H.C, "poika8"
import poika8_muoto                                                                  # noqa: E402,F401
LAHJE, HIHA, VYO = .235, .62, .795                                                        # lahkeen suu (osuus pituudesta), hihan pituus (osuus käsivarresta), housujen vyötärö (m lepoasennossa)
KULMAT = "eyebrows/eyebrow001/eyebrow001"
AKSELI = .012                                                                             # vartalon pystyakselin syvyys (m)
H.ASUT[NIMI] = dict(H.ASUT["lapsi"], reppu=0, lahje=-9, vaatteet=[("sarkahousut", H.VAATE / "pants01_cc0/clothes/toigo_wool_pants", "Pants_wool.png", None, {}), ("paita", H.VAATE / "shirts02_ccby/clothes/elvs_male_boho_top1", "bohotop1.png", None, {})])


def tukka(siemen=8, n=17000, m=7):
    """Lyhyeksi leikattu, vähän epätasainen tukka: juuret I osan lapsen päänahasta, sama verkko, pituus 2-4 cm, kammattu otsalle."""
    f = K.KEHO / f"hius_{NIMI}.npz"; a, b = K.lue_keho("lapsi")["v"][:K.VARTALO_N], K.lue_keho(NIMI)["v"][:K.VARTALO_N]; h = np.load(K.KEHO / "hius_lapsi.npz"); S = h["S"]; r = np.random.default_rng(siemen)
    paa = np.flatnonzero(a[:, 1] > S[:, 0, 1].min() - .02); i = paa[np.array([np.argmin(((a[paa] - q) ** 2).sum(1)) for q in S[:, 0]])]; pa, pb = a[paa], b[paa]; sk = np.ptp(pb[:, 0]) / np.ptp(pa[:, 0]); juuri = b[i] + (S[:, 0] - a[i]) * sk
    kes = juuri.mean(0) - [0, .02, .0]; nor = juuri - kes; nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    laki = np.array([juuri[:, 0].mean(), juuri[:, 1].max(), np.percentile(juuri[:, 2], 22)]); kampa = juuri - laki; kampa -= nor * (kampa * nor).sum(1, keepdims=True); kampa /= np.linalg.norm(kampa, axis=1, keepdims=True) + 1e-6      # pyörteestä poispäin
    tupsu = np.argmin(((juuri[:, None] - juuri[r.integers(0, len(juuri), 420)][None]) ** 2).sum(-1), 1); hajo = r.normal(0, .52, (420, 3))[tupsu] + r.normal(0, .16, (len(juuri), 3)); kork = np.clip((juuri[:, 1] - juuri[:, 1].min()) / np.ptp(juuri[:, 1]), 0, 1)
    reuna = np.clip((kork - .10) / .35, 0, 1); pit = (.004 + .026 * reuna) * r.uniform(.6, 1.25, 420)[tupsu] * r.uniform(.8, 1.2, len(juuri)); d = nor * .46 + kampa * .80 + hajo * .50; d /= np.linalg.norm(d, axis=1, keepdims=True); P = [juuri - nor * .001]
    for k in range(1, m): d = d + kampa * .16 - nor * .10; d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(P[-1] + d * (pit / (m - 1))[:, None])
    S, sav = np.stack(P, 1), np.clip(.5 * r.random(420)[tupsu] + .5 * r.random(len(juuri)), 0, 1); x, y, z = np.abs(juuri[:, 0]), juuri[:, 1], juuri[:, 2]
    yla = (y >= 1.278) & (z > .012) & (z < .074); al = S[..., 1].min(1); ra = np.where(z > .056, 1.262, 1.273) + .013 * r.random(420)[tupsu] + .004 * r.random(len(juuri)); k_ = np.where(yla & (al < ra), np.clip((y - ra) / np.maximum(y - al, 1e-4), .2, 1), 1.0); S = S[:, :1] + (S - S[:, :1]) * k_[:, None, None]      # korvan yllä tukka ulottuu korvan yläreunaan muttei sen päälle
    korvalla = (x > .0724) & (y < 1.278) & (z > .010) | ((np.abs(S[..., 0]) > .062) & (S[..., 1] > 1.222) & (S[..., 1] < 1.267) & (S[..., 2] > .018) & (S[..., 2] < .062)).any(1); S, sav = S[~korvalla], sav[~korvalla]      # yksikään hius ei kasva korvassa eikä valu sen päälle (mitattu korvan paikasta)
    np.savez(f, S=S.astype(np.float32), sav=sav.astype(np.float32))


def m_pellavatukka():
    """Auringon vaalentama tukka: kuultaa valoa läpi, joten vastavalossa reuna hehkuu."""
    m, s, ulos = PO.uusi("Pellavatukka"); v = s.vari(s.attr("sav", "Fac"), (.93, .74, .44), (1.0, .93, .72)); v = s.vari(s.ala(s.attr("kohta", "Fac"), .0, .35), s.v("MULTIPLY", v, (.80, .72, .62)), v)
    return oikea_hius(m, s, ulos, .075, .50)


def oikea_hius(m, s, ulos, melaniini, puna):
    """Hiuksen valo Blenderin valmiista mallista (Principled Hair, Chiang ym. 2016): valo heijastuu hiuksen pinnasta, kulkee sen läpi ja siroaa hiuksesta toiseen, joten vastavalossa reuna hehkuu omaa väriään. Väri tulee pigmentin määrästä niin kuin oikeasti (vaalea noin 0,1-0,25), ei maalista."""
    b = s.n("ShaderNodeBsdfHairPrincipled", {}); b = b.node if hasattr(b, "node") else b; b.model, b.parametrization = "CHIANG", "MELANIN"; a = {i.name: i for i in b.inputs}
    a["Melanin"].default_value, a["Melanin Redness"].default_value, a["Roughness"].default_value, a["Radial Roughness"].default_value, a["Random Color"].default_value, a["Random Roughness"].default_value = melaniini, puna, .32, .45, .35, .15
    m.node_tree.links.new(b.outputs[0], ulos.inputs[0]); return m


def m_paita():
    """Kulunut pellava: laskosten pohjat ovat vähän tummemmat (attribuutti laskos), joten poimut näkyvät myös tasaisessa valossa niin kuin maalauksissa."""
    m, s, ulos = PO.uusi("Pellava"); v = s.vari(s.ala(s.kohina(s.attr("lepo"), 9, 3, .5), .3, .7), (.78, .72, .60), (.86, .81, .70)); v = s.vari(s.ala(s.attr("laskos", "Fac"), .0001, .0034), v, s.v("MULTIPLY", v, (.66, .65, .66)))
    v = s.vari(s.n("ShaderNodeNewGeometry", ulos="Backfacing"), v, s.v("MULTIPLY", v, (.40, .37, .34))); b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .92, "Specular IOR Level": .15, "Sheen Weight": .12})
    s.t.links.new(s.n("ShaderNodeMixShader", {0: .16, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})}).outputs[0], ulos.inputs[0]); return m


class Poika8(H.Ihminen):
    def __init__(self):
        tukka(); super().__init__(NIMI, nimi="Poika", asu=NIMI)
        for ob in self.vaatteet:
            if ob.name.endswith("paita"): m = m_paita()
            elif ob.name.endswith("housut"): m = PO.m_pellava("Sarka", (.115, .095, .085), (.060, .050, .048), 0)
            else: continue
            ob.data.materials[0] = m; self.materiaalit[ob.name.split("_")[1]] = m
        self.paita = next(o for o in self.vaatteet if o.name.endswith("paita")); self.hius.data.materials[0] = m_pellavatukka(); [setattr(q.inputs['Material'], 'default_value', self.hius.data.materials[0]) for q in self.hius.modifiers['Kayrat'].node_group.nodes if q.bl_idname == 'GeometryNodeSetMaterial']
        self._rinta_sisaan(); self._kasvojen_pinta(); self._kuultava_iho(); self.muotoile(); self._puukko_vyolle()

    def _puukko_vyolle(self):
        """Nahkavyö housujen vyötäröllä, ja siitä riippuu isän puukko (malli, paikka ja heilunta: puukko.py). Vyö taipuu housujen mukana. Kun puukko on kadoksissa, kahva ja hela ovat piilossa ja tyhjä tuppi jää (tyhjenna)."""
        import paikat as Q
        ob = next(o for o in self.vaatteet if o.name.endswith("housut")); n = len(ob.data.vertices); co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("co", co); v = co.reshape(-1, 3).astype(float) @ C; ku, r = np.arctan2(v[:, 0], v[:, 2] - AKSELI), np.hypot(v[:, 0], v[:, 2] - AKSELI)
        def sade(k, y, dk=.14, dy=.014): q = (np.abs((ku - k + np.pi) % (2 * np.pi) - np.pi) < dk) & (np.abs(v[:, 1] - y) < dy); return float(r[q].max()) if q.any() else np.nan
        nahka, q, ul = PO.uusi("Vyönahka"); b = q.n("ShaderNodeBsdfPrincipled", {"Base Color": q.vari(q.ala(q.kohina(q.n("ShaderNodeTexCoord", ulos="Object"), 46, 4, .6), .3, .7), (.050, .034, .025), (.112, .074, .050)), "Roughness": .62, "Specular IOR Level": .3}); q.t.links.new(b.outputs[0], ul.inputs[0])
        ryhmat = {g.index: g.name for g in ob.vertex_groups}; painot = lambda i: [(ryhmat[g.group], g.weight) for g in ob.data.vertices[int(i)].groups if ryhmat[g.group] in self.luut]
        yv, m_ = VYO - .014, 96; k = np.linspace(-np.pi, np.pi, m_, endpoint=False); dk_ = np.angle(np.exp(1j * (ku[None] - k[:, None]))); w = np.exp(-(dk_ / .055) ** 2 - ((v[:, 1] - yv) / .009) ** 2) + 1e-12; R = np.maximum((w * r).sum(1) / w.sum(1), np.array([np.nan_to_num(sade(a, yv, .045, .008), nan=0) for a in k]) - .0010); R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4 + .0014      # vyö lepää tiukasti housujen päällä: säde mitataan pinnasta samasta suunnasta
        V = np.concatenate([np.stack([(R + dr) * np.sin(k), np.full(m_, yv + dy), (R + dr) * np.cos(k) + AKSELI], 1) for dr, dy in ((0, -.0095), (.0024, -.0088), (.0028, 0), (.0024, .0088), (0, .0095))]); i = np.arange(m_); F = np.concatenate([np.stack([a * m_ + i, a * m_ + (i + 1) % m_, b * m_ + (i + 1) % m_, b * m_ + i], 1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0))])
        vo = Q.verkko(f"{self.nimi}_vyo", V @ C.T, F, nahka, silea=True)
        for i_, x in enumerate(V):                                                         # painot lähimmästä housujen kärjestä
            for ni, w in painot(((v - x) ** 2).sum(1).argmin()): (vo.vertex_groups.get(ni) or vo.vertex_groups.new(name=ni)).add([i_], w, "REPLACE")
        self._luuta_pitkin(vo, 0); vo.modifiers["Luusto"].use_deform_preserve_volume = False; self.osat.append(vo)
        a = PU.KULMA; ulos = np.array([math.sin(a), 0, math.cos(a)]); p0 = np.array([0, yv, AKSELI]) + ulos * (float(np.interp(a, k, R)) + .0028); self._kiinni = p0, ulos, painot(((v - p0) ** 2).sum(1).argmin()); lon = np.flatnonzero((v[:, 1] > .42) & (v[:, 1] < VYO) & (v[:, 0] < .03)); nimet = list(self.luut); W = np.zeros((len(lon), len(nimet)))
        for m, i_ in enumerate(lon):
            for ni, w in painot(i_): W[m, nimet.index(ni)] = w
        j_ = np.argsort(-W, 1)[:, :5]; w_ = np.take_along_axis(W, j_, 1); self._lonkka = v[lon], j_, w_ / (w_.sum(1, keepdims=True) + 1e-9), nimet; U = PU.kappaleet(self.nimi, ("tuppi", "kahva", "hela")); self.tuppi, self.kahva, self.hela = U["tuppi"], U["kahva"], U["hela"]; self.osat += list(U.values()); self.heilu = self._paita_m0 = None

    def _tuppi_lonkalla(self):
        """Joka ruudulta maailmassa: kiinnityskohta vyöllä, suunnat ulos ja alas sekä housujen kärjet oikean lonkan ja reiden seudulta (samoilla luupainoilla kuin housut)."""
        p0, ulos, painot = self._kiinni; b = lambda x: C @ np.asarray(x, float); luu = {l: b(d["paa"]) for l, d in self.luut.items()}; su = sum(w for _, w in painot); p = sum(w / su * (np.einsum("nij,j->ni", self.Gb[l], b(p0) - luu[l]) + self.P[l]) for l, w in painot); G = self.Gb["root"]; v, j, w, nimet = self._lonkka; k = sorted({int(q) for q in j[w > 1e-4]}); V = np.zeros((len(p), len(v), 3), np.float32)
        for q in k: l = nimet[q]; pa = (w * (j == q)).sum(1); m = np.flatnonzero(pa > 1e-4); V[:, m] += (pa[m][None, :, None] * (np.einsum("nij,mj->nmi", self.Gb[l], v[m] @ C.T - luu[l]) + self.P[l][:, None])).astype(np.float32)
        return p, np.einsum("nij,j->ni", G, b(ulos)), np.einsum("nij,j->ni", G, b([0, -1.0, 0])), V

    def esita(self, e, ruudut, kourat=.3, pidot=None):
        """Kuin hahmon esita, ja tuppi heiluu vyöllä omalla painollaan. pidot = piirrosten numerot: heilunta lasketaan jatkuvasta liikkeestä (ensimmäinen kutsu) ja pidetään samoilla ruuduilla kuin asento (toinen kutsu)."""
        super().esita(e, ruudut, kourat)
        if not hasattr(self, "tuppi") or len(ruudut) < 9: return                           # paidan muotoilu rakennusvaiheessa
        if pidot is None or self.heilu is None: L = self._tuppi_lonkalla(); R, osuu = PU.heilunta(*L); self.heilu, pidot = (R, L[0]), None; ku = np.degrees(np.arccos(np.clip(-R[:, 2, 1], -1, 1))); print(f"tuppi: kallistuu {np.median(ku):.0f} astetta, enintään {ku.max():.0f}, lepää lonkalla {100 * (osuu > 0).mean():.0f} % ajasta", flush=True)
        R, p = self.heilu if pidot is None else (self.heilu[0][pidot], self.heilu[1][pidot]); PU.aseta((self.tuppi, self.kahva, self.hela), ruudut, R, p)

    def tyhjenna(self, ruudut, t, alkaen):
        """Tuppi on tyhjä hetkestä alkaen (True = koko otoksen): kahva ja messinki pois."""
        for ob in (self.kahva, self.hela):
            for f, x in zip(ruudut, t): ob.hide_render = bool(alkaen is True or x >= alkaen); ob.keyframe_insert("hide_render", frame=int(f))

    def kastu(self, ruudut, t, alkaen):
        """Vyötäröä myöten märkä hetkestä alkaen: housut, vyö ja tuppi tummuvat ja kiiltävät, paidan helma harmaantuu ja kaulusta kohti kuivuu."""
        for ni in ("Sarka", "Vyönahka", "Tuppinahka", "Pellava"):
            for m in (x for ob in self.osat for x in ob.data.materials if x and x.name.split(".")[0] == ni):
                nt = m.node_tree
                if "marka" in nt.nodes: continue
                s = solmut.S(nt); a = nt.nodes.new("ShaderNodeValue"); a.name = "marka"; k = a.outputs[0]; k = s.m("MULTIPLY", k, s.ala(s.n("ShaderNodeSeparateXYZ", {"Vector": s.attr("lepo")}, "Y"), VYO + .045, VYO + .115, 1, 0)) if ni == "Pellava" else k
                for b in [x for x in nt.nodes if x.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT")]:
                    i = b.inputs["Base Color" if b.type == "BSDF_PRINCIPLED" else "Color"]; v = i.links[0].from_socket if i.is_linked else tuple(i.default_value)[:3]; nt.links.new(s.vari(k, v, s.v("MULTIPLY", v, (.74, .74, .73) if ni == "Pellava" else (.78, .74, .71) if ni == "Tuppinahka" else (.50, .48, .47))), i)
                    if b.type == "BSDF_PRINCIPLED": nt.links.new(s.ala(k, 0, 1, b.inputs["Roughness"].default_value if not b.inputs["Roughness"].is_linked else .5, .34), b.inputs["Roughness"]); nt.links.new(s.ala(k, 0, 1, b.inputs["Specular IOR Level"].default_value, .5), b.inputs["Specular IOR Level"])
                for f, x in zip(ruudut, t): a.outputs[0].default_value = float(alkaen is True or x >= alkaen); a.outputs[0].keyframe_insert("default_value", frame=int(f))

    def _kuultava_iho(self):
        """Valo kulkee ihon sisällä (Principled, Subsurface): vastavalossa korvat, sormet ja nenänpää kuultavat punaista, ja varjon raja on pehmeä ja lämmin."""
        for m in {x for ob in self.osat for x in ob.data.materials if x}:
            for b in (n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and n.inputs["Subsurface Weight"].is_linked):
                a = b.inputs["Subsurface Weight"].links[0].from_node; [setattr(i, "default_value", .60) for i in a.inputs if not i.is_linked and abs(getattr(i, "default_value", 0) - .16) < 1e-3]

    def _kasvojen_pinta(self):
        """Lapsen kasvojen värit (mitattu maalauksista, build/osa2/kasvot2/mittaus): poskissa punaa, ripset vaaleat, silmä kiiltää pehmeästi eikä peilaa aurinkoa tai valkoista paitaa pupillin päälle, maitohampaat vaaleat."""
        o = {q.name.split("_")[-1]: q for q in self.vaatteet}; me = self.ob.data; v = self.v[self.kay]; co = np.zeros(len(v), np.float32); me.attributes["puna"].data.foreach_get("value", co)
        pu = np.exp(-(((np.abs(v[:, 0]) - .041) / .022) ** 2 + ((v[:, 1] - 1.235) / .018) ** 2 + ((v[:, 2] - .125) / .040) ** 2)); me.attributes["puna"].data.foreach_set("value", np.maximum(co, 2.3 * pu).astype(np.float32))
        b = next(n for n in o["silmat"].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Coat Weight"].default_value, b.inputs["Specular IOR Level"].default_value, b.inputs["Roughness"].default_value = 0.0, .06, .30
        nt = b.id_data; tx = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); ero, mk, kir, vaa, sek = (nt.nodes.new(x) for x in ("ShaderNodeSeparateColor", "ShaderNodeMath", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeMix")); mk.operation, vaa.operation, kir.operation, sek.data_type = "MULTIPLY_ADD", "MULTIPLY_ADD", "MULTIPLY", "RGBA"      # iiris vaaleansiniseksi (kuvan iiris on tumma turkoosi, ja kaukaa silmä näytti tyhjältä): mustuainen erottuu iiriksestä
        vah = nt.nodes.new("ShaderNodeMath"); vah.operation = "SUBTRACT"; nt.links.new(tx.outputs["Color"], ero.inputs[0]); nt.links.new(ero.outputs[2], vah.inputs[0]); nt.links.new(ero.outputs[0], vah.inputs[1]); nt.links.new(vah.outputs[0], mk.inputs[0]); mk.inputs[1].default_value, mk.inputs[2].default_value, mk.use_clamp = 9.0, -.12, True
        nt.links.new(tx.outputs["Color"], kir.inputs[0]); kir.inputs[1].default_value = (.74, .75, .78); nt.links.new(tx.outputs["Color"], vaa.inputs[0]); vaa.inputs[1].default_value, vaa.inputs[2].default_value = (.82, .80, .77), (.052, .058, .062); nt.links.new(mk.outputs[0], sek.inputs["Factor"]); nt.links.new(kir.outputs[0], sek.inputs[6]); nt.links.new(vaa.outputs[0], sek.inputs[7]); nt.links.new(sek.outputs[2], b.inputs["Base Color"])
        for ni, k, va, pe in (("ripset", "eyelashes/eyelashes01/eyelashes01.png", (.16, .085, .045), .80), ("kulmat", KULMAT + ".png", (.40, .275, .150), .72)):
            m = H.m_karva(H.SYS / k, va); nt = m.node_tree; mx = next(n for n in nt.nodes if n.type == "MIX_SHADER"); so = mx.inputs[0].links[0].from_socket; mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = pe; nt.links.new(so, mu.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0]); o[ni].data.materials[0] = m
        m, sl, ulos = H.uusi("Maitohampaat"); t = sl.n("ShaderNodeTexImage", {"Vector": sl.n("ShaderNodeUVMap", ulos="UV")}, None); t.image = H.kuva(H.SYS / "teeth/teeth_base/teeth.png"); b = sl.n("ShaderNodeBsdfPrincipled", {"Base Color": sl.v("MULTIPLY", t.outputs["Color"], (1.45, 1.36, 1.20)), "Roughness": .38}); sl.t.links.new(b.outputs[0], ulos.inputs[0]); o["hampaat"].data.materials[0] = m      # ikenet punaiset, hampaat maidonvalkoiset: yksivärinen valkoinen kaari näytti tekohampailta
        m = H.m_kiilto("Lapsen kieli", (.44, .14, .12), .55); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.50, .15, .12, 1), .05; o["kieli"].data.materials[0] = m

    def _ilmeet(self, k):
        self.kasvo_osat = [(ob, H.SYS / KULMAT.rpartition("/")[0] if ob.name.endswith("kulmat") else ka) for ob, ka in self.kasvo_osat]; super()._ilmeet(k)

    def _rinta_sisaan(self):
        """Pääntiessä näkyvä rinta sentin syvemmälle: käden noustessa iho ei tule paidan läpi halkion vierestä."""
        me = self.ob.data; n = len(me.vertices); nk = self.luut["neck01"]["paa"]; v = self.v[self.kay]; u = np.clip((nk[1] - .004 - v[:, 1]) / .035, 0, 1); d = .012 * u * u * (3 - 2 * u) * (v[:, 2] > nk[2]) * (np.abs(v[:, 0]) < .10); assert len(v) == n
        for q in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]): co = np.empty(n * 3, np.float32); q.foreach_get("co", co); co[1::3] += d; q.foreach_set("co", co)

    def _alla(self):
        """Iho paidan ja housujen alta pois, joten se ei voi tulla kankaan läpi: näkyviin jäävät pää, kaula ja pääntie, käsivarret hihansuusta alas ja sääret lahkeesta alas."""
        v = self.v[:K.VARTALO_N]; kor = v[:, 1].max(); nk = self.luut["neck01"]["paa"]; s, et, _ = self._hihalla(v); kasi = self._kasi(); W = self._osuus(v)
        out = (W > .5) & (s < HIHA * kasi - .045)
        vart = W <= .5; paantie = (np.abs(v[:, 0]) < .034) & (v[:, 2] > nk[2]) | (np.hypot(v[:, 0], v[:, 2] - nk[2]) < .070) & (v[:, 1] > nk[1] - .02)                                  # kaula ja pieni osa rintaa halkion takana
        out |= vart & (v[:, 1] < nk[1] + np.where(paantie, -.078, np.where(v[:, 2] > nk[2] + .055, -.01, .040))) & (v[:, 1] > LAHJE * kor + .055); out |= vart & (np.abs(v[:, 0]) > .054) & (v[:, 1] < nk[1] + .045) & (v[:, 1] > .9) & (v[:, 2] < nk[2] + .045); return set(np.flatnonzero(out).tolist())

    def _kasi(self): return sum(np.linalg.norm(self.luut[f"{b}.L"]["paa"] - self.luut[f"{a}.L"]["paa"]) for a, b in (("upperarm01", "lowerarm01"), ("lowerarm01", "wrist")))

    def _osuus(self, v):
        """Kuinka suuri osa kärjestä kuuluu käsivarteen (0-1), kehon painoista."""
        w = np.zeros(len(self.v))
        for n, l in self.painot.items():
            if n.startswith(("upperarm", "lowerarm", "wrist", "metacarpal", "finger")):
                for i, p in l: w[i] += p
        return w[:len(v)]

    def _osa(self, nimi, q, mat, tarkkuus):
        kor = self.v[:K.VARTALO_N, 1].max()
        if nimi == "kulmat": q = K.lue_vaate(H.SYS / KULMAT.rpartition("/")[0], self.v, self.painot)      # pehmeät, leveät lapsen kulmat: eyebrow010:n terävä kaari näytti äreältä
        if nimi.endswith("housut"):
            H.Ihminen._lyhenna(q, LAHJE * kor); y = q["v"][:, 1]; n = self._normaalit(q); x = np.clip((LAHJE * kor + .30 - y) / .30, 0, 1); kaari = np.clip((LAHJE * kor + .045 - y) / .012, 0, 1)
            z = q["v"][:, 2]; u = np.clip((y - .52) / .08, 0, 1) * np.clip((.80 - y) / .05, 0, 1) * (z < -.050); q["v"][:, 2] = z * (1 - u) + (-.050 + (z + .050) * .55) * u      # housut roikkuvat istuinlihasten yli eivätkä nuole niitä
            q["v"] = q["v"] + n * [1, 0, 1] * (.002 + .005 * x + .006 * kaari)[:, None]                             # väljä lahje ja kääre polven alla
            v = q["v"]; R = self._reuna(q["F"]); R = R[v[R, 1] > .77]; k = np.arctan2(v[R, 0], v[R, 2] - AKSELI); j = np.argsort(k); self._vyo = k[j], np.hypot(v[R, 0], v[R, 2] - AKSELI)[j], v[R, 1][j]
        if nimi == "paita":
            v = q["v"]; x, y = np.abs(v[:, 0]), v[:, 1]; etu = (x < .06) & (v[:, 2] > .03) & (y > .975)                # halkio kiinni: vain ylin pää jää auki
            rako = np.interp(y, [.98, .99, 1.0, 1.03, 1.09, 1.12, 1.15], [.0, .008, .013, .019, .021, .029, .032]); uusi = np.interp(y, [1.04, 1.09, 1.12, 1.15, 1.18], [.0012, .003, .008, .014, .018])
            v[:, 0] = np.where(etu, np.sign(v[:, 0]) * np.maximum(uusi + (x - rako) * (.06 - uusi) / (.06 - rako), .0006), v[:, 0])
            R = self._reuna(q["F"]); R = R[(np.abs(v[R, 0]) < .04) & (v[R, 2] > .04) & (v[R, 1] < 1.092) & (v[R, 1] > .97)]; oik, vas = R[v[R, 0] > .0002], R[v[R, 0] < -.0002]; yh = np.arange(len(v))
            for i in oik: k = vas[np.argmin(np.abs(v[vas, 1] - v[i, 1]))]; yh[i] = k; v[k] = [0, v[k, 1], v[k, 2] + .0035]
            q["F"] = [[int(a) for i, a in enumerate(yh[f]) if a != yh[f[i - 1]]] for f in q["F"]]; q["FU"] = [u[:len(f)] for u, f in zip(q["FU"], q["F"])]                             # halkion alaosa ommellaan umpeen ja silitetään
            E = np.unique(np.sort(np.concatenate([np.stack([f, np.roll(f, 1)], 1) for f in q["F"]]), 1), axis=0); al = (self._hihalla(v)[0] < .03) * np.clip((1.10 - v[:, 1]) / .03, 0, 1) * np.where(np.abs(v[:, 0]) < .03, np.clip((1.088 - v[:, 1]) / .012, 0, 1), 1.0) * np.clip((v[:, 1] - .80) / .03, 0, 1); aste = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]
            for _ in range(25): S = np.zeros_like(v); np.add.at(S, E[:, 0], v[E[:, 1]]); np.add.at(S, E[:, 1], v[E[:, 0]]); v += .5 * al[:, None] * (S / aste - v)
            c = np.array([v[f].mean(0) for f in q["F"]]); s = self._hihalla(c)[0]; pois = (np.abs(c[:, 0]) > .155 * kor) & (s > HIHA * self._kasi()); ok = ~pois & (c[:, 1] > VYO - .035); self._leikkaa(q, lambda c_: ok)
            E = np.unique(np.sort(np.concatenate([np.stack([f, np.roll(f, 1)], 1) for f in q["F"]]), 1), axis=0); n = len(q["v"]); W = np.zeros((n, len(q["nimet"]))); np.put_along_axis(W, q["j"], q["w"], 1); aste = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
            for _ in range(5): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); W = .5 * W + .5 * S / aste      # pehmeät painot: olkapään ja vartalon raja ei saa näkyä
            q["j"] = np.argsort(-W, 1)[:, :8]; q["w"] = np.take_along_axis(W, q["j"], 1); q["w"] /= q["w"].sum(1, keepdims=True)
        ob = super()._osa(nimi, q, mat, tarkkuus)
        if nimi == "paita":
            ob.modifiers["Luusto"].use_deform_preserve_volume = False                          # tilavuutta säilyttävä taivutus teki olkapäistä toppaukset
            sub = ob.modifiers["Pehmennys"]; sub.levels = 2
            with bpy.context.temp_override(object=ob, active_object=ob):
                while ob.modifiers.find("Pehmennys") > 0: bpy.ops.object.modifier_move_up(modifier="Pehmennys")
                bpy.ops.object.modifier_apply(modifier="Pehmennys")
            s2 = ob.modifiers.new("Pehmennys", "SUBSURF"); s2.levels, s2.render_levels = 0, 1
        return ob

    @staticmethod
    def _reuna(F):
        """Verkon avoimen reunan kärjet."""
        E, k = np.unique(np.sort(np.concatenate([np.stack([f, np.roll(f, 1)], 1) for f in F]), 1), axis=0, return_counts=True); return np.unique(E[k == 1])

    # ----- paidan leikkaus ja laskokset -----
    def _sateet(self, KU, KO):
        """Vartalon säde (kulma, korkeus) ilman käsivarsia, sivusuunnassa silitettynä: kangas ei seuraa lihaksia."""
        b = self.v[:K.VARTALO_N]; b = b[(self._osuus(b) < .4) & (b[:, 1] > .70) & (b[:, 1] < 1.16)]; ku, r = np.arctan2(b[:, 0], b[:, 2] - AKSELI), np.hypot(b[:, 0], b[:, 2] - AKSELI)
        g = np.exp(-(np.angle(np.exp(1j * (KU[:, None] - ku))) / (.16 + .16 * np.cos(KU[:, None] / 2) ** 4)) ** 2)[:, None] * np.exp(-((KO[:, None] - b[:, 1]) / .014) ** 2)[None] + 1e-12; return (g * r).sum(2) / g.sum(2)

    @staticmethod
    def _taitteet(a, y, lista):
        """Laskokset käyrinä kankaan pinnalla: (alku a, y, loppu a, y, korkeus, leveys, alkaako täysin). Harja on toiselta puolelta jyrkempi, ja sen vieressä on matala uoma niin kuin oikeassa kankaassa. a = matka kehän suuntaan (m)."""
        d = np.zeros(len(a))
        for a0, y0, a1, y1, kork, lev, taysi in lista:
            u = np.array([a1 - a0, y1 - y0]); l = np.hypot(*u); u /= l; t = ((a - a0) * u[0] + (y - y0) * u[1]) / l; e = (a - a0) * -u[1] + (y - y0) * u[0] - .03 * l * np.sin(np.clip(t, 0, 1) * np.pi); T = np.clip(t, 0, 1)
            v = (1 - T) ** 1.1 if taysi else np.sin(np.pi * T ** .75) ** 1.3; v = v * np.clip((t + .12) / .12, 0, 1) * (t < 1); s = lev * (.75 + .7 * T); d += kork * v * (np.exp(-(e / (s * np.where(e > 0, .65, 1.25))) ** 2) - .38 * np.exp(-((e - 1.5 * s) / (.8 * s)) ** 2))
        return d

    def _vartalo(self, v, w):
        """Paidan vartalo: hartioilta sopiva, rinnasta ja lapaluista suoraan alas, vyötäröllä poimuina housujen sisään ja hiukan pussillaan reunan yli."""
        KU, KO = np.arange(72) * 2 * np.pi / 72, np.arange(.74, 1.14, .01); B = self._sateet(KU, KO); Q = B.copy()
        for k in range(len(KO) - 2, -1, -1): Q[:, k] = np.maximum(Q[:, k], Q[:, k + 1] - .28 * .01)      # riippuu ylemmästä kohdasta
        ku = np.arctan2(v[:, 0], v[:, 2] - AKSELI); i = ku / (2 * np.pi) * 72; f = np.clip((v[:, 1] - KO[0]) / .01, 0, len(KO) - 1.001); i0, k = np.floor(i).astype(int), f.astype(int); u, q = i - i0, f - k
        ota = lambda A: (A[i0 % 72, k] * (1 - q) + A[i0 % 72, k + 1] * q) * (1 - u) + (A[(i0 + 1) % 72, k] * (1 - q) + A[(i0 + 1) % 72, k + 1] * q) * u; iho, riippuu = ota(B), ota(Q); eteen = np.clip(np.cos(ku), 0, 1) ** 2
        kv, rv, y_v = self._vyo; yv = v[:, 1] - (np.interp(ku, kv, y_v, period=2 * np.pi) - .004); vyo = np.interp(ku, kv, rv, period=2 * np.pi); r_ = np.random.default_rng(11); L = []
        a = ku * .13; c = 2 * np.pi * .13; g = 0.0                                              # poimut vyötäröltä ylös, kukin omanlaisensa
        while g < c - .02: g += r_.uniform(.022, .050); z = r_.choice([.05, .09, .14, .24]); L.append((g - c / 2, .0, g - c / 2 + r_.normal(0, .028), z * r_.uniform(.8, 1.2), r_.uniform(.003, .010), r_.uniform(.006, .013), True))
        G = lambda k_, y_: (math.radians(k_) * .13, y_ - VYO)                                    # vedot kainaloista rintaan ja vyötärölle, lapaluiden kärjistä alas
        for (k0, y0), (k1, y1), ko, le in (((58, 1.09), (47, .84), .0060, .011), ((-56, 1.08), (-38, .86), .0060, .012), ((78, 1.02), (70, .82), .0070, .012), ((-80, 1.02), (-64, .82), .0065, .010), ((30, 1.11), (24, .88), .0055, .011), ((-24, 1.10), (-21, .85), .0055, .012), ((8, 1.07), (5, .83), .0045, .011), ((-9, 1.05), (-13, .90), .0032, .010), ((40, .98), (33, .82), .0050, .009),
                                         ((112, 1.045), (148, .90), .0065, .011), ((-110, 1.04), (-140, .87), .0070, .012), ((104, 1.00), (118, .82), .0065, .012), ((-103, 1.01), (-112, .85), .0060, .011), ((150, 1.05), (164, .85), .0060, .013), ((-148, 1.055), (-170, .90), .0055, .012), ((132, 1.075), (160, 1.02), .0035, .009), ((-130, 1.075), (-158, 1.015), .0035, .009)): L.append((*G(k0, y0), *G(k1, y1), ko, le, False))
        d = sum(self._taitteet(a + s_, yv, L) for s_ in (-c, 0, c)); vayl = np.interp(yv, [.0, .035, .10, .19, .27], [.014, .014, .012, .009, .006]); x = np.clip((yv + .004) / .030, 0, 1); x = x * x * (3 - 2 * x); r1 = (vyo - .005) * (1 - x) + (iho + (riippuu - iho) * np.clip(yv / .05, 0, 1) + vayl * (1 - .40 * eteen) - .015 * eteen * np.exp(-((v[:, 1] - 1.00) / .065) ** 2)) * x + d * np.interp(yv, [-.004, .010, .25, .30], [.45, 1, 1, .8])
        m = (1 - w) * np.clip((1.125 - v[:, 1]) / .115, 0, 1); m = m * m * (3 - 2 * m); r0 = np.hypot(v[:, 0], v[:, 2] - AKSELI) + 1e-9; k_ = 1 + (r1 / r0 - 1) * m; o = v.copy(); o[:, 0] *= k_; o[:, 2] = AKSELI + (v[:, 2] - AKSELI) * k_; o[:, 1] -= .006 * m * np.exp(-((yv - .022) / .014) ** 2); return o

    def _hihat(self, p, w, P):
        """Hihat seisovassa asennossa: olkapäällä ihoa myöten, siitä alas väljä suora putki, vetoja kainalosta ja poimuja kyynärtaipeessa, suussa kääre."""
        o = p.copy(); pit = HIHA * self._kasi()
        for sivu, si in (("L", 1), ("R", -1)):
            A = [C.T @ P[f"{n}.{sivu}"][0] for n in ("upperarm01", "lowerarm01", "wrist")]; m = np.flatnonzero((w > .001) & self._puoli[sivu]); q = p[m]; s, luu, suu = np.zeros(len(m)), q.copy(), np.full(len(m), 9.0); s0, D = 0.0, np.zeros((len(m), 3))
            for i in range(2):
                d = A[i + 1] - A[i]; l = np.linalg.norm(d); d = d / l; t = np.clip((q - A[i]) @ d, -.03 if i == 0 else 0, l if i == 0 else l + .05); c = A[i] + t[:, None] * d; e = np.linalg.norm(q - c, axis=1); ok = e < suu; s[ok], luu[ok], suu[ok], D[ok] = (s0 + t)[ok], c[ok], e[ok], d; s0 += l
            ulos = np.array([si, 0, 0.0]); ulos = ulos - D * (D @ ulos)[:, None]; ulos /= np.linalg.norm(ulos, axis=1, keepdims=True); ete = np.cross(D, ulos) * si; ete *= np.sign(ete[:, 2:3] + 1e-9); x = q - luu; f = np.arctan2((x * ete).sum(1), (x * ulos).sum(1)); kyy = np.linalg.norm(A[1] - A[0])      # f: 0 = ulkosivu, 90 = edessä, 180 = kainalon puoli
            R = np.interp(s, [.0, .05, .10, .16, kyy, pit - .030, pit - .026, pit], [.042, .042, .0405, .038, .0355, .0365, .0400, .0410]); r_ = np.random.default_rng(5 if si > 0 else 8); T = lambda k0, s1, k1, s2, ko, le: (math.radians(k0) * .044, s1, math.radians(k1) * .044, s2, ko, le, False)
            L = [T(150, .045, 70, .110, .0060, .008), T(170, .070, 95, .165, .0060, .008), T(-150, .045, -70, .115, .0060, .008), T(-165, .075, -100, .170, .0060, .008), T(20, .07, 40, .17, .0045, .010), T(-30, .09, -25, .19, .0045, .010),
                 T(20, kyy - .030, 150, kyy - .016, .0040, .0065), T(35, kyy - .004, 165, kyy + .004, .0045, .0065), T(15, kyy + .022, 140, kyy + .016, .0035, .006), T(-160, kyy - .020, -60, kyy + .010, .0035, .007)]
            ke = 2 * np.pi * .044; d = sum(self._taitteet(f * .044 + z, s + .004 * np.sin(f * 2 + si), L) for z in (-ke, 0, ke)) * np.clip((pit - .032 - s) / .008, 0, 1); u = np.clip((s - .035) / .06, 0, 1) * np.clip(w[m] * 1.6 - .3, 0, 1); u = u * u * (3 - 2 * u); r1 = suu + (R + d - suu) * u; o[m] = luu + x * (r1 / (suu + 1e-9))[:, None]
        return o

    def _matriisit(self, ob):
        """Luuston siirto paidan jokaiselle kärjelle nykyisessä asennossa: maailma = M @ lepo."""
        dg = bpy.context.evaluated_depsgraph_get(); a = self.arm.evaluated_get(dg); n = len(ob.data.vertices); W = np.zeros((n, len(ob.vertex_groups))); D = np.tile(np.eye(4), (len(ob.vertex_groups), 1, 1)); luu = np.zeros(len(ob.vertex_groups), bool)
        for g in ob.vertex_groups:
            if g.name in a.pose.bones: b = a.pose.bones[g.name]; D[g.index] = np.array(a.matrix_world) @ np.array(b.matrix) @ np.linalg.inv(np.array(b.bone.matrix_local)); luu[g.index] = True
        for v in ob.data.vertices:
            for g in v.groups:
                if luu[g.group]: W[v.index, g.group] = g.weight
        return np.einsum("ng,gij->nij", W / W.sum(1, keepdims=True), D)

    def muotoile(self):
        """Paidan muoto lasketaan kerran rakennettaessa: vartalo lepoasennossa, hartiat ja hihat seisovassa asennossa (tallenne 113_16), jossa ne enimmäkseen näkyvät. Laskokset ovat kankaan muodossa, ja kaikki kulkee luuston mukana."""
        import liikkeet as LI
        from mathutils.bvhtree import BVHTree
        ob = self.paita; s = bpy.context.scene; vanha = s.frame_current; f0 = -3000; n = len(ob.data.vertices); co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("co", co); v = co.reshape(-1, 3).astype(float) @ C; arm = {g.index for g in ob.vertex_groups if g.name.startswith(("upperarm", "lowerarm", "wrist"))}
        w = np.clip(np.array([sum(g.weight for g in k.groups if g.group in arm) for k in ob.data.vertices]) * 1.3 - .25, 0, 1); w = w * w * (3 - 2 * w); self._puoli = {"L": v[:, 0] > 0, "R": v[:, 0] <= 0}; v = self._vartalo(v, w)
        ob.data.vertices.foreach_set("co", (v @ C.T).astype(np.float32).ravel())
        t = np.arange(8) / 24; e = M.Esitys(self.luut, "113_16", [(0, 2.30), (.3, 2.31)], t, suunta=0.0, paikka=(0, 0)); LI.nollaus(e); e.G, e.L = {l: np.repeat(x[:1], 8, 0) for l, x in e.G.items()}, np.repeat(e.L[:1], 8, 0); self.esita(e, np.arange(f0, f0 + 8), kourat=.3); s.frame_set(f0)
        k = K.lue_keho(NIMI); F = k["tahot"][k["ryhma"] == "body"]; b = self.v[:K.VARTALO_N]; me = bpy.data.meshes.new("iho"); me.from_pydata([tuple(p) for p in b @ C.T], [], [[int(a) for a in f if a >= 0] for f in F if max(f) < K.VARTALO_N]); iho = bpy.data.objects.new("iho", me); s.collection.objects.link(iho)
        for ni, l in self.painot.items():
            if ni in self.luut:
                g = iho.vertex_groups.new(name=ni)
                for i, q in l:
                    if i < len(b): g.add([i], q, "REPLACE")
        self._luuta_pitkin(iho, 0); iho.modifiers['Luusto'].use_deform_preserve_volume = False; A = self._matriisit(ob); P = np.einsum("nij,nj->ni", A[:, :3, :3], v @ C.T) + A[:, :3, 3]; ev = iho.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); mw = np.array(ev.matrix_world); V = np.array([q.co for q in m.vertices]) @ mw[:3, :3].T + mw[:3, 3]; puu = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(f.vertices) for f in m.polygons]); ev.to_mesh_clear()
        nk = self.luut["neck01"]["paa"]; kaula = np.hypot(v[:, 0], v[:, 2] - nk[2]); hart = np.clip((v[:, 1] - 1.035) / .05, 0, 1) * np.clip((kaula - .060) / .025, 0, 1)      # hartiat ja olkapäät: ohut kangas lepää ihon päällä
        for i in np.flatnonzero(hart > 0):
            p, no, _, _ = puu.find_nearest(tuple(P[i])); p, no = np.array(p), np.array(no); et = float((P[i] - p) @ no); P[i] += no * (.0050 - et) * hart[i] * (et < .03)
        E = np.array([q.vertices for q in ob.data.edges]); aste = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; sil = np.clip((v[:, 1] - 1.02) / .06, 0, 1) * np.clip((kaula - .072) / .03, 0, 1) * np.clip((np.abs(v[:, 0]) - .075) / .035, 0, 1)
        for _ in range(90): S = np.stack([np.bincount(E[:, 0], P[E[:, 1], q], n) + np.bincount(E[:, 1], P[E[:, 0], q], n) for q in range(3)], 1); P += .6 * sil[:, None] * (S / aste - P)      # suora hartialinja: kangas jännittyy kaulasta olkapäälle eikä piirrä lihaksia
        P = self._hihat(P @ C, w, self.P) @ C.T; naap = lambda X: np.stack([np.bincount(E[:, 0], X[E[:, 1], q], n) + np.bincount(E[:, 1], X[E[:, 0], q], n) for q in range(X.shape[1])], 1) / aste; X = P.copy()
        for _ in range(14): X += .7 * (naap(X) - X)
        ob.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); ob.data.update(); nr = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("normal", nr); sy = np.clip(((X - P) * nr.reshape(-1, 3)).sum(1), 0, .008)[:, None]      # kuinka syvällä kärki on ympäristöönsä nähden: laskoksen pohja
        for _ in range(2): sy += .5 * (naap(sy) - sy)
        self._attr(ob.data, "laskos", sy[:, 0] * np.clip((nk[1] - .022 - v[:, 1]) / .025 + np.clip((kaula - .085) / .02, 0, 1), 0, 1) * np.maximum(np.clip((v[:, 1] - VYO - .012) / .05, .25, 1), w)); L = np.linalg.solve(A[:, :3, :3], (P - A[:, :3, 3])[..., None])[..., 0]; ob.data.vertices.foreach_set("co", L.astype(np.float32).ravel()); ob.data.update(); bpy.data.objects.remove(iho); bpy.data.meshes.remove(me); self.arm.animation_data_clear(); s.frame_set(vanha)

    # ----- rajapinta kuvaus.py:lle -----
    def laske_paita(self, alku, loppu, talteen=None, loki=None, liike_alku=None):
        """Paidan muoto joka ruudulta luuston mukana. Kangasta ei lasketa eikä tiedostoa lueta, joten muoto vastaa aina juuri tätä liikettä. Ilman liike_alkua viimeinen muoto jää voimaan."""
        muodot = []; self._paita_m0 = (loppu if liike_alku is None else liike_alku) - alku
        for f in range(alku if liike_alku is None else liike_alku, loppu + 1):
            if liike_alku is None and f < loppu: continue
            bpy.context.scene.frame_set(f); muodot.append(self._muoto())
        self.liikkuva_paita(np.array(muodot, np.float32))

    def _muoto(self):
        s2 = self.paita.modifiers["Pehmennys"]; s2.show_viewport = False; ev = self.paita.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); ev.to_mesh_clear(); return co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]

    def jaadyta_paita(self, f=None):
        """Paita jää nykyiseen muotoonsa."""
        self.liikkuva_paita(self._muoto().astype(np.float32)[None])

    def liikkuva_paita(self, muodot):
        """Paidan muoto joka ruudulta: aseta_paita(i) vaihtaa sen."""
        ob = self.paita; self.muodot = muodot
        for q in list(ob.modifiers):
            if q.name != "Pehmennys": ob.modifiers.remove(q)
        ob.parent = None; ob.matrix_world = PO.H.Matrix.Identity(4); ob.modifiers["Pehmennys"].show_viewport = True; self.aseta_paita(0)

    def aseta_paita(self, i): self.paita.data.vertices.foreach_set("co", self._kahvan_alle(self.muodot[i], i).astype(np.float32).ravel()); self.paita.data.update()

    def _kahvan_alle(self, V, i):
        """Puukon kahva painaa vyön yli pussittavaa paitaa sisään, ettei kangas tule kahvan läpi."""
        if self._paita_m0 is None or self.heilu is None or self._paita_m0 + i >= len(self.heilu[0]): return V
        R, p = self.heilu[0][self._paita_m0 + i], self.heilu[1][self._paita_m0 + i]; q = (V - p) @ R; x, z = q[:, 0] / .0165, (q[:, 2] - PU.AKS) / .0135; m = (q[:, 1] > -.030) & (q[:, 1] < .060) & (np.abs(x) < 1) & (q[:, 2] > -.03) & (z < 1.3); tausta = PU.AKS - .0135 * np.sqrt(np.clip(1 - x * x, 0, 1)); d = np.where(m, np.minimum(tausta - q[:, 2], 0), 0) * np.clip((q[:, 1] + .030) / .018, 0, 1); return V + d[:, None] * R[:, 2]


RAJA = np.array([(.060, 1.300), (.0635, 1.262), (.0655, 1.246), (.074, 1.247), (.081, 1.262), (.089, 1.277), (.100, 1.290), (.111, 1.303), (.118, 1.322), (.112, 1.345), (.060, 1.345)])      # pulisongin ja ohimon hiusraja sivulta (syvyys z, korkeus y), mitattu Edelfeltin rantapojista korvan ja silmän suhteen
NISKA = np.array([(.030, 1.290), (.030, 1.262), (.024, 1.236), (.010, 1.226), (-.020, 1.223), (-.060, 1.228), (-.060, 1.290)])


def _sisalla(z, y, Q):
    s = np.zeros(len(z), bool)
    for (a, b), (c, d) in zip(Q, np.roll(Q, -1, 0)): s ^= ((b > y) != (d > y)) & (z < (c - a) * (y - b) / (d - b + 1e-12) + a)
    return s


def lahitukka(S, v, tahot, siemen=21):
    """Lähikuvan tukka (n, 7, 3) kehon lepoasennossa: päänahan hiukset lyhenevät ja makaavat päätä myöten, ja osa päälaen tiheästä tukasta istutetaan ohimolle, pulisonkiin ja niskaan, joista juuret puuttuivat kokonaan (ohimo oli paljas, ja tukka loppui suoraan viivaan kuin peruukki). Palauttaa uuden tukan ja istutettujen numerot."""
    r = np.random.default_rng(siemen); S = S.astype(float).copy(); j = S[:, 0]; n = len(j); kes = np.array([0, 1.29, .045]); T = v[tahot]; T = T[(T[:, :, 1].min(1) > 1.21) & (T[:, :, 1].max(1) < 1.36)]; no = np.cross(T[:, 2] - T[:, 0], T[:, 3] - T[:, 1]); al = .5 * np.linalg.norm(no, axis=1); no /= 2 * al[:, None] + 1e-12; c = T.mean(1); no *= np.sign((no * (c - kes)).sum(1))[:, None]
    ok = ((no * (c - kes)).sum(1) > 0) & (np.abs(c[:, 0]) < .0755); T, no, al = T[ok], no[ok], al[ok]; k = r.choice(len(T), 60000, p=al / al.sum()); u, w = r.random((2, 60000, 1)); q = (T[k, 0] * (1 - u) + T[k, 1] * u) * (1 - w) + (T[k, 3] * (1 - u) + T[k, 2] * u) * w; nq = no[k]; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    kohina = .0035 * r.normal(0, 1, (2, len(q))); sivu = (x > .045) & _sisalla(z + kohina[0], y + kohina[1], RAJA); taka = _sisalla(z + kohina[0], y + kohina[1], NISKA) & ~((x > .058) & (z > .008)); hyva = np.flatnonzero((sivu | taka) & ((nq[:, 0] * np.sign(q[:, 0]) > .45) | taka))
    ylin = np.flatnonzero(j[:, 1] > 1.275); m = min(3300, len(hyva), len(ylin) // 4); hyva = r.permutation(hyva)[:m]; ist = r.permutation(ylin)[:m]; q, nq, siv = q[hyva], nq[hyva], sivu[hyva]
    al_ = np.where(siv[:, None], np.array([0, -1.0, 0]) + np.clip((q[:, 2:3] - .070) / .03, -.3, 1) * np.array([0, .1, -.55]), np.array([0, -1.0, .10]) - .25 * q * [1, 0, 0] / .05); al_ = al_ + r.normal(0, .17, (m, 3)); al_ -= nq * (al_ * nq).sum(1, keepdims=True); al_ /= np.linalg.norm(al_, axis=1, keepdims=True); reuna = np.where(siv, np.clip((q[:, 1] - np.interp(q[:, 2], RAJA[2:9, 0], RAJA[2:9, 1])) / .022, 0, 1), np.clip((q[:, 1] - 1.226) / .03, 0, 1)); pit = (.0055 + .0125 * reuna) * r.uniform(.7, 1.25, m)
    t = np.linspace(0, 1, 7)[None, :, None]; uusi = q[:, None] + (al_[:, None] * t + nq[:, None] * (.0004 + .13 * t * (1 - .35 * t))) * pit[:, None, None]
    nor = j - kes; nor /= np.linalg.norm(nor, axis=1, keepdims=True); K_ = j[r.integers(0, n, 520)]; tu = np.concatenate([np.argmin(((j[i:i + 2000, None] - K_[None]) ** 2).sum(-1), 1) for i in range(0, n, 2000)]); ra = lambda a, b: r.uniform(a, b, 520)[tu]; etu = np.clip((j[:, 2] - .078) / .025, 0, 1); ala = np.clip((1.300 - j[:, 1]) / .05, 0, 1) * (1 - etu)
    pi_ = ((.86 - .30 * ala) * ra(.74, 1.20) * (1 - etu) + ra(.66, 1.22) * etu) * r.uniform(.85, 1.12, n); D = (S - S[:, :1]) * pi_[:, None, None]; ulos = (D * nor[:, None]).sum(-1, keepdims=True); D = D - nor[:, None] * ulos * (.30 + .35 * ala - .12 * etu)[:, None, None]      # tukka makaa päätä vasten, ei kupuna sen ympärillä
    sivu = np.cross(nor, D[:, -1]); sivu /= np.linalg.norm(sivu, axis=1, keepdims=True) + 1e-9; D = D + (sivu * ra(-.0085, .0085)[:, None] * (1 - .5 * ala)[:, None] + nor * (ra(0, 1) ** 4 * .0065 * (1 - ala))[:, None])[:, None] * t ** 1.4; S = j[:, None] + D; S[ist] = uusi; return S, ist


def lahikuva(h, siemen=21):
    """Vain kasvojen lähikuvissa (kutsuu kasvot.kasvoille): 1) tukka lahitukka-funktiosta, ja päänahka sävyttyy uusien juurien alla. 2) Paidan kauluksesta lähtee poimuja hartioille ja rintaan, sillä kaukaa mitoitettu hartia on lähikuvassa sileä kuin kipsi."""
    me = h.hius.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); d = K.lue_keho(NIMI); v = d["v"][:K.VARTALO_N]; ta = d["tahot"]; ta = ta[(ta < K.VARTALO_N).all(1)]; S, ist = lahitukka((co.reshape(-1, 3) @ C).reshape(-1, 7, 3), v, ta, siemen); me.vertices.foreach_set("co", (S.reshape(-1, 3) @ C.T).astype(np.float32).ravel()); me.update()
    ix = (ist[:, None] * 7 + np.arange(7)).ravel().tolist(); [g.remove(ix) for g in h.hius.vertex_groups if g.name != "hius0"]; h.hius.vertex_groups["hius0"].add(ix, 1.0, "REPLACE"); q = S[ist, 0]; a = h.ob.data.attributes["paanahka"]; x = np.empty(len(a.data), np.float32); a.data.foreach_get("value", x); vv = h.v[h.kay]; pa = np.flatnonzero(vv[:, 1] > 1.21); x *= .72; x[pa] = np.maximum(x[pa], [.60 * min(1.0, float((((q - p) ** 2).sum(1) < .006 ** 2).sum()) / 14) for p in vv[pa]]); a.data.foreach_set("value", x)      # pellavapään päänahka on vaaleampi kuin ruskean tukan
    ob = h.paita; me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); no = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", no); v = co.reshape(-1, 3).astype(float) @ C; nk = h.luut["neck01"]["paa"]; x, zz = v[:, 0], v[:, 2] - nk[2]; ka = np.hypot(x, zz); f = np.arctan2(x, zz); yla = v[ka < .075, 1].max(); m = np.hypot(ka - .050, np.maximum(yla - v[:, 1], 0) * .9); L = []; r = np.random.default_rng(4)      # f = kulma kaulan ympäri (0 = edessä), m = matka kauluksesta
    for a in np.arange(16, 180, 27.0):
        for si in (1, -1): b = si * (a + r.uniform(-6, 6)); L.append((math.radians(b) * .09, .012, math.radians(b + r.uniform(-16, 16)) * .09, r.uniform(.090, .165), r.uniform(.0030, .0055), r.uniform(.0110, .0160), True))
    d = sum(h._taitteet(f * .09 + q, m, L) for q in (-.18 * math.pi, 0, .18 * math.pi)) * np.clip((m - .010) / .012, 0, 1) * np.clip((.17 - m) / .04, 0, 1); E = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); aste = np.maximum(np.bincount(E.ravel(), minlength=n), 1)
    for _ in range(3): d = d + .6 * ((np.bincount(E[:, 0], d[E[:, 1]], n) + np.bincount(E[:, 1], d[E[:, 0]], n)) / aste - d)
    d = np.maximum(d, -.0016); me.vertices.foreach_set("co", (co.reshape(-1, 3) + no.reshape(-1, 3) * d[:, None]).astype(np.float32).ravel()); me.update()
    if "laskos" in me.attributes: q = np.empty(n, np.float32); me.attributes["laskos"].data.foreach_get("value", q); me.attributes["laskos"].data.foreach_set("value", (q + np.clip(-d, 0, .0016) * .5).astype(np.float32))


HAHMO = (8, 9, 10, 11, PU.NUMERO, PU.HELA)                                                         # samat kuin taulu.HAHMO, jota ei voi ladata Blenderissä


def numerot(h):
    for q in h.osat: q.pass_index = 9 if q.name.endswith("paita") else PU.HELA if q.name.endswith("hela") else PU.NUMERO if q.name.endswith(("tuppi", "kahva")) else 10 if q.name.endswith(("housut", "vyo")) else 11 if q.name.endswith("hius") else 8
