# Nikon palaute: jokainen asia, sen tila ja miten se tehdään oikein heti

Tämä on I osan ainoa lista. II osan huomiot kirjoitetaan tiedostoon `osa2/KUVA.md`, luku 7; kuusi kysymystä alla koskevat molempia osia. Lähde on Nikon sanat sanatarkasti (`docs/tuotanto.md`, viisi katselua). Kun Niko huomauttaa jostain, se lisätään tähän samalla hetkellä. Asia on **hyväksytty** vasta, kun Niko on nähnyt sen eikä huomauta siitä.

Katselut: **14** = tulossa: versio 8 "Tule kotiin" (uusi leikkaus 2.1.2027, `runs/elokuva_v8/`), Niko ei ole vielä nähnyt · **13** = 30.12. klo 12 (versio 7, 4K, koko: "No niin, se on nyt valmis. Hienoa työtä.") · **12** = 29.12. ilta (versio 6, 4K, koko; paidan, käsien ja hartioiden koekuvat klo 21–22) · **11** = 29.12. klo 0.4x–1.5x (4K-pätkät 12:41–loppu ja 6:33–7:56; lopun kävely) · **10** = 28.12. klo 16.4x (versio 5, 4K, koko: "Melkein ollaan valmiita") · **9** = 28.12. klo 14.1x (tukka) · **8** = 28.12. klo 0.1x (4K-näytekuvat: "polkupyörä näyttää leijuvaa ilmassa") · **7** = 27.12. klo 18.2x (versio 4, koko: "Nyt ollaan jo tosi lähellä") · **6** = 27.12. klo 14.4x (versio 3, koko) · **1** = 24.12. klo 2.55 (0:00–3:30) · **2** = 24.12. klo 9–10 (koko) · **3** = 24.12. klo 17.20 · **4** = 25.12. ilta (lopullinen 1) · **5** = 27.12. yö (karkea 2)

## Ennen kuin rakennan mitään (Niko 27.12.: "korjataan ne virheet ennen kuin ne syntyy")
Katsojakierroksia ei tehdä: ne löytävät joka kerta uutta, eikä se lopu koskaan. Laatu syntyy näistä kuudesta kysymyksestä, ja niihin vastataan **ennen** ensimmäistä koodiriviä:
1. **Onko tämä jo onnistunut jossakin?** Alla oleva taulukko. Jos on, käytetään täsmälleen samaa funktiota, ei uutta.
2. **Mikä on oikea malli?** Liikkeelle tallenne, otteelle ja esineelle valokuva oikeasta. Valolle ja varjolle tilanne piirretään auki: missä lamppu on, missä ihminen, mihin suuntaan hän kulkee ja mitä siitä seuraa (Niko 27.12.2026). Lopputulosta ei muotoilla. Ilman mallia ei aloiteta.
3. **Mitä hän tekee ja miksi?** Yksi lause, jossa on järkeä myös ilman musiikkia. Avainta ei työnnetä lukkoon, jossa ei ole reikää; varjo ei kosketa.
4. **Mikä koskettaa mitä?** Jalat, polvet, kädet, esine: jokainen kosketus lasketaan pinnasta, ei arvatusta luvusta.
5. **Olenko varma, että tästä tulee hyvä?** Jos en ole, valitaan yksinkertaisempi: leikkaus, kauempi kuva tai pois.
6. **Koskeeko muutos muita kohtauksia?** Yhteistä moottoria ei muuteta kohtauksen takia. Uusi tapa tehdään sen viereen, ja kohtaus vaihdetaan siihen yksi kerrallaan.

Sen jälkeen: tehdään yksi, katsotaan se kerran liikkeessä äänen kanssa, ja vasta sitten sama muihin kohtiin. **Enintään yksi korjaus.** Jos se ei riitä, tapa on väärä: valitaan kohdan 5 yksinkertaisempi ratkaisu eikä hiota.

**Korjataan vain se, mistä Niko huomautti** (27.12. aamuyö). "Kädet näyttävät gorillamaisilta" tarkoittaa käsiä, ei koko asentoa. Jos korjaus näyttää vaativan jonkin muun muuttamista, se jätetään rauhaan ja Nikolle sanotaan yksi lause. Ei kiirettä: yksi asia kerrallaan, katsotaan isona oikeassa kohtauksessa, vasta sitten seuraava.

