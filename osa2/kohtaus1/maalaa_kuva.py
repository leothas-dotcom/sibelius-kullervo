"""Yksi renderöity kuva (raaka.jpg + ohjeet.npz) öljymaalaukseksi Halosen ja Edelfeltin tapaan: isot vedot taustassa, pienet kasvoissa ja käsissä. maalaa_kuva.py <kansio> <ulos.jpg>"""
import os
import sys
from pathlib import Path

import cv2
import numpy as np

J = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(J / "osa2/kohtaus1"), str(J / "osa2/koe")]
import maalari as MA
import taulu as T
from maalari import S_, hx, kohina, sumea

# (pituus, leveys, tiheys, sävyvaihtelu, maalin paksuus) 1440 pisteen leveydelle
V = {0: (44, 12, 1.0, .012, .35), 2: (24, 8.5, 1.3, .010, .45), 3: (12, 4, 1.6, .03, .4), 4: (34, 5.0, 1.7, .030, .55), 5: (17, 6.5, 1.8, .045, .85), 6: (22, 6.0, 2.2, .040, .90), 7: (12, 4.2, 2.8, .040, .80), 13: (13, 2.6, 2.8, .045, .60), 8: (5, 1.6, 2.8, .008, .22), 9: (17, 3.6, 2.8, .016, .60), 10: (15, 4.0, 2.2, .025, .55), 11: (8, 1.5, 2.8, .028, .5), 12: (8, 2.2, 2.8, .010, .5), 14: (7, 2.0, 2.8, .012, .5), 16: (7, 1.9, 2.8, .012, .50), 17: (5, 1.8, 2.8, .010, .55)}

LAHI_IHO, LAHI_TUKKA = (30, 10.5, 2.8, .020, .42), (24, 3.6, 2.8, .040, .60); LAHI_PAITA = (40, 9.0, 2.8, .030, .75); IHO = (.34, .90, .84, 6.5)               # kasvojen lähikuva: ihon ja tukan vedot; ihon muotokontrasti, puna, kelta ja valon puolen lämpö


def paletti(C, E):
    L = (C @ np.array([.30, .59, .11], np.float32))[..., None]; h = L + (C - L) * .92; h = .03 + .97 * np.clip(h, 0, 1.2) ** .90; m = (E == 8)[..., None]; h = np.where(m, h * np.array([1.02, .975, .985]), h)
    va = np.clip(1 - L / .40, 0, 1) ** 1.2 * np.where(np.isin(E, (0, 2, 3)), .40, .30)[..., None]; h = h * (1 - va) + va * np.array([.415, .420, .470]) * (.35 + 1.0 * L ** .5)      # varjo on viileää väriä, ei mustaa eikä violettia
    m = (E == 14)[..., None]; h = np.where(m, h * .70 + .30 * L ** .92 * np.array([.98, .97, .97]), h)      # poikanen: untuvan harmaa, vain aavistus lämpöä
    m = (E == 11)[..., None]; h = np.where(m, h * .74 + .26 * hx("#ecd9a0") * (.50 + .75 * L ** .6), h)
    m = (E == 9)[..., None]; ka_ = float(L[E == 9].mean()) if (E == 9).any() else .5; k = (L - ka_) * .80 + float(np.clip(.74 + .60 * (ka_ - .45), .68, .90)) + 1.0 * (L - cv2.GaussianBlur(L[..., 0], (0, 0), 9 * E.shape[1] / 1440)[..., None]) if (E == 9).any() else L; k = np.clip(k, .46, .97); h = np.where(m, k * (np.array([1.02, .985, .89]) * S_(k, .45, .85) + np.array([.97, .945, .90]) * (1 - S_(k, .45, .85))), h)      # paita: valossa kermaa, varjossa lämmintä harmaata, laskokset korostettuna
    m = (E == 4)[..., None]; y = np.linspace(0, 1, E.shape[0], dtype=np.float32)[:, None, None]; h = np.where(m, h * (1 + (np.array([1.035, 1.0, .93]) - 1) * S_(y, .60, 1.0)), h)      # matala vesi lämpimänä ruskeana
    va = S_(L, .60, .98) * (1 - .75 * np.isin(E, (0, 2, 4)))[..., None]; return np.clip(h * (1 + va * (np.array([1.03, 1.0, .92]) - 1)), 0, 1).astype(np.float32)


