# Käsikirjoitus v5 – Kullervo 2027: Lasikuula (MÄÄRÄÄVÄ DOKUMENTTI; Niko 17.12.2026)

> Niko 17.12.2026: "se käsikirjoitus on nyt se määräävä dokumentti" ja "kirjoittaa se käsikirjoitus nyt siihen muotoon, että ne jokainen elementti siellä näkyy". Korvaa version 4 (`docs/hylatyt/kasikirjoitus_v4_lasikuula.md`). Ristiriidassa tämä voittaa briefit ja luonnoksen; ulkoasu: `docs/visuaalinen_tyyli.md`. Siirtymien yksityiskohdat (X1–X16, I1–I3, optiikka): `runs/pallo/storyboard.md` luonnos 7.1. Nikon sanat: `docs/tuotanto.md`.

## Tarina

**Halu:** hän haluaa kotiin. Kolme lasikuulaa ovat paikat, joissa hän oli onnellinen. **Virhe:** hänen voimansa rikkoo ne. **Muoto = sonaattimuoto:** esittely näyttää hänet ja hänen kolme paikkaansa (K01–K07), kehittely on se, mitä hänelle tehdään (K08–K13), kertaus tuo samat paikat kovettuneina (K14–K17), kooda on kohtalo (K18–K21). Jokainen kohtaus seuraa edellisen teosta (**Koska … Siksi**).

**Tasot:** T0 hiljainen huone (pysäkkipallo hyllyllä) · T1 hänen maailmansa (pysäkki ja kylä 2027: tyyni, ravistunut, asettunut, lasi poissa) · T2 kuulien sisämaailmat (harju, sauna, tunturi; talvella samat). Sisäkuvissa ei lasia eikä kaarta; lasi näkyy vain esineenä ja siirtymissä (tyyliopas §2.3).

## Miten taulukot luetaan

- Jokaisen kohtauksen taulukossa on **jokainen** cue-kortin cue (`runs/kortit/KNN.md`, mitattu äänestä) ja sen kuvan vastine. Hienojakoiset kanavat (melodia, taso, harmonia, fraasit) liikuttavat hilettä jatkuvasti: korkeus = melodia, tiheys = äänekkyys, nopeus = tempo, jousten nousu = kaari, pizzicato ja triangeli = yksittäiset hiutaleet (tyyliopas §4.2).
- Vanhoista hyväksytyistä kohtauksista (k01–k21) käytetään maisemat, hahmon teot ja niiden cue-vastineet sellaisinaan, kun ne sopivat tarinaan. Postikortti, kortin reunus ja kortin katsominen poistetaan kaikkialta.
- Kimalle-kerros (`visual/kuula.js`, aine maailman mukaan) on jokaisessa sisämaailmassa ja ravistuneessa T1:ssä; se ei peitä kasvoja eikä cuen kohtaa.
- **Lähde (vedos 1)** kertoo, mistä olemassa olevasta koodista kohtaus tehdään. Ei uusia maailmoja.


## K01 · 0:00,0–0:07,1 · T1 tyyni: pysäkki 2027

**Musiikki:** alku: matala jousiostinato ja E-urkupiste (teema 0, maailma ennen häntä).  
**Lähde (vedos 1):** vanha k11 pysäkki (katos, lamppu, räntä; Niko 17.12.: vanha pysäkki palautetaan), kuula kahdessa kädessä.  
**Kimalle:** sade ja kuulan hile hänen käsissään.

Yö. Sade lyö aaltoina ostinaton tahdissa koko kuvan yli; märkä asfaltti kiiltää. Vain kaksi kättä ja lasikuula. Alkuteksti. **Siksi:** katsoja tietää heti, että hän on yksin ja että hänellä on yksi lämmin asia.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 0:00,0 | `cresc_aalto_001` | cresc_aalto | hiljaisuudesta: sade tihenee; kaksi kättä ja kuula, kasvoja ei näy; alkuteksti |
| 0:00,0 | `cresc_kaari_001` | cresc_kaari | koko välin kaari: virtauksen voima ja valo nousevat (sade ja kuulan hile hänen käsissään) |
| 0:00,0 | `hiljaisuus_001` | hiljaisuus | kaikki pysähtyy: sade ja kuulan hile hänen käsissään seisoo ilmassa |
| 0:00,0 | `tempo_epavarma_001` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 0:00,3 | `korkea_askel_001` | korkea_askel | kanava: sade ja kuulan hile hänen käsissään-virran korkeus seuraa melodiaa |
| 0:00,5 | `matala_askel_001` | matala_askel | kanava: pohjan virta raskaampi |
| 0:00,5 | `aksentti_A_001` | aksentti_A | raskas askel tai kuulan nykäys hänen käsissään; kuulan hile pöllähtää |
| 0:01,6 | `matala_sisaan_001` | matala_sisaan | maa värähtää: pohjan sade ja kuulan hile hänen käsissään nousee hieman |
| 0:02,5 | `parina_ehdokas_001` | parina_ehdokas | hento värinä valossa |
| 0:03,5 | `accelerando_001` | accelerando | virtaus ja hänen liikkeensä nopeutuvat |
| 0:04,2 | `aksentti_B_001` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 0:04,2 | `pizz_ehdokas_001` | pizz_ehdokas | yksi pisara putoaa lätäkköön: yksi rengas |
| 0:05,4 | `cresc_aalto_002` | cresc_aalto | sade tihenee, kuulan hile nousee |
| 0:06,2 | `tasanne_001` | tasanne | virtaus tasaisena, ei uutta tapahtumaa |
| 0:06,6 | `korkea_isku_ehdokas_001` | korkea_isku_ehdokas | yksi kirkas välähdys: sade ja kuulan hile hänen käsissään kääntyy valoon |
| 0:06,8 | `korkea_sisaan_001` | korkea_sisaan | klarinetin esitahti: teksti sammuu, kuva avautuu pysäkille; ensimmäinen korkea valo (lamppu) |

## K02 · 0:07,1–0:29,6 · T1 tyyni: pysäkki

**Musiikki:** pääteema klarinetilla yksin (teema 1: 1a paino, 1b uhma, 1c orpous); 0:21 oboet.  
**Lähde (vedos 1):** vanha k11 pysäkki.  
**Kimalle:** sade ja kuulan hile hänen käsissään.

**Koska** hän on yksin, hän kävelee pysäkille kuula kahdessa kädessä; teeman hyppy nostaa leuan valoon (1b), lopuke laskee katseen (1c). Bussia ei tule. 0:21 oboet avaavat kapean kirkkaan valon (lampun keila kirkastuu). **Siksi** hän nostaa kuulan ja ravistaa sitä: hän haluaa sinne, missä oli lämmintä.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 0:07,7 | `aksentti_B_002` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 0:09,4 | `korkea_pois_001` | korkea_pois | kiilto himmenee |
| 0:10,0 | `parina_ehdokas_002` | parina_ehdokas | hento värinä valossa |
| 0:10,9 | `korkea_sisaan_002` | korkea_sisaan | korkea valo syttyy: yksi kirkas hiutale valossa |
| 0:13,8 | `aksentti_B_003` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 0:14,0 | `dim_aalto_001` | dim_aalto | sade harvenee, kuulan hile laskeutuu |
| 0:16,5 | `tasanne_002` | tasanne | virtaus tasaisena, ei uutta tapahtumaa |
| 0:19,6 | `aksentti_B_004` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 0:22,0 | `tempo_epavarma_002` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 0:22,4 | `aksentti_B_005` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 0:23,5 | `cresc_aalto_003` | cresc_aalto | sade tihenee, kuulan hile nousee |
| 0:24,5 | `ritardando_001` | ritardando | hänen askeleensa hidastuvat pysäkin kohdalla: bussia ei tule |
| 0:25,7 | `aksentti_A_002` | aksentti_A | raskas askel tai kuulan nykäys hänen käsissään; kuulan hile pöllähtää |
| 0:25,9 | `dim_aalto_002` | dim_aalto | sade harvenee, kuulan hile laskeutuu |
| 0:28,5 | `cresc_aalto_004` | cresc_aalto | koska kukaan ei tule, hän nostaa kuulan valoon ja keinuttaa sitä: hile nousee myrskyksi kuulan sisällä |
| 0:29,0 | `korkea_askel_002` | korkea_askel | kanava: sade ja kuulan hile hänen käsissään-virran korkeus seuraa melodiaa |
| 0:29,3 | `aksentti_B_006` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |

## K03 · 0:29,6–1:12,0 · X1 → T2 kuula 1: kesäharju

**Musiikki:** pääteema jousilla, valo kirkastuu (teema 2: luonnonlapsi hetken rauhassa).  
**Lähde (vedos 1):** X1 k11 30,62–31,86; sitten vanha k03 (pyöräretki harjulla, Niko kehui) + kimalle (harju).  
**Kimalle:** kultainen hile, koivun siemenet ja siitepöly.

**Koska** hän ravisti kuulaa, kamera menee lasin läpi sen sisään. Kuulassa hän on sellainen kuin voisi olla: hän pyöräilee harjulla, kädet irti, ja huutaa ilosta; maa vastaa kaikuna. **Siksi** katsoja näkee, mitä hän kaipaa: paikan, joka vastaa hänelle.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 0:30,6 | `aksentti_B_007` | aksentti_B | X1: lasin ylitys (sama hetki kuin fermaatti_001) |
| 0:30,6 | `dim_aalto_003` | dim_aalto | sade harvenee, kuulan hile laskeutuu |
| 0:30,6 | `fermaatti_001` | fermaatti | X1: kamera kulkee lasin läpi kuulaan (Snellin ikkuna, peili, vesiviiva) |
| 0:33,3 | `aksentti_B_008` | aksentti_B | puolikuva kasvoista saavutettu |
| 0:33,7 | `dim_aalto_004` | dim_aalto | järvien viivat ja männyt rauhoittuvat (kanava) |
| 0:34,2 | `tasanne_003` | tasanne | puolikuva, hidas lähestyminen; valo lämpenee kasvoilla |
| 0:35,8 | `aksentti_B_009` | aksentti_B | männyt huojuvat (tuulivoima, kanava) |
| 0:36,8 | `aksentti_B_010` | aksentti_B | männyt huojuvat (tuulivoima, kanava) |
| 0:38,4 | `aksentti_B_011` | aksentti_B | männyt huojuvat (tuulivoima, kanava) |
| 0:39,7 | `korkea_askel_003` | korkea_askel | valo lämpenee edelleen (paateema_1 -> jatko) |
| 0:40,0 | `accelerando_002` | accelerando | ajomatkan kiihtyvyys (integroitu orkesteri_aanekkyys) |
| 0:40,0 | `parina_ehdokas_003` | parina_ehdokas | hän tarttuu pyörään, pyörä nousee pystyyn |
| 0:40,1 | `matala_askel_002` | matala_askel | hän nousee pyörälle (paateema_jatko_1) |
| 0:40,6 | `cresc_aalto_005` | cresc_aalto | kamera vetäytyy ajokuvaan; vauhti kasvaa |
| 0:40,6 | `cresc_kaari_002` | cresc_kaari | ajovauhti ja rungot ohi (integroitu kanava) |
| 0:40,7 | `pintarytmi_tiheys_001` | pintarytmi_tiheys | poljinkierros (matkasta) |
| 0:41,0 | `korkea_askel_004` | korkea_askel | ensimmäinen polkaisu alkaa |
| 0:41,1 | `aksentti_A_003` | aksentti_A | ensimmäinen polkaisu: sora ropisee takarenkaasta |
| 0:41,1 | `korkea_isku_ehdokas_002` | korkea_isku_ehdokas | sama hetki kuin sora |
| 0:41,7 | `aksentti_B_012` | aksentti_B | rungot vilahtavat ohi lähitasoissa (matka) |
| 0:41,8 | `tasanne_004` | tasanne | tasainen ajo metsässä; runkojen varjot juoksevat hänen ylitseen |
| 0:42,0 | `aksentti_B_013` | aksentti_B | rungot ohi (matka) |
| 0:44,3 | `aksentti_B_014` | aksentti_B | rungot ohi (matka) |
| 0:44,5 | `aksentti_B_015` | aksentti_B | rungot ohi (matka) |
| 0:48,6 | `aksentti_B_016` | aksentti_B | metsä aukeaa: metsän reuna ohittaa hänet, molemmat järvet näkyvät; kamera vetäytyy |
| 0:48,8 | `aksentti_B_017` | aksentti_B | sama aukeaminen |
| 0:50,0 | `aksentti_B_018` | aksentti_B | järvien kiilto (kanava) |
| 0:50,7 | `korkea_isku_ehdokas_003` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |
| 0:52,5 | `aksentti_B_019` | aksentti_B | järvien kiilto (kanava) |
| 0:53,0 | `dim_aalto_005` | dim_aalto | viivat lyhenevät (taso) |
| 0:54,1 | `aksentti_B_020` | aksentti_B | männyt huojuvat (kanava) |
| 0:57,0 | `aksentti_B_021` | aksentti_B | männyt huojuvat (kanava) |
| 0:57,3 | `cresc_aalto_006` | cresc_aalto | ajovauhti kasvaa (integroitu kanava) |
| 0:57,9 | `korkea_askel_005` | korkea_askel | kädet irti ohjaustangosta ja levälleen |
| 0:57,9 | `pintarytmi_tiheys_002` | pintarytmi_tiheys | poljinkierros (matkasta) |
| 0:58,2 | `aksentti_B_022` | aksentti_B | tukka ja takki tuulessa (kanava + vauhti) |
| 0:59,0 | `tasanne_005` | tasanne | tasainen ajo kädet levällään |
| 0:60,0 | `aksentti_B_023` | aksentti_B | ei omaa tapahtumaa (kanava) |
| 1:01,0 | `tremolo_ehdokas_001` | tremolo_ehdokas | järvien väreily (kanava) |
| 1:02,0 | `dim_aalto_006` | dim_aalto | jarrutus: kädet takaisin tangolle; kamera alkaa nousta |
| 1:02,3 | `fermaatti_002` | fermaatti | hän pysähtyy näköalapaikalle; kamera nousee äärilaajaan |
| 1:07,1 | `korkea_askel_006` | korkea_askel | äärilaaja: tyyni näköala, männyt ja viivat (kanava) |
| 1:08,0 | `tasanne_006` | tasanne | äärilaaja näköala kahdelle järvelle |
| 1:11,4 | `korkea_askel_007` | korkea_askel | tuuli männyissä (kanava) |
| 1:11,8 | `aksentti_B_024` | aksentti_B | tuuli männyissä (kanava) |

