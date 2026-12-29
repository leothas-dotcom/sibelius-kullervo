# Kullervo, II osa: Kullervon nuoruus

Aloitettu 25.12.2026. **Vaihe 27.12.2026: tyylikoe 0:50–1:01 on tehty (`koe/`): kesäranta alkaa Halosen maalauksena, loitsun viisi ääntä piirtävät viisi ääriviivaa, ja taulu muuttuu Gallen-Kallelan maalaukseksi. Niko hyväksyi tyylin ja huomautti, ettei kuva reagoinut soittoon. Kohtaukset tehdään yksi kerrallaan; kohtaus 1 on `EHDOTUS.md`:n luvussa 4a.** Partituuria ei käytetä: vain julkiset lähteet ja ääni, merkitykset tulkitaan itse (Niko 27.12.). Niko: II osan on erotuttava I osasta selvästi, kansallisromanttinen maisema, musiikki ohjaa. Säännöt: `../docs/NIKO.md` voittaa kaiken. Vanha sivu (tarina ja 71 maalausta, muoto ja ajat vanhentuneet): https://claude.ai/artifact/3fRVnuckVX7c7bQ1cY3PPt

| Mitä | Missä |
|---|---|
| **Mitä kuuluu, kuka soittaa ja mitä se tarkoittaa** (ensin tämä): viiden äänen teema | `musiikki/kuunteluopas.md` |
| Toistuvat teemat, soittajat ja ajat (20 teemaa; toinen tarkistus kesken) | `musiikki/teemat.json` |
| **Tyylikoe:** `ranta.py` paikka, `hahmot.py` poika ja joutsenet, `kuvaa.py` renderöi ruudut ja ohjeet, `maalari.py` maalaa ne vedoiksi ja ääriviivoiksi | `koe/` |
| Kokeen alku ja loppu rinnakkain | `naytteet/tyylikoe.jpg` |
| **Tarkka kuuntelu:** 659 tapahtumaa, joilla on pysyvä tunnus ja äänestä mitattu hetki · opas niistä · työkalut | `musiikki/tapahtumat.json` · `kuunteluopas.md` · `opas.py`, `kuuntele.py`, `hetki.py` |
| **Levytys valitaan yhdestä paikasta:** `annotations/levytys_osa2.txt`, luetaan `levy.py`:n kautta. Uuden levytyksen ohje on siinä | `musiikki/levy.py` |
| **Käsis ja musiikki rinnakkain:** kohtaus kerrallaan mitä soi ja mitä näkyy, ja isot hetket ilman kuvaa | `musiikki/rinnan.py` |
| **Juonen hetket musiikista (cuet):** jokaisella käsiksen ajalla on nimi ja tapahtuma, josta aika tulee. `cue("puukko_ilmassa")` antaa sekunnin | `musiikki/cuet.json`, `cuet.py` |
| Musiikki ja tyyli yhtenä kuvana | `naytteet/musiikki_ja_tyyli.jpg` |
| **Käsikirjoitus: mitä pojalle tapahtuu, 0:00–14:02 (lue ensin)** | `KASIKIRJOITUS.md` |
| **Yksi kartta kaikista paikoista** (metreinä, reitit, auringon suunta, ristiriidat nykyiseen koodiin) | `kartta.json` |
| **Otoslista kohtauksiin 6–14 tekstinä** ja saumojen korjaukset | `otoslista_6_14.json` |
| Liikkeet ja tallenteet kohtauksiin 5–14 | `liikkeet_5_14.py` |
| Nikon huomiot ja korjaukset (4g), tyyli ja valo, vanhat luonnokset | `EHDOTUS.md` |
| Duuri ja molli koko osassa äänestä mitattuna | `musiikki/duuri_molli.json`, `duuri_molli.py` |
| Tyyli, valo, työtapa (vanhat tarinaluonnokset eivät ole voimassa) | `EHDOTUS.md` |
| Sibelius, vuoden 1892 arvostelut, tutkijat (osan kulku luvussa 1 on vanhentunut) | `tutkimus/musiikki_ja_aikalaiset.md` |
| Kuvataide, näyttämö, elokuva, animaatioesikuvat | `tutkimus/taide_ja_tulkinnat.md` |
| **Runot suomeksi ja englanniksi: mitä ne oikeasti sanovat** | `tutkimus/runot_suomi_englanti.md` |
| Suomalaisuus, Salonen ja ooppera, pohjoinen valo mitattuna, maalausten teemat | `tutkimus/suomalaisuus_valo_teemat.md` |
| Lapsuuden säkeet ja kehtolaulut (osin korjattu) | `tutkimus/kalevala_lapsuus.md` |
| Viitemaalaukset teemoittain, linkit | `tutkimus/viitekuvat.md` |
| Siveltimenvetojen näyte ja koodi | `naytteet/` |
| Hylätty versio 1 (puunukke, kehto) | `hylatyt/` |

