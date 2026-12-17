// kortti_esine.js – "Terveisiä kotoa": YKSI yhteinen monikuvakortti (V2.5), jota kaikki kohtaukset käyttävät. Ei kohtaus itse.
// Litteä julistetyyli, ei tekstiä etupuolella, ei punaista. Iso kotikuva (puutalokatu, yhdessä ikkunassa kaksi kynttilää) ja sen
// alla seitsemän ruutua reitiksi etelästä pohjoiseen: 1 järvi ja laituri · 2 harjutie · 3 savusauna · 4 tunturi · 5 korpi ja suo ·
// 6 joutsenlampi · 7 jäinen järvi. Puhdas funktio: sama parametrit = sama kuva (ei Math.randomia, ei Datea).
//
// KÄYTTÖ
//   import { piirraKorttiEsine, piirraKortinKadet, korttiKuvaKehoon, ruudunKeski, KORTTI_SUHDE } from './kortti_esine.js';
//   piirraKorttiEsine(c, { x, y, leveys, kulma, valittu, kaydyt, kuluma, takapuoli })
//     x, y       kortin KESKIPISTE ctx:n koordinaateissa (px)       leveys   kortin leveys px (korkeus = leveys / KORTTI_SUHDE)
//     kulma      kierto radiaaneina (+ = myötäpäivään)                valittu  0 = ei mitään, 1..7 = korostettu ruutu (peukalon kohta)
//     kaydyt     taulukko käytyjä ruutuja, esim. [1, 2]: ruudun kulma taittuu ja ruutu himmenee (kortti kuluu matkalla)
//     kuluma     0..1 yleinen kuluneisuus: rypyt, reunat, halkeama (>0.3), kosteusläikkä (>0.6). Iso kotikuva pysyy ehjänä.
//     takapuoli  true = kortin takapuoli: käsin kirjoitettu "6.12." ja postimerkki (ei muuta tekstiä)
//     vari ('kesa'|'talvi')  talvi = huurre reunoilla (valinnainen)
//   piirraKortinKadet(c, { x, y, leveys, kulma, valittu, puristus 0..1, nosto 0..1 })
//     kaksi kättä pitämässä korttia (sininen hiha, peukalo ruudun valittu päällä); piirrä SAMALLA x, y, leveys, kulma ENNEN ja
//     JÄLKEEN: kutsu piirraKortinKadet(c, {...o, vaihe: 'taka'}), sitten kortti, sitten piirraKortinKadet(c, {...o, vaihe: 'etu'}).
//   korttiKuvaKehoon(o) -> (ctx, lev, kork) => ...   keho.js:n korttiKuva-takaisinkutsu (kortti hahmon kädessä)
//   ruudunKeski(n, leveys) -> [u, v] ruudun n keskipiste kortin omassa koordinaatistossa (origo kortin keskellä, px)
//   piirraRuutu(c, n, x, y, w, h)  yksittäinen ruutu (n 1..7, 0 = kotikuva) vasen yläkulma x, y: esim. maiseman pienoiskuvaksi
const { sin, cos, PI, min, max, abs, floor } = Math;
const hash = (n) => { const x = sin(n * 12.9898 + 78.233) * 43758.5453; return x - floor(x); };
const lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

export const KORTTI_SUHDE = 1.45;
const PAPERI = '#F5F0E6', PAPERI_V = '#D9D0BF', MUSTE = '#34405C';
const IHO = '#E7B592', IHO_V = '#C48E6D', HIHA = '#3F6AA6', HIHA_V = '#2C4C80', HIHA_Y = '#6F97CC';

// asettelu kortin omassa koordinaatistossa (origo keskellä, leveys W)
function asettelu(W) {
  const H = W / KORTTI_SUHDE, m = W * 0.035, gap = W * 0.016;
  const kuvaH = H * 0.60, rivi = H * 0.255;
  const kuva = { x: -W / 2 + m, y: -H / 2 + m, w: W - 2 * m, h: kuvaH };
  const tw = (W - 2 * m - 6 * gap) / 7;
  const ty = kuva.y + kuvaH + (H - 2 * m - kuvaH - rivi) / 1 * 0.5;
  const tiles = [];
  for (let i = 0; i < 7; i++) tiles.push({ x: -W / 2 + m + i * (tw + gap), y: H / 2 - m - rivi, w: tw, h: rivi });
  return { W, H, m, kuva, tiles };
}
export function ruudunKeski(n, W) {
  const L = asettelu(W);
  if (n === 0) return [L.kuva.x + L.kuva.w / 2, L.kuva.y + L.kuva.h / 2];
  const t = L.tiles[n - 1];
  return [t.x + t.w / 2, t.y + t.h / 2];
}

// ---------------------------------------------------------------------------------------------------------------------------
// ruudut (kukin piirretään suorakaiteeseen [x, y, w, h], leikattuna)
// ---------------------------------------------------------------------------------------------------------------------------
function poly(c, pts, v) { c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fillStyle = v; c.fill(); }
function ell(c, x, y, rx, ry, v, rot = 0) { c.beginPath(); c.ellipse(x, y, max(rx, 0.01), max(ry, 0.01), rot, 0, 2 * PI); c.fillStyle = v; c.fill(); }
function mantyR(c, x, y, h, v) { c.fillStyle = v; c.fillRect(x - h * 0.02, y - h, h * 0.04, h); ell(c, x, y - h * 1.0, h * 0.22, h * 0.10, v); ell(c, x + h * 0.08, y - h * 0.82, h * 0.18, h * 0.08, v); }
function kuusiR(c, x, y, h, v, lev = 0.34) { poly(c, [[x, y - h], [x + h * lev * 0.5, y - h * 0.55], [x + h * lev * 0.28, y - h * 0.55], [x + h * lev * 0.62, y - h * 0.18], [x + h * 0.03, y - h * 0.18], [x + h * 0.03, y], [x - h * 0.03, y], [x - h * 0.03, y - h * 0.18], [x - h * lev * 0.62, y - h * 0.18], [x - h * lev * 0.28, y - h * 0.55], [x - h * lev * 0.5, y - h * 0.55]], v); }

