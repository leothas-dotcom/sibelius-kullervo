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
0. **Kritiikki ei ole kielto** (Niko 22.12.2026). Se koskee sitä toteutusta, jonka hän näki, ei asiaa ikuisesti. **Sääntöä saa rikkoa harkitusti, jos se on tyylin mukaista.**
   Rikkomus kirjoitetaan käsikirjoitukseen: mikä sääntö, missä kohtauksessa ja miksi. Tekijänoikeus, tietoturva ja se, että vain Niko hyväksyy tarinan, pysyvät ehdottomina.
0b. **Tarinan testi:** koekatsoja saa vain sen, mitä ruudulla näkyy: ei nimiä, syitä, tunteita eikä taustaa. Jos ydin ei välity siitä, kohtaus ei kelpaa (Niko 22.12.2026: "kun joku lukee ton tekstin, niin voi ymmärtää ... ei välity siitä videosta").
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
8. **Kaikki, mikä näkyy, on ankkuroitu ääneen.** Jokaisella näkyvällä tapahtumalla on kuunteluoppaan ankkuri (nimi `docs/kuunteluopas.md`, aika
   `annotations/ajat_kullervo1.json`). Jos ankkuria ei ole, käytetään cue-id:tä (`cuet_kullervo1.json`); jatkuvalla liikkeellä on nimetty kanava. Ei
   kovakoodattuja sekunteja kohtauskoodissa, ei kellosta pyörivää koristeliikettä, ei satunnaisia vetoja.
9. **Ankkuritaulukko** jokaisen kohtaustiedoston alussa kommenttina: näkyvä asia | cue/kanava | aikavakio. Rivi ilman
   ankkuria = poista asia kuvasta.
10. **Kaikki cuet ja teemat näkyvät selvästi.** Jokaisella teemalla (`docs/kuunteluopas.md` luku 3) on käsikirjoituksessa pysyvä kuvan vastine, joka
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
14. Tyyli: `docs/visuaalinen_tyyli.md` versio 7 (luonnos 22.12.2026), sisältö: `docs/kasikirjoitus.md` (v21 "Uudenvuodenilta"; Niko pyysi 22.12.2026 koekuvat joka kohtauksesta, ei vielä elokuvaa). Aiemmat tyylit (Sisäkkäin, Lasikuula, postikortit, kudos, monumentti) eivät ole voimassa. Musiikin iskut: tyyliohjeen luku 4. Punainen säästetään huippuun 11:12,7.
15. Testit pysäytyskuvalle: kuin maalattu taulu, yksi selvä pääasia; ei "lattea", ei "päälle liimattu hahmo", ei
    fotorealismia, ei mutaa, ei lukukelvotonta puhelimella.
16. Ei maalausten jäljentämistä (ei Gallen-Kallelan sommitelmia, asentoja tai kasvoja). Muotokieli saa periytyä.

## D. Hahmot
16b. **Kullervo on ainoa hahmo** (Niko 22.12.2026, kahdesti). **Poikkeus (Niko 22.12.2026 yö):** juhlijat saavat olla talon takarannassa mustina siluetteina tulta vasten; varjot lankeavat heistä itsestään, ei puista. Ei muita ihmisiä, ei edes kaukana; ei eläimiä, joilla on rooli; ei ihmisiä valokuvassa,
    ruudulla tai peilissä. Koskee myös käsikirjoitusta. **Joutsenet saavat olla mukana** (Niko 22.12.2026): parvena, osana maisemaa, ei nimettynä ystävänä eikä komiikkana.
17. Kullervo on **oikea hahmo, ei pelkkä siluetti**: monipuolinen, hyvännäköinen, ilmaisuvoimainen (Niko 6.12.2026).
    Ilmaisu tulee sekä kasvoista ja ilmeistä (Niko hyväksyi maalatun kasvotyylin `runs/hahmo/v1d`) että asennosta ja
    sen linjasta, painosta, liikkeestä, mittakaavasta, sommittelusta, väristä, tukasta ja vaatteesta. I osa on Kullervon
    henkilökuva: jokainen hänen puolensa (`docs/hylatyt/kuunteluopas_v1.md` luku 7, taulukko 3) näkyy sidottuna teemaansa.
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