## K04 · 1:12,0–1:28,9 · T2 kuula 1: harju tummuu

**Musiikki:** silta: sävellaji lähtee kotoa, matala isku 1:23, romahdus f→pp.  
**Lähde (vedos 1):** vanha k03 jatkuu (pyöräily); EI junaa (vanha k04 ei käytössä).  
**Kimalle:** kultainen hile, koivun siemenet ja siitepöly.

**Koska** ulkona maailma jatkuu, kaukainen rekka (matala isku) tärisyttää kuulaa: aurinko menee pilveen, hile harmaantuu, hän polkee kovempaa ja jarruttaa, ja koko hile jäätyy ilmaan. **Siksi** uni katkeaa ja leikataan ulos.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 1:12,5 | `matala_pois_001` | matala_pois | pohjan liike laantuu, valo harmaantuu |
| 1:12,9 | `aksentti_B_025` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:13,5 | `aksentti_B_026` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:13,8 | `matala_askel_003` | matala_askel | kanava: pohjan virta raskaampi |
| 1:13,8 | `cresc_aalto_007` | cresc_aalto | lämpöpylväs kääntyy pyörteeksi järven yllä; aurinko menee ohueen pilveen, hile menettää välähdyksensä |
| 1:14,4 | `aksentti_B_027` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:16,8 | `tasanne_007` | tasanne | virtaus tasaisena, ei uutta tapahtumaa |
| 1:16,8 | `aksentti_B_028` | aksentti_B | hän nostaa katseen taivaalle (pyörre) |
| 1:18,1 | `aksentti_B_029` | aksentti_B | hiutaleet harmaina, yksi välähtää viimeisen kerran |
| 1:18,8 | `ritardando_002` | ritardando | hän katsoo taivaalle ja näkee pyörteen |
| 1:21,2 | `aksentti_B_030` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:21,7 | `cresc_aalto_008` | cresc_aalto | hän polkee kovempaa, etunoja |
| 1:21,9 | `aksentti_B_031` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:22,5 | `matala_sisaan_002` | matala_sisaan | maa värähtää: pohjan kultainen hile nousee hieman |
| 1:23,1 | `matala_askel_004` | matala_askel | kanava: pohjan virta raskaampi |
| 1:23,1 | `aksentti_A_004` | aksentti_A | matala isku = kaukainen rekka ulkona: maa värähtää, järvien pinta ja hile värisevät |
| 1:26,6 | `korkea_isku_ehdokas_004` | korkea_isku_ehdokas | yksi kirkas välähdys: kultainen hile kääntyy valoon |
| 1:28,4 | `dim_aalto_007` | dim_aalto | hän jarruttaa ja seisoo pyörän vieressä; koko hile jäätyy ilmaan |
| 1:28,4 | `aksentti_B_032` | aksentti_B | pieni liike: kultainen hile, koivun siemenet ja siitepöly kääntyy valoon yhdessä kohdassa |
| 1:28,6 | `matala_askel_005` | matala_askel | kanava: pohjan virta raskaampi |
| 1:28,8 | `korkea_askel_008` | korkea_askel | kanava: kultainen hile-virran korkeus seuraa melodiaa |

## K05 · 1:28,9–1:55,4 · T1 penkki → X3 → T2 kuula 2: sauna kesäyönä

**Musiikki:** sivuteema käyrätorvella (teema 3: oma hiljainen laulu), horjuu duurin ja mollin välillä.  
**Lähde (vedos 1):** penkki-insertti k11 (katoksen penkki) 88,94–93,56; sitten vanha k05 (saunan ranta) + kimalle (kipinät).  
**Kimalle:** kipinät ja tuhka.

**Koska** uni katkesi, hän laskee kuulan 1 penkille ja ottaa toisen. Saunan rannalla hän laulaa yksin ja katsoo pimeää vastarantaa. **Siksi** kun 8 sekunnin fermaatissa vastausta ei tule, odotus muuttuu levottomuudeksi.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 1:28,9 | `pudotus_001` | pudotus | leikkaus ulos penkille: hänen katseensa korkeus, kuula 1 sylissä, hile yhä ilmassa jäätyneenä; rekan valokeila pyyhkäisee penkin yli ja paljastaa kuulat 2 ja 3 |
| 1:29,0 | `matala_pois_002` | matala_pois | pohjan liike laantuu |
| 1:29,2 | `tauko_001` | tauko | täysi hiljaisuus: rekan valokeila liikkuu äänettä, penkki ja kuulat värähtävät jyrinästä |
| 1:29,2 | `korkea_pois_002` | korkea_pois | kiilto himmenee |
| 1:29,6 | `fermaatti_003` | fermaatti | hän laskee kuulan 1 penkille ja nostaa kuulan 2 (kasvot heijastuvat lasissa) |
| 1:30,7 | `pizz_ehdokas_002` | pizz_ehdokas | yksi pisara putoaa lätäkköön: yksi rengas |
| 1:31,0 | `tempo_epavarma_003` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 1:31,0 | `cresc_aalto_009` | cresc_aalto | yksi keinutusliike, kiihtyy torven sisääntuloon; kuulan 2 kipinät nousevat |
| 1:31,6 | `pizz_ehdokas_003` | pizz_ehdokas | yksi pisara putoaa lätäkköön: yksi rengas |
| 1:32,3 | `pizz_ehdokas_004` | pizz_ehdokas | yksi pisara putoaa lätäkköön: yksi rengas |
| 1:33,6 | `fermaatti_004` | fermaatti | saunan ranta tyhjänä: sauna vasemmalla, nuotio oikealla, vastaranta pimeä |
| 1:33,6 | `subito_f_001` | subito_f | X3: torven ensimmäinen sävel, lasin läpi saunan rantaan |
| 1:33,7 | `aksentti_A_005` | aksentti_A | X3: lasin ylitys |
| 1:39,6 | `dim_aalto_008` | dim_aalto | kamera pysähtyy lähikuvaan (eteneminen päättyy) |
| 1:41,3 | `cresc_aalto_010` | cresc_aalto | tuuli ja vesi kasvavat (S.pehmea taso 0.6/2.5), kaislat taipuvat |
| 1:41,4 | `pintarytmi_tiheys_003` | pintarytmi_tiheys | kanava: pinnan värinä seuraa tiheyttä |
| 1:41,5 | `subito_f_002` | subito_f | LÄHIKUVA: hän laulaa torven mukana; fraasin lopussa leuka laskee ja silmät sulkeutuvat |
| 1:41,6 | `aksentti_B_033` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 1:43,7 | `korkea_askel_009` | korkea_askel | kanavapohjainen: kiilto ja lumi/kaislat |
| 1:44,9 | `aksentti_B_034` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 1:45,6 | `subito_p_001` | subito_p | virtaus laskee, kipinät kuiskaavat |
| 1:46,0 | `tempo_epavarma_004` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 1:47,5 | `dim_aalto_009` | dim_aalto | tuuli ja vesi laantuvat, savu suoristuu |
| 1:49,2 | `fermaatti_005` | fermaatti | viimeinen tavu venyy, höyry nousee kasvoilta |
| 1:49,4 | `pizz_ehdokas_005` | pizz_ehdokas | PISARA -> rengas veteen |
| 1:51,8 | `fermaatti_006` | fermaatti | hänen katseensa linjalta järven yli pimeälle vastarannalle: ei valoa, ei vastausta (8 s) |
| 1:53,3 | `pizz_ehdokas_006` | pizz_ehdokas | PISARA -> rengas veteen |

## K06 · 1:55,4–2:42,0 · T2 sauna → T1 penkki → X5

**Musiikki:** sivuteeman jatko: hiljaisuus ja +36 dB sointu (teema 4: kömpelö voima), viisi pasuunaiskua.  
**Lähde (vedos 1):** vanha k06 (halkopaikka, pino) + kimalle; penkki-insertti k11 (katoksen penkki) 158,62–161,87.  
**Kimalle:** kipinät ja tuhka.

**Koska** kukaan ei vastaa, hän nousee levottomana ja koskettaa halkopinoa, ja koko pino sortuu: hänen voimansa rikkoo sen, mitä hän rakastaa. Hän katsoo kättään. Häpeä kääntyy uhmaksi: viidellä raskaalla askeleella (pasuunat) hän suoristuu. **Siksi** hän jättää rikotun kodin, laskee kuulan 2 ja ottaa kolmannen.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 1:55,7 | `pizz_ehdokas_007` | pizz_ehdokas | leikkaus rannalta halkopaikalle (ei korttia) |
| 1:57,3 | `pizz_ehdokas_008` | pizz_ehdokas | kirves alkaa nousta (hiljaisuus) |
| 1:58,8 | `pizz_ehdokas_009` | pizz_ehdokas | kirves pään yläpuolella |
| 1:59,0 | `cresc_aalto_011` | cresc_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 1:59,0 | `accelerando_003` | accelerando | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 1:59,1 | `subito_f_003` | subito_f | mitattu hiljaisuus: kaikki kipinät pysähtyvät ilmaan |
| 1:59,7 | `matala_sisaan_003` | matala_sisaan | kanava |
| 1:59,7 | `matala_askel_006` | matala_askel | kanava |
| 1:59,8 | `tasanne_008` | tasanne | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 1:59,8 | `korkea_askel_010` | korkea_askel | kanava |
| 1:59,8 | `sisaantulo_001` | sisaantulo | sama hetki kuin aksentti_A_006 |
| 1:59,8 | `sisaantulo_002` | sisaantulo | sama hetki kuin aksentti_A_006 |
| 1:59,8 | `aksentti_A_006` | aksentti_A | levottomana hän koskettaa halkopinoa ja koko pino sortuu: hänen voimansa rikkoo; kipinät ja tuhka ryöppyävät |
| 1:59,8 | `sisaantulo_003` | sisaantulo | sama hetki kuin aksentti_A_006 |
| 1:59,8 | `sisaantulo_004` | sisaantulo | sama hetki kuin aksentti_A_006 |
| 1:59,8 | `korkea_sisaan_003` | korkea_sisaan | sama hetki kuin aksentti_A_006 |
| 2:01,2 | `subito_f_004` | subito_f | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:01,4 | `aksentti_A_007` | aksentti_A | viimeinen pölkky pysähtyy kivirinkiä vasten, nuotio sylkee kipinäpilven |
| 2:01,4 | `korkea_isku_ehdokas_005` | korkea_isku_ehdokas | sama isku kuin aksentti_A_007 |
| 2:01,5 | `matala_askel_007` | matala_askel | kanava |
| 2:01,5 | `matala_pois_003` | matala_pois | kanava |
| 2:02,2 | `dim_aalto_010` | dim_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:05,3 | `korkea_askel_011` | korkea_askel | kanava |
| 2:05,4 | `fermaatti_007` | fermaatti | hän nostaa kämmenensä ja katsoo sitä: voima, jota hän ei ymmärrä |
| 2:05,5 | `matala_askel_008` | matala_askel | kanava |
| 2:09,2 | `tasanne_009` | tasanne | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:09,4 | `cresc_aalto_012` | cresc_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:09,6 | `aksentti_B_035` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:10,0 | `ritardando_003` | ritardando | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:11,0 | `aksentti_B_036` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:11,3 | `fermaatti_008` | fermaatti | ojentaa käden pinoon; pino alkaa kallistua |
| 2:13,2 | `fermaatti_009` | fermaatti | pino kaatuu hitaasti (hiljainen) |
| 2:13,9 | `matala_sisaan_004` | matala_sisaan | kanava |
| 2:14,5 | `fermaatti_010` | fermaatti | kamera siirtyy veneelle |
| 2:15,8 | `tasanne_010` | tasanne | veneessä soutamassa, kamera rinnalla veden tasalla |
| 2:15,9 | `korkea_isku_ehdokas_006` | korkea_isku_ehdokas | kanava |
| 2:15,9 | `korkea_askel_012` | korkea_askel | kanava |
| 2:15,9 | `subito_f_005` | subito_f | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:16,0 | `aksentti_A_008` | aksentti_A | veto 1: hanka murtuu ja lentää |
| 2:16,8 | `aksentti_B_037` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:18,0 | `aksentti_B_038` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:18,7 | `korkea_isku_ehdokas_007` | korkea_isku_ehdokas | kanava |
| 2:18,9 | `aksentti_A_009` | aksentti_A | veto 2: lähiairo poikki, lapa lentää ja kelluu pois |
| 2:19,5 | `aksentti_A_010` | aksentti_A | veto 3: kaukoairo poikki, pala hyppää veteen |
| 2:20,0 | `korkea_isku_ehdokas_008` | korkea_isku_ehdokas | kanava |
| 2:20,2 | `aksentti_A_011` | aksentti_A | veto 4: tuhto halkeaa, hän putoaa alemmas |
| 2:21,6 | `aksentti_B_039` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:21,6 | `korkea_isku_ehdokas_009` | korkea_isku_ehdokas | kanava |
| 2:22,3 | `aksentti_A_012` | aksentti_A | veto 5: laita antaa periksi, laudanpala ja roiske, vesi nousee veneeseen |
| 2:23,2 | `aksentti_B_040` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:23,4 | `dim_aalto_011` | dim_aalto | kamera kelluvaan lapaan |
| 2:25,1 | `aksentti_B_041` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:25,3 | `aksentti_B_042` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:25,8 | `aksentti_B_043` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:25,9 | `korkea_isku_ehdokas_010` | korkea_isku_ehdokas | kanava |
| 2:26,0 | `aksentti_B_044` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:26,5 | `aksentti_B_045` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:26,8 | `korkea_askel_013` | korkea_askel | kanava |
| 2:27,9 | `aksentti_B_046` | aksentti_B | hän on vedessä rannalla vetämässä venettä (kamera palaa) |
| 2:28,4 | `cresc_aalto_013` | cresc_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:28,6 | `aksentti_B_047` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:28,8 | `pizz_ehdokas_010` | pizz_ehdokas | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:29,1 | `cresc_kaari_003` | cresc_kaari | laaja rantakuva: maihinveto, sitten liike runollistuu |
| 2:29,4 | `aksentti_B_048` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:30,0 | `aksentti_B_049` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:30,1 | `aksentti_B_050` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:31,4 | `aksentti_B_051` | aksentti_B | vesi/kaislat (kanava orkesteri_aanekkyys) |
| 2:33,0 | `accelerando_004` | accelerando | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:34,1 | `cresc_aalto_014` | cresc_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:34,3 | `korkea_askel_014` | korkea_askel | kanava |
| 2:34,4 | `aksentti_A_013` | aksentti_A | hän pysähtyy ja katsoo ylös |
| 2:35,1 | `aksentti_A_014` | aksentti_A | häpeä kääntyy uhmaksi: leuka nousee |
| 2:36,0 | `dim_aalto_012` | dim_aalto | kanava orkesteri_aanekkyys: maan liike (vesi, tuuli) |
| 2:37,1 | `korkea_askel_015` | korkea_askel | lähikuva: polvillaan, avoin kämmen, airon palat vierekkäin |
| 2:41,4 | `aksentti_B_052` | aksentti_B | penkillä: hän keinuttaa kuulaa 3; lehdet nousevat lasissa |

