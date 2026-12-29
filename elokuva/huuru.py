"""Hengityshuuru: jokaisella uloshengityksellä muutama pehmeä pilvi suusta. Pilvi lähtee hänen vauhdillaan ja jää ilmaan, joten pyöräillessä se jää taakse."""
import bpy
import numpy as np

import paikat as Q
from solmut import uusi


def _aine(vari, valo, aurinko=0.0, yo=0.0):
    """aurinko > 0: huuru kirkasta taivasta vasten. Se vain lisää valoa, joten pinta ei arvota sädettä: 2 näytteellä harva reuna jätti taivaalle tummia pisteitä (4K, 28.12.2026)."""
    m, s, ul = uusi("Huuru")
    p = s.n("ShaderNodeTexCoord", ulos="Object")
    oi = s.n("ShaderNodeObjectInfo")
    r = s.v("LENGTH", p)
    k = s.kohina(s.v("ADD", s.v("SCALE", p, sk=1.0), s.v("SCALE", (17.0, 31.0, 7.0), sk=oi.outputs["Random"])), 1.5, 5, .62)
    f = s.m("MULTIPLY", s.m("SUBTRACT", 1, s.ala(s.m("ADD", r, s.m("MULTIPLY", s.m("SUBTRACT", k, .5), 1.5)), .05, .95)), s.m("SUBTRACT", 1, s.ala(r, .70, 1.0)))
    f = s.m("MULTIPLY", f, oi.outputs["Alpha"])
    if aurinko:
        s.t.links.new(s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeBsdfTransparent"), 1: s.n("ShaderNodeEmission", {"Color": (1.0, .90, .76), "Strength": s.m("MULTIPLY", f, aurinko)})}).outputs[0], ul.inputs[0])
        return m
    if yo:                                                                                    # yöllä sama: tavallinen huuru arpoi joka pisteessä yhden kohtauksen lampuista, ja 4K:ssa se kimalsi pisteinä paidassa ja seinällä (29.12.2026)
        s.t.links.new(s.n("ShaderNodeMixShader", {0: f, 1: s.n("ShaderNodeBsdfTransparent"), 2: s.n("ShaderNodeEmission", {"Color": (.52, .62, .82), "Strength": yo})}).outputs[0], ul.inputs[0])
        return m
    e = s.n("ShaderNodeAddShader", {0: s.n("ShaderNodeEmission", {"Color": vari, "Strength": valo}), 1: s.n("ShaderNodeBsdfTranslucent", {"Color": (.55, .58, .62)})})
    mx = s.n("ShaderNodeMixShader", {0: f, 1: s.n("ShaderNodeBsdfTransparent"), 2: e})
    s.t.links.new(mx.outputs[0], ul.inputs[0])
    return m


class Huuru:
    def __init__(self, o, h, vali=2.7, voima=1.0, vari=(.50, .56, .70), valo=.17, tuuli=(.05, .04, .02), siemen=2, kesto=2.0, kerralla=7, aurinko=0.0, yo=0.0):
        from hahmo import Ihminen
        r = np.random.default_rng(siemen)
        n = len(o.t)
        su = (h.P["oris05"] if "oris05" in h.P else h.P["head"])[:n]
        G = h.Gb["head"][-n:]
        ete = G @ np.array([0, -1.0, 0])
        su = su + ete * .035
        dt = 1 / o.fps if hasattr(o, "fps") else 1 / 24
        nop = np.gradient(su, dt, axis=0) if n > 2 else np.zeros_like(su)
        m, self.obs = _aine(vari, valo, aurinko, yo), []
        vau = float(np.linalg.norm(nop, axis=1).mean())                              # liikkeessä pilvet niin tiheään, että ne sulavat yhdeksi vanaksi
        askel = .13 if vau < 1 else min(.13, .11 / vau)
        if vau >= 1:
            kerralla = int(.60 / askel)
        ohut = (askel / .13) ** .6
        t0 = o.t[0] - 1.6
        while t0 < o.t[-1]:
            for j in range(kerralla):
                a0 = t0 + askel * j + r.uniform(0, .05 * askel / .13)
                i0 = int(np.clip(round((a0 - o.t[0]) / dt), 0, n - 1))
                a = o.t - a0
                elo = np.clip(a, 0, kesto)
                k = 2.4                                                              # ilmanvastus: vauhti sammuu nopeasti
                v0 = nop[i0] + ete[i0] * (1.45 - .95 * j / max(kerralla - 1, 1)) * r.uniform(.85, 1.15) + r.normal(0, .10, 3)      # puhalluksen alku lentää pisimmälle: vana suusta poispäin, ei pallo
                P0 = su[i0] if a0 >= o.t[0] else su[0] + nop[0] * (a0 - o.t[0])
                P = P0 + v0 * ((1 - np.exp(-k * elo)) / k)[:, None] + (np.array(tuuli) + [0, 0, .05]) * elo[:, None]
                P = np.where((a < 0)[:, None], su, P)
                koko = np.where((a < 0) | (a > kesto), .0005, (.022 + .19 * np.sqrt(elo)) * r.uniform(.6, 1.35))
                al = np.where((a < 0) | (a > kesto), 0, .34 * voima * ohut * (1 if vau < 1 else 1.25 - .9 * j / kerralla) * np.clip(elo / .10, 0, 1) * np.exp(-elo / .52) * np.clip((kesto - elo) / .5, 0, 1))
                if al.max() < .004:
                    continue
                ob = Q.verkko("huuru", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m)
                ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False
                ac = bpy.data.actions.new("huuru")
                ob.animation_data_create()
                Ihminen._kayra(ac, "location", o.ruudut, P)
                Ihminen._kayra(ac, "scale", o.ruudut, np.repeat(koko[:, None], 3, 1))
                Ihminen._kayra(ac, "color", o.ruudut, np.stack([0 * al + 1, 0 * al + 1, 0 * al + 1, al], 1))
                ob.animation_data.action = ac
                if len(ac.slots):
                    ob.animation_data.action_slot = ac.slots[0]
                self.obs.append(ob)
            t0 += vali * r.uniform(.9, 1.12)
        self.o = o
        o.joka(self.paivita)

    def paivita(self, t, i):
        if self.obs and not self.obs[0].constraints:
            for ob in self.obs:
                c = ob.constraints.new("TRACK_TO")
                c.target, c.track_axis, c.up_axis = self.o.kam, "TRACK_Z", "UP_Y"
