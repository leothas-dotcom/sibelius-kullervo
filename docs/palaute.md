# Nikon palaute: jokainen asia, sen tila ja miten se tehdään oikein heti

Tämä on ainoa lista. Lähde on Nikon sanat sanatarkasti (`docs/tuotanto.md`, viisi katselua). Kun Niko huomauttaa jostain, se lisätään tähän samalla hetkellä. Asia on **hyväksytty** vasta, kun Niko on nähnyt sen eikä huomauta siitä.

Katselut: **1** = 24.12. klo 2.55 (0:00–3:30) · **2** = 24.12. klo 9–10 (koko) · **3** = 24.12. klo 17.20 · **4** = 25.12. ilta (lopullinen 1) · **5** = 27.12. yö (karkea 2)

## Ennen kuin rakennan mitään (Niko 27.12.: "korjataan ne virheet ennen kuin ne syntyy")
Katsojakierroksia ei tehdä: ne löytävät joka kerta uutta, eikä se lopu koskaan. Laatu syntyy näistä kuudesta kysymyksestä, ja niihin vastataan **ennen** ensimmäistä koodiriviä:
1. **Onko tämä jo onnistunut jossakin?** Alla oleva taulukko. Jos on, käytetään täsmälleen samaa funktiota, ei uutta.
2. **Mikä on oikea malli?** Liikkeelle tallenne, otteelle ja esineelle valokuva oikeasta. Ilman mallia ei aloiteta.
3. **Mitä hän tekee ja miksi?** Yksi lause, jossa on järkeä myös ilman musiikkia. Avainta ei työnnetä lukkoon, jossa ei ole reikää; varjo ei kosketa.
4. **Mikä koskettaa mitä?** Jalat, polvet, kädet, esine: jokainen kosketus lasketaan pinnasta, ei arvatusta luvusta.
5. **Olenko varma, että tästä tulee hyvä?** Jos en ole, valitaan yksinkertaisempi: leikkaus, kauempi kuva tai pois.
6. **Koskeeko muutos muita kohtauksia?** Yhteistä moottoria ei muuteta kohtauksen takia. Uusi tapa tehdään sen viereen, ja kohtaus vaihdetaan siihen yksi kerrallaan.

Sen jälkeen: tehdään yksi, katsotaan se kerran liikkeessä äänen kanssa, ja vasta sitten sama muihin kohtiin. **Enintään yksi korjaus.** Jos se ei riitä, tapa on väärä: valitaan kohdan 5 yksinkertaisempi ratkaisu eikä hiota.

## Toistuvat asiat ja tapa, joka toimii
| Asia | Katselut | Näin se tehdään oikein |
|---|---|---|
| Kävely: marssi, hiihto, hiippailu | 1 3 4 5 | tallenne. Lumessa `metsa.kahlaa` (m03, m04, m12), tiellä `harju.tiella` (y15), pihalla `kotipiha.kavelee`. Ei `Askellus`-kävelyä |
| Kääntyminen, töpöttely | 4 5 | tallenne `askel.Kaanto`; pieni käännös: katse ja pää, jalat paikallaan. Tai leikkaus, jolloin hän on jo kääntynyt |
| Käsien asennot | 1 2 3 4 5 | kädet roikkuvat rentoina, ellei niillä ole tehtävää. Tehtävään rigin `ote`: `rystyt`, `syrja`, `kammen`. Malli valokuvasta, toinen käsi ei koskaan samassa tahdissa |
| Kyykky ja polvistuminen | 2 4 5 | tallenne alusta loppuun, polvi lasketaan pintaan. Jos vauhti ei osu musiikkiin, leikataan |
| Avain ja muut esineet kädessä | 2 4 5 | esine on kädessä jo kuvan alkaessa, hän vain katsoo sitä |
| Isän varjo | 2 3 4 5 | tavallinen seisova ihminen lampun edessä. Varjo ei kurota, ei veny eikä kosketa |
| Mikään ei mene läpi | 2 4 5 | asento valitaan niin, että väliin jää ilmaa; ei korjata jälkikäteen senteillä |
| Liian nopea liike | 3 4 5 | tallenteen oma vauhti. Jos aika ei riitä, liikettä lyhennetään tai leikataan, ei nopeuteta |
| Pyörän vauhti | 1 2 4 5 | yksi nopeuskäyrä koko ajolle (`ajo.py`), musiikki näkyy railoissa ja kamerassa |
| Myrsky ja sää | 1 4 5 | yksi voimakäyrä yli leikkausten, alkaa ennen huippua |
| Siirtymä paikasta toiseen | 1 2 4 5 | ensin lähtö, sitten matka, viimeisenä perillä. Mitään ei selitetä kahdesti |
| Kuva osuu musiikkiin | 1 2 4 5 | hetki datasta nimellä; ele osuu iskuun, ei ala siitä |
| Pysäkin kyltti ja muut oikeat esineet | 2 4 5 | oikea kuva viereen ennen mallintamista |
| Puut | 1 4 5 | samat puut kuin kehutuissa kuvissa (lumiset kuuset, harju); jos ei ole, puu jätetään kuvasta |
| Villapaita | 1 2 3 4 | nykyinen neule, ei muutoksia |
| Hän hyppää paikasta toiseen | 3 4 | seuraava otos alkaa edellisen loppuasennosta |
| Ilme | 3 4 | rauhallinen kasvo; huipulla vähintään 2,5 s |

