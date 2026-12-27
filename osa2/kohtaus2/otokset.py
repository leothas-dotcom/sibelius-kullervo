"""Kohtaus 2, "Ohi" (0:53,2-1:57): kahdeksan otosta A-H, kaksi paikkaa, yksi kotimatka samassa illassa.
Poika kulkee yksin pimeän metsän läpi kotiin. Kolme kertaa viuluissa syttyy korkea C, ja kolme kertaa hän kulkee kohdassa, johon ilta-aurinko pääsee puiden välistä; kolmannella valoa tulee enää nimeksi. Siksi hän juoksee loppumatkan,
ja kun laulu palaa oktaavia ylempänä, hän on auringossa: edessä on niitty ja koti. Talolta tulee joku. Siksi hän menee vastaan ja jää keskelle polkua. Miehen pitkä varjo koskettaa varpaita D-duurilla, nousee kasvoille matalan E:n iskulla ja menee ohi.
Mies on vain varjo: häntä ei näytetä koskaan. Mikään ei kosketa mitään, kukaan ei ole pojalle ilkeä.

KAKSI PAIKKAA, kummallakin omat metrinsä, z ylös, polun pinta noin 0:
  metsä  (A, B, C): poika kulkee +x suuntaan pitkin polkua y = 0; järvi on +y puolella (rantaviiva noin y = 14), ranta ja kirkas järvi näkyvät myös lännessä x < -12; metsä loppuu ja niitty alkaa, kun x > 8,5.
  niitty (D-H):     +y on suoraan aurinkoon ja taloon päin, poika kulkee +y suuntaan pitkin polkua x = 0; hän jää odottamaan pisteeseen (0, 0); metsän reuna on hänen takanaan y < -12; järvi vasemmalla x < -45.
AURINKO on sama kuin kohtauksessa 1, tuntia myöhemmin: korkeus 10 astetta. Se EI liiku eikä muutu koko kohtauksen aikana.
MIES kävelee talolta polkua pitkin suoraan -y suuntaan tasaisesti: y = MIES_Y0 - MIES_V * (t - MIES_T0), ja 113,3 alkaen kaartaa pojan ohi länsipuolelta (mies_xy). Hänen varjonsa kärki on noin 10 m hänen edellään: hattu mukaan lukien hän on seisoessaan 1,80 m, kävellessään 1,73-1,77 m."""
import math

