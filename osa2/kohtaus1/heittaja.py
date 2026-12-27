"""Pieni Kullervo heittää leipiä: heittaja(o, KR, heitot, katse, tuuli) -> Ihminen. Koko kohtaus (0-54 s) lasketaan kerralla samasta kellosta, ja otos leikkaa siitä palansa: asento on sama, mistä kohdasta tahansa leikataan.
Liike on tallenteesta CMU 124_12 (heitto alakautta, jalat paikallaan): odotus 7,45-8,05 s, vauhti 2,3 s:sta, irrotus 5,36 s, käsi alas 7,4 s:iin asti."""
import bpy
import numpy as np
from mathutils import Matrix

import keho as K
import liike as M
import nayttamo as N
import paikat1 as P1
import piirros
import poika as PO

HEITOT = [dict(irti=t) for t in (3.35, 6.28, 15.16, 18.11, 38.95, 41.92)]
PUUSKAT = (28.6, 31.3, 34.2, 37.1)
TALLENNE, IRTI, VAUHTI, ALAS = "124_12", 5.36, 2.30, 7.45                                # tallenteen hetket: kivi irtoaa, liike alkaa, käsi on taas alhaalla
SIVU = np.radians(32)                                                                  # leivänheittäjä seisoo kylki vähän edellä: käsi kulkee silloin kohti HEITTOA
ASKEL = .06                                                                            # m, kumpikin jalka tallenteen paikasta
A, L = -72, 1320                                                                       # koko kohtauksen ruudut (24/s)
Y = np.array([0, 1.0, 0])


def puuskat(t):
    """Neljä tuulen aaltoa bassossa: hetkestä kasvaa 0,6 s ja laantuu parissa sekunnissa; pohjalla henkäys."""
    t = np.asarray(t, float); k = lambda a: np.clip((t - a) / .6, 0, 1) * np.exp(-np.clip(t - a - .6, 0, None) / 1.1)
    return np.clip(.10 + .9 * np.max([k(a) for a in PUUSKAT], 0), 0, 1)