## E. Kriitikko (uusi tehtävä, Niko 22.12.2026)
20. **Kriitikko vertaa toteutusta käsikirjoitukseen. Se ei ehdota ideoita, ei arvioi tarinaa eikä suunnittele korjauksia.** ("Kriitikon tehtävä on katsoa, että toteutuuko
    se käsikirjoituksen toivoma efekti siinä toteutuksessa.") Se käynnistetään vasta, kun on valmista kuvaa. Käsikirjoituksen arvioivat tuottaja ja ohjaaja.
20a. **Järjestys:** (1) lue kohtaus käsikirjoituksesta (`docs/kasikirjoitus.md`) ja säännöt iskuille (`docs/visuaalinen_tyyli.md` §4), (2) avaa ruudut joka rivin ajalta: juuri ennen,
    iskulla, 0,2 s, 0,5 s ja 1 s sen jälkeen, (3) anna joka riville yksi tuomio.
20b. **Tuomiot:** `NÄKYY` · `HEIKKO` (tapahtuu, mutta katsoja ei huomaa) · `PEITOSSA` (jokin on edessä: mikä) · `PUUTTUU` · `VÄÄRÄSSÄ KOHDASSA` (montako ruutua) · `LIIKAA` (vie huomion
    pääasialta, koominen tai levoton) · `YLIMÄÄRÄINEN` (kuvassa tapahtuu jotain, mitä käsikirjoituksessa ei ole).
20c. **Raportti:** taulukko: aika, käsikirjoituksen rivi, tuomio, mitä kuvassa näkyy (yksi lause), ruudun polku. Ei korjausehdotuksia. Tuottaja päättää, mitä tehdään.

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
5. **Tuore kriitikko** (osa E): uusi agentti, joka ei näe rakentajan raporttia, vertaa kuvaa käsikirjoitukseen rivi riviltä. Valmis = joka rivi `NÄKYY`, ei yhtään `LIIKAA` tai `YLIMÄÄRÄINEN`.
   Jos kriitikko löytää vian, joka meni portaiden 1–4 läpi, portaan tarkistuslistaa täydennetään.
Rinnakkain työn alla enintään kaksi kohtausta. Commit vain, kun koko kohtaus on läpäissyt portin.

## F. Rakentajan ohje: Uudenvuodenilta, koko elokuva (22.12.2026 ilta)
**Käsikirjoitus → speksi → rakentaminen → järkevyystarkastus nollaan.** Niko ei ole paikalla, eikä häneltä kysytä. Avoin kysymys ratkaistaan käsikirjoituksesta, speksistä ja tyyliohjeesta; rakentaja kertoo ratkaisunsa raportissa.
1. **Tiedosto:** yksi paikka = `visual/paikat/<nimi>.js`, joka vie taulukon `otokset = [{ id: '3A', alku: 'ankkuri' | ['ankkuri', siirto s], f: (S, t, tr, o) => ({ maailma, kam }) }]`. Otos kestää seuraavan otoksen alkuun. `o.t0` = otoksen alku. Kohtausten kuvat ja ajat: `docs/speksit.md` luku 3; tapahtumat ja ankkurit: `docs/kasikirjoitus.md`.
2. **Malli:** `visual/paikat/laituri.js` (kohtaukset 1 ja 2, hyväksytty ilme). Lue se kokonaan ennen omaa koodia. Yhteiset osat: `visual/ilta.js` (kaikki funktiot on kommentoitu), teot `visual/teot.js`, asennot `visual/KEHO_ASENNOT.md`, vanhat hyväksytyt piirrokset `palikka('manty' | 'kuusi' | 'koivu' | 'vene' | 'kaislat' | 'vaara' | 'metsanreuna' ..., ctx, parametrit, valo)` (`visual/KORTTI.md`). Yhteisiin tiedostoihin ei kosketa; puute kerrotaan raportissa tai tehdään omaan tiedostoon.
3. **Aika:** `t` = alinäytteen aika, `tr` = ruudun aika. **Kaikki, mikä sijaitsee maailmassa (x, y, z, kamera), lasketaan t:stä; hahmon asento ja kerran ruudussa maalattavat kuvat tr:stä.** Muuten kuva kaksinkertaistuu liikkeessä. Kaikki on puhdasta ajan funktiota: ei tilaa, ei `Math.random`.
4. **Liike:** paikka tulee nopeudesta: `matka([[t, m/s], ...])`; askel, polkimet, etuala ja lumipöly lasketaan samasta matkasta (`KAVELY_M`, `JUOKSU_M`, `POLJIN_M` metriä sykliä kohti), jolloin jalat eivät liu'u. Asento vaihtuu `sekoitaAsento(a, b, smoother(...))`, vähintään 0,8 s, paitsi iskuissa. Ennakkoliike 0,3–0,5 s ennen aksenttia, osuma täsmälleen ankkurissa. Hahmo ei ole koskaan patsas: hengitys, paino, katse. Pää kääntyy taakse `kaanto`-arvolla (0.62 eteen, -0.5 taakse olan yli).
5. **Kamera:** `reitti([[t, kamera], ...], t)`; pehmeä, enintään yksi ajatus kuvassa. Etuala, hahmon taso, keskitaso ja kaukaisuus.
6. **Varjot** `varjot(tasot, {dx, dz, k, ...})` esineen omasta muodosta, valosta poispäin. **Ei soikioita.** Kirkas valo (`kehra`) on `[r, g, b, alfa]`, ei esikerrottu; yli 1 hehkuu, joten sitä käytetään vain valonlähteille.
7. **Kädet** vain rigistä. Ei lähikuvaa pelkästä kädestä: kädet näytetään vähintään puolikuvassa. Hahmo sivusta; selkäkuvaa (`selin`) vältetään, koska siinä ei ole kaulaliinaa.
8. **Piirustus:** selkeät litteät muodot ja kaksi sävyä kuten laiturissa, ei suttua. Rakennus ja esine, jossa on suoria kulmia, piirretään suoraan edestä tai sivulta, jolloin perspektiivi on oikein; vaakapinnat (kansi, lattia, pöytä, penkki) ovat maatasoja (`l: 'maa'`, `mk: [korkeus, 0, 0, 0]`).
9. **Testi:** `node render/lukittu.mjs --data build/kullervo1 --stills 61,62.5 --dir runs/kortti/ilta/<nimi> --koko 1280x720 --page "visual/index.html?kohtaus=ilta&paikka=<nimi>&ali=2"` ja arkki `.venv/Scripts/python.exe runs/kortti/ilta/arkki.py <ulos.jpg> 3 <kuvat...>`. Kohtaus katsotaan 1–2 ruutua sekunnissa ja jokainen aksentti kolmesta ruudusta (0,1 s ennen, osuma, 0,2 s jälkeen).
10. **Järkevyystarkastus** (`speksit.md` luku 0 kohta 4) jokaisesta otoksesta täydessä koossa Read-työkalulla: esine kerrallaan, Nikon äänellä, ja jatkuvuus edelliseen ja seuraavaan otokseen. Korjataan, kunnes vikoja on nolla. Raportissa kerrotaan vain se, mikä on nähty.
11. **Yhteiset esineet ensin (tuottaja 22.12.2026 ilta).** Puhelin, otsalamppu, tähtisadetikku, sytytin, pyörä ja sen osat, raketit, talo, portti, ovi, penkki ja joutsenet piirretään kerran yhteiseen tiedostoon (`keho.js`, `ilta.js`, `teot.js`, `paikat/talo.js`). **Rakentaja ei piirrä niistä omaa versiota.** Jos esine puuttuu, rakentaja pysähtyy ja kertoo tuottajalle. Syy: illan hylätyissä kuvissa jokainen rakentaja oli piirtänyt oman puhelimen, lampun ja talon.
12. **Kiinnitys (Niko 22.12.2026: "kun liikutetaan jotain asiaa, niin se liikkuu loogisesti siinä suhteessa, kuka sitä liikuttaa").** Jokainen pidelty, kannettu, työnnetty tai vedetty esine saa paikkansa ja kulmansa liikuttajan nivelestä joka ruudussa: kädessä `otePiste`, pyörällä ohjaustanko ja satula, ovella kahva. Esineellä ei ole omaa liikerataa silloin, kun joku pitää sitä. Tarttuminen: esine on levossa pinnalla → käsi tulee esineen luo → esine lähtee käden mukana. Laskeminen sama toisin päin. Ei hyppäystä, ei liukumista käden läpi.
13. **Ei irtokäsiä eikä irtojalkoja (Niko 22.12.2026: "kädet ei voi leijua ilmassa").** Kuvassa ei ole lapasta, hanskaa eikä muuta käden muotoista esinettä erillään hahmosta. Käsi tai jalka ei koskaan tule kuvaan ilman vartaloa: rajaus kulkee polvista, vyötäröltä tai rinnasta, ei ranteesta eikä nilkasta. Käsi, joka ei pidä mitään, on vartalossa kiinni tai lepää jonkin päällä.
14. **Kosketus.** Jokainen esine koskee johonkin, ja kosketuskohta näkyy: seisoo maassa (alareuna maan tasossa, lumessa painauma tai varjo valosta poispäin), nojaa, roikkuu kiinnityskohdastaan tai on kädessä. Hahmon jalkapohjat ovat maassa; istuvan alla on istuin, joka näkyy.
15. **Kuvatyypit:** vain käsikirjoituksen luvun 7b tyypit (maisema, sivukuva, puolikuva, kasvokuva, esinekuva, julkisivu, pihakuva, huone, ilmakuva). Rakennusta ei maalata vinoksi kuvaksi; vino seinä on oikea taso syvyydessä (`nelio`).
16. **Oma tarkastus ennen raporttia.** Jokainen kuva avataan täydessä koossa yksi kerrallaan (ei arkkia), ja siitä kirjoitetaan yksi lause: mitä tästä näkee ihminen, joka ei tiedä suunnitelmasta mitään? Sitten viisi kysymystä: onko kättä tai jalkaa irrallaan · onko esine ilmassa · onko varjoa ilman heittäjää tai hehkua ilman lähdettä · onko jokin läpinäkyvää tai leikkautuuko jokin kuvan reunaan oudosti · tunnistaako joka esineen. Rakentaja ei kirjoita "toimii" eikä "hyvä"; hän luettelee, mitä näkyy ja mikä on vialla.
17. **Sokea raati (Niko 22.12.2026: "näytät niitä koekuvia useammalle agentille, joiden tehtävä on katsoa, että niissä järkevyys säilyy").** Ennen kuin tuottaja hyväksyy kohtauksen, sen kuvat näytetään vähintään kolmelle tuoreelle agentille, joilla ei ole projektin tietoja. Jokainen kuvailee ensin, mitä näkee, ja luettelee sitten kaiken oudon; yhdellä on tehtävänä kädet ja esineet, yhdellä rakennukset ja perspektiivi, yhdellä valo ja varjot. Tuottaja lukee löydöt, katsoo samat kuvat itse täydessä koossa ja korjauttaa. Kierros toistetaan, kunnes löytöjä on nolla. Vasta sitten kuva näytetään Nikolle tai renderöidään elokuvaan.
18. **Korjaussilmukan katto (Niko 22.12.2026 yö: "sä oot kohta 3 tuntia korjannut yhden jalan menemistä läpi tosta laudasta", "mites me nyt estetään tällainen 4 tunnin korjausluuppi"). Tämä kohta voittaa kohdan 17 "kunnes nolla löytöä".**
    - Ensin koko elokuva karkeana (kaikki kohtaukset), sitten hiotaan. Yhtään kohtausta ei hiota ennen sitä.
    - Kohtaukselle **yksi raatikierros** (yksi tuore agentti, 8–12 kuvaa: jokaisen otoksen alku, teko, seuraus) **ja yksi korjauskierros**. Toista korjauskierrosta ei tehdä ilman Nikon lupaa.
    - **Pysäyttää vain:** paha löytö tai Nikon oma sääntö (leijuva käsi, esine ei seuraa liikuttajaa, mahdoton rakenne, kielletty asia). Keskitason ja pienet löydöt kirjataan lokin listaan ja korjataan kerralla lopuksi.
    - Jos sama asia ei korjaannu **kahdella yrityksellä**, tekoa yksinkertaistetaan (toinen kuvakulma, leikkaus pois, pienempi teko). Ei kolmatta hiontakierrosta.
    - Korjauksen jälkeen renderöidään ja katsotaan vain muuttuneet kuvat.
    - Rakentaa aliagentti (sonnet, medium) speksistä; tuottaja tarkastaa eikä kirjoita kohtauskoodia itse, ellei korjaus ole muutama rivi.
    - Jokaisen kohtauksen jälkeen Nikolle yksi rivi: mikä valmistui, mitä jäi listaan.

## G. Tiedostokartta (Nikon päätös 7.12.2026: ei uusia tiedostoja; tuottaja päättää, mitä tiedostoja on)
**Kolme tiedostoa kertoo, mitä videossa pitää tapahtua. Agentti lukee nämä kolme ja tämän sääntötiedoston, ei muuta, ellei brief nimeä:**
1. `docs/kasikirjoitus.md` – tarina ja kohtaukset: mitä tapahtuu, missä oppaan ankkurissa, mitä hän tekee.
2. `docs/visuaalinen_tyyli.md` – miltä kaikki näyttää.
3. `docs/kuunteluopas.md` – vain se, mitä kuuluu: muoto (luku 2), aiheet (3), kohta kohdalta ankkureina (4), epävarmat asiat (7). Ajat: `runs/opas/kuunteluopas_kullervo1.md`.

Muut pysyvät tiedostot (ei muita):
- `CLAUDE.md` (projektin säännöt), `docs/saannot.md` (tämä), `docs/tuotanto.md` (loki ja Nikon sanat sanatarkasti; vain tuottaja kirjoittaa),
  `docs/tyokalut.md` (putki ja renderi).
- `docs/tutkimus/` = taustatutkimus (luetaan vain, kun brief nimeää tiedoston). `docs/hylatyt/` = arkisto, ei lueta.
- Mittausdata, yksi tiedosto per laji: `annotations/ajat_` (oppaan ankkurien ajat, tahtikartta), `ankkurit_`, `teemat_` (+ `teemarajat_…md`), `cuet_`, `tapahtumat_` (aksentit ja niiden
  soitinlaji), `soitinryhmat_kullervo1.json` (soittimet JA rytmi). Kanavat: `build/kullervo1/ohjaus`, `melodia`, `soitin` (.f32 + .json).
- Koodi: `visual/` (nykyinen elokuva: `ilta.js`, `teot.js`, `paikat/`, ohje osa F; vanhat kohtaukset `visual/kohtaukset/kNN.js`, `katu.js`, `tunturi.js`, `kortti_esine.js`; ohjeet `KORTTI.md`, `RUNKO.md`,
  `KEHO_ASENNOT.md`), `analysis/`, `render/`. Cue-kortit `runs/kortit/KNN.md`. Stillit ja pätkät `runs/kortti/<id>/`.

**Säännöt:**
1. ÄLÄ LUO UUSIA TIEDOSTOJA `docs/`- tai `annotations/`-kansioon. Uusi tieto päivitetään siihen yllä olevaan tiedostoon, johon se kuuluu.
   Jos et saa kirjoittaa siihen, kirjoita tieto loppuraporttiin: tuottaja vie sen oikeaan tiedostoon.
2. Ennen kuin tutkit tai mittaat mitään: lue, mitä asiasta jo on (kuunteluopas, annotaatiot). Täydennä, älä tee rinnakkaista versiota.
3. Ei raportti-, muistio-, suunnitelma- tai varmuuskopiotiedostoja projektiin. Raportti = viestisi tuottajalle. Väliaikaiset tiedostot
   vain `runs/`- tai `build/`-kansioon.
4. Uusi kooditiedosto vain, jos brief nimeää sen.