## K07 · 2:42,0–3:08,9 · T2 kuula 3: tunturi ruskassa (I1)

**Musiikki:** päätösryhmä, Fis-duuri, osan ensimmäinen huippu (teema 5: ylpeys).  
**Lähde (vedos 1):** vanha k07 (tunturi, porot, huuto; Niko kehui huutoa) + kimalle (lehdet); kortti pois; I1 k11 penkki.  
**Kimalle:** ruskan lehdet.

**Koska** hän on suoristunut, hän nousee tunturin laelle ja täyttää kuvan ensimmäistä kertaa. Hän huutaa ylpeyttään, ja huuto särkee kuulan lasin (insertti: hiusviiva). Aurinko katoaa pudotuksessa. **Siksi** hänen voimansa on ensimmäistä kertaa osunut lasiin.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 2:44,5 | `korkea_askel_016` | korkea_askel | kanava: ruskan lehdet-virran korkeus seuraa melodiaa |
| 2:44,8 | `tasanne_011` | tasanne | nousu jatkuu: askel = integroitu orkesteri_aanekkyys |
| 2:45,5 | `matala_askel_009` | matala_askel | kanava: tokan virta (integroitu orkesteri_aanekkyys) |
| 2:48,3 | `aksentti_B_053` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 2:48,5 | `tremolo_ehdokas_002` | tremolo_ehdokas | kanava: tokan virta |
| 2:51,7 | `aksentti_B_054` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 2:51,8 | `korkea_askel_017` | korkea_askel | kanava: hengitys (korkea) |
| 2:52,6 | `aksentti_B_055` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 2:53,0 | `tasanne_ff_001` | tasanne_ff | hän astuu laen kalliolle ja seisoo vastavalossa |
| 2:55,2 | `korkea_isku_ehdokas_011` | korkea_isku_ehdokas | kanava: tuuli (ei omaa iskua) |
| 2:56,0 | `tremolo_ehdokas_003` | tremolo_ehdokas | kanava: tokan virta |
| 2:57,2 | `dim_aalto_013` | dim_aalto | huuto (ylpeys): hän täyttää kuvan; insertti I1: kuulan 3 lasiin syntyy hiusviiva |
| 2:57,8 | `aksentti_B_056` | aksentti_B | pieni liike: hile lasin läpi kääntyy valoon yhdessä kohdassa |
| 3:00,6 | `aksentti_B_057` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 3:01,0 | `tasanne_012` | tasanne | nousu jatkuu: askel = integroitu orkesteri_aanekkyys |
| 3:02,5 | `aksentti_B_058` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 3:03,9 | `aksentti_A_015` | aksentti_A | poro 1 pysähtyy ja nostaa päänsä häntä kohti |
| 3:04,6 | `aksentti_A_016` | aksentti_A | poro 2 nostaa päänsä |
| 3:05,3 | `aksentti_B_059` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 3:06,0 | `aksentti_B_060` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |
| 3:06,6 | `aksentti_A_017` | aksentti_A | poro 3 nostaa päänsä |
| 3:07,3 | `aksentti_B_061` | aksentti_B | kanava: tuuli pensaissa ja tukassa (orkesteri_aanekkyys) |

## K08 · 3:08,9–3:44,9 · T1 ravistuu → X7 → T0 hiljainen huone → X8

**Musiikki:** kehittelyn sauma: kymmenen subito-vaihtoa 35 s:ssa, fermaatti 3:42 (teema 6: mitä hänelle tehdään).  
**Lähde (vedos 1):** vanha k08 (yö, puuskat = nykäykset; kortti pois) + kimalle (hopea, pisarat); huone.js 219,93–226,16.  
**Kimalle:** hopeakimalle ja kelluvat pisarat.

**Koska** hän huusi lasia vasten, maailma vastaa: hänen oma maailmansa nykii jokaisella subito-iskulla, ja lopulta sade pysähtyy ilmaan. Kamera nousee ja kulkee lasin läpi ulos: hänen maailmansa on kuula hiljaisen huoneen hyllyllä (fermaatti = pidätetty henki). **Siksi** katsoja tietää sen, mitä hän ei tiedä: häntäkin ravistetaan. Hän näkee vain horisontissa lämpimän valon.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 3:08,9 | `pudotus_002` | pudotus | aurinko katoaa, varjot häviävät yhtä aikaa, lehdet jäävät leijumaan pimeässä |
| 3:09,0 | `fermaatti_011` | fermaatti | pito: tyven alkaa |
| 3:09,2 | `korkea_askel_018` | korkea_askel | kanava: tähtien tuike (kirkas) |
| 3:09,3 | `matala_askel_010` | matala_askel | rintama kulkee |
| 3:09,3 | `tauko_002` | tauko | rintama kulkee (tyhjä hetki) |
| 3:09,3 | `matala_pois_004` | matala_pois | rintama kulkee |
| 3:09,3 | `korkea_pois_003` | korkea_pois | rintama kulkee |
| 3:10,3 | `cresc_aalto_015` | cresc_aalto | kanava: tuuli voimistuu |
| 3:10,5 | `korkea_isku_ehdokas_012` | korkea_isku_ehdokas | kanava: tähtien tuike |
| 3:10,6 | `aksentti_A_018` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:10,6 | `korkea_askel_019` | korkea_askel | kanava: tähtien tuike (kirkas) |
| 3:10,6 | `subito_f_006` | subito_f | hänen huutonsa saa vastauksen: hänen oma maailmansa nykäisee, sade kallistuu sivulle |
| 3:11,5 | `tremolo_ehdokas_004` | tremolo_ehdokas | kanava: tuuli |
| 3:13,3 | `korkea_sisaan_004` | korkea_sisaan | kanava: tähdet |
| 3:13,4 | `subito_f_007` | subito_f | puuska 2: tukka lyö eteen (toinen suunta) |
| 3:13,6 | `aksentti_A_019` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:14,1 | `dim_aalto_014` | dim_aalto | kanava: tuuli heikkenee |
| 3:15,9 | `cresc_aalto_016` | cresc_aalto | kanava: tuuli voimistuu |
| 3:16,1 | `subito_f_008` | subito_f | puuska 3: lumijuova irtoaa kivestä |
| 3:16,2 | `pintarytmi_tiheys_004` | pintarytmi_tiheys | kanava: tuuli |
| 3:16,3 | `aksentti_A_020` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:18,9 | `korkea_isku_ehdokas_013` | korkea_isku_ehdokas | kanava: tähtien tuike |
| 3:19,1 | `aksentti_B_062` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:19,2 | `dim_aalto_015` | dim_aalto | kanava: tuuli heikkenee |
| 3:20,9 | `korkea_pois_004` | korkea_pois | rintama kulkee |
| 3:21,0 | `korkea_askel_020` | korkea_askel | kanava: tähtien tuike (kirkas) |
| 3:21,5 | `aksentti_B_063` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:22,1 | `subito_p_002` | subito_p | sade pysähtyy ilmaan: hänen maailmansa on ravistunut |
| 3:22,6 | `cresc_aalto_017` | cresc_aalto | kanava: tuuli voimistuu |
| 3:22,8 | `subito_f_009` | subito_f | puuska 4: vaivaiskoivu taipuu, lehdet irti |
| 3:22,8 | `aksentti_A_021` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:24,3 | `subito_f_010` | subito_f | puuska 5: askel horjahtaa (paino taakse) |
| 3:24,3 | `aksentti_A_022` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:25,1 | `korkea_askel_021` | korkea_askel | kanava: tähtien tuike (kirkas) |
| 3:25,2 | `aksentti_B_064` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:25,8 | `aksentti_B_065` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:25,8 | `pizz_ehdokas_011` | pizz_ehdokas | kanava: tuuli |
| 3:26,5 | `korkea_sisaan_005` | korkea_sisaan | kanava: tähdet |
| 3:26,5 | `aksentti_B_066` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:27,1 | `aksentti_B_067` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:27,8 | `aksentti_B_068` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:29,4 | `aksentti_B_069` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:29,5 | `subito_p_003` | subito_p | tyven: kuuntelee |
| 3:29,5 | `dim_aalto_016` | dim_aalto | kanava: tuuli heikkenee |
| 3:29,8 | `korkea_askel_022` | korkea_askel | kanava: tähtien tuike (kirkas) |
| 3:30,7 | `aksentti_B_070` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:30,8 | `pizz_ehdokas_012` | pizz_ehdokas | kanava: tuuli |
| 3:30,9 | `korkea_pois_005` | korkea_pois | rintama kulkee |
| 3:31,3 | `aksentti_B_071` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:31,3 | `pizz_ehdokas_013` | pizz_ehdokas | kanava: tuuli |
| 3:32,0 | `aksentti_B_072` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:32,1 | `pizz_ehdokas_014` | pizz_ehdokas | kanava: tuuli |
| 3:32,1 | `aksentti_B_073` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:32,4 | `cresc_aalto_018` | cresc_aalto | kanava: tuuli voimistuu |
| 3:32,6 | `subito_f_011` | subito_f | puuska 6: ruskanlehdet pyörteenä etualalla |
| 3:32,6 | `pintarytmi_tiheys_005` | pintarytmi_tiheys | kanava: tuuli |
| 3:32,7 | `aksentti_A_023` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:33,6 | `aksentti_B_074` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:34,2 | `aksentti_A_024` | aksentti_A | kanava: perustuuli (ei omaa iskua) |
| 3:34,7 | `subito_p_004` | subito_p | tyven; lähikuva: katse olan yli auringon suuntaan |
| 3:35,3 | `cresc_aalto_019` | cresc_aalto | kanava: tuuli voimistuu |
| 3:37,0 | `aksentti_B_075` | aksentti_B | kanava: perustuuli puissa ja pensaissa |
| 3:38,1 | `aksentti_B_076` | aksentti_B | pieni liike: hile lasin läpi kääntyy valoon yhdessä kohdassa |
| 3:38,3 | `aksentti_B_077` | aksentti_B | pieni liike: hile lasin läpi kääntyy valoon yhdessä kohdassa |
| 3:38,3 | `pizz_ehdokas_015` | pizz_ehdokas | yksi hiutale (hile lasin läpi) laskeutuu ja jää |
| 3:39,5 | `aksentti_A_025` | aksentti_A | yhden elementin isku (hänen askeleensa tai yksi esine); hile lasin läpi pöllähtää kosketuskohdasta |
| 3:39,7 | `dim_aalto_017` | dim_aalto | virtaus hidastuu, hile lasin läpi laskeutuu |
| 3:39,9 | `subito_p_005` | subito_p | kaikki hidastuu kerralla, hile lasin läpi jää leijumaan |
| 3:39,9 | `pudotus_003` | pudotus | valo putoaa kerralla (rakenteen raja) |
| 3:40,0 | `tremolo_ehdokas_005` | tremolo_ehdokas | pallon sisällä leijuvat pisarat värisee paikallaan |
| 3:42,5 | `korkea_askel_023` | korkea_askel | kanava: pallon sisällä leijuvat pisarat-virran korkeus seuraa melodiaa |
| 3:42,5 | `fermaatti_012` | fermaatti | T0 hiljainen huone: pysäkkipallo hyllyllä, sisällä pisarat leijuvat; ravistaja ei näy |
| 3:44,0 | `tempo_epavarma_005` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |

## K09 · 3:44,9–4:28,0 · T1 ravistunut: tie ja metsä

**Musiikki:** kaanon es-mollissa: teema pilkottuna, jäljitelmä; 4:06 jauhaa paikallaan.  
**Lähde (vedos 1):** vanha k09 (yömetsä) + kimalle (hopea, pisarat).  
**Kimalle:** hopeakimalle ja kelluvat pisarat.

