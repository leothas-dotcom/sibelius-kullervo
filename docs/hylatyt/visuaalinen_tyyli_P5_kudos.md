# Visuaalinen tyyli – Kullervo op. 7, I osa (SITOVA)

Ohjaaja 6.12.2026. Toteuttaa tuottajan päätökset: `tuotanto.md` P5 sekä luvut "Wow-hetki ja ankkurointi" ja "Uniikki,
lainata saa, hahmot, teemat"; `saannot.md`. Pohjana `tutkimus/synteesi.md`, `konseptit.md`, `varit_kuvasto.md`,
`runs/analyysi/raportti.md`, `annotations/ankkurit_kullervo1.json`, `tyokalut.md` §4, `visual/RUNKO.md`.
Ohje voittaa briefit. Muutokset vain tuottajan päätöksellä. **Ajat suluissa ovat lukuapu:** koodi käyttää vain
ankkurien id:itä, cue-lajeja (tapahtumalistat, tuleva `cuet_kullervo1.json`) ja kanavia S-API:n kautta.

## 1. Mikä tämä video on
**Yhdellä lauseella:** Kullervon I osa suomalaisena temperamaisemana, joka kutoutuu esiin musiikista rivi riviltä,
värjäytyy sen sävellajeista ja viilletään kolmessa kohdassa.

**Kantava ajatus (synteesi):** Kalevalassa sama hylätty lapsi voi tulla miekaksi tai laulajaksi, ja ero syntyy
kasvatuksesta. Kuvassa tämä on viivan kaksi luonnetta: lanka sitoo ja kantaa, viilto poistaa ja paljastaa.
Vuonna 2027 "etinen kansa" olemme me, jotka kasvatamme omista sanoistamme uutta tekijää, ja video on itse pieni
kasvatus: ihminen ohjaa, kone kutoo.

**Mitä video EI ole** (tyylistä johtuvat kiellot):
- Ei matto eikä tekstiiliesine: ei reunoja, hapsuja, ruudun suuntaista ristikkoa, ristipistoa, pikselitaidetta.
- Ei teknokitsch: ei hehkua, bloomia, neonia, linssiheijastusta, piirilevyä, binääriä, datavirtoja, partikkelipilviä,
  näyttöruudukkoa, robotteja.
- Ei välke: ei koko ruudun välähdystä, tärähdystä, pysäytystä, pomppivaa tai kumista liikettä, pyörivää kameraa.
- Ei julistus: ei lausetta siitä, mitä tekoäly on tai mitä pitäisi tehdä; ei kaavoja, numeroita tai tekstiä kuvassa
  (paitsi §12).
- Ei kitsch eikä matkamuisto: ei Kalevala-koruja, lippuja, ryijyn ruutukuvioita koristeena, maalausten jäljennöksiä,
  Gallen-Kallelan sommitelmia, tekoälykuvia.
- Ei muta eikä sateenkaari: ei sävelluokkakohtaisia värejä, ei paletin ulkopuolisia värejä, ei kultaa, kiiltoa, metallia.
- Ei tumma video: ei mustaa tai yönsinistä yleissävyä (ainoa yö: wow 2, §9), ei hienoja tummia liukuvärejä.
- Aiheita saa lainata (metsä, järvi, revontulet, eteenpäin kulkeva kamera, sumu syvyytenä), ilmettä ei: paletti ei ole
  Tapiolan yösininen eikä Kokkosen tummansininen + oranssi, ja kaikki on tämän ohjeen pinnalla.

## 2. Paletti
Arvot mitattu viitekuvista (`konseptit.md`, OKLab k-means; skannaukset suuntaa antavia), säädöt merkitty. Jokaisella
värillä 3–4 sävyporrasta (ΔL 0,05–0,08). Ei muita värejä; sekoitukset vain näiden välillä (OKLab).

| # | Nimi | OKLCH | sRGB | Viite | Käyttö | Pinta-ala |
|---|---|---|---|---|---|---|
| 1 | Luunvalkea | 0.93 0.022 88 | #EEE7D8 | 02, 05, 07 | värjättävä villa: taivas, vesi, lumi, tuhka | 35–55 % |
| 2 | Harmaa villa | 0.70 0.015 85 | #A39E94 | 07, 01 | värjättävä villa: maa, kivet, kaukaiset rinteet | 15–30 % |
| 3 | Muste | 0.28 0.025 55 | #33261D | 04, 05, 09 | vain ääriviiva ja viillon pohja | 1,5–4 % (T7–T8 viiltoineen ≤ 12 %) |
| 4 | Okra | 0.68 0.095 73 | #BC8F53 | 04, 08 | männynrungot | 4–12 % |
| 5 | Kelta | 0.86 0.115 98 | #E5D276 | 02 (mitattu 0.88 0.13 106, lämmitetty) | ruskan valo, pienet aksentit | 0–4 % |
| 6 | Punamulta | 0.50 0.115 33 | #9A4736 | 03, 06 (mitattu 0.40 0.07 35, vaalennettu) | ruskalatvukset | 0–6 % |
| 7 | Männynvihreä | 0.55 0.095 135 | #597E44 | 02, 08 | latvukset, kuuset | 3–15 % |
| 8 | Järvensininen | 0.60 0.080 250 | #5B84AE | 08, 10 | rantavarjon vesi; porras 0.40 0.08 255 #284972 = wow 2:n taivas | 0–10 % (wow 2 ≤ 45 %) |
| 9 | Sinisukka | 0.47 0.105 285 | #565193 | 02 boordi (0.35 0.09 288, vaalennettu), 07 | VAIN liemenä (e-molli), ei kiinteänä pintana | 0 % kiinteänä |
| 10 | Ruskan roosa | 0.72 0.050 18 | #C29999 | 10 | horisonttikaista, pilvet | 0–8 % |
| S | **Säästetty punainen** | 0.52 0.180 27 | #BA2B28 | 02, 07 | VAIN punainen vesi, §9 | 0 % ennen `kooda_b`; sen jälkeen 10–25 % |

- **Säästetty punainen** on kielletty kaikkialla ennen ankkuria `kooda_b`: ei viivassa, liemessä, solmuissa eikä
  typografiassa. Sen jälkeenkin vain vedessä. Se tummuu kohti ruskeaa vettä oklch(0.38 0.08 42) #65321E.
- **Vähimmäiskirkkaus (puhelin, P3.4):** ruudun keskimääräinen OKLab-L ≥ 0,55 (päivä), ≥ 0,45 (wow 2:n yö),
  ≥ 0,42 (T8 tulvan jälkeen). Vähintään 85 % pikseleistä L ≥ 0,35. L < 0,30 vain viivassa ja viillossa. Tasainen
  tumma alue (≥ 10 % ruudusta) L ≥ 0,38. Mitataan stilleistä.

