// tunturi.js – K07, K08 ja K17 (sama tunturin laki) yhteiset palikat. EI kohtaus: kohtaukset tuovat tästä.
// Sisältö: tunturimaisema tasoina, poro litteänä julistemuotona, hahmo alakulmasta (kortti.js:n hahmo ei välitä
// `alhaalta`-arvoa keholle, joten tässä on sen kopio lisävalinnoilla), ruudun suuntainen leike tason sisällä.
import { clamp, lerp, smooth, hash } from '../kortti.js';
import { piirraKeho } from '../keho.js';

const { sin, cos, PI, max, min, abs, floor, sqrt, hypot } = Math;
export const CX = 960, CY = 540;

// Lakikumpu syvyydellä 1 (kuvan y): huippu LAKI, vasen rinne loiva (tokka näkyy sen yli), oikea jyrkempi.
export const LAKI = { x: 1240, y: 760 };
export const lakiY = (x) => LAKI.y + (x < LAKI.x ? 0.00022 : 0.0006) * (x - LAKI.x) ** 2 + 4 * sin(x * 0.013);
// Tokan rinne syvyydellä RINNE_D: laskee oikealta ylhäältä vasemmalle alas
export const RINNE_D = 2.6;
export const rinneY = (x) => 640 + 0.08 * (2200 - x);
export const tokkaY = (x) => rinneY(x) + 50;

// leike ruudun (kortin sommitelman) koordinaateissa tason D sisällä: polku(c) piirtää 0..1920 x 0..1080 -avaruudessa
export function ruutuLeike(c, K, D, polku, maailma = false) {
  const m = c.getTransform();
  let pohja = m;
  if (!maailma) {
    const d = D - K.s, k = D / d;
    const tx = CX - (CX * D + (K.P[0] - CX)) / d, ty = CY - (CY * D + (K.P[1] - CY)) / d;
    pohja = m.multiply(new DOMMatrix([1 / k, 0, 0, 1 / k, -tx / k, -ty / k]));
  }
  c.setTransform(pohja); c.beginPath(); polku(c); c.clip(); c.setTransform(m);
}

// piirrä ruudun (kortin sommitelman) koordinaateissa tason D sisältä (esim. rintaman reunaviiva)
export function ruudussa(c, K, D, f) {
  const m = c.getTransform(), d = D - K.s, k = D / d;
  const tx = CX - (CX * D + (K.P[0] - CX)) / d, ty = CY - (CY * D + (K.P[1] - CY)) / d;
  c.save(); c.setTransform(m.multiply(new DOMMatrix([1 / k, 0, 0, 1 / k, -tx / k, -ty / k]))); f(c); c.restore();
}

// kaksi sävyä kuten kortti.js: valon puoli valoVari, muu vari
export function kaksi(c, K, polku, vari, valoVari, leveys) {
  const L = K.valo.kohti;
  c.save(); c.beginPath(); polku(c); c.fillStyle = valoVari || vari; c.fill();
  if (valoVari && leveys > 0) { c.clip(); c.translate(-L[0] * leveys, -L[1] * leveys); c.beginPath(); polku(c); c.fillStyle = vari; c.fill(); }
  c.restore();
}

