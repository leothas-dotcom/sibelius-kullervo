# Miltä kuva näyttää ja miten se tehdään

Tarina on `KASIKIRJOITUS.md`:ssä, tiedostot ja tila `README.md`:ssä. Tässä on vain voimassa oleva tapa. Kun jokin muuttuu, vanha rivi korvataan.

## 1. Tyyli (Niko hyväksyi 27. ja 28.12.: "liikkuva maalaus")
- **Elävä taulu.** Halonen, Gallen-Kallela, Edelfelt ja Järnefelt: harju, nousevat kumpupilvet, ikihongat, pohjoinen ilta. Ei I osan ilmettä, ei linssiä, ei syväterävyyttä.
- **Tyyli vaihtuu valon mukaan:** auringossa pehmeä Halonen ilman ääriviivoja, varjossa Gallen-Kallelan tumma ääriviiva. Metsässä viiva vahvistuu, kun sama sävelmä palaa kovempana. Kohtaus 1 on kokonaan Halosta.
- **Vedot vaihtuvat aineen mukaan** (luku 3). Tarkkaa siellä, minne katsotaan, ja suttuisempaa taustalla.
- **Kuva:** 960x640 (3:2), 24 kuvaa sekunnissa. Maalattu ruutu vaihtuu 12 kertaa sekunnissa, kiven heitossa joka kuvalla. Pojan asento pysyy samana 2–6 kuvaa (`piirros.pida`), niin kuin Disneyn läpipiirretyssä animaatiossa.
- **Kamera seisoo jokaisessa otoksessa.** Liike tehdään rajauksella: kuva maalataan isompana, ja rajaus liukuu sen yli (`ajo`). Suunta jatkuu leikkauksen yli.
- **Poika on kahdeksan koko osan ajan.** Päämalli Edelfelt, *Leikkiviä poikia rannalla* 1884: laiha, pitkäraajainen, valoreunus tukassa ja hartioissa. Halonen, *Poika rannalla*: melkein valkoinen lyhyt tukka, ohut paita housuissa, polviin kääritty lahje. Gallen-Kallela, *Poika ja varis* 1884: tunne on asennossa ja sivuprofiilissa. Schjerfbeck, *Pellavapäinen poika*: kasvot isoina yksinkertaisina muotoina. Paita myötäilee kehoa eikä ole pussi (Niko 27.12.).
- **Joutsen** valokuvien mitoista: pitkä matala vartalo, paksu suora kaula. Ei saa muistuttaa flamingoa (Niko 28.12.).

## 2. Valo päätetään ensin
Kysymykset ennen jokaista kuvaa: missä aurinko tai lamppu on, mihin se osuu, mihin varjo lankeaa, mistä valo kimpoaa kasvoihin?
- Samassa kuvassa on oikea tumma ja oikea vaalea: tummin L 4–12, tummaa noin neljäsosa. Jokin reuna hehkuu. Aurinko on harvoin kameran takana.
- Valo on lämmin, ja varjo on **eri värinen**, ei vain tummempi. Kesän varjo on pehmeä eikä koskaan musta, koska taivas valaisee sen.
- Iho pysyy lämpimänä varjossakin. Kylmässä kuvassa on **yksi** lämmin asia: kodin ikkuna tai etsijän lamppu.
- Aineet: heinä kuultaa kärjistä, tyvi on sinivihreä · metsässä valo on läikkinä, ja läikät lisääntyvät niittyä kohti · männyn runko valossa oranssi, varjossa violetinruskea · veden Blender laskee itse, eikä sen päälle maalata · tukka ja iho päästävät valoa läpi · paidan varjo on taivaan sinistä.