const RUUDUT = {
  // 1 järvi ja laituri: sama sommitelma kuin K02 (aurinko vasemmalla, harju oikealla, laituri etualalta kohti harjua)
  1(c, w, h) {
    c.fillStyle = '#EDC4B6'; c.fillRect(0, 0, w, h * 0.55); c.fillStyle = '#F6D5A6'; c.fillRect(0, h * 0.30, w, h * 0.25);
    ell(c, w * 0.27, h * 0.47, h * 0.17, h * 0.17, '#F9E2B0'); ell(c, w * 0.27, h * 0.47, h * 0.10, h * 0.10, '#FFF3D4');
    poly(c, [[0, h * 0.56], [0, h * 0.5], [w * 0.55, h * 0.52], [w, h * 0.46], [w, h * 0.56]], '#C9948E');
    poly(c, [[w * 0.42, h * 0.58], [w * 0.58, h * 0.40], [w * 0.78, h * 0.36], [w, h * 0.34], [w, h * 0.58]], '#5F4662');
    for (let i = 0; i < 6; i++) mantyR(c, w * (0.55 + 0.07 * i), h * (0.46 - 0.012 * i) + h * 0.06, h * (0.18 + 0.05 * hash(i)), '#3C2F46');
    c.fillStyle = '#B0808C'; c.fillRect(0, h * 0.56, w, h * 0.16); c.fillStyle = '#77607E'; c.fillRect(0, h * 0.72, w, h * 0.28);
    c.fillStyle = '#FBE6B6'; for (let i = 0; i < 5; i++) c.fillRect(w * 0.27 - (0.10 + 0.05 * i) * w / 2, h * (0.585 + 0.055 * i), (0.10 + 0.05 * i) * w, h * 0.014);
    poly(c, [[w * 0.02, h * 1.0], [w * 0.20, h * 1.0], [w * 0.69, h * 0.69], [w * 0.62, h * 0.67]], '#C99070');
    poly(c, [[w * 0.02, h * 1.0], [w * 0.62, h * 0.67], [w * 0.58, h * 0.665], [w * 0.0, h * 0.94]], '#8E5E5A');
    ell(c, w * 0.60, h * 0.80, w * 0.09, h * 0.035, '#EBDDC7'); poly(c, [[w * 0.52, h * 0.79], [w * 0.68, h * 0.79], [w * 0.64, h * 0.84], [w * 0.56, h * 0.84]], '#EBDDC7');
  },
  // 2 harjutie: kapea harju kahden järven välissä, tie männikön läpi kohti pakopistettä
  2(c, w, h) {
    c.fillStyle = '#F6D4A0'; c.fillRect(0, 0, w, h * 0.5); c.fillStyle = '#FBE7B8'; c.fillRect(0, h * 0.25, w, h * 0.25);
    ell(c, w * 0.5, h * 0.44, h * 0.09, h * 0.09, '#FFF3D4');
    c.fillStyle = '#6F96B8'; c.fillRect(0, h * 0.5, w, h * 0.5);
    poly(c, [[0, h * 0.5], [w, h * 0.5], [w, h * 0.56], [0, h * 0.56]], '#8FB0CB');
    poly(c, [[w * 0.40, h * 0.5], [w * 0.60, h * 0.5], [w * 0.98, h], [w * 0.02, h]], '#5B4663');
    poly(c, [[w * 0.485, h * 0.5], [w * 0.515, h * 0.5], [w * 0.80, h], [w * 0.20, h]], '#E7C08C');
    poly(c, [[w * 0.495, h * 0.5], [w * 0.505, h * 0.5], [w * 0.60, h], [w * 0.40, h]], '#F6DDB0');
    for (let i = 0; i < 5; i++) { const u = (i + 0.4) / 5, y = lerp(h * 0.55, h * 0.98, u * u), s = lerp(0.12, 0.62, u * u) * h; mantyR(c, w * (0.5 - 0.09 - 0.30 * u * u), y, s, '#2F2438'); mantyR(c, w * (0.5 + 0.09 + 0.30 * u * u), y, s, '#2F2438'); }
  },
  // 3 savusauna: pieni harmaa sauna lammen rannalla, savu suoraan ylös
  3(c, w, h) {
    c.fillStyle = '#E8C2BA'; c.fillRect(0, 0, w, h * 0.6); c.fillStyle = '#F3CBA0'; c.fillRect(0, h * 0.3, w, h * 0.3);
    for (let i = 0; i < 7; i++) kuusiR(c, w * (0.04 + 0.15 * i), h * 0.62, h * (0.3 + 0.12 * hash(i * 3)), '#3B2F46');
    c.fillStyle = '#7A6A86'; c.fillRect(0, h * 0.64, w, h * 0.36); c.fillStyle = '#5E5070'; c.fillRect(0, h * 0.8, w, h * 0.2);
    c.fillStyle = '#7D8396'; c.fillRect(w * 0.22, h * 0.40, w * 0.50, h * 0.26); c.fillStyle = '#5F6578'; c.fillRect(w * 0.22, h * 0.40, w * 0.50, h * 0.04);
    poly(c, [[w * 0.18, h * 0.41], [w * 0.28, h * 0.30], [w * 0.66, h * 0.30], [w * 0.76, h * 0.41]], '#3B3340');
    c.fillStyle = '#2A2431'; c.fillRect(w * 0.31, h * 0.48, w * 0.13, h * 0.18); c.fillStyle = '#F0A24A'; c.fillRect(w * 0.55, h * 0.47, w * 0.09, h * 0.07);
    c.fillStyle = '#4A4150'; c.fillRect(w * 0.60, h * 0.18, w * 0.05, h * 0.14);
    for (let i = 0; i < 4; i++) ell(c, w * (0.625 + 0.012 * sin(i * 2)), h * (0.14 - 0.09 * i), w * (0.035 + 0.02 * i), h * (0.045 + 0.02 * i), `rgba(236,226,222,${0.9 - 0.15 * i})`);
    poly(c, [[w * 0.0, h * 0.78], [w * 0.5, h * 0.74], [w * 0.5, h * 0.77], [w * 0.0, h * 0.83]], '#C99070');
  },
  // 4 tunturi: ruskan okra ja ruoste edessä, sininen tunturijono kaukana
  4(c, w, h) {
    c.fillStyle = '#DCE6EE'; c.fillRect(0, 0, w, h * 0.7); c.fillStyle = '#F2EBDD'; c.fillRect(0, h * 0.3, w, h * 0.2);
    poly(c, [[0, h * 0.56], [w * 0.18, h * 0.34], [w * 0.34, h * 0.5], [w * 0.55, h * 0.26], [w * 0.8, h * 0.5], [w * 0.92, h * 0.4], [w, h * 0.5], [w, h * 0.7], [0, h * 0.7]], '#6E86A8');
    poly(c, [[w * 0.55, h * 0.26], [w * 0.62, h * 0.36], [w * 0.5, h * 0.34]], '#B9C9DC');
    poly(c, [[0, h * 0.7], [0, h * 0.58], [w * 0.4, h * 0.62], [w, h * 0.5], [w, h * 0.7]], '#8EA3BC');
    poly(c, [[0, h], [0, h * 0.66], [w * 0.5, h * 0.78], [w, h * 0.62], [w, h]], '#C9A05A');
    poly(c, [[0, h], [0, h * 0.86], [w * 0.4, h * 0.88], [w * 0.7, h * 0.8], [w, h * 0.92], [w, h]], '#D98B3A');
    for (let i = 0; i < 9; i++) ell(c, w * (0.06 + 0.11 * i), h * (0.74 + 0.2 * hash(i * 4)), w * 0.06, h * 0.03, i % 2 ? '#9A6B3B' : '#E0A24E');
  },
  // 5 korpi ja suo: tummat kuuset, usva, pitkospuut kohti pakopistettä
  5(c, w, h) {
    c.fillStyle = '#B9C4B8'; c.fillRect(0, 0, w, h * 0.55); c.fillStyle = '#DDE2D6'; c.fillRect(0, h * 0.3, w, h * 0.25);
    for (let i = 0; i < 8; i++) kuusiR(c, w * (0.02 + 0.13 * i), h * 0.58, h * (0.28 + 0.2 * hash(i * 5)), '#3A4A48', 0.4);
    c.fillStyle = '#E4E8DD'; c.globalAlpha = 0.6; c.fillRect(0, h * 0.46, w, h * 0.14); c.globalAlpha = 1;
    c.fillStyle = '#6E7F5E'; c.fillRect(0, h * 0.58, w, h * 0.42);
    for (let i = 0; i < 6; i++) ell(c, w * (0.1 + 0.16 * i), h * (0.66 + 0.26 * hash(i * 7)), w * 0.09, h * 0.03, '#8FA0A8');
    poly(c, [[w * 0.47, h * 0.58], [w * 0.53, h * 0.58], [w * 0.86, h], [w * 0.14, h]], '#C9A86F');
    c.fillStyle = '#8D7448'; for (let i = 1; i < 7; i++) { const y = lerp(h * 0.58, h, (i / 7) ** 1.6); const hw = lerp(w * 0.03, w * 0.36, (i / 7) ** 1.6); c.fillRect(w * 0.5 - hw, y, hw * 2, max(1, h * 0.012)); }
    kuusiR(c, w * 0.94, h * 0.98, h * 0.7, '#2C3A3A', 0.42); kuusiR(c, w * 0.04, h * 0.98, h * 0.6, '#2C3A3A', 0.42);
  },
  // 6 joutsenlampi: aamunkoitto, tyyni lampi, valkoinen joutsen pitkä kaula
  6(c, w, h) {
    c.fillStyle = '#EBCBB8'; c.fillRect(0, 0, w, h * 0.5); c.fillStyle = '#F7DDB4'; c.fillRect(0, h * 0.3, w, h * 0.2);
    ell(c, w * 0.78, h * 0.42, h * 0.12, h * 0.12, '#FFF1CC');
    poly(c, [[0, h * 0.5], [0, h * 0.4], [w * 0.3, h * 0.45], [w * 0.6, h * 0.42], [w, h * 0.46], [w, h * 0.5]], '#8C7A88');
    c.fillStyle = '#8FA3B8'; c.fillRect(0, h * 0.5, w, h * 0.5); c.fillStyle = '#7A90AA'; c.fillRect(0, h * 0.78, w, h * 0.22);
    ell(c, w * 0.45, h * 0.85, w * 0.28, h * 0.05, 'rgba(60,70,100,0.25)');
    ell(c, w * 0.45, h * 0.72, w * 0.26, h * 0.12, '#FBF8F0'); poly(c, [[w * 0.62, h * 0.7], [w * 0.80, h * 0.62], [w * 0.74, h * 0.74]], '#FBF8F0');
    c.strokeStyle = '#FBF8F0'; c.lineCap = 'round'; c.lineWidth = h * 0.07; c.beginPath(); c.moveTo(w * 0.28, h * 0.68); c.bezierCurveTo(w * 0.14, h * 0.5, w * 0.30, h * 0.34, w * 0.24, h * 0.24); c.stroke();
    ell(c, w * 0.235, h * 0.215, h * 0.055, h * 0.04, '#FBF8F0'); poly(c, [[w * 0.18, h * 0.21], [w * 0.10, h * 0.235], [w * 0.18, h * 0.24]], '#E8A33C'); ell(c, w * 0.215, h * 0.205, h * 0.012, h * 0.012, '#2A2431');
    ell(c, w * 0.40, h * 0.76, w * 0.14, h * 0.06, '#E4DCCF');
    for (let i = 0; i < 7; i++) { c.fillStyle = '#3A3343'; c.fillRect(w * (0.04 + 0.14 * i), h * (0.88 - 0.1 * hash(i)), w * 0.012, h * 0.2); }
  },
  // 7 jäinen järvi: kalpea jää, halkeama, matala aurinko, lumiset rannat
  7(c, w, h) {
    c.fillStyle = '#CFD9EA'; c.fillRect(0, 0, w, h * 0.5); c.fillStyle = '#EAE6EE'; c.fillRect(0, h * 0.32, w, h * 0.18);
    ell(c, w * 0.7, h * 0.46, h * 0.1, h * 0.1, '#FFF4D8');
    poly(c, [[0, h * 0.5], [0, h * 0.42], [w * 0.35, h * 0.46], [w * 0.7, h * 0.44], [w, h * 0.47], [w, h * 0.5]], '#F4F6FA');
    for (let i = 0; i < 6; i++) kuusiR(c, w * (0.04 + 0.07 * i), h * 0.5, h * (0.16 + 0.1 * hash(i * 2)), '#33466B');
    c.fillStyle = '#BFD0E6'; c.fillRect(0, h * 0.5, w, h * 0.5); c.fillStyle = '#E3ECF6'; c.fillRect(0, h * 0.5, w, h * 0.1);
    c.fillStyle = '#FFF4D8'; for (let i = 0; i < 4; i++) c.fillRect(w * 0.7 - (0.04 + 0.03 * i) * w, h * (0.53 + 0.07 * i), (0.08 + 0.06 * i) * w, h * 0.02);
    c.strokeStyle = '#6F86AD'; c.lineWidth = max(1, h * 0.035); c.lineJoin = 'miter'; c.beginPath(); c.moveTo(w * 0.35, h); c.lineTo(w * 0.42, h * 0.84); c.lineTo(w * 0.36, h * 0.72); c.lineTo(w * 0.47, h * 0.62); c.lineTo(w * 0.44, h * 0.52); c.stroke();
    c.lineWidth = max(1, h * 0.018); c.beginPath(); c.moveTo(w * 0.42, h * 0.84); c.lineTo(w * 0.6, h * 0.78); c.moveTo(w * 0.36, h * 0.72); c.lineTo(w * 0.2, h * 0.68); c.stroke();
  },
  // 0 iso kotikuva: puutalokatu hämärässä, yhdessä ikkunassa kaksi kynttilää (koti)
  0(c, w, h) {
    c.fillStyle = '#23356A'; c.fillRect(0, 0, w, h); c.fillStyle = '#2F4784'; c.fillRect(0, h * 0.18, w, h * 0.22); c.fillStyle = '#3F5A98'; c.fillRect(0, h * 0.34, w, h * 0.16);
    ell(c, w * 0.86, h * 0.14, h * 0.045, h * 0.045, '#E6ECF4');
    for (let i = 0; i < 9; i++) ell(c, w * (0.05 + 0.1 * i + 0.03 * hash(i)), h * (0.05 + 0.2 * hash(i * 5)), h * 0.006, h * 0.006, '#DCE4F2');
    const yM = h * 0.88;
    const talo = (x0, ww, hh, seina, seinaV, rh, ikk) => {
      const yR = yM - hh, yH = yR - rh;
      c.fillStyle = '#3C4363'; c.fillRect(x0 - 2, yM - h * 0.03, ww + 4, h * 0.03);
      c.fillStyle = seina; c.fillRect(x0, yR, ww, hh - h * 0.03); c.fillStyle = seinaV; c.fillRect(x0, yR, ww, h * 0.025);
      for (let y = yR + h * 0.05; y < yM - h * 0.04; y += h * 0.035) c.fillRect(x0, y, ww, max(0.6, h * 0.004));
      poly(c, [[x0 - ww * 0.04, yR + 2], [x0 + ww * 0.1, yH], [x0 + ww * 0.9, yH], [x0 + ww * 1.04, yR + 2]], '#262E4E');
      poly(c, [[x0 - ww * 0.04, yR + 2], [x0 + ww * 0.1, yH], [x0 + ww * 0.9, yH], [x0 + ww * 1.04, yR + 2], [x0 + ww * 0.96, yR - rh * 0.1], [x0 + ww * 0.82, yH + rh * 0.12], [x0 + ww * 0.18, yH + rh * 0.12], [x0 + ww * 0.04, yR - rh * 0.1]], '#C7D3E8');
      c.fillStyle = '#D5DBE6'; c.fillRect(x0 - 1, yR, ww * 0.03, hh - h * 0.03); c.fillRect(x0 + ww * 0.97, yR, ww * 0.03, hh - h * 0.03);
      ikk.forEach(([fx, lit]) => {
        const ix = x0 + ww * fx, iy = yR + hh * 0.2, iw = ww * 0.17, ih = hh * 0.42;
        c.fillStyle = '#D5DBE6'; c.fillRect(ix - iw * 0.6, iy - iw * 0.1, iw * 1.2, ih + iw * 0.2);
        c.fillStyle = lit ? '#F0A24A' : '#141D3A'; c.fillRect(ix - iw / 2, iy, iw, ih);
        if (lit) {
          ell(c, ix, iy + ih * 0.45, iw * 1.1, ih * 0.7, 'rgba(255,200,110,0.22)');
          c.fillStyle = '#F7C46A'; c.fillRect(ix - iw / 2, iy, iw, ih * 0.4);
          for (const dx of [-0.22, 0.22]) { c.fillStyle = '#F4EEE0'; c.fillRect(ix + dx * iw - iw * 0.045, iy + ih * 0.55, iw * 0.09, ih * 0.3); c.fillStyle = '#FFF8E2'; ell(c, ix + dx * iw, iy + ih * 0.5, iw * 0.07, ih * 0.1, '#FFF8E2'); }
        }
        c.fillStyle = '#D5DBE6'; c.fillRect(ix - iw * 0.03, iy, iw * 0.06, ih);
      });
      c.fillStyle = '#3B4466'; c.fillRect(x0 + ww * 0.44, yM - hh * 0.5, ww * 0.12, hh * 0.5 - h * 0.03);
    };
    talo(-w * 0.05, w * 0.27, h * 0.40, '#B39257', '#8A6F45', h * 0.18, [[0.3, 0], [0.7, 0]]);
    talo(w * 0.22, w * 0.25, h * 0.37, '#B9C1D2', '#8F99B0', h * 0.17, [[0.28, 0], [0.72, 0]]);
    talo(w * 0.47, w * 0.27, h * 0.43, '#A9B3C8', '#838DA6', h * 0.19, [[0.26, 1], [0.74, 0]]);   // KOTI: vasen ikkuna palaa
    talo(w * 0.74, w * 0.30, h * 0.38, '#B39257', '#8A6F45', h * 0.17, [[0.25, 0], [0.5, 0], [0.75, 0]]);
    c.fillStyle = '#C8CEDB'; c.fillRect(w * 0.205, h * 0.2, w * 0.006, h * 0.5);
    poly(c, [[w * 0.211, h * 0.2], [w * 0.265, h * 0.2], [w * 0.265, h * 0.255], [w * 0.211, h * 0.255]], '#E9EEF5'); c.fillStyle = '#1F4C9A'; c.fillRect(w * 0.222, h * 0.2, w * 0.011, h * 0.055); c.fillRect(w * 0.211, h * 0.2225, w * 0.054, h * 0.01);
    c.fillStyle = '#C7D3E8'; c.fillRect(0, yM, w, h - yM); c.fillStyle = '#97A8CB'; c.fillRect(0, yM + h * 0.05, w, h * 0.03);
  },
};
export function piirraRuutu(c, n, x, y, w, h) {
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.translate(x, y);
  RUUDUT[n](c, w, h); c.restore();
}