// ------------------------------------------------------------------------------------------------------------------
// Poro: x, y = sorkat maassa, h = säkäkorkeus, suunta 1 = oikealle. vaihe = askelsykli (kävely), paa 0..1 (0 = pää matalalla
// laiduntaen / tuulta vasten painuneena, 1 = pää pystyssä katsoo eteen-ylös), lumi 0..1 (lunta selässä), heilu (-1..1).
// ------------------------------------------------------------------------------------------------------------------
export function poro(c, K, o) {
  const { x, y, h = 50, suunta = 1, vaihe = 0, liike = 1, paa = 0.3, lumi = 0, heilu = 0, vari, valoVari, kaulus, sarvi, sorkka, lumiVari = '#F2F5F8' } = o;
  c.save(); c.translate(x, y); c.scale(suunta * h, h);
  const lw = 1 / h;
  // jalat (kauko- ja lähipari): heilahdus askelvaiheesta
  const jalka = (bx, vaihe0, tumma) => {
    const a = liike * 0.38 * sin(2 * PI * (vaihe + vaihe0));
    const pol = [bx, -0.62], pk = [bx + 0.06 * sin(a), -0.32 + 0.02 * abs(sin(a))], jk = [bx + 0.62 * sin(a) * 0.55, 0];
    c.strokeStyle = tumma ? sorkka : vari; c.lineWidth = 0.075; c.lineCap = 'round';
    c.beginPath(); c.moveTo(pol[0], pol[1]); c.lineTo(pk[0], pk[1]); c.lineTo(jk[0], jk[1] - 0.04); c.stroke();
    c.fillStyle = sorkka; c.fillRect(jk[0] - 0.05, -0.05, 0.1, 0.05);
  };
  jalka(-0.5, 0.5, true); jalka(0.42, 0.0, true);
  // runko
  const runko = (cc) => {
    cc.moveTo(-0.78, -0.98 + 0.03 * heilu);
    cc.bezierCurveTo(-0.5, -1.1, 0.25, -1.12, 0.5, -1.04);
    cc.bezierCurveTo(0.66, -0.98, 0.66, -0.66, 0.52, -0.58);
    cc.bezierCurveTo(0.2, -0.5, -0.4, -0.5, -0.66, -0.6);
    cc.bezierCurveTo(-0.84, -0.66, -0.88, -0.86, -0.78, -0.98 + 0.03 * heilu);
  };
  kaksi(c, K, runko, vari, valoVari, 0.07);
  // hännänpää (vaalea)
  c.fillStyle = kaulus; c.beginPath(); c.ellipse(-0.8, -0.9, 0.06, 0.1, 0.4, 0, 2 * PI); c.fill();
  // kaula ja pää: paa 0 -> turpa alhaalla edessä, 1 -> pää koholla
  const kk = [0.5, -0.98], pk = [lerp(0.98, 0.86, paa), lerp(-0.62, -1.62, paa)];
  const turpa = [pk[0] + lerp(0.12, 0.34, paa), pk[1] + lerp(0.26, 0.06, paa)];
  const nx = pk[0] - kk[0], ny = pk[1] - kk[1], nl = hypot(nx, ny), px = -ny / nl, py = nx / nl;
  const kaula = (cc) => {
    cc.moveTo(kk[0] - 0.16, kk[1] + 0.02); cc.lineTo(pk[0] - px * 0.09, pk[1] - py * 0.09);
    cc.lineTo(pk[0] + px * 0.1, pk[1] + py * 0.1); cc.lineTo(kk[0] + 0.12, kk[1] + 0.34); cc.closePath();
  };
  kaksi(c, K, kaula, vari, valoVari, 0.05);
  // vaalea kaulus kaulan alapuolella
  c.fillStyle = kaulus; c.beginPath();
  c.moveTo(kk[0] + 0.1, kk[1] + 0.3); c.lineTo(lerp(kk[0], pk[0], 0.75) + px * 0.09, lerp(kk[1], pk[1], 0.75) + py * 0.09);
  c.lineTo(lerp(kk[0], pk[0], 0.35) + px * 0.03, lerp(kk[1], pk[1], 0.35) + py * 0.03); c.closePath(); c.fill();
  // pää: kiila päälaesta turpaan
  const paaP = (cc) => { cc.moveTo(pk[0] - 0.08, pk[1] - 0.08); cc.lineTo(turpa[0], turpa[1] - 0.04); cc.lineTo(turpa[0] - 0.02, turpa[1] + 0.05); cc.lineTo(pk[0] - 0.02, pk[1] + 0.1); cc.closePath(); };
  kaksi(c, K, paaP, vari, valoVari, 0.04);
  // korva
  c.fillStyle = vari; c.beginPath(); c.moveTo(pk[0] - 0.08, pk[1] - 0.04); c.lineTo(pk[0] - 0.24, pk[1] - 0.1 + 0.05 * paa); c.lineTo(pk[0] - 0.1, pk[1] + 0.03); c.fill();
  // sarvet: kaksi kaarta taakse-ylös, muutama piikki
  c.strokeStyle = sarvi; c.lineCap = 'round'; c.lineWidth = 0.045;
  for (const [ox, sk] of [[-0.03, 1], [0.04, 0.85]]) {
    const b = [pk[0] + ox, pk[1] - 0.08];
    const kulma = lerp(-0.4, -1.1, paa);   // pää koholla: sarvet kallistuvat taakse
    const R = 0.62 * sk;
    const p1 = [b[0] + R * 0.35 * cos(kulma - 1.1), b[1] + R * 0.35 * sin(kulma - 1.1) - 0.1];
    const p2 = [b[0] + R * cos(kulma - 1.6), b[1] + R * sin(kulma - 1.6)];
    const p3 = [p2[0] - 0.18 * sk, p2[1] + 0.05];
    c.beginPath(); c.moveTo(b[0], b[1]); c.quadraticCurveTo(p1[0] - 0.1, p1[1], p2[0], p2[1]); c.lineTo(p3[0], p3[1]); c.stroke();
    for (let i = 0; i < 3; i++) {
      const u = 0.35 + 0.22 * i, q = [lerp(b[0], p2[0], u), lerp(b[1], p2[1], u) - 0.05 * sin(u * PI)];
      c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(q[0] + 0.12 * sk * (i === 0 ? 1.2 : 0.8), q[1] - 0.16 * sk); c.stroke();
    }
  }
  // lähijalat
  jalka(-0.6, 0.0, false); jalka(0.34, 0.5, false);
  // lumi selässä
  if (lumi > 0.01) {
    c.save(); c.beginPath(); runko(c); c.clip();
    c.fillStyle = lumiVari; c.beginPath(); c.moveTo(-0.9, -1.2); c.lineTo(0.7, -1.2); c.lineTo(0.7, -1.04 + 0.1 * (1 - lumi)); c.quadraticCurveTo(0, -1.0 + 0.12 * (1 - lumi) + 0.05 * lumi, -0.9, -0.94 + 0.06 * (1 - lumi)); c.fill();
    c.restore();
  }
  c.restore();
}

