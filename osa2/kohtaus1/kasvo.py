"""Kasvot tallenteesta: Kullervon poika lähikuvassa järveltä päin. Ilmeet eivät ole koodattuja vaan luettu pisteinä vanhasta filmistä (Angry Boy 1950, public domain) ja siirretty hänen kasvolihaksilleen (kasvosiirto.py)."""
import math
import pathlib

import bpy
import numpy as np

import liike as M
import paikat1 as P1
import piirros
import poika as PO

C = PO.H.C
MITAT = pathlib.Path(__file__).resolve().parents[2] / "build/osa2/mocap"
KAMERA_B = ((-.55, 7.35, 1.62), (.72, 4.10, 1.96), 50)                                   # veden päältä rannalle, poika rinnasta ylös


def nakyma(o, KR, lihakset=None, paa=None, katse=None, tuuli=None):
    """Poika seisoo rannalla kasvot järvelle. lihakset(t) -> {yksikkö: 0..1}, paa(t) -> (nyökkäys, kääntö, kallistus) asteina filmistä, katse(t) -> maailman piste."""
    h = PO.Poika(puoli=1); a = math.pi; x, y = P1.POIKA; z = float(KR.maa(x, y))
    e = PO.Seiso(h.luut, "77_02", [(o.t0, 1.0), (o.t1, 1.0 + (o.t1 - o.t0) * .5)], o.t, suunta=a, paikka=(0, 0), rauha=.6).suorista(a, 4.0)
    P = e.P(); kes = (P["foot.L"] + P["foot.R"])[0] / 2; e.L = e.L - kes * [1, 0, 1] + np.array([x, z, -y]); e._hengita(1.0)
    e.rennot(a) if hasattr(e, "rennot") else None
    if katse is not None:
        kp = np.array([PO.keho(katse(t)) for t in o.t]); e.katso(kp, .55); e.katse(kp, .8)
    if paa is not None:
        q = np.radians(np.array([paa(t) for t in o.t])); Y = np.array([0, 1.0, 0]); ete = np.array([math.sin(a), 0, math.cos(a)]); siv = np.cross(Y, ete); n = len(o.t); k = lambda ax, v: M.kierto_akselista(np.tile(ax, (n, 1)), v)
        e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, k(Y, q[:, 1]) @ k(siv, q[:, 0]) @ k(ete, q[:, 2]))
    A = {n: np.zeros(len(o.t)) for n in h.yksikot}
    if lihakset is not None:
        for i, t in enumerate(o.t):
            for n, w in lihakset(t).items(): A[n][i] = w
    S = np.concatenate([np.array(list(A.values())).T * .35, e.P()["head"]], 1); idx = piirros.pida(S, 2, 6, .035)
    e.G = {l: g[idx] for l, g in e.G.items()}; e.L = e.L[idx]
    h.tuulessa((.9, .3), .22) if tuuli is None else h.tuulessa((.9, .3), tuuli)
    h.esita(e, o.ruudut, kourat=.3)
    for ob in h.kasvot:
        sk = ob.data.shape_keys
        for kb in sk.key_blocks[1:]: kb.value = 0.0
        ac = bpy.data.actions.new(ob.name + "_ilme"); sk.animation_data_create()
        for n, w in A.items():
            if n in sk.key_blocks and np.abs(w).max() > 1e-4: h._kayra(ac, f'key_blocks["{n}"].value', o.ruudut, w[idx][:, None], yksi=True)
        sk.animation_data.action = ac
        if hasattr(ac, "slots") and len(ac.slots): sk.animation_data.action_slot = ac.slots[0]
    for q in h.osat: q.pass_index = 9 if q.name.endswith("neule") else 10 if q.name.endswith("housut") else 11 if q.name.endswith("hius") else 8
    h.e, h.idx = e, idx; return h


VIIVAT = [([33, 246, 161, 160, 159, 158, 157, 173, 133], 1.7), ([263, 466, 388, 387, 386, 385, 384, 398, 362], 1.7), ([33, 7, 163, 144, 145, 153, 154, 155, 133], .7), ([263, 249, 390, 373, 374, 380, 381, 382, 362], .7),
          ([70, 63, 105, 66, 107], 2.0), ([300, 293, 334, 296, 336], 2.0), ([78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], 1.5), ([78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308], 1.0), ([84, 17, 314], .8), ([64, 98, 97, 2, 326, 327, 294], .9)]


def viivat(h, o, koko):
    """Läpipiirroksen viivat: luomet, kulmat, suu ja nenä kasvoverkon omista pisteistä tämän ruudun asennossa. Rivit (viiva, x, y, leveys)."""
    from bpy_extras.object_utils import world_to_camera_view as wc
    from mathutils import Vector
    if not hasattr(h, "_vk"): h._vk = np.load(MITAT / "lihakset.npz")["idx"]
    ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); mw = ev.matrix_world; R = []; f = lambda i: wc(o.s, o.s.camera, mw @ me.vertices[int(h._vk[i])].co)
    a, b = f(10), f(152); mitta = math.hypot((a.x - b.x) * koko[0], (a.y - b.y) * koko[1]) / 260
    for k, (P, lev) in enumerate(VIIVAT):
        for i in P: q = f(i); R.append([k, q.x * koko[0], (1 - q.y) * koko[1], max(.5, lev * mitta)])
    ev.to_mesh_clear(); return np.array(R, np.float32)


def tausta(o, KR):
    """Rannan takana lepikkoa ja kuusia, jotta lähikuva ei ole tyhjä: tupsukasoja kuin havuissa."""
    r = np.random.default_rng(5); v0, f0 = KR.pallo(2); V, F, n = [], [], 0
    for x in np.arange(-13, 13, .8):
        kork = 2.2 + 1.6 * math.sin(x * .7) + r.uniform(-.5, 1.4)
        for _ in range(26):
            s = r.uniform(.35, .75); p = np.array([x + r.normal(0, .7), -8.2 + r.normal(0, .9), 1.4 + kork * r.random() ** .8]); v = v0 * s * r.uniform(.8, 1.2, 3) + p; V.append(v); F.append(f0 + n); n += len(v)
    ob = KR.Q.verkko("lepikko", np.concatenate(V), np.concatenate(F), KR.aine("Lepikko", lambda s, P: s.vari(s.ala(s.kohina(P, 1.5, 3, .6), .35, .65), (.05, .10, .035), (.24, .30, .09)), .95, True), dict(suunta=np.tile([0, 0, 1.0], (n, 1))), silea=True); KR.aseta_id(ob, "neulaset"); return ob
