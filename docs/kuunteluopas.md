# Kuunteluopas: Sibelius, Kullervo op. 7 (1892), I osa, Johdanto

Tässä on vain se, mitä kuulija kuulee: mikä soi, kuka soittaa, mitä rytmissä tapahtuu ja miltä se tuntuu. Ei muuta.

## 1. Näin opasta luetaan

- **Ankkuri** on musiikin kohdan pysyvä nimi, esimerkiksi `torvi` tai `lautanen_1`. Opas ei kerro sekunteja, joten se pysyy samana, kun levytys vaihtuu.
- **Ajat** ovat datassa levytys kerrallaan: `annotations/ajat_kullervo1.json`. Komento `opas.py lue` tekee tästä kuunneltavan version, jossa jokaisella kohdalla on
  aika (`runs/opas/kuunteluopas_kullervo1.md`). `graafi.py aika m:ss` kertoo, mikä kohta soi juuri silloin.
- **Tahti** on partituurin tahtinumero. "–" tarkoittaa, ettei numeroa tiedetä; "n." tarkoittaa arviota. Tahdeissa 188–296 numero voi heittää yhdellä.
- **Tieto** kertoo, mistä asia tiedetään: **P** partituurisivu tai Peattien analyysi · **L** muu lähde (luku 6) · **M** mitattu äänestä · **K** kuultu äänikuvasta,
  soitin todennäköinen mutta ei varma. Kohdan *Tunne* on oma kuulohavaintomme, ellei toisin sanota.

## 2. Osa yhdellä silmäyksellä

Alla breve, Allegro moderato, e-molli. Sonaattimuoto, 559 tahtia. Osa on orkesterin yksin soittama johdanto viisiosaiseen teokseen.

| jakso | tahdit | alkaa | mitä siinä tapahtuu | voima |
|---|---|---|---|---|
| Esittely | 1–171 | `alku` | Pääteema klarinetilla ja jousilla, torven yksinäinen laulu, isku hiljaisuudesta, triangelin laukka, muistot | mf → ff → melkein tyhjä |
| Kehittely | 172–333 | `K_kaanon` | Teema paloina, junnaavat sävelet, pitkä G:n päällä kasvava nousu, E-duurin yllätys, väärä alku | ppp → suuri huippu → hauras |
| Kertaus | 334–493 | `T_kertaus` | Samat aiheet raskaampina, torven laulu kasvaa kertauksen suurimmaksi nousuksi, katko, bassojen tasainen syke | f → täysi pauhu → kuulumaton |
| Kooda | 494–559 | `kooda` | Teema jättiläisenä, F-duuri, romahdus, kolme sointua ja huokausta | osan kovin kohta → hiljaisuus |

**Suurimmat käänteet, isoimmasta alkaen:** `kooda` (kuulumattomasta täyteen voimaan) · `isku_h` (sama esittelyssä) · `katko` ja `syke` (pauhusta yhteen hiljaiseen näppäykseen) ·
`E_duuri` (mollin sijasta duuri) · `fermaatti` (laukka seis) · `loppuisku` ja `suuri_tauko` · `pysahdys_1` (kaikki pois torven alta) · `triangeli_1` (väri vaihtuu) ·
`hakkaus` (kaikki pois paitsi yksi sävel) · `tahtilaji_6_4` (kaksijakoinen muuttuu kolmijakoiseksi) · `F_duuri` (vieras sointu).

**Isot rytmin vaihdot järjestyksessä:** aaltoilevat kahdeksasosat (`alku`) → yhtenäinen laulu (`A_jouset`) → juoksevat kahdeksasosat (`silta`) → ei sykettä (`pysahdys_1`) →
triolit (`viulut_syoksy`) → vastaiskut (`vastaiskut`) → sekstolit (`H_sekstolit`) → laukka (`laukka`) → pysähdys (`fermaatti`) → nikottelu (`nikottelu`) → kaksi sykettä päällekkäin
(`askellus`) → yksi sävel (`hakkaus`) → tasainen kilahdus (`triangeli_2`) → nopea ja hidas yhtä aikaa (`c_kudos`) → näppäykset (`pizzicatot`) → keinunta (`vaara_alku_keinuu`) →
kolmijako (`tahtilaji_6_4`) → tasainen syke (`syke`) → melodia iskuina (`kooda`) → sointu ja tauko (`sointu_1`).

## 3. Aiheet, jotka palaavat

| aihe | näin sen tunnistaa | missä se soi |
|---|---|---|
| **Pääteema** | Pitkä sävel, nopea askel, hyppy oktaavin huipulle, lasku portaittain, surumielinen lopuke | `teema_klarinetti`, `teema_oboet`, `A_jouset`, `pasuunat`, `muisto_klarinetti`, `K_kaanon`, `kaanon_fis`, `c_teema`, `O_huilu` (muunnos), `S_teema` (duurissa), `vaara_alku`, `T_kertaus`, `kooda`, `loppukuvio` |
| **Alkukeinunta** | Aaltoilevat kahdeksasosat ja bassot, jotka painavat iskun väliin | `alku`; ei palaa kertauksessa |
| **Silta** | Pieni trioli ja juoksevat kahdeksasosat lähisävelillä | `silta`, `laajennus` (hidastettuna), `silta_huilu` |
| **Torven laulu** (sivuteema 1) | Pitkä sävel, joka painuu puoliaskelen ja palaa; ei osaa päättää duurin ja mollin väliltä | `torvi`, `kaiku_torvesta`, `muisto_oboe`, `as_molli`, `laulu` |
| **Syöksy** (sivuteema 2) | Triolit ylös, nopea pudotus, pitkä sävel | `viulut_syoksy`, `isku_2`, `laulu_e_molli` (leveänä) |
| **Päätösteema 1** | Kiertelevä linja pitkin sävelin | `paatos_huilu`, `I_sellot`, `muisto_huilu` |
| **Huokaus** (päätösteema 2) | Lyhyt laskeva trioli ja tauko | `huokaus_a`, `nikottelu`, `kooda_huokaukset`, `F_huokaukset`, `loppuhuokaus_1`–`3` |
| **Patarummun kutsu** | Kolme tasaista lyöntiä, jotka toistuvat kahden tahdin välein | `patarumpukutsu`, `kutsu_yksin`, `lapimurto` |
| **Syke** | Bassojen hiljainen näppäys samalla sävelellä, kaksi tahdissa | `syke`, `syke_yksin`; sukua: `askellus`, `valike_syke`, `fis_syke` |

**Leikkisät ja nuorekkaat kohdat** (oma havaintomme; yksikään luettu lähde ei käytä sanaa leikkisä): syöksyt teeman välissä `A_syoksy`, `A_juoksu_2` · siltakuvio `silta` ·
triangelin laukka `laukka` ja sen katkaiseva `fermaatti` · `nikottelu` · kahden huilun vuorottelu `askellus` · kaanon triangelin tahtiin `kaanon_fis` · `pizzicatot` ·
`vaara_alku`, joka huijaa kuulijaa · huilun ryöpyt `silta_huilu`. Nuori Sibelius kuuluu myös uhkarohkeudessa: oboet hakkaavat samaa säveltä lähes mahdottoman pitkään (`hakkaus`).

## 4. Kohta kohdalta

### ESITTELY (t. 1–171)

Jokainen aihe esitellään omalla soittimellaan. Saumat kuuluvat: ennen uutta aihetta musiikki pysähtyy tai putoaa hiljaisuuteen.

#### 1. Alkukeinunta · t. 1–4
**Kuuluu:** Matalat jouset aloittavat ilman johdattelua, keskivoimakkaasti. Alttoviulut aaltoilevat, ja niiden alla kaksi ryhmää painaa eri kohtaa tahdista, joten pohja keinuu.  
**Rytmi:** Katkottomia kahdeksasosia. 1. sellot painavat tahdin alkua, 2. sellot ja bassot sitovat pitkän sävelensä aina tahtiviivan yli.  
**Tunne:** tumma, odottava; liike on käynnissä ennen kuin kukaan puhuu.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `alku` | 1 | rytmi | Aaltoileva kuvio ja ristiin painavat pitkät sävelet alkavat yhtä aikaa. | alttoviulut, sellot, bassot | P M |
| `urkupiste_e` | 1 | urkupiste | Pohjalla sama E kahdentoista tahdin ajan. | 2. sellot, bassot | P M |
| `alku_viulut` | 3 | soitin | Toinen aalto päälle: kudos tihenee ja kirkastuu hiukan. | 2. viulut | P |

#### 2. Klarinetin laulu · t. 5–12
**Kuuluu:** Klarinetti tuo pääteeman: pitkä E, hyppy kvintin kautta oktaavin huipulle ja sieltä portaittain alas. Kaksi torvea piirtää saman linjan karkeammin, kuin varjona.  
**Rytmi:** Laulu kulkee puolinuotein, kahdeksasosat jatkuvat alla: kaksi nopeutta yhtä aikaa.  
**Tunne:** kertova, surumielinen; yksi ääni laajan tumman pinnan päällä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `teema_klarinetti` | 5 | teema | Pääteeman ensimmäinen fraasi, mf. | klarinetti, 1. ja 3. torvi | P M |
| `teema_oktaavi` | 6 | teema | Hyppy huipulle, jolle laulu jää hetkeksi. Pääteeman tunnistettavin hetki. | klarinetti | P M |
| `torvisointu` | 9 | soitin | Kaikki torvet täyttävät soinnun klarinetin alle, kun laulu kiipeää toiseen kaareensa. | neljä torvea | P |
| `klarinetti_laskee` | 10 | teema | Kaari painuu alas ja jää pitkään säveleen. | klarinetti | P M |

