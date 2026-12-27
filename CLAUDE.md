# CLAUDE.md – Kullervo-video

Musiikkivideo Jean Sibeliuksen *Kullervosta* op. 7 (1892). Ensin **I osa, Johdanto (12:54)**. Käyttäjä (Niko) on orkesterimuusikko: vastaa suomeksi, lyhyesti, muusikon sanastolla.
## Lue tämä ensin, joka istunnossa
@docs/NIKO.md
@docs/palaute.md

Tuo sivu on Nikon omat toiveet ja voittaa kaiken muun. Se ei vanhene, kun käsikirjoitus tai tekniikka vaihtuu. `docs/VISIO.md` kertoo, miten elokuva tehdään tällä hetkellä.

## Kuusi asiaa, jotka ratkaisevat
1. **Johdanto esittelee Kullervon:** herkkä, mutta liian vahva tähän maailmaan, äkkipikainen, rikkoo sen mihin koskee. Lapsuutta ei näytetä.
2. **Musiikki johtaa.** Kohtaus vaihtuu, kun musiikissa alkaa uusi asia. Jokainen isku, askel ja hiljaisuus osuu mitattuun hetkeen.
3. **Mikään ei mene toisen läpi.** Käytetään vain sellaista, minkä kone laskee itse oikein. Jos jokin vaatii käsin paikkaamista, se jätetään pois tai yksinkertaistetaan.
4. **Liike haetaan ensin valmiista tallenteista** (Niko 27.12.2026). Kävely, kääntyminen, polvistuminen, nouseminen ja eleet: ensin oikea liiketallenne (`build/elokuva/liike/`, CMU). Järjestys: a) onko sama liike jo onnistunut toisessa kohtauksessa → käytä täsmälleen sitä tapaa (kävely = metsä: `M.Kavely` / `HK.kahlaa`) b) etsi tallenne ja katso se tikku-ukkona c) oma liike kelpaa vain, jos olet varma, että siitä tulee yhtä laadukas: katso se tiheänä arkkina tallenteen rinnalla d) jos et ole varma, mieti, kannattaako edes yrittää: leikkaus, rajaus tai toinen ratkaisu. `mittaa.py` luettelee käsin lasketut askeleet (`Askellus`, `kaannos`) rivillä TARKISTA LIIKE.
   **Asentoja ei koodata eikä muokata käsin** (Niko 27.12.2026: "ei taas koodailla sitten niitä asentoja, vaan katsotaan niitä motion captureita ihan suoraan"). Asento otetaan tallenteesta sellaisenaan. Jos se ei sovi, vaihdetaan tallennetta, sen kohtaa tai kuvakulmaa. Moottori saa vain sovittaa mittasuhteet ja pitää jalat maassa; sormia CMU:n tallenteissa ei ole, joten ote kivestä tai työkalusta on ainoa poikkeus.
5. **Vika korjataan moottorista,** ei otoksesta. Kahdesti epäonnistunut asia vaihdetaan toiseen.
6. **Virhe estetään ennen kuin se syntyy** (Niko 27.12.2026). Ennen jokaista kohtausta vastataan `docs/palaute.md`:n kuuteen kysymykseen: onko tämä jo onnistunut jossakin, mikä on oikea malli, mitä hän tekee ja miksi, mikä koskettaa mitä, olenko varma, koskeeko se muita. **Ei katsoja- tai kriitikkokierroksia:** ne löytävät aina uutta, eikä se lopu. Tehdään, katsotaan kerran liikkeessä äänen kanssa, enintään yksi korjaus, muuten yksinkertaisempi ratkaisu.

