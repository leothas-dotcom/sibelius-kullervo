"""Talon soutuvene: tervattu, limisaumainen savolaisvene 1800-luvun lopulta. Pelkkää numpya, ei Blenderiä: vene() antaa osat [(nimi, V, F, attribuutit)], jotka käyvät sellaisinaan elokuva/paikat.py:n verkko-funktioon (silea=True: särmät ovat valmiiksi teräviä, koska joka sivulla on omat kärkensä).
Malli: Halonen Vene 1929 ja Nainen veneessä 1924, Järnefelt Savolaisvene 1888, Gallen-Kallela Vene kalliorannalla 1884, Vilkunan valokuva 1931 (build/osa2/viitteet/vene/lahteet.md): terävä keula ja perä, viisi leveää lautaa puolella, vaalea laitapuu, vannaksen pää laidan yli, matalat tuhdot, ohuet kaaret, hangan pölkky ja tapit.
AKSELIT: vene() on mallin omissa akseleissa: origo veneen keskellä vesirajassa, x oikealle, y keulaan, z ylös. Yhteisen sopimuksen (OT.vene_matriisi) akselit ovat +x keula, +y vasen laita: käännös tehdään vain täällä. omat(osat) = samat osat sopimuksen akseleissa (kappaleelle annetaan matrix_world = vene_matriisi), maailmaan(osat, t, maa) = valmiiksi maailmassa.
Mitat otokset.VENE:stä. Rakenne: lautojen saumat ovat kuusi viivaa perävannaksesta keulavannakseen (viivat()), ja kaikki muu lasketaan niistä, joten kaari, tuhto ja pohjalauta osuvat laitaan itsestään.
Attribuutit: suunta (puun syy = siveltimen suunta), kohta (metriä syytä pitkin, metriä syyn poikki, laudan oma arpaluku 0..1), sisa (1 = veneen sisäpuoli), laji (LAJIT). yhdista(osat) liittää kaiken yhdeksi verkoksi.
.venv/Scripts/python.exe osa2/kohtaus3/venemalli.py mittaa                    mitat, reiät, läpimenot, normaalit, veden aukko
.venv/Scripts/python.exe osa2/kohtaus3/venemalli.py kuva ulos.png [nimet]     piirros ilman Blenderiä: yleiskuvat ja otosten 3B 3D 3E 3G 3M kamerat"""
import functools
import importlib.util
import math
import pathlib
import sys

import numpy as np

J = pathlib.Path(__file__).resolve().parents[2]
if "k3_otokset" not in sys.modules: _s = importlib.util.spec_from_file_location("k3_otokset", J / "osa2/kohtaus3/otokset.py"); _m = importlib.util.module_from_spec(_s); sys.modules["k3_otokset"] = _m; _s.loader.exec_module(_m)
OT = sys.modules["k3_otokset"]; VENE = OT.VENE
LAJIT = dict(lauta=0, vannas=1, kaari=2, laitapuu=3, tuhto=4, pohjalauta=5, hanka=6, airo=7)
PAKSUUS, LIMI, RAKO = .014, .022, .0008                                                  # laudan paksuus, limityksen leveys, rako osien välissä
KAARI, PUU = .021, .028                                                                  # kaaren ja laitapuun paksuus
_z = VENE["laita"] - PUU - .001
# lautojen saumat kölistä laitaan: keskikaari (x, z), keulavannas (y, z), perävannas (y, z). Keula nousee enemmän ja kaltevampana kuin perä.
KESKI = np.array([(.026, -.135), (.225, -.122), (.398, -.047), (.513, .075), (.574, .228), (VENE["leveys"] / 2 - PAKSUUS - .016, _z)])
KEULA = np.array([(1.500, -.113), (1.780, .012), (1.940, .160), (2.053, .328), (2.134, .512), (2.186, .708)])
PERA = np.array([(-1.640, -.116), (-1.880, -.010), (-2.010, .118), (-2.092, .260), (-2.146, .411), (-2.184, .568)])
P, Q, K = np.array([6.0, 2.0, 2.1, 2.25, 2.4, 2.5]), np.array([1.0, 1.35, 1.25, 1.12, 1.04, 1.0]), np.array([4.0, 3.0, 2.6, 2.4, 2.3, 2.3])      # leveyden täyteläisyys, terävyys kohti vannasta, saumojen nousun jyrkkyys
LEVEIN, PAA = -.05, .018                                                                 # levein kohta (y); laudan pään etäisyys keskiviivasta, vannaksen sisällä
KAARET = [-1.44, -1.08, -.72, -.36, .0, .36, .72, 1.06, 1.30]
LATTIA = [(-.050, .050), (.060, .160), (.170, .270)]                                     # pohjalaudat, oikea puoli peilataan
_t = VENE.get("tuhto", dict(x=-.17, leveys=.20, korkeus=.20)); ISTUIN = dict(y=_t["x"], syvyys=_t["leveys"], z=_t["korkeus"])      # keskituhto, jolla istutaan: keskikohta, syvyys ja istuinpinnan korkeus
HANKA_Y = ISTUIN["y"] - .30                                                              # soutaja istuu keskituhdolla selkä keulaan päin
AKSELIT = np.array([[0, 1.0, 0, 0], [-1.0, 0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]])       # mallin akselit -> sopimuksen akselit (+x keula, +y vasen laita)


# ---------- saumat ja pinta ----------

def viivat(s):
    """Kuusi saumaa: (6, n, 3), s 0 = perä, 1 = keula."""
    u = 2 * np.asarray(s, float) - 1; a = np.abs(u)[None]; e = np.where((u < 0)[None], PERA[:, None, 0], KEULA[:, None, 0]); ez = np.where((u < 0)[None], PERA[:, None, 1], KEULA[:, None, 1])
    return np.stack([PAA + (KESKI[:, :1] - PAA) * (1 - a ** P[:, None]) ** Q[:, None], LEVEIN + a * (e - LEVEIN), KESKI[:, 1:] + (ez - KESKI[:, 1:]) * a ** K[:, None]], -1)


