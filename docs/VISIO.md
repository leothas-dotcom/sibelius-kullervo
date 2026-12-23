# VISIO: Kullervo 2027, I osa

Tämä kertoo, miten elokuva tehdään nyt. Nikon toiveet ovat sivulla `docs/NIKO.md` ja voittavat. Kaari on kirjoitettu 23.12.2026, kun Niko antoi vetovastuun ("Sinä vedät tästä nyt eteenpäin").

## Yksi lause
Kullervo pyöräilee yhden talviyön läpi Kolilta Lappiin ja takaisin ja etsii paikkaa, johon hän kuuluisi. Joka paikassa hän ojentaa kätensä, koskee liian kovaa ja jää yksin, ja lopussa hän repii jään omien jalkojensa alta.

Tämä on se idea, jonka Niko hyväksyi 22.12. (nuori mies kulkee Suomen läpi, oma voima pilaa, hän joutuu lähtemään), nyt kolmena paikkana: **järvi, tunturi, tuisku**. Kertauksessa teemat palaavat, ja hän palaa samoihin paikkoihin, jotka ovat muuttuneet.

## Vuosi 2027
Näkyy kolmessa asiassa, eikä mitään niistä selitetä:
- **Kartta.** Korkeuskäyrät ovat koneen kuva maailmasta: se tuntee jokaisen mäen, ja hän on siinä yksi piste. Kartta avaa ja sulkee elokuvan ja vie paikasta toiseen. Se on siirtymä ja tyyli, **ei juoni eikä esine**.
- **Kone oppii hänet.** Kehittelyn kaanonissa hänen liikkeensä lähtee korkeuskäyristä piirrettyinä kopioina hänen peräänsä, yhtä paljon myöhässä kuin kaanonin äänet. Koodassa kopio on tunturin kokoinen, ja se on oppinut häneltä raivon. (Ajatus mobiili-istunnosta, siellä valoparvena.)
- **Tuulivoimaloiden punaiset valot** tunturin takana vilkkuvat yhtä aikaa: `hakkaus`, yksi sävel, joka ei lopu.

## Kuka hän on
Kullervo nyt, noin 25-vuotias. Herkkä, mutta liian vahva tähän maailmaan: mihin hän koskee, se hajoaa. Äkkipikainen: isku tulee ennen ajatusta, ja sitten hän katsoo käsiään. Keltaiset hiukset ja siniset sukat ovat
runoista (31–36). Menneisyys näkyy vain siitä, miten hän kulkee ja säpsähtää. **Lapsuutta ei näytetä:** se on teoksen toinen osa. Tämä on Johdanto, joka esittelee hänet.

## Missä ollaan
Pielinen ja Koli sekä Kilpisjärvi ja Saana, Maanmittauslaitoksen oikeasta korkeusmallista. Sibelius oli häämatkalla Pielisen rannalla 1892, samana vuonna kuin *Kullervo* valmistui. Tuon vuoden kansallinen herääminen on taustahenki, ei aihe.

## Mitä kuvassa saa olla
Vain sellaista, minkä kone laskee itse oikein. Mitä ei saada hyväksi kahdella yrityksellä, vaihdetaan toiseen.
- **Kyllä:** oikeasta ihmisestä tallennettu liike, pyöräily, ilmeet, tyhjät kädet, neule kankaana, järvi, jää, railot, lautat, metsä, tie, tunturi, tuiskuava lumi, porot (Niko pyysi), joutsenet lennossa, tuulivoimalat kaukana, taivas, revontulet, korkeuskäyrät.
- **Ei:** muita ihmisiä, kosketusta poroon (käsi jää aina vähän matkan päähän), otteita muista esineistä kuin pyörästä, taloja, mitään Tapiolasta. Pyörän selkään nousu ja kaatuminen jäävät leikkaukseen.

