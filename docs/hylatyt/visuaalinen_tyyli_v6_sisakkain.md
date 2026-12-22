# Visuaalinen tyyli – Kullervo 2027: Sisäkkäin (EI VOIMASSA; versio 6, elokuva hylätty 22.12.2026)

Uusi tyyliohje kirjoitetaan, kun käsikirjoitus on hyväksytty. Voimassa olevat yleiset säännöt: `docs/saannot.md` ja `analysis/graafi.py ydin`.

Korvaa version 5 (Lasikuula, vedos 1, jonka Niko hylkäsi 22.12.: `docs/hylatyt/visuaalinen_tyyli_v5_lasikuula.md`). Tarina ja cuet: `docs/kasikirjoitus.md` (v6).
Hyväksymiskriteeri: `saannot.md` §0. Tyyliopas voittaa briefin.

## 1. Yhdellä lauseella
Yksi piha, yksi talo ja yksi mies sisäkkäisissä lumisadepalloissa: ulkona autio talvi, lasin sisällä sama paikka täydellisenä, ja lumi liikkuu vain musiikista.

## 2. Pallon sisällä olemisen tunne (tekniikka: `visual/pino.js`)
1. **Maailma on pino maalattuja tasoja** eri syvyyksillä kaartuvan maan päällä (taivas, metsänranta, puut, talo, pöytä, hahmo, kinokset edessä). Kamera kulkee, tasot liukuvat.
2. **Sama pino sisältä ja ulkoa.** Pallo esineenä näyttää oikean, elävän maailman lasin läpi. Siirtymä on yksi yhtenäinen kamera-ajo lasin läpi, ei leikkaus eikä häivytys.
3. **Pallot ovat sisäkkäin, eivät vierekkäin.**
4. **Sisällä ei näy lasia,** paitsi kun se on kohtauksen asia (K08–K10, K19–K20). Sisällä olemisen kertovat: valo ylhäältä keskeltä, maan kaarevuus, kapea terävyysalue,
   lievä linssin kuperuus ja veden väreily, sekä hiutaleet, jotka kiertävät kameran ympäri kahteen suuntaan.
5. **Pallo on esine kolmessa paikassa:** portaalla, hänen käsissään (POV) ja jään alla.

## 3. Hiutaleet
- Yksi laki koko elokuvalle (`neste`/`virta`): äkillinen forte = ravistus, äänekkyys = pyörteen nopeus inertialla, hiljeneminen = laskeutuminen, tauko = pysähdys.
- Ravistukset ovat yhteinen cue-lista (`RAV_ID`), joka liikuttaa lunta samalla hetkellä pallossa ja sen ulkopuolella.
- Ihannepihalla hile ja lumi (kiilto vain, kun levy kääntyy valoon), autiolla pihalla pelkkä lumi, kesässä siemenhaituvat, jään alla kuplat, K20:ssa lasinsirut.
- Hiutale ei peitä kasvoja; aivan kameran edessä hiutaleet häipyvät.

## 4. Paikat ja valo (arvot: `VALOT`, `visual/maailmat.js`)
| paikka | valo | sävy |
|---|---|---|
| PIHA autio (K01, K09, K16–K19, K21) | kuu- ja lumivalo, ainoa lämmin lähde on pallo | syvä sininen, musta talo |
| PIHA ihanne (K03–K06) | lamppu pöydällä, ikkunat, hehku ylhäältä | sininen lumi, kultainen valo |
| MÄKI (K07–K10) | revontulet (vihreä–violetti), sitten kämmenen valo | kylmä |
| JÄÄ ja SYVYYS (K11–K13) | valo nousee alhaalta kesäpallosta | vihreä–sinivihreä |
| PIHA kesä (K13–K15) | kirkas päivä, F-duurin vihreä #A6E878 | vihreä, valkoinen |
| METSÄ (K16) | myrsky, lumisumu | harmaansininen |
| SIRPALEET (K20) | punainen valo takaa matalalta | punainen, musta |

Jokaisessa kuvassa on yksi nimetty päälähde. Jokaisella maassa seisovalla on pehmeä varjo kosketuskohdassa.

## 5. Kullervo ja perhe
- Kullervo: moderni nuori mies (sininen takki, okra reppu, harmaa huivi, raitasukat, vaelluskengät, keltainen tukka). Ilmeet ennallaan. Pituus 1,8 m. Hahmo piirretään rigillä (`keho.js`).
- Sallitut teot: käsikirjoitus §3. Kokokuvassa hänellä ei ole koskaan palloa kädessä; pallo on käsissä vain omassa näkökulmassa, jolloin kädet ja pallo ovat yksi kappale (`kasissa`).
- Perhe (isä, äiti, sisko) on posliinia eikä liiku. Poikkeus: kesä (K14). Viimeisessä kuvassa hän on neljäs posliinihahmo.

## 6. Säästetyt värit
- Punainen valo vain K20:ssä. Vihreä #A6E878 vain kesässä: K11–K14 ja K20:n kesäsirpaleessa (F-duuri, Sibeliuksen dokumentoitu sävellajiväri, kuunteluopas §4).

## 7. Kamera
- Kulkee koko ajan hitaasti; pysähtyy täysin vain, kun musiikki pysähtyy (K19 lopussa, tauot, viimeinen kuva). Ei pyörimistä, ei koko ruudun välähdyksiä.
- Leikkaus vain cuessa. Pitkät ajot tehdään logaritmisesti (`lasiin`, `tasoKam`), jotta mittakaavan vaihto tuntuu tasaiselta.

## 8. Teksti
Vain alkuruudussa: "Jean Sibelius · Kullervo op. 7 · I".

## 9. Kiellot
Ei tekoälykuvia, valokuvia, ladattuja kuvia eikä fontteja. Ei maalausten jäljentämistä. Ei joulupukkia eikä postikortteja. Ei esineitä, jotka ilmestyvät tai katoavat ilman cuea.
Ei vanhojen maisemien päälle liimattua hilettä. Ei tarkoituksetonta läpinäkyvyyttä.
