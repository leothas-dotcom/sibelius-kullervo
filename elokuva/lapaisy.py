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


MAAT = ("hanki", "harju_", "penger", "ranta_tarkka", "laiturilumi")


def pyora_maassa(o, p, ruudut):
    """Renkaiden ja seisontatuen alin kohta oikeaan maan verkkoon nähden: [(osa, ruutu, m, etäisyys kameraan m)], + = ilmassa, - = maan sisässä.
    Niko huomasi 28.12.2026, että pyörä leijui pysäkillä: 8 cm. Mikään mittari ei ollut katsonut esineen ja maan väliä."""
    s, ulos = o.s, []
    osat = {"takarengas": p.taka.children_recursive, "eturengas": p.etu.children_recursive, "seisontatuki": [q for q in p.osat if q.name.startswith("seisontatuki")]}
    piilossa = [q for q in s.objects if q.hide_viewport and (q.name.startswith(MAAT) or q in p.osat)]
    for q in piilossa:
        q.hide_viewport = False
    for i in ruudut:
        s.frame_set(int(o.ruudut[i]))
        for fn in o.paivitykset:
            try:
                fn(o.t[i], i)
            except (KeyError, TypeError, AttributeError, IndexError):                         # NOPEA=1 ei rakenna metsää eikä lunta: niiden päivitys ohitetaan
                pass
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for osa, L in osat.items():
            V = [_puu(q, dg)[0] for q in L if q.type == "MESH"]
            if not V:
                continue
            V = np.concatenate(V)
            c, valit = V[V[:, 2].argmin()], []
            for dx, dy in ((0, 0), (.035, 0), (-.035, 0), (0, .035), (0, -.035)):                  # keskeltä ja viereltä: aivan renkaan alla säde voi livahtaa renkaan ja tien välistä
                z = float(c[2]) + .9
                for _ in range(120):
                    ok, q, _n, _i, ob, _m = s.ray_cast(dg, (float(c[0]) + dx, float(c[1]) + dy, z), (0, 0, -1), distance=6)
                    if not ok:
                        break
                    if ob.name.startswith(MAAT):
                        valit.append(float(c[2]) - q.z)
                        break
                    z = q.z - 7e-4
            maa = getattr(getattr(o, "hanki", None), "maa", None)
            if not valit and maa is not None:                                                  # lumi rakentuu vasta kuvassa: silloin verrataan maan korkeusfunktioon
                valit += [float(c[2]) - float(q) for q in np.asarray(maa(np.array([float(c[0])]), np.array([float(c[1])])), float).ravel()[:1]]
            kp = np.asarray(o.kP[i], float) if getattr(o, "kP", None) is not None else c + 9.0
            ulos.append((osa, i, min(valit) if valit else None, float(np.linalg.norm(kp - np.asarray(c, float)))))            # viimeisenä etäisyys kameraan: lähikuvassa näkyy jo 5 mm
    for q in piilossa:
        q.hide_viewport = True
    return ulos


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


# ---------- nopea mittari: joka ruutu, kehon osat kapseleina luiden mukana ----------
#
# Kehon osa = kapseli luun ympärillä, mutta paksuus ei ole arvattu luku vaan mitattu hahmon omasta verkosta: säde riippuu kohdasta luun suunnassa ja suunnasta sen ympäri.
# Liikkuva osa = saman verkon kärjet (vaate tai iho), jotka kulkevat luiden painoilla. Syvyys on aina: kuinka monta metriä kärki on toisen pinnan sisäpuolella.

KOSKETUS = .006                                                                       # tarkoitettu kosketus saa painua näin paljon
ESINE = .003                                                                          # avain on kuusi milliä paksu: enempää se ei voi upota ihoon näkymättä
SORMET = [f"finger{s}-{k}" for s in range(1, 6) for k in (1, 2, 3)]
_JATKE = {f"finger{s}-3" for s in range(1, 6)}
_MITAT = {}                                                                           # sama hahmo ja asu mitataan kerran


def _osan_nimi(luu):
    l, _, p = luu.partition(".")
    for alku, osa in (("finger", "sormet"), ("metacarpal", "kämmen"), ("wrist", "kämmen"), ("lowerarm", "kyynärvarsi"), ("upperarm", "olkavarsi"), ("upperleg", "reisi"), ("lowerleg", "sääri"), ("foot", "jalkaterä"), ("toe", "jalkaterä"),
                      ("spine", "vartalo"), ("root", "vartalo"), ("pelvis", "vartalo"), ("breast", "vartalo"), ("clavicle", "vartalo"), ("shoulder", "vartalo"), ("neck", "kaula")):
        if l.startswith(alku):
            return osa + (f".{p}" if p and osa != "vartalo" else "")
    return "pää"


