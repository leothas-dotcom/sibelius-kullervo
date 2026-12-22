# Työkalut ja datasopimus (Kullervo, paketti `kullervo1`)

Menetelmä siirretty Kokkonen-Viimeiset-kiusaukset-projektista (uusin putki). Teos: Sibelius, Kullervo op. 7, I osa (orkesteri, ei laulua).
**Kaikki ajat ja arvot luetaan renderöinnin aikana datasta; kohtauskoodissa ei ole sekunteja.** Ajan ainoa totuus on
`build/kullervo1/soundtrack.wav` (0 s = tiedoston alku; videon ääni on se). Vaihtuva äänite: aja putkikomento uudelleen.

## 1. Ympäristö (tehty 6.12.2026, kaikki OK)
```
powershell -ExecutionPolicy Bypass -File setup.ps1    # uv sync --locked + npm ci + models/ + yhteenveto; -CheckOnly = vain tarkistus
.venv\Scripts\python.exe -I analysis\fetch_models.py --check      # mallipainot (9 kpl, SHA-256 models.json)
node render\check-webgl.mjs                                      # ANGLE D3D11, RTX 4070 SUPER
```
Mitattu: torch 2.11.0+cu130, CUDA True (RTX 4070 SUPER 12 Gt), librosa 1.0.0, demucs, beat_this, torchcrepe, panns_inference ok.
Riippuvuudet vain pyproject.toml + uv.lock + package-lock.json kautta (ei pip install). GPU yhteinen: yksi raskas ajo kerrallaan.
Projektin nimi `sibelius-kullervo` (pyproject, package.json, uv.lock). `faster-whisper` jäi lukitukseen mutta sitä ei käytetä.

## 2. Skriptit
| skripti | tehtävä |
|---|---|
| `analysis/putki.py` | koko analyysi yhdellä komennolla (ks. §3) |
| `analysis/cuet.py` | cue-vaihe (putki kutsuu): iskut, tempo, dynamiikka, tekstuuri, kanavat 28-39 + listat |
| `analysis/soittimet_rytmi.py` | soitinryhmät (PANNs), rytmikuviot, aksenttien soitinlaji (§3b) |
| `analysis/jaksot.py` | rakenneankkurit `ankkurit_kullervo1.json` (jaksorajat kovakoodattu tälle levytykselle) |
| `analysis/teemat.py` | melodia, teemaesiintymät, sävellajit -> `teemat_kullervo1.json`, `melodia.*` |
| `analysis/cuet2.py` | täysi cue-luettelo `cuet_kullervo1.json` (kohtauskoodin cue-id:t); oma STFT äänestä |
| `analysis/fetch_models.py` | mallipainot `models/` manifestin `analysis/models.json` mukaan (`--check` = tarkistus) |
| `analysis/opas.py` | kuunteluoppaan työkalu: `kuvat` (12 s:n äänikuvat ja mitatut tapahtumat, `runs/opas/kuvat/`), `lue` (opas ajoilla), `hakemisto`, `tarkista` (ajat, tahdit, järjestys, kielletyt sanat) |
| `analysis/graafi.py` | tietograafi: `ydin`, `hae`, `solmu`, `aika m:ss` (oppaan kohta ja cuet), `portti`, `tarkista` |
| `analysis/kuuntele.py` | klikkiraidat + kartat `runs/cuet/` (kuuntelu- ja silmätarkistus) |
| `analysis/kellot.py` | videon ääni vs soundtrack.wav (ristikorrelaatio, raja 20 ms) |
| `analysis/yhdista.py` | useamman paketin yhdistäminen yhdeksi (tarvittaessa) |
| `render/render.mjs` | renderi: Puppeteer `seek(t)` -> JPEG -> ffmpeg (§5) |
| `render/lukittu.mjs` | ajaa render.mjs:n lukon (`build/render.lock`) takana; käytä aina tätä |
| `render/serve.mjs` | staattinen palvelin + esikatselu |
| `render/check-webgl.mjs` | selain + WebGL-tarkistus |
| `render/camcheck.mjs`, `tila.mjs`, `puhdas.mjs`, `mittaa.py`, `sarja.py`, `arkki.py`, `vertaa.py` | mittarit: kamera, liike/tila, nykiminen, kontaktiarkit, vedosvertailu |
| `render/kit_demo.mjs` | Kokkosen kit4-demo (ei Kullervolle) |

