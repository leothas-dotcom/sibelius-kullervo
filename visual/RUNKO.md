# visual/ – tyylineutraali renderöintirunko

Tiedostot: `index.html` (kanvas `#c` + DOM-tekstikerros), `runko.js` (GL, aikajana, alinäytteistys, jälkikäsittely, esikatselu, `seek`),
`data.js` (S-API), `glsl.js` (GLSL-kirjasto), `aikajana.js`, `tekstit.json`, `kohtaukset/<id>.js`. Ei kirjastoja, ei build-vaihetta.
Sopimus renderille: `window.sceneReady/sceneError/duration/seek(t)/contextOk()/S` (docs/tyokalut.md §5). `seek(t)` on puhdas aikafunktio.

## Putki (kaikki lineaarisessa HDR:ssä, RGBA16F)
`seek(t)`: N alinäytettä suljinajan sisältä (oletus 180° = 1/60 s keskitettynä t:hen, ajanjitter siemenenä ruutu) + alipikselin
Halton-jitter -> jokainen alinäyte piirtää kaikki kohtauksen kerrokset -> keskiarvo kertymäpuskuriin -> [syväterävyys] -> [hehku] ->
sävykäyrä -> vinjetti -> sRGB -> sinikohinarae + dither. `?ali=N` (render oletus 8, esikatselu 1). Lämmittely ennen `sceneReady`
(ajurin shader-uudelleenkäännös muutti ensimmäisten ruutujen viimeistä bittiä); sen jälkeen sama still on tavutarkasti sama.

## Kohtaus = `visual/kohtaukset/<id>.js`
```js
export const id = 'minimi';
export const frag = `                       // peruskerros (läpinäkymätön)
vec3 kohtaus(vec2 p, vec2 uv) {             // p: y -1..1, x -aspect..aspect; LINEAARINEN sRGB, saa ylittää 1
  vec3 c = oklch(0.2 + 0.5*uTaso, 0.08, 4.0 + uJaksoEdistyminen);
  return mix(c, vec3(1.0), peitto(sdCircle(p, 0.2), aa()));
}`;
export function uniformit(t, S, param) { return { uTaso: S.pehmea('orkesteri_aanekkyys', 0.05, 1.5)(t) }; }
// valinnaiset: teksti(t,S,param); kamera(t,S,param) -> [x, y, zoom]; laatu(t,S,param) -> {osa: arvo}; alusta(S) (kerros-rekisteröinnit)
```
Runko lisää `#version 300 es`, `uAika` (alinäytteen tarkka aika, s), `uRes`, `uJaksoEdistyminen`, `uPx`, `uKamera`, `glsl.js`:n ja `main()`:n.
Uniform: luku -> float; `[a,b,c,d]` -> vec; `Float32Array` -> `float[N]`. Ajat ja arvot S:stä, `t` = koko teoksen aika.
**Resoluutioriippumattomuus (toimii 3840x2160:lla):** `uPx` = näytön pikselin koko 1080p-yksiköissä (1 @1080p, 0.5 @2160p);
`px1080(n)` = n pikseliä 1080p:ssä p-yksiköinä ("3 px" = `px1080(3.0)`); `aa()` = yksi näytön pikseli p-yksiköinä (`peitto(d, aa())`).

### Monikerroskohtaus
Peruskerroksen (`frag`) jälkeen `kerrokset` piirretään järjestyksessä, kukin omalla shaderillaan; yhteinen kamera ja uniformit.
```js
export const kerrokset = [{ nimi: 'keski', frag: `
vec4 kerros(vec2 p, vec2 uv) {                        // palauta ESIKERROTTU rgb + peitto
  vec2 q = parallaksi(p, 2.0);                        // syvyys 1 = viitetaso, <1 lähellä (liikkuu enemmän), >1 kaukana
  float m = peitto(sdCircle(q - vec2(0.5, 0.0), 0.2), aa());
  gCoC = 0.0;                                         // valinnainen: syväterävyys (+ tausta, - etuala, 1080p-px)
  return vec4(vec3(0.9, 0.5, 0.2) * m, m);
}` /*, uniformit: (t,S,param)=>({...}) valinnainen */ }];
export function kamera(t, S) { return [0.2*Math.sin(t), 0.0, 1.0]; }   // x,y siirto (p-yks.), zoom
```
Runko yhdistää kerrokset "over"-operaatiolla itse.