#### 3. Oboet kirkastavat · t. 13–19
**Kuuluu:** Kohotahdilla melodia siirtyy kahdelle oboelle ja klarinettiparille. Väri muuttuu yhdessä hetkessä, ja samalla basso irtoaa paikaltaan.  
**Rytmi:** Melodia vilkastuu kahdeksasosapareiksi, ja basso vaihtaa säveltä tahti tahdilta.  
**Tunne:** kirkas, valpas, liikkeelle lähtevä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `teema_oboet` | 12½ | teema | Pääteeman toinen fraasi, kirkkaampi ja terävämpi. | kaksi oboeta, kaksi klarinettia | P M |
| `basso_liikkuu` | 13 | rytmi | Urkupiste loppuu, ja harmonia lähtee kulkemaan ensimmäistä kertaa. | 2. sellot, bassot | P M |
| `torven_painot` | 13, 15, 17 | soitin | Torvi painaa pitkän sävelen joka toisen tahdin alkuun. | yksi torvi kerrallaan | P |

#### 4. Puhaltimet vetävät henkeä · t. 20–22
**Kuuluu:** Kaikki puupuhaltimet ja neljä torvea pysähtyvät yhteen sointuun kolmeksi tahdiksi. Se vetäytyy ensin hiukan ja paisuu sitten.  
**Rytmi:** Melodia seisoo, jousten kahdeksasosat jatkavat alla.  
**Tunne:** kuin sisäänhengitys ennen suurta lausetta.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `puhallinpaisutus` | 20 | paisutus | Pidetty sointu; paisutus alkaa puolivälissä ja johtaa suoraan seuraavaan alkuun. | puupuhaltimet, neljä torvea | P M |

#### 5. Kirjain A: koko jousisto laulaa · t. 23–29
**Kuuluu:** Puhaltimet vaikenevat, ja jousisto laulaa pääteeman voimakkaasti yhtenä äänenä. Patarumpu jyrähtää lyhyesti, pasuunat ja tuuba pitävät alla hyvin hiljaista sointua.  
**Rytmi:** Aaltoileva säestys loppuu. Kaikki liikkuvat nyt teeman mukana.  
**Tunne:** ylväs ja avara; sama laulu, nyt joukon voimalla.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `A_jouset` | 23 | teema | Pääteema f, kaikki jouset oktaaveissa. | viulut, alttoviulut, sellot | P M |
| `A_patarumpu` | 23 | patarumpu | Lyhyt tremolo E:llä teeman alkuun. | patarumpu | P M |
| `A_pasuunat` | 23 | soitin | Syvä sointu pp teeman alla. | pasuunat, tuuba | P |
| `A_kaari` | 27 | paisutus | Melodia kiipeää neljäsosina huipulle ja painuu takaisin. | jouset | P M |

#### 6. Teeman toinen lause · t. 30–40
**Kuuluu:** Ylä-äänet vaikenevat hetkeksi, sitten jouset syöksyvät ylös ja teema jatkuu. Nyt puupuhaltimet ja torvet ovat mukana, ja lauseiden välissä vilahtaa nopea nousu.  
**Rytmi:** Leveän laulun väleihin tulee nopeita juoksuja. Loppua kohti basso alkaa astella tiheään.  
**Tunne:** innostuva, eteenpäin työntävä, nuori voima.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `A_hengahdys` | 30 | hiljennys | Sointi ohenee puoleksi tahdiksi. | jouset | M |
| `A_syoksy` | 30½ | juoksu | Nopea juoksu ylös uuteen lauseeseen. | jouset | M |
| `teema_jatko` | 31 | teema | Pääteeman jatko, nyt kaikki yhdessä. | jouset, puupuhaltimet, torvet | P M |
| `A_juoksu_2` | 35 | juoksu | Toinen nopea nousu. | viulut | M |
| `basso_askeltaa` | 37 | rytmi | Pohja alkaa liikkua: basso vaihtaa säveltä tiheään. | sellot, bassot | M |

#### 7. Teeman huippu ja lasku · t. 41–52
**Kuuluu:** Sointi ohenee hetkeksi ja kasvaa osan ensimmäiseen suureen huippuun. Sitten ylärekisteri sammuu pala kerrallaan ja linja painuu alas.  
**Rytmi:** Huipulla pitkät sävelet ylhäällä ja tiheä liike alhaalla. Laskussa liike harvenee.  
**Tunne:** ponnistus, leveä riemu, lopuksi raukeus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `huippu_nousu` | 42 | paisutus | Pieni notkahdus ja siitä nousu. | orkesteri | M |
| `teema_huippu` | 45 | teema | Pääteeman korkein kohta. | orkesteri | P M |
| `huippu_laskee` | 49 | hiljennys | Ylä-äänet jäävät pois, basso harvenee. | orkesteri | M |

#### 8. Kirjain B: silta · t. 53–59
**Kuuluu:** Basso katoaa, ja patarumpu kumahtaa kahdesti. Jäljelle jää kevyt kuvio, joka alkaa pienellä triolilla ja sahaa lähisävelten välillä. Sen perässä linja laskee puoliaskelin.  
**Rytmi:** Leveistä sävelistä nopeaan, tasaiseen kahdeksasosaliikkeeseen, sitten takaisin puolinuotteihin.  
**Tunne:** ilmava, kipittävä, lopuksi mietteliäs.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `silta_patarumpu` | 52½ ja 54 | patarumpu | Kaksi lyhyttä tremoloa E:llä. | patarumpu | M |
| `silta` | 53 | rytmi | Sillan kuvio: trioli ja juoksevat kahdeksasosat. | puupuhaltimet ja viulut | P K |
| `silta_lasku` | 55 | teema | Laskeva linja H, A, Gis, G. | puhaltimet tai jouset | M K |

#### 9. Sillan nousu · t. 60–65
**Kuuluu:** Matalat jouset palaavat ja nousevat portaittain. Yksi painokas sisääntulo kirkastaa orkesterin, basso jää väreilemään paikalleen ja kaikki paisuu viimeiseen työntöön.  
**Rytmi:** Kulkeva rytmi pysähtyy, mutta voima kasvaa.  
**Tunne:** uhkaava, kiristyvä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `silta_basso` | 60½ | soitin | Basso palaa ja nousee. | sellot, bassot | M |
| `silta_aksentti` | 61½ | isku | Painokas sisääntulo, ylärekisteri kirkastuu. | orkesteri | M |
| `silta_tyonto` | 64½ | paisutus | Lyhyt voimakas nousu aivan katkon edellä. | orkesteri | M |

#### 10. Ensimmäinen pysähdys · t. 66–69
**Kuuluu:** Kaikki lakkaa äkisti. Jää sellojen ja bassojen lähes kuulumaton väreily, joka ei kerro, onko se duuria vai mollia.  
**Rytmi:** Ei sykettä neljään tahtiin.  
**Tunne:** äkillinen tyhjyys; korva hakee suuntaa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `pysahdys_1` | 66 | tremolo | Pelkkä hiljainen tremolo, h-mollin dominantti ilman terssiä. | sellot, bassot | P M |

#### 11. Torvi laulaa yksin · t. 70–75
**Kuuluu:** Käyrätorvi aloittaa hyvin hiljaa, laulaen ja pehmeästi. Pitkä Ais painuu puoliaskelen, palaa ja painuu taas: duuri ja molli vuorottelevat samassa äänessä.  
**Rytmi:** Kahden tahdin hengitys: viisi neljäsosaa ylhäällä, kolme alhaalla.  
**Tunne:** yksinäinen, kaukainen, kahden vaiheilla.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `torvi` | 70 | teema | Sivuteema alkaa pp, "cantabile e dolce". | 1. torvi | P M |
| `torvi_toisto` | 72 | teema | Sama uudestaan, vielä hiljempaa. | 1. torvi | P M |
| `torvi_painuu` | 74 | teema | Linja laskeutuu pohjalle. | 1. torvi | P M |

#### 12. Torvi kurottaa ylemmäs · t. 76–81
**Kuuluu:** Torvi nousee askel kerrallaan ja laajenee korkeimpaan säveleensä. Sama puoliaskelen horjunta jatkuu nyt ylhäällä ja häipyy.  
**Rytmi:** Nousussa puolinuotteja, huipulla taas viisi ja kolme.  
**Tunne:** rohkaistuva, kaipaava, sammuva.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `torvi_nousu` | 76 | paisutus | Nousu E:ltä Cis:lle, paisuen. | 1. torvi | P M |
| `torvi_huippu` | 78 | teema | Korkein sävel, Cis. | 1. torvi | P M |
| `torvi_haipuu` | 80 | hiljennys | Toisto ppp. | 1. torvi | P M |

#### 13. Torven neljä painoa · t. 82–85
**Kuuluu:** Torvi jää yhdelle sävelelle ja painaa sitä neljä kertaa, sitoen ja melkein hiljaa. Nyt duuri on varma.  
**Rytmi:** Neljä tasaista painoa, yksi joka tahdin alussa.  
**Tunne:** päättäväinen ja samalla sammuva.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `torvi_painot` | 82, 83, 84, 85 | isku | Neljä painotettua Ais-säveltä. | 1. torvi | P M |

#### 14. Toinen pysähdys · t. 86–89
**Kuuluu:** Torvi vaikenee, ja sama väreily jää taas yksin. Esittelyn hiljaisin kohta.  
**Rytmi:** Ei sykettä neljään tahtiin.  
**Tunne:** vaaniva, pidätetty.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `pysahdys_2` | 86 | tremolo | Tremolo melkein kuulumattomissa. | sellot, bassot | P M |

#### 15. Isku hiljaisuudesta · t. 90–93
**Kuuluu:** Koko orkesteri lyö h-mollisoinnun täydellä voimalla aivan tyhjästä, viulut näppäillen. Heti perään viulut ryntäävät trioleina ylös, kaatuvat alas ja jäävät pitkälle sävelelle.  
**Rytmi:** Liikkumattomuudesta iskuun ja siitä neljäsosatrioleihin.  
**Tunne:** säikäyttävä, raju, kiihkeä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `isku_h` | 90 | isku | Yksi ff-isku. | koko orkesteri, viulut pizzicato | P M |
| `viulut_syoksy` | 91 | rytmi | Sivuteeman jatko: triolit ylös, nopea pudotus, pitkä Cis. | 1. viulut | P M |

