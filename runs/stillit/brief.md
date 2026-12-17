# Stillit: Lasikuulan kuvallinen versio (tuottaja 17.12.2026)

Tavoite: kuusi esimerkkikuvaa käsikirjoituksesta v4. Niko arvioi niistä, mätsääkö tyyli, ennen kuin mitään tehdään liikkeeseen (Niko 17.12. klo 15.43: "ei vielä tehdä oikeasti sitä videota, eikä tarvitse renderoida liikettä, mutta rendaa nyt tämmöiset esimerkkikuvat, mistä mä voin antaa palautetta").

Sitovat lähteet ovat tässä järjestyksessä:
1. `docs/visuaalinen_tyyli.md` (v5)
2. `docs/kasikirjoitus.md` (v4: osa 1, osan 2 §0 ja §A sekä mainittu otos)
3. `docs/saannot.md` (§0, B, F)

Tämä tiedosto tarkentaa, mitä kussakin kuvassa on. Jos tämä on ristiriidassa tyylioppaan kanssa, tyyliopas voittaa.

## Miten tehdään (saannot §F)
- Rakennetaan olemassa olevalla: `visual/kortti.js` (ohje `visual/KORTTI.md`), hahmo `visual/keho.js` ja `hahmo.js` (ohje `visual/KEHO_ASENNOT.md`), runko ja `S`-rajapinta (`visual/RUNKO.md`). Mallia näkee esimerkiksi tiedostoista `kohtaukset/k02.js` ja `k06.js`. Niiden maisemia ei kopioida.
- Uutta tehdään vain nämä: `visual/kuula.js`, `visual/kohtaukset/pysakki.js`, `kuula_harju.js`, `kuula_sauna.js` ja `kuula_tunturi.js`, sekä niiden tarvitsemat uudet muodot kohtaustiedoston sisällä tai `kuula.js`:ssä.
- Jokaisella kohtauksella on `paperi: 0`, koska postikortin paperipinta kuului vanhaan tyyliin.
- Teksti piirretään kanvakseen, ei DOM-tekstinä.
- Kuva on oikein stillin hetkellä. Liikettä ei vielä arvioida. Kaikki ajat tulevat silti cueista (`S.cue`, jaksot ja iskut), ei sekunneista, jotta koodi kelpaa liikkeen pohjaksi. Ankkuritaulukko on tiedoston alussa.
- Ei `Math.random`ia eikä `Date`a.
- Työkopio on `/home/claude/proj`. Mitään ei viedä Nikon koneelle ennen kuin hän on nähnyt kuvat.
- Still tehdään projektin omalla komennolla, jokainen kierros omaan hakemistoonsa:
  `cd /home/claude/proj && PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome node render/lukittu.mjs --data build/kullervo1 --page "visual/index.html?kohtaus=<id>&ali=4" --stills <aika> --dir runs/stillit/<id>_<kierros>`
- Rakentaja katsoo jokaisen stillinsä itse ja vertaa sitä kortin tarkistuslistaan ennen raporttia.

## Tuottajan ratkaisut, joissa lähteet olivat ristiriidassa tai vaiti
1. **Kuulat eivät hehku omaa valoa** (tyyliopas §3 voittaa kuvakäsikirjoituksen A5:n "oma valo heikko"). Niiden värit näkyvät ikkunan oman lampun valossa.
2. **Katulampun varjo lasketaan geometriasta.** Lamppu on pistevalo 5 m korkeudella, joten varjon pituus on hahmon korkeus × etäisyys lampusta / (5 m − hahmon korkeus) ja suunta lampusta poispäin. A4:n "2,2 × pituus" ei päde, koska se ei sovi lampun etäisyyteen. Sateessa varjo on pehmeä.
3. **Tunturissa ei ole punaista** (tyyliopas §8: punainen säästetään K19:ään). Ruska, kääpiökoivut ja lehdet ovat syvää oranssia ja ruosteen ruskeaa.
4. **Ulkopaikan järjestys vasemmalta oikealle:**
   - katulamppu (pylväs 5 m),
   - 2 m väli,
   - pysäkkitolppa (3 m, tyhjä sininen kiekko 0,45 m) katoksen vasemmalla kulmalla,
   - katos (2,2 m leveä, 2,4 m korkea, takaseinä umpinaista lautaa, penkki 2 m × 0,45 m) myymälän etuseinän edessä 0,3 m irti seinästä,
   - 0,4 m väli,
   - ikkuna (3 × 1,5 m, alareuna 0,9 m),
   - loput myymälän seinää ja ovi (1 × 2,1 m, rullaverho alhaalla).

   Myymälä on 9 m leveä ja 4 m korkea, ja sen musta tasakatto on 0,6 m seinän yli. Tie kulkee kuvan alaosassa vasemmalta oikealle ja kaartaa oikealla metsään.
