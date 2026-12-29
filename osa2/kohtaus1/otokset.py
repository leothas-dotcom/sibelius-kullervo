"""Kohtaus 1, "Jonon viimeinen" (0:00-0:53,4): kahdeksan otosta. Niko 27.12.2026 versiosta 3: joutsenet lähtevät vain kerran, leikkaus 0:21 jatkuvaksi, vielä enemmän rauhaa. Versiosta 2: "siinä tapahtuu nyt liikaa juttuja (...) musiikki on kuitenkin semirauhallinen (...) ensiksi vaan kuvata vähän yleismaisemaa, pidempää", ei jatkumoa, ilmeet eivät uskottavia, vesi reagoi aina kun jalka liikkuu.
Kesäpäivä. Poika kahlaa rannassa yksin, pysähtyy ja heittää kiven. Renkaiden perästä niemen takaa tulee joutsenperhe hänen luokseen. Kun laulu alkaa, perhe lipuu rantaa pitkin, ja hän lähtee kävelemään jonon viimeisenä, poikasen perässä.
Kun laulu sammuu, vesi syvenee, hän pysähtyy ja jono jatkaa. Poikanen katsoo kerran taakseen. Hän jää, ja lähtee kotiin päin.
Kolme tekoa: heittää, kävelee mukana, jää. Kävely on koko kohtauksessa samaa tallennetta 142_01 (seisoo, lähtee, kävelee, pysähtyy neljä kertaa). Yksi lähikuva, jossa hymy sammuu.
liike = (tallenne, [(musiikin hetki, tallenteen hetki)...]) tai ("kavely", [askelten hetket]) tai ("seiso", None); suunta asteina (90 = oikealle, 180 = järvelle, 0 = rantaan); paikka = jalkojen paikka hetkellä "ankkuri" (oletus otoksen alku); jatko = hetki, josta alkaen hän seisoo
katso = [(hetki, kohde)]: kohde (x, y, z) tai joutsenen numero; heijaste = [(hetki, teho)]: auringon heijastus vedestä; aurinko = (teho, kulma): lähikuvan pehmeämpi aurinko; poika=False: hän ei ole kuvassa; ajo = rajaus ison taulun yli [(hetki, keskikohta x, y, leveys)] taulun osina."""
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "musiikki"))
from cuet import cue, ruutu                                                                      # kaikki ajat musiikista: cuet.json ja tapahtumat.json
import math

import jarvenpohja as JP
import otokset1 as O