// ------------------------------------------------------------------------------------------------------------------
// Hahmo: kortti.js:n piirraHahmo-kopio + alhaalta, talvi, asu. Palauttaa suun kohdan TASON koordinaateissa (höyryä varten).
// ------------------------------------------------------------------------------------------------------------------
let BUF = null, BUF2 = null;
const puskuri = (b, w, h) => { if (!b || b.width < w || b.height < h) b = new OffscreenCanvas(max(w, b ? b.width : 0), max(h, b ? b.height : 0)); return b; };
export function hahmoX(c, K, o) {
  const { x, y, korkeus: h, suunta = 1 } = o;
  const V = K.valo;
  const m = c.getTransform(), W = c.canvas.width, H = c.canvas.height, rs = H / 1080;
  const sc = sqrt(abs(m.a * m.d - m.b * m.c)), k1 = sc / rs;
  const fx = m.a * x + m.c * y + m.e, fy = m.b * x + m.d * y + m.f;
  const nt = (cc, ox, oy) => cc.setTransform((m.a / sc) * rs, (m.b / sc) * rs, (m.c / sc) * rs, (m.d / sc) * rs, fx - ox, fy - oy);
  const ko = { x: 0, y: 0, korkeus: h * k1, asento: o.asento, suunta, tuuli: o.tuuli ?? 0, tuuliHelma: o.tuuliHelma, tuuliTukka: o.tuuliTukka,
    maa: false, alhaalta: o.alhaalta || 0, talvi: o.talvi ?? 0 };
  const pit = o.varjoPituus ?? 1, sx = V.heitto[0] * pit, sy = V.heitto[1] * pit;
  c.save();
  if (o.varjoLeike) { c.beginPath(); o.varjoLeike(c, K); c.clip(); }   // varjo vain maahan (P42: K08:n varjo jatkui laen reunan yli ilmaan)
  c.globalCompositeOperation = 'multiply'; c.globalAlpha = o.varjoAlfa ?? 0.55;
  nt(c, 0, 0); c.transform(1, 0, -sx, -sy, 0, 0);
  piirraKeho(c, { ...ko, siluetti: V.varjo });
  c.restore();
  // pehmeä kontaktitummennus (ei kovaa kiekkoa: sääntö 13b), sama kuin kortti.js piirraHahmo
  const ka = (o.kontakti ?? 0) * 0.34;   // oletus 0 (Niko P27: ei tummaa ellipsiä hahmon alla)
  if (ka > 0.005) {
    c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = ka;
    c.translate(x + sx * h * 0.03, y + h * 0.003); c.scale(1, 0.16);
    const kr = h * 0.12, kg = c.createRadialGradient(0, 0, 0, 0, 0, kr);
    kg.addColorStop(0, V.varjo); kg.addColorStop(0.45, V.varjo); kg.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = kg; c.beginPath(); c.arc(0, 0, kr, 0, 2 * PI); c.fill(); c.restore();
  }
  const kul = [[x - 0.75 * h, y - 1.1 * h], [x + 0.75 * h, y - 1.1 * h], [x - 0.75 * h, y + 0.05 * h], [x + 0.75 * h, y + 0.05 * h]].map(([px, py]) => [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f]);
  const bx = max(0, floor(min(...kul.map((q) => q[0])))), by = max(0, floor(min(...kul.map((q) => q[1]))));
  const ex = min(W, Math.ceil(max(...kul.map((q) => q[0])))), ey = min(H, Math.ceil(max(...kul.map((q) => q[1]))));
  if (ex <= bx || ey <= by) return null;
  const bw = ex - bx, bh = ey - by;
  BUF = puskuri(BUF, bw, bh); BUF2 = puskuri(BUF2, bw, bh);
  const b = BUF.getContext('2d'), r = BUF2.getContext('2d');
  b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, bw + 2, bh + 2);
  nt(b, bx, by);
  const bm = b.getTransform();
  const k = piirraKeho(b, ko);
  b.setTransform(1, 0, 0, 1, 0, 0);
  b.globalCompositeOperation = 'source-atop';
  const L = V.kohti, cxp = bw / 2, cyp = bh / 2, R = max(bw, bh) / 2;
  const g = b.createLinearGradient(cxp + L[0] * R * 0.4, cyp + L[1] * R * 0.4, cxp - L[0] * R * 0.4, cyp - L[1] * R * 0.4);
  g.addColorStop(0, V.vari); g.addColorStop(1, V.varjo);
  b.globalAlpha = V.savy; b.fillStyle = g; b.fillRect(0, 0, bw, bh);
  b.globalAlpha = 1;
  const rw = clamp(h * sc * 0.004, 1.0 * rs, 2.5 * rs);
  r.setTransform(1, 0, 0, 1, 0, 0); r.globalCompositeOperation = 'source-over'; r.clearRect(0, 0, bw + 2, bh + 2);
  r.drawImage(BUF, 0, 0);
  r.globalCompositeOperation = 'source-in'; r.fillStyle = V.vari; r.fillRect(0, 0, bw, bh);
  r.globalCompositeOperation = 'destination-out'; r.drawImage(BUF, -L[0] * rw, -L[1] * rw);
  b.globalCompositeOperation = 'source-atop'; b.globalAlpha = V.reuna; b.drawImage(BUF2, 0, 0);
  b.globalAlpha = 1; b.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(BUF, 0, 0, bw, bh, bx, by, bw, bh); c.restore();
  if (!k || !k.suuKuva) return null;
  const dp = bm.transformPoint(new DOMPoint(k.suuKuva[0], k.suuKuva[1]));
  const lp = m.inverse().transformPoint(new DOMPoint(dp.x + bx, dp.y + by));
  const mp = (q) => { const d = bm.transformPoint(new DOMPoint(q[0], q[1])); const l = m.inverse().transformPoint(new DOMPoint(d.x + bx, d.y + by)); return [l.x, l.y]; };
  return { suu: [lp.x, lp.y], skaala: 1 / k1, otteet: k.otteet ? { E: mp(k.otteet.E), T: mp(k.otteet.T) } : null };
}