## Miten musiikki näkyy
- Kohtaus vaihtuu, kun musiikissa alkaa uusi asia (`annotations/ajat_kullervo1.json`).
- **Yhtään aikaa ei kirjoiteta koodiin.** Kohdat tulevat oppaan ankkureista (`T("torvi")`), polkaisut ja iskut analysaattorilta (`analysis/iskut.py` -> `annotations/iskut_kullervo1.json`). Kun levytys vaihtuu, analyysi ajetaan uudestaan ja kuva seuraa.
- **Yksi asia kerrallaan.** Polkaisu synnyttää yhden railon, joka välähtää iskulla ja rauhoittuu. Muu jää hengittää hitaasti voiman mukana.
- **Näppäys** = askel. **Isku** = railo tai lauttojen aalto, joka lähtee hänen jalastaan. **Dynamiikka** = revontulten kirkkaus. **Sävelkorkeus** = missä kohtaa taivasta ne palavat. **Hiljaisuus** = kaikki pysähtyy.
- **Kampi pyörii musiikissa:** jokaisella puolinuotilla toinen poljin on voimavaiheessa, ja vauhti tulee siitä. Dynamolamppu kirkastuu vauhdin mukaan.
- **Väri:** ilta on roosa ja sininen, ilon railot sinisiä, viha punainen. Vihreä taivas on säästetty F-duurille.

## Alku, 0:00–1:06 (`elokuva/alku.py`)
| Otos | Musiikissa | Kuvassa |
|---|---|---|
| a00 | 3,5 s hiljaisuutta | Musta, josta nimi nousee esiin. |
| a01 | matalat jouset, klarinetin teema | **Alkuruutu.** Kolin huippu, kansallismaisema vuonna 2027: korkeuskäyrät piirtyvät valona mustaan, järvi on ruudukko, jossa valo aaltoilee jousten tahdissa, metsä syttyy pisteinä. Kun klarinetti alkaa (0:05,9), hänestä lähtee rengas, jonka sisällä maailma on oikea; oktaavihypyllä se pyyhkäisee katsojan yli. Lento järven yli hänen kasvojensa eteen. |
| a02, a02b | oboet, torvien painot | Mies laiturin nokassa, pyörä odottaa. Järvi vastaa torvien painoihin. |
| a02c | puhallinpaisutus | Pyörä rullaa ja kiihtyy koko paisutuksen ajan. |
| a03–a04 | jouset, koko teema | Matka lähtee. Jokaisella polkaisulla railo ulapalle. Kasvoilla melkein hymy. |
| a05 | hengähdys ja syöksy | Alamäki, kampi seisoo, pyörät laulavat. |
| a06, a06b, a07 | teeman jatko, toinen juoksu, basso askeltaa | Ketju ja siniset sukat; kasvot ja hymy; hän nousee polkimille. |
| a08 | huippu | Harjun laella koko järvi on täynnä hänen jälkiään. Hän ei katso taakseen. |

## Näytösdemo: kooda, 10:54–12:05 (`elokuva/demo.py`)
| Otos | Musiikissa | Kuvassa |
|---|---|---|
| d01 | syke hiljenee | Koko järvi ja Koli yöllä. Hän on pieni ja kävelee varovasti. |
| d02 | syke yksin | Jalat mustalla jäällä, askel jokaisella näppäyksellä. Ohut säie valoa, mutta jää kantaa. |
| d03 | viimeiset näppäykset | Kasvot. Viha nousee ennen kuin mitään tapahtuu. |
| d04 | kooda iskee | Hän polkaisee, ja jää repeää hänen altaan. |
| d05 | oktaavin huippu | Ylhäältä: railot juoksevat Kolille asti ja taivas syttyy. |
| d06 | neljä askelta alas | Lautat nousevat ja kallistuvat joka iskulla. |
| d07 | huokaukset H:n päällä | Kasvot vihan keskellä. |
| d08 | toinen julistus | Kaarto ylhäällä: koko järvi on lauttoina, hän yhdellä niistä. |
| d09 | F-duuri | Vihreä taivas. Hän katsoo käsiään ja sitten sitä, mitä teki. |
| d10 | loppuisku | Hän yksin lautallaan mustan järven keskellä. |

## Koko osan kaari
Joka rivillä: mitä hän haluaa tai tekee → mitä siitä seuraa. Seuraus on seuraavan rivin syy. Kursiivi on oppaan tunne.