5. **Alkuruudun teksti** sijoittuu ikkunan alapuoliselle pimeälle alueelle, eli seinän alaosaan ja jalkakäytävän reunaan, koska ikkuna täyttää kuvan leveydestä ison osan.

## Yhteistä kaikille kuville
- Tyyli on isoja litteitä väripintoja ja kovia rajoja. Jokaisella muodolla on valosävy ja varjosävy. Ei liukuvärimössöä, ei kohinalaikkuja eikä fotorealismia.
- Kerroksia on vähintään kolme. Tyhjää tilaa on vähintään 30 %, eikä horisontti ole keskellä.
- Mikään ei näy toisen läpi. Aallot ovat vain vedessä.
- Yksi nimetty päävalo. Varjot lähtevät kosketuskohdasta valosta poispäin, samaan suuntaan ja samanpituisina. Sateessa varjo on pehmeä tummuma.
- **Kullervo:** 1,8 m, yönsininen anorakki, luunvalkea villapaita, harmaat housut, indigonsiniset raitasukat, vaelluskengät ja okra reppu.
  - Tukka on kuvan ainoa kylläinen keltainen.
  - Ei hymyä. Ei mitään kädessä. Hän seisoo maassa.
  - Vain rigin olemassa olevat asennot ja toiminnot (KEHO_ASENNOT.md). Jos jotain ei voi tehdä, lähin rigin keino valitaan ja kerrotaan raportissa.
- **Kuulan sisällä:**
  - Lasin kaari näkyy hentona heijastavana viivana kuvan ylä- ja sivureunoissa (ei kehys eikä ympyrä).
  - Hile leijuu nesteessä silmukoina. Se näkyy vain valossa, peittää enintään 12 % kuvasta, eikä sitä ole kasvojen päällä.
- **Ulkona:** sade näkyy vain valossa (lampun kartio ja ikkunan valo). Muu on pimeää. Vuosi 2027 näkyy tuulivoimaloiden valkoisina vilkkuina ja tien LED-valoina, pieninä valkoisina pisteinä.
- **Ei tekstiä** missään muualla kuin kuvassa 1. Pysäkin kiekko ja myymälän otsalauta ovat tyhjiä.

