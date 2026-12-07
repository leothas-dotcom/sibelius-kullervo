# Teemarajat, Kullervo I osa (analysaattorin mittaus 6.12.2026)

Äänite: Spano / Atlanta SO 2006 (työäänite, ei julkaisuun). Ajat sekunteina soundtrack.wav:n alusta (0,1 s tarkkuus). Sävelnimet suomeksi (H = engl. B, B = B♭).
Työkalut: `build/kullervo1/melodia.f32` (CQT-harmoninen summaus + torchcrepe, Viterbi, 30 fps), oma CQT (3 lokeroa/puolisävel), FFT-yliaaltomittaus, RMS ja `orkesteri_aanekkyys`. Mittaus ei ole kuuntelua; kaikki soitinarviot ovat spektrin päätelmiä.
Tuloksen sisältö: ei muutettu mitään olemassa olevaa tiedostoa.

## 1. Pääteeman ensiesitys ja toisto

| teema | alku | loppu | mitattu sävelkulku | soitinarvio | varmuus | mittaustapa |
|---|---|---|---|---|---|---|
| Pääteema, 1. esitys (alkuaihe) | 7,1 (esitahti H3 7,1-7,4); E4 alkaa 7,4 | alkuaihe päättyy G3 ~10,9 | H3 - **E4 7,4-8,3, D4 8,3-8,8, C4 8,8-9,2, H3 9,5-10,1, G3 10,2-10,9** | puhallin (klarinetti ja/tai käyrätorvi), epäselvä erottelu | **varma** (sävelkulku), **todennäköinen** (soitin) | melodia.f32-segmentointi + oma CQT-huippu 0,1 s välein, kaksi menetelmää samaa mieltä |
| Pääteema, 1. esitys (hyppäävä osa) | 10,9 (A3 11,2) | E4-pitkä nuotti päättyy 15,7 | A3 11,2, H3 11,4-13,4 (pitkä), D4 13,4-14,2, E4 14,2-15,7 | puhallin, kuten edellä | **todennäköinen** (vain 2. esityksen runko A-H-...-D-E4 täsmää; välinuotit eroavat, ks. alla) | melodia.f32 + CQT |
| Pääteeman 1. esityksen jatko | 15,7 | ? | H3 15,7-16,3, G3 16,5, A3 17,0... | ei arvioitu | **epävarma** (ei voitu rajata teemaksi) | melodia.f32 |
| Pääteema, 2. esitys (putken "ensiesiintymä") | 31,9 (esitahti H3 31,7-31,9) | ~40,3 (E4-pitkä 38,8-40,3) | H3 - **E4 31,9-33,0, D4 33,0-33,3, C4 33,3-34,0, H3 34,0-34,9, G3 34,9-35,8**, A3 35,8, H3 36,2, E4 36,5, Fis4 36,8, A4 37,2, G4 37,5, Fis4 37,8, D4 38,2, E4 38,8-40,3 | jouset ylinä; melodia selvästi vahvempi ja yliaaltorikkaampi | **varma** (sävelkulku), **todennäköinen** (soitin) | melodia.f32 + CQT |
| Lyhyt ehdokas E D C | 3,9-5,3 | | E4 3,9-4,2, D4 4,3-4,4, C4 4,6-5,3 (CQT); melodia.f32 antaa D4-E4-C4 4,2-5,3 | ei arvioitu | **epävarma** (vain kolme nuottia, ylimmän nuotin järjestys eri menetelmillä eri) | CQT vs melodia.f32 |

Samankaltaisuusmittaus: 2. esityksen alkuaihe (31,9-35,8) etsittiin ajalta 0-31 s siirtämällä sitä 0,03 s askelin ja aikakertoimilla 0,8-1,5, transponointi 0. Paras osuma: **alku 7,4 s** (7,40-7,47, kerroin 0,9), osuus kohdissa joissa |ero| <= 0,6 puolisävelaskelta 0,67 koko 3,9 s ikkunasta; satunnaisverrokin mediaani 0,07. Suora vertailu 7,4-11,4 vs 31,9-35,9 (sama nopeus): 0,59. Muita yhtä hyviä osumia ei ole kohdassa 0-31 s. Osuus ei nouse korkeammalle, koska pitkien nuottien rajat ja melodiaseurannan virheet (esim. Fis3-häiriö 9,2) pudottavat sitä; sävelet itse (E D C H G) täsmäävät kaikki viisi.

