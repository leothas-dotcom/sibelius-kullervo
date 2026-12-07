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
| `analysis/fetch_models.py` | mallipainot `models/` manifestin `analysis/models.json` mukaan (`--check` = tarkistus) |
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
älä tulkitse niitä. Pelkkä cue-vaihe valmiista buildista: `... putki.py kullervo1 --cuet` (~1 min, ei Demucsia).

Syntyvät tiedostot:
- `build/kullervo1/soundtrack.wav`, `ohjaus.f32`, `ohjaus.json`, `stems/{vocals,other,bass,drums}.wav` (other+bass+drums = orkesteri), `mono44.wav`
- `annotations/tapahtumat_kullervo1.json`: `aksentit` (kaikki iskut; `selva:true` = kuultava isku, `voima01`, `kaista`, `p_isku`),
  `aksentit_v1`, `iskut`, `tahdin_alut` (beat_this; ei kello, tempo elää), `kiihdytykset`, `hidastukset`, `fermaatit`, `paisutukset`,
  `hiipumiset`, `aallot`, `pudotukset`, `pyyhkaisyt`, `pitkat` (>2 s pidetyt sävelet), `sisaantulot`, `triolit`, `hiljaisuudet`, `huiput`,
  `laulu_fraasit`, `laulu_nuotit`, `_cuet`. Ajat sekunteina soundtrack.wav:n alusta.
Tarkistus: `analysis\kuuntele.py kullervo1` (klikkiraita `runs/cuet/kullervo1_klikit.wav` + kartat; kuuntele ja katso ennen kuin ankkuroit kuvaa).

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