def yks(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def paksuus(s): u = np.clip((np.abs(2 * np.asarray(s, float) - 1) - .80) / .20, 0, 1); return PAKSUUS * (1 - .36 * u * u * (3 - 2 * u))      # lauta ohenee päistään, jotta se uppoaa vannakseen tasan


def pinta(jako=4, n=401):
    """Laidan sisäpinta tiheänä: laudat ovat suoria saumasta saumaan."""
    L = viivat(np.linspace(0, 1, n)); v = np.linspace(0, 5, 5 * jako + 1); i = np.minimum(v.astype(int), 4); f = (v - i)[:, None, None]; return L[i] * (1 - f) + L[i + 1] * f


def keskipinta(jako=4, n=401):
    """Lautojen keskipinta: limityksessä ulompana, laudan yläreunassa sisempänä. Veden aukko kulkee tätä pitkin."""
    s = np.linspace(0, 1, n); L, t = viivat(s), paksuus(s)[:, None]; T = np.gradient(L, axis=1); N = yks(np.cross(yks(T[:-1] + T[1:]), yks(L[1:] - L[:-1]))); f = np.r_[np.linspace(0, 1, jako + 1)[:-1], .985]; r = []
    for i in range(5): r += [L[i] * (1 - q) + L[i + 1] * q + N[i] * t * (.5 + (.92 * (1 - q) if i else 0)) for q in f]
    return np.array(r)


PINTA, KESKIPINTA = pinta(), keskipinta()


@functools.lru_cache(8192)
def _leikkaus(y, keski=False):
    G = KESKIPINTA if keski else PINTA; ok = (G[:, 0, 1] <= y) & (y <= G[:, -1, 1]); p = [np.array([np.interp(y, g[:, 1], g[:, 0]), np.interp(y, g[:, 1], g[:, 2])]) for g in G[ok]]
    if not ok[0]:
        r = G[:, -1] if y > 0 else G[:, 0]; o = np.argsort(r[:, 1]); p.insert(0, np.array([np.interp(y, r[o, 1], r[o, 0]), np.interp(y, r[o, 1], r[o, 2])]))
    p = np.array(p); return p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-5]]


