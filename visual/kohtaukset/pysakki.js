// pysakki.js – Lasikuula, T1 pysäkki. TÄMÄ VAIHE: T1 tyyni sateessa, avautuminen 6,8–10,9 s (kortit B002 8,10 ja A03 10,50).
//   Muut T1-tilat (B001 lähikuva, X1:n vaiheet, penkin kuulat, ravistunut, lasi poissa) tulevat myöhemmin.
//   Export kortti: muut kohtaukset piirtävät tämän maailman lasikuulan sisään: kortti.piirraKuvaan(...{ esine: true }).
//
// MAAILMA (2027, sateinen yö): märkä asfaltti, katulamppu (kylmä LED, päävalo), myymälä + keltainen ikkuna, pysäkkikatos + penkki +
//   pysäkkitolppa, tie kaartaa metsään, tuulivoimaloiden valkoiset vilkut ja LED-pisteet horisontissa, kaukainen auto.
// VALO: yksi päälähde katulamppu (5 m, vasemmalla ylhäällä, hänen vasemmalla puolellaan); varjot lampusta poispäin oikealle, pehmeitä
//   (sade). Ikkuna on heikko keltainen pinta, ei heitä varjoa. Yön tummennus = multiply-kerros, jossa lampun kartio on reikä.
// KAMERA: avautuminen korkea_sisaan_001 (6,75) -> korkea_sisaan_002 (10,88): vetäytyy 3 m (zoom 1,9 -> 1) ja nousee 1,5 m (pää -> 3 m
//   korkeus), smoothstep (inertia molemmissa päissä); seuraa häntä (P.x = hänen x + johtomatka -> 960). Ei pyöritystä.
//
// ANKKURITAULUKKO (CLAUDE.md 1, saannot B 8–9)
//   näkyvä asia / liike                                   | cue / kanava                                      | aikavakio
//   askeleet (kavely-vaihe, kontaktit)                    | ev.iskut 7,28 / 7,96 / 8,68 ... (1 isku = 1 askel) | vaihe lineaarinen iskujen välillä
//   hänen maailmankohtansa X(t)                           | sama vaihe x 0,587 x pituus (rigin askelmitta)    | ei liukua: jalka-askel = maa
//   kuula käsissä (nosto/kanto)                           | kavely + kuulaKanto, katse 0,55 (pää painuu 1a)   | vakio (ei nostoa tässä otoksessa)
//   kuulan hile makaa kasana pohjalla                     | asettunut 1 (alkukortti: ei virtausta)            | –
//   kamera vetäytyy ja nousee                             | korkea_sisaan_001 (6,75) -> korkea_sisaan_002 (10,88) | smoothstep 4,1 s
//   sade: tiheys                                          | S.pehmea('orkesteri_aanekkyys', 0,4, 1,6)         | nousu 0,4 s / lasku 1,6 s
//   sade: putoamisnopeus 9 m/s                            | fysikaalinen vakio (ei musiikkiliike), vain kartiossa | –
//   lampun halo hengittää (säde)                          | sama pehmennetty äänekkyys                         | sama
//   tuulivoimaloiden valkoiset vilkut                     | ev.tahdin_alut (5,88 / 8,68 / 11,36), S.ennakoi    | ennen 0,10 s, jälkeen 0,45 s
//   tuulivoimaloiden roottori                             | S.voima(orkesteri_aanekkyys) integraali            | massa 6, kitka 3 (hidas)
//   auto ajaa metsästä tietä pitkin kohti kameraa         | korkea_sisaan_001 (6,75) -> korkea_sisaan_002     | lineaarinen matka-aika (log D)
//   hänen heittovarjonsa pituus                           | hänen x (lampusta poispäin), pehmeä (alfa 0,3)     | geometria, ei aikaa
//   lätäköiden heijastukset (lamppu, ikkuna)              | lampun/ikkunan paikka (ei omaa liikettä)           | –
//   MUU: ikkuna, katos, penkki, tolppa, katu, tie, metsä  | staattisia esineitä (kamera tuo parallaksin)       | –
import { teeKortti, clamp, lerp, smooth, hash } from '../kortti.js';
import { TOIMINNOT, kavely } from '../keho.js';
import { pallo, AINEET } from '../kuula.js';
import { kortti as harju } from './kuula_harju.js';

const PI2 = Math.PI * 2;
const HOR = 324, GY = 820;                 // horisontti (30 %) ja maa syvyydellä 1 (jalat)
const PPM = 170;                           // px / m syvyydellä 1
const HERO = 1.8 * PPM;                    // hahmon korkeus syvyydellä 1
const MD = 0.114;                          // syvyys D per maametri (D ~ etäisyys)
const NIGHT = [0.40, 0.48, 0.64];          // yön tummennus (multiply); sävyt "ylös" -> ennen tummennusta
const T_NOPEUS = 0.587 * HERO;             // maa per kävelysykli (2 askelta): 2 x 2,2 pään mittaa (rigin kontaktiasento)
const HERO_X_10_5 = 700;                   // hänen paikkansa t = 10,5 (A03: lampun kartiossa)

const LAMP = { poleX: 0, headX: 115, D: 1.25, H: 5 * PPM, R: 5.8 * PPM, RD: 5.8 * MD };
const KAUPPA = { xs0: 1180, xs1: 1560, D: 1.7, k: 2.7 * PPM };                 // seinä (kuvan x neutraalissa kamerassa)
const IKKUNA = { xs0: 1215, xs1: 1425, y0: 0.8 * PPM, y1: 2.2 * PPM };
const KATOS = { xs0: 1470, xs1: 1860, D: 1.2, k: 2.6 * PPM };
const TOLPPA = { xs: 1445, D: 1.12, k: 2.8 * PPM };
const TIE_X = (D) => 1120 - 2000 / D;       // tien keskilinja (kuvan x neutraalissa kamerassa)
const TIE_W = 330;                          // tien puolileveys (px syvyydellä 1)

