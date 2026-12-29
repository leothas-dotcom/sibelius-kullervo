"""Kullervon keho: MakeHumanin CC0-ihminen lihaksilla, luusto ja CMU:n liikedatan siirto luustoon.

Pelkkää numpyä, joten toimii sekä projektin Pythonissa että Blenderissä.
Akselit täällä: MakeHuman (x vasen käsi +, y ylös, z eteen), mitat metreinä. Blenderiin muunnetaan (x, -z, y).
"""
import json
import re
from pathlib import Path

import numpy as np

JUURI = Path(__file__).resolve().parent.parent
KEHO = JUURI / "build" / "elokuva" / "keho"
LIIKE = JUURI / "build" / "elokuva" / "liike"
VARTALO_N = 13380                       # base.obj: tämän jälkeen apugeometriaa (silmät, vaateapu, nivelet)

MUODOT = {
    # aikuinen: nuori väkevä mies; leveä leuka, korkeat poskipäät, raskaat suorat kulmat, pitkä suora nenä
    "aikuinen": {"caucasian-male-young": 1.0, "universal-male-young-maxmuscle-averageweight": 0.80, "universal-male-young-maxmuscle-minweight": 0.15,
                 "male-young-maxmuscle-averageweight-idealproportions": 0.6, "torso-vshape-incr": .35, "torso-scale-horiz-incr": .25,
                 "torso-muscle-dorsi-incr": .3, "neck-scale-horiz-incr": .30, "neck-scale-depth-incr": .2,
                 "head-rectangular": .35, "chin-width-incr": .25, "chin-prominent-incr": .25, "chin-bones-incr": .4, "chin-height-incr": .1,
                 "eyebrows-trans-forward": .45, "eyebrows-trans-down": .35, "eyebrows-angle-down": .15, "l-cheek-bones-incr": .5, "r-cheek-bones-incr": .5,
                 "l-cheek-volume-decr": .30, "r-cheek-volume-decr": .30, "nose-greek-incr": .3, "nose-scale-vert-incr": .2, "nose-width1-decr": .25},
    # lapsi: sama poika noin seitsemänvuotiaana
    "lapsi": {"caucasian-male-child": .62, "caucasian-male-baby": .38, "universal-male-child-averagemuscle-averageweight": .30, "universal-male-child-averagemuscle-minweight": .32,
              "universal-male-baby-averagemuscle-averageweight": .22, "head-rectangular": .12, "eyebrows-trans-forward": .12},
}


HARTIA = .018                            # m, kuinka paljon kumpikin olkapää on lähempänä keskilinjaa kuin lihaksikkaassa mallissa


def _kapea(v):
    """Hartiat ihmisen levyisiksi: olkanivelten väli oli 44 cm (miehellä noin 39), ja neule sen päällä teki siluetista pallon. Käsivarret siirtyvät sellaisinaan, joten käden mitat eivät muutu; luusto lasketaan samoista kärjistä."""
    x, y = np.abs(v[:, 0]), v[:, 1]
    a, b = np.interp(y, [1.10, 1.32], [.24, .10]), np.interp(y, [1.10, 1.32], [.36, .205])
    m = np.clip((x - a) / (b - a), 0, 1) * np.clip((y - .60) / .10, 0, 1)
    v = v.copy()
    v[:, 0] -= np.sign(v[:, 0]) * HARTIA * m * m * (3 - 2 * m)
    k = np.arange(len(v)) < VARTALO_N                       # epäkäslihaksen kumpu kaulan ja olkapään väliltä pois: hartialinja on suora ja päättyy olkapään kulmaan (nivelet pysyvät)
    v[k, 1] -= np.interp(np.abs(v[k, 0]), [.070, .100, .140, .180, .215, .255], [0, .010, .016, .013, .006, 0]) * np.clip((v[k, 1] - 1.385) / .055, 0, 1) * np.clip((1.56 - v[k, 1]) / .05, 0, 1)
    return v


KASI = (.94, .85, .88)                   # käden pituus, leveys ja paksuus mallin omasta


