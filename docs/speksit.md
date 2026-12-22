# Speksit rakentajille: käsikirjoitus v24 "Uudenvuodenilta"

**Käsikirjoitus ajaa rakentamista** (Niko 22.12.2026). Tässä on jokaisesta kohtauksesta, mitä rakentajan pitää pystyä toteuttamaan, jotta käsikirjoitus onnistuu. Tapahtumat ja ankkurit ovat `docs/kasikirjoitus.md`:ssä; jos ne ja tämä ovat ristiriidassa, rakentaja pysähtyy ja kysyy tuottajalta.

## 0. Miten speksiä käytetään
1. Rakentaja lukee kohtauksensa käsikirjoituksesta, sitten speksin, ja vastaa ennen koodia lyhyesti: mitkä rivit hän osaa toteuttaa, mitkä eivät onnistu ja miksi.
2. **Tila-lista on sopimus:** paikan funktio ottaa jokaisen tilan parametrina 0..1, ja jokainen väliarvo näyttää oikealta. Koekuva on vain yksi hetki samasta funktiosta, joten liike voidaan tehdä myöhemmin rakentamatta mitään uudestaan.
3. Esineistä käytetään ensin vanhat hyväksytyt piirrokset (sarake "On jo"). Uusi piirretään vain, jos sellaista ei ole.
4. **Järkevyystarkastus jokaisesta kuvasta** ennen kuin se näytetään kenellekään. Kuvasta luetellaan jokainen esine ja vastataan:
   - Mikä tämä on, ja tunnistaako sen heti ilman selitystä?
   - Millä se seisoo tai on kiinni? Leijuuko, uppoaako, meneekö toisen esineen läpi?
   - Ovatko koko ja perspektiivi samat kuin viereisillä esineillä? Ovatko pysty- ja vaakasuorat oikein, onko katto kohtisuorassa seiniin?
   - Mitä on edessä ja mitä takana, ja peittääkö etummainen?
   - Mistä valo tulee, ja lankeavatko kaikki varjot siitä poispäin esineen muotoisina? **Ei soikioita jalkojen alla.**
   - Jatkuvatko jäljet loogisesti jostakin johonkin, esineitä kiertäen, eivät läpi?
   - Kädet: vain hahmon oma rigi. Kohtaus ei piirrä omia käsiä. Näkyykö ote esineestä, ja onko käsi luonnollinen?
   - Leikkautuuko mikään kuva-alueensa reunaan?
   - Näkeekö kuvasta heti, mitä tapahtuu ja miksi?
   - **Nikon ääni, kysy joka kuvasta:** Miksi tämä esine on juuri tässä? Tekisikö oikea ihminen näin? (Puhelinta ei jätetä lumeen, se on penkillä. Laiturilla istutaan penkillä, ei reunan ulkopuolella jalat jäällä. Talvella veneet ovat rannalla ylösalaisin, eivät jäässä.) Onko tämä mahdollista? Mitä juuri tätä ennen tapahtui, ja mitä seuraavaksi?
   - **Jatkuvuus edelliseen ja seuraavaan kuvaan:** sama vuorokaudenaika, sama valon suunta, sama asu ja lumi hänessä, sama kulkusuunta, samat esineet samassa tilassa (rikki mennyt pysyy rikki), väri vaihtuu vähitellen, ja leikkaukselle on syy.
   Yksikin "ei" tarkoittaa korjausta. **Kohtaus on valmis vasta, kun tuore kriitikko löytää nolla vikaa** (Niko 22.12.2026: "mikään asia ei saa mennä läpi"). Tarkastuksen tekee rakentaja, sitten tuore kriitikko, sitten tuottaja.

## 1. Matkan kartta (sama kaikille)
| Kohtaus | Kello | Missä | Matkaa jäljellä | Miltä määränpää näyttää |
|---|---|---|---|---|
| 1–2 | 15.00 | laituri, erämaajärvi | 22 km | valorivi horisontissa, 3 % kuvan leveydestä |
| 2–3 | 15.30–16.30 | harjutie järven yllä | 18 km | yhtä pieni |
| 4–5 | 16.30–17 | harjun lopussa, männyt | 17 km | kolme erottuvaa pistettä |
| 6–7 | 17–18.30 | korpi | 14 km | näkyy vain 4:24,9, puiden raosta |
| 8 | 18.30–19.30 | avosuo | 11 km | ei näy |
| 9 | 19.30–22 | vaara ja tuisku | 8 km | kylän valorivi alhaalla laaksossa |
| 10 | 22–23 | virran sula | 5 km | valorivi veden takana, 8 % leveydestä, heijastuu |
| 11 | 23–23.50 | järvenselkä | 5 → 0 km | valorivi kasvaa kylän taloriviksi, yhdellä talolla valosarja (7:40) |
| 12–17 | 23.50–00.10 | kylän raitti, juhlatalo | 0 | – |

**Suunta:** matka kulkee aina vasemmalta oikealle. Vasemmalle kääntyminen tarkoittaa luovuttamista (1:54,7), häpeää tai lähtöä pois rannasta (11:27,8).
**Järjestys perillä, aina sama (vasemmalta oikealle):** järvi – raitin vasen pää – pimeät talot – keltainen juhlatalo (portaat, ovi) – kadun pää – ranta.

**KYLÄN RAITTI, sama kaikille rakentajille (Niko 23.12.2026):** valmis puutalokatu `visual/kohtaukset/katu.js`, suoraan edestä ilman perspektiiviä. Puutalorivi kadun varrella: ovet, kolmen askelman portaat, ikkunat, lumiset katot, katulyhty, rinteessä kylän muita taloja.
- **Juhlatalo** on rivin ainoa keltainen talo: valaistut ikkunat, valosarja räystäällä, ovi ja portaat. Muut talot ovat pimeinä, ja yksikään niistä ei ole keltainen. Kutsun kuva puhelimessa on sama talo samalla piirroksella.
- **Ranta** on kadun päässä oikealla: nuotio, kuusi juhlijaa mustina siluetteina kasvot tuleen päin, penkki mukeineen, rakettiteline.
- **Hahmo** näkyy sivulta profiilissa; portailla hän seisoo kasvot oveen päin ja koskee oveen kädellään. Kamera pysyy kadulla, taloon ei katsota sisään.
- **Ei ole:** porttia, aitaa pylväineen, pihaa, takaovea, ilmakuvaa, kuistin pylväitä, sisätilaa, kynttilöitä ikkunoissa, lippua, postikorttia, postiluukkua, muita näkyviä ihmisiä kuin siluetit rannassa. Jos `katu.js` piirtää jotakin näistä, se jätetään tässä elokuvassa pois.
**Kullervon asu kuluu:** 1–3 siisti; 4–6 lunta takissa; 8 → oikea sukka ja lahje märät; 9 → lahje jäässä, kuura tukassa ja hartioilla; 12 (8:23,2) hän pudistaa lumen; 13–17 siisti mutta tukka märkä.