## `visual/kuula.js`: sopimus (nimet ja parametrit kiinteät; rakentaja 1 toteuttaa, muut käyttävät)
```js
export const KUULAT = { harju, sauna, tunturi, pysakki }   // paletit (tyyliopas §3) ja kunkin hilelaji
export function kaari(c, o)       // K.pysyva-tasossa (ruutukoordinaatit 1920x1080). o: { voima 0..1 (1 = K08-d:n koko kaari taivaalla, 0.35 = hento reunaviiva sisäkuvissa), vari, saro 0..3, t }
export function hile(c, o)        // nykyiseen tasoon. o: { t, S, laji: 'siemen'|'siitepoly'|'kipina'|'tuhka'|'lehti'|'lumi'|'sade'|'lasipoly'|'hoyhen',
                                  //   alue: [x0,y0,x1,y1], maara, siemen, leiju 0..1 (0 = putoaa kuin sade, 1 = leijuu nesteessä), pysahdys 0..1 (1 = jäätynyt paikalleen),
                                  //   valo: (x,y) => 0..1 (hiukkanen näkyy vain valossa), vapaa: [[x,y,r], ...] (kasvot ja cue-kohta), mittakaava }
export function saro(c, o)        // o: { x, y, r (lasin säde px), vaihe 0..3, valo: [dx,dy] (mistä valo osuu), kirkkaus }
export function kuulaEsine(c, o)  // kuula hyllyllä. o: { x, y (jalustan alareuna), d (lasin halkaisija px), laji: 'harju'|'sauna'|'tunturi', t, S, saro 0..3, lamppu: [x,y] (heijastuspiste), valo }
```
- Hileen liike on musiikkia: korkeus seuraa `melodia_f0`:aa, tiheys `orkesteri_aanekkyys`tä ja nopeus `tempo`a, kaikki inertialla (`S.voima` tai `S.pehmea`). Hiukkasen paikka on t:n puhdas funktio.
- `kuulaEsine` piirtää 25 cm lasipallon ja 10 cm tumman puujalustan:
  - lasin kaaren heijastus ja katulampun piste ylävasemmalla,
  - kontaktivarjo hyllyllä,
  - sisällä pienoiskuva saman kuulan tunnuskuvasta samoilla väreillä: harju = harjanne kahden järven välissä ja aurinko; sauna = musta järvi, saunan siluetti, nuotion piste ja kipinät; tunturi = loiva rinne, siniset kaukotunturit ja matala aurinko,
  - hile pienenä.

  Sade ei ole kuulan pinnalla, koska kuulat ovat ikkunan takana. Sadeviirut kuuluvat ikkunalasiin (pysakki.js).

---

## Kuva 1 · K01-a · 5,0 s · alkuruutu (`pysakki`)
Musiikki: alun jousikuvio, sade tihenee (`cresc_kaari_001`). Teksti on täysin näkyvissä 4,3–6,8 s.
- **Rajaus:** frontaali hyllykuva. Ikkuna täyttää 65 % kuvan leveydestä (noin 416 px/m) ja on vaakasuunnassa keskellä. Kamera on samalla korkeudella kuin hylly. Häntä ei ole kuvassa.
- **Ikkuna:** tummaksi maalattu umpinainen kehys. Sen takana vaalea puinen takaseinä noin 0,5 m syvyydellä: takaseinän takana ei näy mitään, eikä myymälän sisätilaa näy. Hylly on 0,1 m ikkunan alareunan yläpuolella.
- **Kuulat:** halkaisija noin 104 px, jalusta noin 42 px. Paikat ovat 0,7, 1,5 ja 2,3 m ikkunan vasemmasta reunasta: vasen harju (kullanvihreä), keskimmäinen sauna (oranssi), oikea tunturi (kylmä meripihka ja sininen). Värit erottuvat selvästi toisistaan jo tästä etäisyydestä.
- **Ikkunalasi:** 10–20 sadevesiviirua valuu mutkitellen. Tien LED-valo heijastuu valkoisena pisteenä lasin oikeassa yläosassa.
- **Valo:**
  - Päälähde on ikkunan oma lamppu, joka on lämmin, ylhäällä ikkunan sisäpuolella eikä näy kuvassa. Se valaisee takaseinän, hyllyn ja kuulat, ja kuulilla on pehmeä kontaktivarjo hyllyllä.
  - Katulamppu on kuvan vasemman reunan ulkopuolella. Se antaa kylmän valkoisen reunavalon ikkunan kehyksen vasempaan reunaan ja sadeviiruihin vasemmalla.
  - Märällä jalkakäytävällä on ikkunan keltainen valolaatta.
  - Katoksen oikea reuna näkyy vasemmassa laidassa pimeänä umpinaisena lautana.
- **Sade:** viiruja näkyy vain ikkunan valoa vasten ja vasemmassa laidassa lampun valossa. Tiheys on noin puolet huipusta.
- **Teksti:** JEAN SIBELIUS · KULLERVO OP. 7 · I
  - järjestelmän serif, versaalit noin 26 px, väljä kirjainväli,
  - valkoinen 80 % peittävyydellä,
  - vaakasuunnassa keskellä, y noin 930, ikkunan alapuolisella pimeällä alueella eikä kuulien päällä.
