# CLAUDE.md – Kullervo-videoprojekti

Teos: Jean Sibelius, *Kullervo* op. 7 (1892). Ensin **I osa (Johdanto), vedos 1**.
Käyttäjä (Niko) on orkesterimuusikko. Vastaa suomeksi, lyhyesti.

## AINA ENSIN: tietograafi (Niko 22.12.2026)
**Ennen jokaista vastausta, ideaa tai briefiä: `.venv\Scripts\python.exe analysis\graafi.py ydin`** (tehtävä, vaatimukset, kiellot, musiikin runko; pari sivua).
Yksityiskohdat: `graafi.py hae sana`, `solmu ID` (Nikon sanat lokista), `aika m:ss` (mitä oppaan mukaan soi juuri silloin). Ennen kuin mitään näytetään Nikolle: `graafi.py portti`.
Lokia ei lueta kokonaan. Uusi päätös tai palaute kirjataan samalla kertaa lokiin sanatarkasti ja graafiin solmuksi; sen jälkeen `graafi.py tarkista`.

**Kullervo on ainoa hahmo** (Niko 22.12.2026): ei ihmisiä, ei eläimiä, joilla on rooli, ei ihmisiä ruudulla. Joutsenparvi saa olla mukana maisemana.
**Poikkeus (Niko 22.12.2026 yö):** juhlijat saavat olla rannassa nuotiolla (v24: kylän raitin päässä), mutta heistä näkyy vain musta siluetti tulta vasten; varjot lankeavat heistä itsestään, ei puista.
**Rakennukset suurennettuna (Niko 23.12.2026 yö):** jokaisesta rakennuskuvasta katsotaan koko ruudun lisäksi 2–3-kertaiset suurennokset (tausta, katot, räystäät, puut talojen takana); virhe pysäytetään heti, ennen kuin sen varaan rakennetaan. Tarkastus tehdään edullisesti: koneellinen ankkuritarkistus, lyhyet pakolliset listat, tuottaja katsoo itse lihavoidut teot (graafi W26, W27).
**Valmiit assetit ensin (Niko 23.12.2026):** ennen kuin mitään paikkaa tai esinettä rakennetaan, katsotaan kartasta ja `runs/kortti/`-kuvista, onko se jo tehty vanhassa elokuvassa (`kohtaukset/k01…k21.js`, `katu.js`, `tunturi.js`), ja käytetään sitä. Elokuvan loppu (K11–K17) tapahtuu valmiilla puutalokadulla (`kohtaukset/katu.js`); rakennus ei seiso tyhjän keskellä; sisätilaa ei näytetä; jäähän ei tule renkaita (halkeamia saa tulla).
**Kritiikki ei ole kielto** (Niko 22.12.2026): sääntöä saa rikkoa harkitusti, jos se on tyylin mukaista; perustelu kirjataan käsikirjoitukseen. Juonta ei mietitä ennen kuin opas, säännöt, tyyliohje ja taustatutkimus on luettu.

**Tehtävä, joka on unohdettu liian monta kertaa:** I osa on Johdanto (1/5). Se **esittelee Kullervon: millainen ihminen hän on**. Tarinan pointti on musiikki, joka esittelee hänet; **teema** on sanoma, **juoni** on se, miten se kerrotaan.
Some, puhelin ja nykyajan haasteet ovat tausta, eivät aihe (Niko 22.12.2026, "ehkä kymmenennen kerran"). Se ei kerro Kalevalan
tapahtumia. 0–7 s on alkuruutu. Jokaisessa kohtauksessa on yksi paikka, yksi teko ja yksi seuraus, ja tilanne on arkijärjellä ymmärrettävä.