### Kanvaskerros (Canvas2D -> tekstuuri)
```js
export function alusta(S) {
  S.kerros('hahmo', (ctx, t, w, h, sc) => {      // ctx valmiiksi skaalattu: koordinaatit 1080p-yksiköinä (h=1080, w=1080*aspect)
    ctx.fillStyle = 'rgba(255,255,255,1)'; ctx.beginPath(); ctx.arc(960 + 100*Math.sin(t), 540, 80, 0, 6.2832); ctx.fill();
  }, { tila: 'ali', skaala: 1 });                // 'ali' = joka alinäytteellä (liike-epäterävyys), 'ruutu' = kerran ruudussa (nopeampi)
}
// shaderissa kerrosfragmentissa:  uniform sampler2D uHahmo;  ...  return kerrosTeksel(uHahmo, pUv(parallaksi(p, 1.6)));
```
Piirtofunktion on oltava puhdas t:n funktio. Tekstuuri RGBA8 esikerrottu sRGB-koodattu (`SRGB8_ALPHA8` olisi 14 ms/lataus 1080p:llä, tämä 0.4 ms);
`kerrosTeksel` purkaa esikertomisen, dekoodaa lineaariseksi ja esikertoo: väri ja alfa oikein, reunat eivät tummu suodatuksessa.
`skaala` < 1 = pienempi kanvas (sumeampi, nopeampi). Nimi `'hahmo'` -> uniform `uHahmo`.

## LAATU (`runko.js`, yksi olio; kohtaus ylikirjoittaa `laatu(t,S,param)` -> osittainen olio, yksi taso syvälle)
| avain | oletus | merkitys |
|---|---|---|
| `alinaytteet` | 8 | ajalliset alinäytteet (`?ali=N` ohittaa) |
| `suljin` | 0.5 | suljinaika ruutuvälin osana (0.5 = 180°) |
| `jitter`, `ajanJitter` | 1, 1 | alipikselin jitter (px), alinäytteen aikajitter (0 = keskellä; 1 poistaa askelkuviot nopeassa liikkeessä) |
| `hehku` | `{voimakkuus 0.03, kynnys 1.0, polvi 0.5}` | vain HDR-arvot > kynnys (mattatyylissä käytännössä pois); 0 = ohitetaan kokonaan |
| `dof` | `{paalla false, maksimiSade 10, naytteet 64}` | kerätty bokeh `gCoC`-arvoista; säde 1080p-px; ~+1-2 ms @4K |
| `savy` | `{tila 'neutraali', voimakkuus 1, valotus 1, kontrasti 0}` | tila: `neutraali` (Khronos PBR Neutral: identtinen alle ~0.76, pehmeä polvi), `agx`, `aces` |
| `rae`, `raeKoko`, `dither` | 0.010, 1, 1 | sinikohinatyyppinen rae (ylipäästö, siemen = ruutu), rakeen koko 1080p-px:inä, kolmiodither ±1/255 |
| `vinjetti`, `vinjettiAlku/Loppu` | 0.22, 0.45, 1.15 | vinjetti lineaarisessa värissä ennen sRGB:tä (rae ei tummu) |
URL-ohitukset testiin: `?ali= &suljin= &dof=1 &savy=agx &hehku= &kohtaus=<id>` (yhden kohtauksen koko kesto ilman aikajanaa).
**Sävykäyrä:** `neutraali` on oletus, koska säilyttää vaaleat pastellit ja punaisen sellaisenaan. `agx` (mitattu: 1.0 -> 0.59 lin) ja `aces`
tummentavat/kyllästävät tässä tyylissä; käytä vain `voimakkuus` < 1 tai `valotus` ~1.5 kanssa, jos HDR-kirkkaita alueita halutaan filmisiksi.

## GLSL-kirjasto (`glsl.js`)
hash: `hashU hash11 hash21 hash22 hash31 hash33` · kohina: `valueNoise simplex fbm fbmSimplex` · sdf: `sdCircle sdBox sdRoundBox sdSegment
sdRing sdTriangle`, `peitto(d,aa)`, `smin smax smoother rot2` · väri: `srgbToLinear linearToSrgb linearToOklab oklabToLinear oklch mixOklab
mixOklabPehmea pehmeaSekoitus hex(0xRRGGBB)` · runko: `px1080 aa pUv parallaksi yli(ylempi,alempi) kerrosTeksel`, `gCoC`.