// ---------------------------------------------------------------------------------------------------------------------------
// kortti
// ---------------------------------------------------------------------------------------------------------------------------
// Vedos 1 (Lasikuula, tuottaja 17.12.2026): postikortti poistetaan kaikista kohtauksista (Niko: postikortit pois).
const PIILOSSA = typeof location !== 'undefined' && /[?&]aikajana=vedos1/.test(location.search);
export function piirraKorttiEsine(c, o) {
  if (PIILOSSA) return;
  const { x = 0, y = 0, leveys: W = 600, kulma = 0, valittu = 0, kaydyt = [], kuluma = 0, takapuoli = false, vari = 'kesa' } = o;
  const L = asettelu(W), H = L.H, r = W * 0.012;
  c.save(); c.translate(x, y); c.rotate(kulma);
  // varjo ja paperi
  c.fillStyle = 'rgba(12,10,20,0.28)'; c.beginPath(); c.roundRect(-W / 2 + W * 0.012, -H / 2 + W * 0.02, W, H, r); c.fill();
  c.fillStyle = PAPERI_V; c.beginPath(); c.roundRect(-W / 2, -H / 2 + W * 0.006, W, H, r); c.fill();
  c.fillStyle = PAPERI; c.beginPath(); c.roundRect(-W / 2, -H / 2, W, H, r); c.fill();
  if (takapuoli) takapuolta(c, L); else etupuoli(c, L, valittu, kaydyt);
  kuluminen(c, L, kuluma, vari, takapuoli);
  c.restore();
}

