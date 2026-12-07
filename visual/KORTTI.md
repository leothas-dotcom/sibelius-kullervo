# KORTTI – postikorttikirjasto (`visual/kortti.js`)

Jokainen kohtaus on postikortti: Canvas2D-kuvitus yhdessä kanvaskerroksessa, paperin kuitu ja rae shaderissa.
Esimerkki: `kohtaukset/k02.js`. Kohtaustiedosto = paletti + `valmistele` + `kamera` + `piirra` + ankkuritaulukko.

```js
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { ASENNOT } from '../keho.js';
const kortti = teeKortti({
  id: 'k05', otsikko: 'Koli · lokakuu', paletti: { tausta: '#2B2430', ... },
  valo: { kohti: [-0.85, -0.45], vari: '#FFD9A0', varjo: '#3A2C48', heitto: [0.45, 0.22], reuna: 0.55, savy: 0.22 },
  horisontti: 560, vesiraja: 720,          // kuvan y: horisontti ja vesi/maa syvyydellä 1
  valmistele(S) { return {...} },          // kerran: cuet, teemat, S.voima/S.pehmea-funktiot
  kamera(t, S, V) { return { x, y, zoom, kehys } },
  piirra(K, t, S, V) { K.taso(4, (c) => K.manty(c, {...})); ... },
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
```

## Koordinaatit ja kamera
- Sommitelma levossa: 1920 x 1080 (1080p-yksiköt). Kaikki palikat piirretään näissä kuvan koordinaateissa.
- `kamera` palauttaa: `x, y` = viitetason (syvyys 1) piste ruudun keskelle, `zoom` = viitetason suurennos (kamera ajaa sisään:
  dolly, s = 1 - 1/zoom), `kehys` 0..1 (1 = kortti reunuksineen, 0 = kuva täyttää ruudun). Ei kovakoodattuja sekunteja:
  ajat cueista/teemoista; etenemiseen sopii integroitu kanava (`S.voima(...).paikka`) normitettuna kahden ankkurin väliin (k02).
- `K.taso(D, (c, K) => …)`: piirrä syvyydelle D (1 = viitetaso, >1 kauempana, <1 lähempänä). Kirjasto lajittelee tasot
  kaukaa lähelle ja hoitaa parallaksin; taso jonka D <= s (kamera ohittanut) jätetään pois. Lähitasot (0.3–0.5) liukuvat ohi.
- `K.maailma(D, (c, K) => …)`: 3D-maan/veden asiat (laituri, vesiviivat). `K.p3(X, Y, D)` -> `[x, y, skaala]` näkymässä
  (X sivulle viitetason px:inä, Y korkeus vedestä/maasta, D syvyys). D on vain lajitteluavain.
- `K.nakyma(x, y, D)` kuvan piste -> näkymä (esim. auringon kiiltopylvään x). `K.nakyy(D)`.

## Palikat (`K.nimi(c, {...})`; c = tason ctx)
| palikka | tärkeimmät parametrit |
|---|---|
| `taivas` | `kaistat: [{y, vari}]` 2–3 leveää kaistaa |
| `kiekko` | aurinko/kuu: `x, y, r, vari, kehat: [{r: kerroin, vari}]` |
| `pilvi` | `x, y, l, k, siemen, vari, varjo` |
| `vaara` | harju: `x0, x1, y (pohja), h, siemen, vari, valoVari, valo (reunan px), profiili(x)->0..1, alas` (täyttö pohjan alle; vesikorteissa `alas: 2`) |
| `manty`, `kuusi`, `koivu` | `x, y (tyvi), h, siemen, tuuli -1..1, vari, valoVari` (koivu: `runko, runkoV, laikku, lehti, lehtiValo`) |
| `metsanreuna` | massa: `x0, x1, y, h, siemen, vari, valoVari, tiheys` |
| `jarvi` | 2D-järvi: `y0, y1, kaistat, viivat, vaihe, amp, kiilto: {x, leveys, vari}` (k02 tekee veden 3D:nä `K.p3`:lla) |
| `lumi` | `t, n, siemen, tuuli, nopeus, koko, vari` (deterministinen) |
| `tahdet` | `n, siemen, y1, vari, tuike` |
| `ikkuna` | kaksi kynttilää: `x, y, w, h, liekki 0..1` |
| `mokki` | punamultamökki: `x, y, w, h, vari, variV, nurkka, katto, ikkuna, liekki` |
| `laituri` | `K.maailma`-tasossa: `keski: [[X, D], ...]` kaukaa lähelle, `leveys, korkeus, kansi, kansiV, kylki, tolppa, rako, lankut` |
| `vene` | `x, y (vesiraja), l, keinu (rad), vari, variV, sisa` |
| `kaislat` | `x0, x1, y, h, n, siemen, taipuma, vari, paksuus` |
| `hahmo` | `x, y (jalat), korkeus, asento, suunta, tuuli, tuuliHelma, tuuliTukka, varjoAlfa` |