**Kokkos-spesifiset, eivät toimi sellaisenaan Kullervolla** (vaativat `ankkurit_mono*.json`, `audio/libretto/`, mono1/mono2-paketit):
`analysis/johdetut.py`, `taulut.py`, `orkestraatio.py` (oletusargumentit mono1/mono2), `lahde.py` (vanhojen työkalujen apu).
`render/` olettaa `visual/`-kansion kohtauksen (`visual/index.html`), jota tässä projektissa ei vielä ole.

## 3. Analyysi: äänitiedosto -> paketti
Lähde `audio/vertailu/<tiedosto>.wav` (nyt `kullervo1_BysoQKtYz4I.wav`, YouTube-vertailu, ei julkaisuun).
**Yksi komento:**
```
.venv\Scripts\python.exe -I analysis\putki.py kullervo1 audio\vertailu\kullervo1_BysoQKtYz4I.wav [--shifts 1] [--start S --duration S]
```
Vaiheet: ffmpeg -> `soundtrack.wav` (kuuntelukopio: 48 kHz stereo 24 bit, ajan totuus) -> mono 44,1 kHz -> Demucs htdemucs_ft (GPU)
-> beat_this (iskut, tahdin alut) -> torchcrepe (laulu 55-700 Hz, basso 40-300 Hz) -> STFT/onset/chroma 30 fps -> cuet.py -> JSON.
Mitattu: 40 s pätkä (`--start 60 --duration 40`) 28 s kokonaan (Demucs ~8 s); koko 13-15 min arviolta 6-10 min.
Älä käytä `--whisper` (laulun sanat; Kullervon I osassa ei laulua). Laulustemmi ja `laulu_*`-kanavat ovat orkesterilla lähes tyhjiä:
älä tulkitse niitä.
**`putki.py kullervo1 --cuet` EI tuota `cuet_kullervo1.json`:ia**: se ajaa vain vanhan `cuet.py`:n, korvaa aksentit ja kanavat 28-39 ja kirjoittaa
`tapahtumat_kullervo1.json`:in ja `ohjaus.*`:n uusiksi (soitinlajit häviävät). Kohtauskoodin cue-id:t tulevat `analysis/cuet2.py`:stä (§3b).
Älä aja `--cuet`:iä putken jälkeen; jos ajat, aja heti `soittimet_rytmi.py` uudelleen.

Syntyvät tiedostot:
- `build/kullervo1/soundtrack.wav`, `ohjaus.f32`, `ohjaus.json`, `stems/{vocals,other,bass,drums}.wav` (other+bass+drums = orkesteri), `mono44.wav`
- `annotations/tapahtumat_kullervo1.json`: `aksentit` (kaikki iskut; `selva:true` = kuultava isku, `voima01`, `kaista`, `p_isku`),
  `aksentit_v1`, `iskut`, `tahdin_alut` (beat_this; ei kello, tempo elää), `kiihdytykset`, `hidastukset`, `fermaatit`, `paisutukset`,
  `hiipumiset`, `aallot`, `pudotukset`, `pyyhkaisyt`, `pitkat` (>2 s pidetyt sävelet), `sisaantulot`, `triolit`, `hiljaisuudet`, `huiput`,
  `laulu_fraasit`, `laulu_nuotit`, `_cuet`. Ajat sekunteina soundtrack.wav:n alusta.
Tarkistus: `analysis\kuuntele.py kullervo1` (klikkiraita `runs/cuet/kullervo1_klikit.wav` + kartat; kuuntele ja katso ennen kuin ankkuroit kuvaa).

