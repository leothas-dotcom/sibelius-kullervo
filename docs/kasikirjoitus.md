# Käsikirjoitus: Kullervo, I osa – "Kortti kotoa" (tuottaja 7.12.2026, versio 3, SITOVA)

Yksi puhdas versio: korvaa versiot 1 ja 2 (ne ovat gitissä, commit 81514bd ja aiemmat). Nikon toimeksiannot sanatarkasti: `docs/tuotanto.md`
P19–P24. Lähteet: Kalevalan runot 31–36 (luonne ja teot, ei sitaatteja), `docs/kuunteluopas.md` (rakenne §3, soittimet §6.6, teemakirja §7),
mitatut cuet (`annotations/`, `runs/kortit/`). Ajat ovat lukuapu; koodi käyttää cue- ja ankkuri-id:itä, ei sekunteja.

## 1. Juoni
**Hänellä on postikortti kotoa, ja hän matkustaa Suomen halki ehtiäkseen kotiin itsenäisyyspäiväksi. Hän seuraa kortin kuvia paikasta
toiseen. Kun hän pääsee perille, talo on pimeä.**

Nuori mies, keltatukkainen, reppu selässä. Kädessä monikuvakortti: seitsemän pientä kuvaa reitistä etelästä pohjoiseen ja yksi iso kuva,
puutalokatu, jonka yhdessä ikkunassa palaa kaksi kynttilää. Takana käsin "6.12." Hän katsoo seuraavaa kuvaa, menee siihen paikkaan ja
yrittää päästä eteenpäin. Hän on Kullervo: hänessä on enemmän voimaa kuin maailma kestää, ja se mihin hän tarttuu, hajoaa. Kesä vaihtuu
kaamokseen, maa käy vastaan, yhden aamun hän on rauhassa. Talvella hän puskee läpi jään, pyryn ja tunturin ja näkee kaupungin valot.
Itsenäisyyspäivän iltana joka ikkunassa palaa kaksi kynttilää, paitsi kortin talossa. Taivas repeää punaiseksi, hän nousee sitä vastaan,
päästää irti, jättää kortin postiluukkuun ja kävelee pois.

Kalevalan pohja: runo 34 (saa tietää perheensä elävän ja lähtee etsimään), runo 31 ja 35 (kaikki työ hajoaa käsiin: kaski, aita, soutu,
nuotta), runo 36 (palaa ja löytää kodin tyhjänä).

## 2. Kuka hän on (Nikon vaatimus 1) ja missä se näkyy
| puoli | teko, josta katsoja sen näkee | kohtaus |
|---|---|---|
| kaunis, väkevä, uhmakas | ei väisty aaltoa, nauraa; puskee pyryä vastaan | K02, K15 |
| paino ja orpous | hartiat painuvat fraasin lopussa; katsoo ikkunoihin ulkoa | K02, K18 |
| luonnon lapsi | polkee harjutietä kädet irti; juoksee joutsenten alla | K03, K12 |
| oma hiljainen laulu | laulaa laiturilla yksin | K05, K16 |
| voima ilman mittaa | haluaa auttaa ja rikkoo kaiken | K06, K09, K10 |
| ylpeys | nousee laelle ja huutaa | K07, K17 |
| mitä hänelle tehdään | kaamos vie kortin, korpi eksyttää, suo pettää, auto ajaa ohi | K08–K11 |
| mitä hän olisi voinut olla | pitää hiutaletta kämmenellä rikkomatta | K13 |
| kohtalo | pimeä ikkuna, punainen taivas, lähtö | K18–K21 |

## 3. Säännöt, jotka koskevat jokaista kohtausta
**3.1 Ei reunuksia.** Kohtaukset alkavat suoraan kuvassa. Postikortti on esine hänen kädessään, ei kuvan kehys. Ainoa reunus on K21:n loppu.

**3.2a KORTTI NÄYTETÄÄN KATSOJALLE VAIN K01:SSÄ (Niko 7.12.2026, tuotanto.md P27; KUMOAA alla olevan rituaalin ja kaikki kohtausten
"korttirituaali"-maininnat).** K01:n jälkeen kortti on vain esine hänen kädessään: hän saa ottaa sen esiin ja katsoa sitä (puoli- tai
kokokuvassa, kortti pienenä kädessä), mutta lähikuvaa kortista, POV-näkymää, koko ruudun korttia, peukaloa ruudulla ja postimerkkiä EI
näytetä. Kun kortti liikkuu (tuuli K08), itse esine kääntyy, ei sen kuva. K21 päättyy ilman reunusta ja ilman tekstiä.

**3.2 (kumottu rituaalin osalta, ks. 3.2a) Kortti on kartta (yksi yhteinen piirtäjä `visual/kohtaukset/kortti_esine.js`).** Ruudut: 1 järvi ja laituri · 2 harjutie ·
3 savusauna · 4 tunturi · 5 korpi ja suo · 6 joutsenlampi · 7 jäinen järvi. Iso kuva = koti. Rituaali, aina cuessa, 2–4 s:
(1) lähikuva käsistä ja kortista, peukalo siirtyy seuraavaan ruutuun; (2) kortti koholla oikean maiseman edessä: ruudun kuva ja maisema
ovat sama sommitelma; (3) kortti taskuun ja TEKO. Kortti kuluu matkalla (K06 halkeama, K08 ryppy, K10 märkä, talvella huurre); iso
kotikuva pysyy ehjänä. Koko rituaali: K01, K02, K05, K07, K12, K14, K17, K18. Muissa enintään 1,5 s vilkaisu.

**3.3 Joka kohtauksessa HALUAA · TEKEE · ESTE · TUNNE**, ja katsoja voi kertoa ne kuvasta. Malli on K06. Ei kuolleita hetkiä: hän ei
katso mihinkään yhtä fraasia pidempään tekemättä jotain käsillään tai jaloillaan. Fermaatti on pysähdys kesken teon (kirves ylhäällä,
jalka ilmassa), ei tyhjä katse. Yli 4 s ilman hänen tekoaan = vika.

**3.4 Musiikkikerrokset (ankkuritaulukossa rivi jokaiselle):**
1. Pulssi ja rytmi → hänen tekonsa tahti: yksi liike per `iskut`-isku tai `tahdin_alut`; kun rytmi vaihtuu (`rytmin_vaihdot`
   tiedostossa `soitinryhmat_kullervo1.json`, `kiihdytykset`, `hidastukset`, `triolit`), teon tahti ja laatu vaihtuu näkyvästi.
2. Melodia → yksi korkeus kuvassa: `melodia_f0` ja `fraasi_vaihe` ohjaavat katsetta, kättä, korttia, lintua tai valokeilaa.
3. Basso ja urkupiste → maa: maininki, hanki, suon pinta, pilvikatto (`basso_f0`, `matala`, `urkupiste`).
4. **Soitin → kuka liikkuu.** Jokaisen kohtauksen rivi "SOI" alla kertoo kantavan soittimen (lähde: kuunteluopas §6.6). Sääntö:
   **jouset = maa** (vesi, heinä, lumi, puut, eläinlauma) · **käyrätorvi = hänen äänensä ja kaukaisuus** (laulu, huuto, kaiku
   vastarannalta) · **klarinetti ja oboe = hänen kasvonsa ja kätensä** (katse, ele, hengitys) · **huilu = linnut, hiutaleet, valo
   korkealla** · **pasuunat, tuuba ja fagotti = paino** (kallio, runko, jää, hänen askeleensa) · **tremolo = värinä** (kaisla, höyry,
   lehti, liekki) · **tutti = hän ja maa törmäävät**. Kun kantava soitin vaihtuu, liikkuva asia vaihtuu samalla hetkellä.
   Sibelius vaihtaa väriä fraasi kerrallaan ("sointilohkot"), ja saumoissa musiikki pysähtyy: kuvassa sama.
5. Pidetyt sävelet (`pitkat`) = hän pitää jotain koholla tai paikallaan; sisääntulot (`sisaantulot`) = uusi asia tulee kuvaan.
Jokaisella A-aksentilla ja subito-cuella on oma, eri vastaanottaja; ei koko ruudun välähdystä, tärähdystä tai pysäytystä.

**3.5 Logiikka ja fysiikka (tarkastetaan liikkeestä, ei vain stilleistä):** nopeus on jatkuva (paikka = sileän nopeuden integraali,
teon vaihe etenee monotonisesti); askelen pituus = kuljettu matka, jalat eivät liu'u; valo lähtee lähteestä (lamppu, aurinko, ikkuna)
ja varjot poispäin siitä; linnun siivet lyövät ylös ja alas; kädet ovat oikeasti esineessä; savu, höyry ja tukka taipuvat samaan
tuuleen; asu, reppu, kortin kunto ja valon suunta jatkuvat kohtauksesta toiseen. Älä juoksuta häntä syvyyssuuntaan sivukuvan asennolla.

**3.6 Säilytä toimiva** (Niko: "todella hienoja ja todella upean näköisiä"): miljööt, värit, kasvojen kääntymiset, hahmon perusanimaatio.
Muuta sitä, mitä hän tekee. Punaista ei ole missään ennen K19:ää; tukka on kuvan ainoa kylläinen keltainen. Kasvot: jokaisessa
kohtauksessa (paitsi K01) puoli- tai lähikuva.

**3.7 Vuosi kulkee:** heinäkuu K01–K03 · elokuu K04–K06 · ruska K07 · kaamos ja marraskuu K08–K12 · ensilumi K13 · joulukuu K14–K17 ·
6.12. ilta K18–K21.

**3.8 Viimeistely** (Niko 7.12., tuotanto.md P25): jokainen liike on luonteva ja tarkoituksellinen: jokaisesta eleestä voi sanoa, mitä hän
sillä tarkoittaa ja miksi hän tekee sen. Hän ei ole paikallaan. **Kääntyminen animoidaan** (vartalo, pää ja jalat kääntyvät vaiheittain);
kuvan peilaus yhdessä ruudussa on kielletty. Sama koskee kaikkea muuta liikkuvaa (eläimet, vesi, ajoneuvot, esineet). Jokainen kuva on
kaunis suomalainen luontokuva, jossa on syvyyttä: etuala, keskiala, tausta ja ilmaperspektiivi. Kuva reagoi jokaiseen musiikin asiaan.

## 4. Kohtaukset
Muoto: aikaväli ja rajacuet · SOI (kantava soitin, kuunteluopas §6.6; *arvio* = ajan sovitus epävarma) · haluaa / tekee / este / tunne ·
tapahtumat cueittain · kuva.

### I NÄYTÖS – KESÄ: hän lähtee (esittely)

**K01 · Kortti · `alku` 0,0 – `paateema_0` 7,1**
SOI: vain matalat jouset, tumma; urkupiste E; ostinato, jossa osa painottaa ykköstä ja bassot iskujen väliä (rytminen jännite).
Haluaa lähteä · katsoo korttia, laskee sen, nostaa katseen · tuuli nykäisee korttia · päätös.
Lähikuva kahdesta kädestä ja kortista, teoksen nimi alareunassa. Ostinaton ristipaino: kortin kulma ja kaislat värähtävät vuorotellen
(ykkönen / iskujen väli). `aksentti_A_001`: tuuli nykäisee korttia, peukalo puristaa. `accelerando_001`: kädet laskevat kortin, takaa
aukeaa kesäinen järvenselkä; mainingit kulkevat urkupisteestä. HYVÄKSYTTY stilleistä (`runs/kortti/k01v2`).

**K02 · Saimaan laituri · `paateema_0` 7,1 – `t01` 29,6 · teema 1**
SOI: sooloklarinetti, käyrätorvet piirtävät ääriviivan, urkupiste E alla → noin puolivälistä (*arvio* n. 21 s) väri kirkastuu äkkiä:
2 oboeta + 2 klarinettia, harmonia lähtee liikkeelle.
Haluaa yli järven · huitoo veneelle, vertaa korttia, panee sen taskuun, tarttuu pyörään · vene on jo selällä; aalto lyö · uhma ja ilo.
Hän on laiturin päässä ja huitoo veneelle, joka soutaa pois (airot `iskut`-iskuissa). 1a (klarinetti): käsi laskee, hartiat painuvat.
Torven ääriviiva = vene etääntyy vastarantaa kohti. 1b: koko ruudun lähikuva, kortti koholla maiseman edessä, peukalo ruudussa 1 = sama
näkymä; kortti laskee, leuka nousee. Kun oboet ja klarinetit kirkastavat värin: valo kasvoilla kirkastuu ja vesi alkaa liikkua (harmonia
liikkuu). 1c: kortti rintataskuun. `aksentti_A_002`: aalto lyö laiturin päähän, roiske; hän nauraa eikä väisty. Lopuksi tarttuu pyörän
tankoon. Kuva: laituria pitkin kohti häntä, lopussa puolikuva.

**K03 · Punkaharjun harjutie · `t01` 29,6 – `siirtyma1` 72,0 · teema 2**
SOI: pääteeman ensimmäinen täysi esitys jousilla, yli 30 tahtia; tukena ensin pasuunat ja tuuba, sitten puupuhaltimet ja torvet.
Haluaa kiertää järven · polkee · ei estettä (ainoa huoleton kohtaus) · ilo.
Vilkaisu korttiin (ruutu 2), hän nousee pyörälle. Jouset = rungot ja valojuovat vilahtavat ohi, yksi poljinkierros per isku. Pasuunat ja
tuuba = harjun paino: tie nousee, hän polkee seisten. Puupuhaltimet ja torvet = hän päästää kädet irti (`korkea_askel_005`) ja huutaa
järvelle, kaiku vastaa. `aksentti_A_003`: ensimmäinen polkaisu, sora ropisee. `aksentti_B_016`: metsä aukeaa, kaksi järveä.
`fermaatti_002`: jarrutus näköalalle, takapyörä piirtää kaaren soraan. Kuva: kamera peruuttaa hänen edellään; hahmo vähintään 25 %.

**K04 · Juna pohjoiseen · `siirtyma1` 72,0 – `t02` 88,94 · silta**
SOI: 13 tahdin silta, saumaton teemasta; lopussa liike pysähtyy sellojen ja kontrabassojen hiljaiseen tremoloon (*arvio* n. 84–89 s).
Haluaa perille nopeammin · istuu ikkunassa, kääntää kortin ("6.12."), nukahtaa, herää · rata loppuu väliasemalle · yksin laiturilla.
Maisema juoksee kerroksina jousista, kiskonsaumat `iskut`-iskuissa. Hän kääntää kortin: takana "6.12." Pää painuu lasia vasten.
`aksentti_A_004`: vastaantuleva juna lyö ikkunan ohi, hän säpsähtää hereille ja nappaa kortin. `ritardando_002`: jarrut.
`dim_aalto_007` + tremolo: hän nousee ja kävelee ovelle ikkunoiden takana; laaja kuva: juna seisoo pienen aseman tyhjän laiturin
ääressä (ulosastumista ei näytetä: Niko P37 7.12. "rikki, tarvitaanko sitä?", tuottaja: ei tarvita); tremolo = heinä ja sähkölanka värisevät, kaikki muu hiljaa. HYVÄKSYTTY perusta (`runs/kortti/k04v3`).

**K05 · Savusauna · `t02` 88,94 – `t03` 115,4 · teema 3**
SOI: käyrätorvi (mitattu ja lähteellä vahvistettu). Sävel horjuu suuren ja pienen terssin välillä; toistossa horjuu kvintti; lopuksi
suuri terssi neljästi aksentoituna. Sitten sama sello- ja bassotremolo kuin ennen teemaa (*arvio* n. 105–115 s).
Haluaa yösijan · pesee kasvonsa ja tukkansa laiturin päässä (ei ui: vaatteet päällä, tuottaja 7.12.), kuivaa tukkaa, istuu laiturin päässä penkille (jalat kannella, ei vedessä: Niko P38) ja laulaa · huomaa lahjan eikä tiedä, miten ottaa sen · kiitollisuus, ujous.
Korttirituaali (ruutu 3). Torvi on hänen laulunsa: suu auki fraasin ajan, pitkällä sävelellä keinahdus. Terssin horjunta = valo
vastarannalla vaihtuu lämpimästä kylmään ja takaisin (duuri/molli), hän kallistaa päätään sen mukana. `subito_f_001/002`: löylypilvi
saunan ovesta. Neljä aksentoitua terssiä: neljä laulettua aksenttia (suu aukeaa, rinta ja pää painavat, käsi nousee polvelta). `subito_p_001`: talon ikkunaan syttyy valo,
portailla leipä ja pyyhe; hän vaikenee. Tremolo: höyry värisee lammen yllä, hän ottaa pyyhkeen varovasti.

**K06 · Saunapuut ja vene · `t03` 115,4 – `paatos` 162,0 · teema 4**
SOI: "orkesterivärin roihu", uusi aihe ja kadenssi h-molliin; teema uudestaan diminuutiona; käynti fis-mollissa; pääteeman ydin
pasuunoilla; lopussa dramaattinen tauko tahtiviivan yli (*arvio* n. 150–162 s).
Haluaa maksaa yösijan työllä · hakkaa puut, soutaa · kaikki hajoaa käsiin · häpeä.
`aksentti_A_006`: isku, halko JA pölkky halkeavat. `007`: kirveen varsi katkeaa. `fermaatti_007–010`: kirves koholla / katsoo tynkää /
latoo pinoa, pino kaatuu. Veneelle (diminuutio = lyhyemmät, hätäisemmät vedot). `008`: hanka murtuu. `009`: airo. `010`: toinen airo.
`011`: tuhto. `012`: laita, vettä veneessä. Vene ajelehtii rantaan, hän istuu siinä airon tynkä kädessä ja nousee vasta, kun keula osuu rantakiviin (Niko P41: ei kävele veneestä kesken matkan). `013`: polvillaan rannalla, kokoaa palat. `014`: laiturin tolppa katkeaa. Pasuunat (pääteeman
ydin): hän suoristuu hetkeksi täyteen mittaansa rikkinäisen veneen vieressä. Tauko: hän seisoo kädet auki, mikään ei liiku.
Lopuksi asettaa airon palat vierekkäin, kortin kulmaan on tullut halkeama, ja lähtee ennen aamua. HYVÄKSYTTY perusta (Niko: paras kohtaus).
**K06, tauot (P47, 8.12.: ohjaaja + kriitikko + tuottajan päätös; Niko: "ei voi olla paikallaan kenraalipaussin ajan, kirves kädessä"):**
(a) Alku `t03` – `aksentti_A_006`: hän on jo pölkyn luona (enintään 1–2 askelta, valmis ennen `pizz_ehdokas_007`). Kirves on isketty pölkkyyn ja näkyy
kuvassa alusta asti. `pizz_ehdokas_007`: hän nostaa halon pystyyn pölkylle ja irrottaa kirveen. `pizz_ehdokas_008`: paino takajalalle, kirves alkaa
nousta. `pizz_ehdokas_009`: kirves pään yläpuolella; nosto on JATKUVA (ei pysähdystä huipulle), `cresc_aalto_011`:ssa selkä jännittyy ja tulee vastaliike
ennen iskua. Kamera lähtee heti alusta hitaasti kohti hakkuupaikkaa eikä pysähdy.
(b) `aksentti_A_007` – `fermaatti_007` loppu: varren katketessa liike jatkuu tyhjään ja hän horjahtaa askeleen eteen (`matala_askel_007`); terä jää
maahan. `dim_aalto_010`: hän suoristuu hitaasti, katse ensin terään maassa, sitten tynkään. `korkea_askel_011`: pieni askel taakse. `fermaatti_007`:
hän nostaa tyngän silmien tasalle ja kääntää sitä hitaasti, toinen käsi koskee säröistä päätä; liike hidastuu ja pysähtyy vasta lopussa. Fermaatin
lopussa tynkä putoaa ja hän kävelee pinolle (`fermaatti_008`). Kamera hivuttautuu koko ajan (parallaksi).


**K07 · Tunturi, ruska · `paatos` 162,0 – `pudotus_002` 188,91 · teema 5**
SOI (*arvio*): päätösteema kahdesti jyrkällä värikontrastilla: kevyt huilu + fagotti viulujen tremolon päällä, sitten tumma: sellot,
tukena fagotit, torvet ja yksi trumpetti; toinen päätösteema soolojousilla ilman katkoa. Mitattu: nousu esittelyn huippuun ja pudotus.
Haluaa nähdä, missä koti on · kiipeää juosten, nostaa kortin maisemaa vasten, huutaa · aurinko putoaa kesken · ylpeys, säpsähdys.
Kevyt lohko (huilu, tremolo): hän juoksee ylös, vaivaiskoivun lehdet värisevät, riekko lähtee lentoon. Tumma lohko (sellot, torvet,
trumpetti): laki, hän leveässä asennossa alhaalta nähtynä; porotokka virtaa rinnettä. Korttirituaali (ruutu 4), kortti koholla koko
Lappia vasten; huuto, kaiku. `aksentti_A_015–017`: kolme poroa nostaa päänsä, yksi kerrallaan. `pudotus_002` (wow 1): aurinko putoaa
tunturin taakse ja kaamos laskee taivaalta.

### II NÄYTÖS – PIMEÄ: maa käy vastaan (kehittely)

**K08 · Kaamos · `pudotus_002` 188,91 – `cresc_kaari_004` 224,87**
SOI: esittelyn loppu: kolme teemakatkelmaa käänteisessä järjestyksessä, kukin omalla soittimellaan: huilu, oboe, klarinetti; H-duuri.
Sitten ostinato katkeaa kahdesti, torvet pitävät sointua 4 tahtia, 1. viulut tulevat sisään.
Haluaa kortin takaisin · juoksee, kurottaa, kaatuu polvilleen sen perässä · puuskat · hätä, helpotus.
`subito_f_006`: ensimmäinen puuska repii kortin kädestä. Kolme katkelmaa = kortti lentää kolmeen paikkaan, joka kerta eri liikkeellä:
huilu (korkealla ilmassa, pyörii), oboe (laahaa maata pitkin kiveltä kivelle), klarinetti (painuu vaivaiskoivuun). `subito_f_007–011`:
puuska kerrallaan uuteen paikkaan; `subito_p_002–005`: kortti makaa, hän hiipii. Ostinato katkeaa kahdesti = tuuli lakkaa kahdesti
kuin seinään. Torvien pidetty sointu: kortti leijuu paikallaan hänen kätensä yläpuolella. Viulut sisään + `fermaatti_012`: hän saa sen
kiinni metsänrajassa ja painaa rintaa vasten; kortti on rypyssä.

**K09 · Korpi yöllä · `cresc_kaari_004` 224,87 – `cresc_kaari_005` 267,98**
SOI: kehittely alkaa: pääteema kaanonissa, es-molli (mitattu). Sitten musiikki jauhaa paikallaan 3 tahtia: yksi toistuva sävel,
tekstuuri ohenee kahteen huiluun ja kahteen oboeen; laskeva oboekuvio vie fis-molliin (*arvio* n. 245–268 s).
Haluaa oikaista metsän läpi · kulkee otsalampun kanssa, raivaa oksia · pöllö; runko murtuu käsiin · eksynyt.
Kaanon = hänen askeleensa ja niiden kaiku: valokeila löytää rungon, ja sama liike toistuu viiveellä syvemmällä metsässä (toinen ääni).
Toistuva sävel: hän pysähtyy, jalka ilmassa; lamppu vilkkuu samaa tahtia; naavasta tippuu pisara per sävel. Huilut ja oboet: vain
kaksi valopistettä (pöllön silmät) pimeässä. `aksentti_A_026`: pöllö lähtee keilaan ja kameran yli. Laskeva oboekuvio: höyhen leijuu
alas. `aksentti_A_027`: runko murtuu hänen käsissään. `fermaatti_017–018`: hän päästää irti, lamppu himmenee.

**K10 · Aapasuo, pitkospuut · `cresc_kaari_005` 267,98 – `dim_aalto_025` 302,24**
SOI: pääteema kaanonissa 21 tahdin fis-urkupisteen päällä (*arvio*).
Haluaa yli suon · tasapainoilee lankulta lankulle · joka lankku pettää eri tavalla · sitkeys.
Urkupiste = suon musta pinta, täysin tasainen horisonttiin; kaanon = hän ja hänen peilikuvansa vedessä puoli askelta jäljessä.
`subito_f_012–017`: lankku halkeaa / keikahtaa / uppoaa / ponnahtaa / katkeaa keskeltä / lähtee kellumaan; musta vesi nousee raosta.
`fermaatti_019–023`: jalka ilmassa, hän koettaa seuraavaa lankkua. Viimeisessä hän putoaa polvia myöten ja vetää itsensä ylös; kortti
kastuu. Ei komediaa.

**K11 · Linja-autopysäkki · `dim_aalto_025` 302,24 – `matala_sisaan_012` 328,92 · c-molli**
SOI: pääteema augmentoituna pianissimo; nousee esiin huilujen ja yläjousten tiheistä, hienosti kuvioiduista säestyskuvioista; c-molli.
Haluaa kyydin · kuivaa korttia hihaan, nousee ja nostaa kätensä · auto ajaa ohi · leuka tiukkana, lähtee kävellen.
Tiheä kuviointi (huilut, yläjouset) = räntä vaakasuoraan, tiheää ja hienoa, katulampun valokeilassa. Augmentoitu teema = hänen
hitaat, isot liikkeensä: istuu, ottaa kortin, kuivaa sen hihaan, pitää sitä lampun valossa (kaksi kynttilää näkyvät). `ritardando_005`:
kaukaa valot. Hän nousee ja NOSTAA KÄTENSÄ. `aksentti_A_033`: linja-auto ajaa ohi pysähtymättä, valot pyyhkivät hänen ylitseen, räntä
pyörteilee perässä. Käsi laskee. Kortti taskuun, hän lähtee kävelemään.

**K12 · Suolampi, joutsenet · `matala_sisaan_012` 328,92 – `aksentti_A_039` 388,02**
SOI: C-duuri; puupuhaltimilla pääteeman muunnos, joka kuulostaa uudelta teemalta; dominanttiurkupiste G 46 tahtia = kehittelyn suurin
jännite; tekstuuri käy levottomammaksi, pääteeman katkelman purkaukset yhä kiihkeämpiä.
Haluaa päästä mukaan · juoksee joutsenten alla kädet levällään · ne menevät etelään, hän jää · kaipuu.
Korttirituaali (ruutu 6). Puupuhaltimet = joutsenet (uusi teema = uusi olento kuvassa): ne juoksevat veden pintaa, siivet lyövät ylös
ja alas. Urkupiste = lammen pinta ja horisontti pysyvät liikkumatta, kun kaikki muu kiihtyy. `accelerando_006`: hän lähtee juoksuun.
Purkaukset `aksentti_A_034–038`: viisi viimeistä nousee, yksi iskua kohti. Huipussa hän pysähtyy lammen reunaan ja katsoo perään.

**K13 · Ensilumi · `aksentti_A_039` 388,02 – `subito_f_020` 415,11 · E-duuri (wow 2)**
SOI: laskeva mollisointujen ketju vajoaa toonikaan, joka onkin E-duuri; sointu pidetään 14 tahtia pizzicatojen kanssa; sitten pääteema
duurissa, epäröiden, kirkkailla yläpuupuhaltimilla; lopussa (*arvio*) tumma, raskas lohko: matalat jouset + fagotit, "väärä alku".
Ei halua mitään (ainoa hetki, kun hän ei yritä) · ottaa hiutaleen kämmenelle · joutsenen varjo; talvi tuli · rauha, sitten kiire.
`aksentti_A_039`: aurinko murtautuu, kaikki kirkastuu. Pidetty sointu: hän pitää kämmentä ojossa koko soinnun ajan. Pizzicatot:
hiutaleet osuvat veteen renkaiksi, yksi kerrallaan. Puupuhaltimien epäröivä teema: hän hymyilee, ensin vähän. `aksentti_A_040`: jälkeen
jääneen joutsenen varjo pyyhkii hänen ylitseen. Matalat jouset + fagotit: pilvi palaa, valo kylmenee, lampi alkaa jäätyä reunoilta;
hän tajuaa, että on joulukuu, ottaa kortin (ruutu 7) ja lähtee.
**K13, jäätyminen (P47, 8.12.: ohjaaja + kriitikko + tuottajan päätös; Niko: "eihän maassa ole jäätä, kun maassa on lunta"):**
Lampi jäätyy ITSESTÄÄN, kun talvi tulee (pilvi, kylmä valo, matalat jouset): hän on todistaja, ei tekijä (K13: ei halua mitään, ei riko mitään).
Vain vesi jäätyy; lumessa ei ole jäätä eikä halkeamia. `aksentti_A_040` (joutsenen varjo) jälkeen hän kävelee rantapenkan reunalle (`aksentti_B_132`)
ja polvistuu VESIRAJAAN: lumi on hänen allaan ja takanaan, tumma vesi edessä ja alempana; kamera laskeutuu vesirajan korkeudelle, vesi etualalla.
`tasanne_021`: sormenpäät veden pintaan, rengas leviää. Rytmin vaihdossa (409,5) ensimmäiset jääneulaset kasvavat rannan reunasta ja kaislojen
juurelta hänen sormensa VIERESTÄ (eivät sormesta): hän tuntee kylmän. `aksentti_B_133`: käsi vetäytyy. Hän nousee; jää kasvaa reunoilta ja
kaukorannalta matalien jousten mukana (`matala_askel_021`), lampi harmaantuu. Kortti pienenä kädessä, hän lähtee. Poistettu: jääkiekko ja
halkeamat lumessa, "jää halkeaa sormen alta", säpsähdys.


### III NÄYTÖS – TALVI: läpi (kertaus)

**K14 · Saimaa jäässä · `subito_f_020` 415,11 – `t11` 437,8 (wow 3, kova leikkaus)**
SOI (*arvio*): kertaus alkaa poikkeuksellisen selvästi; soitinnus lähes kuin alussa: matalat jouset, urkupiste ja ristiin painotettu ostinato.
Haluaa oikaista jään yli · astuu jäälle, koettaa kantapäällä, kävelee · riite halkeaa askeleesta · uhkarohkeus.
K01:n järvi samasta kohdasta, nyt jäässä. Korttirituaali (ruutu 7). Ostinaton ristipaino = askel ja jään vastaus vuorotellen.
`aksentti_A_042`: halkeama lähtee hänen kantapäästään pitkänä viivana selälle. Hän jatkaa.
**K14, laituri ja jään koettaminen (P47, 8.12.: ohjaaja + kriitikko + tuottajan päätös; Niko: "nyt tuntuu, että hän kokeilee sitä laituria"):**
Lavaste: laiturin kansi on selvästi jään YLÄPUOLELLA (n. 0,6 m, kolmannes hahmon korkeudesta), lunta kannella, pystykylki ja tolpat näkyvät, tolpat
jäässä kiinni (tumma rengas juuressa); kansi heittää varjon jäälle. Kuva sivusta tai 3/4-kuvana (ei syvyyskävelyä), profiili näkyy kokeissa.
`aksentti_A_041`: yhden elementin tapahtuma (lumi pöllähtää kannen reunalta), hän kävelee kannella. `aksentti_B_134`, `ritardando_006`: pysähtyy
päähän, katse alas jäälle, ISTUUTUU reunalle ja laskee jalat alas (jos istuutuminen ei toimi sujuvasti: kyykky reunalla, käsi kannessa).
`aksentti_B_135`: koe 1, kantapää koskettaa jäätä kevyesti. `aksentti_B_136` → `cresc_aalto_037`: koe 2 liukuu kokeeksi 3: paino siirtyy vähitellen
jalalle, käsi vielä reunalla, hiushalkeama kantapään vieressä. `aksentti_A_042`: jää kestää, särö lähtee kantapään vierestä pitkänä viivana selälle.
`aksentti_B_138`: hän päästää irti ja seisoo jäällä; `cresc_aalto_038`: kävelee selälle. Poistettu: matala kansi jään tasossa ja kannelta suoraan jäälle kävely.


**K15 · Jää, lumipyry · `t11` 437,8 – `kertaus_b` 484,0 · teema 8**
SOI (*arvio, lähteet ristiriidassa*): pääteema kuten esittelyssä (klarinetti ja torvet, sitten jouset); toisen lähteen mukaan vaskilla
ja puupuhaltimilla. Mitattu: `tasanne_ff`.
Haluaa pysyä pystyssä ja suunnassa · puskee pyryä vastaan · pyry lyö, jää paukkuu, hän kaatuu kerran ja nousee · kovuus.
Sama muotokuva kuin K02, kovempana: 1a kumarassa, 1b nostaa pään ja näkee vastarannan valon, 1c laskee pään ja puskee.
`aksentti_A_043`: pyry lyö. `aksentti_A_044–045`: jää paukkuu, hän kaatuu polvelleen ja nousee. Yksi askel per isku.

