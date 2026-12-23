# VISIO: Kullervo 2027, I osa

Tämä kertoo, miten elokuva tehdään nyt. Nikon toiveet ovat sivulla `docs/NIKO.md` ja voittavat. Käsikirjoitus kirjoitettiin uudestaan 23.12.2026 illalla mitatun musiikin päälle (`analysis/draama.py` → `annotations/draama_kullervo1.json`), kun Niko sanoi: "sä suunnittelet sen kokonaisen elokuvan ja ne tavat, miten se elokuva syntyy."

## Yksi lause
Kullervo pyöräilee yhden talven yön läpi ja etsii paikkaa, johon hän kuuluisi. Viisi kertaa hän yrittää kaikin voimin, joka kerta hänen voimansa rikkoo sen, mitä hän halusi, ja jäljelle jää hiljaisuus.

## Musiikin runko: viisi aaltoa
Mittaus näyttää viisi aaltoa. Jokainen on edellistä kovempi, ja jokainen putoaa hiljaisuuteen. **Aalto = hän yrittää. Hiljaisuus = mitä jäi jäljelle.**

| Aalto | Huippu | Hiljaisuus | Paikka | Mitä hän yrittää | Mitä jää |
|---|---|---|---|---|---|
| 1 | `teema_huippu` 1:01 (−8 dB) | `pysahdys_1` 1:29 | järvi, iltarusko | lähteä | järvi täynnä railoja, joita hän ei huomaa |
| 2 | `isku_h` 2:00, `huippu_tutti` 2:54 (−4) | `fermaatti` 3:09 | lumimetsä | päästä lähelle | metsä ilman lunta, jäljet kahteen suuntaan |
| 3 | `ketju_1` 6:15 (−2) | `pizzicatot_yksin` 6:38 | tuisku, yö | voittaa myrsky | valo, jossa hän ei uskalla liikkua |
| 4 | `pauhu` 10:05 (−1) | `katko` 10:15 | sama järvi, revontulet | korjata sen, minkä rikkoi | järvi pahemmin rikki kuin ennen |
| 5 | `kooda` 11:13 (0) | `suuri_tauko` 12:00 | musta jää | ei enää mitään: viha | hän yksin lautalla |

## Kuka hän on
Kullervo nyt, noin 25-vuotias. Herkkä, mutta liian vahva tähän maailmaan. Äkkipikainen: isku tulee ennen ajatusta, ja sitten hän katsoo käsiään. Keltaiset hiukset ja siniset sukat ovat runoista (31–36). Lapsuutta ei näytetä: se on teoksen toinen osa. Hän on ainoa ihminen. Porot ovat mukana, koska Niko pyysi ne.

## Vuosi 2027
Kolme asiaa, eikä mitään niistä selitetä:
- **Kartta** (alla).
- **Tuulivoimalat.** Rivi punaisia valoja horisontissa, jotka vilkkuvat yhtä aikaa: yksi sävel, joka ei lopu (`hakkaus`). Ne pysyvät aina kaukana.
- **Talvi, joka ei pidä.** Jää, jonka pitäisi kantaa, ei kanna.

## Kartan sääntö (korkeuskäyrät)
Korkeuskäyrät ovat koneen kuva maailmasta: se tuntee jokaisen mäen, ja hän on siinä yksi valopiste, jonka perään piirtyy reitti. **Kartta näkyy vain saumoissa,** joissa musiikkikin siirtyy paikasta toiseen. Kohtauksen aikana maailma on aina oikea, eikä siinä ole yhtään käyrää. Saumoja on viisi:

