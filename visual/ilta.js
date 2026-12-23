// ilta.js – "Uudenvuodenilta" (käsikirjoitus v21): kaikkien kuvauspaikkojen yhteinen osa tasopinon (pino.js) päällä: illan valot, taivas, tähdet, Otava, kuu,
// raketit, talot, puut, maa, Kullervo suun ja käsien paikkoineen, huuru, jäljet, ulkotulet. Paikat ovat visual/paikat/<nimi>.js; tämän tiedoston omistaa tuottaja.
// Yksikkö = metri. Kamera katsoo +z. Koti on aina vasemmalla ja juhla oikealla. Ei satunnaisuutta (rnd, hash1).
import { kuva, elava, lin, ker, sek3 } from './pino.js';
import * as M from './maalaus.js';
import { KEHOVARIT, piirraKeho, otePiste, ASENNOT, TOIMINNOT, kavely, sekoitaAsento, piirraPyora, piirraKasi } from './keho.js';
import { piirraKasvot, ILMEET, sekoita } from './hahmo.js';
import { rnd, hash1 } from './data.js';
import { palikka } from './kortti.js';
import { raittiKuvaksi } from './kohtaukset/katu.js';
export { palikka };
export { kuva, elava, lin, ker, sek3, M, piirraKeho, piirraKasi, piirraKasvot, piirraPyora, ILMEET, sekoita, ASENNOT, TOIMINNOT, kavely, sekoitaAsento, rnd, hash1 };
import { clamp, smooth, smoother, lerp, reitti } from './maailmat.js';
export { clamp, smooth, smoother, lerp, reitti, jousi, sammuu, syttyy, kulje } from './maailmat.js';
// oppaan ankkurien ajat (annotations/ajat_kullervo1.json): aika('teema_huippu') -> sekunteina, loppu('...') -> kestävän ankkurin loppu
let AJAT = null; export async function lataaAjat() { AJAT ||= (await (await fetch(new URL('../annotations/ajat_kullervo1.json', import.meta.url))).json()).ajat; }
export const aika = (n) => { if (!AJAT[n]) throw new Error('tuntematon ankkuri: ' + n); return AJAT[n].t; }, loppu = (n) => AJAT[n].loppu ?? AJAT[n].t;
Object.assign(KEHOVARIT, { kortti: '#161922', korttiV: '#0C0E15' });   // kädessä on puhelin, ei kortti: tumma kehys
const PI = Math.PI, { lg, rg, al, sek, kaari, polku, lumipallo } = M;

// ------------------------------------------------------------------ VALO: illan kulku (lineaarinen). ymp = joka suunnasta, yla = ylhäältä, sumu = kaukaisuuden väri
// taivas: ala (horisontti), keski, tyla (yläreuna); rajat ovat taivastason korkeuksia metreinä suhteutettuna (0..1 taivaan korkeudesta)
export const VALO = {
  rusko:   { ymp: ker(lin('#6F7FC0'), 0.62), yla: ker(lin('#F3B9BE'), 0.40), sumuV: ker(lin('#C99BB4'), 0.70), sumu: [0.0085, 26], ala: ker(lin('#F6A98C'), 1.0), keski: ker(lin('#B98BB8'), 0.70), tyla: ker(lin('#33488F'), 0.55), tahdet: 0.15 },
  sininen: { ymp: ker(lin('#4A66B0'), 0.58), yla: ker(lin('#8FB0F0'), 0.36), sumuV: ker(lin('#3F5FA8'), 0.62), sumu: [0.010, 24], ala: ker(lin('#7F93CE'), 0.70), keski: ker(lin('#35509A'), 0.58), tyla: ker(lin('#121F55'), 0.60), tahdet: 0.7 },
  yo:      { ymp: ker(lin('#33497F'), 0.52), yla: ker(lin('#7F9FDC'), 0.26), sumuV: ker(lin('#1D2E63'), 0.60), sumu: [0.012, 20], ala: ker(lin('#3E5596'), 0.55), keski: ker(lin('#1A2A60'), 0.58), tyla: ker(lin('#080F2C'), 0.70), tahdet: 1.0 },
  kuu:     { ymp: ker(lin('#3E588F'), 0.56), yla: ker(lin('#BBD2FF'), 0.52), sumuV: ker(lin('#3A5490'), 0.62), sumu: [0.011, 20], ala: ker(lin('#5F7DBE'), 0.62), keski: ker(lin('#22366F'), 0.62), tyla: ker(lin('#0A1236'), 0.72), tahdet: 0.8 },
  tuisku:  { ymp: ker(lin('#7C90B4'), 0.62), yla: ker(lin('#C4D3EA'), 0.34), sumuV: ker(lin('#8FA3C6'), 0.72), sumu: [0.050, 4], ala: ker(lin('#A6B6D2'), 0.72), keski: ker(lin('#7E92B8'), 0.64), tyla: ker(lin('#54688F'), 0.60), tahdet: 0 },
  punainen:{ ymp: ker(lin('#7A2A46'), 0.62), yla: ker(lin('#FF5A48'), 0.55), sumuV: ker(lin('#7C1A30'), 0.70), sumu: [0.012, 18], ala: ker(lin('#D8402F'), 0.80), keski: ker(lin('#6E1630'), 0.70), tyla: ker(lin('#1E0820'), 0.80), tahdet: 0.2 },
  vihrea:  { ymp: ker(lin('#2E6A62'), 0.60), yla: ker(lin('#7CF0B0'), 0.45), sumuV: ker(lin('#1F5A55'), 0.62), sumu: [0.012, 18], ala: ker(lin('#4FBE90'), 0.62), keski: ker(lin('#154A50'), 0.60), tyla: ker(lin('#07182A'), 0.75), tahdet: 0.3 },
};
export const sekoitaV = (a, b, k) => { const o = {}; for (const n of Object.keys(a)) o[n] = Array.isArray(a[n]) ? a[n].map((x, i) => x + (b[n][i] - x) * k) : a[n] + (b[n] - a[n]) * k; return o; };
export const LAMPPU = lin('#FFB45C'), KULTA = lin('#FFC766'), PUNA = lin('#FF4A3A'), VIHR = lin('#6CFFA0'), VALK = lin('#EAF1FF');
// raketin valo lumelle ja ilmaan: lisätään vain valoon, ei koko ruudun välähdystä
export const valaiseV = (V, vari, k) => ({ ...V, ymp: V.ymp.map((x, i) => x + 0.22 * k * vari[i]), yla: V.yla.map((x, i) => x + 0.55 * k * vari[i]), sumuV: V.sumuV.map((x, i) => x + 0.10 * k * vari[i]), keski: V.keski.map((x, i) => x + 0.05 * k * vari[i]) });
export const maailma = (V, maa, tasot, pisteet = [], linssi = [0, 0, 0, 0]) => ({ valo: { ymp: V.ymp, yla: V.yla, sumuV: V.sumuV, sumu: V.sumu, pisteet: pisteet.filter(Boolean).slice(0, 3) }, maa, tasot: tasot.flat(9).filter(Boolean), linssi });
export const piste = (x, y, z, vari, k, r) => ({ p: [x, y, z], v: ker(vari, k), r });   // pistevalo (enintään kolme kuvassa): lyhty, tuli, ikkunarivi

// ------------------------------------------------------------------ TAIVAS: z = etäisyys, y0 = horisontin korkeus, h = korkeus metreinä
export function taivas(V, z, y0, h, o = {}) {
  const w = o.w ?? h * 3.2, x = o.x ?? 0;
  return [
    { l: 'taivas', z: z + 0.5, ala: V.ala, keski: V.keski, yla: V.tyla, rajat: [y0 - 0.02 * h, y0 + 0.40 * h, y0 + 1.25 * h], lamppu: o.kajo ? [o.kajo.x, o.kajo.y, o.kajo.r, o.kajo.k] : [0, 0, 1, 0], lamppuV: o.kajo?.v || [1, 1, 1], tahdet: 0, revo: o.revo },
    (V.tahdet * (o.tahdet ?? 1)) > 0.01 && { l: 'kuva', kuva: kuva('tahtitaivas', 4096, 2048, tahtitaivas), x, y: y0, z: z + 0.4, w, h: w / 2, omavalo: 1, lisaava: true, savy: ker([0.9, 1.0, 1.25], 1.1 * V.tahdet * (o.tahdet ?? 1)), sumuK: 0, havi: [y0 + 0.02 * h, y0 + 0.40 * h, 0, 1] },
    o.otava && otava(o.otava.x, o.otava.y, z + 0.3, o.otava.w, o.otava.k ?? 1, o.otava.syttyy ?? 7),
    o.kuu && kuuTaso(o.kuu.x, o.kuu.y, z + 0.2, o.kuu.r, o.kuu.k ?? 1),
  ];
}
function tahtitaivas(c, w, h) { const R = rnd(31); for (let i = 0; i < 1500; i++) { const x = R() * w, y = h * (1 - Math.pow(R(), 0.8)), s = Math.pow(R(), 7), r = 0.9 + 4.2 * s, a = 0.35 + 0.65 * R(); const v = R() < 0.2 ? '#FFE9C8' : R() < 0.5 ? '#CFE0FF' : '#FFFFFF'; c.fillStyle = rg(c, x, y, 0, r * 3.2, [[0, al(v, a)], [0.22, al(v, a * 0.85)], [0.4, al(v, a * 0.18)], [1, al(v, 0)]]); c.beginPath(); c.arc(x, y, r * 3.2, 0, 2 * PI); c.fill(); } }
const OTAVA = [[0.02, 0.36], [0.19, 0.30], [0.33, 0.42], [0.50, 0.50], [0.56, 0.76], [0.86, 0.74], [0.90, 0.40]];   // kauhan varsi vasemmalta, seitsemän tähteä
export const otava = (x, y, z, w, k = 1, n = 7) => OTAVA.map(([a, b], i) => i < n && [{ l: 'kehra', x: x + (a - 0.5) * w, y: y - (b - 0.5) * w * 0.62, z, r: w * 0.040, v: [0.75 * k, 0.88 * k, 1.15 * k, k], pot: 3.2 }, { l: 'kehra', x: x + (a - 0.5) * w, y: y - (b - 0.5) * w * 0.62, z: z - 0.01, r: w * 0.013, v: [1.8 * k, 1.9 * k, 2.0 * k, k], pot: 0.8 }]);
export const kuuTaso = (x, y, z, r, k = 1) => [{ l: 'kehra', x, y, z, r: r * 9, v: [0.10 * k, 0.14 * k, 0.24 * k, 0.5 * k], pot: 2.2 }, { l: 'kehra', x, y, z: z - 0.01, r: r * 3, v: [0.22 * k, 0.27 * k, 0.38 * k, 0.5 * k], pot: 2.0 }, { l: 'kuva', kuva: kuva('kuu', 512, 512, kuuKuva), x, y: y - r, z: z - 0.02, w: 2 * r, h: 2 * r, omavalo: 1, savy: ker([1.25, 1.28, 1.32], k), alfa: Math.min(1, k * 1.5), sumuK: 0 }];
function kuuKuva(c, w, h) { c.fillStyle = rg(c, w * 0.5, h * 0.5, 0, w * 0.49, [[0, '#FFFDF4'], [0.8, '#F1F2EE'], [1, '#D6DDE8']]); c.beginPath(); c.arc(w / 2, h / 2, w * 0.485, 0, 2 * PI); c.fill(); c.save(); c.clip(); c.filter = 'blur(7px)'; for (const [x, y, r] of [[0.36, 0.34, 0.13], [0.52, 0.28, 0.08], [0.62, 0.46, 0.11], [0.38, 0.60, 0.09], [0.55, 0.68, 0.06]]) { c.fillStyle = 'rgba(168,182,204,0.55)'; c.beginPath(); c.ellipse(w * x, h * y, w * r, w * r * 0.8, 0.4, 0, 2 * PI); c.fill(); } c.filter = 'none'; c.restore(); }

// ------------------------------------------------------------------ KAUKAISUUS: vaarat ja metsänrannat läpinäkyvälle pohjalle (alareuna = ranta)
// o: {kerros 0 kaukana .. 3 lähellä, siemen, puut 0..1 (metsän korkeus), lumi 0..1}
export function vaarat(c, w, h, o = {}) {
  const R = rnd(o.siemen ?? 5), k = o.kerros ?? 1, V = ['#93A7D0', '#6F88BC', '#4C669C', '#324A7B'][k], ps = [[0, h]], n = 240, f = o.taajuus ?? 1, a = o.jyrkka ?? 0.30;
  for (let i = 0; i <= n; i++) { const x = i / n; ps.push([x * w, h * (0.62 - a * (0.5 * Math.sin(x * 5.1 * f + k * 2.3 + (o.siemen ?? 0)) + 0.32 * Math.sin(x * 11.7 * f + k) + 0.18 * Math.sin(x * 23 * f + 2)))]); } ps.push([w, h]);
  polku(c, ps); c.fillStyle = lg(c, 0, h * 0.25, 0, h, [[0, V], [1, sek(V, '#C8D6EE', 0.35)]]); c.fill();
  const kor = h * (o.puut ?? 0.14), tih = Math.round(w / (kor * 0.34)); for (let i = 0; i < tih; i++) { const x = (i + R()) / tih, j = Math.min(n - 1, Math.floor(x * n)), y = ps[j + 1][1] + h * 0.02, H = kor * (0.55 + 0.75 * R()), lv = H * 0.19; c.fillStyle = sek(V, '#14264C', 0.35 + 0.30 * R()); c.beginPath(); c.moveTo(x * w, y - H); c.lineTo(x * w + lv, y + 3); c.lineTo(x * w - lv, y + 3); c.fill(); if ((o.lumi ?? 1) > 0 && R() < 0.85) { c.fillStyle = al('#E8F0FC', 0.42 * (o.lumi ?? 1)); c.beginPath(); c.moveTo(x * w, y - H); c.lineTo(x * w - lv * 0.55, y - H * 0.42); c.lineTo(x * w - lv * 0.05, y - H * 0.55); c.fill(); } }
}
export const vaaraTaso = (nimi, x, y, z, w, h, o = {}) => ({ l: 'kuva', kuva: kuva('vaara_' + nimi, o.px ?? 4096, Math.round((o.px ?? 4096) * h / w), (c, a, b) => vaarat(c, a, b, o)), x, y, z, w, h, savy: o.savy, sumuK: o.sumuK ?? 1 });

// ------------------------------------------------------------------ PALIKAT: vanhojen kohtausten hyväksytyt piirrokset (kortti.js) tasoina. Mitat: h = korkeus metreinä, kuva on 2 kertaa leveämpi kuin puu
const mantyP = (siemen, V, pieni) => kuva(`mantyP${siemen}|${V.vari}|${V.valoVari}|${V.runko}|${pieni ? 1 : 0}`, 1400, 1400, (c, w, h) => { palikka('manty', c, { x: w / 2, y: h * 0.985, h: h * 0.80, siemen, vari: V.vari, valoVari: V.valoVari, runko: V.runko, valo: V.reuna ?? 0.05 }, V.valo); if (pieni) { const q = new OffscreenCanvas(w, h); q.getContext('2d').drawImage(c.canvas, 0, 0); for (const d of [-14, -7, 7, 14]) c.drawImage(q, d, 0); } if (V.lumi) { const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); m.drawImage(c.canvas, 0, 0); m.globalCompositeOperation = 'source-in'; m.fillStyle = V.lumi; m.fillRect(0, 0, w, h); m.globalCompositeOperation = 'destination-out'; m.drawImage(c.canvas, 0, h * (V.lumiP ?? 0.016)); c.drawImage(o, 0, 0); } });
export const manty2 = (siemen, x, y, z, h, V, o = {}) => ({ l: 'kuva', kuva: mantyP(siemen, V, o.pieni), x, y: y - 0.015 * h / 0.80, z, w: h / 0.80, h: h / 0.80, jaa: o.jaa, savy: o.savy, sumuK: o.sumuK ?? 1, peili: o.peili });