**Aurinko elokuun lopussa** (suunnat ja selitykset `kartta.json`, kenttä `aurinko`):
| Kohtaus | Korkeus | Varjo / esineen pituus | Huomio |
|---|---|---|---|
| 1 | koodissa 16°, kartassa 10° | 3,5 | vastavalo järven yltä |
| 2–4 | 10° | 6 | sama aurinko koko ajan |
| 5 | 10–8° | 6–7 | laella suoraan järven yllä |
| 6 | 6–3° | 10–19 | kuusten varjo nousee rinnettä |
| 7 | 3–2° | yli 19 | pilvi peittää auringon 5:21 |
| 8 | laskenut | – | ensin salamat, 7:13 kodin ikkuna |
| 9–13 | yö | – | melkein täysi kuu: 8:11 matalalla metsän takana, 10:14 alkaen järven yllä. Lisäksi yksi lamppu kerrallaan: kodin ikkuna tai etsijän taskulamppu |
| 14 | nousee metsän takaa | – | valo yltää lintuihin, ei häneen |

**Värejä maalauksista** (viitteeksi): iltataivas `#d68632`, vesi silloin `#4b455c` · auringonsilta `#e3c87f`, kaukoharju `#31719d` · kumpupilvi valo `#d9cebc`, varjo `#a79c98`, taivas `#5e7fa6` · liekki `#8a5244`, savu `#a8a8a8`, kasvot tulen valossa `#7b5845` · vastavalossa posken varjo `#a17052`, hiusten reuna `#d1c5b0`. Lisää: `tutkimus/suomalaisuus_valo_teemat.md` luku 3.

## 3. Vedot aineittain
Malli: pituus x leveys promilleina kuvan leveydestä, ja kuinka samansuuntaisia vedot ovat (0–1). Koodissa `kohtaus1/maalaa_kuva.py: SIVEL` (iho ja paita taulukossa `V`); siellä luvut ovat pisteitä 1440 pisteen leveydellä, eivät samoja kuin alla.

niitty 12–15 x 7, 0,28 (lyhyitä läiskiä sekaisin) · ruohonkorsi 10 x 4,5, 0,36 (vain lähellä) · vesi 22–26 x 5–6, 0,62 (vaakaan) · runko 40 x 10, 0,47 (runkoa pitkin) · lehdet 9 x 4, 0,27 (täpliä) · kivi 22–29 x 7–9, 0,37–0,58 (muodon mukaan) · taivas 34 x 12, 0,19 (isoja, melkein ilman eroa) · paita 27 x 5, 0,47 (laskoksen suuntaan) · iho 23 x 8–9, 0,29–0,51 (sulaa yhteen).

- Vedossa on kaksi maalia: toinen reuna vaaleampi ja lämpimämpi, toinen tummempi ja viileämpi. Ei ihossa.
- Juoksussa maalarin valo ei seuraa ruudusta mitattua kirkkautta, muuten paita vilkkuu. Valo vaihtuu kerran, kun hän siirtyy varjosta aurinkoon (`kohtaus2/maalaus.py: valossa`).
- Ei samankokoisia läiskiä joka paikassa (näytti laatikoilta) eikä pelkkiä pitkiä viivoja.

## 4. Näin teen kohtauksen
1. **Yksi tavallinen lause:** mitä hän tekee ja miksi? Lause löytyy käsiksestä. Jos ei, se kirjoitetaan sinne ensin.
2. **Jokainen kuva on taulu:** yksi aihe ja yksi tunne. Valo päätetään sen mukana.
3. **Katson, onko se jo tehty** (luku 6). Sitten valmis kirjasto, viimeisenä oma koodi.
4. **Liike tallenteesta, omassa vauhdissaan.** Luettelo `liikkeet_5_14.py`. Uusi kokeillaan: `tikku.py koe 140_09@0.6:2.1`. Seisominen on aina `82_08`, ei `113_16`, vaikka `docs/palaute.md` neuvoo sen I osaan: se on olankohautus ja näytti käsien tärinältä. Makaava, istuva ja kaatuva saa merkinnän `maassa=True`.
5. **Mikään ei mene läpi:** `tikku.py valit <otokset>` mittaa hänet puita, kiviä, maata ja omaa kehoa vasten ennen renderöintiä.
6. **Koodissa ei ole yhtään musiikin aikaa.** Hetki on `cue("hirvi_karkuun")`, sen sisäinen lyönti `cue("naksut_2", n=2)` ja liikkeen oma kesto siitä eteenpäin `cue("naksut_2", .23)`. `cuet.py` kaatuu, jos koodissa on yksikin aika lukuna.
7. **Yksittäinen maalattu koekuva jokaisesta muuttuneesta kuvasta** (luku 9: noin minuutti prosessorilla). Liike ja rajaus katsotaan ensin ilman Blenderiä (`tikku.py`). Ensimmäinen koekuva verrataan rinnakkain hyväksyttyyn kuvaan samasta paikasta: maisema, valo ja poika ovat samat. Karkeaa versiota ei tehdä eikä näytetä.
8. **Koko kohtaus ajetaan vasta, kun Niko on antanut luvan.** Valmis video katsotaan aina itse videosta, ei ruuduista: `kokoa.py tarkista <video>`. Seuraava kohtaus alkaa, kun edellinen on hyväksytty.
9. **Yksi korjaus.** Jos se ei riitä, vaihdan kuvakulmaa, leikkaan tai jätän pois.

