"""Kohtaus 3, "Vene" (1:57,0-4:12): kolmetoista otosta, yksi vene, kaksi rantaa, yksi kesäyö. Perustelut, tallenteet ja tarkistajan korjaukset: osa2/kohtaus3_suunnitelma.json, EHDOTUS.md 4d.
Mies meni ohi, siksi poika lähtee järvelle. Talon vene keinahtaa hänen allaan basson tahdissa, ja hän alkaa itse keinuttaa. Kun laulu aukeaa täydellä äänellä, vene irtoaa, ja koko järvi keinuu hänen ympärillään: basson keinu on veneen keinu.
Hän huitoo kotiin, mutta kukaan ei tule. Vene kantaa hänet kesäyön yli vieraalle rannalle, ja hän kävelee itse metsään.

PAIKAT: "koti" = sama maailma ja samat metrit kuin kohtauksen 2 niitty (kohtaus2/niitty.py, k2_otokset): +y aurinkoon ja taloon päin, polku x = 0, poika lähtee pisteestä (0, 0); järvi vasemmalla, rantaviiva x noin -45, veden pinta VESI.
        "selka" = sama maailma, vene ulapalla. "vieras" = oma pieni paikka: kuusimetsä vesirajaan, karjapolku ja riukuaita, vene tulee järveltä (-y) kohti rantaa (+y), rantaviiva y = 0.
VENE: paikka veneen keskikohta vesirajassa, suunta = keulan suunta asteina (0 = +y, 90 = +x), kallistus = pyöriminen pituusakselin ympäri asteina (+ = oikea laita alas). KAMERA VENEESSÄ (veneessa=True): kamera on kiinni veneessä, joten vene pysyy kuvassa paikallaan ja maailma kallistuu sen takana.
TUULI: yksi tuuli koko kohtauksessa, niityltä järvelle (-x). Se taivuttaa heinää ja savua ja vie veneen; auringon laskettua se tyyntyy.
VALO: aurinko 9 astetta alussa, 8 astetta 2:32; 2:57 siitä on enää kapea reuna puiden latvoissa; yöllä hehku siirtyy taivaanrannassa pohjoisen kautta; aamulla usva lämpenee. Valo ei muutu otoksen sisällä ilman syytä.
YKSI PAIKKA VENEELLE: vene_matriisi(t, maa) = 4 x 4 veneen omista metreistä maailmaan. Veneen omat akselit: +x = keula, +y = vasen laita, z ylös, nolla veneen keskellä vedenpinnassa. Kuvaus, vesi ja liike käyttävät kaikki sitä. kamera_nyt(nimi, t) = (paikka, kohde, mm, ylös) maailmassa, korkeus(maa, x, y) = maan pinta.
KAMERAN LUVUT: koti = maailman metrit · vieras = paikan omat metrit, veden pinta 0 · selka = metrit veneen paikasta otoksen alussa, z veden pinnasta (kamera ei kulje veneen mukana) · veneessa=True = veneen omat akselit, ja kamera kallistuu veneen mukana.
SUUNNAT: veneen suunta ja auringon suunta ovat kompassi (0 = +y, 90 = +x). Pohjoinen on noin 55: aurinko laskee suunnassa 24 ja nousee suunnassa 85, eli kodin takaa, kun vene on selällä.
ÄÄRIVIIVA (Gallen-Kallela) 1:57-2:32, ja se sulaa pois yhdellä kertaa 2:32,6; siitä eteenpäin pehmeä Halonen, yöllä melkein pelkkiä pintoja."""
import json
import math
import pathlib
import sys

