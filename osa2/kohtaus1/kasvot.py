"""Pojan kasvot: lepokasvo lapsen mittoihin, 52 ARKit-muotoa (ICT-FaceKitin skannatut ilmeet pojan verkossa, kosketukset kasvorigi.py) ja oikean ihmisen kasvojen liike (build/osa2/kasvot2/liike/*.npz, lähteet ja lisenssit lahteet.md). Yhtään ilmettä ei koodata: arvot, räpäytykset, katse ja pään liike ovat tallenteesta samassa vauhdissa.

Käyttö samoin kuin ilmeet.py (kuvaus.py:ssä  import kasvot as IL):
    A, lisa = IL.kasvoille(h, e, o.t, [(musiikin hetki, "sammuu_kaukaisuus", tallenteen hetki)])     # pään liike esitykseen e; A = {nimi: (n,)}, lisa = mitta piirrosten valintaan
    IL.avaimet(h, ruudut, A)                                                                          # muotoavaimet: yksi per piirros
Projektin Pythonilla:  kasvot.py lepo      -> poika8_kasvot.npz (lepokasvon korjaus MakeHumanin CC0-muodoista) ja sen jälkeen rigi ja ICT-muodot uudestaan (kasvorigi.rakenna, ict_muodot -> build/osa2/kasvot2/arkit52_ict.npz); lähtötiedot kansiossa build/osa2/kasvot2"""
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "elokuva"), str(J / "osa2/kohtaus1")]
import keho as K                                                                          # noqa: E402
import poika8_muoto as PM                                                                 # noqa: E402
import kasvorigi as KR                                                                    # noqa: E402

LIIKE, KOHTEET = J / "build/osa2/kasvot2/liike", J / "build/osa2/kasvot2/mittaus/kohteet"; VASTAAVUUS = J / "build/osa2/kasvot2/mittaus/vastaavuus.npz"; HAKU, ICT = J / "build/osa2/kasvot2/haku", J / "build/osa2/kasvot2/arkit52_ict.npz"
# lepokasvo: * = molemmat puolet. Mitattu tulos ja 9-vuotiaan pojan normi (Strömland ym. 1999) millimetreinä: luomirako 28,3 (27,0), sisäkulmat 30,2 (30,1), ulkokulmat 85,6 (84,2), suu 41,8 (43,1), nenä silmistä päähän 33,2 (36,8).
# Silmät ovat tarkoituksella hiukan normia suuremmat ja nenä pienempi: maalatussa kuvassa lapsi luetaan silmistä. Kulmat ovat 4-5 mm ylempänä kuin alkuperäisessä kasvossa, joka näytti äreältä jo levossa
NUORI = .28                                                                               # pään muoto kohti pienen lapsen muotoa (caucasian-male-baby), sama pään koko
LEPO = {"eyebrows-trans-up": .6, "brow_*-inner-up": 1.0, "brow_*-up": .8, "brow_*-extern-up": .15, "eyebrows-trans-backward": .6, "*-eye-scale-incr": .60, "*-eye-height1-incr": .48, "*-eye-height2-incr": .22, "*-eye-trans-out": .13, "*-eye-push1-out": .28, "mouth-scale-horiz-incr": .20, "mouth-angles-up": .38, "mouth-upperlip-volume-decr": .8,
        "mouth-lowerlip-volume-decr": .3, "nose-curve-concave": .35, "nose-greek-decr": .3, "nose-point-up": .55, "nose-point-width-decr": .4, "nose-volume-decr": .4, "*-cheek-volume-incr": .10, "head-age-decr": .3, "chin-jaw-drop-decr": .3, "chin-width-decr": .3}


# ---------- lepokasvo ----------
def _kohde(n):
    d = np.zeros((19158, 3)); p = KOHTEET / f"{n}.target"
    for r in open(p if p.exists() else K.KEHO / f"{n}.target"):
        if r[0] != "#" and r.strip(): a = r.split(); d[int(a[0])] = [float(q) * .1 for q in a[1:4]]
    return d


def tee_lepo(nuori=NUORI, lepo=LEPO, ulos=PM.KASVOT):
    """Korjaus = nuoremman pään muotoero (koko ja paikka poistettu) + mitatut muodot. Kaula ja paidan kaulus pysyvät paikallaan."""
    v = K.lue_keho.pohja("poika8")["v"].astype(float); b = KR.pohja(); L, B = b + _kohde("caucasian-male-child"), b + _kohde("caucasian-male-baby"); m = np.flatnonzero(v[:K.VARTALO_N, 1] > 1.17)
    ca, cb = L[m].mean(0), B[m].mean(0); s = ((L[m] - ca) * (B[m] - cb)).sum() / ((B[m] - cb) ** 2).sum(); D = nuori * ((B - cb) * s + ca - L)
    for n, p in lepo.items():
        for f in ([n.replace("*", q) for q in "lr"] if "*" in n else [n]): D += p * _kohde(f)
    u = np.clip((v[:, 1] + .9 * (v[:, 2] - .05) - 1.185) / .055, 0, 1) * (v[:, 1] > 1.10) * (np.abs(v[:, 0]) < .13); D *= (u * u * (3 - 2 * u))[:, None]; i = np.flatnonzero(np.abs(D).max(1) > 1e-6)
    if ulos: np.savez_compressed(ulos, i=i.astype(np.int32), d=D[i].astype(np.float32))
    return v + D