// ---------------------------------------------------------------------------------------------------------------
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const hex = ([r, g, b]) => '#' + [r, g, b].map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const ylos = (h) => { const c = rgb(h); return hex(c.map((v, i) => v / NIGHT[i])); };        // värin lopputulos tummennuksen jälkeen
const miksaa = (a, b, k) => { const A = rgb(a), B = rgb(b); return hex(A.map((v, i) => lerp(v, B[i], k))); };
const polku = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); };
const fract = (x) => x - Math.floor(x);

function kuori(pts) {                       // kupera kuori (monotone chain)
  const P = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const alas = [], yla = [];
  for (const p of P) { while (alas.length >= 2 && cr(alas[alas.length - 2], alas[alas.length - 1], p) <= 0) alas.pop(); alas.push(p); }
  for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; while (yla.length >= 2 && cr(yla[yla.length - 2], yla[yla.length - 1], p) <= 0) yla.pop(); yla.push(p); }
  return alas.slice(0, -1).concat(yla.slice(0, -1));
}

let BUFN = null;
function puskuri(c, piirra) {               // ruudun kokoinen apupuskuri, sama muunnos kuin c:llä
  const W = c.canvas.width, H = c.canvas.height;
  if (!BUFN || BUFN.width !== W || BUFN.height !== H) BUFN = new OffscreenCanvas(W, H);
  const b = BUFN.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, W, H);
  b.setTransform(c.getTransform()); piirra(b); b.setTransform(1, 0, 0, 1, 0, 0);
  return BUFN;
}

// ---------------------------------------------------------------------------------------------------------------
// Maailman geometria: kuvan x neutraalissa kamerassa (P = 960, s = 0) -> maailman X syvyydellä D
const WX = (xs, D) => 960 + (xs - 960) * D;
const maaY = (D) => HOR + (GY - HOR) / D;

// ---------------------------------------------------------------------------------------------------------------
// Palikat (umpinaisia, valosävy + varjosävy; kaikki piirretään maailmatasossa K.p3-projektiolla)
// ---------------------------------------------------------------------------------------------------------------
function katulamppu(c, K, P, lit) {
  const [bx, by, sc] = P(LAMP.poleX, 0, LAMP.D), [tx, ty] = P(LAMP.poleX, LAMP.H, LAMP.D), [hx, hy] = P(LAMP.headX, LAMP.H + 12, LAMP.D);
  const w0 = 11 * sc, w1 = 6.5 * sc;
  // runko: varjosävy (tumma) + valon puolen reuna (oikea, koska lamppu on rungon oikealla)
  polku(c, [[bx - w0, by], [bx + w0, by], [tx + w1, ty], [tx - w1, ty]]); c.fillStyle = ylos('#0C121B'); c.fill();
  polku(c, [[bx + w0 * 0.35, by], [bx + w0, by], [tx + w1, ty], [tx + w1 * 0.35, ty]]); c.fillStyle = ylos('#27344A'); c.fill();
  // jalkalevy
  c.fillStyle = ylos('#0C121B'); c.fillRect(bx - w0 * 1.7, by - 12 * sc, w0 * 3.4, 12 * sc);
  c.fillStyle = ylos('#27344A'); c.fillRect(bx - w0 * 1.7, by - 12 * sc, w0 * 3.4, 3 * sc);
  // varsi (kaareva) ja valaisinkotelo
  c.strokeStyle = ylos('#0C121B'); c.lineWidth = 8 * sc; c.lineCap = 'round';
  c.beginPath(); c.moveTo(tx, ty + 6 * sc); c.quadraticCurveTo(tx + 14 * sc, ty - 16 * sc, hx - 38 * sc, hy + 2 * sc); c.stroke();
  const kw = 95 * sc, kh = 15 * sc;
  polku(c, [[hx - kw / 2, hy - kh * 0.2], [hx + kw / 2, hy - kh * 0.2], [hx + kw * 0.44, hy + kh], [hx - kw * 0.44, hy + kh]]);
  c.fillStyle = ylos('#1A2433'); c.fill();
  polku(c, [[hx - kw / 2, hy - kh * 0.2], [hx + kw / 2, hy - kh * 0.2], [hx + kw / 2, hy + kh * 0.12], [hx - kw / 2, hy + kh * 0.12]]);
  c.fillStyle = ylos('#2E3C54'); c.fill();
}