V3 = O.VIISIKOT[2][1]                                                                    # viisi lyhyttä ääntä 15,5-16,1 = kiven viisi hyppyä; muille viisikoille ei tehdä mitään (Niko: balanssi)
IRTI = 6.72                                                                              # tallenteessa 111_33 käsi on nopein eli kivi irtoaa
_h = V3[0] - .335
HILJAA = 1.5
NIMI = [("KULLERVO", 74, 128, 26), ("II  Kullervon nuoruus", 25, 196, 5), ("Jean Sibelius, op. 7", 19, 232, 4)]
NIMI_AIKA = (cue("nimi_ja_lasku", -1.2), cue("nimi_ja_lasku", .2), cue("nimi_ja_lasku", 3), cue("nimi_ja_lasku", 4.4))
P1, P3 = (-.32, .15), (2.51, 2.38)                                                       # heittopaikka · minne asti hän pääsee
LAHIVEDOT = {8: (12, 4.2, 2.8, .010, .35), 9: (42, 9.5, 2.8, .016, .70), 10: (46, 11, 2.5, .016, .65), 12: (36, 9, 2.8, .008, .55), 14: (30, 8, 2.8, .010, .55), 16: (9, 2.4, 2.8, .010, .50)}      # läheltä kuvattu vaate ja lintu isoin vedoin: pienillä ne näyttivät karvaisilta
SORTUMA = .45                                                                            # hiekkareuna sortuu tämän verran, kun hän humpsahtaa (m)
ASKEL = lambda t: (t, 10.43 + t - cue("vesi_liian_syvaa"))                                # kävely 142_01 on yksi matka otoksissa k, d ja e: vasen jalka laskeutuu tyhjään täsmälleen, kun laulu hiljenee (36,0)
SUURI = ((1.9, -14.5, 5.6), (-1.0, 6.0, 6.3), 25)                                       # avaus ja loppu: sama iso maisema
OTOKSET = {
    "a": dict(t=(cue("nimi_ja_lasku", -1.5), cue("paaskyt_yli")), liike=("142_01", [(cue("nimi_ja_lasku", -1.6), .02), (cue("0.02a"), 1.95), (cue("paaskyt_yli", .2), 8.15)]), suunta=266, paikka=(3.9, .75), kamera=SUURI, kourat=.3, koko=(1344, 2100), ruudut=[(0, ruutu(cue("nimi_ja_lasku", -HILJAA), cue("0.02a", -.25)), 30), (ruutu(cue("nimi_ja_lasku", -HILJAA), cue("0.02a", -.25)), ruutu(cue("nimi_ja_lasku", -HILJAA), cue("paaskyt_yli"), True), 2)], ajo=[(cue("nimi_ja_lasku", -1.5), .5, .213, 1), (cue("nimi_ja_lasku", 2.45), .5, .213, 1), (cue("0.07a"), .47, .612, .78), (cue("paaskyt_yli"), .47, .615, .775)]),
    "b": dict(t=(cue("paaskyt_yli"), cue("heittaa_kiven")), rantaan=True, liike=("142_01", [(cue("0.07a", .8), 7.85), (cue("heittaa_kiven", .1), 13.95)]), suunta=268, paikka=P1, ankkuri=cue("paaskyt_yli", 5.8), kamera=((3.4, 9.6, .80), (.75, .2, 1.30), 34), kourat=.3, koko=(1152, 768), ajo=[(cue("paaskyt_yli"), .53, .51, .86), (cue("heittaa_kiven"), .49, .50, .86)]),
    # yksi katkeamaton otos heitosta siihen, että joutsenet ovat hänen luonaan (Niko: leikkaus 0:21 ei ollut jatkuva)
    "c": dict(t=(cue("heittaa_kiven"), cue("lahtee_peraan")), liike=("111_33", [(cue("paaskyt_yli", 5.8), IRTI + cue("paaskyt_yli", 5.8) - _h), (cue("joutsenet_tulevat", 2.9), IRTI + cue("joutsenet_tulevat", 2.9) - _h), (cue("joutsenet_lipuvat_pois", .2), IRTI + cue("joutsenet_tulevat", 3.5) - _h)]), suunta=150, paikka=P1, vaihto=(cue("kivi_hyppii", 1.78), cue("joutsenet_tulevat", .3)), katso=[(cue("joutsenet_tulevat", .5), 0, 1.8), (cue("joutsenet_tulevat", 5.9), 1, 1.4)],
              palat=[dict(tallenne="111_33", ajat=[(cue("paaskyt_yli", 5.8), IRTI + cue("paaskyt_yli", 5.8) - _h), (cue("joutsenet_tulevat", 2.9), IRTI + cue("joutsenet_tulevat", 2.9) - _h)], oma=(10.2, 11.8), suorista=.05), dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, cue("joutsenet_tulevat", 1.4)), alku=cue("joutsenet_tulevat", 1.6), li=.7, suunta=140, polvet=True, rauha=.15), dict(tallenne="23_04", ajat=[(cue("emo_kurottaa", .85), .04), (cue("askel_ja_kasi", .65), .50), (cue("0.26c"), .56), (cue("lahtee_peraan", .2), .58)], alku=cue("askel_ja_kasi", .02), li=.2, suunta=165, oma=(.1, .8), kaarre=(cue("emo_kurottaa", .8), cue("askel_ja_kasi", .7)), suorista=.05)],
              kamera=((1.15, -5.0, 2.15), (1.05, 3.5, 1.05), 27), kourat=.3, heitto=V3, joutsenet=True, koko=(1344, 896), ruudut=[(0, ruutu(cue("heittaa_kiven"), cue("heittaa_kiven", 3.0)), 1), (ruutu(cue("heittaa_kiven"), cue("heittaa_kiven", 3.0)), ruutu(cue("heittaa_kiven"), cue("lahtee_peraan"), True), 2)], ajo=[(cue("heittaa_kiven"), .50, .50, 1.0), (cue("joutsenet_tulevat"), .50, .50, .98), (cue("joutsenet_lipuvat_pois"), .47, .56, .72), (cue("lahtee_peraan"), .50, .56, .70)]),
    # käsis 0:28: kamera aivan hänen takanaan, isän puukko heiluu lonkalla isossa tupessa ja perähela kiiltää. Käsi laskee, ja hän lähtee joutsenten perään
    "k": dict(t=(cue("lahtee_peraan"), cue("0.31a")), liike=("142_01", [ASKEL(cue("lahtee_peraan")), ASKEL(cue("0.33a"))]), suunta=100, paikka=(.17, .54), katso=[(cue("lahtee_peraan"), 1)], kasi=("R", "23_04", [(cue("lahtee_peraan"), .57), (cue("lahtee_peraan", .75), .04)], (cue("lahtee_peraan", .35), cue("lahtee_peraan", .95))), kamera=((-.66, -.30, .80), (.95, 1.18, .60), 40), metsaa=True, kourat=.3, kynnys=.012, joutsenet=True, vedot=LAHIVEDOT, koko=(1440, 960), housut=1.35, ajo=[(cue("lahtee_peraan"), .47, .58, .64), (cue("0.31a"), .55, .52, .72)]),
    "d": dict(t=(cue("0.31a"), cue("0.33a")), liike=("142_01", [ASKEL(cue("0.31a")), ASKEL(cue("0.33a", .5))]), suunta=114, paikka=(1.22, .79), katso=[(cue("0.31a"), 1)], kamera=((2.1, -9.6, 3.60), (1.6, 5.0, 2.55), 26), kourat=.3, joutsenet=True, koko=(1248, 832), ajo=[(cue("0.31a"), .49, .52, .90), (cue("0.33a"), .53, .54, .82)]),
    # käsis 0:36: pohja loppuu askelen alta, hän humpsahtaa vyötäröä myöten ja astuu heti takaisin matalaan. Pudotus on saman ihmisen säikähdys (142_16) omassa vauhdissaan ja paluu sama liike takaperin
    "e": dict(t=(cue("0.33a"), cue("puukko_jarven_pohjaan")), liike=("142_01", [ASKEL(cue("0.33a")), ASKEL(cue("vesi_liian_syvaa", .5))]), suunta=146, paikka=(1.84, 1.08), vaihto=(cue("vesi_liian_syvaa", -.62), cue("vesi_liian_syvaa", -.38)),
              palat=[dict(tallenne="142_01", ajat=[ASKEL(cue("0.33a")), ASKEL(cue("vesi_liian_syvaa", .5))], oma=(7.0, 11.0)),
                     dict(tallenne="142_16", ajat=[(cue("vesi_liian_syvaa", d), t_) for d, t_ in ((-.38, 42.23), (.42, 43.03), (.52, 43.09), (.64, 43.11), (.76, 43.09), (.88, 43.02), (1.47, 42.43))], alku=cue("vesi_liian_syvaa", -.30), li=.10, suunta=152, oma=(42.45, 42.62), kaarre=(cue("vesi_liian_syvaa", -.3), cue("vesi_liian_syvaa", .4))),
                     dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, cue("vesi_liian_syvaa", 1.4)), alku=cue("vesi_liian_syvaa", 1.62), li=.25, suunta=145, polvet=True, rauha=.15)],
              kuoppa=(cue("vesi_liian_syvaa"), "L", .15), tyhja=cue("vesi_liian_syvaa", .45), marka=cue("vesi_liian_syvaa", .2), roiskeet=[(cue("vesi_liian_syvaa", .06), 1.45), (cue("vesi_liian_syvaa", .30), .75), (cue("vesi_liian_syvaa", 1.28), .32)],
              katso=[(cue("0.33a"), 1), (cue("vesi_liian_syvaa", -.05), None, .25), (cue("vesi_liian_syvaa", 1.25), 1, .5)], kamera=((6.6, -4.3, 1.75), (3.3, 3.4, .95), 26), kourat=.3, joutsenet=True, koko=(1728, 864), ajo=[(cue("0.33a"), .395, .53, .61), (cue("vesi_liian_syvaa", 2.6), .49, .52, .60), (cue("kasvot_odottaa"), .50, .51, .62)]),
    # käsis 0:38: alun hankaava sointu palaa, ja näemme veden alle. Puukko vajoaa rinnettä alas ja asettuu pohjaan vesikasvien viereen (jarvenpohja.py)
    "p": dict(t=(cue("puukko_jarven_pohjaan"), cue("kasvot_odottaa")), poika=False, vedenalla=True, osuu=cue("puukko_jarven_pohjaan", 1.30), kamera=JP.KAMERA, koko=(1152, 768), ajo=[(cue("puukko_jarven_pohjaan"), .47, .49, .92), (cue("kasvot_odottaa"), .44, .58, .80)]),
    # ainoa lähikuva: pettymys, joka tulee hiljaa. Hän katsoo joutsenten perään samaan suuntaan kuin otoksessa e, ja katse laskee, kun viulut hiljenevät 41,2 (oikea poika, Pexels 8411286)
    "f": dict(t=(cue("kasvot_odottaa"), cue("vilkutus")), liike=("seiso", None), suunta=152, paikka=P3, katso=[(cue("kasvot_odottaa"), (4.31, 6.12, .7))], tyhja=True, marka=True, kamera=((4.898, 2.629, 1.05), (2.505, 2.45, 1.04), 125), kourat=.3, ilme=[(cue("kasvot_odottaa"), "haikea_nojaa", .3)], kynnys=.010, aurinko=(.85, 3), aurinko_az=42, heijaste=[(cue("kasvot_odottaa"), 14.0)], koko=(1152, 768), ajo=[(cue("kasvot_odottaa"), .51, .52, .90), (cue("vilkutus"), .50, .51, .84)]),
    "g": dict(t=(cue("vilkutus"), cue("rantaan_kahlaus")), rantaan=True, liike=("palat", None), suunta=150, katso=[(cue("vilkutus"), 1)],
              palat=[dict(tallenne="143_25", ajat=[(cue("vilkutus"), .36), (cue("vilkutus", 2.3), 2.62), (cue("vilkutus", 2.8), 2.82), (cue("vilkutus", 3.3), 2.9)], suunta=150, oma=(.5, 2.8), paikka=P3, polvet=True), dict(tallenne="143_25", ajat=[(cue("0.47a"), .95), (cue("vilkutus", 3.85), .36), (cue("rantaan_kahlaus", .2), .20)], alku=cue("vilkutus", 3.15), li=.25, suunta=150, oma=(.5, 2.8), polvet=True)],
               kamera=((8.6, 13.4, 2.50), (3.6, 6.0, .60), 42), kourat=.3, joutsenet=True, tyhja=True, marka=True, koko=(1536, 1024), ajo=[(cue("vilkutus"), .47, .48, .74), (cue("0.47a"), .43, .44, .64), (cue("rantaan_kahlaus"), .42, .43, .62)]),
    "h": dict(t=(cue("rantaan_kahlaus"), cue("0.53b")), liike=("82_10", [(cue("0.48a", n=5), .02), (cue("pilvi_auringon_eteen"), .60), (cue("laskee_kuusella", .4), 2.90)]), suunta=60, paikka=P3, kamera=SUURI, kourat=.3, joutsenet=True, tyhja=True, marka=True, koko=(1344, 2100), ajo=[(cue("rantaan_kahlaus"), .55, .612, .74), (cue("0.53b"), .54, .60, .80)]),
    # kasvokoe, ei kuulu kohtaukseen: hymy syntyy, laantuu ja sammuu haikeudeksi
    "z": dict(t=(0.0, cue("paaskyt_yli", 1.5)), liike=("seiso", None), suunta=150, paikka=(2.72, .62), katso=[(0.0, (6.0, 5.5, .7))], kamera=((4.35, 1.35, 1.16), (2.70, .66, 1.10), 62), kourat=.3, ilme=[(0.0, "toivo_hymy_syntyy", 1.0), (cue("nimi_ja_lasku", 4.9), "sammuu_kaukaisuus", 2.4)]),
}
JARJESTYS = "abckdepfgh"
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
SAAPUU = [[(cue("paaskyt_yli", 5.5), -6.35), (cue("kivi_hyppii", .58), -5.8), (cue("joutsenet_tulevat", 1), -4.15), (cue("0.20b"), -2.4), (cue("0.22a"), -1), (cue("joutsenet_tulevat", 6.6), -0.17), (cue("askel_ja_kasi", .2), -0.01), (cue("askel_ja_kasi", .85), 0), (cue("joutsenet_lipuvat_pois", .8), 0.39), (cue("lahtee_peraan", .5), 1.42)],
          [(cue("paaskyt_yli", 5.5), -7.35), (cue("kivi_hyppii", .58), -6.75), (cue("joutsenet_tulevat", 1), -4.85), (cue("0.20b"), -2.88), (cue("0.22a"), -1.2), (cue("joutsenet_tulevat", 6.6), -0.17), (cue("askel_ja_kasi", .2), -0.01), (cue("joutsenet_lipuvat_pois", 1.18), 0.02), (cue("lahtee_peraan", .7), 0.7), (cue("lahtee_peraan", 2), 1.5)],
          [(cue("paaskyt_yli", 5.5), -7.35), (cue("kivi_hyppii", .58), -6.7), (cue("joutsenet_tulevat", 1), -4.9), (cue("0.20b"), -3.05), (cue("0.22a"), -1.45), (cue("joutsenet_tulevat", 6.6), -0.17), (cue("askel_ja_kasi", .2), -0.01), (cue("joutsenet_lipuvat_pois", .49), 0.02), (cue("lahtee_peraan"), 1.14), (cue("lahtee_peraan", 1.4), 2.38)]]