HILJAA = 0.0
KORKEUS = math.radians(10)                                                               # auringon korkeus
AURINKO = dict(metsa=(math.sin(math.radians(54)), math.cos(math.radians(54))), niitty=(0.0, 1.0))      # vaakasuunta aurinkoon päin kummassakin paikassa
MIES_PITUUS, MIES_V, MIES_T0, MIES_Y0 = 1.80, 1.05, 105.7, 10.09                              # D-duurilla 105,7 varjon kärki on pojan varpailla; vauhti ja lähtöpaikka mitattu oikealla keholla (varjo.py mittaa)
MIES_X, MIES_ASKEL, MIES_OHI = -.05, 106.26, dict(x=-1.17, alku=2.08, sivulla=-.05, paluu=-1.5, kaarre=.75)      # sivupaikka polulla · yhden kannan osuman hetki · ohitus: mihin väistää, missä kaarre alkaa, missä hän on kokonaan sivussa ja mistä palaa
HATTU = .185                                                                              # miehen huopahatun lierin säde (m); vain varjossa
JALKA = .002                                                                              # pojan paljas jalka maan pintaan: Blenderissä mitattu, että jalkapohja on tasan maassa (0,026 upotti jalan, kohtauksessa 1 se seisoi hiekassa)
TALO = dict(y=50.0, harja=5.98, reuna=16.1)                                               # talon varjon terävä reuna on niityllä kohdassa y = 16,1 (harja 5,98 m nollatasosta); miehen pää nousee sen takaa 90,1
# mitatut hetket (osa2/musiikki/tapahtumat.json)
HUUDOT = [(57.3, 58.5, 59.2), (62.8, 64.3, 64.9), (68.8, 69.9, 70.6)]                       # syttyy, syöksy alkaa, pohjalla
TYONNOT = [71.1, 71.5, 71.9, 74.35, 74.8]
RYOPYT = [78.2, 81.2, 84.2, 87.1]                                                         # basso kolmen sekunnin välein: tuulen aallot heinässä; neljäs jää kesken
NAPPAYSPARIT = [90.1, 93.1, 95.9, 98.9]                                                    # sama kello jatkuu pisaroina
KUMAHDUKSET = [107.2, 108.1, 109.0]
# liike = tallenteen pätkät [(tallenne, [(musiikin hetki, tallenteen hetki), ...], peilinä, liitos s)], ("seisoo", tallenne, a, b) tai ("kavely", tallenne, näppäykset välillä a, b, askeleen pituus); suunta asteina (90 = +x, 180 = +y) · nolla = mittalaitteen vakiovirhe pois (liikkeet.nollaus)
# ankkuri = (hetki, jalkojen paikka) · katso = [(hetki, "tulija" tai piste, voima)] · kadet = kuinka tiukasti kädet ovat kyljissä (pienempi = lähempänä) · reitti = lantion mitattu paikka alussa ja lopussa, välillä vauhti vaihtelee: täsmällinen paikka tulee liikkeet.esitys-funktiosta
OTOKSET = {
    "A": dict(t=(53.2, 59.3), maa="metsa", mita="kävelee rannasta metsän varjoon kohti kameraa, askel joka näppäyksellä; auringossa 57,3-58,5; katoaa lähellä olevan rungon taakse 59,2",
              suunta=90, liike=("kavely", "142_08", 53.1, 59.4, .78, 5), nolla=(("kavely", .06), -.06), kadet=.76, ankkuri=(59.25, (-.35, 0)), jaloista=False,
              reitti=[(53.2, -6.9), (59.3, -.3)], kamera=((2.3, -1.15, 1.20), (-6.0, .55, 1.02), 34), koko=(1248, 832), ajo=[(53.2, .50, .50, .98), (59.3, .50, .49, .84)]),
    "B": dict(t=(59.3, 70.6), maa="metsa", mita="yksi pitkä otos sivulta: seisoo auringossa toisen huudon ajan, jatkaa hitaammin, vilkaisee sivulle ja pysähtyy kahden mustan rungon väliin",
              suunta=90, liike=[("91_18", [(57.6, 0.0), (77.6, 20.0)], False, 0)], nolla=(("kavely", 59.3, 59.9), 0.0), ankkuri=(59.3, (-.12, 0)),
              reitti=[(59.3, -.15), (70.6, 3.63)], kamera=((1.9, -6.6, 1.45), (1.9, 3.0, 1.16), 30), koko=(1440, 960), ajo=[(59.3, .43, .53, .80), (70.6, .55, .53, .76)]),
    "C": dict(t=(70.6, 76.4), maa="metsa", mita="juoksee: kolme työntöä ovat kolme ensimmäistä juoksuaskelta, 74,35 ja 74,8 hidastavat askeleet jo valon puolella; 75,3 seisoo auringossa, ja kuva nousee latvoihin",
              suunta=90, liike=[("104_08", [(69.88, 0.0), (72.31, 2.49)], False, 0), ("104_09", [(72.31, .29), (73.21, 1.19)], True, .10), ("104_09", [(73.21, .35), (74.35, 1.51), (74.80, 1.91), (75.8, 2.88), (99, 2.89)], True, .10)], ankkuri=(70.6, (3.55, .15)),
              reitti=[(70.6, 3.67), (75.2, 11.45)], kamera=((7.95, -6.2, 1.45), (7.95, 3.0, 1.95), 22), koko=(2016, 1344), ajo=[(70.6, .24, .60, .46), (71.6, .33, .60, .46), (74.8, .72, .60, .46), (75.3, .73, .59, .47), (76.4, .74, .33, .52)]),
    "D": dict(t=(76.4, 88.4), maa="niitty", mita="avara niitty takaa: seisoo ja hengittää, lähtee 79,4, kävelee rauhassa taloa kohti ja pysähtyy 86,5; jokaisella basson ryöpyllä tuulen aalto kulkee heinän yli",
              suunta=180, liike=[("142_13", [(76.4, 1.4), (77.8, .05), (79.1, 1.35)], False, 0), ("142_13", [(78.9, 30.80), (81.72, 33.62)], False, .35), ("142_13", [(81.72, 35.30), (86.17, 39.75), (89, 39.9)], False, .12), ("142_13", [(86.3, .1), (87.6, 1.4), (88.9, .1)], False, .4)], nolla=(("kavely", 76.4, 78.5), 0.0), kadet=.74, ankkuri=(88.4, (0, -3.3)),
              reitti=[(79.6, -6.4), (86.2, -3.3)], kamera=((1.3, -15.5, 3.0), (-1.2, 30.0, 4.2), 26), koko=(1440, 960), ajo=[(76.4, .50, .50, 1.0), (88.4, .49, .51, .84)]),
    "E": dict(t=(88.4, 94.2), maa="niitty", mita="vastakkainen suunta talon puolelta: alhaalla talon varjon reuna, 90,1 harjan takaa nousee miehen pään varjo, 93,1 hartiat; poika seisoo pienenä heinikossa, takana metsä",
              suunta=180, liike=[("seisoo", "113_16", 2.25, 5.68)], nolla=(True, 0.0), ankkuri=(88.4, (0, -3.3)),
              reitti=[(88.4, -3.3), (94.2, -3.3)], kamera=((2.2, 27.0, 5.6), (-.3, 6.0, .3), 30), koko=(1344, 896), ajo=[(88.4, .47, .56, .87), (94.2, .47, .55, .72)]),
    "F": dict(t=(94.2, 100.0), maa="niitty", mita="kävelee tulijaa vastaan kohti kameraa, viimeinen askel 98,9; selkä suoristuu, katse ylös tulijaan",
              suunta=180, liike=[("104_02", [(93.38, 0.0), (103.38, 10.0)], False, 0)], nolla=(("kavely", 99.5, 100.0), -.06), kadet=.76, ankkuri=(100.0, (0, 0)), katso=[(94.2, "tulija", .55), (98.5, "tulija", .9)],
              reitti=[(94.2, -3.4), (98.9, 0.0)], kamera=((.35, 4.1, 1.14), (-.05, -2.0, .98), 42), koko=(1248, 832), ajo=[(94.2, .50, .50, .96), (100.0, .50, .50, .93)]),
    "G": dict(t=(100.0, 109.6), maa="niitty", mita="varjon kärki tulee alareunasta, koskettaa varpaita 105,7; katse varpaisiin ja takaisin tulijaan; kumahduksilla nilkat, polvet, reidet",
              suunta=180, liike=[("seisoo", "82_08", .1, 8.5)], nolla=(True, .1), kadet=.72, ankkuri=(100.0, (0, 0)), katso=[(100.0, "tulija", .85), (105.5, (0, .9, 0), .75), (107.0, "tulija", .85)],
              reitti=[(100.0, 0.0), (109.6, 0.0)], kamera=((1.3, 7.2, 3.1), (-.05, 1.2, .35), 36), koko=(1248, 832), ajo=[(100.0, .50, .50, .97), (109.6, .50, .46, .86)]),
    "H": dict(t=(109.6, 117.0), maa="niitty", mita="lähikuva: hymyilee ja katsoo ylös; varjo hartioilla 111,5, silmillä 112,45; 113,8 varjo siirtyy sivuun, valo palaa, hymy on poissa; pidetään 117,0:aan",
              suunta=180, liike=[("seisoo", "113_16", 2.25, 5.68)], nolla=(True, 0.0), ankkuri=(109.6, (0, 0)), katso=[(109.6, "tulija", .9), (113.6, (0, 9, 1.25), .8)], ilme=[(109.6, "hymy_hidas", 2.0), (112.9, "haikeus_poika", .05)],      # hymy sammuu varjon sisällä: suupielet ovat alhaalla 113,7, valo palaa 113,8
              reitti=[(109.6, 0.0), (117.0, 0.0)], kamera=((.50, 1.85, 1.17), (.17, .0, 1.10), 58), koko=(1248, 832), ajo=[(109.6, .50, .50, .98), (114.8, .50, .48, .95), (117.0, .50, .41, .78)]),
}
JARJESTYS = "ABCDEFGH"
VALOTUS = dict(E=-.45, F=-.75, G=-.55, H=-.85)                                               # aurinko paistaa suoraan hänen kasvoilleen: kuva otetaan tummempana, jotta paita ja iho eivät pala puhki, ja maalari nostaa maiseman takaisin