def _kadet(v):
    """Kädet ihmisen kokoisiksi: lihaksikkaan mallin rystyset olivat 7,3 cm leveät (etu- ja pikkusormen tyvinivelten väli; miehellä 6,2-6,4) ja käsi 20 cm pitkä (hänen pituisellaan 18,9), "3 kertaa liian isot" (Niko 29.12.2026).
    Koko käsi pienenee ranteesta eteenpäin, myös sormien nivelet, joten otteet lasketaan oikean kokoiselle kädelle."""
    s = json.load(open(KEHO / "default.mhskel"))
    niv = lambda n: v[np.array(s["joints"][s["bones"][n]["head"]])].mean(0)
    v = v.copy()
    for p, m in (("L", 1), ("R", -1)):
        r, f, e = niv(f"wrist.{p}"), niv(f"finger3-1.{p}") - niv(f"wrist.{p}"), niv(f"finger2-1.{p}") - niv(f"finger5-1.{p}")
        f = f / np.linalg.norm(f)
        e = e - f * (e @ f)
        e = e / np.linalg.norm(e)
        A = np.stack([f, e, np.cross(f, e)])
        q = (v - r) @ A.T
        w = np.clip((q[:, 0] + .012) / .045, 0, 1) * (v[:, 0] * m > 0) * (np.linalg.norm(v - r, axis=1) < .30)
        w = (w * w * (3 - 2 * w))[:, None]
        v += w * ((q * np.array(KASI)) @ A + r - v)
    return v


def lue_keho(muoto="aikuinen"):
    f = KEHO / f"keho_{muoto}.npz"
    if f.exists():
        d = np.load(f, allow_pickle=False)
        d = {k: d[k] for k in d.files}
        return dict(d, v=(_kapea(d["v"]) if mallin_kadet.pois else _kadet(_kapea(d["v"])))) if muoto == "aikuinen" else d
    v, vt, tahot, tahot_uv, ryhma, nyky = [], [], [], [], [], ""
    for r in open(KEHO / "base.obj"):
        if r.startswith("v "):
            v.append([float(a) for a in r.split()[1:4]])
        elif r.startswith("vt "):
            vt.append([float(a) for a in r.split()[1:3]])
        elif r.startswith("g "):
            nyky = r.split()[1]
        elif r.startswith("f "):
            o = [a.split("/") for a in r.split()[1:]]
            tahot.append([int(a[0]) - 1 for a in o] + [-1] * (4 - len(o)))
            tahot_uv.append([int(a[1]) - 1 for a in o] + [-1] * (4 - len(o)))
            ryhma.append(nyky)
    v = np.array(v)
    for nimi, p in MUODOT[muoto].items():
        for r in open(KEHO / f"{nimi}.target"):
            if r[0] == "#" or not r.strip():
                continue
            a = r.split()
            v[int(a[0])] += p * np.array([float(q) for q in a[1:4]])
    v *= 0.1
    v[:, 1] -= v[:VARTALO_N, 1].min()
    d = dict(v=v.astype(np.float64), vt=np.array(vt, np.float32), tahot=np.array(tahot, np.int32),
             tahot_uv=np.array(tahot_uv, np.int32), ryhma=np.array(ryhma))
    np.savez(f, **d)
    return lue_keho(muoto)


# ---------- vaatteet ----------

def lue_vaate(kansio, v, painot):
    """MakeHumanin vaate (.mhclo) tähän kehoon: kärjet, tahot, uv, luupainot [{luu: paino}], piilotettavat kehon kärjet ja kuvat."""
    kansio = Path(kansio)
    clo = next(kansio.glob("*.mhclo"))
    obj, sk, V, piilo, tila = None, {}, [], set(), ""
    for r in open(clo, encoding="utf8", errors="replace"):
        a = r.split()
        if not a or a[0].startswith("#"):
            continue
        if a[0] == "obj_file":
            obj = a[1]
        elif a[0] in ("x_scale", "y_scale", "z_scale"):
            sk["xyz".index(a[0][0])] = (int(a[1]), int(a[2]), float(a[3]))
        elif a[0] == "verts":
            tila = "v"
        elif a[0] == "delete_verts":
            tila = "d"
        elif a[0][0].isalpha():
            continue                                    # muut otsikkorivit (material, tag, ...) voivat olla myös verts-rivin jälkeen
        elif tila == "v":
            V.append([float(x) for x in a])
        elif tila == "d":
            q = r.replace("-", " - ").split()
            i = 0
            while i < len(q):
                if i + 2 < len(q) and q[i + 1] == "-":
                    piilo.update(range(int(q[i]), int(q[i + 2]) + 1))
                    i += 3
                else:
                    piilo.add(int(q[i]))
                    i += 1
    S = np.array([abs(v[sk[k][0], k] - v[sk[k][1], k]) * 10 / sk[k][2] if k in sk else 1.0 for k in range(3)])
    I = np.array([[int(q[0]), int(q[1]), int(q[2])] if len(q) >= 9 else [int(q[0])] * 3 for q in V])
    W = np.array([q[3:6] if len(q) >= 9 else [1, 0, 0] for q in V])
    D = np.array([q[6:9] if len(q) >= 9 else [0, 0, 0] for q in V])
    P = (v[I] * W[..., None]).sum(1) + D * S * .1
    vt, F, FU = [], [], []
    for r in open(kansio / obj, encoding="utf8", errors="replace"):
        if r.startswith("vt "):
            vt.append([float(x) for x in r.split()[1:3]])
        elif r.startswith("f "):
            o = [x.split("/") for x in r.split()[1:]]
            F.append([int(x[0]) - 1 for x in o])
            FU.append([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in o])
    nimet = list(painot)
    M = np.zeros((len(v), len(nimet)), np.float32)
    for j, l in enumerate(nimet):
        if painot[l]:
            i, w = np.array(painot[l]).T
            M[i.astype(int), j] = w
    Wc = np.clip((M[I] * np.clip(W, 0, None)[..., None]).sum(1), 0, None)
    j = np.argsort(-Wc, 1)[:, :5]
    w = np.take_along_axis(Wc, j, 1)
    w /= w.sum(1, keepdims=True) + 1e-9
    return dict(v=P, F=F, FU=FU, vt=np.array(vt), j=j, w=w, nimet=nimet, piilo=piilo, kansio=kansio)