## 3b. Lopullisen levytyksen ketju (todistettu 7.12.2026: vaiheet 3-5 tuottivat nykyisen datan identtisenä)
Kaikki `.venv\Scripts\python.exe -I analysis\<skripti>` projektin juuresta, tässä järjestyksessä. Polut johdetaan skriptin sijainnista.
| # | komento | lukee | tuottaa | kesto |
|---|---|---|---|---|
| 1 | `putki.py kullervo1 audio\vertailu\<wav>` | äänitiedosto | `build/kullervo1/*` (soundtrack, stemmit, ohjaus), `tapahtumat_kullervo1.json` | 6-10 min (arvio; Demucs GPU) |
| 2 | `soittimet_rytmi.py kullervo1` | soundtrack.wav, tapahtumat | `soitinryhmat_kullervo1.json`, `soitin.*`, soitinlaji tapahtumiin | ~1 min (`--uusi` = välitulokset uudelleen) |
| 3 | `jaksot.py piirteet`, sitten `jaksot.py valmis` | soundtrack.wav, ohjaus.* | `runs/analyysi/cache.npz`, `ankkurit_kullervo1.json` | 4 s + 2 s |
| 4 | `teemat.py cqt`, `crepe` (GPU), `melodia`, sitten `teemat.py valmis wav` | soundtrack.wav, ankkurit, ohjaus.* | välimuistit `runs/analyysi/{cqt,mel,teemat_crepe_cache}.npz`; `teemat_kullervo1.json` (+ `lisaykset()`: paateema_0, kooda_aihe), `melodia.f32/json`, `teemakartta.png`, `teemat_kuuntelu.wav` | cqt/crepe/melodia ei mitattu (ajettu aiemmin, välimuistit tallessa); `valmis wav` 18 s |
| 5 | `cuet2.py` | soundtrack.wav, ohjaus.*, tapahtumat, ankkurit, teemat | `cuet_kullervo1.json`, `runs/analyysi/{raportti_cuet.md,cuekartta_*.png,klikit_*.wav}`; välimuistit `cuet2_cache.npz`, `cuet2_kroma_cache.npz` | 5-10 s |
Todistus (sama äänite): `ankkurit` ja `teemat` JSON-identtiset (teemat myös tavuittain), `melodia.f32` tavuidentti, `cuet` 985 vanhaa cueta identtistä (myös ilman `cuet2_cache.npz`:ää).
**Uusi levytys: vaiheet 1-2 sellaisenaan; 3-5 vaativat käsityötä.** `jaksot.py` JAKSOT-taulukko (jaksorajat sekunteina), `teemat.py` kyselyikkunat (teemojen siemenaikaikkunat,
sointuikkunat) ja `lisaykset()` ovat kovakoodattu Spano/Atlanta-levytykselle: tarkista ne uuden äänen ajoilla ennen ajoa ja kuuntele klikkiraidoilla (`kuuntele.py`).
Cue-id:t numeroidaan ajan mukaan lajeittain, joten uudella levytyksellä ne eivät vastaa vanhoja.
Uudet lajit `fraasi_alku`, `harmonia_vaihto`, `taso_askel`, `melodia_huippu` (683 kpl) ovat luettelon LOPUSSA omalla numeroinnillaan (vanhat id:t ja ajat ennallaan); fraasi_alku ja melodia_huippu
lukevat `teemat_kullervo1.json`:in fraasit, joten vaihe 4 ennen vaihetta 5.

**Kuunteluopas uudelle levytykselle.** Oppaan teksti ei muutu. Tarvitaan vain uusi `annotations/ajat_<levytys>.json`: samat ankkurit ja tahdit, uudet sekunnit. Ajat siirretään
kohdistamalla uusi äänite vanhaan (sama musiikki, eri tempo) ja tarkistetaan äänikuvista (`opas.py kuvat`) ja `opas.py tarkista <levytys>`. Siirtotyökalua ei ole vielä tehty (Niko
22.12.2026: siirtoa ei testata nyt).
**Mistä soittimen voi tunnistaa, kun partituuria ei ole** (opittu 22.12.2026): patarummulla on osasävelet, jotka eivät ole sävelsarjassa (H: 125, 188, 213 Hz; E: 153, 168, 253 Hz);
bassojen näppäily tulee stereokuvassa oikealta (V–O noin −6 dB), patarumpu keskeltä (0 dB). Pitkille sävelille stereopaikka ei ole luotettava.

## 4. ohjaus.f32 + ohjaus.json (kanavasopimus)
`ohjaus.json`: `fps` (30), `frames`, `kesto_s`, `kanavia` (40), `kanavat[]` = {nimi, min, max, kuvaus} järjestyksessä.
`ohjaus.f32`: float32 little-endian, rivi-ensin: `arvo(ruutu i, kanava c) = f32[i*kanavia + c]`; ruutu i = aika `i/30` s
(analyysi-ikkuna keskitetty siihen). Interpoloi lineaarisesti ruutujen välillä; hae kanava aina nimellä (`S.kanava(nimi, t)`).
Normalisointi p1..p99,5 -> 0..1 on tämän äänen oma: taso vertailukelpoinen vain saman paketin sisällä.

