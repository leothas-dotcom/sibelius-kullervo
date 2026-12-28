"""Kohtaus 2, "Kymmenen tikkua" (0:53,2-1:54,5): yksi poika, ei muita ihmisiä. Teema on yksinäisyys. Perustelut ja taulukko: osa2/EHDOTUS.md luvut 2b ja 4f.
Hän haluaa leikkiä piilosta, leikkii sitä yksin niin kuin muita olisi, ja jää lopulta itse piiloon odottamaan, että joku etsisi.
Kymmenen tikkua laudalla: kiven päällä on lauta kuin keinu ja sen matalalla päällä kymmenen tikkua rivissä. Joku potkaisee ylhäällä olevaa päätä, tikut lentävät, muut juoksevat piiloon, ja etsijä lähtee etsimään.
Kamera kulkee vasemmalta oikealle leikkausten yli (Niko 28.12.). Järjestys ja perustelut: EHDOTUS.md luku 4g.

KAKSI PAIKKAA, kummallakin omat metrinsä, z ylös, polun pinta noin 0:
  metsä  (A, B, C): poika kulkee +x suuntaan pitkin polkua y = 0; järvi on +y puolella; metsä loppuu ja niitty alkaa, kun x > 8,5. Otosten A ja B ruudut on maalattu 27.12.: niiden tietoja ei muuteta.
  niitty (L, P, K, T, U, O, V): +y on aurinkoon ja taloon päin; metsän reuna on y < -12,6; leikkipaikka on metsän reunassa: LAUTA ja LASKUPUU.
AURINKO on sama koko kohtauksen: korkeus 10 astetta. Se ei liiku. Kun duuri vaihtuu molliin, pilven varjo liukuu niityn yli (PILVI), ja duurissa aurinko palaa."""
import math

HILJAA = 0.0
KORKEUS = math.radians(10)                                                               # auringon korkeus
AURINKO = dict(metsa=(math.sin(math.radians(54)), math.cos(math.radians(54))), niitty=(0.0, 1.0), maki=(math.sin(math.radians(14)), math.cos(math.radians(14))), rinne=(math.sin(math.radians(14)), math.cos(math.radians(14))))      # vaakasuunta aurinkoon päin kummassakin paikassa
JALKA = .002                                                                             # jalkapohjan korkeus maasta
TALO = dict(y=50.0, harja=5.98, reuna=16.1)
# mitatut hetket (osa2/musiikki/tapahtumat.json, askeleet.json, viisikot_berglund1970_osa2.json)
HUUDOT = [(57.4, 58.5, 59.2), (63.1, 64.25, 64.9), (68.8, 69.9, 70.6)]                      # syttyy, syöksy alkaa, pohjalla
TYONNOT = [71.1, 71.5, 71.9, 74.35, 74.8]
RYOPYT = [78.4, 81.4, 84.4, 87.3]                                                         # neljäs jää kesken
KVINTOLIT = [(89.342, 89.482, 89.622, 89.762, 89.902), (92.29, 92.425, 92.56, 92.695, 92.83), (101.085, 101.225, 101.365, 101.505, 101.645), (103.874, 104.009, 104.144, 104.279, 104.414)]
NAPPAYKSET = [90.1, 90.5, 93.1, 93.5, 95.95, 98.9]
VASTAUKSET = [102.0, 104.8]                                                               # yksi ääni ylhäältä: hän kurkistaa
KUMAHDUKSET = [107.15, 108.1, 109.0]
PUOLISAVEL = 113.8                                                                       # basso laskee puoli sävelaskelta: viimeinen valo lähtee rungosta (V)
POTKUT = [53.2, 100.0]
# leikkipaikka niityn mitoissa
LAUTA = dict(x=.20, y=-8.00, pituus=1.15, leveys=.17, paksuus=.028, kivi=.17, suunta=0.0)      # keskikohta kiven päällä; tikut -x-päässä, joka on alhaalla, ylhäällä oleva +x-pää potkaistaan
KELO = dict(x=-3.1, y=3.0, r=.24, korkeus=6.4, siemen=11)                                   # mäen mänty: sama ikihonka, matalampi ja tuulen taivuttama
LASKUPUU = dict(x=2.55, y=-10.05, r=.31, korkeus=15.0)                                     # iso mänty metsän reunassa
TIKKU = dict(pituus=.26, r=.011)
PUUKKO_HEINASSA = (-2.3, 19.8)                                                           # tähän puukko putoaa heinärinteellä (D18), ja tästä se löytyy kohtauksessa 6
KIVI = dict(x=-4.5, y=30.0, r=.55, h=.36)                                                  # heinärinteen kivi, jolle hän istuu kohtauksessa 6: h = istuimen korkeus
MAEN_KIVET = tuple((x, y, r * 1.25, .6 * r) for x, y, r in ((-4.6, 2.2, .75), (-5.8, .4, .5), (4.9, 1.6, .55), (6.6, -1.2, .8), (-3.4, 5.6, .35), (3.2, 6.6, .42), (-6.5, -9.0, .7), (4.2, -13.0, .6), (-3.8, -18.5, .55)))      # samat kuin maki.laki
HIRVI = dict(x=5.6, y=-17.2, suunta=-125, kaanto=-34.0)                                     # hirven paikka metsän reunassa: kylki poikaan päin, pää häntä kohti
KOIVU = dict(x=4.55, y=-14.9)                                                               # nuori koivu, joka painuu sivuun juuri ennen kuin hirvi näkyy
AUKOT = ((5.6, -17.2, 2.7), (4.6, -15.0, 2.3), (3.8, -13.2, 2.4))                          # tästä puuttuvat metsän reunan kuuset: aukko hirven ja männyn välissä
TUULET = [                                                                               # kapea puuska juoksee heinässä kuin joku: lähtöhetki, reitti, vauhti m/s, puolileveys m; sammuu = kohta reitillä (0-1), jossa se kuolee
    dict(t=78.0, reitti=[(.4, -8.5), (-1.6, -4.6), (-3.9, -1.2), (-5.5, 6.0), (-4.0, 22.0)], v=5.2, lev=1.15), dict(t=81.0, reitti=[(-3.4, -2.6), (-.6, .2), (3.2, 2.2), (6.5, 8.0), (8.0, 24.0)], v=5.2, lev=1.15),
    dict(t=84.0, reitti=[(2.4, 1.2), (.2, 4.6), (-2.2, 8.4), (-3.0, 24.0)], v=5.2, lev=1.15), dict(t=86.9, reitti=[(-1.0, 6.4), (.6, 9.0), (3.0, 13.0)], v=4.0, lev=1.0, sammuu=.55),
    dict(t=103.84, reitti=[(.5, 9.0), (1.5, 1.0), (2.8, -5.5), (3.35, -9.3), (3.9, -13.5)], v=7.0, lev=1.0)]      # D-duurissa se tulee suoraan hänen piiloaan kohti ja menee a-mollin alkaessa ohi
