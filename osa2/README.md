# Kullervo, II osa "Kullervon nuoruus": tästä aloitetaan

**Tila 29.12.2026 ilta.** Rakennetaan **yksi kohtaus kerrallaan** maalattuna, niin kuin I osa tehtiin (Niko). Työn alla on **kohtaus 1**. Isän puukko on nyt 3D-mallissa ja heiluu vyöllä, ja käsiksen kolme puuttunutta hetkeä ovat koodissa ja maalattuina koekuvina: 0:28 puukko läheltä takaa, 0:36 humpsahdus, 0:38 puukko järven pohjaan. Koekuvat Nikolle: `runs/osa2_kohtaus1/koekuvat_puukko/`. Kohtausta ei ole ajettu videoksi. Tyyli, maisema, valo ja Kullervo ovat hyväksytyt eikä niihin kosketa.

**Tarina on kirjoitettu uusiksi 29.12. ilta** Nikon pyynnöstä ("Mitä hän sitten tekee koko leffan ajan?"). Tuli, tikkujen toinen kerta, naapurin mökki, auto ja Untamon varjo ovat poissa. Päivällä poika leikkii, illalla etsii puukkoa, yöllä häntä etsitään, aamulla hän saa puukon. Käsis, 266 hetkeä, kartta, liikkeet ja kuvaluettelo (kohtaukset 6–8) ovat samaa tarinaa. **Niko hyväksyi sen samana iltana** ("Tarina kelpaa"), joten sitä ei muuteta omin päin.

**Seuraavaksi:**
1. Nikon sanat koekuvista `KUVA.md` lukuun 7. Korjataan vain se, mistä hän huomauttaa.
2. Kun Niko antaa luvan ja I osan ajot ovat valmiit: kohtaus 1 kokonaan (`aja.sh "a b c k d e p f g h"`), video ja `kokoa.py tarkista`.
3. Kun kohtaus 1 on hyväksytty: kohtaus 2 samalla tavalla.
4. Muut kohtaukset järjestyksessä, yksi kerrallaan. Ennen kohtausta 7 kokeillaan vesi (hyppy, painuminen, muta, iso aalto) ja ennen kohtausta 9 taskulampun valo metsässä.

Kuvia ei ajeta ilman Nikon lupaa (hän sanoi 29.12. illalla: ei vielä).

## Luen nämä, tässä järjestyksessä
1. `../docs/NIKO.md`, luku "II osa": mitä Niko haluaa. Voittaa kaiken.
2. `KASIKIRJOITUS.md`: mitä tapahtuu, ja lopussa miksi.
3. `KUVA.md`: miltä se näyttää ja miten se tehdään.
4. `musiikki/kuunteluopas.md`, työn alla oleva kohta: mitä soi.

Muuta ei tarvitse lukea ennen työtä.

## Mihin kirjoitan mitäkin
| Kun | Kirjoitan tähän |
|---|---|
| Niko sanoo pysyvän toiveen, kiellon tai työtavan ("aina näin") | `../docs/NIKO.md`, luku "II osa"; jos se muuttaa tekemisen vaiheita, myös `KUVA.md` luku 4 |
| Niko huomauttaa kuvasta tai videosta, tai kehuu | `KUVA.md` luku 7 |
| Nikon sanat sanatarkasti | `../docs/tuotanto.md` (loki, ei ohje) |
| tarina muuttuu, tai Niko kysyy, miksi jokin on mukana | `KASIKIRJOITUS.md` |
| tyyli, valo, assetti, komento, lisenssi tai oppi tekemisestä | `KUVA.md` |
| musiikki on kuultu väärin | `musiikki/tapahtumat.json` (tapahtuma sekä kohdan `kuulokuva` ja `tuntomerkit`) ja `opas.py`:n omat tekstit, sitten `opas.py` tekee oppaan |
| käsikseen tulee uusi hetki | `musiikki/cuet.json`, sitten `cuet.py teot` ja `cuet.py` |
| paikka, matka tai auringon suunta | `kartta.json` |
| liike ja sen tallenne | `liikkeet_5_14.py` |
| kuvaluettelo | `otoslista.json` |
| jokin valmistuu tai seuraava askel vaihtuu | tämän sivun alku |
| uutta taustatietoa runoista, taiteesta tai Sibeliuksesta | sopiva tiedosto kansiossa `tutkimus/` |

## Säännöt tiedostoille
1. **Käsin kirjoitettavia dokumentteja on kolme:** tämä, `KASIKIRJOITUS.md` ja `KUVA.md`. Uutta ei tehdä, eivätkä apuritkaan tee. Apurin tulos tulee viestinä, ja vien sen itse oikeaan paikkaan.
2. **Dokumentissa on vain se, mikä on voimassa.** Vanha teksti korvataan samalla hetkellä. Merkintöjä "voimassa" ja "vanhentunut" ei käytetä. Historia on gitissä.
3. **Sama asia lukee yhdessä paikassa.** Muualta viitataan siihen.
4. **`tutkimus/` on taustaa, ei ohjeita.** Jos se on ristiriidassa käsiksen kanssa, käsis voittaa.
5. **`vanhat/` ei ole käytössä.** Sieltä ei lueta eikä sinne viitata.
6. **Luettelo alla pidetään oikeana.** `cuet.py` tarkistaa sen joka ajossa: puuttuvat, ylimääräiset ja vanhoihin viittaavat tiedostot.