function etupuoli(c, L, valittu, kaydyt) {
  const { kuva, tiles, W, H } = L;
  piirraRuutu(c, 0, kuva.x, kuva.y, kuva.w, kuva.h);
  c.strokeStyle = 'rgba(30,24,40,0.35)'; c.lineWidth = max(1, W * 0.002); c.strokeRect(kuva.x, kuva.y, kuva.w, kuva.h);
  tiles.forEach((t, i) => {
    const n = i + 1, kaynyt = kaydyt.includes(n);
    piirraRuutu(c, n, t.x, t.y, t.w, t.h);
    c.strokeStyle = 'rgba(30,24,40,0.4)'; c.lineWidth = max(0.8, W * 0.0018); c.strokeRect(t.x, t.y, t.w, t.h);
    if (kaynyt) {   // käyty: ruutu himmenee ja kulma taittuu (paperin takapuoli näkyy)
      c.fillStyle = 'rgba(245,240,230,0.30)'; c.fillRect(t.x, t.y, t.w, t.h);
      const f = t.w * 0.42;
      c.fillStyle = PAPERI; c.beginPath(); c.moveTo(t.x + t.w - f, t.y); c.lineTo(t.x + t.w, t.y); c.lineTo(t.x + t.w, t.y + f); c.closePath(); c.fill();
      c.fillStyle = PAPERI_V; c.beginPath(); c.moveTo(t.x + t.w - f, t.y); c.lineTo(t.x + t.w, t.y + f); c.lineTo(t.x + t.w - f, t.y + f); c.closePath(); c.fill();
      c.strokeStyle = 'rgba(40,30,40,0.3)'; c.lineWidth = max(0.8, W * 0.0016); c.beginPath(); c.moveTo(t.x + t.w - f, t.y); c.lineTo(t.x + t.w, t.y + f); c.stroke();
    }
  });
  if (valittu >= 1 && valittu <= 7) {   // korostus: muut ruudut hieman himmeämpiä, valitun ympärillä kerma-rengas
    tiles.forEach((t, i) => { if (i + 1 !== valittu) { c.fillStyle = 'rgba(30,24,40,0.16)'; c.fillRect(t.x, t.y, t.w, t.h); } });
    const t = tiles[valittu - 1], p = W * 0.008;
    c.strokeStyle = '#FFF6DC'; c.lineWidth = max(2, W * 0.0055); c.strokeRect(t.x - p, t.y - p, t.w + 2 * p, t.h + 2 * p);
    c.strokeStyle = 'rgba(240,162,74,0.9)'; c.lineWidth = max(1, W * 0.0022); c.strokeRect(t.x - p * 2, t.y - p * 2, t.w + 4 * p, t.h + 4 * p);
  }
}

