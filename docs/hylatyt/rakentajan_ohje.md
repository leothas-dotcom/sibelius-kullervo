# Rakentajan ohje – Postikortteja Suomesta (tuottaja 7.12.2026)

Olet kohtausrakentaja. Vastaa suomeksi. Tuottaja päättää; sinä rakennat omat kohtauksesi ja raportoit. Aikaa 60 minuuttia.
Muut rakentajat tekevät samaan aikaan muita kohtauksia: ÄLÄ muuta yhteisiä tiedostoja (`visual/kortti.js`, `keho.js`, `hahmo.js`,
`runko.js`, `data.js`, `aikajana.js`, `docs/`). Jos kirjastosta puuttuu palikka, piirrä se omassa kohtaustiedostossasi.
Kohtaus KNN → `visual/kohtaukset/kNN.js`, id `'kNN'`.

## KIERROS 3 (7.12.2026, Nikon palautteen P20 ja P21 jälkeen) – tämä osa voittaa alla olevan
**Hyväksymiskriteeri (Nikon sanat, sanatarkasti):** "Haluan, että aamulla on valmis video, joka tuo esiin 1) millainen hahmo Kullervo
on 2) On visuaalisesti mielenkiintoinen, ei mikään silhuetti, vaan toimiva, ja monipuolinen hahmo, jolla on ilmaisuvoimaa, ilmeitä, ja
se näyttää hyvältä. Käytä omaa kriittistä ajattelua siihen että vaadit niin monta iteraatiota kalervosta, että siitä tulee hyvä
3) visualisaatio seuraa musiikkia, ja KAIKKI TEEMAT, KAIKKI CUET ovat selvästi näkyvissä (ei peittyneitä, jokainen kuva on selkeä, ja
ohjaajalla on selvä visio, mitä kohtauksia pitää olla että edellä olevat on toteutettu 4) Mieti ohjaajan kanssa kuvakäsikirjoitus,
jonka toteutatte piirulleen. Ja se pitää tulla taustatutkimuksesta, visuaalisesta tyylistä ja musiikin cue:ista"
Lue lisäksi `docs/tuotanto.md`:n jaksot P20 ja P21 (Nikon palaute vedoksesta, sanatarkasti) ENNEN kuin teet mitään.

Mitä muuttui:
1. Kohtaukset eivät ala postikortteina. Reunusta ja kuvatekstiä ei ole (kirjasto pakottaa `kehys = 0`); älä rakenna alkua sen varaan.
2. `docs/kasikirjoitus.md`:n osa VERSIO 2 (V2.1–V2.6) on sitova ja voittaa version 1. Jokaisessa kohtauksessa HALUAA · TEKEE · ESTE ·
   TUNNE (taulukko V2.3), korttirituaali (V2.5), viisi musiikkikerrosta (V2.4) ja logiikan tarkastus (V2.6).
3. Ei kuolleita hetkiä: hän ei seiso katsomassa. Yli 4 s ilman hänen tekoaan = vika.
4. Säilytä toimiva: kasvojen kääntymiset, hahmon perusanimaatio, miljööt ja värit (Niko: "todella hienoja ja todella upean näköisiä").
   Muuta sitä, MITÄ HÄN TEKEE, älä maisemaa.
5. Raportissa per kohtaus: (a) yksi lause "haluaa–tekee–este–tunne" sellaisena kuin se stilleistä näkyy, (b) viisi musiikkikerrosta:
   vastaanottaja ja datan nimi, (c) V2.6:n viisi kohtaa: tarkastettu / vika, (d) pisin väli ilman tekoa sekunteina.
6. Liike tarkastetaan liikkeenä: renderöi lyhyt pätkä (`--start A --end B --out runs/kortti/<id>/<nimi>.mp4`, enintään 12 s) tai
   ruutusarja 1/30 s välein, älä pelkkiä yksittäisiä stillejä.

## Lue ensin (kokonaan, tässä järjestyksessä)
1. `docs/kasikirjoitus.md` (SITOVA: tarina, säännöt ja omat kohtauksesi tarkasti, muut silmäillen)
2. `docs/visuaalinen_tyyli.md` (versio 4)
3. `visual/KORTTI.md` (korttikirjasto) ja `visual/RUNKO.md` (S-API)
4. `visual/kohtaukset/k02.js` = HYVÄKSYTTY mallikohtaus: tee samalla tavalla ja samalla laadulla. Katso sen stillit
   `runs/kortti/k3/t007.5.png` ja `runs/kortti/k4/t028.0.png`.
5. `visual/KEHO_ASENNOT.md` (hahmon asennot ja toiminnot)
6. Omat cue-korttisi `runs/kortit/KNN.md`