class Kapselit:
    """Yhden hahmon osat lepoasennossa. h = hahmo.Ihminen. Kaikki Blenderin akseleissa."""
    NS, NF = 14, 36

    def __init__(self, h):
        import hahmo as H
        self.h, C = h, H.C
        self.luut = [l for l in h.luut if _osan_nimi(l) != "pää" or l == "head"]          # kasvojen luut kulkevat pään mukana
        self.ix = {l: i for i, l in enumerate(self.luut)}
        J = lambda l: C @ h.luut[l]["paa"]
        V, W, L = [], [], []
        for o in [h.ob, *h.vaatteet]:
            laji = o.name.split("_", 1)[1]
            if laji not in ("keho", "neule", "huppari", "housut", "kengat"):
                continue
            me = o.data
            n = len(me.vertices)
            v = np.empty(n * 3, np.float32)
            me.vertices.foreach_get("co", v)
            w = np.zeros((n, len(self.luut)), np.float32)
            g = [self.ix.get(q.name, self.ix["head"] if q.name in h.luut else -1) for q in o.vertex_groups]
            for i, q in enumerate(me.vertices):
                for x in q.groups:
                    if x.group < len(g) and g[x.group] >= 0:
                        w[i, g[x.group]] += x.weight
            ok = w.sum(1) > 1e-6
            V.append(v.reshape(-1, 3)[ok]); W.append(w[ok]); L += [laji] * int(ok.sum())
        V, W, L = np.concatenate(V).astype(float), np.concatenate(W), np.array(L)
        W /= W.sum(1, keepdims=True)
        osa = np.array([_osan_nimi(self.luut[i]) for i in W.argmax(1)])
        for p in "LR":
            osa[(L == "kengat") & (V[:, 0] * (1 if p == "L" else -1) > 0)] = f"jalkaterä.{p}"
        # polvi: se kohta housuista, joka osuu maahan ja seinään ensin
        for p in "LR":
            m = (L == "housut") & (np.linalg.norm(V - J(f"lowerleg01.{p}"), axis=1) < .105)
            osa[m] = f"polvi.{p}"
        self.V, self.W, self.L, self.osa = V, W, L, osa
        r = np.random.default_rng(1)
        ota = []
        for q in np.unique(osa):
            i = np.flatnonzero(osa == q)
            ota.append(i if len(i) <= 420 else r.choice(i, 420, replace=False))
        i = np.concatenate(ota)
        self.v, self.o, self.l = V[i], osa[i], L[i]
        j = np.argsort(-W[i], 1)[:, :5]
        w = np.take_along_axis(W[i], j, 1)
        self.j, self.w = j, w / w.sum(1, keepdims=True)
        self.alut = [int(np.flatnonzero(self.o == q)[0]) for q in np.unique(self.o)]       # osat ovat peräkkäin
        self.nro = {q: np.flatnonzero(self.o == q) for q in np.unique(self.o)}
        # neuleen väljyys: näin paljon kylki ja hiha antavat periksi, ennen kuin käsivarsi itse on toisen osan sisällä
        from mathutils.kdtree import KDTree
        kd = KDTree(len(h.v))
        for n, x in enumerate(h.v @ C.T):
            kd.insert(x, n)
        kd.balance()
        ihoon = lambda m: float(np.median([kd.find(x)[2] for x in V[m].tolist()])) if m.any() else 0.0
        self.valjyys = ihoon((osa == "vartalo") & (L == "neule") & (V[:, 2] < J("spine02")[2]))
        self.hiha = ihoon(np.char.startswith(osa, "kyynärvarsi") & (L == "neule"))
        # kapselit: (osa, luu, alku, loppu, säteet)
        self.kaps = []
        jatko = lambda a, b: (J(a), J(b))
        for p in "LR":
            for a, b in (("upperleg01", "upperleg02"), ("upperleg02", "lowerleg01"), ("lowerleg01", "lowerleg02"), ("lowerleg02", "foot"), ("lowerarm01", "lowerarm02"), ("lowerarm02", "wrist")):
                x, y = jatko(f"{a}.{p}", f"{b}.{p}")
                m = np.isin(osa, [_osan_nimi(f"{a}.{p}"), *([f"polvi.{p}"] if "leg" in a else [])]) & (L != "keho")
                self._kapseli(_osan_nimi(f"{a}.{p}"), f"{a}.{p}", x, y, V[m])
            x, y = jatko(f"wrist.{p}", f"finger3-1.{p}")
            self._kapseli(f"kämmen.{p}", f"wrist.{p}", x, y, V[(osa == f"kämmen.{p}") & (L == "keho")])
            for l in SORMET:
                l_ = f"{l}.{p}"
                x = J(l_)
                y = C @ h.luut[l_]["loppu"] if l in _JATKE else J(f"{l[:-1]}{int(l[-1]) + 1}.{p}")
                m = (W[:, self.ix[l_]] > .45) & (L == "keho")
                self._kapseli(f"sormet.{p}", l_, x, y, V[m])
        va = ["spine05", "spine04", "spine03", "spine02", "spine01", "neck01"]
        m = (osa == "vartalo") & (L != "keho")
        for a, b in zip(va, va[1:]):
            self._kapseli("vartalo", a, J(a), J(b), V[m])
        c = V[(osa == "pää") & (L == "keho")]
        k = (c.min(0) + c.max(0)) / 2
        self._kapseli("pää", "head", np.array([k[0], k[1], c[:, 2].min()]), np.array([k[0], k[1], c[:, 2].max()]), c)

    def _kapseli(self, osa, luu, a, b, P):
        d = b - a
        L = float(np.linalg.norm(d))
        d = d / L
        e = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [0, 1.0, 0])
        e /= np.linalg.norm(e)
        f = np.cross(d, e)
        q = P - a
        s = q @ d / L
        m = (s > -.35) & (s < 1.35)
        x, y, s = q[m] @ e, q[m] @ f, s[m]
        r, fi = np.hypot(x, y), np.arctan2(y, x)
        if len(r) < 8:
            return
        S, F = np.meshgrid((np.arange(self.NS) + .5) / self.NS, (np.arange(self.NF) + .5) / self.NF * 2 * np.pi - np.pi, indexing="ij")
        km = float(np.median(r))
        ds = (S.ravel()[:, None] - s) * L
        df = np.angle(np.exp(1j * (F.ravel()[:, None] - fi))) * km
        u = np.exp(-(ds ** 2 + df ** 2) / (2 * max(.004, .16 * km) ** 2)) + 1e-9 * np.exp(-(ds ** 2 + df ** 2) / (2 * km ** 2 + 1e-6)) + 1e-30
        self.kaps.append((osa, luu, a, d, e, f, L, ((u * r).sum(1) / u.sum(1)).reshape(S.shape)))
        self.kaps[-1] += (float(self.kaps[-1][7].max()) + L / 2,)

    # ----- ruutu -----
    def asento(self):
        """Luiden kierrot ja paikat nykyisestä ruudusta: lepoasennosta maailmaan."""
        a = self.h.arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
        A = np.array(a.matrix_world)
        if not hasattr(self, "kaanto"):
            self.kaanto = np.array([np.linalg.inv(np.array(self.h.arm.data.bones[l].matrix_local)) for l in self.luut])
        M = np.array([a.pose.bones[l].matrix for l in self.luut])
        self.M = A @ M @ self.kaanto
        T = np.einsum("nk,nkab->nab", self.w, self.M[self.j])
        self.p = np.einsum("nab,nb->na", T[:, :3, :3], self.v) + T[:, :3, 3]
        return self.p

    def poikki(self, osa):
        """Kahdeksan suuntaa kohtisuoraan osan luuta vastaan nykyisessä ruudussa."""
        luu, d = next((k[1], k[3]) for k in self.kaps if k[0] == osa)
        d = self.M[self.ix[luu]][:3, :3] @ d
        e = np.cross(d, [1.0, 0, 0] if abs(d[0]) < .7 else [0, 1.0, 0])
        e /= np.linalg.norm(e)
        f = np.cross(d, e)
        return [(e * np.cos(q) + f * np.sin(q)).tolist() for q in np.arange(8) * np.pi / 4 + .2]

    def syvyys(self, P, osat, kaikki=False):
        """Kuinka syvällä pisteet P ovat annettujen osien sisällä: (syvyys m, osan luu) syvimmästä kohdasta ja pisteen numero, osa kerrallaan."""
        out, joka = {}, np.full(len(P), -1.0)
        kes = P.mean(0)
        lev = np.sqrt(((P - kes) ** 2).sum(1).max())
        for osa, luu, a, d, e, f, L, R, iso in self.kaps:
            if osa not in osat:
                continue
            M = self.M[self.ix[luu]]
            if np.linalg.norm((kes - M[:3, 3]) @ M[:3, :3] - a - d * L / 2) > lev + iso:          # kaukana
                continue
            q = (P - M[:3, 3]) @ M[:3, :3] - a                                         # jäykkä kierto: käänteinen on transpoosi
            s = q @ d / L
            m = np.flatnonzero((s >= 0) & (s < 1) & ((q * q).sum(1) < (L + .30) ** 2))
            if not len(m):
                continue
            x, y = q[m] @ e, q[m] @ f
            r = np.hypot(x, y)
            y_ = R[(s[m] * self.NS).astype(int), ((np.arctan2(y, x) + np.pi) / (2 * np.pi) * self.NF).astype(int) % self.NF] - r
            joka[m] = np.maximum(joka[m], y_)
            i = int(y_.argmax())
            if y_[i] > out.get(osa, (0,))[0]:
                out[osa] = (float(y_[i]), int(m[i]), luu)
        return joka if kaikki else out