## 2. Yhteiset osat (rakennetaan ennen paikkoja; omistaja tuottaja)
| Osa | Mitä sen pitää pystyä | Tila |
|---|---|---|
| Moottori `pino.js` | tasot syvyydessä, heittovarjo esineen muodosta (`heitto`), peilaus jäähän ja veteen, terävyysalue | valmis |
| Vanhat piirrokset `palikka()` | mänty, kuusi, koivu, laituri, vene, kaislat, tähdet ikkunassa jne. `kortti.js`:stä | valmis; kuusi ja talot vielä viemättä |
| Kullervo `kullervo()` | kaikki asennot, lähikuva terävänä (`iso`), jää pinnan taakse (`leikkaa`), suun ja käsien paikat | valmis |
| Teot `teot.js` | juoksu, juoksu tikun kanssa, talutus, koputus, hakkaaminen, olkapää, vääntö, oven nosto, kämmen oveen, lamppu kämmenissä, vajoaminen, kämmen polviltaan | valmis; heikoin olkapään osuma |
| **Puhelin** (`keho.js`: `TOIMINNOT.puhelin`, `puhelinTaskuun`; asennon kentät `puhelin`, `puhValo`, `puhKierto`) | tumma levy lähikädessä, paikka ja kulma käden otekohdasta joka ruudussa; ruutu häneen päin, valo 0..1; laskee reidelle; liukuu takin alle taskuun. Kohtaus ei piirrä puhelinta itse. Penkillä puhelin on vaakataso laudalla, esinekuvassa maalattu suoraan ylhäältä (`paikat/laituri.js`) | valmis 22.12. ilta (K1) |
| **KYLÄN RAITTI** (`visual/kohtaukset/katu.js`) | valmis puutalokatu suoraan edestä; juhlatalo = rivin keltainen talo, valosarja räystäällä, ovi joka voi murtua auki; oviaukon takana vain lämmin valo; muut talot pimeinä; ei kynttilöitä, lippua, postiluukkua eikä aitoja. Kutsu = sama talo samalla piirroksella yöllä, ilotulitus yllä, ei tekstiä eikä kuvamerkkejä. Ei punaista ennen 11:12,8. Paikat eivät piirrä omaa taloa | katu, talot, portaat ja rinteen kylä valmiit; keltaisen talon valinta, valosarja, katulyhty, murtuva ovi ja ranta tehtävä; kutsu vaihdettava samaan taloon |
| **Asu** | parametrit `kuura` 0..1 (tukka, hartiat, reppu), `marka` 0..1 (oikea sukka ja lahje), `lamppu` 0..1 (otsalamppu päässä, valo), `tikku` takin taskussa | puuttuu |
| **Pyörä** | osat erikseen: runko, etuvanne ehjä/mutkalla/taittunut, ketju kireä/hyppää/poikki, polkimet erillään renkaista (talutettaessa polkimet eivät pyöri) | osin (`piirraVanne`) |
| **Raketti** | nousu, puhkeaminen, kipinöiden putoaminen, savu; koko pisteestä koko taivaaseen; värit kulta, punainen, vihreä, valkoinen; valo lumelle ja kasvoille raketin suunnasta | osin; valon suunta ja savu puuttuvat |
| **Tikku** | tähtisädetikku: ehjä, palaa (pituus lyhenee), hehkuva kärki, savu, musta; valo kasvoille ja lumelle; kipinävana | puuttuu |
| **Lumi ja tuuli** | yksittäiset hiutaleet, tuisku (suunta, tiheys), maata pitkin juokseva lumi, lumipöllähdys, oksalta putoava kasa | osin |
| **Jäljet** | askeljäljet ja pyöränura, jotka syntyvät hänen kuljetusta matkastaan ja kiertävät esineet | osin |
| **Juhlijat** | 6 mustaa siluettia nuotion äärellä kasvot tuleen päin, tulta vasten (Niko 22.12. yö). Rigin `siluetti`-piirto eri kokoisina ja eri asennoissa, ilman reppua, osalla pipo; ei kasvoja eikä yksityiskohtia. Varjo lankeaa jokaisesta siluetista itsestään poispäin tulesta; mikään muu ei heitä ihmisen varjoa | puuttuu |
| **Huuru** | tahti ja koko hengityksestä, laulu ja huuto | osin |

## 3. Kohtaukset

### K1 · Laiturin nokassa · paikka `laituri`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 0:00,0–0:16,1 | koko järvi: laituri, sen nokassa penkki, pyörä seisontatuellaan, saaret, harju, aurinko, valorivi; alkuteksti ja sen häipyminen; lumi liukuu jään yli oikealle | istuu penkillä jalat kannella, kasvot kohti valoja, `laulaa`-pohja suu kiinni, huuru | laaja 2,5 s paikallaan, sitten yksi 10 s liuku laituria pitkin kokokuvaan |
| B | 0:16,1–0:20,0 | puhelin penkin laudalla: pimeä → kutsun kuva syttyy; ruutu ei valaise lautoja | ei kuvassa | esinekuva suoraan ylhäältä: penkin kolme lautaa, laiturin kansi alempana, puhelin keskellä; ei käsiä |
| C | 0:20,0–0:26,2 | puhelimen valo kasvoilla: päällä → pois → päällä | istuu puhelin kädessä (`kortti` istuen) → reidelle (`kadetPolvilla`) → takaisin | kokokuva istuvasta sivulta, valorivi hänen katseensa suunnassa |
| D | 0:26,2–0:30,4 | pieni mies ja valtava järvi | nousee penkiltä 2 s, katsoo valoja sivusta (selkäasento ei toimi: kaulaliina puuttuu) | laaja |

**Tila:** `teksti` · `puhelin` pimeä/kutsu · `puhelinvalo` kasvoilla · `tuulilumi` · `valot` tuike · `aurinko` laskee hitaasti koko kohtauksen.
**On jo:** laituri, jää, harju, saaret, aurinko, pyörä, puhelimen kuva, teksti. **Puuttuu:** penkki, tuulilumi, liike.
**Hyväksytään, kun:** valorivin huomaa kolmessa sekunnissa, ja se on selvästi kaukana · on talvi ensi silmäyksellä · puhelimen talo tunnistetaan taloksi, johon on juhlakutsu · se on sama piirros kuin raitin keltainen talo.