// ------------------------------------------------------------------ PUUT: kuusi (M.kuusi) ja mänty
export const kuusiTaso = (siemen, x, y, z, h, o = {}) => ({ l: 'kuva', kuva: kuva('kuusi' + siemen, 1100, 2000, (c, w, k) => M.kuusi(c, w, k, { siemen: siemen * 7, kapea: 0.36 + 0.03 * (siemen % 3) })), x, y: y - 0.02 * h, z, w: h * 0.55, h, til: 0.5, jaa: o.jaa, savy: o.savy, heil: o.heil });
export const mantyTaso = (siemen, x, y, z, h, o = {}) => ({ l: 'kuva', kuva: kuva('manty' + siemen, 1500, 2400, (c, w, k) => manty(c, w, k, { siemen })), x, y: y - 0.015 * h, z, w: h * 0.625, h, til: 0.4, jaa: o.jaa, savy: o.savy, peili: o.peili, heil: o.heil });
export function manty(c, w, h, o = {}) {   // vanha harjumänty: käyrä kilpikaarnainen runko, punertava yläosa, litteät neulaspilvet ja lumi niiden päällä
  const R = rnd((o.siemen ?? 1) * 13 + 5), s = o.siemen ?? 1, X = (v) => w * (0.5 + 0.055 * Math.sin(v * 3.1 + s) - 0.03 * Math.sin(s) + 0.05 * v * Math.cos(s * 2)), Y = (v) => h * (0.985 - 0.86 * v), L = (v) => w * (0.036 * Math.pow(1 - v, 0.55) + 0.007) * (1 + 0.9 * Math.exp(-v * 26));
  const oks = []; for (let i = 0; i < 15; i++) { const v = 0.52 + 0.46 * (i + 0.6 * R()) / 15, q = i % 2 ? 1 : -1, p = w * (0.225 * Math.sin(PI * Math.min(1, (v - 0.40) / 0.62)) + 0.05) * (0.7 + 0.5 * R()); oks.push([v, q, p, h * (0.012 + 0.05 * R()), R()]); }
  oks.push([0.44, s % 2 ? 1 : -1, w * 0.13, h * 0.012, 2]);   // kuollut tynkä
  const oksa = ([v, q, p, n, r]) => { const x = X(v), y = Y(v), ex = x + q * p, ey = y - n; c.strokeStyle = r > 1 ? '#5D5149' : lg(c, x, 0, ex, 0, [[0, '#A25F38'], [1, '#5E3A28']]); c.lineWidth = Math.max(2.5, L(v) * (r > 1 ? 0.4 : 0.62)); c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + q * p * 0.35, y + n * 0.35, x + q * p * 0.6, y - n * 0.2, ex, ey); c.stroke(); return [ex, ey]; };
  const pilvi = (x, y, a, b) => { for (let i = 0; i < 260; i++) { const u = R() * 2 * PI, d = Math.sqrt(R()), px = x + Math.cos(u) * a * d, py = y + Math.sin(u) * b * d, k = -PI / 2 + (px - x) / a * 1.0 + (R() - 0.5) * 1.1, ln = h * 0.013 * (0.7 + 0.7 * R()); c.strokeStyle = R() < 0.55 ? '#16332C' : sek('#24503F', '#4C7F5C', R() * (py < y ? 1 : 0.3)); c.lineWidth = w * 0.0021; c.beginPath(); c.moveTo(px, py); c.lineTo(px + Math.cos(k) * ln, py + Math.sin(k) * ln); c.stroke(); } for (let i = 0; i < 5; i++) { const u = (i + 0.5) / 5 * 2 - 1; lumipallo(c, x + u * a * 0.72, y - b * (0.72 - 0.35 * u * u), a * (0.20 + 0.10 * R()), b * (0.26 + 0.10 * R()), u * 0.25); } };
  const taka = oks.filter((o) => o[4] < 0.45), etu = oks.filter((o) => o[4] >= 0.45); const piirra = (l) => l.forEach((k) => { const [x, y] = oksa(k); if (k[4] <= 1) { pilvi(x, y, k[2] * 0.62 + w * 0.05, h * 0.024 + k[2] * 0.09); pilvi(x - k[1] * k[2] * 0.42, y + h * 0.004, k[2] * 0.36 + w * 0.03, h * 0.018 + k[2] * 0.06); } });
  piirra(taka); const va = [], oi = []; for (let i = 0; i <= 30; i++) { const v = i / 30; va.push([X(v) - L(v), Y(v)]); oi.unshift([X(v) + L(v), Y(v)]); }
  kaari(c, [...va, ...oi]); c.fillStyle = lg(c, 0, h, 0, h * 0.1, [[0, '#5B4A42'], [0.42, '#7C5B47'], [0.62, '#B2683C'], [1, '#C47A48']]); c.fill(); c.save(); c.clip();
  for (let i = 0; i < 420; i++) { const v = Math.pow(R(), 1.2) * 0.98, x = X(v) + (R() - 0.5) * 2 * L(v), y = Y(v); c.strokeStyle = al(R() < 0.6 ? '#2A1D19' : '#D9A98A', (v < 0.5 ? 0.42 : 0.18)); c.lineWidth = w * (0.0012 + 0.0022 * R()); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + (R() - 0.5) * L(v) * 0.5, y - h * 0.008, x + (R() - 0.5) * L(v) * 0.4, y - h * (0.010 + 0.014 * R())); c.stroke(); }
  c.fillStyle = lg(c, w * 0.45, 0, w * 0.57, 0, [[0, 'rgba(255,240,220,0.18)'], [0.5, 'rgba(0,0,0,0)'], [1, 'rgba(10,14,34,0.50)']]); c.fillRect(0, 0, w, h); c.restore();
  piirra(etu);
}

// ------------------------------------------------------------------ MAA: lumi ja jää ylhäältä. maaTaso: rect [x0,z0,x1,z1]
export const maaTaso = (nimi, rect, z, o = {}) => ({ l: 'maa', z, rect, kuva: kuva('maa_' + nimi, o.px ?? 4096, Math.min(4096, Math.round((o.px ?? 4096) * (rect[3] - rect[1]) / (rect[2] - rect[0]))), o.piirto || ((c, w, h) => M.maa(c, w, h, { siemen: o.siemen ?? 9, lisa: o.lisa }))), verkko: o.verkko || [80, 60], timantti: o.timantti ?? 0, sumuK: o.sumuK ?? 1, savy: o.savy });
export function jaa(c, w, h, o = {}) {   // järven jää: tummempi kiiltävä jää, tuulen piirtämät lumilaikut ja muutama vanha railo
  const R = rnd(o.siemen ?? 4); c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#B9CBE6'], [1, '#A9BFE0']]); c.fillRect(0, 0, w, h);
  for (let i = 0; i < 420; i++) { const x = R() * w, y = R() * h, r = w * (0.012 + 0.045 * R()); c.save(); c.translate(x, y); c.scale(3.4, 0.62); c.fillStyle = rg(c, 0, 0, 0, r, [[0, al(R() < 0.72 ? '#F4F8FF' : '#8FA9D2', 0.42)], [0.7, al('#EAF1FC', 0.22)], [1, al('#EAF1FC', 0)]]); c.beginPath(); c.arc(0, 0, r, 0, 2 * PI); c.fill(); c.restore(); }
  for (let i = 0; i < (o.railot ?? 0); i++) { let x = R() * w, y = R() * h, k = (R() - 0.5) * 0.7; c.strokeStyle = al('#6E8CBE', 0.45); c.lineWidth = 1 + 1.2 * R(); c.beginPath(); c.moveTo(x, y); for (let j = 0; j < 26; j++) { k += (R() - 0.5) * 0.35; x += Math.cos(k) * w * 0.018; y += Math.sin(k) * w * 0.010; c.lineTo(x, y); } c.stroke(); }
  (o.lisa || (() => {}))(c, w, h);
}
export const lumiTaso = (nimi, rect, z, o = {}) => maaTaso('lumi_' + nimi, rect, z, { timantti: 0.8, ...o, piirto: (c, w, h) => { M.maa(c, w, h, { siemen: o.siemen ?? 23, lisa: o.lisa }); c.globalCompositeOperation = 'destination-in'; const m = new OffscreenCanvas(w, h), x = m.getContext('2d'); x.filter = `blur(${Math.round(Math.min(w, h) * 0.055)}px)`; x.fillStyle = '#000'; x.beginPath(); x.roundRect(w * 0.12, h * 0.14, w * 0.76, h * 0.72, Math.min(w, h) * 0.2); x.fill(); c.drawImage(m, 0, 0); c.globalCompositeOperation = 'source-over'; } });   // tarkka lumipinta laajan maan päälle, reunat häipyvät
// VARJO: esineen oma siluetti maassa valosta poispäin. EI soikioita jalkojen alla (Niko, saannot 13b). taso = {l:'kuva', ...}; s = {dx, dz, k, vari, peh, maa, z (piirtojärjestys)}
export const varjot = (tasot, s) => (s ? [tasot].flat(9).filter((q) => q && q.l === 'kuva' && !q.lisaava && !q.kier && (q.h ?? 1) > 0).map((q) => ({ l: 'heitto', kuva: q.kuva, x: q.x, y: q.y, w: q.w, h: q.h ?? (q.w * q.kuva.h / q.kuva.w), ax: q.ax, peili: q.peili, pz: q.z, z: s.z ?? 100, maa: s.maa ?? 0, mk: s.mk, suunta: [s.dx, s.dz], v: [...(s.vari || [0.05, 0.05, 0.14]), s.k ?? 0.4], peh: s.peh, raja: s.raja, rajaP: s.rajaP })) : []);
// PEILAUS kirkkaaseen jäähän tai veteen: sama kuva ylösalaisin pinnan alla, haalistuu ja pehmenee
export const peilaus = (tasot, s = {}) => [tasot].flat(9).filter((q) => q && q.l === 'kuva' && !q.kier).map((q) => { const h = q.h ?? (q.w * q.kuva.h / q.kuva.w), m = s.maa ?? 0; return { ...q, jaa: false, y: 2 * m - q.y, h: -h, z: q.z, jz: s.jz ?? 95, jarj: -5, alfa: (q.alfa ?? 1) * (s.k ?? 0.3), til: 0, savy: s.savy || q.savy, havi: [m - (s.syvyys ?? 6), m - 0.02, 0, 1], sumuK: 0.6 }; });
export const valolaikka = (x, pz, w, d, z, vari, k) => ({ l: 'laikka', z, x, pz, w, d, v: [...vari, k], pot: 1.4, lisa: 1 });          // lampun tai tulen valo lumella
export const kinosTaso = (siemen, x, y, z, w, h, o = {}) => ({ l: 'kuva', kuva: kuva('kinos' + siemen, 1800, 420, (c, a, b) => M.kinos(c, a, b, { siemen })), x, y, z, w, h, jaa: true, savy: o.savy, havi: o.havi || [y + 0.02 * h, y + 0.42 * h, 0, 1] });
// jäljet: pisteet [[x,z],...] -> kuoppia; o.monet = leveä polku monista saappaista
export function jalkijono(ps, z, o = {}) { const out = [], vali = o.vali ?? 0.62; let mat = 0, seur = 0.2, p = 1; for (let i = 0; i + 1 < ps.length; i++) { const [x0, z0] = ps[i], [x1, z1] = ps[i + 1], L = Math.hypot(x1 - x0, z1 - z0); while (seur <= mat + L) { const u = (seur - mat) / L, dx = (x1 - x0) / L, dz = (z1 - z0) / L, l = (o.lev ?? 0.10) * p + (o.haja ?? 0) * (hash1(seur * 31.7 + (o.siemen ?? 0)) - 0.5); out.push({ l: 'laikka', z, x: x0 + (x1 - x0) * u - dz * l, pz: z0 + (z1 - z0) * u + dx * l, w: o.w ?? 0.42, d: o.d ?? 0.24, kier: Math.atan2(dz, dx), v: [0.03, 0.05, 0.13, o.k ?? 0.62], pot: 0.7 }); p = -p; seur += vali; } mat += L; } return out; }