### Esittely: järvi ja tunturi
| Aika | Musiikissa | Mitä tapahtuu |
|---|---|---|
| 0:00 | Alkukeinunta, pääteema (`alku`–`teema_huippu`) | **Koli.** Valmis alku: kartta, laituri, lähtö. Hän on iloinen niin kauan kuin liikkuu. Hän ei katso taakseen eikä näe, että järvi halkeaa hänen jäljessään. |
| 1:11 | Silta (`silta`, `silta_tyonto`) | **Pohjoiseen.** *Ilmava, sitten kiristyvä.* Kartta kääntyy hänen allaan, metsä madaltuu ja loppuu, lumi alkaa tuiskuta tien yli. Hän polkee yhä kovempaa, kunnes tie katoaa tuiskuun. |
| 1:29 | Pysähdys 1, torvi (`pysahdys_1`, `torvi`) | **Porot.** *Yksinäinen, kaukainen.* Tuuli tyyntyy kerralla. Edessä on Saana, ja sen alla tokka kaivaa lunta. Hän jättää pyörän ja lähtee kävelemään niitä kohti käsi auki. Jokaisesta torven sävelestä leviää kultainen rengas lumeen, ja päät nousevat. |
| 1:41 | Torvi kurottaa, neljä painoa (`torvi_nousu`, `torvi_painot`) | *Rohkaistuva, kaipaava.* Yksi poro tulee vastaan. Neljä painoa, neljä askelta. |
| 1:55 | Pysähdys 2 (`pysahdys_2`) | *Vaaniva, pidätetty.* Käsi melkein turvan edessä. Kahden hengityksen huuru. |
| 2:00 | **Isku** (`isku_h`, `viulut_syoksy`) | *Säikäyttävä.* Hän ei malta, vaan astuu. Hanki repeää laukauksena, ja koko tokka syöksyy pakoon. Hän teki sen itse. |
| 2:05 | Torven aihe korkealla (`kaiku_torvesta`) | *Outo tyyneys.* Tyhjä tunturi ja jäljet. Hän katsoo kättään. |
| 2:16 | Toinen sysäys (`isku_2`, `viisi_iskua`) | *Pakottava.* Viha itseä kohtaan. Joka vastaiskulla hän polkaisee, ja lumi nousee seinänä. Viidellä viimeisellä se peittää hänet. |
| 2:27 | Välike, huokaukset (`valike`, `isku_3`, `fis_huokaukset`) | *Varovainen, hento.* Tuisku pyyhkii jäljet. Lunta ripsillä. Hän lähtee tokan perään ylös rinnettä. |
| 2:45 | Kasvu, pasuunat (`kasvu_h`, `pasuunat`) | *Vastustamaton, ylpeä.* Hän kiipeää päin tuulta. Pasuunoilla pilvi repeää: Saanan huippu, revontulet ja koko Lappi hänen allaan. Korkeuskäyrät syttyvät tunturi tunturilta. |
| 3:00 | Triangeli ja laukka (`laukka`) | *Vallaton, kimaltava.* Hän juoksee rinnettä alas, ja tokka laukkaa hänen ympärillään lumipölyssä. Hän nauraa. Kahdeksan sekuntia hän kuuluu johonkin. |
| 3:09 | Fermaatti (`fermaatti`) | *Ilkikurinen pysähdys.* Pöly laskeutuu. Hän on yksin. |
| 3:11 | Huilu, sellot, nikottelu (`paatos_huilu`, `nikottelu`) | *Ontto, kaihoisa, kinasteleva.* Pyörä on hautautunut kinokseen. Hän saa sen irti, ja jäätynyt ketju nykii seitsemän kertaa ennen kuin pyörä lähtee. |
| 3:30 | Kolme muistoa, torvisointu (`muisto_huilu`–`torvisointu_dis`) | *Muisteleva.* Kartta piirtää tien, tunturin ja laiturin ilman häntä. |

