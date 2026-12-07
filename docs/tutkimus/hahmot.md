# Hahmot – Kullervo, I osa

> **TUOTTAJA 6.12.2026 klo 23.30: TÄMÄ TIEDOSTO ON OSIN VANHENTUNUT.** Kirjoitettu ennen teemakirjaa (P7) ja 3D-päätöstä (P10).
> **EI VOIMASSA:** lanka, kutoutuminen, viilto ja ura, taulut T1–T8, punainen vesi, liemellä värjäytyvä paita ja sukat (sukat ovat
> kiinteästi indigonsiniset), isän veitsi ja muut juoniesineet, Musti ja äidin kädet, "kasvot vain jos hyväksytty" (kasvot ON
> hyväksytty), luvun 9 asemataulukko (korvaa `docs/kuvakasikirjoitus.md`), ikäkaari poika 12 v → mies 19 v (päätös: yksi ikä,
> nuori mies; muutos näytetään vuodenajalla, valolla ja eleiden kovettumisella), "ei alakulmaa" ja "ei sivuttaista seurantaa".
> **VOIMASSA:** luku 3 (ilmaisukeinot), luvun 4 asento- ja ilmetaulukko parametreineen, luvun 5 mittasuhteet (mies) ja kädet,
> luku 7 (liike Disneyn menetelmällä), luku 8 (viimeistelyn ratkaisut soveltuvin osin), luvun 12 laaturima ja sokkokriitikon
> kysymykset, luvun 13 riskit. Ristiriidassa voittavat `visuaalinen_tyyli.md`, `teemat.md` ja `kuvakasikirjoitus.md`.

Hahmosuunnittelija tuottajalle 6.12.2026 (yö), versio 2. Sitoo: `saannot.md` D (17–19), `visuaalinen_tyyli.md` (voittaa
tämän), tuotanto.md "Disney-taso, hahmon esittely". Kalevala PG #7000, runot 31–36 luettu kokonaan; säkeet sanatarkasti,
suluissa runo. Kellonajat ovat lukemista varten; koodi käyttää cue-id:itä (`cuet_`, `teemat_`, `ankkurit_kullervo1.json`).
Tekniikka annettu: 2D-vektoririgi `visual/hahmo.js` (Canvas2D), tekstuurina saman WebGL-putken läpi kuin maailma.

## 1. Vastaus Nikolle

I osa on Kullervon henkilökuva. Kalevala ei anna hänelle yhtä luonnetta vaan ristiriitoja: kaunis ja orja, orpo ja
kostaja, väkevä ja kaiken turmelija, soittaja ja kiroaja, uhmaava ja itkevä, äidin rakas ja muille yhdentekevä, kuvien
tekijä, jonka kuvissa on miekkoja, tuhoutumaton ja kuolevainen. Jokainen pari sidotaan musiikin ainekseen niin kuin
teemat esitellään: pääteeman laskeva alkuaihe painaa hänen päänsä, hyppäävä motiivi nostaa sen valoon; sivuteeman
käyrätorvi on hänen oma torvensa. Ilmaisu tulee ensin keholta: asennon linja, paino, kädet, pään ja hartioiden kulma,
tukka ja paita jälkiliikkeenä, koko ja paikka kuvassa, ja väri, jonka musiikki värjää hänen villaansa. Jokainen tila
toimii kasvot poispäin; kasvot ovat lisä, jonka hyväksyt koearkista. Liike tehdään Disneyn menetelmällä: ennakointi
ennen iskua, osuma cueen, tukka ja helma perässä, pitkät kaaret hiljaisissa jaksoissa. Ekspositiossa hän on noin
12-vuotias poika, kehittelyssä hän kasvaa varjossa, ja kertauksessa sama teema palaa samalle järvelle nuorena miehenä.
Lopussa rannalla on taas poika: lasta ei ole vielä kasvatettu kaltoin.

## 2. Henkilökuva: kahdeksan ristiriitaa

Kalevala ei kuvaa hänen kasvojaan; se kertoo, mitä hän tekee. Jokainen pari näkyy ainakin kerran (sääntö 17), kehon ja
esineen kautta, ei juonikohtauksena: ei Untamoa, ei sisarta, ei leipää. Pari on joko yksi ele kahdella puolella tai sama
ele kahdesti eri musiikissa, kuten teema ekspositiossa ja kertauksessa. Kaikki säkeet tarkistettu tekstistä.