## 3. Väriliemi: sävellaji → väri
**Silmukka** on 12 väriä kvinttiympyrän järjestyksessä. Flodinin neljä duuria osuvat paikkoihin C 0, D 2, A 3, F 11;
E (4) on A:n vieressä, joten e-molli saa indigon luontevasti. Lähisävellajit (kvintti, rinnakkaissävellaji) saavat
lähisävyt, kaukaiset erottuvat, eivätkä mittauksen tyypilliset sekaannukset (H/e, H/h) välky. Kaukainen b-puoli on
maanvärejä, Flodinin lähipiiri kirkkaita. **Moodi:** duuri ja molli samaa sävyä, molli tummempi (§4). Värinäytteet:
täysi värjäys (D = 1) harmaalla villalla (L 0,70): duuri L 0,65; molli L 0,52, C × 0,9.

| Paikka | Duuri / molli | Silmukan väri | Liemi C, h | Duuri D=1 | Molli D=1 | Lähde duuri / molli |
|---|---|---|---|---|---|---|
| 0 | C / c | punamulta | 0.115, 33 | #CB7361 | #9B5041 | muistelma (Flodin) / meidän tulkintamme |
| 1 | G / g | okra | 0.095, 73 | #B2864A | #87612B | meidän tulkintamme / meidän tulkintamme |
| 2 | D / d | kelta | 0.115, 98 | #A28F30 | #79690C | muistelma (Flodin) / meidän tulkintamme |
| 3 | A / a | järvensininen | 0.080, 250 | #6993BE | #486C91 | muistelma (Flodin) / meidän tulkintamme |
| 4 | E / e | sinisukka (indigo) | 0.105, 285 | #8986CD | #64609D | meidän tulkintamme / meidän tulkintamme (P5, "sinisukka") |
| 5 | H / h | hämärän lila (sinisukka + roosa) | 0.065, 312 | #9D84AC | #745F82 | meidän tulkintamme / meidän tulkintamme |
| 6 | Fis (Ges) / fis | ruskan roosa | 0.060, 18 | #B18181 | #855C5D | meidän tulkintamme / meidän tulkintamme |
| 7 | Des (Cis) / cis | punaruskea (roosa + punamulta) | 0.075, 28 | #B97E76 | #8C5A53 | meidän tulkintamme / meidän tulkintamme |
| 8 | As / gis (as) | umbra (punamulta + okra) | 0.060, 55 | #AC866C | #82614B | meidän tulkintamme / meidän tulkintamme |
| 9 | Es / es (dis) | oliivi (okra + männynvihreä; 08:n mitattu) | 0.065, 104 | #959263 | #6E6B42 | meidän tulkintamme / meidän tulkintamme |
| 10 | B / b | kuusenvihreä | 0.075, 120 | #899662 | #646F41 | meidän tulkintamme / meidän tulkintamme |
| 11 | F / f | männynvihreä | 0.095, 135 | #769C60 | #537440 | muistelma (Flodin; Ainolan takka perimätietoa) / meidän tulkintamme |

**Mittaus chromasta** (latausvaiheessa kerran koko teokselle, 120 Hz, yhdessä yhteisessä funktiossa, jota kaikki
taulut lukevat; ei kohtauskohtaisia kopioita; `seek(t)` vain lukee):
1. Paino w = smoothstep(0.08, 0.30, orkesteri_taso) · (1 − karheus) (chroma on suhteessa ruudun vahvimpaan).
2. Ikkuna: epäsymmetrinen Gauss, menneisyys σ 4 s, tulevaisuus σ 1,5 s (katkaisu 3σ); summa w · chroma_0..11
   (chroma_0 = C … chroma_11 = H). **Ikkuna katkeaa hiljaisuuksiin** (`hiljaisuudet`): toisen puolen näytteet eivät paina.
3. Krumhansl–Kessler-profiilit (duuri 6.35 2.23 3.48 2.33 4.38 4.09 2.52 5.19 2.39 3.66 2.29 2.88; molli 6.33 2.68
   3.52 5.38 2.60 3.53 2.54 4.75 3.98 2.69 3.34 3.17), 24 kiertoa, Pearsonin r.
4. **Hystereesi:** nykyinen sävellaji vaihtuu vain, jos ehdokkaan r ≥ 0,55 ja ylittää nykyisen ≥ 0,06:lla yhtäjaksoisesti
   2,0 s. Jos ikkunan painosumma < 15 % mediaanista, sävellaji pidetään.
5. Selkeys s = smoothstep(0.50, 0.85, r_nykyinen) säätää imeytymisnopeutta (§4).

**Siirtymä:** liemen väri on OKLab-vektori ab = C·(cos h, sin h), joka seuraa tavoitetta kriittisesti vaimennetulla
jousella, **τ_h = 6 s**; moodi μ (0 duuri … 1 molli) samoin, τ 4 s. Poikkeus vain wow-ankkureissa (§9).
**Kromaattinen kehittely:** hystereesi estää välkkeen; nopeasti vaihtuvat tavoitteet keskiarvoistuvat ab-tasossa, joten
kroma laskee kohti harmaata villaa, ja matala s hidastaa imeytymistä: kun sävellaji katoaa, väri haalistuu
(keh_a, kooda_a). Tarkistus: liemen sävy ei kierry yli 30 °/s.
**Tarkistus ankkureita vasten** (ei pakotusta): jaksojen keskikohdissa pitää näkyä alku, paateema, kertaus_a,
kooda_b e-molli; keh_b es-molli; keh_c fis-molli; keh_d c-molli (t08); keh_e G-duuri; keh_f E-duuri; kooda_c F-duuri.
Vähintään 9/10, muuten säädetään parametreja.

## 4. Mikä soi, värjää
Jokainen pinta kuuluu yhteen vyöhykkeeseen. Jokaisessa taulussa jokaisella vyöhykkeellä on ≥ 10 % ruudusta
värjättävää villaa, jotta sääntö näkyy.

| Vyöhyke | Kuvassa | Energia e | Imeytyminen (63 % täydellä e:llä) | Haalistumisen puoliintumisaika | D_max |
|---|---|---|---|---|---|
| maa | maa, ranta, suo, kivet, rungot | max(matala, keski_matala) | 6 s | 30 s | 0,85 |
| puut | latvukset, kaukaiset metsävyöt, puiden heijastukset | keski | 4 s | 20 s | 0,75 |
| taivas | taivas, pilvet, vesi (heijastus, ΔL −0,05) | max(korkea, kirkas) | 3 s | 12 s | 0,65 |

e kerrotaan portilla g = smoothstep(0.05, 0.25, orkesteri_taso). Latausvaiheessa (120 Hz):
`D' = (e·s/τ_in)·(D_max − D) − (ln2/T½)·D·(1 − e)` ja `ab_z' = (e·s/τ_in)·(ab_liemi − ab_z)`:
vyöhyke muistaa imemänsä värin eikä vaihda sitä soimatta. Kauan soinut on syvällä, vaiennut haalistuu.
- **Villa:** L = L_pohja − D·(0,05 + 0,13·μ); ab = (1 − D)·ab_pohja + D·ab_z.
- **Maalattu** (okra, männynvihreä, ruskan värit): vain lasuuri ab = (1 − 0,25·D)·ab_pohja + 0,25·D·ab_z; L ei muutu.
- Elementit saavat imeytymiskertoimen 0,8–1,2 (S.hash1), ei tasaista peittoa.