**Koska** hän näki valon, hän lähtee kohti sitä. Joka askel toistuu kaikuna tahtia myöhemmin (kaanon). Musiikki jauhaa paikallaan, ja sama lamppu tulee vastaan kolmesti: valo ei lähene. **Siksi** hän jättää tien ja oikaisee metsän läpi.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 3:44,9 | `cresc_kaari_004` | cresc_kaari | pallon sisällä pisarat alkavat laskeutua (kaanonin ensimmäinen ääni); X8 sisään lasin läpi |
| 3:45,0 | `cresc_aalto_020` | cresc_aalto | virtaus kiihtyy, pallon sisällä leijuvat pisarat tihenee, valo kirkastuu hieman |
| 3:45,0 | `tremolo_ehdokas_006` | tremolo_ehdokas | pallon sisällä leijuvat pisarat värisee paikallaan |
| 3:48,2 | `fermaatti_013` | fermaatti | hänen ensimmäinen askeleensa kohti horisontin valoa |
| 3:48,3 | `aksentti_B_078` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 3:48,8 | `dim_aalto_018` | dim_aalto | kanava: kävely hidastuu |
| 3:51,6 | `korkea_askel_024` | korkea_askel | kanava: keilan kirkkaus (korkea) |
| 3:53,3 | `fermaatti_014` | fermaatti | pysähtyy; keila hiipuu ja palaa |
| 3:53,8 | `cresc_aalto_021` | cresc_aalto | kanava: kävely ja naavan heilunta (orkesteri_aanekkyys) |
| 3:54,0 | `aksentti_B_079` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 3:57,2 | `fermaatti_015` | fermaatti | pysähtyy; keila hiipuu ja palaa |
| 3:57,8 | `cresc_aalto_022` | cresc_aalto | kanava: kävely ja naavan heilunta (orkesteri_aanekkyys) |
| 3:59,1 | `korkea_askel_025` | korkea_askel | kanava: keilan kirkkaus (korkea) |
| 4:03,0 | `cresc_aalto_023` | cresc_aalto | kanava: kävely ja naavan heilunta (orkesteri_aanekkyys) |
| 4:03,4 | `aksentti_B_080` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:04,2 | `aksentti_B_081` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:04,6 | `aksentti_B_082` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:04,7 | `pizz_ehdokas_016` | pizz_ehdokas | kanava: pöly keilassa |
| 4:05,3 | `pintarytmi_tiheys_006` | pintarytmi_tiheys | kanava: kävely |
| 4:06,0 | `matala_sisaan_005` | matala_sisaan | kanava: kävely |
| 4:06,1 | `matala_askel_011` | matala_askel | kanava: kävely |
| 4:06,1 | `aksentti_B_083` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:07,2 | `korkea_sisaan_006` | korkea_sisaan | kanava: keilan kirkkaus (korkea) |
| 4:09,5 | `aksentti_B_084` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:09,7 | `dim_aalto_019` | dim_aalto | kanava: kävely hidastuu |
| 4:10,7 | `aksentti_B_085` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:11,3 | `aksentti_B_086` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:12,8 | `korkea_pois_006` | korkea_pois | kanava: keilan kirkkaus (korkea) |
| 4:13,2 | `pizz_ehdokas_017` | pizz_ehdokas | kanava: pöly keilassa |
| 4:13,3 | `pizz_ehdokas_018` | pizz_ehdokas | kanava: pöly keilassa |
| 4:13,5 | `korkea_askel_026` | korkea_askel | kanava: keilan kirkkaus (korkea) |
| 4:14,0 | `matala_askel_012` | matala_askel | kanava: kävely |
| 4:14,0 | `matala_pois_005` | matala_pois | kanava: kävely |
| 4:15,3 | `fermaatti_016` | fermaatti | pysähtyy; keila hiipuu ja palaa; puolikuva kasvoista lampun kajossa |
| 4:15,5 | `tremolo_ehdokas_007` | tremolo_ehdokas | kanava: naavan heilunta |
| 4:16,4 | `cresc_aalto_024` | cresc_aalto | kanava: kävely ja naavan heilunta (orkesteri_aanekkyys) |
| 4:17,7 | `matala_askel_013` | matala_askel | kanava: kävely |
| 4:17,8 | `aksentti_B_087` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:18,0 | `matala_sisaan_006` | matala_sisaan | kanava: kävely |
| 4:18,3 | `korkea_askel_027` | korkea_askel | kanava: keilan kirkkaus (korkea) |
| 4:19,0 | `pizz_ehdokas_019` | pizz_ehdokas | kanava: pöly keilassa |
| 4:19,1 | `aksentti_A_026` | aksentti_A | koska tie ei vie valoon, hän astuu tieltä metsään |
| 4:19,8 | `korkea_sisaan_007` | korkea_sisaan | kanava: keilan kirkkaus (korkea) |
| 4:21,4 | `dim_aalto_020` | dim_aalto | kanava: kävely hidastuu |
| 4:21,6 | `korkea_pois_007` | korkea_pois | kanava: keilan kirkkaus (korkea) |
| 4:22,3 | `aksentti_B_088` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:23,0 | `aksentti_B_089` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:23,5 | `pizz_ehdokas_020` | pizz_ehdokas | kanava: pöly keilassa |
| 4:23,6 | `aksentti_B_090` | aksentti_B | kävely loppuu kaatuneen rungon eteen, tarttuu siihen; keila laskee runkoon |
| 4:24,3 | `aksentti_B_091` | aksentti_B | ote rungosta (kädet rungolla), jännite kasvaa |
| 4:24,5 | `tremolo_ehdokas_008` | tremolo_ehdokas | kanava: naavan heilunta |
| 4:24,9 | `aksentti_A_027` | aksentti_A | toinen raskas askel metsään |
| 4:24,9 | `pizz_ehdokas_021` | pizz_ehdokas | kanava: pöly keilassa |
| 4:25,0 | `tempo_epavarma_006` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 4:25,2 | `korkea_askel_028` | korkea_askel | kanava: keilan kirkkaus (korkea) |
| 4:25,6 | `fermaatti_017` | fermaatti | päästää irti: palat putoavat (0.7 s) |
| 4:25,7 | `matala_pois_006` | matala_pois | kanava: kävely |
| 4:25,7 | `matala_askel_014` | matala_askel | kanava: kävely |
| 4:26,9 | `aksentti_B_092` | aksentti_B | keila kääntyy seuraavaan runkoon (pieni käänne) |
| 4:27,2 | `fermaatti_018` | fermaatti | kädet laskeutuvat, seisoo |

## K10 · 4:28,0–5:02,2 · T1 ravistunut: suo

**Musiikki:** kaanon Fis-urkupisteellä: ylpeyden sävel on nyt molli.  
**Lähde (vedos 1):** vanha k10 (pitkospuut, peilikuva; Niko: toimii) + kimalle.  
**Kimalle:** hopeakimalle ja kelluvat pisarat.

**Koska** hän oikaisi, hän joutuu suolle. Pitkospuut painuvat joka fermaatissa, mutta hän pysyy pystyssä. **Siksi** hän pääsee yli, mutta suon takana on sama asfaltti.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 4:28,0 | `cresc_aalto_025` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 4:28,0 | `cresc_kaari_005` | cresc_kaari | suo alkaa (ei korttireunusta): eteneminen-integraali käynnistyy |
| 4:28,1 | `pintarytmi_tiheys_007` | pintarytmi_tiheys | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 4:28,2 | `aksentti_B_093` | aksentti_B | kamera nousee kuusten latvojen ohi suolle |
| 4:30,7 | `fermaatti_019` | fermaatti | seisoo liikkumatta, katse lankussa |
| 4:30,7 | `subito_f_012` | subito_f | lankku 1 halkeaa, musta vesi nousee raosta, horjahdus taakse |
| 4:30,7 | `korkea_askel_029` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:30,8 | `aksentti_A_028` | aksentti_A | (sama isku kuin subito_f_012: lankku 1) |
| 4:31,1 | `matala_askel_015` | matala_askel | orkesterikanava: maan liike (vesi, tuuli) |
| 4:31,9 | `subito_f_013` | subito_f | lankku 2 keikahtaa pituusakselilla, vesi nousee, horjahdus eteen |
| 4:32,0 | `aksentti_A_029` | aksentti_A | (sama isku kuin subito_f_013: lankku 2) |
| 4:32,3 | `korkea_sisaan_008` | korkea_sisaan | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:33,1 | `matala_sisaan_007` | matala_sisaan | orkesterikanava: maan liike (vesi, tuuli) |
| 4:34,4 | `aksentti_B_094` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:34,6 | `dim_aalto_021` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 4:35,6 | `fermaatti_020` | fermaatti | seisoo liikkumatta, kädet levällään |
| 4:35,8 | `subito_p_006` | subito_p | tuuli ja vesi tyyntyvät (orkesterikanava) |
| 4:36,4 | `cresc_aalto_026` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 4:36,5 | `subito_f_014` | subito_f | lankku 3 uppoaa, vesi kannen yli; kamera alkaa ajaa puolikuvaan |
| 4:37,0 | `aksentti_B_095` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:37,0 | `tasanne_013` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 4:38,4 | `matala_pois_007` | matala_pois | orkesterikanava: maan liike (vesi, tuuli) |
| 4:38,7 | `aksentti_B_096` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:40,2 | `aksentti_B_097` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:40,5 | `fermaatti_021` | fermaatti | PUOLIKUVA kasvoista, seisoo ja kuuntelee |
| 4:40,8 | `aksentti_B_098` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:41,4 | `matala_sisaan_008` | matala_sisaan | orkesterikanava: maan liike (vesi, tuuli) |
| 4:41,8 | `korkea_isku_ehdokas_014` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:42,1 | `dim_aalto_022` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 4:42,9 | `fermaatti_022` | fermaatti | puolikuva; loppuessa kamera laskee lankkujen tasalle |
| 4:43,0 | `ritardando_004` | ritardando | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 4:44,2 | `cresc_aalto_027` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 4:45,5 | `aksentti_B_099` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:46,6 | `subito_f_015` | subito_f | lankku 4 ponnahtaa (kaukopää ylös), horjahdus taakse |
| 4:46,6 | `korkea_askel_030` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:46,8 | `aksentti_A_030` | aksentti_A | (sama isku kuin subito_f_015: lankku 4) |
| 4:48,1 | `aksentti_B_100` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:49,2 | `dim_aalto_023` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 4:49,3 | `korkea_askel_031` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:49,7 | `matala_pois_008` | matala_pois | orkesterikanava: maan liike (vesi, tuuli) |
| 4:50,5 | `korkea_pois_008` | korkea_pois | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:51,0 | `tasanne_014` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 4:51,8 | `korkea_sisaan_009` | korkea_sisaan | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:51,8 | `korkea_askel_032` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:53,8 | `matala_sisaan_009` | matala_sisaan | orkesterikanava: maan liike (vesi, tuuli) |
| 4:54,3 | `aksentti_B_101` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:54,5 | `aksentti_B_102` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:54,7 | `dim_aalto_024` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 4:56,3 | `korkea_askel_033` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:56,3 | `matala_pois_009` | matala_pois | orkesterikanava: maan liike (vesi, tuuli) |
| 4:56,4 | `subito_p_007` | subito_p | tuuli ja vesi tyyntyvät (orkesterikanava) |
| 4:56,6 | `korkea_pois_009` | korkea_pois | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:56,6 | `fermaatti_023` | fermaatti | seisoo liikkumatta, kuuntelee kantaako seuraava |
| 4:57,1 | `cresc_aalto_028` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 4:57,4 | `subito_f_016` | subito_f | lankku 5 katkeaa keskeltä V:ksi, vesi nousee |
| 4:57,7 | `aksentti_A_031` | aksentti_A | (sama isku kuin subito_f_016: lankku 5) |
| 4:57,8 | `matala_askel_016` | matala_askel | orkesterikanava: maan liike (vesi, tuuli) |
| 4:57,9 | `korkea_sisaan_010` | korkea_sisaan | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:57,9 | `matala_sisaan_010` | matala_sisaan | orkesterikanava: maan liike (vesi, tuuli) |
| 4:58,2 | `aksentti_B_103` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:58,2 | `korkea_askel_034` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 4:58,9 | `aksentti_B_104` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 4:59,4 | `aksentti_B_105` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:00,0 | `accelerando_005` | accelerando | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 5:01,4 | `aksentti_B_106` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:01,7 | `korkea_isku_ehdokas_015` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:01,7 | `subito_f_017` | subito_f | lankku 6 irtoaa ja lähtee kellumaan |
| 5:01,8 | `aksentti_A_032` | aksentti_A | raskas askel asfaltille: suo päättyy tiehen |

## K11 · 5:02,2–5:28,9 · T1 ravistunut: pysäkki (silmukka)

**Musiikki:** pääteema hitaana pianissimona c-mollissa (sankari ja näkijä).  
**Lähde (vedos 1):** vanha k11 (pysäkki v5, lampun kartio) + kimalle; kortti pois, kuulat penkillä.  
**Kimalle:** hopeakimalle ja kelluvat pisarat.

**Koska** asfaltti vei takaisin, hän on samalla pysäkillä kuin alussa: hän on kiertänyt ympyrän. Hän katsoo kuulia, auto ajaa ohi, hän istuu ja nousee. **Siksi** jäljellä on vain yksi suunta: järvi.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 5:02,2 | `dim_aalto_025` | dim_aalto | sama pysäkki (k11), sama kuva kuin alussa: hän on kiertänyt ympyrän (ei reunusta) |
| 5:02,6 | `matala_askel_017` | matala_askel | kamera menee sisään, pitkä polttoväli häneen kävellessä |
| 5:03,0 | `subito_p_008` | subito_p | tuuli ja vesi tyyntyvät (orkesterikanava) |
| 5:03,0 | `subito_p_009` | subito_p | tuuli ja vesi tyyntyvät (orkesterikanava) |
| 5:03,3 | `korkea_askel_035` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 5:03,6 | `matala_pois_010` | matala_pois | orkesterikanava: maan liike (vesi, tuuli) |
| 5:03,8 | `korkea_pois_010` | korkea_pois | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 5:04,2 | `cresc_aalto_029` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 5:04,7 | `aksentti_B_107` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:04,8 | `tasanne_015` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 5:05,0 | `korkea_sisaan_011` | korkea_sisaan | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 5:06,0 | `tremolo_ehdokas_009` | tremolo_ehdokas | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 5:07,5 | `cresc_kaari_006` | cresc_kaari | kamera vetäytyy: tila kasvaa valtavaksi |
| 5:08,0 | `ritardando_005` | ritardando | askel hidastuu, hän istuu katokseen; kamera ajaa lähikuvaan |
| 5:09,1 | `cresc_aalto_030` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 5:09,5 | `aksentti_B_108` | aksentti_B | hän katsoo penkin kuulia lampun valossa |
| 5:10,5 | `tasanne_016` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 5:11,6 | `matala_askel_018` | matala_askel | LÄHIKUVA: kasvot, leuka tiukkana |
| 5:11,7 | `aksentti_B_109` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:12,0 | `matala_sisaan_011` | matala_sisaan | kamera väljenee keskikuvaan (bussi tulossa) |
| 5:13,8 | `aksentti_A_033` | aksentti_A | matala isku: auto ajaa kameran ja hänen välistä; jokainen hiutale välähtää valokiilassa |
| 5:15,0 | `aksentti_B_110` | aksentti_B | katse laskee kuulista |
| 5:17,0 | `dim_aalto_026` | dim_aalto | hän istuu kuulien viereen, nousee ja lähtee ainoaan suuntaan, jota ei ole yrittänyt: järvelle |
| 5:20,5 | `aksentti_B_111` | aksentti_B | kävelee tietä pois, ei käänny; kamera vetäytyy laajaksi |
| 5:23,4 | `cresc_aalto_031` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 5:24,2 | `tasanne_017` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 5:25,9 | `matala_pois_011` | matala_pois | orkesterikanava: maan liike (vesi, tuuli) |