## Roolit (käyttäjän päätös 6.12.2026)
- **Pääistunto on tuottaja**: omistaa kokonaisuuden, päättää, kirjoittaa yhteiset tiedostot.
- Aliagentit ovat kevyitä ja halvemmalla mallilla (`model: sonnet`, yksinkertaisiin `haiku`) ja `effort: medium` (haut `low`; Niko 22.12.2026: ei extraa aliagenteille). Jokainen saa
  **yhden pienen, rajatun tehtävän**, raportoi tuottajalle, eikä korjaa tai keksi omin päin.
  - **Tutkija**: kirjallisuus, Sibeliuksen omat sanat, Kalevala → `docs/tutkimus/`.
  - **Analysaattori**: etsii oppaan kohdat äänitteestä putkella → `annotations/`.
  - **Ohjaaja**: kohtaukset ja kuvakäsikirjoitus → `docs/kasikirjoitus.md`.
  - **Rakentajat**: kohtauskoodi `visual/`.
  - **Kriitikko** (Niko 22.12.2026): vertaa valmista kuvaa käsikirjoitukseen: näkyykö efekti niin kuin on suunniteltu, onko jokin piilossa. **Ei ideoita, ei
    tarinan arviointia.** Ohje `docs/saannot.md` osa E. Kun käyttäjä ei ole paikalla, makuasiat ratkaisee ohjaaja ja tuottaja päättää.
- Käyttäjä kertoo myöhemmin oman näkemyksensä teoksen kohdista: kirjataan sanatarkasti `docs/tuotanto.md`:hen.

## Äänitykset
- **Työäänitys**: YouTubesta ladattu testiäänite (`audio/vertailu/`, lähteet `LAHTEET.md`). Ei videojulkaisuun, ei gittiin.
- **Lopullinen**: käyttäjän oman orkesterin levytys. Sama putki ajetaan sille; data luetaan renderihetkellä.

## Tason nosto (ei toistoa)
- Visuaalinen ilme on uusi ja uniikki. Aiempien projektien (`F:\code\heldenleben-video`, `Sibelius-Tapiola`,
  `bach-ciaccona`, `Kokkonen-Viimeiset-kiusaukset`) **toimivia asioita saa lainata** (metsä, järvi, revontulet,
  syvyys, kamera, wow-hetkien rakenne), mutta "uudella levelillä": ei kopiota, vaan parempi (Niko 6.12.2026).
- **Hahmot ovat sallittuja**, kunhan niissä on ilmaisuvoimaa; aiemmat olivat "vähän tönkköjä". Ks. `docs/tutkimus/hahmot.md`.
- Musiikin aiheet ja niiden paluut: `docs/kuunteluopas.md` luku 3. Aiheiden merkitys Kullervolle (Niko hyväksyi 6.12.2026): `docs/hylatyt/kuunteluopas_v1.md` luku 7, taulukon neljä ensimmäistä saraketta.
- Kuvamaailma johdetaan **tämän teoksen** tutkimuksesta: Kalevalan Kullervo, karelianismi 1892, Sibeliuksen
  synestesia (sävellaji → väri), teoksen rikas ja vaihteleva sointi. Enemmän sävyjä ja vaihtelua kuin Tapiolassa.

## Opit, jotka sitovat (koottu aiemmista palautteista)
1. **Kaikki, mikä näkyy, on ankkuroitu ääneen** (Niko 6.12.2026: "ei mitään sattumanvaraisia vetoja"). Jokainen musiikin
   tapahtuma (aksentit, paisutukset, dynamiikka, teemat, nopeutukset, hidastukset) näkyy täsmälleen kohdallaan, ja jokaisella
   kuvan tapahtumalla ja liikkeellä on cue-id tai mitattu kanava. Jokainen kohtaus toimitetaan ankkuritaulukon kanssa;
   ankkuriton rivi poistetaan kuvasta. Kriitikko tarkastaa ankkurit joka pätkästä. Ei kovakoodattuja sekunteja.