# ---------- muodot: ICT-FaceKitin skannatut ilmeet pojan verkkoon ----------
SISAHUULI = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 95, 88, 178, 87, 14, 317, 402, 318, 324, 76, 184, 74, 73, 72, 11, 302, 303, 304, 408, 306, 62, 183, 42, 41, 38, 12, 268, 271, 272, 407, 292, 77, 90, 180, 85, 16, 315, 404, 320, 307, 96, 89, 179, 86, 15, 316, 403, 319, 325]
ULKOHUULI = [61, 291, 40, 270, 37, 267, 0, 17, 84, 314, 181, 405, 91, 321, 39, 269, 185, 409, 146, 375]


def ict_muodot(ulos=ICT):
    """Faceunits 01 on käsin muotoiltu, ja sen hymy liikutti vain suuta: posket, sieraimet ja alaluomet jäivät paikalleen ja hymystä tuli virne. ICT-FaceKitin (USC ICT, MIT) samat ARKit-muodot on tehty oikeiden ihmisten skannauksista, ja tallenteiden arvot on ratkaistu juuri niillä.
    Vastaavuus 468 MediaPipe-pisteen kautta, liike paikallisella mittakaavalla. Huulten oma muoto (suu ei repeä) Faceunitsista, sovitettuna ICT-kasvoon Laplacen yhtälöllä. Räpäys, katse ja kieli jäävät Faceunitsin muodoiksi, koska niiden kosketukset on mitattu."""
    import scipy.sparse as sp
    from scipy.interpolate import RBFInterpolator
    from scipy.sparse.linalg import factorized
    from scipy.spatial import cKDTree
    sys.path.insert(0, str(HAKU / "koodi")); import ratkaise as RA
    r = KR.Rigi(); V0, B = RA.pohja(); z, q = np.load(VASTAAVUUS), np.load(HAKU / "ict.npz"); Tz, Bz = z["tri"][:468], z["bar"][:468]; IV, IF, IM, ID, In = q["V"].astype(float), q["F"], q["M"], q["D"].astype(float), [str(x) for x in q["n"]]; n = K.VARTALO_N; ix = r.ix; D = r.d["D"].astype(float); U = D.copy()
    v = r.v + r.siirto({}); P = np.einsum("ij,ijk->ik", Bz, v[Tz]); ok = np.ones(468, bool); ok[RA.REUNA] = False; ok[[152, 10]] = True; w = np.ones(468)
    for _ in range(10): s0, R0, t0 = RA.sovita(V0, P, w * ok + 1e-9); e = np.linalg.norm(s0 * V0 @ R0.T + t0 - P, axis=1) * 1000; w = 1 / (1 + (e / 5) ** 2)
    ok[SISAHUULI] = False; ok &= e < 11; ii = np.flatnonzero(ok); f = RBFInterpolator(P[ok] * 100, V0[ok], kernel="thin_plate_spline", smoothing=1.0)
    y = np.arange(n); y = y[(v[y, 1] > P[152, 1] - .035) & (v[y, 2] > P[:, 2].min() - .02) & (np.abs(v[y, 0]) < .085)]; m = len(y); X = f(v[y] * 100)
    ww = np.exp(-((v[y][:, None] - P[ii][None]) ** 2).sum(-1) / .028 ** 2) + 1e-7; ww /= ww.sum(1, keepdims=True); A_, B_ = V0[ii][None] - (ww @ V0[ii])[:, None], P[ii][None] - (ww @ P[ii])[:, None]; G, H = np.einsum("nk,nki,nkj->nij", ww, A_, A_), np.einsum("nk,nki,nkj->nij", ww, B_, A_); la = .25 * np.trace(G, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
    M3 = np.linalg.solve(np.transpose(G + la, (0, 2, 1)), np.transpose(H + s0 * la @ R0[None], (0, 2, 1))).transpose(0, 2, 1)                                     # paikallinen venymä ICT -> poika
    kas = np.unique(IF[IM == 0]); jo = np.linalg.norm(ID[In.index("jawOpen")], axis=1); suu, sk = (v[466] + v[557]) / 2, v[7435, 0] / .02514; J_ = D[ix["jawOpen"]]; al = np.clip((-J_[:, 1] - np.interp(np.abs(v[:, 0]) / sk, [0, .008, .014, .020], [.0150, .0145, .0125, .0117])) / .002 + .5, 0, 1)[y]; huulet = np.linalg.norm((v[y] - suu) * [.8, 1, .6], axis=1) < .022 * sk
    def lahin(k_): d_, j = cKDTree(IV[k_]).query(X, 12); g = np.exp(-(d_ ** 2 - d_[:, :1] ** 2) / (2 * .12 ** 2)) + 1e-9; return k_[j], g / g.sum(1, keepdims=True), d_[:, 0]
    (j0, w0, d0), (ja, wa, _), (jy, wy, _) = lahin(kas), lahin(kas[jo[kas] > 1.0]), lahin(kas[jo[kas] < .5]); S_ = lambda x: x * x * (3 - 2 * x); g = S_(np.clip((v[y, 1] - (P[152, 1] - .030)) / .02, 0, 1) * np.clip((.080 - np.abs(v[y, 0])) / .012, 0, 1) * np.clip((v[y, 2] - (P[:, 2].min() - .015)) / .02, 0, 1) * np.clip(1 - (d0 - .6) / .8, 0, 1))
    N, _ = KR.naapurit(); u = -np.ones(n, int); u[y] = np.arange(m); L = sp.lil_matrix((m, m))
    for a, i in enumerate(y): nb = [u[k] for k in N[i] if u[k] >= 0]; L[a, a] = 1; L[a, nb] = -1 / max(1, len(nb))
    L = L.tocsr(); mk = (v[y] - suu) / sk; el = np.hypot(mk[:, 0] / .031, (mk[:, 1] + .001) / .0165); etu = (el > 1.15) & (v[y, 2] > suu[2] - .045); luota = np.clip((el - .85) / .35, 0, 1) * etu * np.clip(1 - (d0 - .35) / .5, 0, 1); Q = sp.csr_matrix((Bz[ULKOHUULI].ravel(), (np.repeat(np.arange(len(ULKOHUULI)), 3), u[Tz[ULKOHUULI]].ravel())), (len(ULKOHUULI), m)); vapaa = 1e-7 + 1e-6 * ~etu
    ratkaise = factorized((L.T @ L + sp.diags(3.0 * luota + vapaa) + .6 * Q.T @ Q).tocsc()); JL = M3[[u[Tz[l, np.argmax(Bz[l])]] for l in ULKOHUULI]]; kar = np.argmin(np.linalg.norm(v[:n] - P[152], axis=1))
    for a in ix:
        if a.startswith(("eyeBlink", "eyeLook", "tongue")): continue
        E = sum(ID[i] for i, k in enumerate(In) if k.replace("_L", "Left").replace("_R", "Right") == a or (a in ("browInnerUp", "cheekPuff") and k.startswith(a))); lep = lambda j, w_: np.einsum("nk,nki->ni", w_, E[j]); e0 = np.where(huulet[:, None], lep(ja, wa) * al[:, None] + lep(jy, wy) * (1 - al[:, None]), lep(j0, w0)); d = np.einsum("nij,nj->ni", M3, e0) * g[:, None]; F0 = D[ix[a], y]
        b = L.T @ (L @ F0) + 3.0 * luota[:, None] * d + vapaa[:, None] * F0 + .6 * (Q.T @ np.einsum("nij,nj->ni", JL, B[RA.NIMET.index(a)][ULKOHUULI])); U[ix[a], :n] = 0; U[ix[a], y] = np.stack([ratkaise(b[:, k]) for k in range(3)], 1)
        if a.startswith("jaw"): U[ix[a], n:] = D[ix[a], n:] * np.linalg.norm(U[ix[a], kar]) / np.linalg.norm(D[ix[a], kar])                    # hampaat ja kieli leuan mukana
    np.savez_compressed(ulos, D=U.astype(np.float32), v=r.v); print("ICT-muodot: suupieli hymyssä mm", (Q @ U[ix["mouthSmileLeft"], y])[1].round(4) * 1000, "leuan kärki auki mm", U[ix["jawOpen"], kar].round(4) * 1000); return U


# ---------- liike tallenteesta ----------
VANHAT = dict(haikeus_poika="tyyni", haikeus_hidas="tyyni_poika", hymy_pieni="innostus_hymyssa_suin", hymy_hidas="toivo_hymy_syntyy", hymy_ujo="innostus_hymyssa_suin", katse_alas="kuuntelee", suru="tyyni_poika", viha="tyyni_poika")      # otoslistojen vanhat nimet: lähin uusi tallenne
KATSE_YLI = (24.0, 14.0, 20.0)                                                            # katseen rajat asteina: sivulle, ylös, alas (tätä kauemmas ihminen kääntää jo päänsä)
_d = {}


SUU = ["mouthSmileLeft", "mouthSmileRight", "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthUpperUpLeft", "mouthUpperUpRight", "mouthLowerDownLeft", "mouthLowerDownRight", "jawOpen", "cheekSquintLeft", "cheekSquintRight", "mouthFrownLeft", "mouthFrownRight"]      # näiden voima sovitetaan mitattuun pisteliikkeeseen
SUUPISTEET = (61, 291, 40, 270, 37, 267, 0, 17, 84, 314, 181, 405, 91, 321, 152, 148, 377, 205, 425, 50, 280)      # suun ulkoreuna, leuan kärki, posket
LEVEYS = 15.3                                                                             # MediaPipen mallikasvon leveys (cm, pisteet 234-454): liike siirtyy kasvon leveyden osuutena


HAMMAS = .0062                                                                            # etuhampaat eteen (m): sovitettu pää jätti ne 8 mm huulten taakse (aikuisen verkossa 2,5), ja nauravan suun etuosa näkyi mustana aukkona

ALAHAMMAS, YLAHAMMAS, KIELI = .0120, .0022, .0050                                                                         # alahampaat alemmas (m): lapsen hymyssä näkyvät ylähampaat; alarivin kärjet pilkottivat huulen takaa irrallisina valkoisina pisteinä


def rigi():
    """KR.Rigi ICT-muodoilla. Hammaskaaren etuosa on heti huulten takana; takahampaat pysyvät paikallaan."""
    r = KR.Rigi(); q = np.load(ICT); assert np.abs(q["v"] - r.v).max() < 1e-6, "arkit52_ict.npz on laskettu toiselle päälle: aja kasvot.py lepo uudestaan"
    r.d["D"] = q["D"]; r.akt = np.flatnonzero(np.abs(r.d["D"]).max((0, 2)) > 0); r.Da = r.d["D"][:, r.akt].astype(float)
    z = r.v[r.d["hampaat"], 2]; ala = np.abs(r.d["D"][r.ix["jawOpen"]][r.d["hampaat"]]).max(1) > 1e-4; u = np.clip((z - z.min()) / np.ptp(z), 0, 1); r.d["hampaatD"] = r.d["hampaatD"] + np.stack([0 * u, np.where(ala, -ALAHAMMAS, YLAHAMMAS), HAMMAS * np.where(ala, .4, 1.0) * u ** 1.5], 1)
    ki = np.arange(13380, 13606); u = (r.v[ki, 2] - r.v[ki, 2].min()) / np.ptp(r.v[ki, 2]); r.d["hampaat"], r.d["hampaatD"] = np.r_[r.d["hampaat"], ki], np.concatenate([r.d["hampaatD"], np.stack([.18 * r.v[ki, 0], -.0038 * u, KIELI * u], 1)]); return r      # kieli lepää alahuulen takana: ilman sitä avoin suu oli musta aukko


def _suukanta():
    """Muotojen vaikutus pojan kasvolla samoissa pisteissä ja huulten raossa, osuutena kasvon leveydestä."""
    if "kanta" not in _d:
        r = rigi(); z = np.load(VASTAAVUUS); T, B = z["tri"], z["bar"]; P = lambda X: np.einsum("ij,ijk->ik", B, X[T]); v = r.v + r.siirto({}); p = P(v); lev = np.linalg.norm(p[234] - p[454]); q = r.d; m = len(q["suuY"]) // 2
        def rivi(n): D = q["D"][r.ix[n]].astype(float); s = q["suuS"] @ D[q["suuK"]]; ra = (s[q["suuY"][m - 5:m + 5, 0], 1] - s[q["suuA"][m - 5:m + 5, 0], 1]).mean(); return np.r_[P(D)[list(SUUPISTEET), :2].ravel(), ra] / lev
        _d["kanta"] = np.stack([rivi(n) for n in SUU], 1)
    return _d["kanta"]


TASO_ARVOISTA = {"vara_pidattelee_poika", "innostus_hymyssa_suin"}                                                  # hymyilee koko pätkän: pisteiden lepotaso on otettu hymystä, joten hymyn taso tulee arvoista ja vain muutos pisteistä


def _luota(yaw, t, raja=28):
    """Kuinka paljon pisteisiin luotetaan (0-1): sivulta kuvatun kasvon kauempi puoli on MediaPipen arvaus, ja silloin käytetään verkon omia arvoja."""
    u = np.clip((raja + 6 - np.abs(yaw)) / 14, 0, 1); n = 2 * int(round(.10 / float(np.median(np.diff(t))))) + 1; return np.convolve(np.pad(u, n // 2, mode="edge"), np.ones(n) / n, "valid")


def _lahempi(W, yaw, t):
    """Kun pää on sivulla, kauempi puoli ei näy kuvassa ja sen arvot ovat arvauksia (toinen kulma nousi 0,7 ja kasvo näytti epäluuloiselta): silloin molemmat puolet saavat näkyvän puolen arvon. Katse ja räpäys jäävät."""
    u = 1 - _luota(yaw, t); W = W.copy()
    for a, n in enumerate(KR.NIMET):
        if n.endswith("Left") and n not in ("mouthLeft", "jawLeft") and not n.startswith(("eyeLook", "eyeBlink")): b = KR.NIMET.index(n[:-4] + "Right"); lah = np.where(yaw > 0, W[:, b], W[:, a]); W[:, a], W[:, b] = W[:, a] * (1 - u) + lah * u, W[:, b] * (1 - u) + lah * u
    return W


def _nollataso(ero, lepo, t):
    """Pisteiden nollataso levossa: yksi mediaani joka lepojaksosta, jaksojen välissä suoraan. Kun hän hymyn jälkeen palaa, suu palaa lepoon asti, vaikka mitattu kasvo olisi vähän eri asennossa kuin alussa."""
    dt = float(np.median(np.diff(t))); r = np.flatnonzero(np.diff(np.r_[0, lepo.astype(int), 0])); J_ = [(a, b) for a, b in zip(r[::2], r[1::2]) if (b - a) * dt > .4]
    if not J_: return np.median(ero[lepo], 0) if lepo.sum() > 8 else 0.0
    m = np.stack([np.median(ero[a:b], 0) for a, b in J_]); xs = np.concatenate([[t[a] + .2, t[b - 1] - .2] for a, b in J_]); return np.stack([np.interp(t, xs, np.repeat(m[:, j], 2)) for j in range(m.shape[1])], 1)


def sovita_suu(W, liike, t, yaw, taso=False):
    """MediaPipen omat arvot liioittelevat suupielten nousua ja melkein unohtavat huulten raon (nauru jäi irvistykseksi). Suun muotojen voimat ratkaistaan ruutu ruudulta niin, että pojan suupielet, huulet, leuka ja posket liikkuvat kasvon leveyteen nähden yhtä paljon kuin mitatut pisteet; arvot pysyvät lähtöoletuksena. Jos suu on pätkässä levossa, pisteiden nollataso otetaan siitä hetkestä (lepokasvo on joskus eri videosta)."""
    A = _suukanta(); Y = np.concatenate([liike[:, list(SUUPISTEET), :2].reshape(len(W), -1), (liike[:, 13, 1] - liike[:, 14, 1])[:, None]], 1) / LEVEYS; dt = float(np.median(np.diff(t))); k = np.exp(-.5 * (np.arange(-6, 7) * dt / .045) ** 2); k /= k.sum(); Y = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 6, mode="edge"), k, "valid"), 0, Y)
    pa = np.ones(A.shape[0]); pa[2 * 15:] = .5; pa[-1] = 3.0; la = np.array([.12 if n.startswith("mouthLowerDown") else .05 if n.startswith("mouthFrown") else .025 for n in SUU]); ix = [KR.NIMET.index(n) for n in SUU]; w0 = W[:, ix]; lepo = (w0.max(1) < .06) & (np.abs(yaw) < 25); Y = Y - (np.median(Y - w0 @ A.T, 0) if taso else _nollataso(Y - w0 @ A.T, lepo, t)); AA = (A * pa[:, None] ** 2).T @ A + np.diag(la ** 2); b = (Y * pa ** 2) @ A + la ** 2 * w0; x = w0.copy()
    for _ in range(200):
        for j in range(len(SUU)): x[:, j] = np.clip(x[:, j] + (b[:, j] - x @ AA[:, j]) / AA[j, j], 0, 1)
    auki = np.clip((Y[:, -1] * 1000 - 12) / 12, 0, 1)[:, None]; av = np.array([n.startswith(("jawOpen", "mouthLowerDown", "mouthUpperUp")) for n in SUU]); x = np.where(av, w0 + (x - w0) * auki, x)      # suu aukeaa vain, kun mitattujen huulten välissä on rako (pään nyökkäys näytti leuan liikkeeltä)
    W = W.copy(); W[:, ix] = w0 + (x - w0) * _luota(yaw, t)[:, None]; return W


