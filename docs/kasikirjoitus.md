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