## Missä mikin on
| Mitä | Missä |
|---|---|
| Visio, kaari, laadunvarmistus, kiitokset | `docs/VISIO.md` |
| Mitä musiikissa tapahtuu | `docs/kuunteluopas.md` |
| Milloin se tapahtuu tässä levytyksessä | `annotations/ajat_kullervo1.json` (tahtikartta loppuu tahtiin 376; koodassa käytetään sekunteja) |
| Polkaisujen ja iskujen ajat (generoitu, `analysis/iskut.py`) | `annotations/iskut_kullervo1.json`. **Koodiin ei kirjoiteta yhtään aikaa:** kohdat haetaan nimellä (`T("torvi")`, `tahti(22.5)`, `isku(19, 20)`, `irrotus("fermaatti")` = hetki, jolloin orkesteri päästää irti), jotta levytyksen voi vaihtaa |
| **Levytys valitaan yhdestä paikasta:** `annotations/levytys.txt`, luetaan `elokuva/levytys.py`:n kautta. `berglund1970` = Bournemouth (**nykyinen**, Nikon oma tiedosto, koko levytys tarkistettu äänestä 27.12.2026), `berglund1985` = Helsingin kaupunginorkesteri (Nikon äijö soittaa), `kullervo1` = Spano / Atlanta 2006 (elokuvan 1. versio; `LEVYTYS=kullervo1` ajaa sen) | `annotations/ajat_`, `iskut_`, `fraasi_`, `tapahtumat_<levytys>.json`; käsin varmistetut hetket `tarkistetut_<levytys>.json` |
| Uusi levytys (esim. Nikon orkesteri) | 1) `node analysis/mittari.cjs ääni.wav build/<nimi>/mitat` 2) `analysis/siirra.py kullervo1 <nimi> "koko nimi" berglund1985` siirtää tahdit ja ankkurit 3) epävarmat kohdat silmällä sointikuvista tiedostoon `tarkistetut_<nimi>.json` ja siirra.py uudestaan 4) `analysis/nappaykset.py <nimi>` (pizzicatot ja läpimurron pohjasyke, johon lyönnit oveen osuvat; aina siirra.py:n jälkeen) ja `analysis/kuvadata.py` 5) **koko levytys läpi silmällä:** `analysis/tarkista.py <nimi>` piirtää sointikuvat ja kaikki käytetyt hetket päällekkäin; joka viivan pitää osua ääneen, korjaukset tiedostoon `tarkistetut_<nimi>.json` (`ajat`, `tahdit`, `alukkeet`, `kutsut`) ja kohdat 2–4 uudestaan 6) nimi tiedostoon `levytys.txt`. Ilman äänitiedostoa koeversioon `analysis/koeaani.py` |
| Nikon sanat sanatarkasti | `docs/tuotanto.md` (loki) |
| Kuka Kullervo on | `docs/tutkimus/sakeet.md`, `hahmot.md` |
| Vanhat versiot (ei käytössä) | `visual/`, `render/`, `docs/hylatyt/`, `docs/kasikirjoitus.md`, `speksit.md`, `saannot.md`, `visuaalinen_tyyli.md`, `tietograafi.md` |