**K16 · Kylmä sauna · `kertaus_b` 484,0 – `tasanne_ff_004` 536,5 · teema 3**
SOI (*arvio*): siltamateriaali ja sivuteeman 1. osa (torviteema) yhtä aikaa E:n dominantilla.
Haluaa lämmitä · kantaa puut varovasti (ei riko), raapaisee tikun, puhaltaa pesään, laulaa · tuli ei ensin syty · yksinäinen lämpö.
K05:n sauna, piippu kylmä. Torvi = laulu, nyt hengityksen höyrynä, joka katkeaa fermaateissa (`fermaatti_029–031`). Tikku sammuu
kahdesti. `ritardando_007`:n jälkeen tuli syttyy: valo kasvoilla, savu piipusta, ikkunaan lämmin valo.

**K17 · Tunturi, pakkasmyrsky · `tasanne_ff_004` 536,5 – `t14` 614,87 · teema 5**
SOI (*arvio*): sivuteeman 2. osa e-mollissa jousilla; yläpuupuhaltimet jatkavat siltamateriaalia augmentoituna sen päällä.
Haluaa yli viimeisen tunturin · kahlaa, nousee kolmesti · myrsky · voitto: kohta perillä.
Jouset = myrsky ja hanki; yläpuupuhaltimet = lumilippojen reunat valossa korkealla. `aihe_F_1–3`: polvelta, kyyrystä, täyteen asentoon.
`tasanne_ff_005–010`, `aksentti_A_046–049`: jokainen isku repii yhden lumilipan eri kohdasta. `t13`: myrsky aukeaa ja ALHAALLA NÄKYVÄT
KAUPUNGIN VALOT; korttirituaali (iso kuva): sama katu. `pudotus_004`: tuuli loppuu kuin seinään.

### IV NÄYTÖS – ITSENÄISYYSPÄIVÄ (kooda)

**K18 · Puutalokatu 6.12. · `t14` 614,87 – `subito_f_024` 672,72 · teema 9**
SOI: kirjallisuus ei kerro (kooda alkaa joko tässä tai K19:ssä); mitattu: hiljainen, kooda-aiheet, hiljaisuudet.
Haluaa löytää kortin talon · kävelee katua, vertaa korttia taloihin, nopeuttaa, juoksee · ikkuna on pimeä, kukaan ei avaa · romahdus.
`aksentti_A_050`: ensimmäiseen ikkunaan syttyy kaksi kynttilää; `kooda_aihe_1`: pari kerrallaan katua pitkin. Hän pitää korttia
koholla ja vertaa. `aksentti_A_051`: ovi sulkeutuu juuri ennen häntä, lumi putoaa räystäältä. Kortti ja oikea talo rinnakkain:
sama katu, yksi ero. `aksentti_A_052`: hän koputtaa. `hiljaisuus_002–007`: höyry pysähtyy joka hiljaisuudessa; hän vajoaa portaille.