**Jokaisesta leikkauksesta:** sama paikka ja kasvusto, sama valo ja sää, suunta jatkuu, hän jatkaa samasta asennosta, mikään ei tapahdu kahdesti.

## 5. Kosketusta ei näytetä, se kerrotaan
Käsi ja esine eivät ole samassa lähikuvassa. Eleitä, sormia ja otteita ei keksitä. Keinot: leikkaus äänellä suoraan seuraukseen · selkä kameraan · rajaus hartioista ylös · pieni siluetti kaukana · pelkkä jälki · siveltimenveto, joka tekee teon. Ilme kantaa yhden selvän tunteen, muuten kauempaa tai sivulta. Suu pysyy kiinni, paitsi kun hän nauraa tai huutaa.

**Ilme valitaan luettelosta** `build/osa2/kasvot2/liike/lahteet.md` (tunne, mitä tapahtuu ja millä sekunnilla) ja soitetaan omassa vauhdissaan. Ei toimi: käsin tehdyt ilmeet, pelkän suun hymy (virne), kulmien painuminen hymyssä (ovela), hämmästys suun aukaisulla (haukkoo henkeä).

## 6. Yhteiset assetit
Jokainen asia tehdään kerran ja käytetään joka kohtauksessa. Se saa vaihdella (siemen, korkeus, oksat), mutta sitä ei rakenneta uudestaan. Uusi asia lisätään tähän samalla hetkellä.