### Kehittely: tuisku
| Aika | Musiikissa | Mitä tapahtuu |
|---|---|---|
| 3:53 | Kaanon (`K_kaanon`) | *Kuin takaa-ajo hämärässä.* Hän ajaa myrskyssä lampun valossa. Takana syttyy toinen ajaja, piirretty korkeuskäyristä, sitten kolmas: hänen omat liikkeensä, myöhässä. |
| 4:06 | Askellus ja hakkaus (`askellus`, `hakkaus`, `hakkaus_2`) | *Hiipivä, hypnoottinen.* Hän taluttaa, kopiot astuvat perässä. Hakkauksella tuuli lakkaa, ja tunturin takana vilkkuu rivi punaisia valoja yhtä aikaa. |
| 4:30 | Triangeli, kaanonin huippu (`fis_urkupiste`, `kaanon_huippu`) | *Leikkisä takaa-ajo.* Hän ottaa kisan vastaan ja voittaa. Riemu. |
| 4:58 | Nousu iskuun (`nousu_fis`, `isku_fis`) | *Vyöryvä.* Kopiot eivät lopeta. Hän kääntyy ja ajaa niitä päin. Ne hajoavat lumeksi, ja samalla sammuu hänen oma lamppunsa. |
| 5:03 | c-molli, kaksi aikaa (`c_kudos`, `c_teema`) | *Levoton hiljaisuus.* Pimeys. Hän juoksee pienenä ja nopeasti, ja tunturin takana kulkee sama hahmo valtavana, puolet hitaammin. |
| 5:29 | Pitkä nousu (`O_urkupiste`–`purkaus_4_huippu`) | *Yhä uhkaavampi.* Hän kiipeää myrskyyn ja huutaa kahdesti. Lumi lähtee rinteestä, voimaloiden lavat kiihtyvät. |
| 6:07 | Paisutus, neljä sointua (`loppupaisutus`, `ketju_1`–`4`) | *Murskaava.* Lautasella kaikki on ilmassa. Neljä sointua, neljä sammumista: revontulet, punaiset valot, laakson valot, hänen kasvonsa. |
| 6:28 | **E-duuri** (`E_duuri`, `pizzicatot`) | *Häikäisevä yllätys.* Kaamos loppuu: aurinko nousee Saanan takaa. Ilma on täynnä jääkiteitä, jokaisella näppäyksellä syttyy yksi. |
| 6:46 | Teema duurissa (`S_teema`) | *Valoisa, arka.* Poro tulee takaisin. Hän ei liiku. **Ainoa kerta, kun hän ei riko mitään.** |
| 6:55 | Puupuhaltimet yksin (`puupuhaltimet_yksin`) | *Kyselevä, hauras.* Joutsenet lentävät etelään. Poro lähtee. Hän haluaa perään. |
| 7:07 | Väärä alku (`vaara_alku`) | *Melkein vitsi, samalla uhka.* Pyörä on jäätynyt hankeen. Hän nykii sitä edestakaisin yhä kovempaa, ja se irtoaa vääntyneenä. |

### Kertaus: takaisin
| Aika | Musiikissa | Mitä tapahtuu |
|---|---|---|
| 7:18 | Teema täydellä painolla (`T_kertaus`) | *Vakavampi kuin alussa.* Sama tie ja samat kamerat kuin alussa, nyt yöllä myrskyssä. Pyörä heittää, polkaisut painavat. |
| 7:47 | Huippu ja lautanen (`lautanen_3`, `laajennus`) | *Avara ja raju.* Harjun laki. Nyt hän katsoo järvelle ja näkee jokaisen railon, jonka jätti. Ne hehkuvat punaisina. |
| 8:08 | Huilu, laulu jousilla (`silta_huilu`, `laulu`, `laulu_nousu`) | *Kaipaava, toiveikas.* Tuuli tyyntyy, revontulet. Hän ajaa hitaasti rantaa, melkein rauhassa. |
| 8:54 | Patarummun kutsu, kaaret (`patarumpukutsu`, `kaari_1`–`4`) | *Majesteettinen, vääjäämätön.* Kolme lyöntiä jään alta. Hän ajaa jäälle ja tekee kolme suurta kaarta mustalla jäällä. Jää taipuu ja soi. |
| 9:39 | Väistö, läpimurto, pauhu (`vaisto`, `lapimurto`, `pauhu`) | *Henkeä pidättävä, ylivuotava.* Hän pysähtyy ja kuuntelee. Sitten hän polkee täysillä, koko voimalla, kunnes pyörä ei kestä. |
| 10:15 | Katko, syke (`katko`, `syke`) | *Uupunut.* Pyörä makaa jäällä, pyörä pyörii vielä. Hän kävelee eteenpäin näppäys näppäykseltä. (Näytösdemo d01–d03.) |

