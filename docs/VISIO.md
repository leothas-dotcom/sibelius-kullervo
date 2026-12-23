# VISIO: Kullervo, I osa – "Liian raskas jäälle"

Tämä on ainoa ohjaava asiakirja. Se korvaa kaikki aiemmat käsikirjoitukset, speksit, tyyliohjeet, sääntölistat ja tietograafin. Lähiö- ja voikukkaversio on hylätty (Niko 23.12.2026).

## Nikon uusin palaute (23.12.2026 klo 14.48), koskee kaikkea seuraavaa työtä
- **Kullervo ei seiso paikallaan tekemättä mitään.** Jokaisessa otoksessa hän tekee jotain, ja teosta seuraa jotain.
- **Pelkkä pyöräily järven ympäri ei kanna 12 minuuttia.** Osassa on oltava tunteen kaari, ja asioiden on kehityttävä ja muututtava.
- **Tarina viedään mahdollisimman pitkälle,** vaikka överiksi. Mitä ihmiset oikeasti haluaisivat nähdä?
- **Kasvot rakennetaan mahdollisimman hyvin,** koska ilmeet näkyvät niissä. Niitä ei piiloteta.
- **Sinisukka** tarkoittaa Nikon tulkinnan mukaan varakkaan perheen poikaa, ei sukkien väriä. Sukat voivat olla siniset, mutta sen pitää olla taiteellinen valinta.

**Tarina tehdään kuunteluoppaasta:** ensin katsotaan, mitä musiikissa tapahtuu, ja tapahtuma johdetaan siitä, ei toisinpäin (Niko klo 14.52, hylkäsi sovitetun tarinan "Valo jäällä"). Ehdotus koko elokuvaksi, raadin valitsemista ideoista: `docs/elokuva.md` ("Maa vastaa"). Niko ei ole vielä hyväksynyt sitä, joten keskiosaa ei rakenneta sen eikä alla olevan kaaren varaan ennen hänen päätöstään.

## Yksi lause
Yksi yö ja yksi matka: Kullervo lähtee pyörällä laiturilta järven ympäri, ja järvi näyttää sen, mitä hän ei itse näytä. Lopussa tie loppuu, hän astuu jäälle, ja jää repeää hänen vihastaan.

## Kantava idea
- **Matka.** Hän polkee liian lujaa, nauttii vauhdista hetken ja rikkoo lopulta senkin, mikä häntä kantaa: ensin pyörän, sitten jään.
- **Järvi on hänen sisimpänsä.** Tyynenä se kantaa ja peilaa. Ilosta siihen piirtyy sinisiä valorailoja jokaisella polkaisulla. Vihasta railot muuttuvat punaisiksi ja jää halkeaa lautoiksi.
- **Hän ei katso taakseen.** Katsoja näkee järvessä jäljen, jonka hän jättää. Hän itse näkee sen vasta E-duurissa ja uudestaan lopussa.
- **Pyöräily on näyttö.** Se kuuluisa tekoälytesti, jossa pelikaani ajaa pyörällä, tehdään tässä oikein: pyörä mitoitetaan hänen luustostaan, ote lasketaan ihon pinnasta, renkaat pyörivät kuljetun matkan verran.

## Kuka hän on
Kullervo nyt, noin 25-vuotias. Herkkä, mutta liian vahva tähän maailmaan: mihin hän koskee, se hajoaa. Äkkipikainen: isku tulee ennen ajatusta, ja sitten hän katsoo käsiään. Keltaiset hiukset ja siniset sukat ovat
runoista (31–36). Menneisyys näkyy vain siitä, miten hän kulkee ja säpsähtää. **Lapsuutta ei näytetä:** se on teoksen toinen osa. Tämä on Johdanto, joka esittelee hänet.

## Missä ollaan
Pielinen ja Koli, Maanmittauslaitoksen oikeasta korkeusmallista. Sibelius oli häämatkalla Pielisen rannalla 1892, samana vuonna kuin *Kullervo* valmistui. Tuon vuoden kansallinen herääminen on taustahenki, ei aihe.

## Mitä kuvassa saa olla
Vain sellaista, minkä kone laskee itse oikein. Tämä on tärkein sääntö: aiempi versio kaatui otteisiin ja päällekkäisiin vaatteisiin, joita paikattiin käsin.
- **Kyllä:** oikeasta ihmisestä tallennettu liike (kävely, polkaisu, seisominen), pyöräily (kädet ja jalat lasketaan pyörästä, eivät voi irrota), ilmeet, tyhjät kädet, neule kankaana, järvi, jää, railot, lautat, metsä, tie, laituri, taivas, revontulet, lumi.
- **Ei:** muita otteita tai esineitä käsissä, huivia, reppua, muita ihmisiä, tanssia, taloja, mitään Tapiolasta. Pyörän selkään nousua ja kaatumista ei näytetä, ne jäävät leikkaukseen.

