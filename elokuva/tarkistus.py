"""Yksi nopea tarkistus korjauserän jälkeen: muuttuiko jokin kohtaus, jonka ei pitänyt muuttua, ja missä muualla voi olla samaa vikaa, josta Niko on huomauttanut.

1) NOPEA=1 ASENNOT=1 ELOKUVA=<jakso> ./elokuva/aja.sh mittaa.py <kansio>/<jakso> 900 kaikki      -> joka otoksen liike tiedostoon
2) python elokuva/tarkistus.py <kansio> [vertailukansio]                                             -> virheet, ja jos vertailu on annettu, kaikki otokset, joiden liike muuttui
Vertailutaso: build/elokuva/liike/ihmiset24.npz (tallenteet). Mittari kelpaa vasta, kun se löytää Nikon jo löytämät virheet (KOE)."""
import glob, json, os, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

FPS = 24.0


class Liike:
    def __init__(self, P, luut, maa=None, kuvassa=None, t=None, koko=None):
        self.ix = {l: i for i, l in enumerate(luut)}; self.P = np.asarray(P, float); self.n = len(P)
        self.maa = np.zeros(self.P.shape[:2]) if maa is None else np.asarray(maa, float)
        self.ku = np.ones(self.P.shape[:2], bool) if kuvassa is None else kuvassa
        self.t = np.arange(self.n) / FPS if t is None else t

    def p(self, l): return self.P[:, self.ix[l]]
    def z(self, l): return self.P[:, self.ix[l], 2] - self.maa[:, self.ix[l]]                  # korkeus maasta
    def nakyy(self, *l): return np.any([self.ku[:, self.ix[q]] for q in l], 0)


def sileä(x, s): return gaussian_filter1d(x, s * FPS, axis=0, mode="nearest")
def vauhti(x, s=.08): return np.linalg.norm(np.gradient(sileä(x, s), axis=0), axis=-1) * FPS if len(x) > 2 else np.zeros(len(x))


def suunta(L, a="upperarm01"):
    d = L.p(f"{a}.L")[:, :2] - L.p(f"{a}.R")[:, :2]
    return np.unwrap(np.arctan2(d[:, 1], d[:, 0]))


def jaksot(m, vali=2):
    m = np.r_[False, m, False]; a, b = np.flatnonzero(m[1:] & ~m[:-1]), np.flatnonzero(~m[1:] & m[:-1]); u = []
    for i, j in zip(a, b):
        if u and i - u[-1][1] <= vali: u[-1][1] = j
        else: u.append([i, j])
    return u


def askeleet(L):
    """Heilahdukset: [(jalka, alku, loppu, siirtymä m, nilkan nousu m, polven koukku astetta)]"""
    u = []
    for p in "LR":
        x, v = L.p(f"toe2-1.{p}"), vauhti(L.p(f"toe2-1.{p}")[:, :2], .05)
        for i, j in jaksot(v > .30, 1):
            d = np.linalg.norm(x[min(j, L.n - 1), :2] - x[max(i - 1, 0), :2])
            if j - i >= 3 and d > .035:
                a, b, c = (L.p(f"{l}.{p}")[i:j] for l in ("upperleg01", "lowerleg01", "foot"))
                k = np.degrees(np.arccos(np.clip(((b - a) * (c - b)).sum(1) / (np.linalg.norm(b - a, axis=1) * np.linalg.norm(c - b, axis=1) + 1e-9), -1, 1)))
                f = L.z(f"foot.{p}"); u.append((p, i, j, d, float(f[i:j].max() - np.percentile(f, 5)), float(k.max())))
    return sorted(u, key=lambda q: q[1])


