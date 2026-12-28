# Kasvojen liiketallenteet: lähteet, lisenssit ja käyttö (27.12.2026)

Kaikki ilmeet ovat oikean ihmisen kasvoilta. Tallenteista otetaan vain liike, ei kenenkään ulkonäköä. Tiedostot ovat kansiossa `build/osa2/kasvohaku/` eivätkä mene gitiin tai julkaisuun. Muunnos pojan lihaksiksi: `kasvokirjasto.py`. Katselunäyte: otos `z` tiedostossa `otokset.py`, valmis pätkä `runs/osa2_kohtaus1/kasvokoe.mp4`.

| Nimi koodissa | Mitä | Lähde | Lisenssi ja maininta |
|---|---|---|---|
| `haikeus_poika`, `haikeus_hidas`, `hymy_pieni` | 8–10-vuotiaat pelaavat kaverin kanssa: aito hymy, hymyn sammuminen, haikeus | UpStory: the Uppsala Storytelling dataset, https://zenodo.org/records/15391848 | CC BY 4.0. Lopputeksteihin: Marc Fraile, *UpStory* (Uppsala), 10.5281/zenodo.15391848, muokattu |
| `suru`, `viha` | lapset esittävät tunteita | BabyRobot Emotion Database (BRED), https://zenodo.org/records/3233060 | CC BY 4.0. Lopputeksteihin: Filntisis, Efthymiou, Koutras, Potamianos, Maragos, *BRED*, 10.5281/zenodo.3233060, muokattu |
| `hymy_hidas` | hymy syntyy suu kiinni 2 sekunnissa ja laantuu | Pexels-video 7495057 (Artem Podrez) | Pexels License: vapaa käyttö ja muokkaus, videota ei saa jakaa sellaisenaan. Tunnistettava lapsi: vain liike |
| `katse_alas` | katse siirtyy sivulle, laskee ja nousee | Pexels-video 6952529 (Artem Podrez) | sama |
| `hymy_ujo` | ujo, vino hymy | Pexels-video 8471504 (MART PRODUCTION) | sama |
| (varalla) | aikuisten oikea kasvojen motion capture, 52 arvoa, 60/s; valmiit pätkät `arkit/beat/patkat/` | BEAT, https://huggingface.co/datasets/haiyangliu0/BEAT | Apache-2.0, maininta lisenssin mukaan |
| (varalla) | hiljainen viha, poika tuijottaa | Pexels-video 7653682 (Norma Mortenson) | kuten yllä |

**Säännöt:** suu pysyy kiinni · ihmisen oma vauhti, ei venytystä · kulmien painuminen pois hymystä (muuten hymy on ovela) · hämmästystä ei tehdä suun aukaisulla (vuoden 1950 filmin ilmeet hylättiin: "haukkoo henkeä").

## Kasvorigi: 52 ARKit-muotoa (28.12.2026)

Muodot, joilla tallenne liikuttaa pojan kasvoja: MakeHuman Community, asset pack **Faceunits 01**, tekijä Mika Suominen, **CC0** (maininta ei pakollinen), https://static.makehumancommunity.org/assets/assetpacks/faceunits01.html, zip https://files.makehumancommunity.org/functional/faceunits01.zip → `build/osa2/kasvot2/rigi/paketti/`. Samat kärjet kuin pojan verkossa. `kasvorigi.py` sovittaa ne pojan mittoihin ja laskee kosketukset (luomet, huulet, silmän pinta) → `build/osa2/kasvot2/arkit52.npz`. `kasvokuva.py` = kuva ilman Blenderiä, `rigikoe.py` = koe Blenderissä. Tallenteen 52 arvoa (BEAT, MediaPipe) käyvät sellaisinaan; ennen käyttöä vähennetään saman ihmisen lepokasvon arvot.

## Pojan uudet kasvot: `kasvot.py` (28.12.2026)

- **Lepokasvo** `poika8_kasvot.npz`: MakeHuman-muodot (CC0), painot `kasvot.py`:n luettelossa `LEPO`. Tavoitemitat: 9-vuotiaan pojan normit (Strömland ym. 1999) ja mitatut lapset ja maalaukset.
- **Ilmemuodot (kierros 3): ICT-FaceKit**, University of Southern California, Institute for Creative Technologies, **MIT License**, https://github.com/USC-ICT/ICT-FaceKit (tekijänoikeus- ja lisenssiteksti kulkee koodin mukana; mainitaan lopputeksteissä). Samat 52 ARKit-muotoa kuin Faceunits 01:ssä, mutta tehty oikeiden ihmisten skannauksista: hymy nostaa posket, leventää sieraimet ja painaa alaluomen ylös. `kasvot.py: ict_muodot()` siirtää liikkeen pojan verkkoon → `build/osa2/kasvot2/arkit52_ict.npz` (lähtö `haku/ict.npz`). Huulten hieno muoto, räpäys, katse ja kieli tulevat yhä Faceunits 01:stä (CC0).
- **Liike** `build/osa2/kasvot2/liike/*.npz` (täysi luettelo ja laskentatapa siellä: `lahteet.md`). Kaikki alla olevat ovat Pexels-videoita (Pexels License: vapaa käyttö ja muokkaus, mainintaa ei vaadita, videota ei saa jakaa sellaisenaan, tunnistettavaa ihmistä ei huonossa valossa). Vain liike on tallessa, ei kuvia eikä ulkonäköä.

| Ilme | Pätkä | Lähde |
|---|---|---|
| pidättää naurua, sitten nauru karkaa | `vara_pidattelee_poika` 0–1,7 s (suu kiinni, huulet puristuksissa) + `innostus_nauru` 6,9–8,9 s (purskahtaa) | Pexels 5183522, @pavel-danilyuk · 7976783, Karola G |
| toivo, hymy syntyy hitaasti | `toivo_ilahtuu` 0,35–4,0 s: kääntyy, kulmat nousevat, suu avautuu, hymy kasvaa | Pexels 7976781, Karola G |
| hymy sammuu | `sammuu_kaukaisuus` 3,1–8,0 s: hymyilee kauas, hymy sammuu, räpäys, katse jää kauas | Pexels 10203951, Ron Lach (aikuinen) |
| kuuntelee rauhassa | `kuuntelee` 1,9–6,3 s: katse siirtyy, räpäys, pieni hymy jää | Pexels 6952687, Artem Podrez |

**Mitä kierros 3 muutti:** Faceunitsin hymy liikutti vain suuta, joten posket ja silmät eivät osallistuneet ja hymystä tuli virne kahdella kierroksella; menetelmä vaihdettiin skannattuihin muotoihin · suun, kulmien ja luomien voimat ratkaistaan mitatuista pisteistä, ja suu aukeaa vain, kun mitattujen huulten välissä on rako · suupielten lasku (mouthFrown) on mukana · ikenet, kieli ja maitohampaat, ei valkoista kaarta mustan aukon päällä · maalari tekee lähikuvan ihon samoilla vedoilla kuin muun taulun, ja kulmat, luomet, nenä ja suu säilyvät tarkkoina · tarkistus `koe_kasvot.py <ulos> vertaa`: sama liike lähteessä ja pojassa samoilla ruuduilla.