KULMA_JA_LUOMI = ["browInnerUp", "browDownLeft", "browDownRight", "browOuterUpLeft", "browOuterUpRight", "eyeSquintLeft", "eyeSquintRight", "eyeWideLeft", "eyeWideRight"]
_NURKKA = {"Left": (362, 263), "Right": (33, 133)}                                        # hänen vasen ja oikea silmänsä (MediaPipe-pisteet)
_KULMA = {"Left": (285, 336, 296, 334, 282, 300, 276, 293), "Right": (55, 107, 66, 105, 52, 70, 46, 63)}; _YLA = {"Left": (386, 385, 387), "Right": (159, 158, 160)}; _ALA = {"Left": (374, 380, 373), "Right": (145, 153, 144)}


def _silmapiirteet(L):
    """Kulmat ja luomet oman silmän nurkkiin nähden (…, 22): pään nyökkäys tai kallistus ei näytä kulmien liikkeeltä."""
    o = []
    for p in _NURKKA: y = L[..., 1]; c = y[..., list(_NURKKA[p])].mean(-1, keepdims=True); o += [y[..., list(_KULMA[p])] - c, y[..., list(_YLA[p])] - c, (y[..., list(_ALA[p])].mean(-1, keepdims=True) - c)]
    return np.concatenate(o, -1)


