# Visuaaliset konseptit: Kullervo op. 7, I osa (ohjaajan ehdotus tuottajalle)

Tila: ehdotus, ei päätös. Pohjana CLAUDE.md, tuotanto.md (P2–P3, Tyylitoive), kuunteluopas.md, tutkimus/rakenne.md,
tutkimus/varit_kuvasto.md, tyokalut.md §4 ja viitekuvat `docs/references/` 01–10. Sekunteja ei ole: jaksot tulevat
analysaattorin ankkureista (vaihe 5).

## Yhteiset lähtökohdat
- **Tyyli (sitova): kansallisromantiikka modernilla otteella.** Kaikki kolme ovat saman suunnan sisällä; ero on
  painotuksessa: (1) tempera/fresko ja synteettinen ääriviiva, (2) kudos ja ryijyornamentti, (3) puupiirros ja kaiverrus,
  käsiala ja nuottiviiva. Viitekuvista otetaan muotokieli, pinta ja väri, ei sommitelmia eikä hahmoja. Moderni ote kaikissa:
  litteä väripinta, pelkistys, rohkea tyhjä tila, tarkka typografia (P2:n alkukehys ja kappalemerkit yhdellä
  kirjaintyypillä, ei jugend-kirjaimia).
- **Paletti-silmukka (synestesian runko, meidän tulkintamme).** Jokaisella konseptilla on 6–8 värin paletti viitekuvista.
  Sävelluokat C..H istuvat suljetulla silmukalla paletin värien kautta. Flodinin muistikuvan neljä (C punainen, D keltainen,
  F vihreä, A sininen, "or something like that"; hän puhui sävellajeista) ovat ankkureita niin pitkälle kuin paletti antaa
  myöten; väliin jäävät sävelet sekoitetaan OKLab-avaruudessa viereisistä ankkureista. Mitattu sävel ei siis voi tuottaa
  paletin ulkopuolista väriä. Säästetty väri on silmukan ulkopuolella (täysi kroma tai eri materiaali). e-mollille ei ole
  dokumentoitua väriä.
- **Paletin arvot on mitattu viitekuvista** (OKLab: k-means ja kromaltaan vahvimmat pikselit) ja pyöristetty. Skannausten
  värit ovat suuntaa antavia, eivät alkuteosten.
- **Sävellaji ei ole mitattu kanava**: se johdetaan chroma_0..11:stä liukuvalla 6–8 s:n ikkunalla ja tarkistetaan
  ankkureita vasten (e-molli → c-molli → E-duuri → e-molli).
- **chroma on suhteessa ruudun vahvimpaan**, joten hiljaisuudessa se on kohinaa. Paino aina
  `smoothstep(0.08, 0.30, orkesteri_taso) · (1 − karheus)`.
- **Inertia puhtaana aikafunktiona**: kanavat suodatetaan latausvaiheessa kriittisesti vaimennetulla jousella, joten
  `seek(t)` pysyy tilattomana.
- Ei hahmoja. Ei sumukerroksia eikä eteenpäin kulkevaa metsäkameraa (Tapiola).
- **Kohta 8 on alustava**: taiteilija-agentin synteesi (tuotanto.md, Synteesikulma) voi tarkentaa sitä.

---

## Konsepti 1: Kolonnadi
*Painotus: tempera/fresko ja synteettinen ääriviiva.*

**1. Mikä.** Hämärä honkakangas freskona: valot ovat soivia säveliä, ja jokainen sävel heittää oman värisen varjonsa.

**2. Maailma ja materiaali.** Vaalea jäkäläkangas, okranväriset männynrungot pylväikkönä (latvat kuvan yläpuolella),
takana kapea järvikaista ja ruskan roosa hämärä. Pinta on mattaa temperaa: kalkkimainen rae, litteät värialueet 3–4
sävyportaalla, rungoissa ja varjoissa ohut tumma ääriviiva (04, 08). Valot matalalla runkojen takana, varjot pitkät kohti
katsojaa (Sibeliuksen kirje Wegeliukselle Beethovenin kuuntelusta: kuu, kolonnadi, pitkät paksut varjot). Syvyys: kolme
runkoriviä, järvikaista ja sivuttain liukuva kamera → parallaksi.

**3. Sääntö.** Jokaisella sävelluokalla oma valo: väri silmukasta, suunta kvinttiympyrän järjestyksessä 100°:n kaarella,
kirkkaus = chroma_k × paino (nousu 0,25 s, sammuminen 1,5 s). Varjoon jää se valo, joka siitä puuttuu: yksi sävel = tumma
varjo, sointu = viuhka litteitä värivarjoja; konsonanssi kapea, jännite leveä. matala tummentaa varjot, korkea + kirkas =
kimalle jäkälässä, selvä aksentti = yhden rungon reunavalo, orkesteri_aanekkyys = kameran työntövoima.