**Elokuvan koodi, `elokuva/`:**
- Otoslistat (`LISTA`: nimi, alkuhetki, funktio; ajettava valitaan muuttujalla `ELOKUVA=nimi`): `alku.py` 0:00–1:06 · `metsa.py` 1:06–3:30 (karttasauma, lumimetsä, porot, myrsky) · `harju.py` 3:30–7:18 (pysäkki ja pöllö, yömetsä, harjutie, takatalven myrsky, aurinko) · `paluu.py` 7:18–8:08 (bussimatka) · `koti.py` (koti ja koputus), `kesa.py` (syke ja kesämuisto) ja `kooda.py` (finaali ovella) ajetaan yhtenä jaksona `ELOKUVA=koti`; yhteinen paikka `kotipiha.py`. `listaa.py` tulostaa otosten voimassa olevat ajat. Alussa on 3,5 s hiljaisuutta: ajat ovat musiikin aikaa ja hiljaisuus on negatiivista.
- Rakennuspalat: `harju_maa.py` Punkaharju ja penger järvenselällä (oikea korkeusmalli) · `pysakki.py` pysäkki, itseajava bussi, otsalamppu, räntä · `pollo.py` lapinpöllö (istuu, lentää) · `huurulasi.py` lasi, johon piirretään sormella, ja bussin sisus · `talo.py` kotitalo: ovi halkeaa ja aukeaa, ovenpielen pala putoaa, katon lumi vyöryy, räystäs tippuu · `saumat.py` karttasiirtymät (korkeuskäyrät vain niissä) · `hanki.py` lumi, joka painuu jalkojen alta · `tykky.py` lumiset kuuset · `riekko.py` riekko, joka räjähtää hangesta · `lauma.py` porolauman laukka, väistö ja sen mittaus · `tuisku.py` ja `tunturi.py`: otoksia ei käytetä, mutta tuiskun verhot, huuto, paineaalto ja porot (`Tokka`) tulevat sieltä. `demo.py`: apurit käytössä, kooda ei.
- `pyora.py` polkupyörä, `ajo.py` ajoasento pyörän mitoista, `ote.py` sormien ote kahvasta. `ranta.py` tie, laituri, puut. `digi.py` digitaalinen Koli.
- **Kävely** = tallenne: `liike.py:Kavely` (tie, piha) ja `hanki.py:kahlaa` (lumi), niin kuin metsäkohtauksessa, jota Niko kehui. **Kääntyminen** = `askel.py:Kaanto` (oikean ihmisen puoli kierrosta) ja alle 75 astetta `askel.py:kierra` (katse, pää, hartiat; jalat pysyvät). `askel.py:Askellus` ja `kaannos` ovat vanha laskettu askellus: "hiihtämistä", "hiippailua" ja "töpöttelyä", ei uusiin otoksiin. `jaljet.py` samasta listasta oikeat kuopat lumeen (`Lumimaa` = maa, jolla kävellään).
- `hahmo.py` Kullervo: keho, ilmeet, hiukset, neule kankaana, nyrkki. `keho.py` luusto. `liike.py` oikea liike, askel iskulle, jalan lukitus maahan, `polvistu`. **Kädet tulevat rigistä:** `ote(p, laji, kohta, normaali)` lajeina `rystyt` (koputus), `syrja` (hakkaaminen), `kammen`, `sormet`; `kammenelle` katsoo jotain kädessään, `rennot` = vapaat kädet roikkuvat. Neule on oma pinta (`m_neule`), ei valmis kuva: valmiin kuvan uurteet näyttivät lommoilta. `hius.py` kampaa tukan (`hius.py aikuinen` → `hius_aikuinen.npz`), `h.tuulessa((x, y), voima)` ennen esitystä antaa siihen tuulen, `h.ajossa = True` ajoviiman. Rigi hakee kyynärpään ja ranteen itse ja kirjoittaa huomautukset lokiin (OTE).
- `jarvi.py` Koli, metsä, jää, lautat, vesi, taivas, revontulet. `maasto.py` tekee maaston korkeusmallista (`maasto.py lappi` = Saana). `poro_keho.py`, `poro_luut.py` ja `poro_liike.py` tekevät poromallista verkon, seisovat asennot, laukan, kävelyn ja laidunnuksen.
- `paikat.py` railot ja sirut. `otos.py` kamera ja ruudut. `nayttamo.py` renderin asetukset ja valot. `solmut.py` apuri pinnoille.
- `valokerros.py` + `soi.py` **musiikki näkyviin:** railot renderöidään omaksi mittakerroksekseen (`KERROS=1`), ja `soi.py` tekee niistä jousten fraasin kaarena aaltoilevan valon (`analysis/fraasi.py` → `annotations/fraasi_kullervo1.json`) ilman uutta renderöintiä. Sama kieli kuin `pilvi/README.md`:ssä.
- `ilma.py` valokuvattu taivas ja usva. `filmi.py ruudut ulos` = filmikehitys valmiille ruuduille: ilme säätyy ilman uutta renderöintiä, ja hiusten ja oksien värinä tasoitetaan naapuriruuduista (`vakaa`). Taivaat ladataan kansioon `build/elokuva/taivaat/hdr/` (Poly Haven 8k .hdr, nimet `ilma.py`:ssä).
- `perustelu.py` mittaa ruuduista molempiin suuntiin: näkyykö musiikin muutos kuvassa ja onko kuvan muutokselle syy musiikissa. Musiikin puoli tulee mittauksesta `analysis/draama.py` → `annotations/draama_kullervo1.json`.
- `ajoitus.py` tarkistaa valmiista videosta äänen, leikkaukset ja kuvan yhteyden musiikkiin (railomittari ei enää kelpaa, koska valo ei seuraa polkaisuja).
- `koko.py ulos.mp4 [t0 t1]` (lopullinen: `CRF=17 ESIASETUS=medium AANI=320k`) kokoaa koko elokuvan parhaista olemassa olevista ruuduista (valmis, karkea, pysäytyskuva) milloin vain. `jono.sh 2` on yöjono: lukee riveistä `build/elokuva/jono.txt` (moduuli kansio otos LxK näytteet väli), vahtii muistia ja jatkaa katkoksesta. Koko lopullinen lista on `jono_lopullinen.txt`. Karkea kierros: 960x480, 8 näytettä, väli 2 kansioihin `kN_jakso`; `KARKEA=k3,k2 MERKIT=0 koko.py` ottaa uusimman ja täyttää edellisestä. Puhelimeen menee enintään 30 MiB:n tiedosto. Lopullinen tehdään karkeana (960x480, 8 näytettä, joka toinen ruutu): `JONO=build/elokuva/jono70.txt ./elokuva/jono.sh 2` ruutukansioihin `build/elokuva/berglund1970_<jakso>_luonnos`, sitten `filmi.py` ja `koko.py`. Kun video on koottu ja Niko on nähnyt sen, ruudut poistetaan. `arkit.py kansio [t0 t1 väli]` tekee koko elokuvasta arkit katselua varten (`ISO=1` = isot kuvat, viimeinen läpikäynti ennen lopullista).
- **`tarkistus.py` = Nikon toistuvat huomautukset mittareina** (töpöttely, konekävely, polvi ilmassa, putoaminen kyykkyyn, liian nopea liike, kädet narussa, pyörän vauhti), vertailuna 187 oikean ihmisen tallennetta. Tärkein vastaus: muuttuiko korjauksessa jokin muu kohtaus. Ajetaan kerran korjauserän jälkeen. Ensin liikkeet talteen: `NOPEA=1 ASENNOT=1 JAA=1/2 ELOKUVA=koti ./elokuva/aja.sh mittaa.py <kansio>/koti_1 900 kaikki` (kaikki viisi jaksoa, kaksi rinnakkain, noin 8 min), sitten `ODOTETUT=y08,y18 python elokuva/tarkistus.py <kansio> <edellinen kansio>`: virheet ja otokset, jotka muuttuivat vaikka ei pitänyt. Liikemittaukset ovat kansiossa `build/elokuva/asennot/`; edellisen version mittaus tehdään tarvittaessa uudestaan git-versiosta.
- **`kadet.py`**: jokaisen otoksen vartalo ja molemmat kädet lähikuvina (`KUVA=1 mittaa.py`), ennen renderöintiä. Istuminen tallenteesta: `askel.istuva`.
- `mittaa.py` + `lapaisy.py` mittari: joka ruudun käsi, jalka, pää ja esine kapseleina kehoa, maata ja taloa vasten; lokin LÄPI-rivit kertovat osan, mm:t, ruudut ja näkyykö kohta kuvassa. `NOPEA=1` mittaa vain asennot (jakso parissa minuutissa). `KUVASSA=1` + `hartiat.py`: kaikkien otosten kaulukset ja hartiat lähikuvina, aina ennen lopullista kokoamista (iho neuleen läpi ei näy koko kuvasta). `kosketus.py` mittaa kädet ja polvet maata vasten. `profiili.py` kertoo, mihin yhden ruudun renderöintiaika menee.