function takapuolta(c, L) {
  const { W, H, m } = L;
  c.strokeStyle = 'rgba(52,64,92,0.35)'; c.lineWidth = max(1, W * 0.003);
  c.beginPath(); c.moveTo(0, -H / 2 + m * 1.4); c.lineTo(0, H / 2 - m * 1.4); c.stroke();
  for (let i = 0; i < 4; i++) { const yy = -H * 0.02 + i * H * 0.13; c.beginPath(); c.moveTo(W * 0.06, yy); c.lineTo(W * 0.44, yy); c.stroke(); }
  c.fillStyle = '#DCE6F3'; c.fillRect(W * 0.34, -H / 2 + m * 1.2, W * 0.12, W * 0.14);
  c.strokeStyle = '#2C4C80'; c.lineWidth = max(1.2, W * 0.004); c.strokeRect(W * 0.34, -H / 2 + m * 1.2, W * 0.12, W * 0.14);
  c.fillStyle = '#2C4C80'; c.fillRect(W * 0.375, -H / 2 + m * 1.2 + W * 0.02, W * 0.016, W * 0.1); c.fillRect(W * 0.355, -H / 2 + m * 1.2 + W * 0.056, W * 0.075, W * 0.016);
  // käsin kirjoitettu "6.12." (musteen paksuus vaihtelee, hieman vinossa)
  c.save(); c.translate(-W * 0.24, -H * 0.05); c.rotate(-0.07);
  c.fillStyle = MUSTE; c.font = `italic ${Math.round(W * 0.15)}px "Segoe Script", "Brush Script MT", "Lucida Handwriting", Georgia, serif`; c.textBaseline = 'alphabetic'; c.textAlign = 'center';
  c.fillText('6.12.', 0, 0); c.restore();
}