Ero esitysten välillä: 1. esityksessä A-H jälkeen H3 pysyy 2,0 s ja nousu D4 -> E4 tulee 13,4 / 14,2; 2. esityksessä A3 35,8 -> H3 36,2 -> E4 36,5 -> Fis4 -> A4 -> G4 -> Fis4 -> D4 38,2 -> E4 38,8. Rungon alku ja pitkä E4-loppu ovat samat, välin kuvio mitattu eri tavalla (voi olla melodiaseurannan virhe 1. esityksessä, soittimen rekisterin tai todellisen eron seuraus; ei pystytty ratkaisemaan).

Soitinarvio (yliaaltomittaus): sävelen perustaajuus = 0 dB, parilliset (2., 4., 6.) vs parittomat (3., 5., 7.) yliaallot, summasuhde.
- 1. esitys: E4 7,5-8,3 s: 2.yliaalto -15 dB, 3. -15 dB, 5. -18 dB, parilliset/parittomat 0,67; C4 8,9-9,3 s: 0,38; H3 9,5-9,95 s: 0,91; G3 10,3-10,9 s: 0,56. Parittomat vahvoja = **klarinetin** tuntomerkki (suljettu lieriöputki). Käyrätorvea ei voi erottaa varmasti (yliaaltorikas), joten "klarinetti ja/tai käyrätorvi" on arvio. Taustalla soi tremolojouset ja timpani, mikä sotkee mittausta.
- 2. esitys: E4 32,0-32,9 s: 2. yliaalto -9 dB, 3. -22 dB, suhde 3,57; C4 33,3-34,0: 5,24 (2. yliaalto +7 dB perustaajuuden yli); H3 34,15-34,65: 5,06; G3 35,0-35,6: 1,92. Kaikki yliaallot mukana ja 2. vahva = **jouset** (tai jousipainotteinen tutti). Äänenkorkeus on 2. esityksessä +10...+15 sentin verran korkeammalla (E4 332,4 Hz vs 327,7 Hz), eli jouset/koko orkesteri soi korkeammalla virityksellä.
- Epävarma: yliaaltosuhde on yksi mittari, ei kuuntelu; vibratoa ei voitu käyttää erottelussa (mittausikkunat liian lyhyitä, hajonta 4-6 sentin luokkaa kummassakin).

Päätelmä (mittauksesta): 0:31,9 on pääteeman **toisto** (sama sävelkulku E D C H G A H E ... aiemmin kohdassa 7,4-15,7). Ensiesitys on 7,1-15,7 s, ja se on hiljaisempi ja puhaltimen (klarinetti) kantama; toisto 31,9 -> 40,3 on jousissa. Tahtiruudukko (beat_this, jakso 2,75 s: 0,36, 3,14, 5,88, 8,68, 11,36, 14,06) ei suoraan vastaa kirjallisuuden "tahdit 5-11" (jos tahti on 1,375 s, tahti 5 alkaa ~5,9 s ja tahti 12 ~15,5 s, mikä sopii 7,1-15,7 s:iin; tätä ei ole vahvistettu partituurilla).

## 2. Rajat a-c