Valo: palikat piirtävät pohjasävyn ja valon puolen reunan kahdella sävyllä (`valoVari`); `K.valo.kohti` = suunta valoa kohti
ruudulla. `hahmo` lisää kontaktivarjon, heittovarjon (`valo.heitto` = siirtymä korkeusyksikköä kohti, multiply), valon sävyn
(`savy`, liukuma valon väristä varjon väriin vain hahmon päällä) ja reunavalon valon puolelle (`reuna`). Keho.js:n moderni asu
piirtää repun itse (`reppu: true` piirtäisi varalla oman).

## Esinevarjo (`K.heittoVarjo(c, o, piirra)`, saannot 13b)
Maassa oleva esine heittää varjon samalla leikkauksella kuin hahmo (`valo.heitto` × `pituus`, multiply). `piirra(b)` piirtää esineen
SILUETIN (polut + fill) samoissa koordinaateissa kuin esine; värit eivät näy (varjo värjätään `valo.varjo`:lla). Kutsu ENNEN esinettä.
- `o`: `x, y` = maakosketus (leikkaus tehdään maan tasolla y; vain y vaikuttaa muotoon), `alfa` (0.55), `voima` (kerroin alfaan),
  `pituus` (kerroin, 1), `leike(c, K)` (polku, esim. vain maa, ei vettä), `kehys` `[x0,y0,x1,y1]` (siluetin laatikko, nopeuttaa).
- Ilmassa oleva esine (lentävä pala): `y` = maa, jolle se putoaa. Koko esinettä ei leikata maan alle: piirrä siluetista vain maan yläpuoli.
- Ei piirrä mitään, jos `heitto` = [0,0] tai alfa 0. Käyttö: `K.heittoVarjo(c, { x: BX, y: GY, kehys: [BX-40, GY-60, BX+40, GY] }, (b) => b.fillRect(BX-40, GY-60, 80, 60));`
- Eri syvyystasolla (D) olevan esineen varjo piirretään maan tasolle: muunna koordinaatit tasolta toiselle (`K.nakyma` + `K.tasolle`), ks. k06.js `karttaa`.

## Säännöt
- Ei Math.randomia eikä Datea: `hash(n)` ja siemenet. Kaikki liike parametreista, jotka lasketaan S-API:sta (`S.voima`,
  `S.pehmea`, `S.ennakoi`, `S.isku`, `S.cue(id)`, `S.teemaEsiintymat`). Aikavakiot nimettyinä vakioina tiedoston alussa.
- Paletti 4–6 sävyperhettä per kortti; isot väripinnat, ei liukuvärejä (paitsi hahmon kevyt valosävy).
- Kanvaskerros on nimeltään `kortti_<id>` (uniform `uKortti_<id>`), joten kaksi korttia voi ristihäivyttyä.
- Piirtoaika: `?mittaa=1` tulostaa ms/piirto konsoliin. k02: ~6 ms/piirto (1080p, tila 'ali' = kerran alinäytteellä).
- Stillit: `node render\lukittu.mjs --data build/kullervo1 --stills 7.5,12 --dir runs/kortti/x --page "visual/index.html?kohtaus=k02&ali=4"`.