function kuluminen(c, L, k, vari, taka) {
  const { W, H, tiles } = L;
  if (k > 0.08) {   // rypyt: ohuita vaaleita ja tummia viivoja alariviin ja reunoille (ei kotikuvan päälle)
    const n = floor(2 + 5 * k);
    c.save(); c.beginPath(); c.rect(-W / 2, -H / 2, W, H); c.clip();   // rypyt pysyvät kortin sisällä (eivät ylitä reunaa)
    for (let i = 0; i < n; i++) {
      const hs = hash(i * 3.7 + 1), y0 = lerp(L.kuva.y + L.kuva.h + H * 0.01, H / 2, hs), x0 = -W / 2 + W * hash(i * 7.3 + 2);
      c.strokeStyle = `rgba(255,255,255,${0.45 * k})`; c.lineWidth = max(1, W * 0.003);
      c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + W * (0.2 + 0.25 * hs), y0 + H * (hash(i + 9) - 0.5) * 0.18); c.stroke();
      c.strokeStyle = `rgba(60,50,60,${0.28 * k})`; c.beginPath(); c.moveTo(x0, y0 + 2); c.lineTo(x0 + W * (0.2 + 0.25 * hs), y0 + 2 + H * (hash(i + 9) - 0.5) * 0.18); c.stroke();
    }
    c.restore();
    c.fillStyle = `rgba(120,100,70,${0.18 * k})`;   // reunojen tummuminen
    c.fillRect(-W / 2, H / 2 - W * 0.012, W, W * 0.012); c.fillRect(-W / 2, -H / 2, W * 0.008, H);
  }
  if (k > 0.3) {   // halkeama alariviin (ei kotikuvaan)
    const a = smooth(0.3, 0.5, k), x0 = tiles[2].x + tiles[2].w * 0.4, y0 = tiles[2].y - W * 0.006;
    c.strokeStyle = `rgba(36,28,36,${0.85 * a})`; c.lineWidth = max(1.2, W * 0.0035); c.lineJoin = 'miter';
    c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + W * 0.02, y0 + H * 0.06); c.lineTo(x0 - W * 0.012, y0 + H * 0.11); c.lineTo(x0 + W * 0.018, y0 + H * 0.17); c.lineTo(x0 + W * 0.0, y0 + H * 0.22); c.stroke();
    c.strokeStyle = `rgba(255,255,255,${0.6 * a})`; c.lineWidth = max(0.8, W * 0.0015); c.translate(W * 0.003, 0);
    c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + W * 0.02, y0 + H * 0.06); c.lineTo(x0 - W * 0.012, y0 + H * 0.11); c.stroke(); c.translate(-W * 0.003, 0);
  }
  if (k > 0.6 && !taka) {   // kosteusläikkä alariviin
    const a = smooth(0.6, 0.85, k);
    c.fillStyle = `rgba(70,80,110,${0.22 * a})`; c.beginPath(); c.ellipse(tiles[5].x + tiles[5].w * 0.5, tiles[5].y + tiles[5].h * 0.6, W * 0.16, H * 0.1, 0.2, 0, 2 * PI); c.fill();
  }
  if (vari === 'talvi') {   // huurre reunoilla
    c.fillStyle = 'rgba(235,242,252,0.7)';
    for (let i = 0; i < 26; i++) { const xx = -W / 2 + W * (i + 0.5) / 26, hh = W * (0.004 + 0.01 * hash(i)); c.fillRect(xx - W * 0.006, -H / 2, W * 0.012, hh); c.fillRect(xx - W * 0.006, H / 2 - hh, W * 0.012, hh); }
  }
}

// keho.js:n kortti hahmon kädessä: korttiKuva-takaisinkutsu (px, y alas)
export function korttiKuvaKehoon(o = {}) {
  if (PIILOSSA) return () => {};
  return (cx, lev, kork) => {
    const W = lev, Hn = W / KORTTI_SUHDE;
    cx.save(); cx.translate(lev / 2, kork / 2); cx.scale(1, kork / Hn);
    const L = { x: 0, y: 0, leveys: W, kulma: 0, ...o };
    piirraKorttiEsine(cx, L);
    cx.restore();
  };
}