class Talonpinnat:
    """Kuisti, raput, seinä, ovi, karmi ja heloitus samoista laudoista, joista talo on rakennettu (talo.Laudat). Julkisivu on korkeuskartta: missä kohdassa y edestä katsoen alkaa puu."""
    D = .005
    kaikki = []                                                                       # (nimi, 8 kulmaa) joka laudasta, kerätään rakennettaessa

    def __init__(self, talo):
        import talo as TA
        self.ta, self.TA = talo, TA
        self.x0, self.z0 = -4.2, .30
        nx, nz = int(9.4 / self.D), int(2.75 / self.D)
        self.Y = np.full((nx, nz), 9.0)
        self.tolpat = []
        for nimi, V in Talonpinnat.kaikki:
            lo, hi = V.min(0), V.max(0)
            if nimi in ("vuori", "valkoiset", "karmi", "puitteet", "runko") and lo[2] < 3.0 and lo[1] < .30 and lo[1] > -.2 and hi[0] < 5.2:
                self._laatta(lo[0], hi[0], lo[2], hi[2], lo[1])
            if nimi == "kuistin_valkoiset" and hi[2] < 3.3 and lo[2] < TA.LAT + 1.9:
                self.tolpat.append((lo, hi))
        for n, (a, b, c, d) in talo.aukot.items():                                     # lasit
            if n != "ovi":
                self._laatta(a, b, c, d, .045)
        k = TA.PIELI_X, TA.PIELI_L / 2, TA.LAT
        self._laatta(k[0] - k[1], k[0] + k[1], k[2], k[2] + TA.PALA_Z[0], TA.PIELI_Y)
        self._laatta(k[0] - k[1], k[0] + k[1], k[2] + TA.PALA_Z[1], k[2] + TA.OVI_K, TA.PIELI_Y)
        self.Ypala = self.Y.copy()
        Y, self.Y = self.Y, self.Ypala
        self._laatta(k[0] - k[1], k[0] + k[1], k[2] + TA.PALA_Z[0], k[2] + TA.PALA_Z[1], TA.PIELI_Y)
        self.Y = Y
        # ovi ja sen heloitus saranan akseleissa
        self.ovi = [(np.array([0, 0, 0]), np.array([TA.OVI_L, .049, TA.OVI_K - .038]), "ovi")]
        for q in talo.saranat.children_recursive:
            if q.type == "MESH" and q.name.split(".")[0] in ("lukko", "peitelevy", "kahvalevy", "kahva", "kahvan_paa"):
                M = np.eye(4)
                x = q
                while x is not None and x != talo.saranat:
                    M, x = np.array(x.matrix_basis) @ M, x.parent
                v = np.array([p.co for p in q.data.vertices]) @ M[:3, :3].T + M[:3, 3]
                self.ovi.append((v.min(0), v.max(0), "kahva" if "kahva" in q.name else "lukko"))
        self.raput = [(TA.KU_X, -TA.KU_Y, TA.LAT, "kuistin lattia")] + [(.65, -TA.KU_Y - (i + 1) * TA.ETENEMA, TA.LAT - (i + 1) * TA.NOUSU, f"rappu {3 - i}") for i in range(3)]

    def _laatta(self, a, b, c, d, y):
        i0, i1, k0, k1 = (int(round(q / self.D)) for q in (a - self.x0, b - self.x0, c - self.z0, d - self.z0))
        w = (slice(max(i0, 0), max(i1, 0)), slice(max(k0, 0), max(k1, 0)))
        self.Y[w] = np.minimum(self.Y[w], y)

    def syvyys(self, P, t, sarana=None):
        """[(pinta, syvyys n)] pisteille P hetkellä t. sarana = (paikka, kulma), jos ovi on auki."""
        out = []
        x, y, z = P.T
        for b, y0, zt, nimi in self.raput:
            d = np.minimum.reduce([zt - z, b - np.abs(x), y - y0, .60 - y])
            out.append((nimi, np.where(z > zt - .60, d, 0)))
        i, k = ((x - self.x0) / self.D).astype(int), ((z - self.z0) / self.D).astype(int)
        m = (i >= 0) & (i < self.Y.shape[0]) & (k >= 0) & (k < self.Y.shape[1]) & (z > np.where(np.abs(x) < self.TA.KU_X, self.TA.LAT + .001, .4))
        mu = self.ta.murtuu
        Y = self.Ypala if mu is None or (isinstance(mu, (int, float)) and t < mu) else self.Y
        s = np.zeros(len(P))
        s[m] = y[m] - Y[i[m], k[m]]
        # aukon reunassa lyhin tie ulos on sivulle: karmi, listat ja rimat ovat kapeita
        for dx in (.01, .02, .03, .04):
            for sg in (-1, 1):
                j = np.clip(i[m] + int(round(sg * dx / self.D)), 0, self.Y.shape[0] - 1)
                s[m] = np.minimum(s[m], np.maximum(dx, y[m] - Y[j, k[m]]))
        s = np.where(y > .60, 0, s)
        ovella = (np.abs(x) < self.TA.OVI_L / 2 + .06) & (s > 0)
        out += [("karmi tai kynnys", np.where(ovella, s, 0)), ("seinä", np.where(ovella, 0, s))]
        c, a = sarana or (np.array([-self.TA.OVI_L / 2, self.TA.OVI_Y, self.TA.LAT + .034]), 0.0)
        q = P - c
        q = np.stack([q[:, 0] * np.cos(a) + q[:, 1] * np.sin(a), -q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a), q[:, 2]], 1)
        for lo, hi, nimi in self.ovi:
            kiinni = nimi == "ovi" and abs(a) < 1e-4
            d = np.minimum.reduce([q[:, 1] - lo[1], np.full(len(q), 9.0) if kiinni else hi[1] - q[:, 1], q[:, 0] - lo[0], hi[0] - q[:, 0], q[:, 2] - lo[2], hi[2] - q[:, 2]])
            out.append((nimi, np.where(q[:, 1] < .6, d, 0)))
        for lo, hi in self.tolpat:
            out.append(("kuistin tolppa", np.minimum(P - lo, hi - P).min(1)))
        return out