def _rata():
    """Miehen reitti kuljetun matkan mukaan (s = 0 hetkellä MIES_T0): suoraan polkua, sitten kaarre pojan ympäri länsipuolelta (-x) ja lopulta takaisin polulle. su = kulkusuunta (rad, 0 = -y)."""
    import numpy as np
    y = np.arange(32, -14, -.01); k = MIES_OHI; p = lambda a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((a - y) / (a - b), 0, 1)); r = k["kaarre"]
    def sivuun(a, b): g = p(a, a - r) * (1 - p(b + r, b)); g = np.cumsum(g); return g / g[-1]      # kulkusuunta kääntyy tasaisesti matkalla r, pysyy ja oikenee
    x = MIES_X + (k["x"] - MIES_X) * (sivuun(k["alku"], k["sivulla"]) - sivuun(k["paluu"], k["paluu"] - 5)); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; s -= np.interp(-MIES_Y0, -y, s)
    return dict(s=s, x=x, y=y, su=np.arctan2(np.gradient(x, s), -np.gradient(y, s)))


RATA = _rata()


def mies_xy(t):
    """Miehen paikka polulla hetkellä t: vauhti on koko ajan sama, myös kaarteessa."""
    import numpy as np
    s = MIES_V * (t - MIES_T0); return float(np.interp(s, RATA["s"], RATA["x"])), float(np.interp(s, RATA["s"], RATA["y"]))


def mies_y(t): return mies_xy(t)[1]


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
    for t in (90.1, 94.2, 100, 105.7, 109.6, 111.5, 111.9, 112.4, 113.1, 113.8): y = mies_y(t); print(t, "mies y", round(y, 2), "kärki y", round(y - MIES_PITUUS / math.tan(KORKEUS), 2), "varjon yläreuna pojan kohdalla", round(MIES_PITUUS - y * math.tan(KORKEUS), 2))