// ---------------------------------------------------------------------------------------------------------------------------
// kädet: kaksi kättä pitää korttia (sininen hiha). vaihe 'taka' = kämmenet ja sormet kortin takana; 'etu' = peukalot kortin päällä
// ---------------------------------------------------------------------------------------------------------------------------
export function piirraKortinKadet(c, o) {
  if (PIILOSSA) return;
  const { x = 0, y = 0, leveys: W = 600, kulma = 0, valittu = 0, puristus = 0, vaihe = 'taka' } = o;
  const L = asettelu(W), H = L.H;
  c.save(); c.translate(x, y); c.rotate(kulma);
  if (o.v3) { kadetV3(c, W, H, vaihe, puristus); c.restore(); return; }   // K01: kädet v3 (muut kohtaukset käyttävät alla olevaa vanhaa piirtoa)
  const sivu = (s) => {   // s = -1 vasen käsi, +1 oikea käsi (katsojan vasen/oikea)
    const rx = s * (W / 2 + W * 0.015), ry = H * 0.30;            // kämmenen kohta kortin sivureunalla
    if (vaihe === 'taka') {
      // hiha ja kyynärvarsi kortin alta ulos kuvasta, ranne ja kämmen kortin takana, sormet kiertävät reunan yli
      const a = s * 0.16;                                         // kyynärvarsi kallistuu hieman ulospäin
      c.save(); c.translate(rx - s * W * 0.03, ry); c.rotate(a);
      c.fillStyle = HIHA_V; c.beginPath(); c.roundRect(-W * 0.115, W * 0.06, W * 0.23, W * 1.5, W * 0.03); c.fill();
      c.fillStyle = HIHA; c.beginPath(); c.roundRect(-W * 0.115 - (s < 0 ? W * 0.012 : 0), W * 0.06, W * 0.2, W * 1.5, W * 0.03); c.fill();
      c.fillStyle = HIHA_Y; c.fillRect(-W * 0.09, W * 0.2, W * 0.03, W * 1.3);
      c.fillStyle = HIHA_V; c.fillRect(-W * 0.12, W * 0.04, W * 0.24, W * 0.05);
      c.fillStyle = IHO_V; c.beginPath(); c.roundRect(-W * 0.085, -W * 0.14, W * 0.17, W * 0.22, W * 0.05); c.fill();
      c.fillStyle = IHO; c.beginPath(); c.roundRect(-W * 0.085 - s * W * 0.01, -W * 0.14, W * 0.15, W * 0.22, W * 0.05); c.fill();
      c.restore();
      // sormenpäät kortin etureunan yli (neljä lyhyttä pyöreää sormea)
      for (let i = 0; i < 4; i++) {
        const fy = ry - H * 0.12 + i * H * 0.065, fx = s * (W / 2 - W * 0.002);
        c.fillStyle = IHO; c.beginPath(); c.roundRect(s < 0 ? fx - W * 0.075 : fx - W * 0.018, fy, W * 0.093, H * 0.055, H * 0.027); c.fill();
        c.fillStyle = IHO_V; c.fillRect(fx - s * W * 0.0, fy + H * 0.045, s * W * 0.0 + 0.1, 0.1);
      }
    } else {
      // peukalo kortin päällä: juuri ulkoreunalla, kärki sisään; valitulla puolella osoittaa ruutua
      const j = valittu >= 1 ? ruudunKeski(valittu, W) : null;
      const tt = L.tiles[0];
      let tx = s * W * 0.485, ty = H * 0.16;                      // lepoasento: peukalo ulkoreunaa pitkin, kärki paperin reunuksella
      if (j && s < 0 && valittu <= 4) { tx = j[0] - tt.w * 0.42; ty = j[1] + tt.h * 0.40; }       // kärki ruudun alakulmaan: ruutu jää näkyviin
      if (j && s > 0 && valittu >= 5) { tx = j[0] + tt.w * 0.42; ty = j[1] + tt.h * 0.40; }
      const puri = puristus * W * 0.012;
      const bx = s * (W / 2 + W * 0.012), by = ry + H * 0.14;
      const px = tx - s * puri, py = ty - puri * 0.5;
      const dx = px - bx, dy = py - by, len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len, w0 = W * 0.052;
      // varjo kortille
      c.fillStyle = 'rgba(20,14,24,0.22)'; c.beginPath(); c.moveTo(bx + nx * w0 + 4, by + ny * w0 + 5); c.lineTo(px + nx * w0 * 0.6 + 4, py + ny * w0 * 0.6 + 5); c.lineTo(px - nx * w0 * 0.6 + 4, py - ny * w0 * 0.6 + 5); c.lineTo(bx - nx * w0 + 4, by - ny * w0 + 5); c.fill();
      c.fillStyle = IHO_V; c.beginPath(); c.moveTo(bx + nx * w0, by + ny * w0); c.lineTo(px + nx * w0 * 0.62, py + ny * w0 * 0.62); c.arc(px, py, w0 * 0.62, Math.atan2(ny, nx), Math.atan2(ny, nx) + PI, true); c.lineTo(bx - nx * w0, by - ny * w0); c.closePath(); c.fill();
      c.fillStyle = IHO; c.beginPath(); c.moveTo(bx + nx * w0 * 0.7, by + ny * w0 * 0.7); c.lineTo(px + nx * w0 * 0.4, py + ny * w0 * 0.4); c.arc(px - dx / len * 1, py - dy / len * 1, w0 * 0.42, Math.atan2(ny, nx), Math.atan2(ny, nx) + PI, true); c.lineTo(bx - nx * w0 * 0.7, by - ny * w0 * 0.7); c.closePath(); c.fill();
      c.fillStyle = '#F6DCC8'; c.beginPath(); c.ellipse(px + dx / len * w0 * 0.1, py + dy / len * w0 * 0.1, w0 * 0.34, w0 * 0.26, Math.atan2(dy, dx), 0, 2 * PI); c.fill();
    }
  };
  sivu(-1); sivu(1);
  c.restore();
}