#### 16. Torven aihe korkealla · t. 94–101
**Kuuluu:** Kuohu tyyntyy kerralla. Pitkän soinnun ja matalan Cis:n päällä korkea puupuhallin keinuttaa torven puoliaskelta, ja sama toistuu ylempää.  
**Rytmi:** Trioleista takaisin hyvin pitkiin säveliin.  
**Tunne:** outo tyyneys; torven kysymys on yhä auki.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kaiku_torvesta` | 94 | teema | Torven aihe kahdeksan tahdin ajan. | korkea puupuhallin, luultavasti huilu | P M |
| `kaiku_ylempana` | 98 | teema | Sama keinunta ylempää, Gis ja G. | korkea puupuhallin | M |

#### 17. Toinen sysäys · t. 102–109
**Kuuluu:** Isku katkaisee tyyneyden. Syöksyvä aihe palaa, alku kaksi kertaa nopeampana, ja matalat soittimet lyövät joka tahdin jälkipuoliskolle. Lopulta kolmen sävelen pätkä jankuttaa paikallaan.  
**Rytmi:** Raskas vastaisku joka tahdin toisella puolinuotilla, päällä kiireisiä pätkiä. Lopussa viisi iskua tasavälein.  
**Tunne:** hyökkäävä, pakottava, lopulta pakkomielteinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `isku_2` | 102 | isku | Äkillinen sisääntulo. | koko orkesteri | P M |
| `vastaiskut` | 102½ | rytmi | Matala isku joka tahdin jälkipuoliskolla, kahdeksan tahtia. | matalat vasket ja jouset | M K |
| `kolme_aksenttia` | 104 | isku | Kolme kovaa iskua puolinuotin välein. | orkesteri | M |
| `jankutus` | 107½ | rytmi | H, A, G yhä uudestaan, kerran tahdissa. | korkeat puhaltimet tai viulut | M K |
| `viisi_iskua` | 108½ | isku | Viisi tasaista iskua puolinuotin välein. | matalat soittimet | M |

#### 18. Hiljainen välike · t. 110–114
**Kuuluu:** Voima valuu pois. Matala Cis kumahtaa kerran tahdissa, patarumpu jyrisee hyvin hiljaa ja puupuhaltimet kokeilevat pieniä nousuja. Lopussa kaikki melkein katoaa.  
**Rytmi:** Kahdesta iskusta tahdissa yhteen.  
**Tunne:** varovainen, odottava.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `valike` | 110 | hiljennys | Sointi putoaa nopeasti. | orkesteri | M |
| `valike_syke` | 111 | pizzicato | Matala Cis kerran tahdissa, luultavasti näppäillen. | bassot | M K |
| `valike_jyrina` | 111½ | patarumpu | Hiljainen tremolo E:llä. | patarumpu | M |
| `valike_katko` | 114½ | tauko | Hetken melkein hiljaista. | – | M |

#### 19. Kolmas sysäys · t. 115–116
**Kuuluu:** Orkesteri rysähtää takaisin kesken hiljaisuuden, kaksi tahtia.  
**Rytmi:** Sama vastaisku kuin äsken: isku, ja paino tahdin jälkipuoliskolla.  
**Tunne:** yllätys, kiihko.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `isku_3` | 115 | isku | Isku ja kaksi vastaiskua. | koko orkesteri | M |

#### 20. Huokaukset fis-mollissa · t. 117–122
**Kuuluu:** Kohu väistyy. Puoliaskelen huokaus kulkee yhtä aikaa korkealla ja matalalla, alla hento väreily ja yksi matala näppäys tahdin alussa.  
**Rytmi:** Vastaiskut loppuvat. Syke kerran tahdissa, huokaukset pitkinä sävelinä.  
**Tunne:** hento, surumielinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `fis_huokaukset` | 117 | sävy | Käynti fis-mollissa. | puupuhaltimet, jouset | P M K |
| `fis_syke` | 117 | pizzicato | Matala Cis joka tahdin alussa. | bassot | M K |

#### 21. Kasvu kohti huippua · t. 123–128
**Kuuluu:** Jouset ja patarumpu alkavat väristä matalalla ja laulava linja nousee keskelle. Basso lukittuu ensin H:lle, sitten Fis:lle, ja kaikki kasvaa.  
**Rytmi:** Harvasta sykkeestä tiheään väreilyyn.  
**Tunne:** lämmin, rohkea, vastustamaton.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kasvu_h` | 123 | soitin | Patarummun tremolo H:lla ja jousten väreily täyttävät pohjan; kasvu alkaa. | jouset, patarumpu | M K |
| `kasvu_fis` | 126 | urkupiste | Basso jää Fis:lle, jännite kertyy. | matalat soittimet | M |

#### 22. Huippu: pasuunat · t. 129–131
**Kuuluu:** Koko orkesteri soi fortissimossa. Pasuunat työntyvät sen läpi pääteeman alulla.  
**Rytmi:** Pitkiä säveliä väreilyn päällä; pasuunoilla teeman pitkä, lyhyt, pitkä.  
**Tunne:** hehkuva, ylpeä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `huippu_tutti` | 129 | teema | Esittelyn suurin huippu alkaa. | koko orkesteri | P M |
| `pasuunat` | 130 | teema | Pääteeman alku pasuunoilla ff. | pasuunat | P |

#### 23. Kirjain H: jousten myrsky · t. 132–133
**Kuuluu:** Pitkät sävelet murtuvat. Kaikki jouset sahaavat lähisäveliä täydellä voimalla, ja patarumpu jyrisee.  
**Rytmi:** Sekstoleja, kuusi iskua puolinuottia kohti.  
**Tunne:** purkaus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `H_sekstolit` | 132 | rytmi | Nopeat sekstolit ff. | kaikki jouset | P M |
| `H_patarumpu` | 132 | patarumpu | Tremolo H:lla ff. | patarumpu | P M |

#### 24. Triangeli ja laukka · t. 134–139
**Kuuluu:** Triangeli alkaa helistä koko orkesterin päällä, ja väri muuttuu kerralla. Matalat jouset ja fagotit laukkaavat, neljä torvea heittelee säveliä vuoroin iskulle ja iskun väliin, viulut tiputtavat lyhyitä säveliä alaspäin. Puupuhaltimet hyppäävät mukaan puolivälissä.  
**Rytmi:** Sekstoleista laukkaan: yksi ääni ja kaksi lyhyttä. Torvet täyttävät joka toisen kahdeksasosan.  
**Tunne:** vallaton, leikkisä, kimaltava.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `triangeli_1` | 134 | triangeli | Yhtäjaksoinen tremolo ff kuusi tahtia. | triangeli | P M |
| `laukka` | 134 | rytmi | Laukkarytmi ja torvien vuorottelu alkavat. | matalat jouset, fagotit, neljä torvea, viulut | P M |
| `laukka_puupuhaltimet` | 137 | soitin | Puupuhaltimet liittyvät viulujen laskeviin säveliin ff. | huilut, oboet, klarinetit | P M |

#### 25. Fermaatti · t. 139–140
**Kuuluu:** Laukka katkeaa kesken. Kaiku häipyy, ja sitten on aivan hiljaista.  
**Rytmi:** Kaikki seis.  
**Tunne:** yllättävä, melkein ilkikurinen pysähdys.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `fermaatti` | 139½ | tauko | Fermaatti tahtiviivalla. | – | P M |

#### 26. Huilu ja fagotti · t. 140–143
**Kuuluu:** Yksi pehmeä lautasen kosketus avaa uuden tilan. Huilu ja fagotti soittavat saman kiertelevän linjan kahden oktaavin päässä toisistaan, ja viulut väreilevät tuskin kuuluvasti.  
**Rytmi:** Pitkiä säveliä, ei sykettä.  
**Tunne:** ontto, salaperäinen, etäinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `lautanen_hiljaa` | 140 | lautanen | Yksi hiljainen isku, joka jää soimaan. | lautanen | P M |
| `paatos_huilu` | 140 | teema | Päätösteema 1 kevyenä. | huilu, fagotti, viulujen tremolo | P M |
| `paatos_altto` | 143 | rytmi | Alttoviulut tuovat väreilyyn triolisykkeen. | alttoviulut | P M |

#### 27. Kirjain I: sellot laulavat · t. 144–147
**Kuuluu:** Sama teema siirtyy selloille, laulavana ja tummana. Fagotit, kaksi torvea ja yksi trumpetti pitävät sointua hyvin hiljaa.  
**Rytmi:** Pitkä laulu, alla alttoviulujen trioliväreily.  
**Tunne:** lämmin, kaihoisa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `I_sellot` | 144 | teema | Päätösteema 1 tummana. | sellot, fagotit, torvet, trumpetti | P M |

#### 28. Kaksi huokausta · t. 148–149
**Kuuluu:** Viulut, alttoviulut ja sellot huokaisevat yhdessä lyhyen triolin ja vaikenevat. Sitten toisen.  
**Rytmi:** Neljäsosatrioli ja tauko, kahdesti.  
**Tunne:** pysäyttävä, kysyvä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `huokaus_a` | 148 | teema | Päätösteema 2: ensimmäinen huokaus. | jouset | P M |
| `huokaus_b` | 149 | teema | Toinen huokaus. | jouset | P M |

#### 29. Nikottelu · t. 150–153
**Kuuluu:** Huokaus puristuu puoleen ja toistuu kahdesti tahdissa, nousten koko ajan. Pasuunat ja tuuba tönäisevät hiljaa iskulla ja heti sen jälkeen. Lopussa puupuhaltimet vastaavat samalla triolilla.  
**Rytmi:** Kahdeksasosatrioleja, seitsemän purskausta peräkkäin.  
**Tunne:** nikotteleva, kinasteleva, leikkisä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `nikottelu` | 150 | rytmi | Purskaukset alkavat. | jouset, pasuunat, tuuba | P M |
| `nikottelu_vastaus` | 152½ | soitin | Puupuhaltimien vastaus. | oboe, klarinetti, fagotti | P M |

