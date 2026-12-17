# keho.js: asennot ja kutsutavat (k7)

`import { piirraKeho, ASENNOT, kavely, TOIMINNOT, piirraPyora, PYORA } from './keho.js'`
Piirto aina: `piirraKeho(ctx, {x, y, korkeus, suunta, asento, tuuli, talvi, alhaalta, korttiKuva})`. Kaikki asennot ovat
puhtaita funktioita (ei tilaa): vaihe 0..1 ajetaan cuesta tai kanavasta. Asu on oletuksena moderni.

## Toiminta-asennot (uudet)
- `TOIMINNOT.pyoraily(vaihe, {irti})`: vaihe = poljinkierros (0 = lähipoljin ylhäällä), irti 0..1 = kädet irti tangosta ja levälleen. Pyörä piirtyy jalkojen väliin; x = keskiön kohta.
- `piirraPyora(ctx, {x, y, korkeus, suunta, vaihe, osa})`: pyörä ilman ajajaa; osa 'kaikki' | 'taka' | 'etu'.
- `TOIMINNOT.kirves(vaihe, {katkennut})`: 0 = kirves pään yläpuolella, 1 = isku (terä noin x+4, y 2 pään mittoina); katkennut 1 = vain varren tynkä.
- `TOIMINNOT.soutu(vaihe, {lauta})`: 0 = otto (eteen kurottunut), 1 = veto lopussa (takakeno); lauta false = ei tuhtoa.
- `TOIMINNOT.tasapaino(vaihe, {kallistus, yksijalka, jalka})`: vaihe = kädet levälleen, kallistus -1..1 (+ eteen), yksijalka 0..1, jalka 'taka' | 'etu'.
- `TOIMINNOT.kammen(vaihe)`: 0 = käsi sivulla, 1 = lähikäsi ojennettu, kämmen ylös, katse kämmenessä.
- `TOIMINNOT.kortti(vaihe, {istuu})`: 0 = käsi alhaalla, 1 = kortti rinnan korkeudella, katse kortissa; istuu 0 | 1.
  Kuva: `piirraKeho(..., {korttiKuva: (ctx, lev, kork) => ...})`, px, y alas, ei peilausta (oletus: sininen + kaksi keltaista pistettä).
  Penkki pois: `{...TOIMINNOT.kortti(1, {istuu: 1}), istuinLaji: 'ei'}`.

## Nykyiset (toimivat modernilla asulla)
- tuulessa: `ASENNOT.tuulessa` + `tuuli`, eleet `{...ASENNOT.tuulessa, paino | nousu | lasku: 0..1}`
- kävelee: `kavely(v)` (v 0..1 = kaksi askelta) · istuu ja laulaa: `ASENNOT.laulaa` · leveä asento: `ASENNOT.leveasti` (+ `alhaalta`)
- polvistuu ja vajoaa: `ASENNOT.polvillaan` -> `kantapailla` -> `kumartuu`, väliin `sekoitaAsento(a, b, k)`
- talvi: `talvi: 1` (huivi). Huppu päässä: EI TEHTY.

## Paluuarvo
`k = piirraKeho(...)`: `k.suuKuva` (suu, px), `k.otteet.E / .T` (lähi- ja kaukokäden otekohdat, px: airot, köydet).
Piirtojärjestys: kaukojalka < pyörä < lähijalka < runko < pää < lähikäsi; kirves rungon edessä, kortti lähikäden alla.
Arkit: `runs/keho/k7/t019.0.png` ... `t025.0.png`, `t009.0.png`.

## Huuto (ilmeparametri `huuto` 0..1, hahmo.js)
Iso avoin suu: pyöreähkö suuaukko, suupielet taakse (profiilissa syvä kiila), leuka laskee lisää (+0,6 leukaAlas-yksikköä), tumma sisus + kieli + hampaat, kulmat alas/yhteen, posket kireälle. Silmät: aseta `luomiAukko` itse (0,3 sirrissä / 0,9 auki). Arvolla 0 piirto on pikselintarkasti entinen. Kutsu: `il.huuto = huuto;` (ilmeobjektissa, `sekoitaIlme` sekoittaa sen). HUOM: leuka katkeaa kaulan leikkaukseen ellei `keho.js` rigAlueet (rivi 931) saa samaa lisäystä: `const jaw = clamp(ilme.leukaAlas || 0, -0.3, 1) + 0.6 * clamp(ilme.huuto || 0, 0, 1)`.