**K19 · Punaiset revontulet · `subito_f_024` 672,72 – `kooda_c` 711,0 (säästetty väri)**
SOI (*arvio*): kooda: pääteema augmentoituna, vahvistaa toonikan voimalla ja dramaattisesti; mitattu: osan maksimi, fff.
Haluaa huutaa taivaalle · nousee, lyö nyrkillä lumista aitaa, seisoo keskellä katua uhmassa · taivas · raivo.
`subito_f_024`: PUNAINEN (#BA2B28) rintamana horisontista koko taivaan yli; punainen on valoa. Augmentoitu teema = hänen hitain,
suurin liikkeensä: nousu portailta täyteen mittaan. `aksentti_A_054–070`: joka iskulla eri vastaanottaja (verhon laskos, lumi katolta,
lippu, liekit painuvat, sähkölangat, takki, tukka). `tasanne_ff_011–013`: leveä asento, kasvot ylös, lähikuva punaisessa valossa.

**K20 · Vihreä · `kooda_c` 711,0 – `hiljaisuus_008` 721,89 · F-duuri**
SOI: kirjallisuus ei kerro; mitattu: `accelerando_013`, `pudotus_005`.
Haluaa päästää irti · avaa nyrkit, katsoo käsiään · verho sammuu · tyhjyys.
`accelerando_013`: punainen kääntyy kellanvihreäksi (#A6E878) ja valuu alas; taivas näkyy kuvassa koko ajan, katu ja lumi vaihtuvat
vihreiksi. `aksentti_A_071`, `pudotus_005`: verho taittuu kasaan ja sammuu.

**K21 · Katu, yö · `hiljaisuus_008` 721,89 – loppu 774,2 · teemat 9 ja 1**
SOI: toinen päätösteema kolmesti; toistojen välissä 4 tahdin tauko ja 3 tahdin pidetty e-mollisointu; koodan avannut kuvio päättää
osan hiljaa ja tasaisesti (tauot ja soinnut mitattu: `hiljaisuus_009–013`, `subito_f_025–031`).
Haluaa jättää viestin · kirjoittaa korttiin (ei näytetä), pudottaa sen postiluukkuun, lähtee · kynttilät sammuvat · hiljainen.
Kolme toistoa = kolme tekoa: (1) kirjoittaa korttiin, (2) pudottaa sen luukkuun, (3) kääntyy ja lähtee. Joka soinnulla
(`subito_f_025–031`) yhden ikkunan kynttilät sammuvat; tauoissa mikään ei liiku paitsi hänen höyrynsä. Lapsi naapurin ikkunassa nostaa
kätensä, kun hän on jo kääntynyt. Kamera vetäytyy, reunus palaa (ainoa kerta): hän kävelee reunuksen yli, jäljet jatkuvat sen yli.
Viimeinen sointu: lapsen ikkuna jää palamaan. HYVÄKSYTTY perusta (`runs/kortti/k21b`).

## 5. Mikä esittelee Suomea
Järvi-Suomi ja Saimaa, laituri ja soutuvene, Punkaharjun harjutie, juna ja pieni asema, savusauna ja löyly, saunapuut, Lapin tunturi ja
ruska, porot, kaamos, ikikuusikko ja pöllö, aapasuo ja pitkospuut, laulujoutsenet, ensilumi, jää ja avanto, puutalokatu, siniristilippu,
itsenäisyyspäivän kaksi kynttilää, revontulet.

## 6. Koko elokuvan taso v4: ydin, tunnekaari, leikkaukset, toistuvat aiheet
**TILA: SITOVA (tuottajan päätös 15.12.2026 ohjaajan ehdotuksen ja kriitikon arvion jälkeen).** Toimeksianto: `tuotanto.md` P52 ja "Tuottajan suunta v4". Kriitikon todisteet: `runs/kortti/v4/kr5/`.

### 6.0 Tuottajan päätös (VOITTAA alla olevat kohdat 6.1–6.4, jos ne ovat ristiriidassa)
1. **Ydinlause:** *Poika, jossa on enemmän voimaa kuin maailma kestää, kantaa korttia halki Suomen ehtiäkseen kotiin 6.12.; matkalla hän alkaa oppia pitämään kiinni rikkomatta, ja kun koti on pimeä, hän ei riko mitään, jättää viestin ja lähtee.* Loppu ei ole sovinto: musiikki hiljenee avoimeen sointuun ja 8,7 s:n hiljaisuuteen (kuunteluopas §8). K21:n tunne on **suru → hiljainen luopuminen**; ainoa lohtu on lapsen ikkuna, joka jää palamaan.
2. **Kulkusuunta: kotiin päin = OIKEALLE.** Vedos 4:ssä 10 kohtausta kulkee jo oikealle ja 7 vasemmalle. Vasemmalle kulkevat K02, K07, K13, K14, K15 ja K17 käännetään **koko kohtauksen peilauksella aikajanan tasolla** (yksi kytkin per kohtaus, ei uudelleenpiirtoa; KOE ensin yhdellä kohtauksella, tuottaja katsoo; peruttavissa). Parit K02↔K15 ja K07↔K17 kääntyvät yhdessä. K04 (juna, kortin "6.12.") EI käännetä. K11:n loppukävely oikealle (auto ajaa vasemmalle, hän toiseen suuntaan). K06:n viimeiset sekunnit ja K05:n loppukatse oikealle. K12:n joutsenten lentosuunta ja K21:n lähtösuunta ratkaistaan vasta, kun peilauskoe on nähty (K21 on hyväksytty perusta: ei muuteta nyt). **PEILAUSKOE TEHTY 15.12. (tuottaja katsoi, `runs/kortti/v4/peili/p1.jpg`, `p2.jpg`): K02, K13, K14 ja K15 on peilattu (`peili: true` kohtauksen korttimäärittelyssä, toteutus `visual/kortti.js`; kehys ja kuvateksti eivät peilaudu) ja rajat 02→03, 12→13, 13→14 ja 14→15 toimivat. K07 ja K17 JÄTETÄÄN peilaamatta: K08 jatkaa K07:n kuvaa samalla tunturilla, ja peilaus rikkoisi toimivan rajan 07→08; nousu tunturille saa olla poikkeama kulkusuunnasta, ja pari K07↔K17 pysyy samanlaisena. HUOM rakentajille: peilatussa kohtauksessa koodin koordinaatit ovat ennallaan (koodin "vasen" näkyy ruudulla oikealla).** **Kohtausohjaajat kirjoittavat suunnat sanoilla "kotiin päin" ja "poispäin", eivät "vasen/oikea".**
3. **Tunnekaaren voimakkuudet musiikin mukaan:** K18 = 1–2 (hiljainen romahdus: pp ja osan pisin lähes-hiljaisuus 18 s), K11 = 2 (pianissimo), K03, K15 ja K17 huipussaan 5, K16 kasvaa koko ajan kohti K17:ää, K20: hiljainen ele fff:n päällä TARKOITUKSELLA. Kohtauksissa, joissa hän on pieni tai varjossa (K04 loppu, K09, K10, K12 alku, K15 alku, K17 alku), tunne näytetään koko vartalon asennolla ja yhdellä puolikuvalla.
4. **Kaukainen lämmin piste vain siellä, missä valolla on luonnollinen lähde:** K05 (saunan ja talon ikkuna), K15 (vastarannan mökki, on jo: vahvistetaan), K16 (ikkuna, kun tuli syttyy), K17 (kaupungin valot), K18 ja K21 (kynttiläikkunat). Ei kahta kynttilää muualla; K11:ssä korttia ei näytetä lähikuvassa (3.2a).
5. **Tarve näkyy toistuvana eleenä:** K16:ssa hän käsittelee samoja esineitä kuin K06:ssa (halot, pino), nyt varoen ja ehjin tuloksin. K05:n kahden käden ottoele (pyyhe) toistuu K21:ssä, kun hän antaa kortin luukkuun. K02 (vene), K12 (joutsenet) ja K21 (lapsi katsoo häntä) ovat "katsotaan perään" -kolmikko: K21:n loppukuva sommitellaan kuten K12:n loppu.
6. **Leikkaukset, muutokset taulukkoon 6.3:**
   - 01→02: K01:n lopun valo ja auringon paikka sovitetaan K02:n alkuun.
   - 02→03: toimii, kun K02 on peilattu (pyörä osoittaa kotiin päin).
   - 03→04: pyörän jättö ja repun otto K03:n lopussa (`fermaatti_002`:n jälkeen on tilaa); tien viivan ja kiskon korkeus sovitetaan.
   - 04→05: ei kävelyä K04:n lopussa (Niko P37); rajan kantaa vaakaviiva (asemalaiturin reuna → järvilaituri) ja värisevä heinä → kaisla.
   - 05→06: EI kovaa leikkausta iskuun (rajalla on fermaatti, isku `aksentti_A_006` on K06:n sisällä): pehmeä leikkaus; K05:n loppukuvassa näkyy halkopino ja kirves pölkyssä, ja hän katsoo niihin.
   - 06→07: häivytys lyhyt (alle 0,6 s) ja elementin kautta (aamusumu), ei koko ruudun valopesua.
   - 07→08: toimii jo; K07:n loppuun kortin otto taskusta.
   - 08→09: lampun otto repusta `fermaatti_012`:n aikana; lamppu ei ole päässä ennen sitä.
   - 09→10: pisaran ja renkaan paikka samaan kuvakohtaan.
   - 10→11: räntä alkaa K10:n viimeisinä sekunteina; käsi povitaskulle.
   - 11→12: toimii, kun K11:n loppukävely on kotiin päin.
   - 12→13: toimii, kun K13 on peilattu (aurinko samalla puolella); etuala lämpenee 3 s:ssa.
   - 13→14: K13:n lopussa kortti povitaskuun (näytetään). K14 alkaa puolikuvana: hän vilkaisee tyhjää kämmentään ja sulkee sen nyrkkiin `subito_f_020`:ssa.
   - 14→15: särö näkyy K15:n ensimmäisen kuvan etualalla.
   - 15→16: EI "kämmen oven vetimessä": häivytys lumi → höyry, ja K16 alkaa halkojen nostolla pinosta.
   - 16→17: hän astuu ulos saunasta ja ovesta lankeaa valo hangelle `tasanne_ff_004`:ssä; K17 alkaa tunturilta (ei "sama ovi").
   - 17→18: toimii (`tauko_003`).
   - 18→19: sama asento säilyy; punainen nousee horisontista, ei koko ruudun valopalkkia. K18:n viimeinen teko on kortti povitaskuun.
   - 19→20: K19 päättyy leveään asentoon nyrkit kiinni.
   - 20→21: leikkaus on jo jatkuva; vain 0,5 s:n istuutuminen korjataan vaiheittaiseksi.
7. **Jatkuvuus:** K15:n alun pyörä lumessa poistetaan (pyörä jäi K03:n loppuun). K18:n muiden talojen piipuista nousee savu, kortin talosta ei.
8. **Ajan paine** näkyy kahdessa kohdassa ilman uutta tapahtumaa: K04 kortin kääntö "6.12." ja K13:n lopun kiire.

### 6.1 Ydin
*Poika, jossa on enemmän voimaa kuin maailma kestää, kantaa korttia halki Suomen ehtiäkseen kotiin 6.12.; matkalla hän oppii pitämään kiinni rikkomatta, ja kun koti on pimeä, hän jättää viestin eikä riko mitään.*
Matka ei ole juoni vaan luonnekuva kuvina (sonaattimuoto: esittely näyttää hänen puolensa, kehittely vie ne, kertaus toistaa samat kuvat muuttuneina, kooda on kohtalo).
**HALU:** päästä kotiin; katsoja ymmärtää sen K01:ssä (`accelerando_001`: kortti lasketaan, järvi aukeaa, katse kotiin päin). **TARVE:** pitää rikkomatta ja päästää irti; katsoja ymmärtää sen K13:ssa (`tasanne_021`: hiutale kämmenellä), kun K06 on näyttänyt vastakohdan.
**Käänteet:** K01 `accelerando_001` lähtö · K06 `aksentti_A_006–007` kaikki hajoaa käsissä · K07 `pudotus_002` ylpeys saa vastauksen · K08 `subito_f_006` kortti revitään kädestä · K11 `aksentti_A_033` maailma ei auta · K13 `tasanne_021` ensimmäinen varovainen ote (K14 `subito_f_020`: hän unohtaa sen) · K18 `aksentti_A_052` pimeä ikkuna · K20 `accelerando_013` nyrkit auki · K21 viesti ja lähtö.
**Neljä korjausta isoon kuvaan:**
1. Koti on poissa kuvasta K01:n jälkeen → kaukainen lämmin piste (6.4, aihe 1).
2. K08–K12 on passiivinen (hänelle tapahtuu, tarve ei kasva) → jokaisen kohtauksen viimeinen ele on edellistä hellempi ote (aihe 2).
3. K13 opettaa pehmeyden, mutta K14–K15 on "kovettunut" → ristiriita tehdään tarkoitukselliseksi: K14:n alussa hän vilkaisee kämmentään ja sulkee sen nyrkkiin; K16 muistuttaa; K17:ssä ote on jo varovainen.
4. K19: nyrkki aitaan rikkoisi ytimen "ei riko" → aita kestää, vain lumi putoaa; hän katsoo kättään, ja K20 avaa saman käden.

### 6.2 Tunnekaari
Joka kohtauksessa: NÄKEE (katse) → AJATTELEE (ilme vaihtuu 0,5–0,8 s ennen tekoa) → TEKEE → REAGOI. ⚠ = ei välity vedos 4:ssä (kriitikkokierros, `tuotanto.md`).
| K | tunne alussa → lopussa | miten näkyy | voima 1–5 | valo ja väri |
|---|---|---|---|---|
| 01 | odotus → päätös | vain kädet: peukalo puristaa, tuuli nykäisee, kortti alas | 2 | heinäkuun kulta ja sininen |
| 02 | kaipuu → uhma ja ilo | katsoo veneen perään, hartiat painuvat, kortti taskuun, leuka ylös, nauraa aallolle | 3 | valo kirkastuu oboiden kohdalla |
| 03 | huoleton ilo | hymy, kädet irti tangosta ⚠ 57–61 jäykkä T: kyynärpäät taipuneina, kädet löysät | 3 | kulta ja vihreä, pitkät varjot |
| 04 | kärsimättömyys → yksinäisyys | kääntää kortin, nukahtaa, säpsähtää; tyhjällä laiturilla pieni | 2 | elokuun vihreä ilta, kylmenee |
| 05 | ujous → kiitollisuus | välttää katsetta, laulaa, ottaa pyyhkeen varovasti ⚠ 91–93 pesu ilmassa | 2 | lämmin ikkuna, kylmä vesi |
| 06 | into → häpeä | hymy, sitten tynkä silmien tasalle, polvillaan ⚠ 122–129 ele liian pieni | 4 | lämpö sammuu, aamun harmaa |
| 07 | ylpeys → säpsähdys | leveä asento, huuto ⚠ 182–189 käsi lanteella 7 s | 5 | ruskan okra, yksi valolaikku joka sammuu |
| 08 | hätä → ahdistunut helpotus | kurottaa, kaatuu, hiipii, painaa kortin rintaan ⚠ 196–197 kurottaa tyhjään | 4 | kaamoksen sininen, viimeinen jälkivalo |
| 09 | varovaisuus → eksyminen | jalka ilmassa, kuuntelee, runko murtuu, päästää irti hitaasti ⚠ 229–232 käsi ja lamppu | 3 | musta ja sininen, keila ainoa lämmin |
| 10 | keskittyvä sitkeys | koettaa lankkua, putoaa, nousee ilmeettä ⚠ 297–299 ellipsi | 3 | harmaansininen, peilaus lampareissa |
| 11 | toivo → tyyni pettymys | nostaa käden, käsi laskee hitaasti, leuka tiukka | 3 | marraskuun harmaa, lampun lämmin kehä |
| 12 | kaipuu → levottomuus | juoksu, pysähtyy rantaan, katsoo perään ⚠ 355 kamera työntyy | 4 | persikka horisontissa, muu sininen, joutsenet ainoa valkoinen |
| 13 | rauha → havahtuminen | hymy hiutaleelle, kämmen ojossa, käsi vetäytyy ⚠ 405–410 ellipsi | 1 | valkokulta, hiljaisin kuva |
| 14 | varmuus → uhkarohkeus | vilkaisee kämmentä, koettaa kantapäällä ⚠ 421–424 koetus ei erotu | 3 | jään sininen ja roosa, matala aurinko |
| 15 | kovuus | kumarassa, kaatuu, nousee ⚠ pyryviivat hahmon yli | 4 | harmaansininen, vastarannan lämmin valo |
| 16 | yksinäisyys → lämpö | kantaa halot varoen, tikku sammuu kahdesti, liekki kasvoille ⚠ 484 halot jo sylissä, 530– ei ulostuloa | 2 | musta ja oranssi tuli, sininen hanki |
| 17 | sitkeys → voitto | polvi, kyyry, täysi asento ⚠ 596–603 läpinäkyvä, 610–614 nyrkki yli 4 s | 4 | violetti ja roosa, kaupungin kultapisteet |
| 18 | toivo → romahdus | juoksu, vertaa taloa, koputtaa, vajoaa portaille ⚠ 639–642 kämmen ei osu | 4 | sininen hämärä, keltaiset ikkunat; kortin talo pimeä, ei savua |
| 19 | murhe → raivo | nousee portaalta, nyrkki aitaan (aita kestää), kasvot ylös ⚠ 673–680 istuu 6 s, 699 isku ilmaan | 5 | punainen #BA2B28 valona |
| 20 | tyhjyys → hyväksyntä | avaa nyrkit, katsoo käsiään | 2 | kellanvihreä #A6E878 valuu |
| 21 | suru → rauha | ottaa kortin, kirjoittaa, luukku, kääntyy ⚠ kirjoitus ei näy | 1 | sininen yö, kynttilät, lapsen ikkuna |

### 6.3 Leikkaukset ja nivoutuminen
**Kulkusuunta:** kotiin päin on ruudulla OIKEALLE (koti aina oikealla horisontissa). Suunta saa kääntyä vain: K08 (kortti lentää vasemmalle, hän perässä), K12 (joutsenet lentävät vasemmalle etelään, hän katsoo perään), K21 (hän lähtee vasemmalle). K11: auto ajaa oikealle ja jättää hänet. *Tarkistettava vedos 4:stä, mihin suuntaan hän nyt kulkee kussakin kohtauksessa.*
**Kortin paikka kohtauksen lopussa (= seuraavan alussa):** K01 kädessä alhaalla · K02–K06 povitasku (K04: pano näytetään, ei ikkunalaudan alle) · K07 koholla kädessä = K08:n alku · K08 takin sisään rintaa vasten (näytetään) · K09–K12 povitasku (kastuu taskussa K10) · K13 pienenä kädessä (otto näytetään) · K14 povitaskuun ennen jäälle astumista · K15 povitasku · K16 povitasku · K17 kädessä · K18 kädessä · K19 povitaskuun ennen nousua · K20 povitasku · K21 otetaan taskusta, jää luukkuun.
| raja (cue) | laji | lähtevä ele → saapuva ele | mikä kantaa |
|---|---|---|---|
| 01→02 `paateema_0` | kamera jatkaa | kortti alas, katse järvelle → hän nostaa käden huitoon laiturilla | kortti kädessä, mainingit |
| 02→03 `t01` | kova leikkaus liikkeen päälle | tarttuu tankoon, jalka polkimelle → ensimmäinen polkaisu `aksentti_A_003` | pyörä, valon suunta |
| 03→04 `siirtyma1` | match cut muodolla | nojaa pyörän koivuun, ottaa repun → tien valkoinen viiva muuttuu kiskoiksi, hän ikkunassa | viiva; pyörä jää näkyvästi |
| 04→05 `t02` | match cut: asemalaituri → järvilaituri | kävelee laiturin päähän → sama kävely puulaiturilla | vaakaviiva; heinä → kaisla värisee |
| 05→06 `t03` | kova leikkaus iskuun | laskee pyyhkeen, katsoo halkopinoa → nostaa halon pölkylle | katse; kirves näkyy jo K05:n taustalla |
| 06→07 `paatos` | häivytys valon kautta | asettaa airot, lähtee, katse ylös → sama katse tunturin laelle | aamuvalo, katseen suunta |
| 07→08 `pudotus_002` | häivytys valon kautta (aurinko → sininen) | kortti koholla, huuto → sama käsi, tuuli repii kortin | käsi ja kortti samassa kohdassa |
| 08→09 `cresc_kaari_004` | häivytys pimeyden kautta | painaa kortin rintaan, ottaa lampun repusta → lamppu syttyy | rintakäsi; metsänrajan varjo |
| 09→10 `cresc_kaari_005` | match cut: pisara → rengas | päästää rungosta, keila alas → keila ensimmäiselle lankulle | pisara naavasta → rengas lampareessa |
| 10→11 `dim_aalto_025` | häivytys rännän kautta | nousee suosta, käsi povitaskulle → sama käsi, kävelee tielle | käsi taskulla |
| 11→12 `matala_sisaan_012` | kamera jatkaa | kävelee pois, auton valot katoavat → nostaa katseen: joutsenet | leuka alas → katse ylös |
| 12→13 `aksentti_A_039` | kamera jatkaa, sama sommitelma | seisoo lammella, katsoo viimeistä joutsenta → sama lampi, aurinko murtautuu | sama kulma; etuala lämpenee 3 s (ei ilta → päivä -hyppyä) |
| 13→14 `subito_f_020` | kova leikkaus + match cut kämmen | nousee, kortti kädessä → K01:n järvi jäässä | kämmen, sama kuvakulma kuin K01 |
| 14→15 `t11` | kova leikkaus liikkeen päälle | askel jäälle, säröviiva → sama jalka, pyry | särö jatkuu etualalla; hiutaleet tihenevät viimeisen sekunnin |
| 15→16 `kertaus_b` | häivytys: lumi → höyry | kämmen saunan oven vetimessä → sama kämmen sisältä, ovi sulkeutuu | ovi ja käsi |
| 16→17 `tasanne_ff_004` | kamera jatkaa oven kautta | astuu ulos, valo oven läpi → sama ovi ulkoa, hän pienenä | oven valo hangella |
| 17→18 `t14` | häivytys valon kautta | käsi koholla, kaupungin pisteet → käsi avautuu, kortti kädessä, ikkunat | pisteet → kynttiläikkunat |
| 18→19 `subito_f_024` | kova leikkaus yhteen elementtiin | vajoaa portaille → sama sommitelma, punainen nousee horisontista | sama asento; taivas nousee (ei koko ruudun palkkia) |
| 19→20 `kooda_c` | häivytys valon kautta | leveä asento, nyrkki → sama asento, nyrkit aukeavat | asento ja kädet; punainen → kellanvihreä |
| 20→21 `hiljaisuus_008` | häivytys pimeyden kautta | verho sammuu, kädet auki → yö, ottaa kortin taskusta | ei 0,5 s:n istuutumista: polvistuu vaiheittain |

### 6.4 Toistuvat aiheet
1. **Kaukainen lämmin piste kotiin päin** (ikkuna, kynttilät, savu): K02, K05, K07, K11, K15, K16, K17 (kaupunki), K18, K21; K08–K10:ssä poissa (hän on yksin). Noin 1 % kuvasta, aina fyysinen lähde (ei hehkua ilman lähdettä).
2. **Käden ote: puristus → varovainen → avoin kämmen:** K01 peukalo, K06 kirves, K09 runko, K13 hiutale, K16 halot, K19 nyrkki (aita kestää), K20 kämmenet, K21 luukku. Käytännön eleinä, ei symboleina.
3. **Peilisommitelmat** K01↔K14, K02↔K15, K05↔K16, K07↔K17: sama kamerakulma ja horisontti, yksi ero, ja ero on hänessä.
4. **Savu ja höyry = elämä:** piipun savu K05, K16 (syttyy), K18 (kortin talossa ei savua), hengitys talvella; pysähtyy hiljaisuuksissa K18 ja K21.
Jälkeen jäänyt joutsen K12–K13 säilyy; ei lisätä myöhempiin kohtauksiin.

## 7. Tekeminen v4 kohtauksittain (kohtausohjaajien työ 15.12.2026; SITOVA tuottajan ratkaisuin 7.0)
Jokainen kohtaus sai oman kohtausohjaajan, joka luki käsikirjoituksen, luvun 6, kuunteluoppaan luvun 8, cue-kortin, kriitikkolöydöt ja nykäysmittarin ja katsoi kohtauksensa vedos 4:stä. Tekstit ovat alla kokonaisina. Työkuvat `runs/kortti/v4/sNN/`. Rakentaja saa aina YHDEN työlistan kohdan kerrallaan.

### 7.0 Tuottajan ratkaisut ristiriitoihin (voittavat alla olevat tekstit)
1. **Suunnat:** K02, K13, K14 ja K15 on jo peilattu (6.0 kohta 2); työlistojen "peilauskytkin" on tehty. K07 ja K17 eivät peilaudu. K21:n lähtösuunta ja K12:n joutsenten suunta pysyvät ennallaan. K16: hän lähtee ovesta kotiin päin (ruudulla oikealle). K11: käännös pois, kävelee kotiin päin.
2. **Kortti:** K13:n lopussa povitaskuun (K14 alkaa tyhjällä kämmenellä). K07: otto vasta lopussa (`aksentti_A_017` → `pudotus_002`), ei huudon aikana. K10: korttia ei oteta esiin, käsi painaa taskua. K08:n loppu: kortti takin sisään, kortin takapuoli ei isona kuvassa.
3. **Lamppu:** K08 ottaa otsalampun repusta `fermaatti_012`:n aikana ja panee sen päähän sammuneena (lisätään K08:n työlistaan); K09 napsauttaa sen päälle.
4. **K04:n loppu:** hahmoa ei näytetä laiturilla (Niko P37 pysyy); 6.0 kohdan 3 maininta "K04 loppu" raukeaa. Pään jääminen ikkunan yläpuolelle nousussa korjataan.
5. **Hiutaleet:** K13:n hiutale on aihe, K20:n hiutale kämmenellä on sen ainoa kaiku. K21:n hiutale polvella JÄTETÄÄN POIS (kolmas kerta olisi liikaa).
6. **K21 hiljaisuudet:** hitaat katseen ja sormien liikkeet sallitaan (ei jähmettynyttä hahmoa); maailma (lumi, savu, lippu) pysähtyy. Loppukuva pysyy hiljaisuuden ajan; häivytys mustaan on renderin viimeiset 3 s.
7. **K14:** istuutuminen laiturin reunalle ja koetus istualtaan hyväksytään tavoitteeksi (vastaa Nikon alkuperäistä toivetta jään koettamisesta); jos rigin uusi toiminto ei onnistu siististi, varalla on kyykky kannen reunalla.
8. **K03:** koivun tilalla kohtauksen oma mänty. **K19:** nyrkit pysyvät kiinni loppuun, K20 avaa ne. **K06:** soudun kaksi airoa tehdään viimeisenä (raskas).
9. **Cue-id:ttömät ankkurit** (pyyhkäisyt, rytminvaihdot, tahdin alut, iskut, triolit) ovat mitattuja kanavia `soitinryhmat_kullervo1.json`- ja `tapahtumat_kullervo1.json`-tiedostoissa: niitä saa käyttää kanavina, ei sekunteina.
10. **Rakennusjärjestys:** (a) rigin yhteiset työt ensin, yksi kerrallaan: polven ja kyynärpään nykäykset (mittarin 255 + 90 tapausta), `korttiTaskuun` myös istuen, käsi povitaskulle, käsi korvalle (kupera), `huitoo`, `reunalla`, `tynka`, nousu polvelta; (b) sitten kohtaukset pahimmasta alkaen kriitikkolistan ja mittarin mukaan: K15, K17, K08, K16, K14, K06, K07, K18, K19, K12, K10, K09, K11, K13, K05, K02, K03, K04, K20, K21, K01; joka kohtauksesta ensin työlistan kohdat, jotka korjaavat bugin, sitten tekeminen, viimeisenä maisema; (c) joka vedoksesta nykäysmittari ja kriitikko.

### 7.1 K01

1. **YDIN.** Hän haluaa kotiin 6.12.; hän pitää korttia, jonka suuri kuva on talo ja yksi kynttilä-ikkuna. Estävää ei vielä ole, on vain pitkä matka (ruutu 1 = järvi). Tunne: odotus → päätös. Kullervon puoli: teema 0, "se mikä on hänen yllään" (maailma ennen häntä). Hahmoa ei ole: tunne näkyy käsien otteessa. Tarina: HALU syntyy tässä (6.1). Kortti lasketaan, ja järvi on ruudun 1 sama näkymä.

2. **LYÖNNIT**
 1. `hiljaisuus_001` 0,0 (SAAPUVA) | NÄKEE: iso talokuva, kynttilä-ikkuna. TEKEE: kädet nostavat kortin alhaalta paikalleen (~40 px, 0,3 s) ja pidättävät hengitystä; peukalot kortin alakulmissa. | kortti rinnan korkeudella, valo harson takana.
 2. `korkea_askel_001` 0,3 | ENNAKKO: sormet kiristyvät kortin alareunan alla, kortti painuu 3 px; peukalo siirtyy ruudulle 1.
 3. `aksentti_A_001` 0,5 | tuuli nykäisee (kierto, siirtymä), kädet vastustavat: kortti palaa 0,5 s:ssa ilman kumia, peukalo pysyy ruudulla 1 (haluttu paikka).
 4. `matala_sisaan_001` 1,6 | maininki ohittaa; kyynärvarret pehmenevät (uloshengitys). Kortin kulma värähtää `tahdin_alut`-iskulla ja kaislat iskujen välillä (ostinaton ristipaino). Palaa K21:ssä.
 5. `accelerando_001.alku` 3,5 (G3 päättyy 4,1) | ENNAKKO: kortti nousee 8 px, sitten lasku alkaa. `aksentti_B_001` 4,2: pieni toinen puuska kallistaa korttia 1,5°, lasku ei pysähdy.
 6. `cresc_aalto_002.alku` 5,4 → `tahdin_alut` 5,88 | kortti on alhaalla: jää alareunaan n. 20 % näkyviin, kädet ja hiha kantavat sitä. Kortti jää käteen, kuten 6.3 vaatii. Kaislat taipuvat.
 7. `tasanne_001` 6,2 → `korkea_sisaan_001` 6,8 (LÄHTEVÄ) | käsi hengittää; 6,8 (klarinetin esitahti = hänen äänensä) sormet sulkeutuvat kortin reunaan, 3 px veto = valmius K02:n huitoon. Aurinkosilta yhtyy ehjäksi pylvääksi.

3. **MAISEMA.** (a) C: saarten ja pilvien peilikuva tyyneen veteen, pehmeämpi ja tummempi, rikkoutuu `rikki(D)`:n mukaan. (b) D: koivunoksa vasempaan yläkulmaan. Se on K02:n koivu, ja se huojuu `tuuliK`:n mukaan.

4. **SÄILYY.** Kädet, hiha, kortti ja sen kuvat, harso, kameran reitti, mainingit, laituri, saaret, kaislat, valo vasemmalta, kaikki nykyiset ankkurit.

5. **RAKENTAJAN TYÖLISTA**
 1. Kortti ja kädet jäävät alareunaan (`nosto` 1150 → n. 880 px). Ankkuri `accelerando_001` → `tahdin_alut` 5,88. Keskiraskas, kohtaustiedosto.
 2. Kynttilä-ikkunan lämpö ei pimene harsossa (piirretään sävyn jälkeen, kanava `orkesteri_aanekkyys`). Ankkuri `hiljaisuus_001` ja `cresc_aalto_001`. Kevyt, kohtaustiedosto + `kortti_esine.js`.
 3. Alkunosto, ennakko ja peukalon pito (lyönnit 1–3). Ankkurit `hiljaisuus_001`, `korkea_askel_001`, `aksentti_A_001`. Keskiraskas, `piirraKortinKadet`-parametrit (ei uutta TOIMINTOa).
 4. Ristipaino, `aksentti_B_001`-puuska ja 6,8:n otteen tiukennus. Kevyt, kohtaustiedosto.
 5. Auringon x/y ja sävy sovitetaan K02:n ensimmäiseen ruutuun (6.0 kohta 6), aurinkosilta ehyeksi. Ankkuri `korkea_sisaan_001`. Keskiraskas, kohtaustiedosto.
 6. Peilikuvat ja koivunoksa (MAISEMA). Ankkuri `tasanne_001`. Keskiraskas.
 7. Hihat yhtenäiseksi paloiksi (kriitikko C). Kevyt, `kortti_esine.js`.

6. **EPÄVARMAA**
 - `parina_ehdokas_001` ja `pizz_ehdokas_001` ovat vain ehdokkaita, joten en ankkuroinut niihin mitään.
 - `iskut` ja `tahdin_alut` ovat mitattuja kanavia (0,36 · 1,78 · 3,14 · 4,44 · 5,88), eivät cue-id:itä.
 - `aksentti_A_001` on mahdollisesti vain äänitteen ensimmäinen ääni (kuunteluopas §8).
 - En nähnyt K02:n ensimmäistä ruutua tarkasti. Auringon x on arvio kontaktiarkista, ja korttisliverin sopivuus laituriin pitää katsoa renderistä.
 - Ilmeitä ei ole (ei kasvoja), joten "ajattelee" näkyy vain otteena.

Työkuvat: `F:\code\Sibelius-Kullervo\runs\kortti\v4\s01\arkki.png` ja `arkki2.png`.

### 7.2 K02

1. **YDIN.** Hän haluaa yli järven. Vene lähtee ilman häntä, ja hän huitoo, painuu kasaan, katsoo korttia ja nostaa leuan. Kaipuu muuttuu uhmaksi ja iloksi. Näkyy kaunis ja uhmakas puoli (teema 1: 1a paino, 1b uhma). Tarinassa halu kotiin saa ensimmäisen esteen, ja hän vastaa nauramalla ja tarttumalla pyörään (K03).

2. **LYÖNNIT** (§8 = musiikissa on, kuva ei vielä käytä)
1. paateema_0.alku 7,1 → aksentti_B_002 7,7. SAAPUVA: kortti on K01:stä kädessä alhaalla. Hän näkee veneen lähtevän, kulmat nousevat. B_002:ssa paino päkiöille ja käsi vie kortin povitaskuun (korttiTaskuun, 7,1–8,3). Kortti ei katoa kesken ruudun. Leveä kuva.
2. S.ev.iskut 8,3–10,06 + korkea_pois_001 9,4. Hän huitoo vapaalla kädellä, yksi heilautus per kaksi iskua. Olka johtaa, kyynärpää ja ranne tulevat perässä, katse on veneessä. Kimallus himmenee ja huitominen hidastuu.
3. korkea_sisaan_002 10,9 (paateema_hyppy_1 10,5). Vene ei käänny. Käsi laskee ja hartiat painuvat. Hän ottaa kortin povitaskusta (korttiTaskuun käänteisenä, 10,9–12,2) ja kamera ajaa kasvoihin. Sooloklarinetti [§8]: ruudussa liikkuu vain hän (hengitys, silmät, tukka), vesi ja vene lähes hiljaa. Ei korttilähikuvaa.
4. aksentti_B_003 13,8 → E4 14,2. Katse nousee kortista kaislaan ja järvelle, leuka ylös (1b). Pitkän sävelen aikana kortti taskuun (14,7–15,7), näkyvästi. Kamera ulos.
5. tasanne_002 16,5. Käsi silmille, katse seuraa venettä. Toinen käsi hakee pyörän tangon (ote pysyy). Silmille nostettu käsi valuu hitaasti alas B_004:ään.
6. aksentti_B_004 19,6. Rengas nousee hänen taakseen. Hän vilkaisee olan yli: vartalo, pää ja jalat kääntyvät vaiheittain. Kulmat kurtussa, sitten hän kääntyy takaisin.
7. tasanne_002.loppu (~22,0; kuultava n. 21) + aksentti_B_005 22,4. Oboekirkastus [§8]: kapea valolaikku vastarannan harjulle ja vesi alkaa liikkua samalla hetkellä, ei yleiskirkastus. Katse seuraa huojahtavaa mäntyä. cresc_aalto_003 23,5: kasvot tuuleen, hän nojaa.
8. aksentti_A_002 25,7 / dim_aalto_002 25,9. Aalto lyö laiturin pään taakse. Hän ei väisty: leuka ylös, nauru, olkapäät nytkähtävät iskuilla. Crescendon huippu tulee vasta teeman jälkeen [§8], joten nauru kestää dim_aalto_002:n yli.
9. cresc_aalto_004 28,5 → korkea_askel_002 29,0 → aksentti_B_006 29,3. LÄHTEVÄ: hän kääntyy vaiheittain pyörään, reunavalo syttyy tukkaan, käsi sulkeutuu tankoon B_006:ssa ja helma läpsähtää. Katse on kotiin päin, ja asento jatkuu K03:n alkuun.

3. **MAISEMA.**
(a) Periaate B: yksi valon tapahtuma. Valolaikku harjun kylkeen kohdassa 7.
(b) Periaate C: pilvet ja saarten reunat peilautuvat veteen pehmeämpinä ja tummempina. Veneen rengas ja B_004:n rengas rikkovat peilin.

4. **SÄILYY.** Ilmeet ja kasvojen animaatio, kasvokuvan muoto, paletti ja miljöö, T-laituri, pyörä kannella, soutaja ja airot iskuissa, vastavalo ja varjot, yksi kameran ajo ulos, nauru ja tankoon tarttuminen. Suunnat kirjoitetaan "poispäin" ja "kotiin päin". Peilauksen jälkeen vene ja pyörän etupää osoittavat samaan suuntaan.

5. **RAKENTAJAN TYÖLISTA**
1. Kortin reitti: korvaa nykyinen haku/nosto ja `pose.kortti`-kytkin korttiTaskuun-toiminnolla (7,1 pano; 10,9 otto; 14,7 pano). Alkukuvassa kortti on kädessä (K01:n jatko). Ankkurit: paateema_0.alku, korkea_sisaan_002, E4. Keskiraskas, kohtaustiedosto riittää.
2. Roiske: lähtö poikkilavan kaukoreunan takaa, pisarat kaareutuvat kannelle. Pylväs ja vaahtomassa eivät ole pyörän ja hahmon kohdalla ilmassa. Ankkuri aksentti_A_002. Keskiraskas, kohtaustiedosto.
3. Huitominen: olka johtaa, kyynärpää +0,1 s, ranne +0,2 s, kämmen auki, hidastus korkea_pois_001:ssä. Uusi `TOIMINNOT.huitoo(vaihe)`. Keskiraskas, uusi rigin toiminto.
4. Kirkastus: valolaikku harjulle ja veden amplitudi ylös, ankkuri tasanne_002.loppu. Kevyt, kohtaustiedosto.
5. Kasvot tuuleen ja katse mäntyyn (B_005, cresc_aalto_003). Kevyt, kohtaustiedosto.
6. Kolme käsi-ankkuria uusiksi cue-kortin cue-id:iin (ks. kohta 6). Kevyt, kohtaustiedosto.
7. Peilikuvat veteen. Ankkuri orkesteri_aanekkyys (veden vaihe). Kevyt, kohtaustiedosto.

6. **EPÄVARMAA**
- Nykyiset käsi-ankkurit (silmille nosto, repun hihna) ovat `harmonia_vaihto_002/003` ja `taso_askel_006`, joita ei ole cue-kortilla. Kohdan 5 lyönnissä käytän kortin cuetä tasanne_002; ne pitää siirtää.
- Kirkastuksen tarkka aika: 21 vai 22 s. Kortilla ei ole oboe-cueta.
- Videosta en pystynyt erottamaan, onko tangolla ollut käsi jo 16–25 s. Käsi näyttää koskevan tankoa ennen 28,5:tä.
- Huitomisessa rigin kaukokäsi ei ole vaihtoehto: se on vartalon takana (Niko P46). Jos `huitoo` ei onnistu, käytetään lähikättä ja kortti paneen taskuun jo kohdassa 1.
- Rigillä ei ole "jalka polkimelle" -toimintoa. K03:n saapuva jalka jää K03:n tehtäväksi.

### 7.3 K03

1. YDIN: Hän haluaa kiertää järven ja polkee: ainoa huoleton kohtaus, eikä mikään estä. Tunne: huojentunut ilo → vapaus → hiljainen katse kauas. Näkyy puoli "luonnon lapsi" (§7 teema 2, valo lämpenee hänen ympärillään). Kohtaus vie tarinaa: voima on tässä vielä ehjää ja iloista, joten K06:n rikkoutuminen sattuu.

2. LYÖNNIT (kaikki suunnat "kotiin päin"):
1. `fermaatti_001` 30,6 (SAAPUVA; + `aksentti_B_007`, `dim_aalto_003`): hän on laiturin päässä, lähikäsi puristaa tankoa koko pidon ajan (käsi ei liiku ennen jousia, §8), hartiat painuvat. Katse kotiin päin. Kortti ottaa taskusta (`korttiTaskuun` vaihe 1→0) pidon lopussa. Kamera sisään puolikuvaan.
2. `paateema_alkuaihe_2` 31,75 → `aksentti_B_008` 33,3 + `tasanne_003` 34,2: vilkaisu korttiin kävellen, yksi askel per isku. B_008:ssa kortti takaisin taskuun (vaihe 0→1, yli 1 s), pää nousee. Pyörä hänen takanaan.
3. `paateema_hyppy_2` 35,75 + `aksentti_B_009–011` (36,8 / 38,4): leuka ja rinta nousevat, askel pitenee. Jokainen B-isku on tuulenpuuska männyissä ja tukassa.
4. `parina_ehdokas_003` 40,0 → `matala_askel_002` 40,1 → `aksentti_A_003` 41,1: tarttuu satulaan ja tankoon, kaksi juoksuaskelta, jalka yli (ennakointi: paino taakse). A_003: ensimmäinen polkaisu, sora. `korkea_isku_ehdokas_002` 41,1: lintuparvi nousee männystä (huilu/linnut-sääntö).
5. Rytminvaihto 47,2 (kanava `rytmin_vaihdot`) → `aksentti_B_016` 48,6: polkeminen rauhoittuu, hän istuu selkä suorana. B_016: metsä aukeaa, pää nousee, olemassa oleva ilme pehmenee, katse molempiin järviin. Pyyhkäisy 37,5 ja 47,4 (kanava `pyyhkaisyt`): lintuparvi kaartaa korkealla.
6. `korkea_askel_005` 57,9 → `aksentti_B_022` 58,2 → `tasanne_005` 59,0: kädet irti epäsymmetrisesti (lähikäsi ensin, toinen 0,4 s myöhemmin), kyynärpäät pehmeinä, ranteet löysinä, ei suoraa T:tä. Huuto taakse nojaten, tukka ja takki tuulessa.
7. `tremolo_ehdokas_001` 61,0 + `dim_aalto_006` 62,0 + `fermaatti_002` 62,3: kaiku-renkaat vastarannalla. Hän nauraa kaiulle ja tarttuu tankoon ennen jarrutusta (kädet tangolla 0,9 s ennen `dim_aalto_006`:ta). Takapyörän ura.
8. `korkea_askel_006` 67,1 → `tasanne_006` 68,0 → `korkea_askel_007` 71,4 → `aksentti_B_024` 71,8 (LÄHTEVÄ): taluttaa pyörän koivulle jo 63,6–65,0, nojaa sen runkoon 67,1. Käsi otsalle vain 65,0–67,1. Sitten vetää repun olalta (68,0), kantaa sen kädessä (71,4), pyörä jää koivua vasten (K04 match cut).

3. MAISEMA: (a) järvien ja pilvien peilikuva molemmin puolin tietä (kortti 10, periaate C/I). (b) Etualalle kehys: tumma mänty tai kaisla yhteen kulmaan (D).

4. SÄILYY: miljöö ja paletti, tien korkeus melodian mukaan, poljinkierros per isku, pyörän/hahmon erillispiirto, kasvot ja ilmeet, kamera, kaiku-renkaat, ura.

5. RAKENTAJAN TYÖLISTA:
1. Kädet irti pehmeiksi (epäsymmetria, pehmeät kyynärpäät, löysät ranteet). Kohdistuu `korkea_askel_005`:een. Keskiraskas. Muutos keho.js:n `pyoraily` `irti`-osaan.
2. Kortti `korttiTaskuun`-toiminnolla (`fermaatti_001`, `aksentti_B_008`). Kevyt, kohtaustiedosto.
3. Lopun repun otto, pyörän nojaus koivuun ja otsakäden lyhennys (`korkea_askel_006`–`aksentti_B_024`). Raskas. Uusi TOIMINNOT.reppu(vaihe) ja nojauspiirto.
4. Lintuparvet (`korkea_isku_ehdokas_002`, pyyhkäisyt). Kevyt, kohtaus.
5. Otteen pito fermaatissa. Kevyt.
6. Rytminvaihto 47,2: istuutuminen ennen B_016:ta. Kevyt.
7. Peilikuvat ja etukehys. Keskiraskas, kohtaus.

6. EPÄVARMAA: Pyyhkäisyillä ja `rytmin_vaihdot`-kanavalla ei ole cue-id:tä K03-kortilla (kuunteluopas §8, aikoja ei tarkistettu datasta). Koivua ei ole kohtauksessa, mänty kelpaa. Lintuparven ankkuri on kortin kuvausta heikompi. Nykäysmittari: k03 on 25 nykäystä, joista 67,1 kovin (1,52, kE.E). Ilmeitä en voinut tarkistaa kokonaan, joten "hymy/nauru" käyttää vain olemassa olevia ilmeitä. Videon 29–72 s katsoin kontaktiarkeilla.

### 7.4 K04

1. **YDIN.** Hän haluaa perille nopeammin. Hän istuu junassa, tarkistaa kortin takaa "6.12.", nukahtaa ja säpsähtää, ja rata loppuu väliasemalle. Tunne kulkee kärsimättömyydestä yksinäisyyteen. Näkyvä puoli on voima ilman kohdetta: väkevä poika, jolla ei ole mitään tehtävää (§7 teema 1c, orpo). Kohtaus tuo koko elokuvaan ajan paineen (6.0 kohta 8), ja matka päättyy väärään paikkaan ennen yösijaa.

2. **LYÖNNIT**
1. matala_pois_001 (72,5), SAAPUVA: hän istuu jo ikkunassa, leveä kuva. Hän NÄKEE radan edessä ja AJATTELEE "nopeammin" (kulmat yhteen). Hän TEKEE: oikea käsi vetää repun olkahihnaa, selkä painuu penkkiin (K03:n repun otto jatkuu). REAGOI: uloshengitys, vaunun keinahdus iskuissa. Kamera lähtee ikkunaa kohti.
2. cresc_aalto_007 (73,8) → aksentti_B_027 (74,4): hän naputtaa ikkunalautaa kahdella sormella, tahti kiihtyy vauhdin mukana. Toinen käsi hakee povitaskun, ja kortti nousee taskusta.
3. aksentti_B_028 (76,8): kortti pienenä kädessä, puolikuva. Ilme pehmenee (koti). Peukalo liikkuu kortin reunaa pitkin.
4. aksentti_B_029 (78,1) → ritardando_002 (78,8): ilme muuttuu 0,6 s ennen tekoa. Hän kääntää kortin peukalolla ja etusormella ja katsoo takapuolta. Sitten katse menee ulos laskevaan aurinkoon ja takaisin kortille, rystyset vaalenevat.
5. aksentti_B_030 (81,2), B_031 (81,9) ja matala_sisaan_002 (82,5): pää nytkähtää alas ja nousee, painuu uudestaan ja asettuu lasia vasten. Kortti valuu kädestä polvelle. Nämä matalat iskut kuva ohittaa nyt.
6. aksentti_A_004 (83,1): ennakkona pää nytkähtää 0,12 s ennen iskua. Vastaantulevan junan valokaista pyyhkii hänen yli. Silmät aukeavat, ja käsi nappaa kortin nyrkkiin ennen kuin se putoaa.
7. matala_askel_004 (83,1) → ritardando_002: kortti menee NÄKYVÄSTI povitaskuun (kesto 1 s, ei ikkunalaudan alle). Jarrutus heittää vartaloa eteen (F = ma), ja käsi tarttuu edessä olevaan selkänojaan. Katse seuraa hidastuvaa asemaa.
8. korkea_isku_ehdokas_004 (86,6), LÄHTEVÄ: hän nousee, vetää hihnat ja kävelee ovelle. Aseman lamppu syttyy kylmänvalkoisena (triangeli). dim_aalto_007 (88,4): laaja kuva, kamera vetäytyy.

3. **MAISEMA.** (a) Auringon heijastuspylväs sillan alla olevaan jokeen (periaate C). Se vierii vauhdin mukana ja hiipuu ritardandossa. (b) Loppuvalo väritön (ei lämmin eikä kylmä), kuten kuunteluopas §8 K04 suosittaa avoimen kvintin vuoksi. Silloin K05:n lämmin/kylmä on ensimmäinen värilämpö.

4. **SÄILYY.** Junan ja ikkunoiden rakenne, elokuun iltarusko, kamera-avaimet, kiskosaumat, ilmeet (uupumus, ihmetys), kortin käännös (korttiKierto), vastaantulevan junan ajoitus, tremolo-heinä ja -lanka sekä ulosastumisen poisto (P37).

5. **RAKENTAJAN TYÖLISTA**
1. Kortti povitaskuun näkyvästi istuen (A_004+0,6). Keskiraskas. Käytä `korttiTaskuun`; jos istuva pohja ei toimi, tarvitaan uusi pito-asento rigiin.
2. Pidempi uni: ankkurit B_030, B_031 ja matala_sisaan_002, ei vain cresc_aalto_008. Kevyt, kohtaustiedosto.
3. Katseen vaihto kortin takapuolelta aurinkoon ja takaisin (`S.ennakoi`, B_029, tahdin_alut). Kevyt, kohtaustiedosto.
4. Loppuvalo väritön (dim_aalto_007) ja lamppu syttyy cuessa korkea_isku_ehdokas_004. Kevyt, kohtaustiedosto.
5. Jokiheijastus (vauhtikanava). Kevyt, kohtaustiedosto.
6. Sormien naputus ikkunalaudalla (B_027→B_028). Keskiraskas, uusi `TOIMINNOT.naputus`.
7. Jarrutuksen etukumara ja selkänojan ote (ritardando_002). Keskiraskas, kohtaustiedosto.

6. **EPÄVARMAA.**
- 2 fps ei erota säpsähdystä: 83,5 näkyy vain valokaista, ja kortti on silloin vielä kädessä.
- 84,1 kortti katoaa ikkunalaudan alle (kriitikon löydös, näin saman).
- Nousun aikana (86,6–88,0) pää jää ikkunan yläreunan yläpuolelle ja näkyy vain selkäreppu ja torso. Se voi näyttää viasta; korjaus olisi korkeampi ikkuna-aukko.
- Loppukuvassa (88,4) hahmoa ei näy lainkaan, vaikka cue-kortti sanoo "yksin laiturilla". 6.0 kohta 3 vaatii pienen hahmon asennon. Ulosastumisen poisto (P37) ja tämä ovat ristiriidassa, joten tarvitaan tuottajan päätös. `ULOS_LAITURILLE`-lohko on valmiina, mutta rikki.
- Tuki `korttiTaskuun`-toiminnolle istuessa on todentamatta.

Työkuvat: F:/code/Sibelius-Kullervo/runs/kortti/v4/s04/sheet_1.png, sheet_2.png ja sheet_3.png.

### 7.5 K05

1. YDIN: Hän haluaa yösijan mutta ei osaa pyytää; pesee tien pois, laulaa itsekseen, ja kun lahja odottaa laiturilla, hän ottaa sen kahdella kädellä kuin särkyvän. Ujous → kiitollisuus. Näkyy teema 3, hänen hiljainen laulunsa (§7), ja tarinan ensimmäinen varovainen ote (6.1 aihe 2), jonka K06 rikkoo.

2. LYÖNNIT
1. pudotus_001 + tauko_001 | SAAPUVA: näkee savun nousevan suoraan, katse saunaan ja alas; peukalot repun hihnoihin; kävely pehmenee tauossa, uloshengitys laskee hartiat | laaja, laiturin pää oikealla. [§8 K04: valo väritön, lämpö vasta torven ensimmäisestä terssistä]
2. pizz_ehdokas_002 → 003 | käsi laiturin lautaan, polvi alas; kallistuu reunan yli, kämmenet kupiksi vedenpinnan ALLE, rengas kämmenen ympärille | kamera sisään (cresc_aalto_009).
3. pizz_ehdokas_004 → fermaatti_004 | nostaa kämmenet kasvoille, yksi veto, vesi valuu kyynärpäihin; pudistaa tukan, pisarat kannelle | puolikuva.
4. fermaatti_004 + subito_f_001 | katse löylypilveen, ujo puolihymy; istuu (käsi penkin reunaan, paino siirtyy, 1 s, ei ilmassa); laulaa, keinahdus joka pitkällä sävelellä | puolikuva, sitten lähikuva (dim_aalto_008).
5. subito_p_001 | vaikenee, ikkunaan syttyy valo; katse penkille; nousee, jää hetkeksi kumaraan, käsi niskaan: onko lahja hänelle? | laaja, ikkuna ja penkki.
6. dim_aalto_009 → fermaatti_005 | kolme hidastuvaa askelta; sormenpäät leivän päälle, ei tartu; molemmat kämmenet pyyhkeen alle, rintaa vasten (K21:n ottoele) | seuraa häntä.
7. fermaatti_006 → pizz_ehdokas_006 | silmät kiinni, pyyhe päähän, hankaus tremolon tahtiin; pisara tukasta kannelle. LÄHTEVÄ: pyyhe harteille, kääntyy vaiheittain (jalat, vartalo, leuka) kotiin päin, katsoo rannan halkopinoa ja pölkkyyn iskettyä kirvestä, kädet pyyhkeen päissä | leveämpi kuva. [§8 K05: 8 s hiljaisuudessa mikään uusi ei ilmesty, vastausta ei tule]

3. MAISEMA: (a) peilikuva (kortit 10, 19): sauna, savu ja metsänreuna pehmeämpänä veteen; renkaat rikkovat sen. (b) lämmin vastaan kylmä (periaate A): vesi kylmänä, vastaranta lämpimänä vasta terssissä.

4. SÄILYY: ilmeet ja lauluanimaatio, zoomit, löylypilvet, neljä laulettua aksenttia, ikkunan syttyminen, pyyhkeen hankaus, kävelyn nopeus, silmät sulkeutuvat, miljöö ja värit.

5. TYÖLISTA
1. Pesu veteen (nyt kämmenet ilmassa, kriitikko A): kohdista käden IK ja vesiraja, renkaat kämmenen kohtaan. pizz_002–004. Keskiraskas, kohtaustiedosto.
2. Istuutuminen: nykyinen liukuminen kneel → istuu korvataan vaiheittaiseksi (tuki, paino). Poistaa nykäyksen 93,27 (kT.E 0,48). fermaatti_004. Keskiraskas, kohtaustiedosto.
3. Lahjan ottoele (leipä sormenpäin, pyyhe kahdella kämmenellä) ja epäröinti nousussa; pehmennä nykäys 105,9 (kT.E 0,41). subito_p_001, fermaatti_005. Keskiraskas, kohtaustiedosto (kE 6 ja 3 on).
4. Loppukäännös ja halkopino + kirves kuvaan (sama paikka kuin K06:n alussa); kamera leveämmäksi lopussa. fermaatti_006, pizz_ehdokas_006. Keskiraskas, kohtaustiedosto; käännös kuten nykyinen nousun käännös (ei peilausta).
5. Alun hidastus ja peukalot hihnoissa. tauko_001. Kevyt, kohtaustiedosto.
6. Väritön alku → lämpö terssistä (lampo-kanavan rajaus). Kevyt.
7. Peilikuva. Kevyt.
Uutta rigin toimintoa ei tarvita.

6. EPÄVARMAA: vedenpinnan tarkka y laiturin päässä; näkyykö vastarannan lämpö/kylmä-horjunta videossa (en erottanut ruuduista); neljännen aksentin aika (104,89) on kanavadataa, ei cue-id, joten ikkunan valo pysyy subito_p_001:ssä; K06:n halkopinon tarkka paikka K05:n kuvassa.

### 7.6 K06
1. YDIN: Hän haluaa maksaa yösijan työllä, hakkaa ja soutaa, mutta voima rikkoo kaiken mihin hän tarttuu; into → häpeä. Näkyy "voima ilman mittaa" (§7 teema 4); luo vastakohdan, jonka K13 (hiutale) ja K16 (halot varoen) korjaavat.
2. LYÖNNIT:
1) pizz_ehdokas_007 (saapuva) | näkee halkopinon, hymyilee (into) | nostaa halon maasta pölkylle, nykäisee kirveen irti pölkystä kahdella kädellä | laaja, kamera ajaa.
2) pizz_ehdokas_008 → cresc_aalto_011 | paino takajalalle, kirves nousee yhtenä liikkeenä; hiljaisuudessa (118,9–119,5) sisäänhengitys, selkä kaartuu.
3) aksentti_A_006 | isku; ilme laajenee, hymy hyytyy 0,6 s. Viisi sisääntuloa (sisaantulo_001–004) = viisi eri vastaanottajaa: halon puoliskot, pölkyn V, lastut, tukka, hiha. aksentti_A_007: varsi katkeaa osuessaan V-uraan (ei ilmaan); matala_askel_007 horjahtaa.
4) dim_aalto_010 → fermaatti_007 | katse terään maassa, sitten tynkään (ajatus ennen tekoa); korkea_askel_011 askel taakse; nostaa tyngän silmien tasalle ja kääntää, vapaa käsi koskee säröä sormenpäillä (nyt maila-asento ~6 s). Puolikuva.
5) fermaatti_008 → _009 | tynkä putoaa; asettaa halon pinoon, KÄSI OSUU hirsiin (nyt ilmaan); pino kaatuu hitaasti, hän jää kädet puoliksi auki.
6) aksentti_A_008–012 | joka vedolla katse rikkoutuneeseen osaan ennen seuraavaa vetoa, yhä hätäisemmin (diminuutio); kaksi airoa hankaimissa, yksi käsi per airo; a012: nostaa jalat penkille.
7) triolit 144,4–147,2 → aksentti_A_013 | nousee veneessä viidessä portaassa pasuunaiskuilla (polvet, lantio, selkä, hartiat, leuka) täyteen mittaansa; kerää airon palat syliin; vene ajelehtii a013:een (nyt rantaan 150 s), köli raapii, hän horjahtaa maihin; a014: katse tolppaan.
8) korkea_askel_015 → aksentti_B_052 | polvillaan palat vierekkäin, avoin kämmen (lähikuva); 161,4 LÄHTEVÄ: nousee, kääntyy kotiin päin (oikealle), katse ylös, ensiaskel.
3. MAISEMA: (a) K05:n sauna pienenä vastarannalla, ikkunassa lämmin valo ja savu, himmenee dim_aalto_011:ssä (lämpö sammuu); (b) soutukuvaan tumma kaislakehys alakulmaan ja auringon peilipolku, rikkoutuu airon renkaista.
4. SÄILYY: iskut, pinon kaatuminen, vetojen rikkoutumiset, polvistuminen, tolpan katkeaminen, ilmeet, paletti, kameran ajo.
5. TYÖLISTA:
1) Tyngän pito: uusi TOIMINNOT.tynka (fermaatti_007), keskiraskas, rigi.
2) Veneen ajelu päättyy a013:een, nousu portaina triolien mukaan, palojen keräys (korjaa paikallaan 145,2–149,2): keskiraskas, kohtaus.
3) Pinon kosketus: päätepiste lähemmäs, käsi hirsiin (fermaatti_008): kevyt, kohtaus.
4) Lähtö: loppukäännös ja askel (aksentti_B_052): kevyt, kohtaus.
5) Halon asetus pölkylle (pizz_ehdokas_007): keskiraskas, kohtaus.
6) Soudun kaksi airoa ja hankaimet (aksentti_A_008): raskas, rigi (soutu).
7) Maisema 3a–b: kevyt, kohtaus.
6. EPÄVARMAA: videosta 2 kuvaa/s: käsien kosketukset ja ilmeet soutukuvassa (hahmo pieni) eivät erotu; K05:n loppukuvaa en tarkistanut (pz7:ssä halko on jo pölkyllä); sauna-ikkunan paikka vastarannalla ja lyöntien 6–7 ajoitus vaativat rakentajan kokeen.

### 7.7 K07

1. YDIN: Hän haluaa nähdä, missä koti on. Hän juoksee laelle, nostaa kortin maisemaa vasten ja huutaa maalle. Este on se, ettei maasta tule vastausta. Tunne kulkee ylpeydestä (täyttää kuvan ensi kertaa) säpsähdykseen, kun valo sammuu. Teema 5, ylpeys: rinta aukeaa, leuka nousee (1b). Tämä on ensimmäinen kerta, kun hänen voimansa saa tilaa eikä riko mitään. K08 repii sen häneltä.

2. LYÖNNIT
- `paatos` (SAAPUVA): Hän katsoo ylös laelle, samalla katseella kuin K06:n lopussa. Hän juoksee rinnettä, ja vapaa käsi työntää polvesta tai kiveen ylämäessä. Kortti on povitaskussa. Kuva on kokokuva rinteestä.
- `korkea_askel_016`: Riekko lähtee jalkojen edestä. Hän NÄKEE sen: pää nykäisee 0,15 s jälkeen, askel lyhenee ja katse seuraa lentoa 1,5 s. Hän hymyilee olemassa olevalla ilmeellä. Kokokuva.
- `matala_askel_009`: Hän astuu viimeisen askeleen laen kivelle ja ottaa leveän asennon (1,2 s). Kamera menee alas, tumma lohko alkaa.
- `aksentti_B_053` → `aksentti_B_054`: Käsi on povitaskulla jo ennen B_053:a ja ottaa kortin 1 s ajan näkyvästi. Hän ei seiso. Hän kävelee laen reunaa ja nostaa kortin silmän eteen. B_054:ssä kortti laskee ja katse nousee horisonttiin kotiin päin. Kortti on pieni esine kädessä.
- `aksentti_B_055` → `tasanne_ff_001`: Kortti menee taskuun (`korkea_askel_017`: hengitys). Kaksi kättä nousee suun ympärille ennen huippua. Rinta nousee ja pää taakse. Huuto huipussa: `dim_aalto_013`. Koko vartalo osallistuu (polvet joustavat, selkä kaartuu). Kädet avautuvat sivuille olkalinjaan.
- `aksentti_B_057` → `aksentti_A_015`: Hän laskee kädet ja kuuntelee. Pää kallistuu ja kaukokäsi menee korvalle. Vastausta ei tule. Katse laskee (1c) ja hän kääntyy vaiheittain porotokkaa kohti. Puolikuva.
- `aksentti_A_015–017` ja `pudotus_002` (LÄHTEVÄ): Jokaisella porolla hän ottaa askeleen laelta alas, katsoo sitä ja pysähtyy. Käsi on rento, ei lanteella. Kun kolmas poro nostaa päänsä, hän ottaa kortin taskusta ja nostaa sen kädessä auringon viimeistä laikkua kohti. Sama käsi ja kortti jatkuvat K08:ssa.