- **Ei:** kylttejä, muuta tekstiä, muita esineitä hyllyllä eikä kuulien hehkua.

## Kuva 2 · K02-d · 26,6 s · hän odottaa pysäkillä (`pysakki`)
Musiikki: pääteeman loppu, `ritardando_001`. Hän pysähtyi pysäkille iskulla 25,7 s ja katsoo tyhjää märkää tietä, jota pitkin tuli: bussia ei tule.
- **Rajaus:** KO. Kamera on tien toisella puolella ja katsoo myymälän etuseinää. Kuva-ala on noin 8 m leveä (240 px/m), joten hän on noin 430 px eli 40 % kuvan korkeudesta, jalat noin y 900. Kuvassa näkyvät vasemmalta: lampun pylväs vasemmassa laidassa, katos, hän pysäkkitolpan kohdalla, sekä ikkuna ja kolme kuulaa oikealla (pieninä, värit tunnistettavat).
- **Taso:**
  - Alin 25 % on märkää asfalttia ja reunakiveä.
  - Sitten 2 m jalkakäytävää, pysäkki ja myymälä.
  - Katon yllä on tummien kuusten umpinainen siluetti kylmää yötaivasta vasten. Horisontissa 2–3 tuulivoimalan valkoista vilkkua ja tien LED-valot kaukana pieninä pisteinä.
- **Valo:**
  - Päälähde on katulamppu: kylmä valkoinen, pistevalo 5 m korkeudessa, kartio maassa noin 6 m.
  - Hän on kartion sisällä noin 2 m lampusta oikealla, joten hänen pehmeä varjonsa lankeaa oikealle lampusta poispäin (pituus geometriasta, ratkaisu 2).
  - Ikkuna on heikko lämmin pinta: se antaa keltaisen laatan märälle jalkakäytävälle ja hennon lämpimän sävyn hänen oikeaan kylkeensä, mutta ei varjoa.
- **Sade:** näkyy kartiossa ja ikkunan valoa vasten. Muualla on pimeää.
- **Kullervo:**
  - Seisoo (`seisoo`), kädet alhaalla, paino toisella jalalla.
  - Vartalo on kulkusuuntaan oikealle, pää kääntyneenä taakse vasemmalle tielle päin. Jos rigissä ei ole pään kääntöä taakse, koko hahmo katsoo vasemmalle, ja se kerrotaan raportissa.
  - Ilme on odottava ja painava, leuka vaakatasossa, ei hymyä.
  - Märkä tukka on kuvan ainoa kylläinen keltainen. Mitään ei ole kädessä.
- **Ei:** bussia, autoja kartiossa, tekstiä eikä läpinäkyvää katosta.

## Kuva 3 · K03-c · 38,0 s · kesäharju, hän pyörällä (`kuula_harju`)
Musiikki: pääteema jousilla. Nouseva pyyhkäisy oli 37,5 s, ja siemenparvi nousee kaarena hänen takanaan.
- **Rajaus:** KO sivusta, kamera ajaa rinnan. Hän ja pyörä ovat noin 45 % kuvan korkeudesta keskivasemmalla, ja hän ajaa vasemmalta oikealle.
- **Kerrokset:**
  - Etualalla on harjutien reunan hiekka ja kanerva sekä yhden männyn runko vasemmassa laidassa, joka liukuu ohi.
  - Keskellä on 3 m leveä harjutie hiekkavyönä, pari harjutien kiveä (0,3–0,5 m) ja koivu tien takareunalla.
  - Taustalla harju laskee järveen, ja järven pinnalla on auringon kimallus vain vedessä. Vastaranta ja kolme sinistyvää metsäkerrosta ilmaperspektiivissä, avoin taivas.
- **Valo:**
  - Keskikesän aurinko on 25° korkeudella, kameran vasemmalla ja hieman hänen takanaan.
  - Hänen ja pyörän varjo lankeaa tielle oikealle ja kameraa kohti, noin 2,1 × korkeus. Puiden varjot lankeavat samaan suuntaan.
  - Hänellä on lämmin reunavalo tukassa, hartioissa ja selässä.
