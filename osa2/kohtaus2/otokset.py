"""Kohtaus 2, "Kymmenen tikkua" (0:53,2-1:54,5): yksi poika, ei muita ihmisiä. Teema on yksinäisyys. Perustelut ja taulukko: osa2/EHDOTUS.md luvut 2b ja 4f.
Hän haluaa leikkiä piilosta, leikkii sitä yksin niin kuin muita olisi, ja jää lopulta itse piiloon odottamaan, että joku etsisi.
Kymmenen tikkua laudalla: kiven päällä on lauta kuin keinu ja sen matalalla päällä kymmenen tikkua rivissä. Joku potkaisee ylhäällä olevaa päätä, tikut lentävät, muut juoksevat piiloon, ja etsijä laskee puuta vasten ja lähtee etsimään.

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
POTKUT = [53.2, 100.0]
# leikkipaikka niityn mitoissa
LAUTA = dict(x=.20, y=-8.00, pituus=1.15, leveys=.17, paksuus=.028, kivi=.17, suunta=0.0)      # keskikohta kiven päällä; tikut -x-päässä, joka on alhaalla, ylhäällä oleva +x-pää potkaistaan
LASKUPUU = dict(x=2.55, y=-10.05, r=.31, korkeus=15.0)                                     # iso mänty metsän reunassa
TIKKU = dict(pituus=.26, r=.011)
TUULET = [                                                                               # kapea puuska juoksee heinässä kuin joku: lähtöhetki, reitti, vauhti m/s, puolileveys m; sammuu = kohta reitillä (0-1), jossa se kuolee
    dict(t=78.0, reitti=[(.4, -8.5), (-1.6, -4.6), (-3.9, -1.2), (-5.5, 6.0), (-4.0, 22.0)], v=5.2, lev=.75), dict(t=81.0, reitti=[(-3.4, -2.6), (-.6, .2), (3.2, 2.2), (6.5, 8.0), (8.0, 24.0)], v=5.2, lev=.75),
    dict(t=84.0, reitti=[(2.4, 1.2), (.2, 4.6), (-2.2, 8.4), (-3.0, 24.0)], v=5.2, lev=.75), dict(t=86.9, reitti=[(-1.0, 6.4), (.6, 9.0), (3.0, 13.0)], v=4.0, lev=.75, sammuu=.55),
    dict(t=104.7, reitti=[(-3.5, 9.0), (-1.4, 1.0), (.8, -5.5), (2.3, -9.3), (3.4, -13.5)], v=7.0, lev=1.0)]      # D-duurissa se tulee suoraan hänen piiloaan kohti ja menee a-mollin alkaessa ohi
PILVI = [(79.0, 80.4), (82.0, 85.2), (86.5, 94.0), (106.7, 200.0)]                          # molli: pilven varjo on hänen kohdallaan (alku, loppu)
JALKI = [(0, -12.4), (.15, -8.9), (-.7, -6.2), (-2.6, -3.6), (-3.3, -2.5), (-1.2, -.4), (1.4, 1.0), (2.3, 1.6), (1.0, 3.6), (-.6, 5.6), (-1.0, 6.4)]      # hänen juoksemansa reitti heinässä: ainoat jäljet (lopullinen reitti otetaan liikkeestä)
_LEIKKI = ((-2.9, -2.6, 1.42), (1.35, -9.4, .92), 34)
OTOKSET = {
    "L": dict(t=(53.2, 57.3), maa="niitty", mita="potkaisee laudan 53,2, tikut lentävät; kävelee puun luo ja laskee otsa runkoa kohti, selkä meihin",
              reitti=[(53.2, (1.10, -8.02)), (55.6, (2.35, -9.45))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(53.2, .50, .50, .92), (57.3, .56, .50, .84)]),
    "A": dict(t=(53.2, 59.3), nakyy=57.3, maa="metsa", mita="kävelee rannasta metsän varjoon kohti kameraa, askel joka näppäyksellä; auringossa 57,3-58,5; katoaa lähellä olevan rungon taakse 59,2",
              suunta=90, liike=("kavely", "142_08", 53.1, 59.4, .78, 5), nolla=(("kavely", .06), -.06), kadet=.76, ankkuri=(59.25, (-.35, 0)), jaloista=False,
              reitti=[(53.2, -6.9), (59.3, -.3)], kamera=((2.3, -1.15, 1.20), (-6.0, .55, 1.02), 34), koko=(1248, 832), ajo=[(53.2, .50, .50, .98), (59.3, .50, .49, .84)]),
    "B": dict(t=(59.3, 70.6), maa="metsa", mita="yksi pitkä otos sivulta: seisoo auringossa toisen huudon ajan, jatkaa hitaammin, vilkaisee sivulle ja pysähtyy kahden mustan rungon väliin",
              suunta=90, liike=[("91_18", [(57.6, 0.0), (77.6, 20.0)], False, 0)], nolla=(("kavely", 59.3, 59.9), 0.0), ankkuri=(59.3, (-.12, 0)),
              reitti=[(59.3, -.15), (70.6, 3.63)], kamera=((1.9, -6.6, 1.45), (1.9, 3.0, 1.16), 30), koko=(1440, 960), ajo=[(59.3, .43, .53, .80), (70.6, .55, .53, .76)]),
    "C": dict(t=(70.6, 76.4), maa="metsa", mita="juoksee: kolme työntöä ovat kolme ensimmäistä juoksuaskelta, 74,35 ja 74,8 hidastavat askeleet jo valon puolella; 75,3 seisoo auringossa, ja kuva nousee latvoihin",
              suunta=90, liike=[("104_08", [(69.88, 0.0), (72.31, 2.49)], False, 0), ("104_09", [(72.31, .29), (73.21, 1.19)], True, .10), ("104_09", [(73.21, .35), (74.35, 1.51), (74.80, 1.91), (75.8, 2.88), (99, 2.89)], True, .10)], ankkuri=(70.6, (3.55, .15)),
              reitti=[(70.6, 3.67), (75.2, 11.45)], kamera=((7.95, -6.2, 1.45), (7.95, 3.0, 1.95), 22), koko=(2016, 1344), ajo=[(70.6, .24, .60, .46), (71.6, .33, .60, .46), (74.8, .72, .60, .46), (75.3, .73, .59, .47), (76.4, .74, .33, .52)]),
    "P": dict(t=(76.4, 86.6), maa="niitty", mita="seisoo auringossa ja hengästyneenä nauraa; tuuli juoksee heinässä kuin joku, ja hän juoksee sen perässä kolmesti (ryöpyt 78,4, 81,4, 84,4), aina pysähtyen: siellä ei ollut ketään",
              reitti=[(76.4, (0, -8.4)), (78.4, (0, -8.3)), (80.4, (-3.2, -2.6)), (81.4, (-3.3, -2.5)), (83.4, (2.3, 1.6)), (84.4, (2.3, 1.6)), (86.4, (-1.0, 6.4))], kamera=((1.3, -15.5, 3.0), (-1.2, 30.0, 4.2), 26), koko=(1440, 960), ajo=[(76.4, .50, .53, .96), (86.6, .50, .55, .80)]),
    "K": dict(t=(86.6, 89.3), maa="niitty", mita="korkealta talon puolelta: iso niitty, tumma metsän reuna, pieni poika keskellä, ja heinässä vain yhdet jäljet, hänen omansa; neljäs puuska kuolee, mikään ei liiku",
              reitti=[(86.6, (-1.0, 6.4)), (89.3, (-1.0, 6.4))], kamera=((4.5, 25.5, 15.0), (-.2, -1.6, 0.0), 32), koko=(1344, 896), ajo=[(86.6, .50, .50, .86), (89.3, .50, .50, 1.0)]),
    "T": dict(t=(89.3, 94.2), maa="niitty", mita="lauta läheltä, hänen jalkansa sen takana: viisi tikkua kopsahtaa riviin (89,34-89,90), kaksi näppäystä, toiset viisi (92,29-92,83), sitten hiljaisuus ja valmis rivi",
              reitti=[(89.3, (-.30, -7.45)), (94.2, (-.30, -7.45))], kamera=((.62, -9.55, .74), (-.16, -7.9, .16), 48), koko=(1152, 768), ajo=[(89.3, .50, .50, .94), (94.2, .50, .50, .86)]),
    "U": dict(t=(94.2, 105.7), maa="niitty", mita="sama kuva kuin L, yksi pitkä otos: seisoo laudan vieressä ja katsoo kauas toiseen suuntaan ja toiseen, kukaan ei tule; 98,9 päättää; 100,0 potkaisee ja juoksee itse puun taakse; tikut putoavat viisi (101,1) ja viisi (103,9), ja kummankin jälkeen hän kurkistaa (102,0 ja 104,8)",
              reitti=[(94.2, (1.05, -7.75)), (99.6, (1.10, -8.02)), (101.6, (2.75, -10.95)), (105.7, (2.75, -10.95))], kamera=_LEIKKI, koko=(1344, 896), ajo=[(94.2, .47, .50, .80), (99.0, .47, .50, .80), (101.5, .54, .50, .90), (105.7, .56, .50, .86)]),
    "O": dict(t=(105.7, 111.3), maa="niitty", mita="puun takaa niitylle: hän painautuu runkoa vasten ja pidättää naurua, puuska tulee heinää pitkin suoraan häntä kohti kuin joku etsisi; 106,7 se oli vain tuuli, menee ohi metsään; kumahduksilla hän katsoo sen perään, sitten niitylle, eikä siellä ole ketään",
              reitti=[(105.7, (2.75, -10.95)), (111.3, (2.75, -10.95))], kamera=((4.35, -14.1, 1.50), (.9, -4.5, .95), 34), koko=(1344, 896), ajo=[(105.7, .50, .50, .90), (111.3, .50, .50, .96)]),
    "V": dict(t=(111.3, 114.5), maa="niitty", mita="pilven varjossa: tyhjä lauta ja hajallaan olevat tikut edessä, takana puu, jonka takaa näkyy vielä vähän valkoista paitaa; hän on yhä piilossa",
              reitti=[(111.3, (2.75, -10.95)), (114.5, (2.75, -10.95))], kamera=((-1.55, -5.75, .62), (1.9, -10.0, .80), 36), koko=(1248, 832), ajo=[(111.3, .50, .50, .98), (114.5, .51, .49, .88)]),
}
JARJESTYS = "LABCPKTUOV"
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