J = pathlib.Path(__file__).resolve().parents[2]
if str(J / "elokuva") not in sys.path: sys.path.append(str(J / "elokuva"))                     # liike.pchip
VESI = -1.15                                                                             # sama kuin niitty.VESI_Z
JALKA = .002                                                                              # pojan paljas jalka maan pintaan (sama kuin kohtauksessa 2)
PINTA = dict(koti=VESI, selka=VESI, vieras=0.0)                                            # veden pinta kussakin paikassa
RANTA_X = -43.26                                                                         # vesiraja veneen kohdalla (y = -4), mitattu niitty.maa:sta; ranta viettää 17 cm metrillä
VENE = dict(pituus=4.5, leveys=1.25, laita=.42, uppouma=.16, lattia=-.06, tuhto=dict(x=-.17, leveys=.20, korkeus=.23))      # metriä; laita = laidan korkeus vedestä, lattia = pohjalaudat vedenpinnan suhteen; tuhto = keskimmäinen istuinlauta: keskikohta keulaan päin, leveys ja yläpinta vedestä (mitattu pojan omasta kehosta, tarkistus.py)
KEULA_HIEKALLA = (RANTA_X - 1.55, -4.0)                                                    # veneen keskikohta alussa: keula (+x) hiekalla, perä kelluu
KOTI = (-2.0, 50.0, 3.0)                                                                 # talo, johon hän katsoo (maailman metrit)
AURINKO = dict(korkeus=[(117, 9.0), (152.6, 8.0), (177.0, 7.5), (177.4, .1), (179.8, -.25)], suunta=[(117, 0.0), (177.0, 3.0), (177.4, 24.0)])      # asteina; suunta 0 = +y, kasvaa oikealle (pohjoiseen päin)
_f = J / "osa2/musiikki/keinu.json"
KEINU = json.load(open(_f, encoding="utf8")) if _f.exists() else dict(                       # mitatut kääntöpisteet; väliaikaiset arvot, kunnes keinu.json on tehty äänestä
    tritonus=[131.2 + .93 * k for k in range(8)], kello=[142.2 + .91 * k for k in range(11)], tahdit=[152.6 + 1.45 * k for k in range(17)])
