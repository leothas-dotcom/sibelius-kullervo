"""Kullervo noin kahdeksanvuotiaana. Malli maalauksista (EHDOTUS.md 4a): laiha ja pitkäraajainen, lyhyt vaalennut tukka, ohut pellavapaita oikeana kankaana, polviin kääritty lahje, paljaat jalat."""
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

C, NIMI = H.C, "poika8"
import poika8_muoto                                                                  # noqa: E402,F401
LAHJE, HELMA, HIHA = .235, .15, .62                                                       # lahkeen suu (osuus pituudesta), paidan lisäpituus (m), hihan pituus (osuus käsivarresta)
H.ASUT[NIMI] = dict(H.ASUT["lapsi"], reppu=0, lahje=-9, vaatteet=[("housut", H.VAATE / "pants01_cc0/clothes/toigo_wool_pants", "Pants_wool.png", None, {}), ("paita", H.VAATE / "shirts02_ccby/clothes/elvs_male_boho_top1", "bohotop1.png", None, {})])


def tukka(siemen=8, n=17000, m=7):
    """Lyhyeksi leikattu, vähän epätasainen tukka: juuret I osan lapsen päänahasta, sama verkko, pituus 2-4 cm, kammattu otsalle."""
    f = K.KEHO / f"hius_{NIMI}.npz"; a, b = K.lue_keho("lapsi")["v"][:K.VARTALO_N], K.lue_keho(NIMI)["v"][:K.VARTALO_N]; h = np.load(K.KEHO / "hius_lapsi.npz"); S = h["S"]; r = np.random.default_rng(siemen)
    paa = np.flatnonzero(a[:, 1] > S[:, 0, 1].min() - .02); i = paa[np.array([np.argmin(((a[paa] - q) ** 2).sum(1)) for q in S[:, 0]])]; pa, pb = a[paa], b[paa]; sk = np.ptp(pb[:, 0]) / np.ptp(pa[:, 0]); juuri = b[i] + (S[:, 0] - a[i]) * sk
    kes = juuri.mean(0) - [0, .02, .0]; nor = juuri - kes; nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    laki = np.array([juuri[:, 0].mean(), juuri[:, 1].max(), np.percentile(juuri[:, 2], 22)]); kampa = juuri - laki; kampa -= nor * (kampa * nor).sum(1, keepdims=True); kampa /= np.linalg.norm(kampa, axis=1, keepdims=True) + 1e-6      # pyörteestä poispäin
    tupsu = np.argmin(((juuri[:, None] - juuri[r.integers(0, len(juuri), 420)][None]) ** 2).sum(-1), 1); hajo = r.normal(0, .52, (420, 3))[tupsu] + r.normal(0, .16, (len(juuri), 3)); kork = np.clip((juuri[:, 1] - juuri[:, 1].min()) / np.ptp(juuri[:, 1]), 0, 1)
    reuna = np.clip((kork - .10) / .35, 0, 1); pit = (.004 + .026 * reuna) * r.uniform(.6, 1.25, 420)[tupsu] * r.uniform(.8, 1.2, len(juuri)); d = nor * .46 + kampa * .80 + hajo * .50; d /= np.linalg.norm(d, axis=1, keepdims=True); P = [juuri - nor * .001]
    for k in range(1, m): d = d + kampa * .16 - nor * .10; d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(P[-1] + d * (pit / (m - 1))[:, None])
    np.savez(f, S=np.stack(P, 1).astype(np.float32), sav=np.clip(.5 * r.random(420)[tupsu] + .5 * r.random(len(juuri)), 0, 1).astype(np.float32))


def m_pellavatukka():
    """Auringon vaalentama tukka: kuultaa valoa läpi, joten vastavalossa reuna hehkuu."""
    m, s, ulos = PO.uusi("Pellavatukka"); v = s.vari(s.attr("sav", "Fac"), (.93, .74, .44), (1.0, .93, .72)); v = s.vari(s.ala(s.attr("kohta", "Fac"), .0, .35), s.v("MULTIPLY", v, (.80, .72, .62)), v)
    b = s.n("ShaderNodeBsdfPrincipled", {"Base Color": v, "Roughness": .5, "Specular IOR Level": .35, "Sheen Weight": .1}); s.t.links.new(s.n("ShaderNodeMixShader", {0: .45, 1: b, 2: s.n("ShaderNodeBsdfTranslucent", {"Color": v})}).outputs[0], ulos.inputs[0]); return m