KULKU = [[(cue("0.31a"), 2.48), (cue("vesi_liian_syvaa"), 5), (cue("kasvot_odottaa"), 6.95), (cue("vilkutus"), 8.75), (cue("rantaan_kahlaus"), 11.45), (cue("laskee_kuusella", .4), 15.45)],
         [(cue("0.31a"), -0.24), (cue("vesi_liian_syvaa"), 2.12), (cue("kasvot_odottaa"), 3.99), (cue("vilkutus"), 5.79), (cue("vilkutus", 2.1), 6.44), (cue("rantaan_kahlaus"), 8.49), (cue("laskee_kuusella", .4), 12.49)],
         [(cue("0.31a"), 1.11), (cue("vesi_liian_syvaa"), 3.6), (cue("kasvot_odottaa"), 5.47), (cue("vilkutus"), 7.27), (cue("rantaan_kahlaus"), 9.97), (cue("laskee_kuusella", .4), 13.97)]]
VALIT = (3.0, 0.0, 1.5)                                                                  # jono 40,1 alkaen: emo, poikanen, isä, matka poikasen edellä (sisältyy KULKU-lukuihin)
# poikanen kaartaa hiukan, kun se katsoo taakseen (hän vilkuttaa 44,2): poika jää sen oikealle puolelle taakse eikä pää vaihda puolta. Vartalon lisäkierto radiaaneina
KAARTO = [[(cue("paaskyt_yli", 5.5), 0), (cue("laskee_kuusella", .8), 0)], [(cue("kasvot_odottaa", 2.8), 0), (cue("vilkutus", .4), -.50), (cue("vilkutus", 2.9), -.50), (cue("0.48a", n=5), 0)], [(cue("paaskyt_yli", 5.5), 0), (cue("laskee_kuusella", .8), 0)]]
# kaula: + kurottaa häntä kohti (paisutus 22,4-23,2: isä on lähimpänä), - säpsähtää taakse 26,2
KUROTUS = [[(cue("joutsenet_tulevat", 5.1), 0), (cue("joutsenet_tulevat", 6.1), .25), (cue("askel_ja_kasi", .88), .25), (cue("joutsenet_lipuvat_pois", .02), -.55), (cue("joutsenet_lipuvat_pois", .8), -.30), (cue("lahtee_peraan", .6), 0)], [(cue("joutsenet_tulevat", 5.3), 0), (cue("joutsenet_tulevat", 6.7), .45), (cue("askel_ja_kasi", .88), .45), (cue("joutsenet_lipuvat_pois", .02), -.50), (cue("joutsenet_lipuvat_pois", .8), -.30), (cue("lahtee_peraan", .6), 0)], [(cue("joutsenet_tulevat", 4.8), 0), (cue("joutsenet_tulevat", 5.7), 1.0), (cue("joutsenet_tulevat", 6.8), .60), (cue("askel_ja_kasi"), .70), (cue("askel_ja_kasi", .88), .70), (cue("joutsenet_lipuvat_pois", .02), -.60), (cue("joutsenet_lipuvat_pois", .8), -.30), (cue("lahtee_peraan", .6), 0)]]