KAANNOT = sorted(KEINU["tritonus"] + KEINU.get("valissa", []) + KEINU["kello"] + KEINU["tahdit"])      # veneen kääntöpisteet yhtenä jonona: joka toinen oikealle (parillinen), joka toinen vasemmalle
LAAJUUS = [(130, 2.4), (131.3, 2.4), (133.2, 1.4), (136.2, 1.5), (137.7, 2.4), (142.2, 2.2), (145.0, 2.2), (145.9, 3.5), (148.6, 3.6), (149.5, 5.0), (150.4, 6.5), (151.3, 8.0), (152.9, 4.2), (169.0, 4.5), (172.0, 5.5), (174.9, 3.0), (176.0, .8), (177.4, .5), (200, .3)]      # kallistuksen huippu asteina: ensin hänen astumisensa heilautti venettä, sitten se rauhoittuu, ja 136,2 alkaen hän keinuttaa itse
IRTOAA = 151.31                                                                          # viimeinen Fis-näppäys ja isku: köli irti hiekasta
KOLI, TYHJANA = 239.9, 247.0                                                             # köli osuu vieraaseen rantaan · hän on juuri astunut veneestä, ja se keinahtaa kerran
HUOKAUKSET = (209.1, 220.9, 224.0)                                                       # G putoaa Fis:lle (mitattu äänestä): 1., 3. ja 4. lause
KALA = [(194.7, (1.5, 2.3)), (195.1, (1.7, 2.5))]                                         # hetki ja paikka veneen omissa metreissä (vasemmalla edessä, kuvan ulkopuolella)
# hahmo = dict(tapa "kavelee" | "seisoo" | "istuu", paikka, suunta): veneessä jalkojen keskikohta veneen omissa metreissä ja suunta keulasta oikealle (180 = kasvot perään päin); kävelijällä maailman paikka hetkellä "hetki" ja kompassisuunta
# liike = palat (liikkeet.kello): ("seisoo", tallenne, a, b) edestakaisin omassa vauhdissaan · ("keinuu", tallenne, alku, [tallenteen painonsiirron ääripäät veneen peräkkäisiin kääntöpisteisiin]) · (tallenne, [(musiikki, tallenne), ...], peilinä, liitos s); kävely: liikkeet.kavely ja ennen = mitä hän tekee ennen lähtöä
# katso = [(hetki, kohde, voima[, kesto])]; kohde = maailman piste, ("vene", piste veneen metreissä), "koti" tai ("koti", t0) = suunta, jossa koti silloin oli veneeseen nähden · uni = [(hetki, tallenteen 22_03 hetki, paino)]: pää painuu 0,55-1,1, lepää alhaalla 1,3-1,6 (muualla nytkähdyksiä: 1,76, 2,2-2,6 ja 3,95) ja nousee 5,5-6,05 · haara = jalkojen paikka tästä tallenteesta · kyynar = kyynärpään korkeus reidestä (liikkeet.reisilla) · ilme kuten kohtauksissa 1 ja 2
_KAV = ("kavely", "91_17", [2.0, 2.32, 2.79, 3.18, 3.59, 3.97, 4.35, 4.72], (3, 7))            # kiukkuinen kävely: seisoo, lähtee; hetket ovat jalkapohjan osumia (mitattu pojan jaloista), toistuva jakso neljä askelta
_SEISOO, _ISTUU = ("seisoo", "113_16", 2.25, 5.68), ("seisoo", "14_31", 3.3, 5.15)
OTOKSET = {
    "3A": dict(t=(117.0, 125.4), maa="koti", mita="seisoo polulla, kääntyy järvelle päin 117,9 (kolme tuulen viirua veden yli), astuu 119,4 polulta heinään ja lähtee rantaan; vene pienenä ja tummana vaaleaa järveä vasten",
               hahmo=dict(tapa="kavelee", paikka=(0.0, 0.0), suunta=-95, hetki=117.0), liike=(*_KAV, 119.4, None), ennen=(_SEISOO, 0.0, ("69_16", [(118.1, .05), (119.45, 1.4)], False, .25), 119.4), katso=[(117.0, (0, 9, 1.25), .8), (117.85, (-46, -4, -.9), .85), (120.2, (-46, -4, -.9), .55)],
               kamera=((7.5, 1.5, 2.6), (-30.0, -2.0, -.2), 30), koko=(1440, 960), ajo=[(117.0, .50, .50, .98), (125.4, .48, .50, .84)]),
    "3B": dict(t=(125.4, 131.2), maa="koti", mita="rannalta: vene edessä suurena, keula hiekalla, perä kelluu, kaksi airoa hiekalla; hän tulee heinästä ja törmän viereen",
               hahmo=dict(tapa="kavelee", paikka=(-42.35, -2.55), suunta=-93, hetki=131.2), liike=(*_KAV, None, None), etuaika=.075, katso=[(125.4, (-44.0, -4.0, -.6), .5)],
               kamera=((-49.6, -8.3, -.25), (-44.4, -3.6, -.30), 30), koko=(1248, 832), ajo=[(125.4, .50, .50, .98), (131.2, .50, .49, .90)]),
    "3C": dict(t=(131.2, 142.2), maa="koti", veneessa=True, mita="seisoo veneessä kasvot järvelle; lattia pettää, vene keinahtaa basson tahdissa; hän jähmettyy ja katsoo jalkoihinsa; 136,2 siirtää itse painoaan, 138,0 tajuaa että vene vastaa hänelle",
               hahmo=dict(tapa="seisoo", paikka=(.45, 0.0), suunta=180), liike=[("seisoo", "77_02", .05, 1.26), ("keinuu", "77_02", 136.3, [1.93, 2.59, 3.13, 3.92, 3.13, 3.92, 3.13, 3.92], 135.9, 1.26)],
               katso=[(131.2, ("vene", (-6, 0, .9)), .8), (131.45, ("vene", (-.25, 0, -.06)), .7), (133.2, ("vene", (-1.2, 2.2, 0)), .7, .8), (134.6, ("vene", (-1.2, -2.2, 0)), .7, .9), (136.0, ("vene", (-.35, 0, -.06)), .7), (138.0, ("vene", (-6, .3, 1.05)), .85, .7)],
               ilme=[(131.2, "viha", .3, .25), (131.7, "katse_alas", .3, .5), (137.9, "hymy_pieni", .0, .25)], kamera=((-1.55, .10, 1.35), (.45, 0.0, .86), 35), koko=(1248, 832)),
    "3D": dict(t=(142.2, 152.6), maa="koti", mita="matalalta rannasta, keula ja hiekka edessä terävinä, hän seisoo selin meihin ja keinuttaa, joka juoksulla enemmän; keula luistaa hiekassa, ja 151,3 vene irtoaa",
               hahmo=dict(tapa="seisoo", paikka=(.45, 0.0), suunta=180), liike=[("keinuu", "77_02", 142.0, [3.13, 3.92, 3.13, 3.92, 4.72, 3.92, 4.72, 5.88, 4.72, 5.88, 4.72, 5.88])], katso=[(142.2, ("vene", (-9, 0, .7)), .6)],
               kamera=((-39.9, -6.0, -.28), (-44.4, -4.0, -.38), 36), koko=(1248, 832), ajo=[(142.2, .50, .50, .96), (152.6, .50, .50, .90)]),
    "3E": dict(t=(152.6, 157.6), maa="selka", veneessa=True, mita="VAU: hänen takaansa koko järvi, auringon tie, harju, kumpupilvet ja oikealla koti; kaikki keinuu tahdin mittaisina kaarina, vene pysyy kuvassa paikallaan",
               hahmo=dict(tapa="seisoo", paikka=(.12, 0.0), suunta=0), liike=[("keinuu", "77_02", 152.7, [4.72, 5.88, 4.72, 5.88, 4.72, 5.88])], katso=[(152.6, ("vene", (30, 4, 2.5)), .7)],
               kamera=((-1.95, 0.0, 1.32), (6.0, 0.0, 1.40), 22), koko=(1440, 960)),
    "3F": dict(t=(157.6, 168.1), maa="selka", veneessa=True, mita="edestä vyötäröstä ylös: hymy syntyy ja on osan suurin, 161,0 pää kääntyy kotiin päin, 166,4 ensimmäinen käsi nousee ja vilkuttaa, hymy näkyy koko ajan",
               hahmo=dict(tapa="seisoo", paikka=(.12, 0.0), suunta=0), liike=[_SEISOO, ("143_25", [(165.65, 0.0), (171.1, 5.45)], True, .25)], haara=("143_25", .1, True), katso=[(157.6, ("vene", (6, .8, 1.35)), .8), (161.0, "koti", .75, .9)],
               ilme=[(157.6, "hymy_hidas", .2), (162.0, "hymy_pieni", 1.0, .5)], kamera=((2.0, .35, 1.40), (.05, 0.0, .98), 40), koko=(1152, 768)),
    "3G": dict(t=(168.1, 177.4), maa="selka", mita="järveltä hänen takaansa, horisontti suorassa ja vene keinuu; 169,0 molemmat kädet heiluvat kotiin ja laskevat 170,3; kukaan ei tule; 174,9 rajaus väljenee ja hän laskee katseensa: ranta on kaukana",
               hahmo=dict(tapa="seisoo", paikka=(.12, 0.0), suunta=0), liike=[("143_25", [(165.65, 0.0), (171.1, 5.45)], True, .25), ("seisoo", "113_16", 2.25, 5.68, 170.9, .35)], haara=("143_25", .1, True), katso=[(168.1, "koti", .8), (174.9, ("vene", (4.5, 0, -.3)), .85, .9)],
               kamera=((-8.9, -8.2, 1.35), (6.6, 5.3, .85), 40), koko=(1536, 1024), ajo=[(168.1, .50, .46, .60), (174.9, .50, .47, .62), (177.4, .50, .50, .98)]),
    "3H": dict(t=(177.4, 188.6), maa="selka", mita="osan suurin yleiskuva yläviistosta: auringosta on kapea reuna puiden latvoissa ja se sammuu 179,8; vene on pieni piste selällä; 185,9 hän istuutuu",
               hahmo=dict(tapa="seisoo", paikka=(.12, 0.0), suunta=0), liike=[_SEISOO, ("14_31", [(185.9, 10.35), (187.45, 11.9), (192, 16.45)], False, .30)], haara=("14_31", 12.2, False), katso=[(177.4, "koti", .7), (185.7, ("vene", (3, 0, 0)), .4), (187.6, "koti", .7, .9)],
               kamera=((-60.0, -46.0, 17.0), (20.0, 60.0, 4.0), 26), koko=(1536, 1024), ajo=[(177.4, .50, .50, 1.0), (188.6, .50, .52, .84)]),
    "3I": dict(t=(188.6, 197.3), maa="selka", veneessa=True, mita="lähikuva edestä: rauhallinen katse kotiin; 194,7 ja 195,1 kala käy pinnassa, silmät käyvät siinä ja palaavat; vasta sitten pieni suru",
               hahmo=dict(tapa="istuu", paikka=(.09, 0.0), suunta=0), liike=[_ISTUU], katso=[(188.6, "koti", .8), (194.85, ("vene", (1.6, 2.4, 0)), .35, .4), (196.0, "koti", .8, .6)], silmat=[(194.75, ("vene", (1.5, 2.3, 0)), 1.0), (195.15, ("vene", (1.7, 2.5, 0)), 1.0), (195.95, "koti", .6)],
               ilme=[(188.6, "haikeus_hidas", .0, .12), (195.9, "haikeus_poika", .3, .7)], kamera=((1.55, .30, .86), (-.12, 0.0, .79), 60), koko=(1152, 768)),
    "3J": dict(t=(197.3, 227.4), maa="selka", mita="kesäyö yhtenä otoksena, kamera täysin paikallaan pohjoiseen: vene kääntyy hitaasti, jokaisella huokauksella hän kääntää päänsä niin että näkee kodin; viidennellä vene kääntyy mutta hän ei: hän nukkuu",
               hahmo=dict(tapa="istuu", paikka=(.09, 0.0), suunta=0), liike=[_ISTUU], katso=[(197.3, ("koti", 200.0), .8)] + [(h - .15, ("koti", h + .7), .95, .9) for h in HUOKAUKSET] + [(225.2, ("vene", (4, -1.0, .2)), .15, 1.3)], uni=[(197.3, .40, 0), (224.9, .40, 0), (226.1, .55, 1), (227.1, 1.55, 1), (228.4, 1.32, 1)],
               kyynar=.090, kamera=((-4.42, -3.10, .92), (16.3, 11.6, 2.2), 22), koko=(1440, 960), ajo=[(197.3, .50, .50, 1.0), (227.4, .50, .54, .74)]),
    "3K": dict(t=(227.4, 239.9), maa="vieras", mita="aamuyön usva: vain vene ja nukkuva poika, usva hengittää soinnun mukana; 233,9 etualan veteen ilmestyy kuusten peilikuva; 236,7 usva lämpenee ja vene liukuu kohti",
               hahmo=dict(tapa="istuu", paikka=(.09, 0.0), suunta=0), liike=[_ISTUU], uni=[(227.4 + 2.1 * k, (1.32, 1.56)[k % 2], 1) for k in range(8)],
               kyynar=.085, kamera=((.6, 2.6, .95), (-.9, -20.0, .45), 34), koko=(1248, 832), ajo=[(227.4, .50, .50, .98), (239.9, .50, .50, .90)]),
    "3L": dict(t=(239.9, 247.0), maa="vieras", mita="köli osuu pohjaan, hän nostaa päänsä; 241,9 katsoo olkansa yli järvelle, siellä on vain usvaa; hiljaisuudessa 244,6-246,0 mikään ei liiku; 246,0 kääntää kasvonsa metsään",
               hahmo=dict(tapa="istuu", paikka=(.09, 0.0), suunta=0), liike=[("14_31", [(239.9, 3.3), (241.75, 5.15), (243.1, 3.8), (244.6, 4.6), (246.0, 4.6), (247.5, 3.3)], False, 0)], uni=[(239.9, 4.6, 1), (241.35, 6.05, 1), (241.95, 6.05, 0), (247.5, 6.05, 0)],
               katso=[(239.9, ("vene", (5, 0, .9)), 0), (241.0, ("vene", (6, 0, 1.0)), .6, .5), (241.85, ("vene", (-1.2, -6, .8)), .95, .9), (245.95, (.5, 9, 1.5), .85, .8)], ilme=[(239.9, "haikeus_hidas", .0, .1)],
               kamera=((1.05, -.75, .86), (-.27, -2.72, .80), 74), koko=(1152, 768)),
    "3M": dict(t=(247.0, 252.0), maa="vieras", mita="hän kävelee karjapolkua kuusten väliin, tyhjä vene keinahtaa kerran etualalla ja asettuu; viimeisen sekunnin tyhjää",
               hahmo=dict(tapa="kavelee", paikka=(.42, 2.2), suunta=5, hetki=247.0), liike=("kavely", "142_08", [18.67, 19.19, 19.72, 20.25, 20.79], (0, 4), None, .55), virhe=.05, kadet=.76,
               kamera=((-1.6, -6.4, 1.30), (.6, 6.0, 1.05), 32), koko=(1248, 832), ajo=[(247.0, .50, .50, .94), (252.0, .50, .50, .86)]),
}
JARJESTYS = ["3A", "3B", "3C", "3D", "3E", "3F", "3G", "3H", "3I", "3J", "3K", "3L", "3M"]
VALOTUS = {}
# veneen kulku: (t, x, y, suunta). Leikkauksissa hyppy on sallittu (aika kuluu), otoksen sisällä ei. Kotirannassa keula luistaa vain juoksujen aikana, ja viimeisellä juoksulla yhtä mittaa. Selällä tuuli vie noin 0,2 m/s.
_k0 = KEULA_HIEKALLA
KULKU = dict(koti=[(117.0, _k0[0], _k0[1], 90.0)] + [(t, _k0[0] - d, _k0[1], s) for t, d, s in ((144.97, 0, 90), (145.6, .02, 90), (148.6, .02, 90), (149.35, .10, 90), (149.95, .10, 90), (150.5, .21, 90), (150.85, .25, 90), (151.31, .50, 90), (152.0, .86, 89.6), (152.6, 1.14, 89))],
             selka=[(152.6, -58.0, -4.0, 22.0), (157.6, -58.9, -3.9, 23.0), (157.61, -66.0, -3.0, 20.0), (168.1, -68.0, -2.8, 24.0), (168.11, -72.0, -2.0, 55.0), (177.4, -73.8, -1.8, 52.0), (177.41, -170.0, -24.0, 62.0), (188.6, -171.4, -23.8, 66.0), (188.61, -185.0, 0.0, 70.0), (197.3, -185.4, .1, 68.0),
                    (197.31, -200.0, 20.0, 60.0), (203.3, -200.1, 20.0, 57.0), (209.1, -200.2, 20.1, 45.0), (215.0, -200.35, 20.1, 27.0), (220.9, -200.5, 20.2, 8.0), (224.0, -200.55, 20.2, -5.0), (227.4, -200.6, 20.3, -22.0)],
             vieras=[(227.4, -.95, -10.2, -10.0), (233.9, -.80, -6.5, -7.0), (KOLI, -.30, -2.6, 0.0), (KOLI + .01, -.30, -2.6, 0.0), (252.0, -.30, -2.6, 0.0)])