## Toistuvat asiat ja tapa, joka toimii
| Asia | Katselut | Näin se tehdään oikein |
|---|---|---|
| Kävely: marssi, hiihto, hiippailu | 1 3 4 5 10 11 | **tallenne valitaan sen oman vauhdin mukaan ja soitetaan 1:1; askelia ei venytetä musiikkiin, päätetään vain, mistä kohdasta se alkaa.** Lumessa `metsa.kahlaa` (m03, m04, m12), tiellä `harju.tiella` (y15), pihalla `kotipiha.kavelee_maata` (104_35 hidas, 91_10 väsynyt). Kävely, joka päättyy pysähdykseen: `askel.Sellaisenaan` (k06), jossa niveliin ei kosketa lainkaan. Ei `Askellus`-kävelyä |
| Kääntyminen, töpöttely | 4 5 | tallenne `askel.Kaanto`; pieni käännös: katse ja pää, jalat paikallaan. Tai leikkaus, jolloin hän on jo kääntynyt |
| Käsien asennot ja koko | 1 2 3 4 5 11 | kädet roikkuvat rentoina, ellei niillä ole tehtävää: kämmen reittä vasten (edestä näkyy käden kapea sivu), sormet vierekkäin, peukalo etusormen vieressä. Käden mitat ovat ihmisen (`keho.KASI`), ja käsivarret roikkuvat hänen omien kylkiensä vieressä (`keho.KYLKI`). Tehtävään rigin `ote`: `rystyt`, `syrja`, `kammen`. Malli valokuvasta, toinen käsi ei koskaan samassa tahdissa |
| Leikkaus kesken eleen | 9 | sama ele jatkuu leikkauksen yli samalla kellolla (`tervehdyksen_ajat`): mitään ei tehdä kahdesti. Jokaisesta leikkausparista kysytään, missä asennossa edellinen kuva loppui |
| Käsien nosto ilmaan | 5 9 | tallenne sellaisenaan: `tallennehaku.py nosto`, valinta tikku-ukosta, sitten `harju.tallenteesta` (ylävartalo tallenteesta, jalat kohtauksesta). Jos hyvää tallennetta ei löydy, käsiä ei nosteta |
| Kyykky ja polvistuminen | 2 4 5 | tallenne alusta loppuun, polvi lasketaan pintaan. Jos vauhti ei osu musiikkiin, leikataan |
| Avain ja muut esineet kädessä | 2 4 5 | esine on kädessä jo kuvan alkaessa, hän vain katsoo sitä |
| Isän varjo | 2 3 4 5 6 | **varjoa ei muotoilla, se lasketaan niin kuin se syntyy** (`kesa.IsanVarjo`): lamppu kaukana suoraan hänen takanaan, hän kävelee tallenteen mukaan ovea kohti. Silloin varjo tulee oviaukosta ensin isona ja pehmeänä, nousee ja terävöityy joka askeleella, ja kädet ovat kyljillä itsestään. Viisto valo jättää käden roikkumaan ("slerssi"), litistetty hahmo liukuu ("Slenderman"). Koko tulo piirretään ensin 0,1 s välein ilman Blenderiä. Varjo ei kurota, ei veny eikä kosketa |
| Istuminen | 5 6 12 | tallenne 13_05 (portaat, etukumarassa), 14_31 (penkki), 82_05 (maassa) + `askel.istuva`. Vartalon kumarrus sovitetaan istuimen korkeuteen (`askel.oikaise`). **Kädet lepäävät jalkojen päällä ja ovat paikallaan:** `askel.kasivarret_lepaamaan` ja `kadet_lepaavat`, etäisyys mitattuna housujen oikeasta pinnasta (0–15 mm). Hartiat 13 cm niskan tyven alapuolella niin kuin rennolla ihmisellä (`askel.rento_vartalo`): tallenteiden 13_04 ja 82_05 hartiat ovat korvissa. Tuki mitataan: `KUVA=1 mittaa.py` (TUKI-rivit) |
| Esine maassa (pyörä, bussi) | 8 | **korkeutta ei arvata, se lasketaan pinnasta:** pysäköity pyörä aina `pyora.Pyora.seisova(o, x, y, kulma, maa)` (kaksi rengasta ja tukijalka maassa, pyörä nojaa tukijalkaansa), bussi `pysakki.Bussi(maa=...)` (neljä rengasta, kallistuu tien mukana). Lumiselle tielle jää ajosta jälki (`tulo=`). `mittaa.py` kirjoittaa PYÖRÄ-rivit; vika on yli 12 mm tai lähikuvassa yli 1,5 mm kameran etäisyyden metriä kohti. Ennen kuvan näyttämistä jokaisesta esineestä kysytään: mihin se koskee, pysyisikö se oikeasti pystyssä, mistä se on tullut |
| Seisominen rauhassa | 5 | tallenne 113_16 ja `.nollaa()`: CMU-tallenteissa polvet ovat seistessä 14–28 astetta koukussa, nollakohta on väärä. Haara-asento (77_02) jää muualle |
| Pysähtyminen tallenteessa | 6 | aikaa saa venyttää vain kohdassa, jossa **molemmat jalat ovat maassa**: tarkista tallenteesta ennen käyttöä (91_10: 12,70–12,90 ja 15,25–16,35; ei 12,45–12,60). Paikallaan oleva jalka lasketaan tasaiseksi (`askel.Tallenne(haara=...)`), ja kengän korkeus mitataan: `TUKI=12 NOPEA=1 KUVA=1 mittaa.py` |
| Mikään ei mene läpi | 2 4 5 6 | **mitataan ennen kuin mitään näytetään:** `sovitus.py` näyttää ja mittaa asennon hänen oikealla vaatteisella kehollaan ilman Blenderiä, `mittaa.py` (NOPEA=1, ei ASENNOT) mittaa jokaisen ruudun, ja `tarkistus.py lapi` kertoo, onko kaikki mitattu nykyisestä koodista. `koko.py` ei anna videolle puhdasta nimeä ilman sitä. Tikku-ukko tai arvattu säde ei ole mittaus |
| Kartta (korkeuskäyrät) | 1 2 4 6 | aina sama musta kartta kuin 1:24:ssä (`saumat.s02`): turkoosit käyrät, kultainen reitti kuvan reunaan asti, ei järveä, ei aurinkoa, ei päivää, reitti kulkee maalla. Karttaan leikataan suoraan. Ajan kulun kertovat vain koko taivaan täyttävät tähdet |
| Tähtien suunta | 6 10 | **myötäpäivään: nousevat vasemmalta, laskevat oikealle.** Suuntaa ei muuteta mistään syystä, ei myöskään silloin, kun kaaren muotoa tai kuvakulmaa muutetaan |
| Liian nopea liike | 3 4 5 | tallenteen oma vauhti. Jos aika ei riitä, liikettä lyhennetään tai leikataan, ei nopeuteta |
| Pyörän vauhti | 1 2 4 5 | yksi nopeuskäyrä koko ajolle (`ajo.py`), musiikki näkyy railoissa ja kamerassa |
| Myrsky ja sää | 1 4 5 | yksi voimakäyrä yli leikkausten, alkaa ennen huippua |
| Siirtymä paikasta toiseen | 1 2 4 5 7 | ensin lähtö, sitten matka, viimeisenä perillä. Mitään ei selitetä kahdesti. Bussiin tai huoneeseen astumista ei näytetä: leikkaus riittää ("kyllä me uskotaan") |
| Kuva osuu musiikkiin | 1 2 4 5 | hetki datasta nimellä; ele osuu iskuun, ei ala siitä |
| Pysäkin kyltti ja muut oikeat esineet | 2 4 5 | oikea kuva viereen ennen mallintamista |
| Puut | 1 4 5 | samat puut kuin kehutuissa kuvissa (lumiset kuuset, harju); jos ei ole, puu jätetään kuvasta |
| Villapaita | 1 2 3 4 5 11 12 | **valmis malli täysin sellaisenaan ja aina kankaana** (`DE.nayttele`). Ei omia poimuja, helmoja, kauluksia eikä levennyksiä: niistä tulivat kyttyrä, vako, pallo ja pussi. Sama koskee housuja: vyötäröä ei kuristeta ("kuminauha"). Jos paita ei kelpaa, vaihdetaan malli. Jokainen kohtaus katsotaan läheltä omasta kamerastaan ennen renderöintiä |
| Tukka | 1 4 5 9 | **oikea tukka, ei laskettu:** aitohiuksista mitattu malli (CT2Hair), joka on sovitettu hänen päähänsä Kullervon kirouksen mukaan (`hius.py`). Jakaus keskellä, otsa auki, suortuvat eri suuntiin, silmät näkyvät myös sivulta. Ei yli kammattua |
| Seisoma-asento ja ryhti | 5 11 | **ryhdikäs nuori mies:** jalat harallaan niin kuin tallenteessa 77_02, mutta polvet suorina, lantio jalkojen päällä, vatsa sisällä, hartiat ja pää luonnollisesti. Tulee moottorista (`keho.nollakohta`): saman ihmisen rauhallinen seisominen on nolla. Tarkistetaan aina myös **sivulta**: `LAHI=spine03,5.0,90` |
| Hän hyppää paikasta toiseen | 3 4 | seuraava otos alkaa edellisen loppuasennosta |
| Ilme | 3 4 | rauhallinen kasvo; huipulla vähintään 2,5 s |

## Katselun 12 asiat (29.12. ilta, versio 6 4K:na: "useat kohtaukset on jo todella kauniin näköisiä", "tosi lähellä", mutta "ei kelpaa" vielä)
Hyvää: isän varjo, pöllö muuten, kauniit maisemat. Lisäksi vertailuvedos alusta parhaalla laadulla (`HUIPPU=1`): oliko karkea tyyli oikea päätös?

| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 0:22 | a02 | tukka on jäykkä, muissa kohtauksissa se liikkuu tuulessa | tehty: kevyt iltatuuli järveltä koko laituriin (`alku.iltatuuli`: a01, a02, a02b), sama puuska jatkuu leikkausten yli |
| 2 | 2:08–2:15 | m05, m06 | poron silmät "mulkosilmät", malli ei ole poromainen | tehty kahdesti: ensimmäinen kiiltävä silmä oli "lasikuula, mikä on laitettu sen silmään" (klo 23.1x). Nyt oikeiden valokuvien mukaan (Wikimedia Commons, Rangifer tarandus heads): melkein musta silmä täyttää aukon, yläosassa himmeä taivaan kajo, ympärillä musta luomi. **Klo 23.3x Niko kysyi, onko poro itse koodattu: "Tehdään niin, että otetaan tuo pääporo tuollaiseksi, millä on isot sarvet", "takaporot voi olla pienillä".** Pääporo on nyt valmis malli luineen ja liikkeineen (Mint "Caribou", CC0; `paaporo.py`) kaikissa kohtauksissa, joissa se näkyy (m02–m07, m12). Vaihdoin ensin omin päin koko lauman, ja Niko huomautti 30.12. klo 0.3x: "Se piti olla vaan se ensimmäinen poro (...) muut porot piti olla niitä vanhoja poroja". Muut ovat taas entisiä. Mallin omassa silmässä oli vain ryppy, joten silmä on valokuvien mukaan tehty |
| 2c | 2:14–2:20 | m06, m07, m16, m16b | "Miten noiden porojen jalat menee tuonne poron niin kuin ruumiin sisään?" ja laskettu juoksu "näyttää ihan kököltä (...) sama juttu kuin sen kullervon kävelyssä, kun sä laskit niitä askelpituuksia" (30.12. klo 0.3x–0.5x) | tehty: juoksu on oikean eläimen liiketallenne 1:1 (`elokuva/juoksu.py`; koira, AI4Animation D1_010, 3 laukkaa); askelta, sorkkien lukitusta ja väistöä ei lasketa. Vauhti 4,5–8 m/s tulee tallenteesta. Kukaan ei mene toisen eikä oksien läpi (mitattu: 0) |
| 2b | 2:14 | m06 | "miksi noi puusta alkaa tippumaan vasta noin": osuuko lumi musiikkiin | tehty: vyöry alkaa latvasta, ja latvat ovat kuvan yläpuolella, joten lumi näkyi vasta 0,4 s iskun jälkeen; nyt se lähtee kuvan yläreunasta täsmälleen iskulla |
| 3 | 2:15 | m06 | säikähdys: "leijuu", sitten pysähdys säikähdyksen jälkeen, sitten (30.12. klo 10.0x) "Miksi ei tässä näytä säikähdykseltä? (...) olisiko se voinut vähän nostaa ilmaan noita etujalkoja? Löytyisikö sille joku motion capture?" | tehty: oikean eläimen tallenne (D1_055 103,50–104,46 s), jossa neljällä jalalla seisova eläin nousee takajaloilleen; laskeutuessa se jatkuu suoraan käännökseen ja laukkaan (`juoksu.LIITOS`, jakso `saikky`). Ohjaus alkaa vasta, kun etujalat ovat maassa. Pätkä lähetetty klo 10.2x |
| 3b | 2:15 | m06 | "Juokseeko ne nyt porot (...) lumen pinnalla vai tekeekö ne nyt niitä jälkiä?" | tehty: korkeus mitataan neljän sorkan kohdalta rinteen mukaan (`Tokka._maassa`), ennen vain keskeltä; sorkat 15–27 cm hangessa ja jäljet jäävät |
| 3c | 2:15 | m06 | "molemmat takaporot juoksee suoraan päin puuta (...) Eikö niiden pitäisi juosta tonne aukkoon?" | tehty: kaikki kääntyvät kuusten väliseen aukkoon oikealla; väli lähimpiin oksiin yli metrin |
| 3d | koko elokuva | kaikki | kuva "vähän niin kuin nykii": puuttuvat ruudut väliin, maalattu tyyli säilyy ("smoothimpi"); 30.12. klo 9.5x: "ne häipyy noi päät tonne taustaan (...) ei ota huomioon (...) mikä on tausta ja mikä on etualalla" | porokohtauksissa m05–m07 tehty: välit on kuvattu oikeasti Blenderillä. Laskettu väliruutu (RIFE) hukkasi juoksevien porojen päät, joten julkaistussa videossa ei ole yhtään laskettua kuvaa. Muualla kuva vaihtuu yhä 12 kertaa sekunnissa: ajo pysäytettiin Nikon käskystä 30.12., eikä sitä jatketa kysymättä |
| 3e | 2:05–2:55 | m03b, m05, m12 | itse muutettu uuden poron takia: hengityshuuru pienempi, kamera vähän vasemmalle, poron reitti puiden välistä | tehty |
| 4 | 5:14 | y13 | lamppuja on 6, melodiassa 7 ääntä: seitsemäs lamppu, joka syttyy oman äänensä kohdalla | tehty: Niko kuuli oikein, tahdin 241 alussa sama sävel soitetaan uudestaan (mitattu molemmista levytyksistä) |
| 5 | 6:01 | y14 (ja y04–y07b) | pöllön pää kääntyy oudosti: höyhenten pitää elää käännöksen mukana | tehty: kaulan höyhenet liukuvat pään mukana ja pöyhistyvät naamakehän alla (`pollo._niska`); pää kääntyy yhdellä nopealla liikkeellä ja pysähtyy |
| 6 | 6:33 | y16 | huudossa silmät menevät kieroon: viha koko kasvoihin, hillitysti | tehty: molemmat silmät samaan suuntaan kaukaisuuteen (`harju.katse_kauas`), kulmat, nenänvarsi ja luomet mukana (ilme "raivo") |
| 7 | 8:50 | p03b, p04 | tähdet menevät horisontin läpi; Pohjantähti takaisin vähän matalammalle | tehty: tähdet ovat karttaa kauempana, joten maasto peittää ne; Pohjantähti 6 → 4 astetta |
| 8 | 1:24, 8:50 | s02, p03b, p04 | reitin piste venyy soikeaksi häntineen: pidettävä pyöreänä | tehty: piste kulkee kameran mukana sulkimen ajan, helmi kasvaa viivasta vasta irrallaan pisteestä |
| 9 | 11:24–11:46, 12:50 | p14y, p14k, p14b, k07 | takaa (järvi näkyy) villapaidassa möykky kuin kyttyrä; sama, kun isä tulee ovelle | tehty: omat kerrokset pois, valmis neule sellaisenaan (Niko klo 21.5x: "nyt se villapaita näyttää paljon paremmalta") |
| 10 | 11:28, 12:43 | p14k, k06 | edestä villapaita aivan vinossa; ovelta poispäin kävellessä "näyttää jotenkin pallolta" | tehty: sama |
| 11 | koko elokuva | kaikki | villapaita vieläkin pussimainen: korjaus kaikkiin kohtauksiin ja jokainen tarkistetaan | tehty hahmon malliin, 75 kohtausta katsottu läheltä omasta kamerastaan. Siinä löytyi ihoa niskassa (kädet ylhäällä, pää alhaalla) ja housujen vyötärö helman läpi (y19b): korjattu samaan malliin |
| 12 | 11:14, 13:09 | p14–p14k, k08b | istuessa kädet ilmassa eivätkä jaloilla, ja ne huitovat | tehty: kädet lepäävät jaloilla (0–15 mm housujen oikeasta pinnasta) ja pysyvät paikallaan, hartiat alhaalla. Sama vika oli pysäkin penkillä ja bussissa: korjattu |
| 13 | 13:14 | k08b–k10 | jalat menevät kehon läpi | tehty: uusi istuma-asento, kyynärvarret polvien päällä |
| 14 | koekuvat | vyötärö | "kuminauha tuossa vyötäisillä" (klo 21.5x) | tehty: housutkin valmiina mallina, vyötäröä ei leikata eikä kuristeta |
| 15 | 11:13 | p14 | itse löydetty mittarilla: vasemman kengän kanta oli 5 cm ylemmän rapun sisällä, ja kohtaus alkaa juuri kengistä | tehty |

**Versio 7 on hyväksytty ja julkaistu 30.12.2026 klo 14.35:** https://youtu.be/Is-2jOWsN5c ("Sibelius: Kullervo, Op. 7 – Introduction"; YouTuben tekijänoikeustarkistus: ongelmia ei havaittu). Kaikki yllä oleva on siinä (`runs/elokuva_v7/`, 4K-ajo alkoi 29.12. klo 23.06). Laatuvertailu lähetetty klo 23.12 (`vertailu_laatu.mp4`): paras laatu vie 34 s ruutua kohti eli koko elokuvaan noin 8 vuorokautta. Niko päättää tyylistä.

**Opit (katselu 12):** laskettu väliruutu ei tiedä, mikä on edessä: ennen lähettämistä katsotaan peräkkäiset ruudut nopeimmasta kohdasta, ei vain kuvattuja · säikähdys on oma liikkeensä, ei käännöksen alku: ensin nousu, sitten pako · "valmis animaatio" ei ole tallenne: lähteen pitää olla oikeasta elävästä otettu, myös eläimellä · reitti katsotaan loppuun asti: mihin eläin juoksee, ja onko siellä puu · eläimen jalat mitataan samalla tavalla kuin Kullervon: jokainen liikkeen vaihe, onko jalka ruumiin tai toisen jalan sisällä, ennen kuin yhtään kuvaa lähetetään · Nikon rajaus on päätös: kun hän sanoo, että vain yksi vaihtuu, muita ei vaihdeta · kun hahmoon tulee uusi vaate, vanhan vaatteen mukana lähtee myös se, mitä kukaan ei muista (ihon piilotus kauluksen alta, kauluksen väistö): jokainen kohtaus katsotaan läheltä omasta kamerastaan, `elokuva/hahmot.py` vie 20 minuuttia · käsi lepää vasta, kun etäisyys on mitattu vaatteen oikeasta pinnasta, ei kapselista · eläimenkin liike haetaan ensin valmiista animaatiosta, mutta **valmis ei ole sama kuin sopiva**: hyppyanimaatio oli hieno ja väärä, koska sitä ei verrattu siihen, mitä poro tekisi · **oikea valokuva viereen ennen kuin luonnon yksityiskohta tehdään** (silmä, turpa, sulka): kiilto teki silmästä lasikuulan · **kun samaa mallia on paikattu koodilla jo toisen kerran, haetaan parempi malli:** 1 500 pisteen poroon oli itse tehty silmät, korvat, parta, turkki ja värit, ja Niko näki sen heti; valmis Caribou vei tunnin ja näyttää porolta · kun asento lähetetään, se katsotaan kokonaan päästä varpaisiin, ei vain korjattua kohtaa.