**Missä tavarat ovat (kirjanpito, päivitetään samalla kun jotain syntyy tai poistuu):**

| Mitä | Missä | Koko | Säilytys |
|---|---|---|---|
| Levytyksen wav ja mittaukset | `build/berglund1970_osa2/` | 288 Mt | pysyvä, tarvitaan ajoitukseen |
| Kasvotallenteet (UpStory, BRED, BEAT, videot) ja niistä lasketut lihakset; lähteet `kohtaus1/kasvolahteet.md` | `build/osa2/kasvohaku/`, `build/osa2/mocap/` | noin 100 Mt | pysyvä |
| 12 viitemaalausta lapsista ja rannasta (artvee.com, vapaa aineisto) | `build/osa2/viitteet/` | 3 Mt | pysyvä malli pojalle |
| Heitto liikkeessä 0:04,5–0:10 | `runs/osa2_heitto/` | noin 6 Mt | Nikolle |
| Pojan kuva ja vertailu maalauksiin | `runs/osa2_poika/` | alle 2 Mt | Nikolle |
| Kohtaus 1, versiot 3, 4 ja 5 "Jonon viimeinen", ja kasvokoe | `runs/osa2_kohtaus1/` | 26 Mt | Nikolle |
| Kohtauksen 2 videot ja kohtaukset 1 ja 2 yhdessä | `runs/osa2_kohtaus2/` | noin 90 Mt | Nikolle |
| Kohtauksen 2 ruudut (k = renderöidyt, m = maalatut) | `build/osa2/ruudut2/` | noin 7,5 Gt | poistetaan, kun Niko on katsonut kohtauksen 2 |
| Kasvojen rigi ja liikekaappaukset | `build/osa2/kasvot2/` | noin 0,1 Gt | pysyvä |
| Kohtauksen 1 maalatut ruudut ja lähikuvan renderöinti (`kf`) | `build/osa2/ruudut/` | noin 0,4 Gt | poistetaan, kun Niko on katsonut kohtaukset 1 ja 2 yhdessä |
| Tyylikokeen video | `runs/osa2_tyylikoe/` | 12 Mt | Nikolle |
| Koodi: tyylikoe / kohtaus 1 (kesken) | `osa2/koe/`, `osa2/kohtaus1/` | pieni | gitissä |

Muualla koneella II osalla ei ole tiedostoja. Uudet ruudut: `build/osa2/ruudut/`, poistetaan, kun video on koottu.

## Näin kirjoitan käsikirjoituksen (opittu 29.12.2026)
Ensimmäinen koko käsis näytti valmiilta, ja jokainen aika osui musiikkiin. Silti pojassa ei ollut vihaa, isä oli vain tekstissä, loppu korjasi kaiken, ja kovimmassa kohdassa kuvassa oli pelkkää vettä. Olisin huomannut ne itse näillä kysymyksillä. Ne käydään läpi, kun käsis on kirjoitettu ja ennen kuin mitään rakennetaan.