def _pala(P, t):
    """Rivit samasta otoksesta kuin t: leikkauksessa (kaksi riviä 0,01 s välein) kulku alkaa alusta, ja leikkaushetki kuuluu uudelle otokselle."""
    import numpy as np
    P = np.array(P, float); O = np.split(P, np.flatnonzero(np.diff(P[:, 0]) < .02) + 1); return [q for q in O if q[0, 0] - .011 <= t or q is O[0]][-1]


def hetki(nimi, t):
    """Otoksen oma hetki: viimeinen ruutu osuu leikkaukseen, ja siinä vene olisi jo seuraavassa otoksessa."""
    return min(max(float(t), OTOKSET[nimi]["t"][0]), OTOKSET[nimi]["t"][1] - .012)


def vene(t, maa):
    """(x, y, suunta) hetkellä t; pehmeä välitys (monotoninen käyrä), suuret hypyt vain leikkauksissa."""
    from liike import pchip
    q = _pala(KULKU[maa], t); u = min(max(float(t), q[0, 0]), q[-1, 0]); return tuple(float(pchip(q[:, 0], q[:, j], [u])[0]) for j in (1, 2, 3))


def _heilahdus(t):
    """(kallistus, sama neljänneksen myöhässä, huippu) asteina: puolikas kosini mitatusta kääntöpisteestä seuraavaan."""
    import numpy as np
    K = KAANNOT; L = float(np.interp(t, [q[0] for q in LAAJUUS], [q[1] for q in LAAJUUS])); i = int(np.searchsorted(K, t, "right")) - 1; m = 1 if i % 2 == 0 else -1
    if i < 0: v = float(np.clip((t - K[0] + .55) / .55, 0, 1)); return L * v * v * (3 - 2 * v), 0.0, L                 # vene on jo menossa alas, kun kuva 131,2 alkaa
    a = math.pi * (t - K[i]) / ((K[i + 1] - K[i]) if i < len(K) - 1 else 1.42); return L * m * math.cos(a), L * m * math.sin(a), L