## Kaikki tiedostot
**Dokumentit ja suunnitelma**
| Tiedosto | Mikä se on |
|---|---|
| `README.md` | tila, tiedostot, säännöt |
| `KASIKIRJOITUS.md` | tarina kohtauksittain; `---`-viivan jälkeen perustelut. Koodi lukee tästä otsikot `## N. Nimi (0:00–0:53)` ja ajat, joten muoto säilytetään |
| `KUVA.md` | tyyli, valo, työtapa, assetit, Nikon huomiot, komennot, lisenssit |
| `kartta.json` | kaikki paikat metreinä, reitit, auringon suunta. Ihmisen luettavaksi |
| `liikkeet_5_14.py` | kohtausten 5–14 liikkeet ja tallenteet, mitattu |
| `otoslista.json` | seuraavaksi vuorossa olevien kohtausten kuvaluettelo: nyt 6–8, 70 kuvaa. Kohtausten 9–14 kuvat tehdään, kun ne ovat vuorossa. Kentät: `alku` ja `loppu` (`{"cue": "nimi"}`, tarvittaessa `siirto` tai `n`; kuva alkaa siitä, mihin edellinen loppui), `aihe`, `mita_nakyy`, `kuvakoko`, `kamera_missa_ja_minne`, `kamera` (paikka, kohti, mm kartan metreinä), `poika` (paikka tai tyhjä), `valo`, `liike`, `musiikki` |

**Musiikki** (partituuria ei käytetä, vain ääntä)
| Tiedosto | Mikä se on |
|---|---|
| `musiikki/kuunteluopas.md` | mitä soi, luettavassa muodossa. Koneen tekemä, ei muokata käsin |
| `musiikki/tapahtumat.json` | 660 kuultua tapahtumaa ja niiden mitatut hetket. **Alkuperäinen kuuntelu, jota ei voi tehdä uudestaan koodilla** |
| `musiikki/cuet.json` | käsiksen 266 hetkeä: nimi ja tapahtuma, josta aika tulee |
| `musiikki/cuet.py` | antaa ajan nimellä ja tarkistaa kaiken: käsis, cuet, leikkaukset, tiedostoluettelo |
| `musiikki/levy.py` | mikä levytys soi (`annotations/levytys_osa2.txt`); ohje uudelle levytykselle |
| `musiikki/rinnan.py` | käsis ja musiikki rinnakkain, isot hetket ilman kuvaa |
| `musiikki/opas.py` | tekee kuunteluoppaan |
| `musiikki/kovakoodi.py` | löytää koodista ajat, jotka on kirjoitettu lukuna |
| `musiikki/hetki.py` · `musiikki/kuuntele.py` | tarkka hetki äänestä · sointikuva ja taulukko pätkästä |
| `musiikki/lyonnit.py` | tapahtumien sisäiset lyönnit dataan |
| `musiikki/tahdit.py` · `musiikki/viisikko.py` · `musiikki/runko.json` | tahtikartta ja viiden lyönnin kuviot äänestä. `viisikko.py`:n uusi ajo hävittää neljä käsin korjattua (8:34, 8:37, 12:16, 12:19) |
| `musiikki/keinu.py` · `musiikki/keinu.json` | basson keinu äänestä |
| `musiikki/askeleet.json` | basson näppäykset 0:53–1:11. Mittauskoodi ei ole tallessa; uudelle levytykselle `hetki.py` |
| `musiikki/teemat.json` | 20 toistuvaa teemaa, kuunneltu ja tarkistettu |
| `musiikki/duuri_molli.py` · `musiikki/duuri_molli.json` | arvio duurista ja mollista, vain luettavaksi |

**Poika**
| Tiedosto | Mikä se on |
|---|---|
| `kohtaus1/poika8.py` · `kohtaus1/poika8_muoto.py` · `kohtaus1/poika8_kasvot.npz` · `koe/poika.py` | keho, vaatteet, tukka, vyö; mitat; lepokasvo; pohja |
| `kohtaus1/puukko.py` | isän puukko, tuppi ja kannin: malli, paikka vyöllä, heilunta |
| `kohtaus1/kasvot.py` · `kohtaus1/kasvorigi.py` · `kohtaus1/kasvokuva.py` | kasvot ja ilmeet oikean ihmisen liikkeestä |
| `kohtaus1/kasvokoodi/` | tarvitaan vain, jos kasvot tai ilmeet lasketaan uudestaan |
| `kohtaus1/koe_kasvot.py` · `kohtaus1/rigikoe.py` | kasvojen tarkistuskuvat |
| `kohtaus1/piirros.py` | asento pysyy muutaman kuvan |
| `kohtaus1/liikkeet.py` · `kohtaus2/liikkeet.py` | liike tallenteesta maan pinnalle, kohtaus 1 · muut |
| `kohtaus2/tikku.py` | liike ja läpimenot ilman Blenderiä, kaikille kohtauksille |