| Asia | Missä | Huomio |
|---|---|---|
| Poika: keho, paita, tukka | `kohtaus1/poika8.py` | pohja `koe/poika.py`, mitat `poika8_muoto.py` |
| Kasvot ja ilmeet | `kohtaus1/kasvot.py`, `kasvorigi.py` | otokseen `ilme=[(hetki, "sammuu_kaukaisuus", tallenteen hetki)]`; lähikuvassa `aurinko=(.60, 9)` ja `heijaste` |
| Isän puukko, tuppi ja kannin | `kohtaus1/puukko.py` | aikuisen puukko: kahva 11 cm, terä 10,5 cm, tupessa nimi KALERVO. Riippuu vyöstä ja heiluu omalla painollaan (`poika8.py: esita`, toisella kerralla `pidot=jj`). Tyhjä tuppi `h.tyhjenna(...)`, märät vaatteet `h.kastu(...)`. Vain puukossa on messinkiä, joten tyhjä tuppi ei kiillä. Maalarille numero 16 |
| Järven pohja ja hiekkareuna | `kohtaus1/jarvenpohja.py` | rinne, ahvenvidat, valoverkko, kamera ja puukon lepoasento. Sama kuva joka kerta, kun tarina palaa tänne; vain valo vaihtuu (`teho`, `hamara`) |
| Haarapääskyt | `kohtaus1/maalaus.py: linnut` | samat kohtauksissa 1 ja 2, Nikon kehumat |
| Joutsenperhe | `koe/joutsen.py` | |
| Hirvi | `koe/hirvi.py` | seisoo, vain pää kääntyy |
| Iso mänty ja kaarna | `koe/ranta.py: honka`, `koe/valo.py: kaarna` | nuori metsämänty: `metsa.py: manty` |
| Kuuset ja aluskasvit | `kohtaus2/metsa.py` | |
| Niitty, polku, jälki heinässä, lauta, tikut | `kohtaus2/niitty.py`, `leikki.py` | niityn talo on **pojan koti**, ainoa talo. Siitä puuttuvat ikkuna rannan puolelle, ovi, porras ja piha |
| Mäen laki ja järvimaa | `kohtaus2/maki.py` | |
| Heinärinne | `kohtaus2/otokset.py: korkeus("rinne")` | vain maan muoto, näyttämö tekemättä |
| Järvi ja vesi | `kohtaus1/rantavesi.py: jarvivesi` | Blenderin aallot; `rantavesi.vesi`, `metsa.jarvi` ja `niitty.jarvi` ovat vain vanhoja otoksia varten |
| Taivas ja kumpupilvet | `kohtaus1/maisema.py: pilvet` | |
| Aurinko ja valo | `kohtaus1/maisema.py: valo`, `vesivalo` | |
| Pilven varjo | `kohtaus2/maalaus.py: pilvi` | |
| Valon värit, siveltimet, maalari | `koe/valo.py`, `kohtaus1/maalaa_kuva.py`, `koe/maalari.py` | |
| Postilaatikko | malli I osasta: `elokuva/talo.py: postilaatikko` | vain nimi KALERVO; pihan reunassa 8:57 |
| Etsijän taskulamppu | tekemättä | 7:20–13:53. Kantaja ei näy: kameraan päin häikäisy, lähellä vain valo rungoissa ja heinässä. Lamppu nousee joka huudolla. Kiertävät runkojen varjot kokeillaan lyhyellä pätkällä ennen kohtausta 9, ettei maalaus vilku |
| Tuuhea kuusi, oksat maassa | tekemättä | 7:45–8:02, poika istuu sen alla |
| Kodin huone ikkunan läpi ja isän valokuva | tekemättä | 9:17–10:06: pöydällä lasi maitoa, lautanen, kokonainen leipä. Valokuva on peräseinällä kaukana pöydästä ja näkyy läheltä vain 9:34–9:36: I osan aikuinen Kullervo ison männyn vieressä, puukko vyöllä keskellä kuvaa, kasvoista ei saa selvää |
| Hengityksen huuru | malli I osasta: `elokuva/huuru.py` | 8:43 hirvi, 10 poika, 12:44 kaksi huurua männyn eri puolilla |
| Silkkiuikku | tekemättä | 4:54, pieni siluetti kaukana selällä |
| Särkkä, syvä reuna, muta, iso aalto | tekemättä | kokeillaan ennen kohtausta 7 |

**Itse mallinnetut:** puukko ja tuppi, ahvenvidat, joutsenet, hongat, pilvet ja paidan laskokset. Nikon sääntö 29.12. (I osan villapaidasta): valmis malli ennen omaa koodia, eikä sitä paikata koodilla; vaatteen laskokset vain kangaslaskennasta. Hyväksyttyihin ei kosketa pyytämättä, mutta uuteen asiaan haetaan ensin valmis. Levyllä ei ole valmista puukkoa eikä vesikasvia, ja lataamiseen kysytään lupa.

## 7. Nikon huomiot
**Katselu 29.12. ilta, karkeat koekuvat koko osasta: hylätty.** Maisema ja Kullervo olivat eri näköiset kuin yhdessä tehdyissä kuvissa. Kohtaukseen 1 piti lisätä vain puukko. Hyväksytty näkö on videossa `runs/osa2_kohtaus2/kohtaukset_1_ja_2.mp4` ja valokokeessa `runs/osa2_valo/vedos_2.jpg`; jokainen uusi kuva verrataan niihin.