def _sammuva(t, t0, huippu, jakso, kesto):
    """Yksi töytäys, joka vaimenee."""
    return 0.0 if t < t0 else huippu * math.exp(-(t - t0) / kesto) * math.sin(2 * math.pi * (t - t0) / jakso)


def kallistus(t):
    """Veneen kallistus asteina (+ = oikea laita alas): puolikas kosiniaalto jokaisesta mitatusta kääntöpisteestä seuraavaan, huippu LAAJUUS-käyrältä. Vieraalla rannalla vain kölin osuma ja tyhjän veneen keinahdus."""
    if t < 131.2: return 0.0                                                             # tyhjä vene lepää, kunnes hän on siinä
    return _heilahdus(t)[0] if t < 227.4 else .3 * math.cos(2 * math.pi * (t - 227.4) / 3.2) * min(1.0, max(0.0, (KOLI - t) / .8)) + _sammuva(t, KOLI, .9, 1.5, .8) + (0.0 if t < TYHJANA else 4.2 * math.exp(-(t - TYHJANA) / .95) * math.cos(2 * math.pi * (t - TYHJANA) / 1.9))


def nyokkays(t, maa):
    """(keulan nousu asteina, veneen nousu m). Kotirannassa keula lepää hiekalla ja laskee, kun vene luistaa irti; selällä pieni nyökkäys neljänneksen myöhässä kallistuksesta, niin kuin aallolla; vieraalla rannalla keula nousee pohjaan osuessa."""
    if maa == "koti": u = min(1.0, max(0.0, (KEULA_HIEKALLA[0] - vene(t, maa)[0]) / .8)); return 4.0 * (1 - u * u * (3 - 2 * u)), .045 * (1 - u * u * (3 - 2 * u))
    if maa == "selka": _, s, L = _heilahdus(t); return .22 * s, .004 * L * math.cos(math.pi * s / max(L, 1e-6))
    u = min(1.0, max(0.0, (t - KOLI) / .35)); return 1.4 * u * u * (3 - 2 * u) + _sammuva(t, KOLI, .8, .9, .5), 0.012 * u