PUUSKA_REUNASSA = dict(t=70.15, reitti=[(9.7, 1.2), (10.2, 4.5), (11.8, 8.5), (14.5, 13.0), (19.0, 19.0)], v=5.2, lev=1.35)      # sama puuska metsän reunasta nähtynä (otos C): sen perään hän ryntää
PILVI = [(79.0, 80.4), (82.0, 85.2), (86.5, 94.0), (106.7, 200.0)]                          # molli: pilven varjo on hänen kohdallaan (alku, loppu)
JALKI = [(0, -12.4), (-0.79, -8.42), (-1.06, -7.52), (-1.43, -6.71), (-1.88, -5.84), (-2.24, -5.07), (-2.63, -4.33), (-2.27, -3.56), (-1.64, -3.00), (-0.96, -2.42), (-0.41, -1.82), (-0.04, -1.04), (-0.33, -0.24), (-0.58, 0.56), (-0.79, 1.28)]      # hänen juoksemansa reitti heinässä: ainoat jäljet; otettu otoksen P liikkeestä (ja leikki.py lukee sen siitä suoraan)
# liikkeen kentät niityn otoksissa (liikkeet.Reitti): liike = tallenteen pätkät peräkkäin, dict(tallenne, ajat = [(musiikin hetki, tallenteen hetki), ...] tai ("seisoo", a, b, alku), alku = milloin se jatkaa edellistä, li = liitoksen pituus s, suunta = 0: -y, 90: +x, 180: +y, kaarre = milloin hän kääntyy siihen suuntaan)
# jatkaa = sama yhtäjaksoinen liike kuin edellisessä otoksessa · ankkuri = (hetki, jalka, paikka): potkaiseva päkiä on silloin tasan siinä · alusta = jalka on laudan päällä (alku, loppu, jalka, korkeus, kallistus) · katso = [(hetki, kohde, voima[, kesto])], kohde piste, ("puuska", i) tai None = niin kuin tallenteessa · hengitys = [(hetki, määrä, tahti)] · reitti = lantion mitattu paikka
_LEIKKI = ((-2.9, -2.6, 1.42), (1.35, -9.4, .92), 34)
OTOKSET = {
    "L": dict(t=(53.2, 57.3), maa="niitty", mita="polkaisee laudan ylhäällä olevan pään maahan tasan 53,2, tikut lentävät; kävelee puun luo, askel näppäyksillä 53,66-55,48, ja laskee otsa runkoa kohti, selkä meihin",
              liike=[dict(tallenne="74_04", ajat=[(53.2, 1.497), (54.2, 2.497)], suunta=43, oma=(.98, 1.02)), dict(tallenne="kavely", mista="142_08", ajat=[53.18, 53.60, 54.05, 54.56, 55.03, 55.48], alku=53.50, li=.10, suunta=33, kaarre=(53.48, 54.2), pituus=.93, jakso=5, vasen=True),
                     dict(tallenne="16_33", suorista=.04, ajat=[(55.03, 1.03), (55.43, 1.71), (56.0, 2.3)], alku=55.08, li=.08, suunta=36), dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 55.8), alku=56.0, li=.3, suunta=36, polvet=True)],
              ankkuri=(53.32, "R", (.68, -7.98)), alusta=[(53.2, 53.80, "R", .064, -17)], katso=[(54.6, (2.80, -10.40, .72), .85, 1.0)],
              reitti=[(53.2, (0.25, -7.74)), (53.7, (0.92, -7.98)), (54.1, (1.31, -8.22)), (54.55, (1.57, -8.67)), (55.0, (1.91, -9.10)), (55.5, (2.10, -9.37)), (57.3, (2.15, -9.38))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(53.2, .50, .50, .92), (57.3, .56, .50, .84)]),
    "N": dict(t=(53.2, 57.25), maa="metsa", mita="lähikuva sivulta: otsa ison kuusen kylkeä vasten ja silmät kiinni, pieni nyökkäys joka näppäyksellä: hän laskee niin kuin piilosen etsijä. Kädet roikkuvat ja jäävät kuvan alle (Niko 28.12.: ei keksittyjä käsien asentoja)",
              liike=[dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 53.2), suunta=180, polvet=True, rauha=.15, paikka=(-2.75, .44))], katso=[(53.2, (-2.75, .98, .93), .9), (53.56, (-2.75, .98, .84), .9, .16), (53.76, (-2.75, .98, .93), .9, .24), (53.98, (-2.75, .98, .84), .9, .16), (54.18, (-2.75, .98, .93), .9, .24), (54.45, (-2.75, .98, .84), .9, .16), (54.65, (-2.75, .98, .93), .9, .24), (54.93, (-2.75, .98, .84), .9, .16), (55.13, (-2.75, .98, .93), .9, .24), (55.38, (-2.75, .98, .84), .9, .16), (55.58, (-2.75, .98, .93), .9, .24), (55.82, (-2.75, .98, .84), .9, .16), (56.02, (-2.75, .98, .93), .9, .24), (56.33, (-2.75, .98, .84), .9, .16), (56.53, (-2.75, .98, .93), .9, .24), (56.83, (-2.75, .98, .84), .9, .16), (57.03, (-2.75, .98, .93), .9, .24)], hengitys=[(53.2, 1.0, 1.2)], ilme=[(53.2, "tyyni", 0.0)], silmat_kiinni=True,
              reitti=[(53.2, -2.75), (57.25, -2.75)], kamera=((-1.05, .16, 1.20), (-2.74, .63, 1.17), 46), koko=(1248, 832), ajo=[(53.2, .50, .50, .98), (57.25, .50, .49, .86)]),
    "A": dict(t=(53.2, 59.3), nakyy=57.25, ruudut=[(96, 148, 2)], maa="metsa", mita="hän on kääntynyt puulta metsään päin (57,25 leikkaus) ja huutaa valoläikässä: täältä tullaan! Hänen takanaan pääskyt lähtevät puista ja syöksyvät järvelle; kukaan ei vastaa",
              kadet=.86, liike=[dict(tallenne="kavely", mista="142_08", ajat=[52.81, 53.24, 53.66, 54.08, 54.55, 55.03, 55.48, 55.92, 56.43, 56.93], suunta=90, pituus=.78, jakso=5, paikka=(-6.95, 0)), dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 57.2), alku=57.3, li=.4, suunta=92, polvet=True, rauha=.15)],
              katso=[(53.2, (3.0, -.2, 1.1), .5), (57.0, (1.4, .5, 5.0), 1.0, .5), (58.7, (3.0, 1.6, 1.6), .8, .9)], hengitys=[(53.2, 1.0, 1.2), (56.8, 2.2, 1.7), (58.6, 1.2, 1.2)],
              reitti=[(53.2, -6.9), (59.3, -2.0)], kamera=((2.3, -1.15, 1.20), (-6.0, .55, 1.02), 34), ilme=[(53.2, "tyyni", 0.0), (57.35, "toivo_ilahtuu", .75), (58.75, "kuuntelee", 2.6)], koko=(1248, 832), ajo=[(53.2, .50, .50, .98), (59.3, .50, .49, .84)]),
    "B": dict(t=(59.3, 69.9), maa="metsa", mita="sivulta: kävelee ja kuuntelee; 62,8 toinen huuto, kovempi, ja pääskyt lähtevät; 66 katsoo yhden ison rungon taakse, ei ketään; 68,8 viulu soi enää heikosti, hän ei huuda vaan katsoo yhden pääskyn perään",
              kadet=.86, liike=[dict(tallenne="kavely", mista="91_22", ajat=[58.3, 58.78, 59.26, 59.76, 60.24, 60.71, 61.19, 61.67, 62.15], suunta=92, pituus=1.0, vasen=True, paikka=(-2.32, .05)),
                     dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 62.2), alku=62.3, li=.35, suunta=100, polvet=True, rauha=.15),
                     dict(tallenne="kavely", mista="142_08", jakso=5, ajat=[64.54, 65.0, 65.48, 65.96, 66.42], alku=64.75, li=.25, suunta=72, pituus=.90, kaarre=(64.6, 65.5)),
                     dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 66.4), alku=66.45, li=.35, suunta=140, polvet=True, rauha=.15, kaarre=(66.3, 67.2)),
                     dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 68.7), alku=68.85, li=.35, suunta=165, polvet=True, rauha=.15)],
              katso=[(59.3, (4.2, 1.9, 1.05), .85), (62.4, (3.2, 1.6, 5.2), 1.0, .5), (64.6, (3.7, 1.5, 1.05), .85, 1.0), (66.5, (4.0, 2.6, .95), .85, 1.0), (68.8, (.1, 3.2, 3.4), .85, .9)], hengitys=[(59.3, 1.0, 1.2), (62.2, 2.6, 1.8), (64.4, 1.3, 1.3)],
              reitti=[(59.3, -.9), (69.9, 3.3)], kamera=((1.9, -6.6, 1.45), (1.9, 3.0, 1.16), 30), koko=(1440, 960), ajo=[(59.3, .43, .53, .80), (69.9, .55, .53, .76)]),
    "C": dict(t=(69.9, 76.4), maa="metsa", mita="70,2 puiden välistä näkyy, että heinä liikkuu niityllä kuin joku juoksisi siinä; 71,1 hän ryntää perään: kolme työntöä ovat kolme ensimmäistä juoksuaskelta, 74,35 ja 74,8 hidastavat askeleet jo valon puolella; 75,3 seisoo auringossa, ja kamera jatkaa oikealle, niin että niitty aukeaa hänen edellään",
              suunta=90, liike=[("104_08", [(69.88, 0.0), (72.31, 2.49)], False, 0), ("104_09", [(72.31, .29), (73.21, 1.19)], True, .10), ("104_09", [(73.21, .35), (74.35, 1.51), (74.80, 1.91), (75.8, 2.88), (99, 2.89)], True, .10)], ankkuri=(70.6, (3.30, .20)),
              reitti=[(70.6, 3.67), (75.2, 11.45)], kamera=((7.95, -6.2, 1.45), (7.95, 3.0, 1.95), 17.11), koko=(2592, 1344), ajo=[(69.9, .415, .545, .58), (71.0, .418, .545, .58), (73.0, .52, .58, .45), (74.8, .665, .60, .358), (75.3, .705, .60, .360), (76.4, .775, .60, .366)]),
    "P": dict(t=(76.4, 86.6), maa="niitty", mita="seisoo auringossa ja hengästyneenä nauraa; tuuli juoksee heinässä kuin joku, ja hän juoksee sen perässä kolmesti (ryöpyt 78,4, 81,4, 84,4), aina pysähtyen: siellä ei ollut ketään",
              liike=[dict(tallenne="104_09", ajat=[(75.8, 2.88), (99, 2.89)], peili=True, suunta=180, oma=(2.6, 2.88), paikka=(-.80, -8.45)), dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 76.6), alku=77.2, li=.5, suunta=180, polvet=True), dict(tallenne="143_03", ajat=[(78.4, 1.10), (79.3, 2.0)], alku=78.25, li=.15, suunta=205, kaarre=(78.2, 79.0)), dict(tallenne="143_02", ajat=[(79.11, .243), (80.55, 1.683)], alku=79.11, li=.05, suunta=205),
                     dict(tallenne="40_10", ajat=[(80.1, 2.2), (81.5, 3.6)], alku=80.2, li=.2, suunta=205, oma=(.1, .6)), dict(tallenne="143_03", ajat=[(81.4, 1.10), (82.3, 2.0)], alku=81.35, li=.15, suunta=133, kaarre=(81.3, 82.0)), dict(tallenne="127_21", ajat=[(81.677, .027), (83.45, 1.80)], alku=81.68, li=.06, suunta=133),
                     dict(tallenne="40_11", ajat=[(83.4, 9.3), (84.5, 10.4)], alku=83.45, li=.2, suunta=133, oma=(.1, .6)), dict(tallenne="143_03", ajat=[(84.4, 1.10), (85.3, 2.0)], alku=84.33, li=.18, suunta=198, kaarre=(84.3, 85.0)), dict(tallenne="104_57", ajat=[(84.66, .21), (87.5, 3.05)], alku=84.66, li=.05, suunta=198),
                     dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 86.3), alku=86.6, li=.35, suunta=192, polvet=True)],
              katso=[(78.0, ("puuska", 0), .8), (79.7, None, 0), (81.0, ("puuska", 1), .8), (82.9, None, 0), (84.0, ("puuska", 2), .8), (86.0, None, 0), (86.9, ("puuska", 3), .6)], hengitys=[(76.4, 2.0, 2.6), (78.4, 1.4, 2.2), (86.0, 1.8, 2.6), (89.3, 1.4, 1.6)],
              reitti=[(76.4, (-0.79, -8.42)), (78.4, (-0.82, -8.37)), (78.8, (-1.04, -7.59)), (79.2, (-1.81, -5.97)), (79.6, (-2.43, -4.66)), (81.4, (-2.58, -4.43)), (81.8, (-2.53, -3.80)), (82.3, (-1.59, -2.96)), (82.8, (-0.67, -2.16)), (84.4, (-0.17, -1.63)), (84.8, (-0.12, -0.84)), (85.3, (-0.51, 0.34)), (85.8, (-0.74, 1.00)), (86.6, (-0.79, 1.28))], kamera=((1.3, -15.5, 3.0), (-1.2, 30.0, 4.2), 26), koko=(1440, 960), ajo=[(76.4, .50, .53, .96), (86.6, .50, .55, .80)]),
    "K": dict(t=(86.6, 89.3), maa="niitty", mita="korkealta talon puolelta: iso niitty, tumma metsän reuna, pieni poika keskellä, ja heinässä vain yhdet jäljet, hänen omansa; neljäs puuska kuolee, mikään ei liiku",
              jatkaa="P",
              reitti=[(86.6, (-0.79, 1.28)), (89.3, (-0.82, 1.26))], kamera=((4.5, 25.5, 15.0), (-.9, -3.2, 0.0), 46), koko=(1680, 1120), ajo=[(86.6, .50, .52, .58), (89.3, .50, .50, .84)]),
    "T": dict(t=(89.3, 94.2), maa="niitty", mita="lauta läheltä, hänen jalkansa sen takana: viisi tikkua kopsahtaa riviin (89,34-89,90), kahdella näppäyksellä (90,1 ja 90,5) kaksi pientä askelta laudan viertä, toiset viisi (92,29-92,83), seuraavilla näppäyksillä (93,1 ja 93,5) hän kääntyy niitylle päin odottamaan; hiljaisuus ja valmis rivi",
              kadet=.86, liike=[dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 88.8), suunta=270, polvet=True, paikka=(-.5, -7.2)), dict(tallenne="kavely", mista="91_17", ajat=[89.7, 90.1, 90.5, 90.9], alku=89.8, li=.12, suunta=270, pituus=.75, vasen=True), dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 90.2), alku=90.55, li=.3, suunta=270, polvet=True),
                     dict(tallenne="69_16", peili=True, ajat=[(92.88, 0.02), (93.1, .24), (93.51, .69), (93.87, 1.05), (94.32, 1.5)], alku=92.95, li=.08, suunta=170, oma=(1.4, 1.7), kaarre=(92.9, 93.9))],
              reitti=[(89.3, (-0.36, -7.42)), (89.9, (-0.32, -7.58)), (90.6, (-0.98, -7.61)), (93.1, (-1.00, -7.66)), (94.2, (-1.11, -7.52))], kamera=((.62, -9.55, .74), (-.30, -7.9, .16), 48), koko=(1152, 768), ajo=[(89.3, .50, .50, .94), (94.2, .50, .50, .86)]),
    "U": dict(t=(94.2, 104.8), maa="niitty", mita="sama kuva kuin L, yksi pitkä otos: seisoo laudan vieressä ja katsoo kauas toiseen suuntaan ja toiseen, kukaan ei tule; 98,9 päättää; 100,0 potkaisee ja juoksee itse puun taakse; tikut putoavat viisi (101,1) ja viisi (103,9), ja kummankin jälkeen hän kurkistaa (102,0 ja 104,8)",
              jatkaa="T", liike=[dict(tallenne="40_11", ajat=[(95.2, 7.24), (98.9, 10.94), (99.4, 11.44)], alku=95.0, li=.4, suunta=170, oma=(7.6, 8.4)), dict(tallenne="74_04", ajat=[(98.9, .397), (100.0, 1.497), (100.1, 1.6), (100.6, 2.1)], alku=98.95, li=.12, suunta=43, oma=(.98, 1.02), kaarre=(98.85, 99.8)),
                     dict(tallenne="143_03", ajat=[(100.127, 1.293), (100.80, 1.966)], alku=100.13, li=.08, suunta=53, kaarre=(100.12, 100.6)), dict(tallenne="143_02", ajat=[(100.644, .243), (102.05, 1.65)], alku=100.65, li=.05, suunta=53, kierto=[(100.78, 0), (101.18, -70)]),
                     dict(tallenne="74_10", ajat=[(101.3, .4), (101.9, .98), (102.3, 1.08), (102.7, 1.2), (103.1, 1.35)], alku=101.45, li=.12, suunta=216, oma=(.4, .9), kaarre=(101.4, 101.88), irti=(101.3, 101.9), paikka=(3.09, -10.62)),
                     dict(tallenne="74_10", ajat=[(102.6, 2.2), (105.2, 2.72)], alku=103.1, li=.3, suunta=216, oma=(.4, .9)), dict(tallenne="74_10", ajat=[(104.6, 1.35), (105.0, 1.2), (105.4, 1.08), (105.8, .95), (106.5, .5)], alku=104.75, li=.3, suunta=216, oma=(.4, .9))],
              katso=[(101.9, (-1.5, -6.0, .8), .8, .9)],
              ankkuri=(100.15, "R", (.68, -7.98)), alusta=[(100.0, 100.32, "R", .064, -17)],
              reitti=[(94.2, (-1.11, -7.52)), (95.0, (-1.12, -7.55)), (98.9, (-1.09, -7.56)), (99.5, (-0.70, -7.35)), (100.0, (0.23, -7.78)), (100.3, (0.79, -7.99)), (100.7, (2.29, -8.91)), (100.95, (3.04, -9.66)), (101.2, (3.10, -10.27)), (101.9, (3.08, -10.67)), (102.3, (3.10, -10.64)), (103.1, (3.25, -10.48)), (103.6, (3.26, -10.46)), (104.7, (3.26, -10.48)), (105.1, (3.17, -10.57)), (105.7, (3.08, -10.66))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(94.2, .47, .50, .80), (99.0, .47, .50, .80), (101.5, .54, .50, .90), (104.8, .56, .50, .86)]),
    "O": dict(t=(104.8, 108.1), maa="niitty", mita="puun takaa niitylle: kaukana heinä alkaa liikkua, hän vetäytyy piiloon; duurissa ura tulee suoraan häntä kohti kuin joku etsisi; 106,7 molli, se menee puun ohi metsään, eikä siellä ole ketään",
              jatkaa="U", liike=[dict(tallenne="82_08", ajat=("seisoo", 3.4, 7.9, 106.3), alku=106.3, li=.4, suunta=216, polvet=True, rauha=.15)], katso=[(106.5, ("puuska", 4), .65, .9), (107.6, (1.0, -5.0, .9), .9, 1.1)],
              reitti=[(105.7, (3.08, -10.66)), (106.2, (3.10, -10.68)), (106.7, (3.13, -10.71)), (108.1, (3.08, -10.66))], kamera=((4.35, -14.1, 1.50), (.9, -4.5, .40), 34), koko=(1344, 896), ajo=[(104.8, .50, .50, .95), (108.1, .50, .50, .98)]),
    "W": dict(t=(108.1, 111.3), maa="niitty", mita="lähikuva niityn puolelta: puolet kasvoista rungon takaa; hän katsoo, odottaa, katse laskee: kukaan ei tullut etsimään",
              jatkaa="O", liike=[dict(tallenne="74_10", ajat=[(107.2, .85), (107.75, .95), (108.3, 1.06), (109.2, 1.115), (111.3, 1.12), (113.0, 1.19), (114.7, 1.195)], alku=107.4, li=.3, suunta=216, oma=(.4, .9))], katso=[(109.6, (1.6, -8.6, .35), .8, 1.3)], hengitys=[(94.2, 1.0, 1.2), (102.0, 1.2, 1.5), (108.0, 1.0, 1.1)],
              reitti=[(108.1, (3.08, -10.66)), (109.5, (3.12, -10.62)), (111.3, (3.13, -10.61))], kamera=((2.36, -8.2, 1.20), (3.08, -10.6, 1.19), 140), koko=(1344, 896), ajo=[(108.1, .40, .48, .80), (111.3, .37, .48, .74)], ilme=[(108.1, "odotus_paa_painuu", 0.0)], kynnys=.008, aurinko=(.35, 20), heijaste=[(108.1, 26.0)]),
    "V": dict(t=(111.3, 114.5), maa="niitty", mita="pilven varjossa: tyhjä lauta ja hajallaan olevat tikut edessä, takana puu, jonka takaa näkyy vielä vähän valkoista paitaa; hän on yhä piilossa",
              jatkaa="W",
              reitti=[(111.3, (3.13, -10.61)), (114.5, (3.19, -10.56))], kamera=((-1.55, -5.75, .62), (1.9, -10.0, .80), 36), koko=(1248, 832), ajo=[(111.3, .50, .50, .98), (114.5, .51, .49, .88)]),
}
OTOKSET["Z"] = dict(t=(96.0, 97.0), maa="niitty", mita="koekuva: puukko vyöllä läheltä", liike=[dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 96.0), suunta=0, polvet=True, paikka=(-.8, 1.3))], katso=[(96.0, None, 0)], hengitys=[(96.0, 1.0, 1.2)], reitti=[(96.0, (-.8, 1.3)), (97.0, (-.8, 1.3))], kamera=((-1.75, 2.25, 1.02), (-.86, 1.36, .74), 62), koko=(1152, 768), ajo=[(96.0, .5, .5, 1.0), (97.0, .5, .5, 1.0)])
OTOKSET["X"] = dict(t=(152.6, 154.0), maa="maki", mita="koekuva: näkymä laelta", liike=[dict(tallenne="82_08", rauha=.15, ajat=("seisoo", 3.4, 7.9, 152.6), suunta=180, polvet=True, paikka=(.4, 1.2))], katso=[(152.6, None, 0)], hengitys=[(152.6, 1.0, 1.2)], reitti=[(152.6, (.4, 1.2)), (154.0, (.4, 1.2))], kamera=((.9, -5.2, 1.75), (.2, 10.0, .15), 27), koko=(1536, 1024), ajo=[(152.6, .5, .5, 1.0), (154.0, .5, .5, 1.0)])
JARJESTYS = "NABCPKTUOWV"                                                              # L (sama tikkupeli jo alussa) jäi pois 28.12.: Niko, tikut vain kerran ja varjosta varjoon. Tieto säilyy, koska leikki.py laskee siitä, mihin tikut ovat aiemmin pudonneet
VALOTUS = dict(L=-.45, K=-.40, U=-.45, V=-.35)                                               # aurinko paistaa suoraan hänen kasvoilleen: kuva otetaan tummempana, ja maalari nostaa maiseman takaisin
# haarapääskyt, samat kuin kohtauksen 1 alussa: otos -> [(siemen, [(hetki, x, y, etäisyys kamerasta m)])], x ja y taulun osina. Huuto: syttyy (lehahdus latvasta), soi (liito ylhäällä), syöksyy (alas veden yli)
def _parvi(huuto, n, latva, kaarto, pohja, siemen):
    import random
    a, b, c = HUUDOT[huuto]; r = random.Random(siemen); L = []
    for k in range(n):
        v, x, y, e = .12 * k, .055 * ((k * 2.4) % 1.7 - .8) + r.uniform(-.01, .01), .075 * ((k * 1.3) % 1.6 - .7) + r.uniform(-.015, .015), 1.1 * ((k * .7) % 1.4 - .7); L.append((siemen + k, [(a - .05 + v, latva[0] + .3 * x, latva[1] + .3 * y, latva[2] + e), (a + .45 + v, (latva[0] + kaarto[0]) / 2 + x, kaarto[1] + .10 + y, (latva[2] + kaarto[2]) / 2 + e), (b + .3 * v, kaarto[0] + x, kaarto[1] + y, kaarto[2] + e), ((b + c) / 2 + .5 * v, (kaarto[0] + pohja[0]) / 2 + .7 * x, (kaarto[1] * .45 + pohja[1] * .55) + y, (kaarto[2] + pohja[2]) / 2 + .6 * e), (c + .12 + .5 * v, pohja[0] + x, pohja[1] + .5 * y, pohja[2] + .4 * e)]))
    return L