| Sauma | Mitä kartta tekee |
|---|---|
| `alku` 0:00 | Koli piirtyy mustaan. Klarinetti tekee siitä oikean. |
| `huippu_laskee` → `silta` 1:06–1:29 | Oikea maailma vetäytyy häneen (alku takaperin). Kolin käyrät muuttuvat Lapin tuntureiksi, ja reitti juoksee sillan kahdeksasosissa. Pysähdys: metsä. |
| `muisto_huilu` → `K_kaanon` 3:30–3:53 | Kolme muistoa: metsä, valo, järvi. Kartta piirtää kunkin kerran, ja se häipyy. Torvisoinnulla vain reitti jää. |
| `vaara_alku` 7:07–7:18 | Teema alkaa väärältä säveleltä, ja kartta alkaa piirtää väärää paikkaa. Se keinuu kahden maiseman välissä, kunnes kertaus lyö siitä järven. |
| `sointu_1` → `viimeinen` 12:05 | Joka soinnulla osa maailmasta palaa kartaksi, kauimmaisesta alkaen. Viimeisenä sammuu hänen pisteensä. |

## Musiikin kieli: mitä mikäkin ääni on kuvassa
Sama ääni on koko elokuvan ajan sama asia. Jos kuvassa tapahtuu jotain, mitä musiikissa ei ole, se poistetaan.

| Musiikissa | Kuvassa |
|---|---|
| Pääteema, jouset | Pyörä ja vauhti. Kampi pyörii puolinuoteissa. |
| Käyrätorvi | Kultainen matala valo, joka osuu johonkin. |
| Puupuhaltimet | Hengitys ja kasvot. Huilu: yksittäiset hiutaleet. |
| Näppäys | Askel, tai yksi kide, joka syttyy. |
| Koko orkesterin isku | Jokin hajoaa hänen voimastaan: lumi putoaa puista, jää halkeaa. |
| Tremolo | Lumi väreilee ilmassa. |
| Triangeli | Jääkiteet kimaltavat. |
| Lautanen | Koko maailman valo vaihtuu kerralla. |
| Pasuunat | Maisema avautuu. |
| Juoksu ylös | Tuulenpuuska, joka nostaa lumen ylös. |
| Huokaus | Hengityksen huuru. |
| Urkupiste | Horisontti ja kamera pysyvät paikallaan. |
| Tauko | Lumi seisoo ilmassa. Aika pysähtyy. |

## Kuvan taso: pohja ja ele
Pohja on kaunis ja rauhallinen, eikä se liiku itsestään. Tehoste tulee vain musiikista.
- **Pohja:** valokuvattu taivas, jonka aurinko on kuvan valon suunnassa (`ilma.py`) · matala aurinko ja pitkät varjot · ohut usva, jossa valolla on tilaa · tykkylumi, joka on rosoista läheltäkin · filmikehitys (`filmi.py`: hehku, lämmin reunus, värit aaltoa kohti, hieno rae).
- **Ele:** valokiila syttyy torven sävelellä · kiteet välähtävät vain triangelilla, ja näppäyksellä syttyy yksi · koko valo vaihtuu lautasella · lumi lentää iskulla · muualla mikään ei kimalla.
- Kuvasuhde on 2:1.

## Käsikirjoitus
Joka rivillä: ankkuri → mitä musiikissa → mitä kuvassa. Iso muutos musiikissa on iso muutos kuvassa.

### Aalto 1: järvi (valmis, `alku.py`, 0:00–1:06)
Hiljaisuus ja nimi · Koli karttana · klarinetti tekee siitä oikean · mies laiturilla, torven painot halkovat jään · paisutuksella pyörä lähtee · jousten teema, joka polkaisulla railo · harjun laella koko järvi on täynnä hänen jälkiään, eikä hän katso taakseen.

### Sauma: pohjoiseen (1:06–1:29)
| Otos | Ankkuri | Musiikissa | Kuvassa |
|---|---|---|---|
| s01 | `huippu_laskee` 1:06,0 | ylä-äänet sammuvat pala kerrallaan | Hän rullaa harjulta alas. Oikea maailma vetäytyy kaukaa häntä kohti, ja sen alta paljastuu kartta. Patarummun kahdella jyrähdyksellä (`silta_patarumpu`) viimeinenkin sammuu. |
| s02 | `silta` 1:12,2 | juoksevat kahdeksasosat; laskeva linja; basso palaa; `silta_aksentti`; `silta_tyonto` | Valopiste kiitää kartalla ja vetää reittiä perässään. Koli painuu laskevan linjan mukana, Lapin tunturit nousevat basson portaissa, aksentilla kaikki käyrät välähtävät, työnnöllä syöksytään maahan. |