2. **F = ma**: ääni on voima, ei paikka. Inertia ja kitka. Ei pomppivaa, nykivää eikä kumista liikettä.
3. Isku on yhden elementin tapahtuma ympäristössä, ei koko ruudun välähdys, pysäytys tai tärähdys.
4. Ei kirjaimellinen (kuvitus, kitsch, nuket) eikä tyhjä-abstrakti. Taso: "kuin unta". Jokainen kohtaus kuin kaunis taulu, yksi selvä ajatus.
5. Ei staattisuutta: kaikki elää, syvyys ja parallaksi, kamera kulkee (ei pyöri, alle 20 °/s).
6. Yksi säästetty väri koko kuvan tapahtumana käännekohdassa.
7. Pienin askel korjauksissa; hyväksyttyä ei muuteta; uusi vedos verrataan edelliseen.
8. Valmis tarkoittaa mitattua tai nähtyä. Kriitikko katsoo ennen käyttäjää.
9. Sävelnimet suomeksi (H = engl. B, B = B♭; Kullervon I osa on e-mollissa). Muusikon sanasto.
10. Ei tekoälykuvia; kaikki grafiikka koodilla. Ei maalausten jäljentämistä.
11. Faktat lähteistä; epävarma merkitään. Ei keksittyjä sitaatteja.
12. Vähän tiedostoja. Kohtaus on puhdas aikafunktio `seek(t)`.
13. **Korjaussilmukan katto (Niko 22.12.2026 yö, 4 tunnin ja 4 miljoonan tokenin silmukan jälkeen):** ensin koko elokuva karkeana, sitten hiotaan.
    Kohtaukselle yksi raatikierros (yksi agentti, 8–12 kuvaa) ja yksi korjauskierros; toista ei tehdä ilman Nikon lupaa. Vain paha löytö tai Nikon oma
    sääntö pysäyttää, muut löydöt listaan loppuhiontaan. Kaksi epäonnistunutta yritystä samaan asiaan → tekoa yksinkertaistetaan. Rakentaminen
    aliagenteille, tuottaja tarkastaa. Tilanne Nikolle joka kohtauksen jälkeen yhdellä rivillä. Tarkemmin `docs/saannot.md` F 18.

## Tiedostot (TÄMÄ ON KOKO KARTTA; Niko 7.12.2026: ei uusia tiedostoja, ei inventointia)
Kartta on tässä, jotta kenenkään ei tarvitse luetella kansioita. **Tiedostoa, jota ei ole tässä kartassa, ei luoda.** Jos uusi pysyvä
tiedosto on välttämätön, tuottaja lisää sen ENSIN tähän karttaan (nimi + tarkoitus yhdellä rivillä) ja luo sen vasta sitten.
Uusi tieto viedään aina siihen tiedostoon, johon se kuuluu; rinnakkaisia versioita, raportteja ja muistioita ei tehdä.
Yhdistettäessä tai arkistoitaessa sisältö siirretään kokonaan (ei tiivistetä pois); korvattu tiedosto menee `docs/hylatyt/`:iin.

**Muisti:** `docs/tietograafi.md` (projektin tiedot verkkona: päätökset, vaatimukset, kiellot, hylätyt konseptit, musiikki, hahmo, tiedostot) · `analysis/graafi.py` (haku ja portti).

**Mikä tieto on missä** (yksi asia on yhdessä paikassa; toiseen tiedostoon vain viitataan):