**0. Tarina ennen kaikkea muuta** (Niko 29.12.). Kaunis kuvasto ei kanna, jos tarinaa ei ole. Ennen ensimmäistäkään kohtausta kirjoitan:
- *Yhden lauseen,* joka kertoo, mitä hahmolle käy ja mitä hän ei saa tai uskalla. Kuka tahansa ymmärtää sen ja tunnistaa sen omasta elämästään. I osa: hän on matkalla kotiin. II osa: poika hukkaa isänsä puukon eikä uskalla kertoa.
- *Mitä sillä yritetään välittää,* tavallisin sanoin.
- *Ketjun:* joka kohtaus alkaa sanalla "siksi". Miksi hän menee sinne, mitä hänelle käy, mitä siitä seuraa seuraavassa? Jos kohtauksen voi ottaa pois eikä mikään muutu, se lähtee. Sää, joka lyö häntä, ei ole tapahtuma, ellei hän mennyt sinne syystä ja ellei siitä jää jälkeä.
- *Mitä katsoja tietää ennen häntä.* Kun katsoja näkee vahingon ensin, huoleton leikki muuttuu jännittäväksi, ja hoksaus on yhteinen.
- *Hoksaukselle aikaa.* Musiikki ensin, sitten esine, valo ja mittakaava. Kasvot kantavat yhden tai kaksi tunnetta, eivät monimutkaista ajatusta.
- Nikon esimerkki on esimerkki. Otan siitä ajatuksen enkä tee siitä suoraan kohtausta.
**1. Kuka hän on?** Otan esiin Nikon omat sanat ja tutkimuksen (`EHDOTUS.md` luku 1, `tutkimus/`) ja etsin jokaiselle ydinasialle kuvan. Jos asia on vain johdannossa tai omassa perustelussani, se puuttuu.
**2. Sama idea käytetään kerran** (Niko 29.12.). Kun asia on tapahtunut ja katsoja on ymmärtänyt sen, se ei tapahdu uudestaan. Kirjoitan jokaisesta kohtauksesta yhden lauseen: mitä tässä käy hänelle? Jos kaksi lausetta on sama, toinen lähtee kokonaan, vaikka syy, paikka tai valo olisi eri.
- *Mitä tein väärin:* puukko katosi ensin heinään ja sitten järveen. Yksi katoaminen riitti kertomaan, että se on hänelle tärkeä. Kaksi valoa sammui peräkkäin (kodin ikkuna ja pihalamppu). I osassa avainta katsottiin kädessä kahdesti.
- *Milloin toisto saa jäädä:* kun se on taiteellisesti tarpeen. Musiikin teema palaa, ja kuva palaa sen mukana muuttuneena ja kertoo jotain uutta: niitty ylhäältä kolmesti (omat jäljet, toinen ura, koko reitti) tai käsi, joka alussa kurottaa ja lopussa pysähtyy. Syy kirjoitetaan `EHDOTUS.md`:n lukuun 4h.
- *Kun tarkistus liputtaa toiston, se poistetaan.* Sitä ei puolustella eikä pienennetä. Karsin puukon välähdyksiä, vaikka koko toinen katoaminen oli vika.
**3. Neljä lippua** (Niko 29.12.):
- *Epäselvä kuvasta.* Riisun käsiksestä kaiken, mikä ei näy, ja annan sen luettavaksi jollekulle, joka ei tiedä tarinasta mitään. Hän kertoo tarinan omin sanoin. Se, mitä hän ei kerro, ei ole kuvassa.
- *Toistuva.* Lasken, montako kertaa sama esine, valo, katse tai liike tulee. Kohta 2 kertoo, mitä sille tehdään.
- *Ilman vastinetta musiikissa.* Jokaisella teolla on syy juuri siinä hetkessä. Kuva ei ole kiihkeämpi kuin musiikki.
- *Musiikista puuttuva.* `musiikki/rinnan.py` luettelee isot hetket, joilla ei ole kuvaa. Jokainen katsotaan.
**4. Mitä hän tekee kovimmassa kohdassa?** Kun koko orkesteri lyö, poika näkyy ja tekee jotain. Aalto, salama ja auto ovat vastaus hänelle, eivät tapahtuma hänen tilallaan.
**5. Sama ääni on sama asia, ja se kehittyy.** Teemat luetellaan (`EHDOTUS.md` 4h). Kun teema palaa, sama kuva palaa muuttuneena.
**6. Lause alkaa, kuva alkaa.** Kuva vaihtuu lauseen ensimmäisestä sävelestä, ei keskeltä. Hiljaisuudessa mikään ei liiku. Hiljaisessa musiikissa yksi asia kerrallaan.
**7. Miksi hän menee sinne?** Jokaisella suunnanmuutoksella on syy, joka näkyy kuvassa juuri ennen.
**8. Loppu verrataan viimeisiin sointuihin.** Hiljainen molli ei korjaa kaikkea.
**9. Luonto toimii oikein.** Matkat kartasta, varjo lampun paikasta, vesi ja muta niin kuin oikeasti. Kun valokiila kääntyy, varjo ei liiku, vaan valo.
**10. Esine ei vaihda paikkaa leikkauksessa.** Kun puukko, tikku tai vaate on seuraavassa kuvassa eri paikassa, katsoja on nähnyt, kuka sen siirsi ja milloin hän ehti (Niko 29.12.: puukko makasi heinässä ja sekunnin päästä se oli tupessa). Jos otetta ei voi näyttää, hän on selin tai heinän takana niin kauan kuin se oikeasti kestää.
**11. Oma perustelu ei ole todiste.** Olin perustellut toisen katoamisen huolellisesti, ja silti se oli toistoa. Jos kolme lukijaa sanoo saman, he ovat oikeassa.
Tämä tehdään kerran, ja viat korjataan kerralla. Lukijoita ei kierrätetä uudestaan ja uudestaan.
12. **Uusi esine tai nimi haetaan ensin Nikon sanoista** (`grep` tiedostoon `docs/tuotanto.md`): onko hän jo nähnyt sen ja mitä hän sanoi. 29.12. tarra UNTAMO oli jo käsiksessä, kunnes löytyi, että hän oli torjunut sen 24.12.
13. **II osa pohjustaa osat III–V** viattomilla kuvilla, joita ei selitetä. Perustelu on taulukossa `EHDOTUS.md` 4h. Yksi asia näkyy kerran.