def tarkat(D, nimi, H, W):
    """Silmien (ripset mukana) ja huulten välin peitteet (kasvot.viivat) sekä silmien valopisteet: pehmeäreunaiset (silmät, suu, valopisteet). None, jos otoksessa ei ole kasvodataa."""
    f = D / f"{nimi}_viivat.npy"; R = np.load(f) if f.exists() else np.zeros((0, 4)); m = np.zeros((3, H, W), np.float32)
    if len(R) < 20 or R.shape[1] != 5: return None                                         # vanhat läpipiirretyt viivat eivät ole tätä tietoa
    mm = float(R[0, 3]); nak = lambda k: (R[R[:, 0] == k][:, 4] > .5).any()                 # nenän tai posken taakse jäävä silmä ja suu eivät piirry posken päälle (kasvot.viivat mittaa näkyvyyden)
    for q in R[R[:, 0] >= 3]:                                                              # siveltimen täplä heijastuksen kohdassa, luomen reunan leikkaamana
        if not nak(q[0] - 3): continue
        p, a = np.zeros((2, H, W), np.float32); cv2.fillPoly(a, (R[R[:, 0] == q[0] - 3][:, 1:3] * 16).round().astype(np.int32)[None], 1.0, cv2.LINE_AA, 4); cv2.ellipse(p, ((q[1] * 1.0, q[2] * 1.0), (max(1.8, 1.55 * q[3]), max(2.0, 1.9 * q[3])), 20), 1.0, -1, cv2.LINE_AA); m[2] = np.maximum(m[2], p * a * q[4])
    for k in (0, 1, 2):
        if not nak(k): continue
        q = R[R[:, 0] == k]; X = (q[:, 1:3] * 16).round().astype(np.int32)[None]
        if k < 2: cv2.fillPoly(m[0], X, 1.0, cv2.LINE_AA, 4); cv2.polylines(m[0], X, True, 1.0, max(1, int(round(3.4 * mm))), cv2.LINE_AA, 4)
        else: cv2.fillPoly(m[1], X, 1.0, cv2.LINE_AA, 4); cv2.polylines(m[1], X, True, .9, max(1, int(round(1.6 * mm))), cv2.LINE_AA, 4)
    return [cv2.GaussianBlur(np.clip(x, 0, 1), (0, 0), s)[..., None] for x, s in zip(m, (max(.6, .7 * mm), max(.6, .7 * mm), max(.45, .5 * mm)))] + [mm]


def lapsen_iho(P, E):
    """Ihon väri lähikuvassa pohjoisen lapsen ihoksi (Ankerin lapsimuotokuvat: otsa L 75-78, a 2-7, b 13-21, poski a 7-26). Renderin iho on ihokuvan ja ilta-auringon takia vähän oranssimpi. Poskien ja nenän puna jää, huulet rauhoittuvat, ja kasvojen muoto (posket, hymypoimut, silmäkulmat) piirtyy vahvemmin, koska vedot pehmentävät sitä."""
    q = cv2.cvtColor(P.astype(np.float32), cv2.COLOR_RGB2LAB); L, a, b = q[..., 0], q[..., 1], q[..., 2]; k = S_(L, 25, 50); m = (E == 8).astype(np.float32); s = 30 * E.shape[1] / 1440; La = cv2.GaussianBlur(L * m, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3); L2 = L - 2.0 + IHO[0] * np.clip(L - La, -14, 10) * k
    va = S_(L, 66, 90); a2 = a * IHO[1]; a2 = np.where(a2 > 20, 20 + (a2 - 20) * .60, a2) + IHO[3] * va; b2 = b * IHO[2] * (1 - .24 * va); q = np.stack([L2, a + (a2 - a) * k, b + (b2 - b) * k], -1).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None] * (E == 8)[..., None]; return (P * (1 - m) + m * np.clip(cv2.cvtColor(q, cv2.COLOR_LAB2RGB), 0, 1)).astype(np.float32)


