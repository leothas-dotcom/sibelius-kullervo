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
AURINKO = dict(metsa=(math.sin(math.radians(54)), math.cos(math.radians(54))), niitty=(0.0, 1.0))      # vaakasuunta aurinkoon päin kummassakin paikassa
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
LASKUPUU = dict(x=2.55, y=-10.05, r=.31, korkeus=15.0)                                     # iso mänty metsän reunassa
TIKKU = dict(pituus=.26, r=.011)
TUULET = [                                                                               # kapea puuska juoksee heinässä kuin joku: lähtöhetki, reitti, vauhti m/s, puolileveys m; sammuu = kohta reitillä (0-1), jossa se kuolee
    dict(t=78.0, reitti=[(.4, -8.5), (-1.6, -4.6), (-3.9, -1.2), (-5.5, 6.0), (-4.0, 22.0)], v=5.2, lev=1.15), dict(t=81.0, reitti=[(-3.4, -2.6), (-.6, .2), (3.2, 2.2), (6.5, 8.0), (8.0, 24.0)], v=5.2, lev=1.15),
    dict(t=84.0, reitti=[(2.4, 1.2), (.2, 4.6), (-2.2, 8.4), (-3.0, 24.0)], v=5.2, lev=1.15), dict(t=86.9, reitti=[(-1.0, 6.4), (.6, 9.0), (3.0, 13.0)], v=4.0, lev=1.0, sammuu=.55),
    dict(t=103.84, reitti=[(.5, 9.0), (1.5, 1.0), (2.8, -5.5), (3.35, -9.3), (3.9, -13.5)], v=7.0, lev=1.0)]      # D-duurissa se tulee suoraan hänen piiloaan kohti ja menee a-mollin alkaessa ohi