// ------------------------------------------------------------------ TALOT (kolme neljännestä): MÖKKI = pimeä harmaa hirsimökki · JUHLATALO = keltainen puutalo, valaistut ikkunat
export const MOKKI = { w: 7.2 }; export const mokki = (x, y, z, o = {}) => [{ l: 'kuva', kuva: kuva('mokki', 2400, 2286, (c, w, h) => M.talo(c, w, h, { tila: 'autio' })), x, y: y - 0.150 * (o.w ?? 7.2), z, w: o.w ?? 7.2, til: 0.25, jaa: true, savy: o.savy }];
export const TALO_IKK = [[0.120, 0.560], [0.270, 0.560], [0.580, 0.560], [0.120, 0.395], [0.270, 0.395], [0.580, 0.395]], TALO_OVI = [0.425, 0.575, 0.075, 0.205];
export function juhlatalo(c, w, h, o = {}) {   // julkisivu suoraan, pääty lyhyenä oikealla; kaksi kerrosta, valkoiset nurkat, kuisti, lumikatto. o.valot 1 | 0
  const X = (v) => v * w, Y = (v) => v * h, R = rnd(8), K = '#E9B64A', KV = '#C48F31', VA = '#FBF3E2', valot = o.valot ?? 1;
  // pääty
  const pa = [[X(0.80), Y(0.33)], [X(0.875), Y(0.215)], [X(0.955), Y(0.345)], [X(0.955), Y(0.775)], [X(0.80), Y(0.79)]]; polku(c, pa); c.fillStyle = lg(c, X(0.80), 0, X(0.955), 0, [[0, '#B98A33'], [1, '#8E6826']]); c.fill(); c.save(); c.clip(); for (let i = 0; i < 24; i++) { c.fillStyle = al('#5C3F12', 0.35); c.fillRect(X(0.80 + 0.0066 * i), 0, X(0.0011), h); } c.restore();
  // etuseinä, pystylaudat ja sokkeli
  c.fillStyle = lg(c, 0, Y(0.33), 0, Y(0.79), [[0, KV], [0.16, K], [1, '#DDA73C']]); c.fillRect(X(0.06), Y(0.33), X(0.74), Y(0.46)); for (let i = 0; i < 74; i++) { c.fillStyle = al(i % 2 ? '#7E5A1C' : '#FFE3A0', i % 2 ? 0.30 : 0.16); c.fillRect(X(0.06 + 0.01 * i), Y(0.33), X(0.0016), Y(0.46)); }
  c.fillStyle = '#8E8A93'; polku(c, [[X(0.055), Y(0.785)], [X(0.80), Y(0.785)], [X(0.955), Y(0.772)], [X(0.955), Y(0.80)], [X(0.80), Y(0.815)], [X(0.055), Y(0.815)]]); c.fill();
  c.fillStyle = VA; for (const x of [0.055, 0.788]) c.fillRect(X(x), Y(0.33), X(0.016), Y(0.457)); c.fillRect(X(0.055), Y(0.545 - 0.0), X(0.749), Y(0.009)); c.fillRect(X(0.945), Y(0.345), X(0.010), Y(0.43));
  // ikkunat
  const ikk = (x, y, iw, ih) => { c.fillStyle = VA; c.fillRect(X(x - 0.010), Y(y - 0.012), X(iw + 0.020), Y(ih + 0.026)); c.fillRect(X(x - 0.016), Y(y - 0.021), X(iw + 0.032), Y(0.011)); c.fillStyle = valot ? lg(c, 0, Y(y), 0, Y(y + ih), [[0, '#FFE6A8'], [1, '#F2B05A']]) : lg(c, X(x), Y(y), X(x + iw), Y(y + ih), [[0, '#2A3A5E'], [1, '#0F182C']]); c.fillRect(X(x), Y(y), X(iw), Y(ih)); if (valot) { c.fillStyle = al('#FFF3D8', 0.16); for (const s of [0, 1]) { c.beginPath(); c.moveTo(X(x + s * iw), Y(y)); c.quadraticCurveTo(X(x + iw * (s ? 0.66 : 0.34)), Y(y + ih * 0.3), X(x + iw * (s ? 0.95 : 0.05)), Y(y + ih)); c.lineTo(X(x + s * iw), Y(y + ih)); c.fill(); } } c.fillStyle = VA; c.fillRect(X(x + iw / 2 - 0.0022), Y(y), X(0.0044), Y(ih)); c.fillRect(X(x), Y(y + ih * 0.36), X(iw), Y(0.005)); lumipallo(c, X(x + iw / 2), Y(y + ih + 0.012), X(iw * 0.62), Y(0.008)); };
  for (const [x, y] of TALO_IKK) ikk(x, y, 0.088, y > 0.5 ? 0.118 : 0.098); ikk(0.865, 0.575, 0.034, 0.11); ikk(0.862, 0.40, 0.030, 0.085); if (true) ikk(0.418, 0.395, 0.088, 0.098);
  // kuisti: portaat, pylväät, ovi, pieni katto
  const [dx, dy, dw, dh] = TALO_OVI; c.fillStyle = al('#2A1A08', 0.35); c.fillRect(X(dx - 0.062), Y(0.565), X(dw + 0.124), Y(0.22)); c.fillStyle = VA; c.fillRect(X(dx - 0.010), Y(dy - 0.012), X(dw + 0.020), Y(dh + 0.012)); c.fillStyle = lg(c, X(dx), 0, X(dx + dw), 0, [[0, '#2F6A72'], [1, '#1E4851']]); c.fillRect(X(dx), Y(dy), X(dw), Y(dh)); c.fillStyle = valot ? '#FFD98A' : '#16233C'; c.fillRect(X(dx + dw * 0.20), Y(dy + dh * 0.10), X(dw * 0.60), Y(dh * 0.36)); c.fillStyle = '#1E4851'; c.fillRect(X(dx + dw * 0.485), Y(dy + dh * 0.10), X(dw * 0.03), Y(dh * 0.36)); c.strokeStyle = al('#0E2B31', 0.8); c.lineWidth = w * 0.0018; c.strokeRect(X(dx + dw * 0.18), Y(dy + dh * 0.56), X(dw * 0.64), Y(dh * 0.34)); c.fillStyle = '#E7C268'; c.fillRect(X(dx + dw * 0.86), Y(dy + dh * 0.52), X(0.010), Y(0.0045));
  c.fillStyle = VA; for (const x of [dx - 0.064, dx + dw + 0.052]) c.fillRect(X(x), Y(0.548), X(0.012), Y(0.232)); for (const s of [0, 1]) for (let i = 0; i < 6; i++) c.fillRect(X((s ? dx + dw + 0.006 : dx - 0.056) + i * 0.0084), Y(0.70), X(0.0028), Y(0.08)); c.fillRect(X(dx - 0.058), Y(0.694), X(0.050), Y(0.008)); c.fillRect(X(dx + dw + 0.006), Y(0.694), X(0.050), Y(0.008));
  for (let i = 0; i < 4; i++) { const e = 0.016 + i * 0.010, y = 0.780 + i * 0.0155; c.fillStyle = lg(c, 0, Y(y), 0, Y(y + 0.0165), [[0, '#F1F5FC'], [0.35, '#D5E0F2'], [0.36, '#8D7152'], [1, '#4B3829']]); c.fillRect(X(dx - e), Y(y), X(dw + 2 * e), Y(0.0165)); }
  // katot ja lumi
  const lumi = (ps, y0, y1) => { kaari(c, ps); c.fillStyle = lg(c, 0, Y(y0), 0, Y(y1), [[0, '#F8FBFF'], [0.45, '#DDE7F6'], [0.85, '#B4C6E4'], [1, '#7F96C2']]); c.fill(); };
  c.fillStyle = al('#140C06', 0.45); c.fillRect(X(0.055), Y(0.335), X(0.75), Y(0.022)); lumi([[X(0.022), Y(0.345)], [X(0.075), Y(0.175)], [X(0.12), Y(0.142)], [X(0.45), Y(0.137)], [X(0.84), Y(0.146)], [X(0.878), Y(0.186)], [X(0.845), Y(0.262)], [X(0.822), Y(0.342)], [X(0.60), Y(0.352)], [X(0.30), Y(0.348)]], 0.13, 0.36); lumi([[X(0.862), Y(0.190)], [X(0.885), Y(0.186)], [X(0.985), Y(0.345)], [X(0.972), Y(0.362)], [X(0.955), Y(0.348)]], 0.18, 0.37);
  c.fillStyle = al('#140C06', 0.4); c.fillRect(X(dx - 0.066), Y(0.556), X(dw + 0.132), Y(0.012)); lumi([[X(dx - 0.080), Y(0.560)], [X(dx - 0.055), Y(0.512)], [X(dx + dw / 2), Y(0.496)], [X(dx + dw + 0.055), Y(0.512)], [X(dx + dw + 0.080), Y(0.560)], [X(dx + dw / 2), Y(0.566)]], 0.49, 0.57);
  for (const [x, y] of [[0.24, 0.10], [0.64, 0.105]]) { c.fillStyle = lg(c, X(x), 0, X(x + 0.045), 0, [[0, '#B77B62'], [1, '#7B4B3B']]); c.fillRect(X(x), Y(y - 0.05), X(0.045), Y(0.10)); c.fillStyle = '#8F5C49'; c.fillRect(X(x - 0.005), Y(y - 0.055), X(0.055), Y(0.013)); lumipallo(c, X(x + 0.0225), Y(y - 0.060), X(0.030), Y(0.013)); }
  for (let i = 0; i < 34; i++) { const x = 0.05 + 0.76 * R(), L = 0.008 + 0.034 * R() * R(); c.fillStyle = al('#DCEAFF', 0.75); c.beginPath(); c.moveTo(X(x - 0.0025), Y(0.350)); c.lineTo(X(x + 0.0025), Y(0.350)); c.lineTo(X(x), Y(0.350 + L)); c.fill(); }
  lumi([[X(0.01), Y(0.86)], [X(0.07), Y(0.79)], [X(0.25), Y(0.806)], [X(0.385), Y(0.80)], [X(0.41), Y(0.845)], [X(0.53), Y(0.845)], [X(0.555), Y(0.80)], [X(0.76), Y(0.80)], [X(0.95), Y(0.775)], [X(0.995), Y(0.85)], [X(0.9), Y(0.90)], [X(0.4), Y(0.905)]], 0.77, 0.90);
}
// talo maailmassa: x,y = maan taso talon edessä. valot 0..1: ikkunat hehkuvat, valo lumelle. Palauttaa tasot.
export function juhlataloTaso(x, y, z, o = {}) {
  const w = o.w ?? 12, k = o.valot ?? 1, y0 = y - 0.155 * w; const im = (v) => kuva('juhlatalo' + v, 2400, 2400, (c, a, b) => juhlatalo(c, a, b, { valot: v }));
  return [{ l: 'kuva', kuva: im(0), x, y: y0, z, w, h: w, til: 0.2, jaa: true, savy: o.savy }, k > 0.002 && { l: 'kuva', kuva: kuva('talohehku', 2400, 2400, taloHehku), x, y: y0, z: z - 0.01, w, h: w, omavalo: 1, savy: [1.55, 1.42, 1.25], alfa: k },
    k > 0.002 && [0, 1, 2].map((i) => ({ l: 'kehra', x: x + (TALO_IKK[i][0] + 0.044 - 0.5) * w, y: y0 + (1 - TALO_IKK[i][1] - 0.06) * w, z: z - 0.03, r: 0.17 * w, v: [...ker(LAMPPU, 0.30 * k), 0.30 * k], pot: 2.4 }))];
}
function taloHehku(c, w, h) { const o = new OffscreenCanvas(w, h), m = o.getContext('2d'); juhlatalo(m, w, h, { valot: 1 }); c.save(); c.beginPath(); for (const [x, y] of [...TALO_IKK, [0.418, 0.395]]) c.rect(x * w, y * h, 0.088 * w, (y > 0.5 ? 0.118 : 0.098) * h); c.rect(0.865 * w, 0.575 * h, 0.034 * w, 0.11 * h); c.rect(0.862 * w, 0.40 * h, 0.030 * w, 0.085 * h); const [dx, dy, dw, dh] = TALO_OVI; c.rect((dx + dw * 0.20) * w, (dy + dh * 0.10) * h, dw * 0.60 * w, dh * 0.36 * h); c.clip(); c.drawImage(o, 0, 0); c.restore(); }

// ------------------------------------------------------------------ TULET: ulkotuli (lumeen painettu ulkoroihu), liekki elää ajan t mukaan
export const ulkotuli = (nimi, x, y, z, h, t, k = 1) => [{ l: 'kuva', kuva: kuva('roihu', 200, 260, roihu), x, y: y - 0.02, z: z + 0.001, w: 0.62 * h, h: 0.80 * h, til: 0.2 }, liekki(nimi, x, y + 0.55 * h, z, h, t, k), { l: 'kehra', x, y: y + 1.0 * h, z: z - 0.02, r: 3.4 * h, v: [...ker(LAMPPU, 0.5 * k), 0.5 * k], pot: 2.6 }];
export const liekki = (nimi, x, y, z, h, t, k = 1) => ({ l: 'kuva', kuva: elava('liekki_' + nimi, 160, 280, Math.round(t * 30), (c, w, q) => { const s = (f, p) => Math.sin(t * f + p + nimi.length * 1.7 + nimi.charCodeAt(nimi.length - 1)); for (const [m, v, a] of [[1, '#FF8A2A', 0.85], [0.74, '#FFC24E', 0.95], [0.42, '#FFF6CE', 1]]) { const H = q * 0.88 * m * (0.92 + 0.10 * s(9.1, 0)), W = w * 0.33 * m, X = w / 2, Y = q * 0.96, d = w * 0.10 * s(6.3, 1) * m; c.fillStyle = al(v, a); c.beginPath(); c.moveTo(X, Y); c.bezierCurveTo(X - W * 1.5, Y - H * 0.25, X - W * 0.5 + d, Y - H * 0.55, X + d * 1.6, Y - H); c.bezierCurveTo(X + W * 0.7 + d, Y - H * 0.55, X + W * 1.5, Y - H * 0.22, X, Y); c.fill(); } }), x, y, z, w: 0.57 * h, h, omavalo: 1, savy: ker([1.8, 1.5, 1.2], k), alfa: Math.min(1, k * 1.4) });
// NUOTIO: ristikkäin ladotut halot maassa (takimmaiset liekkien takana, etummaiset edessä), liekit halkojen välistä ja hehku. y = maan pinta, k 0..1, o.koko (1 = 1,5 m leveä)
function halot(c, w, h, parit) { c.lineCap = 'round'; for (const [ax, ay, bx, by] of parit) { c.strokeStyle = '#2A1A18'; c.lineWidth = h * 0.21; c.beginPath(); c.moveTo(w * ax, h * ay); c.lineTo(w * bx, h * by); c.stroke(); c.strokeStyle = '#5A3A2E'; c.lineWidth = h * 0.14; c.stroke(); c.strokeStyle = 'rgba(255,150,60,0.55)'; c.lineWidth = h * 0.035; c.beginPath(); c.moveTo(w * (ax * 0.8 + bx * 0.2), h * (ay * 0.8 + by * 0.2) - h * 0.04); c.lineTo(w * (ax * 0.2 + bx * 0.8), h * (ay * 0.2 + by * 0.8) - h * 0.04); c.stroke(); for (const [x, y] of [[ax, ay], [bx, by]]) { c.fillStyle = '#B98A64'; c.beginPath(); c.arc(w * x, h * y, h * 0.072, 0, 2 * PI); c.fill(); } } }
export function nuotio(x, y, z, k, t, o = {}) {
  if (k < 0.01) return []; const s = o.koko ?? 1, w = 1.5 * s, h = 0.50 * s, n = 'nuotio' + Math.round(x * 10), lep = 0.9 + 0.1 * Math.sin(t * 7.3) * Math.sin(t * 2.9 + 1);
  const puut = (nimi, parit, dz) => ({ l: 'kuva', kuva: kuva(nimi, 600, 200, (c, a, b) => halot(c, a, b, parit)), x, y: y - 0.04 * s, z: z + dz, w, h, sumuK: 0, omavalo: 0.55 });
  return [{ l: 'kehra', x, y: y + 0.45 * s, z: z + 0.03, r: 1.3 * s, v: [...ker(LAMPPU, 0.55 * k * lep), 0.55 * k], pot: 2.4 },
    puut('nuotio_taka', [[0.10, 0.82, 0.68, 0.34], [0.90, 0.82, 0.32, 0.34], [0.22, 0.52, 0.80, 0.56]], 0.02),
    liekki(n + 'a', x - 0.14 * s, y + 0.06 * s, z, 1.45 * s, t, k), liekki(n + 'b', x + 0.22 * s, y + 0.05 * s, z - 0.005, 1.05 * s, t + 3.1, k), liekki(n + 'c', x - 0.34 * s, y + 0.04 * s, z - 0.008, 0.70 * s, t + 1.7, k),
    puut('nuotio_etu', [[0.05, 0.78, 0.52, 0.86], [0.95, 0.76, 0.47, 0.88]], -0.02)];
}
function roihu(c, w, h) { c.fillStyle = lg(c, w * 0.2, 0, w * 0.8, 0, [[0, '#5C5F68'], [0.4, '#A2A6B0'], [1, '#3A3D46']]); c.beginPath(); c.moveTo(w * 0.22, h * 0.30); c.lineTo(w * 0.78, h * 0.30); c.lineTo(w * 0.70, h); c.lineTo(w * 0.30, h); c.fill(); c.fillStyle = '#FFCE7A'; c.beginPath(); c.ellipse(w * 0.5, h * 0.30, w * 0.28, h * 0.05, 0, 0, 2 * PI); c.fill(); lumipallo(c, w * 0.5, h * 0.97, w * 0.42, h * 0.09); }

// ------------------------------------------------------------------ RAKETTI: d = sekuntia puhkeamisesta (d < 0 nousee; nousu kestää o.nousu s). r = säde metreinä. Palauttaa tasot; valo lumelle raketinValo(d)
export function raketti(nimi, x, y, z, r, d, vari = KULTA, o = {}) {
  const ns = o.nousu ?? 1.2, y0 = o.y0 ?? y - 5 * r, out = []; if (d < -ns || d > 4.5) return out;
  if (d < 0) { const u = 1 + d / ns, e = 1 - (1 - u) * (1 - u), yy = y0 + (y - y0) * e; out.push({ l: 'kehra', x, y: yy - 0.35 * r, z, r: 0.030 * r, ry: 0.40 * r, v: [...ker(vari, 1.6), 1], pot: 1.0 }, { l: 'kehra', x, y: yy, z: z - 0.01, r: 0.10 * r, v: [...ker(vari, 2.5), 1], pot: 1.4 }); return out; }
  const S = o.siemen ?? 1, n = o.n ?? 54, k = elava('raketti_' + nimi, 1024, 1024, Math.round(d * 60), (c, w) => { const R = rnd(S * 17 + 3), C = w / 2, u = 1 - Math.exp(-d / 0.42), pu = 0.10 * d * d; c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) { const a = 2 * PI * (i + 0.5 * R()) / n, v = 0.52 + 0.48 * Math.sqrt(R()), elo = 1.5 + 1.4 * R(), hi = Math.max(0, 1 - d / elo); if (hi <= 0) { R(); continue; } const pt = (q) => { const uu = 1 - Math.exp(-q / 0.42); return [C + Math.cos(a) * v * uu * C * 0.93, C + Math.sin(a) * v * uu * C * 0.93 + 0.10 * q * q * C]; }; const hanta = 0.10 + 0.28 * d / (1 + d), m = 9; for (let j = 0; j < m; j++) { const q0 = Math.max(0, d - hanta * (j + 1) / m), q1 = Math.max(0, d - hanta * j / m), [xa, ya] = pt(q0), [xb, yb] = pt(q1), f = (1 - j / m); c.strokeStyle = `rgba(255,255,255,${(0.75 * f * f * Math.pow(hi, 0.7)).toFixed(3)})`; c.lineWidth = (o.paksu ?? 3.4) * (0.45 + 0.55 * f) * (0.5 + 0.5 * hi); c.lineCap = 'round'; c.beginPath(); c.moveTo(xa, ya); c.lineTo(xb, yb); c.stroke(); } const [hx, hy] = pt(d), tw = 0.55 + 0.45 * Math.sin(d * 34 + i * 2.4); c.fillStyle = rg(c, hx, hy, 0, 11, [[0, `rgba(255,255,255,${hi * tw})`], [0.35, `rgba(255,255,255,${0.5 * hi * tw})`], [1, 'rgba(255,255,255,0)']]); c.beginPath(); c.arc(hx, hy, 11, 0, 2 * PI); c.fill(); } });
  const h = raketinValo(d); out.push({ l: 'kehra', x, y, z: z + 0.02, r: 1.9 * r, v: [...ker(vari, 0.55 * h), 0.55 * h], pot: 2.4 }, { l: 'kuva', kuva: k, x, y: y - r, z, w: 2 * r, h: 2 * r, omavalo: 1, lisaava: true, savy: vari.map((q) => q * 1.5 + 0.22), sumuK: 0 }, { l: 'kehra', x, y, z: z - 0.01, r: 0.7 * r, v: [...ker(vari, 0.9 * Math.exp(-d / 0.16)).map((q) => q + 0.5 * Math.exp(-d / 0.10)), Math.exp(-d / 0.16)], pot: 2 });
  return out;
}
export const raketinValo = (d) => (d <= 0 ? 0 : Math.min(1, d / 0.05) * (0.45 * Math.exp(-d / 0.35) + 0.55 * Math.exp(-d / 1.6)));