## Näin teen kohtauksen
Niko antaa suunnan, ja minä pidän huolen yksityiskohdista. Järjestys on kuuntelu → käsis → kuvat. Nämä ovat tapoja, eivät portteja: mikään ei pysäytä työtä, mutta näitä mietitään oikeasti.
- **Ennen kuin teen kuvaa, sanon yhdellä tavallisella lauseella, mitä hän tekee ja miksi.** Jos lausetta ei löydy käsiksestä, kirjoitan sen sinne ensin. Jos lause ei aukea ihmiselle, joka ei tiedä tarinasta mitään, idea on huono.
- **Jokainen kuva on taulu:** yksi aihe ja yksi tunne. Pelkkä kävely ei ole aihe.
- **Valo päätetään kuvan mukana:** missä aurinko on, mihin varjo lankeaa, mistä valo kimpoaa kasvoihin (`tutkimus/suomalaisuus_valo_teemat.md` luku 3).
- **Käytän sitä, mitä on jo tehty** (luettelo alla), sitten valmista kirjastoa, ja omaa koodia vasta viimeisenä.
- **Katson valmista kuvaa niin kuin vieras:** mitä siinä on ja miltä se tuntuu? Jos jokin näyttää oudolta (sieni, joka on käpy), se lähtee pois.
- **Mikään ei mene toisen läpi.** `kohtaus2/tikku.py valit <otokset>` mittaa hänet puita, kiviä ja maata vasten joka toisesta ruudusta ilman Blenderiä. Ajetaan aina ennen renderöintiä. Sama mittaa kädet ja puukon tupen omaa kehoa vasten. Pienet kirjaimet = kohtaus 1.
- **Jokaisella liikkeellä on tallenne:** luettelo `liikkeet_5_14.py` (kohtaukset 5–14, katsottu ja mitattu 28.12.). Uusi tallenne: `tikku.py koe 140_09@0.6:2.1`. Seisominen on aina `82_08`; `113_16` on olankohautus.
- **Kädet suoraan tallenteesta tai pois kuvasta.** Eleitä ei keksitä: jos tallennetta ei ole, asia kerrotaan kasvoilla, rajauksella tai leikkauksella.
- **Koodissa ei ole yhtään musiikin aikaa eikä tempoa. Ei yhtä ainutta, ei edes kokeessa** (Niko 23.12. ja 28.12.: "kaikki asiat tulee totta kai niistä cueista"). Hetki kirjoitetaan alusta asti `cue("hirvi_karkuun")`, sen sisäinen lyönti `cue("naksut_2", n=2)` ja liikkeen oma kesto siitä eteenpäin `cue("naksut_2", .23)`; syke tulee tahtikartasta (`puolinuotti(t)`). `cuet.py` kaatuu, jos koodissa on yksikin aika lukuna, ja `kovakoodi.py vaihda` muuttaa luonnoksen luvut cueiksi. Kun käsis, otos tai musiikin data muuttuu, ajetaan `musiikki/cuet.py`: se vertaa käsiksen jokaista aikaa cueihin, cueita tapahtumiin ja jokaista leikkausta mitattuun ääneen. Uusi hetki lisätään `cuet.json`:iin, sitten `cuet.py teot` ja `opas.py`.
- **Raakaversio ensin, ilman näytönohjainta:** `raaka.py arkki ulos.jpg D1,D2 4` piirtää otokset oikeassa maastossa, heinässä ja valossa, `raaka.py video ulos.mp4 D1,...` kokoaa ne musiikin päälle muutamassa minuutissa. Kuvakoot, paikat ja ajoitus päätetään siitä, ja vasta sitten renderöidään. Samat otostiedot menevät Blenderiin.
- **Makaava, istuva ja kaatuva** saa pätkäänsä `maassa=True` (tai `(alku, loppu)`): koko keho lepää maan pinnalla rinteen suuntaisesti (`liikkeet.lepaa_maassa`), ei vain jalat.
- **En jää hinkkaamaan.** Jos asia ei onnistu kahdella yrityksellä, vaihdan kuvakulmaa, leikkaan tai jätän pois. I osassa laiturin läpi mennyt jalka vei neljä tuntia.