### K2 · Lähtö · paikat `laituri` (sivulta) ja `harju`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 0:30,4–0:40,3 | laituri sivulta, ranta oikealla, harju takana | tarttuu pyörään, taluttaa, hidastaa, pysähtyy, kääntyy katsomaan taakse | sivulta mukana, pysähtyy hänen kanssaan; 0:37,5 leikkaus puolikuvaan |
| B | 0:40,3–0:40,6 | hän ja pyörä läheltä, valot edessä | henkeä, paino eteen (`talutus` + etukeno) | puolikuva |
| C | 0:40,6–0:47,4 | kaksi lankkua ehjinä → poikki askelen alla: kanteen aukeaa reikä jalan mukana (pari irtosälettä jää kannelle reiän viereen; ei lentäviä säleitä, ei lumen pöllähdystä), reikä pysyy ja on niin kapea, että kenkä jää sen etureunan taakse; ranta oikealla ja siellä ylösalaisin käännetty vene lumen alla | jalka reikään kengän varren verran (18 cm), takajalka tueksi, lantio 20 cm alas, ylävartalo horjahtaa eteen ohjaustangon päälle ja pyörä rullaa 31 cm eteen käsien varassa (kädet kahvoissa), pää alas ja katse jalkaan, työntää itsensä pystyyn, jalka ylös varpaat alaspäin ja matalana reiän yli (ei korkeaa polvea: näyttää polkemiselta), kantaisku reiän takana, vilkaisu reikään olan yli, taluttaa pyörän ripeästi rantaan | ylempää: koko hahmo, pyörä ja varjot; sitten sivulta mukana |
| D | 0:47,4–1:06,0 | harjutie: männyt monessa syvyydessä vilahtavat vauhdin mukaan, lumipöly takarenkaasta, notko ja nousu, järvi aukeaa; pieni kultainen raketti valojen yllä | pyöräily kiihtyy, `irti` 0 → 1, nauru | sivulta, vauhti sama kuin hänen; kauimpana 1:01,0 |
| E | 1:06,0–1:11,6 | raketin kipinä sammuu, valorivi yhtä pieni | kädet takaisin tankoon, hymy pienenee | sama, hidastuu |

**Tila:** `matka` (yksi nopeuskäyrä ajaa polkimet, renkaat, etualan, tukan, lumipölyn) · `lankku` 0..1 · `rusko → sininen` 0..0,45 · `notko` tien korkeus.
**On jo:** laituri sivulta, katkennut lankku, talutus, pyöräily. **Puuttuu:** harjutie, joka jatkuu loputtomiin ja kumpuilee; lumipöly; pieni raketti.
**Hyväksytään, kun:** sama harju tunnistetaan laiturikuvan harjuksi · vauhti kasvaa näkyvästi neljässä pysäytyskuvassa (0:48, 0:53, 0:58, 1:01) · hän on kuvan iloisin hahmo koko elokuvassa.

### K3 · Harjun laella · paikka `harju`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 1:11,6–1:23,1 | tie nousee kahdelle suurelle männylle, vauhti hiipuu, lunta varisee oksilta, tuuli vie lunta jäällä vasemmalle | polkee raskaammin, hartiat laskevat, katse olan yli vasemmalle | sivulta, hidastuu; puolikuva; liuku taakse |
| B | 1:23,1–1:27,1 | valopiste kirkastuu hetkeksi epäterävänä taustalla | lähikuva: pää oikealle, suu tiukka | lähikuva sivulta |
| C | 1:27,1–1:33,6 | pyörä pysähtyy mäntyjen väliin | kaksi raskasta polkaisua, jää satulaan toinen jalka maassa, kädet tangossa | laaja |
| D | 1:33,6–1:41,5 | pyörä nojaa mäntyyn; laituri pienenä viivana vasemmalla alhaalla, monta vaararivistöä ja valorivi oikealla | istuu kaatuneen männyn pölkyllä ja laulaa hiljaa, pää vasemmalle ja oikealle | puolikuva, liuku taakse |
| E | 1:41,5–1:49,3 | Otava syttyy mäntyjen väliin tähti kerrallaan (1–7) | laulaa taivaalle, sitten suu sulkeutuu, katse vasemmalle | puolikuva matalalta (kasvot ja Otava), sitten taakse laajaan, jossa hän on pieni |
| F | 1:49,3–1:54,7 | paikka ennallaan | neljä liikettä neljästä painosta: pää, kädet, seisomaan, käsi satulaan | puolikuva |
| G | 1:54,7–1:59,8 | uusi pyöränura lumessa vasemmalle | taluttaa pyörää vasemmalle pää painuksissa | laaja |

**Tila:** `sininen` 0,45..1 · `otava` 0..7 · `oksalumi` · `valot` kirkkaus · `ura` pituus.
**On jo:** männyt, Otava, talutus, laulu. **Puuttuu:** harjun laki, jossa on tilaa kahdelle männylle ja näkymä järvelle kumpaankin suuntaan.
**Hyväksytään, kun:** kuva E:n lopussa kertoo epäröinnin yksin: pieni mies kahden suunnan välissä · istuimen alla on jotakin (kaatuneen männyn pölkky) · valot ovat yhtä kaukana kuin laiturilta.

### K4 · Pyörä · paikka `harju`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 1:59,8–2:05,4 | männyn oksalta rysähtää lumi hänen ja pyörän päälle | pysähtyy kesken askeleen, kääntää päänsä kohti valoa, ei pyyhi lunta | kasvokuva sivulta, pyörän tanko kuvassa |
| B | 2:05,4–2:10,3 | valopiste hänen katseensa suunnassa | uhma → ihmetys | sama kuva, hidas liuku kasvoihin |
| C | 2:10,3–2:15,9 | pyörä käännettynä | taluttaa pyörää ripeästi oikealle | laaja, mukana |
| D | 2:15,9–2:18,9 | alamäki (kuva kallistuu 5–6 astetta), täysi vauhti, lumiryöppy | polkee rajusti, ylävartalo tangon yli | sivulta, läheltä |
| E | 2:18,9–2:23,9 | **ketju lähikuvassa:** löysä → kireä → tärisee → hyppää hampaan yli; saapas ja poljin | vain sääri ja saapas | lähikuva rattaasta |
| F | 2:23,9–2:28,7 | pyörä keinuu puolelta toiselle, jälki mutkittelee; ketju katkeaa; kaatuminen lumipöllähdyksen taakse | viisi raskasta polkaisua, kasvava kallistus, sitten peittyy | sivulta |
| G | 2:28,7–2:33,8 | lumi laskeutuu, takapyörä pyörii yksin ja hidastuu, etuvanne mutkalla | tulee esiin istumassa hangessa | laaja, hidas liuku lähemmäs |
| H | 2:33,8–2:37,2 | kaatunut pyörä, vanne haarukassa: mutkalla → pinnoja katkeaa → vääntyy pahemmin | `vaanto` 0..1 kahdesti, raivo → ihmetys | puolikuva: kädet, vanne ja kasvot |
| I | 2:37,2–2:45,5 | rikkinäinen pyörä; lopuksi se nojaa mäntyyn vääntynyt vanne haarukassa | polvillaan, kädet irti; sitten käsi satulalla, irtoaa | puolikuva, leikkaus, liuku taakse |