## Katselun 11 asiat (29.12. klo 0.4x–1.5x, 4K-pätkät: "Tämä on kuitenkin tunteellisesti tärkein kohta saada oikein")
**Kaikki alla oleva ja katselujen 9 ja 10 korjaukset ovat versiossa 6** (`runs/elokuva_v6/Kullervo_4K.mp4`, lähetetty 29.12. klo 14.1x): Niko katsoo, ja hänen sanansa siitä ovat katselu 12.

| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 12:43 | k06 | Kullervo näyttää ilmapallolta, kun hän kävelee ulos | tehty: paita oli tässä jäykkä kuori (versiosta 3 asti), nyt kangasta niin kuin kotiin kävellessä |
| 2 | 12:43 | k06 | kävely kuin "joku alieni olisi ottanut Kullervon valtaansa", hiippailua | tehty: CMU 104_35 "SlowWalk" 1:1, niveliin ei kosketa (`askel.Sellaisenaan`). Oma vikani: olin venyttänyt askeleet basson säveliin (viimeinen viidesosavauhtiin), lukinnut jalat (polvi nykäisi 5 → 48 astetta) ja kääntänyt käsiä. Pätkä 12:41–13:08 lähetetty 29.12. klo 3.4x |
| 3 | koko elokuva | ryhti | hartiat takana, vatsa eteen työnnetty: "zombie", "ankka"; pitää olla ryhdikäs nuori mies | tehty moottoriin: tallenteiden nollakohta korjattu saman ihmisen seisonnasta; lantio oli 13–20 cm nilkkojen edessä ja polvet 20–30 astetta koukussa |
| 4 | koko elokuva | kädet | "3 kertaa liian isot", "enemmän niinku orankilta" | tehty: rystysten leveys 13,5 → ihmisen mitta, kämmen reittä vasten (kämmenselkä osoitti eteen), sormet vierekkäin |
| 5 | koko elokuva | paita | miksi se ei ole sama joka kohtauksessa | tehty: malli oli sama, mutta kolmasosassa kohtauksista se laskettiin jäykkänä; nyt aina kankaana |
| 6 | 12:52 | k07 | isän varjo: "Älä koske siihen isän varjoon" | ei muutettu: isän hahmo ohittaa uuden nollakohdan (`keho.ilman_nollakohtaa`), mitattu ennallaan |
| 7 | 12:47, 9:15, 13:47 | k06, p06, p07, y21, k11 | itse löydetty (riippumaton katselija k06:sta): viimeinen askel näytti sivuaskeleelta | tehty moottoriin: tallenteiden ihmiset ovat kapeampia tai leveämpiä kuin hän, joten samoilla kulmilla askeleet menivät 22–34 cm leveiksi (104_35) tai ristiin (91_10, 1–9 cm). Nyt askelleveys on kaikissa kävelyissä 8–18 cm (`keho.ASKELLEVEYS`), ja viimeinen askel tuo hänet haara-asentoon (nilkat 34–39 cm, sama k06:n lopussa ja k07:n alussa). Samasta syystä keho huojui k06:ssa 14–17 cm askelta kohti, tallenteen ihmisellä 4–10 cm: nyt 6–9 cm (`askel.Sellaisenaan.HUOJUNTA`) |
| 8 | 5:36–6:33 | y13–y17 | itse löydetty: kun ryhti suoristui, pää nousi 18–32 astetta ja otsalampun valo osui taivaanrantaan, ei enää tiehen | tehty: lamppu osoittaa saman verran alemmas (`alas=`) |
| 9 | 6:55–7:18 | y18, y18b, y19, y19b | itse löydetty: uusi ryhti muutti myös hyväksyttyjä asentoja (jäähän lyöminen, auringon tervehdys) | tehty: ne ovat ennallaan (`keho.ilman_nollakohtaa`); y18 kävelee ryhdikkäänä ja painuu samaan kumaraan kuin ennen |
| 10 | 7:15 | y19 | itse löydetty valmiista ruudusta: polvillaan ollessa lahkeiden suut näkyivät kuvan alareunassa mustina aukkoina | tehty: rajaus 4 % ylemmäs, muuten sama kuva |
| 11 | 0:26–8:10, 9:46 | a02b, a04, a05, a07, a08, m01, y02b, y08c, y16b, y20, y20b, y21, p07y | itse löydetty: 13 kohtausta oli jäämässä vanhaan kumaraan ryhtiin ja isoihin käsiin, koska olin arvioinut, ettei ero näy | tehty: vanha ja uusi rinnakkain läheltä, ja kaikki, joissa ero näkyy, renderöidään uudestaan |
| 12 | 6:00–6:08 | y14 | itse löydetty valmiista 4K-ruudusta: kun ryhti suoristui, kengät jäivät 1–3 cm märän tien yläpuolelle, ja se näkyi heijastuksesta | tehty: sama tallenne (91_35) sellaisenaan ilman lukittuja jalkoja (`askel.Sellaisenaan` + `harju.kengat_tiehen`); kengät tiessä alle 1 cm:n tarkkuudella, ei läpimenoja |
| 13 | 6:33–6:42 | y16 | itse löydetty: huudossa kaulan jänteet pistivät kahtena piikkinä kauluksen reunan yli | tehty: `hahmo.kaula_kauluksen_alle`, sama kuin lopun huudossa |
| 14 | 0:26–1:25, 2:27–2:42, 4:05, 7:00–7:15 | pyöräily (a04), m08b, m09b, y02b, y18, y18b | itse löydetty, kun katsoin joka kohtauksen ranteet läheltä: uusi käsi on kapeampi, ja hihansuussa näkyi musta aukko, jossa ranne loppui kesken | tehty: ranne jatkuu hihan sisään, kun käsi on rauhassa (`h.ranne_syvalle = True` ennen esitystä), ja hihan nurja puoli on tummansininen eikä musta |
| 15 | 7:21 | y20 | itse löydetty: laskeutuvan käden sormet näyttivät läpikuultavilta | tehty: ne ruudut 16 näytteellä; kahdella näytteellä kohinanpoisto arvasi liikkuvat sormet taivaan värisiksi |
| 16 | 3:38–3:46 | m19, m19b | itse löydetty, kun vertasin joka kohtauksen kasvoja versioon 5: ryhti nosti pään pystyyn myös surussa, ja alas suunnattu katse jäi tuijottamaan | tehty: niska ja pää painuvat suoraan tallenteesta (`metsa.paa_painuksissa`), vartalo pysyy ryhdikkäänä |
| 17 | 0:34, 0:57, 8:45 | a02c, a06b, p03 | itse löydetty: vanhat isot kädet näkyivät näissä vielä läheltä | tehty: renderöity uudestaan |
| 18 | 9:46 | p07c | itse löydetty uudesta renderistä: avain irtosi kämmeneltä. Kangaspaita tarvitsee 34 ruudun esirullan, ja se leikattiin luiden paikoista mutta ei kierroista | tehty moottoriin (`demo.nayttele`); mittari huomaa nyt, jos esine irtoaa kädestä. Elokuvassa on sama kuva kuin versiossa 5 |