function pysakkikatos(c, K, P) {
  const D = KATOS.D, X0 = WX(KATOS.xs0, D), X1 = WX(KATOS.xs1, D), k = KATOS.k;
  const A = (X, Y) => P(X, Y, D);
  const [a0x, a0y] = A(X0, 0), [a1x, a1y] = A(X1, 0), [b0x, b0y] = A(X0, k), [b1x, b1y] = A(X1, k), sc = A(X0, 0)[2];
  const rk = 16 * sc;
  // takaseinä (umpinainen paneeli) ja seinän valopinta
  c.fillStyle = ylos('#16202F'); c.fillRect(a0x, b0y + rk, a1x - a0x, a0y - b0y - rk);
  c.fillStyle = ylos('#1E2B3F'); c.fillRect(a0x, b0y + rk, a1x - a0x, (a0y - b0y) * 0.12);
  // vasen päätypaneeli (umpinainen, kapea)
  const sx = 22 * sc;
  c.fillStyle = ylos('#101926'); c.fillRect(a0x - sx, b0y + rk, sx, a0y - b0y - rk);
  c.fillStyle = ylos('#2A3A55'); c.fillRect(a0x - sx, b0y + rk, sx * 0.25, a0y - b0y - rk);
  // penkki katoksen sisällä (varjossa): istuin + selkänoja + jalat
  const by0 = 0.45 * PPM, bx0 = WX(KATOS.xs0 + 40, D), bx1 = WX(KATOS.xs1 - 70, D);
  const [i0x, i0y] = A(bx0, by0), [i1x, i1y] = A(bx1, by0);
  const bt = 11 * sc;
  c.fillStyle = ylos('#0C1119'); c.fillRect(i0x, i0y, i1x - i0x, bt);
  c.fillStyle = ylos('#2A2F38'); c.fillRect(i0x, i0y, i1x - i0x, bt * 0.35);
  for (const bx of [bx0 + 25, bx1 - 25]) { const [lx, ly] = A(bx, 0); c.fillStyle = ylos('#0C1119'); c.fillRect(lx - 4 * sc, i0y + bt, 8 * sc, ly - i0y - bt); }
  const [r0x, r0y] = A(bx0, by0 + 0.5 * PPM);
  c.fillStyle = ylos('#0C1119'); c.fillRect(r0x, r0y, i1x - i0x, 0.22 * PPM * sc * 0.8);
  c.fillStyle = ylos('#232A35'); c.fillRect(r0x, r0y, i1x - i0x, 3 * sc);
  // pystytolpat
  for (const [px, ph] of [[X0, k], [X1, k]]) {
    const [lx, ly] = A(px, 0), [ux, uy] = A(px, ph);
    c.fillStyle = ylos('#101926'); c.fillRect(lx - 7 * sc, uy, 14 * sc, ly - uy);
    c.fillStyle = ylos('#2E3F5C'); c.fillRect(lx - 7 * sc, uy, 4 * sc, ly - uy);
  }
  // katto: paksu laatta, ylä- ja alasävy, valoreuna vasemmalla (lamppu)
  const ox = 34 * sc;
  polku(c, [[b0x - ox, b0y + rk * 1.1], [b1x + ox, b1y + rk * 1.1], [b1x + ox, b1y - 4 * sc], [b0x - ox, b0y - 4 * sc]]); c.fillStyle = ylos('#101822'); c.fill();
  c.fillStyle = ylos('#34445F'); c.fillRect(b0x - ox, b0y - 4 * sc, (b1x - b0x) + 2 * ox, 5 * sc);
  c.fillStyle = ylos('#1B2536'); c.fillRect(b0x - ox, b0y + rk * 0.6, (b1x - b0x) + 2 * ox, rk * 0.5);
}

function pysakkitolppa(c, K, P) {
  const D = TOLPPA.D, X = WX(TOLPPA.xs, D);
  const [bx, by, sc] = P(X, 0, D), [tx, ty] = P(X, TOLPPA.k, D);
  c.fillStyle = ylos('#0F1722'); c.fillRect(bx - 4.5 * sc, ty, 9 * sc, by - ty);
  c.fillStyle = ylos('#2E3F5C'); c.fillRect(bx - 4.5 * sc, ty, 2.5 * sc, by - ty);
  c.fillStyle = ylos('#0F1722'); c.fillRect(bx - 12 * sc, by - 6 * sc, 24 * sc, 6 * sc);
  // tyhjä lippu (ei tekstiä): umpinainen levy
  const fw = 44 * sc, fh = 60 * sc;
  c.fillStyle = ylos('#1B4560'); c.fillRect(tx - fw / 2, ty - 4 * sc, fw, fh);
  c.fillStyle = ylos('#2C6C90'); c.fillRect(tx - fw / 2, ty - 4 * sc, fw * 0.16, fh);
  c.strokeStyle = ylos('#8CB4C8'); c.lineWidth = 2 * sc; c.strokeRect(tx - fw / 2 + 4 * sc, ty, fw - 8 * sc, fh - 8 * sc);
}