## Yhteiset assetit (globaalit: katso tästä ENNEN kuin teet mitään uutta)
Kohtauksen omassa kansiossa saa olla vain otoslista, liikkeiden valinta ja se, mitä ei ole missään muualla. Kaikki muu tulee tästä. Uusi asia lisätään luetteloon samalla hetkellä.

| Asia | Yksi ja ainoa paikka | Kaksoiskappale, jota ei enää käytetä uuteen |
|---|---|---|
| Poika: keho, paita, tukka, kasvot, ilmeet | `kohtaus1/poika8.py`, `poika8_muoto.py`, `kasvot.py`, `kasvorigi.py` | `koe/poika.py`, `ilmeet.py`, `kasvosiirto.py` |
| Haarapääskyt | `kohtaus1/maalaus.py: linnut` (rata listana, jäävät puiden taakse) | poistettu 28.12. |
| Joutsenperhe | `koe/joutsen.py` | – |
| Iso mänty (ikihonka) | `koe/ranta.py: honka` (siemen, korkeus ja oksat vaihtelevat), kaarna `koe/valo.py: kaarna` | `metsa.py: manty` on nuori metsämänty |
| Metsän kuuset ja aluskasvit | `kohtaus2/metsa.py` | – |
| Heinäniitty, talo, polku, puuska, jälki | `kohtaus2/niitty.py`, `leikki.py` | `metsa.py: heina` (niityn reuna otoksessa C) |
| Järvi ja vesi | `kohtaus1/rantavesi.py: jarvivesi` = Blenderin Ocean-aallot ja oikea läpikuultava vesi (taitekerroin 1,333, humus tummentaa) | `rantavesi.vesi` (vanha), `metsa.py: jarvi`, `niitty.py: jarvi` (kaukana näkyvä pinta) |
| Isän puukko, tuppi ja vyö | `kohtaus1/poika8.py: _puukko_vyolle` (`h.puukko` ja `h.hela` piilotetaan, kun tuppi on tyhjä) | – |
| Postilaatikko (vain KALERVO) | malli I osasta, `elokuva/talo.py: postilaatikko`; 8:45 kansi ruostunut kiinni | nimeä UNTAMO ei käytetä missään (Niko 24.12.) |
| Mökin auto | tekemättä; näkyvissä vain valot, toinen kirkas ja toinen kellertävä: 7:31, 8:34, 11:52, 12:56 | – |
| Hirvi | `koe/hirvi.py` (seisoo paikallaan, vain pää kääntyy); paikka `kohtaus2/otokset.py: HIRVI` | – |
| Mäen laki ja järvimaa | `kohtaus2/maki.py` | – |
| Heinärinne alas rantaan | muoto `kohtaus2/otokset.py: korkeus("rinne")`, kivi `KIVI`; Blender-näyttämö tekemättä | – |
| Taivas ja kumpupilvet | `kohtaus1/maisema.py: pilvet` | – (niitty käyttää samoja) |
| Pilven varjo | `kohtaus2/maalaus.py: pilvi` | `kohtaus1/maalaus.py` 51,1 (varjo rannalta) |
| Aurinko | sama suunta ja lämpö: `maisema.valo`; lähikuvassa `aurinko_az` kääntää sen hänen taakseen samalta puolelta kuvaa | – |
| Valo ihmisessä | tukka `poika8.oikea_hius` (Principled Hair), iho `_kuultava_iho` (Subsurface), veden heijastus kasvoihin `maisema.vesivalo` | – |
| Valon värit maalarissa | `koe/valo.py: valaise` (joka aineella oma valon ja varjon väri) | – |
| Siveltimet | `kohtaus1/maalaa_kuva.py: SIVEL` (joka aineella oma mitattu veto, tarkkuus hahmon ympärillä) | – |
| Maalari: vedot, ääriviiva, roiske, rengas | `koe/maalari.py`, `kohtaus1/maalaa_kuva.py`, `maalaus.py` | – |
| Renderöinti, kokoaminen, tarkistus | `kuvaus.py`, `kohtaus1/kokoa.py` | – |