def kova(maa, x, y):
    """Missä maa on kovaa (tie, polku, kuisti) eikä lumi, johon jalka saa painua."""
    if hasattr(maa, "etaisyys") and getattr(maa, "tiet", None):
        try:
            return np.asarray(maa.etaisyys(x, y, vain_tiet=True), float) < -.10
        except TypeError:
            pass
    return np.full(np.shape(x), getattr(maa, "uppo", 0.0) == 0 and not hasattr(maa, "painuma"))


# mikä osa ei saa mennä minkä sisään (saman puolen vierekkäiset osat taipuvat toisiaan vasten, niitä ei verrata)
def _parit():
    q = {}
    for p, v in (("L", "R"), ("R", "L")):
        jalat = [f"{a}.{b}" for a in ("reisi", "sääri") for b in "LR"]
        for a in ("sormet", "kämmen"):
            q[f"{a}.{p}"] = [*jalat, "vartalo", "pää", f"kyynärvarsi.{v}", f"kämmen.{v}"]
        q[f"kyynärvarsi.{p}"] = [*jalat, "vartalo", "pää", f"kyynärvarsi.{v}"]
        for a in ("jalkaterä", "sääri", "polvi"):
            q[f"{a}.{p}"] = [f"reisi.{v}", f"sääri.{v}"]
    return q