## Käden peilaus ja kortin kierto (valinnaisia; oletuksella kuva on pikselilleen entinen)
- `kPeiliE` / `kPeiliT` (0..1, lähi- / kaukokäsi; asennon avain kuten `kE`/`kT`): käden muoto peilataan pituusakselinsa yli, peukalon puoli vaihtuu. 0 = nyt, 1 = peilattu; välillä (0,5) käsi kiertyy ohueksi sivuprofiiliksi (leveys ~ |cos|, ei veny; alaraja 0,2). `sekoitaAsento` sekoittaa arvon.
- `korttiKierto` (astetta, asennon avain; vaatii `kortti: 1`): kortti kääntyy pystyakselinsa ympäri, leveys ~ |cos| (pohja, reunus ja kuva yhdessä). 90 ° = reunatysten, yli 90 ° näkyy takapuoli (vaalea pahvi, jakoviiva, osoiteviivat, postimerkin kehys; ei tekstiä). 180 ° = takapuoli täysleveänä.

## piirraKasi(c, o): yksittäinen käsi kohtauksen omaan piirtoon (keho.js)
Sama käsi kuin hahmon oma (sama käsi v3, sama ääriviiva ja varjostus); käytä, kun käsi pitää piirtää esineen (esim. K05:n pyyhkeen) päälle.
`o`: `ranne [x,y]` ranteen paikka kuvakoordinaateissa (canvasin nykyisessä muunnoksessa) · `suunta [dx,dy]` yksikkövektori ranteesta sormenpäihin (kuva-y alas) ·
`H` pään mitta px (= hahmon korkeus / 7,5; käden koko KS x H) · `peili` 1 | -1 (peukalon puoli) · `ote` 0..1 (0 rento käsi = KADET[0], 1 puristusote = KADET[2], lineaarinen sekoitus) ·
`varit` { iho, ihoVarjo, viiva } (oletus KEHOVARIT.iho, .ihoV, .viiva).
Esim.: `piirraKasi(ctx, { ranne: [x, y], suunta: [Math.cos(a), Math.sin(a)], H: korkeus / 7.5, peili: -1, ote: 0.4 });`