**Tutti ei muutu mudaksi:** (1) yksi liemi kerrallaan, kuvassa enintään kolme liemen sävyä (yksi per vyöhyke);
(2) D_max ja ΔL ≤ 0,18: arvorakenne ja ääriviiva säilyvät; (3) liemen kroma ≤ 0,12 ja ≥ 40 % ruudusta jää kromaan
< 0,06; (4) tutti ei lisää värimassaa vaan tiheyttä (nukka, veden rivit, reliefi, viillot); (5) maalattu ei harmaannu.

## 5. Pinta ja viiva
**Temperapinta.** Litteä väripinta: perussävy + enintään 3 porrasta muodon mukaan (04, 08), portaan reuna 1,5–3 px
pehmeä. Taivas 4–6 litteää kaistaa, reunat langan mukana. Rae kiinni tasossa (liikkuu parallaksissa, ei kiehu):
pigmentti 2–3 px ΔL ±0,012; sivellin/kalkki fbm 60–150 px ΔL ±0,02, ΔC ±0,005. Rungon filmirae (0,010) pysyy.

**Ääriviiva.** Muste. Leveys 1080p:ssä: etuala 3–4 px, keski 2–3 px, kaukana 0–1,5 px (tai pelkkä sävyraja).
Leveys vaihtelee ±30 % viivaa pitkin (fbm, jakso 80–200 px), päät suippenevat, 0–5 % katkoja (käden viiva, 05, 06).
Vain maalatuissa muodoissa, horisontissa ja rantaviivassa; ei taivaan eikä veden pinnoissa. L ≥ 0,24, ei hehkua.

**Kudosreliefi** (valon tuoma, ei ruudukko):
- Langan suunta = muodon suunta: rungot pituussuunnassa, latvukset oksien suuntaisina sahalaitoina (elämänpuu, 02),
  maa korkeuskäyrien mukaan, vesi vaakaan ±2° hitaasti aaltoillen, taivas kaistojen ja pilvien reunoja pitkin.
  Paikallinen vaihtelu ±3–8°. Samalla alueella vain yksi lankasuunta, ei koskaan kahta kohtisuoraa perhettä.
- Lankaväli 1080p:ssä: kaukana 3–4 px (minimi 3), keskellä 5–7 px, etualalla 8–14 px.
- Langan profiili kosini → normaali; viistovalo ylävasemmalta (atsimuutti 135°, korkeus 30°). Varjostus ΔL: etuala
  ±0,035, keski ±0,02, kaukana ±0,008: kaukana lähes maalausta. Paksuus ±15 %, paksunnos 30–90 px välein (S.hash).
- **Nukka** vain etualatasossa (alin 12–20 % ruudusta) ja Riemannin solmuissa: tupsu 6–14 × 3–5 px, kallistuu
  valosta poispäin. Ei yksittäisiä karvoja.
- **Ei suoria lankoja:** jokainen lanka kaartuu vähintään hieman (≥ 1 px / 200 px). Ainoa suora lanka on wow 3:ssa.

**Kuva syntyy rivi riviltä (kutoutuminen).** Jokainen taulu tulee kuvaan kutoutumalla ankkurien välillä (§8),
ei ristihäivytyksellä:
- Rintama kulkee aina alhaalta ylös, rivi 8 px. Paikka F(t) = I(t)/I(t_loppu), I = ∫(0,15 + v)dt,
  v = S.voima('orkesteri_aanekkyys', {massa 2, kitka 1}).vauhti: rintama etenee musiikin voimalla ja valmistuu
  täsmälleen loppuankkurissa.
- Rivi vaihtuu 0,25 s:ssa rintaman ohittaessa; rintama on sahalaitainen (40–120 px:n lohkot ±1,5 riviä, S.hash2).
- Rintaman kohdalla 2 rivin kaista paljasta loimea (luunvalkea pystylanka 3 px välein): ainoa paikka, jossa kankaan
  rakenne näkyy. Uusi taulu näyttää heti liemen ja vyöhykkeiden nykytilan (liemi ei nollaudu).
- Rungon `ristihaivytys_s` on lineaarinen; kutoutuminen vaatii runkoon maskitilan (pyyntö tuottajalle).

**Viilto** (puupiirroksen ura, 07):
- Näyttää: V-ura, leveys etualalla 4–10 px, keskellä 2–5 px; linssimäinen, päistä suippeneva, 40–400 px, suora tai
  loivasti kaareva, POIKKI langan suunnan. Katkenneet langanpäät kiertyvät reunoilla 2–4 px. Toinen reuna saa
  viistovalon (ΔL +0,06), toinen varjon (−0,06). Paljastaa tumman pohjan (muste, L 0,26–0,32). Ei valoa, ei väriä.
- Terä kulkee 0,15–0,4 s (nopeus voima01:stä); ura jää taulun loppuun. Vain uran pikselit muuttuvat: ei kirkkauden
  muutosta muualla, ei tärähdystä. Yksi viilto ≤ 1,5 % ruudusta ja ≤ 25 % leveydestä; kertymä ≤ 12 %. Ei veteen.
- **Kolme sallittua paikkaa** (P5.4), muualla viiva on lankaa:
  1. `keh_d` (c-molli): yksi pitkä ura kasvaa kaatunutta runkoa pitkin, pituus = S.voima('matala').paikka niin kauan
     kuin liemen sävellaji on g- tai c-molli; lisäksi ≤ 3 lovea aksenteista (selva, voima01 ≥ 0,6, väli ≥ 1,0 s).
  2. `kertaus_c`: aksentit (selva, voima01 ≥ 0,8, väli ≥ 1,0 s; nyt n. 29) + jakson pyyhkäisy = yksi pitkä ura sävel
     sävelellä pyyhkäisyn suuntaan.
  3. `kooda_b`: aksentit (selva, voima01 ≥ 0,9, väli ≥ 1,0 s; nyt n. 21), aikaisintaan 3 s jakson alusta (§9);
     pyyhkäisyt pitkinä urina.

## 6. Sommittelu ja moderni ote
- **Horisontti** ei koskaan 40–55 % ylhäältä. Korkea 25–36 % (vesi/maa hallitsee: T1, T6, T8) tai matala 60–72 %
  (taivas tai rungot hallitsevat: T2, T3, T5, T7). T4 suljettu tila.
- **Tyhjä tila:** ≥ 35 % ruudusta on yksi rauhallinen villapinta ilman esineitä (vain rae ja reliefi); jaksoissa,
  joiden taso_ka < 0,5, ≥ 50 %; T4 ≥ 25 %.