### Aalto 2: lumimetsä (1:29–3:30, `metsa.py`)
**Pointti:** hän haluaa päästä lähelle jotain elävää. Hän lähestyy varovasti, astuu malttamattomana askeleen liikaa, ja kaikki pakenee. Sitten hän raivoaa itselleen, lähtee perään ja tekee ilossaan saman virheen uudestaan. Herkkä, liian vahva, äkkipikainen: koko mies.
Tykkylumen peittämä kuusimetsä tunturin alla. Aurinko on juuri horisontissa. Tie päättyy metsän reunaan: pyörä jää sinne, ja hän kahlaa hankeen.

| Otos | Ankkuri | Musiikissa | Kuvassa |
|---|---|---|---|
| m01 | `pysahdys_1` 1:28,9 | kaikki pois, vain tremolo | Leikkaus täyteen hiljaisuuteen: valtavat lumiset kuuset sinisessä varjossa, hän pienenä pyörän kanssa. Ilmassa väreilee hieno lumi. |
| m02 | `torvi` 1:33,6 | torvi yksin, viisi ja kolme | Kultainen valo osuu syvällä metsässä poron selkään. Joka sävelellä valo siirtyy, ja uusi poro tulee esiin puiden välistä. Hänen kasvonsa: hän näkee ne. |
| m03 | `torvi_nousu` 1:41,5 | torvi kiipeää huipulleen | Hän jättää pyörän ja kävelee poroa kohti puiden välissä. Huippusävelellä poro nostaa päänsä ja katsoo häntä. |
| m04 | `torvi_painot` 1:49,3 | neljä painoa samalla sävelellä | Neljä painoa, neljä varovaista askelta. Käsi aukeaa. |
| m05 | `pysahdys_2` 1:54,7 | esittelyn hiljaisin kohta | Käsi ja turpa, metri välissä. Kahden hengityksen huuru. Mikään muu ei liiku. |
| m06 | `isku_h` 1:59,8 | osan toiseksi suurin isku tyhjästä | Hän astuu askeleen liikaa. **Koko metsä pudottaa lumensa yhdellä kertaa,** hänestä ulospäin. |
| m07 | `viulut_syoksy` 2:01,2 | triolit ylös, nopea pudotus | Porot ryntäävät lumipilven läpi kameran ohi. Pilvi nousee latvoihin ja putoaa. |
| m08 | `kaiku_torvesta` 2:05,4 | outo tyyneys, torven aihe korkealla | Pöly leijuu valossa. Puut ovat paljaat ja mustat. Hän seisoo valkoisena lumesta ja katsoo kättään. |
| m09 | `isku_2` 2:15,9 | vastaisku joka tahdin jälkipuoliskolla | Viha itseä kohtaan. Hän polkee hankea jokaisella vastaiskulla, ja jokainen isku jättää syvemmän jäljen ja nostaa lumen. Viidellä viimeisellä hän katoaa omaan lumipilveensä. |
| m10 | `valike` 2:27,2 | voima valuu pois, yksi näppäys tahdissa | Lumi laskeutuu. Kasvot: lunta ripsillä, hengitys tasaantuu. |
| m11 | `isku_3` 2:34,4 | rysäys, kaksi vastaiskua | Yksi oksa oli vielä pitänyt. Se antaa periksi, ja viimeinen lumi kaatuu hänen päälleen. |
| m12 | `fis_huokaukset` 2:37,2 | puoliaskelen huokaus, hento väreily | Porojen jäljet vievät ylämäkeen. Hän lähtee niiden perään, askel joka näppäyksellä. |
| m13 | `kasvu_h` 2:45,5 | matala väreily, kaikki kasvaa | Hän kiipeää metsänrajaa kohti. Valo kasvaa edessä basson mukana. |
| m14 | `huippu_tutti` 2:53,6 | orkesterin huippu, pasuunat | Metsä loppuu, ja maisema avautuu: tuhansia lumisia puita, Saana ja matala aurinko. |
| m15 | `H_sekstolit` 2:57,8 | jousten myrsky | Tuuli tarttuu joka latvaan. Koko metsä savuaa lunta. |
| m16 | `laukka` 3:00,5 | triangeli ja laukka, osan tihein kohta | Tokka laukkaa rinnettä alas, ja hän juoksee sen vieressä. Ilma on täynnä kimaltavia kiteitä. Hän nauraa. `laukka_puupuhaltimet` 3:04,6: innoissaan hän kiihdyttää liian lähelle, ja tokka jakautuu kahtia hänen ympäriltään. |
| m17 | `fermaatti` 3:08,9 | laukka katkeaa kesken, kaikki seis | Kiteet pysähtyvät ilmaan. Ylhäältä: jäljet eroavat hänestä kahteen suuntaan, ja hän seisoo haarassa yksin. |
| m18 | `lautanen_hiljaa` 3:10,6 | hiljainen lautanen, huilu ja fagotti | Kiteet lähtevät yhtä aikaa hitaasti putoamaan. Hän katsoo ympärilleen. |
| m19 | `I_sellot` 3:16,1 | sellojen lämmin laulu, kaksi huokausta | Hän kävelee takaisin omia jälkiään. Kaksi huokausta, kaksi huurua. |
| m20 | `nikottelu` 3:24,3 | seitsemän purskausta | Pyörä on lumen peitossa. Hän polkee sen irti, takapyörä sutii seitsemän kertaa ennen kuin se pitää. |

