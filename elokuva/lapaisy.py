"""Läpimenon tarkistus: meneekö jokin pinta toisen läpi? Ajetaan Blenderissä lopullisesta geometriasta (luusto, pehmennys, kaikki muokkaimet).

tarkista(kohteet, sallitut) -> [(a, b, leikkaavia taho-pareja, syvin kohta mm)]. Tyhjä lista = kuva kelpaa näytettäväksi.
Kohde = Blender-objekti. sallitut = parit, jotka saavat koskettaa (esim. nilkka kengän sisällä), nimien osina.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def _puu(ob, dg):
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    n = len(me.vertices)
    V = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", V)
    M = np.array(ob.matrix_world)
    V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    F = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return V, F, BVHTree.FromPolygons(V.tolist(), F, epsilon=0.0)


# kasvojen sisäosat kuuluvat toistensa sisään: silmä luomien takana, hampaat suussa, ripset ja kulmat ihossa kiinni
KASVOT = (("silmat", "ripset"), ("silmat", "keho"), ("ripset", "keho"), ("kulmat", "keho"), ("hampaat", "kieli"), ("hampaat", "keho"), ("kieli", "keho"), ("ripset", "kulmat"))


def tarkista(kohteet, sallitut=KASVOT, raja_mm=.5):
    dg = bpy.context.evaluated_depsgraph_get()
    D = {o.name: _puu(o, dg) for o in kohteet if not o.hide_render}
    nimet, out = list(D), []
    for i, a in enumerate(nimet):
        for b in nimet[i + 1:]:
            if any((x in a and y in b) or (x in b and y in a) for x, y in sallitut):
                continue
            Va, Fa, Ta = D[a]
            Vb, Fb, Tb = D[b]
            parit = Ta.overlap(Tb)
            if not parit:
                continue
            # syvyys: kuinka kauas a:n leikkaavien tahojen kärjet menevät b:n pinnan sisäpuolelle ja päinvastoin
            syv = 0.0
            for V, F, T, k in ((Va, Fa, Tb, 0), (Vb, Fb, Ta, 1)):
                ks = {q for p in parit[:4000] for q in F[p[k]]}
                for q in list(ks)[:3000]:
                    p, n, _, d = T.find_nearest(V[q].tolist())
                    if p is not None and (np.array(V[q]) - np.array(p)) @ np.array(n) < 0:
                        syv = max(syv, d)
            if syv * 1000 > raja_mm:
                out.append((a, b, len(parit), round(syv * 1000, 1)))
    return sorted(out, key=lambda x: -x[3])


def sisalla(pinta, kappale, raja_mm=1.0):
    """Kuinka moni pinnan kärki on umpinaisen kappaleen (huivi, hihna, reppu) sisällä ja kuinka syvällä. (0, 0.0) = ei läpimenoa."""
    dg = bpy.context.evaluated_depsgraph_get()
    V, _, _ = _puu(pinta, dg)
    W, _, T = _puu(kappale, dg)
    lo, hi = W.min(0) - .002, W.max(0) + .002
    V = V[((V > lo) & (V < hi)).all(1)]
    r = np.random.default_rng(1)
    S = r.normal(size=(3, 3))
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    kpl, syvin = 0, 0.0
    for p in V.tolist():
        aania = 0
        for d in S.tolist():
            n, q, matka = 0, list(p), 3.0
            while n < 40:
                h = T.ray_cast(q, d, matka)
                if h[0] is None:
                    break
                n += 1
                q = [h[0][k] + d[k] * 1e-5 for k in range(3)]
            aania += n % 2
        if aania >= 2:
            e = T.find_nearest(p)[3] * 1000
            if e > raja_mm:
                kpl, syvin = kpl + 1, max(syvin, e)
    return kpl, round(syvin, 1)


def raportti(h, ass, muut=()):
    """Kaikki tarkistettavat parit yhdelle ruudulle. Palauttaa vain viat."""
    d = {o.name.split("_", 1)[1]: o for o in h.vaatteet}
    takki = d.get("huppari") or d.get("neule")
    parit = [(takki, d["reppu"]), (h.ob, d["reppu"]), (d["housut"], d["reppu"])] if "reppu" in d else []
    for k in ((ass.hu, ass.hi) if ass else ()):
        if k:
            parit += [(takki, k), (h.ob, k), (d["housut"], k)]
    if ass and ass.hu and ass.hi:
        parit += [(ass.hi, ass.hu)]
    parit += list(muut)
    out = []
    for a, b in parit:
        n, mm = sisalla(a, b)
        if n:
            out.append((a.name.split("_", 1)[-1], "->", b.name.split("_", 1)[-1], n, mm))
    # ihon leikkausreuna (vaatteen alta poistettu kohta) ei saa näkyä: jokaisen reunakärjen ulkopuolella on oltava vaate
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, _ = _puu(h.ob, dg)
    puut = [_puu(o, dg)[2] for o in (takki, d["housut"], d["kengat"]) if o]
    sivut = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (a, b) if a < b else (b, a)
            sivut[k] = sivut.get(k, 0) + 1
    reuna = {q for k, m in sivut.items() if m == 1 for q in k}
    kesk = {l: np.asarray(h.P[l])[min(max(bpy.context.scene.frame_current - 1, 0), len(h.P[l]) - 1)] for l in ("wrist.L", "wrist.R")}
    paljas = 0
    for q in reuna:
        for l, c in kesk.items():
            u = V[q] - c
            if np.linalg.norm(u) < .16:
                e = c - np.asarray(h.P["lowerarm01" + l[-2:]])[min(max(bpy.context.scene.frame_current - 1, 0), len(h.P[l]) - 1)]
                e = e / np.linalg.norm(e)
                u = u - e * (u @ e)
                u = u / (np.linalg.norm(u) + 1e-9)
                if all(T.ray_cast((V[q] - u * .004).tolist(), u.tolist(), .10)[0] is None for T in puut):
                    paljas += 1
    if paljas:
        out.append(("ranne", "leikkausreuna paljaana", paljas))
    # vyötärö: housujen yläreunan on oltava joka puolelta neuleen alla (muuten välistä näkyy tyhjää)
    V, F, _ = _puu(d["housut"], dg)
    sivut = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (a, b) if a < b else (b, a)
            sivut[k] = sivut.get(k, 0) + 1
    reuna = [q for q in {q for k, m in sivut.items() if m == 1 for q in k} if V[q][2] > V[:, 2].max() - .045]
    c = V[reuna].mean(0)
    takki_ = _puu(takki, dg)[2]
    n = 0
    for q in reuna:
        u = V[q] - c
        u[2] = 0
        u = u / (np.linalg.norm(u) + 1e-9)
        n += takki_.ray_cast((V[q] - u * .01).tolist(), u.tolist(), .25)[0] is None
    if n:
        out.append(("vyötärö", "neule ei peitä housujen reunaa", n, "/", len(reuna)))
    # keho tai housut takin ulkopuolella: törmäyspinnan kärki, josta ulospäin ei ole takkia mutta sisäänpäin on heti
    dg = bpy.context.evaluated_depsgraph_get()
    T = _puu(takki, dg)[2]
    for o in (d["housut"], h.ob):
        V, F, _ = _puu(o, dg)
        N_ = np.zeros_like(V)
        for f in F:
            n_ = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
            for q in f:
                N_[q] += n_
        N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12
        n, mm, missa = 0, 0.0, []
        for p, q in zip(V.tolist(), N_.tolist()):
            u = [p[k] + q[k] * 2e-4 for k in range(3)]
            if T.ray_cast(u, q, .05)[0] is None:
                s = T.ray_cast(u, [-x for x in q], .012)
                if s[0] is not None and s[1].dot(q) > .5 and s[3] > .001:
                    n, mm = n + 1, max(mm, s[3] * 1000)
                    missa.append(p)
        if n:
            m = np.array(missa)
            lahin = min(h.P, key=lambda l: np.linalg.norm(np.asarray(h.P[l])[min(max(f_ - 1, 0), len(h.P[l]) - 1)] - m.mean(0)) if (f_ := bpy.context.scene.frame_current) else 9)
            out.append((o.name.split("_", 1)[-1], "takin läpi", n, round(mm, 1), lahin, np.round(m.min(0), 2).tolist(), np.round(m.max(0), 2).tolist()))
    return out


def pyora(h, p, raja_mm=1.5):
    """Osuuko hän pyörään muualla kuin kahvoissa, polkimissa ja satulassa? Syvyys mm. Sallitut kosketukset raportoidaan vain, jos ne uppoavat liikaa."""
    dg = bpy.context.evaluated_depsgraph_get()
    d = {o.name.split("_", 1)[1]: o for o in h.vaatteet}
    oma = {"keho": h.ob, "housut": d["housut"], "kengat": d["kengat"], "neule": d.get("huppari") or d.get("neule")}
    sallittu = {("keho", "kahvat"): 2.5, ("kengat", "polkimen kumit"): 6.0, ("kengat", "polkimen runko"): 6.0, ("housut", "satula"): 45.0, ("neule", "satula"): 45.0}
    A_ = {n: _puu(o, dg) for n, o in oma.items()}
    out = []
    for o in p.osat:
        osa = o.name.split(".")[0]
        if osa in ("ketju", "napa ja pinnat"):
            continue
        V, F, T = _puu(o, dg)
        lo, hi = V.min(0) - .03, V.max(0) + .03
        for n, (Vh, Fh, Th) in A_.items():
            parit = Th.overlap(T)
            if not parit:
                continue
            # syvyys: kuinka syvällä pyörän osan sisällä hänen pintansa kärjet ovat (ja päinvastoin)
            syv = 0.0
            for X, Y, k, VV, FF in ((Vh, T, 0, Vh, Fh), (V, Th, 1, V, F)):
                ks = {q for a in parit[:6000] for q in FF[a[k]]}
                for q in list(ks)[:2500]:
                    c, nn, _, e = Y.find_nearest(VV[q].tolist())
                    if c is not None and (np.array(VV[q]) - np.array(c)) @ np.array(nn) < 0:
                        syv = max(syv, e)
            if syv * 1000 > sallittu.get((n, osa), raja_mm):
                out.append((n, "<->", osa, round(syv * 1000, 1)))
    return out