## Käsi v3 (P46, 8.12.2026): sormet nivelineen, sama käsi kaikissa kohtauksissa
- Muodot `kE` / `kT`: 0 rento · 1 nyrkki · 2 ote · 3 kantaa · 4 auki · 5 lattea · 6 sormenpäät (tukee esinettä kärjillä). Väliarvot sekoittuvat.
- `kKiertoE` / `kKiertoT` (astetta): käsi kiertyy pituusakselinsa ympäri (3D-projektio; näkyvä puoli vaihtuu oikein). `kPeiliE/T` 0..1 = puoli kierrosta (vanha avain toimii).
- `kynaE` / `kynaT` 0..1: kynäote ja kynä käden osana; `kynaMitta` skaalaa kynän pituutta. Kohtaus ei piirrä kynää itse.
- Ranteen taittoraja 70 astetta (`ranneKulma`) on voimassa joka asennossa: IK-kohde, joka vaatisi enemmän, jää vajaaksi.
- Kortti irti kädestä: `korttiVapaa` 0..1, `korttiO` (lähikulma), `korttiAx` (pitkä sivu), `korttiSy` (lyhyt sivu, lyhentynyt).
- `zT` / `zE`: käsivarren piirtojärjestys. **Kaukokäsivarsi on vartalon takana (`zT = 1`), ellei kohtauksen asia vaadi muuta: se ei kulje rinnan tai huivin edestä (Niko P46).**
- **Kaukokäsivarsi on kahdessa yksikössä (P54, 15.12.2026).** Olka + olkavarsi piirtyvät AINA rungon taakse (z = min(`zT`, 1,9)); kyynärvarsi + käsi saa syvyytensä GEOMETRIASTA: edessä (z 8, pään yli), kun kämmenen keskikohta on rungon (hame ei) tai pään ääriviivan sisällä, muuten takana. `zT` on enää toive, joka säätää ääriviivoja jatkuvasti (zT <= 1,5: runko kutistuu 0,15 ja pää melkein pois, eli käsi pysyy takana ellei se ole syvällä rungon päällä; zT >= 6,5: kumpikin levenee 0,25 pään mittaa). Kyynärpään sauma on sama kuin yhdessä yksikössä (kumpikin yksikkö piirtää koko käsivarren, mutta vain oman puolensa kyynärpään kulmanpuolittajatason). Lähikäsi (E) pysyy yhtenä yksikkönä rungon ja pään edessä. Kohtaus ei aseta syvyyttä muuten kuin `zT`-toiveella.
- **Eheys (P54).** `luuranko`: IK-paino rajataan 0..1, kyynärpää ei yliojennu FK:ssa, luiden pituudet pysyvät vakioina ulottumattomissakin; `piirraKeho` korvaa ei-äärellisen (NaN, Infinity) luvun oletuksella ja piirtää lepoasennon, jos luuranko silti on rikki. Nykäysmittarin ajo (`--nykays`) raportoi `.md`:ssä osion "Eheys" (luun pituus yli 2 %, kyynärpään/polven väärä suunta, ranteen raja, NaN, olkapää irti, kaukokyynärvarren syvyyden vaihto kun se peittää runkoa tai päätä); löydetty syvyyden vaihto korjataan kohtauksessa asennon liikkeellä (käsi ei saa ylittää rungon reunaa kesken ruudun), ei syvyysluvulla.
- `TOIMINNOT.kirjoitus({pohja, esiin, kyna, rivi, irti, katse, pois})`: istuen kirjoittaminen. `esiin` kortti povitaskusta reidelle, `kyna` kynä sivutaskusta käteen, `rivi` kirjoitettu määrä riveinä (0..5), `irti` kärki irti paperista, `katse` katse ylös, `pois` kynä taskuun ja kortti käteen. Lähikäsi kirjoittaa, kaukokäsi tukee korttia sormenpäillä. Kortin jälki: `kirjoitusRivit(rivi)`, kärjen paikka `kirjoitusKarki(rivi)`.
- `piirraKasi`: lisävalinnat `muoto` (0..6), `kierto` (astetta), `puoli` ('E' | 'T'), `kyna`.
- `TOIMINNOT.korttiTaskuun(pohja, vaihe, {pito, kulma})` (P47): kortti ei saa ilmestyä käteen eikä kadota. `pohja` = asento ilman korttia (esim. `kavely(v)`), `vaihe` 0 = kortti lähikädessä rinnan edessä, 0..0,55 käsi vie kortin takin povitaskuun (kortti kääntyy syrjälleen), 0,55..1 tyhjä käsi palaa pohjan asentoon. Esiin ottaminen = vaihe 1 → 0. `pito: [x, y, kulma]` = oma pitopaikka. Kohtaus EI aseta `a.kortti`-arvoa itse tämän jälkeen. Vaiheen pitää kestää vähintään n. 1 s ja olla sidottu cueen.
- `paaAlas` (0..0,3): pää istuu syvemmällä hartioissa (lähikuvissa, joissa kaula näyttää pitkältä).

