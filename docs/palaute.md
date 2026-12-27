# Nikon palaute: jokainen asia, sen tila ja miten se tarkistetaan

Tämä on ainoa lista. Lähde on Nikon sanat sanatarkasti (`docs/tuotanto.md`, viisi katselua). Kun Niko huomauttaa jostain, se lisätään tähän samalla hetkellä, ja sille kirjoitetaan tarkistus (mittari tai kysymys katsojalle). Asia on **hyväksytty** vasta, kun Niko on nähnyt sen eikä huomauta siitä.

Katselut: **1** = 24.12. klo 2.55 (0:00–3:30) · **2** = 24.12. klo 9–10 (koko) · **3** = 24.12. klo 17.20 · **4** = 25.12. ilta (lopullinen 1) · **5** = 27.12. yö (karkea 2)

## Toistuvat asiat
Nämä palaavat, koska korjasin aina sen yhden kohdan enkä etsinyt samaa vikaa muualta. Nyt jokaisella on tarkistus, joka ajetaan **kaikkiin** otoksiin joka muutoksen jälkeen.

| Asia | Katselut | Tarkistus (`elokuva/tarkistus.py`, ellei muuta) |
|---|---|---|
| Käsien asennot | 1 2 3 4 5 | `mittaa.py` ranne ja kyynärpää ihmisen rajoissa; katsojan kysymys jokaisesta kuvasta, jossa kädet näkyvät |
| Kävely: marssi, hiihto, hiippailu | 1 3 4 5 | kävelyn sormenjälki verrattuna oikeisiin kävelijöihin ja metsäkohtaukseen |
| Isän varjo | 2 3 4 5 | varjon käsi ja reitti katsojalle erikseen; varjo ei kosketa |
| Siirtymä paikasta toiseen, Äijölä | 1 2 4 5 | katsojan kysymys: missä hän on nyt ja miten hän tuli sinne? |
| Kuva osuu musiikkiin (railot, lamput, trioli, pisarat) | 1 2 4 5 | `ajoitus.py`, `analysis/tarkista.py` |
| Villapaita | 1 2 3 4 | `hartiat.py`; katselussa 5 ei enää huomautusta |
| Pyörän vauhti | 1 2 4 5 | kiihtyvyys joka ruudulta |
| Mikään ei mene läpi | 2 4 5 | `mittaa.py`, LÄPI-rivit |
| Myrsky tulee yllättäen | 1 4 5 | lumen määrä kuvassa sekunti sekunnilta |
| Pysäkin kyltti | 2 4 5 | kuva rinnakkain oikean kyltin kuvan kanssa |
| Avain kädessä | 2 4 5 | ote verrattuna valokuvaan; läpimenomittari |
| Liian nopea tai äkillinen liike | 3 4 5 | pään, lantion ja käsien kiihtyvyys |
| Kyykky, polvet ja kädet maassa | 2 4 5 | polven ja kämmenen korkeus maasta, vajoamisen nopeus |
| Puut (haruksia, värisevät, kesän puut) | 1 4 5 | katsojan kysymys |
| Kääntyminen, töpöttely | 4 5 | askelia neljänneskierrosta kohti |
| Hän hyppää paikasta toiseen | 3 4 | `mittaa.py` PAIKKA-rivi: edellisen otoksen loppu = seuraavan alku |
| Ilme ("urpo", ei ehdi lukea) | 3 4 | katsojan kysymys; huipulla vähintään 2,5 s |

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

## Näin virhe ei enää palaa (joka muutoksen jälkeen, tässä järjestyksessä)
1. **Mitä korjataan:** yksi rivi tästä listasta. Vika haetaan mittarilla myös kaikista muista otoksista, ja korjaus tehdään moottoriin.
2. **Mittari koko elokuvaan:** `mittaa.py` (ASENNOT=1) ja `tarkistus.py <uusi> <edellinen>`. Kaksi vastausta: löytyykö virheitä, ja **muuttuiko mikään otos, jonka ei pitänyt muuttua**. Yksikin odottamaton muutos katsotaan tai perutaan ennen kuin jatketaan.
3. **Sokea katsoja:** otosarkit (12–20 kuvaa otosta kohti, ei yhtä kuvaa sekunnissa) ja kysymykset yllä olevasta taulukosta. Hän ei tiedä, mitä korjattiin.
4. **Omin silmin liikkeessä äänen kanssa,** rinnalla edellinen versio.
5. **Vasta sitten Nikolle.** `koko.py` merkitsee videon nimeen TARKISTAMATTA, jos koodi on muuttunut viimeisen läpimenneen tarkistuksen jälkeen.
6. **Kun Niko huomauttaa uudesta asiasta,** siitä tulee rivi ja tarkistus. Tarkistus kelpaa vasta, kun se löytää vian siitä versiosta, jonka Niko katsoi, eikä hälytä kohtauksista, joita hän kehui.

**Koe 27.12.:** mittari ajettiin karkeaan 2, jonka Niko katsoi. Se löysi kaikki 13 otosta, joiden liikkeestä hän huomautti (a02c, y08, y18, y19b, v01, p06, p14l, k06, k07, k08b, k09, k10, k11), ja lisäksi yhdeksän, joissa on samaa vikaa. Rajat on viritetty samaan versioon, joten varsinainen koe on seuraava karkea. Mittari ei näe hartioita, sormia, varjoja, kylttiä, puita eikä tarinan järjestystä: ne ovat sokean katsojan ja omien silmien varassa.