**Tila:** `vauhti` · `keinu` ± astetta · `ketju` 0 löysä..3 poikki · `takapyora` kulma · `vanne` 0..1 · `pollahdys` 0..1.
**On jo:** pyöräily, `vaanto`, `piirraVanne`. **Puuttuu:** ketju ja ratas läheltä (sama piirustustyyli kuin pyörässä), pyörä makaamassa hangessa, kaatumispöllähdys.
**Hyväksytään, kun:** katsoja ymmärtää, että hän rikkoo pyörän yrittäessään korjata sitä · rikkoutuminen ei ole koominen · I-kuvan suru näkyy pelkästä kädestä.

### K5 · Tähtisädetikku · paikka `harju` (harjun juuri ja metsänreuna)
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 2:45,5–2:53,0 | järvenselkä männyn takaa, kolme valopistettä, edessä metsä | nousee polvelta, pyyhkii lunta | hänen takaansa, sitten puolikuva |
| B | 2:53,0–2:55,1 | lumi putoaa hartioilta | suoristautuu täyteen mittaansa | matalalta, laaja (`alhaalta`) |
| C | 2:55,1–3:00,5 | tikku ehjänä, liekki sen kärjen alla värisee | tikku koukistetussa kädessä, liekin valo kasvoilla | puolikuva sivulta, liuku kasvoihin |
| D | 3:00,5–3:08,9 | tikku palaa ja lyhenee, kipinäpallo, kaksi ryöppyä, vana ja kipinät lumessa, kultainen valopiiri kulkee mukana | `juoksuTikku`, kaksi pitkää loikkaa, nauru | sivulta mukana |
| E | 3:08,9–3:10,6 | tikku sammuu: hehkuva kärki ja savu, valopiiri katoaa | jalat liukuvat pysähdyksiin, suu jää auki | pysähtyy hänen kanssaan |

**Tila:** `tikku` ehjä/palaa/hehku/musta ja pituus 1..0 · `kipinat` määrä · `ryoppy` · `sininen → yö` 0..0,5.
**On jo:** `juoksuTikku`, `tikunKarki`. **Puuttuu:** koko tikku valoineen, metsänreuna.
**Hyväksytään, kun:** tikku on ilmiselvästi tähtisädetikku · tikku on kuvan kirkkain lämmin valo (kaukaiset valot ja sytyttimen liekki ovat pieniä), ja se valaisee sekä kasvot että lumen · hän on hetken lapsi.

### K6 · Pimeä · paikat `harju`, `laituri`, `korpi`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 3:10,6–3:21,4 | hehku sammuu, savukiehkura irtoaa ja hajoaa tuuleen | seisoo tikku kädessä, käsi laskee | laaja vetäytyy, sitten puolikuva |
| B | 3:21,4–3:29,9 | pitkä ja lyhyt huuru; otsalamppu välähtää kahdesti ja kolmesti heikommin | huokaisee, tikku takin taskuun, räpyttää, pää vasemmalle | lähikuva ja puolikuva |
| C | 3:29,9–3:35,3 | **tyhjä maisema 1:** rikkinäinen pyörä männyn juurella, oksalta putoaa lumi satulalle, ketju heilahtaa | ei kuvassa | paikallaan |
| D | 3:35,3–3:39,3 | **tyhjä maisema 2:** kaksi mäntyä Otavan alla, pyöränurat kääntyvät niiden välissä | ei kuvassa | paikallaan |
| E | 3:39,3–3:48,1 | **tyhjä maisema 3:** laituri kuutamossa, lankku poikki, lumi putoaa jäälle, hiutaleita hänen istumapaikalleen | ei kuvassa | paikallaan |
| F | 3:48,1–3:51,4 | otsalamppu syttyy kämmenten välissä ja valaisee lumen hänen edessään | ottaa lampun otsaltaan käsiinsä, lämmittää ja puhaltaa siihen, vetää sen takaisin otsalleen | puolikuva |
| G | 3:51,4–3:53,4 | keila osuu metsän ensimmäisiin kuusiin | lamppu otsalla, astuu metsään | laaja, hänen perässään |

**Tila:** `savu` · `lamppu` 0..1 välkkyen · `keila` suunta · laiturin `yö`-valo kuulla.
**On jo:** laituri, männyt, Otava. **Puuttuu:** otsalamppu asussa, valokeila (vanha hyväksytty keila `kohtaukset/k09.js`), laiturin kuutamoversio.
**Hyväksytään, kun:** kolme tyhjää maisemaa kestää seinällä tauluina ja katsoja tunnistaa ne jo nähdyiksi paikoiksi.

### K7 · Kallohonka · paikka `korpi`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 3:53,4–4:06,2 | kuusirivistöt vähintään viidessä syvyydessä, keila kulkee rungoilla ja nousee ylös, latvat katoavat pimeään; oksalta putoaa lumikasa | varovainen kävely, vilkaisu taakse, katse ylös | laaja, hidas sivuliuku |
| B | 4:06,2–4:13,9 | jälki joka askeleesta; reppu hipaisee alaoksia: lumi putoaa aina askelen hänen takanaan, joka kerta lähempänä | kävely tahdissa, jähmettyy | puolikuva sivulta |
| C | 4:13,9–4:17,8 | **karhunkallo männyn oksalla keilassa**, yksi hiutale otsalle | nyrkit nousevat, silmät suurina | kallo ja hän samassa kuvassa, liuku kasvoihin |
| D | 4:17,8–4:24,9 | kallo läheltä: lumilakki, sammal, haljennut hammas; oksan kuura välähtää | nyrkit laskevat, syvä nyökkäys, kulkee ohi | sivulta, sitten mukana |
| E | 4:24,9–4:30,7 | valot pilkahtavat puiden raosta; takana tumma mänty, johon keila ei enää yllä, ja vain omat jäljet | katsoo oikealle, sitten olan yli, huokaisee | laajenee, puolikuva takaa |

