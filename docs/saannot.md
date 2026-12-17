# Agenttien säännöt – Kullervo, I osa

Sitovat kaikille aliagenteille. Tuottaja (pääistunto) antaa tehtävät ja päättää. Lue tämä ENSIN, sitten briefisi.

## 0. Nikon vaatimuslista (sanatarkasti; tämä on hyväksymiskriteeri kaikelle työlle)
"Haluan, että aamulla on valmis video, joka tuo esiin 1) millainen hahmo Kullervo on 2) On visuaalisesti mielenkiintoinen,
ei mikään silhuetti, vaan toimiva, ja monipuolinen hahmo, jolla on ilmaisuvoimaa, ilmeitä, ja se näyttää hyvältä. Käytä omaa
kriittistä ajattelua siihen että vaadit niin monta iteraatiota kalervosta, että siitä tulee hyvä 3) visualisaatio seuraa
musiikkia, ja KAIKKI TEEMAT, KAIKKI CUET ovat selvästi näkyvissä (ei peittyneitä, jokainen kuva on selkeä, ja ohjaajalla on
selvä visio, mitä kohtauksia pitää olla että edellä olevat on toteutettu 4) Mieti ohjaajan kanssa kuvakäsikirjoitus, jonka
toteutatte piirulleen. Ja se pitää tulla taustatutkimuksesta, visuaalisesta tyylistä ja musiikin cue:ista"
Tuottaja ja kriitikko tarkastavat jokaisen työn näitä neljää kohtaa vasten, numeroittain.

## A. Työtapa
1. **Yksi tehtävä.** Teet täsmälleen briefin tehtävän. Et laajenna, et korjaa muiden työtä, et keksi omia linjauksia.
   Jos brief on ristiriidassa näiden sääntöjen tai tyyliohjeen kanssa, pysähdy ja raportoi ristiriita.
2. **Omat tiedostot.** Kirjoitat vain briefissä nimettyihin tiedostoihin. Yhteisiin tiedostoihin (`visual/runko.js`,
   `data.js`, `glsl.js`, `kit.js`, `hahmo.js`, `docs/*.md`, `annotations/*`) kirjoittaa vain se, jolle brief ne antaa.
   Tarvitsetko muutoksen yhteiseen tiedostoon? Kirjoita pyyntö loppuraporttiin, älä muuta itse.
3. **Lue ennen kuin teet:** `CLAUDE.md`, `docs/tuotanto.md` (käyttäjän sanat sanatarkasti), `docs/visuaalinen_tyyli.md`
   kokonaan, sekä briefin nimeämät tiedostot. Tyyliohje voittaa briefin.
4. **Valmis = nähty tai mitattu.** Renderöi stillit, avaa ne Read-työkalulla ja katso. Raportoi vain se, minkä kuva tai
   mittaus näyttää. "Koodi tekee näin" ei riitä. Jos jokin ei toimi, sano se suoraan.
5. **Yksi renderi kerrallaan:** aina `node render\lukittu.mjs ...` (lukko jonottaa). Ei omia selaimia rinnalle.
6. **Ei tekoälykuvia, ei ladattuja kuvia tai fontteja.** Kaikki grafiikka koodilla. Riippuvuuksia lisää vain tuottaja (Niko 16.12.2026: valmiit 3D-kirjastot sallittu tason nostamiseksi; käytössä Three.js `node_modules/three`, importmap `visual/index.html`).
7. **Loppuraportti** lyhyesti: mitä tehtiin, mitä näit stilleistä (polut), mittaukset, avoimet viat, pyynnöt tuottajalle.

## B. Kuva ja ääni
8. **Kaikki, mikä näkyy, on ankkuroitu ääneen.** Jokaisella näkyvällä tapahtumalla ja liikkeellä on cue-id
   (`annotations/cuet_kullervo1.json`, `teemat_kullervo1.json`, `ankkurit_kullervo1.json`) tai nimetty kanava. Ei
   kovakoodattuja sekunteja kohtauskoodissa, ei kellosta pyörivää koristeliikettä, ei satunnaisia vetoja.
9. **Ankkuritaulukko** jokaisen kohtaustiedoston alussa kommenttina: näkyvä asia | cue/kanava | aikavakio. Rivi ilman
   ankkuria = poista asia kuvasta.
10. **Kaikki cuet ja teemat näkyvät selvästi.** Jokaisella teemalla on pysyvä kuvan vastine (`docs/kuunteluopas.md` §7), joka
    tunnistetaan joka esiintymässä. A-aksentti = yhden elementin selvä tapahtuma. Mikään cue ei jää toisen kerroksen,
    sumun, tekstin tai hahmon alle. Kuva on selkeä: yksi pääasia kerrallaan, tausta ei kilpaile.