| kysymys | tiedosto | siinä EI ole |
|---|---|---|
| Mitä musiikissa kuuluu, kuka soittaa, miltä se tuntuu? | `docs/kuunteluopas.md`: 76 palaa, 223 nimettyä kohtaa (ankkuria) | sekunteja, kuvaa, tarinaa |
| Milloin se tapahtuu tässä levytyksessä? | `annotations/ajat_kullervo1.json`: ankkurien ajat ja tahtikartta; luettava versio `runs/opas/kuunteluopas_kullervo1.md` | selityksiä |
| Mitä videossa tapahtuu? | `docs/kasikirjoitus.md`: viittaa oppaan ankkureihin (v25 "Uudenvuodenilta": jokaisella kuunteluoppaan kohdalla vastine oikealla hetkellä; loppu kylän raitilla edestä kuvattuna, ovella hän on selin, ei sisä- eikä sivukuvia talosta; luku 8 kuvauspaikat) | musiikin analyysia, tyyliohjeita |
| Mitä rakentajan pitää pystyä toteuttamaan? | `docs/speksit.md`: jokaisesta kohtauksesta kuvat, tilat, esineet ja hyväksymisehto; järkevyystarkastus (luku 0). Luetaan ennen kuin mitään rakennetaan; `graafi.py speksit` tarkistaa kattavuuden | tarinaa |
| Miltä se näyttää? | `docs/visuaalinen_tyyli.md` (voittaa briefit; luku 4 = säännöt musiikin iskuille) | tapahtumia |
| Mitä saa ja ei saa tehdä? | `docs/saannot.md` | tyylin ja tarinan sisältöä |
| Kuka Kullervo on, mitä teemat merkitsevät? | `docs/tutkimus/` (`sakeet.md`, `hahmot.md`, `teemat_kirjallisuus.md`) | meidän tarinaamme |
| Mitä Niko on sanonut, mitä on päätetty ja hylätty? | `docs/tuotanto.md` (loki sanatarkasti), haku `docs/tietograafi.md` | uusia ideoita |