- **Epäsymmetria:** massakeskipiste x ∈ [0,22; 0,40] tai [0,60; 0,78]; taulut vuorottelevat puolta (§8). Ei
  keskisymmetriaa, ei kehystä.
- **Pelkistys** viitteiden 02 ja 08 välissä: mänty = suora okrarunko 2–3 porrasta + ääriviiva, latvus litteä massa
  3–7 sahalaitaisella lohkolla, ei neulasia; kuusi = 5–9 päällekkäistä nuolilohkoa (02:n elämänpuu, mittasuhteet 08:sta);
  koivu = luunvalkea runko 3–6 mustemerkillä, ruskalatvus litteä massa 1–2 sisäportaalla. Testi: puu tunnistetaan
  64 px korkeana siluettina.
- **Mittakaava ja syvyys:** etualan rungot saavat jatkua kuvan yli (08). Ilmaperspektiivi: kaukaiset tasot L +0,08,
  C × 0,5; sumu syvyytenä vain näin, litteinä kaistoina.
- **Ornamentti on maiseman rakenne:** kuusten lohkot, lumikuormat (01), veden rivit; ≤ 10 % ruudusta. Ei reunuksia,
  ruutukuvioita, sydämiä, ruusukkeita, riimuja.
- **Moderni ote:** tyhjä tila, yksi asia kerrallaan, ja tarkkuus ja määrä, joihin käsi ei yllä: huipennuksissa (T6–T8)
  näkyvien yksityiskohtien (nukka, veden rivit, viillot) määrä 3–5-kertainen alkuun verrattuna, jokainen kohdallaan.

## 7. Liike ja kamera
F = ma kaikelle: kanava on voima (`S.voima`), ei paikka. Ei liikettä ilman ankkuria (§10).

| Kohde | Voima | Parametrit |
|---|---|---|
| Kamera (sivu, pysty, eteen) | 0,15 + orkesteri_aanekkyys | massa 6, kitka 2 (τ ≈ 3 s); 0,2–3 % ruudun leveydestä/s |
| Nukka | orkesteri_aanekkyys | massa 2, kitka 1,5, jousi 1; ≤ 4 px |
| Veden rivit | keski_matala | massa 1,5, kitka 1; 0,5–2 px |
| Kutoutumisrintama | orkesteri_aanekkyys | §5 |
| Liemi / vyöhykkeet | sävellaji / kaistat | §3 / §4 |
| A-aksentin elementti | aksentti | S.isku nousu 0,08 s, lasku 1,2 s |
| Viilto | aksentti, pyyhkäisy | 0,15–0,4 s, pysyvä |

- **Kamera siirtää:** sivuttain, pystyyn, eteenpäin (T2, T4, T5). Ei kääntöä, ei kallistusta; camcheck ≤ 20 °/s,
  tavoite < 2 °/s. Kameran pienin vauhti 0,2 %/s pitää kuvan elossa hiljaisuudessakin (saannot 13); muu pysähtyy kitkalla.
- **Parallaksi:** 5 tasoa: taivas 0, kaukainen 0,1, keski 0,35, lähi 0,7, etuala 1,0. Eteenpäin: tason skaala 1 + k·kerroin.
  Etuala on vähintään 1,6 × ruudun levyinen.
- **Harva alku ja hiljaiset jaksot (P3.2):** kamera ≤ 0,3 %/s; liikkuvat vain kutoutumisrintama, maa-vyöhykkeen väri ja
  etualan nukka. **Huipuissa:** kamera, nukka, vesi, väri ja (sallituissa jaksoissa) viillot yhtä aikaa; ei tärinää.
- **Aksentti = yksi elementti:** A-aksentti (nyt: aksentit selva, voima01 ≥ 0,8; jatkossa cue-luettelon A-luokka) →
  täsmälleen yksi elementti kaistan vyöhykkeestä (yksi latvuslohko nousee, yksi kivi saa valon, yksi veden rivi), vuorotellen
  S.hash1(i):llä. 0,5–0,8 → yksi paikallinen nukkaryhmä. Heikommat näkyvät vain kanavien kautta.
- **Fermaatti:** kitka × 3 fermaatin ajan, mikään ei käynnisty. **Hidastus/kiihdytys:** kameran ja veden voima × tempo-suhde.

## 8. Kahdeksan taulua
Rajat P5:n mukaan. Taulun liemi ja vyöhykkeet tulevat yhteisestä laskennasta, ei käsin.

| T | Jaksot (id) | Maisema | Sommittelu | Odotettu liemi | Musiikki (raportti) |
|---|---|---|---|---|---|
| T1 | alku, paateema | Ruskajärvi: tyyni laaja vesi, vasemmalla koivu- ja mäntyniemi ruskassa, kaukana matala ranta (10). | horisontti 31 %, massa vasemmalla, tyhjä vesi ≥ 45 % | e-molli sinisukka → a-molli tumma järvensininen | nousu hiljaisuudesta +15,5 dB, pitkät E2/G3, fermaatti (t01); pääteema, taso 0,76, e → a |
| T2 | siirtyma1, sivuteema, siirtyma2 | Honkakangas: okrarunkojen pylväikkö jäkäläkankaalla, latvat kuvan yläpuolella, runkojen välissä järvikaista (08). | horisontti 64 % runkojen välissä, rungot kolmessa rivissä oikealla, vasen kolmannes avointa kangasta | H, es-/as-molli → b-molli kuusenvihreä → cis-molli punaruskea | nousu ja pudotus (t02); hiljainen sivuteema hiipuu hiljaisimpaan (t03); isku kaikissa kaistoissa hiljaisuuden jälkeen (t04), nousu |
| T3 | paatos, keh_a | Pohjantaivas ja talvimaa: avara hanki, vasemmalla lumikuormaiset kuuset (01:n muotokieli), laaja taivas. | horisontti 66 %, kuuset vasemmalla, oikealla tyhjää hankea | H-/Fis-duuri lila ja roosa → häilyvä, haalistuu | +14 dB eksposition huippuun 0,89 (t05); hiipuminen ja pudotus (t06); hiljainen, ei sävellajikeskusta |
| T4 | keh_b, keh_c, keh_d | Korpi: tiheät rungot, kaatuneiden runkojen vinoverkko (06), sammalmaa, yksi valoaukko. | suljettu; kaatuneet rungot vasemmalta ylhäältä oikealle alas, valoaukko oikealla ylhäällä; sammal ≥ 25 % | es-molli oliivi → fis-molli roosa → g-molli → c-molli punamulta, tummat | tumma hiljainen es-molli; nousu hiljaisuudesta fis-mollissa (t07); c-molli selvimmillään (t08) |
| T5 | keh_e, keh_f | Avoin suo: lampareet heijastavat taivasta, vasemmalla kitumäntyjä, valtava taivas. | horisontti 60 %, männyt vasemmalla, suora lanka x 0,64 | G-duuri kirkas okra → E-duuri kirkas sinisukka | suuri nousu, laskevat pyyhkäisyt, huippu 0,93, isku (t09); E-duuripedaali, pitkä H3, hiljenee (t10) |
| T6 | kertaus_a, kertaus_b | Ruskajärvi uudelleen peilattuna: niemi oikealla, kamera matalammalla ja lähempänä; T4:n viilto kankaassa ommeltuna saumana. | horisontti 36 %, massa oikealla | e-molli → a-molli → fis-molli | teeman paluu tutti (t11), huippu 0,92 ja isku (t12); vaellus fis-mollissa, hidastuu |
| T7 | kertaus_c | Talvimaa uudelleen peilattuna ja lähempää; viillot tekevät siitä puupiirroksen (07). | horisontti 68 %, kuuset oikealla | H-duuri / h-molli lila | pitkä H-pedaali, nousu 0,98:aan (t13), maksimi-iskut, pyyhkäisy ylös, pudotus (t14) |
| T8 | kooda_a, kooda_b, kooda_c, loppu | Kulotettu kangas: tuhkanvaalea rinne, hiiltyneet rungot vasemmalla, oikealla alhaalla lampi; ylin 18 % kutomatonta loimea. | horisontti 33 %, rungot vasemmalla, lampi 20–25 % ruudusta | heikko H/Fis → e-molli → F-duuri männynvihreä → H/e | hiipuu lähes hiljaisuuteen (t15); +24 dB 2,4 s:ssa osan maksimiin (t16); F-duurisointu ja romahdus (t17); Fis4, katoaa (t18) |