- **Hile:**
  - Koivun siemenet (ruskeat, siivekkäät) ja kultainen siitepöly.
  - Yksi parvi nousee kaarena hänen takaansa vasemmalta alhaalta oikealle ylös.
  - Hile kimaltaa vain valossa, ei ole kasvojen päällä ja peittää enintään 12 %.
- **Lasi:** hento kullanvärinen heijastava kaari ylä- ja sivureunoissa.
- **Kullervo:**
  - Pyöräilee (`TOIMINNOT.pyoraily`), kädet tangossa ja leuka ylhäällä (hypyn jälkeen).
  - Ilme on rento ja avoin, silmät kirkkaat, suu hieman raollaan, ei hymyä.
  - Ajoviima liikuttaa tukkaa hennosti.
  - Pyörä on kiinteä ja umpinainen, ilman kaksoisviivoja.
- **Ei:** taloja, kattoja, muita ihmisiä eikä aaltoja kiinteän päällä.

## Kuva 4 · K05-d · 99,0 s · sauna, hän tulen ääressä (`kuula_sauna`)
Musiikki: sivuteema, käyrätorvi. Tremolo soi alla, ja laulu alkaa vasta 101,5 s.
- **Rajaus:** PK sivusta. Hän istuu pölkyllä vasemmalla keskellä kasvot oikealle tuleen päin. Nuotio on oikeassa kolmanneksessa alhaalla.
- **Kerrokset:**
  - Hänen takanaan vasemmalla on saunan hirsiseinä (vaakahirret, lovetut nurkat) ja pieni lämpimästi valaistu ikkuna (0,6 m). Halkopinon pää näkyy vasemmassa laidassa yksittäisinä pölkkyinä, joilla jokaisella on oma ääriviiva.
  - Tulen takana on musta järvi ja vastarannan musta metsä, jossa ei ole yhtään valoa.
  - Syysillan hämärä taivas: ylhäällä syvä sinivioletti, horisontissa vain himmeä lämmin harmaa.
- **Nuotio:** kivirinki (1,2 m), liekit litteinä kerroksina (oranssi, keltainen, ydin vaaleampi) ja hiillos.
- **Valo:**
  - Päälähde on nuotio maan tasalla oikealla.
  - Hänen ja pölkyn varjo lankeaa vasemmalle maahan ja nousee saunan seinälle isona ja pehmeänä.
  - Hänen etupuolensa ja kasvonsa ovat tulen oranssissa, ja selkäpuoli on tumma.
  - Saunan ikkuna on heikko pinta, joka ei heitä varjoa.
- **Hile:** kipinät (oranssi, punertava ja tumma tuhka) nousevat tulesta kaarevia ratoja oikeassa laidassa, ja harmaita tuhkahiutaleita leijuu hitaasti. Kasvojen edessä ei ole hilettä.
- **Lasi:** hento lämmin kaari ylä- ja sivureunoissa.
- **Kullervo:**
  - Istuu (istuva asento kuten `laulaa`, kyynärvarret reisillä tai kämmenet polvilla), katse nuotiossa.
  - Ilme on hiljainen ja keskittynyt, suu kiinni, ei hymyä.
  - Pieni hengityshöyry näkyy tulen valossa suun edessä.
- **Ei:** muita ihmisiä eikä valoa vastarannalla. Mitään ei ole kädessä.