function kauppa(c, K, P) {
  const D = KAUPPA.D, X0 = WX(KAUPPA.xs0, D), X1 = WX(KAUPPA.xs1 + 700, D), k = KAUPPA.k;
  const [a0x, a0y, sc] = P(X0, 0, D), [a1x] = P(X1, 0, D), [, b0y] = P(X0, k, D);
  // seinä: varjosävy, ylhäällä valosävy (lampun hento reuna); jalkalista
  c.fillStyle = '#2E3C58'; c.fillRect(a0x, b0y, a1x - a0x, a0y - b0y);
  c.fillStyle = '#3A4A6A'; c.fillRect(a0x, b0y, a1x - a0x, (a0y - b0y) * 0.07);
  c.fillStyle = '#1E2940'; c.fillRect(a0x, a0y - 0.25 * PPM * sc, a1x - a0x, 0.25 * PPM * sc);
  // pystysaumat (levytys)
  c.fillStyle = '#26334C';
  for (let xs = KAUPPA.xs0 + 80; xs < 2600; xs += 160) { const [lx] = P(WX(xs, D), 0, D); c.fillRect(lx, b0y + 6 * sc, 2.5 * sc, a0y - b0y - 6 * sc); }
  // katto: ylhäällä ohut reunalista (valoreuna) + räystäs
  c.fillStyle = '#4A5C80'; c.fillRect(a0x - 10 * sc, b0y - 7 * sc, a1x - a0x + 20 * sc, 9 * sc);
  c.fillStyle = '#18233A'; c.fillRect(a0x - 10 * sc, b0y + 2 * sc, a1x - a0x + 20 * sc, 10 * sc);
  // sulkeutunut ovi oikealla (tummempi levy)
  const dx0 = WX(1930, D), dx1 = WX(2130, D);
  const [d0x] = P(dx0, 0, D), [d1x] = P(dx1, 0, D), [, d0y] = P(dx0, 2.1 * PPM, D);
  c.fillStyle = '#1E2940'; c.fillRect(d0x, d0y, d1x - d0x, a0y - d0y);
  // ikkunan reunus (kehys, valo piirretään myöhemmin)
  const w0 = WX(IKKUNA.xs0, D), w1 = WX(IKKUNA.xs1, D);
  const [ix0, iy0] = P(w0, IKKUNA.y1, D), [ix1, iy1] = P(w1, IKKUNA.y0, D);
  c.fillStyle = '#1A2438'; c.fillRect(ix0 - 9 * sc, iy0 - 9 * sc, ix1 - ix0 + 18 * sc, iy1 - iy0 + 18 * sc);
  c.fillStyle = '#4A5C80'; c.fillRect(ix0 - 9 * sc, iy1 + 3 * sc, ix1 - ix0 + 18 * sc, 6 * sc);          // ikkunalauta, valoreuna
}

function ikkunaValo(c, K, P) {              // heikko keltainen pinta (emissiivinen, tummennuksen jälkeen)
  const D = KAUPPA.D, w0 = WX(IKKUNA.xs0, D), w1 = WX(IKKUNA.xs1, D);
  const [x0, y0, sc] = P(w0, IKKUNA.y1, D), [x1, y1] = P(w1, IKKUNA.y0, D);
  c.fillStyle = '#6E5826'; c.fillRect(x0, y0, x1 - x0, y1 - y0);
  c.fillStyle = '#8C6F30'; c.fillRect(x0, y0, x1 - x0, (y1 - y0) * 0.55);
  c.fillStyle = '#7C6229'; c.fillRect(x0, y0 + (y1 - y0) * 0.55, x1 - x0, (y1 - y0) * 0.45);
  // hyllyt sisällä (tummat vaakalinjat, ei tekstiä) ja yksi pystysauma
  c.fillStyle = 'rgba(80,52,18,0.55)';
  for (const f of [0.34, 0.62, 0.9]) c.fillRect(x0, y0 + (y1 - y0) * f, x1 - x0, 4 * sc);
  c.fillRect(x0 + (x1 - x0) * 0.5 - 2 * sc, y0, 4 * sc, y1 - y0);
  c.fillStyle = 'rgba(255,226,150,0.25)'; c.fillRect(x0, y0, x1 - x0, 4 * sc);
}

function tuulivoimala(c, K, P, o, kulma, vilkku) {
  const [bx, by, sc] = P(o.X, 0, o.D), kk = 95 * PPM * o.k * sc / (PPM * 1);   // tornin korkeus 95 m
  const hh = 95 * o.k * PPM * sc / 1, ty = by - hh;
  const vari = ylos('#0B1220');
  c.fillStyle = vari;
  polku(c, [[bx - 2.4 * 2.2 * o.k * sc * 0.8, by], [bx + 2.4 * 2.2 * o.k * sc * 0.8, by], [bx + 0.9 * o.k * sc, ty], [bx - 0.9 * o.k * sc, ty]]); c.fill();
  c.beginPath(); c.arc(bx, ty, 1.7 * o.k * sc, 0, PI2); c.fill();
  c.strokeStyle = vari; c.lineCap = 'round';
  for (let b = 0; b < 3; b++) {
    const a = kulma + b * PI2 / 3, L = 45 * PPM * o.k * sc;
    c.lineWidth = Math.max(0.9, 1.5 * o.k * sc * 1.8); c.beginPath(); c.moveTo(bx, ty); c.lineTo(bx + Math.cos(a) * L, ty + Math.sin(a) * L); c.stroke();
  }
  return [bx + 1.4 * o.k * sc, ty - 2.2 * o.k * sc, sc];
}

function auto(c, K, P, X, D) {              // umpinainen tumma auto, ei kuljettajaa; ajovalot vastaan (kohti kameraa)
  const [x, y, sc] = P(X, 0, D), m = PPM * sc;
  const w = 1.8 * m, h = 1.45 * m;
  c.fillStyle = ylos('#0A0F18');
  c.beginPath(); c.moveTo(x - w / 2, y - 0.25 * m); c.lineTo(x - w / 2, y - 0.8 * m);
  c.quadraticCurveTo(x - w * 0.46, y - h * 0.98, x - w * 0.32, y - h); c.lineTo(x + w * 0.32, y - h);
  c.quadraticCurveTo(x + w * 0.46, y - h * 0.98, x + w / 2, y - 0.8 * m); c.lineTo(x + w / 2, y - 0.25 * m); c.closePath(); c.fill();
  c.fillStyle = ylos('#1E2A3C'); c.fillRect(x - w * 0.3, y - h, w * 0.6, 3 * sc);                        // kattolinja, valoreuna
  c.fillStyle = ylos('#05080E'); c.fillRect(x - w / 2 + 3 * sc, y - 0.3 * m, w * 0.2, 0.3 * m); c.fillRect(x + w * 0.3 - 3 * sc, y - 0.3 * m, w * 0.2, 0.3 * m);   // renkaat
  return { x, y, sc, m, w };
}