def _pehmea(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def _kiertona(R):
    U, _, V = np.linalg.svd(R); return U @ V


class Heittaja(PO.Poika):
    """Poika, jonka tukka lasketaan jatkuvasta liikkeestä mutta näytetään samoissa piirroksissa kuin keho."""
    @staticmethod
    def _kayra(a, polku, ruudut, arvot, yksi=False):
        """Piirros vaihtuu kerralla ruutujen välissä: ei väliasentoja eikä liike-epäterävyyttä."""
        PO.H.Ihminen._kayra(a, polku, np.asarray(ruudut) - .5, arvot, yksi)
        for f in a.fcurves:
            if f.data_path == polku: f.keyframe_points.foreach_set("interpolation", np.zeros(len(f.keyframe_points), int)); f.update()

    def _hiukset(self, a, ruudut):
        p, self.P, self.Gb, self.kantaja = (self.P, self.Gb, self.kantaja), self.Pj, self.Gbj, self.kantajaj; kv, ka, i = self._kvkayra, self._kayra, self.piirros
        self._kvkayra = lambda a, l, r, R: kv(a, l, r, R[i]); self._kayra = lambda a, polku, r, x, **k: ka(a, polku, r, x if "quat" in polku else x[i], **k)
        try: super()._hiukset(a, ruudut)
        finally: del self._kvkayra, self._kayra; self.P, self.Gb, self.kantaja = p

    def kivi_irti(self, t):
        """Kämmenen (kiven) paikka maailmassa hetkellä t: lentävä kivi lähtee tästä."""
        return self._kammen[int(np.clip(_ruutu(t), A, L - 1)) - A].copy()


def _ruutu(t):
    """Irrotus osuu lähimpään piirroksen vaihtoon (parillinen ruutu)."""
    return int(round(t * 12)) * 2


def _aikajana(t, irrot):
    """Palat [(tallenteen hetki (n,), paino (n,))]: odotus ja heitot limittäin, painot summautuvat yhteen."""
    odo = 7.75 - .30 * np.cos(2 * np.pi * t / 7.3); kello, paino = odo.copy(), np.ones(len(t)); palat = [(odo, paino)]
    for n, x in enumerate(irrot):
        ed = irrot[n - 1] if n else -9.0; seur = irrot[n + 1] if n + 1 < len(irrot) else 1e3
        alku = max(x - (IRTI - VAUHTI), ed + .70); w = _pehmea((t - alku) / .45)
        if seur - (IRTI - VAUHTI) > x + ALAS - IRTI: w = w * (1 - _pehmea((t - x - (ALAS - IRTI) + .45) / .5))   # aikaa on: käsi laskeutuu tallenteessa, ja sitten odotetaan
        palat = [(c, p * (1 - w)) for c, p in palat] + [(np.clip(IRTI + t - x, VAUHTI - .3, 8.0), w)]
    return palat


def _liike(h, KR, t, irrot, katse):
    """Jatkuva esitys koko kohtaukselle: tallenne, pohjat kalliossa, katse."""
    j, n = h.luut, len(t); s = float(np.arctan2(P1.HEITTO[0] - P1.POIKA[0], P1.HEITTO[1] - P1.POIKA[1])) + SIVU; su = np.pi - s
    r0 = K.siirra(TALLENNE, j, np.array([37.0]))[0]["spine05"][0] @ [0, 0, 1.0]; ks = su - float(np.arctan2(r0[0], r0[2])); S = M.Ry(np.array(ks))      # ks = tallenteen oma suunta pois, heittosuunta tilalle
    lue = lambda c: M.Esitys(j, TALLENNE, [(0, 0), (1, 1)], c, lukitse=False, kierto_alku=0.0)
    m = lue(np.arange(2.4, 8, .1)); P = m.P(); nil0 = {p: np.median(P[f"foot.{p}"], 0) for p in "LR"}; z = {p: np.median(P[f"toe2-1.{p}"] - P[f"foot.{p}"], 0) for p in "LR"}
    kes = (nil0["L"] + nil0["R"]) / 2 * [1, 0, 1]; L0 = K.siirra(TALLENNE, j, np.array([2.4 * 120 + 1]))[1][0] * [1, 0, 1]      # lue() siirtää alkupisteen nollaan
    for p, m_ in (("L", ASKEL), ("R", -ASKEL)): nil0[p] = nil0[p] + np.array([np.sin(su - ks), 0, np.cos(su - ks)]) * m_                    # vasen jalka selvemmin edessä: jalat erottuvat takaakin
    G, Lp = {}, 0
    for c, w in _aikajana(t, irrot):
        g, l, _ = K.siirra(TALLENNE, j, c * 120 + 1); Lp = Lp + (l - L0) * w[:, None]
        for q in g: G[q] = G.get(q, 0) + g[q] * w[:, None, None]
    e = lue(t); e.t, e.n, e.G = t, n, {q: S @ _kiertona(R) for q, R in G.items()}
    paikka = np.array([P1.POIKA[0], 0, -P1.POIKA[1]]); vie = lambda x: (x - kes) @ S.T + paikka
    e.L = vie(Lp); siv = np.array([np.cos(su), 0, -np.sin(su)]); lepo = _pehmea(1 - sum(w for _, w in _aikajana(t, irrot)[1:]))
    v = M.painonvaihto(t); e.L = e.L + siv * (.014 * v * lepo)[:, None]                                                         # odottaessa paino vaihtuu jalalta toiselle
    e.kaanna({"spine03": .5, "spine02": 1, "spine01": 1, "neck01": .6}, M.kierto_akselista(np.tile([np.sin(su), 0, np.cos(su)], (n, 1)), -np.radians(1.6) * v * lepo)); e._hengita(.35 + .65 * lepo)
    maa = lambda q: float(KR.maa(q[0], -q[2])); nil, jalka = {}, {}
    for p in "LR":                                                                                                            # pohja kallion tasossa, nilkka sen mukaan
        q = vie(nil0[p]) * [1, 0, 1]; d = .05; nor = np.array([-(maa(q + [d, 0, 0]) - maa(q - [d, 0, 0])) / (2 * d), 1, -(maa(q + [0, 0, d]) - maa(q - [0, 0, d])) / (2 * d)]); T = M.suunta_kierto(Y[None], nor[None])[0]
        k = j[f"toe2-1.{p}"]["paa"] - j[f"foot.{p}"]["paa"]; jalka[p] = T @ M.Ry(np.array(ks + np.arctan2(z[p][0], z[p][2]) - np.arctan2(k[0], k[2])))
        nil[p] = q + T @ (Y * j[f"foot.{p}"]["paa"][1]) + Y * maa(q)
    h.pohjat = nil; pit = sum(np.linalg.norm(j[f"{a}.L"]["paa"] - j[f"{b}.L"]["paa"]) for a, b in (("lowerleg01", "upperleg01"), ("foot", "lowerleg01")))
    e.L[:, 1] += (nil["L"] + nil["R"])[1] / 2 - j["foot.L"]["paa"][1]; P = e.P(); vara = []
    for p in "LR":
        d = P[f"upperleg01.{p}"] - nil[p]; vara.append(np.sqrt((.985 * pit) ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2) - d[:, 1])
    vara = np.min(vara, 0); h.vara = vara; e.L[:, 1] += np.minimum(M.gauss(vara, 6), np.median(vara)); P = e.P()                      # seisoessa lähes suorat jalat, vauhdissa niin kuin tallenteessa
    for p in "LR":
        e._kaksi(f"upperleg01.{p}", f"lowerleg01.{p}", f"foot.{p}", [f"upperleg01.{p}", f"upperleg02.{p}"], [f"lowerleg01.{p}", f"lowerleg02.{p}"], [], np.tile(nil[p], (n, 1)), np.ones(n), e.G[f"upperleg01.{p}"] @ np.array([0, 0, 1.0]))
        for l in j:
            if l.startswith(("foot", "toe")) and l.endswith("." + p) and l in e.G: e.G[l] = np.tile(jalka[p], (n, 1, 1))
    k = np.array([katse(float(x)) for x in t], float); k = M.gauss(np.stack([k[:, 0], k[:, 2], -k[:, 1]], 1), 4)                       # katse: pää ja kaula, enintään 35 astetta tallenteesta
    f = e.G["head"] @ np.array([0, 0, 1.0]); d = k - e.P()["head"] - Y * .06; d /= np.linalg.norm(d, axis=1, keepdims=True); ak = np.cross(f, d); ku = np.minimum(np.arctan2(np.linalg.norm(ak, axis=1), (f * d).sum(1)) * .9, np.radians(35))
    for l, o in (("neck01", .25), ("neck02", .45), ("neck03", .65), ("head", 1.0)): e.G[l] = M.kierto_akselista(ak, ku * o) @ e.G[l]
    e.katse(k); return e


def _kivi(h, ruudut, nakyy):
    """Litteä kivi oikeassa kämmenessä avainruutuina."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1); ob = bpy.context.object; ob.name = "heittokivi"; ob.scale = (.027, .021, .0075); ob.pass_index = 5
    ob.data.materials.append(N.aine("Heittokivi", (.36, .31, .30), .8)); ob.rotation_mode = "QUATERNION"; a = bpy.data.actions.new("heittokivi"); ob.animation_data_create()
    h._kayra(a, "location", ruudut, h.kammen_nyt); R = h.Gb["wrist.R"] @ h._kivi_lepo
    q = np.array([Matrix(x.tolist()).to_quaternion() for x in R])
    for i in range(1, len(q)): q[i] *= 1 if q[i] @ q[i - 1] >= 0 else -1
    h._kayra(a, "rotation_quaternion", ruudut, q)
    for p in ("hide_render", "hide_viewport"): h._kayra(a, p, ruudut, (~nakyy).astype(float)[:, None], yksi=True)
    ob.animation_data.action = a
    if len(getattr(a, "slots", ())): ob.animation_data.action_slot = a.slots[0]
    h.kivi = ob


def _paita_tuulessa(h, ruudut, t, voima, suunta):
    """Helma ja selkämys tuulessa: suojan puoli pullistuu, tuulen puoli painuu, ja pinnassa kulkee aalto."""
    ob = next(q for q in h.vaatteet if q.name.endswith("neule")); c = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); f = h.kasvot_xy; k = np.arctan2(f[0], -f[1]); d = np.array(suunta) / np.hypot(*suunta)
    d = np.array([np.cos(k) * d[0] + np.sin(k) * d[1], -np.sin(k) * d[0] + np.cos(k) * d[1], 0]); z = c[:, 2]; keski = np.abs(c[:, 0]) < .19
    w = np.clip((.74 - z) / (.74 - z.min()), 0, 1) ** 1.4 * keski; u = c * [1, 1, 0]; u = u / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-6); suoja = np.clip(u @ d * .75 + .30, 0, 1); a = np.arctan2(u[:, 0], u[:, 1]); vai = 26 * z + 2 * a
    if not ob.data.shape_keys: ob.shape_key_add(name="Basis", from_mix=False)
    E = {"tuuli_pulli": d * (w * suoja * .060)[:, None] + [0, 0, 1] * (w * suoja * .014)[:, None], "tuuli_cos": u * (w * (.3 + suoja) * .010 * np.cos(vai))[:, None], "tuuli_sin": u * (w * (.3 + suoja) * .010 * np.sin(vai))[:, None]}
    sk = ob.data.shape_keys; a = bpy.data.actions.new("paita_tuulessa"); sk.animation_data_create(); X = {"tuuli_pulli": voima * (1 + .25 * np.sin(7 * t)), "tuuli_cos": voima * np.cos(11 * t), "tuuli_sin": voima * np.sin(11 * t)}
    for n, e in E.items():
        kb = ob.shape_key_add(name=n, from_mix=False); kb.slider_min, kb.slider_max = -2, 2; kb.data.foreach_set("co", (c + e).ravel()); h._kayra(a, f'key_blocks["{n}"].value', ruudut, X[n][:, None], yksi=True)
    sk.animation_data.action = a
    if len(getattr(a, "slots", ())): sk.animation_data.action_slot = a.slots[0]


def heittaja(o, KR, heitot=None, katse=None, tuuli=puuskat, tuulen_suunta=(.55, -.85), ilme=None):
    """KR = ranta-moduuli (maa), heitot = [{'irti': s}], katse(t) -> piste maailmassa, tuuli(t) -> 0..1, ilme(t) -> {nimi: 0..1}. h.kivi_irti(t) = kämmenen paikka irrotuksessa, h.kivi = kivi kädessä."""
    h = Heittaja(); irrot = sorted(q["irti"] for q in (HEITOT if heitot is None else heitot)); katse = katse or (lambda t: (*P1.HEITTO, 0.0)); T = np.arange(A, L) / 24.0
    e = _liike(h, KR, T, irrot, katse); P = e.P()
    pk = np.concatenate([P[l] for l in ("head", "wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R", "root")] + [P["head"] + e.G["head"] @ np.array([0, 0, .12])], 1); idx = piirros.pida(pk, 2, 6, .035)
    for x in irrot:                                                                                                         # irrotus on aina oma piirroksensa
        i = _ruutu(x) - A
        if 0 <= i < len(T): idx[i:][(idx[i:] < i)] = i
    f0, n0, S = e._kasi_mitat("R", .45); lepo = h.luut["wrist.R"]["paa"]; ka = (S[2, 1] + S[3, 1]) / 2 * .72 + n0 * .020; C = PO.H.C                      # sormien tyvien kohdalla kämmenen puolella
    h._kammen = (P["wrist.R"] + e.G["wrist.R"] @ ka) @ C.T; B = np.stack([f0, np.cross(n0, f0), n0], 1); h._kivi_lepo = C @ B
    esi = 36; ed = np.arange(-esi, len(o.t)); g = np.clip(np.floor((o.t[0] + ed / 24.0) * 24 + 1e-3).astype(int) - A, 0, len(T) - 1); pid = idx[g]; ruudut = o.ruudut[0] + ed                # 1,5 s esirullaa: tukka on liikkeessä jo otoksen alussa
    h.piirros = np.searchsorted(g, pid).clip(0); voi = np.asarray(tuuli(T), float) * np.ones(len(T))
    x = M.Esitys.__new__(M.Esitys); x.luut, x.t, x.n, x.L, x.G, x.ohjattu = h.luut, T[pid], len(g), e.L[pid], {l: q[pid] for l, q in e.G.items()}, {"R": np.ones(len(g))}
    Gj = K.taydenna(h.luut, {l: e.G[l][g] for l in ("root", *e.G)}, len(g)); Pj = K.nivelet(h.luut, Gj, e.L[g]); h.Pj = {l: q @ C.T for l, q in Pj.items()}; h.Gbj = {"head": np.einsum("ij,njk,kl->nil", C, Gj["head"], C.T)}; h.kantajaj = h.Pj["root"] - C @ h.luut["root"]["paa"]
    d = np.array(tuulen_suunta) / np.hypot(*tuulen_suunta); si = np.array([-d[1], d[0], .35]); t0 = o.t[0] - o.ruudut[0] / 24.0
    def ilma(s):
        t = np.asarray(s) + t0; v = np.interp(t, T, voi); return (v * (.62 + .22 * np.sin(5.1 * t) + .12 * np.sin(9.7 * t + 1)))[:, None] * [*d, 0] + (v * .22 * np.sin(6.3 * t + 2))[:, None] * si
    h.tuuli = ilma; kasassa = lambda t: 1 - max([_pehmea((t - q + .03) / .06) * (1 - _pehmea((t - q - .75) / .4)) for q in irrot] + [0.0])
    h.esita(x, ruudut, kourat=(.42, lambda t: .10 + .62 * kasassa(t))); h.kammen_nyt = h._kammen[pid]
    nakyy = np.ones(len(T), bool)
    for q in irrot: i = _ruutu(q) - A; nakyy[max(i, 0):max(i + 28, 0)] = False                                                # uusi kivi on kourassa vasta, kun käsi on laskeutunut ja sormet kiinni
    _kivi(h, ruudut, nakyy[pid]); s = float(np.arctan2(P1.HEITTO[0] - P1.POIKA[0], P1.HEITTO[1] - P1.POIKA[1])) + SIVU; h.kasvot_xy = np.array([np.sin(s), np.cos(s)])
    _paita_tuulessa(h, ruudut, T[pid], voi[pid], tuulen_suunta); h.ilmeile(ruudut, T[pid], ilme or (lambda t: {"hellyys": .35}))
    for q in h.osat: q.pass_index = 9 if q.name.endswith("neule") else 10 if q.name.endswith("housut") else 11 if q.name.endswith("hius") else 8
    for q, _ in h.kasvo_osat: q.pass_index = 8
    h.piirrosruudut = T[pid[esi:]]; return h