## Vaatimukset
1. Jokainen kohtaus on postikortti: alkaa reunuksineen (kehys 1), kuvateksti käsikirjoituksen otsikosta; kamera menee sisään
   kohtauksen ensimmäisessä sisäisessä cuessa. Alku- ja loppuaika käsikirjoituksen otsikkorivin id:istä. Ei kovakoodattuja
   sekunteja: vain cue-id:t (`S.cue(id).t`), ankkurit, teemaesiintymät (`annotations/teemat_kullervo1.json`) ja kanavat.
2. Tapahtumat täsmälleen käsikirjoituksen mukaan ja sen nimeämissä cueissa. Jokaisella iskulla eri vastaanottaja; ei koko ruudun
   välähdystä, tärähdystä tai pysäytystä. Inertia ja kitka (`S.voima`, `S.pehmea`, `S.ennakoi`), ei pomppimista.
3. Jouset ja orkesterin taso liikuttavat maata (vesi, tuuli, lumi, eläimet), puhaltimet ja teemat häntä (eleet, hengitys, laulu).
   Mikään ei ole täysin paikallaan.
4. Kasvot: käsikirjoituksen "Kasvot"-rivin puoli- tai lähikuva on pakollinen (puolikuvassa hahmo vähintään 60 % kuvan korkeudesta).
5. Tyyli kuten k02: litteä julistekuvitus, 4–6 väriä per kortti, yksi valo, pitkät varjot, 5–7 syvyystasoa, selvä parallaksi.
   EI PUNAISTA missään ennen K19:ää (ei punamultaa; rakennukset okraa, harmaata, valkoista; ruska okraa ja oranssia). Tukka on
   kuvan ainoa kylläinen keltainen. Talvikohtauksissa `talvi: 1`.
6. Täytä omien cue-korttiesi sarake KUVAN VASTINE joka riville lyhyesti (pienille cueille saa olla kanavapohjainen vastine).
   Muokkaa tiedostoa suoraan; ÄLÄ aja `analysis/kortit.py`:tä ilman valintaa `--tarkista` (se ylikirjoittaa kortit).
7. Kohtaustiedoston alkuun ankkuritaulukko kommenttina (cue-id → kuvan tapahtuma).

## Työjärjestys
Tee ensin KAIKKI kohtauksesi toimiviksi perustasolle (kortti, miljöö, hahmon toiminta, pääcuet), renderöi stillit, katso ne, sitten
paranna heikointa. Stillit (yksi renderi kerrallaan, lukko jonottaa):
`node render\lukittu.mjs --data build/kullervo1 --stills <ajat pilkuilla> --dir runs/kortti/<id> --page "visual/index.html?kohtaus=<id>&ali=2"`
Neljä stilliä per kohtaus: alku korttina, pääkäänne, kasvokuva, loppu. Katso itse (Read) enintään 3 kuvaa per kohtaus per kierros ja
korjaa selvät viat (tyhjä tai sekava kuva, hahmo leijuu tai väärän kokoinen, konsolivirhe, punaista).

## Raportti tuottajalle (alle 200 sanaa)
Per kohtaus yksi rivi (valmis / mikä puuttuu käsikirjoituksesta), stillien kansiot, ja rehellisesti heikoin kohta.

## Erityistä ryhmittäin
**A (K01, K03, K14, K15):** K01 ilman hahmoa, kuvateksti "Suomi · tuhansien järvien maa". K03: `TOIMINNOT.pyoraily`, kamera peruuttaa
hänen edellään, rungot vilahtavat ohi lähitasoissa; huipussa `fermaatti_002` äärilaaja näköala kahdelle järvelle. K14 ja K15 ovat
K01:n ja K02:n talviversiot samasta rajauksesta ja samalla kamerareitillä (K15: kopioi k02.js:n sommitelma ja kamera, talvipaletti,
lumipyry, vene kumollaan lumen alla, pyörä hangessa, eleet kovempina).

**B (K04, K05, K06, K16):** K06 on tärkein luonnekohtaus: `TOIMINNOT.kirves` (vaihe `S.ennakoi`:lla niin että isku osuu cueen;
`katkennut` toisen iskun jälkeen) ja `TOIMINNOT.soutu`; jokainen rikkoutuminen on eri esine ja näkyy selvästi (halko ja pölkky,
varsi, hanka, airo, toinen airo, tuhto, laita, tolppa); kolme astetta: pieni, suuri, hiljainen; lopuksi lähikuva avoimista käsistä.
K04: junan ikkuna puolikuvana, maisema juoksee kerroksina, `TOIMINNOT.kortti` istuen, kortin kuvana (`korttiKuva`) puutalokatu ja
kaksi kynttilää; lopussa yksin asemalaiturilla. K05: `ASENNOT.laulaa` laiturin päässä, löylypilvi saunan ovesta subito f -cueissa,
pisararenkaat pizzicatoissa. K16 = K05 talvella samasta rajauksesta (hengityksen höyry `k.suuKuva`:sta, avanto, lopussa savu ja valo).