def lue_luusto(v):
    s = json.load(open(KEHO / "default.mhskel"))
    nivel = {k: v[np.array(i)].mean(0).astype(np.float64) for k, i in s["joints"].items()}
    luut = {}
    for n, b in s["bones"].items():
        luut[n] = dict(vanh=b["parent"], paa=nivel[b["head"]], loppu=nivel[b["tail"]])
    jarj, jaljella = [], dict(luut)
    while jaljella:
        for n in list(jaljella):
            p = jaljella[n]["vanh"]
            if p is None or p in jarj:
                jarj.append(n)
                del jaljella[n]
    painot = json.load(open(KEHO / "default_weights.mhw"))["weights"]
    return {n: luut[n] for n in jarj}, painot


# ---------- BVH ----------

def _rot(ak, a):
    c, s = np.cos(a), np.sin(a)
    m = np.zeros(a.shape + (3, 3))
    i = "XYZ".index(ak)
    j, k = (i + 1) % 3, (i + 2) % 3
    m[..., i, i] = 1
    m[..., j, j] = c
    m[..., k, k] = c
    m[..., j, k] = -s
    m[..., k, j] = s
    return m


def lue_bvh(nimi):
    """Palauttaa nivelten maailmankierrot R[f, j] ja paikat P[f, j] (mitat datan omissa yksiköissä) ja lepoasennon (ruutu 0 = T-asento)."""
    f = LIIKE / f"{nimi}.npz"
    if f.exists():
        d = np.load(f, allow_pickle=True)
        return dict(nimet=list(d["nimet"]), vanh=d["vanh"], R=d["R"], P=d["P"], fps=float(d["fps"]))
    nimet, vanh, siirto, kan, pino = [], [], [], [], []
    rivit = open(LIIKE / f"{nimi}.bvh").read().split("\n")
    i, loppu = 0, False
    while not rivit[i].startswith("MOTION"):
        t = rivit[i].split()
        if t and t[0] in ("ROOT", "JOINT"):
            nimet.append(t[1])
            vanh.append(pino[-1] if pino else -1)
            siirto.append([0, 0, 0])
            kan.append([])
            pino.append(len(nimet) - 1)
        elif t and t[0] == "End":
            loppu = True
            pino.append(-2)
        elif t and t[0] == "OFFSET" and pino[-1] != -2:
            siirto[pino[-1]] = [float(a) for a in t[1:4]]
        elif t and t[0] == "CHANNELS":
            kan[pino[-1]] = t[2:]
        elif t and t[0] == "}":
            pino.pop()
        i += 1
    n = int(rivit[i + 1].split()[1])
    fps = 1 / float(rivit[i + 2].split()[2])
    D = np.fromstring(" ".join(rivit[i + 3:i + 3 + n]), sep=" ").reshape(n, -1)
    J = len(nimet)
    R, P = np.zeros((n, J, 3, 3)), np.zeros((n, J, 3))
    c = 0
    for j in range(J):
        L = np.broadcast_to(np.eye(3), (n, 3, 3)).copy()
        T = np.tile(np.array(siirto[j], float), (n, 1))
        for k in kan[j]:
            if k.endswith("position"):
                if j == 0:
                    T[:, "XYZ".index(k[0])] = D[:, c]
            else:
                L = L @ _rot(k[0], np.radians(D[:, c]))
            c += 1
        if vanh[j] < 0:
            R[:, j], P[:, j] = L, T
        else:
            q = vanh[j]
            R[:, j] = R[:, q] @ L
            P[:, j] = P[:, q] + np.einsum("nij,nj->ni", R[:, q], T)
    np.savez_compressed(f, nimet=np.array(nimet), vanh=np.array(vanh), R=R.astype(np.float32), P=P.astype(np.float32), fps=fps)
    return dict(nimet=nimet, vanh=np.array(vanh), R=R, P=P, fps=fps)