def _silmakanta():
    if "silmakanta" not in _d:
        r = rigi(); z = np.load(VASTAAVUUS); T, B = z["tri"], z["bar"]; P = lambda X: np.einsum("ij,ijk->ik", B, X[T]); p = P(r.v + r.siirto({})); lev = np.linalg.norm(p[234] - p[454]); _d["silmakanta"] = np.stack([_silmapiirteet(P(r.d["D"][r.ix[n]].astype(float))) / lev for n in KULMA_JA_LUOMI], 1)
    return _d["silmakanta"]


def sovita_silmat(W, liike, t, yaw):
    """Kulmat ja luomet samoin mitatuista pisteistä: MediaPipen omat kulma-arvot ovat lapsella lähes nolla, vaikka kulma nousee kuvassa 2-4 mm, ja siksi pojan kulmat eivät liikkuneet. Taso tulee arvoista (jokaisen ihmisen kulmilla on oma paikkansa), muutos pisteistä. Räpäyksen ja yli 28 asteen käännöksen aikana pisteisiin ei luoteta."""
    A = _silmakanta(); ix = [KR.NIMET.index(n) for n in KULMA_JA_LUOMI]; w0 = W[:, ix]; Y = _silmapiirteet(liike) / LEVEYS; dt = float(np.median(np.diff(t))); k = np.exp(-.5 * (np.arange(-6, 7) * dt / .05) ** 2); k /= k.sum(); Y = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 6, mode="edge"), k, "valid"), 0, Y)
    bl = W[:, [KR.NIMET.index("eyeBlinkLeft"), KR.NIMET.index("eyeBlinkRight")]].mean(1); luota = _luota(yaw, t) * np.clip((.35 - bl) / .25, 0, 1); luota = np.convolve(np.pad(luota, 3, mode="edge"), np.ones(7) / 7, "valid"); ok = luota > .5
    if ok.sum() < 6: return W
    ero = Y - w0 @ A.T; Y = Y - np.median(ero[ok], 0); la = np.array([.030] + [.040] * 4 + [.030] * 2 + [.030] * 2); G = A.T @ A + np.diag(la ** 2); b = Y @ A + la ** 2 * w0; x = w0.copy()
    for _ in range(200):
        for j in range(len(ix)): x[:, j] = np.clip(x[:, j] + (b[:, j] - x @ G[:, j]) / G[j, j], 0, .9)
    W = W.copy(); W[:, ix] = w0 + (x - w0) * luota[:, None]; return W