**Tila:** `keila` suunta ja kohde · `askel` vaihe · `pudotus` etäisyys hänestä · `jaljet` pituus.
**On jo:** pimeä metsä ja keila (`k09.js`), kuuset. **Puuttuu:** karhunkallo (tunnistettava: pitkä kuono-osa, silmäkuopat, kulmahampaat), lumikasan putoaminen, keila `pino`-moottoriin.
**Hyväksytään, kun:** kallo tunnistetaan heti eläimen kalloksi eikä kiveksi · pimeässäkin Kullervo erottuu taustasta · metsä on syvä eikä seinä.

### K8 · Suo · paikka `suo`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 4:30,7–4:34,2 | pilvi väistyy kuun edestä, avosuo aukeaa, pitkospuut horisonttiin; ensimmäinen lankku, kuura pöllähtää | astuu metsästä, kokeilee jalalla | laaja, sitten jalat |
| B | 4:34,2–4:46,7 | pitkospuut vaakasuorina kuvassa, lankku notkuu painosta, kimallus askelen alla ja jono takana | kävely → loikat, kädet levällään | sivuliuku kiihtyy |
| C | 4:46,7–4:52,1 | iso kuu hänen takanaan; alastulossa koko lankun kuura leijuu | korkein loikka, silmät kiinni, nauru; lähikuva | matalalta, sitten lähikuva sivulta |
| D | 4:52,1–4:57,5 | kuurapyörre perässä; pilvi peittää kuun, kimallus sammuu | juoksu, hymy hyytyy, katse ylös | nopein liuku, hidastuu |
| E | 4:57,5–5:01,8 | halkeillut harmaa lankku lampun keilassa, taipuu enemmän joka askeleella | iskee jalkaa kovempaa, uhma | matala sivukuva, koko hahmo |
| F | 5:01,8–5:03,1 | lankku poikki, musta vesi, rengas ja roiske | oikea jalka polveen asti vedessä, toinen polvi lankulla | pysähtyy kerralla |

**Tila:** `kuu` 0..1 pilven takana · `kimallus` määrä · `lankku[i]` notko 0..1 ja poikki · `vesirengas`.
**On jo:** pitkospuut, lankun katkeaminen ja vesi (`kohtaukset/k10.js`, hyväksytty), loikka. **Puuttuu:** talvinen suo: kuura mättäillä, kelot, kuu.
**Hyväksytään, kun:** suo on suo eikä järvi (mättäät, kelot, tummat vesisilmät) · loikka kuuta vasten on elokuvan kauneimpia siluetteja, mutta kasvot näkyvät · sama katkeava lankku kuin laiturilla.

### K9 · Tuisku · paikka `vaara`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 5:03,1–5:13,8 | märkä jalka, tumma märkä jälki, ylämäki, märkä lahje jäätyy | nousee, raskas kävely, nyrkit rinnalla | matala sivukuva koko hahmo, laaja, sivukuva koko hahmo |
| B | 5:13,8–5:29,3 | jalka uppoaa hankeen, jälkijono kiemurtaa alas suolle, maata pitkin juokseva lumi | uppoaa, nykäisee irti, kumara kävely, huuru | sivulta, laajaan, lähikuva |
| C | 5:29,3–5:40,3 | **laki aukeaa: laakso, järvenselkä ja kylän valorivi alhaalla**; kaksi puuskaa peittää ja paljastaa | pysähtyy, katse nousee, käsi silmille | laaja, sitten lähemmäs |
| D | 5:40,3–5:56,5 | tuisku alkaa rinnettä ylös, kiteitä lampun keilassa, jäljet täyttyvät | puskee tuuleen, lähikuva sirrissä | matalalta, lähikuva sivulta, puolikuva |
| E | 5:56,5–6:07,4 | kaksi kaatumista: puuska, lumi peittää törmäyksen, lunta kertyy | kaatuu, ponnistaa, kaatuu syvemmälle, nostaa pään, nousee | puolikuva, lähemmäs |
| F | 6:07,4–6:14,8 | lumi joka suunnasta, maan ja taivaan raja katoaa, **valkoinen nielaisee kaiken ja jää** | kolme askelta, käsi eteen koukussa, putoaa | tiukka puolikuva |
| G | 6:14,8–6:28,1 | lumi peittää hänet vaihe vaiheelta: sääret, ranteet, selkä | `kumpuun` 0..1 neljässä vaiheessa | hidas liuku kohti, lähikuva |

**Tila:** `tuisku` 0..1 (tiheys, nopeus, näkyvyys) · `suunta` · `valkoinen` 0..1 · `kertyma` 0..1 hänen päällään · `marka`/`jaa` lahje · `valot` näkyvyys.
**On jo:** tunturi ja tuisku (`k17.js`, `tunturi.js`, hyväksytty), raskas askel, `kumpuun`. **Puuttuu:** laaksonäkymä, `valkoinen`, lumen kertyminen hahmon päälle.
**Hyväksytään, kun:** C on elokuvan ainoa kuva, josta näkee koko jäljellä olevan matkan · tuisku voimistuu näkyvästi kolmessa pysäytyskuvassa (5:41, 5:57, 6:12) · Kullervo erottuu tuiskusta aina, viimeksi sinisenä muotona.

### K10 · Sula · paikka `sula`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 6:28,1–6:33,1 | tuisku lakkaa kerralla: verho putoaa, tähdet, kuu, musta vesi ja joutsenet; pinta värisee ja tyyntyy peiliksi | kumarassa lumessa, pää nousee | laaja, liuku alkaa |
| B | 6:33,1–6:38,2 | yksittäiset hiutaleet veteen, jokaisesta rengas | suoristuu kantapäilleen, katse seuraa | puolikuva: hän ja vesi |
| C | 6:38,2–6:45,8 | **yksi ehjä kuusisakarainen hiutale kämmenellä** | `kantapaillaKammen`, pidättää hengitystä | läheltä: kämmen terävänä, kasvot pehmeinä |
| D | 6:45,8–6:55,2 | joutsen nostaa kaulansa, parvi liukuu kohti, vanat, yksi leveä tumma väre | liikkumatta, sormet koukistuvat hiutaletta koskematta, käsi laskee hiutaleineen | matala kuva veden tasalta |
| E | 6:55,2–7:07,1 | joutsenet rannassa päät siiven alla; kuura kasvaa hihalla ja tukassa; kuva liikkumaton | pää painuu, silmät sulkeutuvat | puolikuva, liuku lähes pysähtyy |
| F | 7:07,1–7:12,2 | kultainen raketti valorivin yllä ja sen heijastus vedessä joutsenten välissä | silmät auki, nousee polvilleen, kuura varisee | laaja, kasvot, sivulle |
| G | 7:12,2–7:17,8 | ohut jää lumen ja avoveden välissä notkuu: painuu, ohut vesikalvo nousee ja valuu takaisin, ei säröä | kokeilee jäätä jalallaan, kädet levälleen, askel taakse | sivulta matalalta: saapas, jää, vesi |