## K12 · 5:28,9–6:28,0 · T1 ravistunut: järvi → X9 → T0

**Musiikki:** C:n dominantti, 46 tahdin G-urkupiste, kehittelyn suurin jännite; laskevat juoksutukset = siivet.  
**Lähde (vedos 1):** vanha k12 (joutsenet; Niko: upea) + kimalle; huone.js 385,68–.  
**Kimalle:** hopeakimalle ja kelluvat pisarat.

**Koska** järvi on viimeinen suunta, hän menee rantaan. Joutsenet nousevat ja lentävät kohti valoa; hän juoksee perässä, ja seitsemäs nousee hänen edestään (kamera lentää sen mukana). Joutsen lyö lasiin: ulkoa nähtynä pallo keinahtaa hyllyllä. **Siksi** rajan läpi ei pääse lentämälläkään, ja ravistus loppuu.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 5:28,9 | `matala_sisaan_012` | matala_sisaan | leikkaus järvelle (ei reunusta) |
| 5:29,4 | `aksentti_B_112` | aksentti_B | kamera menee sisään, matalalla hänen perässään |
| 5:32,0 | `tasanne_018` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 5:34,3 | `aksentti_B_113` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:36,9 | `dim_aalto_027` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 5:40,7 | `aksentti_B_114` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:41,5 | `tasanne_019` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 5:42,6 | `cresc_aalto_032` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 5:43,4 | `aksentti_B_115` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:46,1 | `aksentti_B_116` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:48,0 | `accelerando_006` | accelerando | joutsenet alkavat juosta veden pintaa; hän juoksee kädet levällään |
| 5:53,4 | `aksentti_B_117` | aksentti_B | parvi 1 nousee |
| 5:55,3 | `korkea_askel_036` | korkea_askel | kamera ajaa puolikuvaan |
| 5:55,3 | `aksentti_B_118` | aksentti_B | parvi 2 nousee |
| 5:56,5 | `aksentti_B_119` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 5:57,3 | `aksentti_B_120` | aksentti_B | parvi 3 nousee |
| 5:57,4 | `dim_aalto_028` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 5:57,7 | `fermaatti_024` | fermaatti | PUOLIKUVA ylöspäin katsoen, parvi menee yli |
| 5:58,1 | `korkea_askel_037` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:00,1 | `aksentti_B_121` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:00,6 | `cresc_aalto_033` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 6:00,8 | `aksentti_B_122` | aksentti_B | parvi 4 nousee |
| 6:02,6 | `sisaantulo_005` | sisaantulo | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 6:02,6 | `korkea_askel_038` | korkea_askel | parvi 5 nousee |
| 6:02,6 | `korkea_isku_ehdokas_016` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:03,7 | `aksentti_B_123` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:04,8 | `aksentti_B_124` | aksentti_B | parvi 6 nousee |
| 6:04,9 | `dim_aalto_029` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 6:05,3 | `korkea_askel_039` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:05,4 | `subito_p_010` | subito_p | tuuli ja vesi tyyntyvät (orkesterikanava) |
| 6:06,2 | `matala_askel_019` | matala_askel | orkesterikanava: maan liike (vesi, tuuli) |
| 6:06,8 | `cresc_aalto_034` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 6:08,2 | `pintarytmi_tiheys_008` | pintarytmi_tiheys | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 6:09,9 | `aksentti_B_125` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:10,6 | `matala_askel_020` | matala_askel | parvi 7 nousee |
| 6:11,2 | `korkea_askel_040` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:12,8 | `tasanne_ff_002` | tasanne_ff | kamera laajassa kuvassa; viimeiset viisi lammella |
| 6:12,8 | `aksentti_B_126` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:13,4 | `aksentti_B_127` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:13,4 | `korkea_isku_ehdokas_017` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:14,7 | `subito_f_018` | subito_f | tuuli voimistuu (orkesterikanava) |
| 6:14,9 | `aksentti_A_034` | aksentti_A | seitsemäs joutsen nousee hänen edestään; kamera lentää sen mukana (hänen halunsa) |
| 6:15,4 | `fermaatti_025` | fermaatti | pysähtyy, kuuntelee |
| 6:16,2 | `dim_aalto_030` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 6:16,2 | `dim_kaari_001` | dim_kaari | orkesterikanava tyyntyy |
| 6:17,2 | `fermaatti_026` | fermaatti | pysähtyy, kuuntelee |
| 6:17,4 | `aksentti_A_035` | aksentti_A | joutsen 2 nousee, roiske |
| 6:17,4 | `korkea_isku_ehdokas_018` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:18,6 | `korkea_isku_ehdokas_019` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:18,7 | `aksentti_A_036` | aksentti_A | joutsen 3 nousee, roiske |
| 6:21,1 | `korkea_isku_ehdokas_020` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:22,0 | `tempo_epavarma_007` | tempo_epavarma | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 6:22,1 | `aksentti_A_037` | aksentti_A | joutsen 4 nousee, roiske |
| 6:22,2 | `korkea_isku_ehdokas_021` | korkea_isku_ehdokas | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:24,5 | `aksentti_B_128` | aksentti_B | orkesterikanava: tuuli, sara ja vesi (ei omaa iskua) |
| 6:25,4 | `cresc_aalto_035` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 6:25,7 | `aksentti_A_038` | aksentti_A | joutsen kääntyy kohti valoa; leikkaus T0: pallo esineenä, joutsen lentää pallon sisällä |
| 6:25,7 | `korkea_isku_ehdokas_022` | korkea_isku_ehdokas | yksi kirkas välähdys: pallon sisällä leijuvat pisarat kääntyy valoon |
| 6:28,0 | `korkea_askel_041` | korkea_askel | kanava: pallon sisällä leijuvat pisarat-virran korkeus seuraa melodiaa |

## K13 · 6:28,0–6:55,1 · T0 → X10 → T1 asettunut: järvi

**Musiikki:** E-duurisointu pizzicatoin, pääteema duurissa (teema 7: Sibeliuksen alkuperäinen onnellinen idea).  
**Lähde (vedos 1):** huone.js –393,1; sitten vanha k13 (ensilumi, hiutale kämmenelle) + asettuva hile; kortti pois.  
**Kimalle:** asettuva hile ja ensilumi.

**Koska** ravistus loppui, kaikki asettuu ensimmäistä kertaa. Ensilunta: jokainen pizzicato on hiutale. Hän lakkaa yrittämästä, ja hiutale jää kämmenelle. **Siksi** näemme sen, mitä hän olisi voinut olla, mutta musiikki jatkaa nousuaan alla.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 6:28,0 | `aksentti_A_039` | aksentti_A | R8: joutsen lyö pallon sisäpintaan; hylly tärähtää, pallo keinahtaa jalustallaan, lasi kestää |
| 6:28,0 | `korkea_isku_ehdokas_023` | korkea_isku_ehdokas | yksi kirkas välähdys: pallon sisällä leijuvat pisarat kääntyy valoon |
| 6:28,1 | `fermaatti_027` | fermaatti | ravistus loppuu ensimmäistä kertaa: kaikki hidastuu ja asettuu; X10 sisään |
| 6:29,3 | `korkea_askel_042` | korkea_askel | kanava: pallon sisällä leijuvat pisarat-virran korkeus seuraa melodiaa |
| 6:29,5 | `parina_ehdokas_004` | parina_ehdokas | hento värinä valossa |
| 6:33,6 | `korkea_pois_011` | korkea_pois | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:36,5 | `tasanne_020` | tasanne | kämmen ojennettu; kamera ajaa lähikuvaan |
| 6:38,2 | `fermaatti_028` | fermaatti | LÄHIKUVA: hän nostaa kämmenen; hiutale laskeutuu ja jää (mitä hän olisi voinut olla) |
| 6:38,9 | `aksentti_B_129` | aksentti_B | hiutale osuu veteen renkaaksi (pizzicato) |
| 6:40,0 | `tempo_epavarma_008` | tempo_epavarma | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 6:40,3 | `aksentti_B_130` | aksentti_B | hiutale osuu veteen renkaaksi (pizzicato) |
| 6:42,5 | `cresc_kaari_007` | cresc_kaari | orkesterikanava (tuuli, eteneminen) |
| 6:44,6 | `cresc_aalto_036` | cresc_aalto | orkesterikanava: tuuli/sara/vesi kasvaa |
| 6:44,9 | `aksentti_B_131` | aksentti_B | hiutale osuu veteen renkaaksi (pizzicato) |
| 6:45,7 | `aksentti_A_040` | aksentti_A | pääteema duurissa: horisontin hehku täyttää taivaan |
| 6:45,8 | `korkea_askel_043` | korkea_askel | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:45,9 | `subito_f_019` | subito_f | hän seisoo hiljaa, hiutale kämmenellä |
| 6:46,1 | `korkea_sisaan_012` | korkea_sisaan | korkea kaista: hänen hengityksensä/eleensä (kanava) |
| 6:47,0 | `aksentti_B_132` | aksentti_B | hiutale osuu veteen renkaaksi (pizzicato) |
| 6:47,0 | `accelerando_007` | accelerando | orkesterikanava (eteneminen, räntä/lumi/sara) |
| 6:47,7 | `dim_aalto_031` | dim_aalto | orkesterikanava: tuuli/vesi tyyntyy |
| 6:48,2 | `tasanne_021` | tasanne | orkesterikanava tasainen (tuuli, vesi) |
| 6:51,5 | `aksentti_B_133` | aksentti_B | hiutale osuu veteen renkaaksi (pizzicato) |
| 6:54,8 | `matala_askel_021` | matala_askel | orkesterikanava: maan liike (vesi, tuuli) |

## K14 · 6:55,1–7:17,8 · T1 penkki → X11 → T2 kuula 1: harju talvella

**Musiikki:** "väärä alku": alun matala jousi palaa, teema oikeassa sävellajissa väärällä asteella.  
**Lähde (vedos 1):** penkki-insertti k11 (katoksen penkki) 415,11–424,9; sitten vanha k14 (jää) + kimalle (lumi).  
**Kimalle:** lumi.

**Koska** rauha ei kestänyt (hiutale on sulanut), hän palaa penkille ja päättää hakea paikat takaisin väkisin. Hän ravistaa kuulaa 1 kovempaa kuin ennen. **Siksi** kuulan sisällä on talvi: paikka on muuttunut, kun hän oli poissa.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 6:55,1 | `subito_f_020` | subito_f | leikkaus penkille: räntä, LED; hiutale on sulanut kämmeneltä |
| 6:55,1 | `matala_pois_012` | matala_pois | sama hetki: kylmä penkkikuva |
| 6:55,4 | `aksentti_A_041` | aksentti_A | hän katsoo kämmentään ja sitten kuulia |
| 6:55,6 | `dim_aalto_032` | dim_aalto | sade harvenee, kuulan hile laskeutuu |
| 6:57,7 | `aksentti_B_134` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 6:58,0 | `ritardando_006` | ritardando | leuka laskee, ilme kovenee: hän on päättänyt hakea paikat takaisin väkisin |
| 7:00,4 | `aksentti_B_135` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 7:02,0 | `aksentti_B_136` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 7:03,0 | `cresc_aalto_037` | cresc_aalto | hän nostaa kuulan 1 lampun valoon ja keinuttaa kovempaa kuin ennen |
| 7:03,3 | `aksentti_B_137` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 7:03,8 | `pizz_ehdokas_022` | pizz_ehdokas | yksi pisara putoaa lätäkköön: yksi rengas |
| 7:03,9 | `aksentti_A_042` | aksentti_A | R9: lasin läpi; kuulassa on talvi |
| 7:05,2 | `korkea_isku_ehdokas_024` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |
| 7:05,5 | `aksentti_B_138` | aksentti_B | ei omaa tapahtumaa (kanava) |
| 7:07,0 | `cresc_aalto_038` | cresc_aalto | musta maininki 1 horisontista rantaan paisutuksen keston aikana |
| 7:07,1 | `matala_askel_022` | matala_askel | maininki 1 kulkee (sama paisutus) |
| 7:07,3 | `matala_sisaan_013` | matala_sisaan | maininki 1 kulkee (sama paisutus) |
| 7:07,5 | `aksentti_B_139` | aksentti_B | kaislat taipuvat maininkin saapuessa |
| 7:08,0 | `aksentti_B_140` | aksentti_B | kaislat / tuuli (kanava) |
| 7:08,6 | `aksentti_B_141` | aksentti_B | kaislat / tuuli (kanava) |
| 7:09,3 | `aksentti_B_142` | aksentti_B | kaislat / tuuli (kanava) |
| 7:09,6 | `dim_aalto_033` | dim_aalto | veden viivat lyhenevät (taso) |
| 7:11,3 | `korkea_askel_044` | korkea_askel | hiljenee: lumisade hidastuu (kanava) |
| 7:11,3 | `subito_p_011` | subito_p | tyven: hiutaleet hidastuvat (integroitu kanava) |
| 7:11,4 | `korkea_pois_012` | korkea_pois | sama tyven |
| 7:11,7 | `matala_askel_023` | matala_askel | sama tyven |
| 7:12,0 | `cresc_aalto_039` | cresc_aalto | musta maininki 2 horisontista rantaan paisutuksen keston aikana |
| 7:12,3 | `aksentti_B_143` | aksentti_B | maininki 2 kulkee |
| 7:13,2 | `korkea_sisaan_013` | korkea_sisaan | hän laiturin päässä selin (kamera reitin lopussa) |
| 7:13,3 | `korkea_askel_045` | korkea_askel | hänen päänsä kääntyy: profiili (0.5 s) |
| 7:14,2 | `aksentti_B_144` | aksentti_B | takki ja tukka tuulessa (kanava) |
| 7:14,9 | `matala_askel_024` | matala_askel | kamera pysähtyy (reitin loppu t11) |
| 7:15,0 | `aksentti_B_145` | aksentti_B | takki ja tukka tuulessa (kanava) |
| 7:15,2 | `tasanne_022` | tasanne | tasainen tuuli hahmossa ja vedessä |

## K15 · 7:17,8–8:04,0 · T2 harju talvella → T1 penkki