// K01-kädet v3 (o.v3): kortin edessä näkyy vain peukalo + peukalonhanka/kämmenen reuna kortin reunan ulkopuolella, ranne jatkuu hihaan.
// Koordinaatit (d, y): d = etäisyys kortin sivureunasta ulospäin, y alas, origo kortin keskellä; s peilaa vasemman/oikean käden.
function kadetV3(c, W, H, vaihe, puristus) {
  const E = W / 2;
  for (const s of [-1, 1]) {
    const P = (d, y) => [s * (E + d), y];
    const hiha = () => {   // hiha ja kyynärvarsi; piirretään kortin taakse ('taka') ja uudelleen ihon päälle ('etu'), jotta ranne menee hihansuun sisään
      const rx = s * (E + W * 0.015), ry = H * 0.30;
      c.save(); c.translate(rx - s * W * 0.03, ry); c.rotate(s * 0.16);
      c.fillStyle = HIHA_V; c.beginPath(); c.roundRect(-W * 0.115, W * 0.06, W * 0.23, W * 1.5, W * 0.03); c.fill();
      c.fillStyle = HIHA; c.beginPath(); c.roundRect(-W * 0.115 - (s < 0 ? W * 0.012 : 0), W * 0.06, W * 0.2, W * 1.5, W * 0.03); c.fill();
      c.fillStyle = HIHA_Y; c.fillRect(-W * 0.09, W * 0.2, W * 0.03, W * 1.3);
      c.fillStyle = HIHA_V; c.fillRect(-W * 0.12, W * 0.04, W * 0.24, W * 0.05);
      c.restore();
    };
    if (vaihe === 'taka') { hiha(); continue; }
    // peukalo: pysty, kallistuu 15-25 astetta kortin keskelle päin; yksi nivel (kärkijakso kääntyy 10 astetta lisää sisäänpäin).
    // vasen ja oikea eivät ole identtisiä: kulma +5 astetta ja pituus -5 % oikealla.
    const rad = PI / 180, th1 = (s < 0 ? 50 : 54) * rad, th2 = th1 + 12 * rad, Lt = s < 0 ? 132 : 132 * 0.95, puri = puristus * W * 0.012;
    const B = [40 - puri, 240];   // (Niko P43/5: peukalo lepää KORTIN PÄÄLLÄ viistosti sisään-ylös, ei kortin reunan vieressä)                                    // tyvi (peukalon juuri kämmenen reunalla, kortin ulkopuolella)
    const d1 = [-sin(th1), -cos(th1)], d2 = [-sin(th2), -cos(th2)];  // (d, y): sisäänpäin ja ylös
    const S1 = [B[0] + d1[0] * 0.55 * Lt, B[1] + d1[1] * 0.55 * Lt], S2 = [S1[0] + d2[0] * 0.45 * Lt, S1[1] + d2[1] * 0.45 * Lt];
    const w0 = 52, w1 = 46, w2 = 41;                               // tyvi : kärki = 1,24
    const dm = [d1[0] + d2[0], d1[1] + d2[1]], lm = Math.hypot(dm[0], dm[1]);
    const nrm = (d) => [d[1], -d[0]];
    const n1 = nrm(d1), nm = nrm([dm[0] / lm, dm[1] / lm]), n2 = nrm(d2);
    const sivuPts = (k, sh) => {
      const f = (S, n, w, e) => [S[0] + n[0] * (w * k / 2 * e + sh), S[1] + n[1] * (w * k / 2 * e + sh)];
      return { ylos: [f(B, n1, w0, -1), f(S1, nm, w1, -1.06), f(S2, n2, w2, -1)], alas: [f(B, n1, w0, 1), f(S1, nm, w1, 1.0), f(S2, n2, w2, 1)] };
    };
    const peukaloPolku = (k, sh, dx, dy) => {
      const q = sivuPts(k, sh), M = (p) => P(p[0] + dx, p[1] + dy);
      const [u0, u1, u2] = q.ylos.map(M), [l0, l1, l2] = q.alas.map(M), r = w2 * k / 2;
      c.beginPath(); c.moveTo(...u0);
      c.quadraticCurveTo(u1[0], u1[1], u2[0], u2[1]);
      const fx = s * d2[0] * r * 1.33, fy = d2[1] * r * 1.33;      // pyöreä kärki
      c.bezierCurveTo(u2[0] + fx, u2[1] + fy, l2[0] + fx, l2[1] + fy, l2[0], l2[1]);
      c.quadraticCurveTo(l1[0], l1[1], l0[0], l0[1]);
      c.closePath();
    };
    const hanka = (dx, dy) => {                                    // peukalonhanka -> pehmeä kaari kämmenen ulkoreunaan -> kapenee ranteeseen (hihan alle)
      const u = sivuPts(1, 0).ylos[0], p = (a, b) => P(a + dx, b + dy);
      c.beginPath(); c.moveTo(...P(-10, 188));
      c.lineTo(...p(30, 190)); c.lineTo(...p(u[0], u[1]));
      c.bezierCurveTo(...p(u[0] + 12, u[1] + 6), ...p(78, 232), ...p(78, 258));
      c.bezierCurveTo(...p(78, 276), ...p(68, 286), ...p(60, 292));
      c.lineTo(...p(52, 350)); c.lineTo(...P(-10, 350)); c.closePath();
    };
    const iho = (v, dx, dy) => {
      c.fillStyle = v;
      c.save(); c.beginPath(); c.rect(s > 0 ? E : -E - 1200, -1200, 1200, 3600); c.clip(); hanka(dx, dy); c.fill(); c.restore();
      peukaloPolku(1, 0, dx, dy); c.fill();
    };
    // varjo kortille (valo vasemmalta ylhäältä): vain kortin päälle
    c.save(); c.beginPath(); c.rect(-E, -H / 2, W, H); c.clip();
    c.fillStyle = 'rgba(20,14,24,0.24)'; peukaloPolku(1, 0, s * 6, 8); c.fill(); c.restore();
    iho(IHO_V, s * 3.5, 2);                                        // oikea/alareuna tummempi
    iho(IHO, 0, 0);
    // hihan suu ihon päälle: ranne menee hihan sisään (vain kortin ulkopuolella)
    c.save(); c.beginPath(); c.rect(s > 0 ? E : -E - 1200, -1200, 1200, 3600); c.clip(); hiha(); c.restore();
    // valo: kapea vaaleampi kaista valon puolella
    c.fillStyle = 'rgba(250,214,184,0.55)'; peukaloPolku(0.42, s * w1 * 0.20, 0, 0); c.fill();
    // nivelen taite
    c.strokeStyle = 'rgba(150,100,76,0.65)'; c.lineWidth = max(1.6, W * 0.0026); c.lineCap = 'round';
    const j0 = P(S1[0] + nm[0] * w1 * 0.34, S1[1] + nm[1] * w1 * 0.34), j1 = P(S1[0] - nm[0] * w1 * 0.34, S1[1] - nm[1] * w1 * 0.34), jm = P(S1[0] + d1[0] * -3, S1[1] + d1[1] * -3);
    c.beginPath(); c.moveTo(...j0); c.quadraticCurveTo(jm[0] + s * 3, jm[1], ...j1); c.stroke();
    // kynsi kärjessä, peukalon sisällä
    const nl = w2 * 1.0, nw = w2 * 0.6;
    c.save(); c.translate(...P(S2[0], S2[1])); c.rotate(Math.atan2(d2[1], s * d2[0]));
    c.fillStyle = '#F8E2D0'; c.beginPath(); c.roundRect(-nl * 0.78, -nw / 2, nl, nw, nw * 0.35); c.fill();
    c.strokeStyle = 'rgba(160,110,84,0.55)'; c.lineWidth = max(1, W * 0.0017); c.stroke();
    c.restore();
    // kämmenen/peukalonhangan taite
    c.strokeStyle = 'rgba(150,100,76,0.40)'; c.lineWidth = max(1.4, W * 0.0022);
    c.save(); c.beginPath(); c.rect(s > 0 ? E : -E - 1200, -1200, 1200, 3600); c.clip();
    c.beginPath(); c.moveTo(...P(8, 226)); c.quadraticCurveTo(...P(38, 240), ...P(54, 276)); c.stroke(); c.restore();
  }
}