// ---------------------------------------------------------------------------------------------------------------
// Kohtaus
// ---------------------------------------------------------------------------------------------------------------
function valmistele(S) {
  const A = (t) => S.kanava('orkesteri_aanekkyys', t);
  const ISK = S.ev.iskut;
  let i0 = 0; for (let i = 0; i < ISK.length; i++) if (Math.abs(ISK[i] - 7.28) < Math.abs(ISK[i0] - 7.28)) i0 = i;
  const vaihe = (t) => {                                     // kävelyvaihe: 1 isku = 1 askel = 0,5 sykliä; kontakti iskulla
    let lo = 0, hi = ISK.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ISK[m] <= t) lo = m; else hi = m; }
    return (lo - i0 + clamp((t - ISK[lo]) / (ISK[lo + 1] - ISK[lo]), 0, 1)) * 0.5;
  };
  const x0 = HERO_X_10_5 - T_NOPEUS * vaihe(10.5);
  const heroX = (t) => x0 + T_NOPEUS * vaihe(t);
  const tIn = S.cue('korkea_sisaan_001').t, tOut = S.cue('korkea_sisaan_002').t;
  return {
    ISK, vaihe, heroX, tIn, tOut,
    taso: S.pehmea('orkesteri_aanekkyys', 0.4, 1.6),
    roottori: S.voima((t) => 0.15 + A(t), { massa: 6, kitka: 3 }),
  };
}

function kamera(t, S, V) {
  const u = smooth(V.tIn, V.tOut, t);
  const s = lerp(0.474, 0, u);                               // vetäytyy 3 m: s = 1 - 1/zoom
  const x = lerp(V.heroX(t) + 150, 960, u);
  return { x, y: lerp(680, 540, u), zoom: 1 / (1 - s), kehys: 0 };
}