// ------------------------------------------------------------------------------------------------------------------
// Maisemapalikat
// ------------------------------------------------------------------------------------------------------------------
// tunturijono: pehmeät laet (kortin litteä muoto), täyttö alas
export function tunturit(c, K, { x0 = -1500, x1 = 3400, y, h, siemen = 1, vari, valoVari, valo = 4, lumi, lumiRaja = 0.6 }) {
  const f = (x) => {
    let v = 0;
    for (let i = 0; i < 3; i++) { const a = hash(siemen + i * 3.1), fr = 0.0011 * (1 + i * 1.9 + a); v += (0.62 / (i + 1)) * (0.5 + 0.5 * cos(x * fr + a * 6.3)); }
    return clamp(v / 1.05, 0.05, 1) ** 1.3;
  };
  const polku = (cc) => { cc.moveTo(x0, y + 3000); for (let x = x0; x <= x1; x += 14) cc.lineTo(x, y - h * f(x)); cc.lineTo(x1, y + 3000); cc.closePath(); };
  kaksi(c, K, polku, vari, valoVari, valo);
  if (lumi) {   // lumilaet: profiilin yläosa lumen värillä (kaksi sävyä)
    c.save(); c.beginPath(); polku(c); c.clip();
    const lp = (cc) => { cc.moveTo(x0, y - h * lumiRaja); for (let x = x0; x <= x1; x += 14) cc.lineTo(x, y - h * f(x)); cc.lineTo(x1, y - h * lumiRaja); for (let x = x1; x >= x0; x -= 40) cc.lineTo(x, y - h * lumiRaja + 10 * sin(x * 0.03 + siemen)); cc.closePath(); };
    kaksi(c, K, lp, lumi[0], lumi[1], valo);
    c.restore();
  }
  return f;
}
// kivi: litteä lohkare, valon puoli, valinnainen lumilakki
export function kivi(c, K, { x, y, r, vari, valoVari, lumi, siemen = 1 }) {
  const n = 7, pts = [];
  for (let i = 0; i < n; i++) { const a = PI + (i / (n - 1)) * PI, rr = r * (0.75 + 0.35 * hash(siemen * 5 + i)); pts.push([x + cos(a) * rr * 1.3, y + sin(a) * rr * 0.8]); }
  const polku = (cc) => { cc.moveTo(x - r * 1.35, y + 2); pts.forEach((q) => cc.lineTo(q[0], q[1])); cc.lineTo(x + r * 1.35, y + 2); cc.closePath(); };
  kaksi(c, K, polku, vari, valoVari, r * 0.25);
  if (lumi) { c.save(); c.beginPath(); polku(c); c.clip(); c.fillStyle = lumi; c.beginPath(); c.ellipse(x - r * 0.1, y - r * 0.95, r * 1.2, r * 0.35, 0, 0, 2 * PI); c.fill(); c.restore(); }
}
// vaivaiskoivu / varvikko: matala pensas pieninä pyöreinä lehtiryppäinä; taipuma -1..1
// varina 0..1 (K07): lehtiryppäät väristävät pieniä kaaria; vaihe = väreen kulma (kohtaus johtaa sen kanavasta). Oletus 0 = ei muutosta.
export function pensas(c, K, { x, y, w, h, siemen = 1, taipuma = 0, vari, valoVari, oksa, n = 9, irti = 0, varina = 0, vaihe = 0 }) {
  c.strokeStyle = oksa; c.lineWidth = max(1, h * 0.05); c.lineCap = 'round';
  for (let i = 0; i < 5; i++) {
    const bx = x + (hash(siemen + i) - 0.5) * w * 0.5, tx = bx + (hash(siemen * 3 + i) - 0.5) * w * 0.6 + taipuma * h * 0.5;
    c.beginPath(); c.moveTo(bx, y); c.quadraticCurveTo(bx, y - h * 0.5, tx, y - h * (0.6 + 0.4 * hash(siemen * 7 + i))); c.stroke();
  }
  for (let i = 0; i < n; i++) {
    if (hash(siemen * 13 + i) < irti) continue;   // irronneet lehtiryppäät
    const u = hash(siemen * 11 + i), v = hash(siemen * 17 + i);
    const vf = vaihe + 6.3 * hash(i * 3 + siemen);
    const lx = x + (u - 0.5) * w + taipuma * h * 0.45 * v + (varina ? varina * h * 0.07 * sin(vf * 1.0) : 0), ly = y - h * (0.35 + 0.6 * v) + abs(taipuma) * h * 0.1 + (varina ? varina * h * 0.05 * sin(vf * 1.37 + 1) : 0), r = h * (0.16 + 0.1 * hash(i + siemen));
    kaksi(c, K, (cc) => cc.ellipse(lx, ly, r * 1.25, r, taipuma * 0.4, 0, 2 * PI), vari, valoVari, r * 0.35);
  }
}