def mittaa(L):
    """{mitta: (arvo, ruutu)}: suuri on huono."""
    u, n = {}, L.n
    if n < 14: return u
    A, yaw = askeleet(L), sileä(suunta(L), .15)
    lan = sileä(L.p("root"), .15); vl = vauhti(L.p("root")[:, :2], .25)
    # 1) kääntyminen paikallaan: kuinka monella askeleella ja kuinka pieniä ne ovat
    pahin = (0, 0)
    for w in (20, 28, 40, 62):                                                                                  # lyhyt ikkuna löytää nopean askeltamisen ennen juoksuun lähtöä
        for i in range(0, max(1, n - w // 2), 2):
            j = min(n - 1, i + w); k = np.degrees(abs(yaw[j] - yaw[i])); Q = [q for q in A if i <= (q[1] + q[2]) / 2 <= j]
            if k > 50 and len(Q) >= 3 and np.linalg.norm(lan[j, :2] - lan[i, :2]) < .15 + .20 * k / 90 and np.median([q[3] for q in Q]) < .42:
                x = len(Q) / (k / 90) * min(1, 2.2 / (len(Q) / ((j - i) / FPS)) + .35)
                if x > pahin[0]: pahin = (x, i)
    u["toptottely"] = pahin
    # 2) kävely: jalka ei nouse eikä polvi koukistu = hiihto, hiippailu
    R = [q for q in A if q[3] > .25 and vl[min(n - 1, (q[1] + q[2]) // 2)] > .30]
    if len(R) >= 2:
        u["jalka_ei_nouse"] = (-float(np.median([q[4] for q in R])), R[0][1]); u["polvi_jaykka"] = (-float(np.median([q[5] for q in R])), R[0][1])
        kes = np.median([(q[2] - q[1]) / FPS for q in R]); pit = np.median([q[3] for q in R]); u["askel_hidas"] = (float(kes / max(pit, .1)), R[0][1])
        bob = L.p("root")[:, 2] - sileä(L.p("root")[:, 2], .6); m = vl > .35
        if m.sum() > 20: u["lantio_ei_keinu"] = (-float(bob[m].std()), int(np.flatnonzero(m)[0]))
    # 3) jalka liukuu maassa
    for p in "LR":
        x = L.p(f"toe2-1.{p}"); m = (L.z(f"toe2-1.{p}") < np.nanpercentile(L.z(f"toe2-1.{p}"), 10) + .02)
        v = vauhti(x[:, :2], .04) * m; q = np.convolve((v > .10) & (v < .30), np.ones(8) / 8, "same"); u["liuku"] = max(u.get("liuku", (0, 0)), (float(q.max()), int(q.argmax())))
    # 4) leijuminen: alin kohta kehosta irti maasta; polvistuessa polvi irti
    al = np.min([L.z(f"{l}.{p}") - r for p in "LR" for l, r in (("toe2-3", .022), ("toe2-1", .030), ("foot", .070), ("lowerleg01", .052), ("wrist", .035))] + [L.z("root") - .095], 0)
    istuu = (L.z("root") < .80) & (vl < .10) & (np.min([L.z(f"lowerleg01.{p}") for p in "LR"], 0) > .30)                # penkillä tai kuistin reunalla: paino on istuimella
    if np.isfinite(al).all() and not istuu.mean() > .5: k = sileä(al, .06); u["leijuu"] = (float(np.convolve(k, np.ones(5) / 5, "valid").max()) if n > 5 else 0.0, int(k.argmax()))
    matala = L.z("root") < .62
    if matala.sum() > 6:
        po = np.min([L.z(f"lowerleg01.{p}") for p in "LR"], 0) - .052; kan = np.min([L.z(f"foot.{p}") for p in "LR"], 0) - .07
        kyy = (L.z("root") > .22) & matala & (po < .30); f = np.where(kyy & (po > .012) & (po < .12), po, 0)                       # polvi melkein maassa muttei siinä
        u["polvi_ilmassa"] = (float(np.convolve(f > 0, np.ones(10) / 10, "same").max()) * float(np.median(f[f > 0]) if (f > 0).any() else 0) * 100, int((f > 0).argmax()))
    # 5) hartiat korvissa: olkanivel suhteessa niskaan selän suunnassa
    ak = L.p("neck01") - L.p("spine01"); ak /= np.linalg.norm(ak, axis=1, keepdims=True) + 1e-9
    for p in "LR":
        h = ((L.p(f"upperarm01.{p}") - L.p("neck01")) * ak).sum(1); ylh = L.p(f"wrist.{p}")[:, 2] > L.p(f"upperarm01.{p}")[:, 2] - .05
        x = np.where(ylh, -1, h); q = sileä(x, .2); u["hartiat_ylhaalla"] = max(u.get("hartiat_ylhaalla", (-9, 0)), (float(q.max()), int(q.argmax())))
    # 6) liian nopea liike: pää, lantio ja kädet
    for l, nimi in (("head", "paa_nopea"), ("root", "lantio_nopea")):
        a = np.linalg.norm(np.gradient(np.gradient(sileä(L.p(l), .06), axis=0), axis=0), axis=1) * FPS ** 2; a[:3] = a[-3:] = 0; u[nimi] = (float(a.max()), int(a.argmax()))
    for p in "LR":
        r = L.p(f"wrist.{p}") - L.p("spine01"); a = np.linalg.norm(np.gradient(np.gradient(sileä(r, .06), axis=0), axis=0), axis=1) * FPS ** 2; a[:3] = a[-3:] = 0; u["kasi_nopea"] = max(u.get("kasi_nopea", (0, 0)), (float(a.max()), int(a.argmax())))
    # 7) kädet nousevat kuin narusta: molemmat ranteet liikkuvat yli 10 cm ja ovat koko ajan melkein samalla korkeudella
    zl, zr = (sileä(L.p(f"wrist.{p}")[:, 2] - L.p("spine01")[:, 2], .08) for p in "LR"); w = 36; pahin = (0.0, 0)
    for i in range(0, n - w, 4):
        a, b = zl[i:i + w], zr[i:i + w]; li = min(np.ptp(a), np.ptp(b))
        if li > .10: x = li / (np.abs(a - b - np.mean(a - b)).mean() + .004); pahin = max(pahin, (float(x), i))
    u["kadet_narussa"] = pahin
    # 9) pikkuaskel käännöksessä: vartalo kääntyy yli 45 astetta ja jalka vain nytkähtää perässä
    pahin = (0.0, 0)
    for i in range(0, n - 14, 3):
        j = min(n - 1, i + 36); k = np.degrees(abs(yaw[j] - yaw[i])); Q = [q for q in A if i <= q[1] and q[2] <= j]
        if k > 45 and Q and np.linalg.norm(lan[j, :2] - lan[i, :2]) < .25 and max(q[3] for q in Q) < .20 and np.median([(q[2] - q[1]) / FPS for q in Q]) < .26: pahin = max(pahin, (float(k / 45), i))
    u["nytkahdys"] = pahin
    # 8) kyykkyyn putoaminen
    vz = -np.gradient(sileä(L.p("root")[:, 2], .06)) * FPS; u["putoaa_kyykkyyn"] = (float(vz.max()), int(vz.argmax()))
    return u


KAVELY = ("askel_m", "tahti_s", "ilmassa_osuus", "nilkka", "polvi", "pomppu", "sivuheilunta", "kasi/jalka", "kasi_vastatahti", "hartia_lantio", "paa_elaa")


def kavely(L, a, b):
    """Kävelyn sormenjälki yhdestä jaksosta (ruudut a-b): miten jalka nousee, polvi koukistuu, hartiat kiertyvät, kädet heiluvat ja pää elää."""
    A = [q for q in askeleet(L) if a <= q[1] and q[2] <= b and q[3] > .25]
    if len(A) < 3: return None
    r = L.p("root"); v = sileä(np.gradient(r[:, :2], axis=0) * FPS, .5); s = float(np.linalg.norm(v[a:b], axis=1).mean())
    if not .35 < s < 1.8: return None
    e = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-6); siv = np.stack([-e[:, 1], e[:, 0]], 1); hp = lambda x, q=.9: x - sileä(x, q)
    z = hp(L.z("root") if np.isfinite(L.maa[:, L.ix["root"]]).all() else r[:, 2], .8); f = lambda l: hp(((L.p(l) - r)[:, :2] * e).sum(1))
    w, j = {p: f(f"wrist.{p}")[a:b] for p in "LR"}, {p: f(f"foot.{p}")[a:b] for p in "LR"}
    ta = float(np.median(np.diff(sorted((q[1] + q[2]) / 2 for q in A)))) / FPS
    return {"nopeus": s, "askel_m": float(np.median([q[3] for q in A])) / 2, "tahti_s": ta, "ilmassa_osuus": float(np.median([(q[2] - q[1]) / FPS for q in A])) / (2 * ta + 1e-6), "nilkka": float(np.median([q[4] for q in A])),
            "polvi": float(np.median([q[5] for q in A])), "pomppu": float(z[a:b].std()), "sivuheilunta": float(((r[:, :2] - sileä(r[:, :2], .9)) * siv).sum(1)[a:b].std()),
            "kasi/jalka": float((w["L"].std() + w["R"].std()) / (j["L"].std() + j["R"].std() + 1e-6)), "kasi_vastatahti": float(np.mean([np.corrcoef(w[p], j[q])[0, 1] for p, q in ("LR", "RL")])),
            "hartia_lantio": float(np.degrees(hp(suunta(L) - suunta(L, "upperleg01"))[a:b].std())), "paa_elaa": float(np.linalg.norm(hp(L.p("head") - r, .5)[a:b], axis=1).std())}


def kavelyt(L):
    v = vauhti(L.p("root")[:, :2], .3); return [(i, j) for i, j in jaksot(v > .30, 6) if j - i > 30]


def ajovauhti(L):
    """Pyöräily: hän liikkuu yli 1 m/s eikä jalka käy maassa. Massa kiihtyy ja hidastuu tasaisesti: (suurin kiihtyvyys m/s2, ruutu, laskeeko vauhti ja nouseeko taas)."""
    x = L.p("root")[:, :2]
    if L.n < 40: return None
    v = np.linalg.norm(np.diff(x, axis=0), axis=1) * FPS; v = gaussian_filter1d(np.r_[v, v[-1]], .30 * FPS, mode="nearest")
    if np.median(v) < 1.0 or len(askeleet_maassa(L)) > 1: return None
    a = np.gradient(v) * FPS; k = int(np.abs(a).argmax()); lasku = float(np.max(np.maximum.accumulate(v) - v)); nousu = float(np.max(v - np.minimum.accumulate(v)))
    return float(np.abs(a).max()), k, lasku > .25 and nousu > .25


def askeleet_maassa(L):
    """Jaksot, joissa jalka on paikallaan maassa (kävely ja juoksu, ei pyöräily)."""
    return [q for p in "LR" for q in jaksot((vauhti(L.p(f"toe2-1.{p}")[:, :2], .05) < .35), 1) if q[1] - q[0] >= 3]


# raja, nimi, selitys. KOE 27.12.2026 versiolla, jonka Niko katsoi: 108 otosta, kaikki 13 hänen huomauttamaansa liikevikaa löytyivät, 9 muuta otosta hälytti, eikä kehuttu kävely (m09b, m12, m19, y15) hälyttänyt.
# Rajat on viritetty tähän samaan versioon ja Kullervon rauhalliseen liikkeeseen: hyppivä tai tanssiva oikea ihminen ylittää ne. Hälytys = katso tämä, ei todiste viasta. Konekävely on tarkin: 150 oikeasta kävelystä 3 hälyttää.
RAJAT = {
    "toptottely": (3.0, "KÄÄNTYMINEN", "askeltaa paikallaan, {:.1f} askelta neljänneskierrosta kohti (oikea ihminen 1,7-2,2)"),
    "polvi_ilmassa": (1.0, "POLVI ILMASSA", "polvi {:.1f} cm irti alustasta"),
    "leijuu": (.030, "LEIJUU", "mikään kohta ei kosketa maata, {:.2f} m"),
    "paa_nopea": (9.0, "LIIAN NOPEA", "pään kiihtyvyys {:.0f} m/s2"),
    "lantio_nopea": (6.0, "LIIAN NOPEA", "vartalon kiihtyvyys {:.0f} m/s2"),
    "kasi_nopea": (15.0, "LIIAN NOPEA", "käden kiihtyvyys {:.0f} m/s2"),
    "putoaa_kyykkyyn": (.95, "PUTOAA", "vartalo laskee {:.2f} m/s"),
    "kadet_narussa": (22.0, "KÄDET NARUSSA", "molemmat kädet liikkuvat täsmälleen samaan tahtiin ({:.0f}; oikealla ihmisellä tavallisesti alle 10)"),
    "nytkahdys": (.99, "KÄÄNTYMINEN", "vartalo kääntyy {0:.1f} x 45 astetta, mutta jalka vain nytkähtää"),
    "liuku": (.90, "LIUKUU", "jalka liukuu maassa, osuus {:.1f}"),
}


def vertailutaso(uusiksi=False):
    f = Path("build/elokuva/liike/taso.json")
    if f.exists() and not uusiksi: return json.load(open(f))
    z = np.load("build/elokuva/liike/ihmiset24.npz"); luut = list(z["luut"]); D = {}
    for k in z.files:
        if k == "luut": continue
        for i in range(0, max(1, len(z[k]) - 60), 120):                                                        # otoksen mittaisia paloja
            for m, (a, _) in mittaa(Liike(z[k][i:i + 168], luut)).items(): D.setdefault(m, []).append(a)
    T = {m: [float(q) for q in np.nanpercentile(v, [1, 5, 25, 50, 75, 90, 95, 98, 99, 100])] + [len(v)] for m, v in D.items()}
    json.dump(T, open(f, "w"), indent=0); return T


def kavelytaso():
    f = Path("build/elokuva/liike/kavelytaso.npz")
    if not f.exists():
        z = np.load("build/elokuva/liike/ihmiset24.npz"); luut = list(z["luut"]); X = []
        for k in z.files:
            if k != "luut":
                L = Liike(z[k], luut)
                X += [[q[m] for m in KAVELY] for i, j in kavelyt(L) for q in [kavely(L, i, j)] if q and .45 < q["nopeus"] < 1.7 and .38 < q["tahti_s"] < 1.1]
        np.savez(f, X=np.array(X))
    X = np.load(f)["X"]; return np.percentile(X, [5, 25, 50, 75, 95], 0)


def poikkeama(q, K):
    """Kuinka kaukana kävely on oikeista kävelijöistä: 0-1 tavallinen, 2 = selvästi ulkona. Palauttaa (luku, pahimmat mitat)."""
    v = np.array([q[m] for m in KAVELY]); e = np.where(v > K[2], (v - K[2]) / (K[4] - K[2] + 1e-9), (K[2] - v) / (K[2] - K[0] + 1e-9)); j = np.argsort(-e)
    return float(np.sqrt(np.mean(np.minimum(e, 3) ** 2))), [(KAVELY[i], round(float(v[i]), 3), round(float(e[i]), 1)) for i in j[:3]]


def lue(kansio):
    u = {}
    for f in sorted(glob.glob(f"{kansio}/**/*.npz", recursive=True)):
        z = np.load(f); u[Path(f).stem] = L = Liike(z["P"], list(z["luut"]), z["maa"], z["kuvassa"], z["t"]); L.nimi = Path(f).stem
    return u


def virheet(L, K, iskee=False):
    """[(nimi, selitys, sekunti otoksen alusta)] yhdestä otoksesta. Vain se, mikä näkyy kuvassa."""
    u, M_ = [], mittaa(L)
    vl = vauhti(L.p("root")[:, :2], .25)
    for m, (raja, nimi, sel) in RAJAT.items():
        if iskee and "nopea" in m: raja *= 2.2                                                                         # ovelle lyödessä
        if "nopea" in m and m in M_: raja = raja * (3 if vl[max(0, int(M_[m][1]) - 6):int(M_[m][1]) + 7].max() > 1.7 else 1)       # juoksussa keho liikkuu kovempaa
        if m in M_ and M_[m][0] > raja:
            f = min(L.n - 1, int(M_[m][1])); nak = L.nakyy(*(("lowerleg01.L", "lowerleg01.R") if "polvi" in m else ("toe2-1.L", "toe2-1.R", "root") if m in ("toptottely", "liuku", "leijuu") else ("wrist.L", "wrist.R") if "k" == m[0] else ("head", "root")))
            if nak[max(0, f - 12):f + 30].any(): u.append((nimi, sel.format(M_[m][0]), f / FPS))
    for a, b in kavelyt(L):
        q = kavely(L, a, b)
        if q:
            x, w = poikkeama(q, K)
            if q["kasi_vastatahti"] > .88 and q["paa_elaa"] < .0095 and L.nakyy("root", "head", "foot.L", "foot.R")[a:b].mean() > .2:
                u.append(("KÄVELY", f"konekävely (hiihto, hiippailu): kädet täsmälleen vastatahtiin {q['kasi_vastatahti']:.2f}, pää ei elä {1000 * q['paa_elaa']:.0f} mm, hartiat {q['hartia_lantio']:.0f} astetta (ihminen noin 8)", a / FPS))
            elif x > KAVELYRAJA and L.nakyy("foot.L", "foot.R", "lowerleg01.L")[a:b].mean() > .2: u.append(("KÄVELY", f"poikkeama oikeasta {x:.1f}: " + ", ".join(f"{m} {v}" for m, v, _ in w), a / FPS))
    q = ajovauhti(L) if L.nimi[:1] == "a" else None                                                                # pyöräily on jaksossa alku
    if q and (q[0] > .75 or q[2]): u.append(("PYÖRÄN VAUHTI", f"kiihtyvyys {q[0]:.1f} m/s2 (raskas lähtö 0,3-0,6)" + (", vauhti laskee ja nousee" if q[2] else ""), q[1] / FPS))
    return u


KAVELYRAJA = 1.15
ISKEE = {"p10", "p11", "p12", "k01", "k02", "k03", "k04", "y18b"}                                                       # näissä hän lyö musiikin iskuun


def ero(A, B):
    """Kuinka paljon liike muuttui: (suurin ero m, luu, osuus otoksesta). Otokset venytetään samaan mittaan, jotta levytyksen tai leikkauksen vaihto ei näytä muutokselta."""
    u = np.linspace(0, 1, 60); o = lambda L, l: np.stack([np.interp(u, np.linspace(0, 1, L.n), L.p(l)[:, k]) for k in range(3)], 1); pahin = (0.0, "", 0.0)
    for l in ("root", "head", "wrist.L", "wrist.R", "foot.L", "foot.R", "lowerleg01.L", "lowerleg01.R"):
        if l in A.ix and l in B.ix:
            d = np.linalg.norm(o(A, l) - o(B, l), axis=1)
            if d.max() > pahin[0]: pahin = (float(d.max()), l, float(u[d.argmax()]))
    return pahin


# Läpimenot, jotka on katsottu isona valmiista kuvasta ja hyväksytty: (otos tai *, osa, kohde): (enintään mm, miksi). Muu näkyvä läpimeno estää puhtaan nimen (koko.py).
# Vain se, mikä ei erotu kuvasta. **Kättä pään tai kasvojen läpi ei hyväksytä koskaan** (28.12.2026: rivi "hän pyyhkii silmäänsä" päästi sormen otsasta läpi, ja Niko huomasi sen). Ennen kuin tähän lisätään rivi, kohta katsotaan 4K-ruudusta läheltä.
HYVAKSYTYT = {
    ("m*", "kyynärvarsi", "vartalo"): (70, "hiha hipaisee löysää neuletta kävellessä; Niko on kehunut kohtausta"),
    ("a01", "sormet", "reisi"): (35, "hän on kuvassa muutaman kuvapisteen kokoinen"),
    ("*", "sormet", "reisi"): (12, "sormet housunkankaan poimussa, ei erotu kuvasta"), ("p14*", "sormet", "sääri"): (8, "lepäävän käden sormenpäät housunkankaan poimussa"), ("y21", "sormet", "reisi"): (22, "kaukokuva: hän on kuvassa muutaman kymmenen kuvapisteen kokoinen"),
    ("k02", "sormet", "reisi"): (40, "käsi on pylvään takana kolme ruutua"),
    ("k02", "kämmen", "reisi"): (12, "sama"),
    ("p12", "sormet", "pää"): (18, "ei näy: kamera on hänen selkänsä takana ja nyrkki pään toisella puolella; katsottu 4K-ruudusta 28.12."),
    ("p03", "sääri", "s_lammitin"): (14, "yksi ruutu penkin takana, ei näy"),
    ("p10", "kyynärvarsi", "vartalo"): (52, "käsi laskeutuu kylkeä pitkin kaksi ruutua, katsottu"),
    ("y02", "kyynärvarsi", "reisi"): (40, "kaukokuva pysäkistä: hän on 60 kuvapistettä korkea"),
    ("y17", "kyynärvarsi", "vartalo"): (52, "kolme ruutua kuvan reunassa selin"),
    ("y18", "kyynärvarsi", "reisi"): (18, "sama"),
    ("*", "pää", "otsa"): (10, "otsalampun nauha on päässä"), ("y16b", "pää", "Sphere"): (8, "otsalampun lasi"),
    ("y1*", "jalkaterä", "sääri"): (15, "kengän reuna hipaisee lahjetta kävellessä"), ("k06", "jalkaterä", "sääri"): (13, "sama"),
    ("k06", "jalkaterä", "maa"): (70, "kenkä painuu pihan pehmeään lumeen 3-6 cm; katsottu 4K-ruuduista 29.12."), ("k06", "jalkaterä", "rappu"): (180, "ruudut 29-43: hän on vielä piilossa; ruudusta 44 eteenpäin kenkä on askelman päällä, katsottu 4K-ruuduista 29.12."),
    ("*", "jalkaterä", "maa"): (26, "kenkä painuu lumeen"), ("*", "jalkaterä", "lumi"): (300, "kenkä painuu lumeen"),
    ("*", "jalkaterä", "rappu"): (12, "kengän reuna askelmalla")}


def lapimenot(otokset, jalki):
    """(mittaamatta, viat): läpimenot on mitattava juuri tästä koodista. otokset = [(nimi, jakso)], jalki = levytys.jalki. 27.12.2026 kädet olivat 8 cm reisien sisällä, eikä kukaan huomannut, koska mittaus oli jätetty pois."""
    import fnmatch
    puuttuu, viat, k, J = [], [], Path("build/elokuva/asennot/lapi"), {j: jalki(j) for j in {j for _, j in otokset}}
    for n, j in otokset:
        f = k / f"{n}.json"
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        if d.get("jalki") != J[j]:
            puuttuu.append(n)
        for a, b, mm, i, e0, e1 in d.get("viat", []):
            if mm > 6 and not any(fnmatch.fnmatch(n, q[0]) and a.startswith(q[1]) and b.startswith(q[2]) and mm <= r[0] for q, r in HYVAKSYTYT.items()):
                viat.append((n, a, b, mm, i, e0, e1))
    return puuttuu, viat


if __name__ == "__main__":
    if sys.argv[1:2] == ["lapi"]:                                                                                  # python elokuva/tarkistus.py lapi: läpimenojen tila koko elokuvasta
        sys.path.insert(0, str(Path(__file__).parent)); import levytys as LV
        O = [(q[0], j) for j in ("alku", "metsa", "harju", "paluu", "koti") for q in json.load(open(f"build/elokuva/{LV.LEV}_{j}_4k/otokset.json"))]
        pu, vi = lapimenot(O, LV.jalki)
        print(f"LÄPIMENOT: {len(O)} otosta, mittaamatta nykyisestä koodista {len(pu)}: {' '.join(pu)}")
        for n, a, b, mm, i, e0, e1 in vi: print(f"  LÄPI {n} {a} -> {b} {mm} mm, ruudut {e0}-{e1}, pahin {i}")
        sys.exit(1 if pu or vi else 0)
    if len(sys.argv) < 2:
        for m, v in vertailutaso("UUSIKSI" in os.environ).items(): print(f"{m:18s}", " ".join(f"{q:7.2f}" for q in v))
        sys.exit()
    A, K, N = lue(sys.argv[1]), kavelytaso(), 0
    V = {n: virheet(L, K, n in ISKEE) for n, L in A.items() if not n.endswith("_isa")}
    print(f"LIIKE: {len(V)} otosta, virheitä {sum(map(len, V.values()))} otoksissa {sum(bool(v) for v in V.values())}")
    for n, v in V.items():
        for nimi, sel, t in v: print(f"  {n:5s} {t:5.1f} s  {nimi:14s} {sel}")
    huonot = set()                                                                                                 # viat ovat vihjeitä, ei jahdattava lista (Niko 27.12.2026): este on vain se, että korjaus muutti jotain muuta
    if len(sys.argv) > 2:                                                                                         # vertailu edelliseen hyväksyttyyn: mikä muuttui, vaikka ei pitänyt
        B, sallitut = lue(sys.argv[2]), set(os.environ.get("ODOTETUT", "").split(",")); sallitut |= {s + "_isa" for s in sallitut}; E = {n: ero(A[n], B[n]) for n in A if n in B}; m = {n: e for n, e in E.items() if e[0] > .03}
        print(f"MUUTOKSET edelliseen: {len(m)} otosta {len(E)}:sta; odotettuja {len(set(m) & sallitut)}")
        for n, (d, l, u) in sorted(m.items(), key=lambda q: -q[1][0]):
            if n not in sallitut: print(f"  EI PITÄNYT MUUTTUA {n:5s} {l} {100 * d:.0f} cm kohdassa {u:.0%}")
        huonot |= set(m) - sallitut
    sys.path.insert(0, str(Path(__file__).parent)); import levytys as LV
    J = {f.read_text().strip() for f in Path(sys.argv[1]).rglob("jalki.txt")}
    if len(V) < 85: print(f"Vain {len(V)} otosta: leimaa ei anneta, koko elokuva tarkistetaan kerralla.")
    elif len(sys.argv) < 3: print("Leimaa ei anneta ilman vertailua edelliseen versioon.")
    elif huonot: print(f"EI LÄPI: {len(huonot)} otosta muuttui, vaikka ei pitänyt. Peru tai lisää ODOTETUT-listaan.")
    elif J != {f"{j} {LV.jalki(j)}" for j in ("alku", "metsa", "harju", "paluu", "koti")}: print("Koodi on muuttunut mittauksen jälkeen: mittaa uudestaan.")
    else: LV.LEIMA.write_text(LV.jalki()); print("LÄPI: mikään muu ei muuttunut. Katso korjatut otokset kerran liikkeessä äänen kanssa.")
    sys.exit(1 if huonot else 0)