**Musiikki:** kertaus: pääteema tuttina, sama soitinnus kuin alussa mutta kovempana (teema 8: kovettunut).  
**Lähde (vedos 1):** vanha k15 (talvi; Niko kehui kävelyä) + kimalle (lumi); penkki-insertti k11 (katoksen penkki) 480,68–483,28.  
**Kimalle:** lumi.

**Koska** hän tuli väkisin, hän kahlaa hangessa siellä, missä ennen pyöräili. Huipussa hän polkaisee, ja pilvi repeää. **Siksi** väkisin saatu valo ei lämmitä, ja hän vaihtaa kuulaan 2.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 7:17,8 | `aksentti_B_146` | aksentti_B | kova leikkaus talviharjulle: sama kuva kuin kesällä, jäässä |
| 7:17,9 | `korkea_askel_046` | korkea_askel | hän laiturin päässä |
| 7:18,0 | `aksentti_B_147` | aksentti_B | kanava: lumipyry |
| 7:18,1 | `dim_aalto_034` | dim_aalto | lumiviirut jäällä lyhenevät (taso) |
| 7:21,0 | `accelerando_008` | accelerando | pyry kiihtyy: hiutaleiden nopeus integroidusta orkesteri_aanekkyydestä |
| 7:27,0 | `korkea_askel_047` | korkea_askel | 1b nousu päättyy, 1c lasku alkaa (paateema_hyppy_4.loppu) |
| 7:28,0 | `cresc_aalto_040` | cresc_aalto | tuuli kasvaa: takki, tukka ja huivi (kanava) |
| 7:28,2 | `korkea_askel_048` | korkea_askel | sama hetki kuin pyry |
| 7:28,2 | `aksentti_A_043` | aksentti_A | raskas askel hangessa siellä, missä hän ennen pyöräili |
| 7:28,3 | `korkea_isku_ehdokas_025` | korkea_isku_ehdokas | sama puuska |
| 7:28,8 | `tasanne_023` | tasanne | 1c pitkä lasku (leuka lukossa) tasanteen loppuun asti |
| 7:29,0 | `aksentti_B_148` | aksentti_B | lumipyry (kanava) |
| 7:29,3 | `aksentti_B_149` | aksentti_B | lumipyry (kanava) |
| 7:35,5 | `aksentti_B_150` | aksentti_B | lumipyry (kanava) |
| 7:36,8 | `aksentti_B_151` | aksentti_B | lumipyry (kanava) |
| 7:36,9 | `korkea_isku_ehdokas_026` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |
| 7:37,2 | `tasanne_024` | tasanne | kamera ajaa puolikuvaan (1c:n jälkeen) |
| 7:37,5 | `korkea_isku_ehdokas_027` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |
| 7:37,7 | `dim_aalto_035` | dim_aalto | lumiviirut lyhenevät (taso) |
| 7:38,2 | `aksentti_B_152` | aksentti_B | lumipyry (kanava) |
| 7:40,8 | `aksentti_B_153` | aksentti_B | lumipyry (kanava) |
| 7:44,3 | `cresc_aalto_041` | cresc_aalto | puolikuva saavutettu; hidas lähestyminen |
| 7:44,6 | `korkea_isku_ehdokas_028` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |
| 7:45,2 | `korkea_askel_049` | korkea_askel | tuuli hahmossa (kanava) |
| 7:45,4 | `aksentti_B_154` | aksentti_B | lumipyry (kanava) |
| 7:45,8 | `aksentti_B_155` | aksentti_B | lumipyry (kanava) |
| 7:46,6 | `aksentti_B_156` | aksentti_B | lumipyry (kanava) |
| 7:46,8 | `tasanne_ff_003` | tasanne_ff | hän pysähtyy leveään asentoon, katse suoraan eteen |
| 7:47,4 | `korkea_isku_ehdokas_029` | korkea_isku_ehdokas | sama hetki kuin jään halkeama |
| 7:47,5 | `aksentti_A_044` | aksentti_A | polkaisu: lumi nousee renkaana jaloista, pilvi repeää, valonkeila osuu hankeen (väkisin saatu valo) |
| 7:48,9 | `dim_kaari_002` | dim_kaari | pyry ja viirut rauhoittuvat (kanava) |
| 7:52,1 | `aksentti_A_045` | aksentti_A | pyry sulkee vastarannan: lumiverho nousee 2.5 s |
| 7:52,2 | `korkea_isku_ehdokas_030` | korkea_isku_ehdokas | sama hetki kuin verho |
| 7:54,8 | `korkea_isku_ehdokas_031` | korkea_isku_ehdokas | ei omaa tapahtumaa (kanava) |

## K16 · 8:04,0–8:56,5 · T2 kuula 2: sauna talvella → T1 penkki

**Musiikki:** sivuteema jousilla e-mollissa (ei enää yksityinen), 79 s paisutus alkaa.  
**Lähde (vedos 1):** vanha k16 (talvisauna) + kimalle (lumi, kipinät); penkki-insertti k11 (katoksen penkki) 532,1–536,5.  
**Kimalle:** lumi, huurre ja kipinät.

**Koska** hän palasi, lumen alla ovat ne halot, jotka hän kaatoi. Hän sytyttää tulen ja laulaa, ja tuli kasvaa paisutuksen mukana. Vastaranta on yhä pimeä. **Siksi** hän lähtee korkeimmalle paikalle, jossa hänet kuultaisiin.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 8:06,1 | `aksentti_B_157` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:07,9 | `aksentti_B_158` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:08,8 | `korkea_askel_050` | korkea_askel | kanavapohjainen: kiilto ja lumi/kaislat |
| 8:09,2 | `cresc_aalto_042` | cresc_aalto | kamera lähtee reunuksesta sisään (häivytys 2.2 s) |
| 8:09,5 | `cresc_kaari_008` | cresc_kaari | eteneminen/lumi kiihtyvät (integroitu kanava) |
| 8:10,4 | `matala_pois_013` | matala_pois | kanavapohjainen: vesi laantuu (S.voima orkesteri_aanekkyys) |
| 8:10,8 | `aksentti_B_159` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:12,1 | `aksentti_B_160` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:13,3 | `korkea_pois_013` | korkea_pois | kanavapohjainen: kiilto himmenee |
| 8:13,4 | `korkea_askel_051` | korkea_askel | kanavapohjainen: kiilto ja lumi/kaislat |
| 8:14,0 | `cresc_aalto_043` | cresc_aalto | tuuli ja vesi kasvavat (S.pehmea taso 0.6/2.5), kaislat taipuvat |
| 8:15,4 | `matala_sisaan_014` | matala_sisaan | kanavapohjainen: vesi ja savu vahvistuvat |
| 8:17,4 | `aksentti_B_161` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:18,2 | `fermaatti_029` | fermaatti | uloshengitys, höyry pilvenä |
| 8:18,7 | `cresc_aalto_044` | cresc_aalto | tuuli ja vesi kasvavat (S.pehmea taso 0.6/2.5), kaislat taipuvat |
| 8:21,0 | `tasanne_025` | tasanne | kamera pysähtyy lähikuvaan (eteneminen päättyy) |
| 8:21,1 | `fermaatti_030` | fermaatti | toinen uloshengitys |
| 8:21,6 | `aksentti_B_162` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:23,2 | `fermaatti_031` | fermaatti | kolmas uloshengitys |
| 8:26,0 | `ritardando_007` | ritardando | piipusta nousee ensimmäinen ohut savu (+0..4 s), ikkunaan syttyy lämmin valo (+2..6 s) |
| 8:27,3 | `aksentti_B_163` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:28,0 | `cresc_aalto_045` | cresc_aalto | tuuli ja vesi kasvavat (S.pehmea taso 0.6/2.5), kaislat taipuvat |
| 8:28,4 | `aksentti_B_164` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:29,0 | `tasanne_026` | tasanne | tasainen taso: vesi ja savu tasaisia |
| 8:31,8 | `korkea_sisaan_014` | korkea_sisaan | kanavapohjainen: kiilto kirkastuu |
| 8:33,4 | `korkea_pois_014` | korkea_pois | kanavapohjainen: kiilto himmenee |
| 8:35,4 | `aksentti_B_165` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:35,4 | `matala_pois_014` | matala_pois | kanavapohjainen: vesi laantuu (S.voima orkesteri_aanekkyys) |
| 8:35,7 | `korkea_sisaan_015` | korkea_sisaan | kanavapohjainen: kiilto kirkastuu |
| 8:35,8 | `korkea_askel_052` | korkea_askel | kanavapohjainen: kiilto ja lumi/kaislat |
| 8:36,4 | `aksentti_B_166` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:37,5 | `matala_sisaan_015` | matala_sisaan | kanavapohjainen: vesi ja savu vahvistuvat |
| 8:37,8 | `aksentti_B_167` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:42,4 | `aksentti_B_168` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:42,8 | `tasanne_027` | tasanne | kämmenet tulta päin; vastaranta yhä pimeä |
| 8:43,0 | `tremolo_ehdokas_010` | tremolo_ehdokas | lumi värisee paikallaan |
| 8:43,3 | `aksentti_B_169` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:46,3 | `aksentti_B_170` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:49,5 | `aksentti_B_171` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:50,1 | `aksentti_B_172` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:50,5 | `tasanne_028` | tasanne | kamera vetäytyy taakse laajaksi: savu ja ikkunan valo näkyviin |
| 8:50,8 | `aksentti_B_173` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:51,0 | `matala_askel_025` | matala_askel | kanavapohjainen: veden vauhti |
| 8:51,7 | `aksentti_B_174` | aksentti_B | pieni isku: ei omaa esinettä; kaislat ja vesiviivat liikkuvat orkesterikanavasta |
| 8:52,8 | `aksentti_B_175` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |
| 8:55,7 | `accelerando_009` | accelerando | virtaus ja hänen liikkeensä nopeutuvat |
| 8:56,0 | `aksentti_B_176` | aksentti_B | pieni ele (pää, katse, kädet) tai pisara lätäkköön |

## K17 · 8:56,5–10:14,9 · T2 kuula 3: tunturi pyryssä (I2)

**Musiikki:** H-urkupiste (dominantti, ei vielä perillä), ff-tasanteet, huippu ja romahdus −51 dB.  
**Lähde (vedos 1):** vanha k17 (pyry, nousu; Niko kehui) + kimalle (lumi); I2 k11 penkki.  
**Kimalle:** lumi.

**Koska** hän haluaa tulla kuulluksi, hän nousee pyryssä kolmesti ja katsoo vasemmalle, oikealle ja eteen: ketään ei ole. Hän huutaa kovempaa kuin ennen, särö kasvaa, lumi nousee taivaalle ja kaikki romahtaa. **Siksi** kaikki kolme paikkaa on käytetty.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 8:56,5 | `tasanne_ff_004` | tasanne_ff | suora leikkaus kuulan 3 sisään: laki lumimyrskyssä, porot selkä tuuleen |
| 8:56,6 | `aksentti_B_177` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 8:58,0 | `ritardando_008` | ritardando | kamera sisään (2.2 s) |
| 8:59,6 | `aksentti_B_178` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:00,2 | `ritardando_009` | ritardando | kanava: myrsky |
| 9:00,2 | `aksentti_B_179` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:00,3 | `dim_aalto_036` | dim_aalto | kanava: myrsky heikkenee |
| 9:01,8 | `tasanne_029` | tasanne | kanava: myrsky |
| 9:02,7 | `aksentti_B_180` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:03,0 | `aksentti_B_181` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:04,3 | `cresc_aalto_046` | cresc_aalto | kanava: myrsky tihenee |
| 9:05,9 | `aksentti_B_182` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:07,0 | `tremolo_ehdokas_011` | tremolo_ehdokas | kanava: lumijuovat |
| 9:08,4 | `pintarytmi_tiheys_009` | pintarytmi_tiheys | kanava: lumijuovat |
| 9:09,2 | `tasanne_ff_005` | tasanne_ff | lumilippa 1 repeää (rinne vasemmalla) |
| 9:11,6 | `aksentti_B_183` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:12,1 | `aksentti_B_184` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:12,7 | `dim_aalto_037` | dim_aalto | kanava: myrsky heikkenee |
| 9:12,7 | `aksentti_B_185` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:19,9 | `cresc_aalto_047` | cresc_aalto | kanava: myrsky tihenee |
| 9:20,1 | `aksentti_B_186` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:24,1 | `aksentti_B_187` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:24,2 | `aksentti_B_188` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:25,7 | `aksentti_B_189` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:26,5 | `aksentti_B_190` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:27,8 | `tasanne_ff_006` | tasanne_ff | lumilippa 2 (laen oikea reuna) |
| 9:28,1 | `aksentti_B_191` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:28,3 | `dim_aalto_038` | dim_aalto | kanava: myrsky heikkenee |
| 9:29,0 | `aksentti_A_046` | aksentti_A | lumilippa 3 (rinne keskellä) |
| 9:30,5 | `aksentti_B_192` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:33,0 | `tasanne_ff_007` | tasanne_ff | lumilippa 4 (etualan kivi) |
| 9:34,0 | `tempo_epavarma_009` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 9:34,4 | `aksentti_B_193` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:37,7 | `aksentti_B_194` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:38,1 | `aksentti_B_195` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:38,3 | `dim_aalto_039` | dim_aalto | kanava: myrsky heikkenee |
| 9:38,6 | `fermaatti_032` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:38,6 | `korkea_askel_053` | korkea_askel | kanava: hengityksen höyry (korkea) |
| 9:39,7 | `cresc_aalto_048` | cresc_aalto | kanava: myrsky tihenee |
| 9:39,7 | `fermaatti_033` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:40,0 | `cresc_kaari_009` | cresc_kaari | kanava: myrsky tihenee |
| 9:40,0 | `korkea_askel_054` | korkea_askel | kanava: hengityksen höyry (korkea) |
| 9:40,1 | `aksentti_B_196` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:41,2 | `subito_f_021` | subito_f | kanava: myrsky (ei omaa iskua) |
| 9:41,3 | `aksentti_A_047` | aksentti_A | lumilippa 5 (laki vasemmalla) |
| 9:41,8 | `fermaatti_034` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:42,0 | `tempo_epavarma_010` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 9:43,5 | `aksentti_B_197` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:44,2 | `subito_f_022` | subito_f | kanava: myrsky (ei omaa iskua) |
| 9:44,2 | `aksentti_B_198` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:44,2 | `tasanne_ff_008` | tasanne_ff | lumilippa 6 (rinne kaukana); kamera lähikuvaan polvillaan |
| 9:44,5 | `aksentti_B_199` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:45,1 | `korkea_askel_055` | korkea_askel | kanava: hengityksen höyry (korkea) |
| 9:45,1 | `aksentti_A_048` | aksentti_A | lumilippa 7 (laki oikealla) |
| 9:45,1 | `korkea_isku_ehdokas_032` | korkea_isku_ehdokas | kanava: myrsky (ei omaa iskua) |
| 9:45,4 | `dim_aalto_040` | dim_aalto | kanava: myrsky heikkenee |
| 9:46,0 | `accelerando_010` | accelerando | kanava: lumijuovat kiihtyvät |
| 9:49,2 | `tasanne_ff_009` | tasanne_ff | lumilippa 8 (rinne) |
| 9:50,0 | `aksentti_B_200` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:51,7 | `aksentti_B_201` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:53,2 | `fermaatti_035` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:54,8 | `fermaatti_036` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:56,3 | `cresc_aalto_049` | cresc_aalto | kanava: myrsky tihenee |
| 9:56,5 | `fermaatti_037` | fermaatti | kanava: porot huojuvat (jousi) |
| 9:56,5 | `aksentti_B_202` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:56,7 | `aksentti_B_203` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 9:58,3 | `aksentti_B_204` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 10:01,6 | `aksentti_B_205` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 10:02,0 | `fermaatti_038` | fermaatti | kanava: porot huojuvat (jousi) |
| 10:04,5 | `tasanne_ff_010` | tasanne_ff | lumilippa 9 (laki hänen vieressään) |
| 10:04,6 | `korkea_isku_ehdokas_033` | korkea_isku_ehdokas | kanava: myrsky (ei omaa iskua) |
| 10:04,7 | `fermaatti_039` | fermaatti | liike pidättyy: hän pitää asennon, virtaus seisoo ja jatkaa inertialla |
| 10:04,7 | `korkea_askel_056` | korkea_askel | kanava: hile lasin läpi-virran korkeus seuraa melodiaa |
| 10:04,8 | `aksentti_A_049` | aksentti_A | R11: hän huutaa kovempaa kuin ennen; insertti I2: särö kasvaa |
| 10:06,1 | `dim_aalto_041` | dim_aalto | hartiat putoavat, ote löystyy |
| 10:06,4 | `ritardando_010` | ritardando | kanava: myrsky |
| 10:08,1 | `aksentti_B_206` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 10:09,1 | `fermaatti_040` | fermaatti | kanava: porot huojuvat (jousi) |
| 10:11,0 | `tempo_epavarma_011` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 10:12,6 | `aksentti_B_207` | aksentti_B | kanava: myrskyn tiheys (orkesteri_aanekkyys) |
| 10:12,9 | `fermaatti_041` | fermaatti | hän seisoo pienenä |