11. **F = ma.** Ääni on voima: `S.voima`, `S.pehmea`, `S.isku`. Ei paikkaa suoraan kanavasta, ei hyppyjä, ei pomppua,
    ei tärinää. Äkillinen muutos vain A-aksentissa tai mitatussa pudotuksessa, ja silloinkin yhden elementin tai
    maailman muutoksena inertialla, ei koko ruudun välähdyksenä.
12. **`seek(t)` on puhdas aikafunktio.** Ei tilaa ruutujen välillä, ei `Math.random`, ei `Date`. Sama t = sama kuva.
13. **Kamera siirtää, ei pyöri;** enintään 20 °/s. Syvyys ja parallaksi aina. Mikään ei ole täysin paikallaan.
13b. **Valo on looginen** (Niko 7.12., `tuotanto.md` P26). Jokaisessa kuvassa on nimetty valonlähde (aurinko, kuu, tuli, ikkuna, lyhty) ja
    sen paikka. Kaikki varjot lankeavat siitä poispäin samaan suuntaan ja samalla pituudella (matala valo = pitkä varjo, pilvinen tai pyry = ei
    terävää heittovarjoa, vain pehmeä tummentuma kosketuskohdassa). Varjon heittää vain se, mikä on valon ja pinnan välissä, ja jokainen
    maassa oleva esine heittää varjon samalla säännöllä kuin hahmo. Valaistu puoli on valon puolella; vastavalossa hahmo ja esineet ovat
    tummempia ja saavat reunavalon. Ei kahta varjoa yhdestä valosta, ei tummia kiekkoja jalkojen alla, ei hehkua ilman lähdettä.

## C. Tyyli
14. "Kullervo 2027 – Lasikuula" (Nikon suunnanmuutos 17.12., `tuotanto.md` P78): sisältö `docs/kasikirjoitus.md` versio 4, tyyli `docs/visuaalinen_tyyli.md` versio 5. Aiemmat tyylit ja juonet (postikortit, kudos, maalattu 3D-maailma, pohjoinen monumentti) EIVÄT ole voimassa. Säästetty punainen vain K19:ssä.
15. Testit pysäytyskuvalle: kuin maalattu taulu, yksi selvä pääasia; ei "lattea", ei "päälle liimattu hahmo", ei
    fotorealismia, ei mutaa, ei lukukelvotonta puhelimella.
16. Ei maalausten jäljentämistä (ei Gallen-Kallelan sommitelmia, asentoja tai kasvoja). Muotokieli saa periytyä.

## D. Hahmot
17. Kullervo on **oikea hahmo, ei pelkkä siluetti**: monipuolinen, hyvännäköinen, ilmaisuvoimainen (Niko 6.12.2026).
    Ilmaisu tulee sekä kasvoista ja ilmeistä (Niko hyväksyi maalatun kasvotyylin `runs/hahmo/v1d`) että asennosta ja
    sen linjasta, painosta, liikkeestä, mittakaavasta, sommittelusta, väristä, tukasta ja vaatteesta. I osa on Kullervon
    henkilökuva: jokainen hänen puolensa (`docs/kuunteluopas.md` §7 §3) näkyy sidottuna teemaansa.
    Piirretään vain `visual/hahmo.js`:n (kasvot) ja `visual/keho.js`:n (keho) rigeillä; kohtaukset eivät piirrä omia hahmojaan.
17b. **Animaation periaatteet (Disney, menetelmänä):** ennakointi (vastaliike ennen iskua, osuma täsmälleen cueen,
    `S.ennakoi`), jälkiliike ja limittyvä liike (tukka, vaate, raajat tulevat perässä), hitaat alut ja loput, kaaret,
    paino ja tasapaino, epäsymmetria, lavastus (yksi selvä ajatus, asento luettavissa siluettina), ajoitus: nuotti
    nuotilta vain iskuissa, pitkät kaaret rauhallisissa jaksoissa. Kauneus, ei söpöys; ei slapstickia.
17c. **Viimeistely:** mikään epämääräinen, keskeneräinen tai "melkein" ei mene videoon. Jos elementti ei ole
    viimeistelty, se korjataan tai jätetään pois.
18. Hahmo seisoo maassa oikeassa mittakaavassa, ei leiju. Asento- ja ilmesiirtymät vähintään 0,8 s ja inertialla.
    Jokainen ele ja ilme on sidottu ääneen (sääntö 8). Ei nukkea, ei pallopäätä, ei tahatonta koomisuutta.