| teema / raja | alku | loppu / huippu | mitattu | soitinarvio | varmuus | mittaustapa |
|---|---|---|---|---|---|---|
| a. Rysähtävä sointu (vastaa "rysähtäviä sointuja") | **119,8** | | RMS-nousu **+27,4 dB** 119,8 s (taso -28 dB); sointu painottuu H (H 1,00, Fis 0,71) ja jatkuu 121,4 (Fis, A, H); jatkoiskut: 121,4 (+6,0 dB), 135,99 (+9,9), 138,85 (+7,2), 139,49 (+7,4), 140,22 (+6,1), 154,41 (+8,6), 155,12 (+6,1) | tutti, kes-kaista | **varma** (aika), **epävarma** (soinnun nimi) | RMS-nousu (0,1 s edellä vs 0,4 s jälkeen), 22,05 kHz CQT-kroma 0,4 s |
| a. Sivuteeman jatko / jatkoaihe | ~120,7 | ~135,9 | melodiaseuranta: H3 120,7, A3 121,2, Fis3 121,5, H3 121,8, G3 122,0, A3 122,3, H3 122,7... 135,9 D4 alkaa nousevan, G4-Fis4-A4-H4 136,7-138,7, sitten H4-Cis5-H4-A4 -toistuva kuvio 141-149 | jouset/puhaltimet; ei erotettu | **epävarma** (melodiaseuranta sekoaa tuttiin; vain iskuajat varmoja) | melodia.f32 |
| b. Päätösryhmä (crescendo -> huippu -> katko) | ~162,1 (paisutus alkaa; `orkesteri_aanekkyys` 0,63) | huippu **177,1** (taso 0,94 = huippu, korostus 0,80); pysyy 0,76-0,80 183-188; katko **189,0-190,7** (taso 0,57 -> 0,10 s 190); uusi alku **190,65** (+7,6 dB hiljaisesta) | bassosävel Fis3 174,9-178,2, H3 188,5-192,0 | tutti | **varma** (huippu, katko), **todennäköinen** (alku 162,1) | RMS + orkesteri_aanekkyys + melodia.f32; ryhmän loppu 189,0 vastaa 3:09 |
| c. Kooda-aihe, 1. selvä esiintymä | ~618,5 (aihe alkaa Dis4 618,5, H4 618,9-620,8, Ais4 620,8, H4 621,4, Cis5 622,1, Dis5 623,0, Cis5 624,0) | kuvio päättyy ~629 | H4-Ais4-H4-Cis5-Dis5-Cis5-C5-Cis5; toinen kuvio alkaa 629,6: Cis4 - C4 - Cis4 - Dis4 - E4 - Dis4 - D4 - Dis4 - Cis4 - Dis4 - E4 - Dis4 - D4 - Dis4 (heilahteleva puolisävelaskelkuvio, jatkuu ~649) | ei arvioitu | **epävarma** (aiheen identiteetti ei vahvistettu) | melodia.f32 |
| c. Kooda-aiheen toisto | ei löydetty | | sama 629,6-641 s kuvio haettu ajalta 500-774 s: ei muuta osumaa (>0,5); 618,5-629,4 kuvio: ei (<0,25). Vain kuvion sisäinen heilahdus (637,4 ja 642,7 osuma ~0,5, saman kuvion jatkoa) | | **epävarma / ei toistu mittauksen mukaan** | aikaskaalattu melodiahaku |

## 3. Mitä ei pystytty mittaamaan
- Eri soitinryhmien erottelua varmasti (ei partituuria, ei kuuntelua); klarinetti vs käyrätorvi 1. esityksessä jää auki.
- 1. esityksen todellista päättymistä 15,7 s jälkeen (G3 16,5, A3 17,0 jne. ovat epäluotettavia) ja välikuvion eroa 2. esitykseen.
- Rysähtävien sointujen nimiä ja sivuteeman jatkon sävelkulkua tuttissa (119,8-135,9): melodiaseuranta ei toimi tiheässä tuttissa.
- Kooda-aiheen toistoa ja identiteettiä.
- Tiedoston `teemat_kullervo1.json` ristiriita: se merkitsee 10,5-14,2 (`paateema_hyppy`) ja 22,3-25,3 (`paateema_alkuaihe`) vain "ehdokkaaksi"; mittaus vahvistaa 7,4-15,7 pääteeman ensiesitykseksi, ei 22,3.