3. MAISEMA
- Valolaikku tunturin kyljessä pilven alla (kortti 1, B). Se alkaa kutistua `dim_aalto_013`:ssa ja sammuu `pudotus_002`:ssa.
- Etualan kehys (D): kelo tai oksa kuvan reunassa. Se on staattinen.

4. SÄILYY
- Ilmeet ja kasvojen animaatio.
- Juoksusykli ja jalat maassa rinteessä.
- Porotokan reaktiot viulun iskuihin.
- Kaiun renkaat.
- Auringon lasku ja valon liukuminen K08:n alkuun.
- Riekon lento.
- Vaivaiskoivun värinä.
- Kamera ja sauma K08:aan.

5. RAKENTAJAN TYÖLISTA
1. Korvaa 181–189 s:n jäätynyt askelasento ja käsi lanteella oikealla kävelyllä alas laelta. Askeleet osuvat `aksentti_A_015–017`:ään, kääntyminen on vaiheittainen. Keskiraskas, kohtaustiedosto.
2. Huudon jälkeinen kuuntelu (`aksentti_B_057`..`aksentti_A_015`) ja vartalon osallistuminen huutoon (`dim_aalto_013`). Tämä poistaa paikallaanolon 177,1–180,5 s. Keskiraskas, kohtaustiedosto (`ikT` korvalle).
3. Kortin otto ja pano näkyviksi: käsi taskulle ennen `aksentti_B_053`:a, ei ilmestymistä 167,7 s:ssa, uusi otto lopussa `aksentti_A_017` → `pudotus_002`. Kevyt, `TOIMINNOT.korttiTaskuun` riittää.
4. Riekon lähdön reaktio (katse, hymy) `korkea_askel_016`:ssa. Kevyt, kohtaustiedosto.
5. Kiipeämisote ja katse ylös `paatos`:ssa. Keskiraskas, kohtaustiedosto.
6. Laen kivelle astuminen `matala_askel_009`:ssa. Keskiraskas, kohtaustiedosto.
7. Valolaikku tunturin kyljessä ja etualan kehys. Kevyt, kohtaustiedosto.

6. EPÄVARMAA
- Kävelyn ja askelten paikka lopussa: en voinut varmistaa, miten `g()`-hidastus ja kävelyvaihe käyttäytyvät, jos he jatkavat.
- Maassa jalkojen vieressä näkyy pieniä tummia ristejä. En tiedä, ovatko ne oksia vai vika.
- Peilauksen vaikutus laelle astumiseen ja riekon suuntaan.
- Lohkojen raja (kevyt/tumma) on arvio, ei mitattu.
- Valitsin 6.0:n mukaan kortin oton loppuun. Taulukko 6.3 sanoo huudon aikana kortin koholla.

Työkuvat: `F:/code/Sibelius-Kullervo/runs/kortti/v4/s07/arkki_01.jpg` … `arkki_06.jpg`.

### 7.8 K08

1. **YDIN.** Hän haluaa kortin takaisin. Hän jahtaa sitä, kurottaa ja kaatuu polvilleen kaamoksen puuskissa. Hätä muuttuu ahdistuneeksi helpotukseksi, kun hän saa sen rintaa vasten. Näkyvä puoli on "mitä hänelle tehdään" (§7 teema 6): voima ei auta, kun tuuli vie. Samalla ensimmäistä kertaa hän pitää kiinni eikä riko (6.1, aihe 2: viimeinen ele on edellistä hellempi ote). Hän liikkuu kohti kotia, eli kuvassa oikealle.

2. **LYÖNNIT**
   1. `pudotus_002` (saapuva ele) | Hän NÄKEE auringon laskevan ja ilme sammuu. Hän TEKEE: vetää kortin taskusta rintaa vasten kahdella kädellä ja suojaa sitä kyynärvarrella. Kortti on rinnalla, ei kasvojen edessä.
   2. `fermaatti_011` ja `tauko_002` | Käyttämätön hiljaisuus: 1 s täysin tyyntä. Hän kuuntelee pää kallellaan, katse nousee tähtiin (`korkea_askel_018`), hengitys näkyy. Tuuli on 0, kortti on turvassa.
   3. `subito_f_006` | Hän AJATTELEE ihmetystä 0,5 s ennen puuskaa. Hänen sormensa puristavat kortin reunaa ja tuuli vetää sen auki. Hän REAGOI: käsi jää ilmaan ja pää seuraa korttia ylös. Kortti irtoaa vasta, kun sormet ovat auki.
   4. `subito_f_007`, `subito_f_008` | Juoksu, kurotus ja polvilleen: kädet ottavat vastaan maata vasten. Kriitikon löytö 196,5–197,1 (kurottaa tyhjään) korjataan: kurotus tehdään vain, kun kortti on enintään käsivarren mitan päässä. Muuten hän juoksee ja katse kantaa.
   5. `dim_aalto_014` ja `dim_aalto_015` (käyttämätön: tuuli lakkaa kahdesti) | Hän hidastaa jokaisessa kuin seinään osuen ja hiipii. Lumi ja lehdet pysähtyvät samalla. `subito_f_010`: askel horjahtaa taakse.
   6. `subito_p_005` ja `pudotus_003` (käyttämätön: vaimeneminen 2,6 s ennen pitoa) | Kortti nousee tuulesta. Hän pysähtyy ja nostaa käden sen alle, ilman että koskee. Kriitikon löytö 223,3–224,8 (käsi roikkuu) korjataan: käsi on selvästi kortin alla ja ottaa sen vastaan.
   7. `fermaatti_012` (lähtevä ele) | Hän nappaa kortin, painaa sen rintaa vasten ja kortti rypistyy. Ilme muuttuu helpotukseksi, ja kortti menee takin sisään.

3. **MAISEMA.**
   - Kelo tai vaivaiskoivun siluetti etualalle kehykseksi (kortti 20, periaate D). Violetti tunturi keltaista jälkivaloa vasten (periaate A).
   - Kapea persikka- tai okrakaista horisontissa, jonka kirkkaus laskee `pudotus_002`:ssa. Ei punaista.

4. **SÄILYY.** Paikka, kaamoksen sininen rintama, kolmen paikan kortti (huilu, oboe, klarinetti), hahmon ilmeet, puuskien vastaanottajat, kamera ja kulku oikealle.

5. **RAKENTAJAN TYÖLISTA**
   1. Kurotus vain kortin ulottuvilla ja sormien puristus ennen irtoamista (`subito_f_006`, `subito_f_008`). Keskiraskas, kohtaustiedosto.
   2. Käsi kortin alla ja kortti käteen ilman läpikulkua (`subito_p_005`, `fermaatti_012`). Keskiraskas, kohtaustiedosto.
   3. Kuuntelu `tauko_002`:ssa (hengitys, katse ylös). Kevyt, kohtaustiedosto.
   4. Tuulen pysähdykset `dim_aalto_014` ja `dim_aalto_015` (lumi pysähtyy, hän hidastaa). Kevyt, kohtaustiedosto.
   5. Etualan kelo ja jälkivalon raita. Kevyt, kohtaustiedosto.
   6. Nykäykset: kaukokäden kyynärpää (kT.E) hyppää 193,5 s, 194,1 s, 204,3 s ja 205,0 s, ja lisäksi 190,6 s (kE.W). Tasoitetaan inertialla. Keskiraskas, mahdollisesti rigin IK (keho.js).

6. **EPÄVARMAA.** Mittarin mukaan paikallaan ei ole yli 2 s. En voinut todentaa, tuleeko kortin ilmestyminen K07→K08-rajalla (189,5) K07:n puolelta. Katkelmien rajat on sidottu puuskajärjestykseen, ei mitattuun teemarajaan. Lopussa kortin takapuoli näkyy isona kuvassa. Se voi olla ristiriidassa säännön 3.2a kanssa, mutta lopussa kortti menee takin sisään, mikä sopii 6.3:een.

Työkuvat: F:\code\Sibelius-Kullervo\runs\kortti\v4\s08\a.png ja b.png.

### 7.9 K09

**1. YDIN.** Hän haluaa oikaista pimeän korven läpi kotiin. Hän raivaa oksia lampun valossa. Häntä estävät ääni, jota hän ei näe, pöllö ja runko, joka murtuu käsiin. Tunne kulkee varovaisuudesta eksymiseen. Näkyvät puolet: "voima ilman mittaa" ja "pienenee suuressa tilassa" (§7 teemat 4 ja 6). Tarinaa vie eteenpäin se, että hänen oma voimansa vie hänet harhaan. Viimeinen ele on ote, joka päästää irti hitaasti (6.4/2).

**2. LYÖNNIT**
1. `cresc_kaari_004` 224,9 / `cresc_aalto_020` 225,0 (SAAPUVA) | Hän tuijottaa pimeään tarkkana (ILMEET.paatos). Kortti on vielä rinnalla (K08:n loppu). Kaukokäsi napsauttaa päässä jo olevan lampun kytkimestä, ja valo syttyy 0,25 s:ssa. Lähikäsi vie kortin povitaskuun (`korttiTaskuun`, vähintään 1,2 s) ja taputtaa sen kiinni. | Leveä kuva, hän on pieni.
2. `fermaatti_013` 228,2 ja `aksentti_B_078` 228,3 | Hän kuulee äänen. Jalka nousee ilmaan ja jää siihen. Lähikäsi on kuppina korvan takana ja koskettaa sitä. Pää kallistuu, lamppu hiipuu ja palaa. `dim_aalto_018` 228,8: askel hidastuu. | Tämä on ainoa puolikuva kasvoista (6.0/3).
3. `korkea_askel_024` 231,6 | Katse ja keila nousevat latvustoon. Linssi näkyy pienenä pisteenä (ei kiekkoa).
4. `aksentti_B_080` 243,4 ja `_081` 244,2 | Hän näkee oksan keilassa, ennakkoliike 0,4 s. Käsi tarttuu oksaan ja työntää sen sivuun. Oksa seuraa kättä ja vapautuu vasta, kun sormet aukeavat. | Puolikuva.
5. `aksentti_B_083` 246,1 – `matala_askel_012` 254,0 (jauhaminen) | Hän pysähtyy ja painaa kaukokäden kämmenen etualan rungolle. `aksentti_B_084` 249,5: lähikäsi korvalle. Paino siirtyy jalalta toiselle tahdin mukaan, lamppu vilkkuu ja naavasta tippuu pisara per tahti. `paateema_hyppy_3` 249,0–251,1: leuka nousee kerran ja painuu taas. Hän ajattelee "eksyin". Vilkku, pisarat ja käsi irti loppuvat täsmälleen 254,0 (rytminvaihto 253,86). | Kamera pysyy leveänä `fermaatti_016`:n (255,3) ajan.
6. `aksentti_B_087` 257,8 – `aksentti_A_026` 259,1 | Höyhen irtoaa pöllön oksalta ja leijuu keilassa. Pöllö tulee keilaan 0,6 s ennen iskua. Iskussa pöllö lentää kameran yli. Hän säpsähtää, lähikäsi on silmien edessä ja pää taakse. `aksentti_B_088` 262,3 ja `_089` 263,0: kaksi oksan työntöä.
7. `aksentti_B_090` 263,6 ja `_091` 264,3 | Kävely loppuu kaatuneen rungon eteen. Kädet tarttuvat siihen murtumakohdan molemmin puolin, ja leuka kiristyy (uhma). | Puolikuva.
8. `aksentti_A_027` 264,9 ja `fermaatti_017` 265,6 – `fermaatti_018` 267,2 (LÄHTEVÄ) | Runko murtuu, kädet ponnahtavat puolikkaiden mukana ja säleet lentävät. Sormet aukeavat yksi kerrallaan ja palat putoavat 0,7 s:ssa. Kädet laskeutuvat, hän katsoo niitä (ilme tyhjä, eksynyt). `aksentti_B_092` 266,9: keila kääntyy alas ja naavasta putoaa pisara keilan pisteeseen. Se jatkuu K10:n renkaana.

**3. MAISEMA.**
- Etualan runkojen joukkoon tulee yksi vaalea kelo ja yksi mäntyrunko, jolloin lajit vaihtelevat (periaate F). Tämä on staattinen muutos.
- Keilan eteen tulee valolätäkkö maahan (periaate B, kriitikon ehdotus). Se seuraa keilaa ja sen kirkkautta (kanava keilan kirkkaus).

**4. SÄILYY.** Ilmeet ja kasvojen animaatio, askelpituus = kuljettu matka, keilan maski ja valo, kaiku-lamppu, pöllön lento ja kameran laajennus, runkotasot, murtuman geometria ja jousi-heilunta.

**5. RAKENTAJAN TYÖLISTA**
1. Kortti taskuun ja lampun napsautus (lyönti 1). Lamppu on alusta päässä sammuneena, K08 hoitaa oton. Kevyt, kohtaustiedosto.
2. Oksan kärki sidotaan käteen (`B_080/081/088/089`): käsi ohjaa oksaa, jousi vasta irtipäästössä. Keskiraskas, kohtaustiedosto.
3. Käsi korvalle (`fermaatti_013`, `B_084`): ikE paaGeom:n korvakohtaan ja litteä käsi pois. Kupera muoto voi vaatia rigiin uuden toiminnon. Keskiraskas.
4. Jauhaminen (`B_083`–`matala_askel_012`): kämmen rungolle ja painonsiirto tahdin mukaan. Sama toiminta, `toistoW` päättyy 254,0. Keskiraskas, kohtaustiedosto. Linssin kiekko pois kuuluu tähän.
5. Höyhen alkaa `aksentti_B_087`:stä (nyt `dim_aalto_020`, jolloin se tulee pöllön jälkeen). Kevyt.
6. Irtipäästö (`fermaatti_017`: sormet yksi kerrallaan) ja pisara `aksentti_B_092`:ssa. Keskiraskas, kohtaustiedosto.
7. Puolikuva `fermaatti_016`:ssa pois (vain `fermaatti_013`). Kevyt.

**6. EPÄVARMAA.**
- En voinut nähdä, näyttääkö K08 lampun oton `fermaatti_012`:n aikana. Se ei ole K09-kortilla.
- Pienessä kuvassa en erottanut, koskeeko käsi nyt oksaan ja lamppuun.
- Rytminvaihdolle 253,86 ei ole omaa cue-id:tä, joten ankkuri on `matala_askel_012`.
- Seisova etualan runko on uusi koodissa, ja sen paikka on tarkistettava.

Työkuvat: `F:\code\Sibelius-Kullervo\runs\kortti\v4\s09\ark0.png`–`ark3.png`.

### 7.10 K10

1. **YDIN.** Hän haluaa yli suon kotiin päin. Hän tasapainoilee lankulta lankulle, ja jokainen lankku pettää hänen painostaan eri tavalla (este: oma voima ja suon pinta). Tunne: keskittynyt sitkeys → märkä, hiljainen jatkaminen. Näkyvä puoli on "voima ilman mittaa" (§7 teema 4): K07:n ylpeyden Fis muuttuu suoksi. Tarinaa vie eteenpäin kevyt askel: raskas ensiaskel → varvaskoe → hellä ote, eli 6.1:n aihe 2.

2. **LYÖNNIT**
1. `aksentti_B_093` 4:28,2 | SAAPUVA: K09:n rungosta irronnut käsi laskee ja molemmat nousevat sivuille 0,9 s. Hän katsoo lankkua, polvet joustavat ennakkoon, ja hän astuu täydellä, itsevarmalla painolla | kamera laajana, nousee kuusten ohi.
2. `subito_f_012` + `aksentti_A_028` 4:30,7 | lankku halkeaa. Hän NÄKEE raon ja ilme muuttuu. Horjahdus taakse, `korkea_askel_029` = sisäänhengitys | `fermaatti_019` (1,2 s): jalka ilmassa, katse rakoon. Hän AJATTELEE: kevennä.
3. `subito_f_013` + `aksentti_A_029` 4:31,9 | lankku keikahtaa. Horjahdus eteen, paino hetkeksi toiselle jalalle.
4. `fermaatti_020` 4:35,6 → `subito_f_014` 4:36,5 | ensimmäinen varvaskoe: varvas laskeutuu pehmeästi lankulle, kädet levällään. Lankku uppoaa hitaasti; hän on jo siirtänyt painon ja astuu pois. `tasanne_013` 4:37,0: kevyt tasainen askel, polvet joustavat, kädet hieman alempana.
5. `fermaatti_021` 4:40,5 | puolikuva. Hän hengittää sisään (`korkea_sisaan`) ja katse käy seuraavissa lankuissa. Varvaskoe kahdesti, jalka kevyesti ja ilman nykäystä. Kamera laskee lankkujen tasalle `fermaatti_022`:ssa.
6. `subito_f_015` + `korkea_askel_030` 4:46,6 | lankku ponnahtaa. Kevennetty askel kantaa, hän ottaa lyhyen hypyn seuraavalle lankulle, ei kaadu.
7. `dim_aalto_024` 4:54,7 → `korkea_pois_009` 4:56,6 / `fermaatti_023` | tuuli kuolee. Kädet laskevat hitaasti, hartiat painuvat (uloshengitys), paino etujalalle. Hän kuuntelee, kantaako lankku.
8. `subito_f_016` + `aksentti_A_031` 4:57,4, `matala_askel_016` 4:57,8 | lankku katkeaa V:ksi ja hän putoaa polviin. Kädet tarttuvat lankun 6 reunaan. Kolme vetoa: `aksentti_B_103` 4:58,2 (+ `korkea_askel_034`), `_104` 4:58,9, `_105` 4:59,4. Ponnistuksen ilme tulee valmiista ilmeistä.
9. LÄHTEVÄ: `accelerando_005` 5:00 → `aksentti_B_106` 5:01,4 | hän nousee polvilta. Käsi painaa povitaskua päältä (kortti ei näy), jotta tiedetään sen kastuneen taskussa. `subito_f_017` 5:01,7: hän astuu irtoavalle lankulle ja pois, askeleet kiihtyvät, räntä alkaa. Käsi jää taskulle (K11:n alku).

3. **MAISEMA.** (a) Kaislasiluetti etualan reunaan (Nikon kortit D ja 11). Se liikkuu jousikanavalla, ei omia iskuja. (b) Allikoiden kaukoreuna kantaa horisontin okrakaistan väriä selvemmin: lämmin vastaan kylmä (A) ja heijastus (C).

4. **SÄILYY.** Paletti, miljöö ja lankkujen järjestys (halkeaa … kelluu). Urkupisteen musta tasainen pinta ja peilikuva puoli askelta jäljessä. Kamera sisään, renkaat ja roiskeet. Kasvot ja ilmeet. Kulkusuunta oikealle.

5. **RAKENTAJAN TYÖLISTA**
1. Poista kortti kädestä (`bKortti`, 301,0). Tilalle `korttiTaskuun` vaihe noin 0,58 ilman korttia, ankkuri `accelerando_005` → `aksentti_B_106`. Poista märkä korttikuva. Kevyt, kohtaustiedosto.
2. Varvaskoe pehmeäksi (`askelS`-hold, jT/jE-sekoitukset). Mittarin kärjet fE.A/fT.A ovat 271,1, 275,6, 280,5, 282,9 ja 285,3 s. Anker: `fermaatti_019–022`. Keskiraskas, kohtaustiedosto.
3. Putoamisen ranne: kE.W 297,97 s on mittarin pahin nykäys (4,22). Pehmennä käsi-IK:n siirtymä. Ankkuri `subito_f_016`. Keskiraskas, kohtaustiedosto, mahdollisesti rigin ranneKulma.
4. Oppimiskaari: raskas paino kahdessa ensimmäisessä lankussa, kevyt `tasanne_013`:sta alkaen. Kevyt, kohtaustiedosto.
5. Tumma ellipsi 297,4–299,5 (kriitikko): pienempi, taivasta peilaava `vesiAllas`. Ankkuri `matala_askel_016`. Kevyt.
6. Hiukset kameran yläreunassa 279–297: lisää tilaa pään yläpuolelle (ZOOM.matala/pM). Ankkuri `fermaatti_021–022`. Kevyt.
7. Maiseman (a) ja (b). Kevyt.
Uutta rigin toimintoa ei tarvita.

6. **EPÄVARMAA.** Koodin vetoaikoja (iskut 298,42 / 299,10 / 299,76) ei ole verrattu `aksentti_B_103–105`:n aikoihin (298,2 / 298,9 / 299,4). Ero on 0,2–0,4 s, joten tarkistus kuuluu rakentajalle. En nähnyt, onko K09:n otsalamppu päässä. Hengityshöyryä ei ole varmistettu, joten en ehdota sitä. Videosta katsoin vain 1,5 kuvaa/s, joten kyynärpäiden tai polvien nykäyksiä en erottanut silmällä, vaan luotan mittariin. `fermaatti_019` ja `subito_f_012` alkavat samassa kohdassa (4:30,7), ja olen tulkinnut sen niin, että halkeama tulee ensin ja pysähdys heti perään. Työkuvat: `F:\code\Sibelius-Kullervo\runs\kortti\v4\s10\sheet0–4.jpg`.

### 7.11 K11

**1. YDIN.** Haluaa kyydin pois räntäsateesta · istuu, kuivaa märän kortin, nostaa kätensä · auto ajaa ohi · toivo → tyyni pettymys (leuka tiukalle). Puoli: "mitä hänelle tehdään" ja c-mollin "näkijä" (§7 teema 6). Tarina: maailma ei auta (`aksentti_A_033`), mutta hän jatkaa silti kotiin päin.

**2. LYÖNNIT**
1. `dim_aalto_025` 5:02,2 / `matala_askel_017` | SAAPUVA: tulee tielle poispäin kamerasta kotiin päin, lähikäsi povitaskun päällä (sama käsi kuin K10:n lopussa), askel per isku. Ilme väsynyt. Räntä tiheää, tumma hahmo erottuu siitä heikosti (§8: teema nousee esiin). Kortti taskussa.
2. `subito_p_008/009` 5:03,0 + `korkea_askel_035` 5:03,3 | tuuli tyyntyy; hän huokaisee (hengityshöyry), käsi irtoaa taskulta, katse nousee katokseen ja lamppuun.
3. `cresc_aalto_029` 5:04,2 + rytminvaihto 5:04,4 (`soitinryhmat_kullervo1.json`) | räntä tulee kolmen puuskan ryhminä (§8 trioliaaltoilu), hän kävelee katokseen. Ryhmät myös `triolit` 5:08,0.
4. `ritardando_005` 5:08,0 | paino taakse, istuu. Tien päähän ilmestyvät kaukaiset valot, katse nousee (c-molli: hän näkee vain valot).
5. `aksentti_B_108` 5:09,5 | ottaa kortin povitaskusta näkyvästi (korttiTaskuun, vaihe 1→0; korjaa 309,4), kuivaa hihaan, kolme vetoa per triolisykäys. Kortti rinnalla = turva.
6. `matala_askel_018` 5:11,6 → `matala_sisaan_011` 5:12,0 | leuka kiristyy, katse valoihin, nousee; kortti nyrkkiin alas (hätä). Toinen käsi nousee: kyynärpää koukussa, kämmen auki tielle, olan korkeudelle (ei viistoa suoraa käsivartta).
7. `aksentti_A_033` 5:13,8 | käsi huipussa täsmälleen iskulla; valot pyyhkivät, räntä pyörteilee, huivi ja tukka lähtevät auton mukaan. Katse seuraa bussia pään käännöllä, vartalo pysyy kotiin päin (ei käännöstä).
8. `aksentti_B_110` 5:15,0 → `dim_aalto_026` 5:17,0 | käsi laskee 1,6 s, sormet viimeisinä. Kortti povitaskuun näkyvästi 1,9 s (korjaa katoamisen 316,8): päätös.
9. `dim_aalto_026` → `aksentti_B_111` 5:20,5 → `matala_pois_011` 5:25,9 | LÄHTEVÄ: vetää reppuhihnaa, katse alas ja kävelee kotiin päin. Askel per kaksi iskua, kamera laajaksi. Auton valot jäävät taakse, viimeinen askel leuka alas (K12 nostaa katseen).

**3. MAISEMA.** (a) Bussin ajovalot heijastuvat märkään tiehen pystypylväänä (C, A), vain `aksentti_A_033`:n aikana. (b) Reunavalo hahmolle lampun puolelle (kriitikko).

**4. SÄILYY.** Katos, lamppu, penkki, suo, bussi, ilmeet ja kasvojen animaatio, istuminen, kuivaus, `aksentti_A_033`:n ajoitus, ei kortin lähikuvaa, ei kaukaista lämmintä pistettä (6.0.4).

**5. RAKENTAJAN TYÖLISTA**
1. Kulkusuunta oikealle: poista käännös (`tT0/tT1`, `kaan`), jolloin ristihäivytyshaamu 316,7 poistuu; kamera seuraa oikealle. `dim_aalto_026`. Keskiraskas, kohtaus.
2. Kortti: otto `aksentti_B_108`, pano `aksentti_B_110`→`dim_aalto_026` TOIMINNOT.korttiTaskuun; poista `kortti`-kytkin. Keskiraskas, kohtaus.
3. Käsi taskulla sisääntulossa (`dim_aalto_025`), pään käännös bussin perään (`aksentti_A_033`, `kaanto`-avain). Kevyt, kohtaus (rigi todennettava).
4. Käden nosto uusiksi: kyynärpää, olan korkeus, ennakko 0,3 s. `aksentti_A_033`. Kevyt, kohtaus.
5. Räntä: tyyntyminen `subito_p_008`, trioliryhmät (`evL('triolit')`, rytminvaihdot kuten k12). Keskiraskas, kohtaus.
6. Hahmon kontrasti ränsässä alussa, sitten erottuu `ritardando_005`:ssa. Kevyt, kohtaus.
7. Maisema (a) ja (b). `aksentti_A_033`. Kevyt, kohtaus.
Uutta rigin toimintoa ei tarvita.

**6. EPÄVARMAA.** Pään käännös vartalosta erillään (`kaanto` kääntää myös vartaloa 0,4-kertaisena; näkyvyys pitää katsoa). Triolirytmin ajat ovat vain datassa, ei cue-kortilla. Kävely lampun keilan ja kyltin ohi (kyltti D 1,1, hän DKAT 1,085) toimii vain piirtojärjestyksen varassa. Videosta en nähnyt hänen ilmeitään tarkasti puoli- ja laajakuvassa.

### 7.12 K12

1. YDIN: Hän haluaa päästä joutsenten mukaan. Hän juoksee pitkospuita kädet siipinä, mutta pitkospuut loppuvat ja linnut menevät. Tunne kulkee kaipuusta levottomuuteen ja sitten hiljaiseen kaipaukseen. Näkyvä puoli on luonnonlapsi (§7 teemat 1–2). Tämä on viimeinen passiivinen kohtaus (K08–K12), ja sen viimeinen ele on edellistä hellempi: kädet laskevat hitaasti. Se valmistaa K13:n hiutaleotetta (6.1 kohta 2).

2. LYÖNNIT (kortti on koko ajan povitaskussa, sitä ei näytetä)
1) matala_sisaan_012 5:28,9 / aksentti_B_112 5:29,4. SAAPUVA: hän kävelee K11:stä kotiin päin, pää alhaalla, lähikäsi povitaskun päällä. B_112: katse nousee lammelle ja askel pitenee. Kamera on matalalla perässä.
2) aksentti_B_113 5:34,3 / aksentti_B_115 5:43,4. NÄKEE valkoiset joutsenet, ilme avautuu 0,6 s ennen tekoa. Käsi irtoaa taskulta ja vetää huivin pois suun edestä, sormet huivissa. B_115: katse ylös.
3) cresc_aalto_032 5:42,6 / aksentti_B_116 5:46,1. Kädet nousevat ranteet edellä, kämmenet alas (ennakointi). Pyyhkäisy D3→H5 on siiven ankkuri (§8, käyttämätön). B_116: painava askel lankulle, polvi joustaa.
4) accelerando_006 5:48,0 / aksentti_B_117 5:53,4. Hän lähtee juoksuun ja nyrkit aukeavat sormi sormelta. Jalka osuu joka lankkuun. Parvi 1 nousee ja kädet lyövät siiven vaiheessa.
5) korkea_askel_036 5:55,3 / fermaatti_024 5:57,7 / korkea_askel_037 5:58,1. Puolikuva. Sisäänhengitys nostaa rinnan (036). Fermaatissa jalka on ilmassa ja katse seuraa parvea. Uloshengitys (037): höyry nousee ylös parven mukana (hengityskanava, §8, käyttämätön).
6) subito_p_010 6:05,4 / korkea_askel_039 6:05,3 / cresc_aalto_034 6:06,8. Tyyntyy: kädet putoavat puoliväliin, uloshengitys käynnissä. Cresc: kädet nousevat uudelleen ja juoksu levenee kohti tasanne_ff_002:ta 6:12,8.
7) aksentti_A_034 6:14,9 / fermaatti_025 6:15,4 / dim_kaari_001 6:16,2. Ensimmäinen viidestä nousee ja roiskuu (huippu). Hän pysähtyy kesken askeleen, kantapää ilmassa, ja kuuntelee. Juoksu hidastuu käynniksi dim_kaaren mukana. Nyt hän juoksee A_038:aan asti, vaikka musiikki on laskussa.
8) aksentti_A_035…_038 6:17,4–6:25,7 / korkea_askel_041 6:28,0. LÄHTEVÄ ele. A_035–038 ovat joutsenten etääntymistä (§8, käyttämätön), eivät nousua. A_035: lähikäsi laskee. A_036: kaukokäsi laskee. A_037: varpaat lankun reunaan. A_038: viimeinen nousee, hän jää ja hartiat painuvat (teema 1a). 041: sisäänhengitys, kämmen avautuu vaakaan rinnan korkeudelle (ei viistoon ylös, sääntö 19) ja laskee hitaasti. K13 alkaa aksentti_A_039:ssä (rajacue).

3. MAISEMA
- Kortti 21: valkoinen vain joutsenille. Taivaan ja veden vaaleimmat kaistat alas, auringon hehku kapeaksi horisonttikaistaksi.
- Vastarannalle kaksi sinistä, päällekkäistä vaaraa metsänrajan taakse (ilmaperspektiivi).

4. SÄILYY: pitkospuut, aurinko oikealla, urkupiste (pinta ja horisontti liikkumatta), joutsenten piirto, peilikuvat ja roiskeet, lautasten rengasaallot, ilmeet ja kasvojen animaatio, siipimäinen käsien lyönti, kamera ilman pyörimistä.

5. RAKENTAJAN TYÖLISTA
1. Loppu (lyönnit 7–8): kulku dim_kaari_001:n ja fermaattien mukaan, kädet portaittain alas A_035–038:ssa. Keskiraskas, kohtaustiedosto (`kulku` ja `vE`/`vT`), ei uutta toimintoa.
2. Hengityshöyry suun kohdalle (`k.suuKuva`): ulos 037/039/041, sisään ei höyryä. Keskiraskas, kohtaustiedosto.
3. Polvikorjaus lähikuvassa (nykäysmittari: 354,97 s, 3,3 s, 1,03 ja 362,23 s, 6,9 s, 1,23 kE.W), ja kameran työntö 355–357,5 hitaammaksi alkaen accelerando_006:sta. Keskiraskas, rigin polvi-IK (yleinen korjaus) ja kohtaus.
4. Lyönnit 2 ja 3: käsi taskulta huiviin ja kädet ranteet edellä. Keskiraskas. Tarvitaan uusi TOIMINNOT-ele (käsi povitaskulla / huiviin), jos asennon vE/vT-arvot eivät riitä.
5. Joutsen ei suun kohdalle (361,4–362,6, B_122/cresc_aalto_033) ja haamukäsivarret 362,2: lintu `lintu()`-radalla pään ohi, käsien lyöntitaajuus ≤ 3 Hz. Kevyt, kohtaustiedosto.
6. Maiseman kaksi muutosta (kohta 3). Kevyt, kohtaustiedosto, ankkurina vain tasanne_ff_002 (laaja kuva).

6. EPÄVARMAA
- Katsoin videon 1 ruutu/s, joten käsien ja jalkojen sulavuutta en voinut arvioida.
- Rigin hengityshöyryn tukea en tarkistanut.
- Joutsenten lentosuunta on ratkaisematta (6.0 kohta 2); nyt ne lentävät oikealle kameraa kohti. Sanoin siksi "kotiin päin" ja "poispäin".
- fermaatti_025:n ja _026:n kesto 1,18 s on kortin arvio.
- aksentti_A_039 ei ole K12:n oman kortin cue vaan rajacue.
- Työkuvat: F:/code/Sibelius-Kullervo/runs/kortti/v4/s12/arkki_1..4.png (kontaktiarkit 1 ruutu/s).

