"""Kohtaus 1, "Jonon viimeinen" (0:00-0:53,4): kahdeksan otosta. Niko 27.12.2026 versiosta 3: joutsenet lähtevät vain kerran, leikkaus 0:21 jatkuvaksi, vielä enemmän rauhaa. Versiosta 2: "siinä tapahtuu nyt liikaa juttuja (...) musiikki on kuitenkin semirauhallinen (...) ensiksi vaan kuvata vähän yleismaisemaa, pidempää", ei jatkumoa, ilmeet eivät uskottavia, vesi reagoi aina kun jalka liikkuu.
Kesäpäivä. Poika kahlaa rannassa yksin, pysähtyy ja heittää kiven. Renkaiden perästä niemen takaa tulee joutsenperhe hänen luokseen. Kun laulu alkaa, perhe lipuu rantaa pitkin, ja hän lähtee kävelemään jonon viimeisenä, poikasen perässä.
Kun laulu sammuu, vesi syvenee, hän pysähtyy ja jono jatkaa. Poikanen katsoo kerran taakseen. Hän jää, ja lähtee kotiin päin.
Kolme tekoa: heittää, kävelee mukana, jää. Kävely on koko kohtauksessa samaa tallennetta 142_01 (seisoo, lähtee, kävelee, pysähtyy neljä kertaa). Yksi lähikuva, jossa hymy sammuu.
liike = (tallenne, [(musiikin hetki, tallenteen hetki)...]) tai ("kavely", [askelten hetket]) tai ("seiso", None); suunta asteina (90 = oikealle, 180 = järvelle, 0 = rantaan); paikka = jalkojen paikka hetkellä "ankkuri" (oletus otoksen alku); jatko = hetki, josta alkaen hän seisoo
katso = [(hetki, kohde)]: kohde (x, y, z) tai joutsenen numero; heijaste = [(hetki, teho)]: auringon heijastus vedestä; aurinko = (teho, kulma): lähikuvan pehmeämpi aurinko; poika=False: hän ei ole kuvassa; ajo = rajaus ison taulun yli [(hetki, keskikohta x, y, leveys)] taulun osina."""
import math

import otokset1 as O