## K18 · 10:14,9–11:12,7 · T1 tyyni: kylän katu, lumi

**Musiikki:** kertauksen sauma: H-pedaali, osan pisin hiljaisuus 18 s, kuusi katkoa.  
**Lähde (vedos 1):** vanha k18 (puutalokatu, portaat) ; kortti pois: "kortin talo" on hänen kotitalonsa.  
**Kimalle:** lumi (putoaa suoraan).

**Koska** paikkoja ei ole jäljellä, hän menee kotiin: kylän kadulle, talon eteen, jonka ikkuna on pimeä. Hän koputtaa (matala isku), kukaan ei avaa, ja hän vajoaa portaille koko 18 sekunnin hiljaisuuden ajan. Hiljaisuuden katkoissa höyry ja hiutaleet pysähtyvät. **Siksi** hänen maailmaansa ravistetaan taas.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 10:14,9 | `pudotus_004` | pudotus | leikkaus ulos: kylä, katu, ikkunat pimeinä; kaikki kolme paikkaa on käytetty |
| 10:15,0 | `korkea_askel_057` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 10:15,2 | `tauko_003` | tauko | ei omaa tapahtumaa; liike jatkuu kitkalla |
| 10:15,3 | `matala_askel_026` | matala_askel | ei omaa tapahtumaa (kanava) |
| 10:15,6 | `korkea_pois_015` | korkea_pois | ei omaa tapahtumaa |
| 10:15,6 | `matala_pois_015` | matala_pois | ei omaa tapahtumaa |
| 10:16,8 | `aksentti_B_208` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:17,2 | `cresc_aalto_050` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 10:17,5 | `subito_f_023` | subito_f | kanava |
| 10:17,6 | `korkea_askel_058` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 10:17,6 | `aksentti_A_050` | aksentti_A | koska paikkoja ei ole jäljellä, hän menee kotiin: katu, jonka talossa ei ole valoa |
| 10:18,3 | `aksentti_B_209` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:18,8 | `tasanne_030` | tasanne | kanava (tasainen tuuli) |
| 10:18,9 | `korkea_sisaan_016` | korkea_sisaan | ei omaa tapahtumaa |
| 10:19,1 | `aksentti_B_210` | aksentti_B | kynttiläpari syttyy W1 |
| 10:20,7 | `aksentti_B_211` | aksentti_B | kynttiläpari syttyy W2 |
| 10:21,1 | `aksentti_B_212` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:21,1 | `pizz_ehdokas_023` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
| 10:22,1 | `aksentti_B_213` | aksentti_B | kynttiläpari syttyy W3 |
| 10:22,8 | `aksentti_B_214` | aksentti_B | kynttiläpari syttyy W4 |
| 10:23,6 | `aksentti_B_215` | aksentti_B | kynttiläpari syttyy W5 (naapuri, lapsen ikkuna) |
| 10:24,0 | `tasanne_031` | tasanne | kanava (tasainen tuuli) |
| 10:24,2 | `matala_sisaan_016` | matala_sisaan | ei omaa tapahtumaa |
| 10:24,3 | `aksentti_B_216` | aksentti_B | kynttiläpari syttyy W6 |
| 10:25,8 | `aksentti_B_217` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:26,0 | `matala_pois_016` | matala_pois | ei omaa tapahtumaa |
| 10:27,3 | `aksentti_B_218` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:28,0 | `aksentti_B_219` | aksentti_B | kynttiläpari syttyy W7 |
| 10:28,1 | `matala_sisaan_017` | matala_sisaan | ei omaa tapahtumaa |
| 10:28,1 | `urkupiste_ehdokas_001` | urkupiste_ehdokas | urkupiste: maa pysyy, tausta liikkumaton, vain virtaus elää |
| 10:29,1 | `dim_aalto_042` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 10:30,4 | `aksentti_B_220` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:30,6 | `dim_kaari_003` | dim_kaari | kanava: tuuli hiljenee |
| 10:32,5 | `aksentti_B_221` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:35,0 | `tempo_epavarma_012` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 10:35,2 | `tasanne_032` | tasanne | kanava (tasainen tuuli) |
| 10:36,0 | `cresc_aalto_051` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 10:36,3 | `aksentti_A_051` | aksentti_A | tyhjä kämmen ylös: ei hiutaletta |
| 10:37,0 | `aksentti_B_222` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:37,8 | `aksentti_B_223` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:38,9 | `fermaatti_042` | fermaatti | hän seisoo suljetun oven edessä, pää painuu (1c); lähtee +0.8–2 s |
| 10:40,5 | `matala_pois_017` | matala_pois | ei omaa tapahtumaa |
| 10:40,7 | `aksentti_B_224` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:40,9 | `pizz_ehdokas_024` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
| 10:41,5 | `aksentti_B_225` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:42,2 | `aksentti_B_226` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:42,4 | `matala_sisaan_018` | matala_sisaan | ei omaa tapahtumaa |
| 10:43,7 | `aksentti_B_227` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:45,2 | `aksentti_B_228` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:45,4 | `ritardando_011` | ritardando | kanava: kävely hidastuu |
| 10:46,1 | `aksentti_B_229` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:46,5 | `matala_pois_018` | matala_pois | ei omaa tapahtumaa |
| 10:47,2 | `subito_p_012` | subito_p | kanava: tuuli tyyntyy |
| 10:47,7 | `korkea_askel_059` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 10:47,8 | `korkea_pois_016` | korkea_pois | ei omaa tapahtumaa |
| 10:48,0 | `tasanne_033` | tasanne | kanava (tasainen tuuli) |
| 10:50,1 | `aksentti_B_230` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:50,8 | `aksentti_B_231` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:51,3 | `fermaatti_043` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 10:51,6 | `aksentti_B_232` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:53,8 | `tasanne_pp_001` | tasanne_pp | kanava (lähes tyyni) |
| 10:54,3 | `fermaatti_044` | fermaatti | 18 s ei soi: hän vajoaa hitaasti kotitalon portaille koko ajan, höyry on ainoa nopea asia |
| 10:54,4 | `pizz_ehdokas_025` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
| 10:54,6 | `aksentti_B_233` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:55,4 | `aksentti_B_234` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:57,0 | `aksentti_B_235` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:57,8 | `aksentti_B_236` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 10:59,5 | `korkea_askel_060` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 11:00,2 | `subito_p_013` | subito_p | kanava: tuuli tyyntyy |
| 11:01,6 | `aksentti_A_052` | aksentti_A | matala isku: hän koputtaa kotitalon oveen (ainoa pimeä ikkuna); kukaan ei avaa |
| 11:02,4 | `aksentti_B_237` | aksentti_B | polvet maahan (polvillaan) |
| 11:03,2 | `aksentti_B_238` | aksentti_B | kantapäille |
| 11:04,0 | `aksentti_B_239` | aksentti_B | pää alas; kamera lähtee lähikuvaan |
| 11:07,0 | `tasanne_pp_002` | tasanne_pp | lähikuva: poski lämmin / poski sininen |
| 11:07,4 | `hiljaisuus_002` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:08,1 | `hiljaisuus_003` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:08,9 | `hiljaisuus_004` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:09,6 | `hiljaisuus_005` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:10,4 | `hiljaisuus_006` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:11,4 | `cresc_aalto_052` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 11:12,1 | `hiljaisuus_007` | hiljaisuus | hengityksen höyry pysähtyy |
| 11:12,6 | `matala_sisaan_019` | matala_sisaan | ei omaa tapahtumaa |
| 11:12,7 | `matala_askel_027` | matala_askel | ei omaa tapahtumaa (kanava) |

## K19 · 11:12,7–11:51,0 · T1 ravistunut → I3 → X15 T0 särkyminen → X16 → T1 lasi poissa

**Musiikki:** kooda: pääteema fff tonikassa, viisi kaistaa yhtä aikaa, osan voimakkain kohta.  
**Lähde (vedos 1):** vanha k19 (punaiset revontulet kylän yllä) + kimalle; I3 k11 penkki, X15 huone.js (särkyminen).  
**Kimalle:** lasipöly (putoaa suoraan, muuttuu lumeksi).