# ---------- siirto ----------

# MakeHumanin luu -> (BVH-nivel, osuus vanhemman ja nivelen välillä)
KARTTA = {
    "root": "Hips", "pelvis.L": "Hips", "pelvis.R": "Hips", "spine05": "Hips", "spine04": "LowerBack", "spine03": "Spine", "spine02": "Spine1",
    "spine01": "Spine1", "neck01": "Neck", "neck02": "Neck1", "neck03": "Neck1", "head": "Head",
    "clavicle.L": "LeftShoulder", "shoulder01.L": "LeftShoulder", "upperarm01.L": "LeftArm", "upperarm02.L": "LeftArm",
    "lowerarm01.L": "LeftForeArm", "lowerarm02.L": "LeftForeArm", "wrist.L": "LeftHand",
    "clavicle.R": "RightShoulder", "shoulder01.R": "RightShoulder", "upperarm01.R": "RightArm", "upperarm02.R": "RightArm",
    "lowerarm01.R": "RightForeArm", "lowerarm02.R": "RightForeArm", "wrist.R": "RightHand",
    "upperleg01.L": "LeftUpLeg", "upperleg02.L": "LeftUpLeg", "lowerleg01.L": "LeftLeg", "lowerleg02.L": "LeftLeg", "foot.L": "LeftFoot",
    "upperleg01.R": "RightUpLeg", "upperleg02.R": "RightUpLeg", "lowerleg01.R": "RightLeg", "lowerleg02.R": "RightLeg", "foot.R": "RightFoot",
}
# raajojen suunta lepoasennossa: MH:n nivelestä niveleen ja BVH:n nivelestä niveleen
SUUNNAT = {
    "upperarm": (("upperarm01", "lowerarm01"), ("Arm", "ForeArm")), "lowerarm": (("lowerarm01", "wrist"), ("ForeArm", "Hand")),
    "wrist": (("lowerarm01", "wrist"), ("ForeArm", "Hand")),
    "upperleg": (("upperleg01", "lowerleg01"), ("UpLeg", "Leg")), "lowerleg": (("lowerleg01", "foot"), ("Leg", "Foot")),
}


def pienin_kierto(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c + 1e-9)


OLKA = [.26, .68]          # solisluun ja olkapään osuus käsivarren kierrosta


# ---------- seisonnan nollakohta ----------
# Mittalaitteen nollakohta on CMU:n tallenteissa vinossa: kun ihminen vain seisoo, hänen lantionsa on 9-20 cm nilkkojen edessä, jalat kaatuvat taaksepäin, selkä ja pää nojaavat taakse ja kädet ovat reisien edessä.
# Sellaisenaan se teki Kullervosta kumaran, vatsa edellä kulkevan ("zombie", "ankka", "orankilta", Niko 29.12.2026). Liiketutkimuksessa sama korjataan mittaamalla ensin suora seisonta: saman ihmisen rauhallinen seisominen on nolla,
# ja sen on oltava mallin oma suora seisonta. Vakiokulmat luuta kohti koko tallenteeseen: liike itse ei muutu lainkaan. Vain sivulta katsottuna; haara-asento ja jalkaterien suunta ovat tallenteesta.
SEISONTA = {"104": ("104_35", (.1, .7), (8.5, 8.88)), "91": ("91_10", (.2, 1.2), (15.7, 16.2)), "77": ("77_02", (.8, 3.2)), "113": ("113_16", (1.9, 3.0))}      # koehenkilö: missä hän seisoo rauhassa (tallenne, jaksot s)
SEISOO = {"olkavarsi": -2.0, "kyynarvarsi": 13.0, "vartalo": .0, "jalat": -4.0, "kammen": 8.0}          # rennosti seisova ihminen, astetta eteen pystystä: käsivarret, vartalo ja jalat (lonkka 4-5 cm nilkan edessä niin kuin oikeassa luotisuorassa; selkä ja pää mallin lepoasennosta). kammen: kämmen osoittaa reiteen, näin monta astetta taaksepäin; edestä näkyy käden kapea sivu ja peukalo
KAVELY = {"104_02": (1.5, 6.0), "91_19": (1.0, 5.0), "91_35": (1.0, 5.0)}                  # nämä ihmiset katsoivat kävellessään jalkoihinsa (pää 10-27 astetta alhaalla, rinta kumarassa): selän ja pään keskiasento ryhdikkääksi, askelten liike jää
RYHDIKAS = {"spine04": 0, "spine03": 1, "spine02": 2, "spine01": 2, "neck01": 3, "neck02": 4, "neck03": 4, "head": 2}      # rauhallisesti kävelevä nuori mies: rinta vähän edellä, katse eteenpäin (astetta pystystä eteen)
JALAT = {"104_02": -6.5}                                                                  # metsän ja harjutien kävely, jota Niko kehui: polvien liike täsmälleen ennallaan, koko jalka kääntyy saman verran, jotta lantio kulkee jalkojen päällä (oli 11 cm niiden edessä)
ASKELLEVEYS = {"104_35": (3.4, 7.15, 7.75), "91": (-3.6, 1e9, 2e9)}                   # jalkojen vakiokulma edestä katsottuna, astetta sisään, ja tallenteen hetket, joiden välissä se häviää: samoilla kulmilla Kullervon leveämpi lantio vei askeleet 22-34 cm leveiksi (104_35, viimeinen askel näytti sivuaskeleelta) ja toisen ihmisen askeleet menivät ristiin (91_10, 1-9 cm). Nyt kummankin askelleveys on 8-18 cm niin kuin oikealla kävelijällä. Viimeinen askel tuo hänet omaan haara-asentoonsa
_NOLLA = {}