## Yhteiset käsitoiminnot (P53, 15.12.2026): kohtaus EI aseta käsiä omilla ik-vakioillaan
Kaikki `TOIMINNOT.<nimi>(v, p)`: v 0..1 (pehmeä; 0 = pohjan asento, 1 = valmis ele), `p.pohja` = asento, josta lähdetään (oletus per toiminto), `p.kasi` 'E' (lähi, oletus) | 'T' (kauko).
Ranne ei taitu yli rigin rajan (ranneKulma); kohde pitää olla alle `OJENNUS` (2,0 pään mittaa) olkapäästä, muuten käsi jää vajaaksi. Kuvat `runs/kortti/v5/rigi/kuvat/`.
- `kasiSilmille(v, {kasi})`: käsi otsalle silmien varjoksi (kämmen alas, sormet yhdessä), pää hieman ylös. Pohja seisoo.
- `kasiKorvalle(v, {kasi})`: käsi kupiksi korvan taakse, sormet ylös-eteen, pää kallistuu. Pohja seisoo.
- `kadetSuulle(v, {torvi | puhallus})`: kädet kuppina suulle huutoon (oletus) tai lähelle suuta puhallus (lämmitys). Kaukokäsi hieman edempänä (zT 8).
- `kadetPolvilla(v, {pohja})`: kädet reisillä, kämmenet alas; pohja istuva (`ASENNOT.laulaa`, `mattas`) tai polvillaan (oletus `polvillaan`).
- `paaKasiin(v, {pohja})`: kumartuu, kasvot käsiin, sormet otsalle/hiuksiin; pohja kuten kadetPolvilla.
- `kammenet(v)`: molemmat kämmenet ylös rinnan edessä (anova); kaukokäsi vähän edempänä.
- `kammenPintaan(v, kohde, {kasi, normaali, suunta, sormet, pohja})`: kämmen litteänä pisteeseen `kohde` [x,y] (rigin yksikköä). `normaali` 'vaaka' (oletus; normaali vaakasuora = PYSTY pinta: ovi, aita; `suunta` -1 = pinta hahmon edessä) | 'pysty' (normaali ylös = VAAKA pinta: jää, lankku, maa) | vektori [nx,ny]; `sormet` = sormien kulma alhaalta (oletus pitkin pintaa).
- `kadetLevalle(v)`: kädet levälle (sivukuvassa lähi taakse, kauko eteen), kämmenet alas; K03:n irti-ote ja K12:n siipien kPeili-arvot (0,295 / 0,705).
- `nyrkit(v, {kasi: 'E'|'T'|'molemmat', korkeus})`: nyrkit; korkeus 0 = alhaalla vartalon vieressä, 1 = koholla rinnan edessä (taisteluvalmis).
- `kanto(v)`: kantaa sylissä (halot, airon palat): kyynärvarret vaakaan vatsan/rinnan edessä, kämmenet ylös kuorman alla. Kuorma on kohtauksen; sen keskikohta on `otePiste(k,'E')` ja `otePiste(k,'T')` välissä.
- `kuulaKanto(v, {korkeus, katse, nosto, sade, muoto, pohja})` (Lasikuula, tuottaja 17.12.2026): 25 cm lasikuula kahdessa kädessä. Kämmenet kuppina kuulan pohjan alla (muoto 2,85), lähikäden sormet lasin alaosan edessä, kaukokäden sormenpäät näkyvät lasin etualareunassa (kaksi kättä). `korkeus` 0 vatsa .. 1 rinta (nosto), `katse` 0..1 pää kuulaa kohti, `nosto` (yks.) keinutuksen siirtymä ylös. Palauttaa `kuulaC` ja `kuulaSade`. Kuula piirretään rigissä kätten väliin: asentoon `{ ...TOIMINNOT.kuulaKanto(v, p), kuula: 1, kuulaPiirto: (ctx, x, y, r) => pallo(ctx, { x, y, r, ... }) }` (laitepikselit, kuula.js). Pohja voi olla `kavely`-ruutu (testattava liikkeessä). Peukalo lepää pallon kyljellä (oma peukaloasento `kp` [32, 22, 24, 20] painolla `kpw`, säädettävä `d.pE`/`d.pT`; tuottaja 17.12.). Ei: tarjotin, litteät sormet, peukaloton käsi.
- `korttiTaskuun(pohja, vaihe, {pito, kulma})`: (ei muutettu) toimii seisten, istuen ja polvillaan (pohja = asento ilman korttia); palauttaa itse `kortti` 0|1 niin, että kortti vaihtuu kun käsi on taskulla ja kortti on kääntynyt syrjälleen (86 °).
- Exportit: `otePiste(k, 'E'|'T')` = käden otekohta rigin yksiköinä (k = `piirraKeho`:n tai `luuranko()`:n paluuarvo; sama kuin px-muotoinen `k.otteet`), `korttiOtePiste(k)` kortin pitokohta, vakiot `KASI_OTE` ([0.38*KS, 0.03*KS]), `KORTTI_MITAT` ({W, H, ote}), `OJENNUS`, sekä `ikOte(G, hx, w)`, `luuranko(asento)` ja `kulmaA(v)`. Kohtaus ei kopioi lukuja 0.38*KS, 0.323 tms.

