# II osa, Kullervon nuoruus: mitä kuuluu, kuka soittaa ja mitä se tarkoittaa

Berglund / Bournemouth 1970, 14:02. Toinen versio 27.12.2026: Niko huomasi, että ensimmäisestä puuttui viiden äänen teema, soittajat ja merkitys.
**Lähteet:** N = nuotti (partituurisivut Peattien väitöskirjassa 1996: t. 1–9, 18–25, 64–73, 246–263, osin 186–188) · Ä = mitattu äänestä ja katsottu sointikuvasta · K = koneen soitintunnistus, suuntaa antava. Muita tahteja en ole nähnyt nuotista.
**Data:** `annotations/ajat_berglund1970_osa2.json` (jaksot, tahdit), `annotations/viisikot_berglund1970_osa2.json` (jokaisen viisikon lyönnit). Tekijät `tahdit.py`, `viisikko.py`, käsin katsottu luettelo `runko.json`.

## 1. Viisikko: osan tärkein aihe
**Yksi pitkä ääni ja sen perässä viisi lyhyttä samalla sävelellä, sitten tyhjää.** Korva kuulee viisi. Sibelius on kirjoittanut sen sekstoliksi, jonka **kuudes nuotti on tauko** (N). Kuviosta siis puuttuu aina viimeinen lyönti.

- **Se on Sibeliukselle kehtolaulun teema, ei säestys.** Kirjeessä Ainolle (29.12.1891?) hän kirjoittaa aloittavansa kehtolaulun, "teema on luonnoksena näin", ja piirtää nuotteihin toistettujen äänten kuvion (`docs/references/05_kirje_1891_nuottiluonnos.png`).
- **Se kulkee soitinryhmästä toiseen.** Alussa viulut ja altot kysyvät sordinolla, ja torvet vastaavat kaikuna, ensin 3. ja 4., sitten 1. ja 2.
- **Se tulee eri nopeuksilla.** Lyöntien väli on yleensä 0,15 s, purkauksissa noin 0,20 s (Ä). **Loitsuteema alkaa myös viidellä tasaisella äänellä,** mutta kolme kertaa hitaammin, neljäsosina noin 0,48 s:n välein (N, yhteys on oma havainto).

| Missä | Kuka | Miten | Lähde |
|---|---|---|---|
| 0:03, 0:06 | viulut ja altot, sordino | mf, kysyy kahdesti | N |
| 0:09, 0:12 | torvet 3–4, sitten 1–2 | kaiku | N |
| 0:14, 0:17 | 1. viulut | uudestaan, päällä hankaava G | N |
| 0:20, 0:23 | torvet 3–4, sitten 1–2 | kaiku | N |
| 0:53, 0:56 | torvet 1–2, sitten 3–4 | pp loitsun alla | N |
| 1:28, 1:31, 1:40, 1:43 | jouset | yksin, perässä tyhjää | Ä |
| 3:04, 3:06 | 1. viulut | pp | N |
| 3:09, 3:12 | torvet 3–4, sitten 1–2 | ppp, tuskin kuuluu | N |
| 5:35, 5:38, 5:46, 5:49 | koko orkesteri | huuto, johon joku vastaa nopeasti tahdin lopussa (5:37, 5:48; vastaajaa en erota) | Ä |
| 5:58–6:33, 10 kertaa | koko orkesteri, vasket edessä | lyöntejä parittain | Ä K |
| 6:41, 6:43 | koko orkesteri | viimeinen pari | Ä |
| **6:46** | koko orkesteri | **pitkä ääni tulee, viisi jää tulematta** | Ä |
| 8:23–8:37, 6 kertaa | koko orkesteri, lopussa vasket ja patarumpu | kasvaa | Ä K |
| 9:44, 9:46 | torvet | kehtolaulu tunkeutuu paimenen luontoon | Ä K |
| 9:54, 9:56 | puhaltimia, epävarma | heikompi kaiku | Ä |
| 11:43, 11:53 | koko orkesteri, tuuba ja patarumpu | *fff*, hidastettuna | N |
| 12:04, 12:07, 12:17, 12:20 | viulut ja altot | p, patarummun värinä alla | N |
| **12:10 ja 12:23** | **ei kukaan** | **torvien kaiut on jätetty pois, rivit ovat tyhjiä** | N |

## 2. Osan kulku ja soittajat
Muoto on kehtolaulu kuudesti, loitsu neljästi ja paimen kahdesti (Tarasti ja Peattie).