# Surulliset lapset (28.12.2026, Niko: ilme oli karmiva). Pojan lepokasvo on tehty hymyyn: silmät ovat normia isommat ja suupielet ylhäällä (LEPO: mouth-angles-up), joten samat arvot näyttivät tuijotukselta ja pieneltä hymyltä. Näissä pätkissä lepotaso on tavallisen lapsen:
# yläluomi peittää iiriksen yläreunan 1-2 mm, alaluomi koskettaa iiriksen alareunaa, huulten linja on suora ja kulmakarvan kaari loivempi (korkea kaari näytti hämmästykseltä). Mitattu pojan rigistä (kasvot.py luomet), ei muutu ajassa; kaikki liike on tallenteesta
SURULLISET = {"pettyy_laskee_katseen", "odotus_paa_painuu", "haikea_nojaa", "huoli_katsoo"}
SURU_LEPO = {"eyeBlink": .24, "eyeSquint": .22, "mouthFrown": .50, "browOuterUp": -.45, "browDown": .10}


def _surun_lepo(W):
    for n, a in SURU_LEPO.items():
        for p in ("Left", "Right"): i = KR.NIMET.index(n + p); W[:, i] = a + (1 - a) * W[:, i]
    return W


def tallenne(nimi):
    """Pätkä: ajat, 52 arvoa rigin järjestyksessä, pään kulmat ja katse asteina (kääntö ja sivu + = hänen vasempaansa, nyökkäys ja pysty + = ylös, kallistus + = päälaki hänen oikealleen), ihmisen oma perusasento vähennettynä. Etuliite ~ = peilikuva."""
    if nimi not in _d:
        n = nimi.lstrip("~"); q = np.load(LIIKE / f"{VANHAT.get(n, n)}.npz", allow_pickle=True); N = [str(x) for x in q["nimet"]]; W = np.zeros((len(q["aika"]), len(KR.NIMET))); W[:, [KR.NIMET.index(x) for x in N if x in KR.NIMET]] = q["arvot"][:, [i for i, x in enumerate(N) if x in KR.NIMET]]; kul, kat = q["paa_kulmat"] - q["paa_perus"], q["katse"] - q["katse_perus"]; W = _lahempi(W, kul[:, 0], q["aika"]); W = sovita_suu(W, q["pisteliike"].astype(float), q["aika"], kul[:, 0], n in TASO_ARVOISTA); W = sovita_silmat(W, q["pisteliike"].astype(float), q["aika"], kul[:, 0])
        if n in SURULLISET: W = _surun_lepo(W)
        if nimi[0] == "~": W = W[:, [KR.NIMET.index(x.replace("Left", "#").replace("Right", "Left").replace("#", "Right")) for x in KR.NIMET]]; kul, kat = kul * [-1, 1, -1], kat * [-1, 1]
        _d[nimi] = q["aika"].astype(float), W, kul.astype(float), kat.astype(float)
    return _d[nimi]