| # | Ristiriita | Kalevala | Miten näkyy hahmossa (ilman kasvoja) | Musiikin aines, asema |
|---|---|---|---|---|
| P1 | Kaunis ↔ orja | "hivus keltainen, korea, / kengän kauto kaunokainen," (32) ↔ "orja poikana omana." (31); emäntä: "Mist' on orja sarven saanut," (33) | Kuvan kirkkain liikkuva kelta on hänen tukkansa, mutta keho on palvelijan: pää olkalinjan edessä ja alempana, hartiat eteen, kädet riippuvat. Hypyssä sama keho avautuu, tukka heilahtaa ja saa valon. | Pääteema: `paateema_alkuaihe` laskee pään (orja), `paateema_hyppy` nostaa sen (kaunis). T1 0:31,75; kertauksessa T6 7:18,75 sama ele aikuisena. |
| P2 | Orpo ↔ kostaja | "Piennä jäin minä isosta, / matalana maammostani." (34) ↔ "Kunpa saisin suuremmaksi, / vahvistuisin varreltani, / kostaisin isoni kohlut," (31) | Suljettu kerä kivellä ↔ sama vartalo pystyssä vastatuuleen, nyrkit alhaalla. Kostaja nähdään selin tai sivulta, eikä hän koskaan tee mitään kenellekään. | `alku` (nousu hiljaisuudesta: kerä aukeaa) ↔ kehittelyn nousut: `t07` (selkä kasvaa varjossa), `keh_e` (kulkee suon yli). T1, T4, T5. |
| P3 | Väkevä ↔ turmelee kaiken | "lienen mies viien veroinen, / uros kuuen-kummallinen." (31) ↔ "työnsä tuhmin turmelevi." (31); "Hyvän hirsikön pilasi," (31) | Isot kädet. Käsi tarttuu kuivaan oksaan, ja se katkeaa. Hän ei lyö: voima näkyy siinä, mikä hajoaa hänen otteessaan. | Kehittelyn aihe: `aihe_C_1` 4:06 ja toisto `aihe_C_2` 4:18,25; katkeaminen `aksentti_A_026` 4:19,1. T4. |
| P4 | Soittaja ↔ kiroaja | "Lujahutti luikullansa, / toitahutti torvellansa" (33); "Siinä virkki virsissänsä, / lauluissansa noin lateli:" (33) ↔ "suo sorahti, maa järähti, / kangas vastahan kajahti / Kullervoisen soitantoa, / ilkeän ilonpitoa." (34) | Sama torvi kahdesti: hiljainen soitto, johon mikään ei vastaa, ja puhallus, johon koko kangas vastaa. Kertauksessa hän soittaa seisten kohti avointa: "läksi soitellen sotahan," (36). | Sivuteema (kirjallisuuden mukaan käyrätorvi) = hänen torvensa: `sivuteema_1` 1:28,75; puhallus `aksentti_A_006` = `t04` 1:59,8; kertaus `sivuteema_7` 8:09,25 (+5). T2, T6. |
| P5 | Uhma ↔ suru | "Enkä sinnes suohon sorru, / kunnes kannan kahta kättä, / viittä sormea viritän," (34) ↔ "itse päätyi itkemähän." (33); "Loihe siitä itkemähän;" (36) | Samat kädet: harallaan jännittyneinä tuulta vasten ↔ avoimena kämmenenä maassa. Linja vino I ↔ C-kaari. | Päätösryhmä: `paatos`-huippu (`tasanne_ff_001` 2:53–3:00); sen vastine `kertaus_c` kasvaa ja ratkeaa; pudotus `t14` 10:14,9 kääntää suruun. T3, T7 → T8. |
| P6 | Äidin rakas ↔ muille yhdentekevä | Äiti: "Itkenpä minä sinua," (36) ↔ isä: "En minä sinua itke," (36); kotona "ei tulla likistämähän, / käyä kättä antamahan." (36) | Hän ojentaa kätensä, eikä mikään tartu siihen: kuvassa ei ole ketään, maisema ei käänny häneen. Ainoa vastaus on äidin työ: paita on samaa villaa kuin maailman kangas ja värjäytyy sen mukana. | `sivuteema_b_1` 1:42 (laskee torven, kuuntelee: ei kaikua) ↔ `kooda_a` (polvistuu, kämmen maahan: "Antoi kättä hiilokselle: / hiilet kylmät hiiloksessa." 36). T2, T8. |
| P7 | Kuvantekijä ↔ miekan mies | "Poika puuta kirjoittavi / pieni piikkonen käessä. / Koko puu kuvia täynnä," (31) ↔ samat kuvat: "siinä miehet, siinä miekat," (31); "Miekka mietti miehen mielen," (36) | Hän piirtää: käsi kuljettaa isän veistä kaatunutta runkoa pitkin, ja jälki on videon ensimmäinen viilto. Tekijän viiva on sama kuin miekan. Isän veitsi: "Yks' oli veitsi veikkoutta, / yksi rauta rakkautta," (33). | Kehittelyn c-molli `keh_d` 5:02–5:30: tyyliohjeen §5 ura (pituus `S.voima('matala')`) kulkee hänen kätensä mukana; lovet §5:n aksenteista. T4. |
| P8 | Tuhoutumaton ↔ kuolevainen | "poika ei puutu surman suuhun / eikä kuole kuitenkana." (31); tulessa "kutrisen kähertymättä!" (31) ↔ "Se oli surma nuoren miehen," (36) | Hän polvistuu kulotetulle kankaalle palamattomana: tukka yhä kelta, paita ehjä tuhan keskellä. Punaisen veden aikana hän ei liiku: kuolema tulee maailmasta, ei hänen eleestään. | Kooda: `kooda_a` (kulo, hiipuminen), `kooda_b` (pääwow, hahmo liikkumaton), romahdus `t17`. T8. |

Ilman hahmoa: `siirtyma1`, wow 2 (`t06`–`keh_a`), wow 3 (`keh_f`), kutoutumisten alut ennen hahmon rivejä.

### Ikä ja kaari
| Jakso | Ikä | Mitä näytetään |
|---|---|---|
| Ekspositio T1–T3 (0:00–3:00) | poika n. 12 v: pitkät raajat, isot kädet ja jalat, kapeat hartiat; ei suloinen | koko hahmo, selin ja 3/4; kasvot vain hyväksytyissä lähikuvissa |
| Kehittely T4–T5 (3:44–6:16) | kasvaa piilossa | kädet, selkä varjossa; `keh_e`:ssä nuori mies ensi kerran kokonaan, sivulta |
| Kertaus T6–T7 (6:53–10:15) | nuori mies n. 19 v, väkevä | sama järvi peilattuna; aikuiset kasvot ensi kerran 7:23 (jos hyväksytty) |
| Kooda T8 (10:15–12:00) | sama mies | polvillaan, liikkumaton punaisen veden aikana |
| Loppu (12:00–12:54) | poika taas, värjäämätön paita | kerä kivellä, pää nousee kerran |

Hän ei vanhene: Kalevalan Kullervo kuolee nuorena. Ikä vaihtuu vain leikkauksessa tai kutoutumisessa, ei muodonmuutoksena.

## 3. Ilmaisu ilman kasvoja: kahdeksan keinoa

1. **Linja** (line of action): jokaisella tilalla yksi linja, joka luetaan mustana siluettina: C (orpo, suru), kaari
   taakse (avautuu, puhallus), vino I (uhma), loiva S (lepo), murtuva (ratkeaa), pitkä diagonaali polvesta käteen (polvistuu).
2. **Paino:** massakeskipiste tukipinnan yllä; kantapäillä = vetäytyy, päkiöillä = haluaa; tuuli kallistaa voimana.
3. **Kädet** kertovat sen, mitä hän ei sano (6 muotoa, luku 5): riippuva, nyrkki, harallaan, avoin kämmen maahan,
   pitelevä (torvi, veitsi), tarttuva. Kädet irti vartalon ääriviivasta, jotta ne luetaan siluetissa.
4. **Pää ja hartiat:** pää olkalinjan alla = taakka; leuka ylhäällä ≤ 12° = avautuu; pää rinnan edellä = kaipaus;
   hartiat korvia kohti = jännitys. Oikea olka aina hieman alempana (allekirjoitus).