V3 = O.VIISIKOT[2][1]                                                                    # viisi lyhyttä ääntä 15,5-16,1 = kiven viisi hyppyä; muille viisikoille ei tehdä mitään (Niko: balanssi)
IRTI = 6.72                                                                              # tallenteessa 111_33 käsi on nopein eli kivi irtoaa
_h = V3[0] - .335
HILJAA = 1.5
NIMI = [("KULLERVO", 74, 128, 26), ("II  Kullervon nuoruus", 25, 196, 5), ("Jean Sibelius, op. 7", 19, 232, 4)]
NIMI_AIKA = (-1.2, .2, 3.0, 4.4)
P1, P2, P3 = (-.32, .15), (1.62, .73), (2.80, 2.86)                                      # heittopaikka · otosten d ja e sauma · minne asti hän pääsee
SUURI = ((1.9, -14.5, 5.6), (-1.0, 6.0, 6.3), 25)                                       # avaus ja loppu: sama iso maisema
OTOKSET = {
    "a": dict(t=(-1.5, 8.5), liike=("142_01", [(-1.6, .02), (2.5, 1.95), (8.7, 8.15)]), suunta=266, paikka=(3.9, .75), kamera=SUURI, kourat=.3, koko=(1344, 2100), ruudut=[(0, 90, 30), (90, 241, 2)], ajo=[(-1.5, .5, .213, 1), (2.45, .5, .213, 1), (7.6, .47, .612, .78), (8.5, .47, .615, .775)]),
    "b": dict(t=(8.5, 14.4), rantaan=True, liike=("142_01", [(8.4, 7.85), (14.5, 13.95)]), suunta=268, paikka=P1, ankkuri=14.3, kamera=((3.4, 9.6, .80), (.75, .2, 1.30), 34), kourat=.3, koko=(1152, 768), ajo=[(8.5, .53, .51, .86), (14.4, .49, .50, .86)]),
    # yksi katkeamaton otos heitosta siihen, että joutsenet ovat hänen luonaan (Niko: leikkaus 0:21 ei ollut jatkuva)
    "c": dict(t=(14.4, 28.2), liike=("111_33", [(14.3, IRTI + 14.3 - _h), (20.4, IRTI + 20.4 - _h), (26.6, IRTI + 21.0 - _h)]), suunta=150, paikka=P1, vaihto=(17.3, 17.8), katso=[(18.0, 0, 1.8), (23.4, 1, 1.4)],
              palat=[dict(tallenne="111_33", ajat=[(14.3, IRTI + 14.3 - _h), (20.4, IRTI + 20.4 - _h)], oma=(10.2, 11.8), suorista=.05), dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 18.9), alku=19.1, li=.7, suunta=140, polvet=True, rauha=.15), dict(tallenne="23_04", ajat=[(25.25, .04), (25.95, .50), (26.5, .56), (28.4, .58)], alku=25.32, li=.2, suunta=165, oma=(.1, .8), kaarre=(25.2, 26.0), suorista=.05)],
              kamera=((1.15, -5.0, 2.15), (1.05, 3.5, 1.05), 27), kourat=.3, heitto=V3, joutsenet=True, koko=(1344, 896), ruudut=[(0, 72, 1), (72, 333, 2)], ajo=[(14.4, .50, .50, 1.0), (17.5, .50, .50, .98), (26.4, .47, .56, .72), (28.2, .50, .56, .70)]),
    "d": dict(t=(28.2, 33.1), liike=("142_01", [(28.1, 1.75), (33.2, 6.85)]), suunta=98, paikka=(.15, .54), katso=[(28.2, 1)], kasi=("R", "23_04", [(28.2, .57), (28.95, .04)], (28.55, 29.15)), kamera=((2.1, -9.6, 3.60), (1.6, 5.0, 2.55), 26), kourat=.3, joutsenet=True, koko=(1248, 832), ajo=[(28.2, .49, .52, .90), (33.1, .53, .54, .82)]),
    # yksi lähtö: hän kävelee mukana, vesi syvenee, hän pysähtyy ja jono jatkaa (Niko: "se 1 kerta riittää")
    "e": dict(t=(33.1, 40.1), liike=("142_01", [(33.0, 6.65), (38.4, 12.05), (42.0, 12.2)]), suunta=138, paikka=P2, vaihto=(37.2, 37.7), palat=[dict(tallenne="142_01", ajat=[(33.0, 6.65), (38.4, 12.05), (42.0, 12.2)], oma=(7.0, 11.0)), dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 38.4), alku=38.6, li=.5, suunta=145, polvet=True, rauha=.15)], katso=[(33.1, 1)], kamera=((6.6, -4.3, 1.75), (3.3, 3.4, .95), 26), kourat=.3, joutsenet=True, koko=(1728, 864), ajo=[(33.1, .395, .53, .61), (38.6, .49, .52, .60), (40.1, .50, .51, .62)]),
    # ainoa lähikuva: pettymys, joka tulee hiljaa. Hän katsoo joutsenten perään samaan suuntaan kuin otoksessa e, ja katse laskee, kun viulut hiljenevät 41,2 (oikea poika, Pexels 8411286)
    "f": dict(t=(40.1, 44.2), liike=("seiso", None), suunta=152, paikka=P3, katso=[(40.1, (4.6, 6.6, .7))], kamera=((5.188, 3.109, 1.05), (2.795, 2.93, 1.04), 125), kourat=.3, ilme=[(40.1, "haikea_nojaa", .3)], kynnys=.010, aurinko=(.85, 3), aurinko_az=42, heijaste=[(40.1, 14.0)], koko=(1152, 768), ajo=[(40.1, .51, .52, .90), (44.2, .50, .51, .84)]),
    "g": dict(t=(44.2, 49.0), rantaan=True, liike=("palat", None), suunta=150, katso=[(44.2, 1)],
              palat=[dict(tallenne="143_25", ajat=[(44.2, .36), (46.5, 2.62), (47.0, 2.82), (47.5, 2.9)], suunta=150, oma=(.5, 2.8), paikka=P3, polvet=True), dict(tallenne="143_25", ajat=[(47.3, .95), (48.05, .36), (49.2, .20)], alku=47.35, li=.25, suunta=150, oma=(.5, 2.8), polvet=True)],
               kamera=((8.6, 13.4, 2.50), (3.6, 6.0, .60), 42), kourat=.3, joutsenet=True, koko=(1536, 1024), ajo=[(44.2, .47, .53, .78), (47.3, .43, .47, .64), (49.0, .42, .46, .62)]),
    "h": dict(t=(49.0, 53.4), liike=("82_10", [(48.9, .02), (51.3, .60), (53.6, 2.90)]), suunta=60, paikka=P3, kamera=SUURI, kourat=.3, joutsenet=True, koko=(1344, 2100), ajo=[(49.0, .55, .612, .74), (53.4, .54, .60, .80)]),
    # kasvokoe, ei kuulu kohtaukseen: hymy syntyy, laantuu ja sammuu haikeudeksi
    "z": dict(t=(0.0, 10.0), liike=("seiso", None), suunta=150, paikka=(2.72, .62), katso=[(0.0, (6.0, 5.5, .7))], kamera=((4.35, 1.35, 1.16), (2.70, .66, 1.10), 62), kourat=.3, ilme=[(0.0, "toivo_hymy_syntyy", 1.0), (4.9, "sammuu_kaukaisuus", 2.4)]),
}
JARJESTYS = "abcdefgh"
MATKAT = (3.2, 5.8, 7.5, 8.55, 9.15)                                                      # kiven hyppyjen matkat (m): vesi jarruttaa, joten väli lyhenee joka hypyllä 2,6 - 1,7 - 1,05 - 0,6 (Niko 28.12.)