**Opit (katselu 11):** hahmoa ei saa katsoa vain edestä: sivulta vatsa ja lantio paljastuivat heti · ihmisen mitat (käsi, polvet, lantio) verrataan taulukkoon, ei silmään · nollakohdan virhe oli kirjattu tähän listaan jo 27.12., mutta korjattu vain yhteen kohtaukseen: moottorin vika korjataan heti kaikkialta · tallenne ei ole "sellaisenaan", jos sen aikaa, jalkoja tai käsiä muuttaa. · **kun yhteistä ryhtiä muutetaan, jokainen kohtaus katsotaan vanhan rinnalla:** siinä näkyivät otsalampun valo ja auringon tervehdyksen pää, jotka eivät olisi näkyneet uudesta kuvasta yksin. Kasvot katsotaan rinnakkain läheltä: suru on pään asennossa, ja se katosi kuvasta, vaikka asento oli sinänsä oikein.

## Katselun 10 asiat (28.12. klo 16.4x, versio 5: "Melkein ollaan valmiita tämän projektin kanssa", "erittäin hyvää työtä")
| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 12:41 | k06 | kävely rappusia alas: jalat kuin spagettia, ei aidon näköinen | tehty, pätkä lähetetty klo 17.26 tallenteen rinnalla: CMU 104_35 "slow walk", sama ihminen kuin metsäkävelyssä, sellaisenaan ja sama jalan lukitus (`kooda.basson_askeleet`). Rappuset jäävät kuvan ulkopuolelle: hän tulee ne alas, kun katsotaan hänen nimeään |
| 2 | 12:52 | k07 | isän varjolla lumessa alien-kädet; mieti ensin, miltä isän varjon pitää näyttää | tehty: iso, tuttu mies talvitakissa ja rukkasissa, vaatteet oikeana geometriana (`takki.py`), sama kävely kuin hyväksytyssä kesän varjossa |
| 3 | 13:09 | k08b | sormi menee otsasta läpi; mitä hän tekee ja miksi? Yksi idea, joka näkyy hyvin | tehty: **hän vahtii oven alta tulevaa valoa.** Huokauksella hän luovuttaa ja painaa päänsä, ja vasta sitten valoon astuu joku. Kädet eivät tee mitään eivätkä koske mihinkään |
| 4 | 13:36 | k10b | avainta katsotaan kahdesti; lopun viimeistely kuntoon | tehty: hän on jättänyt avaimen nimilaudan päälle lumeen; näppäyksellä lumihiutale laskeutuu avaimelle, sitten hän kävelee pois kädet tyhjinä |
| 5 | 13:47 | k11 | ikkunaan syttyvä valo ja näkymä taloon | **hyväksytty** ("Se minusta näyttää kauniilta") |
| 6 | 7:18 | y19–y20 | käsien nosto luonnollinen loppuun asti | tarkistettu ruutu ruudulta: lasku jatkuu leikkauksen yli ja kädet ovat kyljillä vajaassa kahdessa sekunnissa |
| 7 | 7:00 | y18 | kyykistyessä sukat menevät väärin eivätkä jalat ole kunnolla maassa; muuten hyvä. Välikuvasta klo 17.2x: "ei taida kenenkään ihmisen nilkka taipua tommoseen asentoon" | tehty: kantapää pysyy kengässä (`hahmo.kantapaa_kengassa`), kengän kärki litteänä tiessä, kantapää korkealla varpaiden yläpuolella ja nilkan kulma aina yli 55 astetta (`harju.kengat_tiessa`, `NILKKA`) |
| 8 | 8:50 | p03b, p04 | tähtien kaari on laakea: pitäisikö sen olla ympyrän kaari? **Suunta pysyy myötäpäivään** (Niko klo 17.2x: "Mä oon kerran sanonut tästä jo") | tehty, pätkä lähetetty klo 17.18 ("C'est ça"): ympyrän kaaret myötäpäivään. Klo 17.2x: Pohjantähti vähän korkeammalle taivaanrannan yläpuolelle (`saumat.NAPA`, 6 astetta) |
| 9 | 0:26, 9:24, 11:58 | a02b, p05, p14c | itse löydetty, kun kävin läpi koko elokuvan läpimenorivit: sormet reiden tai pään läpi. Mittari oli löytänyt ne, mutta ne oli kirjattu hyväksytyiksi | tehty: käsivarret muutaman asteen irti kyljestä (`askel.kadet_irti_reisista`), nyrkki kauemmas päästä. Poikkeuslistalle (`tarkistus.py`, `HYVAKSYTYT`) pääsee vain kohta, joka on katsottu 4K-ruudusta läheltä, eikä käsi pään läpi koskaan |

**Opit (katselu 10):** kun yksi asia muutetaan, jo päätetty pysyy: tähtien suunta kääntyi, vaikka vain kaaren muotoa pyydettiin · tallennetta ei "korjata" sen jälkeen, kun se on valittu: 91_10 astui samalle viivalle, ja sen jalkojen levittäminen teki spagetin. Vaihdetaan tallennetta (`build/elokuva/liike/`, haku pysähdyksistä) · eleellä pitää olla syy, joka näkyy seuraavassa kuvassa: hän katsoo valoa, ja seuraava kuva on se valo · nivelkulmat mitataan ihmisen rajoja vasten, ei vain kosketusta · näkyvä LÄPI-rivi pysäyttää työn: sormi otsan läpi oli mittarin listalla jo ennen kuin Niko näki sen · apurin tulos katsotaan samalla silmällä kuin oma: nilkan 29 astetta meni apurilta läpi, koska siltä pyydettiin vain kosketusta.

## Katselun 9 asiat (28.12. klo 14.1x)
| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | koko elokuva | kaikki, joissa hän näkyy | tukka kuin *Kullervon kirouksessa*: ei yli kammattu, vaan vähän mihin suuntaan sattuu; mieluummin valmis miehen pitkän tukan malli | oikea tukka sovitettu, vertailukuva lähetetty klo 14.30; koko elokuva renderöidään sillä yön yli (versio 6) |
| 2 | 7:15–7:21 | y19, y19b | käsien nosto auringossa näyttää haukotukselta: kädet sivuille ylös ja vähän eteen, kämmenet kohti taivasta; tavallinen käsien nosto, ei joogaliike | tehty: asento hyväksytty testikuvasta ("just tuollaista asentoa mä toivon"), liikkuva pätkä lähetetty klo 16.06: `harju.tervehdys`, käsivarret tallenteesta 144_32 |
| 3 | 7:15, 7:20 | y19, y20 | hän nousee kahdesti seisomaan | tehty: lätäkkökuvassa hän jo seisoo ja laskee kätensä, liike jatkuu yli leikkauksen |
| 4 | 7:16–7:21 | y19–y20 | kädet eivät saa jäädä ilmaan; ele sopii musiikkiin, sitten leikataan | tehty: auki soinnun soidessa, laskeutuvat sen hiipuessa, leikkaus ensimmäiseen näppäykseen (`tervehdyksen_ajat`) |
| 5 | 3:16 | m14 | itse löydetty: lumiverho katosi yhdessä ruudussa, kun kamera peruutti sen läpi | tehty: verho ohenee vähitellen (`tuisku.Lumiverho`, `metsa.pyry`) |
| 6 | 7:18 | y19b | itse löydetty: kauluksen reunasta pilkisti ihoa takakenossa | tehty: `hahmo.kaula_kauluksen_alle` |
| 7 | 7:16–8:05 | y19, y19b, y20, y22, v01, v01b | itse löydetty: hengityshuurun harva reuna jätti kirkkaalle taivaalle tummia pisteitä (vain 4K) | tehty: aamuauringossa huuru vain lisää valoa eikä peitä mitään (`huuru.Huuru(aurinko=)`) |

**Opit:** kehoon ja vaatteisiin haettiin valmis malli heti, mutta tukkaa laskettiin itse kolmesti. Valmis oikea malli etsitään aina ensin, myös hiuksille · tallenteen nimi kertoo, miltä se näyttää: "Stretch and yawn" on haukotus, vaikka kädet nousevat · ele ja leikkaus suunnitellaan yhdessä musiikin kaaren kanssa: lähtö, auki, lasku, ja vasta sitten leikkaus.