**4. Kaari.** (1) Kaksi valoa, harva kangas, kamera lähes paikallaan. (2) Teeman sävelet sytyttävät valot yksi kerrallaan;
hyppäävä motiivi = varjo hyppää viuhkassa. (3) Valot vahvistuvat, rungot harvenevat, maa lämpenee okraan. (4) Sivuteema:
torven toistosävelet sykkivät samaa varjoa, kamera pysähtyy. (5) Kehittely: rungot tihenevät korveksi, valot laskevat,
pizzicato = reunavaloja; pitkä E-duurisointu tyynnyttää järven peiliksi. (6) **Säästetty väri, kertaus:** järvi punertuu
(saman kirjeen "suuret järvet joissa punainen vesi"), varjot pisimmillään. (7) Kooda: valot sammuvat yksi kerrallaan,
punainen tummuu ruskeaksi.

**5. Tason nosto.** Väri on ensimmäistä kertaa oikeasti soiva harmonia valona; vaalea fresko aiempien tummien jälkeen;
kansallisromantiikan litteä pinta syntyy laskennallisesta valosta.

**6. Riski.** Diskovalo-kitsch, Gallen-Kallela-pastissi, 13 minuuttia samaa paikkaa. Vasta: valot näkyvät vain hehkuna,
ei 08:n sommitelmaa, pihlajia eikä hahmoa; maisema vaihtuu jaksoittain (kangas → korpi → ranta).

**7. Avainkuva (20 s pääteeman alusta).** Kamera 1,6 m, katse −6°, horisontti 38 % ylhäältä, järvikaista 36–41 %; liuku
oikealle 0,12 + 0,35 × orkesteri_aanekkyys m/s (τ 3 s). Maa P1, rungot P2 ääriviivalla P7, taivas P5, järvi P4; varjon
pohja ei alle L 0.45. Ostinato: E- ja H-valo (silmukasta oliivinokra ja roosanlila) → kaksi litteää varjoa ristikkäin.
Klarinetit ja käyrätorvet sytyttävät teemasävelten valot omista suunnistaan; kimalle = kirkas.

**8. Suomi 2027.** Kullervo ei ole sankari eikä hirviö vaan varjo, jonka koko metsä heittää yhdessä: kuvassa ei ole
hahmoa, ja jokainen varjo syntyy kaikista valoista yhtä aikaa.

**9. Paletti.** P1 jäkälänvalkea oklch(0.88 0.04 88) (08, 02) · P2 okra oklch(0.67 0.09 73) (04, 08) · P3 oliivi
oklch(0.57 0.07 104) (08) · P4 järvensininen oklch(0.56 0.07 261) (08) · P5 ruskan roosa oklch(0.70 0.04 20) (10) ·
P6 freskon punaruskea oklch(0.40 0.07 35) (03, 06) · P7 ääriviiva oklch(0.25 0.02 70) (04) · säästetty punainen
oklch(0.51 0.18 27) (02, 07). Silmukka: C = P6, D = P2, F = P3, A = P4, B ja H P4 → P5. Valot ovat silmukan värejä
vaalennettuina (L 0.85), joten varjot ovat paletin sekoituksia. Täyden kroman punainen on vain vedessä.

---

## Konsepti 2: Loimi
*Painotus: kudos ja ryijyornamentti.*

**1. Mikä.** Kudottu maisema: soiva musiikki värjää langat, ja kuvio muistaa, mitä on soinut.

**2. Maailma ja materiaali.** Maisema ryijyn kielellä: porrastetut, tyylitellyt kuuset (elämänpuun muoto, 02) neljänä–viitenä
syvyystasona, maa nukkapintana, taivas ornamenttinauhana. Pinta on villaa: näkyvä loimi- ja kuderuudukko, nukan pehmeä
varjo. Syvyys: tasot kuin kulissit, sivuttain ajelehtiva kamera → parallaksi. Ei maton reunoja eikä hapsuja: kudos on
maailma, ei esine.

**3. Sääntö.** Mikä soi, värjää; mikä soi kauan, värjää syvälle; mikä vaikenee, haalistuu värjäämättömäksi
(puoliintumisaika 25 s, laskettu kanavista latausvaiheessa). Väri = sävelluokka silmukasta. Kaista = mihin väri imeytyy:
matala maahan ja runkoihin, keski oksiin, korkea + kirkas taivasnauhaan. Nukan heilunta = orkesteri_aanekkyys inertialla;
selvä aksentti = yksi solmu kirkastuu. Sävellaji = pohjavillan sävy (molli tummempi, duuri vaaleampi).