**C (K07, K08, K09, K17):** K07: `ASENNOT.leveasti` + `alhaalta` huipussa; porotokka (piirrä poro litteänä julistemuotona) virtaa
rinnettä jousten tasosta, kolme poroa nostaa päänsä cueissa `aksentti_A_015–017`. K08 alkaa wow-hetkellä `pudotus_002`: aurinko
putoaa tunturin taakse ja kaamoksen sininen laskee taivaalta alas rintamana n. 2 s; jokainen subito_f on puuska eri vastaanottajaan;
lähikuva olan yli -katseesta. K09: pimeä kuusikko, otsalampun valokeila paljastaa rungot, pöllö lentoon `aksentti_A_026`, runko
murtuu käsissä `aksentti_A_027`. K17 = K07 talvella (lumimyrsky; nousu `polvillaan` → kyyry → `leveasti` teemoissa `aihe_F_1…3`;
jokainen isku repii yhden lumilipan eri kohdasta).

**D (K10, K11, K12, K13):** K10: pitkospuut 3D-maassa (`K.p3`, kuten k02:n laituri), `TOIMINNOT.tasapaino`; jokainen subito_f pettää
yhden lankun eri tavalla, musta vesi nousee; ei komediaa. K11: pysäkkikatos, katulamppu (kortin ainoa lämmin väri),
`TOIMINNOT.kortti` istuen (kortin kuvana puutalokatu ja kaksi kynttilää); linja-auto ajaa ohi `aksentti_A_033`:ssa, valot pyyhkivät
hänen ylitseen. K12: laulujoutsenet (piirrä itse: valkoinen runko, pitkä kaula, siivet lyönnin vaiheesta); parvet nousevat
pyyhkäisyissä, viisi viimeistä cueissa `aksentti_A_034–038`; hän juoksee ja pysähtyy `ASENNOT.leveasti`. K13 on elokuvan kaunein kuva
(wow `aksentti_A_039`): aurinko murtautuu, ensilumi sataa auringossa, kaikki kirkastuu kerralla valkokullaksi; `TOIMINNOT.kammen`,
hiutale kämmenellä lähikuvassa; levollinen ilme; joutsenen varjo kasvojen yli `aksentti_A_040`. Marraskuun harmaakin on julistetta: ei mutaa.

**E (K18, K19, K20, K21):** sama puutalokatu kaikissa: tee `visual/kohtaukset/katu.js` (talot, ikkunat kynttilöineen ikkunakohtaisella
tilalla, lipputanko ja siniristilippu, lumi, portaat, postiluukku). K18 alkaa korttina ("6.12. · kello 18"): kynttiläparit syttyvät
ikkuna ikkunalta, ovi sulkeutuu, hän pysähtyy kortin talon eteen (ainoa pimeä ikkuna), höyry pysähtyy hiljaisuuksissa, hän vajoaa
portaille. K19 ja K20 ilman kehystä. K19: SÄÄSTETTY PUNAINEN #BA2B28 revontulina rintamana horisontista koko taivaan yli täsmälleen
`subito_f_024`:ssä; punainen on valoa (lumi, katot, lopuksi kasvot lähikuvassa); isot litteät verhomuodot ja laskokset, ei sumeaa
liukuväriä; jokaisella iskulla `aksentti_A_054–070` eri vastaanottaja; hän nousee `ASENNOT.leveasti` kasvot ylös. Ennen sitä ei
yhtään punaista pikseliä (kynttilät keltaoranssia). K20: punainen kääntyy kellanvihreäksi #A6E878 ja valuu alas, hän avaa kätensä,
verho sammuu `pudotus_005`. K21: jokaisella soinnulla `subito_f_025–031` yhden ikkunan kynttilät sammuvat; 1b-katse ylös, 1c alas;
kortti postiluukkuun (`TOIMINNOT.kortti`); hän kävelee pois; lapsen siluetti naapurin ikkunassa nostaa kätensä; kamera vetäytyy,
reunus palaa ("Itsenäisyyspäivä"), hän kävelee reunuksen yli ulos, jäljet jatkuvat reunuksen yli; lapsen ikkuna jää palamaan.
Kasvokuva jokaisessa neljässä. Työjärjestys: katu.js ja K18, sitten K19, K21, K20.