**Kehuttu, ei muuteta (28.12.):** maalaustapa kokonaan · alun maisema · pääskyt ja niiden vedenrenkaat · juoksu, pelto ja askeleet pellossa · tikut laudalla 1:29. Valo- ja vetokoe 28.12.: "näyttää tosi hyvältä ja toi suunta".

**Katselu 28.12. klo 14, kohtaukset 1–4.** Korjaukset ovat koodissa, mutta niitä ei ole renderöity, joten Niko ei ole nähnyt niitä.
| Kohta | Huomio | Korjaus |
|---|---|---|
| 0:15 | kivi hidastuu vedessä | hypyt lyhenevät ja mataloituvat |
| 0:17–0:31 | hän vain kokee asioita | loiske tuo joutsenet hänen luokseen, ja hänen askeleensa saa ne kääntymään |
| 0:40 | ilme on karmiva | yksi tunne: hiljainen pettymys, ei hampaita, katse sivulta tai viistosti |
| 0:44 | kädet tärisevät ja menevät paidan läpi | hän vilkuttaa, tallenteesta |
| 0:53 | varjosta ei voi mennä aurinkoon | sama pilvi jatkuu metsän varjoon |
| 0:57 | uudet linnut | samat pääskyt kuin alussa |
| 0:59 | eikö hän etsi jotain? | hän katsoo puun taakse, siellä ei ole ketään |
| 1:15 | kameran suunta hyppää | kamera jatkaa oikealle |
| 1:42 | pää liikkuu liian nopeasti | yksi hidas kurkistus |
| 1:48 | loppuun lähikuva | kasvot rungon takaa: kukaan ei tullut |
| koko osa | jotkut liikkeet liian nopeita | tallenteet omassa vauhdissaan |

## 8. Mitä kohtauksista puuttuu
Kohtausten 1–4 maalattuja ruutuja ei ole tallessa, vain videot. Muuttunut otos renderöidään ja maalataan uudestaan.
| Kohta | Tila |
|---|---|
| kohtaus 1, puukko | valmis koodissa ja koekuvissa: `k` 0:28 läheltä takaa, `e` 0:36 humpsahdus, `p` 0:38 järven pohja; `f`, `g`, `h` tyhjä tuppi ja märät housut. Kävely `k`, `d` ja `e` on yhtä matkaa, ja askel tyhjään osuu hetkeen `vesi_liian_syvaa` |
| kohtaus 1, muu | katselun 28.12. korjaukset (luku 7) ovat koodissa, eikä niitä ole vielä ajettu videoksi |
| kohtaus 2 | tuppi on jo tyhjä; housut ovat vielä 0:53 märät, se puuttuu |
| N–V 1:16–1:54 | 1:16 lauta ja heinässä olevat tikut saavat näkyä |
| pilvi | `kohtaus2/otokset.py: PILVI`: viimeinen väli päättyy 1:54, ei 3:17. Rinteelle oma väli cuesta `varjo_liukuu_rinteen_yli` |
| kohtaus 5 | `hirvi`, `koivu`, `lako`, `ura` ja `poika=False` puuttuvat, samoin näyttämö `rinne`; `kokoa.py` ei lue luetteloa `JARJESTYS5` |
| kohtaukset 9–14 | tarina hyväksytty 29.12.; kuvaluettelo ja koodi tehdään, kun kohtaus on vuorossa |
| maasto | `kartta.json` voittaa koodin (luettelo kartan kohdassa `ristiriidat_nykyiseen_koodiin`) |