### Kooda: vastaus
| Aika | Musiikissa | Mitä tapahtuu |
|---|---|---|
| 11:13 | Teema jättiläisenä (`kooda`) | *Ei enää laulu vaan julistus.* Hän polkaisee, ja jää repeää hänen altaan punaisena. (Näytösdemo d04–d07.) |
| 11:37 | Toinen julistus (`kooda_2`) | *Marssimainen.* Kolin takaa nousee korkeuskäyristä piirretty Kullervo ja tekee saman polkaisun, puolet hitaammin. |
| 11:49 | F-duuri (`F_duuri`) | *Vieras valo.* Hän lakkaa. Jättiläinenkin lakkaa. Hän katsoo käsiään. |
| 11:59 | Loppuisku, tauko (`loppuisku`) | *Tyrmistys.* Jättiläinen putoaa lumeksi. |
| 12:05 | Kolme sointua ja huokausta (`sointu_1`–`3`) | *Alistunut.* Hän yksin lautalla, lunta sataa hiljaa. Joka soinnulla osa maailmasta palaa kartaksi, kauimmaisesta alkaen. |
| 12:34 | Viimeiset tahdit (`loppukuvio`, `viimeinen`) | *Tyyni.* Jäljellä on yksi rengas hänen ympärillään, sama kuin klarinetin alussa. Kaksi näppäystä. Se sammuu. |

### Järjestys
1. Tunturi ja porot, 1:11–3:11: eniten uutta. 2. Kooda ja loppu uudella musiikin valolla. 3. Tuisku. 4. E-duuri. 5. Kertaus, joka käyttää alun paikkoja.
Ensin jokaisesta jaksosta karkea video äänen kanssa. Hiotaan vasta, kun koko 12:54 on katsottavissa.

## Työtapa
1. Yksi maailma ja yksi moottori. Virhe korjataan moottorista, jolloin se korjaantuu kaikkialta.
2. Ennen katselua kone mittaa jokaisen otoksen (`elokuva/mittaa.py`): läpimenot, jalan liuku, nykäykset. Läpimenoja saa olla nolla.
3. Karkea video äänen kanssa ennen hiomista. Arvio liikkeestä, ei pysäytyskuvista.

## Laadunvarmistus: räikkä, ei vikalista
Vanha luuppi pyysi kriitikolta virheitä, korjasi ne yksitellen ja hyväksyi uuden version vertaamatta vanhaan. Siksi se ei koskaan loppunut ja video huononi.
1. **Mitattavat viat mittaa kone** (`elokuva/mittaa.py`): jalan leijuminen ja liukuminen, nykäykset, iskun osuma ankkuriin, mustat tai palaneet ruudut. Korjaus tehdään moottoriin.
2. **Kriitikko on katsoja, ei tarkastaja.** Hän saa vain videon ruudut järjestyksessä, ei käsikirjoitusta. Hän kertoo, mitä tapahtui, mitä tunsi ja missä olisi lopettanut, ja antaa jokaiselle otokselle
   arvosanan 1–5 (kaunis, uskottava, ymmärrettävä). Vikalistaa ei pyydetä.
3. **Kolme asiaa kierrosta kohti,** ne jotka muuttavat koko videota eniten. Enintään kaksi kierrosta.
4. **Räikkä:** vanha ja uusi näytetään sokkona rinnakkain. Uusi jää vain, jos se voittaa.
5. **Kahdesti epäonnistunut otos vaihdetaan yksinkertaisempaan** tai poistetaan. Sitä ei hiota.

## Kiitokset videon kuvaukseen
Liikedata: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Keho, iho, housut ja kengät: MakeHuman (CC0). Neule: Mindfront (CC BY, MakeHuman Community). Poro: "Low Poly: Reindeer - Anim Test", best3deu (CC BY 4.0, Sketchfab); sen liike: Quaternius, Ultimate Animated Animals (CC0). Maasto (Koli ja Saana): Maanmittauslaitos, korkeusmalli 10 m (CC BY 4.0).