def vene_matriisi(t, maa):
    """Veneen omat metrit (+x keula, +y vasen laita, z ylös, nolla vesirajan keskellä) -> maailma, 4 x 4. Tämä on ainoa paikka, jossa veneen paikka, suunta, kallistus ja nyökkäys lasketaan."""
    import numpy as np
    x, y, su = vene(t, maa); n, h = nyokkays(t, maa); a, b, c = math.radians(90 - su), math.radians(-n), math.radians(kallistus(t)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    M = np.eye(4); M[:3, :3] = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.0]]) @ np.array([[cb, 0, sb], [0, 1.0, 0], [-sb, 0, cb]]) @ np.array([[1.0, 0, 0], [0, cc, -sc], [0, sc, cc]]); M[:3, 3] = x, y, PINTA[maa] + h; return M


def kamera_nyt(nimi, t):
    """(paikka, kohde, mm, ylös) maailmassa hetkellä t: ks. KAMERAN LUVUT."""
    import numpy as np
    q = OTOKSET[nimi]; t = hetki(nimi, t); p, k, mm = q["kamera"]; p, k, y = np.array(p, float), np.array(k, float), np.array([0, 0, 1.0])
    if q.get("veneessa"): m = vene_matriisi(t, q["maa"]); return m[:3, :3] @ p + m[:3, 3], m[:3, :3] @ k + m[:3, 3], mm, m[:3, 2]
    if q["maa"] == "selka": v = vene(q["t"][0], "selka"); s = np.array([v[0], v[1], PINTA["selka"]]); return p + s, k + s, mm, y
    return p, k, mm, y