**4. Kaari.** (1) Värjäämätöntä: luunvalkea, harmaa, musta (vanhimpien ryijyjen värit); ostinato värjää vain maan reunaa.
(2) Teema värjää ensimmäiset kuuset. (3) Jouset värittävät taivasnauhan. (4) Sivuteema: torven toistot värjäävät saman puun
yhä syvemmälle (runolaulun toisto). (5) Kehittely: c-molli tummentaa pohjan, pizzicato = yksittäisiä solmuja.
**Säästetty: pitkä E-duurisointu** kutoo kultalangan koko leveydelle, videon ainoan kiillon. (6) Kertaus: vaskien teema
värjää kaiken täyteen; kultalanka jää kuvioon himmeänä. (7) Kooda: värit haalistuvat, viimeiset rivit jäävät kutomatta,
loimi näkyy avoimena.

**5. Tason nosto.** Kuva on muisti: värit ovat soineen musiikin kertymä. Ryijyn ruutu ja kuvaruudun pikseli ovat sama
rakenne, joten perinne on nykyaikaa ilman lainausta.

**6. Riski.** Matkamuistomatto, tapettimainen tasaisuus, nukan renderöinti. Vasta: ornamentti johdetaan maisemasta, ei
koristeeksi; syvyystasot ja liike pakollisia; nukka 2,5D-korkeuskenttänä, ei kuitu kerrallaan.

**7. Avainkuva (20 s sivuteemasta, käyrätorvi).** Viisi tasoa: etunukka alin 20 % (P2), kaksi kuusiriviä 20–60 %, kaukainen
rinne, taivasnauha ylin 25 %. Pohja värjäämätön (P1–P3). Torven sävelet (aksentit kaista keski + chroma) värjäävät
keskirivin yhden kuusen oksa oksalta; toisto syventää samaa väriä kohti ankkuria. Jouset (korkea) värjäävät taivasnauhaa
ohuesti. Kamera 0,05 m/s sivulle; nukka heiluu orkesteri_aanekkyydestä.

**8. Suomi 2027.** Kullervo on peritty kuvio: sama ornamentti toistuu rivi riviltä, mutta jokainen rivi kudotaan erikseen,
ja lopussa loimi jää auki kysymykseksi.

**9. Paletti.** Värjäämättömät P1 luunvalkea oklch(0.94 0.02 92) (02, 07) · P2 harmaa villa oklch(0.66 0.01 95) (07) ·
P3 musta villa oklch(0.24 0.01 100) (04, 09); värit P4 punainen oklch(0.52 0.19 27) (02) · P5 kalpea kelta
oklch(0.88 0.13 106) (02) · P6 vihreä oklch(0.56 0.12 138) (02) · P7 sinimusta oklch(0.35 0.09 288) (02) · säästetty
kultalanka oklch(0.80 0.09 83) + metallikiilto (01). Silmukka: C = P4, D = P5, F = P6, A = P7. Väri sekoittuu aina
värjäämättömään pohjaan värjäysasteen mukaan, joten kuva pysyy ryijyn rajatussa skaalassa.

---

## Konsepti 3: Laatta
*Painotus: puupiirros ja kaiverrus, käsiala ja nuottiviiva.*

**1. Mikä.** Järvimaisema vedoksena: viiva kaiverretaan ja painetaan musiikin mukana, ja veden viivat ovat soivat sävelet.

**2. Maailma ja materiaali.** Hämärä järvi ja rannan metsä (muotokieli 10, ei sommitelmaa) kokonaan viivana: vesi
vaakaviivoina, metsä puupiirroksen kaiverruksina, taivas hienona viivoituksena. Viivan laatu Sibeliuksen kynäviivasta (05)
ja pastellin viivaverkosta (06): paisuva ja ohentuva, muste imeytyy paperiin. Moderni ote: 2–3 painovärin päällepainatus,
pieni kohdistusero, paljon paljasta paperia (07:n pelkistys). Syvyys: viivatiheys perspektiivissä, rantatasot eri
painoväreillä, hitaasti laskeutuva kamera → heijastusten parallaksi.

**3. Sääntö.** Vedessä toistuu kahdentoista viivan nauha, yksi viiva kullekin sävelluokalle. Soiva sävel paksuntaa ja
värittää oman viivansa: e-mollisointu näkyy kolmena värijuovana koko järven läpi. Väri silmukasta, päällepainettuna.
Tuuli = orkesteri_aanekkyys (viivat aaltoilevat inertialla); ostinato (keski_matala) = hidas keinunta; selvä aksentti = yksi
kaiverrusjälki rannan metsään. Sävellaji = paperin ja taivaan sävy.