// ------------------------------------------------------------------ KULLERVO: kuva 1700 x 1500 px, 1,8 m = 1120 px. Palauttaa {tasot, suu, E, T, paa} (paikat maailmassa metreinä)
// PÄÄN KEHYS: sama 3D-muunnos, jolla keho.js piirtää pään (rigin hahmo.js T), ankkurina piirretyn suun paikka q.suuKuva. (x, y, z) pään mallissa
// (y -1 päälaki .. +1 leuka, z kasvojen eteen; yksikkö = puoli päänmittaa) -> [canvas x, canvas y, syvyys]. selin: rigin kuvatason pää.
function paaKehys(q, su, o, X0, Y0) {
  const a = q.a, D = PI / 180, c = clamp(o.alhaalta || 0, 0, 0.8), koko = q.Hpx / (1 + (c * Math.max(q.N[1], -1)) / 7.5);
  if (a.selin > 0.5) { const Hc = [q.N[0] + 0.62 * q.hu[0], q.N[1] + 0.62 * q.hu[1]]; const T = (x, y, z) => [X0 + su * (Hc[0] + 0.5 * z * q.hf[0] - 0.5 * y * q.hu[0]) * q.Hpx, Y0 - (Hc[1] + 0.5 * z * q.hf[1] - 0.5 * y * q.hu[1]) * q.Hpx, 0]; T.nz = (x, z) => -x * su; return T; }
  const il = typeof a.ilme === 'string' ? ILMEET[a.ilme] : a.ilme, th = clamp(su * a.kaanto, -1, 1) * PI / 2, ct = Math.cos(th), st = Math.sin(th);
  const ph = -clamp((a.paa - a.kaula) * D * 2, -0.8, 1.3) * 0.5 + clamp(il?.leuanTyonto || 0, 0, 1) * 0.12, cp = Math.cos(ph), sp = Math.sin(ph);
  const ro = su * (a.kaula + a.kallistus) * D, cr = Math.cos(ro), sr = Math.sin(ro), u = koko / 2;
  const R = (x, y, z) => { const X = x * ct + z * st, Z = -x * st + z * ct, Y = y - 0.6, Y2 = Y * cp - Z * sp + 0.6, dy = Y2 - 1.9; return [(X * cr - dy * sr) * u, ((X * sr + dy * cr) + 1.9) * u, Y * sp + Z * cp]; };
  const m = R(0, 0.64, 0.6), px = q.suuKuva[0] - m[0], py = q.suuKuva[1] - m[1];
  const T = (x, y, z) => { const p = R(x, y, z); return [px + p[0], py + p[1], p[2]]; };
  T.nz = (x, z) => -x * st + z * ct;
  return T;
}
const LAMPPU_Y = -0.46, LAMPPU_Z = 0.70;
// OTSALAMPPU: nauha kiertää pään (otsalta ohimon yli takaraivolle, näkyvä puoli), kotelo ja linssi otsalla
function otsalamppu(c, T, H, valo) {
  const rengas = (f) => [Math.sin(f) * 0.69, LAMPPU_Y + 0.22 * (1 - Math.cos(f)) / 2, Math.cos(f) * (Math.cos(f) > 0 ? LAMPPU_Z : 0.90)];
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = '#20283C'; c.lineWidth = 0.085 * H; c.beginPath(); let auki = false;
  for (let i = 0; i <= 72; i++) { const f = -PI + 2 * PI * i / 72, [x, y, z] = rengas(f); if (T.nz(Math.sin(f), Math.cos(f)) < -0.12) { auki = false; continue; } const p = T(x, y, z); auki ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); auki = true; }
  c.stroke();
  const kulmat = []; for (const x of [-0.17, 0.17]) for (const y of [-0.14, 0.14]) for (const z of [-0.02, 0.17]) kulmat.push(T(x, LAMPPU_Y + y, LAMPPU_Z + z));
  c.fillStyle = c.strokeStyle = '#4A5674'; c.lineWidth = 0.035 * H; c.beginPath(); kuori(kulmat).forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = c.strokeStyle = valo > 0.02 ? `rgba(255,244,205,${0.5 + 0.5 * valo})` : '#7C86A0'; c.lineWidth = 0.025 * H; c.beginPath();
  for (let i = 0; i < 16; i++) { const f = 2 * PI * i / 16, p = T(0.11 * Math.cos(f), LAMPPU_Y + 0.11 * Math.sin(f), LAMPPU_Z + 0.19); i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); }
  c.closePath(); c.fill(); c.stroke(); c.restore();
}
function kuori(ps) { const a = [...ps].sort((p, q) => p[0] - q[0] || p[1] - q[1]), x = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), puoli = (l) => { const h = []; for (const p of l) { while (h.length > 1 && x(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; }; return [...puoli(a), ...puoli([...a].reverse())]; }
const HK = { w: 1700, h: 1500, jalat: 1330, kork: 1120 }, paikatM = new Map();
// o.leikkaa [[x0, y0, x1, y1], ...] metreinä jaloista: tämä osa hänestä jää pinnan taakse (laiturin kansi, kinos, kynnys)
// o.iso {k, x, y}: lähikuva tarkkana: kuvan keskikohta (x, y) metreinä jaloista, k = suurennos (3 = kasvot ja kädet terävinä); muut mitat ennallaan
export function kullervo(nimi, tr, o) {   // o: {x, y, z, asento, suunta 1|-1, tuuli, pit, taakse(ctx,HK), paalle(ctx,HK), savy, kier, varjo (z-järjestys), pyora: true jos asento sisältää pyörän, talvi 1 = huivi}
  const zi = o.iso?.k ?? 1, s = o.pit ?? 1.8, pm = s / HK.kork / zi, X0 = o.iso ? HK.w / 2 - o.iso.x / pm : HK.w / 2, Y0 = o.iso ? HK.h / 2 + o.iso.y / pm : HK.jalat, av = tr + '|' + (o.avain ?? ''), n = 'kull_' + nimi, su = o.suunta ?? 1;
  const k = elava(n, HK.w, HK.h, av, (c) => { o.taakse?.(c, HK); const q = piirraKeho(c, { x: X0, y: Y0, korkeus: HK.kork * zi, asento: { ...o.asento, istuinLaji: o.asento.istuinLaji === undefined || o.asento.istuin ? 'ei' : o.asento.istuinLaji }, suunta: su, tuuli: o.tuuli ?? 0, talvi: o.talvi ?? 1, maa: false, alhaalta: o.alhaalta || 0, korttiKuva: o.korttiKuva, puhKuva: o.puhKuva }); paikatM.set(n, q); o.paalle?.(c, HK, q); asu(c, HK, q, o, X0, Y0, HK.kork * zi / 7.5, su, tr); for (const [ax, ay, bx, by] of o.leikkaa || []) c.clearRect(X0 + ax / pm, Y0 - by / pm, (bx - ax) / pm, (by - ay) / pm); });
  const q = paikatM.get(n), P = (p) => p && [o.x + (p[0] - X0) * pm, o.y + (Y0 - p[1]) * pm, o.z];
  const tasot = [{ l: 'kuva', kuva: k, x: o.x + (HK.w / 2 - X0) * pm, y: o.y - (HK.h - Y0) * pm, z: o.z, w: HK.w * pm, h: HK.h * pm, til: o.til ?? 0.55, jaa: true, savy: o.savy, alfa: o.alfa, kier: o.kier, kesk: o.kesk || [o.x, o.y], sumuK: o.sumuK, omavalo: o.omavalo ?? 0.10 }];
  const G = (p) => [o.x + su * p[0] * s / 7.5, o.y + p[1] * s / 7.5, o.z], otsa = paaKehys(q, su, o, X0, Y0)(0, LAMPPU_Y, LAMPPU_Z + 0.2), suu = P(q.suuKuva);
  return { tasot, suu: suu && [...suu, tr], E: P(q.otteet?.E), T: P(q.otteet?.T), otsa: P(otsa), katse: Math.atan2(q.hf[1], su * q.hf[0]), nilkka: G(q.AE), rig: q, G, pm };
}
// JUHLIJA: musta siluetti rigistä, jalat maassa (y = 0). o: {h pituus m, suunta 1|-1, asento, m 0..2 käsivarsien muunnos, alfa}. Sama kuva kelpaa heittovarjoon.
const SEIS = { ...ASENNOT.tuulessa, tuuliEdesta: 0, kE: 0.35, kT: 0.35, jE: [0.30, 0.28, 0], jT: [-0.34, 0.28, 0], ly: 4.03, s1: 0, s2: 3, kaula: 6, paa: 0, helmaTuuli: 0.6 };
const JKADET = [{ vE: [-22, 58, 0], vT: [-20, 56, 0] }, { vE: [2, 8, 4], vT: [-4, 8, 4], paa: 4 }, { vE: [38, 102, 0], vT: [-3, 10, 4], paa: -3 }];   // kädet taskuissa, sivuilla, muki koholla
export function juhlija(nimi, x, z, o = {}) {
  const H = o.h ?? 1.72, su = o.suunta ?? 1, W = 520, Hk = 1000, kork = 940, jalat = 996, h = H * Hk / kork;
  const k = kuva('juhlija_' + nimi, W, Hk, (c) => { const q = piirraKeho(c, { x: W / 2, y: jalat, korkeus: kork, asento: { ...(o.asento || SEIS), ...JKADET[o.m ?? 0] }, suunta: su, siluetti: '#05060B', reppu: false, maa: false, talvi: 0 }); juhlaAsu(c, q, su, W / 2, jalat, o.pipo ?? nimi.charCodeAt(nimi.length - 1) % 2 === 0, (o.m ?? 0) === 2); });
  return { l: 'kuva', kuva: k, x, y: 0, z, w: h * W / Hk, h, alfa: o.alfa, sumuK: 0, omavalo: 0 };
}
// talvitakin helma reiden puoliväliin, pipo ja muki siluetin päälle samalla mustalla
function juhlaAsu(c, q, su, X0, Y0, pipo, muki) {
  const H = q.Hpx, P = (p, dx = 0) => [X0 + (su * p[0] + dx) * H, Y0 - p[1] * H], puoli = (A, B) => [A[0] + 0.55 * (B[0] - A[0]), A[1] + 0.55 * (B[1] - A[1])];
  c.fillStyle = '#05060B'; c.beginPath(); kuori([P(q.P1, -0.55), P(q.P1, 0.55), P(q.HE, -0.66), P(q.HE, 0.66), P(puoli(q.HE, q.KE), -0.52), P(puoli(q.HE, q.KE), 0.52), P(puoli(q.HT, q.KT), -0.52), P(puoli(q.HT, q.KT), 0.52)]).forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.closePath(); c.fill();
  if (pipo) { const T = paaKehys(q, su, {}, X0, Y0), ps = []; for (let i = 0; i < 16; i++) { const f = 2 * PI * i / 16; for (const [y, r] of [[-0.20, 1.30], [-0.48, 1.32], [-0.56, 1.14], [-1.12, 0.98], [-1.55, 0.42]]) ps.push(T(Math.sin(f) * 0.76 * r, y, Math.cos(f) * (Math.cos(f) > 0 ? 0.74 : 0.96) * r)); } c.beginPath(); kuori(ps).forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); c.fill(); }
  if (muki) { const [mx, my] = q.otteet.E; c.fillRect(mx - 0.15 * H, my - 0.34 * H, 0.32 * H, 0.42 * H); c.strokeStyle = '#05060B'; c.lineWidth = 0.07 * H; c.beginPath(); c.arc(mx + su * 0.19 * H, my - 0.14 * H, 0.10 * H, 0, 2 * PI); c.stroke(); }
}
// ASU: matkan jäljet hänessä. o.kuura 0..1 (lumi ja kuura yläpinnoilla: tukka, hartiat, reppu, polvet), o.marka 0..1 (lähijalan sukka ja lahje tummuvat), o.jaassa 0..1 (sama jalka valkoisessa kuurassa),
// o.lamppu 0..1 (otsalamppu päässä; 0.001 = päässä mutta pimeä)
function asu(c, HK, q, o, X0, Y0, H, su, tr) {
  const p = (a) => [X0 + su * a[0] * H, Y0 - a[1] * H];
  if (o.marka > 0 || o.jaassa > 0) { const a = p(q.AE), k = p(q.KE), m = [a[0] + (k[0] - a[0]) * 0.80, a[1] + (k[1] - a[1]) * 0.80], y = [a[0] + (a[0] - k[0]) * 0.22, a[1] + (a[1] - k[1]) * 0.22]; c.save(); c.globalCompositeOperation = 'source-atop'; c.lineCap = 'butt'; if (o.marka > 0) { c.strokeStyle = `rgba(6,10,26,${0.55 * o.marka})`; c.lineWidth = 0.62 * H; c.beginPath(); c.moveTo(...m); c.lineTo(...y); c.stroke(); } if (o.jaassa > 0) { const R = rnd(5); for (let i = 0; i < 90; i++) { const u = R(), d = (R() - 0.5) * 0.55 * H; c.fillStyle = `rgba(236,244,255,${(0.25 + 0.6 * R()) * o.jaassa})`; const n = [-(k[1] - a[1]), k[0] - a[0]], l = Math.hypot(...n) || 1; c.beginPath(); c.arc(y[0] + (m[0] - y[0]) * u + n[0] / l * d, y[1] + (m[1] - y[1]) * u + n[1] / l * d, H * (0.012 + 0.035 * R()), 0, 2 * PI); c.fill(); } } c.restore(); }
  if (o.kuura > 0.01) { const w = c.canvas.width, h = c.canvas.height, m = new OffscreenCanvas(w, h), x = m.getContext('2d'), d = (0.05 + 0.13 * o.kuura) * H; x.drawImage(c.canvas, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = '#F3F7FF'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'destination-out'; for (const [dx, k] of [[0, 1], [0.045, 0.72], [-0.045, 0.82]]) x.drawImage(c.canvas, dx * H, d * k); c.save(); c.globalAlpha = Math.min(1, 0.55 + 0.45 * o.kuura); c.drawImage(m, 0, 0); c.restore(); }
  if (o.lamppu !== undefined) otsalamppu(c, paaKehys(q, su, o, X0, Y0), H, o.lamppu);
}
// KEILA otsalampusta: kohta = k.otsa, kulma radiaaneina (0 = oikealle, + ylös), pit metreinä, k 0..1. Palauttaa {tasot, pisteet}: pisteet valaisevat rungot ja lumen (enintään kolme)
export function keila(kohta, kulma, pit, k = 1, o = {}) {
  if (k < 0.01) return { tasot: [], pisteet: [] }; const [x, y, z] = kohta, V = lin('#FFE2A6'), h = pit * (o.lev ?? 0.42), ku = kuva('keila', 1024, 512, (c, w, H) => { const im = c.createImageData(w, H); for (let j = 0; j < H; j++) for (let i = 0; i < w; i++) { const u = i / w, vv = (j / H - 0.5) * 2, a = Math.abs(vv) / (0.04 + 0.92 * u); const f = Math.max(0, 1 - a * a) ** 1.3 * (1 - u) ** 1.25 * (0.25 + 0.75 * Math.min(1, 0.10 / (u + 0.03))); const q = 4 * (j * w + i); im.data[q] = 255; im.data[q + 1] = 236; im.data[q + 2] = 190; im.data[q + 3] = 255 * Math.min(1, f); } c.putImageData(im, 0, 0); });
  const T = (d) => [x + Math.cos(kulma) * d, y + Math.sin(kulma) * d, z];
  return { tasot: [{ l: 'kuva', kuva: ku, x: x + pit / 2, y: y - h / 2, z: z - 0.02, w: pit, h, kier: kulma, kesk: [x, y], omavalo: 1, lisaava: true, savy: ker([1, 0.90, 0.66], 0.62 * k), sumuK: 0, jarj: 6 }, { l: 'kehra', x, y, z: z - 0.03, r: 0.30, v: [...ker(V, 1.3 * k), k], pot: 2.6, jarj: 7 }], pisteet: [[0.16, 0.9, 1.0], [0.42, 1.5, 1.9], [0.78, 1.3, 2.6]].map(([u, a, r]) => { const p = T(pit * u); return { p: [p[0], p[1], p[2] - 0.4], v: ker(V, a * k * (o.valo ?? 1)), r }; }) };
}
// JÄLJET: saappaan jälki lumessa omana kuvanaan (antura, korko, reunan valo). jaljet(x0, x1, z, {vali, z (järjestys), mk, alfa}) askel askeleelta x0:sta x1:een; polku kahdessa suunnassa: jaljetPolku([[x,z],...])
const jalkiKuva = () => kuva('saapas', 240, 110, (c, w, h) => { c.fillStyle = '#6E7FB4'; c.beginPath(); c.moveTo(w * 0.05, h * 0.5); c.bezierCurveTo(w * 0.05, h * 0.12, w * 0.30, h * 0.16, w * 0.42, h * 0.24); c.bezierCurveTo(w * 0.62, h * 0.06, w * 0.96, h * 0.10, w * 0.96, h * 0.5); c.bezierCurveTo(w * 0.96, h * 0.90, w * 0.62, h * 0.94, w * 0.42, h * 0.76); c.bezierCurveTo(w * 0.30, h * 0.84, w * 0.05, h * 0.88, w * 0.05, h * 0.5); c.fill(); c.save(); c.clip(); c.fillStyle = '#8FA0CC'; c.fillRect(w * 0.34, 0, w * 0.055, h); for (let i = 0; i < 5; i++) c.fillRect(w * (0.50 + 0.085 * i), 0, w * 0.018, h); c.restore(); c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 5; c.beginPath(); c.moveTo(w * 0.08, h * 0.80); c.bezierCurveTo(w * 0.30, h * 0.94, w * 0.42, h * 0.80, w * 0.62, h * 0.95); c.bezierCurveTo(w * 0.80, h * 0.98, w * 0.95, h * 0.85, w * 0.985, h * 0.62); c.stroke(); });
export function jaljetPolku(ps, o = {}) { const out = [], vali = o.vali ?? 0.66; let mat = 0, seur = o.alku ?? 0.2, p = 1; for (let i = 0; i + 1 < ps.length; i++) { const [x0, z0] = ps[i], [x1, z1] = ps[i + 1], L = Math.hypot(x1 - x0, z1 - z0); if (L < 1e-6) continue; const dx = (x1 - x0) / L, dz = (z1 - z0) / L; while (seur <= mat + L) { const u = seur - mat, l = (o.lev ?? 0.085) * p + (o.haja ?? 0) * (hash1(seur * 31.7 + (o.siemen ?? 0)) - 0.5); if (!o.raja || o.raja(x0 + dx * u, z0 + dz * u)) out.push({ l: 'leima', kuva: jalkiKuva(), z: o.z ?? 90, x: x0 + dx * u - dz * l, pz: z0 + dz * u + dx * l, w: o.w ?? 0.33, d: o.d ?? 0.15, kier: Math.atan2(dz, dx) + 0.10 * p, mk: o.mk, vari: o.vari, alfa: o.alfa ?? 0.8 }); p = -p; seur += vali; } mat += L; } return out; }
export const jaljet = (x0, x1, z, o = {}) => (Math.abs(x1 - x0) < 0.3 ? [] : jaljetPolku([[x0, z], [x1, z]], o));
// PYÖRÄNURA: kapea painanne lumessa x0 -> x1 (molemmat renkaat samaa uraa)
export function ura(x0, x1, z, o = {}) { const n = Math.ceil(Math.abs(x1 - x0) / 4), out = []; const k = kuva('ura', 1024, 48, (c, w, h) => { const g = lg(c, 0, 0, 0, h, [[0, 'rgba(255,255,255,0)'], [0.18, 'rgba(255,255,255,0.8)'], [0.30, '#7C8DBE'], [0.62, '#8D9DCB'], [0.75, 'rgba(255,255,255,0.7)'], [1, 'rgba(255,255,255,0)']]); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(80,95,150,0.5)'; for (let i = 0; i < w; i += 14) c.fillRect(i, h * 0.32, 6, h * 0.28); }); for (let i = 0; i < n; i++) { const a = x0 + (x1 - x0) * i / n, b = x0 + (x1 - x0) * (i + 1) / n; out.push({ l: 'leima', kuva: k, z: o.z ?? 90.5, x: (a + b) / 2, pz: z + (o.mutka ? o.mutka((a + b) / 2) : 0), w: Math.abs(b - a) * 1.01, d: o.d ?? 0.11, mk: o.mk, vari: o.vari, alfa: o.alfa ?? 0.8 }); } return out; }

// MATKA: nopeuskäyrästä paikka. avaimet [[t, m/s], ...] (suora väli); palauttaa {x(t), v(t)}: polkimet, askeleet, etuala ja lumipöly lasketaan samasta matkasta
export function matka(av, x0 = 0) { const X = [x0]; for (let i = 1; i < av.length; i++) X.push(X[i - 1] + (av[i][0] - av[i - 1][0]) * (av[i][1] + av[i - 1][1]) / 2); const et = (t) => { let i = 0; while (i < av.length - 2 && t >= av[i + 1][0]) i++; return i; }; return { v: (t) => { if (t <= av[0][0]) return av[0][1]; if (t >= av[av.length - 1][0]) return av[av.length - 1][1]; const i = et(t), u = (t - av[i][0]) / (av[i + 1][0] - av[i][0]); return av[i][1] + (av[i + 1][1] - av[i][1]) * u; }, x: (t) => { if (t <= av[0][0]) return x0 + (t - av[0][0]) * av[0][1]; const n = av.length - 1; if (t >= av[n][0]) return X[n] + (t - av[n][0]) * av[n][1]; const i = et(t), d = t - av[i][0], T = av[i + 1][0] - av[i][0]; return X[i] + av[i][1] * d + (av[i + 1][1] - av[i][1]) * d * d / (2 * T); } }; }
export const KAVELY_M = 1.06, JUOKSU_M = 2.0, POLJIN_M = 4.6;   // metriä yhtä kävelysykliä, juoksusykliä ja poljinkierrosta kohti
// siirtymä asennosta toiseen ankkurin ympärillä: k = kohti(t, t0, kesto) 0..1 pehmeästi
export const kohti = (t, t0, d = 0.9) => smoother(t0, t0 + d, t);

// TUULI: orkesterin voimasta kertyvä matka metreinä (ei käänny takaisin). tuuli(S).paikka(t), .vauhti(t)
let TU = null; export function tuuli(S) { if (!TU || TU.S !== S) { const a = S.pehmea('orkesteri_aanekkyys', 0.15, 0.9); TU = { S, ...S.voima((t) => 0.25 + 3.4 * Math.pow(a(t), 1.4), { massa: 1.4, kitka: 1.0 }) }; } return TU; }
// maata pitkin juokseva lumi (ajolumi): ohuet pitkät viirut jään tai hangen pinnassa. x-alue seuraa kameraa
const ajoKuva = () => kuva('ajolumi', 2048, 256, (c, w, h) => { const R = rnd(12); for (let i = 0; i < 90; i++) { const y = h * (0.08 + 0.84 * R()), x = R() * w, l = w * (0.05 + 0.22 * R()), k = 1.5 + 7 * R() * R(); const g = c.createLinearGradient(x, 0, x + l, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.6, `rgba(255,255,255,${0.20 + 0.45 * R()})`); g.addColorStop(1, 'rgba(255,255,255,0)'); for (const dx of [0, -w]) { c.save(); c.translate(dx, 0); c.fillStyle = g; c.beginPath(); c.ellipse(x + l / 2, y, l / 2, k, 0, 0, 2 * PI); c.fill(); c.restore(); } } });
export function ajolumi(xk, z0, z1, siirto, k, o = {}) { if (k < 0.01) return []; const L = o.L ?? 26, out = []; for (let j = 0; j < (o.kerrokset ?? 3); j++) { const s = siirto * (0.8 + 0.3 * j) + j * 7.3, z = z0 + (z1 - z0) * (j + 0.5) / (o.kerrokset ?? 3), i0 = Math.floor((xk - L - s) / L); for (let i = i0; i <= i0 + 2; i++) out.push({ l: 'leima', kuva: ajoKuva(), z: o.z ?? 88, x: i * L + L / 2 + s, pz: z, w: L, d: (z1 - z0) / (o.kerrokset ?? 3) * 1.3, mk: o.mk, vari: o.vari, alfa: k * (0.9 - 0.15 * j) }); } return out; }
// HENGITYS: huurupuuskat säännöllisessä tahdissa; jokainen alkaa suusta, ajautuu vähän eteen ja ylös ja haihtuu noin sekunnissa. o: {vali s, kesto s, koko, k, alku}
export function hengitys(suu, su, t, o = {}) { if (!suu) return []; const vali = o.vali ?? 2.8, ke = Math.min(o.kesto ?? 1.1, 1.2), K = o.koko ?? 1, v = o.v ?? 0, a0 = o.alku ?? 0, out = [];   // viisi pientä pilveä peräkkäin: ensimmäinen suussa, seuraavat samaa reittiä
  for (let i = Math.max(0, Math.floor((t - a0 - ke - 0.5) / vali)); i <= (t - a0) / vali; i++) for (let j = 0; j < 5; j++) { const d = t - a0 - i * vali - j * 0.09; if (d < 0 || d > ke) continue; const u = d / ke, r = (0.014 + 0.050 * Math.sqrt(u)) * K * (1 + 0.2 * Math.sin(j * 2.9 + i)), a = (o.k ?? 1) * 0.16 * Math.min(1, d / 0.03) * (1 - u) ** 1.5 * (1 - 0.08 * j);
    out.push({ l: 'kehra', x: suu[0] + su * (-0.022 + 0.09 * K * (1 - Math.exp(-d / 0.30)) - Math.min(0.12, v * d)) + (o.tuuli ?? 0) * u * 0.5, y: suu[1] + 0.045 * d + 0.016 * u * Math.sin(i * 7 + j * 2.1), z: suu[2] - 0.05 - 0.001 * (i * 5 + j), r, ry: r * 0.75, v: [...(o.vari || [0.80, 0.83, 0.94]), a], pot: 1.5, lisa: 0 }); }
  return out; }

// TÄHTISÄDETIKKU: karki(t) -> [x,y,z] maailmassa, t0 syttyminen, t1 sammuminen; pituus lyhenee. Palauttaa {tasot, piste, k}. Kipinävana jää jälkeen ja putoaa
export function tikku(karki, t, t0, t1, o = {}) {
  const k = t < t0 ? 0 : t > t1 ? Math.exp(-(t - t1) / 0.18) : Math.min(1, (t - t0) / 0.25), p = karki(Math.min(t, t1 + 9)), out = [], KV = lin('#FFD27A'), ry = 1 + (o.ryoppy ?? 0); if (t < t0 - 0.01) return { tasot: [], piste: null, k: 0 };
  if (k > 0.02) { const ru = Math.round(t * 60), ku = elava('tikku' + (o.nimi ?? ''), 640, 640, ru, (c, w) => { const R = rnd(ru * 7 + 3), C = w / 2; c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 54; i++) { const a = 2 * PI * R(), l = C * (0.18 + 0.78 * Math.pow(R(), 1.6)), a0 = C * 0.04, x1 = C + Math.cos(a) * l, y1 = C + Math.sin(a) * l; const g = c.createLinearGradient(C, C, x1, y1); g.addColorStop(0, 'rgba(255,250,225,0.95)'); g.addColorStop(1, 'rgba(255,190,90,0.10)'); c.strokeStyle = g; c.lineWidth = 1.2 + 2.0 * R(); c.beginPath(); c.moveTo(C + Math.cos(a) * a0, C + Math.sin(a) * a0); c.lineTo(x1, y1); c.stroke(); if (R() < 0.45) for (let j = 0; j < 4; j++) { const b = a + (R() - 0.5) * 2.4, m = C * 0.07 * (0.5 + R()); c.lineWidth = 1.2; c.strokeStyle = 'rgba(255,226,150,0.85)'; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x1 + Math.cos(b) * m, y1 + Math.sin(b) * m); c.stroke(); } } }); const r = (o.r ?? 0.42) * ry; out.push({ l: 'kehra', x: p[0], y: p[1], z: p[2] - 0.05, r: 1.5 * ry, v: [...ker(KV, 0.55 * k), 0.5 * k], pot: 2.5 }, { l: 'kuva', kuva: ku, x: p[0], y: p[1] - r, z: p[2] - 0.06, w: 2 * r, h: 2 * r, omavalo: 1, lisaava: true, savy: ker([1.5, 1.25, 0.85], k), sumuK: 0, jaa: false }, { l: 'kehra', x: p[0], y: p[1], z: p[2] - 0.07, r: 0.13, v: [2.6 * k, 2.3 * k, 1.7 * k, k], pot: 1.4 }); }
  const N = 46, dt = 0.030; for (let i = 0; i < N; i++) { const te = Math.floor(t / dt) * dt - i * dt; if (te < t0 || te > t1) continue; const d = t - te, h = Math.floor(te / dt + 0.5), a = hash1(h * 3 + 1), b = hash1(h * 5 + 2), c = hash1(h * 7 + 3), elo = 0.55 + 0.85 * c; if (d > elo) continue; const q = karki(te), vx = (a - 0.5) * 2.2 + (o.vx ?? 0), vy = 0.5 + 1.5 * b, x = q[0] + vx * d * 0.8, y = Math.max((o.maa ?? 0) + 0.012, q[1] + vy * d - 4.4 * d * d); const f = (1 - d / elo); out.push({ l: 'kehra', x, y, z: q[2] - 0.05, r: 0.020 + 0.016 * f, v: [2.6 * f, 1.7 * f, 0.6 * f, f], pot: 1.0 }); }
  if (t > t1) { const g = Math.exp(-(t - t1) / 0.9); out.push({ l: 'kehra', x: p[0], y: p[1], z: p[2] - 0.05, r: 0.045, v: [1.9 * g, 0.75 * g, 0.18 * g, g], pot: 1.2 }); }
  return { tasot: out, piste: k > 0.02 ? { p: [p[0], p[1], p[2] - 0.30], v: ker(KV, 3.2 * k * ry), r: 1.5 } : null, k };
}
// SAVU: ohut kiehkura pisteestä ylös (sammunut tikku, piippu, raketin jälki). t0 alku, kesto s
export function savu(p, t, t0, o = {}) { const out = [], ke = o.kesto ?? 3.5; for (let i = 0; i < 16; i++) { const d = t - t0 - i * (o.vali ?? 0.13); if (d < 0 || d > ke || (o.loppu && t0 + i * (o.vali ?? 0.13) > o.loppu)) continue; const u = d / ke; out.push({ l: 'kehra', x: p[0] + (o.tuuli ?? 0.12) * d + 0.05 * Math.sin(d * 2.6 + i * 0.5) * (1 + 2 * u), y: p[1] + (o.nousu ?? 0.30) * d, z: p[2] - 0.04 - i * 0.0005, r: (o.r ?? 0.035) * (1 + 5 * u), v: [0.62, 0.68, 0.80, (o.k ?? 0.30) * (1 - u) ** 1.5 * Math.min(1, d / 0.2)], pot: 1.5, lisa: 0 }); } return out; }
// LUMIPÖLLÄHDYS: kertaluonteinen (oksalta putoava kasa, askel, kaatuminen). t0 osuma; r = leveys metreinä; o.vx sivusuunta
export function pollahdys(x, y, z, t, t0, r, o = {}) { const d = t - t0, ke = o.kesto ?? 1.8; if (d < 0 || d > ke) return []; const out = [], n = o.n ?? 34, S = o.siemen ?? 1, u = d / ke; for (let i = 0; i < 7; i++) { const a = hash1(S * 91 + i * 7) - 0.5, b = hash1(S * 53 + i * 11), k = 1 - Math.exp(-d / 0.35); out.push({ l: 'kehra', x: x + (a * 1.6 + (o.vx ?? 0)) * r * k, y: y + (0.10 + 0.55 * b) * r * k * (o.yla ?? 1), z: z - 0.002 * i, r: r * (0.22 + 0.55 * k) * (0.7 + 0.5 * b), ry: r * (0.18 + 0.38 * k) * (0.7 + 0.5 * b), v: [...(o.vari || [0.90, 0.87, 0.94]), 0.55 * (o.k ?? 1) * (1 - u) ** 1.6], pot: 1.4, lisa: 0 }); } for (let i = 0; i < n; i++) { const a = -PI * (0.06 + 0.88 * hash1(S * 17 + i * 3)), s = r * (1.2 + 2.6 * hash1(S * 23 + i * 5)), px = x + (Math.cos(a) * s + (o.vx ?? 0) * r * 1.5) * d * 0.75, py = y - Math.sin(a) * s * d * (o.yla ?? 1) - 3.2 * d * d; if (py < y - 0.03) continue; out.push({ l: 'kehra', x: px, y: py, z: z - 0.03, r: 0.012 + 0.022 * hash1(S + i), v: [...(o.vari || [0.90, 0.87, 0.94]), 0.95 * (1 - u)], pot: 0.7, lisa: 0 }); } return out; }
// HUURU voimakkuudella k: jos suu tulee kullervo():lta (suu[3] = aika), sama puuska kuin hengityksessä; muuten pieni pysyvä puuska suussa
export const huuru = (suu, suunta, k = 1, o = {}) => !suu ? [] : suu.length > 3 ? hengitys(suu, suunta, suu[3], { vali: 2 * PI / 1.55, k: Math.min(1.3, 1.4 * k), koko: 0.55 + 0.45 * (o.pit ?? 1) }) : [0, 1, 2].map((i) => ({ l: 'kehra', x: suu[0] + suunta * (0.015 + 0.045 * i) * (o.pit ?? 1), y: suu[1] + 0.008 * i, z: suu[2] - 0.05 - 0.001 * i, r: (0.022 + 0.014 * i) * (o.pit ?? 1), ry: (0.016 + 0.010 * i) * (o.pit ?? 1), v: [0.80, 0.83, 0.94, (0.20 - 0.05 * i) * k], pot: 1.5, lisa: 0 }));
export const lumisade = (x, y, z, r, h, maara, o = {}) => ({ l: 'hiutaleet', keski: [x, y, z], sade: r, korkeus: h, maara, koko: o.koko ?? 0.030, aine: 0, suora: 2, siemen: o.siemen ?? 7, valke: 0, vaalea: [1, 1, 1], tumma: [0.8, 0.86, 0.95], alfa: o.alfa ?? 1, virta: { kierto: 0, vajoama: o.vaj ?? 0.3, ilmassa: 1, myrsky: o.myrsky ?? 0, spin: 1, tuuli: o.tuuli ?? 0, nousu: 0, aika: o.aika ?? 1 } });
// Lähikuva kasvoista omana tasonaan (hahmo.js): kork = pään korkeus metreinä kuvassa
export const kasvot = (nimi, tr, o) => ({ l: 'kuva', kuva: elava('kasvot_' + nimi, 1400, 1400, tr + '|' + (o.avain ?? ''), (c) => { o.taakse?.(c); piirraKasvot(c, { x: 700, y: 700, koko: 900, kaanto: o.kaanto ?? 0.6, katse: o.katse ?? 0.75, kallistus: o.kallistus ?? 0, nyokkays: o.nyokkays ?? 0, tukkaTuuli: { x: o.tuuli ?? 0, y: 0 }, ilme: o.ilme }); o.paalle?.(c); }), x: o.x, y: o.y, z: o.z, w: o.w, h: o.w, til: 0.5, peili: o.peili, jaa: true, omavalo: 0.10 });

// ================================================================ TALO (tuottaja 22.12.2026 ilta; Niko: "sen talon pitää olla sama kuin siinä kutsussa, jotta tulee selville, minne oltiin menossa")
// YKSI talo koko elokuvaan. Kutsu puhelimessa, talo jään yli, portti, piha ja ilmakuva piirretään näistä funktioista; paikat eivät piirrä omaa taloa.
// Mitat (docs/speksit.md luku 1): julkisivu 6,0 m, kivijalka 0,55 m, seinä 2,70 m, ovi 0,9 x 2,05 m keskellä, ikkunat 0,55 x 0,95 m kohdissa ±1,2 ja ±2,2 m,
// harja julkisivun suuntainen, piippu harjan oikealla puolella, syvyys 7,2 m, portti 9,5 m oven edessä. Ei punaista (säästetty väri), ei kynttilöitä ikkunoissa.
export const TALO = { lev: 6.0, rays: 0.4, kivi: 0.55, seina: 2.70, raystas: 3.25, harja: 5.08, syv: 7.2, oviW: 0.90, oviH: 2.05, ikk: [-2.2, -1.2, 1.2, 2.2], ikkW: 0.55, ikkH: 0.95, ikkY: 1.55, kuvaM: 6.8, kuvaK: 6.0, kuvaPx: [2176, 1920], portti: 9.5, porttiLev: 2.3, tolppa: 1.45, portaatM: [2.3, 0.62] };
/** Julkisivu suoraan edestä: kuva 6,8 m x 6,0 m (seinä 6,0 m keskellä, räystäät 0,4 m), maanpinta kuvan alareunassa. o.ovi === false jättää oviaukon tyhjäksi. */
export function talonJulkisivu(c, w = 2176, h = 1920, o = {}) {
  const TM = TALO.kuvaM, TK = TALO.kuvaK, X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h, px = w / 2176, R = rnd(19);
  const r = (x0, y0, dx, dy, st) => { c.fillStyle = st; c.fillRect(X(x0), Y(y0 + dy), X(x0 + dx) - X(x0), Y(y0) - Y(y0 + dy)); };   // vasen alakulma, metreinä
  // seinä: keltainen vaakalauta, valkoiset nurkkalaudat
  r(-3.0, 0.55, 6.0, 2.70, lg(c, 0, Y(3.25), 0, Y(0.55), [[0, '#C6912F'], [0.14, '#E9B64A'], [1, '#E2AC42']]));
  for (let v = 0.70; v < 3.2; v += 0.15) { r(-3.0, v, 6.0, 0.022, 'rgba(120,80,20,0.42)'); r(-3.0, v - 0.016, 6.0, 0.015, 'rgba(255,233,170,0.30)'); }
  for (let i = 0; i < 300; i++) r(-2.95 + 5.8 * R(), 0.6 + 2.6 * R(), 0.05 + 0.13 * R(), 0.008, al('#8A5E1C', 0.22));
  r(-3.0, 3.05, 6.0, 0.20, lg(c, 0, Y(3.25), 0, Y(3.05), [[0, 'rgba(60,30,10,0.55)'], [1, 'rgba(60,30,10,0)']]));
  for (const x of [-3.02, 2.90]) { r(x, 0.55, 0.12, 2.70, '#FBF3E2'); r(x + (x < 0 ? 0.09 : 0), 0.55, 0.03, 2.70, '#C9BFC8'); }
  // kivijalka
  r(-3.0, 0, 6.0, 0.55, '#6E6A77'); for (let k = 0; k < 2; k++) for (let i = -0.5 * k; i < 10; i++) { const a = Math.max(-3.0, -3.0 + 0.62 * i), b = Math.min(3.0, -3.0 + 0.62 * i + 0.59); c.fillStyle = sek('#8E8A98', '#B0ACB9', R()); c.beginPath(); c.roundRect(X(a), Y(0.53 - 0.27 * k), X(b) - X(a), 0.245 / TK * h, 10 * px); c.fill(); }
  // ikkunat: valkoinen vuorilauta, lämmin valo, ristikko, yläreunassa valkoinen pitsikappa (ei sivuverhoja: ne näyttivät liekeiltä)
  const y1 = 2.50, y0 = y1 - 0.95;
  for (const m of TALO.ikk) {
    const a = m - 0.275;
    r(a - 0.09, y0 - 0.08, 0.73, 1.11, '#FFF6E4'); r(a - 0.13, y1 + 0.09, 0.81, 0.07, '#FBF3E2'); r(a - 0.13, y1 + 0.05, 0.81, 0.04, 'rgba(90,55,20,0.35)');
    r(a, y0, 0.55, 0.95, rg(c, X(m), Y(y0 + 0.40), 0, 0.80 / TM * w, [[0, '#FFF6CE'], [0.5, '#FFE2A0'], [1, '#F0B25A']]));
    c.fillStyle = 'rgba(255,253,244,0.90)'; c.beginPath(); c.moveTo(X(a), Y(y1)); c.lineTo(X(a + 0.55), Y(y1)); c.lineTo(X(a + 0.55), Y(y1 - 0.17)); for (let i = 4; i >= 0; i--) c.quadraticCurveTo(X(a + 0.11 * (i + 0.5)), Y(y1 - 0.27), X(a + 0.11 * i), Y(y1 - 0.17)); c.closePath(); c.fill();
    r(m - 0.022, y0, 0.044, 0.95, '#FFF6E4'); r(a, y0 + 0.52, 0.55, 0.05, '#FFF6E4'); r(a - 0.13, y0 - 0.14, 0.81, 0.07, '#FBF3E2');
    c.fillStyle = '#F4F8FF'; c.beginPath(); c.moveTo(X(a - 0.14), Y(y0 - 0.08)); c.bezierCurveTo(X(a), Y(y0 + 0.03), X(a + 0.22), Y(y0 - 0.06), X(a + 0.34), Y(y0 - 0.02)); c.bezierCurveTo(X(a + 0.50), Y(y0 + 0.02), X(a + 0.66), Y(y0 - 0.02), X(a + 0.69), Y(y0 - 0.08)); c.fill();
  }
  // ovi 0,9 x 2,05 kivijalan päällä: sinivihreä peiliovi, yläosassa valaistu ruutu, messinkikahva oikealla
  r(-0.58, 0.55, 1.16, 2.18, '#FFF6E4'); r(-0.63, 2.73, 1.26, 0.08, '#FBF3E2');
  if (o.ovi === false) c.clearRect(X(-0.45), Y(2.60), X(0.45) - X(-0.45), Y(0.55) - Y(2.60));
  else {
    r(-0.45, 0.55, 0.90, 2.05, lg(c, X(-0.45), 0, X(0.45), 0, [[0, '#3A7079'], [1, '#234E58']]));
    r(-0.30, 1.72, 0.60, 0.70, '#E9E0D0'); r(-0.26, 1.76, 0.52, 0.62, rg(c, X(0), Y(2.0), 0, 0.5 / TM * w, [[0, '#FFF6CE'], [1, '#F0B45E']])); r(-0.018, 1.76, 0.036, 0.62, '#E9E0D0'); r(-0.26, 2.05, 0.52, 0.036, '#E9E0D0');
    for (const x of [-0.33, 0.05]) { r(x, 0.72, 0.28, 0.80, '#1E4651'); r(x + 0.035, 0.76, 0.21, 0.72, '#2F6670'); }
    r(0.24, 1.53, 0.14, 0.05, '#E7C268'); c.fillStyle = '#E7C268'; c.beginPath(); c.arc(X(0.35), Y(1.555), 9 * px, 0, 2 * PI); c.fill();
  }
  // katto: harja julkisivun suuntainen, edestä näkyy lappeen suorakaide; tumma pelti reunoissa, päällä paksu lumi
  c.fillStyle = '#3E465E'; polku(c, [[X(-3.40), Y(3.20)], [X(-3.10), Y(4.94)], [X(3.10), Y(4.94)], [X(3.40), Y(3.20)]]); c.fill(); r(-3.40, 3.16, 6.80, 0.16, lg(c, 0, Y(3.32), 0, Y(3.16), [[0, '#566082'], [1, '#2C3248']]));
  const lumi = [[-3.28, 3.34], [-3.06, 4.90], [-2.92, 5.05]]; for (let i = 1; i < 20; i++) lumi.push([-2.92 + 5.84 * i / 20, 5.08 + 0.025 * Math.sin(i * 1.9) + 0.015 * Math.sin(i * 4.3)]); lumi.push([2.92, 5.05], [3.06, 4.90], [3.28, 3.34]); for (let i = 15; i >= 1; i--) lumi.push([-3.28 + 6.56 * i / 16, 3.34 - (i % 2 ? 0.07 : 0)]);
  kaari(c, lumi.map(([a, b]) => [X(a), Y(b)])); c.fillStyle = lg(c, 0, Y(5.1), 0, Y(3.3), [[0, '#FFFFFF'], [0.10, '#F2F6FF'], [0.45, '#D6E1F7'], [1, '#A9BCE4']]); c.fill();
  c.save(); c.clip(); c.lineCap = 'round'; for (let i = 0; i < 80; i++) { const x = -3.2 + 6.1 * R(), y = 3.5 + 1.5 * R(); c.strokeStyle = al(i % 2 ? '#FFFFFF' : '#9DB2DF', 0.30); c.lineWidth = (5 + 8 * R()) * px; c.beginPath(); c.moveTo(X(x), Y(y)); c.quadraticCurveTo(X(x + 0.22), Y(y + 0.05), X(x + 0.50), Y(y - 0.02)); c.stroke(); }
  for (const [y, a] of [[4.55, 0.16], [4.05, 0.20], [3.62, 0.26]]) { c.strokeStyle = al('#7F95CC', a); c.lineWidth = 14 * px; c.beginPath(); c.moveTo(X(-3.4), Y(y)); c.bezierCurveTo(X(-1.2), Y(y - 0.05), X(1.3), Y(y + 0.04), X(3.4), Y(y - 0.02)); c.stroke(); }
  c.fillStyle = lg(c, 0, Y(3.62), 0, Y(3.30), [[0, 'rgba(96,116,176,0)'], [1, 'rgba(96,116,176,0.42)']]); c.fillRect(X(-3.4), Y(3.62), X(3.4) - X(-3.4), Y(3.30) - Y(3.62)); c.restore();
  // piippu seisoo etulappeella: harmaa rappaus, pelti, lumihattu; lumi on kinostunut sen juureen
  r(1.35, 4.28, 0.50, 1.44, lg(c, X(1.35), 0, X(1.85), 0, [[0, '#A29EAE'], [1, '#625E70']])); r(1.29, 5.66, 0.62, 0.11, '#474658');
  c.fillStyle = '#F4F8FF'; kaari(c, [[X(1.28), Y(5.76)], [X(1.34), Y(5.90)], [X(1.58), Y(5.95)], [X(1.82), Y(5.90)], [X(1.92), Y(5.76)]]); c.fill();
  c.fillStyle = lg(c, 0, Y(4.52), 0, Y(4.18), [[0, '#F6F9FF'], [1, '#CBD8F2']]); kaari(c, [[X(1.16), Y(4.20)], [X(1.30), Y(4.40)], [X(1.60), Y(4.50)], [X(1.90), Y(4.40)], [X(2.06), Y(4.20)], [X(1.60), Y(4.14)]]); c.fill();
  // jääpuikot räystäässä, valosarjan johto
  c.fillStyle = al('#D6E6FF', 0.9); for (let i = 0; i < 52; i++) { const x = -3.3 + 6.6 * (i + 0.7 * R()) / 52, L = 0.06 + 0.22 * R() * R(); polku(c, [[X(x - 0.025), Y(3.17)], [X(x + 0.025), Y(3.17)], [X(x), Y(3.17 - L)]]); c.fill(); }
  c.strokeStyle = '#4A3A30'; c.lineWidth = 4 * px; c.beginPath(); for (let i = 0; i <= 6; i++) { const a = -3.12 + 1.04 * i; i ? c.quadraticCurveTo(X(a - 0.52), Y(2.68), X(a), Y(3.08)) : c.moveTo(X(a), Y(3.08)); } c.stroke();
}
/** Valosarjan lamput julkisivun kuvan koordinaateissa (metreinä talon keskeltä ja maasta): 24 kpl kuudessa kaaressa. */
export const talonLamput = () => Array.from({ length: 24 }, (_, i) => { const u = (i + 0.5) / 4, q = u - Math.floor(u); return [-3.12 + 1.04 * u, 3.08 - 0.80 * q * (1 - q) - 0.05]; });
/** Vain ikkunoiden ja oviruudun lasi (omavaloiseksi kerrokseksi julkisivun päälle). */
export function talonHehku(c, w, h) {
  const o = new OffscreenCanvas(w, h); talonJulkisivu(o.getContext('2d'), w, h); const TM = TALO.kuvaM, TK = TALO.kuvaK, X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h;
  c.save(); c.beginPath(); for (const m of TALO.ikk) c.rect(X(m - 0.275), Y(2.50), X(0.55) - X(0), Y(1.55) - Y(2.50)); c.rect(X(-0.26), Y(2.38), X(0.52) - X(0), Y(1.76) - Y(2.38)); c.clip(); c.drawImage(o, 0, 0); c.restore();
}
/** Avoportaat oven edessä suoraan edestä: kuva 2,3 m x 0,62 m, maa alareunassa; kolme askelmaa, lumi askelmilla, keskeltä tallattu. */
export function talonPortaat(c, w, h) {
  const X = (m) => (m + 1.15) / 2.3 * w, Y = (m) => h - m / 0.62 * h;
  for (let i = 0; i < 3; i++) { const y = 0.55 - 0.183 * i, e = 0.95 + 0.06 * i; c.fillStyle = lg(c, 0, Y(y), 0, Y(y - 0.183), [[0, '#A8876A'], [1, '#6B503C']]); c.fillRect(X(-e), Y(y), X(e) - X(-e), Y(y - 0.183) - Y(y)); c.fillStyle = '#3D2E24'; c.fillRect(X(-e), Y(y - 0.150), X(e) - X(-e), Y(y - 0.183) - Y(y - 0.150)); c.fillStyle = '#F1F5FF'; c.fillRect(X(-e), Y(y + 0.028), X(e) - X(-e), Y(y - 0.022) - Y(y + 0.028)); c.fillStyle = '#C2CFEA'; c.fillRect(X(-0.48), Y(y + 0.028), X(0.48) - X(-0.48), Y(y - 0.022) - Y(y + 0.028)); }
}
/** Portin tolppa (1,45 m): valkoinen, lumihattu. */
export function portinTolppa(c, w, h) { c.fillStyle = lg(c, w * 0.1, 0, w * 0.9, 0, [[0, '#8A8498'], [0.45, '#6A6478'], [1, '#3C3850']]); c.fillRect(w * 0.14, h * 0.13, w * 0.72, h * 0.87); c.fillStyle = '#4A4660'; polku(c, [[w * 0.04, h * 0.14], [w * 0.5, h * 0.045], [w * 0.96, h * 0.14], [w * 0.96, h * 0.17], [w * 0.04, h * 0.17]]); c.fill(); c.fillStyle = '#F6F9FF'; c.beginPath(); c.moveTo(w * 0.02, h * 0.135); c.bezierCurveTo(w * 0.20, h * 0.0, w * 0.80, h * 0.0, w * 0.98, h * 0.135); c.fill(); c.strokeStyle = 'rgba(30,26,48,0.45)'; c.lineWidth = Math.max(1, w * 0.04); for (const u of [0.38, 0.64]) { c.beginPath(); c.moveTo(w * u, h * 0.2); c.lineTo(w * u, h); c.stroke(); } }
/** KUTSU: puhelimen ruudun kuva pystyssä: kylän raitin keltainen juhlatalo samalla piirroksella kuin perillä (katu.js, T4) yöllä suoraan edestä ja iso ilotulitus
 *  talon yllä (kulta ja valkoinen: punainen ja vihreä ovat säästettyjä värejä). Ei tekstiä eikä kuvamerkkejä (Niko 22.12.2026). */
const KUTSU_T = { takapuut: 0, rinnetalot: 0, talot: { T4: { laji: 'okra', kortin: false }, T5: { laji: 'harmaa' } }, valosarja: { T4: 1 }, ikkunat: { Wk: { pala: 1 } }, kynttilat: 0, lippu: 0, luukku: false, polkujaljet: 0, langat: 0 };
export function kutsukuva(c, w, h) {
  const X = (q) => w * q, Y = (q) => h * q;
  const LEV = 500, kork = LEV * h / w, ALA = 965;   // rajaus: talo 380 + naapurien reunat; alareuna kadulla
  raittiKuvaksi(c, w, h, KUTSU_T, { x0: 1265 - LEV / 2, x1: 1265 + LEV / 2, y0: ALA - kork, y1: ALA });
  // ilotulitus: nousuvana ja puhkeama; säteet kaartuvat painovoimasta, kärjissä kirkas piste
  const puhk = (cx, cy, rr, n, vari, s) => { const Q = rnd(s); c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = rg(c, cx, cy, 0, rr * 1.25, [[0, al(vari, 0.42)], [0.5, al(vari, 0.12)], [1, al(vari, 0)]]); c.fillRect(cx - rr * 1.3, cy - rr * 1.3, rr * 2.6, rr * 2.6);
    c.strokeStyle = al(vari, 0.22); c.lineWidth = w * 0.004; c.beginPath(); c.moveTo(cx + rr * 0.08, cy + rr * 1.45); c.quadraticCurveTo(cx + rr * 0.05, cy + rr * 0.7, cx, cy); c.stroke(); c.lineCap = 'round';
    for (let i = 0; i < n; i++) { const a = 2 * PI * (i + 0.5 * Q()) / n, l = rr * (0.70 + 0.30 * Q()), m = 8; for (let j = 0; j < m; j++) { const u0 = 0.16 + 0.84 * j / m, u1 = 0.16 + 0.84 * (j + 1) / m, pt = (u) => [cx + Math.cos(a) * l * u, cy + Math.sin(a) * l * u + 0.16 * l * u * u]; c.strokeStyle = al(vari, 0.10 + 0.85 * u1 * u1); c.lineWidth = w * (0.0035 + 0.004 * u1); c.beginPath(); c.moveTo(...pt(u0)); c.lineTo(...pt(u1)); c.stroke(); } c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(cx + Math.cos(a) * l, cy + Math.sin(a) * l + 0.16 * l, w * 0.0075, 0, 2 * PI); c.fill(); }
    c.restore(); };
  puhk(X(0.40), Y(0.185), w * 0.36, 30, '#FFD27A', 3); puhk(X(0.78), Y(0.315), w * 0.21, 22, '#FFF1CC', 8); puhk(X(0.15), Y(0.36), w * 0.14, 16, '#FFE2A0', 5);
}

// ------------------------------------------------------------------ TALON MAALAUKSET suoraan edestä (siirretty selka.js:stä; käytössä 2D-kuvissa ja juhlatalo3d:ssä)
// julkisivun kuva: 6,8 m leveä (seinä 6,0 m keskellä, räystäät 0,4 m) ja 6,0 m korkea; maanpinta kuvan alareunassa; portaat erikseen (portaat)
export const TM = 6.8, TK = 6.0, TW = 2176, TH = 1920, SEINA = 3.25, IKM = [-2.2, -1.2, 1.2, 2.2];
export function julkisivu(c, w = TW, h = TH, o = {}) {
  const X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h, px = w / TW, R = rnd(19);
  const r = (x0, y0, dx, dy, st) => { c.fillStyle = st; c.fillRect(X(x0), Y(y0 + dy), X(x0 + dx) - X(x0), Y(y0) - Y(y0 + dy)); };   // vasen alakulma, metreinä
  // piippu harjan oikealla puolella
  r(1.35, 4.7, 0.50, 1.02, lg(c, X(1.35), 0, X(1.85), 0, [[0, '#B87662'], [1, '#7C463E']])); for (let i = 0; i < 7; i++) r(1.35, 4.86 + 0.12 * i, 0.50, 0.018, 'rgba(240,210,195,0.45)'); r(1.29, 5.66, 0.62, 0.11, '#7E4A3E');
  c.fillStyle = '#F4F8FF'; kaari(c, [[X(1.28), Y(5.76)], [X(1.34), Y(5.90)], [X(1.58), Y(5.95)], [X(1.82), Y(5.90)], [X(1.92), Y(5.76)]]); c.fill();
  // seinä: keltainen vaakalauta, nurkkalaudat
  r(-3.0, 0.55, 6.0, 2.70, lg(c, 0, Y(SEINA), 0, Y(0.55), [[0, '#C6912F'], [0.14, '#E9B64A'], [1, '#E2AC42']]));
  for (let v = 0.70; v < 3.2; v += 0.15) { r(-3.0, v, 6.0, 0.022, 'rgba(120,80,20,0.42)'); r(-3.0, v - 0.016, 6.0, 0.015, 'rgba(255,233,170,0.30)'); }
  for (let i = 0; i < 300; i++) r(-2.95 + 5.8 * R(), 0.6 + 2.6 * R(), 0.05 + 0.13 * R(), 0.008, al('#8A5E1C', 0.22));
  r(-3.0, 3.05, 6.0, 0.20, lg(c, 0, Y(3.25), 0, Y(3.05), [[0, 'rgba(60,30,10,0.55)'], [1, 'rgba(60,30,10,0)']]));
  for (const x of [-3.02, 2.90]) { r(x, 0.55, 0.12, 2.70, '#FBF3E2'); r(x + (x < 0 ? 0.09 : 0), 0.55, 0.03, 2.70, '#C9BFC8'); }
  // kivijalka
  r(-3.0, 0, 6.0, 0.55, '#6E6A77'); for (let k = 0; k < 2; k++) for (let i = -0.5 * k; i < 10; i++) { const a = Math.max(-3.0, -3.0 + 0.62 * i), b = Math.min(3.0, -3.0 + 0.62 * i + 0.59); c.fillStyle = sek('#8E8A98', '#B0ACB9', R()); c.beginPath(); c.roundRect(X(a), Y(0.53 - 0.27 * k), X(b) - X(a), 0.245 / TK * h, 10 * px); c.fill(); }
  // ikkunat 0,55 x 0,95
  const x0i = 1.55, y1 = 2.50;
  for (const m of IKM) {
    const a = m - 0.275, y0 = y1 - 0.95;
    r(a - 0.09, y0 - 0.08, 0.73, 1.11, '#FFF6E4'); r(a - 0.13, y1 + 0.09, 0.81, 0.07, '#FBF3E2'); r(a - 0.13, y1 + 0.05, 0.81, 0.04, 'rgba(90,55,20,0.35)');
    r(a, y0, 0.55, 0.95, lg(c, 0, Y(y1), 0, Y(y0), [[0, '#FFE6A8'], [1, '#F2B05A']]));
    for (const q of [1, -1]) { const u = q > 0 ? a : a + 0.55; c.fillStyle = al('#F3E6C8', 0.38); c.beginPath(); c.moveTo(X(u), Y(y1)); c.lineTo(X(u + q * 0.23), Y(y1)); c.quadraticCurveTo(X(u + q * 0.19), Y(y0 + 0.52), X(u + q * 0.06), Y(y0 + 0.45)); c.quadraticCurveTo(X(u + q * 0.12), Y(y0 + 0.25), X(u + q * 0.11), Y(y0)); c.lineTo(X(u), Y(y0)); c.fill(); }
    r(a, y1 - 0.07, 0.55, 0.07, '#EAD9B4'); r(m - 0.022, y0, 0.044, 0.95, '#FFF6E4'); r(a, y0 + 0.52, 0.55, 0.05, '#FFF6E4'); r(a - 0.13, y0 - 0.14, 0.81, 0.07, '#FBF3E2');
    c.fillStyle = '#F4F8FF'; c.beginPath(); c.moveTo(X(a - 0.14), Y(y0 - 0.08)); c.bezierCurveTo(X(a), Y(y0 + 0.03), X(a + 0.22), Y(y0 - 0.06), X(a + 0.34), Y(y0 - 0.02)); c.bezierCurveTo(X(a + 0.50), Y(y0 + 0.02), X(a + 0.66), Y(y0 - 0.02), X(a + 0.69), Y(y0 - 0.08)); c.fill();
  }
  // ovi 0,9 x 2,05 kivijalan päällä
  r(-0.58, 0.55, 1.16, 2.18, '#FFF6E4'); r(-0.63, 2.73, 1.26, 0.08, '#FBF3E2');
  if (o.ovi === false) c.clearRect(X(-0.45), Y(2.60), X(0.45) - X(-0.45), Y(0.55) - Y(2.60));
  else {
    r(-0.45, 0.55, 0.90, 2.05, lg(c, X(-0.45), 0, X(0.45), 0, [[0, '#3A7079'], [1, '#234E58']]));
    r(-0.30, 1.72, 0.60, 0.70, '#E9E0D0'); r(-0.26, 1.76, 0.52, 0.62, rg(c, X(0), Y(2.0), 0, 0.5 / TM * w, [[0, '#FFF6CE'], [1, '#F0B45E']])); r(-0.018, 1.76, 0.036, 0.62, '#E9E0D0'); r(-0.26, 2.05, 0.52, 0.036, '#E9E0D0');
    for (const x of [-0.33, 0.05]) { r(x, 0.72, 0.28, 0.80, '#1E4651'); r(x + 0.035, 0.76, 0.21, 0.72, '#2F6670'); }
    r(0.24, 1.53, 0.14, 0.05, '#E7C268'); c.fillStyle = '#E7C268'; c.beginPath(); c.arc(X(0.35), Y(1.555), 9 * px, 0, 2 * PI); c.fill();
  }
  // katto: harja julkisivun suuntainen, edestä näkyy lappeen suorakaide; punaiset pellit reunoissa, päällä paksu lumi
  c.fillStyle = '#7E4A3E'; polku(c, [[X(-3.40), Y(3.20)], [X(-3.26), Y(4.94)], [X(3.26), Y(4.94)], [X(3.40), Y(3.20)]]); c.fill(); r(-3.40, 3.16, 6.80, 0.16, lg(c, 0, Y(3.32), 0, Y(3.16), [[0, '#8A5A4C'], [1, '#5A3630']]));
  const lumi = [[-3.26, 3.34], [-3.17, 4.90], [-3.02, 5.05]]; for (let i = 1; i < 20; i++) lumi.push([-3.02 + 6.04 * i / 20, 5.08 + 0.025 * Math.sin(i * 1.9) + 0.015 * Math.sin(i * 4.3)]); lumi.push([3.02, 5.05], [3.17, 4.90], [3.26, 3.34]); for (let i = 15; i >= 1; i--) lumi.push([-3.26 + 6.52 * i / 16, 3.34 - (i % 2 ? 0.07 : 0)]);
  kaari(c, lumi.map(([a, b]) => [X(a), Y(b)])); c.fillStyle = lg(c, 0, Y(5.1), 0, Y(3.3), [[0, '#FFFFFF'], [0.55, '#E4ECFB'], [1, '#BCCDEE']]); c.fill();
  c.save(); c.clip(); c.lineCap = 'round'; for (let i = 0; i < 80; i++) { const x = -3.2 + 6.1 * R(), y = 3.5 + 1.5 * R(); c.strokeStyle = al(i % 2 ? '#FFFFFF' : '#9DB2DF', 0.42); c.lineWidth = (5 + 8 * R()) * px; c.beginPath(); c.moveTo(X(x), Y(y)); c.quadraticCurveTo(X(x + 0.22), Y(y + 0.05), X(x + 0.50), Y(y - 0.02)); c.stroke(); } c.restore();
  // jääpuikot räystäässä (o.puikot === false: kolmiulotteisessa talossa puikot ovat oma pintansa)
  if (o.puikot !== false) { c.fillStyle = al('#D6E6FF', 0.9); for (let i = 0; i < 52; i++) { const x = -3.3 + 6.6 * (i + 0.7 * R()) / 52, L = 0.06 + 0.22 * R() * R(); polku(c, [[X(x - 0.025), Y(3.17)], [X(x + 0.025), Y(3.17)], [X(x), Y(3.17 - L)]]); c.fill(); } }
  // valosarjan johto
  c.strokeStyle = '#4A3A30'; c.lineWidth = 4 * px; c.beginPath(); for (let i = 0; i <= 6; i++) { const a = -3.12 + 1.04 * i; i ? c.quadraticCurveTo(X(a - 0.52), Y(2.68), X(a), Y(3.08)) : c.moveTo(X(a), Y(3.08)); } c.stroke();
}
// ikkunoiden ja oven lasi omavaloisena kerroksena
export function hehkuKuva(c, w, h) {
  const o = new OffscreenCanvas(w, h); julkisivu(o.getContext('2d'), w, h); const X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h;
  c.save(); c.beginPath(); for (const m of IKM) c.rect(X(m - 0.275), Y(2.50), X(0.55) - X(0), Y(1.55) - Y(2.50)); c.rect(X(-0.26), Y(2.38), X(0.52) - X(0), Y(1.76) - Y(2.38)); c.clip(); c.drawImage(o, 0, 0); c.restore();
}
/** Avoportaat oven edessä, suoraan edestä: kuva 2,3 m x 0,62 m, maa alareunassa; taso 1,9 m, kolme askelmaa. */
export function portaat(c, w, h) {
  const X = (m) => (m + 1.15) / 2.3 * w, Y = (m) => h - m / 0.62 * h;
  for (let i = 0; i < 3; i++) { const y = 0.55 - 0.183 * i, e = 0.95 + 0.06 * i; c.fillStyle = lg(c, 0, Y(y), 0, Y(y - 0.183), [[0, '#A8876A'], [1, '#6B503C']]); c.fillRect(X(-e), Y(y), X(e) - X(-e), Y(y - 0.183) - Y(y)); c.fillStyle = '#3D2E24'; c.fillRect(X(-e), Y(y - 0.150), X(e) - X(-e), Y(y - 0.183) - Y(y - 0.150)); c.fillStyle = '#F1F5FF'; c.fillRect(X(-e), Y(y + 0.028), X(e) - X(-e), Y(y - 0.022) - Y(y + 0.028)); c.fillStyle = '#C2CFEA'; c.fillRect(X(-0.48), Y(y + 0.028), X(0.48) - X(-0.48), Y(y - 0.022) - Y(y + 0.028)); }
}

// ================================================================ JUHLATALO 3D (Niko 23.12.2026: talon perspektiivi): talo rakennetaan kerran nelio-pinnoista, kamera hoitaa perspektiivin.
// Paikalliset metrit: u julkisivun suuntaan oikealle (ulkoa katsoen), v ylös, w talon sisään. (o.x, o.z) = oven kynnyksen keskikohta maassa.
// Maalaukset: julkisivu rajattuna seinään ja kivijalkaan, muut pinnat samoilla laudoilla. Sisätilaa ei ole: oven takana on vain valo.
const rajaus = (piirra, u0, u1, v0, v1) => (c, w, h) => { const o = new OffscreenCanvas(TW, TH); piirra(o.getContext('2d'), TW, TH);
  const X = (m) => (m + TM / 2) / TM * TW, Y = (m) => TH - m / TK * TH; c.drawImage(o, X(u0), Y(v1), X(u1) - X(u0), Y(v0) - Y(v1), 0, 0, w, h); };
const eiOvea = (c, w, h) => julkisivu(c, w, h, { ovi: false, puikot: false });
const ikkunaHehku = (c, w, h) => { hehkuKuva(c, w, h); const X = (m) => (m + TM / 2) / TM * w, Y = (m) => h - m / TK * h; c.clearRect(X(-0.46), Y(2.62), X(0.46) - X(-0.46), Y(0.55) - Y(2.62)); };
// lautaseinä päädyissä ja takana: lev x kork metriä, ps = seinän ääriviiva metreinä (vasemmasta alakulmasta)
function lautaseina(c, w, h, lev, kork, ps, raystas = true) {
  const X = (m) => m / lev * w, Y = (m) => h - m / kork * h, R = rnd(23), r = (x0, y0, dx, dy, st) => { c.fillStyle = st; c.fillRect(X(x0), Y(y0 + dy), X(x0 + dx) - X(x0), Y(y0) - Y(y0 + dy)); };
  c.save(); polku(c, ps.map(([a, b]) => [X(a), Y(b)])); c.clip();
  r(0, 0.55, lev, kork - 0.55, '#E2AC42');
  for (let v = 0.70; v < kork; v += 0.15) { r(0, v, lev, 0.022, 'rgba(120,80,20,0.42)'); r(0, v - 0.016, lev, 0.015, 'rgba(255,233,170,0.30)'); }
  for (let i = 0; i < 360; i++) r(lev * R(), 0.6 + (kork - 0.7) * R(), 0.05 + 0.13 * R(), 0.008, al('#8A5E1C', 0.22));
  if (raystas) r(0, 3.05, lev, 0.20, lg(c, 0, Y(3.25), 0, Y(3.05), [[0, 'rgba(60,30,10,0.30)'], [1, 'rgba(60,30,10,0)']]));
  r(0, 0.55, 0.12, kork, '#FBF3E2'); r(lev - 0.12, 0.55, 0.12, kork, '#FBF3E2'); r(0.09, 0.55, 0.03, kork, '#C9BFC8'); r(lev - 0.12, 0.55, 0.03, kork, '#C9BFC8');
  r(0, 0, lev, 0.55, '#6E6A77'); for (let k = 0; k < 2; k++) for (let i = -0.5 * k; i < lev / 0.62; i++) { const a = Math.max(0, 0.62 * i), b = Math.min(lev, 0.62 * i + 0.59); c.fillStyle = sek('#8E8A98', '#B0ACB9', R()); c.beginPath(); c.roundRect(X(a), Y(0.53 - 0.27 * k), X(b) - X(a), 0.245 / kork * h, 8); c.fill(); }
  c.restore();
}
const paatyKuva = (c, w, h) => lautaseina(c, w, h, 7.2, 5.0, [[0, 0], [7.2, 0], [7.2, 3.38], [3.6, 5.0], [0, 3.38]], false);
const takaIkkuna = (c, w, h, vainLasi) => { const X = (m) => m / 6 * w, Y = (m) => h - m / SEINA * h, r = (x0, y0, x1, y1, st) => { c.fillStyle = st; c.fillRect(X(x0), Y(y1), X(x1) - X(x0), Y(y0) - Y(y1)); };
  if (!vainLasi) r(2.11, 1.47, 3.89, 2.58, '#FFF6E4');
  r(2.2, 1.55, 3.8, 2.50, lg(c, 0, Y(2.50), 0, Y(1.55), [[0, '#FFE6A8'], [1, '#F2B05A']]));
  for (const x of [2.6, 3.0, 3.4]) r(x - 0.022, 1.55, x + 0.022, 2.50, '#FFF6E4'); r(2.2, 2.07, 3.8, 2.12, '#FFF6E4'); };
const takaKuva = (c, w, h) => { lautaseina(c, w, h, 6, SEINA, [[0, 0], [6, 0], [6, SEINA], [0, SEINA]]); takaIkkuna(c, w, h, false); };
function lapeKuva(c, w, h) {   // lumikatto: u 6,8 m vaakaan, lape pystyyn; päädyissä 0,14 m ruskea pelti
  c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#FFFFFF'], [0.45, '#E4ECFB'], [1, '#C3D2F0']]); c.fillRect(0, 0, w, h); const R = rnd(27);
  for (let i = 0; i < 150; i++) { const x = R() * w, y = h * (0.04 + 0.92 * R()), l = w * (0.04 + 0.12 * R()); c.strokeStyle = al(i % 2 ? '#FFFFFF' : '#9DB2DF', 0.40); c.lineWidth = 3 + 7 * R(); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l * 0.5, y - 4, x + l, y + 1); c.stroke(); }
  const p = 0.14 / 6.8 * w; c.fillStyle = '#7E4A3E'; c.fillRect(0, 0, p, h); c.fillRect(w - p, 0, p, h); c.fillStyle = '#F4F8FF'; c.fillRect(0, 0, w, h * 0.02);
}
const lautaKuva = (c, w, h) => { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#8A5A4C'], [1, '#5A3630']]); c.fillRect(0, 0, w, h); c.fillStyle = '#F4F8FF'; const ps = [[0, 0]]; for (let i = 0; i <= 80; i++) ps.push([w * i / 80, h * (0.28 + 0.08 * Math.sin(i * 1.7) + 0.05 * Math.sin(i * 4.1))]); ps.push([w, 0]); polku(c, ps); c.fill(); };
const puikkoKuva = (c, w, h) => { const R = rnd(29); c.fillStyle = al('#D6E6FF', 0.92); for (let i = 0; i < 56; i++) { const x = w * (i + 0.2 + 0.6 * R()) / 56, L = h * (0.25 + 0.75 * R() * R()); polku(c, [[x - 6, 0], [x + 6, 0], [x, L]]); c.fill(); } };
const piippuKuva = (c, w, h) => { c.fillStyle = lg(c, 0, 0, w, 0, [[0, '#B87662'], [1, '#7C463E']]); c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(240,210,195,0.45)'; for (let y = h; y > 0; y -= h * 0.11) c.fillRect(0, y, w, 3); c.fillStyle = '#7E4A3E'; c.fillRect(0, 0, w, h * 0.13); c.fillStyle = '#F4F8FF'; c.fillRect(0, 0, w, h * 0.07); };
const tasaKuva = (nimi, vari) => kuva(nimi, 16, 16, (c, w, h) => { c.fillStyle = vari; c.fillRect(0, 0, w, h); });
// avoportaiden puupinnat (samat värit kuin maalauksessa portaat): yläpinta lumi reunoilla, etupinta, sivu
const askelPaalla = (c, w, h) => { c.fillStyle = '#A8876A'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(61,46,36,0.6)'; for (let i = 1; i < 14; i++) c.fillRect(w * i / 14, 0, 3, h); c.fillStyle = '#F1F5FF'; const R = rnd(31); for (const s of [0, 1]) { const ps = [[s ? w : 0, 0]]; for (let i = 0; i <= 8; i++) ps.push([s ? w * (0.84 + 0.05 * R()) : w * (0.11 + 0.05 * R()), h * i / 8]); ps.push([s ? w : 0, h]); polku(c, ps); c.fill(); } };
const askelEtu = (c, w, h) => { c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#A8876A'], [1, '#6B503C']]); c.fillRect(0, 0, w, h); c.fillStyle = '#3D2E24'; c.fillRect(0, h * 0.80, w, h * 0.20); c.fillStyle = '#F1F5FF'; c.fillRect(0, 0, w, h * 0.16); c.fillStyle = '#C2CFEA'; c.fillRect(w * 0.27, 0, w * 0.46, h * 0.16); };

/** Palauttaa talon tasot. o: {x, z, yaw rad, ovi rad (avautuu sisään), valot 0..1, kam, valo, t}. Taustapinnat karsitaan kameran mukaan. */
export function juhlatalo3d(o) {
  const x0 = o.x ?? 0, z0 = o.z ?? 0, yaw = o.yaw ?? 0, C = Math.cos(yaw), S = Math.sin(yaw), kam = o.kam, valot = o.valot ?? 1, out = [];
  const P = (u, v, w) => [x0 + u * C + w * S, v, z0 - u * S + w * C], N = (u, v, w) => [u * C + w * S, v, -u * S + w * C];
  const dx = kam.x - x0, dz = kam.z - z0, kl = [dx * C - dz * S, kam.y, dx * S + dz * C];   // kamera talon koordinaateissa
  const loin = Math.max(...[[-3.4, -0.4], [3.4, -0.4], [-3.4, 7.6], [3.4, 7.6]].map(([u, w]) => P(u, 0, w)[2]));
  const perus = Math.max(9, loin + 1);   // kaikki talon pinnat piirtyvät ennen talon edessä olevia
  const itse = { ymp: [1, 1, 1], yla: [0, 0, 0], pisteet: [], sumuV: [0, 0, 0], sumu: [0, 10] };
  // ps paikallisina: ala vasen, ala oikea, ylä vasen, ylä oikea (katsojan puolelta)
  const pinta = (tex, ps, n, sija, lisa = {}) => { const k = [0, 1, 2].map((i) => ps.reduce((s, p) => s + p[i], 0) / 4); if (n[0] * (kl[0] - k[0]) + n[1] * (kl[1] - k[1]) + n[2] * (kl[2] - k[2]) <= 0) return;
    out.push({ l: 'nelio', z: perus - sija, jz: perus - sija, kuva: tex, p: ps.map((p) => P(...p)), n: N(...n), valo: o.valo, sumuK: 0, ...lisa }); };
  const omaV = (tex, ps, n, sija, savy) => pinta(tex, ps, n, sija, { valo: itse, savy });
  const pysty = (u0, u1, v0, v1, w) => [[u0, v0, w], [u1, v0, w], [u0, v1, w], [u1, v1, w]];   // julkisivun suuntainen pinta edestä
  const E = [0, 0, -1], s155 = [1.55 * valot, 1.40 * valot, 1.20 * valot];
  // oviaukon valo (leveämpi kuin aukko, jotta aukko täyttyy myös vinosta: seinä rajaa sen aukkoon) ja ovi: molemmat ennen seinää
  omaV(tasaKuva('talo3d_valo', '#FFD98A'), pysty(-1.2, 1.2, 0.45, 2.95, 0.35), E, 0, [valot, valot, valot]);
  const a = o.ovi ?? 0, ou = (q) => -0.45 + q * Math.cos(a), ow = (q) => q * Math.sin(a), on = [Math.sin(a), 0, -Math.cos(a)];
  const ovip = (e) => [[ou(0) + e * on[0], 0.55, ow(0) + e * on[2]], [ou(0.9) + e * on[0], 0.55, ow(0.9) + e * on[2]], [ou(0) + e * on[0], 2.60, ow(0) + e * on[2]], [ou(0.9) + e * on[0], 2.60, ow(0.9) + e * on[2]]];
  pinta(kuva('talo3d_ovi', 288, 656, rajaus(julkisivu, -0.45, 0.45, 0.55, 2.60)), ovip(0), on, 0.1);
  if (valot > 0.01) omaV(kuva('talo3d_ovilasi', 288, 656, rajaus(hehkuKuva, -0.45, 0.45, 0.55, 2.60)), ovip(0.004), on, 0.11, s155);
  // seinät
  pinta(kuva('talo3d_etu', 1933, 1040, rajaus(eiOvea, -3.02, 3.02, 0, SEINA)), pysty(-3.02, 3.02, 0, SEINA, 0), E, 0.2);
  const paaty = kuva('talo3d_paaty', 1944, 1350, paatyKuva), varjo = { savy: [0.84, 0.86, 0.94] };
  pinta(paaty, [[-3, 0, 7.2], [-3, 0, 0], [-3, 5.0, 7.2], [-3, 5.0, 0]], [-1, 0, 0], 0.2, varjo);
  pinta(paaty, [[3, 0, 0], [3, 0, 7.2], [3, 5.0, 0], [3, 5.0, 7.2]], [1, 0, 0], 0.2, varjo);
  pinta(kuva('talo3d_taka', 1600, 866, takaKuva), [[3, 0, 7.2], [-3, 0, 7.2], [3, SEINA, 7.2], [-3, SEINA, 7.2]], [0, 0, 1], 0.2);
  // lasien hehku
  if (valot > 0.01) {
    omaV(kuva('talo3d_etuhehku', 1933, 1040, rajaus(ikkunaHehku, -3.02, 3.02, 0, SEINA)), pysty(-3.02, 3.02, 0, SEINA, -0.005), E, 0.3, s155);
    omaV(kuva('talo3d_takahehku', 1600, 866, (c, w, h) => takaIkkuna(c, w, h, true)), [[3, 0, 7.205], [-3, 0, 7.205], [3, SEINA, 7.205], [-3, SEINA, 7.205]], [0, 0, 1], 0.3, s155);
  }
  // katto: lappeiden alapinnat päätyräystäillä, lappeet, päätylaudat
  const lape = kuva('talo3d_lape', 1020, 660, lapeKuva), alus = tasaKuva('talo3d_alus', '#5A3A36'), lauta = kuva('talo3d_lauta', 1024, 64, lautaKuva);
  for (const [w0, sw] of [[-0.4, -1], [7.6, 1]]) {   // etulape ja takalape
    const n = [0, 4.0, 1.8 * sw];
    for (const [u0, u1] of [[-3.4, -3.0], [3.0, 3.4]]) pinta(alus, [[u0, 3.19, w0], [u1, 3.19, w0], [u0, 4.99, 3.6], [u1, 4.99, 3.6]], n.map((q) => -q), 0.05);   // ennen seiniä: seinä peittää sen, mikä jää seinän taakse
    pinta(lape, sw < 0 ? [[-3.4, 3.2, w0], [3.4, 3.2, w0], [-3.4, 5.0, 3.6], [3.4, 5.0, 3.6]] : [[3.4, 3.2, w0], [-3.4, 3.2, w0], [3.4, 5.0, 3.6], [-3.4, 5.0, 3.6]], n, 0.5);
    for (const u of [-3.4, 3.4]) pinta(lauta, [[u, 3.08, w0], [u, 4.88, 3.6], [u, 3.30, w0], [u, 5.10, 3.6]], [Math.sign(u), 0, 0], 0.55);
  }
  pinta(lauta, pysty(-3.4, 3.4, 3.16, 3.32, -0.4), E, 0.6);
  pinta(kuva('talo3d_puikot', 2048, 96, puikkoKuva), pysty(-3.4, 3.4, 2.90, 3.17, -0.401), E, 0.61, { savy: [1.15, 1.15, 1.2] });
  // piippu takalappeella: edestä näkyy harjan yli (alareuna harjan peittorajassa)
  const pk = kuva('talo3d_piippu', 128, 256, piippuKuva), ala = (w) => { const katolla = w < 3.6 ? 3.38 + 0.45 * w : 3.2 + 0.45 * (7.6 - w); return kl[2] < 3.6 && w > 3.6 ? Math.max(katolla, kl[1] + (5.0 - kl[1]) * (w - kl[2]) / (3.6 - kl[2])) : katolla; };
  pinta(pk, [[1.35, ala(3.9), 3.9], [1.85, ala(3.9), 3.9], [1.35, 5.72, 3.9], [1.85, 5.72, 3.9]], E, 0.7);
  pinta(pk, [[1.35, ala(4.4), 4.4], [1.35, ala(3.9), 3.9], [1.35, 5.72, 4.4], [1.35, 5.72, 3.9]], [-1, 0, 0], 0.7, varjo);
  pinta(pk, [[1.85, ala(3.9), 3.9], [1.85, ala(4.4), 4.4], [1.85, 5.72, 3.9], [1.85, 5.72, 4.4]], [1, 0, 0], 0.7, varjo);
  // avoportaat: taso ja kolme askelmaa (neljä 0,1375 m:n nousua maasta kynnykselle), kaukaisin ensin
  const yla = kuva('talo3d_askelyla', 512, 256, askelPaalla), etu = kuva('talo3d_askeletu', 512, 64, askelEtu), sivu = tasaKuva('talo3d_askelsivu', '#5E4636');
  [[0.55, -1.5, 0, 0.95], [0.4125, -1.8, -1.5, 1.01], [0.275, -2.1, -1.8, 1.07], [0.1375, -2.4, -2.1, 1.13]].forEach(([v, w0, w1, e], i) => { const s = 0.8 + 0.02 * i;
    pinta(sivu, [[-e, 0, w1], [-e, 0, w0], [-e, v, w1], [-e, v, w0]], [-1, 0, 0], s); pinta(sivu, [[e, 0, w0], [e, 0, w1], [e, v, w0], [e, v, w1]], [1, 0, 0], s);
    pinta(etu, pysty(-e, e, v - 0.1375, v, w0), E, s + 0.005); pinta(yla, [[-e, v, w0], [e, v, w0], [-e, v, w1], [e, v, w1]], [0, 1, 0], s + 0.01); });
  // valosarja: 13 lamppua julkisivuun maalatulla johdolla
  if (valot > 0.01 && kl[2] < 0) for (let i = 0; i < 13; i++) { const u = -3.12 + 0.52 * i, [x, y, z] = P(u, i % 2 ? 2.83 : 3.03, -0.03), m = valot * (0.88 + 0.12 * Math.sin((o.t ?? 0) * 3.1 + i * 2.2)), jz = perus - 0.9;
    out.push({ l: 'kehra', x, y, z, jz, r: 0.20, v: [1.0 * m, 0.68 * m, 0.26 * m, 0.55 * m], pot: 2.2 }, { l: 'kehra', x, y, z: z - 0.005, jz: jz - 0.001, r: 0.06, v: [3.0 * m, 2.5 * m, 1.4 * m, m], pot: 0.7 }); }
  return out;
}