## Katselun 5 asiat (27.12.) ja niiden tila
Tilat: **tehty** = korjattu, Niko ei ole vielä nähnyt · **tekeillä** · **tekemättä**

| # | Kohta | Asia | Tila |
|---|---|---|---|
| 1 | koko elokuva | karkea tyyli on lopullinen tyyli | tehty (päätös) |
| 2 | koko elokuva | tukka blondimmaksi, ei punertava | tehty |
| 3 | koko elokuva | Bournemouth 1970: joka isku, trioli ja paisutus tarkistettu äänestä | tehty |
| 4 | a02c–a08 | pyörällä on massa: tasainen kiihdytys | tehty, viimeistely kesken (alamäki a05, poljin iskuille) |
| 5 | m12–m13 | lumimyrskyä enemmän jo noin 2:55 alkaen | tekeillä |
| 6 | m16 | porot toistensa läpi ("ei se mitään") | tekeillä |
| 7 | y02–y07, v01 | pysäkkikyltti: levy tolpan päästä sivulle, matala letterbox | tekeillä |
| 8 | y08 | pöllön lähtö: katse ja ylävartalo ensin, ei töpöttelyä | tekeillä |
| 9 | y18 | polvistuminen: ei outoa askelta eikä terävää kyykkyä | tekeillä |
| 10 | y19b | kädet nousevat kuin demonilla | tekeillä |
| 11 | y20–y20b | vedenrenkaat täsmälleen pizzicatoihin | tehty datassa, liikkeessä katsomatta |
| 12 | v01 | kääntyminen pysäkillä | tekemättä |
| 13 | p03–p05 | ensin matka, ÄIJÖLÄ vasta perillä | tekemättä |
| 14 | p04 | kodin ikoni pois kartalta | tekemättä |
| 15 | p05 | piirrettyä taloa ei näytetä oikean talon päällä | tekemättä |
| 16 | p06–p07 | kävely kotiin metsäkohtauksen tavalla | tekemättä (tapa valmiina: `kotipiha.kavelee`) |
| 17 | p07c–p07d | avain: hän vain katsoo sitä, oikea ote | tekemättä |
| 18 | p08–p10 | käsien ja koputuksen tarkkuus | tekemättä |
| 19 | p10–p12 | lyönnit oveen orkesterin sykkeeseen | tehty datassa, liikkeessä katsomatta |
| 20 | p13–p14 | takauma alkaa siitä, missä oboe ja viulu alkavat (`syke`) | tekemättä |
| 21 | p14l | liian nopeat liikkeet siirtymässä nuoruuteen | tekemättä |
| 22 | p14, p14k | kesän taustapuut rumat, ruoho hyvä | tekemättä |
| 23 | p14k | isän varjo: ei alien-kättä, varjo ei kosketa häntä | tekemättä |
| 24 | k06 | kääntyminen koodassa | tekemättä (tallenne valmiina: `askel.Kaanto`) |
| 25 | k07 | kääntyminen, kun isän varjo tulee | tekemättä (sama) |
| 26 | k08–k10 | kyyry: hartiat korvissa | tekemättä |
| 27 | k08b–k10 | polvet ilmassa (mitattu 2–3 cm) | tekemättä |
| 28 | k08b–k10 | leijuu, liian lähellä ovea | tekemättä |
| 29 | k11 | lopun kävely hiippailua | tekemättä |

## Samat viat muualla (mittari löysi, Niko ei ole maininnut)
y13, y14, y21 konekävely · y10, p14b, p14c töpöttelevä kääntyminen · a05 alamäessä vauhti muuttuu äkisti · y11 hän pysähtyy juoksusta yhdessä hetkessä · uusilla ajoilla pienet läpimenot: y18 käsivarsi reiteen 18 mm, y19 sormet, y16b ja y18b otsalamppu, p07d käsivarsi, p12 kämmen päähän 14 mm, k06 sormet, v01b kenkä. Kaikki tekemättä.

## Tätä ei saa rikkoa (Niko kehunut)
Alku 0:00–0:16 · hymy ja nousu huipulle 1:06 · fermaatti tien päässä · porokohtaus m03–m09: kävely ja kädet · riekko · porot juoksevat kaukana · sutiminen · pöllö · bussin ohiajo ja katoaminen, hänen reaktionsa · tuuban valot · lumi tien yli ja tähdet triangelilla (lempikohta) · huuto · auringon tulo · bussi harjulla · talon piirtäminen huuruun · lumi putoaa kuusista, valot sammuvat, tähdet · kesän ruoho · nousu ja kiinni oleva ovi osuvat musiikkiin · oven hakkaaminen, hengitys ja voima, joka hajottaa maailman · epäselvyys siitä, kumpi sulkee oven · lopun ikkunavalo.

## Yksi nopea tarkistus korjauksen jälkeen (ei kierroksia)
`tarkistus.py <uusi> <edellinen>` kertoo yhden asian: **muuttuiko mikään kohtaus, jonka ei pitänyt muuttua.** Jos muuttui, muutos perutaan. Listan muut rivit ovat vihjeitä siitä, missä otoksessa sama vika voi olla; niitä ei jahdata tyhjäksi. `koko.py` merkitsee videon nimeen TARKISTAMATTA, jos tätä ei ole ajettu.

Mittarin koe 27.12.: karkeasta 2 löytyivät kaikki 13 otosta, joiden liikkeestä Niko huomautti. Rajat on viritetty samaan versioon. Hartioita, sormia, varjoja, puita ja tarinaa se ei näe.