def leikkaus(y, sis=0.0):
    """Oikean laidan sisäpinta tasossa y: pisteet (x, z) kölistä laitaan, siirrettynä sis metriä sisäänpäin."""
    p = _leikkaus(round(float(y), 5))
    if not sis: return p
    q = np.concatenate([p[:1] * [-1, 1], p]); d = yks(np.diff(q, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1); m = yks(n[:-1] + n[1:]); m = np.concatenate([m / (m * n[1:]).sum(1, keepdims=True), n[-1:]]); return p + sis * m


def puoli(y, z, sis=0.0): p = leikkaus(y, sis); return float(np.interp(z, p[:, 1], p[:, 0]))
def laita_z(y): return float(_leikkaus(round(float(y), 5))[-1, 1])
def tukipuu_z(y): return ISTUIN["z"] - .028 + .35 * (laita_z(y) - _z)                     # tuhtojen alla kulkevan listan yläreuna: nousee vähän päitä kohti
def lattian_reuna(y): return puoli(y, VENE["lattia"] - .0185, KAARI + .0015) - .006


# ---------- kappaleet ----------

def tanko(R, laji, terava=True, suunta=None, sisa=None, arpa=0.0):
    """Umpinainen kappale renkaista R (n, k, 3), k parillinen. terava: joka sivulla omat kärkensä. sisa: luku jokaiselle sivulle. Tahot käännetään ulospäin tilavuuden merkistä."""
    n, k = R.shape[:2]; R = np.asarray(R, float); kes = R.mean(1); T = yks(np.gradient(kes, axis=0)); pit = np.r_[0, np.linalg.norm(np.diff(kes, axis=0), axis=1).cumsum()]; V, F, S, A, C, m = [], [], [], [], [], 0
    def lisaa(v, f, s, c, si): nonlocal m; V.append(v); F.append(np.asarray(f) + m); S.append(s); A.append(c); C.append(np.full(len(v), si)); m += len(v)
    poikki = np.concatenate([np.zeros((n, 1)), np.linalg.norm(np.diff(np.concatenate([R, R[:, :1]], 1), axis=1), axis=2).cumsum(1)], 1); i = np.arange(n - 1)[:, None]
    for j in range(k) if terava else [None]:
        a = [j, (j + 1) % k] if terava else list(range(k)); w = len(a); v = R[:, a].reshape(-1, 3); q = np.arange(1) if terava else np.arange(k); f = np.stack([i * w + q, i * w + (q + 1) % w, (i + 1) * w + (q + 1) % w, (i + 1) * w + q], -1).reshape(-1, 4)
        lisaa(v, f, np.repeat(T, w, 0), np.column_stack([np.repeat(pit, w), (poikki[:, [j, j + 1]] if terava else poikki[:, :k]).ravel(), np.full(n * w, arpa)]), 0.0 if sisa is None else sisa[j] if terava else sisa[0])
    for e, r in ((0, R[0]), (n - 1, R[-1])):
        f = np.array([(j, j + 1, k - 2 - j, k - 1 - j) for j in range(k // 2 - 1)]); lisaa(r, f if e else f[:, ::-1], np.repeat(T[e:e + 1], k, 0), np.column_stack([np.full(k, pit[e]), poikki[e, :k], np.full(k, arpa)]), 0.0 if sisa is None else max(sisa))
    V, F, S, A, C = np.concatenate(V), np.concatenate(F), np.concatenate(S), np.concatenate(A), np.concatenate(C)
    if tilavuus(V, F) < 0: F = F[:, ::-1]
    if suunta is not None: S = np.broadcast_to(np.asarray(suunta, float), S.shape).copy(); A[:, :2] = np.stack([V @ np.asarray(suunta, float), np.where(np.abs(suunta[0]) > .5, V[:, 1], V[:, 0]) + V[:, 2]], 1)
    return V, F, dict(suunta=S, kohta=A, sisa=C, laji=np.full(len(V), float(LAJIT[laji])))


def kolmiot(F): return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def tilavuus(V, F): a, b, c = (V[kolmiot(F)[:, i]] for i in range(3)); return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


def peili(osa):
    V, F, a = osa; return V * [-1, 1, 1], F[:, ::-1], dict(a, suunta=a["suunta"] * [-1, 1, 1], kohta=np.column_stack([a["kohta"][:, :2], (a["kohta"][:, 2] + .37) % 1]))


def laudat(n=121):
    """Viisi lautaa: ylemmän laudan alareuna lepää alemman yläreunan ulkopinnalla ja on viistetty niin, että laudat ovat kiinni toisissaan mutta eivät sisäkkäin."""
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2 * .5 + np.linspace(0, 1, n) * .5; L = viivat(s); T = np.gradient(L, axis=1); T = yks(T[:-1] + T[1:]); c = yks(L[1:] - L[:-1]); N = yks(np.cross(T, c)); t, out, D, al = paksuus(s)[:, None], [], None, None
    for i in range(5):
        A, Du = L[i + 1], L[i + 1] + t * N[i]
        if i: B1 = D + RAKO * yks(N[i - 1] + N[i]); B = D + LIMI * al + RAKO * N[i - 1]
        else: B = L[0]; B1 = L[0] + LIMI * c[0]
        C = B + t * N[i]; e = Du - C; f = ((B1 - C) * e).sum(-1, keepdims=True) / (e * e).sum(-1, keepdims=True); C1 = C + f * e; C1 = C1 + N[i] * np.maximum(.5 * t - ((C1 - B1) * N[i]).sum(-1, keepdims=True), 0)
        out.append(tanko(np.stack([C, C1, Du, A, B1, B], 1), "lauta", sisa=[0, 0, 1, 1, 1, 0], arpa=(i * .381 + .13) % 1)); D, al = Du, yks(C1 - Du)
    return out


def vannas(n=150):
    """Perävannas, köli ja keulavannas yhtenä käyränä: köli laudoituksen alla, vannakset näkyvät myös sisällä, päät nousevat laidan yli."""
    s = np.linspace(.12, .88, 9); k = viivat(s)[0, :, 1:]; e = lambda p, h: p[-1] + yks(p[-1] - p[-2]) * h; q = np.concatenate([[e(PERA, .085)], PERA[::-1], k, KEULA, [e(KEULA, .105)]]); d = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
    from scipy.interpolate import PchipInterpolator
    x = np.linspace(0, d[-1], n); p = PchipInterpolator(d, q)(x); T = yks(np.gradient(p, axis=0)); u = np.stack([T[:, 1], -T[:, 0]], 1); w = np.clip((p[:, 1] + .105) / .16, 0, 1); w = w * w * (3 - 2 * w); y = p[:, 0]; wi = np.clip(np.where(y > 0, y - KAARET[-1] - .03, KAARET[0] - .03 - y) / .15, 0, 1); wi = wi * wi * (3 - 2 * wi); ulos, sis, a = .025 + .021 * w, -.0012 + .037 * wi, .028 + .007 * w
    o, i = p + u * ulos[:, None], p - u * sis[:, None]; r = lambda x_, yz: np.column_stack([x_, yz]); o[:, 1] = np.maximum(o[:, 1], -VENE["uppouma"])
    return tanko(np.stack([r(a * (1 - .30 * w), o), r(a, p + u * .4 * ulos[:, None]), r(a, i), r(-a, i), r(-a, p + u * .4 * ulos[:, None]), r(-a * (1 - .30 * w), o)], 1), "vannas", sisa=[0, 0, 1, 0, 0, 0], arpa=.5)


def kaari(y, lev=.034, arpa=0.0):
    """Kaari laidasta laitaan lautojen sisäreunoja vasten; pohjalla se on paksumpi ja päältä tasainen, ja pohjalaudat lepäävät sen päällä."""
    def koko(y, sis): p = leikkaus(y, sis).copy(); p[:, 1] = np.minimum(p[:, 1], laita_z(y) - .0005); return np.concatenate([p[::-1], p * [-1, 1]])
    r = []
    for y_, sis in ((y - lev / 2, 2 * RAKO), (y + lev / 2, 2 * RAKO), (y + lev / 2, KAARI + RAKO), (y - lev / 2, KAARI + RAKO)):
        q = koko(y_, sis)
        if sis > KAARI: q[:, 1] = np.maximum(q[:, 1], VENE["lattia"] - .0192)
        r.append(np.column_stack([q[:, 0], np.full(len(q), y_), q[:, 1]]))
    return tanko(np.stack(r, 1), "kaari", sisa=[1, 1, 1, 1], arpa=arpa)


def laitapuu(n=81):
    """Vaalea puu laidan päällä keulasta perään: peittää laudan ja kaarten päät."""
    s = np.linspace(0, 1, n); A, t = viivat(s)[5], paksuus(s)[:, None]; h = yks(np.gradient(A, axis=0) * [1, 1, 0]); h = np.stack([h[:, 1], -h[:, 0], 0 * h[:, 0]], 1); o, i = A + h * (t + .016 - 2.4 * (PAKSUUS - t)), A - h * (KAARI + .009); i[:, 0] = np.maximum(i[:, 0], .0012); z = np.array([0, 0, 1.0])
    return tanko(np.stack([o + z * .0002, o + z * (PUU + .001), i + z * (PUU + .001), i + z * .0002], 1), "laitapuu", sisa=[0, 1, 1, 1], arpa=.7)


def levy(ys, lev, za, zy, laji, suunta, arpa):
    """Vaakasuora lauta: lev(y) = (vasen, oikea) reuna."""
    r = [[(b, y, za), (b, y, zy), (a, y, zy), (a, y, za)] for y in ys for a, b in [lev(y)]]; return tanko(np.array(r), laji, sisa=[1, 1, 1, 1], suunta=suunta, arpa=arpa)


def pohjalaudat():
    z = VENE["lattia"]; out = []; ys = np.linspace(-1.50, 1.44, 50)
    for k, (a, b) in enumerate(LATTIA):
        r = np.array([lattian_reuna(y) for y in ys]); ok = np.flatnonzero(np.minimum(b, r) > max(a, 0) + .035); y0 = ys[ok[0]:ok[-1] + 1]; f = (lambda y: (-min(b, lattian_reuna(y)), min(b, lattian_reuna(y)))) if a < 0 else (lambda y, a=a, b=b: (a, min(b, lattian_reuna(y))))
        q = levy(y0, f, z - .018, z, "pohjalauta", (0, 1.0, 0), (.21 + .29 * k) % 1); out.append(q)
        if a > 0: out.append(peili(q))
    return out


def tuhdot():
    """Keskituhto yhtenä lautana, keula- ja perätuhto kahdesta laudasta. Päät kaaria vasten."""
    out = []
    for nimi, reunat in (("keski", [(ISTUIN["y"] - ISTUIN["syvyys"] / 2, ISTUIN["y"] + ISTUIN["syvyys"] / 2)]), ("keula", [(1.22, 1.385), (1.392, 1.56)]), ("pera", [(-1.44, -1.262), (-1.625, -1.447)])):
        za = max(tukipuu_z(y) for r in reunat for y in r) + RAKO
        for k, (a, b) in enumerate(reunat):
            lev = lambda y: (lambda w: (-w, w))(puoli(y, za, KAARI + .003)); out.append((f"tuhto.{nimi}{k + 1 if len(reunat) > 1 else ''}", levy(np.linspace(a, b, 7), lev, za, za + .0275, "tuhto", (1.0, 0, 0), (.3 + .41 * len(out)) % 1)))
    return out


def tukipuu(n=61):
    ys = np.linspace(-1.70, 1.64, n); z = np.array([tukipuu_z(y) for y in ys]); x = np.array([puoli(y, q - .042, KAARI + 2 * RAKO) for y, q in zip(ys, z)]); return tanko(np.stack([np.column_stack([x + d, ys, z + e]) for d, e in ((0, -.042), (0, 0), (-.014, 0), (-.014, -.042))], 1), "kaari", sisa=[1, 1, 1, 1], arpa=.9)


def pyorea(p, q, r0, r1, laji, arpa=.4, k=10):
    p, q = np.array(p, float), np.array(q, float); a = np.linspace(0, 2 * np.pi, k, endpoint=False); s = np.linspace(0, 1, 5)[:, None, None]; r = r0 + (r1 - r0) * s; return tanko(p + (q - p) * s + r * np.stack([np.cos(a), np.sin(a), 0 * a], 1)[None], laji, terava=False, arpa=arpa)


def hanka():
    """Pölkky laitapuun päällä ja kaksi puutappia."""
    ys = np.linspace(HANKA_Y - .16, HANKA_Y + .16, 13); x = np.array([puoli(y, 9) for y in ys]) + .001; z = np.array([laita_z(y) for y in ys]) + PUU + .001 + RAKO; h = .034 * np.clip((.17 - np.abs(ys - HANKA_Y)) / .06, .3, 1)
    out = [tanko(np.stack([np.column_stack([x + d, ys, z + e]) for d, e in ((.020, 0 * h), (.020, h), (-.020, h), (-.020, 0 * h))], 1), "hanka", sisa=[0, 1, 1, 0], arpa=.2)]
    for d in (-.047, .047): a = float(np.interp(HANKA_Y + d, ys, x)); b = float(np.interp(HANKA_Y + d, ys, z)); out.append(pyorea((a, HANKA_Y + d, b + .012), (a + .006, HANKA_Y + d, b + .135), .0125, .0095, "hanka"))
    return out


def vene():
    """Kaikki osat veneen omissa koordinaateissa: [(nimi, V, F, attribuutit)]."""
    o = [("vannas", *vannas())]
    def pari(nimi, q): o.extend([(nimi + ".o", *q), (nimi + ".v", *peili(q))])
    for i, q in enumerate(laudat()): pari(f"lauta{i + 1}", q)
    pari("laitapuu", laitapuu()); pari("tukipuu", tukipuu())
    for i, y in enumerate(KAARET): o.append((f"kaari{i + 1}", *kaari(y, arpa=i * .277 % 1)))
    for i, q in enumerate(pohjalaudat()): o.append((f"pohjalauta{i + 1}", *q))
    o += [(n, *q) for n, q in tuhdot()]
    for n, q in zip(("hanka", "hankatappi1", "hankatappi2"), hanka()): pari(n, q)
    return o


def airo(pituus=2.50, arpa=.0):
    """Yksi airo makaa maassa: varsi y-akselilla, kädensija -y, lapa +y, alin kohta z = 0, origo keskellä. Varsi on veistetty kahdeksankulmaiseksi ja lapa kapea."""
    y = np.r_[0, .01, .13, .15, .20, np.linspace(.45, pituus - .80, 7), pituus - np.array([.72, .66, .58, .48, .34, .20, .10, .04, .012, 0])]; lapa = np.clip((y - pituus + .80) / .26, 0, 1); lapa = lapa * lapa * (3 - 2 * lapa); varsi = np.interp(y, [0, .01, .13, .15, .20, 1.0, pituus - .75, pituus], [.013, .016, .016, .017, .024, .024, .0175, .012])
    lev = varsi * (1 - lapa) + .056 * lapa * np.interp(y, [pituus - .10, pituus - .04, pituus - .012, pituus], [1, .93, .74, .45]); pak = varsi * (1 - lapa) + np.interp(y, [pituus - .7, pituus], [.013, .005]) * lapa; a = (np.arange(8) + .5) * np.pi / 4; c, s = np.cos(a) / np.cos(np.pi / 8), np.sin(a) / np.cos(np.pi / 8)
    s = s[None] * (1 - lapa[:, None]) + np.sign(s)[None] * np.where(np.abs(np.cos(a)) > .8, .45, 1)[None] * lapa[:, None]; R = np.stack([lev[:, None] * c[None], np.repeat(y[:, None] - pituus / 2, 8, 1), pak[:, None] * s + .024], -1); q = tanko(R, "airo", arpa=arpa); q[0][:, 2] -= q[0][:, 2].min(); return q


def airot(): return [("airo1", *airo(arpa=.2)), ("airo2", *airo(arpa=.65))]


def muunna(osat, M):
    """Osat 4 x 4 -matriisilla (mallin akseleista)."""
    R = np.asarray(M)[:3, :3]; return [(n, V @ R.T + np.asarray(M)[:3, 3], F, dict(a, suunta=a["suunta"] @ R.T)) for n, V, F, a in osat]


def omat(osat): return muunna(osat, AKSELIT)
def maailmaan(osat, t, maa): return muunna(osat, OT.vene_matriisi(t, maa) @ AKSELIT)


def yhdista(osat):
    """Yksi verkko kaikista osista: (V, F, attribuutit). laji ja sisa erottavat aineet varjostimessa."""
    m = np.cumsum([0] + [len(V) for _, V, _, _ in osat]); return np.concatenate([o[1] for o in osat]), np.concatenate([o[2] + k for o, k in zip(osat, m)]), {k: np.concatenate([o[3][k] for o in osat]) for k in osat[0][3]}


# ---------- vesi ja lattia ----------

def aukko(z=0.0, kallistus=0.0, M=None, n=60):
    """Veden pintaan tehtävän reiän reuna (2n, 2): vaakataso korkeudella z leikkaa kallistetun veneen lautojen keskeltä, joten reuna on puun sisällä eikä näy kummaltakaan puolelta. Pisteet kiertävät perästä oikeaa laitaa keulaan ja vasenta takaisin, ja niitä on aina yhtä monta: reikä elää kallistuksen mukana.
    Ilman matriisia pisteet ovat mallin akseleissa (x oikealle, y keulaan). M = OT.vene_matriisi(t, maa): pisteet ovat maailmassa, ks. aukko_nyt."""
    k = math.radians(kallistus); B = np.array([[math.cos(k), 0, math.sin(k), 0], [0, 1, 0, 0], [-math.sin(k), 0, math.cos(k), 0], [0, 0, 0, 1.0]]) if M is None else np.asarray(M) @ AKSELIT; w = lambda p: p @ B[2, :3] + B[2, 3] - z
    G = KESKIPINTA; pr = np.concatenate([G[::-1, 0], G[0, 1:-1], G[:, -1]]) * [0, 1, 1]; q = w(pr); i = np.flatnonzero(q <= 0); a, b = i[0], i[-1]; e = [np.interp(0, [q[y], q[x]], [pr[y, 1], pr[x, 1]]) for x, y in ((a - 1, a), (b + 1, b))]; out = [[], []]
    for y in (e[0] + e[1]) / 2 - (e[1] - e[0]) / 2 * np.cos(np.linspace(0, np.pi, n)):
        p = _leikkaus(round(float(y), 5), True)
        for lista, m in zip(out, (1, -1)):
            r = np.column_stack([p[:, 0] * m, np.full(len(p), y), p[:, 1]]); h = w(r); i = np.flatnonzero((h[:-1] <= 0) & (h[1:] > 0)); lista.append(r[0] if not len(i) else r[i[-1]] + (r[i[-1] + 1] - r[i[-1]]) * h[i[-1]] / (h[i[-1]] - h[i[-1] + 1]))
    return (np.array(out[0] + out[1][::-1]) @ B[:3, :3].T + B[:3, 3])[:, :2]


def aukko_nyt(t, maa): return aukko(OT.PINTA[maa], M=OT.vene_matriisi(t, maa))


def lattia_z(x, y):
    """Pinnan korkeus veneen sisällä: pohjalaudat, ja niiden vieressä nouseva laita. Ulkopuolella laidan korkeus."""
    x, y = np.broadcast_arrays(np.abs(np.asarray(x, float)), np.asarray(y, float)); z = np.empty(x.shape)
    for i in np.ndindex(x.shape): p = leikkaus(np.clip(y[i], -2.0, 2.0)); z[i] = max(VENE["lattia"], float(np.interp(x[i], p[:, 0], p[:, 1])))
    return z if z.ndim else float(z)


# ---------- mittaus ----------

def _numba():
    import numba as nb
    nb.set_num_threads(min(6, nb.get_num_threads()))                                     # kone on yleensä täynnä renderöintiä

    @nb.njit(parallel=True, cache=False)
    def sisalla(p, a, b, c):
        """Pisteen kiertoluku ja etäisyys pintaan."""
        n = len(p); w, d = np.zeros(n), np.full(n, 1e9)
        for i in nb.prange(n):
            ww, dd = 0.0, 1e9
            for j in range(len(a)):
                A, B, C = a[j] - p[i], b[j] - p[i], c[j] - p[i]; la, lb, lc = np.sqrt((A * A).sum()), np.sqrt((B * B).sum()), np.sqrt((C * C).sum()); det = A[0] * (B[1] * C[2] - B[2] * C[1]) - A[1] * (B[0] * C[2] - B[2] * C[0]) + A[2] * (B[0] * C[1] - B[1] * C[0])
                ww += 2 * np.arctan2(det, la * lb * lc + (A * B).sum() * lc + (B * C).sum() * la + (C * A).sum() * lb)
                e, f = B - A, C - A; m = np.array([e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]); mm = (m * m).sum(); q = 1e9
                if mm > 1e-20:
                    t = (A * m).sum() / mm; h = t * m; v = h - A; ee, ef, ff, ve, vf = (e * e).sum(), (e * f).sum(), (f * f).sum(), (v * e).sum(), (v * f).sum(); de = ee * ff - ef * ef; s_, r_ = (ff * ve - ef * vf) / de, (ee * vf - ef * ve) / de
                    if s_ >= 0 and r_ >= 0 and s_ + r_ <= 1: q = np.sqrt((h * h).sum())
                for X, Y in ((A, B), (B, C), (C, A)):
                    g = Y - X; gg = (g * g).sum(); u = min(1.0, max(0.0, -(X * g).sum() / gg)) if gg > 1e-20 else 0.0; z = X + u * g; q = min(q, np.sqrt((z * z).sum()))
                dd = min(dd, q)
            w[i], d[i] = ww / (4 * np.pi), dd
        return w, d

    @nb.njit(parallel=True, cache=False)
    def osuma(o, d, a, b, c):
        """Lähin osuma säteen varrella (1 = kohdepiste)."""
        n = len(o); t = np.full(n, 1e9)
        for i in nb.prange(n):
            for j in range(len(a)):
                ex, ey, ez, fx, fy, fz = b[j, 0] - a[j, 0], b[j, 1] - a[j, 1], b[j, 2] - a[j, 2], c[j, 0] - a[j, 0], c[j, 1] - a[j, 1], c[j, 2] - a[j, 2]; hx, hy, hz = d[i, 1] * fz - d[i, 2] * fy, d[i, 2] * fx - d[i, 0] * fz, d[i, 0] * fy - d[i, 1] * fx; de = ex * hx + ey * hy + ez * hz
                if abs(de) < 1e-14: continue
                sx, sy, sz = o[i, 0] - a[j, 0], o[i, 1] - a[j, 1], o[i, 2] - a[j, 2]; u = (sx * hx + sy * hy + sz * hz) / de
                if u < -1e-9 or u > 1 + 1e-9: continue
                qx, qy, qz = sy * ez - sz * ey, sz * ex - sx * ez, sx * ey - sy * ex; v = (d[i, 0] * qx + d[i, 1] * qy + d[i, 2] * qz) / de
                if v < -1e-9 or u + v > 1 + 1e-9: continue
                x = (fx * qx + fy * qy + fz * qz) / de
                if 1e-6 < x < t[i]: t[i] = x
        return t

    @nb.njit(cache=False)
    def rasteri(u, z, F, zb, ib):
        H, W = zb.shape
        for k in range(len(F)):
            a, b, c = F[k]
            if min(z[a], z[b], z[c]) < .04: continue
            x0, y0, x1, y1, x2, y2 = u[a, 0], u[a, 1], u[b, 0], u[b, 1], u[c, 0], u[c, 1]; A = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(A) < 1e-12: continue
            for j in range(max(0, int(np.floor(min(y0, y1, y2)))), min(H, int(np.ceil(max(y0, y1, y2))) + 1)):
                for i in range(max(0, int(np.floor(min(x0, x1, x2)))), min(W, int(np.ceil(max(x0, x1, x2))) + 1)):
                    px, py = i + .5, j + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / A; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / A
                    if w1 < 0 or w2 < 0 or w1 + w2 > 1: continue
                    d = 1 / ((1 - w1 - w2) / z[a] + w1 / z[b] + w2 / z[c])
                    if d < zb[j, i]: zb[j, i], ib[j, i] = d, k
    return sisalla, osuma, rasteri


def naytteet(V, F):
    """Pisteitä tahojen pinnalla."""
    a, b, c, d = (V[F[:, i]] for i in range(4)); out = []
    for u in (.25, .75):
        for v in (.06, .5, .94): out.append((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v)
    return np.concatenate(out)


LIITOKSET = [("lauta", "vannas"), ("laitapuu", "vannas"), ("hankatappi", "hanka")]      # nämä kuuluvat upota toisiinsa: laudan ja laitapuun pää vannakseen, tappi pölkkyyn


def mittaa():
    from collections import Counter
    sisalla, osuma, _ = _numba(); o = vene(); kaikki = o + airot(); lappi = lambda t: print("  " + t)
    print("MITAT"); V, F, _a = yhdista(o); R = yhdista([q for q in o if not q[0].startswith("hanka")])[0]; kes = np.abs(R[:, 1] - LEVEIN) < .06; laidat = yhdista([q for q in o if q[0].startswith("laitapuu")])[0]
    lappi(f"pituus {np.ptp(R[:, 1]):.3f} m (keula {R[:, 1].max():+.3f}, perä {R[:, 1].min():+.3f}), leveys {np.ptp(R[:, 0]):.3f}, laita keskellä {laidat[np.abs(laidat[:, 1] - LEVEIN) < .06, 2].max():+.3f}, keulassa {laidat[laidat[:, 1] > 2.1, 2].max():+.3f}, perässä {laidat[laidat[:, 1] < -2.1, 2].max():+.3f}, vannaksen pää {R[R[:, 1] > 0, 2].max():+.3f} / {R[R[:, 1] < 0, 2].max():+.3f}, alin {R[:, 2].min():+.3f}")
    ys = np.linspace(-2.1, 2.1, 211); ala = []
    for y in ys: p = leikkaus(y, -PAKSUUS); q = np.linspace(-.17, 0, 60); ala.append(2 * np.trapezoid(np.where(q >= p[0, 1], np.interp(q, p[:, 1], p[:, 0]), 0), q))
    lappi(f"uppouma vedessä {1000 * np.trapezoid(ala, ys):.0f} kg; lattia {VENE['lattia']:+.2f}, leveys y -1 / 0 / +1: " + " / ".join(f"{200 * min(LATTIA[-1][1], lattian_reuna(y)):.0f}" for y in (-1, 0, 1)) + f" cm; istuin {[q for q in o if q[0] == 'tuhto.keski'][0][1][:, 2].max():+.3f}; osia {len(o)}, kärkiä {len(V)}, tahoja {len(F)}")
    print("UMPINAISUUS JA NORMAALIT"); huono = []
    for n, v, f, _ in kaikki:
        _, w = np.unique(np.round(v, 7), axis=0, return_inverse=True); g = w.ravel()[f]; e = Counter(); [e.update(map(tuple, g[:, [i, (i + 1) % 4]].tolist())) for i in range(4)]; e = {k: x for k, x in e.items() if k[0] != k[1]}; auki = sum(x != 1 or e.get(k[::-1], 0) != 1 for k, x in e.items()); t = tilavuus(v, f)
        if auki or t <= 0: huono.append((n, auki, round(t, 6)))
    lappi(f"{len(kaikki)} osaa: avoimia tai väärin päin kulkevia reunoja tai negatiivinen tilavuus: {huono or 'ei yhtään'}")
    vaara = yht = 0
    for n, v, f, _ in kaikki:
        g = f[:, :3]; m = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); ala = np.linalg.norm(m, axis=1); i = np.flatnonzero(ala > 1e-6); c = v[f[i]].mean(1); m = m[i] / ala[i, None]; t = v[kolmiot(f)]; u, _d = sisalla(c + m * .0025, t[:, 0], t[:, 1], t[:, 2]); q, _d = sisalla(c - m * .0025, t[:, 0], t[:, 1], t[:, 2]); vaara += int(((np.abs(u) > .5) | (np.abs(q) < .5)).sum()); yht += len(i)
    lappi(f"normaalin puolella ilmaa ja takana puuta (2,5 mm pinnasta): {yht - vaara} / {yht} tahoa")
    print("LÄPIMENOT (osan pinnan pisteitä toisen osan sisällä, syvyys mm)"); K_ = {n: (v, naytteet(v, f), v[kolmiot(f)].astype(float)) for n, v, f, _ in o}; loyto = {}
    for n, (v, p, _t) in K_.items():
        for m, (w, _, t) in K_.items():
            if n == m: continue
            ok = ((p > w.min(0)) & (p < w.max(0))).all(1)
            if not ok.any(): continue
            kl, et = sisalla(p[ok], t[:, 0], t[:, 1], t[:, 2]); s = np.where(np.abs(kl) > .5, et, 0).max()
            if s > .0003: avain = tuple(sorted((n.split(".")[0].rstrip("0123456789"), m.split(".")[0].rstrip("0123456789")))); loyto[avain] = max(loyto.get(avain, (0,)), (1000 * s, n, m))
    sallittu = {tuple(sorted(x)) for x in LIITOKSET}
    for k, x in sorted(loyto.items()): lappi(f"{'liitos ' if k in sallittu else 'VIRHE  '} {x[1]} / {x[2]}: {x[0]:.1f} mm")
    lappi(f"muita kuin tarkoitettuja liitoksia: {sum(k not in sallittu for k in loyto)}")
    print("REIÄT (säteitä veneen sisältä joka suuntaan; suuaukon päälle on pantu kansi, joten jokaisen säteen pitää osua)"); r = yhdista([q for q in o if q[0].startswith(("lauta", "vannas", "laitapuu"))]); t = r[0][kolmiot(r[1])]; A = viivat(np.linspace(0, 1, 200))[5] + [0, 0, .015]; A = np.concatenate([[[0, -2.24, A[0, 2]]], A, [[0, 2.24, A[-1, 2]]]]); B = A * [-1, 1, 1]; t = np.concatenate([t, np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)]); g = np.random.default_rng(1); s0 = np.concatenate([(lambda q, h: np.column_stack([np.interp(h, q[:, 1], q[:, 0]) * g.uniform(-.9, .9, 100), np.full(100, y), h]))(q, g.uniform(q[0, 1] + .002, q[-1, 1] - .01, 100)) for y in np.linspace(-2.1, 2.1, 600) for q in [leikkaus(y)]]); x = osuma(s0, yks(g.normal(size=s0.shape)), t[:, 0], t[:, 1], t[:, 2]); lappi(f"{len(x)} sädettä, ulos pääsi {int((x > 9).sum())}")
    print("VEDEN AUKKO")
    for nimi, t_, maa in [("tyven", None, 0), ("kallistus 8", None, 8), ("kallistus -8", None, -8)] + [(f"{m} {t:.1f}", t, m) for m, t in (("koti", 128), ("koti", 144.96), ("koti", 150.45), ("koti", 152.5), ("selka", 153), ("selka", 172), ("vieras", 236), ("vieras", 247.4))]:
        if t_ is None: k = math.radians(maa); B = np.array([[math.cos(k), 0, math.sin(k), 0], [0, 1, 0, 0], [-math.sin(k), 0, math.cos(k), 0], [0, 0, 0, 1.0]]); q, z = aukko(0, maa), 0.0
        else: B = OT.vene_matriisi(t_, maa) @ AKSELIT; q, z = aukko_nyt(t_, maa), OT.PINTA[maa]
        p = (np.column_stack([q, np.full(len(q), z)]) - B[:3, 3]) @ B[:3, :3]; w = np.zeros(len(p)); et = np.full(len(p), 9.0)
        for n, (v, _, tt) in K_.items():
            if n.startswith(("lauta", "vannas")): a, b = sisalla(p, tt[:, 0], tt[:, 1], tt[:, 2]); w = np.maximum(w, np.abs(a)); et = np.minimum(et, b)
        ulkona = w < .5; lappi(f"{nimi}: {len(q)} pistettä, puun sisällä {100 * (~ulkona).mean():.0f} %, muut enintään {1000 * et[ulkona].max() if ulkona.any() else 0:.1f} mm puusta; pituus {np.ptp(p[:, 1]):.2f}, leveys {np.ptp(p[:, 0]):.2f} m; laita vedestä matalimmillaan {(laidat @ B[2, :3] + B[2, 3] - z).min():.2f} m")
    print("RANTA")
    for m, t in (("koti", 128), ("koti", 151.2), ("vieras", 239.95), ("vieras", 246)): W = np.concatenate([q[1] for q in maailmaan(o, t, m)]); h = W[:, 2] - OT.korkeus(m, W[:, 0], W[:, 1]); i = h.argmin(); lappi(f"{m} {t}: köli pohjasta {1000 * h[i]:+.0f} mm, {V[i, 1]:+.2f} m veneen keskeltä keulaan päin")
    a = airot()[0][1]; print("AIRO"); lappi(f"pituus {np.ptp(a[:, 1]):.2f}, lapa {np.ptp(a[a[:, 1] > .6, 0]):.3f} m, alin {a[:, 2].min():.3f}")


# ---------- piirros ----------

VARI = np.array([(46, 58, 78), (52, 66, 90), (98, 118, 132), (150, 170, 184), (132, 156, 172), (112, 132, 146), (96, 116, 134), (120, 146, 164)], float)      # lajien värit (BGR)
_RAS = []


def piirra(osat, ka, ko, mm, ylos=(0, 0, 1.0), w=720, h=480, aur=(-.55, .55, .42), vesi=0.0, reika=None, muut=()):
    """Oma rasterointi: osat maailmassa, auringon varjo, veden pinta ja sen aukko. muut: [(V, F, väri)], esimerkiksi hiekka ja poika. aur=None: ei aurinkoa."""
    ras = _RAS[0] if _RAS else _RAS.append(_numba()[2]) or _RAS[0]; V, F, a = yhdista(osat); F = kolmiot(F); l = a["laji"][F[:, 0]].astype(int); C = VARI[l] * (.84 + .32 * a["kohta"][F[:, 0], 2])[:, None]; C = np.where(((l == 0) & (a["sisa"][F[:, 0]] > .5))[:, None], C * 1.55, C)
    for v, f, c in muut: F = np.concatenate([F, (kolmiot(f) if f.shape[1] == 4 else f) + len(V)]); V = np.concatenate([V, v]); C = np.concatenate([C, np.tile(np.array(c, float), (len(F) - len(C), 1))])
    n = yks(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); S2 = 2; W, H = w * S2, h * S2; c = np.array(ka, float)
    def linssi(f, y): f = yks(np.array(f, float)); s = yks(np.cross(f, y)); return f, s, np.cross(s, f)
    f, s, y = linssi(np.array(ko, float) - c, ylos); k = mm / 36 * W; d = V - c; z = d @ f; u = np.stack([W / 2 + d @ s / np.maximum(z, 1e-3) * k, H / 2 - d @ y / np.maximum(z, 1e-3) * k], 1); zb, ib = np.full((H, W), 1e9), np.full((H, W), -1); ras(u, z, F, zb, ib)
    ax, ay = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); D = f + s * ((ax - W / 2) / k)[..., None] - y * ((ay - H / 2) / k)[..., None]; vz = np.where(D[..., 2] < -1e-4, (vesi - c[2]) / np.minimum(D[..., 2], -1e-4), 1e9); im = np.where((D[..., 2] > 0)[..., None], np.array([226, 214, 200.0]), np.array([196, 178, 150.0])); m = ib >= 0; pi = c + D * np.where(m, zb, 0)[..., None]; nn = n[ib]; nn = np.where(((nn * D).sum(-1) > 0)[..., None], -nn, nn)
    if aur is None: varjo = lambda p: np.ones(p.shape[:-1], bool); au = np.array([0, 0, 1.0])
    else:
        N = 1500; au = yks(np.array(aur, float)); lf, ls, ly = linssi(-au, (0, 0, 1.0)); kes = osat[0][1].mean(0); lu = lambda p: (np.stack([N / 2 + (p - kes) @ ls * N / 6, N / 2 - (p - kes) @ ly * N / 6], -1), (p - kes) @ lf + 60); lb, li = np.full((N, N), 1e9), np.full((N, N), -1); q, qz = lu(V); ras(q, qz, F, lb, li)
        def varjo(p): q, qz = lu(p); i, j = q[..., 0].astype(int), q[..., 1].astype(int); ok = (i >= 0) & (i < N) & (j >= 0) & (j < N); return ok & (qz > lb[np.clip(j, 0, N - 1), np.clip(i, 0, N - 1)] + .014)
    va = np.clip(nn @ au, 0, 1) * ~varjo(pi) * m; im = np.where(m[..., None], C[ib] * (.62 + .34 * nn[..., 2:] + 1.05 * va[..., None]), im)
    if reika is not None:
        import matplotlib.path as mp
        ok = (vz < zb) & (vz < 200); p = c + D * np.where(ok, vz, 0)[..., None]; r = np.zeros(ok.shape, bool); r[ok] = ~mp.Path(reika).contains_points(p[ok][:, :2]); im[r] = np.where((varjo(p[r]) & (aur is not None))[:, None], np.array([128, 112, 92.0]), np.array([192, 176, 152.0]) - 14 * (np.sin(p[r][:, 1:2] * 9 + 2 * np.sin(p[r][:, :1] * 2)) > .6))
    return np.clip(im, 0, 255).astype(np.uint8).reshape(h, S2, w, S2, 3).mean((1, 3)).astype(np.uint8)


YLEIS = dict(sivulta=((6.0, 0, .55), (0, 0, .2), 46), viistosti_edesta=((2.6, 4.4, 1.7), (0, .15, .12), 40), ylhaalta_perasta=((-1.4, -4.2, 2.6), (.05, .1, .1), 38), sisalta=((.62, -1.9, 1.35), (-.05, .7, .0), 24), paalta=((0, .001, 9.0), (0, 0, 0), 60), edesta=((0, 7.0, .8), (0, 0, .2), 60))
HETKI = {"3B": 128.0, "3D": 145.9, "3E": 154.0, "3G": 172.0, "3M": 247.4, "3F": 160.0, "3I": 192.0, "3K": 238.0, "3L": 242.0, "3C": 134.0, "3J": 215.0}
AIROT_HIEKALLA = [(-41.85, -5.45, 287.0), (-41.70, -5.80, 294.0)]                          # ehdotus kotirannan airoille: keskikohta maailmassa ja lavan suunta (kompassi). Kuivalla hiekalla veneen oikealla puolella, näkyvät otoksessa 3B


def maalla(airo_, x, y, suunta, maa="koti"):
    """Airo maan pinnalle: kaltevuus kädensijan ja lavan alta."""
    a = math.radians(suunta); d = np.array([math.sin(a), math.cos(a)]); r = np.linspace(-1.2, 1.2, 25); z = np.asarray(OT.korkeus(maa, x + r * d[0], y + r * d[1])); k, _ = np.polyfit(r, z, 1); f = yks(np.array([*d, k])); s = yks(np.cross(f, [0, 0, 1.0])); M = np.eye(4); M[:3, :3] = np.column_stack([s, f, np.cross(s, f)]); M[:3, 3] = x, y, float((z - k * r).max()); return muunna([airo_], M)[0]


def hiekka(maa, x, y, r=9.0, vali=.15):
    X, Y = np.meshgrid(np.arange(x - r, x + r, vali), np.arange(y - r, y + r, vali), indexing="ij"); a = np.arange(X.size).reshape(X.shape); return np.stack([X, Y, OT.korkeus(maa, X, Y)], -1).reshape(-1, 3), np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4), (140, 170, 188)


def kuva(n, w=720, t=None, muut=()):
    """Yleiskuva (YLEIS) tai otoksen kamera omalla hetkellään."""
    if n in YLEIS: ka, ko, mm = YLEIS[n]; return piirra(vene(), ka, ko, mm, (0, 0, 1.0) if n != "paalta" else (1.0, 0, 0), w, w * 2 // 3, reika=aukko(), muut=muut)
    q = OT.OTOKSET[n]; t = t or HETKI[n]; maa = q["maa"]; ka, ko, mm, y = OT.kamera_nyt(n, t); o = maailmaan(vene(), t, maa); x0, y0, _ = OT.vene(t, maa); ko_, su = (float(np.interp(t, *zip(*OT.AURINKO[k]))) for k in ("korkeus", "suunta")); a, b = math.radians(su), math.radians(max(ko_, 0))
    if maa == "koti": o += [maalla(q_, *p) for q_, p in zip(airot(), AIROT_HIEKALLA)]
    m = list(muut) + ([hiekka(maa, x0 + 4, y0)] if maa == "koti" else [hiekka(maa, x0, y0 + 5)] if maa == "vieras" else []); return piirra(o, ka, ko, mm, y, w, int(w * q["koko"][1] / q["koko"][0]), (math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)) if ko_ > 2 and maa != "vieras" else None, OT.PINTA[maa], aukko_nyt(t, maa), m)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "mittaa": mittaa()
    else:
        import cv2
        R = []
        for n in a[2].split(",") if len(a) > 2 else [*YLEIS, "3B", "3D", "3E", "3G", "3M"]: n, _, t = n.partition("@"); im = kuva(n, int(a[3]) if len(a) > 3 else 720, float(t) if t else None); cv2.putText(im, n, (8, 22), 0, .7, (0, 0, 200), 2, cv2.LINE_AA); R.append(im)
        hh = max(x.shape[0] for x in R); R = [np.vstack([x, np.full((hh - x.shape[0], x.shape[1], 3), 255, np.uint8)]) for x in R]; k = min(3, len(R)); R += [R[0] * 0 + 255] * (-len(R) % k); cv2.imwrite(a[1], np.vstack([np.hstack(R[i:i + k]) for i in range(0, len(R), k)]))