## Katselun 8 asiat (28.12. klo 0.1x–0.3x, 4K-näytekuvat)
| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 3:50 | y02 (ja y11, y12, y12b) | pyörä leijuu ilmassa | tehty: oli 8 cm maan yläpuolella, koska korkeus oli arvattu luku; nyt renkaat ja tukijalka maassa |
| 2 | 0:10 | a01, a02, a02b, m01, m19, y-otokset | pyörä nojaa tukijalasta poispäin | tehty: nojaa tukijalkaansa |
| 3 | 1:33 | m01 | lumiselle tielle renkaanjäljet siihen, mistä on ajettu | tehty: ura kaartuu tietä pitkin kameran vierestä pyörän alle |
| 4 | – | y12, y22b, v01b, p01 | itse löydetty: bussin vasemmat renkaat 3–4 cm ilmassa | tehty: kori kallistuu tien mukana |
| 4b | 3:50 | y02 ja muut pysäkkikuvat | itse löydetty: merkin ja lampun juuren lumikasat 4 cm ilmassa | tehty: lasketaan maan pintaan (`Pysakki(maa=...)`) |
| 5 | – | lähikuvat | itse löydetty: päälaen suortuvat risteilivät kuin tikut (vain 4K) | tehty: suortuvaksi vain hius, joka kulkee naapuriensa suuntaan |
| 6 | 12:12 | k02 | itse löydetty: huudossa ihoa pilkisti kauluksen reunan yli, ja lentävä tukka näytti 4K:ssa huovalta | tehty: `kaula_kauluksen_alle`, ja tukka suortuvina ilman liike-epäterävyyttä kahdeksalla näytteellä |
| 7 | 0:34, 0:53 | a02c, a03, a05, a06 (ja a07, a08) | itse löydetty 4K-kuvasta: ajaessa renkaat olivat hetkittäin 5 mm irti tiestä, ja lähikuvassa varjon ja renkaan väliin jäi rako | tehty: tien pienet kuopat tasoitettu renkaiden kohdalta (`ranta.korkeus`), rengas painuu 3 mm lumeen joka ruudulla; `mittaa.py` vertaa rakoa nyt kameran etäisyyteen |
| 8 | 2:22, 2:42 | m08, m09c (ja m09b) | itse löydetty: hän seisoo tai kävelee umpihangessa, eikä takana ole jälkiä | tehty: alussa toinen jalka on kesken askelen ilmassa, ja siitä laskettu jälki jäi hangen yläpuolelle (`hanki.polku_takana` laskee nyt siitä, mihin jalka astuu); aukiolla hänen ja lauman jäljet puoliksi lumen peitossa |
| 9 | 8:45, 9:03 | p03, p04b | itse löydetty: bussissa käsi leijuu 3–5 cm polven yllä | tehty: sama ote kuin pysäkin penkillä (`liike.ote` "kammen"), väli mitattu housujen pintaan |
| 10 | 5:36 | y11b (ja 4:34 y05) | itse löydetty: pysäkin takana lumikasa näyttää valkoiselta putkelta | tehty: `pysakki.kinos`, korkein lasia vasten ja laskee loivasti maahan |
| 11 | 1:48–3:50, 6:20–8:10 | metsäotokset (m02, m03, m03b, m06, m08, m09, m11, m12, m19, m20) ja penger (y15b, y19, y20b, y22b) | itse löydetty: lumella, penkassa ja tiellä ohuita mustia viiruja, sillä tiheän ja harvan maan väliin jäi rako | tehty: harva maa alkaa täsmälleen tiheän reunasta (`metsa.maa_verkot`, `hanki.Puuteri.kehys`, `hanki.Hanki.reunaan`, `harju_maa.verkot`) |
| 12 | 2:14–2:56 | m07, m08, m09, m11, m12 | itse löydetty: lumensa pudottaneen kuusen rungossa musta raita, koska puumallilla oli kaksi runkoa vierekkäin | tehty: yksi runko, jossa on kaarna (`metsa._rungotta`) |
| 13 | 0:26–1:25 | a02b, a04, a05, a06b, a07, a08 | itse löydetty: ruokojen röyhyt olivat palikoita ja tien pinnassa oli musta rako | tehty: oikeat töyhdöt (`ranta._royhy`), tien pinta raoton (`ranta.maa`) |
| 14 | 3:50, 0:34, 0:53 | m20b, a02c, a06 | itse löydetty: ketjun lenkit ja takahaarukan pää olivat laatikoita | tehty: kahdeksikon muotoiset lenkit, tapit ja rullat (`pyora._lenkki`), pyöristetty haarukanpää ja mutteri |
| 15 | 7:35 | y21 | itse löydetty: joutsenet olivat muna ja keppi | tehty: laulujoutsenen runko, laskostetut siivet, kaula ja keltamusta nokka; pää kääntyy (`harju._joutsen_tarkka`) |
| 16 | 11:13 | p14 | itse löydetty: lähioksan koivunlehdet olivat neliöitä ja irti vitsasta | tehty: lehden oikea muoto ja ruoti (`kesa._oikeat_lehdet`) |
| 17 | 9:46, 13:35 | p07c, k10b | itse löydetty: avaimen renkaassa näkyi kulmia ja sauma | tehty: sileä rengas (`kotipiha._rengaspinta`) |
| 18 | 6:20–8:10 | y15–v01b (penger) | itse löydetty valmiista ruudusta: kaukaiset rannat katkesivat taivaanrannassa pystysuoraan tien suunnassa, ja tie loppui 900 metrin päässä järveen | tehty: vastaranta on ehjä, ja tie jatkuu sinne asti (`harju_maa.rannat`, `Penger._kartta`) |
| 19 | 2:15, 2:22, 3:21 | m06, m08, m16 | itse löydetty valmiista ruudusta: rivin 8 korjaus ei näkynyt. Jäljet olivat hangessa, mutta ne tulivat samalta tasalta, eivätkä ne erottuneet varjossa matalalta kuvattuna. Harjanteella (m16) niitä ei ollut lainkaan | tehty: jäljet tulevat vasemmasta alakulmasta hänen luokseen. Aukiolla (m08) ne ovat syvemmät ja reunalla on murtunutta lunta; alussa leijuva lumipöly peittää ne, ja ne tulevat esiin, kun pöly laskeutuu. Harjanteella ne tulevat metsästä niin kuin huipulla (m14) |

**Kaikki 123 otosta käyty läpi kahdesti (28.12. klo 4 ja klo 8).** Ensimmäisellä kierroksella katsoin, mihin mikin koskee ja pysyisikö se pystyssä (rivit 7–10). Arkki oli pieni, joten en nähnyt muotoja. Toisella kierroksella jokainen kuva oli koko ruudun levyinen, ja silloin löytyivät rivit 11–17 (18 ja 19 valmiista ruuduista, 28.12. klo 11.30): kaikki asioita, jotka 960 pisteen kuvassa olivat alle neljän pisteen kokoisia. Korjaukset ovat vain 4K-ajossa (`TARKKA=1`).

**Opit:** hänen jalkansa ja kätensä mitattiin joka ruudulta, mutta esineitä ei kukaan ollut mitannut: mittari kertoo vain sen, mitä siltä kysytään · katsoin näytekuvan isona ja huomasin hiukset, en pyörää: kuva katsotaan esine kerrallaan, ei yleissilmäyksellä · **4K-koekuva katsotaan täydessä leveydessä, ei arkilta:** neljän kuvan arkilla palikat, raot ja kaksoisrunko eivät näkyneet · kun yhdessä kuvassa on geometriavika, sama funktio katsotaan heti kaikista muistakin otoksista, joissa sitä käytetään · **korjaus on tehty vasta, kun se näkyy valmiissa ruudussa:** se, että jälki on mitattuna hangessa, ei riitä.