**Maailma ja maalaus** (kansio `koe/` on käytössä, vaikka nimi on vanha)
| Tiedosto | Mikä se on |
|---|---|
| `koe/ranta.py` · `kohtaus1/maisema.py` · `kohtaus1/rantavesi.py` | honka ja järvi; alun ranta, pilvet ja valo; vesi |
| `kohtaus1/jarvenpohja.py` | järven pohja, johon puukko putoaa: rinne, vesikasvit, valoverkko, kamera |
| `koe/joutsen.py` · `koe/hirvi.py` | eläimet |
| `kohtaus2/metsa.py` · `kohtaus2/niitty.py` · `kohtaus2/leikki.py` · `kohtaus2/maki.py` | kuusikko; niitty ja koti; lauta, tikut ja jäljet; mäen laki |
| `koe/maalari.py` · `koe/valo.py` · `kohtaus1/maalaa_kuva.py` · `kohtaus1/taulu.py` | vedot, valon värit, siveltimet, apurit |
| `kohtaus1/maalaus.py` · `kohtaus2/maalaus.py` | kohtauksen ruudut tauluiksi |

**Kohtaukset ja ajaminen** (kansion numero ei ole aina käsiksen numero)
| Tiedosto | Mikä se on |
|---|---|
| `kohtaus1/otokset.py` · `kohtaus1/otokset1.py` · `kohtaus1/kartta.py` | käsiksen kohtaus 1, otokset a b c k d e p f g h; soitetut hetket; reitit ylhäältä |
| `kohtaus2/otokset.py` | käsiksen kohtaukset 2–4, otokset N A B C P K T U O W V |
| `kohtaus5/a_metsa.py` · `kohtaus5/b_nousu.py` · `kohtaus5/c_laki.py` · `kohtaus5/d_rinne.py` | käsiksen kohtaus 5, otokset D1–D20. Kansion jokainen tiedosto latautuu itsestään, joten siellä ei pidetä kokeiluja |
| `kohtaus1/kuvaus.py` · `kohtaus2/kuvaus.py` | renderöinti Blenderissä |
| `kohtaus1/kokoa.py` | video, arkit ja videon tarkistus kohtauksille 1–4 |
| `aja.sh` · `yksi.sh` | koko ajo · yksi Blender kerrallaan |
| `hakemisto.py` | tarkistaa tämän luettelon |

**Tausta, ei ohjeita**
| Tiedosto | Mikä se on |
|---|---|
| `tutkimus/runot_suomi_englanti.md` | runot 31–36 suomeksi ja englanniksi, vaikeat sanat, kehtolaulut |
| `tutkimus/suomalaisuus_valo_teemat.md` | valon ja vetojen mittaukset, maalaukset ja linkit, lapsuus nyt |
| `tutkimus/taide_ja_tulkinnat.md` | miten Kullervoa on kuvattu ennen |
| `tutkimus/musiikki_ja_aikalaiset.md` | Sibeliuksen kirjeet, vuoden 1892 arvostelut, tutkijat |
| `tutkimus/vetomitta.py` | mittasi siveltimenvedot maalauksista |

**Ei käytössä**
| Tiedosto | Mikä se on |
|---|---|
| `vanhat/` | ehdotukset 1 ja 2, puunukke, venekohtaus, vanha kasvoketju, tyylikokeen ajot, näytteet, yhdistetyt muistiot, koko osan karkea versio (`raaka/`, hylätty 29.12.) |

## Levyllä muualla
| Missä | Mitä | Säilytys |
|---|---|---|
| `build/berglund1970_osa2/` | levytyksen ääni ja piirteet | pysyvä |
| `build/osa2/kasvot2/` | kasvojen muodot ja liikkeet, 194 Mt | pysyvä |
| `build/osa2/viitteet/` | viitemaalaukset ja valokuvat | pysyvä |
| `build/osa2/kasvohaku/`, `build/osa2/mocap/` | vain uuden ilmeen hakuun, 94 Mt | kunnes kasvot ovat lopulliset |
| `build/elokuva/`: keho, liike, vaate, porot, harju, maasto, puut | I osan data, jota II osakin lukee | ei poisteta I osan siivouksessa |
| `build/osa2/`: kaikki muu | koekuvia ja välivaiheita, syntyvät uudestaan | saa poistaa, kun mikään ei ole ajossa |
| `runs/osa2_*` | videot ja koekuvat Nikolle. Viimeisin maalattu video, jonka Niko on katsonut: `osa2_kohtaus2/kohtaukset_1_ja_2.mp4`; hyväksytty valo `osa2_valo/vedos_2.jpg` | pysyvä |

**Aloituslause uuteen istuntoon:** "Jatka Kullervon II osaa. Lue `osa2/README.md` ja tee sen seuraava askel."