| T | Taulun yksi ajatus | Mikä liikkuu | Siirtymä seuraavaan (kutoutuminen) | Hahmon paikka (ehdotus) |
|---|---|---|---|---|
| T1 | Lanka nousee hiljaisuudesta ja kutoo järven; teema värjää sen. | rintama (alku), maa-vyöhyke pedaaleista, nukka, veden rivit; teemassa kamera oikealle; ylöspäin pyyhkäisyt: veden rivit nousevat sävel sävelellä | T2 kutoutuu `siirtyma1` → `t02` | paateema: synteesin "lapsen ääni ennen valintaa" |
| T2 | Hiljaisuus haalistaa langan, ja yksi sointu värjää kankaan kerralla. | kamera eteen runkojen väliin; sivuteemassa vain haalistuminen ja nukka; t04: kaikki vyöhykkeet imevät tavallisella nopeudella (sääntö, ei wow) | T3 kutoutuu `paatos` → `t05` nousun voimalla | sivuteema: mahdollinen toinen hahmo, laulaja (synteesi luku 2) |
| T3 | Lanka kiristyy nousussa ja taivas värjäytyy; pudotuksessa yö laskeutuu kankaalle. | nopea rintama, kamera nousee nousun voimalla, taivaan väri; t06:n jälkeen wow 2 | T4 kutoutuu `keh_b` → jakson ensimmäisen paisutuksen `huippu` | ei (wow 2) |
| T4 | Korvessa lanka tummuu, ja c-mollissa ensimmäinen viilto katkaisee sen. | hidas dolly sisään; kaatuneiden runkojen viivat paksunevat keh_c:n nousussa (S.voima, ≤ +40 %); keh_d:n viilto | T5 kutoutuu `keh_e` → jakson ensimmäinen pyyhkäisy | keh_d: synteesin karkaisu |
| T5 | Lanka suoristuu: E-duurissa yksi suora loimi kantaa kymmentä solmua. | keh_e: kamera eteen suon yli, alaspäin pyyhkäisyt: tuuli kulkee ruohossa sävel sävelellä; keh_f: wow 3 | T6 kutoutuu `paluu` → `t11` (viimeinen rivi iskussa) | ei (wow 3) |
| T6 | Sama järvi kudotaan uudelleen täydellä voimalla, ja vanha viilto kantaa saumana. | kuin T1 mutta tiheämpi ja nopeampi; t12: yksi latvus; kertaus_b:n hidastus hidastaa kaiken | T7 kutoutuu `kertaus_c` → jakson ensimmäinen huippu (korostus ≥ 0,2) | kertaus_a: teeman paluu |
| T7 | Talvimaa, joka kudottiin langasta, nyt viilletään. | viillot, pyyhkäisy pitkänä urana, kamera nousee t13:n voimalla; t14: kaikki raukeaa | T8 kutoutuu `kooda_a` → jakson ensimmäisen hiipumisen loppu | mahdollinen: synteesin "väen mukahan" |
| T8 | Viilto ja punainen vesi kuluttavat kankaan, ja lanka jää auki odottamaan. | kooda_a lähes paikallaan; pääwow; viillot; veden tummuminen; loppu: uusia rivejä Fis4-sävelillä | loppu: rintama pysähtyy t18:ssa | kooda_b tai loppu |

- **T6 "nyt viillettynä" (P5.2) vs. viilto vain kolmessa paikassa (P5.4):** T6:ssa ei uusia viiltoja. T4:n pitkä ura on
  kankaassa ommeltuna saumana (luunvalkea poikittaispisto 6 px välein): arpi, joka on korjattu. Uusi viilto vasta T7:ssä.
- **Riemannin solmut (T5, wow 3).** Yksi pystysuora loimilanka x = 0,64, suon pinnasta 12 %:iin ylhäältä, 3 px,
  luunvalkea villa (taivas-vyöhyke). Ennen keh_f:ää se on löysä ja kaareva muiden joukossa. Solmut korkeuksille
  y_n = y_suo − (γ_n / 50)·L_lanka, γ = 14,13; 21,02; 25,01; 30,42; 32,94; 37,59; 40,92; 43,33; 48,01; 49,77 (synteesi).
  Solmu = nukkatupsu 9–13 × 7–9 px, sama aines ja liemi kuin lanka, ΔL +0,05 viistovalosta. Ei kiiltoa, ei hehkua,
  ei numeroita. Pysäytyskuvassa "helminauha", "koru" tai "asteikko" = poistetaan.
- **Punainen vesi (T8, pääwow):** §9. Ruskeaksi tummuminen `kooda_c`:ssä τ 8 s, loppuun asti.
- **Loppukuva (auki jäänyt loimi).** T8:n ylin 18 % on kutomatonta loimea: luunvalkeat pystylangat 4 px välein vaalean
  tyhjän (L 0,96) edessä, langat värjäytyvät liemestä kuten muu villa. `loppu`-jaksossa jokainen pitkä Fis4
  (pitkät-lista) kutoo kaksi uutta riviä (8 px) ylöspäin sävelen keston aikana; rivit ovat värjäämätöntä luunvalkeaa:
  uusi kangas alkaa. Rintama pysähtyy hiljaisuuteen `t18`. Viimeinen kuva: kulotettu maa, muutama uusi vaalea rivi,
  avoin loimi. Se luetaan jatkoksi (P5.7), ei purkautumiseksi: mitään ei pureta.