| kanavat | väli | merkitys |
|---|---|---|
| taso, orkesteri_taso, laulu_taso | 0..1 | RMS dB normalisoituna (laulu_taso ~ 0 tässä teoksessa) |
| matala, keski_matala, keski, korkea, kirkas | 0..1 | kaistaenergia 20-150, 150-500, 500-2k, 2k-6k, 6k-20k Hz |
| isku, laulu_isku | 0..1 | onset-voima (ruudun ikkunan huippu) |
| kirkkaus, karheus | 0..1 | spektrin painopiste (log2 Hz); orkesterin spektrin litteys |
| laulu_f0, laulu_soi, basso_f0 | MIDI 20..90 / 0..1 | melodia/basso sävelkorkeus (epävarma; laulu_f0 vain kun laulu_soi > 0,5) |
| chroma_0..11 | 0..1 | sävelluokat C..H orkesterista, suhteessa ruudun vahvimpaan |
| tempo, tempo_muutos, pulssi | bpm, %/s, 0..1 | tempokäyrä beat_this-iskuista; pulssi < 0,4 = tempo epävarma |
| paisu, paisu_pitka | -1..1 | äänekkyyden derivaatta (0,4 s / 3 s tasoitus); + paisuu, - hiipuu |
| orkesteri_aanekkyys, laulu_aanekkyys | 0..1 | K-painotettu äänekkyys (miksin LUFS-asteikolla) |
| tiheys | 1/s | iskutiheys |
| tremolo | 0..1 | **EI LUOTETTAVA**, älä käytä ajoitukseen |
| paksuus, artikulaatio, leveys | 0..1 | orkestraation paksuus; 0 legato..1 staccato; rekisterin ala |
| tempo_luotettava | 0/1 | kanava 39: tempokäyrä vahvistettu matalilla iskuilla |
Kanavien täysi järjestys: `ohjaus.json`. Tapahtumalistat ja kanavat ovat eri asia: aika-ankkurit listoista, jatkuva liike kanavista.

## 5. Renderi (`render/render.mjs`, aina `lukittu.mjs`:n kautta)
Oletus 1920x1080, 30 fps (`FPS` vakio render.mjs:ssä; `--koko 1080x1920` pystyyn). Kohtaussivu (`--page`, oletus `visual/index.html`)
saa URL:ssa `?data=build/kullervo1&mode=render`, lataa `ohjaus.json`, `ohjaus.f32` ja `annotations/tapahtumat_<paketin nimi>.json`
(paketin nimi = datakansion nimi) ja tarjoaa renderille: `window.sceneReady` (true; virhe `window.sceneError`), `window.duration` (s),
`window.seek(t)` (piirtää ruudun; **puhdas aikafunktio**: ei tilaa ruutujen välillä, ei ajastimia, ei siementöntä satunnaisuutta;
palauttaa false, jos GL-konteksti katosi), `window.contextOk()`. Kanvas `#c`. Rungossa `window.S`: `S.kanava(nimi,t)`, `S.ev`
(tapahtumat), `S.viimeisin(lista,t,kentta)`, `S.meta`. (Kokkosen `visual/`-runko ei ole mukana; se kirjoitetaan tälle teokselle.)
Ruudutus: `seek(i/30)` -> `page.screenshot` JPEG (`--quality 92`) -> ffmpeg stdin (`-f image2pipe -c:v mjpeg -framerate 30 -i -`
-> libx264 crf 18 yuv420p) osittain; osat (`--chunk 40` s) renderöidään tuoreella selaimella (`--workers N`), valmiit osat
(`.valmis`) säilyvät ja keskeytynyt ajo jatkuu. Lopuksi osat liitetään `-c:v copy`, ääni lisätään (`<data>/soundtrack.wav`
tai `--audio`) AAC 320k, eksplisiittinen `-t`, sekä kontaktiarkki `<out>_kontakti.jpg`.
```
node render\serve.mjs build/kullervo1                          # esikatselu http://127.0.0.1:5173/visual/?data=build/kullervo1&mode=preview
node render\lukittu.mjs --data build/kullervo1 --start 60 --end 70 --out runs/kullervo1/ennakko.mp4     # 10 s ennakko
node render\lukittu.mjs --data build/kullervo1 --out runs/kullervo1/kullervo1.mp4 --workers 2 --fade-out 3
node render\lukittu.mjs --data build/kullervo1 --stills 10,60,200 --dir runs/kullervo1/stills            # stillit
.venv\Scripts\python.exe -I render\arkki.py runs\kullervo1 3 480                                         # kontaktiarkki
```
Valinnat: `--page`, `--koko WxH`, `--audio <wav>`, `--debug 1`, `--quality`, `--fade-out S` (kuva ja ääni mustaan),
`--gamma 0.85` (valinnainen toimitusmaster).