class mallin_kadet:
    """with K.mallin_kadet(): h = mies(o, 2) = käsi mallin omassa koossa. Vain avaimen lähikuva (koti.p07c): kuppi ja avaimen tukipisteet on haettu sille kädelle valokuvan mukaan, eikä lähikuvassa ole vertailukohtaa."""
    pois = False

    def __enter__(self):
        mallin_kadet.pois = True

    def __exit__(self, *x):
        mallin_kadet.pois = False


class ilman_nollakohtaa:
    """with K.ilman_nollakohtaa(): ... = tallenne niin kuin ennen nollakohtaa. Isän varjo (kooda.isan_varjo, kesa.IsanVarjo): Niko 29.12.2026: "Älä koske siihen isän varjoon"."""
    pois = False

    def __enter__(self):
        ilman_nollakohtaa.pois = True

    def __exit__(self, *x):
        ilman_nollakohtaa.pois = False


def _kulma(G, d, ylos=False):
    """Luun suunnan d kulma pystystä kulkusuuntaan sivulta katsottuna, astetta (n,)."""
    f = np.asarray([g @ np.array([0, 0, 1.0]) for g in G["spine05"]])
    f = np.stack([f[:, 0], 0 * f[:, 0], f[:, 2]], 1)
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    v = lambda l: G[l] @ d
    return lambda l: np.degrees(np.arctan2((v(l) * f).sum(1), v(l)[:, 1] * (1 if ylos else -1)))