### Sauma: kolme muistoa (3:30–3:53)
`muisto_huilu` metsä, `muisto_oboe` valo ja poro, `muisto_klarinetti` laituri: kartta piirtää kunkin ja päästää irti. `torvisointu_dis`: jää vain reitti, ja se vie mustaan. `viulut_hiipivat`: reitin päällä alkaa lumi väreillä.

### Aalto 3: tuisku (3:53–7:07, `tuisku.py`)
| Otos | Ankkuri | Musiikissa | Kuvassa |
|---|---|---|---|
| y01 | `K_kaanon` 3:53 | es-molli, teema kaanonina ppp | Pimeys ja lyhdyn valokeila. Hän ajaa tuiskussa. Valon reunaan ilmestyy poro, joka juoksee samaan suuntaan. `K_tihenee`: toinen, kolmas. Ne seuraavat häntä, kukin edellisen jäljessä niin kuin kaanonin äänet. |
| y02 | `askellus` 4:06 | kaksi askelta tahdissa, huilut päällä | Hän taluttaa pyörää. Askel joka näppäyksellä, porot jonossa perässä. |
| y03 | `hakkaus` 4:13,9 | kaikki pois paitsi yksi hakkaava sävel | Tuuli lakkaa. Kaukana rivi punaisia valoja vilkkuu yhtä aikaa. |
| y04 | `askellus_2` 4:17,8, `hakkaus_2` 4:25 | liike palaa, sellot esiin; sävel painuu | Askeleet jatkuvat, kasvot lyhdyn valossa. Toinen hakkaus: samat valot, nyt ne heijastuvat hänen silmiinsä ja lumeen. |
| y05 | `fis_urkupiste` 4:30,7 | triangeli, leikkisä takaa-ajo | Lumisade lyhdyn valossa kimaltaa. Hän hyppää satulaan, porot ottavat kisan vastaan. |
| y06 | `kaanon_huippu` 4:47 | riemu, sitten notkahdus | Kaikki rinnakkain täyttä vauhtia. Hän nauraa ja kiihdyttää. `fis_notkahdus`: hän on ajanut niiden ohi, ja porot jäävät valon ulkopuolelle. |
| y07 | `nousu_fis` 4:57,8 → `isku_fis` | tihenevät askeleet, isku | Hän kääntyy ja polkee takaisin niiden perään yhä kovempaa. Iskulla lyhty sammuu. |
| y08 | `c_kudos` 5:03 | nopea kudos ja teema puolta hitaampana | Hän kahlaa pimeässä pienenä ja kiireellä. Tunturia pitkin vyöryy hitaita, pitkiä lumiaaltoja, yksi joka teeman sävelelle. |
| y09 | `O_urkupiste` 5:29 | G jylisee 46 tahtia, aalto aallolta | Hän kiipeää tunturiin vastatuuleen. Joka purkaus on puuska, joka melkein kaataa hänet. `triangeli_3`: pilvi repeää hetkeksi, tähdet. |
| y10 | `purkaus_3` 5:51, `purkaus_4` 5:59 | kaksi huutoa | Hän huutaa myrskyä päin kahdesti. Huippusävelellä lumi lentää hänestä poispäin. |
| y11 | `loppupaisutus` 6:07 → `lautanen_1` | juoksu juoksun perään | Kasvot, joka juoksulla uusi puuska. Lautasella kaikki on valkoista. |
| y12 | `ketju_1`–`4` 6:15 | neljä laskevaa mollisointua, lähes täysi voima | Neljä puuskaa painaa hänet alas: hän seisoo, kumartuu, putoaa polvelle, molemmille polville. Joka soinnulla kuva tummenee portaan. |
| y13 | `E_duuri` 6:28 | mollin sijasta duuri, lautanen | **Aurinko.** Koko värimaailma vaihtuu yhdessä ruudussa: kulta ja valkoinen, tuhannet lumiset puut alhaalla. Ylhäällä haloilmiö. |
| y14 | `pizzicatot` 6:33 | lukemattomia näppäyksiä | Ilma on täynnä jääkiteitä. Joka näppäyksellä yksi syttyy. |
| y15 | `S_teema` 6:46 | teema duurissa, ainoan kerran | Poro tulee takaisin. Hän ei liiku. **Ainoa kerta, kun hän ei riko mitään.** |
| y16 | `puupuhaltimet_yksin` 6:55 | kyselevä, hauras | Poro katsoo häntä ja kävelee pois. Hän antaa sen mennä. Kaksi painoa, kaksi katsetta. |