PILVI = [(79.0, 80.4), (82.0, 85.2), (86.5, 94.0), (106.7, 200.0)]                          # molli: pilven varjo on hänen kohdallaan (alku, loppu)
JALKI = [(0, -12.4), (-0.79, -8.42), (-1.05, -7.52), (-1.42, -6.71), (-1.87, -5.84), (-2.23, -5.07), (-2.62, -4.33), (-2.26, -3.56), (-1.63, -3.00), (-0.95, -2.42), (-0.39, -1.82), (-0.03, -1.04), (-0.32, -0.24), (-0.57, 0.56), (-0.77, 1.28)]      # hänen juoksemansa reitti heinässä: ainoat jäljet; otettu otoksen P liikkeestä (ja leikki.py lukee sen siitä suoraan)
# liikkeen kentät niityn otoksissa (liikkeet.Reitti): liike = tallenteen pätkät peräkkäin, dict(tallenne, ajat = [(musiikin hetki, tallenteen hetki), ...] tai ("seisoo", a, b, alku), alku = milloin se jatkaa edellistä, li = liitoksen pituus s, suunta = 0: -y, 90: +x, 180: +y, kaarre = milloin hän kääntyy siihen suuntaan)
# jatkaa = sama yhtäjaksoinen liike kuin edellisessä otoksessa · ankkuri = (hetki, jalka, paikka): potkaiseva päkiä on silloin tasan siinä · alusta = jalka on laudan päällä (alku, loppu, jalka, korkeus, kallistus) · katso = [(hetki, kohde, voima[, kesto])], kohde piste, ("puuska", i) tai None = niin kuin tallenteessa · hengitys = [(hetki, määrä, tahti)] · reitti = lantion mitattu paikka
_LEIKKI = ((-2.9, -2.6, 1.42), (1.35, -9.4, .92), 34)
OTOKSET = {
    "L": dict(t=(53.2, 57.3), maa="niitty", mita="polkaisee laudan ylhäällä olevan pään maahan tasan 53,2, tikut lentävät; kävelee puun luo, askel näppäyksillä 53,66-55,48, ja laskee otsa runkoa kohti, selkä meihin",
              liike=[dict(tallenne="74_04", ajat=[(53.2, 1.497), (54.2, 2.497)], suunta=43, oma=(.98, 1.02)), dict(tallenne="kavely", mista="142_08", ajat=[53.18, 53.60, 54.05, 54.56, 55.03, 55.48], alku=53.50, li=.10, suunta=33, kaarre=(53.48, 54.2), pituus=.93, jakso=5, vasen=True),
                     dict(tallenne="16_33", suorista=.04, ajat=[(55.03, 1.03), (55.43, 1.71), (56.0, 2.3)], alku=55.08, li=.08, suunta=36), dict(tallenne="113_16", ajat=("seisoo", 2.3, 5.6, 55.8), alku=56.0, li=.3, suunta=36, polvet=True)],
              ankkuri=(53.32, "R", (.68, -7.98)), alusta=[(53.2, 53.80, "R", .064, -17)], katso=[(54.6, (2.80, -10.40, .72), .85, 1.0)],
              reitti=[(53.2, (0.25, -7.74)), (53.7, (0.92, -7.98)), (54.1, (1.31, -8.22)), (54.55, (1.57, -8.67)), (55.0, (1.91, -9.10)), (55.5, (2.10, -9.37)), (57.3, (2.14, -9.38))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(53.2, .50, .50, .92), (57.3, .56, .50, .84)]),
    "A": dict(t=(53.2, 59.3), maa="metsa", mita="järven varjosta suoraan varjoisaan metsään: kävelee rannasta kohti kameraa, askel joka näppäyksellä; huudolla auringossa 57,3-58,5; katoaa lähellä olevan rungon taakse 59,2",
              suunta=90, liike=("kavely", "142_08", 53.1, 59.4, .78, 5), nolla=(("kavely", .06), -.06), kadet=.76, ankkuri=(59.25, (-.35, 0)), jaloista=False,
              reitti=[(53.2, -6.9), (59.3, -.3)], kamera=((2.3, -1.15, 1.20), (-6.0, .55, 1.02), 34), koko=(1248, 832), ajo=[(53.2, .50, .50, .98), (59.3, .50, .49, .84)]),
    "B": dict(t=(59.3, 70.6), maa="metsa", mita="yksi pitkä otos sivulta: hän etsii jotakuta: katsoo yhden rungon taakse, siellä ei ole ketään; toisella huudolla pääskyt lehahtavat; katsoo toisen rungon taakse; kolmannella huudolla yksi pääsky, ja hän jää seisomaan",
              suunta=90, liike=[("91_18", [(57.6, 0.0), (77.6, 20.0)], False, 0)], nolla=(("kavely", 59.3, 59.9), 0.0), ankkuri=(59.3, (-.12, 0)),
              reitti=[(59.3, -.15), (70.6, 3.63)], kamera=((1.9, -6.6, 1.45), (1.9, 3.0, 1.16), 30), koko=(1440, 960), ajo=[(59.3, .43, .53, .80), (70.6, .55, .53, .76)]),
    "C": dict(t=(70.6, 76.4), maa="metsa", mita="juoksee: kolme työntöä ovat kolme ensimmäistä juoksuaskelta, 74,35 ja 74,8 hidastavat askeleet jo valon puolella; 75,3 seisoo auringossa, ja kamera jatkaa oikealle, niin että niitty aukeaa hänen edellään",
              suunta=90, liike=[("104_08", [(69.88, 0.0), (72.31, 2.49)], False, 0), ("104_09", [(72.31, .29), (73.21, 1.19)], True, .10), ("104_09", [(73.21, .35), (74.35, 1.51), (74.80, 1.91), (75.8, 2.88), (99, 2.89)], True, .10)], ankkuri=(70.6, (3.55, .15)),
              reitti=[(70.6, 3.67), (75.2, 11.45)], kamera=((7.95, -6.2, 1.45), (7.95, 3.0, 1.95), 17.11), koko=(2592, 1344), ajo=[(70.6, .298, .60, .358), (71.6, .368, .60, .358), (74.8, .665, .60, .358), (75.3, .705, .60, .360), (76.4, .775, .60, .366)]),
    "P": dict(t=(76.4, 86.6), maa="niitty", mita="seisoo auringossa ja hengästyneenä nauraa; tuuli juoksee heinässä kuin joku, ja hän juoksee sen perässä kolmesti (ryöpyt 78,4, 81,4, 84,4), aina pysähtyen: siellä ei ollut ketään",
              liike=[dict(tallenne="104_09", ajat=[(75.8, 2.88), (99, 2.89)], peili=True, suunta=180, oma=(2.6, 2.88), paikka=(-.80, -8.45)), dict(tallenne="113_16", ajat=("seisoo", 2.3, 5.6, 76.6), alku=77.2, li=.5, suunta=180, polvet=True), dict(tallenne="143_03", ajat=[(78.4, 1.10), (79.3, 2.0)], alku=78.25, li=.15, suunta=205, kaarre=(78.2, 79.0)), dict(tallenne="143_02", ajat=[(79.11, .243), (80.55, 1.683)], alku=79.11, li=.05, suunta=205),
                     dict(tallenne="40_10", ajat=[(80.1, 2.2), (81.5, 3.6)], alku=80.2, li=.2, suunta=205, oma=(.1, .6)), dict(tallenne="143_03", ajat=[(81.4, 1.10), (82.3, 2.0)], alku=81.35, li=.15, suunta=133, kaarre=(81.3, 82.0)), dict(tallenne="127_21", ajat=[(81.677, .027), (83.45, 1.80)], alku=81.68, li=.06, suunta=133),
                     dict(tallenne="40_11", ajat=[(83.4, 9.3), (84.5, 10.4)], alku=83.45, li=.2, suunta=133, oma=(.1, .6)), dict(tallenne="143_03", ajat=[(84.4, 1.10), (85.3, 2.0)], alku=84.33, li=.18, suunta=198, kaarre=(84.3, 85.0)), dict(tallenne="104_57", ajat=[(84.66, .21), (87.5, 3.05)], alku=84.66, li=.05, suunta=198),
                     dict(tallenne="113_16", ajat=("seisoo", 2.3, 5.6, 86.3), alku=86.6, li=.35, suunta=192, polvet=True)],
              katso=[(78.0, ("puuska", 0), .8), (79.7, None, 0), (81.0, ("puuska", 1), .8), (82.9, None, 0), (84.0, ("puuska", 2), .8), (86.0, None, 0), (86.9, ("puuska", 3), .6)], hengitys=[(76.4, 2.0, 2.6), (78.4, 1.4, 2.2), (86.0, 1.8, 2.6), (89.3, 1.4, 1.6)],
              reitti=[(76.4, (-0.79, -8.42)), (78.4, (-0.82, -8.38)), (78.8, (-1.03, -7.59)), (79.2, (-1.80, -5.97)), (79.6, (-2.42, -4.66)), (81.4, (-2.57, -4.43)), (81.8, (-2.52, -3.80)), (82.3, (-1.58, -2.96)), (82.8, (-0.66, -2.16)), (84.4, (-0.16, -1.63)), (84.8, (-0.11, -0.84)), (85.3, (-0.50, 0.34)), (85.8, (-0.72, 1.00)), (86.6, (-0.78, 1.28))], kamera=((1.3, -15.5, 3.0), (-1.2, 30.0, 4.2), 26), koko=(1440, 960), ajo=[(76.4, .50, .53, .96), (86.6, .50, .55, .80)]),
    "K": dict(t=(86.6, 89.3), maa="niitty", mita="korkealta talon puolelta: iso niitty, tumma metsän reuna, pieni poika keskellä, ja heinässä vain yhdet jäljet, hänen omansa; neljäs puuska kuolee, mikään ei liiku",
              jatkaa="P",
              reitti=[(86.6, (-0.78, 1.28)), (89.3, (-0.78, 1.25))], kamera=((4.5, 25.5, 15.0), (-.9, -3.2, 0.0), 46), koko=(1680, 1120), ajo=[(86.6, .50, .52, .58), (89.3, .50, .50, .84)]),
    "T": dict(t=(89.3, 94.2), maa="niitty", mita="lauta läheltä, hänen jalkansa sen takana: viisi tikkua kopsahtaa riviin (89,34-89,90), kahdella näppäyksellä (90,1 ja 90,5) kaksi pientä askelta laudan viertä, toiset viisi (92,29-92,83), seuraavilla näppäyksillä (93,1 ja 93,5) hän kääntyy niitylle päin odottamaan; hiljaisuus ja valmis rivi",
              liike=[dict(tallenne="113_16", ajat=("seisoo", 2.3, 5.6, 88.8), suunta=270, polvet=True, paikka=(-.5, -7.2)), dict(tallenne="kavely", mista="142_08", ajat=[89.65, 90.1, 90.5, 90.95], alku=89.85, li=.12, suunta=270, pituus=.5, jakso=5), dict(tallenne="113_16", ajat=("seisoo", 2.3, 5.6, 90.2), alku=90.55, li=.3, suunta=270, polvet=True),
                     dict(tallenne="69_16", peili=True, ajat=[(92.88, 0.02), (93.1, .24), (93.5, .69), (93.85, 1.05), (94.3, 1.5)], alku=92.95, li=.08, suunta=170, oma=(1.4, 1.7), kaarre=(92.9, 93.9))],
              reitti=[(89.3, (-0.45, -7.60)), (89.9, (-0.43, -7.62)), (90.6, (-0.96, -7.62)), (93.1, (-1.00, -7.66)), (94.2, (-1.11, -7.52))], kamera=((.62, -9.55, .74), (-.30, -7.9, .16), 48), koko=(1152, 768), ajo=[(89.3, .50, .50, .94), (94.2, .50, .50, .86)]),
    "U": dict(t=(94.2, 105.7), maa="niitty", mita="sama kuva kuin L, yksi pitkä otos: seisoo laudan vieressä ja katsoo kauas toiseen suuntaan ja toiseen, kukaan ei tule; 98,9 päättää; 100,0 potkaisee ja juoksee itse puun taakse; tikut putoavat viisi (101,1) ja viisi (103,9), ja kummankin jälkeen hän kurkistaa (102,0 ja 104,8)",
              jatkaa="T", liike=[dict(tallenne="40_11", ajat=[(95.2, 7.24), (98.9, 10.94), (99.4, 11.44)], alku=95.0, li=.4, suunta=170, oma=(7.6, 8.4)), dict(tallenne="74_04", ajat=[(98.9, .397), (100.0, 1.497), (100.1, 1.6), (100.6, 2.1)], alku=98.95, li=.12, suunta=43, oma=(.98, 1.02), kaarre=(98.85, 99.8)),
                     dict(tallenne="143_03", ajat=[(100.127, 1.293), (100.80, 1.966)], alku=100.13, li=.08, suunta=53, kaarre=(100.12, 100.6)), dict(tallenne="143_02", ajat=[(100.644, .243), (102.05, 1.65)], alku=100.65, li=.05, suunta=53, kierto=[(100.78, 0), (101.18, -70)]),
                     dict(tallenne="74_10", ajat=[(101.0, .2), (101.86, 1.0), (102.42, 1.56), (102.98, 1.0), (103.48, .5)], alku=101.45, li=.12, suunta=216, oma=(.2, .9), kaarre=(101.4, 101.88), irti=(101.3, 101.9), paikka=(3.09, -10.62)),
                     dict(tallenne="74_11", ajat=[(103.7, 0.0), (104.69, 1.0), (105.24, 1.55), (105.79, 1.0), (106.6, .2)], alku=103.85, li=.15, suunta=216, oma=(.02, .8), irti=(103.6, 104.1), paikka=(2.96, -10.78))],
              ankkuri=(100.15, "R", (.68, -7.98)), alusta=[(100.0, 100.32, "R", .064, -17)],
              reitti=[(94.2, (-1.11, -7.52)), (95.0, (-1.12, -7.55)), (98.9, (-1.09, -7.56)), (99.5, (-0.70, -7.35)), (100.0, (0.23, -7.78)), (100.3, (0.79, -7.99)), (100.7, (2.29, -8.91)), (100.95, (3.04, -9.66)), (101.2, (3.10, -10.27)), (101.9, (3.09, -10.66)), (102.3, (3.25, -10.50)), (103.1, (3.08, -10.67)), (103.6, (3.10, -10.68)), (104.7, (2.89, -10.77)), (105.1, (2.63, -10.92)), (105.7, (2.78, -10.82))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(94.2, .47, .50, .80), (99.0, .47, .50, .80), (101.5, .54, .50, .90), (105.7, .56, .50, .86)]),
    "O": dict(t=(105.7, 108.1), maa="niitty", mita="puun takaa niitylle: hän painautuu runkoa vasten ja pidättää naurua, puuska tulee heinää pitkin suoraan häntä kohti kuin joku etsisi; 106,7 se oli vain tuuli, menee ohi metsään; kumahduksilla hän katsoo sen perään, sitten niitylle, eikä siellä ole ketään",
              jatkaa="U", liike=[dict(tallenne="40_10", ajat=("seisoo", .2, 3.9, 106.7), alku=106.6, li=.2, suunta=216, oma=(.1, .6))], katso=[(105.9, (.8, -5.5, .8), .7), (107.15, ("puuska", 4), .9), (108.1, (0, -4, .8), .9)],
              reitti=[(105.7, (2.78, -10.82)), (106.2, (2.95, -10.73)), (106.7, (2.96, -10.77)), (111.3, (2.96, -10.77))], kamera=((4.35, -14.1, 1.50), (.9, -4.5, .40), 34), koko=(1344, 896), ajo=[(105.7, .50, .50, .95), (108.1, .50, .50, .98)]),
    "W": dict(t=(108.1, 111.3), maa="niitty", mita="lähikuva niityn puolelta: puolet kasvoista rungon takaa; hän katsoo, odottaa, katse laskee: kukaan ei tullut etsimään",
              jatkaa="O",
              reitti=[(108.1, (2.96, -10.77)), (111.3, (2.96, -10.77))], kamera=((1.75, -8.35, 1.22), (2.95, -10.60, 1.12), 70), koko=(1344, 896), ajo=[(108.1, .50, .50, 1.0), (111.3, .50, .50, .94)]),
    "V": dict(t=(111.3, 114.5), maa="niitty", mita="pilven varjossa: tyhjä lauta ja hajallaan olevat tikut edessä, takana puu, jonka takaa näkyy vielä vähän valkoista paitaa; hän on yhä piilossa",
              jatkaa="W",
              reitti=[(111.3, (2.96, -10.77)), (114.5, (2.97, -10.78))], kamera=((-1.55, -5.75, .62), (1.9, -10.0, .80), 36), koko=(1248, 832), ajo=[(111.3, .50, .50, .98), (114.5, .51, .49, .88)]),
}
JARJESTYS = "ABCPKTUOWV"                                                              # L (sama tikkupeli jo alussa) jäi pois 28.12.: Niko, tikut vain kerran ja varjosta varjoon. Tieto säilyy, koska leikki.py laskee siitä, mihin tikut ovat aiemmin pudonneet
VALOTUS = dict(L=-.45, K=-.40, U=-.45, V=-.35)                                               # aurinko paistaa suoraan hänen kasvoilleen: kuva otetaan tummempana, ja maalari nostaa maiseman takaisin
# linnut maalataan (maalaus.py): otos -> parvet. lahto = latva ja kaarto = missä parvi kääntyy syöksyyn, taulun osina (0-1); n = lintuja; hetket huudosta: syttyy, syöksy, pohjalla
LINNUT = {"A": [dict(huuto=0, lahto=(.350, .30), kaarto=(.435, .19), pohja=(.405, .60), n=9)], "B": [dict(huuto=1, lahto=(.350, .30), kaarto=(.395, .225), pohja=(.375, .50), n=10), dict(huuto=2, lahto=(.355, .27), kaarto=(.39, .21), pohja=(.41, .36), n=1)]}