# Joutsenet (28.12.): loiske 15,5-16,1 houkuttelee perheen vasemmalta hänen luokseen. TULO = kunkin oma reitti, pysähdyspaikka on * -rivin piste 2,4-2,6 m hänestä (hän seisoo heiton jälkeen kohdassa (0, .5)) kylki viistossa ja pää häneen päin; säikähdys vie siitä kaarena oikealle.
# REITTI = yhteinen reitti pisteestä (3.10, 2.60) selälle: siinä perhe on taas jonossa emo, isä, poikanen, ja hän tulee viimeisenä
REITTI = [(3.10, 2.60), (3.75, 3.95), (4.40, 5.80), (5.20, 8.20), (6.20, 11.1), (7.40, 14.6), (8.70, 18.8), (9.70, 23.5)]
TULO = [[(-7.6, 4.6), (-5.2, 4.1), (-3.4, 3.9), (-1.8, 3.78), (-0.1, 3.62), (1.37, 3.13), (2.09, 2.55), (2.2, 1.9), (2.32, 1.59), (2.5, 1.56), (2.8, 1.72), (3.02, 2.14)],
        [(-8.4, 4.75), (-5.6, 4.2), (-4, 3.98), (-2.4, 3.9), (-1, 3.88), (-0.07, 3.65), (0.48, 3.27), (0.6, 2.77), (0.72, 2.65), (1.2, 2.43), (1.6, 2.42), (2.1, 2.45), (2.65, 2.42)],
        [(-8, 5.6), (-5.4, 5.1), (-3.7, 4.75), (-2.1, 4.52), (-0.5, 4.22), (0.62, 3.81), (1.22, 3.14), (1.31, 2.49), (1.43, 2.21), (1.82, 1.42), (2.2, 1.36), (2.55, 1.49), (2.86, 2.36)]]
SEIS = (7, 7, 7)                                                                         # monesko TULO-piste on pysähdyspaikka
JOUTSENET = {}
# matka metreinä: SAAPUU pysähdyspaikasta (miinus = vielä tulossa), KULKU yhteisen REITIN alusta. Emo ui edellä, poikanen viimeisenä
SAAPUU = [[(14, -6.35), (16.1, -5.8), (18.5, -4.15), (20.7, -2.4), (22.4, -1), (24.1, -0.17), (25.5, -0.01), (26.15, 0), (27.2, 0.39), (28.7, 1.42)],
          [(14, -7.35), (16.1, -6.75), (18.5, -4.85), (20.7, -2.88), (22.4, -1.2), (24.1, -0.17), (25.5, -0.01), (27.58, 0.02), (28.9, 0.7), (30.2, 1.5)],
          [(14, -7.35), (16.1, -6.7), (18.5, -4.9), (20.7, -3.05), (22.4, -1.45), (24.1, -0.17), (25.5, -0.01), (26.89, 0.02), (28.19, 1.14), (29.6, 2.38)]]