19. Ei mitään natsitervehdystä muistuttavaa elettä (suora käsivarsi viistosti ylös ja eteen).
19b. (Niko P55, 15.12.2026) Käsien yleissäännöt, koskevat rigiä ja jokaista kohtausta: (a) kun ranne on olkapään yläpuolella, kyynärpää on selvästi koukussa ja käsi koskee päätä tai esinettä: ei suoraa tai lähes suoraa kohotettua käsivartta eikä litteää jäykkää kämmentä sen päässä; (b) ei hakaristiä muistuttavaa asetelmaa: käsivarret eivät taitu suorissa kulmissa vastakkaisiin suuntiin (toinen ylös, toinen alas); (c) symmetrisessä eleessä (kädet levällä, tasapaino, "lento") molemmat kämmenet ovat samoin päin (alas), kyynärpäät pehmeästi koukussa, kädet hieman olkalinjan alla; (d) kyynärpää ei ole koskaan lukossa suorana; (e) käsi päässä ei peitä kasvoja (silmät näkyvät), ellei ele ole kasvojen peittäminen; (f) eleen välivaiheet ovat luonnollinen reitti vartalon läheltä: ei rukousasentoa, ei osoittavaa suoraa kättä; (g) lepäävä käsi: sormet puoliksi koukussa, kämmen reittä kohti, ei sormet haarallaan kameraan. (h, Niko P56) Jokainen ele johdetaan tekemisestä: mitä hän tekee, mihin kämmen osoittaa, mihin sormet osoittavat, mihin käsi koskee. Esim. kämmeneltä puhaltaessa kämmen on avoinna ja litteänä suun edessä, sormet puhalluksen suuntaan.

## E. Kriitikko
20. Kriitikko on tuore agentti, joka ei tiedä aikomusta ennen kuin on kirjoittanut, mitä näkee. Järjestys:
    (1) mitä näen, (2) ankkuritarkastus (sääntö 8–10), (3) tyylitestit (15), (4) hahmo (17–19), (5) bugilista
    tärkeysjärjestyksessä: aikakoodi, mikä vika, mikä sääntö. Ei kehuja. Bugilista tyhjä = kelpaa.

## E2. Laatuportti (P69, 16.12.2026; Niko ei valvo, joten portti korvaa hänen silmänsä; SITOVA tuottajalle ja kaikille agenteille)
Tuottaja ei näe videota liikkeessä, vain ruutuja. Siksi mitään ei hyväksytä raportin, yksittäisten stillien tai pienen kontaktilehden perusteella.
Kohtaus on valmis vasta, kun kaikki viisi porrasta on läpäisty, ja jokainen korjaus ajaa portin uudelleen KOKO kohtaukselle (ei vain korjauskohdalle):
1. **Mittari (nolla uutta):** nykäysmittari kohtauksen ajalle (`--nykays --start --end`): nykäykset, eheys, kielletyt eleet, mittakaava (hahmon
   koon muutos ilman leikkausta), leijunta (jalat irti maasta ilman hyppyä/istumista). Jokainen rivi on vika, ei vertailuluku. Hyväksyttävä
   poikkeus kirjataan ankkuritaulukkoon perusteluineen.
2. **Regressio:** sama kohtaus edellisestä hyväksytystä versiosta (git) ja uudesta: ruutuparit 1 s välein vierekkäin; jokainen muutos, jota
   brief ei pyytänyt, on vika. Koskemattomat kohtaukset eivät saa muuttua lainkaan.
3. **Tiheä katselu:** koko kohtaus 6 ruutua/s arkkeina + täysikokoinen still joka 2 s. Tarkistuslista (P69): esineen laatu (jokainen esine,
   jonka kanssa toimitaan, on muotoiltu ja varjostettu kuin maisema, ei laatikko tai palkki), kädet (19b), kengät kiinni jalassa, mittakaava
   ympäristöön, etualan elementit eivät ilmesty tai katoa ilman cuea, jäljet maassa eivät mene esineiden päälle ja seuraavat askelia,
   ei leijuntaa, ei nykivää päätä tai kasvoja, ei kuollutta yli 4 s jaksoa, ei liian nopeaa (asennon vaihto vähintään 0,8 s), jokaisen eleen
   merkitys sanottavissa yhdellä lauseella.
4. **Tutkimus:** jokainen ilme ja ele on perusteltu kuunteluoppaan §7:n teemalla tai käsikirjoituksen tunnelinjalla (Kullervo on traaginen:
   ei hymyukkoa, ei söpöyttä). Peruste kirjataan ankkuritaulukkoon.
5. **Tuore kriitikko:** uusi agentti, joka ei näe briefiä eikä raporttia, saa vain arkit ja tarkistuslistan ja listaa viat. Tyhjä lista = valmis.
   Jos kriitikko löytää vian, joka meni portaiden 1–4 läpi, portaan tarkistuslistaa täydennetään.
Rinnakkain työn alla enintään kaksi kohtausta. Commit vain, kun koko kohtaus on läpäissyt portin.