### Sauma: väärä alku (7:07–7:18)
Kartta piirtää tunturin, jossa hän jo oli. Se keinuu tunturin ja Kolin välissä kahden sävelen tahdissa, paisuu, ja kertaus lyö siitä oikean järven.

### Aalto 4: takaisin (7:18–11:13, `paluu.py`)
| Otos | Ankkuri | Musiikissa | Kuvassa |
|---|---|---|---|
| p01 | `T_kertaus` 7:18 | teema täydellä painolla, ei johdantoa | Sama tie ja samat kamerat kuin alussa, nyt yöllä lumituiskussa. Polkaisut painavat. |
| p02 | `T_syoksy`, `T_jatko` 7:28 | toinen lause, basso askeltaa | Alamäki ilman hymyä. Kasvot. Hän ajaa jotain vastaan. |
| p03 | `lautanen_3` 7:47 | huippu, nyt lautasella | Harjun laki. **Nyt hän katsoo järvelle** ja näkee jokaisen railon, jonka jätti. Lautasella ne kaikki syttyvät. |
| p04 | `laajennus` 7:53 | viulut jäävät huipulle, voima valuu | Kamera nousee: jäljet kulkevat Kolille asti. Valo laskee niistä pois. |
| p05 | `silta_huilu` 8:08 | huilun ryöpyt | Tuuli tyyntyy, suuria hiutaleita. Hän taluttaa pyörän rantaan. |
| p06 | `laulu` 8:13 | torven laulu jousilla, lähellä | Hän kyykistyy railon viereen ja pitää kämmentä sen yllä. Punainen valo rauhoittuu kultaiseksi ja sammuu. Ehkä tämän voi korjata. |
| p07 | `laulu_nousu` 8:28 | laulu kiipeää portaittain | Joka portaalla sammuu yksi railo lisää ja syttyy yksi revontuli. Hän nousee ja lähtee jäälle. |
| p08 | `tahtilaji_6_4` 8:54 | kolmijako, patarummun kutsu | Hän ajaa mustalla jäällä hitaasti ja varovasti. Kolme lyöntiä jään alta: jää taipuu hänen allaan mutta kantaa. |
| p09 | `kaari_1`–`kaari_4` 8:57 | kolme kaarta, jokainen kirkkaampi; sitten väri tummuu | Kolme suurta kaarta ylhäältä: jokainen kaari rauhoittaa railot, joiden yli hän ajaa. `kaari_tummuu`: yksi aukeaa hänen takanaan uudestaan. |
| p10 | `vaisto` 9:39 | kaikki pois, kutsu yksin | Hän pysähtyy ja kuuntelee. Kolme lyöntiä suoraan hänen jalkojensa alta, ja railo aukeaa niiden tahdissa häntä kohti. |
| p11 | `lapimurto` 9:44 | tremolo, orkesteri päälle | Hän polkee sitä pakoon koko voimallaan. Mitä kovempaa hän polkee, sitä enemmän jäätä repeää hänen takanaan. |
| p12 | `juoksu_huipulle` 9:58, `lautanen_4`, `pauhu` | kovin kohta ennen koodaa | Kaikki, minkä hän korjasi, repeää auki yhtä aikaa. Taivas palaa. Hän ei näe sitä, hän vain polkee. |
| p13 | `katko` 10:15 | kaikki loppuu kesken | Pyörä makaa jäällä, pyörä pyörii vielä. Hän kääntyy ja näkee sen: koko järvi on rikki, pahemmin kuin ennen. |
| p14 | `syke` 10:17 | yksi tasainen näppäys, pieniä tapahtumia sen päällä | Hän kävelee pois railoista ehjälle jäälle, askel joka näppäyksellä. `syke_keski`: kasvot. `syke_leimahdus`: railo välähtää askelen alta. `syke_yksin`: hän pysähtyy, ja viha nousee. (`demo.py` d01–d03) |