## 6. Mittausketju
1. `.venv\Scripts\python.exe -I analysis\kellot.py build\kullervo1 runs\kullervo1\<video>.mp4`: ääni vs soundtrack.wav, raja 20 ms.
2. `node render\camcheck.mjs --page visual/index.html --data build/kullervo1 --max 20`: kameran kulmanopeus (vaatii `camProbe`:n).
3. `node render\tila.mjs --data build/kullervo1 --liike 1 --out runs/x/liike.json` + `render\mittaa.py nyki|jalat` (jos kohtaus tukee).
4. `render\vertaa.py vanha.mp4 uusi.mp4`: selittämättömät muutokset; pätkä ensin, vasta sitten koko teos; tuore kriitikko-agentti renderin jälkeen.

## 7. Opit (lyhyesti)
Valmis = mitattu. Ääni totuutta vasten ennen vedosta. Tahtiruudukko ei ole kello. Kapea kaista suoraan äänestä, kun Demucs/PANNs
eivät erottele orkesteria. Liike syntyy voimasta (ääni = voima, ei paikka); ei äkillistä muutosta ilman aksenttia; kamera <= 20 °/s.
`seek(t)` puhdas; yksi renderi kerrallaan; äänet, partituurit ja build gitignoreen (`.gitignore` kopioitu).

**Ennen täyttä renderiä:** joka kohtauksesta stillit 1280x720 (`--stills "t1,t2,…" --dir runs/kortti/<nimi> --koko 1280x720 --page "visual/index.html?kohtaus=sisakkain&ali=2"`, 12 kuvaa n. 5 s) ja katso ne isoina. Koeajo 480x270 ei paljasta kuvien suoria leikkausreunoja (22.12.2026).

## Nykäysmittari (15.12.2026)
`node render/lukittu.mjs --data build/kullervo1 --nykays runs/nykays/<nimi> --koko 480x270 [--start s --end s]` (koko video 1–8 min; yksi renderi kerrallaan). Sisäkkäin-elokuvassa lisää `--page "visual/index.html?aikajana=sisakkain"`; aikajanalla on vain yksi kohtaus, joten suunnitellut leikkaukset näkyvät listassa nykäyksinä: tarkista jokainen kuvasta. Kuvapisteet `otteet` ja `suuKuva` ohitetaan (eivät ole pään mittoja).
Ajaa `seek(t)`:n joka ruudulle ilman liike-epäterävyyttä (`ali=1`, `suljin=0`), kerää rigin nivelpisteet (`keho.js`: `piirraKeho` kutsuu `globalThis.__nykays`, ei vaikuta kuvaan) ja laskee joka nivelelle kiihtyvyyden (pään mittaa / ruutu²). Ruudun suurin hahmo = Kullervo.
Tulos `<nimi>.md`: nykäysten määrä (kiihtyvyys yli 0,12; peräkkäiset alle 0,3 s:n välein yhdeksi), pahin kohta ja nivel kohtauksittain, p95, sekä jaksot, joissa mikään nivel ei liiku yli 2 s:iin (nopeus alle 0,004). `<nimi>.json`: ruutukohtainen data.
Nivelten nimet: `KE`/`KT` polvet, `AE`/`AT` nilkat, `fE.A`/`fT.A` jalkaterän kohde, `kE.E`/`kT.E` kyynärpäät, `kE.W`/`kT.W` ranteet, `juuri` hahmon paikka (E = lähi, T = kauko).
Rajoitukset: ei näe esineitä, kameraa eikä maisemaa; `juuri`-hypyt kohtauksen sisäisissä leikkauksissa ovat leikkauksia, eivät nykäyksiä; hidas mutta näkyvä liike ei ole "paikallaan" (kriitikko arvioi sen).