**Jatkuvuus, tarkistetaan jokaisesta leikkauksesta ennen renderöintiä:** sama paikka ja saman näköinen kasvusto · valo ja sää jatkuvat · kameran suunta jatkuu · hän jatkaa samasta asennosta ja samasta syystä · mikään ei tapahdu kahdesti.

**Kokeen ajo:**
```
BMAX=4 ./elokuva/aja.sh ../osa2/koe/kuvaa.py <ruudut> 560 1440x960 16 0:259:2
.venv/Scripts/python.exe osa2/koe/maalari.py <ruudut> <maalatut> 0:259:2     # lisää halonen tai gallen = koko pätkä yhdellä tavalla
```

**Kohtaus 1, "Jonon viimeinen" (0:00–0:53,4), `osa2/kohtaus1/`:** kaikki ohjataan tiedostosta `otokset.py` (yhdeksän otosta a–i: tallenne, paikka, kamera, joutsenten yhteinen reitti `REITTI`, pääskyset, kamera-ajo). Järjestys: kartta → raakaversio → maalaus.
```
BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/kartta.py build/osa2/ruudut/kartta 200                   # reitit; sitten sama tiedosto: kartta.py piirra <kansio> <kuva>
bash osa2/aja.sh "c d A B" luonnos              # raakaversio ilman maalausta (LAHDE=r kokoa.py); pienet = kohtaus 1, isot = kohtaus 2
JONOT=2 bash osa2/aja.sh "c d A B"              # täysi koko ja maalaus; muuttuneen otoksen k- ja m-kansiot poistetaan ensin
.venv/Scripts/python.exe osa2/kohtaus1/kokoa.py arkki build/osa2/ruudut/arkki.jpg 26 38 .5
.venv/Scripts/python.exe osa2/kohtaus1/kokoa.py runs/osa2_kohtaus1/kohtaus1_v2.mp4
```
`maisema.py` paikka (tyylikokeen ranta: honka, kanerva, järvi, harju, kumpupilvet; lisäksi niemi ja metsänreuna) · `rantavesi.py` hiekkapohja, kivet, vesi · `liikkeet.py` pojan liike tallenteesta rannalle · `kartta.py` reitit ylhäältä · `poika8.py` + `poika8_muoto.py` vartalo ja paita (laskokset muotoiltu, kangasta ei lasketa; paita housuissa) · `kuvaus.py` renderöijä · `kasvokirjasto.py`, `kasvosiirto.py`, `ilmeet.py` oikeiden lasten ilmeet pojan lihaksiksi · `otokset1.py` soitetut tapahtumat datasta · `maalaa_kuva.py` yksi ruutu tauluksi, `maalaus.py` otos (renkaat, roiskeet, tuuli, valo) · `kokoa.py` video, nimi ja kamera-ajo ison taulun yli. Kiveä ei näytetä kädessä.