#### 30. Kolme muistoa · t. 154–167
**Kuuluu:** Purskeet loppuvat kuin seinään. Kolme teemaa käy läpi takaperin, kukin yhdellä soittimella: huilulla päätösteema, oboella torven aihe, klarinetilla pääteeman alku, nyt duurissa. Klarinetti jää yhteen säveleen.  
**Rytmi:** Pitkiä säveliä hiljaisen väreilyn päällä. Säestys katkeaa kahdesti ja lakkaa.  
**Tunne:** muisteleva, hiljenevä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `muisto_huilu` | 154 | teema | Päätösteema 1. | huilu | P M |
| `muisto_oboe` | 158 | teema | Torven horjuva puoliaskel, kaksi aaltoa. | oboe | P K |
| `muisto_klarinetti` | 161 | teema | Pääteeman alku p, duurissa. | klarinetti | P M |
| `muisto_pysahtyy` | 164 | rytmi | Liike lakkaa, yksi sävel soi. | klarinetti | P M |

#### 31. Torvisointu · t. 168–171
**Kuuluu:** Neljä torvea pitää hyvin hiljaista duurisointua neljä tahtia. Puolivälissä viulut hiipivät väreillen mukaan, kuin jokin alkaisi sen takana.  
**Rytmi:** Pelkkä pito, sitten hiljainen trioliväreily.  
**Tunne:** hämärä, lämmin, odottava.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `torvisointu_dis` | 168 | sävy | Dis-duurisointu pp. | neljä torvea | P M |
| `viulut_hiipivat` | 170½ | tremolo | Triolitremolo ppp. | 1. viulut | P M |

### KEHITTELY (t. 172–333)

Pääteema hajoaa paloiksi ja kulkee vieraissa sävellajeissa. Musiikki jää kahdesti junnaamaan yhdelle sävelelle. Lopuksi jännite kasvaa pitkän G:n päällä suurimpaan huippuun tähän asti, ja sen takana odottaa E-duuri.

#### 32. Kirjain K: kaanon · t. 172–181
**Kuuluu:** Torvien duurisointu kääntyy samalla hetkellä es-molliksi, ja yksi torven sävel jää soimaan pohjalle. Klarinetti aloittaa pääteeman melkein kuulumattomissa, ja toinen ääni lähtee sen perään ennen kuin ensimmäinen ehtii loppuun. Ääniä tulee lisää, ja lopulta sellot nousevat laulamaan.  
**Rytmi:** Sama rytmi porrastettuna, alla trioliväreily.  
**Tunne:** salaperäinen, kuin takaa-ajo hämärässä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `K_kaanon` | 172 | teema | Pääteeman alku kaanonina, es-molli, ppp. | klarinetit | P L M |
| `K_tihenee` | 175½ | soitin | Uusia, korkeampia ääniä kaanoniin. | puupuhaltimet, jouset | M K |
| `K_sellot` | 180 | teema | Laulava linja nousee kudoksen alta. | sellot | M K |

#### 33. Askellus · t. 182–187
**Kuuluu:** Bassot näppäilevät ja kaksi torvea astuu samoja neljäsosia hyvin hiljaa. Ylhäällä kaksi huilua täydentää toistensa trioleja, oboet ja fagotit kiertävät omiaan, ja jouset väreilevät. Lopussa oboet alkavat jo hakata yhtä säveltä.  
**Rytmi:** Alla kaksi tasaista askelta tahdissa, päällä kolmijako: kaksi eri sykettä päällekkäin.  
**Tunne:** hiipivä, vääjäämätön, hieman ilkikurinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `askellus` | 182 | rytmi | Askellus alkaa, ppp. | bassot pizzicato, kaksi torvea, puupuhaltimet, jousten tremolo | P M |
| `askellus_katko` | 187½ | isku | Lyhyt aksentti, johon kaikki loppuu. | koko kudos | P M |

#### 34. Yksi sävel hakkaa · t. 188–190
**Kuuluu:** Muut lakkaavat. Huilut pitävät yhtä säveltä, ja oboe hakkaa samaa nuottia taukoamatta.  
**Rytmi:** Sekstoleja yhdellä sävelellä, kuusi puolinuottia kohti.  
**Tunne:** itsepintainen, hypnoottinen; kuin ajatus, joka jäi kiinni.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `hakkaus` | 188 | rytmi | Toistuva sävel jää yksin. | oboe, huilut | P L M |

#### 35. Askellus palaa · t. 191–196
**Kuuluu:** Jouset, näppäykset ja torvet palaavat yhtäkkiä, ja sellojen laulu on nyt selvästi esillä.  
**Rytmi:** Sama kahden askelen syke ja kolmijako.  
**Tunne:** liike käynnistyy uudelleen, painokkaampana.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `askellus_2` | 191 | rytmi | Askellus palaa. | jouset, bassot pizzicato, torvet | P M |
| `sellot_esiin` | 191 | teema | Laulu tuodaan esiin. | sellot | P M |

#### 36. Hakkaus liukuu alas · t. 197–200
**Kuuluu:** Askellus katkeaa toisen kerran, ja hakkaava sävel jää taas yksin. Se painuu puoliaskelen ja kääntää sävellajin.  
**Rytmi:** Vain toistuva sävel.  
**Tunne:** pidätetty, kääntymäisillään.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `hakkaus_2` | 197 | rytmi | Toinen paikalleen jääminen. | oboe, huilut | P M |
| `hakkaus_liukuu` | 198 | sävy | Sävel painuu ja vie kohti fis-mollia. | oboet | P M |

#### 37. Fis-urkupiste ja triangeli · t. 201–213
**Kuuluu:** Matala Fis syttyy ja pysyy 21 tahtia. Sen päällä pääteema kiertää taas kaanonina äänestä toiseen, ja triangeli kilahtaa hiljaa kaksi kertaa tahdissa.  
**Rytmi:** Liikkumaton basso, tasainen kilahdus, porrastetut sisääntulot parin tahdin välein.  
**Tunne:** vireä, leikkisä takaa-ajo, jonka alla on silti painoa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `fis_urkupiste` | 201 | urkupiste | Fis pohjalla 21 tahtia. | matalat jouset | P M |
| `triangeli_2` | 201 | triangeli | Yksittäisiä hiljaisia lyöntejä, kaksi tahdissa. | triangeli | M |
| `kaanon_fis` | 202 | teema | Kaanon fis-mollissa alkaa. | puupuhaltimet, jouset | P M |
| `kaanon_fis_2` | 205½ | soitin | Uusi kierros sisääntuloja. | puupuhaltimet, jouset | M K |
| `kaanon_fis_3` | 210½ | soitin | Kolmas kierros, äänet lähempänä toisiaan. | puupuhaltimet, jouset | M K |