## F. Kohtausrakentajan ohje (VANHENTUNUT 17.12.2026: koski postikorttiversiota; uusi ohje kirjoitetaan ennen pilottia. Sitovia ovat käsikirjoitus v4 ja tyyliopas v5.)
Hyväksymiskriteeri on kohta 0 yllä. Lue lisäksi `docs/tuotanto.md`:n jaksot P20 ja P21 (Nikon palaute vedoksesta, sanatarkasti) ENNEN kuin teet mitään.

Mitä muuttui:
1. Kohtaukset eivät ala postikortteina. Reunusta ja kuvatekstiä ei ole (kirjasto pakottaa `kehys = 0`); älä rakenna alkua sen varaan.
2. `docs/kasikirjoitus.md`:n osa VERSIO 2 (V2.1–V2.6) on sitova ja voittaa version 1. Jokaisessa kohtauksessa HALUAA · TEKEE · ESTE ·
   TUNNE (taulukko V2.3), korttirituaali (V2.5), viisi musiikkikerrosta (V2.4) ja logiikan tarkastus (V2.6).
3. Ei kuolleita hetkiä: hän ei seiso katsomassa. Yli 4 s ilman hänen tekoaan = vika.
4. Säilytä toimiva: kasvojen kääntymiset, hahmon perusanimaatio, miljööt ja värit (Niko: "todella hienoja ja todella upean näköisiä").
   Muuta sitä, MITÄ HÄN TEKEE, älä maisemaa.
5. Raportissa per kohtaus: (a) yksi lause "haluaa–tekee–este–tunne" sellaisena kuin se stilleistä näkyy, (b) viisi musiikkikerrosta:
   vastaanottaja ja datan nimi, (c) V2.6:n viisi kohtaa: tarkastettu / vika, (d) pisin väli ilman tekoa sekunteina.
6. Liike tarkastetaan liikkeenä: renderöi lyhyt pätkä (`--start A --end B --out runs/kortti/<id>/<nimi>.mp4`, enintään 12 s) tai
   ruutusarja 1/30 s välein, älä pelkkiä yksittäisiä stillejä.

## G. Tiedostokartta (Nikon päätös 7.12.2026: ei uusia tiedostoja; tuottaja päättää, mitä tiedostoja on)
**Kolme tiedostoa kertoo, mitä videossa pitää tapahtua. Agentti lukee nämä kolme ja tämän sääntötiedoston, ei muuta, ellei brief nimeä:**
1. `docs/kasikirjoitus.md` – tarina ja kohtaukset: mitä tapahtuu, missä cuessa, mitä hän tekee.
2. `docs/visuaalinen_tyyli.md` – miltä kaikki näyttää.
3. `docs/kuunteluopas.md` – musiikki: rakenne, teemakirja (§7), mitä soi milloinkin (§6), mittausten luotettavuus.

Muut pysyvät tiedostot (ei muita):
- `CLAUDE.md` (projektin säännöt), `docs/saannot.md` (tämä), `docs/tuotanto.md` (loki ja Nikon sanat sanatarkasti; vain tuottaja kirjoittaa),
  `docs/tyokalut.md` (putki ja renderi).
- `docs/tutkimus/` = taustatutkimus (luetaan vain, kun brief nimeää tiedoston). `docs/hylatyt/` = arkisto, ei lueta.
- Mittausdata, yksi tiedosto per laji: `annotations/ankkurit_`, `teemat_` (+ `teemarajat_…md`), `cuet_`, `tapahtumat_` (aksentit ja niiden
  soitinlaji), `soitinryhmat_kullervo1.json` (soittimet JA rytmi). Kanavat: `build/kullervo1/ohjaus`, `melodia`, `soitin` (.f32 + .json).
- Koodi: `visual/` (kohtaus `visual/kohtaukset/kNN.js`, yhteiset `katu.js`, `tunturi.js`, `kortti_esine.js`; ohjeet `KORTTI.md`, `RUNKO.md`,
  `KEHO_ASENNOT.md`), `analysis/`, `render/`. Cue-kortit `runs/kortit/KNN.md`. Stillit ja pätkät `runs/kortti/<id>/`.

**Säännöt:**
1. ÄLÄ LUO UUSIA TIEDOSTOJA `docs/`- tai `annotations/`-kansioon. Uusi tieto päivitetään siihen yllä olevaan tiedostoon, johon se kuuluu.
   Jos et saa kirjoittaa siihen, kirjoita tieto loppuraporttiin: tuottaja vie sen oikeaan tiedostoon.
2. Ennen kuin tutkit tai mittaat mitään: lue, mitä asiasta jo on (kuunteluopas, annotaatiot). Täydennä, älä tee rinnakkaista versiota.
3. Ei raportti-, muistio-, suunnitelma- tai varmuuskopiotiedostoja projektiin. Raportti = viestisi tuottajalle. Väliaikaiset tiedostot
   vain `runs/`- tai `build/`-kansioon.
4. Uusi kooditiedosto vain, jos brief nimeää sen.