### 7.13 K13

1. **YDIN.** Hän ei halua mitään: ottaa vastaan sen, mitä tulee (hiutale), ja pitää sen rikkomatta. Sitten valo kylmenee, hän tajuaa joulukuun ja lähtee. Tunne: väsynyt helpotus → rauha → hymy → havahtuminen. Näkyvä puoli on "mitä hän olisi voinut olla" (§7 rivi 7, teema 1 duurissa). Tässä hän oppii ensi kerran pitämään rikkomatta (6.1), ja K14 sulkee kämmenen nyrkkiin.

2. **LYÖNNIT** (suunnat: "kotiin päin")
1. aksentti_A_039 + fermaatti_027 (6:28,0) SAAPUVA: K12:n levällään olleet kädet vajoavat sivuille. Hän NÄKEE valon, kasvot nousevat ja silmät painuvat puoliksi kiinni. Hän pysähtyy pehmein jaloin ja vetää syvään henkeä, hartiat laskevat. Reunavalo kasvaa tukassa. Puolikuva.
2. korkea_askel_042 (6:29,3): katse seuraa joutsenen sulkaa veteen. Paino siirtyy, uloshengityshöyry nousee.
3. korkea_pois_011 (6:33,6): sormet aukeavat 0,5 s ennen. Lähikäsi nousee reideltä kämmen ylöspäin, ja hiutale lipuu ohi. Hän ei tavoittele, käsi jää odottamaan.
4. tasanne_020 (6:36,5): kämmen on vakaana rinnan korkeudella, katse kämmenessä. Kamera tulee lähemmäs (ei kortin lähikuvaa).
5. fermaatti_028 (6:38,2): hiutale laskeutuu ehjänä, hymyn häive (0,2). Kaukokäsi tulee kupiksi 0,2 s myöhemmin. aksentti_B_129/130 (6:38,9 / 6:40,3): katse veteen 0,5 s ja takaisin. tempo_epavarma_008 (6:40,0–6:47,0): kämmen tasapainottelee, paino vaihtaa jalalta toiselle (korjaa seisomisen 399,7–403,6).
6. cresc_kaari_007 (6:42,5) → aksentti_B_131 (6:44,9): kämmen nousee hitaasti kasvoille. Sisäänhengitys alkaa 0,7 s ennen B_131:tä, ja hän puhaltaa hiutaleen kevyesti vedelle (päästää irti, ei riko).
7. aksentti_A_040 + subito_f_019 + korkea_sisaan_012 (6:45,7–6:46,1): joutsenen varjo ylittää kasvot ja katse nousee. Hymy aukeaa subito_f_019:ssä (teema 1) ja hän suoristuu kokonaiseksi.
8. aksentti_B_132 (6:47,0) → tasanne_021 (6:48,2): askel vesirajaan ja polvistuminen (yli 1 s), sormenpäät veteen ja rengas. Jääneulaset kasvavat rannasta sormen vierestä tasanne_021 + 1,3 s (rytmin vaihto 6:49,5, ei cue-id) ja hän katsoo ihmeissään. aksentti_B_133 (6:51,5): käsi nousee hitaasti pois, hymy hiipuu.
9. matala_askel_021 (6:54,8) LÄHTEVÄ: hän nousee B_133:sta alkaen (0,9 s) ja ottaa kortin taskusta (1 s) ja vilkaisee sitä enintään 1,5 s. Kaukorannan jää risahtaa, pää nykäisee sinne ja kortti menee povitaskuun. Tyhjä lähikäsi laskeutuu ja avautuu (K14 vilkaisee sitä).

3. **MAISEMA.** (a) Periaate G: lumi sinistä ja roosaa varjopuolella, valkoista vain valon osumakohdassa. (b) Kortti 11: reunajää ja avovesi rinnakkain, kaislat jään läpi. Jää kasvaa vain tasanne_021:stä alkaen.

4. **SÄILYY.** Ilmeet ja kasvojen animaatio, lampi ja heijastukset, pizz-renkaat, joutsenen varjo, hengityshöyry, varjo seuraa maata, kamera leveästä puolikuvaan, ehjänä laskeutuva hiutale.

5. **RAKENTAJAN TYÖLISTA**
1. Poista lätäkkö, halkeama ja säpsähdys (P47 tekemättä). Polvistuminen vesirajaan, jääneulaset, rengas. Ankkurit: B_132, tasanne_021, B_133. Keskiraskas, riittää kohtaustiedosto.
2. Kortti `TOIMINNOT.korttiTaskuun`: ulos B_133 + 0,9 s, taskuun matala_askel_021. Poista `b1`-sidonta. Kevyt, rigi valmis.
3. Hymy: häive f28:sta, kukinta subito_f_019:ssä, leuka korkea_sisaan_012:ssa. Kevyt.
4. Seisomisjakso: tempo_epavarma_008 tasapainottelu, painonsiirto ja kaukokäsi aiemmin. Kevyt.
5. Käden nousu korkea_pois_011:ssä (nyt ojennus jo ennen tasanne_020:tä), katse sulkaan korkea_askel_042:ssa. Kevyt.
6. Pilvi ja jää alkavat accelerando_007:stä. Kevyt.
7. Maisema (a) ja (b). Keskiraskas.

6. **EPÄVARMAA.** Rytmin vaihdon aika (6:49,5) on kuunteluoppaasta eikä cue-kortilla. Kaukokäsi näkyy videossa harmaana käsineenä (~409,7), mahdollinen bugi. En nähnyt peilauksen vaikutusta. Kiire loppuun tulee vain pään ja kortin nopeudesta.

### 7.14 K14

1. **YDIN.** Haluaa oikaista jään yli kotiin. Tekee: koettaa laituria ennen kuin luottaa siihen. Este: jää (särö). Tunne: varmuus → uhkarohkeus. Näkyy puoli "sama sankari, kovettunut" (teema 8). K13:n hiutale unohtuu nyrkkiin, ja K15:n kovuus seuraa tästä (6.1 korjaus 3). Kortti on povitaskussa koko kohtauksen eikä näy.

2. **LYÖNNIT**
1) `subito_f_020` + `aksentti_A_041` (415,1/415,4) SAAPUVA: kävelee jo laiturilla kotiin päin, katsoo tyhjää kämmentään ja sulkee sen nyrkkiin iskulla (6.0). Lumi putoaa katajasta etualalla, ja se on kuvan oma tapahtuma ilman hänen reaktiotaan.
2) `dim_aalto_032` (415,6): nyrkki jää puoliksi kiinni. Katse nousee horisonttiin kotiin päin (halu). Askel per isku.
3) `aksentti_B_134` + `ritardando_006` (417,7/418,0): pysähtyy kannen päähän ja painaa painon taakse 0,4 s. Katsoo alas jäälle ja miettii (kulmat sisään). Istuutuu reunalle vaiheittain 1,4 s: kädet kannen reunaan, jalat alas. Askeleet ovat jo hidastuneet ritardandoon.
4) `aksentti_B_135` (420,4) koe 1: etujalka ojentuu ja kantapää koskettaa jäätä kevyesti. Hän vetää jalan takaisin ja katsoo sitä.
5) `aksentti_B_136` → `cresc_aalto_037` (422,0–423,0): koe 2 lyö kovemmin (lumipöly). Koe 3: paino siirtyy vähitellen jalalle, toinen käsi pysyy kannessa, hiushalkeama kantapään vieressä.
6) `aksentti_A_042` (423,9): särö lähtee kantapäästä selälle. Hän jähmettyy 0,4 s (ihmetys) ja virnistää 0,3 s myöhemmin. Jää kestää.
7) `aksentti_B_138` (425,5): irrottaa käden, liukuu reunan yli jäälle ja suoristuu hartiat rullaten. `cresc_aalto_038` + `matala_askel_022` / `matala_sisaan_013` (427,0–427,3) on "väärä alku". Hän lähtee selälle painavin, iskuille osuvin askelin. Maininki ohittaa ja hän huojahtaa (ennakko 0,3 s).
8) `subito_p_011` / `korkea_askel_044` (431,3) tyven: katsoo olan yli laituriin, kääntyminen vaiheittain. `korkea_askel_045` (433,3): pää kääntyy takaisin profiiliin kotiin päin.
9) `matala_askel_024` / `aksentti_B_145` (434,9/435,0) → `t11` LÄHTEVÄ: nyrkit puristuvat uudelleen ja leuka painuu sisään. `tasanne_022`:n tuuli on hahmossa. Etujalka on ilmassa kesken askeleen `t11`:ssä, särö jatkuu etualalla ja hiutaleet tihenevät viimeisen sekunnin (6.3, 14→15).

Korjaa kriitikkolöydöt: koetus ei erottunut, kansi oli liian matala (~15 %), kortin taskuun pano puuttui ja jalka ojentui seisten ilmaan. Käyttämättömistä musiikin asioista (§8) otetaan käyttöön kaksi: ritardando 97→88 hidastaa askeleet ja vie hänet istumaan. Rytminvaihto 7:07,1 ("väärä alku") tuo raskaat askeleet ja huojahduksen.

3. **MAISEMA.** (1) Periaate G: lumi ja jää siniseen ja roosaan, valkoinen vain valon osumakohdissa. (2) Periaate C: saarten ja auringon pehmeä peilikuva kirkkaaseen jäähän. Kumpikin on staattinen.

4. **SÄILYY.** Ilmeet ja kasvot. Sommitelma (K01:n järvi, saaret, aurinko, katajat ja kallio). Yksi varjo ja valo. Halkeamien ulkoasu ja ajoitus. Lumen pöllähdys. Hengityshöyry. Kamera. Hahmon perusaskel. Peilaus tehdään aikajanalla.

5. **RAKENTAJAN TYÖLISTA**
1. Istuutuminen reunalle ja kokeet 1–3 (jalka roikkuu, käsi kannessa). Ankkurit `aksentti_B_134`, `ritardando_006`, `aksentti_B_135`, `aksentti_B_136`, `cresc_aalto_037`. Raskas. Tarvitsee uuden TOIMINNOT-toiminnon (`reunalla`); varalla kyykky.
2. Kansi `DECK` 20 → noin 80 px (kolmannes hahmosta), ja varjo seuraa. Ankkuri `aksentti_B_138` (liuku jäälle). Keskiraskas. Riittää kohtaustiedosto.
3. Alku: kortti jo taskussa (poista `korttiTaskuun` ja `korttiKuva`). Kämmen → nyrkki (`kE`/`kT` 4→1). Ankkurit `subito_f_020`, `aksentti_A_041`. Kevyt. Riittää kohtaustiedosto.
4. Nykäys 423,3 (mittari: `fT.A` 2.64, pahin K14:ssä). Jalan kohteen vaihto `tSh`:ssa tehdään jatkuvaksi, ja polvet (`KT` 425,8 ja 415,8). Ankkurit `cresc_aalto_037` / `aksentti_A_042`. Keskiraskas. Mahdollisesti rigin polvikorjaus.
5. Väärä alku: raskaat askeleet, huojahdus ja askelpituus ritardandon mukaan (`ritardando_006`, `cresc_aalto_038`, `matala_sisaan_013`). Kevyt. Riittää kohtaustiedosto.
6. Olan yli vilkaisu ja profiilikäännös vaiheittain. Ankkurit `subito_p_011`, `korkea_askel_045`. Kevyt. Riittää kohtaustiedosto.
7. Lopun nyrkit ja `t11`-kuva: etujalka ilmassa, särö näkyy etualalla, hiutaleet tihenevät. Ankkurit `aksentti_B_145`, `t11`. Kevyt. Riittää kohtaustiedosto.

6. **EPÄVARMAA**
- Kortin paikka: 6.0.6 (K13:n lopussa taskuun) ja 6.3 (K14 "povitaskuun ennen jäälle astumista") ovat ristiriidassa. Valitsin 6.0:n. Jos K13 ei tuo korttia taskuun, kortin pano täytyy jäädä K14:n alkuun.
- Reunalle istuutumista en voinut todentaa rigistä. `ASENNOT.laulaa` (K05) on istuma-asento, mutta reunalla jalat alas on todentamatta.
- Kaukaista ikkunaa en lisännyt. 6.0.4 ei listaa K14:ää, vaikka K15:n ensimmäisessä kuvassa se jo on. Tuottajan päätettävä.
- Kämmenen luettavuus zoomilla 1,9 on arvio. Aluksi voisi tiukentaa zoomin ~2,1:een.
- Cue-kortin "kuvan vastine" -sarake on vanhentunut (esim. "kortti reunuksineen"), joten käytin vain id:itä ja aikoja.
- Videosta (`runs/kortti/v4/s14/ark0–3.png`) näin: hän kävelee jatkuvasti vasemmalle, jalka ojentuu seisten kannen yli, hiushalkeamat ovat selvät ja kortti näkyy vain alun vilkaisussa. Jalan kosketusta jäähän en erottanut 2,5 ruutua/s kontaktiarkeista.

### 7.15 K15

1. YDIN: Hän haluaa pysyä pystyssä ja päästä kotiin päin. Hän puskee pyryä vastaan nyrkit kiinni, ja jää murtuu hänen alleen. Tunne: kovuus → kovuus, joka on maksanut (hän nousee, mutta katse jää valoon). Näkyvä puoli on uhmakas ja kovettunut sankari (teema 8). Kohtaus näyttää, ettei kovuus kanna, ja K16 opettaa varovaisen otteen.

2. LYÖNNIT (suunnat: kotiin päin = kulkusuunta; kortti on koko ajan povitaskussa, ei näy)
1. `t11` (437,8) SAAPUVA: askel K14:n särön yli, särö etualalla. Nyrkit kiinni, pää alas (1a). Hän ei vilkaise taakse. Kortti: povitasku.
2. `accelerando_008` (441,0): pyry kiihtyy, leuka painuu huiviin, hartiat nousevat, nyrkit puristuvat. Askel nopeutuu iskujen mukana.
3. `paateema_alkuaihe_4`.loppu (442,97) → `paateema_hyppy_4`.alku (443,2): hän NÄKEE vastarannan ikkunan. Ilme kääntyy 0,6 s ennen (ennakoi), pää nousee, askel pitenee. Kädet pysyvät nyrkissä.
4. `korkea_askel_047` (447,0): AJATTELEE. Katse laskee (1c). Lähikäsi nousee povitaskulle litteänä kämmenenä (kortti tallessa) ja jää sinne.
5. `aksentti_A_043` (448,2) + `cresc_aalto_040`: pyry lyö. Käsi pysyy taskulla, toinen nyrkki rinnan edessä, hän nojaa eikä väisty. Huivi ja tukka repeävät.
6. `tasanne_023` (448,8–457,3): puskeminen. Rytminvaihdoissa 454,18 ja 461,46 (`soitinryhmat.rytmin_vaihdot`, ei id:tä) askel raskastuu, kun kaksijako alkaa, ja kevenee, kun se päättyy. `aksentti_B_150` (455,5): käsi laskee taskulta kyynärpää koukussa rintaa vasten.
7. `tasanne_ff_003` (466,8) + `aksentti_A_044` (467,5) + `korkea_isku_ehdokas_029`: kovin asento ja kovin pyry. Halkeamassa jalka jää ilmaan 0,25 s (fermaatti kesken askelta), sitten polvi ja kämmen jäähän. Reaktio: ihmetys → suru.
8. `dim_kaari_002` (468,9) → `aksentti_A_045` (472,1) LÄHTEVÄ: polvillaan katse nousee valoon. A_045 sulkee valon, ja hän nousee yhdellä jatkuvalla nousulla (käsi jäällä → polvi → jalka, 1,5 s), nyrkit sulkeutuvat. Ensimmäinen askel `korkea_isku_ehdokas_030` (472,2), sitten kävely pyryyn `kertaus_b`:hen (484,0) asti. Tämä korjaa kriitikon löydön 470,5–473,5 (polvi–seisoo–polvi–seisoo).

Musiikista kuvaan uutta (§8): (a) kovin hetki on ff-tasanne 466,8, ei alku. (b) Ostinaton vaihdot ohjaavat askelta.

3. MAISEMA
- Vastarannan mökin piipusta savu, joka kallistuu samaan tuuleen (`tuuli.paikka`). Ikkunasta pieni kultainen valolaikku lumelle. Tämä vahvistaa lämpimän pisteen (6.0.4, periaate E).
- Hangen ja jään varjopuoli violettiin ja siniseen, valopuoli vaalean roosaan (periaate G).

4. SÄILYY
Ilmeet ja kasvojen animaatio, miljöö, jäljet hangessa, lumikenttä ja puuskat, halkeaman kaksi haaraa, kamerareitti K02:n mallilla, tasanne-nojaus.

5. RAKENTAJAN TYÖLISTA
1. Nousu: poista `yritys`/`gust`-loop (`polviK`), yksi jatkuva nousu A_045:ssä. Kevyt, kohtaustiedosto.
2. Vastatuuliasento (kädet lähelle vartaloa, kyynärpäät koukussa, heilahdus vaimenee myrskyn mukana) `tasanne_023`:sta `tasanne_ff_003`:een. Keskiraskas. Kohtaus riittää, jos asentoavaimet sen sallivat. Muuten uusi `TOIMINNOT.vastatuuleen`.
3. Käsi povitaskulle 447,0 → 455,5 (ikE-kohde, litteä kämmen). Keskiraskas. Kohtaus riittää, jos IK yltää. Muuten kevyt `TOIMINNOT.kasiTaskulle`.
4. Askelen raskastuminen rytminvaihdoissa (jälki ja lumipuuska ~+40 %, hartioiden veto). Kevyt, kohtaus.
5. Alku: pyörä pois (6.0 kohta 7), särö etualalle t11:ssä. Kevyt, kohtaus.
6. Kamera: vetäytymisen palautus alkaa `dim_kaari_002`+1,2 s, jolloin katse valoon näkyy puolikuvassa. Kevyt, kohtaus.
7. Savu, valolaikku ja G-sävyt (kohdan 3 maisemaparannukset). Kevyt–keskiraskas, kohtaus.

6. EPÄVARMAA
- Rytminvaihtojen voima on 0,56–0,57 ja soitinlaji arvaus, joten kuvan vaste on pieni.
- A_044 ja A_045 ovat heikkoja (+3,5 / +4,4 dB). Halkeama on siksi pieni, ja ehdokas_029 on vain ehdokas.
- En tiedä, yltääkö rigin IK litteään käteen taskulla vai käsivarsiheilahduksen vaimennukseen.
- Katsoin vedoksen 4 ruudut 438–486 s. Polvet nykivät 460,7 (0,87) ja 473,6 (0,90) mittarin mukaan. Syy on todennäköisesti rigin polvi-IK, ei kohtaus.
- Peilaus (kotiin päin = oikealle) on tehtävä aikajanalla, jolloin mökki ja vastaranta siirtyvät samalla.

Työkuvat (kontaktiarkit): F:\code\Sibelius-Kullervo\runs\kortti\v4\s15\sheet0.png … sheet5.png

### 7.16 K16

Kortti on povitaskussa koko kohtauksen (3.2a). Videosta katsottu 1,5 ruutua/s (`runs/kortti/v4/s16/ark_01–05.jpg`).

**1. YDIN.** Hän haluaa lämmön, kantaa halot ehjinä ja sytyttää tulen kolmannella tikulla; kylmä luukku ja kaksi sammuvaa tikkua estävät. Tunne kulkee yksinäisyydestä lämpöön. Kullervon puoli on oma hiljainen laulu (teema 3) ja K06:n voima nyt hallittuna. Tarinaa vie eteenpäin se, että hän pitää kiinni rikkomatta ja jatkaa suoraan ulos K17:ään.

**2. LYÖNNIT** (cue | näkee/ajattelee | tekee | reagoi | kortti):
1. `kertaus_b` 484,0 SAAPUVA | väsynyt, päättyy päättäväiseksi | kumartuu pinolle, nostaa halot syliin molemmin käsin (ei jo sylissä) | askeleet iskuilla `aksentti_B_157/158` (486,1; 487,9), kotiin päin | ulko, laaja.
2. `korkea_askel_050` 488,8 → `cresc_aalto_042` 489,2 | katsoo ylös kylmään, savuttomaan piippuun | työntää oven olkapäällä | astuu pimeään.
3. `aksentti_B_160` 492,1 · `korkea_askel_051` 493,4 | katsoo kylmää kiuasta | polvistuu, laskee halot lattialle yksi kerrallaan (ei ilmesty, kriitikon 492,2) | työnäkymä.
4. `matala_sisaan_014` 495,4 → `aksentti_B_161` 497,4 | epäröi | puhaltaa käsiinsä, ottaa jäisestä kahvasta, avaa luukun, halot ristiin pesään | höyry.
5. `fermaatti_029/030/031` 498,2 · 501,1 · 503,2 | turhautuu, kädet silti pehmeät | raapaisee, tikku pysyy kädessä fermaatin ajan; kaksi ensimmäistä sammuu; kolmas sytyttää tuohen, hän puhaltaa | lähikuva `tasanne_025` 501,0.
6. `ritardando_007` 506,0 | ihmetys | hätkähtää taaksepäin, kämmenet auki | valo kasvoille.
7. `cresc_aalto_045` 508,0 → `tasanne_026` 509,0 | laulaa e-mollissa; fraasin lopussa katse laskee tuleen | kämmenten hankaus | hankaus hidastuu `ritardando_007`:n mukana ja kämmenet jäävät ojoon `tasanne_027`:ssä 522,8.
8. `aksentti_B_165` 515,4 · `korkea_askel_052` 515,8 | tarkkailee | poimii lattialta halon, laskee pesään ehjänä | kipinät vain aukosta.
9. `tasanne_028` 530,5 → `accelerando_009` 535,7 → `tasanne_ff_004` 536,5 LÄHTEVÄ | lämmin katse ovelle | nousee käsi polvella, sulkee luukun raolle, kävelee ovelle (`aksentti_B_174/175`: 531,7; 532,8), kääntyy vaiheittain, astuu ulos | ovesta valo hangelle, ei pyyhkäisyä.

Musiikissa oleva, jota kuva ei vielä käytä, on kolme asiaa:
- `ritardando_007` hidastaa hankausta (lyönti 7).
- `accelerando_009` nopeuttaa lähdön (lyönti 9).
- Hehku kasvaa jatkuvasti ja leikkaus K17:ään tapahtuu samalla tasolla (§8).

**3. MAISEMA.**
- G ja F: hanki sinisenä ja roosana horisontin puolella, ja tykkykuusten väliin yksi kelo ja yksi paljas koivu.
- Reunavalo ja lämmin lattialaikku pesän edestä (staattinen, tulen koon mukana).

**4. SÄILYY.** Kasvot ja ilmeet, K05:n sauna, kiuas ja luukku, tikkujen ja tuohen sekvenssi, lähikuva 505–509, ikkunan valo ja savu, kamera sisään ja ulos.

**5. RAKENTAJAN TYÖLISTA** (vaikuttavuusjärjestyksessä):
1. Poista oranssi pyyhkäisy 531,5–533 ja tee lähtö (lyönti 9) · `tasanne_028` → `tasanne_ff_004` · raskas · kohtaustiedosto riittää (hahmoI→hahmoU, `kaanto`); uusi TOIMINTO "nousee polvelta" olisi apu.
2. Halon nosto pinosta (lyönti 1) · `kertaus_b` · keskiraskas · kohtaustiedosto (`kumartuu`, `halko()`).
3. Halot laskeutuvat yksi kerrallaan · `aksentti_B_160`, `korkea_askel_051` · kevyt · kohtaustiedosto.
4. Uusi halko pesään ja kipinät · `aksentti_B_165` · keskiraskas · kohtaustiedosto (`V.halko`).
5. Hankaus hidastuu `ritardando_007`:llä · kevyt · kohtaustiedosto.
6. Käsiin puhallus ennen luukkua · `matala_sisaan_014` · kevyt · kohtaustiedosto (`cupE`).
7. Maisema (kohta 3) · kevyt · kohtaustiedosto.

**6. EPÄVARMAA.**
- Videossa ei ole ääntä, joten laulun suun aukeamista en voinut todentaa.
- Oven suunta ulkokuvassa ja hänen kulkusuuntansa ulos jäi epäselväksi: ovi on päädyssä, ja "kotiin päin" ulos vaatii tuottajan päätöksen.
- Tikkujen sammuminen oli ruuduissa vaikea nähdä.
- Cuet `sivuteema_7` ja `tremolo_ehdokas_010` ovat ehdokkaita.
- En voinut mitata, kestääkö 20 s:n hankaus (510–530) ilman nykäyksiä; mittarin K16-rivit ovat pieniä (alle 0,5).

### 7.17 K17

1. **YDIN.** Hän haluaa yli viimeisen tunturin ehtiäkseen kotiin · kahlaa, kaatuu, nousee kolmesti · myrsky estää · sitkeys → ylpeä huuto → hiljainen, varovainen ote (kortti kädessä). Näkyy puoli 5 (ylpeys, K07:n pari) ja 1a–1c; tarve "pitää rikkomatta" alkaa näkyä: huudon jälkeen ote on jo varovainen (6.1 korj. 3). Kaupungin valot eivät ole perillä (H-pedaali, §8).

2. **LYÖNNIT** (suunnat "kotiin päin")
1. `tasanne_ff_004` 536,5 | SAAPUVA: oven valosta hangelle; kämmen painaa povitaskun kiinni, toinen käsi huivin ylös nenän eteen, ensimmäinen askel hankeen | kortti povitaskussa, kaukokuva.
2. `tasanne_ff_005` 549,2 / `_006` 567,8 | lippa repeää; katse ylös, vapaa käsi silmille, jatkaa; kädet tarttuvat rinteen pintaan | kaukokuva.
3. `fermaatti_032` 578,6 | jalka ilmassa; käsi iskeytyy rinteeseen tueksi (ei ilmaan) | lähikuva 1.
4. `subito_f_021` 581,2 → `subito_f_022` 584,2 | puuska nojauttaa taakse, sitten polvet ja kämmenet hankeen; ilme suru | kamera polvilleen.
5. `fermaatti_035` 593,2 | raahauksen jälkeen kämmen povitaskulle (kortti ehjä), sitten `fermaatti_036` 594,8 kämmen hankeen.
6. `aihe_F_1` 595,0 → `_2` 601,0 | nousu 1 kämmenet polville, työntää; nousu 2 käsi rinteen pintaan, vetää; `fermaatti_038` 602,0 pysähdys kesken vedon, käsi kiinni rinteessä | lähikuva 2.
7. `t13` 605,7 | ihmetys, katse alas valoihin; `aihe_F_3` 607,5 + pyyhkäisy 607,59 → täysi asento, `fermaatti_040` 609,1 henkäys, huuto ~610,2.
8. LÄHTEVÄ: `fermaatti_041` 612,9 | huuto laskee, käsi ottaa kortin povitaskusta (pieni, puolikuva), kämmen suojaa; `pudotus_004` 614,87 tuuli loppuu, höyry nousee suoraan, `tauko_003` hän katsoo korttia → K18.

   Korjaa löydöt: hahmo läpinäkyvä 596–603, kädet ilmaan 593–600, nyrkki yli 4 s 610,5–614,8, paikallaan 598,6–601,0 ja 604,0–607,7. Uusi: pyyhkäisy 607,59 ja myrskyn jatkuva kasvu.

3. **MAISEMA.** (a) Etualan kaisla/oksa tummaksi kehykseksi kulmaan (D). (b) Kaupungin valot: lämmin piste hohtamatta kasvamatta (kylmä sävy säilyy, A + §8).

4. **SÄILYY.** Ilmeet ja kasvot, kahlauksen iskurakenne, lähikuvat 1–3, kaupungin valot, laen reuna, huudon kuva, tuulen seinä, ei punaista.

5. **TYÖLISTA** (vaikutuksen mukaan)
1. Isot etualan tuiskuvanat (D1, len 380) pois hahmon päältä: hahmo ei läpinäkyvä 596–603. Kevyt, kohtaus.
2. Nousut 593–602: kädet IK:lla polviin ja rinteeseen (`ikE/ikT`, ei `vE/vT` ilmaan); ankkuri `aihe_F_1–2`, `fermaatti_038`. Keskiraskas, kohtaus.
3. Kortti ulos 612,9–614 (`korttiTaskuun` takaperin), nyrkki pois; `fermaatti_041`, `tauko_003`. Keskiraskas, olemassa oleva toiminto.
4. Alku: povitasku + huivi + sivukatse; kontaktivarjo pienelle hahmolle; `tasanne_ff_004`. Kevyt, kohtaus.
5. Pyyhkäisyn lumipilari ylös 607,59–608,3 (`pyyhkaisyt`). Kevyt, kohtaus.
6. Myrskyn tiheys `cresc_kaari_009`:llä K16:sta; tykkykuuset `huoju`-kanavalla (`fermaatti_035–040`). Kevyt.
7. Peilauskytkin aikajanassa (6.0). Kevyt.

6. **EPÄSELVÄÄ.** Videosta en saanut varmaksi onko kortti jo kädessä lopussa. Nykäysmittarin ranteet (kE.W 587–592) vaativat erillisen katsomisen. Pyyhkäisyllä ei ole cue-id:tä, vain `tapahtumat.pyyhkaisyt`. "Porot huojuvat" (kortilla): kuvassa ei poroja, vain kanava `huoju`, jota koodi ei käytä.

### 7.18 K18

1. YDIN: Hän haluaa löytää kortin talon. Hän kulkee katua ikkunaparien valossa ja vertaa korttia taloihin. Este on T3:n sulkeutuva ovi ja sitten T4:n pimeä ikkuna ilman savua. Tunne kulkee toivosta hiljaiseen romahdukseen (voimakkuus 1–2). Näkyvä puoli on orpo (1c, teema 9 "kohtalo, joka odottaa"). Kohtaus vie tarinaa niin, että halu kaatuu ja tarve alkaa: hän ei riko ovea vaan koputtaa kerran ja laskee kämmenen lumeen (6.1).

2. LYÖNNIT (kortti = pieni esine kädessä, ei lähikuvaa):
- `pudotus_004` | `tauko_003` 614,9–616,2: SAAPUVA. K17:n nyrkki avautuu, kortti paljastuu kämmenessä ja peukalo painaa reunaa. Katse alas (E.kortti). Kortti on rinnan korkeudella, ei suun (nyt näyttää puhelimelta). Kävely jatkuu `matala_askel_026`:sta (615,3) kitkalla.
- `aksentti_A_050` 617,6 ja `aksentti_B_210–219` (kooda_aihe_1): W0 ja sen jälkeen kukin pari syttyy. Katse nousee 0,3 s ennen, ensin pieni hymy. Kortti laskee rinnalle. `cresc_aalto_050` nostaa askelnopeutta. Kooda_aihe_2:n alussa (629,6) T3:n ovi avautuu ja hän kiihdyttää.
- `aksentti_A_051` 636,3: hän juoksee kohti sulkeutuvaa ovea. Vapaa käsi kurottaa. Kämmen osuu litteänä oven lehteen noin 0,15 s iskun jälkeen. Räystäslumi putoaa (jo). Kontakti korjaa löydön 639,5–641,7.
- `fermaatti_042` 638,9–643,4: kämmen pysyy puussa, pää painuu (1c). Hän ei koputa vieraaseen oveen. Käsi liukuu alas, katse kääntyy korttiin ja T4:ään. Hän lähtee +0,8–2 s.
- `ritardando_011` 645,4, `subito_p_012` 647,2 ja `fermaatti_043` 651,3–654,4: kolme askelta T4:n eteen. Katse heilahtaa kortti–talo kahdesti, kortin kallistus seuraa kooda_aihe_2:n puolisävelheilahdusta (`melodia`-kanava). Askel taaksepäin näyttää räystään. `subito_p_012`:ssa tuuli tyyntyy ja hän näkee pimeän ikkunan ja savuttoman piipun.
- `aksentti_B_235` | `aksentti_B_236` 657,0–657,8: kortti rintaa vasten (turva). `subito_p_013` 660,2: lumi ja savu lähes seisovat.
- `aksentti_A_052` 661,6: yksi nyrkinisku oveen, kontakti 0 px. Vain postiluukun läppä ja lintelin lumipöly reagoivat, kaikki muu pysyy paikallaan. Kortti jää roikkumaan löysään käteen.
- `aksentti_B_237–239` | `hiljaisuus_002–007` 662,4–672,7: LÄHTEVÄ. Hän vajoaa vaiheittain `fermaatti_044`:n (18 s) yli. Kämmen painuu askelman lumeen (h2, jälki jää). Kortti taskuun `hiljaisuus_005`:stä `hiljaisuus_006`:n alun +0,9 s:iin (6.0: K18:n viimeinen teko). Pää käsiin `hiljaisuus_007`:ssä. Höyry pysähtyy joka hiljaisuudessa.