class Poika8(H.Ihminen):
    def __init__(self):
        tukka(); super().__init__(NIMI, nimi="Poika", asu=NIMI)
        for ob in self.vaatteet:
            if ob.name.endswith("paita"): m = PO.m_pellava("Pellava", (.86, .81, .70), (.74, .68, .56), .30)
            elif ob.name.endswith("housut"): m = PO.m_pellava("Sarka", (.115, .095, .085), (.060, .050, .048), 0)
            else: continue
            ob.data.materials[0] = m; self.materiaalit[ob.name.split("_")[1]] = m
        ho = next(o for o in self.vaatteet if o.name.endswith("housut")); y = self.v[:K.VARTALO_N, 1].max(); g = ho.vertex_groups.new(name="_ihoa")      # paidan alla housut myötäilevät vartaloa, jolloin paita mahtuu niiden päälle
        for v_ in ho.data.vertices: g.add([v_.index], float(np.clip((v_.co.z / y - .33) / .08, 0, 1)), "REPLACE")
        w = ho.modifiers.new("Myota", "SHRINKWRAP"); w.target, w.wrap_method, w.wrap_mode, w.offset, w.vertex_group = self.ob, "NEAREST_SURFACEPOINT", "ABOVE_SURFACE", .004, "_ihoa"
        self.paita = next(o for o in self.vaatteet if o.name.endswith("paita")); self.hius.data.materials[0] = m_pellavatukka(); self.hius.modifiers['Kayrat'].node_group.nodes; [setattr(q.inputs['Material'], 'default_value', self.hius.data.materials[0]) for q in self.hius.modifiers['Kayrat'].node_group.nodes if q.bl_idname == 'GeometryNodeSetMaterial']

    def _alla(self): return set()                                                          # keho säilyy kokonaan: ohut paita elää sen päällä

    def _osa(self, nimi, q, mat, tarkkuus):
        kor = self.v[:K.VARTALO_N, 1].max(); s, et, luu = self._hihalla(q["v"])
        if nimi == "housut":
            H.Ihminen._lyhenna(q, LAHJE * kor); y = q["v"][:, 1]; n = self._normaalit(q); x = np.clip((LAHJE * kor + .30 - y) / .30, 0, 1); kaari = np.clip((LAHJE * kor + .045 - y) / .012, 0, 1)
            q["v"] = q["v"] + n * [1, 0, 1] * (.002 + .005 * x + .006 * kaari)[:, None]                             # väljä lahje ja kääre polven alla
            self._leikkaa(q, lambda c: c[:, 1] < .56 * kor)                                # paidan alle jäävä yläosa pois: se puski kankaan läpi, eikä sitä koskaan näy
        if nimi == "paita":
            y = q["v"][:, 1]; vart = np.abs(q["v"][:, 0]) < .155 * kor; y0 = y[vart].min(); x = np.clip((y0 + .22 * kor - y) / (.22 * kor), 0, 1) * vart; kasi = sum(np.linalg.norm(self.luut[f"{b}.L"]["paa"] - self.luut[f"{a}.L"]["paa"]) for a, b in (("upperarm01", "lowerarm01"), ("lowerarm01", "wrist")))
            w = np.clip((s - .05 * kor) / (.05 * kor), 0, 1) * (1 - vart); q["v"] = q["v"] + self._normaalit(q) * (.006 + .010 * x)[:, None] + (q["v"] - luu) / (et[:, None] + 1e-6) * (.010 * w)[:, None]; q["v"][:, 1] -= HELMA * x ** 1.15
            q["s"] = s; ks = np.array([s[f].mean() if not vart[f].any() else 0 for f in q["F"]]); ok = np.flatnonzero(ks < HIHA * kasi); q["F"], q["FU"] = [q["F"][i] for i in ok], [q["FU"][i] for i in ok]
            kay = np.unique(np.concatenate([np.array(f) for f in q["F"]])); u = -np.ones(len(q["v"]), int); u[kay] = np.arange(len(kay)); q["v"], q["j"], q["w"] = q["v"][kay], q["j"][kay], q["w"][kay]; q["F"] = [[int(u[a]) for a in f] for f in q["F"]]
        ob = super()._osa(nimi, q, mat, tarkkuus)
        if nimi == "paita":                                                                # tiheämpi verkko kankaan laskuun
            sub = ob.modifiers["Pehmennys"]; sub.levels = 1
            with bpy.context.temp_override(object=ob, active_object=ob):
                while ob.modifiers.find("Pehmennys") > 0: bpy.ops.object.modifier_move_up(modifier="Pehmennys")
                bpy.ops.object.modifier_apply(modifier="Pehmennys")
            s2 = ob.modifiers.new("Pehmennys", "SUBSURF"); s2.levels, s2.render_levels = 0, 1
        return ob

    def laske_paita(self, alku, loppu, talteen, loki=None, liike_alku=None):
        """Pellava lasketaan kankaana: kiinni vain niskasta ja olkasaumoista, muu roikkuu. Lopuksi viimeinen muoto jää voimaan."""
        if talteen.exists(): return self.jaadyta_paita(talteen) if liike_alku is None else self.liikkuva_paita(np.load(talteen))
        muodot = []
        k = K.lue_keho(NIMI); F = k["tahot"][k["ryhma"] == "body"]; v = self.v[:K.VARTALO_N]; me = bpy.data.meshes.new("tormays"); me.from_pydata([tuple(p) for p in v @ C.T], [], [[int(a) for a in f if a >= 0] for f in F if max(f) < K.VARTALO_N]); me.update()
        nr = np.empty(len(v) * 3, np.float32); me.vertices.foreach_get("normal", nr); kor = v[:, 1].max(); pak = np.interp(v[:, 1] / kor, [0, .20, .30, .40, .57, .64, .8], [.004, .010, .012, .011, .009, .004, .002]); me.vertices.foreach_set("co", (v @ C.T + nr.reshape(-1, 3) * pak[:, None]).astype(np.float32).ravel())
        tor = bpy.data.objects.new("tormays", me); bpy.context.scene.collection.objects.link(tor); tor.hide_render = True
        for n, w in self.painot.items():
            if n in self.luut:
                g = tor.vertex_groups.new(name=n)
                for i, p in w:
                    if i < len(v): g.add([i], p, "REPLACE")
        self._luuta_pitkin(tor, 0); c = tor.modifiers.new("T", "COLLISION").id_data.collision; c.thickness_outer, c.thickness_inner, c.cloth_friction = .003, .02, 8
        ob = self.paita; n = len(ob.data.vertices); co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); nk = C @ self.luut["neck01"]["paa"]; r = np.linalg.norm((co - nk)[:, :2], axis=1)
        pin = np.clip(1 - (r - .055) / .03, 0, 1) * (co[:, 2] > nk[2] - .05); g = ob.vertex_groups.new(name="_kiinni")
        for p in "LR": q = C @ self.luut[f"upperarm01.{p}"]["paa"]; pin = np.maximum(pin, .5 * np.clip(1 - np.linalg.norm(co - q - [0, 0, .03], axis=1) / .05, 0, 1))
        for p in "LR":                                                                     # hiha seuraa käsivartta (luustoa), vain vartalo ja olkapää elävät kankaana: laskettuna hiha putosi käsivarren läpi rätiksi (Niko 27.12.2026)
            q, e_ = C @ self.luut[f"upperarm01.{p}"]["paa"], C @ self.luut[f"lowerarm01.{p}"]["paa"]; d = (e_ - q) / np.linalg.norm(e_ - q); x_ = (co - q) @ d; si = np.linalg.norm(co - q - x_[:, None] * d, axis=1); u_ = np.clip((x_ - .015) / .05, 0, 1); pin = np.maximum(pin, u_ * u_ * (3 - 2 * u_) * (si < .13))
        for i in np.flatnonzero(pin > .01): g.add([int(i)], float(pin[i]), "REPLACE")
        m = ob.modifiers.new("Kangas", "CLOTH")
        with bpy.context.temp_override(object=ob, active_object=ob):
            while ob.modifiers.find("Kangas") > ob.modifiers.find("Luusto") + 1: bpy.ops.object.modifier_move_up(modifier="Kangas")
        s = m.settings; s.quality, s.mass, s.air_damping = 9, .12, 1.2; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness, s.bending_stiffness = 4, .04; s.tension_damping = s.compression_damping = 6; s.shear_damping, s.bending_damping = 4, .3; s.vertex_group_mass, s.pin_stiffness = "_kiinni", 3.0
        x = m.collision_settings; x.collision_quality, x.distance_min, x.use_self_collision, x.self_distance_min = 3, .003, False, .002; m.point_cache.frame_start, m.point_cache.frame_end = alku, loppu
        print("kärkiä", n, "kiinni", int((pin > .5).sum()), [q.name for q in ob.modifiers], file=loki)
        for q in self.osat:
            if q is not ob: q.hide_viewport = True                                         # vain paita ja törmäyspinta lasketaan
        for f in range(alku, loppu + 1):
            bpy.context.scene.frame_set(f)
            if (f - alku) % 10 == 0: print("kangas", f, file=loki)
            if liike_alku is not None and f >= liike_alku: muodot.append(self._muoto())
        for q in self.osat: q.hide_viewport = False
        if liike_alku is not None: talteen.parent.mkdir(parents=True, exist_ok=True); np.save(talteen, np.array(muodot, np.float32)); return self.liikkuva_paita(np.array(muodot, np.float32))
        self.jaadyta_paita(talteen)

    def _muoto(self):
        s2 = self.paita.modifiers["Pehmennys"]; s2.show_viewport = False; ev = self.paita.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); mw = np.array(ev.matrix_world); ev.to_mesh_clear(); return co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]

    def jaadyta_paita(self, f):
        """Laskettu muoto talteen ja paita paikalleen: sama laskos joka katselukerralla ilman uutta laskua."""
        if not f.exists(): f.parent.mkdir(parents=True, exist_ok=True); np.save(f, self._muoto().astype(np.float32))
        self.liikkuva_paita(np.load(f)[None])

    def liikkuva_paita(self, muodot):
        """Kankaan muoto joka ruudulta: aseta_paita(i) vaihtaa sen."""
        ob = self.paita; self.muodot = muodot
        for q in list(ob.modifiers):
            if q.name != "Pehmennys": ob.modifiers.remove(q)
        ob.parent = None; ob.matrix_world = PO.H.Matrix.Identity(4); ob.modifiers["Pehmennys"].show_viewport = True; self.aseta_paita(0)

    def aseta_paita(self, i): self.paita.data.vertices.foreach_set("co", self.muodot[i].astype(np.float32).ravel()); self.paita.data.update()


def numerot(h):
    for q in h.osat: q.pass_index = 9 if q.name.endswith("paita") else 10 if q.name.endswith("housut") else 11 if q.name.endswith("hius") else 8
