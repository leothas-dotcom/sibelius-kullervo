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