def yksinkerta(P, E, sk, lovi):
    """Lähikuvan pää maalaukseksi ennen vetoja (28.12.2026, Schjerfbeck ja Gallen-Kallela): ihon pienet varjostukset sulavat isoiksi muodoiksi (reunat säilyvät), ja tukka on muutama vaalea ja tumma alue eikä yksittäisiä hiuksia ja päänahan rakoja."""
    iho = (E == 8).astype(np.float32); d = max(5, int(9 * sk) | 1); Q = P.astype(np.float32)
    for _ in range(3): Q = cv2.bilateralFilter(Q, d, .065, 5.0 * sk)
    Ls = (Q @ np.array([.30, .59, .11], np.float32))[..., None]; va = np.clip((.34 - Ls) / .22, 0, 1); Q = Q * (1 - va) + va * (np.array([.43, .275, .215], np.float32) * (.62 + 1.1 * Ls)); m = cv2.GaussianBlur(iho, (0, 0), .8)[..., None] * iho[..., None]; Q = P * (1 - m) + Q * m; tu = (E == 11).astype(np.float32); ti = cv2.GaussianBlur(tu, (0, 0), 9 * sk); Lq = P @ np.array([.30, .59, .11], np.float32); ho = (E == 8) & (ti > .50)      # vain päänahan raot tukan sisällä: tukan reunassa iho saa näkyä hiusten välistä, muuten tukasta tulee lakki
    pa = (E == 9).astype(np.float32)
    if pa.sum() > 50:                                                                     # paidan poimut selvemmin (isot vedot tasoittaisivat ne); sisäpuoli halkiossa ja kauluksen alla on lämmin varjo eikä musta lovi
        g = np.array([.30, .59, .11], np.float32); po = .66 * float(np.median((Q @ g)[E == 9])); Lp = Q @ g; ala = po * 1.02; Q = np.where((pa > 0)[..., None] & (Lp < ala)[..., None] & ~lovi[..., None], (ala + .38 * (Lp - ala))[..., None] * np.array([1.055, 1.0, .925], np.float32), Q).astype(np.float32); Q = np.where(lovi[..., None], np.array([1.12, .97, .80], np.float32) * po, Q).astype(np.float32); La = Q @ g; w = pa * ~lovi; a, b = (cv2.GaussianBlur(La * w, (0, 0), s) / np.maximum(cv2.GaussianBlur(w, (0, 0), s), 1e-3) for s in (3 * sk, 30 * sk)); k = 1 + np.clip(.8 * (a - b), -.13, .04) / np.maximum(La, .1); Q = np.where((w > 0)[..., None], Q * (1 + (k[..., None] - 1) * np.array([1.08, 1.0, .86], np.float32)), Q).astype(np.float32)
    if tu.sum() < 50: return Q, ho
    p = np.clip(tu, 0, 1); a, b = (cv2.GaussianBlur(Q * p[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(p, (0, 0), s), 1e-3)[..., None] for s in (5 * sk, 34 * sk)); L = lambda x: (x @ np.array([.30, .59, .11], np.float32))[..., None]; iso = b * 1.04 + (a - b) * 1.15; Li = L(iso); iso = .52 * iso + .48 * Li * np.array([1.12, .972, .79], np.float32); hi = np.clip(L(Q) - L(a), -.05, .08); t = ((E == 11) | ho)[..., None]; w = iho * np.clip((ti - .06) / .22, 0, 1) * np.clip((float(np.median(L(Q)[E == 8])) - .06 - L(Q)[..., 0]) / .12, 0, 1) * .75; Q = Q * (1 - w[..., None]) + w[..., None] * b * .92; return np.where(t, iso + hi, Q).astype(np.float32), ho


def hiusraja(E, sk):
    """Lähikuvassa ihon ja tukan raja on yksi pehmeästi kulkeva viiva eikä yksittäisten hiusten pilkkuja (28.12.2026): enemmistö muutaman pisteen matkalta."""
    a, b = (cv2.GaussianBlur((E == k).astype(np.float32), (0, 0), 3.0 * sk) for k in (11, 8)); return np.where(np.isin(E, (8, 11)), np.where(a > .8 * b, 11, 8), E).astype(E.dtype)


def kilpikaarna(P, E, sk):
    """Lähikuvan etualalla iso männyn runko on kilpikaarnaa eikä sileä pylväs (28.12.2026): pitkänomaiset levyt, joiden välissä on tummat halkeamat, ja levyt kapenevat rungon reunaa kohti. Paikallaan pysyvä kamera, joten kuvio on kiinni kuvassa ja sama joka ruudussa."""
    m = E == 6; H, W = E.shape; y = np.arange(H, dtype=np.float32); r = m.any(1); x0 = np.where(r, m.argmax(1), W); q = np.polyfit(y[r], x0[r], 1) if r.sum() > 20 else (0, W); xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), y); u = xx - (q[0] * yy + q[1]); R = 720 * sk; k = np.arccos(np.clip(1 - np.maximum(u, 0) / R, -1, 1)) * 6.6; g = np.random.default_rng(31)
    ko = lambda a, b, n: cv2.resize(g.normal(0, 1, (int(H / (a * sk)) + 2, int(W / (b * sk)) + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * n
    k = k + ko(60, 60, .13) + ko(22, 22, .05); l = yy / (265 * sk) + ko(70, 50, .16) + ko(20, 26, .045); ki, li = np.floor(k).astype(int), np.floor(l).astype(int); F = np.full((2, H, W), 9.0, np.float32); nro = np.zeros((H, W), int); S = g.random((40, 40, 3))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            c = S[(ki + a) % 40, (li + b) % 40]; d = np.hypot(ki + a + .15 + .7 * c[..., 0] - k, (li + b + .1 + .8 * c[..., 1] - l) * 1.25); e = d < F[0]; F[1] = np.where(e, F[0], np.minimum(F[1], d)); nro = np.where(e, ((ki + a) % 40) * 40 + (li + b) % 40, nro); F[0] = np.where(e, d, F[0])
    z = (F[1] - F[0]).astype(np.float32); le = .16 + ko(90, 70, .06); rako = (1 - S_(z / np.clip(le, .05, .34), .05, 1.0)) * np.clip(.80 + ko(80, 60, .22), .25, 1); valo = S_(z, .10, .24) * (1 - S_(z, .24, .50)); lev = (S[..., 2].ravel()[nro] - .5).astype(np.float32); hil = ko(9, 34, .035); f = 1 + .12 * lev + .10 * valo - .44 * rako + hil + ko(40, 12, .035); vari = 1 + (lev[..., None] * np.array([.05, 0, -.05]) + rako[..., None] * np.array([.02, -.02, -.02])); w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None] * m[..., None]
    return np.clip(P * (1 - w) + w * P * f[..., None] * vari, 0, 1).astype(np.float32)


def ilmassa(P, E, sk):
    """Lähikuvassa hahmo on samassa ilmassa kuin maisema (28.12.2026): ympäristön väri heijastuu varjon puolelle ja aavistuksen kaikkialle, ja vain valon puoli jää lämpimäksi. Ilman tätä päivänvalossa poika näytti maiseman päälle liimatulta."""
    h_ = np.isin(E, T.HAHMO); m = (~h_).astype(np.float32); s = 110 * sk; p = 1 / 4; k = cv2.resize(P * m[..., None], None, fx=p, fy=p, interpolation=cv2.INTER_AREA); w = cv2.resize(m, None, fx=p, fy=p, interpolation=cv2.INTER_AREA); y = cv2.GaussianBlur(k, (0, 0), s * p) / np.maximum(cv2.GaussianBlur(w, (0, 0), s * p), 1e-3)[..., None]; y = cv2.resize(y, (E.shape[1], E.shape[0]), interpolation=cv2.INTER_LINEAR)
    g = np.array([.30, .59, .11], np.float32); L, Ly = (P @ g)[..., None], (y @ g)[..., None]; ka = float(np.median(L[h_])) if h_.any() else .5; a = (.06 + .22 * (1 - S_(L, ka - .22, ka + .16))) * h_[..., None]; return np.clip(P * (1 - a) + a * (y / np.maximum(Ly, .05)) * L, 0, 1).astype(np.float32)


# Siveltimet aineittain. Mitattu kahdestatoista viitemaalauksesta 28.12.2026 (tutkimus/suomalaisuus_valo_teemat.md, "Siveltimenvedot"): niitty on lyhyitä läiskiä sekaisin, vesi vaakaa, runko pitkää pystyä, lehdet pieniä täpliä, kivi muodon mukaan. Pitkä ohut korsi vain aivan lähellä.
# Kolme kierrosta: (puolipituus, puolileveys, värin pehmennys, peitto, tiheys, suunnan hajonta rad, vaakavetojen osuus). kaksi = sävyero siveltimen reunojen välillä, vaihtelu = sävyn arvonta suhteessa V-taulukkoon
SIVEL = dict(
    niitty=dict(vedot=((19, 11, 10.0, .95, 1, .55, .55), (10, 5.8, 5.5, .86, 1, .75, .50), (16, 1.4, 1.0, .70, "lahi", .32, 0)), kaksi=.14, vaihtelu=1.15),
    lehdet=dict(vedot=((17, 10, 5.0, .92, 1, .8, .2), (8.5, 4.6, 1.8, .85, 1, 1.0, .1), (5.5, 2.4, .9, .80, 1, 1.0, 0)), kaksi=.20, vaihtelu=1.1),
    havu=dict(vedot=((21, 10.5, 6.0, .92, 1, .35, 0), (11, 5.0, 2.4, .80, 1, .5, 0), (8, 2.0, 1.0, .70, .6, .5, 0)), kaksi=.18, vaihtelu=.9),
    runko=dict(vedot=((40, 9.5, 4.0, .92, 1, .07, 0), (27, 5.5, 1.8, .80, 1, .10, 0), (15, 1.8, .9, .70, .35, .12, 0)), kaksi=.17, vaihtelu=.9),
    kivi=dict(vedot=((27, 10.5, 3.5, .92, 1, .22, 0), (16, 6.0, 1.6, .85, 1, .30, 0), (9, 2.4, .9, .75, .7, .3, 0)), kaksi=.17, vaihtelu=.9),
    vesi=dict(vedot=((23, 7.0, 2.4, .92, 1, .15, 0), (15, 5.0, 1.4, .88, 1, .20, 0), (9, 2.8, .9, .85, 1, .22, 0)), kaksi=.10, vaihtelu=1.0),
    hiekka=dict(vedot=((62, 21, 4.5, .92, 1, .12, 0), (36, 12, 2.2, .84, 1, .20, 0), (15, 5.0, 1.0, .72, .45, .26, 0)), kaksi=.07, vaihtelu=.55),
    vesikasvi=dict(vedot=((20, 9, 1.4, .92, 1, .10, 0), (13, 5.5, .8, .86, 1, .14, 0), (7, 2.4, .6, .78, .6, .2, 0)), kaksi=.10, vaihtelu=.6),
    syvyys=dict(vedot=((62, 22, 7.0, .80, 1, .10, 0), (38, 13, 4.0, .50, 1, .16, 0), (16, 6, 2.5, .30, .3, .2, 0)), kaksi=.03, vaihtelu=1.2),
    taivas=dict(vedot=((46, 17, 5.0, .75, 1, .45, 0), (28, 10, 3.0, .45, 1, .55, 0), (12, 5, 2.0, .30, .3, .5, 0)), kaksi=.035, vaihtelu=1.5))


def maalaa(D, nimi="raaka", ohjeet="ohjeet", lisa=None, savy=None, yks_raja=None, synty=None, t=0.0, savytys=None, valo=None, pinnat=None, mitta=None, vedot=None):
    """Taulu yhdestä ruudusta. Vetojen paikat ja arvonnat ovat samat joka ruudussa, joten lepäävä kuva ei elä. savy(x, y, e, r) -> lisävalo vedoille, lisa(im, hg, B, E, K) -> renkaat ja kivi vetojen päälle."""
    C = cv2.imread(str(D / f"{nimi}.jpg"))[..., ::-1].astype(np.float32) / 255; d = np.load(D / f"{ohjeet}.npz"); E = d["esi"].astype(np.int32); lahi = (E == 8).mean() > .025 or ((E == 6).mean() > .20 and (D / f"{nimi}_viivat.npy").exists() and float(np.load(D / "kamera.npz")["mm"]) > 60); k = cv2.morphologyEx((E == 11).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); E[(k > 0) & (E == 8) & (not lahi)] = 11      # kaukaa päänahka on tukkaa, lähikuvassa hiukset saavat harveta otsalle
    H, W = E.shape; sk = W / 1440; ka = np.load(D / "kamera.npz"); _, oi, yl, _ = T.kanta((ka["p"], ka["k"], ka["mm"])); MA.kamera = lambda: (oi, yl); K, B = MA.kangas(H, W, sk), MA.harjakset(); A = MA.suunnat(np.where(E == 14, 12, E), d["nor"].astype(np.float32) / 127, d["suu"].astype(np.float32) / 127, sk); P = paletti(C, E); P = P if valo is None else valo(P, C, E, d["nor"].astype(np.float32) / 127); P = P if savytys is None else np.clip(savytys(P, E), 0, 1).astype(np.float32); ta = tarkat(D, nimi, H, W) if lahi else None; puu = ta is not None and (E == 6).mean() > .20; P = kilpikaarna(P, E, sk) if puu and valo is None else P; P0 = P if ta is None else lapsen_iho(P, E); P0 = np.where((E == 8)[..., None], np.clip(P0 * np.array([1.13, 1.05, .99], np.float32), 0, 1), P0).astype(np.float32) if puu else P0
    P = P0
    if ta is not None: P0 = P = ilmassa(P0, E, sk); E = hiusraja(E, sk); lovi = cv2.morphologyEx(((E == 9) & (C @ np.array([.30, .59, .11], np.float32) < .36 * float(np.median((C @ np.array([.30, .59, .11], np.float32))[E == 9]) if (E == 9).any() else 0))).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0; lovi = cv2.dilate(lovi.astype(np.uint8), np.ones((3, 3), np.uint8)) * (E == 9) > 0; P, ho = yksinkerta(P0, E, sk, lovi); E = np.where(ho, 11, E); A = np.where(ho, cv2.blur(A.astype(np.float32), (9, 9)), A)
    R = None if synty is None else synty(E, H, W); pellava = hx("#b59c7a") * (.80 + .34 * K)[..., None]
    di = cv2.distanceTransform((np.abs(cv2.Laplacian(E.astype(np.float32), cv2.CV_32F)) < .5).astype(np.uint8), cv2.DIST_L2, 3); r0 = np.random.default_rng(12); Pg = cv2.GaussianBlur(P, (0, 0), 1.6 * sk); yks = sumea(np.abs(P - cv2.GaussianBlur(P, (0, 0), 6 * sk)).mean(-1), 3 * sk); yks = yks / (yks_raja or np.percentile(yks, 97) + 1e-6)
    lin = hx("#a98f6f"); im = (sumea(P, 2.0 * sk) * .93 + lin * .07).astype(np.float32); im = im if R is None else (lambda m: (im * m + pellava * (1 - m)).astype(np.float32))(S_(t - R - .10, 0, .30)[..., None] * .95); hg = np.zeros((H, W), np.float32); TT = np.zeros((20, 5), np.float32)
    for q, a in {**V, **(vedot or {})}.items(): TT[q] = a                                 # vedot = oman otoksen sivellin aineittain (läheltä kuvatussa vaatteessa isot vedot)
    if ta is not None:                                                                    # lähikuva: poski, otsa ja kaula näkyvillä siveltimenvedoilla kuin muu taulu, mutta vedot pienenevät ja renderin piirto säilyy siellä, missä kasvossa on muotoa (kulmat, luomet, nenä, huulet, hymypoimut)
        TT[8], TT[11], TT[9] = LAHI_IHO, LAHI_TUKKA, LAHI_PAITA; d8 = np.abs(P - cv2.GaussianBlur(P, (0, 0), 14 * sk)).mean(-1) * (E == 8); d8 = np.clip(sumea(d8.astype(np.float32), 4 * sk) / .020 - .15, 0, 1)
    hm = np.isin(E, (*T.HAHMO, 12, 14)); tark = np.exp(-(cv2.distanceTransform((~hm).astype(np.uint8), cv2.DIST_L2, 3) / (.15 * W)) ** 2).astype(np.float32) if hm.sum() > 40 else np.full((H, W), .45, np.float32)      # katseen paikka (Niko 28.12.2026, vanhojen mestarien tapa): hahmon ja sen, mitä hän tekee, ympärillä on yksityiskohtia, kauempana leveää ja suttuista
    if mitta is not None: tark = np.maximum(tark, .55 * S_(mitta, 1.0, 2.2).astype(np.float32))
    PI = []
    for ryhma, ni, alue in (pinnat or []):                                                # (numerot, sivellin, alue tai None)
        mk = (np.isin(E, ryhma) & (True if alue is None else alue)).astype(np.uint8); mk = (cv2.morphologyEx(mk, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(7 * sk) + 1,) * 2)) if ni == "runko" else mk).astype(np.float32)      # tikku ja lauta eivät ole runkoja
        if mk.sum() > 300: PI.append((SIVEL[ni], mk > 0, [cv2.GaussianBlur(P * mk[..., None], (0, 0), k[2] * sk) / np.maximum(cv2.GaussianBlur(mk, (0, 0), k[2] * sk), 1e-3)[..., None] for k in SIVEL[ni]["vedot"]]))
    jar = np.zeros(20); jar[T.JARJ] = np.arange(len(T.JARJ))
    for ker, (n, ko) in enumerate(((.05, 1.7), (.11, 1.0), (.20, .58))):                    # iso, keski, pieni: pienet vedot vain sinne, missä kuvassa on yksityiskohtia
        N = int(n * 1440 * 960); x, y = r0.uniform(1, W - 2, N), r0.uniform(1, H - 2, N); u, g = r0.random((N, 6)), r0.normal(0, 1, (N, 7)); xi, yi = x.astype(int), y.astype(int); e = E[yi, xi]; p = TT[e]; hahmo = np.isin(e, (*T.HAHMO, 12, 14))
        ok = u[:, 0] < p[:, 2] / 2.8 * (1 if ker < 2 else np.clip(.15 + yks[yi, xi] * 1.3 + .5 * hahmo, 0, 1)); ok = ok if R is None else ok & (R[yi, xi] + .22 * (u[:, 5] - .4) < t); x, y, xi, yi, e, p, u, g = (q[ok] for q in (x, y, xi, yi, e, p, u, g)); m = len(x)
        L = p[:, 0] * sk * ko * (.7 + .6 * u[:, 1]); w = np.minimum(p[:, 1] * sk * ko * (.75 + .5 * u[:, 2]), di[yi, xi] * .9 + .9 * sk); L = L * np.clip(1.25 - .7 * yks[yi, xi], .45, 1.2); pi_ = 1.0 if ta is None else np.where(e == 8, np.clip(1.1 - .95 * d8[yi, xi], .22, 1), 1.0); L, w = L * pi_, w * pi_; L = np.where(np.isin(e, (8, 9, 10, 12, 14, 16, 17)), np.minimum(L, di[yi, xi] * 1.6 + 2.5 * sk), L); an = A[yi, xi] + .13 * g[:, 0] + np.where(u[:, 3] > .5, 0, np.pi)
        pk, ha, kaksi, vk = np.full(m, .90), np.ones(m), np.zeros(m), []
        for si_, mk_, B_ in PI:
            q = mk_[yi, xi] & (True if ta is None else (e != 6)); a_, b_, _, pe, ti, hj, va_ = si_["vedot"][ker]; mi = np.ones(q.sum()) if mitta is None else np.clip(mitta[yi[q], xi[q]], .50, 1.35); uq, gq = u[q], g[q]
            if ti == "lahi": ti = np.clip((mitta[yi[q], xi[q]] - 1.5) * .08, 0, .08) if mitta is not None else 0.0; mi = np.clip(mi * 1.2, .8, 1.9)
            L[q] = a_ * sk * mi * (.65 + .7 * uq[:, 1]); w[q] = np.maximum(np.minimum(b_ * sk * np.sqrt(mi) * (.7 + .6 * uq[:, 2]), di[yi[q], xi[q]] * .9 + .9 * sk), .8); pk[q] = pe * (uq[:, 4] < ti); ha[q] = si_["vaihtelu"] * (.6 if ker == 0 else 1); kaksi[q] = si_["kaksi"]
            an[q] = np.where((uq[:, 5] * 7.31) % 1 < va_, .12 * gq[:, 6], A[yi[q], xi[q]]) + hj * gq[:, 0] + np.where(uq[:, 3] > .5, 0, np.pi); vk.append((q, B_[ker][yi[q], xi[q]]))
        tf = np.where(np.isin(e, (*T.HAHMO, 12, 14)), 1.0, tark[yi, xi]); su_ = 1 + .50 * (1 - tf); L, w = L * su_, np.minimum(w * su_, di[yi, xi] * .9 + .9 * sk).clip(.8); pk = pk * (1 if ker < 2 else u[:, 4] < .20 + .85 * tf)
        U = MA.ulottuvuus(E, x.astype(np.float32), y.astype(np.float32), an.astype(np.float32), L.astype(np.float32), e.astype(np.int64)); c = Pg[yi, xi] * .6 + P[yi, xi] * .4
        for (q, cc), (_, _, B_) in zip(vk, PI): ks = (.60 * (1 - tf[q]) * (ker > 0))[:, None]; c[q] = cc * (1 - ks) + ks * B_[0][yi[q], xi[q]]
        c = c + (p[:, 3] * ha)[:, None] * (.8 * g[:, 1:2] + .35 * g[:, 2:5])
        if savy is not None: c = c + savy(x, y, e, u[:, 4])
        o = np.argsort(jar[e], kind="stable"); S = np.column_stack([x, y, an, U[:, 0], U[:, 1], w, .06 * g[:, 5] * L, np.clip(c, 0, 1), pk, p[:, 4], np.floor(u[:, 5] * 9973) + np.where(kaksi > 0, np.clip(.5 + kaksi / 1.6 * np.where(u[:, 0] * 97 % 1 < .5, -1, 1) * (.5 + u[:, 1]), .02, .98), 0)]).astype(np.float32)[o]; MA.maalaa(im, hg, S, B)
    m = sumea((E == 8).astype(np.float32), .8 * sk)[..., None] * ((.70 if ta is None else .04 + .50 * d8[..., None]) if lahi else .55) * (1.0 if R is None else (R < t)[..., None]); m = m if ta is None else np.maximum(m, .20 * cv2.GaussianBlur((E == 9).astype(np.float32), (0, 0), .8)[..., None]); m = np.maximum(m, .45 * (E == 6)[..., None]) if puu else m; m = np.maximum(m, .50 * sumea(np.isin(E, (16, 17)).astype(np.float32), .8 * sk)[..., None]); im = (im * (1 - m) + m * P).astype(np.float32)                    # kasvojen ja käsien piirteet säilyvät; kun silmät ja suu tunnetaan, sileä iho on maalattua ja tarkkuus jää piirteisiin
    if ta is not None:                                                                    # silmät ja huulten väli tarkkoina: katse kantaa ilmeen. Mustuainen syvenee, iiris jää vaaleaksi, valopiste on siveltimen täplä, suun sisus on tummanpunainen eikä musta
        mm = ta[3]; Lu = (C @ np.array([.30, .59, .11], np.float32))[..., None]; iho = (E == 8)[..., None]; si, su = ta[0] * iho * .92, ta[1] * iho * .85; r_ = max(1, int(round(.45 * mm))); tu_ = cv2.GaussianBlur(cv2.erode(P0, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1,) * 2)), (0, 0), max(.6, .35 * mm)); la_ = cv2.GaussianBlur(P0, (0, 0), 4.5 * mm); Lt, Ll = (tu_ @ np.array([.30, .59, .11], np.float32))[..., None], (la_ @ np.array([.30, .59, .11], np.float32))[..., None]; va = np.clip((Ll - Lt - .10) / .22, 0, 1)
        Q = cv2.GaussianBlur(P0, (0, 0), max(.5, .28 * mm)); Q = np.minimum(Q, la_ * 1.02 + .02); Q = Q * (1 - .75 * va) + .75 * va * np.minimum(Q, tu_ * np.array([.80, .70, .66])); im = im * (1 - si) + si * Q; va = np.clip(ta[2], 0, 1) * .22; im = im * (1 - va) + va * np.array([.80, .84, .86])      # ripsiviiva yhtenä tummana vetona, silmänvalkuainen ihon sävyssä, iiris rauhallinen ja valopiste vain aavistus
        im = (im * (1 - su) + su * np.maximum(P * np.array([1.0, .97, .94]), np.array([.325, .135, .115]) + .9 * P * np.array([.9, .55, .50]) * np.clip(1 - Lu / .30, 0, 1))).astype(np.float32); hg = hg * (1 - .8 * np.maximum(si, su)[..., 0])
    if ta is not None:                                                                    # ääriviiva ei ole saksilla leikattu: hahmon reuna sulaa parin pisteen matkalla taustaan
        h_ = np.isin(E, (8, 9, 11)).astype(np.float32); re = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(h_, (0, 0), 1.0), cv2.CV_32F)), (0, 0), 1.6 * sk); re = np.clip(re / (re.max() + 1e-6) * 2.2, 0, 1)[..., None]; im = (im * (1 - re) + re * cv2.GaussianBlur(im, (0, 0), 1.7 * sk)).astype(np.float32)
    if ta is not None:                                                                    # tukan reunassa näkyvät oikeat hiusten latvat, ei vedon suora reuna
        tu = cv2.morphologyEx((E == 11).astype(np.float32), cv2.MORPH_CLOSE, np.ones((int(7 * sk) | 1,) * 2, np.uint8)); re = cv2.GaussianBlur(cv2.morphologyEx(tu, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), (0, 0), 3.2 * sk); re = np.clip(re * 5.0, 0, .85)[..., None]; re = np.maximum(re, .9 * cv2.GaussianBlur(lovi.astype(np.float32), (0, 0), 1.6 * sk)[..., None]); im = (im * (1 - re) + re * cv2.GaussianBlur(.75 * P + .25 * np.where(lovi[..., None], P, P0), (0, 0), 1.1 * sk)).astype(np.float32)
    if lisa is not None: im = lisa(im, hg, B, E, R)
    hk = hg + .20 * K * (1 - .4 * np.clip(hg, 0, 1)); hk = sumea(hk.astype(np.float32), .8 * sk); v = (cv2.Sobel(hk, cv2.CV_32F, 1, 0, ksize=3) * .62 + cv2.Sobel(hk, cv2.CV_32F, 0, 1, ksize=3) * .78) * .12; im = im * (1 + np.clip(v, -.2, .22))[..., None]; return np.clip(im, 0, 1)


if __name__ == "__main__":
    a = maalaa(Path(sys.argv[1])); cv2.imwrite(sys.argv[2], (a[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