def nollakohta(nimi, luut):
    """{luu: astetta} = kierto luun oman sivuakselin ympäri, joka tekee tämän koehenkilön rauhallisesta seisomisesta mallin suoran seisonnan."""
    h = nimi.split("_")[0]
    if ilman_nollakohtaa.pois or h not in SEISONTA or luut["head"]["paa"][1] < 1.45:                                 # vain Kullervo aikuisena; muille koehenkilöille ei ole seisontaa
        return {}
    if nimi in KAVELY:
        av = (nimi, round(float(luut["head"]["paa"][1]), 4))
        if av not in _NOLLA:
            _NOLLA[av] = dict(nollakohta(f"{h}_kaikki", luut))
            G, _, _ = siirra(nimi, luut, np.arange(*KAVELY[nimi], .04) * 120 + 1, lattialle=False)
            if nimi in JALAT:
                _NOLLA[av] = {l: JALAT[nimi] if l.startswith(("upperleg", "lowerleg")) else 0.0 if l.startswith("foot") else q for l, q in _NOLLA[av].items()}
            _NOLLA[av].update({l: _NOLLA[av].get(l, 0.0) + a - float(np.median(_kulma(G, np.array([0, 1.0, 0]), True)(l))) for l, a in RYHDIKAS.items() if l in G})
        return _NOLLA[av]
    av = (h, round(float(luut["head"]["paa"][1]), 4))
    if av not in _NOLLA:
        n0, *jaksot = SEISONTA[h]
        _NOLLA[av] = {}
        G, _, _ = siirra(n0, luut, np.concatenate([np.linspace(a, b, 20) for a, b in jaksot]) * 120 + 1, lattialle=False)
        pys, sei, D = np.array([0, 1.0, 0]), {}, {}
        P0 = {l: luut[l]["paa"] for l in luut}
        for osa, (x, y) in {"upperleg": ("upperleg01", "lowerleg01"), "lowerleg": ("lowerleg01", "foot"), "upperarm": ("upperarm01", "lowerarm01"), "lowerarm": ("lowerarm01", "wrist")}.items():
            k = []
            for p in "LR":
                d = P0[f"{y}.{p}"] - P0[f"{x}.{p}"]
                k.append(np.median(_kulma(G, d)(f"{x}.{p}")) - (np.degrees(np.arctan2(d[2], -d[1])) + SEISOO["jalat"] if "leg" in osa else {"upperarm": SEISOO["olkavarsi"], "lowerarm": SEISOO["kyynarvarsi"]}[osa]))
            D[osa] = float(np.mean(k))                                                   # molemmat puolet samalla kulmalla: ihmisen oma epäsymmetria jää
        r = {}
        for p in "LR":
            r.update({f"{o}0{i}.{p}": D[o] for o in ("upperleg", "lowerleg", "upperarm", "lowerarm") for i in (1, 2)})
            r[f"wrist.{p}"] = D["lowerarm"]
        jalka = float(np.mean([np.median(np.degrees(np.arctan2((G[f"foot.{p}"] @ np.array([0, 0, 1.0]))[:, 1], np.linalg.norm((G[f"foot.{p}"] @ np.array([0, 0, 1.0]))[:, [0, 2]], axis=1)))) for p in "LR"]))
        r["foot.L"] = r["foot.R"] = jalka                                                    # pohja tasan
        for l in ("root", "pelvis.L", "pelvis.R", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"):      # selkä ja pää: mallin oma ryhti
            if l in G:
                r[l] = -float(np.median(_kulma(G, pys, True)(l))) + SEISOO["vartalo"]
        x = G["spine05"] @ np.array([1.0, 0, 0])                                                # lantio suoraan myös edestä: 77_02:ssa toinen lonkka oli 2 cm alempana, ja se polvi jäi 25 asteen koukkuun
        r["lantio"] = -.85 * float(np.median(np.degrees(np.arcsin(x[:, 1]))))
        # kämmen reittä vasten: tallenteen ranne on luotu merkeistä, joista kämmenen suunta ei selviä, ja kämmenselkä jäi osoittamaan eteen ("orankilta")
        z = np.median(G["spine05"] @ np.array([0, 0, 1.0]), 0) * [1, 0, 1]
        z /= np.linalg.norm(z)
        for p, m in (("L", 1), ("R", -1)):
            f0, n0 = kammen(luut, p)
            W = np.array([g @ _rx(r[f"wrist.{p}"]) for g in G[f"wrist.{p}"]])
            sis = -m * np.cross([0, 1.0, 0], z)                                              # keskiviivaa kohti
            k = np.arange(-150, 151)
            ero = []
            for q in k:
                v = np.median(W @ (_akselin_ympari(f0[None], np.radians([float(q)]))[0] @ n0), 0)
                ero.append((np.degrees(np.arctan2(-(v @ z), v @ sis)) - SEISOO["kammen"] + 180) % 360 - 180)
            r[f"kammen.{p}"] = float(k[np.argmin(np.abs(ero))])
        _NOLLA[av] = r
    return _NOLLA[av]


def kammen(luut, p):
    """Käden pituussuunta ja kämmenen suunta lepoasennossa (yksikkövektorit)."""
    P = {l: luut[f"{l}.{p}"]["paa"] for l in ("wrist", "finger3-1", "finger2-1", "finger5-1")}
    f = P["finger3-1"] - P["wrist"]
    f = f / np.linalg.norm(f)
    s = P["finger2-1"] - P["finger5-1"]
    n = np.cross(f, s) * (1 if p == "L" else -1)
    return f, n / np.linalg.norm(n)


KYLKI = (9.0, 7.0)                                                                      # olkavarren ja kyynärvarren avaus sivulle, astetta


def _akselin_ympari(z, a):
    """Kierrot (n, 3, 3) akselien z (n, 3) ympäri kulmilla a (n,)."""
    z = z / np.linalg.norm(z, axis=1, keepdims=True)
    o = np.zeros(len(z))
    X = np.stack([np.stack([o, -z[:, 2], z[:, 1]], 1), np.stack([z[:, 2], o, -z[:, 0]], 1), np.stack([-z[:, 1], z[:, 0], o], 1)], 1)
    return np.eye(3) + np.sin(a)[:, None, None] * X + (1 - np.cos(a))[:, None, None] * (X @ X)


def _rx(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def siirra(nimi, luut, ruudut, lattialle=True):
    """ruudut: BVH-ruutujen (liukuluku) lista. Palauttaa {luu: G[n, 3, 3]} = kierto lepoasennosta (maailma) ja lantion paikan [n, 3] metreinä."""
    b = lue_bvh(nimi)
    ix = {k: i for i, k in enumerate(b["nimet"])}
    r = np.clip(np.asarray(ruudut, float), 1, len(b["R"]) - 1.001)
    i0 = r.astype(int)
    w = (r - i0)[:, None, None]
    def kierto(j):
        A = b["R"][i0, j] * (1 - w) + b["R"][i0 + 1, j] * w
        U, _, Vt = np.linalg.svd(A.astype(np.float64))
        return U @ Vt
    # suunta lepoasennossa
    P0 = b["P"][0]
    kohd = {}
    for puoli, bp in (("L", "Left"), ("R", "Right")):
        for osa, ((m0, m1), (c0, c1)) in SUUNNAT.items():
            dm = luut[f"{m1}.{puoli}"]["paa"] - luut[f"{m0}.{puoli}"]["paa"]
            db = P0[ix[bp + c1]] - P0[ix[bp + c0]]
            kohd[f"{osa}.{puoli}"] = pienin_kierto(dm, db)
    G = {}
    for luu, bn in KARTTA.items():
        j = ix[bn]
        D = kierto(j) @ np.linalg.inv(b["R"][0, j].astype(np.float64))
        osa, _, puoli = luu.partition(".")
        k = f"{osa.rstrip('0123456789')}.{puoli}"
        G[luu] = D @ kohd[k] if k in kohd else D
    for l, a in nollakohta(nimi, luut).items():                                            # sama ihminen seisoo suorassa: vakiokulma luuta kohti
        if l in G:
            G[l] = G[l] @ _rx(a)
    k = nollakohta(nimi, luut).get("lantio")
    if k:
        for l in ("root", "pelvis.L", "pelvis.R", "spine05"):
            G[l] = G[l] @ _akselin_ympari(np.array([[0, 0, 1.0]]), np.radians([k]))[0]
    k = None if ilman_nollakohtaa.pois or luut["head"]["paa"][1] < 1.45 else ASKELLEVEYS.get(nimi, ASKELLEVEYS.get(nimi.split("_")[0]))
    if k:                                                                                  # koko jalka lonkasta: polven ja nilkan liike ei muutu, pohja pysyy tasan
        u = np.clip(((r - 1) / b["fps"] - k[1]) / (k[2] - k[1]), 0, 1)
        k = k[0] * (1 - u * u * (3 - 2 * u))
        z = G["spine05"] @ np.array([0, 0, 1.0])
        z = z * [1, 0, 1]
        for p, m in (("L", 1), ("R", -1)):
            R = _akselin_ympari(z, np.radians(-m * k))
            for l in G:
                if l.startswith(("upperleg", "lowerleg")) and l.endswith(f".{p}"):
                    G[l] = R @ G[l]
    for p in "LR":
        k = nollakohta(nimi, luut).get(f"kammen.{p}")
        if k:                                                                              # ranne kiertyy niin kuin ihmisellä: puolet kyynärvarressa
            f0 = kammen(luut, p)[0]
            e0 = luut[f"wrist.{p}"]["paa"] - luut[f"lowerarm01.{p}"]["paa"]
            G[f"wrist.{p}"] = G[f"wrist.{p}"] @ _akselin_ympari(f0[None], np.radians([k]))[0]
            G[f"lowerarm02.{p}"] = G[f"lowerarm02.{p}"] @ _akselin_ympari(e0[None], np.radians([k * .5]))[0]
    if nollakohta(nimi, luut):                                                              # käsivarret roikkuvat hänen omien kylkiensä vieressä: hän on tallenteen ihmistä leveämpi, ja paita päällä. Sama kulma koko ajan, ylhäällä olevaan käteen ei kosketa
        z = G["spine05"] @ np.array([0, 0, 1.0])
        for p, m in (("L", 1), ("R", -1)):
            d = luut[f"lowerarm01.{p}"]["paa"] - luut[f"upperarm01.{p}"]["paa"]
            u = np.clip(-(G[f"upperarm01.{p}"] @ (d / np.linalg.norm(d)))[:, 1], 0, 1)
            for osa, k in (("upperarm", KYLKI[0]), ("lowerarm", KYLKI[1]), ("wrist", KYLKI[1])):
                R = _akselin_ympari(z, np.radians(m * k) * u)
                for l in G:
                    if l.startswith(osa) and l.endswith(f".{p}"):
                        G[l] = R @ G[l]
    # pehmennetään taitteita: välinikamat ja kiertyvä kyynärvarsi
    def puolivali(A, B, t=.5):
        U, _, Vt = np.linalg.svd(A * (1 - t) + B * t)
        return U @ Vt
    G["spine04"] = puolivali(G["spine05"], G["spine03"])
    G["neck01"] = puolivali(G["spine01"], G["neck02"])
    for p in "LR":
        G[f"clavicle.{p}"] = puolivali(G["spine01"], G[f"upperarm01.{p}"], OLKA[0])
        G[f"shoulder01.{p}"] = puolivali(G["spine01"], G[f"upperarm01.{p}"], OLKA[1])
    jalka_mh = np.linalg.norm(luut["upperleg01.L"]["paa"] - luut["lowerleg01.L"]["paa"]) + np.linalg.norm(luut["lowerleg01.L"]["paa"] - luut["foot.L"]["paa"])
    jalka_b = np.linalg.norm(P0[ix["LeftUpLeg"]] - P0[ix["LeftLeg"]]) + np.linalg.norm(P0[ix["LeftLeg"]] - P0[ix["LeftFoot"]])
    s = jalka_mh / jalka_b
    H = b["P"][i0, 0] * (1 - w[..., 0]) + b["P"][i0 + 1, 0] * w[..., 0]
    if lattialle:
        H = H - np.array([0, lattia(nimi, luut) / s, 0])
    jalat = {p: (b["P"][i0, ix[n]] * (1 - w[..., 0]) + b["P"][i0 + 1, ix[n]] * w[..., 0]) * s for p, n in (("L", "LeftFoot"), ("R", "RightFoot"))}
    return G, H.astype(np.float64) * s, jalat


_LATTIA = {}


def lattia(nimi, luut):
    """Kuinka paljon lantiota lasketaan, jotta liikkeen alin varvas on lattialla: mitataan kehon omista nivelistä siirron jälkeen."""
    av = (nimi, round(float(luut["head"]["paa"][1]), 4), ilman_nollakohtaa.pois)
    if av not in _LATTIA:
        n = len(lue_bvh(nimi)["R"])
        G, H, _ = siirra(nimi, luut, np.arange(1, n - 1, max(1, n // 250)), lattialle=False)
        P = nivelet(luut, G, H)
        y = np.minimum(P["toe2-1.L"][:, 1] - luut["toe2-1.L"]["paa"][1], P["toe2-1.R"][:, 1] - luut["toe2-1.R"]["paa"][1])
        _LATTIA[av] = float(np.percentile(y, 10))
    return _LATTIA[av]


def taydenna(luut, G, n):
    """Kaikkien luiden kierrot: ne, joille ei ole annettu kiertoa, seuraavat vanhempaansa. Ei muuta alkuperäistä G:tä."""
    T = {}
    for l, d in luut.items():
        T[l] = G[l] if l in G else (T[d["vanh"]] if d["vanh"] else np.tile(np.eye(3), (n, 1, 1)))
    return T


def nivelet(luut, G, lantio):
    """Nivelten paikat kierroista: {luu: P[n, 3]}. lantio = juuren paikka."""
    P, T = {}, taydenna(luut, G, len(lantio))
    for l, d in luut.items():
        q = d["vanh"]
        P[l] = lantio.copy() if q is None else P[q] + np.einsum("nij,j->ni", T[q], d["paa"] - luut[q]["paa"])
    return P


def askeleet(nimi):
    """Jalan kosketushetket (s) BVH:ssa: nilkan pystynopeus loppuu ja jalka on alhaalla."""
    b = lue_bvh(nimi)
    ix = {k: i for i, k in enumerate(b["nimet"])}
    out = []
    from numpy.lib.stride_tricks import sliding_window_view as sw
    for p, n in (("L", "LeftToeBase"), ("R", "RightToeBase")):
        X = b["P"][1:, ix[n]].astype(float)
        k = np.ones(9) / 9
        X = np.stack([np.convolve(X[:, i], k, "same") for i in range(3)], 1)
        v = np.linalg.norm(np.gradient(X, axis=0), axis=1) * b["fps"]
        raja = 0.22 * np.percentile(v, 90) + 1e-6
        paikallaan = v < raja
        for i in np.flatnonzero(paikallaan[1:] & ~paikallaan[:-1]):
            if paikallaan[i + 1:i + 13].mean() > .85:
                out.append((round((i + 2) / b["fps"], 3), p))
    return sorted(out)


if __name__ == "__main__":
    for m in MUODOT:
        k = lue_keho(m)
        luut, painot = lue_luusto(k["v"])
        print(m, "pituus", k["v"][:VARTALO_N, 1].max(), "luita", len(luut))
        lue_vaate(JUURI / "build/elokuva/vaate/shirts02_ccby/clothes/elvs_hooded_sweat_jacket1", k["v"], painot)
    print(sorted(set(re.sub(r"[-_].*", "", g) for g in k["ryhma"])))
    print([l for l in luut if not re.search(r"(finger|toe|oculi|oris|levator|tongue|jaw|eye|temporalis|orbicularis|risorius|metacarpal|special|breast)", l)])
    G, H, _ = siirra("05_02", luut, np.arange(1, 1000, 100))
    print(H[:3], askeleet("91_33")[:14])