## Komennot (Git Bash, projektin juuresta)
```
./elokuva/kokeile.sh kuva.jpg 960x540 20 0.5 d04@0.13:0.25 d09      # koekuvia, 4 Blenderiä rinnakkain
E=metsa ./elokuva/arkki_filmi.sh "m01@0.5,m02@0.3 m06@0.2" kuva.jpg 4 480   # koekuvat filmikehitettyinä
E=metsa ./elokuva/rinnan.sh "m01@0.5,m02@0.3:0.9 m06@0.2" kuva.jpg 4 480     # nopeat koekuvat: jokainen sana oma Blender, enintään kolme sanaa
./elokuva/liikearkki.sh metsa m03 .2 .95 18 kuva.jpg                 # yhden otoksen liike arkkina puolessa minuutissa
python elokuva/perustelu.py build/elokuva/aalto2                      # ohjaako musiikki kuvaa, molempiin suuntiin
LAITE=CPU ...                                                        # koekuva prosessorilla, kun näytönohjain renderöi
LAHI=wrist.L,0.5,20 ./elokuva/kokeile.sh ...                        # suurennos luun kohdalta (etäisyys m, kulma)
./elokuva/aja.sh mittaa.py build/elokuva/mit 110 d04,d09             # mittari
G=3 ./elokuva/luonnos.sh ulos.mp4 640x360 10 2 kansio "d01 d02"      # karkea video äänineen; jatkaa keskeytyneestä
python elokuva/soi.py ruudut kerros ulos [a03@0.1:0.5]               # musiikin valo valmiisiin ruutuihin; sitten kokoa.py ulos video.mp4 1
python elokuva/ajoitus.py video.mp4 ruudut [valokerros]             # ajoitus valmiista videosta, aina ennen kuin Niko näkee sen; valokerros = railojen oma kirkkaus polkaisuilla
./elokuva/katso.sh build/elokuva/kansio d04 arkki.jpg 12 4 480       # otoksen liike yhtenä arkkina
```
Blender 4.5 ajetaan aina käynnistimen kautta (skriptit hoitavat sen). Python: `.venv\Scripts\python.exe`. `aja.sh` päästää koko koneella enintään neljä Blenderiä kerralla (`BMAX`), muut jonottavat. Täysi koko renderöidään enintään kahdella rinnakkaisella Blenderillä (`jono.sh 2`): kun näytönohjaimen muisti (12 Gt) täyttyy, vauhti putoaa kymmenesosaan. `kokoa.py` sanoo VAJAA, jos ruutuja puuttuu: silloin videota ei näytetä.