Musiikista käyttöön tulevat §8:n kohdat (2) ja (3) eli 18 s:n vajoaminen ja yksinäinen koputus, sekä uutena `subito_p_012/013`:n portaittainen tyyntyminen ja `melodia`-kanava.

3. MAISEMA:
- Savu kaikista piipuista paitsi T4:stä (6.0.7, kortit 16 ja 17). Savu seisoo `subito_p`:ssä ja hiljaisuuksissa.
- Kultainen valokolmio palavien ikkunoiden alle lumelle (kortit 15 ja 17), ankkurina ikkunan syttyminen. T4:n lumi jää sinisenä (periaate A).

4. SÄILYY: ilmeet ja kasvot, askelvaihe = kontakti, T3-oven avautuminen ja sulkeutuminen, räystäslumi, lyhty ja valo, 5 lumitasoa, kamera, polvistuminen ja istuutuminen cue-ankkureineen, höyry.

5. RAKENTAJAN TYÖLISTA:
1. T3-oven kosketus ja palm-liuku (A_051, f42). Keskiraskas. Kohtaustiedosto, IK-kohde oven x 945. Tarkista nykäysmittarilla.
2. Kortin reitti: rinnalle (B_235–236), roikkumaan (A_052), taskuun (h5–h6). Kevyt. Kohtaus, `korttiTaskuun` on olemassa.
3. Saapuva ele: nyrkki avautuu ja kortti kämmenelle (`pudotus_004`–`tauko_003`), kortti pois suun luota. Kevyt. Kohtaus (kE-muodot).
4. Koputuksen kontakti ja kämmen portaan lumeen jälkineen (A_052, h2). Keskiraskas. Kohtaus. Jos IK ei ylety, tarvitaan uusi rigin toiminto.
5. Savu T4:ltä pois ja `subito_p`-tyyntyminen. Kevyt. `katu.js` (jaettu, tuottaja päättää).
6. Valokolmio lumelle (A_050, B_210–219). Kevyt. `katu.js`.
7. Katseheiluri ja kortin kallistus melodiasta (ritardando_011, fermaatti_043). Kevyt. Kohtaus.

6. EPÄVARMAA: Videosta (2 ruutua/s) näkyy, että hahmo polvistuu kadun tasolla portaiden edessä. En voi todentaa, ylettyykö käsi oveen tai askelmaan. Nyrkin osuma A_052:ssa ja savun näkyvyys vaaleissa stilleissä jäivät varmistamatta. Kooda_aihe-tunnistus on epävarma.

Työkuvat: `F:/code/Sibelius-Kullervo/runs/kortti/v4/s18/sheet_01.png` … `sheet_06.png`.

### 7.19 K19

**1. YDIN.** Hän haluaa huutaa ulos sen, mitä kukaan ei vastaa. Hän nousee portaalta, huutaa, lyö aitaa, eikä aita murru. Tunne etenee järkytyksestä raivoon ja uhmaan, ja lopussa nyrkki pysyy kiinni. Näkyvä puoli on uhma ja voima (§7: 1b, hyppäävä motiivi, leuka ja rinta ylös), ja se on kuvan käännekohta. Tarina etenee, kun hän käyttää voimansa eikä riko mitään (6.1/4). K20 avaa saman nyrkin.

**2. LYÖNNIT**
1. `subito_f_024` 11:12,7 (saapuva): hän on K18:n kyyryssä portaalla ja kädet ovat kasvoilla. NÄKEE punaisen valon sormien välistä, ilme on suru ja sitten järkytys. TEKEE: toinen käsi lepää hetken povitaskulla (kortti on K18:n lopusta jo taskussa), sitten kädet laskevat polville. Kamera on puolikuvassa. Rintaman kimmellys tulee `sisaantulo_010` 11:13,0:ssa, 0,3 s myöhemmin, ikkunalaseihin ja lippuun.
2. `accelerando_011` 11:15,0 ja `A_054` 11:15,5: NÄKEE taivaan, katse nousee ennen kehoa (1b). TEKEE: kädet työntävät polvista, lantio nostaa, hän seisoo. Kamera pysyy hänessä puolikuvassa. Verhon laskos `A_054` iskee ylhäällä.
3. `A_062` 11:25,2: ensimmäiset askeleet kadulle ja kasvot ylös. Pyyhkäisy ylös (11:25,9) näkyy verhon nousuna.
4. `tasanne_ff_012` 11:27,8: leveä asento. TEKEE: käsivarret irti kyljistä ja nyrkit alhaalla ulkona (hahmot §4, tila 6). Käsi ei ole lanteella. Nyrkit tärisevät `tremolo_ehdokas_012`:n aikana.
5. `ritardando_012` 11:34,0 ja `tasanne_ff_013` 11:35,2: sisäänhengitys venyy tempon mukana, rinta täyttyy ja höyry nousee. HUUTO osuu `ff_013`:een. `A_063` 11:35,4 vie tukan taakse.
6. `A_064` 11:38,7 ja `A_065` 11:39,6: takin helma nousee. Vastaliike taakse, sitten nyrkki osuu aidan yläriuhaan ja lunta lentää aidalta. Aita näkyy ja kestää.
7. `A_066` 11:40,4 ja `dim_aalto_044` 11:41,2: REAGOI katsomalla nyrkkiä. Luukun läppä värähtää, ja pyyhkäisy alas (11:40,4) on verho. Nyrkki pysyy kiinni.
8. `A_067` 11:44,3, `A_068` 11:47,5 ja `A_070` 11:50,6 (lähtevä): katse käy ikkunasta toiseen (W5, W6, W7), kukaan ei vastaa. Hän huohottaa leveässä asennossa, nyrkki kiinni ja höyry kulkee. Pyyhkäisy ylös (11:48,2) näkyy verhossa `A_069`:n aikaan.

**3. MAISEMA.** (a) Revontulten punainen heijastuu kadun lumeen himmeämpänä, ja lumen varjot pysyvät sinivioletteina (periaate G, kortti 4). (b) Tähdet näkyvät ylhäällä staattisina.

**4. SÄILYY.** Ilmeet ja huuto, K18:sta jatkuva nousu, askelten jalkalukitus, huohotus, kamerasuunta ja iskuvastaanottajat (lippu, laskokset, liekit).

**5. RAKENTAJAN TYÖLISTA**
1. Rintaman valonauha ei saa kulkea hahmon läpi (kriitikko A, 672,7–674). Piirrä se hahmon taakse. `subito_f_024`…`A_054`. Kevyt, kohtaustiedosto.
2. Nousun kamera, 675–687 s: hahmo on nyt pieni noin 10 s. Pidä puolikuva (zoom noin 2,2) koko nousun ajan. `accelerando_011`. Keskiraskas, kohtaustiedosto.
3. Aita näkyviin iskukuvassa, nyrkki osuu siihen (kriitikko: isku ilmaan 699,5). `A_065`. Keskiraskas, kohtaustiedosto (CAM6, AITA_X).
4. Poista käsi lanteella (UHMA `vE`/`vT`), tee nyrkit ulos kyljistä. `tasanne_ff_012`. Kevyt, kohtaustiedosto.
5. Poista nyrkkien avautuminen `dim_aalto_044`:ssä ja pidä jalat leveinä loppuun (6.0 19→20). K20 avaa nyrkit `accelerando_013`:ssa. Kevyt, kohtaustiedosto ja K20:n tarkistus.
6. Katon lumi: pinkit pallot (kriitikko C) litteiksi lumilaatoiksi, joilla on sininen varjo. `A_055`, `A_060`, `A_069`. Kevyt, `katu.js`.
7. Verhon pyyhkäisyt ja rintaman kimmellys, jotka puuttuvat kuvasta (11:25,9, 11:48,2 ja `sisaantulo_010`). Kevyt, kohtaustiedosto ja verhon parametrit.
Uutta rigin toimintoa ei tarvita.

**6. EPÄVARMAA.** Pyyhkäisyillä ei ole cue-id:tä kortilla, joten ne on sidottu lähimpään iskuun. Siitä en saanut selville, onko kortti K18:n lopussa jo taskussa. Videosta ei erota, osuuko nyrkki aitaan tarkasti. Kriitikon mainitsemaa leikkausta 687,7 en katsonut tarkemmin.

