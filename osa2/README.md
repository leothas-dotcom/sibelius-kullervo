# Kullervo, II osa: Kullervon nuoruus

Aloitettu 25.12.2026. **Vaihe 27.12.2026: tyylikoe 0:50–1:01 on tehty (`koe/`): kesäranta alkaa Halosen maalauksena, loitsun viisi ääntä piirtävät viisi ääriviivaa, ja taulu muuttuu Gallen-Kallelan maalaukseksi. Niko hyväksyi tyylin ja huomautti, ettei kuva reagoinut soittoon. Kohtaukset tehdään yksi kerrallaan; kohtaus 1 on `EHDOTUS.md`:n luvussa 4a.** Partituuria ei käytetä: vain julkiset lähteet ja ääni, merkitykset tulkitaan itse (Niko 27.12.). Niko: II osan on erotuttava I osasta selvästi, kansallisromanttinen maisema, musiikki ohjaa. Säännöt: `../docs/NIKO.md` voittaa kaiken. Vanha sivu (tarina ja 71 maalausta, muoto ja ajat vanhentuneet): https://claude.ai/artifact/3fRVnuckVX7c7bQ1cY3PPt

| Mitä | Missä |
|---|---|
| **Mitä kuuluu, kuka soittaa ja mitä se tarkoittaa** (ensin tämä): viiden äänen teema | `musiikki/kuunteluopas.md` |
| Toistuvat teemat, soittajat ja ajat (20 teemaa; toinen tarkistus kesken) | `musiikki/teemat.json` |
| **Tyylikoe:** `ranta.py` paikka, `hahmot.py` poika ja joutsenet, `kuvaa.py` renderöi ruudut ja ohjeet, `maalari.py` maalaa ne vedoiksi ja ääriviivoiksi | `koe/` |
| Kokeen alku ja loppu rinnakkain | `naytteet/tyylikoe.jpg` |
| **Tarkka kuuntelu:** 645 tapahtumaa · opas niistä · työkalut | `musiikki/tapahtumat.json` · `kuunteluopas.md` · `opas.py`, `kuuntele.py` |
| Musiikki ja tyyli yhtenä kuvana | `naytteet/musiikki_ja_tyyli.jpg` |
| Ehdotus: ajatus, tyyli, kohtaukset, työtapa, riskit | `EHDOTUS.md` |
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
| Vuoden 1950 filmi ja siitä luetut kasvopisteet | `build/osa2/mocap/` | 195 Mt | kunnes kasvot on hyväksytty |
| 12 viitemaalausta lapsista ja rannasta (artvee.com, vapaa aineisto) | `build/osa2/viitteet/` | 3 Mt | pysyvä malli pojalle |
| Heitto liikkeessä 0:04,5–0:10 | `runs/osa2_heitto/` | noin 6 Mt | Nikolle |
| Pojan kuva ja vertailu maalauksiin | `runs/osa2_poika/` | alle 2 Mt | Nikolle |
| Otosten lasketut paidat | `build/osa2/poika/` | alle 100 Mt | kunnes kohtaus 1 on hyväksytty |
| Kohtaus 1 "Leikkikaveri", versio 2 | `runs/osa2_kohtaus1/` | 24 Mt | Nikolle |
| Kohtauksen 1 ruudut (raaka ja maalattu) | `build/osa2/ruudut/` | noin 1,2 Gt | poistetaan, kun Niko on katsonut version 2 |
| Tyylikokeen video | `runs/osa2_tyylikoe/` | 12 Mt | Nikolle |
| Koodi: tyylikoe / kohtaus 1 (kesken) | `osa2/koe/`, `osa2/kohtaus1/` | pieni | gitissä |

Muualla koneella II osalla ei ole tiedostoja. Uudet ruudut: `build/osa2/ruudut/`, poistetaan, kun video on koottu.

**Kokeen ajo:**
```
BMAX=4 ./elokuva/aja.sh ../osa2/koe/kuvaa.py <ruudut> 560 1440x960 16 0:259:2
.venv/Scripts/python.exe osa2/koe/maalari.py <ruudut> <maalatut> 0:259:2     # lisää halonen tai gallen = koko pätkä yhdellä tavalla
```

**Kohtaus 1, "Leikkikaveri" (0:00–0:53,4), `osa2/kohtaus1/`:** kaikki ohjataan tiedostosta `otokset.py` (kuusitoista otosta a–p: tallenne, paikka, kamera, joutsenten reitit ja katseet, ilme, kamera-ajo). Järjestys: kartta → raakaversio → maalaus.
```
BMAX=4 ./elokuva/aja.sh ../osa2/kohtaus1/kartta.py build/osa2/ruudut/kartta 200                   # reitit; sitten sama tiedosto: kartta.py piirra <kansio> <kuva>
bash osa2/kohtaus1/aja.sh "a b c" luonnos      # raakaversio ilman maalausta; LAHDE=k kokoa.py
bash osa2/kohtaus1/aja.sh "a b c"              # paidat, ruudut ja maalaus, kaksi rinnakkain
.venv/Scripts/python.exe osa2/kohtaus1/kokoa.py arkki build/osa2/ruudut/arkki.jpg 26 38 .5
.venv/Scripts/python.exe osa2/kohtaus1/kokoa.py runs/osa2_kohtaus1/kohtaus1_v2.mp4
```
`maisema.py` paikka (tyylikokeen ranta: honka, kanerva, järvi, harju, kumpupilvet; lisäksi niemi ja metsänreuna) · `rantavesi.py` hiekkapohja, kivet, vesi · `liikkeet.py` pojan liike tallenteesta rannalle · `kartta.py` reitit ylhäältä · `poika8.py` + `poika8_muoto.py` vartalo ja paita (hihat seuraavat käsivartta, vartalo-osa lasketaan kankaana) · `kuvaus.py` renderöijä · `kasvosiirto.py`, `ilmeet.py` ilmeet filmistä · `otokset1.py` soitetut tapahtumat datasta · `maalaa_kuva.py` yksi ruutu tauluksi, `maalaus.py` otos (renkaat, roiskeet, tuuli, valo) · `kokoa.py` video, nimi ja kamera-ajo ison taulun yli. Kiveä ei näytetä kädessä.

**Seuraavaksi:** Nikon sanat kohtauksesta 1 (versio 2, `runs/osa2_kohtaus1/`). Sitten kohtaus 2 (muuri) samalla työtavalla: ohjaajat erikseen, liikkeet katsotaan, kartta, raakaversio, maalaus.

**Aloituslause uuteen sessioon:** "Jatka Kullervon II osaa. Lue `docs/NIKO.md`, `osa2/README.md` ja `osa2/EHDOTUS.md`. Tee README:n seuraava askel."

I osan muistioihin löytyi viisi korjausta: `tutkimus/musiikki_ja_aikalaiset.md`, luku 6 loppu. Niitä ei ole viety I osan tiedostoihin, koska toinen istunto työstää niitä.