KULKU = [[(31.3, 2.48), (36, 5), (40.1, 6.95), (44.2, 8.75), (49, 11.45), (53.6, 15.45)],
         [(31.3, -0.24), (36, 2.12), (40.1, 3.99), (44.2, 5.79), (46.3, 6.44), (49, 8.49), (53.6, 12.49)],
         [(31.3, 1.11), (36, 3.6), (40.1, 5.47), (44.2, 7.27), (49, 9.97), (53.6, 13.97)]]
VALIT = (3.0, 0.0, 1.5)                                                                  # jono 40,1 alkaen: emo, poikanen, isä, matka poikasen edellä (sisältyy KULKU-lukuihin)
# poikanen kaartaa hiukan, kun se katsoo taakseen (hän vilkuttaa 44,2): poika jää sen oikealle puolelle taakse eikä pää vaihda puolta. Vartalon lisäkierto radiaaneina
KAARTO = [[(14.0, 0), (54.0, 0)], [(42.9, 0), (44.6, -.50), (47.1, -.50), (48.9, 0)], [(14.0, 0), (54.0, 0)]]
# kaula: + kurottaa häntä kohti (paisutus 22,4-23,2: isä on lähimpänä), - säpsähtää taakse 26,2
KUROTUS = [[(22.6, 0), (23.6, .25), (26.18, .25), (26.42, -.55), (27.2, -.30), (28.8, 0)], [(22.8, 0), (24.2, .45), (26.18, .45), (26.42, -.50), (27.2, -.30), (28.8, 0)], [(22.3, 0), (23.2, 1.0), (24.3, .60), (25.3, .70), (26.18, .70), (26.42, -.60), (27.2, -.30), (28.8, 0)]]


# haarapääskyt alun maisemassa: (siemen, [(hetki, x, y, z)]). Ensimmäinen laulava ele 8,5 Gis-E-D on niiden kaarros: syöksy, liuku pinnan yli, hipaisu pitkällä D:llä 9,8
LINNUT = {
    "a": [(1, [(4.6, -9.0, 9.0, 6.8), (5.6, -4.0, 7.5, 5.2), (6.5, 1.0, 6.0, 4.6), (7.5, 6.0, 7.5, 5.6), (8.5, 11.0, 11.0, 7.2)]), (3, [(4.9, -10.0, 10.0, 7.4), (6.0, -4.2, 9.0, 6.0), (7.0, .8, 7.5, 5.4), (8.0, 5.4, 9.5, 6.5), (8.6, 8.4, 11.5, 7.2)])],
    "b": [(1, [(8.45, 5.2, 3.6, 2.3), (9.2, 2.9, 3.2, .75), (9.8, 1.0, 3.0, .06), (10.5, -1.4, 3.1, .55), (11.3, -4.4, 3.8, 1.9), (12.2, -8.0, 5.2, 3.0)]), (2, [(8.75, 6.2, 2.9, 1.9), (9.6, 3.3, 2.4, .60), (10.4, .7, 2.1, .40), (11.2, -2.1, 2.4, 1.1), (12.0, -5.6, 3.2, 2.4)]), (6, [(11.4, -5.0, 1.8, 2.8), (12.4, -1.6, 2.2, 2.1), (13.4, 2.0, 2.8, 2.2), (14.4, 5.8, 4.2, 3.0)])],
}
# minne lintu katsoo: [(hetki alkaen, kohde)]; "poika" = pojan pää, None = eteen
KATSE = {"c": {0: [(14.0, None), (20.7, "poika"), (26.2, None)], 1: [(14.0, None), (21.1, "poika"), (26.3, None)], 2: [(14.0, None), (20.9, "poika"), (26.2, None)]}, "d": {0: [(26.0, "poika"), (26.42, None)], 1: [(26.0, "poika"), (26.5, None), (29.4, "poika"), (30.6, None)], 2: [(26.0, "poika"), (26.42, None)]}, "e": {1: [(31.0, None), (32.6, "poika"), (34.2, None)]}, "g": {1: [(44.0, None), (44.6, "poika"), (46.5, None)], 0: [(44.0, None)]}}