**Tila:** `verho` (tuiskun jäännös) · `peili` tyyneys · `renkaat` · `joutsen[i]` paikka, kaula (siiven alla / pystyssä), vana · `kuura` · `raketti` · `jaanotko`.
**On jo:** rakentajan keskeneräinen `sula.js`: vesi, joutsenet, kuu, tähdet ja valorivi ovat hyvällä tasolla. **Puuttuu:** joutsenen kaulan asennot tilana, renkaat, jään notko.
**Hyväksytään, kun:** tämä on elokuvan hiljaisin ja kaunein paikka · joutsenet ovat oikean muotoisia laulujoutsenia ja oikean kokoisia häneen verrattuna · hiutale näkyy hiutaleena eikä kimalteena.

### K11 · Jään yli · paikat `selka`, `talo`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 7:17,8–7:40,0 | kuutamoinen jäinen selkä, sula jää taakse, valorivi kasvaa, kuu juoksee mukana jäässä, askelista lähtee jäähän ohuita halkeamia (ei renkaita: jää ei väreile) | `juoksu` kiihtyy, ilo | sivulta kuten pyöräilyssä, lähikuva, laaja |
| B | 7:40,0–7:44,3 | valorivi on talorivi: kylä rannassa, yhden talon räystäällä valosarja | hidastaa juuri ennen tätä; ei kuvassa | hänen silmiensä korkeudelta, kylä suoraan edestä |
| C | 7:44,3–7:47,5 | talorivi lähenee; kultainen vana nousee kylän oikeasta päästä nuotion kajon kohdalta | täysi juoksu, pää ylös | sivulta |
| D | 7:47,5–8:02,0 | kylä jäältä suoraan edestä: talorivi, rinteen talot, yhdellä talolla valosarja, oikeassa päässä rannassa nuotion kajo ja kipinöitä; ihmisiä ei vielä erota; vasemmalta tuleva jälkijono halkeamineen; kultainen valo syttyy ja hiipuu | pieni juokseva hahmo jäällä etualalla vasemmalla | laaja, hidas liuku kohti kylää |
| E | 8:02,0–8:08,3 | valo hiipuu, valosarja ja ikkunat jäävät | hidastaa kävelyyn, huuru puuskuttaa, nousee jäältä raitin vasempaan päähän | sivulta |

**Tila:** `matka` · `kylakoko` 0..1 (valorivi → talorivi) · `rakettivalo` 0..1 · `halkeamat` pituus · `kajo` rannassa.
**On jo:** juoksu, kuu, katu ja talot (`katu.js`). **Puuttuu:** raitti jäältä nähtynä pienenä, rannan kajo, halkeamat.
**Hyväksytään, kun:** D:ssä katsoja lukee viidessä sekunnissa kylän, yhden valaistun talon ja kajon rannassa · valosarjasta tunnistaa talon, jonka hän näkee 8:08 · jäässä ei ole yhtään rengasta.

### K12 · Raitti · paikka `talo` (raitti)
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 8:08,3–8:13,4 | raitti: pimeät talot, katulyhty, edempänä oikealla keltainen talo ikkunat valaistuina | tulee raitin vasempaan päähän, huuru | raitilta suoraan edestä, laaja |
| B | 8:13,4–8:23,2 | pimeät talot vaihtuvat hänen takanaan; puhelimen valo kasvoilla | kävelee oikealle, laulaa, nostaa puhelimen, laskee taskuun | sivulta mukana, sitten lähikuva kasvoista |
| C | 8:23,2–8:30,8 | keltaisen talon edessä lumi putoaa hartioilta ja kimaltaa ikkunoiden valossa | pysähtyy, pyyhkii lumen harteilta ja rinnasta, suoristaa huivin, pieni hymy, joka sammuu | puolikuva |
| D | 8:30,8–8:43,6 | portaat ja valaistu ikkuna; ikkunan valo lumella | kävelee portaille, pysähtyy, epäröi, katsoo ikkunaa | raitilta suoraan edestä mukana, sitten puolikuva |
| E | 8:43,6–8:54,2 | monien saappaiden jäljet talon portailta oikealle kadun päähän; portaat ilman kattoa ja pylväitä | ei katso jälkiä, nousee kolme askelmaa ja pysähtyy oven eteen | jäljistä portaille, sitten kasvoihin |

**Tila:** `kuura` 1 → 0 · `lyhty` · `polku` · `puhelin` · `porras` 0..3 (askel kerrallaan, jalat askelmilla).
**On jo:** katu, talot ja portaat (`katu.js`), laulu. **Puuttuu:** keltainen talo valosarjoineen, katulyhty, porraskävely.
**Hyväksytään, kun:** talo on sama kuin puhelimessa · monien jälkien huomaa, mutta hän ei katso niitä · portailla jalat ovat askelmilla.

### K13 · Koputus · paikka `talo`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 8:54,2–9:09,2 | portaat ja suljettu ovi, valaistu ikkuna vieressä, jääpuikot helähtävät joka koputuksesta | `koputus` voima 0..0,3, askel taakse, käsi kohti kahvaa ja pois, kallistaa päätään | läheltä portailta: laaja, puolikuva, kahva, kasvot ja räystäs |
| B | 9:09,2–9:22,4 | koko keltainen talo kuten kutsussa, ikkunat valaistut; mitään ei tapahdu, ovi pysyy kiinni | pienenä portailla profiilissa, koputtaa | raitilta suoraan edestä, hidas liuku kohti ovea |
| C | 9:22,4–9:27,8 | ranta kadun päässä: nuotio ja sen äärellä kuusi juhlijaa mustina siluetteina kasvot tuleen päin (varjot heistä nuotiosta poispäin), rakettiteline, penkki mukeineen; kukaan ei käänny | ei kuvassa | laaja |
| D | 9:27,8–9:35,3 | oven ruudun valo kirkastuu, ovi pysyy kiinni, lumikasa putoaa portaalle | koputtaa kovempaa; hymy valmiina → jähmettyy → orpo; kolme hidasta koputusta, käsi jää ovelle; pää vasemmalle | puolikuva, lähikuva kasvoista |
| E | 9:35,3–9:44,2 | ovi kumahtaa; huuru ovilaudassa | kolme ripeää, korva ja kämmen ovea vasten, kolme hiljaista, viimeiset kolme koputusta, nyrkki puristuu ja jää ovelle | puolikuva, lähikuva, nyrkki |