function piirra(K, t, S, V) {
  const P = (X, Y, D) => K.p3(X - 960, Y, D);
  const taso = V.taso(t);
  const yH = P(0, 0, 400)[1];                                // horisontti ruudulla
  const tahti = S.ennakoi('tahdin_alut', t, { ennen: 0.10, jalkeen: 0.45, muoto: 'pehmea' });

  // lampun geometria ruudulla (kartio = pää + lattialaikku)
  const [hX, hY, hSc] = P(LAMP.headX, LAMP.H, LAMP.D);
  const allas = (sk) => { const pts = []; for (let i = 0; i < 40; i++) { const a = PI2 * i / 40; const q = P(LAMP.headX + LAMP.R * sk * Math.cos(a), 0, LAMP.D + LAMP.RD * sk * Math.sin(a)); pts.push([q[0], q[1]]); } return pts; };
  const kartio = (sk) => kuori([[hX, hY], ...allas(sk)]);

  // ---- 1. taivas, pilvet, tuulivoimalat (D 400 -> kaukana) ----
  K.maailma(400, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: ylos('#0A1220') }, { y: yH - 210, vari: ylos('#0E1A2E') }, { y: yH - 90, vari: ylos('#14233B') }], y1: yH + 4 });
  });
  K.maailma(300, (c) => {                                   // tuulivoimalat (tornit ja lavat), vilkut piirretään emissiivisinä
    const kulma = V.roottori.paikka(t) * 0.7;
    TURBIINIT.forEach((o, i) => tuulivoimala(c, K, P, { X: WX(o.xs, o.D), D: o.D, k: o.k }, kulma + i * 1.3));
  });
  // ---- 2. kaukainen metsä (D 40) ja maa ----
  K.maailma(40, (c) => {
    K.metsanreuna(c, { x0: -300, x1: 1070, y: yH + 12, h: 62, siemen: 5, vari: ylos('#0B1520'), valoVari: ylos('#101C2A'), valo: 0, tiheys: 1.4 });
    K.metsanreuna(c, { x0: 1190, x1: 2300, y: yH + 12, h: 74, siemen: 9, vari: ylos('#0B1520'), valoVari: ylos('#101C2A'), valo: 0, tiheys: 1.4 });
  });
  K.maailma(30, (c) => {                                    // maa horisontista alas: märkä asfaltti (tumma, hento taivasheijastus horisontissa)
    c.fillStyle = '#2B3548'; c.fillRect(-200, yH, 2400, 2000);
    c.fillStyle = '#3A4A6C'; c.fillRect(-200, yH, 2400, 5); c.fillStyle = '#334262'; c.fillRect(-200, yH + 5, 2400, 9);
  });
  K.maailma(28, (c) => {                                    // tie: kaartaa oikealle metsään
    const vas = [], oik = [], keski = [];
    for (let i = 0; i <= 28; i++) {
      const D = 1.8 * Math.pow(60 / 1.8, i / 28), xc = TIE_X(D), w = TIE_W / D;
      const [lx, ly] = P(WX(xc - w, D), 0, D), [rx] = P(WX(xc + w, D), 0, D), [cx] = P(WX(xc, D), 0, D);
      vas.push([lx, ly]); oik.push([rx, ly]); keski.push([cx, ly, D]);
    }
    polku(c, [...vas, ...oik.slice().reverse()]); c.fillStyle = '#323E56'; c.fill();
    // reunaviivat (märkä valkoinen, himmeä) ja katkoviiva
    c.strokeStyle = '#51617F'; c.lineWidth = 2.5; c.lineCap = 'butt';
    for (const r of [vas, oik]) { c.beginPath(); r.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke(); }
    c.fillStyle = '#5C6C8C';
    for (let j = 0; j < 22; j++) {
      const D0 = 1.8 * Math.pow(1.45, j), D1 = D0 * 1.12;
      const a = P(WX(TIE_X(D0), D0), 0, D0), b = P(WX(TIE_X(D1), D1), 0, D1);
      polku(c, [[a[0] - 5 * a[2], a[1]], [a[0] + 5 * a[2], a[1]], [b[0] + 5 * b[2], b[1]], [b[0] - 5 * b[2], b[1]]]); c.fill();
    }
  });
  // reunametsä tien oikealla puolella ja vasemmalla (yksittäiset puut, ilmaperspektiivi)
  K.maailma(14, (c) => {
    const yG = P(0, 0, 14)[1], sc = 1 / Math.max(14 - K.s, 1e-3);
    for (let i = 0; i < 26; i++) {
      const xs = -200 + i * 92 + hash(i * 3.3) * 40; if (xs > 960 && xs < 1230) continue; if (xs > 1230 && hash(i) < 0.35) continue;
      const [x] = P(WX(xs, 14), 0, 14), h = (150 + 130 * hash(i * 7.7)) * sc * 0.92;
      (hash(i * 5.1) < 0.65 ? K.kuusi : K.manty)(c, { x, y: yG + 4, h, siemen: i + 2, vari: ylos('#0D1A22'), valoVari: ylos('#122230'), valo: 0.02, runko: ylos('#0D1A22') });
    }
  });
  // ---- 3. auto kaukana tiellä ----
  const autoU = clamp((t - V.tIn) / (V.tOut - V.tIn), 0, 1);                  // matka-aika kahden cuen välillä (log D)
  const autoD = Math.exp(lerp(Math.log(14), Math.log(5.2), autoU)), autoX = WX(TIE_X(autoD) + TIE_W / autoD * 0.45, autoD);
  K.maailma(8, (c) => { if (autoU > 0) auto(c, K, P, autoX, autoD); });
  // ---- 4. jalkakäytävä, kauppa, katos, tolppa ----
  K.maailma(1.9, (c) => {
    const D0 = 1.18, D1 = 1.72;
    const q = (X, D) => P(X, 0, D);
    polku(c, [q(-3000, D1), q(5000, D1), q(5000, D0), q(-3000, D0)]); c.fillStyle = '#36435B'; c.fill();
    polku(c, [q(-3000, D0 + 0.012), q(5000, D0 + 0.012), q(5000, D0), q(-3000, D0)]); c.fillStyle = '#4C5C7C'; c.fill();   // reunakivi
  });
  K.maailma(1.7, (c) => kauppa(c, K, P));
  K.maailma(1.3, (c) => {                                   // katos + penkki (+ tolppa)
    pysakkikatos(c, K, P);
  });
  K.maailma(1.12, (c) => pysakkitolppa(c, K, P));
  K.maailma(1.1, (c) => katulamppu(c, K, P));
  // lätäköt maassa (tumma vesi, heijastukset emissiivisessä kerroksessa)
  const LATAKOT = [{ X: 700, D: 0.86, rx: 150, rd: 0.07 }, { X: 1060, D: 0.82, rx: 210, rd: 0.09 }, { X: 380, D: 0.72, rx: 190, rd: 0.06 }, { X: 1300, D: 0.95, rx: 160, rd: 0.06 }, { X: 540, D: 1.04, rx: 120, rd: 0.05 }, { X: 1440, D: 0.74, rx: 260, rd: 0.07 }];
  const lataku = (o) => { const pts = []; for (let i = 0; i < 24; i++) { const a = PI2 * i / 24, q = P(o.X + o.rx * Math.cos(a), 0, o.D + o.rd * Math.sin(a)); pts.push([q[0], q[1]]); } return pts; };
  K.maailma(1.06, (c) => { for (const o of LATAKOT) { polku(c, lataku(o)); c.fillStyle = '#34445F'; c.fill(); } });

  // ---- 5. hän ja kuula käsissä (D = 1) ----
  K.maailma(1.0, (c) => {
    const hx = V.heroX(t), v = V.vaihe(t);
    const [x, y, sc] = P(hx, 0, 1.0);
    const dxm = (hx - LAMP.headX) / PPM, pit = clamp(dxm / 3.2, 0.12, 1.3);   // varjon pituus: (etäisyys lampusta) / (lampun korkeus - hänen pituutensa)
    const r = 0.52 / 7.5 * HERO * sc;
    const piirto = (cc, X, Y, rr) => pallo(cc, {
      x: X, y: Y, r: rr, t, S, nimi: 'kasissa',
      sisa: (x2) => harju.piirraKuvaan(x2, t, 1920, 1080, S, { x: 960, y: 560, zoom: 1, esine: true }), sisaKeski: [960, 600], sisaSade: 560,
      tausta: kuulaTausta, taustaKeski: [960, 540], taustaSade: 900, taustaAlfa: 0.35,
      kimalle: { ...AINEET.harju, siemen: 3, kasa: { x: X, y: Y + rr * 0.72, rx: rr * 0.55, ry: rr * 0.16 }, asettunut: 1.6 },
      valo: [-0.6, -0.8], valoVari: '#EAF2FF', ymparisto: '#5A78A8', marka: 1, laatu: rr > 90 ? 1.2 : rr > 30 ? 0.8 : 0.55,
    });
    K.hahmo(c, {
      x, y, korkeus: HERO * sc, suunta: 1, varjoAlfa: 0.16, varjoPituus: pit,
      asento: { ...TOIMINNOT.kuulaKanto(1, { korkeus: 0.25, katse: 0.55, pohja: kavely(v) }), kuula: 1, kuulaPiirto: piirto },
    });
  });

  // ---- 6. yön tummennus: multiply-kerros, lampun kartio on reikä ----
  K.maailma(0.95, (c) => {
    const b = puskuri(c, (g) => {
      g.fillStyle = hex(NIGHT.map((v) => v * 255)); g.fillRect(-500, -500, 3000, 2200);
      g.globalCompositeOperation = 'destination-out';
      [[1.0, 0.45], [0.74, 0.4], [0.46, 0.55]].forEach(([sk, a]) => { g.globalAlpha = a; polku(g, kartio(sk)); g.fillStyle = '#000'; g.fill(); });
      // ikkunan hento valoalue jalkakäytävällä
      g.globalAlpha = 0.12;
      const D = KAUPPA.D, q = (xs, Dd) => P(WX(xs, Dd), 0, Dd);
      polku(g, [q(IKKUNA.xs0 - 40, D), q(IKKUNA.xs1 + 40, D), q(IKKUNA.xs1 + 130, 1.22), q(IKKUNA.xs0 - 130, 1.22)]); g.fill();
      polku(g, [q(IKKUNA.xs0, D), q(IKKUNA.xs1, D), q(IKKUNA.xs1 + 60, 1.4), q(IKKUNA.xs0 - 60, 1.4)]); g.fill();
      g.globalAlpha = 1;
    });
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply'; c.drawImage(b, 0, 0); c.restore();
  });

  // ---- 7. emissiiviset: lamppu, ikkuna, vilkut, kartion valo, heijastukset, lätäköt ----
  K.maailma(0.9, (c) => {
    c.save();
    // kartion valo ilmassa (litteät nauhat) ja lattialaikku
    c.globalCompositeOperation = 'screen';
    [[1.0, 0.02], [0.74, 0.03], [0.46, 0.045]].forEach(([sk, a]) => { c.globalAlpha = a; polku(c, kartio(sk)); c.fillStyle = '#BFD6FF'; c.fill(); });
    [[1.0, 0.02], [0.7, 0.025], [0.4, 0.035]].forEach(([sk, a]) => { c.globalAlpha = a; polku(c, allas(sk)); c.fillStyle = '#CFE0FF'; c.fill(); });
    c.restore();
    // ikkunan valo
    ikkunaValo(c, K, P);
    // lamppu: kirkas LED-levy ja halo (säde hengittää äänekkyyden mukana)
    const hs = hSc * (1 + 0.08 * taso);
    c.save(); c.globalCompositeOperation = 'screen';
    [[120, 0.05], [78, 0.07], [46, 0.12]].forEach(([rr, a]) => { c.globalAlpha = a; c.fillStyle = '#CFE0FF'; c.beginPath(); c.arc(hX, hY + 8 * hs, rr * hs, 0, PI2); c.fill(); });
    c.restore();
    c.fillStyle = '#F4F8FF'; c.fillRect(hX - 38 * hSc, hY + 11 * hSc, 76 * hSc, 5 * hSc);
    // lätäköiden heijastukset: lamppu (pystysuora kaista), ikkuna (keltainen)
    const [wxA] = P(WX(IKKUNA.xs0, KAUPPA.D), 0, KAUPPA.D), [wxB] = P(WX(IKKUNA.xs1, KAUPPA.D), 0, KAUPPA.D);
    for (const o of LATAKOT) {
      const pts = lataku(o), xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      c.save(); polku(c, pts); c.clip();
      c.globalCompositeOperation = 'screen';
      if (hX > x0 && hX < x1) {
        c.fillStyle = 'rgba(214,230,255,0.40)'; c.fillRect(hX - 7 * hSc, y0, 14 * hSc, y1 - y0);
        c.fillStyle = 'rgba(214,230,255,0.16)'; c.fillRect(hX - 20 * hSc, y0, 40 * hSc, y1 - y0);
      }
      const wm = (wxA + wxB) / 2, ww = (wxB - wxA) * 0.5;
      const a0 = Math.max(x0, wm - ww * 0.5), a1 = Math.min(x1, wm + ww * 0.5);
      if (a1 > a0) { c.fillStyle = 'rgba(215,165,60,0.13)'; c.fillRect(a0, y0, a1 - a0, y1 - y0); }
      const b0 = Math.max(x0, wm - ww * 0.22), b1 = Math.min(x1, wm + ww * 0.22);
      if (b1 > b0) { c.fillStyle = 'rgba(225,175,66,0.11)'; c.fillRect(b0, y0, b1 - b0, y1 - y0); }
      c.restore();
    }
    // auton ajovalot (valkoiset pisteet) ja himmeä valokiila tiellä
    if (autoU > 0) {
      const [ax, ay, asc] = P(autoX, 0, autoD), m = PPM * asc;
      c.save(); c.globalCompositeOperation = 'screen';
      polku(c, [[ax - 0.5 * m, ay - 0.5 * m], [ax + 0.5 * m, ay - 0.5 * m], [ax + 1.9 * m, ay + 0.9 * m], [ax - 1.9 * m, ay + 0.9 * m]]); c.globalAlpha = 0.07; c.fillStyle = '#DCE8FF'; c.fill();
      c.globalAlpha = 0.9; c.fillStyle = '#F4F8FF';
      for (const dx of [-0.62, 0.62]) { c.beginPath(); c.arc(ax + dx * m, ay - 0.55 * m, Math.max(1.3, 0.1 * m), 0, PI2); c.fill(); }
      c.restore();
    }
    // tuulivoimaloiden vilkut (valkoinen, tahdissa) ja LED-pisteet horisontissa
    TURBIINIT.forEach((o, i) => {
      const kulma = V.roottori.paikka(t) * 0.7 + i * 1.3; void kulma;
      const [bx, by, sc] = P(WX(o.xs, o.D), 0, o.D), ty = by - 95 * o.k * PPM * sc;
      const a = 0.28 + 0.72 * tahti;
      c.save(); c.globalCompositeOperation = 'screen';
      c.globalAlpha = 0.2 * a; c.fillStyle = '#F4F8FF'; c.beginPath(); c.arc(bx + 1.4 * o.k * sc, ty - 3 * o.k * sc, 4 + 5 * tahti, 0, PI2); c.fill();
      c.globalAlpha = Math.min(1, a + 0.15); c.beginPath(); c.arc(bx + 1.4 * o.k * sc, ty - 3 * o.k * sc, 1.9 + 0.8 * tahti, 0, PI2); c.fill();
      c.restore();
    });
    for (let i = 0; i < 9; i++) {
      const xs = 80 + 1900 * hash(i * 3.7 + 1), D = 220 + 200 * hash(i * 1.9), [px, py] = P(WX(xs, D), 0, D);
      c.fillStyle = i % 3 === 0 ? '#E9C070' : '#DCE8FF'; c.globalAlpha = 0.85; c.fillRect(px - 1, py - 1.6, 2.2, 2.2); c.globalAlpha = 1;
    }
  });

  // ---- 8. sade: näkyy vain valokartiossa (D >= 0,9 tässä, lähimmät pysyvässä kerroksessa) ----
  const sadeN = 800, tiheys = clamp(0.4 + 0.5 * taso, 0.3, 0.8);
  const sadePiirto = (c, lahi) => {
    c.save(); c.globalCompositeOperation = 'screen'; c.lineCap = 'round';
    const v = 9 * PPM;
    for (let i = 0; i < sadeN; i++) {
      if (hash(i * 7.13) > tiheys) continue;
      const a = PI2 * hash(i * 1.31 + 0.7), rr = Math.sqrt(hash(i * 2.77 + 3.1));
      const X = LAMP.headX + rr * Math.cos(a) * LAMP.R, D = LAMP.D + rr * Math.sin(a) * LAMP.RD;
      if ((D < 0.92) !== lahi) continue;
      if (lahi && hash(i * 3.9) > 0.45) continue;
      const Y = LAMP.H * (1 - fract(hash(i * 5.3) + t * v / LAMP.H * (0.9 + 0.2 * hash(i * 9.9))));
      const f = 1 - Y / LAMP.H, e = smooth(0, 0.16, f - rr);
      if (e <= 0.001) continue;
      const q0 = P(X, Y, D), q1 = P(X, Y + 26, D), sc = q0[2];
      if (lahi) { c.globalAlpha = 0.07 * e; c.strokeStyle = '#DCE9FF'; c.lineWidth = 6 * sc; c.beginPath(); c.moveTo(q0[0], q0[1]); c.lineTo(q1[0], q1[1]); c.stroke(); }
      c.globalAlpha = (lahi ? 0.26 : 0.42) * e; c.strokeStyle = '#E6F0FF'; c.lineWidth = Math.max(0.8, (lahi ? 2.0 : 1.0) * sc);
      c.beginPath(); c.moveTo(q0[0], q0[1]); c.lineTo(q1[0], q1[1]); c.stroke();
    }
    c.restore();
  };
  K.maailma(0.85, (c) => sadePiirto(c, false));
  K.pysyva((c) => sadePiirto(c, true));
}