### Aalto 5: kooda (11:13–12:54, `demo.py`)
| Otos | Ankkuri | Musiikissa | Kuvassa |
|---|---|---|---|
| k01 | `kooda` 11:13 | osan suurin isku | Hän polkaisee, ja jää repeää hänen altaan punaisena. (d04–d06) |
| k02 | `kooda_huokaukset` 11:29 | hätäinen huokaus kerta toisensa jälkeen | Kasvot vihan keskellä. (d07) |
| k03 | `kooda_2` 11:36 | kolme askelta, basso laskeutuu | Koko järvi on lauttoina. Joka askelella yksi lautta kallistuu. (d08) |
| k04 | `F_duuri` 11:49 | vieras sointu | Vihreä taivas. Hän katsoo käsiään ja sitten sitä, mitä teki. (d09) |
| k05 | `loppuisku` 11:59, `suuri_tauko` | viimeinen isku, pisin hiljaisuus | Kaikki seisoo. Lumi seisoo ilmassa. (d10) |
| k06 | `sointu_1`–`3`, `loppuhuokaus_1`–`3`, `tauko_1`–`3` 12:05 | sointu, huokaus, hiljaisuus, kolmesti | Sointu: osa maailmasta palaa kartaksi, kauimmaisesta alkaen. Ensimmäinen huokaus on kova: koko vartalo antaa periksi ja lautta keinahtaa. Toinen: hartiat. Kolmas: vain huuru. Tauoilla kaikki seisoo, myös kartta. |
| k07 | `loppukuvio` 12:34, `viimeinen` | sama aihe hiljaa, kaksi näppäystä | Ensimmäinen kuva, jossa on vain piste ja reitti: koko matka yhtenä viivana. Reitti sammuu alusta loppuun. Viimeisenä piste. |