**4. Kaari.** (1) Paljas paperi, muutama viiva, ostinato keinuttaa. (2) Teeman sävelet sytyttävät viivoja yksi kerrallaan;
hyppäävä motiivi = juova hyppää nauhassa. (3) Taivaan viivoitus vaalenee. (4) Sivuteema: torven toistot painavat samaa
viivaa kerros kerrokselta. (5) Kehittely: c-molli tummentaa paperin, kaiverrus tihenee korveksi, pizzicato = viiltoja;
pitkä E-duurisointu suoristaa veden. (6) **Säästetty väri, kertaus:** syvä sininen laatta painetaan ensimmäisen kerran
koko taivaalle; veden viivat täysillä. (7) Kooda: painovärit ohenevat, jäljelle jää kynäviiva paperilla.

**5. Tason nosto.** Kuva on yhtä aikaa partituuri ja maisema; käsiala ja kaiverrus ovat kotimaisen graafisen perinteen
kieli, ja mittauksen tarkkuus näkyy itse viivana.

**6. Riski.** Spektrianalysaattori (tyhjä datakuva), niukka sävyskaala, ohut viiva hajoaa YouTube-pakkauksessa ja
puhelimella. Vasta: nauha on veden rakenne, ei palkkikaavio; viiva vähintään 3 px 1080p:ssä; testi pakkauksella (P3).

**7. Avainkuva (20 s pääteeman alusta).** Horisontti 45 % ylhäältä, rannan metsä vasemmalla 30 %:n leveydellä (P2), vesi
alin 55 %: nauha toistuu 9 kertaa, viivaväli kasvaa alaspäin 4 → 18 px. Paperi P1, taivasviivoitus P6. Ostinato:
E-, G- ja H-viivat paksuuteen 3 + 5 × chroma_k × paino px. Klarinettien ja käyrätorvien teemasävelet paksuntavat viivansa
yksi kerrallaan; aallonkorkeus orkesteri_aanekkyydestä (τ 1,5 s).

**8. Suomi 2027.** Kullervo nähdään 26-vuotiaan tekijän kädenjälkenä, hetkenä jolloin joku kirjoittaa maailmansa
uudelleen omalla viivallaan; kuvassa jokainen viiva on käden ja mittauksen yhteinen.

**9. Paletti.** P1 paperi oklch(0.95 0.02 90) (05, 07) · P2 muste oklch(0.22 0.01 110) (05, 09) · P3 viivaverkon
oranssinruskea oklch(0.56 0.08 55) (06) · P4 okra oklch(0.68 0.08 75) (04, 09) · P5 oliivi oklch(0.57 0.07 104) (08, 09) ·
P6 hämärän lila oklch(0.27 0.02 335) (10) · P7 ruskan roosa oklch(0.70 0.04 22) (10) · säästetty syvä sininen
oklch(0.40 0.08 262) (01, 07). Silmukka: C = P7, D = P4, F = P5, A = P6 (paletin kylmin, koska sininen on säästetty),
välissä P3. Päällepainatus sekoittaa subtraktiivisesti, joten sointu tuottaa paletin sekasävyjä eikä uusia värejä.

---

## Suositus
Suosittelen Kolonnadia: sen sääntö (soiva sävel = valo, sointu = litteiden värivarjojen viuhka) on kolmesta ainoa, jonka
katsoja oppii pääteeman ensimmäisistä tahdeista, ja vaalea freskopinta kestää puhelimen. Se on myös suorin vastaus
tyylitoiveeseen: okran rungot, synteettinen ääriviiva ja litteät väripinnat ovat kansallisromantiikan kieltä, ja
laskennallinen valo, tyhjä tila ja pelkistetyt varjot ovat sen modernia otetta. Säästetty väri, punainen vesi kertauksessa,
tulee Sibeliuksen omasta kirjeestä, ja kuvauksessa sanotaan, että kirje koski Beethovenia ja värikartta on meidän.
Loimi on vahvin Suomi 2027 -ajatus ja selvimmin suomalaista muotoilua, joten se kannattaa ajaa toisena 20 s:n koepätkänä
kriitikon vertailuun; Laatta on graafisesti hienoin mutta sävyiltään niukin ja ohuen viivan takia puhelimella riskialttein.
Kohta 8 lukitaan vasta taiteilija-agentin synteesin jälkeen, eikä koepätkää rakenneta ennen sitä (tuotanto.md).