| Ankkuri | Aika | Tahti | Kuka soittaa | Mitä tapahtuu |
|---|---|---|---|---|
| `kehto_1` | 0:03 | 1 | sordinojouset, torvet (N) | viisikko ja kaiku. Sellot ja bassot keinuvat Fis–H joka puolinuotilla. T. 9 (0:26) viulut *ff* laulavat laskevan huokauksen, ja 2. viulut vapisevat alla |
| `loitsu_1` | 0:53 | 18 | puolet 1. viuluista ja 2. viulut, sellot ja bassot näppäillen, torvet pp (N) | viisi tasaista ääntä ja alas taittuva häntä. Toinen puoli 1. viuluista vastaa korkealta huudahduksella, joka ryöppyää alas (0:57, 1:03, 1:09) |
| `kehto_2` | 1:16 | 26 | jouset | laulu täytenä, sitten pelkkä viisikko tyhjän keskellä |
| `loitsu_2` | 1:54 | 39 | jouset, basso näppäillen (K) | aihe joka tahdissa |
| `kehto_3` | 2:33 | 53 | täydet jouset ja muuta orkesteria (Ä) | huuto väärässä sävellajissa (Cis) |
| | 3:01 | 63 | torvia (K) | sointu yksin |
| `kuiskaus` | 3:04 | 64 | viulut, altot näppäillen, torvet (N) | viisikko *pp* ja *ppp* |
| | 3:17 | 69 | kaksi torvea yksin (N) | kaikki muut vaikenevat |
| | 4:00, 4:06 | 84, 86 | vaskia; toisessa puupuhaltimia ja näppäys (K) | kaksi sointua yksin, sitten hiljaa |
| `paimen_1` | 4:12 | 88 | klarinetti, sitten muut puupuhaltimet (K) | nopeampi. 4:46–4:54 tasainen syke, 4:55–5:01 riemu |
| | 5:18, 5:24 | | huilu (K) | kaksi kiepahdusta alas |
| | 5:28 | | korkeat puupuhaltimet (K) | sointu jää soimaan 5 s |
| `kehto_4` | 5:35 | 121 | koko orkesteri | viisikko lyönteinä, katkeaa 6:46 |
| | 6:47 | 147 | viulut yksin (Ä) | laskeutuvat 20 s |
| `loitsu_3` | 7:20 | 157 | sello–basso-ostinato; englannintorvi muistion mukaan, kone ei erottanut sitä | kahdeksannesta kerrasta kaanon |
| `kehto_5` | 7:54 | 169 | jouset, sitten kaikki | hyöky 8:04, viisikot 8:23–8:37 |
| | 8:40 | 185 | trumpetit ja pasuunat, varmin tunnistus koko osassa (K) | **loitsun rytmi vaskilla** kehtolaulun keskellä (Ä) |
| | 8:44 | 186 | fagotit, jouset *fp* (N) | kaikki muu katkeaa, paimenen kuvio alkaa fagoteilla |
| `paimen_2` | 8:48 | 188 | klarinetti ja fagotti (N, K) | sama luonto alempana |
| `kutsu` | 9:44 | | torvet (K) | viisikko luonnon keskellä |
| | 9:59 | | huilu ja puupuhaltimet (K) | värisevä korkea ääni |
| | 10:06 | | viulu, ehkä huilun kanssa (K) | yksi linja laskeutuu |
| `loitsu_4` | 10:14 | 224 | jouset, sitten torvet ja muut (K); Fis ei liiku alla | minuutin nousu |
| `katkos` | 11:13,7 | | – | yli kaksi sekuntia hiljaa |
| `loitsu_jatko` | 11:16 | 246– | jousilla teema, puupuhaltimet trillaavat, torvet, pasuunat, tuuba ja patarumpu huojuvat sointuja (N). Trumpetit saavat teeman viimeisen kerran, hiipuen | *ff*:stä *pp*:hen 26 s |
| `purkaus_1` | 11:42,9 | 252 | koko orkesteri *fff* (N) | viisikko |
| | 11:48,4 | 253 | klarinetit ja fagotit *p* (N) | yksi sointu, fermaatti |
| `purkaus_2` | 11:52,7 | 254 | koko orkesteri *fff* (N) | sama, osan kovin hetki |
| | 11:58,4 | 255 | lisänä englannintorvi (N) | tummempi sointu |
| `kehto_6` | 12:04 | 256 | jouset ja patarumpu *ppp* (N) | alku palaa lähes nuotilleen, ilman torvia |
| | 12:57 | | matala ääni yksin, soitin epävarma | |
| `sointu_1`–`5` | 13:30 · 13:37 · 13:43 · 13:46 · 13:51 | | jousia, muu epävarmaa | viisi h-mollisointua. **Myös loppusointuja on viisi** |

## 3. Mitä Sibelius tarkoitti
**Tiedetään:** hän kutsui osaa kehtolauluksi (*vaggsång*), ja viisikko on sen luonnosteltu teema. Hän sanoi laulussa olevan "jotain melankolista" ja että se "varioimalla viedään nousuun" (toissijaiset). Bis kuuli 1892 "hätkähdyttävän vakavuuden".
**Ei tiedetä:** mitä viisi lyöntiä hänelle merkitsi. Kukaan lukemani tutkija ei selitä sitä, eikä haku 27.12. löytänyt mitään.

**Oma tulkinta, nuotista perusteltuna:**
1. **Kehdossa on koputus.** Laulun ydin ei ole melodia vaan toistettu lyönti. Siksi siitä voi tulla väkivaltaa muuttamatta nuottiakaan: sama kuvio on *mf* sordinolla ja *fff* koko orkesterilla.
2. **Lapsi kysyy, joku vastaa.** Alussa kaiku tulee joka kerta. Lopussa sama kysymys jää ilman vastausta. Siinä on orpous.
3. **Kuudes lyönti puuttuu aina.** Kuvio ei tule koskaan valmiiksi, ja kohdassa 6:46 siitä puuttuvat kaikki viisi.
4. **Loitsu on sama viisi toisella tavalla:** hitaana, laulettuna, itsepäisenä. Se, mitä hänelle on laulettu, alkaa puhua hänen suullaan.

## 4. Varmuus
Viisikon haku tarkistettiin nuotista tunnetuilla tahdeilla: jousten ja koko orkesterin kuviot löytyvät äänestä, torvien hiljaisia kaikuja kone ei erota, joten ne ovat vain nuotista. Tahtikartta korjattiin samalla: iso isku on tahdin alku. Epävarmaa on yhä t. 224–245 ja 257–, soittajat K-merkityillä riveillä sekä se, onko tahtia 260 seuraavissa kertauksissa vielä viisikkoja, joita en löytänyt.