#### 38. Kaanonin huippu · t. 214–221
**Kuuluu:** Äänet kasautuvat ylös, ja triangelin lyönnit sulavat yhtenäiseksi helinäksi, joka häipyy. Jouset ja puhaltimet leimahtavat vielä kerran, ja sointi putoaa melkein tyhjiin.  
**Rytmi:** Lyönneistä tremoloon; lopuksi liike katoaa.  
**Tunne:** riemukas, sitten äkillinen notkahdus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kaanon_huippu` | 214 | paisutus | Kaanonin voimakkain kohta. | puupuhaltimet, jouset | M |
| `triangeli_trilli` | 214½ | triangeli | Lyönnit muuttuvat tremoloksi. | triangeli | M |
| `fis_leimahdus` | 218 | paisutus | Nousevia kuvioita pitkän soinnun päällä. | jouset, puupuhaltimet | M K |
| `fis_notkahdus` | 221½ | hiljennys | Sointi putoaa sekunnissa. | – | M |

#### 39. Nousu iskuun · t. 222–226
**Kuuluu:** Matalat palaavat rajusti ja kiipeävät askel askeleelta. Nousu päättyy terävään iskuun, jonka päältä sävelet syöksyvät ylös.  
**Rytmi:** Tihenevät askeleet, sitten isku.  
**Tunne:** vyöryvä, kiristyvä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `nousu_fis` | 222½ | paisutus | Portaittainen nousu. | matalat jouset, orkesteri | M |
| `isku_fis` | 226 | isku | Kadenssi fis-molliin. | koko orkesteri | P M |

#### 40. c-molli: kaksi aikaa päällekkäin · t. 227–235
**Kuuluu:** Isku sammuu ja alta paljastuu hiljainen, tiheä kudos. Huilut ja yläjouset kutovat nopeaa kuviota, matalat sykkivät pehmeästi, ja sisällä kulkee pääteema kaksi kertaa hitaampana.  
**Rytmi:** Nopeita trioleja, tasainen syke ja hyvin hidas laulu yhtä aikaa.  
**Tunne:** vakava, etäinen; levoton hiljaisuus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `c_kudos` | 227 | rytmi | Tiheä kudos ja pehmeä syke alkavat. | huilut, yläjouset, matalat jouset | P M |
| `c_teema` | 229 | teema | Pääteema kaksinkertaisin aika-arvoin, pp. | puhaltimet | P K |
| `c_matala` | 234 | soitin | Täysi tumma sointu astuu alle. | matalat soittimet | M |

#### 41. Hidas teema kasvaa · t. 236–247
**Kuuluu:** Pehmeän matalan iskun jälkeen hidas teema soi täyteläisempänä. Väri painuu as-molliin, ja torven aihe vilahtaa. Lopuksi yksi kaari nousee matalalta ja laskeutuu takaisin.  
**Rytmi:** Pitkät sävelet matalalla, tiheä liike ylhäällä.  
**Tunne:** leveä, painava, huokaus lopussa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `c_isku` | 235½ | isku | Pehmeä isku G:llä. | matalat soittimet | M |
| `c_teema_taysi` | 236 | teema | Hidas teema täyteläisenä. | matalat puhaltimet ja jouset | M K |
| `as_molli` | 242 | sävy | As-molli; viittaus torven aiheeseen. | – | P M |
| `c_kaari` | 244 | teema | Kaari matalalta ylös ja takaisin. | sellot, fagotit | M K |

#### 42. Kirjain O: G alkaa jylistä · t. 248–258
**Kuuluu:** Basso lukittuu G:lle ja pysyy siinä 46 tahtia. Huilu aloittaa hiljaa kirkkaan melodian, joka on pääteeman sukua mutta kuulostaa uudelta. Se nousee kahdesti esiin ja vetäytyy, ja lopussa asteikko pyyhkäisee ylös.  
**Rytmi:** Väreily ei lakkaa. Aihe tulee lyhyinä aaltoina.  
**Tunne:** valo syttyy, mutta pohja jännittää.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `O_urkupiste` | 248 | urkupiste | G pohjalla 46 tahtia. | matalat jouset | P M |
| `O_huilu` | 248 | teema | Pääteeman muunnos p. | huilu, puupuhaltimet | P M |
| `purkaus_1` | 251 | paisutus | Ensimmäinen lyhyt aalto. | puupuhaltimet | M K |
| `purkaus_2` | 253½ | paisutus | Toinen, kirkkaampi aalto. | puupuhaltimet, jouset | M K |
| `O_juoksu` | 257 | juoksu | Hyvin nopea asteikko ylös. | viulut, puupuhaltimet | M |

#### 43. Triangelin helinä · t. 259–265
**Kuuluu:** Laskevan juoksun jälkeen voima vetäytyy, ja triangeli helisee katkotta kuutisen tahtia.  
**Rytmi:** Tremolo ylhäällä, jylinä alhaalla.  
**Tunne:** kimalteleva; henki kerätään uudelleen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `O_juoksu_alas` | 259 | juoksu | Nopea kuvio valuu alas. | huilut, oboet | M K |
| `triangeli_3` | 260 | triangeli | Yhtäjaksoinen tremolo. | triangeli | M |

#### 44. Kaksi suurta purkausta · t. 266–278
**Kuuluu:** Aihe lähtee matalalta, kiipeää ja purkautuu täyteen huutoon. Se vetäytyy ja tekee saman uudestaan korkeammalta. Juuri ennen kumpaakin huippua orkesteri syöksyy juoksulla ylös.  
**Rytmi:** Neljän tahdin nousu ja kahden tahdin pito, kahdesti.  
**Tunne:** kiihkeä, yhä uhkaavampi.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `purkaus_3` | 266 | paisutus | Nousu alkaa. | matalat puhaltimet, jouset | M K |
| `purkaus_3_huippu` | 270 | isku | Ensimmäisen purkauksen huippu; kirkkaus syttyy jo tahtia aiemmin. | koko orkesteri, vasket | M |
| `purkaus_4` | 272 | paisutus | Sama nousu uudestaan. | matalat puhaltimet, jouset | M K |
| `purkaus_4_huippu` | 276 | isku | Toisen, terävämmän purkauksen huippu; kirkkaus syttyy jo tahtia aiemmin. | koko orkesteri, vasket | M |
| `viime_notkahdus` | 278 | hiljennys | Vain jylinä ja väreily jäävät. | – | M |

#### 45. Viimeinen paisutus · t. 279–284
**Kuuluu:** Juoksu toisensa jälkeen syöksyy ylös, jokainen edellistä korkeammalle. Vasket liittyvät pitkillä äänillä, ja lautanen räjäyttää huipun.  
**Rytmi:** Nousuja noin tahdin välein.  
**Tunne:** vastustamaton.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `loppupaisutus` | 279 | paisutus | Kasvu kohti kehittelyn huippua. | koko orkesteri | P M |
| `lautanen_1` | 284 | lautanen | Osan ensimmäinen kova lautasisku. | lautaset | M |

#### 46. Laskevat mollisoinnut · t. 285–295
**Kuuluu:** Huipulla koko orkesteri lyö leveän mollisoinnun, ja sitten kolme kertaa uuden, aina alempaa.  
**Rytmi:** Kolmen tahdin askeleita, neljä peräkkäin.  
**Tunne:** murskaava, vajoava, lopullinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `ketju_1` | 285 | isku | Kehittelyn huippusointu. | koko orkesteri | P M |
| `ketju_2` | 288 | isku | Toinen sointu, alempana. | koko orkesteri | P M |
| `ketju_3` | 291 | isku | Kolmas sointu. | koko orkesteri | P M |
| `ketju_4` | 294 | isku | Neljäs; basso irtoaa viimein G:ltä. | koko orkesteri | P M |

#### 47. E-duuri · t. 296–300
**Kuuluu:** Ketjun päässä pitäisi odottaa e-molli, mutta tulee E-duuri. Lautanen lyö, patarumpu jyrisee, ja sointu jää seisomaan ja hiljenee.  
**Rytmi:** Kaikki liike lakkaa yhteen sointuun.  
**Tunne:** häikäisevä yllätys, vapautus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `E_duuri` | 296 | sävy | E-duurisointu, joka kestää 14 tahtia. | koko orkesteri | P M |
| `lautanen_2` | 296 | lautanen | Toinen kova lautasisku, soinnun ensimmäisellä hetkellä. | lautaset | M |
| `E_patarumpu` | 296½ | patarumpu | Tremolo E:llä, häipyy soinnun mukana. | patarumpu | M |
| `E_hiipuu` | 298 | hiljennys | Sointu hiljenee tasaisesti. | koko orkesteri | M |

#### 48. Näppäykset · t. 300–309
**Kuuluu:** Soinnun sisältä alkaa kuulua jousten näppäyksiä, lukemattomia pieniä pisteitä hiljaisen valon sisällä.  
**Rytmi:** Kevyt tasainen rapina, kolme tai neljä näppäystä tahdissa.  
**Tunne:** hiipivä, varovainen, leikkisä; hetki ilman painoa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `pizzicatot` | 300 | pizzicato | Näppäykset alkavat erottua soinnusta. | jouset | L M |
| `pizzicatot_yksin` | 304 | pizzicato | Sointu on jo niin hiljainen, että näppäykset erottuvat yksinään. | jouset | M |

#### 49. Kirjain S: teema duurissa · t. 310–316
**Kuuluu:** Näppäysten päälle syttyy pitkä korkea E, ja pääteema lähtee liikkeelle duurissa. Se pysähtelee ja kääntyy alas. Lopussa matalissa käy tumma aalto, ja näppäykset loppuvat.  
**Rytmi:** Pitkä sävel, sitten epäröiviä liikahduksia; näppäykset jatkuvat alla.  
**Tunne:** valoisa, arka. Ainoa kerta, kun pääteema soi kokonaan duurissa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `S_teema` | 310 | teema | Pääteema E-duurissa. | yläpuupuhaltimet | P M |
| `S_matala` | 315½ | soitin | Tumma aalto alhaalla. | sellot, bassot | M K |
| `pizzicatot_loppu` | 316½ | pizzicato | Viimeinen selvä näppäys. | jouset | M |

#### 50. Puupuhaltimet yksin · t. 317–325
**Kuuluu:** Pohja katoaa. Puupuhaltimet jatkavat keskenään, hapuilevat samoja säveliä, painottavat kaksi sointua ja jäävät pitkään pitoon.  
**Rytmi:** Syke on poissa; lopussa kaksi painotettua puolinuottia ja pito.  
**Tunne:** kyselevä, hauras.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `puupuhaltimet_yksin` | 317 | soitin | Muut vaikenevat. | puupuhaltimet | P M |
| `puupuhaltimet_painot` | 323 | isku | Kaksi painotettua sointua. | puupuhaltimet | P M |
| `puupuhaltimet_pito` | 324 | hiljennys | Pitkä sointu ohenee. | puupuhaltimet | P M |

#### 51. Väärä alku · t. 326–333
**Kuuluu:** Alttoviulut, sellot, bassot ja fagotit aloittavat pääteeman kuin kertaus alkaisi, mutta väärältä säveleltä. Teema ei pääse eteenpäin, vaan jää keinumaan kahden sävelen väliin ja paisuu.  
**Rytmi:** Puolinuotteja, jotka sidotaan tahtiviivan yli; paikallaan keinuva syke.  
**Tunne:** tumma, hapuileva; melkein vitsi ja samalla uhka.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `vaara_alku` | 326 | teema | Pääteeman alku väärältä asteelta, mf. | alttoviulut, sellot, bassot, fagotit | P M |
| `vaara_alku_keinuu` | 328 | rytmi | Teema jää keinumaan paikalleen. | matalat jouset, fagotit | P M |
| `vaara_alku_paisuu` | 330 | paisutus | Paisutus suoraan kertaukseen. | matalat jouset, fagotit | P M |

### KERTAUS (t. 334–493)

Samat aiheet samassa järjestyksessä, mutta ilman alun hiljaisuutta, leveämpinä ja raskaampina. Torven laulu kasvaa kertauksen suurimmaksi nousuksi, ja sen jälkeen jää vain yksi hiljainen, tasainen näppäys.

#### 52. Kirjain T: kertaus · t. 334–341
**Kuuluu:** Paisutus purkautuu suoraan teemaan. Johdantoa ja klarinettia ei ole: koko jousisto laulaa heti voimakkaasti, pasuunat ja tuuba hiljaa alla.  
**Rytmi:** Leveä laulu ja kulkeva basso, ei alun keinuntaa.  
**Tunne:** paluu täydellä painolla, vakavampi kuin alussa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `T_kertaus` | 334 | teema | Pääteema f, kuten kirjaimessa A. | jouset | P M |
| `T_patarumpu` | 334 | patarumpu | Lyhyt tremolo E:llä. | patarumpu | P M |
| `T_pasuunat` | 334 | soitin | Hiljainen sointu teeman alla. | pasuunat, tuuba | P |
| `T_kaari` | 338 | paisutus | Neljäsosat ylös huipulle ja takaisin. | jouset | P M |
| `T_syoksy` | 341½ | juoksu | Sama syöksy toiseen lauseeseen kuin esittelyssä. | jouset | M |

#### 53. Toinen lause ja nousu · t. 342–355
**Kuuluu:** Teeman jatko koko orkesterilla. Sointi vetäytyy hetkeksi ja paisuu sitten jyrkästi.  
**Rytmi:** Kuten esittelyssä: leveä laulu, tihenevä basso.  
**Tunne:** sitkeä, vääjäämätön.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `T_jatko` | 342 | teema | Pääteeman jatko. | jouset, puupuhaltimet, torvet | P M |
| `T_basso_askeltaa` | 348 | rytmi | Basso alkaa vaihtaa säveltä tiheään. | sellot, bassot | M |
| `T_vetaytyy` | 350½ | hiljennys | Hetken notkahdus. | orkesteri | M |
| `T_paisutus` | 354 | paisutus | Jyrkkä nousu lautaseen. | koko orkesteri | M |

#### 54. Teeman huippu ja lautanen · t. 356–359
**Kuuluu:** Pääteema yltää korkeimpaan kohtaansa, ja nyt lautanen lyö sen päälle. Esittelyssä samassa kohdassa sitä ei ollut.  
**Rytmi:** Pitkä sävel ylhäällä, tiheä liike alhaalla.  
**Tunne:** avara ja raju.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `lautanen_3` | 356 | lautanen | Kolmas kova lautasisku, teeman huippu. | lautaset, koko orkesteri | P M |

#### 55. Laajennus · t. 360–371
**Kuuluu:** Kertaus ei laskekaan niin kuin esittelyssä. 1. viulut jäävät huipulle ja laulavat oktaavia ylempää sillan aihetta hidastettuna. Vasta sitten voima valuu pois.  
**Rytmi:** Sillan juoksevista kahdeksasosista on tullut neljäsosia ja puolinuotteja. Basso lyö puolinuotin välein.  
**Tunne:** pakahtuva, sitten laantuva.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `laajennus` | 360 | teema | Sillan aihe leveänä ff. | 1. viulut, koko orkesteri | P M |
| `laajennus_trioli` | 362 | rytmi | Leveä neljäsosatrioli kesken laulun. | 1. viulut | P |
| `laajennus_laskee` | 367 | hiljennys | Pitkä hiljennys. | koko orkesteri | P M |

#### 56. Silta huilulla · t. 372–375
**Kuuluu:** Raskas sointi häviää. Huilu heittelee sillan alkuperäistä kuviota laskevina ryöppyinä, sellot pitävät tuskin kuuluvaa sointua ja bassot yhtä pitkää säveltä.  
**Rytmi:** Kahdeksasosatrioli ja juoksevat kahdeksasosat liikkumattoman pohjan päällä.  
**Tunne:** leijuva, kevyt.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `silta_huilu` | 372 | rytmi | Sillan kuvio mp. | huilu, sellot, bassot | P M |
| `dominantti` | 372 | urkupiste | Pitkä dominantti jää pohjalle yli kolmeksikymmeneksi tahdiksi. | matalat jouset | P M |

#### 57. Torven laulu jousilla · t. 376–
**Kuuluu:** Torven sivuteema palaa jousten laulamana, lämpimänä ja lähellä. Sama horjuva puoliaskel, sama kahden tahdin hengitys. Laulu käy askelen alempana ja nousee sitten ylemmäs.  
**Rytmi:** Viisi neljäsosaa ja kolme, kuten torvella.  
**Tunne:** kaipaava, avoimempi kuin torvi.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `laulu` | 376 | teema | Sivuteema alkaa, Dis ja D. | jouset oktaaveissa | P M |
| `laulu_laskee` | – | teema | Askelen alempana, Cis. | jouset | M |
| `laulu_fis` | – | teema | Noussut Fis:lle; sama horjunta ylempänä. | jouset | M |

#### 58. Laulu kiipeää
**Kuuluu:** Laulu nousee portaittain. Jokaisella huipulla se horjuu taas saman puoliaskelen, mutta aina korkeammalla, ja sointi täyttyy.  
**Rytmi:** Nousut tasaisina puolinuotteina, huipuilla pitkiä säveliä.  
**Tunne:** toiveikas, sitkeä, kertyvä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `laulu_nousu` | – | paisutus | Portaittainen nousu. | jouset | M |
| `laulu_a` | – | teema | Huippu A, keinunta A:n ja H:n välillä. | jouset | M |
| `laulu_kaantyy` | – | teema | Laulu painuu mutkan kautta alas ja nousee taas. | jouset | M |
| `laulu_c` | – | teema | Ylimmäs askel: C ja H. | jouset, puhaltimet | M |
| `pitka_paisutus` | – | paisutus | Kasvu lähtee toden teolla. | jouset, puhaltimet | M |

#### 59. Laulu e-mollissa ja patarummun kutsu · n. 408–
**Kuuluu:** Nousu saapuu korkealle E:lle, ja pohja vaihtuu H:hon. Viulut laulavat sivuteeman jatkon e-mollissa, leveänä: ensimmäinen sävel kestää kaksi tahtia. Patarumpu lyö alle kolmen iskun kutsun, joka toistuu aina kahden tahdin päästä.  
**Rytmi:** Tahtilaji vaihtuu 6/4:ään: kaksi leveää iskua, kummassakin kolme neljäsosaa. Patarummun kutsu on kolme tasaista neljäsosaa.  
**Tunne:** majesteettinen, runolaulun tapaan toistava, vääjäämätön.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `laulu_e_molli` | n. 408 | teema | Sivuteeman jatko e-mollissa. | viulut | P L M |
| `tahtilaji_6_4` | n. 408 | rytmi | Kahdesta puolinuotista kahteen kolmijakoiseen iskuun. | koko orkesteri | L M |
| `h_urkupiste` | n. 408 | urkupiste | H pohjalla koko nousun ajan. | matalat jouset, vasket | M |
| `patarumpukutsu` | – | patarumpu | Kolme lyöntiä H:lla, 16 kertaa kahden tahdin välein. | patarumpu | M |

#### 60. Laulun kaaret
**Kuuluu:** Laulu tekee kolme suurta kaarta. Ensimmäinen nousee ja painuu D:lle asti, toinen ja kolmas tuovat lisää soittimia ja kirkkautta. Sitten väri tummuu, mutta voima pysyy.  
**Rytmi:** Kutsu jatkuu alla samana; laulun sävelet toistuvat tiheinä.  
**Tunne:** ylväs, itsepäinen, lopulta painostava.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kaari_1` | – | teema | Ensimmäinen kaari: E:stä ylös C:hen ja alas. | viulut | M |
| `kaari_1_huippu` | – | teema | Ensimmäisen kaaren huippu. | viulut | M |
| `kaari_d` | – | sävy | Linja painuu D:lle ja viipyy siinä. | viulut | L M |
| `kaari_2` | – | paisutus | Toinen kaari. | puhaltimet liittyvät | M K |
| `kaari_2_e` | – | teema | Melodia jää takomaan E:tä. | viulut, puhaltimet | M |
| `kaari_3` | – | paisutus | Kolmas kaari, ylärekisteri syttyy. | korkeat puhaltimet, viulut | M K |
| `kaari_huippu` | – | teema | Kirkkain kohta. | koko orkesteri | M |
| `kaari_tummuu` | – | hiljennys | Ylimmät äänet pois, pohja jää jauhamaan. | koko orkesteri | M |
| `kaari_4` | – | teema | Vielä yksi nousu. | viulut, puhaltimet | M K |