## Katselun 7 asiat (27.12. klo 18.2x, versio 4: "Nyt ollaan jo tosi lähellä")
| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 8:06–8:13 | v01, v01b | bussiin nouseminen: robottikävely, ovi ei toimi, jalat lattian läpi. Ei tarvitse näyttää: bussi tulee vähän myöhemmin, ja seuraavaksi hän on kyydissä ("kyllä me uskotaan") | tehty, pätkä lähetetty klo 19.20: nousu pois; bussi kasvaa paisutuksen mukana ja pysähtyy juuri ennen kertausta, ja seuraavassa kuvassa se jo ajaa. Väliin hänen kasvonsa: edellinen bussi ajoi ohi, joten hän ei usko tähänkään, ennen kuin valot osuvat poskeen |
| 2 | 11:32 | p14k | isän varjo | **hyväksytty** ("toimii oikein") |
| 3 | 12:10–12:17 | k01, k02 (ja k03–k07) | revontulet vain ilmestyvät, liian nopeasti ja yhteen kohtaan; pitäisi alkaa syttyä heti 12:10 ja täyttää koko taivas | tehty, pätkä lähetetty klo 19.50: `kooda.KoodanTaivas`: matala kaari syttyy ensimmäisestä lyönnistä järven ylle ja valo juoksee sitä pitkin, säteet nousevat kohotahdilla, koko taivas palaa oktaavilla, ja kajo jää loppuun asti |
| 4 | – | koko elokuva | 4K-versio YouTubeen, kun edelliset on korjattu | tekeillä: jokainen otos katsottu 4K-kuvana, yöajo 27.–28.12., valmis video `runs/elokuva_v5/Kullervo_4K.mp4` |

**Opit:** taivas suunnitellaan kameran suuntiin, ei kartalle: koko taivaan revontuli oli olemassa, mutta kamera katsoi juuri siihen suuntaan, jossa oli yksi verho · asia, joka alkaa musiikissa, alkaa kuvassa samasta sävelestä pienenä ja kasvaa huippuun, ei syty huipulla · yhteiseen hahmoon tehty korjaus rikkoi heti toisen kohtauksen kasvot: korjaus tehdään kohtaukseen, ja ensimmäiset valmiit ruudut katsotaan aina ennen kuin jono jatkaa · hahmon kasvoja lähikuvassa ei saa kadottaa kääntämällä hänet poispäin · **suuri koko paljastaa sen, mitä pieni peittää:** jokaisesta otoksesta katsotaan yksi 4K-ruutu läheltä ennen isoa ajoa. Näin löytyi, että männynoksat olivat umpinaisia lehtiä ja räntä suorakaiteita (ominaisuuden nimi `uv` on Blenderin renderöijän varaama ja antoi nollaa) ja että yömetsän taustapuut olivat kulmikkaita kokkareita.

## Katselun 6 asiat (27.12. klo 14.4x, versio 3: "Aivan tosi upeata, hienoa työtä")
**Kaikki alla oleva on versiossa 4** (`runs/elokuva_v4/Kullervo_v4.mp4`, lähetetty 27.12. illalla): Niko katsoo, ja hänen sanansa siitä ovat katselu 7.
| # | Aika | Kohta | Asia | Tila |
|---|---|---|---|---|
| 1 | 3:13 | m14 | myrsky peittää Saanan, joka oli kohtauksen pointti: vähän vähemmän myrskyä | tehty: lumi matalana, Saana näkyy koko otoksen |
| 2 | 3:47 | m20 | ketjun katkeaminen puuttuu kokonaan: takaisin niin, että se näkyy | tehty: oma lähikuva m20b, ketju katkeaa puhaltimien vastauksella (tahti 152.5) |
| 3 | 8:12–9:15 | p01–p05 | vuorokausi: aamu bussiin ja bussissa → päivä kuluu kartalla → ilta, kun lukee SEURAAVA ÄIJÖLÄ | tehty: aamu bussissa → kartta ja tähdet (aika kuluu) → ilta, kun näytössä lukee SEURAAVA ÄIJÖLÄ. Kartalla ei ole päivää |
| 4 | 8:48 | p03b | ei ympyrää, leikkaus suoraan karttaan | tehty: suora leikkaus lautasella |
| 5 | 8:53 | p04 | tähtitaivas täyteen, maailman reuna ei näy; pyörimissuunta tarkistetaan | tehty: tähdet taivaanrantaan asti, maasto jatkuu; kamera katsoo etelä-kaakkoon, joten tähdet nousevat vasemmalta ja laskevat oikealle (Niko oli oikeassa) |
| 6 | 9:15 | p06, p07 | kävely vaivalloinen, kädet villapaidan läpi | tehty: harjutien kävely, kangas päällä |
| 7 | 10:14 | p09b | isän jalkojen varjo välkkyy, mustia laatikoita; tulee kerran, seisoo ja lähtee | tehty: varjo 10:19–10:22, lautojen tärinä pois |
| 8 | 11:13 | p14–p14k | istuessa kädet staattiset ja polvien läpi | tehty uudestaan 15.5x: kyynärvarret polvilla, ranteet löysästi ristissä; mitattu joka ruudulta oikeasta kehosta, 0 läpimenoa (ensimmäisessä korjauksessa kädet olivat 8 cm reisien sisällä) |
| 9 | 11:36 | p14k | isän varjo alien, ojentaa kättä, alkaa ilmasta | tehty kolmannen kerran 17.5x: ensin käsi roikkui irrallaan (17.2x), sitten hahmo liukui (17.4x). Nyt oikea lamppu hänen takanaan ja oikea kävely, ei lakkia eikä aseteltuja käsiä |
| 10 | 11:43 | p14l–p14b | paluu: ei nousua; hän istuu, maailma vaihtuu, hän havahtuu | tehty: sama kuva kesällä ja talvella, hän istuu, säpsähtää (sama tallenne takaperin) ja katsoo ovelle; nousu jää leikkaukseen |
| 11 | 11:58 | p14c | lumihiutale pisarassa pois, pisarat luonnollisiksi | tehty: kirkas pisara jääpuikon kärjessä |
| 12 | 12:12 | k02 | huudon villapaita putki, hartiat miten sattuu | tehty: kangas päällä, molemmat kädet ylös tallenteesta 19_10 |
| 13 | 12:50 | k06, k07 | jalkaterä pystyssä, jalat yhdessä: oma haara-asento | tehty: syy oli, että hän pysähtyi tallenteen kohtaan, jossa toinen jalka oli vielä ilmassa (leijui 5 cm koko seisomisen ajan), ja kääntymisen jälkeen varpaat jäivät pystyyn. Nyt molemmat kengät ovat lumessa 0–9 mm:n tarkkuudella, ja haara-asento on mitattu hänen omastaan (77_02: nilkat 39 cm, polvet 30 cm); portaissa jalka ei uppoa askelmaan |

**Koekuvista klo 15.2x:** 1) kädet menivät yhä reisien läpi, vaikka sanoin asennon olevan kunnossa → en ollut mitannut sitä; nyt mittaus on pakollinen · 2) kartassa oli järvi, aurinko ja päivä → "samannäköinen kuin ne aikaisemmat korkeuskäyrät, plus nuo tähdet" · 3) tie meni järveen → penger ja lähtö maalta · 4) "päivä kuluu kartalla" tarkoitti, että **aika kuluu**, ei että kuvassa on päivä: kun Nikon lauseen voi ymmärtää kahdella tavalla, valitaan se, joka muuttaa vähiten hyväksyttyä kuvaa.

**Hyvää tässä katselussa:** käsien nosto auringossa · myrskyn nousu · koputukset ("oikeassa taimissa") ja ilmeet · siirtymä takaumaan · punainen silmä ("äärettömän hyvä") · tähdet kohokohdassa · lopun varjot · bussi · lopun kääntyminen.
**Opit:** yhden ruudun vika ei näy kuvasarjasta → `elokuva/valke.py` ajetaan aina ennen kokoamista · `kangas=False` tekee neuleesta jäykän putken → lähikuvissa ja käsien noustessa kangas on päällä · tallennetta ei venytetä: neljän sekunnin istuminen puolessa minuutissa on patsas, tallenne soitetaan omassa vauhdissaan edestakaisin · kun Niko sanoo, ettei jokin näy kunnolla, se tehdään näkyväksi eikä jätetä pois · jokainen uusi otos katsotaan isona myös käsien kohdalta: taustan lumi osui p14b:ssä kämmeneen ja näytti valkoiselta esineeltä kädessä, eikä se erottunut pienestä kuvasta.