LINNUT = {"A": _parvi(0, 3, (.50, .30, 10.5), (.425, .17, 7.6), (.31, .60, 5.2), 3), "B": _parvi(1, 4, (.33, .27, 10.0), (.41, .19, 7.8), (.53, .52, 5.9), 11) + _parvi(2, 1, (.35, .24, 10.0), (.41, .19, 8.0), (.47, .36, 7.0), 23)}


def polku(maa, x, y):
    """Etäisyys polun keskiviivasta (m): polku mutkittelee vain muutaman kymmenen senttiä."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float)
    if maa == "rinne": return np.full(np.broadcast(x, y).shape, 3.0)                       # ei polkua: pelkkää heinää
    if maa == "maki": return np.abs(x - .5 * np.sin(.16 * y) * np.clip(-y / 8, 0, 1))
    return np.abs(y - .10 * np.sin(.55 * x)) if maa == "metsa" else np.abs(x - .12 * np.sin(.31 * y) * np.clip(np.abs(y) / 4, 0, 1))


def korkeus(maa, x, y):
    """Maan pinta (m) ilman Blenderiä: sama funktio jaloille, maaverkolle, puille ja heinälle. Polku on tasainen, sivuilla matalia kumpuja; talo on matalalla kumpareella."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.clip((polku(maa, x, y) - .45) / 1.6, 0, 1); d = d * d * (3 - 2 * d); k = .5 * np.sin(1.1 * x + .7 * y) + .3 * np.sin(2.3 * y - .8 * x + 1.7) + .2 * np.sin(3.1 * x + 2.2 * y + .6)
    if maa == "maki":                                                                     # ylämäki etelästä (17 prosenttia), tasainen laki, pohjoisreunalla jyrkkä pudotus metsän ylle
        p = lambda u: np.maximum(u, 0) ** 2 / (np.maximum(u, 0) + 3.0); return -.17 * p(-y - 2.5) - .85 * p(y - 5.5) - .05 * p(np.abs(x) - 6) - .0 + (.16 * np.sin(.55 * x + .3 * y) * np.sin(.41 * y - .2 * x + 1) + .06 * np.sin(1.3 * x + 1.7 * y)) * np.clip(polku(maa, x, y) / 2.5, .12, 1)
    if maa == "rinne":                                                                    # pitkä heinärinne mäen laelta alas rantaan (+y): 17 prosenttia, y = 100 on järven ranta
        p = lambda u: np.maximum(u, 0) ** 2 / (np.maximum(u, 0) + 4.0); return -.17 * (p(y) - p(y - 98)) + .10 * np.sin(.21 * x + .13 * y) * np.sin(.17 * y - .11 * x + 1) + .02 * k
    if maa == "metsa": u = np.clip((y - 6) / 8, 0, 1); w = np.clip((-x - 7) / 6, 0, 1); return .13 * d * (1 + k) * np.clip((9.5 - x) / 3, .15, 1) - .9 * u * u * (3 - 2 * u) - .9 * w * w * (3 - 2 * w)
    u = np.clip((y - 24) / 20, 0, 1); return .05 * d * k + 1.6 * u * u * (3 - 2 * u)



def _lisaa():
    """Muiden kohtausten otokset samaan luetteloon: osa2/kohtaus5/*.py (nimet D1, D2, ...). JARJESTYS5 on kohtauksen 5 järjestys."""
    import importlib.util, pathlib
    K5 = {}
    for f in sorted((pathlib.Path(__file__).resolve().parents[1] / "kohtaus5").glob("[a-z]*.py")): s = importlib.util.spec_from_file_location("k5_" + f.stem, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); K5.update(m.OTOKSET)
    OTOKSET.update(K5); return sorted(K5, key=lambda n: K5[n]["t"][0])


JARJESTYS5 = _lisaa()

if __name__ == "__main__":
    for o in JARJESTYS: q = OTOKSET[o]; print(o, q.get("nakyy", q["t"][0]), "-", q["t"][1], q["maa"], "|", q["mita"][:110])
