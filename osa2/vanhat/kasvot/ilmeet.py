"""Ilmeet läpipiirrettynä filmistä (kasvosiirto.py): lihakset, katse ja pään liike ovat kaikki tallenteesta, mitään ei koodata."""
import math

import numpy as np

KORKO = 1.35                                                                             # piirretty ilme on hieman suurempi kuin filmattu
VIIVAT = [([33, 246, 161, 160, 159, 158, 157, 173, 133], 1.5), ([263, 466, 388, 387, 386, 385, 384, 398, 362], 1.5), ([70, 63, 105, 66, 107], 1.3), ([300, 293, 334, 296, 336], 1.3), ([78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], 1.3), ([78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308], .7), ([98, 97, 2, 326, 327], .6)]
VOIMA = dict(hymy=1.05, hymy_hidas=.88, hymy_ujo=.9, katse_alas=1.2, haikeus_poika=1.05, haikeus_hidas=1.1, hymy_pieni=1.3, suru=1.0, viha=1.1)                                                                 # arka hymy on pieni: ei liioittelua
_d = {}


def tila(t, jaksot):
    """(lihakset, pään kulmat, katse) hetkellä t. jaksot = [(musiikin hetki, pätkä, filmin hetki)], väliin pehmeä vaihto; pätkän sisällä filmin oma vauhti."""
    from kasvosiirto import MO, YKSIKOT
    if not _d: _d.update(np.load(MO / "lihakset.npz"))
    def pat(n, f):
        T = _d[f"{n}_t"]
        if f > T[-1]: j = .5 * abs(((f - T[-1]) % 2.4) - 1.2) / 1.2; f = T[-1] - .5 + j                                                            # loppuun ehtinyt ilme elää viimeisen puolen sekunnin sisällä
        i = int(np.clip(np.searchsorted(T, f), 0, len(T) - 1)); return np.r_[_d[f"{n}_w"][i] * VOIMA.get(n, KORKO), _d[f"{n}_kul"][i], _d[f"{n}_kat"][i]]
    k = max(i for i, j in enumerate(jaksot) if t >= j[0] - 1e-6); v = lambda j: j[3] if len(j) > 3 else 1.0; a, n, f = jaksot[k][:3]; x = pat(n, f + (t - a) * v(jaksot[k]))      # neljäs luku = filmin vauhti: pieni luku pitää alun rauhallisen kasvon
    if k and t - a < .6: e = jaksot[k - 1]; u = (t - a) / .6; u = u * u * (3 - 2 * u); x = pat(e[1], e[2] + (t - e[0]) * v(e)) * (1 - u) + x * u
    return {l: min(1.05, float(w)) for n, w in zip(_d["nimet"], x[:-5]) for l in YKSIKOT[str(n)]}, x[-5:-2], x[-2:]


def kasvoille(h, e, ajat, jaksot):
    """Pään liike ja katse esitykseen e. Palauttaa lihasten käyrät ja mitan piirrosten valintaan."""
    import liike as M
    T = [tila(t, jaksot) for t in ajat]; n = len(ajat); A = {l: np.array([x[0].get(l, 0) for x in T]) for l in h.yksikot}; kul, kat = np.radians([x[1] for x in T]), np.radians([x[2] for x in T]); ax = lambda v, x: M.kierto_akselista(np.tile(np.array(v, float), (n, 1)), x); H0 = e.G["head"].copy()
    e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H0 @ ax((0, 1, 0), kul[:, 1]) @ ax((1, 0, 0), kul[:, 0]) @ ax((0, 0, 1), kul[:, 2]) @ np.transpose(H0, (0, 2, 1)))
    for p in "LR": e.G[f"eye.{p}"] = e.G["head"] @ ax((0, 1, 0), kat[:, 0]) @ ax((1, 0, 0), kat[:, 1])
    return A, np.concatenate([np.array(list(A.values())).T * .30, kul * .8, kat * .5], 1)


def avaimet(h, ruudut, A):
    import bpy
    for ob in h.kasvot:
        sk = ob.data.shape_keys
        for kb in sk.key_blocks[1:]: kb.value = 0.0
        ac = bpy.data.actions.new(ob.name + "_ilme"); sk.animation_data_create()
        for l, w in A.items():
            if l in sk.key_blocks and w.max() > 1e-4: h._kayra(ac, f'key_blocks["{l}"].value', ruudut, w[:, None], yksi=True)
        sk.animation_data.action = ac
        if hasattr(ac, "slots") and len(ac.slots): sk.animation_data.action_slot = ac.slots[0]


def viivat(h, o, koko):
    """Luomien, kulmien, nenän ja suun viivat kasvoverkon omista pisteistä: rivit (viiva, x, y, leveys)."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wc
    from kasvosiirto import MO
    vk = np.searchsorted(h.kay, np.load(MO / "lihakset.npz")["pohja"]); ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); mw = ev.matrix_world; f = lambda i: wc(o.s, o.s.camera, mw @ me.vertices[int(vk[i])].co); x, y = f(10), f(152); mi = math.hypot((x.x - y.x) * koko[0], (x.y - y.y) * koko[1]) / 260
    r = [[q, f(i).x * koko[0], (1 - f(i).y) * koko[1], max(.4, lev * mi)] for q, (V, lev) in enumerate(VIIVAT) for i in V]; ev.to_mesh_clear(); return np.array(r, np.float32)