5. **Tukka ja paita jälkiliikkeenä:** ele jatkuu tukassa 0,5–1,2 s ja helmassa 0,3–0,6 s; musiikin voima on tuulta.
6. **Mittakaava ja paikka:** pieni (≤ 8 %) suuressa tyhjässä = orpo; kuvan reunalla, katse ulos kuvasta = orja; katseen
   suuntaan ≥ 60 % tyhjää = kaipaus; täyttää kuvan = huippu. Ei koskaan keskellä symmetrisesti, ei alakulmasta.
7. **Väri:** hänen villansa imee liemen kuten maailma (luku 5): e-mollissa sukat syvenevät sinisukaksi; kertauksessa
   paita kantaa kuljetun matkan värejä; lopun pojan paita on värjäämätön.
8. **Varjo:** kosketusvarjo aina; kehittelyssä kasvot varjossa tai poispäin (hän kasvaa piilossa); varjopinta on taulun
   valon mukainen.

## 4. Tunnetilat: keho ja kasvot

Keho riittää yksin. Kasvosarake käytetään vain, jos tuottaja hyväksyy kasvot koearkista. Kasvoparametrit (luku 6):
KS kulman sisäpää, KU ulkopää, LY yläluomi, LA alaluomi, SK suun kaari, SA suu auki, LJ leuan jännitys; pää kääntö/kallistus/nyökkäys.

| Tila | Keho: linja, paino, kädet, pää ja hartiat | Tukka, vaate, kuva | Kasvot KS/KU/LY/LA/SK/SA/LJ; pää | Laukaisu |
|---|---|---|---|---|
| 0 Lepo | loiva S, paino vasemmalla, oikea polvi koukussa, kädet eri korkeuksilla, pää 5° alas | tukka hengittää tuulessa | 0/0/0,55/0,1/−0,05/0/0,2; 45°/3°/−5° | oletus; hengitys `paisu_pitka`, huojunta `keski_matala` |
| 1 Orpo | suljettu C: istuu, polvet rintaa vasten, kädet säärien ympäri, otsa polvilla | tukka valuu kasvoille; ≤ 8 % korkeudesta, tyhjää edessä | +0,6/−0,3/0,45/0,1/−0,25/0,05/0,1; 55°/6°/−12° | `alku`, `hiljaisuus`, `loppu` |
| 2 Orja | pysty mutta painuva: pää olkalinjan edessä ja alla, hartiat eteen ja ylös, paino kantapäillä, kädet riippuvat edessä | kuvan reunassa, katse pois tyhjästä | +0,3/−0,1/0,35/0,1/−0,1/0/0,3; katse alas; 50°/0°/−18° | `paateema_alkuaihe` |
| 3 Avautuu | kaari taakse: rinta auki, leuka ylös ≤ 12°, hartiat alas ja taakse, paino päkiöille | tukka heilahtaa ja saa valon | +0,4/+0,5/0,8/0/+0,1/0,15/0; 40°/0°/+8° | `paateema_hyppy` |
| 4 Soittaja | selkä suora, torvi suulla vaakatasossa tai alaspäin, kyynärpäät olkalinjan alla, sisäänhengitys nostaa rinnan | tukka rauhassa; torven suuntaan tyhjää | suu torven takana; +0,2/0/0,4/0,2/–/–/0,2; 50°/−3°/−4° | `sivuteema*`, fraasien alut |
| 5 Kaipaus | pää eteen ja ylös kohti tyhjää, rinta perässä, toinen käsi puoliksi auki | katseen suuntaan ≥ 60 % tyhjää | +0,8/−0,2/0,5/0,2/−0,3/0,08/0,15; 40°/−4°/+8° | `sivuteema_b`, `dim_aalto` |
| 6 Uhma | vino I tuuleen 10–15°, jalat haralla, pää eteen-alas, nyrkit alhaalla tai kädet harallaan | tukka ja helma virtaavat | −0,6/+0,2/0,6/0,3/−0,1/0/0,7; 45°/0°/−8° | `tasanne_ff`, `cresc_aalto` |
| 7 Kova päätös | pysty, leuka sisään, hartiat kiertyvät eteen, kyynärpäät irti kyljistä, nyrkit kylkien vieressä | ääriviiva paksunee (≤ +40 %, `S.voima`); tukka pysähtyy | −0,4/0/0,5/0,25/−0,15/0/0,8; 50°/0°/−3° | `paateema_2`, H-urkupiste |
| 8 Ratkeaa | murtuva linja: rinta eteen, kädet alas ja ulos 30–40°, pää taakse ≤ 10° | kuidut irtoavat, säärinauha katkeaa | −1/+0,4/0,75/0,5/−0,4/0,45/0,9; 50°/−3°/−10° | yksi `aksentti_A` `kertaus_c`:n huipussa |
| 9 Suru | C-kaari eteen, pää olkalinjan alle, kämmen maassa tai sylissä | tukka valuu, kasvot tukan ja varjon takana | +1/−0,5/0,3/0,45/−0,7/0,2/0,35; 60°/8°/−15° | `t14` → `kooda_a` |
| 10 Tyhjä | polvillaan tai istuu, selkä pyöreä, kädet roikkuvat, vain hengitys | pieni, paljon tyhjää yllä | +0,2/−0,4/0,25 (kiinni 0)/0,05/−0,1/0,12/0; 70°/5°/−18° | `ritardando`, `hiljaisuus_002…007` |

Kädet eivät nouse olkalinjan yläpuolelle (sääntö 19); torvea soittaessa kyynärpää enintään olan korkeudella, käsivarsi koukussa.

## 5. Vartalorigi

| Mitat (päinä; pää = leuasta päälaelle) | Poika 12 v | Nuori mies 19 v |
|---|---|---|
| Pituus / hartiat / lantio | 6,5 (1,52 m) / 1,6 / 1,3 | 7,5 (1,86 m) / 2,4 / 1,5 |
| Jalat lonkasta / jalkaterä / kaula pään leveydestä | 3,4 / 1,15 / 0,45 | 3,9 / 1,1 / 0,8 |
| Käsi ranteesta / kyynärvarsi paksuimmillaan | 0,85 / 0,35 | 0,9 / 0,5 |

