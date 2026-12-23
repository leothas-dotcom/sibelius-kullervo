# VISIO: Kullervo, I osa – "Kuka minut teki"

Tämä on ainoa ohjaava asiakirja. Se korvaa kaikki aiemmat käsikirjoitukset, speksit, tyyliohjeet, sääntölistat ja tietograafin.

## Yksi lause
Kullervo ei tiedä, kuka hänet teki, ja etsii vastausta muuttumalla aineesta toiseen; koko ajan hänen selässään on savessa kämmenenjälki, jonka katsoja näkee mutta hän ei.

Lähde: "En tieä tekijätäni / enkä tunne tuojoani" (Kalevala, runo 34). Ulkonäkö: "sinisukka äijön lapsi", "hivus keltainen, korea".

## Miksi tämä on I osa
- I osa on Kullervon muotokuva (Sibelius: yleiskuva leveillä siveltimenvedoilla, ilman dramaattisia yksityiskohtia). Tässä ei tapahdu Kalevalan juonta, vaan hänet esitellään.
- Jokainen teema on yksi puoli hänestä. Puoli näkyy kahdella tavalla: **miten hän liikkuu** ja **mitä ainetta hän on**. Kun teema palaa, aine palaa: sonaattimuoto näkyy.
- Tynnyri meressä, rovio ja puu ovat runon 31 kolme yritystä tappaa hänet lapsena. Siitä tulevat vesi ja tuli.

## Aineet
| Aine | Teema | Kullervon puoli | Liike | Paikka ja väri |
|---|---|---|---|---|
| **Savi** (iho, siniset sukat) | Pääteema | sitkeä, etsivä | kävelee eteenpäin | halkeillut savimaa, matala valo |
| **Vesi** | Torven laulu | yksinäinen | hidas, kurottava | musta peilaava vesi, kylmä sini |
| **Tuli** | Syöksy ja iskut | viha | iskut, kaatuminen, nousu | hiili ja kipinät, puna |
| **Rauta** | Pasuunat, huippu | ylpeys, voima | seisoo leveästi, takoo | musta, kova reunavalo |
| **Olki ja kulta** | Triangelin laukka | leikki | juoksee, hyppää, pyörii | kultainen ruispelto |
| **Tuohi** (ontto kuori) | Huilu ja fagotti, huokaukset | tyhjyys | hapuilee, painuu kokoon | vaalea tyhjä tila |
| **Höyhen** | E-duuri | hellyys, jota hän ei ole saanut | tanssii kuin joku pitäisi kiinni | valo |
| **Kivi** | Urkupiste, kertaus | paino, periksiantamattomuus | työntää, kantaa | harmaa, myrsky |
| **Kaikki yhtä aikaa** | Pauhu | | | |
| **Vain sydän** | Syke | ihminen | makaa | pimeä |

Hiukset ovat aina kultaiset ja kämmenenjälki on aina selässä. Kaanonissa hänen kaikunsa toistavat saman liikkeen myöhässä: kaanon näkyy.

## Kaari
1. **Esittely:** savi herää, kävelee, ja puolet esitellään yksi kerrallaan.
2. **Kehittely:** omat kaiut jahtaavat häntä, hän jää jumiin, kantaa kiveä, kunnes se murtuu; neljä sointua, neljä vaihetta maahan; E-duurissa höyhenet ja ainoa hetki, jolloin joku melkein pitää häntä.
3. **Kertaus:** samat puolet raskaampina, lopulta kaikki yhtä aikaa. Katko. Pimeässä vain sydän.
4. **Kooda:** hän nousee jättiläisenä kaikesta, mitä hänestä on tehty, ja hajoaa yhteen iskuun. Jäljelle jää savinen poika. Käsi kurottaa selkään eikä yllä. Hän käpertyy
   siihen asentoon, josta alkoi. Viimeisenä näkyy kämmenenjälki.

## Miten musiikki näkyy
- **Kohtaus vaihtuu, kun musiikissa alkaa uusi asia**, ja leikkaus on musiikin saumassa (`annotations/ajat_kullervo1.json`).
- **Liike sovitetaan musiikkiin:** oikean ihmisen askel, isku ja hypyn huippu venytetään osumaan iskulle, ei toisin päin.
- **Isku** näkyy aineessa (kipinä, rengas, lohkeama) ja valossa. **Tauko** pysäyttää kuvan. **Voima** ohjaa valoa ja aineen kuohuntaa joka ruudussa.

## Työtapa
1. Oikea liike (CMU:n liiketietokanta), oikea ihmiskeho (MakeHuman, CC0), oikea valo (Blender Cycles). Mitään näistä ei piirretä käsin.
2. Yksi moottori ja yksi otosluettelo (`elokuva/otokset.py`). Virhe korjataan moottorista, jolloin se korjaantuu kaikkialta.
3. Arvio liikkeestä ja äänen kanssa, ei pysäytyskuvista.
4. Jos jokin ei toimi kahdella yrityksellä, se poistetaan. Sääntöjä ei lisätä.
5. Ei tekstiä, esineitä, taloja, muita ihmisiä eikä mitään Tapiolasta.

## Kiitokset videon kuvaukseen
Liikedata: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Keho: MakeHuman (CC0).