## Luontevuusanalyysi (P56, 15.12.2026): jokaisen asennon ja toiminnon kirjallinen analyysi ENNEN koodia
Muoto: (1) mitä oikea ihminen tekee (paino, selkä, pää, olka, kyynärpää, ranne, sormet, katse) · (2) mitä ele EI saa muistuttaa · (3) välivaiheen reitti.
Säännöt: `docs/saannot.md` 19 ja 19b. Rigin rajat: olkavarsi 1,1, kyynärvarsi 0,9 (pitkä pään mittaan), ranne max 70 astetta, lähiolkapää on rungon takareunassa.
**Siirtymät (P56):** `sekoitaAsento` sekoittaa käden, jos jommassakummassa on IK-paino, nivelkulmien kaarena (`sekoitaKasiIK`, `KAARI_VIIVE`): kyynärpää koukistuu ensin
(käsi nousee vartalon läheltä, ei suorana), olka seuraa, ranne viimeisenä; ei ranteen suoraa liukua eikä "toinen käsi ylös, toinen suorana" -välivaihetta. Kaikki uudet
käsitoiminnot ajavat v:n tällä (`kaari(f)`: `sekoitaAsento(f(0), f(1), pehmea(v))`); `pyoraily` irti samoin. `LEVALLE` = yhteinen levällekäsien FK-arvo (kadetLevalle, tasapaino, pyoraily).
`kammenPintaan` palauttaa `puuttuu` (rigin yksikköä): kohteesta puuttuva matka, jonka kohtaus kuromalla kehoa lähemmäs; käsi ei koskaan ojennu (`KURKOTUS` 1,73).
Eheysmittari: `ele.*`-rivit (ranne olkapään yläpuolella suorana, molemmat kyynärpäät lukossa yli 0,5 s, kämmenet vastakkain, taitos vastakkaisiin suuntiin) omassa osiossaan "Kielletyt eleet".

### ASENNOT
- `seisoo`: paino hieman toisella jalalla, hartiat rentoina, kädet reisien vieressä kyynärpäät pehmeästi koukussa, sormet puoliksi kiertyneet (kE/kT 0,35), kämmen reittä kohti, katse eteen. Ei: asento, jossa sormet levällään kameraa kohti tai kädet suorina "sotilaana". Välivaihe: ei omaa.
- `kavely_*`: vastakkaiset käsi ja jalka heilahtavat, kyynärpäät 15-25 asteen koukussa, olka ja lantio kiertyvät, pää tasaisena. Ei: marssi (suorat kädet), robotti. Syklin kaari: olka johtaa, ranne seuraa.
- `mattas`, `polvi`, `laulaa`: istuva selkä pyöreä, kyynärvarret reisillä, kämmenet reiden päällä, sormet pehmeät; pää laskee kohti katsetta. Ei: rukous (kämmenet vastakkain), ojennettu käsi. Ei omaa välivaihetta (nousu `sekoitaAsento`).
- `esine`, `tarttuu`, `torvi`: ote kahdella kädellä esineen kohdalla kyynärpäät koukussa, paino taakse vastapainoksi; torvessa pää kallistuu ja kyynärpää nousee sivulle, toinen käsi löysänä alhaalla. Ei: tervehdys.
- `uhma`, `leveasti`, `pystytuuli`: jalat leveästi, rinta ulos, leuka ylös; käsi lantiolla kyynärpää ulos (leveasti) tai rennosti alhaalla. Ei: suora nostettu käsi.
- `selin`, `tuulessa`: selkä kameraan, hartiat kasassa, kädet rennosti, sormet puoliksi kiertyneet; tuuli vie vaatteita, ei käsiä.
- `polvillaan`: paino lonkilla, kädet roikkuvat reisien vieressä kyynärpäät koukussa. `kantapailla`: istuu kantapäillä, kädet erillään reisillä (ei kämmenet vastakkain = ei rukous), kyynärpäät ulos. `kumartuu`: otsa maahan, kädet erillään edessä maassa kämmenet alas. Ei: rukous, antautuminen kädet ylös.