#### 61. Väistö ja läpimurto
**Kuuluu:** Ylä-äänet katoavat äkkiä. Patarummun kutsu tulee melkein yksin, ja seuraavalla kerralla se ei lopu kolmeen vaan jatkuu jyrinäksi, jonka päälle koko orkesteri hyppää.  
**Rytmi:** Kolme lyöntiä, kolme lyöntiä, ja sitten tremolo.  
**Tunne:** henkeä pidättävä, sitten läpimurto.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `vaisto` | – | hiljennys | Jää pitkä H ja patarumpu. | orkesteri | M |
| `kutsu_yksin` | – | patarumpu | Kutsu melkein ilman muita. | patarumpu | M |
| `lapimurto` | – | isku | Kutsu muuttuu tremoloksi ja orkesteri tulee päälle. | patarumpu, koko orkesteri | M |
| `lapimurto_ylhaalla` | – | soitin | Korkeat äänet liittyvät patarummun tremoloon. | korkeat puhaltimet, viulut | M K |

#### 62. Viimeinen nousu
**Kuuluu:** Koko orkesteri soi, ja patarumpu jyrisee katkotta. Melodia kiertää C:n ja H:n ympärillä, kunnes viulut ja puhaltimet juoksevat asteikkoa ylös korkealle H:lle ja jäävät siihen.  
**Rytmi:** Tiheää väreilyä, sitten yksi pitkä juoksu ja pito.  
**Tunne:** pakahtuva odotus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `nousu_kirkas` | – | soitin | Uusi korkea kerros. | yläpuhaltimet, viulut | M K |
| `juoksu_huipulle` | – | juoksu | Asteikko ylös. | viulut, yläpuhaltimet | M |
| `huippu_h` | – | paisutus | Pidetty korkea H, voima kasvaa yhä. | koko orkesteri | M |

#### 63. Lautanen ja pauhu
**Kuuluu:** Lautanen lyö, ja orkesteri astuu vielä portaan voimakkaammaksi. Kaikki pauhaa H:n päällä, eikä sointu purkaudu.  
**Rytmi:** Pelkkää tiheää väreilyä ja jyrinää.  
**Tunne:** valtava, ylivuotava.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `lautanen_4` | – | lautanen | Neljäs kova lautasisku. | lautaset | M |
| `pauhu` | – | soitin | Täysi voima paikallaan. | koko orkesteri | M |