const TURBIINIT = [{ xs: 240, D: 210, k: 1.25 }, { xs: 470, D: 300, k: 1.2 }, { xs: 700, D: 380, k: 1.15 }, { xs: 1700, D: 340, k: 1.2 }, { xs: 1880, D: 250, k: 1.3 }];

function kuulaTausta(c, w, h) {             // pallon takana ylösalaisin kuvautuva ulompi maailma: vain valot läpäisevät (lamppu, tie, ikkuna)
  c.fillStyle = '#060A12'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#2A3850'; c.beginPath(); c.moveTo(640, 1080); c.lineTo(1160, 1080); c.lineTo(1020, 470); c.lineTo(900, 470); c.closePath(); c.fill();
    c.fillStyle = 'rgba(214,230,255,0.25)'; c.beginPath(); c.arc(430, 170, 150, 0, PI2); c.fill();
  c.fillStyle = 'rgba(214,230,255,0.4)'; c.beginPath(); c.arc(430, 170, 80, 0, PI2); c.fill();
  c.fillStyle = '#F2F8FF'; c.beginPath(); c.arc(430, 170, 40, 0, PI2); c.fill();
}

export const kortti = teeKortti({
  id: 'pysakki', paletti: { tausta: '#060A14' },
  valo: { kohti: [-0.6, -0.8], vari: '#EAF2FF', varjo: '#04070E', heitto: [1.0, 0.12], reuna: 0.5, savy: 0.2 },
  horisontti: HOR, vesiraja: GY, valmistele, kamera, piirra,
});
export const { id, frag, alusta, uniformit, laatu } = kortti;