def tila(t, jaksot):
    """(52 arvoa, pään kulmat, katse) hetkellä t. jaksot = [(musiikin hetki, pätkä, tallenteen hetki[, vauhti])]. Pätkän sisällä ihmisen oma vauhti; pätkästä toiseen pehmeä vaihto 0,6 s."""
    def pat(j):
        T, W, kul, kat = tallenne(j[1]); f = j[2] + (t - j[0]) * (j[3] if len(j) > 3 else 1.0)
        if f > T[-1]: x = (f - T[-1]) % 2.4; f = T[-1] - (x if x < 1.2 else 2.4 - x)               # loppuun ehtinyt pätkä elää viimeisen 1,2 sekunnin sisällä edestakaisin
        i = np.clip(np.interp(f, T, np.arange(len(T))), 0, len(T) - 1.001); a, u = int(i), i % 1; return np.concatenate([X[a] * (1 - u) + X[a + 1] * u for X in (W, kul, kat)])
    k = max([i for i, j in enumerate(jaksot) if t >= j[0] - 1e-6] or [0]); x = pat(jaksot[k])
    if k and t - jaksot[k][0] < .6: u = (t - jaksot[k][0]) / .6; u = u * u * (3 - 2 * u); x = pat(jaksot[k - 1]) * (1 - u) + x * u
    return x[:-5], x[-5:-2], x[-2:]


def painot(rigi, W, kat):
    """Tallenteen arvot rigin painoiksi: katse asteina silmämunaan ja luomiin."""
    s, y, a = KATSE_YLI; return rigi.katseeksi(np.clip(W, -.6, 1), (s * np.tanh(kat[0] / s), a * np.tanh(-kat[1] / a) if kat[1] < 0 else -y * np.tanh(kat[1] / y)))


def paan_kierto(kul):
    """Pään kulmat (n, 3) asteina kiertomatriiseiksi pään omissa akseleissa (x hänen vasempaansa, y ylös, z eteen)."""
    a, b, c = np.radians(np.atleast_2d(kul) * [1, -1, 1]).T; o, i = np.zeros_like(a), np.ones_like(a); m = lambda *r: np.stack([np.stack(q, -1) for q in r], -2)
    return m((np.cos(a), o, np.sin(a)), (o, i, o), (-np.sin(a), o, np.cos(a))) @ m((i, o, o), (o, np.cos(b), -np.sin(b)), (o, np.sin(b), np.cos(b))) @ m((np.cos(c), -np.sin(c), o), (np.sin(c), np.cos(c), o), (o, o, i))