**Tila:** `ovi` ehjä, tärinä 0..1 · `puikot` · `ruutuvalo` · `rantaVarjot[i]`.
**On jo:** `koputus`, talo ja portaat. **Puuttuu:** ovi, johon käsi oikeasti osuu; rannan kuva. **Koko elokuvan tärkein rakennus.**
**Hyväksytään, kun:** käsi osuu oveen jokaisella koputuksella · hän ei näy oven eikä seinän läpi · kuvasta C katsoja sanoo "ne ovat tuolla eivätkä kuule" · koputukset eroavat toisistaan voimalla, kädellä ja odotuksella.

### K14 · Ovi · paikka `talo`
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 9:44,2–9:49,2 | ovi tärisee, räystäältä vyöryy lumi, valosarja huojuu, karmin maali halkeaa | `hakkaa`, huuto, huuru | läheltä portailta, sitten lähikuva kasvoista ja nyrkeistä |
| B | 9:49,2–9:58,2 | ovi tärisee olkapään iskuista, raoista tupruaa lunta; karmi halkeaa, ovi raottuu yläreunasta, valo hänen kasvoilleen | `olkapaa`, valo osuu kasvoihin | läheltä portailta, liuku kohti rakoa |
| C | 9:58,2–10:04,7 | ovi vinossa, rako auki | peräytyy portaiden reunalle, henkeä, syöksyy, `olkapaa` | paikallaan |
| D | 10:04,7–10:14,8 | **ovi murtuu auki sisäänpäin ja jää roikkumaan saranaansa**; lämmin valo oviaukosta hänen päälleen, portaille ja kadun lumelle; tuuli työntää lunta sisään | seisoo kynnyksen edessä profiilissa, ei astu sisään, nyrkit koholla, kädet laskevat | raitilta suoraan edestä: leikkaus täsmälleen osumassa, sitten liuku kohti häntä |
| E | 10:14,8–10:17,5 | tuuli lakkaa, lumi laskeutuu valoon | laskeutuu askelman alemmas, jähmettyy, yksi huuru | pysähtyy |

**Tila:** `ovi`: `tarina`, `taivutus`, `rako` 0..1, `kulma` 0..90° sisäänpäin, `vinous` (saranan varassa) · `sale` · `oviaukonvalo` 0..1 · `lumi` oviaukossa 0..1.
**On jo:** `hakkaa`, `olkapaa`, `nyrkit`. **Puuttuu:** ovi tiloineen, säleet, oviaukon valo portaille ja kadulle.
**Hyväksytään, kun:** ovi näyttää raskaalta · osuma ja murtuminen tapahtuvat samassa ruudussa · oviaukosta näkyy vain valoa, ei huonetta · kukaan ei naura.

### K15 · Viimeinen minuutti · paikka `talo` (portaat)
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 10:17,5–10:28,1 | murtunut ovi heilahtaa saranallaan jokaisella näppäyksellä, lumi laskeutuu valoon | seisoo oviaukon edessä, sitten kääntyy selin oveen | raitilta suoraan edestä, sitten puolikuva läheltä portailta |
| B | 10:28,1–10:36,3 | ovi heilahtaa harvemmin, valo hänen selkänsä takana | istuu portaille, katsoo rystysiään, avaa ja sulkee nyrkin | puolikuva: kädet ja kasvot |
| C | 10:36,3–10:46,3 | oma palanut tähtisädetikku kädessä | ottaa tikun takin taskusta, pitää sitä kädessään ja katsoo sitä | puolikuva |
| D | 10:46,3–11:00,6 | valaistu tyhjä oviaukko hänen takanaan | katsoo olan yli, kääntää pään takaisin, leuka painuu, hartiat putoavat | läheltä portailta, lähikuva kasvoista |
| E | 11:00,6–11:12,8 | heilahdukset loppuvat; kadun päässä kattojen takaa nousee nuotion kipinöitä; ovi pysähtyy | ei liiku, ei katso kipinöitä; 11:12,5 nostaa päänsä | liuku hidastuu, sitten koko talo raitilta suoraan edestä |

**Tila:** `ovi.heilahdus` (jokainen näppäys = yksi heilahdus, väli ja laajuus harvenevat) · `oviaukonvalo` · `tikku` palanut · `kipinat` kattojen takana · `lumi`.
**On jo:** istuminen. **Puuttuu:** saranalla heiluva ovi, palanut tikku kädessä, kipinät kattojen takaa.
**Hyväksytään, kun:** ovi näyttää roikkuvan saranansa varassa · tikku tunnistetaan palaneeksi tähtisädetikuksi · katsoja näkee kipinät ja huomaa, että hän ei näe niitä.

### K16 · Keskiyö · paikka `talo` (raitti ja ranta)
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 11:12,8–11:19,2 | ensimmäinen raketti kattojen yli, punainen valo raitille; sitten matala, korkein, pieni | istuu portaalla, pää nousee, nousee seisomaan | raitilta suoraan edestä, nousee hänen mukanaan |
| B | 11:19,2–11:27,8 | 16B ranta: nuotio, juhlijoiden mustat siluetit, raketit lähtevät telineestä; 16B2 hän kadun päässä, valo vaihtuu kasvoilla | kävelee raittia oikealle kadun päähän, ymmärrys, silmät kiinni | ranta laajana, lähikuva hänestä kadun päässä, lähikuva kasvoista |
| C | 11:27,8–11:35,3 | raketteja kattojen yllä, lumi välkkyy punaisena | hoipertelee takaisin raittia vasemmalle, `paaKasiin` seisten | raitilta suoraan edestä, mukana vasemmalle |
| D | 11:35,3–11:49,4 | suurimmat raketit koko taivaalla; kolme syvää jälkeä; hänen varjonsa venyy vasemmalle raketeista poispäin | pysähtyy keskelle katua, `huuto` nyrkit puristettuina, kolme raskasta askelta, pää alas | lähikuva, laaja, jalat |
| E | 11:49,4–12:05,0 | **vihreä raketti**, kipinät putoavat; viimeinen valkoinen; valo sammuu, savu ajautuu; avoimesta oviaukosta valo kadun lumelle | pysähtyy katulyhdyn alle, katsoo kattojen yli rannan suuntaan, sitten oven valoa | lähikuva, laaja, raitilta suoraan edestä |

**Tila:** `raketit[]` (aika ankkurista, korkeus, koko, väri) · `varivalo` punainen/vihreä/valkoinen ja sen suunta · `savu` · `jaljet` · `oviaukonvalo`.
**On jo:** raketti, huuto, `katu.js`:n punainen ja vihreä valaistus. **Puuttuu:** varjot ja valo, jotka seuraavat jokaista rakettia; ranta; katulyhty.
**Hyväksytään, kun:** B:stä näkee, että hän ymmärtää muiden olleen koko ajan rannassa · punaista ei ole missään ennen 11:12,8 · huuto on elokuvan voimakkain kuva eikä naurata.