Työkuvat ovat kansiossa `F:\code\Sibelius-Kullervo\runs\kortti\v4\s19\`.

### 7.20 K20

1. YDIN: Hän haluaa päästää irti. Hän avaa nyrkit, katsoo tyhjiä käsiään, kävelee kortin talon portaille ja vajoaa istumaan, kun verho sammuu. Este: ote ei herpoa heti, ja verho vie mukanaan sen, minkä hän huusi. Tunne kulkee uhmasta helpotuksen ja ihmetyksen kautta tyhjyyteen. Näkyvä puoli on 1c, orpo sankarin sisällä, ja ensimmäinen hetki, jolloin hän pitää kättä auki. Tämä on tarve (§6.1 aihe 2), joka K19:n nyrkin jälkeen alkaa toteutua ennen K21:n korttia.

2. LYÖNNIT
1. `accelerando_013` (alku) · SAAPUVA: K19:n leveä asento, nyrkit kiinni. Hän katsoo omia nyrkkejään. Ilme vaihtuu 0,5 s ennen kuin kädet laskevat. Ulos hengitys ja hartiat putoavat. Nyrkit kiristyvät vielä kerran, ennen kuin ne laskevat. Kortti on povitaskussa, eikä sitä näy.
2. `fermaatti_049` · Hän näkee kämmenensä. Lähikäsi aukeaa sormi sormelta, kaukokäsi 0,35 s myöhemmin, kämmen ylös. Yksi hiutale (olemassa olevasta lumisateesta) laskeutuu kämmenelle ja pysyy ehjänä. Hän ei sulje kättä. Tämä on K13:n kaiku. Kortti on povitaskussa.
3. `accelerando_013` (loppu) · Katse nousee vihreään taivaaseen (ihmetys). Vihreä pysyy kirkkaana. Hän kääntyy vaiheittain kohti talon portaita.
4. `aksentti_B_252` → `aksentti_B_253` · Hän kävelee portaille kämmen edessä, hiutale kämmenellä. Liekit painuvat W3:ssa. Kun kädet valuvat alas (B_253), hiutale putoaa kämmeneltä hitaasti: tässä hän päästää irti.
5. `aksentti_A_071` · Hän kääntyy takaisin verhoon, ja verho taittuu kasaan. Pää seuraa alas. Polvi antaa periksi jo nyt, eikä vasta pudotuksessa.
6. `pudotus_005` · Verho sammuu ja vihreä valo menee pois. Hän laskee lähikäden portaan reunalle, siirtää painon ja istuutuu vaiheittain, vähintään 1,5 s, `tauko_004`:n loppuun asti.
7. `tauko_004` / `fermaatti_050` · LÄHTEVÄ: hän istuu, kämmenet auki sylissä, katse maassa. Hengityshöyry on ainoa liike. Lumi tyyntyy `subito_p_014`:ssä. Kortti on povitaskussa, ja K21 ottaa sen sieltä.

Kuunteluoppaan §8:sta käyttöön tulee kolme asiaa. Vihreä pysyy kirkkaana koko F-duurin ajan. Romahdus on nelivaiheinen, ja jokaisella vaiheella on oma vastaanottajansa. Neljän sekunnin lähes-hiljaisuudessa 12:00,6–12:04,9 ei ole yhtään uutta tapahtumaa.

Kriitikkolöydöt korjautuvat näin. Istuutuminen 0,5 s:ssa (720,3–720,7) muuttuu vaiheittaiseksi (lyönnit 5–6). Luukun levy kasvojen edessä korjataan työlistan kohdassa 1. Ilmaan tehdyt eleet saavat esineen, hiutaleen. Paikallaan seisomista ei ole: pisin väli ilman tekoa on noin 0,9 s.

3. MAISEMA
- Lumen ja jälkien sininen varjo vaihtuu vihertäväksi (periaate G), ja jälkiin tulee vihreä heijastus (periaate C). Ne seuraavat verhoa ja sammuvat sen mukana `pudotus_005`:ssä.
- Horisonttiin tulee kapea vaalea kaista (periaate A, B). Se on ainoa lämmin kohta vihreän ja kynttiläikkunoiden rinnalla, eikä siinä ole uutta liikettä.

4. SÄILYY
- Ilmeet ja kasvojen animaatio.
- K19:n loppukamera ja loppuasento.
- Punaisen kääntyminen kellanvihreäksi #A6E878.
- Verhon laskokset (`tremolo_ehdokas_014`).
- Kaksi animoitua käännöstä (ei peilausta).
- Kuun varjo `pudotus_005`:n jälkeen ja kynttiläikkunat.
- Istuma portaalla (K21:n alku).

5. RAKENTAJAN TYÖLISTA
1. Vaiheittainen istuutuminen: polvi `aksentti_A_071`, käsi portaalle `pudotus_005`, istuu `tauko_004.loppu`. Keskiraskas. Kohtaustiedosto riittää (`sekoitaAsento`, `ASENNOT.polvillaan` → `ISTUU`).
2. Luukun levy ei saa peittää kasvoja. Siirrä istumakohtaa tai kameraa `tauko_004`:ssä. Kevyt. Jos `X_ISTUIN` muuttuu, K21:n alku muuttuu myös, joten tuottaja päättää. Kohtaustiedosto riittää.
3. Hiutale kämmenelle `fermaatti_049`:ssä (`k.otteet.E`), putoaa `aksentti_B_253`:ssa. Keskiraskas. Kohtaustiedosto riittää.
4. Vihreä pysyy kirkkaana `accelerando_013`:sta `aksentti_A_071`:een. Lumen ja jälkien vihreä heijastus. Kevyt. Kohtaustiedosto riittää.
5. Nykäys KE 1,43 hetkellä 717,83 (B_253:n jälkeinen valu) pehmeämmäksi: pidempi smoothstep. Kevyt. Mittarilla tarkistetaan.
6. Romahduksen neljä vaihetta: A_071 verho, `pudotus_005` valo pois, `fermaatti_050` pimeä pysyy ilman uutta valoa, `subito_p_014` lumi tyyntyy. Kevyt. Kohtaustiedosto riittää.
7. Lähtevä ele: kämmenet auki sylissä asettuvat 1 s ennen `tauko_004.loppu`:a. Kevyt. Kohtaustiedosto riittää.

Uutta rigin toimintoa ei tarvita.

6. EPÄVARMAA
- En voinut todentaa, näkyykö kämmenellä oleva hiutale oikein kädessä, joka on piirretty pienessä kuvakoossa.
- Luukun levyn korjaus riippuu K21:n alkukuvasta, jota en katsonut.
- Nykäyksen 717,83 syytä (valu vai kämmenmuodon vaihto) en erottanut videosta. Mittaririvi kertoo vain nivelen (KE) ja suuruuden.
- Käsikirjoituksen "käsi lanteella 7 s" -tyyppistä löydöstä K20:lle ei ole. Kriitikkolista kertoo K20:sta vain "lapiokädet" ja "takaperin kävely" korjatuiksi, ja istuutumisen 0,5 s.

Työkuvat: `F:\code\Sibelius-Kullervo\runs\kortti\v4\s20\sheet.png` ja `F:\code\Sibelius-Kullervo\runs\kortti\v4\s20\end.png`.

### 7.21 K21

Katsoin vedos 4:n kontaktiarkit (`runs/kortti/v4/s21/a1–a4.png`, `b1–b4.png`). Mitään projektin tiedostoa ei muutettu.

**1. YDIN.** Hän haluaa jättää viestin taloon, jossa ei pala valoa. Hän kirjoittaa, pudottaa kortin luukkuun ja lähtee. Hänen tarpeensa on pitää varovasti ja päästää irti (kuunteluopas §7, teema 1c: orpo sankarin sisällä). Tunne kulkee surusta hiljaiseen luopumiseen. Kohtaus lunastaa K13:n hiutaleen ja K20:n avoimet kämmenet. Loppu on haikea eikä sovinnollinen: lapsen ikkuna jää palamaan.

**2. LYÖNNIT**
1. `hiljaisuus_008` (SAAPUVA ele, K20:n avoimet kämmenet): hän pidättää hengitystä. Katse kulkee kämmenistä kynttiläikkunaan ja sieltä kotioveen. Sormet sulkeutuvat hitaasti kevyeksi kuppiksi, ei nyrkiksi. Tämä korjaa 3,4 s paikallaanolon (mittari 721,9–725,3). Kortti on vielä taskussa. Puolikuva.
2. `subito_f_025` ja `aksentti_A_072` (W3 sammuu), kesto `aihe_F_4`: käsi rintataskuun, kortti ja kynä esiin. Kortti menee polvelle ja toinen käsi tukee sitä alta. W3:n valo sammuu kasvoilta.
3. `aksentti_A_073` (W4) ja `dim_aalto_046`: kynän kärki nousee kesken rivin iskun aikana. Kirjoitus jatkuu, kun lumi hiljenee.
4. `pudotus_006` → `hiljaisuus_009`: katse kotiin ja pimeään ikkunaan. Yksi hiutale laskeutuu tummalle polvelle, eikä hän pyyhi sitä pois (K13:n kaiku). Korjaa paikallaanolon 732,6–735,6 ja kasvolähikuvan, jossa kirjoitus ei näy. Kamera on puolikuvassa: kasvot, käsi ja kynä.
5. `paateema_hyppy_5` ja `aksentti_A_074` (W7, 12:15,6): 1b, eli leuka nousee ja rinta aukeaa. Sitten 1c: katse laskee korttiin, viimeiset sanat, lukeminen.
6. `aksentti_B_256` → `subito_f_029` (W2): hän nousee ja työntää kortin luukkuun. Luukun kädet säilyvät. Kämmen jää auki ovea vasten yhden hengityksen ajaksi.
7. `dim_aalto_048` → `hiljaisuus_011` → `cresc_aalto_058`: hän kävelee ikkunan eteen ja näkee lapsen. `subito_f_030`: hän puhaltaa käsiinsä, katse sormien yli lapseen.
8. `aksentti_B_258` ja `aksentti_B_259` (LÄHTEVÄ ele): hän kääntyy, vyötärön korkeudella oleva käsi nousee ja laskee kesken (ei ojennettu). Lapsen käsi nousee hänen perässään. B_259:ssä hän nyökkää kerran ja jatkaa. Hän on poissa ennen `hiljaisuus_013`:n loppua.

Musiikissa oleva, jota kuva ei vielä käyttänyt (§8): 1b ja 1c lyönnissä 5, sekä kuvan pysyminen hiljaisuudessa lyönnissä 9 alla.

**3. MAISEMA**
- Periaate 9 (savu kertoo ilman): `subito_p_017` ja `tasanne_pp_004`. Lippu roikkuu, savu nousee pystyyn ja lumisade loppuu. Nyt lipun tuuli on vielä 0,3.
- Periaatteet A ja B: lapsen ikkunan lumilaikku on lopussa ainoa lämmin väri.

**4. SÄILYY**
- Alku on K20:n loppu.
- Ilmeet ja kasvot.
- Kuun valo ja varjot.
- Ikkunoiden sammumisjärjestys.
- Luukun käsien sulava liike.
- Lapsen ilmestyminen ja käden nosto.
- Kävelyn reitti ja jäljet.
- Kamera vetäytyy leveäksi.
- Ei reunusta eikä tekstiä (3.2a).

**5. RAKENTAJAN TYÖLISTA**
1. Puhalluksen nykäys: kT.E 1,36 klo 755,6 s ja 1,06 klo 754,5 s (12:34,5–12:35,6). Pidennä `eB`:n nousu 0,6 s:sta noin 1,2 s:iin. Kaukokäden muodon vaihto samalla käyrällä. `subito_f_030`. Kevyt, kohtaustiedosto.
2. Hiljaisuus_008:n katseketju ja sormien sulkeutuminen (lyönti 1): `a.kE/kT` ja katseen paino, ilmeitä ei muuteta. `hiljaisuus_008`. Kevyt, kohtaustiedosto.
3. Kamera kirjoittaessa: kasvolähikuva CF zoomilta 6,6 noin 4,6:een ja alemmas, jotta käsi ja kynä näkyvät. `pudotus_006` → `hiljaisuus_009`. Kevyt, kohtaustiedosto.
4. Lyönti 5: lisää leuan ja rinnan nosto, `aksentti_A_074` ±0,3 s. Katseen paluu siirtyy `subito_f_027`:stä noin 0,5 s myöhemmäksi. Kevyt, kohtaustiedosto.
5. Hiutale polvella (lyönti 4): yksi deterministinen hiutale `lumiAika`-polulla. `dim_aalto_046` → `hiljaisuus_009`. Keskiraskas, kohtaustiedosto. Jos ei onnistu siististi, jätetään pois.
6. Lähtöele (lyönti 8): käden nosto ja lasku, sitten nyökkäys. `aksentti_B_258` ja `aksentti_B_259`. Keskiraskas, kohtaustiedosto, `TOIMINNOT.kirjoitus`-tyyppinen oma pieni toiminto tarvittaessa.
7. Maailma tyyntyy: lipun tuuli, savu ja lumi nollaan. `subito_p_017` ja `tasanne_pp_004`. Kevyt, kohtaustiedosto.

**6. EPÄVARMAA**
- **Loppufade:** viimeisen sekunnin mustaan häivytys on renderin `--fade-out` (tuottajan asia, ei kohtauskoodia). Kuunteluoppaan mukaan viimeisen kuvan pitäisi pysyä noin 8 s. Fade on tuottajan päätös.
- **Lähtösuunta:** koodi kävelee kotiin päin oikealle. Käsikirjoituksen 6.3 sanoo vasemmalle ja 6.0 jättää suunnan peilauskokeen jälkeen. En muuta.
- **Reunus:** cue-kortin "reunus palaa" on ristiriidassa säännön 3.2a kanssa. Noudatin 3.2a:ta.
- **Hiutale:** onko se ruudulla luettava, ei selvinnyt videosta.
- **Luukun levy:** levy on lähellä kasvoja alussa (a1). Pelkästä videosta en voinut sanoa, onko se piirtojärjestysvika.
- **Hiljaisuuden liike:** käsikirjoitus sanoo, ettei tauoissa liiku mikään höyryn lisäksi. Ehdotan hitaita katse- ja sormiliikkeitä mittarin ja "ei yli 2 s ilman tekoa" -säännön takia. Tuottaja päättää.


## 8. Laatucheck P53 vedoksesta 5a (15.12.2026): kädet, kosketukset, järjestys, läpikulut

Seitsemän tarkastajan raportit kokonaisina (katsottu kuvista 5 kuvaa/s + rajaukset 10–30 kuvaa/s; työkuvat `runs/kortti/v5/lc/KNN/`). Nämä löydöt korjataan ENNEN §7:n muuta tekemistä; yhteiset syyt (kortti vain taskun kautta, kaukokäsi rungon takana, rukousasento, jäykät suorat kädet) korjataan rigissä (`visual/keho.js`), ei kohtauksissa. Tuottajan huomio: K07 183–187 (askeleet liian pienet lukeutuakseen) ja K18 636 (käsi ehtii oveen liian myöhään) koskevat samana päivänä hyväksyttyjä korjauksia: ne palaavat työlistalle.

### 8.01 LAATUCHECK K01, K02, K03 (vedos5a). Ajat 0,1 s tarkkuudella ruutujonoista (5 kuvaa/s, osa 7–15 kuvaa/s rajauksina). En muokannut, renderöinyt enkä commitoinut mitään. Työkuvat: F:\code\Sibelius-Kullervo\runs\kortti\v5\lc\K01, K02, K03 (c*.png, d*.png, e1, g*, h*, i*).

== K01 (0,0–7,1) ==
| aika | laji | mitä näkyy | miten pitäisi olla |
| 5,0–6,2 | KOSKETUS | Kortti ja kädet vajoavat kokonaan ruudun alareunan alle. Kädet katoavat ensin (n. 5,0), kortti 6,2:een mennessä, ruutuun jää tyhjä järvi. Käsikirjoitus lupaa, että kortti jää n. 20 % näkyviin ja kädet kantavat sitä. | Kortti ja kädet pysyvät kuvassa alareunassa (tai nousevat takaisin). Kortin pitää olla käsissä, kunnes K02 alkaa. |
| 6,2–7,1 | KOSKETUS | 0,9 s tyhjää järveä. Kortti ei palaa K02:een: se on K01:n lopussa ruudun ulkopuolella ja K02:ssa jo poissa (ks. K02 7,1). | Katso K02 7,1. |
| 0,0–4,0 | KÄSI | Hihat ovat suoria, jäykkiä putkia. Käsi tulee hihan päästä n. 15° vinossa kulmassa. Käsi on pieni ja sormet ovat piilossa kortin takana. Molemmat käsivarret ovat samanlaiset, pystysuorat ja liikkumattomat. | Ranteen ja hihan jatkuvuus. Käsi isommaksi tai sormet näkyviin kortin reunan ympäri. Pieni epäsymmetria käsivarsissa. |
Kunnossa: peukalot ovat kortin edessä kulmissa, kortti on järven ja laiturin edessä, järjestys on looginen.

== K02 (7,1–29,6) ==
| aika | laji | mitä näkyy | miten pitäisi olla |
| 7,1 | KOSKETUS | Kortti puuttuu kokonaan. Kädessä ei ole korttia ja käsi on jo ylhäällä huitomassa. Pano povitaskuun (7,1–8,3) puuttuu. | Kortti kädessä K01:stä, pano näkyy. |
| 7,1–9,7 | KÄSI/JÄRJESTYS | Nostettu käsivarsi on kasvojen edessä ja peittää kasvot ja tukan. Käsi on tiukka nyrkki, ei auki kämmen. Käsivarsi on suora kuin saluutti. | Kyynärpää sivulle, kämmen auki. Käsi ei saa peittää kasvoja. |
| 9,7–10,9 | KÄSI | Käsi laskee kolmessa vaiheessa. Ensin kämmen kaulalla (9,95), sitten käsi vaakasuorassa rinnan poikki (10,1–10,3), sitten vatsalla (10,4–10,9). Käsi on sormeton läiskä, ja liike on nykivä. | Yksi jatkuva kaari olkapäästä. Sormet näkyviin. |
| 10,9–11,0 | KOSKETUS | Kortti on kädessä 11,0, mutta se ei tule näkyvästi taskusta. Käsi on nyrkissä vatsalla ja seuraavassa ruudussa kortti on sormissa. | Näkyvä otto taskusta, kortti kasvaa käden mukana. |
| 7,1–10,9 ja 12–14 | KÄSI | Vapaa käsi roikkuu pyörän ylärungon vieressä sormet suorina. Se ei tartu ja siinä ei ole painoa. Raon koosta en saa varmuutta. | Ote tankoon tai satulaan, tai käsi selvästi rentona lonkalla. |
| 12,5–14,0 | KÄSI | Kortin pitää yksi käsi, sormet kortin takana. Kortin kuva on katsojaa kohti eikä häntä. | Kortti kallistuu hänen katseensa suuntaan. |
| 15,6–15,8 | KOSKETUS | Kortti on kädessä 15,6 ja poissa 15,8. Käsi pysyy vatsalla eikä mitään avata. Pano 0,2 s:ssa on liian nopea (käsikirjoitus: "näkyvästi", 14,7–15,7). | Pano hitaammin, käsi tuo kortin taskuun. |
| 19,4–20,3 | KÄSI | Lähikäsi vedetään selän taakse repun taakse. Kyynärpää osoittaa taakse ja ranne taittuu. Käsi on ruudussa repun edessä, vaikka käsivarsi on selän takana. | Käsi vartalon edessä tai selvästi selän takana. |
| 16,4–19,4 | KÄSI | Toinen käsi on suora ja jäykkä lukittu kyynärpää tankoon. Silmille nostettu käsi on nyrkki otsalla. | Pehmeä kyynärpää, kämmen auki. |
| 25,5–26,5 | JÄRJESTYS | Roiskeet ovat pyörän ja jalkojen EDESSÄ (25,5–25,9 jalkojen ja rungon päällä, 25,7 vartalon päällä). Käsikirjoitus: roiske lähtee kaukoreunan takaa. | Roiske pyörän ja hahmon taakse laiturin reunan takaa. |
| 25,3–28,8 | KÄSI | Kädet roikkuvat kämmenet auki ja sormet levällään. Ne näyttävät elottomilta. Lähikäsi on satulan päällä. | Rennot, hieman koukussa olevat sormet. |
| 29,0–29,6 | KÄSI/KOSKETUS | Käsi ojentuu tankoon sormet levällään. 29,2 käsi on tangon yläpuolella ilman kosketusta. Leikkaus tulee 29,6, ennen kuin ote sulkeutuu (cue B_006 29,3). | Ote sulkeutuu 29,3. |
Kunnossa: laiturin tolppa on selvästi hahmon takana, pyörän tankoon tarttuminen 29,6:een asti on loogista, hahmon jalat ovat laiturilla.

== K03 (29,6–72,0) ==
| aika | laji | mitä näkyy | miten pitäisi olla |
| 68,0–72,0 | KOSKETUS | Repun otto ja kanto (68,0 / 71,4) ja pyörän jättö koivua vasten puuttuvat. Reppu pysyy selässä ja pyörää taluttaa kahdella kädellä loppuun asti. K04:n match cut ei toteudu. | Repun otto, pyörä nojaa puuhun (tai tavoite poistetaan). |
| 30,6–30,9 | KOSKETUS | Kortti ilmestyy tangon ja käsien väliin 30,85 ilman taskunottoa. Kädet pysyvät tangolla. | Nähtävä otto taskusta (käsikirjoitus: korttiTaskuun vaihe 1→0). |
| 32,4–32,8 | KOSKETUS | Kortti on kädessä 32,4 ja poissa 32,8. Käsi pysyy tangolla, taskuun ei mennä. | Pano taskuun yli 1 s. |
| 57,8–61,0 | KÄSI | Molemmat käsivarret vaakasuorassa T-muodossa, kyynärpäät lukittu, nyrkit tiukat, käsivarret lähtevät samasta olkapisteestä sivuprofiilissa. Symmetrinen ja jäykkä (käsikirjoitus: ei suoraa T:tä). | Lähikäsi irti ensin, toinen 0,4 s myöhemmin, pehmeät kyynärpäät ja löysät ranteet. |
| 61,4–61,8 | KÄSI | Toinen käsi pyyhkäisee repun yli ja jää kaksoiskuvaksi (motion blur). Hand on repun edessä vaikka käsi tulee selän takaa. | Siisti kaari, käsi tangolle. |
| 40,1–41,0 | LÄPI/KÄSI | Nousu pyörälle: jalat nousevat poljinten päälle, mutta jalka ei kierrä satulan yli ja vartalo pysyy pystyssä. Pyörän pyörät ovat irti tiestä 40,4–41,0 (rengas hieman ilmassa, varjo erillään). | Jalka yli satulan, ennakoiva paino, pyörät kiinni tiessä. |
| 66,2 | KÄSI | Otsalla ollut käsi liikkuu ja jää suttuiseksi kaksoiskuvaksi pään yläpuolella. | Puhdas laskeva liike. |
| 49,0–49,8 | JÄRJESTYS | Etualan pensas ohittaa takapyörän pohjan edestä (todennäköisesti etualan taso). Lievä. | Hyväksyttävä jos etukerros on tarkoituksellinen. |
Kunnossa: tangon ote kävellessä (34–40, 63–72), ajo 41–57 (kädet tangolla, jalat poljinten päällä), kädet otsalle 65,0–66,0 on käsikirjoituksen mukainen, kävelyn jalat maassa, puut taustalla oikein.

### 8.04 LAATUCHECK K04, K05, K06 (vedos5a). Työkuvat: F:\code\Sibelius-Kullervo\runs\kortti\v5\lc\K04\, \K05\, \K06\ (s_NN.png = 5 kuvaa/s, 4x4, 16 kuvaa/arkki; muut = 10–30 fps rajaukset). Aikaleimat ±0,1 s. En muokannut tiedostoja enkä renderöinyt.

## K04 (72,0–88,9)
| aika | laji | mitä kuvassa | miten pitäisi olla |
|---|---|---|---|
| 83,9–84,1 | KOSKETUS | Kortti (nappaus 83,0–83,1 ok, pidossa nyrkissä 83,1–83,8) liukuu sumeana alas lonkan/jakun taakse ja katoaa ikkunalaudan alle 84,07. Povitaskuun ei mene. | Kortti NÄKYVÄSTI povitaskuun (käsikirjoitus 7.4 kohta 7). Käsi rinnalle, taskun suulle, kortti sisään. |
| 74,6–75,8 | KOSKETUS | Kortti ilmestyy kuvaan ikkunalaudan alta (75,6) käden mukana. Käsi ei käy povitaskulla, ei oteta taskusta. Sormien naputusta (73,8–74,4) ei näy: oikea käsi lepää laudalla. | Toinen käsi hakee povitaskun, kortti nousee taskusta. Naputus B_027→B_028. |
| 79,6–80,1 | KOSKETUS | Kortti kääntyy kädessä pystyakselin ympäri, mutta käsi on joka ruudussa täsmälleen samassa asennossa: peukalo ja etusormi eivät käännä. | Käännön ele peukalolla ja etusormella. |
| 85,9–86,4 | KÄSI | Noustessa molemmat kädet roikkuvat suorina, kämmenet kameraan päin, sormet haarallaan (viuhkana). | Kämmenet reisiä vasten, sormet puoliksi koukussa. Yläkäsi ei saa olla kameraan päin. |
| 85,7–88,0 | JÄRJESTYS | Pää ikkunan yläreunan yläpuolella koko nousun ja kävelyn ajan. Vain torso ja reppu näkyvät. | Korkeampi ikkuna-aukko tai matalampi hahmo. |
| 84,1–85,3 | KÄSI | Unen aikana toinen käsi makaa laudalla, toinen ei näy. Kortti ei ole missään. | Kortin paikka näkyviin (polvella/taskussa). |

Kunnossa: kortin nappaus 83,0 (0 rakoa nyrkissä), kortin pito 76–79, pillarien taakse peittyminen ikkunoiden välissä (hahmo leikkautuu oikein), jarrutuksen heilahdus.

## K05 (88,9–115,4)
| aika | laji | mitä kuvassa | miten pitäisi olla |
|---|---|---|---|
| 109,1–109,2 | KOSKETUS | Pyyhe haihtuu pöydän pinosta ja ilmestyy läpikuultavana hänen lantiolleen. Käsi on 60+ px pinon yläpuolella. Leipää ei kosketa koskaan (käsikirjoitus: sormenpäät leivän päälle). | Käsi pinoon, tarttuminen, nosto. Pyyhe ei ilmesty tyhjästä. |
| 92,1–93,0 | KOSKETUS | Pesu: kämmenet kupilla rintakorkeudella ilmassa. Käsi ei kosketa vettä, ei laitureita eikä kasvoja. Pisarat ilmestyvät pään ympärille 93,0 ilman että kädet ovat käyneet kasvoilla. | Kämmenet veteen (rengas), sitten kasvoille. |
| 91,5–91,8 | KOSKETUS | Polvistuessa käsi on laiturin päädyn ulkopuolella ilmassa, ei laudalla. | Käsi lautaan. |
| 96,5–97,2 | KÄSI | Laulun aksentti: käsi nousee pään yläpuolelle, ohi kasvojen (97,0 käsi peittää kasvot), lähes heilutus. | Käsi nousee polvelta vain rintaan. |
| 97,3–98,8 | KÄSI | Lähikäsi suorana ojossa polven yli ilmaan, kämmen alas. Jäykkä ja irti polvesta. | Kyynärpää taipuu, käsi lepää polvella. |
| 93,4–93,5 | KOSKETUS | Istuutuessa lanteet ovat ilmassa penkin ja laiturin päällä noin 0,1 s. Istuu lopuksi penkin oikeassa reunassa, lantio ylittää reunan. | Tuki penkistä ennen painoa. |
| 89,2–90,2 | LÄPI | Kulkee penkin ja pöydän ohi samalla maalinjalla (jalat penkin jalkojen kohdalla). Jalka kulkee penkin läpi. | Kulkulinja edemmäs tai penkki sivuun. |
| 113,8–115,4 | KÄSI | Lopussa kyynärvarret ojennettuina vaakasuoraan jäykkinä, kädet lattamaisia. Seisoo kuin pysäytetty, ei käänny. Halkopino ja kirves eivät näy (7.5 kohta 7). | Käännös kotiin päin, katse halkopinoon. |

Kunnossa: kävely 106–109, pöydän ja leivän pysyminen paikallaan, pyyhkeen hankaus 111–113 (kädet päässä), istuutumisen pohja ja laiturin lauta alle jalkojen, tukan pisarat.

## K06 (115,4–162,0)
| aika | laji | mitä kuvassa | miten pitäisi olla |
|---|---|---|---|
| 122,4–127,4 | KÄSI | 5 s täysin jäätynyt asento: eteenpäin kallistunut, kädet suorina, tynkä vaakasuorassa. Vain kamera liikkuu. Ei nostoa silmien tasalle, ei käännettä, ei särön kosketusta. | Käsikirjoitus P47: tynkä silmien tasalle, käännetään hitaasti, toinen käsi koskee säröä. |
| 131,4–131,7 | KOSKETUS | Pino alkaa hajota ennen kuin käsi on perillä. Käsi pysähtyy noin 100 px:n päähän, ei osu. Hirret irtoavat pinon keskeltä/yläkeskeltä, ei reunalta. | Käsi osuu reunahirsiin, ne antavat periksi. |
| 131,7–132,6 | LÄPI | Hirret lentävät pinon kasvojen edessä, ja pino täyttyy takaisin; maahan jää vain 6–8 hirttä. | Hirret kaatuvat sieltä, mihin koskettiin. |
| 129,8–130,8 | LÄPI | Kävelee kannon (pölkyn) läpi: jalat samassa tasossa, kanto piirtyy jalkojen päälle. | Kierto tai ylitys. |
| 132,23 | LÄPI | Yksi ruutu: hahmo kahdentunut (läpikuultava kaiku, 30 fps). | Poista. |
| 135,6–135,8 | KOSKETUS | Airo ilmestyy sumeana veneeseen ennen kuin hän koskee siihen. Käsi on polvella vielä 136,0. | Käsi ottaa airon, sitten se liikkuu. |
| 136–145 | KÄSI | Soutu: kädet pinossa saman airon päässä, toista airoa ei erota (yksi käsi per airo, 7.6 kohta 6). | Kaksi airoa, yksi käsi kummassakin. |
| 156,4–157,2 | KOSKETUS | Airon palat putoavat kädestä ja asettuvat itsestään siistiksi kasaksi. Polvillaan kädet ovat polvella/ilmassa kasan yläpuolella 157–159. | Käsi asettaa palat vierekkäin, avoin kämmen. |
| 160,8–162,0 | KÄSI | Lopussa vain toinen käsi ojossa, toinen roikkuu kämmen kameraan päin. Pää leikkautuu kehyksen yläreunan yli. | Molemmat käsi auki; pää kehykseen. |
| 152–154 | JÄRJESTYS | Askelee veneestä ennen kuin keula koskee kiviin. | Nousee vasta kosketuksen jälkeen. |

Kunnossa: kirveen osuma pölkkyyn (119,9, halko halkeaa osumahetkellä), iskun lastut, kirveen terän lento ja putoaminen maahan, veneeseen nousu 134,4–135,2 (jalat laidalla), soutuaiheen pyyhkäisyt, jalat maassa kävellessä, varjo oikeassa suunnassa.

### 8.07 LAATUCHECK K07, K08, K09 (vedos5a). Katsoin 5 kuvaa/s kontaktiarkit koko kohtauksista (K07 162,0–188,9; K08 188,9–224,9; K09 224,9–268) ja 5–10 kuvaa/s rajaukset hahmoon jokaisesta kosketus-, otto-, päästö- ja ilmestymiskohdasta. Työkuvat: F:\code\Sibelius-Kullervo\runs\kortti\v5\lc\K07\, \K08\, \K09\ (ark_NN.jpg = koko kohtaus, a_/b_/c_… = rajaukset, aikaleima kuvassa). Huom: jaettu scratchpad-kansio ylikirjoitti yhden apuskriptin kesken; käytin omaa alikansiota, tulokset eivät kärsineet.

## K07 (162,0–188,9)
| aika s | laji | mitä kuvassa | miten pitäisi olla |
|---|---|---|---|
| 187,4–187,6 | KOSKETUS | käsi tulee rinnalle 187,3, kortti on kädessä 187,5. Ei oton liikettä taskusta. | käsi taskulle, kortti nähtävästi ulos |
| 167,4–167,6 | KOSKETUS | sama: käsi rinnalla 167,4, kortti kädessä 167,6, juoksun aikana, pidetään 4,3 s | otto näkyvä, tai kortti taskussa vasta lopussa (käsikirjoitus) |
| 171,8–172,0 | KOSKETUS | kortti kadonnut kädestä (171,9 vielä näkyy, 172,0 ei), käsi vain rinnalla | pano taskuun näkyvästi |
| 177,3–180,8 | KÄSI | "huutokuppi": molemmat kämmenet suorina, sormet haarallaan, naamalla nenän/silmän korkeudella, ei suulla; ghost-tuplakäsi 176,8–177,1; sama asento 3,5 s liikkumatta | kupit suun ympärille, ranteet taipuvat, vartalo mukana |
| 164,3–164,6 | KOSKETUS | riekko lähtee jo lentoon vasemmalla reunalla, ~1,5 hahmon leveyttä hänen takanaan, ei jalkojen edestä. Hän ei käännä päätä. | lähtö jalkojen edestä, pää nykäisee |
| 163,0–165,5 | KÄSI | vapaa käsi heiluu ilmassa, ei kosketa polveen eikä kiveen | työntö polvesta |
| 172,2–176,8 | KÄSI | käsi lanteella/selän päällä, kyynärpää kauas, 4,6 s | käsi rento (käsikirjoitus kieltää lanteen) |
| 183,0–187,2 | KÄSI | kädet roikkuvat suorina, hän seisoo 4 s, ei askelta laelta alas, ei katsetta porolle | askel per poro |
| 187,4–188,9 | JÄRJESTYS | varjo hahmon alta kadonnut, vaikka aurinko vielä kirkas | varjo pysyy auringon mukana |
Kunnossa: juoksu rinteessä 162–164 (jalat maassa), laen kivi, huuto-rengas, poroparven syvyys, kortin nosto päänviereen 188,5–188,9.

## K08 (188,9–224,9)
| aika | laji | kuva | pitäisi |
|---|---|---|---|
| 223,9–224,8 | KOSKETUS | kortti leijuu rinnalla ilman kättä: kämmen alla 223,9–224,2, sitten käsi putoaa lanteelle, kortti nousee itsestään. Ei ryppyä, ei takin sisään. Kortin takapuoli suurena 222,8–224,8. | kortti kädessä rintaa vasten, ryppy, takin sisään |
| 194,0–194,7 | LÄPI | kortti liukuu maassa hänen jalkojensa läpi (päällä saappaissa 193,9; jalkojen välissä 194,1; etujalan edessä 194,3) | kortti kulkee jalkojen taakse/edestä selvästi |
| 190,9–191,1 | KOSKETUS | kortti nousee 250 px päänsä yli 0,2 s:ssa, kädet vain smearina, ei sormien aukeamista | sormet aukeavat, tuuli nostaa |
| 221,3–222,1 | KOSKETUS | kortti kääntyy kädessä reunalleen ja etu→taka itsestään, käsi piilossa kortin takana | käsi ohjaa |
| 205,6–206,5, 210,6–211,0, 202,8–203,3 | KOSKETUS | käsi suorana, litteä "stop"-kämmen; kortti leijuu sormenpäissä, hipaisee kulmalla 206,2 ja karkaa. Ei otetta. 202,4: käsi lattea, kortti kämmenen yläpuolelta | ote tai selvä ohi |
| 193,5–194,3; 203,8–204,7; 211,4–211,6; 213,1–213,4 | KÄSI | kaukokäsi niskalla/korvalla juostessa, tuntuu rapsutukselta | käsi eteen tai sivulle |
| 196,7–198,5 | KÄSI | polvillaan, kädet maassa, kortti 150–200 px päässä, kurotus tyhjään | vain jos kortti käden mitan päässä |
| 213,5–215,5 | KÄSI | seisoo kädet elottomina, kortti liukuu pois | |
| 211,4–213,8 | KOSKETUS | kortti pystyssä puun vieressä kuin tarttuneena, liukuu rinnettä ilman tuulta | |
Kunnossa: käännös 194,7–195,3, ryömintä 217–220,5 (kädet kortilla, polvet rinteessä), jalat maassa, nousu 220,8–221,2.

## K09 (224,9–268)
| aika | laji | kuva | pitäisi |
|---|---|---|---|
| 229,2–233,0 | KÄSI | lähikäsi litteänä naamalla (nenä/poski), sormet ylös lampun vieressä, 3,8 s liikkumatta, pää suorassa | kupera käsi korvan takana, pää kallellaan |
| 225,9–226,1 | KOSKETUS | kortti poissa kädestä (225,9 vielä, 226,0 ei), ei taskulle vientiä, ei taputusta | korttiTaskuun ≥1,2 s |
| 225,1 | KOSKETUS | lamppu syttyy 225,1 ilman että käsi liikkuu | kaukokäsi napsauttaa |
| 243,3–243,7 | KOSKETUS | käsi osuu lumikuorman oksaan, oksa ei reagoi eikä seuraa kättä | oksa seuraa kättä |
| 249,2–254,7 | KOSKETUS/KÄSI | polvet koukussa, litteä käsi taas naamalla; kaukokäsi ei painu etualan rungolle (kaukokäsi piilossa) | kämmen rungolle |
| 257,7–259,3 | KOSKETUS | käsi kurottaa jäkälään, ei kosketusta, ei reaktiota | |
| 259,6 | KOSKETUS | pöllö lentää ohi, hän kävelee tasaisesti, ei säpsähdystä | käsi silmille, pää taakse |
| 264,4–265,2 | KOSKETUS | nyrkki ~30 px rungon vieressä (ei ota kiinni), toinen käsi rinnalla; säleet lentävät 264,9 rinnan ympärillä; vain yksi käsi lähellä | molemmin puolin murtumaa |
| 266,0–267,5 | KÄSI | kädet kasaan vatsalle, sitten roikkuvat sormet kupeina | |
Kunnossa: kävelyaskel (jalat maassa), lampun keila ja pisarat renkaineen, kameran laajennus.

### 8.10 LAATUCHECK K10, K11, K12 (vedos5a). Katsottu: jokainen 5 fps -kontaktiarkki (K10 11 kpl, K11 9, K12 19), plus tarkat rajaukset (15 fps ja täysi resoluutio) otto-, päästö-, käännös- ja kosketuskohdista. Työtiedostot: F:\code\Sibelius-Kullervo\runs\kortti\v5\lc\K10, K11 ja K12 (c*.jpg = rajaukset). Mitään projektitiedostoa ei muokattu.

=== K10 (267,98–302,24) ===
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 301,1–302,2 | KOSKETUS | Kortti ilmestyy lonkalla käteen tyhjästä (ei ole 300,98), nousee rinnalle ja jää nyrkin eteen koko K11:n alkuun asti. Käsikirjoitus (7.10 työlista 1): korttia ei näy, käsi painaa povitaskua. | Ei korttia. Käsi povitaskulle. |
| 298,4–300,5 | KOSKETUS / KÄSI | Putoamisen jälkeen kädet "tarttuvat lankkuun", mutta niiden alla on vain tumma vesilevy. Lankun reuna on 300 px oikealla (298,4–299,3), kädet lepäävät avoimina ilmassa. 299,6–300,5 kädet roikkuvat auki polvien edessä. Kolmea vetoa ei näy otteena. | Kämmenet lankun reunalla (0 rakoa), sormet reunan yli, vedot käsillä. |
| 301,4–302,0 | KÄSI | Kortti on kuin liimattu rintaan: kortin takana nyrkki, peukalo ja sormet eivät näy. Toinen käsi ojentuu suoraan sivulle (301,7–302,0), kyynärpäätä ei taitu, ja kehon toinen puoli on jäykkä. | Ote näkyviin (peukalo kortin päällä) tai ei korttia. |
| 287,0–288,4 | LÄPI / KOSKETUS | Kallistuneella lankulla saapas on vaakatasossa, vaikka lankku on noin 25° vinossa. Etujalka kelluu rajan yläpuolella (287,0), takajalan kanta uppoaa lankkuun (288,4). | Pohja lankun suuntaan, kosketus 0 rakoa. |
| 272,4–273,2 | JÄRJESTYS | Puun latva sulautuu päähän, tangentti. Etukäsi hohtaa suttuna (272,8). | Puu pois pään takaa. |
| 274–296 | KÄSI | Kädet T-asennossa yhtäjaksoisesti 22 s: kyynärpäät kiinni lukossa, kaukokäden kämmen litteä mailana peukalo alas, ei mikroliikettä. | Hienovarainen punnitus käsillä (kyynärpäät joustavat, ranteet). |
| 296,2–296,6 | KÄSI | Kädet sulavat samaan suttuun ja romahtavat samalla ruudulla ilman ennakkoa. | Ennakko 0,3 s. |
Kunnossa: jalat lankuilla, heijastus, lankun halkeaminen ja kallistuminen, kameran vaihtuminen, polvi lankun päällä (299,6).

=== K11 (302,24–328,92) ===
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 316,55 → 316,85 | KOSKETUS | Kortti on nyrkissä lonkalla, ja seuraavassa ruudussa sitä ei ole missään: ei povitaskussa, ei kädessä. | Kortti taskuun näkyvästi (7.11 kohta 8). |
| 309,2 → 309,5 | KOSKETUS | Käsi roikkuu polvella, ja kortti ilmestyy lonkan korkeudelle penkin viereen. Käsi ei käy povitaskulla (rinnalla). | Käsi taskulle, kortti nousee sieltä. |
| 316,7 | LÄPI | Kaksi päätä ja kaksi vartaloa päällekkäin, läpikuultava kääntymishaamu. | Käännös animoituna, ei ristihäivytystä. |
| 316,4–317,0 | JÄRJESTYS | Kääntyy ja kävelee vasemmalle. Linjassa K12:n kanssa: K11 loppuu vasemmalle kävelyyn (327–328,6), K12 alkaa oikealle (328,84, leikkaus). | K11 loppu kotiin päin (oikealle), kuten käsikirjoitus (kohta 6.0). |
| 302,4–305,0 | KÄSI | Lähikäsi heiluu vapaasti tai on jäykkä nyrkki lonkalla. Ei lähikättä povitaskulla (kohta 7.11/1). | Käsi taskulla. |
| 310,4–310,8 | KOSKETUS | Kortin ote on 70 px hihan yläpuolella: kuivaus ei kosketa hihaa. Toinen käsi ojossa avoimena tyhjän päällä. | Kortti hihaan, 0 rakoa. |
| 312,9–313,4 | KÄSI | Nostokäsi pysähtyy seisovaan "heippa"-asentoon (sormet erillään, kämmen kameraan). Kyynärpää alhaalla. 315,0 laskee nyrkkinä, ei sormet viimeisinä. | Kämmen auki tielle olan korkeudella, sormet viimeisinä. |
| 308,4–308,8 | LÄPI | Istuutuminen: lantio kelluu penkin yläpuolella ennen laskeutumista. | Paino penkille tasaisesti. |
Kunnossa: kulku katokseen ja tolpan edestä ohi (306,9–307,5), istuminen jalat maassa, bussi tien puolella katoksen ja hänen edessään oikein, ajovalot, kävely tolpan ohi (319,2–319,8: tolppa takana).

=== K12 (328,92–388,02) ===
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 361,3–361,7 | LÄPI | Lintu/valkoinen tikku pistää hänen suustaan ulos. | Lintu pään ohi (työlista 5). |
| 362,0–362,3 | JÄRJESTYS | Joutsenia hiusten ja käden kohdalla, lintu käden läpi. Kaukokäsi ohittaa linnun ilman järjestystä. | Lintu selvästi edessä tai takana. |
| 357,2–364 | KÄSI | Käsi liike-epäterävyys on viisi haamukättä (kampa) ja koko käsi vaakasuoraan suttuna. Kädet suorat, ei kyynärpäätaitetta (kuuluu kuvaan, mutta haamut näkyvät). | Yksi pehmeä sutu. |
| 374,1–374,3 | JÄRJESTYS | Valkoinen rengasaalto kulkee hänen reisiensä yli (edessä), vaikka vesi on hänen takanaan. | Aallot hänen takanaan. |
| 330–336 | KÄSI | Lähikäsi heiluu nyrkkinä lonkalla, ei povitaskulla. 334,3 käsi ei mene huiville, huivi on koko ajan leuan alla. | Käsi taskulla, huivi pois suun edestä, sormet huivissa (7.12 kohdat 1–2). |
| 386,9–387,9 | KÄSI | Päättävä ele: kädet vinosti alas taakse, kämmenet taakse. Jalat jäätyvät askeleeseen 1,5 s. | Kämmen auki vaakaan rinnan korkeudelle, hidas lasku (7.12 kohta 8). |
| 370,0–370,8 | KOSKETUS | Joutsen lentää käden kärjessä, käsi sen päällä; ei reaktiota. | Selvä ohitus. |
Kunnossa: jalat lankuilla koko matkan (329–384), varjo, joutsenet laskeutuvat veteen renkain, kamera kulkee ilman pyörimistä, kasvot ja pään nosto.

### 8.13 LAATUCHECK K13, K14, K15 (vedos5a). Katsottu: kontaktiarkit 5 kuvaa/s koko aikaväliltä (388,0–484,0) ja 15 kuvaa/s zoomit kosketuskohdista. Työtiedostot ovat kansioissa runs/kortti/v5/lc/K13, K14 ja K15 (z_*.png ja s*.png). Mitään projektitiedostoa ei muokattu.

## K13 (388,0–415,1)
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 411,7–411,8 | KOSKETUS | Kortti on kädessä lonkan korkeudella ja katoaa kahden ruudun välissä (411,73 → 411,80). Käsi jää tyhjänä nyrkkinä takin etureunaan. Taskun reunaa ei piirretä. | Käsi vie kortin povitaskuun ja päästää irti siellä. Kortin pitää peittyä tasku- tai takkiosan taakse. |
| 410,2–410,3 | KOSKETUS | Käsi on lonkalla ilman korttia (410,2). Ruutua myöhemmin (410,27) kortti on jo kädessä ja isompi kuin käsi. Kortti ilmestyy takin kyljestä, ei povitaskusta. | Käsi menee povitaskuun, kortti nousee sieltä ja tulee rinnan eteen. |
| 408,6–410,0 | JÄRJESTYS | Hän polvistuu lumelle. "Vesi" on vaalea ellipsi lumen päällä jalan ja käden alla, ja varsinainen vesi on kaukana taustalla. Ellipsin sisään ilmestyy tähtimäinen halkeama (409,8–412,0). Saapas seisoo sen päällä. | Lumessa ei ole jäätä eikä halkeamia (Nikon sana, käsikirjoituksen "Poistettu"). Käden pitää koskettaa tummaa vettä vesirajassa. |
| 405,0–405,2 | KOSKETUS | Hiutale lähtee kämmeneltä ja liitää sormenpään ohi. Kämmen ei nouse kasvoille eikä hän puhalla. | Kämmen nousee kasvoille, hän puhaltaa, ja hiutale lähtee puhalluksesta. |
| 405,6–405,8 | KÄSI / LÄPI | Joutsenen varjo harmaannuttaa vain osan kuvasta. Reppu (405,6) ja lähikäsi (405,8) ovat tasaharmaita "käsineitä", mutta hiha ja kasvot ovat normaalit. Kaukokäsi harmaantuu laskiessaan. | Varjo kaikille hahmon osille samalla tavalla, tai ei lainkaan. |
| 399,6–404,6 | KÄSI | Kaukokäsi tulee lähikäden alle ilman näkyvää ranteen ja kyynärvarren jatketta. Sormet ovat laatikkomaiset eikä peukaloa ole. | Kaukokäden ranne ja kyynärvarsi näkyvät lähikäden alla. |
| 408,0–408,6 | JÄRJESTYS | Kaukokäsi on takaa edessä olevan sääriluun taakse, mutta kämmen on saappaan edessä. | Kämmenen pitää olla saappaan takana tai kyynärvarren linjassa. |
| 412,6–414,2 | KÄSI | Kävelyssä kädet ovat suorat, ilman kyynärtaivetta. | Pieni taive kyynärpäässä. |

Kunnossa: hiutaleen laskeutuminen lähikäteen (398–404,6) ja kämmenen kuppi, lähikäsi ojossa (391–397), jalat maassa kävelyssä, polvistumisen ja nousun liike.

## K14 (415,1–437,8)
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 421,7–423,7 | LÄPI / JÄRJESTYS | Hän kävelee laiturin päästä ulos. Etujalka on ilmassa kansitasolla (422,1–422,9), ja 423,3 kumpikin saapas on päällekkäin laiturin ulkopuolella. Jäälle laskeutuminen alkaa vasta 424,1, eli jalat ovat ilmassa noin 1,5 s. Istuutumista ja koetusta ei ole. | Istuu reunalle, koettaa jäätä ja astuu alas. Vähintään jalat laskevat kannen reunan yli. |
| 424,5–434,0 | LÄPI | Jäällä ei ole kontaktivarjoa eikä heijastusta. Saappaat jäävät pariin kohtaan "leijumaan". | Varjo tai kosketusvihje joka askelella. |
| 437,7 | JÄRJESTYS | Ristikuvassa näkyvät samaan aikaan K14:n hahmo ja K15:n pyörä (läpikuultava hahmo). | Kova leikkaus tai siisti ristiin häivytys. |
| 415,1–415,3 | KÄSI | Kämmen on auki ja nostettuna leikkauskohdassa. Se sulkeutuu nyrkkiin 415,4. | Kämmenen katse ja nyrkkiin sulkeutuminen näkyvät ilman hyppyä. |
| 434–437 | KÄSI | Nyrkit ovat laatikkomaiset, ilman peukaloa. Kädet heilahtavat suorina. | Peukalo näkyviin, kyynärpää taipuu. |

Kunnossa: nyrkkiasento 415,4–416,1, kävelyn perusrytmi laiturilla (416–421), kaukokäsi rungon takana.

## K15 (437,8–484,0)
| aika | laji | näkyy | pitäisi olla |
|---|---|---|---|
| 437,9–440,0 | JÄRJESTYS | Pyörä seisoo kinoksessa kuvan vasemmassa laidassa. | Pyörä pois (käsikirjoitus 6.0 kohta 7). |
| 453,4–454,0 | LÄPI | Valkoiset sumulaikat peittävät reiden ja säären. Saapas ja housut ovat läpikuultavia (453,6 ja 454,0). | Puuskahöyry hahmon edessä siten, ettei se vaalenna hahmoa. |
| 445,0–445,4 ja 448,8–449,6 | JÄRJESTYS | Ohuet valkoiset viivat leikkaavat hahmon rintakehän, reppu ja jalat. | Viivat peittyvät hahmon taakse tai pehmenevät hahmon kohdalla. |
| 447,0–455,5 | KÄSI / KOSKETUS | Käsi ei nouse povitaskulle (6.2 kohdat 4–6). Kädet heiluvat vapaasti. | Lähikäsi litteänä taskun päällä. |
| 468,4–469,6 | KOSKETUS | Kaukokäsi on lähes kokonaan saappaan alla (468,4). 469,6 kämmen on ilmassa sormet levällään, ei jäällä. | Kämmen jäällä (polvi–kämmen–jää). |
| 470,4–472,2 | KÄSI | Silmiä varjostava käsi on irti päästä, kyynärpää korkealla. Toinen käsi roikkuu polven edessä elottomana. | Kämmen lähemmäs otsaa ja toinen käsi tukee polvea tai jäätä. |
| 461–483 | KÄSI | Lähikäsi heiluu suorana, löysä nyrkki. Jalat ovat kuvan ulkopuolella, joten jalkakontakti jää arvioimatta. | Taive kyynärpäässä. |

Kunnossa: kaatuminen 467,6–468,2 (polvi jäähän), nousu 472,6–473,4 yhtenä liikkeenä, halkeamaviiva hahmon takana, kamerakulku, varjo jäällä 447–467.

Huom. K13 ja K14 on peilattu (tarkoituksella): kaikki edellä on tarkistettu peilattuna.

### 8.16 LAATUCHECK K16, K17, K18 (vedos5a). Katsottu: kontaktiarkit 5 kuvaa/s koko aikaväliltä (runs/kortti/v5/lc/K16, K17, K18, sh_NN.jpg) ja zoomit 10–15 kuvaa/s (zA–zJ, zK, zL). K17:n hahmo on laajakuvassa pieni, joten sen kohdat 536–575 ja 580–590 ovat arkkitason havaintoja, ei sormitasoa.

K16 KYLMÄ SAUNA (484,0–536,5)
| s | laji | näkyy | pitäisi |
|---|---|---|---|
| 530,3–531,2 | KOSKETUS | Luukkua ei suljeta. Käsi hamuaa luukun lähellä 530,6, mutta luukku jää raolleen aina 534:ään, eikä kämmen osu lehteen. | Käsi luukun reunaan, luukku kiinni raolle (käsikirjoitus lyönti 9). |
| 492,3–492,6 | KOSKETUS / LÄPI | Halot putoavat lonkan korkeudelta nyrkkiin puristettujen käsien vierestä, eivät kädestä. Halko liukuu polven ja sääriluun ohi lattialle (492,4 sumea halko jalan takana). Käsikirjoitus lupaa polvistumisen ja halkojen laskun yksi kerrallaan. | Kumarru, laske halko kädestä lattialle. Kädet ovat halon alla, eivät nyrkissä sen vieressä. |
| 484,0 | KOSKETUS | Halot ovat jo sylissä leikkauksen jälkeen. Nostoa pinosta ei näy. Käsivarsia ei näy halkojen alla. | Nosto pinosta (työlista 2). |
| 489,2–489,7 | KOSKETUS / LÄPI | Kantaa kahdella kädellä, joten ovea ei voi työntää. Halot koskevat lehteä 489,2, ja ovi aukeaa itsestään 489,5. Hahmon pää ja rinta piirtyvät oven lehden päälle 489,3–489,5, eli hän kulkee lehden läpi eikä ovi väisty. | Olkapää tai kyynärpää työntää ovea, lehti heilahtaa ennen kehoa. |
| 493,2–494,0 | KÄSI / LÄPI | Luukun lehti kääntyy auki lähikäden ja kyynärvarren päälle (493,6–493,8). Kaukokäsi ojentuu tyhjään ilmaan (493,3 avoin käsi ilman kosketusta). | Lehti etukäden taakse. Toinenkin käsi on luukussa tai tukee lattiaa. |
| 522,5–523,3 | KÄSI | Rukousasento (kämmenet yhteen leuan alla). 522,5 ruudussa torso hyppää (sumea haamukuva). Kolmas käsi näkyy pään takana 522,7–523,2 (kaukokäden sormet nousevat hiusten yli). | Kämmenet auki tulta kohti, ei rukousta eikä ylimääräistä kättä. |
| 498,0–498,3 | KÄSI | Yksi käsi pitää rasiaa ja tikkua litteästi sormet suorina, tikkua ei näy. Liekki syttyy sormenpäästä. Samalla koko kuvan valaistus vaihtuu 0,1 s:ssa. | Raapaisu ja tikun asento näkyviin. |
Kunnossa: kynsien ja tulen kosketus (sytytys), halon laitto pesään 494–497, kävely ovelle ja ulosastuminen 532–535, jalat maassa. Ovi 532,2 on auki ilman kättä (lievä).

K17 TUNTURI (536,5–614,87)
| s | laji | näkyy | pitäisi |
|---|---|---|---|
| 594,9–597,5 | KÄSI | Molemmat kädet suorina ojossa tyhjään ilmaan olkapään korkeudella. 594,9 haamukuva (käsi kahdentuu). | Kädet lumeen tai polviin. |
| 598,5–602,5 | KÄSI / KOSKETUS | Kädet roikkuvat jäykkinä lumen yläpuolella ilman kosketusta, 600,9 haamukuva. Käsikirjoituksen nousut 1 ja 2 (kämmenet polviin, käsi rinteeseen) eivät toteudu. | Kämmenet polviin työntöön, käsi rinteeseen vetoon. |
| 575,3–580,0 | KÄSI | Lähikäsi pysyy auki "stop"-kämmenenä kasvojen edessä ja kaukokäsi roikkuu taivutettuna, kumpikaan ei tue ja nouseminen hoituu vain jaloilla. 578,6 (fermaatti_032) käsi ei iske rinteeseen. | Käsi iskee rinteeseen tueksi. |
| 580,5–584,5 | LÄPI | Jalat katoavat lumen alle ilman jälkeä ja jalkojen yläpuolella ei ole lumikaulusta. | Lumikaulus reiden ympärille. |
| 609,7–614,7 | KOSKETUS | Kortti ei tule taskusta (cue 612,9). Käsi pysyy ylhäällä 614,7 asti. 614,9 leikkauksessa kortti on jo kädessä. | Käsi taskuun, kortti kädessä viimeiset 2 s. |
| 607,7–609,5 | KÄSI | Kädet roikkuvat suorina kyljillä kuin nuken. | Pehmeä heilunta. |
Kunnossa: alun siirtymä ulos saunasta (536,4), kahlaus 540–574, kallion reuna ja seisonta jalat maassa (605–614), lähikuva huudosta.

K18 PUUTALOKATU (614,87–672,7)
| s | laji | näkyy | pitäisi |
|---|---|---|---|
| 635,9–636,3 | KOSKETUS | T3-ovi sulkeutuu itsestään, kun hän on yli 1 m päässä. Lumi putoaa räystäältä 636,2 ennen kosketusta. Kämmen ojentuu ilmaan 636,1 (rako oveen noin 100 px). | Käsi ottaa oven kiinni tai kämmen osuu lehteen 0,15 s iskun jälkeen. |
| 657,2–660,2 | KOSKETUS | Kortti katoaa 657,4–657,6 rintaa vasten eikä ilmesty enää. 660–672 kumpikaan käsi ei pidä korttia, eikä taskuunpanoa näy. Hahmo painaa taskua vain askeleen myötä. | Kortti taskuun näkyvästi tai käteen, kun se on tulossa vielä esiin. |
| 646,8–650,0 | KÄSI | Kortti on suun ja leuan korkeudella (käsikirjoitus: rinnalle, "näyttää puhelimelta"). | Rinnan korkeus. |
| 660,2–662,6 | KÄSI / JÄRJESTYS | Nyrkki/kämmen kopauttaa postiluukkua ja ovea, mutta hän seisoo portaiden vasemmalla puolella maan tasolla, noin 1,5 m oven edestä, käsi ojossa. Askelma ja oven kynnys ovat yläpuolella. | Astu portaalle ovelle tai käsi ei ulotu. |
| 667,2–668,6 | KÄSI | Polvillaan hän kurottaa oveen käsi suorana viistosti ylös, olkapää ja kyynärpää eivät taitu. | Nojaa vartaloa tai käsi taittuu. |
| 662,8–667,0 | KÄSI | Kämmen tai molemmat kämmenet lumessa askelmalla (jälki näkyy). Hyvä, mutta sormet ovat suorina ja jäykkinä. | Sormet kevyesti koukussa. |
| 672,8 | LÄPI | Viimeisessä ruudussa porras muuttuu pinkkiksi (siirtymävalo) ja hahmon jalka jää kirkkaan palkin päälle. | Valo vain horisonttiin. |
Kunnossa: kävely kadulla 615–634 (askelvaihe ja varjo oikealla puolella), ikkunoiden syttyminen, lyhtypylväs ohitus (pylväs hahmon edessä oikein), portaiden laskeutuminen 645, vajoaminen ja pää käsiin 670–672.

### 8.19 LAATUCHECK K19, K20, K21 (vedos5a). Katsoin kaikki 5 fps -kontaktiarkit ja lähikuvat hahmon ympäriltä (5–15 fps). Työkuvat ovat kansiossa F:\code\Sibelius-Kullervo\runs\kortti\v5\lc\K19, \K20 ja \K21. Mitään projektin tiedostoa ei muutettu.

## K19 (672,7–711,0)
| Aika | Laji | Mitä näkyy | Miten pitäisi olla |
|---|---|---|---|
| 699,3–700,0 | KOSKETUS | Isku: nyrkki heilahtaa polvikorkeudelle tyhjään. Aitaa ei ole missään kuvassa. Lumipuuska ja pallot syntyvät nyrkin kohdalle tyhjästä. | Aidan yläriuha näkyviin, nyrkki osuu siihen. Lumi irtoaa aidasta. |
| 700,4–701,2 | KOSKETUS | Oven postiluukku aukeaa mustaksi ilman kosketusta, kun hahmo on jo ohittanut oven. | Luukun värähdys saa tulla vasta, kun aitaan on osuttu. Nyt se on viivästynyt ja irrallinen. |
| 692,7–698,6 | KÄSI | Leveässä asennossa lähikäsi on lanteella, kyynärpää ulos. Sama käsi on lanteella huudon lähikuvassa. | Käsikirjoitus (7.19 työlista 4) sanoo: ei kättä lanteella, nyrkit alhaalla ulkona. Ei korjattu. |
| 673,5–676,4 | KÄSI | Kämmenet ovat yhdessä leuan edessä ilmassa kuin rukouksessa. Käsi ei mene povitaskulle eikä laskeudu polville. | Toinen käsi povitaskulle, sitten polville (lyönti 1). |
| 677,4–681,4 | KÄSI | Nousussa kyynärvarret roikkuvat polvien edessä velttoina, ranteet lerpallaan. | Kädet työntävät polvista. |
| 705,8–709,8 | KÄSI | Kävelyssä lähikäsi on jäätynyt kehon taakse eikä heilu, vaikka jalat kävelevät. | Käsi heiluu vastakkain jalan kanssa. |
| 672,9–673,3 | LÄPI | Vaalea valonauha kulkee hahmon läpi, keho on läpikuultava. Kriitikko A:n löytö ei ole korjautunut. | Nauha hahmon taakse. |
| 676,6–677,4 ja 708,6–708,8 | JÄRJESTYS | Katon lumi on edelleen pinkkejä palloja (ei litteitä laattoja). Ne putoavat hahmon ja oven edestä ja hahmon käsivarren yli. Mikään ei kosketa niitä. | Litteät laatat, katon reunan takaa hahmon taakse. Pudotus iskuun sidottuna. |
| 696,2–698,6 | LÄPI | Lähikuvassa kasvojen poikki kulkee pystyviiva (saumavirhe). | Poista. |

Kunnossa: jalat maassa koko kohtauksen ajan, huudon ilme, askeleet ja askelten jäljet, hahmo on aina talon seinän ja portaiden edessä, kasvoilla olevat kädet alussa.

## K20 (711,0–721,9)
| Aika | Laji | Mitä näkyy | Miten pitäisi olla |
|---|---|---|---|
| 713,4–717,4 | KOSKETUS | Kämmenillä ei ole hiutaletta. Se ei laskeudu eikä putoa (`B_253`). Lumisadetta ei juuri näy. | Hiutale kämmenelle `fermaatti_049`:ssä ja putoamaan `B_253`:ssa. |
| 713,6–717,4 | KÄSI | Kädet ovat litteät, saman suuntaiset ja leveät, ranne ohut. Ne päällekkäin rinnan edessä, kämmenen suunta epäselvä. Kävellessä ne eivät heilu, vain yksi jäykkä asento. | Kaukokäsi 0,35 s myöhemmin. Kämmen selvästi ylös. Käsivarret rentoina mukana. |
| 720,2–721,0 | KÄSI | Istuutuminen kestää 0,8 s. Käsi ei mene portaan reunalle, kädet kulkevat suoraan polville. | Vähintään 1,5 s. Lähikäsi portaan reunalle (`pudotus_005`). |
| 721,0–721,9 | KÄSI | Istuessa käsi on suorana polven ohi ilmassa, kämmen ylös. Se ei lepää sylissä. | Kämmenet auki sylissä, käsi tuettuna reiteen. |
| 720,6–721,9 | JÄRJESTYS | Luukun levy on suoraan kasvojen takana. Pää on levyn edessä oikein, mutta levy näyttää naamiolta. Kasvojen eteen se ei mene. | Siirrä istumakohtaa tai kameraa niin, ettei levy tangeeraa kasvoja. |

Kunnossa: kävely portaille, jalat maassa, hahmo oven edessä ja portaiden päällä oikein, ilme, vihreä valo. Läpikulkuja ei näkynyt.

## K21 (721,9–774,2)
| Aika | Laji | Mitä näkyy | Miten pitäisi olla |
|---|---|---|---|
| 744,4–745,0 | KOSKETUS | Kaukokäsi menee oven pyöreälle nupille, ei luukulle. Luukku aukeaa mustaksi, ja kortti menee siihen. Käsi on litteä, jalan näköinen. | Käsi luukun läppään tai korttiin. Kämmen ovea vasten (lyönti 6). |
| 745,6–747,0 | JÄRJESTYS | Kaukokäsi on rinnan päällä. Hihan alku on rinnan keskellä eikä olkapäässä. Käsi menee ruumiin edestä. | Kaukokäsi lähtee olkapäästä ja on rungon takana. |
| 754,4–755,8 | KÄSI | Puhallus: toinen käsi on suulla, toinen ojentunut suoraan eteenpäin pään korkeudelle. Höyry nousee ojennetun käden päästä. | Molemmat kämmenet yhteen suun eteen (`subito_f_030`). |
| 726,8–727,6 | KÄSI | Lähikäden kyynärvarsi roikkuu pystysuoraan velttona. Kynä ilmestyy käteen tyhjästä (`727,6`). | Käsi taskulle ja kynä sieltä. |
| 738,2–739,4 | KOSKETUS | Kynä katoaa kädestä (`737,6` on vielä kädessä). Käsi roikkuu kynättä. | Kynä taskuun näkyvästi. |
| 721,9–725,4 | KÄSI | Kaukokäsi on suorana polven ohi ilmassa, kämmen ylös. | Kämmenet auki sylissä. |
| 731,5–734,7 | JÄRJESTYS | Lähikuvassa kasvot ja huivi täyttävät kuvan. Käsi ja kortti ovat kuvan ulkopuolella. Kirjoitus ei näy. Ei korjattu (työlista 3). | Rajaus alemmas, käsi ja kynä näkyviin. |
| 741,2–744,2 | KÄSI | Seisoessa kaukokäsi roikkuu jäykkänä, kämmen edessä, sormet auki. Sama jäykkä käsi näkyy 747,4–750. | Rento käsi kehon vieressä. |
| 727–731 | KÄSI | Kirjoituskäden sormet ovat nippu, joka näyttää liian monelta sormelta. | Kolme sormea kynässä. |
| 759,6–762,0 | KÄSI | Hahmo seisoo liikkumatta noin 2 s, kädet roikkuvat. | Hidas sormiliike tai katse (§6, ei yli 2 s ilman tekoa). |
| 769,5–770,0 | JÄRJESTYS | Tumma takki katoaa harmaan varaston tummaan oveen. Hahmoa ei erota. | Lähtöreitti vaaleaa vasten. |

Kunnossa: kortti otetaan povitaskusta (725,4–726,0, käsi menee takin sisään), kortti on polvella ja toinen käsi tukee sitä päältä kirjoittaessa, korttia pidetään luukun edessä ennen työntöä, lapsen ilmestyminen ja käden nosto, jalat maassa kävelyssä, loppufade. Läpikulkuja ei näkynyt.

Epävarmaa: hiutale polvella jätetty pois päätöksen mukaan (tuottajan kohta 407). K21:n kävelysuunta on oikealle.

## 9. Vedos 6: tuottajan linjaus (16.12.2026; SITOVA, VOITTAA §4, §6.3 ja §7 jos ne ovat ristiriidassa)
Toimeksianto: `tuotanto.md` P64 (Nikon palaute vedoksesta 5b) ja P65. Syy: Kullervo "tekee random juttuja": puuhia, joita litteä sivukuvanukke ei osaa, on yritetty korjata kolme vedosta. Nyt ne karsitaan, ja tilalle tulee vähemmän tekoja, jotka on mietitty loppuun ja jotka osuvat musiikkiin.

### 9.1 Mitä nukke tekee (koko elokuvan elevalikoima; muuta ei ole)
| laji | sallittu (rigin toiminto) | mistä musiikin asiasta se ajetaan |
|---|---|---|
| kulku | kävely, raskas kahlaus hangessa, lyhyt juoksu, pyöräily (`kavely`, `pyoraily`) | yksi askel tai poljinkierros per `iskut`-isku; askelpituus = kuljettu matka; paino ja kumaruus tasosta (`orkesteri_aanekkyys`) |
| lepo | seisoo (paino vaihtuu), istuu, polvi maassa, kyykky | asennon vaihto vain cuessa, vähintään 0,8 s |
| pää ja kasvot | pään kääntö, katse ylös ja alas, kaikki ilmeet, laulu, huuto | melodia (`melodia_f0`, `fraasi_alku`) ohjaa katsetta; ilme vaihtuu 0,5–0,8 s ennen tekoa |
| kädet | kortti taskusta ja taskuun (`korttiTaskuun`), tähystys, huuto, korva, kämmen ylös, puhallus, kädet levälle (kämmenet alas), nyrkit alhaalla, kämmen pintaan, kirves (K06), lämmittely kämmenet tulta päin (uusi rigiin) | yksi ele per fraasi tai cue; muuten kädet heiluvat kävelyn mukana eivätkä tee mitään |

**Kielletty (poistetaan kuvasta, ei korjata):** kahden käden näpertely (pyyhe, tukan pesu, tulitikut, lampun otto repusta, huivin sitominen, lumen heitto), nousu pyörän satulaan ja siltä pois kuvassa, 180 asteen kääntyminen kuvassa (hän kulkee samaan suuntaan tai suunta vaihtuu leikkauksessa), putoaminen ja kiipeäminen, kantaminen ja latominen lähikuvassa, soutu lähi- tai puolikuvassa, eleet ilmaan ilman kohdetta (huitominen, nyökkäys pizzicatoihin, käsi lanteella seisominen), **kurottelu polvilta tai istualtaan maahan, lattiaan tai penkille lantion taakse** (rigin käsi ei ylety: tulos on ryömintä, konttaus tai käsi selän takana; Niko P68). Esine tuodaan sen sijaan käden ulottuville: syliin, rinnan korkeudelle puun runkoon, istumapölkyn viereen. Etunoja enintään noin 15°; kädet aina kosketuksessa johonkin (reisi, polvi, esine) tai kyljillä. Jos teko vaatii kiellettyä, se tapahtuu leikkauksessa, esineen takana tai laajassa kuvassa, jossa hän on alle 12 % kuvan korkeudesta.

### 9.2 Musiikin tapahtuma kuuluu maisemalle (jokaisella lajilla pysyvä vastaanottaja)
| musiikissa | kuvassa (sama joka kohtauksessa, väri ja aine vuodenajan mukaan) |
|---|---|
| jousten nouseva ja laskeva linja | maaston ja veden ääriviiva: tie, rinne, kinos, aallonharja nousee ja laskee melodian mukana (`melodia_f0`, pehmeä) |
| jousten tremolo | värinä yhdessä aineessa: kaisla, heinä, lehti, liekki, pyry |
| lautaset (`lautaset`, mitataan) | yksi valon purkaus: auringonsillan kimallus leviää viuhkana, hanki välähtää harjanteella, revontulinauha leimahtaa; ei koko ruudun välähdystä |
| triangeli (`triangeli`, mitataan) | pienet terävät valopisteet: kimalle vedessä, huurre, tähdet, jääkiteet ilmassa; yksi piste per lyönti |
| pizzicatot, vuorottelevat (`pizz_vuoro`, mitataan) | kaksi vuorottelevaa paikkaa: rengas lähellä / rengas kaukana, pisara vasemmalla / oikealla; matala ja korkea ääni eri paikkaan |
| patarumpu ja matala isku | paino maassa: jää paukahtaa, lumi putoaa oksalta, hänen askeleensa |
| A-aksentti, subito | yksi tapahtuma yhdessä elementissä, joka kerta eri (ennallaan) |
| käyrätorvi | hänen äänensä: laulu, huuto, hengityksen höyry |
| puupuhallinsoolo | hänen kasvonsa: katse, ilme, pään kääntö |
Aallot ja kimallus piirretään vain veteen: eivät saarten, laiturin eivätkä jään päälle. Jäällä jousten liike on tuulen ajamaa lunta (K14, K15), ei aaltoja.

### 9.3 Kohtaukset: mitä muuttuu (muu säilyy)
- **K01.** Aaltoviivat ja kimallus eivät kulje saarten läpi (saari peittää veden).
- **K02.** Pyörä nojaa laiturin tolppaan koko ajan. Hän seisoo sen vieressä kortti kädessä ja katsoo veneen perään (pää seuraa venettä, klarinetti = katse); yksi tähystys; kortti povitaskuun (1c); `aksentti_A_002`: aalto lyö LAITURIN PÄÄHÄN vesirajassa ja roiske nousee siitä, hän hymyilee. Vasta lopussa molemmat kädet tankoon. Poistetaan: huitominen, repun ja pyörän räplääminen.
- **K03.** Alkaa leikkauksella: hän ajaa jo (ei taluttamista, ei satulaan nousua). Hidas poljenta alussa, `aksentti_A_003`: nousee polkemaan seisten. Tien korkeus kameran edessä seuraa jousten melodiaa (nousee kun linja nousee, laskee kun laskee; pehmeä, ei nykäystä). Kädet irti vain `korkea_askel_005`:n jaksossa, kämmenet alas. Loppu: jarruttaa, jää satulaan jalka maassa ja katsoo järvelle. Ei pyörältä nousua.
- **K04.** Hän istuu ikkunassa koko kohtauksen: kääntää kortin, nukahtaa, `aksentti_A_004` säpsähtää hereille, katsoo ulos. Ei nousua eikä kävelyä junassa. Pään liike inertialla (ei nykimistä). Loppu: laaja kuva, juna seisoo pienellä asemalla, heinä ja sähkölanka värisevät tremolosta.
- **K05.** Hän kävelee laiturin päähän, istuu penkille ja laulaa (torvi = laulu, lähikuva kasvoista). Ei kasvojen eikä tukan pesua, ei pyyhkeellä kuivaamista. `subito_p_001`: talon ikkunaan syttyy valo; pöydällä leipä ja taiteltu pyyhe; hän vaikenee, katsoo niitä, panee kämmenen pyyhkeen päälle ja hymyilee ujosti. Lopussa katse halkopinoon.
- **K06.** Hakkuu säilyy (pölkky halkeaa, varsi katkeaa). Pino: hän panee kämmenen pinoon ottaakseen halon, ja pino sortuu cuessa (hän koskee siihen). Vene vain LAAJASSA kuvassa: hän istuu veneessä ja soutaa, vene liikkuu vain vedosta (sysäys per veto, liuku hidastuu); airot ovat kiinteitä esineitä hankaimissa eivätkä muuta muotoaan. `aksentti_A_008`: hankain pettää ja airo jää kellumaan kokonaisena; `009–010`: toinen airo katkeaa kahdeksi palaksi, jotka kelluvat; `011–012`: vene ajelehtii tuulen mukana takaisin rantaan, hän istuu. Rannassa polvi maassa palojen ääressä. Ei kävelyä vedessä, ei lentäviä veneen osia.
- **K07.** Huuto alkaa siitä, mistä triangeli alkaa (mitattu cue). Porot: päät nousevat aksenteissa yksi kerrallaan, tokka liikkuu jousten mukana ja kävelee lopussa harjanteen yli (ei katoa). Yksi valolaikku tunturin kyljessä raskaan pilven alla, sammuu `pudotus_002`:ssa. Ei käsi lanteella seisomista: kortti esiin vasta lopussa.
- **K08.** Yksi valo: kuu. Kaikki varjot (hän, kivet, puut, kortti) lankeavat kuusta poispäin ja taipuvat rinteen mukaan. Kortti on koko ajan samankokoinen hahmoon nähden kuin muissa kohtauksissa. Pizzicatot kuuluvat kortille (hypähtää maassa), eivät hänen päälleen: ei nyökkäyksiä. Hän kulkee kortin perässä, polvistuu kerran ja ottaa sen lopussa.
- **K09.** Runko ei murru (musiikissa ei ole sitä vastaavaa tapahtumaa). Hän kulkee keilan kanssa, pysähtyy, kuuntelee (käsi korvalle), pöllö lähtee `aksentti_A_026`:ssa; lopussa lamppu himmenee. Lamppu on päässä alusta asti (ottoa ei näytetä).
- **K10.** Ei putoamista suonsilmään (pallo pois). Lankut reagoivat askeleeseen cueissa (keikahtaa, painuu, vesi nousee raosta); viimeisessä lankku painuu nilkkaa myöten ja hän astuu yli seuraavalle. Kädet levälle vain keikahduksissa, muuten kävelyn mukana.
- **K11.** Hän tulee kävellen kotiin päin, istuu penkille, nousee kun valot näkyvät, auto ajaa ohi (`aksentti_A_033`), pää seuraa autoa, hän jatkaa kävellen SAMAAN suuntaan. Ei kääntymistä.
- **K12.** Joutsenet oikeassa koossa (laulujoutsen noin 1,5 m; hän 1,8 m; kaukana pienempiä). Triangeli: kimallepisteet auringonsillassa, yksi per lyönti. Lautaset: kimallus leviää viuhkana auringonsillasta JA yksi joutsen nousee siivilleen samalla iskulla. Taivas lämmin persikka (C-duuri; ei punaista). Joutsenten ja auringon peilikuva vedessä.
- **K13.** Vuorottelevat pizzicatot näkyvät selvästi: matala ääni = rengas lähellä rantaa, korkea = rengas kauempana (kaksi paikkaa vuorotellen, renkaat isoja ja hitaita). Hiutale kämmenellä ja puhallus säilyvät.
- **K14.** Jäällä ei aaltoviivoja: jousten liike on tuulen ajamia lumijuovia jään pinnassa. Jään ja lumen sävyt siniseen ja roosaan, matala aurinko saaren männyn vieressä.
- **K15.** Raskas askel per isku, kumaruus kasvaa tason mukana. Yksi kaatuminen polvelle (`aksentti_A_044`) ja yksi nousu (`aksentti_A_045`), ei muuta polvi–seiso-vaihtelua. Vastarannan lämmin valo selvemmin.
- **K16.** Puuteline seisoo hangessa (jalat lumessa, kontaktivarjo, lunta päällä). Sisällä: hän on polvi maassa kiukaan luukun edessä, pesässä kytee. Torvi = hänen puhalluksensa pesään: liekki kasvaa fraasin mukana ja painuu fermaateissa (`fermaatti_029–031`). `ritardando_007`:n jälkeen tuli syttyy, valo kasvoille, ja hän lämmittelee KÄMMENET TULTA PÄIN. Ei tulitikkuja, ei halkojen latomista käsin, ei huivin räpläystä. Ikkunasta kultainen valo hangelle, savu piipusta. Lopussa hän astuu ulos.
- **K17.** Raskaat askeleet säilyvät ja niitä on koko nousu. Ei kyykkyä käsi otsalla myrskyssä, ei nyrkkiä koholla laella: `t13`:ssa tähystys kaupungin valoihin, sitten kortti esiin. Lautaset ja `aksentti_A_046–049`: lumilippa repeää eri kohdasta joka iskulla. Kädet eivät huido: kävelyn heilunta, kämmenet reittä kohti.
- **K18.** Kortin talo on AINOA pimeä: ei kynttilöitä, ei savua piipusta, portailla koskematon lumi, muissa taloissa valot, savu ja jäljet. Ovea ei suljeta hänen edestään: `aksentti_A_051` = lumi valuu pimeän talon räystäältä, kun hän pysähtyy sen eteen. Hän vertaa korttia taloon, nousee portaat, kämmen oveen (`aksentti_A_052`), ei vastausta; hiljaisuuksissa höyry pysähtyy; hän istuu portaalle. Postiluukku oikeassa koossa (noin 25 cm) oven keskellä vyötärön korkeudella. Jalat eivät liu'u: jokainen siirtymä on askel.
- **K19.** Ei lumen heittoa, ei nyrkkiä aitaan, ei vaaleanpunaisia palloja. Hän nousee portaalta hitaasti (augmentoitu teema), kävelee keskelle katua, seisoo leveästi nyrkit alhaalla kasvot ylös; huuto osan huipussa (mitattu `huiput`, fff). Joka aksentilla eri revontulinauha leimahtaa; lippu, lumi katolla ja liekit ennallaan.
- **K20, K21.** Ennallaan (hyväksytty perusta). K21: postiluukku samaa kokoa kuin K18:ssa.
- **Kaikki kohtaukset.** Nenä näkyy joka pään kulmassa (rigi). Maisemaan yksi parannus Nikon korteista (`docs/tutkimus/varit_kuvasto.md`, taulukko "Vertailu meidän kuviimme"): peilikuva tyynessä vedessä, etualan kehys, yksi valon tapahtuma, lumi sinistä ja roosaa.

### 9.4 Tarkennukset kriitikon arvion jälkeen (16.12.2026, tuottajan päätös; voittaa 9.3:n ja 6.0:n kohdan 5)
1. **Parit yhden kämmenen eleenä** (kahden käden ele on kielletty): K05 kämmen pyyhkeen päälle ↔ K21 kämmen postiluukulle samalla rytmillä. K06 kämmen pinoon ja pino sortuu ↔ K16 kämmen telineen pinoon ja pino PYSYY.
2. **K03:** ei seisten polkemista; `aksentti_A_003`:ssa etukeno ja poljenta nopeutuu. **K06:** hän ei ota halkoa, vaan painaa kämmenen pinoon. **K16:** pesään puhaltaessa pää kumartuu luukun viereen, kädet polvilla; puhallus näkyy liekissä.
3. **Kädet levälle vain laajassa kuvassa** (hahmo alle noin 25 % kuvan korkeudesta): K03, K10, K12. Lähi- ja puolikuvassa kädet ovat kyljillä. K12:n lähikuvan levitetyt kädet pois.
4. **K08:** ei korkeaa polvennostoa; tavallinen askel. **K19:** leveä asento on PYSTY: jalat lähes suorina, rinta ylhäällä, hartiat alhaalla, nyrkit kyljillä; ei kumaraa polvet koukussa -asentoa. Nousu portaalta vähintään 1,2 s.
5. **K09:** keilassa ei saa olla lähteetöntä valopalloa; pöllö on tunnistettava lintu (siivet, silmät), ei valkoinen kiekko. K09:ssä hän koskee yhteen runkoon kämmenellä ennen kuuntelua, ja `aksentti_A_026`:ssa pöllön lähtö pudottaa lunta tai neulasia oksalta (puu vastaa, ei hajoa).
6. **Ei tyhjiä hetkiä** (yli 4 s): K04 herättyään kämmen ikkunalasiin; K07 huudon jälkeen käsi korvalle kaikua kohti; K11 penkillä yksi tähystys tielle; K18 portaalla katse korttiin ja taloon vuorotellen melodian mukaan; K19 pää nousee ja ilme vaihtuu ennen jokaista huippua.
7. **K12:n lautaset:** vastaanottaja on kimallusviuhka auringonsillassa. Joutsenten nousu kuuluu A-aksenteille (`aksentti_A_034–038`), kuten ennen.
8. **Lyömäsoittimet ja pizzicatot kohtauksittain** kirjataan tähän, kun mittaus (`triangeli`, `lautaset`, `pizz_vuoro` tiedostossa `annotations/tapahtumat_kullervo1.json`) on valmis: jokainen mitattu lyönti saa nimetyn vastaanottajan, ja lyönti ilman vastaanottajaa on vika.

### 9.5 Mitatut lyömäsoittimet ja pizzicatot: vastaanottajat (16.12.2026; data `annotations/tapahtumat_kullervo1.json` avaimet `triangeli`, `lautaset`, `pizz_vuoro`; ajo `analysis/soittimet_rytmi.py kullervo1 --lyomat`)
| mitattu | aika | kohtaus | vastaanottaja kuvassa |
|---|---|---|---|
| triangeli, jakso + 3 lyöntiä | 180,5–189,8 s | K07 | HUUTO alkaa jakson alusta (Nikon ehdotus); lyönnit = auringon kimalle vaivaiskoivun lehdissä, yksi välähdys per lyönti |
| triangeli, 28 lyöntiä n. 0,6 s välein | 270,7–292,7 s | K10 | yksi vesipisara tai kimalle per lyönti suon lampareissa hänen edellään (pieni terävä valopiste, rengas) |
| triangeli, tremolo + 2 lyöntiä | 344,0–352,6 s | K12 | kimallepisteet auringonsillassa värisevät koko jakson, lyönnit kirkkaampina |
| lautaset | 373,43 s | K12 | kimallusviuhka leviää auringonsillasta koko lammen yli |
| lautaset | 388,06 s | K12→K13 | aurinko murtautuu pilvestä (`aksentti_A_039`), valo leviää hangelle |
| lautaset | 467,46 s | K15 | jää paukahtaa: valkoinen säröviuhka lähtee hänen jalkansa alta (`aksentti_A_044`) |
| lautaset | 604,67 s | K17 | suurin lumilippa repeää ja lumipöly välähtää valossa (`aksentti_A_049`; Niko: osui oikein) |
| pizzicatot A (iskulla) / B (iskujen välissä) | 393,1–419,2 s | K13 (loppu K14) | A = rengas veteen lähellä rantaa, B = rengas kauempana; selvä vuorottelu 397,4–405,4 s |
Epävarmaa (ei käytetä ennen kuuntelua): mahdollinen pehmeä lautanen 356,2 s; koodan 675–720 s tutti-iskuja ei voi erottaa lautasista tällä mittauksella. Pizzicaton luokka on vaihe (iskulla / välissä), ei rekisteri.

### 9.6 Postikortit, soitinkanavat ja P69-korjaukset (16.12.2026; ohjaaja -> kriitikko -> tuottajan päätös; Niko P66, P67, P72, P75, P76)
**Korttiaiheet taustaan** (aihe ja valo korteista, väri tyylioppaasta; ei hahmon eikä esineen päälle; SÄILYY-kohdat ennallaan). Rakennetaan ensin ★:
- ★ K03 (kortti 10): tie kahden järven välissä, pilvien peilikuva molemmin puolin; peili `melodia_f0`, metsä aukeaa `aksentti_B_016`. Etualan mänty vain, jos ei peitä häntä.
- ★ K12 (21, 19): joutsenet tummaa metsänrajaa vasten, kaksi vaaraa ilmaperspektiivinä (tyylioppaan sinet), taivas persikka; `tasanne_ff_002`, `aksentti_A_034–038`.
- ★ K15 (13): lumikuormainen tykkykuusi kehyksenä reunassa (ei hänen päällään), vastarannan okra mökki; lunta putoaa `aksentti_A_043`, ikkuna `paateema_hyppy_4`.
- ★ K18 (14–16): talot porrastettuina rinteessä, savu kaikista piipuista paitsi kortin talosta; `aksentti_A_050`, `aksentti_B_210–219`, savu seisoo `subito_p_012`. Mittakaava: seinä ≈ 1,7 × hänen pituutensa.
- ★ K19 (4): revontulet kaarevina S-nauhoina; joka iskulla `aksentti_A_054–070` eri nauha (9.3).
- Muut: K01 (19), K02 (2), K04 usva (9), K05 kalliosaari (6), K07 aamusumu ja ruska (1, 9), K08 (1), K13 reunajää (11, 12), K14 matala aurinko (12), K16 riukuaita (15, 17), K20 nauha kellanvihreäksi (4), K21 kynttilä-ikkuna ja lumi räystäällä (17). K06, K09, K10, K11, K17: ei korttiaihetta.

**Soitinkanavat: pysyvä kuvavastine koko elokuvan läpi** (`build/kullervo1/soitin`; voimakkuus määränä, tiheytenä tai laajuutena inertialla, ei iskuina; tyyliopas r. 33 ja 9.2):
jouset_arco = maa: tuulivanat ja aallot, isot ja hitaat · jouset_pizz = rengas veteen (A lähelle, B kauas) · puupuhaltimet = hän: katse ja pää (linnut vain joutsenkohtauksessa) · kayratorvet = hänen äänensä ja hengityshöyry, kaiku · muut_vasket = etualan massa (kivi tai runko alareunassa) painuu ja nousee · patarummut = lumi putoaa oksalta tai jää paukahtaa, yksi elementti per isku · rytmi_tiheys = räntä, lumisade, pyry: hiutaleiden tiheys · rytmi_trioli = kolmen kaislan tai lumipyörteen aalto harjanteella, yksi ryhmä per triolifraasi · rytmi_ostinato = kaislan ja aallon vuorottelu, poljinkierros · rytmi_vaihto = kaukaisten harjujen sumun paksuus (harjanteet häipyvät ja tulevat esiin).

**P69-korjaukset:**
- K21 lapsi (Niko P76): **tumma siluetti** kynttilän valoa vasten, ei kasvoja. Ilmestyy `cresc_aalto_058`. Kämmen nousee kerran hitaasti lasille `aksentti_B_258` (1,4 s) ja jää. Ei heilutusta. Ikkuna jää palamaan.
- K05 pyyhe: **poistetaan** (kahdesti epäonnistunut esine; ohjaajan varavaihtoehto, kriitikko). Kädet polvilla fermaatissa (9.1: ei kurottelua). 9.4:n ottoelepari K05↔K21 jää pois.
- K11: bussi ajaa vasemmalta oikealle ja jättää hänet (6.3 r. 367, 9.3). Hän ei ojenna kättä bussille. Pää seuraa bussia `aksentti_A_033`:ssa. 6.0:n "vasemmalle" on virhe.
- K07 porot: laiduntavat pää alhaalla. `aksentti_A_015/016/017` nostavat kukin yhden poron pään 0,8–1,2 s, pää ylhäällä vähintään 2 s, keho paikallaan. Tokka kulkee tasaisesti jousten linjalla inertialla. Ei hyppyä eikä aaltoa.