def _pchip(X, Y, x):
    """Monotoninen kuutiokäyrä (Fritsch-Carlson): ei ylity pisteiden välissä. Ilman scipyä, koska Blenderissä sitä ei ole."""
    import numpy as np
    X, Y, x = np.asarray(X, float), np.asarray(Y, float), np.clip(x, X[0], X[-1]); h, d = np.diff(X), np.diff(Y) / np.diff(X); m = np.zeros(len(X))
    if len(X) == 2: m[:] = d[0]
    else:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0; m[1:-1][ok] = ((w1 + w2)[ok]) / (w1[ok] / d[:-1][ok] + w2[ok] / d[1:][ok])
        m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(X, x, "right") - 1, 0, len(X) - 2); u = (x - X[i]) / h[i]; return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u * u) * Y[i + 1] + (u ** 3 - u * u) * h[i] * m[i + 1]


def _tasoita(x, s):
    import numpy as np
    r = int(4 * s); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); return np.convolve(np.pad(x, r, mode="edge"), k / k.sum(), "valid")


def _kulku(P):
    """Pehmeä rata. Suunta vauhdista, tai annetuista suunnista (asteet kuten pojalla), jolloin lintu voi pysähtyä eikä koskaan napsahda."""
    import numpy as np
    T = np.array([p[0] for p in P], float); g = np.arange(T[0], T[-1] + .02, .02); x, y = (_tasoita(_pchip(T, [p[i] for p in P], g), 8) for i in (1, 2)); vx, vy = np.gradient(x, .02), np.gradient(y, .02)
    if len(P[0]) > 3: su = _pchip(T, np.unwrap(np.radians([p[3] for p in P])), g); s = np.unwrap(np.arctan2(-np.sin(su), -np.cos(su)))
    else: s = np.unwrap(np.arctan2(-vx, vy)); ok = np.hypot(vx, vy) > .08; s = np.interp(g, g[ok], s[ok]) if ok.any() else s
    s = _tasoita(s, 10); return lambda t: (float(np.interp(t, g, x)), float(np.interp(t, g, y)), float(np.interp(t, g, s)))


_r = {}


def _jono(k):
    """Lintu k: oma tuloreitti ja sen jatkona yhteinen reitti. Suunta on reitin suunta, joten lintu ei liu'u sivuttain, ja kääntyminen on aina kaari."""
    import numpy as np
    X = np.array(TULO[k] + REITTI, float); u = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; g = np.arange(0, u[-1], .02); x, y = (_tasoita(_pchip(u, X[:, i], g), 9) for i in (0, 1)); l = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    a, b = np.interp([u[SEIS[k]], u[len(TULO[k])]], g, l); T = np.array([(t, a + m) for t, m in SAAPUU[k]] + [(t, b + m) for t, m in KULKU[k]], float); t = np.arange(T[0, 0], T[-1, 0], .02); s = _tasoita(_pchip(T[:, 0], T[:, 1], t), 12)
    su = _tasoita(np.unwrap(np.arctan2(-np.gradient(x), np.gradient(y))), 6); px, py, ps = (np.interp(s, l, v) for v in (x, y, su)); ps = _tasoita(ps, 6); Z = np.array(KAARTO[k], float); ps = ps + _tasoita(_pchip(Z[:, 0], Z[:, 1], t), 8); f = lambda q: (float(np.interp(q, t, px)), float(np.interp(q, t, py)), float(np.interp(q, t, ps)))
    K = np.array(KUROTUS[k], float); kv = _tasoita(_pchip(K[:, 0], K[:, 1], t), 3); f.kurotus = lambda q: float(np.interp(q, t, kv)); return f


def rata(o, k):
    if (o, k) not in _r: _r[o, k] = _kulku(JOUTSENET[o][k]) if o in JOUTSENET else _jono(k)
    return _r[o, k]


def pomput(o, irti):
    """Kiven viisi hyppyä niemeä kohti [(t, x, y)]."""
    u = math.radians(157); return [(t, irti[0] + math.sin(u) * m, irti[1] - math.cos(u) * m) for t, m in zip(V3, MATKAT)]