## Levytila (Niko 27.12.2026: "mietit, mitä tiedostoja pitää ja mitä hävitetään")
- **Renderöityä ei säilytetä** (Niko 27.12.2026): "mitään renderöityjä ja muita väliaikaisia tiedostoja ei pidetä, koska ne voidaan aina renderöidä uudestaan koodista." Vedokset ja koekuvat poistetaan heti, kun niitä ei enää tarvita.
- **Kansiorakenne on sama kuin kaikissa Nikon projekteissa** (Heldenleben, Tapiola, Bach, Kokkonen), eikä uusia pääkansioita keksitä:
  `audio/` äänitteet · `analysis/` kuuntelu ja mittaus · `annotations/` tahdit, cuet, teemat · `models/` mallit · `docs/` suunnitelmat ja loki · `visual/` ja `render/` kuva (Kullervossa Blender-koodi on `elokuva/`, II osa `osa2/`) · `build/` generoitu välidata · **`runs/<versio>/` = versiot ja valmiit videot** · `output/` tilapäiset koekuvat.
- **Nikolle tuleva on `runs/`-kansiossa:** `runs/elokuva_v1/` (ensimmäinen lopullinen), `runs/elokuva_v2/` (karkea, jonka hän katsoi), `runs/elokuva_v3/` (nyt renderöityvä), `runs/osa2_tyylikoe/`. Kansio `katsottavaa/` oli oma keksintö ja on poistettu (27.12.2026). **Kaikki data pysyy tässä kansiossa, `F:\code\Sibelius-Kullervo`** (Niko 27.12.2026: "Ei missään muualla. Et levitä dataa minnekään muualle"): ei C-levylle, ei kotikansioon, ei Tempiin. Väliaikaiset menevät kansioon `build/` ja poistetaan, kun ne on käytetty.
- **Ennen isoa ajoa** lasketaan, paljonko se tuottaa, ja katsotaan vapaa tila. Alle 25 Gt vapaana F-levyllä: siivotaan ensin.
- **Pysyvää:** koodi, data, valmis video ja viimeisin hyväksytty versio ruuduista. **Väliaikaista:** koekuvat, ohjetiedostot (npz), EXR:t, vanhat kierrokset. Ne poistetaan samassa vaiheessa, kun kohta on päätetty, ei "myöhemmin".
- **Enintään kaksi kierrosta** ruutuja per jakso: uusin ja edellinen. II osan välidata (`build/osa2`) pysyy alle 10 Gt:n, ja sen sisältö on kirjattu `osa2/README.md`:hen.
- Toisen istunnon tai vanhan version kansiota ei poisteta kysymättä: ensin luettelo ja koot Nikolle.

## Git ja lähteet
- Haara `main`. Commit ja `git push origin main` jokaisen tarkastetun vaiheen jälkeen, kumpikin omana komentonaan (Nikon pysyvä lupa 7.12.2026). Ei force-pushia.
- `audio/`, `build/` ja `models/` eivät ole gitissä. Testiäänite ei mene julkaisuun; lopullinen ääni on Nikon oman orkesterin levytys.
- Vain vapaita aineistoja. Tekijät mainitaan `docs/VISIO.md`:n kiitoksissa.