## 9. Komennot (Git Bash, projektin juuresta)
```
.venv/Scripts/python.exe osa2/musiikki/cuet.py                       # aina, kun käsis, otos tai data muuttuu: ajat, leikkaukset, tiedostoluettelo
.venv/Scripts/python.exe osa2/musiikki/cuet.py teot && .venv/Scripts/python.exe osa2/musiikki/rinnan.py      # käsis muuttui
(cd osa2/musiikki && PYTHONIOENCODING=utf-8 ../../.venv/Scripts/python.exe opas.py)      # kuunteluopas uudestaan
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py valit k          # yksi otos kerrallaan, pienet kirjaimet = kohtaus 1: läpimenot; tallenteet 10 = kohtauksen liikkeet; koe 26_09@0.9:2.4
# yksi maalattu koekuva: otos k, ruudut 10, 40 ja 66 (hetki = otoksen alku + ruutu/24). Prosessorilla I osan rinnalla, odottaa vuoroaan
LAITE=CPU bash osa2/yksi.sh ../osa2/kohtaus1/kuvaus.py build/osa2/ruudut/rk 2400 k 1 24 10,40,66 && .venv/Scripts/python.exe osa2/kohtaus1/maalaus.py k build/osa2/ruudut/rk build/osa2/ruudut/mk kaikki
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py reitit && .venv/Scripts/python.exe osa2/kohtaus2/tikku.py tarkista BPKTUOWV      # kun kohtausten 2–4 liike muuttuu: jäljet heinässä
# Nikon lupa ensin, myös luonnokseen:
bash osa2/aja.sh "c d A B" luonnos                                   # karkea Blenderillä; ilman sanaa luonnos täysi koko ja maalaus
LAITE=CPU LUONNOS=1 bash osa2/yksi.sh ../osa2/kohtaus2/kuvaus.py build/osa2/ruudut2/rP 2400 P .5 6 0:999:4      # yksi otos prosessorilla
.venv/Scripts/python.exe osa2/kohtaus1/kokoa.py arkki ulos.jpg 26 38 .5      # valmiit ruudut arkkina
KOHTAUS=12 .venv/Scripts/python.exe osa2/kohtaus1/kokoa.py <ulos.mp4>        # video; LAHDE=r karkeasta, tarkista <video> mittaa leikkaukset ja äänen
```
Pienet kirjaimet ovat kohtaus 1 ja N–W kohtaukset 2–4. D1–D20 (kohtaus 5) toimivat vasta `tikku.py`:ssä. `maalaus.py` ohittaa valmiit ruudut, joten muuttuneen otoksen kansiot poistetaan ensin. Metsäotoksen läpimenomittaus tarvitsee puiden paikat, jotka syntyvät metsän renderöinnissä (`ruudut2/*/puut.npz`).

## 10. Lopputekstit ja lisenssit
**Pakolliset:**
- Liike: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- Paita: "elvs_male_boho_top1", Elvaerwyn, MakeHuman Community, CC BY, muokattu.
- Hirvi: muotoiltu mallista "Low Poly: Reindeer - Anim Test", best3deu, Sketchfab, CC BY 4.0, muokattu.
- Maasto: Maanmittauslaitos, Korkeusmalli 10 m, CC BY 4.0.
- Kasvojen ilmemuodot: ICT-FaceKit, USC Institute for Creative Technologies, MIT, https://github.com/USC-ICT/ICT-FaceKit.

**Vapaat, mainitaan silti:** MakeHuman ja Faceunits 01, Mika Suominen (CC0) · kasvojen liike Pexels-videoista: Karola G, Artem Podrez, Ron Lach, Mikhail Nilov, Ksenia Chernaya, Pavel Danilyuk ja muut. Vain liike on tallessa. Pexels-videota ei saa jakaa sellaisenaan eikä tunnistettavaa ihmistä esittää huonossa valossa. Tallennekohtainen luettelo: `build/osa2/kasvot2/liike/lahteet.md`.

**Vain jos vanha versio julkaistaan** (kasvokoe, kohtaus 1 v3–v4): UpStory, Marc Fraile, 10.5281/zenodo.15391848, ja BRED, Filntisis ym., 10.5281/zenodo.3233060, molemmat CC BY 4.0. Jos `vara_*_cc`-ilmeitä käytetään: MAPESESmile, Miquel Mascaró Oliver, CC BY 4.0.

**Tarkistamatta:** lapsen hiusmallin alkuperä. I osan aikuisen tukka on CC BY-NC eli vain ei-kaupalliseen käyttöön.