- **Alkukehys** (P2, P5.7; säkeet vain synteesin luvusta 1), `alku`-jakson sisällä, valmis ≥ 2 s ennen `t01`:
  kortti 1 "Elkötte, etinen kansa, / lasta kaltoin kasvatelko" – Kalevala, 36. runo ·
  kortti 2 "Kalevalan Kullervo on orpo, jota kasvatettiin kaltoin. Väinämöinen sanoo nämä sanat hänen kuoltuaan." ·
  kortti 3 "Jean Sibelius: Kullervo op. 7 (1892), I osa. Säveltäjä oli 26-vuotias."
- **Lopputekstit** ankkurista `t18` pysäytyskuvan päällä (pidennys äänen jälkeen tuottajan päätös):
  "Siitäpä nyt tie menevi, / ura uusi urkenevi" – Kalevala, 50. runo · "Jean Sibelius: Kullervo op. 7, I osa" ·
  esittäjät (lopullinen levytys) · "Kuvan on piirtänyt koodilla tekoäly ihmisen ohjaamana." Videon kuvaukseen:
  sävellajien värit (Flodinin muistelman neljä, muut meidän tulkintaamme) ja Riemannin virke (synteesi 4d).

## 9. Wow-hetket
Kolme, kasvavassa järjestyksessä. Ne eivät kuluta toisiaan, koska kukin käyttää eri säästettyä keinoa, ja vain ne
saavat käyttää sitä: **pohjamaalauksen vaihto** (wow 2), **suora lanka ja τ-poikkeus** (wow 3; τ-poikkeus myös
pääwowssa), **säästetty punainen** (pääwow). Kukin on maailman muutos inertialla: ruudun keskikirkkaus muuttuu
≤ 0,08 / s, ääriviiva ja arvorakenne säilyvät, ei välähdystä eikä tärähdystä. Tuottajan ehdokkaat pidetty; wow 2
muutettu: ei tähtiä solmuina (kuluttaisi Riemannin solmut ja toistaisi Heldenlebenin tähdet), ei rajan siirtoa
(kutoutuminen ratsastaa paremmin t05:n nousulla). Revontulia harkittu ja jätetty: kaksi ajatusta samaan yöhön.