// ------------------------------------------------------------------------------------------------------------------
// Koko tunturimaisema (K07, K08, K17 samasta rajauksesta). P = paletti, o = {aurinko {x,y,r}, tahdet 0..1, tuuli -1..1,
// leike(c, D) (paletin rintama K08:ssa), tokka(c, K), laki(c, K), etu(c, K), verho(D) -> alfa (lumimyrsky), talvi}
// ------------------------------------------------------------------------------------------------------------------
export function maisema(K, t, P, o = {}) {
  const T = (D, f) => K.taso(D, (c, KK) => { if (o.leike) o.leike(c, D); f(c, KK); });
  const tw = o.tuuli || 0;
  T(40, (c) => {
    K.taivas(c, { kaistat: [{ y: 0, vari: P.taivas[0] }, { y: 300, vari: P.taivas[1] }, { y: 520, vari: P.taivas[2] }] });
    if (o.tahdet > 0.01) { c.globalAlpha = o.tahdet; K.tahdet(c, { n: 140, siemen: 4, y1: 520, x0: -300, x1: 2200, vari: P.tahti || '#EEF2FA', tuike: o.tuike || 0 }); c.globalAlpha = 1; }
    if (P.pilvi) for (const [x, y, l, k, s] of [[1500, 190, 520, 40, 3], [380, 120, 420, 30, 9], [1880, 330, 300, 24, 5]]) K.pilvi(c, { x, y, l, k, siemen: s, vari: P.pilvi, varjo: P.pilviV });
  });
  if (o.aurinko) T(30, (c) => K.kiekko(c, { x: o.aurinko.x, y: o.aurinko.y, r: o.aurinko.r || 46, vari: P.aurinko, kehat: [{ r: 1.8, vari: P.kehat[0] }, { r: 2.9, vari: P.kehat[1] }] }));
  T(9, (c) => tunturit(c, K, { y: 668, h: 120, siemen: 3, vari: P.kauko, valoVari: P.kaukoV, valo: 3, lumi: P.kaukoLumi }));
  if (o.verho) { const a = o.verho(7); if (a > 0.01) T(7, (c) => { c.globalAlpha = a; c.fillStyle = P.verho; c.fillRect(-3000, -3000, 8000, 8000); c.globalAlpha = 1; }); }
  T(5, (c) => tunturit(c, K, { y: 712, h: 170, siemen: 11, vari: P.tunturi, valoVari: P.tunturiV, valo: 4, lumi: P.tunturiLumi, lumiRaja: 0.55 }));
  if (o.verho) { const a = o.verho(3.6); if (a > 0.01) T(3.6, (c) => { c.globalAlpha = a; c.fillStyle = P.verho; c.fillRect(-3000, -3000, 8000, 8000); c.globalAlpha = 1; }); }
  T(RINNE_D, (c, KK) => {
    kaksi(c, K, (cc) => { cc.moveTo(-2000, 3000); for (let x = -2000; x <= 3600; x += 40) cc.lineTo(x, rinneY(x) + 6 * sin(x * 0.011)); cc.lineTo(3600, 3000); cc.closePath(); }, P.rinne, P.rinneV, 5);
    // varvikkolaikut rinteessä (kaistaleina, rinteen suuntaisesti)
    c.fillStyle = P.rinneLaikku;
    for (let i = 0; i < 26; i++) {
      const x = -1400 + i * 190 + 80 * hash(i * 3.1), y = rinneY(x) + 20 + 110 * hash(i * 5.3), l = 90 + 140 * hash(i * 7.7);
      c.beginPath(); c.ellipse(x, y, l / 2, 5 + 6 * hash(i), -0.08, 0, 2 * PI); c.fill();
    }
    if (o.tokka) o.tokka(c, KK);
  });
  if (o.verho) { const a = o.verho(1.8); if (a > 0.01) T(1.8, (c) => { c.globalAlpha = a; c.fillStyle = P.verho; c.fillRect(-3000, -3000, 8000, 8000); c.globalAlpha = 1; }); }
  // metsänraja lakikummun oikealla puolella (K08:n määränpää)
  T(1.15, (c) => {
    for (let i = 0; i < 14; i++) {
      const x = 1560 + i * 48 + 30 * hash(i * 2.3), yb = lakiY(x) + (o.metsaY ?? 40) + 30 * hash(i * 4.1), h = 170 + 170 * hash(i * 6.7);
      if (!o.eiKoivuja && hash(i * 9.1) < 0.35) K.koivu(c, { x, y: yb, h: h * 0.9, siemen: i + 3, tuuli: tw * 0.5, runko: P.koivu, runkoV: P.koivuV, laikku: P.etu, lehti: P.lehti, lehtiValo: P.lehtiValo });
      else K.kuusi(c, { x, y: yb, h, siemen: i + 1, tuuli: tw * 0.4, vari: P.kuusi, valoVari: P.kuusiV, leveys: 0.3 });
    }
  });
  T(1, (c, KK) => {
    kaksi(c, K, (cc) => { cc.moveTo(-1500, 3000); for (let x = -1500; x <= 3400; x += 10) cc.lineTo(x, lakiY(x)); cc.lineTo(3400, 3000); cc.closePath(); }, P.laki, P.lakiV, 4);
    if (P.lakiReuna) {   // erotus taustan tuntureista: vaalea reunaviiva profiilissa (kaamos)
      c.strokeStyle = P.lakiReuna; c.lineWidth = 2.5; c.lineJoin = 'round';
      c.beginPath(); for (let x = -1500; x <= 3400; x += 10) (x === -1500 ? c.moveTo(x, lakiY(x)) : c.lineTo(x, lakiY(x))); c.stroke();
    }
    // laen pinta: matalia varpukaistaleita ja kivikkoa
    c.fillStyle = P.lakiLaikku;
    for (let i = 0; i < 30; i++) {
      const x = -400 + i * 95 + 50 * hash(i * 1.7), y = lakiY(x) + 14 + 160 * hash(i * 2.9) ** 1.5, l = 40 + 90 * hash(i * 3.3);
      c.beginPath(); c.ellipse(x, y, l / 2, 3 + 4 * hash(i * 4.4), 0.1 * (x < LAKI.x ? 1 : -1), 0, 2 * PI); c.fill();
    }
    for (const [x, r, s] of [[1050, 20, 1], [1440, 14, 2], [760, 26, 3], [1620, 22, 4]]) kivi(c, K, { x, y: lakiY(x) + 6, r, vari: P.kivi, valoVari: P.kiviV, lumi: P.kiviLumi, siemen: s });
    if (o.laki) o.laki(c, KK);
  });
  T(0.45, (c, KK) => {
    // kehysmassa vasemmassa alakulmassa: tumma kivi ja varvikko
    kaksi(c, K, (cc) => { cc.moveTo(-200, 1300); cc.lineTo(-200, 860); cc.quadraticCurveTo(120, 800, 300, 900); cc.quadraticCurveTo(420, 960, 470, 1300); cc.closePath(); }, P.etu, P.etuV, 6);
    for (let i = 0; i < 5; i++) pensas(c, K, { x: 40 + i * 95, y: 1000 + 40 * hash(i), w: 150, h: 120 + 40 * hash(i * 3), siemen: i + 20, taipuma: tw * 0.8, vari: P.etuPensas, valoVari: P.etuPensasV, oksa: P.etu, n: 8 });
    if (o.etu) o.etu(c, KK);
  });
}