## Katselun 5 asiat (27.12.) ja niiden tila
**Kaikki alla oleva on versiossa 3** (`runs/elokuva_v3/Kullervo_v3.mp4`, lähetetty 27.12. iltapäivällä): Niko katsoo, ja hänen sanansa siitä ovat katselu 6.
Tilat: **tehty** = korjattu, Niko ei ole vielä nähnyt · **tekeillä** · **tekemättä**

| # | Kohta | Asia | Tila |
|---|---|---|---|
| 1 | koko elokuva | karkea tyyli on lopullinen tyyli | tehty (päätös) |
| 2 | koko elokuva | tukka blondimmaksi, ei punertava | tehty |
| 3 | koko elokuva | Bournemouth 1970: joka isku, trioli ja paisutus tarkistettu äänestä | tehty |
| 4 | a02c–a08 | pyörällä on massa: tasainen kiihdytys | tehty |
| 5 | m12–m13 | lumimyrskyä enemmän jo noin 2:55 alkaen | tehty: lumi seuraa musiikin voimaa jo ennen kasvua |
| 6 | m16 | porot toistensa läpi ("ei se mitään") | tehty: rungot eivät mene toistensa läpi |
| 7 | y02–y07, v01 | pysäkkikyltti: levy tolpan päästä sivulle, matala letterbox | tehty: lippukilpi 80 x 34 cm, oikean merkin mukaan |
| 8 | y08 | pöllön lähtö: katse ja ylävartalo ensin, ei töpöttelyä | tehty: lähtö tallenteesta, yksi askel |
| 9 | y18 | polvistuminen: ei outoa askelta eikä terävää kyykkyä | tehty: vajoaminen tallenteen rytmissä |
| 10 | y19, y19b | molemmat kädet ylös auringossa: ei kuin demonilla | tehty 27.12. klo 13.40: oikea tallenne 113_23, ylävartalo sellaisenaan ja ihmisen omassa vauhdissa (`harju.tallenteesta`) |
| 11 | y20–y20b | vedenrenkaat täsmälleen pizzicatoihin | tehty: ajat mitatusta äänestä, katsottu valmiista kuvista |
| 12 | v01 | kääntyminen pysäkillä | tehty: jalat paikallaan, katse seuraa bussia |
| 13 | p03–p05 | ensin matka, ÄIJÖLÄ vasta lopussa: kartalla kuluu yö ja päivä → p04b bussin sisältä auringonlasku järven yllä, näyttö SEURAAVA ÄIJÖLÄ → perillä sininen hämärä, ei kylttejä | tehty |
| 14 | p04 | kodin ikoni pois kartalta | tehty |
| 15 | p05 | piirrettyä taloa ei näytetä oikean talon päällä | tehty |
| 16 | p06–p07 | kävely kotiin metsäkohtauksen tavalla | tehty: metsän kävely |
| 17 | p07c, k10b | avain: hän vain katsoo sitä, oikea ote | tehty: `kotipiha.avainkuva` (koestudio valokuvan mukaan), sama kuva ovella ja lopussa |
| 18 | p08–p10 | käsien ja koputuksen tarkkuus | tehty: käsi nousee ihmisen vauhdilla, hän seisoo kauempana ovesta |
| 19 | p10–p12 | lyönnit oveen orkesterin sykkeeseen | tehty: mitattu 1–2 ruudun päässä äänestä |
| 20 | p13–p14 | takauma alkaa siitä, missä oboe ja viulu alkavat (`syke`) | tehty: alkaa ensimmäisestä näppäyksestä |
| 21 | p14l | liian nopeat liikkeet siirtymässä nuoruuteen | tehty: kamera liikkuu, ei hän |
| 22 | p14, p14k | kesän taustapuut rumat, ruoho hyvä: puut tehdään hyvin, niitä ei oteta pois | tehty: tuuheat koivut ja kuuset 35–60 m päässä, latvat kuvassa, auringon linja vapaana |
| 23 | p14k | isän varjo: ei alien-kättä, ei kosketa; käsi ei saa katketa | tehty: tallenteen ihminen, koko varjo mahtuu ovelle |
| 30 | p14–p14k | istuu portailla kuin hiippari, kädet polvilla | tehty: tallenne 14_31 (`askel.istuva`), istuin mitattu pintaan |
| 31 | v01b, p01, p05 | bussin ikkunat kuin akvaario | tehty: samat penkit kuin sisäkuvassa, tummat lasit, ei vaahtoa alareunassa |
| 32 | kaikki | käsien asennot gorillamaiset | tehty: roikkuvat kädet tallenteesta sellaisinaan, sormet rentoina |
| 33 | p05 | "pieni apina" bussia vasten; bussi ajaa päälle | tehty: tallenne 113_16 nollattuna suoraan seisontaan (`liike.nollaa`), 1,7 m bussista |
| 34 | y02–y04c, k08b–k10 | istuminen laskettua: sormet kynsinä, leijui 2–4 cm | tehty: 14_31 penkillä, 82_05 ovea vasten; mitattu 0–5 mm pinnasta |
| 24 | k06 | kääntyminen koodassa | tehty: hän on jo pihalla, kävelee ja pysähtyy (tallenne 91_10) |
| 25 | k07 | kääntyminen, kun isän varjo tulee | tehty: sama tallenne kääntyy ja lähtee kohti ovea |
| 26 | k08–k10 | kyyry: hartiat korvissa | tehty: ei polvistu, vaan istuu selkä ovea vasten |
| 27 | k08b–k10 | polvet ilmassa (mitattu 2–3 cm) | tehty (sama) |
| 28 | k08b–k10 | leijuu, liian lähellä ovea | tehty (sama) |
| 29 | k11 | lopun kävely hiippailua | tehty: metsän kävely |

## Samat viat muualla (Niko ei ole maininnut)
Korjattu samalla tavalla: tiekävelyt y13, y14 ja y21 tallenteesta · y10 ja y22 ilman astelua, ja kämmen silmien yltä pois (ei onnistunut neljällä yrityksellä) · k01 ei enää käänny ennen leikkausta · p14b ja p14c ilman kääntymistä.

## Tätä ei saa rikkoa (Niko kehunut)
Alku 0:00–0:16 · hymy ja nousu huipulle 1:06 · fermaatti tien päässä · porokohtaus m03–m09: kävely ja kädet · riekko · porot juoksevat kaukana · sutiminen · pöllö · bussin ohiajo ja katoaminen, hänen reaktionsa · tuuban valot · lumi tien yli ja tähdet triangelilla (lempikohta) · huuto · auringon tulo · bussi harjulla · talon piirtäminen huuruun · lumi putoaa kuusista, valot sammuvat, tähdet · kesän ruoho · nousu ja kiinni oleva ovi osuvat musiikkiin · oven hakkaaminen, hengitys ja voima, joka hajottaa maailman · epäselvyys siitä, kumpi sulkee oven · lopun ikkunavalo.

## Yksi nopea tarkistus korjauksen jälkeen (ei kierroksia)
**Asennot ja kädet isona ennen renderöintiä:** `NOPEA=1 KUVA=1 ELOKUVA=koti ./elokuva/aja.sh mittaa.py <kansio> 900 kaikki`, sitten `python elokuva/kadet.py <kansio> ark.jpg 2`: joka otoksen vartalo ja molemmat kädet kohtauksen kameran suunnasta, ja lokissa TUKI-rivit: istuuko ja seisooko hän pinnalla.

`tarkistus.py <uusi> <edellinen>` kertoo yhden asian: **muuttuiko mikään kohtaus, jonka ei pitänyt muuttua.** Jos muuttui, muutos perutaan. Listan muut rivit ovat vihjeitä siitä, missä otoksessa sama vika voi olla; niitä ei jahdata tyhjäksi. `koko.py` merkitsee videon nimeen TARKISTAMATTA, jos tätä ei ole ajettu.

Mittarin koe 27.12.: karkeasta 2 löytyivät kaikki 13 otosta, joiden liikkeestä Niko huomautti. Rajat on viritetty samaan versioon. Hartioita, sormia, varjoja, puita ja tarinaa se ei näe.
