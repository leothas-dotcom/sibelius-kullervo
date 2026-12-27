# Kullervo, II osa: Kullervon nuoruus

Aloitettu 25.12.2026. **Vaihe 27.12.2026: tyylikoe 0:50–1:01 on tehty (`koe/`): kesäranta alkaa Halosen maalauksena, loitsun viisi ääntä piirtävät viisi ääriviivaa, ja taulu muuttuu Gallen-Kallelan maalaukseksi. Niko hyväksyi tyylin ja huomautti, ettei kuva reagoinut soittoon. Nyt mietitään kohtauksia yksi kerrallaan: kohtaus 1 on ehdotettu (`EHDOTUS.md`, luku 4a).** Partituuria ei käytetä: vain julkiset lähteet ja ääni, merkitykset tulkitaan itse (Niko 27.12.). Niko: II osan on erotuttava I osasta selvästi, kansallisromanttinen maisema, musiikki ohjaa. Säännöt: `../docs/NIKO.md` voittaa kaiken. Vanha sivu (tarina ja 71 maalausta, muoto ja ajat vanhentuneet): https://claude.ai/artifact/3fRVnuckVX7c7bQ1cY3PPt

| Mitä | Missä |
|---|---|
| **Mitä kuuluu, kuka soittaa ja mitä se tarkoittaa** (ensin tämä): viiden äänen teema | `musiikki/kuunteluopas.md` |
| Toistuvat teemat, soittajat ja ajat (20 teemaa; toinen tarkistus kesken) | `musiikki/teemat.json` |
| **Tyylikoe:** `ranta.py` paikka, `hahmot.py` poika ja joutsenet, `kuvaa.py` renderöi ruudut ja ohjeet, `maalari.py` maalaa ne vedoiksi ja ääriviivoiksi | `koe/` |
| Kokeen alku ja loppu rinnakkain | `naytteet/tyylikoe.jpg` |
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

**Kokeen ajo** (ruudut C-levylle, F on täynnä):
```
BMAX=4 ./elokuva/aja.sh ../osa2/koe/kuvaa.py <ruudut> 560 1440x960 16 0:259:2
.venv/Scripts/python.exe osa2/koe/maalari.py <ruudut> <maalatut> 0:259:2     # lisää halonen tai gallen = koko pätkä yhdellä tavalla
```

**Seuraavaksi:** Nikon sana kohtauksesta 1, sitten se karkeana äänen kanssa. Tarkista valmiista videosta, että joka viisikko, vastaus ja tuulen aalto näkyy. Sen jälkeen kohtaus 2 (loitsu, 0:53).

**Aloituslause uuteen sessioon:** "Jatka Kullervon II osaa. Lue `docs/NIKO.md`, `osa2/README.md` ja `osa2/EHDOTUS.md`. Tee README:n seuraava askel."

I osan muistioihin löytyi viisi korjausta: `tutkimus/musiikki_ja_aikalaiset.md`, luku 6 loppu. Niitä ei ole viety I osan tiedostoihin, koska toinen istunto työstää niitä.