### TOIMINNOT
- `pyoraily`: ylävartalo eteen, kädet tangossa kyynärpäät koukussa; irti: selkä suoristuu ja kädet kohoavat kyynärpää edellä sivuille, molemmat kämmenet alas, käsivarret 10-20 astetta olkalinjan alapuolella, kyynärpäät 20-30 astetta koukussa. Ei: hakaristi, lintu "toinen ylös, toinen alas", natsitervehdys. Välivaihe: kaarisekoitus (kyynärpää ensin).
- `kirves`: koko kehon isku (jalat, lantio, selkä); ylhäällä kaukokäsi on varressa, ei pään takana piilossa. Ei: ojennettu käsi. Välivaihe: terä kaartaa pään sivuitse.
- `soutu`: selkä ja jalat vetävät, käsivarret seuraavat; ei omaa muutosta.
- `tasapaino`: kädet levälle kuten kadetLevalle (kämmenet alas, hieman olkalinjan alla), paino vastakkaiselle puolelle. Ei: lintu, hakaristi.
- `kammen`: kyynärpää selvästi koukussa (alle 110 astetta), kämmen ylös rinnan korkeudella lähellä vartaloa, katse käteen. Ei: tervehdys, osoitus. Välivaihe: kyynärpää johtaa, käsi nousee vartalon vierestä.
- `kortti`, `kirjoitus`, `korttiTaskuun`: katse ja selkä kortille, lähikäsi pitää, kaukokäsi istuen lepää reidellä kämmen alas (ei ojossa kämmen ylös). Ei: ojennettu käsi. Välivaihe: kortti nousee povesta kyynärpään kaarella.
- `kasiSilmille`: tähystäjä nojaa vähän eteen, pää ylös, käsi lippana kulmakarvoilla kämmen alas, sormet yhdessä, kyynärpää alas-eteen. Ei: tervehdys, vilkutus. Välivaihe: käsi nousee kyynärpää edellä rinnan edestä.
- `kasiKorvalle`: kuuntelija nostaa leukaa ja kääntää korvaa, käsi kuppina korvan taakse, kyynärvarsi leuan alta, kasvot näkyvät. Ei: pää käsissä, tervehdys. Tunnettu heikkous: kaukokäden (T) versio on huono (kyynärpää kasvojen edessä); käytä `kasi: 'E'`.
- `kadetSuulle`: torvi = pää ylös, yksi kupera käsi suun sivulla, kyynärpää alhaalla (kaukokäsi piilossa rungon takana); puhallus = pää kumartuu, kädet kuppina rinnan edessä kuin pientä lintua pitäen. Ei: rukous.
- `kadetPolvilla`: kädet reisillä, kyynärpäät koukussa (ei suorana alas), selkä hieman pyöreä.
- `paaKasiin`: selkä pyöristyy, pää painuu käsiin, kämmenet silmillä, sormet hiuksissa, kyynärpäät polvilla; kaukokäsi pään takana. Ei: rukous. Välivaihe: kädet nousevat erillään.
- `lammittely` (P64, `TOIMINNOT.lammittely(v, {pohja})`): lämmittelee käsiään tulen (kiukaan luukun) edessä: molemmat kädet auki tulta kohti rinnan ja vyötärön välissä; KÄMMENET TULTA PÄIN (eteen, katsesuuntaan; ei ylös, ei katsojaan, ei itseen; sivukuvassa kämmen kapea, kämmenselkä hahmoon päin), sormet ylös-eteen (n. 45 astetta), hieman harallaan ja pehmeästi koukussa, kyynärpäät koukussa lähellä kylkiä, kaukokäsi vähän edempänä ja ylempänä, pää kumartuu hieman tulta kohti; pohja seisoo / polvillaan / kantapailla. Ei: seis-ele, rukous (kämmenet eivät vastakkain, normaali vain 0,15 sisäänpäin), tervehdys, suorat käsivarret. Välivaihe: kaarisekoitus (kyynärpää ensin).
- `kammenet`: kyynärpäät sivuilla 90 asteessa, kyynärvarret eteen vyötärön korkeudelle, kämmenet ylös, sormet pehmeät (anova). Ei: koditon kerjääjä, tervehdys.
- `kammenPintaan`: kyynärpää aina 90-120 astetta, kämmen rinnasta olkapäähän, sormet ylös; jos kohde kauempana, keho liikkuu (`puuttuu`). Peilikuva tarkka peili.
- `kadetLevalle`: kuten tasapaino.
- `nyrkit`: kyynärpäät jyrkästi koukussa lähellä vartaloa, nyrkit rinnan edessä (korkeus 1) tai vatsan edessä (0). Ei: työntö, ojennettu nyrkki.
- `kanto`: kyynärpäät 90 astetta sivuilla, kyynärvarret kuorman alla vatsan korkeudella, sormet kaartuvat ylös. Ei: ojennettu tarjotin.