def _suunta(H, ajat):
    """Mihin pää osoittaa vartalon tallenteessa (katseen kohde), ilman sen omaa huojuntaa: pään liike tulee kasvojen tallenteesta, muuten kaksi ihmistä heiluttaa samaa päätä (kallistus poikkesi lähteestä 14 astetta)."""
    dt = float(np.median(np.diff(ajat))) if len(ajat) > 1 else 1 / 24; n = max(1, int(round(.35 / dt))); k = np.exp(-.5 * (np.arange(-3 * n, 3 * n + 1) / n) ** 2); k /= k.sum(); f = np.stack([np.convolve(np.pad(H[:, i, 2], 3 * n, mode="edge"), k, "valid") for i in range(3)], 1); f /= np.linalg.norm(f, axis=1, keepdims=True); y = np.tile([0, 1.0, 0], (len(f), 1)); x = np.cross(y, f); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(f, x)
    a = np.arctan2((H[:, :, 1] * x).sum(1), (H[:, :, 1] * y).sum(1)).mean() * .5; return np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), f], -1)


# ---------- rajapinta kuvaus.py:lle (samat nimet kuin ilmeet.py) ----------
def kasvoille(h, e, ajat, jaksot):
    """Pään liike esitykseen e. Palauttaa A = {ARKit-nimi tai katse_x/katse_y: (n,)} ja mitan piirrosten valintaan."""
    import poika8; poika8.lahikuva(h)                                                      # tukka ja kaulus lähikuvaan
    X = [tila(t, jaksot) for t in ajat]; W, kul, kat = (np.array([x[i] for x in X]) for i in range(3)); H0 = e.G["head"].copy(); H1 = _suunta(H0, ajat)
    e.kaanna({"neck02": .3, "neck03": .5, "head": 1.0}, H1 @ paan_kierto(kul) @ np.transpose(H0, (0, 2, 1)))
    A = {n: W[:, i] for i, n in enumerate(KR.NIMET)}; A.update(katse_x=kat[:, 0], katse_y=kat[:, 1]); paino = np.where([n.startswith("eyeBlink") for n in KR.NIMET], .5, .3); return A, np.concatenate([W * paino, np.radians(kul) * .8, np.radians(kat) * .5], 1)


class Kasvot(KR.Kasvot):
    OSAT = dict(KR.Kasvot.OSAT, kulmat="eyebrows/eyebrow001")

    def __init__(self, h): super().__init__(h); self.r = rigi()

    def karjet(self, w):
        """Osien kärjet (Blenderin akselit) yhdellä painorivillä."""
        import hahmo as H
        d = self.r.siirto(w); ka = self.r.katse(w); ulos = []
        for n, kb, co, si in self.osat:
            e = d[self.h.kay] if n == "keho" else (d[si[0]] * si[1][..., None]).sum(1)
            if n == "silmat":
                X = co @ H.C
                for i, p in enumerate(KR.SILMA): m = X[:, 0] > 0 if i == 0 else X[:, 0] <= 0; c = self.r.d["munakes"][i]; e[m] = (X[m] - c) @ KR._kierto(*ka[p]).T + c - X[m]
            ulos.append((co + e @ H.C.T).astype(np.float32))
        return ulos


def avaimet(h, ruudut, A):
    """Ilme muotoavaimiksi: jokaiselle eri piirrokselle oma avain (kosketukset laskettu), joka on päällä vain omissa ruuduissaan. Pidetty piirros ei elä ruutujen välissä."""
    import bpy
    k = getattr(h, "_arkit", None) or Kasvot(h); h._arkit = k; W = np.stack([A[n] for n in KR.NIMET], 1); kat = np.stack([A["katse_x"], A["katse_y"]], 1); X = np.concatenate([W, kat], 1).round(5); _, eka, oma = np.unique(X, axis=0, return_index=True, return_inverse=True); oma = np.asarray(oma).ravel(); ruudut = np.asarray(ruudut); vaihto = np.r_[0, np.flatnonzero(np.diff(oma)) + 1]
    M = [k.karjet(painot(k.r, W[i], kat[i])) for i in eka]
    for o, (ob, (n, kb0, _, _)) in enumerate(zip(h.kasvot, k.osat)):
        sk = ob.data.shape_keys; [ob.shape_key_remove(b) for b in list(sk.key_blocks)[1:] if b.name.startswith("piirros")]
        for b in sk.key_blocks[1:]: b.value = 0.0
        ac = bpy.data.actions.new(ob.name + "_ilme"); sk.animation_data_create()
        for j in range(len(eka)):
            b = ob.shape_key_add(name=f"piirros{j:03d}", from_mix=False); b.data.foreach_set("co", M[j][o].ravel()); f = ac.fcurves.new(f'key_blocks["{b.name}"].value')
            for i in vaihto: p = f.keyframe_points.insert(float(ruudut[i]), float(oma[i] == j)); p.interpolation = "CONSTANT"
        sk.animation_data.action = ac
        if hasattr(ac, "slots") and len(ac.slots): sk.animation_data.action_slot = ac.slots[0]