## Miten musiikki näkyy
- Kohtaus vaihtuu, kun musiikissa alkaa uusi asia (`annotations/ajat_kullervo1.json`).
- **Näppäys** = askel. **Isku** = railo tai lauttojen aalto, joka lähtee hänen jalastaan. **Dynamiikka** = revontulten kirkkaus. **Sävelkorkeus** = missä kohtaa taivasta ne palavat. **Hiljaisuus** = kaikki pysähtyy.
- **Kampi pyörii musiikissa:** jokaisella puolinuotilla toinen poljin on voimavaiheessa, ja vauhti tulee siitä. Dynamolamppu kirkastuu vauhdin mukaan.
- **Väri:** ilta on roosa ja sininen, ilon railot sinisiä, viha punainen. Vihreä taivas on säästetty F-duurille.

## Alku, 0:00–1:06 (`elokuva/alku.py`)
| Otos | Musiikissa | Kuvassa |
|---|---|---|
| a01 | matalat jouset, klarinetin teema | **Alkuruutu.** Kolin huippu, kansallismaisema vuonna 2027: korkeuskäyrät piirtyvät valona mustaan, järvi on ruudukko, jossa valo aaltoilee jousten tahdissa, metsä syttyy pisteinä. Teeman huipulta (0:07) maailma muuttuu oikeaksi renkaana, jonka keskellä on Kullervo. Lento järven yli hänen kasvojensa eteen. |
| a02, a02b | oboet, torvien painot | Mies laiturin nokassa, pyörä odottaa. Järvi vastaa torvien painoihin. |
| a02c | puhallinpaisutus | Jalka polkimella, pyörä kiihtyy paikaltaan. |
| a03–a04 | jouset, koko teema | Matka lähtee. Jokaisella polkaisulla railo ulapalle. Kasvoilla melkein hymy. |
| a05 | hengähdys ja syöksy | Alamäki, kampi seisoo, pyörät laulavat. |
| a06–a07 | teeman jatko, basso askeltaa | Ketju, siniset sukat; hän nousee polkimille. |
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

## Koko osan kaari (suunnitelma, tarkentuu Nikon kommenteista)
| Musiikissa | Hänestä | Kuvassa |
|---|---|---|
| **Silta**, 1:06–1:29 | uhma | Hän polkee liian lujaa, vauhti ei enää laula vaan kolisee. Tie päättyy jäälle, hän pysähtyy. |
| **Torven laulu**, 1:33 | yksinäinen | Hän seisoo pyörän vieressä. Musta jää on peili, ja siinä on vain hän. |
| **Isku ja syöksy**, 1:59 | viha, heti perään häpeä | Polkaisu jäähän. Railo on ensimmäistä kertaa punainen. Omat kädet. |
| **Pasuunat ja laukka**, 2:55 | riemu | Takaisin satulaan, täyttä vauhtia lumen pöllytessä. |
| **Huokaukset ja muistot**, 3:10 | tyhjyys | Tie, metsä ja laituri ilman häntä, sama kuin alussa. |
| **Kaanon, askellus**, 3:53 | ei pääse itsestään | Kuvajainen jäässä polkee mukana, mutta myöhässä. |
| **Pitkä nousu**, 5:29 | pidättelee | Railot kiertävät tietä yhä lähempänä. |
| **E-duuri**, 6:28 | se, mitä hän ei tiedä | Aurinko nousee hetkeksi: hänen jälkensä hehkuvat kultaisina koko järvellä. Hän näkee ne ensimmäisen kerran. |
| **Kertaus**, 7:18 | raskaampi kuin alussa | Sama tie yöllä, lampun valossa. |
| **Laulu**, 8:13 | herkkä | Revontulet. Hän ajaa hitaasti, melkein rauhassa. |
| **Patarummun kutsu, pauhu**, 8:57 | rikkoo sen, mikä kantaa | Hän polkee niin lujaa, että pyörä hajoaa (leikkaus). Pyörä makaa tiellä, pyörä pyörii vielä. |
| **Syke ja kooda**, 10:17 | | Tie on lopussa, hän kävelee jäälle. Näytösdemo. |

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
Liikedata: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Keho, iho, housut ja kengät: MakeHuman (CC0). Neule: Mindfront (CC BY, MakeHuman Community). Maasto: Maanmittauslaitos, korkeusmalli 10 m (CC BY 4.0).