#### 64. Katko
**Kuuluu:** Orkesteri lakkaa kerralla. Vain kaiku häipyy.  
**Rytmi:** Tauko.  
**Tunne:** pudotus tyhjään.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `katko` | – | tauko | Kaikki loppuu kesken jännitteen. | – | M |

#### 65. Syke · n. 457–
**Kuuluu:** Hiljaisuuteen jää matala näppäys. Bassot lyövät samaa H:ta pehmeästi ja täysin tasaisesti, kaksi kertaa tahdissa, eikä se muutu kertaakaan ennen koodaa. Päällä viulut väreilevät hyvin hiljaa, ja pieniä nousuja hiipii esiin yksi kerrallaan.  
**Rytmi:** Kolmijakoinen vyöry on vaihtunut tasaiseen kahteen. Lyönti on hidas kuin rauhallinen sydän.  
**Tunne:** uupunut, valpas; elämä jatkuu hiljaa.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `syke` | n. 457 | pizzicato | Tasainen näppäys H:lla alkaa. | bassot, ehkä sellot | M |
| `syke_viulut` | – | tremolo | Hyvin hiljainen korkea väreily. | viulut | M K |
| `syke_nousut` | – | juoksu | Lyhyitä hiljaisia nousuja. | jouset | M |
| `syke_linja` | – | teema | Linja hivuttautuu puoliaskelin H:sta ylöspäin. | viulut | M |

#### 66. Huokaus sykkeen päällä
**Kuuluu:** Keskelle tulee lämpimämpi ääni, joka keinuu taas puoliaskelta, ensin matalammalta, sitten Dis:n ja D:n väliä. Lopussa nopea nousu leimahtaa ja katkeaa kesken.  
**Rytmi:** Kaksi sykkeen lyöntiä kullekin sävelelle.  
**Tunne:** valittava, paikalleen jäänyt.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `syke_keski` | – | soitin | Keskirekisteri täyttyy. | puhaltimet tai alttoviulut | M K |
| `syke_huokaus` | – | teema | Dis ja D vuorotellen. | puhaltimet tai jouset | M K |
| `syke_aalto` | – | paisutus | Hiljainen kuvio kohahtaa hetkeksi. | jouset | M K |
| `syke_leimahdus` | – | juoksu | Nopea nousu, joka katkeaa. | jouset | M |

#### 67. Sammuminen · t. –493
**Kuuluu:** Äänet jäävät pois yksi toisensa jälkeen. Viimeinen pitkä sävel loppuu, ja jäljellä on vain näppäys, joka vaimenee kuulumattomiin.  
**Rytmi:** Sama syke koko ajan, yhä hiljempaa.  
**Tunne:** osan hiljaisin kohta; ei tiedä, lyökö vielä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `syke_ohenee` | – | hiljennys | Äänet jäävät pois. | jouset, puhaltimet | M |
| `syke_viimeinen_aani` | – | teema | Viimeinen pitkä sävel, Dis. | puhaltimet tai alttoviulut | M K |
| `syke_yksin` | – | pizzicato | Pelkkä syke häipyy. | bassot, ehkä sellot | M |

### KOODA (t. 494–559)

Pääteema palaa kaksi kertaa hitaampana ja koko orkesterin voimalla. Sen jälkeen huokaus toistuu, voima romahtaa ja osa päättyy kolmeen hiljaiseen sointuun ja yhteen pieneen lauseeseen.

#### 68. Teema jättiläisenä · t. 494–501
**Kuuluu:** Koko orkesteri lyö fortissimon hiljaisuuteen. Puupuhaltimet ja vasket julistavat pääteeman kaksinkertaisin aika-arvoin: pitkä E, lyhyt H, oktaavin huippu ja raskas lasku. Basso astuu joka sävelen alla ja patarumpu jyrisee.  
**Rytmi:** Jokainen melodian sävel on oma iskunsa.  
**Tunne:** juhlallinen ja murskaava. Ei enää laulu vaan julistus.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kooda` | 494 | isku | Suurin äkillinen muutos koko osassa. | koko orkesteri, patarumpu | P M |
| `kooda_kohotahti` | 495½ | isku | Lyhyt sävel ennen huippua. | koko orkesteri | P M |
| `kooda_oktaavi` | 496 | teema | Oktaavin huippu: sama hyppy kuin klarinetilla alussa. | puupuhaltimet, vasket | P L M |
| `kooda_patarumpu` | 497½ | patarumpu | Patarumpu lyö laskun käyntiin. | patarumpu | M |
| `kooda_lasku` | 498, 499, 500, 501 | isku | Neljä leveää askelta alas. | koko orkesteri | P M |

#### 69. Huokaukset H:n päällä · t. 502–
**Kuuluu:** Julistus päättyy lyhyeen lyöntiin, ja basso jää H:lle. Ylhäällä päätösteeman huokaus palaa hätäisenä, kerta toisensa jälkeen.  
**Rytmi:** Leveistä iskuista tiheään kuohuntaan; huokaus noin kerran tahdissa.  
**Tunne:** hätäinen, kertyvä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kooda_h_pohja` | 502 | urkupiste | H jää pohjalle. | matalat jouset, vasket | P M |
| `kooda_huokaukset` | – | teema | Toistuva laskeva huokaus. | korkeat puhaltimet tai viulut | M K |

#### 70. Toinen julistus
**Kuuluu:** E-molli palaa täydellä voimalla. Kolme raskasta askelta, ja sitten basso laskeutuu sävel säveleltä E:stä G:hen soinnun vaihtuessa joka askelella.  
**Rytmi:** Leveitä iskuja, väli vaihtelee.  
**Tunne:** marssimainen, vääjäämätön.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `kooda_2` | – | isku | Julistus alkaa uudestaan. | koko orkesteri, patarumpu | M |
| `kooda_askeleet` | – | isku | Kolme tasaista askelta. | koko orkesteri | M |
| `kooda_basso_laskee` | – | isku | Basso laskeutuu E, D, C, H, G. | matalat jouset ja vasket, orkesteri | M |

#### 71. F-duuri
**Kuuluu:** Sointu vaihtuu F-duuriin, joka ei kuulu tähän. Voima hellittää vähän, ja huokaus toistuu ylhäällä tahti tahdilta.  
**Rytmi:** Paikallaan pysyvä sointu ja säännöllinen huokaus.  
**Tunne:** vieras valo, pysähtynyt hehku.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `F_duuri` | – | sävy | F-duurisointu, F pohjalla. | koko orkesteri | M |
| `F_huokaukset` | – | teema | Huokaus seitsemän kertaa. | korkeat puhaltimet tai viulut | M K |

#### 72. Loppuisku ja suuri tauko
**Kuuluu:** Koko orkesteri ja patarumpu lyövät lyhyesti, ja sointi katkeaa. Kaiku häipyy, sitten pitkä hiljaisuus.  
**Rytmi:** Isku ja noin neljän tahdin tauko.  
**Tunne:** tyrmistys.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `loppuisku` | – | isku | Viimeinen voimakas ääni. | koko orkesteri, patarumpu | M |
| `suuri_tauko` | – | tauko | Osan pisin täysi hiljaisuus. | – | M |

#### 73. Sointu ja huokaus, 1. kerta
**Kuuluu:** Hiljainen e-mollisointu seisoo kolme tahtia. Sen perään jouset huokaisevat päätösteeman kerran, ja taas on hiljaista.  
**Rytmi:** Kolme tahtia pitoa, trioli, neljän tahdin tauko.  
**Tunne:** alistunut, surumielinen.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `sointu_1` | – | soitin | E-mollisointu pp. | puhaltimet | P M K |
| `loppuhuokaus_1` | – | teema | Päätösteema 2 kerran. | jouset | P M |
| `tauko_1` | – | tauko | Neljän tahdin tauko. | – | P M |

#### 74. Sointu ja huokaus, 2. kerta
**Kuuluu:** Sama uudestaan, vaimeampana.  
**Rytmi:** Sama kaava.  
**Tunne:** kaiku edellisestä.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `sointu_2` | – | soitin | E-mollisointu. | puhaltimet | P M K |
| `loppuhuokaus_2` | – | teema | Toinen huokaus. | jouset | P M |
| `tauko_2` | – | tauko | Neljän tahdin tauko. | – | P M |

#### 75. Sointu ja huokaus, 3. kerta
**Kuuluu:** Kolmas kerta, kaikkein hiljaisin. Tauko sen jälkeen on lyhyempi.  
**Rytmi:** Sama kaava, lyhyempi tauko.  
**Tunne:** väsynyt, melkein loppunut.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `sointu_3` | – | soitin | E-mollisointu. | puhaltimet | P M K |
| `loppuhuokaus_3` | – | teema | Viimeinen huokaus. | jouset | P M |
| `tauko_3` | – | tauko | Lyhyempi tauko. | – | M |

#### 76. Viimeiset tahdit · t. –559
**Kuuluu:** Yksi ääni aloittaa E:llä, nousee Fis:n kautta G:hen, käy vielä Fis:llä ja palaa. Matala E näppäistään kahdesti sen alla. Viimeinen sointu on lyhyt, hiljainen e-molli.  
**Rytmi:** Tasainen ja hidas; ei suurta elettä.  
**Tunne:** tyyni, eleetön. Lause loppuu, asia jää auki.

| ankkuri | tahti | laji | mitä tapahtuu | kuka soittaa | tieto |
|---|---|---|---|---|---|
| `loppukuvio` | – | teema | Koodan aihe hiljaa. | yksi keskirekisterin soitin | P M |
| `loppu_nappays_1` | – | pizzicato | Matala E ja G sen päälle. | matalat jouset | M K |
| `loppu_nappays_2` | – | pizzicato | Toinen matala E. | matalat jouset | M K |
| `viimeinen` | 559 | soitin | Viimeinen lyhyt sointu. | jouset tai puhaltimet | M |

## 5. Hakemisto lajeittain