**Kohtaus 5, "Hirvi ja mäki" (1:54–2:57), `osa2/kohtaus5/`:** 22 otosta (D1–D21) neljässä tiedostossa: `a_metsa`, `b_nousu`, `c_laki`, `d_rinne`. Ne lisätään itsestään kohtauksen 2 luetteloon. Lisäkentät `hirvi`, `koivu`, `lako`, `ura`, `tuppi`, `irti` osaa vasta `raaka.py`; Blender-puoli tehdään, kun raakaversio on hyvä.

**Kohtaus 2, "Kymmenen tikkua" (0:53,2–1:54,5), `osa2/kohtaus2/`:** hän leikkii kymmentä tikkua laudalla yksin niin kuin muita olisi, ja jää lopulta itse piiloon odottamaan, että joku etsisi. Kaikki ohjataan tiedostosta `otokset.py` (otokset L A B C P K T U O V). `liikkeet.py` liike tallenteista · `tikku.py` tikku-ukko ja mittaukset ilman Blenderiä · `metsa.py`, `niitty.py` paikat · `leikki.py` lauta, tikut, puuskat, jälki heinässä · `maalaus.py` maalari, linnut huudoilla ja pilven varjo mollissa.
```
.venv/Scripts/python.exe osa2/kohtaus2/tikku.py tarkista LPKTUOV                                  # aina, kun liike muuttuu; ensin: tikku.py reitit
LAITE=CPU LUONNOS=1 bash osa2/yksi.sh ../osa2/kohtaus2/kuvaus.py build/osa2/ruudut2/rP 2400 P .5 6 0:999:4      # raakaversio, yksi Blender kerrallaan
bash osa2/aja.sh "A B C P K T U O W V"                                                              # sama ajo molemmille kohtauksille
KOHTAUS=2 LAHDE=r .venv/Scripts/python.exe osa2/kohtaus1/kokoa.py <ulos.mp4>                       # KOHTAUS=12 = molemmat kohtaukset
```
**Kasvot (28.12.):** `kohtaus1/kasvot.py` + `kasvorigi.py`: 52 ARKit-ilmemuotoa, joita ajaa oikean ihmisen ilme videolta mitattuna (`build/osa2/kasvot2/liike/`, 17 tallennetta; lähteet ja lisenssit `kohtaus1/kasvolahteet.md` ja kansion `lahteet.md`). Otokseen `ilme=[(musiikin hetki, "sammuu_kaukaisuus", tallenteen hetki)]`; lähikuvassa `aurinko=(.60, 9)` ja `heijaste`, muuten matala aurinko polttaa puolet kasvoista. Käsin tehdyt muodot (`ilmeet.py`, `kasvosiirto.py`) eivät toimineet: hymy jäi suuhun. Kansiosta `build/osa2/kasvot2` ei saa poistaa: arkit52.npz, arkit52_ict.npz, liike, mittaus, haku, rigi.

**Seuraavaksi:** Nikon sanat videosta `runs/osa2_kohtaus2/kohtaukset_1_ja_2.mp4` (kohtaus 1 versio 5 = uudet kasvot lähikuvassa, kohtaus 2 versio 1). Sitten kohtaus 3 samalla työtavalla (EHDOTUS 2b): ensin kuunteluopas kohdasta 1:54, yksi hahmo, yksinkertainen idea.
**Opit 28.12.:** `kohtaus1/maalaus.py` ohittaa valmiit ruudut, joten uudet maalataan omaan kansioon ja vaihdetaan · valmis video katsotaan aina itse videosta, ei ruuduista · maalarin valo ei saa seurata ruudun mitattua kirkkautta, kun hän juoksee: paita vilkkui · karkea versio prosessorilla (.5, 6 näytettä) kesti 25 min ja näytti jo kaiken olennaisen · `kokoa.py tarkista <video>` mittaa leikkaukset ja äänen.

**Aloituslause uuteen sessioon:** "Jatka Kullervon II osaa. Lue `docs/NIKO.md`, `osa2/KASIKIRJOITUS.md` ja `osa2/README.md`. Tee README:n seuraava askel."

I osan muistioihin löytyi viisi korjausta: `tutkimus/musiikki_ja_aikalaiset.md`, luku 6 loppu. Niitä ei ole viety I osan tiedostoihin, koska toinen istunto työstää niitä.