**Koska** häntä ravistetaan, hän ei pakene vaan nousee täyteen mittaansa punaisten revontulten alla (ainoa punainen). Hän huutaa. Kuula särkyy, ja samassa hetkessä hyllyllä särkyy hänen oma maailmansa. **Siksi** voima, jolla hän yritti saada paikkansa takaisin, rikkoo hänen oman lasinsa: nestettä ei enää ole.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 11:12,7 | `subito_f_024` | subito_f | R12: hänen maailmaansa ravistetaan: hiutaleet lähtevät liikkeelle, punaiset revontulet nousevat horisontista |
| 11:12,7 | `korkea_askel_061` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 11:12,7 | `sisaantulo_006` | sisaantulo | sama hetki kuin rivin isku |
| 11:12,7 | `sisaantulo_007` | sisaantulo | sama hetki kuin rivin isku |
| 11:12,7 | `aksentti_A_053` | aksentti_A | R12: viisi kaistaa yhtä aikaa: punainen rintama ensin, kimalle 0,3 s myöhemmin |
| 11:12,7 | `sisaantulo_008` | sisaantulo | sama hetki kuin rivin isku |
| 11:12,7 | `sisaantulo_009` | sisaantulo | sama hetki kuin rivin isku |
| 11:12,8 | `korkea_sisaan_017` | korkea_sisaan | ei omaa tapahtumaa |
| 11:13,0 | `sisaantulo_010` | sisaantulo | sama hetki kuin rivin isku |
| 11:13,0 | `korkea_isku_ehdokas_034` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:15,0 | `accelerando_011` | accelerando | rintama perillä; hän nousee: kantapäät, polvet, seisoo, leveästi kasvot ylös |
| 11:15,2 | `tasanne_ff_011` | tasanne_ff | kanava: verhon laskokset aaltoilevat; punainen valo lumella täysi |
| 11:15,5 | `aksentti_A_054` | aksentti_A | verhon laskos (nauha 0) lyö alas |
| 11:15,5 | `korkea_isku_ehdokas_035` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:16,6 | `aksentti_A_055` | aksentti_A | lumi syöksyy kotitalon katolta |
| 11:16,6 | `korkea_isku_ehdokas_036` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:17,4 | `aksentti_A_056` | aksentti_A | lippu paukahtaa suoraksi |
| 11:17,4 | `korkea_isku_ehdokas_037` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:17,9 | `dim_aalto_043` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 11:19,2 | `aksentti_A_057` | aksentti_A | laskos (nauha 1) lyö alas |
| 11:19,2 | `korkea_isku_ehdokas_038` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:19,8 | `aksentti_A_058` | aksentti_A | sähkölanka 1 värähtää |
| 11:19,8 | `korkea_isku_ehdokas_039` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:20,1 | `fermaatti_045` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 11:20,2 | `aksentti_A_059` | aksentti_A | laskos (nauha 2) lyö alas |
| 11:20,3 | `korkea_isku_ehdokas_040` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:21,8 | `fermaatti_046` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 11:21,9 | `aksentti_A_060` | aksentti_A | lumi syöksyy T3:n katolta |
| 11:21,9 | `korkea_isku_ehdokas_041` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:23,5 | `fermaatti_047` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 11:23,6 | `aksentti_A_061` | aksentti_A | sähkölanka 2 värähtää |
| 11:23,6 | `korkea_isku_ehdokas_042` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:25,2 | `aksentti_A_062` | aksentti_A | R13: hän huutaa; I3: kuula 3 särkyy penkillä; X15: samassa hetkessä hyllyllä särkyy hänen oma maailmansa; X16 kamera särkyneen reunan läpi |
| 11:25,2 | `korkea_isku_ehdokas_043` | korkea_isku_ehdokas | yksi kirkas välähdys: hile lasin läpi kääntyy valoon |
| 11:26,1 | `aksentti_B_240` | aksentti_B | pieni liike: pallon sisällä leijuvat pisarat kääntyy valoon yhdessä kohdassa |
| 11:26,3 | `korkea_isku_ehdokas_044` | korkea_isku_ehdokas | yksi kirkas välähdys: pallon sisällä leijuvat pisarat kääntyy valoon |
| 11:27,0 | `aksentti_B_241` | aksentti_B | pieni liike: hile lasin läpi kääntyy valoon yhdessä kohdassa |
| 11:27,8 | `tasanne_ff_012` | tasanne_ff | kanava: verhon laskokset aaltoilevat voimakkaimmin |
| 11:28,0 | `tremolo_ehdokas_012` | tremolo_ehdokas | kanava: verhon laskokset |
| 11:28,2 | `aksentti_B_242` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:29,0 | `cresc_aalto_053` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 11:31,7 | `korkea_isku_ehdokas_045` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:31,7 | `aksentti_B_243` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:32,5 | `pintarytmi_tiheys_010` | pintarytmi_tiheys | kanava |
| 11:32,7 | `aksentti_B_244` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:32,9 | `korkea_isku_ehdokas_046` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:33,9 | `aksentti_B_245` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:34,0 | `ritardando_012` | ritardando | kanava: kävely hidastuu |
| 11:35,2 | `tasanne_ff_013` | tasanne_ff | lähikuva punaisessa valossa (huippu) |
| 11:35,4 | `aksentti_A_063` | aksentti_A | hänen tukkansa repeää tuuleen |
| 11:36,4 | `fermaatti_048` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 11:36,5 | `aksentti_B_246` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:36,5 | `korkea_isku_ehdokas_047` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:38,7 | `aksentti_A_064` | aksentti_A | hänen takkinsa helma repeää |
| 11:38,7 | `korkea_isku_ehdokas_048` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:39,6 | `korkea_isku_ehdokas_049` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:39,6 | `aksentti_A_065` | aksentti_A | nyrkit aukeavat ja puristuvat |
| 11:40,4 | `aksentti_A_066` | aksentti_A | kotitalon postiluukun läppä värähtää |
| 11:40,4 | `korkea_isku_ehdokas_050` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:41,2 | `dim_aalto_044` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 11:41,2 | `dim_kaari_004` | dim_kaari | kanava: tuuli hiljenee |
| 11:41,9 | `aksentti_B_247` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:42,0 | `korkea_isku_ehdokas_051` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:42,0 | `accelerando_012` | accelerando | kanava (verhon laskosten vauhti) |
| 11:42,3 | `aksentti_B_248` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:44,0 | `tremolo_ehdokas_013` | tremolo_ehdokas | kanava: verhon laskokset |
| 11:44,3 | `aksentti_A_067` | aksentti_A | liekit painuvat W5:ssä (eivät sammu) |
| 11:45,9 | `korkea_isku_ehdokas_052` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:47,5 | `aksentti_A_068` | aksentti_A | liekit painuvat W6:ssa |
| 11:47,5 | `korkea_isku_ehdokas_053` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:48,0 | `tempo_epavarma_013` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 11:48,3 | `aksentti_A_069` | aksentti_A | lumi syöksyy T5:n katolta |
| 11:49,4 | `aksentti_B_249` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:49,5 | `tasanne_034` | tasanne | kanava (tasainen tuuli) |
| 11:50,2 | `cresc_aalto_054` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 11:50,4 | `pintarytmi_tiheys_011` | pintarytmi_tiheys | kanava |
| 11:50,6 | `aksentti_A_070` | aksentti_A | hengitys raskas, ilme tyhjä: voitto on tyhjä |
| 11:50,6 | `korkea_isku_ehdokas_054` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |

## K20 · 11:51,0–12:01,9 · T1 lasi poissa

**Musiikki:** F-duurisointu ja nelivaiheinen romahdus.  
**Lähde (vedos 1):** vanha k20 (vihreät revontulet) + lasipöly.  
**Kimalle:** lasipöly (putoaa suoraan, muuttuu lumeksi).

**Koska** lasi on poissa, revontulet vihertyvät (F-duuri), taittuvat ja sammuvat kolmessa askeleessa. Lasipöly putoaa suoraan. **Siksi** mikään ei enää leiju: raja on poissa.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 11:51,4 | `accelerando_013` | accelerando | punainen kääntyy kellanvihreäksi #A6E878 ja valuu ylhäältä alas; lumi ja katot vihreiksi |
| 11:52,5 | `fermaatti_049` | fermaatti | hänen nyrkkinsä aukeavat; revontulet vihertyvät (F-duuri) |
| 11:54,1 | `korkea_isku_ehdokas_055` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:55,2 | `aksentti_B_250` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:55,3 | `korkea_isku_ehdokas_056` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 11:55,4 | `aksentti_B_251` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:55,5 | `tremolo_ehdokas_014` | tremolo_ehdokas | kanava: verhon laskokset |
| 11:56,4 | `aksentti_B_252` | aksentti_B | liekit painuvat W3:ssa |
| 11:57,2 | `aksentti_B_253` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 11:59,3 | `aksentti_A_071` | aksentti_A | valoverho taittuu |
| 11:59,6 | `dim_aalto_045` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 11:59,6 | `fermaatti_050` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 11:59,9 | `korkea_askel_062` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:00,2 | `pudotus_005` | pudotus | revontulet sammuvat, vain lampun valo jää |
| 12:00,4 | `matala_askel_028` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:00,6 | `korkea_pois_017` | korkea_pois | ei omaa tapahtumaa |
| 12:00,6 | `tauko_004` | tauko | istuu portaalla (asento valmis tauon lopussa) |
| 12:00,9 | `matala_pois_019` | matala_pois | ei omaa tapahtumaa |
| 12:01,0 | `tempo_epavarma_014` | tempo_epavarma | ei omaa kuvaa (mittauksen epävarmuus, ei musiikin tapahtuma) |
| 12:01,5 | `subito_p_014` | subito_p | lasipöly alkaa sataa suoraan alas |

## K21 · 12:01,9–12:54,2 · T1 lasi poissa: lumi

**Musiikki:** päätösteema kolmesti hiljaa, avoin loppu ilman terssiä, 8,7 s hiljaisuutta.  
**Lähde (vedos 1):** vanha k21 (kotitalon portaat) + lasipöly → lumi; kortti pois (kuula portaille).  
**Kimalle:** lasipöly (putoaa suoraan, muuttuu lumeksi).

**Koska** raja on poissa, lasipöly muuttuu lumeksi ja putoaa suoraan, kuten alussa sade. Hän ottaa hiutaleen kämmenelle, laskee viimeisen kuulan portaille ja kävelee pois ottamatta sitä mukaan. **Siksi** hän on ensimmäistä kertaa lasin ulkopuolella: vapaa ja tyhjä. Loppu jää auki, kuten musiikki.

| aika | cue | laji | kuvan vastine |
|---|---|---|---|
| 12:01,9 | `hiljaisuus_008` | hiljaisuus | hän istuu portaalla; höyry pysähtyy; kamera puolikuvasta keskikuvaan |
| 12:02,6 | `cresc_aalto_055` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 12:04,7 | `aksentti_B_254` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 12:04,9 | `subito_f_025` | subito_f | sointu: W3 sammuu (aksentti_A_072) |
| 12:05,0 | `fermaatti_051` | fermaatti | hän nostaa kämmenen: hiutale (lasipölystä tullut lumi) jää kämmenelle |
| 12:05,0 | `korkea_askel_063` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:05,1 | `aksentti_A_072` | aksentti_A | W3:n kynttilät sammuvat |
| 12:05,2 | `korkea_isku_ehdokas_057` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 12:08,8 | `sisaantulo_011` | sisaantulo | sama hetki kuin rivin isku |
| 12:08,8 | `korkea_askel_064` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:08,8 | `subito_f_026` | subito_f | sointu: W4 sammuu (aksentti_A_073) |
| 12:08,8 | `korkea_sisaan_018` | korkea_sisaan | ei omaa tapahtumaa |
| 12:08,9 | `sisaantulo_012` | sisaantulo | sama hetki kuin rivin isku |
| 12:08,9 | `aksentti_A_073` | aksentti_A | W4:n kynttilät sammuvat |
| 12:09,0 | `matala_askel_029` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:09,1 | `matala_sisaan_020` | matala_sisaan | ei omaa tapahtumaa |
| 12:09,4 | `dim_aalto_046` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 12:10,5 | `matala_askel_030` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:10,6 | `korkea_askel_065` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:10,6 | `pudotus_006` | pudotus | kanava |
| 12:10,6 | `korkea_pois_018` | korkea_pois | ei omaa tapahtumaa |
| 12:11,0 | `tauko_005` | tauko | ei omaa tapahtumaa; liike jatkuu kitkalla |
| 12:11,0 | `matala_pois_020` | matala_pois | ei omaa tapahtumaa |
| 12:11,3 | `subito_p_015` | subito_p | kanava: tuuli tyyntyy |
| 12:12,2 | `hiljaisuus_009` | hiljaisuus | hengityksen höyry pysähtyy |
| 12:14,4 | `cresc_aalto_056` | cresc_aalto | kanava: lumisade ja tuuli voimistuvat |
| 12:14,5 | `aksentti_B_255` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 12:15,5 | `korkea_askel_066` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:15,5 | `korkea_isku_ehdokas_058` | korkea_isku_ehdokas | ei omaa tapahtumaa (saman hetken aksentti_A kantaa iskun) |
| 12:15,5 | `subito_f_027` | subito_f | sointu: W7 sammuu (aksentti_A_074) |
| 12:15,6 | `aksentti_A_074` | aksentti_A | W7:n kynttilät sammuvat |
| 12:19,5 | `subito_f_028` | subito_f | sointu: W6 sammuu (aksentti_A_075) |
| 12:19,6 | `matala_askel_031` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:19,7 | `aksentti_A_075` | aksentti_A | W6:n kynttilät sammuvat; kamera alkaa vetäytyä |
| 12:19,9 | `matala_sisaan_021` | matala_sisaan | ei omaa tapahtumaa |
| 12:20,0 | `fermaatti_052` | fermaatti | ei omaa tapahtumaa (hengitysaika kulkee) |
| 12:20,0 | `dim_aalto_047` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 12:21,1 | `korkea_askel_067` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:21,4 | `matala_pois_021` | matala_pois | ei omaa tapahtumaa |
| 12:21,7 | `matala_askel_032` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:21,7 | `tauko_006` | tauko | ei omaa tapahtumaa; liike jatkuu kitkalla |
| 12:22,3 | `hiljaisuus_010` | hiljaisuus | hengityksen höyry pysähtyy |
| 12:23,8 | `cresc_aalto_057` | cresc_aalto | hän ottaa kuulan sylistään |
| 12:25,0 | `aksentti_B_256` | aksentti_B | hän laskee kuulan kotitalon portaille eikä ota sitä mukaan |
| 12:25,8 | `subito_f_029` | subito_f | sointu: W2 sammuu (aksentti_A_076) |
| 12:25,8 | `aksentti_A_076` | aksentti_A | W2:n kynttilät sammuvat |
| 12:25,9 | `korkea_askel_068` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:27,9 | `dim_aalto_048` | dim_aalto | hän lähtee kävelemään katua pitkin pois |
| 12:29,3 | `korkea_askel_069` | korkea_askel | ei omaa tapahtumaa (kanava) |
| 12:29,6 | `matala_askel_033` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:29,7 | `aksentti_B_257` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 12:30,7 | `pizz_ehdokas_026` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
| 12:31,2 | `subito_p_016` | subito_p | kanava: tuuli tyyntyy |
| 12:31,3 | `matala_askel_034` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:31,8 | `hiljaisuus_011` | hiljaisuus | kamera perillä: koko kuva; höyry pysähtyy |
| 12:33,0 | `cresc_aalto_058` | cresc_aalto | lapsen siluetti nousee W5:een |
| 12:34,0 | `aksentti_A_077` | aksentti_A | viimeinen askel: hän poistuu kuvasta |
| 12:34,0 | `subito_f_030` | subito_f | sointu: W1 sammuu (aksentti_A_077) |
| 12:36,0 | `dim_aalto_049` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 12:36,5 | `tasanne_pp_003` | tasanne_pp | kanava (lähes tyyni) |
| 12:37,3 | `aksentti_B_258` | aksentti_B | lapsi nostaa kätensä (hän on jo kääntynyt) |
| 12:37,3 | `pizz_ehdokas_027` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
| 12:37,4 | `dim_kaari_005` | dim_kaari | koko välin kaari: virtaus ja valo laskevat (lasipöly (putoaa suoraan, muuttuu lumeksi)) |
| 12:41,0 | `aksentti_B_259` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 12:41,2 | `dim_aalto_050` | dim_aalto | kanava: tuuli ja lumisade hiljenevät |
| 12:42,1 | `matala_askel_035` | matala_askel | ei omaa tapahtumaa (kanava) |
| 12:43,9 | `hiljaisuus_012` | hiljaisuus | hengityksen höyry pysähtyy |
| 12:44,2 | `subito_f_031` | subito_f | sointu: W0 sammuu (aksentti_A_078) |
| 12:44,4 | `aksentti_A_078` | aksentti_A | viimeinen ääni: ikkunat sammuvat, yksi jää palamaan; lumi putoaa suoraan |
| 12:45,2 | `subito_p_017` | subito_p | kanava: tuuli tyyntyy |
| 12:45,5 | `hiljaisuus_013` | hiljaisuus | höyry pysähtyy; hän kävelee kuvan reunan yli reunukselle ja ulos, jäljet reunuksen yli |
| 12:45,8 | `tasanne_pp_004` | tasanne_pp | kanava (lähes tyyni) |
| 12:47,0 | `aksentti_B_260` | aksentti_B | ei omaa tapahtumaa (kanava: liekkien lepatus, lumisade) |
| 12:47,1 | `pizz_ehdokas_028` | pizz_ehdokas | ei omaa tapahtumaa (ehdokas) |