def polku(maa, x, y):
    """Etäisyys polun keskiviivasta (m): polku mutkittelee vain muutaman kymmenen senttiä."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); return np.abs(y - .10 * np.sin(.55 * x)) if maa == "metsa" else np.abs(x - .12 * np.sin(.31 * y) * np.clip(np.abs(y) / 4, 0, 1))


def korkeus(maa, x, y):
    """Maan pinta (m) ilman Blenderiä: sama funktio jaloille, maaverkolle, puille ja heinälle. Polku on tasainen, sivuilla matalia kumpuja; talo on matalalla kumpareella."""
    import numpy as np
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.clip((polku(maa, x, y) - .45) / 1.6, 0, 1); d = d * d * (3 - 2 * d); k = .5 * np.sin(1.1 * x + .7 * y) + .3 * np.sin(2.3 * y - .8 * x + 1.7) + .2 * np.sin(3.1 * x + 2.2 * y + .6)
    if maa == "metsa": u = np.clip((y - 6) / 8, 0, 1); w = np.clip((-x - 7) / 6, 0, 1); return .13 * d * (1 + k) * np.clip((9.5 - x) / 3, .15, 1) - .9 * u * u * (3 - 2 * u) - .9 * w * w * (3 - 2 * w)
    u = np.clip((y - 24) / 20, 0, 1); return .05 * d * k + 1.6 * u * u * (3 - 2 * u)


if __name__ == "__main__":
    for o in JARJESTYS: q = OTOKSET[o]; print(o, q.get("nakyy", q["t"][0]), "-", q["t"][1], q["maa"], "|", q["mita"][:110])