def karjapolku(y):
    """Vieraan rannan polku kuusten väliin: polun x kohdassa y."""
    import numpy as np
    return .15 + .075 * np.asarray(y, float) + .10 * np.sin(.5 * np.asarray(y, float))


def korkeus(maa, x, y):
    """Maan pinta (m) ilman Blenderiä: koti = sama kaava kuin niitty.maa, vieras = loiva ranta ja metsän reuna."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); S = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
    if maa == "koti":
        d = np.abs(x - .12 * np.sin(.31 * y) * np.clip(np.abs(y) / 4, 0, 1)); d = S(d, .45, 2.05); k = .5 * np.sin(1.1 * x + .7 * y) + .3 * np.sin(2.3 * y - .8 * x + 1.7) + .2 * np.sin(3.1 * x + 2.2 * y + .6); z = .05 * d * k + 1.6 * S(y, 24, 44)
        u = S(-x + 1.6 * np.sin(y * .11), 36, 52); z = z - S(-x, 15, 34) * (np.maximum(z, 0) + .45) - 1.3 * S(y, 58, 76); return z * (1 - u) + (VESI - 1.2) * u
    if maa == "vieras": return np.where(y < 0, np.maximum(.12 * y, -1.4), .62 * (1 - np.exp(-np.maximum(y, 0) * .20)) + .03 * np.sin(1.3 * x + .9 * y) * S(np.abs(x - karjapolku(y)), .3, 1.2) * S(y, .5, 2))
    return np.full(np.broadcast(x, y).shape, VESI - 6.0)


if __name__ == "__main__":
    for t in (131.2, 131.3, 132.2, 142.2, 143.1, 149.5, 151.3, 152.55): print(t, "kallistus", round(kallistus(t), 2), "keula", round(nyokkays(t, "koti")[0], 2), [round(x, 2) for x in vene(t, "koti")])
    for t in (152.65, 154, 169, 176, 209, 224, 227.3): print(t, "kallistus", round(kallistus(t), 2), [round(x, 2) for x in vene(t, "selka")])