**Ohjaus:** `CLAUDE.md` (tämä) · `docs/saannot.md` (agenttien säännöt, vaatimuslista §0, rakentajan ohje F, kartta G) ·
`docs/tuotanto.md` (loki, päätökset, Nikon sanat sanatarkasti; vain tuottaja) · `docs/tyokalut.md` (putki ja renderi).
**Tarinan lähde (luetaan aina ennen käsikirjoitusta):** `docs/tutkimus/sakeet.md` (A kirjallisuuskatsaus: kuka Kullervo on, runojen 31–36 tapahtumat; B säkeet; C Kullervo vuonna 2027: Nikon tuoma aineisto ja sen jako viidelle osalle).
**Tausta (luetaan vain nimettynä):** `docs/tutkimus/` (hahmot, konseptit, rakenne, synteesi, teemat_kirjallisuus, teemat_paluut,
varit_kuvasto) · `docs/references/` (kuvaviitteet ja ladatut lähteet: PDF:t eivät mene gittiin) · `docs/hylatyt/` (arkisto, ei lueta).
**Mittausdata (yksi tiedosto per laji):** `annotations/ajat_kullervo1.json` (oppaan ankkurien ajat ja tahtikartta; muodon oikeat rajat) · `annotations/ankkurit_kullervo1.json` (vanhat mitatut jaksot koodille, rajat eivät ole muodon rajoja) · `teemat_kullervo1.json` +
`teemarajat_kullervo1.md` (teemaesiintymät) · `cuet_kullervo1.json` (cue-id:t) · `tapahtumat_kullervo1.json` (aksentit + soitinlaji, iskut,
fermaatit …) · `soitinryhmat_kullervo1.json` (soitinryhmät JA rytmikuviot). Kanavat `build/kullervo1/`: `ohjaus`, `melodia`, `soitin` (.f32 + .json).
**Koodi:** `analysis/` (`opas.py` = kuunteluoppaan työkalu: äänikuvat paloina, opas ajoilla, hakemisto, tarkistus; `putki.py`, `cuet.py`, `jaksot.py` + `teemat.py` + `cuet2.py` (tuottavat ankkurit, teemat ja cuet; siirretty `runs/analyysi/`:sta 7.12.), `soittimet_rytmi.py`, `kortit.py`, `kellot.py`, `kuuntele.py`) · `render/` (`lukittu.mjs` aina) ·
`visual/`: **nykyinen elokuva "Uudenvuodenilta" (koekuvavaihe, tuottaja 22.12.2026)** = `ilta.js` (yhteinen: illan valot, taivas, raketit, talot, puut, Kullervo), `teot.js` (Kullervon uudet teot: juoksu, talutus, koputus, hakkaaminen, vääntö, oven nosto; käyttää keho.js:ää), `paikat/<nimi>.js` (laituri, harju, pyora = K4–K6B harjumaailmassa, korpi, suo, vaara, sula, selka, talo = kylän raitti K11 loppu–K17 valmiin `kohtaukset/katu.js`:n varassa; `ilmakuva.js` ei ole enää elokuvassa), `kohtaukset/ilta.js` (piirtää paikat); moottori `pino.js` + `maalaus.js`; ohje `docs/saannot.md` F · **hylätty elokuva (Sisäkkäin, Niko 22.12.2026; koodi jää työkaluiksi, uusi elokuva tehdään, kun Niko on hyväksynyt käsikirjoituksen)** = `pino.js` (tasopinon moottori: tasot, hiutaleet, lasikuula, sirpaleet), `maalaus.js` (maalatut kuvat), `maailmat.js` (paikat, hiutaleiden laki, kamerareitti), `kohtaukset/sisakkain.js` (järjestys ja rajat cueista) + `piha.js`, `kasissa.js`, `maki.js`, `jaa.js`, `sirpaleet.js` (kohtaukset; ohje `docs/saannot.md` F) ·
yhteinen runko ja arkisto (`index.html`, `runko.js`, `data.js`, `kortti.js`, `keho.js`, `hahmo.js`, `aikajana.js`, `kuula.js` (Lasikuula: lasin optiikka pallolle esineenä ja siirtymille, kimalle ja maailmojen aineet, särö; ei kaarta); Lasikuula-kohtaukset `kohtaukset/pysakki.js` (T1), `kuula_harju.js`, `kuula_sauna.js`, `kuula_tunturi.js` (T2), `huone.js` (T0 hiljainen huone; tuottaja 17.12.2026); vanhat postikorttiversion kohtaukset `kohtaukset/k01…k21.js`,
yhteiset `katu.js`, `tunturi.js`, `kortti_esine.js`; 3D-pilotti `kohtaukset/kyla3d.js` (Three.js-kylä K18:n alusta, nukke tasona 3D-maailmassa; Niko 16.12.2026); ohjeet `KORTTI.md`, `RUNKO.md`, `KEHO_ASENNOT.md`; `visual/hylatyt/` arkisto).
**Työtulosteet (saa syntyä vapaasti, ei pysyvää tietoa):** `runs/opas/` (opas ajoilla ja 65 äänikuvaa) · `runs/kortit/KNN.md` (cue-kortit) · `runs/kortti/<id>/` (stillit, pätkät) ·
`runs/vedokset/` (vedokset) · `runs/soittimet/kartta.png` · `runs/nykays/<vedos>.md` + `.json` (nykäysmittarin tulos: `node render/lukittu.mjs --data build/kullervo1 --nykays runs/nykays/<nimi> --koko 480x270`; mittaa hahmon nivelten kiihtyvyyden ja paikallaanolon joka ruudusta, ks. `docs/tyokalut.md`). `audio/`, `build/`, `models/` – ei gitissä.

## Ympäristö
Windows 11, PowerShell. Python `.venv\Scripts\python.exe` (uv), Node, ffmpeg. Yksi renderi kerrallaan (yhteinen näytönohjain).

## Git (Niko 7.12.2026: repo estää tiedon katoamisen)
Paikallinen repo, haara `main`. Tuottaja commitoi jokaisen vaiheen jälkeen: ennen kuin agentti saa muokata tiedostoja, kun agentin työ on
tarkastettu, ja ennen jokaista yhdistämistä, siirtoa tai poistoa. Agentit eivät commitoi. Ei pushia ilman Nikon pyyntöä.
Varmuuskopiotiedostoja ei tehdä: vanha versio haetaan gitistä.