def viivat(h, o, koko):
    """Kasvojen tarkat kohdat maalarille kuvan pisteinä: rivit (laji, x, y, mm pisteinä, paino; silmissä ja suussa paino 0 = jää kasvon taakse piiloon). Lajit 0 ja 1 = silmäaukot (luomien reunat renkaana), 2 = huulten väli (ylä- ja alahuulen sisäreuna renkaana), 3 ja 4 = silmien valopisteet. Maalari (maalaa_kuva.py) pitää niissä renderin terävyyden.
    Valopiste lasketaan niin kuin se syntyy: auringon (tai sen puuttuessa kirkkaan taivaan) heijastus sarveiskalvon pallosta kameraan, joten se pysyy paikallaan, kun silmä kääntyy, ja katoaa luomen alle."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wc
    r = h._arkit.r.d; ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); mw = ev.matrix_world; ix = {int(a): i for i, a in enumerate(h.kay)}
    def P(i): q = wc(o.s, o.s.camera, mw @ me.vertices[ix[int(i)]].co); return np.array([q.x * koko[0], (1 - q.y) * koko[1]])
    def reuna(S, me_): X = [[P(i) for i in q] for q in S]; return np.array([min(q, key=lambda x: me_ * x[1]) for q in X])
    y, a = P(r["ylaLeft"][0]), P(r["ylaRight"][0]); mm = max(.5, np.hypot(*(y - a)) / (1000 * np.linalg.norm(h.v[r["ylaLeft"][0]] - h.v[r["ylaRight"][0]]))); R = []
    mm = max(mm, koko[0] * o.s.camera.data.lens / 36 / (1000 * np.linalg.norm(np.array(o.s.camera.matrix_world.translation) - np.array(mw @ me.vertices[ix[int(r["ylaLeft"][0])]].co))))
    for k, p in enumerate(("Left", "Right")): R += [[k, *q, mm] for q in np.concatenate([reuna(r[f"ylaS{p}"], -1), reuna(r[f"alaS{p}"], 1)[::-1]])]
    si = next(q for q in h.kasvot if q.name.endswith("silmat")); lepo = np.empty(len(si.data.vertices) * 3, np.float32); si.data.shape_keys.key_blocks[0].data.foreach_get("co", lepo); lepo = lepo.reshape(-1, 3) @ __import__("hahmo").C; e2 = si.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e2.to_mesh(); w2 = np.array(e2.matrix_world); kam = np.array(o.s.camera.matrix_world.translation)
    au = [q for q in bpy.data.objects if q.type == "LIGHT" and q.data.type == "SUN" and not q.hide_render]; au = np.array(au[0].matrix_world)[:3, 2] if au else None
    for k in (0, 1):
        i = np.flatnonzero(lepo[:, 0] > 0 if k == 0 else lepo[:, 0] <= 0); X0 = lepo[i] - r["munakes"][k]; X1 = np.array([m2.vertices[int(q)].co for q in i]) @ w2[:3, :3].T + w2[:3, 3]; ka_ = X1.mean(0); U_, S_, Vt = np.linalg.svd((X1 - ka_).T @ (X0 - X0.mean(0))); Rk = U_ @ np.diag([1, 1, np.linalg.det(U_ @ Vt)]) @ Vt; kes = ka_ - Rk @ X0.mean(0); f = Rk[:, 2]; sa = float(r["muna"][1][0]); V = kam - kes; V /= np.linalg.norm(V); tai = np.array([*V[:2], 0]) * .55 + [0, 0, .83]
        for L, pa in ((au, 1.0), (tai, .75)):
            if L is None: continue
            nn = L / np.linalg.norm(L) + V; nn /= np.linalg.norm(nn)
            if nn @ f > .60: q = wc(o.s, o.s.camera, __import__("mathutils").Vector(kes + f * .47 * sa + nn * .60 * sa)); R.append([3 + k, q.x * koko[0], (1 - q.y) * koko[1], mm, pa]); break
    e2.to_mesh_clear(); su = r["suuK"]; co = np.array([P(i) for i in su]); S = r["suuS"] @ co; R += [[2, *q, mm] for q in np.concatenate([S[r["suuY"][:, 0]], S[r["suuA"][::-1, 0]]])]; NA = {}
    for k, ii in ((0, np.unique(r["ylaSLeft"])), (1, np.unique(r["ylaSRight"])), (2, su[np.argsort(np.abs(r["suuS"]).sum(0))[-24:]])):      # näkyvyys: säde kamerasta pisteeseen; osuuko mikään ensin
        o_, n_ = o.s.camera.matrix_world.translation, 0
        for i in ii: w_ = mw @ me.vertices[ix[int(i)]].co; d_ = w_ - o_; L_ = d_.length; osui, x_, *_ = o.s.ray_cast(bpy.context.evaluated_depsgraph_get(), o_, d_ / L_, distance=max(L_ - .006, .01)); n_ += not osui
        NA[k] = float(n_ > .25 * len(ii))
    ev.to_mesh_clear(); return np.array([([*x, NA[int(x[0])]] if x[0] < 3 else [*x, 1.0])[:5] for x in R], np.float32)


def pisteet(h):
    """MediaPipen 468 pistettä pojan valmiista verkosta kuvan hetkellä (maailman metreinä, MakeHuman-akselit): sama mitta kuin lähteessä."""
    import bpy
    z = np.load(VASTAAVUUS); ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); mw = np.array(ev.matrix_world); n = len(h.kay); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:n] @ mw[:3, :3].T + mw[:3, 3]; ev.to_mesh_clear(); V = np.full((19158, 3), np.nan); V[h.kay] = co @ __import__("hahmo").C; return np.einsum("ij,ijk->ik", z["bar"], V[z["tri"]]).astype(np.float32)


if __name__ == "__main__" and sys.argv[1:2] == ["lepo"]:
    v0 = K.lue_keho.pohja("poika8")["v"]; v = tee_lepo(); d = np.linalg.norm(v - v0, axis=1)[:K.VARTALO_N] * 1000
    for a, z in ((1.0, 1.10), (1.10, 1.14), (1.14, 1.18), (1.18, 1.22), (1.22, 1.5)): q = (v0[:K.VARTALO_N, 1] >= a) & (v0[:K.VARTALO_N, 1] < z); print(f"korkeus {a}-{z}: siirto enintään {d[q].max():.1f} mm")
    KR.rakenna(); ict_muodot()