## Mitä kuvassa saa olla
Vain sellaista, minkä kone laskee itse oikein. Mitä ei saada hyväksi kahdella yrityksellä, vaihdetaan toiseen.
- **Kyllä:** oikeasta ihmisestä tallennettu liike, pyöräily, ilmeet, tyhjät kädet, järvi, jää, railot, lautat, metsä, lumiset kuuset, putoava lumi, tuisku, porot, voimalat kaukana, taivas, revontulet, aurinko.
- **Ei:** jättiläisiä, haamuja, muita ihmisiä, tyhjää aukeaa, kosketusta poroon, otteita muista esineistä kuin pyörästä, taloja, mitään Tapiolasta. Pyörän selkään nousu ja kaatuminen jäävät leikkaukseen.
- **Lumi painuu** (`hanki.py`): jalat ja sorkat uppoavat, jäljet jäävät, askel on raskas. Pyörällä ajetaan vain auratulla tiellä ja jäällä.
- **Kuva ei ole koskaan tyhjä.** Joka kuvassa on etuala, keskiala ja tausta, ja valolla on yksi nimetty suunta.
- **Yhtään aikaa ei kirjoiteta koodiin.** Kohdat tulevat oppaan ankkureista (`T("torvi")`), polkaisut ja iskut analysaattorilta.

## Työtapa: näin jokainen jakso syntyy
Tekijä vie jaksot läpi tässä järjestyksessä eikä kysy välissä. Niko näkee valmiin jakson ja saa huudella.
1. **Cuet.** Jakson ankkurit ja niiden mitattu muutos taulukoksi. Otoslista kirjoitetaan siihen.
2. **Koekuva** jokaisesta otoksesta (640×360). Tekijä vertaa sitä tämän sivun riviin. Kaksi yritystä, sitten yksinkertaisempi ratkaisu.
3. **Karkea video äänen kanssa.**
4. **Kone mittaa videosta, molempiin suuntiin** (`elokuva/perustelu.py`): näkyykö jokainen iso muutos musiikissa myös kuvassa, ja onko jokaiselle isolle muutokselle kuvassa syy musiikissa. Lisäksi `mittaa.py` (läpimenot, jalan liuku) ja `ajoitus.py`.
5. **Katsoja.** Uusi agentti, joka ei ole nähnyt käsikirjoitusta, saa ruudut järjestyksessä. Hän kertoo, mitä tapahtui, mitä tunsi ja missä olisi lopettanut, ja antaa otoksille arvosanan 1–5. Vikalistaa ei pyydetä.
6. **Kolme korjausta,** ne jotka muuttavat jaksoa eniten. Uusi versio jää vain, jos se voittaa vanhan sokkona rinnakkain. Enintään kaksi kierrosta.
7. **Filmikehitys** (`elokuva/filmi.py ruudut ulos`), sitten commit, push, video Nikolle, seuraava jakso. Koko 12:54 ensin karkeana, sitten täysi koko ja hionta.

**Järjestys:** aalto 2 ja sauma ennen sitä → aalto 3 → aalto 4 (käyttää alun paikkoja) → aalto 5 uudella valolla ja lopulla → saumat 3 ja 4 → koko elokuva täydessä koossa.

**Tila 24.12. yöllä:** kaikki otokset on koodattu alusta loppuun (`alku`, `metsa`, `tuisku`, `paluu`, `demo`, `loppu`). Aalto 2 on käynyt läpi mittarin ja katsojan ja renderöityy isona. Aallot 3, 4 ja loppu on katsottu vasta pieninä pysäytyskuvina, vanhalla ilmeellä: seuraavaksi niille uusi ilme (yötaivas, usva), karkea video, mittari ja katsoja. Alku ja kooda kehitetään samassa filmissä.

## Kiitokset videon kuvaukseen
Liikedata: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Keho, iho, housut ja kengät: MakeHuman (CC0). Neule: Mindfront (CC BY, MakeHuman Community). Poro: "Low Poly: Reindeer - Anim Test", best3deu (CC BY 4.0, Sketchfab); sen liike: Quaternius, Ultimate Animated Animals (CC0). Puut, kivet, pinnat ja taivaat (Belfast Sunset, Wasteland Clouds, Qwantani Moon Noon): Poly Haven (CC0). Maasto (Koli ja Saana): Maanmittauslaitos, korkeusmalli 10 m (CC BY 4.0).