### K17 · Kynnys · paikka `talo` (portaat, raitti)
| Kuva | Aika | Rakentajan pitää pystyä näyttämään | Kullervo | Kamera |
|---|---|---|---|---|
| A | 12:05,0–12:15,6 | roikkuva ovi liikkuu hänen kämmenensä mukana, lumi valahtaa siltä | leikkaus: jo portaiden juurella, nousee portaat, työntää ovea kämmenellä | raitilta suoraan edestä, puolikuva |
| B | 12:15,6–12:25,8 | ovi työntyy karmiinsa ja jää vinoon; raosta valojuova portaille | työntää oven, pitää kämmentä ovella | läheltä portailta, puolikuva: käsi ja kasvot |
| C | 12:25,8–12:34,0 | kämmen ovessa, irtoaa, ovi pysyy | `kammenOveen`, istuu ylimmälle portaalle selkä ovea vasten | puolikuva |
| D | 12:34,0–12:54,2 | kamera vetäytyy: keltainen talo → katulyhty → koko talorivi, rinteen kylä ja hänen jälkensä raitilla; harvoja hiutaleita; Otava, savun rippeet | laulaa, suu sulkeutuu, istuu, ei hymyile | yksi pitkä liuku taakse, pysähtyy |

**Tila:** `ovi.kulma` auki → 0 · `ovi.vinous` · `valojuova` 0..1 · `savu` hälvenee.
**On jo:** `oviNosto`, `kammenOveen`, laulu, katu ja rinteen kylä. **Puuttuu:** ovi, joka seuraa hänen kämmentään; hänen jälkensä koko raitin mitalta.
**Hyväksytään, kun:** käsi ei irtoa ovesta työnnön aikana · loppukuvassa näkee raitin, talorivin, rinteen kylän ja hänen jälkensä · hän ei hymyile · mitään ei ratkea.

## 4. Jatkuvuus: siirtymät kohtauksesta toiseen
| Raja | Edellisen viimeinen kuva | Seuraavan ensimmäinen kuva | Mikä jatkuu | Väri ja valo |
|---|---|---|---|---|
| 1→2 0:30,4 | hän seisoo ja katsoo valoja | tarttuu pyörään samalla laiturilla | paikka, asu, suunta oikealle | sama rusko, aurinko vähän matalammalla |
| 2 C→D 0:47,4 | taluttaa pyörän ripeästi rannalle ja nousee satulaan | polkee jo harjutiellä | liikkeen suunta ja vauhti; sama harju, joka näkyi laiturilta | rusko 0,1 → 0,45 kohti sinistä 1:11 mennessä |
| 2→3 1:11,6 | vauhti hidastuu | sama kuva jatkuu | ei leikkausta | 0,45 → 1 sininen 1:41 mennessä |
| 3→4 1:59,8 | taluttaa vasemmalle | sama kuva: tempaisee pyörän ympäri | ei leikkausta | sininen hetki |
| 4→5 2:45,5 | käsi irtoaa satulasta | sama mänty, hän sen edessä | pyörä on rikki ja nojaa samaan mäntyyn samassa asennossa | sininen → yö 0,3 |
| 5→6 3:10,6 | tikku sammuu | sama paikka ilman valoa | sammunut tikku kädessä | yö 0,5; ainoa lämmin valo katoaa |
| 6→7 3:53,4 | astuu metsään keila edellä | sama keila metsässä | lamppu, suunta | yö; ainoa valo keila |
| 7→8 4:30,7 | katsoo taakse metsän reunassa | astuu metsästä suolle | lamppu, omat jäljet | kuu tulee esiin: yö → kuu |
| 8→9 5:03,1 | jalka vedessä | vetää jalan vedestä | märkä jalka, katkennut lankku | pilvi peitti kuun jo 4:56; kuu → pilvinen |
| 9→10 6:28,1 | lumen peittämä kumpu, valkoinen | sama kumara hahmo, tuisku lakkaa | asento ja lumi hänen päällään | valkoinen → kuutamo kerralla (lautanen) |
| 10→11 7:17,8 | perääntyy sulan reunalta | juoksee sulasta poispäin jäällä | kuu, sula takana, kuura takissa | sama kuutamo |
| 11→12 8:08,3 | hidastaa kävelyyn, nousee jäältä | raitti suoraan edestä, hän sen vasemmassa päässä | huuru, puuskutus, sama valosarja | kuu + ikkunoiden ja lyhdyn lämmin valo |
| 12→13 8:54,2 | nousee portaat | seisoo ovella | portaat, valosarja | sama |
| 13→14 9:44,2 | nyrkki ovea vasten | hakkaa samaa ovea | ei leikkausta kulmasta | sama |
| 14→15 10:17,5 | hän askelman alempana, ovi saranansa varassa | sama kuva, ovi heilahtaa | oviaukon valo, lumi, hänen paikkansa | lämmin oviaukon valo, sininen yö |
| 15→16 11:12,8 | hän portaalla nostaa päänsä, ovi paikallaan | punainen valo raitilla | istuu samalla portaalla, tikku kädessä | sininen → punainen kerralla |
| 16→17 12:05,0 | katsoo oviaukon valoa lyhdyn alta | on jo portaiden juurella ja nousee | ovi roikkuu yhä saranassaan, hänen jälkensä raitilla | savu, kuu palaa |
| loppu 12:54 | raitti, talorivi, rinteen kylä, jäljet | – | hän istuu selkä ovea vasten | kuu, lyhty, valojuova oven raosta |

## 5. Rakentajat ja järjestys
| Vaihe | Rakentaja | Paikka ja kohtaukset | Tarvitsee ensin |
|---|---|---|---|
| 1 | tuottaja | yhteiset osat (luku 2) ja `laituri` (K1, K2 alku, K6 E) | – |
| 2 | A | `harju` (K2–K6) | pyörän osat, tikku, laituri malliksi |
| 2 | B | `talo` = kylän raitti `katu.js`:n pohjalta, ovi ja ranta (K12–K17) | raketti, Kullervon asu |
| 3 | C | `sula` (K10) ja `selka` (K11) | raitti ja keltainen talo (sama kuin puhelimessa) |
| 3 | D | `korpi` (K6 G, K7) ja `suo` (K8) | otsalamppu ja keila |
| 4 | E | `vaara` (K9) | tuisku |
| 5 | kriitikko | järkevyystarkastus ja vertailu speksiin jokaisesta kuvasta | valmiit koekuvat |