## Kuva 5 · K07-b · 170,0 s · tunturi, hän nousee rinnettä (`kuula_tunturi`)
Musiikki: päätösryhmän nousu (Fis-duuri). Hän nousee raskain askelin iskuilla.
- **Rajaus:** KO, sivuttaisajo. Hän on noin 35 % kuvan korkeudesta vasemmalla keskellä ja kävelee vasemmalta oikealle ylös loivaa kivikkorinnettä (alle 15°). Lakea näkyy oikealla ylhäällä.
- **Kerrokset:**
  - Etualalla on yksi lohkare (enintään 1,5 m) oikeassa tai vasemmassa alakulmassa, jäkälää (luunvalkea) ja kääpiökoivuja (0,4 m, syvä oranssi ja ruoste).
  - Keskellä on rinne, jossa on 4–6 lohkaretta (0,5–1,5 m, yksikään ei peitä häntä).
  - Taustalla on 3–4 kerrosta sinertäviä kaukotuntureita ja yksi kaukainen järvi kylmänä vaaleana pintana. Taivas on laaja.
- **Valo:**
  - Matala aurinko on vasemmalla 6° horisontin yllä, ja se näkyy kuvassa vasemmassa reunassa kylmän meripihkan sävyisenä kiekkona.
  - Varjot ovat pitkiä (noin 9 × korkeus) ja lankeavat oikealle ja kameraa kohti, kaikki samaan suuntaan.
  - Hän on vastavalossa: tummempi, reunavalo selässä, tukassa ja hartioissa, kasvot tummempina mutta luettavina.
- **Hile:** ruskan lehdet (oranssi, 7 cm, litteä ellipsi) pyörivät hitaasti ja leijuvat. Kasvojen päällä ei ole lehtiä.
- **Lasi:** hento kylmän meripihkan sävyinen kaari ylä- ja sivureunoissa. Ei säröä vielä, koska S1 tulee vasta 177,2 s.
- **Kullervo:**
  - Raskas kävely (`kavely`), etunoja alle 15°, katse laella ylhäällä oikealla.
  - Ilme on ponnisteleva ja päättäväinen, ei hymyä.
- **Ei:** punaista, rakennuksia, röykkiötä eikä polkua.

## Kuva 6 · K08-d · 216,0 s · paljastus: hänen maailmansa on kuula (`pysakki`)
Musiikki: kehittely alkaa. Täysi pysähdys oli 214,7 s, ja sade roikkuu ilmassa liikkumatta.
- **Rajaus:** YK, ilman häntä. Kamera on vetäytynyt ja kallistunut ylös.
  - Alin 20–25 %: myymälän katon reuna, katoksen katto ja katulampun valaisin, joka on alhaalla valolähteenä ja jonka valo hehkuu ympärillään.
  - Oikealla alhaalla kuusten umpinainen siluetti, johon tie kaartuu.
  - Kaikki muu on taivasta.
- **Taivas:**
  - Lasin kaari on suurena hentona heijastavana viivana vasemmasta yläkulmasta kaartuen oikeaan reunaan (`kaari` voima 1).
  - Sen ylävasemmassa osassa on särö S1: hiusviiva, joka on 12 % kaaren korkeudesta, heijastaa kuun valon ja on samanmuotoinen kuin kuulan 3 särö.
  - Kuu on vaalea laikku pilven takana vasemmassa yläreunassa. Pilvet ovat isoja tummanharmaita litteitä muotoja.
- **Horisontti oikealla, tien suunnassa:**
  - Pieni lämmin kullanvihreä hehku (kesäharjun valo, sama sävy kuin hyllyn kuulassa 1) on yksi valopiste puiden yllä, ei suuri valo.
  - Sen vieressä 2–3 tuulivoimalan valkoista vilkkua.
- **Hile = sade pysähtyneenä:** sadepisarat roikkuvat ilmassa pieninä pisteinä ja lyhyinä viiruina. Ne näkyvät lampun valossa ja hennosti kuun valaisemaa pilveä vasten. Muualla on pimeää.
- **Valo:** katulamppu alhaalla ja kuu ylhäällä.
- **Ei:** häntä, tekstiä eikä punaista. Kuun ympärillä ei ole renkaita.

## Raportti (rakentaja)
Raportissa ovat:
- tiedostot,
- stillien polut,
- kortin tarkistuslista kohta kohdalta: täyttyy tai ei täyty, rehellisesti,
- mitä rigillä ei saanut tehtyä ja mitä tehtiin sen sijaan.

Kuvia ei kuvailla paremmiksi kuin ne ovat.