**Wow 2 – Yö laskeutuu** (pienempi). Ankkuri: `t06` (pudotukset-lista: eksposition loppu, mitattu −17,9 dB huipun
0,89 jälkeen), keh_a. Kesto: laskeutuminen 2,5 s, yö `keh_a`:n loppuun.
| Aika ankkurista | Kuvassa |
|---|---|
| ennen | T3 on kutoutunut t05:n nousussa; taivas värjäytyi huipussa lilaksi ja roosaksi; hiipumisessa haalistuu säännön mukaan |
| 0 | taivaan pohjamaalaus alkaa vaihtua luunvalkeasta järvensinisen portaaseen 0.40 (#284972) zeniitistä alas: rintama p = 1 − (1 + t'/0,6)e^(−t'/0,6) |
| 0 – 2,5 s | syvä sininen laskeutuu horisonttiin; hanki pysyy luunvalkeana ja valaistuna (01:n kontrasti); taivas-vyöhykkeen haalistuva liemi näkyy syvän sinisen päällä §4:n kaavalla |
| keh_a | kudepisteet: kukin korkea/kirkas selvä aksentti nostaa yhden luunvalkean kudepisteen (2 × 6 px, langan suuntaan) taivaalle, ≤ 30, ei tuiketta, ei kiertoa, pysyvät; jos aksentteja < 8, myös pitkät sävelet midi ≥ 72 |
| keh_b | T4 kutoutuu päivänä yön päälle |
Miksi yllättää: ensimmäinen kerta, kun taulun pohja itse muuttuu (3 min vain liemi ja kutoutuminen), ensimmäinen tumma
taivas, ja se tulee hiljaisuuden pudotuksessa eikä iskussa.

**Wow 3 – Suora lanka** (hiljainen). Ankkurit: `t09` (nousu huippuun 0,93 ja A-aksentti voima 1,0 keh_f:n alussa),
`keh_f`, `t10` (pitkät-listan pitkä H3, 17 s, ja E5). Kesto koko keh_f.
| Aika ankkurista | Kuvassa |
|---|---|
| ennen | keh_e: G-duuri värjää suon kirkkaaksi okraksi; pyyhkäisyt ajavat tuulen ruohoon; kamera eteen |
| 0 (isku) | yksi elementti: löysä loimilanka vetäytyy suoraksi (jousi, kriittinen vaimennus, asettuu 0,6 s); kameran kitka × 3, liike raukeaa 2 s:ssa |
| 0 – 6 s | liemi G → E, τ_h 2,5 s (poikkeus 6 s): kulta kirkastuu vaaleaksi sinilaksi, duuri: kangas vaalenee |
| H3:n alku → loppu | valo nousee lankaa pitkin tasaisesti (sileä alku ja loppu); kun se ohittaa y_n:n, solmu n kasvaa 0,5 s:ssa |
| E5 | valo latvassa, kymmenes solmu; solmut jäävät, `paluu`-kutoutuminen peittää ne |
Miksi yllättää: ensimmäinen suora viiva 6,5 minuuttiin (§5: muut langat kaartuvat), ensimmäinen kirkas duuriliemi
kolmen minuutin mollikehittelyn jälkeen, ja hiljaisuus suuren nousun jälkeen.

**Pääwow – Punainen vesi** (suurin, viimeinen). Ankkurit: `t15` (hiljaisuus), `kooda_b` = `t16`: sisääntulo kaikissa
kaistoissa hiljaisuuden jälkeen + paisutus +24,1 dB 2,4 s:ssa + osan huippu 0,996. Kesto: ydin 9 s, jälki `kooda_c`:n loppuun.
| Aika `kooda_b`:stä | Kuvassa |
|---|---|
| −4 – 0 s | lähes paikallaan: kangas haalistunut lähes värjäämättömäksi (kooda_a ≈ 58 s hiipumista), lampi peilityyni luunvalkea-harmaa |
| 0 – 0,5 s | ohut punainen juova lammen kaukaisimpaan reunaan |
| 0,5 – 2,4 s | punainen rintama kulkee veden yli kohti katsojaa: S.voima('orkesteri_aanekkyys', {massa 3, kitka 1}), normalisoitu peittämään lammen paisutuksen huipussa |
| 0 – 6 s | liemi-ikkuna on katkennut hiljaisuuteen → e-molli lukittuu heti, τ_h 2 s (poikkeus); kaikki vyöhykkeet imevät täydellä energialla: tuhka, taivas ja avoin loimi syvenevät sinisukaksi |
| 2,4 – 8 s | tulva: rantaviiva nousee rinnettä ≤ 8 % ruudun korkeudesta (S.voima massa 6) |
| ≥ 3 s | viillot (§5) hiiltyneisiin runkoihin ja maahan, ei veteen; pyyhkäisyt pitkinä urina |
| kooda_c | liemi → F-duuri männynvihreä; vesi tummuu ruskeaksi τ 8 s; t17: kaikki raukeaa |
Miksi yllättää: täyden kroman punaista ei ole näkynyt 11 minuuttiin, kangas on juuri haalistunut tyhjäksi, ja osan
hiljaisin hetki vaihtuu sen voimakkaimmaksi. Ei välähdys: punainen leviää rintamana, kirkkaus laskee eikä nouse.

## 10. Ankkuritaulukko ja teemasääntö
Jokainen kohtaus toimitetaan ankkuritaulukon kanssa (kohtaustiedoston alussa kommenttina, saannot 9). Pakollinen muoto:

| Näkyvä tapahtuma tai liike | Cue-id tai tapahtumalista (suodatin) | Kanava | Aikavakio | Varmuus |
|---|---|---|---|---|

- Yksi rivi jokaiselle näkyvälle tapahtumalle ja liikkeelle, myös "elävälle" (nukka, vesi, kamera). **Rivi ilman
  ankkuria poistetaan kuvasta.** Ei kellosta pyörivää liikettä, ei sekunteja koodissa.
- Cue viitataan lajilla ja id:llä, ei ajalla: aksentti (A-luokka = yhden elementin selvä tapahtuma), paisutus,
  hiipuminen, kiihdytys, hidastus, fermaatti, teeman esiintymä (`teemat_kullervo1.json`), sisääntulo, hiljaisuus,
  pudotus; lisäksi pyyhkäisy, pitkä sävel, huippu. Jaksot ja t-tapahtumat `ankkurit_kullervo1.json`:sta.
- Varmuus kopioidaan lähteestä: mitattu / todennäköinen / kirjallisuuden mukaan.

**Oletusvasteet** (kaikki taulut samoin, ellei tämä ohje toisin sano):
| Cue-laji | Vaste kuvassa |
|---|---|
| aksentti | A-luokka: yksi elementti (§7); muut kanavien kautta |
| paisutus | kameran ja kutoutumisrintaman voima kasvaa; vyöhykkeet imevät (kanavat) |
| hiipuminen | haalistuminen (§4), kitka kasvaa |
| kiihdytys / hidastus | kameran ja veden voima × tempo-suhde |
| fermaatti | liike pidättyy (kitka × 3), mikään ei käynnisty |
| teeman esiintymä | teeman pysyvä kuvan vastine (`docs/teemat.md`) |
| sisääntulo | kaistan vyöhyke alkaa imeä; kaikki kaistat yhtä aikaa = koko kangas imee |
| hiljaisuus | liike raukeaa kameran minimiin; liemi-ikkuna katkeaa |
| pudotus | liike raukeaa ~1 s; ei välähdystä (wow 2 vain t06:ssa) |
| pyyhkäisy | yksi elementti juoksee sävel sävelellä (veden rivit, ruoho, viillon ura) |
| pitkä sävel | yksi pysyvä lanka tai valo lankaa pitkin |
| huippu | ei omaa tapahtumaa, paitsi wow-ankkureissa |

**Teemasääntö:** jokaisella musiikin teemalla on yksi pysyvä kuvan vastine, joka tunnistetaan joka esiintymässä
(`docs/teemat.md`). Vastine on ele tai muoto tämän ohjeen pinnalla, ei symboli eikä teksti; sen väri tulee liemestä;
se ankkuroidaan teeman esiintymä -cueen; mittakaava ja paikka saavat vaihtua taulusta toiseen, muoto ei.
Se ei jää sumun, tekstin tai hahmon alle (saannot 10).

## 11. Hahmot
Hahmot (Kullervo ja muut) suunnitellaan `docs/hahmot.md`:ssä ja piirretään `visual/hahmo.js`:n rigillä (saannot D).
Ne noudattavat tämän ohjeen pintaa (litteä tempera, reliefi), ääriviivaa, palettia ja liemeä sekä liikesääntöjä (§7, F = ma).
Hahmon paikat ovat ehdotuksia (§8); wow-hetkissä hahmo ei kilpaile maailman muutoksen kanssa.

## 12. Typografia
- **Kirjain:** Sitka (Windowsin järjestelmäfontti, muuttuva, optiset koot). CSS `'Sitka Text', 'Sitka', Georgia, serif`;
  otsikkokoot `'Sitka Heading'`, säkeet `'Sitka Display'`. Ei ladattuja fontteja (saannot 6). Rakentaja tarkistaa
  stillistä, että Sitka eikä Georgia piirtyy (ä, ö, heittomerkki). Julkaisulisenssin tarkistaa tuottaja.
- **Väri:** muste #33261D vaalealla taustalla (paikallinen L ≥ 0,6), luunvalkea #EEE7D8 tummalla. Kontrasti ≥ 4,5:1.
  Ei varjoa, ei hehkua, ei laatikkoa (index.html:n text-shadow ja keskitys poistetaan).
- **Sijoittelu:** vasen tasaus x = 9 % leveydestä, aina taulun tyhjässä tilassa; ei keskitettyä tekstiä.
- **Alkukehys:** säe Sitka Display 44 px (1080p), riviväli 1,3, pystyasento; lähde ("Kalevala, 36. runo") Sitka Small
  22 px, versaali, harvennus 0,08 em, peittävyys 0,75; kortit 2–3 Sitka Text 30 px. Tekstilohkon yläreuna 18 %
  korkeudesta (T1:n taivas). Häivytys 1,5 s sisään ja ulos, ei liikettä, ei kirjoituskone-efektiä.
- **Kuunteluopas (P2):** Sitka Text 30 px, enintään 2 riviä × 48 merkkiä, alareuna 9 % korkeudesta. Häivytys 0,6 s.
  Ei pianissimon, wow-hetkien eikä viiltojaksojen päälle. Julkaisussa YouTube-tekstityksinä; vedos 1 poltettuna.
- **Lopputekstit:** säe Sitka Display 44 px, muut Sitka Text 28 px, riviväli 1,6, avoimen loimen vaalealla alueella,
  muste. Häivytys 1,5 s; rivit peräkkäin, kukin vähintään 4 s.

## 13. Tarkistuslista (kriitikko ja ohjaaja; kyllä = hyväksytty)
1. **Ankkuritarkastus:** onko pätkän jokaisella näkyvällä tapahtumalla ja liikkeellä ankkuritaulukon rivi (cue tai
   kanava), ja osuuko jokainen tapahtuma cueensa ruudun tarkkuudella?
2. **Matto-testi:** sanooko ulkopuolinen pysäytyskuvasta jotain muuta kuin "matto", "ristipisto" tai "pikselitaide"?
3. **Teknologia-testi:** puuttuuko kuvasta "teknologia/tekoäly/digitaalinen" -vaikutelma (ei hehkua, ruudukkoa, partikkeleita)?
4. **Maisematesti:** nimeääkö katsoja maiseman (järvi, kangas, hanki, korpi, suo, kulo) 3 sekunnissa?
5. **Mutatesti:** erottuuko tutti-stillissä ≥ 4 paletin väriä, ääriviiva ja ≥ 40 % pintaa kromalla < 0,06?
6. **Tapiola-testi:** onko still mahdoton sekoittaa Tapiola- tai Kokkonen-videoon (vaalea tempera, ääriviiva, reliefi)?
7. **Puhelintesti:** näkyvätkö ääriviiva ja reliefi YouTube-pakkauksen jälkeen puhelimella, ilman raidoittumista, ja
   täyttyykö §2:n vähimmäiskirkkaus?
8. **Värjäyssääntötesti:** sanooko katsoja ilman selitystä 30 s:n jälkeen, että väri tulee musiikista?
9. **Välähdystesti:** pysyykö ruudun keskikirkkauden muutos ≤ 0,08 / s jokaisessa iskussa, ilman tärinää ja pomppua?
10. **Kameratesti:** camcheck ≤ 20 °/s, ei kääntöä, ja näkyykö parallaksi vähintään neljässä tasossa?
11. **Aksenttitesti:** liikuttaako jokainen A-aksentti täsmälleen yhtä elementtiä?
12. **Kutoutumistesti:** syntyykö uusi taulu rivi riviltä alhaalta ylös ja valmistuuko se loppuankkurissaan?
13. **Viiltotesti:** onko viiltoja vain keh_d:ssä, kertaus_c:ssä ja kooda_b:ssä, ja alkaako jokainen aksentista tai pyyhkäisystä?
14. **Palettitesti:** ovatko stillin värit vain paletin ja silmukan sekoituksia, ja puuttuuko säästetty punainen ennen kooda_b:tä?
15. **Ankkuritesti (liemi):** näyttääkö liemi §3:n tarkistuspisteissä oikean sävellajin värin?

## 14. Koepätkä 1: 0:26–0:52, taulu T1
**Rajaus.** Aikajanalla T1 = `alku` → `siirtyma1`; renderöidään testiajoin vain komentorivillä. Pätkässä alku-jakson
loppu (rintaman viimeiset rivit, fermaatti) ja pääteeman alku (e-molli, a-mollin alku).

**Kerrokset takaa eteen** (y = % korkeudesta ylhäältä, x = % leveydestä; parallaksikerroin suluissa):
1. **Taivas** (0; taivas): y 0–31. Luunvalkea villa, 5 litteää kaistaa L 0,94 → 0,86 alaspäin; alin kaista y 26–31
   ruskan roosa maalattuna. Langat kaistojen suuntaan, väli 3–4 px. Ei ääriviivaa.
2. **Kaukainen ranta** (0,1; puut): y 29–35. Matala rinne harmaa villa L 0,72; sen päällä metsävyö, villa
   oklch(0.58 0.02 130) #767D71; yläreunassa muste 1,5 px. Metsävyö on teeman ensimmäinen näkyvä värjäytyjä.
3. **Niemi** (0,35; maa ja puut): x 0–36, y 20–40. Maa harmaa villa (maa). 6 koivua (luunvalkea runko, 3–6
   mustemerkkiä; latvus punamulta, okra tai kelta, maalattu) ja 2 mäntyä (okrarunko, männynvihreä latvus); muste
   2–3 px. Latvukset puut-vyöhykettä (lasuuri ≤ 25 %).
4. **Järvi** (0,35 → 0,7 alaspäin; taivas): y 33–86. Villa L 0,80 horisontissa → 0,72 alhaalla, vaakalangat 3 → 8 px.
   Niemen heijastus y 36–52: peilattu, korkeus × 0,8, L +0,06, C × 0,6, vaakalangat katkovat. ΔL −0,05 taivaasta.
5. **Etuala** (1,0; maa): y 84–100, x 45–100 (jatkuu kuvan ulkopuolelle 1,6 × leveys): 3 litteää kiveä (harmaa villa,
   2 porrasta, muste 3,5 px) ja kanervanukka (värjättävä villa). Vasen alakulma tyhjää vettä.

**Ankkuritaulukko (malli §10:n muodolle):**
| Näkyvä tapahtuma tai liike | Cue / lista | Kanava | Aikavakio | Varmuus |
|---|---|---|---|---|
| Kutoutumisrintaman viimeiset rivit | `alku` → `t01` | orkesteri_aanekkyys | massa 2, kitka 1; valmis t01:ssä | mitattu |
| Etualan ja niemen maan värjäytyminen (pedaalit) | – | max(matala, keski_matala) | 6 s / T½ 30 s | mitattu |
| Metsävyön ja heijastusten värjäytyminen (teema) | `paateema` | keski | 4 s / T½ 20 s | mitattu |
| Taivaan ja veden värjäytyminen | – | max(korkea, kirkas) | 3 s / T½ 12 s | mitattu |
| Liemen sävy sinisukka → järvensininen | `paateema` (e → a) | chroma_0..11, orkesteri_taso, karheus | τ_h 6 s | mitattu |
| Liike pidättyy | fermaatit (soi) | – | kitka × 3 | mitattu |
| Yksi elementti (latvuslohko, kivi tai metsävyön osa kaistan mukaan) | aksentit: selva, voima01 ≥ 0,8 | – | S.isku 0,08 / 1,2 s | mitattu |
| Nukkaryhmä | aksentit: selva, 0,5–0,8, matala/keski_matala | – | S.isku 0,05 / 0,6 s | mitattu |
| Veden rivit nousevat sävel sävelellä | pyyhkäisyt (ylös), sävelet | – | rivi per sävel, lasku 0,8 s | mitattu |
| Nukan heilunta | – | orkesteri_aanekkyys | massa 2, kitka 1,5, jousi 1 | mitattu |
| Veden rivien aaltoilu | – | keski_matala | massa 1,5, kitka 1 | mitattu |
| Kamera oikealle | – | 0,15 + orkesteri_aanekkyys | massa 6, kitka 2; 0,2–1,5 %/s | mitattu |

**Ei vielä:** viilto, wow-hetket, Riemann, hahmot, tekstit, kutoutuminen T2:een, säästetty punainen, teeman kuvan
vastine (odottaa `teemat.md`:tä), muut taulut, rungon maskitila (rintaman viimeiset rivit saa tehdä taulun sisällä
paljaan loimen päälle).
**Katsotaan (P5.9, §13):** maisema vai matto; näkyykö, että pedaalit värjäävät rannan ja teema metsävyön; tutti ilman
mutaa; parallaksi ja kamera ilman pomppua; vähimmäiskirkkaus; pakkaus ja puhelin.