// Paletit. Ruska: kerma (taivas), sininen (tunturit), ruoste-oranssi (rinne), okra (laki), luumu (varjo/etuala). Ei punaista.
export const PAL_RUSKA = {
  tausta: '#2A2230',
  taivas: ['#DCC9AA', '#EED7A8', '#F6E4BE'], aurinko: '#FFF6E0', kehat: ['#FAE6B8', '#F3D49E'],
  pilvi: '#F4DDB4', pilviV: '#D9B48C',
  kauko: '#8C9CBB', kaukoV: '#B9C4D8', tunturi: '#5E6D93', tunturiV: '#C99D6E',
  rinne: '#B4682F', rinneV: '#DB8C46', rinneLaikku: 'rgba(110,52,30,0.35)',
  kuusi: '#33303F', kuusiV: '#6A5A55', koivu: '#EADFCB', koivuV: '#A89A8C', lehti: '#C9822F', lehtiValo: '#E9A84E',
  laki: '#9C7140', lakiV: '#C99A55', lakiLaikku: 'rgba(90,55,40,0.32)', kivi: '#5C5560', kiviV: '#A99A88',
  etu: '#33252F', etuV: '#4E3640', etuPensas: '#8E4E2A', etuPensasV: '#B86E34',
  pensas: '#B96A2C', pensasV: '#E08E45', oksa: '#4A3335',
  poro: '#4E4248', poroV: '#8C7466', kaulus: '#E8DDC8', sarvi: '#D6C7AA', sorkka: '#2A2228',
};
// Kaamos: yönsininen, indigo, laventelinharmaa horisontin jälkihehku, kalpea lumi. Ei punaista.
export const PAL_KAAMOS = {
  tausta: '#0E1222',
  taivas: ['#18213F', '#26355E', '#4A5A86'], aurinko: '#C9CFE6', kehat: ['#5C6A95', '#3F4D78'], tahti: '#E6ECF8',
  kauko: '#34436B', kaukoV: '#55648F', tunturi: '#26325A', tunturiV: '#46557F',
  rinne: '#1D2544', rinneV: '#2F3A60', rinneLaikku: 'rgba(8,12,28,0.35)',
  kuusi: '#121729', kuusiV: '#253050', koivu: '#9AA3BC', koivuV: '#5E6886', lehti: '#3A4464', lehtiValo: '#56628A',
  laki: '#3A4668', lakiV: '#5E6C98', lakiReuna: '#9AA8D2', lakiLaikku: 'rgba(10,14,30,0.3)', kivi: '#1E2540', kiviV: '#4E5A82',
  etu: '#0C101E', etuV: '#161C33', etuPensas: '#283255', etuPensasV: '#3A4670',
  pensas: '#3B4670', pensasV: '#5A6894', oksa: '#151A2E',
  poro: '#1C2138', poroV: '#38446A', kaulus: '#8D97B5', sarvi: '#7A84A4', sorkka: '#0C0F1C',
  lumijuova: '#C9D3E8',
};
// Talvi (K17): lumimyrskyn harmaansininen, valkoinen, tumma graniitti. Ei punaista.
export const PAL_TALVI = {
  tausta: '#20242E',
  taivas: ['#9AA5B8', '#B7C0CF', '#CBD2DC'], aurinko: '#EEF1F4', kehat: ['#D7DDE6', '#C6CEDA'],
  kauko: '#A9B4C6', kaukoV: '#C9D1DD', kaukoLumi: ['#C3CCDA', '#DDE3EB'],
  tunturi: '#7D899F', tunturiV: '#A3AEC0', tunturiLumi: ['#C8D0DC', '#E6EAF0'],
  rinne: '#BEC7D4', rinneV: '#E2E7EE', rinneLaikku: 'rgba(70,80,100,0.25)',
  kuusi: '#2E3340', kuusiV: '#D8DEE6', koivu: '#D9DDE3', koivuV: '#8C94A3', lehti: '#C8CFDA', lehtiValo: '#EEF1F5',
  laki: '#C4CCD8', lakiV: '#EBEFF4', lakiLaikku: 'rgba(80,90,110,0.22)', kivi: '#3E4352', kiviV: '#6C7284', kiviLumi: '#E9EDF2',
  etu: '#262A36', etuV: '#3A3F4E', etuPensas: '#4A4F5E', etuPensasV: '#D9DFE7',
  pensas: '#5A5F6E', pensasV: '#DCE2EA', oksa: '#2A2E3A',
  poro: '#3F3B42', poroV: '#6E6870', kaulus: '#D6D3CC', sarvi: '#A79D8E', sorkka: '#1E1C22',
  verho: '#D3DAE4', lippa: '#F4F6F9', lippaV: '#C2CBD8',
};

// värien sekoitus (#rrggbb)
export function sekoitaVari(a, b, k) {
  const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const ch = (p, s) => (p >> s) & 255;
  const r = Math.round(lerp(ch(pa, 16), ch(pb, 16), k)), g = Math.round(lerp(ch(pa, 8), ch(pb, 8), k)), bb = Math.round(lerp(ch(pa, 0), ch(pb, 0), k));
  return '#' + ((1 << 24) | (r << 16) | (g << 8) | bb).toString(16).slice(1);
}