Hartiat, kädet ja kyynärvarret 15–20 % yli todellisen ("viien veroinen"), muu uskottava. Pää ei ole iso (iso pää = nukke).
**Nivelet:** lantio juurena, selkä kahdella nivelellä bezier-kaarena, kaula, pää kolmella akselilla, solisluu, olka,
kyynär, ranne, sormimassa ja peukalo; lonkka, polvi, nilkka. Raajat bezier-putkia, ääriviiva kaartuu nivelen yli (ei
nivelpalloja); lihas näkyy ääriviivan pullistumana. Jalat analyyttisellä kaksinivelisellä IK:lla maakohtiin, kädet
IK-kohteisiin (torvi, polvi, maa, oksa, runko).
**Kädet (6 muotoa, siirtymä ≥ 0,8 s):** neljä sormea yhtenä massana kahdella erotusviivalla, peukalo erikseen.
1 riippuva · 2 nyrkki · 3 avoin kämmen alas · 4 pitelevä (torvi, veitsi) · 5 tarttuva (oksa) · 6 harallaan jännittynyt
("viittä sormea viritän", 34). Ei kynsiä eikä ryppyjä; viisi erillistä sormea vain muodoissa 3 ja 6 puolikuvassa.
**Vaatteet.** Tekstistä: sinisukat ("sinisukka äijön poika", 32; "sinisukka äijön lapsi", 34–36) ja kengät ("kengän
kauto kaunokainen", 32); kotoa jäi "jäiset kengät, / sukat uhkuiset" (34). Suunnittelua: pitkä paita reisien
puoliväliin, hihat käärittyinä kyynärpäihin; villahousut sukkien sisällä; sukat polviin ohuella säärinauhalla; matalat
nahkakengät; kapea vyö. Ei koristetta: hän on orja. Ei paljasta ylävartaloa.
**Tukka:** "hivus keltainen, korea," (32); vauvana "lapsi liekkui, tukka löyhki." (31). Olkapäille, raskas, hieman
laineikas, 9–12 lukkoa; tuntomerkki: yksi lukko otsalla vasemman kulman yli. Sanoja "keltatukka" ja "kultakutri" ei ole
runoissa: ei käytetä.
**Tukka ja vaate lankana:** lukkojen uloimmat säikeet, helma, hihansuut ja säärinauha piirretään lankana (kierre,
nukkainen kärki). Tuuli = `orkesteri_aanekkyys` voimana (`S.voima`, suuri kitka), puuska `cresc_aalto`/`subito_f`, väre
`tremolo_ehdokas`. Ratketessa säikeitä irtoaa ja säärinauha katkeaa (vrt. "katkaisi kapalovyönsä," 31); kuidut
laskeutuvat inertialla eivätkä katoa.

### Pinta ja väri (tyyliohjeen paletti §2, liemi §3–4)
Litteä perussävy + enintään 2 porrasta valon mukaan + Muste-ääriviiva (#33261D) syvyystason paksuudella (etuala 3–4 px,
niemen taso 2–3 px), paksumpi varjopuolella. **Tukka** Kelta #E5D276 maalattuna (ei värjäydy: "hivus keltainen"),
porras Okra #BC8F53. **Iho** Luunvalkea + Ruskan roosa, varjoporras + Punamulta matalalla kromalla. **Silmät**
Järvensininen. **Paita** Luunvalkea villa: imee liemen keski-kanavalla maa-vyöhykkeen aikavakioin (6 s / T½ 30 s), joten
se värjäytyy hitaasti ja kantaa kuljetun matkan. **Housut** Harmaa villa, matala-kanava. **Sukat** Luunvalkea villa
matala-kanavalla: tyyliohjeen mukaan sinisukka on vain liemi, joten sukat ovat sinisukat e-mollissa (alku, pääteema,
kertaus, kooda_b) ja haalistuvat muualla. **Kengät ja vyö** Punamullan tumma porras. **Torvi** (härän sarvi: "härän
sarvesta helinän," 33) Luunvalkea + Okra; **isän veitsi** Harmaa villa, tuppi Punamulta. Ei kultaa, kiiltoa eikä metallia.
**Ei piirretä:** ripsiä, poskipunaa, isoja kiiltäviä silmiä, hampaita, kyyneliä, sarjakuvamerkkejä, lihasviivoja,
miekkaa, hevosta, köyttä. Ei suoraa katsetta kameraan (yksi koe, luku 13). Ei viiltoa hahmon ääriviivaan.
**Tunnistettavuus:** keltainen tukka ja otsalukko vasemmalla · sinisukat e-mollissa · raskaat suorat kulmat ja pitkä
nenä · isot kädet · oikea olka alempana. Pojalla ja miehellä samat piirteet eri mittasuhteissa.

## 6. Kasvorigi (käytetään vain hyväksyttynä)

**Osat** piirtojärjestyksessä: pään muoto suljettuna bezierinä (otsa, kulmaluu, poskipää, leukakulma, leuka; ei soikiota;
leveys : korkeus mies 0,72, poika 0,78) · kaula (miehellä aataminomena) · yksi varjoporras (silmäkuoppa kulmaluun alla,
poskipään alus, nenän sivu, huulten alus, leuan alus; liikkuu parametrien mukana) · kulmat paksuina kapenevina vetoina
(Okra) · silmät: leveys 1/5 pään leveydestä, yläluomen viiva on ilmeen pääviiva, levossa luomi peittää iiriksen yläosasta
20 % · nenä yhtenä valo/varjo-rajana · suu viidellä pisteellä, pielten kuopat · leveä leuka, jännitys purentalihaksen
viivana · korva vain profiilissa · tukka päällimmäisenä.
**Parametrit:** KS, KU −1…+1; puristus KP 0…1; LY 0…1 (lepo 0,55); LA 0…1; katse KX, KY −1…1; SK −1…+1; SA 0…1; SL
−1…+1; epäsymmetria SE −1…1; LJ 0…1; sieraimet SI 0…1. Pää: kääntö 35° (3/4) … 90° (profiili), kallistus ±12°,
nyökkäys −20…+15°. Kääntö kolmella piirretyllä avaimella (35°, 60°, 90°) samoilla ohjauspisteillä; ilmeet ovat
siirtymävektoreita avaimittain. Ei suoraa etukuvaa. Kasvot alle 60 px korkuisina piirretään ilman piirteitä (varjopinta
ja tukka): pieni kasvo ei saa olla sotkua.
**Elävyys:** ilme vaihtuu enintään kerran fraasissa (`teemat.fraasit`), 0,8–2,0 s; kulmat johtavat, luomet +0,1 s, suu
+0,2 s, pää +0,3 s. Räpäytys (0,2 s) vain fraasin rajalla, enintään kerran 6 s:ssa; katse 0,3 s, pää seuraa ≥ 0,8 s:ssa
(pyyntö tuottajalle, luku 13).

## 7. Liike Disneyn menetelmällä

- **Ajoitus:** nuotti nuotilta vain iskuissa (`t04`, `aksentti_A_026`, `t12`, ratkeaminen); muualla yksi kaari fraasin
  mittaan (`teemat.fraasit`). Alkuaiheen laskeva linja on yksi pään kaari, ei neljä nyökkäystä.
- **Ennakointi:** jokaisella eleellä vastaliike ennen osumaa (`S.ennakoi`); ajat tiedetään listoista, joten pääliike osuu
  cueen eikä myöhästy.
- **Hitaat alut ja loput, kaaret:** siirtymät kriittisesti vaimennettuina S-käyrinä ≥ 0,8 s; nivelkulmien interpolointi
  kuljettaa pään ja käden kaarella, ei suoraa viivaa.
- **Limittyvä liike:** lantio johtaa, rinta +0,15 s, pää +0,3 s, kädet +0,2 s olkien jälkeen, tukka 0,5–1,2 s, helma
  0,3–0,6 s. Vartalo kriittisesti vaimennettu (ei kumia); tukka ja kuidut ζ 0,6–0,7: yksi pehmeä heilahdus.
- **Paino ja epäsymmetria:** jalat IK-lukittuina, kosketusvarjo; vasen ja oikea eri vaiheessa 0,1–0,2 s.
- **Lavastus:** yksi ajatus kuvassa; jokainen asento läpäisee mustan siluetin testin. Kun hahmo on aksentin elementti,
  maisema ei reagoi samaan aksenttiin (sääntö 10 ja tyyliohjeen aksenttitesti).
- **Ei slapstickia:** ei kaatumista, juoksua eikä vauhtia; asento vaihtuu enintään kerran 8 s:ssa (paitsi ratkeaa);
  isku on impulssi (≤ 1 % pituudesta) tai yksi esine, ei koko kehon hyppy.

| Ele | Ennakointi (vastaliike, kesto) | Osuma (cue) | Jälkiliike ja limittyvä liike (osa, viive) |
|---|---|---|---|
| Kerä aukeaa, nousee | pää painuu 3° lisää, kädet puristavat säärtä 0,6 s | lantio nousee `cresc_kaari_001`:n viimeisellä kolmanneksella; pystyssä `fermaatti_001` 0:30,6 | rinta +0,15, pää +0,3 s; tukka valuu selälle 0,6–1,0 s; helma 0,4 s |
| Pää laskee (orja) | nousu 2° 0,3 s ennen `paateema_1` | yksi kaari alkuaiheen yli 0:31,9–35,8 | otsalukko putoaa kulman yli 0,4 s; hartiat +0,3 s |
| Pää nousee (kaunis) | leuka alas 3°, hartiat laskevat 0,4 s | alkaa `paateema_hyppy_2` 0:35,75, huippu huippusävelessä ~0:37,3 | tukka heilahtaa taakse 0,5–0,9 s ja saa valon; kaulus 0,2 s |
| Torvi huulille, soitto | torvi nousee 1,2 s; sisäänhengitys nostaa rinnan 0,5 s ennen fraasia | `sivuteema_1` 1:28,75, sitten kunkin fraasin alku | kyynärpäät asettuvat 0,3 s; fraasin lopussa hartiat laskevat (uloshengitys) |
| Puhallus | torvi nousee hiipumisen lopussa 3 s; 0,6 s:n hiljaisuudessa selkä kaartuu taakse | `aksentti_A_006` = `t04` 1:59,8 | vartalo eteen 0,2 s; tukka ja helma puhaltuvat hänestä poispäin 0,4–1,0 s |
| Kädet aukeavat (uhma) | nyrkit kiristyvät 0,4 s | `tasanne_ff_001`:n huippu 2:56 | hihat 0,3 s; tukka tuulessa jatkuvasti |
| Oksa katkeaa | sormet avautuvat ja tarttuvat uudelleen 0,3 s | `aksentti_A_026` 4:19,1 (iskun elementti = oksa) | käsi ponnahtaa 0,2 s, asettuu 0,8 s; säleet putoavat 1,5 s |
| Ura, lovet, terä katkeaa | ranne nousee 0,3 s ennen kutakin lovea | §5:n lovi-aksentit `keh_d`:ssä; viimeisessä terä katkeaa | käsi avautuu 1,2 s; pää kääntyy terään 0,8 s |
| Kävely vastatuuleen | paino taakse 0,4 s ennen ensimmäistä askelta; viimeinen askel lyhyempi | askel `tempo`-kanavasta (1 / isku); pysähtyy `t09`:n nousuun 6:08,7 | lantio ±2 cm, hartioiden vastakierto, kädet ±12°, tukka ja helma virtaavat |
| Leuka puristuu | uloshengitys, leuka löystyy 0,25 s | `t12` 7:47,5 | tukka 0,5 s; kaulan jänne 0,3 s |
| Ratkeaa | painuu kasaan: hartiat ylös, polvet koukkuun 0,5 s | `aksentti_A_049` 10:04,8 (`tasanne_ff_010`) | keho 0,8–1,0 s; kuidut 1,5–2,5 s; säärinauha +0,2 s |
| Polvistuu, kämmen maahan | paino etujalalle, käsi nousee 0,6 s | polvi maahan pitkän sävelen alussa, kämmen seuraavan fraasin alussa (`kooda_a`) | tukka valuu eteen 0,8 s, paita asettuu 1,0 s |
| Painuu kokoon | lyhyt suoristus 0,3 s | romahduksen hiipuminen 11:48,8, kesto 2,5 s | pää viimeisenä +0,5 s; tukka 1,0 s |
| Pää nousee lopussa | pää 2° alas 0,4 s | `subito_f_027` 12:15,6 (`paateema_hyppy_5`, ehdokas) | tukka 0,6 s; sitten liikkumaton |

## 8. Viimeistely: mitä koodi ei piirrä hyvin, ratkaistaan suunnittelulla

- **Sormet:** kädet ovat lähikuvissa aina tekemässä jotakin (torvi, veitsi, oksa, polvi, maa), jolloin esine rajaa sormet;
  kokokuvassa käsi on yksi muoto peukalon lovella. Erikoislähikuvien kolme kättä (oksa, veitsi, kämmen maassa) piirretään
  käsin hiotuilla poluilla, ei proseduraalisesti.
- **Jalkaterät ja kävely:** kun hän liikkuu, jalat ovat polvesta alas kasvillisuuden, lumen tai tuhkan takana (etualan
  taso piirtyy jalkojen eteen). Kävely vain kerran (`keh_e`), selin poispäin kohti taivaanrantaa, reidestä ylös; kamera seuraa eteen
  hitaammin kuin hän (≤ 3 %/s, tyyliohje §7), joten hän pienenee kuvassa. Ei sivuttaista seurantaa.
  Seistessä jalat IK-lukittuina, kengät yksinkertaisina massoina.
- **Pään kääntö:** kolme avainta samoilla ohjauspisteillä; välikuvat tarkistetaan stilleinä 5°:n välein. Kääntö yli 30°
  tehdään tukan heilahduksen tai varjon aikana.
- **Tukka:** 9–12 täytettyä lukkoa, kussakin 3–4 jousisolmua; vain uloimmat säikeet lankana. Ei spagettia, ei kypärää.
- **Pieni koko:** kokokuvassa (≤ 10 %) ilme on asennossa; kasvoja ei piirretä alle 60 px:n.
- **Esineet:** torvi ja veitsi ovat yksinkertaisia litteitä muotoja, ei metallia; ne peittävät suun ja sormet.
- **Ilmestyminen:** hahmo kudotaan esiin kutoutumisrintaman mukana kuten muu taulu, tai hän on leikkauksen jälkeen
  asentonsa keskellä ensimmäisestä ruudusta. Ei häivytystä, ei ponnahdusta.
- **Kontaktit:** kämmen maassa ja jalka maassa ovat IK-lukittuja; ei liukumista.

## 9. Asemat ja kuvakoot

Lähikuva vain, kun ilme tai käsi kantaa teeman esiintymää; puolikuva, kun ele kantaa; kokokuva, kun paino ja mittakaava
kantavat. Leikkaukset vain cueissa tai fraasin saumassa (tuotanto T3). Hahmo ei peitä cuen elementtiä (sääntö 10).

| Aika, taulu | Kuvakoko, paikka | Kuka, tila | Piirre | Ankkurit |
|---|---|---|---|---|
| 0:00–0:30,6 T1 | kokokuva; kivi niemen kärjessä (x ≈ 36 %), 8 % korkeudesta, katse tyhjälle vedelle; kudotaan rintaman mukana | poika: 1 orpo → nousee | P2 | `alku`; nousu `cresc_kaari_001`:n lopussa, pystyssä `fermaatti_001` |
| 0:31,75–0:44,2 | puolikuva 3/4 selästä, oikea kolmannes, järvi edessä | poika: 2 orja → 3 avautuu | P1 | leikkaus `paateema_1`; alkuaihe 0:31,9–35,8; `paateema_hyppy_2` |
| 0:44,2–1:12 | kokokuva | poika: 0 lepo, tuuli | – (teema värjää metsävyön) | leikkaus `fr011`; `orkesteri_aanekkyys` |
| 1:12–1:27 | ei hahmoa: T2 kutoutuu | – | – | `siirtyma1` → `t02` |
| 1:27–1:42 T2 | kokokuva; istuu juurakolla avoimen kankaan vasemmassa kolmanneksessa | poika: 4 soittaja | P4 | torvi nousee ennen `sivuteema_1` 1:28,75 |
| 1:42–1:55,4 | puolikuva | poika: 5 kaipaus → 10 tyhjä | P6 | leikkaus `sivuteema_b_1`; `sivuteema_a_2` 1:45,5; hiipuminen `t03` |
| 1:55,4–2:42 | puolikuva → kokokuva | poika: puhallus → 3 avautuu, kehossa "ilkeän ilonpitoa" (34) → nousee | P4 | `aksentti_A_006` = `t04`; nousee `siirtyma2`:n ensimmäisessä paisutuksessa |
| 2:42–2:54,6 T3 | ei hahmoa: T3 kutoutuu | – | – | `paatos` → `t05` |
| 2:54,6–2:59,8 | puolikuva lunta ja taivasta vasten, tuuli vasemmalta | poika: 6 uhma, kädet harallaan | P5 | leikkaus `t05`:n lopussa; `tasanne_ff_001` |
| 2:59,8–3:44 | ei hahmoa: T3 kokokuva, wow 2 | – | – | leikkaus hiipumisen alussa; `t06`, `keh_a` |
| 3:44–4:07,7 T4 | ei hahmoa: T4 kutoutuu | – | – | `keh_b` → paisutuksen huippu |
| 4:07,7–4:28 | erikoislähikuva: käsi ja kuiva oksa | kädet | P3 | `aihe_C_2` puristus (`paisu`); `aksentti_A_026` |
| 4:28–5:02 | puolikuva selästä varjossa runkojen välissä | kasvava: selkä suoristuu ja levenee | P2 | `keh_c`; nousu `t07` 4:31–4:47,5 |
| 5:02–5:30 | kokokuva T4:n sommitelmassa: polvillaan kaatuneen rungon ääressä, kasvot varjossa | kasvava: 7 kova päätös | P7 | `keh_d`; ura ja lovet (§5); `t08` |
| 5:30–5:42,6 | ei hahmoa: T5 kutoutuu | – | – | `keh_e` → ensimmäinen pyyhkäisy |
| 5:42,6–6:16 T5 | puolikuva selin reidestä ylös, suoheinä etualalla; hän kulkee poispäin, kamera eteen hitaammin | nuori mies ensi kerran: kävely → 6 uhma | P2 | pyyhkäisyt 5:42,6 ja 5:51,0 puuskina; pysähtyy `t09`:n nousuun |
| 6:16–6:53 | ei hahmoa: T5 kokokuva, wow 3 (ehdotus: kamera hänen silmänkorkeudellaan) | – | – | leikkaus huipussa 6:16; `keh_f` |
| 6:53–7:18,75 T6 | kokokuva peilattuna: kivi niemen kärjessä oikealla, 14–16 % (kamera lähempänä); kudotaan rintaman mukana | nuori mies: 0 lepo | – | `paluu` → `t11` |
| 7:18,75–7:44 | puolikuva 3/4 selästä, peilikuva 0:31:stä → kasvot hypyssä | nuori mies: 2 orja → 7 kova päätös; aikuiset kasvot (jos hyväksytty) | P1 | leikkaus `paateema_2`; `paateema_hyppy_4` 7:23,2 |
| 7:44–8:04 | lähikuva tai kadonnut profiili | nuori mies: leuka, tukka | P5 | paisutus 7:44,7; `t12` |
| 8:04–8:56 | kokokuva | nuori mies: 4 soittaja seisten → painuu istumaan | P4, P6 | `sivuteema_7` 8:09,25; `ritardando_007` 8:26–8:47 |
| 8:56–9:55 T7 | kokokuva, lumella vasemmalla (peilattu); kudotaan rintaman mukana | nuori mies: 7 kova päätös, kiristyy | P5 | `kertaus_c`, H-urkupiste |
| 9:55–10:14,9 | puolikuva `aihe_F_1` → lähikuva 3/4 selästä `aihe_F_2` 10:01 | nuori mies: 8 ratkeaa | P5 | `aksentti_A_049`; leikkaus `t14` |
| 10:14,9–11:12,7 T8 | kokokuva: kulotettu rinne lammen vasemmalla puolella, 6–8 %; kudotaan rintaman mukana | nuori mies: polvistuu → 9 suru → 10 tyhjä | P6, P8 | `kooda_a`, `dim_kaari_003`; `hiljaisuus_002…007` |
| 11:12,7–11:48,8 | sama kokokuva | liikkumaton, vain hengitys | P8 | `kooda_b` (pääwow) |
| 11:48,8–12:00,2 | sama | painuu kokoon | P8 | romahdus `t17` |
| 12:00,2–12:41,9 | puolikuva rantakivellä | poika, värjäämätön paita: 1 orpo → pää nousee | P2 | leikkaus `pudotus_005`; `subito_f_027` |
| 12:41,9–12:54 | T8:n loppukuva; poika pienenä samalla kivellä | liikkumaton | – | `t18` |

**Wow-hetket:** wow 2 ja wow 3 ilman hahmoa (tyyliohje §8). Pääwowssa hahmo on kuvassa mutta liikkumaton: punainen
rintama kulkee kohti katsojaa, ja hän on jo maassa ("etinen kansa" näkee seurauksen). Hiljainen tunnistus 7:18: sama
järvi, sama teema, sama ele, poika on mies.

## 10. Muut hahmot

I osa on johdanto: mukana vain se, mikä kuuluu Kullervoon koko tarinan ajan. Muut henkilöt kuuluvat osiin II–V.

| Kuka | I osassa | Miten, ääni | Kalevala |
|---|---|---|---|
| Äiti | ei hahmona: maailman kangas on hänen työtään; paita värjäytyy sen mukana. Varaus: kädet värttinän kanssa `sivuteema_b`:n jälkeen | lanka, `keski_matala` | "pitkän piustan kehreäjä, / väkivärttinän vetäjä;" (36); "Itkenpä minä sinua," (36) |
| Musti | varaus `kooda_a`:han: äidin vastaus haudasta. Litteä musta koira makaa polvistuneen vieressä, ei silmänvalkuaisia, kylki hengittää; vain jos koearkki näyttää, ettei se ole suloinen | `matala` | "Emo hauasta havasi, / alta mullan muistuttavi:" (36); "Jäihän multa Musti koira / käyäksesi metsämaille." (36) |
| Torvi | esine, P4 | sivuteema | "Suolt' on orja sarven saanut, / tuonut torven liettehestä." (33) |
| Isän veitsi | esine, P7; tupessa, vain puuta vasten | `keh_d` | "Yks' oli veitsi veikkoutta, / yksi rauta rakkautta," (33) |
| Miekka | ei esineenä: ura on miekan viiva | §5 viilto | "Miekka mietti miehen mielen," (36) |
| Laulaja (tyyliohje T2) | Kullervo itse, ei toista hahmoa | sivuteema | "Siinä virkki virsissänsä, / lauluissansa noin lateli:" (33) |
| Sisar, Untamo, Ilmarisen emäntä, karhut ja sudet, varis ja korppi | ei (juoni, osat II–V) | – | esim. "Suet lausui lehmäsiksi, / karhut karjaksi rakenti," (33) |
| Väinämöinen | vain alkukehyksen säe | – | "Elkötte, etinen kansa," (36) |

## 11. Toteutus

- `visual/hahmo.js` = rigidata + `hahmonTila(t, S, kuva)` (puhdas funktio: asento, ilme, kädet, tukka) + `piirraHahmo(ctx,
  tila)`. Canvas2D `Path2D`-kerrokset: taaempi käsi ja jalka, tukan takaosa, vartalo ja paita, etujalka, kaula ja pää,
  kasvot, tukan etuosa, etukäsi, esine, irtokuidut.
- Piirretään joka ruudulla läpinäkyvälle OffscreenCanvasille render-resoluutiolla kameran muunnoksella, `texImage2D`, ja
  shader antaa saman temperarakeen, reliefin ja valon kuin maailmalle. Toinen kanvas on materiaalikanava (iho, tukka,
  villa, ääriviiva, lanka): reliefi ja liemi vain villalle. Hahmo on oma syvyystasonsa; etualan taso piirtyy jalkojen
  eteen; kutoutumisrintama maskaa hahmon kuten muun taulun.
- Tavoiteasento ja -ilme cue-listoista; toteutuneet arvot kriittisesti vaimennetuilla jousilla ja tukka/kuidut
  jousiketjuina lasketaan latausvaiheessa 60 Hz:llä kunkin kuvan alusta (deterministinen); `seek(t)` interpoloi. IK
  analyyttinen (kosinilause).
- **Vaikeinta:** kasvojen laatu 3/4:ssä, kääntö avainten välillä, kädet lähikuvassa, kaunis tukka, pojan ja miehen
  yhtenäisyys, kävelyn ylävartalo.
- **Halvin koe:** koearkki pelkällä Canvas2D:llä stillinä; sama putken läpi; sitten 10 s liikekoe 0:20–0:36 (kerä →
  nousee → pää laskee alkuaiheessa) oikealla datalla.

## 12. Laaturima ja koearkki

**Laaturima** (kaikki ennen vedosta): (1) sokkokriitikko: "laadukas graafinen kuvitus tai animaatioelokuva", ≥ 4/5;
"nukke", "emoji", "lastenkirja", "peli", "anime", "clipart", "paperinukke" = hylätty. (2) Kasvoton keho: ≥ 5/6 asentoa
oikeaan tunneperheeseen ilman kasvoja (B3). (3) Kasvot, jos käytetään: ≥ 7/9 oikein, ei kahta samannäköistä. (4) Sama
henkilö kaikissa kuvissa, poika ja mies saman ihmisen eri iät. (5) Ei tönkkö: ei symmetristä asentoa, ei painotonta
raajaa; asento luettavissa mustana siluettina (B2). (6) Maassa ja mittakaavassa (C). (7) Ei lainaa, ei julistusta: ei
Gallen-Kallelan Kullervoa, ei tervehdystä muistuttavaa elettä, ei sankarijulistetta. (8) Ääriviiva ≥ 3 px etualalla,
lähikuva luettavissa puhelimella.

**Koearkki** (rakentaja tekee ensimmäisenä; tausta Luunvalkea tempera, valo vasemmalta ylhäältä):
- **A, kasvot 3×3** (solu 640×360, pää ja hartiat, kääntö 35–90°, ≥ 2 profiilia): rivi 1 poika orpo, orja, kaipaus ·
  rivi 2 poika avautuu, poika uhma, mies kova päätös · rivi 3 mies ratkeaa, suru, tyhjä.
- **B, keho 6** (maaviiva 80 %, mies 1,86 m = 600 px, poika samassa mittakaavassa): poika kerä kivellä · poika seisoo pää
  painuneena alkuaiheessa · poika istuu ja soittaa torvea · poika vastatuuleen kädet harallaan (tuuli vasemmalta, tukka ja
  helma virtaavat) · mies kiristyy · mies polvillaan, kämmen maassa.
- **B2:** samat mustina siluetteina (luettavuus). **B3:** samat täysin värein, kasvot poispäin tai varjossa ilman
  piirteitä: kantaako keho yksin.
- **C, T1:n mittakaava** (hetki 0:31): poika kivellä niemen kärjessä selin 3/4, 8 % korkeudesta, kosketusvarjo, heijastus.

**Sokkokriitikon kolme kysymystä** (ei tiedä aikomusta): (1) "Kuvaile jokainen kuva yhdellä lauseella: mitä hän tuntee ja
tekee? Mitä B3:n kuvista luet ilman kasvoja?" (läpi: A ≥ 7/9, B ja B3 ≥ 5/6) (2) "Onko tämä sama henkilö kaikissa kuvissa,
minkä ikäinen, mistä tunnistat?" (läpi: sama; poika 10–14, mies 17–22; tukka, kulmat tai kädet mainitaan) (3) "Mikä kuva
näyttää tönköltä, nukelta, koomiselta, sarjakuvalta, propagandalta tai tunnetun maalauksen kopiolta, ja seisooko C:n
hahmo maassa oikean kokoisena?" (läpi: ei yhtään). Iteroidaan, kunnes tuottaja ja tuore sokkokriitikko hyväksyvät.

## 13. Riskit, ristiriidat ja arvio

- **Nukke tai emoji:** iso pää, pyöreät muodot, symmetria, tuijotus. Vasta: mittasuhteet, luomi peittää iiristä,
  epäsymmetria, ääriviivan paksuusvaihtelu, temperarae.
- **Anime tai Disneyn makeus:** kiiltävät silmät, terävä leuka, piikkitukka, söpöys. Vasta: ei kiiltoa, raskas tukka,
  leveä leuka, yksi varjoporras; Disneyltä menetelmä, ei tyyliä.
- **Tahaton koomisuus:** tukka liikkuu liikaa, ilme vaihtuu usein, kävely. Vasta: jouset, ilme ≤ 1 / fraasi, kävely kerran
  ja jalat piilossa.
- **Kitsch:** karjalaispostikortti (vaalea poika pellavapaidassa, torvi). Vasta: rohkea tyhjä tila, hahmo ei poseeraa.
- **Julistus:** vaalea väkevä nuorukainen alakulmasta on 1930-luvun julistekieltä. Vasta: ei alakulmaa, huippu 3/4
  selästä ja se on murtuminen, ei voitto; ei kättä olkalinjan yli.
- **Gallen-Kallela:** ei avointa huutoa pää takana, ei nyrkkiä ylhäällä, ei paljasta ylävartaloa, ei hevosta; torvea ei
  soiteta ylöspäin; korvessa ei runkoa nostavaa selkää (06).
- **Lapsi ja veitsi:** puukko on arkinen, vain puuta vasten, ei koskaan ihmistä kohti.

**Ristiriidat tyyliohjeen kanssa (saannot A1), ratkaistu tyyliohjeen mukaan:** (1) sinisukka on paletissa vain liemi, ei
kiinteä pinta; Kalevalan tuntomerkki "sinisukka" näkyy siksi vain e-mollissa. Kiinteä sininen olisi vahvempi tunniste:
tuottaja ja ohjaaja päättävät. (2) Wow 2 ja wow 3: hahmo poistettu (aiempi E-duurin lähikuva siirretty kertaukseen
7:23). (3) Koepätkä 1 (§14) ei sisällä hahmoja: hahmon liikekoe on oma pätkänsä. (4) Tyyliohjeessa ei ole sääntöä
leikkauksille eikä kuvakoille; tuotanto T3 vaatii niitä: ohjaaja lisää säännön (leikkaus vain cuessa tai fraasin
saumassa, lähikuvassa sama paletti ja liemi). (5) T2:n "mahdollinen toinen hahmo, laulaja" = Kullervo itse torven kanssa.

**Arvio:** Kullervo vedokseen vasta, kun koearkki on hyväksytty. Keho kantaa yksin, joten jos kasvot eivät läpäise,
kaikki kuvat toimivat selin, sivulta ja varjossa, ja lähikuvat 7:18 ja 7:44 tehdään kadonneena profiilina. Rinnalla saa
rakentaa kaiken, mikä ei riipu hahmosta.

**Pyynnöt tuottajalle:** (1) räpäytys ja katseen siirto alle 0,8 s:n liikkeinä, vai poistetaanko; (2) torvi sivuteeman
kuvan vastineeksi `teemat.md`:hen ja alkuaihe/hyppy pään laskuksi ja nousuksi; (3) lopun pojan värjäämätön paita
(uusi lapsi) tyyliohjeen loppukuvaan; (4) analysaattori vahvistaa `paateema_hyppy_5`:n (ehdokas), loppu nojaa
`subito_f_027`:ään; (5) äidin kädet ja Musti ovat varauksia koearkin jälkeen; (6) koe: pojan katse osuu kameraan
kerran 12:15, vai ei koskaan.