def _raaja(osa):
    o, _, p = osa.partition(".")
    for r in (("olkavarsi", "kyynärvarsi", "kämmen", "sormet"), ("reisi", "polvi", "sääri", "jalkaterä")):
        if o in r:
            return tuple(f"{q}.{p}" for q in r)
    return ()


PARIT = _parit()
PINNOILLE = ("sormet", "kämmen", "kyynärvarsi", "polvi", "sääri", "reisi", "jalkaterä", "pää", "vartalo", "olkavarsi")


class Pikamittari:
    """Joka ruutu otoksesta. talo = Talonpinnat tai None, maa(x, y) = pinta, jolla hän on, esineet = [(nimi, funktio (t, i) -> pisteet maailmassa)]."""
    def __init__(self, o, h, talo=None, maa=None, esineet=()):
        self.o, self.h, self.talo, self.maa, self.esineet = o, h, talo, maa, list(esineet)
        self.k = Kapselit(h)
        self._osat, self._tahot = {}, {}
        self.sarana = [f for f in o.paivitykset if getattr(f, "__qualname__", "").startswith("Koti._ovi_ulospain")]

    def saranat(self, t, i):
        if not self.talo or not self.sarana or float(self.talo.ta.auki_f(t)) <= 1e-5:
            return None
        self.sarana[0](t, i)
        q = self.talo.ta.saranat
        return np.array(q.location), q.rotation_euler[2]

    def talon_syvyydet(self, P, t, sarana):
        """{osa: [(pinta, syvyys, pisteen numero)]}: kaikki osat yhdellä laskulla, vain talon lähellä olevat kärjet."""
        T = self.talo.TA
        m = np.flatnonzero((P[:, 1] > (-.10 if sarana is None else -1.2)) | (P[:, 2] < T.LAT + .02) | (np.abs(P[:, 0]) > 1.0))
        out = {}
        if len(m):
            for nimi, d in self.talo.syvyys(P[m], t, sarana):
                if d.max() > KOSKETUS:
                    D = np.zeros(len(P))
                    D[m] = d
                    for osa, y in zip(self.k.nro, np.maximum.reduceat(D, self.k.alut)):
                        if y > KOSKETUS:
                            out.setdefault(osa, []).append((nimi, float(y), int(D[self.k.nro[osa]].argmax())))
        return out

    def pinnat(self, P, t, sarana):
        """[(pinta, syvyys, pisteen numero)] talosta ja maasta annetuille pisteille."""
        out = []
        for nimi, d in self.talo.syvyys(P, t, sarana) if self.talo else ():
            j = int(d.argmax())
            if d[j] > 0:
                out.append((nimi, float(d[j]), j))
        return out + self.maahan(P, True)

    def maahan(self, P, kaikki=False):
        """Syvin kohta maan tai lumen alla: [(pinta, syvyys, numero)]. kaikki = P on yhden osan pisteet; muuten koko hahmo, {osa: [...]}, ja joka osasta katsotaan seitsemän alinta kärkeä."""
        out = [] if kaikki else {}
        if self.maa is None:
            return out
        osat = {"": np.arange(len(P))} if kaikki else {q: j[np.argpartition(P[j, 2], min(6, len(j) - 1))[:7]] for q, j in self.k.nro.items() if q.split(".")[0] in PINNOILLE}
        J = np.concatenate(list(osat.values()))
        x, y, z = P[J].T
        d = np.asarray(self.maa(x, y), float) - z
        ko = kova(self.maa, x, y)
        d = np.where(ko, d, d - .30)                                                    # lumeen saa painua: kahlatessa jalka on pohjassa asti
        if self.talo:                                                                  # kuisti ja raput mitataan laudoista
            d = np.where((np.abs(x) < 1.30) & (y > self.talo.raput[-1][1] - .02), 0, d)
        n = 0
        for q, j in osat.items():
            a = n + int(d[n:n + len(j)].argmax())
            if d[a] > 0:
                e = ("maa" if ko[a] else "lumi", float(d[a]), int(a) if kaikki else int(np.flatnonzero(self.k.nro[q] == J[a])[0]))
                if kaikki:
                    out.append(e)
                else:
                    out[q] = [e]
            n += len(j)
        return out

    def kuvassa(self, p, i):
        """Näkyykö piste rajauksessa (ei tarkista, onko jotain edessä)."""
        c = self.o.kam
        M = np.array(c.matrix_world)
        q = (np.asarray(p) - M[:3, 3]) @ M[:3, :3]
        if q[2] > -.02:
            return False
        L = self.o.kL[min(i, len(self.o.kL) - 1)]
        return bool(abs(q[0] / q[2]) < 18.0 / L * 1.01 and abs(q[1] / q[2]) < 9.0 / L * 1.01)

    def aja(self, vali=1):
        """Kaikki ruudut. Palauttaa {(osa, kohde): [(ruutu, syvyys m, kuvassa)]}; ruutu = kuvatiedoston numero (0...)."""
        o, h, k = self.o, self.h, self.k
        pidä = {h.arm, o.kam}
        for q in o.s.objects:                                                          # vain luut ja kamera lasketaan: tuhat ruutua muutamassa sekunnissa
            q.hide_viewport = q not in pidä
        V = {}
        for i in range(0, o.n, vali):
            o.s.frame_set(int(o.ruudut[i]))
            P, t = k.asento(), float(o.t[i])
            sa = self.saranat(t, i)
            talo_, maa_ = self.talon_syvyydet(P, t, sa) if self.talo else {}, self.maahan(P)
            for osa, j in k.nro.items():
                X = P[j]
                for kohde, (d, a, luu) in (k.syvyys(X, PARIT[osa]).items() if osa in PARIT else ()):
                    if d > self.raja(osa, kohde):
                        V.setdefault((osa, kohde), []).append((i, d, self.kuvassa(X[a], i)))
                if osa.split(".")[0] in PINNOILLE:
                    for nimi, d, a in [*talo_.get(osa, ()), *maa_.get(osa, ())]:
                        if d > KOSKETUS:
                            V.setdefault((osa, nimi), []).append((i, d, self.kuvassa(X[a], i)))
            for nimi, f in self.esineet:
                X = f(t, i)
                if X is None:
                    continue
                for kohde, (d, a, luu) in k.syvyys(X, [f"{q}.{p}" for q in ("sormet", "kämmen") for p in "LR"]).items():
                    if d > ESINE:
                        V.setdefault((nimi, kohde), []).append((i, d, self.kuvassa(X[a], i)))
        return V

    def raja(self, osa, kohde):
        """Kuinka syvälle saa painua (m)."""
        if osa in [n for n, _ in self.esineet]:
            return ESINE
        if osa.startswith("kyynärvarsi") and kohde.split(".")[0] in ("vartalo", "reisi", "sääri", "kyynärvarsi", "pää"):      # hiha ja kylki ovat löysää neuletta
            return KOSKETUS + self.k.hiha + (self.k.valjyys if kohde == "vartalo" else 0.0)
        return KOSKETUS

    # ----- tarkka: oikeat verkot -----
    def _oikeat(self, i):
        """Hahmon lopulliset verkot (pehmennys mukana) tässä ruudussa: pisteet, tahot, puu ja joka kärjen osa."""
        if getattr(self, "_i", None) == i:
            return self._o
        o, h = self.o, self.h
        for q in h.vaatteet:
            for m in q.modifiers:
                if m.type == "CLOTH":
                    m.show_viewport = False                                              # kangas laskettaisiin alusta asti: asento ratkaisee, ei laskos
        for m in h.ob.modifiers:
            if m.name.startswith("Kaista"):
                m.show_viewport = False                                                  # ranteen jatke hihassa vaihtaa kärkien järjestystä ruudusta toiseen: osien nimet menisivät sekaisin
        laj = {q.name.split("_", 1)[1]: q for q in [h.ob, *h.vaatteet]}
        laj = {a: q for a, q in laj.items() if a in ("keho", "neule", "huppari", "housut", "kengat")}
        for q in laj.values():
            q.hide_viewport = False
        o.s.frame_set(int(o.ruudut[i]))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        P = self.k.asento()
        from mathutils.kdtree import KDTree
        self._o, self._puut = {}, {}
        for a, q in laj.items():
            V, F, T = _puu(q, dg)
            if a not in self._osat:                                                     # verkon rakenne on joka ruudussa sama
                j = np.flatnonzero(self.k.l == a)
                kd = KDTree(len(j))
                for n, x in enumerate(P[j]):
                    kd.insert(x, n)
                kd.balance()
                self._osat[a] = self.k.o[j][[kd.find(v)[1] for v in V.tolist()]]
            self._o[a] = (V, F, T, self._osat[a])
            q.hide_viewport = True
        self._i = i
        return self._o

    def _ilman(self, a, raaja):
        """Verkko a ilman liikkuvan osan omaa raajaa (hiha ja vartalo ovat samaa neuletta): (puu, joka tahon osa)."""
        if (a, raaja) not in self._puut:
            V, F, _, o_ = self._o[a]
            if (a, raaja) not in self._tahot:
                oma = np.isin(o_, raaja).tolist()
                F = [f for f in F if not any(oma[q] for q in f)]
                self._tahot[a, raaja] = F, [o_[f[0]] for f in F]
            F, os_ = self._tahot[a, raaja]
            self._puut[a, raaja] = BVHTree.FromPolygons(V.tolist(), F, epsilon=0.0), os_
        return self._puut[a, raaja]

    def tarkista(self, osa, kohde, i):
        """Todellinen syvyys (m) oikeista verkoista ruudussa i, ja missä kohdassa."""
        D, t = self._oikeat(i), float(self.o.t[i])
        ihoa = osa.split(".")[0] in ("sormet", "kämmen", "pää")
        X = next((f(t, i) for n, f in self.esineet if n == osa), None)
        if X is None:
            X = np.concatenate([V[o_ == osa] for a, (V, F, T, o_) in D.items() if (a == "keho") == ihoa])
        if not len(X):
            return 0.0, None
        if kohde.split(".")[0] not in {q.split(".")[0] for q in self.k.nro}:
            q = [x for x in self.pinnat(X, t, self.saranat(t, i)) if x[0] == kohde]
            return (q[0][1], X[q[0][2]]) if q else (0.0, None)
        iho2 = kohde.split(".")[0] in ("sormet", "kämmen", "pää")
        paras = (0.0, None)
        s_ = self.k.syvyys(X, [kohde], kaikki=True)                                     # vain ne kärjet, jotka kapselin mukaan ovat lähellä
        X = X[np.argsort(-s_)[: min(500, int((s_ > -.004).sum()))]]
        for a, (V, F, T, o_) in D.items():
            if (a == "keho") != iho2 or not (o_ == kohde).any():
                continue
            T, os_ = self._ilman(a, _raaja(osa))
            sateet = self.k.poikki(kohde)
            for x in X:
                p, n, f, d = T.find_nearest(x.tolist(), .12)
                if p is not None and d > paras[0] and os_[f] in (kohde, kohde.replace("reisi", "polvi"), kohde.replace("sääri", "polvi")) and (x - np.array(p)) @ np.array(n) < 0:
                    # sisällä vain, jos pinta ympäröi kärjen joka suunnasta: lahje ja helma ovat avoimia putkia, ja niiden reunan vieressä normaali valehtelee
                    if sum(T.ray_cast(x.tolist(), r, .45)[0] is not None for r in sateet) >= (5 if kohde == "pää" else 6):      # silmäkuopat ja suu ovat aukkoja
                        paras = (d, x)
        return paras