<!-- hakemisto -->
- **teema** (58): `teema_klarinetti` · `teema_oktaavi` · `klarinetti_laskee` · `teema_oboet` · `A_jouset` · `teema_jatko` · `teema_huippu` · `silta_lasku` · `torvi` · `torvi_toisto` · `torvi_painuu` · `torvi_huippu` · `kaiku_torvesta` · `kaiku_ylempana` · `huippu_tutti` · `pasuunat` · `paatos_huilu` · `I_sellot` · `huokaus_a` · `huokaus_b` · `muisto_huilu` · `muisto_oboe` · `muisto_klarinetti` · `K_kaanon` · `K_sellot` · `sellot_esiin` · `kaanon_fis` · `c_teema` · `c_teema_taysi` · `c_kaari` · `O_huilu` · `S_teema` · `vaara_alku` · `T_kertaus` · `T_jatko` · `laajennus` · `laulu` · `laulu_laskee` · `laulu_fis` · `laulu_a` · `laulu_kaantyy` · `laulu_c` · `laulu_e_molli` · `kaari_1` · `kaari_1_huippu` · `kaari_2_e` · `kaari_huippu` · `kaari_4` · `syke_linja` · `syke_huokaus` · `syke_viimeinen_aani` · `kooda_oktaavi` · `kooda_huokaukset` · `F_huokaukset` · `loppuhuokaus_1` · `loppuhuokaus_2` · `loppuhuokaus_3` · `loppukuvio`
- **soitin** (23): `alku_viulut` · `torvisointu` · `torven_painot` · `A_pasuunat` · `silta_basso` · `kasvu_h` · `laukka_puupuhaltimet` · `nikottelu_vastaus` · `K_tihenee` · `kaanon_fis_2` · `kaanon_fis_3` · `c_matala` · `S_matala` · `puupuhaltimet_yksin` · `T_pasuunat` · `lapimurto_ylhaalla` · `nousu_kirkas` · `pauhu` · `syke_keski` · `sointu_1` · `sointu_2` · `sointu_3` · `viimeinen`
- **rytmi** (22): `alku` · `basso_liikkuu` · `basso_askeltaa` · `silta` · `viulut_syoksy` · `vastaiskut` · `jankutus` · `H_sekstolit` · `laukka` · `paatos_altto` · `nikottelu` · `muisto_pysahtyy` · `askellus` · `hakkaus` · `askellus_2` · `hakkaus_2` · `c_kudos` · `vaara_alku_keinuu` · `T_basso_askeltaa` · `laajennus_trioli` · `silta_huilu` · `tahtilaji_6_4`
- **isku** (25): `silta_aksentti` · `torvi_painot` · `isku_h` · `isku_2` · `kolme_aksenttia` · `viisi_iskua` · `isku_3` · `askellus_katko` · `isku_fis` · `c_isku` · `purkaus_3_huippu` · `purkaus_4_huippu` · `ketju_1` · `ketju_2` · `ketju_3` · `ketju_4` · `puupuhaltimet_painot` · `lapimurto` · `kooda` · `kooda_kohotahti` · `kooda_lasku` · `kooda_2` · `kooda_askeleet` · `kooda_basso_laskee` · `loppuisku`
- **paisutus** (22): `puhallinpaisutus` · `A_kaari` · `huippu_nousu` · `silta_tyonto` · `torvi_nousu` · `kaanon_huippu` · `fis_leimahdus` · `nousu_fis` · `purkaus_1` · `purkaus_2` · `purkaus_3` · `purkaus_4` · `loppupaisutus` · `vaara_alku_paisuu` · `T_kaari` · `T_paisutus` · `laulu_nousu` · `pitka_paisutus` · `kaari_2` · `kaari_3` · `huippu_h` · `syke_aalto`
- **hiljennys** (13): `A_hengahdys` · `huippu_laskee` · `torvi_haipuu` · `valike` · `fis_notkahdus` · `viime_notkahdus` · `E_hiipuu` · `puupuhaltimet_pito` · `T_vetaytyy` · `laajennus_laskee` · `kaari_tummuu` · `vaisto` · `syke_ohenee`
- **tauko** (7): `valike_katko` · `fermaatti` · `katko` · `suuri_tauko` · `tauko_1` · `tauko_2` · `tauko_3`
- **juoksu** (8): `A_syoksy` · `A_juoksu_2` · `O_juoksu` · `O_juoksu_alas` · `T_syoksy` · `juoksu_huipulle` · `syke_nousut` · `syke_leimahdus`
- **tremolo** (4): `pysahdys_1` · `pysahdys_2` · `viulut_hiipivat` · `syke_viulut`
- **pizzicato** (9): `valike_syke` · `fis_syke` · `pizzicatot` · `pizzicatot_yksin` · `pizzicatot_loppu` · `syke` · `syke_yksin` · `loppu_nappays_1` · `loppu_nappays_2`
- **lautanen** (5): `lautanen_hiljaa` · `lautanen_1` · `lautanen_2` · `lautanen_3` · `lautanen_4`
- **triangeli** (4): `triangeli_1` · `triangeli_2` · `triangeli_trilli` · `triangeli_3`
- **patarumpu** (9): `A_patarumpu` · `silta_patarumpu` · `valike_jyrina` · `H_patarumpu` · `E_patarumpu` · `T_patarumpu` · `patarumpukutsu` · `kutsu_yksin` · `kooda_patarumpu`
- **urkupiste** (7): `urkupiste_e` · `kasvu_fis` · `fis_urkupiste` · `O_urkupiste` · `dominantti` · `h_urkupiste` · `kooda_h_pohja`
- **sävy** (7): `fis_huokaukset` · `torvisointu_dis` · `hakkaus_liukuu` · `as_molli` · `E_duuri` · `kaari_d` · `F_duuri`
<!-- /hakemisto -->

## 6. Mitä muut ovat kuulleet

- **Sibelius** kuvasi I osaa yleiskuvaksi Kullervosta, leveillä siveltimenvedoilla ja ilman dramaattisia yksityiskohtia (Tawaststjerna I, s. 110). Muotoa hän sanoi tiukaksi
  sonaattimuodoksi [4].
- **Muotokuva, ei juoni:** Layton kuulee osassa Kullervon luonteen yleiskuvan, Johnson traagisen sankarin muotokuvan, Grimley synkän henkilökuvan ja lopussa painostavan tappion
  (`docs/tutkimus/teemat_kirjallisuus.md`).
- **Kaksi puolta:** Franklin kuulee sankarillista voimaa, Murtomäki uhmaa ja tragediaa sekä luonnon läsnäoloa, Ercsey-Ravasz melankolisen orvon. Hänen mukaansa torven laulu
  venyttää fraasin loppua runolaulun tapaan.
- **Sointi:** Tawaststjerna vertaa teeman värinvaihtoja urkujen registeröintiin Brucknerin tapaan. Peattien mukaan saumat näytetään tahallaan: ennen uutta aihetta musiikki pysähtyy.
- **Nuoruus:** osaa on moitittu katkelmalliseksi (Merikanto) ja kiitetty improvisoivasta, fantasiamaisesta otteesta [5]. Oboen sekstolit ovat kuuluisan hankalat [3] [6].
- **Myöhemmin teoksessa:** pääteema palaa viidennen osan lopussa (`docs/tutkimus/teemat_paluut.md`).

## 7. Mikä on epävarmaa

- Kohdat, joissa on vain **K**: soitinryhmä on päätelty rekisteristä ja soinnista.
- Tahtinumerot kertauksen loppupuolella ja koodassa tahdin 502 jälkeen. Lähteet eivät kuvaa sivuteeman jälkeistä kertausta tarkasti, joten se perustuu mittaukseen.
- `syke` on tunnistettu bassojen näppäykseksi kahdesta merkistä: ääni tulee salissa samasta paikasta kuin partituurista tunnetut bassopizzicatot, eikä siinä ole patarummun
  osasäveliä. Lähteet eivät mainitse kohtaa.
- 6/4-osuuden alku ja loppu: alku päätelty siitä, että tahti levenee ja jakautuu kolmeen; loppu viimeistään `syke`.
- **Vanhan oppaan virheet, jotka on nyt korjattu:** torvi ei ala heti, kun musiikki hiljenee, vaan neljän tahdin päästä · huilun ja fagotin päätösteema alkaa vasta fermaatin jälkeen ·
  kehittely alkaa vasta torvisoinnun jälkeen · kertauksen alussa ei soi klarinetti · viimeisessä soinnussa on terssi · "kuusi katkoa" ennen koodaa ovat bassojen näppäysten välejä.

## 8. Lähteet

- **P:** Thomas Peattie, *Jean Sibelius's Kullervo and the Rise of Finnish National Culture*, University of Calgary 1996, s. 22–34 ja nuottiesimerkit 1–11 (partituurisivuja tahdeista 1–26, 70–95,
  129–152, 161–172, 181–192, 247–251, 322–340, 360–374, 494–502). `docs/references/`, teksti `build/peattie.txt`.
- **L:** [1] Erik Tawaststjerna, *Sibelius* I, s. 107–114. [2] Robert Layton, levyteksti 1971 ([archive.org](https://archive.org/details/lp_kullervo-incidental-music-to-strindbergs_jean-sibelius-ylioppilaskunnan-laulajat-ra)).
  [3] Andrew Barnett, BIS-1215. [4] [Hyperion CDA68248](https://www.hyperion-records.co.uk/dc.asp?dc=D_CDA68248). [5] [Amfion](https://www.amfion.fi/kullervo/),
  [Sibelius-seura](https://sibelius.klubi.fi/suomi/musiikki/ork_kullervo.htm). [6] [Classics Today](https://www.classicstoday.com/minnesota-scores-knockout-with-sibelius-kullervo).
  [7] [Kanzaki: teosanalyysi](https://www.kanzaki.com/music/ecrit/sbl-kullervo.html) (japaniksi; alla breve ja kertauksen 6/4). [8] Eero Tarasti, *Myth and Music*, s. 237–241.
- Koko kirjallisuushaku, teoksen tausta ja aiempi teemakirja: `docs/hylatyt/kuunteluopas_v1.md` luvut 1–7.
