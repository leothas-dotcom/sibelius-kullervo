# VISIO: Kullervo, I osa – "Liian raskas jäälle"

Tämä on ainoa ohjaava asiakirja. Se korvaa kaikki aiemmat käsikirjoitukset, speksit, tyyliohjeet, sääntölistat ja tietograafin. Lähiö- ja voikukkaversio on hylätty (Niko 23.12.2026).

## Yksi lause
Nuori mies kulkee yöllä järven yli. Jää kantaa, kun hän on varovainen, ja repeää, kun hän suuttuu.

## Kuka hän on
Kullervo nyt, noin 25-vuotias. Herkkä, mutta liian vahva tähän maailmaan: mihin hän koskee, se hajoaa. Äkkipikainen: isku tulee ennen ajatusta, ja sitten hän katsoo käsiään. Keltaiset hiukset ja siniset sukat ovat
runoista (31–36). Menneisyys näkyy vain siitä, miten hän kulkee ja säpsähtää. **Lapsuutta ei näytetä:** se on teoksen toinen osa. Tämä on Johdanto, joka esittelee hänet.

## Missä ollaan
Pielinen ja Koli, Maanmittauslaitoksen oikeasta korkeusmallista. Sibelius oli häämatkalla Pielisen rannalla 1892, samana vuonna kuin *Kullervo* valmistui. Tuon vuoden kansallinen herääminen on taustahenki, ei aihe.

## Mitä kuvassa saa olla
Vain sellaista, minkä kone laskee itse oikein. Tämä on tärkein sääntö: aiempi versio kaatui otteisiin ja päällekkäisiin vaatteisiin, joita paikattiin käsin.
- **Kyllä:** oikeasta ihmisestä tallennettu liike (kävely, juoksu, polkaisu, seisominen), kasvojen ilmeet, tyhjät kädet, neule kankaana, järvi, jää, railot, lautat, metsä, taivas, revontulet, lumi, valo.
- **Ei:** esineitä käsissä, otteita, huivia, reppua, muita ihmisiä, tanssia, tekstiä, taloja, mitään Tapiolasta.

## Miten musiikki näkyy
- Kohtaus vaihtuu, kun musiikissa alkaa uusi asia (`annotations/ajat_kullervo1.json`).
- **Näppäys** = askel. **Isku** = railo tai lauttojen aalto, joka lähtee hänen jalastaan. **Dynamiikka** = revontulten kirkkaus. **Sävelkorkeus** = missä kohtaa taivasta ne palavat. **Hiljaisuus** = kaikki pysähtyy.
- **Väri:** yö on sininen, viha punainen. Vihreä taivas on säästetty F-duurille.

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

## Koko osan kaari (ehdotus, Niko ei ole vielä nähnyt)
| Musiikissa | Hänestä | Kuvassa |
|---|---|---|
| **Pääteema** | kulkija | Hän kävelee jäällä ennen aamua, askel puolinuotilla. |
| **Torven laulu** | yksinäinen | Hän pysähtyy. Musta jää on peili, ja siinä on vain hän. |
| **Syöksy ja iskut** | viha, heti perään häpeä | Polkaisu, railo, omat kädet. |
| **Pasuunat, huippu** | voima ilman kohdetta | Kolin huipulla, koko järvi alla. |
| **Triangelin laukka** | riemu | Hän juoksee jäällä, lumi pöllyää. |
| **Huilu ja fagotti** | tyhjyys | Lumisade, tuskin erottuva hahmo. |
| **Kaanon** | ei pääse itsestään | Kuvajaiset jään alla seuraavat myöhässä. |
| **G-urkupiste** | pidättelee | Hän seisoo liikkumatta, railot kiertävät häntä. |
| **E-duuri** (vain hetken) | se, mitä hän ei tiedä | Aurinko nousee: hänen railonsa hehkuvat kultaisina jään poikki. Hän näkee ne ensimmäisen kerran. |
| **Patarummun kutsu, pauhu** | pakenee itseään | Hän juoksee omaa railoaan karkuun lumimyrskyssä. |
| **Syke ja kooda** | | Näytösdemo. |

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