OHI = ("hanki", "lumi", "maa", "tie", "ymparys", "piha", "jaa", "jarvi", "vesi", "huuru", "pilvi", "sade", "verho", "kiteet", "tuisku", "taivas", "valo", "kajo", "keila", "tormays", "raka", "rapina", "jalki", "jaljet", "poly", "usva", "revontul")


def esineet_lahella(m, ruudut, raja_mm=6.0):
    """Kaikki muu kiinteä, mihin hän voi osua (penkki, tanko, katoksen lasi): [(osa, esine, ruutu, syvyys m, kohta)] oikeista verkoista muutamassa ruudussa. Tuuma kerrallaan mitattavat pinnat (talo, maa, avain, pyörä) on jo katsottu muualla."""
    o, h = m.o, m.h
    omat = {*h.osat, *(m.talo.ta.isa.children_recursive if m.talo else ())}
    ehd = [q for q in o.s.objects if q.type == "MESH" and q not in omat and not q.hide_render and 8 <= len(q.data.vertices) < 60000 and len(q.data.polygons) and q.visible_camera
           and not any(x in q.name.lower() for x in OHI) and not any(x in q.name for x in ("Kullervo", "Sukulainen", "avaim"))]
    paras = {}
    for i in ruudut:
        D = m._oikeat(i)
        W = np.concatenate([v[0] for v in D.values()])
        lo, hi = W.min(0), W.max(0)
        dg = bpy.context.evaluated_depsgraph_get()
        for q in ehd:
            M = np.array(q.matrix_world)
            b = np.array([list(x) for x in q.bound_box]) @ M[:3, :3].T + M[:3, 3]
            if (b.max(0) < lo).any() or (b.min(0) > hi).any() or (np.ptp(b, axis=0) > 60).any():
                continue
            q.hide_viewport = False
            bpy.context.view_layer.update()
            V, F, T = _puu(q, bpy.context.evaluated_depsgraph_get())
            q.hide_viewport = True
            for a, (Vh, Fh, Th, os_) in D.items():
                parit = Th.overlap(T)
                for k in {x for y in parit[:4000] for x in Fh[y[0]]}:
                    x = Vh[k]
                    p, n, _, d = T.find_nearest(x.tolist(), .15)
                    if p is not None and d * 1000 > raja_mm and (x - np.array(p)) @ np.array(n) < 0 and T.ray_cast(x.tolist(), (-n).normalized(), .6)[0] is not None and d > paras.get((os_[k], q.name), (0, 0))[1]:
                        paras[os_[k], q.name] = (i, float(d), x)
    return [(*k, *v) for k, v in paras.items()]