# haarapääskyt alun maisemassa: (siemen, [(hetki, x, y, z)]). Ensimmäinen laulava ele 8,5 Gis-E-D on niiden kaarros: syöksy, liuku pinnan yli, hipaisu pitkällä D:llä 9,8
LINNUT = {
    "a": [(1, [(cue("0.04a"), -9.0, 9.0, 6.8), (cue("0.05a"), -4.0, 7.5, 5.2), (cue("nimi_ja_lasku", 6.5), 1.0, 6.0, 4.6), (cue("0.05a", 1.9), 6.0, 7.5, 5.6), (cue("paaskyt_yli"), 11.0, 11.0, 7.2)]), (3, [(cue("nimi_ja_lasku", 4.9), -10.0, 10.0, 7.4), (cue("nimi_ja_lasku", 6), -4.2, 9.0, 6.0), (cue("0.05a", 1.4), .8, 7.5, 5.4), (cue("0.07a", .4), 5.4, 9.5, 6.5), (cue("paaskyt_yli", .1), 8.4, 11.5, 7.2)])],
    "b": [(1, [(cue("0.07a", .85), 5.2, 3.6, 2.3), (cue("paaskyt_yli", .7), 2.9, 3.2, .75), (cue("paaskyt_yli", 1.3), 1.0, 3.0, .06), (cue("0.10a"), -1.4, 3.1, .55), (cue("paaskyt_yli", 2.8), -4.4, 3.8, 1.9), (cue("paaskyt_yli", 3.7), -8.0, 5.2, 3.0)]), (2, [(cue("paaskyt_yli", .25), 6.2, 2.9, 1.9), (cue("paaskyt_yli", n=1), 3.3, 2.4, .60), (cue("paaskyt_yli", 1.9), .7, 2.1, .40), (cue("paaskyt_yli", 2.7), -2.1, 2.4, 1.1), (cue("paaskyt_yli", 3.5), -5.6, 3.2, 2.4)]), (6, [(cue("paaskyt_yli", 2.9), -5.0, 1.8, 2.8), (cue("0.12a"), -1.6, 2.2, 2.1), (cue("0.13a"), 2.0, 2.8, 2.2), (cue("heittaa_kiven"), 5.8, 4.2, 3.0)])],
}
# minne lintu katsoo: [(hetki alkaen, kohde)]; "poika" = pojan pää, None = eteen
KATSE = {"c": {0: [(cue("paaskyt_yli", 5.5), None), (cue("0.20b"), "poika"), (cue("0.26a"), None)], 1: [(cue("paaskyt_yli", 5.5), None), (cue("joutsenet_tulevat", 3.6), "poika"), (cue("askel_ja_kasi", 1), None)], 2: [(cue("paaskyt_yli", 5.5), None), (cue("joutsenet_tulevat", 3.4), "poika"), (cue("0.26a"), None)]}, "k": {0: [(cue("askel_ja_kasi", .7), "poika"), (cue("joutsenet_lipuvat_pois", .02), None)], 1: [(cue("askel_ja_kasi", .7), "poika"), (cue("0.26c"), None), (cue("lahtee_peraan", 1.2), "poika"), (cue("lahtee_peraan", 2.4), None)], 2: [(cue("askel_ja_kasi", .7), "poika"), (cue("joutsenet_lipuvat_pois", .02), None)]}, "e": {1: [(cue("lahtee_peraan", 2.8), None), (cue("lahtee_peraan", 4.4), "poika"), (cue("lahtee_peraan", 6), None)]}, "g": {1: [(cue("kasvot_odottaa", 3.9), None), (cue("vilkutus", .4), "poika"), (cue("vilkutus", 2.3), None)], 0: [(cue("kasvot_odottaa", 3.9), None)]}}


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