## S-API (`window.S`, data.js)
- `S.kanava(nimi,t)`, `S.kanavat`, `S.meta`, `S.kesto`; `S.ev` tapahtumalistat; `S.ankkurit`, `S.aikaAnkkurista(x)`, `S.jakso(t)`.
- `S.viimeisin(lista,t,kentta?)` / `S.seuraava(...)`; lista = nimi, taulukko tai `'cue:<laji>'`. Kaikki ajat liukulukusekunteja (ei ruutupyöristystä);
  runko antaa `uniformit(ts,...)`:lle alinäytteen tarkan ajan, joten `isku/viimeisin/seuraava/ennakoi` osuvat alinäytteen tarkkaan hetkeen.
- `S.pehmea(nimi,nousu,lasku)`, `S.voima(nimi|fn,{massa,kitka,kerroin,nolla,jousi})` -> `{vauhti,paikka}`, `S.isku(lista,t,{nousu,lasku,amp,suodata,kentta,ennakko})`.
- **`S.ennakoi(lista, t, {ennen=0.3, jalkeen=0.5, muoto='pehmea', amp=null, suodata, kentta})`** -> 0..1: alkaa `ennen` s ennen tapahtumaa,
  huippu täsmälleen 1 tapahtuman hetkellä (C1), laskee `jalkeen` s:ssa. muoto: `pehmea` (smoothstep), `kosini`, `gauss` (häntä). Useat tapahtumat max:lla.
  Esim. piste matkalla viivalle: `x = viiva - matka*(1 - S.ennakoi('cue:aksentti_A', t, {ennen:.4, jalkeen:.4}))`.
- **Cuet ja teemat** (`annotations/cuet_<paketti>.json`, `teemat_<paketti>.json`; puuttuva tiedosto = tyhjä): `S.cuet(laji?)` aikajärjestetty lista
  `{...cue, t, aika, voima}` (t = `t` tai `alku`; voima = `voima01`), `S.cue(id)`, `S.seuraavaCue(laji,t)` / `S.viimeisinCue(laji,t)` -> cue tai null,
  `S.teemat`, `S.teemaEsiintymat(id)`.
- `S.kerros(nimi, piirra, {tila, skaala})` (ks. kanvaskerros). `S.rnd(siemen)`, `S.hash1/2/32`. Ei Math.random/Date.

## Aikajana ja tekstit
`aikajana.js`: `{kohtaus, alku, loppu, ristihaivytys_s, param?}`; ristihäivytys sekoittaa kaksi kohtausta alinäytekohtaisesti (enintään 2 yhtä aikaa).
`tekstit.json`: `[{alku, loppu, teksti, tyyppi: "kehys"|"opas"}]`, DOM kanvaksen päällä.

## Komennot
```
node render\serve.mjs build/kullervo1     # http://127.0.0.1:5173/visual/?data=build/kullervo1&mode=preview  (ali=1)
node render\lukittu.mjs --data build/kullervo1 --stills 10 --dir runs/x --page "visual/index.html?kohtaus=laatutesti&ali=8"
node render\lukittu.mjs --data build/kullervo1 --start 60 --end 65 --koko 3840x2160 --out runs/x/p.mp4
```
Stillien tiedostonimi on `t<sek,1 desimaali>.png`: lähekkäiset ruudut samaan hakemistoon eivät toimi, käytä eri `--dir`.

## Suositus alinäytteille ja renderiaika
Esikatselu `ali=1` (preview-oletus); koepätkä/kriitikko `ali=4`; lopullinen `ali=8` (liikkuvissa teräväreunaisissa muodoissa 8 + ajanjitter riittää). Mitattu `laatutesti`llä (5 kerrosta,
kanvas `ali`-tilassa, RTX 4070 SUPER), GPU ms/ruutu seek+sync: 1080p ali 1/4/8 = 0.8 / 1.9 / 3.5; 2160p = 2.0 / 5.6 / 9.5 (dof päällä +0.5-2.4).
Todellinen ruutuaika on kuvakaappauksen ja koodauksen hallitsema: 5 s (150 ruutua) 1080p ali=8 ~9 s seinäaikaa (~17 ruutua/s), 2 s 2160p ~10 s (~0.11 s/ruutu).
**Koko osa (774.19 s = 23 226 ruutua) arvio:** 1080p ~23 min, 2160p ~43 min kevyellä kohtauksella; raskaat kohtaukset (fbm, monta passia, suuri kanvas
joka alinäytteellä) lisäävät GPU-aikaa kertoimella alinäytteet: laske oma kohtauksen ms/ruutu ali=1:llä ja kerro (ali=8 ≈ 4,4 x ali=1). `tila:'ruutu'` kanvaskerrokselle halventaa.