def avaimen_pisteet(o, ju):
    """Avaimen (tai muun kädessä olevan esineen) pinnan pisteet joka ruudussa: sama päivitys kuin renderissä."""
    f = [q for q in o.paivitykset if getattr(q, "__qualname__", "") in ("avain.<locals>.f", "avain_kammenella.<locals>.f")]
    osat = [q for q in ju.children if q.type == "MESH"]
    V = np.concatenate([np.array([v.co for v in q.data.vertices]) @ np.array(q.matrix_basis)[:3, :3].T + np.array(q.matrix_basis)[:3, 3] for q in osat])

    def pist(t, i):
        for q in f:
            q(t, i)
        if osat[0].hide_render:
            return None
        M = np.array(ju.matrix_basis)
        return V @ M[:3, :3].T + M[:3, 3]
    return pist


def jaksot(lista):
    """[(ruutu, syvyys, kuvassa)] -> yhtenäiset ruutujaksot [(eka, vika, pahin ruutu, syvyys, kuvassa)]; pahin haetaan ensin rajauksen sisältä."""
    out, nyt = [], []
    for q in lista + [None]:
        if nyt and (q is None or q[0] - nyt[-1][0] > 12):
            pah = max(nyt, key=lambda a: (a[2], a[1]))
            out.append((nyt[0][0], nyt[-1][0], pah[0], pah[1], pah[2]))
            nyt = []
        if q:
            nyt.append(q)
    return out
